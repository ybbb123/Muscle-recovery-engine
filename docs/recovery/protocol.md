# Fixed plan: how recovered is this muscle now?

Written on 1 January 2027 before these forecasts were scored. The numbers had been read, and the same files were used in [earlier tests](../pooled/README.md#recovery-between-days) of the average change. What is new is forecasting the **whole spread of outcomes**, so the app can state a chance and a range.

## What is forecast

Strength now, as a percentage of the same person's strength before the session. The app shows three numbers from one forecast:

- **Recovered:** the middle forecast.
- **Likely range:** where 80% of people fall.
- **Chance of being ready:** the chance that strength is at least 90% of normal.

The 90% line is a choice, not a biological limit. A smaller gap is hard to tell from normal day-to-day variation. None of this measures injury risk.

## Data

**One row per person, maximal strength only.** The eight files in the first sweep: three after usual training, five after unfamiliar or damaging exercise.

**Group averages, maximal strength only**, so the spread reflects how much studies differ: [squat session in men and women](https://pmc.ncbi.nlm.nih.gov/articles/PMC6206044/) and [whole-body session](https://pmc.ncbi.nlm.nih.gov/articles/PMC6724581/) after usual training, and [knee extension and leg press](https://pmc.ncbi.nlm.nih.gov/articles/PMC10286608/) after unfamiliar training. Speed, jump, power and rep measures are left out because they are not strength. A group average is given the spread of people around their own study's average, pooled over the files of the same kind.

## Method

For each kind of training, and right after, 24, 48 and 72 hours, pool every result with each study counting equally and each person equally within it. Read off the percentiles. Between those hours, move each percentile in a straight line. Nothing else is fitted. When the kind of training is unknown, mix the two kinds half and half.

## Test

Leave out one file at a time and forecast every person in it at 24, 48 and 72 hours from the other studies. Each person counts equally within a file, each file equally.

- **Chance:** squared error between the stated chance and what happened. Compared with (a) the same chance for everybody, the share ready in the other studies whatever the kind or hour, and (b) everybody is ready.
- **Range:** how often the 80% range holds the result.

**Passes** if the chance beats both comparisons, with 95% intervals from resampling people within files that exclude zero, and the range holds 70 to 90% of results on average across files.

Also reported, whatever the result: each kind alone, each file, how often people were ready among forecasts of similar chance, and how the unknown mix does. If usual training alone does not beat its own share ready, the app must say that time since training adds little there.
