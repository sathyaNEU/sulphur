## Tags

**Domain:** Human Factors & Ergonomics, safety incident and error analysis.
**Analytical objective:** Root-Cause Analysis.

## Final Recommendation

Designate PUMP-02, VALV-01, SEAL-07, and ACTU-03 for Mandatory Workstation Redesign in 2027 (with Musculoskeletal Overexertion as the primary risk channel on PUMP-02 and VALV-01, and Cognitive Assembly Error as the primary risk channel on SEAL-07 and ACTU-03), and retain SENS-05, GEAR-04, and HYDR-06 on Routine Ergonomic Monitoring. Relying on trailing safety averages, uncalibrated shift-level lumbar-strain regressions, zero-attrition roster aging, or operating-hours tool survival models misclassifies cells undergoing fixture load revisions, high workforce turnover, or high-cycle pneumatic wrench wear-out.

## Supplementary Questions

### lpa_ergonomic_redesign_2027.xlsx

Seven linked sheets (`Executive_Summary`, `Cell_Designations_2027`, `S1_MSD_IMU_EIV`, `S2_Cognitive_Attrition`, `S3_Tooling_LT_Cycles`, `Falsification_2026`, `Sensitivity_Variants`) ordered descending by projected 2027 total ergonomic risk rate with live Excel formulas tying each cell's musculoskeletal overexertion rate, cognitive assembly error rate, hand-arm tooling incident rate, total risk rate, threshold margin, designation, and primary risk channel; combined 2027 total risk rates, margins against the redesign threshold, and primary channels appear in Combine below and in `Executive_Summary` / `Cell_Designations_2027`, while the three numbered asks below report each independent step's figures separately.

1. Projected 2027 musculoskeletal overexertion rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
   a. PUMP-02 (Axial Piston Pump Cell): 15.82 events per 1,000 operator-hours (band 15.06 to 17.97).
   b. VALV-01 (Hydraulic Valve Block Cell): 15.63 events per 1,000 operator-hours (band 13.45 to 17.03).
   c. SEAL-07 (High-Pressure Seal Press Cell): 4.10 events per 1,000 operator-hours (band 3.80 to 4.23).
   d. ACTU-03 (Linear Actuator Assembly Cell): 3.79 events per 1,000 operator-hours (band 3.67 to 3.91).
   e. SENS-05 (Torque Sensor Harness Cell): 8.38 events per 1,000 operator-hours (band 8.13 to 8.95).
   f. GEAR-04 (Planetary Gearbox Cell): 4.56 events per 1,000 operator-hours (band 4.14 to 4.83).
   g. HYDR-06 (Manifold Sub-Assembly Cell): 4.38 events per 1,000 operator-hours (band 4.24 to 4.53).

2. Projected 2027 cognitive assembly error rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
   a. PUMP-02 (Axial Piston Pump Cell): 5.67 events per 1,000 operator-hours (band 5.35 to 5.86).
   b. VALV-01 (Hydraulic Valve Block Cell): 5.11 events per 1,000 operator-hours (band 4.64 to 5.37).
   c. SEAL-07 (High-Pressure Seal Press Cell): 11.91 events per 1,000 operator-hours (band 11.13 to 13.11).
   d. ACTU-03 (Linear Actuator Assembly Cell): 16.12 events per 1,000 operator-hours (band 15.02 to 16.61).
   e. SENS-05 (Torque Sensor Harness Cell): 5.33 events per 1,000 operator-hours (band 5.04 to 5.81).
   f. GEAR-04 (Planetary Gearbox Cell): 5.61 events per 1,000 operator-hours (band 5.23 to 6.21).
   g. HYDR-06 (Manifold Sub-Assembly Cell): 5.82 events per 1,000 operator-hours (band 5.50 to 6.00).

3. Projected 2027 hand-arm tooling incident rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
   a. PUMP-02 (Axial Piston Pump Cell): 4.15 events per 1,000 operator-hours (band 4.02 to 4.28).
   b. VALV-01 (Hydraulic Valve Block Cell): 3.55 events per 1,000 operator-hours (band 3.43 to 3.68).
   c. SEAL-07 (High-Pressure Seal Press Cell): 7.07 events per 1,000 operator-hours (band 6.71 to 7.29).
   d. ACTU-03 (Linear Actuator Assembly Cell): 1.89 events per 1,000 operator-hours (band 1.83 to 1.97).
   e. SENS-05 (Torque Sensor Harness Cell): 4.76 events per 1,000 operator-hours (band 4.61 to 4.92).
   f. GEAR-04 (Planetary Gearbox Cell): 4.12 events per 1,000 operator-hours (band 3.99 to 4.26).
   g. HYDR-06 (Manifold Sub-Assembly Cell): 3.98 events per 1,000 operator-hours (band 3.86 to 4.11).

## Step-by-Step

### Independent step 1: Projected 2027 musculoskeletal overexertion rates

1. Conformed `ergo_imu_shift_telemetry_2024_2026.csv` (195 exact duplicate replay rows removed, 128,918 clean wearable lumbar-strain readings across 104,010 shift sessions including 24,908 concurrent ISO dual-strap `SECONDARY_AUDIT` checks), mapping Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, referencing `workstation_fixture_catalog_2026.csv`, and joining all 5,410 logged musculoskeletal overexertion incidents across all severity tiers in `ehs_ergonomic_incident_log_2024_2026.csv` per `LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.2(a).
2. Diagnosed severe classical measurement error in shift-level wearable IMU readings from paired `PRIMARY_IMU` versus `SECONDARY_AUDIT` differences (`sigma_eps = 0.8521`, within-cell true-strain SD `sigma_x = 0.6501`, within-cell reliability ratio `lambda = 0.3679`), rejecting trailing 2026 EHS rates (`PUMP-02` 6.38, `VALV-01` 4.93, `GEAR-04` 13.33), naive shift-level fixed-effects Poisson on primary IMU readings (`beta_naive = 0.3556`, attenuated by roughly two-thirds; `PUMP-02` 7.09, `VALV-01` 6.85, `GEAR-04` 11.33), and naive dual-strap averaging without errors-in-variables correction (`beta_avg = 0.3795`; `PUMP-02` 7.32, `VALV-01` 7.07, `GEAR-04` 10.94).
3. Deconvolved the true lumbar-strain log-rate elasticity via fixed-effects Regression Calibration (`beta_RC = 0.9663`), corroborated tightly across five additional independent errors-in-variables families: Structural MGF EIV-MLE (0.9579), 11-point Gauss-Hermite numerical quadrature marginal MLE (0.9526), Nonlinear Rational SIMEX (0.9301), Symmetric Dual-Sensor Replicate IV (0.9846), and 21 Cell-Year Grouped-Mean Wald FE-Poisson (0.9474), and validated out-of-time on 2026 held-out cell load-shift MSD rates (`F1` MSE 0.461 / MAE 0.525 vs 6.442 naive FE-Poisson, 5.950 raw dual-averaging, and 15.300 trailing).
4. Applied each cell's scheduled 2027 CAD fixture load delta from `2027_Fixture_Load_Plan` in `production_schedule_and_staffing_2027.xlsx` (`VALV-01` +1.06, `PUMP-02` +1.00, `GEAR-04` -1.10, `SEAL-07` +0.34, `SENS-05` +0.06, `ACTU-03` +0.05, `HYDR-06` +0.04 LSI) via `exp(beta * delta_2027)` onto each cell's model-smoothed 2026 baseline (all 14 blind EIV specifications, including empirical 2026 baseline `V_S1_emp26_base` / `V_S1_emp26_wald` / `V_S1_emp26_repiv`, per-cell reliability `V_S1_per_cell_lam`, mixed dual-averaged RC `V_S1_rc_avg_bar`, 21 cell-year FE RC `V_S1_rc_within_yr`, and recent 2025-2026 RC `V_S1_recent_2526` / `V_S1_rec2526_base2526`, sit inside every band).
5. Result: 2027 musculoskeletal overexertion rate (events per 1,000 operator-hours) is `PUMP-02` 15.82 (band 15.06 to 17.97), `VALV-01` 15.63 (13.45 to 17.03), `SENS-05` 8.38 (8.13 to 8.95), `GEAR-04` 4.56 (4.14 to 4.83), `HYDR-06` 4.38 (4.24 to 4.53), `SEAL-07` 4.10 (3.80 to 4.23), and `ACTU-03` 3.79 (3.67 to 3.91).

### Independent step 2: Projected 2027 cognitive assembly error rates

1. Conformed `badge_shift_attendance_log_2024_2026.csv` (215 exact duplicate replay rows removed, 130,576 clean shifts) and mapped Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, then joined 383 cumulative certification records in `training_qualification_register_2026.csv` and 7,238 cognitive assembly defects in `qa_assembly_defect_log_2024_2026.csv`.
2. Estimated cell-specific annual operator attrition by maximum-likelihood survival of Dec-2026 active badge holders across certification vintages (integer calendar months from `cert_issue_date` to Dec 2026), recovering sharp cell turnover divergence (`ACTU-03` 57.81%, `SEAL-07` 26.61%, `PUMP-02` 10.18%, `GEAR-04` 9.96%, `SENS-05` 7.89%, `VALV-01` 6.21%, `HYDR-06` 3.09%; plant pooled 18.29%) rather than assuming zero or uniform plant turnover.
3. Reconstructed cumulative cell-shifts per operator from `cert_issue_date` through December 2026 (initializing pre-2024 certified operators from integer pre-2024 months times observed cell shift cadence and evaluating each month at mid-month cumulative shifts) and fitted an exponential learning curve by Poisson MLE on QA defects (`err_asym` 3.4733 veteran floor, `err_nov` 27.3857 novice excess, scale `tau` 151.60 shifts), validated out-of-time on 2026 held-out badge-roster exit fractions (`F2` Brier MSE 0.0072 / MAE 0.055 vs 0.0453 zero-attrition and 0.0251 pooled flat attrition).
4. Propagated each cell's Dec-2026 active tenure roster and 2027 planned seat target from `2027_Cell_Targets` (`production_schedule_and_staffing_2027.xlsx`, notably `ACTU-03` expanding from 26 to 50 seats and `SEAL-07` from 18 to 28 seats) across Jan-Dec 2027 using each cell's planned monthly shift cadence (`planned_hours_2027 / (8 * planned_seats_2027 * 12)`) with start-of-month exit and novice replacement (pure badge-log exit Kaplan-Meier `V_S2_badge_exit_km`, end-of-month exit timing `V_S2_end_of_month_exit` / `V_S2_badge_km_eom`, 24-month KM `V_S2_badge_km_24m` / `V_S2_rec24_consistent`, joint survival-exit `V_S2_joint_surv_exit` / `V_S2_joint_surv_eom`, cell-fixed-effect learning curve `V_S2_cell_fe_exp`, and power/monotone-spline/step-bin/Huber curves sit inside every band), rejecting zero-attrition aging (`ACTU-03` 12.19, `SEAL-07` 10.07) and trailing 2026 QA rates (`ACTU-03` 12.39, `HYDR-06` 11.33).
5. Result: 2027 cognitive assembly error rate (events per 1,000 operator-hours) is `ACTU-03` 16.12 (band 15.02 to 16.61), `SEAL-07` 11.91 (11.13 to 13.11), `HYDR-06` 5.82 (5.50 to 6.00), `PUMP-02` 5.67 (5.35 to 5.86), `GEAR-04` 5.61 (5.23 to 6.21), `SENS-05` 5.33 (5.04 to 5.81), and `VALV-01` 5.11 (4.64 to 5.37).

### Independent step 3: Projected 2027 hand-arm tooling incident rates

1. Conformed 252 monthly exposure rows in `cell_tooling_exposure_2024_2026.csv` (reconciling 1.0000 to badge shift hours) and 6,271 events in `tool_vibration_incident_log_2024_2026.csv` (mapping Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`), measuring empirical pooled incident hazards of 10.83 per 1,000 legacy pneumatic hours and 1.20 per 1,000 zero-reaction DC nutrunner hours (Empirical Bayes shrinkage `V_S3_eb_cell_rates`, cell fixed-effect Poisson `V_S3_cell_fe_poisson`, and 2026-only rates `V_S3_vib_rates_2026` sit inside every band).
2. Combined 358 completed wear-out removals in `tool_overhaul_and_failure_log_2024_2026.csv` (failure events) with 236 right-censored active legacy pneumatic wrenches on `2026-12-31` in `cell_tool_fleet_register_2026.csv`, conditioning every pre-2024 wrench on its `2024-01-01` digital CMMS opening odometer (`cmms_entry_cycles_m`) under left-truncated right-censored Miner impact-cycle Weibull MLE (`k = 1.983`, `eta = 2.040` million impact cycles; omitting left-truncation inflates scale by 40.7% to `eta = 2.870` million cycles, and fitting right-censored operating hours gives `k = 1.692`, `eta = 4996.8` hours, decoupling failure timing from high-cycle/low-hour and low-cycle/high-hour cells).
3. Validated the survival law out-of-time on 2026 per-cell removal fractions across the 237 legacy pneumatic wrenches active on `2025-12-31` (`F3` Brier MSE 0.0085 / RMSE 0.092 vs 0.0649 right-censored operating-hours Weibull, 0.0373 non-left-truncated impact-cycle Weibull, 0.0408 left-truncated hours Weibull, and 0.1978 zero-removal trailing baseline).
4. Filtered `capital_ergonomics_plan_2027.xlsx` strictly to `APPROVED_2027` (3 superseded `DRAFT_2026` immediate-scrap rows dropped) under `REPLACE_ON_REMOVAL` and integrated each active legacy wrench's conditional impact-cycle survival `S(c_0 + c) / S(c_0)` across its planned 2027 fastener-cycle duty (`planned_annual_duty_hours_per_tool * planned_cycles_k_per_hour_2027 / 1,000`: `SENS-05` runs 2.888M cycles/tool and converts rapidly to 36.94% legacy share, whereas `SEAL-07` runs 3200 h at only 0.28k cycles/h = 0.896M cycles/tool and retains 61.00% legacy share; left-truncated Gamma, Log-Normal, Log-Logistic, Piecewise-Exponential, Lynden-Bell Kaplan-Meier with exponential or flat right tail, Nelson-Aalen, and recent 2025-2026 CMMS fits sit inside every band).
5. Result: 2027 hand-arm tooling incident rate (events per 1,000 operator-hours) is `SEAL-07` 7.07 (band 6.71 to 7.29), `SENS-05` 4.76 (4.61 to 4.92), `PUMP-02` 4.15 (4.02 to 4.28), `GEAR-04` 4.12 (3.99 to 4.26), `HYDR-06` 3.98 (3.86 to 4.11), `VALV-01` 3.55 (3.43 to 3.68), and `ACTU-03` 1.89 (1.83 to 1.97).

### Combine

1. Summed unrounded step rates before 2-decimal display rounding under `LPA_Ergonomic_Safety_Standard_2027.pdf` (`Total = MSD Overexertion + Cognitive Error + Hand-Arm Tooling`, Mandatory Workstation Redesign iff `>= 20.00` per 1,000 planned 2027 operator-hours, total 447,360 planned hours across 7 cells) and identified the single highest stream on each redesigned cell: Mandatory Workstation Redesign for `PUMP-02` (25.64, primary Musculoskeletal Overexertion), `VALV-01` (24.29, primary Musculoskeletal Overexertion), `SEAL-07` (23.08, primary Cognitive Assembly Error), `ACTU-03` (21.80, primary Cognitive Assembly Error); Routine Ergonomic Monitoring for `SENS-05` (18.47), `GEAR-04` (14.29), `HYDR-06` (14.18).
2. Independence check across the step lattice: omitting Step 1 alone drops `PUMP-02` to 16.91 (Monitoring) and `VALV-01` to 15.50 (Monitoring) while pushing `GEAR-04` to 21.06 (false Redesign); omitting Step 2 alone drops `ACTU-03` to 17.86 (Monitoring); omitting Step 3 alone pushes `SENS-05` to 22.78 (false Redesign); omitting all three misclassifies 6 of 7 cells.
3. Stability check: all 2,856 Cartesian cross-specification combinations across the 45 named blind variants and all 6 component perturbations (+/-5%) produce 0 designation flips and 0 primary-channel flips; the thinnest golden threshold clearance is `SENS-05` at 1.53 from the 20.00 redesign line and the thinnest primary-channel lead on a redesigned cell is 4.84.
4. No competing estimate survives `LPA_Ergonomic_Safety_Standard_2027.pdf` and the three 2026 held-out checks (`F1` MSE 0.461, `F2` Brier MSE 0.0072, `F3` Brier MSE 0.0085; composite 1.00x against 5.20x to 20.94x across every shortcut route).

## Alternative Answers / Paths

Valid routes.
1. Structural MGF EIV-MLE (`V_S1_gh_eiv_mle`) for Step 1: `PUMP-02` MSD 15.65, `VALV-01` 15.46, `GEAR-04` 4.62; same 7-cell Redesign/Monitoring call and primary risk channels.
2. Nonlinear Rational SIMEX (`V_S1_simex_rat`, `B = 50` replications, fixed `seed = 20270517`) and 21 Cell-Year Grouped-Mean Wald FE-Poisson (`V_S1_cell_yr_wald`) for Step 1: `PUMP-02` MSD 15.10 / 15.44, `VALV-01` 14.89 / 15.24, `GEAR-04` 4.82 / 4.69; same 7-cell call and primary risk channels.
3. Pure badge-log exit hazard Kaplan-Meier attrition for Step 2 (`V_S2_badge_exit_km`): `ACTU-03` cognitive error 16.32, `SEAL-07` 12.01, `GEAR-04` 5.31; same 7-cell call and primary risk channels.
4. Combined badge-KM attrition and end-of-month discrete propagation (`V_S2_badge_km_eom`): `ACTU-03` cognitive error 16.04, `SEAL-07` 11.84; same 7-cell call and primary risk channels.
5. Left-truncated Gamma (`V_S3_lt_gamma_cyc`) and non-parametric Lynden-Bell left-truncated Kaplan-Meier (`V_S3_lt_km_cyc`) impact-cycle survival for Step 3: `SEAL-07` tooling vibration 6.86 / 7.07, `SENS-05` 4.61 / 4.74; same 7-cell call and primary risk channels.
6. Joint alternative estimators across all three steps (`V_J1_gh_km_gamma`): `PUMP-02` total 25.25, `VALV-01` 23.87, `SEAL-07` 22.78, `ACTU-03` 21.69, `SENS-05` 18.25; same 7-cell call and primary risk channels.

Tempting wrong approaches.
1. Naive shift-level FE-Poisson on primary wearable IMU telemetry + zero-attrition Dec-2026 roster aging + right-censored operating-hours Weibull MLE without pre-2024 CMMS left-truncation (`rigorous` route): puts `PUMP-02` at 16.60 (Monitoring), `VALV-01` 15.29 (Monitoring), `SEAL-07` 19.58 (Monitoring), `ACTU-03` 18.40 (Monitoring), `GEAR-04` 20.81 (false Redesign), and `SENS-05` 20.40 (false Redesign), misclassifying 6 of 7 cells; ruled out by 2026 held-out checks (`F1` MSE 6.442 vs 0.461, `F2` Brier MSE 0.0453 vs 0.0072, `F3` Brier MSE 0.0649 vs 0.0085, composite 9.30x).
2. Trailing 2026 EHS, QA, and tooling vibration rates carried flat into 2027 (`direct` route) or single-fact partial fixes (raw dual-strap averaging without EIV deconvolution puts `VALV-01` MSD at 7.07; impact-cycle Weibull omitting left-truncation puts `SENS-05` vibration at 6.44): trailing rates put `PUMP-02` at 16.77, `VALV-01` 13.58, `SEAL-07` 19.66, `ACTU-03` 17.89 below 20.00 while pushing `SENS-05` 25.25, `GEAR-04` 24.50, and `HYDR-06` 21.51 into false Redesign; ruled out by 2026 held-out checks (`F1` MSE 15.300, `F2` Brier MSE 0.0453, `F3` Brier MSE 0.1978, composite 20.94x).
