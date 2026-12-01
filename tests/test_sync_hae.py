"""End-to-end tests for opt-in Health Auto Export folder imports."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "examples" / "health-auto-export.synthetic.json"


class SyncTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.workspace = self.root / "private"
        self.metrics = self.root / "metrics"
        self.workouts = self.root / "workouts"
        self.metrics.mkdir()
        self.workouts.mkdir()
        self.export = json.loads(FIXTURE.read_text(encoding="utf-8"))["data"]

    def call(self, script, *args):
        output = subprocess.check_output(
            [sys.executable, str(ROOT / "scripts" / script), "--workspace", str(self.workspace), *args],
            text=True,
        )
        return json.loads(output)

    def sync(self, *args):
        return self.call("sync_hae.py", *args)

    def write_export(self, directory, name, data):
        path = directory / name
        path.write_text(json.dumps({"data": data}), encoding="utf-8")
        return path

    def observations(self):
        return self.call("coach.py", "summary", "--all", "--as-of", "2026-10-05")["observations"]

    def test_sync_is_opt_in_selected_and_idempotent(self):
        self.assertEqual(self.sync("sync")["status"], "not_configured")
        self.assertFalse(self.workspace.exists())
        self.write_export(self.metrics, "day.json", {"metrics": self.export["metrics"]})
        self.write_export(self.workouts, "day.json", {"workouts": self.export["workouts"]})
        self.write_export(self.root, "unchosen.json", {"metrics": self.export["metrics"]})
        self.sync("configure", "--folder", str(self.metrics), "--folder", str(self.workouts),
                  "--metric", "sleep_duration", "--metric", "workout_duration")

        self.assertEqual(self.sync("sync")["imported_files"], 2)
        self.assertEqual(self.sync("sync")["unchanged_files"], 2)
        rows = self.observations()
        self.assertEqual({row["metric"]: row["value"] for row in rows},
                         {"sleep_duration": 450, "workout_duration": 2})
        self.assertEqual(len(rows), 2)

        self.sync("disable")
        self.assertEqual(self.sync("sync")["status"], "not_configured")
        self.assertEqual(self.observations(), rows)

    def test_retry_and_refresh_changed_export(self):
        partial = self.metrics / "day.json"
        partial.write_text("{", encoding="utf-8")
        self.sync("configure", "--folder", str(self.metrics), "--metric", "nutrition_energy")
        self.assertEqual(self.sync("sync")["retry_files"], 1)
        self.assertEqual(self.observations(), [])
        energy = {
            "name": "dietary_energy", "units": "kJ",
            "data": [{"qty": 4184, "date": "2026-10-05 00:00:00 +0800", "source": "Example Food App"}],
        }
        self.write_export(self.metrics, "day.json", {"metrics": [energy]})
        self.assertEqual(self.sync("sync")["imported_files"], 1)
        self.assertEqual(self.observations()[0]["value"], 1000)

        energy["data"][0]["qty"] = 8368
        self.write_export(self.metrics, "day.json", {"metrics": [energy]})
        self.assertEqual(self.sync("sync")["imported_files"], 1)
        self.assertEqual([row["value"] for row in self.observations()], [2000])


if __name__ == "__main__":
    unittest.main()
