# What held up in the two searches

**Keep the current predictions experimental.** In a new squat replay, the current first-session rule missed by 0.95 reps on average. The rest adjustment missed by 0.93. The difference is too uncertain to justify replacing the rule. The public calf data do not support assuming that everyone with missing training history is accustomed to the session.

## Coverage and limits

[Paper ledger](papers.tsv) · [41 deposit decisions](datasets.tsv) · [150 local file checks and hashes](files.tsv) · [Analysis decisions](protocol.md)

Of 413 workbook papers, 220 full article bodies were retrieved. All 98 earlier article bodies were available. The 318 bodies include 283 XML articles, 26 PDFs and nine HTML articles. The ledger records automated term screening on body text, including mentions outside Results. An indicator for maximal strength can come from a baseline 1RM. A delayed time can describe a different test. Methods and tables were read in detail for selected candidates. This is not a full critical appraisal of every text. The other 193 papers remain unresolved. Records without verified text are excluded from new numerical extraction. No authors contacted.

At least one file was read or inventoried in 27 of the 41 workbook deposits. The 150 files include supplements from both searches and four OSF workbooks. Checks range from archive listings and table structure through paired numerical replay. Repository checksums matched for 65 files. The rest have local hashes only. An archive listing does not mean every nested file was analyzed. No scripts from deposits ran. No third-party raw files are included.

- [Bench volume](https://pubmed.ncbi.nlm.nih.gov/41745678/), Results, Dynamic strength test and Figure 5. The repeated endpoint was mean propulsive velocity at 60% 1RM. Treating this as maximal strength would change the target. The [volume deposit](https://doi.org/10.17632/f9fs3smtcb.1) has differing table sizes and does not establish the same cohort. [Squat, bench and deadlift recovery](https://pubmed.ncbi.nlm.nih.gov/30779596/) similarly uses concentric velocity at 70% 1RM.
- [Failure comparison](https://pubmed.ncbi.nlm.nih.gov/42374131/), protocol, Figure 11 and data availability. Load changes with failure status. Jump and perceptual responses do not supply paired maximal strength. Individual data are available on request.
- [Velocity loss](https://doi.org/10.5281/zenodo.6801210) and [RIR](https://doi.org/10.5281/zenodo.23398334) have exact file matches in the [pooled](../pooled/files.tsv) and [wider](../wider/files.tsv) tests. Reclassifying them as independent replications would inflate evidence.
- [Judo deposit](https://doi.org/10.5281/zenodo.19944853). Raw_Strength column C yields 8, 8, 16 and 16 distinct codes in files 11–14. The participant sheet has 32 data rows. Some squat fields contain fractional values. Without a reconciled key and units, neither 48 participants nor integer repetition counts can be assumed.

## Maximal strength

[All forecasts and errors](strength.csv). For each person compute 100 times post divided by pre in matching units. Average within person across limbs or protocols before averaging across people. The app predicts a median and the probability of reaching 90%. Observed below is a mean of ratios. Error is mean absolute deviation in percentage points. Coverage is for the central 80% interval. Brier error measures probability accuracy, lower is better.

| Available observations | Time | Mean observed | Forecast with unknown history | Error | Reached target | Forecast probability | Brier | Coverage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Calf follow-up | Post | 92.0 | 82.1 | 11.1 | 61% | 34% | .313 | 72% |
| Calf follow-up | 24 h | 93.4 | 90.3 | 9.5 | 56% | 51% | .249 | 78% |
| Calf follow-up | 48 h | 98.2 | 92.2 | 9.3 | 72% | 56% | .228 | 56% |
| Calf, two legs | Post | 98.0 | 82.1 | 16.0 | 88% | 34% | .402 | 64% |
| Isometric knee extension | Post | 74.6 | 82.1 | 13.1 | 14% | 34% | .158 | 77% |

- [Plantar flexion study](https://www.mdpi.com/2076-3417/15/20/11177), Participants and MVIC measurement, [workbook](https://doi.org/10.5281/zenodo.15689820) EQI_RawData AK:AN, rows 2–19. Physically active adults performed three sets of eccentric quasi-isometric or heavy slow exercise. There are only nine rows per coded group in this file. The paper describes recruiting 32. No assumption about why rows are missing. At 24 hours the usual curve's 90% chance increased Brier error from .249 to .366. At 48 hours even a constant 100% strength prediction had slightly lower absolute error, with an uncertain difference.
- [Acute calf deposit](https://doi.org/10.5281/zenodo.15679911), Data F:I, rows 3–23. Two intensities on opposite legs. The workbook has 21 rows versus 20 people described. The two calf deposits could overlap. Both are sensitivity checks only.
- [Knee extension](https://pubmed.ncbi.nlm.nih.gov/26982500/), experimental sessions, Figure 2A and S1 workbook first sheet B:E. Eleven numeric rows (B:E, rows 2–12) from a crossover of traditional and intra-set rest at 50% MVC. The participant column was blank. Pairing assumes the two conditions on one row belong to one person. Dot placeholders were excluded. The unknown forecast underestimated the calf outcomes and overestimated this protocol. Immediate post is approximated by hour zero. Do not extrapolate it to the next day.
- [Muscle length review](https://doi.org/10.5281/zenodo.25009040), Outcomes D, G, J, L and N. [Matched contrasts](length.csv) used primary-angle MVIC means at common times. Seven of nine Long minus Short contrasts were negative. Study averages ranged from −28.5 to +11.1 points. Ratios of group means, some digitized from figures, cannot identify an individual's readiness probability. Exercise-specific length and contraction mode require independent checking before a correction.

## First-session repetitions

[New files](sets.csv) · [Reused data](development.csv) · [Held-out laboratory means](labs.csv)

Each prediction uses only completed sets. The tested adjustment averages the current previous-set retention fraction with the 18-study fraction for that rest and set number, requiring two contributing studies. The laboratory replay refits both fractions without the test lab. Across 13 held-out labs the mean change was −0.076 reps (95% bootstrap interval −0.163 to +0.014). Intervals in the individual tables resample people 4,000 times within a study. Repeated conditions remain together. They do not measure between-lab uncertainty.

- [Meal crossover](https://pubmed.ncbi.nlm.nih.gov/40029149/), Methods, RT session and [OSF](https://osf.io/sc2up/), reps D:F and G:I. Sixteen people completed three trials at 80% 1RM to reported RPE 10 with three minutes between sets. Effort was self-reported. Squat was first. For 96 squat opportunities, repeating the last set missed by 1.74 reps. The candidate minus app difference was −0.023 (−0.095 to +0.044). Bench came second in the same people and cannot serve as independent confirmation.
- [Cooling study](https://pubmed.ncbi.nlm.nih.gov/39453247/), Protocols 1–3 and [OSF](https://osf.io/8csdu/), NC_SET columns. Passive rest was three minutes. Paced unilateral knee extensions improved by 0.107 reps (0.021–0.193) but pullups and pushups worsened by 0.111 and 0.410. Bodyweight and metronome failure are transfer checks. No new exercise support inferred.
- The first-session range test used interval width plus ten times the distance outside the interval. Rounding to nearest improved the squat score from 6.00 to 5.15 but worsened the earlier 90-second squat score from 8.00 to 8.43 and reduced its coverage from 86% to 79%. Range changes are withheld. Unchanged-load development replay excludes mixed-load visits, leaving only four reserve participants. Treat that subset with caution.

## Reproduce the scores

Use the public URLs in files.tsv with the exact local filenames. The extractor checks SHA-256. The second directory contains pooled/sets.csv and wider/sets.csv from the earlier reproduction guides. Store all inputs outside version control. Output is aggregate only.

```sh
python -m experiments.replication_audit artifacts/local/deep
node experiments/replication-audit.mjs artifacts/local/deep/replay.json artifacts/local/universal
```

In strength.csv gap and bounds compare strength error against the unknown-history forecast. In sets.csv gap compares the rest adjustment against the app. scoreLow and scoreHigh compare rounding policies. Per-lab rows summarize study means and the across-lab interval is printed by the script. All data seen here are development evidence for future work.
