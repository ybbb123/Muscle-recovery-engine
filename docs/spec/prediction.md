# Phase 6 · Everyday and standardised prediction contracts

**Research decision, 22–23 December 2026.** Manual entry works independently. Hevy is an optional history source. Both use the same definition of a comparable attempt. The following is a design and an offline acceptance study. No live tracker, inference service or training recommendation is authorised by these results.

## Primary question for routine training

For the next session at the planned time, **how many completed reps will I log on the first working set of this exercise at this load, stopping at the specified effort?** The user can ask before training or immediately before the set. Record which question was asked. A later observation can support a fresh forecast at that point only.

1. At issue, freeze the history cutoff, target time and tolerance, exercise version, position and preceding work, equipment, side, range of motion, load, unit and basis, effort scale and stopping instruction. Treat any future work as a scenario assumption. An unrecorded day is unknown. Keep target time separate from time since the last eligible exposure.
2. At evaluation, find the **first** qualifying work attempt in the prespecified window using exercise order, set type and completion. Keep warm-ups as context. If the first attempt deviates, retain it as a deviation. Never search later sets for a better match. Record actual start/end precision, prior work, load, completed reps, endpoint, actual effort if reported, assistance and termination reason. Missing actual RIR is distinct from failing to follow a known rule. Flag unverifiable adherence. Do not convert RPE automatically.
3. A planned stop at a subjective 2 RIR gives a count at that instruction. A cap of eight with no effort rule can describe eight logged reps or support a separately defined completion endpoint. It supplies only a lower bound on possible repetitions if eight were completed. A cap reached before the effort cue censors the cue outcome. Failure, technical stop, pain, interruption, missed session, different load and missing record have separate codes. Treat zero as observed only when the attempt and zero completed reps are explicit.
4. Show the number of comparable observations and eligible opportunities, missing fields and why anything was excluded. When validated, return a count distribution on nonnegative integers with median and central 50/80/90/95% predictive intervals, native units, reference and scope. Use a discrete likelihood or calibrated empirical distribution. Do not silently round a continuous forecast into calibrated counts. Today return a history summary where supported and **null numerical forecast** with reason. A descriptive median is labelled as history.
5. A less ambitious forecast of logged behaviour with unknown effort needs its own label, study and evaluation. It cannot establish capacity, injury risk, readiness, a recovery deadline or the effect of adding a session. No required velocity device or extra failure test for the primary question.

## Inputs and permissions

| Path | Sufficient to log | Additional checks for prediction |
|---|---|---|
| Manual only | Local session ID, offset-aware time or bounded interval, exercise, order, set type, repetitions when applicable, load with explicit unit and basis or unknown | Confirm variant and side, first work set, comparable prior work, current plan, effort instruction, timing support and model scope. No provider identity or network required. Independent research use needs separate authority. |
| Optional Hevy | Read-only reviewed workout revision under the [provider contract](hevy.md), isolated by connection | Confirm template match, equipment and load basis. Use workout start/end as bounds, end as proxy only. Supply future intent independently. If uncertainty spans supported windows, abstain. A logged failure tag alone cannot verify failure. |
| Both | Preserve source and revisions on each field | Explicitly link corresponding events after review. Count a linked set once. If overlap is plausible and unresolved, show the conflict and withhold affected totals and predictions. A manual annotation never strips source restrictions. |
| Standardised test | Protocol, equipment, device, calibrated units, actual observation time, pre-test and reference eligibility | Separate velocity, torque and other targets. Fix the absolute test load and technique. Record the probe as exposure after scoring. Never substitute logged mass, estimated 1RM or a rep count for measured speed. |

Use exact kg per lb conversion (0.45359237) before comparing like bases, preserving original values. A 12 kg dumbbell in each hand is distinct from a 12 kg bilateral total. Body mass, external load, assistance and machine indications remain separate. No inference across machines or variants without evidence. Manual sessions can be corrected offline. Retain effective time and first availability for every revision. Backfills can affect the next issue only. A provider disconnection purges linked projections, forecasts, caches and derived annotations, preserving independently recorded, unlinked manual history. Never reconstruct deleted provider facts from a manual copy.

## Worked acceptance cases with synthetic inputs

| Case | Required result |
|---|---|
| Three manual first sets of 6, 9 and 8 at 12 kg per hand, effort absent | Median logged count 8. No effort-specific forecast. No provider dependency. |
| Same reviewed provider history plus a 20-rep warm-up, each event delivered twice | Same count and median. Retain proxy timing. A deletion of the 9 changes the current provider median to 7. Independent manual fixture stays at 8. |
| Unknown template or unknown basis | History only, request mapping or basis. A similar title is insufficient. |
| Duplicate manual and imported session | Link once after confirmation or flag unresolved. Provider restrictions propagate to every dependent output. |
| 60 kg planned yesterday, changed to 65 kg following a fresh strength test | Keep the original forecast and record deviation. Only a new conditional forecast may see 65 kg or that test. |
| First set stopped at eight due to a cap, later set reaches 2 RIR | Do not label the first as 2 RIR, do not substitute the second. |
| 24 h and 48 h bench speed probes | Score each named window separately in m/s. A count-only history cannot answer either question. |

[Offline checks](hevy_probe.py) cover the first three fixtures plus revision and token-order invariants. Mixed-source linking, erasure, timing and target adjudication are specification cases pending implementation. There is no claim of end-to-end parity or consent from synthetic examples.

## What would establish useful accuracy?

Pre-register one exercise, issue point, stopping instruction, primary horizon, allowed deviations and useful error with lifters. Collect independent, rights-cleared, longitudinal routine sessions including changed plans and missed visits. Separate effects of learning the cue, selecting load, adaptation and previous work. Compare simple last set, personal median, nearest prior load, fixed population and fixed personal histories against a partially pooled load-response model. Compare on identical supported opportunities and report abstentions over **all** scheduled attempts. Score native-unit MAE, signed error, ranked probability score, interval width and coverage with person and study clustering. For a discrete count, coverage can exceed nominal due to ties. Report the distribution and both tails. Evaluate cold starts separately.

Compare predictions at a fixed plan against conditional predictions after load selection. Measure incremental value of prior exposures over a load-and-intent-only model. Forward-chain by actual availability across people, hold out independent gyms and participants, and isolate calibration and tuning. Test sensitivity to dropout and informative censoring. Require the [promotion gates](../technical-specification.md#6-verification-and-delivery-gates) even if a model wins one study. The [six-session study](../research/audit/README.md) informs cue error and study design. It did not observe this everyday endpoint.
