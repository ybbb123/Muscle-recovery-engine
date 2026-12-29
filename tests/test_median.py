import importlib.util
import unittest

if importlib.util.find_spec("openpyxl"):
    from experiments.median import (
        compare,
        extract,
        inference,
        matched,
        passes_screen,
        summarize,
    )
    from experiments.median_overlap import keys

SOURCE = {"clock": "day_first", "weight": "weight_kg"}


def row(i, day=1, warm=False, rpe="8", weight="20", reps="10"):
    return {
        "start_time": f"{day} Sep 2024, 11:10",
        "exercise_title": "Press",
        "set_index": str(i),
        "set_type": "warmup" if warm else "normal",
        "weight_kg": weight,
        "reps": reps,
        "rpe": rpe,
    }


@unittest.skipUnless(
    importlib.util.find_spec("openpyxl"), "optional replication dependencies"
)
class Comparison(unittest.TestCase):
    def test_strong_seconds_and_duplicate_order(self):
        source = {"clock": "strong_kg", "weight": "Weight"}
        first = {
            "Date": "2024-03-01 08:30:23",
            "Exercise Name": "Press",
            "Set Order": "1",
            "Weight": "50",
            "Weight Unit": "kg",
            "Reps": "8",
            "RPE": "",
        }
        later = {**first, "Date": "2024-03-04 08:30:24", "RPE": "9"}
        series, flow = extract(
            [later, first, {**first, "Set Order": "2", "RPE": "9"}], source
        )
        self.assertGreater(series[0][1]["order"] - series[0][0]["order"], 72 * 60)
        self.assertEqual(flow["rated_first"], 1)
        self.assertEqual(extract([first, first], source)[1]["ambiguous"], 1)
        with self.assertRaises(ValueError):
            extract([{**first, "Weight Unit": "lb"}], source)

    def test_same_targets_even_when_earlier_visits_were_unrated(self):
        visits = [{"rated": bool(r)} for r in (1, 1, 0, 1, 1, 1, 1, 0, 1, 1)]
        rated = [{"short": False, "same": False, "bias": {"v2": 0}} for _ in range(2)]
        errors = [{"short": True, "same": True, "bias": {"v2": i}} for i in range(4)]
        result = matched(visits, rated, errors)
        self.assertEqual([e["bias"]["v2"] for e in result], [2, 3])
        self.assertFalse(any(e["short"] or e["same"] for e in result))
        with self.assertRaises(ValueError):
            matched(visits, rated, errors[:-1])

    def test_cross_export_overlap_uses_minute_and_title(self):
        from hashlib import sha256

        strong = b"Date;Exercise Name\n2025-04-05 10:19:59;Press\n"
        hevy = b"start_time,exercise_title\n5 Apr 2025 10:19, press \n"
        self.assertEqual(
            keys(strong, sha256(strong).hexdigest(), "Date", "%Y-%m-%d %H:%M:%S", ";"),
            keys(hevy, sha256(hevy).hexdigest(), "start_time", "%d %b %Y %H:%M"),
        )

    def test_first_working_set_and_missing_effort(self):
        series, flow = extract(
            [row(2), row(1, rpe=""), row(0, warm=True), row(0, day=2)], SOURCE
        )
        self.assertEqual(flow["warmups"], 1)
        self.assertEqual(flow["rated_first"], 1)
        self.assertFalse(series[0][0]["rated"])
        self.assertEqual(series[0][1]["order"] - series[0][0]["order"], 1440)

    def test_no_promoting_later_sets(self):
        for invalid in [row(0, weight="0"), row(0, reps="2.5"), row(0, reps="nan")]:
            series, flow = extract([invalid, row(1)], SOURCE)
            self.assertEqual(flow["invalid_first"], 1)
            self.assertEqual(series, [])
        for invalid in [[row(1)], [row(0), row(0)], [row(0), row(2)]]:
            self.assertEqual(extract(invalid, SOURCE)[1]["ambiguous"], 1)

    def test_exact_sign_test_excludes_ties(self):
        self.assertEqual(inference([-1, 0])["p"], 1)
        self.assertEqual(inference([-1] * 5)["p"], 0.0625)
        self.assertEqual(inference([-1] * 6)["p"], 0.03125)
        self.assertEqual(inference([])["lifters"], 0)
        self.assertNotIn("lo", inference([1]))

    def test_equal_people_and_exclude_date_proxy(self):
        def score(source, delta, count):
            error = {
                "same": True,
                "short": False,
                "bias": {
                    "v2": 2,
                    "closest3": 2 + delta,
                    "nearest": 1,
                    "last": 1,
                    "allMedian": 1,
                },
            }
            return list(summarize(source, "rated", [[error] * count]))

        rows = score("a", 1, 1) + score("b", -1, 50) + score("date", -2, 50)
        result = list(compare(rows, ["a", "b"]))
        self.assertEqual(result[0]["n"], 51)
        self.assertEqual(result[0]["delta"], 0)
        self.assertFalse(passes_screen(result, 2))

    def test_screen_requires_short_repeat_and_no_regression(self):
        rows = [
            dict(sample="rated", stratum=s, n=6, **inference([-1] * 6))
            for s in ("overall", "same", "changed", "short")
        ]
        self.assertTrue(passes_screen(rows, 6))
        self.assertFalse(passes_screen(rows[:-1], 6))
        rows[-1]["delta"] = 0.01
        self.assertFalse(passes_screen(rows, 6))
        rows[-1].update(delta=-1, n=0)
        self.assertFalse(passes_screen(rows, 6))
