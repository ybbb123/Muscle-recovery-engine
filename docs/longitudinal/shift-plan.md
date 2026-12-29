# Additional stress test after seeing 2016

The study analysis script lines 26–30 excluded the sensor transition from 2017 onward. Before examining 2017 loads or durations, the raw year counts showed 1,216,798 rows in 2017, the last full calendar year suitable for a challenge. This is a separate, secondary test within the same archive. We cannot identify deployment per facility or member.

Use **new IDs** with no dated records before 2017 anywhere in the file, across all folds. Ignore 2018 onward. Exclude preview IDs and quarantine possible duplicates across 2009–2017, including matches to old IDs. Repeat the age, date, load, machine, duration and history restrictions. Refuse overlap with previous analysis members. Keep coefficients, variants, calibration radii and baseline choices fixed. Score observations sequentially. Report failures without adjustment.

Repeat the 2016 criteria with the same 16 baselines. Add two challenges before running this test.

* Is the improvement just the trainer's progression rule? Add a table of training-set median deviations from personal EWMA conditional on machine, direction of load change, last duration in tens and EWMA in tens, backing off to broader strata below 40 observations. Compare against an equivalent table that omits the load change, using the frozen model without current load for that comparison. These cell choices are engineering hypotheses.
* Does spacing help in the specific setting where rapid recovery is plausible? Compare the chosen model to its timing ablation for unchanged loads 1–3 calendar days apart. Also report all gaps of 1–3 days and all unchanged loads. These are secondary checks with unadjusted intervals. Even if they pass, people choosing to return early may differ systematically.

Use the original 10,000 member bootstrap draws and simultaneous method on the pooled comparisons. Check the two half years and each machine separately against the original validation winner. No new candidate may replace the original. The no-current-load challenger has a different information set and will be paired separately with the history-only table and EWMA.
