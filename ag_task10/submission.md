## Tags

**Domain:** Actuarial Science & Insurance, reinsurance capital.
**Analytical objective:** Opportunity Sizing / Decision Analysis.

## Final Recommendation

Switch LYON-CHIM, MARS-PORT, TOUL-AERO, and NANT-NAVA to the proposed 2027 reinsurance program, and retain the existing treaty for LILL-TEXT, STRAS-MACH, and GREN-ELEC. Relying on trailing recoveries, linear sum-insured scaling, standalone-branch captive calculations, or voluntary pilot averages misclassifies five of seven branches and leaves profitable industrial corridors under-protected while overpaying for dispersed or already-compliant books.

## Supplementary Questions

### mair_reinsurance_renewal_2027.csv and mair_reinsurance_renewal_2027.xlsx

Placement execution CSV register and linked seven-sheet board renewal workbook (`Executive_Summary`, `Branch_Renewal_2027`, `S1_Corridor_XoL`, `S2_Group_Captive`, `S3_IoT_Endorsement`, `Falsification_2024_2026`, `Sensitivity_Variants`) ordered descending by projected 2027 net program surplus with live Excel formulas linking each underwriting branch's catastrophe occurrence XoL recovery, inuring group captive credit, mandatory IoT endorsement savings, gross benefit, binding firm cost, net surplus, and renewal call; combined net surplus and decision margins appear in Combine below, while the three numbered asks below report each independent step's figures separately.

1. Expected 2027 catastrophe occurrence XoL recovery (EUR M) by underwriting branch:
   a. LYON-CHIM (Lyon Chemical & Refining Corridor): 9.95 EUR M (band 9.65 to 11.15 EUR M).
   b. MARS-PORT (Marseille-Fos Petrochemical & Port): 8.29 EUR M (band 7.80 to 9.35 EUR M).
   c. TOUL-AERO (Toulouse Aerospace & Propulsion): 0.61 EUR M (band 0.53 to 0.71 EUR M).
   d. NANT-NAVA (Nantes-Saint-Nazaire Naval & Marine): 0.42 EUR M (band 0.37 to 0.49 EUR M).
   e. LILL-TEXT (Lille Nord Industrial & Logistics): 0.09 EUR M (band 0.03 to 0.24 EUR M).
   f. STRAS-MACH (Strasbourg Rhine Heavy Machinery): 0.55 EUR M (band 0.49 to 0.64 EUR M).
   g. GREN-ELEC (Grenoble Microelectronics & Precision): 0.60 EUR M (band 0.54 to 0.71 EUR M).

2. Expected 2027 inuring group captive credit (EUR M) by underwriting branch:
   a. LYON-CHIM (Lyon Chemical & Refining Corridor): 4.13 EUR M (band 3.67 to 4.77 EUR M).
   b. MARS-PORT (Marseille-Fos Petrochemical & Port): 4.06 EUR M (band 3.60 to 4.70 EUR M).
   c. TOUL-AERO (Toulouse Aerospace & Propulsion): 3.47 EUR M (band 3.08 to 4.00 EUR M).
   d. NANT-NAVA (Nantes-Saint-Nazaire Naval & Marine): 4.28 EUR M (band 3.86 to 5.23 EUR M).
   e. LILL-TEXT (Lille Nord Industrial & Logistics): 3.40 EUR M (band 3.01 to 3.92 EUR M).
   f. STRAS-MACH (Strasbourg Rhine Heavy Machinery): 1.34 EUR M (band 1.18 to 1.50 EUR M).
   g. GREN-ELEC (Grenoble Microelectronics & Precision): 3.28 EUR M (band 2.91 to 3.76 EUR M).

3. Expected 2027 mandatory IoT endorsement savings (EUR M) by underwriting branch:
   a. LYON-CHIM (Lyon Chemical & Refining Corridor): 1.63 EUR M (band 1.37 to 1.87 EUR M).
   b. MARS-PORT (Marseille-Fos Petrochemical & Port): 1.21 EUR M (band 1.01 to 1.44 EUR M).
   c. TOUL-AERO (Toulouse Aerospace & Propulsion): 7.26 EUR M (band 6.13 to 7.58 EUR M).
   d. NANT-NAVA (Nantes-Saint-Nazaire Naval & Marine): 1.54 EUR M (band 1.29 to 1.72 EUR M).
   e. LILL-TEXT (Lille Nord Industrial & Logistics): 1.83 EUR M (band 1.54 to 1.92 EUR M).
   f. STRAS-MACH (Strasbourg Rhine Heavy Machinery): 1.44 EUR M (band 1.21 to 1.52 EUR M).
   g. GREN-ELEC (Grenoble Microelectronics & Precision): 2.06 EUR M (band 1.74 to 2.29 EUR M).

## Step-by-Step

### Independent step 1: Expected 2027 catastrophe occurrence XoL recovery

1. Conformed `site_property_claims_2019_2026.csv` after removing 68 exact duplicate replay rows on `claim_id` (5,025 clean settled claims across 76 historical industrial corridor clusters, out of 89 total clusters across 2019-2027 in `insured_site_schedule_2019_2027.csv`) and mapping Q1-2024 legacy branch codes (`MR-B1` through `MR-B7`) via `branch_code_crosswalk.csv`, then linked each claim by `(policy_year, site_id)` to `insured_site_schedule_2019_2027.csv` (226 active insured sites in 2027) and `xol_treaty_terms_2027.csv` (layer EUR 3.50M excess of EUR 1.20M per 72-hour industrial-corridor occurrence, unlimited free reinstatements, per `MAIR_Reinsurance_Capital_Standard_2027.pdf` Section 1.2(a)).
2. Grouped raw timestamped site claims chronologically within each `(policy_year, branch_code, zone_cluster_id)` using greedy 72-hour occurrence windows from the first claim in each occurrence (2,659 total windows, 1,111 multi-site corridor occurrences; inter-event spacing of at least 14 days for corridor catastrophe perils, minimum 14.54 days, ensures 48-hour, 72-hour, 96-hour, and single-linkage windows agree within 0.12 EUR M), rejecting trailing 2024-2026 branch 72-hour recoveries (`LYON-CHIM` 0.04, `MARS-PORT` 0.02, `LILL-TEXT` 4.82 EUR M) and linear TIV scaling of 2019-2026 branch 72-hour rates (`LYON-CHIM` 0.18, `MARS-PORT` 0.08, `LILL-TEXT` 8.49 EUR M) because 2027 schedules concentrate Lyon and Marseille sites into dense industrial parks (`max N = 17` and `16`) while dispersing Lille parks (`max N = 16` down to `2`) at flat total branch site counts.
3. Estimated the per-site corridor event hit probability `p_hit = 0.6375` (63.75%, 0.0025-step MLE grid; continuous MLE `0.6386`, `lambda = 3.4238`) by zero-and-one-truncated Binomial MLE on multi-site occurrences in clusters with at least 4 active sites, calibrated the pooled corridor arrival rate `lambda = 3.4283` events per cluster-year adjusted by `1 - (1 - p)^N - N * p * (1 - p)^(N - 1)` across clusters with `N >= 3`, and fitted site severity-to-TIV Lognormal parameters (`log-mean = -1.9351`, `log-sd = 0.5908`, empirical mean `0.1714`), validated out-of-time on 2024-2026 held-out cluster density regimes (dispersed `N <= 2`, mid `N = 3-6`, dense `N >= 13`; stochastic simulation seed `6198`, `12,000` draws; MAE 0.113 EUR M/cluster-yr vs 0.377 linear TIV, 0.331 linear site-count, and 0.569 trailing).
4. Evaluated expected 2027 per-occurrence XoL recovery `lambda * E[min(max(sum_i (B_i * R_i * TIV_i) - 1.20, 0), 3.50)]` for every active 2027 corridor cluster via stochastic simulation (`numpy.random.default_rng(3124)`, `25,000` draws per cluster; nonparametric empirical site-claim bootstrap, Gamma simulation, closed-form analytic Gamma/Lognormal moment-matched stop-loss formulas, and catastrophe-peril filtered direct MLE all agree inside every band).
5. Result: Expected 2027 catastrophe occurrence XoL recovery is `LYON-CHIM` 9.95 EUR M (band 9.65 to 11.15), `MARS-PORT` 8.29 (7.80 to 9.35), `TOUL-AERO` 0.61 (0.53 to 0.71), `GREN-ELEC` 0.60 (0.54 to 0.71), `STRAS-MACH` 0.55 (0.49 to 0.64), `NANT-NAVA` 0.42 (0.37 to 0.49), and `LILL-TEXT` 0.09 (0.03 to 0.24) EUR M.

### Independent step 2: Expected 2027 inuring group captive credit

1. Deduplicated `subsidiary_working_losses_2019_2026.csv` (195 exact duplicate replay rows removed on `working_claim_id`, leaving 63,409 clean `WORKING_GL` claims capped at 250 kEUR per claim) and mapped Q1-2024 legacy branch codes via `branch_code_crosswalk.csv`, then aggregated claims to annual `(policy_year, subsidiary_id)` working-layer totals and joined `corporate_group_hierarchy_2019_2027.csv` (168 subsidiaries across 34 parent holding groups) and `group_captive_terms_2026.csv`, reconciling 100% to `captive_settlement_ledger_2019_2026.csv`.
2. Computed the pooled working-layer loss rate `0.03035` EUR M per EUR M revenue exposure (`3.035%`) and decomposed empirical parent-group annual log-loss-ratio variance across 224 historical group-years (`total group log-sd = 0.5378`, empirical sample `CV = 0.6127`, mean within-group exposure HHI `0.2204`, idiosyncratic within-group subsidiary log-sd `0.2260` computed as `sd(log(sub_lr) - log(grp_lr), ddof=1)` across historical subsidiary-years), recovering common parent-group annual volatility `sig_common = 0.5272` and effective group volatility `sqrt(sig_common^2 + HHI_g * sig_s^2)`.
3. Validated stochastic parent-group stop-loss pricing out-of-time on 2024-2026 held-out parent-group captive recoveries (trained strictly on 2019-2023 and evaluated across exposure strata below and at/above 380 EUR M including the 2024 corporate consolidations; MAE 0.213 EUR M/group-yr vs 0.756 own-branch standalone, 0.798 deterministic parent-group mean, and 0.933 recent cutoff), rejecting own-branch standalone valuation (`NANT-NAVA` 0.69, `STRAS-MACH` 0.19 EUR M), deterministic parent-group mean plug-ins (`0.00` EUR M across every branch because every holding group's stop-loss attaches above expected annual loss), and pre-divestiture trailing credits (`STRAS-MACH` 1.52 EUR M).
4. Evaluated each holding group's closed-form Lognormal aggregate stop-loss expectation `E[min(max(Y_g - D_g, 0), L_g)]` under effective 2027 post-M&A corporate ownership (`effective_year = 2027`, capturing Nantes marine acquisitions into `GRP-01` through `GRP-04` and Strasbourg divestitures into `GRP-19` through `GRP-24`) and allocated each group's expected captive recovery pro-rata to its member branches by expected 2027 working-loss share `E[Y_{b,g}] / E[Y_g]` per `MAIR_Reinsurance_Capital_Standard_2027.pdf` Section 1.2(b) (rescaled and unrescaled group-year loss-ratio bootstraps, closed-form Gamma stop-loss including empirical-CV Method-of-Moments, exact subsidiary-level pro-rata stochastic simulation at seed `4124`, Buhlmann credibility branch rates with `k = 60`, and Empirical Bayes group volatility with prior `16` years all agree inside every band).
5. Result: Expected 2027 inuring group captive credit is `NANT-NAVA` 4.28 EUR M (band 3.86 to 5.23), `LYON-CHIM` 4.13 (3.67 to 4.77), `MARS-PORT` 4.06 (3.60 to 4.70), `TOUL-AERO` 3.47 (3.08 to 4.00), `LILL-TEXT` 3.40 (3.01 to 3.92), `GREN-ELEC` 3.28 (2.91 to 3.76), and `STRAS-MACH` 1.34 (1.18 to 1.50) EUR M.

### Independent step 3: Expected 2027 mandatory IoT endorsement savings

1. Deduplicated `machinery_breakdown_pilot_2021_2026.csv` (165 exact duplicate replay rows removed on `pilot_record_id`, leaving 34,560 clean plant-quarter records across 1,440 plants) and mapped Q1-2024 legacy branch codes via `branch_code_crosswalk.csv`, then joined `machinery_plant_register_2026.csv`, `pilot_subsidy_waves_2021_2026.csv`, and `branch_endorsement_rollout_2027.xlsx`.
2. Verified strong positive risk selection in voluntary adoption on 2021-2024 waves: as-treated TIV-weighted OLS with branch, machinery-class, year, and plant-age controls yields only 0.00413 EUR M per EUR M TIV (0.41 EUR M per 100 EUR M TIV), whereas randomized subsidy voucher assignment (`subsidy_voucher_offered`) lifts installation by `+29.26` percentage points (`F = 553.2`) and reduces ceded loss rate by 0.00858 EUR M per EUR M TIV (unscaled Intent-to-Treat 0.86 EUR M per 100 EUR M TIV).
3. Estimated the causal Local Average Treatment Effect via TIV-weighted 2SLS (`ceded_mb_loss / machinery_tiv` on `sensor_installed`, instrumented by `subsidy_voucher_offered`, controlling for branch, machinery-class, and year fixed effects on 2021-2024 waves), recovering `0.02906` EUR M ceded loss savings per EUR M machinery TIV (`2.91` EUR M per 100 EUR M TIV), validated out-of-time on the 2025 high-compliance prerequisite district trial (`d_hi = 91.41%` vs `d_lo = 25.82%`, compliance lift `+65.58` pp, realized reduction `1.68` EUR M per 100 EUR M TIV; error `0.227` vs `1.418` as-treated OLS, `0.820` unscaled ITT, `0.749` pooled 32% jump, and `0.978` full-coverage double-counting).
4. Measured each branch's actual 2026 TIV-weighted IoT compliance `P_2026` from 2026 baseline records (`TOUL-AERO` 19.37% jumping +74.63 pp to 94.00% on 335.00 EUR M TIV; `GREN-ELEC` already at 71.83% adding only +22.17 pp on 319.99 EUR M TIV) and computed `LATE_rate * machinery_tiv_2027 * (P_2027 - P_2026)` per `MAIR_Reinsurance_Capital_Standard_2027.pdf` Section 1.2(c) (within-plant DiD-IV / TWFE-IV, Plant+Year TWFE, proportional log-loss-rate 2SLS, unweighted 2SLS with plant-count `P_2026`, and 2025 district-trial 2SLS all agree inside every band), rejecting as-treated OLS (`TOUL-AERO` 1.03), unscaled ITT (`TOUL-AERO` 2.15), pooled incremental jump (`+44.64` pp), and full-coverage double-counting (`GREN-ELEC` 8.74 EUR M).
5. Result: Expected 2027 mandatory IoT endorsement savings are `TOUL-AERO` 7.26 EUR M (band 6.13 to 7.58), `GREN-ELEC` 2.06 (1.74 to 2.29), `LILL-TEXT` 1.83 (1.54 to 1.92), `LYON-CHIM` 1.63 (1.37 to 1.87), `NANT-NAVA` 1.54 (1.29 to 1.72), `STRAS-MACH` 1.44 (1.21 to 1.52), and `MARS-PORT` 1.21 (1.01 to 1.44) EUR M.

### Combine

1. Filtered `reinsurance_program_quotes_2027.xlsx` to `quote_status = FIRM_2027` (3 superseded `INDICATIVE_2026` indications dropped; total binding program cost 56.70 EUR M across 7 branches) and evaluated `Net_Program_Surplus_2027 = S1 + S2 + S3 - Firm_Net_Program_Cost_2027` against the inclusive 0.00 EUR M Switch threshold per `MAIR_Reinsurance_Capital_Standard_2027.pdf` Sections 1.1 and 2.1: Switch to Proposed Program (4 branches, combined surplus +14.00 EUR M) for `LYON-CHIM` (+5.91 EUR M, gross 15.71 vs firm cost 9.80), `MARS-PORT` (+4.31, 13.56 vs 9.25), `TOUL-AERO` (+2.19, 11.34 vs 9.15), and `NANT-NAVA` (+1.58, 6.23 vs 4.65); Retain Existing Treaty (3 branches, combined surplus -9.25 EUR M) for `LILL-TEXT` (-1.82, 5.33 vs 7.15), `STRAS-MACH` (-3.62, 3.33 vs 6.95), and `GREN-ELEC` (-3.81, 5.94 vs 9.75 EUR M).
2. Independence check across the step lattice: omitting Step 1 alone flips `LYON-CHIM` to -3.86 (Retain), `MARS-PORT` to -3.91 (Retain), and `LILL-TEXT` to +6.58 (Switch); omitting Step 2 alone flips `NANT-NAVA` to -2.00 (Retain); omitting Step 3 alone flips `TOUL-AERO` to -2.93 (Retain); omitting all three misclassifies five of seven branches.
3. Stability check: all 2,535 Cartesian cross-specification combinations across the 42 blind variants and all 6 component perturbations (+/-5%) produce 0 renewal call flips; the thinnest boundary clearance is `NANT-NAVA` at 1.58 EUR M above 0.00 EUR M.
4. No competing estimate survives `MAIR_Reinsurance_Capital_Standard_2027.pdf` and the three 2024-2026 held-out falsification checks (`F1` MAE 0.113, `F2` MAE 0.213, `F3` error 0.227; composite 0.185 vs 0.626 to 1.003, 3.39x to 5.43x worse across every rival route).

## Alternative Answers / Paths

Valid routes.
1. Catastrophe-peril filtered direct MLE across all `N >= 1` for Step 1 (`V_S1_cat_peril_direct_mle`, `p_hit = 0.6588`, `lambda = 3.5599`, seed 3124): `LYON-CHIM` XoL 11.12, `MARS-PORT` 9.32, `LILL-TEXT` 0.09 EUR M; same 7-branch Switch/Retain slate.
2. Closed-form analytic Gamma moment-matched compound stop-loss for Step 1 (`V_S1_analytic_gamma_compound`, zero simulation): `LYON-CHIM` XoL 9.86, `MARS-PORT` 8.19, `LILL-TEXT` 0.10 EUR M; same 7-branch Switch/Retain slate.
3. Closed-form Gamma Method-of-Moments stop-loss using empirical sample `CV = 0.6127` for Step 2 (`V_S2_gamma_mom_emp_cv`): `LYON-CHIM` captive credit 4.76, `MARS-PORT` 4.69, `NANT-NAVA` 5.00, `STRAS-MACH` 1.46 EUR M; same 7-branch Switch/Retain slate.
4. Exact subsidiary-level realized pro-rata share stochastic simulation for Step 2 (`V_S2_exact_prorata_mc`, seed 4124): `NANT-NAVA` captive credit 4.34, `STRAS-MACH` 1.36 EUR M; same 7-branch Switch/Retain slate.
5. Panel Plant+Year TWFE-IV / DiD-IV using the 2025 prerequisite trial shock for Step 3 (`V_S3_twfe_iv_2025`, `LATE = 0.02454`): `TOUL-AERO` IoT savings 6.14, `GREN-ELEC` 1.74 EUR M (Plant+Year TWFE `V_S3_twfe_plant_year` at `0.02534` gives `TOUL-AERO` 6.33, `GREN-ELEC` 1.80; proportional log-rate 2SLS `V_S3_prop_log_2sls` at `46.46%` reduction gives `TOUL-AERO` 7.56, `GREN-ELEC` 2.27 EUR M); same 7-branch Switch/Retain slate.
6. Joint fully nonparametric bootstrap and unadjusted Wald IV combination across all three steps (`V_J1_boot_boot_wald`): net surplus `LYON-CHIM` +5.83, `MARS-PORT` +4.21, `TOUL-AERO` +2.25, `NANT-NAVA` +1.40, `LILL-TEXT` -1.76, `STRAS-MACH` -3.64, `GREN-ELEC` -3.75 EUR M; same 7-branch Switch/Retain slate.

Tempting wrong approaches.
1. Linear TIV-scaled 2019-2026 72-hour XoL rates + own-branch standalone stochastic captive stop-loss + unscaled randomized Intent-to-Treat machinery savings (`rigorous` standard route): yields net surplus `LYON-CHIM` -9.05 (Retain), `MARS-PORT` -8.73 (Retain), `NANT-NAVA` -1.72 (Retain), `TOUL-AERO` -3.61 (Retain), and `LILL-TEXT` +1.96 (Switch), misclassifying five of seven branches; ruled out by 2024-2026 held-out checks (`F1` MAE 0.377 vs 0.113, `F2` MAE 0.756 vs 0.213, `F3` error 0.820 vs 0.227, composite 3.53x worse).
2. Trailing 2024-2026 branch 72-hour recoveries + trailing 2024-2026 branch captive credits + confounded as-treated OLS (`direct` route): yields net surplus `LYON-CHIM` -5.54 (Retain), `MARS-PORT` -7.98 (Retain), `NANT-NAVA` -0.51 (Retain), `TOUL-AERO` -0.52 (Retain), and `LILL-TEXT` +0.22 (Switch), misclassifying five of seven branches; ruled out by 2024-2026 held-out checks (`F1` MAE 0.569, `F2` MAE 0.283, `F3` error 1.418, composite 4.10x worse).
