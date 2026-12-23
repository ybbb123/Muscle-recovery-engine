import math
import unittest
from copy import deepcopy

import numpy as np

from recovery import Invalid, Revision, Scope, instant, project, run
from recovery.math import conditional, continuous, decay, joseph
from tests.test_engine import example, forecast


class Numerics(unittest.TestCase):
    def test_partition_invariance(self):
        self.assertEqual(decay(0, 1), 1)
        self.assertEqual(decay(1e8, 1), 0)
        self.assertAlmostEqual(decay(24 * math.log(2), 24), 0.5)
        self.assertAlmostEqual(continuous(1, 1e-12, 1e6), 1e-12, delta=1e-24)
        for steps in (1, 10, 500):
            h = 0
            for _ in range(steps):
                h = h * decay(12 / steps, 8) + continuous(3, 12 / steps, 8)
            self.assertAlmostEqual(h, continuous(3, 12, 8))
        with self.assertRaises(Invalid):
            decay(-1, 72)

    def test_conditioning(self):
        train = np.array([[1, 100, 10], [2, 10, 12], [3, 4, 14]])
        np.testing.assert_allclose(
            conditional(train, [3, None]), conditional(train[:, [0, 2]], [3])
        )
        np.testing.assert_allclose(conditional(train, [None, None]), (12, 2))
        np.testing.assert_allclose(
            conditional([[1, 2], [1, 4]], [1]), (3, math.sqrt(2))
        )

    def test_posterior(self):
        m, p = joseph([0], [[1]], [1], 2, 1)
        np.testing.assert_allclose(m, [1])
        np.testing.assert_allclose(p, [[0.5]])
        m, p = np.zeros(2), np.eye(2)
        rng = np.random.default_rng(5)
        truth = np.array([1.0, -2.0])
        for x in rng.normal(size=(150, 2)):
            m, p = joseph(m, p, x, x @ truth, 1e-4)
            np.testing.assert_allclose(p, p.T, atol=1e-12)
            self.assertGreaterEqual(np.linalg.eigvalsh(p).min(), 0)
        np.testing.assert_allclose(m, truth, atol=1e-5)
        for bad in ([[1, 3], [3, 1]], [[1, 0], [1, 1]]):
            with self.assertRaises(Invalid):
                joseph(m, bad, [1, 1], 1, 1)

    def test_paired_and_direct(self):
        data = example("simulation")
        req = data["request"]
        req["plans"]["same"] = []
        req["plans"]["copy"] = deepcopy(req["plans"]["session"])
        snap = project(
            Scope.parse(data["scope"]),
            map(Revision.parse, data["revisions"]),
            instant(data["as_of"]),
        )
        initial = deepcopy(snap)
        issues = run(snap, req)
        self.assertEqual(initial, snap)
        self.assertEqual(issues, run(snap, req))
        self.assertEqual(len(issues), 8)
        for issue in issues:
            row = issue.data
            active = row["scenario"] in ("session", "copy")
            h = row["horizon_hours"]
            exposure = math.exp(-(h + 24) / 24)
            if active:
                exposure += math.exp(-(h - 24) / 24)
            self.assertAlmostEqual(row["history"]["discounted"]["direct"], exposure)
            self.assertEqual(row["history"]["known_reps"], 8)
            q = row["quantiles"]
            self.assertEqual(sorted(q.values()), list(q.values()))
            self.assertTrue(all(type(v) is int and v >= 0 for v in q.values()))
            if active:
                self.assertLess(row["latent_delta"]["0.5"], 0)
            else:
                self.assertEqual(set(row["latent_delta"].values()), {0})
        self.assertEqual(issues[1].data["latent_delta"], issues[3].data["latent_delta"])
        self.assertEqual(issues[0].data["quantiles"], issues[2].data["quantiles"])
        self.assertEqual(
            run(snap, dict(req, plans={}))[0].data["quantiles"],
            issues[0].data["quantiles"],
        )

    def test_generated_observations(self):
        data = example("simulation")
        model = data["request"]["model"]
        model.update(
            covariance=np.zeros((4, 4)).tolist(),
            mean=[math.log(8), 0, 0, 0],
            noise_sd=0,
            draws=50000,
        )
        row = forecast(data)[0]
        self.assertEqual(row["estimate"], 8)
        q = row["quantiles"]
        held = np.random.default_rng(932).poisson(8, 100000)
        coverage = np.mean((held >= q["0.05"]) & (held <= q["0.95"]))
        self.assertTrue(0.89 <= coverage <= 0.97)
        self.assertLess(abs(np.mean(held - row["estimate"])), 0.04)
        self.assertEqual(set(row["latent_delta"].values()), {0})

    def test_support_and_branch_guards(self):
        data = example("simulation")
        req = data["request"]
        req["model"]["max_hours"] = 48
        self.assertIsNone(forecast(data)[-1]["estimate"])
        del req["coverage_start"]
        self.assertIn("LEFT_CENSORED_HISTORY", forecast(data)[0]["reasons"])
        req["plans"]["session"][0]["sets"][0]["value"] = 100
        with self.assertRaises(Invalid):
            forecast(data)

    def test_tiny_and_long_gaps(self):
        data = example()
        sessions = data["revisions"]
        for row, t in zip(
            sessions,
            (
                "1900-01-01T00:00:00Z",
                "2026-01-09T00:00:00Z",
                "2026-01-09T00:00:00.000001Z",
            ),
        ):
            s = row["session"]
            row["available_at"] = s["start"] = s["end"] = s["sets"][0]["at"] = t
        result = forecast(data)[0]
        self.assertAlmostEqual(
            result["history"]["discounted"]["direct"], 2 * math.exp(-3.5), places=9
        )

    def test_reject_tied_sessions(self):
        data = example()
        tied = deepcopy(data["revisions"][0])
        tied["id"] = tied["session"]["id"] = "second"
        data["revisions"].append(tied)
        self.assertIn("AMBIGUOUS_SESSION_ORDER", forecast(data)[0]["reasons"])
