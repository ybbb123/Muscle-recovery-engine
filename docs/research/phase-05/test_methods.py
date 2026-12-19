"""Synthetic checks. No workout log or external dataset required."""
import unittest

import numpy as np
from benchmark import conditional, curve, forecast, random_intercept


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
        train = rng.normal(size=(10,4))
        pain = rng.normal(size=(10,4))
        subject = rng.normal(size=4)
        def issue():
            return forecast(train,subject[:2],pain,np.zeros(2),[0,24,72,168])
        before = issue()
        subject[2:] += 999
        pain[:,2:] += 999
        self.assertEqual(issue(),before)


if __name__ == "__main__":
    unittest.main()
