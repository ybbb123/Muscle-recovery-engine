# Phase 7 · Offline prediction and simulation engine

Version 0.7.0 · [Research decisions](research/audit/README.md) · [Target definitions](spec/prediction.md) · [Phase 6 design](technical-specification.md)

This reference implementation answers three questions separately. What happened on comparable first sets? What could a frozen reference panel predict for a named strength test? How would a proposed session change the exposure history? A synthetic mode shows how uncertain model assumptions propagate to performance. **No output is validated for training decisions.** No wearable, tracker account, network service, LLM or GPU is needed at runtime.

## Start with the examples

In the repository root, use Python 3.11 or newer. The tested environment used CPython 3.12.16 and NumPy 2.3.5.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
recovery examples/request.json --manual-csv examples/sets.csv
recovery examples/manual.json
recovery examples/simulation.json
python -m unittest
```

The console command also accepts JSON on stdin. The equivalent source invocation is `python -m recovery`. Output is JSON on stdout. Rejected input returns exit code 2 with an error on stderr. Unsupported scientific requests return an issue with null estimate and reason codes.

- [Manual CSV](../examples/sets.csv) and [request](../examples/request.json) describe three fictitious first work sets, 6, 9 and 8 reps with 12 kg per hand under a declared 2 RIR instruction. [Nested JSON](../examples/manual.json) encodes the same facts. Both give an offline baseline of 8 with a historical range of 6–9. That range describes three past observations. It is not a calibrated prediction interval.
- [Simulation](../examples/simulation.json) contains invented coefficients and observations exclusively for software tests. At 48 h, rest vs one planned set gives medians 10 vs 8 reps and central 90% simulated ranges 5–16 vs 4–14 on the tested environment. At 72 h, medians are 10 vs 9. The median paired change in the underlying rate is −1.185 then −0.459. Quantiles of differences can differ from differences of medians. No effect size here comes from a human study.
- Edit the request target and times separately from the observations. Replacing a proposed 12 kg per hand with 12 kg total makes those sets incomparable. Add another session to a manual plan to see the recorded exposure difference. The engine withholds an unsupported dose response.

## Interchange contract

Use [the complete example](../examples/manual.json) as the version 1 wire format. No provider-specific field enters the numerical routines.

| Field | Meaning |
|---|---|
| schema, scope | Integer 1. Scope binds domain, opaque participant or connection partition and nonnegative epoch, initially 0. Domains are manual, research, synthetic and provider. Identity, rights, provenance and availability must be authenticated by the caller. |
| as_of, available_by | Forecast issue and optional information cutoff, defaulting to issue. RFC3339 with Z or explicit offset, seconds and up to six fractional digits. UTC differences account for offset changes. Reject local time without an offset. |
| revisions | Whole-session revisions with matching scope, stable id, increasing positive integer revision, available_at and session. Availability is first knowledge, including backfill delay. Use null session for a tombstone. A higher revision is authoritative even if delivered first. Keep IDs stable when reordering. |
| session | id, start, end, timing and ordered sets. Exact set times lie within bounds. For session_proxy use the session end for every set and preserve the earliest bound. Exact order within a timestamp comes from the list. Overlapping session intervals cause abstention. |
| set | Unique id in session, at, kind, protocol, status and value. Kinds are warmup, work, drop, test and unknown. Status completed means observed protocol adherence, including an actual attempt for zero reps. Use censored, interrupted, unverified or missing otherwise. Only missing takes null value. RPE on a 0–10 scale and reported_rir are optional. An RPE is never silently converted into remaining reps. |
| protocol | variant plus versioned protocol identifier binding equipment, technique, preceding work, warm-up, device and attempt definition. Declare side L, R, both or unknown. Mass unit kg or lb. Basis total, per_hand, added, assisted, machine, bodyweight or unknown. Use null unit and load for unweighted bodyweight or absent information. Convert pounds with 0.45359237 and compare kg within 10⁻⁸ only on like bases. Assistance is a positive magnitude. |
| endpoint | reps uses rir with required target_rir, failure, cap or unknown. Keep the count integer. A capped set or uncertain stop cannot identify maximum capacity. velocity in m/s and torque in N·m require positive values, kind test and endpoint test. |
| request | Target protocol and increasing absolute times strictly after issue. Optional tolerance_hours applies to scoring only. The supplied tau_hours sets an exposure sensitivity, with no physiological default. mapping includes a version and links by variant. The [press example](research/phase-03/press.json) is a hypothesis. Supply reviewed alternatives to study sensitivity. |
| plans | Map names to future session arrays. Rest is automatic. Each plan starts after issue, uses distinct session IDs, has exact nonoverlapping bounds and ends before the final target. No target may lie inside a planned session. Planned rows have no outcomes or reported effort. Optional planned_reps is intent. Different target times are alternative readings of one plan. If a test is actually performed, include its exposure explicitly before a later target. |

For CSV, copy the header exactly. Use one row per observed set in order, repeated session metadata, blank optional cells and decimal points. CSV represents exact manual entries only. Unknown/custom variants stay in history. Map or adjudicate duplicates and uncertain cross-source links before ingestion. Never merge partitions or copy provider-derived observations into manual or research history.

## Replay, scoring and erasure

The default store is in memory. For local persistence use `recovery --db /private/path/history.sqlite examples/manual.json` with a private directory and restrictive permissions. The DB is unencrypted. The CLI runs the entire ingest and forecast inside one SQLite transaction. Any conflicting duplicate or failed request rolls back the batch. Replaying identical canonical records is idempotent. The receipt describes ingestion, including revisions beyond the requested cutoff. It is excluded from forecasting. These are offline tools with caller-supplied times, not a trusted multi-user service.

At issue the highest known revision for each logical session wins. Corrections moving a session invalidate from the earlier time. The store keeps a conservative earliest dirty timestamp, a high-water receipt time and the revision log. Recompute projections from the log on every query. There is no stale checkpoint cache. This trades scalability for auditability. A tombstone does not erase historical bytes. Call erase for removal.

```python
import json
from contextlib import closing
from pathlib import Path
from recovery import Store, Scope, instant, run

batch = json.loads(Path("examples/manual.json").read_text())
scope = Scope.parse(batch["scope"])
with closing(Store()) as store:
    store.append(scope, batch["revisions"])
    snapshot = store.snapshot(scope, instant(batch["as_of"]))
    issue, = run(snapshot, batch["request"])
    print(issue.data["baseline"])
    # Later, given an independently recorded new revision 1
    # receipt = store.observe([issue], observation)
    # review = store.review(issue, instant(observation["available_at"]))
```

An issue is immutable canonical JSON. Its ID hashes its contents. Preserve `issue.raw` and reconstruct with `Issue(raw)`. The digest detects accidental edits. It does not authenticate the producer. `store.observe` scores locked forecasts before adding a new session, checks the original snapshot and rejects reused IDs. For multiple horizons pass only the issues linked to the designated attempt. `score(issue, observation)` is pure. It reports prediction minus observation, absolute and squared error, simple comparator errors and central 50/80/90/95% widths, hits and interval scores. A changed first attempt, missing endpoint, timing mismatch or unverified plan produces an exclusion instead of substituting a later success. The caller tracks missed opportunities and adherence. `store.review` flags changes in historical information and leaves earlier forecasts untouched. A later issue reflects the updated observations. Automatic parameter learning remains a later validation decision.

`store.erase(scope)` or a standalone JSON batch with schema, scope and `"erase":true` removes that partition's revisions and increments the epoch. Old clients cannot append into the erased partition. External issue files, in-memory copies and backups are the caller's responsibility. Use a trusted private store only. Real OAuth access, mixed-source reconciliation, per-user authorisation, verified retention and deletion across services remain outside Phase 7. The provider domain allows isolated history only and refuses scoring and model use. See [Hevy limits](spec/hevy.md).

## Prediction families and evidence limits

Every issue has validated=false and calibration_scope=null. Numerical baselines are for comparison. No model parameters are fitted from the active person's future observations.

1. **Everyday baseline.** Select the first eligible attempted work set of the same variant and side per session. Exclude failed comparability checks with a reason. Keep the last result, ordinary sample median, median absolute deviation and matched record IDs. The point forecast is the empirical distribution's lower median, an observed count even when the ordinary median is fractional. This simple comparator has no learned time dependence. A single match supplies a baseline only. No numerical forecast is justified for an unknown target, ambiguous timing, an effort-free cap or an active unsupported intervention.
2. **Standardised research profile.** Use `paired(snapshot, target, at, panel, baseline, bout_end, observed)` with exact session/set ID pairs. See the [executable test](../tests/test_engine.py). Supply a frozen panel with domain, version, protocol, evidence, available_at, sorted post-bout hours, distinct participant IDs and a participant × time matrix of positive post/pre ratios. The held participant must be absent. The caller confirms population, exercise dose and experimental conditions. Fit Gaussian conditioning on log ratios with 25% diagonal shrinkage, using only observed earlier dimensions and the named horizon. Compare with unchanged, last, frozen mean and median and additive offset. Multiply by the pre-bout value to restore native units. No extrapolation or substitution between tests. An offset is an unconstrained comparator. Unknown timing, permission or incompatible probes cannot enter the model.
3. **Exposure and anatomy.** Split each distinct set into direct exercise, other exercises sharing any action on the relevant side, and global history. Global includes each set once. Preserve sides, actions, regions, roles and source IDs for explanation. An action overlap is not a calibrated muscle contribution. The decayed count for an impulse at t contributes exp(−(T−t)/τ) at T. The stable continuous-input helper integrates a constant rate over a finite interval. Set events themselves are impulses. Earlier unobserved exposure is flagged. No numeric local readiness. Plan counts, reps, loads and timing remain inspectable even if no performance response is supported.
4. **Synthetic parameter experiment.** Require explicit coverage_start, seed for repeatability (default 0), target, τ, parameter mean and positive semidefinite covariance, noise_sd, draws, max_sets and max_hours. Coverage asserts a known zero initial state in this fixture. The log response uses intercept, direct, other-shared and global discounted counts in that order. Draw coefficients jointly and reuse the same draws across plans. Exponentiate for a latent rate, then add Gaussian noise on the log scale for positive measurements and draw Poisson counts for reps. Draws are paired across alternatives. They are marginal horizon experiments, not independent longitudinal observations. Changes in load, effort and intended reps alone do not alter the assumed unit impulse. Do not use these invented coefficients on human inputs. Changes in mapping are sensitivity analyses. Neither model contrasts nor associations establish causal effects.

## Verification record

The [Phase 5 data instructions](research/phase-05/README.md) specify four PLOS sources and their rights. With a clean external data directory and the pinned research extras, run

```sh
python -m pip install '.[replication]'
out=$(mktemp -d)
python docs/research/phase-05/data.py "$out"
python -m experiments.phase7 "$out"
```

The [replication harness](../experiments/phase7.py) reuses the original splits, competitors and scoring code, replacing the conditioning kernel with the packaged implementation. **210/210 rows matched** at stored precision. This is a regression check. The second comparison uses the positive log-ratio model with the same rolling held-out people. No calendar dates were invented for relative study times.

| Study | Issues | Log-ratio MAE | Offset MAE | Nominal 90% coverage | Mean width |
|---|---:|---:|---:|---:|---:|
| Hight first bout | 27 | 9.840 | 7.281 | 74.1% | 31.982 |
| Hight second bout | 27 | 6.140 | 7.340 | 74.1% | 17.688 |
| Macgregor | 42 | 10.069 | 10.319 | 90.5% | 48.175 |
| Wellauer | 60 | 7.113 | 6.634 | 91.7% | 41.472 |

MAE and width are percentage points of baseline. These data comprise 53 people, with the same nine people in both Hight rows. This candidate loses twice to offset and undercovers both elbow bouts. It has no promotion claim. See the [audit](research/audit/README.md) for sparse data, baseline-noise and sampling limitations.

[Tests](../tests) cover manual and CSV parity, no history, time offset, zero and missing values, conflicting revisions, deletion, erasure, replay, rollback, stale issues, first-attempt selection, plan isolation, later observations, action union, proxy bounds, one-sided sets, load basis and provider restrictions. Numerical checks cover very short and long gaps, exact convolution, subdivision invariance, positive measurement support, covariance symmetry, recovery of known linear coefficients, paired zero differences, simulated count error and coverage. No nonlinear time-step solver is used. The original acute-controller step-refinement failure remains documented in the [audit log](research/audit/reproduce.md). The installed wheel ran outside the checkout with only NumPy as a runtime dependency.

**Remaining scientific work.** Prospective held-out sessions and gyms, calibrated interval widths, censoring and subgroup harm, benefit over frozen baselines, dose sensitivity and independent muscle-specific probes remain open. Phase 8 is a separate validation project. No live integration, automated coaching, clinical claim or release decision is implied.
