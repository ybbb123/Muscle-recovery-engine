"""Does fatigue or recovery history improve forecasts for a lifter never seen before?

Fixed plan: docs/session/protocol.md. Every feature of a set uses only earlier
sets, plus the planned load, which is assumed known before the set.
"""

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from math import exp, log
from pathlib import Path
from statistics import median

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor

from .reps import write
from .session_data import SOURCES, read

HISTORY = 6  # earlier visits needed before scoring
WORKING = 0.6  # planned load relative to the heaviest first set in recent visits
SEEDS = range(5)
BOOT = 2000

LEVEL = [
    "anchor",
    "implied_last",
    "implied_mean",
    "implied_best",
    "last_first",
    "load_ratio",
    "spread",
    "visits",
]
SESSION = ["position", "same_sets", "overlap_sets", "other_sets"]
RECOVERY = [
    "log_gap",
    "direct_24",
    "direct_72",
    "overlap_24",
    "overlap_72",
    "all_72",
]
LIVE = ["prev_reps", "prev_load", "prev_implied", "first_error"]
MODELS = {
    "level": LEVEL,
    "level+session": LEVEL + SESSION,
    "level+recovery": LEVEL + RECOVERY,
    "level+shuffled": LEVEL + RECOVERY,
    "level+session+recovery": LEVEL + SESSION + RECOVERY,
    "level+session+live": LEVEL + SESSION + LIVE,
    "all": LEVEL + SESSION + RECOVERY + LIVE,
}


def predict(past, load):
    """Python copy of prototype/static/personal.js. past holds (load, reps)."""
    if abs(past[-1][0] - load) < 1e-7:
        return float(past[-1][1])
    recent = past[-6:][::-1]
    near = sorted(recent, key=lambda s: abs(s[0] - load))[:3]
    return float(median(y for _, y in near))


def capacity(load, reps):
    return load * (1 + reps / 30)


def implied(cap, load):
    return min(max(30 * (cap / load - 1), 0.0), 50.0)


def replay(log_):
    """Yield one row per scorable set, reading each result only after its row."""
    firsts = defaultdict(list)  # title -> [(load, reps)] of the first set
    places = defaultdict(list)  # (title, position) -> [(load, reps)]
    drops = defaultdict(list)  # (title, position) -> change from the set before
    caps = defaultdict(list)  # title -> best capacity per visit
    smooth, seen = {}, {}
    done = []  # (hours, title, regions, set count) of earlier workouts
    rows = []
    for day, (now, blocks) in enumerate(log_):
        today = []
        for title, area, sets in blocks:
            past = firsts[title]
            ready = len(past) >= HISTORY
            decayed = dict.fromkeys(RECOVERY, 0.0)
            if ready:
                decayed["log_gap"] = log(1 + now - seen[title])
                for then, other, regions, count in reversed(done):
                    if now - then > 24 * 21:
                        break
                    slow = count * exp((then - now) / 72)
                    fast = count * exp((then - now) / 24)
                    decayed["all_72"] += slow
                    if other == title:
                        decayed["direct_24"] += fast
                        decayed["direct_72"] += slow
                    elif area & regions:
                        decayed["overlap_24"] += fast
                        decayed["overlap_72"] += slow
            heavy = max((w for w, _ in past[-6:]), default=0)
            before = [s for s in sets]
            first_error = 0.0
            pending = []
            for k, now_set in enumerate(sets):
                if now_set is None:
                    continue
                load, y = now_set
                place = min(k, 7)
                prior = before[k - 1] if k else None
                if ready and load >= WORKING * heavy:
                    here = places[title, place]
                    anchor = predict(here if len(here) >= 3 else past, load)
                    first = predict(past, load)
                    recent = caps[title][-6:]
                    drop = drops[title, place]
                    change = median(drop[-6:]) if drop else 0.0
                    same = prior is not None and abs(prior[0] - load) < 1e-7
                    rows.append(
                        {
                            "day": day,
                            "k": k,
                            "y": y,
                            "gap": now - seen[title],
                            "b_first": first,
                            "b_place": anchor,
                            "b_repeat": float(prior[1]) if same else anchor,
                            "b_drop": max(prior[1] + change, 0.0) if same else anchor,
                            "anchor": anchor,
                            "implied_last": implied(recent[-1], load),
                            "implied_mean": implied(smooth[title], load),
                            "implied_best": implied(max(recent), load),
                            "last_first": past[-1][1],
                            "load_ratio": load / past[-1][0],
                            "spread": float(np.std([r for _, r in past[-6:]])),
                            "visits": len(past),
                            "position": k,
                            "same_sets": sum(
                                s is not None and s[0] >= WORKING * heavy
                                for s in before[:k]
                            ),
                            "overlap_sets": sum(
                                n for t, a, n in today if t != title and a & area
                            ),
                            "other_sets": sum(n for _, _, n in today),
                            **decayed,
                            "prev_reps": prior[1] if prior else np.nan,
                            "prev_load": prior[0] / load if prior else np.nan,
                            "prev_implied": implied(capacity(*prior), load)
                            if prior
                            else np.nan,
                            "first_error": first_error if k else np.nan,
                        }
                    )
                    if k == 0:
                        first_error = y - first
                pending.append((place, load, y, prior))
            # The block is over. Only now may its results enter the history.
            for place, load, y, prior in pending:
                places[title, place].append((load, y))
                if prior and abs(prior[0] - load) < 1e-7:
                    drops[title, place].append(y - prior[1])
            if sets[0]:
                past.append(sets[0])
            if pending:
                cap = max(capacity(w, y) for _, w, y, _ in pending)
                caps[title].append(cap)
                smooth[title] = 0.3 * cap + 0.7 * smooth.get(title, cap)
                seen[title] = now
            today.append((title, area, len(sets)))
        done.extend((now, t, a, n) for t, a, n in today)
    return rows


def table(rows, names):
    return np.array([[r[n] for n in names] for r in rows], float)


def fit_predict(train, test, names, shuffle):
    """Learn a correction to the anchor from other lifters, each weighted equally."""
    total = np.zeros(len(test))
    for seed in SEEDS:
        rng = np.random.default_rng(seed)

        def features(rows, rng=rng):
            x = table(rows, names)
            if shuffle:
                cols = [names.index(n) for n in RECOVERY]
                x[:, cols] = x[rng.permutation(len(x))][:, cols]
            return x

        x = np.vstack([features(rows) for rows in train])
        y = np.concatenate([[r["y"] - r["anchor"] for r in rows] for rows in train])
        w = np.concatenate([np.full(len(rows), 1 / len(rows)) for rows in train])
        model = HistGradientBoostingRegressor(
            loss="absolute_error",
            max_iter=150,
            learning_rate=0.05,
            max_leaf_nodes=8,
            min_samples_leaf=40,
            l2_regularization=2,
            random_state=seed,
        ).fit(x, y, sample_weight=w * len(y) / w.sum())
        total += model.predict(features(test))
    anchor = np.array([r["anchor"] for r in test])
    return np.clip(anchor + total / len(SEEDS), 0, 50)


def job(args):
    train, test, model = args
    return fit_predict(train, test, MODELS[model], model == "level+shuffled")


def errors(data, workers=4):
    """Absolute errors for each task, held-out lifter and rule."""
    tasks = {"first": lambda r: r["k"] == 0, "every": lambda r: True}
    out, jobs = {}, []
    for task, keep in tasks.items():
        sample = {s: [r for r in rows if keep(r)] for s, rows in data.items()}
        for s, test in sample.items():
            y = np.array([r["y"] for r in test])
            out[task, s] = {"rows": test}
            for b in ("b_first", "b_place", "b_repeat", "b_drop"):
                out[task, s][b] = np.abs(np.array([r[b] for r in test]) - y)
            train = [rows for o, rows in sample.items() if o != s]
            for model in MODELS:
                jobs.append(((task, s, model), (train, test, model)))
    with ProcessPoolExecutor(workers) as pool:
        for (key, _), p in zip(jobs, pool.map(job, [j for _, j in jobs])):
            task, s, model = key
            y = np.array([r["y"] for r in out[task, s]["rows"]])
            out[task, s][model] = np.abs(p - y)
    return out


STRATA = {
    "all": lambda r: True,
    "later": lambda r: r["k"] > 0,
    "short": lambda r: r["gap"] <= 72,
}
CONTRASTS = [
    ("first", "level", "b_first"),
    ("first", "level+recovery", "level"),
    ("first", "level+recovery", "level+shuffled"),
    ("first", "level+session", "level"),
    ("every", "level+session", "level"),
    ("every", "level+session", "b_place"),
    ("every", "level+session+recovery", "level+session"),
    ("every", "all", "level+session+live"),
    ("every", "level+session+live", "b_first"),
    ("every", "level+session+live", "b_place"),
    ("every", "level+session+live", "b_repeat"),
    ("every", "level+session+live", "b_drop"),
]
# Added after seeing the scores. Exploratory only.
AFTERWARDS = [
    ("every", "b_drop", "b_first"),
    ("every", "b_drop", "b_place"),
    ("every", "b_drop", "b_repeat"),
]


def compare(out, sources, contrasts=CONTRASTS):
    """Equal-lifter differences, resampling whole workouts within each lifter."""
    records = []
    for task, a, b in contrasts:
        for stratum, keep in STRATA.items():
            if task == "first" and stratum == "later":
                continue
            rng = np.random.default_rng(29)
            means, draws, count = {}, [], 0
            for s in sources:
                cell = out[task, s]
                use = np.array([keep(r) for r in cell["rows"]], bool)
                if use.sum() < 30:
                    continue
                d = (cell[a] - cell[b])[use]
                day = np.array([r["day"] for r in cell["rows"]])[use]
                _, day = np.unique(day, return_inverse=True)
                sums, n = np.bincount(day, d), np.bincount(day)
                pick = rng.integers(len(n), size=(BOOT, len(n)))
                draws.append(sums[pick].sum(1) / n[pick].sum(1))
                means[s] = d.mean()
                count += len(d)
            if not means:
                continue
            low, high = np.percentile(np.mean(draws, 0), [2.5, 97.5])
            records.append(
                {
                    "task": task,
                    "sets": stratum,
                    "model": a,
                    "reference": b,
                    "lifters": len(means),
                    "forecasts": count,
                    "difference": float(np.mean(list(means.values()))),
                    "low": float(low),
                    "high": float(high),
                    "better_for": sum(v < 0 for v in means.values()),
                    **{f"d_{s}": float(v) for s, v in means.items()},
                }
            )
    return records


def scores(out):
    records = []
    for (task, s), cell in out.items():
        for name, keep in STRATA.items():
            use = np.array([keep(r) for r in cell["rows"]], bool)
            if not use.any() or (task == "first" and name == "later"):
                continue
            row = {"task": task, "sets": name, "source": s, "forecasts": int(use.sum())}
            row |= {m: float(e[use].mean()) for m, e in cell.items() if m != "rows"}
            records.append(row)
    return records


def repeats(data):
    """How often do reps stay identical when a set repeats the previous load?"""
    records = []
    for source, rows in data.items():
        pairs = [r for r in rows if r["k"] and abs(r["prev_load"] - 1) < 1e-7]
        if not pairs:
            continue
        change = [r["y"] - r["prev_reps"] for r in pairs]
        second = [c for c, r in zip(change, pairs) if r["k"] == 1]
        records.append(
            {
                "source": source,
                "pairs": len(pairs),
                "identical": float(np.mean([c == 0 for c in change])),
                "mean_change": float(np.mean(change)),
                "first_to_second": float(np.mean(second)),
            }
        )
    return records


def main():
    p = argparse.ArgumentParser()
    p.add_argument("data", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    data, flows = {}, []
    for key in SOURCES:
        log_, flow = read(a.data, key)
        data[key] = replay(log_)
        firsts = sum(r["k"] == 0 for r in data[key])
        flows.append({"source": key, **flow, "first": firsts, "every": len(data[key])})
    write(a.out / "flow.csv", flows)
    out = errors(data)
    write(a.out / "scores.csv", scores(out))
    write(a.out / "contrasts.csv", compare(out, list(data)))
    write(a.out / "exploratory.csv", compare(out, list(data), AFTERWARDS))
    write(a.out / "repeats.csv", repeats(data))


if __name__ == "__main__":
    main()
