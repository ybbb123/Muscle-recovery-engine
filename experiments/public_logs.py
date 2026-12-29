"""Read the two additional public logs, keeping row-level data in memory."""

import csv
import io
import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

from .reps import positive, valid_reps, verify

PINS = {
    "hevy": (
        "varlopecar.zip",
        "Hevy Workouts.csv",
        "dcc654a6fa29979a992900c94ed3d3a9342fea52aadb389ab788dbe18ea0d977",
    ),
    "strong": (
        "joep89.zip",
        "weightlifting_721_workouts.csv",
        "5e15983f545fe51c1b2342dd6a25c85c5d22b52474a7f5fecfe03867bb6c3b24",
    ),
}


def tokens(name):
    return tuple(sorted(re.findall("[a-z0-9]+", name.lower())))


def regions():
    lookup = defaultdict(set)
    area = {}
    file = Path(__file__).resolve().parents[1] / "prototype/static/catalogue.json"
    for m in json.loads(file.read_text()):
        if not m.get("primary"):
            continue
        area[m["id"]] = set(m["primary"] + m["secondary"])
        for label in [m["name"], *m["aliases"]]:
            lookup[tokens(label)].add(m["id"])
    return {
        t: area[next(iter(matches))]
        for t, matches in lookup.items()
        if len(matches) == 1
    }


def read_log(folder, key):
    mapped = regions()
    archive, name, pin = PINS[key]
    with ZipFile(folder / archive) as f:
        data = f.read(name)
    verify(data, pin)
    raw = defaultdict(list)
    flow = Counter()
    for r in csv.DictReader(io.StringIO(data.decode("utf-8-sig"))):
        flow["rows"] += 1
        if r.get("set_type") == "warmup":
            flow["warmups"] += 1
            continue
        if key == "hevy":
            if r["rpe"]:
                raise ValueError("Review unexpected effort")
            at = datetime.strptime(r["start_time"], "%d %b %Y, %H:%M")
            title, index, w, y = (
                r["exercise_title"],
                r["set_index"],
                r["weight_kg"],
                r["reps"],
            )
        else:
            at = datetime.strptime(r["Date"], "%Y-%m-%d %H:%M:%S")
            title, index, w, y = (
                r["Exercise Name"],
                r["Set Order"],
                r["Weight"],
                r["Reps"],
            )
        load, reps = float(w or 0), float(y or 0)
        raw[at, title.strip()].append(
            (
                int(index),
                {
                    "load": load if positive(load) else None,
                    "reps": int(reps) if valid_reps(reps) else None,
                    "rir": None,
                },
            )
        )
    origin = min(t for t, _ in raw)
    by_time = defaultdict(list)
    for (t, title), items in sorted(raw.items()):
        if len({i for i, _ in items}) != len(items):
            flow["ambiguous"] += 1
            continue
        sets = [s for _, s in sorted(items)]
        by_time[(t - origin).total_seconds() / 3600].append(
            (title, sets, mapped.get(tokens(title), set()))
        )
    series = defaultdict(list)
    previous = []
    flow["workouts"] = len(by_time)
    for clock, items in sorted(by_time.items()):
        for move, sets, areas in items:
            if not sets[0]["load"] or not sets[0]["reps"]:
                flow["missing_first"] += 1
                continue
            flow["eligible_first"] += 1
            flow["mapped"] += int(bool(areas))
            extra = [0.0, 0.0, 0.0, 0.0]
            for t, other, count, other_areas in reversed(previous):
                if clock - t > 72 * 40:
                    break
                if other == move:
                    continue
                for j, tau in enumerate([24, 72]):
                    v = count * math.exp(-(clock - t) / tau)
                    extra[j] += v
                    if areas & other_areas:
                        extra[j + 2] += v
            series[move].append({"hours": clock, "sets": sets, "extra": extra})
        # Same-session work must not enter the current forecast.
        previous.extend((clock, m, len(s), a) for m, s, a in items)
    flow["series"] = len(series)
    return [{"visits": v} for v in series.values()], dict(source=key, **flow)
