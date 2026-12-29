"""Source-balanced comparison of simple first-set baselines and candidate features."""

import argparse
import json
import subprocess
from collections import defaultdict
from math import ceil, floor
from pathlib import Path
from statistics import mean

from .public_logs import PINS, read_log
from .reps import LOCAL, hit, leg, write
from .reps_auxiliary import read


def development(folder):
    return {
        "failure": hit(folder / "aridoge13.zip")[0],
        "leg": [d for d in leg(folder / "dose.xlsx")[0] if d["clock"] == "schedule_72"],
        "weekly": read("weekly", folder),
        "shifted": read("shifted", folder),
    }


def compare(sources, out, mode):
    out.mkdir(exist_ok=True, parents=True)
    result = []
    coverage = []
    for name, items in sources.items():
        p = subprocess.run(
            ["node", str(Path(__file__).with_suffix(".mjs")), mode],
            input=json.dumps([{"visits": d["visits"]} for d in items]),
            text=True,
            capture_output=True,
            check=True,
        )
        scores = defaultdict(list)
        results = json.loads(p.stdout)
        bands = [r for rows in results for r in rows if r["radius"] > 0]
        coverage.append(
            {
                "source": name,
                "forecasts": sum(map(len, results)),
                "series": sum(bool(rows) for rows in results),
                "with_band": len(bands),
                "covered": sum(
                    floor(r["predictions"]["conditional"] - r["radius"])
                    <= r["y"]
                    <= ceil(r["predictions"]["conditional"] + r["radius"])
                    for r in bands
                ),
                "width": mean(
                    ceil(r["predictions"]["conditional"] + r["radius"])
                    - max(0, floor(r["predictions"]["conditional"] - r["radius"]))
                    for r in bands
                )
                if bands
                else None,
            }
        )
        for d, rows in zip(items, results, strict=True):
            for r in rows:
                for group in ["all", "same" if r["same"] else "changed"] + (
                    ["short_same"]
                    if r["same"] and r["gap"] <= 72 and name != "leg"
                    else []
                ):
                    for method, v in r["predictions"].items():
                        scores[group, method, d.get("subject", 0)].append(v - r["y"])
        for group, k in sorted({(g, k) for g, k, _ in scores}):
            errors = [a for (g, m, _), a in scores.items() if (g, m) == (group, k)]
            result.append(
                {
                    "source": name,
                    "group": group,
                    "method": k,
                    "n": sum(map(len, errors)),
                    "people": len(errors),
                    "mae": mean(mean(map(abs, a)) for a in errors),
                    "bias": mean(mean(a) for a in errors),
                }
            )
    write(out / (mode + ".csv"), result)
    write(out / (mode + "_coverage.csv"), coverage)
    for g in ["all", "same", "changed"]:
        summary = defaultdict(list)
        for r in result:
            if r["group"] == g:
                summary[r["method"]].append(r["mae"])
        print(g, sorted((round(mean(v), 4), k) for k, v in summary.items()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("mode", choices=["development", "holdout"])
    parser.add_argument("--source", type=Path, default=LOCAL)
    args = parser.parse_args()
    if args.mode == "development":
        compare(development(args.source), args.out, args.mode)
    else:
        pairs = {k: read_log(args.source, k) for k in PINS}
        compare({k: d for k, (d, _) in pairs.items()}, args.out, args.mode)
        write(args.out / "flow.csv", [v for _, v in pairs.values()])
