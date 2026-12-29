"""Replay fixed public logs. Keep individual observations and errors in memory."""

import argparse
import csv
import io
import json
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from math import comb
from pathlib import Path

import numpy as np

from .reps import positive, valid_reps, verify, write

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/median"
FORMATS = {
    "day_first": "%d %b %Y, %H:%M",
    "month_first": "%b %d, %Y, %I:%M %p",
    "date_only": "%d-%m-%Y",
}
MODELS = ("v2", "closest3", "allMedian", "last", "nearest")
STRATA = ("overall", "same", "changed", "short")


def extract(rows, source):
    """Retain the first non-warmup by recorded order, even when unusable."""
    clock = source["clock"] != "date_only"
    groups = defaultdict(list)
    flow = Counter(
        dict.fromkeys(
            (
                "rows",
                "rated_sets",
                "warmups",
                "blocks",
                "ambiguous",
                "only_warmups",
                "invalid_first",
                "usable",
                "rated_first",
            ),
            0,
        )
    )
    for row in rows:
        flow["rows"] += 1
        when = datetime.strptime(
            row["start_time" if clock else "Date"], FORMATS[source["clock"]]
        )
        title = row["exercise_title" if clock else "Exercise"].strip()
        order = int(row["set_index" if clock else "Set_number"]) - (0 if clock else 1)
        effort = row["rpe" if clock else "RPE"]
        if effort and not 0 < float(effort) <= 10:
            raise ValueError("Check RPE scale")
        warm = row.get("set_type") == "warmup"
        flow["rated_sets"] += bool(effort)
        flow["warmups"] += warm
        groups[title, when].append((order, warm, bool(effort), row))

    flow["blocks"] = len(groups)
    series = defaultdict(list)
    seen = Counter()
    for (title, when), block in sorted(groups.items()):
        seen[title] += 1
        block.sort(key=lambda x: x[0])
        if not title or [x[0] for x in block] != list(range(len(block))):
            flow["ambiguous"] += 1
            continue
        first = next((x for x in block if not x[1]), None)
        if first is None:
            flow["only_warmups"] += 1
            continue
        _, _, rated, row = first
        load = float(row[source["weight"]] or 0)
        y = float(row["reps" if clock else "Reps"] or 0)
        if not (positive(load) and valid_reps(y)):
            flow["invalid_first"] += 1
            continue
        flow["usable"] += 1
        flow["rated_first"] += rated
        order = when.toordinal()
        if clock:
            order = order * 1440 + when.hour * 60 + when.minute
        series[title].append(
            {
                "order": order,
                "index": seen[title],
                "clock": clock,
                "rated": rated,
                "load": load,
                "y": int(y),
            }
        )
    return list(series.values()), dict(flow)


def summarize(source, sample, series):
    for stratum in STRATA:

        def included(e, stratum=stratum):
            return {
                "overall": True,
                "same": e["same"],
                "changed": not e["same"],
                "short": e["short"],
            }[stratum]

        selected = [[e["bias"] for e in group if included(e)] for group in series]
        biases = [x for group in selected for x in group]
        row = {
            "source": source,
            "sample": sample,
            "stratum": stratum,
            "n": len(biases),
            "exercises": sum(bool(g) for g in selected),
        }
        if biases:
            for name in MODELS:
                values = np.array([x[name] for x in biases])
                row[name] = float(np.abs(values).mean())
                row[name + "_bias"] = float(values.mean())
            row["delta"] = row["closest3"] - row["v2"]
            row["different"] = sum(x["closest3"] != x["v2"] for x in biases)
        yield row


def inference(deltas):
    # A lifter supplies one paired difference, regardless of training frequency.
    n = len(deltas)
    nonzero = [d for d in deltas if d]
    k = len(nonzero)
    wins = sum(d < 0 for d in nonzero)
    p = min(1.0, 2 * sum(comb(k, i) for i in range(min(wins, k - wins) + 1)) / 2**k)
    stats = {"lifters": n, "wins": wins, "ties": n - k, "p": p}
    if n:
        stats["delta"] = float(np.mean(deltas))
    if n >= 2:
        means = np.random.default_rng(7103).choice(deltas, (20000, n)).mean(axis=1)
        stats["lo"], stats["hi"] = map(float, np.quantile(means, [0.025, 0.975]))
    return stats


def compare(scores, ids):
    for sample in ("rated", "all"):
        for stratum in STRATA:
            rows = [
                r
                for r in scores
                if r["source"] in ids
                and r["sample"] == sample
                and r["stratum"] == stratum
                and r["n"]
            ]
            result = {
                "sample": sample,
                "stratum": stratum,
                "n": sum(r["n"] for r in rows),
            }
            if rows:
                for name in MODELS:
                    for key in (name, name + "_bias"):
                        result[key] = float(np.mean([r[key] for r in rows]))
            yield {**result, **inference([r["delta"] for r in rows])}


def passes_screen(comparisons, sources):
    by_name = {r["stratum"]: r for r in comparisons if r["sample"] == "rated"}
    if set(by_name) != set(STRATA):
        return False
    primary = by_name.pop("overall")
    strata = by_name.values()
    return (
        primary["lifters"] == sources
        and primary["wins"] == sources
        and primary.get("hi", 0) < 0
        and primary["p"] < 0.05
        and all(r["n"] and r["delta"] <= 0 for r in strata)
    )


def run(folder, out):
    with (DOC / "sources.csv").open() as f:
        sources = list(csv.DictReader(f))
    ids = [s["id"] for s in sources if s["clock"] != "date_only"]
    if len({s["id"] for s in sources}) != len(sources) or len(
        {s["sha256"] for s in sources}
    ) != len(sources):
        raise ValueError("Duplicate source")
    groups, flows = [], []
    for source in sources:
        data = (folder / (source["id"] + ".csv")).read_bytes()
        verify(data, source["sha256"])
        series, flow = extract(
            csv.DictReader(io.StringIO(data.decode("utf-8-sig"))), source
        )
        groups.append(series)
        flows.append(dict(source=source["id"], **flow))
    result = json.loads(
        subprocess.check_output(
            ["node", Path(__file__).with_suffix(".mjs")],
            input=json.dumps(groups).encode(),
        )
    )
    scores = []
    for source, samples in zip(sources, result, strict=True):
        for sample, series in zip(("rated", "all"), samples, strict=True):
            scores.extend(summarize(source["id"], sample, series))
    comparisons = list(compare(scores, ids))
    out.mkdir(parents=True, exist_ok=True)
    write(out / "flow.csv", flows)
    write(out / "sources_scored.csv", scores)
    write(out / "timestamped.csv", comparisons)
    print("Statistical screen:", passes_screen(comparisons, len(ids)))
    print("No prospective target effort in these files. Product change ineligible.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.folder, args.out)
