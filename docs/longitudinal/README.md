# Predicting the next supervised machine set

**The model beat all 16 simple personalised references in both held-out cohorts.** Against the strongest reference selected in development, the reduction in mean absolute error (MAE) was about 0.37 recorded duration units. The experiment establishes a small predictive improvement within one training system. Its practical importance is unknown.

**The recovery question remains open.** When 2017 entrants returned after one to three calendar days and repeated the same weight, the advantage over the linear reference was uncertain. Removing timing barely affected overall error. A model that predicts performance can succeed by learning consistency, stopping behaviour and progression decisions.

| Held-out sample | Member IDs | Forecasts | Linear MAE | Model MAE | Relative reduction | Paired difference, simultaneous 95% interval |
|---|---:|---:|---:|---:|---:|---:|
| 2016, reserved IDs | 1,747 | 120,259 | 9.134 | 8.769 | 4.00% | −0.365 [−0.409, −0.321] |
| 2017, new IDs during equipment transition | 4,320 | 178,096 | 9.704 | 9.327 | 3.88% | −0.376 [−0.407, −0.345] |

The primary paired 95% intervals before multiplicity adjustment were [−0.394, −0.336] and [−0.397, −0.356]. Negative differences favour the model. Giving each person equal weight yielded differences of −0.431 and −0.393. The model lowered individual MAE for **73.5% and 69.2%** of people, respectively. Some members have very few eligible forecasts. No individual guarantee follows from the pooled result.

[Development scores](val_scores.csv) · [2016 scores](test_scores.csv) · [Paired comparisons](paired.csv) · [Subgroup results](strata.csv) · [2017 replication and challenges](shift.csv)

## What was observed

Steele and colleagues' [longitudinal fit20 study](https://doi.org/10.1080/02701367.2022.2070592) describes supervised training in the Netherlands. See the [accepted manuscript](https://pure.solent.ac.uk/ws/portalfiles/portal/32824694/Manuscript_Steele_et_al._Final_Clean_accepted.pdf), Materials and methods, especially Participants, Training protocols, footnote e and Strength outcomes. The published analysis had 14,690 participants. The intended schedule was weekly, one set per exercise to momentary failure on machines, targeting four to six repetitions at ten seconds per concentric and eccentric phase, or 80–120 seconds under load. Trainers could increase weight after exceeding the range. The paper analysed load as a strength outcome. This reanalysis asks a different question and uses its own samples.

At an attended visit, given the **recorded load**, machine, date and strictly earlier observations on that machine for the same person, predict the recorded `exerciseDuration`. The field is consistent with seconds under load, but the CSV header supplies no unit or measurement definition. All scores use the stored scale. We cannot verify tempo, failure, order, a trainer override, or the moment the weight was entered. We never convert duration to repetitions, reps in reserve (RIR), a percentage recovered or a medical outcome. Actual load may encode knowledge acquired during the session. Evaluation is conditional on attendance and a recorded result. It cannot estimate what would have happened at a different load or after an extra rest day.

### Sources and extraction

- Credit to James Steele and coauthors for the [OSF study archive](https://osf.io/jn6ay/), [project metadata](https://api.osf.io/v2/nodes/jn6ay/) and [licence record](https://api.osf.io/v2/licenses/563c1cf88c5e4a3877f9e96a/). The project declares [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes in this analysis include eligibility restrictions, duplicate checks, feature engineering, splits, prediction and aggregate reporting. No endorsement implied.
- [fit20_final.csv](https://osf.io/download/w3vcn/) contains 3,675,994 data rows. [File metadata](https://api.osf.io/v2/files/60044c7f86541a06fb149f6e/). SHA-256 `1897b2e555dd6124302583a6116aa5cd72f965817a5a25f74026c91461eb7ea2`. Read all rows after the header, B–F for member, session ID, session number, date, birth month and I–K for machine, exercise weight and duration. Only the calendar date is used.
- [Authors' revised R script](https://osf.io/download/7g4ex/), SHA-256 `46345071b3ccdb45a4fc894b95628c9ffd982cf21eaf50bbbbacea839c87a487`. Lines 19–62 give import, date, age and weight rules. Lines 263–298 label the three machines and kilograms. Retain positive loads up to 200 kg for leg press (1001) and strictly below 116 kg for chest press (3001) and pulldown (5001). Lines 28–31 explain why sensor introduction prompted the 2017 cutoff. The later evaluation deliberately crosses that cutoff. We cannot tell which observations used sensors or separate equipment change from cohort change.
- An independent source was investigated. The [Kieser supervision paper](https://storkjournals.org/index.php/cik/article/download/8030/6419#page=5) links to [these files](https://github.com/jamessteeleii/supervision_tul/tree/d3e4bd6e739d6299a4286cb00beea9ccb441b4d7/data). In the headers, the longitudinal file has week and load without duration, while the time-under-load files omit the dated load sequence. Joining on member and machine cannot recover matched visits. Only file structures were checked. No Kieser records were used. [Repository terms](https://github.com/jamessteeleii/supervision_tul/blob/d3e4bd6e739d6299a4286cb00beea9ccb441b4d7/LICENSE.md) are CC BY-NC-SA 4.0.

## How the holdouts were protected

The [initial plan](protocol.md), [development decisions](lock.md) and [frozen hashes](lock.sha256) are local records, without external preregistration or independent timestamping. A schema preview preceded the plan. All IDs in the first 3,000 raw rows are excluded from validation, calibration and evaluation. Member assignment uses the first eight bytes of SHA-256 of the ID string, unsigned big-endian, modulo ten. Within each split the same member can contribute to several machines. No fitted parameters or interval widths update during either test.

| Purpose | IDs | Scoring dates | Eligible observations | Members scored |
|---|---|---|---:|---:|
| Fit coefficients | Folds 0–5 | 2 Jan 2009 through 2014 | 231,210 | 2,440 |
| Choose model and strongest simple reference | Fold 6 | 2015 | 36,939 | 565 |
| Estimate interval widths | Fold 7 | 2015 | 35,794 | 559 |
| Primary holdout | Folds 8–9 | 2016 | 120,259 | 1,747 |
| Secondary stress test | All folds, no earlier dated record | 2017 | 178,096 | 4,320 |

Earlier personal observations including those preceding the scoring year are available at prediction time. After scoring a set, its result can inform later dates for that person and machine. No access to other machines, other people or same-day results in personal features. There are no original entry timestamps to rule out retrospective edits. This is retrospective, sequential prediction for members with history. It does not establish cold-start accuracy.

The [2017 plan](shift-plan.md) was recorded **after** seeing 2016 results and year counts, before examining the new cohort's loads or outcomes. The same model and calibration data were used. [Hash history](shift.sha256) records a column-order fix before scoring and a dictionary syntax cleanup afterwards. All aggregates were reproduced after cleanup. Both samples come from fit20. The second one tests temporal and member transfer inside that network, with no independent facility holdout.

### Data quality and selection

1. Require adulthood at first recorded visit in the analysis period, conservatively using the first day of the birth month plus 18 years and one month. This is stricter than the study's rounding. Birth month and session identifiers serve screening only.
2. Quarantine inconsistent birth months and possible aliases sharing birth month and at least three dates with matching session number or session ID. This excluded 59 IDs in the first period and 696 candidate entrants in the second. Full-period metadata informed this screen, so membership selection uses information unavailable in real time. Collisions can exclude different people and missed aliases can leave dependence. Member IDs are a proxy for people.
3. Collapse identical records on the selected fields after date parsing. Exclude ambiguous member-machine-days, then invalid weights and nonpositive or nonfinite durations. Require six earlier eligible results per machine. In 2016 this leaves 120,259 of 137,443 valid machine-days and 1,747 of 2,082 members. In 2017 it leaves 178,096 of 272,172 and 4,320 of 6,795. Frequent returners have more influence on primary MAE. See [development](val_flow.csv), [primary](test_flow.csv) and [transition](shift_flow.csv) flow counts.
4. Bound past durations and final model predictions to [1, 300]. Retain extreme positive labels in primary errors. Excluding labels outside [20, 300] removed 118 and 146 forecasts and yielded differences versus linear of −0.366 and −0.378. These are sensitivity checks using the outcome, never eligibility rules at forecast time.

## What the model learned

The [estimator](../../experiments/fit20.py) starts with an exponentially weighted personal duration (smoothing factor 0.30). A histogram gradient boosting model predicts the residual around that level under absolute loss. Training used 180 iterations, 15 leaves, minimum 100 observations per leaf, step size 0.09, L2 penalty 2 and seed 7901. Inputs include recent levels, variation, drift, load changes and same-load history. Spacing, load × duration and its decay are candidate predictors. They have no established physiological interpretation here. Multiplying weight by time does not measure mechanical work. Personal learning updates history summaries. Global tree parameters stay fixed.

The strongest simple model was a robust regression per machine with seven inputs covering personal level, last performance and load changes. It beat simple averages and a fitted load correction in validation. The selected model scored 9.148 versus 9.529 on that split. Comparisons use identical eligible rows. In 2016, machine and weight alone scored 12.843, fixed first-six median 16.254, last result 11.048, expanding median 10.450, personal exponential average 9.387 and load-adjusted exponential average 9.264. The comparison against linear is much tighter.

| Challenge | 2016 | 2017 |
|---|---:|---:|
| Model minus linear MAE, leg press | −0.299 | −0.231 |
| Chest press | −0.366 | −0.410 |
| Pulldown | −0.426 | −0.487 |
| January–June / July–December | −0.352 / −0.378 | −0.408 / −0.366 |
| Same weight / raised / lowered | −0.229 / −0.895 / −0.913 | −0.243 / −0.690 / −1.110 |
| Error increase when current load is withheld | 0.211 | 0.300 |
| Error increase when timing features are removed | 0.016 | 0.014 |
| Error increase when explicit work proxies are removed | 0.003 | −0.004 |

A progression lookup table added for 2017 learns median corrections from machine, direction of weight change, last duration and the personal average. It reached 9.623 versus 9.327 for the locked model. Even without current load the corresponding model reached 9.628 against 9.860 for a history-only table. The work proxies slightly worsened the second result. **Do not treat the work formula as validated.** The variant without those proxies still sees earlier weights and durations. Ablations retrain the same estimator while omitting features. Their effects need not add up.

### Testing the recovery interpretation

Exactly seven calendar days separated 69,413 and 105,570 forecasts. Only 2,856 and 4,038 involved one to three days. Across these shorter gaps MAE improved over linear by 0.296 and 0.195. For **unchanged weight after one to three days** in 2017, 3,034 forecasts across 806 members gave MAE 11.665 versus 11.748. The difference was −0.083 [−0.189, +0.016]. The interval includes no advantage. Removing timing in this group increased error by just 0.036 [0.009, 0.064]. Days between observations can reflect missed records, scheduling or adherence. Exact elapsed hours and training elsewhere are unknown.

The [evaluation](../../experiments/duration_benchmark.py) resamples members with replacement 10,000 times, carrying all their observations and recomputing the paired, observation-weighted difference. The pooled simultaneous intervals use the 95th percentile of the maximum absolute standardised bootstrap deviation across 22 contrasts in 2016 and 26 in 2017, separately. Subgroup intervals use 5,000 draws and are descriptive, without correction across groups. Half years share members. These intervals condition on the fitted models and assume independent members. Shared coaches, facilities or recording changes may induce additional dependence.

The nominal 80% prediction interval uses the [empirical 80th percentile](calibration.csv) of absolute calibration errors split by changed weight and prior smoothed absolute change above 12. These intervals covered 81.82% and 80.85% overall, with mean widths 28.47 and 29.54. Average prediction minus observation was +0.41 and +0.38. In 2017 coverage dropped to 73.50% after weight decreases, with +3.11 bias, and 75.61% in the short-gap unchanged-weight group. Marginal coverage hides those failures. These are empirical prediction intervals, with no conditional or prospective coverage guarantee.

## Reproduce locally

Use Python 3.12 from the checkout. No individual records, fitted models or participant predictions belong in version control. The input is about 350 MB. The analysis uses the exact file hash and writes aggregate CSVs. The checks on the saved reports alone require only Python's standard library.

```sh
python3 -m experiments.check_duration docs/longitudinal
shasum -a 256 -c docs/longitudinal/lock.sha256
shasum -a 256 -c docs/longitudinal/shift.sha256

D=artifacts/local/longitudinal
mkdir -p "$D"
curl -fLsS https://osf.io/download/w3vcn/ -o "$D/fit20_final.csv"
python3.12 -m venv "$D/env"
. "$D/env/bin/activate"
python -m pip install -r docs/longitudinal/requirements.txt
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 POLARS_MAX_THREADS=4
python -m unittest tests.test_duration
python -m experiments.duration_benchmark develop "$D/replay"
python -m experiments.duration_benchmark locked "$D/replay"
python -m experiments.duration_shift "$D/replay"
python -m experiments.check_duration "$D/replay"
for file in docs/longitudinal/*.csv; do cmp "$file" "$D/replay/${file##*/}" || exit 1; done
python -m experiments.forecast_duration examples/synthetic-duration.json
```

The [single-set command](../../experiments/forecast_duration.py) fits the reference locally, then accepts one adult's observations on one specified machine. History entries in the [invented example](../../examples/synthetic-duration.json) are ISO date, kilograms and recorded duration. The example returned 110.36 with interval [97.02, 123.70]. This checks operation only. The benchmark replay was byte-identical locally with Python 3.12.16. Numerical libraries or hardware can change rounding.

## Decision

Retain this predictor as a protocol-specific research model. Leave the app's first-set rep estimator and muscle map unchanged. These logs cannot verify either. Treat both holdouts as spent. A future test should lock the planned weight, exercise variant, order, target RIR and forecast **before** the set, then record achieved reps, effort, elapsed hours, skipped sessions and changes to the prescription. Reserve new lifters and later dates at a different provider. Predefine a worthwhile improvement and power the same-load short-gap comparison at the member level. Evaluate a simpler model without the explicit work proxies alongside a personal linear reference. A causal recovery claim would additionally require a defensible intervention design.
