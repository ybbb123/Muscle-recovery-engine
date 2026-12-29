"""Synthetic paired-error tests and consistency checks on aggregate reports."""

import csv
import importlib.util
import unittest
from pathlib import Path


@unittest.skipUnless(
    importlib.util.find_spec("openpyxl"), "optional workbook dependency"
)
class RepErrorTests(unittest.TestCase):
    def test_pairing_retains_lifter_clusters(self):
        from experiments.reps import compare

        rows = [
            {"subject": p, "y": 7, "predictions": {"last": base, "dynamic": forecast}}
            for p, base, forecast in [(1, 9, 7), (1, 9, 7), (2, 7, 10)]
        ]
        result = next(compare(rows))
        self.assertAlmostEqual(result["delta"], -1 / 3)
        self.assertAlmostEqual(result["balanced"], 0.5)
        self.assertEqual(result["people"], 2)
        self.assertEqual(result["better"], 1)
        self.assertLess(result["sim_low"], 0)
        self.assertGreater(result["sim_high"], 0)
        self.assertIsNone(next(compare(rows[:2]))["sim_low"])

    def test_mismatch_halts_before_read(self):
        from experiments.reps import verify

        with self.assertRaises(ValueError):
            verify(b"bad", "abc")


class RepReportTests(unittest.TestCase):
    def test_report_pairing(self):
        root = Path(__file__).resolve().parents[1] / "docs/replication"
        with (root / "coverage.csv").open() as f:
            coverage = {(r["clock"], r["model"]): r for r in csv.DictReader(f)}
        with (root / "scores.csv").open() as f:
            rows = [r for r in csv.DictReader(f) if r["group"] == "all"]
        for key, eligible in coverage.items():
            selected = [r for r in rows if (r["clock"], r["model"]) == key]
            self.assertEqual(len({r["baseline"] for r in selected}), 8)
            for r in selected:
                self.assertEqual(eligible["forecasts"], r["n"])
                self.assertEqual(eligible["people"], r["people"])
                self.assertAlmostEqual(
                    float(r["mae"]) - float(r["base_mae"]), float(r["delta"]), places=5
                )
                if r["people"] == "1":
                    self.assertEqual(r["sim_low"], "")
