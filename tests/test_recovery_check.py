import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("openpyxl"), "openpyxl not installed")
class RecoveryCheckTest(unittest.TestCase):
    page = "Table S7\n{}\nTable S8. A"

    def test_squat_table_handles_wrapped_and_missing_numbers(self):
        from experiments.recovery_check import table

        right = " 105 105 0 107.5 105 −2.5 100 105 5"
        # The first number wrapped away; the last placebo change is not printed.
        wrapped = "   4          120 −7.5 120 125 5 110 105"
        # The third placebo test is missing.
        short = "  11  100 100 0 105 105 0"
        rows = list(
            table(
                self.page.format(
                    "\n".join(x.ljust(72) + right for x in (wrapped, short))
                )
            )
        )
        self.assertIn((4, "placebo", 24, 127.5, 120), rows)
        self.assertIn((4, "placebo", 72, 110, 105), rows)
        self.assertIn((4, "cannabidiol", 48, 107.5, 105), rows)
        self.assertEqual(len(rows), 11)

    def test_squat_table_rejects_numbers_that_do_not_add_up(self):
        from experiments.recovery_check import table

        line = "   1 100 100 5 105 105 0 110 110 0".ljust(72) + " 1 1 0 2 2 0 3 3 0"
        with self.assertRaises(ValueError):
            list(table(self.page.format(line)))


if __name__ == "__main__":
    unittest.main()
