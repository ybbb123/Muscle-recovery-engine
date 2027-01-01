# Engine plan: prediction first, product second

Proposed on 29 December 2026, after the project owner asked to perfect the recovery prediction engine before turning it into a product. Stages 3 to 5 need decisions from the owner.

## What the evidence says

1. **Within a workout, fatigue is large and predictable.** [One simple rule](session/README.md) cuts the error on later sets from 2.29 to 1.22 reps.
2. **Between days, no recovery effect has been found** in any public log here, after [26 hand-built adjustments](personal/README.md) and the new learned models.
3. **The public logs cannot settle it.** They lack rest times, most lack effort, and lifters who stop at a planned number hide their fatigue.

4. **Published experiments go further than logs.** Pooling [18 studies](pooled/README.md) gives forecasts for lifters with no history, and shows how recovery differs between usual and unfamiliar training.
5. **Wider research confirms the blend, not more.** A [second sweep](wider/README.md) of 7,712 papers found no reliable gain from adding studies, and no better rule for sets stopped early.

The owner has no lifters' data to give, so published studies are the main source. More modelling on the same public logs is unlikely to help.

## Stages

| Stage | What it delivers | Finished when | Needs the owner |
|---|---|---|---|
| 1. Within-workout forecast | Expected reps for each next set, and a place to log rest | In the app and matching the benchmark code | No. Built |
| 2. Rest-aware fatigue model | A published fatigue and rest model, fitted to every usable study | It beats simple rules on labs it has never seen | No. [Passed](pooled/README.md) at first, then [not confirmed](wider/README.md#new-groups-sets-to-failure) on nine new studies |
| 3. Put it in the app | First-session forecasts from the average drop, which beat the model there, then a blend of the model and the lifter's usual drop | The app matches the tested code and shows honest error ranges | No. [Built](pooled/README.md#in-the-app) for lifts like those studied, taken to failure |
| 4. Between-day recovery | The same model extended across days and shared muscles. [A forecast from study averages](recovery/README.md) is in the app: a range and a chance for each muscle, not a personal score | It beats "fully recovered" on lifters it has never seen. [First screen](pooled/README.md#recovery-between-days): yes after unfamiliar exercise, not shown for usual training | **Yes.** Any study with people |
| 5. Product | Accounts, sync, real imports, and a recovery map backed by stage 4 | Stage 4 passes, or the owner accepts a product without recovery claims | **Yes** |

**Bar for every model.** Rules fixed before scoring, lifters it has never seen, at least 0.05 reps better than the best simple rule, an interval that excludes zero, and a benefit for nearly every lifter. For recovery inputs, beating shuffled times is also required.

**Where new accuracy can come from.** More studies with one row per person, and the app's own logs once people use it with their consent. No lifter data is expected before then.

## Sports science models considered

| Model | What it offers | Decision |
|---|---|---|
| [Three-compartment fatigue model with rest, 3CC-r](https://pmc.ncbi.nlm.nih.gov/articles/PMC6092960/) | Fatigue during effort and faster recovery at rest. Adding the rest term cut the error in predicted strength loss from 23.9 to 8.2 points across 63 publications | **Use first, stage 2.** Those tests held still contractions. The authors say it may not carry over to moving lifts |
| [Fitness and fatigue impulse response](https://www.npmjs.com/package/banister) | Long-term fitness gain set against short-term fatigue | Stage 4 comparison. Needs months of data with regular performance tests |
| [Critical power and work balance](https://arxiv.org/abs/2108.04510) | A store of work capacity that refills during rest | Hold. The search found evidence from cycling, none for lifting |
| [Load-dependent one-rep-max formula](https://arxiv.org/abs/2603.17495) | Compares sets at different loads, fitted on 303,494 sets from 14,966 app users | Test in stage 2 for load changes. One preprint, not peer reviewed, no measured maxima |

## Open-source projects

The code here is AGPL-3.0-only. MIT and Apache-2.0 code can be included if its notices are kept.

| Project | Licence, where checked | Use |
|---|---|---|
| [MyoSuite's myo-sim](https://pypi.org/project/myo-sim/) 0.3.0 | Apache-2.0, package metadata and licence file | **Best find.** Working 3CC-r code with published rates by muscle group. Reuse the equations and cite the original papers for the rates. Its anatomical models carry separate licences, so leave those out |
| [banister](https://www.npmjs.com/package/banister) 0.16.0 | MIT, package registry | Reference for stage 4 |
| [Dynamax](https://pypi.org/project/dynamax/) 1.0.3 | MIT, package metadata | State tracking with uncertainty, if stage 4 has the data for it |
| [NumPyro](https://pypi.org/project/numpyro/) 0.23.0 | Apache-2.0, package metadata | Fitting shared and personal rates together, same condition |
| [OpenSim](https://pypi.org/project/opensim/) 4.6 | Apache-2.0, package metadata | Not now. Joint mechanics do not address the missing data |
| [openGym](https://github.com/DuarteSantos8/openGym) | AGPL-3.0, from search results, **not verified** | Product ideas for stage 5, such as Hevy and Strong import |

Several open-source trackers also show muscle recovery percentages from fixed half-lives or recovery windows. Judging by their descriptions, none reports a test against real performance, so they are not evidence for ours. Their code was not reviewed.
