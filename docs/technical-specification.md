# Phase 6 · Muscle Recovery Engine, technical specification v0.2

23 December 2026 · [Phases 1–6 audit](research/audit/README.md). Research specification only. No release approval. [Audit](research/phase-04-open-source.md) · [Experiments](research/phase-05-modelling.md) · [Hevy contract](spec/hevy.md) · [Visual study](spec/study.html)

## 1. Output contract and scope

A user should be able to ask which lifts shared a movement, what a named test is expected to measure at a specified time, how uncertain that is, and what changes under a plan. These questions require different evidence.

| Capability | Minimum input | Permitted result now | Promotion requirement |
|---|---|---|---|
| History | Dated set and reviewed mapping | Distinct sets, sides, roles, last observation and gaps | Exercise and anatomical review before user display |
| Everyday forecast | First working set, time, variant, comparable history, planned load and stopping instruction | Descriptive history and offline comparisons | Future sessions in independent routine training, calibrated count intervals and practical benefit |
| Test forecast | Comparable baseline, target, horizon, supported population and protocol | Offline benchmark only | Independent calibration and improvement over strong simple rules |
| Personal update | Prior comparable tests with time of availability and permitted use | Research only | Future-session improvement, uncertainty and drift gates |
| Muscle inference | Independent local probes with known sensitivity | Unknown with reason | Stable identification and external validation for that resolution |
| What-if | Snapshot, future schedule, common assumptions | Exact changes to recorded features, model deltas only in supported research conditions | Interventional evidence for any causal claim |

**Primary target for routine use.** Predict completed repetitions on the first comparable work set at a planned time, load and effort instruction. [Manual entry and optional Hevy](spec/prediction.md) supply history under the same comparability rules. Preserve provenance. Manual operation requires no account, device or network. A change of plan creates a new issue. Missing intent, unsupported conditions or unavailable calibration give a reason and no numerical forecast. Distinguish an observed count from maximum possible repetitions.

**Secondary standardised target.** Mean concentric velocity in m/s over three standardised submaximal reps at the same absolute bench load, equipment, technique, device, warm-up and intended velocity as the reference. Forecast changes at 24 and 48 h from end, with logged actual test time and a predeclared timing tolerance. Do not interpolate unsupported gaps. The load and protocol must be feasible and appropriate for the participant. Treat the test as a subsequent exposure. No extra damaging exercise prescribed. The elbow and knee studies support offline test research only. Until adequate velocity data exist, make the product useful through the overlap map and transparent missing evidence.

## 2. System boundaries

Use a **standalone deterministic library** for projection and prediction. Implement one reference in Python for numerical parity with the probes. Use array operations and established solvers offline. A thin service can host the library and a separate OAuth broker. Start with a modular deployment, transactional persistence for revision/lease consistency and a responsive web client. No requirement for a particular framework or database. A local research CLI must work without network, tracker, UI, GPU or LLM. WebAssembly or native mobile can host the same pure inference contract after profiling. Keep provider secrets on a confidential server regardless of renderer.

| Layer | Owns | Must never do |
|---|---|---|
| Research ingestion | Checksummed sources, consent/rights ledger, cohort graph, raw → parsed → derived transformations and exclusions | Join to provider identities or promote synthetic observations to evidence |
| Offline fitting and evaluation | Fold builders, fit, prior checks, scoring, signed immutable artefacts and model cards | Read OAuth data, optimise on release holdouts or expose subject rows |
| Provider boundary | Consent, per-connection encrypted token state, sync, minimal canonical projection and erasure | Feed learner or cross-user analytics |
| Core | Versioned normalisation, routing, histories, test observation links, uncertainty, scenario forks | Resolve network resources, mutate an issued forecast, make training-safety decisions |
| Client | Evidence, uncertainties, supported contrasts, anatomy and controls | Infer biological parameters from pixels or substitute a timer for missing evidence |

The research and provider domains have separate credentials, stores, jobs and retention. Enforce provenance on every dependency, including a residual computed from an independent test conditioned on provider history. If any ancestor is provider-derived, prohibit fitting and research export. Unknown origin fails closed. A reviewed, immutable independently fitted model may be loaded by the provider service only for its authorised purpose. No model selection from provider interactions. See [governance and OAuth](spec/hevy.md).

## 3. Versioned records

Transport-neutral JSON-compatible v1. Finite numbers only. Time is offset-aware RFC3339 converted to UTC for differences. Preserve original offset and precision. Studies with only relative hours use a separate bout-relative clock with named pre/post phases. Never fabricate dates. Keep stable internal identifiers, source IDs and revision IDs distinct. Every envelope carries schema version, domain, partition, unique event ID, logical ID, revision, kind, occurred time or interval, available_at, supersedes, evidence references and use permissions. Server assigns availability on receipt. Immutable revisions are retained only within applicable retention and erasure limits.

| Payload | Fields and invariants |
|---|---|
| Evidence | Study, cohort, participant pseudonym, bout, arm, intervention, citation, file hash, sheet/column/cell or device, units, transformation, licence/consent, quality and exclusions. Group rows separately carry n, statistic type, spread type, pairing and covariance availability. Never expand into pseudo-participants. |
| Variant | Stable exercise family and version, implement, support, plane, resistance direction, grip, stance, ROM, angle convention, side and match status. Unknown angle never means zero. |
| Session revision | Start, end, source version, ordered exercises and completed set IDs. Correction and tombstone replace earlier projections. No inferred order across tied sources without evidence. |
| Set | Variant version, position, side, alternating/per-side convention, reps, type, completion, load and basis (per hand, total, added, assisted, machine indication), mass unit, time precision, optional duration, distance, rest, phase timing, eccentric emphasis, target vs reported RIR, RPE scale, observed failure, velocity method and prior capacity reference. Distinguish missing, inapplicable, inferred, disputed and measured. |
| Route | Mapping revision, variant predicate, action, functional group, anatomical entity and side, movement phase, role, visual emphasis, evidence, alternatives and reviewer. Many-to-many. Never require fractions summing to one. |
| Observation | Protocol ID, variant, side, metric, native value/unit, device and estimator, timestamp, quality, baseline ID, training intent, compatible attempt criteria, censoring and intervention flags. Context observations have their own time, units and missingness reason. |
| Snapshot | As-of, available-data cutoff, ordered revision digest, mapping, model and numerical versions, baseline state, feature histories, latest eligible probes, posterior or sufficient statistics, uncertainty flags. |
| Forecast | Immutable issue ID, snapshot, scenario, target protocol and horizon, absolute time, baseline, central estimate, ordered quantiles, native units, support and calibration scope, missing inputs, domain, status and reason codes. Store paired draws or a reproducible seed and algorithm when allowed. |
| Model artefact | Training manifest, cohort exclusions, feature order/scales, parameter units and covariance, time grid, transform and bounds, versioned uncertainty calibration, supported populations and tests, metrics, numerical tolerances, dependency versions, approvals and expiry. Refuse incompatible mappings or unavailable versions. |

Reject invalid timestamps, inconsistent units, negative reps, non-finite quantities, conflicting identities, impossible annotation cycles and zero ratio denominators. Preserve unknown modalities in history with reason codes. Do not silently drop unknown workouts or impute effort. Normalise kg from explicit units only. Per-hand 12 kg for eight simultaneous bilateral reps means 24 kg total external load, eight reps and one set. Two sides and several regions still refer to one global impulse. Assisted load remains a separate direction, never a negative mass.

## 4. Operations and time

```text
validate(batch, registry) -> accepted, quarantined, reasons
project(revisions, as_of, available_by, map_version) -> snapshot
forecast(snapshot, target_spec, horizons, model_id) -> forecasts
simulate(snapshot, ordered_plans, target_spec, horizons, seed) -> paired_branches
score(locked_forecast, compatible_observation) -> loss_record
update(research_snapshot, eligible_observation, policy) -> new_snapshot
explain(forecast_or_region) -> evidence_paths, alternatives, exclusions
erase(partition, connection_epoch) -> purge_receipt
```

All reads are partition-scoped. Return a structured error for a domain violation. Unsupported forecasts are successful responses with null numerical fields. A synthetic example for a selected region follows.

```json
{
  "schema": 1, "domain": "synthetic", "id": "f-17",
  "issued_at": "2026-12-19T12:00:00Z", "available_by": "2026-12-19T12:00:00Z",
  "snapshot": "example-snapshot", "scenario": "rest", "mapping": "phase3.1",
  "target": {"entity": "pectoralis_major", "side": "L", "metric": "local_readiness"},
  "at": "2026-12-20T12:00:00Z", "horizon_h": 24,
  "status": "unsupported", "reasons": ["NO_INDEPENDENT_LOCAL_PROBE"],
  "model": null, "baseline": null, "unit": null, "estimate": null,
  "quantiles": null, "calibration_scope": null, "evidence": ["s1"]
}
```

1. Apply supersession only among records known by issue time. Bound realised history by as-of. An edited workout cannot leak into a backtest of an earlier issue. Preserve the original forecast and separately mark retrospective invalidations. A new correction invalidates caches from the earlier of its old/new effective times. Replay from the preceding valid checkpoint. Persist accepted revision, watermark and invalidation atomically. Pure replay and incremental results must agree.
2. Resolve concurrent events by explicit source sequence and pre/post semantics. Observe pre-test before loading its set. A post-test can inform the next forecast only after its own score. If ordering is unknown, collapse to a session interval or withhold the affected forecast. Unknown timezone or ambiguous DST is a data issue. Idempotent duplicates return the existing result.
3. Forecast at absolute target times. Report hours since workout and hours since issue separately. Do not use future completed reps, retrospectively known RIR, future context, full-history personal records or interventions unknown at issue. Refit preprocessing, imputations, feature selection, hyperparameters and calibration within training partitions. Historical logs collected after a test cannot simulate a timely forecast.

## 5. Numerical kernel and learning

**Stage A.** For everyday counts follow the [first-set contract](spec/prediction.md), with explicit endpoint and eligibility. For standardised measurements match test, population, protocol, time bin and baseline method. Estimate the baseline from eligible prior rested, comparable tests using a frozen robust location with recorded scatter and count, or the actual pre-test in paired experiments. Mark the method explicitly. Do not use all-time best. Keep absolute performance as the primary product label, with difference and ratio when justified. Allow above-baseline performance. For velocity and torque enforce physical support via a validated positive observation distribution, e.g. log-scale regression with small-value checks. Keep count and signed change models separate. Planned reps stopped short of failure are censored capacity, never an uncensored maximum.

Start with frozen mean/median, a zero-change rule and last comparable performance. Where earlier compatible probes exist compare offset and shrinkage conditioning as defined in [Phase 5](research/phase-05-modelling.md#2-experimental-design). Marginalise missing dimensions by selecting the observed covariance block. Use stable solves with regularisation. Singular or unsupported profiles fall back to a validated simpler rule or abstain. Never interpolate a longer horizon from a well-scoring short interval by default.

**Stage B.** For irregular sessions with real probes, for each channel g and kernel k, first propagate H(g,k) ← H(g,k) exp(−Δhours/τk), then add the features of each eligible distinct set ending now. τ is an e-fold time, half-life τ ln 2. A query decays a copy. This solves a linear impulse model without a timestep. Use exact overlap for continuous efforts. Initialise at zero only when observation coverage supports it. Represent left censoring with a burn-in flag or a training-derived prior. Unknown intervals widen uncertainty or suppress. Cap horizon by verified support.

- Direct history features start with elapsed time and count, then reps, prior same-variant relative load, rest and effort with missingness indicators. Keep performance, effort and dose observations separate. Compare recorded vs reported effort. Estimate effort error on compatible validation data. Never infer force from EMG, divide a set by the number of muscles, or multiply correlated load proxies by default.
- For action transfer construct a union of **other** sets sharing each action from the [Phase 3 ontology](research/phase-03/press.json), plus session-wide distinct sets once. Fit a regularised test-specific response to direct, shared and global histories. Compare direct-only, direct plus global, direct plus global plus other shared, and unrelated or permuted links matched for frequency. For missing technique run distinct plausible mappings. Their spread is sensitivity, not a predictive interval. Keep exposure, test sensitivity and teaching labels separate.
- Start with one pooled transient and fixed baseline. If needed, add a slowly varying exercise baseline B with innovation variance proportional to elapsed time, then a second ordered decay or delayed kernel. A candidate novelty history N decays between comparable bouts and increases after a bout. Use N immediately **before** the next event in a shrinkable dose interaction. A global component must add independent value after direct and shared histories. Do not jointly free routing gain, test sensitivity and dose scale. Inspect rank, profile likelihood, posterior dependence, prior sensitivity, simulation recovery and independent local probes before splitting groups.
- Treat soreness as a separate bounded/ordinal observation. Context variables such as sleep may be associated with readiness and scheduling. Start excluded, add one at a time with ablation and timestamps. A missing test after a difficult session may be informative. Record plans, adherence, changed load and non-response where consented. Report missingness by prior prediction and rerun sensitivity analyses with plausible worse outcomes for missed probes.

**Learning policy.** Only research-domain, authorised observations can change model parameters. Freeze the population artefact for each evaluation window. Pre-issue frozen and candidate forecasts on identical inputs. Match and score before update. Do not learn from forecasts, user plan choices, synthetic trials or non-comparable repetitions. Start by updating the observed history, then test a partially pooled random intercept before personal slopes. For a linear residual y−μ = xᵀb + ε with noise variance R, prior b ~ N(m,P), gain K=Px/(xᵀPx+R), update m←m+K(y−μ−xᵀm), P←(I−Kxᵀ)P(I−Kxᵀ)ᵀ+KRKᵀ. Learn scales offline. Add predicted observation noise to posterior variance. Handle correlated observations jointly. Estimate test noise from repeats. Test heavy-tailed alternatives, instrument switches, stale priors and drift. Revert to a frozen version when coverage or loss deteriorates. Parameter changes require repeatable independent bouts and a locked future comparison. A single rating never resets a physiological state.

**Forks.** Snapshot and draw baseline, history, parameters and uncertain inputs jointly. Share draws across plans, distinguish shared state from independent measurement noise, schedule rest as no additional exposure and include any future tests as events. Compute contrasts within paired draws before quantiles. Report horizon-specific intervals, practical-margin probabilities only when calibrated, support and omissions. Separate model-state contrasts from future noisy measurements. No writeback or training. No effect estimate for unsupported doses, sleep interventions or sparse variants. A conditional prediction is not a causal effect.

## 6. Verification and delivery gates

| Gate | Evidence required to advance |
|---|---|
| 7A · Reference implementation | Pin experiment inputs. Reproduce [CSV](research/phase-05/results.csv) to rounding with documented tolerance. Test no input, exact time units, tied pre/post, gaps, missing RPE, null vs zero, duplicated revisions, edits, tombstones, unknown variants, unilateral and assisted sets, side and parent deduplication, cross-partition rejection, erasure and replay parity. Check forecast immutability, no retrospective information and scenario branch isolation. |
| 7B · Numerical safety | Test limiting cases, superposition where linear, long gaps, tightly spaced events, ordered finite quantiles, covariance symmetry and positive semidefiniteness, seeded parity with direct summation and paired identical plans yielding zero latent contrast. Validate solver step refinement separately for nonlinear states. Reproduce signs, errors and interval coverage on simulated known parameters. |
| 8A · Prospective data | Pre-register test equipment, warm-up, units, window, training experience, intended effort and comparable loading. Measure test–retest typical error as SD of paired stable differences / √2 and investigate systematic bias. Define the smallest decision-relevant error with athletes before analysis. If probe noise obscures that difference, improve measurement or suppress. Recruit with ethics oversight and independent consent. No private logs needed for development. |
| 8B · Holdouts | Split cohorts and linked publications first, people second, time forward within person. Lock separate external study, future sessions and variant shifts. Never split rows across the same subject or train on a duplicated meta-analysis cohort. Nested tuning and separate calibration. Compare against strongest eligible simple method selected inside training, same issue dates and test opportunities. Record coverage of eligible cases including abstentions. |
| 8C · Promotion | Primary native-unit MAE with paired study/person-cluster uncertainty. Predeclare horizon, practical improvement δ and acceptable harm bounds. Require upper 95% bound of candidate minus reference MAE below −δ, no unacceptable subgroup loss, useful interval widths and non-inferior CRPS. Check RMSE, bias, likelihood and 50/80/90/95% conditional coverage with uncertainty. No universal 10% rule. Inadequate precision means research only. |
| 9 · Personal and provider | Separately beat frozen and offset on unseen future bouts for the specific target before claiming personal benefit. Estimate sample needs from independent participant-level paired loss variation, desired precision and attrition via resampling. Lock algorithm and decision thresholds before final collection. Independently pass [OAuth, consent, deletion and submission gates](spec/hevy.md). No learner in the provider path. |
| 10–11 · Experience and release | Complete visual, accessibility, comprehension, low-end device and rights tests below. Publish model cards, change logs, reproducible non-personal fixtures, failure cases and dependency inventory. Owner approval required for licence, public release and competition submission. |

**Monitoring.** Research only, track missingness, residual calibration, subgroup shift, intervention timing, data-quality exclusions and reversion triggers by version. Use separate observation and intervention studies for causal claims. For Hevy operations limit diagnostics to necessary security and availability data without workout content, tokens or cross-user training analytics. Test restore-and-delete and access expiry. No blanket production telemetry.

## 7. Visual system and performance

[Offline design study](spec/study.html) demonstrates separate evidence and teaching views. It uses published cohort summaries and the credited Phase 3 torso study. Headless Chromium passed the [scripted study check](spec/check_visual.py) at 320, 390 and 1280 CSS pixels. The check compares chart values to the CSV, switches modes and checks for overflow, script errors and the loaded anatomy plate. The mobile performance and desktop anatomy screens were visually inspected. Run with Python Playwright and a local Chromium executable on PATH. This leaves touch hardware, motion, accessibility review and user comprehension untested. No account or finished rig is connected.

- Provide persistent mode labels **Involvement**, **Performance** and **Plan**. Neutral figure with high-contrast fine contour, restrained warm categorical fills for teaching, cool comparison marks for predictions, hollow or hatched unknowns, no red/green dependence. Never use the involvement palette as a heat scale. Front/back share selection by anatomical side. Keep a labelled alternative for deep or occluded structures. Selecting a region gives linked tests and dated sets with missing inputs, never an isolated forecast by implication.
- Bind ontology version × entity × anatomical side × view to integer ID masks and separate antialiased display masks. Inspect no-hit areas, mirrored screen sides, overlap, occlusion and resolution changes against annotated fixtures. Test every ID via keyboard and touch. Offer tabular numbers, unit and date labels, screen-reader summaries, keyboard operation, visible focus, 44 px target goal, reduced motion and WCAG 2.2 AA contrast. Usability gate asks users to identify the measured test, distinguish unknown local recovery from rested, and interpret interval and plan assumptions. Redesign if safety or percentage misreadings recur.
- One reviewed incline dumbbell press clip before a library. Original or cleared surface and equipment, documented licence for editable source and export, independent references, three-quarter camera, anatomically reviewed clavicle/scapula, elbow and wrist motion, grip sockets, bench/foot contacts and corrective shapes. Sidecar binds seconds to phase and role. Verify lowering, turnarounds, contact and continuous collision, mask drift, subframes, scrubbing and loop parity after reimport and in the target runtime. Compare synchronised pre-render plus masks against a single baked GLB on mobile. Still and text fallback. [Earlier linkage](research/phase-03/README.md) tests interchange only.
- Initial engineering targets, subject to measurement on a named mid-range phone and low-end fallback, are a useful cached view within 2 s of launch, p95 local selection response under 100 ms, p95 frame time under 33 ms during scrubbing, representative 10k-event replay under 100 ms and 100 cached scalar scenario forks under 50 ms on the reference host. Measure cold and warm separately, count bytes, heap and graphics memory, document network/CPU conditions and p95 end-to-end latency. Keep sync off the interaction path. Load the atlas before optional clips. No performance claim from the desktop microbenchmark alone.

**Build order.** First deliver reproducible research ingestion and forecast/replay tests. In a separate provider sandbox prioritise review, history mapping, uncertainty language and erasure. A credible competition entry can demonstrate useful anatomy and hypothetical workload overlap without publishing unvalidated performance predictions. Advance numerical claims on the scientific gates, independently of contest timing.
