import importlib.util
import unittest

import numpy as np

if importlib.util.find_spec("openpyxl"):
    from experiments.effort import adjustments, extract, timing


def row(i, month=3, weight=20, effort=8):
    return {
        "": str(i),
        "exercise_title": "Press",
        "start_time": f"2023-{month:02}-01 12:00:00",
        "weight_kg": str(weight),
        "rpe": str(effort),
        "reps": "10",
    }


@unittest.skipUnless(
    importlib.util.find_spec("openpyxl"), "optional replication dependencies"
)
class EffortTest(unittest.TestCase):
    def test_period_order_and_no_promoting_later_sets(self):
        data, flow = extract([row(0, 4), row(1, 3, 0), row(2, 3, 20, 9), row(3, 2)])
        self.assertEqual(flow["invalid_first"], 1)
        self.assertEqual(flow["early_8"], 1)
        self.assertEqual(flow["later_8"], 2)
        self.assertEqual(len(data["archive"][0]), 2)
        (visit,) = data["later"][0]
        self.assertFalse(visit["rated"])
        self.assertEqual(visit["index"], 3)

    def test_rejects_ambiguous_order(self):
        for records in ([row(1)], [row(0), row(1, 4), row(2)]):
            with self.assertRaises(ValueError):
                extract(records)

    def test_flat_gap_falls_back_and_only_past_errors_enter(self):
        def error(bias, eligible):
            return {
                "bias": {"v2": bias, "closest3": 0},
                "hours": 72,
                "supported": eligible,
            }

        history = [error(-2, False)] * 6
        self.assertEqual(list(timing(history)), [])
        a, b = timing([*history, error(-3, True), error(15, True)])
        self.assertEqual(a["mean"], 1)
        self.assertEqual(a["gap"], 1)
        self.assertEqual(a["shuffled"], 1)
        self.assertAlmostEqual(b["gap"], 15 + 15 / 7)

    def test_known_log_slope_and_permutation_control(self):
        history = [(1, 0), (3, 4)] * 3
        mean, gap, shuffled = adjustments(history, 8)
        self.assertEqual(mean, 2)
        self.assertEqual(gap, 3)
        self.assertEqual(len(shuffled), 200)
        self.assertGreater(np.std(shuffled), 0)
        np.testing.assert_array_equal(shuffled, adjustments(history, 8)[2])
