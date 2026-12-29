# Phase 1 — Scientific foundation

**Audit update.** Read the [claim audit](audit/evidence.md) first. The equations, time constants and release thresholds below remain historical proposals.

Imported from the [project Notion page](https://app.notion.com/p/437470d2ef498160bdb9e9e2c536604d) on 2026-12-15. Historical research snapshot; source claims, citations, reported values, licences and proposed equations must be independently checked before reuse. Raw dataset inspection and physiological validation are not established by this import.

[Phase 2 — Datasets & recovery parameters](phase-02-datasets-and-recovery-parameters.md)

*Scientific evidence review & engineering research · December 2026*

> **Core conclusion:** Muscle recovery is not a single measurable biological percentage. The engine should forecast exercise-specific performance relative to an individual's baseline, infer muscle-specific readiness with explicit uncertainty, and adapt its predictions using longitudinal observations. A hierarchical Bayesian state-space simulator is the proposed starting point, not a validated recovery model.

# 01 / What recovery actually means

### Defining the prediction target

Force capacity, repetition endurance, movement velocity, soreness, creatine kinase (CK), autonomic measures and perceived readiness do not necessarily recover together. Strength loss is a useful indirect marker of exercise-induced muscle damage (EIMD), not a direct measurement of structural damage. Hypertrophy is a distinct, longer-term outcome.

| Quantity | Scientific interpretation | Engine role |
| --- | --- | --- |
| Exercise-specific performance | Force, velocity at a standard load, comparable reps or strength relative to baseline | Primary measurable forecast |
| Local muscle readiness | Inferred functional contribution of a muscle | Latent state; uncertainty required |
| Systemic fatigue | Shared influences across exercises and muscle groups | Separate latent state |
| Soreness / discomfort | Subjective perceptual outcome | Secondary observation |
| Damage-like recovery debt | Indirectly inferred slower impairment | Latent construct, not tissue diagnosis |
| CK / blood biomarkers | Variable, delayed biochemical responses | Optional research channel |
| Chronic adaptation | Strength or capacity changes across weeks/months | Separate long-term state |

- [Stožer et al. (2020) — Pathophysiology of exercise-induced muscle damage](https://pubmed.ncbi.nlm.nih.gov/32672048/)
- [Appropriateness of indirect markers of muscle damage (2022) — Systematic review and meta-analysis](https://pubmed.ncbi.nlm.nih.gov/35834532/)
- [Haller et al. (2023) — Blood-based biomarkers for managing workload](https://pubmed.ncbi.nlm.nih.gov/37204619/)
- [Damas et al. (2018) — Muscle hypertrophy, damage and protein synthesis](https://pubmed.ncbi.nlm.nih.gov/29282529/)
- [Common markers of muscle damage and divergent gene expression (2024)](https://pubmed.ncbi.nlm.nih.gov/38294822/)

### Recovery trajectories differ

## 17% vs 25%

**Immediate performance decline**

Peak torque fell 17% and total work 25% after eight bench-press sets to failure in 26 trained men. Peak torque recovered by 96 h; total work had not.

## 24 h vs 48 h

**Different recovery markers**

In 10 trained men, HRV was no longer significantly different from baseline at 24 h, neuromuscular markers at 48 h, while perceived recovery remained impaired at 48 h.

[ Ferreira et al. (2017) — Dissociated recovery of peak torque and total work](https://pubmed.ncbi.nlm.nih.gov/28595855/) · [Flatt et al. (2019) — HRV, neuromuscular and perceptual recovery](https://pubmed.ncbi.nlm.nih.gov/31635206/)

*Limitations:* Small samples, specific protocols, and group means. A non-significant difference from baseline is not proof of complete recovery. These results cannot be assigned universally to every muscle or individual.

> **There is no scientifically defensible universal 48-hour timer or literal muscle recovery percentage.** Forecast a defined observable outcome instead.

# 02 / Physiological evidence

### Effort, volume and training dose

- **Morán-Navarro et al. (2017):** 10 trained men performed squat and bench press under 3×5, 6×5 and 3×10 protocols at a 10RM load. The failure condition produced greater acute impairment and slower recovery over 24–48 h than the volume-matched 6×5 condition. [Study](https://pubmed.ncbi.nlm.nih.gov/28965198/) · DOI: 10.1007/s00421-017-3725-7.
- **Refalo et al. (2023):** Randomised crossover in 24 trained adults (12 men and 12 women), six bench-press sets at 75% 1RM to failure, 1 RIR or 3 RIR. Fixed-load lifting velocity was assessed acutely, at 24 h and 48 h. Supports an effort-sensitive dose model. [Study](https://pubmed.ncbi.nlm.nih.gov/36752989/)
- **2025 systematic review:** 51 studies examined relative load, proximity to failure and volume; greater fatigue is associated with longer sets, greater volume and closer proximity to failure, with interactions among these factors. [Review](https://pubmed.ncbi.nlm.nih.gov/40644670/) · DOI: 10.1519/JSC.0000000000005194.
- Set organisation, load and velocity loss can influence recovery independently of a crude tonnage total. [Different set configurations (2020)](https://pubmed.ncbi.nlm.nih.gov/30036284/) · [Loading magnitude and velocity loss (2019)](https://www.mdpi.com/2075-4663/7/3/59)

### Eccentric exposure, muscle length and novelty

Unaccustomed lengthening contractions can produce prolonged force impairment, soreness and other damage-associated symptoms. A volume experiment compared 75, 150 and 300 intensity-matched eccentric contractions and followed outcomes to 192 h; soreness and joint ROM changes were dose-dependent during the first 48 h.

- [Hody et al. (2019) — Eccentric muscle contractions: risks and benefits](https://pubmed.ncbi.nlm.nih.gov/31130877/)
- [Recovery kinetics following eccentric exercise is volume-dependent (2023)](https://pubmed.ncbi.nlm.nih.gov/37864292/)
- [Joint-angle-specific recovery at short and long muscle lengths (2024)](https://pubmed.ncbi.nlm.nih.gov/38450425/)
- [Greater eccentric muscle damage with larger ROM (2016)](https://pubmed.ncbi.nlm.nih.gov/27601784/)

Muscle-length and eccentric exposure are plausible features, but no universal numeric multiplier is established for ordinary gym exercises.

### Repeated-bout effect

A 2026 three-level meta-analysis of 35 studies reports attenuation of impairment after prior eccentric exposure. Pooled standardised effects (Hedges' g, 95% CI):

| Outcome | g | 95% CI |
| --- | --- | --- |
| Maximal voluntary contraction (MVC) | +1.18 | 0.91 to 1.45 |
| Delayed-onset muscle soreness (DOMS) | −1.37 | −1.70 to −1.05 |
| Creatine kinase (CK) | −0.91 | −1.33 to −0.50 |

Largest observed protective estimates for MVC and DOMS occurred at 72 h. These are standardised group effects, not percentage improvements or individual recovery constants.

[Yu et al. (2026) — Temporal dynamics of the repeated bout effect](https://pubmed.ncbi.nlm.nih.gov/43016582/) · DOI: 10.3389/fphys.2026.1815013.

**Engine implication:** Incorporate prior exposure and exercise novelty, potentially with a slowly evolving protective state. Learn its contribution only where data support it.

### Sleep, nutrition and human variation

Sleep manipulation may influence performance and recovery; the 2026 review includes 15 intervention studies with heterogeneous populations and protocols. Treat sleep as an uncertain contextual feature, not an automatic fixed recovery bonus. [Sleep manipulation systematic review (2026)](https://link.springer.com/article/10.1186/s13102-026-02218-2)

A review of 29 protein-supplementation studies reported benefits for some force measures but not soreness. Isometric MVC at 96 h: g = 0.563 (95% CI 0.232–0.894); isokinetic MVC at 24, 48 and 72 h: g = 0.639, 0.447 and 0.569 respectively. [Pearson, Hind & Macnaughton (2022 online; 2023 issue)](https://www.nature.com/articles/s41430-022-01250-y)

A short-term glycogen-resynthesis review (29 trials; 246 participants) supports carbohydrate consumption compared with non-nutrient control during recovery of up to eight hours. Adding protein to sufficient carbohydrate did not show a significant additional glycogen benefit. Glycogen findings do not directly establish resistance-training performance forecasts. [Carbohydrate and protein meta-analysis (2021)](https://pubmed.ncbi.nlm.nih.gov/33507402/)

Training experience, age, sex and individual biology contribute to heterogeneity. Adult-derived estimates should not be assumed to transfer to adolescents or older adults. A recovery study in 10 trained men found limited stability of individual muscle-group recovery estimates when context varied. [Stability of a practical measure of recovery (2006)](https://pubmed.ncbi.nlm.nih.gov/17194226/) · [Older adults scoping review (2023)](https://pubmed.ncbi.nlm.nih.gov/37395837/)

### Evidence matrix

| Factor | Proposed treatment | Evidence for relevance |
| --- | --- | --- |
| Proximity to failure | Nonlinear dose modifier | High |
| Set and repetition volume | Accumulating exposure | High |
| Relative load, density, duration | Interactions rather than tonnage alone | Moderate–high |
| Eccentric load | Slower recovery component | High for unaccustomed exercise |
| Long muscle length / ROM | Optional metadata | Moderate, task-dependent |
| Prior exposure / repeated-bout effect | Novelty/protection state | High for eccentric protocols |
| RIR estimation error | Noisy observation, not exact truth | High |
| Soreness | Separate observation channel | High for dissociation from functional recovery |
| CK | Optional research marker | High variability |
| Sleep | Context feature, shrink towards zero initially | Moderate |
| Protein | Optional context, outcome-specific | Moderate |
| Carbohydrate | Context for glycogen-heavy workloads | High for glycogen; indirect for readiness |
| Age, sex, training history | Population variation and model transportability | Moderate |

RIR accuracy can improve through practice. [Wiedenmann et al. (2026) — Trainability of RIR estimation](https://link.springer.com/article/10.1186/s13102-026-01997-y). CK variability is substantial. [CK review (2025)](https://pubmed.ncbi.nlm.nih.gov/40520657/)

*Evidence ratings are qualitative assessments for modelling relevance, not formal GRADE ratings or proof of specific coefficients.*

# 03 / Mathematical engine

### Architecture decision (proposed)

Start with simple, interpretable baselines; graduate to a hierarchical Bayesian state-space model only when justified by data.

| Approach | Strength | Limitation |
| --- | --- | --- |
| Fixed time since workout | Transparent baseline | Ignores dose, people and muscle interactions |
| Single exponential fatigue | Simple and identifiable | Cannot distinguish multiple recovery mechanisms |
| Banister fitness–fatigue | Separates positive adaptation and negative fatigue | Sensitive to load definitions; limited local detail |
| Multi-compartment state space | Local/systemic and fast/slow separation | Latent states may be unidentifiable |
| Hierarchical Bayesian model | Partial pooling, uncertainty and personal learning | Requires priors, data and calibration |
| Hybrid ML residual model | May learn unexplained nonlinearities | Data hungry; overfitting risk |
| Monte Carlo | Propagates uncertainty through scenarios | A simulation method, not validation or causal identification |

Scientific foundations: [Banister-style training model tutorial (2013)](https://journals.physiology.org/doi/full/10.1152/advan.00078.2011) · [Bayesian inference of the impulse-response model (2023 online; 2024 issue)](https://www.tandfonline.com/doi/full/10.1080/24748668.2023.2268480) · [Training-load quantification comparison (2021)](https://pubmed.ncbi.nlm.nih.gov/33691278/) · [Phenomenological MVIC model (2018)](https://pubmed.ncbi.nlm.nih.gov/30182186/) · [Isometric loading optimisation model (2020)](https://link.springer.com/article/10.1007/s12283-020-00337-8)

### Latent states

- A(m,t): fast local fatigue.
- D(m,t): slow damage-like recovery debt.
- N(m,t): novelty/repeated-bout susceptibility.
- G(t): shared systemic fatigue.
- B(e,t): chronic exercise-specific performance capacity.

A, D, N and G are dimensionless model constructs. B and observed performance use a consistent metric or normalisation. Time intervals and decay constants use the same units, preferably hours for acute states. Start with fewer states if the data cannot distinguish them.

### Candidate transition equations

$$
A_{m,t+\Delta}=A_{m,t}e^{-\Delta/\tau_{A,m}}+\beta_{A,m}u_{m,t}
$$

$$
D_{m,t+\Delta}=D_{m,t}e^{-\Delta/\tau_{D,m}}+\beta_{D,m}u_{m,t}\phi_{\mathrm{ecc}}\phi_{\mathrm{length}}\phi_{\mathrm{novelty}}
$$

$$
G_{t+\Delta}=G_te^{-\Delta/\tau_G}+\beta_G U_t+\gamma^\top z_t
$$

Here u is local training exposure, U whole-session exposure, z optional context, beta dose sensitivity, tau positive decay constant and phi modifiers. These equations are illustrative end-of-step impulse updates; use exact event timestamps, define the novelty transition and chronic capacity evolution explicitly, and enforce nonnegative fatigue states. Context effects must respect bounds. A purely decaying slow state cannot reproduce every delayed secondary decline; test a delayed-rise compartment or convolution if the observations support it.

### Training exposure and anatomy

$$
u_{m,s}=w_{e,m}\,q(\mathrm{load})\,r(\mathrm{reps})\,f(\mathrm{RIR})\,d(\mathrm{duration,rest})
$$

Use relative load, repetitions, effort and density, with learned or constrained transformations rather than invented multipliers. Treat RIR as uncertain and avoid double-counting correlated exposure features. Accumulate across sets and sessions. Track equipment, ROM, contraction type and exercise novelty when available.

> Exercise → joint actions → prime movers and synergists → muscle exposure → latent fatigue → predicted exercise performance.

Exercise weights should be auditable and uncertain. Do not assign arbitrary percentages such as 70% chest / 20% triceps / 10% delts. OpenSim can support biomechanical context; OpenCap could later supply kinematics. Neither measures post-workout recovery directly.

### Observation model

$$
y_{e,t}=B_{e,t}-\sum_m w_{e,m}(\lambda_A A_{m,t}+\lambda_D D_{m,t})-\lambda_G G_t+\epsilon_{e,t}
$$

Predict a normalised observable such as fixed-load velocity or comparable rep performance. Distinguish strength adaptation from temporary impairment. Use observation-specific links and noise; soreness should have a separate observation model. Exercise-level observations may not uniquely identify individual muscle fatigue: constrain load mappings, pool related states and expose uncertainty rather than claiming anatomical precision.

### Initial prior support (proposed, not measured constants)

| Parameter | Broad initial support | Rationale |
| --- | --- | --- |
| Fast fatigue time constant | Hours to roughly one day | Acute impairment often diminishes substantially by the next day |
| Slow component time constant | Roughly 1–4+ days, upper tail | Some damage protocols show prolonged impairment |
| Novelty / protection | Weeks | Repeated-bout effect persists between sessions |
| Chronic adaptation | Weeks to months | Longitudinal training/detraining evidence |
| Context coefficients | Regularise strongly towards zero | Heterogeneous evidence and confounding |

These are exploratory prior scales, not half-lives established by the cited studies. Fit positive distributions (e.g. log-normal), run prior-predictive checks and sensitivity analyses, and report the distinction between a decay time constant and time to baseline. Avoid estimating every muscle's decay and sensitivity separately without sufficient observations.

### Counterfactual simulation

$$
p(x_{t+h}\mid D_t,a)=\int p(x_{t+h}\mid x_t,\theta,a)\,p(x_t,\theta\mid D_t)\,d x_t\,d\theta
$$

Sample the current state and parameters jointly, then propagate a candidate workout/rest schedule. Compare distributions for different load, RIR, rest intervals and timing. Report assumptions: these are model-based scenarios, not proven causal effects or injury-prevention advice.

*Scientific boundary:* Published acute fatigue models motivate the structure; the proposed multi-day equations and parameters must earn their validity through testing.

# 04 / Datasets and population calibration

> **Main blocker:** The research did not identify a large open dataset combining set-level resistance-training records, RIR, contextual inputs and serial muscle-specific performance across multiple recovery days. Initial population calibration should use heterogeneous human studies and evidence-constrained priors, not a giant pretrained neural network.

| Dataset | Population / variables | Use and access |
| --- | --- | --- |
| [High-intensity intermittent exercise meta-analysis data](https://zenodo.org/records/24657882) | 24 studies, 193 effect sizes; MVC, CMJ, soreness, CK immediately and at 24/48/72 h | Aggregate data and R code; temporal priors, not individual resistance-training data. Indexed record; file access/licence needs confirmation. |
| [Northampton eccentric resistance training](https://pure.northampton.ac.uk/en/datasets/dataset-for-a-comparison-of-once-vs-twice-weekly-eccentric-resist/) | Older adults, 12 weeks; strength, function, structure, work, RPE, soreness | Public spreadsheet; chronic dose/adaptation, not hourly recovery. CC BY reported. |
| [Northampton detraining follow-up](https://pure.northampton.ac.uk/en/datasets/effects-of-detraining-on-neuromuscular-function-and-structural-ad/) | 21 completers; 6/12-week detraining measures | Public spreadsheet; chronic capacity decay. CC BY reported. |
| [RIR trainability dataset](https://doi.org/10.5281/zenodo.18506148) | 26 younger/older adults across six sessions; RIR estimates and actual failure | Useful for observation noise; associated paper and catalogue verified, direct file access not confirmed. CC BY 4.0 reported. |
| [Velocity loss and completed repetitions](https://zenodo.org/records/15556672) | Postmenopausal women; bench press and leg press | Open record; acute effort mapping, limited population transfer. |
| [Older men training/detraining/retraining](https://data.mendeley.com/datasets/tcxsp69jbd/1) | Study: 30 older men plus 10 controls; 12-week phases, strength, power and biopsy subset | Chronic adaptation; CC BY 4.0 reported. |
| [Human muscle training/detraining/retraining](https://data.mendeley.com/datasets/s677jds6t2/1) | 1RM, thickness, fibres and myonuclei | Figure-related data; chronic adaptation. Check version 2 and licence before importing. |
| [Central European fitness dataset](https://www.nature.com/articles/s41597-026-07094-6) | 128 adults, 63 men/65 women, age 18–40; fitness and body composition | Cross-sectional baseline reference; [OSF DOI](https://doi.org/10.17605/OSF.IO/EFD2M). Reported research-use restriction; no commercial reuse without permission. |
| [PERSIST](https://zenodo.org/records/7437230) | 12 trained young men, flywheel squats; IMU, ECG, MoCap, HRV and RPE | Restricted files; request approved access; within-session effort rather than multi-day recovery. |

Associated studies: [Northampton training RCT (2024)](https://pubmed.ncbi.nlm.nih.gov/38671049/) · [Detraining follow-up (2024)](https://pubmed.ncbi.nlm.nih.gov/39172298/) · [Blocquiaux et al. (2020)](https://pubmed.ncbi.nlm.nih.gov/32017951/) · [RIR estimation (2026)](https://pubmed.ncbi.nlm.nih.gov/42632893/).

### Data pipeline

1. Create a provenance manifest: study ID, version, source, licence, subjects, protocol, units, observation timestamps, missingness and allowed use.
2. Separate individual observations, aggregate statistics and synthetic test fixtures.
3. Harmonise outcome definitions without equating CK, MVC, velocity and endurance.
4. Estimate population priors; account for protocol and study-level variation and avoid duplicate cohorts across meta-analyses and primary data.
5. Reserve independent subjects, studies and future sessions for validation.

Synthetic data is appropriate for testing code, parameter recovery, event handling and failure modes, never for proving physiological prediction accuracy.

**Research direction:** Literature and meta-analysis → population priors → personal calibration. A genuinely useful later contribution could be a consented, standardised longitudinal human dataset.

# 05 / Self-learning system

### Individual calibration

$$
\theta_i\sim\mathcal N(\mu_\theta,\Sigma_\theta)
$$

Use a hierarchical distribution on unconstrained parameter scales (e.g. log time constants) and transform to valid physiological ranges. Partial pooling borrows information from population data while gradually learning user-specific behaviour.

[Bayesian load–repetitions-to-failure modelling (2022 online; 2023 issue)](https://pubmed.ncbi.nlm.nih.gov/35703009/) supports subject-specific performance relationships; it is not validation of recovery prediction.

### Feedback loop

> Workout events → forecast with uncertainty → observe comparable performance → calculate forecast error → update posterior → evaluate next forecast.

$$
e_k=y_k-\widehat y_{k\mid k-1}
$$

- **Cold start:** Wide uncertainty, population priors and known training history; do not claim a personal recovery rate yet.
- **Comparable probes:** Fixed-load velocity, repeated performance under comparable load and effort, or an exercise-specific strength estimate that accounts for RPE/RIR and equipment changes.
- **Robust updates:** Persistent errors may support changes in fatigue sensitivity or decay; a single outlier should not radically change physiology. Student-t or mixture observation noise is a candidate.
- **Learning rates:** Baseline capacity can drift faster than recovery parameters; anatomical mappings should change only with strong evidence.
- **Missingness:** Marginalise or explicitly model unknown sleep/effort; never silently assume normal values. Track uncertainty across gaps.
- **Leakage prevention:** Immutable forecasts created before the observation, rolling-origin evaluation, and no retrospective features available only after the target time.
- **Identifiability:** Use partial pooling, informative constraints, sensitivity checks and simplification when several parameter combinations fit equally well.
- **Uncertainty:** Separate uncertainty about parameters from inherent session-to-session variation. Validate predictive intervals empirically.

Illustrative output, not an actual result: expected comparable performance −3.8% relative to current baseline; 80% predictive interval −9.1% to +1.4%.

A model can update continuously without being demonstrably more accurate. Show improvement against frozen population parameters prospectively before claiming the benefit of self-learning.

# 06 / Open-source foundations

| Project | Licence | Reuse and limitation |
| --- | --- | --- |
| [MiroFish](https://github.com/666ghj/MiroFish) | AGPL-3.0 | Scenario management, persistent simulation state, reporting and lifecycle as architecture references. Social LLM agents do not model physiology. |
| [OASIS](https://github.com/camel-ai/oasis) | Apache 2.0 | Permissive social simulation infrastructure; selectively reuse utilities only if justified. |
| [MyoSuite](https://github.com/MyoHub/myosuite) | Apache 2.0 | MuJoCo musculoskeletal environments, motor-unit fatigue and recovery wrappers; mainly acute mechanics, not multi-day validation. |
| [OpenSim Core](https://github.com/opensim-org/opensim-core) | Apache 2.0 | C++/Python biomechanics, inverse kinematics/dynamics and muscle models; useful for anatomy, not a readiness predictor. |
| [rtSD](https://github.com/JacobBowie/rtsd) | MIT | Fitness/fatigue/signal system dynamics, scenario building and seven-test structural plausibility validator; defaults require empirical calibration. |
| [OpenCap Core](https://github.com/opencap-org/opencap-core) | Apache 2.0 | Optional later video-derived kinematics; unnecessary for initial engine. |

### Reuse boundary

- MiroFish: study the [simulation runner](https://github.com/666ghj/MiroFish/blob/main/backend/app/services/simulation_runner.py) and independently implement state, scenarios, seeds, event history, execution lifecycle and report interfaces. Direct derivative code would need AGPL compliance, including applicable network-source obligations. [Licence](https://github.com/666ghj/MiroFish/blob/main/LICENSE)
- MyoSuite: examine its FatigueWrapper and motor-unit fatigue tutorial/documentation. [Repository](https://github.com/MyoHub/myosuite) · [Licence](https://github.com/MyoHub/myosuite/blob/main/LICENSE).
- OpenSim: study its APIs and musculoskeletal models; check separately licensed third-party components and assets.
- rtSD: examine ODE/event skeleton and reference-mode tests, not default constants as scientific truth.

Maintain upstream commit IDs, attribution, NOTICE files, dependency and data provenance; decide our own licence only after auditing actual copied components. Apache 2.0 remains a proposal.

# 07 / Validation and release gates

### Structural tests

- With no input, fast fatigue should decay; any delayed rise of slow fatigue must be explicitly modelled and empirically justified.
- Greater dose or closer proximity to failure should not implausibly reduce immediate fatigue under otherwise comparable conditions.
- Repeated exposure may attenuate damage-like impairment; chronic changes operate on slower timescales.
- Test numerical stability, extreme inputs, missing data, reproducibility and uncertainty propagation.
- Do not mistake structural plausibility or a passing synthetic test for biological validity.

### Human-data validation

| Holdout | Question |
| --- | --- |
| Subject/study holdout | Does the population model generalise to unseen people and protocols? |
| Future-time holdout | Does personal learning improve later forecasts? |
| Exercise holdout | Can related exercise history improve predictions for unseen exercises? |
| Protocol shift | Does calibration survive changes in load, volume or RIR? |

Compare last observed performance, a fixed-time rule, single exponential/volume model, classic fitness–fatigue, mixed-effects regression and the full hierarchical state-space model. Score continuous outcomes with MAE/RMSE; score distributions with CRPS or log predictive density, empirical coverage and interval width. Report stratified results and uncertainty in metric differences. Random row splits can leak participant and time information.

### Proposed acceptance gates

- Aim for at least 10% lower MAE than the strongest simple baseline on independent subject holdouts; assess confidence intervals and sample adequacy.
- Personal updating should beat frozen population parameters on future-time holdouts.
- A nominal 90% predictive interval should attain approximately 85–95% empirical coverage with useful interval width; quantify sampling uncertainty.
- Ablate RIR, novelty and contextual features individually; retain complexity only with credible out-of-sample benefit.
- Publish failures and calibration results; do not label a precise biological recovery percentage or imply clinical validation.

These are proposed engineering targets, not results or scientific thresholds.

### Prospective personal study

Predefine repeatable, safe, submaximal performance probes, metrics and test timing; timestamp forecasts before observations; score each prediction before updating. Compare ordinary training/rest patterns, and only vary protocols within safe training limits. A controlled study with other participants would require appropriate consent and ethical oversight. Avoid extra damaging or maximal exercise simply to collect data.

# 08 / Implementation roadmap

> **Minimum scientifically defensible engine:** A standalone, uncertainty-aware resistance-training performance forecaster that beats simple baselines and learns from comparable observations. Expand muscle-level resolution only after it is supported by evidence.

| Stage | Deliverable |
| --- | --- |
| A — Kernel | Anatomy ontology, canonical data schema, event simulator, fast/slow candidate model, structural tests, parameter provenance |
| B — Population | Import research data; fit and check hierarchical priors, benchmark simple models first |
| C — Personal | Online posterior update, observation quality, drift and predictive checks |
| D — Scenarios | Monte Carlo propagation of future sessions and rest; compare forecast distributions |
| E — Context | Evaluate optional sleep and nutrition signals with ablations |
| F — Hevy | Separate adapter after core is mature; protect credentials and verify terms |
| G — Interface | Front/back muscle map, uncertainty-aware heatmaps, exercise contribution and forecast timelines |

### Canonical schema

```txt
UserProfile: user_id, biological_context_optional, training_age, model_version
ExerciseDefinition: exercise_id, movement_pattern, muscle_links[], equipment, ROM_metadata, eccentric_metadata
Workout: workout_id, started_at, ended_at, sets[]
Set: exercise_id, set_index, weight_kg, reps, RPE_or_RIR, set_type, duration_optional, velocity_optional
Observation: timestamp, exercise_id, metric_type, value, units, baseline_reference, quality, provenance
Context: date, sleep_duration_optional, sleep_quality_optional, soreness_by_muscle_optional, nutrition_optional, illness_optional
LatentStatePosterior: timestamp, muscle_id, fast_fatigue, slow_fatigue, novelty, systemic_state, uncertainty
Forecast: created_at, horizon, scenario_id, predictive_samples, model_version
```

### Model-centric API (proposed)

```txt
POST /events/workout
POST /observations/performance
POST /observations/context
GET  /state/{timestamp}
POST /simulate
GET  /forecast/{scenario}
GET  /model/provenance
```

### Hevy integration and data governance

[Hevy developer documentation](https://developers.hevy.com/) and [authentication](https://developers.hevy.com/authentication) describe workout access, exercise templates, routines, personal keys, OAuth and workout webhooks. Map available weights, repetitions and RPE into the canonical schema, rather than making Hevy the core data model.

[Hevy API developer terms](https://developers.hevy.com/terms) prohibit certain cross-user analytics and AI model training/improvement with Hevy data; the terms explicitly exclude personal API keys accessing only their generating account. This does not automatically authorise every public integration. **For a public app, obtain clarification/approval before any personal calibration that could constitute model improvement, not just pooled training.** Use research datasets and separately consented data for population fitting. No personal API access is required at this stage.

# 09 / Open research questions

| Question | Needed evidence |
| --- | --- |
| Can compound-lift performance identify individual muscle states? | Multiple independent tasks, biomechanical constraints and/or direct local measurements |
| Are individual decay constants stable across training cycles? | Repeated comparable probes over time |
| Does RIR add value beyond load, reps and velocity? | Held-out ablation with measurement-error modelling |
| Does sleep add predictive value? | Timestamped context and independent forecast validation |
| How transferable are recovery parameters between exercises? | Exercise and protocol holdouts |
| Do eccentric/long-length modifiers improve ordinary training forecasts? | Controlled and ecologically realistic comparisons |
| How does repeated-bout protection decay during inactivity? | Longitudinal repeated-exposure data |

> **Defensible eventual claim:** An open-source probabilistic resistance-training recovery simulator that forecasts future exercise performance, represents uncertainty, adapts from longitudinal prediction errors and exposes the scientific provenance of its assumptions.

**Established:** Recovery markers dissociate; effort, dose and previous exposure influence impairment and recovery.

**Plausible:** A structured statistical model can exploit these relationships, and partial pooling can support individual calibration.

**Unproven:** Accuracy of our engine, direct muscle-by-muscle measurement, superiority of the proposed architecture, clinically validated readiness, or reliable injury prediction.

# 10 / Reference index and verification

*Review date: 15 December 2026. Sources were cross-checked against publisher, PubMed, repository or catalogue records where accessible. Some direct opens returned browser challenges or tool-access errors; indexed records and alternate citations were checked instead. This is not a full-text replication or independent verification of every dataset file. Restricted and untested downloads are explicitly flagged. All formulas and release gates are proposed, not established results.*

### Recovery and physiology

1. [Pathophysiology of exercise-induced muscle damage (2020)](https://pubmed.ncbi.nlm.nih.gov/32672048/)
2. [Indirect markers of muscle damage — meta-analysis (2022)](https://pubmed.ncbi.nlm.nih.gov/35834532/)
3. [Blood-based biomarkers (2023)](https://pubmed.ncbi.nlm.nih.gov/37204619/)
4. [Muscle damage and protein synthesis in hypertrophy (2018)](https://pubmed.ncbi.nlm.nih.gov/29282529/)
5. [Failure vs non-failure recovery (2017)](https://pubmed.ncbi.nlm.nih.gov/28965198/)
6. [Dissociated peak torque and total work recovery (2017)](https://pubmed.ncbi.nlm.nih.gov/28595855/)
7. [HRV and neuromuscular recovery (2019)](https://pubmed.ncbi.nlm.nih.gov/31635206/)
8. [RIR and neuromuscular fatigue (2023)](https://pubmed.ncbi.nlm.nih.gov/36752989/)
9. [Proximity to failure, intensity and volume review (2025)](https://pubmed.ncbi.nlm.nih.gov/40644670/)
10. [Recovery with different set configurations (2020)](https://pubmed.ncbi.nlm.nih.gov/30036284/)
11. [Eccentric contraction risks and benefits (2019)](https://pubmed.ncbi.nlm.nih.gov/31130877/)
12. [Eccentric recovery dose dependence (2023)](https://pubmed.ncbi.nlm.nih.gov/37864292/)
13. [Muscle length and neuromuscular recovery (2024)](https://pubmed.ncbi.nlm.nih.gov/38450425/)
14. [Eccentric range of motion and damage (2016)](https://pubmed.ncbi.nlm.nih.gov/27601784/)
15. [Repeated-bout effect three-level meta-analysis (2026)](https://pubmed.ncbi.nlm.nih.gov/43016582/)
16. [Sleep manipulation systematic review (2026)](https://link.springer.com/article/10.1186/s13102-026-02218-2)
17. [Protein supplementation meta-analysis (2022/2023)](https://www.nature.com/articles/s41430-022-01250-y)
18. [Carbohydrate/protein and glycogen resynthesis (2021)](https://pubmed.ncbi.nlm.nih.gov/33507402/)
19. [Trainability of RIR estimation (2026)](https://pubmed.ncbi.nlm.nih.gov/42632893/)
20. [Common damage markers and gene expression (2024)](https://pubmed.ncbi.nlm.nih.gov/38294822/)
21. [CK variability (2025)](https://pubmed.ncbi.nlm.nih.gov/40520657/)
22. [Resistance recovery in older adults (2023)](https://pubmed.ncbi.nlm.nih.gov/37395837/)
23. [Stability of practical recovery measurement (2006)](https://pubmed.ncbi.nlm.nih.gov/17194226/)
24. [Loading magnitude and velocity loss (2019)](https://www.mdpi.com/2075-4663/7/3/59)

### Mathematical modelling

25. [Mathematical modelling of athletic training and performance (2013)](https://journals.physiology.org/doi/full/10.1152/advan.00078.2011)
26. [Bayesian impulse-response inference (2023/2024)](https://www.tandfonline.com/doi/full/10.1080/24748668.2023.2268480)
27. [Training load quantification and fitness-fatigue (2021)](https://pubmed.ncbi.nlm.nih.gov/33691278/)
28. [Phenomenological MVIC model (2018)](https://pubmed.ncbi.nlm.nih.gov/30182186/)
29. [Isometric loading optimisation (2020)](https://link.springer.com/article/10.1007/s12283-020-00337-8)
30. [Bayesian relationship between load and repetitions (2022/2023)](https://pubmed.ncbi.nlm.nih.gov/35703009/)

Dataset, repository and API references are linked directly in sections 04, 06 and 08. Before importing data, validate each actual download, data dictionary, version, licence and intended use.
