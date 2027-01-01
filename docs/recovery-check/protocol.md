# Fixed plan: does "Recovery now" hold on people it never saw?

> **Corrected on 1 January 2027, after the first scoring.** The velocity file was listed as new, but it is the "loss" file the forecast was already built on. It is removed from tests 1, 2 and 10 and kept only for tests 6 and 7, which describe people and do not score the forecast. Everything else is as first written. The earlier text is in the Git history.

Written on 1 January 2027, before any forecast was scored on these studies. The papers' averages and some results had been read while choosing them, so this plan is fixed before scoring, not before reading.

## What is tested

The [published forecast](../recovery/README.md), frozen: strength as a percentage of normal, an 80% range, and the chance of at least 90% of normal. Nothing is refitted in tests 1 to 3.

## Studies

A third search added 4,549 open papers to the 7,712 already screened. A script flagged papers with strength measured a day or more after exercise. They were then read by hand.

**One row per person** (files and hashes in [files.tsv](files.tsv)):

| File | Kind | People | Session | Strength test | Hours |
|---|---|---:|---|---|---|
| [velocity](https://doi.org/10.1113/EP090371) | already used | 37 trained men and women | 5 sets of squats at 70%, stopped at a 20 or 40% loss of speed, twice 8 weeks apart | Leg press hold | 24 |
| [squat](https://doi.org/10.3390/nu13093028) | usual | 16 trained | 3x12 squats at 70% and 45 drop jumps, six times | 1RM squat | 24, 48, 72 |
| [complex](https://doi.org/10.7717/peerj.21649) | usual | 8 trained men, controls | Squats and jumps | 1RM squat, mid-thigh pull | 24, 48 |
| [cooling](https://doi.org/10.3390/ijerph23070887) | unfamiliar | 48 students, mostly women | 6 sets of one-leg knee extension | Knee extension hold | 24, 48, 72 |
| [ages](https://doi.org/10.3390/ijerph19158889) | unfamiliar | 17 men, young and old | 60 maximal knee extensions | Knee extension hold | 24 |
| [overload](https://doi.org/10.3389/fphys.2019.00582) | hard week | 19 trained men and women | 11 sessions in 6 days | Squat and bench, 1RM and hold | 24, 96 |
| [rested](https://doi.org/10.1371/journal.pone.0212870) | none | 31 active adults | No exercise | Mid-thigh pull | 24, 48 |

**Group averages:** [groups.csv](groups.csv), 15 studies, maximal strength only, placebo or untreated people only.

**Rules for choosing.** "Usual" means people who already trained, unless the session was built from lowering reps or jumps alone. The oral contraceptive study counts as usual although it had three hard sessions. Treatments given for recovery are left out, except in the cannabidiol and cooling files, whose authors found little or no effect on strength. Left out: running and football sessions, studies with unclear training history, speed and jump tests, and one study whose spread between people was too small to be believable ([PMC13363766](https://pmc.ncbi.nlm.nih.gov/articles/PMC13363766/)). One value in the velocity file repeats the value before it and is dropped.

## Tests

People count equally within a file, files count equally. Intervals come from resampling people within files.

1. **Usual training, main test.** Squat and complex files. The forecast holds if the 80% range contains 70 to 90% of results, and the stated chance is within 10 points of the share actually ready. Its squared error is also compared with two rules: one fixed chance (the share ready after usual training in the first studies) and "everybody is ready".
2. **The two changes made after seeing scores.** (a) Counting people equally must have a lower squared error on these files than counting studies equally. (b) The seven-day point has no new data unless a file reaches it, and then stays unconfirmed.
3. **Unfamiliar work.** Same as test 1 on the cooling and ages files.
4. **Group averages.** How often the range holds the average, and the mean error of the middle forecast, by kind and by muscle.
5. **Nobody trained.** In the rested file, how often is strength "ready", and how wide is the spread? This is the most any forecast could reach with such a test.
6. **Women and men.** Difference in percentage of normal strength, women minus men, in the same study, hour and session: velocity, cooling and overload.
7. **Stopping later.** 40% minus 20% loss of speed at 24 hours, in the velocity file.
8. **Soreness.** Correlation between soreness and strength kept, at each hour, in the cooling file.
9. **Hard week.** Overload file against the usual forecast at 24 hours. Strength at 96 hours is reported.
10. **Would adding these studies help?** Forecast each file, old and new, from the other old files only, and from all other files and groups. Adding is recommended if the squared error is not worse for either kind and the range is no further from 80%.

Tests 4 to 9 describe. They do not change the app.
