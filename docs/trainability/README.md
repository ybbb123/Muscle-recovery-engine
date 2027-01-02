# How reliable is a Yes or No?

**Keep the existing strength curves experimental.** In one additional leg press study the app would have said Yes in all 24 visits, with only 51% confidence when training history was missing. Strength actually met the target in 23 visits. Always predicting Yes would have made the same decisions. This test reveals underconfidence and provides very little information about identifying a No.

The [protocol](protocol.md) and its [local hash](protocol.sha256) were saved after reading the study design and before extracting and scoring the individual outcomes. This is a single external check. Its results are now development evidence. None of the alternatives passed the multi-lab requirement.

## What Forma estimates

The [shared engine](../../prototype/static/recovery.js) uses the same forecast for everyone with the same recorded history. Training familiarity is an exposure assumption. There are no demographic models. The target is maximal strength relative to the person's own pre-session test. The app infers this for a region from exercise mappings and pooled studies. It cannot measure isolated tissue or establish whether training is safe.

- Recovered is the estimated median. The central 80% range can extend above 100%.
- Trainable predicts whether strength reaches at least 90% of normal. Above 50% probability gives Yes. Below 50% gives No. An exact tie displays Even odds. With no eligible work in seven days the app has no estimate.
- Confidence is the estimated probability of the answer shown. The decision uses the unrounded probability. A 25% chance of hitting the target gives No with 75% confidence. The probability can be poorly calibrated.
- The same side must have prior logged work in the preceding four weeks for the familiar curve. A longer gap uses the unfamiliar curve. With no prior record for that muscle, the app uses the existing equal mixture. Previously, even an unrelated old leg workout could make the first chest workout count as unfamiliar. Neither the four-week rule nor completeness of a journal has been validated.
- The map, list, strength outlook and simulation use the same session records. The least likely qualifying session determines the current answer. The outlook rechecks all recorded sessions at each future hour. Selecting a different prior history previews a conditional estimate without changing the journal. The simulator shows the baseline without new work and additional involvement separately. It cannot infer how many reps or how much strength a proposed workout will cost.

The app still uses [the earlier empirical tables](../recovery/README.md). After familiar work the separate probability adjustment reaches 90% at 24 hours and stays there. It can disagree with the percentile distribution. For instance, at 24 hours the lower tenth percentile is 85.1% while the separate rule assigns 90% probability to reaching 90%. The app flags the adjustment. Between zero and 24 hours values are interpolated. Removing the waiting rule changes the decision policy and gives no new evidence about the first day.

## Independent study check

[Norbury et al., Experimental Physiology](https://doi.org/10.1113/EP091705), Methods under Participants, Experimental procedures and Leg press exercise, Results under Neuromuscular responses and Figure 5. The article carries [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [supplement](files.tsv) stays local. Only aggregate analyses are included here.

Twelve recreationally active men familiar with resistance exercise completed both unrestricted protocols in a randomized crossover. The low-load target was 30/15/15/15 unilateral leg presses at 30% 1RM with 30 seconds rest. High load targeted four sets of ten at 70% with 53 seconds rest. Prior individual training histories were unavailable. Blood flow restriction visits were excluded.

In worksheet MVC, IDs in B6:B17 and B22:B33 paired each person's visits. C and F give pre-session and 24-hour maximal force in newtons. All 12 pairs were complete. Mean force went from 783.67 to 778.50 N and from 784.58 to 774.67 N respectively. The outcome is 100 × F/C per visit. Mean individual ratios were 99.35% and 98.85%. All low-load visits and 11 high-load visits met the target. Load, repetitions and rest changed together.

| Forecast | Mean absolute error in strength points | Chance of meeting target | Brier score ↓ | 80% range coverage |
|---|---:|---:|---:|---:|
| Current, history unknown | 9.24 | 50.7% | 0.2435 | 70.8% |
| Current, assuming familiar | 5.33 | 90.0% | 0.0433 | 66.7% |
| Always 100% strength and Yes | 4.87 | 100% | 0.0417 | — |
| Fixed empirical distribution | 9.21 | 50.8% | 0.2425 | 70.8% |
| Empirical at 24 hours | 9.61 | 49.6% | 0.2534 | 70.8% |
| Smoothed by time | 10.92 | 47.1% | 0.2770 | 70.8% |

[All scores and widths](leg.csv) · [Paired differences and 95% intervals](paired.csv) · [Scoring code](../../experiments/trainability.mjs)

Always predicting 100% reduced strength error by 4.38 points (95% interval 1.65–6.83) versus the unknown-history forecast. Treating everyone as familiar reduced it by 3.91 points (2.31–5.27). That sensitivity analysis cannot justify assuming familiarity in a new journal. Each interval resamples 12 people with both visits, so it cannot quantify between-lab variability. The dashboard decision flips between the 49.6% and 50.7% estimates despite very similar probability errors.

## Development studies and personal learning

[Study-level replay](development.csv) holds out each of 12 individual datasets in turn at 24, 48 and 72 hours. Fit and evaluation weight studies equally, then people equally. The exact-hour rule increased Brier error by 0.0062 (95% interval 0.0014–0.0115) versus the fixed rule. Smoothing increased it by 0.0027 (−0.0027 to 0.0079). These are exploratory paired bootstrap intervals resampling studies and then people, conditional on fitted predictions. Existing cohorts have been used repeatedly.

[Confidence audit](calibration.csv) replays the current adjustment on the four previously scored follow-up studies using their protocol labels. In the 70–79% bin, mean confidence was 75.2% and only 45.6% of answers were right. The 90% bin had 97.9% correct. People can enter multiple bins. The adjustment was chosen using these data. Confidence needs fresh calibration, especially for unfamiliar training.

[Personal update](personal.csv) uses the two ordered 24-hour leg press tests in the [velocity-loss study](../recovery-check/protocol.md), eight weeks apart. The file named velocity is byte-identical to loss, so both names are excluded from the reference. Of 37 people, 36 had usable pairs after the earlier duplicate-value exclusion. Blending the first result equally with a frozen familiar-session median lowered error from 5.08 to 4.97 points. The paired difference was −0.12 (−1.13 to 0.87). The apparent 2.98-point gain against an indiscriminate pooled baseline disappeared against the stronger comparator. No personal correction was promoted.

[Context test](context.csv) uses the [controlled curl workbook](../median/controlled/README.md), session data H:L and pump A:G. The [extractor](../../experiments/context.py) verifies the original source hash. The [replay](../../experiments/context.mjs) predicts first-set reps per arm from log load and visit number after six complete earlier examples. Each added feature uses the previous scheduled visit. Scores pair the same opportunities, average by lifter and bootstrap 34 lifters. Reports are analyzed in recorded units. Their timing does not support a claim about same-day sleep or nutrition.

- Previous sets improved error by 0.008 reps. A workload feature carrying half its previous value per visit improved it by 0.021 reps across 882 forecasts (95% interval 0.0001–0.045). Half is an exploratory weight. Calendar times are missing. This misses the project's 0.05-rep threshold.
- Previous stress, sleep quality, sleep quantity and nutrition increased prediction error by 0.030–0.062 reps. These six exploratory comparisons use no multiplicity correction. They cannot establish causal effects or validate strength recovery.
- Published data here do not establish a reliable mapping from overlapping exercises, varying workloads or wearable signals to a specific muscle's strength. Keep these outside the live estimator. Test new candidates on fresh, timestamped repeat observations before promotion.

## Evidence search and reproduction

On 2027-01-02 a targeted [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/) search returned [98 records](screen.tsv). The search can overlap earlier sweeps. The query was

```
OPEN_ACCESS:Y AND HAS_SUPPL:Y AND (TITLE_ABS:"muscle damage" OR TITLE_ABS:"resistance exercise" OR TITLE_ABS:"eccentric exercise" OR TITLE_ABS:"resistance training") AND (TITLE_ABS:"strength" OR TITLE_ABS:"torque" OR TITLE_ABS:"force") AND (TITLE_ABS:"24 h" OR TITLE_ABS:"48 h" OR TITLE_ABS:"72 h" OR TITLE_ABS:"24 hours" OR TITLE_ABS:"48 hours")
```

Scanned full-text XML for links to spreadsheets, CSV, SAV, ZIP, OSF, Figshare, Zenodo and Mendeley. Forty-three records contained candidate links. The index records links, not verified data availability. Prioritized direct maximal strength, paired measurements, accessible supplements and resistance exercise. Hight, velocity, complex, roller and power were already used. PMC9098813 used downhill walking. PMC13092287 reports jump outcomes. The PMC7924734 squat file lacks a follow-up maximal strength column. Only the new leg press file was scored. This search did not inspect every archive, paywalled paper or author-held dataset.

From the repository root with Node 24, Python replication dependencies and Poppler or pypdf installed, run

```sh
set -e
D=artifacts/local/universal
shasum -a 256 -c docs/trainability/protocol.sha256
python -m experiments.people "$D/pooled"
python -m experiments.recovery_check "$D/check"
python -m experiments.trainability "$D/screen"
mkdir -p "$D/scores"
node experiments/trainability.mjs "$D" "$D/scores"
for name in leg development paired calibration personal; do
  cmp "$D/scores/$name.csv" "docs/trainability/$name.csv"
done
# Optional public workbook from the controlled study reproduction guide
python -m experiments.context artifacts/local/fresh/research/autoreg.xlsx "$D/scores/context.csv"
cmp "$D/scores/context.csv" docs/trainability/context.csv
```

Raw worksheets and individual rows stay under ignored local storage. See the [handoff](../codex-handoff.md) for verification and rollback.

## Software verification

At this revision the complete test runs passed 120 Node and 90 Python tests. The Python run used the existing longitudinal environment with optional dependencies, one OpenMP thread and four Polars threads. With default parallelism a short prefix differed from a full batch by up to 1.14 × 10⁻¹³ in the exponential discount feature. The prefix test now tolerates two floating-point steps only in that column. The changed-future test remains exact. No duration estimator changed.

Headless Chromium exercised all 52 map paths across 23 regions, the decision before 24 hours, the missing-history preview, slider, journal and simulator. Checks covered 320–1400 CSS pixels, light and dark themes, reduced motion and 225 control responses. All 298 movement records and stills loaded. Four representative motions rendered in the media test. These are software and layout checks. Independent anatomical review, real phone performance and prospective calibration remain open.

A local Node 24 timing check used 10,000 synthetic sessions spaced 12 hours apart, three sets each affecting chest and triceps. Over 50 runs after ten warmups, the 95th percentile was 6.02 ms for both sides together and 0.50 ms for 100 hourly projections of one region from cached sessions. These times omit browser rendering and journal reconciliation.

[Dashboard](../studio/desktop.png) · [Phone outlook](../studio/outlook.png) · [Browser regression](../../prototype/check_journal.py)
