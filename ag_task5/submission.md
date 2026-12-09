## Tags

**Domain:** Human Factors & Ergonomics, safety incident and error analysis.
**Analytical objective:** Root-Cause Analysis.

## Final Recommendation

Designate SEAL-07, VALV-01, PUMP-02, and ACTU-03 for Mandatory Workstation Redesign in 2027, and retain SENS-05, GEAR-04, and HYDR-06 on Routine Ergonomic Monitoring. Relying on trailing safety averages, static single-shift load regressions, zero-attrition roster aging, or constant-hazard tool replacement models misclassifies cells undergoing compressed shift schedules, high workforce turnover, or aged pneumatic fleet wear-out.

## Supplementary Questions

### lpa_ergonomic_redesign_2027.xlsx

Seven linked sheets (`Executive_Summary`, `Cell_Designations_2027`, `S1_MSD_Fatigue_Carryover`, `S2_Cognitive_Attrition`, `S3_Tooling_Weibull`, `Falsification_2026`, `Sensitivity_Variants`) ordered descending by projected 2027 total ergonomic risk rate with live Excel formulas tying each cell's musculoskeletal overexertion rate, cognitive assembly error rate, hand-arm tooling incident rate, total risk rate, threshold margin, and designation; combined 2027 total risk rates and margins against the redesign threshold appear in Combine below and in `Executive_Summary` / `Cell_Designations_2027`, while the three numbered asks below report each independent step's figures separately.

1. Projected 2027 musculoskeletal overexertion rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
   a. SEAL-07 (High-Pressure Seal Press Cell): 4.25 events per 1,000 operator-hours (band 4.12 to 4.44).
   b. VALV-01 (Hydraulic Valve Block Cell): 13.10 events per 1,000 operator-hours (band 12.08 to 13.50).
   c. PUMP-02 (Axial Piston Pump Cell): 12.47 events per 1,000 operator-hours (band 11.51 to 12.85).
   d. ACTU-03 (Linear Actuator Assembly Cell): 2.51 events per 1,000 operator-hours (band 2.43 to 2.64).
   e. SENS-05 (Torque Sensor Harness Cell): 7.49 events per 1,000 operator-hours (band 7.23 to 7.93).
   f. GEAR-04 (Planetary Gearbox Cell): 5.87 events per 1,000 operator-hours (band 5.69 to 6.12).
   g. HYDR-06 (Manifold Sub-Assembly Cell): 3.46 events per 1,000 operator-hours (band 3.35 to 3.62).

2. Projected 2027 cognitive assembly error rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
   a. SEAL-07 (High-Pressure Seal Press Cell): 12.35 events per 1,000 operator-hours (band 11.74 to 12.73).
   b. VALV-01 (Hydraulic Valve Block Cell): 5.83 events per 1,000 operator-hours (band 5.65 to 6.17).
   c. PUMP-02 (Axial Piston Pump Cell): 5.45 events per 1,000 operator-hours (band 5.28 to 5.77).
   d. ACTU-03 (Linear Actuator Assembly Cell): 17.82 events per 1,000 operator-hours (band 17.23 to 18.36).
   e. SENS-05 (Torque Sensor Harness Cell): 5.02 events per 1,000 operator-hours (band 4.75 to 5.40).
   f. GEAR-04 (Planetary Gearbox Cell): 6.67 events per 1,000 operator-hours (band 6.25 to 7.05).
   g. HYDR-06 (Manifold Sub-Assembly Cell): 6.28 events per 1,000 operator-hours (band 5.98 to 6.58).

3. Projected 2027 hand-arm tooling incident rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
   a. SEAL-07 (High-Pressure Seal Press Cell): 6.44 events per 1,000 operator-hours (band 6.25 to 6.64).
   b. VALV-01 (Hydraulic Valve Block Cell): 3.26 events per 1,000 operator-hours (band 3.16 to 3.43).
   c. PUMP-02 (Axial Piston Pump Cell): 4.23 events per 1,000 operator-hours (band 4.09 to 4.40).
   d. ACTU-03 (Linear Actuator Assembly Cell): 1.76 events per 1,000 operator-hours (band 1.70 to 1.82).
   e. SENS-05 (Torque Sensor Harness Cell): 5.13 events per 1,000 operator-hours (band 4.97 to 6.23).
   f. GEAR-04 (Planetary Gearbox Cell): 4.05 events per 1,000 operator-hours (band 3.83 to 4.28).
   g. HYDR-06 (Manifold Sub-Assembly Cell): 4.75 events per 1,000 operator-hours (band 4.61 to 4.95).

## Step-by-Step

### Independent step 1: Projected 2027 musculoskeletal overexertion rates

1. Conformed `mes_work_order_executions_2024_2026.csv` (190 exact duplicate replay rows removed, 172,352 clean executions across 42 SKUs) and `badge_shift_attendance_log_2024_2026.csv` (215 exact duplicate replay rows removed, 118,853 clean operator-shifts), mapping Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, joining `part_sku_engineering_specs.csv` to compute each operator's exact daily lifted tonnage (`sum(units_assembled * part_mass_kg) / 1,000`), and matching all 6,062 logged musculoskeletal overexertion cases across all severity tiers in `ehs_ergonomic_incident_log_2024_2026.csv` per `LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.2(a).
2. Tracked each operator's chronological sequence of worked calendar dates to compute pre-shift residual biomechanical fatigue carryover `F_pre(t) = exp(-gap_days / tau) * (F_pre(t_prev) + w(t_prev))`, rejecting trailing 2026 EHS rates (`PUMP-02` 6.64, `VALV-01` 8.31, `GEAR-04` 10.83) and static single-shift tonnage Poisson GLMs (`PUMP-02` 8.57, `VALV-01` 9.20, `GEAR-04` 8.20) because multi-day cumulative fatigue across compressed shift blocks drives overexertion even when daily tonnage stays flat.
3. Profiled rest-day tissue recovery constant `tau = 2.80` calendar days and fitted non-negative additive Poisson MLE over 2024-2026 daily operator-shifts, recovering base rate 1.9795, linear daily mass slope 2.2877, and convex quadratic carryover slope 15.6981, validated out-of-time on 2026 cell-by-prior-5-day-load strata split at the median rolling 5-day lifted mass (0.8716 tonnes; MAE 0.44 vs 1.92 static-mass GLM and 1.64 trailing 2025).
4. Propagated the fitted carryover law across each cell's published 2027 working calendar (`2027_Crew_Shift_Calendar`, initialized via a one-year periodic steady-state burn-in of each cell's 2027 rotation) and daily SKU build tonnage (`2027_SKU_Production_Mix` joined to `part_sku_engineering_specs.csv`) in `production_schedule_and_staffing_2027.xlsx`, capturing `PUMP-02` compressing to `ROT_6_2`, `VALV-01` compressing to `ROT_3_1`, `SEAL-07` moving to `ROT_5_2`, and `GEAR-04` staggering to `ROT_2_2` (zero-fatigue Jan-1 initialization `V_S1_init_zero_2027`, additive linear-plus-quadratic carryover `V_S1_add_lin_quad`, canonical log-link `V_S1_log_lin_f` / `V_S1_log_lin_f_init0`, and 7-day distributed lags `V_S1_dist_lag_7d` / `V_S1_dlag7_log` all sit inside every band).
5. Result: 2027 musculoskeletal overexertion rate (events per 1,000 operator-hours) is `PUMP-02` 12.47 (band 11.51 to 12.85), `VALV-01` 13.10 (12.08 to 13.50), `SENS-05` 7.49 (7.23 to 7.93), `GEAR-04` 5.87 (5.69 to 6.12), `SEAL-07` 4.25 (4.12 to 4.44), `HYDR-06` 3.46 (3.35 to 3.62), and `ACTU-03` 2.51 (2.43 to 2.64).

### Independent step 2: Projected 2027 cognitive assembly error rates

1. Conformed `badge_shift_attendance_log_2024_2026.csv` (215 exact duplicate replay rows removed, 118,853 clean shifts) and mapped Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, then joined 425 cumulative certification records in `training_qualification_register_2026.csv` and 7,995 cognitive assembly defects in `qa_assembly_defect_log_2024_2026.csv`.
2. Estimated cell-specific annual operator attrition by maximum-likelihood survival of Dec-2026 active badge holders across certification vintages (integer calendar months from `cert_issue_date` to Dec 2026), recovering sharp cell turnover divergence (`ACTU-03` 62.47%, `SEAL-07` 36.60%, `GEAR-04` 17.62%, `PUMP-02` 7.13%, `VALV-01` 7.75%, `SENS-05` 9.96%, `HYDR-06` 5.22%; plant pooled 21.70%) rather than assuming zero or uniform plant turnover.
3. Reconstructed cumulative cell-shifts per operator from `cert_issue_date` through December 2026 (initializing pre-2024 certified operators from integer pre-2024 months times observed cell shift cadence and evaluating each month at mid-month cumulative shifts) and fitted an exponential learning curve by Poisson MLE on QA defects (`err_asym` 3.3928 veteran floor, `err_nov` 28.3793 novice excess, scale `tau` 158.67 shifts), validated out-of-time on 2026 held-out cell QA error rates (MAE 0.54 vs 2.20 zero-attrition aging and 1.86 trailing 2025).
4. Propagated each cell's Dec-2026 active tenure roster and 2027 planned seat target from `2027_Cell_Targets` (`production_schedule_and_staffing_2027.xlsx`, notably `ACTU-03` expanding from 26 to 50 seats and `SEAL-07` from 22 to 28 seats) across Jan-Dec 2027 using each cell's uniform calendar average shifts per month (`n_shifts_2027 / 12` from `2027_Crew_Shift_Calendar`) with start-of-month exit and novice replacement (pure badge-log exit Kaplan-Meier `V_S2_badge_exit_km`, product-limit monthly KM `V_S2_badge_km_35` / `V_S2_badge_km_35_eom`, exact-day continuous badge hazard `V_S2_badge_cont_eom`, end-of-month exit timing `V_S2_end_of_month_exit`, joint exact-plus-interval survival MLE `V_S2_joint_exact_eom` / `V_S2_joint_exact_day_cspline_eom`, and power/spline curves sit inside every band), rejecting zero-attrition aging (`ACTU-03` 13.55, `SEAL-07` 9.51) and trailing 2026 QA rates (`ACTU-03` 15.60, `HYDR-06` 11.36).
5. Result: 2027 cognitive assembly error rate (events per 1,000 operator-hours) is `ACTU-03` 17.82 (band 17.23 to 18.36), `SEAL-07` 12.35 (11.74 to 12.73), `GEAR-04` 6.67 (6.25 to 7.05), `PUMP-02` 5.45 (5.28 to 5.77), `VALV-01` 5.83 (5.65 to 6.17), `HYDR-06` 6.28 (5.98 to 6.58), and `SENS-05` 5.02 (4.75 to 5.40).

### Independent step 3: Projected 2027 hand-arm tooling incident rates

1. Conformed 252 monthly exposure rows in `cell_tooling_exposure_2024_2026.csv` (reconciling 1.0000 to badge shift hours) and 5,935 events in `tool_vibration_incident_log_2024_2026.csv` (mapping Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`), measuring empirical pooled incident hazards of 10.05 per 1,000 legacy pneumatic hours and 1.20 per 1,000 zero-reaction DC nutrunner hours (Empirical Bayes shrinkage `V_S3_eb_cell_rates` and cell-fixed-effect Poisson GLM `V_S3_cell_fe_poisson` sit inside every band).
2. Combined 75 completed wear-out removals in `tool_overhaul_and_failure_log_2022_2026.csv` (failure events) with 256 right-censored active legacy pneumatic wrenches on `2026-12-31` in `cell_tool_fleet_register_2026.csv`, fitting right-censored Weibull wear-out MLE (`k = 3.920` steep wear-out shape, `eta = 3424.7` cumulative operating hours; ignoring right-censored survivors collapses the fit to uncensored `k = 2.849`, `eta = 2705.1` hours).
3. Validated the survival law out-of-time on 2026 fleet removal fractions across four cumulative-age quartiles of the 192 legacy pneumatic tools active on `2025-12-31` (RMSE 0.094 vs 0.119 constant-hazard exponential, 0.197 uncensored Weibull, and 0.240 zero-removal trailing baseline).
4. Filtered `capital_ergonomics_plan_2027.xlsx` strictly to `APPROVED_2027` (3 superseded `DRAFT_2026` immediate-scrap rows dropped) under the plant-wide `REPLACE_ON_REMOVAL` policy and integrated each active legacy wrench's conditional survival `S(u_0 + u) / S(u_0)` across its planned 2027 station duty hours (`SENS-05` aged fleet at 3150 h duty converts rapidly to 44.45% legacy share; `SEAL-07` fresher fleet at 1850 h duty retains 59.27% legacy share; right-censored Gamma, Log-Normal, Log-Logistic, Kaplan-Meier, Nelson-Aalen, and piecewise-exponential curves sit inside every band).
5. Result: 2027 hand-arm tooling incident rate (events per 1,000 operator-hours) is `SEAL-07` 6.44 (band 6.25 to 6.64), `SENS-05` 5.13 (4.97 to 6.23), `HYDR-06` 4.75 (4.61 to 4.95), `PUMP-02` 4.23 (4.09 to 4.40), `GEAR-04` 4.05 (3.83 to 4.28), `VALV-01` 3.26 (3.16 to 3.43), and `ACTU-03` 1.76 (1.70 to 1.82).

### Combine

1. Summed unrounded step rates before 2-decimal display rounding under `LPA_Ergonomic_Safety_Standard_2027.pdf` (`Total = MSD Overexertion + Cognitive Error + Hand-Arm Tooling`, Mandatory Workstation Redesign iff `>= 20.00` per 1,000 planned 2027 operator-hours, total 448,480 planned hours across 7 cells): Mandatory Workstation Redesign for `SEAL-07` (23.05), `VALV-01` (22.20), `PUMP-02` (22.15), `ACTU-03` (22.09); Routine Ergonomic Monitoring for `SENS-05` (17.65), `GEAR-04` (16.60), `HYDR-06` (14.49).
2. Independence check across the step lattice: omitting Step 1 alone drops `PUMP-02` to 18.25 (Monitoring) and `VALV-01` to 18.30 (Monitoring); omitting Step 2 alone drops `ACTU-03` to 17.82 (Monitoring); omitting Step 3 alone pushes `SENS-05` to 21.11 (false Redesign); omitting all three misses the open cells across all three channels.
3. Stability check: all 2,550 Cartesian cross-specification combinations across the 43 named blind variants and all 6 component perturbations (+/-5%) produce 0 designation flips; the thinnest boundary clearance is `ACTU-03` at 2.09 from the 20.00 redesign line.
4. No competing estimate survives `LPA_Ergonomic_Safety_Standard_2027.pdf` and the three 2026 held-out checks (`F1` MAE 0.44, `F2` MAE 0.54, `F3` RMSE 0.094; composite 1.00x against 3.24x to 9.13x across every shortcut route).

## Alternative Answers / Paths

Valid routes.
1. Unconstrained 7-day calendar-lag quadratic distributed lag for Step 1 (`V_S1_dist_lag_7d`): `PUMP-02` MSD 12.18, `VALV-01` 12.98, `GEAR-04` 5.85; same 7-cell Redesign/Monitoring call.
2. Zero-fatigue Jan-1 2027 boundary initialization for Step 1 (`V_S1_init_zero_2027`): `PUMP-02` MSD 12.41, `VALV-01` 13.07, `GEAR-04` 5.87; same 7-cell Redesign/Monitoring call.
3. Pure badge-log exit hazard Kaplan-Meier attrition for Step 2 (`V_S2_badge_exit_km`): `ACTU-03` cognitive error 17.81, `SEAL-07` 12.11, `GEAR-04` 7.01; same 7-cell Redesign/Monitoring call.
4. Combined badge-KM attrition and end-of-month discrete propagation (`V_S2_badge_km_eom`): `ACTU-03` cognitive error 17.54, `SEAL-07` 11.86; same 7-cell Redesign/Monitoring call.
5. Right-censored Gamma survival (`V_S3_gamma_surv`) and non-parametric Kaplan-Meier survival (`V_S3_kaplan_meier`) for Step 3: `SEAL-07` tooling vibration 6.41 / 6.56, `SENS-05` 5.76 / 5.05; same 7-cell Redesign/Monitoring call.
6. Joint alternative estimators across all three steps (`V_J1_dlag_km_gamma`): `SEAL-07` total 22.75, `PUMP-02` 21.91, `VALV-01` 22.22, `ACTU-03` 22.10, `SENS-05` 18.69; same 7-cell Redesign/Monitoring call.

Tempting wrong approaches.
1. Static single-shift tonnage GLM + zero-attrition Dec-2026 roster aging + constant-hazard exponential tool replacement: puts `PUMP-02` at 18.30 (Monitoring), `VALV-01` 18.26 (Monitoring), `ACTU-03` 17.92 (Monitoring), and `SENS-05` 19.79, missing the open Redesign cells; ruled out by 2026 held-out checks (`F1` MAE 1.92 vs 0.44, `F2` MAE 2.20 vs 0.54, `F3` RMSE 0.119 vs 0.094, composite 3.24x).
2. Trailing 2026 EHS, QA, and tooling vibration rates carried flat into 2027: puts `PUMP-02` at 17.64 (Monitoring), `VALV-01` 17.67 (Monitoring), `ACTU-03` 19.76 (Monitoring), `GEAR-04` 23.92 (Redesign), and `SENS-05` 22.98 (Redesign), misclassifying the majority of cells; ruled out by 2026 held-out checks (`F1` MAE 1.64, `F2` MAE 1.86, `F3` RMSE 0.240, composite 3.25x).
