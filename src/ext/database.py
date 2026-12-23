import logging
from collections import defaultdict
from datetime import datetime
from typing import List, Optional

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.exc import DataError, IntegrityError, SQLAlchemyError

logger = logging.getLogger(__name__)

db = SQLAlchemy()


def query_all(model):
    try:
        return db.session.query(model).order_by(model.timestamp.desc()).all()
    except Exception:
        db.session.rollback()
        raise


def query_all_between(model, start: datetime, end: datetime) -> List:
    try:
        return (
            db.session.query(model)
            .filter(model.timestamp.between(start, end))
            .order_by(model.timestamp.desc())
            .all()
        )
    except Exception:
        db.session.rollback()
        raise


_PRELOAD_CHUNK = 500
# Errors caused by one bad row. Anything else (lost connection) must fail the import so it is retried.
_ROW_ERRORS = (IntegrityError, DataError)


def upsert_all(models):
    """Insert new rows and update existing ones, matched by primary key.

    If the batch violates a constraint, rows are retried one by one and the
    offending ones are logged and skipped. Returns the number of skipped rows.
    """
    skipped = 0
    models = list(models)
    try:
        _merge_batch(models)
        db.session.commit()
        return 0
    except _ROW_ERRORS as exc:
        db.session.rollback()
        logger.warning("Batch upsert failed (%s), retrying row by row", _first_line(exc))
    except Exception:
        db.session.rollback()
        raise

    for model in models:
        try:
            db.session.merge(model)
            db.session.commit()
        except _ROW_ERRORS as exc:
            db.session.rollback()
            skipped += 1
            logger.warning("Skipped %s %s: %s", type(model).__name__, _pk_of(model), _first_line(exc))
        except Exception:
            db.session.rollback()
            raise

    return skipped


def _merge_batch(models):
    by_class = defaultdict(list)
    for model in models:
        by_class[type(model)].append(model)

    for cls, items in by_class.items():
        pk_column = sa_inspect(cls).primary_key[0]
        ids = [_pk_of(m) for m in items if _pk_of(m) is not None]

        # Keep a strong reference so merge() finds the rows in the identity map
        # instead of issuing one SELECT per row.
        loaded = []
        for i in range(0, len(ids), _PRELOAD_CHUNK):
            chunk = ids[i : i + _PRELOAD_CHUNK]
            loaded.extend(db.session.query(cls).filter(pk_column.in_(chunk)).all())

        for model in items:
            db.session.merge(model)


def _pk_of(model):
    mapper = sa_inspect(type(model))
    return getattr(model, mapper.get_property_by_column(mapper.primary_key[0]).key)


def _first_line(exc) -> str:
    # The DETAIL line of the driver error echoes the whole row.
    return str(exc.orig).splitlines()[0]


def init_app(app):
    """Initializes the database extension."""
    db.init_app(app)
    with app.app_context():
        db.create_all()
        _grant_read_only_access(db.engine, app.config.get("GRAFANA_DB_USER"))


# The data tables the reporting role may read. Importing the models here would
# be circular, so keep this list in sync with their __tablename__.
DATA_TABLES = ("whoop_cycle", "whoop_recovery", "whoop_sleep", "whoop_workout")


def _grant_read_only_access(engine, role: Optional[str]) -> None:
    """Give the reporting role SELECT on the data tables; whoop_token stays unreadable."""
    if not role or engine.dialect.name != "postgresql":
        return
    if not role.replace("_", "").isalnum():
        logger.warning("Skipping the read-only grants for invalid role name %r", role)
        return
    try:
        with engine.begin() as connection:
            for table in DATA_TABLES:
                connection.execute(db.text(f'GRANT SELECT ON TABLE {table} TO "{role}"'))
    except SQLAlchemyError:
        logger.exception("Could not grant read-only access to role %r", role)
