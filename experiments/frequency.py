"""Paired comparisons on new fixed-load and adjusted-load studies."""

import argparse
import json
import subprocess
from collections import defaultdict
from pathlib import Path
from statistics import mean

from .controlled import compare
from .frequency_data import LIFTS, read
from .median import inference
from .reps import write


def simple(rows):
    # Predictions remain causal. Only the descriptive ranking sees test outcomes.
    names = [k for k in rows[0]["models"] if k != "trend"]
    losses = defaultdict(list)
    for r in rows:
        for name in names:
            losses[r["person"], name].append(abs(r["models"][name] - r["y"]))
    people = {r["person"] for r in rows}
    return min(names, key=lambda name: mean(mean(losses[p, name]) for p in people))


def rotation(cases):
    paired = defaultdict(list)
    for r in cases:
        paired[r["person"]].append(
            (r["rotatedMAE"], abs(r["models"]["augmented"] - r["y"]))
        )
    a, b = [], []
    for pairs in paired.values():
        shuffled, observed = zip(*pairs, strict=True)
        a.append(mean(shuffled))
        b.append(mean(observed))
    return {
        "n": len(cases),
        "reference": "rotated",
        "challenger": "augmented",
        "ref_mae": mean(a),
        "mae": mean(b),
        **inference([y - x for x, y in zip(a, b, strict=True)]),
    }


def contrasts(rows):
    # One complete-history regression and one augmented fit per matched target.
    for feature in rows[0]["probes"]:
        cases = []
        for row in rows:
            values = row["probes"][feature]
            if values is None:
                continue
            cases.append(
                {
                    **row,
                    "models": {
                        **row["models"],
                        "base": values["base"],
                        "augmented": values["augmented"],
                    },
                    "rotatedMAE": values.get("rotatedMAE"),
                }
            )
        if not cases:
            continue
        eligible = [r for r in rows if r["probes"][feature] is not None]
        strongest = simple(eligible)
        meta = {
            "feature": feature,
            "best_simple": strongest,
            "unavailable": len(rows) - len(cases),
        }
        for ref in dict.fromkeys(["base", "v2", "full", strongest]):
            yield {**meta, **compare(cases, ref, "augmented")}
        if feature == "logGap":
            yield {**meta, **rotation(cases)}


def samples(series):
    yield "fixed", [s for s in series if s["study"] == "ac37g"]
    trad = [s for s in series if s["study"] == "3c7bz"]
    yield "trad", trad
    for name in ("no_outlier", "zero_rir"):
        yield (
            name,
            [
                {
                    **s,
                    "visits": [
                        v
                        for v in s["visits"]
                        if v["rir"] is not None
                        and (name == "no_outlier" or v["rir"] == 0)
                    ],
                }
                for s in trad
            ],
        )


def run(folder, out):
    flow, comparisons, probes, ablations = [], [], [], []
    for name, series in samples(read(folder)):
        rows = json.loads(
            subprocess.check_output(
                ["node", Path(__file__).with_suffix(".mjs")],
                input=json.dumps(series, allow_nan=False).encode(),
            )
        )
        usable = sum(len(s["visits"]) for s in series)
        initial = sum(min(6, len(s["visits"])) for s in series)
        if len(rows) != usable - initial:
            raise ValueError("Wrong forecast count")
        flow.append(
            {
                "sample": name,
                "people": len({s["person"] for s in series}),
                "series": len(series),
                "usable": usable,
                "initial": initial,
                "forecasts": len(rows),
                "scored_people": len({r["person"] for r in rows}),
            }
        )
        groups = ["all", "supported", "same", "changed", "lastFive"]
        groups += (
            ["3D", "6D", "oneDay", *LIFTS] if name == "fixed" else ["Curl", "Pulldown"]
        )
        for group in groups:
            part = [r for r in rows if group in r["groups"]]
            meta = {"sample": name, "group": group}
            if not part:
                comparisons.append({**meta, **compare([], "v2", "full")})
                continue
            strongest = simple(part)
            pairs = [("v2", model) for model in part[0]["models"] if model != "v2"]
            for model in ("trend", "full"):
                if strongest not in ("v2", model):
                    pairs.append((strongest, model))
            for ref, model in pairs:
                comparisons.append(
                    {**meta, "best_simple": strongest, **compare(part, ref, model)}
                )
            if name in ("fixed", "trad") and group in ("all", "supported"):
                expanded = [
                    {**r, "models": {**r["models"], **r["exploratory"]}} for r in part
                ]
                for base in ("loadOnly", "sessionOnly"):
                    ablations.append({**meta, **compare(expanded, base, "trend")})
            if name in ("fixed", "trad") and group in ("all", "3D", "6D"):
                probes.extend({**meta, **result} for result in contrasts(part))
    out.mkdir(exist_ok=True, parents=True)
    for file, data in [
        ("flow", flow),
        ("comparisons", comparisons),
        ("probes", probes),
        ("exploratory", ablations),
    ]:
        write(out / (file + ".csv"), data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.folder, args.out)
