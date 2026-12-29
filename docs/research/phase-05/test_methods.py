"""Synthetic checks. No workout log or external dataset required."""
import unittest
from unittest.mock import patch

import numpy as np
from benchmark import conditional, curve, rolling, random_intercept


class Methods(unittest.TestCase):
    def test_conditional_translation_and_units(self):
        train = np.array([[0.,4.],[1.,6.],[2.,8.]])
        pred,sd = conditional(train, np.array([2.]))
        self.assertAlmostEqual(pred,7.5)
        self.assertAlmostEqual(sd,np.sqrt(1.75))
        scaled = conditional(train*[10.,1.] + [0.,3.],np.array([20.]))
        np.testing.assert_allclose(scaled,[pred+3,sd])

    def test_constant_history_no_gain(self):
        x = np.array([[2.,4.],[2.,6.],[2.,8.]])
        self.assertEqual(conditional(x,np.array([2.])),(6.,2.))

    def test_partial_pooling(self):
        correlated = np.array([[0.,2.],[1.,4.],[2.,5.]])
        mu,sd = random_intercept(correlated,np.array([2.]))
        self.assertGreater(sd,0.)
        base = correlated[:,1].mean()
        self.assertTrue(base < mu < base+1.)
        opposite = np.array([[0.,2.],[1.,1.],[2.,0.]])
        self.assertEqual(random_intercept(opposite,np.array([2.])),(1.,1.))

    def test_two_decay_reconstruction(self):
        t = np.array([0.,6.,24.,48.,168.])
        y = -10*np.exp(-t/6)-20*np.exp(-t/72)
        np.testing.assert_allclose(curve(t,y,2),y,atol=1e-10)

    def test_forecast_uses_only_earlier_personal_history(self):
        rng = np.random.default_rng(12)
        strength = rng.uniform(50,100,size=(10,5))
        pain = rng.normal(size=(10,4))
        def issue():
            with patch("benchmark.report") as capture:
                rolling("synthetic",[0,24,72,168],strength,pain)
            # First person's three forecasts from the complete rolling pipeline.
            return capture.call_args_list[0].args[2][:3]
        before = issue()
        strength[0,3:] += 10
        pain[0,2:] += 10
        after = issue()
        self.assertEqual(after[:2],before[:2])
        self.assertNotEqual(after[2]["last"],before[2]["last"])
        self.assertNotEqual(after[2]["soreness"],before[2]["soreness"])


if __name__ == "__main__":
    unittest.main()
