"""Offline study of repeated sets. Print only aggregate, exercise-specific results."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import openpyxl

with Path(__file__).with_name("sources.tsv").open() as manifest:
    PIN = next(r["sha256"] for r in csv.DictReader(manifest, delimiter="\t")
               if r["file"] == "rir.xlsx")
EXERCISES = ("bench press", "leg press")
# Wiedenmann et al., Table 2, younger reference group. Check the published
# contrasts against arithmetic changes, without claiming to refit mixed models.
PUBLISHED = {
    ("bench press", 2): [-.54, -.38, -.65, -.67, -.79],
    ("bench press", 4): [-.54, -.13, -.67, -.56, -.92],
    ("leg press", 2): [-.49, -.69, -1.05, -1.23, -1.56],
    ("leg press", 4): [-1.10, -1.05, -1.46, -1.87, -2.26],
}


def read_sets(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Unexpected Wiedenmann workbook. Review the source version.")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = book["RIR_data"].values
    assert tuple(next(rows)) == ("ID", "Session", "Exercise", "Set", "Load [kg]",
                                 "Reps_4RIR", "Reps_2RIR", "Reps_tf")
    records = {}
    duplicates = []
    for number, row in enumerate(rows, 2):
        key, values = row[:4], row[4:]
        if key in records:
            if records[key] != values:
                raise ValueError("Conflicting set records")
            duplicates.append(number)
        records[key] = values
    assert duplicates == list(range(788, 794))
    assert len(records) == 960
    groups = {row[0]: row[2] for row in list(book["Participants"].values)[1:]}
    book.close()
    # The publication analysed completers. Membership is inferred from attendance
    # and is never used as a feature. First-set outcomes are complete.
    people = sorted(p for p in groups if all(
        (p, s, e, j) in records for s in range(1, 7)
        for e in EXERCISES for j in range(1, 4)))
    assert len(people) == 26
    group = np.array([groups[p] for p in people])
    assert sum(group == "old") == sum(group == "young") == 13
    blocks = {}
    for e in EXERCISES:
        block = np.array([[[records[p, s, e, j] for j in range(1, 4)]
                           for s in range(1, 7)] for p in people], dtype=float)
        assert np.isfinite(block[:, :, 0]).all()
        assert np.isnan(block).sum() == (3 if e == "bench press" else 0)
        assert (block[..., 0] > 0).all()
        valid = block[np.isfinite(block).all(axis=-1)]
        assert (np.diff(valid[:, 1:], axis=1) >= 0).all()
        blocks[e] = block
    return group, blocks


def predict(loads, outcomes, planned):
    """Each row is one lifter. Use only earlier first sets and the specified load."""
    if loads.shape != outcomes.shape or loads.shape[0] != len(planned):
        raise ValueError("Incompatible observation grids")
    if not (np.isfinite(loads).all() and np.isfinite(planned).all()
            and np.isfinite(outcomes).all() and (loads > 0).all()
            and (planned > 0).all() and (outcomes >= 0).all()):
        raise ValueError("Require observed counts and finite positive loads")
    log_load = np.log(loads)
    x = log_load - log_load.mean(axis=1, keepdims=True)
    y = outcomes - outcomes.mean(axis=1, keepdims=True)
    distance = abs(log_load - np.log(planned[:, None]))
    nearest = loads.shape[1] - 1 - np.argmin(distance[:, ::-1], axis=1)
    fitted = []
    for i in range(len(planned)):
        other = np.arange(len(planned)) != i
        denominator = np.sum(x[other] ** 2)
        slope = np.sum(x[other] * y[other]) / denominator if denominator else 0
        # Person-specific intercept, common load response from other people.
        fitted.append(outcomes[i].mean() + slope * (np.log(planned[i]) - log_load[i].mean()))
    return {
        "prior_population": np.array([np.median(np.delete(outcomes, i, axis=0))
                                      for i in range(len(planned))]),
        "last": outcomes[:, -1].copy(),
        "personal_median": np.median(outcomes, axis=1),
        "nearest_load": outcomes[np.arange(len(planned)), nearest],
        "shared_slope": np.maximum(fitted, 0),
    }


def issue(block, j, target):
    if j not in (4,5):
        raise ValueError("Only sessions five and six are held out")
    loads = block[:, :, 0, 0]
    observed = block[:, :, 0, target]
    result = predict(loads[:, :j], observed[:, :j], loads[:, j])
    fixed = predict(loads[:, :4], observed[:, :4], loads[:, j])
    result["frozen_population"] = fixed["prior_population"]
    result["frozen_personal"] = fixed["personal_median"]
    return result


def prior_radius(observed, j):
    """Stress-test a nominal 90% band from other people's previous session."""
    scores = abs(np.median(observed[:, :j-1], axis=1) - observed[:, j-1])
    rank = int(np.ceil(.9 * len(scores)))
    return np.array([np.sort(np.delete(scores, i))[rank-1] for i in range(len(scores))])


def compare(block, group, target, writer, exercise, label):
    observed = block[:, :, 0, target]
    # Re-issue for session six after observing session five.
    errors = {}
    for j in (4, 5):
        predictions = issue(block, j, target)
        center = predictions["personal_median"]
        radius = prior_radius(observed, j)
        lower = np.maximum(0, np.ceil(center - radius))
        upper = np.floor(center + radius)
        covered = (lower <= observed[:, j]) & (observed[:, j] <= upper)
        print(exercise, label, j+1, "median band hits", covered.sum(), "/", len(covered),
              "mean span", (upper-lower).mean().round(3), file=sys.stderr)
        for method, pred in predictions.items():
            errors.setdefault(method, []).append(pred - observed[:, j])
    reference = np.abs(errors["personal_median"])
    rng = np.random.default_rng(20261222)
    draws = rng.integers(len(group), size=(10000, len(group)))
    for method, pairs in errors.items():
        error = np.array(pairs)
        absolute = np.abs(error)
        difference = (absolute - reference).mean(axis=0)
        low, high = np.quantile(difference[draws].mean(axis=1), [.025, .975])
        metrics = [absolute.mean(), np.sqrt(np.mean(error ** 2)), error.mean(),
                   difference.mean(), low, high, *absolute.mean(axis=1),
                   absolute[:, group == "young"].mean(), absolute[:, group == "old"].mean()]
        writer.writerow([exercise, label, method, len(group), error.size,
                         *(f"{value:.3f}" for value in metrics)])


def main(path):
    group, studies = read_sets(path)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["exercise", "target", "method", "people", "points", "mae", "rmse",
                     "bias", "delta_vs_median", "low", "high", "s5_mae", "s6_mae",
                     "younger_mae", "older_mae"])
    matched_contrasts = 0
    for exercise, block in studies.items():
        for target, name in ((2, "reported_2RIR"), (3, "failure")):
            compare(block, group, target, writer, exercise, name)
        for target, remaining in ((1, 4), (2, 2)):
            # Compute a mean per person before pooling. Ignore the one absent set.
            errors = np.abs(block[..., 3] - block[..., target] - remaining)
            mae = np.nanmean(errors, axis=2)
            younger = mae[group == "young"].mean(axis=0)
            contrasts = younger[1:] - younger[0]
            published = PUBLISHED[exercise, remaining]
            matched_contrasts += np.sum(abs(contrasts-published) <= .005)
            print(exercise, remaining, "RIR session contrasts", contrasts.round(3),
                  "Table 2", published, file=sys.stderr)
            all_sets = mae.mean(axis=0)
            complete = mae[np.isfinite(errors).all(axis=(1, 2))].mean(axis=0)
            print(exercise, remaining, "RIR MAE by session", all_sets.round(3),
                  "complete participants only", complete.round(3), file=sys.stderr)
        load = block[:, :, 0, 0]
        matched = np.array([np.any(load[:, :j] == load[:, j, None], axis=1) for j in (4, 5)])
        print(exercise, "previous exact first-set load", matched.sum(), "/", matched.size,
              file=sys.stderr)
        # Same opportunities for all rules. Also compare to retaining session-four history.
        for method in ("personal_median","nearest_load","shared_slope"):
            error = np.array([abs(issue(block, j, 2)[method] - block[:, j, 0, 2]) for j in (4,5)])
            fixed = predict(load[:, :4], block[:, :4, 0, 2], load[:, 5])[method]
            print(exercise, method, "2RIR matched / unmatched, s6 fixed / updated",
                  np.round([error[matched].mean(), error[~matched].mean(),
                            abs(fixed-block[:, 5, 0, 2]).mean(), error[1].mean()], 3),
                  file=sys.stderr)
    print("Within .005 reps of Table 2:", matched_contrasts, "of 20", file=sys.stderr)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for research checks")
    main(Path(sys.argv[1]))
