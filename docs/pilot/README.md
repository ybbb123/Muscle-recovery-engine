# Gym pilot · archived evaluation build

[Current interface and model](../studio/README.md). The instructions and screenshots below describe the earlier prototype.

[Desktop](desktop.png) · [Phone](phone.png) · [Benchmark results](benchmark.csv) · [Study protocol](protocol.md) · [Previous study](../phase-08a/README.md)

## What can I use today?

Start `python -m prototype.server` in the checkout with the [engine dependencies](../../README.md). Open [Forma](http://127.0.0.1:8765/). This checkout runs on loopback only. The phone screenshot uses an emulated viewport.

1. **Explore the sample.** Tap a region or use the muscle selector. Try Last logged and change the window. The chart counts working sets, including drop sets. One set can involve several regions. Warm-ups stay in history. Explicit left and right entries colour their own sides. Unspecified work appears on both sides. Grey means no mapped entry in this window.
2. **Enter your own workout.** Switch to My journal first. Add a region with an approximate set count and optional effort, an exercise and count, or individual sets. Add more movements before saving. Adjust the start time for earlier workouts. Use the same setup description each time. Detailed entries support side, kg or lb, weight basis, warm-ups, drops, superset labels, reps or seconds and a stopping reason. A superset label groups movements without estimating rest or exact interleaving. Custom names remain unmapped.
3. **Correct or repeat.** Edit a saved workout in place or restore an earlier revision. Replace a quick report when more detail is available. Repeat keeps the structure and planned inputs while clearing detailed outcomes. Confirm counts on summary entries. Unsaved edits are temporary. The optional question about effort appears when an eligible first set has a target but no stopping reason. Skip or disable it in Settings.
4. **Compare before training.** Try Plan a comparison → Incline Dumbbell Press in the sample. The example shows 6, 9 and 8 reps at 12 kg per hand and a 2 reps-in-reserve instruction. Lock the median before warm-up. Log planned workout within the displayed window or mark it skipped. An observed zero counts only if explicitly entered. Later edits preserve the original record and flag affected scores. The app tracks descriptive error for rolling median, last comparable result and the first eligible locked median. Reset comparisons in Settings.
5. **Explore a scenario.** Compare a workout adds proposed sets to an isolated copy of the current time window. Inspect each affected region. No change to future strength or rest time is inferred. The separate [Phase 7 simulator](../phase-07-engine.md) still supports explicitly synthetic alternatives.
6. **Browse examples.** Explore exercises includes three user-controlled movement loops with text alternatives. They illustrate the exercise family. Their baked colours follow the source artist's legend and do not reflect your history. No autoplay.

## Evidence boundaries

The [catalogue builder](../../prototype/catalogue.py) selects 300 active named variants from [Tenset at 1b6b6b0](https://github.com/vladokuskov/tenset/tree/1b6b6b046a91b71f819d3a78652b57800d68b792), then adds three carries. There are 303 unique names and IDs, 867 alias entries, 232 provisional action maps covering 22 regions, 71 log-only entries, three examples and zero independently validated readiness scores. Neck is available via manual report. Different variants can share a movement family. Never count an alias as a new movement.

The action table is a project hypothesis based on the named joint action. Primary and secondary describe possible involvement. They do not measure muscle forces, exercise dose or fatigue. The original [incline press evidence record](../research/phase-03/press.json) itself flags equipment transfer. No upstream head weights or confidence ratings were imported. Independent review of each variant, exercise technique, animation, anatomical boundaries and side-specific interpretation remains open. A wrong or ambiguous match should be logged as custom until clarified.

The [journal](../../prototype/static/journal.js) uses the first work attempt of the entire workout. It requires an exact exercise ID, nonempty matching setup, known side, explicit load and basis and matching target effort. Pounds convert at 0.45359237 kg per lb. A cap, interruption, earlier summary or changed setup cannot be replaced by a later successful set. Three observations and a ±60 minute window are pilot design choices. Neither is a physiological threshold. The descriptive range is historical. There is no calibrated predictive interval. Baseline calculations run locally in JavaScript, independently of the research CLI.

## Privacy and provider status

Storage is unencrypted local browser storage, partitioned between sample and personal journals. Use a trusted browser profile and one tab at a time. Save before closing the editor. Export before clearing site data. Restoring a backup replaces that journal after confirmation. Backups contain private values and are user-editable. This is unsuitable for audited research collection. Deletion removes local revisions and dependent comparisons. Copies already exported must be managed separately. The earlier study uses its own keys and remains available at [the original route](http://127.0.0.1:8765/index.html). It cannot reconstruct complete workouts from first sets.

**Hevy is simulated.** In sample Settings, simulate a delayed import and review the possible overlap. Choose same to retain the manual account once, separate to count both, or leave unresolved to withhold both. Disconnect clears the simulated feed and links. The [fixture transport](../../prototype/static/imports.js) stages pages and overlapping updates, retries until stable within a bound, and returns a candidate state for atomic persistence. The UI exercises a single simulated snapshot. No credentials, network sync or provider data were used.

The ±1 hour overlap buffer is a review heuristic. Wider gaps, partial matches and repeated provider IDs across accounts need additional handling. The pilot keeps whole records separate. Mixed per-field merging, account-scoped OAuth, secure token storage, real pagination and deletion guarantees are outstanding. Confirm [current terms](https://developers.hevy.com/terms), permitted uses and the [provider checklist](../spec/hevy.md) before any live connection. The terms page yielded no readable text during this pass. Exclude linked and imported records from independent research. No research export or model training occurs in the journal.

## Retrospective experiment

The [existing audit](../research/audit/README.md) describes [Wiedenmann et al.](https://doi.org/10.1186/s13102-026-01997-y) and the [CC BY 4.0 workbook](https://doi.org/10.5281/zenodo.18506148). This pass retrieved the pinned workbook, verified its SHA-256, reran the audited extraction and reproduced [the prior comparison table](../research/audit/sessions.csv) byte for byte. The audit's two unresolved Table 2 contrasts remain unresolved. This is a reanalysis of the same cohort, not external replication.

The analysis uses RIR_data A:H and Participants A and C. It drops six duplicate rows and selects 26 completers, 13 in each age group. Participants performed leg press followed by bench press under supervision over six sessions. The two endpoints are the count when participants reported two reps left and the count at failure. Participants continued after the cue. The task differs from a normal workout stopped at a planned effort. One missing third set in session six cannot affect prior-session predictors evaluated here.

**Question.** Does prior volume improve the first-set rep estimate beyond load? For sessions five and six, use the actual session load as given and only earlier observed outcomes. Compare a within-person centered log-load model against the same model adding the previous session's log total kg × failure reps across all sets of that exercise. Fit slopes using other participants, estimate the intercept from the person's own earlier sessions and match the available training pairs and evaluation rows. Current-session load was determined after fresh testing. These are conditional retrospective predictions.

| Exercise and endpoint | Load only MAE | With volume MAE | Paired change in reps, 95% bootstrap interval |
| --- | ---: | ---: | ---: |
| Bench, two-rep cue | 1.019 | 0.995 | −0.024 [−0.057, 0.010] |
| Bench, failure | 1.397 | 1.382 | −0.015 [−0.054, 0.028] |
| Leg press, two-rep cue | 1.766 | 1.763 | −0.003 [−0.050, 0.055] |
| Leg press, failure | 2.186 | 2.199 | +0.014 [−0.027, 0.062] |

Each row covers 52 attempts. The 10,000 paired bootstrap draws resample people with their two sessions together. Intervals describe held-out errors conditional on the fitted predictions. They omit model refitting uncertainty and multiplicity corrections. None establishes a useful volume effect. Do not extrapolate to different rest intervals. The [full file](benchmark.csv) includes age strata, signed bias, trend, nearest load, frozen and updated comparisons. Updating the shared-slope model improved on its frozen version, but the intervals versus rolling personal median crossed zero for all four targets. This cannot establish a benefit from individual adaptation in routine use.

The prior nominal 90% median bands covered 48/52 and 50/52 cue observations on bench and leg press respectively. On leg press at failure the bands covered 51/52, with average spans of 15.54 and 15.69 reps across the two sessions. High coverage alone can describe a very imprecise estimate. No live forecast was enabled.

## Reproduce and roll back

Use Python 3.12, NumPy 2.3.5, openpyxl 3.1.5, Node 24 and optional Playwright 1.66.1 with headless Chromium. Run from the repository root. The local workbook is deliberately excluded from version control. Obtain it via the rir.xlsx URL in [sources.tsv](../research/audit/sources.tsv).

```sh
python -m unittest
node --test prototype/*.test.mjs
python docs/research/audit/sessions.py artifacts/local/pilot/rir.xlsx > artifacts/local/pilot/replication.csv
cmp docs/research/audit/sessions.csv artifacts/local/pilot/replication.csv
python experiments/pilot.py artifacts/local/pilot/rir.xlsx > artifacts/local/pilot/bench.csv
cmp docs/pilot/benchmark.csv artifacts/local/pilot/bench.csv
# With the local server running in another terminal
python prototype/check_journal.py
```

The optional catalogue rebuild uses `python prototype/catalogue.py artifacts/local/pilot/tenset.tar.gz` with the [pinned archive](https://codeload.github.com/vladokuskov/tenset/tar.gz/1b6b6b046a91b71f819d3a78652b57800d68b792). The script verifies the archive hash, selects descriptive fields, and copies unchanged loops 102, 303 and 501. Retain [credits and licence links](../../prototype/static/credits.txt) with any distribution. The map artwork remains separate. No final repository licence was chosen.

Rollback is available by opening the original route. Export first. The old study cannot import the new journal. The tests use synthetic browser inputs and verify software behaviour only. Physical phone tests, independent lifter observations, accessibility review, provider approval and prospective validation remain open.
