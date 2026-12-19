# Muscle Recovery Engine

An open-source, science-driven, self-learning muscle recovery simulation engine for resistance training (in research and development; licence not yet selected).

## Vision

A personalised physiological digital twin that forecasts exercise-specific performance recovery, infers muscle-specific readiness with uncertainty, learns from longitudinal feedback, and simulates hypothetical workouts. The eventual experience includes an interactive anatomical recovery map and animated exercise demonstrations with dynamically highlighted muscles.

Inspired by MiroFish's simulation approach, not its social-agent physiology. Scientific validity, reproducibility and measurable predictive improvement are the priorities. This is not a clinically validated system or a literal measurement of muscle recovery.

## Start here

| Document | Purpose |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Repository-wide agent guidance and scientific standards |
| [Roadmap](ROADMAP.md) | Research, development, validation and release phases |
| [Project vision](docs/project-vision.md) | Original concept and differentiation |
| [Project checklist](docs/project-checklist.md) | Original project task inventory |
| [Phase 1 — scientific foundation](docs/research/phase-01-scientific-foundation.md) | Recovery physiology, candidate models and validation |
| [Phase 2 — datasets and recovery parameters](docs/research/phase-02-datasets-and-recovery-parameters.md) | Dataset leads, numerical trajectories, exploratory fits and acquisition plan |
| [Phase 3 — biomechanics and anatomy](docs/research/phase-03-biomechanics-and-anatomy.md) | Exercise exposure mapping, evidence, asset licences and tested visual workflows |
| [Phase 4 — source audit](docs/research/phase-04-open-source.md) | Six codebases, exact revisions, dependencies, licence and reuse decisions |
| [Phase 5 — modelling](docs/research/phase-05-modelling.md) | Participant-level data, replication, holdouts and personal-learning failures |
| [Reproduce the studies](docs/research/phase-05/README.md) | Pinned sources, research scripts and aggregate results |
| [Phase 6 — technical specification](docs/technical-specification.md) | Implementation contracts, scientific gates and release decisions |
| [Hevy Labs](docs/spec/hevy.md) | Competition requirements, OAuth and provider data boundaries |
| [Visual study](docs/spec/study.html) | Open the local HTML to compare cohorts and explore press involvement |
| [Codex handoff](docs/codex-handoff.md) | Next increment and archived Phase 3 brief |

## Current status

Phases 1–6 now include exploratory benchmarks on 53 participants from three studies. Earlier measurements improved some knee forecasts and worsened some elbow forecasts. The first implementation should forecast a named test and show exercise involvement separately. Numerical muscle recovery, transfer to routine gym logs and prospective personal improvement remain unverified. Hevy data must stay outside the research learner.

No production engine, validated prediction model, final technology stack or licence has been selected. Prior research and proposed equations are starting points to independently verify, not fixed specifications.

## Development

Choose the simplest credible technical approach based on evidence and experiments. Maintain provenance for data, code and assets, compare against simple baselines, and explicitly report uncertainties and limitations. Keep credentials and personal or restricted data out of version control.

The repository is currently private; the intention is to release open source after the licence and validation review.
