"""Normalize selected Health Auto Export v2 fields without retaining the raw export."""

import math
from collections import Counter
from datetime import datetime


WEIGHT_TO_KG = {"kg": 1, "g": 0.001, "lb": 0.45359237, "lbs": 0.45359237}
DISTANCE_TO_KM = {"km": 1, "m": 0.001, "mi": 1.609344, "yd": 0.0009144}
BPM = {"bpm": 1, "count/min": 1, "beats/min": 1}
VO2 = {"ml/kg/min": 1, "ml/(kg*min)": 1, "ml/(min·kg)": 1}
ENERGY_TO_KCAL = {"kcal": 1, "kj": 1 / 4.184}
MASS_TO_GRAMS = {"g": 1, "mg": 0.001, "kg": 1000}
METRICS = {
    "body_weight": ("body_weight", "kg", WEIGHT_TO_KG),
    "weight_body_mass": ("body_weight", "kg", WEIGHT_TO_KG),
    "body_mass": ("body_weight", "kg", WEIGHT_TO_KG),
    "resting_heart_rate": ("resting_heart_rate", "bpm", BPM),
    "step_count": ("steps", "count", {"count": 1, "steps": 1}),
    "vo2_max": ("vo2_max", "mL/kg/min", VO2),
    "vo2max": ("vo2_max", "mL/kg/min", VO2),
    "dietary_energy": ("nutrition_energy", "kcal", ENERGY_TO_KCAL),
    "dietary_energy_consumed": ("nutrition_energy", "kcal", ENERGY_TO_KCAL),
    "protein": ("nutrition_protein", "g", MASS_TO_GRAMS),
    "dietary_protein": ("nutrition_protein", "g", MASS_TO_GRAMS),
    "carbohydrates": ("nutrition_carbs", "g", MASS_TO_GRAMS),
    "dietary_carbohydrates": ("nutrition_carbs", "g", MASS_TO_GRAMS),
    "total_fat": ("nutrition_fat", "g", MASS_TO_GRAMS),
    "dietary_fat_total": ("nutrition_fat", "g", MASS_TO_GRAMS),
}
SLEEP_KEYS = {"sleep_duration", "sleep_start", "sleep_end"}
WORKOUT_KEYS = {"workout_duration", "workout_distance", "workout_avg_heart_rate"}
SUPPORTED = sorted({metric[0] for metric in METRICS.values()} | SLEEP_KEYS | WORKOUT_KEYS)


def timestamp(raw):
    if not isinstance(raw, str):
        raise ValueError("missing timestamp")
    return datetime.fromisoformat(raw.strip().replace("Z", "+00:00"))


def quantity(value, conversion, units):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError("invalid quantity")
    factor = conversion.get(str(units).strip().lower())
    if factor is None:
        raise ValueError("unsupported unit")
    result = round(value * factor, 5)
    if not math.isfinite(result):
        raise ValueError("invalid converted quantity")
    return result


def device_name(raw):
    if isinstance(raw, dict):
        names = [raw.get("name"), raw.get("identifier")]
        return " / ".join(name for name in names if isinstance(name, str)) or None
    return raw if isinstance(raw, str) else None


def row(metric, value, unit, when, device, **extra):
    return {
        "metric": metric,
        "value": value,
        "unit": unit,
        "day": when.date().isoformat(),
        "time": when.isoformat(),
        "source": "health_auto_export",
        "device": device,
        **extra,
    }


def sleep_rows(point, selected, skipped):
    end = point.get("sleepEnd")
    duration = point.get("totalSleep")
    if duration is None and point.get("asleep") is not None:
        stages = [point.get(stage, 0) for stage in ("asleep", "core", "deep", "rem")]
        if all(type(stage) in (int, float) and math.isfinite(stage) and stage >= 0 for stage in stages):
            duration = sum(stages)
    # A detailed sleep stage is not an overnight record.
    if duration is None and end is None:
        raise ValueError("sleep requires a daily summary")
    observed_at = timestamp(end or point.get("date"))
    values = {
        "sleep_duration": (duration, "min"),
        "sleep_start": (point.get("sleepStart"), "HH:mm"),
        "sleep_end": (end, "HH:mm"),
    }
    device = device_name(point.get("source"))
    for metric in sorted(selected & SLEEP_KEYS):
        value, unit = values[metric]
        if value is None:
            continue
        try:
            if metric == "sleep_duration":
                value = quantity(value, {"hr": 60}, "hr")
            else:
                value = timestamp(value).strftime("%H:%M")
        except (ValueError, OverflowError):
            skipped["invalid_sleep_field"] += 1
            continue
        yield row(metric, value, unit, observed_at, device)


def workout_rows(workout, selected, skipped):
    start = timestamp(workout.get("start"))
    identifier = workout.get("id")
    name = workout.get("name")
    if not isinstance(identifier, str) or not identifier or not isinstance(name, str) or not name:
        raise ValueError("workout requires a v2 id and name")
    device = device_name(workout.get("source"))
    heart_rate = workout.get("heartRate")
    average = heart_rate.get("avg") if isinstance(heart_rate, dict) else None
    quantities = {
        "workout_duration": ({"qty": workout.get("duration"), "units": "s"}, {"s": 1 / 60}, "min"),
        "workout_distance": (workout.get("distance"), DISTANCE_TO_KM, "km"),
        "workout_avg_heart_rate": (workout.get("avgHeartRate") or average, BPM, "bpm"),
    }
    for metric in sorted(selected & WORKOUT_KEYS):
        data, conversions, unit = quantities[metric]
        if not isinstance(data, dict) or data.get("qty") is None:
            continue
        try:
            value = quantity(data["qty"], conversions, data.get("units"))
        except (ValueError, OverflowError):
            skipped["unsupported_or_invalid_workout_field"] += 1
            continue
        yield row(metric, value, unit, start, device, activity=name, activity_id=identifier)


def normalize(export, selected):
    if not isinstance(export, dict):
        raise ValueError("expected a Health Auto Export JSON object")
    root = export.get("data", export)
    if not isinstance(root, dict) or not ({"metrics", "workouts"} & root.keys()):
        raise ValueError("expected metrics or workouts in the Health Auto Export file")
    metrics, workouts = root.get("metrics", []), root.get("workouts", [])
    if not isinstance(metrics, list) or not isinstance(workouts, list):
        raise ValueError("metrics and workouts must be arrays")

    rows = []
    skipped = Counter()
    for section in metrics:
        if not isinstance(section, dict) or not isinstance(section.get("name"), str):
            skipped["invalid_metric_section"] += 1
            continue
        name = section["name"].lower().replace(" ", "_")
        is_sleep = name in ("sleep_analysis", "sleepanalysis")
        mapping = METRICS.get(name)
        if is_sleep:
            if not (selected & SLEEP_KEYS):
                continue
        elif not mapping or mapping[0] not in selected:
            continue
        points = section.get("data")
        if not isinstance(points, list):
            skipped["invalid_metric_section"] += 1
            continue
        for point in points:
            try:
                if not isinstance(point, dict):
                    raise ValueError("invalid metric sample")
                if is_sleep:
                    rows.extend(sleep_rows(point, selected, skipped))
                    continue
                metric, unit, conversion = mapping
                value = point.get("qty", point.get("Avg", point.get("value")))
                units = point.get("units", section.get("units"))
                normalized = quantity(value, conversion, units)
                when = timestamp(point.get("date") or point.get("start"))
                rows.append(row(metric, normalized, unit, when, device_name(point.get("source"))))
            except (ValueError, OverflowError):
                skipped["unsupported_or_invalid_metric_sample"] += 1

    if selected & WORKOUT_KEYS:
        for workout in workouts:
            try:
                if not isinstance(workout, dict):
                    raise ValueError("invalid workout")
                rows.extend(workout_rows(workout, selected, skipped))
            except (ValueError, OverflowError):
                skipped["unsupported_or_invalid_workout"] += 1
    return rows, dict(skipped)
