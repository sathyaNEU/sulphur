#!/usr/bin/env python3
"""task33/generator/writeup.py: Emit task33/submission.md strictly from generator/figures.json.

Follows the 2026-12-07 v6 answer-block structure:
  ## Tags
  ## Final Recommendation (Sentence 1 = call only, zero figures; Sentences 2-4 = single-step Result figures only)
  ## Supplementary Questions (grouped by all 3 golden files; asks belong strictly to one independent step)
  ## Step-by-Step (Independent step 1..3 each ending in Result:, zero cross-step refs, plus Combine)
  ## Alternative Answers / Paths (6 valid routes + 2 tempting wrong approaches)

Zero em dashes, zero markdown tables, zero filler words, zero house-template scaffolding,
and every single printed number sourced from generator/figures.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402


def _load_figures():
    with open(WD.FIGURES_JSON, "r", encoding="utf-8") as fh:
        return json.load(fh)


def build_submission():
    f = _load_figures()
    s1 = f["step1"]
    s2 = f["step2"]
    s3 = f["step3"]
    s2d = s2["diagnostics"]
    s3d = s3["diagnostics"]
    ac = f["archive_counts"]
    rt = f["routes_summary"]
    opt_row = [r for r in f["cost_trajectory"] if r["recommended"]][0]
    first_row = f["cost_trajectory"][0]
    last_row = f["cost_trajectory"][-1]

    hb_g = s1["golden_by_obs"]["Huasco Bench"]
    hb_b = s1["bands_by_obs"]["Huasco Bench"]
    tb_g = s1["golden_by_obs"]["Taltal Bluff"]
    tb_b = s1["bands_by_obs"]["Taltal Bluff"]

    ac2_g = s2["golden_by_obs"]["Atacama Crest"]
    ac2_b = s2["bands_by_obs"]["Atacama Crest"]
    cm2_g = s2["golden_by_obs"]["Copiapo Mesa"]
    cm2_b = s2["bands_by_obs"]["Copiapo Mesa"]

    ac3_g = s3["golden_q6_by_obs"]["Atacama Crest"]
    ac3_b = s3["bands_q6_by_obs"]["Atacama Crest"]
    tb3_g = s3["golden_q6_by_obs"]["Taltal Bluff"]
    tb3_b = s3["bands_q6_by_obs"]["Taltal Bluff"]

    lines = [
        "## Tags",
        "",
        "Domain: Physical & Environmental Sciences / Sensor calibration & measurement uncertainty",
        "Task type: Sensor calibration and primary reference recalibration timing optimization",
        "Analysis type: Data Quality, Monitoring & Alerting",
        "",
        "## Final Recommendation",
        "",
        (
            f"Schedule the Andean University Radiometry Consortium's next network-wide primary reference "
            f"recalibration campaign in {f['recommended_quarter']}, rejecting earlier cycles from 2027-Q4 "
            f"through 2028-Q4 and later deferrals from 2029-Q2 through 2030-Q2. "
            f"Single-origin spectral attribution places annual primary spectral-tracker fault exposure at "
            f"{hb_g:.2f} hours per year at Huasco Bench and {tb_g:.2f} hours per year at Taltal Bluff. "
            f"Under the planned dome-heater schedule at reference sky-cooling conditions, structural "
            f"90th-percentile broadband pyranometer drift is {ac2_g:.2f} W/m^2 at Atacama Crest and "
            f"{cm2_g:.2f} W/m^2 at Copiapo Mesa. "
            f"Expected continuous-time live cavity-watchdog dispatches in Quarter 6 reach {ac3_g:.2f} "
            f"dispatches at Atacama Crest and {tb3_g:.2f} dispatches at Taltal Bluff."
        ),
        "",
        "## Supplementary Questions",
        "",
        f"### {WD.GOLDEN_FILES['schedule_csv']}",
        (
            f"Eleven-row candidate campaign schedule covering 2027-Q4 through 2030-Q2 with annualized "
            f"mobilization, broadband re-equilibration, unflagged spectral exposure, cavity dispatch, "
            f"and total quality-assurance cost in nominal FY2027/28 CLP millions per year, marking "
            f"{f['recommended_quarter']} as the unique cost-minimizing campaign quarter."
        ),
        "",
        f"### {WD.GOLDEN_FILES['workbook']}",
        (
            "Six-sheet linked calibration workbook reporting the annualized renewal trajectory, "
            "per-observatory primary spectral-tracker fault hours, planned-schedule 90th-percentile "
            "broadband pyranometer drift, twelve-quarter live cavity-watchdog dispatches, and filed parameters."
        ),
        "",
        "1. Projected annual primary spectral-tracker fault hours by originating observatory (duty-scaled for FY2027/28):",
        f"a. Huasco Bench: {hb_g:.2f} hours per year (audit band {hb_b[0]:.2f} to {hb_b[1]:.2f} hours per year)",
        f"b. Taltal Bluff: {tb_g:.2f} hours per year (audit band {tb_b[0]:.2f} to {tb_b[1]:.2f} hours per year)",
        (
            f"c. Remaining four observatories: Atacama Crest {s1['golden_by_obs']['Atacama Crest']:.2f} "
            f"(band {s1['bands_by_obs']['Atacama Crest'][0]:.2f} to {s1['bands_by_obs']['Atacama Crest'][1]:.2f}), "
            f"Copiapo Mesa {s1['golden_by_obs']['Copiapo Mesa']:.2f} "
            f"(band {s1['bands_by_obs']['Copiapo Mesa'][0]:.2f} to {s1['bands_by_obs']['Copiapo Mesa'][1]:.2f}), "
            f"Elqui Ridge {s1['golden_by_obs']['Elqui Ridge']:.2f} "
            f"(band {s1['bands_by_obs']['Elqui Ridge'][0]:.2f} to {s1['bands_by_obs']['Elqui Ridge'][1]:.2f}), "
            f"and Pampa Salar {s1['golden_by_obs']['Pampa Salar']:.2f} "
            f"(band {s1['bands_by_obs']['Pampa Salar'][0]:.2f} to {s1['bands_by_obs']['Pampa Salar'][1]:.2f}) hours per year."
        ),
        "",
        "2. Planned-schedule structural 90th-percentile clear-sky broadband pyranometer drift at reference sky cooling (X_amb = 0):",
        f"a. Atacama Crest (78.0 W planned duty): {ac2_g:.2f} W/m^2 (audit band {ac2_b[0]:.2f} to {ac2_b[1]:.2f} W/m^2)",
        f"b. Copiapo Mesa (18.0 W planned duty): {cm2_g:.2f} W/m^2 (audit band {cm2_b[0]:.2f} to {cm2_b[1]:.2f} W/m^2)",
        (
            f"c. Remaining four observatories: Elqui Ridge (76.0 W) {s2['golden_by_obs']['Elqui Ridge']:.2f} "
            f"(band {s2['bands_by_obs']['Elqui Ridge'][0]:.2f} to {s2['bands_by_obs']['Elqui Ridge'][1]:.2f}), "
            f"Huasco Bench (72.0 W) {s2['golden_by_obs']['Huasco Bench']:.2f} "
            f"(band {s2['bands_by_obs']['Huasco Bench'][0]:.2f} to {s2['bands_by_obs']['Huasco Bench'][1]:.2f}), "
            f"Pampa Salar (74.0 W) {s2['golden_by_obs']['Pampa Salar']:.2f} "
            f"(band {s2['bands_by_obs']['Pampa Salar'][0]:.2f} to {s2['bands_by_obs']['Pampa Salar'][1]:.2f}), "
            f"and Taltal Bluff (20.0 W) {s2['golden_by_obs']['Taltal Bluff']:.2f} "
            f"(band {s2['bands_by_obs']['Taltal Bluff'][0]:.2f} to {s2['bands_by_obs']['Taltal Bluff'][1]:.2f}) W/m^2."
        ),
        "",
        "3. Expected Quarter-6 live continuous-time cavity-watchdog outward-crossing dispatches (+-12.2 W/m^2 comparator over 2,190 hours):",
        f"a. Atacama Crest: {ac3_g:.2f} dispatches (audit band {ac3_b[0]:.2f} to {ac3_b[1]:.2f} dispatches)",
        f"b. Taltal Bluff: {tb3_g:.2f} dispatches (audit band {tb3_b[0]:.2f} to {tb3_b[1]:.2f} dispatches)",
        (
            f"c. Remaining four observatories: Copiapo Mesa {s3['golden_q6_by_obs']['Copiapo Mesa']:.2f} "
            f"(band {s3['bands_q6_by_obs']['Copiapo Mesa'][0]:.2f} to {s3['bands_q6_by_obs']['Copiapo Mesa'][1]:.2f}), "
            f"Elqui Ridge {s3['golden_q6_by_obs']['Elqui Ridge']:.2f} "
            f"(band {s3['bands_q6_by_obs']['Elqui Ridge'][0]:.2f} to {s3['bands_q6_by_obs']['Elqui Ridge'][1]:.2f}), "
            f"Huasco Bench {s3['golden_q6_by_obs']['Huasco Bench']:.2f} "
            f"(band {s3['bands_q6_by_obs']['Huasco Bench'][0]:.2f} to {s3['bands_q6_by_obs']['Huasco Bench'][1]:.2f}), "
            f"and Pampa Salar {s3['golden_q6_by_obs']['Pampa Salar']:.2f} "
            f"(band {s3['bands_q6_by_obs']['Pampa Salar'][0]:.2f} to {s3['bands_q6_by_obs']['Pampa Salar'][1]:.2f}) dispatches."
        ),
        "",
        f"### {WD.GOLDEN_FILES['briefing']}",
        (
            "Six-slide operations briefing deck stating the 2029-Q1 campaign recommendation on Slide 1 "
            "and summarizing the renewal cost curve, spectral origination audit, broadband dome-heater "
            "shift, live cavity dispatch trajectory, and FY2027/28-FY2029/30 execution timeline."
        ),
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: Annualized primary spectral-tracker fault hours by originating observatory",
        (
            f"1. Read {ac['spectral_csv_rows']:,} hourly clear-sky spectral residual records across 10,950 "
            f"daylight UTC slots (14:00 to 19:00 UTC across 1,825 non-leap days from 2022-01-01 to 2026-12-31, "
            f"excluding 2024-02-29) in `spectral_irradiance_residuals_2022_2026.csv`, multiplying the "
            f"{ac['spectral_mw_cm2_rows']:,} early-2022 mW_cm2 rows by 10 to W/m^2 per `AURC_Recalibration_Governance_FY27.pdf` "
            f"section 2.2, and load all {ac['spectral_alert_rows']} alert rows forming {ac['spectral_episodes']} "
            f"episodes ({ac['spectral_single_alert_episodes']} single-alert and {ac['spectral_multi_alert_episodes']} "
            f"multi-alert) from `spectral_alerts_2022_2026.ndjson` alongside FY2027/28 duty ratios in "
            f"`radiometry_ops_schedule_FY27.xlsx` (Spectral_Duty tab)."
        ),
        (
            f"2. Attributing each episode by its highest-peak NDJSON alert (the hurried route) yields "
            f"Huasco Bench {s1['shortcuts']['hurried']['by_obs']['Huasco Bench']:.2f} hours per year and "
            f"Taltal Bluff {s1['shortcuts']['hurried']['by_obs']['Taltal Bluff']:.2f} hours per year "
            f"(upstream tier {s1['shortcuts']['hurried']['H_up']:.2f}, downstream tier "
            f"{s1['shortcuts']['hurried']['H_down']:.2f}), while attributing by earliest NDJSON alert timestamp "
            f"(breaking the {ac['spectral_exact_onset_ties']} exact alert-timestamp ties by higher peak_residual_wm2) "
            f"still yields Huasco Bench {s1['shortcuts']['rigorous']['by_obs']['Huasco Bench']:.2f} and "
            f"Taltal Bluff {s1['shortcuts']['rigorous']['by_obs']['Taltal Bluff']:.2f} hours per year. "
            f"The raw continuous residuals refute both alert-only routes: after stripping the shared hourly "
            f"synoptic signal, the directed Huasco Bench to Taltal Bluff +3 hour forward cross-correlation "
            f"is {s1['hb_tb_lag3_fwd']:.4f} versus {s1['hb_tb_lag3_rev']:.4f} in reverse (asymmetry "
            f"+{s1['hb_tb_lag3_asym']:.4f}), confirming lagged propagation from quiet upstream optical benches "
            f"into higher-gain downstream receivers."
        ),
        (
            f"3. Center each observatory on its five-year median, subtract the cross-station hourly median across "
            f"the six observatories at every daylight slot, exclude the half-open window [-10, +22) daylight slots "
            f"around each episode's earliest alert to define quiet hours, and scale each observatory by "
            f"1.4826 times its quiet-hour MAD (Atacama Crest {s1['quiet_mad_wm2']['Atacama Crest']:.2f}, "
            f"Copiapo Mesa {s1['quiet_mad_wm2']['Copiapo Mesa']:.2f}, Elqui Ridge "
            f"{s1['quiet_mad_wm2']['Elqui Ridge']:.2f}, Huasco Bench {s1['quiet_mad_wm2']['Huasco Bench']:.2f}, "
            f"Pampa Salar {s1['quiet_mad_wm2']['Pampa Salar']:.2f}, Taltal Bluff "
            f"{s1['quiet_mad_wm2']['Taltal Bluff']:.2f} W/m^2). Within [-9, +10) daylight slots around each "
            f"episode's earliest alert, credit the fixed episode duration once to the observatory first reaching "
            f"2 consecutive hours with |Z| >= 3.5 (breaking exact onset ties by higher window peak |Z|), divide "
            f"five-year totals by 5, and multiply by each station's FY2027/28 duty ratio, giving upstream tier "
            f"H_up {s1['H_up_golden']:.2f} hours per year and downstream tier H_down {s1['H_down_golden']:.2f} "
            f"hours per year (network total {s1['H_total_golden']:.2f} hours per year)."
        ),
        (
            f"4. Result: Annualized primary spectral-tracker fault hours are Huasco Bench {hb_g:.2f} hours per year "
            f"(band {hb_b[0]:.2f} to {hb_b[1]:.2f}) and Taltal Bluff {tb_g:.2f} hours per year "
            f"(band {tb_b[0]:.2f} to {tb_b[1]:.2f})."
        ),
        "",
        "### Independent step 2: Planned-schedule structural 90th-percentile broadband pyranometer drift by observatory",
        (
            f"1. Union the {ac['dome_legacy_rows']:,} pre-July-2024 checks in `legacy_dome_checks` "
            f"(converting heater_power_kw to Watts via multiplication by 1,000) with the {ac['dome_v2_rows']:,} "
            f"post-July-2024 checks in `v2_dome_checks` inside `pyranometer_dome_calibration.db` ({ac['dome_total_rows']:,} "
            f"total calibration checks), and join all {ac['battery_tsv_rows']:,} rows 1-to-1 on observatory and "
            f"UTC timestamp against `station_battery_reserve.tsv` after shifting fixed Chilean Standard Time "
            f"(UTC-04:00) forward by 4 hours per `AURC_Recalibration_Governance_FY27.pdf` section 2.2 and "
            f"`scada_logger_audit_2022_2026.log`; read planned FY2027/28 dome-heater duty levels from "
            f"`radiometry_ops_schedule_FY27.xlsx` (Heater_Upgrade_Plan tab)."
        ),
        (
            f"2. Conditional 0.90 quantile regression on station indicators, sky_cooling_idx, and observed heater "
            f"duty (the hurried route) estimates a positive slope of +{s2d['naive_qr_beta_d']:.4f} W/m^2 per W, "
            f"projecting Atacama Crest {s2['shortcuts']['hurried']['Atacama Crest']:.2f} W/m^2 and Copiapo Mesa "
            f"{s2['shortcuts']['hurried']['Copiapo Mesa']:.2f} W/m^2. Textbook two-stage least squares using cubic "
            f"battery-reserve instruments (3-df excluded-instrument first-stage F = {s2d['first_stage_f_cubic']:,.1f}; "
            f"linear Z_bat 1-df F = {s2d['first_stage_f']:,.1f}) recovers positive mean "
            f"thermal warming (+{s2d['twosls_beta_d']:.4f} W/m^2 per W) plus a constant 90th-percentile residual "
            f"({s2d['twosls_q90_resid']:.3f} W/m^2), projecting Atacama Crest "
            f"{s2['shortcuts']['rigorous']['Atacama Crest']:.2f} W/m^2 and Copiapo Mesa "
            f"{s2['shortcuts']['rigorous']['Copiapo Mesa']:.2f} W/m^2; linear control-function quantile regression "
            f"adding first-stage residuals yields {s2['shortcuts']['ofs']['Atacama Crest']:.2f} and "
            f"{s2['shortcuts']['ofs']['Copiapo Mesa']:.2f} W/m^2. Although OLS residuals look unimodal "
            f"(skewness {s2d['ols_resid_skew']:.4f}, excess kurtosis {s2d['ols_resid_ex_kurt']:.4f}), testing the "
            f"quantile exclusion restriction 1{{Y <= Q90_hat}} on station indicators, sky_cooling_idx, and "
            f"battery_reserve_idx decisively rejects conditional quantile regression (|t_Z| = "
            f"{s2d['excl_t_naive_qr']:.2f}) and textbook 2SLS (|t_Z| = {s2d['excl_t_2sls']:.2f})."
        ),
        (
            f"3. Apply Chernozhukov-Hansen inverse quantile regression at tau = 0.90 over candidate slopes "
            f"b in [-0.45, 0.20] by fitting smooth check-loss quantile regression of (Y - b * D) on station "
            f"indicators, sky_cooling_idx, and linear battery_reserve_idx and minimizing |gamma_Z(b)|, recovering "
            f"structural 90th-percentile slope {s2d['ivqr_beta_d']:.4f} W/m^2 per W with quantile exclusion "
            f"|t_Z| = {s2d['excl_t_golden']:.4f}. Evaluating each observatory's fitted structural quantile function "
            f"at X_amb = 0 and its planned FY2027/28 heater duty (78.0, 18.0, 76.0, 72.0, 74.0, and 20.0 W) gives "
            f"Atacama Crest {ac2_g:.2f}, Copiapo Mesa {cm2_g:.2f}, Elqui Ridge "
            f"{s2['golden_by_obs']['Elqui Ridge']:.2f}, Huasco Bench {s2['golden_by_obs']['Huasco Bench']:.2f}, "
            f"Pampa Salar {s2['golden_by_obs']['Pampa Salar']:.2f}, and Taltal Bluff "
            f"{s2['golden_by_obs']['Taltal Bluff']:.2f} W/m^2 (solar-capacity-weighted sum_s w_s Q90_s^2 = "
            f"{s2['weighted_q90_sq_golden']:.2f}, per-campaign broadband cost CLP {s2['bb_campaign_cost_m']:,.2f} M)."
        ),
        (
            f"4. Result: Planned-schedule structural 90th-percentile broadband pyranometer drift at X_amb = 0 is "
            f"Atacama Crest {ac2_g:.2f} W/m^2 (band {ac2_b[0]:.2f} to {ac2_b[1]:.2f}) and Copiapo Mesa "
            f"{cm2_g:.2f} W/m^2 (band {cm2_b[0]:.2f} to {cm2_b[1]:.2f})."
        ),
        "",
        "### Independent step 3: Quarterly live continuous-time cavity-watchdog dispatches by observatory",
        (
            f"1. Read {ac['cavity_csv_rows']:,} contiguous 4-hour WMO synoptic cavity thermal-balance snapshots "
            f"(10,950 snapshots per observatory across 1,825 non-leap days at 00, 04, 08, 12, 16, and 20 UTC) from "
            f"`cavity_thermal_balance_2022_2026.csv`, converting the {ac['cavity_mv_rows']:,} early-2022 mV rows to "
            f"W/m^2 using each observatory's latest effective_date calibration certificate revision prior to "
            f"2022-01-01 in `cavity_calibration_certs.json` (Atacama Crest 14.680, Copiapo Mesa 12.840, Elqui Ridge "
            f"15.240, Huasco Bench 13.910, Pampa Salar 14.360, Taltal Bluff 13.180 uV per W/m^2 divided by 1,000); "
            f"load quarterly optical-window baseline offsets mu_s(k) from `radiometry_ops_schedule_FY27.xlsx` "
            f"(Cavity_Drift_Schedule tab) and the +-12.2 W/m^2 live comparator limit over 2,190 hours per quarter "
            f"per `AURC_Recalibration_Governance_FY27.pdf` section 3.3."
        ),
        (
            f"2. Discrete 4-hour bivariate Gaussian crossing probabilities (the hurried route) project Quarter-6 "
            f"dispatches of Atacama Crest {s3['shortcuts_q6']['hurried']['Atacama Crest']:.2f} and Taltal Bluff "
            f"{s3['shortcuts_q6']['hurried']['Taltal Bluff']:.2f} (network Q6 "
            f"{s3['network_by_quarter_hurried'][5]:.2f}), discrete Yule-Walker AR(2) simulation (seed 7703, "
            f"60,000 steps after 500 burn-in) projects {s3['shortcuts_q6']['rigorous']['Atacama Crest']:.2f} and "
            f"{s3['shortcuts_q6']['rigorous']['Taltal Bluff']:.2f}, naive finite-difference derivative Rice yields "
            f"{s3['shortcuts_q6']['ofs']['Atacama Crest']:.2f} and {s3['shortcuts_q6']['ofs']['Taltal Bluff']:.2f}, "
            f"and a rough continuous-time Ornstein-Uhlenbeck 5-minute SDE simulation (seed 7709, 120,000 steps) "
            f"diverges to {s3['shortcuts_q6']['over']['Atacama Crest']:.2f} and "
            f"{s3['shortcuts_q6']['over']['Taltal Bluff']:.2f}. Empirical lag curvature r(2) - r(1)^2 is negative "
            f"at all six observatories (mean {s3d['mean_r2_minus_r1sq']:.4f}), ruling out Markovian OU diffusion, "
            f"and pooled aliased continuous-time Whittle negative log-likelihood favors smooth Matern-3/2 over OU "
            f"by +{s3d['pooled_delta_nll_ou']:,.1f} and over squared-exponential RBF by +{s3d['pooled_delta_nll_rbf']:,.1f} "
            f"while matching general three-parameter CAR(2) within {s3d['pooled_delta_nll_car2']:.2f}."
        ),
        (
            f"3. For each observatory, demean the 10,950-point 4-hour series (dt = 4.0 hours), fold the "
            f"continuous-time Matern-3/2 power spectral density 4 * sigma^2 * alpha^3 / (alpha^2 + omega^2)^2 over "
            f"aliasing harmonics k = -12 to +12 across interior positive Fourier frequencies 1 to N/2 - 1 (excluding "
            f"DC and Nyquist), minimize the Whittle negative log-likelihood to recover "
            f"(sigma_hat, alpha_hat) (Atacama Crest {s3d['per_obs']['Atacama Crest']['whittle_sigma_wm2']:.3f} W/m^2 "
            f"and {s3d['per_obs']['Atacama Crest']['whittle_alpha_hinv']:.4f} h^-1; Taltal Bluff "
            f"{s3d['per_obs']['Taltal Bluff']['whittle_sigma_wm2']:.3f} W/m^2 and "
            f"{s3d['per_obs']['Taltal Bluff']['whittle_alpha_hinv']:.4f} h^-1), and evaluate Rice's exact two-sided "
            f"outward-crossing expectation 2190 * (alpha_hat / (2*pi)) * [exp(-(12.2 - mu_s(k))^2 / (2*sigma_hat^2)) "
            f"+ exp(-(12.2 + mu_s(k))^2 / (2*sigma_hat^2))] across cycle quarters k = 1..12. Quarter-6 station "
            f"dispatches are Atacama Crest {ac3_g:.2f}, Copiapo Mesa {s3['golden_q6_by_obs']['Copiapo Mesa']:.2f}, "
            f"Elqui Ridge {s3['golden_q6_by_obs']['Elqui Ridge']:.2f}, Huasco Bench "
            f"{s3['golden_q6_by_obs']['Huasco Bench']:.2f}, Pampa Salar {s3['golden_q6_by_obs']['Pampa Salar']:.2f}, "
            f"and Taltal Bluff {tb3_g:.2f} (network total Q6 {s3['network_q6_golden']:.2f}, Q7 "
            f"{s3['network_q7_golden']:.2f}, Q12 {s3['network_q12_golden']:.2f} dispatches)."
        ),
        (
            f"4. Result: Expected Quarter-6 live continuous-time cavity-watchdog outward-crossing dispatches are "
            f"Atacama Crest {ac3_g:.2f} dispatches (band {ac3_b[0]:.2f} to {ac3_b[1]:.2f}) and Taltal Bluff "
            f"{tb3_g:.2f} dispatches (band {tb3_b[0]:.2f} to {tb3_b[1]:.2f})."
        ),
        "",
        "### Combine",
        (
            f"Substitute the three independent subsystem outputs into the annualized quality-assurance cost equation "
            f"J(q) = (4 / q) * [1,480.0 + 1.32 * sum_s(w_s * Q90_s(d_s)^2) + sum_{{k=1..q}}(0.25 * 2.02 * "
            f"(H_up * m_up(k) + H_down * m_down(k)) + 1.04 * sum_s(N_up_s(k)))] across all eleven candidate campaign "
            f"quarters from 2027-Q4 (q = 2) through 2030-Q2 (q = 12) per `AURC_Recalibration_Governance_FY27.pdf` "
            f"section 4 and `radiometry_ops_schedule_FY27.xlsx`. Ancillary surface meteorology (`observatory_barometric_precip_2022_2026.csv`) "
            f"and quartz-dome coupon logs (`domes_uv_transmittance_coupons.tsv`) sit outside the three in-scope "
            f"radiometric subsystems under section 1.2 and do not enter J(q). "
            f"Annualized equivalent QA cost falls from CLP {first_row['total_cost_m']:,.2f} M per year at 2027-Q4 "
            f"to a unique minimum of CLP {opt_row['total_cost_m']:,.2f} M per year at {f['recommended_quarter']} "
            f"(mobilization CLP {opt_row['ann_mob_m']:.2f} M, broadband re-equilibration CLP {opt_row['ann_bb_m']:.2f} M, "
            f"unflagged spectral loss CLP {opt_row['ann_spec_m']:.2f} M, and live cavity dispatches CLP "
            f"{opt_row['ann_disp_m']:.2f} M per year), clearing 2028-Q4 (CLP {f['cost_prev_q6_m']:,.2f} M per year) "
            f"by CLP {f['clearance_vs_q6_m']:.2f} M per year and 2029-Q2 (CLP {f['cost_next_q8_m']:,.2f} M per year) "
            f"by CLP {f['clearance_vs_q8_m']:.2f} M per year before climbing to CLP {last_row['total_cost_m']:,.2f} M "
            f"per year at 2030-Q2. Every single subsystem is necessary to anchor {f['recommended_quarter']}: replacing "
            f"only spectral attribution with peak alerts defers the call to {rt['drop_s1']['quarter']}, replacing only "
            f"broadband Q90 with conditional quantile regression defers to {rt['drop_s2']['quarter']}, and replacing "
            f"only live cavity dispatches with discrete 4-hour crossings defers to {rt['drop_s3']['quarter']}. "
            f"Perturbing any single fitted subsystem cost component (spectral fault hours, weighted squared broadband "
            f"drift sum_s w_s Q90_s^2, or live cavity dispatches) by +/-20 percent (or Q90_s itself by up to +/-15 "
            f"percent) still leaves {f['recommended_quarter']} uniquely optimal."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Leave-one-out cross-station median de-synopting with quiet-hour MAD scaling for primary spectral "
            f"fault attribution gives Huasco Bench {s1['variants']['v_loo']['by_obs']['Huasco Bench']:.2f} hours per year "
            f"and Taltal Bluff {s1['variants']['v_loo']['by_obs']['Taltal Bluff']:.2f} hours per year "
            f"(H_up {s1['variants']['v_loo']['H_up']:.2f}, H_down {s1['variants']['v_loo']['H_down']:.2f}), and "
            f"polarity-signed leave-one-out median/MAD gives Huasco Bench "
            f"{s1['variants']['v_loo_signed']['by_obs']['Huasco Bench']:.2f}, Taltal Bluff "
            f"{s1['variants']['v_loo_signed']['by_obs']['Taltal Bluff']:.2f}, and Pampa Salar "
            f"{s1['variants']['v_loo_signed']['by_obs']['Pampa Salar']:.2f} hours per year, all inside the step bands "
            f"and selecting {f['recommended_quarter']}."
        ),
        (
            f"2. Trimmed-mean de-synopting with quiet-hour IQR scaling (|Z| >= 3.2) for primary spectral fault "
            f"attribution gives Huasco Bench {s1['variants']['v_trim']['by_obs']['Huasco Bench']:.2f} hours per year "
            f"and Taltal Bluff {s1['variants']['v_trim']['by_obs']['Taltal Bluff']:.2f} hours per year "
            f"(H_up {s1['variants']['v_trim']['H_up']:.2f}, H_down {s1['variants']['v_trim']['H_down']:.2f}), "
            f"inside the step bands and selecting {f['recommended_quarter']}."
        ),
        (
            f"3. Chernozhukov-Hansen inverse quantile regression using cubic first-stage projected D_hat as the "
            f"excluded instrument gives Atacama Crest {s2['variants']['v_dhat']['Atacama Crest']:.2f} W/m^2 and "
            f"Copiapo Mesa {s2['variants']['v_dhat']['Copiapo Mesa']:.2f} W/m^2, inside the step bands and "
            f"selecting {f['recommended_quarter']}."
        ),
        (
            f"4. Smoothed-indicator IVQR GMM on [X_amb, Z_bat, Z_bat^2] gives Atacama Crest "
            f"{s2['variants']['v_gmm']['Atacama Crest']:.2f} W/m^2 and Copiapo Mesa "
            f"{s2['variants']['v_gmm']['Copiapo Mesa']:.2f} W/m^2 (and nonparametric Z-quintile IVQR gives "
            f"{s2['variants']['v_zbins']['Atacama Crest']:.2f} and {s2['variants']['v_zbins']['Copiapo Mesa']:.2f} "
            f"W/m^2), all inside the step bands and selecting {f['recommended_quarter']}."
        ),
        (
            f"5. Exact steady-state two-state Matern-3/2 Kalman filter MLE paired with Rice's level-crossing rate "
            f"gives Quarter-6 live cavity dispatches of Atacama Crest {s3['variants_q6']['v_kalman']['Atacama Crest']:.2f} "
            f"and Taltal Bluff {s3['variants_q6']['v_kalman']['Taltal Bluff']:.2f}, inside the step bands and "
            f"selecting {f['recommended_quarter']}."
        ),
        (
            f"6. General three-parameter damped CAR(2) aliased Whittle MLE paired with Rice's formula gives "
            f"Quarter-6 live cavity dispatches of Atacama Crest {s3['variants_q6']['v_car2']['Atacama Crest']:.2f} "
            f"and Taltal Bluff {s3['variants_q6']['v_car2']['Taltal Bluff']:.2f} (and free-smoothness Matern-nu "
            f"Whittle MLE gives {s3['variants_q6']['v_matern_free']['Atacama Crest']:.2f} and "
            f"{s3['variants_q6']['v_matern_free']['Taltal Bluff']:.2f}), inside the step bands and selecting "
            f"{f['recommended_quarter']}."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"1. Peak-alert spectral attribution (Huasco Bench {s1['shortcuts']['hurried']['by_obs']['Huasco Bench']:.2f}, "
            f"Taltal Bluff {s1['shortcuts']['hurried']['by_obs']['Taltal Bluff']:.2f} hours per year), conditional "
            f"0.90 quantile regression on dome heater duty (Atacama Crest {s2['shortcuts']['hurried']['Atacama Crest']:.2f}, "
            f"Copiapo Mesa {s2['shortcuts']['hurried']['Copiapo Mesa']:.2f} W/m^2), and discrete 4-hour Gaussian "
            f"cavity crossing probabilities (Atacama Crest Q6 {s3['shortcuts_q6']['hurried']['Atacama Crest']:.2f}, "
            f"Taltal Bluff Q6 {s3['shortcuts_q6']['hurried']['Taltal Bluff']:.2f}) recommend {rt['reflex']['quarter']} "
            f"(apparent cost CLP {rt['reflex']['cost_m']:,.2f} M per year). This route is ruled out by three direct "
            f"archive data checks and governance pins: the de-synopted Huasco Bench to Taltal Bluff +3 hour forward "
            f"versus reverse correlation asymmetry (+{s1['hb_tb_lag3_asym']:.4f}), the quantile exclusion rejection "
            f"(|t_Z| = {s2d['excl_t_naive_qr']:.2f} versus {s2d['excl_t_golden']:.4f} under IVQR), and the live "
            f"continuous-time comparator specification pinned in `AURC_Recalibration_Governance_FY27.pdf` section 3.3 "
            f"coupled with negative lag curvature r(2) - r(1)^2 = {s3d['mean_r2_minus_r1sq']:.4f}."
        ),
        (
            f"2. Earliest NDJSON alert-timestamp attribution (Huasco Bench {s1['shortcuts']['rigorous']['by_obs']['Huasco Bench']:.2f}, "
            f"Taltal Bluff {s1['shortcuts']['rigorous']['by_obs']['Taltal Bluff']:.2f} hours per year), textbook 2SLS "
            f"IV mean regression with 90th-percentile residuals (Atacama Crest {s2['shortcuts']['rigorous']['Atacama Crest']:.2f}, "
            f"Copiapo Mesa {s2['shortcuts']['rigorous']['Copiapo Mesa']:.2f} W/m^2), and discrete Yule-Walker AR(2) "
            f"4-hour cavity simulation (Atacama Crest Q6 {s3['shortcuts_q6']['rigorous']['Atacama Crest']:.2f}, "
            f"Taltal Bluff Q6 {s3['shortcuts_q6']['rigorous']['Taltal Bluff']:.2f}) also recommend {rt['rigorous']['quarter']} "
            f"(apparent cost CLP {rt['rigorous']['cost_m']:,.2f} M per year). This route is ruled out by the same "
            f"directed +3 hour spectral cross-correlation data check, the 2SLS quantile exclusion test rejection "
            f"(|t_Z| = {s2d['excl_t_2sls']:.2f} versus {s2d['excl_t_golden']:.4f}, showing mean IV misses upper-tail "
            f"dispersion compression), and the continuous-time live comparator specification pinned in governance "
            f"section 3.3."
        ),
    ]

    text = "\n".join(lines) + "\n"
    assert "\u2014" not in text, "Em dash detected in submission.md"
    with open(WD.SUBMISSION_MD, "w", encoding="utf-8") as fh:
        fh.write(text)
    return WD.SUBMISSION_MD


def main():
    p = build_submission()
    print("Wrote", p)


if __name__ == "__main__":
    main()
