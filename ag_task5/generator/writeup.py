#!/usr/bin/env python3
"""Emit ag_task5/submission.md strictly from figures.json in the 2026-12-07 approved house style.

Rules enforced by construction:
- Zero markdown tables anywhere in submission.md.
- Figure-free 2-sentence Final Recommendation naming designations, primary channels, and rejected alternatives only.
- Supplementary Questions grouped under ### lpa_ergonomic_redesign_2027.xlsx with 3 single-step asks.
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
    red_list = fig["redesign_cells"]
    mon_list = fig["monitoring_cells"]
    red_txt = ", ".join(red_list[:-1]) + f", and {red_list[-1]}"
    mon_txt = ", ".join(mon_list[:-1]) + f", and {mon_list[-1]}"

    letters = "abcdefg"

    def _step_lines(rate_key, band_key):
        out = []
        for ch, c in zip(letters, order):
            rec = cells[c]
            out.append(
                f"   {ch}. {c} ({rec['cell_name']}): {rec[rate_key]:.2f} events per 1,000 operator-hours "
                f"(band {rec[band_key][0]:.2f} to {rec[band_key][1]:.2f})."
            )
        return "\n".join(out)

    s1p = fp["s1"]
    s2p = fp["s2"]
    s3p = fp["s3"]

    v_gh = vars_m["V_S1_gh_eiv_mle"]
    v_simex = vars_m["V_S1_simex_rat"]
    v_wald = vars_m["V_S1_cell_yr_wald"]
    v_km = vars_m["V_S2_badge_exit_km"]
    v_bkeom = vars_m["V_S2_badge_km_eom"]
    v_gam = vars_m["V_S3_lt_gamma_cyc"]
    v_skm = vars_m["V_S3_lt_km_cyc"]
    v_j1 = vars_m["V_J1_gh_km_gamma"]

    r_rig = routes["rigorous"]
    r_dir = routes["direct"]
    r_ofs1 = routes["ofs_S1"]
    r_ofs3 = routes["ofs_S3"]

    msd_red = [c for c in red_list if cells[c]["primary_channel"] == "Musculoskeletal Overexertion"]
    cog_red = [c for c in red_list if cells[c]["primary_channel"] == "Cognitive Assembly Error"]

    text = f"""## Tags

**Domain:** Human Factors & Ergonomics, safety incident and error analysis.
**Analytical objective:** Root-Cause Analysis.

## Final Recommendation

Designate {red_txt} for Mandatory Workstation Redesign in 2027 (with Musculoskeletal Overexertion as the primary risk channel on {' and '.join(msd_red)}, and Cognitive Assembly Error as the primary risk channel on {' and '.join(cog_red)}), and retain {mon_txt} on Routine Ergonomic Monitoring. Relying on trailing safety averages, uncalibrated shift-level lumbar-strain regressions, zero-attrition roster aging, or operating-hours tool survival models misclassifies cells undergoing fixture load revisions, high workforce turnover, or high-cycle pneumatic wrench wear-out.

## Supplementary Questions

### lpa_ergonomic_redesign_2027.xlsx

Seven linked sheets (`Executive_Summary`, `Cell_Designations_2027`, `S1_MSD_IMU_EIV`, `S2_Cognitive_Attrition`, `S3_Tooling_LT_Cycles`, `Falsification_2026`, `Sensitivity_Variants`) ordered descending by projected 2027 total ergonomic risk rate with live Excel formulas tying each cell's musculoskeletal overexertion rate, cognitive assembly error rate, hand-arm tooling incident rate, total risk rate, threshold margin, designation, and primary risk channel; combined 2027 total risk rates, margins against the redesign threshold, and primary channels appear in Combine below and in `Executive_Summary` / `Cell_Designations_2027`, while the three numbered asks below report each independent step's figures separately.

1. Projected 2027 musculoskeletal overexertion rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
{_step_lines('s1_msd_rate', 's1_band')}

2. Projected 2027 cognitive assembly error rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
{_step_lines('s2_cog_rate', 's2_band')}

3. Projected 2027 hand-arm tooling incident rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
{_step_lines('s3_vib_rate', 's3_band')}

## Step-by-Step

### Independent step 1: Projected 2027 musculoskeletal overexertion rates

1. Conformed `ergo_imu_shift_telemetry_2024_2026.csv` ({ctrl['imu_dups_dropped']} exact duplicate replay rows removed, {ctrl['imu_clean_rows']:,} clean wearable lumbar-strain readings across {ctrl['imu_sessions_clean']:,} shift sessions including {ctrl['imu_dual_sessions']:,} concurrent ISO dual-strap `SECONDARY_AUDIT` checks), mapping Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, referencing `workstation_fixture_catalog_2026.csv`, and joining all {ctrl['ehs_incident_rows']:,} logged musculoskeletal overexertion incidents across all severity tiers in `ehs_ergonomic_incident_log_2024_2026.csv` per `LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.2(a).
2. Diagnosed severe classical measurement error in shift-level wearable IMU readings from paired `PRIMARY_IMU` versus `SECONDARY_AUDIT` differences (`sigma_eps = {s1p['sig_eps']:.4f}`, within-cell true-strain SD `sigma_x = {s1p['sig_x']:.4f}`, within-cell reliability ratio `lambda = {s1p['lam_cell']:.4f}`), rejecting trailing 2026 EHS rates (`PUMP-02` {r_dir['s1']['PUMP-02']:.2f}, `VALV-01` {r_dir['s1']['VALV-01']:.2f}, `GEAR-04` {r_dir['s1']['GEAR-04']:.2f}), naive shift-level fixed-effects Poisson on primary IMU readings (`beta_naive = {s1p['beta_naive']:.4f}`, attenuated by roughly two-thirds; `PUMP-02` {r_rig['s1']['PUMP-02']:.2f}, `VALV-01` {r_rig['s1']['VALV-01']:.2f}, `GEAR-04` {r_rig['s1']['GEAR-04']:.2f}), and naive dual-strap averaging without errors-in-variables correction (`beta_avg = {s1p['beta_avg_raw']:.4f}`; `PUMP-02` {r_ofs1['s1']['PUMP-02']:.2f}, `VALV-01` {r_ofs1['s1']['VALV-01']:.2f}, `GEAR-04` {r_ofs1['s1']['GEAR-04']:.2f}).
3. Deconvolved the true lumbar-strain log-rate elasticity via fixed-effects Regression Calibration (`beta_RC = {s1p['beta_rc']:.4f}`), corroborated tightly across five additional independent errors-in-variables families: Structural MGF EIV-MLE ({s1p['beta_gh']:.4f}), 11-point Gauss-Hermite numerical quadrature marginal MLE ({s1p['beta_gh_quad']:.4f}), Nonlinear Rational SIMEX ({s1p['beta_simex_rat']:.4f}), Symmetric Dual-Sensor Replicate IV ({s1p['beta_rep_iv']:.4f}), and 21 Cell-Year Grouped-Mean Wald FE-Poisson ({s1p['beta_cy_wald']:.4f}), and validated out-of-time on 2026 held-out cell load-shift MSD rates (`F1` MSE {fal['f1_mse']['golden']:.3f} / MAE {fal['f1_mae']['golden']:.3f} vs {fal['f1_mse']['rigorous']:.3f} naive FE-Poisson, {fal['f1_mse']['ofs']:.3f} raw dual-averaging, and {fal['f1_mse']['direct']:.3f} trailing).
4. Applied each cell's scheduled 2027 CAD fixture load delta from `2027_Fixture_Load_Plan` in `production_schedule_and_staffing_2027.xlsx` (`VALV-01` {cells['VALV-01']['s1_delta_2027']:+.2f}, `PUMP-02` {cells['PUMP-02']['s1_delta_2027']:+.2f}, `GEAR-04` {cells['GEAR-04']['s1_delta_2027']:+.2f}, `SEAL-07` {cells['SEAL-07']['s1_delta_2027']:+.2f}, `SENS-05` {cells['SENS-05']['s1_delta_2027']:+.2f}, `ACTU-03` {cells['ACTU-03']['s1_delta_2027']:+.2f}, `HYDR-06` {cells['HYDR-06']['s1_delta_2027']:+.2f} LSI) via `exp(beta * delta_2027)` onto each cell's model-smoothed 2026 baseline (all 14 blind EIV specifications, including empirical 2026 baseline `V_S1_emp26_base` / `V_S1_emp26_wald` / `V_S1_emp26_repiv`, per-cell reliability `V_S1_per_cell_lam`, mixed dual-averaged RC `V_S1_rc_avg_bar`, 21 cell-year FE RC `V_S1_rc_within_yr`, and recent 2025-2026 RC `V_S1_recent_2526` / `V_S1_rec2526_base2526`, sit inside every band).
5. Result: 2027 musculoskeletal overexertion rate (events per 1,000 operator-hours) is `PUMP-02` {cells['PUMP-02']['s1_msd_rate']:.2f} (band {cells['PUMP-02']['s1_band'][0]:.2f} to {cells['PUMP-02']['s1_band'][1]:.2f}), `VALV-01` {cells['VALV-01']['s1_msd_rate']:.2f} ({cells['VALV-01']['s1_band'][0]:.2f} to {cells['VALV-01']['s1_band'][1]:.2f}), `SENS-05` {cells['SENS-05']['s1_msd_rate']:.2f} ({cells['SENS-05']['s1_band'][0]:.2f} to {cells['SENS-05']['s1_band'][1]:.2f}), `GEAR-04` {cells['GEAR-04']['s1_msd_rate']:.2f} ({cells['GEAR-04']['s1_band'][0]:.2f} to {cells['GEAR-04']['s1_band'][1]:.2f}), `HYDR-06` {cells['HYDR-06']['s1_msd_rate']:.2f} ({cells['HYDR-06']['s1_band'][0]:.2f} to {cells['HYDR-06']['s1_band'][1]:.2f}), `SEAL-07` {cells['SEAL-07']['s1_msd_rate']:.2f} ({cells['SEAL-07']['s1_band'][0]:.2f} to {cells['SEAL-07']['s1_band'][1]:.2f}), and `ACTU-03` {cells['ACTU-03']['s1_msd_rate']:.2f} ({cells['ACTU-03']['s1_band'][0]:.2f} to {cells['ACTU-03']['s1_band'][1]:.2f}).

### Independent step 2: Projected 2027 cognitive assembly error rates

1. Conformed `badge_shift_attendance_log_2024_2026.csv` ({ctrl['badge_dups_dropped']} exact duplicate replay rows removed, {ctrl['badge_clean_rows']:,} clean shifts) and mapped Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, then joined {ctrl['cert_count']} cumulative certification records in `training_qualification_register_2026.csv` and {ctrl['qa_defect_rows']:,} cognitive assembly defects in `qa_assembly_defect_log_2024_2026.csv`.
2. Estimated cell-specific annual operator attrition by maximum-likelihood survival of Dec-2026 active badge holders across certification vintages (integer calendar months from `cert_issue_date` to Dec 2026), recovering sharp cell turnover divergence (`ACTU-03` {s2p['q_cell_pct']['ACTU-03']:.2f}%, `SEAL-07` {s2p['q_cell_pct']['SEAL-07']:.2f}%, `PUMP-02` {s2p['q_cell_pct']['PUMP-02']:.2f}%, `GEAR-04` {s2p['q_cell_pct']['GEAR-04']:.2f}%, `SENS-05` {s2p['q_cell_pct']['SENS-05']:.2f}%, `VALV-01` {s2p['q_cell_pct']['VALV-01']:.2f}%, `HYDR-06` {s2p['q_cell_pct']['HYDR-06']:.2f}%; plant pooled {s2p['q_pool_pct']:.2f}%) rather than assuming zero or uniform plant turnover.
3. Reconstructed cumulative cell-shifts per operator from `cert_issue_date` through December 2026 (initializing pre-2024 certified operators from integer pre-2024 months times observed cell shift cadence and evaluating each month at mid-month cumulative shifts) and fitted an exponential learning curve by Poisson MLE on QA defects (`err_asym` {s2p['err_asym']:.4f} veteran floor, `err_nov` {s2p['err_nov']:.4f} novice excess, scale `tau` {s2p['tau_shifts']:.2f} shifts), validated out-of-time on 2026 held-out badge-roster exit fractions (`F2` Brier MSE {fal['f2_mse']['golden']:.4f} / MAE {fal['f2_mae']['golden']:.3f} vs {fal['f2_mse']['rigorous']:.4f} zero-attrition and {fal['f2_mse']['ofs']:.4f} pooled flat attrition).
4. Propagated each cell's Dec-2026 active tenure roster and 2027 planned seat target from `2027_Cell_Targets` (`production_schedule_and_staffing_2027.xlsx`, notably `ACTU-03` expanding from {cells['ACTU-03']['active_seats_dec_2026']} to {cells['ACTU-03']['planned_seats_2027']} seats and `SEAL-07` from {cells['SEAL-07']['active_seats_dec_2026']} to {cells['SEAL-07']['planned_seats_2027']} seats) across Jan-Dec 2027 using each cell's planned monthly shift cadence (`planned_hours_2027 / (8 * planned_seats_2027 * 12)`) with start-of-month exit and novice replacement (pure badge-log exit Kaplan-Meier `V_S2_badge_exit_km`, end-of-month exit timing `V_S2_end_of_month_exit` / `V_S2_badge_km_eom`, 24-month KM `V_S2_badge_km_24m` / `V_S2_rec24_consistent`, joint survival-exit `V_S2_joint_surv_exit` / `V_S2_joint_surv_eom`, cell-fixed-effect learning curve `V_S2_cell_fe_exp`, and power/monotone-spline/step-bin/Huber curves sit inside every band), rejecting zero-attrition aging (`ACTU-03` {r_rig['s2']['ACTU-03']:.2f}, `SEAL-07` {r_rig['s2']['SEAL-07']:.2f}) and trailing 2026 QA rates (`ACTU-03` {r_dir['s2']['ACTU-03']:.2f}, `HYDR-06` {r_dir['s2']['HYDR-06']:.2f}).
5. Result: 2027 cognitive assembly error rate (events per 1,000 operator-hours) is `ACTU-03` {cells['ACTU-03']['s2_cog_rate']:.2f} (band {cells['ACTU-03']['s2_band'][0]:.2f} to {cells['ACTU-03']['s2_band'][1]:.2f}), `SEAL-07` {cells['SEAL-07']['s2_cog_rate']:.2f} ({cells['SEAL-07']['s2_band'][0]:.2f} to {cells['SEAL-07']['s2_band'][1]:.2f}), `HYDR-06` {cells['HYDR-06']['s2_cog_rate']:.2f} ({cells['HYDR-06']['s2_band'][0]:.2f} to {cells['HYDR-06']['s2_band'][1]:.2f}), `PUMP-02` {cells['PUMP-02']['s2_cog_rate']:.2f} ({cells['PUMP-02']['s2_band'][0]:.2f} to {cells['PUMP-02']['s2_band'][1]:.2f}), `GEAR-04` {cells['GEAR-04']['s2_cog_rate']:.2f} ({cells['GEAR-04']['s2_band'][0]:.2f} to {cells['GEAR-04']['s2_band'][1]:.2f}), `SENS-05` {cells['SENS-05']['s2_cog_rate']:.2f} ({cells['SENS-05']['s2_band'][0]:.2f} to {cells['SENS-05']['s2_band'][1]:.2f}), and `VALV-01` {cells['VALV-01']['s2_cog_rate']:.2f} ({cells['VALV-01']['s2_band'][0]:.2f} to {cells['VALV-01']['s2_band'][1]:.2f}).

### Independent step 3: Projected 2027 hand-arm tooling incident rates

1. Conformed {ctrl['tool_exposure_rows']} monthly exposure rows in `cell_tooling_exposure_2024_2026.csv` (reconciling {ctrl['tooling_to_badge_hours_ratio']:.4f} to badge shift hours) and {ctrl['vib_incident_rows']:,} events in `tool_vibration_incident_log_2024_2026.csv` (mapping Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`), measuring empirical pooled incident hazards of {s3p['r_legacy']:.2f} per 1,000 legacy pneumatic hours and {s3p['r_dc']:.2f} per 1,000 zero-reaction DC nutrunner hours (Empirical Bayes shrinkage `V_S3_eb_cell_rates`, cell fixed-effect Poisson `V_S3_cell_fe_poisson`, and 2026-only rates `V_S3_vib_rates_2026` sit inside every band).
2. Combined {ctrl['tool_removal_rows']} completed wear-out removals in `tool_overhaul_and_failure_log_2024_2026.csv` (failure events) with {ctrl['fleet_legacy_tools']} right-censored active legacy pneumatic wrenches on `2026-12-31` in `cell_tool_fleet_register_2026.csv`, conditioning every pre-2024 wrench on its `2024-01-01` digital CMMS opening odometer (`cmms_entry_cycles_m`) under left-truncated right-censored Miner impact-cycle Weibull MLE (`k = {s3p['k_lt']:.3f}`, `eta = {s3p['eta_lt']:.3f}` million impact cycles; omitting left-truncation inflates scale by {s3p['eta_nolt_inflation_pct']:.1f}% to `eta = {s3p['eta_nolt_c']:.3f}` million cycles, and fitting right-censored operating hours gives `k = {s3p['k_r116']:.3f}`, `eta = {s3p['eta_r116']:.1f}` hours, decoupling failure timing from high-cycle/low-hour and low-cycle/high-hour cells).
3. Validated the survival law out-of-time on 2026 per-cell removal fractions across the {s3p['f3_fleet25_n']} legacy pneumatic wrenches active on `2025-12-31` (`F3` Brier MSE {fal['f3_mse']['golden']:.4f} / RMSE {fal['f3_rmse']['golden']:.3f} vs {fal['f3_mse']['rigorous']:.4f} right-censored operating-hours Weibull, {fal['f3_mse']['ofs']:.4f} non-left-truncated impact-cycle Weibull, {fal['f3_mse']['cutoff']:.4f} left-truncated hours Weibull, and {fal['f3_mse']['direct']:.4f} zero-removal trailing baseline).
4. Filtered `capital_ergonomics_plan_2027.xlsx` strictly to `APPROVED_2027` ({ctrl['draft_projects_dropped']} superseded `DRAFT_2026` immediate-scrap rows dropped) under `REPLACE_ON_REMOVAL` and integrated each active legacy wrench's conditional impact-cycle survival `S(c_0 + c) / S(c_0)` across its planned 2027 fastener-cycle duty (`planned_annual_duty_hours_per_tool * planned_cycles_k_per_hour_2027 / 1,000`: `SENS-05` runs {cells['SENS-05']['s3_duty_c_2027']:.3f}M cycles/tool and converts rapidly to {cells['SENS-05']['s3_legacy_share_2027_pct']:.2f}% legacy share, whereas `SEAL-07` runs {cells['SEAL-07']['s3_duty_h_2027']:.0f} h at only {cells['SEAL-07']['s3_cph_2027']:.2f}k cycles/h = {cells['SEAL-07']['s3_duty_c_2027']:.3f}M cycles/tool and retains {cells['SEAL-07']['s3_legacy_share_2027_pct']:.2f}% legacy share; left-truncated Gamma, Log-Normal, Log-Logistic, Piecewise-Exponential, Lynden-Bell Kaplan-Meier with exponential or flat right tail, Nelson-Aalen, and recent 2025-2026 CMMS fits sit inside every band).
5. Result: 2027 hand-arm tooling incident rate (events per 1,000 operator-hours) is `SEAL-07` {cells['SEAL-07']['s3_vib_rate']:.2f} (band {cells['SEAL-07']['s3_band'][0]:.2f} to {cells['SEAL-07']['s3_band'][1]:.2f}), `SENS-05` {cells['SENS-05']['s3_vib_rate']:.2f} ({cells['SENS-05']['s3_band'][0]:.2f} to {cells['SENS-05']['s3_band'][1]:.2f}), `PUMP-02` {cells['PUMP-02']['s3_vib_rate']:.2f} ({cells['PUMP-02']['s3_band'][0]:.2f} to {cells['PUMP-02']['s3_band'][1]:.2f}), `GEAR-04` {cells['GEAR-04']['s3_vib_rate']:.2f} ({cells['GEAR-04']['s3_band'][0]:.2f} to {cells['GEAR-04']['s3_band'][1]:.2f}), `HYDR-06` {cells['HYDR-06']['s3_vib_rate']:.2f} ({cells['HYDR-06']['s3_band'][0]:.2f} to {cells['HYDR-06']['s3_band'][1]:.2f}), `VALV-01` {cells['VALV-01']['s3_vib_rate']:.2f} ({cells['VALV-01']['s3_band'][0]:.2f} to {cells['VALV-01']['s3_band'][1]:.2f}), and `ACTU-03` {cells['ACTU-03']['s3_vib_rate']:.2f} ({cells['ACTU-03']['s3_band'][0]:.2f} to {cells['ACTU-03']['s3_band'][1]:.2f}).

### Combine

1. Summed unrounded step rates before 2-decimal display rounding under `LPA_Ergonomic_Safety_Standard_2027.pdf` (`Total = MSD Overexertion + Cognitive Error + Hand-Arm Tooling`, Mandatory Workstation Redesign iff `>= {fig['threshold_rate']:.2f}` per 1,000 planned 2027 operator-hours, total {ctrl['total_planned_hours_2027']:,.0f} planned hours across 7 cells) and identified the single highest stream on each redesigned cell: Mandatory Workstation Redesign for {', '.join(f'`{c}` ({cells[c]["total_risk_rate"]:.2f}, primary {cells[c]["primary_channel"]})' for c in red_list)}; Routine Ergonomic Monitoring for {', '.join(f'`{c}` ({cells[c]["total_risk_rate"]:.2f})' for c in mon_list)}.
2. Independence check across the step lattice: omitting Step 1 alone drops `PUMP-02` to {lat['S1']['tot']['PUMP-02']:.2f} (Monitoring) and `VALV-01` to {lat['S1']['tot']['VALV-01']:.2f} (Monitoring) while pushing `GEAR-04` to {lat['S1']['tot']['GEAR-04']:.2f} (false Redesign); omitting Step 2 alone drops `ACTU-03` to {lat['S2']['tot']['ACTU-03']:.2f} (Monitoring); omitting Step 3 alone pushes `SENS-05` to {lat['S3']['tot']['SENS-05']:.2f} (false Redesign); omitting all three misclassifies 6 of 7 cells.
3. Stability check: all {fig['cartesian']['n_combos']:,} Cartesian cross-specification combinations across the {fig['n_variants']} named blind variants and all {fig['perturbations_5pct']['n_tests']} component perturbations (+/-5%) produce {fig['cartesian']['n_flips']} designation flips and {fig['cartesian']['n_channel_flips']} primary-channel flips; the thinnest golden threshold clearance is `{fig['min_margin_cell']}` at {fig['min_margin_val']:.2f} from the {fig['threshold_rate']:.2f} redesign line and the thinnest primary-channel lead on a redesigned cell is {fig['min_channel_lead']:.2f}.
4. No competing estimate survives `LPA_Ergonomic_Safety_Standard_2027.pdf` and the three 2026 held-out checks (`F1` MSE {fal['f1_mse']['golden']:.3f}, `F2` Brier MSE {fal['f2_mse']['golden']:.4f}, `F3` Brier MSE {fal['f3_mse']['golden']:.4f}; composite {fal['composite_ratio']['golden']:.2f}x against {fal['composite_ratio']['cutoff']:.2f}x to {fal['composite_ratio']['direct']:.2f}x across every shortcut route).

## Alternative Answers / Paths

Valid routes.
1. Structural MGF EIV-MLE (`V_S1_gh_eiv_mle`) for Step 1: `PUMP-02` MSD {v_gh['s1']['PUMP-02']:.2f}, `VALV-01` {v_gh['s1']['VALV-01']:.2f}, `GEAR-04` {v_gh['s1']['GEAR-04']:.2f}; same 7-cell Redesign/Monitoring call and primary risk channels.
2. Nonlinear Rational SIMEX (`V_S1_simex_rat`, `B = {s1p['simex_b']}` replications, fixed `seed = {s1p['simex_seed']}`) and 21 Cell-Year Grouped-Mean Wald FE-Poisson (`V_S1_cell_yr_wald`) for Step 1: `PUMP-02` MSD {v_simex['s1']['PUMP-02']:.2f} / {v_wald['s1']['PUMP-02']:.2f}, `VALV-01` {v_simex['s1']['VALV-01']:.2f} / {v_wald['s1']['VALV-01']:.2f}, `GEAR-04` {v_simex['s1']['GEAR-04']:.2f} / {v_wald['s1']['GEAR-04']:.2f}; same 7-cell call and primary risk channels.
3. Pure badge-log exit hazard Kaplan-Meier attrition for Step 2 (`V_S2_badge_exit_km`): `ACTU-03` cognitive error {v_km['s2']['ACTU-03']:.2f}, `SEAL-07` {v_km['s2']['SEAL-07']:.2f}, `GEAR-04` {v_km['s2']['GEAR-04']:.2f}; same 7-cell call and primary risk channels.
4. Combined badge-KM attrition and end-of-month discrete propagation (`V_S2_badge_km_eom`): `ACTU-03` cognitive error {v_bkeom['s2']['ACTU-03']:.2f}, `SEAL-07` {v_bkeom['s2']['SEAL-07']:.2f}; same 7-cell call and primary risk channels.
5. Left-truncated Gamma (`V_S3_lt_gamma_cyc`) and non-parametric Lynden-Bell left-truncated Kaplan-Meier (`V_S3_lt_km_cyc`) impact-cycle survival for Step 3: `SEAL-07` tooling vibration {v_gam['s3']['SEAL-07']:.2f} / {v_skm['s3']['SEAL-07']:.2f}, `SENS-05` {v_gam['s3']['SENS-05']:.2f} / {v_skm['s3']['SENS-05']:.2f}; same 7-cell call and primary risk channels.
6. Joint alternative estimators across all three steps (`V_J1_gh_km_gamma`): `PUMP-02` total {v_j1['tot']['PUMP-02']:.2f}, `VALV-01` {v_j1['tot']['VALV-01']:.2f}, `SEAL-07` {v_j1['tot']['SEAL-07']:.2f}, `ACTU-03` {v_j1['tot']['ACTU-03']:.2f}, `SENS-05` {v_j1['tot']['SENS-05']:.2f}; same 7-cell call and primary risk channels.

Tempting wrong approaches.
1. Naive shift-level FE-Poisson on primary wearable IMU telemetry + zero-attrition Dec-2026 roster aging + right-censored operating-hours Weibull MLE without pre-2024 CMMS left-truncation (`rigorous` route): puts `PUMP-02` at {r_rig['tot']['PUMP-02']:.2f} (Monitoring), `VALV-01` {r_rig['tot']['VALV-01']:.2f} (Monitoring), `SEAL-07` {r_rig['tot']['SEAL-07']:.2f} (Monitoring), `ACTU-03` {r_rig['tot']['ACTU-03']:.2f} (Monitoring), `GEAR-04` {r_rig['tot']['GEAR-04']:.2f} (false Redesign), and `SENS-05` {r_rig['tot']['SENS-05']:.2f} (false Redesign), misclassifying 6 of 7 cells; ruled out by 2026 held-out checks (`F1` MSE {fal['f1_mse']['rigorous']:.3f} vs {fal['f1_mse']['golden']:.3f}, `F2` Brier MSE {fal['f2_mse']['rigorous']:.4f} vs {fal['f2_mse']['golden']:.4f}, `F3` Brier MSE {fal['f3_mse']['rigorous']:.4f} vs {fal['f3_mse']['golden']:.4f}, composite {fal['composite_ratio']['rigorous']:.2f}x).
2. Trailing 2026 EHS, QA, and tooling vibration rates carried flat into 2027 (`direct` route) or single-fact partial fixes (raw dual-strap averaging without EIV deconvolution puts `VALV-01` MSD at {r_ofs1['s1']['VALV-01']:.2f}; impact-cycle Weibull omitting left-truncation puts `SENS-05` vibration at {r_ofs3['s3']['SENS-05']:.2f}): trailing rates put `PUMP-02` at {r_dir['tot']['PUMP-02']:.2f}, `VALV-01` {r_dir['tot']['VALV-01']:.2f}, `SEAL-07` {r_dir['tot']['SEAL-07']:.2f}, `ACTU-03` {r_dir['tot']['ACTU-03']:.2f} below 20.00 while pushing `SENS-05` {r_dir['tot']['SENS-05']:.2f}, `GEAR-04` {r_dir['tot']['GEAR-04']:.2f}, and `HYDR-06` {r_dir['tot']['HYDR-06']:.2f} into false Redesign; ruled out by 2026 held-out checks (`F1` MSE {fal['f1_mse']['direct']:.3f}, `F2` Brier MSE {fal['f2_mse']['direct']:.4f}, `F3` Brier MSE {fal['f3_mse']['direct']:.4f}, composite {fal['composite_ratio']['direct']:.2f}x).
"""
    with open(SUB_PATH, "w", encoding="utf-8") as f:
        f.write(text.strip() + "\n")
    print(f"Wrote {SUB_PATH} ({len(text)} chars).")


if __name__ == "__main__":
    write_submission()
