# Do recovery ratings help predict first-set reps?

**Keep v2.** Across 950 first-set forecasts from 34 participants, searching the full load history saved 0.025 reps of mean absolute error. The 95% interval ranged from a 0.126-rep benefit to a 0.085-rep loss. Limiting the comparison to loads the app supports reversed the direction. Neither result establishes a reliable difference.

**The biggest improvement came from modelling load and session number.** Adding pre-training perceived recovery, soreness or previous session exertion to that model increased mean error. The load-and-session model itself did poorly on previously tested workout logs. No new prediction rule or recovery adjustment was deployed.

[Internal protocol](protocol.md) · [Input versions](sources.csv) · [Freeze hashes](plan.sha256) · [Counts](flow.csv) · [Frozen comparison](comparison.csv) · [Rating contrasts](ratings.csv) · [Exploratory transfer](exploratory.csv)

## What the curl study can test

The [Remmert et al. preprint](https://doi.org/10.51224/SportRxiv.1108) and [dissertation](https://digitalcommons.fau.edu/etd_general/425/) describe unilateral biceps curls on a Tonal device. The preprint's methods §§2.1–2.5 describe 34 resistance-trained completers, two visits per week for ten weeks, and alternating arms. Each person trained one arm with fixed set volume (FIX) and one with autoregulated volume (AUTO). Both arms trained to momentary failure. Arm order alternated between sessions. First set here means the first working set **for that arm**. We cannot verify that either set was the first work of the workout or that every set reached the prescribed stopping point.

A ten-rep control matters because the starting load was chosen to approximate a ten-repetition maximum. Section 2.5 reports a procedural change between cohorts. The first cohort used average load from the preceding session for subsequent starts. Later cohorts used a prior first-set estimate. This feedback can make load an informative predictor even if physiological recovery is unobserved. Today's recorded load is assumed available before the set.

The [public workbook](https://osf.io/5wprn/files/osfstorage/69c741ebd4441eaa0a56e12d) contains session indices, **no actual clock times**. The scheduled minimum of 48 hours cannot identify individual rest intervals. No hours were assigned. This is a separate test of exercise performance under a common stopping instruction. The results are not evidence for an elapsed-time effect.

## Frozen comparison

Separate histories for every person and limb. Forecast after six usable earlier visits, before updating. V2 repeats the last result on a repeated load and uses median reps from the three nearest loads among the last six visits on a change. The challenger uses the closest three from all prior visits in both cases. Break ties toward newer observations. Include out-of-range loads in the primary test of the rule, then apply the [app's load screen](../support/README.md) separately.

| Curl sets | Forecasts | v2 MAE | Full history MAE | Difference in reps, 95% interval |
|---|---:|---:|---:|---:|
| All | 950 | 1.970 | 1.945 | −0.025 [−0.126, +0.085] |
| Supported load | 761 | 1.944 | 1.959 | +0.015 [−0.085, +0.123] |
| Same weight | 241 | 1.712 | 1.698 | −0.015 [−0.224, +0.198] |
| Changed weight | 709 | 2.033 | 1.999 | −0.034 [−0.148, +0.098] |
| Last five scheduled sessions | 338 | 2.165 | 2.067 | −0.098 [−0.271, +0.071] |
| FIX | 475 | 2.022 | 1.951 | −0.071 [−0.191, +0.064] |
| AUTO | 475 | 1.917 | 1.939 | +0.022 [−0.088, +0.137] |

MAE is mean absolute error. Compute each participant's average over their eligible outcomes, then weight participants equally. Differences are challenger minus reference, computed before rounding. Whole-person percentile bootstrap, 20,000 paired draws with seed 7103. Both arms stay together. The challenger won for 17 participants, tied for three and lost for 14. The two-sided exact sign test excluding ties gave p = 0.720. Signed errors (forecast minus observation) averaged −0.417 for v2 and −0.361 for the challenger. Both criteria in the primary protocol failed. The observed 0.025-rep gain also falls below the [engine plan](../../engine-plan.md) threshold of 0.05 reps. No shuffled-time test is possible without clock times. Secondary groups overlap and their intervals are descriptive.

The nearest single load scored 2.119, the expanding personal median 2.282, the first-six median 2.370, constant ten 2.689 and last result 3.512. The [original comparison](../README.md) favoured a different control in one sparse log. A predictor's ranking can depend strongly on the loading protocol.

## Does knowing how the participant feels add information?

Use a personal regression of reps on log load and session number. Add one rating or all three while matching the baseline's training rows and evaluation targets. Use the [existing ridge implementation](../../../prototype/static/ridge-v1.js) with within-history standardisation, slope penalty six and predictions bounded by the past response range. Require six earlier complete rows of that limb. No test participant contributes parameters to another. These are exploratory contrasts, with no adjustment for multiple comparisons.

| Added input | Scored | Base MAE | With input | Change in reps, 95% interval |
|---|---:|---:|---:|---:|
| Pre-session perceived recovery | 948 | 1.761 | 1.789 | +0.028 [+0.005, +0.053] |
| Pre-session soreness | 950 | 1.760 | 1.814 | +0.054 [+0.026, +0.087] |
| Previous session RPE | 878 | 1.783 | 1.802 | +0.019 [−0.007, +0.044] |
| All three | 876 | 1.785 | 1.901 | +0.117 [+0.062, +0.179] |

Every augmented regression beat v2 on its available cases. The regression without those inputs did better still. Crediting the reported feelings for the improvement over v2 would therefore be misleading. The result applies to this method and study. It cannot establish that subjective recovery is irrelevant.

**Post-hoc check.** Comparing the plain regression directly with v2 across all 950 forecasts gave 1.760 versus 1.970 reps, a reduction of 0.210 [0.134, 0.288]. It won for 27 of 34 people. It also scored 1.778 versus 1.944 within the supported range. We then applied the same regression to the six previously tested timestamped files, using the ordinal of each eligible exercise visit in place of study session. Those are spent data. It lost on five of six rated logs. Its sole win was PI with eight forecasts. It lost on all six when unrated visits were included. This transfer check was added after inspecting the controlled results. The previous v2 counts and errors were reproduced for every log. No weights or thresholds were tuned.

## Separate final-set check

The [bench study](https://doi.org/10.1177/00315125231189098) and [thesis abstract](https://digitalcommons.fau.edu/etd_general/893/) describe nine trained men bench pressing three times per week for six weeks. They reported perceived repetitions remaining during the final set intended to reach failure. Use completed final-set reps only. The [dataset component](https://osf.io/7bkcp/) supplies order and load, without timestamps. No observations were combined with the curl study.

Across 103 final-set forecasts the challenger averaged 1.263 reps versus 1.288 for v2. Difference −0.025 [−0.109, +0.056], four wins, two ties, three losses, sign p = 1.00. All eligible loads changed from the preceding visit. The comparison cannot check the repeated-load branch. At the 78 supported loads, v2 scored 1.105 versus 1.149 for the challenger. These are different outcomes from first sets.

## Extraction and limits

- Curl workbook, version 1. Read `pump` A2:H16321, matching participant, session, limb and condition, selecting only set 1 and using columns F and G for load and reps. Join `session data` A2:M1361 on the same keys. Columns E and F are limb-specific perceived recovery (0–10) and soreness (0–6) at session start. M is post-exercise limb session RPE (0–10), used only from the immediately preceding scheduled session. See the preprint's measurement descriptions. This is distinct from set RPE. No imputation or RIR conversion. Two of 1,360 first-set rows lack load and reps. The remaining 1,358 rows include 408 initial observations. One reported eight-set FIX session has only four recorded rep counts. Set totals are unused. First sets range from 1 to 42 reps, with 21 over 20. We retained them under the frozen rule.
- Bench workbook, version 1. Read `Data Set` A:L, 162 populated subject/week/session keys. Target H (`TREPS`), load J. Two rows lack both fields, two lack load only, one lacks reps only. Of 157 usable visits, 54 initialise the nine histories. Exclude all RIR errors, pretest maxima and column L from predictors. L contains 142 values of 11, which cannot be treated as conventional 0–10 RPE. No assumption about their meaning was needed.
- Treat loads as native numeric units within series. Neither selected load column specifies a unit in its header. Never compare loads between people or devices. Require positive loads and positive integer reps. Neither file establishes individual entry times or allows a reliable identity check across repositories. Both were previously unscored by this project. They are now development data only. No independent participant count across studies is claimed.
- These public OSF files had no explicit redistribution licence identified in the checked metadata. Raw records stay local. The [input hashes](sources.csv) matched OSF metadata. The [analysis plan](protocol.md) was committed before errors were scored, after reviewing the file layouts, study documentation and rating distributions. This internal record has no external timestamp.

## Reproduction

Use Node 24 and the Python replication dependencies. Review the source terms before retrieving files. From the repository root run the following.

```sh
set -e
D=artifacts/local/fresh/research
O=docs/median/controlled
mkdir -p "$D"
tail -n +2 "$O/sources.csv" | while IFS=, read -r id url sha; do
  curl -fsSL "$url" -o "$D/$id.xlsx"
done
# Use the original twin.js snapshot. A concurrent update exported snapshot() for later sets.
git show ce09e72:prototype/static/twin.js > "$D/twin-frozen.js"
sed "s@prototype/static/twin.js@$D/twin-frozen.js@" "$O/plan.sha256" | shasum -a 256 -c -
python -m experiments.controlled "$D" "$D/replay"
for name in comparison flow ratings; do cmp "$D/replay/$name.csv" "$O/$name.csv"; done
python -m unittest tests.test_controlled
node --test experiments/controlled.test.mjs
```

For the exploratory transfer only, restore the [first](../README.md#reproduce) and [second](../extension/README.md#reproduce) timestamped batches. Run `python -m experiments.controlled "$D" "$D/replay" --logs artifacts/local/fresh artifacts/local/fresh/next` and compare `exploratory.csv`. The [extractor](../../../experiments/controlled.py) checks source versions, sheet headers, participant pairing, condition consistency and session keys. The [replay](../../../experiments/controlled.mjs) shares the frozen predictor. An independent local Python implementation using a separate linear solver reproduced both primary errors, both plain-regression errors and the four matched rating comparisons to six decimals.
