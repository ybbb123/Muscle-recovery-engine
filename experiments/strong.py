"""Clocked Strong replication. Keep observations in memory and export aggregates."""

import argparse
import csv
import io
import json
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean

from .median import DOC, FORMATS, STRATA, extract
from .median_overlap import audit, keys
from .reps import verify, write

PLAN = DOC / "strong"


def parse(records):
    groups = defaultdict(list)
    clocks = set()
    for r in records:
        stamp = r["Day"] + " " + r["Hour"]
        time = datetime.strptime(stamp, FORMATS["strong"])
        title = r["Exercise_Name"].strip()
        clocks.add((time.replace(second=0), title.casefold()))
        groups[title].append(
            {**r, "Date": stamp, "Exercise Name": title, "Set Order": r["Set_Order"]}
        )
    series = []
    flow = Counter()
    for rows in groups.values():
        batch, counts = extract(rows, {"clock": "strong", "weight": "Weight"})
        flow.update(counts)
        # Index into all distinct exposure times, before validity filtering.
        efforts = defaultdict(list)
        for r in rows:
            stamp = datetime.strptime(r["Date"], FORMATS["strong"])
            efforts[stamp].append((int(r["Set Order"]), r["RPE"]))
        ordered = [min(efforts[d])[1] for d in sorted(efforts)]
        for visits in batch:
            for v in visits:
                raw = ordered[v["index"] - 1]
                if bool(raw) != v["rated"]:
                    raise ValueError("Effort mismatch")
                v["rpe"] = float(raw) if raw else None
            series.append(visits)
    return series, dict(flow), clocks


def check_history(folder, clocks):
    archive = audit(folder, folder.parent / "replication2", folder / "next")
    with (DOC / "effort/sources.csv").open() as f:
        (sm,) = csv.DictReader(f)
    archive["sm"] = keys(
        (folder / "sm.csv").read_bytes(), sm["sha256"], "start_time", FORMATS["strong"]
    )
    if len(archive) != 12 or any(clocks & old for old in archive.values()):
        raise ValueError("Review incomplete or overlapping comparator archive")


def summarize(rows):
    if not rows:
        return {"n": 0, "workouts": 0, "exercises": 0}
    by_time = defaultdict(list)
    for r in rows:
        b = r["bias"]
        by_time[r["order"]].append(abs(b["closest3"]) - abs(b["v2"]))
    result = {
        "n": len(rows),
        "exercises": len({r["exercise"] for r in rows}),
        "workouts": len(by_time),
        "different": sum(r["bias"]["closest3"] != r["bias"]["v2"] for r in rows),
    }
    for k in rows[0]["bias"]:
        values = [r["bias"][k] for r in rows]
        result[k] = mean(map(abs, values))
        result[k + "_bias"] = mean(values)
    if "rotatedMAE" in rows[0]:
        result["rotated"] = mean(r["rotatedMAE"] for r in rows)
    total = sum(sum(v) for v in by_time.values())
    result["delta"] = total / len(rows)
    if len(by_time) > 1:
        omitted = [(total - sum(v)) / (len(rows) - len(v)) for v in by_time.values()]
        result.update(omit_min=min(omitted), omit_max=max(omitted))
    return result


def tables(groups, samples):
    for sample in samples:
        cases = [{**r, "exercise": i} for i, g in enumerate(groups) for r in g[sample]]
        for scope in ["all", "supported"]:
            subset = [r for r in cases if scope == "all" or r["supported"]]
            for s in STRATA:
                rows = [
                    r
                    for r in subset
                    if s == "overall" or (not r["same"] if s == "changed" else r[s])
                ]
                yield {
                    "sample": sample,
                    "scope": scope,
                    "stratum": s,
                    **summarize(rows),
                }


def run(source, history, out):
    with (PLAN / "sources.csv").open() as f:
        (pin,) = csv.DictReader(f)
    data = source.read_bytes()
    verify(data, pin["sha256"])
    series, flow, clocks = parse(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    check_history(history, clocks)
    groups = json.loads(
        subprocess.check_output(
            ["node", Path(__file__).with_suffix(".mjs")],
            input=json.dumps(series, allow_nan=False).encode(),
        )
    )
    if sum(len(g["rated"]) for g in groups) != 62:
        raise ValueError("Rated forecast count changed")
    out.mkdir(parents=True, exist_ok=True)
    write(out / "flow.csv", [flow])
    write(out / "scores.csv", list(tables(groups, ["rated", "all", "matched"])))
    write(out / "timing.csv", list(tables(groups, ["timing"])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("history", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.source, args.history, args.out)
