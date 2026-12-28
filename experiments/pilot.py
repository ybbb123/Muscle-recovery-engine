"""Retrospective stress test only. Same audited workbook, separate endpoints.

Report per-lifter paired errors. Fit each shared slope without that lifter.
Never use current-session outcomes, including current volume, as predictors.
"""

import csv
import importlib.util
import sys
from pathlib import Path

import numpy as np

path = Path(__file__).resolve().parents[1] / "docs/research/audit/sessions.py"
spec = importlib.util.spec_from_file_location("repeated_sets", path)
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)


def candidates(block, j, endpoint):
    history = block[:, :j]
    loads = np.log(block[:, : j + 1, 0, 0])
    y = history[:, :, 0, endpoint]
    # Preceding workout volume, restricted to this exercise. Do not impute
    # the incomplete session. Mask the same training pairs for both models.
    volume = np.sum(history[..., 0] * history[..., 3], axis=2)
    x = np.stack([loads[:, 1:], np.log(volume)], axis=2)
    result = study.issue(block, j, endpoint)
    result["trend"] = np.maximum(0, y[:, -1] + np.median(np.diff(y, axis=1), axis=1))
    result["frozen_slope"] = (
        study.issue(block, 4, endpoint)["shared_slope"]
        if j == 4
        else study.predict(block[:, :4, 0, 0], y[:, :4], block[:, j, 0, 0])[
            "shared_slope"
        ]
    )
    for dims, name in ((1, "matched_load_only"), (2, "matched_plus_volume")):
        rows = []
        for k, features in enumerate(x[:, :, :dims]):
            valid = np.isfinite(x[k, :-1]).all(axis=1)
            fit = features[:-1][valid]
            target = y[k, 1:][valid]
            rows.append(
                (
                    fit - fit.mean(axis=0),
                    target - target.mean(),
                    features[-1] - fit.mean(axis=0),
                    target.mean(),
                )
            )
        predictions = []
        for i, (_, _, delta, center) in enumerate(rows):
            train = [r for k, r in enumerate(rows) if k != i]
            a = np.vstack([r[0] for r in train])
            b = np.concatenate([r[1] for r in train])
            coef = np.linalg.lstsq(a, b, rcond=None)[0]
            predictions.append(
                max(0, center + delta @ coef)
                if np.isfinite(x[i, -1]).all() and np.isfinite(delta).all()
                else np.nan
            )
        result[name] = np.array(predictions)
    return result


def evaluate(block, endpoint, group):
    scores = {}
    for j in (4, 5):
        for key, pred in candidates(block, j, endpoint).items():
            scores.setdefault(key, []).append(pred - block[:, j, 0, endpoint])
    rng = np.random.default_rng(20261228)
    draws = rng.integers(len(group), size=(10000, len(group)))
    for name, base in [
        ("matched_plus_volume", "matched_load_only"),
        ("shared_slope", "frozen_slope"),
        ("trend", "personal_median"),
        ("shared_slope", "personal_median"),
        ("nearest_load", "personal_median"),
        ("personal_median", "frozen_population"),
    ]:
        err, ref = np.array(scores[name]), np.array(scores[base])
        valid = np.isfinite(err) & np.isfinite(ref)
        a = np.where(valid, np.abs(err), np.nan)
        b = np.where(valid, np.abs(ref), np.nan)
        d = a - b
        cluster = np.nansum(d, axis=0)
        denom = valid.sum(axis=0)
        boot = cluster[draws].sum(axis=1) / denom[draws].sum(axis=1)
        lo, hi = np.quantile(boot, [0.025, 0.975])
        yield [
            name,
            base,
            int(valid.sum()),
            err.size,
            *[
                round(float(x), 4)
                for x in (
                    np.nanmean(a),
                    np.nanmean(b),
                    np.mean(err[valid]),
                    np.nanmean(d),
                    lo,
                    hi,
                    np.nanmean(d[:, group == "young"]),
                    np.nanmean(d[:, group == "old"]),
                    np.nanmean(d[1]),
                )
            ],
        ]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    groups, exercises = study.read_sets(Path(sys.argv[1]))
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(
        [
            "exercise",
            "endpoint",
            "candidate",
            "baseline",
            "n",
            "eligible",
            "mae",
            "base_mae",
            "bias",
            "delta",
            "low",
            "high",
            "young_delta",
            "older_delta",
            "session6_delta",
        ]
    )
    for exercise, block in exercises.items():
        for endpoint, label in [(2, "reported_2RIR"), (3, "failure")]:
            for result in evaluate(block, endpoint, groups):
                out.writerow([exercise, label, *result])
