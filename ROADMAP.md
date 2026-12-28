# Project roadmap

Research-first, with iterative implementation and validation. Stages below indicate goals, not mandatory frameworks or irreversible architecture decisions.

[Phases 1–6 audit and unresolved gates](docs/research/audit/README.md). [Phase 7 engine and verification](docs/phase-07-engine.md).

[Gym pilot](docs/pilot/README.md) spans work on phases 8–11. The journal, map and retrospective benchmark run locally. Prospective validation, independent mapping review and live provider approval remain open.

| Phase | Deliverable | Status |
| --- | --- | --- |
| 1. Scientific foundation | Literature review, recovery targets, modelling and validation concepts | [Claims checked and limitations recorded](docs/research/audit/evidence.md) |
| 2. Data and parameters | Dataset inventory, numerical trajectories, baseline fits, acquisition manifest | [Three recovery cohorts](docs/research/phase-05/README.md) and [one repeated-session cohort](docs/research/audit/README.md), routine data still missing |
| 3. Biomechanics and visuals | Defensible exercise-to-muscle exposure mapping; anatomy and animation asset/workflow audit; implementation-ready recommendation | [Research and feasibility probes complete](docs/research/phase-03-biomechanics-and-anatomy.md), empirical validation pending |
| 4. Open-source audit | Code-level assessment of useful upstream projects, licences and reusable components | [Targeted code audit complete](docs/research/phase-04-open-source.md), redistribution review required at release |
| 5. Computational methods | Evaluate inference, simulation, personal calibration and implementation options; choose minimal viable model | [Exploratory benchmarks complete](docs/research/phase-05-modelling.md), prospective validation pending |
| 6. Technical specification | Integrate research, resolve architecture choices, define validation gates and interfaces | [Specification v0.2 with manual and optional provider paths](docs/technical-specification.md), reference implementation available |
| 7. Core engine | Standalone event-based forecasts and scenario simulations, reproducible ingestion, tests and baseline comparisons | [Reference implementation complete](docs/phase-07-engine.md), scientific validation pending |
| 8. Scientific validation | Fit real data, held-out benchmarks, uncertainty calibration, failure analysis, simplify where necessary | [8A prototype](docs/phase-08a/README.md) ready for visual review. User testing and scientific validation pending |
| 9. Personal learning and integration | Prospective feedback loop, tracker-agnostic interfaces and optional Hevy adapter after terms review | Personal references and offline provider fixtures implemented. Live access pending |
| 10. Product experience | Interactive front/back recovery map, animated exercise demonstrations, predictions, comparisons, accessibility | Local pilot, three clips and coverage comparison available |
| 11. Release | Licence audit, documentation, reproducible benchmarks, non-personal demo and open-source release when ready | Local release checks only |

Additional data acquisition and validation can continue alongside development. Reorder or revise stages when evidence warrants. Do not mistake initial research completion for verified scientific results. See [original checklist](docs/project-checklist.md) and [current assignment](docs/codex-handoff.md).
