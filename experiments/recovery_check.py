"""Download pinned open files on recovery and write local, git-ignored rows.

Plan and sources: docs/recovery-check/protocol.md. Never commit the output.
Usage: python -m experiments.recovery_check FOLDER
Needs pdftotext (Poppler) or pypdf 7.4.2 for one paper's supplement.
"""

import csv
import json
import re
import struct
import subprocess
import sys
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from experiments.people import fetch, number, sheet

COLUMNS = [
    "study",
    "kind",
    "person",
    "sex",
    "arm",
    "test",
    "hours",
    "before",
    "now",
    "soreness",
]


def velocity(folder):
    """Squats stopped at a 20 or 40% loss of speed, before and after 8 weeks.

    The forecast was built on this file, so it is described but never scored.
    """
    for r in sheet(folder / "velocity.xlsx", "Leg press"):
        if r[2] not in (1, 2, 3, 4):
            continue
        sex, arm = ("men", "women")[r[2] > 2], ("20%", "40%")[r[2] % 2 == 0]
        for start, test in ((3, "first"), (6, "second")):
            before, after, day = r[start : start + 3]
            # One person's next-day value repeats the value right after: a copy error.
            if day != after:
                yield ["velocity", "seen", r[1], sex, arm, test, 24, before, day, ""]


def table(text, *, split=70, wrapped=15):
    """Before and after each squat test, by person. Layout fixed by the file's hash."""
    part = text[text.index("Table S7") :]
    part = part[: part.index("Table S8. A")].replace("−", "-")
    for line in part.splitlines():
        found = [
            (m.end(), float(m[0]))
            for m in re.finditer(r"-?\d+(?:\.\d+)?(?![\d.])", line)
        ]
        if len(found) < 16:
            continue
        person, *rest = found
        placebo = [v for end, v in rest if end < split]
        if rest[0][0] > wrapped:  # the first number wrapped onto other lines
            placebo.insert(0, placebo[0] - placebo[1])
        for arm, cells in (
            ("placebo", placebo),
            ("cannabidiol", [v for end, v in rest if end >= split]),
        ):
            for k in range(0, len(cells) - 1, 3):
                before, now, *change = cells[k : k + 3]
                if change and now - before != change[0]:
                    raise ValueError(f"row {person[1]} does not add up")
                yield int(person[1]), arm, 8 * k + 24, before, now


def squat(folder):
    """Three sets of 12 squats and drop jumps, with its own test each time."""
    with ZipFile(folder / "squat.zip") as z:
        pdf = next(z.read(n) for n in z.namelist() if n.endswith(".pdf"))
    run = ["pdftotext", "-layout", "-", "-"]
    try:
        text = subprocess.run(
            run, input=pdf, capture_output=True, check=True
        ).stdout.decode()
        measurements = table(text)
    except FileNotFoundError:
        from pypdf import PdfReader

        # Layout coordinates differ between renderers on this pinned PDF.
        pages = PdfReader(BytesIO(pdf)).pages
        text = "\n".join(p.extract_text(extraction_mode="layout") for p in pages)
        measurements = table(text, split=81, wrapped=19)
    measurements = list(measurements)
    if len(measurements) != 95 or len({r[:3] for r in measurements}) != 95:
        raise ValueError("Check column alignment in squat Table S7")
    for person, arm, hours, before, now in measurements:
        yield ["squat", "usual", person, "", arm, "1RM squat", hours, before, now, ""]


def complex_(folder):
    rows = sheet(folder / "complex.xlsx", "Sheet1")
    for n, r in enumerate(rows[1:]):
        if r[0] != "CON":
            continue
        for test in ("1RM", "IMTP"):
            first = rows[0].index(f"{test}-1")
            for hours, k in ((24, 2), (48, 3)):
                yield [
                    "complex",
                    "usual",
                    n,
                    "men",
                    "control",
                    test,
                    hours,
                    r[first],
                    r[first + k],
                    "",
                ]


def overload(folder):
    """Eleven sessions in six days. Read from the authors' saved JASP analysis."""
    with ZipFile(folder / "overload.zip") as z:
        name = next(n for n in z.namelist() if n.endswith("t-tests_ST.jasp"))
        inner = ZipFile(BytesIO(z.read(name)))
    data = json.loads(inner.read("metadata.json"))["dataSet"]
    raw, n, at, seen = inner.read("data.bin"), data["rowCount"], 0, {}
    for field in data["fields"]:
        real = field["measureType"] == "Continuous"
        seen[field["name"]] = struct.unpack_from(f"<{n}{'d' if real else 'i'}", raw, at)
        at += n * (8 if real else 4)
    if at != len(raw):
        raise ValueError("JASP layout changed")
    for i in range(n):
        for test in ("1RM squat", "1RM bench", "MVIC squat", "MVIC bench"):
            for hours, tag in ((24, "P1"), (96, "P4")):
                yield [
                    "overload",
                    "overload",
                    i,
                    ("women", "men")[seen["Sex"][i] - 1],
                    "",
                    test,
                    hours,
                    seen[f"{test}_Pre"][i],
                    seen[f"{test}_{tag}"][i],
                    "",
                ]


def cooling(folder):
    with ZipFile(folder / "cooling.zip") as z:
        (folder / "cooling.xlsx").write_bytes(z.read("S1_Data_dataset.xlsx"))
    head, *rows = sheet(folder / "cooling.xlsx", "Sheet1")
    for r in rows:
        row = dict(zip(head, r, strict=True))
        if not row["id"]:
            continue
        for hours in (24, 48, 72):
            yield [
                "cooling",
                "unfamiliar",
                row["id"],
                {"m": "men", "w": "women"}[row["sex"]],
                row["condition"],
                "isometric",
                hours,
                row["MVIC_t0"],
                row[f"MVIC_t{hours}"],
                row[f"DOMS_t{hours}"],
            ]


def ages(folder):
    head, *rows = sheet(folder / "ages.xlsx", "Munka1")
    for r in rows:
        before, now = r[head.index("MVC (PRE)")], r[head.index("MVC (24h)")]
        if r[0] and isinstance(now, number):
            yield [
                "ages",
                "unfamiliar",
                r[0],
                "men",
                str(r[0])[0],
                "isometric",
                24,
                before,
                now,
                "",
            ]


def rested(folder):
    """The no-exercise days of a cycling study: how much a test moves by itself."""
    for r in sheet(folder / "rested.xlsx", "IMTP"):
        if isinstance(r[0], number):
            for hours, k in ((24, 5), (48, 6)):
                yield [
                    "rested",
                    "none",
                    r[0],
                    "",
                    "control",
                    "mid-thigh pull",
                    hours,
                    r[2],
                    r[k],
                    "",
                ]


def rows(folder):
    for read in (velocity, squat, complex_, overload, cooling, ages, rested):
        names = {}
        for r in read(folder):
            r[2] = names.setdefault(r[2], len(names) + 1)
            if isinstance(r[7], number) and isinstance(r[8], number):
                yield r


if __name__ == "__main__":
    out = Path(sys.argv[1])
    fetch(out / "raw", "docs/recovery-check")
    with (out / "people.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(COLUMNS)
        writer.writerows(rows(out / "raw"))
