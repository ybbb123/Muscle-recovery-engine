"""Optional exact-overlap screen against the five earlier public clocked logs."""

import argparse
import csv
import io
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

from .median import DOC, FORMATS
from .public_logs import PINS
from .reps import HIT, verify
from .reps_auxiliary import SOURCES


def keys(raw, pin, stamp, fmt):
    verify(raw, pin)
    rows = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    return {
        (
            datetime.strptime(r[stamp], fmt).replace(second=0),
            (r.get("exercise_title") or r["Exercise Name"]).strip().casefold(),
        )
        for r in rows
    }


def audit(fresh, previous):
    archive = {
        "hit": (
            "aridoge13.zip",
            "cleaned_workouts.csv",
            HIT,
            "start_time",
            FORMATS["month_first"],
        ),
        "strong": (*PINS["strong"], "Date", "%Y-%m-%d %H:%M:%S"),
        "hevy": (*PINS["hevy"], "start_time", FORMATS["day_first"]),
        **{name: args[:5] for name, args in SOURCES.items()},
    }
    seen = {}
    for name, (file, member, *fields) in archive.items():
        with ZipFile(previous / file) as z:
            seen[name] = keys(z.read(member), *fields)
    with (DOC / "sources.csv").open() as f:
        for src in csv.DictReader(f):
            if src["clock"] == "date_only":
                continue
            name = src["id"]
            current = keys(
                (fresh / (name + ".csv")).read_bytes(),
                src["sha256"],
                "start_time",
                FORMATS[src["clock"]],
            )
            for old, prior in seen.items():
                matches = len(current & prior)
                print(name, old, matches)
                if matches:
                    raise ValueError("Review potential duplicate history")
            seen[name] = current


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fresh", type=Path)
    parser.add_argument("previous", type=Path)
    args = parser.parse_args()
    audit(args.fresh, args.previous)
