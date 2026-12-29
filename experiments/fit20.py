"""Personal duration prediction for supervised fit20 machine sets only.

No general gym parameters. No model, IDs, or individual forecasts are written
by the evaluation. The same feature builder can score a pending set.
"""

import bisect

import numpy as np
import polars as pl
from sklearn.ensemble import HistGradientBoostingRegressor

from .fit20_data import KEYS, MACHINES, c


def design(rows):
    """Input is valid, unique person/machine/dates. The target may be null."""
    rows = rows.sort(KEYS + ["day"])
    if rows.select(KEYS + ["day"]).is_duplicated().any():
        raise ValueError("Resolve duplicate machine-days before forecasting")
    # Some recorded values exceed 86,400. Bound their influence on
    # predictors only. Keep the label and score all positive observations.
    y = c("y").clip(1, 300)
    kg = c("kg")
    d = rows.with_columns(
        (c("day").cum_count() - 1).over(KEYS).alias("n"),
        c("day").diff().dt.total_days().over(KEYS).alias("gap"),
        kg.shift().over(KEYS).alias("prev"),
        y.shift().over(KEYS).alias("last"),
        y.shift(2).over(KEYS).alias("lag2"),
        y.shift(3).over(KEYS).alias("lag3"),
        y.shift().over(KEYS + ["kg"]).alias("same_y"),
        c("day").shift().over(KEYS + ["kg"]).alias("same_day"),
        (kg.cum_count() - 1).over(KEYS + ["kg"]).alias("same_n"),
        kg.diff().shift().over(KEYS).alias("last_change"),
        y.ewm_mean(alpha=0.3, adjust=False).shift().over(KEYS).alias("ewma"),
        y.cum_sum().shift().over(KEYS).alias("past_sum"),
        y.rolling_median(3).shift().over(KEYS).alias("recent3"),
        y.rolling_median(6).shift().over(KEYS).alias("recent6"),
        y.rolling_mean(6).shift().over(KEYS).alias("mean6"),
        y.rolling_std(6).shift().over(KEYS).alias("sd6"),
        kg.log().rolling_mean(6).shift().over(KEYS).alias("log6"),
        (kg * y).rolling_sum(6).shift().over(KEYS).alias("work6"),
        kg.shift(6).over(KEYS).alias("kg6"),
        (c("day") - c("day").shift(6)).dt.total_days().over(KEYS).alias("days6"),
        c("day").diff().dt.total_days().shift().over(KEYS).alias("prior_gap"),
        y.ewm_mean(alpha=0.12, adjust=False).shift().over(KEYS).alias("slow"),
        y.ewm_mean(alpha=0.60, adjust=False).shift().over(KEYS).alias("fast"),
        kg.log()
        .ewm_mean(alpha=0.30, adjust=False)
        .shift()
        .over(KEYS)
        .alias("log_ewma"),
        y.ewm_mean(alpha=0.40, adjust=False)
        .shift()
        .over(KEYS + ["kg"])
        .alias("kg_ewma"),
        y.diff()
        .abs()
        .ewm_mean(alpha=0.20, adjust=False)
        .shift()
        .over(KEYS)
        .alias("noise"),
        kg.diff()
        .ne(0)
        .cast(pl.Float64)
        .ewm_mean(alpha=0.20, adjust=False)
        .shift()
        .over(KEYS)
        .alias("change_rate"),
        (kg.diff() > 0)
        .cast(pl.Float64)
        .ewm_mean(alpha=0.20, adjust=False)
        .shift()
        .over(KEYS)
        .alias("raise_rate"),
        y.sub(120)
        .abs()
        .ewm_mean(alpha=0.25, adjust=False)
        .shift()
        .over(KEYS)
        .alias("off_target"),
    )
    # Expanding medians without a per-row Python loop. Nulls cannot be
    # consumed as observations. Queries must come after the last observation.
    medians = np.zeros(len(d))
    starts = np.flatnonzero(d["n"].to_numpy() == 0)
    values = d["y"].to_numpy().clip(1, 300)
    for start, stop in zip(starts, [*starts[1:], len(d)]):
        v = values[start:stop]
        if not np.isfinite(v[:-1]).all():
            raise ValueError("Missing historical duration")
        # Causal ordered prefix medians.
        past = []
        for i, value in enumerate(v):
            if i:
                medians[start + i] = (past[i // 2] + past[(i - 1) // 2]) / 2
            bisect.insort(past, value)
    d = d.with_columns(
        pl.Series("median", medians),
        (c("past_sum") / c("n")).alias("mean"),
        (kg - c("prev")).alias("step"),
        (kg / c("prev")).log().alias("change"),
        (kg.log() - c("log6")).alias("vs6"),
        (c("prev") / c("kg6")).log().alias("trend"),
        (c("day") - c("same_day")).dt.total_days().alias("since_same"),
        c("same_y").fill_null(c("last")).alias("same"),
        c("recent6").filter(c("n") == 6).first().over(KEYS).alias("initial"),
        (kg.log() - c("log_ewma")).alias("vs_ewma"),
        (c("last") - c("slow")).alias("shock"),
        (c("ewma") - c("past_sum") / c("n")).alias("drift"),
        (c("prev") * c("last")).alias("work"),
    )
    return d.filter(c("n") >= 6).with_columns(
        (c("work") * (-c("gap").cast(pl.Float64) / 3).exp()).alias("discounted"),
        (c("work6") / c("days6")).alias("density"),
    )


HISTORY = [
    "machine",
    "n",
    "prev",
    "last",
    "lag2",
    "lag3",
    "ewma",
    "median",
    "mean",
    "recent3",
    "recent6",
    "mean6",
    "sd6",
    "trend",
    "last_change",
    "kg6",
]
LOAD = ["kg", "step", "change", "same_n", "same_y", "vs6"]
TIME = ["gap", "prior_gap", "days6", "since_same"]
WORK = ["work", "work6"]
ADAPT = [
    "slow",
    "fast",
    "noise",
    "change_rate",
    "raise_rate",
    "off_target",
    "shock",
    "drift",
]
ADAPT_LOAD = ["kg_ewma", "vs_ewma"]
DOSE = ["discounted", "density"]
VARIANTS = {
    "population": ["machine", "kg"],
    "no_current_load": HISTORY + TIME[:3] + WORK,
    "no_timing": HISTORY + LOAD + WORK,
    "timing": HISTORY + LOAD + TIME,
    "full": HISTORY + LOAD + TIME + WORK,
    "adaptive": HISTORY + LOAD + TIME + WORK + ADAPT + ADAPT_LOAD + DOSE,
    "compact": [
        "machine",
        "n",
        "last",
        "ewma",
        "slow",
        "noise",
        "off_target",
        "change_rate",
        "step",
        "change",
        "gap",
        "prev",
        "last_change",
        "prior_gap",
    ],
    "adaptive_no_timing": HISTORY + LOAD + WORK + ADAPT + ADAPT_LOAD,
    "adaptive_no_load": HISTORY + TIME[:3] + WORK + ADAPT + DOSE,
    "adaptive_no_work": HISTORY + LOAD + TIME + ADAPT + ADAPT_LOAD,
}


def matrix(rows, features):
    return rows.select(features).to_numpy().astype(float)


def baseline_fit(train):
    # Fit a robust population load correction per machine, then apply it to
    # each person's last value or mean of their preceding six. Negative slopes.
    slopes = {}
    for key in MACHINES:
        group = train.filter(c("machine") == key)
        for reference, delta in [
            ("last", "change"),
            ("mean6", "vs6"),
            ("ewma", "vs_ewma"),
            ("ewma", "change"),
        ]:
            gap = group[delta].to_numpy()
            error = (group["y"] - group[reference]).to_numpy()
            valid = np.abs(gap) > 1e-8
            ratios = error[valid] / gap[valid]
            order = np.argsort(ratios)
            weights = np.cumsum(np.abs(gap[valid][order]))
            slopes[key, reference, delta] = min(
                0.0, ratios[order[np.searchsorted(weights, weights[-1] / 2)]]
            )
    return slopes


def baselines(rows, slopes):
    result = {
        k: rows[k].to_numpy()
        for k in (
            "last",
            "median",
            "mean",
            "recent3",
            "recent6",
            "mean6",
            "initial",
            "same",
            "ewma",
            "slow",
            "fast",
        )
    }
    for reference, delta in [
        ("last", "change"),
        ("mean6", "vs6"),
        ("ewma", "vs_ewma"),
        ("ewma", "change"),
    ]:
        coef = np.select(
            [rows["machine"].to_numpy() == k for k in MACHINES],
            [slopes[k, reference, delta] for k in MACHINES],
        )
        result["adjust_" + reference + "_" + delta] = np.clip(
            result[reference] + coef * rows[delta].to_numpy(), 1, 300
        )
    return result


def train_model(train, features, iterations=100, *, residual=False):
    reg = HistGradientBoostingRegressor(
        loss="absolute_error",
        learning_rate=0.09,
        max_iter=iterations,
        max_leaf_nodes=15,
        min_samples_leaf=100,
        l2_regularization=2,
        early_stopping=False,
        random_state=7901,
    )
    target = train["y"] - train["ewma"] if residual else train["y"]
    return reg.fit(matrix(train, features), target.to_numpy())


# A stronger low-complexity reference. Estimate a personal level and a
# population slope for load shifts plus a linear correction for the latest set.
LINEAR = ["last", "mean6", "ewma", "median", "change", "vs_ewma", "last_change"]


def linear_x(rows):
    x = matrix(rows, LINEAR)
    x[:, :4] = (x[:, :4] - 120) / 20
    x[:, 4:6] = np.clip(x[:, 4:6], -0.25, 0.25) * 10
    x[:, 6] = np.clip(x[:, 6], -10, 10) / 5
    return np.column_stack((np.ones(len(x)), x))


def linear(train, rows):
    # Iteratively reweighted least squares for an absolute loss approximation.
    out = np.empty(len(rows))
    for key in MACHINES:
        tr = train.filter(c("machine") == key)
        x, y = linear_x(tr), tr["y"].to_numpy()
        beta = np.zeros(x.shape[1])
        beta[0] = 120.0
        for _ in range(20):
            w = 1 / np.maximum(1.0, abs(y - x @ beta))
            a = x.T * w
            beta = np.linalg.solve(a @ x + np.eye(len(beta)) * 1e-6, a @ y)
        mask = rows["machine"] == key
        out[mask.to_numpy()] = linear_x(rows.filter(mask)) @ beta
    return np.clip(out, 1, 300)


def residual_model(train, features, iterations=100):
    # Predict changes around the lifter's recent level, instead of forcing a
    # tree to relearn the identity function at uncommon levels.
    return train_model(train, features, iterations, residual=True)


def anchored(reg, rows, features):
    return np.clip(
        rows["ewma"].to_numpy() + reg.predict(matrix(rows, features)), 1, 300
    )
