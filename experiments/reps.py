"""Public, independent first-set stress tests. Never export individual scores."""

import argparse
import csv
import io
import json
import subprocess
import zipfile
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from math import isfinite
from pathlib import Path

import numpy as np
from openpyxl import load_workbook

LOCAL = Path(__file__).resolve().parents[1] / "artifacts/local/replication2"
HIT = "c5919d4d50506d5b9f2d2b5d81092b9c8e1bc9709400e9e1734bce37cb90a1ae"
LEG = "338efed4795e9e8bdaca111b93e4adeef3517ea691b2916beb62974499a6c6ae"


def verify(data, pin):
    if sha256(data).hexdigest() != pin:
        raise ValueError("Unknown source version")


def positive(x):
    return isinstance(x, (int, float)) and isfinite(x) and x > 0


def valid_reps(x):
    return positive(x) and float(x).is_integer()


def hit(source):
    with zipfile.ZipFile(source) as z:
        data = z.read("cleaned_workouts.csv")
    verify(data, HIT)
    groups = defaultdict(list)
    flow = Counter()
    seen = set()
    for r in csv.DictReader(io.StringIO(data.decode())):
        flow["raw"] += 1
        if r["set_index"] != "0":
            raise ValueError("Unexpected additional set")
        day = datetime.strptime(r["start_time"], "%b %d, %Y, %I:%M %p")
        move = r["exercise_title"]
        if (day, move) in seen:
            raise ValueError("Ambiguous first set")
        seen.add((day, move))
        load = float(r["weight_kg"] or 0)
        reps = float(r["reps"] or 0)
        if not (positive(load) and valid_reps(reps)):
            flow["invalid_first"] += 1
            continue
        rpe = float(r["rpe"]) if r["rpe"] else None
        if rpe is not None and not 0 <= rpe <= 10:
            raise ValueError("Unexpected RPE")
        flow["retained"] += 1
        flow["rated"] += int(rpe is not None)
        groups[move].append(
            (
                day,
                [
                    {
                        "load": load,
                        "reps": int(reps),
                        "rir": None if rpe is None else 10 - rpe,
                    }
                ],
            )
        )
    result = []
    for sessions in groups.values():
        start = min(t for t, _ in sessions)
        visits = [
            {"hours": (t - start).total_seconds() / 3600, "ordinal": i, "sets": sets}
            for i, (t, sets) in enumerate(sorted(sessions))
        ]
        result.append(
            {
                "subject": 0,
                "target": 0,
                "clock": "recorded",
                "volume": "all",
                "visits": visits,
            }
        )
    return result, flow


def leg(source):
    blob = source.read_bytes()
    verify(blob, LEG)
    b = load_workbook(io.BytesIO(blob), read_only=True, data_only=True)
    sheet = b["Training Descriptives"]
    rows = sheet.values
    header = next(rows)
    if header[15:18] != ("set", "load", "reps") or header[22] != "subjective.rir":
        raise ValueError("Unexpected worksheet columns")
    flow = Counter()
    groups = defaultdict(dict)
    for r in rows:
        flow["raw"] += 1
        if r[10] < 5:
            flow["intro"] += 1
            continue
        key = (r[0], r[3], r[8], r[6], r[10])
        if r[15] in groups[key]:
            raise ValueError("Duplicate set")
        groups[key][r[15]] = r[16], r[17], r[22]
    b.close()
    series = defaultdict(list)
    for (subject, side, phase, volume, session), logged in sorted(groups.items()):
        flow["slots"] += 1
        load, reps, _ = logged[1]
        if not positive(load) or not valid_reps(reps):
            flow["invalid_first"] += 1
            continue
        sets = []
        for _, (kg, y, rir) in sorted(logged.items()):
            if kg is None and y is None and rir is None:
                continue
            sets.append(
                {
                    "load": kg if positive(kg) else None,
                    "reps": int(y) if valid_reps(y) else None,
                    "rir": rir if rir is not None and 0 <= rir <= 10 else None,
                }
            )
        flow["retained"] += 1
        flow["rated"] += int(sets[0]["rir"] is not None)
        series[(subject, side, phase, volume)].append((session - 5, sets))
    result = []
    for (subject, _, _, volume), sessions in series.items():
        for label, first in [("schedule_72", 72), ("schedule_96", 96)]:
            visits = [
                {"hours": (n // 2) * 168 + (n % 2) * first, "ordinal": n, "sets": sets}
                for n, sets in sessions
            ]
            result.append(
                {
                    "subject": subject,
                    "target": 2,
                    "volume": volume,
                    "clock": label,
                    "visits": visits,
                }
            )
    return result, flow


def compare(rows):
    all_names = list(rows[0]["predictions"])
    if all_names[-1] != "dynamic":
        raise ValueError("Missing challenger")
    ids = np.unique([r["subject"] for r in rows], return_inverse=True)[1]
    signed = np.array([[r["predictions"][k] - r["y"] for k in all_names] for r in rows])
    error = np.abs(signed)
    diff = error[:, [-1]] - error[:, :-1]
    totals = np.stack([np.bincount(ids, weights=d) for d in diff.T], axis=1)
    counts = np.bincount(ids)
    delta = diff.mean(axis=0)
    by_person = totals / counts[:, None]
    bands = None
    if len(counts) > 1:
        rng = np.random.default_rng(8321)
        pick = rng.integers(0, len(counts), size=(10000, len(counts)))
        draws = totals[pick].sum(axis=1) / counts[pick].sum(axis=1)[:, None]
        sd = draws.std(axis=0, ddof=1)
        q = np.quantile(
            np.max(np.abs(draws - delta) / np.maximum(sd, 1e-12), axis=1), 0.95
        )
        bands = (delta - q * sd, delta + q * sd)
    for i, name in enumerate(all_names[:-1]):
        yield {
            "n": len(rows),
            "people": len(counts),
            "baseline": name,
            "base_mae": error[:, i].mean(),
            "mae": error[:, -1].mean(),
            "bias": signed[:, -1].mean(),
            "delta": delta[i],
            "sim_low": bands[0][i] if bands else None,
            "sim_high": bands[1][i] if bands else None,
            "balanced": by_person[:, i].mean(),
            "better": int(sum(by_person[:, i] < 0)),
        }


def write(dest, records):
    keys = list(dict.fromkeys(k for r in records for k in r))
    with dest.open("w", newline="") as f:
        writer = csv.DictWriter(f, keys, lineterminator="\n")
        writer.writeheader()
        for row in records:
            writer.writerow(
                {k: f"{v:.6f}" if isinstance(v, float) else v for k, v in row.items()}
            )


def score(series):
    inputs = [
        {k: v for k, v in d.items() if k in ("visits", "clock", "target")}
        for d in series
    ]
    p = subprocess.run(
        ["node", str(Path(__file__).with_suffix(".mjs"))],
        input=json.dumps(inputs),
        text=True,
        capture_output=True,
        check=False,
    )
    if p.returncode:
        raise RuntimeError(p.stderr[:800])
    scores = defaultdict(list)
    flow = []
    for d, results in zip(series, json.loads(p.stdout), strict=True):
        for r in results:
            for analysis, values in r["predictions"].items():
                scores[d["clock"], analysis].append(
                    {
                        "subject": d["subject"],
                        "predictions": values,
                        "volume": d["volume"],
                        "y": r["y"],
                        "same": r["same"],
                        "short": r["gap"] <= 72,
                    }
                )
    records = []
    for clock in sorted({d["clock"] for d in series}):
        for analysis in ("broad", "matched"):
            rows = scores[clock, analysis]
            flow.append(
                {
                    "clock": clock,
                    "model": analysis,
                    "forecasts": len(rows),
                    "people": len({r["subject"] for r in rows}),
                }
            )
            strata = ["all", "same", "change"] + (
                ["short", "long"] if clock == "recorded" else ["HV", "LV"]
            )
            for group in strata:
                subset = [
                    r
                    for r in rows
                    if group == "all"
                    or group == r["volume"]
                    or group == ("same" if r["same"] else "change")
                    or group == ("short" if r["short"] else "long")
                ]
                if subset:
                    for metrics in compare(subset):
                        records.append(
                            dict(clock=clock, model=analysis, group=group, **metrics)
                        )
    return records, flow


def run(folder, out):
    hit_series, hit_audit = hit(folder / "aridoge13.zip")
    leg_series, leg_audit = leg(folder / "dose.xlsx")
    results, flow = score(hit_series + leg_series)
    out.mkdir(parents=True, exist_ok=True)
    write(
        out / "eligibility.csv",
        [dict(source="hit", **hit_audit), dict(source="leg", **leg_audit)],
    )
    write(out / "coverage.csv", flow)
    write(out / "scores.csv", results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--source", type=Path, default=LOCAL)
    args = parser.parse_args()
    run(args.source, args.out)
