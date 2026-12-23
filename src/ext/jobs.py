import dataclasses
import datetime
import logging
from typing import Optional, Tuple

import requests
from apscheduler.schedulers.background import BackgroundScheduler

from src.ext.database import upsert_all
from src.models import WhoopCycle, WhoopRecovery, WhoopSleep, WhoopWorkout
from src.models.schedule import load_schedule
from src.utils import ImportStatus, ImportTask
from src.whoop import TokenRefreshError, describe_error

logger = logging.getLogger(__name__)

logging.getLogger("apscheduler.scheduler").setLevel(logging.WARNING)
logging.getLogger("apscheduler.executors.default").setLevel(logging.WARNING)

IMPORT_JOB_ID = "import_job"

MAX_IMPORT_RETRIES = 5
_RETRY_BACKOFF_CAP = datetime.timedelta(minutes=15)

_RETRYABLE_STATUSES = frozenset(
    {
        ImportStatus.RATE_LIMIT,
        ImportStatus.SERVER_ERROR,
        ImportStatus.CONNECTION_ERROR,
        ImportStatus.TIMEOUT,
    }
)

# Higher is worse; the status endpoint reports the worst model.
_STATUS_SEVERITY = {
    ImportStatus.SUCCESS: 0,
    ImportStatus.STARTED: 1,
    ImportStatus.NOT_STARTED: 1,
    ImportStatus.UNKNOWN: 1,
    ImportStatus.SKIPPED: 2,
    ImportStatus.RATE_LIMIT: 3,
    ImportStatus.CONNECTION_ERROR: 3,
    ImportStatus.TIMEOUT: 3,
    ImportStatus.SERVER_ERROR: 3,
    ImportStatus.UNEXPECTED_ERROR: 4,
    ImportStatus.UNAUTHORIZED: 5,
}


def refresh_token_job(app):
    logger.info("Running refresh token job")

    whoop_client = app.config["WhoopClient"]
    if not whoop_client.tokens:
        logger.error("Manual authorization required. Visit /authorize.")
        return

    try:
        if whoop_client.ensure_fresh_token():
            logger.info("Token refreshed successfully.")
    except TokenRefreshError as e:
        logger.error("Whoop rejected the token refresh (%s). Authorize again at /authorize.", e)
    except requests.RequestException as e:
        logger.warning("Token refresh failed, retrying in 5 minutes: %s", describe_error(e))


def fill_backlog(app, start=None):
    whoop_client = app.config["WhoopClient"]
    import_queue = app.config["ImportQueue"]

    for task in (
        ImportTask(WhoopWorkout, whoop_client.get_workouts, start),
        ImportTask(WhoopCycle, whoop_client.get_cycles, start),
        ImportTask(WhoopSleep, whoop_client.get_sleeps, start),
        ImportTask(WhoopRecovery, whoop_client.get_recoveries, start),
    ):
        if task not in import_queue:
            import_queue.append(task)

    # request immediate import
    job = app.config["Scheduler"].get_job("import_worker")
    job.modify(next_run_time=datetime.datetime.now(datetime.timezone.utc))


def incremental_backlog(app):
    days = int(app.config.get("INCREMENTAL_IMPORT_DAYS", 7))
    start = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)
    logger.info(f"Starting incremental import from {start.isoformat()}")
    fill_backlog(app, start=start)


def register_import_job(app, hour: int, minute: int):
    app.config["Scheduler"].add_job(
        func=incremental_backlog,
        trigger="cron",
        hour=hour,
        minute=minute,
        args=[app],
        id=IMPORT_JOB_ID,
        replace_existing=True,
    )


def scheduled_time(scheduler) -> Optional[Tuple[int, int]]:
    """Read the import time from the registered cron job, without touching the database."""
    job = scheduler.get_job(IMPORT_JOB_ID) if scheduler else None
    if job is None:
        return None
    fields = job.trigger.fields
    return int(str(fields[5])), int(str(fields[6]))


def _refresh_after_401(app) -> bool:
    try:
        app.config["WhoopClient"].refresh_token()
        return True
    except requests.RequestException as e:
        logger.warning("Token refresh after a 401 failed: %s", describe_error(e))
        return False


def _retry_after_seconds(response) -> Optional[int]:
    value = response.headers.get("Retry-After") if response is not None else None
    try:
        seconds = int(value)
    except (TypeError, ValueError):
        return None
    return seconds if seconds > 0 else None


def _requeue_for_retry(import_queue, task, name, error, retry_after: Optional[int] = None) -> bool:
    """Re-queue a retryable task with backoff, or drop it after MAX_IMPORT_RETRIES attempts."""
    if task.retries >= MAX_IMPORT_RETRIES:
        logger.error("%s import dropped after %d attempts: %s", name, task.retries + 1, error)
        return False
    delay = (
        datetime.timedelta(seconds=retry_after)
        if retry_after
        else min(datetime.timedelta(minutes=task.retries + 1), _RETRY_BACKOFF_CAP)
    )
    retried = dataclasses.replace(
        task,
        retries=task.retries + 1,
        not_before=datetime.datetime.now(datetime.timezone.utc) + delay,
    )
    if retried not in import_queue:
        import_queue.append(retried)
    return True


def import_status_summary(app) -> Tuple[ImportStatus, Optional[str]]:
    """Fold the per-model statuses into the single status and error the UI shows."""
    statuses = app.config.get("LastImportStatus", {})
    errors = app.config.get("LastImportError", {})
    if not statuses:
        return ImportStatus.NOT_STARTED, None
    worst = max(_STATUS_SEVERITY[status] for status in statuses.values())
    detail_level = _STATUS_SEVERITY[ImportStatus.SKIPPED]
    details = "; ".join(
        f"{model}: {errors[model]}"
        for model, status in statuses.items()
        if _STATUS_SEVERITY[status] >= detail_level and errors.get(model)
    )
    worst_status = next(s for s in statuses.values() if _STATUS_SEVERITY[s] == worst)
    return worst_status, details or None


def _import_worker(app):
    import_queue = app.config["ImportQueue"]

    if not import_queue:
        return

    task = import_queue.popleft()
    if task.not_before is not None and task.not_before > datetime.datetime.now(datetime.timezone.utc):
        import_queue.append(task)
        return

    name = task.model.__name__
    logger.info("Importing %s (%d more queued)", name, len(import_queue))
    status = ImportStatus.STARTED
    error = None
    retry_after = None

    try:
        result, fetch_skipped = task.callable(start=task.start)
        with app.app_context():
            db_skipped = upsert_all(result)

        if fetch_skipped + db_skipped > 0:
            fetched = len(result) + fetch_skipped
            written = len(result) - db_skipped
            skipped = fetch_skipped + db_skipped
            status = ImportStatus.SKIPPED
            logger.warning(
                "%s import completed with skipped records (fetched=%d, written=%d, skipped=%d)",
                name,
                fetched,
                written,
                skipped,
            )
        else:
            logger.info("%s imported successfully (%d)", name, len(result))
            status = ImportStatus.SUCCESS

    except TokenRefreshError as e:
        error = str(e)
        logger.error("%s import stopped: Whoop rejected the token refresh (%s). Authorize again at /authorize.", name, e)
        status = ImportStatus.UNAUTHORIZED
        import_queue.clear()

    except requests.HTTPError as e:
        error = describe_error(e)
        status_code = getattr(e.response, "status_code", None)

        if status_code == 401:
            if not task.retried_after_401 and _refresh_after_401(app):
                logger.warning("%s import got 401 (%s), token refreshed, retrying", name, error)
                error = None
                import_queue.appendleft(dataclasses.replace(task, retried_after_401=True))
            else:
                logger.error("%s import stopped: %s. Authorize again at /authorize.", name, error)
                status = ImportStatus.UNAUTHORIZED
                import_queue.clear()
        elif status_code == 429:
            status = ImportStatus.RATE_LIMIT
            retry_after = _retry_after_seconds(e.response)
        elif status_code is not None and 500 <= status_code < 600:
            status = ImportStatus.SERVER_ERROR
        else:
            logger.error("%s import failed: %s", name, error)
            status = ImportStatus.UNEXPECTED_ERROR

    except requests.ConnectionError as e:
        error = describe_error(e)
        status = ImportStatus.CONNECTION_ERROR

    except requests.Timeout as e:
        error = describe_error(e)
        status = ImportStatus.TIMEOUT

    except Exception:
        logger.exception("%s import failed unexpectedly", name)
        error = "Unexpected error, see the logs"
        status = ImportStatus.UNEXPECTED_ERROR

    finally:
        if status in _RETRYABLE_STATUSES:
            logger.warning(
                "%s import failed, re-queued (%s, attempt %d of %d)",
                name,
                error,
                task.retries + 1,
                MAX_IMPORT_RETRIES + 1,
            )
            if not _requeue_for_retry(import_queue, task, name, error, retry_after):
                status = ImportStatus.UNEXPECTED_ERROR
                error = f"Dropped after {task.retries + 1} attempts: {error}"

        app.config.setdefault("LastImportStatus", {})[name] = status
        app.config.setdefault("LastImportError", {})[name] = error


def init_app(app):
    scheduler = BackgroundScheduler(timezone="UTC")

    scheduler.add_job(
        refresh_token_job,
        "interval",
        minutes=5,
        args=[app],
        id="refresh_token_job",
    )

    scheduler.add_job(
        _import_worker,
        "interval",
        minutes=1,
        args=[app],
        id="import_worker",
    )

    app.config["Scheduler"] = scheduler

    scheduler.start()

    with app.app_context():
        try:
            saved = load_schedule()
        except Exception:  # noqa: BLE001 - startup must not fail on a missing table
            logger.exception("Could not load import schedule")
            saved = None

    if saved:
        register_import_job(app, *saved)
        logger.info(f"Import job restored at {saved[0]:02d}:{saved[1]:02d} UTC")
