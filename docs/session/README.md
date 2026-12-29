# Where fatigue shows up, and what predicts it

**Forecast the next set from the last one.** On five public logs, the previous set's reps minus the lifter's usual drop missed later sets by 1.22 reps on average. The app's first-set rule, applied to the same sets, missed by 2.29. The app now uses the new rule after the first set.

**Recovery between days still adds nothing we can detect.** Models that learned from other lifters did not beat simple personal rules, with or without recovery inputs. The first-set rule stays.

[Plan fixed before scoring](protocol.md) · [Scores by lifter](scores.csv) · [Planned comparisons](contrasts.csv) · [Exploratory comparisons](exploratory.csv) · [Input counts](flow.csv) · [Repeated sets](repeats.csv) · [Code](../../experiments/session.py)

## Planned questions

Mean absolute error in reps, each lifter counting equally, 95% intervals in brackets. Negative favours the first model named. Six lifters, 17,707 sets, 5,309 of them first sets.

| Question | Difference | Lifters helped | Passed? |
|---|---:|---:|---|
| Learned model against the app's rule, first sets | +0.003 [−0.016, +0.021] | 5 of 6 | No |
| Adding time and work since earlier sessions, first sets | +0.093 [+0.080, +0.105] | 2 of 6 | No |
| Adding work done so far today, every set | +0.012 [+0.008, +0.015] | 2 of 6 | No |
| Live learned model against previous set less usual drop, every set | +0.174 [+0.152, +0.196] | 1 of 6 | No, worse |

One log, `shifted`, has altered timestamps and drives most of the harm from recovery inputs. Across the other five the change is between −0.013 and +0.027 reps, so removing it would not reveal a benefit. The learned models had only five lifters to learn from. The learned strength model did help the other five lifters on first sets, by 0.01 to 0.09 reps. That is a lead to retest when there are more lifters, not a pass.

## Exploratory findings

These were chosen after seeing the scores, on logs already used in earlier work. They need new lifters to confirm.

**The usual-drop rule.** At an unchanged load, take the last set's reps plus this lifter's median change at that point over the last six chances. At a new load, use the first-set rule on earlier sets at the same position. On 12,398 later sets it beat the first-set rule for all five lifters who logged them, by 1.07 reps on average [1.01, 1.13]. It beat the same-position rule for all five, by 0.28 [0.24, 0.32].

Simply repeating the previous set was slightly better for four of the five, by 0.02 to 0.08 reps, and worse by 0.59 for the fifth. The usual-drop rule was kept because it protects against that large miss.

**Fatigue is only visible when effort is high.** The fifth lifter, `jk`, rated most sets 9 to 10 out of 10 for effort. That lifter lost 2.04 reps on average from set 1 to set 2 at the same load, and matched the previous set only 19% of the time.

| Log | Same-load pairs | Identical reps | Change, set 1 to 2 |
|---|---:|---:|---:|
| `jk`, mostly near failure | 1,651 | 19% | −2.04 |
| `hevy` | 458 | 35% | −0.72 |
| `weekly` | 1,054 | 64% | −0.40 |
| `shifted` | 1,192 | 78% | −0.18 |
| `strong` | 2,513 | 79% | −0.02 |

A likely reason is that lifters who stop at a planned number log that number whether they are fresh or tired. Such logs cannot reveal recovery, however good the model. This fits a [controlled bench press study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9908800/) of 24 trained adults: four minutes after six sets, lifting speed was down 25% after training to failure and 8% when stopping three reps short. By 24 hours the losses were 3% or less, and by 48 hours the protocols did not differ.

A regression on `jk` alone also found no benefit from longer gaps between sessions. Longer gaps went with slightly *fewer* reps than expected. That was a one-off check and is not in the saved code.

## Limits

- Six presumed lifters, none new to this project. The intervals describe these logs only.
- No log records rest between sets, and only `jk` has consistent effort ratings.
- The planned load is assumed known. Unmarked warm-ups may remain despite the 60% load filter.
- The app is stricter than this test: it needs the same setup, side, weight basis and target effort. Its accuracy under those conditions has not been measured.
- None of this measures muscle tissue or recovery of a muscle.

## Reproduce

Put the six archives named in [session_data.py](../../experiments/session_data.py) in one folder. Five download commands are in the [replication](../replication/README.md#reproduction) and [first-set](../personal/README.md#reproduction) guides. The sixth is version 1 of [this Kaggle log](https://www.kaggle.com/datasets/jollychappies/weight-training/versions/1), saved as `jollychappies.zip`. Use Python 3.12 with [these packages](../longitudinal/requirements.txt). The run takes about a minute on four cores.

```sh
export OMP_NUM_THREADS=1
python -m experiments.session artifacts/local/replication2 artifacts/local/session
for f in docs/session/*.csv; do cmp "$f" "artifacts/local/session/${f##*/}" || exit 1; done
python -m unittest tests.test_session
```
