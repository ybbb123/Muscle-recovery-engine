"""Reproduce fit20 development and locked comparisons. Aggregate output only."""

import argparse
import csv
from pathlib import Path

import numpy as np
import polars as pl

from .fit20 import (
    VARIANTS,
    anchored,
    baseline_fit,
    baselines,
    design,
    linear,
    matrix,
    residual_model,
    train_model,
)
from .fit20_data import MACHINES, c, load

CHOSEN = "adaptive"
REFERENCE = "linear"
ROUNDS = 180
SEED = 20261228
DRAWS = 10000


def prepare(split):
    raw, audit = load(split)
    year = {"val": 2015, "cal": 2015, "test": 2016}.get(split)
    window = (c("day").dt.year() == year) if year else pl.lit(True)
    audit["in_window"] = raw.filter(window).height
    audit["window_people"] = raw.filter(window)["person"].n_unique()
    cohort = design(raw).filter(window)
    audit["eligible"] = cohort.height
    audit["eligible_people"] = cohort["person"].n_unique()
    audit["extreme"] = cohort.filter(~c("y").is_between(20, 300)).height
    return cohort, audit


def compare(train, rows, final):
    scores = baselines(rows, baseline_fit(train))
    scores["linear"] = linear(train, rows)
    simple = list(scores)
    for key in ["population", "full", "adaptive"] if final else VARIANTS:
        features = VARIANTS[key]
        scores["direct_" + key] = train_model(train, features).predict(
            matrix(rows, features)
        )
    variants = (
        ["adaptive", "adaptive_no_timing", "adaptive_no_load", "adaptive_no_work"]
        if final
        else ["adaptive", "adaptive_no_work", "compact"]
    )
    for key in variants:
        f = VARIANTS[key]
        model = residual_model(train, f, ROUNDS)
        scores[key] = anchored(model, rows, f)
        if not final:
            for j, p in enumerate(model.staged_predict(matrix(rows, f)), 1):
                if j in (50, 100):
                    scores[key + "_" + str(j)] = np.clip(
                        p + rows["ewma"].to_numpy(), 1, 300
                    )
    return scores, simple


def scale_cell(rows):
    # No target or future data. Estimate a separate radius when load changes
    # and for people with relatively volatile prior durations.
    return (rows["step"].to_numpy() != 0).astype(int) * 2 + (
        rows["noise"].to_numpy() > 12
    ).astype(int)


def radii(cal, predictions):
    cells = scale_cell(cal)
    err = abs(cal["y"].to_numpy() - predictions)
    return np.array(
        [np.quantile(err[cells == i], 0.8, method="inverted_cdf") for i in range(4)]
    )


def intervals(rows, pred, widths):
    radius = widths[scale_cell(rows)]
    return np.maximum(0, pred - radius), pred + radius


def bootstrap(person, differences, seed, draws=DRAWS):
    """Cluster paired errors, preserving the denominator under resampling."""
    _, idx = np.unique(person, return_inverse=True)
    counts = np.bincount(idx)
    totals = np.stack([np.bincount(idx, weights=d) for d in differences.T], axis=1)
    theta = totals.sum(axis=0) / counts.sum()
    each = totals / counts[:, None]
    rng = np.random.default_rng(seed)
    boot = []
    for start in range(0, draws, 100):
        pick = rng.integers(0, len(counts), size=(min(draws - start, 100), len(counts)))
        weights = np.zeros((len(pick), len(counts)))
        np.add.at(weights, (np.arange(len(pick))[:, None], pick), 1)
        boot.append((weights @ totals) / (weights @ counts)[:, None])
    boot = np.concatenate(boot)
    sd = boot.std(axis=0, ddof=1)
    spread = np.max(abs(boot - theta) / np.maximum(sd, 1e-12), axis=1)
    critical = np.quantile(spread, 0.95)
    return {
        "delta": theta,
        "low": np.quantile(boot, 0.025, axis=0),
        "high": np.quantile(boot, 0.975, axis=0),
        "sim_low": theta - critical * sd,
        "sim_high": theta + critical * sd,
        "balanced_delta": each.mean(axis=0),
        "fraction_better": (each < 0).mean(axis=0),
    }


def masks(rows):
    gap, step = rows["gap"].to_numpy(), rows["step"].to_numpy()
    first_half = rows["day"].dt.month().to_numpy() <= 6
    return {
        "all": np.ones(len(rows), dtype=bool),
        **{v: rows["machine"].to_numpy() == m for m, v in MACHINES.items()},
        "jan_jun": first_half,
        "jul_dec": ~first_half,
        "same_load": step == 0,
        "raised": step > 0,
        "lowered": step < 0,
        "days_1_3": gap <= 3,
        "days_4_6": (gap >= 4) & (gap < 7),
        "days_7": gap == 7,
        "days_8_14": (gap > 7) & (gap <= 14),
        "days_15_plus": gap > 14,
        "history_6_11": rows["n"].to_numpy() < 12,
        "history_12_plus": rows["n"].to_numpy() >= 12,
        "duration_20_300": rows["y"].is_between(20, 300).to_numpy(),
    }


def write(dest, lines):
    with dest.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(lines[0]), lineterminator="\n")
        writer.writeheader()
        for row in lines:
            writer.writerow(
                {k: f"{v:.6f}" if isinstance(v, float) else v for k, v in row.items()}
            )


def run(final, out):
    out.mkdir(exist_ok=True, parents=True)
    train, audit = prepare("train")
    name = "test" if final else "val"
    data, flow = prepare(name)
    ledger = [dict(split="train", **audit), dict(split=name, **flow)]
    if final:
        cal, audit_cal = prepare("cal")
        ledger.insert(1, dict(split="cal", **audit_cal))
        combined = pl.concat([cal, data])
    else:
        combined = data
    print("Eligible", name, len(data), flush=True)
    scores, simple = compare(train, combined, final)
    pred = {k: v[-len(data) :] for k, v in scores.items()}
    y = data["y"].to_numpy()
    errors = {k: abs(v - y) for k, v in pred.items()}
    write(out / (name + "_flow.csv"), ledger)
    summary = []
    for k, e in errors.items():
        summary.append(
            {
                "model": k,
                "family": "simple" if k in simple else "tree",
                "mae": e.mean(),
                "bias": (pred[k] - y).mean(),
                "median_ae": np.median(e),
            }
        )
    write(out / (name + "_scores.csv"), summary)
    print(
        "Best simple",
        min(simple, key=lambda k: errors[k].mean()),
        "chosen MAE",
        errors[CHOSEN].mean(),
        flush=True,
    )
    if not final:
        return
    widths = radii(cal, scores[CHOSEN][: len(cal)])
    lo, hi = intervals(data, pred[CHOSEN], widths)
    write(
        out / "calibration.csv",
        [
            {"cell": i, "n": int(sum(scale_cell(cal) == i)), "radius": w}
            for i, w in enumerate(widths)
        ],
    )
    comparators = [k for k in scores if k != CHOSEN]
    diffs = np.column_stack([errors[CHOSEN] - errors[k] for k in comparators])
    ids = data["person"].to_numpy()
    results = bootstrap(ids, diffs, SEED)
    write(
        out / "paired.csv",
        [
            dict(reference=k, **{metric: val[j] for metric, val in results.items()})
            for j, k in enumerate(comparators)
        ],
    )
    groups = []
    for j, (group, mask) in enumerate(masks(data).items()):
        if not mask.any():
            continue
        comparison = [
            REFERENCE,
            "adaptive_no_timing",
            "adaptive_no_load",
            "adaptive_no_work",
        ]
        stats = bootstrap(
            ids[mask],
            diffs[mask][:, [comparators.index(k) for k in comparison]],
            SEED + j + 1,
            5000,
        )
        for i, k in enumerate(comparison):
            groups.append(
                {
                    "group": group,
                    "reference": k,
                    "n": int(mask.sum()),
                    "members": len(np.unique(ids[mask])),
                    "mae": errors[CHOSEN][mask].mean(),
                    "base_mae": errors[k][mask].mean(),
                    "delta": stats["delta"][i],
                    "low": stats["low"][i],
                    "high": stats["high"][i],
                    "bias": (pred[CHOSEN] - y)[mask].mean(),
                    "coverage": ((lo <= y) & (y <= hi))[mask].mean(),
                    "width": (hi - lo)[mask].mean(),
                }
            )
    write(out / "strata.csv", groups)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["develop", "locked"])
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.mode == "locked", args.output)
