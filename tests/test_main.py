import pytest

from src.ext import database
from src.main import create_app


@pytest.fixture
def app(monkeypatch, tmp_path):
    monkeypatch.setenv("CLIENT_ID", "test-client")
    monkeypatch.setenv("CLIENT_SECRET", "test-secret")
    monkeypatch.setenv("REDIRECT_URI", "http://localhost/callback")
    monkeypatch.setenv("SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path / 'whoops.db'}")
    monkeypatch.setenv("SECRET_KEY", "test-secret-key")

    application = create_app()
    yield application
    application.config["Scheduler"].shutdown(wait=False)


def test_app_starts_and_serves_index(app):
    response = app.test_client().get("/")

    assert response.status_code == 200


def test_incremental_import_days_defaults_to_seven(app):
    assert app.config["INCREMENTAL_IMPORT_DAYS"] == 7


def test_incremental_import_days_from_env(monkeypatch, tmp_path):
    for name, value in {
        "CLIENT_ID": "id",
        "CLIENT_SECRET": "secret",
        "REDIRECT_URI": "http://localhost/callback",
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'whoops.db'}",
        "SECRET_KEY": "key",
        "FLASK_INCREMENTAL_IMPORT_DAYS": "3",
    }.items():
        monkeypatch.setenv(name, value)

    application = create_app()
    application.config["Scheduler"].shutdown(wait=False)

    assert application.config["INCREMENTAL_IMPORT_DAYS"] == 3


def test_engine_checks_connections_before_use(app):
    with app.app_context():
        assert database.db.engine.pool._pre_ping is True
