"""Synthetic sessions only. Exercise the held-out path without a workbook."""
import unittest
import numpy as np
from sessions import issue, prior_radius


class SessionChecks(unittest.TestCase):
    def test_calibration_excludes_held_person_and_future(self):
        history = np.zeros((26,6))
        history[:,3] = np.arange(26)
        before = prior_radius(history,4)
        self.assertEqual(before[0],24)
        history[0,3] = 777
        history[:,4:] = 888
        self.assertEqual(prior_radius(history,4)[0],before[0])

    def setUp(self):
        self.block = np.random.default_rng(42).integers(1, 20, (6,6,3,4)).astype(float)

    def test_information_at_issue(self):
        before = issue(self.block, 4, 2)
        self.block[:,4:,:,1:] += 100
        self.block[:,5:,:,0] += 100
        self.block[:,:,1:,:] += 100
        self.block[:,:4,0,3] += 100
        for k, result in issue(self.block, 4, 2).items():
            np.testing.assert_array_equal(result, before[k])
        self.block[:,3,0,2] += 1
        np.testing.assert_array_equal(issue(self.block,4,2)["last"], before["last"]+1)

    def test_constant_load_and_recency(self):
        self.block[:,:,0,0] = 20
        self.block[0,:4,0,2] = [9,8,7,6]
        result = issue(self.block,4,2)
        self.assertEqual(result["nearest_load"][0], 6)
        self.assertAlmostEqual(result["shared_slope"][0], 7.5)
        self.block[0,:4,0,2] += 99
        self.assertEqual(issue(self.block,4,2)["prior_population"][0], result["prior_population"][0])

    def test_fixed_history_and_missingness(self):
        before = issue(self.block,5,2)
        self.block[:,4,0,2] += 400
        updated = issue(self.block,5,2)
        for key in ("frozen_personal", "frozen_population"):
            np.testing.assert_array_equal(updated[key],before[key])
        self.block[0,5,0,0] = np.nan
        with self.assertRaises(ValueError):
            issue(self.block,5,2)


if __name__ == "__main__":
    unittest.main()
