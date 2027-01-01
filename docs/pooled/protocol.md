# Fixed plan: one engine from all usable published studies

Written on 29 December 2026 before any model here was fitted or scored. The numbers in [sets.csv](sets.csv) and [days.csv](days.csv) had been read, and the five older test studies were already scored in [the rest test](../rest/README.md), so those five are not fresh. The new studies are.

## Which studies

About 2,700 open papers were screened by searching their tables and data files. **Sets:** average reps for every set, each taken to failure at a fixed load with a stated rest, in healthy adults, first exercise only or order balanced, placebo or control condition. **Days:** performance before training and at 24, 48 or 72 hours, with either averages or one row per person.

Left out for stated reasons, not results: sets stopped before failure or capped at a target, a first set above 40 reps, paired sets, medians, exercise done after running, and tables whose totals do not add up. One judo dataset is left out because athletes in different weight classes have nearly the same numbers. One file is left out because it contains people's names. Files that cannot be shared stay outside Git. Only scores are saved.

## Test 1. A new lifter: later sets from set 1 alone

Leave out one **lab** at a time, since one lab's studies share methods. Fit on the rest. Each study counts equally. Main score: error as a percentage of set 1 reps, because loads run from 7 to 37 reps. Error in reps is also given.

Compared: repeating set 1, the average share of set 1 kept at each position, the published 3CC-r rates, the two-part model with one set of rates, and **the two-part model with separate upper and lower body rates (main model)**.

**Passes** if the main model beats both the average share and the published rates, with a 95% interval, from resampling labs, that excludes zero.

## Test 2. Real people, set by set

Four files with one row per person: bench and leg press for 18 people over three sessions ([PMC13029919](https://pmc.ncbi.nlm.nih.gov/articles/PMC13029919/)), bench press ([PMC10079082](https://pmc.ncbi.nlm.nih.gov/articles/PMC10079082/), [PMC7298135](https://pmc.ncbi.nlm.nih.gov/articles/PMC7298135/), control condition) and bench and leg press for 29 people over six sessions ([PMC13499321](https://pmc.ncbi.nlm.nih.gov/articles/PMC13499321/)). Rows that exactly repeat another person's are dropped. Forecast each next set from the sets already done. The model is fitted on Test 1 studies, never on these people.

- **No history (first session):** compare with repeating the last set and with the average share kept between sets. **Main comparison: the average share.**
- **With history:** compare with the app's usual-drop rule. Also score the model with rates adjusted to each person's earlier sessions, and the plain average of that and the usual drop. **Main comparison: that average against the usual drop.**

Each person counts equally within a file, each file equally.

## Test 3. How well could anyone do?

People repeat the same set to failure on different days at the same load ([PMC9070879](https://pmc.ncbi.nlm.nih.gov/articles/PMC9070879/), and first sets in PMC13029919). The spread between repeats gives the error that would remain even if a person's true ability were known.

## Test 4. Recovery between days

Percent change from the same person's baseline. **Usual** training: [PMC12790778](https://pmc.ncbi.nlm.nih.gov/articles/PMC12790778/), [PMC7532781](https://pmc.ncbi.nlm.nih.gov/articles/PMC7532781/), [PMC9542169](https://pmc.ncbi.nlm.nih.gov/articles/PMC9542169/). **Unfamiliar or damaging** exercise: Hight, Macgregor and Wellauer from [the earlier audit](../research/phase-05/README.md), [PMC7265069](https://pmc.ncbi.nlm.nih.gov/articles/PMC7265069/) and [PMC4824899](https://pmc.ncbi.nlm.nih.gov/articles/PMC4824899/). Averages in days.csv are shown beside these and not scored.

Within each kind, leave out one study at a time and compare:

1. No change: fully recovered.
2. The other studies' average change at that hour.
3. A curve that starts from this person's own drop straight after training and fades at one rate fitted to the other studies, where that drop was measured.

**Passes** for a kind if option 2 or 3 beats no change on average and in every left-out study. With three to five studies this is a screen, not proof.
