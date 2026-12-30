import importlib.util
import unittest

if importlib.util.find_spec("openpyxl"):
    from experiments.frequency import rotation, samples, simple
    from experiments.frequency_data import calendar, check_overlap


@unittest.skipUnless(
    importlib.util.find_spec("openpyxl"), "optional replication dependencies"
)
class FrequencyTest(unittest.TestCase):
    def test_schedule_spans_weekend_and_missed_sessions(self):
        self.assertEqual(calendar("3D", 2, 4, "Mon") - calendar("3D", 1, 3, "Fri"), 3)
        self.assertEqual(calendar("6D", 2, 8, "Tue") - calendar("6D", 1, 6, "Sat"), 3)
        with self.assertRaises(ValueError):
            calendar("3D", 2, 4, "Tue")
        with self.assertRaises(ValueError):
            calendar("6D", 1, 4, "Mon")

    def test_duplicate_histories_across_studies(self):
        first = {
            "study": "a",
            "person": 0,
            "visits": [{"session": i, "load": 25, "y": 8} for i in range(6)],
        }
        with self.assertRaises(ValueError):
            check_overlap([first, {**first, "study": "b"}])

    def test_zero_rir_filter_rebuilds_entire_history_and_keeps_order(self):
        series = [
            {
                "study": "3c7bz",
                "visits": [
                    {"session": i, "rir": v} for i, v in enumerate((0, 1, None, 0), 1)
                ],
            }
        ]
        groups = dict(samples(series))
        for key, expected in [
            ("trad", [1, 2, 3, 4]),
            ("zero_rir", [1, 4]),
            ("no_outlier", [1, 2, 4]),
        ]:
            self.assertEqual([v["session"] for v in groups[key][0]["visits"]], expected)

    def test_equal_person_ranking_and_rotated_loss(self):
        a = {"person": 0, "y": 10, "models": {"v2": 10, "full": 12, "trend": 10}}
        b = {"person": 1, "y": 10, "models": {"v2": 13, "full": 10, "trend": 10}}
        self.assertEqual(simple([a] * 10 + [b]), "full")
        row = {"y": 10, "models": {"augmented": 11}, "rotatedMAE": 2, "person": 0}
        c = rotation([row] * 10 + [{**row, "person": 1, "rotatedMAE": 0}])
        self.assertEqual(c["ref_mae"], 1)
        self.assertEqual(c["delta"], 0)
