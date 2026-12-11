## Tags

Domain: Epidemiology & Public Health (disease surveillance, outbreak & anomaly detection)
Task type: Disease Surveillance & Outbreak Anomaly Detection
Analysis type: Anomaly Detection

## Final Recommendation

Activate **Stage 2 Outbreak Response** (`STAGE_2_RESPONSE`, inclusive `>= 90` excess episodes per 100,000 resident-months) in `BEIR-VIS` (110.63), `CENT-COI` (109.95), and `NORT-POR` (109.69), and maintain **Stage 1 Monitoring** (`STAGE_1_MONITORING`, `< 90`) in `ALEN-EVO` (81.08), `ALGA-FAR` (79.15), and `LISB-TEJ` (76.29) for the 2027 winter-spring surveillance cycle. Across the three independent surveillance streams, stripping 1-2 week directed commuter/hospital-referral outbreak waves drops downstream hub `LISB-TEJ` to local-origin `A1 = 11.65`, tier-stratified 36-month washout equalisation across the July 2025 EHR platform cutover places chronic-heavy `ALGA-FAR` at `A2 = 19.32`, and split-sample replicate de-attenuation lifts high-load `BEIR-VIS` to sentinel excess `A3 = 58.18`.

## Supplementary Questions

### irvep_2027_surveillance_triage_model.xlsx

Linked seven-tab epidemiological surveillance triage workbook connecting independent schedules for local-origin transmission (`A1`), 36-month washout incident episodes (`A2`), and de-attenuated environmental-sentinel excess incidence (`A3`) into the Winter-Spring 2027 Stage 2 activation decision table, threshold comparison chart, 45-variant sensitivity battery, and historical falsification diagnostics.

### irvep_2027_outbreak_alert_deck.pptx

Six-slide executive surveillance briefing opening on the three Stage 2 activation districts (`BEIR-VIS`, `CENT-COI`, `NORT-POR`) against the 90 activation line alongside each district's component rate breakdown, stream-by-stream identification diagnostics, and cross-specification robustness audit.

1. **Local-origin transmission anomaly `A1` (excess episodes per 100,000 resident-months) across all six districts (six-district mean 25.42, band 23.87 to 27.55):**
   a. BEIR-VIS (Beira-Viseu): 23.00 per 100,000 resident-months (band 22.39 to 23.76).
   b. CENT-COI (Centro-Coimbra): 35.40 per 100,000 resident-months (band 33.66 to 39.19).
   c. NORT-POR (Norte-Porto): 43.61 per 100,000 resident-months (band 42.90 to 44.78).
   d. ALEN-EVO (Alentejo-Evora): 15.00 per 100,000 resident-months (band 14.19 to 16.28).
   e. ALGA-FAR (Algarve-Faro): 23.87 per 100,000 resident-months (band 23.20 to 24.95).
   f. LISB-TEJ (Lisboa-Tejo): 11.65 per 100,000 resident-months (band 7.89 to 16.76).

2. **36-month washout incident episode excess `A2` (excess episodes per 100,000 resident-months) across all six districts (six-district mean 30.10, band 28.93 to 31.72):**
   a. BEIR-VIS (Beira-Viseu): 29.44 per 100,000 resident-months (band 28.94 to 30.59).
   b. CENT-COI (Centro-Coimbra): 37.67 per 100,000 resident-months (band 36.64 to 38.35).
   c. NORT-POR (Norte-Porto): 34.14 per 100,000 resident-months (band 33.40 to 35.10).
   d. ALEN-EVO (Alentejo-Evora): 27.97 per 100,000 resident-months (band 27.19 to 28.82).
   e. ALGA-FAR (Algarve-Faro): 19.32 per 100,000 resident-months (band 17.80 to 20.43).
   f. LISB-TEJ (Lisboa-Tejo): 32.04 per 100,000 resident-months (band 31.54 to 34.02).

3. **Environmental-sentinel excess incidence `A3` (excess episodes per 100,000 resident-months) across all six districts (six-district mean 38.95, band 36.57 to 41.38):**
   a. BEIR-VIS (Beira-Viseu): 58.18 per 100,000 resident-months (band 54.44 to 62.03).
   b. CENT-COI (Centro-Coimbra): 36.88 per 100,000 resident-months (band 35.12 to 38.69).
   c. NORT-POR (Norte-Porto): 31.95 per 100,000 resident-months (band 30.64 to 33.29).
   d. ALEN-EVO (Alentejo-Evora): 38.11 per 100,000 resident-months (band 35.36 to 40.94).
   e. ALGA-FAR (Algarve-Faro): 35.97 per 100,000 resident-months (band 35.18 to 36.77).
   f. LISB-TEJ (Lisboa-Tejo): 32.60 per 100,000 resident-months (band 31.59 to 33.64).

## Step-by-Step

### Independent step 1: Local-origin transmission anomaly (A1)

1. Load `surveillance_district_roster_2027.xlsx` (`District_Roster_2027`) and filter strictly on `status = ACTIVE_2027` to retain the 6 regional health districts while dropping 2 superseded `DRAFT_2026` rows per `IRVEP_Surveillance_Response_Standard_2027.pdf` Section 1.1; set aside the three non-clinical support files (`irvep_cold_chain_fleet_audit_2026.pdf`, `hospital_canteen_procurement_2026.csv`, and `clinic_auxiliary_power_tests_2026.xlsx`) per Section 1.2.
2. Load `clinic_weekly_syndromic_panel_2024_2026.csv` (22,624 raw rows), drop 160 exact `syndromic_obs_id` replays to keep 22,464 unique clinic-week observations across 144 clinics (24 per district) and 156 epidemiological weeks, standardize 5,869 Portuguese slash (`DD/MM/YYYY`) dates, and map 7,488 pre-2025 legacy codes (`ARS-01` through `ARS-06`) via `district_code_crosswalk.csv`. Average the 24 clinics per district-week and load the directed commuter/hospital-referral flow matrix `W` from `interdistrict_referral_flow_matrix_2026.csv`.
3. Fit a 2-lag directed spatial-lag panel regression with district intercepts and week fixed effects (`Y_{i,t} = alpha_i + s_t + phi_1 (W Y_{t-1})_i + phi_2 (W Y_{t-2})_i + eps_{i,t}`) across the 154-week estimation sample (`week_index` 2 to 155), recovering directed wave propagation slopes `phi_1 = 0.397` and `phi_2 = 0.352`, and compute each district's mean local-origin rate `A1_i = mean_t(Y_{i,t} - phi_1 (W Y_{t-1})_i - phi_2 (W Y_{t-2})_i)` per Section 2.1. Downstream hub `LISB-TEJ` drops from its 154-week estimation-sample raw weekly mean 58.18 (full 156-week mean 57.81; univariate AR(1) long-run level 58.47) to local-origin `A1 = 11.65` (whereas fitting 1-lag only leaves `LISB-TEJ` at 28.83), while true upstream origin `NORT-POR` stays at 43.61 (versus 22.60 under symmetric undirected lag-1 subtraction `mean_t max(0, Y_t - 0.5 (W + W^T) Y_{t-1})`).
4. Validate chronologically by training on 2024-2025 (`week_index < 104`) and scoring held-out 2026 (`week_index >= 104`) weekly `LISB-TEJ` syndromic consultation RMSE (F1 RMSE 2.85 versus 6.26 univariate AR(1), 9.57 raw mean, 4.55 1-lag spatial only, and 35.42 symmetric undirected subtraction plus seasonality).

Result: Local-origin transmission anomaly `A1` is `BEIR-VIS` 23.00 (band 22.39 to 23.76), `CENT-COI` 35.40 (band 33.66 to 39.19), `NORT-POR` 43.61 (band 42.90 to 44.78), `ALEN-EVO` 15.00 (band 14.19 to 16.28), `ALGA-FAR` 23.87 (band 23.20 to 24.95), and `LISB-TEJ` 11.65 (band 7.89 to 16.76) (six-district mean 25.42, band 23.87 to 27.55).

### Independent step 2: 36-month washout incident episode excess (A2)

1. Load `ehr_patient_encounter_history_2020_2026.csv` (6,099 raw rows), drop 100 exact `encounter_id` replays to keep 5,999 unique clinical encounters across 4,162 patients seen in 2026 (patient-level first-2026 scoring and all-2026 encounter scoring produce identical 36-month washout counts because any same-year repeat has a prior encounter within 12 months), standardize 1,485 Portuguese slash dates, and map 940 pre-2025 legacy codes via `district_code_crosswalk.csv`. Join `ehr_platform_cutover_log_2026.csv` to obtain each district's warehouse onboarding month (`ALGA-FAR` month 66 = July 2025 versus month 0 or 24 across the five full-history reference districts) and enrolled sentinel catchment population (`12 * enrolled_catchment_pop_100k` resident-months).
2. For each patient's first 2026 encounter (`month_index` 72 to 83), compute visible look-back depth `L_obs = month_index - cutover_month_index` and prior inter-episode gap. On the five full-history districts (`L_obs >= 36`), estimate tier-specific empirical survival ratios `R_tier(L) = P(no prior in 36m | no prior in L, tier)` for `L = 1..36`: `CHRONIC_HIGH` exhibits steep mid-window recurrence (`R_chronic(6) = 0.306`, `R_chronic(12) = 0.360`) compared with `GENERAL` (`R_general(6) = 0.854`, `R_general(12) = 0.894`), whereas the unstratified pooled 12-month ratio reads `0.778`.
3. Score exact observed 36-month washout incident rates in the five full-history districts and weight every apparent 2026 clean encounter in `ALGA-FAR` (`78.4%` `CHRONIC_HIGH` share) by `R_tier(L_obs)` divided by `12 * enrolled_catchment_pop_100k` per Section 2.2: `ALGA-FAR` lands at `A2 = 19.32` (versus 44.74 under a common 6-month washout window, 40.19 first-in-file raw, and 30.89 pooled unstratified equalisation), while `CENT-COI` records 37.67 (versus 15.07 when applying `R_chronic(6) = 0.306` uniformly to all 6-month washout counts).
4. Validate by leave-one-district-out synthetic July-2025 truncation across the five full-history districts, artificially censoring pre-month-66 encounters and scoring predicted versus true 36-month washout rates across `district x clinical_risk_tier` cells (F2 RMSE 0.47 versus 6.35 common 6-month washout, 5.05 raw truncated, 3.92 pooled unstratified ratio, and 13.28 uniform `R_chronic(6)` applied to 6-month clean counts).

Result: 36-month washout incident episode excess `A2` is `BEIR-VIS` 29.44 (band 28.94 to 30.59), `CENT-COI` 37.67 (band 36.64 to 38.35), `NORT-POR` 34.14 (band 33.40 to 35.10), `ALEN-EVO` 27.97 (band 27.19 to 28.82), `ALGA-FAR` 19.32 (band 17.80 to 20.43), and `LISB-TEJ` 32.04 (band 31.54 to 34.02) (six-district mean 30.10, band 28.93 to 31.72).

### Independent step 3: Environmental-sentinel excess incidence (A3)

1. Load `sentinel_exposure_surveillance_2024_2026.csv` (18,160 raw rows; drop 160 exact `sentinel_obs_id` replays to keep 18,000 rows; standardize 4,505 slash dates; map 6,048 legacy codes), `paired_assay_qc_panel_2025_2026.csv` (2,440 raw rows; drop 40 exact `replicate_pair_id` replays to keep 2,400 paired aliquots), and `environmental_outlook_2027.xlsx` (`Environmental_Outlook_2027`), retaining the 6 `ACTIVE_2027` rows while dropping 2 superseded `DRAFT_2026` rows.
2. Estimate classical assay measurement-error variance by platform directly from the blinded split-sample replicate differences (`var_u = 0.5 * Var(reading_split_a - reading_split_b)`): `FIELD_PORTABLE` exhibits error variance `2.763` (reliability `lambda_port = 0.211`) and `REGIONAL_LAB` exhibits error variance `0.830` (reliability `lambda_lab = 0.433`; pooled reliability `0.262`). Partial out district fixed effects, annual Fourier seasonality, and platform indicator, then run tier-specific regression calibration (`x_hat = lambda_tier * w_resid`) to recover de-attenuated exposure sensitivity `beta_regcal = 28.97` (confirmed by symmetric cross-aliquot IV `beta_iv_sym = 29.02` and tier MoM `29.15`). By contrast, district-season FE-OLS attenuates by ~74% to `7.38`, regional-lab-only OLS reads `13.48`, and dividing lab-only OLS by pooled reliability overshoots to `51.39`.
3. Compute each district's underlying baseline (`alpha_d = mean(y_d - beta * w_d)`) and project Winter-Spring 2027 sentinel excess `A3_d = alpha_d + beta * outlook_sentinel_load_2027` per Section 2.3: high-load `BEIR-VIS` (outlook `1.68`) reaches `A3 = 58.18` (versus 21.71 under FE-OLS and 32.02 under lab-only OLS), while `ALEN-EVO` (outlook `1.25`) sits at 38.11 (versus 65.93 under mixed-tier over-correction).
4. Validate on the 2,400 blinded split-sample replicates by grouping residualized Split-B calibrated exposure into quartiles and scoring each slope's predicted quartile excess incidence against observed replicate incidence (F3 RMSE 0.40 versus 8.69 FE-OLS, 8.70 pooled OLS, 6.17 lab-only OLS, and 9.51 mixed-tier over-correction).

Result: Environmental-sentinel excess incidence `A3` is `BEIR-VIS` 58.18 (band 54.44 to 62.03), `CENT-COI` 36.88 (band 35.12 to 38.69), `NORT-POR` 31.95 (band 30.64 to 33.29), `ALEN-EVO` 38.11 (band 35.36 to 40.94), `ALGA-FAR` 35.97 (band 35.18 to 36.77), and `LISB-TEJ` 32.60 (band 31.59 to 33.64) (six-district mean 38.95, band 36.57 to 41.38).

### Combine

Sum each district's three independent component rates at full floating-point precision per `IRVEP_Surveillance_Response_Standard_2027.pdf` Section 2 (`Total = A1 + A2 + A3`) and classify against the inclusive `90` excess episodes per 100,000 resident-months Stage 2 activation threshold: `BEIR-VIS` 110.63 per 100,000 resident-months (A1 23.00, A2 29.44, A3 58.18, STAGE_2_RESPONSE), `CENT-COI` 109.95 per 100,000 resident-months (A1 35.40, A2 37.67, A3 36.88, STAGE_2_RESPONSE), `NORT-POR` 109.69 per 100,000 resident-months (A1 43.61, A2 34.14, A3 31.95, STAGE_2_RESPONSE), `ALEN-EVO` 81.08 per 100,000 resident-months (A1 15.00, A2 27.97, A3 38.11, STAGE_1_MONITORING), `ALGA-FAR` 79.15 per 100,000 resident-months (A1 23.87, A2 19.32, A3 35.97, STAGE_1_MONITORING), `LISB-TEJ` 76.29 per 100,000 resident-months (A1 11.65, A2 32.04, A3 32.60, STAGE_1_MONITORING). Six-district unweighted mean index equals 94.47 (Stage 2 three-district mean 110.09), with minimum clearance from the 90 line equal to 8.92 (`ALEN-EVO`). Across all 3,375 Cartesian combinations of the 15 Step 1, 15 Step 2, and 15 Step 3 blind estimators, 0 flip any district's Stage 2 designation (minimum Cartesian margin 5.90).

## Alternative Answers / Paths

Valid routes:
- Step 1 three-lag spatial-lag panel with 2-harmonic Fourier seasonality, 1-harmonic Fourier 2-lag panel, and dynamic VARX including own 1-week lag: place `LISB-TEJ` at 9.37 to 13.84 and `NORT-POR` at 43.45 to 43.67, keeping every designation unchanged.
- Step 1 Huber-robust spatial-lag regression and ridge-regularized spatial-lag panel: place `LISB-TEJ` at 11.66 to 14.06 and `NORT-POR` at 43.61 to 43.77, keeping every designation unchanged.
- Step 2 parametric inter-episode survival models (right-censored 36-month Weibull MLE and 36-month mixture Weibull/lognormal fits): place `ALGA-FAR` at 18.30 to 19.73 and `CENT-COI` at 37.67, keeping every designation unchanged.
- Step 2 common 6-month washout anchor rescaled by empirical-KM and parametric Weibull tier washout ratios: place `ALGA-FAR` at 19.10 to 19.25 and `CENT-COI` at 37.22 to 37.17, keeping every designation unchanged.
- Step 3 symmetric split-sample cross-aliquot IV, tier-specific method-of-moments EIV, and plug-in Gaussian structural EIV MLE: place `BEIR-VIS` at 58.26 to 60.76 and `ALEN-EVO` at 38.17 to 40.01, keeping every designation unchanged.
- Step 3 closed-form inverse SIMEX and MoM-calibrated Deming orthogonal regression: both agree identically at `BEIR-VIS` 56.74 and `ALEN-EVO` 37.05, filing identical Stage 2 designations across all 3,375 Cartesian combinations.

Tempting wrong approaches:
- Standard rigorous surveillance workflow using univariate district AR(1) baselines without directed spatial lags (Step 1), common 6-month EHR washout equalisation across districts (Step 2), and district-season FE-OLS on noisy sentinel readings without replicate de-attenuation (Step 3): wrongly activates `LISB-TEJ` (130.44) and `ALGA-FAR` (103.71) while wrongly clearing `BEIR-VIS` (86.42), ruled out by composite out-of-sample falsification F1-F3 (12.49x versus 1.00x golden; `F1` 6.26 vs 2.85, `F2` 6.35 vs 0.47, `F3` 8.69 vs 0.40).
- Over-simplified uniform corrections applying symmetric undirected lag-1 subtraction `mean_t max(0, Y_t - 0.5 (W + W^T) Y_{t-1})` (Step 1), uniform `R_chronic(6)` applied to all 6-month washout counts (Step 2), and dividing regional-lab OLS by pooled reliability (Step 3): wrongly clear `NORT-POR` (88.69 under Step 1 over-correction) and `CENT-COI` (87.36 under Step 2 over-correction) while wrongly activating `ALEN-EVO` (108.90 under Step 3 over-correction), ruled out by composite falsification F1-F3 (21.54x versus 1.00x golden).
