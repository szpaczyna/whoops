from datetime import datetime, timezone

from sqlalchemy import BigInteger

from src.models.cycle import WhoopCycle
from src.models.sleep import WhoopSleep
from src.models.recovery import WhoopRecovery
from src.models.workout import WhoopWorkout


def test_active_cycle_without_end():
    data = {
        "id": 1,
        "created_at": "2026-10-31T10:00:00Z",
        "updated_at": "2026-10-31T10:00:00Z",
        "start": "2026-10-31T09:00:00Z",
        "end": None,
        "timezone_offset": "Z",
        "score_state": "PENDING_SCORE",
        "score": {"strain": 0, "kilojoule": 0, "average_heart_rate": 0, "max_heart_rate": 0},
    }
    cycle = WhoopCycle.from_json(data)
    assert cycle.id == 1
    assert cycle.timestamp == datetime(2026, 10, 31, 10, tzinfo=timezone.utc)
    assert cycle.end is None
    assert cycle.score_state == "PENDING_SCORE"


def test_recovery_without_spo2_and_skin_temp():
    from src.models.recovery import WhoopRecovery

    data = {
        "sleep_id": "7e6ed812-e80d-4bbf-9f7a-9fd19a84e47e",
        "cycle_id": 1900645906,
        "user_id": 29791235,
        "created_at": "2026-10-25T03:25:37.286Z",
        "updated_at": "2026-10-25T06:10:27.431Z",
        "score_state": "SCORED",
        "score": {
            "user_calibrating": False,
            "recovery_score": 99,
            "resting_heart_rate": 62,
            "hrv_rmssd_milli": 48.06833,
            "spo2_percentage": None,
        },
    }
    recovery = WhoopRecovery.from_json(data)
    assert recovery.spo2_perc is None
    assert recovery.skin_temp_celsius is None


def test_sleep_with_null_score_and_missing_updated_at():
    data = {
        "id": "sleep-1",
        "cycle_id": 1,
        "created_at": "2026-10-31T10:00:00Z",
        "start": "2026-10-31T09:00:00Z",
        "end": "2026-10-31T10:00:00Z",
        "score": None,
    }
    sleep = WhoopSleep.from_json(data)
    assert sleep.respiratory_rate is None
    assert sleep.performance_perc is None
    assert sleep.consistency_perc is None
    assert sleep.efficiency_perc is None
    assert sleep.total_in_bed_ms is None
    assert sleep.updated_at is None


def test_sleep_with_null_stage_summary_and_sleep_needed():
    data = {
        "id": "sleep-2",
        "cycle_id": 1,
        "created_at": "2026-10-31T10:00:00Z",
        "start": "2026-10-31T09:00:00Z",
        "end": "2026-10-31T10:00:00Z",
        "score": {"stage_summary": None, "sleep_needed": None},
    }
    sleep = WhoopSleep.from_json(data)
    assert sleep.total_in_bed_ms is None
    assert sleep.total_awake_ms is None
    assert sleep.sleep_needed_baseline_ms is None
    assert sleep.sleep_debt_ms is None


def test_cycle_missing_updated_at_falls_back_to_created_at():
    data = {
        "id": 1,
        "created_at": "2026-10-31T10:00:00Z",
        "start": "2026-10-31T09:00:00Z",
        "end": "2026-10-31T10:00:00Z",
        "timezone_offset": "Z",
        "score_state": "SCORED",
        "score": {"strain": 0, "kilojoule": 0, "average_heart_rate": 0, "max_heart_rate": 0},
    }
    cycle = WhoopCycle.from_json(data)
    assert cycle.updated_at == cycle.timestamp


def test_cycle_with_null_score_values_defaults_to_zero():
    data = {
        "id": 1,
        "created_at": "2026-10-31T10:00:00Z",
        "start": "2026-10-31T09:00:00Z",
        "end": "2026-10-31T10:00:00Z",
        "timezone_offset": "Z",
        "score_state": "SCORED",
        "score": {"strain": None, "kilojoule": None, "average_heart_rate": None, "max_heart_rate": None},
    }
    cycle = WhoopCycle.from_json(data)
    assert cycle.strain == 0
    assert cycle.kilojoule == 0
    assert cycle.avg_heart_rate == 0
    assert cycle.max_heart_rate == 0


def test_recovery_missing_updated_at_falls_back_to_created_at():
    data = {
        "sleep_id": "7e6ed812-e80d-4bbf-9f7a-9fd19a84e47e",
        "cycle_id": 1900645906,
        "user_id": 29791235,
        "created_at": "2026-10-25T03:25:37.286Z",
        "score_state": "SCORED",
        "score": {
            "user_calibrating": False,
            "recovery_score": 99,
            "resting_heart_rate": 62,
            "hrv_rmssd_milli": 48.06833,
        },
    }
    recovery = WhoopRecovery.from_json(data)
    assert recovery.updated_at == recovery.timestamp


def test_workout_missing_sport_name_is_none():
    data = {
        "id": "workout-1",
        "created_at": "2026-10-31T10:00:00Z",
        "start": "2026-10-31T09:00:00Z",
        "end": "2026-10-31T10:00:00Z",
    }
    workout = WhoopWorkout.from_json(data)
    assert workout.sport_name is None


def test_workout_user_id_supports_values_above_32bit_range():
    assert isinstance(WhoopWorkout.__table__.columns["user_id"].type, BigInteger)

    data = {
        "id": "workout-big",
        "user_id": 2**31 + 5,
        "created_at": "2026-10-31T10:00:00Z",
        "updated_at": "2026-10-31T10:00:00Z",
        "start": "2026-10-31T09:00:00Z",
        "end": "2026-10-31T10:00:00Z",
    }
    workout = WhoopWorkout.from_json(data)
    assert workout.user_id == 2**31 + 5


def test_cycle_to_dict_round_trip():
    data = {
        "id": 42,
        "user_id": 29791235,
        "created_at": "2026-10-31T10:00:00Z",
        "updated_at": "2026-10-31T11:00:00Z",
        "start": "2026-10-31T09:00:00Z",
        "end": "2026-10-31T10:00:00Z",
        "timezone_offset": "Z",
        "score_state": "SCORED",
        "score": {"strain": 8.4, "kilojoule": 500.2, "average_heart_rate": 120, "max_heart_rate": 165},
        "step_count": 8000,
    }
    cycle = WhoopCycle.from_json(data)
    rebuilt = WhoopCycle.from_json(cycle.to_dict())

    assert rebuilt.id == cycle.id
    assert rebuilt.user_id == cycle.user_id
    assert rebuilt.timestamp == cycle.timestamp
    assert rebuilt.updated_at == cycle.updated_at
    assert rebuilt.start == cycle.start
    assert rebuilt.end == cycle.end
    assert rebuilt.strain == cycle.strain
    assert rebuilt.step_count == cycle.step_count


def test_sleep_to_dict_round_trip():
    data = {
        "id": "sleep-1",
        "user_id": 29791235,
        "cycle_id": 1900645906,
        "created_at": "2026-10-31T10:00:00Z",
        "updated_at": "2026-10-31T11:00:00Z",
        "start": "2026-10-31T01:00:00Z",
        "end": "2026-10-31T09:00:00Z",
        "timezone_offset": "+01:00",
        "nap": False,
        "score_state": "SCORED",
        "score": {
            "respiratory_rate": 15.2,
            "sleep_performance_percentage": 90,
            "sleep_consistency_percentage": 88,
            "sleep_efficiency_percentage": 95,
            "stage_summary": {"total_in_bed_time_milli": 28800000, "sleep_cycle_count": 5},
            "sleep_needed": {"baseline_milli": 27000000, "need_from_sleep_debt_milli": 1800000},
        },
    }
    sleep = WhoopSleep.from_json(data)
    rebuilt = WhoopSleep.from_json(sleep.to_dict())

    assert rebuilt.id == sleep.id
    assert rebuilt.user_id == sleep.user_id
    assert rebuilt.cycle_id == sleep.cycle_id
    assert rebuilt.updated_at == sleep.updated_at
    assert rebuilt.respiratory_rate == sleep.respiratory_rate
    assert rebuilt.performance_perc == sleep.performance_perc
    assert rebuilt.total_in_bed_ms == sleep.total_in_bed_ms
    assert rebuilt.sleep_needed_baseline_ms == sleep.sleep_needed_baseline_ms


def test_recovery_to_dict_round_trip():
    data = {
        "sleep_id": "7e6ed812-e80d-4bbf-9f7a-9fd19a84e47e",
        "cycle_id": 1900645906,
        "user_id": 29791235,
        "created_at": "2026-10-25T03:25:37.286Z",
        "updated_at": "2026-10-25T06:10:27.431Z",
        "score_state": "SCORED",
        "score": {
            "user_calibrating": False,
            "recovery_score": 99,
            "resting_heart_rate": 62,
            "hrv_rmssd_milli": 48.06833,
            "spo2_percentage": 97.5,
            "skin_temp_celsius": 0.1,
        },
    }
    recovery = WhoopRecovery.from_json(data)
    rebuilt = WhoopRecovery.from_json(recovery.to_dict())

    assert rebuilt.sleep_id == recovery.sleep_id
    assert rebuilt.cycle_id == recovery.cycle_id
    assert rebuilt.user_id == recovery.user_id
    assert rebuilt.updated_at == recovery.updated_at
    assert rebuilt.recovery_score == recovery.recovery_score
    assert rebuilt.spo2_perc == recovery.spo2_perc


def test_workout_to_dict_round_trip():
    data = {
        "id": "workout-1",
        "user_id": 2**31 + 5,
        "created_at": "2026-10-31T10:00:00Z",
        "updated_at": "2026-10-31T11:00:00Z",
        "start": "2026-10-31T09:00:00Z",
        "end": "2026-10-31T10:00:00Z",
        "timezone_offset": "+01:00",
        "sport_name": "walking",
        "score_state": "SCORED",
        "score": {
            "strain": 5.0,
            "average_heart_rate": 100,
            "max_heart_rate": 130,
            "kilojoule": 200.5,
            "percent_recorded": 92.5,
            "distance_meter": 5000,
            "altitude_gain_meter": 30,
            "altitude_change_meter": 10,
            "zone_durations": {"zone_zero_milli": 600000, "zone_one_milli": 1200000},
        },
    }
    workout = WhoopWorkout.from_json(data)
    rebuilt = WhoopWorkout.from_json(workout.to_dict())

    assert rebuilt.user_id == workout.user_id == 2**31 + 5
    assert rebuilt.timestamp == workout.timestamp
    assert rebuilt.updated_at == workout.updated_at
    assert rebuilt.sport_name == workout.sport_name
    assert rebuilt.strain == workout.strain
    assert rebuilt.zone_one_milli == workout.zone_one_milli
