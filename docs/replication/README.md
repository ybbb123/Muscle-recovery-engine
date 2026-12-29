# Can the first-set model predict recovery on new lifters?

This report describes the archived v1 learner. See the [current estimator](../personal/README.md). The old learner moved unchanged to ridge-v1.js. The hash ledger retains the original runner hash and adds the version with the updated import. All five reports reproduced after the move.

**The model failed the comparison with simple personal forecasts.** In the only public log we verified with substantial effort reporting and timestamps, the existing learner missed by 4.30 reps on average across 44 matched opportunities. Repeating the last comparable result missed by 0.89. None of those opportunities came within 72 hours of the last recorded visit for that exercise.

**The multi-lifter recovery question remains unresolved.** The trial with repeated set-level effort measurements gives visit order only. The other timed logs have little or no effort data. No source verified here supplies actual short return times and prospectively specified effort across multiple lifters with adequate repeated observations. A failure on available data argues against deploying this model as a validated recovery forecast. It cannot rule out recovery effects or prove that another model would fail.

[Plan](protocol.md) · [Code and plan hashes](lock.sha256) · [Eligibility](eligibility.csv) · [Coverage](coverage.csv) · [All paired results](scores.csv) · [Exercise sensitivity](influence.csv) · [Missing-effort challenge](auxiliary.csv)

## Two distinct questions

1. **Matched learner.** Run the [archived learner](../../prototype/static/ridge-v1.js) on exercise-specific journal histories. Require six previous first working sets with identical recorded weight and the historical subjective effort corresponding to the study target. Treat exercise name or trial limb as a proxy for unchanged setup. Use the documented stopping policy to supply the target, never the current set's reported RIR or RPE. The adapter treats each exercise separately and encodes previous first sets as targeted work. It cannot reconstruct the app's whole-workout order, saved intentions, linked muscle data or revision history. This tests the learner under those assumptions.
2. **Broader extension.** For weight changes, require six earlier first sets on the same exercise without restricting prior effort or weight. Add log load and observation index to the learner's history inputs. Use the app's existing standardisation, ridge penalty, clipping to prior performance range and 24/72-hour windows. This extension is a separate research candidate. Using achieved load makes every comparison conditional on weight. Nothing in these logs establishes when the load decision was made.

For each new lifter, the algorithm starts from scratch and updates from earlier visits only. Neither approach borrows outcomes across participants. These lifters were outside model development. This is a sequential test after personal history has accumulated, with no claim about first-session prediction. The earlier [fit20 benchmark](../longitudinal/README.md) forecasts duration. Its learned weights and accuracy claims do not transfer to reps.

The scored outcome is **completed first-set reps**, with lower mean absolute error (MAE) preferred. Compare on identical rows against last result, expanding median, median of the last three, exponential mean with smoothing 0.30, nearest recorded load with latest tie break, and a personal log-load and trend ridge. Also compare a ridge adding only log gap to load and trend, and the same dynamic model with nominal 84-hour spacing. The latter tests whether actual spacing helps beyond observation order and past training. It changes the overall time scale as well as visit irregularity. It is an artificial control, not a physiological reference. For the scheduled trial it preserves skipped visit indices.

### 1. Timestamped training to failure

| Test | Exercises | Forecasts | Dynamic MAE | Last | Nearest load | Load and trend | Regular clock |
|---|---:|---:|---:|---:|---:|---:|---:|
| Matched | 10 | 44 | 4.305 | 0.886 | 0.886 | 1.608 | 2.331 |
| Broader | 18 | 181 | 2.417 | 1.923 | 1.773 | 2.502 | 2.175 |

The matched learner had a signed bias of −4.305 reps. It substantially underpredicted later results. The last comparable result was a particularly tough reference because 43 of 44 matched opportunities used the same weight as the immediately preceding visit. The model has no explicit strength trend and clips estimates to the observed range. Both features could hinder forecasts during progression. This experiment cannot isolate their individual effects.

Half the matched forecasts came from one exercise. Dropping each exercise in turn left the model **2.05 to 3.76 reps worse** than the last result. This sensitivity check was added after seeing the result. The minimum observed return gap among all 181 broader forecasts was 119.47 hours. There is no evidence here for near-term recovery timing. No population interval is meaningful for a single lifter.

### 2. Sixteen independent trial participants

The [study protocol](https://doi.org/10.1101/2025.07.24.666533) describes unilateral leg press twice weekly, about 72 hours apart. The workbook's time columns encode visit order. We ran two artificial schedules, alternating 72 then 96 hours and the reverse. They reuse the same outcomes. **Neither is a measured-time test.**

| Test | People | Forecasts | Dynamic MAE, 72 first | Dynamic MAE, 96 first | Comparator |
|---|---:|---:|---:|---:|---|
| Matched | 3 | 15 | 0.973 | 0.889 | Recent median 0.733 |
| Broader | 16 | 378 | 2.538 | 2.489 | Load and trend 2.397 |

Only 15 of 378 opportunities met the learner's six-match requirement. With three contributing participants, the matched comparisons are descriptive. On broader forecasts, the model beat last result (3.175) but lost to a personal load-and-trend model under both schedules. With the first schedule, the difference versus load and trend was +0.141 reps, simultaneous 95% interval [−0.011, +0.293]. Six of sixteen participants had smaller MAE. Reversing the schedule gave +0.091 [−0.078, +0.261]. Both differences are uncertain. Adding the assumed gap alone to load and trend scored 2.388 on the first schedule.

Positive differences mean higher error for the dynamic model. The [paired analysis](../../experiments/reps.py) draws participants with replacement 10,000 times, preserving all their limbs, phases and forecasts together. Intervals use the maximum absolute standardised bootstrap deviation across eight comparisons per model, clock and stratum. They do not correct across schedules or subgroups. Small numbers of clusters make these intervals approximate. The report includes person-balanced paired errors and counts helped. Sparse subgroup intervals should not guide decisions.

### 3. Additional timed logs with inadequate effort information

After the primary tests, we recorded an [additional analysis plan](auxiliary.md) for two CC0 exports. One has seven ratings across 5,120 rows. The other lacks an RPE column. No missing effort was inferred. These are separate tests of the broader extension on logged reps. The last observed reps may reflect a programmed cap or stable routine as much as capacity. Even exact agreement with the log cannot establish physiological readiness.

| Log | All forecasts | All dynamic / nearest MAE | Unchanged weight within 72 h | Dynamic / nearest MAE in that subset |
|---|---:|---:|---:|---:|
| Shifted clock | 750 | 2.354 / 1.619 | 19 | 1.668 / 0.263 |
| 100-week log | 1,713 | 1.409 / 1.304 | 74 | 1.695 / 0.676 |

At unchanged weight, nearest load repeats the previous result. The dynamic model also lost to its regular-clock control in both subsets (0.917 and 0.902 MAE for that control). No pooling or population intervals. Timestamps are workout starts, without verified set times or time zones. Cross-source identities and completeness cannot be independently verified.

## Provenance and field checks

Only public research materials and publisher-shared workout exports were used. Data remain in ignored local storage. The code verifies SHA-256 of each workbook or CSV inside the archive before analysis. The public reports contain aggregate errors. A local plan and hashes are an audit trail, without independent registration or timestamping. Schema checks, missingness and effort summaries preceded scoring.

- **Aritra Mukherjee, [High Intensity Strength Training Dataset](https://www.kaggle.com/datasets/aridoge13/high-intensity-strength-training-data/versions/9)**, version 9, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The dataset description gives an intended single set to failure and defines RPE 10 as no reps left. Extracted and transformed `cleaned_workouts.csv`, rows 2–329, columns B, D and F–J. All indices were zero. Of 328 sets, 327 carried a failure tag, 313 recorded RPE and 309 reported 10. After requiring positive kg and integer reps, 323 sets remained with 308 ratings. We left missing ratings unknown despite the uploader's suggested fill. Historical RIR was approximated as 10 minus RPE, with exact matching at the scale endpoint. The reported scale does not validate that conversion throughout the range. Actual time format differed from the description. Local workout starts were parsed as month abbreviation, day, year and 12-hour time. No body measurements were used.
- **Robinson and colleagues, [study](https://www.biorxiv.org/content/10.1101/2025.07.24.666533v1.full), [OSF project](https://osf.io/g3vbe/), [submitted Data.xlsx](https://osf.io/download/3qazm/)**. See Methods, design, training and set termination procedures, plus the data availability statement. Public research access, no redistribution licence verified. Training Descriptives A2:X9217 provides ID, limb, condition, phase, session, set, load, reps and subjective RIR in columns A, D, G, I, K, P, Q, R and W. Load stays on the original numeric scale with no between-study conversion. Ignore the scaled time variables, derived strength estimates and velocity-based RIR. Separate phases across washout. Exclude introductory sessions 1–4, then filter to valid first sets. Among 896 possible limb visits, 744 had positive load and positive integer reps, including 729 with usable first-set subjective RIR. Later recorded sets inform subsequent visits. Missing or out-of-range effort is unknown. The trial used a two-RIR target with velocity-based and subjective termination procedures. The reported two-RIR history restriction selects a subset. Missing visits, supervision, assignment and progression rules can affect results.
- **Anirban Sikdar, [Fitness App Dataset](https://www.kaggle.com/datasets/jg7fujhfydhgc/fitness-app-dataset/versions/2)**, version 2, CC0. `kaggle_flattened_sets.csv` rows 2–5121, B, D–E, H–L. The publisher shifted timestamps. Use differences in recorded start times only.
- **TejaswiniMukesh, [Hevy App Workout Dataset](https://www.kaggle.com/datasets/tejaswinimukesh/hevy-app-workout-dataset-from-dumbbells-to-data/versions/2)**, version 2, CC0. `Hevy_workouts_log_100_weeks.csv` rows 2–7883, B and E–I. Loads stay in pounds within exercise. Across the two auxiliary logs, discard marked warm-ups and ambiguous repeated exercise blocks. Unknown setup, unmarked warm-ups and changing intent remain concerns.

### Why other promising sources did not qualify

- [Refalo and colleagues](https://doi.org/10.1080/02640414.2024.2321021), [workbook](https://osf.io/download/38egb/). Final Volume Load + Repetitions, J2:J1153 has only one starting load per person, exercise and protocol over the series. Column E indexes sessions 1–16. Dividing total volume load by total reps cannot recover first-set load during within-session changes.
- The [RIR and velocity study](https://doi.org/10.14814/phy2.15955) has a [workbook](https://osf.io/download/ehvq8/) whose Day field is Day 1 or Day 2, insufficient personal history. The [Robinson proximity study](https://osf.io/58hy3/) reports aggregate training characteristics and session ratings in the [supplement](https://osf.io/download/emwnq/), without matched daily first-set load and rep histories.
- The [Hardy report](https://hardy.app/strength-report) covers millions of sets. Its [public data release](https://www.kaggle.com/datasets/endrikend/strength-progression-5-8m-sets-10407-lifters) contains aggregated statistics. [Another public Hevy log](https://www.kaggle.com/datasets/varlopecar/all-time-hevy-workouts-23052025) contained no RPE values in 4,512 rows. [OpenPowerlifting](https://openpowerlifting.gitlab.io/opl-csv/bulk-csv.html) describes competition outcomes, with no intervening training histories.
- The [previous six-session study](../pilot/README.md) has already been evaluated in this project. Reusing those lifters as a fresh test would overstate independence.

## Reproduction

Use Python 3.12, NumPy 2.3.5, openpyxl 3.1.5 and Node 24. The main command needs the first two downloads. The additional analysis also requires the two CC0 logs. Run from the repository root. Keep downloaded logs and any row-level inspection outside version control.

```sh
D=artifacts/local/replication2
mkdir -p "$D"
K=https://www.kaggle.com/api/v1/datasets/download
curl -fsSL "$K/aridoge13/high-intensity-strength-training-data?datasetVersionNumber=9" -o "$D/aridoge13.zip"
curl -fsSL https://osf.io/download/3qazm/ -o "$D/dose.xlsx"
curl -fsSL "$K/jg7fujhfydhgc/fitness-app-dataset?datasetVersionNumber=2" -o "$D/jg7fujhfydhgc.zip"
curl -fsSL "$K/tejaswinimukesh/hevy-app-workout-dataset-from-dumbbells-to-data?datasetVersionNumber=2" -o "$D/tejaswinimukesh.zip"
shasum -a 256 -c docs/replication/lock.sha256
python -m experiments.reps "$D/replay"
python -m experiments.reps_auxiliary "$D/replay"
for file in docs/replication/*.csv; do cmp "$file" "$D/replay/${file##*/}" || exit 1; done
python -m unittest tests.test_reps
node --test experiments/reps.test.mjs
```

The [JavaScript runner](../../experiments/reps.mjs) verifies that reconstructed history features reproduce the production learner's matched prediction on every scored opportunity. Synthetic tests perturb future data, present outcomes and clocks. Exact local replay reproduced all five CSVs. The app was left unchanged. Further model changes need new held-out evidence. A sensible comparator to keep is the last result at the nearest load. For a future recovery claim, measure effort and actual elapsed time at a fixed load and target before scoring, include short returns, and require a benefit over both the personal baseline and a clock-free control.
