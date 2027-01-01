import importlib.util
import unittest
from datetime import date


@unittest.skipUnless(importlib.util.find_spec("openpyxl"), "openpyxl not installed")
class WiderTest(unittest.TestCase):
    def test_sessions_follow_dates_and_codes_are_dropped(self):
        from experiments.wider import squat

        head = ["DATE", "NAME", "Load (75%)", "REPS_1", "REPS_2", "REPS_3"]
        early, late = date(2021, 1, 1), date(2021, 1, 8)
        rows = list(
            squat(
                {
                    "CONTROL": [head, [late, "ZZ1", 90, 9, 5, 4]],
                    "LOW-LOAD": [head, [early, "ZZ1 ", 90, 8, 4, 3]],
                }
            )
        )
        self.assertEqual([r[4] for r in rows], [1, 1, 1, 2, 2, 2])
        self.assertEqual([r[8] for r in rows], [8, 4, 3, 9, 5, 4])
        self.assertNotIn("ZZ1", str(rows))


if __name__ == "__main__":
    unittest.main()
