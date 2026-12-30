"""Read pinned study files locally. Expose only first-set histories to the replay."""

import csv
import io
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook

from .controlled import extract, rating, table
from .median import DOC
from .reps import positive, valid_reps, verify

PLAN = DOC / "frequency"
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat")
LIFTS = ("LP45", "SMBP", "ROW")


def calendar(arm, week, session, day):
    if arm not in ("3D", "6D") or week not in range(1, 9):
        raise ValueError("Unknown schedule")
    days = DAYS if arm == "6D" else DAYS[::2]
    if day not in days or session != (week - 1) * len(days) + days.index(day) + 1:
        raise ValueError("Inconsistent calendar")
    return (week - 1) * 7 + DAYS.index(day)


def schedule(book):
    prs = {}
    for row in book["S10 PRS"].iter_rows(min_row=6, values_only=True):
        if not isinstance(row[1], int):
            continue
        for day, value in zip(DAYS, row[2:8], strict=True):
            if not isinstance(value, (float, int)):
                continue
            key = (row[0], row[1], day)
            if key in prs:
                raise ValueError("Duplicate recovery assessment")
            prs[key] = rating(value, 10)
    sessions = {}
    for row in book["S15 Session RPE"].iter_rows(min_row=5, values_only=True):
        if row[1] is None:
            continue
        person, arm, week, session, day, status, effort = row[:7]
        calendar(arm, week, session, day)
        key = (person, session)
        if key in sessions:
            raise ValueError("Repeated session")
        sessions[key] = (tuple(row[:6]), rating(effort, 10), row[9])
    blocks = defaultdict(dict)
    for row in book["S5 Training log"].iter_rows(min_row=5, values_only=True):
        person, arm, week, session, day, status, lift, k, load, y = row[:10]
        key = person, session
        if key not in sessions or tuple(row[:6]) != sessions[key][0]:
            raise ValueError("Inconsistent attendance")
        if lift not in LIFTS or (lift, k) in blocks[key]:
            raise ValueError("Unknown or duplicate set")
        if status == "Present":
            if not (positive(load) and valid_reps(y)):
                raise ValueError("Unexpected missing attended set")
        elif load is not None or y is not None:
            raise ValueError("Unexpected outcome during absence")
        blocks[key][lift, k] = (load, y)
    previous = {}
    loads = {}
    for key in sorted(sessions):
        (person, arm, week, session, day, status), effort, total = sessions[key]
        sets = blocks[key]
        n = 3 if arm == "6D" else 6
        if set(sets) != {(l, i) for l in LIFTS for i in range(1, n + 1)}:
            raise ValueError("Missing set slots")
        if status != "Present":
            if effort is not None or total is not None:
                raise ValueError("Unmatched absent session rating or count")
            continue
        if sum(y for _, y in sets.values()) != total:
            raise ValueError("Repetition totals disagree")
        today = calendar(arm, week, session, day)
        before, prior_effort = previous.get(person, (None, None))
        previous[person] = (today, effort)
        recovery = prs.pop((person, week, day))
        for lift in LIFTS:
            load, y = sets[lift, 1]
            if any(
                sets[lift, k][0] != loads.setdefault((person, lift), load)
                for k in range(1, n + 1)
            ):
                raise ValueError("Expected fixed load")
            yield (
                person,
                arm,
                lift,
                {
                    "session": session,
                    "load": load,
                    "y": y,
                    "gap": today - before if before is not None else None,
                    "prs": recovery,
                    "previousRPE": prior_effort,
                },
            )
    if prs or len(sessions) != 1320 or len(previous) != 36:
        raise ValueError("Unexpected attendance or recovery coverage")


def traditional(book):
    columns = [
        "id",
        "arm",
        "condition",
        "exercise",
        "session",
        "set",
        "load",
        "reps",
        "rir",
    ]
    seen = set()
    arms = {}
    for person, arm, condition, lift, session, k, load, y, rir in table(
        book, "Training Descriptives", columns
    ):
        if condition == "DROP" or k != 1:
            continue
        key = (person, lift, session)
        if (
            condition != "TRAD"
            or lift not in ("Curl", "Pulldown")
            or session not in range(1, 26)
            or key in seen
            or arms.setdefault(person, arm) != arm
        ):
            raise ValueError("Ambiguous traditional first set")
        seen.add(key)
        if positive(load) and valid_reps(y) and rir is not None:
            yield (
                person,
                condition,
                lift,
                {
                    "session": session,
                    "load": load,
                    "y": y,
                    "rir": None if rir == 70 else rating(rir, 10),
                },
            )
    if len(seen) != 1450 or len(arms) != 29:
        raise ValueError("Unexpected TRAD study shape")


def check_overlap(series):
    seen = {}
    for item in series:
        history = tuple((v["session"], v["load"], v["y"]) for v in item["visits"])
        owner = (item["study"], item["person"])
        if len(history) >= 6 and seen.setdefault(history, owner) != owner:
            raise ValueError("Review possible repeated participant")


def read(folder: Path):
    old = []
    with (DOC / "controlled/sources.csv").open() as f:
        for src in csv.DictReader(f):
            old.extend(extract(folder, src)[0])
    series = []
    with (PLAN / "sources.csv").open() as f:
        for source in csv.DictReader(f):
            study = source["id"]
            raw = (folder / (study + ".xlsx")).read_bytes()
            verify(raw, source["sha256"])
            book = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
            reader = {"ac37g": schedule, "3c7bz": traditional}[study]
            people = {}
            grouped = defaultdict(list)
            try:
                for person, arm, lift, v in reader(book):
                    grouped[people.setdefault(person, len(people)), arm, lift].append(v)
            finally:
                book.close()
            for (pid, arm, lift), visits in grouped.items():
                series.append(
                    {
                        "study": study,
                        "person": pid,
                        "condition": arm,
                        "lift": lift,
                        "visits": sorted(visits, key=lambda v: v["session"]),
                    }
                )
    check_overlap(old + series)
    return series
