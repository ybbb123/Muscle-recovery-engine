import unittest

from experiments.multisite import contrasts, extract


def record(day, person="a", **patch):
    return {
        "time": str(day),
        "participant_id": person,
        "site_id": "site",
        "condition": "A",
        "exercise": "seated",
        "machine_type": "lp",
        "weight_kg": "70",
        "reps_recorded": "9",
        **patch,
    }


class MultisiteTest(unittest.TestCase):
    def test_exclusions_and_exposure_clock(self):
        rows = [record(d) for d in range(0, 70, 7)]
        rows += [
            record(49, reps_recorded="NA"),
            record(54, reps_recorded="7.9"),
            record(85),
            record(1, "NA"),
            record(55, exercise="upright"),
        ]
        series, _, counts = extract(reversed(rows))
        self.assertEqual(len(series), 1)
        self.assertEqual(counts["ambiguous_rows"], 2)
        self.assertEqual(counts["invalid"], 1)
        self.assertEqual(counts["outside"], 1)
        self.assertEqual(counts["missing_id_or_site"], 1)
        self.assertEqual(counts["forecasts"], 3)
        visits = series[0]["visits"]
        self.assertEqual([v["day"] for v in visits], [0, 7, 14, 21, 28, 35, 42, 56, 63])
        self.assertEqual(visits[7]["gap"], 2)
        self.assertIsNone(visits[0]["gap"])

    def test_reject_duplicate_histories_and_multiple_sites(self):
        with self.assertRaisesRegex(ValueError, "Repeated"):
            extract(record(day, p) for day in range(6) for p in "ab")
        with self.assertRaisesRegex(ValueError, "multiple sites"):
            extract([record(3), record(4, site_id="other")])

    def test_participants_before_sites_and_matched_timing(self):
        rows = [
            {
                "person": p,
                "models": {
                    "v2": 8,
                    "full": 10,
                    "trend": 8,
                    "loadOnly": 8,
                    "visitOnly": 8,
                },
                "y": 8 if p == "a" else 10,
                "gap": None
                if p == "a"
                else {"base": 9, "augmented": 10, "rotatedMAE": 1.5},
            }
            for p in "aaaabc"
        ]
        sites = {"a": 1, "b": 1, "c": 2}
        primary = list(contrasts(rows, sites, "all", False))
        self.assertAlmostEqual(primary[0]["delta"], -2 / 3)
        self.assertEqual(primary[1]["delta"], -1)
        timing = list(contrasts(rows, sites, "all", True))
        self.assertEqual(timing[0]["n"], 2)
        self.assertEqual(timing[2]["delta"], -1.5)
