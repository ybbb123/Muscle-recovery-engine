# How much should a logged RPE count? Plan

Written on 1 January 2027, before any score below was computed. The files were opened first to check their columns. Both logs were used in [earlier](../median/effort/README.md) [tests](../median/strong/README.md), so a good result here is a lead, not a confirmation.

**Idea.** RPE 8 means about two reps left. To compare sets stopped at different efforts, move an earlier result towards today's planned effort:

`reps at planned effort = reps logged + trust × (reps left then − reps left planned)`

Trust 0 ignores RPE. Trust 1 believes it fully.

## 1. What is one rated rep worth?

[Wiedenmann et al. 2026](https://doi.org/10.5281/zenodo.18506148), CC BY 4.0. Lifters said when they thought four and then two reps remained, then went to failure. Drop exact duplicate rows and sets with a missing count. Average within a person, then across people.

- **Worth of a rated rep**: reps done between the two calls, divided by two. This is the trust that best converts one rating into another within a set.
- **Miss**: the average distance between the reps left and the call, at four and at two.

## 2. Does it help on real logs?

- **Logs.** KK (Strong) and SM, with the pins and eligibility of the earlier tests. SM from March 2023 on, as before. A rating counts only from 6 to 10.
- **Target.** Reps on the first working set at the weight used. Its own rating stands in for the effort planned. This flatters trust above 0, because the rating is given after the set.
- **Rule.** The app's rule, unchanged, on reps moved as above. An unrated earlier set is used as logged. At least six earlier first sets, and a rated target.
- **Trusts.** 0, 0.25, 0.5, 0.75, 1. The planned comparison is **0.5 against 0**.
- **Control.** The same with the earlier ratings shuffled within an exercise, 200 times. A benefit that survives shuffling is not from the ratings.
- **Next set.** Same test on sets after the first at an unchanged weight: last set's reps, moved for effort, against the last set's reps as logged.

## 3. Decision

RPE enters the forecast only if trust 0.5 beats trust 0 on **both** logs for first sets. If it does not, RPE is shown but not used. The trust in the app is the smaller of 0.5 and the worth found in part 1, whatever value scores best in part 2. An RPE never makes a set unusable, and never moves a result by more than two reps.
