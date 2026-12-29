"""Size the prospective comparison in docs/pilot/protocol.md.

The public logs inform noise only. They are spent and cannot confirm either rule.
Every value in PLAN is a proposal, not a finding.
"""

import argparse
import csv
import io
import json
import subprocess
from math import ceil, sqrt
from pathlib import Path
from statistics import NormalDist, mean, stdev
from zipfile import ZipFile

import numpy as np

from .median import extract
from .public_logs import read_log
from .reps import verify, write

ROOT = Path(__file__).resolve().parents[1]
Z = NormalDist().inv_cdf
PLAN = {
    "margin": 0.10,  # reps per forecast
    "between": 0.10,  # SD of the true rule difference across lifters
    "within": 1.30,  # SD of one paired difference in absolute error
    "design_effect": 1.5,  # repeated forecasts on the same lift
    "forecasts": 24,  # scored per completing lifter
    "alpha": 0.05,  # two-sided
    "power": 0.80,
    "attrition": 0.43,
}


def saved_differences():
    """One published lifter-level difference per clocked log, challenger minus v2."""
    with (ROOT / "docs/median/support/results.csv").open() as f:
        out = {
            r["source"]: float(r["delta"])
            for r in csv.DictReader(f)
            if r["sample"] == "rated" and r["group"] == "supported"
        }
    with (ROOT / "docs/personal/holdout.csv").open() as f:
        mae = {
            (r["source"], r["method"]): float(r["mae"])
            for r in csv.DictReader(f)
            if r["group"] == "all"
        }
    for s in ("hevy", "strong"):
        out[s] = mae[s, "three"] - mae[s, "conditional"]
    return out


def lifter_sd(p):
    return sqrt(
        p["between"] ** 2 + p["within"] ** 2 * p["design_effect"] / p["forecasts"]
    )


def t_quantile(q, df):
    # Cornish-Fisher expansion. Error is below 0.001 at the df used here.
    z = Z(q)
    return z + (z**3 + z) / (4 * df) + (5 * z**5 + 16 * z**3 + 3 * z) / (96 * df**2)


def completers(p):
    """Lifters needed to place the whole interval inside the margin at no difference."""
    sd, half = lifter_sd(p), (1 - p["power"]) / 2
    n = 10
    while True:
        need = t_quantile(1 - p["alpha"] / 2, n - 1) + t_quantile(1 - half, n - 1)
        if n >= (need * sd / p["margin"]) ** 2:
            return n
        n += 1


def enrolled(n, p):
    return ceil(n / (1 - p["attrition"]))


def simulate(n, p, truth, draws=40000, seed=7103):
    """Chance of each registered verdict, given the true average difference."""
    rng = np.random.default_rng(seed)
    sd = lifter_sd(p)
    centre = rng.normal(truth, sd / sqrt(n), draws)
    spread = sd * np.sqrt(rng.chisquare(n - 1, draws) / (n - 1))
    radius = t_quantile(1 - p["alpha"] / 2, n - 1) * spread / sqrt(n)
    lo, hi = centre - radius, centre + radius
    m = p["margin"]
    return {
        "switch": float(np.mean(hi < -m)),
        "same": float(np.mean((lo > -m) & (hi < m))),
        "worse": float(np.mean(lo > m)),
    }


def noise(folder):
    """Reproduce the published differences, then measure single-forecast noise."""
    logs = {}
    for key in ("hevy", "strong"):
        logs[key] = [
            [
                {"load": v["sets"][0]["load"], "y": v["sets"][0]["reps"]}
                for v in s["visits"]
            ]
            for s in read_log(folder, key)[0]
        ]
    with (ROOT / "docs/median/extension/sources.csv").open() as f:
        source = next(r for r in csv.DictReader(f) if r["id"] == "jk")
    with ZipFile(folder / "jk.zip") as z:
        data = z.read("strong.csv")
    verify(data, source["sha256"])
    rows = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    logs["jk"] = [
        [{"load": v["load"], "y": v["y"]} for v in s if v["rated"]]
        for s in extract(rows, source)[0]
    ]
    out = subprocess.check_output(
        ["node", Path(__file__).with_suffix(".mjs")], input=json.dumps(logs).encode()
    )
    return json.loads(out)


def scenarios():
    base = PLAN
    changes = [
        ("proposed", {}),
        ("margin 0.05", {"margin": 0.05}),
        ("margin 0.15", {"margin": 0.15}),
        ("margin 0.20", {"margin": 0.20}),
        ("12 forecasts each", {"forecasts": 12}),
        ("36 forecasts each", {"forecasts": 36}),
        ("between-lifter SD 0.15", {"between": 0.15}),
        ("single-forecast SD 1.0", {"within": 1.0}),
        ("design effect 1.0", {"design_effect": 1.0}),
        ("design effect 2.0", {"design_effect": 2.0}),
        ("power 0.90", {"power": 0.90}),
    ]
    for name, change in changes:
        p = {**base, **change}
        n = completers(p)
        yield {
            "scenario": name,
            **p,
            "lifter_sd": round(lifter_sd(p), 4),
            "completers": n,
            "enrolled": enrolled(n, p),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--logs", type=Path, help="Folder with the three archives")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    rows = list(scenarios())
    write(args.out / "size.csv", rows)
    n = rows[0]["completers"]
    write(
        args.out / "power.csv",
        [
            {"true_difference": d, "completers": n, **simulate(n, PLAN, d)}
            for d in (0.10, 0.05, 0.0, -0.02, -0.05, -0.10, -0.15, -0.20, -0.25)
        ],
    )
    d = saved_differences()
    print("saved differences", {k: round(v, 4) for k, v in d.items()})
    print("mean", round(mean(d.values()), 4), "SD", round(stdev(d.values()), 4))
    for r in rows:
        print(r["scenario"], r["lifter_sd"], r["completers"], r["enrolled"])
    if args.logs:
        write(args.out / "noise.csv", noise(args.logs))


if __name__ == "__main__":
    main()
