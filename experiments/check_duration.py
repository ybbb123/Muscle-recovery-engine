"""Check the predeclared duration criteria from aggregate results alone."""

import argparse
import csv
from math import isfinite
from pathlib import Path


def records(folder, name):
    with (folder / f"{name}.csv").open(newline="") as f:
        return list(csv.DictReader(f))


def number(row, key):
    x = float(row[key])
    if not isfinite(x):
        raise ValueError(f"Invalid {key}")
    return x


def check(folder):
    dev = [r for r in records(folder, "val_scores") if r["family"] == "simple"]
    winner = min(dev, key=lambda r: number(r, "mae"))["model"]
    names = {r["model"] for r in dev}
    if len(names) != 16 or winner != "linear":
        raise ValueError("Unexpected baseline family or validation winner")
    first = records(folder, "strata")
    second = [r for r in records(folder, "shift") if r["model"] == "adaptive"]
    for year, strata, pooled in [
        (2016, first, records(folder, "paired")),
        (2017, second, [r for r in second if r["group"] == "all"]),
    ]:
        refs = {r["reference"]: r for r in pooled}
        groups = {r["group"]: r for r in strata if r["reference"] == winner}
        if any(number(refs[k], "sim_high") >= 0 for k in names):
            raise ValueError(f"{year} simultaneous test failed")
        if number(refs[winner], "high") >= 0:
            raise ValueError(f"{year} primary paired interval includes no benefit")
        all_rows = groups["all"]
        for parts in [("leg_press", "chest_press", "pulldown"), ("jan_jun", "jul_dec")]:
            if sum(int(groups[k]["n"]) for k in parts) != int(all_rows["n"]):
                raise ValueError("Incomplete stratum totals")
            if any(number(groups[k], "delta") >= 0 for k in parts):
                raise ValueError(f"{year} stratum regression")
        delta = number(refs[winner], "delta")
        base = number(all_rows, "base_mae")
        if abs(number(all_rows, "mae") - base - delta) > 2e-6:
            raise ValueError("Inconsistent paired result")
        print(
            f"{year} passed, {-100 * delta / base:.2f}% lower MAE than {winner}, n={all_rows['n']}"
        )
    short = next(
        r
        for r in second
        if r["group"] == "short_unchanged" and r["reference"] == winner
    )
    print(
        f"Secondary check, 2017 unchanged load after 1–3 days, paired 95% interval [{short['low']}, {short['high']}]"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    check(parser.parse_args().folder)
