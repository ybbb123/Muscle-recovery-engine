"""Chronology and pairing checks with invented durations, never study records."""

import importlib.util
import unittest
from datetime import date, timedelta

import numpy as np


@unittest.skipUnless(
    all(importlib.util.find_spec(x) for x in ("sklearn", "polars")),
    "optional fit20 dependencies",
)
class DurationTests(unittest.TestCase):
    def setUp(self):
        from experiments.fit20 import VARIANTS, design, matrix, pl

        self.design = design
        self.matrix = matrix
        self.columns = sorted(
            {x for v in VARIANTS.values() for x in v} | {"initial", "same"}
        )
        self.raw = pl.DataFrame(
            [
                {
                    "person": pid,
                    "day": date(2013, 1, 1) + timedelta(days=i * 7),
                    "machine": m,
                    "y": float(i + shift + 50),
                    "kg": float(50 + (i % 2)),
                }
                for pid, shift in [("a", 0), ("b", 20)]
                for m in [1001, 3001]
                for i in range(18)
            ]
        )

    def test_future_and_current_label_blind(self):
        from experiments.fit20 import c, pl

        cutoff = date(2013, 1, 1) + timedelta(days=70)
        # Change all other members, other machines, later loads, current and later labels.
        change = (c("person") != "a") | (c("machine") != 1001)
        altered = self.raw.with_columns(
            pl.when(change | (c("day") >= cutoff))
            .then(250)
            .otherwise(c("y"))
            .alias("y"),
            pl.when(change | (c("day") > cutoff))
            .then(80)
            .otherwise(c("kg"))
            .alias("kg"),
        )
        select = ~change & (c("day") <= cutoff)

        def x(raw):
            return self.matrix(self.design(raw).filter(select), self.columns)

        np.testing.assert_equal(x(self.raw), x(altered.reverse()))
        full, prefix = x(self.raw), x(self.raw.filter(select))
        # Polars can use different exp kernels for a short tail. Keep all
        # other features (including both inputs to exp) bitwise identical.
        j = self.columns.index("discounted")
        np.testing.assert_equal(np.delete(full, j, 1), np.delete(prefix, j, 1))
        np.testing.assert_array_max_ulp(full[:, j], prefix[:, j], maxulp=2)

    def test_exact_prefix_and_same_load(self):
        result = self.design(self.raw)
        row = result.row(0, named=True)
        self.assertEqual(row["n"], 6)
        self.assertEqual(row["median"], 52.5)
        self.assertEqual(row["same"], 54)
        self.assertEqual(row["last"], 55)
        self.assertEqual(row["gap"], 7)
        self.assertEqual(row["days6"], 42)
        self.assertEqual(row["initial"], 52.5)
        self.assertEqual(result.row(11, named=True)["initial"], 52.5)
        self.assertEqual(row["y"], 56)

    def test_ablation_blind_to_known_load(self):
        from experiments.fit20 import VARIANTS, c, pl

        one = self.raw.head(8)
        changed = one.with_columns(
            pl.when(c("day") == c("day").max()).then(110).otherwise(c("kg")).alias("kg")
        )
        f = VARIANTS["adaptive_no_load"]
        np.testing.assert_equal(
            self.matrix(self.design(one), f), self.matrix(self.design(changed), f)
        )

    def test_no_timing_means_no_clock(self):
        from experiments.fit20 import VARIANTS, c, pl

        days = self.raw.with_columns(
            (c("day") + pl.duration(days=c("y").cast(pl.Int32))).alias("day")
        )
        f = VARIANTS["adaptive_no_timing"]
        np.testing.assert_equal(
            self.matrix(self.design(self.raw), f), self.matrix(self.design(days), f)
        )

    def test_duplicate_rejected(self):
        from experiments.fit20 import pl

        with self.assertRaises(ValueError):
            self.design(pl.concat([self.raw, self.raw.head(1)]))

    def test_paired_bootstrap(self):
        from experiments.duration_benchmark import bootstrap

        results = bootstrap(
            ["a", "a", "b"], np.array([[-1.0], [-1.0], [1.0]]), 42, 1000
        )
        self.assertAlmostEqual(results["delta"][0], -1 / 3)
        self.assertAlmostEqual(results["balanced_delta"][0], 0)
        self.assertAlmostEqual(results["fraction_better"][0], 0.5)
        self.assertEqual(results["low"][0], -1)
        self.assertEqual(results["high"][0], 1)

    def test_pending_matches_batch(self):
        from experiments.forecast_duration import pending

        data = self.raw.head(18)
        history = [
            (d.isoformat(), kg, y)
            for d, kg, y in data.head(17).select("day", "kg", "y").iter_rows()
        ]
        day = data["day"][-1].isoformat()
        query = pending(1001, day, 51, list(reversed(history)))
        self.assertIsNone(query["y"][0])
        np.testing.assert_allclose(
            self.matrix(query, self.columns),
            self.matrix(self.design(data).tail(1), self.columns),
            rtol=1e-12,
            atol=1e-12,
        )
        for invalid in [
            history[:5],
            history + [history[0]],
            history + [(day, 50, 55)],
            history + [("2012-01-01", 50, float("inf"))],
        ]:
            with self.assertRaises(ValueError):
                pending(1001, day, 51, invalid)
        for kg in [0, 116, float("nan")]:
            with self.assertRaises(ValueError):
                pending(3001, day, kg, history)

    def test_training_table_is_blind_to_outcomes(self):
        from experiments.duration_shift import table
        from experiments.fit20 import pl

        rows = self.design(self.raw)
        train = pl.concat([rows] * 50)
        for known in (True, False):
            np.testing.assert_equal(
                table(train, rows, known), table(train, rows.drop("y"), known)
            )
            np.testing.assert_equal(
                table(train, rows, known)[::-1], table(train, rows.reverse(), known)
            )
        np.testing.assert_equal(
            table(train, rows, False), table(train, rows.drop("step"), False)
        )

    def test_calibration_uses_four_empirical_cells(self):
        from experiments.duration_benchmark import intervals, radii
        from experiments.fit20 import pl

        data = pl.DataFrame(
            {
                "y": [10.0, 13.0, 7.0, 9.0],
                "step": [0, 1, 0, -1],
                "noise": [12.0, 13.0, 13.0, 12.0],
            }
        )
        pred = np.array([9.0, 10.0, 10.0, 7.0])
        widths = radii(data, pred)
        np.testing.assert_equal(widths, [1, 3, 2, 3])
        lo, hi = intervals(data.drop("y"), pred, widths)
        np.testing.assert_equal(lo, [8, 7, 7, 5])
        np.testing.assert_equal(hi, [10, 13, 13, 9])
