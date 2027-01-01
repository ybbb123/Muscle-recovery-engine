# Fixed plan: does wider research make the engine more accurate?

Written on 1 January 2027 before any model or rule here was scored. The numbers in [sets.csv](sets.csv), [early.csv](early.csv) and [days.csv](days.csv) had been read while collecting them, so the results were not hidden, but no forecast had been run. The engine, its rates and the average drop are frozen as fitted to [the first 18 studies](../pooled/README.md).

## Which studies

7,712 open papers were screened by searching tables and data files, aimed at the gaps in the first sweep: rows, curls, deadlifts, sets stopped early, long rests, women, and recovery after usual training. Some overlap the first 2,700.

**Sets to failure** follow the first plan's rules: average reps for every set at a fixed load with a stated rest, healthy adults, first exercise only or order balanced, control condition. Left out for stated reasons, not results: capped sets, a first set above 40 reps, paired sets, medians, loads changed between sets, deliberately slow tempos, and caffeine without a placebo.

## Test 1. New groups, sets to failure

Forecast later sets from set 1 with the frozen engine. Compared with the frozen average share of set 1 kept. Error is a percentage of set 1 reps. Each study counts equally.

**Passes** if the engine beats the average share on labs it has never seen, with a 95% interval from resampling labs that excludes zero. The Katowice lab is already in the first 18 studies, so its new studies are reported apart. Results are also shown by lift. Curls and calf raises are new lifts.

**Does adding the studies help?** Leave out each lab in turn, across old and new labs. Fit once on the other old studies and once on the other old and new studies. Compare the error on old labs.

## Test 2. Sets stopped short of failure

**Groups** ([early.csv](early.csv)): four studies. One fixes reps left at 0, 1 or 3 and reports the first and last of six sets. Three stop at a bar speed or speed loss, so reps left is not stated. There it is taken as the reps the Epley formula allows at that load minus set 1, never below zero. Compared: repeat set 1, the average share of set 1, and the engine with reps left. **Passes** if the engine beats both on average and in at least three of four studies. With four studies this is a screen.

**Real people** ([PMC12360324](https://pmc.ncbi.nlm.nih.gov/articles/PMC12360324/)): 19 trained men and women, six weeks of bench and squat, every set stopped at a set speed loss. Rest and load are not in the file, so the fatigue model cannot run. History is earlier weeks only, since the order of days within a week is not stated. Forecast each next set from the last one. Compared: repeat the last set, the average share between sets, and the app's usual drop. **Passes** if the usual drop beats repeating the last set with a 95% interval, from resampling people, that excludes zero.

## Test 3. Real people, sets to failure

- **Squat**, 75% of max, 90 s rest, 14 trained men, three dated sessions ([PMC11243969](https://pmc.ncbi.nlm.nih.gov/articles/PMC11243969/)). Two sessions had a short heavy or light primer ten minutes before. All three are used in date order.
- **Bench and squat**, 80% of max, 5 min rest, 15 trained men, one session ([data](https://zenodo.org/records/24707080), [paper](https://doi.org/10.3390/jfmk11040523)).

**First session, main comparison: relearn minus average share.** Relearn re-estimates strength after every set. It was found by exploring the first sweep and needs this fresh test. It **passes** if it beats the average share with an interval, from resampling people within files, that excludes zero. Also scored: the plain average of the two, and how often the app's first-session range holds the result.

**Later sessions** (squat only): the app's blend against the usual drop.

## Test 4. How well do people judge reps left?

In the second file, lifters called out when they thought three and one reps were left, then went to failure. Report the average miss and its direction by lift and set. Nothing is fitted.

## Test 5. Recovery between days

Group averages ([days.csv](days.csv)). Forecasts are frozen from the first sweep's files: the average change at each hour after usual and after damaging training. Measures within a group are averaged, groups within a study too. Compare no change with the average of the matching kind. Training kind follows the paper: damaging if its authors designed it to cause damage. **Passes** for usual training if the average curve beats no change in at least four of the five studies. Men and women are also shown apart.
