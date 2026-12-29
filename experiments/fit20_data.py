"""Pinned fit20 source. No output of participant or session records."""

from hashlib import file_digest, sha256
from pathlib import Path

import polars as pl

PIN = "1897b2e555dd6124302583a6116aa5cd72f965817a5a25f74026c91461eb7ea2"
LOCAL = Path(__file__).resolve().parents[1] / "artifacts/local/longitudinal"
MACHINES = {1001: "leg_press", 3001: "chest_press", 5001: "pulldown"}
KEYS = ["person", "machine"]
c = pl.col


def partition(s):
    return int.from_bytes(sha256(s.encode()).digest()[:8], "big") % 10


def quarantine(raw):
    # Identity audit only. Session numbers and IDs are not globally unique.
    m = (
        raw.select(
            "memberId", "sessionDate", "sessionId", "birthMonth", "sessionNumber"
        )
        .filter(
            c("sessionDate")
            .str.slice(0, 10)
            .is_between(pl.lit("2009-01-02"), pl.lit("2016-12-31"))
        )
        .unique()
        .collect()
    )
    bad = set(
        m.group_by("memberId")
        .agg(c("birthMonth").n_unique().alias("n"))
        .filter(c("n") != 1)["memberId"]
    )
    for key in ["sessionId", "sessionNumber"]:
        pairs = (
            m.join(m, on=["birthMonth", "sessionDate", key])
            .filter(c("memberId") < c("memberId_right"))
            .group_by("memberId", "memberId_right")
            .agg(c("sessionDate").n_unique().alias("n"))
            .filter(c("n") >= 3)
        )
        bad.update(pairs["memberId"])
        bad.update(pairs["memberId_right"])
    return bad


def load(split, path=LOCAL / "fit20_final.csv"):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != PIN:
            raise ValueError("Unexpected fit20 archive revision")
    cols = [
        "sessionId",
        "sessionNumber",
        "memberId",
        "machineId",
        "sessionDate",
        "birthMonth",
        "exerciseWeight",
        "exerciseDuration",
    ]
    raw = pl.scan_csv(path, infer_schema=False, null_values=["NA", ""]).select(cols)
    members = raw.select("memberId").collect().to_series()
    preview = set(members.head(3000))
    low, high, year = {
        "train": (0, 5, 2014),
        "val": (6, 6, 2015),
        "cal": (7, 7, 2015),
        "test": (8, 9, 2016),
    }[split]
    bad = quarantine(raw)
    ids = sorted(
        s
        for s in members.unique()
        if s
        and s not in bad
        and low <= partition(s) <= high
        and (split == "train" or s not in preview)
    )
    data = (
        raw.filter(c("memberId").is_in(ids))
        .select(
            c("memberId").alias("person"),
            c("sessionId"),
            c("sessionNumber"),
            c("machineId").cast(pl.Int32).alias("machine"),
            c("sessionDate")
            .str.slice(0, 10)
            .str.to_date("%Y-%m-%d", strict=False)
            .alias("day"),
            (c("birthMonth") + "-01")
            .str.to_date("%Y-%m-%d", strict=False)
            .alias("born"),
            c("exerciseWeight").cast(pl.Float64).alias("kg"),
            c("exerciseDuration").cast(pl.Float64).alias("y"),
        )
        .filter((c("day") > pl.date(2009, 1, 1)) & (c("day").dt.year() <= year))
        .collect()
    )
    counts = {"quarantine_archive": len(bad), "dated": data.height}
    # Require actual adulthood by month at first observation. Do not retain DOB.
    data = data.filter(
        c("day").min().over("person") >= c("born").dt.offset_by("18y1mo")
    ).drop("born")
    counts["adult"] = data.height
    data = data.filter(c("machine").is_in(list(MACHINES)))
    counts["machines"] = data.height
    data = data.unique().drop("sessionId", "sessionNumber")
    counts["distinct"] = data.height
    data = data.filter(pl.len().over(KEYS + ["day"]) == 1)
    counts["unique_day"] = data.height
    data = data.filter(
        (c("kg") > 0)
        & pl.when(c("machine") == 1001).then(c("kg") <= 200).otherwise(c("kg") < 116)
    )
    counts["valid_load"] = data.height
    data = data.filter(c("y").is_finite() & (c("y") > 0)).sort(KEYS + ["day"])
    counts["valid_duration"] = data.height
    counts["members"] = data["person"].n_unique()
    return data, counts
