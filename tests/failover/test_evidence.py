"""Verify that committed evidence is complete and internally consistent."""
import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "evidence/benchmarks"
SCHEMA = (
    "test_id", "scenario", "trial", "detection_s", "recovery_s", "convergence_s",
    "packet_loss_pct", "interruption_s", "success", "environment", "timestamp",
)


class EvidenceTest(unittest.TestCase):
    def test_all_scenarios_and_primary_repetitions_exist(self):
        rows = json.loads((ROOT / "results.json").read_text())
        self.assertEqual({row["test_id"] for row in rows}, {f"FT-{i:02d}" for i in range(1, 11)})
        self.assertGreaterEqual(sum(row["test_id"] == "FT-01" for row in rows), 5)
        self.assertTrue(all(row["success"] for row in rows))

    def test_json_csv_and_trial_counts_agree(self):
        expected_rows = json.loads((ROOT / "results.json").read_text())
        details = json.loads((ROOT / "trial-details.json").read_text())
        with (ROOT / "results.csv").open(newline="") as stream:
            reader = csv.DictReader(stream)
            self.assertEqual(tuple(reader.fieldnames), SCHEMA)
            csv_rows = list(reader)
        self.assertEqual(len(expected_rows), len(csv_rows))
        self.assertEqual(len(expected_rows), len(details))
        for row, csv_row, detail in zip(expected_rows, csv_rows, details):
            self.assertEqual(tuple(row), SCHEMA)
            self.assertEqual(csv_row, {key: "" if val is None else str(val) for key, val in row.items()})
            self.assertEqual((row["test_id"], row["trial"]), (detail["test_id"], detail["trial"]))
            self.assertLessEqual(detail["icmp_lost"], detail["icmp_sent"])
            self.assertAlmostEqual(row["packet_loss_pct"], 100 * detail["icmp_lost"] / detail["icmp_sent"], places=3)
            self.assertIn("x86_64", row["environment"])
