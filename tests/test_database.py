import pytest
from sqlalchemy import event
from sqlalchemy.exc import DataError, SQLAlchemyError

from src.ext.database import DATA_TABLES, db, query_all, upsert_all, _grant_read_only_access


class Item(db.Model):
    __tablename__ = "item"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)


class Record(db.Model):
    __tablename__ = "record"
    id = db.Column(db.String(36), primary_key=True)
    score_state = db.Column(db.String(15), nullable=True)


class Stamped(db.Model):
    __tablename__ = "stamped"
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime(timezone=True), nullable=False, index=True)


@pytest.fixture
def app():
    app = __import__("flask").Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)
    with app.app_context():
        db.create_all()
    yield app


def _select_counter():
    statements = []

    def _count(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("SELECT"):
            statements.append(statement)

    return statements, _count


def test_upsert_all_commits_all_rows(app):
    with app.app_context():
        assert upsert_all([Item(name="a"), Item(name="b")]) == 0
        assert db.session.query(Item).count() == 2


def test_upsert_all_is_idempotent(app):
    with app.app_context():
        upsert_all([Record(id="1", score_state="SCORED")])
        upsert_all([Record(id="1", score_state="SCORED")])
        assert db.session.query(Record).count() == 1


def test_upsert_all_updates_existing_rows(app):
    with app.app_context():
        upsert_all([Record(id="1", score_state="PENDING_SCORE")])
        upsert_all([Record(id="1", score_state="SCORED")])
        db.session.expire_all()
        assert db.session.get(Record, "1").score_state == "SCORED"


def test_upsert_all_mixed_batch(app):
    with app.app_context():
        upsert_all([Record(id="1", score_state="PENDING_SCORE")])
        upsert_all([Record(id="1", score_state="SCORED"), Record(id="2", score_state="SCORED")])
        db.session.expire_all()
        rows = {r.id: r.score_state for r in db.session.query(Record).all()}
        assert rows == {"1": "SCORED", "2": "SCORED"}


def test_upsert_all_duplicate_ids_in_one_batch(app):
    with app.app_context():
        upsert_all([Record(id="1", score_state="PENDING_SCORE"), Record(id="1", score_state="SCORED")])
        db.session.expire_all()
        assert db.session.get(Record, "1").score_state == "SCORED"


def test_upsert_all_preloads_existing_rows_in_one_select(app):
    with app.app_context():
        upsert_all([Record(id=str(i)) for i in range(50)])
        db.session.expire_all()

        statements, counter = _select_counter()
        event.listen(db.engine, "before_cursor_execute", counter)
        try:
            upsert_all([Record(id=str(i), score_state="SCORED") for i in range(50)])
        finally:
            event.remove(db.engine, "before_cursor_execute", counter)

        assert len(statements) == 1


def test_upsert_all_rolls_back_and_raises(app, monkeypatch):
    with app.app_context():
        upsert_all([Item(name="a")])
        monkeypatch.setattr(db.session, "merge", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
        with pytest.raises(RuntimeError):
            upsert_all([Item(name="b")])
        monkeypatch.undo()
        assert db.session.query(Item).count() == 1


def test_upsert_all_skips_rows_that_violate_constraints(app, caplog):
    with app.app_context():
        upsert_all([Item(name="a")])
        assert upsert_all([Item(name="b"), Item(name="a"), Item(name="c")]) == 1
        assert sorted(i.name for i in db.session.query(Item).all()) == ["a", "b", "c"]
    assert "Skipped Item" in caplog.text


def test_upsert_all_null_in_not_null_column_keeps_other_rows(app, caplog):
    with app.app_context():
        assert upsert_all([Record(id="1"), Item(name=None), Record(id="2")]) == 1
        assert db.session.query(Record).count() == 2
        assert db.session.query(Item).count() == 0
    assert "Skipped Item" in caplog.text


def test_upsert_all_skips_rows_with_invalid_data(app, monkeypatch, caplog):
    merge = db.session.merge

    def fake_merge(model, *args, **kwargs):
        if getattr(model, "name", None) == "too long":
            raise DataError("INSERT", {}, Exception("value too long for type character varying(32)"))
        return merge(model, *args, **kwargs)

    with app.app_context():
        monkeypatch.setattr(db.session, "merge", fake_merge)
        assert upsert_all([Item(name="a"), Item(name="too long"), Item(name="b")]) == 1
        monkeypatch.undo()
        assert sorted(i.name for i in db.session.query(Item).all()) == ["a", "b"]
    assert "value too long" in caplog.text


def test_grant_read_only_access_skips_sqlite_and_missing_role(app):
    with app.app_context():
        _grant_read_only_access(db.engine, None)  # no role configured
        _grant_read_only_access(db.engine, "grafana")  # sqlite engine: postgres-only feature


def test_grant_read_only_access_grants_only_data_tables():
    from unittest.mock import MagicMock

    engine = MagicMock()
    engine.dialect.name = "postgresql"
    connection = engine.begin.return_value.__enter__.return_value

    _grant_read_only_access(engine, "grafana")

    statements = [call.args[0].text for call in connection.execute.call_args_list]
    assert statements == [f'GRANT SELECT ON TABLE {table} TO "grafana"' for table in DATA_TABLES]


def test_grant_read_only_access_rejects_unsafe_role_names():
    from unittest.mock import MagicMock

    engine = MagicMock()
    engine.dialect.name = "postgresql"

    _grant_read_only_access(engine, 'grafana"; DROP TABLE whoop_token; --')

    engine.begin.assert_not_called()


def test_grant_read_only_access_failure_does_not_raise():
    from unittest.mock import MagicMock

    engine = MagicMock()
    engine.dialect.name = "postgresql"
    engine.begin.side_effect = SQLAlchemyError("role does not exist")

    _grant_read_only_access(engine, "grafana")


def test_query_all_orders_newest_first(app):
    from datetime import datetime, timezone

    with app.app_context():
        upsert_all(
            [
                Stamped(id=1, timestamp=datetime(2026, 11, 1, tzinfo=timezone.utc)),
                Stamped(id=2, timestamp=datetime(2026, 11, 3, tzinfo=timezone.utc)),
                Stamped(id=3, timestamp=datetime(2026, 11, 2, tzinfo=timezone.utc)),
            ]
        )
        assert [s.id for s in query_all(Stamped)] == [2, 3, 1]


def test_query_all_with_window_filters_and_orders(app):
    from datetime import datetime, timezone

    with app.app_context():
        upsert_all(
            [
                Stamped(id=1, timestamp=datetime(2026, 11, 1, tzinfo=timezone.utc)),
                Stamped(id=2, timestamp=datetime(2026, 11, 3, tzinfo=timezone.utc)),
                Stamped(id=3, timestamp=datetime(2026, 11, 2, tzinfo=timezone.utc)),
            ]
        )
        start = datetime(2026, 11, 2, tzinfo=timezone.utc)
        end = datetime(2026, 11, 3, tzinfo=timezone.utc)
        assert [s.id for s in query_all(Stamped, start=start, end=end)] == [2, 3]


def test_first_line_survives_an_empty_driver_error():
    from src.ext.database import _first_line

    exc = DataError("INSERT", {}, Exception(""))
    assert _first_line(exc) == "Exception"
