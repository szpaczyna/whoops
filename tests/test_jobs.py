from collections import deque
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import pytest
import requests
from apscheduler.schedulers.background import BackgroundScheduler
from flask import Flask

from src.ext import jobs
from src.ext.database import db
from src.ext.webui import bp
from src.models.cycle import WhoopCycle
from src.models.schedule import load_schedule, save_schedule
from src.models.workout import WhoopWorkout
from src.utils import ImportStatus, ImportTask
from src.whoop import TokenRefreshError, describe_error


class FakeClient:
    def __init__(self):
        self.tokens = {"access_token": "tok", "refresh_token": "ref"}
        self.refresh_token = MagicMock()
        self.auth_error = None

    def get_workouts(self, start=None):
        return ([], 0)

    def get_cycles(self, start=None):
        return ([], 0)

    def get_sleeps(self, start=None):
        return ([], 0)

    def get_recoveries(self, start=None):
        return ([], 0)


def _http_error(status_code, body=b"{}", method="GET", url="https://api.prod.whoop.com/developer/v2/activity/workout?limit=25"):
    response = requests.Response()
    response.status_code = status_code
    response._content = body
    response.request = requests.Request(method, url).prepare()
    return requests.HTTPError(f"{status_code}", response=response)


def _token_refresh_error():
    error = _http_error(
        400,
        b'{"error": "invalid_grant", "error_description": "The refresh token is invalid"}',
        method="POST",
        url="https://api.prod.whoop.com/oauth/oauth2/token",
    )
    return TokenRefreshError(describe_error(error), response=error.response)


def _no_tracebacks(caplog):
    return all(record.exc_info is None for record in caplog.records)


def _workout(workout_id):
    return WhoopWorkout.from_json({
        "id": workout_id,
        "created_at": "2026-11-15T10:00:00Z",
        "updated_at": "2026-11-15T10:00:00Z",
        "start": "2026-11-15T09:00:00Z",
        "end": "2026-11-15T09:30:00Z",
        "sport_name": "walking",
        "score_state": "SCORED",
        "score": {"strain": 5.0},
    })


@pytest.fixture
def app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["ImportQueue"] = deque()
    app.config["WhoopClient"] = FakeClient()
    db.init_app(app)
    app.register_blueprint(bp)
    with app.app_context():
        db.create_all()
    yield app
    scheduler = app.config.get("Scheduler")
    if isinstance(scheduler, BackgroundScheduler) and scheduler.running:
        scheduler.shutdown(wait=False)


@pytest.fixture
def paused_scheduler(app):
    scheduler = BackgroundScheduler(timezone="UTC")
    scheduler.start(paused=True)
    app.config["Scheduler"] = scheduler
    return scheduler


def test_fill_backlog_queues_full_import(app):
    app.config["Scheduler"] = MagicMock()
    jobs.fill_backlog(app)
    queue = app.config["ImportQueue"]
    assert len(queue) == 4
    assert all(task.start is None for task in queue)


def test_fill_backlog_deduplicates(app):
    app.config["Scheduler"] = MagicMock()
    jobs.fill_backlog(app)
    jobs.fill_backlog(app)
    assert len(app.config["ImportQueue"]) == 4


def test_fill_backlog_schedules_immediate_import_in_utc(app):
    app.config["Scheduler"] = MagicMock()
    jobs.fill_backlog(app)
    next_run_time = app.config["Scheduler"].get_job.return_value.modify.call_args.kwargs["next_run_time"]
    assert next_run_time.tzinfo is not None
    assert next_run_time.utcoffset() == timezone.utc.utcoffset(next_run_time)


def test_incremental_backlog_uses_configured_window(app):
    app.config["Scheduler"] = MagicMock()
    jobs.incremental_backlog(app)
    expected = datetime.now(timezone.utc) - timedelta(days=7)
    for task in app.config["ImportQueue"]:
        assert abs(task.start - expected) < timedelta(seconds=5)


def test_worker_passes_start_and_upserts(app):
    start = datetime(2026, 11, 9, tzinfo=timezone.utc)
    fetch = MagicMock(return_value=([_workout("w1")], 0))
    app.config["ImportQueue"].append(ImportTask(WhoopWorkout, fetch, start))

    jobs._import_worker(app)
    app.config["ImportQueue"].append(ImportTask(WhoopWorkout, fetch, start))
    jobs._import_worker(app)

    fetch.assert_called_with(start=start)
    assert app.config["LastImportStatus"]["WhoopWorkout"] == ImportStatus.SUCCESS
    with app.app_context():
        assert db.session.query(WhoopWorkout).count() == 1


def test_worker_401_refreshes_and_requeues(app):
    fetch = MagicMock(side_effect=_http_error(401))
    other = ImportTask(WhoopWorkout, FakeClient().get_cycles)
    queue = app.config["ImportQueue"]
    queue.extend([ImportTask(WhoopWorkout, fetch), other])

    jobs._import_worker(app)

    app.config["WhoopClient"].refresh_token.assert_called_once()
    assert len(queue) == 2
    assert queue[0].callable is fetch
    assert queue[0].retried_after_401 is True
    assert app.config["LastImportStatus"]["WhoopWorkout"] == ImportStatus.STARTED


def test_worker_401_with_failed_refresh_clears_queue(app):
    app.config["WhoopClient"].refresh_token.side_effect = _http_error(401)
    queue = app.config["ImportQueue"]
    queue.extend([ImportTask(WhoopWorkout, MagicMock(side_effect=_http_error(401))),
                  ImportTask(WhoopWorkout, FakeClient().get_cycles)])

    jobs._import_worker(app)

    assert len(queue) == 0
    assert app.config["LastImportStatus"]["WhoopWorkout"] == ImportStatus.UNAUTHORIZED


def test_worker_401_with_unreachable_token_endpoint_reports_unauthorized(app):
    app.config["WhoopClient"].refresh_token.side_effect = requests.ConnectionError("down")
    queue = app.config["ImportQueue"]
    queue.append(ImportTask(WhoopWorkout, MagicMock(side_effect=_http_error(401))))

    jobs._import_worker(app)

    assert len(queue) == 0
    assert app.config["LastImportStatus"]["WhoopWorkout"] == ImportStatus.UNAUTHORIZED


def test_worker_second_401_gives_up(app):
    queue = app.config["ImportQueue"]
    queue.append(ImportTask(WhoopWorkout, MagicMock(side_effect=_http_error(401)), retried_after_401=True))

    jobs._import_worker(app)

    app.config["WhoopClient"].refresh_token.assert_not_called()
    assert len(queue) == 0
    assert app.config["LastImportStatus"]["WhoopWorkout"] == ImportStatus.UNAUTHORIZED


def test_schedule_save_load_overwrite(app):
    with app.app_context():
        assert load_schedule() is None
        save_schedule(7, 30)
        save_schedule(8, 15)
        assert load_schedule() == (8, 15)


def test_init_app_restores_saved_schedule(app):
    with app.app_context():
        save_schedule(7, 30)
    jobs.init_app(app)
    job = app.config["Scheduler"].get_job(jobs.IMPORT_JOB_ID)
    assert job is not None
    assert job.func is jobs.incremental_backlog
    assert str(job.trigger.fields[5]) == "7"
    assert str(job.trigger.fields[6]) == "30"


def test_init_app_without_schedule_has_no_import_job(app):
    jobs.init_app(app)
    assert app.config["Scheduler"].get_job(jobs.IMPORT_JOB_ID) is None


def test_post_schedule_persists_and_registers(app, paused_scheduler):
    response = app.test_client().post("/schedule", json={"hour": 7, "minute": 30})
    assert response.status_code == 201
    assert paused_scheduler.get_job(jobs.IMPORT_JOB_ID) is not None
    with app.app_context():
        assert load_schedule() == (7, 30)


def test_manual_import_rejects_requests_without_header(app):
    response = app.test_client().post("/import")

    assert response.status_code == 403
    assert response.mimetype == "application/json"
    assert len(app.config["ImportQueue"]) == 0


def test_manual_import_with_header_queues_all_models(app):
    app.config["Scheduler"] = MagicMock()
    response = app.test_client().post("/import", headers={"X-Requested-With": "fetch"})

    assert response.status_code == 201
    assert len(app.config["ImportQueue"]) == 4


def test_post_schedule_rejects_invalid_input(app, paused_scheduler):
    response = app.test_client().post("/schedule", json={"hour": 25, "minute": 0})
    assert response.status_code == 400
    with app.app_context():
        assert load_schedule() is None


def test_status_reports_schedule(app, paused_scheduler):
    client = app.test_client()
    assert client.get("/import/status").get_json()["schedule"] is None
    client.post("/schedule", json={"hour": 7, "minute": 30})
    assert client.get("/import/status").get_json()["schedule"] == {"hour": 7, "minute": 30}


def test_delete_schedule_removes_row_and_job_idempotently(app, paused_scheduler):
    client = app.test_client()
    client.post("/schedule", json={"hour": 7, "minute": 30})

    assert client.delete("/schedule").status_code == 200
    assert client.delete("/schedule").status_code == 200

    assert paused_scheduler.get_job(jobs.IMPORT_JOB_ID) is None
    with app.app_context():
        assert load_schedule() is None


@pytest.mark.parametrize("error, expected_status", [
    (requests.ConnectionError("down"), ImportStatus.CONNECTION_ERROR),
    (requests.ReadTimeout("slow"), ImportStatus.TIMEOUT),
    (_http_error(429), ImportStatus.RATE_LIMIT),
    (_http_error(500), ImportStatus.SERVER_ERROR),
    (_http_error(503), ImportStatus.SERVER_ERROR),
])
def test_worker_retryable_error_requeues_at_end(app, error, expected_status):
    fetch = MagicMock(side_effect=error)
    queue = app.config["ImportQueue"]
    queue.extend([ImportTask(WhoopWorkout, fetch), ImportTask(WhoopWorkout, FakeClient().get_cycles)])

    jobs._import_worker(app)

    assert len(queue) == 2
    assert queue[-1].callable is fetch
    assert app.config["LastImportStatus"]["WhoopWorkout"] == expected_status


def test_worker_requeues_with_backoff(app):
    fetch = MagicMock(side_effect=_http_error(503))
    app.config["ImportQueue"].append(ImportTask(WhoopWorkout, fetch))

    jobs._import_worker(app)

    retried = app.config["ImportQueue"][0]
    assert retried.retries == 1
    assert retried.not_before > datetime.now(timezone.utc)

    jobs._import_worker(app)
    assert fetch.call_count == 1
    assert len(app.config["ImportQueue"]) == 1


def test_worker_honors_retry_after_header(app):
    error = _http_error(429)
    error.response.headers["Retry-After"] = "120"
    fetch = MagicMock(side_effect=error)
    app.config["ImportQueue"].append(ImportTask(WhoopWorkout, fetch))

    jobs._import_worker(app)

    retried = app.config["ImportQueue"][0]
    assert retried.not_before - datetime.now(timezone.utc) > timedelta(seconds=110)


def test_worker_drops_retryable_task_after_max_retries(app, caplog):
    fetch = MagicMock(side_effect=_http_error(503))
    task = ImportTask(WhoopWorkout, fetch, retries=jobs.MAX_IMPORT_RETRIES)
    app.config["ImportQueue"].append(task)

    jobs._import_worker(app)

    assert len(app.config["ImportQueue"]) == 0
    assert fetch.call_count == 1
    assert app.config["LastImportStatus"]["WhoopWorkout"] == ImportStatus.UNEXPECTED_ERROR
    assert "Dropped after" in app.config["LastImportError"]["WhoopWorkout"]
    assert "dropped after" in caplog.text


def test_worker_keeps_failure_when_next_model_succeeds(app):
    skipped = MagicMock(return_value=([], 1))
    ok = FakeClient().get_cycles
    queue = app.config["ImportQueue"]
    queue.extend([ImportTask(WhoopWorkout, skipped), ImportTask(WhoopCycle, ok)])

    jobs._import_worker(app)
    jobs._import_worker(app)

    assert app.config["LastImportStatus"]["WhoopWorkout"] == ImportStatus.SKIPPED
    assert app.config["LastImportStatus"]["WhoopCycle"] == ImportStatus.SUCCESS
    status, error = jobs.import_status_summary(app)
    assert status == ImportStatus.SKIPPED
    assert error is None


def test_import_status_summary_reports_not_started(app):
    assert jobs.import_status_summary(app) == (ImportStatus.NOT_STARTED, None)


def test_worker_skipped_when_fetch_reports_skipped(app):
    fetch = MagicMock(return_value=([], 1))
    app.config["ImportQueue"].append(ImportTask(WhoopWorkout, fetch))

    jobs._import_worker(app)

    assert app.config["LastImportStatus"]["WhoopWorkout"] == ImportStatus.SKIPPED


def test_worker_skipped_when_upsert_reports_skipped(app, monkeypatch):
    fetch = MagicMock(return_value=([_workout("w1")], 0))
    monkeypatch.setattr(jobs, "upsert_all", MagicMock(return_value=1))
    app.config["ImportQueue"].append(ImportTask(WhoopWorkout, fetch))

    jobs._import_worker(app)

    assert app.config["LastImportStatus"]["WhoopWorkout"] == ImportStatus.SKIPPED


def test_worker_rejected_token_refresh_asks_to_authorize(app, caplog):
    queue = app.config["ImportQueue"]
    queue.extend([ImportTask(WhoopWorkout, MagicMock(side_effect=_token_refresh_error())),
                  ImportTask(WhoopWorkout, FakeClient().get_cycles)])

    jobs._import_worker(app)

    assert len(queue) == 0
    assert app.config["LastImportStatus"]["WhoopWorkout"] == ImportStatus.UNAUTHORIZED
    assert app.config["LastImportError"]["WhoopWorkout"] == "400 from POST /oauth/oauth2/token: invalid_grant: The refresh token is invalid"
    assert "Authorize again at /authorize" in caplog.text
    assert _no_tracebacks(caplog)


def test_worker_server_error_logs_one_line_with_whoop_detail(app, caplog):
    app.config["ImportQueue"].append(
        ImportTask(WhoopWorkout, MagicMock(side_effect=_http_error(503, b'{"message": "Service Unavailable"}')))
    )

    jobs._import_worker(app)

    assert "503 from GET /developer/v2/activity/workout: Service Unavailable" in caplog.text
    assert _no_tracebacks(caplog)


def test_worker_unexpected_exception_keeps_traceback(app, caplog):
    app.config["ImportQueue"].append(ImportTask(WhoopWorkout, MagicMock(side_effect=KeyError("boom"))))

    jobs._import_worker(app)

    assert app.config["LastImportStatus"]["WhoopWorkout"] == ImportStatus.UNEXPECTED_ERROR
    assert any(record.exc_info for record in caplog.records)


def test_worker_success_clears_last_error(app):
    app.config["LastImportError"] = {"WhoopWorkout": "old"}
    app.config["ImportQueue"].append(ImportTask(WhoopWorkout, FakeClient().get_workouts))

    jobs._import_worker(app)

    assert app.config["LastImportError"]["WhoopWorkout"] is None


def test_refresh_token_job_logs_whoop_reason(app, caplog):
    client = app.config["WhoopClient"]
    client.ensure_fresh_token = MagicMock(side_effect=_token_refresh_error())

    jobs.refresh_token_job(app)

    assert "invalid_grant: The refresh token is invalid" in caplog.text
    assert _no_tracebacks(caplog)


def test_status_reports_rejected_authorization(app, paused_scheduler):
    app.config["WhoopClient"].auth_error = "400 from POST /oauth/oauth2/token: invalid_grant"
    app.config["LastImportStatus"] = {"WhoopCycle": ImportStatus.UNAUTHORIZED}
    app.config["LastImportError"] = {"WhoopCycle": "400 from POST /oauth/oauth2/token: invalid_grant"}

    body = app.test_client().get("/import/status").get_json()

    assert body["authorization"] == {"ok": False, "reason": "400 from POST /oauth/oauth2/token: invalid_grant"}
    assert body["last_status"] == ImportStatus.UNAUTHORIZED.value
    assert body["last_error"] == "WhoopCycle: 400 from POST /oauth/oauth2/token: invalid_grant"
