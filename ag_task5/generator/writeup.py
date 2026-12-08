#!/usr/bin/env python3
"""Emit ag_task5/submission.md strictly from figures.json in the 2026-12-07 approved house style.

Rules enforced by construction:
- Zero markdown tables anywhere in submission.md.
- Figure-free 2-sentence Final Recommendation naming call and rejected alternative only.
- Supplementary Questions grouped under ### lpa_ergonomic_redesign_2027.xlsx with 3 single-step asks
  (zero cross-step Combine figures graded in Supplementary Questions).
- Step-by-Step: Independent step 1, Independent step 2, Independent step 3 (zero cross-step references
  and zero R1/R2/R3 tokens inside steps), each ending on a Result: line, followed by Combine.
- Alternative Answers / Paths: 6 valid blind routes + 2 tempting wrong approaches on plain numbered lines.
- No Critical Components, no pre-run stump block, zero em/en dashes.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")


def write_submission():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    order = fig["desc_order"]
    cells = fig["cells"]
    ctrl = fig["controls"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    routes = fig["routes"]
    lat = fig["lattice"]
    vars_m = fig["variants"]

    letters = "abcdefg"

    def _s1_lines():
        out = []
        for ch, c in zip(letters, order):
            rec = cells[c]
            out.append(
                f"   {ch}. {c} ({rec['cell_name']}): {rec['s1_msd_rate']:.2f} events per 1,000 operator-hours "
                f"(band {rec['s1_band'][0]:.2f} to {rec['s1_band'][1]:.2f})."
            )
        return "\n".join(out)

    def _s2_lines():
        out = []
        for ch, c in zip(letters, order):
            rec = cells[c]
            out.append(
                f"   {ch}. {c} ({rec['cell_name']}): {rec['s2_cog_rate']:.2f} events per 1,000 operator-hours "
                f"(band {rec['s2_band'][0]:.2f} to {rec['s2_band'][1]:.2f})."
            )
        return "\n".join(out)

    def _s3_lines():
        out = []
        for ch, c in zip(letters, order):
            rec = cells[c]
            out.append(
                f"   {ch}. {c} ({rec['cell_name']}): {rec['s3_vib_rate']:.2f} events per 1,000 operator-hours "
                f"(band {rec['s3_band'][0]:.2f} to {rec['s3_band'][1]:.2f})."
            )
        return "\n".join(out)

    s1p = fp["s1"]
    s2p = fp["s2"]
    s3p = fp["s3"]

    v_did = vars_m["V_S1_daily_id_poisson"]
    v_dlg = vars_m["V_S1_daily_log_poisson"]
    v_km = vars_m["V_S2_badge_exit_km"]
    v_eom = vars_m["V_S2_end_of_month_exit"]
    v_dut = vars_m["V_S3_duty_scaled_pooled"]
    v_l1 = vars_m["V_J3_lad_lad_lad"]

    r_rig = routes["rigorous"]
    r_dir = routes["direct"]

    text = f"""## Tags

**Domain:** Human Factors & Ergonomics, safety incident and error analysis.
**Analytical objective:** Root-Cause Analysis.

## Final Recommendation

Designate PUMP-02, VALV-01, SEAL-07, and ACTU-03 for Mandatory Workstation Redesign in 2027, and retain SENS-05, GEAR-04, and HYDR-06 on Routine Ergonomic Monitoring. Relying on trailing safety summaries, part-mass regressions, zero-attrition roster projections, or scheduled tooling commissioning dates omits all four redesign cells and misallocates capital onto cells already clearing standard tolerances.

## Supplementary Questions

### lpa_ergonomic_redesign_2027.xlsx

Seven linked sheets (`Executive_Summary`, `Cell_Designations_2027`, `S1_MSD_Overhead_Torque`, `S2_Cognitive_Attrition`, `S3_Tooling_Slippage`, `Falsification_2026`, `Sensitivity_Variants`) ordered descending by projected 2027 total ergonomic risk rate with live Excel formulas tying each cell's musculoskeletal overexertion rate, cognitive assembly error rate, hand-arm tooling incident rate, total risk rate, threshold margin, and designation; combined 2027 total risk rates and margins against the redesign threshold appear in Combine below and in `Executive_Summary` / `Cell_Designations_2027`, while the three numbered asks below report each independent step's figures separately.

1. Projected 2027 musculoskeletal overexertion rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
{_s1_lines()}

2. Projected 2027 cognitive assembly error rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
{_s2_lines()}

3. Projected 2027 hand-arm tooling incident rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
{_s3_lines()}

## Step-by-Step

### Independent step 1: Projected 2027 musculoskeletal overexertion rates

1. Conformed `mes_work_order_executions_2024_2026.csv` after removing {ctrl['mes_dups_dropped']} exact duplicate replay rows ({ctrl['mes_clean_rows']:,} clean executions across {ctrl['sku_count']} SKUs and {ctrl['mes_active_operators']} active 2024-2026 operators) and mapping Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, then linked each execution to `part_sku_engineering_specs.csv`, `operator_anthropometry_roster_2026.csv` ({ctrl['operator_count']} total operators on file including pre-2024 exits and 2027 scheduled hires), and all {ctrl['ehs_incident_rows']:,} logged musculoskeletal overexertion cases across all severity tiers (`FIRST_AID_MODIFIED`, `MEDICAL_TREATMENT`, `RESTRICTED_DUTY`) in `ehs_ergonomic_incident_log_2024_2026.csv` per `LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.2(a).
2. Computed individual operator-to-SKU overhead clearance (`max(0, effective_mount_height_cm - shoulder_height_cm)`) and convex biomechanical overhead lift torque (`(overhang_cm / 10)^2 * part_mass_kg * (reach_depth_cm / 35) * (units_per_hour / 4)`) alongside neutral lifting load (`part_mass_kg * units_per_hour / 20`), using observed work-order cadence (`units_assembled / order_hours`, and `planned_units / planned_hours` in 2027), rejecting trailing 2026 EHS rates (`VALV-01` {r_dir['s1']['VALV-01']:.2f}, `PUMP-02` {r_dir['s1']['PUMP-02']:.2f}, `GEAR-04` {r_dir['s1']['GEAR-04']:.2f}) and part-mass-only Poisson GLMs (`VALV-01` {r_rig['s1']['VALV-01']:.2f}, `PUMP-02` {r_rig['s1']['PUMP-02']:.2f}, `GEAR-04` {r_rig['s1']['GEAR-04']:.2f}) because individual overhead pairing and 2027 workstation fixture elevations drive strain.
3. Fitted non-negative additive Poisson MLE over 2024-2026 operator-month exposures, recovering base rate {s1p['beta_0']:.4f}, neutral mass-load slope {s1p['beta_m']:.4f}, and convex overhead torque slope {s1p['beta_t']:.4f} (daily operator-day Poisson MLE `V_S1_daily_id_poisson` matches within {fig['s1_daily_max_diff']:.2f} on every cell), validated out-of-time on 2026 cell-by-stature-group MSD rates split at the roster median shoulder height (`shoulder_height_cm > {s1p['oot_med_shoulder_cm']:.1f}` cm; MAE {fal['f1_mae']['golden']:.2f} vs {fal['f1_mae']['rigorous']:.2f} mass-only and {fal['f1_mae']['direct']:.2f} trailing 2026).
4. Applied the fitted hazard to every 2027 `(cell_id, operator_id, part_sku)` allocation in `2027_Work_Allocations` incorporating the `2027_Cell_Fixtures` height offsets (`VALV-01` +{cells['VALV-01']['fixture_offset_2027_cm']:.1f} cm, `GEAR-04` {cells['GEAR-04']['fixture_offset_2027_cm']:.1f} cm) inside `production_schedule_and_staffing_2027.xlsx`.
5. Result: 2027 musculoskeletal overexertion rate (events per 1,000 operator-hours) is `PUMP-02` {cells['PUMP-02']['s1_msd_rate']:.2f} (band {cells['PUMP-02']['s1_band'][0]:.2f} to {cells['PUMP-02']['s1_band'][1]:.2f}), `VALV-01` {cells['VALV-01']['s1_msd_rate']:.2f} ({cells['VALV-01']['s1_band'][0]:.2f} to {cells['VALV-01']['s1_band'][1]:.2f}), `GEAR-04` {cells['GEAR-04']['s1_msd_rate']:.2f} ({cells['GEAR-04']['s1_band'][0]:.2f} to {cells['GEAR-04']['s1_band'][1]:.2f}), `SENS-05` {cells['SENS-05']['s1_msd_rate']:.2f} ({cells['SENS-05']['s1_band'][0]:.2f} to {cells['SENS-05']['s1_band'][1]:.2f}), `HYDR-06` {cells['HYDR-06']['s1_msd_rate']:.2f} ({cells['HYDR-06']['s1_band'][0]:.2f} to {cells['HYDR-06']['s1_band'][1]:.2f}), `SEAL-07` {cells['SEAL-07']['s1_msd_rate']:.2f} ({cells['SEAL-07']['s1_band'][0]:.2f} to {cells['SEAL-07']['s1_band'][1]:.2f}), and `ACTU-03` {cells['ACTU-03']['s1_msd_rate']:.2f} ({cells['ACTU-03']['s1_band'][0]:.2f} to {cells['ACTU-03']['s1_band'][1]:.2f}).

### Independent step 2: Projected 2027 cognitive assembly error rates

1. Deduplicated `badge_shift_attendance_log_2024_2026.csv` ({ctrl['badge_dups_dropped']} exact duplicate replay rows removed, {ctrl['badge_clean_rows']:,} clean shifts averaging {s2p['obs_shifts_per_month']:.2f} shifts per operator-month) and mapped Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, then joined {ctrl['cert_count']} cumulative certification records in `training_qualification_register_2026.csv` and {ctrl['qa_defect_rows']:,} cognitive assembly defects in `qa_assembly_defect_log_2024_2026.csv`.
2. Estimated cell-specific annual operator attrition by maximum-likelihood survival of Dec-2026 active badge holders across certification vintages (integer calendar months from `cert_issue_date` to Dec 2026), recovering sharp cell turnover divergence (`ACTU-03` {s2p['q_cell_pct']['ACTU-03']:.2f}%, `SENS-05` {s2p['q_cell_pct']['SENS-05']:.2f}%, `SEAL-07` {s2p['q_cell_pct']['SEAL-07']:.2f}%, `GEAR-04` {s2p['q_cell_pct']['GEAR-04']:.2f}%, `PUMP-02` {s2p['q_cell_pct']['PUMP-02']:.2f}%, `VALV-01` {s2p['q_cell_pct']['VALV-01']:.2f}%, `HYDR-06` {s2p['q_cell_pct']['HYDR-06']:.2f}%; plant pooled {s2p['q_pool_pct']:.2f}%) rather than assuming zero or uniform plant turnover.
3. Reconstructed cumulative cell-shifts per operator from `cert_issue_date` through December 2026 (initializing pre-2024 certified operators at integer calendar months prior to Jan 2024 times {s2p['obs_shifts_per_month']:.2f} shifts/month, evaluating every monthly observation at mid-month cumulative shifts `cum_shifts_start + 0.5 * month_shifts`, equivalent to `cum_shifts_end - 0.5 * month_shifts`) and fitted an exponential learning curve by Poisson MLE on QA defects (`err_asym` {s2p['err_asym']:.4f} veteran floor, `err_nov` {s2p['err_nov']:.4f} novice excess, scale `tau` {s2p['tau_shifts']:.2f} shifts), validated out-of-time on 2026 held-out cell QA error rates (MAE {fal['f2_mae']['golden']:.2f} vs {fal['f2_mae']['rigorous']:.2f} zero-attrition aging and {fal['f2_mae']['direct']:.2f} trailing 2025/2026).
4. Propagated each cell's Dec-2026 active tenure roster and 2027 planned seat target from `2027_Cell_Plan` (`production_schedule_and_staffing_2027.xlsx`, notably `ACTU-03` expanding from {cells['ACTU-03']['active_seats_dec_2026']} to {cells['ACTU-03']['planned_seats_2027']} seats) deterministically across Jan-Dec 2027 (applying monthly survival and novice replacement at the start of each of the 12 months and evaluating mid-month tenure `n + 0.5 * {s2p['obs_shifts_per_month']:.2f}`; end-of-month exit timing, joint badge-KM plus end-of-month exit, and smooth cubic spline learning curves sit inside every band), rejecting zero-attrition aging (`ACTU-03` {r_rig['s2']['ACTU-03']:.2f}, `SENS-05` {r_rig['s2']['SENS-05']:.2f}) and trailing 2026 QA rates (`ACTU-03` {r_dir['s2']['ACTU-03']:.2f}, `HYDR-06` {r_dir['s2']['HYDR-06']:.2f}).
5. Result: 2027 cognitive assembly error rate (events per 1,000 operator-hours) is `ACTU-03` {cells['ACTU-03']['s2_cog_rate']:.2f} (band {cells['ACTU-03']['s2_band'][0]:.2f} to {cells['ACTU-03']['s2_band'][1]:.2f}), `SENS-05` {cells['SENS-05']['s2_cog_rate']:.2f} ({cells['SENS-05']['s2_band'][0]:.2f} to {cells['SENS-05']['s2_band'][1]:.2f}), `SEAL-07` {cells['SEAL-07']['s2_cog_rate']:.2f} ({cells['SEAL-07']['s2_band'][0]:.2f} to {cells['SEAL-07']['s2_band'][1]:.2f}), `GEAR-04` {cells['GEAR-04']['s2_cog_rate']:.2f} ({cells['GEAR-04']['s2_band'][0]:.2f} to {cells['GEAR-04']['s2_band'][1]:.2f}), `VALV-01` {cells['VALV-01']['s2_cog_rate']:.2f} ({cells['VALV-01']['s2_band'][0]:.2f} to {cells['VALV-01']['s2_band'][1]:.2f}), `PUMP-02` {cells['PUMP-02']['s2_cog_rate']:.2f} ({cells['PUMP-02']['s2_band'][0]:.2f} to {cells['PUMP-02']['s2_band'][1]:.2f}), and `HYDR-06` {cells['HYDR-06']['s2_cog_rate']:.2f} ({cells['HYDR-06']['s2_band'][0]:.2f} to {cells['HYDR-06']['s2_band'][1]:.2f}).

### Independent step 3: Projected 2027 hand-arm tooling vibration incident rates

1. Conformed {ctrl['tool_exposure_rows']} monthly exposure rows in `cell_tooling_exposure_2024_2026.csv` and {ctrl['vib_incident_rows']:,} events in `tool_vibration_incident_log_2024_2026.csv` (mapping Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`), measuring empirical pooled incident hazards of {s3p['r_legacy']:.2f} per 1,000 legacy pneumatic hours and {s3p['r_dc']:.2f} per 1,000 zero-reaction DC nutrunner hours (empirical tooling-to-operator-hour duty-cycle scaling at {s3p['tooling_duty_ratio']:.4f}, Empirical Bayes cell shrinkage, unpooled cell rates, and cell-fixed-effect Poisson GLM variants all sit inside every band).
2. Extracted actual commissioning slippage (`(handover_date - planned_commission_date) / {fig['days_per_month']:.4f}` months) across {ctrl['retrofit_rows']} completed Gothenburg tooling projects in `past_tooling_retrofit_log_2022_2026.csv`, fitting the safety-interlock by PLC-revalidation-step interaction OLS (`intercept` {s3p['coef_intercept']:.4f}, `interlock` {s3p['coef_interlock']:.4f}, `plc_steps` {s3p['coef_plc']:.4f}, `interlock * plc_steps` {s3p['coef_interlock_plc']:.4f} months).
3. Validated commissioning delay predictions out-of-time on 2026 completed retrofits (RMSE {fal['f3_rmse_mo']['golden']:.2f} months vs {fal['f3_rmse_mo']['direct']:.2f} scheduled dates, {fal['f3_rmse_mo']['rigorous']:.2f} plant-wide mean {s3p['plant_mean_slip_mo']:.2f} months, and {fal['f3_rmse_mo']['ofs']:.2f} DC-nutrunner work-type mean {s3p['dc_worktype_mean_slip_mo']:.2f} months), rejecting scheduled dates (`SEAL-07` {r_dir['s3']['SEAL-07']:.2f}, `SENS-05` {r_dir['s3']['SENS-05']:.2f}) and uniform plant mean delay (`SEAL-07` {r_rig['s3']['SEAL-07']:.2f}, `SENS-05` {r_rig['s3']['SENS-05']:.2f}).
4. Filtered `capital_ergonomics_plan_2027.xlsx` strictly to `APPROVED_2027` ({ctrl['draft_projects_dropped']} superseded `DRAFT_2026` rows dropped) and applied fitted delays to each approved 2027 DC nutrunner project over the {fig['days_in_2027']}-day 2027 calendar using inclusive day-of-year `(planned_date - 2027-01-01).days + 1`: `SEAL-07` (`interlock = YES`, `plc_steps = 5`, planned `2027-02-15`) slips {s3p['slip_seal_mo']:.2f} months ({cells['SEAL-07']['s3_legacy_share_2027']*100:.2f}% of 2027 on legacy pneumatic), whereas `SENS-05` (`interlock = NO`, `plc_steps = 0`, planned `2027-02-01`) slips {s3p['slip_sens_mo']:.2f} months ({cells['SENS-05']['s3_legacy_share_2027']*100:.2f}% legacy).
5. Result: 2027 hand-arm tooling vibration incident rate (events per 1,000 operator-hours) is `SEAL-07` {cells['SEAL-07']['s3_vib_rate']:.2f} (band {cells['SEAL-07']['s3_band'][0]:.2f} to {cells['SEAL-07']['s3_band'][1]:.2f}), `HYDR-06` {cells['HYDR-06']['s3_vib_rate']:.2f} ({cells['HYDR-06']['s3_band'][0]:.2f} to {cells['HYDR-06']['s3_band'][1]:.2f}), `VALV-01` {cells['VALV-01']['s3_vib_rate']:.2f} ({cells['VALV-01']['s3_band'][0]:.2f} to {cells['VALV-01']['s3_band'][1]:.2f}), `PUMP-02` {cells['PUMP-02']['s3_vib_rate']:.2f} ({cells['PUMP-02']['s3_band'][0]:.2f} to {cells['PUMP-02']['s3_band'][1]:.2f}), `GEAR-04` {cells['GEAR-04']['s3_vib_rate']:.2f} ({cells['GEAR-04']['s3_band'][0]:.2f} to {cells['GEAR-04']['s3_band'][1]:.2f}), `ACTU-03` {cells['ACTU-03']['s3_vib_rate']:.2f} ({cells['ACTU-03']['s3_band'][0]:.2f} to {cells['ACTU-03']['s3_band'][1]:.2f}), and `SENS-05` {cells['SENS-05']['s3_vib_rate']:.2f} ({cells['SENS-05']['s3_band'][0]:.2f} to {cells['SENS-05']['s3_band'][1]:.2f}).

### Combine

1. Summed unrounded step rates under `LPA_Ergonomic_Safety_Standard_2027.pdf` (`Total = MSD Overexertion + Cognitive Error + Hand-Arm Tooling`, Mandatory Workstation Redesign iff `>= {fig['threshold_rate']:.2f}` per 1,000 planned 2027 operator-hours, total {ctrl['total_planned_hours_2027']:,.0f} planned hours across 7 cells): Mandatory Workstation Redesign for `PUMP-02` ({cells['PUMP-02']['total_risk_rate']:.2f}), `VALV-01` ({cells['VALV-01']['total_risk_rate']:.2f}), `SEAL-07` ({cells['SEAL-07']['total_risk_rate']:.2f}), and `ACTU-03` ({cells['ACTU-03']['total_risk_rate']:.2f}); Routine Ergonomic Monitoring for `GEAR-04` ({cells['GEAR-04']['total_risk_rate']:.2f}), `SENS-05` ({cells['SENS-05']['total_risk_rate']:.2f}), and `HYDR-06` ({cells['HYDR-06']['total_risk_rate']:.2f}).
2. Independence check across the step lattice: omitting Step 1 alone drops `VALV-01` to {lat['S1']['tot']['VALV-01']:.2f} (Monitoring) and `PUMP-02` to {lat['S1']['tot']['PUMP-02']:.2f} (Monitoring); omitting Step 2 alone drops `ACTU-03` to {lat['S2']['tot']['ACTU-03']:.2f} (Monitoring) and `SEAL-07` to {lat['S2']['tot']['SEAL-07']:.2f} (Monitoring); omitting Step 3 alone drops `SEAL-07` to {lat['S3']['tot']['SEAL-07']:.2f} (Monitoring); omitting all three misses all four redesign cells.
3. Stability check: all {fig['cartesian']['n_combos']:,} Cartesian cross-specification combinations across the {fig['n_variants']} blind variants and all {fig['perturbations_5pct']['n_tests']} component perturbations (+/-5%) produce {fig['cartesian']['n_flips']} designation flips; the thinnest boundary clearance is `{fig['min_margin_cell']}` at {fig['min_margin_val']:.2f} above the {fig['threshold_rate']:.2f} redesign line.
4. No competing estimate survives `LPA_Ergonomic_Safety_Standard_2027.pdf` and the three 2026 held-out checks (`F1` MAE {fal['f1_mae']['golden']:.2f}, `F2` MAE {fal['f2_mae']['golden']:.2f}, `F3` RMSE {fal['f3_rmse_mo']['golden']:.2f} months; composite {fal['composite_ratio']['golden']:.2f}x against {fal['composite_ratio']['cutoff']:.2f}x to {fal['composite_ratio']['over']:.2f}x across every shortcut route).

## Alternative Answers / Paths

Valid routes.
1. Daily operator-day identity-link Poisson MLE (`V_S1_daily_id_poisson`): `VALV-01` MSD {v_did['s1']['VALV-01']:.2f}, `PUMP-02` {v_did['s1']['PUMP-02']:.2f}, `GEAR-04` {v_did['s1']['GEAR-04']:.2f}; same 7-cell Redesign/Monitoring call.
2. Daily exact-order-sum Log-Poisson MLE without reach or cadence (`V_S1_daily_log_poisson`): `VALV-01` MSD {v_dlg['s1']['VALV-01']:.2f}, `PUMP-02` {v_dlg['s1']['PUMP-02']:.2f}, `GEAR-04` {v_dlg['s1']['GEAR-04']:.2f}; same 7-cell Redesign/Monitoring call.
3. Pure badge-log exit hazard Kaplan-Meier attrition (`V_S2_badge_exit_km`): `ACTU-03` cognitive error {v_km['s2']['ACTU-03']:.2f}, `SENS-05` {v_km['s2']['SENS-05']:.2f}; same 7-cell Redesign/Monitoring call.
4. End-of-month discrete attrition propagation (`V_S2_end_of_month_exit`): `ACTU-03` cognitive error {v_eom['s2']['ACTU-03']:.2f}, `SENS-05` {v_eom['s2']['SENS-05']:.2f}; same 7-cell Redesign/Monitoring call.
5. Tooling-to-operator-hour duty-cycle scaling at {s3p['tooling_duty_ratio']:.4f} reconciling `cell_tooling_exposure_2024_2026.csv` to badge shift-hours (`V_S3_duty_scaled_pooled`): `SEAL-07` tooling vibration {v_dut['s3']['SEAL-07']:.2f}, `VALV-01` {v_dut['s3']['VALV-01']:.2f}, `PUMP-02` {v_dut['s3']['PUMP-02']:.2f}, `SENS-05` {v_dut['s3']['SENS-05']:.2f}; same 7-cell Redesign/Monitoring call.
6. Joint L1/LAD robust regression across all three steps (`V_J3_lad_lad_lad`): `VALV-01` total {v_l1['tot']['VALV-01']:.2f}, `PUMP-02` {v_l1['tot']['PUMP-02']:.2f}, `ACTU-03` {v_l1['tot']['ACTU-03']:.2f}, `SEAL-07` {v_l1['tot']['SEAL-07']:.2f}; same 7-cell Redesign/Monitoring call.

Tempting wrong approaches.
1. Part-mass-only Poisson GLM + zero-attrition Dec-2026 roster aging + plant-wide mean retrofit delay: puts `VALV-01` at {r_rig['tot']['VALV-01']:.2f} (Monitoring), `PUMP-02` {r_rig['tot']['PUMP-02']:.2f} (Monitoring), `ACTU-03` {r_rig['tot']['ACTU-03']:.2f} (Monitoring), and `SEAL-07` {r_rig['tot']['SEAL-07']:.2f} (Monitoring), missing all 4 Redesign cells; ruled out by 2026 held-out checks (`F1` MAE {fal['f1_mae']['rigorous']:.2f} vs {fal['f1_mae']['golden']:.2f}, `F2` MAE {fal['f2_mae']['rigorous']:.2f} vs {fal['f2_mae']['golden']:.2f}, `F3` RMSE {fal['f3_rmse_mo']['rigorous']:.2f} vs {fal['f3_rmse_mo']['golden']:.2f} months, composite {fal['composite_ratio']['rigorous']:.2f}x).
2. Trailing 2026 EHS/QA rates + scheduled 2027 commissioning dates: puts `VALV-01` at {r_dir['tot']['VALV-01']:.2f} (Monitoring), `PUMP-02` {r_dir['tot']['PUMP-02']:.2f} (Monitoring), `ACTU-03` {r_dir['tot']['ACTU-03']:.2f} (Monitoring), `SEAL-07` {r_dir['tot']['SEAL-07']:.2f} (Monitoring), `GEAR-04` {r_dir['tot']['GEAR-04']:.2f} (Redesign), and `HYDR-06` {r_dir['tot']['HYDR-06']:.2f} (Redesign), misclassifying 6 of 7 cells; ruled out by 2026 held-out checks (`F1` MAE {fal['f1_mae']['direct']:.2f}, `F2` MAE {fal['f2_mae']['direct']:.2f}, `F3` RMSE {fal['f3_rmse_mo']['direct']:.2f} months, composite {fal['composite_ratio']['direct']:.2f}x).
"""
    with open(SUB_PATH, "w", encoding="utf-8") as f:
        f.write(text.strip() + "\n")
    print(f"Wrote {SUB_PATH} ({len(text)} chars).")


if __name__ == "__main__":
    write_submission()
