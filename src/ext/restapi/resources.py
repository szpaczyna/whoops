import requests
from flask import current_app, jsonify

from src.ext.restapi.utils import records_from_request


def _whoop_get(fetch):
    try:
        return jsonify(fetch())
    except requests.HTTPError as e:
        return {"message": str(e)}, e.response.status_code


def model_records(model):
    return records_from_request(model)


def user_profile():
    return _whoop_get(current_app.config["WhoopClient"].get_profile_basic)


def user_body_measurement():
    return _whoop_get(current_app.config["WhoopClient"].get_body_measurement)
