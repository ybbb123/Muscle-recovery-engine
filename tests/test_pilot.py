"""Chronology and held-person controls on artificial trajectories."""

import importlib.util
import unittest

import numpy as np


@unittest.skipUnless(
    importlib.util.find_spec("openpyxl"), "optional research dependencies"
)
class PilotTests(unittest.TestCase):
    def setUp(self):
        from experiments.pilot import candidates

        self.predict = candidates
        self.data = (
            np.random.default_rng(42).integers(1, 20, (8, 6, 3, 4)).astype(float)
        )

    def test_future_outcomes_invisible(self):
        for j in (4, 5):
            original = self.predict(self.data, j, 2)
            changed = self.data.copy()
            changed[:, j:, :, 1:] *= 10
            changed[:, j:, 1:, 0] *= 10
            changed[:, j + 1 :, :, 0] *= 10
            for model, values in self.predict(changed, j, 2).items():
                np.testing.assert_array_equal(values, original[model])

    def test_missing_volume_abstains_for_both(self):
        self.data[0, 3, 1, 3] = np.nan
        issue = self.predict(self.data, 4, 2)
        for key in ("matched_load_only", "matched_plus_volume"):
            self.assertTrue(np.isnan(issue[key][0]))
            self.assertTrue(np.isfinite(issue[key][1:]).all())

    def test_no_held_person_in_population_slope(self):
        before = self.predict(self.data, 4, 2)
        self.data[0, 0, 0, 2] += 20
        after = self.predict(self.data, 4, 2)
        self.assertEqual(before["prior_population"][0], after["prior_population"][0])
        self.assertEqual(
            before["matched_plus_volume"][0], after["matched_plus_volume"][0]
        )
