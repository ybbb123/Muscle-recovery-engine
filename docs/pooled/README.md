# How accurate can the engine get from published studies?

About 2,700 open papers were screened. The usable ones give 18 studies of sets to failure from 13 labs, four files with real people's sets, and eight files with real people's strength on the days after training. Test rules were [fixed first](protocol.md).

**Update, 1 January 2027:** a [second sweep](../wider/README.md) confirmed the blend on new people. It did not confirm the engine's lead over the average drop for new groups.

| Question | Answer |
|---|---|
| Forecast later sets for a **group the engine has never seen**, from set 1 and the rest time | **Passed.** Off by 1.1 reps, or 8.5% of set 1. The average drop is off by 1.8 reps, or 12.4% |
| Same, on the 12 newly found studies alone | Off by 1.0 reps, against 1.7 |
| Forecast a **real person's** next set in their first session | **Failed.** The average drop did better by 0.7 reps |
| Forecast a real person's next set once they have history | **Passed.** Blending the model with their usual drop cut the error from 1.62 to 1.44 reps |
| Strength on the days after **unfamiliar or damaging** exercise | **Predictable.** Error falls by about 7 to 8 points |
| Strength on the days after **usual** training | **Not shown.** People are back within about 1 to 5% after a day, close to measurement noise |

The app uses the next-set results, as [described below](#in-the-app). The same recovery files now drive its [recovery forecast](../recovery/README.md).

[Study averages](sets.csv) · [Scores by study](new-lifter.csv) · [Totals](new-lifter-summary.csv) · [Differences with intervals](contrasts.csv) · [People](people.csv) · [Fitted rates](rates.csv) · [Repeat tests](repeats.csv) · [Recovery](recovery.csv) · [Error ranges](ranges.csv) · [Code](../../experiments/pooled.mjs)

## Later sets, no history

Each lab was left out in turn and forecast from the others.

| Rule | Error, % of set 1 | Error, reps |
|---|---:|---:|
| Repeat set 1 | 41.8 | 6.9 |
| Published 3CC-r rates | 25.1 | 4.5 |
| Average share of set 1 kept | 12.4 | 1.8 |
| Model, one set of rates | 11.9 | 1.9 |
| **Model, upper and lower body rates** | **8.5** | **1.1** |

The main model beat the average share by 3.9 points (95% interval 1.1 to 7.3) and the published rates by 16.6 (7.6 to 22.9). Upper body lifts lose more reps between sets than lower body lifts, which is why separate rates help.

This replaces the failed first test in [the rest study](../rest/README.md), which learned from one paper. The published rates looked best there partly because Senna and Miranda, two of its five test studies, saw unusually small drops. The model still misses badly on three studies where reps fell unusually little: Senna 2009, Miranda 2009 and Gepfert 2021, off by 20 to 26%.

## Real people

Average error in reps on the next set.

| File | People | Repeat last set | Average drop | Usual drop (app) | Model fitted to the person | **Blend** |
|---|---:|---:|---:|---:|---:|---:|
| Bench and leg press, 1 min rest, first session | 18 | 1.44 | **1.04** | | | |
| Bench press, 5 min rest | 11 | 1.89 | **1.33** | | | |
| Bench press, 5 min rest | 12 | 5.92 | **1.41** | | | |
| Bench and leg press, 5+ min rest, first session | 29 | **2.41** | 3.03 | | | |
| Bench and leg press, 1 min rest, later sessions | 18 | 1.56 | **1.00** | 1.28 | 1.62 | 1.17 |
| Bench and leg press, 5+ min rest, later sessions | 27 | 1.93 | 2.86 | 1.96 | 1.81 | **1.71** |

The blend beat the app's rule by 0.18 reps (0.10 to 0.27). No single rule won everywhere. The average drop does well at short rests and badly at long ones.

**Why the first-session test failed.** The model trusted set 1 completely, and one person's set 1 is noisy. An exploratory version that re-estimates the person's strength after every set closed most of the gap (0.08 reps worse than the average drop, interval −0.05 to 0.20). It was chosen after seeing the failure, so it needs new data to confirm.

## In the app

The app forecasts a next set this way only when it matches the tests: presses, squats and knee extensions, every set to failure, no supersets, weight logged as total, per hand or machine, and load changes of up to a fifth. Everything else keeps the [earlier rule](../session/README.md).

| What the lifter has logged | Forecast |
|---|---|
| Never done this set number before | Last set times the average share kept in studies, up to set 6 |
| Done it before, with rests of 30 seconds to 5 minutes | The blend |
| Done it before, without rests | Usual drop. From six workouts, the earlier rule |

The test above runs the app's own code for the usual drop and the personal model, and gives the same results as before.

**Error ranges.** The app shows the range that held 80% of misses in these tests, with each file counting equally. This was worked out after seeing the scores. The last column takes the range from the other files only.

| Rule | Range, reps | File | Inside the range | Range from other files |
|---|---:|---|---:|---:|
| Average drop, first session | ±2.6 | Bench and leg press, 1 min | 99% | 99% |
| | | Bench, 5 min, 11 people | 98% | 100% |
| | | Bench, 5 min, 12 people | 96% | 96% |
| | | Bench and leg press, 5+ min | **71%** | **59%** |
| Usual drop | ±2.7 | Bench and leg press, 1 min | 95% | 97% |
| | | Bench and leg press, 5+ min | 85% | 79% |
| Blend | ±2.4 | Bench and leg press, 1 min | 96% | 97% |
| | | Bench and leg press, 5+ min | 88% | 82% |

So first-session ranges are too narrow for some lifters who rest five minutes or more. Real people were tested only on bench and leg press. Squats and knee extensions come from study averages, and other variations of these lifts are assumed to behave the same.

## The ceiling

The same person repeating the same set on another day does not get the same reps. That puts a floor under any forecast of a single set, however good the engine.

| Test | People | Smallest average error possible |
|---|---:|---:|
| Bench at 90% of max | 9 | 0.4 reps |
| Bench at 80% | 9 | 0.7 reps |
| Bench at 80%, second study | 18 | 1.2 reps |
| Bench at 70% | 9 | 1.1 reps |
| Leg press at 80% | 18 | 2.1 reps |

So **about one rep is a realistic target for a typical set**, less for heavy sets and more for light or leg press sets. The estimate assumes normal day-to-day spread and comes from few people. Only repeats at the same load count.

## Recovery between days

Average error in points of strength, for studies the rule had not seen.

| Training | Fully recovered | Average curve of other studies | Fades from the person's own drop |
|---|---:|---:|---:|
| Unfamiliar or damaging | baseline | **8.0 better** (5.7 to 10.4), 4 of 5 studies | **6.9 better** (4.4 to 9.5), 3 of 3 |
| Usual training | baseline | 0.0 (−0.2 to 0.3) | 0.2 better (−0.6 to 1.1), 2 of 2 |

- **Unfamiliar or damaging exercise:** strength is typically 10 to 40% down after a day and 10 to 20% down after three. Measuring strength right after the session helps predict the rest. This met the planned bar.
- **Usual training:** the average is 1 to 5% down after a day and roughly normal after two. The fading curve met the bar on paper, but only two studies could test it and the interval includes zero. Treat it as not shown.
- **An exception worth knowing.** In [44 trained men](https://pmc.ncbi.nlm.nih.gov/articles/PMC13140689/) who took four sets to failure every 48 hours, first-set reps fell by 7% on bench and 15% on squat by the second session. Repeated hard sessions can add up even when one session does not. This is one study's average and was not scored.

Part of the benefit from the person's own drop may be a noisy baseline, which affects every later comparison the same way.

## Limits

- Study averages are smoother than people. The 1.1 rep result is for groups.
- In the ischemia file, two of 13 people exactly repeat others, so 11 were used.
- Five of the 18 studies were already used in the earlier rest test, and one was its fitting study.
- Most participants were young men. Bench press dominates.
- Every set was meant to go to failure. Sets stopped early need a good estimate of reps in reserve.
- The slow recovery rate is again at the fastest value allowed, so its true value is unknown.
- Search found only open papers whose tables or files could be read. Studies with figures only, and some behind blocked sites, are missing.
- The nitrate study's data file states no licence, so its rows are used locally and never shared.

## Sources

Study averages: [Lopes 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4096096/), [Martin 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5615454/), [Krzysztofik 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7177703/), [Krzysztofik 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8295374/), [Gepfert 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8670800/), [Chycki 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11242161/), [Heredia-Elvar 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9220145/), [Hornikel 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9959773/), [Janicijevic 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11235847/), [Martins 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11326731/), [Tsoukos 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11057609/), [Williams 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12736795/), and six in [the rest study](../rest/README.md). Files with people are linked in the [plan](protocol.md) and pinned in [files.tsv](files.tsv).

## Reproduce

```sh
python -m pip install ".[replication]"
python -m experiments.people artifacts/local/pooled
node experiments/pooled.mjs docs/pooled artifacts/local/pooled
node --test experiments/pooled.test.mjs
```

The second command downloads about 1 MB from the publishers and stops if any file has changed. Rows about people stay in the git-ignored folder.
