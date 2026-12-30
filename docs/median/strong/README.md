# One new Strong log with set RPE and workout start times

**Keep v2.** Across 62 forecasts for 18 exercises in 22 workouts, v2 missed by 0.597 reps on average. Searching the full history missed by 0.726. All six disagreements were at unchanged loads. Removing any one workout from the error comparison still favoured v2. One presumed lifter supplies no estimate of how often this would happen across people.

[Protocol](protocol.md) · [Source and checksum](sources.csv) · [Frozen code hashes](plan.sha256) · [Exclusions](flow.csv) · [Prediction errors](scores.csv) · [Timing and RPE](timing.csv)

## Source and eligibility

[KeremKurban/gym_tracking](https://github.com/KeremKurban/gym_tracking/tree/019e5f03ac8b588b3e4d1842e9064dacd461d197) describes Strong app logs. Its [analysis notebook](https://github.com/KeremKurban/gym_tracking/blob/019e5f03ac8b588b3e4d1842e9064dacd461d197/extract_data.ipynb) combines Day and Hour as a workout start and labels load plots in kg. The repository includes an [Apache 2.0 licence](https://github.com/KeremKurban/gym_tracking/blob/019e5f03ac8b588b3e4d1842e9064dacd461d197/LICENSE). No individual data are redistributed.

Use all 1,362 data records of gym.csv. Day plus Hour gives 50 local workout starts to the second. Time zone, set times and rest intervals within workouts are unavailable. Use Exercise_Name, Set_Order, Weight, Reps and RPE. Of 1,362 sets, 729 have recorded ratings spanning eight values from 6.5 to 10. Retain missing ratings as missing. No first-set effort target is verified. We cannot independently confirm how the ratings were entered, training experience, demographics or whether unmarked warm-ups occurred.

The 434 exercise and start pairs had no exact case-insensitive title and minute matches with 12 earlier logs, including [SM](../effort/README.md). This check misses renames and shifted clocks. Excluding eight blocks with ambiguous order and 85 with unusable first sets left 341 eligible first sets, 196 rated. Six past eligible visits per exercise are required before scoring. This log is now spent.

## What changed the answer?

Predict completed reps assuming today's weight is known. The primary comparison uses rated first sets in both history and scoring. No model sees current achieved effort. Mean absolute error in reps is lower when predictions are better. Positive differences favour v2.

| Sample | Forecasts | v2 | Closest three across full history | Difference |
|---|---:|---:|---:|---:|
| Rated | 62 | 0.597 | 0.726 | +0.129 |
| Rated, previous load range | 49 | 0.673 | 0.837 | +0.163 |
| Rated, repeated weight | 39 | 0.410 | 0.615 | +0.205 |
| Rated, changed weight | 23 | 0.913 | 0.913 | 0.000 |
| Same 62 targets, restore earlier unrated visits | 62 | 0.597 | 0.726 | +0.129 |
| All valid first sets after initial history | 143 | 0.552 | 0.580 | +0.028 |

In the rated comparison, v2 accumulated 37 reps of absolute error and full history 45. Signed biases were +0.016 and −0.048 reps. Last result scored 0.645, nearest load 0.661, median of the last three 0.742, exponential average 0.798 and the median of every earlier rep count 0.855. None beat v2.

Omitting each target workout in turn while keeping forecasts fixed left the rated difference between +0.070 and +0.175. This measures influence only. It cannot provide a population confidence interval. No rated repeat at unchanged weight met the consecutive 72-hour criterion. The log cannot settle the short-rest question.

## Is elapsed time or past effort useful?

On 44 targets from 14 exercises with sufficient consecutive rated pairs, adding log hours and previous first-set RPE improved a regression of reps on log load and visit number. The simpler v2 forecast remained more accurate on those targets.

| Input | Mean absolute error in reps |
|---|---:|
| v2 | **0.614** |
| Full history | 0.705 |
| Regression with load and visit number | 0.714 |
| Regression plus log hours | 0.671 |
| Regression plus previous RPE | 0.700 |
| Regression plus both | 0.661 |
| Regression plus cyclically displaced prior gaps | 0.718 |

On the 33 load-supported targets, both inputs together scored 0.673 versus 0.697 for v2. That 0.024-rep lead fell short of 0.05. Rotating the training gaps is a control for alignment. The recorded start-to-start gap also reflects scheduling and programming. No conclusion about changing recovery time or latent muscle readiness follows.

## Reproduce

Use the [replication environment](../README.md#reproduce) and restore the [12 prior logs](../effort/README.md#reproduce) for the overlap check, including the five earlier zip archives. Check source terms first. The [internal freeze](https://github.com/ybbb123/Muscle-recovery-engine/commit/7f8d552) preceded scoring and has no independent timestamp. From this revision run

```sh
set -e
D=artifacts/local/fresh
curl -fsSL "$(tail -1 docs/median/strong/sources.csv | cut -d, -f3)" -o "$D/kk.csv"
shasum -a 256 -c docs/median/strong/plan.sha256
python -m experiments.strong "$D/kk.csv" "$D" "$D/strong-check"
for f in "$D"/strong-check/*.csv; do cmp "$f" "docs/median/strong/${f##*/}"; done
python -m unittest tests.test_strong
node --test experiments/strong.test.mjs
```

The replay checks hashes and overlap before scoring. Local reruns reproduced all three tables byte for byte. A separate calculation with Python medians and NumPy linear solves verified the two primary errors and five regression and rotation errors.
