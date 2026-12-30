"""Public research comparison of chronological exercise forecasts in one trial."""

import argparse
import csv
import io
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from .median import inference
from .reps import positive, valid_reps, verify, write

PIN = "d85c07ceee859fa4df8052b16fd13d1d0856e5bf0166874d44df710b1047b52d"
REGRESSIONS = {"trend", "loadOnly", "visitOnly"}
GROUPS = ("all", "same", "changed", "supported", "lp", "cp", "pd", "late", "stable")


def extract(records):
    sites, machines, conditions = {}, {}, defaultdict(set)
    days = defaultdict(lambda: defaultdict(list))
    flow = Counter()
    for r in records:
        flow["raw"] += 1
        p, site = r["participant_id"], r["site_id"]
        if p in ("", "NA") or site in ("", "NA"):
            flow["missing_id_or_site"] += 1
            continue
        if sites.setdefault(p, site) != site:
            raise ValueError("Participant in multiple sites")
        conditions[p].add(r["condition"])
        day = int(r["time"])
        if not 0 <= day <= 84:
            flow["outside"] += 1
            continue
        move, machine = r["exercise"], r["machine_type"]
        if machines.setdefault(move, machine) != machine or machine not in (
            "lp",
            "cp",
            "pd",
        ):
            raise ValueError("Review machine mapping")
        days[p, move][day].append(r)

    series, seen = [], {}
    for (p, move), cells in sorted(days.items()):
        visits = []
        last = None
        for day, entries in sorted(cells.items()):
            gap = None if last is None else day - last
            last = day
            if len(entries) != 1:
                flow["ambiguous_rows"] += len(entries)
                continue
            r = entries[0]
            load, reps = [
                float(r[k]) if r[k] != "NA" else None
                for k in ("weight_kg", "reps_recorded")
            ]
            if not positive(load) or not valid_reps(reps):
                flow["invalid"] += 1
                continue
            visits.append(
                {
                    "day": day,
                    "gap": gap,
                    "session": len(visits) + 1,
                    "load": load,
                    "y": int(reps),
                }
            )
        flow["initial"] += min(len(visits), 6)
        flow["forecasts"] += max(0, len(visits) - 6)
        if len(visits) >= 6:
            signature = tuple((v["day"], v["load"], v["y"]) for v in visits)
            if seen.setdefault(signature, p) != p:
                raise ValueError("Repeated participant history")
        if len(visits) > 6:
            series.append(
                {
                    "study": "multisite",
                    "person": p,
                    "machine": machines[move],
                    "stable": len(conditions[p]) == 1,
                    "visits": visits,
                }
            )
    if sum(flow.values()) != 2 * flow["raw"]:
        raise ValueError("Rows unaccounted for")
    flow["series_scored"] = len(series)
    flow["people_identified"] = len(sites)
    return series, sites, dict(flow)


def losses(rows, timing):
    """Store absolute errors. The rotation control is already an average loss."""
    people = defaultdict(lambda: defaultdict(list))
    for row in rows:
        gap = row["gap"]
        if timing and gap is None:
            continue
        errors = {k: abs(v - row["y"]) for k, v in row["models"].items()}
        if timing:
            errors.update(
                base=abs(gap["base"] - row["y"]),
                augmented=abs(gap["augmented"] - row["y"]),
                rotated=gap["rotatedMAE"],
            )
        for name, loss in errors.items():
            people[row["person"]][name].append(loss)
    return {p: {k: mean(v) for k, v in models.items()} for p, models in people.items()}


def contrasts(rows, sites, group, timing):
    people = losses(rows, timing)
    if not people:
        return
    names = list(rows[0]["models"])
    simple = [k for k in names if k not in REGRESSIONS]
    best = min(simple, key=lambda k: mean(x[k] for x in people.values()))
    if timing:
        pairs = [(ref, "augmented") for ref in ("base", "rotated", "v2", "full", best)]
    else:
        pairs = [("v2", k) for k in names if k != "v2"]
        pairs += [
            (best, "full"),
            (best, "trend"),
            ("loadOnly", "trend"),
            ("visitOnly", "trend"),
        ]
    n = sum(not timing or r["gap"] is not None for r in rows)
    for a, b in dict.fromkeys(pairs):
        if a == b:
            continue
        grouped = defaultdict(list)
        for p, x in people.items():
            grouped[sites[p]].append(x)
        levels = {"person": list(people.values())}
        if group == "all":
            levels["site"] = [
                {k: mean(x[k] for x in block) for k in (a, b)}
                for block in grouped.values()
            ]
        for unit, blocks in levels.items():
            result = inference([x[b] - x[a] for x in blocks])
            result["p"] = format(result["p"], ".10g")
            yield dict(
                group=group,
                unit=unit,
                n=n,
                units=result.pop("lifters"),
                best_simple=best,
                reference=a,
                challenger=b,
                ref_mae=mean(x[a] for x in blocks),
                mae=mean(x[b] for x in blocks),
                **result,
            )


def run(source, out):
    data = source.read_bytes()
    verify(data, PIN)
    series, sites, flow = extract(csv.DictReader(io.StringIO(data.decode())))
    rows = json.loads(
        subprocess.check_output(
            ["node", Path(__file__).with_suffix(".mjs")],
            input=json.dumps(series, allow_nan=False).encode(),
        )
    )
    if len(rows) != flow["forecasts"]:
        raise ValueError("Forecast count mismatch")
    out.mkdir(parents=True, exist_ok=True)
    write(out / "flow.csv", [flow])
    for timing, name in [(False, "comparisons"), (True, "timing")]:
        results = []
        for group in GROUPS:
            subset = [r for r in rows if group in r["groups"]]
            results.extend(contrasts(subset, sites, group, timing))
        write(out / (name + ".csv"), results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.source, args.out)
