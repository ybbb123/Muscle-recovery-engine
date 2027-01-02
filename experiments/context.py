"""Exploratory future-session curl replay. Inputs and results stay separate."""
import csv
import io
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook

from .controlled import curls
from .reps import positive, valid_reps, verify


def series(path):
    with Path("docs/median/controlled/sources.csv").open() as source:
        pin = next(r["sha256"] for r in csv.DictReader(source) if r["id"] == "autoreg")
    data = path.read_bytes()
    verify(data, pin)
    book = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    rows = book["session data"].values
    columns = next(rows)
    reports = {(r[0], r[2], r[1]): dict(zip(columns, r)) for r in rows}
    people, limbs = {}, defaultdict(list)
    # Reuse the original header, limb, condition and set pairing checks.
    for person, side, _, visit in curls(book):
        previous = reports.get((person, side, visit["session"] - 1), {})
        visit["prior"] = {
            key: previous.get(key)
            for key in ("sets.performed", "stress", "sleep.quality", "sleep.quantity", "nutrition")
        }
        if positive(visit["load"]) and valid_reps(visit["y"]):
            limbs[people.setdefault(person, len(people)), side].append(visit)
    book.close()
    return [
        dict(person=p, visits=sorted(rows, key=lambda v: v["session"]))
        for (p, _), rows in limbs.items()
    ]


if __name__ == "__main__":
    subprocess.run(
        ["node", "experiments/context.mjs", sys.argv[2]],
        input=json.dumps(series(Path(sys.argv[1]))), text=True, check=True,
    )
