"""Cross-study stress test of the browser's regression primitive.

No participant identifiers or raw rows are printed or stored. Only shared time
points on the exercised knee are compared. This does not evaluate gym reps.
"""
import csv
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/research/phase-05"))
from data import cohorts, change


def issue(train, previous):
    request = json.dumps({"pairs": train.tolist(), "prior": previous.tolist()}, allow_nan=False)
    code = """
    import {fit} from './prototype/static/twin.js';
    import {readFileSync} from 'node:fs';
    const {pairs,prior}=JSON.parse(readFileSync(0,'utf8'));
    const predict=fit(pairs.map(([x,y])=>({x:[x],y})));
    console.log(JSON.stringify(prior.map(v=>predict([v]))));
    """
    return np.array(json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e", code], cwd=ROOT, input=request, text=True
    )))


def evaluate(train, test, rng):
    earlier, actual = test.T
    predictions = {
        "ridge": issue(train, earlier),
        "frozen_mean": np.full_like(actual, train[:, 1].mean()),
        "last": earlier,
        "offset": earlier + np.diff(train, axis=1).mean(),
    }
    # Train-only leave-one-out residuals. Nominal empirical range is descriptive.
    loo = np.array([
        issue(np.delete(train, i, axis=0), train[i:i+1, 0])[0]
        for i in range(len(train))
    ])
    radius = np.quantile(abs(loo-train[:, 1]), .8, method="inverted_cdf")
    error = predictions["ridge"] - actual
    draws = rng.integers(len(test), size=(10000, len(test)))
    for key in ("frozen_mean", "last", "offset"):
        base = abs(predictions[key] - actual)
        delta = abs(error) - base
        lo, hi = np.quantile(delta[draws].mean(axis=1), [.025, .975])
        yield [key, len(test), *(f"{v:.3f}" for v in (
            abs(error).mean(), base.mean(), delta.mean(), lo, hi, error.mean(),
            np.mean(abs(error) <= radius), 2*radius,
        ))]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Extraction checks require assertions.")
    panels = {}
    for k, (hours, raw, _) in cohorts(Path(sys.argv[1])).items():
        if k in ("M", "W"):
            panels[k] = change(raw)[:, [hours.index(h) for h in (48, 72)]]
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("train test baseline n mae base_mae delta low high bias coverage width".split())
    for a, b in (("M", "W"), ("W", "M")):
        for row in evaluate(panels[a], panels[b], np.random.default_rng(478)):
            out.writerow([a, b, *row])
