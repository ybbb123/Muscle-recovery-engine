# Muscle Recovery Engine · Product and science review

Reviewed [Phase 7 at 924c0bb](https://github.com/ybbb123/Muscle-recovery-engine/tree/924c0bb). This is a proposed roadmap. The implementation and earlier evidence remain unchanged.

**Keep the engine foundation. Redirect the next phase toward proving that workout history helps predict recovery and making the result understandable in seconds.** The first question a lifter asks is “What looks ready today?” Advanced simulation belongs one tap deeper.

## What works and where it breaks

The [reference engine](phase-07-engine.md) has useful safeguards. Keep immutable issues, receipt times, replay after edits, separate data domains, matching of load basis and effort, and the ability to withhold a result. Retain the 210-row regression check. Matching previous software output tests reproducibility. Predictive value requires new observations.

Two independent checks using the bundled examples and an in-memory Store exposed the gap. To repeat, change only the request in memory and call recovery.__main__.execute.

| Check | Observed | Consequence |
|---|---|---|
| In examples/manual.json set times to noon UTC on 11, 12 and 13 January 2026, 24/48/72 h after issue and 48/72/96 h after the last set | Discounted direct counts 0.138, 0.051, 0.019. Estimate 8 reps every time. | The historical median ignores elapsed time. No current evidence for “rest another day”. |
| In examples/simulation.json copy the session plan and change its one planned set from 12 kg per hand × 8 at 2 RIR to 16 kg × 12 at 0 RIR. Keep target and time fixed. | Both give the same paired median change in the synthetic rate at 48 h (−1.185) and 72 h (−0.459). | Set count and timing drive the model. Changing load, reps and effort alone cannot change the simulation. These are invented inputs, not exercise prescriptions. |

[History](../recovery/history.py) counts each parent once and traces overlapping actions. That supports “these lifts also involved elbow extension”. It cannot distinguish how much each muscle contributed. The [profile model](../recovery/profiles.py) can use earlier standardised tests. Its nominal 90% bands covered 74.1% in each elbow bout, involving the same nine people. It lost to the simple offset on two of four benchmark series. The [additional 26-person study](research/audit/README.md) measured an effort cue during supervised sets continued to failure. Routine stopping behaviour remains untested.

## Science and model choice

A [review of 24 articles](https://pubmed.ncbi.nlm.nih.gov/38689583/) supports investigating volume and proximity to failure together. [Jones et al.](https://pubmed.ncbi.nlm.nih.gov/17194226/) found individual muscle-group recovery timing less repeatable than pooled performance in ten men. [Refalo et al.](https://doi.org/10.1186/s40798-023-00554-y) used a fixed bench velocity probe. These sources motivate candidate features and separate outcomes. None supplies a universal muscle timer.

1. **Reference.** Predict the next first working set at a predeclared load, exercise version and effort instruction. Compare last result, median, nearest load, personal trend and a pooled load-response curve. Record actual reps and stopping reason. Treat a fixed rep cap as censored capacity. Without intent, describe the log only.
2. **Time and dose.** Test whether elapsed time adds value. Then compare set count with separate reps, load relative to prior comparable performance, effort and missingness. Compare coarse time bins and a flexible curve with a single exponential. Keep a slowly changing personal baseline only if it beats fixed history during training progress and fatigue. Avoid fitting a separate time constant for every muscle from sparse logs.
3. **Transfer.** Add total other work, then shared actions. Compare against unrelated work and frequency-matched shuffled links. Bench, pec deck and elbow extension provide different demands. Even improved predictions across them could reflect technique or general fatigue. Require distinct repeatable probes, stable estimates under alternative mappings and additional predictive value before separating local states. Otherwise pool regions or show uncertainty.
4. **Decisions.** A forecast at the chosen training time cannot establish that waiting improves outcomes. Compare schedules in a separately reviewed, counterbalanced study before recommending how long to rest. Avoid injury, safety and medical clearance claims.

## The daily experience

Open on a polished front/back figure with reliable left/right selection and a text equivalent. Keep a stable camera, legible contours, restrained lighting and accessible labels. Show when the last workout was recorded and whether history is incomplete. Make the distinction between recent training and estimated readiness visible even without colour.

| User action | First response | Detail on demand |
|---|---|---|
| Open after a logged bench workout | Chest, shoulders and triceps show recent involvement. If local evidence is missing, show “Recovery uncertain”. | Tap triceps for contributing exercises, last exposure, missing inputs and supporting tests. |
| Log manually | Exercise, sets, weight, reps and optional effort. Repeat the previous workout and edit exceptions. | Confirm per-hand vs total once. Keep unknown effort unknown. |
| Import a workout | Review unfamiliar exercises and possible duplicates. Show gaps and last sync. | Give an explicit link or keep records separate. Avoid counting a manual and imported copy twice. |
| Compare tomorrow with today | Show the planned changes in activity. Offer performance differences only where supported. | Timeline, uncertainty, assumptions and how often similar predictions were right. |

Use the [existing press study](research/phase-03/visuals/README.md) as the art starting point. Bind region IDs to the same exercise map as the engine. Compare carefully rendered front/back images with selectable masks against a rotatable skinned model on representative phones. Prefer the simpler renderer if it gives clearer selection, better anatomy and faster interaction. Test occlusion, bilateral and unilateral views, colour vision differences, reduced motion, text navigation and frame stability. Review licences and movement quality before expanding the library. Avoid painting each anatomical subdivision as an independent estimate just because its mesh is available.

Manual history must remain useful without a connection. [Hevy developer terms](https://developers.hevy.com/terms) restrict cross-user analytics and AI model improvement. Keep imported and derived data isolated and use only approved per-user features. Independent consented data must power research. The current provider path cannot make predictions. Resolve approval, provenance, mixed-source deduplication and deletion before promising automatic personalisation.

## Proposed roadmap and exit tests

| Order | Science and engineering | Product and visual work | Go or stop |
|---|---|---|---|
| 8A · One complete example | Lock forecasts before warm-up. Record intended load, effort, actual result, deviations and skipped days. Fix the current assumption that a new session always begins after issue before supporting mid-session forecasts. | Prototype the press family, manual quick entry and review of a simulated import. | Lifters can log without help, identify a recently trained muscle and explain why recovery may be unknown. |
| 8B · Prospective accuracy | Collect independent routine sessions. Add an optional fixed test to estimate repeatability. Compare the models above on identical future opportunities. | Test whether confidence cues prevent false certainty, including sparse histories. | Advance only with useful incremental accuracy and tolerable uncertainty. Retain history alone if the model fails. |
| 8C · Local evidence | Hold out people, sites and exercise variants. Evaluate local probes, model sensitivity and transfer beyond shuffled mappings. | Release colour for supported regions only. Compare static and 3D interaction quality. | A lift-level win alone cannot unlock a muscle-specific percentage. |
| 9 onward | Test personal updates against frozen forecasts and approved import flows separately. Study intervention effects. | Expand exercise coverage and advanced simulation as evidence permits. | Retain manual fallback. Require reliable deletions, independent permissions and user comprehension. |

Before collecting outcomes, agree with lifters on the smallest error improvement that changes a real decision. Estimate sample needs from paired pilot errors and attrition. Predeclare time windows, primary endpoint, acceptable harm and interval width. Separate training, calibration and external evaluation. Use person/site clustered uncertainty, signed and absolute error, count distribution scores, interval coverage and width, and the fraction of opportunities answered. Report short recovery intervals, new users, missing effort and skipped sessions separately. Require the upper 95% bound on candidate minus strongest baseline error to beat the agreed margin without unacceptable subgroup harm. No arbitrary target accuracy or implied recovery percentage.

The near-term success criterion is simple. A lifter can understand today's evidence quickly, and a locked forecast improves on what their usual performance already tells them. A failed prediction experiment should narrow the claims the map makes.
