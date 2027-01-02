# Muscle Recovery Engine

An open-source, science-driven, self-learning muscle recovery simulation engine for resistance training (in research and development).

## Vision

A personalised physiological digital twin that forecasts exercise-specific performance recovery, infers muscle-specific readiness with uncertainty, learns from longitudinal feedback, and simulates hypothetical workouts. The eventual experience includes an interactive anatomical recovery map and animated exercise demonstrations with dynamically highlighted muscles.

The aim is to build on sports science models and keep only what predicts real workouts better than simple baselines. Scientific validity, reproducibility and measurable predictive improvement are the priorities. This is not a clinically validated system or a literal measurement of muscle recovery.

## Current first-set estimator

The [personal load baseline](docs/personal/README.md) repeats the last result at an unchanged weight. On a change it takes median reps from the three closest weights among the last six comparable first sets. None of 26 recovery corrections passed the initial public-log screen.

- **Timestamped logs.** The [first comparison](docs/median/README.md) and [replication](docs/median/extension/README.md) found no reliable advantage from searching the full history. Within the [previous load range](docs/median/support/README.md), the challenger tied twice and lost twice across four main logs. One [further Strong log](docs/median/strong/README.md) added 62 rated forecasts with 0.597 reps of error for v2 against 0.726 for full history. These files lack verified prospective effort targets.
- **Controlled training.** In [950 forecasts across 34 participants](docs/median/controlled/README.md), the full-history rule gained 0.025 reps on average, with uncertainty spanning both harm and benefit. Pre-training recovery ratings and soreness added no predictive benefit to a personal load-and-session regression. The study recorded visit order only.
- **Fixed versus adjusted loads.** In [two additional studies](docs/median/frequency/README.md), the full-history rule beat v2 at fixed loads but lost to exponential smoothing. Its benefit was uncertain when loads changed. Adding calendar gaps improved on a session trend by just 0.001 reps. Neither file supplies workout timestamps.

## Recovery now

Select a muscle in Forma to see estimated strength relative to normal, an 80% range, a Yes or No prediction and confidence in that answer. Trainable means reaching at least 90% of usual maximal strength. The more likely answer wins, including during the first day. The [interactive outlook](docs/studio/outlook.png) lets you explore later hours and missing training history.

**Experimental.** In a [new leg press check](docs/trainability/README.md), the app estimated only a 51% chance when prior training was unknown. Strength met the target in 23 of 24 visits from 12 men. The [study curves](docs/recovery/README.md) cannot establish an individual muscle's condition or whether exercise is safe.

## Next-set forecast

After the first set, Forma expects the last set's reps less your usual drop. On later sets in [five public logs](docs/session/README.md) this missed by 1.22 reps on average, against 2.29 for the first-set rule. The finding is exploratory and needs new lifters to confirm. Models with recovery inputs did not help.

For **presses, squats and knee extensions taken to failure**, Forma uses the [engine fitted to 18 published studies](docs/pooled/README.md#in-the-app). In a first session it applies the average drop seen in studies. After that it blends a rest-aware fatigue model with your usual drop, and shows a range. In tests on real people the blend missed by 1.44 reps, against 1.62 for the usual drop. A [second sweep](docs/wider/README.md) confirmed this on new people doing squats, 1.07 against 1.38.

The [engine plan](docs/engine-plan.md) sets out what comes next.

## Earlier longitudinal benchmarks

**[Independent first-set tests](docs/replication/README.md) found no reliable recovery advantage.** In a timestamped failure-training log, the former matched learner missed by 4.30 reps on average versus 0.89 for the last comparable result. A separate 16-person leg-press trial recorded RIR but lacked actual elapsed times. The short-gap logs lacked consistent effort ratings. Treat the rep estimator and map as experimental.

On supervised fit20 machine sets, the [duration predictor](docs/longitudinal/README.md) reduced mean absolute error by 4.00% in 2016 and 3.88% for new members in 2017 against the strongest simple personalised baseline selected during development. The two tests cover 298,355 forecasts within one training network. The advantage was uncertain when 2017 members repeated the same load after one to three days. These data cannot validate first-set rep predictions or muscle recovery.

Run `python -m experiments.check_duration docs/longitudinal` to check the decision against saved aggregate results. The [reproduction guide](docs/longitudinal/README.md#reproduce-locally) includes source hashes, training, both tests and single-set inference.

## Run Forma locally

From the checkout, with Python 3.11+ and NumPy installed, run the following command.

```sh
python -m prototype.server
```

Open [Forma](http://127.0.0.1:8765/). Start with the synthetic journal. Switch **Demo journal → Switch to my journal** before logging personal workouts. Nothing is sent to a training service. The sample and personal journal use separate browser storage.

- Explore 23 muscle regions from the front or back. Switch between last trained, involvement and lift history.
- Forecast your next first working set, preview planned volume and involvement, and lock a prediction before training. Compare errors against personal baselines.
- Browse 303 exercises, 232 provisional mappings and 298 movements performed by a clay figure that you can turn. Isolate primary and secondary muscles in supported exercises.
- Inspect what transferred between two independent knee-strength studies under **Model**. This experiment cannot establish the accuracy of the gym model.

[Guide, scientific boundaries and reproduction](docs/studio/README.md) · [Phone](docs/studio/phone.png) · [Animation player](docs/studio/movement.png) · [Simulator](docs/studio/simulation.png) · [Asset notices](prototype/static/credits.txt)

![Forma showing a synthetic journal](docs/studio/desktop.png)

### Run the same gym model without the interface

Node 24, no npm install required.

```sh
node examples/forecast.mjs
node --test prototype/*.test.mjs
```

The [browser and Node module](prototype/static/twin.js) updates the personal baseline from comparable first sets. Rest and planned work have no validated effect estimate. The separate Python engine below supports controlled tests, records and earlier research scenarios. It does not implement this new gym estimator.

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

Forma is a local research build. Its everyday endpoint is a comparable first working set at a planned load and stopping rule. Manual history is sufficient. You can also [sync your own Hevy account](docs/studio/README.md#hevy) or import its export file. Synced workouts feed your own forecasts on your computer and are never used to fit or evaluate the shared model. Standardised tests remain a separate path.

Earlier benchmarks cover 53 people across three recovery studies and a separate 26-person study of repeated sets. The fit20 analysis adds routine supervised machine training. General gym accuracy remains unverified. Report exercise involvement separately from measured performance. Individual muscle recovery percentages remain unsupported.

Prospective validation, production deployment and integrations for other people remain open. Prior research and proposed equations are starting points to independently verify, not fixed specifications.

## Development

Choose the simplest credible technical approach based on evidence and experiments. Maintain provenance for data, code and assets, compare against simple baselines, and explicitly report uncertainties and limitations. Keep credentials and personal or restricted data out of version control.

## Licence

The code is licensed under the [GNU Affero General Public License v3.0](LICENSE) (`AGPL-3.0-only`). The project's own documentation uses [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Third-party media, fonts and data keep their own terms. [LICENSING.md](LICENSING.md) lists what each licence covers.
