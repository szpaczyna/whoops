import logging

import requests
from apscheduler.jobstores.base import JobLookupError
from flask import (
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from sqlalchemy.exc import SQLAlchemyError

from src.ext.database import db
from src.ext.jobs import (
    IMPORT_JOB_ID,
    fill_backlog,
    import_status_summary,
    register_import_job,
    scheduled_time,
)
from src.models.cycle import WhoopCycle
from src.models.recovery import WhoopRecovery
from src.models.schedule import clear_schedule, save_schedule
from src.models.sleep import WhoopSleep
from src.models.token import save_tokens
from src.models.workout import WhoopWorkout
from src.whoop import describe_error

logger = logging.getLogger(__name__)


def index():
    """
    Retrieve data from database.
    """
    return render_template(
        "index.html",
        cycle_count=db.session.query(WhoopCycle).count(),
        sleep_count=db.session.query(WhoopSleep).count(),
        recovery_count=db.session.query(WhoopRecovery).count(),
        workout_count=db.session.query(WhoopWorkout).count(),
    )


def authorize():
    """
    Initiates the OAuth2 authorization flow by redirecting to the authorization URL.
    """

    whoo_client = current_app.config["WhoopClient"]

    return redirect(whoo_client.authorization_url(), code=302)


def callback():
    """
    Handles the OAuth2 callback and exchanges the authorization code for tokens.
    """
    code = request.args.get("code")
    state = request.args.get("state")

    expected = session.pop("oauth_state", None)
    if expected is None or state != expected:
        flash("Invalid OAuth state", "danger")
        return redirect(url_for("webui.index"))

    error = request.args.get("error")
    if error or not code:
        reason = request.args.get("error_description") or error or "no authorization code returned"
        flash(f"Authorization failed: {reason}", "danger")
        return redirect(url_for("webui.index"))

    try:
        client = current_app.config["WhoopClient"]
        client.set_tokens(code)
        save_tokens(client)
        flash("Authorized", "success")

    except requests.RequestException as e:
        flash(f"Failed to set tokens: {describe_error(e)}", "danger")
        return redirect(url_for("webui.index"))
    except SQLAlchemyError:
        db.session.rollback()
        logger.exception("Could not save Whoop tokens")
        flash("Authorized, but saving the tokens failed. Authorize again after a restart.", "danger")
        return redirect(url_for("webui.index"))

    return redirect(url_for("webui.index"))


def manual_import():
    """
    Manual retrieve and import Whoop data.
    """
    if not request.headers.get("X-Requested-With"):
        return {"message": "Import requires an X-Requested-With header"}, 403

    logger.info("Starting import via web UI")

    fill_backlog(current_app)
    return jsonify({"message": "Import tasks queued"}), 201


def schedule():
    """
    Schedule (POST) or disable (DELETE) the daily data import.
    """

    scheduler = current_app.config.get("Scheduler")

    if not scheduler:
        return {"error": "Scheduler not configured"}, 500

    if request.method == "DELETE":
        clear_schedule()
        try:
            scheduler.remove_job(IMPORT_JOB_ID)
        except JobLookupError:
            pass
        logger.info("Import job disabled")
        return {"message": "Import schedule disabled"}, 200

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {"message": "Invalid input"}, 400

    hour = data.get("hour")
    minute = data.get("minute")

    if isinstance(hour, bool) or isinstance(minute, bool):
        return {"message": "Invalid input"}, 400

    try:
        hour = int(hour)
        minute = int(minute)

        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            raise ValueError
    except (TypeError, ValueError):
        return {"message": "Invalid input"}, 400

    save_schedule(hour, minute)
    register_import_job(current_app._get_current_object(), hour, minute)  # type: ignore

    logger.info("Import job scheduled")

    return {"message": "Import scheduled successfully"}, 201


def status():
    """
    Get the status of the import queue.
    """

    import_queue = current_app.config.get("ImportQueue", [])
    last_status, last_error = import_status_summary(current_app)
    client = current_app.config["WhoopClient"]
    saved = scheduled_time(current_app.config.get("Scheduler"))

    return {
        "backlog": len(import_queue),
        "last_status": last_status.value,
        "last_error": last_error,
        "authorization": {"ok": bool(client.tokens) and client.auth_error is None, "reason": client.auth_error},
        "schedule": {"hour": saved[0], "minute": saved[1]} if saved else None,
    }, 200
