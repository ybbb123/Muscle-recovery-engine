# Does the full-history median hold up in structured training?

**Keep v2 in the app.** The full-history rule beat v2 by 0.198 reps in the fixed-load study. A simpler exponential average beat both. In the separate changing-load study the difference between the median and v2 was uncertain. The regression using load and session number remains promising for structured training. Neither study supports a general recovery adjustment.

[Fixed protocol](protocol.md) · [Source versions](sources.csv) · [Freeze hashes](plan.sha256) · [Counts](flow.csv) · [Paired results](comparisons.csv) · [Recovery inputs](probes.csv) · [Exploratory analysis](exploratory.csv)

## First working set of each exercise

Predict completed reps at the recorded weight once the participant has six earlier eligible visits for that exercise. Keep the two studies separate. Each cell below is mean absolute error in reps, averaging within participant first. Lower is better.

| Rule | Fixed load, 36 people, 3,009 forecasts | Adjusted load, 29 people, 1,079 forecasts |
|---|---:|---:|
| v2 | 1.171 | 1.842 |
| Closest three over full history | 0.973 | **1.818** |
| Last result | 1.171 | 2.342 |
| Nearest load, newest tie | 1.171 | 1.965 |
| Median of last three results | 0.973 | 2.062 |
| Median of all results | 1.173 | 1.895 |
| Frozen first-six median | 1.604 | 2.118 |
| Exponential average, 0.30 on newest result | **0.941** | 1.921 |
| Personal regression on log load and session | 0.923 | 1.632 |

Bold marks the strongest simple rule by observed error in each study. Model rankings are descriptive. All forecasts use only earlier outcomes. Today's recorded load is assumed known. The same participant can contribute multiple exercises. No data from one person set another's parameters.

### Fixed load

V2 repeats the last result. The full-history search breaks ties toward the most recent visits. At fixed load it is exactly the median of the **last three** results. These data test smoothing, with no way to establish a benefit from searching older loads.

- Full history minus v2 was **−0.198 reps** (paired 95% interval −0.237 to −0.156). It helped 34 people, tied for one and lost for one. Exact two-sided sign p = 2.10 × 10⁻⁹.
- Gains were 0.298 on leg press, 0.132 on Smith bench press and 0.163 on chest-supported row. On 1,779 returns one calendar day apart, the gain was 0.199 reps. That rule never uses elapsed time.
- The exponential average beat v2 for all 36 people. Full history lost to that average by 0.032 reps (0.001 to 0.066). Regression improved on the average by only 0.018 reps (0.009 to 0.026), below the 0.05-rep threshold.

### Adjusted load

The traditional arm trained at a target of 8–12 reps to failure, with subsequent loads adjusted from prior performance. Constant ten had error 2.114 reps. The primary comparison here is still full history minus v2.

| Comparison | Forecasts | Difference in reps | Paired 95% interval |
|---|---:|---:|---:|
| All eligible | 1,079 | −0.024 | −0.109 to +0.058 |
| Within earlier load range | 942 | −0.006 | −0.099 to +0.084 |
| Unchanged load | 722 | +0.029 | −0.067 to +0.126 |
| Changed load | 357 | −0.152 | −0.345 to +0.002 |
| Remove anomalous reserve entry | 1,078 | −0.026 | −0.111 to +0.056 |
| Zero RIR in history and targets | 1,041 | −0.049 | −0.129 to +0.031 |

Full history helped 14, tied for one and lost for 14 (sign p = 1). Both the curl and pulldown intervals span zero. Changing loads accounted for the numerical gain. The more favourable changed-load result after restricting to zero RIR is a subgroup of an outcome-selected sample. It cannot justify a change. The median failed the joint [decision rule](protocol.md).

## What did the recovery inputs add?

For each input compare the same regression on the same complete training rows and evaluation targets. Start after six eligible earlier observations per person and exercise. The baseline is the frozen ridge of reps on log load and prescribed session number, with slope penalty six and clipping to the earlier response range. Signed differences are augmented minus baseline.

| Added input | Forecasts | Baseline | With input | Difference and 95% interval |
|---|---:|---:|---:|---:|
| Log calendar days since last attendance | 2,901 | 0.914 | 0.913 | −0.001 [−0.011, +0.008] |
| Pre-session perceived recovery | 3,009 | 0.923 | 0.932 | +0.009 [+0.002, +0.017] |
| Previous attended session RPE | 2,835 | 0.921 | 0.935 | +0.014 [+0.007, +0.022] |
| All three | 2,835 | 0.921 | 0.942 | +0.022 [+0.008, +0.035] |
| Previous first-set RIR, adjusted-load study | 1,020 | 1.623 | 1.625 | +0.003 [−0.007, +0.013] |

Differences use unrounded scores. Previous RIR had limited variation and left errors unchanged for 17 of 29 people. The whole-session RPE score was collected after training, so it can only inform later visits.

**Calendar spacing beat the rotation control but added little to the trend.** Mean error was 0.927 with the earlier gaps cyclically shifted against outcomes. The real gap reduced error by 0.013 (0.004 to 0.024) against that control. Compared with omitting the gap, it helped only 18 of 36 participants. In the six-day group it lowered error by 0.013, while in the three-day group it raised error by 0.012. Session volume, weekday, absences and prescribed frequency are intertwined. These results cannot establish an optimal rest duration or tissue recovery.

## The strongest lead

In the adjusted-load study the regression improved on the strongest simple rule by 0.186 reps (0.124 to 0.249), helping 25 of 29 people. That falls short of the specified 90% consistency threshold. It had also [struggled on routine logs](../controlled/README.md). The same caution applies to exponential smoothing, which lost to v2 by 0.079 reps in this second study.

A **post-hoc** check removed one regression input at a time. At fixed weight, session number alone reproduces the whole regression. In the adjusted-load study error was 1.937 with session number alone, 1.701 with load alone and 1.632 using both. Adding session number to load helped only 17 of 29 people. The prescription itself links today's load to the last outcome. A model can exploit the programme without identifying fatigue.

## Data and limitations

- **Fixed load.** The [OSF project](https://osf.io/ac37g/) describes a randomised trial in resistance-trained men. Source is the [individual workbook](https://osf.io/download/juxe2/), Contents and S5 rows 5–15,556, S10 and S15. No matching paper was verified. Use the deposited protocol and treat authenticity and adherence as unverified beyond the file checks. Nineteen participants were assigned Monday to Saturday, three sets per exercise. Seventeen trained Monday, Wednesday and Friday, six sets per exercise. Both groups trained for eight weeks, in fixed exercise order, at 80% of baseline 1RM rounded to available increments, to reported momentary concentric failure. S5 loads are kg including starting resistance. Two minutes of rest was prescribed. Only the leg press was first in the workout.
- Of 1,320 scheduled sessions, 1,219 were attended, including usable observations before withdrawals. S5 contained 14,292 completed sets. S5 supplied 3,657 first sets. Attendance matched S15, and valid reps summed across all sets matched the session totals. S10 supplied 1,219 pre-warm-up recovery scores on a 0–10 scale. S15 supplied 1,197 session RPE ratings on a modified 0–10 scale 15 minutes after training. Missing previous scores stay missing. Calculate gap from the last attendance using week and weekday. Neither S14 durations nor the statement that visits occurred at the same time of day provide individual timestamps.
- **Adjusted load.** [Hinson et al., preprint](https://doi.org/10.51224/SRXIV.659), §§2.1–2.4.2 and Table 5, [OSF project](https://osf.io/3c7bz/) and [workbook](https://osf.io/download/sd2tk/), Training Descriptives rows 2–6,526. Twenty-two men and seven women trained for 25 visits over ten weeks. Use only the traditional limb's first set of Tonal preacher curls and kneeling lat pulldowns. Four curl sets preceded pulldowns. The other limb used automated reductions within a series, so it is excluded. Curls alternated starting side by visit. The preprint presents loads in kg. The sheet gives no unit label. Use native values within each exercise only.
- Of 1,450 first-set slots, 22 lacked RIR and one had zero reps. Of the remaining 1,427, 1,389 recorded zero RIR. RIR is a workbook field. Independent measurement or estimation accuracy is unverified. One value of 70 prompted a [pre-score clarification](protocol.md#data-clarification-before-scoring). Keep its reps in the primary comparison, withhold that rating from the next lagged feature and report the removal sensitivity. The supervised and unsupervised visits have session indices only. No missing values were filled from later observations.
- Both files are public. No dataset licence was identified in OSF metadata. Keep row-level downloads local. No exact repeated full history of six or more observations was found across people in these and the two [earlier controlled files](../controlled/README.md). De-identified studies with related investigators may still share participants. No claim of 65 verified distinct identities across studies. These files are spent for future confirmation.

Paired intervals resample whole participants 20,000 times with seed 7103. Sign tests omit ties. The primary tests each used a 0.025 threshold. Secondary comparisons and intervals are descriptive, without adjustment for multiple comparisons or ranking models on the same sample. They measure uncertainty in mean errors, not individual forecast ranges.

## Reproduce

Use the [previous environment](../controlled/README.md) and restore autoreg.xlsx and sixweek.xlsx in the same ignored directory for overlap checks. Review terms first. The [initial plan](https://github.com/ybbb123/Muscle-recovery-engine/commit/fcb94e3) and [clarification](https://github.com/ybbb123/Muscle-recovery-engine/commit/c518a69) preceded scoring internally. No external registration.

```sh
set -e
D=artifacts/local/fresh/research
mkdir -p "$D"
tail -n +2 docs/median/frequency/sources.csv | while IFS=, read -r id sha url; do
  curl -fsSL "$url" -o "$D/$id.xlsx"
done
shasum -a 256 -c docs/median/frequency/plan.sha256
python -m experiments.frequency "$D" "$D/check-frequency"
for f in "$D"/check-frequency/*.csv; do cmp "$f" "docs/median/frequency/${f##*/}"; done
python -m unittest tests.test_frequency
node --test experiments/frequency.test.mjs
```

The [reader](../../../experiments/frequency_data.py), [forecast loop](../../../experiments/frequency.mjs) and [aggregation](../../../experiments/frequency.py) reproduced the four files byte for byte. A separate extraction and NumPy solve agreed on both primary rules, the exponential average, both trend errors and the gap error to six decimals.
