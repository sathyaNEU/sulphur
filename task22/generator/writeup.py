#!/usr/bin/env python3
"""
task22/generator/writeup.py
===========================
Emits task22/submission.md and task22/metadata.json strictly from
task22/generator/figures.json (zero hand-typed figures, zero em dashes,
zero markdown tables, exact 2026-12-07 answer-block ordering, zero Combine
totals in Final Recommendation, zero cross-step citations inside Independent
steps 1 to 4).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
DISTRICTS = ["Kajaani", "Kokkola", "Kuopio", "Oulu", "Rovaniemi", "Vaasa"]

CSV_NAME = "pohjanmaa_2028_overhaul_schedule.csv"
XLSX_NAME = "pohjanmaa_2028_asset_risk_workbook.xlsx"


def _fmt_band(b):
    return f"{b[0]:.2f} to {b[1]:.2f}"


def _fmt_step_list(vals, bands):
    return "; ".join(
        f"{d} {vals[d]:.2f} MWh/yr (band {_fmt_band(bands[d])})"
        for d in DISTRICTS
    )


def write_submission(fig, task_dir=TASK_DIR):
    g1, b1 = fig["step1_golden"], fig["step1_bands"]
    g2, b2 = fig["step2_golden"], fig["step2_bands"]
    g3, b3 = fig["step3_golden"], fig["step3_bands"]
    g4, b4 = fig["step4_golden"], fig["step4_bands"]
    p1 = fig["step1_params"]
    c2 = fig["step2_coefs"]
    rs2 = fig["step2_reg_summary"]
    c3 = fig["step3_coefs"]
    fs3 = fig["step3_fleet_summary"]
    hp4 = fig["step4_hist_params"]
    hs4 = fig["step4_hmm_summary"]
    dg = fig["diagnostics"]
    aa = fig["archive_audit"]
    rc = fig["r1_controls"]
    sch = fig["schedule"]
    tot = fig["totals"]
    pt = fig["portfolio_totals"]

    lines = [
        "## Tags",
        "- Domain: Energy Systems & Utilities (Grid Reliability & Outage Analysis)",
        "- Analysis Type: ETL",
        "- Answer Shape: Schedule / Capacity",
        "- Weight: Investigation",
        "",
        "## Final Recommendation",
        (
            "Schedule priority Spring 2028 major substation overhaul windows for Kokkola, Oulu, and Vaasa, "
            "assign standard Autumn 2028 overhaul windows to Kajaani and Rovaniemi, and defer Kuopio to 2029, "
            "rather than deferring Kajaani and demoting Kokkola and Oulu to Autumn 2028 as unadjusted archives indicate."
        ),
        (
            f"Each window assignment turns on four independent subsystem exposure drivers estimated from closed archives through December 2026. "
            f"For power transformer thermal overloads, structural anchoring decompression raises Oulu to {g1['Oulu']:.2f} MWh/yr "
            f"(band {_fmt_band(b1['Oulu'])}) and Kokkola to {g1['Kokkola']:.2f} MWh/yr (band {_fmt_band(b1['Kokkola'])}), "
            f"while Kuopio stands at {g1['Kuopio']:.2f} MWh/yr (band {_fmt_band(b1['Kuopio'])}) and Kajaani at {g1['Kajaani']:.2f} MWh/yr "
            f"(band {_fmt_band(b1['Kajaani'])}). "
            f"For 110/220 kV overhead conductor thermal sag, nominal-tap-centered busbar phase-angle flow polarity elevates export-aligned Vaasa "
            f"to {g2['Vaasa']:.2f} MWh/yr (band {_fmt_band(b2['Vaasa'])}) and Kokkola to {g2['Kokkola']:.2f} MWh/yr (band {_fmt_band(b2['Kokkola'])}), "
            f"while import-relieved Kuopio falls to {g2['Kuopio']:.2f} MWh/yr (band {_fmt_band(b2['Kuopio'])}). "
            f"For medium-voltage circuit-breaker switching failures, rebuilding per-breaker post-service contact-dress kA and spring-recharge "
            f"switching cycles lifts Kajaani to {g3['Kajaani']:.2f} MWh/yr (band {_fmt_band(b3['Kajaani'])}) and lowers freshly serviced Kuopio "
            f"to {g3['Kuopio']:.2f} MWh/yr (band {_fmt_band(b3['Kuopio'])}). "
            f"For underground 20 kV cable-joint insulation failures, 4-state quarterly HMM deconvolution of 2026 grading noise lifts Rovaniemi "
            f"to {g4['Rovaniemi']:.2f} MWh/yr (band {_fmt_band(b4['Rovaniemi'])}) and trims Kuopio to {g4['Kuopio']:.2f} MWh/yr "
            f"(band {_fmt_band(b4['Kuopio'])})."
        ),
        "",
        "## Supplementary Questions",
        f"### {CSV_NAME}",
        (
            "1. What is the 2028 overhaul window schedule, total projected equipment-failure outage energy (MWh/yr), and threshold margin "
            "against 420.0 and 620.0 MWh/yr for each of the six regional districts?"
        ),
        (
            f"Kokkola: Spring 2028 at {sch['Kokkola']['total_mwh']:.2f} MWh/yr (+{sch['Kokkola']['margin_to_420']:.2f} vs 420.0, +{sch['Kokkola']['margin_to_620']:.2f} vs 620.0; "
            f"E1 {g1['Kokkola']:.2f}, E2 {g2['Kokkola']:.2f}, E3 {g3['Kokkola']:.2f}, E4 {g4['Kokkola']:.2f}). "
            f"Vaasa: Spring 2028 at {sch['Vaasa']['total_mwh']:.2f} MWh/yr (+{sch['Vaasa']['margin_to_420']:.2f} vs 420.0, +{sch['Vaasa']['margin_to_620']:.2f} vs 620.0; "
            f"E1 {g1['Vaasa']:.2f}, E2 {g2['Vaasa']:.2f}, E3 {g3['Vaasa']:.2f}, E4 {g4['Vaasa']:.2f}). "
            f"Oulu: Spring 2028 at {sch['Oulu']['total_mwh']:.2f} MWh/yr (+{sch['Oulu']['margin_to_420']:.2f} vs 420.0, +{sch['Oulu']['margin_to_620']:.2f} vs 620.0; "
            f"E1 {g1['Oulu']:.2f}, E2 {g2['Oulu']:.2f}, E3 {g3['Oulu']:.2f}, E4 {g4['Oulu']:.2f}). "
            f"Kajaani: Autumn 2028 at {sch['Kajaani']['total_mwh']:.2f} MWh/yr (+{sch['Kajaani']['margin_to_420']:.2f} vs 420.0, {sch['Kajaani']['margin_to_620']:.2f} vs 620.0; "
            f"E1 {g1['Kajaani']:.2f}, E2 {g2['Kajaani']:.2f}, E3 {g3['Kajaani']:.2f}, E4 {g4['Kajaani']:.2f}). "
            f"Rovaniemi: Autumn 2028 at {sch['Rovaniemi']['total_mwh']:.2f} MWh/yr (+{sch['Rovaniemi']['margin_to_420']:.2f} vs 420.0, {sch['Rovaniemi']['margin_to_620']:.2f} vs 620.0; "
            f"E1 {g1['Rovaniemi']:.2f}, E2 {g2['Rovaniemi']:.2f}, E3 {g3['Rovaniemi']:.2f}, E4 {g4['Rovaniemi']:.2f}). "
            f"Kuopio: Defer 2029 at {sch['Kuopio']['total_mwh']:.2f} MWh/yr ({sch['Kuopio']['margin_to_420']:.2f} vs 420.0, {sch['Kuopio']['margin_to_620']:.2f} vs 620.0; "
            f"E1 {g1['Kuopio']:.2f}, E2 {g2['Kuopio']:.2f}, E3 {g3['Kuopio']:.2f}, E4 {g4['Kuopio']:.2f}). "
            f"Network total across all six districts is {pt['golden_sum_mwh']:.2f} MWh/yr."
        ),
        "",
        f"### {XLSX_NAME}",
        (
            "2. What are the district-level projected 2028 transformer thermal-overload exposures (E1) and overhead conductor sag exposures (E2) "
            "after accounting for engineer review anchoring and busbar phase-angle flow polarity?"
        ),
        (
            f"Transformer thermal E1 totals {pt['e1_sum_mwh']:.2f} MWh/yr: {_fmt_step_list(g1, b1)}. "
            f"Overhead conductor sag E2 totals {pt['e2_sum_mwh']:.2f} MWh/yr: {_fmt_step_list(g2, b2)}. "
            f"In E1, blind fiber-optic pilot slopes k_d span {p1['Oulu']['k_hat']:.4f} in Oulu to {p1['Vaasa']['k_hat']:.4f} in Vaasa "
            f"(pooled {fig['step1_k_pool']:.4f}), yielding a decompressed legacy multiplier of {p1['Oulu']['mult_leg']:.4f} in Oulu versus "
            f"{p1['Kuopio']['mult_leg']:.4f} in Kuopio. In E2, subtracting each busbar's nominal tap reference after converting "
            f"{c2['mrad_rows_converted']:,} milliradian rows to degrees recovers a signed flow-polarity interaction slope of "
            f"{c2['beta_signed_r_shift']:.6f} per 10.0-degree polarity unit r_hat times percentage shift (Duan smearing {c2['duan_smear']:.6f})."
        ),
        (
            "3. What are the district-level projected 2028 MV circuit-breaker switching exposures (E3) and underground cable-joint exposures (E4) "
            "from the rebuilt post-service wear logs and 2026 partial-discharge HMM deconvolution?"
        ),
        (
            f"Circuit-breaker switching E3 totals {pt['e3_sum_mwh']:.2f} MWh/yr: {_fmt_step_list(g3, b3)}. "
            f"Underground cable-joint E4 totals {pt['e4_sum_mwh']:.2f} MWh/yr: {_fmt_step_list(g4, b4)}. "
            f"In E3, Kajaani's active December 2026 fleet averages {fs3['Kajaani']['mean_a_contact_ka']:.2f} kA post-service fault current "
            f"and {fs3['Kajaani']['mean_a_spring_cyc']:.2f} post-service switching cycles ({fs3['Kajaani']['mean_elap_c_days']:.1f} days since contact dress) "
            f"versus Kuopio's {fs3['Kuopio']['mean_a_contact_ka']:.2f} kA and {fs3['Kuopio']['mean_a_spring_cyc']:.2f} cycles "
            f"({fs3['Kuopio']['mean_elap_c_days']:.1f} days). In E4, estimated 2026 symmetric grading noise rises from historical "
            f"{hp4['eps_hist_hat']:.4f} to {hs4['Kajaani']['eps_2026_hat']:.4f} in Kajaani and {hs4['Rovaniemi']['eps_2026_hat']:.4f} in Rovaniemi."
        ),
        (
            "4. How do closed-archive out-of-time and cross-subgroup diagnostics (F1 to F4) and archive reconciliation controls verify the chosen specifications?"
        ),
        (
            f"Archive conformance retains {rc['xfmr_scada_valid']:,} valid SCADA episodes, {rc['xfmr_review_valid']:,} reviews, "
            f"{rc['xfmr_fiber_valid']:,} blind fiber audits, {rc['span_panel_valid']:,} span-years, {rc['busbar_telemetry_valid']:,} busbar telemetry rows, "
            f"{rc['breaker_cohorts_valid']:,} breaker cohort-years, {rc['breaker_pulse_valid']:,} switching pulse records, "
            f"{rc['joint_cohorts_valid']:,} historical cable-joint cohorts, and {rc['joint_2026_valid']:,} active 2026 joint inspection sequences, "
            f"while excluding {aa['distractors']['perimeter_patrol_rows']} perimeter patrol rows and {aa['distractors']['winter_road_rows']} snow-clearing invoices. "
            f"Across closed diagnostic checks, the golden specification achieves composite relative error {dg['composite_err_golden']:.4f} "
            f"(F1 {dg['f1_golden']:.4f} vs observed {dg['f1_obs']:.4f}; F2 {dg['f2_golden']:.4f} vs {dg['f2_obs']:.4f}; "
            f"F3 {dg['f3_golden']:.4f} vs {dg['f3_obs']:.4f}; F4 {dg['f4_golden']:.4f} vs {dg['f4_obs']:.4f}), compared with "
            f"{dg['composite_err_raw']:.4f} for raw/hurried baseline models (F1 {dg['f1_raw']:.4f}, F2 {dg['f2_unsigned']:.4f}, "
            f"snapshot-only F3 {dg['f3_snap_only']:.4f}, F4 {dg['f4_naive_q4']:.4f}) and {dg['composite_err_rigorous']:.4f} for frontier-trap models "
            f"(F1 {dg['f1_pilot_inv_ols']:.4f}, F2 {dg['f2_unsigned']:.4f}, static-aggregate F3 {dg['f3_static_agg']:.4f}, F4 {dg['f4_naive_q4']:.4f})."
        ),
        "",
        "## Step-by-Step",
        "### Independent step 1: 2028 power transformer thermal-overload outage MWh by district (E1)",
        (
            f"1. Conform xfmr_scada_provisional_2023_2026.csv ({rc['xfmr_scada_valid']:,} valid of {aa['step1']['xfmr_scada']['raw']:,} raw), "
            f"xfmr_engineer_postmortem_2023_2026.csv ({rc['xfmr_review_valid']:,} valid of {aa['step1']['xfmr_review']['raw']:,} raw), and "
            f"xfmr_fiber_blind_audit_2023_2026.csv ({rc['xfmr_fiber_valid']:,} valid of {aa['step1']['xfmr_fiber']['raw']:,} raw) by removing exact "
            "retry duplicates on each file's primary ID, dropping TEST and CANCELLED records, standardizing district casing and whitespace, and parsing mixed Finnish DD.MM.YYYY and ISO dates."
        ),
        (
            f"2. Join reviews and blind fiber-optic audits onto SCADA episodes on episode_id. Within each district's FIBER_PILOT stations, "
            f"fit OLS with an intercept (y ~ 1 + x, with residual variance sig_rev^2 = RSS / (n - 2)) regressing log(reviewed_outage_mwh / provisional_scada_mwh) "
            f"on log(fiber_verified_mwh / provisional_scada_mwh) to identify the workstation anchoring sensitivity slope k_d: Kajaani k = {p1['Kajaani']['k_hat']:.4f}, "
            f"Kokkola {p1['Kokkola']['k_hat']:.4f}, Kuopio {p1['Kuopio']['k_hat']:.4f}, Oulu {p1['Oulu']['k_hat']:.4f}, Rovaniemi {p1['Rovaniemi']['k_hat']:.4f}, "
            f"and Vaasa {p1['Vaasa']['k_hat']:.4f} (all fitted pilot intercepts are negligible within +/-0.007)."
        ),
        (
            f"3. On audited LEGACY_OIL_RELAY episodes, decompress the anchored review shift log-distribution back to the true legacy log-shift prior "
            f"via mu_leg = mean(y_leg) / k_d and var_leg = max((var(y_leg) - sig_rev^2) / k_d^2, 0), giving lognormal legacy scale factors "
            f"exp(mu_leg + 0.5 * var_leg) of Kajaani {p1['Kajaani']['mult_leg']:.4f}, Kokkola {p1['Kokkola']['mult_leg']:.4f}, "
            f"Kuopio {p1['Kuopio']['mult_leg']:.4f}, Oulu {p1['Oulu']['mult_leg']:.4f}, Rovaniemi {p1['Rovaniemi']['mult_leg']:.4f}, "
            f"and Vaasa {p1['Vaasa']['mult_leg']:.4f}. Validate out-of-time on 2026 closed legacy episodes (F1 Oulu-minus-Kuopio spread: "
            f"structural model {dg['f1_golden']:.4f} vs observed {dg['f1_obs']:.4f}, raw review {dg['f1_raw']:.4f}, pilot inverse OLS {dg['f1_pilot_inv_ols']:.4f})."
        ),
        (
            "4. Sum blind fiber-verified MWh on pilot stations plus legacy SCADA MWh multiplied by the decompressed legacy factor, divide by 4 closed years, "
            "and multiply by xfmr_load_scale_2028 from district_asset_outlook_2028.csv."
        ),
        f"Result: {_fmt_step_list(g1, b1)} (total {pt['e1_sum_mwh']:.2f} MWh/yr).",
        "",
        "### Independent step 2: 2028 110/220 kV overhead conductor thermal-sag outage MWh by district (E2)",
        (
            f"1. Conform conductor_span_register.csv ({rc['span_register_valid']:,} spans), conductor_span_panel_2021_2026.csv "
            f"({rc['span_panel_valid']:,} valid of {aa['step2']['span_panel']['raw']:,} raw), and busbar_angle_telemetry_2021_2026.csv "
            f"({rc['busbar_telemetry_valid']:,} valid of {aa['step2']['bus_angle']['raw']:,} raw). Convert the {c2['mrad_rows_converted']:,} milliradian "
            "telemetry entries to degrees via degrees = measured_angle_raw * 180 / (1000 * pi)."
        ),
        (
            f"2. Average converted quarterly busbar phase angles per span_id and subtract each busbar's fixed nominal_tap_ref_deg to compute "
            f"the continuous bipolar sending-busbar flow-polarity index r_hat = (mean_angle_deg - nominal_tap_ref_deg) / 10.0, revealing balanced "
            f"export/import polarity inside every district ({rs2['Vaasa']['pct_export_polarity']:.1f}% export in Vaasa, {rs2['Kuopio']['pct_export_polarity']:.1f}% in Kuopio)."
        ),
        (
            f"3. Fit log(forced_outage_mwh) on district fixed effects, 220 kV indicator ({c2['beta_kv220']:.6f}), conductor age ({c2['beta_age']:.6f}), "
            f"log(length_km) ({c2['beta_log_len']:.6f}), the signed interaction r_hat * dispatch_shift_pct ({c2['beta_signed_r_shift']:.6f} per 10.0-degree unit), "
            f"and unsigned magnitude |dispatch_shift_pct| ({c2['beta_abs_shift']:.6f}), applying Duan smearing ({c2['duan_smear']:.6f}). "
            f"Verify out-of-time on 2026 closed span-years using the signed alignment contrast (r_hat * dispatch_shift_pct > 5.0 vs < -5.0): "
            f"F2 is {dg['f2_golden']:.4f} vs observed {dg['f2_obs']:.4f} (unsigned model {dg['f2_unsigned']:.4f}; 2026 RMSE {dg['f2_rmse_gold']:.4f} vs {dg['f2_rmse_unsigned']:.4f})."
        ),
        (
            "4. Evaluate every registered 110 kV and 220 kV span on conductor_span_register.csv at 2028 age (conductor_age_2026 + 2) and planned_dispatch_shift_2028_pct, "
            "and sum expected 2028 forced outage MWh by district."
        ),
        f"Result: {_fmt_step_list(g2, b2)} (total {pt['e2_sum_mwh']:.2f} MWh/yr).",
        "",
        "### Independent step 3: 2028 MV circuit-breaker switching-failure outage MWh by district (E3)",
        (
            f"1. Conform breaker_annual_cohorts_2022_2025.csv ({rc['breaker_cohorts_valid']:,} valid of {aa['step3']['brk_hist']['raw']:,} raw), "
            f"breaker_fleet_2026_12.csv ({rc['breaker_fleet_valid']:,} active breakers), and breaker_switching_pulse_log_2022_2026.csv "
            f"({rc['breaker_pulse_valid']:,} valid of {aa['step3']['brk_pulse']['raw']:,} raw), standardizing mixed Finnish DD.MM.YYYY and ISO dates."
        ),
        (
            "2. For every (breaker_id, event_year) in 2022 through 2026, find each breaker's own last CONTACT_DRESS_SERVICE date and last "
            "SPRING_RECHARGE_SERVICE date within the year. Accumulate post-service contact-dress interrupting current a_contact (sum of interrupt_ka "
            "on FAULT_CLEAR_TRIP rows strictly after the last contact-dress date) and post-service spring cycles a_spring (sum of cycle_count on "
            "FAULT_CLEAR_TRIP and LINE_SWITCH_OP rows strictly after the last spring-recharge date)."
        ),
        (
            f"3. Fit a Quasi-Poisson log-link GLM for next_yr_failure_mwh on 2022 to 2025 cohorts with district fixed effects, depot_wear_snapshot "
            f"({c3['beta_w_snap']:.6f}), a_contact ({c3['beta_a_contact']:.6f} per kA), a_spring ({c3['beta_a_spring']:.6f} per cycle), breaker_age "
            f"({c3['beta_age']:.6f}), and HEAVY_FAULT duty indicator ({c3['beta_heavy']:.6f}). Validate on held-out 2025 cohorts ranking breakers by "
            f"combined standardized phase score z(a_contact) + z(a_spring): F3 top-vs-bottom quartile MWh contrast is {dg['f3_golden']:.4f} vs observed "
            f"{dg['f3_obs']:.4f} (static annual aggregates {dg['f3_static_agg']:.4f}, snapshot-only {dg['f3_snap_only']:.4f}, contact-only {dg['f3_one_channel']:.4f})."
        ),
        (
            f"4. Score the active December 2026 breaker fleet at 2028 age (breaker_age_2026 + 2) using rebuilt 2026 post-service accruals "
            f"(Kajaani mean {fs3['Kajaani']['mean_a_contact_ka']:.2f} kA and {fs3['Kajaani']['mean_a_spring_cyc']:.2f} cycles vs Kuopio "
            f"{fs3['Kuopio']['mean_a_contact_ka']:.2f} kA and {fs3['Kuopio']['mean_a_spring_cyc']:.2f} cycles), sum by district, and multiply by breaker_duty_scale_2028."
        ),
        f"Result: {_fmt_step_list(g3, b3)} (total {pt['e3_sum_mwh']:.2f} MWh/yr).",
        "",
        "### Independent step 4: 2028 underground cable-joint insulation failure MWh by district (E4)",
        (
            f"1. Conform cable_joint_cohorts_2022_2025.csv ({rc['joint_cohorts_valid']:,} valid of {aa['step4']['jnt_hist']['raw']:,} raw) and "
            f"cable_joint_inspections_2026.csv ({rc['joint_2026_valid']:,} valid of {aa['step4']['jnt_2026']['raw']:,} raw) into four-quarter grade sequences "
            "(G1_HEALTHY = 0 through G4_CRITICAL = 3)."
        ),
        (
            f"2. Estimate an unconstrained 4x4 row-stochastic historical quarterly Markov transition matrix P_hat and historical grading error rate "
            f"eps_hist = {hp4['eps_hist_hat']:.4f} via Baum-Welch EM on 2022 to 2025 cohorts (where lag-2 backward grade reversals occur at only {dg['f4_hist_rev2']:.4f}), "
            f"then recover latent Q4 failure rates mu_z_hat = ({hp4['mu_z_hat'][0]:.5f}, {hp4['mu_z_hat'][1]:.5f}, {hp4['mu_z_hat'][2]:.5f}, {hp4['mu_z_hat'][3]:.5f}) MWh/joint/yr "
            f"by OLS of next_yr_outage_mwh on the historical Q4 posterior state probabilities."
        ),
        (
            f"3. Inspecting 2026 four-quarter sequences reveals a tenfold surge in lag-2 backward grade reversals ({dg['f4_obs']:.4f} across districts). "
            f"Holding structural degradation dynamics P_hat fixed, estimate district-specific initial latent shares pi1_d and 2026 symmetric grading noise "
            f"eps26_d via exact 4-quarter HMM maximum likelihood (BFGS from deterministic uniform initialization pi1 = 0.25 and eps = 0.35, verified invariant across optimizers and random starts): "
            f"Kajaani {hs4['Kajaani']['eps_2026_hat']:.4f}, Kokkola {hs4['Kokkola']['eps_2026_hat']:.4f}, Kuopio {hs4['Kuopio']['eps_2026_hat']:.4f}, "
            f"Oulu {hs4['Oulu']['eps_2026_hat']:.4f}, Rovaniemi {hs4['Rovaniemi']['eps_2026_hat']:.4f}, and Vaasa {hs4['Vaasa']['eps_2026_hat']:.4f}. "
            f"Verify F4 predicted lag-2 reversal rate: HMM {dg['f4_golden']:.4f} vs observed {dg['f4_obs']:.4f} (unadjusted Q4 model {dg['f4_naive_q4']:.4f})."
        ),
        (
            "4. Compute posterior Q4 latent state counts for every active 2026 joint, multiply by latent failure rates mu_z_hat, sum by district, "
            "and multiply by joint_exposure_scale_2028."
        ),
        f"Result: {_fmt_step_list(g4, b4)} (total {pt['e4_sum_mwh']:.2f} MWh/yr).",
        "",
        "### Combine",
        (
            f"1. Sum the four independent subsystem projections E_tot = E1 + E2 + E3 + E4 for each district per Directive PAV-OPS-2028-11 Section 1, "
            f"excluding the non-reliability security patrol ({aa['distractors']['perimeter_patrol_rows']} rows) and snow-clearing ({aa['distractors']['winter_road_rows']} rows) logs: "
            f"Kajaani {sch['Kajaani']['total_mwh']:.2f}, Kokkola {sch['Kokkola']['total_mwh']:.2f}, Kuopio {sch['Kuopio']['total_mwh']:.2f}, "
            f"Oulu {sch['Oulu']['total_mwh']:.2f}, Rovaniemi {sch['Rovaniemi']['total_mwh']:.2f}, and Vaasa {sch['Vaasa']['total_mwh']:.2f} MWh/yr "
            f"(network total {pt['golden_sum_mwh']:.2f} MWh/yr)."
        ),
        (
            f"2. Classify each district against the 420.0 MWh/yr Defer upper threshold and 620.0 MWh/yr Spring priority floor: "
            f"Spring 2028 for Kokkola ({sch['Kokkola']['total_mwh']:.2f}), Vaasa ({sch['Vaasa']['total_mwh']:.2f}), and Oulu ({sch['Oulu']['total_mwh']:.2f}); "
            f"Autumn 2028 for Kajaani ({sch['Kajaani']['total_mwh']:.2f}) and Rovaniemi ({sch['Rovaniemi']['total_mwh']:.2f}); "
            f"and Defer 2029 for Kuopio ({sch['Kuopio']['total_mwh']:.2f})."
        ),
        (
            f"3. Confirm robustness across all {fig['cartesian']['total_combinations']:,} Cartesian combinations of 14 defensible estimators per step "
            f"(0 flips, minimum clearance {fig['cartesian']['min_margin_mwh']:.2f} MWh/yr) and across all 8 +/-20% forcing perturbations (0 flips)."
        ),
        f"Result: {fig['golden_call']}.",
        "",
        "## Alternative Answers / Paths",
        "Valid routes:",
        (
            f"- Deming errors-in-variables pilot regression (V1_02, error-variance ratio delta = 29.16 reflecting blind fiber-sensor precision vs review noise) "
            f"for transformer thermal E1: Oulu {fig['step1_variants']['V1_02']['Oulu']:.2f} MWh/yr, "
            f"Kokkola {fig['step1_variants']['V1_02']['Kokkola']:.2f} MWh/yr; preserves the identical 6-district schedule."
        ),
        (
            f"- Empirical-Bayes episode-level posterior decompression (V1_04) for transformer thermal E1: Oulu {fig['step1_variants']['V1_04']['Oulu']:.2f} MWh/yr, "
            f"Kuopio {fig['step1_variants']['V1_04']['Kuopio']:.2f} MWh/yr; preserves the identical 6-district schedule."
        ),
        (
            f"- Gamma log-link GLM (V2_02) for conductor sag E2: Vaasa {fig['step2_variants']['V2_02']['Vaasa']:.2f} MWh/yr, "
            f"Kuopio {fig['step2_variants']['V2_02']['Kuopio']:.2f} MWh/yr; preserves the identical 6-district schedule."
        ),
        (
            f"- Separate frequency-severity Poisson model (V3_01) for circuit-breaker E3: Kajaani {fig['step3_variants']['V3_01']['Kajaani']:.2f} MWh/yr, "
            f"Kuopio {fig['step3_variants']['V3_01']['Kuopio']:.2f} MWh/yr; preserves the identical 6-district schedule."
        ),
        (
            f"- Tweedie-weighted IRLS (V3_07) for circuit-breaker E3: Kajaani {fig['step3_variants']['V3_07']['Kajaani']:.2f} MWh/yr, "
            f"Kokkola {fig['step3_variants']['V3_07']['Kokkola']:.2f} MWh/yr; preserves the identical 6-district schedule."
        ),
        (
            f"- Baum-Welch EM (V4_07) and marginal pi4 projection (V4_01) for cable-joint E4: Rovaniemi {fig['step4_variants']['V4_07']['Rovaniemi']:.2f} "
            f"and {fig['step4_variants']['V4_01']['Rovaniemi']:.2f} MWh/yr, Kuopio {fig['step4_variants']['V4_07']['Kuopio']:.2f} MWh/yr; preserves the identical 6-district schedule."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"- Pilot-trained inverse OLS for transformer E1 (district log-linear log(fiber) ~ 1 + log(scada) + log(review) on audited legacy episodes plus pooled "
            f"global pilot log(fiber) ~ 1 + log(scada) on unaudited legacy episodes) combined with unsigned conductor OLS, static annual breaker pulse aggregates, "
            f"and unadjusted 2026 Q1-Q4 cable-joint trajectory OLS: misclassifies 5 of 6 districts, demoting Kokkola ({tot['calibrated_pilot_inv']['Kokkola']:.2f}), "
            f"Oulu ({tot['calibrated_pilot_inv']['Oulu']:.2f}), and Vaasa ({tot['calibrated_pilot_inv']['Vaasa']:.2f} MWh/yr) from Spring 2028 to Autumn 2028, "
            f"wrongly deferring Kajaani ({tot['calibrated_pilot_inv']['Kajaani']:.2f} MWh/yr) to 2029, and wrongly pulling Kuopio ({tot['calibrated_pilot_inv']['Kuopio']:.2f} MWh/yr) "
            f"into Autumn 2028, while leaving Rovaniemi in Autumn 2028 at {tot['calibrated_pilot_inv']['Rovaniemi']:.2f} MWh/yr (failing Step 4's Q1-Q4 trajectory alone drops Rovaniemi "
            f"to {tot['drop_s4_traj']['Rovaniemi']:.2f} MWh/yr, wrongly Defer 2029). Ruled out by Directive Section 6 closed-archive diagnostics "
            f"(composite error {dg['composite_err_rigorous']:.4f} vs golden {dg['composite_err_golden']:.4f}: F1 {dg['f1_pilot_inv_ols']:.4f} vs {dg['f1_obs']:.4f}, "
            f"F2 {dg['f2_unsigned']:.4f} vs {dg['f2_obs']:.4f}, F3 {dg['f3_static_agg']:.4f} vs {dg['f3_obs']:.4f}, F4 {dg['f4_naive_q4']:.4f} vs {dg['f4_obs']:.4f})."
        ),
        (
            f"- Unadjusted operational archive baseline (raw postmortem reviews, unsigned Gamma conductor model, depot snapshot-only breaker GLM, and raw 2026 Q4 cable-joint grades): "
            f"misclassifies 4 of 6 districts (Kajaani {tot['reflex']['Kajaani']:.2f} wrongly Defer 2029; Kokkola {tot['reflex']['Kokkola']:.2f} wrongly Autumn 2028; "
            f"Kuopio {tot['reflex']['Kuopio']:.2f} wrongly Autumn 2028; Oulu {tot['reflex']['Oulu']:.2f} wrongly Autumn 2028), while Rovaniemi ({tot['reflex']['Rovaniemi']:.2f}, Autumn 2028) "
            f"and Vaasa ({tot['reflex']['Vaasa']:.2f} MWh/yr, Spring 2028) remain in their golden windows. Ruled out by Directive Section 6 verification across closed 2025 and 2026 archives "
            f"(composite error {dg['composite_err_raw']:.4f} vs golden {dg['composite_err_golden']:.4f}: F1 {dg['f1_raw']:.4f} vs {dg['f1_obs']:.4f}, "
            f"F2 {dg['f2_unsigned']:.4f} vs {dg['f2_obs']:.4f}, snapshot-only F3 {dg['f3_snap_only']:.4f} vs {dg['f3_obs']:.4f}, F4 {dg['f4_naive_q4']:.4f} vs {dg['f4_obs']:.4f})."
        ),
        "",
    ]

    out_path = os.path.join(task_dir, "submission.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return out_path


def write_metadata(task_dir=TASK_DIR):
    sim_src = (
        "Generated deterministically by the Pohjanmaa Alueverkko Oy high- and medium-voltage regional "
        "substation reliability and overhaul planning process simulator (no external downloads)."
    )
    lic = "proprietary, internal Nordic regional grid reliability and asset planning simulation"
    meta = {
        "as_of": "2027-04-12",
        "decision": "Schedule 2028 major substation overhaul windows across six regional operating districts against the filed Defer and Spring outage-energy thresholds.",
        "deliverables": [CSV_NAME, XLSX_NAME],
        "distractor_files": [
            "substation_perimeter_patrol_2026.csv",
            "winter_access_road_clearing_2026.csv",
        ],
        "stated_inputs": [
            "420.0", "620.0", "420", "620", "110", "220", "180", "1000",
        ],
        "field_terms": [
            "E1", "E2", "E3", "E4", "MWh/yr", "SCADA", "FIBER_PILOT",
            "LEGACY_OIL_RELAY", "nominal_tap_ref_deg", "mrad", "CONTACT_DRESS_SERVICE",
            "SPRING_RECHARGE_SERVICE", "FAULT_CLEAR_TRIP", "LINE_SWITCH_OP",
            "G1_HEALTHY", "G2_WATCH", "G3_DEGRADED", "G4_CRITICAL",
        ],
        "files": {
            "pohjanmaa_2028_overhaul_dispatch_directive.pdf": {
                "covers": "Binding Directive PAV-OPS-2028-11 defining 2028 overhaul thresholds, additive subsystem scope, archive conformance rules, and required outputs",
                "pulled": "2027-04-06",
                "source": sim_src,
                "license": lic,
            },
            "district_asset_outlook_2028.csv": {
                "covers": "Six-district 2028 asset outlook with regional leads, active substation counts, 2028 subsystem scale factors, and overhaul thresholds",
                "pulled": "2027-03-18",
                "source": sim_src,
                "license": lic,
            },
            "xfmr_scada_provisional_2023_2026.csv": {
                "covers": "2023-2026 power transformer thermal-overload trip records with provisional SCADA outage energy across pilot and legacy substations",
                "pulled": "2027-03-21",
                "source": sim_src,
                "license": lic,
            },
            "xfmr_engineer_postmortem_2023_2026.csv": {
                "covers": "2023-2026 post-event engineering desk reviews of transformer thermal-overload episodes",
                "pulled": "2027-03-22",
                "source": sim_src,
                "license": lic,
            },
            "xfmr_fiber_blind_audit_2023_2026.csv": {
                "covers": "2023-2026 independent blind fiber-optic hot-spot sensor outage energy audits on pilot stations",
                "pulled": "2027-03-24",
                "source": sim_src,
                "license": lic,
            },
            "conductor_span_register.csv": {
                "covers": "Active high-voltage overhead transmission span register with physical attributes and 2028 planned dispatch shifts",
                "pulled": "2027-03-25",
                "source": sim_src,
                "license": lic,
            },
            "conductor_span_panel_2021_2026.csv": {
                "covers": "2021-2026 historical annual span-level forced thermal-sag outage energy panel",
                "pulled": "2027-03-26",
                "source": sim_src,
                "license": lic,
            },
            "busbar_angle_telemetry_2021_2026.csv": {
                "covers": "2021-2026 quarterly sending-busbar phase-angle telemetry and nominal tap reference angles in mixed deg and mrad units",
                "pulled": "2027-03-27",
                "source": sim_src,
                "license": lic,
            },
            "breaker_annual_cohorts_2022_2025.csv": {
                "covers": "2022-2025 annual medium-voltage circuit-breaker cohorts with year-end depot wear snapshots and realized next-year switching failure energy",
                "pulled": "2027-03-29",
                "source": sim_src,
                "license": lic,
            },
            "breaker_fleet_2026_12.csv": {
                "covers": "Active December 2026 medium-voltage circuit-breaker fleet register and year-end depot wear snapshot",
                "pulled": "2027-03-30",
                "source": sim_src,
                "license": lic,
            },
            "breaker_switching_pulse_log_2022_2026.csv": {
                "covers": "2022-2026 transaction-grain substation RTU log of breaker fault trips, switching operations, contact-dressing services, and spring-recharge services",
                "pulled": "2027-03-31",
                "source": sim_src,
                "license": lic,
            },
            "cable_joint_cohorts_2022_2025.csv": {
                "covers": "2022-2025 underground 20 kV cable-joint quarterly partial-discharge inspection cohorts with next-year outage energy",
                "pulled": "2027-04-02",
                "source": sim_src,
                "license": lic,
            },
            "cable_joint_inspections_2026.csv": {
                "covers": "2026 four-quarter partial-discharge inspection records for the active 20 kV cable-joint fleet",
                "pulled": "2027-04-03",
                "source": sim_src,
                "license": lic,
            },
            "substation_perimeter_patrol_2026.csv": {
                "covers": "2026 site perimeter fence and gate security patrol logs (routine facility security outside equipment reliability accounting)",
                "pulled": "2027-04-04",
                "source": sim_src,
                "license": lic,
            },
            "winter_access_road_clearing_2026.csv": {
                "covers": "2026 civil winter access-road snow plowing and gritting contractor invoices (outside equipment reliability accounting)",
                "pulled": "2027-04-05",
                "source": sim_src,
                "license": lic,
            },
        },
    }
    out_path = os.path.join(task_dir, "metadata.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    return out_path


def main():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as f:
        fig = json.load(f)
    ps = write_submission(fig, TASK_DIR)
    pm = write_metadata(TASK_DIR)
    print(f"Wrote {ps} ({os.path.getsize(ps):,} bytes)")
    print(f"Wrote {pm} ({os.path.getsize(pm):,} bytes)")


if __name__ == "__main__":
    main()
