from unittest.mock import MagicMock, patch

import pytest
import requests
from sqlalchemy.exc import OperationalError
from flask import Flask

from src.ext.webui import bp
from src.whoop import WhoopClient


@pytest.fixture
def app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "test"
    app.config["WhoopClient"] = MagicMock()
    app.register_blueprint(bp)
    with patch("src.ext.webui.views.save_tokens"):
        yield app


def test_callback_without_prior_state_redirects(app):
    response = app.test_client().get("/callback?state=x&code=c")

    assert response.status_code == 302
    app.config["WhoopClient"].set_tokens.assert_not_called()


def test_callback_state_is_single_use(app):
    client = app.test_client()
    with client.session_transaction() as sess:
        sess["oauth_state"] = "abc"

    client.get("/callback?state=abc&code=c")
    client.get("/callback?state=abc&code=c")

    app.config["WhoopClient"].set_tokens.assert_called_once_with("c")


def test_authorize_stores_oauth_state_in_session(app):
    app.config["WhoopClient"] = WhoopClient("id", "secret")
    app.config["REDIRECT_URI"] = "http://localhost/cb"
    client = app.test_client()

    response = client.get("/authorize")

    assert response.status_code == 302
    with client.session_transaction() as sess:
        assert "oauth_state" in sess


def _client_with_state(app):
    client = app.test_client()
    with client.session_transaction() as sess:
        sess["oauth_state"] = "abc"
    return client


def test_callback_token_endpoint_unreachable_redirects(app):
    app.config["WhoopClient"].set_tokens.side_effect = requests.ConnectionError("down")

    response = _client_with_state(app).get("/callback?state=abc&code=c")

    assert response.status_code == 302


def test_callback_error_param_never_exchanges_code(app):
    response = _client_with_state(app).get("/callback?state=abc&error=access_denied&error_description=User+denied+access")

    assert response.status_code == 302
    app.config["WhoopClient"].set_tokens.assert_not_called()


def test_callback_without_code_redirects_without_token_request(app):
    response = _client_with_state(app).get("/callback?state=abc")

    assert response.status_code == 302
    app.config["WhoopClient"].set_tokens.assert_not_called()


def test_callback_database_error_redirects(app):
    with patch("src.ext.webui.views.save_tokens", side_effect=OperationalError("UPDATE", {}, Exception("gone"))), \
            patch("src.ext.webui.views.db") as db:
        response = _client_with_state(app).get("/callback?state=abc&code=c")

    assert response.status_code == 302
    db.session.rollback.assert_called_once()
