# Sensitivity to a possible default effort rating

Internal freeze after schema, clock, duplicate, set ordering and effort checks, before forecast errors. No external registration. Use the [existing rules](../protocol.md) on one additional public visualisation export. No tuning or deployment, even on a favourable result. The previous studies are spent. Exclude a second candidate whose 128 exercise and clock pairs all matched the earlier failure log.

The pinned [public dataset](https://github.com/s-mis/hevy-data-visualisation/tree/67237a97a0b47b7d09a0fc70c5c59bd96d395393) has kg, reps, workout start and RPE. It lacks set order and warm-up flags. First listed row per exact exercise and clock is only a proxy. Require contiguous blocks, a complete sequential file index and valid first-row load and reps. Never promote a later set. Use the original local clock at minute precision. Verify no exact title and minute collisions with the 11 earlier logs. Do not infer effort intent or inter-set rest. Never publish rows.

November 2022 through February 2023 shows a single RPE value of 8 on every row. That could be a default, including in later months. Before analysing errors fix these samples.

- First listed sets from March 2023 onwards, discarding all earlier history.
- Same period, treating every 8 as missing for both history and evaluation.
- Same restricted targets, restoring 8s to the historical record only. Compare to the preceding sample to isolate history selection.
- Complete archive, including the constant-rating months, as a separate diagnostic.

Keep every eligible opportunity after six prior visits per exercise. Show the load-supported subset separately using the app function with that sample's own prior history. Compare v2, closest three across all history, the unweighted median of all reps, last and nearest load. Report mean absolute errors, signed biases, disagreements and counts. Compare unchanged and changed load and unchanged within 72 hours only on adjacent blocks, as before. No participant confidence interval from a single source.

Test one elapsed-time adjustment on the March onwards sample with all ratings. Predict the next residual (actual minus v2) by fitting an intercept and slope on log2 hours since the previous same-exercise visit, using only that exercise's earlier residuals. Start after six prior residuals. Standardise log gaps within this training history (population SD), penalise the slope by six, use mean only at zero variance. Include raw v2, closest three, mean residual alone and a control with the same training gaps randomly permuted against responses (200 permutations, NumPy seed 7103 reset for each forecast, average absolute losses). Leave today's known gap intact. No clipping. Score only supported loads for this check, fitting on all prior residuals. Timing is observational. No physiological interpretation or promotion. This is an exploratory stress test, ineligible for the primary comparison.
