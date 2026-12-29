"""Descriptive timing stress tests only, without consistent effort measurements."""

import argparse
import csv
import io
import json
import subprocess
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

from .reps import LOCAL, compare, hit, positive, valid_reps, verify, write

SOURCES = {
    "shifted": (
        "jg7fujhfydhgc.zip",
        "kaggle_flattened_sets.csv",
        "cba318766330985384235d97fc9443e47d00f287527843bbe532a6a710597e9a",
        "workout_start_time",
        "%Y-%m-%d %H:%M:%S",
        "weight_kg",
    ),
    "weekly": (
        "tejaswinimukesh.zip",
        "Hevy_workouts_log_100_weeks.csv",
        "0967cf1dda8af202c1d1294160bbc0e2dd939e71dd3ab472c5db952f2325c312",
        "start_time",
        "%d %b %Y, %H:%M",
        "weight_lbs",
    ),
}


def read(source, folder):
    archive, file, pin, stamp, fmt, weight = SOURCES[source]
    with ZipFile(folder / archive) as z:
        raw = z.read(file)
    verify(raw, pin)
    groups = defaultdict(list)
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        if row["set_type"] == "warmup":
            continue
        key = (row["exercise_title"], datetime.strptime(row[stamp], fmt))
        groups[key].append(row)
    series = defaultdict(list)
    for (move, t), rows in sorted(groups.items()):
        if len({r.get("exercise_idx") for r in rows}) != 1 or len(
            {r["set_index"] for r in rows}
        ) != len(rows):
            continue
        sets = []
        for r in sorted(rows, key=lambda r: int(r["set_index"])):
            load = float(r[weight]) if r[weight] else None
            y = float(r["reps"]) if r["reps"] else None
            sets.append(
                {
                    "load": load if positive(load) else None,
                    "reps": int(y) if valid_reps(y) else None,
                    "rir": 10 - float(r["rpe"]) if r.get("rpe") else None,
                }
            )
        if sets[0]["load"] is not None and sets[0]["reps"] is not None:
            series[move].append((t, sets))
    return [
        {
            "clock": source,
            "target": -1,
            "visits": [
                {
                    "ordinal": i,
                    "hours": (t - events[0][0]).total_seconds() / 3600,
                    "sets": s,
                }
                for i, (t, s) in enumerate(events)
            ],
        }
        for events in series.values()
    ]


def evaluate(series):
    js = Path(__file__).with_name("reps.mjs")
    return json.loads(
        subprocess.run(
            ["node", str(js)],
            input=json.dumps(series),
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    )


def run(folder, out):
    out.mkdir(exist_ok=True, parents=True)
    records = []
    for source in SOURCES:
        data = read(source, folder)
        groups = evaluate(data)
        for name in ["all", "short", "short_same"]:
            sample = [
                {"subject": 0, "predictions": r["predictions"]["broad"], "y": r["y"]}
                for g in groups
                for r in g
                if name == "all" or (r["gap"] <= 72 and (name == "short" or r["same"]))
            ]
            if sample:
                for m in compare(sample):
                    records.append(dict(clock=source, group=name, **m))
    write(out / "auxiliary.csv", records)

    failure = evaluate(hit(folder / "aridoge13.zip")[0])
    checks = []
    for model in ["matched", "broad"]:
        series = [[r for r in group if model in r["predictions"]] for group in failure]
        series = [g for g in series if g]
        rows = [r for g in series for r in g]
        for ref in ["last", "nearest", "regular"]:
            differences = []
            for omit in range(len(series)):
                errors = []
                for j, g in enumerate(series):
                    if j == omit:
                        continue
                    for r in g:
                        p = r["predictions"][model]
                        errors.append(abs(p["dynamic"] - r["y"]) - abs(p[ref] - r["y"]))
                differences.append(sum(errors) / len(errors))
            checks.append(
                {
                    "model": model,
                    "baseline": ref,
                    "exercises": len(series),
                    "largest": max(map(len, series)),
                    "min_gap": min(r["gap"] for r in rows),
                    "min_delta": min(differences),
                    "max_delta": max(differences),
                }
            )
    write(out / "influence.csv", checks)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--source", type=Path, default=LOCAL)
    args = p.parse_args()
    run(args.source, args.out)
