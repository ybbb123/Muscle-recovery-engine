"""Challenge workbook tags against independently retrieved MED and DataCite records.

Run python -m experiments.bibliography CACHE with input.json (sheet name to
rows, including header), pub*.json (Europe PMC core MED results), data0.json
through data40.json (DataCite DOI records in sheet order). No abstracts copied.
"""
import csv
import json
import re
import sys
from html import unescape
from pathlib import Path

SIGNALS = {
    "Force/strength": r"\b(?:forces?|strength|torque|mvc|mvic|[0-9]+[ -]?rm|(?:one|1)[ -]rep(?:etition)?[ -]max\w*)\b",
    "Reps": r"\b(?:reps?|repetitions?|rir)\b",
    "Velocity": r"\b(?:velocit(?:y|ies)|speed|vbt|mpv)\b",
    "RIR/RPE": r"\b(?:rir|rpe|perceived exertion|reps? in reserve|repetitions? in reserve|omni.res)\b",
    "EMG": r"\b(?:[si]?emg|electromyogra\w*)\b",
    "Soreness/CK": r"\b(?:soreness|doms|ck|creatine (?:phospho)?kinase)\b",
    "HRV": r"\b(?:hrv|heart rate variability|rmssd|lnrmssd)\b",
    "Sleep": r"\b(?:sleep\w*|insomnia)\b",
}


def challenge(row, record):
    assert row[9] == record["id"] and record["source"] == "MED"
    abstract = unescape(re.sub("<[^>]*>", " ", record["abstractText"])).lower()
    abstract = re.sub(r"[\s–—-]+", " ", abstract)
    tags = {s.strip() for s in row[7].split(";")} - {"Not tagged"}
    found = {tag for tag, pattern in SIGNALS.items() if re.search(pattern, abstract)}
    supplement = record.get("hasSuppl")
    discrepancy = supplement != ("Y" if row[13] == "Indexed supplement" else "N")
    return [
        row[9], row[0][0], row[1], ", ".join(sorted(found & tags)) or "-",
        ", ".join(sorted(tags - found)) or "-", ", ".join(sorted(found - tags)) or "-",
        supplement, "check" if discrepancy else "agrees",
    ]


def run(cache):
    book = json.loads((cache / "input.json").read_text())
    records = {
        p["id"]: p for file in cache.glob("pub*.json")
        for p in json.loads(file.read_text())["resultList"]["result"]
    }
    folder = Path("docs/bibliography")
    with (folder / "signals.tsv").open("w", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(["PMID", "priority", "area", "confirmed terms", "unconfirmed terms",
                         "other terms", "hasSuppl", "supplement comparison"])
        for row in book["Papers"][1:]:
            writer.writerow(challenge(row, records[row[9]]))
    with (folder / "deposits.tsv").open("w", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(["DOI", "repository URL agrees", "resource type", "relations", "description"])
        for i, row in enumerate(book["Datasets"][1:]):
            data = json.loads((cache / f"data{i}.json").read_text())["data"]["attributes"]
            assert row[8].lower() == "https://doi.org/" + data["doi"].lower()
            relations = [r["relationType"] + " " + r["relatedIdentifier"]
                         for r in data["relatedIdentifiers"]]
            writer.writerow([data["doi"], row[9].rstrip("/") == data["url"].rstrip("/"),
                             data["types"]["resourceTypeGeneral"], " | ".join(relations),
                             bool(data["descriptions"])])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
