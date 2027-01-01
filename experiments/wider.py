"""Download the wider sweep's open data and write local, git-ignored rows.

Plan: docs/wider/protocol.md. Never commit the output.
Usage: python -m experiments.wider FOLDER
"""

import sys
from pathlib import Path

from experiments.people import fetch, number, sheet, write


def squat(rows):
    """Three dated sessions. People get a number, never the file's codes."""
    visits = {}
    for name, sheet_rows in rows.items():
        head = [str(c).strip() for c in sheet_rows[0]]
        load = next(i for i, c in enumerate(head) if "(75%)" in c)
        first, who, day = head.index("REPS_1"), head.index("NAME"), head.index("DATE")
        for r in sheet_rows[1:]:
            if isinstance(r[first], number):
                visits.setdefault(str(r[who]).strip(), []).append(
                    (r[day], name, r[load], r[first : first + 3])
                )
    for person, mine in enumerate(visits.values(), 1):
        for session, (_, _, load, reps) in enumerate(
            sorted(mine, key=lambda v: v[0]), 1
        ):
            for k, y in enumerate(reps, 1):
                yield ["squat90", person, "squat", "lower", session, k, load, 90, y]


def calling(rows, exercise, region):
    """Sets to failure, and the raw miss when calling three and one reps left."""
    for r in rows:
        if isinstance(r[0], number) and all(isinstance(y, number) for y in r[1:4]):
            for k in range(3):
                yield (
                    ["calling", r[0], exercise, region, 1, k + 1, 1, 300, r[1 + k]],
                    [r[0], exercise, k + 1, r[10 + k], r[13 + k]],
                )


def velocity(rows):
    """Sets stopped at a speed loss. Load and rest are not in the file."""
    for r in rows[1:]:
        group, week, day, k, left, _, _, reps, exercise = r[:9]
        yield [
            r[14],
            r[12],
            group.split()[0].lower(),
            exercise.lower(),
            week,
            day.split(": ")[1][:4],
            k,
            left,
            reps,
        ]


def main(folder):
    raw = folder / "raw"
    fetch(raw, "docs/wider")
    both = [
        row
        for name, region in (("BENCH PRESS", "upper"), ("BACK SQUAT", "lower"))
        for row in calling(sheet(raw / "calling.xlsx", name), name.lower(), region)
    ]
    sessions = {
        n: sheet(raw / "squat.xlsx", n) for n in ("CONTROL", "LOW-LOAD", "HIGH-LOAD")
    }
    write(
        folder / "sets.csv",
        [
            "study",
            "person",
            "exercise",
            "region",
            "session",
            "set",
            "load",
            "rest",
            "reps",
        ],
        [*squat(sessions), *(a for a, _ in both)],
    )
    write(
        folder / "calls.csv",
        ["person", "exercise", "set", "three", "one"],
        [b for _, b in both],
    )
    write(
        folder / "early.csv",
        ["person", "female", "group", "exercise", "week", "day", "set", "left", "reps"],
        velocity(sheet(raw / "velocity.xlsx", "Sheet1")),
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
