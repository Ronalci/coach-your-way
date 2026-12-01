#!/usr/bin/env python3
"""Local goal configuration and observation storage for Coach Your Way."""

import argparse
import hashlib
import json
import math
import os
import re
import sqlite3
import sys
from collections import Counter
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

from health_auto_export import SUPPORTED, normalize


METRIC_KEY = re.compile(r"[a-z][a-z0-9_]{0,63}")
SCHEMA = """
CREATE TABLE IF NOT EXISTS profile (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    revision INTEGER NOT NULL,
    payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS observations (
    id TEXT PRIMARY KEY,
    day TEXT NOT NULL,
    metric TEXT NOT NULL,
    payload TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS observations_by_day ON observations (day, metric, id);
"""


def dump_json(payload):
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, allow_nan=False)


def read_json(path):
    if path == "-":
        return json.load(sys.stdin)
    with Path(path).open(encoding="utf-8-sig") as handle:
        return json.load(handle)


def text(value, label, allow_empty=False):
    if not isinstance(value, str) or (not value.strip() and not allow_empty):
        raise ValueError(f"{label} must be a string")
    return value.strip()


def strings(values, label):
    if not isinstance(values, list):
        raise ValueError(f"{label} must be an array")
    return [text(value, label) for value in values]


def metric_key(value):
    if not isinstance(value, str) or not METRIC_KEY.fullmatch(value):
        raise ValueError("metric keys must be 1–64 lowercase letters, digits or underscores, starting with a letter")
    return value


def calendar_day(value):
    if not isinstance(value, str):
        raise ValueError("day must use YYYY-MM-DD")
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        raise ValueError("day must use YYYY-MM-DD") from None
    if parsed.isoformat() != value:
        raise ValueError("day must use YYYY-MM-DD")
    return parsed


def integer_range(value, label, limit):
    if type(value) is not int or not 1 <= value <= limit:
        raise ValueError(f"{label} must be an integer from 1 to {limit}")
    return value


def validate_profile(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get("goals"), list):
        raise ValueError("profile must have a goals array")
    if payload.keys() - {"goals", "guardrails", "constraints", "review_days"}:
        raise ValueError("unrecognized profile fields")
    goals = []
    for goal in payload["goals"]:
        if not isinstance(goal, dict) or goal.keys() - {"name", "metrics", "target", "rules", "active"}:
            raise ValueError("each goal needs name and metrics, optionally target, rules and active")
        active = goal.get("active", True)
        if not isinstance(active, bool):
            raise ValueError("goal active must be a boolean")
        goals.append({
            "name": text(goal.get("name"), "goal name"),
            "target": text(goal.get("target", ""), "target", allow_empty=True),
            "metrics": list(dict.fromkeys(metric_key(key) for key in strings(goal.get("metrics"), "metrics"))),
            "rules": strings(goal.get("rules", []), "rules"),
            "active": active,
        })
    return {
        "goals": goals,
        "guardrails": strings(payload.get("guardrails", []), "guardrails"),
        "constraints": strings(payload.get("constraints", []), "constraints"),
        "review_days": integer_range(payload.get("review_days", 7), "review_days", 366),
    }


def profile_state(database):
    row = database.execute("SELECT revision, payload FROM profile WHERE id = 1").fetchone()
    if row is None:
        return {"revision": 0, "profile": validate_profile({"goals": []})}
    return {"revision": row[0], "profile": json.loads(row[1])}


def save_profile(database, payload, expect_revision):
    profile = validate_profile(payload)
    with database:
        database.execute("BEGIN IMMEDIATE")
        current = profile_state(database)
        if current["revision"] != expect_revision:
            raise ValueError("profile revision changed; read profile and merge before retrying")
        revision = expect_revision + 1
        database.execute(
            "INSERT INTO profile VALUES (1, ?, ?) ON CONFLICT(id) DO UPDATE "
            "SET revision = excluded.revision, payload = excluded.payload",
            (revision, dump_json(profile)),
        )
    return {"revision": revision, "profile": profile}


def observation_id(namespace, identity):
    digest = hashlib.sha256(dump_json(identity).encode("utf-8")).hexdigest()
    return f"{namespace}:{digest}"


def manual_observation(item):
    if not isinstance(item, dict) or item.keys() - {"id", "day", "metric", "value", "unit", "note"}:
        raise ValueError("log entries need day, metric and value; optional fields are id, unit and note")
    value = item.get("value")
    if type(value) not in (bool, int, float, str) or (type(value) is float and not math.isfinite(value)):
        raise ValueError("value must be a finite number, boolean or text")
    if isinstance(value, str):
        value = text(value, "value")
    result = {
        "day": calendar_day(item.get("day")).isoformat(),
        "metric": metric_key(item.get("metric")),
        "value": value,
        "unit": text(item.get("unit", ""), "unit", allow_empty=True),
        "source": "manual",
    }
    if "note" in item:
        result["note"] = text(item["note"], "note", allow_empty=True)
    if "id" in item:
        result["entry_id"] = text(item["id"], "id")
    result["id"] = observation_id("manual", result.get("entry_id", result))
    return result


def imported_observation(row):
    workout = row.get("activity_id")
    identity = [row["metric"], workout] if workout else [
        row["metric"], row["time"], row["device"]
    ]
    return {**row, "id": observation_id("hae", identity)}


def write_observations(database, rows):
    database.executemany(
        "INSERT INTO observations VALUES (?, ?, ?, ?) ON CONFLICT(id) DO UPDATE "
        "SET day = excluded.day, metric = excluded.metric, payload = excluded.payload",
        ((row["id"], row["day"], row["metric"], dump_json(row)) for row in rows),
    )


def save_observations(database, rows):
    with database:
        write_observations(database, rows)


def summary(database, args):
    as_of = calendar_day(args.as_of)
    # Keep profile and selected observations on the same snapshot.
    database.execute("BEGIN")
    state = profile_state(database)
    days = integer_range(args.days if args.days is not None else state["profile"]["review_days"], "days", 366)
    start = as_of - timedelta(days=days - 1)
    tracked = [
        metric
        for goal in state["profile"]["goals"] if goal.get("active", True)
        for metric in goal["metrics"]
    ]
    selected = list(dict.fromkeys(args.metric or tracked))
    sql = "SELECT payload FROM observations WHERE day BETWEEN ? AND ?"
    parameters = [start.isoformat(), as_of.isoformat()]
    if not args.all and selected:
        # Filtering before reading payloads avoids loading unrelated personal data.
        placeholders = ", ".join("?" for _ in selected)
        sql += f" AND metric IN ({placeholders})"
        parameters.extend(selected)
    elif not args.all:
        sql += " AND 0"
    sql += " ORDER BY day, metric, id"
    observations = [json.loads(row[0]) for row in database.execute(sql, parameters)]
    counts = Counter(item["metric"] for item in observations)
    return {
        **({} if args.observations_only else state),
        "from": start.isoformat(),
        "through": as_of.isoformat(),
        "metrics": dict(counts) if args.all else {metric: counts[metric] for metric in selected},
        "observations": observations,
    }


def parser():
    main = argparse.ArgumentParser(description=__doc__)
    main.add_argument("--workspace", required=True, type=Path, help="private directory for coach.sqlite3")
    commands = main.add_subparsers(dest="command", required=True)
    commands.add_parser("profile", help="show the current goal configuration")
    save = commands.add_parser("save-profile", help="replace the goal configuration")
    save.add_argument("--expect-revision", type=int, required=True)
    save.add_argument("path", help="JSON file or - for stdin")
    log = commands.add_parser("log", help="save one or more manual observations")
    log.add_argument("path", help="JSON file or - for stdin")
    export = commands.add_parser("import-hae", help="import explicitly selected Health Auto Export v2 observations")
    export.add_argument("path", help="JSON file or - for stdin")
    export.add_argument("--metric", action="append", required=True, choices=SUPPORTED)
    export.add_argument("--preview", action="store_true")
    report = commands.add_parser("summary", help="show the selected observations within a date window")
    report.add_argument("--days", type=int, help="window length, defaults to the profile's review interval")
    report.add_argument("--as-of", default=date.today().isoformat())
    scope = report.add_mutually_exclusive_group()
    scope.add_argument("--metric", action="append", type=metric_key)
    scope.add_argument("--all", action="store_true")
    report.add_argument("--observations-only", action="store_true", help="omit the coaching profile")
    return main


def run(args):
    rows = []
    skipped = {}
    if args.command == "import-hae":
        samples, skipped = normalize(read_json(args.path), set(args.metric))
        # Use the last row for a duplicate identity within the same file.
        rows = list({row["id"]: row for row in map(imported_observation, samples)}.values())
        result = {
            "metrics": {key: sum(row["metric"] == key for row in rows) for key in dict.fromkeys(args.metric)},
            "skipped": skipped,
            "records": len(rows),
            "preview": args.preview,
        }
        if args.preview:
            return result
    elif args.command == "log":
        data = read_json(args.path)
        entries = data if isinstance(data, list) else [data]
        rows = [manual_observation(item) for item in entries]
    elif args.command == "save-profile":
        payload = read_json(args.path)

    args.workspace.mkdir(parents=True, exist_ok=True, mode=0o700)
    database_path = args.workspace / "coach.sqlite3"
    os.close(os.open(database_path, os.O_CREAT | os.O_RDWR, 0o600))
    with closing(sqlite3.connect(database_path)) as database:
        database.executescript(SCHEMA)
        if args.command == "profile":
            return profile_state(database)
        if args.command == "save-profile":
            return save_profile(database, payload, args.expect_revision)
        if args.command == "summary":
            return summary(database, args)
        save_observations(database, rows)
        if args.command == "import-hae":
            return result
        return {"records": len(rows)}


def main():
    try:
        result = run(parser().parse_args())
    except json.JSONDecodeError as exc:
        print(f"error: invalid JSON on line {exc.lineno}", file=sys.stderr)
        return 1
    except (OSError, sqlite3.Error) as exc:
        print(f"error: could not access local workspace or input ({type(exc).__name__})", file=sys.stderr)
        return 1
    except (ValueError, OverflowError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(dump_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
