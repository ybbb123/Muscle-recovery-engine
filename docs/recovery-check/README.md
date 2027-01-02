# Does "Recovery now" hold on new people?

A third search added 4,549 open papers to the 7,712 already screened. It gave five files with 108 people new to the forecast, one file of 31 people who did not train, and averages from 15 more group studies. The [forecast in the app](../recovery/README.md) was tested on them unchanged. The [plan](protocol.md) was fixed before scoring, with [one correction](#correction) afterwards.

**Short answer.** After usual training the forecast is too cautious: nearly everyone was ready within a day. After unfamiliar work its range is about right on average, but the chance is unreliable, because recovery depended on what the session was. No study here supports adjusting the forecast for sex or soreness.

## Scores

| | Usual training | Unfamiliar work |
|---|---:|---:|
| New files, people | 2, 24 | 2, 65 |
| Range holds the result, aim 70 to 90% | 91% | 75% |
| Chance stated, on average | 81% | 28% |
| Actually ready | 98% | 55% |
| Result | **Fails, too cautious** | **Range passes, chance fails** |

The plan allowed a gap of 10 points between the chance stated and the share ready.

[Tests](tests.csv) · [Each file](files.csv) · [Each hour](hours.csv) · [Group averages](averages.csv) · [By muscle](muscles.csv) · [Tests 5 to 9](more.csv) · [Adding the studies](refit-summary.csv), [by file](refit.csv) · [Code](../../experiments/recovery_check.mjs)

## After usual training

- **One fixed chance beat the curve.** About 91% ready, the share in the first studies, had a lower error than the curve. "Everybody is ready" did too. The first studies showed the same, so this is now seen in both.
- **Group averages agree.** The range held 14 of 15 averages from seven studies. The exception is [11 elite Paralympic lifters](https://pmc.ncbi.nlm.nih.gov/articles/PMC11765490/), 25% down a day after 5x5 heavy bench press and 10% down after two days.
- **The chance can never reach 100%.** In 31 adults who [did not train at all](https://doi.org/10.1371/journal.pone.0212870), 97% counted as ready after a day and 94% after two. The test itself moves that much.
- **Very high volume is different.** Ten men who lifted 3 to 4 times a week were still 15% down two days after [ten sets of ten knee extensions](https://pmc.ncbi.nlm.nih.gov/articles/PMC6315902/).
- **A hard week mostly cleared in a day.** After [11 sessions in 6 days](https://doi.org/10.3389/fphys.2019.00582), 92% of results from 19 lifters were ready the next day. The squat was slowest, with 74% ready.

## After unfamiliar work

The app has one curve for all of it. The new studies split:

| Session | People | Strength at 48 h |
|---|---:|---:|
| [Six hard sets of knee extension](https://doi.org/10.3390/ijerph23070887) | 48 | 98% |
| Lowering reps only, or jumps, thighs: 5 studies | 98 | 65 to 87% |
| 50 lowering reps, biceps: 3 studies | 63 | 39 to 76% |

Ordinary sets recovered much faster than the forecast. Biceps after lowering reps recovered much slower, and the range missed 7 of 12 averages. Every biceps study used lowering reps, so these studies cannot separate the muscle from the session.

## What changes recovery?

| Question | Finding | How sure |
|---|---|---|
| Women or men? | Women 1.5 points lower at 24 h (95% interval -5.0 to 1.7), three files, 42 women and 62 men. Three more groups of trained women averaged 94 to 96% at 24 h | No clear difference. The earlier [eight women](https://pmc.ncbi.nlm.nih.gov/articles/PMC6206044/) at 75% look like an exception |
| Stopping later in a set? | Stopping at a 40% loss of speed left strength 3.6 points lower at 24 h than stopping at 20% (-6.7 to -0.6), 37 people | Likely small. The first session alone was unclear. The later groups also did more reps |
| Soreness? | Weak link with strength: correlations of -0.04, -0.21 and -0.18 at 24, 48 and 72 h, intervals all include zero. A [larger study](https://doi.org/10.3390/healthcare10010096) found -0.36 to -0.46 at 48 h | Not a stand-in for strength |
| Short sleep? | Two small crossover trials, [10 men without sleep for 48 h](https://pubmed.ncbi.nlm.nih.gov/31469710/) and [16 men with half their sleep](https://data.mendeley.com/datasets/2pgh64rjk3), found no slower return of strength | Read from summaries only. Sleep loss can still make lifting [slower and harder](https://pubmed.ncbi.nlm.nih.gov/36136596/) |

## The two changes made after seeing scores

1. **Counting people equally** beat counting studies equally on the new usual files, so it is **confirmed there**. On the new unfamiliar files it was slightly worse, so it is **not confirmed there**.
2. **The seven-day point** is still unconfirmed. No new file reached seven days.

## Should the app change?

**Adding these studies to the curves is not recommended** under the planned rule. Error fell slightly for usual training, from 0.095 to 0.084. It rose slightly for unfamiliar work, from 0.237 to 0.241, and the range moved further from 80%.

Two changes look worthwhile. The first has [since been made](../recovery/README.md#what-changed-after-the-plan):

1. After usual training, show one fixed chance of about 90% from 24 hours on, instead of a curve that climbs from 77 to 88%. This would need a lower figure for very high volume, which the studies do not settle.
2. After unfamiliar work, separate ordinary sets from lowering-only work. One file is too little to fit the first, so this needs more data.

## Correction

The plan first listed the velocity file as new. It is the "loss" file the forecast was already built on, found after the first scoring. It was removed from the forecast tests and the scores were rerun. Before the fix, usual training showed 90% in range, 80% stated and 92% ready, so the conclusion is the same. The file still serves the questions about sex and stopping later, which do not score the forecast.

## Limits

- Only 24 new people after usual training have their own results, all tested on squats or a mid-thigh pull. The 72-hour figure rests on 16 of them.
- The cooling file is 39 women and 9 men whose strength tests moved a lot from day to day.
- The squat and cooling files include treated people. The authors of the squat study reported a small gain from cannabidiol at 72 hours. The cooling study found no effect on strength.
- Group studies give averages, so they cannot show how many people were ready.
- No new study covers back, shoulders, calves or triceps. Hamstrings have one.
- None of this measures injury risk.

## Reproduce

```sh
python -m pip install ".[replication]"   # also needs pdftotext, from Poppler
python -m experiments.people artifacts/local/pooled
python -m experiments.recovery_check artifacts/local/recovery-check
node experiments/recovery_check.mjs docs/recovery-check artifacts/local/recovery-check artifacts/local/pooled
```

Rows about people stay in the git-ignored folder.
