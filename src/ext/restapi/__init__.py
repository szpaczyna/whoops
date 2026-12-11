from flask import Blueprint

from src.models import WhoopCycle, WhoopRecovery, WhoopSleep, WhoopWorkout

from .resources import model_records, user_body_measurement, user_profile


def init_app(app):
    bp = Blueprint("restapi", __name__, url_prefix="/api/v1")
    for path, endpoint, model in (
        ("/whoop/cycle", "cycle", WhoopCycle),
        ("/whoop/recovery", "recovery", WhoopRecovery),
        ("/whoop/activity/sleep", "sleep", WhoopSleep),
        ("/whoop/activity/workout", "workout", WhoopWorkout),
    ):
        bp.add_url_rule(path, endpoint=endpoint, view_func=model_records, defaults={"model": model})
    bp.add_url_rule("/whoop/user/profile", view_func=user_profile)
    bp.add_url_rule("/whoop/user/body", view_func=user_body_measurement)
    app.register_blueprint(bp)
