## Tags

**Domain:** Human Factors & Ergonomics, safety incident and error analysis.
**Analytical objective:** Root-Cause Analysis.

## Final Recommendation

Designate PUMP-02, VALV-01, SENS-05, and ACTU-03 for Mandatory Workstation Redesign in 2027 (with Musculoskeletal Overexertion as the primary risk channel on PUMP-02 and VALV-01, Hand-Arm Tooling on SENS-05, and Cognitive Assembly Error on ACTU-03), and retain SEAL-07, HYDR-06, and GEAR-04 on Routine Ergonomic Monitoring. Relying on trailing safety averages, raw EHS or naive union injury counts without capture-recapture, zero-attrition roster aging, or raw accelerometer averages and linear tool-hours regressions misclassifies cells undergoing heavy-housing mix shifts, high operator turnover, or deferred-overhaul campaign vibration surges.

## Supplementary Questions

### lpa_ergonomic_redesign_2027.xlsx

Seven linked sheets (`Executive_Summary`, `Cell_Designations_2027`, `S1_MSD_Capture_Recap`, `S2_Cognitive_Attrition`, `S3_Tooling_A8_Tail`, `Falsification_2026`, `Sensitivity_Variants`) ordered descending by projected 2027 total ergonomic risk rate with live Excel formulas tying each cell's musculoskeletal overexertion rate, cognitive assembly error rate, hand-arm tooling incident rate, total risk rate, threshold margin, designation, and primary risk channel; combined 2027 total risk rates, margins against the redesign threshold, and primary channels appear in Combine below and in `Executive_Summary` / `Cell_Designations_2027`, while the three numbered asks below report each independent step's figures separately.

1. Projected 2027 musculoskeletal overexertion rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
   a. PUMP-02 (Axial Piston Pump Cell): 18.44 events per 1,000 operator-hours (band 17.35 to 20.99).
   b. VALV-01 (Hydraulic Valve Block Cell): 16.77 events per 1,000 operator-hours (band 16.26 to 18.91).
   c. SENS-05 (Torque Sensor Harness Cell): 5.19 events per 1,000 operator-hours (band 4.85 to 5.35).
   d. ACTU-03 (Linear Actuator Assembly Cell): 3.67 events per 1,000 operator-hours (band 3.29 to 3.79).
   e. SEAL-07 (High-Pressure Seal Press Cell): 5.66 events per 1,000 operator-hours (band 5.48 to 5.88).
   f. HYDR-06 (Manifold Sub-Assembly Cell): 5.59 events per 1,000 operator-hours (band 5.18 to 5.80).
   g. GEAR-04 (Planetary Gearbox Cell): 4.25 events per 1,000 operator-hours (band 3.53 to 4.78).

2. Projected 2027 cognitive assembly error rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
   a. PUMP-02 (Axial Piston Pump Cell): 6.10 events per 1,000 operator-hours (band 5.81 to 6.29).
   b. VALV-01 (Hydraulic Valve Block Cell): 5.63 events per 1,000 operator-hours (band 5.41 to 5.80).
   c. SENS-05 (Torque Sensor Harness Cell): 4.58 events per 1,000 operator-hours (band 4.37 to 4.83).
   d. ACTU-03 (Linear Actuator Assembly Cell): 15.50 events per 1,000 operator-hours (band 14.65 to 15.97).
   e. SEAL-07 (High-Pressure Seal Press Cell): 9.57 events per 1,000 operator-hours (band 9.08 to 10.47).
   f. HYDR-06 (Manifold Sub-Assembly Cell): 6.59 events per 1,000 operator-hours (band 6.17 to 6.79).
   g. GEAR-04 (Planetary Gearbox Cell): 5.73 events per 1,000 operator-hours (band 5.49 to 5.92).

3. Projected 2027 hand-arm tooling incident rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
   a. PUMP-02 (Axial Piston Pump Cell): 2.30 events per 1,000 operator-hours (band 2.23 to 2.38).
   b. VALV-01 (Hydraulic Valve Block Cell): 2.30 events per 1,000 operator-hours (band 2.23 to 2.37).
   c. SENS-05 (Torque Sensor Harness Cell): 13.74 events per 1,000 operator-hours (band 13.32 to 14.33).
   d. ACTU-03 (Linear Actuator Assembly Cell): 2.29 events per 1,000 operator-hours (band 2.21 to 2.36).
   e. SEAL-07 (High-Pressure Seal Press Cell): 2.72 events per 1,000 operator-hours (band 2.64 to 2.99).
   f. HYDR-06 (Manifold Sub-Assembly Cell): 2.86 events per 1,000 operator-hours (band 2.77 to 3.29).
   g. GEAR-04 (Planetary Gearbox Cell): 2.39 events per 1,000 operator-hours (band 2.31 to 2.65).

## Step-by-Step

### Independent step 1: Projected 2027 musculoskeletal overexertion rates

1. Conformed `mes_batch_run_log_2024_2026.csv` (195 exact duplicate replay rows removed, 107,016 clean batch runs reconciling 1.0000 to badge shift hours), mapped Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, joined `ehs_officer_roster_2024_2026.csv` (1,092 cell-weeks across 12 officers) and `plant_safety_calendar_2024_2026.csv` (12 quarterly safety-KPI lock dates), and linked all 5,345 shift intake rows in `ehs_ergonomic_incident_log_2024_2026.csv` by exact `(cell_id, operator_id, incident_date == onset_date)` to the 4,404 acute musculoskeletal triage visits (`reason_code = ERGONOMIC_MUSCULOSKELETAL`, `visit_type = INITIAL_ACUTE`; dropping 1,921 follow-up rehab rows and 1,850 non-MSD clinic rows) in `occupational_clinic_referrals_2024_2026.csv` per `LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.2(a).
2. Diagnosed doubly-confounded first-aid EHS intake under-reporting across quarter-end safety-KPI lock windows and unlabelled intake officers inversely rotated across heavy-housing cells and audit weeks: 1D raw EHS incidence appears nearly flat across lock bands (4.88 in 0-7d lock weeks vs 4.96 in 22+d weeks) because heavy-housing batch shares spike in quarter-end crunch weeks, attenuating raw EHS cell-FE Poisson heavy-housing elasticity to `beta_naive = 0.710` and naive deduplicated `EHS U Clinic` union elasticity to `beta_union = 1.176` (which still omits first-aid cases missed by both systems).
3. Fitted joint dual-system capture-recapture MLE across `(officer_id, lock_band)` for first-aid capture and constant capture for severe tiers (`p_cl_fa = 0.441`, `p_ehs_sev = 0.953`, `p_cl_sev = 0.880`, lock-week multiplier `0.258` in 0-7d and `0.552` in 8-21d, strict vs standard officer mean base capture `0.362` vs `0.922`), recovering the true heavy-housing log-rate elasticity `beta_H = 1.586` (corroborated by separate union-offset MLE, Chapman small-sample CR, logistic-link CR, linear days-to-lock CR, 2-cluster officer CR, clinic-anchored Poisson, EHS-offset Poisson, Horvitz-Thompson cell-week Poisson, recent 2025-2026 CR, and severe-tier invariance scaling `beta_sev = 1.784`), and validated out-of-time on 2026 held-out cell x lock-band clinic-anchored MSD rates (`F1` MSE 1.707 / MAE 0.821 vs 5.340 naive union, 14.368 raw EHS Poisson, and 18.308 trailing).
4. Evaluated each cell's fitted de-biased incidence model at its approved 2027 heavy-housing production share from `2027_Cell_Targets` in `production_schedule_and_staffing_2027.xlsx` (`PUMP-02` 0.90, `VALV-01` 0.84, `SEAL-07` 0.28, `SENS-05` 0.22, `HYDR-06` 0.22, `ACTU-03` 0.16, `GEAR-04` 0.08), rejecting raw EHS Poisson (`PUMP-02` 5.53, `VALV-01` 8.75, `GEAR-04` 6.21), naive union (`PUMP-02` 10.53, `VALV-01` 12.25), and trailing 2026 EHS (`PUMP-02` 3.57, `GEAR-04` 10.43).
5. Result: 2027 musculoskeletal overexertion rate (events per 1,000 operator-hours) is `PUMP-02` 18.44 (band 17.35 to 20.99), `VALV-01` 16.77 (16.26 to 18.91), `SEAL-07` 5.66 (5.48 to 5.88), `HYDR-06` 5.59 (5.18 to 5.80), `SENS-05` 5.19 (4.85 to 5.35), `GEAR-04` 4.25 (3.53 to 4.78), and `ACTU-03` 3.67 (3.29 to 3.79).

### Independent step 2: Projected 2027 cognitive assembly error rates

1. Conformed `badge_shift_attendance_log_2024_2026.csv` (215 exact duplicate replay rows removed, 133,295 clean shifts) and mapped Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, then joined 374 cumulative certification records in `training_qualification_register_2026.csv` and 7,286 cognitive assembly defects in `qa_assembly_defect_log_2024_2026.csv`.
2. Estimated cell-specific annual operator attrition by maximum-likelihood survival of Dec-2026 active badge holders across certification vintages (integer calendar months from `cert_issue_date` to Dec 2026), recovering sharp cell turnover divergence (`ACTU-03` 48.02%, `SEAL-07` 28.51%, `GEAR-04` 11.10%, `PUMP-02` 11.87%, `VALV-01` 7.71%, `SENS-05` 6.22%, `HYDR-06` 6.47%; plant pooled 17.47%) rather than assuming zero or uniform plant turnover.
3. Reconstructed cumulative cell-shifts per operator from `cert_issue_date` through December 2026 (initializing pre-2024 certified operators from integer pre-2024 months times observed cell shift cadence and evaluating each month at mid-month cumulative shifts) and fitted an exponential learning curve by Poisson MLE on QA defects (`err_asym` 3.4986 veteran floor, `err_nov` 27.6773 novice excess, scale `tau` 151.47 shifts), validated out-of-time on 2026 held-out badge-roster exit fractions (`F2` Brier MSE 0.0026 / MAE 0.041 vs 0.0606 zero-attrition and 0.0264 pooled flat attrition).
4. Propagated each cell's Dec-2026 active tenure roster and 2027 planned seat target from `2027_Cell_Targets` (`production_schedule_and_staffing_2027.xlsx`, notably `ACTU-03` expanding from 26 to 52 seats and `SEAL-07` from 22 to 25 seats) across Jan-Dec 2027 using each cell's planned monthly shift cadence (`planned_hours_2027 / (8 * planned_seats_2027 * 12)`) with start-of-month exit and novice replacement (all 17 blind S2 attrition and learning-curve variants sit inside every band), rejecting zero-attrition aging (`ACTU-03` 12.36, `SEAL-07` 7.32) and trailing 2026 QA rates (`ACTU-03` 10.79, `HYDR-06` 11.68).
5. Result: 2027 cognitive assembly error rate (events per 1,000 operator-hours) is `ACTU-03` 15.50 (band 14.65 to 15.97), `SEAL-07` 9.57 (9.08 to 10.47), `HYDR-06` 6.59 (6.17 to 6.79), `PUMP-02` 6.10 (5.81 to 6.29), `GEAR-04` 5.73 (5.49 to 5.92), `VALV-01` 5.63 (5.41 to 5.80), and `SENS-05` 4.58 (4.37 to 4.83).

### Independent step 3: Projected 2027 hand-arm tooling incident rates

1. Conformed `tool_maintenance_work_orders_2024_2026.csv` (3,412 `PREVENTIVE_OVERHAUL` records and 1,989 non-resetting routine lubrication/trigger-switch checks), `tool_vibration_spot_checks_2024_2026.csv` (2,940 handheld triaxial accelerometer checks), `mes_batch_run_log_2024_2026.csv` weekly pneumatic trigger hours per 8-hour shift, and `tool_vibration_incident_log_2024_2026.csv` (4,935 incidents; Q1-2024 legacy cell codes mapped via `cell_code_crosswalk.csv`).
2. Linked every handheld spot-check on `(tool_id, check_date)` to its most recent prior `PREVENTIVE_OVERHAUL`, uncovering severe post-overhaul sampling bias (71.9% of spot-checks occur within 18 days after an overhaul, making raw cell spot-check averages sit flat across 2.96 to 3.38 m/s^2) and recovering a tight nonlinear bearing-wear curve `a_hv(u) = 2.859 + 5.750 * (u / 180)^1.869` (`R^2 = 0.8900`, whereas falsely resetting wear on routine lubrication/switch checks drops `R^2` to 0.4700).
3. Reconstructed historical weekly tool age `u` and trigger hours `T` across 2024-2026 and fitted a convex daily vibration dose-response curve on `A(8) = a_hv(u) * sqrt(T / 8)` by Poisson MLE on weekly vibration incidents (`r_base = 2.285`, `k_dose = 5.087`, free-estimated threshold `a8_thresh = 2.464` m/s^2, exponent `p_dose = 1.687`), corroborated across quadratic/cubic/binned wear curves, quadratic-hinge, smooth softplus, natural spline, 16-bin empirical `A(8)` hazard, statutory `2.50 m/s^2` hinge, daily integration, and 2025-2026 fits, and validated out-of-time on 2026 held-out cell-month vibration rates (`F3` MSE 0.569 / RMSE 0.755 vs 8.954 mean-A(8) plug-in, 14.264 linear tool-hours, and 38.135 trailing).
4. Filtered `capital_ergonomics_plan_2027.xlsx` strictly to `APPROVED_2027` (3 superseded `DRAFT_2026` plans / 156 weekly rows dropped) and integrated the fitted wear and convex `A(8)` dose-response curve week by week across all 52 approved 2027 weeks: `SENS-05` maintains flat mean trigger exposure (3.20 h/shift) yet defers overhauls to 175 days across consolidated 5.15 h/shift campaigns (peaking at `A(8) = 6.84` m/s^2 across 21 weeks above threshold), while `HYDR-06` shortens its overhaul cycle to 112 days (cutting vibration from 14.24 trailing to 2.86); linear tool-hours (`SENS-05` 2.97, `HYDR-06` 5.98) and mean-A(8) plug-in (`SENS-05` 3.89, `HYDR-06` 2.29) miss both shifts.
5. Result: 2027 hand-arm tooling incident rate (events per 1,000 operator-hours) is `SENS-05` 13.74 (band 13.32 to 14.33), `HYDR-06` 2.86 (2.77 to 3.29), `SEAL-07` 2.72 (2.64 to 2.99), `GEAR-04` 2.39 (2.31 to 2.65), `PUMP-02` 2.30 (2.23 to 2.38), `VALV-01` 2.30 (2.23 to 2.37), and `ACTU-03` 2.29 (2.21 to 2.36).

### Combine

1. Summed unrounded step rates before 2-decimal display rounding under `LPA_Ergonomic_Safety_Standard_2027.pdf` (`Total = MSD Overexertion + Cognitive Error + Hand-Arm Tooling`, Mandatory Workstation Redesign iff `>= 20.00` per 1,000 planned 2027 operator-hours, total 451,200 planned hours across 7 cells) and identified the single highest stream on each redesigned cell: Mandatory Workstation Redesign for `PUMP-02` (26.84, primary Musculoskeletal Overexertion), `VALV-01` (24.70, primary Musculoskeletal Overexertion), `SENS-05` (23.51, primary Hand-Arm Tooling), `ACTU-03` (21.45, primary Cognitive Assembly Error); Routine Ergonomic Monitoring for `SEAL-07` (17.95), `HYDR-06` (15.04), `GEAR-04` (12.37).
2. Independence check across the step lattice: omitting Step 1 alone drops `PUMP-02` to 13.94 (Monitoring) and `VALV-01` to 16.67 (Monitoring); omitting Step 2 alone drops `ACTU-03` to 18.31 (Monitoring); omitting Step 3 alone drops `SENS-05` to 12.74 (Monitoring); omitting all three misses all 4 Redesign cells (`PUMP-02` 13.20, `VALV-01` 16.11, `SENS-05` 10.58, `ACTU-03` 16.02).
3. Stability check: all 2,057 Cartesian cross-specification combinations across the 41 named blind variants and all 6 component perturbations (+/-5%) produce 0 designation flips and 0 primary-channel flips; the thinnest golden threshold clearance is `ACTU-03` at 1.45 from the 20.00 redesign line and the thinnest primary-channel lead on a redesigned cell is 8.55.
4. No competing estimate survives `LPA_Ergonomic_Safety_Standard_2027.pdf` and the three 2026 held-out checks (`F1` MSE 1.707, `F2` Brier MSE 0.0026, `F3` MSE 0.569; composite 1.00x against 9.63x to 33.58x across every shortcut route).

## Alternative Answers / Paths

Valid routes.
1. Separate first-aid and severe dual-system union-offset MLE (`V_S1_sep_union`) and Clinic-anchored Poisson incidence scaling (`V_S1_clinic_anchored`) for Step 1: `PUMP-02` MSD 18.21 / 17.35, `VALV-01` 16.60 / 16.35, `GEAR-04` 4.35 / 4.77; same 7-cell Redesign/Monitoring call and primary risk channels.
2. Severe-tier invariance scaling calibrated on low-suppression weeks (`V_S1_sev_invariance`) for Step 1: `PUMP-02` MSD 20.98, `VALV-01` 18.91, `GEAR-04` 3.54; same 7-cell call and primary risk channels.
3. Pure badge-log exit hazard Kaplan-Meier attrition for Step 2 (`V_S2_badge_exit_km`): `ACTU-03` cognitive error 15.54, `SEAL-07` 9.65, `GEAR-04` 5.80; same 7-cell call and primary risk channels.
4. Combined badge-KM attrition and end-of-month discrete propagation (`V_S2_badge_km_eom`): `ACTU-03` cognitive error 15.32, `SEAL-07` 9.41; same 7-cell call and primary risk channels.
5. Quadratic bearing wear (`V_S3_quad_wear`), natural piecewise-quadratic `A(8)` spline (`V_S3_a8_spline`), and 16-bin empirical `A(8)` hazard (`V_S3_binned_a8`) for Step 3: `SENS-05` tooling vibration 13.74 / 13.74 / 14.33, `HYDR-06` 2.87 / 2.78 / 3.29; same 7-cell call and primary risk channels.
6. Joint alternative estimators across all three steps (`V_J1_chap_km_quad`): `PUMP-02` total 26.55, `VALV-01` 24.57, `SENS-05` 23.32, `ACTU-03` 21.27, `SEAL-07` 17.80; same 7-cell call and primary risk channels.

Tempting wrong approaches.
1. Raw EHS Cell-FE Poisson + zero-attrition Dec-2026 roster aging + linear tool-hours Poisson on raw spot-check cell averages (`rigorous` route): puts `PUMP-02` at 13.20 (Monitoring), `VALV-01` 16.11 (Monitoring), `SENS-05` 10.58 (Monitoring), and `ACTU-03` 16.02 (Monitoring), missing all 4 Redesign cells; ruled out by 2026 held-out checks (`F1` MSE 14.368 vs 1.707, `F2` Brier MSE 0.0606 vs 0.0026, `F3` MSE 14.264 vs 0.569, composite 18.83x).
2. Trailing 2026 EHS, QA, and tooling vibration rates carried flat into 2027 (`direct` route) or single-fact partial fixes (naive deduplicated `EHS U Clinic` union without capture-recapture puts `PUMP-02` MSD at 10.53 and `VALV-01` at 12.25; plugging annual means into `A(8)` puts `SENS-05` vibration at 3.89): trailing rates drop all 4 Redesign cells below 20.00 (`PUMP-02` 10.28, `VALV-01` 13.42, `SENS-05` 10.10, `ACTU-03` 15.63) while flagging `HYDR-06` (29.72) for false Redesign; ruled out by 2026 held-out checks (`F1` MSE 18.308, `F2` Brier MSE 0.0606, `F3` MSE 38.135, composite 33.58x).
