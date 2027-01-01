import unittest

from experiments.strong import parse, summarize


def row(day, order, rpe, load="40", hour="8:10:09"):
    return {
        "Day": f"2023-01-{day:02d}",
        "Hour": hour,
        "Exercise_Name": "Bench ",
        "Set_Order": str(order),
        "RPE": rpe,
        "Weight": load,
        "Reps": "9",
    }


class StrongTest(unittest.TestCase):
    def test_first_set_clock_and_invalid_exposures(self):
        series, flow, keys = parse(
            [
                row(5, 1, "9.5", hour="08:10:10"),
                row(1, 2, "9"),
                row(1, 1, ""),
                row(2, 1, "7"),
                row(2, 1, "9"),
                row(3, 1, "7", load="0"),
                row(3, 2, "10"),
                row(4, 1, "8"),
            ]
        )
        self.assertEqual(flow["ambiguous"], 1)
        self.assertEqual(flow["invalid_first"], 1)
        self.assertEqual(len(keys), 5)
        self.assertEqual(
            [(v["index"], v["rpe"]) for v in series[0]], [(1, None), (4, 8), (5, 9.5)]
        )
        self.assertAlmostEqual(
            series[0][-1]["order"] - series[0][-2]["order"], 1440 + 1 / 60, places=6
        )

    def test_invalid_effort_rejected(self):
        with self.assertRaisesRegex(ValueError, "RPE"):
            parse([row(1, 1, "12")])

    def test_drop_whole_workouts_not_individual_predictions(self):
        records = [
            {"order": t, "exercise": j, "bias": {"closest3": a, "v2": b}}
            for j, (t, a, b) in enumerate([(1, 1, 2), (1, 0, 3), (2, 4, 0)])
        ]
        out = summarize(records)
        self.assertEqual((out["workouts"], out["delta"]), (2, 0))
        self.assertEqual((out["omit_min"], out["omit_max"]), (-2, 4))
        self.assertNotIn("omit_min", summarize(records[:2]))
