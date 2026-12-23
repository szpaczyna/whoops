from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest
import requests
from flask import Flask

from src.ext import restapi
from src.models import WhoopCycle, WhoopRecovery, WhoopSleep, WhoopWorkout

ROUTES = [
    ("/api/v1/whoop/cycle", WhoopCycle),
    ("/api/v1/whoop/recovery", WhoopRecovery),
    ("/api/v1/whoop/activity/sleep", WhoopSleep),
    ("/api/v1/whoop/activity/workout", WhoopWorkout),
]


def _http_error(status_code, body=b"{}"):
    response = requests.Response()
    response.status_code = status_code
    response._content = body
    response.request = requests.Request(
        "GET", "https://api.prod.whoop.com/developer/v2/user/profile/basic"
    ).prepare()
    return requests.HTTPError(f"{status_code}", response=response)


@pytest.fixture(scope="module")
def app():
    app = Flask(__name__)
    restapi.init_app(app)
    return app


@pytest.fixture(scope="module")
def client(app):
    return app.test_client()


@pytest.mark.parametrize("path,model", ROUTES)
def test_records_without_range(client, path, model):
    with patch("src.ext.restapi.resources.query_all", return_value=[]) as query_all:
        resp = client.get(path)

    assert resp.status_code == 200
    assert resp.get_json() == {"records": []}
    query_all.assert_called_once_with(model)


@pytest.mark.parametrize("path,model", ROUTES)
def test_records_with_range(client, path, model):
    with patch(
        "src.ext.restapi.resources.query_all", return_value=[]
    ) as query_all:
        resp = client.get(path, query_string={"range": "3d"})

    assert resp.status_code == 200
    assert resp.get_json() == {"records": []}
    query_all.assert_called_once()
    assert query_all.call_args.args[0] is model
    assert query_all.call_args.kwargs["start"] is not None
    assert query_all.call_args.kwargs["end"] is not None


def test_invalid_range(client):
    resp = client.get("/api/v1/whoop/cycle", query_string={"range": "xd"})

    assert resp.status_code == 400


def test_profile_json_error(app):
    mock_client = MagicMock()
    mock_client.get_profile_basic.side_effect = _http_error(401)
    app.config["WhoopClient"] = mock_client
    client = app.test_client()

    resp = client.get("/api/v1/whoop/user/profile")

    assert resp.status_code == 401
    assert resp.mimetype == "application/json"
    assert isinstance(resp.get_json()["message"], str)


def test_profile_network_error_returns_502_json(app):
    mock_client = MagicMock()
    mock_client.get_profile_basic.side_effect = requests.ConnectionError("down")
    app.config["WhoopClient"] = mock_client

    resp = app.test_client().get("/api/v1/whoop/user/profile")

    assert resp.status_code == 502
    assert resp.mimetype == "application/json"
    assert resp.get_json()["message"] == "ConnectionError: down"


def test_profile_http_error_without_response_returns_502_json(app):
    mock_client = MagicMock()
    mock_client.get_profile_basic.side_effect = requests.HTTPError("503")
    app.config["WhoopClient"] = mock_client

    resp = app.test_client().get("/api/v1/whoop/user/profile")

    assert resp.status_code == 502
    assert resp.mimetype == "application/json"
    assert isinstance(resp.get_json()["message"], str)


def test_profile_http_error_returns_upstream_status_and_detail(app):
    mock_client = MagicMock()
    mock_client.get_profile_basic.side_effect = _http_error(503, b'{"message": "Service Unavailable"}')
    app.config["WhoopClient"] = mock_client

    resp = app.test_client().get("/api/v1/whoop/user/profile")

    assert resp.status_code == 503
    assert resp.mimetype == "application/json"
    assert "Service Unavailable" in resp.get_json()["message"]


def test_range_seven_days(client):
    with patch(
        "src.ext.restapi.resources.query_all", return_value=[]
    ) as query_all:
        client.get("/api/v1/whoop/cycle", query_string={"range": "7d"})

    start = query_all.call_args.kwargs["start"]
    delta = datetime.now(timezone.utc) - start
    assert abs(delta.total_seconds() - 7 * 86400) <= 2
