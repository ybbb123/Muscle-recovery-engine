# Reproduce the exploratory studies

**Follow-up.** [New study and interval checks](../audit/README.md) include the two previously blocked Zenodo records. The original results below remain available for replication.

Run here, without Python optimisation. Tested on Linux, CPython 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and openpyxl 3.1.5. These are research dependencies only. Use a clean external directory with restricted access. Review the sources below before downloading. Keep individual observations out of Git, logs and public demos.

```bash
set -eu
umask 077
out=$(mktemp -d)
python3 -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install numpy==2.3.5 scipy==1.17.0 openpyxl==3.1.5
export OPENBLAS_NUM_THREADS=1
"$py" -m unittest -v
"$py" data.py "$out"
"$py" benchmark.py "$out" > "$out/results.csv"
diff -u results.csv "$out/results.csv"
"$py" challenges.py "$out"
"$py" challenges.py "$out" compare
"$py" probes.py
"$py" ../phase-03/probe.py
```

The original downloads used curl -fLsS with the URLs assembled in data.py. For an existing verified download pass its folder. Only data.py downloads missing files. A redirect to HTML, changed file or block page must fail closed. Byte pins in [sources.tsv](sources.tsv) refer to the PLOS files on 19 December 2026. Confirm changed files against the publisher before changing pins. Last-place numerical differences can depend on BLAS. Timings are illustrative.

Optional independent upstream probe after source review. [Apache-2.0 file and pin](../upstream.tsv). The local script checks the exact file then executes only the numerical excerpt with NumPy. No full package install.

```bash
curl -fLsS https://raw.githubusercontent.com/MyoHub/myo_sim/5cd36ee4d823bced6cbd7c02424458ed0fefb2b2/myo_sim/physics/fatigue.py -o "$out/fatigue.py"
"$py" probes.py "$out/fatigue.py"
```

## Participant-level extraction ledger

All three PLOS articles specify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and feature publisher-hosted supplements. Credit the respective authors below for derived summaries. Changes comprise selecting columns, pairing, normalising to baseline, calculating statistics and fitting models. Do not imply endorsement. No personal identifiers are output. Each paper is one cohort. Never count a second bout, leg, timepoint, supplementary table or published summary as another sample.

1. [Hight et al., 2017, Adaptations in antagonist co-activation](https://doi.org/10.1371/journal.pone.0189323) · [S2](https://doi.org/10.1371/journal.pone.0189323.s002). Methods, Participants, MVC and eccentric protocol, Results and Fig 3A. Nine active adults (6 men, 3 women, age 24.7 ± 4.8 years, no recent heavy upper-body training) after one exclusion. Dominant elbow flexors, eccentric sets of ten at 120% concentric 1RM with a strength-dependent stopping rule, minimum three sets, repeated after three weeks. Isometric MVC at 90°. MVC_DOMS_ROM A for matching, D for checking paired repetition counts, O:S for pre, immediate, 24, 72 and 168 h torque in N·m, AA:AE VAS. Rows 2–10 and 15–23. Exclude summary rows. O14:S14 repeat bout-one labels. The second block's adjacent headings, participant keys, H:L ratios, U:Y percent changes and published baseline means resolve the block. Pre means ± sample SD 70.25 ± 22.15 and 72.08 ± 22.94 agree to publication precision using unrounded values. VAS file scale differs in appearance from the article's 100 mm line. Use its within-study variation only, no mm inference. D is partly determined by the outcome and is excluded from predictors.
2. [Macgregor & Hunter, 2018, High-threshold motor unit firing](https://doi.org/10.1371/journal.pone.0195051) · [S1](https://doi.org/10.1371/journal.pone.0195051.s001) and [S3](https://doi.org/10.1371/journal.pone.0195051.s003). Methods, experimental design, eccentric protocol, Results and Fig 2. Fourteen recreationally active men aged 25.4 ± 5.4 years. Maximal eccentric knee extensions in sets of 12 to exhaustion, ≥120 s recovery. Each CSV has 140 unique keys (Participant, Control (1)/Damage (2), Day). Last column Peak Torque in N·m or Pain in source scale. Non-dominant leg tested first. Use dominant leg code 2 for primary analysis, code 1 for comparison. Days 0 (pre), 2, 3, 7, 14. The file gives 235.17 ± 49.28 at baseline on the exercised side vs 233.2 ± 47.7 in Participants. Keep the discrepancy open. Ratio of group means at 48 h reproduces the reported 31.4% decline. The average of person-specific changes differs slightly. Never correct the file to match prose.
3. [Wellauer et al., 2025, No acceleration of recovery](https://doi.org/10.1371/journal.pone.0322416) · [S3 Dataset, file s007](https://doi.org/10.1371/journal.pone.0322416.s007). Methods, Muscle strength, Fig 4A and Discussion. Thirty healthy women aged 23.3 ± 2.9 years, 5 × 20 drop jumps and cold, hot or control recovery. Best of three 4 s right knee extension tests. Minimal data set rows 2–31, A ID, B Condition, AJ:AM MVIC and AR:AU DOMS at pre, 24, 48, 72 h. Article specifies N, workbook columns lack units and baseline range is 32.26–78.04. No guessed conversion. Report ratios only. Codes 1, 3, 4 each n=10 reproduce the reported control, cold, hot 24 h losses respectively (43.4 ± 12.9, 38.2 ± 17.7, 37.0 ± 14.5 percentage points). Association inferred by this match, no coding key assumed. Pool for a protocol mixture stress test, no treatment estimate.

No missing strength inputs in the selected rectangles. All intervals are nominal protocol times. Retain worksheets intact locally. Use no EMG rows, free text, CK, anthropometrics or dates in fitting. The 53 participants provide 218 post-bout strength observations on exercised limbs (72 + 56 + 90), plus 56 control observations. Only 156 of the 218 have an earlier post-bout measurement in the same bout. Source data do not establish personal baseline stability.

## Group evidence and acquisition exceptions

Group inputs are literals in challenges.py, not rows in data.py. The linked [Phase 2](../phase-02-datasets-and-recovery-parameters.md) rows for these three studies were checked against article tables. All three articles have CC BY 4.0 notices. The calculations are transformations of their published summaries.

- [Pareja-Blanco et al., 2019](https://www.mdpi.com/2075-4663/7/3/59), Table 3 V1-load block, all 16 means and SD, n=17 men, within-subject squat 3 sets, 4 min rests, four combinations of 60/80% 1RM and 20/40% velocity loss. Immediate assigned 0 for fitting (load changed in 10 s), then 6/24/48 h. Units percent of pre. No covariance available in that table.
- [Refalo et al., 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9908800/), Methods and Table 3, first three pooled rows, all nine changes and SD in m/s, 24 trained adults including 12 women. Crossover bench 6 sets at 75% 1RM. **Probe load was 85% of that 75% load**. Average of three reps, maximal intended velocity, pre to 4 min, 24 h, 48 h. Individual data on request. The [OSF intervention](https://osf.io/34d92/) is different. OSF API showed /Data/Velocity Loss/vl_master.xlsx and a null node licence. No import.
- [Flatt et al., 2019](https://www.mdpi.com/2075-4663/7/10/225), §§2.2–2.3 and Table 2. Ten trained men, squat, bench and pull-down to failure. Confirmed CMJ peak power 4877 ± 432, 4375 ± 404, 4636 ± 321, 4754 ± 427 W (pre, immediate, 24, 48 h). V1.0 rows use medians and IQR. Do not merge with Pareja-Blanco means.
- [Baxter article](https://pmc.ncbi.nlm.nih.gov/articles/PMC10492690/), Abstract, Methods and Fig 4b and discussion of strength. Thirteen older adults, two submaximal eccentric stepper sessions separated by 14 days. Reported 13% 24 h drop concerns eccentric force on bout one. It cannot stand in for an isometric torque target. [DataCite](https://api.datacite.org/dois/10.24339/3cf619ad-ca74-4a3e-91f1-8d52a8cc6d04) lists CC BY 4.0 but no content URL. PURE and DOI landing returned 403. Zenodo records [24657882](https://zenodo.org/records/24657882) and [18506148](https://zenodo.org/records/18506148) were blocked in the original study. The [audit](../audit/README.md) recovered both. Ferreira and the other historical leads remain outside the benchmark. No author contacted.
- Additional retrieval via [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/search) using JOURNAL:"PLoS One" AND (TITLE_ABS:"eccentric exercise" OR TITLE_ABS:"muscle damage") AND TITLE_ABS:recovery returned 28 records. Screened for serial force measurements and accessible tables. [Martins et al. S1](https://doi.org/10.1371/journal.pone.0349880.s004) was DOCX, with protocol prose and a device-parameter table on XML inspection. No machine-readable participant matrix confirmed. Excluded. This is targeted acquisition, not a comprehensive systematic review.

See [analysis](../phase-05-modelling.md) for scoring conventions, [results.csv](results.csv) for aggregate values only. All results are exploratory, including tests added after inspecting results.
