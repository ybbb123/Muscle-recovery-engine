"""Offline JSON batch interface. No network, account or persistent state required."""

import argparse
import csv
import sqlite3
import sys
from contextlib import closing

from .engine import run
from .manual import manual_rows
from .records import Scope, canonical, fields, instant, loads, project, require
from .store import Store


def execute(data, db):
    fields(data, "schema scope", "revisions as_of available_by request erase")
    require(type(data["schema"]) is int and data["schema"] == 1, "unsupported schema")
    scope = Scope.parse(data["scope"])
    if "erase" in data:
        require(
            len(data) == 3 and data["erase"] is True,
            "erase requires a separate request",
        )
        return db.erase(scope)
    fields(data, "schema scope as_of request", "revisions available_by")
    issue = instant(data["as_of"])
    cutoff = instant(data.get("available_by", data["as_of"]))
    require(cutoff <= issue, "future availability cutoff")
    records = data.get("revisions", [])
    require(isinstance(records, list), "invalid batch")

    def evaluate(receipt, revisions):
        snap = project(scope, revisions, issue, cutoff)
        return {
            "receipt": receipt,
            "issues": [x.data for x in run(snap, data["request"])],
        }

    return db.append(scope, records, evaluate=evaluate)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "file", nargs="?", default="-", help="JSON batch or - for stdin"
    )
    parser.add_argument("--db", default=":memory:", help="optional private SQLite path")
    parser.add_argument(
        "--manual-csv", help="independent observations instead of inline revisions"
    )
    args = parser.parse_args()
    try:
        if args.file == "-":
            data = loads(sys.stdin.read())
        else:
            with open(args.file, encoding="utf-8") as stream:
                data = loads(stream.read())
        if args.manual_csv:
            require(
                "revisions" not in data and "scope" in data,
                "expected a request without revisions",
            )
            with open(args.manual_csv, encoding="utf-8-sig", newline="") as stream:
                data["revisions"] = manual_rows(stream, data["scope"])
        with closing(Store(args.db)) as db:
            print(canonical(execute(data, db)))
    except (
        ValueError,
        TypeError,
        KeyError,
        OverflowError,
        OSError,
        sqlite3.Error,
        csv.Error,
    ) as exc:
        print(canonical({"status": "rejected", "reason": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
