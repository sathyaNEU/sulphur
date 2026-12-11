#!/usr/bin/env python3
"""task33/generator/writeup.py: Emit task33/submission.md purely from generator/figures.json
in exact 2026-12-07 paste order:
  ## Tags
  ## Final Recommendation  (call sentence has zero figures, followed by single-step deciding figures, zero Combine totals)
  ## Supplementary Questions  (grouped by the 2 golden files, all 7 stations across all 3 channels with bands)
  ## Step-by-Step  (Independent step 1, Independent step 2, Independent step 3, Combine; zero cross-step citations)
  ## Alternative Answers / Paths  (6 valid routes + 2 tempting wrong approaches)

Zero markdown tables, zero em/en dashes, every figure emitted from figures.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

STATIONS = WD.STATIONS
GF = WD.GOLDEN_FILES


def _band(b, dp=2):
    return f"{b[0]:.{dp}f} to {b[1]:.{dp}f}"


def _vmap(fig, step_name):
    return {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == step_name}


def build_submission(fig):
    g1, g2, g3 = fig["step1_golden"], fig["step2_golden"], fig["step3_golden"]
    b1, b2, b3 = fig["step1_bands"], fig["step2_bands"], fig["step3_bands"]
    d1, d2, d3 = fig["step1_diag"], fig["step2_diag"], fig["step3_diag"]
    p1 = fig["step1_params"]
    c1 = fig["r1_controls"]
    rt = fig["routes"]
    fal = fig["falsification"]
    f1m = fal["F1_turbidity_freshet_gap_h_d"]
    f2m = fal["F2_nitrate_stale_limb_asymmetry_mg_l"]
    f3m = fal["F3_cond_peaking_gap_h_d"]
    crms = fal["composite_rms"]
    v1 = _vmap(fig, "step1")
    v2 = _vmap(fig, "step2")
    v3 = _vmap(fig, "step3")
    tot = rt["golden"]["total"]

    mc = fig["model_constants"]
    klo_row = next(r for r in fig["station_table"] if r["station_id"] == "ALP-KLO")
    wtr = rt["wrong_tot_ratio"]
    c27 = rt["cal2027_sensitivity"]

    lines = [
        "## Tags",
        "",
        "Domain: Physical & Environmental Sciences",
        "Subdomain: Environmental Monitoring & Exceedance",
        "Analysis type: Data Quality, Monitoring & Alerting",
        "",
        "## Final Recommendation",
        "",
        (
            "Designate four Swiss alpine river catchments monitored by the Alpine Hydro-Chemical Monitoring Institute "
            "as FLAGGED for calendar-2027 statutory compliance enforcement under AHMI-WQM-2027 (Albula Gorge ALP-ALB, "
            "Binnatal Headwater ALP-BIN, Engelberg Aa ALP-ENG, and Reuss Goschenen ALP-REU) and three catchments as "
            "ROUTINE (Klontal Outlet ALP-KLO, Maggia Upper ALP-MAG, and Simme Lenk ALP-SIM), rejecting the inverted "
            "designation set produced by single-file flushing, telemetry, and daily-mean conductivity shortcuts that "
            "flag Klontal Outlet, Maggia Upper, Reuss Goschenen, and Simme Lenk while clearing Albula Gorge, Binnatal "
            "Headwater, and Engelberg Aa. "
            f"For calendar-2027 glacial-silt turbidity above 45 NTU, Albula Gorge (ALP-ALB) reaches {g1['ALP-ALB']:.2f} "
            f"hours/year and Klontal Outlet (ALP-KLO) drops to {g1['ALP-KLO']:.2f} hours/year. "
            f"For calendar-2027 true river dissolved nitrate above 5.6 mg/L NO3-N, Binnatal Headwater (ALP-BIN) "
            f"reaches {g2['ALP-BIN']:.2f} hours/year and Maggia Upper (ALP-MAG) declines to {g2['ALP-MAG']:.2f} hours/year. "
            f"For calendar-2027 winter road-salt specific conductance above 650 uS/cm, Engelberg Aa (ALP-ENG) rises "
            f"to {g3['ALP-ENG']:.2f} hours/year and Simme Lenk (ALP-SIM) falls to {g3['ALP-SIM']:.2f} hours/year."
        ),
        "",
        "## Supplementary Questions",
        "",
        f"### {GF['xlsx']}",
        "Multi-sheet compliance workbook placing the 7-by-3 station-by-channel calendar-2027 statutory grid with live formulas on Compliance_Grid alongside channel calculations, archive verification, variant sensitivity, and rival route audits.",
        "",
        "1. Expected calendar-2027 glacial-silt turbidity exceedance-hours (above 45 NTU) by catchment:",
        f"a. ALP-ALB (Albula Gorge): {g1['ALP-ALB']:.2f} hours/year (admissible band {_band(b1['ALP-ALB'])} hours/year)",
        f"b. ALP-BIN (Binnatal Headwater): {g1['ALP-BIN']:.2f} hours/year (admissible band {_band(b1['ALP-BIN'])} hours/year)",
        f"c. ALP-ENG (Engelberg Aa): {g1['ALP-ENG']:.2f} hours/year (admissible band {_band(b1['ALP-ENG'])} hours/year)",
        f"d. ALP-KLO (Klontal Outlet): {g1['ALP-KLO']:.2f} hours/year (admissible band {_band(b1['ALP-KLO'])} hours/year)",
        f"e. ALP-MAG (Maggia Upper): {g1['ALP-MAG']:.2f} hours/year (admissible band {_band(b1['ALP-MAG'])} hours/year)",
        f"f. ALP-REU (Reuss Goschenen): {g1['ALP-REU']:.2f} hours/year (admissible band {_band(b1['ALP-REU'])} hours/year)",
        f"g. ALP-SIM (Simme Lenk): {g1['ALP-SIM']:.2f} hours/year (admissible band {_band(b1['ALP-SIM'])} hours/year)",
        "",
        "2. Expected calendar-2027 true river dissolved nitrate exceedance-hours (above 5.6 mg/L NO3-N) by catchment:",
        f"a. ALP-ALB (Albula Gorge): {g2['ALP-ALB']:.2f} hours/year (admissible band {_band(b2['ALP-ALB'])} hours/year)",
        f"b. ALP-BIN (Binnatal Headwater): {g2['ALP-BIN']:.2f} hours/year (admissible band {_band(b2['ALP-BIN'])} hours/year)",
        f"c. ALP-ENG (Engelberg Aa): {g2['ALP-ENG']:.2f} hours/year (admissible band {_band(b2['ALP-ENG'])} hours/year)",
        f"d. ALP-KLO (Klontal Outlet): {g2['ALP-KLO']:.2f} hours/year (admissible band {_band(b2['ALP-KLO'])} hours/year)",
        f"e. ALP-MAG (Maggia Upper): {g2['ALP-MAG']:.2f} hours/year (admissible band {_band(b2['ALP-MAG'])} hours/year)",
        f"f. ALP-REU (Reuss Goschenen): {g2['ALP-REU']:.2f} hours/year (admissible band {_band(b2['ALP-REU'])} hours/year)",
        f"g. ALP-SIM (Simme Lenk): {g2['ALP-SIM']:.2f} hours/year (admissible band {_band(b2['ALP-SIM'])} hours/year)",
        "",
        "3. Expected calendar-2027 winter road-salt specific conductance exceedance-hours (above 650 uS/cm) by catchment:",
        f"a. ALP-ALB (Albula Gorge): {g3['ALP-ALB']:.2f} hours/year (admissible band {_band(b3['ALP-ALB'])} hours/year)",
        f"b. ALP-BIN (Binnatal Headwater): {g3['ALP-BIN']:.2f} hours/year (admissible band {_band(b3['ALP-BIN'])} hours/year)",
        f"c. ALP-ENG (Engelberg Aa): {g3['ALP-ENG']:.2f} hours/year (admissible band {_band(b3['ALP-ENG'])} hours/year)",
        f"d. ALP-KLO (Klontal Outlet): {g3['ALP-KLO']:.2f} hours/year (admissible band {_band(b3['ALP-KLO'])} hours/year)",
        f"e. ALP-MAG (Maggia Upper): {g3['ALP-MAG']:.2f} hours/year (admissible band {_band(b3['ALP-MAG'])} hours/year)",
        f"f. ALP-REU (Reuss Goschenen): {g3['ALP-REU']:.2f} hours/year (admissible band {_band(b3['ALP-REU'])} hours/year)",
        f"g. ALP-SIM (Simme Lenk): {g3['ALP-SIM']:.2f} hours/year (admissible band {_band(b3['ALP-SIM'])} hours/year)",
        "",
        f"### {GF['pptx']}",
        "Six-slide Cantonal Water Inspectorate briefing opening on Slide 1 with the four-station FLAGGED designation call and catchment totals plotted against the 340.0-hour statutory line, followed by channel analyses on Slides 2 to 4, archive verification on Slide 5, and the full compliance grid on Slide 6.",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: Calendar-2027 glacial-silt turbidity exceedance-hours (above 45 NTU) by catchment",
        (
            f"1. Map pre-2024 legacy cantonal station codes via station_code_crosswalk.csv, normalize mixed Swiss "
            f"DD.MM.YYYY and ISO dates, and deduplicate exact batch rows across turbidity_daily_2022_2026.csv "
            f"({c1['turbidity_unique_rows']:,} station-days), alpine_hydrology_daily_2022_2026.csv "
            f"({c1['hydrology_unique_rows']:,} station-days), and hydropower_flushing_log_2022_2026.csv "
            f"({c1['flushing_unique_campaigns']} unique reservoir campaigns linked via reservoir_catchment_map.csv), "
            f"then load the {c1['approved_2027_campaigns']} signed APPROVED_2027 campaigns from "
            f"concession_flushing_plan_2027.xlsx per AHMI-WQM-2027 Sections 1.3 and 1.4."
        ),
        (
            f"2. Fit the nonlinear Hill-function in-window flush transport equation "
            f"phi(Q_flush) = Q_flush^gamma / (Q_flush^gamma + Q_half^gamma) with "
            f"Y_campaign = a0 * dur + c_in * M_k * phi(Q_flush) (a0 = {p1['a0']:.4f}, "
            f"c_in = {p1['c_in']:.5f}, Q_half = {p1['q_half']:.2f} m3/s, gamma = {p1['gamma']:.2f}, "
            f"in-window R^2 = {d1['r2_in_window']:.3f}) across the {c1['flushing_unique_campaigns']} historical "
            f"flushing campaigns to separate flushed sediment pass-through from fine silt deposited onto the gravel "
            f"bed D_k = M_k * (1 - phi(Q_flush)). Although post-flush calendar days 1 to 14 look flat during calm "
            f"regulated baseflow ({d1['post14_mean_h_d']:.3f} vs {d1['non_post14_mean_h_d']:.3f} hours/day) and "
            f"non-flush Q splines show mean R^2 = {d1['non_flush_spline_r2_mean']:.3f}, tracking the daily gravel-bed "
            f"silt stock B_(i,t) with exponential freshet mobilization "
            f"r_(i,t) = 1 - exp(-kappa * max(Q_(i,t) - Q90_i, 0) / Q90_i), daily consolidation factor "
            f"{mc['s1_overwinter_decay']:.4f}, and per-station natural power-law baseline "
            f"c0_i + c1_i * max(Q_(i,t) / Q_med_i - {mc['s1_nat_q_offset']:.2f}, 0)^{mc['s1_nat_q_power']:.2f} "
            f"reveals strong freshet resuspension (profiled kappa = {p1['kappa']:.2f}, c_resusp = {p1['c_resusp']:.5f})."
        ),
        (
            f"3. Replay each catchment's signed APPROVED_2027 flushing schedule in cyclic steady state across all five "
            f"closed 2022 to 2026 reference hydrological years and average per AHMI-WQM-2027 Section 3.2. A hurried "
            f"in-window flush plus non-flush Q-spline route omits delayed bed-silt rebound and files ALP-ALB "
            f"{rt['reflex']['s1']['ALP-ALB']:.2f} and ALP-KLO {rt['reflex']['s1']['ALP-KLO']:.2f} hours/year "
            f"(rigorous 14-day calendar lag files {rt['rigorous']['s1']['ALP-ALB']:.2f} and "
            f"{rt['rigorous']['s1']['ALP-KLO']:.2f}; 30-day low-outflow calendar dummy files "
            f"{rt['ofs_S1']['s1']['ALP-ALB']:.2f} and {rt['ofs_S1']['s1']['ALP-KLO']:.2f}). All three shortcuts are "
            f"ruled out by archive consistency check F1 (first two non-flush freshets above Q90 following low-outflow "
            f"< {mc['f1_low_outflow_m3s']:.0f} m3/s vs high-outflow > {mc['f1_high_outflow_m3s']:.0f} m3/s campaigns: "
            f"observed +{f1m['obs']:.3f} hours/day vs golden +{f1m['golden']:.3f}, reflex +{f1m['naive']:.3f}, "
            f"rigorous +{f1m['rigorous']:.3f}, and 30-day dummy +{f1m['one_fact']:.3f})."
        ),
        (
            f"4. Result: Calendar-2027 glacial-silt turbidity exceedance-hours are ALP-ALB {g1['ALP-ALB']:.2f} "
            f"hours/year (band {_band(b1['ALP-ALB'])}), ALP-KLO {g1['ALP-KLO']:.2f} hours/year "
            f"({_band(b1['ALP-KLO'])}), ALP-BIN {g1['ALP-BIN']:.2f} ({_band(b1['ALP-BIN'])}), ALP-ENG "
            f"{g1['ALP-ENG']:.2f} ({_band(b1['ALP-ENG'])}), ALP-MAG {g1['ALP-MAG']:.2f} ({_band(b1['ALP-MAG'])}), "
            f"ALP-REU {g1['ALP-REU']:.2f} ({_band(b1['ALP-REU'])}), and ALP-SIM {g1['ALP-SIM']:.2f} "
            f"({_band(b1['ALP-SIM'])})."
        ),
        "",
        "### Independent step 2: Calendar-2027 true river dissolved nitrate exceedance-hours (above 5.6 mg/L NO3-N) by catchment",
        (
            f"1. Conform station aliases, timestamps, and duplicate batch rows in nitrate_catchment_6h_2022_2026.csv "
            f"({c1['nitrate_unique_rows']:,} six-hour station blocks), subsonde_refresh_events_2022_2026.csv "
            f"({c1['refresh_unique_events']:,} REFRESH_FAIL and REFRESH_OK transitions), and "
            f"lab_ic_reference_splits_2022_2026.csv ({c1['lab_splits_rows']} accredited central-lab ion-chromatography splits), join "
            f"sub-catchment weights and relative concentration ratios from subsonde_hydro_weights.csv, and load signed "
            f"APPROVED_2027 nitrogen load indices from nitrate_basin_plan_2027.xlsx per AHMI-WQM-2027 Sections 1.3 and 4.1."
        ),
        (
            f"2. Replay each sub-sonde's 48-hour SCADA cache TTL state timeline block by block from REFRESH_FAIL until "
            f"REFRESH_OK. Raw stale block shares are nearly uniform across all seven catchments "
            f"({d2['stale_rate_min']:.3f} to {d2['stale_rate_max']:.3f}) and unconditional lab-versus-telemetry "
            f"comparisons show R^2 = {d2['uncond_lab_r2']:.3f} with mean bias {d2['uncond_lab_bias_mg_l']:+.3f} mg/L. "
            f"Using normalized effective weights eff_w_(i,k) = (w_(i,k) * r_(i,k)) / sum_j(w_(i,j) * r_(i,j)) and "
            f"recursively inverting the served composite block by block via "
            f"Y_hat_(i,t) = (X_(i,t) - sum_{{stale k}} eff_w_(i,k) * Y_hat_(i,last_ok(k))) / sum_{{live k}} eff_w_(i,k) "
            f"(with Y_hat_(i,t) = X_(i,t) when all six sub-sondes are live) recovers true river nitrate and lifts "
            f"lab-split alignment to R^2 = {d2['deconv_lab_r2']:.3f}, separating rising-limb peak masking at ALP-BIN "
            f"from falling-limb peak-lock inflation at ALP-MAG."
        ),
        (
            f"3. Scale each catchment's deconvolved historical six-hour nitrate series by its signed APPROVED_2027 "
            f"nitrogen load index and average exceedance-hours above 5.6 mg/L across the five hydrological years per "
            f"AHMI-WQM-2027 Section 4.2. Scaling raw served telemetry files ALP-BIN {rt['reflex']['s2']['ALP-BIN']:.2f} "
            f"and ALP-MAG {rt['reflex']['s2']['ALP-MAG']:.2f} hours/year (lab regression with station fixed effects "
            f"and concurrent failure ticks files {rt['rigorous']['s2']['ALP-BIN']:.2f} and "
            f"{rt['rigorous']['s2']['ALP-MAG']:.2f}; direct sparse lab shares file "
            f"{rt['calibrated']['s2']['ALP-BIN']:.2f} and {rt['calibrated']['s2']['ALP-MAG']:.2f}; uniform "
            f"1/(1-stale_share) gross-up files {rt['ofs_S2']['s2']['ALP-BIN']:.2f} and "
            f"{rt['ofs_S2']['s2']['ALP-MAG']:.2f}). All four shortcuts are ruled out by observable archive check F2 "
            f"(stale lab splits with stale weight >= {mc['f2_stale_weight_cutoff']:.2f} stratified by observable "
            f"telemetry drift from last live block >= +{mc['f2_drift_rising_mg_l']:.2f} vs <= "
            f"{mc['f2_drift_falling_mg_l']:.2f} mg/L: observed +{f2m['obs']:.3f} mg/L vs golden +{f2m['golden']:.3f}, "
            f"served telemetry 0.000, and concurrent-tick lab regression +{f2m['rigorous']:.3f})."
        ),
        (
            f"4. Result: Calendar-2027 true river dissolved nitrate exceedance-hours are ALP-BIN {g2['ALP-BIN']:.2f} "
            f"hours/year (band {_band(b2['ALP-BIN'])}), ALP-MAG {g2['ALP-MAG']:.2f} hours/year "
            f"({_band(b2['ALP-MAG'])}), ALP-ALB {g2['ALP-ALB']:.2f} ({_band(b2['ALP-ALB'])}), ALP-ENG "
            f"{g2['ALP-ENG']:.2f} ({_band(b2['ALP-ENG'])}), ALP-KLO {g2['ALP-KLO']:.2f} ({_band(b2['ALP-KLO'])}), "
            f"ALP-REU {g2['ALP-REU']:.2f} ({_band(b2['ALP-REU'])}), and ALP-SIM {g2['ALP-SIM']:.2f} "
            f"({_band(b2['ALP-SIM'])})."
        ),
        "",
        "### Independent step 3: Calendar-2027 winter road-salt specific conductance exceedance-hours (above 650 uS/cm) by catchment",
        (
            f"1. Conform station aliases, timestamps, and duplicate rows in conductivity_daily_2022_2026.csv "
            f"({c1['cond_unique_rows']:,} winter station-days across WY2022 to WY2026) and "
            f"powerhouse_dispatch_4h_2022_2026.csv ({c1['dispatch_unique_rows']:,} four-hour plant generation blocks), "
            f"join rated hydraulic head and plant efficiency from powerhouse_catchment_register.csv, and load signed "
            f"APPROVED_2027 Art. 39a GSchG weekday and weekend peaking profiles from gschg_hydropeaking_plan_2027.xlsx "
            f"per AHMI-WQM-2027 Sections 1.3 and 5.1."
        ),
        (
            f"2. Convert each Pelton and Francis plant's four-hour electrical generation MW to turbine discharge via "
            f"Q = P / (eta * 9,810 * H) per AHMI-WQM-2027 Section 5.1, recover daily natural baseflow from daily mean "
            f"flow conservation Q_base_(i,d) = Q_daily_mean_(i,d) - Q_turb_mean_(i,d), and reconstruct total four-hour "
            f"river discharge Q_(i,d,b) = Q_base_(i,d) + Q_turb_(i,d,b) (with 2027 profiles applying multipliers r_b to "
            f"daily mean turbine discharge Q_(i,d,b) = Q_base_(i,d) + r_b * Q_turb_mean_(i,d), verified on historical "
            f"weekends where q_turb / q_turb_mean averages {d3['wknd_qturb_ratio_mean']:.4f} matching the filed "
            f"{mc['wknd_sunk_2027']:.2f} weekend ratio, whereas Q_tot / Q_mean is {d3['wknd_qtot_ratio_mean']:.4f}). "
            f"Daily flow-weighted mean conductivity tracks daily salt/Q_mean tightly (R^2 = {d3['daily_mean_cond_r2']:.3f}) "
            f"and is invariant to sub-daily peaking, so jointly estimate each catchment's sub-daily dilution law "
            f"(C_bg, beta, sigma) via exact six-block Poisson-Binomial maximum likelihood on daily exceedance counts "
            f"paired with daily mean conductivity Gaussian likelihood using Var(C_mean) = sigma^2 / {mc['s3_blocks_per_day']}."
        ),
        (
            f"3. Integrate the fitted sub-daily dilution threshold probability over each catchment's signed "
            f"APPROVED_2027 Art. 39a weekday peaking profile on historical weekdays and weekend profile "
            f"({mc['wknd_sunk_2027']:.2f}) on historical weekends across the five winter seasons per AHMI-WQM-2027 "
            f"Section 5.2. A daily-mean salt/Q spline files ALP-ENG {rt['reflex']['s3']['ALP-ENG']:.2f} and ALP-SIM "
            f"{rt['reflex']['s3']['ALP-SIM']:.2f} hours/year (adding daily mean MW and weekday indicators files "
            f"{rt['rigorous']['s3']['ALP-ENG']:.2f} and {rt['rigorous']['s3']['ALP-SIM']:.2f}; regressing daily "
            f"exceedance on raw MW peak/trough ratio without head conversion files "
            f"{rt['ofs_S3']['s3']['ALP-ENG']:.2f} and {rt['ofs_S3']['s3']['ALP-SIM']:.2f}). All three shortcuts are "
            f"ruled out by archive check F3 (matched winter salt/Q_mean band {mc['f3_sq_band_low']:.0f} to "
            f"{mc['f3_sq_band_high']:.0f} kg/(m3/s), high-peaking Q_max/Q_min >= {mc['f3_peak_ratio_min']:.1f} vs flat "
            f"<= {mc['f3_flat_ratio_max']:.2f}: observed +{f3m['obs']:.3f} hours/day vs golden +{f3m['golden']:.3f}, "
            f"daily spline +{f3m['naive']:.3f}, rigorous daily MW +{f3m['rigorous']:.3f}, and raw MW ratio "
            f"+{f3m['one_fact']:.3f})."
        ),
        (
            f"4. Result: Calendar-2027 winter road-salt specific conductance exceedance-hours are ALP-ENG "
            f"{g3['ALP-ENG']:.2f} hours/year (band {_band(b3['ALP-ENG'])}), ALP-SIM {g3['ALP-SIM']:.2f} hours/year "
            f"({_band(b3['ALP-SIM'])}), ALP-ALB {g3['ALP-ALB']:.2f} ({_band(b3['ALP-ALB'])}), ALP-BIN "
            f"{g3['ALP-BIN']:.2f} ({_band(b3['ALP-BIN'])}), ALP-KLO {g3['ALP-KLO']:.2f} ({_band(b3['ALP-KLO'])}), "
            f"ALP-MAG {g3['ALP-MAG']:.2f} ({_band(b3['ALP-MAG'])}), and ALP-REU {g3['ALP-REU']:.2f} "
            f"({_band(b3['ALP-REU'])})."
        ),
        "",
        "### Combine",
        (
            f"1. Sum each catchment's three disjoint unrounded calendar-2027 channel exceedance totals under "
            f"AHMI-WQM-2027 Section 2.1 (excluding groundwater borehole temperature and lake bathymetry records per "
            f"Section 1.2) and test against the uniform 340.0-hour statutory trigger: FLAGGED (>= 340.0 hours/year) "
            f"are ALP-REU {tot['ALP-REU']:.1f}, ALP-ENG {tot['ALP-ENG']:.1f}, ALP-BIN {tot['ALP-BIN']:.1f}, and "
            f"ALP-ALB {tot['ALP-ALB']:.1f} hours/year; ROUTINE (< 340.0 hours/year) are ALP-KLO {tot['ALP-KLO']:.1f}, "
            f"ALP-MAG {tot['ALP-MAG']:.1f}, and ALP-SIM {tot['ALP-SIM']:.1f} hours/year (four FLAGGED, three ROUTINE; "
            f"displayed 1-decimal totals reflect unrounded live workbook sums)."
        ),
        (
            f"2. Step independence: dropping Step 1 alone flips ALP-ALB ({rt['S1_dropped']['total']['ALP-ALB']:.1f}) "
            f"and ALP-KLO ({rt['S1_dropped']['total']['ALP-KLO']:.1f}), filing {rt['S1_dropped']['answer']}; dropping "
            f"Step 2 alone flips ALP-BIN ({rt['S2_dropped']['total']['ALP-BIN']:.1f}) and ALP-MAG "
            f"({rt['S2_dropped']['total']['ALP-MAG']:.1f}), filing {rt['S2_dropped']['answer']}; dropping Step 3 alone "
            f"flips ALP-ENG ({rt['S3_dropped']['total']['ALP-ENG']:.1f}) and ALP-SIM "
            f"({rt['S3_dropped']['total']['ALP-SIM']:.1f}), filing {rt['S3_dropped']['answer']}. Dropping all three "
            f"(reflex route: {rt['reflex']['answer']}) misclassifies all six open catchments."
        ),
        (
            f"3. Margins and archive verification: the thinnest margin across all seven catchments is "
            f"{fig['min_station_margin_h']:.2f} hours on ALP-KLO ({tot['ALP-KLO']:.1f} vs 340.0 hours/year), equal to "
            f"{fig['min_margin_to_spread_ratio']:.2f}x maximum 64-variant spread ({klo_row['family_spread_h']:.2f} "
            f"hours). All 64 core Cartesian variants, all {fig['extended_cartesian_count']} extended Section 5.2-compliant "
            f"combinations (minimum margin {fig['extended_cartesian_min_margin_h']:.2f} hours), and all six "
            f"+/-{mc['perturbation_pct']}% channel structural-correction perturbations over the reflex baseline file "
            f"the identical four-station FLAGGED set, while composite normalized RMS archive error across F1, F2, and "
            f"F3 is {crms['golden']:.4f} vs {crms['rigorous']:.4f} rigorous and {crms['naive']:.4f} reflex."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Varying Step 1 critical freshet discharge quantile to Q89 or Q91: Q89 gives ALP-ALB "
            f"{v1['V1_q89_pow']['ALP-ALB']:.2f} and ALP-KLO {v1['V1_q89_pow']['ALP-KLO']:.2f} hours/year; Q91 gives "
            f"ALP-ALB {v1['V1_q91_pow']['ALP-ALB']:.2f} and ALP-KLO {v1['V1_q91_pow']['ALP-KLO']:.2f} hours/year; "
            f"both sit inside bands and preserve the exact four-station FLAGGED call."
        ),
        (
            f"2. Replacing Step 1 power-law natural discharge baseline and overwinter consolidation with a quadratic "
            f"baseline and zero overwinter decay (or using a 1-year steady-state spin-up): quadratic no-decay gives "
            f"ALP-ALB {v1['V1_quad_nodecay']['ALP-ALB']:.2f} and ALP-KLO {v1['V1_quad_nodecay']['ALP-KLO']:.2f} "
            f"hours/year (1-year spin-up gives {v1['V1_spin1']['ALP-ALB']:.2f} and {v1['V1_spin1']['ALP-KLO']:.2f}); "
            f"both hold the exact four-station call."
        ),
        (
            f"3. Using uniform sub-sonde concentration ratios (r = 1) or applying a post-deconvolution linear "
            f"calibration against accredited central-lab IC splits on Step 2: uniform ratios give ALP-BIN "
            f"{v2['V2_uniform_ratio']['ALP-BIN']:.2f} and ALP-MAG {v2['V2_uniform_ratio']['ALP-MAG']:.2f} hours/year; "
            f"lab-calibrated deconvolution gives ALP-BIN {v2['V2_lab_calibrated']['ALP-BIN']:.2f} and ALP-MAG "
            f"{v2['V2_lab_calibrated']['ALP-MAG']:.2f} hours/year; both stay inside bands and hold the call."
        ),
        (
            f"4. Smoothing Step 2 threshold crossings with a probit measurement-noise model estimated from "
            f"lab-versus-deconvolved residuals: probit deconvolution gives ALP-BIN "
            f"{v2['V2_probit_deconv']['ALP-BIN']:.2f} and ALP-MAG {v2['V2_probit_deconv']['ALP-MAG']:.2f} "
            f"hours/year, inside bands and holding the identical call."
        ),
        (
            f"5. Substituting a logit link, pooled dispersion standard deviation, or two-stage mean-OLS plus "
            f"Poisson-Binomial DP MLE on Step 3: logit gives ALP-ENG {v3['V3_logit_dp']['ALP-ENG']:.2f} and ALP-SIM "
            f"{v3['V3_logit_dp']['ALP-SIM']:.2f} hours/year; pooled sigma gives {v3['V3_pooled_sig_dp']['ALP-ENG']:.2f} "
            f"and {v3['V3_pooled_sig_dp']['ALP-SIM']:.2f}; two-stage OLS gives "
            f"{v3['V3_two_stage_ols_dp']['ALP-ENG']:.2f} and {v3['V3_two_stage_ols_dp']['ALP-SIM']:.2f}; all land "
            f"inside bands and keep the identical call."
        ),
        (
            f"6. Substituting exact flow-weighted daily-mean variance (Var(C_mean) = sigma^2 * sum(w_b^2)), separate "
            f"sub-daily and daily-mean dispersion parameters, pure six-block Poisson-Binomial count MLE, or exact 5/7 "
            f"weekday plus 2/7 weekend analytical expectation on Step 3: flow-weighted variance gives ALP-ENG "
            f"{v3['V3_joint_w2']['ALP-ENG']:.2f} and ALP-SIM {v3['V3_joint_w2']['ALP-SIM']:.2f}; separate-variance "
            f"gives ALP-BIN {v3['V3_joint_free']['ALP-BIN']:.2f} and ALP-ENG {v3['V3_joint_free']['ALP-ENG']:.2f}; "
            f"pure Poisson-Binomial gives ALP-BIN {v3['V3_pb_only']['ALP-BIN']:.2f} and ALP-SIM "
            f"{v3['V3_pb_only']['ALP-SIM']:.2f}; 5/7 expectation gives ALP-KLO {v3['V3_exp_5_7']['ALP-KLO']:.2f} and "
            f"ALP-ENG {v3['V3_exp_5_7']['ALP-ENG']:.2f}; every station sits inside its admissible band and all "
            f"{fig['extended_cartesian_count']} extended combinations file the exact four-station FLAGGED set "
            f"(remapping weekdays to calendar-2027 dates departs from AHMI-WQM-2027 Section 5.2's literal historical "
            f"weekday/weekend rule yet still holds the identical call, with ALP-ENG {c27['s3']['ALP-ENG']:.2f} and "
            f"ALP-SIM {c27['s3']['ALP-SIM']:.2f})."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"1. Standard single-file models (in-window flushing plus non-flush Q spline and 14-day calendar lag, "
            f"served nitrate telemetry or lab-on-telemetry regression with concurrent failure ticks, and cubic "
            f"daily-mean salt/Q spline with daily mean MW): files ALP-ALB {rt['rigorous']['total']['ALP-ALB']:.1f}, "
            f"ALP-BIN {rt['rigorous']['total']['ALP-BIN']:.1f}, ALP-ENG {rt['rigorous']['total']['ALP-ENG']:.1f}, "
            f"ALP-KLO {rt['rigorous']['total']['ALP-KLO']:.1f}, ALP-MAG {rt['rigorous']['total']['ALP-MAG']:.1f}, "
            f"and ALP-SIM {rt['rigorous']['total']['ALP-SIM']:.1f} hours/year, flagging {rt['rigorous']['answer']} "
            f"(inverting all six open stations). Ruled out directly by AHMI-WQM-2027 Section 6.1 (cross-file physical "
            f"consistency and out-of-sample accuracy) and closed-archive data checks F1 (+{f1m['rigorous']:.3f} vs "
            f"+{f1m['obs']:.3f} hours/day), F2 (+{f2m['rigorous']:.3f} vs +{f2m['obs']:.3f} mg/L), and F3 "
            f"(+{f3m['rigorous']:.3f} vs +{f3m['obs']:.3f} hours/day; composite RMS {crms['rigorous']:.4f} vs "
            f"{crms['golden']:.4f})."
        ),
        (
            f"2. Direct sparse central-lab exceedance shares, partial one-fact shortcuts, or applying Art. 39a GSchG "
            f"sunk_flow_ratio multipliers directly to total daily river discharge Q_daily_mean instead of turbine "
            f"discharge Q_turb_mean: taking direct lab-split exceedance shares gives ALP-BIN "
            f"{rt['calibrated']['s2']['ALP-BIN']:.2f} and ALP-MAG {rt['calibrated']['s2']['ALP-MAG']:.2f} hours/year "
            f"and flags all seven catchments ({rt['calibrated']['answer']}); 30-day low-outflow dummy gives ALP-ALB "
            f"{rt['ofs_S1']['s1']['ALP-ALB']:.2f} ({rt['ofs_S1']['answer']}); uniform 1/(1-stale_share) gross-up "
            f"gives ALP-MAG {rt['ofs_S2']['s2']['ALP-MAG']:.2f} ({rt['ofs_S2']['answer']}); daily OLS on raw MW "
            f"peak/trough ratio gives ALP-ENG {rt['ofs_S3']['s3']['ALP-ENG']:.2f} ({rt['ofs_S3']['answer']}); and "
            f"applying sunk_flow_ratio to total river discharge inflates ALP-KLO to {wtr['total']['ALP-KLO']:.1f} and "
            f"ALP-MAG to {wtr['total']['ALP-MAG']:.1f} hours/year ({wtr['answer']}). Ruled out by AHMI-WQM-2027 "
            f"Sections 5.1 and 6.1, gschg_hydropeaking_plan_2027.xlsx Cover_Notice (4-hour turbine operating profiles "
            f"conserving daily natural baseflow, verified by historical weekend q_turb / q_turb_mean = "
            f"{d3['wknd_qturb_ratio_mean']:.4f} vs Q_tot / Q_mean = {d3['wknd_qtot_ratio_mean']:.4f}), and archive "
            f"checks F1, F2, and F3 (one-fact composite RMS {crms['one_fact']:.4f} vs {crms['golden']:.4f})."
        ),
        "",
    ]
    return "\n".join(lines)


def main():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        fig = json.load(fh)
    text = build_submission(fig)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    assert "|---" not in text, "Markdown table detected in submission.md!"
    out_path = os.path.join(TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"Wrote {out_path} ({len(text):,} chars)")


if __name__ == "__main__":
    main()
