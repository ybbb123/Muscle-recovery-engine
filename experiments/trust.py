"""How much should a logged RPE count? Plan: docs/effort/protocol.md."""

import argparse
import csv
import io
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

from .reps import verify, write

PINS = {
    "rir.xlsx": "ad993aba885b86aea671746b748a43d0e4586de8f03c53d3494b6e39868391d9",
    "sm.csv": "5c3480b8578cc56429ece8c0c4650354fc80036f80907dd95fe2ca798d4be1d8",
    "kk.csv": "01c3fc8ce3e8d2aaca4d3ce60582d3a365aa6e54f1cad49ca418c20265cfadc5",
}
TRUSTS = (0, 0.25, 0.5, 0.75, 1)
LIMIT = 2  # reps


def worth(rows):
    """Rows are (person, session, exercise, set, kg, at four, at two, failure)."""
    sets = {tuple(r) for r in rows if None not in r}
    out = []
    for lift in sorted({r[2] for r in sets}):
        people = defaultdict(list)
        for who, _, move, _, _, four, two, end in sets:
            if move == lift:
                people[who].append(
                    ((two - four) / 2, abs(end - four - 4), abs(end - two - 2))
                )
        each = np.array([np.mean(v, 0) for v in people.values()])
        out.append(
            dict(
                zip(
                    ("exercise", "people", "sets", "worth", "miss_four", "miss_two"),
                    (lift, len(each), sum(map(len, people.values())), *each.mean(0)),
                    strict=True,
                )
            )
        )
    return out


def left(rpe):
    return 10 - rpe if rpe is not None and 6 <= rpe <= 10 else None


def moved(reps, then, planned, trust):
    if then is None or planned is None:
        return reps
    return reps + max(-LIMIT, min(LIMIT, trust * (then - planned)))


def predict(past, load):
    """prototype/static/personal.js."""
    if abs(past[-1][0] - load) < 1e-7:
        return past[-1][1]
    near = sorted(reversed(past[-6:]), key=lambda s: abs(s[0] - load))[:3]
    return float(np.median([y for _, y in near]))


def read(text, key):
    """Exercise to visits in order, each a list of (load, reps, reps left)."""
    groups = defaultdict(list)
    for i, r in enumerate(csv.DictReader(io.StringIO(text))):
        if key == "KK":
            at = datetime.strptime(r["Day"] + r["Hour"], "%Y-%m-%d%H:%M:%S")
            name, order = r["Exercise_Name"], float(r["Set_Order"])
            load, reps, rpe = r["Weight"], r["Reps"], r["RPE"]
        else:
            at = datetime.fromisoformat(r["start_time"])
            if at < datetime(2023, 3, 1):
                continue
            name, order = r["exercise_title"], i
            load, reps, rpe = r["weight_kg"], r["reps"], r["rpe"]
        load, reps = float(load or 0), float(reps or 0)
        ok = load > 0 and 0 < reps <= 100 and reps == int(reps)
        groups[name.strip(), at].append(
            (order, (load, int(reps), left(float(rpe) if rpe else None)) if ok else None)
        )
    out = defaultdict(list)
    for (name, _), rows in sorted(groups.items(), key=lambda x: x[0][1]):
        order = [o for o, _ in rows]
        if len(set(order)) == len(order):
            out[name].append([s for _, s in sorted(rows, key=lambda x: x[0])])
    return out


def first_sets(series, trust, pick=None):
    """Absolute errors. pick optionally reorders the earlier ratings."""
    errors = []
    for visits in series.values():
        past = []
        for v in visits:
            if not v[0]:
                continue
            load, reps, planned = v[0]
            if len(past) >= 6 and planned is not None:
                then = [s[2] for s in past]
                if pick is not None:
                    then = [then[i] for i in pick.permutation(len(then))]
                history = [
                    (w, moved(y, t, planned, trust))
                    for (w, y, _), t in zip(past, then, strict=True)
                ]
                errors.append(abs(predict(history, load) - reps))
            past.append(v[0])
    return errors


def next_sets(series, trust):
    errors = []
    for visits in series.values():
        for v in visits:
            for a, b in zip(v, v[1:], strict=False):
                if a and b and a[0] == b[0] and None not in (a[2], b[2]):
                    errors.append(abs(moved(a[1], a[2], b[2], trust) - b[1]))
    return errors


STOPS = {4: 5, 2: 6, 0: 7}  # reps left: column
PLANNED = (0, 0.5, 0.75, 1, 1.25)


def plans(rows):
    """Errors by trust for each (exercise, person), averaged over directions."""
    first = {}
    for r in rows:
        if r[3] == 1 and None not in r:
            first[r[2], r[0], r[1]] = r
    people = defaultdict(list)
    for (lift, who, session), today in sorted(first.items()):
        last = first.get((lift, who, session - 1))
        if not last:
            continue
        for then, a in STOPS.items():
            for planned, b in STOPS.items():
                if then == planned:
                    continue
                errors = []
                for trust in PLANNED:
                    # Same order as the app: capacity at the old load, then the new.
                    reps = max(0, last[a] + trust * (then - planned))
                    guess = max(0, 30 * (last[4] * (1 + reps / 30) / today[4] - 1))
                    errors.append(abs(guess - today[b]))
                people[lift, who].append(errors)
    return {k: np.mean(v, 0) for k, v in people.items()}


def planned(rows):
    each, rng, out = plans(rows), np.random.default_rng(20270101), []
    for lift in sorted({k[0] for k in each}):
        errors = np.array([v for k, v in each.items() if k[0] == lift])
        draws = rng.integers(0, len(errors), (10000, len(errors)))
        for i, trust in enumerate(PLANNED):
            gain = errors[:, i] - errors[:, 0]
            low, high = np.quantile(gain[draws].mean(1), (0.025, 0.975))
            out.append(
                {
                    "exercise": lift,
                    "people": len(errors),
                    "trust": trust,
                    "error": errors[:, i].mean(),
                    "against_zero": gain.mean(),
                    "low": low,
                    "high": high,
                    "helped": int((gain < 0).sum()),
                }
            )
    return out


def main(folder, out):
    import openpyxl

    path = folder / "rir.xlsx"
    verify(path.read_bytes(), PINS["rir.xlsx"])
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = [r[:8] for r in book["RIR_data"].iter_rows(min_row=2, values_only=True)]
    write(out / "worth.csv", worth(rows))
    write(out / "planned.csv", planned(rows))
    scores = []
    for key, name in (("KK", "kk.csv"), ("SM", "sm.csv")):
        data = (folder / name).read_bytes()
        verify(data, PINS[name])
        series = read(data.decode("utf-8-sig"), key)
        rng = np.random.default_rng(20270101)
        for trust in TRUSTS:
            errors = first_sets(series, trust)
            later = next_sets(series, trust)
            scores.append(
                {
                    "log": key,
                    "trust": trust,
                    "first_sets": len(errors),
                    "error": np.mean(errors),
                    "shuffled": np.mean(
                        [np.mean(first_sets(series, trust, rng)) for _ in range(200)]
                    ),
                    "next_sets": len(later),
                    "next_error": np.mean(later),
                }
            )
    write(out / "logs.csv", scores)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    main(args.folder, args.out)
