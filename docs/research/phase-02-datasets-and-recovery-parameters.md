# Phase 2 — Datasets & recovery parameters

**Audit update.** The [data reconciliation](audit/README.md) and [extraction ledger](phase-05/README.md) supersede the inventory and figure approximations below.

Imported from the [project Notion page](https://app.notion.com/p/437470d2ef49817a9334ee0ea0a026f8) on 2026-12-15. Historical research snapshot; source claims, citations, reported values, licences and proposed equations must be independently checked before reuse. Raw dataset inspection and physiological validation are not established by this import.

*Phase 02 · Scientific evidence and reproducible data acquisition · 15/12/2026*

> **Core conclusion:** Public evidence is sufficient to start the data infrastructure and benchmark recovery models. It is not sufficient to train or validate the final personalised muscle-level engine. Individual-level datasets, subject-level covariance and prospective performance observations remain the key bottlenecks.

# 01 / Dataset acquisition

### Priority inventory

| Priority | Source | Data and scope | Access / limitations |
| --- | --- | --- | --- |
| A | [Baxter et al.](https://doi.org/10.24339/3cf619ad-ca74-4a3e-91f1-8d52a8cc6d04) | 13 adults over 60; two eccentric bouts 14 days apart; pre, post, 24/48/72 h; torque, eccentric force, rate of torque development, functional tests, soreness and exertion | CC BY; nomenclature CSV, individual data CSV and XLSX listed. Raw binaries not inspected. |
| A | [Hight et al. S2](https://doi.org/10.1371/journal.pone.0189323.s002) | 9 participants; elbow-flexor eccentric exercise, repeated after 3 weeks; immediate/24/72/168 h; MVC, ROM, soreness, EMG | CC BY 4.0 reported; open supporting XLSX verified at publication level, not downloaded/inspected. S1 motor-unit firings, S3 regression parameters also available. |
| A | [Refalo et al. 2023](https://doi.org/10.1186/s40798-023-00554-y) | 24 trained adults; 6 bench-press sets at 75% 1RM, failure vs 1 vs 3 RIR; pre, 4 min, 24/48 h | Group statistics accessible; individual dataset available by reasonable author request. |
| A | [Pareja-Blanco et al. 2019](https://doi.org/10.3390/sports7030059) | 17 men; four squat protocols crossing 60/80% 1RM and 20/40% velocity loss; post, 6/24/48 h; velocity, CMJ, sprint | Published Table 3 inspected in Deep Research; group-level benchmark, not raw participant data. |
| B | [Ferreira et al. 2017](https://pubmed.ncbi.nlm.nih.gov/28595855/) | 26 trained men; 8 bench-press sets to failure; post, 24/48/72/96 h; peak torque, total work and soreness | Published Table 1; no open participant-level file identified. |
| B | [Flatt et al. 2019](https://doi.org/10.3390/sports7100225) | 10 men; squat, bench press and pulldown; pre, post, 24/48 h; HRV, velocity, CMJ, soreness, perceived recovery | Group Table 2 and plotted individual values; no raw dataset verified. |
| B | [Refalo 8-week OSF](https://osf.io/34d92/) | 18 trained adults, split-limb leg press and extension twice weekly; failure vs 1–2 RIR; chronic fatigue resistance and adaptation | Confirmed by papers; OSF files not inspected, licence to check. Not the 2023 acute trial. |
| B | [Liu et al. 2026 — Zenodo v2](https://zenodo.org/records/24657882) | 24 studies, 193 effect sizes; immediate, 24/48/72 h; MVC, CMJ, CK, soreness | CC BY 4.0 reported; spreadsheet/R code and hashes listed, binaries not inspected. Study-level high-intensity intermittent exercise, not exclusively lifting. |
| C | [Wiedenmann et al. 2026 — RIR estimation](https://doi.org/10.5281/zenodo.18506148) | Younger and older adults, repeated RIR-estimation observations | CC BY 4.0 reported; catalogue and associated article verified, file inventory not inspected. Use to estimate RIR measurement error. |

### Acquisition priorities

- [Baxter dataset landing page](https://pure.northampton.ac.uk/en/datasets/the-acute-and-repeated-bout-effects-of-multi-joint-eccentric-exer/) · [Associated paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC10492690/). Eccentric strength fell 13% at 24 h after bout one. Compare paired responses between bouts; account for older age and protocol transfer.
- [Hight paper](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0189323) · [S1](https://doi.org/10.1371/journal.pone.0189323.s001) · [S2](https://doi.org/10.1371/journal.pone.0189323.s002) · [S3](https://doi.org/10.1371/journal.pone.0189323.s003). S2 is the initial ingestion target.
- [Refalo 2024 hypertrophy paper](https://doi.org/10.1080/02640414.2024.2321021) and [2025 perceptual paper](https://doi.org/10.1002/ejsc.12266) share the same 18-person intervention: do not double-count it.
- [RIR measurement paper](https://doi.org/10.1186/s13102-026-01997-y) informs observation error, not a recovery time constant.
- [Liu meta-analysis](https://www.mdpi.com/2075-1729/16/12/2046) can constrain broad plausibility but must retain study and activity-type distinctions.

> **Verification boundary:** Deep Research verified the availability of listed files and publication metadata where accessible. None of the priority individual-level raw binaries were successfully inspected. Verify actual file contents, licences, data dictionaries and checksums before use. This page records the report, not a new independent end-to-end source audit.

# 02 / Numerical recovery trajectories

All table entries below are group-level means ± SD as extracted in Deep Research, not individual observations. Preserve native measurement units and exact source location. Cross-check each transcription against the original table before ingesting. Baseline and immediate post-exercise are distinct events.

### Refalo 2023 — proximity to failure

24 trained participants (12 men and 12 women), randomised crossover; 6 sets of bench press at 75% 1RM. Fixed-load velocity change, m/s, reported Table 3.

| Protocol | 4 min | 24 h | 48 h |
| --- | --- | --- | --- |
| Failure | −0.15 ± 0.06 | −0.02 ± 0.04 | 0.00 ± 0.04 |
| 1 RIR | −0.09 ± 0.03 | −0.02 ± 0.03 | −0.01 ± 0.02 |
| 3 RIR | −0.05 ± 0.03 | +0.01 ± 0.03 | +0.01 ± 0.02 |

## −25%

Immediate velocity change after failure.

## −8%

Immediate velocity change with 3 RIR.

Percentage summaries from the paper: failure −25%, 1 RIR −13%, 3 RIR −8% at 4 min; −3%, −3%, +2% at 24 h respectively. Not individual recovery percentages. Between-protocol differences diminish by 48 h.

[Refalo et al. — Sports Medicine – Open, 08/02/2023, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9908800/)

### Pareja-Blanco 2019 — load × velocity loss

17 men; randomised squat protocols: 3 sets, 4 min rest, 60% or 80% 1RM, 20% or 40% velocity loss. Fixed-load squat velocity, % baseline, Table 3.

| Protocol | Post | 6 h | 24 h | 48 h |
| --- | --- | --- | --- | --- |
| 60% / 20% | 81.0 ± 8.0 | 93.1 ± 7.7 | 92.2 ± 11.8 | 95.5 ± 10.5 |
| 60% / 40% | 67.4 ± 10.1 | 95.6 ± 12.2 | 92.6 ± 10.5 | 93.0 ± 13.9 |
| 80% / 20% | 78.7 ± 7.0 | 95.9 ± 7.6 | 95.9 ± 6.1 | 100.8 ± 4.5 |
| 80% / 40% | 77.2 ± 8.8 | 93.2 ± 8.1 | 89.2 ± 9.9 | 95.9 ± 9.3 |

The lighter 60%/40% condition caused the largest initial velocity deficit and averaged approximately 12 reps/set vs 5.4 for 80%/40%. Dose is not synonymous with weight or tonnage; model relative load, repetition volume and set endpoint separately.

[Time Course of Recovery Following Resistance Exercise with Different Loading Magnitudes and Velocity Loss in the Set — Sports, 04/03/2019, Table 3](https://www.mdpi.com/2075-4663/7/3/59)

### Ferreira 2017 — distinct performance capacities

26 trained men, 8 bench-press sets to failure. Shoulder-adduction peak torque and total work, Table 1.

| Time | Peak torque (N·m) | Total work (J) |
| --- | --- | --- |
| Pre | 124.9 ± 21.2 | 2341 ± 299 |
| Post | 104.7 ± 20.9 | 1775 ± 371 |
| 24 h | 118.8 ± 25.1 | 2129 ± 391 |
| 48 h | 115.5 ± 22.1 | 2097 ± 353 |
| 72 h | 120.0 ± 24.2 | 2180 ± 340 |
| 96 h | 121.9 ± 24.2 | 2150 ± 325 |

Peak torque was no longer statistically different from baseline at 96 h, but total work remained depressed. Non-significance is not evidence of exact full recovery. Keep force capacity and repeat-work capacity distinct.

[Publisher — Physiology & Behavior, 01/10/2017](https://www.sciencedirect.com/science/article/pii/S0031938417301725) · [Table transcription source](https://www.academia.edu/81977122/Dissociated_time_course_between_peak_torque_and_total_work_recovery_following_bench_press_training_in_resistance_trained_men)

### Flatt 2019 — systemic and local signals

10 men; full-body resistance training to failure; CMJ peak power (W), Table 2.

| Pre | Post | 24 h | 48 h |
| --- | --- | --- | --- |
| 4877 ± 432 | 4375 ± 404 | 4636 ± 321 | 4754 ± 427 |

HRV was near baseline at 24 h, neuromuscular outcomes were no longer significantly different by 48 h, while soreness and perceived recovery remained impaired. This does not identify muscle-specific parameters directly.

[Heart Rate Variability, Neuromuscular and Perceptual Recovery Following Resistance Training — Sports, 18/10/2019](https://www.mdpi.com/2075-4663/7/10/225)

### Repeated-bout effect — Hight and Baxter

Hight reports MVC changes of approximately −32 ± 14% versus −25 ± 10% across first and second bouts, with reduced ROM impairment and soreness on repetition. Verify the exact contrast in the paper before assigning it to a specific time point.

The Deep Research report additionally recorded approximate figure-derived MVC changes at immediate/24/72 h and one week: bout one −48%, −31%, −15%, near baseline; bout two −50%, −24%, −11%, near baseline. **Digitised approximations, not table values; re-extract and validate against Figure 3 or the S2 workbook before use.**

[Hight Figure 3 and supporting data — PLOS ONE, 07/12/2017](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0189323) · [Baxter paper — European Journal of Applied Physiology, 22/05/2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10492690/)

# 03 / Preliminary model fitting

### Single-exponential baseline

$$
d(t)=A e^{-t/\tau}
$$

Here d is the percentage-point deficit in fixed-load squat velocity, A is fitted initial deficit and tau is a decay time constant in hours. Fit the Pareja-Blanco group means by constrained, unweighted nonlinear least squares with post-exercise at 0 h. These calculations were independently reproduced from the report's four series during Notion preparation.

| Protocol | Fitted A (%) | Fitted tau (h) | RMSE (percentage points) |
| --- | --- | --- | --- |
| 60 / 20 | 15.33 | 28.59 | 3.47 |
| 60 / 40 | 32.59 | 3.02 | 5.09 |
| 80 / 20 | 21.28 | 3.71 | 2.07 |
| 80 / 40 | 17.94 | 28.79 | 4.83 |

> **These are exploratory fits, not physiological priors or individual parameters.** Only four group timepoints per protocol; no valid repeated-measure covariance estimates. The one-exponential model misses the slower residual deficit. A fast/slow model is a candidate to test, not yet proven superior out of sample.

### Reproduce

```py
import numpy as np
from scipy.optimize import curve_fit

t = np.array([0., 6., 24., 48.])
series = {
    "60-20": [81.0, 93.1, 92.2, 95.5],
    "60-40": [67.4, 95.6, 92.6, 93.0],
    "80-20": [78.7, 95.9, 95.9, 100.8],
    "80-40": [77.2, 93.2, 89.2, 95.9],
}

def one_exp(t, A, tau):
    return A * np.exp(-t / tau)

for protocol, means in series.items():
    deficit = 100 - np.asarray(means)
    theta, naive_cov = curve_fit(
        one_exp, t, deficit,
        p0=(deficit[0], 10),
        bounds=([0, 0.01], [100, 200])
    )
    rmse = np.sqrt(np.mean(
        (deficit - one_exp(t, *theta)) ** 2
    ))
    print(protocol, theta, rmse)
    # Do not use naive_cov as valid repeated-measures covariance.
```

### Candidate fast and slow states

$$
y_e(t)=B_e(t)-A_f e^{-t/\tau_f}-A_s e^{-t/\tau_s}+\epsilon_e(t)
$$

Separate outcome-specific observation models, not a literal universal recovery score. Test constrained two-component models with ordered positive time constants and nonnegative amplitudes when appropriate; use pooling and regularisation because four points cannot robustly identify four parameters. Delayed rises and positive above-baseline outcomes may require a richer observation or state model. Do not fit Refalo two-point decay constants near zero crossings.

| Component | Evidence / parameter status |
| --- | --- |
| Acute impairment | Quantitative group observations from Refalo and Pareja-Blanco; dose-response needs pooled fitting |
| Fast and slow time constants | Unidentified at individual level; no frozen constants |
| Slower damage-like state | Ferreira and eccentric trials show residual impairment over days; biological interpretation unproven |
| Repeated-bout protection | Within-person Baxter/Hight comparisons once files inspected |
| Chronic capacity | Refalo multi-week intervention and other adaptation datasets from Phase 1 |
| Effort measurement error | RIR trainability dataset after ingestion |
| Systemic state | Flatt multimodal observations; cannot localise effects to individual muscles |

Keep relative load, set count, repetitions, RIR/end point, velocity loss, exercise, eccentric emphasis and rest intervals separate. Test interactions; do not invent failure or muscle-specific multipliers.

# 04 / Canonical data and provenance

Physically separate participant-level data, group-summary data and synthetic fixtures. Preserve raw native values, units, normalised ratios, observed vs derived status and source provenance.

### Participant schema

```yaml
study_id: string
cohort_id: string
subject_id: string
bout_id: string
arm_id: string
participant:
  sex: category|null
  age_years: float|null
  training_status: category|null
  training_years: float|null
exposure:
  exercise: string
  muscle_action: concentric|eccentric|mixed
  relative_load_pct_1rm: float|null
  external_load_kg: float|null
  sets: integer|null
  repetitions_total: integer|null
  reps_by_set: array|null
  rir_target: float|null
  velocity_loss_pct: float|null
  eccentric_repetitions: integer|null
  rest_seconds: float|null
observation:
  time_hours_from_end: float
  timepoint_label: string
  metric: string
  value: float
  unit: string
  baseline_value: float|null
  normalized_ratio: float|null
  measurement_method: string|null
provenance:
  source_doi: string
  source_file: string
  source_sheet: string|null
  source_cell_or_column: string|null
  raw_or_derived: raw|reported|digitized|derived
  licence: string
  checksum: string|null
```

### Group-summary schema

```yaml
study_id
cohort_id
arm_id
time_hours
timepoint_label
metric
unit
mean
sd
se
ci_lower
ci_upper
n
within_subject_design
reported_or_digitized
source_location
```

Never transform standardised effect sizes into performance percentages or silently derive SD from CI; record the actual formula and sample size if appropriate. Distinguish pre vs immediate post at the same nominal time. Do not treat reported SD as independent measurement uncertainty for crossover repeated measures.

### Initial acquisition manifest

```javascript
study_id,doi,data_url,access_tier,licence,raw_inspected,participant_level,timepoints,priority
baxter_2023,10.1007/s00421-023-05226-z,https://doi.org/10.24339/3cf619ad-ca74-4a3e-91f1-8d52a8cc6d04,open,CC-BY,false,true,"pre/post/24/48/72",A
hight_2017,10.1371/journal.pone.0189323,https://doi.org/10.1371/journal.pone.0189323.s002,open,CC-BY-4.0,false,true,"pre/post/24/72/168",A
refalo_2023,10.1186/s40798-023-00554-y,https://pmc.ncbi.nlm.nih.gov/articles/PMC9908800/,author-request,request,false,false,"pre/0.067/24/48",A
pareja_2019,10.3390/sports7030059,https://www.mdpi.com/2075-4663/7/3/59,article-table,check-article-licence,false,false,"pre/post/6/24/48",A
ferreira_2017,,https://pubmed.ncbi.nlm.nih.gov/28595855/,article-table,check-publisher,false,false,"pre/post/24/48/72/96",B
flatt_2019,10.3390/sports7100225,https://www.mdpi.com/2075-4663/7/10/225,article-table,check-article-licence,false,false,"pre/post/24/48",B
refalo_8wk,10.1080/02640414.2024.2321021,https://osf.io/34d92/,catalogue-only,verify,false,unverified,"8-week intervention",B
liu_2026,,https://zenodo.org/records/24657882,open,CC-BY-4.0,false,false,"post/24/48/72",B
wiedenmann_2026,10.1186/s13102-026-01997-y,https://doi.org/10.5281/zenodo.18506148,catalogue-only,CC-BY-4.0,false,unverified,"repeated sessions",C
```

Raw inspection is false for all rows, because reading an article table does not constitute inspection of participant-level files. Missing DOI fields must be resolved before a production manifest.

# 05 / Codex acquisition handoff

### Download and verify

Baxter: use DOI landing page, discover its three file endpoints, download nomenclature CSV, data CSV, and XLSX. Verify response MIME/magic bytes, actual contents and licensing.

```bash
mkdir -p data/raw/baxter_2023 data/raw/hight_2017 data/raw/zenodo_24657882
curl -fL "https://doi.org/10.24339/3cf619ad-ca74-4a3e-91f1-8d52a8cc6d04" -o data/raw/baxter_2023/landing.html
curl -fL "https://doi.org/10.1371/journal.pone.0189323.s002" -o data/raw/hight_2017/s2.xlsx
curl -fL -H "User-Agent: muscle-recovery-research/0.1" "https://zenodo.org/api/records/24657882" -o data/raw/zenodo_24657882/record.json
```

These are proposed commands, not confirmed successful downloads. Validate PLOS DOI redirect and XLSX ZIP signature; if HTML, follow the official supplement file endpoint. Parse Zenodo JSON file links and compare repository MD5 before recording SHA-256. Version 2 listed 29/11/2026:

```txt
Meta Data.xlsx    49cf92d89a2c95044bb87a3995c4ccf9
Meta Analysis.R   ebd999349f725582b6f18e095b0de549
```

[Zenodo developer documentation](https://developers.zenodo.org/). Confirm hashes against live version-specific metadata rather than assuming these are evergreen.

### Expected artefacts

```txt
data/raw/<study>/...
data/interim/<study>_parsed.parquet
data/processed/participant_observations.parquet
data/processed/group_observations.parquet
metadata/<study>.yaml
checksums/<study>.sha256
licenses/<study>.txt
logs/<study>_ingest.json
tests/
benchmarks/
```

### Quality gates

- Confirm actual participant identifiers, number of subjects, arm assignment and timepoint labels against each paper; check baseline pairing, repeated measurements and duplicates.
- Validate measurement units, valid load/repetition values, missingness, file signatures, licence, source/version and checksum.
- Reproduce published summaries from raw observations when feasible; investigate discrepancies, never silently correct them.
- Record extraction location, digitisation uncertainty and provenance; separate summary and raw observations.
- Detect duplicate cohorts across articles and meta-analyses; no random row splitting.
- Output a dataset audit and unresolved issues. Never use synthetic data as evidence of scientific accuracy.

# 06 / Scientific benchmarking

| Baseline | Model |
| --- | --- |
| B0 | Population mean by outcome/time bin |
| B1 | One exponential decay |
| B2 | Fast + slow exponential candidate |
| B3 | B2 with dose covariates |
| B4 | Hierarchical B3, subject random effects |
| B5 | Bayesian B4 with repeated-bout/adaptation state |

Compare only against common observable targets and protocol-aware baselines. Use subject, study/cohort, exercise and future-time holdouts; prevent leakage from duplicate subjects and correlated crossover arms. Score outcome-specific MAE/RMSE, negative log predictive density, CRPS, interval coverage at 50/80/95% and interval width. Report uncertainty in metric differences. Check prior predictive plausibility, sensitivity, missingness, extrapolation, and population transfer.

**Release gate:** More complex models must demonstrate out-of-sample benefit over simpler baselines, calibrated uncertainty and a genuine improvement from personal updates over frozen parameters. The numerical acceptance thresholds suggested in Phase 1 are provisional; define defensible thresholds after inspecting data size and baseline error, rather than claiming that a target has been achieved.

# 07 / Missing data and author requests

| Study | Why obtain individual data? |
| --- | --- |
| [Refalo 2023](https://pubmed.ncbi.nlm.nih.gov/36752989/) | Randomised crossover isolates failure proximity at fixed load; first request |
| [Eccentric-volume dose response 2023](https://pubmed.ncbi.nlm.nih.gov/37864292/) | 10 men; 75/150/300 eccentric contractions plus control, pre/post/24/48/192 h; higher doses impaired torque through 48 h, CK remained elevated to 192 h only for highest dose |
| [Morán-Navarro 2017](https://pubmed.ncbi.nlm.nih.gov/28965198/) | 10 trained men; 3×5, 6×5, 3×10 at 10RM; 7 time points up to 72 h; compare volume-matched failure vs non-failure |
| [Ferreira 2017](https://pubmed.ncbi.nlm.nih.gov/28595855/) | Paired force/endurance recovery to 96 h |
| [Flatt 2019](https://pubmed.ncbi.nlm.nih.gov/31635206/) | Concurrent objective, HRV and perceptual measures |
| [Yu et al. 2026 meta-analysis](https://pubmed.ncbi.nlm.nih.gov/43016582/) | Map 35 studies to primary cohorts; not substitute for participant-level data |

### Draft author request — not sent

Subject: Data request — Refalo et al. resistance-training recovery study

Dear Dr Refalo,

We are developing an open-source research implementation for probabilistic modelling of post-resistance-training performance recovery. We would like to reproduce and extend the analyses in your study on proximity to failure and neuromuscular fatigue.

Would you be willing to share de-identified participant-level data for the FAIL, 1-RIR and 3-RIR crossover trials, particularly fixed-load lifting velocity at pre, 4 min, 24 h and 48 h, set-by-set repetitions and velocity, participant characteristics, perceived recovery and soreness?

We would retain the original citation and provenance, respect any licence or reuse restrictions you specify, and make derived analysis code reproducible. We are not requesting identifiable information.

Thank you for considering the request.

# 08 / Implications for the engine

> Workout exposure → fast fatigue + slow fatigue + repeated-exposure adaptation + chronic capacity → separate performance, perceptual and systemic observation models → posterior inference → uncertainty-aware muscle-level readiness.
> 
> The muscle layer must carry wider uncertainty than directly forecast exercise performance until local muscle state is independently identifiable and validated.

**Established:** Different outcomes and training doses have different recovery trajectories; repeated exposure can attenuate impairment.

**Supported modelling direction:** Test a hierarchical probabilistic model with multiple latent processes and individual feedback, compared against simpler models.

**Unproven:** Exact muscle-by-muscle recovery percentages, unique biological interpretation of latent states, population-level parameter values, individual prediction accuracy, causal effects of hypothetical workouts, superiority of a two-component model.

### Next steps

- [ ] Codex: download, hash and inspect Baxter and Hight raw files.
- [ ] Codex: acquire remaining permitted public files; extract reported group tables into separate benchmark fixtures; confirm every value and licence.
- [ ] Prepare author requests for missing participant-level datasets; do not send without approval.
- [ ] Codex: reproduce baseline fits and implement study/subject/time holdouts.
- [ ] Estimate candidate population parameters only after the raw data audit; document what remains unidentified.
- [ ] Continue Phase 3: exercise-to-muscle biomechanics and load mapping, then open-source code audit and inference algorithm research.

# 09 / Reference index

*Publication or repository dates as reported in Deep Research; year only where exact date was not verified. Direct source links retained; download success not implied.*

1. **The acute and repeated bout effects of multi-joint eccentric exercise on physical function and balance in older adults** · *European Journal of Applied Physiology* · 22/05/2023 · [Link](https://doi.org/10.1007/s00421-023-05226-z) · [Dataset](https://doi.org/10.24339/3cf619ad-ca74-4a3e-91f1-8d52a8cc6d04)
2. **Adaptations in antagonist co-activation: Role in the repeated-bout effect** · *PLOS ONE* · 07/12/2017 · [Link](https://doi.org/10.1371/journal.pone.0189323) · [S2 dataset](https://doi.org/10.1371/journal.pone.0189323.s002)
3. **Influence of resistance training proximity-to-failure, determined by repetitions-in-reserve, on neuromuscular fatigue in resistance-trained males and females** · *Sports Medicine – Open* · 08/02/2023 · [Link](https://doi.org/10.1186/s40798-023-00554-y)
4. **Time course of recovery following resistance exercise with different loading magnitudes and velocity loss in the set** · *Sports* · 04/03/2019 · [Link](https://doi.org/10.3390/sports7030059)
5. **Dissociated time course between peak torque and total work recovery following bench press training in resistance trained men** · *Physiology & Behavior* · 01/10/2017 (issue) · [Link](https://pubmed.ncbi.nlm.nih.gov/28595855/)
6. **Heart rate variability, neuromuscular and perceptual recovery following resistance training** · *Sports* · 18/10/2019 · [Link](https://doi.org/10.3390/sports7100225)
7. **Similar muscle hypertrophy following eight weeks of resistance training to momentary muscular failure or with repetitions-in-reserve in resistance-trained individuals** · *Journal of Sports Sciences* · 2024 · [Link](https://doi.org/10.1080/02640414.2024.2321021) · [OSF](https://osf.io/34d92/)
8. **The effect of proximity-to-failure on perceptual responses to resistance training** · *European Journal of Sport Science* · 17/02/2025 · [Link](https://doi.org/10.1002/ejsc.12266)
9. **Time course of fatigue and recovery following high-intensity intermittent exercise: A systematic review and three-level meta-analysis** · *Life* · 30/11/2026 · [Link](https://www.mdpi.com/2075-1729/16/12/2046) · [Zenodo v2](https://zenodo.org/records/24657882)
10. **Trainability of repetitions-in-reserve estimation in younger and older adults** · *BMC Sports Science, Medicine and Rehabilitation* · 2026 · [Link](https://doi.org/10.1186/s13102-026-01997-y) · [Dataset](https://doi.org/10.5281/zenodo.18506148)
11. **Recovery kinetics following eccentric exercise is volume-dependent** · *Journal of Sports Sciences* · 2023 · [Link](https://pubmed.ncbi.nlm.nih.gov/37864292/)
12. **Time course of recovery following resistance training leading or not to failure** · *European Journal of Applied Physiology* · 2017 · [Link](https://pubmed.ncbi.nlm.nih.gov/28965198/) · [Institutional copy](https://academica-e.unavarra.es/entities/publication/5ad590f9-8480-46a6-9e6a-f7d32c9a61fc)
13. **Temporal dynamics of the repeated bout effect on exercise-induced muscle damage: A systematic review and three-level meta-analysis** · *Frontiers in Physiology* · 28/10/2026 · [Link](https://doi.org/10.3389/fphys.2026.1815013)

*Related: **[Scientific Research](https://app.notion.com/p/437470d2ef498160bdb9e9e2c536604d)**. This is a structured capture of the Phase 2 Deep Research report with reproduced exploratory fits, not a completed data pipeline. No personal Hevy access or author communication has occurred.*
