#!/usr/bin/env python3
"""Emit task22/submission.md deterministically from generator/figures.json following
submission-writeup, steps_block_check.py, figures_check.py, and golden-realism rules.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402


def _fmt_p5(d, dp=3):
    return ", ".join(f"{p} {d[p]:.{dp}f}" for p in WD.PERIODS)


def build_writeup():
    fig_path = os.path.join(HERE, "figures.json")
    with open(fig_path, encoding="utf-8") as fh:
        f = json.load(fh)

    e1 = f["step1_golden"]
    e2 = f["step2_golden"]
    e3 = f["step3_golden"]
    b1 = f["step1_bands"]
    b2 = f["step2_bands"]
    b3 = f["step3_bands"]
    r1c = f["r1_controls"]
    rc = f["raw_counts"]
    d1 = f["step1_diagnostics"]
    d2 = f["step2_diagnostics"]
    d3 = f["step3_diagnostics"]
    fal = f["falsification"]
    cb = f["combine"]
    lat = f["lattice_net_voll"]
    lat_c = f["lattice_commitments"]
    vr = f["valid_routes"]

    wa = f["wrong_approach_diagnostics"]

    s1_rig = f["step1_routes"]["rigorous"]
    s1_dir = f["step1_routes"]["direct"]
    s1_1f = f["step1_routes"]["onefact"]
    s1_cfe_mse = d1["circuit_fe_mse"]
    s1_cfe_duan = d1["circuit_fe_duan"]
    s2_rig = f["step2_routes"]["rigorous"]
    s2_dir = f["step2_routes"]["direct"]
    s2_1f = f["step2_routes"]["onefact"]
    s3_rig = f["step3_routes"]["rigorous"]
    s3_dir = f["step3_routes"]["direct"]
    s3_1f = f["step3_routes"]["onefact"]
    s3_cut = f["step3_routes"]["cutoff"]
    s3_gr = f["step3_gross_bsp"]
    s3_off = f["step3_cogen_offset"]

    lines = [
        "## Tags",
        "",
        "Domain: Engineering and Physical Sciences",
        "Subdomain: Energy Systems & Utilities",
        "Task type: Grid reliability & outage analysis",
        "Analysis type: Data Extraction & Conformation (ETL / Pipeline Build)",
        "",
        "## Final Recommendation",
        "",
        (
            "Exercise Caledonian Grid's synchronous-condenser call-off option in P08_Nov, P10_Jan, and P12_Mar "
            "while leaving P09_Dec and P11_Feb uncontracted, rejecting both leaving all core winter periods uncontracted "
            "and the inverted P09_Dec-only call produced by unconformed single-table shortcuts. "
            f"Under the Winter 2027/28 transfer plan, conformed HV corridor thermal-overload VoLL exposure reaches "
            f"{e1['P08_Nov']:.3f} GBP M in P08_Nov, {e1['P10_Jan']:.3f} GBP M in P10_Jan, and {e1['P12_Mar']:.3f} GBP M "
            f"in P12_Mar, compared with {e1['P09_Dec']:.3f} GBP M in P09_Dec and {e1['P11_Feb']:.3f} GBP M in P11_Feb. "
            f"Date-anchored non-corridor N-1 forced-outage VoLL exposure under 30-year Met Office normal weather reaches "
            f"{e2['P08_Nov']:.3f} GBP M in P08_Nov, {e2['P10_Jan']:.3f} GBP M in P10_Jan, and {e2['P12_Mar']:.3f} GBP M "
            f"in P12_Mar, versus {e2['P09_Dec']:.3f} GBP M in P09_Dec and {e2['P11_Feb']:.3f} GBP M in P11_Feb. "
            f"Net ALS/FR reliability relief across the transmission and distribution interface narrows during high-wind "
            f"winter peaks to {e3['P08_Nov']:.3f} GBP M in P08_Nov, {e3['P10_Jan']:.3f} GBP M in P10_Jan, and "
            f"{e3['P12_Mar']:.3f} GBP M in P12_Mar, versus {e3['P09_Dec']:.3f} GBP M in P09_Dec and "
            f"{e3['P11_Feb']:.3f} GBP M in P11_Feb, committing {f['total_commitment_gbp_m']:.2f} GBP M across three exercised periods."
        ),
        "",
        "## Supplementary Questions",
        "",
        f"### {WD.GOLDEN_FILES['csv']}",
        (
            "Dispatch-ready CSV holding five core Winter 2027/28 operating period rows (P08_Nov through P12_Mar) "
            "and a Winter_Total summary row with start and end dates, E1, E2, E3, Net VoLL exposure, call-off fees, "
            "exercise flags, and committed standby fees in GBP millions."
        ),
        "",
        "1. Projected Winter 2027/28 HV corridor thermal-overload VoLL exposure under the transfer plan (GBP millions, at GBP 17,000 per MWh):",
        f"a. P08_Nov: {e1['P08_Nov']:.3f} GBP M (admissible band {b1['P08_Nov'][0]:.3f} to {b1['P08_Nov'][1]:.3f} GBP M)",
        f"b. P09_Dec: {e1['P09_Dec']:.3f} GBP M (admissible band {b1['P09_Dec'][0]:.3f} to {b1['P09_Dec'][1]:.3f} GBP M)",
        f"c. P10_Jan: {e1['P10_Jan']:.3f} GBP M (admissible band {b1['P10_Jan'][0]:.3f} to {b1['P10_Jan'][1]:.3f} GBP M)",
        f"d. P11_Feb: {e1['P11_Feb']:.3f} GBP M (admissible band {b1['P11_Feb'][0]:.3f} to {b1['P11_Feb'][1]:.3f} GBP M)",
        f"e. P12_Mar: {e1['P12_Mar']:.3f} GBP M (admissible band {b1['P12_Mar'][0]:.3f} to {b1['P12_Mar'][1]:.3f} GBP M)",
        "",
        "2. Projected Winter 2027/28 non-corridor forced-outage VoLL exposure under 30-year Met Office normal winter weather (GBP millions, at GBP 17,000 per MWh):",
        f"a. P08_Nov: {e2['P08_Nov']:.3f} GBP M (admissible band {b2['P08_Nov'][0]:.3f} to {b2['P08_Nov'][1]:.3f} GBP M)",
        f"b. P09_Dec: {e2['P09_Dec']:.3f} GBP M (admissible band {b2['P09_Dec'][0]:.3f} to {b2['P09_Dec'][1]:.3f} GBP M)",
        f"c. P10_Jan: {e2['P10_Jan']:.3f} GBP M (admissible band {b2['P10_Jan'][0]:.3f} to {b2['P10_Jan'][1]:.3f} GBP M)",
        f"d. P11_Feb: {e2['P11_Feb']:.3f} GBP M (admissible band {b2['P11_Feb'][0]:.3f} to {b2['P11_Feb'][1]:.3f} GBP M)",
        f"e. P12_Mar: {e2['P12_Mar']:.3f} GBP M (admissible band {b2['P12_Mar'][0]:.3f} to {b2['P12_Mar'][1]:.3f} GBP M)",
        "",
        "3. Projected Winter 2027/28 net ALS/FR reliability relief across the transmission and distribution interface (GBP millions, at GBP 17,000 per MWh):",
        f"a. P08_Nov: {e3['P08_Nov']:.3f} GBP M (admissible band {b3['P08_Nov'][0]:.3f} to {b3['P08_Nov'][1]:.3f} GBP M)",
        f"b. P09_Dec: {e3['P09_Dec']:.3f} GBP M (admissible band {b3['P09_Dec'][0]:.3f} to {b3['P09_Dec'][1]:.3f} GBP M)",
        f"c. P10_Jan: {e3['P10_Jan']:.3f} GBP M (admissible band {b3['P10_Jan'][0]:.3f} to {b3['P10_Jan'][1]:.3f} GBP M)",
        f"d. P11_Feb: {e3['P11_Feb']:.3f} GBP M (admissible band {b3['P11_Feb'][0]:.3f} to {b3['P11_Feb'][1]:.3f} GBP M)",
        f"e. P12_Mar: {e3['P12_Mar']:.3f} GBP M (admissible band {b3['P12_Mar'][0]:.3f} to {b3['P12_Mar'][1]:.3f} GBP M)",
        "",
        f"### {WD.GOLDEN_FILES['xlsx']}",
        (
            "Seven-sheet operations review workbook opening directly on CallOff_Schedule with live links to "
            "Corridor_Thermal, Calendar_Outages, BSP_CoGen_Relief, Historical_Checks, Method_Comparison, and "
            "Methodology_Basis, accompanied by three summary charts."
        ),
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: Winter 2027/28 HV corridor thermal-overload VoLL exposure under the transfer plan",
        (
            f"1. Reconcile hv_corridor_register.csv ({r1c['corridors_active']} active 132 kV, 275 kV, and 400 kV circuits), "
            f"corridor_outages_fy24_fy27.csv ({rc['corridor_out_raw_rows']:,} raw rows cleaned to {r1c['corridor_outages_clean_rows']:,} "
            f"active corridor-periods after normalizing keys, deduplicating repeated rows, and retaining ACTIVE operational "
            f"records per caledonian_winter28_adequacy_brief.pdf Section 6), hv_bus_scada_weekly_fy24_fy27.csv "
            f"({rc['scada_raw_rows']:,} raw rows cleaned to {r1c['scada_clean_rows']:,} active corridor-weeks across 80 winter weeks), "
            f"and winter28_corridor_transfer_outlook.csv ({rc['corridor_plan_rows']:,} filed Winter 2027/28 circuit-periods)."
        ),
        (
            f"2. Compute each circuit's signed baseline net loading r_c = mean((bus_load_mw - bus_gen_mw) / thermal_rating_mw) "
            f"across all 80 winter SCADA weeks. The Scottish HV fleet splits evenly between {r1c['corridors_importing']} net-importing "
            f"demand corridors (mean r_c = +{d1['mean_r_importing']:.3f}) and {r1c['corridors_exporting']} net-exporting renewable "
            f"corridors (mean r_c = {d1['mean_r_exporting']:.3f}). Because opposite-signed corridors respond in opposite directions "
            f"to a signed transfer shift, unconditional historical period means look flat ({d1['direct_min']:.3f} to "
            f"{d1['direct_max']:.3f} GBP M across {_fmt_p5(s1_dir, 3)}) and a pooled flow-blind regression returns an "
            f"insignificant shift slope (pooled delta t = {fal['F1_pooled_delta_t']:+.2f})."
        ),
        (
            f"3. Fit a deterministic closed-form log-OLS corridor outage specification (no random seed) on period indicators, "
            f"log(length_km / 45), age / 20 (measured to 4 April 2027 close per Section 3), voltage-tier dummies, |r_c|, "
            f"signed interaction r_c * transfer_shift (fitted slope {d1['kappa_hat']:.3f}), transfer_shift, and transfer_shift^2 "
            f"with Duan smearing ({d1['duan_smearing']:.4f}), then forecast all {rc['corridor_plan_rows']:,} Winter 2027/28 "
            f"circuit-periods and monetize at GBP 0.017 million per MWh (Section 2). A flow-blind period-and-year FE panel "
            f"on physical controls, |transfer_shift|, transfer_shift, and transfer_shift^2 (Duan smearing) collapses every "
            f"period to {s1_rig['P08_Nov']:.3f}, {s1_rig['P09_Dec']:.3f}, {s1_rig['P10_Jan']:.3f}, {s1_rig['P11_Feb']:.3f}, "
            f"and {s1_rig['P12_Mar']:.3f} GBP M (a flow-blind circuit-FE panel gives {s1_cfe_mse['P08_Nov']:.3f}, "
            f"{s1_cfe_mse['P09_Dec']:.3f}, {s1_cfe_mse['P10_Jan']:.3f}, {s1_cfe_mse['P11_Feb']:.3f}, and "
            f"{s1_cfe_mse['P12_Mar']:.3f} GBP M with exp(0.5 * mse) smearing, or {s1_cfe_duan['P08_Nov']:.3f}, "
            f"{s1_cfe_duan['P09_Dec']:.3f}, {s1_cfe_duan['P10_Jan']:.3f}, {s1_cfe_duan['P11_Feb']:.3f}, and "
            f"{s1_cfe_duan['P12_Mar']:.3f} GBP M with Duan smearing; a voltage-tier proxy lands {s1_1f['P08_Nov']:.3f}, "
            f"{s1_1f['P09_Dec']:.3f}, {s1_1f['P10_Jan']:.3f}, {s1_1f['P11_Feb']:.3f}, and {s1_1f['P12_Mar']:.3f} GBP M). "
            f"All flow-blind shortcuts are refuted by the out-of-time FY2025/26 to FY2026/27 stressing-minus-relieving log-EUE "
            f"contrast for |transfer_shift| >= 0.10 (n = {fal['F1_n_te']:,}: observed {fal['F1_obs_gap']:.4f}, conformed SCADA "
            f"prediction {fal['F1_golden_gap']:.4f}, error {fal['F1_golden_err']:.4f}, versus flow-blind FE prediction "
            f"{fal['F1_rigorous_gap']:.4f}, error {fal['F1_rigorous_err']:.4f}, {fal['F1_ratio']:.1f}x worse; flow-blind "
            f"physical prediction {fal['F1_phys_gap']:.4f}, error {fal['F1_phys_err']:.4f}, {fal['F1_phys_ratio']:.1f}x worse; "
            f"full out-of-time log-RMSE {fal['F1_oot_rmse_gold']:.4f} vs {fal['F1_oot_rmse_fe']:.4f})."
        ),
        (
            f"4. Result: Winter 2027/28 HV corridor thermal-overload VoLL exposure is "
            f"P08_Nov {e1['P08_Nov']:.3f} GBP M (band {b1['P08_Nov'][0]:.3f} to {b1['P08_Nov'][1]:.3f}), "
            f"P09_Dec {e1['P09_Dec']:.3f} GBP M (band {b1['P09_Dec'][0]:.3f} to {b1['P09_Dec'][1]:.3f}), "
            f"P10_Jan {e1['P10_Jan']:.3f} GBP M (band {b1['P10_Jan'][0]:.3f} to {b1['P10_Jan'][1]:.3f}), "
            f"P11_Feb {e1['P11_Feb']:.3f} GBP M (band {b1['P11_Feb'][0]:.3f} to {b1['P11_Feb'][1]:.3f}), and "
            f"P12_Mar {e1['P12_Mar']:.3f} GBP M (band {b1['P12_Mar'][0]:.3f} to {b1['P12_Mar'][1]:.3f})."
        ),
        "",
        "### Independent step 2: Winter 2027/28 non-corridor forced-outage VoLL exposure under normal winter weather",
        (
            f"1. Reconcile noncorridor_outages_weekly_fy24_fy27.csv ({rc['noncorr_raw_rows']:,} raw rows cleaned to "
            f"{r1c['noncorr_clean_rows']} active region-weeks across {r1c['hist_operating_weeks']} operating weeks from "
            f"FY2023/24 through 53-week FY2026/27), operating_calendar_fy24_fy28.csv ({rc['op_cal_rows']} operating weeks with exact "
            f"Monday-to-Sunday dates), and scotland_met_daily_1997_2027.csv ({rc['met_raw_rows']:,} raw rows cleaned to "
            f"{r1c['met_clean_rows']:,} valid daily zone readings across 30 years after deduplicating and retaining VALID records)."
        ),
        (
            f"2. Join each historical operating week strictly to its seven exact calendar dates via operating_calendar_fy24_fy28.csv "
            f"and compute the Scotland-wide unweighted four-zone daily mean frost degree-days and peak wind gusts alongside the "
            f"30-year calendar-date climate normal per caledonian_winter28_adequacy_brief.pdf Section 4. Because four 52-week years "
            f"and the 53-week FY2026/27 long year shifted historical operating-week numbers {d2['hist_shift_days_min']} to "
            f"{d2['hist_shift_days_max']} days earlier than FY2027/28 (four-year mean {d2['hist_shift_days_mean']:.2f} days across "
            f"non-leap-affected W31 to W48, or {d2['hist_shift_days_mean_w31_w50']:.2f} days across all 20 winter weeks W31 to W50 "
            f"including leap-year weeks, with FY2026/27 Week 53 snapping FY2027/28 forward by +{d2['w53_snap_days']} days), "
            f"operating-week indices misalign date-anchored Scottish winter outage regimes even when in-sample operating-week FE "
            f"fit reaches R^2 = {d2['opweek_fe_r2']:.3f}."
        ),
        (
            f"3. Deconvolve the {r1c['hist_operating_weeks']} weekly system outage totals onto continuous fixed 365-day calendar "
            f"day-of-year (mapping 29 February to doy365 = 58.5 so post-February-29 dates stay anchored across leap and non-leap "
            f"years) using a deterministic closed-form periodic Fourier daily basis (K = 16 harmonics, second-order harmonic ridge "
            f"penalty 12.0 * (k / 10)^2 on the daily-summed basis, with 12.0 * (2*pi*k / 52)^2 staying within "
            f"{d2['fourier_2pik52_max_diff']:.3f} GBP M, no random seed) jointly with weekly summed frost degree-days (fitted slope "
            f"{d2['beta_frost_hat']:.3f} MWh per frost-dd) and wind gusts (fitted slope {d2['beta_gust_hat']:.4f} MWh per kt), "
            f"then integrate across the exact 28 calendar days of each Winter 2027/28 operating period (including 29 February 2028 "
            f"in P12_Mar) at 30-year Met Office normals and value at GBP 0.017 million per MWh. A 52-week operating-week FE weather "
            f"regression yields {s2_rig['P08_Nov']:.3f}, {s2_rig['P09_Dec']:.3f}, {s2_rig['P10_Jan']:.3f}, {s2_rig['P11_Feb']:.3f}, "
            f"and {s2_rig['P12_Mar']:.3f} GBP M (raw operating-week means give {s2_dir['P08_Nov']:.3f}, {s2_dir['P09_Dec']:.3f}, "
            f"{s2_dir['P10_Jan']:.3f}, {s2_dir['P11_Feb']:.3f}, and {s2_dir['P12_Mar']:.3f} GBP M, and a crude +1-week shift "
            f"overshoots to {s2_1f['P08_Nov']:.3f}, {s2_1f['P09_Dec']:.3f}, {s2_1f['P10_Jan']:.3f}, {s2_1f['P11_Feb']:.3f}, and "
            f"{s2_1f['P12_Mar']:.3f} GBP M); all three are refuted on held-out FY2026/27 winter periods (trained on FY2023/24 to "
            f"FY2025/26: daily deconvolution MAE {fal['F2_golden_mae']:.3f} GBP M vs operating-week FE MAE {fal['F2_rigorous_mae']:.3f} "
            f"GBP M, {fal['F2_rigorous_ratio']:.1f}x worse, and +1-week shift MAE {fal['F2_shift_1wk_mae']:.3f} GBP M, "
            f"{fal['F2_shift_ratio']:.1f}x worse)."
        ),
        (
            f"4. Result: Winter 2027/28 non-corridor forced-outage VoLL exposure under 30-year normal winter weather is "
            f"P08_Nov {e2['P08_Nov']:.3f} GBP M (band {b2['P08_Nov'][0]:.3f} to {b2['P08_Nov'][1]:.3f}), "
            f"P09_Dec {e2['P09_Dec']:.3f} GBP M (band {b2['P09_Dec'][0]:.3f} to {b2['P09_Dec'][1]:.3f}), "
            f"P10_Jan {e2['P10_Jan']:.3f} GBP M (band {b2['P10_Jan'][0]:.3f} to {b2['P10_Jan'][1]:.3f}), "
            f"P11_Feb {e2['P11_Feb']:.3f} GBP M (band {b2['P11_Feb'][0]:.3f} to {b2['P11_Feb'][1]:.3f}), and "
            f"P12_Mar {e2['P12_Mar']:.3f} GBP M (band {b2['P12_Mar'][0]:.3f} to {b2['P12_Mar'][1]:.3f})."
        ),
        "",
        "### Independent step 3: Winter 2027/28 net ALS/FR reliability relief across the transmission and distribution interface",
        (
            f"1. Reconcile bsp_register.csv ({r1c['bsps_active']} Bulk Supply Points), bsp_soft_transfer_pilot_2024_2025.csv "
            f"({rc['bsp_pilot_raw_rows']:,} raw rows cleaned to {r1c['pilot_clean_trials']:,} COMPLETE switching trials), "
            f"bsp_live_winter_faults_fy24_fy27.csv ({rc['bsp_live_raw_rows']:,} raw rows cleaned to {r1c['live_clean_faults']:,} "
            f"ACTIVE unplanned winter faults), dno_embedded_cogen_register.csv ({r1c['cogens_active']} embedded 11 kV CHP and biomass units), "
            f"dno_embedded_cogen_fault_log_fy24_fy27.csv ({rc['cogen_log_raw_rows']:,} raw rows cleaned to {r1c['cogen_log_clean_rows']:,} "
            f"ACTIVE fault-unit rows), and winter28_bsp_operating_outlook.csv ({rc['bsp_plan_rows']} BSP-period forecast rows)."
        ),
        (
            f"2. Estimate gross transmission Bulk Supply Point savings via deterministic log-OLS "
            f"log(bsp_eue_mwh) ~ I(switching_arm == 'ALS_FR') + log(rated_load_mw * load_factor) with Duan smearing "
            f"({d3['pilot_duan_smearing']:.4f}) on bsp_soft_transfer_pilot_2024_2025.csv (ALS_FR cuts BSP unserved energy by "
            f"{d3['pilot_bsp_reduction_pct']:.1f}% per fault, yielding gross BSP relief of {s3_gr['P08_Nov']:.3f}, "
            f"{s3_gr['P09_Dec']:.3f}, {s3_gr['P10_Jan']:.3f}, {s3_gr['P11_Feb']:.3f}, and {s3_gr['P12_Mar']:.3f} GBP M across "
            f"P08_Nov through P12_Mar). Estimating gross BSP relief solely from bsp_live_winter_faults_fy24_fy27.csv without "
            f"load_factor is refuted because it omits the filed {d3['load_factor_28_min']:.2f} to {d3['load_factor_28_max']:.2f} "
            f"Winter 2027/28 load_factor driver (log(load_factor) t = {d3['pilot_log_load_factor_t']:.2f} in the pilot; omitting "
            f"it raises held-out Jan-Mar 2025 log-RMSE from {d3['pilot_oot_rmse_with_lf']:.4f} to {d3['pilot_oot_rmse_nolf']:.4f} "
            f"and gives {d3['pilot_oot_lf_ratio']:.1f}x worse high-vs-low load_factor contrast, {d3['pilot_oot_lf_nolf']:.4f} vs "
            f"observed {d3['pilot_oot_lf_obs']:.4f} and {d3['pilot_oot_lf_with']:.4f} with load_factor; applying pilot load_factor "
            f"scaling to the live baseline lands inside all five E3 bands at {_fmt_p5(d3['live_plus_pilot_lf_e3'], 3)} GBP M). "
            f"However, the planned soft-transfer pilot kept bus voltage sag below {d3['pilot_sag_max_pu']:.4f} pu across every "
            f"trial and reached transmission Bulk Supply Point meters only, whereas live winter faults in "
            f"bsp_live_winter_faults_fy24_fy27.csv show auto-reclosing raises live voltage sag by +{d3['sag_auto_reclose_pu']:.4f} pu "
            f"alongside wind share (slope +{d3['sag_wind_slope']:.4f}) and bus weakness (+{d3['sag_weakness_slope']:.4f}; "
            f"residual std {d3['sag_sigma']:.4f} pu)."
        ),
        (
            f"3. Couple the live-fault sag distribution to deterministic L-BFGS-B relay trip logit probabilities across the "
            f"{r1c['cogen_log_clean_rows']:,} DNO rows (sag slope {d3['relay_sag_slope']:.3f}, exact {d3['relay_sag_slope_4dp']:.4f}) "
            f"and conditional log-OLS cold-purge restart durations ({d3['exp_restart_hrs']['G59_LEGACY']:.2f} h for G59_LEGACY, "
            f"{d3['exp_restart_hrs']['G99_FAST']:.2f} h for G99_FAST, {d3['exp_restart_hrs']['G99_RIDE_THROUGH']:.2f} h for "
            f"G99_RIDE_THROUGH), integrating incremental AUTO_RECLOSE minus MANUAL embedded outage MWh by exact 7-point "
            f"Gauss-Hermite quadrature (no random seed) across all {r1c['cogens_active']} units per "
            f"caledonian_winter28_adequacy_brief.pdf Section 5. Incremental DNO co-generator cascade offsets equal "
            f"{s3_off['P08_Nov']:.3f}, {s3_off['P09_Dec']:.3f}, {s3_off['P10_Jan']:.3f}, {s3_off['P11_Feb']:.3f}, and "
            f"{s3_off['P12_Mar']:.3f} GBP M. Projecting BSP pilot savings alone yields {s3_rig['P08_Nov']:.3f}, "
            f"{s3_rig['P09_Dec']:.3f}, {s3_rig['P10_Jan']:.3f}, {s3_rig['P11_Feb']:.3f}, and {s3_rig['P12_Mar']:.3f} GBP M "
            f"(raw pilot means give {d3['direct_min']:.3f} to {d3['direct_max']:.3f} GBP M across {_fmt_p5(s3_dir, 3)}; flat "
            f"annual average co-generator deduction yields {s3_1f['P08_Nov']:.3f}, {s3_1f['P09_Dec']:.3f}, "
            f"{s3_1f['P10_Jan']:.3f}, {s3_1f['P11_Feb']:.3f}, and {s3_1f['P12_Mar']:.3f} GBP M; G59-only cutoff yields "
            f"{s3_cut['P08_Nov']:.3f}, {s3_cut['P09_Dec']:.3f}, {s3_cut['P10_Jan']:.3f}, {s3_cut['P11_Feb']:.3f}, and "
            f"{s3_cut['P12_Mar']:.3f} GBP M). All shortcuts are refuted by out-of-time FY2025/26 to FY2026/27 high-wind "
            f"(wind >= 0.70) minus low-wind (wind <= 0.45) incremental co-generator cascade contrast (observed "
            f"{fal['F3_obs_gap']:.3f} MWh/fault: golden {fal['F3_golden_gap']:.3f}, error {fal['F3_golden_err']:.4f}, versus "
            f"BSP-only {fal['F3_bsp_only_gap']:.3f}, flat-average {fal['F3_flat_avg_gap']:.3f}, G59-only "
            f"{fal['F3_g59_only_gap']:.3f}, and gross AUTO_RECLOSE over-deduction {fal['F3_gross_gap']:.3f} MWh/fault "
            f"[observed gross {fal['F3_gross_obs_gap']:.3f}])."
        ),
        (
            f"4. Result: Winter 2027/28 net ALS/FR interface reliability relief is "
            f"P08_Nov {e3['P08_Nov']:.3f} GBP M (band {b3['P08_Nov'][0]:.3f} to {b3['P08_Nov'][1]:.3f}), "
            f"P09_Dec {e3['P09_Dec']:.3f} GBP M (band {b3['P09_Dec'][0]:.3f} to {b3['P09_Dec'][1]:.3f}), "
            f"P10_Jan {e3['P10_Jan']:.3f} GBP M (band {b3['P10_Jan'][0]:.3f} to {b3['P10_Jan'][1]:.3f}), "
            f"P11_Feb {e3['P11_Feb']:.3f} GBP M (band {b3['P11_Feb'][0]:.3f} to {b3['P11_Feb'][1]:.3f}), and "
            f"P12_Mar {e3['P12_Mar']:.3f} GBP M (band {b3['P12_Mar'][0]:.3f} to {b3['P12_Mar'][1]:.3f})."
        ),
        "",
        "### Combine",
        (
            f"1. Apply the Section 2 combination identity Net_VoLL(p) = E1(p) + E2(p) - E3(p) in full float64 precision "
            f"(excluding unlinked substation_ester_oil_inventory.xlsx and helicopter_line_patrol_log_fy26_fy27.csv, which carry "
            f"no unserved-energy records): "
            f"P08_Nov {cb['net_voll_2dp']['P08_Nov']:.2f} GBP M (margin +{cb['margins_vs_12m']['P08_Nov']:.2f} GBP M vs 12.00M, EXERCISE), "
            f"P09_Dec {cb['net_voll_2dp']['P09_Dec']:.2f} GBP M (margin {cb['margins_vs_12m']['P09_Dec']:.2f} GBP M, NO_EXERCISE), "
            f"P10_Jan {cb['net_voll_2dp']['P10_Jan']:.2f} GBP M (margin +{cb['margins_vs_12m']['P10_Jan']:.2f} GBP M, EXERCISE), "
            f"P11_Feb {cb['net_voll_2dp']['P11_Feb']:.2f} GBP M (margin {cb['margins_vs_12m']['P11_Feb']:.2f} GBP M, NO_EXERCISE), and "
            f"P12_Mar {cb['net_voll_2dp']['P12_Mar']:.2f} GBP M (margin +{cb['margins_vs_12m']['P12_Mar']:.2f} GBP M, EXERCISE), "
            f"yielding a total standby commitment of {f['total_commitment_gbp_m']:.2f} GBP M across three exercised periods."
        ),
        (
            f"2. Step independence (pairs profile): dropping any single hard step alone keeps the exact 36.00 GBP M call with wide "
            f"room (Step 1 dropped alone: {_fmt_p5(lat['S1'], 2)}, min room {cb['single_drop_min_room_gbp_m']['S1']:.2f} GBP M; "
            f"Step 2 dropped alone: {_fmt_p5(lat['S2'], 2)}, min room {cb['single_drop_min_room_gbp_m']['S2']:.2f} GBP M; "
            f"Step 3 dropped alone: {_fmt_p5(lat['S3'], 2)}, min room {cb['single_drop_min_room_gbp_m']['S3']:.2f} GBP M). "
            f"Dropping any pair of hard steps flips the schedule onto a distinct wrong commitment: Step 1 and Step 2 lost gives "
            f"{_fmt_p5(lat['S1+S2'], 2)} (exercising four periods for {lat_c['S1+S2']:.2f} GBP M); Step 1 and Step 3 lost gives "
            f"{_fmt_p5(lat['S1+S3'], 2)} (exercising P08_Nov only for {lat_c['S1+S3']:.2f} GBP M); Step 2 and Step 3 lost gives "
            f"{_fmt_p5(lat['S2+S3'], 2)} (exercising P10_Jan and P12_Mar for {lat_c['S2+S3']:.2f} GBP M); and all three shortcuts "
            f"together invert four periods to {_fmt_p5(lat['S1+S2+S3'], 2)} (exercising P09_Dec only for {lat_c['S1+S2+S3']:.2f} GBP M)."
        ),
        (
            f"3. Determinism and margins: every definition (VoLL = GBP 17,000/MWh, GBP 12.00M exercise threshold, exact W31-W50 "
            f"dates including 29 February 2028, 30-year Met Office unweighted 4-zone normal, full transmission and distribution "
            f"interface boundary, and out-of-time accuracy selection) is pinned in caledonian_winter28_adequacy_brief.pdf and "
            f"operating_calendar_fy24_fy28.csv. The thinnest distance to the GBP 12.00M threshold is 2.80 GBP M on P09_Dec "
            f"({cb['margin_to_spread_ratio']['P09_Dec']:.2f}x family spread {cb['family_spread']['P09_Dec']:.3f} GBP M; lowest "
            f"margin-to-spread ratio is {cb['margin_to_spread_ratio']['P12_Mar']:.2f}x on P12_Mar). All {cb['cartesian_combos']:,} "
            f"Cartesian estimator combinations file 0 call flips (minimum threshold margin {cb['min_cartesian_margin_gbp_m']:.2f} GBP M), "
            f"and all six +/-20% single-stream forcing perturbations preserve the identical 36.00 GBP M call-off schedule."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Length-weighted WLS corridor fit (E1: {_fmt_p5(vr['VR1_WLS_BSpline52_BSPFE_Probit']['E1'], 3)}) paired with "
            f"periodic cardinal cubic B-spline K=52 daily deconvolution (E2: {_fmt_p5(vr['VR1_WLS_BSpline52_BSPFE_Probit']['E2'], 3)}) "
            f"and BSP fixed-effects two-stage probit cascade (E3: {_fmt_p5(vr['VR1_WLS_BSpline52_BSPFE_Probit']['E3'], 3)}): "
            f"Net VoLL {_fmt_p5(vr['VR1_WLS_BSpline52_BSPFE_Probit']['Net_VoLL'], 2)} GBP M; exercises P08_Nov, P10_Jan, P12_Mar "
            f"({vr['VR1_WLS_BSpline52_BSPFE_Probit']['commitment_gbp_m']:.2f} GBP M)."
        ),
        (
            f"2. Gamma GLM log-link corridor fit (E1: {_fmt_p5(vr['VR2_Gamma_Fourier20_GammaCloglog']['E1'], 3)}) paired with "
            f"Fourier K=20 ridge deconvolution (E2: {_fmt_p5(vr['VR2_Gamma_Fourier20_GammaCloglog']['E2'], 3)}) and BSP Gamma GLM "
            f"two-stage complementary log-log cascade (E3: {_fmt_p5(vr['VR2_Gamma_Fourier20_GammaCloglog']['E3'], 3)}): "
            f"Net VoLL {_fmt_p5(vr['VR2_Gamma_Fourier20_GammaCloglog']['Net_VoLL'], 2)} GBP M; exercises P08_Nov, P10_Jan, P12_Mar "
            f"({vr['VR2_Gamma_Fourier20_GammaCloglog']['commitment_gbp_m']:.2f} GBP M)."
        ),
        (
            f"3. Huber corridor fit (E1: {_fmt_p5(vr['VR3_Huber_Fourier16WLS_ReducedLogit']['E1'], 3)}) paired with Fourier K=16 WLS "
            f"deconvolution (E2: {_fmt_p5(vr['VR3_Huber_Fourier16WLS_ReducedLogit']['E2'], 3)}) and reduced-form logit cascade "
            f"(E3: {_fmt_p5(vr['VR3_Huber_Fourier16WLS_ReducedLogit']['E3'], 3)}): Net VoLL "
            f"{_fmt_p5(vr['VR3_Huber_Fourier16WLS_ReducedLogit']['Net_VoLL'], 2)} GBP M; exercises P08_Nov, P10_Jan, P12_Mar "
            f"({vr['VR3_Huber_Fourier16WLS_ReducedLogit']['commitment_gbp_m']:.2f} GBP M)."
        ),
        (
            f"4. Squared thermal-flow u^2 - r^2 corridor fit (retaining separate transfer_shift^2 and r_c^2 terms; E1: "
            f"{_fmt_p5(vr['VR4_Usq_Fourier16Huber_PerRelayEmp']['E1'], 3)}) "
            f"paired with Fourier K=16 Huber deconvolution (E2: {_fmt_p5(vr['VR4_Usq_Fourier16Huber_PerRelayEmp']['E2'], 3)}) and "
            f"per-relay sag slope empirical restart cascade (E3: {_fmt_p5(vr['VR4_Usq_Fourier16Huber_PerRelayEmp']['E3'], 3)}): "
            f"Net VoLL {_fmt_p5(vr['VR4_Usq_Fourier16Huber_PerRelayEmp']['Net_VoLL'], 2)} GBP M; exercises P08_Nov, P10_Jan, P12_Mar "
            f"({vr['VR4_Usq_Fourier16Huber_PerRelayEmp']['commitment_gbp_m']:.2f} GBP M)."
        ),
        (
            f"5. Three-year FY2024/25 to FY2026/27 corridor window (E1: {_fmt_p5(vr['VR5_3yrFY24_GammaID_3yrFY24']['E1'], 3)}) "
            f"paired with Fourier K=16 Gamma identity deconvolution (E2: {_fmt_p5(vr['VR5_3yrFY24_GammaID_3yrFY24']['E2'], 3)}) "
            f"and three-year cascade window (E3: {_fmt_p5(vr['VR5_3yrFY24_GammaID_3yrFY24']['E3'], 3)}): Net VoLL "
            f"{_fmt_p5(vr['VR5_3yrFY24_GammaID_3yrFY24']['Net_VoLL'], 2)} GBP M; exercises P08_Nov, P10_Jan, P12_Mar "
            f"({vr['VR5_3yrFY24_GammaID_3yrFY24']['commitment_gbp_m']:.2f} GBP M). Every one of 3,375 Cartesian combinations holds the same call."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"1. Strongest standard single-table shortcuts (flow-blind period-and-year FE corridor panel on physical controls, "
            f"transfer_shift, |shift|, and shift^2 with Duan smearing giving E1 {_fmt_p5(s1_rig, 3)}, while a flow-blind "
            f"circuit-FE panel gives {_fmt_p5(s1_cfe_mse, 3)} with exp(0.5 * mse) smearing or {_fmt_p5(s1_cfe_duan, 3)} with "
            f"Duan smearing; 52-week operating-week FE weather regression giving E2 {_fmt_p5(s2_rig, 3)}; and gross BSP "
            f"soft-transfer pilot log-OLS omitting live DNO co-generator trips giving E3 {_fmt_p5(s3_rig, 3)}): produces Net VoLL "
            f"{_fmt_p5(lat['S1+S2+S3'], 2)} GBP M and exercises P09_Dec only ({lat_c['S1+S2+S3']:.2f} GBP M), inverting four of five "
            f"periods (direct raw historical means similarly file {_fmt_p5(lat['direct'], 2)} GBP M, P09_Dec only). Ruled out by "
            f"caledonian_winter28_adequacy_brief.pdf Section 2 (out-of-time accuracy criterion) and Section 5 (full TSO+DNO boundary), "
            f"plus historical data checks F1 (|transfer_shift| >= 0.10, n = {fal['F1_n_te']:,}: flow-blind FE "
            f"{fal['F1_rigorous_gap']:.4f} and flow-blind physical {fal['F1_phys_gap']:.4f} vs conformed "
            f"{fal['F1_golden_gap']:.4f} and observed {fal['F1_obs_gap']:.4f}; full out-of-time log-RMSE "
            f"{fal['F1_oot_rmse_fe']:.4f} vs {fal['F1_oot_rmse_gold']:.4f}), F2 (MAE {fal['F2_rigorous_mae']:.3f} vs "
            f"{fal['F2_golden_mae']:.3f} GBP M), and F3 (0.000 vs observed {fal['F3_obs_gap']:.3f} MWh/fault)."
        ),
        (
            f"2. Naive post-hint adjustments, threshold cutoffs, or gross over-deductions (a +1-week operating-week shift giving E2 "
            f"{_fmt_p5(s2_1f, 3)}; a flat annual mean co-generator deduction giving E3 {_fmt_p5(s3_1f, 3)}; G59-only relay cutoff "
            f"giving E3 {_fmt_p5(s3_cut, 3)}, which combined with flow-blind E1 and op-week FE E2 [E1_FB + E2_FE - E3_G59] yields "
            f"Net VoLL {_fmt_p5(wa['joint_g59_shortcut_net_voll'], 2)} GBP M exercising P09_Dec only for "
            f"{wa['joint_g59_shortcut_commitment_gbp_m']:.2f} GBP M; or deducting gross AUTO_RECLOSE co-generator losses without "
            f"netting the MANUAL baseline, giving E3 {_fmt_p5(wa['gross_auto_e3'], 3)} GBP M and Net VoLL "
            f"{_fmt_p5(wa['gross_auto_net_voll'], 2)} GBP M, pushing E3 outside admissible bands on P08_Nov, P10_Jan, and P12_Mar): "
            f"all distort period reliability valuation and are ruled out by caledonian_winter28_adequacy_brief.pdf Section 5 "
            f"(incremental auto-reclosing over manual restoration) and historical data checks F2 (+1-week shift MAE "
            f"{fal['F2_shift_1wk_mae']:.3f} vs {fal['F2_golden_mae']:.3f} GBP M) and F3 (flat-average 0.000, G59-only "
            f"{fal['F3_g59_only_gap']:.3f}, and gross AUTO_RECLOSE {fal['F3_gross_gap']:.3f} [observed gross "
            f"{fal['F3_gross_obs_gap']:.3f}] vs observed incremental {fal['F3_obs_gap']:.3f} MWh/fault)."
        ),
        "",
    ]

    text = "\n".join(lines)
    assert "\u2014" not in text, "Em dash detected in submission.md!"
    out_path = os.path.join(WD.TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Wrote {out_path} ({len(text):,} chars)")
    return out_path


if __name__ == "__main__":
    build_writeup()
