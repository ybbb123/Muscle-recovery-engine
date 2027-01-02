# First shared-engine check

Written on 2027-01-02 after reading study metadata, the abstract, protocol and spreadsheet structure, before extracting individual numerical results or scoring. This is a local analysis plan, not a registered trial. All studies in the [original](../recovery/protocol.md) and [later](../recovery-check/protocol.md) runs are development data. Use only one copy of loss/velocity. Do not tune on the following test.

## Holdout

[Leg press study](https://doi.org/10.1113/EP091705), [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC11061633.1/EPH-109-672-s001.xlsx), SHA-256 295cbe90ebb84e7bfa3cd2804d81f87663b16088bdc06021256343d6f57acb9e. No matching DOI, file or protocol found in the engine training sources. Participants are recreationally active men familiar with resistance exercise. Their prior four weeks of individual training are unknown.

Use MVC sheet, rows 6–17 and 22–33. Match by column B, divide 24 h maximal force F by pre-session C (N), multiply by 100. Require positive baseline and complete pairs. Keep one participant together across the two free-flow visits. Exclude restricted blood flow and early outcomes. Low load targets 30/15/15/15 reps at 30% 1RM. High load targets 4 × 10 at 70%. Report both and average within person. No inference about independent effects of volume versus load.

## Rules

Use the frozen app at b1b33f0. Primary is the unknown-history forecast. Show usual training as a sensitivity analysis only. Compare with 100% strength and always ready, plus empirical distributions from the original eight individual studies at 24 h and at 24–72 h, equal study and person weights. Test a smooth alternative weighting nearby time points by exp(−|time difference| / 24 h). This bandwidth is an exploratory smoothing choice. Use observed fractions above or equal to 90%, median and 10th to 90th percentiles. No labels for populations.

Score absolute strength error in percentage points and Brier score for reaching 90%. Record Yes/No errors, false Yes and false No as shares of all predictions, calibration, interval coverage and width. Yes above 0.5, No below, report ties separately. Pair differences with the app using 4,000 participant bootstrap draws and 95% percentile intervals.

No model promotions from one lab. For a later multi-lab test require improvements over the current and strongest simple rule of at least 1 percentage point in strength error or 0.01 Brier, paired 95% intervals excluding zero, no worsening on the other primary metric, 70–90% coverage for the nominal 80% range and at most ten percentage points overall calibration error. These are engineering thresholds, not physiological cutoffs. Check widths, abstentions, protocols and calibration bins before promotion.
