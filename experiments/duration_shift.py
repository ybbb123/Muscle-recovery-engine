"""Additional untouched entrants from 2017, after the original protocol window."""

import argparse
from hashlib import file_digest
from pathlib import Path

import numpy as np
import polars as pl

from .duration_benchmark import (
    CHOSEN,
    REFERENCE,
    SEED,
    bootstrap,
    compare,
    intervals,
    masks,
    prepare,
    radii,
    write,
)
from .fit20 import design
from .fit20_data import KEYS, LOCAL, MACHINES, PIN, c


def entrants(filename=LOCAL / "fit20_final.csv"):
    with filename.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != PIN:
            raise ValueError("Unexpected fit20 archive revision")
    raw = pl.scan_csv(
        filename, infer_schema=False, null_values=["NA", ""]
    ).with_columns(
        c("sessionDate")
        .str.slice(0, 10)
        .str.to_date("%Y-%m-%d", strict=False)
        .alias("day")
    )
    preview = raw.select("memberId").head(3000).collect()["memberId"].drop_nulls()
    metadata = (
        raw.select("memberId", "sessionId", "sessionNumber", "day", "birthMonth")
        .filter(c("memberId").is_not_null() & (c("day") < pl.date(2018, 1, 1)))
        .unique()
        .collect()
    )
    earlier = metadata.filter(c("day").dt.year() < 2017)["memberId"].unique()
    m = metadata.filter(c("day") > pl.date(2009, 1, 1))
    bad = set(
        m.group_by("memberId")
        .agg(c("birthMonth").n_unique().alias("n"))
        .filter(c("n") != 1)["memberId"]
    )
    for key in ["sessionId", "sessionNumber"]:
        pairs = (
            m.join(m, on=["birthMonth", "day", key])
            .filter(c("memberId") < c("memberId_right"))
            .group_by("memberId", "memberId_right")
            .agg(c("day").n_unique().alias("n"))
            .filter(c("n") >= 3)
        )
        bad.update(pairs["memberId"])
        bad.update(pairs["memberId_right"])
    new = set(m["memberId"]) - set(earlier) - set(preview)
    audit = {"new_ids": len(new), "quarantined": len(new & bad)}
    rows = (
        raw.filter(
            (c("day").dt.year() == 2017) & c("memberId").is_in(sorted(new - bad))
        )
        .select(
            c("memberId").alias("person"),
            "sessionId",
            "sessionNumber",
            "day",
            c("machineId").cast(pl.Int32).alias("machine"),
            (c("birthMonth") + "-01")
            .str.to_date("%Y-%m-%d", strict=False)
            .alias("born"),
            c("exerciseWeight").cast(pl.Float64).alias("kg"),
            c("exerciseDuration").cast(pl.Float64).alias("y"),
        )
        .collect()
    )
    if set(rows["person"]) & set(earlier):
        raise ValueError("Member overlap")
    audit["dated"] = len(rows)
    rows = rows.filter(
        c("day").min().over("person") >= c("born").dt.offset_by("18y1mo")
    ).drop("born")
    audit["adult"] = len(rows)
    rows = (
        rows.filter(c("machine").is_in(list(MACHINES)))
        .unique()
        .drop("sessionId", "sessionNumber")
    )
    audit["distinct"] = len(rows)
    rows = rows.filter(pl.len().over(KEYS + ["day"]) == 1)
    audit["unique_day"] = len(rows)
    rows = rows.filter(
        (c("kg") > 0)
        & pl.when(c("machine") == 1001).then(c("kg") <= 200).otherwise(c("kg") < 116)
    )
    audit["valid_load"] = len(rows)
    rows = rows.filter(c("y").is_finite() & (c("y") > 0))
    audit.update(valid_duration=len(rows), members=rows["person"].n_unique())
    data = design(rows)
    audit.update(
        eligible=len(data),
        eligible_people=data["person"].n_unique(),
        extreme=len(data.filter(~c("y").is_between(20, 300))),
    )
    return data, audit


def table(train, rows, known):
    """Back off sparse training cells. No use of test outcomes."""

    def bins(frame):
        fields = [
            c("machine"),
            (c("last") / 10).floor().alias("last_bin"),
            (c("ewma") / 10).floor().alias("mean_bin"),
        ]
        if known:
            fields.append(c("step").sign().alias("direction"))
        return frame.select(fields)

    t = bins(train).with_columns((train["y"] - train["ewma"]).alias("resid"))
    x = bins(rows)
    keys = (["direction"] if known else []) + ["machine", "last_bin", "mean_bin"]
    correction = np.zeros(len(x))
    for end in range(1, len(keys) + 1):
        group = keys[:end]
        medians = (
            t.group_by(group)
            .agg(pl.len().alias("n"), c("resid").median())
            .filter(c("n") >= 40)
        )
        delta = x.join(medians, on=group, how="left", maintain_order="left")[
            "resid"
        ].to_numpy()
        correction = np.where(np.isfinite(delta), delta, correction)
    return np.clip(rows["ewma"].to_numpy() + correction, 1, 300)


def run(out):
    out.mkdir(exist_ok=True, parents=True)
    train, _ = prepare("train")
    cal, _ = prepare("cal")
    rows, flow = entrants()
    write(out / "shift_flow.csv", [flow])
    scores, simple = compare(train, pl.concat([cal, rows.select(cal.columns)]), True)
    widths = radii(cal, scores[CHOSEN][: len(cal)])
    scores = {name: v[len(cal) :] for name, v in scores.items()}
    scores["table"] = table(train, rows, True)
    scores["history_table"] = table(train, rows, False)
    y = rows["y"].to_numpy()
    err = {k: abs(v - y) for k, v in scores.items()}
    lo, hi = intervals(rows, scores[CHOSEN], widths)
    ids = rows["person"].to_numpy()
    comparisons = [(CHOSEN, k) for k in scores if k != CHOSEN] + [
        ("adaptive_no_load", "history_table"),
        ("adaptive_no_load", "ewma"),
    ]
    groups = masks(rows)
    groups["short_unchanged"] = groups["same_load"] & groups["days_1_3"]
    results = []
    for j, (group, mask) in enumerate(groups.items()):
        if not mask.any():
            continue
        pairs = (
            comparisons
            if j == 0
            else [(CHOSEN, k) for k in (REFERENCE, "adaptive_no_timing", "table")]
        )
        stats = bootstrap(
            ids[mask],
            np.column_stack([err[a][mask] - err[b][mask] for a, b in pairs]),
            SEED + j,
            5000 if j else 10000,
        )
        for i, (a, b) in enumerate(pairs):
            calibrated = a == CHOSEN
            results.append(
                dict(
                    group=group,
                    model=a,
                    reference=b,
                    original_simple=b in simple,
                    n=int(mask.sum()),
                    members=len(np.unique(ids[mask])),
                    mae=err[a][mask].mean(),
                    base_mae=err[b][mask].mean(),
                    **{k: v[i] for k, v in stats.items()},
                    bias=(scores[a] - y)[mask].mean(),
                    coverage=((lo <= y) & (y <= hi))[mask].mean() if calibrated else "",
                    width=(hi - lo)[mask].mean() if calibrated else "",
                )
            )
    write(out / "shift.csv", results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    run(parser.parse_args().output)
