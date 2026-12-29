# Which forecasts could the app have offered?

**The apparent win in JK came entirely from weights the app would decline.** The full-history rule saved nine reps of total absolute error across 869 rated visits. All nine came from the 44 visits outside the app's load range. On the remaining 825 visits the rules tied. This audit keeps the current predictor and corrects the retrospective report.

This is a post-hoc analysis of the [first comparison](../README.md) and [extension](../extension/README.md). No fresh lifters were scored. Both studies deliberately tested every qualifying visit after six observations. Those results still describe their original question. Here we ask a narrower one. How often would the app's load rule allow a prediction, assuming the other conditions held?

## Performance within the previous load range

Scores are mean absolute errors in reps. Each log receives equal weight in the combined row. The two weaker-provenance examples remain separate.

| Rated log | All | Outside | Supported | v2 | Full history, closest three |
|---|---:|---:|---:|---:|---:|
| SH | 372 | 70 | 302 | 0.646 | 0.745 |
| WG | 22 | 4 | 18 | 0.833 | 0.889 |
| JK | 869 | 44 | 825 | 1.532 | 1.532 |
| PI | 8 | 1 | 7 | 0.714 | 0.714 |
| **Four main logs** | **1,271** | **119** | **1,152** | **0.931** | **0.970** |
| HF, exploratory | 359 | 23 | 336 | 0.173 | 0.321 |
| TV, exploratory | 73 | 9 | 64 | 1.234 | 1.047 |

Load eligibility alone excluded 9.4% of the four main logs' rated opportunities. At the 298 changes within the prior range, v2 averaged 1.259 reps of error and the challenger 1.320. Requiring three prior observations at the exact load left 877 cases across the four logs. The rules were very close (0.8383 and 0.8388). This subset happens to have the same count as the second comparison's primary sample. The observations differ.

Including unrated visits in history and scoring, 4,507 of 4,847 cases passed the load rule across the four main logs. Errors averaged 1.290 and 1.362. On the subset with three prior weight matches the challenger averaged 1.135 versus 1.175 for v2. These exploratory subsets overlap, and the difference changes direction. There is no independent evidence for a new switch between models.

[Aggregate counts and scores](results.csv) include every source and the median of all prior reps at the exact weight when available. Within each log and sample, supported and outside partition all visits. The changed-weight and three-exact groups are overlapping subsets of supported. Only prior visits inform eligibility. Declined cases still update subsequent history. The [runner](../../../experiments/load_support.py) verifies counts, disagreements and both unrestricted errors against the published values before writing. The [comparison](../../../experiments/load_support.mjs) uses the live load check.

These are exercise-specific series. We cannot verify that the exercise was first in the workout, that the recorded load was planned, or that the setup, side and target stopping instruction matched. The three-exact group tests one prerequisite for a locked comparison. It cannot establish actual lock availability or accuracy. There is no new physiological inference.

## What changed in Forma

- Forecast details now compare the current rule, full-history closest three, unconditional median, last result and first-six median on the same eligible outcomes. The count excludes out-of-range requests and records that were moved forward in time past their own earlier revision. The latest 40 comparable observations form the reporting window. Early median fallbacks remain separate.
- Reconstructed intervals use the history available immediately before each visit, including the revisions and previous window at that time. Previously the report started with an empty error history at today's window boundary. It also counted errors at unsupported loads in the displayed mean. Replays can differ from a real lock issued hours earlier. Current record corrections, deletions and provider reconciliation can affect retrospective results. Only an issued lock preserves the original prediction.
- The v2 point rule, load limits and live range heuristic remain unchanged. The range heuristic still draws on residuals from all comparable visits with six prior observations, including loads beyond previous experience. Its calibration is empirical. No coverage guarantee follows.
- Tests cover unsupported loads, revisions, and comparison with forecasts captured before each synthetic visit over a window longer than 40. A separate local replay of 780 synthetic requests against revision `0ff66c8` matched all 91 declines, 689 point estimates and 638 issued ranges. No synthetic rows enter the table.

## Effort provenance and reproduction

The [Liftosaur export specification](https://github.com/astashov/liftosaur/blob/c33d2ed705c2e05028ed93c8ee550c92420f08ae/docs/features/import-export.md) distinguishes required and completed RPE, load and reps. The [public history file screened](https://github.com/cecken/Lifting/tree/f2620ec58bece4d4de6c2f9378bbd6c5fed5d667) uses an older format. All 93 records across 11 workouts have empty RPE. It is excluded. A required field alone cannot establish when a plan was recorded.

Restore the six timestamped CSV files using the two earlier reports. With the same environment run the following from the root.

```sh
D=artifacts/local/fresh
python -m experiments.load_support "$D" "$D/next" "$D/support.csv"
cmp "$D/support.csv" docs/median/support/results.csv
node --test prototype/personal.test.mjs experiments/load_support.test.mjs
```
