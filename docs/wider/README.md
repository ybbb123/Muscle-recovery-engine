# Does wider research make the engine more accurate?

A second search screened 7,712 open papers for what the first 18 studies lacked. It added 11 studies of sets to failure, four of sets stopped early, six of recovery between days, and three files with one row per person. Rules were [fixed before scoring](protocol.md).

| Question | Answer |
|---|---|
| Does the app's blend beat a lifter's usual drop on **new people**? | **Yes, confirmed.** 1.07 reps off against 1.38, on squats with 90 s rest (14 men) |
| Is the average drop still the best first-session forecast? | **Yes.** Re-estimating strength after each set was 0.38 reps worse, so that idea is dropped |
| Does the engine beat the average drop on **new groups**? | **Not confirmed.** 13.9% of set 1 against 14.6%, too close to call |
| Can the engine forecast sets **stopped early**? | **Not reliably.** Repeating the last set is hard to beat |
| Does adding the new studies improve the engine? | **Not shown.** 8.1% against 8.5% on the old labs |
| Recovery after usual training | **Small gain.** About one point of strength. One study found women much slower to recover |

**Nothing in the app changes.** Its two rules for sets to failure held up on new people, and nothing tested here did reliably better.

[Totals](totals.csv) · [Differences with intervals](contrasts.csv) · [Groups](groups.csv) · [People](people.csv) · [Ranges](ranges.csv) · [Stopped early](early-groups.csv) · [Reps left](calls.csv) · [Recovery](recovery.csv) · [Code](../../experiments/wider.mjs)

## Real people, sets to failure

Average error in reps on the next set. Each row is people the engine had never seen.

| File | People | Repeat last set | Average drop | Relearn | Usual drop | **Blend** |
|---|---:|---:|---:|---:|---:|---:|
| Squat, 90 s rest, first session | 14 | 3.79 | **1.94** | 2.58 | | |
| Bench press, 5 min rest, first session | 15 | 1.43 | **1.30** | 1.50 | | |
| Squat, 5 min rest, first session | 15 | 2.13 | **1.80** | 1.85 | | |
| Squat, 90 s rest, later sessions | 14 | 4.00 | 1.81 | 2.71 | 1.38 | **1.07** |

- **The blend beat the usual drop by 0.31 reps** (95% interval 0.15 to 0.46). The first sweep found 0.18 on bench and leg press. This is the first test on people doing squats.
- **Relearn failed its fresh test**, 0.38 reps worse than the average drop (0.16 to 0.60). Averaging the two did not help either.
- **The app's first-session range held up.** It aims for 80% and held 86% of squats at 90 s, 100% of bench and 87% of squats at 5 min. The earlier file with 71% at long rests remains the exception.

## New groups, sets to failure

Error as a percentage of set 1 reps, with everything frozen from the first 18 studies.

| Groups | Studies | Repeat set 1 | Average share | Engine |
|---|---:|---:|---:|---:|
| Labs never seen | 9 | 41.0 | 14.6 | **13.9** |
| Katowice, already seen | 2 | 32.5 | **16.2** | 20.8 |

The engine's lead of 0.7 points has an interval from 6.2 better to 6.4 worse. The first sweep's lead was 3.9 points, so **that result now looks optimistic**.

- **Curls:** three of four rows were forecast well, within 3.5 to 7.4%. In the fourth, reps barely fell and the engine missed by 34%. Curls lose slightly more reps than bench press in the same men.
- **Women keep more reps.** In one bench study both sexes did 13.4 reps first. By set 5 men did 4.3 and women 4.9, and the gap was wider in sets 2 to 4. The engine expected too few reps in every group of women.
- **Squats vary most between studies.** At 2 min rest, one group fell from 13.7 to 4.2 reps by set 5. Runners did not fall at all.

## Sets stopped early

**Groups.** The engine beat both simple rules in one of four studies. That one fixed reps left at 0, 1 or 3, which is how the app records effort, but the engine still expected too few reps whenever reps were left. In the three studies that stopped sets at a bar speed or speed loss, repeating set 1 was best.

**Real people.** For 19 trained men and women over six weeks, next sets were off by:

| Rule | All sets | After six visits |
|---|---:|---:|
| Repeat the last set | **1.02** | 1.06 |
| The lifter's usual drop | 1.09 | 1.06 |
| Average share from studies | 1.19 | 1.12 |

The usual drop failed the planned test. The app uses it for sets stopped early only after six workouts, where the two were level. That split was added after seeing the result.

**Rows** appear only here. At 5 min rest and a fixed stopping speed, reps barely fell (10.9 to 9.7 over four sets).

## Judging reps left

Fifteen trained men called out at three and one reps left, then went to failure.

| Called | Average miss | Within one rep |
|---|---:|---:|
| Three left | 0.8 to 2.2 reps | 36 to 80% |
| One left | 0.5 to 1.0 reps | 80 to 100% |

On squats they tended to have more left than they thought, most of all in set 1. On bench they tended to have fewer. The authors call this a trend, not a proven bias. It limits any forecast built on reps left.

## Recovery between days

- **Usual training:** the earlier average curve beat "fully recovered" in four of five studies, which meets the planned bar. The mean gain was only about one point, 4.9 against 5.8. Nobody should see a recovery score based on that alone. The app's later [recovery forecast](../recovery/README.md) shows a range and a chance instead.
- **Women may need longer.** After the same squat session, strength was 25% down at 24 h in eight women and 8% down in 11 men. At 72 h the women were still 16% down. This is one small study.
- **Damaging training:** the earlier curve was worse than no change (11.2 against 8.9 points). Trained men lost 7 to 11% after a day, not the 24% it expected. The earlier studies mostly used exercise people were not used to.

## What is still missing

- **Deadlifts:** no open study gives reps for every set to failure.
- **Rows:** one study, stopped early.
- **Recovery after usual training, one row per person, beyond 48 hours.**
- **Women:** groups only, apart from the early-stopping file.

## Limits

- The numbers were read while being collected, before the plan was written. No forecast was run until after.
- Most studies are small, and labs differ more than lifts do. Intervals for groups come from seven labs.
- In the squat file, two of three sessions had a short primer set ten minutes before.
- The early-stopping file has no loads or rest times, so the fatigue model could not run on it.
- Two tempo studies report the first session of a training plan. The calf study averages all its sessions.
- Some of these papers do not allow commercial reuse or adapted copies. Only their numbers are used here, with links.

## Sources

**To failure:** [Kim 2022](https://doi.org/10.7236/IJIBC.2022.14.4.163), [Franz curls](https://pmc.ncbi.nlm.nih.gov/articles/PMC11832360/), [Franz knee extensions](https://pmc.ncbi.nlm.nih.gov/articles/PMC10757371/), [bench in men and women](https://pmc.ncbi.nlm.nih.gov/articles/PMC11511377/), [Smith squat](https://pmc.ncbi.nlm.nih.gov/articles/PMC12980983/), [half squat by background](https://pmc.ncbi.nlm.nih.gov/articles/PMC3944574/), [curl tempo](https://pmc.ncbi.nlm.nih.gov/articles/PMC8670796/), [squat tempo](https://pmc.ncbi.nlm.nih.gov/articles/PMC11754408/), [calf raise](https://pmc.ncbi.nlm.nih.gov/articles/PMC7326162/), [grip width in women](https://pmc.ncbi.nlm.nih.gov/articles/PMC6724586/), [bench tempo](https://pmc.ncbi.nlm.nih.gov/articles/PMC6006544/).
**Stopped early:** [Refalo 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9908800/), [bench press and row](https://pmc.ncbi.nlm.nih.gov/articles/PMC10799610/), [percussive massage controls](https://pmc.ncbi.nlm.nih.gov/articles/PMC8345385/), [speed-based bench](https://pmc.ncbi.nlm.nih.gov/articles/PMC13871495/).
**Recovery:** [men and women](https://pmc.ncbi.nlm.nih.gov/articles/PMC6206044/), [squat placebo](https://pmc.ncbi.nlm.nih.gov/articles/PMC10433207/), Refalo 2023, [whole-body session](https://pmc.ncbi.nlm.nih.gov/articles/PMC6724581/), [tart cherry placebo](https://pmc.ncbi.nlm.nih.gov/articles/PMC8204440/), [young and middle-aged](https://pmc.ncbi.nlm.nih.gov/articles/PMC6628445/).
**One row per person:** linked in the [plan](protocol.md) and pinned in [files.tsv](files.tsv). All three are CC BY.

## Reproduce

```sh
python -m pip install ".[replication]"
python -m experiments.people artifacts/local/pooled
python -m experiments.wider artifacts/local/wider
node experiments/wider.mjs docs/wider artifacts/local/wider artifacts/local/pooled
node --test experiments/wider.test.mjs
```

Rows about people stay in the git-ignored folder.
