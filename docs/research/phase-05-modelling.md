# Phase 5 · What can actually be predicted?

**Audit update.** See the [audit](audit/README.md) for comparisons against personal offset, predictive interval checks and repeated first sets. Standardised test findings do not transfer automatically to routine training.

19 December 2026 · [Protocol, licences, data locations and reproduction](phase-05/README.md) · [210 aggregate result rows](phase-05/results.csv) · [Integrated specification](../technical-specification.md)

**Decision.** Start with a forecast for a named test, its protocol and a known observation time. Use a matched time-bin population estimate as the frozen comparator. Challenge it first with the person's last comparable measurement plus the mean between-test change. Reserve regularised conditional predictions for targets that beat both. The evidence here supports testing a feedback loop. It does not support shipping learned personal decay constants or a numerical muscle map.

## 1. What the raw files changed

The following are means ± between-person sample SD of 100 × (measured performance / that same person's pre-bout result − 1). Values are **percentage points of change**. A positive value is allowed. The column labelled post is a real immediate measurement, separate from the baseline. Blank cells are unmeasured.

| Cohort | post | 24 h | 48 h | 72 h | 168 h | 336 h |
|---|---:|---:|---:|---:|---:|---:|
| Hight elbow MVC, first bout, n=9 | −48.22 ± 10.25 | −31.22 ± 12.92 | | −15.32 ± 12.11 | −1.82 ± 8.01 | |
| Same people, second bout | −49.86 ± 15.62 | −23.80 ± 9.65 | | −11.41 ± 4.30 | −3.77 ± 4.58 | |
| Macgregor knee torque, n=14 | | | −31.34 ± 15.66 | −21.10 ± 20.68 | −9.19 ± 15.77 | −3.68 ± 16.05 |
| Contralateral control, same people | | | −0.53 ± 9.58 | +0.20 ± 8.77 | +4.56 ± 13.16 | +3.09 ± 13.14 |
| Wellauer knee force, n=30 | | −39.53 ± 14.93 | −28.59 ± 13.70 | −19.28 ± 15.03 | | |

- Hight's second-minus-first paired contrasts were −1.64 ± 9.23 immediately, +7.42 ± 8.58 at 24 h, +3.92 ± 12.68 at 72 h and −1.94 ± 11.20 at one week. The article's Results locates the between-bout difference at 24 h. Use the verified series above in place of Phase 2's figure approximations. The abstract's rounded −32 vs −25 is unsuitable as an immediate dose coefficient. Fixed protection on every horizon fails even as a description of these means.
- The Macgregor control leg varies considerably. Day-seven non-significance does not restore everyone's baseline. The exercised side worsened across 8 of 42 consecutive post-test pairs. Wellauer had 2/60, Hight 1/27 and 0/27. This can arise from measurement error, not necessarily a delayed process. A monotone latent decay may be reasonable, but forcing monotone observations suppresses real uncertainty.
- Refalo trained at 75% 1RM and **tested** at 85% of that load. Failure minus 3 RIR was −0.10, −0.03 and −0.01 m/s at 4 min, 24 and 48 h. Distinguish performed effort, planned effort, achieved reps and test conditions. Do not infer the paired SD or an individual RIR multiplier from the table.
- Reproduced Phase 2 Pareja-Blanco least squares exactly to printed precision (A, tau hours, RMSE) for 60/20 (15.33, 28.59, 3.47), 60/40 (32.59, 3.02, 5.09), 80/20 (21.28, 3.71, 2.07), 80/40 (17.94, 28.79, 4.83). Then held out one arm at a time and fitted the remaining three-arm mean. MAE over 16 cells was **3.221** for time-specific means, **5.227** for one exponential and **3.427** for two on the grid below. Same participants across arms, no independent subject claim. Four points do not identify four dynamic parameters robustly.

## 2. Experimental design

[benchmark.py](phase-05/benchmark.py) leaves out a whole person. For Hight the within-bout tests use only that bout for everyone. Cross-bout tests remove the person from both training blocks. For each eligible later test issue a one-step forecast from strictly earlier post-tests. All future training-person outcomes may be used to build the reference curve as in a previously completed study. This is retrospective rolling observation, not prospective calendar validation. The experiments require a pre-bout baseline and at least one later test, except for the separate repeat-bout challenge. They do **not** test learning from ordinary workout logs alone.

**Frozen** is the training-people mean by protocol and time. Compare zero change, last measured change, training median and fitted deficits Σ aᵢ exp(−t/τᵢ) with one or two distinct time constants chosen by least squares from 3, 6, 12, 24, 48, 72, 120, 168, 336, 720 h and nonnegative amplitudes (NNLS). This illustrative grid precedes no claim about priors. It cannot generate above-baseline means. The frozen model knows the protocol schedule, an advantage over an unconstrained time extrapolator.

**Offset** predicts the next training mean plus the last observed residual from its own training mean. **Update** estimates a joint mean and covariance of observations from training participants, replaces S with C = (1−λ)S + λ diag(S), then conditions on an available prefix h to predict target y.

```text
b = pseudoinverse(C_hh) C_hy
mean = μ_y + (h − μ_h)ᵀ b
variance = C_yy − C_yh b
```

Use λ=0.25 as an illustrative shrinkage choice with 0.05 and 0.75 sensitivity runs. This is Gaussian conditioning with plug-in moments, analogous to regularised linear regression. It learns associations between measurements. It cannot separate latent fatigue from individual test bias. The soreness and both challengers use the same approach with earlier ratings alone or added to earlier strength. Each model is fit separately within a study. There is no untouched release test set. All reported results are exploratory and can now only inform a future locked protocol.

**Partially pooled intercept.** In a follow-up comparison, assume a common random shift of a person's whole trajectory. Estimate its variance v from the mean off-diagonal covariance across the training times through the target, bounded by zero and the mean marginal variance. The residual variance r is the difference (floor 1e−10). Add v × sum(previous residuals)/(r + count × v) to the target mean. Predictive variance r + rv/(r + count × v) includes a new error term. MAEs 7.97, 6.48, 10.75 and 7.09 in H1, H2, M and W respectively. It beats the frozen mean on three grids but never leads the field. A stable personal shift is too restrictive for these changing time profiles.

**Scoring.** Equal weight per forecast within a run, each participant contributes equally on this complete grid. Results include MAE and RMSE in points, native N·m MAE by rescaling with the observed pre-test where verified, Gaussian negative log predictive density, Gaussian CRPS, central interval coverage (%) and mean width at 50/80/90/95%. Lower losses are better. For point-only rules a common training-target SD is a reference uncertainty wrapper, not a fitted residual distribution. Conditional predictions use the Schur complement above. The comparison in challenges.py instead uses training increment SD for offset. No parameter-uncertainty correction. Widths need independent calibration.

## 3. Results that decide the architecture

| Forecast set | Points | Zero | Last | Frozen | One exp | Two exp | Offset | Update | Soreness | Both |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hight first | 27 | 17.24 | 15.69 | 8.71 | 9.52 | 8.75 | 7.28 | 9.52 | 11.01 | 11.94 |
| Hight second | 27 | 13.30 | 15.36 | 5.14 | 4.95 | 5.09 | 7.34 | 5.81 | 5.89 | 7.10 |
| Macgregor | 42 | 16.73 | 12.17 | 13.71 | 13.60 | 13.62 | 10.32 | 9.73 | 14.08 | 9.93 |
| Wellauer | 60 | 24.06 | 10.57 | 11.82 | 11.72 | 11.80 | 6.63 | 7.13 | 11.86 | 7.21 |

MAE in points. No overall winner. Macgregor's update improves the pooled result yet **worsens 168 h MAE by 1.38**. Its N·m MAE falls from 29.59 to 21.52 overall. Hight first rises from 5.75 to 6.47 N·m. Soreness alone loses to frozen in all four settings. Keep it visible as its own outcome. A weak-to-strong shrinkage sweep changes update MAE from 9.42 to 11.91 for Macgregor and 6.61 to 9.88 for Wellauer. This sensitivity matters more than small differences between curve families.

| Study | Update minus frozen MAE, descriptive 95% range | CRPS frozen → update | 90% coverage frozen → update | Width frozen → update |
|---|---|---|---|---|
| Hight first | +0.81 [−2.12, +4.85] | 6.73 → 7.23 | 88.9 → 77.8% | 35.76 → 29.17 |
| Hight second | +0.67 [−0.40, +2.20] | 3.85 → 4.15 | 81.5 → 81.5% | 20.19 → 17.84 |
| Macgregor | −3.98 [−7.34, −1.14] | 10.46 → 7.26 | 81.0 → 92.9% | 57.46 → 45.79 |
| Wellauer | −4.69 [−6.88, −2.52] | 8.40 → 5.58 | 86.7 → 91.7% | 47.25 → 38.07 |

Paired participant bootstrap of mean held-out absolute loss differences, seed 731, 10,000 resamples, percentile endpoints. Keeps each person's horizons together, conditional on fixed out-of-fold predictions. Overlapping training folds, parameter uncertainty, comparisons across many candidates and study selection are not accounted for. Neither confidence in external generalisation nor proof of improvement over the strongest baseline follows from exclusion of zero.

### Additional challenges

- **Future bout.** Before any bout-two post-test, use bout-one change at the corresponding horizon and the other eight people's paired data. Matched conditioning MAE 5.59 vs frozen second-bout 6.94, copying bout one 8.06, correcting with an unshrunk offset 7.95, conditioning on the full first profile 6.51. Matched minus frozen −1.35 [−2.83, −0.12]. Both matched and frozen covered only 80.6% for nominal 90%. Nine independent pairs, one repeat interval, no calibrated protection model.
- **Whole-study transfer.** Fit on one knee study only, condition on the target person's 48 h result, predict 72 h. Macgregor → Wellauer frozen/offset/update MAE 12.70/5.49/5.57. Reverse 17.43/9.17/9.65. Update intervals covered 100% with width 53.92 and 85.7% with width 29.09 respectively. Different tests, interventions and populations. Percentage normalisation makes this a stress test of transfer across protocols, not interchangeability of torque and force. The simple offset wins both directions on MAE.
- **Action transfer.** [challenges.py](phase-05/challenges.py) tests a real same-action negative control. For Macgregor at 48→72 h, other leg alone MAE 19.66 vs own 10.63 and both 10.34. Both minus offset +0.46 [−1.32, 2.25]. Laterality matters. A contralateral test is not another exercise's training history. None of these files identifies transfer from one compound lift to another. The specific prospective test is in the specification.
- **Regression to baseline.** Conditional regression on raw pre and 48 h strength, then normalising the 72 h forecast, gives 9.98 and 7.63 points for Macgregor and Wellauer vs 9.88 and 5.48 for offset. In a synthetic negative control with independent normal SD 5 around [100,70,80], post-test correlation changes from −0.001 to +0.361 after division by the same noisy pre-test. Estimate baseline reliability before interpreting persistence as biology.

## 4. Model family and throughput decisions

| Candidate | When to use | Failure test |
|---|---|---|
| Time bins, offset, matched conditioning | First research benchmarks at observed horizons. Small dense covariance or stored coefficients. | Missing compatible reference, unstable slope, unhelpful interval or extrapolation → abstain. |
| Continuous-time distributed lag / mixed regression | Irregular logged sessions and independently measured probes. Partial pooling by exercise and subject. | Compare shared actions vs exercise-only, global volume, unrelated actions and shuffled mappings. Drop transfers if gains depend on identity leakage. |
| Linear Gaussian filter | Baseline drift plus one pooled transient with known dynamics and repeated independent probes. Exact missing-update semantics. | Weak observability, outlier sensitivity and nonstationary noise. Compare robust residuals, fit without a drift term and simulate parameter recovery. |
| Nonlinear hierarchical Bayesian state space | Enough repeated people × doses × intervals to constrain rates. Fit offline, propagate joint draws. | Prior sensitivity, divergences, low effective sample size, confounded rates. Reduce dimension before considering particle filters. |
| Delayed kernel or two decays | Replicated residual structure on densely sampled days. Delayed term can use the positive difference of slow and fast kernels for t>0. | Near-equal rates and swapped components. Fix ordered grid and compare an equally flexible spline. |
| Fitness–fatigue, adaptation or novelty | Chronic baseline measurements and repeats across weeks with varying gaps. | Fit capacity and transient on different evidence. Avoid default rtSD alpha and repeated-bout multipliers. |
| Trees, neural sequences, Gaussian processes | Stronger data coverage, missingness-aware comparisons and external validation. | Identity memorisation, calibration drift or quadratic/cubic dense GP costs. No present justification for GPU infrastructure. |

Use exact event propagation for separable exponential histories. [Synthetic measurements](phase-05/probes.py) on AMD EPYC 7763 Linux, CPython 3.12.14, single OpenBLAS thread, median of seven batches. Four time constants and 10,000 events took 15.77 ms per replay, 100 two-step branches from a cached state 0.408 ms, a 30-person conditional fit with three observed dimensions 0.195 ms. Host contention and Python allocation matter. Excludes I/O, multi-user contention, renderer and posterior simulation. Direct convolution agreed at relative tolerance 1e−12, suffix correction matched full replay. No real-time service guarantee. Precompute conditional weights if profiles are fixed. Scale history work with active links × kernels, cache prefixes and chunk joint draws. A language port should first pass the numerical fixtures and improve measured end-to-end budgets.

Method references for follow-up include [Kalman 1960](https://doi.org/10.1115/1.3662552) for recursive linear filtering, [Gneiting & Raftery 2007](https://doi.org/10.1198/016214506000001437) for proper scoring, [Roberts et al. 2017](https://doi.org/10.1111/ecog.02881) for structured validation and [Talts et al.](https://arxiv.org/abs/1804.06788) for simulation-based calibration. These methods do not establish physiological parameters. No injury, causal, cross-exercise, population pretraining or individual muscle accuracy claim is warranted.
