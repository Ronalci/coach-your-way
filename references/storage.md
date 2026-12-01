# Local storage protocol

Run `python3 scripts/coach.py --workspace <private-directory> <command>` from the skill directory. Python 3.10+ and its standard library are sufficient. On Windows, `py -3` can be used. The SQLite file `coach.sqlite3` lives in the user-selected directory and represents one user's profile. Run any subcommand with `--help` for its arguments.

## Profile

`profile` returns the coaching profile and its revision, starting at 0. To save a configuration, use `save-profile --expect-revision <revision> <JSON-file-or->`. A dash reads JSON from standard input. If the revision changed, read the current profile and merge the user's edits before saving again. The Agent running the skill interprets the user's language and supplies this structured configuration.

```json
{
  "goals": [
    {
      "name": "Ride the hill on my commute without stopping",
      "target": "Compare attempts on the same hill over the next three months",
      "metrics": ["hill_stops", "hill_effort"]
    }
  ],
  "guardrails": ["Keep one full rest day each week"],
  "constraints": ["Thirty minutes at most on weekdays"],
  "review_days": 7
}
```

`goals` lists goals in priority order and may be empty. Each entry has a `name` and `metrics`. Optional fields include `target`, `rules` (a list of strings), and `active` (a boolean defaulting to true). Set `active` to false to pause a goal. `guardrails` and `constraints` are optional lists of strings. The default review interval is seven days. Metric keys start with a lowercase letter and can contain lowercase letters, digits, and underscores. Active goals determine the default observation scope in a summary.

## Observations and summaries

`log <JSON-file-or->` accepts a record or list of records.

```json
{"id": "hill-2026-10-05-stops", "day": "2026-10-05", "metric": "hill_stops", "value": 1, "unit": "stops"}
```

Use the user's local calendar date. Values can be numbers, booleans, or text. The unit is optional. Use a stable `id` to retry or correct a record. Without an ID, an identical record is deduplicated. Use distinct IDs for separate identical same-day events.

- `summary` shows the current review window. Override the window with `--days 14`. The end date defaults to the machine's local date. Use `--as-of YYYY-MM-DD` for another date or time zone.
- `summary --metric hill_stops --metric hill_effort` limits observations to the selected metrics. `summary --all` includes every metric in the window. Records from several devices or export granularities can overlap.
- `--observations-only` omits the profile. Review the selected records and their source details before sharing.
- Editing a goal only changes the profile. Reusing its metric keys makes previous records available to new and resumed goals.

## Health Auto Export

Use folder sync for routine imports after the [one-time setup](health-auto-export-setup.md). Use the command below for a single file.

Use JSON, Workout Export Version 2, and daily sleep summaries. See the [JSON export guide](https://help.healthyapps.dev/en/health-auto-export/export-format/). Pass a file and one or more `--metric` flags to `import-hae`. `--preview` shows how many records can be imported and how many malformed selected fields were skipped. For steps, use daily summaries from a single preferred source. Combining daily, hourly, or minute summaries may include overlapping samples.

| Metric key | Source and normalized unit |
|---|---|
| `body_weight` | Weight in kg |
| `resting_heart_rate` | Resting heart rate in bpm |
| `vo2_max` | Estimated or measured VO₂ max in mL/kg/min |
| `steps` | Count per export group |
| `sleep_duration` | Total sleep from a daily summary in minutes |
| `sleep_start`, `sleep_end` | Sleep start and end in local HH:mm, assigned to the wake date |
| `workout_duration` | Workout v2 duration in minutes |
| `workout_distance` | Structured Workout v2 distance in km |
| `workout_avg_heart_rate` | Workout v2 average heart rate in bpm |

Imports retain the observation time and workout type when available. The same metric sample or workout ID can be imported again to refresh the record. Records from several devices or granularities need to be reconciled before aggregation. The tool retains selected fields and reports counts or error categories.
