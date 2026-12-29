"""Reconcile the load-only audit to the published pairs. No new holdouts."""

import argparse
import csv
import io
import json
import subprocess
from pathlib import Path

from .median import DOC, delimiter, extract
from .reps import verify, write


def load_series(folder, extension):
    series = {}
    frozen = {}
    for manifest, directory in ((DOC, folder), (DOC / "extension", extension)):
        with (manifest / "sources_scored.csv").open() as f:
            for row in csv.DictReader(f):
                if row["stratum"] == "overall":
                    frozen[row["source"], row["sample"]] = row
        with (manifest / "sources.csv").open() as f:
            for source in csv.DictReader(f):
                if source["clock"] == "date_only":
                    continue
                key = source["id"]
                if key in series:
                    raise ValueError("Source repeated")
                blob = (directory / (key + ".csv")).read_bytes()
                verify(blob, source["sha256"])
                reader = csv.DictReader(
                    io.StringIO(blob.decode("utf-8-sig")), delimiter=delimiter(source)
                )
                series[key], _ = extract(reader, source)
    return series, frozen


def check(folder, extension, out):
    series, frozen = load_series(folder, extension)
    rows = json.loads(
        subprocess.check_output(
            ["node", Path(__file__).with_suffix(".mjs")],
            input=json.dumps(series).encode(),
        )
    )
    for source in series:
        for sample in ("rated", "all"):
            parts = {
                r["group"]: r
                for r in rows
                if r["source"] == source and r["sample"] == sample
            }
            total = parts["all"]
            original = frozen[source, sample]
            for key in ("n", "v2", "closest3", "different"):
                if abs(total[key] - float(original[key])) > 0.00000051:
                    raise ValueError(
                        f"Mismatch with previous report for {source} {sample} {key}"
                    )
            if total["n"] != parts["supported"]["n"] + parts["outside"]["n"]:
                raise ValueError("Incomplete load partition")
    write(out, rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("extension", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    check(args.folder, args.extension, args.out)
