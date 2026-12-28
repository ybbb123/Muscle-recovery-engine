# Muscle Recovery Engine

An open-source, science-driven, self-learning muscle recovery simulation engine for resistance training (in research and development; licence not yet selected).

## Vision

A personalised physiological digital twin that forecasts exercise-specific performance recovery, infers muscle-specific readiness with uncertainty, learns from longitudinal feedback, and simulates hypothetical workouts. The eventual experience includes an interactive anatomical recovery map and animated exercise demonstrations with dynamically highlighted muscles.

Inspired by MiroFish's simulation approach, not its social-agent physiology. Scientific validity, reproducibility and measurable predictive improvement are the priorities. This is not a clinically validated system or a literal measurement of muscle recovery.

## Try the gym pilot

Run `python -m prototype.server` from this checkout after installing the dependencies below. Open [the training map](http://127.0.0.1:8765/) and switch from the sample to **My journal** for personal entries.

Search 303 exercises, log a complete session, explore the 23 regions, compare hypothetical involvement and lock a personal first-set reference. The map shows logged work. Numerical recovery, automatic Hevy access and training recommendations remain unavailable. The Hevy example is simulated.

[Guide, evidence, privacy and limitations](docs/pilot/README.md) · [Phone view](docs/pilot/phone.png) · [Earlier 8A study](docs/phase-08a/README.md)

![Sample journal and coverage chart](docs/pilot/desktop.png)

## Run Phase 7

The [offline engine and verification guide](docs/phase-07-engine.md) covers manual entry, exercise overlap, standardised test forecasts and paired what-if experiments. Requires Python 3.11+ and NumPy. In a virtual environment run

```sh
python -m pip install .
recovery examples/request.json --manual-csv examples/sets.csv
recovery examples/simulation.json
python -m unittest
```

The first example returns a historical baseline of eight reps. The second uses synthetic assumptions to compare plans. Both are research examples. No tracker account is required.

## Start here

**[Phases 1–6 audit](docs/research/audit/README.md)** · [Claim checks](docs/research/audit/evidence.md) · [Reproduction log](docs/research/audit/reproduce.md) · [Manual and optional Hevy inputs](docs/spec/prediction.md)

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

Phase 7 now provides a standalone research implementation. The first research target for everyday use is a comparable first working set at a planned load and stopping rule. Manual history is sufficient. Hevy is optional and excluded from training and evaluation. Standardised tests remain a separate path.

Benchmarks cover 53 people across three recovery studies and a separate 26-person study of repeated sets. Neither validates predictions in ordinary gym use. Report exercise involvement separately from measured performance. Individual muscle recovery percentages remain unsupported.

Prospective validation, production deployment, live integrations and final licence selection remain open. Prior research and proposed equations are starting points to independently verify, not fixed specifications.

## Development

Choose the simplest credible technical approach based on evidence and experiments. Maintain provenance for data, code and assets, compare against simple baselines, and explicitly report uncertainties and limitations. Keep credentials and personal or restricted data out of version control.

The repository is currently private; the intention is to release open source after the licence and validation review.
