"""Read selected observations from an Apple Health XML or ZIP export."""

import math
import xml.etree.ElementTree as ET
from collections import defaultdict
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path, PurePosixPath
from zipfile import BadZipFile, ZipFile, is_zipfile


QUANTITY = "HKQuantityTypeIdentifier"
WEIGHT = {"kg": 1, "g": 0.001, "lb": 0.45359237}
BPM = {"count/min": 1, "bpm": 1, "beats/min": 1}
DISTANCE = {"km": 1, "m": 0.001, "mi": 1.609344, "yd": 0.0009144}
MINUTES = {"s": 1 / 60, "min": 1, "hr": 60, "h": 60}
QUANTITIES = {
    QUANTITY + "BodyMass": ("body_weight", "kg", WEIGHT),
    QUANTITY + "RestingHeartRate": ("resting_heart_rate", "bpm", BPM),
    QUANTITY + "VO2Max": (
        "vo2_max", "mL/kg/min", {"ml/kg/min": 1, "ml/(kg*min)": 1, "ml/min·kg": 1, "ml/(min·kg)": 1}
    ),
    QUANTITY + "StepCount": ("steps", "count", {"count": 1}),
}
SLEEP = {"sleep_duration", "sleep_start", "sleep_end"}
WORKOUT = {"workout_duration", "workout_distance", "workout_avg_heart_rate"}
SUPPORTED = sorted({metric for metric, _, _ in QUANTITIES.values()} | SLEEP | WORKOUT)
ASLEEP = {
    "HKCategoryValueSleepAnalysis" + state
    for state in ("Asleep", "AsleepUnspecified", "AsleepCore", "AsleepDeep", "AsleepREM")
}
SLEEP_GAP = timedelta(hours=2)


@contextmanager
def export_xml(path):
    if not is_zipfile(path):
        if path.suffix.lower() == ".zip":
            raise ValueError("invalid Apple Health ZIP")
        with path.open("rb") as stream:
            yield stream
        return
    try:
        with ZipFile(path) as archive:
            candidates = [
                member for member in archive.infolist()
                if PurePosixPath(member.filename).name.casefold() in {"export.xml", "导出.xml", "匯出.xml"}
            ]
            if len(candidates) != 1:
                raise ValueError("ZIP must contain one Apple Health export.xml")
            with archive.open(candidates[0]) as stream:
                yield stream
    except (BadZipFile, RuntimeError, NotImplementedError) as exc:
        raise ValueError("could not read Apple Health ZIP") from exc


def children(stream):
    try:
        events = ET.iterparse(stream, events=("start", "end"))
        _, root = next(events)
        if root.tag != "HealthData":
            raise ValueError("expected an Apple Health HealthData XML export")
        depth = 0
        for event, element in events:
            if event == "start":
                depth += 1
                continue
            if depth == 1:
                yield element
                root.remove(element)
            depth -= 1
    except (ET.ParseError, StopIteration) as exc:
        raise ValueError("invalid Apple Health XML") from exc


def timestamp(raw):
    return datetime.strptime(raw, "%Y-%m-%d %H:%M:%S %z")


def quantity(raw, unit, factors):
    factor = factors.get(unit.lower())
    if factor is None:
        raise ValueError("unsupported unit")
    value = float(raw) * factor
    if value < 0 or not math.isfinite(value):
        raise ValueError("invalid quantity")
    return round(value, 5)


def row(metric, value, unit, start, end, device, **details):
    return {
        "metric": metric, "value": value, "unit": unit,
        "day": start.date().isoformat(), "time": start.isoformat(), "end_time": end.isoformat(),
        "source": "apple_health", "device": device, **details,
    }


def workout_rows(workout, selected, since, skipped):
    start = timestamp(workout.get("startDate", ""))
    if since and start.date() < since:
        return
    end = timestamp(workout.get("endDate", ""))
    activity = workout.get("workoutActivityType", "").removeprefix("HKWorkoutActivityType")
    if end < start or not activity:
        raise ValueError("invalid workout interval or activity type")
    source = workout.get("sourceName")
    statistics = workout.findall("WorkoutStatistics")
    distance = [item for item in statistics if item.get("type", "").startswith(QUANTITY + "Distance") and "sum" in item.attrib]
    heart_rate = next((item for item in statistics if item.get("type") == QUANTITY + "HeartRate"), None)
    values = {
        "workout_duration": (workout.get("duration"), workout.get("durationUnit", ""), MINUTES, "min"),
        "workout_distance": (
            distance[0].get("sum") if len(distance) == 1 else workout.get("totalDistance"),
            distance[0].get("unit", "") if len(distance) == 1 else workout.get("totalDistanceUnit", ""),
            DISTANCE, "km",
        ),
        "workout_avg_heart_rate": (
            heart_rate.get("average") if heart_rate is not None else None,
            heart_rate.get("unit", "") if heart_rate is not None else "",
            BPM, "bpm",
        ),
    }
    for metric in sorted(selected & WORKOUT):
        raw, unit, factors, normalized_unit = values[metric]
        if raw is None:
            continue
        try:
            value = quantity(raw, unit, factors)
        except (ValueError, OverflowError):
            skipped["invalid_workout_field"] += 1
            continue
        yield row(metric, value, normalized_unit, start, end, source, activity=activity)


def sleep_sessions(intervals):
    """Combine nearby segments, counting the union of actual asleep time."""
    ordered = iter(sorted(intervals))
    start, end = next(ordered)
    duration = end - start
    for segment_start, segment_end in ordered:
        if segment_start - end > SLEEP_GAP:
            yield start, end, duration
            start, end = segment_start, segment_end
            duration = end - start
        elif segment_end > end:
            duration += segment_end - max(segment_start, end)
            end = segment_end
    yield start, end, duration


def observations(path, selected, since, source, skipped):
    sleep = defaultdict(list)
    with export_xml(Path(path)) as stream:
        for element in children(stream):
            attrs = element.attrib
            device = attrs.get("sourceName")
            if source is not None and device != source:
                continue
            if element.tag == "Workout" and selected & WORKOUT:
                try:
                    yield from workout_rows(element, selected, since, skipped)
                except (ValueError, OverflowError):
                    skipped["invalid_workout"] += 1
            if element.tag != "Record":
                continue

            kind = attrs.get("type")
            is_sleep = kind == "HKCategoryTypeIdentifierSleepAnalysis"
            mapping = QUANTITIES.get(kind)
            if is_sleep:
                if not selected & SLEEP or attrs.get("value") not in ASLEEP:
                    continue
            elif mapping is None or mapping[0] not in selected:
                continue
            try:
                start = timestamp(attrs.get("startDate", ""))
                if not is_sleep and since and start.date() < since:
                    continue
                end = timestamp(attrs.get("endDate", ""))
                if end < start:
                    raise ValueError("invalid record interval")
                if is_sleep:
                    if end > start:
                        sleep[device].append((start, end))
                    continue
                metric, unit, factors = mapping
                value = quantity(attrs.get("value", ""), attrs.get("unit", ""), factors)
                yield row(metric, value, unit, start, end, device)
            except (ValueError, OverflowError):
                skipped["invalid_record"] += 1

    for device, intervals in sleep.items():
        for start, end, duration in sleep_sessions(intervals):
            wake_day = end.date()
            if since and wake_day < since:
                continue
            values = {
                "sleep_duration": (round(duration.total_seconds() / 60, 5), "min"),
                "sleep_start": (start.strftime("%H:%M"), "HH:mm"),
                "sleep_end": (end.strftime("%H:%M"), "HH:mm"),
            }
            for metric in sorted(selected & SLEEP):
                value, unit = values[metric]
                yield row(metric, value, unit, start, end, device, day=wake_day.isoformat())
