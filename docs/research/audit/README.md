# Audit of Phases 1–6

22–23 December 2026 · [Evidence and corrections](evidence.md) · [Reproduction log](reproduce.md) · [Phase 6 contract](../../spec/prediction.md)

**Decision.** The first practical target is the rep count on a comparable first working set, with planned load and stopping rule declared in advance. Manual entry is sufficient. Hevy is optional. Keep measured velocity and torque as separate research outcomes. No tested model has earned a routine-gym prediction, a numerical muscle recovery score or a claim of improvement from personal learning in the field. Phase 7 remains pending.

Scope covers the [project notes](https://app.notion.com/p/437470d2ef4981818de0c38dc006ad55), the imported Phase 1 and 2 snapshots, research through Git revision c3ab932 and the visual work at 2db5d5d. The snapshots retain the original proposals for comparison. This audit supersedes their recommendations. It is a targeted audit of the project and its evidence. No systematic-review completeness claim.

| Phase | Finding that changes the decision | Resolution |
|---|---|---|
| 1 | Different performance measures recover on different schedules. Even a perfect fit to one lift may admit many muscle explanations. | Specify outcome, exposure clock and observation process separately. Drop unsupported multipliers and biological percentages. |
| 2 | The original group tables have no within-person covariance. Public files contain additional opportunities and data defects. | Keep three recovery cohorts separate. Add one repeated-session cohort and two sources for screening. Record exclusions and rights below. |
| 3 | Pose changes leverage. Neither EMG nor a rig identifies local recovery. Rendering in Blender 5 lost role colours. | Retain categorical involvement, correct shader colours, verify 14 individual meshes and measure animation angles. Full context render unresolved. |
| 4 | The source pins reproduce. Acute control and social simulation code cannot establish multi-day physiology. | Retain the source-level decisions. Isolate offline tooling. No imports of upstream engine code into a product. |
| 5 | The apparent advantage over a population mean often disappears against a personal offset. A new load-aware fit did not consistently beat simple comparators. | Preserve original results and add the paired comparisons, fixed histories and interval checks below. |
| 6 | A velocity-first pilot excludes most ordinary logs. Imports lack intent, precise set timing and load basis. | Define [manual and optional Hevy paths](../../spec/prediction.md). Fix omitted revision fields and test synthetic parity. Keep provider-derived information out of research. |

## New repeated-session evidence

[Wiedenmann et al., 2026](https://doi.org/10.1186/s13102-026-01997-y), Methods, Statistical analysis and Table 2. [Workbook](https://doi.org/10.5281/zenodo.18506148) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived summaries select, deduplicate, group, transform and predict from the original observations. No endorsement implied.

Younger and older adults completed six supervised experimental sessions over six weeks after familiarisation. Leg press preceded bench press. Loads were based on fresh strength testing, varied at 75–85% of 1RM, with three sets per exercise and at least five minutes of rest between sets. During each set participants indicated when they thought four and two reps remained, then continued to failure. **Reporting a cue and stopping at that cue are different outcomes.** The study cannot identify recovery at different rest intervals, unsupervised behaviour or performance at a load chosen before the session.

### Workbook reconciliation

- Read RIR_data A:H. The unique key uses ID, session, exercise and set. Column E gives kg and F:H give completed counts at the two cues and failure. Read group from Participants A and C. Use no names or individual records in output. Thirty IDs in demographics, 29 with set data. Of 966 rows, Excel rows 788–793 duplicate 776–781 exactly. Reject conflicting duplicates. Among 960 distinct keys, 26 participants have all 36 expected keys, 13 per age group. Set aside 24 keys from incomplete histories. This is an inferred completer cohort, with potential selection bias.
- Of 936 expected sets, 935 have all outcomes. Row 922, session six bench set three, has missing F:H. This differs from the article's statement on completeness. An export difference is possible. All first sets are present. Exclude the missing set from the person's within-session mean. Do not impute. The separate strength sheet has inconsistent ID coverage and repeated data. Exclude it entirely.
- For each participant and session take the mean of |failure count − cue count − intended remaining reps| over observed sets. Average participants equally. Compare the younger group's changes from session one to the reported reference-group fixed effects. **18 of 20** are within 0.005 reps. Bench session four differs at 2 RIR (−0.641 vs −0.65) and 4 RIR (−0.692 vs −0.67). These are arithmetic checks. We did not reconstruct the authors' full mixed model, standard errors or missing-data decisions. Neither discrepancy establishes a publication error.

| Mean absolute cue error, reps | Session 1 | Session 6 | Sensitivity excluding anyone with a missing set in this exercise |
|---|---:|---:|---|
| Bench 2 RIR | 1.410 | 0.801 | 1.427 → 0.813 (25 people) |
| Bench 4 RIR | 2.231 | 1.487 | 2.293 → 1.507 (25) |
| Leg 2 RIR | 2.705 | 1.538 | Unchanged (26) |
| Leg 4 RIR | 4.577 | 2.397 | Unchanged (26) |

The cue is noisy, especially farther from failure. Practice, intrinsic feedback from reaching failure, testing, load selection and changing capacity are entangled. Do not subtract two from a guessed maximum or assign a constant error correction.

### What could earlier sessions predict?

[Analysis](sessions.py) · [All 28 aggregate comparisons](sessions.csv). Each method predicts the first set of session five using sessions 1–4 and session six using 1–5. Frozen histories stop at four. No later sets, failure labels for cue predictions, fresh 1RM, sex, age, dates or other exercise outcomes enter the features. The population median excludes the person. Nearest load minimises absolute log-load distance, breaking ties by recency. Shared slope regresses within-person centred count on centred log kg using only other participants' prior sessions. It uses the person's prior means for the intercept, with zero slope for no variation and predictions bounded below by zero. These are continuous point estimates for comparison.

| First-set target, MAE in reps | Frozen population | Frozen personal median | Updated median | Last | Nearest load | Shared slope |
|---|---:|---:|---:|---:|---:|---:|
| Bench 2 RIR cue | 1.346 | 1.404 | 1.260 | 1.365 | 1.173 | 1.132 |
| Leg 2 RIR cue | 2.404 | 2.038 | 1.894 | 1.731 | 1.750 | 1.853 |

Each row has 26 people × two issues. Bootstrap 10,000 paired resamples of people, keeping both issues together, seed 20261222. The CSV gives MAE, RMSE, signed prediction minus observation, difference from updated median, descriptive 2.5th and 97.5th percentiles, and MAE by issue and age group. The bootstrap conditions on the fitted predictions and ignores refit uncertainty, shared training folds and model selection. These are exploratory comparisons.

- Bench shared slope minus updated median was −0.128 reps [−0.363, +0.107], with bias −0.673. Leg last minus updated median was −0.163 [−0.721, +0.433]. For failure, nearest load MAE was 1.481 bench and 2.154 leg. Neither comparison to updated median clearly separated from zero. No universal winner.
- The frozen personal median lost to the updated one by 0.144 reps for each cue endpoint, bench [0.058, 0.231], leg [0.029, 0.260]. Only session six differs. Four vs five prior sets changes median behaviour even with stationary counts. Against frozen population, both updated-median contrasts include zero. No reliable learning claim.
- Prior exact first-set load was available for 43/52 bench and 26/52 leg issues. Bench nearest-load MAE was 1.023 when matched and 1.889 when unmatched. Shared slope gave 1.099 and 1.292. Leg nearest-load MAE was 1.731 and 1.769. The groups are selected and small. Knowing load at issue is crucial. Using the actual post-test weight in a forecast issued the previous day would leak information.
- For each updated median, take the 24th smallest of 25 other participants' absolute errors from predicting the previous session from still earlier history. Use it as the radius for a nominal 90% band and retain nonnegative integer counts inside it. Bench cue coverage was 24/26 at each issue, average upper minus lower of 5.5 and 6 reps. Leg coverage was 25/26 twice, spans 9.5 and 8. Different history lengths and learning break exchangeability. High coverage here comes with potentially unusable width. No prospective coverage guarantee.

## Did a more complex recovery model help?

[Original 210 results](../phase-05/results.csv) · [Interval analysis](intervals.py) · [16 comparisons](intervals.csv). Keep the original 53 people from three recovery studies separate from the 26 repeated-session participants. In the original rolling benchmark, offset predicts the last observed change plus the other participants' mean step. Its interval used the marginal target SD, ignoring between-test covariance. The single-horizon challenge already used step SD. Recheck all horizons and compare the regularised update directly to offset.

| Cohort | Update minus offset MAE in percentage points [paired range] | Offset 90% coverage, original → step | Mean width in points | Interval score, lower is better |
|---|---|---|---|---|
| Hight first | +2.238 [−0.517, 5.596] | 88.9 → 85.2% | 35.76 → 34.04 | 46.43 → 42.70 |
| Hight second | −1.528 [−2.729, −0.286] | 74.1 → 85.2% | 20.19 → 34.09 | 45.40 → 50.36 |
| Macgregor | −0.590 [−3.478, 2.887] | 92.9 → 88.1% | 57.46 → 45.47 | 67.86 → 61.49 |
| Wellauer | +0.496 [−0.825, 1.926] | 98.3 → 91.7% | 47.25 → 33.34 | 57.51 → 53.05 |

Each person is held out. Estimate the step separately for each horizon from n other people. Half-width = t(0.95, n−1) × sample SD of steps × √(1+1/n). This assumes independent normal steps across people at that horizon. It changes both scale and quantile. The frozen comparator uses the same adjustment with marginal SD. The original conditional Gaussian remains unchanged. Score = width + 20 × distance outside the interval. Ranges resample people 10,000 times, seed 731, with the limitations above. Hight bouts share nine people. Hight second favours update against offset, yet the frozen mean has lower MAE again (5.144 vs 5.813). No general promotion. Require external calibration and compare utility as well as coverage.

## Additional acquisition decisions

The [manifest](sources.tsv) pins six files. Both records below also specify CC BY 4.0. Changes here are structural counts and screening only. Keep original files outside Git.

- [Liu et al., Zenodo 24657882](https://zenodo.org/records/24657882), Meta Data workbook, active sheet A:M and Meta Analysis.R. 193 aggregate rows across 16 outcome × time strata (MVC, jump, CK and soreness, immediate through 72 h). 52 study labels collapse to 24 author-year stems after removing suffixes. Numeric study IDs recur across outcomes. Stems are a screening aid, never proof of independence. Trace primary samples, interventions and covariance before reuse. High-intensity intermittent exercise spans different modes. No individual fitting, no execution of upstream R code.
- [Iglesias-Soler and Rial-Vázquez, Zenodo 15556672](https://zenodo.org/records/15556672), [paper](https://pubmed.ncbi.nlm.nih.gov/38838220/). Postmenopausal women, horizontal leg and bench presses. Semicolon CSVs with decimal commas. Bench has 348 rows and seven columns including a filter, leg 227 and five without Session. The README alone is insufficient. Eight bench rows have a nonnumeric, potentially identifying subject field. Do not display it, redistribute rows or infer linkage. Filter and session interpretation unresolved. Percentage of maximum reps completed depends on the final count, so it leaks the endpoint in a live prediction. Keep as measurement research only.
- [Baxter](https://doi.org/10.24339/3cf619ad-ca74-4a3e-91f1-8d52a8cc6d04) still blocked at the landing page. [Refalo OSF](https://osf.io/34d92/) is a separate intervention with unresolved file rights. No author requests. Targeted searches of Zenodo, OSF, Figshare and workout-log reports for repeated resistance sessions, load, RIR and bench reps found no verified open cohort recording planned intent, actual timestamps and endpoints in everyday use. [PERSIST](https://zenodo.org/records/7437230) addresses perceived exertion. [Boostcamp](https://www.boostcamp.app/state-of-lifting-2025) reports aggregate behaviour. Neither establishes the primary outcome.

## Unresolved gates

**Before numeric output**, obtain independent routine data with issue-time plans, repeatability, actual endpoints, missed sessions, equipment and changed loads. Predeclare what error matters to athletes. Hold out a new site, people and future sessions. Assess calibration, subgroup harm and abstentions on matched opportunities. No machine-derived consent or collection from provider accounts.

**Before local inference**, measure independent probes with distinct sensitivities, test rank and parameter recovery, and compare with exercise-only prediction. Until then show exposure and uncertainty. **Before release**, resolve archive and asset rights, perform movement review, test device performance, and separately verify live consent, edits, revocation and erasure. No provider integration, final licence, public release or Phase 7 work in this audit.
