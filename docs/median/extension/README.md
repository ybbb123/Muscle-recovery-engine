# Full-history median on additional public logs

**Retain v2.** The challenger reduced mean absolute error by 0.005 reps in the primary comparison. This was one small win and one tie. Only two logs contributed, and one supplied just eight forecasts. The advantage changed direction when the predictions used all prior valid visits for the same rated targets. These data cannot establish that either estimator is more accurate across lifters.

[Fixed plan](protocol.md) · [Versioned inputs](sources.csv) · [Eligibility counts](flow.csv) · [Per-log scores](sources_scored.csv) · [Primary results](timestamped.csv) · [All four files, descriptive](descriptive.csv)

## Fixed comparison

The earlier [two timestamped logs](../README.md) are spent. We scored four different public exports, separating two project examples with weaker provenance before computing any predictions. Each log represents one presumed lifter. There was no shared fit. This is a retrospective test of first-set performance. Neither exercise setup nor a stopping instruction given before lifting is verified. Achieved RPE is available after the set. No model uses it to predict that set.

At an unchanged weight v2 predicts the last result. Otherwise it takes median reps at the three closest weights among the last six eligible visits. The challenger always searches all history for the closest three, breaking ties in favour of recent visits. The analysis starts after six eligible visits per exercise. The [production predictor](../../../prototype/static/personal.js) and [replay](../../../experiments/median.mjs) stayed frozen. The current weight is assumed known. No future visits enter the history.

## Primary comparison

Mean absolute error in reps. Equal weight per log in combined rows. Difference is challenger minus v2.

| Sample | Forecasts | v2 | Full history, closest three | Difference |
|---|---:|---:|---:|---:|
| JK, rated | 869 | 1.552 | 1.542 | −0.010 |
| PI, rated | 8 | 1.000 | 1.000 | 0.000 |
| **Rated, equal weight** | **877** | **1.276** | **1.271** | **−0.005** |
| Same load | 624 | 1.088 | 1.084 | −0.004 |
| Changed load | 253 | 1.661 | 1.653 | −0.008 |
| Same load within 72 h, JK only | 188 | 1.335 | 1.223 | −0.112 |
| All prior visits, identical rated targets | 877 | 1.269 | 1.329 | +0.060 |
| All prior visits, all valid targets | 1,117 | 1.652 | 1.637 | −0.015 |

The paired 95% bootstrap interval was [−0.01036, 0.00000] reps on the primary endpoint. The two-sided exact sign test excluding ties gave p = 1.00. Signed bias, prediction minus observation, was −0.330 for v2 and −0.214 for the challenger. The rules disagreed on 390 JK forecasts and one PI forecast. Neither the upper bound nor the across-source requirement passed. With two lifters even 20,000 whole-lifter resamples (seed 7103) produce at most three distinct means. Hundreds of visits cannot resolve population uncertainty.

**How much does selecting by RPE matter?** The rated analysis drops unrated visits from both history and scoring. The matched analysis restores all valid earlier visits, keeps the exact same rated targets and preserves their original subgroup labels. In JK, the total reduction in absolute error shrank from nine reps to four. In PI, a tie became one extra rep of error across eight forecasts. Weighting lifters equally makes this one rep decisive. As a descriptive check, pooling the 877 forecasts gives 1,345 total absolute errors in reps for v2 and 1,342 for the challenger with restored history. That calculation gives JK 99% of the weight. Neither weighting supports a reliable switch.

**Other baselines.** The most recent result at the nearest weight scored 1.135 reps with equal log weights on rated history. This apparent lead came from PI (0.625 vs 1.000). It lost on JK (1.646 vs 1.552) and on the matched comparison overall (1.311 vs 1.269). Taking the unconditional median of every past rep count scored 1.298 in the rated comparison. Avoid promoting a control chosen after seeing results.

**Short returns.** All 188 rated short repeats came from JK. The challenger saved 21 reps of total absolute error there, while losing 12 across JK's other 681 forecasts. This is an exploratory reason to test short returns on future lifters. Do not build a time switch from this result. Elapsed time is between local workout starts. It does not establish when a set occurred or how much rest a muscle received.

## Additional project examples

| Source | Rated forecasts | v2 | Full history, closest three | Difference with all earlier visits on those targets |
|---|---:|---:|---:|---:|
| HF | 359 | 0.167 | 0.306 | +0.139 |
| TV | 73 | 1.178 | 0.973 | +0.082 |

Across all four files descriptively, the challenger won twice, tied once and lost once on 1,309 rated targets. The mean difference was −0.019 reps with a whole-log bootstrap interval of [−0.154, +0.102]. Restoring earlier unrated visits gave +0.085 on identical targets. HF's very low absolute errors could reflect repeated prescriptions. Neither example independently verifies effort intent, provenance or identity. These observations and all primary files are now spent.

## Source and overlap audit

The [manifest](sources.csv) pins the CSV contents by SHA-256 and identifies exact retrieval URLs. All record numbers below exclude the header. Keep the raw data local. The files lack independent verification of entry time and stopping reasons. No missing RPE is filled. No notes, individual records or per-visit predictions are redistributed.

- [JK, Weight training v1](https://www.kaggle.com/datasets/jollychappies/weight-training/versions/1). The Kaggle author describes personal Strong tracking. Metadata lists Apache 2.0. Read strong.csv records 1–3,989, Date, Exercise Name, Set Order, Weight, Reps and RPE. No explicit weight unit. Use only within-person differences assuming a constant unit. Of 3,767 rated sets, 1,043 were eligible rated first sets. Excluded 93 ambiguous blocks. A [second upload](https://github.com/QJm-1/CPE311---CPE22S3/tree/f25f84a8e5e72b4f91ccca2a119a3cedd324b339/Seatwork%206.1%20Exploratory%20Data%20Analysis%20on%20Your%20Own%20Dataset) had the identical SHA-256 and was excluded.
- [PI, Project Ironman](https://github.com/saumyamishra654/project-ironman/tree/78c90a1ac510d731d3ff2dff535a1d999bdfad39/training). A training project including a Hevy export. Only hevy-export.csv records 1–1,530 used. Read start_time, exercise_title, set_index, set_type, weight_kg, reps and rpe. Only 94 ratings and 45 eligible rated first sets. Two titles furnished forecasts. The surrounding plan cannot establish the intended effort of a particular archived set.
- [HF, Hevy Flow](https://github.com/ahmed-abdelwahed1/hevy-flow/tree/bb2eecea5c630be47b3cac1e827fe97429c71f1b/data). The project identifies workouts.csv as a data source. Records 1–2,628, same Hevy columns as PI. 2,177 ratings, 605 eligible rated first sets. No marked warm-ups.
- [TV, Training Log Visualizer](https://github.com/sosarivero/traininglog_visualizer/tree/94a761d94aab3a95cab6f43780f631803aac9af0/sample_data). Strong example strong_app_export.csv records 1–3,972, same fields as JK plus Weight Unit. Require kg for nonempty weights. 672 ratings, 135 eligible rated first sets. No repository licence identified for PI, HF or TV.

Strong uses second-resolution Date and one-based order with no explicit warm-up flag here. Hevy uses minute-resolution start_time and zero-based indices. Group by exact trimmed title and workout clock. Reject repeated or incomplete order, then take the first non-warm-up. Require positive load and positive integer reps. Do not replace an invalid or unrated first set with a later one. Short repeats require adjacent blocks with the same load and at most 72 hours elapsed. An invalid or skipped intervening block breaks adjacency.

The [overlap check](../../../experiments/median_overlap.py) found zero exact matches across 34 new pairwise comparisons (four files against seven previous timestamped logs and six pairs within this batch). It uses case-folded title and local clock minute. Aliases, date shifts and ownership changes can escape detection. The [seven-log source list](https://github.com/Refus24/AI-GYM-ASSISTANT/blob/main/data/SOURCES.md) helped locate JK. Five of its entries duplicated previously used cohorts. Its other Strong source, [StrongAppAnalytics](https://github.com/AlexandrosKyriakakis/StrongAppAnalytics/tree/1e1e371d9d9b4e3adecd0d8a783199f009ef9d4c/Data), had no RPE values in 1,903 rows.

## Reproduce

Use the [original environment](../README.md#reproduce) and review the public source terms before downloading. Run from the repository root. The [internal freeze](plan.sha256) preceded scoring and has no independent timestamp.

```sh
set -e
D=artifacts/local/fresh/next
mkdir -p "$D"
tail -n +2 docs/median/extension/sources.csv | while IFS=, read -r id group clock weight sha url; do
  if [ "$id" = jk ]; then
    curl -fsSL "$url" -o "$D/jk.zip"
    unzip -p "$D/jk.zip" strong.csv > "$D/jk.csv"
  else
    curl -fsSL "$url" -o "$D/$id.csv"
  fi
done
shasum -a 256 -c docs/median/extension/plan.sha256
python -m experiments.median --extension "$D" "$D/check"
for file in "$D"/check/*.csv; do cmp "$file" "docs/median/extension/${file##*/}"; done
python -m unittest tests.test_median
node --test experiments/median.test.mjs
```

With the [previous archives and files](../README.md#reproduce) restored, run `python -m experiments.median_overlap artifacts/local/fresh artifacts/local/replication2 --extension "$D"`. The previous and new aggregate files reproduced byte for byte locally. A separate local calculation using Python's statistics.median confirmed the counts and both models' mean absolute errors across all 48 per-file rows, including empty strata.
