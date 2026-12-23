from datetime import datetime, timedelta, timezone

import requests
from flask import current_app, jsonify, request

from src.ext.database import query_all
from src.utils import parseRange
from src.whoop import describe_error


def _whoop_get(fetch):
    try:
        return jsonify(fetch())
    except requests.RequestException as e:
        status_code = e.response.status_code if e.response is not None else 502
        return {"message": describe_error(e)}, status_code


def model_records(model):
    range_arg = request.args.get("range")

    if not range_arg:
        records = query_all(model)
        return {"records": [r.to_dict() for r in records]}, 200

    try:
        days = parseRange(range_arg)
    except ValueError as e:
        return {"message": str(e)}, 400

    now = datetime.now(tz=timezone.utc)
    start = now - timedelta(days=days)

    records = query_all(model, start=start, end=now)

    return {"records": [r.to_dict() for r in records]}, 200


def user_profile():
    return _whoop_get(current_app.config["WhoopClient"].get_profile_basic)


def user_body_measurement():
    return _whoop_get(current_app.config["WhoopClient"].get_body_measurement)
