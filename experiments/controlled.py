"""Controlled, ordered exercise tests. No measured intervals, no joint endpoint."""

import argparse
import csv
import io
import json
import subprocess
from collections import defaultdict
from pathlib import Path
from statistics import mean

from openpyxl import load_workbook

from .median import DOC, inference
from .reps import positive, valid_reps, verify, write


def table(book, sheet, columns):
    rows = book[sheet].values
    names = next(rows)
    if tuple(names[: len(columns)]) != tuple(columns):
        raise ValueError(f"Unexpected columns in {sheet}")
    return rows


def rating(x, ceiling):
    if x is not None and not 0 <= x <= ceiling:
        raise ValueError("Out-of-range rating")
    return x


def curls(book):
    reports = {}
    for r in table(
        book,
        "session data",
        [
            "id",
            "session",
            "limb",
            "condition",
            "perceived.recovery",
            "soreness",
            "mtt",
            "stress",
            "sleep.quality",
            "sleep.quantity",
            "nutrition",
            "sets.performed",
            "session.rpe",
        ],
    ):
        person, day, side, condition = r[:4]
        key = (person, side, day)
        if key in reports or side not in ("L", "R") or condition not in ("AUTO", "FIX"):
            raise ValueError("Review limb assignment")
        reports[key] = (condition, rating(r[4], 10), rating(r[5], 6), rating(r[12], 10))
    seen = set()
    for r in table(
        book,
        "pump",
        ["id", "session", "limb", "condition", "set", "load", "reps", "pump"],
    ):
        person, day, side, condition, index, load, reps = r[:7]
        if index != 1:
            continue
        key = person, side, day
        if key in seen or key not in reports or reports[key][0] != condition:
            raise ValueError("Ambiguous first set")
        seen.add(key)
        _, recovery, soreness, _ = reports[key]
        prior = reports[person, side, day - 1][-1] if day > 1 else None
        yield (
            person,
            side,
            condition,
            {
                "session": day,
                "load": load,
                "y": reps,
                "recovery": recovery,
                "soreness": soreness,
                "previousRPE": prior,
            },
        )
    if seen != set(reports):
        raise ValueError("Unmatched ratings")


def bench(book):
    for r in table(
        book,
        "Data Set",
        [
            "SUBJECT_ID",
            "WEEK",
            "SESSION",
            "Raw_RIRDIFF_4",
            "Abs_RIRDIFF_4",
            "Raw_RIRDIFF_1",
            "Abs_RIRDIFF_1",
            "TREPS",
            "%1RM",
            "load",
            "Pretest 1RM",
            "Actual RPE",
        ],
    ):
        if r[0] is None:
            if any(v is not None for v in r[1:10]):
                raise ValueError("Orphan record")
            continue
        if r[1] not in range(1, 7) or r[2] not in range(1, 4):
            raise ValueError("Unexpected schedule")
        yield (
            r[0],
            "both",
            "final",
            {"session": 3 * (r[1] - 1) + r[2], "load": r[9], "y": r[7]},
        )


def extract(folder, source):
    study = source["id"]
    if study not in {"sixweek", "autoreg"}:
        raise ValueError("Unknown study")
    data = (folder / (study + ".xlsx")).read_bytes()
    verify(data, source["sha256"])
    book = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    records, n, days, arms = (
        (curls, 34, 20, 2) if study == "autoreg" else (bench, 9, 18, 1)
    )
    people = {}
    groups = defaultdict(dict)
    assignment = {}
    for person, side, condition, visit in records(book):
        key = (people.setdefault(person, len(people)), side)
        session = visit["session"]
        if assignment.setdefault(key, condition) != condition or session in groups[key]:
            raise ValueError("Changed assignment or duplicate session")
        groups[key][session] = visit
    book.close()
    if len(people) != n or len(groups) != n * arms:
        raise ValueError("Unexpected sample size")
    series = []
    for (person, side), rows in groups.items():
        if set(rows) != set(range(1, days + 1)):
            raise ValueError("Unexpected session index")
        visits = [
            v
            for _, v in sorted(rows.items())
            if positive(v["load"]) and valid_reps(v["y"])
        ]
        series.append(
            {
                "study": study,
                "person": person,
                "condition": assignment[person, side],
                "visits": visits,
            }
        )
    if arms == 2 and any(
        {assignment[p, "L"], assignment[p, "R"]} != {"FIX", "AUTO"}
        for p in people.values()
    ):
        raise ValueError("Unpaired conditions")
    valid = sum(len(s["visits"]) for s in series)
    return series, {
        "study": study,
        "people": n,
        "series": n * arms,
        "scheduled": n * arms * days,
        "excluded": n * arms * days - valid,
        "usable": valid,
        "initial": sum(min(6, len(s["visits"])) for s in series),
    }


def compare(rows, reference, challenger):
    # Each person gets one vote even if both arms supplied data.
    paired = defaultdict(list)
    for r in rows:
        y = r["y"]
        paired[r["person"]].append(
            (r["models"][reference] - y, r["models"][challenger] - y)
        )
    scores = []
    for pairs in paired.values():
        a, b = zip(*pairs, strict=True)
        scores.append(
            (
                mean(map(abs, a)),
                mean(map(abs, b)),
                mean(a),
                mean(b),
                mean(abs(y) - abs(x) for x, y in pairs),
            )
        )
    if not scores:
        return {"n": 0, "lifters": 0, "reference": reference, "challenger": challenger}
    a, b, bias_a, bias_b, deltas = zip(*scores, strict=True)
    stats = inference(deltas)
    stats["p"] = format(stats["p"], ".10g")
    return dict(
        n=len(rows),
        reference=reference,
        challenger=challenger,
        ref_mae=mean(a),
        mae=mean(b),
        ref_bias=mean(bias_a),
        bias=mean(bias_b),
        **stats,
    )


def reports(rows):
    comparisons, features = [], []
    for study in ("autoreg", "sixweek"):
        study_rows = [r for r in rows if r["study"] == study]
        groups = ["all", "supported", "same", "changed", "lastFive"]
        if study == "autoreg":
            groups += ["FIX", "AUTO"]
        for group in groups:
            part = [r for r in study_rows if group in r["groups"]]
            names = (
                [k for k in study_rows[0]["models"] if k != "v2"]
                if group == "all"
                else ["full"]
            )
            for name in names:
                comparisons.append(
                    {"study": study, "group": group, **compare(part, "v2", name)}
                )
        if study == "autoreg":
            for feature in study_rows[0]["probes"]:
                cases = [
                    {**r, "models": {**r["models"], **r["probes"][feature]}}
                    for r in study_rows
                    if r["probes"][feature] is not None
                ]
                for ref in ("base", "v2"):
                    features.append(
                        {
                            "feature": feature,
                            "unavailable": len(study_rows) - len(cases),
                            **compare(cases, ref, "augmented"),
                        }
                    )
    return comparisons, features


def replay(groups):
    return json.loads(
        subprocess.check_output(
            ["node", Path(__file__).with_suffix(".mjs")],
            input=json.dumps(groups, allow_nan=False).encode(),
        )
    )


def trend_scores(rows):
    for group in ("all", "supported", "same", "changed"):
        selected = [
            {**r, "models": {**r["models"], "trend": r["trend"]}}
            for r in rows
            if group in r["groups"]
        ]
        yield {"group": group, **compare(selected, "v2", "trend")}


def transfer(folders, predictions):
    """Post-hoc diagnostic, kept separate from the frozen comparison."""
    from .load_support import load_series

    for study in ("autoreg", "sixweek"):
        subset = [r for r in predictions if r["study"] == study]
        for row in trend_scores(subset):
            yield {"source": study, "sample": "all", **row}
    series, frozen = load_series(*folders)
    for source, groups in series.items():
        for sample in ("rated", "all"):
            batch = []
            for visits in groups:
                kept = [v for v in visits if sample == "all" or v["rated"]]
                numbered = [
                    {"session": i, "load": v["load"], "y": v["y"]}
                    for i, v in enumerate(kept, 1)
                ]
                batch.append({"person": 0, "study": source, "visits": numbered})
            rows = replay(batch)
            old = frozen[source, sample]
            if (
                len(rows) != int(old["n"])
                or abs(
                    mean(abs(r["models"]["v2"] - r["y"]) for r in rows)
                    - float(old["v2"])
                )
                > 0.00000051
            ):
                raise ValueError("Previous baseline did not reproduce")
            for row in trend_scores(rows):
                yield {"source": source, "sample": sample, **row}


def run(folder, out, logs):
    groups, counts = [], []
    with (DOC / "controlled/sources.csv").open() as f:
        for src in csv.DictReader(f):
            series, flow = extract(folder, src)
            groups.extend(series)
            counts.append(flow)
    predictions = replay(groups)
    for row in counts:
        n = sum(r["study"] == row["study"] for r in predictions)
        if n != row["usable"] - row["initial"]:
            raise ValueError("Forecast count mismatch")
        row["forecasts"] = n
    comparisons, features = reports(predictions)
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (
        ("flow", counts),
        ("comparison", comparisons),
        ("ratings", features),
    ):
        write(out / (name + ".csv"), rows)
    if logs:
        write(out / "exploratory.csv", list(transfer(logs, predictions)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--logs", type=Path, nargs=2, metavar=("FIRST", "EXTENSION"))
    args = parser.parse_args()
    run(args.folder, args.out, args.logs)
