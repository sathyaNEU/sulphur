## Tags

Domain: Pharmacology, Pharmacoepidemiology & Safety (medication adherence & persistence)
Task type: Medication Adherence & Chronic Therapy Persistence Triage
Analysis type: Descriptive Distribution

## Final Recommendation

Mandate **Adherence Intervention** (`INTERVENTION_REQUIRED`, inclusive `>= 160` expected discontinuations per 1,000 chronic patient-years under `DRPDN-ADH-2027`) in `AARH-MID` (247.97), `KOBE-HOV` (196.39), `ESBJ-VES` (184.65), and `ODEN-SYD` (171.96), and retain **Standard Monitoring** (`STANDARD_MONITORING`, `< 160`) in `ROSK-SJA` (146.24) and `AALB-NOR` (134.20) for calendar year 2027. Across the three independent clinical channels, estimating the nonlinear jump in adverse discontinuations at consecutive refill cycles 5 and 6 keeps middle-cycle `ROSK-SJA` at `F1 = 34.78` and lifts aging `KOBE-HOV` to `F1 = 139.63`, dividing fixed clinical pharmacist outreach capacity by 2027 enrolled panel size lifts expanding `ODEN-SYD` to `F2 = 91.21`, and integrating renewal-anniversary biosimilar exposure raises `ESBJ-VES` to `F3 = 78.10` while keeping April-2027 adopter `AALB-NOR` at `F3 = 42.80`.

## Supplementary Questions

### drpdn_2027_nonpersistence_model.xlsx

Linked seven-tab pharmacovigilance model connecting independent schedules for multi-cycle adverse discontinuations (`F1`), fixed-capacity outreach-adjusted routine lapsing (`F2`), and renewal-anniversary formulary conversion discontinuations (`F3`) into the 2027 regional intervention decision table, threshold comparison chart, 44-variant sensitivity battery, and historical falsification diagnostics.

### drpdn_2027_regional_interventions.csv

Region-level six-row 2027 intervention classification register carrying each active Danish network's `F1`, `F2`, `F3`, combined non-persistence rate, margin versus 160, and final statutory classification.

### drpdn_2027_safety_board_deck.pptx

Six-slide executive safety briefing opening on the four flagged intervention regions (`AARH-MID`, `KOBE-HOV`, `ESBJ-VES`, `ODEN-SYD`) against the 160 line alongside each region's three-channel breakdown, identification diagnostics, and cross-specification robustness audit.

1. **Multi-cycle adverse discontinuation rate `F1` (per 1,000 patient-years) across all six regions (six-region mean 70.03, band 66.52 to 75.51):**
   a. AARH-MID (Aarhus Central Jutland Region): 86.44 per 1,000 patient-years (band 77.59 to 92.73).
   b. KOBE-HOV (Copenhagen Capital Region): 139.63 per 1,000 patient-years (band 133.53 to 149.17).
   c. ESBJ-VES (Esbjerg West Coast Region): 62.51 per 1,000 patient-years (band 59.13 to 68.91).
   d. ODEN-SYD (Odense Southern Denmark Region): 59.31 per 1,000 patient-years (band 55.03 to 65.56).
   e. ROSK-SJA (Roskilde Zealand Region): 34.78 per 1,000 patient-years (band 30.19 to 38.30).
   f. AALB-NOR (Aalborg North Jutland Region): 37.54 per 1,000 patient-years (band 33.03 to 44.54).

2. **Outreach-adjusted routine lapsing rate `F2` (per 1,000 patient-years) across all six regions (six-region mean 54.76, band 53.35 to 56.19):**
   a. AARH-MID (Aarhus Central Jutland Region): 70.51 per 1,000 patient-years (band 66.94 to 73.07).
   b. KOBE-HOV (Copenhagen Capital Region): 33.60 per 1,000 patient-years (band 31.37 to 36.32).
   c. ESBJ-VES (Esbjerg West Coast Region): 44.04 per 1,000 patient-years (band 41.05 to 47.16).
   d. ODEN-SYD (Odense Southern Denmark Region): 91.21 per 1,000 patient-years (band 86.87 to 100.60).
   e. ROSK-SJA (Roskilde Zealand Region): 35.33 per 1,000 patient-years (band 32.08 to 38.25).
   f. AALB-NOR (Aalborg North Jutland Region): 53.86 per 1,000 patient-years (band 45.23 to 57.16).

3. **Formulary conversion discontinuation rate `F3` (per 1,000 patient-years) across all six regions (six-region mean 55.44, band 49.39 to 58.53):**
   a. AARH-MID (Aarhus Central Jutland Region): 91.02 per 1,000 patient-years (band 79.64 to 98.77).
   b. KOBE-HOV (Copenhagen Capital Region): 23.16 per 1,000 patient-years (band 20.08 to 26.73).
   c. ESBJ-VES (Esbjerg West Coast Region): 78.10 per 1,000 patient-years (band 66.97 to 83.16).
   d. ODEN-SYD (Odense Southern Denmark Region): 21.44 per 1,000 patient-years (band 18.55 to 23.33).
   e. ROSK-SJA (Roskilde Zealand Region): 76.13 per 1,000 patient-years (band 65.63 to 83.15).
   f. AALB-NOR (Aalborg North Jutland Region): 42.80 per 1,000 patient-years (band 37.26 to 45.60).

## Step-by-Step

### Independent step 1: Multi-cycle adverse discontinuation rate (F1)

1. Load `regional_pharmacy_roster_2027.xlsx` (`Regional_Roster_2027`) and `cohort_cycle_mix_plan_2027.xlsx` (`Cohort_Cycle_Mix_2027`), filtering strictly on `status = ACTIVE_2027` to retain the 6 active Danish regions while dropping 2 roster and 2 cycle-mix `DRAFT_2026` rows per `DRPDN_Adherence_Intervention_Standard_2027.pdf` Section 1.1; exclude the three non-clinical support files (`drpdn_depot_courier_audit_2026.pdf`, `pharmacy_packaging_supplies_2026.csv`, and `warehouse_hvac_energy_2026.xlsx`) per Section 1.2.
2. Load `titration_cycle_adverse_events_2024_2026.csv` (36,180 raw rows), drop 180 exact `cycle_obs_id` replays to keep 36,000 unique patient-cycle observations, standardize 8,987 Danish slash (`DD/MM/YYYY`) dates, and map 11,963 pre-2025 legacy regional identifiers via `region_code_crosswalk.csv`.
3. Fit an additive region plus discrete cycle-indicator (`k = 1..6`) Poisson rate model across all 36 region-by-cycle strata, recovering flat baseline adverse discontinuation through cycles 1 to 4 (`cycle_1 = 19.80`, `cycle_4 = 30.00` per 1,000 patient-years) followed by a steep threshold rise at cycles 5 and 6 (`cycle_5 = 127.31`, `cycle_6 = 191.55`). Weighting each region's fitted cycle rates by its approved 2027 cohort cycle mix per Section 2.1 puts middle-cycle `ROSK-SJA` at `F1 = 34.78` (versus 63.78 under a linear-in-cycle regression and 67.51 raw historical average) and aging `KOBE-HOV` (82.0% in cycles 5-6) at `F1 = 139.63` (versus 118.25 linear, 36.11 binary repeated-cycle split, and 22.91 raw average).
4. Validate chronologically by training on 2024-2025 and scoring held-out 2026 cycle-level adverse rates across cycles 1 to 6: discrete cycle modeling achieves F1 RMSE 7.81 versus 33.33 linear-in-cycle, 69.91 raw pooled mean, 65.81 binary split, and 96.22 uniform cycle-3+ peak assumption.

Result: Multi-cycle adverse discontinuation rate `F1` is `AARH-MID` 86.44 (band 77.59 to 92.73), `KOBE-HOV` 139.63 (band 133.53 to 149.17), `ESBJ-VES` 62.51 (band 59.13 to 68.91), `ODEN-SYD` 59.31 (band 55.03 to 65.56), `ROSK-SJA` 34.78 (band 30.19 to 38.30), and `AALB-NOR` 37.54 (band 33.03 to 44.54) (six-region mean 70.03, band 66.52 to 75.51).

### Independent step 2: Outreach-adjusted routine lapsing rate (F2)

1. Load `monthly_outreach_lapsing_panel_2024_2026.csv` (228 raw rows), drop 12 exact `panel_row_id` replays to keep 216 balanced region-month observations, standardize 55 Danish slash dates, and map 72 pre-2025 legacy codes via `region_code_crosswalk.csv`. Load `outreach_staffing_plan_2027.xlsx` (`Outreach_Staffing_2027`), retaining the 6 `ACTIVE_2027` rows while dropping 2 `DRAFT_2026` rows.
2. Fit a seasonal Poisson maximum-likelihood rate model with regional gross baselines, first-order Fourier monthly seasonality (`season_t = 1 + c*cos(2*pi*m/12) + s*sin(2*pi*m/12)`), and fixed absolute outreach resolution per team-year (`rate_{r,t} = alpha_r * season_t - theta * (teams_{r,t} / enrolled_k_{r,t})`), recovering `theta = 119.26` averted lapses per team-year (corroborated by WLS `119.78`, monthly count OLS `119.13`, and weekly case closures in `clinical_outreach_activity_log_2026.csv` at `139.10`).
3. Evaluate each region at its approved 2027 enrolled panel and team count (`F2_r = alpha_r - theta * (planned_teams_r / planned_enrolled_k_r)`) per Section 2.2: expanding `ODEN-SYD` (10.50k enrolled patients on 1 team) reaches `F2 = 91.21` (versus 52.86 under a proportional team-count rate model, 51.47 under a log-proportional team model, and 45.65 carrying 2026 rates forward), while contracting `AALB-NOR` (4.00k on 2 teams) drops to `F2 = 53.86` (versus 87.89 proportional and 113.49 stripping outreach credit).
4. Validate chronologically by training on 2024-2025 and predicting 2026 regional annual lapsing rates under observed organic enrollment shifts: fixed-count load-dilution modeling achieves F2 RMSE 4.09 versus 13.48 proportional team-count, 9.97 2025 carry-forward, 14.90 log-proportional team, and 36.50 zero-outreach gross baseline.

Result: Outreach-adjusted routine lapsing rate `F2` is `AARH-MID` 70.51 (band 66.94 to 73.07), `KOBE-HOV` 33.60 (band 31.37 to 36.32), `ESBJ-VES` 44.04 (band 41.05 to 47.16), `ODEN-SYD` 91.21 (band 86.87 to 100.60), `ROSK-SJA` 35.33 (band 32.08 to 38.25), and `AALB-NOR` 53.86 (band 45.23 to 57.16) (six-region mean 54.76, band 53.35 to 56.19).

### Independent step 3: Formulary conversion discontinuation rate (F3)

1. Load `formulary_renewal_discontinuations_2024_2026.csv` (36,180 raw rows), drop 180 exact `formulary_obs_id` replays to keep 36,000 patient-month observations, standardize 8,933 Danish slash dates, and map 11,904 pre-2025 legacy codes via `region_code_crosswalk.csv`. Load `formulary_transition_schedule_2027.xlsx` (`Formulary_Transition_2027`), retaining the 6 `ACTIVE_2027` schedules while dropping 2 `DRAFT_2026` drafts.
2. For each historical patient record, determine exact biosimilar conversion status from the region's `transition_effective_date` and the patient's `renewal_anniversary_month` (`1..12`), since existing patients convert strictly on their first annual renewal anniversary on or after the regional policy effective date. Fit an additive Poisson rate model (`rate_{r,c} = alpha_r + delta_bio * converted`), recovering steady-state biosimilar excess discontinuation `delta_bio = 62.60` per 1,000 patient-years (confirmed by cell WLS `61.94`, converted-exposure-weighted within-region DiD `62.19`, and aggregate cohort-share monthly WLS `61.98`).
3. Integrate each region's exact 2027 monthly biosimilar exposure share across all 12 calendar months per Section 2.3: `ESBJ-VES` (effective `2026-07-01`) moves from 28.1% exposure in H2-2026 to 89.6% across 2027, lifting `F3` to 78.10 (versus 46.22 carrying H2-2026 post-policy run-rates forward and 36.79 full-year 2026 average), while `AALB-NOR` (effective `2027-04-01`) carries 31.2% 2027 exposure at `F3 = 42.80` (versus 85.84 under an immediate 100% policy-date jump).
4. Validate chronologically by training on 2024-2025 and predicting 2026 half-year rates across converting regions (`AARH-MID`, `ROSK-SJA`, `ESBJ-VES`): renewal-anniversary exposure integration achieves F3 RMSE 7.66 versus 19.65 H2-2025 carry-forward, 28.50 2025 average, 28.11 unadjusted post-policy step, and 20.05 instant 100% policy-date conversion.

Result: Formulary conversion discontinuation rate `F3` is `AARH-MID` 91.02 (band 79.64 to 98.77), `KOBE-HOV` 23.16 (band 20.08 to 26.73), `ESBJ-VES` 78.10 (band 66.97 to 83.16), `ODEN-SYD` 21.44 (band 18.55 to 23.33), `ROSK-SJA` 76.13 (band 65.63 to 83.15), and `AALB-NOR` 42.80 (band 37.26 to 45.60) (six-region mean 55.44, band 49.39 to 58.53).

### Combine

Sum each region's three independent clinical channel rates at full precision per `DRPDN_Adherence_Intervention_Standard_2027.pdf` Section 2 (`Total = F1 + F2 + F3`) and classify against the inclusive `160` discontinuations per 1,000 patient-years threshold: `AARH-MID` 247.97 per 1,000 patient-years (F1 86.44, F2 70.51, F3 91.02, INTERVENTION_REQUIRED), `KOBE-HOV` 196.39 per 1,000 patient-years (F1 139.63, F2 33.60, F3 23.16, INTERVENTION_REQUIRED), `ESBJ-VES` 184.65 per 1,000 patient-years (F1 62.51, F2 44.04, F3 78.10, INTERVENTION_REQUIRED), `ODEN-SYD` 171.96 per 1,000 patient-years (F1 59.31, F2 91.21, F3 21.44, INTERVENTION_REQUIRED), `ROSK-SJA` 146.24 per 1,000 patient-years (F1 34.78, F2 35.33, F3 76.13, STANDARD_MONITORING), `AALB-NOR` 134.20 per 1,000 patient-years (F1 37.54, F2 53.86, F3 42.80, STANDARD_MONITORING). Six-region unweighted mean equals 180.23 (flagged four-region mean 200.24; standard two-region mean 140.22), with minimum clearance from 160 equal to 11.96 (`ODEN-SYD`). Across all 3,136 Cartesian combinations of the 14 Step 1, 16 Step 2, and 14 Step 3 blind estimators, 0 flip any region's classification (minimum Cartesian margin 4.95).

## Alternative Answers / Paths

Valid routes:
- Step 1 exposure-weighted additive cycle-factor WLS, log-link Poisson GLM, and piecewise hinge spline with knots at cycles 3 and 4: place `ROSK-SJA` at 32.19 to 33.98 and `KOBE-HOV` at 138.39 to 139.14, keeping all six classifications unchanged.
- Step 1 empirical-Bayes cell shrinkage and 2025-2026 sub-window cycle Poisson fits: place `ROSK-SJA` at 34.31 to 34.91 and `KOBE-HOV` at 137.66 to 144.38, keeping all six classifications unchanged.
- Step 2 exposure-weighted WLS, Huber-robust regression, and unseasonal Poisson MLE on `teams / enrolled_k`: place `ODEN-SYD` at 90.91 to 91.88 and `AALB-NOR` at 53.20 to 53.93, keeping all six classifications unchanged.
- Step 2 direct monthly count OLS, annual first-difference regression, direct activity-log calibration (`theta = 139.10`), and joint panel plus activity-log Poisson MLE (`theta = 137.43`): place `ODEN-SYD` at 91.00 to 99.60, `AALB-NOR` at 46.23 to 53.96, and `ROSK-SJA` at 33.08 to 33.26, keeping all six classifications unchanged.
- Step 3 cell WLS, log-link Poisson GLM, and converted-exposure-weighted within-region difference-in-differences on renewal-converted patient exposure: place `ESBJ-VES` at 77.58 to 79.89 and `AALB-NOR` at 42.59 to 44.10, keeping all six classifications unchanged.
- Step 3 aggregate region-month theoretical cohort-share WLS and 2025-2026 sub-window Poisson estimation: place `ESBJ-VES` at 77.91 to 80.21 and `AALB-NOR` at 41.46 to 42.61, filing identical intervention designations across all 3,136 Cartesian combinations.

Tempting wrong approaches:
- Standard rigorous surveillance workflow using linear-in-cycle WLS (Step 1), proportional team-count rate regression ignoring 2027 enrollment dilution (Step 2), and H2-2026 post-policy run-rates ignoring staggered renewal exposure (Step 3): wrongly flags `ROSK-SJA` (189.32) while wrongly clearing `ODEN-SYD` (132.19), ruled out by composite out-of-time falsification F1-F3 (3.38x versus 1.00x golden; `F1` 33.33 vs 7.81, `F2` 13.48 vs 4.09, `F3` 19.65 vs 7.66).
- Over-simplified uniform corrections applying peak cycle-6 hazard to all cycles 3-6 (Step 1), stripping clinical outreach protection entirely (Step 2), and assuming immediate 100% biosimilar conversion on policy effective date (Step 3): wrongly flag `ROSK-SJA` (285.81 under Step 1 over-correction) and `AALB-NOR` (193.83 under Step 2 over-correction and 177.24 under Step 3 over-correction), ruled out by composite falsification F1-F3 (7.96x versus 1.00x golden).
