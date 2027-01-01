# Fixed plan: does rest time improve set forecasts?

Written on 29 December 2026 before the test studies were extracted. Three things were already seen: the 2006 bench press table used for fitting, the 2009 upper-body table, and a search snippet with leg press averages from a third study. The slow-fatigue part was added **because** the 2006 table shows reps still falling after set 2, which the published model cannot do. So the 2006 study is for fitting only.

## Studies

- **Fitting:** Willardson and Burkett 2006, bench press, 50% and 80% of one-rep max, 1, 2 and 3 minutes, five sets.
- **Testing:** every study found that reports average reps for each set, taken to failure at a fixed load, at two or more rest times, in healthy adults, from a readable table. Use only the first exercise of a session, since later ones start tired by an unknown amount. All qualifying studies are reported, whatever the result.

## Models

1. Published 3CC-r rates, simplified as in [fatigue.js](../../prototype/static/fatigue.js).
2. The same model with its recovery rate fitted.
3. The two-part model, with fast and slow fatigue fitted.

## Tests

Mean absolute error in reps on sets after the first, averaged within each study, then across studies.

- **A. New people.** Fit on 2006 and forecast every later set of a test study from its first set and the rests. Compare with repeating set 1, and with the average share of set 1 kept at each position in the 2006 study, ignoring rest.
- **B. A new rest time.** Within a study, learn from one rest time and forecast another. The usual-drop rule carries over the average change seen at the learned rest time.

**Useful** means the two-part model beats both simple rules in A, and the usual-drop rule in B, on average and in all but at most one test study. Averages from small groups cannot show accuracy for one lifter.

## Made-up workouts

Lifters with known fatigue rates, one-rep noise and whole reps. Check that the fit finds the rates, that forecasts beat the usual drop when rest varies, and how much is lost when the model is wrong because rest has no effect at all.
