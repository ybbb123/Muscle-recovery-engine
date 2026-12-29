"""Verify archived source bytes and candidate data structure. Never execute upstream code."""
import argparse
import csv
import hashlib
from pathlib import Path
import re
from urllib.request import urlopen

import openpyxl

HERE = Path(__file__).resolve().parent


def verify(root, fetch=False):
    for manifest in (HERE / "sources.tsv", HERE.parent / "upstream.tsv"):
        with manifest.open() as stream:
            rows = list(csv.DictReader(stream, delimiter="\t"))
        for row in rows:
            url = row["url"]
            parts = url.split("/")
            relative = row.get("file") or Path("src", parts[4], *parts[6:])
            dest = root / relative
            if fetch and not dest.exists():
                with urlopen(url, timeout=90) as response:
                    data = response.read(10_000_000)
                if hashlib.sha256(data).hexdigest() != row["sha256"]:
                    raise ValueError(f"Unexpected download for {relative}")
                dest.parent.mkdir(parents=True, exist_ok=True)
                with dest.open("xb") as f:
                    f.write(data)
            if hashlib.sha256(dest.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError(f"Source changed for {relative}")
        print(manifest.name, len(rows), "verified")


def inspect(root):
    book = openpyxl.load_workbook(root / "liu.xlsx", data_only=True, read_only=True)
    rows = list(book.active.values)[1:]
    book.close()
    assert (len(rows), len({r[5] for r in rows}), len({r[0] for r in rows})) == (193,16,52)
    print("Author-year stems", len({re.sub(r"(?<=\d)[a-z]$", "", r[0]) for r in rows}))
    for file, count, fields in (("vlbench.csv",348,7), ("vlleg.csv",227,5)):
        with (root / file).open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream, delimiter=";")
            rows = list(reader)
            assert (len(rows), len(reader.fieldnames)) == (count, fields)
        print(file, count, "rows,", sum(not r["Subject"].isdigit() for r in rows),
              "rows with nonnumeric subject field")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable research checks")
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    verify(args.root, args.fetch)
    inspect(args.root)
