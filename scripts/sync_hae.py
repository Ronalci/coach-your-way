#!/usr/bin/env python3
"""Import selected Health Auto Export metrics from local automation folders."""

import argparse
import json
import os
import sqlite3
import sys
from collections import Counter
from contextlib import closing
from pathlib import Path

from coach import SCHEMA, dump_json, imported_observation, read_json, write_observations
from health_auto_export import SUPPORTED, normalize


SYNC_SCHEMA = """
CREATE TABLE IF NOT EXISTS hae_sync_config (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS hae_sync_files (
    path TEXT PRIMARY KEY,
    stamp TEXT NOT NULL
);
"""


def settings(database):
    row = database.execute("SELECT payload FROM hae_sync_config WHERE id = 1").fetchone()
    return json.loads(row[0]) if row else None


def configure(database, folders, metrics):
    paths = [Path(folder).expanduser().resolve() for folder in folders]
    if not all(path.is_dir() for path in paths):
        raise ValueError("each automation folder must exist locally")
    config = {"folders": sorted(set(map(str, paths))), "metrics": sorted(set(metrics))}
    with database:
        database.execute("BEGIN IMMEDIATE")
        if settings(database) != config:
            database.execute("DELETE FROM hae_sync_files")
            database.execute(
                "INSERT INTO hae_sync_config VALUES (1, ?) ON CONFLICT(id) DO UPDATE SET payload = excluded.payload",
                (dump_json(config),),
            )
    return {"status": "configured", "folders": len(config["folders"]), "metrics": config["metrics"]}


def file_stamp(path):
    stat = path.stat()
    return stat.st_mtime_ns, stat.st_size, stat.st_ctime_ns


def scan(folders, result):
    files = []
    for folder in map(Path, folders):
        try:
            candidates = list(folder.iterdir())
        except OSError:
            result["unavailable_folders"] += 1
            continue
        for path in candidates:
            if path.suffix.lower() != ".json" or path.is_symlink():
                continue
            try:
                if path.is_file():
                    files.append((file_stamp(path), str(path)))
            except OSError:
                result["retry_files"] += 1
    return sorted(files)


def sync(database):
    with database:
        database.execute("BEGIN IMMEDIATE")
        config = settings(database)
        if config is None:
            return {"status": "not_configured"}

        result = {
            "status": "configured", "imported_files": 0, "unchanged_files": 0, "retry_files": 0,
            "unavailable_folders": 0, "observations": 0, "skipped": Counter(),
        }
        selected = set(config["metrics"])
        for stamp, path in scan(config["folders"], result):
            key = dump_json(stamp)
            previous = database.execute("SELECT stamp FROM hae_sync_files WHERE path = ?", (path,)).fetchone()
            if previous and previous[0] == key:
                result["unchanged_files"] += 1
                continue
            try:
                raw = read_json(path)
                rows, skipped = normalize(raw, selected)
                if file_stamp(Path(path)) != stamp:
                    result["retry_files"] += 1
                    continue
            except (OSError, UnicodeError, ValueError):
                result["retry_files"] += 1
                continue
            write_observations(database, map(imported_observation, rows))
            database.execute(
                "INSERT INTO hae_sync_files VALUES (?, ?) ON CONFLICT(path) DO UPDATE SET stamp = excluded.stamp",
                (path, key),
            )
            result["imported_files"] += 1
            result["observations"] += len(rows)
            result["skipped"].update(skipped)
    return result


def run(args):
    workspace = args.workspace.expanduser()
    database_path = workspace / "coach.sqlite3"
    if args.command == "sync" and not database_path.is_file():
        return {"status": "not_configured"}

    workspace.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.close(os.open(database_path, os.O_CREAT | os.O_RDWR, 0o600))
    with closing(sqlite3.connect(database_path)) as database:
        database.executescript(SCHEMA + SYNC_SCHEMA)
        if args.command == "configure":
            return configure(database, args.folder, args.metric)
        if args.command == "disable":
            with database:
                database.execute("DELETE FROM hae_sync_config")
                database.execute("DELETE FROM hae_sync_files")
            return {"status": "disabled"}
        return sync(database)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True, help="private coach workspace")
    commands = parser.add_subparsers(dest="command", required=True)
    setup = commands.add_parser("configure", help="remember the automation folders and permitted metrics")
    setup.add_argument("--folder", action="append", required=True)
    setup.add_argument("--metric", action="append", choices=SUPPORTED, required=True)
    commands.add_parser("sync", help="import new or updated automation files")
    commands.add_parser("disable", help="stop folder imports and keep observations")
    try:
        print(dump_json(run(parser.parse_args())))
    except (OSError, sqlite3.Error) as exc:
        print(f"error: could not access local workspace ({type(exc).__name__})", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
