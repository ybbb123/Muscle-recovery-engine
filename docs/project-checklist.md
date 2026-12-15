# Original project checklist

Imported from [Notion](https://app.notion.com/p/437470d2ef49813caadbdaa96b8fcc08) on 2026-12-15. Original project notes; proposed choices remain provisional.



## Research & data

- [x] Define project vision
- [x] Identify initial open-source references
- [ ] Audit MiroFish, MyoSuite, OpenSim and rtSD
- [ ] Review fatigue, recovery and adaptation literature
- [ ] Define measurable recovery outcomes and prediction horizons
- [ ] Find experimental datasets and check usage rights
- [ ] Assess dataset quality, coverage and limitations
- [ ] Build reproducible data ingestion and preprocessing
- [ ] Finalise architecture, repository and licence

## Core prediction engine

- [ ] Design workout and muscle data schemas
- [ ] Build exercise-to-muscle load mapping
- [ ] Model effort, volume and proximity to failure
- [ ] Model local and systemic fatigue separately
- [ ] Implement baseline recovery and adaptation models
- [ ] Implement probabilistic recovery forecasts
- [ ] Build hypothetical workout and rest simulations
- [ ] Fit population-level parameters using real data
- [ ] Add unit tests, numerical checks and reproducible runs

## Self-learning & validation

- [ ] Establish simple comparison baselines
- [ ] Design individual parameters and population priors
- [ ] Build prediction-error feedback loop
- [ ] Handle sparse, noisy and missing feedback
- [ ] Prevent overfitting and data leakage
- [ ] Test on held-out subjects and future sessions
- [ ] Assess forecast error and uncertainty calibration
- [ ] Compare personalised vs non-personalised accuracy
- [ ] Document failure cases and scientific limitations

## Integrations & testing

- [ ] Define tracker-agnostic input interface
- [ ] Build synthetic fixtures for engineering tests
- [ ] Add Hevy API adapter once core engine is mature
- [ ] Map Hevy exercise templates to muscle schema
- [ ] Sync sets, reps, weights and available RPE
- [ ] Add optional sleep, soreness and performance feedback
- [ ] Protect credentials and personal data
- [ ] Run end-to-end personal testing
- [ ] Monitor longitudinal model improvement

## Interface & experience

- [ ] Research visual references and anatomical assets
- [ ] Establish premium visual direction
- [ ] Design responsive dashboard
- [ ] Build interactive front/back muscle map
- [ ] Add recovery heatmaps and muscle detail panels
- [ ] Visualise forecast uncertainty and timelines
- [ ] Build what-if workout comparison interface
- [ ] Add accessible colours and clear explanations
- [ ] Test usability, responsiveness and performance

## Open-source release

- [ ] Package standalone engine and stable interfaces
- [ ] Document setup, API and example workflows
- [ ] Publish scientific methodology and citations
- [ ] Publish reproducible benchmarks and limitations
- [ ] Audit dependency, asset and dataset licences
- [ ] Set up automated tests and release workflow
- [ ] Build public demo with non-personal sample data
- [ ] Prepare README, contribution guide and issues
- [ ] Release initial version after validation gates


