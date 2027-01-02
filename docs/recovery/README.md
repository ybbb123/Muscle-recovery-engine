# How recovered is this muscle now?

For each muscle worked in the last week, the app gives the likely strength now as a share of normal, a range, and a chance of being ready. All three come from published studies of maximal strength. Rules were [fixed before scoring](protocol.md), with [three changes afterwards](#what-changed-after-the-plan).

**Update.** [A later check on new people](../recovery-check/README.md) found the chance too cautious after usual training, so it is now [90% from the next day on](#what-changed-after-the-plan). It also found the chance unreliable after unfamiliar work. That part is unchanged.

| Hours after | Used to the work: recovered (range) | Chance ready | Not used to it: recovered (range) | Chance ready |
|---:|---|---:|---|---:|
| 0 | 92% (79 to 101) | 58% | 73% (54 to 90) | 10% |
| 24 | 96% (85 to 103) | 90% | 78% (50 to 98) | 24% |
| 48 | 99% (84 to 105) | 90% | 80% (55 to 97) | 28% |
| 72 | 101% (87 to 105) | 90% | 89% (63 to 103) | 44% |
| 168 | Held at 72 h | 90% | 94% (80 to 106) | 78% |

**Recovered** is the middle forecast. **The range** is meant to hold 80% of people. **Ready** means strength of at least 90% of normal. That line is a choice, not a biological limit. None of this measures injury risk.

[Forecasts](forecasts.csv) · [Scores and intervals](contrasts.csv) · [Each file](files.csv) · [Stated against actual](calibration.csv) · [Group averages](groups.csv) · [Code](../../experiments/recovery.mjs) · [App module](../../prototype/static/recovery.js)

## Did it work on people it had not seen?

These scores are for the curves alone, before the third change below.

Eight files, 182 people, each file left out in turn and forecast from the rest at 24 to 72 hours.

| Test | Planned version | Version in the app |
|---|---:|---:|
| Range holds the result, aim 80% | 81% | 82% |
| Chance against "the same chance for everybody" | Better | Better |
| Chance against "everybody is ready" | Better | Better |

Both versions **pass the planned test**. All four comparisons have intervals that exclude zero.

**What the pass does not show.** The gain comes from telling familiar work from unfamiliar work. For usual training alone:

- **Time since training adds little.** One fixed chance for everybody, or calling everybody ready, scored better than the curve.
- **The chance errs low.** At 24 hours it said 73% on average and 89% were ready. At 48 hours it said 74% and 97% were ready.

For unfamiliar or damaging work the chance was slightly high, for example 27% stated and 20% ready at 24 hours. One file of drop jumps had nobody ready at 24 hours.

## What changed after the plan

All three changes were made after seeing the scores. [The later check](../recovery-check/README.md#the-two-changes-made-after-seeing-scores) tested the first two: the first held up for usual training only, and the second is still untested.

1. **Each person counts equally, not each study.** In the plan, one group of eight women who recovered slowly counted half as much as a whole file of 42 people. At 24 hours the planned version said 65% for usual training when 89% were ready. The new weighting was closer for both kinds of training.
2. **A point at seven days** after unfamiliar work, from two files with 23 people. Each was forecast from the other: 80% stated, 80% ready. This lets the app say something between three and seven days.
3. **One chance after usual training: 90% from 24 hours on.** In five files with 119 people, 90% of people were ready after a day, 98% after two days and 99% after three ([numbers](../recovery-check/steady.csv)). We use the first-day figure throughout, which stays on the cautious side. Its error was lower than the curve's by 0.015 (95% interval 0.008 to 0.022), and lower in four of the five files. The 90% was chosen from these same files, so it needs new data to confirm. The strength estimate and its range did not change.

## How the app uses it

See [the trainability decision and independent check](../trainability/README.md). In the [leg press study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11061633/), missing individual history led to substantial underconfidence.

- The table above shows the chance of meeting the target. The app now displays the more probable answer and confidence in that answer. If the chance is 24%, it shows No with 76% confidence. An exact tie shows Even odds. No first-day waiting rule applies. Estimates between 0 and 24 hours are interpolations.
- Prior work for the same muscle and side within four weeks counts as familiar. A longer recorded gap counts as unfamiliar. Without an earlier record, the two original curves are mixed equally. An unrelated muscle no longer establishes a gap.
- The least likely session in the last seven days determines the forecast. The outlook recomputes the limiting session at each future hour. Helper muscles still count as fully trained. No validated adjustment exists here for sets, load or effort.
- The interface preserves estimates above 100% and the uncertainty range. The training-history preview changes only the outlook. The measured endpoint is strength, and the mapping to individual regions is indirect.

## Limits

- **90% is too high after very hard work.** Strength was still 15% down two days after [ten sets of ten](https://pmc.ncbi.nlm.nih.gov/articles/PMC6315902/), and 10% down two days after [heavy bench press in elite Paralympic lifters](https://pmc.ncbi.nlm.nih.gov/articles/PMC11765490/). The app does not adjust for this.
- **These are odds for people in studies, not a measurement of a muscle.** Soreness, sleep, illness and pain are not included.
- **Women may need longer.** In [one small study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6206044/), eight women were still 24% down after 48 hours, outside the range shown. [Later files](../recovery-check/README.md#what-changes-recovery) with 42 women found no clear difference from men. The app does not ask for sex.
- The unfamiliar studies mostly used exercise designed to cause damage. An ordinary return to training may recover faster, as [one study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10286608/) found.
- The 72-hour value after usual training rests on one file of 42 people and one study of 19.
- Most tests covered the chest, thighs and elbow flexors. Other muscles are assumed to behave the same.
- Normal day-to-day variation is part of the spread, so a fully rested person also gets less than 100%.

## Reproduce

```sh
python -m pip install ".[replication]"
python -m experiments.people artifacts/local/pooled
node experiments/recovery.mjs docs/recovery artifacts/local/pooled
node --test prototype/recovery.test.mjs
```

This rewrites the app's [curves](../../prototype/static/recovery-curves.js). Rows about people stay in the git-ignored folder.
