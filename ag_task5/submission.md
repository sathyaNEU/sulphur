## Tags

**Domain:** Human Factors & Ergonomics, safety incident and error analysis.
**Analytical objective:** Root-Cause Analysis.

## Final Recommendation

Designate PUMP-02, VALV-01, SEAL-07, and ACTU-03 for Mandatory Workstation Redesign in 2027, and retain SENS-05, GEAR-04, and HYDR-06 on Routine Ergonomic Monitoring. Relying on trailing safety summaries, part-mass regressions, zero-attrition roster projections, or scheduled tooling commissioning dates omits all four redesign cells and misallocates capital onto cells already clearing standard tolerances.

## Supplementary Questions

### lpa_ergonomic_redesign_2027.xlsx

Seven linked sheets (`Executive_Summary`, `Cell_Designations_2027`, `S1_MSD_Overhead_Torque`, `S2_Cognitive_Attrition`, `S3_Tooling_Slippage`, `Falsification_2026`, `Sensitivity_Variants`) ordered descending by projected 2027 total ergonomic risk rate with live Excel formulas tying each cell's musculoskeletal overexertion rate, cognitive assembly error rate, hand-arm tooling incident rate, total risk rate, threshold margin, and designation; combined 2027 total risk rates and margins against the redesign threshold appear in Combine below and in `Executive_Summary` / `Cell_Designations_2027`, while the three numbered asks below report each independent step's figures separately.

1. Projected 2027 musculoskeletal overexertion rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
   a. PUMP-02 (Axial Piston Pump Cell): 13.70 events per 1,000 operator-hours (band 13.13 to 14.11).
   b. VALV-01 (Hydraulic Valve Block Cell): 12.31 events per 1,000 operator-hours (band 11.78 to 12.69).
   c. SEAL-07 (High-Pressure Seal Press Cell): 6.48 events per 1,000 operator-hours (band 6.28 to 6.68).
   d. ACTU-03 (Linear Actuator Assembly Cell): 3.72 events per 1,000 operator-hours (band 3.47 to 3.87).
   e. GEAR-04 (Planetary Gearbox Cell): 7.53 events per 1,000 operator-hours (band 7.30 to 7.80).
   f. SENS-05 (Torque Sensor Harness Cell): 6.76 events per 1,000 operator-hours (band 6.55 to 7.16).
   g. HYDR-06 (Manifold Sub-Assembly Cell): 6.60 events per 1,000 operator-hours (band 6.40 to 6.80).

2. Projected 2027 cognitive assembly error rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
   a. PUMP-02 (Axial Piston Pump Cell): 5.47 events per 1,000 operator-hours (band 5.26 to 5.64).
   b. VALV-01 (Hydraulic Valve Block Cell): 5.58 events per 1,000 operator-hours (band 5.31 to 5.96).
   c. SEAL-07 (High-Pressure Seal Press Cell): 7.11 events per 1,000 operator-hours (band 6.65 to 7.32).
   d. ACTU-03 (Linear Actuator Assembly Cell): 14.17 events per 1,000 operator-hours (band 13.74 to 14.60).
   e. GEAR-04 (Planetary Gearbox Cell): 6.64 events per 1,000 operator-hours (band 6.33 to 6.84).
   f. SENS-05 (Torque Sensor Harness Cell): 9.12 events per 1,000 operator-hours (band 8.65 to 9.39).
   g. HYDR-06 (Manifold Sub-Assembly Cell): 5.46 events per 1,000 operator-hours (band 5.26 to 5.68).

3. Projected 2027 hand-arm tooling incident rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
   a. PUMP-02 (Axial Piston Pump Cell): 4.55 events per 1,000 operator-hours (band 4.36 to 4.73).
   b. VALV-01 (Hydraulic Valve Block Cell): 4.78 events per 1,000 operator-hours (band 4.04 to 4.93).
   c. SEAL-07 (High-Pressure Seal Press Cell): 8.04 events per 1,000 operator-hours (band 7.70 to 8.28).
   d. ACTU-03 (Linear Actuator Assembly Cell): 3.26 events per 1,000 operator-hours (band 3.04 to 3.36).
   e. GEAR-04 (Planetary Gearbox Cell): 4.09 events per 1,000 operator-hours (band 3.58 to 4.22).
   f. SENS-05 (Torque Sensor Harness Cell): 2.35 events per 1,000 operator-hours (band 2.25 to 2.60).
   g. HYDR-06 (Manifold Sub-Assembly Cell): 5.46 events per 1,000 operator-hours (band 5.23 to 5.76).

## Step-by-Step

### Independent step 1: Projected 2027 musculoskeletal overexertion rates

1. Conformed `mes_work_order_executions_2024_2026.csv` after removing 190 exact duplicate replay rows (140,975 clean executions across 42 SKUs and 340 active 2024-2026 operators) and mapping Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, then linked each execution to `part_sku_engineering_specs.csv`, `operator_anthropometry_roster_2026.csv` (458 total operators on file including pre-2024 exits and 2027 scheduled hires), and all 6,615 logged musculoskeletal overexertion cases across all severity tiers (`FIRST_AID_MODIFIED`, `MEDICAL_TREATMENT`, `RESTRICTED_DUTY`) in `ehs_ergonomic_incident_log_2024_2026.csv` per `LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.2(a).
2. Computed individual operator-to-SKU overhead clearance (`max(0, effective_mount_height_cm - shoulder_height_cm)`) and convex biomechanical overhead lift torque (`(overhang_cm / 10)^2 * part_mass_kg * (reach_depth_cm / 35) * (units_per_hour / 4)`) alongside neutral lifting load (`part_mass_kg * units_per_hour / 20`), using observed work-order cadence (`units_assembled / order_hours`, and `planned_units / planned_hours` in 2027), rejecting trailing 2026 EHS rates (`VALV-01` 3.88, `PUMP-02` 3.91, `GEAR-04` 14.73) and part-mass-only Poisson GLMs (`VALV-01` 6.76, `PUMP-02` 6.98, `GEAR-04` 8.63) because individual overhead pairing and 2027 workstation fixture elevations drive strain.
3. Fitted non-negative additive Poisson MLE over 2024-2026 operator-month exposures, recovering base rate 2.4756, neutral mass-load slope 1.0972, and convex overhead torque slope 0.1822 (daily operator-day Poisson MLE `V_S1_daily_id_poisson` matches within 0.08 on every cell), validated out-of-time on 2026 cell-by-stature-group MSD rates split at the roster median shoulder height (`shoulder_height_cm > 143.8` cm; MAE 0.65 vs 1.94 mass-only and 1.72 trailing 2026).
4. Applied the fitted hazard to every 2027 `(cell_id, operator_id, part_sku)` allocation in `2027_Work_Allocations` incorporating the `2027_Cell_Fixtures` height offsets (`VALV-01` +8.0 cm, `GEAR-04` -11.0 cm) inside `production_schedule_and_staffing_2027.xlsx`.
5. Result: 2027 musculoskeletal overexertion rate (events per 1,000 operator-hours) is `PUMP-02` 13.70 (band 13.13 to 14.11), `VALV-01` 12.31 (11.78 to 12.69), `GEAR-04` 7.53 (7.30 to 7.80), `SENS-05` 6.76 (6.55 to 7.16), `HYDR-06` 6.60 (6.40 to 6.80), `SEAL-07` 6.48 (6.28 to 6.68), and `ACTU-03` 3.72 (3.47 to 3.87).

### Independent step 2: Projected 2027 cognitive assembly error rates

1. Deduplicated `badge_shift_attendance_log_2024_2026.csv` (215 exact duplicate replay rows removed, 127,147 clean shifts averaging 18.37 shifts per operator-month) and mapped Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, then joined 437 cumulative certification records in `training_qualification_register_2026.csv` and 7,349 cognitive assembly defects in `qa_assembly_defect_log_2024_2026.csv`.
2. Estimated cell-specific annual operator attrition by maximum-likelihood survival of Dec-2026 active badge holders across certification vintages (integer calendar months from `cert_issue_date` to Dec 2026), recovering sharp cell turnover divergence (`ACTU-03` 50.13%, `SENS-05` 34.27%, `SEAL-07` 25.45%, `GEAR-04` 13.78%, `PUMP-02` 8.90%, `VALV-01` 6.46%, `HYDR-06` 2.08%; plant pooled 21.28%) rather than assuming zero or uniform plant turnover.
3. Reconstructed cumulative cell-shifts per operator from `cert_issue_date` through December 2026 (initializing pre-2024 certified operators at integer calendar months prior to Jan 2024 times 18.37 shifts/month, evaluating every monthly observation at mid-month cumulative shifts `cum_shifts_start + 0.5 * month_shifts`, equivalent to `cum_shifts_end - 0.5 * month_shifts`) and fitted an exponential learning curve by Poisson MLE on QA defects (`err_asym` 3.3120 veteran floor, `err_nov` 25.7451 novice excess, scale `tau` 149.39 shifts), validated out-of-time on 2026 held-out cell QA error rates (MAE 0.37 vs 1.80 zero-attrition aging and 1.83 trailing 2025/2026).
4. Propagated each cell's Dec-2026 active tenure roster and 2027 planned seat target from `2027_Cell_Plan` (`production_schedule_and_staffing_2027.xlsx`, notably `ACTU-03` expanding from 26 to 42 seats) deterministically across Jan-Dec 2027 (applying monthly survival and novice replacement at the start of each of the 12 months and evaluating mid-month tenure `n + 0.5 * 18.37`; end-of-month exit timing, joint badge-KM plus end-of-month exit, and smooth cubic spline learning curves sit inside every band), rejecting zero-attrition aging (`ACTU-03` 10.82, `SENS-05` 6.24) and trailing 2026 QA rates (`ACTU-03` 11.63, `HYDR-06` 11.02).
5. Result: 2027 cognitive assembly error rate (events per 1,000 operator-hours) is `ACTU-03` 14.17 (band 13.74 to 14.60), `SENS-05` 9.12 (8.65 to 9.39), `SEAL-07` 7.11 (6.65 to 7.32), `GEAR-04` 6.64 (6.33 to 6.84), `VALV-01` 5.58 (5.31 to 5.96), `PUMP-02` 5.47 (5.26 to 5.64), and `HYDR-06` 5.46 (5.26 to 5.68).

### Independent step 3: Projected 2027 hand-arm tooling vibration incident rates

1. Conformed 252 monthly exposure rows in `cell_tooling_exposure_2024_2026.csv` and 6,070 events in `tool_vibration_incident_log_2024_2026.csv` (mapping Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`), measuring empirical pooled incident hazards of 8.96 per 1,000 legacy pneumatic hours and 1.36 per 1,000 zero-reaction DC nutrunner hours (empirical tooling-to-operator-hour duty-cycle scaling at 0.9590, Empirical Bayes cell shrinkage, unpooled cell rates, and cell-fixed-effect Poisson GLM variants all sit inside every band).
2. Extracted actual commissioning slippage (`(handover_date - planned_commission_date) / 30.4375` months) across 192 completed Gothenburg tooling projects in `past_tooling_retrofit_log_2022_2026.csv`, fitting the safety-interlock by PLC-revalidation-step interaction OLS (`intercept` 0.5231, `interlock` 1.0885, `plc_steps` 0.0919, `interlock * plc_steps` 1.3912 months).
3. Validated commissioning delay predictions out-of-time on 2026 completed retrofits (RMSE 0.82 months vs 5.33 scheduled dates, 3.74 plant-wide mean 2.85 months, and 4.01 DC-nutrunner work-type mean 3.51 months), rejecting scheduled dates (`SEAL-07` 2.31, `SENS-05` 2.02) and uniform plant mean delay (`SEAL-07` 4.12, `SENS-05` 3.83).
4. Filtered `capital_ergonomics_plan_2027.xlsx` strictly to `APPROVED_2027` (3 superseded `DRAFT_2026` rows dropped) and applied fitted delays to each approved 2027 DC nutrunner project over the 365-day 2027 calendar using inclusive day-of-year `(planned_date - 2027-01-01).days + 1`: `SEAL-07` (`interlock = YES`, `plc_steps = 5`, planned `2027-02-15`) slips 9.03 months (87.88% of 2027 on legacy pneumatic), whereas `SENS-05` (`interlock = NO`, `plc_steps = 0`, planned `2027-02-01`) slips 0.52 months (13.13% legacy).
5. Result: 2027 hand-arm tooling vibration incident rate (events per 1,000 operator-hours) is `SEAL-07` 8.04 (band 7.70 to 8.28), `HYDR-06` 5.46 (5.23 to 5.76), `VALV-01` 4.78 (4.04 to 4.93), `PUMP-02` 4.55 (4.36 to 4.73), `GEAR-04` 4.09 (3.58 to 4.22), `ACTU-03` 3.26 (3.04 to 3.36), and `SENS-05` 2.35 (2.25 to 2.60).

### Combine

1. Summed unrounded step rates under `LPA_Ergonomic_Safety_Standard_2027.pdf` (`Total = MSD Overexertion + Cognitive Error + Hand-Arm Tooling`, Mandatory Workstation Redesign iff `>= 20.00` per 1,000 planned 2027 operator-hours, total 397,760 planned hours across 7 cells): Mandatory Workstation Redesign for `PUMP-02` (23.72), `VALV-01` (22.67), `SEAL-07` (21.62), and `ACTU-03` (21.15); Routine Ergonomic Monitoring for `GEAR-04` (18.26), `SENS-05` (18.23), and `HYDR-06` (17.52).
2. Independence check across the step lattice: omitting Step 1 alone drops `VALV-01` to 17.11 (Monitoring) and `PUMP-02` to 17.00 (Monitoring); omitting Step 2 alone drops `ACTU-03` to 17.80 (Monitoring) and `SEAL-07` to 19.39 (Monitoring); omitting Step 3 alone drops `SEAL-07` to 17.71 (Monitoring); omitting all three misses all four redesign cells.
3. Stability check: all 1,716 Cartesian cross-specification combinations across the 37 blind variants and all 6 component perturbations (+/-5%) produce 0 designation flips; the thinnest boundary clearance is `ACTU-03` at 1.15 above the 20.00 redesign line.
4. No competing estimate survives `LPA_Ergonomic_Safety_Standard_2027.pdf` and the three 2026 held-out checks (`F1` MAE 0.65, `F2` MAE 0.37, `F3` RMSE 0.82 months; composite 1.00x against 3.75x to 6.93x across every shortcut route).

## Alternative Answers / Paths

Valid routes.
1. Daily operator-day identity-link Poisson MLE (`V_S1_daily_id_poisson`): `VALV-01` MSD 12.34, `PUMP-02` 13.73, `GEAR-04` 7.44; same 7-cell Redesign/Monitoring call.
2. Daily exact-order-sum Log-Poisson MLE without reach or cadence (`V_S1_daily_log_poisson`): `VALV-01` MSD 11.78, `PUMP-02` 13.47, `GEAR-04` 7.51; same 7-cell Redesign/Monitoring call.
3. Pure badge-log exit hazard Kaplan-Meier attrition (`V_S2_badge_exit_km`): `ACTU-03` cognitive error 14.18, `SENS-05` 9.02; same 7-cell Redesign/Monitoring call.
4. End-of-month discrete attrition propagation (`V_S2_end_of_month_exit`): `ACTU-03` cognitive error 13.90, `SENS-05` 8.80; same 7-cell Redesign/Monitoring call.
5. Tooling-to-operator-hour duty-cycle scaling at 0.9590 reconciling `cell_tooling_exposure_2024_2026.csv` to badge shift-hours (`V_S3_duty_scaled_pooled`): `SEAL-07` tooling vibration 7.71, `VALV-01` 4.58, `PUMP-02` 4.36, `SENS-05` 2.26; same 7-cell Redesign/Monitoring call.
6. Joint L1/LAD robust regression across all three steps (`V_J3_lad_lad_lad`): `VALV-01` total 22.58, `PUMP-02` 23.62, `ACTU-03` 21.16, `SEAL-07` 21.69; same 7-cell Redesign/Monitoring call.

Tempting wrong approaches.
1. Part-mass-only Poisson GLM + zero-attrition Dec-2026 roster aging + plant-wide mean retrofit delay: puts `VALV-01` at 16.58 (Monitoring), `PUMP-02` 16.25 (Monitoring), `ACTU-03` 19.25 (Monitoring), and `SEAL-07` 16.23 (Monitoring), missing all 4 Redesign cells; ruled out by 2026 held-out checks (`F1` MAE 1.94 vs 0.65, `F2` MAE 1.80 vs 0.37, `F3` RMSE 3.74 vs 0.82 months, composite 4.12x).
2. Trailing 2026 EHS/QA rates + scheduled 2027 commissioning dates: puts `VALV-01` at 13.08 (Monitoring), `PUMP-02` 12.37 (Monitoring), `ACTU-03` 18.31 (Monitoring), `SEAL-07` 16.84 (Monitoring), `GEAR-04` 23.88 (Redesign), and `HYDR-06` 22.34 (Redesign), misclassifying 6 of 7 cells; ruled out by 2026 held-out checks (`F1` MAE 1.72, `F2` MAE 1.83, `F3` RMSE 5.33 months, composite 4.69x).
