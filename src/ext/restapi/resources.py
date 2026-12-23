import requests
from flask import current_app, jsonify

from src.ext.restapi.utils import records_from_request
from src.whoop import describe_error


def _whoop_get(fetch):
    try:
        return jsonify(fetch())
    except requests.RequestException as e:
        status_code = e.response.status_code if e.response is not None else 502
        return {"message": describe_error(e)}, status_code


def model_records(model):
    return records_from_request(model)


def user_profile():
    return _whoop_get(current_app.config["WhoopClient"].get_profile_basic)


def user_body_measurement():
    return _whoop_get(current_app.config["WhoopClient"].get_body_measurement)
