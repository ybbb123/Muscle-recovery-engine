"""Download pinned open study files and write local, git-ignored rows per person.

Plan and sources: docs/pooled/protocol.md. Never commit the output.
Usage: python -m experiments.people FOLDER
"""

import csv
import importlib.util
import sys
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen

import openpyxl

ROOT = Path(__file__).parents[1]
number = (int, float)


def fetch(folder, docs="docs/pooled"):
    folder.mkdir(parents=True, exist_ok=True)
    with (ROOT / docs / "files.tsv").open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            path = folder / row["file"]
            if not path.exists():
                ask = Request(row["url"], headers={"User-Agent": "research-client"})
                with urlopen(ask, timeout=60) as response:
                    path.write_bytes(response.read(5_000_000))
            if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError(f"source changed: {path.name}")


def sheet(path, name):
    book = openpyxl.load_workbook(path, data_only=True)
    rows = [list(r) for r in book[name].iter_rows(values_only=True)]
    book.close()
    return rows


def distinct(rows):
    """Drop rows that exactly repeat another person's results."""
    return list(dict.fromkeys(tuple(r) for r in rows))


def sets(folder):
    """study, person, exercise, region, session, set, load, rest, reps"""
    out = []

    def add(study, person, exercise, region, session, loads, rest, reps):
        for k, (load, y) in enumerate(zip(loads, reps, strict=True)):
            out.append([study, person, exercise, region, session, k + 1, load, rest, y])

    rows = sheet(folder / "nitrate.xlsx", "All data")
    head = rows[0]
    for r in rows[1:]:
        if not r[0]:
            continue
        session = int(r[head.index("ConditionFS1S2S3")][1:])
        for tag, load, exercise, region in [
            ("B", "@801RMkg.B", "bench press", "upper"),
            ("L", "@801RMkg.L", "leg press", "lower"),
        ]:
            reps = [r[head.index(f"Totalreps.perset.{k}.{tag}")] for k in range(1, 7)]
            if all(isinstance(y, number) for y in reps) and reps[0] > 0:
                add(
                    "nitrate",
                    r[0],
                    exercise,
                    region,
                    session,
                    [r[head.index(load)]] * 6,
                    60,
                    reps,
                )

    rows = sheet(folder / "ischemia.xlsx", "Repetitions")
    people = [r[1:11] for r in rows if isinstance(r[1], number)]
    for i, r in enumerate(distinct(people), 1):
        add("ischemia", i, "bench press", "upper", 1, [1] * 5, 300, r[:5])

    rows = sheet(folder / "cuffs.xlsx", "Wyniki")
    people = [r[1:10] for r in rows[3:15]]
    for i, r in enumerate(distinct(people), 1):
        add("cuffs", i, "bench press", "upper", 1, [1] * 3, 300, r[:3])

    visits = {}
    for r in sheet(folder / "reserve.xlsx", "RIR_data")[1:]:
        if isinstance(r[7], number) and isinstance(r[4], number):
            visits.setdefault((r[0], r[2], r[1]), {})[r[3]] = (r[4], r[7])
    for (person, exercise, session), v in sorted(visits.items()):
        if set(v) == {1, 2, 3}:
            add(
                "reserve",
                person,
                exercise,
                "upper" if exercise == "bench press" else "lower",
                session,
                [v[k][0] for k in (1, 2, 3)],
                300,
                [v[k][1] for k in (1, 2, 3)],
            )

    head, *rows = sheet(folder / "retest.xlsx", "Tabelle1")
    at = {k: head.index(k) for k in head if k}
    for r in rows:
        for percent in (90, 80, 70):
            for session, t in ((1, "t2"), (2, "t4")):
                load, y = r[at[f"{t}_load_{percent}"]], r[at[f"{t}_reps_{percent}"]]
                if isinstance(load, number) and isinstance(y, number):
                    add(
                        "retest",
                        r[0],
                        f"bench {percent}",
                        "upper",
                        session,
                        [load],
                        0,
                        [y],
                    )
    return out


def days(folder, earlier):
    """study, kind, person, condition, then before, after, 24, 48, 72 and 168 h"""
    out = []
    for r in sheet(folder / "sexes.xlsx", "Primary")[2:]:
        if isinstance(r[0], number):
            out.append(["sexes", "usual", r[0], "bench", *r[54:59]])
    for r in sheet(folder / "power.xlsx", "Sheet1")[2:34]:
        for name, c in (("bench", 32), ("squat", 103)):
            out.append(
                [
                    "power",
                    "usual",
                    r[0],
                    f"{name} {r[1]}",
                    r[c],
                    None,
                    r[c + 1],
                    r[c + 2],
                    None,
                ]
            )
    for r in sheet(folder / "loss.xlsx", "Leg press")[2:]:
        if r[1]:
            out.append(
                [
                    "loss",
                    "usual",
                    r[1][:1] + str(len(out)),
                    "untrained",
                    *r[3:6],
                    None,
                    None,
                ]
            )
            out.append(["loss", "usual", out[-1][2], "trained", *r[6:9], None, None])
    for i, r in enumerate(sheet(folder / "roller.xlsx", "Raw_data")):
        if r[0] in ("SHAM", "CONTROL"):
            out.append(["roller", "damaging", i, r[0], *r[1:6]])
    rows = sheet(folder / "cold.xlsx", "MVC Ext")
    start = next(i for i, r in enumerate(rows) if r[0] == "Peak MVC") + 2
    for r in rows[start:]:
        if isinstance(r[7], number):
            out.append(["cold", "damaging", r[7], "air", *r[8:13]])
        else:
            break
    for study, (hours, y, _) in earlier.items():
        if study == "control":
            continue
        for i, r in enumerate(y):
            at = dict(zip(hours, r[1:], strict=True))
            name = {"H": "hight", "M": "macgregor", "W": "wellauer"}[study[0]]
            out.append(
                [
                    name,
                    "damaging",
                    i,
                    study,
                    r[0],
                    *(at.get(h) for h in (0, 24, 48, 72, 168)),
                ]
            )
    return out


def write(path, head, rows):
    with path.open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(
            [
                head,
                *(
                    ["" if not isinstance(v, (str, *number)) else v for v in r]
                    for r in rows
                ),
            ]
        )


def main(folder):
    raw = folder / "raw"
    fetch(raw)
    place = ROOT / "docs/research/phase-05/data.py"
    spec = importlib.util.spec_from_file_location("phase05", place)
    phase05 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(phase05)
    phase05.files(raw, download=True)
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
        sets(raw),
    )
    write(
        folder / "days.csv",
        [
            "study",
            "kind",
            "person",
            "condition",
            "before",
            "after",
            "h24",
            "h48",
            "h72",
            "h168",
        ],
        [r + [None] * (10 - len(r)) for r in days(raw, phase05.cohorts(raw))],
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
