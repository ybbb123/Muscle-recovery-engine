"""Fail closed on the first necessary condition for adding a recovery effect."""

import argparse
import csv
from math import isfinite
from pathlib import Path


def check(folder):
    with (folder / "holdout.csv").open() as stream:
        scores = {}
        for r in csv.DictReader(stream):
            k = r["source"], r["group"], r["method"]
            if k in scores or not isfinite(float(r["mae"])) or int(r["n"]) <= 0:
                raise ValueError("Invalid challenge result")
            scores[k] = r
    candidates = ["gap", "combined", "all"] + [
        f"{name}{tau}"
        for name in ("sets", "work", "missing", "other", "overlap")
        for tau in (24, 72)
    ]
    candidates += ["center_" + name for name in candidates]
    passed = []
    for feature in candidates:
        margins = []
        for log in ("hevy", "strong"):
            for group in ("all", "short_same"):
                base = scores[log, group, "conditional"]
                candidate = scores[log, group, feature]
                if base["n"] != candidate["n"] or candidate["people"] != "1":
                    raise ValueError("Incompatible denominators")
                margins.append(float(candidate["mae"]) - float(base["mae"]))
        if max(margins) < 0:
            passed.append(feature)
        print(f"{feature:22s}", *(f"{delta:+.4f}" for delta in margins))
    print(
        f"{len(passed)} of {len(candidates)} pass the first screen. Two individual logs cannot establish reliability."
    )
    return passed


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    print(
        "MAE change in reps, Hevy all / short unchanged, Strong all / short unchanged"
    )
    check(parser.parse_args().folder)
