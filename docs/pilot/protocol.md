# Prospective pilot protocol · proposed, not approved

**Status.** Proposal for review, 29 December 2026. No consent or ethics review has taken place, no reviewer has been named, nothing is registered, and nobody has been recruited or contacted. Do not start any stage until the [consent review](#consent-review) is complete and recorded. Every value we chose rather than measured is marked **[A1]** to **[A20]** and listed under [Assumptions](#assumptions).

## Summary

| Item | Proposal |
|---|---|
| Question | On new lifters, does searching the whole history for the three closest weights forecast first-set reps better than the current rule? |
| Outcome | Difference in mean absolute error, in reps, averaged with equal weight per lifter |
| Success margin | The full-history rule must be better by more than **0.10 reps**, judged by the whole 95% interval [A1] |
| Sample | **124 lifters completing, 218 enrolled**, after a separate 20-lifter feasibility stage [A2–A8] |
| Length | 16 weeks each, about 24 scored forecasts per lifter [A5] |
| If the test does not pass | Keep the current rule |

**Expect this test to keep the current rule.** The lead that prompted it was 0.018 reps averaged over two logs. On six later clocked logs, counting rated sets the app could forecast, the full-history rule won once, tied twice and lost three times. Across all eight logs its average error is 0.010 reps *higher*, with a standard deviation (SD) between logs of 0.100. That average uses every forecast for the first two logs, which have no published in-range score. If the true advantage is 0.02 reps, this study has almost no chance of switching rules and about a 71% chance of showing that the two are the same for practical purposes. Fund it only if that second answer, or the [measurement of the current forecast itself](#secondary-questions), is worth having.

## Question and rules

Two frozen rules forecast completed reps on the same set, from the same earlier records.

- **Current rule** (`predict` in [personal.js](../../prototype/static/personal.js)). At an unchanged weight, repeat the last result. Otherwise take the median reps at the three closest weights among the last six visits.
- **Full-history rule** (`local(history, weight, 3)`). Take the median reps at the three closest weights over the entire history, including at an unchanged weight. Newer visits win ties. This is a median of three past results. The plain median of every past result is a different and weaker rule.

[Two public logs](../personal/README.md) first suggested the full-history rule (1.714 against 1.716, and 1.036 against 1.069). They were used to notice the lead, so they cannot confirm it. The [first](../median/README.md) and [second](../median/extension/README.md) follow-ups are spent too. Only new lifters count here.

A lift-level result cannot say which muscle recovered. Chart colours stay limited to reported or inferred involvement whatever this study finds.

## Stages

1. **Consent review.** Completed and recorded before any contact with lifters.
2. **Usability check.** Observe 8 lifters [A9] logging a workout, identifying involved regions, correcting a duplicate, explaining grey and secondary colours, and interpreting a hypothetical set. Measure completion, time, requests for help, mistaken claims of safety, prompt skips and unwanted repetition. Test keyboard and screen reader navigation, colour differences, motion controls and actual phones. Revise and repeat if anyone interprets coverage as clearance.
3. **Feasibility.** 20 lifters [A8] for 10 weeks. Measure forecast noise, repeated-lift clustering, usable forecasts per lifter, nonresponse and dropout. Ask which error reduction would change a real decision. Report noise only and do not compare the rules. These lifters never enter the main sample.
4. **Freeze.** Fix the margin, sample size, code hashes and this protocol in a public registration with an independent timestamp, before any main-study outcome is accessible.
5. **Main study.** Enrol, collect, lock the data, analyse once.

The browser journal cannot be used for stages 3 or 5. Its clock is editable, its median is visible and its backups can be altered. A collection tool with server receipt times, hidden forecasts and an audit trail **does not exist yet** and must be built first.

## Who can take part

Adults aged 18 or over who have trained with weights at least twice a week for the past six months, plan to continue for 16 weeks, and can name two lifts they will each perform first in a workout [A10]. Exclude anyone told by a clinician not to do resistance training, anyone in the feasibility stage, project contributors, and authors of the public logs where known.

Aim for at least 30% women and 30% men, and at least 20% aged 50 or over [A11]. These are recruitment targets. The study is not sized to compare groups.

Lifters keep their own programme. The study never sets a weight, rest period or effort and never asks for extra sets to failure. Use new, directly entered records. Do not import provider exports. [Hevy's terms](../spec/hevy.md) restrict pooling users' data, even with their consent.

## Each forecast

1. **Register before warm-up.** Record one planned first work exercise, variant, equipment, range, side, weight and weight basis, target reps in reserve (RIR) and start time. Save workout order, timing precision, prior exposures known at issue, history revision IDs and rule versions. The server computes and stores both forecasts, and **neither is shown** until the result is committed.
2. **Perform the set.** Score completed reps at the declared stopping instruction. Record actual effort separately. The set must start within 60 minutes either side of the plan [A12].
3. **Keep every opportunity.** Record all ordered warm-ups and work. Caps, changed setup or weight, interruptions, skipped workouts and missing results stay in the ledger with a reason. Never replace a deviation with a later set, and never record an absence as zero.
4. **Update last.** Score both rules, then add the result to the history. A later correction never alters an issued forecast.

**Scored forecast.** Both rules must have six earlier comparable first sets with the same exercise, setup, side, weight basis and target RIR. The planned weight must be supported by that history, as the [app requires](../median/support/README.md). The set must follow the plan. Both rules are always scored on identical sets.

An optional repeatable performance probe under standard conditions can estimate a lifter's own variability. Record it as later exposure. It is not required.

## Primary analysis

For each lifter, average the full-history rule's absolute error minus the current rule's over their scored forecasts. Negative favours the full-history rule. Average those lifter values with equal weight and compute a two-sided 95% t interval across lifters. Include every lifter with at least 12 scored forecasts [A13].

**Margin: 0.10 reps [A1].** This equals one rep of error saved in every ten forecasts. The current rule's average error was 0.93 reps on the [four main rated logs](../median/support/README.md), so it is roughly a tenth of today's error. No lifter has been asked whether that matters. The feasibility interviews may raise or lower it before the freeze. After the freeze it cannot change, and forecast comparisons cannot be used to choose it.

| 95% interval for the difference | Conclusion | Action |
|---|---|---|
| Entirely below −0.10 | Full-history rule is usefully better | Switch, if every [safeguard](#safeguards) also passes |
| Entirely between −0.10 and +0.10 | No practical difference | Keep the current rule and stop testing this change |
| Entirely above +0.10 | Full-history rule is worse | Keep the current rule |
| Anything else | Not settled | Keep the current rule and report the interval |

An interval below zero that crosses −0.10 is **not** a success.

## Sample size

Reproduce with [pilot_size.py](../../experiments/pilot_size.py). [Sizes](planning/size.csv) · [Chance of each conclusion](planning/power.csv) · [Noise in three public logs](planning/noise.csv)

**Step 1, how much one lifter's average varies.**

- True differences between lifters: SD 0.10 reps [A2]. The saved differences on eight clocked logs have an SD of 0.100.
- Noise in a single forecast: SD 1.30 reps [A3]. We measured 0.99 to 1.32 across three public logs.
- Repeated forecasts on one lift are not independent: multiply variance by 1.5 [A4]. We measured 0.65 to 1.24.
- Scored forecasts per completing lifter: 24 [A5]. That is 16 weeks × 3 registered sets = 48, minus 12 to build history on two lifts, × 0.91 with a supported weight × 0.75 completed as planned, rounded down.

SD per lifter = √(0.10² + 1.30² × 1.5 / 24) = **0.340 reps**

**Step 2, how many lifters.** For 80% power [A6] to place the whole 95% interval inside ±0.10 when the rules are truly equal:

n = ((1.960 + 1.282) × 0.340 / 0.10)² = 121.5. The small-sample t correction raises this to **124 completing lifters**.

**Step 3, dropout.** Assume 43% do not reach 12 scored forecasts [A7]. This is the pooled dropout in a [review of 17 chronic-disease app studies](https://doi.org/10.2196/20283) (95% interval 29–57%), which is a different population. 124 / 0.57 = **218 enrolled**.

**What 124 lifters can show**

| True difference, reps per forecast | Switch | No practical difference |
|---:|---:|---:|
| 0 | 0% | 80% |
| −0.02, about the original lead | 0% | 71% |
| −0.05 | <1% | 37% |
| −0.10 | 3% | 3% |
| −0.15 | 37% | 0% |
| −0.20 | 90% | 0% |

The remainder in each row is "not settled". Because the whole interval must clear the margin, the true advantage must be close to 0.20 reps for a reliable switch. One of the eight public logs showed a gain near that size.

**What changes the size**

| Change | Completing | Enrolled |
|---|---:|---:|
| **Proposed** | 124 | 218 |
| Margin 0.05 reps | 488 | 857 |
| Margin 0.15 reps | 57 | 100 |
| Margin 0.20 reps | 33 | 58 |
| 12 scored forecasts each | 235 | 413 |
| 36 scored forecasts each | 87 | 153 |
| SD between lifters 0.15 | 137 | 241 |
| Single-forecast SD 1.0 | 79 | 139 |
| Repeated-lift factor 1.0 | 87 | 153 |
| Repeated-lift factor 2.0 | 161 | 283 |
| 90% power | 153 | 269 |

**Updating after feasibility.** Rerun the calculation with the feasibility noise (upper 80% confidence limit), clustering, forecasts per lifter and dropout. The number of completing lifters may rise, not fall below 124. If it exceeds 200 [A14], do not start the main study. Redesign it instead.

## Safeguards

A switch also requires all of these. A failure keeps the current rule.

| Check | Requirement |
|---|---|
| Unchanged weight and changed weight, separately | Upper 95% bound on the difference below +0.10 reps in each [A15] |
| Women, men, and age 50 or over | No group's average difference above +0.10 reps [A15]. Groups under 20 lifters are reported as inconclusive and block claims about that group |
| Signed bias | Full-history rule within ±0.50 reps on average [A16] |
| Missing results | Conclusion unchanged when all enrolled lifters with any scored forecast are included, and under plausible missingness scenarios fixed at the freeze |

These govern whether the app may show a forecast or range at all, under either rule:

| Check | Requirement |
|---|---|
| Answered fraction | Forecast available for at least 60% of registered sets after the history-building visits [A17] |
| Nominal 80% range | Covers 75–90% of results, averaged by lifter [A18] |
| Range width | Average no more than 6 reps [A18]. The public logs gave 5.59 and 3.95 |

## Secondary questions

Report these with intervals. None can trigger a switch.

- **Is the current rule better than usual performance?** Compare it with the median reps at exactly the same weight, setup and target, where at least three matches exist.
- Compare both rules with the last result, the nearest weight and the plain median of all history on identical sets.
- Report returns within 72 hours at an unchanged weight. Earlier logs disagreed here and hold few cases.
- Report results by history length. In 16 weeks a lift gains roughly 24 visits at most, so this study cannot test the full-history rule on years of records.
- Report sparse history, equipment changes, absent effort and missing outcomes.

Load-only, elapsed-time, ordered-set, effort, overlap and fatigue models may be replayed on the same sets as exploration. Fit any transform on other lifters' data. A model chosen this way needs another set of new lifters. Prompt burden, sequential updating and unseen-site tests are outside this protocol.

## Stopping rules

- No interim comparison of the rules. Only recruitment, missing data and safety reports are reviewed during collection.
- Stop a lifter's participation on request, or if they report an injury or medical advice to stop training. They may keep or withdraw their data, as the consent form sets out.
- Pause everyone if forecasts become visible early, receipt times fail, private data is exposed, or a serious event may be related to the study. Resume only after the reviewer agrees.
- Stop enrolling at 218, or after 12 months [A19]. If fewer than 124 complete, report the interval as it stands without extending.

Publish the result whichever way it falls, including a stopped study.

## Consent review

**Not done.** This is a list for a qualified reviewer, not evidence of approval and not legal advice. Which rules apply depends on where the project and lifters are based, which is undecided [A20]. The points draw on the US [Common Rule consent elements](https://www.ecfr.gov/current/title-45/section-46.116) and [GDPR Article 13](https://gdpr-info.eu/art-13-gdpr/).

**Oversight**

- [ ] Who the reviewer is, their authority and independence, and whether a formal ethics board is required
- [ ] Which countries, and which research, privacy and consumer-health rules apply in each
- [ ] Who is responsible for the study and for the data, with contact details
- [ ] Whether a data protection impact assessment is needed

**What lifters are told**

- [ ] That this is research, its purpose, its 16-week length, what they do and about how many take part
- [ ] A short, plain summary of the key facts first
- [ ] That forecasts are hidden until the result is saved, and why
- [ ] That forecasts are experimental, and are not medical, training, recovery or injury advice
- [ ] Risks: training injury, pressure to match a plan, time burden, loss of privacy
- [ ] Benefits, including that there may be none for them
- [ ] What happens if they are injured, and whether any treatment or compensation is available
- [ ] Costs or payment, and whether payment depends on completing sets
- [ ] That taking part is voluntary, with no penalty for refusing or leaving
- [ ] When the study may end their participation, and how they hear about new findings that matter to them
- [ ] Contacts for questions, rights and injuries, and any right to complain to a regulator

**Data**

- [ ] Exactly which fields are collected and why each is needed. Whether effort, age and sex count as health or sensitive data
- [ ] Legal basis, and separate explicit consent where health data requires it
- [ ] Study-specific identities, with contact and consent details stored apart from training records
- [ ] Storage location, access list, encryption, processors, international transfers and breach response
- [ ] Retention period and deletion schedule, including backups
- [ ] How to see, correct, export or delete data, and what happens to results already analysed after withdrawal
- [ ] Whether data may be reused or published, in what form, and the risk of re-identifying someone from dated workouts
- [ ] That demonstrations, provider or linked data and public study extracts stay out of the study records

**Fairness and safety**

- [ ] Age check, and protection for people who may feel pressed to join, such as clients of a participating coach
- [ ] Health screening questions, and what happens when someone answers yes
- [ ] How adverse events are reported, by when, and who can pause the study
- [ ] Recruitment wording, accessibility and translations
- [ ] The consent form, how consent is recorded, and how changes trigger renewed consent

## Assumptions

None has been confirmed with lifters or a reviewer. "Measured" means a value from spent public logs informed the choice.

| ID | Assumption | Basis | Settled by |
|---|---|---|---|
| A1 | 0.10 reps is the smallest useful improvement | Judgement, about a tenth of the current error | Feasibility interviews, then freeze |
| A2 | True differences between lifters have SD 0.10 | Measured, eight logs of unverified identity | Uncertain until the main study |
| A3 | Single-forecast SD 1.30 | Measured, three logs, near the top of the range | Feasibility |
| A4 | Repeated-lift variance factor 1.5 | Measured at 0.65–1.24, raised for caution | Feasibility |
| A5 | 24 scored forecasts in 16 weeks. Three registered sets a week, two lifts, 91% supported, 75% completed as planned | 91% measured (1,152 of 1,271), rest judgement | Feasibility |
| A6 | 80% power, 5% two-sided error | Convention | Freeze |
| A7 | 43% do not finish | Published review of a different population | Feasibility |
| A8 | 20 feasibility lifters for 10 weeks | Judgement. Gives only a rough noise estimate, hence the upper limit | Reviewer |
| A9 | 8 usability participants | Judgement | Reviewer |
| A10 | Six months' training, twice a week, two named first lifts | Judgement | Reviewer |
| A11 | Recruitment targets by sex and age | Judgement | Reviewer |
| A12 | 60-minute window | Existing app choice, not physiological | Feasibility |
| A13 | At least 12 scored forecasts to enter the primary analysis | Judgement | Freeze |
| A14 | 200 completing lifters is the practical ceiling | Judgement | Project owner |
| A15 | Harm limit of +0.10 reps | Set equal to the margin | Freeze |
| A16 | Bias limit of 0.50 reps | Judgement | Freeze |
| A17 | 60% answered | Judgement | Feasibility |
| A18 | Coverage 75–90%, width 6 reps | Judgement, near the public-log values | Freeze |
| A19 | 12-month enrolment limit | Judgement | Project owner |
| A20 | Country and governing rules undecided | Not known | Project owner and reviewer |

The size calculation also assumes roughly normal lifter averages, a similar number of forecasts per lifter, and that noise in public logs resembles noise under a declared target RIR. Those logs lack verified intent, setup and entry times.

## Beyond this study

For local readiness, preregister separate repeatable probes, unrelated-exercise controls, shuffled mappings, held-out variants and plausible alternative exposure maps. Require transfer superior to controls and stable regional estimates. Collapse indistinguishable groups or withhold the claim. Investigate rest or training choices prospectively before offering timing advice. None of these gates has passed.
