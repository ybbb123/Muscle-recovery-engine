"""Checks on the study-planning arithmetic. These say nothing about lifters."""

import importlib.util
import unittest


@unittest.skipUnless(
    importlib.util.find_spec("openpyxl"), "optional research dependencies"
)
class PilotSizeTests(unittest.TestCase):
    def setUp(self):
        from experiments import pilot_size

        self.m = pilot_size
        self.n = pilot_size.completers(pilot_size.PLAN)

    def test_published_size(self):
        self.assertEqual(self.n, 124)
        self.assertEqual(self.m.enrolled(self.n, self.m.PLAN), 218)

    def test_simulation_agrees_with_formula(self):
        verdict = self.m.simulate(self.n, self.m.PLAN, 0.0)
        self.assertAlmostEqual(verdict["same"], self.m.PLAN["power"], delta=0.01)

    def test_true_effect_at_margin_rarely_switches(self):
        verdict = self.m.simulate(self.n, self.m.PLAN, -self.m.PLAN["margin"])
        self.assertLess(verdict["switch"], 0.03)


if __name__ == "__main__":
    unittest.main()
