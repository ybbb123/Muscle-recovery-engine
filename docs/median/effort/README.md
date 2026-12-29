# Could default effort ratings change the winner?

**Keep v2.** On one additional public log, both rules missed by 1.165 reps on average across 260 forecasts after the constant-rating period. The full-history median saved seven total reps of absolute error on repeats and lost seven on load changes. The one-nearest-load control did better than either on this sample. No comparison here can establish a reliable gain across people.

[Internal protocol](protocol.md) · [Source](sources.csv) · [Frozen hashes](plan.sha256) · [Eligibility](flow.csv) · [Errors and biases](scores.csv) · [Gap control](timing.csv)

## Why this is exploratory

The [published visualisation](https://github.com/s-mis/hevy-data-visualisation/blob/67237a97a0b47b7d09a0fc70c5c59bd96d395393/index.html) calls the measure RPE. Its preprocessed CSV has 3,228 rows, 165 workout starts and 711 exercise blocks. Use records 1–3,228 after the header, the unnamed sequential row index, exercise_title, start_time, weight_kg, reps and rpe. Group by trimmed title and local start to the minute. The first listed row is a proxy. Set order, warm-ups, stopping instructions, actual inter-set rest, age, sex and training experience are unverified. Treat the file as one presumed lifter. No repository licence was identified. Keep raw downloads local.

All **924 of 924** sets from November 2022 through February 2023 show RPE 8. From March through October 2023, 675 of 2,304 show 8. This looks consistent with a possible default, but the processing is undocumented. Excluding 8 can also remove genuine results. There is no way to certify the remaining values as originally entered. No RPE enters the point prediction.

None of the 711 case-folded title and workout-minute keys matched the 11 earlier public logs. This cannot detect time shifts, aliases or all shared ownership. A [different candidate](https://github.com/aouattara-510/DSC650-T301_2265_1/blob/92d0020b820782d80508975d063ed4496203336a/cleaned_workouts.csv) matched the earlier [failure log](../../replication/README.md) on all 128 keys. We excluded it before scoring. This audit adds **zero confirmed lifters** to the primary [comparison](../protocol.md).

## Which history counts?

Mean absolute error in reps. Lower is better. Start each exercise after six eligible earlier observations. V2 repeats the last result at unchanged weight. Otherwise it takes median reps at the three closest loads in the last six visits. The challenger searches all prior visits for the three closest loads even at unchanged weight. Both know the current load and update only after scoring.

| Sample | Forecasts | v2 | Full history, closest three | Nearest one | Median of all reps |
|---|---:|---:|---:|---:|---:|
| March onwards | 260 | 1.165 | 1.165 | 1.135 | 1.338 |
| March onwards, in prior load range | 210 | 0.857 | 0.829 | 0.757 | 0.995 |
| Exclude every 8 | 114 | 0.772 | 0.728 | 0.737 | 0.890 |
| Same targets, restore 8s in earlier history | 114 | 0.737 | 0.763 | 0.746 | 0.882 |
| Complete archive including early months | 409 | 1.296 | 1.443 | 1.509 | 1.700 |

Of 504 first listed sets from March onwards, 313 had a value other than 8. For the 114 targets with enough non-8 history, restoring 8s flipped the winner. It also expanded the number inside the previous load range from 99 to 105. A **post-hoc** check on the same 99 supported targets in both histories found a smaller change. The full-history advantage shrank from 0.071 to 0.010 reps. In the score file the two common rows pair these targets. Each history defines its own preceding visit for same-load and short-gap breakdowns.

There were only ten adjacent unchanged-load opportunities within 72 hours in the March onwards sample. Both rules missed by 1.000 rep on average. The nearest-one advantage over v2 across supported loads comes from changed loads. It warrants independent replication before any switch.

## Does time correct the errors?

After six previous v2 errors per exercise we tested a personal linear correction using log hours since the previous recorded visit. We fit on all earlier residuals and evaluated on supported weights. For the shuffle control we repeatedly reassigned training gaps to earlier outcomes while leaving the forecast gap intact, then averaged the 200 absolute errors per target.

| Same 110 targets across 13 exercises | Mean absolute error in reps |
|---|---:|
| v2 | 0.718 |
| Full history, closest three | 0.782 |
| Correct average error only | 1.134 |
| Correct average error and use elapsed time | 1.403 |
| Correct average error and use shuffled training gaps | 1.463 |

Real gaps beat the shuffle but lost to both the unadjusted and mean-only references. This particular timing adjustment fails. The mismatch between fitting on all loads and scoring in range could affect calibration. Training schedules and load choices can confound timing. No inference about muscle recovery follows. One archive cannot support a between-lifter uncertainty estimate. This file is now spent.

## Reproduce

Use the [replication environment](../README.md#reproduce) and restore the [earlier logs](../extension/README.md#reproduce), including the five archives under `artifacts/local/replication2`. Review source terms first. Run from this experiment revision. The [freeze](https://github.com/ybbb123/Muscle-recovery-engine/commit/e95077e) preceded scoring internally and has no independent timestamp.

```sh
set -e
D=artifacts/local/fresh
curl -fsSL "$(tail -1 docs/median/effort/sources.csv | cut -d, -f3)" -o "$D/sm.csv"
shasum -a 256 -c docs/median/effort/plan.sha256
python -m experiments.effort "$D" "$D/effort-check"
for f in "$D"/effort-check/*.csv; do cmp "$f" "docs/median/effort/${f##*/}"; done
python -m unittest tests.test_effort
node --test experiments/effort.test.mjs
```

The replay checks the source hash and earlier archive overlaps before scoring. The CSV outputs reproduced byte for byte locally. An independent calculation with Python medians and a two-parameter ridge solve agreed on the eight planned overall v2 and challenger errors and the four non-shuffled timing errors.
