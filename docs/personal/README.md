# First-set estimator v2

**Decision.** Ship a personal performance baseline with no recovery adjustment. None of the 26 tested corrections improved mean absolute error on both new logs overall and when repeating a weight within 72 hours. Only two new lifters and 20 such short returns were available. This is a rejection of the case for adding those predictors to this model. The biological effect of rest remains unresolved.

[Selection plan](plan.md) · [Freeze record](selection.md) · [Code hashes](lock.sha256) · [Development](development.csv) · [Unseen logs](holdout.csv) · [Input flow](flow.csv) · [Interval checks](holdout_coverage.csv)

## Which personal baseline?

We reused the [previous rep cohorts](../replication/README.md) for development only. These cover a failure-training log, two sparse-effort logs and the leg-press trial. Histories were kept separate by lifter and exercise, and by phase and limb in the trial. The trial supplies order, with artificial 72/96 h spacing only for exploratory timing features. No fit20 duration estimates entered the analysis.

Forecast completed reps on the next recorded first working set for that exercise, given the load. Require at least six earlier valid observations. For each source, average absolute errors within lifter first, then average across lifters. Give each of the four sources equal weight. This prevents a longer log from deciding the rule. All baseline candidates use identical opportunities. No pooling of predictions or learned parameters across lifters.

| Development rule | Source-balanced MAE in reps |
|---|---:|
| Expanding personal median | 2.580 |
| Load and observation index ridge | 2.142 |
| Exponential average | 2.109 |
| Last result | 1.988 |
| Last at nearest load | 1.931 |
| Median at three closest prior loads | 1.931 |
| Three closest of last six | 1.860 |
| Online choice by cumulative absolute error | 1.833 |
| **Selected conditional rule** | **1.714** |

The conditional rule came from the development breakdown, after the initial comparisons. When the load repeats, predict the last result. On a change, rank the last six visits by absolute load difference, break ties in favour of recent visits, and take median reps among the closest three. The [same function](../../prototype/static/personal.js) runs in the benchmark and app. We froze it before scoring the two additional logs. The plan, decisions and hashes are internal records without independent timestamping.

## Results on two previously unscored lifters

Values are MAE in reps. Lower is better. The first two rows are baselines. Every adjustment row uses the frozen rule as its starting estimate.

| Rule or adjustment | Hevy, 730 forecasts | Strong, 1,450 forecasts |
|---|---:|---:|
| Last at nearest load | 1.800 | 1.180 |
| **Selected conditional rule** | **1.716** | **1.069** |
| + log time since exercise | 1.854 | 1.170 |
| + set count, 24 h window | 1.872 | 1.177 |
| + set count, 72 h window | 1.864 | 1.177 |
| + load × reps, 24 h window | 1.876 | 1.177 |
| + load × reps, 72 h window | 1.881 | 1.179 |
| + overlapping set count, 72 h window | 1.792 | 1.112 |
| + all available recovery inputs | 1.980 | 1.264 |
| + both set and volume windows | 1.915 | 1.200 |
| + same set and volume inputs under fixed 84 h spacing | 1.916 | 1.216 |

**A competing personal baseline did slightly better.** Taking the median of the three closest weights over the entire history scored 1.714 and 1.036. It beat the selected rule by 0.018 reps averaged equally across the two logs. Online selection also scored slightly better at 1.702 and 1.055. We kept the development winner to avoid selecting on the test outcomes. These two logs are now spent for confirmation. A [later comparison on two fresh timestamped logs with RPE](../median/README.md) found one loss and one tie for the full-history median.

At unchanged weight after at most 72 hours, the selected rule missed by 2.286 reps on 14 Hevy forecasts and 0.333 on six Strong forecasts. Adding the gap yielded 2.421 and 0.365. These samples cannot resolve small effects. Most of the improvement over nearest load comes from changes in weight, where the selected rule scored 1.789 versus 1.902 and 1.205 versus 1.368. Repeating the same weight produces identical predictions under both rules.

### How each feature was challenged

The [runner](../../experiments/challenge.mjs) computes a residual after each forecast. After six prior residuals in the same series it fits a ridge correction to past signed errors only. The archived ridge routine standardises within the fitting window, penalises slopes by six, leaves the intercept unpenalised and clips the correction to the observed error range. A second version subtracts the fitted mean residual so a bias correction cannot masquerade as feature value. Predictions are floored at zero. Cold starts or constant feature histories use the unadjusted rule. Effects may be diluted by that fallback. This tests a specified learning procedure, without exhausting all possible models.

- 13 feature choices, each with and without the intercept contribution, cover log elapsed hours, direct sets, load × reps, missing volume counts, all other exercise sets and overlapping exercise sets at 24 and 72 hours, combined direct set and volume history and the full available combination. Each decay weight is exp(−hours / window). These windows are hypotheses. A load-volume product is a training-log proxy. Other-exercise counts ignore exposures more than 40 long windows ago.
- Additional controls include a mean residual only, observation index, and set and volume histories with 84 hours between recorded visits. The lowest fixed-clock error is insufficient evidence for a benefit of measured time. Neither held-out file permits an effort challenge. Summed RIR at 72 hours gave a 0.002-rep exploratory improvement in development with incomplete ratings and mixed clock quality. It is excluded.
- The first decision screen requires a decrease on each fresh source overall and on its short unchanged-load subset. [Automated checks](../../experiments/check_personal.py) reject all 26 at this stage. No candidate qualifies for further promotion testing. The planned clock control and simultaneous population-level uncertainty are additional requirements. Two people cannot establish a reliable population advantage. Treating individual sets as independent would greatly overstate precision.

### Prediction ranges

After at least five earlier errors, use the empirical 80th percentile of the most recent 40 absolute errors as a symmetric radius. Round outward, bound at zero and suppress zero-radius ranges. The [coverage file](holdout_coverage.csv) counts only issued ranges. Hevy covered 399 of 483, mean width 5.59 reps. Strong covered 1,051 of 1,181, mean width 3.95. These are descriptive checks for logged results. There is no prospective or conditional coverage guarantee. The source files lack entry timestamps, so replay assumes prompt recording.

## Public source audit

Neither archive was scored or used to learn parameters in earlier work. Both had been downloaded and inspected for schema and effort coverage in the prior search. Archive metadata, clock formats, set-index distributions and exercise names were checked before the new evaluation. IDs and timestamps are self-reported. Different publishers and logging formats support separation, but a unique-person guarantee is unavailable. No private accounts or connected fitness services were accessed.

- [varlopecar, All Time Hevy Workouts](https://www.kaggle.com/datasets/varlopecar/all-time-hevy-workouts-23052025/versions/1), version 1. The publisher invites discretionary use. Kaggle lists the licence as unknown. Read Hevy Workouts.csv rows 2–4513, B, E, H–K and N for start, exercise, set order, type, kilograms, reps and RPE. RPE is empty. Exclude 843 marked warm-ups and one ambiguous exercise-time block. Of 1,264 usable first sets across 131 exercise titles, 60 titles contributed forecasts.
- [joep89, Weightlifting](https://www.kaggle.com/datasets/joep89/weightlifting/versions/1), version 1. The publisher invites pattern analysis. Kaggle lists the licence as unknown. Read weightlifting_721_workouts.csv rows 2–9933, A and C–F for date/time, exercise, order, pounds and reps. No effort column. Dumbbell weight can be combined and bodyweight movements can record added weight. Exclude 223 exercise-time blocks with repeated set indices. Of 1,810 usable first sets across 77 titles, 47 titles contributed forecasts. Do not infer the number of distinct sessions from the file name. Some unmarked warm-ups may remain.
- [Extraction code and file hashes](../../experiments/public_logs.py). Keep exact exercise names after trimming whitespace. Discard first sets lacking positive load or positive integer reps. Never advance to a later set to replace an invalid first set. Use the publisher's units within each series. The current weight is assumed known, though trainers can change it during a session. Elapsed time is between local workout timestamps, without verified timezone or set times. Historical workload from other movements enters only after the entire timestamp. Muscle overlap uses unique catalogue name or alias matches after sorting alphanumeric tokens. Maps were available for 493 and 643 eligible first sets respectively. These provisional links are incomplete and cannot identify muscle activation. Raw files, free text and individual forecasts are excluded from distribution.

## Product behaviour

[Forma](../../prototype/static/twin.js) additionally requires the same setup, equipment basis, side, exercise and target RIR, with a known target stop on the first working set of the workout. These conditions are stricter than the benchmark, where effort is unavailable and exercise order can vary. The measured errors above belong to the underlying rule on logged sets. They are not an accuracy guarantee for this stricter endpoint. Three exact matches allow a median fallback. Changing-load forecasts require six comparable observations and stay within the observed load range. The median comparator for a lock still requires three exact matches. No historical prediction is recomputed for an issued lock. Version-specific comparisons separate the older model.

The chart shows the most recent 12 observations or fewer plus the next estimate. The simulator reports proposed volume and involvement. Elapsed hours, planned sets and map roles cannot change the prediction. The API returns a null recovery adjustment to express that the effect is unknown. The map reports history availability. It does not infer tissue readiness.

## Reproduction

Python 3.12 with NumPy and openpyxl, plus Node 24. Use [these instructions](../replication/README.md#reproduction) to obtain the four development inputs first. Published files stay under ignored local storage. Run from the repository root.

```sh
D=artifacts/local/replication2
mkdir -p "$D"
K=https://www.kaggle.com/api/v1/datasets/download
curl -fsSL "$K/varlopecar/all-time-hevy-workouts-23052025?datasetVersionNumber=1" -o "$D/varlopecar.zip"
curl -fsSL "$K/joep89/weightlifting?datasetVersionNumber=1" -o "$D/joep89.zip"
shasum -a 256 -c docs/personal/lock.sha256
python -m experiments.challenge "$D/check" development
python -m experiments.challenge "$D/check" holdout
python -m experiments.check_personal "$D/check"
for file in docs/personal/*.csv; do cmp "$file" "$D/check/${file##*/}" || exit 1; done
node --test prototype/*.test.mjs experiments/reps.test.mjs
```

The five aggregate files reproduced byte for byte locally, as did the previous replication using the archived v1 learner. Other hardware can differ in rounding. Synthetic tests cover application behaviour and leakage. They do not supply evidence of predictive performance.
