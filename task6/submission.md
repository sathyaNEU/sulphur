## Tags

Domain: General Statistics & Data Science (robustness analysis, distribution shift, adaptive sampling, and competing-risks survival).
Analytical objective: Descriptive & Distribution Analysis.
Task type: Multi-stream statistical distribution assessment and 2027 statutory biosecurity reserve allocation under CAA-BIO-2027.

## Final Recommendation

Appropriate USD 15.2 million in 2027 statutory biosecurity reserve funding across Consorcio Acuicola Austral S.A.'s seven Chilean fjord production zones under CAA-BIO-2027, placing CAL-01 and CIS-06 in Standard Tier, ANC-02, QUE-03, and MEL-05 in Enhanced Tier, and CHA-04 and AYS-07 in Intensive Tier, rejecting both the unadjusted standard allocation that mis-tiers four zones and the day-aggregated alternative that mis-tiers three zones. Expected 2027 subclinical qPCR-positive pathogen prevalence is 4.47 per cent on CAL-01, 15.88 per cent on QUE-03, and 36.28 per cent on CHA-04. Expected 2027 visual bio-audit rejection rates under the approved stock-strain mix are 41.20 per 1,000 batches on ANC-02, 30.97 on MEL-05, and 44.58 on AYS-07. Projected 2027 post-closure acute-stress mortality probabilities per alert episode are 39.41 per cent on QUE-03, 26.83 per cent on CAL-01, and 38.48 per cent on MEL-05.

## Supplementary Questions

### caa_2027_reserve_allocation.csv

One summary CSV carrying one row per commercial fjord zone plus the consortium total row with all three component projections, statutory per-cage burdens, tiers, and allocations (CAL-01 USD 62.16 (Standard, USD 0.8M); ANC-02 USD 87.58 (Enhanced, USD 2.0M); QUE-03 USD 90.26 (Enhanced, USD 2.0M); CHA-04 USD 137.23 (Intensive, USD 3.8M); MEL-05 USD 109.33 (Enhanced, USD 2.0M); CIS-06 USD 50.73 (Standard, USD 0.8M); AYS-07 USD 153.22 (Intensive, USD 3.8M); consortium total USD 15.2M).

1. Expected 2027 subclinical qPCR-positive pathogen prevalence (%) under the approved 2027 hydrographic mooring mix by zone:
   a. CAL-01: 4.47% (band 3.73 to 5.20%)
   b. ANC-02: 5.82% (band 5.13 to 6.69%)
   c. QUE-03: 15.88% (band 14.97 to 17.12%)
   d. CHA-04: 36.28% (band 35.19 to 37.38%)
   e. MEL-05: 16.09% (band 15.20 to 16.58%)
   f. CIS-06: 6.98% (band 6.10 to 7.93%)
   g. AYS-07: 35.81% (band 34.73 to 36.89%)

2. Expected 2027 visual bio-audit rejection rate per 1,000 harvest batches under the approved 2027 stock-strain mix by zone:
   a. CAL-01: 21.03 per 1,000 batches (band 19.69 to 21.67)
   b. ANC-02: 41.20 per 1,000 batches (band 39.96 to 44.68)
   c. QUE-03: 11.22 per 1,000 batches (band 10.88 to 13.54)
   d. CHA-04: 23.95 per 1,000 batches (band 22.27 to 24.67)
   e. MEL-05: 30.97 per 1,000 batches (band 29.32 to 33.89)
   f. CIS-06: 16.91 per 1,000 batches (band 15.49 to 17.42)
   g. AYS-07: 44.58 per 1,000 batches (band 43.23 to 48.74)

### caa_2027_biosecurity_reserve_model.xlsx

One formula-driven Excel workbook housing the executive allocation table, all three component build schedules, the post-closure acute-stress mortality schedule below, 2026 verification checks, and the zone tier sensitivity across all 1,728 valid modeling combinations (0 tier flips; worst Cartesian margin USD 7.46 on CAL-01).

3. Projected 2027 post-closure acute-stress mortality probability (%) per alert episode after the 31 December 2026 wellboat diversion expiry by zone:
   a. CAL-01: 26.83% (band 26.02 to 29.97%)
   b. ANC-02: 28.96% (band 27.32 to 30.05%)
   c. QUE-03: 39.41% (band 37.16 to 40.83%)
   d. CHA-04: 33.93% (band 32.90 to 34.95%)
   e. MEL-05: 38.48% (band 36.67 to 39.81%)
   f. CIS-06: 16.55% (band 15.68 to 20.35%)
   g. AYS-07: 30.85% (band 29.92 to 35.72%)

4. Held-out 2026 native-unit verification checks fitted on 2024 to 2025 data and scored strictly on 2026 observable records:
   a. Pathogen prevalence check: leave-one-sentinel-station-out RMSE 2.61% (versus 14.00% for calibrated discriminative scoring) and 2026 commercial unlabeled E[z_1 | zone, regime] cell RMSE 0.0373 (versus 0.1025 discriminative and 0.9331 unconditional label-shift EM).
   b. Visual bio-audit check: 2026 clean-streak propensity and rejection RMSE 0.1441 (versus 0.6772 strain GLM and 0.4263 day-level Binomial HMM), with same-day inspection probability jumping 11.08x from 0.0733 before a day's first rejection to 0.8114 on the next six batches.
   c. Acute-stress mortality check: 2026 duration-quartile conditional mortality RMSE 2.94% (versus 23.69% for complete-case diversion deletion and 9.73% for a two-bin median split), yielding a composite normalized error ratio of 1.00 versus 4.59 for the frontier combined trap and 5.17 for the rigorous standard route.

## Step-by-Step

### Independent step 1: 2027 expected subclinical qPCR-positive pathogen prevalence (%) by zone

1. Read `sentinel_pcr_reference_2024_2026.csv`, `cage_bioscreening_2024_2026.csv`, `zone_code_crosswalk.csv`, and `deployment_plan_2027.xlsx` per CAA-BIO-2027 Section 1.2: loaded 10,800 destructive sentinel qPCR specimens across 3 Valdivia reference stations (SENT-NOR 6.78%, SENT-CEN 19.42%, SENT-SUR 33.89%; pooled sentinel prior 20.03%), dropped 522 exact duplicate commercial screenings, remapped 12,253 Q1 2024 legacy zone codes to retain 147,000 clean commercial screenings, and filtered the 2027 mooring mix to `APPROVED_2027` (excluding 7 `DRAFT_2026` rows).
2. Evaluated a standard calibrated discriminative logistic classifier `P_ref(D | Z, C)` fitted on the sentinel stations (5-fold sentinel CV AUC 0.782, ECE 0.0043). Applying `P_ref(D | Z, C)` directly to commercial zones shrinks every zone toward the pooled sentinel prior (20.03%), inflating CAL-01 to 17.79% and compressing CHA-04 to 22.09% (raw optical thresholding files CAL-01 at 32.52%). Both leave-one-sentinel-station-out validation (RMSE 14.00% versus 2.61%) and held-out 2026 commercial unlabeled `E[z_1 | zone, regime]` verification (RMSE 0.1025 versus 0.0373) refute covariate-shift discriminative transfer and confirm conditional label-shift invariance `P(Z | D, C)`.
3. Within each hydrographic regime (`ESTUARINE_LOW_SAL`, `MIXED_SHELF`, `OCEANIC_HIGH_SAL`), fitted sentinel base posteriors and solved the Saerens-Latinne-Decaestecker prior-shift EM fixed point per `(zone, regime)` cell (avoiding unconditional SLD-EM ignoring hydrography, which conflates salinity shifts with infection and files CAL-01 at 19.81% and CHA-04 at 18.32% with 2026 cell RMSE 0.9331, and avoiding sensitivity-only gross-up, which inflates CAL-01 to 19.42%), then weighted each zone's three regime prevalences by its `APPROVED_2027` hydrographic mooring mix per CAA-BIO-2027 Section 2.1.
4. Result: expected 2027 subclinical qPCR-positive pathogen prevalence, CAL-01 4.47% (band 3.73 to 5.20%); ANC-02 5.82% (band 5.13 to 6.69%); QUE-03 15.88% (band 14.97 to 17.12%); CHA-04 36.28% (band 35.19 to 37.38%); MEL-05 16.09% (band 15.20 to 16.58%); CIS-06 6.98% (band 6.10 to 7.93%); AYS-07 35.81% (band 34.73 to 36.89%).

### Independent step 2: 2027 expected visual bio-audit rejection rate per 1,000 harvest batches by zone

1. Read `harvest_batch_roster_2024_2026.csv`, `visual_bioaudit_log_2024_2026.csv`, `zone_code_crosswalk.csv`, and `deployment_plan_2027.xlsx` per CAA-BIO-2027 Section 1.2: removed 638 duplicate roster rows and remapped 16,562 Q1 2024 legacy zone codes to retain 199,472 sequential batches (1,096 days, 26 batches per day per zone), removed 87 duplicate bio-audit rows to retain 20,523 inspections (joining on `batch_id` to production-date sequence rather than `audit_date`, where 15.98% are logged the following day), and loaded `APPROVED_2027` stock-strain shares.
2. Ordered all batches by `lot_seq` within each zone and reconstructed pre-lot consecutive clean inspections (`streak_clean`, initialized at 6 and capped at 6). Empirical inspection probability jumps from 0.0857 at `streak_clean >= 6` (inspected reject rate 23.59 per 1,000) to 0.8263 immediately after a rejected batch (inspected reject rate 258.06 per 1,000). A strain-stratified GLM on inspected batches ignores adaptive intensification and inflates ANC-02 to 107.10 per 1,000 (raw 118.65) and AYS-07 to 85.78. Conversely, collapsing the sequence to production-day grain in a two-state Binomial HMM or day-weighted ratio conditions on endogenous post-reject inspection counts and attenuates every zone, collapsing ANC-02 to 31.03 (nonparametric 29.00), MEL-05 to 12.06, and AYS-07 to 25.21. Held-out 2026 verification refutes both shortcuts: clean-streak RMSE is 0.1441 versus 0.6772 (strain GLM) and 0.4263 (day-level HMM), and same-day inspection probability on calm-start reject days jumps 11.08x from 0.0733 before the first rejection to 0.8114 across the next six batches.
3. Estimated sequential missing-at-random inspection propensities `pi_hat(zone, streak_clean)` over the full six-clean clearing depth and computed Hajek inverse-probability-weighted rejection rates per `(zone, stock_strain)` stratum (avoiding one-step previous-reject weighting, which leaves ANC-02 at 82.73 and AYS-07 at 68.82, and avoiding forward-gap weighting, which conditions on future outcomes and collapses ANC-02 to 16.90), then weighted `ATLANTIC_STD` and `COHO_HIGH_SENS` rates onto each zone's `APPROVED_2027` strain mix per CAA-BIO-2027 Section 2.2.
4. Result: expected 2027 visual bio-audit rejection rate per 1,000 batches, CAL-01 21.03 (band 19.69 to 21.67); ANC-02 41.20 (band 39.96 to 44.68); QUE-03 11.22 (band 10.88 to 13.54); CHA-04 23.95 (band 22.27 to 24.67); MEL-05 30.97 (band 29.32 to 33.89); CIS-06 16.91 (band 15.49 to 17.42); AYS-07 44.58 (band 43.23 to 48.74).

### Independent step 3: 2027 expected post-closure acute-stress mortality probability (%) per alert episode by zone

1. Read `stress_episode_ledger_2024_2026.csv` and `zone_code_crosswalk.csv` per CAA-BIO-2027 Section 1.2 and Section 2.3: excluded 2,761 interim `MONITORING_HOLD` status updates and remapped 3,786 Q1 2024 legacy zone codes to retain 42,000 unique terminal stress episodes (6,000 per zone) resolving as `RECOVERED`, `MORTALITY_LOSS`, or `EMERGENCY_WELLBOAT_DIVERSION`.
2. Audited baseline balance between wellboat-diverted and non-diverted episodes across biomass, water depth, and resolution year: all 21 zone-level KS and chi-square tests are non-significant (minimum p-value 0.155), confirming conditional independence of diversion from baseline covariates. However, deleting diverted episodes (`MORTALITY_LOSS` divided by `RECOVERED + MORTALITY_LOSS`) assumes proportional hazards across spell duration and severely misstates post-closure mortality in opposite directions across zones: Late-Loss QUE-03 (fitted Weibull shapes k_REC 0.76, k_LOSS 2.85) collapses to 17.67% (raw `LOSS / all` 8.72%), whereas Early-Loss MEL-05 (k_REC 2.66, k_LOSS 0.78) inflates to 59.04%. Held-out 2026 duration-quartile conditional mortality verification refutes deletion at RMSE 23.69% versus 2.94% for non-proportional cause-specific hazards.
3. Treated expired `EMERGENCY_WELLBOAT_DIVERSION` spells as independent right-censoring at observed diversion duration `t_W` and computed exact 0.1-day event-time Aalen-Johansen cause-specific hazards `h_REC(t)` and `h_LOSS(t)` per zone, then integrated post-closure mortality `sum S_noW(t^-) h_LOSS(t)` with `h_W = 0` per CAA-BIO-2027 Section 2.3 (avoiding a coarse two-bin median-duration split, which leaves QUE-03 at 21.92% and MEL-05 at 57.55%, and avoiding the Manski upper bound, which inflates MEL-05 to 81.43%).
4. Result: expected 2027 post-closure acute-stress mortality probability per alert episode, CAL-01 26.83% (band 26.02 to 29.97%); ANC-02 28.96% (band 27.32 to 30.05%); QUE-03 39.41% (band 37.16 to 40.83%); CHA-04 33.93% (band 32.90 to 34.95%); MEL-05 38.48% (band 36.67 to 39.81%); CIS-06 16.55% (band 15.68 to 20.35%); AYS-07 30.85% (band 29.92 to 35.72%).

### Combine

Per CAA-BIO-2027 Section 1.3, each zone's projected 2027 reserve burden per stocked cage sums the three independent components using the statutory indemnity weights (`2.0 * S1_% + 1.0 * S2_/1k + 1.2 * S3_%`) and assigns tiers unrounded against USD 75.00 and USD 125.00: CAL-01 USD 62.16 (Standard, USD 0.8M); ANC-02 USD 87.58 (Enhanced, USD 2.0M); QUE-03 USD 90.26 (Enhanced, USD 2.0M); CHA-04 USD 137.23 (Intensive, USD 3.8M); MEL-05 USD 109.33 (Enhanced, USD 2.0M); CIS-06 USD 50.73 (Standard, USD 0.8M); AYS-07 USD 153.22 (Intensive, USD 3.8M). Summing the seven zone allocations (2 Standard at USD 0.8M, 3 Enhanced at USD 2.0M, 2 Intensive at USD 3.8M) yields total consortium 2027 statutory biosecurity reserve funding of USD 15.2 million.
The three steps rest on disjoint operational archives and are strictly independent. Dropping step 1 onto calibrated `P_ref(D | Z, C)` alone flips CAL-01 up to USD 88.81 (Enhanced) and CHA-04 down to USD 108.84 (Enhanced, total USD 14.6M). Dropping step 2 onto a strain GLM alone flips ANC-02 up to USD 153.48 (Intensive, total USD 17.0M), while aggregating step 2 into a day-level Binomial HMM alone flips CHA-04 down to USD 123.49 (Enhanced, total USD 13.4M). Dropping step 3 onto complete-case diversion deletion alone flips QUE-03 down to USD 64.18 (Standard) and MEL-05 up to USD 134.01 (Intensive, total USD 15.8M). Losing any pair of steps produces a distinct wrong tier allocation (step 1 and step 2 USD 16.4M; step 1 and step 3 USD 17.0M; step 2 and step 3 USD 17.6M).
Why this answer and no other: CAA-BIO-2027 pins the seven-zone commercial scope, the indemnity weights (USD 200, USD 1,000, USD 1,200 times 0.10), the unrounded USD 75.00 and USD 125.00 tier thresholds, the 31 December 2026 expiry of emergency wellboat diversions, and the `APPROVED_2027` schedules. All 48 named variants and all 1,728 Cartesian combinations across the 12 valid estimators per step preserve the exact seven-zone tier vector and USD 15.2M total (0 flips). The thinnest golden margin is MEL-05 at USD 15.67 (3.23x its 48-variant family spread), and the worst Cartesian margin across all 1,728 crosses is USD 7.46 on CAL-01.

## Alternative Answers / Paths

Valid routes:
1. Step 1 conditional label-shift quantification via quadratic or ridge-regularized SLD-EM, recent-window (2025 to 2026) SLD-EM, hard or soft Black-Box Shift Estimation (BBSE), or 4-bin / 8-bin / 12-bin overdetermined GLS BBSE within each hydrographic regime: CAL-01 3.74 to 5.19%, QUE-03 14.97 to 17.11%, CHA-04 35.66 to 37.15%; all inside band and preserving the exact USD 15.2M seven-zone tier allocation.
2. Step 1 generative conditional mixture estimation per `(zone, regime)` using 3D Multivariate-Gaussian Mixture MLE, nonparametric Fisher-score KDE Mixture MLE, or conditional moment-matching: CAL-01 4.67% (MVN) and 3.74% (KDE), QUE-03 15.89% and 14.97%, CHA-04 36.20% and 35.93%; all inside band and preserving the exact call.
3. Step 2 sequential-MAR adjustment via Horvitz-Thompson IPW, globally pooled propensity IPW, extended streak-7 or streak-8 IPW, 2025 to 2026 recent-window IPW, direct sequential post-stratification, strain-cell IPW, year-stratified IPW, logistic propensity-score IPW, or doubly-robust AIPW: ANC-02 41.19 to 44.67, MEL-05 29.32 to 33.88, AYS-07 43.93 to 48.74 per 1,000 batches; all inside band and preserving the exact call.
4. Step 2 batch-sequence ignorable-MAR two-state Hidden Markov Model MLE stepping transition powers across uninspected `lot_seq` gaps: ANC-02 41.63, MEL-05 33.88, AYS-07 44.37 per 1,000 batches; inside every Step 2 band and preserving the exact call.
5. Step 3 non-proportional cause-specific survival estimation via daily product-limit, daily exponential hazard, 3-day / 5-day / 7-day piecewise-constant hazards, 12-bin quantile piecewise-exponential, recent 2025 to 2026 Aalen-Johansen, per-zone parametric Weibull or Log-logistic MLE, covariate-adjusted Weibull AFT MLE, or smooth log-time spline Poisson hazard GLM: QUE-03 37.16 to 40.82%, CAL-01 26.38 to 29.97%, MEL-05 36.67 to 39.80%; all inside band and preserving the exact call.
6. Combining any of the 12 valid estimators per step across all 1,728 Cartesian combinations: 0 tier flips with worst Cartesian margin USD 7.46 on CAL-01.

Tempting wrong approaches:
1. Rigorous standard pipeline without distribution-shift deconvolution (calibrated sentinel discriminative `P_ref(D | Z, C)` on commercial zones, strain-stratified GLM on inspected bio-audits, and complete-case deletion of discontinued wellboat diversions after verifying baseline covariate balance `min p = 0.155`): files CAL-01 at USD 83.69 (Enhanced), ANC-02 at USD 194.16 (Intensive), MEL-05 at USD 148.08 (Intensive), and QUE-03 at USD 71.47 (Standard), mis-tiering four of seven zones at USD 18.8M instead of USD 15.2M. Ruled out by standard practice and all three 2026 data checks: F1 sentinel LOSO RMSE 14.00% versus 2.61%, F2 clean-streak RMSE 0.6772 versus 0.1441, and F3 duration-quartile RMSE 23.69% versus 2.94% (composite error ratio 5.17 versus 1.00).
2. Frontier-solver combined trap (`P_ref(D | Z, C)` on commercial zones, production-day exchangeable two-state Binomial HMM corroborated by day-weighted `E[R_d / N_insp,d]` on visual bio-audits, and complete-case wellboat deletion): collapses every Step 2 graded zone (ANC-02 31.03, MEL-05 12.06, AYS-07 25.21 per 1,000; day-level HMM alone flips CHA-04 down to USD 123.49 Enhanced) and mis-tiers three zones together (QUE-03 USD 63.38 Standard, CHA-04 USD 111.30 Enhanced, AYS-07 USD 91.17 Enhanced; total USD 10.4M instead of USD 15.2M). Ruled out by the within-day causal data check showing a 11.08x post-reject inspection jump (0.0733 to 0.8114) contradicting day-level exchangeability (1.00x), plus F1/F2/F3 composite error ratio 4.59 versus 1.00.
