# Original project checklist

Imported from [Notion](https://app.notion.com/p/437470d2ef49813caadbdaa96b8fcc08) on 2026-12-15. Original project notes; proposed choices remain provisional.

Status checked against the code and docs on 2026-12-29. The original item wording is unchanged. A ticked item is built or documented. It is not a claim of scientific validation. Partly finished items stay open with what remains.



## Research & data

- [x] Define project vision
- [x] Identify initial open-source references
- [x] Audit MiroFish, MyoSuite, OpenSim and rtSD. Evidence: [source audit](research/phase-04-open-source.md) with [pinned files](research/upstream.tsv).
- [x] Review fatigue, recovery and adaptation literature. Evidence: [Phase 1 review](research/phase-01-scientific-foundation.md), corrected by the [evidence ledger](research/audit/evidence.md).
- [x] Define measurable recovery outcomes and prediction horizons. Evidence: [prediction contracts](spec/prediction.md) and [specification §1](technical-specification.md#1-output-contract-and-scope).
- [x] Find experimental datasets and check usage rights. Evidence: [audit manifest](research/audit/sources.tsv) and [public log sources](median/sources.csv). Rights were checked and recorded. Some remain unresolved, so those files are not redistributed.
- [x] Assess dataset quality, coverage and limitations. Evidence: [Phases 1–6 audit](research/audit/README.md) and [replication field checks](replication/README.md#provenance-and-field-checks). Dated logs with planned effort from several lifters are still missing.
- [x] Build reproducible data ingestion and preprocessing. Evidence: hash-checked loaders for [studies](research/phase-05/data.py), [public logs](../experiments/public_logs.py) and [fit20](../experiments/fit20_data.py).
- [ ] Finalise architecture, repository and licence. Remaining: the [specification](technical-specification.md) and repository exist, and the [licences](../LICENSING.md) are chosen. Production architecture is not settled.

## Core prediction engine

- [x] Design workout and muscle data schemas. Evidence: [records](../recovery/records.py), the [interchange contract](phase-07-engine.md#interchange-contract) and the [exercise catalogue](../prototype/static/catalogue.json).
- [ ] Build exercise-to-muscle load mapping. Remaining: 232 of 303 exercises have provisional primary and secondary links in the [catalogue](../prototype/static/catalogue.json). No load amounts, and independent review is pending.
- [ ] Model effort, volume and proximity to failure. Remaining: the inputs are recorded and [volume was tested](personal/README.md#how-each-feature-was-challenged), but no effect was adopted.
- [ ] Model local and systemic fatigue separately. Remaining: the [engine](../recovery/history.py) counts direct, shared and global sets separately. No fatigue effect is fitted to them.
- [ ] Implement baseline recovery and adaptation models. Remaining: recovery curves exist as [research benchmarks](research/phase-05/benchmark.py). No adaptation model.
- [x] Implement probabilistic recovery forecasts. Evidence: [research profiles](../recovery/profiles.py) return quantiles for standardised strength tests. Not validated, and [undercovered in two series](phase-07-engine.md#verification-record). Forma offers no recovery forecast.
- [x] Build hypothetical workout and rest simulations. Evidence: paired plans against rest in the [engine](../recovery/engine.py). Effect sizes are synthetic only.
- [ ] Fit population-level parameters using real data. Remaining: [exploratory recovery fits](research/phase-05-modelling.md) and a [machine-set duration model](longitudinal/README.md) exist. The engine uses no fitted population parameters.
- [x] Add unit tests, numerical checks and reproducible runs. Evidence: [Python tests](../tests), [numerical checks](../tests/test_numerics.py) and [JavaScript tests](../prototype/personal.test.mjs).

## Self-learning & validation

- [x] Establish simple comparison baselines. Evidence: [baseline comparison](personal/README.md#which-personal-baseline).
- [ ] Design individual parameters and population priors. Remaining: the [specification](technical-specification.md#5-numerical-kernel-and-learning) gives an update rule. No priors are chosen.
- [x] Build prediction-error feedback loop. Evidence: forecasts are locked and scored in the [journal](../prototype/static/journal.js), and past errors set the range in the [estimator](../prototype/static/twin.js). No recovery parameters are learned.
- [x] Handle sparse, noisy and missing feedback. Evidence: minimum-history rules in the [estimator](../prototype/static/twin.js), and exclusion of missing, capped or interrupted sets in the [engine](../recovery/history.py).
- [x] Prevent overfitting and data leakage. Evidence: as-of replay, future-blind [tests](../tests/test_engine.py) and [frozen analysis hashes](longitudinal/lock.sha256).
- [x] Test on held-out subjects and future sessions. Evidence: [fit20 holdouts](longitudinal/README.md) for machine-set duration and [independent rep tests](replication/README.md). Prospective tests remain open.
- [x] Assess forecast error and uncertainty calibration. Evidence: [duration intervals](longitudinal/README.md#testing-the-recovery-interpretation) and [first-set range coverage](personal/holdout_coverage.csv).
- [x] Compare personalised vs non-personalised accuracy. Evidence: [frozen population against personal updates](research/phase-05-modelling.md#3-results-that-decide-the-architecture). Personalisation did not win consistently.
- [x] Document failure cases and scientific limitations. Evidence: [failed rep learner](replication/README.md), [rejected recovery adjustments](personal/README.md) and [unresolved gates](research/audit/README.md#unresolved-gates).

## Integrations & testing

- [x] Define tracker-agnostic input interface. Evidence: [JSON and CSV contract](phase-07-engine.md#interchange-contract), read by the [manual importer](../recovery/manual.py).
- [x] Build synthetic fixtures for engineering tests. Evidence: [engine examples](../examples/simulation.json) and the [demo journal](../prototype/static/fixture.js).
- [x] Add Hevy API adapter once core engine is mature. [Sync with a personal key or an export file](studio/README.md#hevy), tested against a stand-in server. Not yet run on a live account. Access for other people needs Hevy's approval.
- [x] Map Hevy exercise templates to muscle schema. [Matched by title](../prototype/static/hevy-exercises.js), then by Hevy's muscle group, then by hand in the app. Independent review of the matches remains open.
- [ ] Sync sets, reps, weights and available RPE. Remaining: simulated imports only.
- [ ] Add optional sleep, soreness and performance feedback. Remaining: performance feedback works. There are no sleep or soreness inputs.
- [ ] Protect credentials and personal data. Remaining: data stays local and private files are [ignored by Git](../.gitignore). Browser storage is unencrypted, and token storage is not built.
- [ ] Run end-to-end personal testing. Remaining: automated browser checks use synthetic entries. No personal trial is recorded.
- [ ] Monitor longitudinal model improvement. Remaining: locked forecasts can be scored. No prospective results are recorded.

## Interface & experience

- [x] Research visual references and anatomical assets. Evidence: [Phase 3 asset audit](research/phase-03-biomechanics-and-anatomy.md) and [Phase 8A chart research](phase-08a/README.md#chart-research-and-design-decisions).
- [ ] Establish premium visual direction. Remaining: [Phase 8A](phase-08a/README.md) still marks the direction provisional.
- [x] Design responsive dashboard. Evidence: [Forma](studio/README.md), with layout checks from 320 to 1280 pixels in the [browser check](../prototype/check_journal.py).
- [x] Build interactive front/back muscle map. Evidence: 23 selectable regions in the [atlas](../prototype/static/atlas.js), described in [Phase 8A](phase-08a/README.md). Independent anatomy review is pending.
- [ ] Add recovery heatmaps and muscle detail panels. Remaining: detail panels are built. Recovery colours are withheld for lack of evidence.
- [ ] Visualise forecast uncertainty and timelines. Remaining: the chart shows past sets and a range for the next one. There is no forecast over time.
- [x] Build what-if workout comparison interface. Evidence: **Simulate workout** and **Compare involvement** in [Forma](studio/README.md#try-the-workflow). They compare involvement, not recovery.
- [ ] Add accessible colours and clear explanations. Remaining: text alternatives and explanations are built. Colour vision and screen reader checks are [still open](phase-08a/README.md#reproduction-and-open-checks).
- [ ] Test usability, responsiveness and performance. Remaining: responsive layouts are checked. Usability with lifters and speed on real phones are untested.

## Open-source release

- [ ] Package standalone engine and stable interfaces. Remaining: the [Python package](../pyproject.toml) installs and runs. The current gym estimator is outside it, and no stable release exists.
- [x] Document setup, API and example workflows. Evidence: [README](../README.md) and the [engine guide](phase-07-engine.md).
- [x] Publish scientific methodology and citations. Evidence: [modelling](research/phase-05-modelling.md) and [evidence ledger](research/audit/evidence.md), in the public repository.
- [x] Publish reproducible benchmarks and limitations. Evidence: [longitudinal](longitudinal/README.md), [replication](replication/README.md), [personal](personal/README.md) and [median](median/README.md) reports with aggregate results.
- [ ] Audit dependency, asset and dataset licences. Remaining: [sources](research/phase-04-open-source.md) and [assets](../prototype/static/credits.txt) are recorded. [LICENSING.md](../LICENSING.md) states the terms. The front and back body drawings are not licensed for reuse, some datasets have no stated licence, and the redistribution review is still required before release.
- [ ] Set up automated tests and release workflow. Remaining: [tests run on GitHub](../.github/workflows/tests.yml) for every push and pull request. There is no release workflow.
- [ ] Build public demo with non-personal sample data. Remaining: the synthetic demo runs locally only.
- [ ] Prepare README, contribution guide and issues. Remaining: the README exists. No contribution guide or prepared issues.
- [ ] Release initial version after validation gates. Remaining: prospective validation is outstanding.


