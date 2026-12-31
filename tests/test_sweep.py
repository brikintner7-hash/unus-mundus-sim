import csv
import io
import json
import unittest

from benchmarks.sweep import format_results, run_sweep


class SweepTests(unittest.TestCase):
    def test_seeded_runs_are_reproducible(self):
        first = run_sweep([0.0, 0.5, 1.0], replicates=2, steps=20, seed=7)
        second = run_sweep([0.0, 0.5, 1.0], replicates=2, steps=20, seed=7)
        self.assertEqual(first, second)
        self.assertNotEqual(first, run_sweep([0.0, 0.5, 1.0], replicates=2, steps=20, seed=8))

    def test_metrics_and_rows_cover_requested_sweep(self):
        rows = run_sweep([0.0, 0.5], replicates=2, steps=12, seed=10)
        self.assertEqual(len(rows), 4)
        self.assertEqual(
            set(rows[0]),
            {"perturbation", "replicate", "seed", "steps", "grounding", "coherence", "drift"},
        )
        for row in rows:
            self.assertEqual(row["steps"], 12)
            for metric in ("grounding", "coherence", "drift"):
                self.assertGreaterEqual(row[metric], 0.0)
                self.assertLessEqual(row[metric], 1.0)

    def test_csv_and_json_serialization(self):
        rows = run_sweep([0.25], replicates=1, steps=5, seed=3)

        csv_rows = list(csv.DictReader(io.StringIO(format_results(rows, "csv"))))
        self.assertEqual(len(csv_rows), 1)
        self.assertEqual(float(csv_rows[0]["perturbation"]), 0.25)
        self.assertEqual(json.loads(format_results(rows, "json")), rows)

    def test_invalid_sweep_parameters_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "at least 1"):
            run_sweep([0.5], replicates=0)
        with self.assertRaisesRegex(ValueError, "from 0 to 1"):
            run_sweep([1.1])
        with self.assertRaisesRegex(ValueError, "from 0 to 1"):
            run_sweep([float("nan")])


if __name__ == "__main__":
    unittest.main()
