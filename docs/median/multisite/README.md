# Do longer histories or elapsed days improve rep forecasts?

**Keep v2.** Across 5,472 forecasts for 275 previously unscored participants at 14 sites, v2 had the lowest mean absolute error among the simple rules. The full-history rule helped 106 people, tied for 44 and increased error for 125. A load-and-visit regression was slightly better on average, with uncertain improvement. Adding the number of days since the same exercise increased its error.

[Locked protocol](protocol.md) · [Hashes](plan.sha256) · [Selection counts](flow.csv) · [All comparisons](comparisons.csv) · [Timing controls](timing.csv)

## What the study measured

David Gschneidner, Luke Carlson, James Steele and James Fisher, [The effects of lengthened-partial range of motion resistance training of the limbs on arm and thigh muscle cross-sectional area](https://doi.org/10.51224/SRXIV.485). The locked protocol omitted Fisher from the author list. This corrects the credit without changing that record. The [source repository](https://github.com/jamessteeleii/lenthened_partial_trial/tree/c99aead5211ec66613b0ba401d2609d3def8aa8a) is licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). This is an independent noncommercial research analysis. The source licence remains separate from the engine. No source observations or fitted parameters are included.

The [methods](https://github.com/jamessteeleii/lenthened_partial_trial/blob/c99aead5211ec66613b0ba401d2609d3def8aa8a/pre_print/pre_print.qmd) describe experienced Discover Strength clients in the USA, supervised twice a week over 12 weeks. The researchers used StrengthPortal to record single sets on chest press, leg press and pulldown machines. The exact exercise includes distinctions such as seat position. We used recorded reps and kg at each exercise day, ignoring estimated 1RM. The study asked participants to reach momentary failure. **No set-level RIR, RPE or clock time is available.** We cannot verify achieved effort, how the load was selected or what happened between exposures. The outcome is completed reps conditional on knowing today's weight. This is a separate test from the [timestamped logs](../README.md).

Of 13,248 rows, 257 lacked identity or site, 408 more fell outside days 0–84, 124 were in ambiguous same-day cells and 334 had unusable load or rep counts, including fractional reps. Of 12,125 eligible observations, 6,653 established initial histories and 5,472 were scored in 1,049 participant-exercise series. The file has 289 identified participants. Four have conflicting condition labels. Excluding those four leaves the primary difference almost unchanged at +0.035 reps. The groups were never model inputs.

## Every rule saw the same targets

Mean absolute error in reps, averaging first within each participant. Lower is better. Differences are challenger minus v2. Intervals resample whole participants. The separate site analysis gives each training site equal weight.

| Rule | Error | Difference | 95% interval |
|---|---:|---:|---:|
| v2 | 1.168 | — | — |
| Median of three closest loads across full history | 1.204 | +0.036 | +0.010 to +0.062 |
| Median of all earlier results | 1.256 | +0.088 | +0.053 to +0.125 |
| Nearest load | 1.250 | +0.082 | +0.055 to +0.109 |
| Last result | 1.270 | +0.102 | +0.071 to +0.134 |
| Median of last three | 1.202 | +0.034 | +0.006 to +0.064 |
| Frozen first-six median | 1.400 | +0.232 | +0.183 to +0.282 |
| Exponential average | 1.186 | +0.018 | −0.011 to +0.048 |
| Personal regression on log kg and visit number | 1.144 | −0.024 | −0.051 to +0.004 |

The primary comparison favoured v2 on mean error, with less certainty across sites (difference +0.030, 95% interval −0.024 to +0.084). The sign test on people gave p = 0.236. The interval for the mean and the sign test measure different things. With unchanged weights, full history increased error by 0.040 reps. With changed weights, it reduced error by 0.016, with 215 of 272 people tied. Restricting to loads supported by the app gave a difference of +0.030. Secondary comparisons are descriptive. The regression helped 147 of 275 people and missed the 0.05-rep threshold. These results do not establish general superiority of v2.

## Does timing matter beyond progression?

With six earlier known gaps there were 4,478 matched forecasts for 270 people. Regression on load and visit number averaged 1.140 reps of error. Adding log days raised this to 1.165, an increase of 0.026 (95% interval +0.015 to +0.037). The increase also appeared across sites (+0.020, +0.002 to +0.037).

The timing model beat displaced gaps by 0.009 reps on average (difference −0.009, −0.022 to +0.003). The site-weighted comparison favoured real gaps (−0.018, −0.037 to −0.003), but removing the feature did better still. A flexible model can lose to a simpler one even when its extra input carries information. This test cannot rule out physiological recovery or tell us the effect of changing rest.

## Search for timestamped effort data

A [public training journal](https://github.com/jonfk/training-log/tree/397f76463c88a8ad1f38b2ba942ee6d1f3aacddc) has times in 278 workout files, but only nine contain structured RPE. Ratings can span blocks of sets. No exercise supplied six earlier rated first sets and a rated target. The [STMr training example](https://mladenjovanovic.github.io/STMr/reference/strength_training_log.html) has estimated RIR with programme indices and no clock timestamps. Neither entered these tables. No new source in this search met the joint timestamp and effort requirement.

## Reproduce locally

Use Python 3.12 with the project's replication dependencies, NumPy 2.3.5 and Node 24. Review the source terms before obtaining the file. Run from the repository root for noncommercial research.

```sh
set -e
d=artifacts/local/multisite
mkdir -p "$d"
curl -fsSL https://raw.githubusercontent.com/jamessteeleii/lenthened_partial_trial/c99aead5211ec66613b0ba401d2609d3def8aa8a/data/PD_data_strength.csv -o "$d/lp.csv"
shasum -a 256 -c docs/median/multisite/plan.sha256
python -m experiments.multisite "$d/lp.csv" "$d/results"
for file in flow comparisons timing; do
  cmp "$d/results/$file.csv" "docs/median/multisite/$file.csv"
done
```
