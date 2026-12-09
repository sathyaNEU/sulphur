#!/usr/bin/env python3
"""Emit ag_task5/submission.md strictly from figures.json in the 2026-12-07 approved house style.

Rules enforced by construction:
- Zero markdown tables anywhere in submission.md.
- Figure-free 2-sentence Final Recommendation naming call and rejected alternative only.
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

    v_dlag = vars_m["V_S1_dist_lag_7d"]
    v_init0 = vars_m["V_S1_init_zero_2027"]
    v_km = vars_m["V_S2_badge_exit_km"]
    v_bkeom = vars_m["V_S2_badge_km_eom"]
    v_gam = vars_m["V_S3_gamma_surv"]
    v_skm = vars_m["V_S3_kaplan_meier"]
    v_j1 = vars_m["V_J1_dlag_km_gamma"]

    r_rig = routes["rigorous"]
    r_dir = routes["direct"]

    text = f"""## Tags

**Domain:** Human Factors & Ergonomics, safety incident and error analysis.
**Analytical objective:** Root-Cause Analysis.

## Final Recommendation

Designate {red_txt} for Mandatory Workstation Redesign in 2027, and retain {mon_txt} on Routine Ergonomic Monitoring. Relying on trailing safety averages, static single-shift load regressions, zero-attrition roster aging, or constant-hazard tool replacement models misclassifies cells undergoing compressed shift schedules, high workforce turnover, or aged pneumatic fleet wear-out.

## Supplementary Questions

### lpa_ergonomic_redesign_2027.xlsx

Seven linked sheets (`Executive_Summary`, `Cell_Designations_2027`, `S1_MSD_Fatigue_Carryover`, `S2_Cognitive_Attrition`, `S3_Tooling_Weibull`, `Falsification_2026`, `Sensitivity_Variants`) ordered descending by projected 2027 total ergonomic risk rate with live Excel formulas tying each cell's musculoskeletal overexertion rate, cognitive assembly error rate, hand-arm tooling incident rate, total risk rate, threshold margin, and designation; combined 2027 total risk rates and margins against the redesign threshold appear in Combine below and in `Executive_Summary` / `Cell_Designations_2027`, while the three numbered asks below report each independent step's figures separately.

1. Projected 2027 musculoskeletal overexertion rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
{_step_lines('s1_msd_rate', 's1_band')}

2. Projected 2027 cognitive assembly error rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
{_step_lines('s2_cog_rate', 's2_band')}

3. Projected 2027 hand-arm tooling incident rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
{_step_lines('s3_vib_rate', 's3_band')}

## Step-by-Step

### Independent step 1: Projected 2027 musculoskeletal overexertion rates

1. Conformed `mes_work_order_executions_2024_2026.csv` ({ctrl['mes_dups_dropped']} exact duplicate replay rows removed, {ctrl['mes_clean_rows']:,} clean executions across {ctrl['sku_count']} SKUs) and `badge_shift_attendance_log_2024_2026.csv` ({ctrl['badge_dups_dropped']} exact duplicate replay rows removed, {ctrl['badge_clean_rows']:,} clean operator-shifts), mapping Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, joining `part_sku_engineering_specs.csv` to compute each operator's exact daily lifted tonnage (`sum(units_assembled * part_mass_kg) / 1,000`), and matching all {ctrl['ehs_incident_rows']:,} logged musculoskeletal overexertion cases across all severity tiers in `ehs_ergonomic_incident_log_2024_2026.csv` per `LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.2(a).
2. Tracked each operator's chronological sequence of worked calendar dates to compute pre-shift residual biomechanical fatigue carryover `F_pre(t) = exp(-gap_days / tau) * (F_pre(t_prev) + w(t_prev))`, rejecting trailing 2026 EHS rates (`PUMP-02` {r_dir['s1']['PUMP-02']:.2f}, `VALV-01` {r_dir['s1']['VALV-01']:.2f}, `GEAR-04` {r_dir['s1']['GEAR-04']:.2f}) and static single-shift tonnage Poisson GLMs (`PUMP-02` {r_rig['s1']['PUMP-02']:.2f}, `VALV-01` {r_rig['s1']['VALV-01']:.2f}, `GEAR-04` {r_rig['s1']['GEAR-04']:.2f}) because multi-day cumulative fatigue across compressed shift blocks drives overexertion even when daily tonnage stays flat.
3. Profiled rest-day tissue recovery constant `tau = {s1p['tau_days']:.2f}` calendar days and fitted non-negative additive Poisson MLE over 2024-2026 daily operator-shifts, recovering base rate {s1p['beta_0']:.4f}, linear daily mass slope {s1p['beta_w']:.4f}, and convex quadratic carryover slope {s1p['beta_f2']:.4f}, validated out-of-time on 2026 cell-by-prior-5-day-load strata split at the median rolling 5-day lifted mass ({s1p['f1_med_r5']:.4f} tonnes; MAE {fal['f1_mae']['golden']:.2f} vs {fal['f1_mae']['rigorous']:.2f} static-mass GLM and {fal['f1_mae']['direct']:.2f} trailing 2025).
4. Propagated the fitted carryover law across each cell's published 2027 working calendar (`2027_Crew_Shift_Calendar`, initialized via a one-year periodic steady-state burn-in of each cell's 2027 rotation) and daily SKU build tonnage (`2027_SKU_Production_Mix` joined to `part_sku_engineering_specs.csv`) in `production_schedule_and_staffing_2027.xlsx`, capturing `PUMP-02` compressing to `ROT_6_2`, `VALV-01` compressing to `ROT_3_1`, `SEAL-07` moving to `ROT_5_2`, and `GEAR-04` staggering to `ROT_2_2` (zero-fatigue Jan-1 initialization `V_S1_init_zero_2027`, additive linear-plus-quadratic carryover `V_S1_add_lin_quad`, canonical log-link `V_S1_log_lin_f` / `V_S1_log_lin_f_init0`, and 7-day distributed lags `V_S1_dist_lag_7d` / `V_S1_dlag7_log` all sit inside every band).
5. Result: 2027 musculoskeletal overexertion rate (events per 1,000 operator-hours) is `PUMP-02` {cells['PUMP-02']['s1_msd_rate']:.2f} (band {cells['PUMP-02']['s1_band'][0]:.2f} to {cells['PUMP-02']['s1_band'][1]:.2f}), `VALV-01` {cells['VALV-01']['s1_msd_rate']:.2f} ({cells['VALV-01']['s1_band'][0]:.2f} to {cells['VALV-01']['s1_band'][1]:.2f}), `SENS-05` {cells['SENS-05']['s1_msd_rate']:.2f} ({cells['SENS-05']['s1_band'][0]:.2f} to {cells['SENS-05']['s1_band'][1]:.2f}), `GEAR-04` {cells['GEAR-04']['s1_msd_rate']:.2f} ({cells['GEAR-04']['s1_band'][0]:.2f} to {cells['GEAR-04']['s1_band'][1]:.2f}), `SEAL-07` {cells['SEAL-07']['s1_msd_rate']:.2f} ({cells['SEAL-07']['s1_band'][0]:.2f} to {cells['SEAL-07']['s1_band'][1]:.2f}), `HYDR-06` {cells['HYDR-06']['s1_msd_rate']:.2f} ({cells['HYDR-06']['s1_band'][0]:.2f} to {cells['HYDR-06']['s1_band'][1]:.2f}), and `ACTU-03` {cells['ACTU-03']['s1_msd_rate']:.2f} ({cells['ACTU-03']['s1_band'][0]:.2f} to {cells['ACTU-03']['s1_band'][1]:.2f}).

### Independent step 2: Projected 2027 cognitive assembly error rates

1. Conformed `badge_shift_attendance_log_2024_2026.csv` ({ctrl['badge_dups_dropped']} exact duplicate replay rows removed, {ctrl['badge_clean_rows']:,} clean shifts) and mapped Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, then joined {ctrl['cert_count']} cumulative certification records in `training_qualification_register_2026.csv` and {ctrl['qa_defect_rows']:,} cognitive assembly defects in `qa_assembly_defect_log_2024_2026.csv`.
2. Estimated cell-specific annual operator attrition by maximum-likelihood survival of Dec-2026 active badge holders across certification vintages (integer calendar months from `cert_issue_date` to Dec 2026), recovering sharp cell turnover divergence (`ACTU-03` {s2p['q_cell_pct']['ACTU-03']:.2f}%, `SEAL-07` {s2p['q_cell_pct']['SEAL-07']:.2f}%, `GEAR-04` {s2p['q_cell_pct']['GEAR-04']:.2f}%, `PUMP-02` {s2p['q_cell_pct']['PUMP-02']:.2f}%, `VALV-01` {s2p['q_cell_pct']['VALV-01']:.2f}%, `SENS-05` {s2p['q_cell_pct']['SENS-05']:.2f}%, `HYDR-06` {s2p['q_cell_pct']['HYDR-06']:.2f}%; plant pooled {s2p['q_pool_pct']:.2f}%) rather than assuming zero or uniform plant turnover.
3. Reconstructed cumulative cell-shifts per operator from `cert_issue_date` through December 2026 (initializing pre-2024 certified operators from integer pre-2024 months times observed cell shift cadence and evaluating each month at mid-month cumulative shifts) and fitted an exponential learning curve by Poisson MLE on QA defects (`err_asym` {s2p['err_asym']:.4f} veteran floor, `err_nov` {s2p['err_nov']:.4f} novice excess, scale `tau` {s2p['tau_shifts']:.2f} shifts), validated out-of-time on 2026 held-out cell QA error rates (MAE {fal['f2_mae']['golden']:.2f} vs {fal['f2_mae']['rigorous']:.2f} zero-attrition aging and {fal['f2_mae']['direct']:.2f} trailing 2025).
4. Propagated each cell's Dec-2026 active tenure roster and 2027 planned seat target from `2027_Cell_Targets` (`production_schedule_and_staffing_2027.xlsx`, notably `ACTU-03` expanding from {cells['ACTU-03']['active_seats_dec_2026']} to {cells['ACTU-03']['planned_seats_2027']} seats and `SEAL-07` from {cells['SEAL-07']['active_seats_dec_2026']} to {cells['SEAL-07']['planned_seats_2027']} seats) across Jan-Dec 2027 using each cell's uniform calendar average shifts per month (`n_shifts_2027 / 12` from `2027_Crew_Shift_Calendar`) with start-of-month exit and novice replacement (pure badge-log exit Kaplan-Meier `V_S2_badge_exit_km`, product-limit monthly KM `V_S2_badge_km_35` / `V_S2_badge_km_35_eom`, exact-day continuous badge hazard `V_S2_badge_cont_eom`, end-of-month exit timing `V_S2_end_of_month_exit`, joint exact-plus-interval survival MLE `V_S2_joint_exact_eom` / `V_S2_joint_exact_day_cspline_eom`, and power/spline curves sit inside every band), rejecting zero-attrition aging (`ACTU-03` {r_rig['s2']['ACTU-03']:.2f}, `SEAL-07` {r_rig['s2']['SEAL-07']:.2f}) and trailing 2026 QA rates (`ACTU-03` {r_dir['s2']['ACTU-03']:.2f}, `HYDR-06` {r_dir['s2']['HYDR-06']:.2f}).
5. Result: 2027 cognitive assembly error rate (events per 1,000 operator-hours) is `ACTU-03` {cells['ACTU-03']['s2_cog_rate']:.2f} (band {cells['ACTU-03']['s2_band'][0]:.2f} to {cells['ACTU-03']['s2_band'][1]:.2f}), `SEAL-07` {cells['SEAL-07']['s2_cog_rate']:.2f} ({cells['SEAL-07']['s2_band'][0]:.2f} to {cells['SEAL-07']['s2_band'][1]:.2f}), `GEAR-04` {cells['GEAR-04']['s2_cog_rate']:.2f} ({cells['GEAR-04']['s2_band'][0]:.2f} to {cells['GEAR-04']['s2_band'][1]:.2f}), `PUMP-02` {cells['PUMP-02']['s2_cog_rate']:.2f} ({cells['PUMP-02']['s2_band'][0]:.2f} to {cells['PUMP-02']['s2_band'][1]:.2f}), `VALV-01` {cells['VALV-01']['s2_cog_rate']:.2f} ({cells['VALV-01']['s2_band'][0]:.2f} to {cells['VALV-01']['s2_band'][1]:.2f}), `HYDR-06` {cells['HYDR-06']['s2_cog_rate']:.2f} ({cells['HYDR-06']['s2_band'][0]:.2f} to {cells['HYDR-06']['s2_band'][1]:.2f}), and `SENS-05` {cells['SENS-05']['s2_cog_rate']:.2f} ({cells['SENS-05']['s2_band'][0]:.2f} to {cells['SENS-05']['s2_band'][1]:.2f}).

### Independent step 3: Projected 2027 hand-arm tooling incident rates

1. Conformed {ctrl['tool_exposure_rows']} monthly exposure rows in `cell_tooling_exposure_2024_2026.csv` (reconciling {ctrl['tooling_to_badge_hours_ratio']:.4f} to badge shift hours) and {ctrl['vib_incident_rows']:,} events in `tool_vibration_incident_log_2024_2026.csv` (mapping Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`), measuring empirical pooled incident hazards of {s3p['r_legacy']:.2f} per 1,000 legacy pneumatic hours and {s3p['r_dc']:.2f} per 1,000 zero-reaction DC nutrunner hours (Empirical Bayes shrinkage `V_S3_eb_cell_rates` and cell-fixed-effect Poisson GLM `V_S3_cell_fe_poisson` sit inside every band).
2. Combined {ctrl['tool_removal_rows']} completed wear-out removals in `tool_overhaul_and_failure_log_2022_2026.csv` (failure events) with {ctrl['fleet_legacy_tools']} right-censored active legacy pneumatic wrenches on `2026-12-31` in `cell_tool_fleet_register_2026.csv`, fitting right-censored Weibull wear-out MLE (`k = {s3p['weibull_k']:.3f}` steep wear-out shape, `eta = {s3p['weibull_eta']:.1f}` cumulative operating hours; ignoring right-censored survivors collapses the fit to uncensored `k = {s3p['uncensored_k']:.3f}`, `eta = {s3p['uncensored_eta']:.1f}` hours).
3. Validated the survival law out-of-time on 2026 fleet removal fractions across four cumulative-age quartiles of the {s3p['f3_fleet25_n']} legacy pneumatic tools active on `2025-12-31` (RMSE {fal['f3_rmse']['golden']:.3f} vs {fal['f3_rmse']['rigorous']:.3f} constant-hazard exponential, {fal['f3_rmse']['ofs']:.3f} uncensored Weibull, and {fal['f3_rmse']['direct']:.3f} zero-removal trailing baseline).
4. Filtered `capital_ergonomics_plan_2027.xlsx` strictly to `APPROVED_2027` ({ctrl['draft_projects_dropped']} superseded `DRAFT_2026` immediate-scrap rows dropped) under the plant-wide `REPLACE_ON_REMOVAL` policy and integrated each active legacy wrench's conditional survival `S(u_0 + u) / S(u_0)` across its planned 2027 station duty hours (`SENS-05` aged fleet at {cells['SENS-05']['s3_duty_2027']:.0f} h duty converts rapidly to {cells['SENS-05']['s3_legacy_share_2027_pct']:.2f}% legacy share; `SEAL-07` fresher fleet at {cells['SEAL-07']['s3_duty_2027']:.0f} h duty retains {cells['SEAL-07']['s3_legacy_share_2027_pct']:.2f}% legacy share; right-censored Gamma, Log-Normal, Log-Logistic, Kaplan-Meier, Nelson-Aalen, and piecewise-exponential curves sit inside every band).
5. Result: 2027 hand-arm tooling incident rate (events per 1,000 operator-hours) is `SEAL-07` {cells['SEAL-07']['s3_vib_rate']:.2f} (band {cells['SEAL-07']['s3_band'][0]:.2f} to {cells['SEAL-07']['s3_band'][1]:.2f}), `SENS-05` {cells['SENS-05']['s3_vib_rate']:.2f} ({cells['SENS-05']['s3_band'][0]:.2f} to {cells['SENS-05']['s3_band'][1]:.2f}), `HYDR-06` {cells['HYDR-06']['s3_vib_rate']:.2f} ({cells['HYDR-06']['s3_band'][0]:.2f} to {cells['HYDR-06']['s3_band'][1]:.2f}), `PUMP-02` {cells['PUMP-02']['s3_vib_rate']:.2f} ({cells['PUMP-02']['s3_band'][0]:.2f} to {cells['PUMP-02']['s3_band'][1]:.2f}), `GEAR-04` {cells['GEAR-04']['s3_vib_rate']:.2f} ({cells['GEAR-04']['s3_band'][0]:.2f} to {cells['GEAR-04']['s3_band'][1]:.2f}), `VALV-01` {cells['VALV-01']['s3_vib_rate']:.2f} ({cells['VALV-01']['s3_band'][0]:.2f} to {cells['VALV-01']['s3_band'][1]:.2f}), and `ACTU-03` {cells['ACTU-03']['s3_vib_rate']:.2f} ({cells['ACTU-03']['s3_band'][0]:.2f} to {cells['ACTU-03']['s3_band'][1]:.2f}).

### Combine

1. Summed unrounded step rates before 2-decimal display rounding under `LPA_Ergonomic_Safety_Standard_2027.pdf` (`Total = MSD Overexertion + Cognitive Error + Hand-Arm Tooling`, Mandatory Workstation Redesign iff `>= {fig['threshold_rate']:.2f}` per 1,000 planned 2027 operator-hours, total {ctrl['total_planned_hours_2027']:,.0f} planned hours across 7 cells): Mandatory Workstation Redesign for {', '.join(f'`{c}` ({cells[c]["total_risk_rate"]:.2f})' for c in red_list)}; Routine Ergonomic Monitoring for {', '.join(f'`{c}` ({cells[c]["total_risk_rate"]:.2f})' for c in mon_list)}.
2. Independence check across the step lattice: omitting Step 1 alone drops `PUMP-02` to {lat['S1']['tot']['PUMP-02']:.2f} (Monitoring) and `VALV-01` to {lat['S1']['tot']['VALV-01']:.2f} (Monitoring); omitting Step 2 alone drops `ACTU-03` to {lat['S2']['tot']['ACTU-03']:.2f} (Monitoring); omitting Step 3 alone pushes `SENS-05` to {lat['S3']['tot']['SENS-05']:.2f} (false Redesign); omitting all three misses the open cells across all three channels.
3. Stability check: all {fig['cartesian']['n_combos']:,} Cartesian cross-specification combinations across the {fig['n_variants']} named blind variants and all {fig['perturbations_5pct']['n_tests']} component perturbations (+/-5%) produce {fig['cartesian']['n_flips']} designation flips; the thinnest boundary clearance is `{fig['min_margin_cell']}` at {fig['min_margin_val']:.2f} from the {fig['threshold_rate']:.2f} redesign line.
4. No competing estimate survives `LPA_Ergonomic_Safety_Standard_2027.pdf` and the three 2026 held-out checks (`F1` MAE {fal['f1_mae']['golden']:.2f}, `F2` MAE {fal['f2_mae']['golden']:.2f}, `F3` RMSE {fal['f3_rmse']['golden']:.3f}; composite {fal['composite_ratio']['golden']:.2f}x against {fal['composite_ratio']['rigorous']:.2f}x to {fal['composite_ratio']['over']:.2f}x across every shortcut route).

## Alternative Answers / Paths

Valid routes.
1. Unconstrained 7-day calendar-lag quadratic distributed lag for Step 1 (`V_S1_dist_lag_7d`): `PUMP-02` MSD {v_dlag['s1']['PUMP-02']:.2f}, `VALV-01` {v_dlag['s1']['VALV-01']:.2f}, `GEAR-04` {v_dlag['s1']['GEAR-04']:.2f}; same 7-cell Redesign/Monitoring call.
2. Zero-fatigue Jan-1 2027 boundary initialization for Step 1 (`V_S1_init_zero_2027`): `PUMP-02` MSD {v_init0['s1']['PUMP-02']:.2f}, `VALV-01` {v_init0['s1']['VALV-01']:.2f}, `GEAR-04` {v_init0['s1']['GEAR-04']:.2f}; same 7-cell Redesign/Monitoring call.
3. Pure badge-log exit hazard Kaplan-Meier attrition for Step 2 (`V_S2_badge_exit_km`): `ACTU-03` cognitive error {v_km['s2']['ACTU-03']:.2f}, `SEAL-07` {v_km['s2']['SEAL-07']:.2f}, `GEAR-04` {v_km['s2']['GEAR-04']:.2f}; same 7-cell Redesign/Monitoring call.
4. Combined badge-KM attrition and end-of-month discrete propagation (`V_S2_badge_km_eom`): `ACTU-03` cognitive error {v_bkeom['s2']['ACTU-03']:.2f}, `SEAL-07` {v_bkeom['s2']['SEAL-07']:.2f}; same 7-cell Redesign/Monitoring call.
5. Right-censored Gamma survival (`V_S3_gamma_surv`) and non-parametric Kaplan-Meier survival (`V_S3_kaplan_meier`) for Step 3: `SEAL-07` tooling vibration {v_gam['s3']['SEAL-07']:.2f} / {v_skm['s3']['SEAL-07']:.2f}, `SENS-05` {v_gam['s3']['SENS-05']:.2f} / {v_skm['s3']['SENS-05']:.2f}; same 7-cell Redesign/Monitoring call.
6. Joint alternative estimators across all three steps (`V_J1_dlag_km_gamma`): `SEAL-07` total {v_j1['tot']['SEAL-07']:.2f}, `PUMP-02` {v_j1['tot']['PUMP-02']:.2f}, `VALV-01` {v_j1['tot']['VALV-01']:.2f}, `ACTU-03` {v_j1['tot']['ACTU-03']:.2f}, `SENS-05` {v_j1['tot']['SENS-05']:.2f}; same 7-cell Redesign/Monitoring call.

Tempting wrong approaches.
1. Static single-shift tonnage GLM + zero-attrition Dec-2026 roster aging + constant-hazard exponential tool replacement: puts `PUMP-02` at {r_rig['tot']['PUMP-02']:.2f} (Monitoring), `VALV-01` {r_rig['tot']['VALV-01']:.2f} (Monitoring), `ACTU-03` {r_rig['tot']['ACTU-03']:.2f} (Monitoring), and `SENS-05` {r_rig['tot']['SENS-05']:.2f}, missing the open Redesign cells; ruled out by 2026 held-out checks (`F1` MAE {fal['f1_mae']['rigorous']:.2f} vs {fal['f1_mae']['golden']:.2f}, `F2` MAE {fal['f2_mae']['rigorous']:.2f} vs {fal['f2_mae']['golden']:.2f}, `F3` RMSE {fal['f3_rmse']['rigorous']:.3f} vs {fal['f3_rmse']['golden']:.3f}, composite {fal['composite_ratio']['rigorous']:.2f}x).
2. Trailing 2026 EHS, QA, and tooling vibration rates carried flat into 2027: puts `PUMP-02` at {r_dir['tot']['PUMP-02']:.2f} (Monitoring), `VALV-01` {r_dir['tot']['VALV-01']:.2f} (Monitoring), `ACTU-03` {r_dir['tot']['ACTU-03']:.2f} (Monitoring), `GEAR-04` {r_dir['tot']['GEAR-04']:.2f} (Redesign), and `SENS-05` {r_dir['tot']['SENS-05']:.2f} (Redesign), misclassifying the majority of cells; ruled out by 2026 held-out checks (`F1` MAE {fal['f1_mae']['direct']:.2f}, `F2` MAE {fal['f2_mae']['direct']:.2f}, `F3` RMSE {fal['f3_rmse']['direct']:.3f}, composite {fal['composite_ratio']['direct']:.2f}x).
"""
    with open(SUB_PATH, "w", encoding="utf-8") as f:
        f.write(text.strip() + "\n")
    print(f"Wrote {SUB_PATH} ({len(text)} chars).")


if __name__ == "__main__":
    write_submission()
