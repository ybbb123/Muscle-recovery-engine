"""Re-score Phase 5 rolling forecasts against a personal offset, in percentage points."""
import csv
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t, norm

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase-05"))
from benchmark import conditional
from data import change, cohorts


def evaluate(y, tag, writer):
    n = len(y) - 1
    factor = t.ppf(.95, n - 1) * np.sqrt(1 + 1/n)
    z = norm.ppf(.95)
    rows = []
    for i, person in enumerate(y):
        train = np.delete(y, i, axis=0)
        for j in range(1, len(person)):
            steps = train[:, j] - train[:, j-1]
            offset = person[j-1] + steps.mean()
            frozen = train[:, j].mean()
            sd = train[:, j].std(ddof=1)
            update, pred_sd = conditional(train[:, :j+1], person[:j])
            rows.append({
                "offset_original": (offset, z*sd),
                "offset_step_t": (offset, factor*steps.std(ddof=1)),
                "frozen_t": (frozen, factor*sd),
                "update_original": (update, z*pred_sd),
            })
    actual = y[:, 1:]
    base = np.array([r["offset_original"][0] for r in rows]).reshape(actual.shape)
    draws = np.random.default_rng(731).integers(len(y), size=(10000, len(y)))
    for method in rows[0]:
        pred, half = np.array([r[method] for r in rows]).T.reshape(2, *actual.shape)
        err = abs(pred - actual)
        delta = (err - abs(base - actual)).mean(axis=1)
        low, high = np.quantile(delta[draws].mean(axis=1), [.025, .975])
        # Central 90% interval score penalises both width and misses.
        score = 2*half + 20*np.maximum(0, err-half)
        values = [err.mean(), delta.mean(), low, high, 100*(err <= half).mean(),
                  2*half.mean(), score.mean()]
        assert np.isfinite(values).all()
        writer.writerow([tag, method, len(y), actual.size, *(f"{v:.3f}" for v in values)])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable research checks")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["test", "method", "n", "points", "mae", "delta_vs_offset",
                     "low", "high", "coverage90_pct", "width90", "interval_score90"])
    studies = cohorts(Path(sys.argv[1]))
    for key in ("H1", "H2", "M", "W"):
        evaluate(change(studies[key][1]), key, writer)
