# How recovered is this muscle now?

For each muscle worked in the last week, the app gives the likely strength now as a share of normal, a range, and a chance of being ready. All three come from published studies of maximal strength. Rules were [fixed before scoring](protocol.md), with [two changes afterwards](#what-changed-after-the-plan).

**Update.** [A later check on new people](../recovery-check/README.md) found the chance too cautious after usual training and unreliable after unfamiliar work. The app is unchanged.

| Hours after | Used to the work: recovered (range) | Chance ready | Not used to it: recovered (range) | Chance ready |
|---:|---|---:|---|---:|
| 0 | 92% (79 to 101) | 58% | 73% (54 to 90) | 10% |
| 24 | 96% (85 to 103) | 77% | 78% (50 to 98) | 24% |
| 48 | 99% (84 to 105) | 83% | 80% (55 to 97) | 28% |
| 72 | 101% (87 to 105) | 88% | 89% (63 to 103) | 44% |
| 168 | Held at 72 h | 88% | 94% (80 to 106) | 78% |

**Recovered** is the middle forecast. **The range** is meant to hold 80% of people. **Ready** means strength of at least 90% of normal. That line is a choice, not a biological limit. None of this measures injury risk.

[Forecasts](forecasts.csv) · [Scores and intervals](contrasts.csv) · [Each file](files.csv) · [Stated against actual](calibration.csv) · [Group averages](groups.csv) · [Code](../../experiments/recovery.mjs) · [App module](../../prototype/static/recovery.js)

## Did it work on people it had not seen?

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

Both changes were made after seeing the scores, so they need new data to confirm.

1. **Each person counts equally, not each study.** In the plan, one group of eight women who recovered slowly counted half as much as a whole file of 42 people. At 24 hours the planned version said 65% for usual training when 89% were ready. The new weighting was closer for both kinds of training.
2. **A point at seven days** after unfamiliar work, from two files with 23 people. Each was forecast from the other: 80% stated, 80% ready. This lets the app say something between three and seven days.

## How the app uses it

- **Used to the work** means the muscle was trained in the four weeks before the session. If the journal goes back four weeks without that muscle, the unfamiliar studies apply. If the journal is too short to tell, the two are mixed half and half. Four weeks is an assumption.
- **Nothing is called ready within a day.** Only hours 0 and 24 were measured, so the line between them is untested.
- **Several sessions in a week:** the least ready one counts. Effects are not added up, although [one study](../pooled/README.md#recovery-between-days) suggests repeated hard sessions can add up.
- **Helper muscles** count as fully trained, which errs on the cautious side.
- **Sets, load and effort are not used.** No study here shows how to scale recovery by them.
- The app rounds the chance to the nearest 5% and never shows more than 100% recovered.

| Chance ready | Shown as |
|---|---|
| Under 50%, or under 24 hours | Recovering |
| 50 to 75% | Partly ready |
| 75% or more | Likely ready |

## Limits

- **These are odds for people in studies, not a measurement of a muscle.** Soreness, sleep, illness and pain are not included.
- **Women may need longer.** In [one small study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6206044/), eight women were still 24% down after 48 hours, outside the range shown. The app does not ask for sex.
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
