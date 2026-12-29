"""Small offline interchange for independently recorded manual set observations."""

import csv

from .records import Scope, loads, require

HEADER = [
    "session",
    "revision",
    "available_at",
    "start",
    "end",
    "set",
    "at",
    "kind",
    "variant",
    "protocol",
    "side",
    "basis",
    "load",
    "unit",
    "metric",
    "endpoint",
    "target_rir",
    "status",
    "value",
    "rpe",
    "reported_rir",
]


def manual_rows(stream, scope):
    require(Scope.parse(scope).domain == "manual", "CSV path requires manual origin")
    reader = csv.DictReader(stream, strict=True)
    require(reader.fieldnames == HEADER, "unexpected CSV header")
    revisions = {}
    for row in reader:
        require(None not in row and None not in row.values(), "incomplete CSV row")
        for key in ("load", "target_rir", "value", "rpe", "reported_rir", "revision"):
            row[key] = loads(row[key]) if row[key] else None
        session = {
            "id": row["session"],
            "start": row["start"],
            "end": row["end"],
            "timing": "exact",
            "sets": [],
        }
        record = {
            "scope": scope,
            "schema": 1,
            "id": row["session"],
            "revision": row["revision"],
            "available_at": row["available_at"],
            "session": session,
        }
        group = revisions.setdefault((record["id"], record["revision"]), record)
        require(
            (group["available_at"], group["session"]["start"], group["session"]["end"])
            == (row["available_at"], row["start"], row["end"]),
            "session metadata conflict",
        )
        protocol = {
            key: row[key]
            for key in (
                "variant",
                "protocol",
                "side",
                "basis",
                "load",
                "metric",
                "endpoint",
                "target_rir",
            )
        }
        protocol["unit"] = row["unit"] or None
        entry = {
            key: row[key]
            for key in ("at", "kind", "value", "status", "rpe", "reported_rir")
        }
        group["session"]["sets"].append(dict(entry, id=row["set"], protocol=protocol))
    require(bool(revisions), "empty CSV")
    return list(revisions.values())
