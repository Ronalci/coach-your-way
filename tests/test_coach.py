"""End-to-end checks for goal portability, private scope and export compatibility."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "coach.py"
FIXTURE = ROOT / "examples" / "health-auto-export.synthetic.json"
APPLE = ROOT / "examples" / "apple-health.synthetic.xml"
CSV = ROOT / "examples" / "observations.synthetic.csv"
DAY = "2026-10-05"


class CoachTest(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.workspace = Path(workspace.name) / "private"

    def cli(self, *args, payload=None, fail=False):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--workspace", str(self.workspace), *args],
            input=json.dumps(payload) if payload is not None else None,
            capture_output=True, text=True, check=False,
        )
        if fail:
            self.assertNotEqual(result.returncode, 0, result.stdout)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def save(self, revision, *goals, **settings):
        return self.cli(
            "save-profile", "--expect-revision", str(revision), "-",
            payload={"goals": list(goals), **settings},
        )

    def summary(self, *extra):
        return self.cli("summary", "--as-of", DAY, *extra)

    def test_custom_goal_and_history_survive_scope_changes(self):
        self.assertEqual(self.cli("profile")["profile"]["goals"], [])
        self.save(0, {"name": "少带水上楼时停下来", "metrics": ["stair_stops", "hand_comfort"]})
        records = [
            {"id": "observation-1", "day": DAY, "metric": "stair_stops", "value": 1, "unit": "次"},
            {"day": DAY, "metric": "hand_comfort", "value": "轻松"},
            {"day": DAY, "metric": "water_break", "value": True},
        ]
        self.cli("log", "-", payload=records)
        self.cli("log", "-", payload=records)
        self.assertEqual(self.summary()["metrics"], {"stair_stops": 1, "hand_comfort": 1})

        self.save(1, {"name": "只记饮水休息", "metrics": ["water_break"]})
        self.assertEqual(self.summary()["metrics"], {"water_break": 1})
        self.assertEqual(len(self.summary("--all")["observations"]), 3)
        self.save(2, {"name": "带水上楼", "metrics": ["stair_stops"]})
        self.assertEqual(self.summary()["observations"][0]["value"], 1)

    def test_custom_rank_rules_and_conflict(self):
        goals = [
            {"name": "减脂", "metrics": ["body_weight"]},
            {"name": "运动表现", "metrics": ["sport_test"]},
            {"name": "最大摄氧量", "metrics": ["vo2_max"]},
            {"name": "力量", "metrics": ["lift_load"], "rules": ["固定动作和测试条件"]},
        ]
        settings = {"guardrails": ["优先保住主项重量"], "constraints": ["周六休息"], "review_days": 14}
        self.save(0, *goals, **settings)
        error = self.cli("save-profile", "--expect-revision", "0", "-", payload={"goals": []}, fail=True)
        self.assertIn("revision changed", error)
        saved = self.cli("profile")["profile"]
        self.assertEqual([goal["name"] for goal in saved["goals"]], [goal["name"] for goal in goals])
        for key, value in settings.items():
            self.assertEqual(saved[key], value)

    @unittest.skipUnless(FIXTURE.exists(), "legacy Health Auto Export adapter excluded from this package")
    def test_import_preview_privacy_deduplication_and_units(self):
        options = (
            str(FIXTURE), "--metric", "sleep_duration", "--metric", "sleep_start",
            "--metric", "sleep_end", "--metric", "workout_duration", "--metric", "workout_distance",
            "--metric", "workout_avg_heart_rate",
        )
        preview = self.cli("import-hae", *options, "--preview")
        self.assertEqual(preview["records"], 6)
        self.assertFalse(self.workspace.exists())

        self.cli("import-hae", *options)
        self.cli("import-hae", *options)
        rows = {row["metric"]: row for row in self.summary("--all")["observations"]}
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows["sleep_duration"]["value"], 450)
        self.assertEqual(rows["sleep_duration"]["day"], DAY)
        self.assertEqual(rows["sleep_start"]["value"], "23:00")
        self.assertEqual(rows["sleep_end"]["value"], "06:30")
        self.assertEqual(rows["workout_duration"]["value"], 2)
        self.assertAlmostEqual(rows["workout_distance"]["value"], 0.40234)
        self.assertEqual(rows["workout_avg_heart_rate"]["value"], 144)
        self.assertNotIn("body_weight", rows)

    def test_bad_batch_never_writes_first_record(self):
        self.cli(
            "log", "-", fail=True,
            payload=[
                {"day": DAY, "metric": "walk_done", "value": True},
                {"day": "not-a-date", "metric": "walk_done", "value": True},
            ],
        )
        self.assertEqual(self.summary("--all")["observations"], [])

    @unittest.skipUnless(FIXTURE.exists(), "legacy Health Auto Export adapter excluded from this package")
    def test_unrecognized_unit_does_not_drop_other_workout_fields(self):
        export = json.loads(FIXTURE.read_text(encoding="utf-8"))
        export["data"]["workouts"][0]["distance"]["units"] = "unknown"
        result = self.cli(
            "import-hae", "-", "--metric", "workout_duration", "--metric", "workout_distance",
            payload=export,
        )
        self.assertEqual(result["metrics"], {"workout_duration": 1, "workout_distance": 0})
        self.assertEqual(result["skipped"]["unsupported_or_invalid_workout_field"], 1)

    @unittest.skipUnless(FIXTURE.exists(), "legacy Health Auto Export adapter excluded from this package")
    def test_workout_view_uses_goal_metrics(self):
        self.save(0, {"name": "首马跑进四小时", "metrics": ["workout_duration", "workout_distance"]})
        self.cli("import-hae", str(FIXTURE), "--metric", "workout_duration",
                 "--metric", "workout_distance", "--metric", "resting_heart_rate")
        self.assertEqual(set(self.summary()["metrics"]), {"workout_duration", "workout_distance"})
        self.save(1, {"name": "只观察睡眠", "metrics": ["sleep_duration"]})
        self.assertEqual(self.summary()["metrics"], {"sleep_duration": 0})
        self.assertEqual(len(self.summary("--all")["observations"]), 3)

    def test_manual_id_allows_correcting_a_log(self):
        self.cli("log", "-", payload={"id": "same day", "day": DAY, "metric": "walk_minutes", "value": 10})
        self.cli("log", "-", payload={"id": "same day", "day": DAY, "metric": "walk_minutes", "value": 12})
        rows = self.summary("--metric", "walk_minutes")["observations"]
        self.assertEqual([row["value"] for row in rows], [12])

    def test_pause_preserves_goal_definition_and_observations(self):
        goal = {"name": "午后走路以后更精神", "target": "跟踪两周的体感", "metrics": ["walk_energy"]}
        self.save(0, goal)
        self.cli("log", "-", payload={"day": DAY, "metric": "walk_energy", "value": "好一些"})
        self.save(1, {**goal, "active": False})
        saved = self.cli("profile")["profile"]["goals"][0]
        self.assertEqual(saved["target"], goal["target"])
        self.assertFalse(saved["active"])
        self.assertEqual(self.summary()["observations"], [])
        self.save(2, {**saved, "active": True})
        shared = self.summary("--observations-only")
        self.assertEqual(shared["observations"][0]["value"], "好一些")
        self.assertNotIn("profile", shared)
        self.assertNotIn("revision", shared)

    def test_apple_zip_sleep_workouts_source_filter_and_repeat_import(self):
        archive = self.workspace.parent / "export.zip"
        with ZipFile(archive, "w") as output:
            output.write(APPLE, "apple_health_export/export.xml")
            output.writestr("apple_health_export/export_cda.xml", "not the selected document")
        options = (
            "import-apple-health", str(archive), "--source", "Demo Watch", "--since", DAY,
            "--metric", "sleep_duration", "--metric", "sleep_start", "--metric", "sleep_end",
            "--metric", "workout_duration", "--metric", "workout_distance",
            "--metric", "workout_avg_heart_rate", "--metric", "vo2_max",
        )
        self.assertEqual(self.cli(*options, "--preview")["records"], 7)
        self.assertFalse(self.workspace.exists())
        self.cli(*options)
        self.cli(*options)
        records = self.summary("--all")["observations"]
        self.assertEqual(len(records), 7)
        self.assertTrue(all(row["source"] == "apple_health" and row["device"] == "Demo Watch" for row in records))
        rows = {row["metric"]: row for row in records}
        self.assertEqual(rows["sleep_duration"]["day"], DAY)
        self.assertEqual(rows["sleep_duration"]["value"], 420)
        self.assertEqual(rows["sleep_start"]["value"], "23:00")
        self.assertEqual(rows["sleep_end"]["value"], "06:30")
        self.assertEqual(rows["workout_duration"]["value"], 2)
        self.assertAlmostEqual(rows["workout_distance"]["value"], 0.40234)
        self.assertEqual(rows["workout_avg_heart_rate"]["value"], 144)
        self.assertEqual(rows["vo2_max"]["unit"], "mL/kg/min")
        self.assertNotIn("body_weight", rows)

    def test_apple_xml_import_records_sources_separately(self):
        self.cli("import-apple-health", str(APPLE), "--metric", "sleep_duration", "--metric", "body_weight")
        rows = self.summary("--metric", "sleep_duration")["observations"]
        self.assertEqual({row["device"]: row["value"] for row in rows}, {"Demo Watch": 420, "Demo Phone": 435})
        weight = self.summary("--metric", "body_weight")["observations"][0]
        self.assertAlmostEqual(weight["value"], 76.20352)

    def test_incomplete_apple_xml_rolls_back(self):
        malformed = self.workspace.parent / "incomplete.xml"
        malformed.write_text(APPLE.read_text(encoding="utf-8").replace("</HealthData>", ""), encoding="utf-8")
        error = self.cli("import-apple-health", str(malformed), "--metric", "body_weight", fail=True)
        self.assertIn("invalid Apple Health XML", error)
        self.assertEqual(self.summary("--all")["observations"], [])

    def test_csv_import_types_selection_and_repeat_import(self):
        self.save(0, {"name": "午休散步", "metrics": ["walk_minutes", "walk_energy", "walk_completed"]})
        options = ("import-csv", str(CSV), "--metric", "walk_minutes", "--metric", "walk_completed")
        self.assertEqual(self.cli(*options, "--preview")["records"], 2)
        self.cli(*options)
        self.cli(*options)
        self.assertEqual(self.summary()["metrics"], {"walk_minutes": 1, "walk_completed": 1, "walk_energy": 0})
        self.cli("import-csv", str(CSV))
        rows = {row["metric"]: row for row in self.summary()["observations"]}
        self.assertEqual(rows["walk_minutes"]["value"], 12)
        self.assertIs(rows["walk_completed"]["value"], True)
        self.assertEqual(rows["walk_energy"]["value"], "更有精神")
        self.assertTrue(all(row["source"] == "csv" for row in rows.values()))

    def test_invalid_csv_value_rolls_back(self):
        invalid = self.workspace.parent / "invalid.csv"
        invalid.write_text(
            "day,metric,value,value_type\n2026-10-05,walk_minutes,12,number\n"
            "2026-10-05,walk_completed,wrong,boolean\n", encoding="utf-8",
        )
        self.assertIn("line 3", self.cli("import-csv", str(invalid), fail=True))
        self.assertEqual(self.summary("--all")["observations"], [])


if __name__ == "__main__":
    unittest.main()
