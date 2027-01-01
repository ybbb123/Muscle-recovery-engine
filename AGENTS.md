# Agent instructions

## Mission
Build a scientifically defensible, open-source muscle recovery prediction and simulation engine for resistance training. It should forecast measurable exercise performance, estimate muscle-specific readiness with uncertainty, learn from individual longitudinal feedback, and support hypothetical workout scenarios. The eventual product includes an interactive anatomical recovery map and animated exercise demonstrations with primary/secondary muscle highlighting.

## How to work
- Read README.md, ROADMAP.md, docs/codex-handoff.md and the relevant research before starting. Treat historical research as leads and proposals, not established specifications.
- Own the technical investigation. Choose appropriate tools, languages, model architecture, data formats and rendering approaches based on evidence, maintainability, performance and actual integration tests. Challenge assumptions; explain meaningful tradeoffs and record decisions. Do not freeze the stack prematurely.
- Prefer reusable, verified existing work. Inspect relevant repositories, documentation, data and assets; check exact licences, dependencies and provenance before copying or distributing anything. Build on sports science models and judge them by how well they predict real workouts. Do not present the engine as a copy of another project.
- Work in coherent, testable increments. Run relevant tests or experiments, inspect actual outputs, fix issues, and document what was verified and what remains blocked. For visual work, render and inspect actual output; use the reference as a quality target, not as a requirement to copy proprietary assets.
- Be autonomous within the current assignment. Do not expand research into full product implementation unless requested. Ask only for genuinely necessary missing information or approval for consequential actions.

## Scientific standards
- Distinguish measured outcomes, inferred latent muscle states, modelling assumptions and validated claims. Do not invent activation percentages, physiological constants, study results, dataset contents or citations.
- Verify sources and numeric transcriptions against primary evidence. Record DOI/URL, population, protocol, units, uncertainty, exact extraction location and limitations. Clearly flag inaccessible sources and unsupported claims.
- Keep raw individual data, aggregate statistics and synthetic fixtures separate. Synthetic tests establish software behaviour, not physiological accuracy.
- Compare models against simple baselines on independent study/subject/future-time holdouts. Avoid leakage and duplicate cohorts. Quantify predictive uncertainty and test personal learning against a frozen population model.
- No claim of clinical validation, injury prediction or precise biological recovery percentages without evidence. Keep anatomical estimates honest about identifiability.
- Do not commit credentials, personal workout records, restricted raw datasets or unlicensed assets. Verify permissions and integration terms. Do not contact study authors, purchase assets, change repository visibility or select a final licence without approval.

## Current assignment
Perfect the recovery prediction engine before building the product. Chosen by the project owner on 2026-12-29, replacing study preparation as the main work. Follow docs/engine-plan.md. The owner has no lifter data to give, so accuracy must come from published studies. The rest-aware fatigue model fitted to 18 studies passed on unseen labs, and the app uses it for next-set forecasts on the kinds of lift studied, taken to failure (docs/pooled/README.md). The app also shows how recovered each muscle is likely to be, with a range and a chance of being ready, from studies of strength after training (docs/recovery/README.md). Keep that uncertainty visible: time since usual training adds little. The draft study protocol in docs/pilot/protocol.md stays a proposal. Do not recruit people or collect their data without the owner's approval and the consent and privacy review the protocol requires.

Phase 3 research is complete, with empirical validation pending. ROADMAP.md gives the status of every phase, docs/project-checklist.md lists open items, and docs/codex-handoff.md describes the current build and the limits on further model tests. Its Phase 3 brief is archived.

A Python reference engine and a local browser app exist. Read docs/technical-specification.md before changing their design. Production architecture is not settled. The code is AGPL-3.0-only, and LICENSING.md lists what each licence covers. Phase 2 data acquisition may proceed separately when requested.
