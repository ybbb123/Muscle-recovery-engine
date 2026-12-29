"""Read six public logs as ordered workouts. Row-level data stays in memory."""

import csv
import io
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from zipfile import ZipFile

from .public_logs import regions, tokens
from .reps import positive, valid_reps

# id: archive, archive SHA-256, clock column, clock format, title, index, load
SOURCES = {
    "failure": (
        "aridoge13.zip",
        "eb261990e8acf146f5c3ce21f4e35964357cd0e0f846b7e2c08b2bccf0142efb",
        "start_time",
        "%b %d, %Y, %I:%M %p",
        "exercise_title",
        "set_index",
        "weight_kg",
    ),
    "shifted": (
        "jg7fujhfydhgc.zip",
        "ce4505aa81ad8e7941359c33d4afdea5ffd788977905b5f043106ec33b07cb4e",
        "workout_start_time",
        "%Y-%m-%d %H:%M:%S",
        "exercise_title",
        "set_index",
        "weight_kg",
    ),
    "weekly": (
        "tejaswinimukesh.zip",
        "456167e474968db311f2e8c53dd33af884881b2ff7978b332a0f83030d4a7441",
        "start_time",
        "%d %b %Y, %H:%M",
        "exercise_title",
        "set_index",
        "weight_lbs",
    ),
    "hevy": (
        "varlopecar.zip",
        "c8cfdb238c384dbc7dbb0ad593aa380c0aca232f2fe34034eec7a80a5210b36f",
        "start_time",
        "%d %b %Y, %H:%M",
        "exercise_title",
        "set_index",
        "weight_kg",
    ),
    "strong": (
        "joep89.zip",
        "0000938ea24d9aa40dbfb0e9963deff9a49445095503ae2c5ec54e871d2ec4cd",
        "Date",
        "%Y-%m-%d %H:%M:%S",
        "Exercise Name",
        "Set Order",
        "Weight",
    ),
    "jk": (
        "jollychappies.zip",
        "380a13bc6cb39e5426fd4a90ed676b186da055f088e227405d84a7779c8df11d",
        "Date",
        "%Y-%m-%d %H:%M:%S",
        "Exercise Name",
        "Set Order",
        "Weight",
    ),
}


def workouts(rows, spec):
    """Chronological workouts, each a list of (title, regions, sets) in file order.

    Exercise blocks with repeated set indices are dropped. Marked warm-ups are
    removed. A set without a usable load and reps stays as None, so that it still
    occupies its position and counts as work done.
    """
    _, _, clock, fmt, title, index, load = spec
    area = regions()
    flow = Counter()
    raw = defaultdict(lambda: defaultdict(list))
    for r in rows:
        flow["rows"] += 1
        raw[datetime.strptime(r[clock], fmt)][r[title].strip()].append(r)
    origin = min(raw)
    out = []
    for at in sorted(raw):
        blocks = []
        for name, items in raw[at].items():
            order = [int(r[index]) for r in items]
            if len(set(order)) != len(order):
                flow["ambiguous_blocks"] += 1
                continue
            sets = []
            for _, r in sorted(zip(order, items), key=lambda x: x[0]):
                if r.get("set_type") == "warmup":
                    flow["warmups"] += 1
                    continue
                w, y = float(r[load] or 0), float(r.get("reps", r.get("Reps")) or 0)
                ok = positive(w) and valid_reps(y) and y <= 50
                sets.append((w, int(y)) if ok else None)
            if sets:
                blocks.append((name, frozenset(area.get(tokens(name), ())), sets))
        out.append(((at - origin).total_seconds() / 3600, blocks))
    flow["workouts"] = len(out)
    return out, dict(flow)


def read(folder, key):
    spec = SOURCES[key]
    path = folder / spec[0]
    if sha256(path.read_bytes()).hexdigest() != spec[1]:
        raise ValueError(f"Unknown version of {spec[0]}")
    with ZipFile(path) as z:
        name = next(
            n for n in z.namelist() if "summary" not in n and "measurement" not in n
        )
        text = z.read(name).decode("utf-8-sig")
    return workouts(csv.DictReader(io.StringIO(text)), spec)
