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

## Native Apple Health export

Save the ZIP from Export All Health Data in the iPhone Health app. `import-apple-health <export.zip-or-xml>` takes that ZIP or the extracted HealthData XML. Pass at least one `--metric`. Add `--since YYYY-MM-DD` to limit the window, `--source "Exact Source Name"` to use one recording source, and `--preview` to see counts without writing records. The importer streams the export locally and retains only selected observations and their source information. [Apple's export guide](https://support.apple.com/en-ca/guide/iphone/iph5ede58c3d/27/ios/27)

| Metric key | Source and normalized unit |
|---|---|
| `body_weight` | Weight in kg |
| `resting_heart_rate` | Resting heart rate in bpm |
| `vo2_max` | Estimated or measured VO₂ max in mL/kg/min |
| `steps` | Count per source sample, with start and end timestamps |
| `sleep_duration` | Minutes asleep per session and source, assigned to the wake date |
| `sleep_start`, `sleep_end` | Sleep start and end in local HH:mm, assigned to the wake date |
| `workout_duration` | Exported workout duration in minutes |
| `workout_distance` | Distance in km when the workout supplies a total or an unambiguous distance statistic |
| `workout_avg_heart_rate` | Average heart rate in bpm when present in workout statistics |

Overlapping asleep segments from the same source are counted once. Segments at most two hours apart are grouped into one session, and gaps add zero asleep minutes. Steps remain source samples. Choose one comparable source before reviewing overlapping device samples. Re-importing the same export refreshes its existing observations. Native exports are imported when requested.

## Standard CSV

`import-csv <file-or->` accepts UTF-8 CSV with `day,metric,value` and optional `unit,id,note,value_type`. Use the same dates, metric keys, and record IDs as for manual entries. The optional `value_type` is `number`, `boolean`, or `text`. Without it, a JSON number or lowercase `true` or `false` is typed automatically, and other values are text. Set `value_type` to `text` to preserve a value that resembles a number or boolean. Use `--metric` to select rows by metric and `--preview` to check counts without saving. [Synthetic CSV example](../examples/observations.synthetic.csv)

## Existing Health Auto Export records

Open the same private workspace to keep your existing profile and observations. Records retain their source when different imports cover the same dates. The V0.1.1 package remains available for Health Auto Export JSON. The Git checkout also includes the legacy adapter for existing callers. [V0.1.1 release](https://github.com/Ronalci/coach-your-way/releases/tag/v0.1.1)
