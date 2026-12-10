## Tags

Domain: General Statistics & Data Science (descriptive statistics, measurement error, and adaptive sampling).
Analytical objective: Descriptive & Distribution Analysis.
Task type: Multi-stream statistical distribution assessment and line qualification under SPP-QA-2027.

## Final Recommendation

Require Mandatory Line Remediation in 2027 for AMA-06, HIM-04, and SAK-05 and grant Full Grade-1 Renewal to KOB-03, KYO-02, NAR-07, and OSA-01 under SPP-QA-2027, rejecting the unadjusted reading that places all seven Kansai wafer fabrication lines on remediation. Expected 2027 assay out-of-specification rates are 15.11 per 1,000 lots on OSA-01, 31.53 on HIM-04, and 14.55 on SAK-05. Expected 2027 visual-inspection rejection rates under the approved product-grade mix are 19.86 per 1,000 lots on KYO-02, 42.11 on SAK-05, and 15.44 on OSA-01. Expected 2027 burn-in stress fault rates under the approved shift schedules and reference ambient profile are 21.06 per 1,000 lots on KOB-03, 14.51 on OSA-01, and 41.37 on AMA-06.

## Supplementary Questions

### spp_2027_line_qualification.xlsx

One Excel workbook presenting the 2027 qualification call and combined total exception rates across all seven Kansai lines, the three independent component schedules below, 2026 verification checks, and alternative-route comparisons.

1. Expected 2027 assay out-of-specification lots per 1,000 lots against the 20.0 ppm Automotive Grade-1 impurity limit by line:
   a. AMA-06: 15.34 per 1,000 lots (band 14.75 to 18.61)
   b. HIM-04: 31.53 per 1,000 lots (band 28.25 to 33.15)
   c. KOB-03: 9.72 per 1,000 lots (band 9.19 to 11.20)
   d. KYO-02: 11.76 per 1,000 lots (band 10.75 to 13.45)
   e. NAR-07: 7.84 per 1,000 lots (band 5.90 to 8.65)
   f. OSA-01: 15.11 per 1,000 lots (band 10.50 to 18.57)
   g. SAK-05: 14.55 per 1,000 lots (band 12.40 to 15.15)

2. Expected 2027 visual-inspection rejected lots per 1,000 lots under the approved 2027 grade mix by line:
   a. AMA-06: 18.74 per 1,000 lots (band 13.81 to 19.95)
   b. HIM-04: 16.57 per 1,000 lots (band 16.07 to 17.07)
   c. KOB-03: 14.80 per 1,000 lots (band 14.35 to 15.64)
   d. KYO-02: 19.86 per 1,000 lots (band 16.89 to 23.01)
   e. NAR-07: 16.56 per 1,000 lots (band 15.91 to 18.05)
   f. OSA-01: 15.44 per 1,000 lots (band 14.97 to 17.37)
   g. SAK-05: 42.11 per 1,000 lots (band 38.95 to 45.55)

3. Expected 2027 burn-in stress fault lots per 1,000 lots under the approved 2027 shift schedules and Kansai reference ambient conditions by line:
   a. AMA-06: 41.37 per 1,000 lots (band 37.29 to 44.60)
   b. HIM-04: 20.47 per 1,000 lots (band 18.92 to 21.40)
   c. KOB-03: 21.06 per 1,000 lots (band 19.10 to 22.70)
   d. KYO-02: 17.15 per 1,000 lots (band 16.44 to 17.86)
   e. NAR-07: 18.90 per 1,000 lots (band 16.80 to 23.64)
   f. OSA-01: 14.51 per 1,000 lots (band 13.84 to 14.95)
   g. SAK-05: 20.33 per 1,000 lots (band 19.28 to 22.44)

## Step-by-Step

### Independent step 1: 2027 expected assay out-of-specification lots per 1,000 lots by line

1. Read `lot_assay_readings_2024_2026.csv`, `analyzer_calibration_log_2024_2026.csv`, and `line_code_crosswalk.csv` per SPP-QA-2027 Section 3.1: dropped 1,322 exact duplicate readings and remapped 7,293 legacy Q1 2024 line codes to retain 88,106 replicate readings across 29,400 lots, and filtered the service log to 723 `CALIBRATION_RESET` epoch boundaries across 14 analyzers (excluding 2,506 non-calibration maintenance rows).
2. Assigned each reading to its active calibration epoch using `service_timestamp <= assay_timestamp`. Because 86.6 per cent (25,472 of 29,400) of lots have all replicates measured inside a single calibration epoch, a standard one-way Empirical Bayes variance model removes only within-lot repeatability and leaves shared calibration-epoch gain error inside apparent lot dispersion, filing OSA-01 at 100.45 per 1,000 lots (raw replicate exceedance 138.75). Held-out 2026 verification refutes the one-way model: observed 2026 lot-mean same-epoch cross-lot residual ICC is 0.3248, whereas the one-way model predicts 0.0000 (10.72x larger error than the crossed fit at 0.2946).
3. Fitted a cross-classified random-effects model on `log(impurity_ppm)` via alternating empirical-REML variance-component updates separating line means, shared calibration-epoch gain dispersion (sigma_cal 0.2168), within-lot repeatability (sigma_eps 0.1512), and per-line true lot dispersion sigma_X (exact marginal heteroskedastic REML agrees closely inside every band), then integrated the deconvolved tail probability `P(X > 20.0 ppm)` per SPP-QA-2027 Section 2.1 (avoiding plug-in crossed-REML BLUP point-estimate counts, which omit posterior variance and under-count HIM-04 at 26.67, OSA-01 at 5.24, and SAK-05 at 9.29 per 1,000 lots).
4. Result: expected 2027 assay out-of-specification lots per 1,000 lots, AMA-06 15.34 (band 14.75 to 18.61); HIM-04 31.53 (band 28.25 to 33.15); KOB-03 9.72 (band 9.19 to 11.20); KYO-02 11.76 (band 10.75 to 13.45); NAR-07 7.84 (band 5.90 to 8.65); OSA-01 15.11 (band 10.50 to 18.57); SAK-05 14.55 (band 12.40 to 15.15).

### Independent step 2: 2027 expected visual-inspection rejected lots per 1,000 lots by line

1. Read `production_batch_roster_2024_2026.csv`, `visual_qc_inspections_2024_2026.csv`, `production_plan_2027.xlsx`, and `line_code_crosswalk.csv` per SPP-QA-2027 Section 3.1: remapped 17,409 legacy Q1 2024 roster codes across 210,000 sequential lots, removed 217 exact duplicate inspections to retain 21,740 unique inspections, and filtered the 2027 grade mix to `APPROVED_2027` (excluding 7 `DRAFT_2026` rows).
2. Joined inspections onto the complete sequential production roster ordered by `lot_seq` within each line and tracked pre-lot consecutive clean inspections (`streak_clean` initialized at 6 at `lot_seq = 1` and capped at 6). Empirical inspection probability surges from 0.0886 at `streak_clean >= 6` (inspected reject rate 15.30 per 1,000) to 0.8342 immediately after a rejected lot (inspected reject rate 372.25 per 1,000). A grade-stratified logistic GLM ignoring adaptive surveillance projects KYO-02 at 114.21 per 1,000 lots (raw inspected 115.09) and SAK-05 at 120.54; held-out 2026 clean-streak `(pi_s, 2*r_s)` verification refutes the flat grade GLM at RMSE 0.5343 versus 0.0335 for sequential IPW (15.96x worse).
3. Estimated sequential missing-at-random inspection propensities `pi_hat(line, streak_clean)` and computed Hajek inverse-probability-weighted rejection rates within each `(line, product_grade)` stratum (cell-level `pi_hat(line, grade, streak_clean)` agrees closely across all seven lines), then weighted `STANDARD` and `HIGH_DENSITY` rates by each line's `APPROVED_2027` grade mix per SPP-QA-2027 Section 2.2 (avoiding one-step previous-reject weighting, which leaves KYO-02 at 63.11, and forward-gap weighting, which conditions on future inspection outcomes and under-counts SAK-05 at 18.93).
4. Result: expected 2027 visual-inspection rejected lots per 1,000 lots, AMA-06 18.74 (band 13.81 to 19.95); HIM-04 16.57 (band 16.07 to 17.07); KOB-03 14.80 (band 14.35 to 15.64); KYO-02 19.86 (band 16.89 to 23.01); NAR-07 16.56 (band 15.91 to 18.05); OSA-01 15.44 (band 14.97 to 17.37); SAK-05 42.11 (band 38.95 to 45.55).

### Independent step 3: 2027 expected burn-in stress fault lots per 1,000 lots by line

1. Read `daily_burnin_faults_2024_2026.csv`, `hourly_line_load_2024_2026.csv`, `hourly_ambient_temp_2024_2026.csv`, `operating_schedules_2027.xlsx`, `reference_ambient_2027.csv`, and `line_code_crosswalk.csv`: dropped 921 duplicate hourly load ticks to align 184,128 historical load and ambient hours across 7,672 line-days (1,096 days per line), and filtered 2027 schedules to `APPROVED_2027` (8,760 hourly cells per line, excluding 1,176 `DRAFT_2026` hourly rows).
2. Fitted a profiled daily-sum hourly Poisson maximum-likelihood model whose hourly fault intensity is proportional to `rho0 + exp(alpha*(T - 18) + gamma*(L - 0.55))` (fitted alpha 0.1626, gamma 3.6903, mechanical baseline floor rho0 0.5625). A daily summary Poisson GLM on `mean_T`, `max_T`, `mean_L`, `max_L`, and `mean_T * mean_L` is blind to intra-day diurnal phase covariance `Cov_h(T_h, L_h)` because daytime and overnight shifts share identical daily marginals, filing KOB-03 at 48.80 per 1,000 lots (trailing 2026 55.67) and AMA-06 at 19.15. Held-out 2026 diurnal-phase quartile verification refutes the daily GLM: observed Q1 to Q4 rates rise from 14.58 to 44.70 per 1,000 lots, matched by the hourly fit at RMSE 1.52 versus 3.59 for the daily GLM (2.37x worse).
3. Integrated the fitted hourly hazard across all 8,760 hours of each line's `APPROVED_2027` shift schedule and Kansai reference ambient profile per SPP-QA-2027 Section 2.3. Retaining the non-thermal baseline floor rho0 is confirmed over the zero-floor hourly Poisson MLE (alpha 0.1355, gamma 3.2736, giving AMA-06 37.59 and NAR-07 17.01) by a likelihood-ratio statistic of 69.93 on 1 df and lower 2026 held-out Poisson deviance (2,121.6 versus 2,144.7), and beats a daily GLM augmented with `Cov_h(T_h, L_h)` (AMA-06 37.31, KOB-03 22.69) by 67.7 AIC points (12,887.2 versus 12,954.9) and lower 2026 held-out Poisson deviance (2,121.6 versus 2,144.1).
4. Result: expected 2027 burn-in stress fault lots per 1,000 lots, AMA-06 41.37 (band 37.29 to 44.60); HIM-04 20.47 (band 18.92 to 21.40); KOB-03 21.06 (band 19.10 to 22.70); KYO-02 17.15 (band 16.44 to 17.86); NAR-07 18.90 (band 16.80 to 23.64); OSA-01 14.51 (band 13.84 to 14.95); SAK-05 20.33 (band 19.28 to 22.44).

### Combine

Per SPP-QA-2027 Section 1.3, each line's projected 2027 total quality-exception rate is the additive sum of the three independent streams evaluated unrounded against the 60.0 per 1,000 lots ceiling: AMA-06 75.45 (REMEDIATE); HIM-04 68.57 (REMEDIATE); KOB-03 45.58 (RENEW); KYO-02 48.77 (RENEW); NAR-07 43.30 (RENEW); OSA-01 45.06 (RENEW); SAK-05 76.99 (REMEDIATE). The seven-line sum is 403.72 per 1,000 lots, compared with 872.86 under the rigorous standard route (2.16x over-count) and 997.68 under the direct unadjusted route (2.47x over-count).
The three steps draw on disjoint operational records and are strictly independent. Leaving step 1 on one-way Empirical Bayes alone flips OSA-01 (130.41) and NAR-07 (74.85) to Mandatory Remediation (five lines remediated); leaving step 2 on a flat grade GLM alone flips KYO-02 (143.12) and NAR-07 (67.26) to Mandatory Remediation (five lines remediated); leaving step 3 on a daily summary GLM alone flips KOB-03 up to 73.32 and AMA-06 down to 53.23 (three wrong lines remediated). Losing any pair of steps flips either all seven lines (step 1 and step 2, or step 1 and step 3) or five lines (step 2 and step 3) onto remediation.
Why this answer and no other: SPP-QA-2027 pins the additive total definition, the 60.0 remediation ceiling, the 20.0 ppm 2027 assay threshold, the `APPROVED_2027` grade mix and hourly shift schedules, and the Kansai reference ambient file. Held-out 2026 native-unit verification favors the golden deconvolution across all three streams (composite normalized error ratio 1.00 versus 9.68 for rigorous standard, 9.91 for direct, and 9.36 for one-fact shortcuts). All 36 named variants and all 729 Cartesian cross-combinations agree on the exact same three-line remediation set (0 flips). The thinnest golden margin to the 60.0 ceiling is HIM-04 at 8.57 per 1,000 lots (2.97x its 36-variant named-family half-spread, with worst Cartesian margin 3.79 across the 729 core variants and 3.24 on the sum of widened component band lows).

## Alternative Answers / Paths

Valid routes:
1. Step 1 assay deconvolution via exact heteroskedastic crossed REML, BLUP posterior probability integration, Henderson pair-covariance Method of Moments, two-way OLS fixed effects with hat-matrix degrees-of-freedom debiasing, cross-epoch same-lot retest variance, per-analyzer calibration variance, 2025 to 2026 recent window, single-epoch lots only, or nonparametric rescaled deconvolution: OSA-01 10.51 to 18.56, HIM-04 28.67 to 32.57, SAK-05 12.55 to 15.15 per 1,000 lots; all inside band and preserving the exact same three-line remediation call.
2. Step 2 visual surveillance adjustment via Horvitz-Thompson IPW, cell-level `(line, grade, streak)` IPW, globally pooled propensity IPW, extended streak-8 IPW, 2025 to 2026 recent-window IPW, direct sequential post-stratification, logistic propensity-score IPW, or doubly-robust Augmented IPW (AIPW): KYO-02 16.90 to 23.00, SAK-05 41.93 to 45.54, OSA-01 15.38 to 17.37 per 1,000 lots; all inside band and preserving the exact same call.
3. Step 2 ignorable-MAR two-state Hidden Markov Model MLE stepping `P_std^d0 P_hd^d1` across uninspected gaps (shared-transition or grade-crossing): core parameterization gives KYO-02 16.90, SAK-05 43.60, OSA-01 15.85 per 1,000 lots, and unrestricted multi-start MLE converges inside the same Step 2 bands; preserving the exact same call.
4. Step 3 burn-in hourly joint MLE using an interacted temperature-load term, reciprocal-Kelvin Arrhenius form, quadratic load/temperature terms, Arrhenius-Peck power-law load form, smooth softplus hinge, or daily Poisson GLM augmented with `Cov_h(T_h, L_h)` (AMA-06 37.31, KOB-03 22.69): KOB-03 19.20 to 22.69, OSA-01 13.91 to 14.56, AMA-06 37.31 to 44.59 per 1,000 lots; all inside band and preserving the exact same call.
5. Step 3 nonparametric 60-cell (tail-resolved or equal-width 10x6) two-dimensional binned hourly hazard MLE, 2025 to 2026 recent-window hourly MLE, or independently fitted per-line hourly MLE: KOB-03 21.29 (nonparametric) and 20.96 (per-line), AMA-06 39.27 and 38.82; all inside band and preserving the exact same call.
6. Jointly restricting all three streams to the recent 2025 to 2026 window or combining any of the nine valid estimators per stream across all 729 Cartesian combinations: zero call flips (minimum Remediation total stays above 60.0 with worst core Cartesian margin 3.79 on HIM-04).

Tempting wrong approaches:
1. Standard rigorous pipeline without cross-record deconvolution (one-way Empirical Bayes on assay lots without calibration-epoch offsets, grade-stratified visual inspection logistic GLM, and daily summary Poisson GLM on `mean_T`, `max_T`, `mean_L`, `max_L`, `mean_T * mean_L`): files OSA-01 at 144.32, KYO-02 at 163.76, KOB-03 at 90.42, and NAR-07 at 87.66 per 1,000 lots, falsely placing all seven lines on Mandatory Remediation (total sum 872.86 versus golden 403.72). Ruled out by the three held-out 2026 native-unit data checks: lot-mean same-epoch cross-lot assay ICC is 0.3248 against the one-way prediction of 0.0000, clean-streak visual RMSE is 0.5343 versus 0.0335, and diurnal-phase quartile burn-in RMSE is 3.59 versus 1.52 (composite error ratio 9.68 versus 1.00).
2. Over-correction route (counting plug-in crossed-REML BLUP lot point estimates on assay readings, weighting visual rejections by forward inter-inspection gaps, and fitting a zero-floor hourly Poisson MLE on burn-in faults): files AMA-06 at 55.36, HIM-04 at 50.36, and SAK-05 at 48.77 per 1,000 lots, falsely renewing all seven lines (zero remediated instead of three). Ruled out by standard practice and the data checks: plug-in BLUP point estimates omit posterior variance and compress upper-tail probabilities (HIM-04 drops to 26.67), forward gaps condition on future inspection outcomes and violate sequential MAR (SAK-05 drops to 18.93), and forcing zero mechanical baseline is rejected by the likelihood-ratio test (69.93 on 1 df) and worse 2026 held-out Poisson deviance (2,144.7 versus 2,121.6).
