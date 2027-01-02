# How much should a logged RPE count?

**Only when you plan a different effort from last time.** Correcting every forecast for RPE made forecasts worse on both public logs. When the planned effort changed, RPE cut the error by about two reps in a controlled study.

[Plan, written before scoring](protocol.md) · [Code](../../experiments/trust.py) · [Worth](worth.csv) · [Logs](logs.csv) · [Planned effort](planned.csv)

## What others found

RPE 8 means about two reps left. People judge this roughly:

- On average they stop about one rep earlier than they think, and studies disagree widely ([Halperin et al. 2022](https://pubmed.ncbi.nlm.nih.gov/34542869/)).
- In squats, guesses missed by 2 reps at RPE 9, 3.7 at RPE 7 and 5.2 at RPE 5 ([Zourdos et al. 2021](https://pubmed.ncbi.nlm.nih.gov/30747900/)).
- Guesses are better near failure, with heavier loads and in shorter sets ([Russo et al. 2025](https://doi.org/10.1080/10833196.2025.2564026), 26 studies).

## Test 1. Correct every forecast: failed

Average error in reps on first work sets. Trust 0 ignores RPE. Trust 1 believes it fully.

| Log | Forecasts | Trust 0 | Trust 0.5 | Trust 1 |
|---|---:|---:|---:|---:|
| KK | 96 | **0.63** | 0.72 | 0.82 |
| SM | 260 | **1.17** | 1.28 | 1.41 |

Later sets were worse too. A lifter tends to repeat the same reps while the effort varies, so the rating says little about the next count. Each log is one person, and both were used in earlier tests.

## Test 2. A different planned effort: passed

29 younger and older adults said when four and then two reps were left, then went to failure ([Wiedenmann et al. 2026](https://doi.org/10.5281/zenodo.18506148), CC BY 4.0). We forecast each session from the one before, at a different stopping point. 27 people had enough sessions.

| Exercise | Error ignoring effort | Error using RPE | Gain (95% interval) | People helped |
|---|---:|---:|---:|---:|
| Bench press | 3.83 | 1.95 | 1.89 (1.66 to 2.08) | 27 of 27 |
| Leg press | 5.30 | 3.40 | 1.90 (1.72 to 2.06) | 27 of 27 |

We added this test after the first one failed, and wrote its plan before scoring it. The people were told when to stop, which is easier than rating a set afterwards. It has not been repeated on another study.

## In the app

- **Usual effort** is the default, and RPE changes nothing.
- With a planned effort, each past set moves by the difference in reps left, then the usual rule applies.
- The range grows by half a rep for each rep moved. That size was chosen after seeing the study, so treat it as a rough allowance.
- Ratings below 6 are ignored, sets without one still count, and a set marked as failure means nothing was left.
- RPE does not change the recovery estimate. We found no study that supports a size for it.

To rerun, put the three files pinned in the code in one folder and run `python -m experiments.trust FOLDER docs/effort`. The logs stay out of the repository.
