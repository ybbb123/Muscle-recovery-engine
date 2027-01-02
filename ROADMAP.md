# Project roadmap

Research-first, with iterative implementation and validation. Stages below indicate goals, not mandatory frameworks or irreversible architecture decisions.

[Phases 1–6 audit and unresolved gates](docs/research/audit/README.md). [Phase 7 engine and verification](docs/phase-07-engine.md).

**[Engine plan](docs/engine-plan.md)**: current stages, models to test and open-source code to reuse. Prediction comes before product work.

[Personal estimator v2](docs/personal/README.md) uses a performance baseline. The [independent median comparison](docs/median/README.md) and [controlled training checks](docs/median/controlled/README.md) retained v2. The first-set baseline has no recovery adjustment. The separate [experimental strength view](docs/trainability/README.md) now shows trainability and confidence. Independent calibration remains open.

[Forma](docs/studio/README.md) spans phases 8–11. The journal, model, map, animations and simulator work locally. Prospective validation, independent mapping review and live provider approval remain open.

| Phase | Deliverable | Status |
| --- | --- | --- |
| 1. Scientific foundation | Literature review, recovery targets, modelling and validation concepts | [Claims checked and limitations recorded](docs/research/audit/evidence.md) |
| 2. Data and parameters | Dataset inventory, numerical trajectories, baseline fits, acquisition manifest | [Three recovery cohorts](docs/research/phase-05/README.md), [one repeated-session cohort](docs/research/audit/README.md) and [longitudinal fit20 records](docs/longitudinal/README.md). Dated rep and effort outcomes remain a gap |
| 3. Biomechanics and visuals | Defensible exercise-to-muscle exposure mapping; anatomy and animation asset/workflow audit; implementation-ready recommendation | [Research and feasibility probes complete](docs/research/phase-03-biomechanics-and-anatomy.md), empirical validation pending |
| 4. Open-source audit | Code-level assessment of useful upstream projects, licences and reusable components | [Targeted code audit complete](docs/research/phase-04-open-source.md), redistribution review required at release |
| 5. Computational methods | Evaluate inference, simulation, personal calibration and implementation options; choose minimal viable model | [Exploratory benchmarks complete](docs/research/phase-05-modelling.md), prospective validation pending |
| 6. Technical specification | Integrate research, resolve architecture choices, define validation gates and interfaces | [Specification v0.2 with manual and optional provider paths](docs/technical-specification.md), reference implementation available |
| 7. Core engine | Standalone event-based forecasts and scenario simulations, reproducible ingestion, tests and baseline comparisons | [Reference implementation complete](docs/phase-07-engine.md), scientific validation pending |
| 8. Scientific validation | Fit real data, held-out benchmarks, uncertainty calibration, failure analysis, simplify where necessary | [Cross-study stress test](prototype/static/transfer.csv), [duration holdouts](docs/longitudinal/README.md) and [independent rep tests](docs/replication/README.md). Rep learner failed to beat simple baselines consistently. Multi-lifter short-gap data with measured effort remain missing |
| 9. Personal learning and integration | Prospective feedback loop, tracker-agnostic interfaces and optional Hevy adapter after terms review | Local history updates, prospective paired scoring and Hevy sync with a personal key implemented. Access for other people pending Hevy's approval |
| 10. Product experience | Interactive front/back recovery map, animated exercise demonstrations, predictions, comparisons, accessibility | Interactive map, 298 motion clips, forecast and paired simulator implemented. Independent movement review pending |
| 11. Release | Licence audit, documentation, reproducible benchmarks, non-personal demo and open-source release when ready | Local release checks only |

Additional data acquisition and validation can continue alongside development. Reorder or revise stages when evidence warrants. Do not mistake initial research completion for verified scientific results. See [original checklist](docs/project-checklist.md) and [current assignment](docs/codex-handoff.md).
