# Fixed plan: every set, every lifter

Written on 29 December 2026 before any score from this experiment was computed. The commit that adds this file is the record. It has no independent timestamp.

**These six logs are not fresh.** Each was scored in an earlier comparison in this repository. Nothing here can confirm a model. The purpose is to decide what the engine should be built around and what new data must record.

## Questions

1. Can a model that learns from *other* lifters beat the app's first-set rule for a lifter it has never seen?
2. Does time and work since the last session add anything to that model on first sets?
3. Does fatigue built up within the session add anything across every set?
4. Does a live forecast, updated after each set, beat simple set-by-set rules?

Earlier tests asked only about first sets and learned from one lifter's own history at a time.

## Data and scoring

- Six public logs from [the earlier studies](../personal/README.md), one presumed lifter each, pinned by hash in [session_data.py](../../experiments/session_data.py).
- Score a set once its exercise has six earlier visits, if its load is at least 60% of the heaviest first set in the last six visits. That keeps light ramp-up sets out using only information available beforehand. Marked warm-ups are removed.
- The planned load is assumed known. The set's result, later sets, and achieved effort are never inputs.
- Train on five lifters and test on the sixth, in turn. Mean absolute error in reps, with each lifter counting equally.

## Rules compared

Simple rules: the app's first-set rule used for every set; the same rule applied separately to each set position; repeat the previous set's reps; previous set plus this lifter's usual drop.

Learned models correct the per-position rule with gradient-boosted trees at fixed settings and five seeds. Input groups are added in turn: strength level, work so far this session, time and work since earlier sessions (24 h and 72 h decay, same exercise and overlapping muscles), and results so far today. A control shuffles the recovery inputs between visits.

## What counts as useful

A difference counts only if **all three** hold:

- it is at least 0.05 reps,
- its 95% interval excludes zero,
- it helps at least five of six lifters, or all but one where fewer have 30 forecasts.

Recovery inputs must also beat the shuffled control. Intervals resample whole workouts within lifters, so they describe these six people and not lifters in general. No settings will be changed after scoring. Any later analysis will be labelled exploratory.
