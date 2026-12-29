"""A possible default RPE and a shuffled timing control. Only write aggregates."""

import argparse
import csv
import io
import json
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from itertools import groupby
from pathlib import Path

import numpy as np

from .median import DOC, summarize
from .median_overlap import audit, keys
from .reps import positive, valid_reps, verify, write

PLAN = DOC / "effort"
CLOCK = "%Y-%m-%d %H:%M:%S"
CUTOFF = datetime(2023, 3, 1)


def extract(rows):
    """Keep the first listed row, with no claim to identify working sets."""
    all_visits = defaultdict(list)
    seen = set()
    counts = Counter(invalid_first=0)
    for (title, when), block in groupby(
        rows, lambda row: (row["exercise_title"].strip(), row["start_time"])
    ):
        if not title or (title, when) in seen:
            raise ValueError("Missing title or non-contiguous block")
        seen.add((title, when))
        stamp = datetime.strptime(when, CLOCK)
        if stamp.second:
            raise ValueError("Expected minute resolution")
        period = "early" if stamp < CUTOFF else "later"
        first = None
        for row in block:
            if int(row[""]) != counts["rows"]:
                raise ValueError("Broken file order")
            if not 0 < float(row["rpe"]) <= 10:
                raise ValueError("Invalid effort")
            counts["rows"] += 1
            counts[period + "_rows"] += 1
            counts[period + "_8"] += float(row["rpe"]) == 8
            if first is None:
                first = row
        all_visits[title].append((stamp, first))
    archive, later = [], []
    for blocks in all_visits.values():
        visits, recent = [], []
        for index, (stamp, row) in enumerate(sorted(blocks), 1):
            load, y = float(row["weight_kg"] or 0), float(row["reps"] or 0)
            if not positive(load) or not valid_reps(y):
                counts["invalid_first"] += 1
                continue
            v = {
                "order": stamp.toordinal() * 1440 + stamp.hour * 60 + stamp.minute,
                "clock": True,
                "index": index,
                "load": load,
                "y": int(y),
                "rated": float(row["rpe"]) != 8,
            }
            visits.append(v)
            if stamp >= CUTOFF:
                recent.append(v)
        archive.append(visits)
        later.append(recent)
    counts["blocks"] = len(seen)
    counts["later_valid"] = sum(map(len, later))
    counts["later_non8"] = sum(v["rated"] for group in later for v in group)
    return {"archive": archive, "later": later}, dict(counts)


def adjustments(history, hours):
    """Return intercept-only, real-gap and shuffled-training-gap corrections."""
    x, residuals = np.array(history).T
    mean = residuals.mean()
    scale = np.std(x)
    if np.ptp(x) == 0:
        return mean, mean, np.full(200, mean)
    z = (x - x.mean()) / scale
    factor = (np.log2(hours) - x.mean()) / scale / (z @ z + 6)
    centered = residuals - mean
    shuffled = np.random.default_rng(7103).permuted(np.tile(z, (200, 1)), axis=1)
    return mean, mean + factor * (z @ centered), mean + factor * (shuffled @ centered)


def timing(group):
    history = []
    for e in group:
        bias, hours = e["bias"]["v2"], e["hours"]
        if len(history) >= 6 and e["supported"]:
            mean, gap, shuffled = adjustments(history, hours)
            yield {
                "v2": abs(bias),
                "closest3": abs(e["bias"]["closest3"]),
                "mean": abs(bias + mean),
                "gap": abs(bias + gap),
                "shuffled": np.abs(bias + shuffled).mean(),
            }
        history.append((np.log2(hours), -bias))


def run(folder, out):
    with (PLAN / "sources.csv").open() as f:
        (source,) = csv.DictReader(f)
    raw = (folder / "sm.csv").read_bytes()
    verify(raw, source["sha256"])
    current = keys(raw, source["sha256"], "start_time", CLOCK)
    previous = audit(folder, folder.parent / "replication2", folder / "next")
    if len(previous) != 11 or any(current & old for old in previous.values()):
        raise ValueError("Incomplete or overlapping comparator archive")
    data, flow = extract(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    result = json.loads(
        subprocess.check_output(
            ["node", Path(__file__).with_suffix(".mjs")],
            input=json.dumps(data).encode(),
        )
    )
    scores = []
    for sample, groups in result.items():
        for subset in ("all", "supported"):
            selected = [
                [e for e in g if subset == "all" or e["supported"]] for g in groups
            ]
            for row in summarize("sm", sample, selected):
                scores.append(dict(subset=subset, **row))
    # Post-hoc: changing history changes load eligibility. Re-pair before filtering.
    for name, other in (("exclude8", "restored"), ("restored", "exclude8")):
        common = []
        for a, b in zip(result[name], result[other], strict=True):
            kept = []
            for x, y in zip(a, b, strict=True):
                if x["target"] != y["target"]:
                    raise ValueError("Unpaired targets")
                if x["supported"] and y["supported"]:
                    kept.append(x)
            common.append(kept)
        overall = next(summarize("sm", name, common))
        scores.append({"subset": "common", **overall})
    losses = [list(timing(group)) for group in result["later"]]
    rows = [r for group in losses for r in group]
    gap = {"n": len(rows), "exercises": sum(bool(g) for g in losses)}
    if rows:
        gap.update({key: float(np.mean([r[key] for r in rows])) for key in rows[0]})
    out.mkdir(parents=True, exist_ok=True)
    write(out / "flow.csv", [flow])
    write(out / "scores.csv", scores)
    write(out / "timing.csv", [gap])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.folder, args.out)
