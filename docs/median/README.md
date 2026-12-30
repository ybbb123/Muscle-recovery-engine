# Does older load history help?

**Keep v2.** On two previously unscored public training logs with workout times and set RPE, the median of the three closest loads across all history lost once and tied once. It increased mean absolute error by 0.052 reps when each lifter counted equally. Two people cannot establish population superiority in either direction.

A [new Strong log](strong/README.md) added 62 first-set forecasts with recorded RPE and workout start times. V2 averaged 0.597 reps of error versus 0.726 for full history. Previous RPE and elapsed hours improved a regression but failed to beat v2 across the 44 matched forecasts.

In a [14-site trial](multisite/README.md) with 275 previously unscored lifters, v2 averaged 1.168 reps of error against 1.204 for full history. Adding elapsed days hurt the matched regression. The trial recorded days and prescribed failure, with no per-set effort ratings or clock times.

In [two further controlled studies](frequency/README.md) full history beat v2 at fixed weights, where it reduces to taking the last three results. Exponential smoothing performed better there. The median had no reliable advantage in the adjusted-load study.

A later [effort-rating audit](effort/README.md) found a tie in one additional archive after removing four months of constant ratings. Restoring possible defaults to earlier history changed the winner on identical targets. This exploratory source stays separate.

[Fixed comparison](protocol.md) · [Source pins](sources.csv) · [Extraction counts](flow.csv) · [Results by log](sources_scored.csv) · [Equal-lifter results](timestamped.csv) · [Earlier experiment](../personal/README.md)

A [second replication](extension/README.md) added two public logs and two exploratory examples. The decision remained unchanged. A later [load eligibility audit](support/README.md) separated forecasts within the previous range from extrapolations.

## What was predicted

Completed reps on the first non-warm-up set of each exercise, assuming its external load was known before the set. Each public log represents one presumed lifter. Each exercise has its own expanding, chronological history. No shared training or tuning. The first six eligible observations initialise that history. Thereafter every eligible visit is forecast before updating.

- [Current estimator](../../prototype/static/personal.js) repeats the last result at an unchanged weight. On a change it takes the median reps at the three closest loads in the last six visits.
- The challenger searches the **entire** available history for three closest loads, including on repeats. Both rules resolve equal distances in favour of newer visits.
- Recorded RPE determines eligibility only. Rated replay omits unrated first sets from both history and scoring. The sensitivity run restores them to both. Neither model sees achieved effort, current reps, later sets, or elapsed time as predictors. The controls take the unconditioned median of all previous reps, the last result, or the most recent result at the closest weight.

These are retrospective forecasts of logged performance. The files lack a verified pre-set target RIR, intended stopping rule, consistent setup, and entry timestamps. The app imposes additional restrictions on exercise order, matching and load range. An author could have stopped because of programming, fatigue or preference. Logged reps cannot distinguish these, measure muscle recovery or tell us what a different rest period would have caused.

## Results

Mean absolute error in reps. Lower is better. The difference is challenger minus v2. The number of forecasts counts visits, while each person has half the weight in combined estimates.

| Sample | Forecasts | v2 | Full history, closest three | Difference |
|---|---:|---:|---:|---:|
| Rated, SH | 372 | 0.782 | 0.887 | +0.105 |
| Rated, WG | 22 | 0.864 | 0.864 | 0.000 |
| **Rated, equal lifter weight** | **394** | **0.823** | **0.875** | **+0.052** |
| Same weight | 230 | 0.462 | 0.535 | +0.073 |
| Changed weight | 164 | 1.251 | 1.294 | +0.043 |
| Same weight within 72 h | 55 | 0.673 | 0.330 | −0.343 |
| Including unrated visits | 3,730 | 1.148 | 1.288 | +0.141 |
| Same weight within 72 h including unrated | 343 | 0.668 | 0.750 | +0.082 |

The two rules disagreed on only 68 of 394 rated forecasts. Signed prediction minus observation averaged +0.190 reps for v2 and +0.264 for the challenger. The paired whole-lifter bootstrap percentile interval for the difference was [0.000, +0.105] reps (20,000 draws, seed 7103). With two people there are only three possible resampled means. The exact two-sided sign test excluding ties gave p = 1.00. Even two wins would give p = 0.50. The interval describes the empirical resamples and has little value for population inference.

**Why the short-return result is fragile.** SH supplied 52 returns with a total improvement of one rep of absolute error. WG supplied three with a total improvement of two reps. Including unrated visits changes both the cases and their histories and reverses the combined direction. Short returns require consecutive recorded exercise blocks with the same load and at most 72 hours between local workout starts. Excluded blocks break adjacency. Other same/changed comparisons use the previous eligible visit. Clock zones, daylight saving, unlogged sessions, actual set times and any intervening work are uncertain.

**Challenge to v2.** The last result at the nearest weight scored 0.790 on the rated comparison, ahead of v2 on WG alone. It scored 1.183 with unrated visits included, behind v2. The unconditioned all-reps median scored 1.028 and the last result 1.016 on rated visits. These descriptive controls cannot be selected and confirmed on the same people. All three new files are now spent for confirmation.

**Calendar dates only.** SD favoured the full-history rule by 0.177 reps (1.365 versus 1.542 on 96 forecasts). This result remains separate. No clock or short-return estimate was assigned.

## Data audit

Public author-published training logs, with no independently verified sampling frame or participant identities. Only workout tables were used for predictions. File versions and SHA-256 values are in the manifest. No raw records, session notes, participant attributes or individual predictions are distributed.

- [SH, Fitness Data Visualizer](https://github.com/sheehanr/fitness-data-visualizer/tree/d88249aeda4ada4b682b17d38e0912121898532b). The README describes personal analysis and identifies the raw files as samples. The project lists MIT. Read workout_data.csv records 1–2,104 after the header. Use start_time, exercise_title, set_index, set_type, weight_lbs, reps and rpe. There were 2,004 rated sets, 126 marked warm-ups and 98 unusable first sets. Of 646 usable first sets, 634 had RPE, leaving 372 forecasts across 29 titles. The author-provided example cannot independently establish provenance.
- [WG, Health and Weight Training Metrics](https://github.com/Winston52Gao/health-and-weight-training-metrics/tree/7c787b2f7a8837fa840c92f2788abe8f1cc3f669). The author describes personal Hevy tracking. No repository licence identified. Read cleaned workouts.csv records 1–10,167 with the same fields except weight_kg. All entries are marked normal. The original cleaning and warm-up handling cannot be verified. Only 145 set ratings, 41 usable rated first sets and 22 rated forecasts across three titles. Five blocks lacked consecutive set indices from zero. Selection by effort availability is especially severe here.
- [SD, Strength Analysis Dashboard](https://github.com/sdiggens/strength-analysis-dashboard/tree/e88e7a8c0973bad5086acc75556b2d4de7fb46b2). Author's own dated log. No repository licence identified. Read lifts.csv fields Date (day first), Exercise, Set_number, Weight_kg, Reps and RPE. Parsed 888 data records across 49 dates versus 887 sets described in the README. Set order starts at one. Three blocks had incomplete order. No explicit warm-up flag. Prior chart adjustments disclosed by the author add uncertainty. No time-of-day analysis.
- Additional screened Hevy exports from [Dempster](https://github.com/matthewjdempster/hevy-strength-analysis/tree/2c24bba188d582b2cdbc4d9217aa70f8a6566ed4/data), [Onat](https://github.com/canonat2326/Can-Onat-Yaren-DSA-210-Project/tree/839499864d1845ad84774d6a8e9de57b1287e54e), [DSA 210](https://github.com/cagdaskahraman/DSA_210_Project/tree/c2fc942c3950bf7054cfe3919063fd6f5825d4b2/Dsa_210), [AIML339](https://github.com/NOSWADH/AIML339-Project/tree/be9bea3469a617f3fac1d41084a3d7376267ba5c/data) and [Lifting Stats](https://github.com/NathanN-275/Lifting-stats/tree/6311e7ac26e306e98d0e7b01d3a8ef67c549d5fa) had no usable numeric RPE in the inspected workout files. Failure tags were never converted to effort scores.

A block is one title after trimming, at one recorded start time or calendar date. Require unique, consecutive indices, skip marked warm-ups, and exclude the block if the first remaining set lacks a positive load or positive integer reps. Never substitute a later rated set. Only recorded RPE values in (0, 10] are accepted. No RIR conversion. The [overlap screen](../../experiments/median_overlap.py) found no identical local minute and case-folded exercise title pairs between SH and WG or against any of the five earlier clocked logs. Time shifts, aliases and changes of platform remain possible.

## Reproduce

Use the experiment revision with Node 24.24.0, Python 3.12.16, NumPy 2.3.5 and the project's replication dependencies. Review the source terms before fetching. Keep downloads in ignored local storage. The [protocol and production hashes](plan.sha256) were committed before scoring. This internal freeze has no independent timestamp.

```sh
set -e
D=artifacts/local/fresh
mkdir -p "$D"
tail -n +2 docs/median/sources.csv | while IFS=, read -r id clock weight sha url; do
  curl -fsSL "$url" -o "$D/$id.csv"
done
# The historical report in twin.js has since been corrected. Check the frozen copy.
git show 368fa17:prototype/static/twin.js > "$D/twin-frozen.js"
sed "s@prototype/static/twin.js@$D/twin-frozen.js@" docs/median/plan.sha256 | shasum -a 256 -c -
python -m experiments.median "$D" "$D/check"
for file in "$D"/check/*.csv; do cmp "$file" "docs/median/${file##*/}"; done
python -m unittest tests.test_median
node --test experiments/median.test.mjs
```

For the optional duplicate screen, first restore the earlier archives from the [replication](../replication/README.md) and [v2](../personal/README.md) instructions. Then run `python -m experiments.median_overlap artifacts/local/fresh artifacts/local/replication2`. The published results reproduced byte for byte locally. A separate local calculation using Python's statistics.median agreed on the counts and both primary rules' errors in all strata.
