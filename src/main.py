import logging
import os
from collections import deque

from flask import Flask

from src.ext import database, jobs, restapi, webui

from .whoop import WhoopClient

REQUIRED_VARS = [
    "CLIENT_ID",
    "CLIENT_SECRET",
    "REDIRECT_URI",
    "SQLALCHEMY_DATABASE_URI",
    "SECRET_KEY",
]

logger = logging.getLogger(__name__)


def _persist_tokens(app, client):
    from src.models.token import save_tokens

    try:
        with app.app_context():
            save_tokens(client)
    except Exception:  # noqa: BLE001 - the refreshed token stays usable in memory
        logger.exception("Could not persist refreshed tokens")


def create_app():
    for var in REQUIRED_VARS:
        if not os.getenv(var):
            raise EnvironmentError(f"Missing required environment variable: {var}")

    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
    )

    app = Flask(__name__)
    app.config["INCREMENTAL_IMPORT_DAYS"] = int(os.getenv("FLASK_INCREMENTAL_IMPORT_DAYS", "7"))

    app.config["ImportQueue"] = deque()
    app.config["LastImportStatus"] = {}
    app.config["LastImportError"] = {}

    app.config["WhoopClient"] = WhoopClient(
        os.getenv("CLIENT_ID", ""),
        os.getenv("CLIENT_SECRET", ""),
        on_refresh=lambda client: _persist_tokens(app, client),
    )
    app.config["REDIRECT_URI"] = os.getenv("REDIRECT_URI")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("SQLALCHEMY_DATABASE_URI")
    app.config["GRAFANA_DB_USER"] = os.getenv("GRAFANA_DB_USER")
    # Pooled connections die when PostgreSQL restarts; without a ping the next query fails.
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

    # Ensure all models are registered before create_all() runs in
    # database.init_app (otherwise new tables like whoop_token are missing).
    from src.models import schedule as _schedule  # noqa: F401
    from src.models import token as _token  # noqa: F401

    for extension in (database, webui, jobs, restapi):
        extension.init_app(app)

    # Restore persisted Whoop tokens (if any) so restarts don't force re-auth.
    with app.app_context():
        try:
            from src.models.token import load_tokens

            load_tokens(app.config["WhoopClient"])
        except Exception:  # noqa: BLE001
            logger.exception("Could not restore saved Whoop tokens")

    return app


if __name__ == "__main__":
    from waitress import serve

    serve(create_app(), host="0.0.0.0", port=5000)
