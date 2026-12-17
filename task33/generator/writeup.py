#!/usr/bin/env python3
"""task33/generator/writeup.py: Emit task33/submission.md purely from task33/generator/figures.json.

Conforms strictly to:
  - Client guidelines 2026-12-07 (steps_block_check.py): Final Recommendation, Supplementary Questions,
    Step-by-Step (Independent step 1..3 each ending in Result + Combine), Alternative Answers / Paths
  - Anti-templating audit 2026-12-13 (template_check.py): zero F1/F2/F3 scaffold, zero drop-one lattice,
    zero Cartesian method grid recitation
  - Determinism check (figures_check.py): every numeric figure drawn verbatim from figures.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402


def build_submission(figs):
    b = figs["bands"]
    s1g = figs["step1_golden_by_obs"]
    s2g = figs["step2_golden_by_obs"]
    s3g8 = figs["step3_fa_by_obs_t08_golden"]
    cc = figs["cost_curve"]
    vr = figs["valid_routes"]
    wr = figs["wrong_routes"]
    diag = figs["diagnostics"]

    lines = []

    # ------------------------------------------------------------------
    # Tags
    # ------------------------------------------------------------------
    lines += [
        "## Tags",
        "- Domain: Physical & Environmental Sciences",
        "- Subdomain: Sensor calibration & measurement uncertainty",
        "- Analysis type: Data Quality, Monitoring & Alerting",
        "- Deliverables: `aurc_watchdog_calibration_workbook.xlsx`, `aurc_watchdog_policy_brief.pptx`",
        "",
    ]

    # ------------------------------------------------------------------
    # Final Recommendation (no numeric cost figures in sentence 1;
    # single-step supporting figures only after; Combine totals in Combine/Supplementary)
    # ------------------------------------------------------------------
    lines += [
        "## Final Recommendation",
        (
            f"Set the Andean University Radiometry Consortium (AURC) network-wide FY2027/28 automated "
            f"quality-control watchdog irradiance residual threshold to **{figs['recommended_threshold_label']}**, "
            f"tightening from the legacy {figs['legacy_threshold_wm2']} W/m^2 operating threshold and rejecting "
            f"the {figs['reflex_threshold_label']} loose ceiling favored by unadjusted models."
        ),
        "",
        (
            f"Three independent radiometric subsystem forecasts drive this setting. First, recovering each "
            f"pyrheliometer housing's fixed gauge-pressure polarity from the unified 2022-2026 SCADA barometry "
            f"archive raises network enclosure thermal-drift exposure to {figs['step1_total_golden_h']:,.2f} h/yr, "
            f"with Elqui Ridge reaching {figs['s1_elqui_ridge_h']:.2f} h/yr (band {b['s1_elqui_ridge_h'][0]:.2f} to "
            f"{b['s1_elqui_ridge_h'][1]:.2f} h/yr) while Copiapo Mesa drops to {figs['s1_copiapo_mesa_h']:.2f} h/yr "
            f"(band {b['s1_copiapo_mesa_h'][0]:.2f} to {b['s1_copiapo_mesa_h'][1]:.2f} h/yr). Second, stripping "
            f"shared regional synoptic aerosol variation and dating spectral cascades by earliest sustained own-noise "
            f"departure raises upstream primary spectral-tracker fault exposure to {figs['step2_upstream_golden_h']:.2f} "
            f"h/yr (versus {figs['step2_downstream_golden_h']:.2f} h/yr downstream), shifting Huasco Bench to "
            f"{figs['s2_huasco_bench_h']:.2f} h/yr (band {b['s2_huasco_bench_h'][0]:.2f} to {b['s2_huasco_bench_h'][1]:.2f} "
            f"h/yr) and Taltal Bluff to {figs['s2_taltal_bluff_h']:.2f} h/yr (band {b['s2_taltal_bluff_h'][0]:.2f} to "
            f"{b['s2_taltal_bluff_h'][1]:.2f} h/yr). Third, modeling broadband pyranometer ventilator fan stalls at "
            f"each instrument's latest-effective factory hold voltage projects {figs['step3_fa_network_t10']:,.2f} "
            f"network false-alarm dispatches/yr at 10 W/m^2 ({figs['step3_fa_network_t08']:,.2f} at 8 W/m^2, where "
            f"Atacama Crest falls to {figs['s3_atacama_crest_fa_08']:.2f}, band {b['s3_atacama_crest_fa_08'][0]:.2f} "
            f"to {b['s3_atacama_crest_fa_08'][1]:.2f}, and Huasco Bench climbs to {figs['s3_huasco_bench_fa_08']:.2f}, "
            f"band {b['s3_huasco_bench_fa_08'][0]:.2f} to {b['s3_huasco_bench_fa_08'][1]:.2f})."
        ),
        "",
    ]

    # ------------------------------------------------------------------
    # Supplementary Questions (grouped by golden deliverable)
    # ------------------------------------------------------------------
    lines += [
        "## Supplementary Questions",
        "",
        "### Deliverable 1: `aurc_watchdog_calibration_workbook.xlsx`",
        "1. **Threshold Optimization (`Threshold_Optimization` tab):** Full eleven-threshold FY2027/28 expected annual QA cost table (CLP millions) combining expected dispatches (CLP 985,000 per dispatch), unflagged enclosure drift (CLP 760,000 per hour), and unflagged spectral faults (CLP 1,060,000 per hour):",
        "",
        "| Threshold (W/m^2) | False-Alarm Dispatches N_FA | Dispatch Cost (CLP M) | Missed Encl. Cost (CLP M) | Missed Spectral Cost (CLP M) | Total Expected QA Cost (CLP M) |",
        "|---|---|---|---|---|---|",
    ]
    for tau in core.THRESHOLDS:
        d = cc[str(tau)]
        mark = " (Recommended)" if tau == figs["recommended_threshold_wm2"] else (" (Legacy)" if tau == 15 else "")
        lines.append(
            f"| {tau}{mark} | {d['n_fa']:,.2f} | {d['cost_dispatch_m']:,.2f} | "
            f"{d['cost_encl_m']:,.2f} | {d['cost_spec_m']:,.2f} | {d['total_cost_m']:,.2f} |"
        )

    lines += [
        "",
        f"2. **Station Pyrheliometer Enclosure Thermal-Drift Forecast (`Enclosure_Thermal_Drift` tab):** Network total **{figs['step1_total_golden_h']:,.2f} h/yr** across 120 active FY2027/28 enclosures: Elqui Ridge **{s1g['Elqui Ridge']:.2f} h/yr** (graded band {b['s1_elqui_ridge_h'][0]:.2f} to {b['s1_elqui_ridge_h'][1]:.2f} h/yr), Atacama Crest {s1g['Atacama Crest']:.2f} h/yr, Huasco Bench {s1g['Huasco Bench']:.2f} h/yr, Taltal Bluff {s1g['Taltal Bluff']:.2f} h/yr, Pampa Salar {s1g['Pampa Salar']:.2f} h/yr, and Copiapo Mesa **{s1g['Copiapo Mesa']:.2f} h/yr** (graded band {b['s1_copiapo_mesa_h'][0]:.2f} to {b['s1_copiapo_mesa_h'][1]:.2f} h/yr).",
        f"3. **Station Primary Spectral-Tracker Fault Exposure (`Spectral_Cascade_Ledger` tab):** Upstream tier **{figs['step2_upstream_golden_h']:.2f} h/yr** (Huasco Bench **{s2g['Huasco Bench']:.2f} h/yr**, graded band {b['s2_huasco_bench_h'][0]:.2f} to {b['s2_huasco_bench_h'][1]:.2f} h/yr; Atacama Crest {s2g['Atacama Crest']:.2f} h/yr; Copiapo Mesa {s2g['Copiapo Mesa']:.2f} h/yr; Elqui Ridge {s2g['Elqui Ridge']:.2f} h/yr) and downstream tier **{figs['step2_downstream_golden_h']:.2f} h/yr** (Pampa Salar {s2g['Pampa Salar']:.2f} h/yr; Taltal Bluff **{s2g['Taltal Bluff']:.2f} h/yr**, graded band {b['s2_taltal_bluff_h'][0]:.2f} to {b['s2_taltal_bluff_h'][1]:.2f} h/yr); network total {figs['step2_total_golden_h']:,.2f} h/yr.",
        f"4. **Station Broadband Pyranometer False-Alarm Dispatch Projections (`Pyranometer_False_Alarms` tab):** At the 8 W/m^2 benchmark across 36 pyranometers (220 checks/unit/yr), network false-alarm dispatches total **{figs['step3_fa_network_t08']:,.2f}/yr**: Huasco Bench **{s3g8['Huasco Bench']:.2f}** (graded band {b['s3_huasco_bench_fa_08'][0]:.2f} to {b['s3_huasco_bench_fa_08'][1]:.2f}), Elqui Ridge {s3g8['Elqui Ridge']:.2f}, Taltal Bluff {s3g8['Taltal Bluff']:.2f}, Copiapo Mesa {s3g8['Copiapo Mesa']:.2f}, Atacama Crest **{s3g8['Atacama Crest']:.2f}** (graded band {b['s3_atacama_crest_fa_08'][0]:.2f} to {b['s3_atacama_crest_fa_08'][1]:.2f}), and Pampa Salar {s3g8['Pampa Salar']:.2f}. Across thresholds, network dispatches decline from {figs['step3_fa_network_t06']:,.2f} at 6 W/m^2 to {figs['step3_fa_network_t10']:,.2f} at 10 W/m^2, {figs['step3_fa_network_t15']:,.2f} at 15 W/m^2, and {figs['step3_fa_network_t16']:,.2f} at 16 W/m^2.",
        f"5. **Methodology and Conformance (`Methodology_Notes` tab):** Documents conformance of {figs['conformed_archive_rows']:,} multi-format telemetry records, exclusion of `radiosonde_ozone_profiles_2026.xlsx` and `sky_imager_cloud_index.json` per governance Section 1.2, and all three archive verification checks.",
        "",
        "### Deliverable 2: `aurc_watchdog_policy_brief.pptx`",
        f"1. **Executive Decision & Cost Impact (Slides 1-2, 6):** Leads directly with the **10 W/m^2** network recommendation at total expected FY2027/28 QA cost **CLP {figs['cost_optimal_m']:,.2f} M**, saving **CLP {figs['cost_saving_vs_legacy_m']:.2f} M/yr** ({figs['cost_saving_vs_legacy_pct']:.1f}%) relative to legacy 15 W/m^2 (CLP {figs['cost_legacy_15_m']:,.2f} M) and beating adjacent settings 9 W/m^2 (CLP {figs['cost_t09_m']:,.2f} M, margin CLP {figs['margin_vs_t09_m']:.2f} M) and 11 W/m^2 (CLP {figs['cost_t11_m']:,.2f} M, margin CLP {figs['margin_vs_t11_m']:.2f} M).",
        f"2. **Subsystem Evidence Visuals (Slides 3-5):** Contrasts directional vs unsigned enclosure thermal drift (+{diag['polarity_contrast_obs']:.3f} observed log-drift polarity contrast), de-synopted vs raw alert-peak spectral fault attribution (+{diag['spectral_ccf_asym_obs']:.3f} Huasco-to-Taltal lag-3 slot asymmetry; {diag['hb_tb_origin_hb']} of {diag['hb_tb_dual']} dual-alert episodes originated at Huasco Bench), and fan-hold crossing vs raw-voltage pyranometer dispatches (+{diag['stall_step_jump_obs_wm2']:.3f} W/m^2 step jump across zero voltage margin; joint logistic-mixture log-likelihood gain +{diag['s3_mix_delta_ll']:,.1f}).",
        "",
    ]

    # ------------------------------------------------------------------
    # Step-by-Step (strictly 3 Independent steps + Combine; NO cross-step references!)
    # ------------------------------------------------------------------
    lines += [
        "## Step-by-Step",
        "",
        "### Independent step 1: FY2027/28 pyrheliometer enclosure thermal-drift hours",
        f"1. **Unify SQLite facility barometry and harmonize pressure units:** Open `enclosure_qc_archive.db` and union `scada_barometry_legacy` ({figs['barometry_legacy_rows']:,} weekly rows from 2022-01-03 through 2024-06-24, converting {figs['barometry_hpa_rows']:,} `hPa` rows to `kPa` by dividing by 10) with `scada_barometry_v2` ({figs['barometry_v2_rows']:,} weekly rows from 2024-07-01 through 2026-12-21), yielding {figs['barometry_total_rows']:,} weekly enclosure barometry records across all 216 enclosures and 260 Mondays. Set aside the out-of-scope atmospheric climatology archives (`radiosonde_ozone_profiles_2026.xlsx`, `sky_imager_cloud_index.json`) per `AURC_Watchdog_Governance_FY26_27.pdf` Section 1.2.",
        f"2. **Recover enclosure gauge-pressure polarity across the elevation gradient:** Enclosure 5-year mean ambient station pressures span {figs['baro_min_kpa']:.2f} to {figs['baro_max_kpa']:.2f} kPa (a {figs['baro_span_kpa']:.2f} kPa Andean altitude gradient) that masks raw manifold pressure. Computing the weekly gauge differential `supply_kpa - baro_kpa` per enclosure recovers each housing's constant physical pressurization sign across all 260 weeks: {figs['step1_positive_enclosures']} positively pressurized (`+1`) and {figs['step1_negative_enclosures']} negatively aspirated (`-1`) housings (an exact 18/18 split at every observatory).",
        f"3. **Fit the directional Gamma log-link GLM on quarterly drift records:** Join enclosure polarity to all {figs['enclosure_drift_rows']:,} rows of `enclosure_drift_quarterly` and fit a Gamma log-link GLM with observatory fixed effects, centered ambient temperature (`beta = {figs['step1_beta_temp']:.4f}`), normalized dust-soiling index (`beta = {figs['step1_beta_dust']:.4f}`), enclosure age (`beta = {figs['step1_beta_age']:.4f}`), symmetric `|purge_shift|` turbulence (`beta = {figs['step1_beta_abs_du']:.4f}`), and the directional interaction `sgn(dP) * purge_shift` (`beta = {figs['step1_beta_dir_du']:.4f}`). Model log R^2 rises from {figs['step1_hur_log_r2']:.3f} (unsigned) to {figs['step1_gold_log_r2']:.3f} (directional). Empirical verification on 2025-26 quarters (`sgn(dP)*du >= +10%` vs `<= -10%`) confirms an observed log mean-drift contrast of +{diag['polarity_contrast_obs']:.3f} against +{diag['polarity_contrast_golden']:.3f} predicted (0.000 structural directional slope; +{diag['polarity_contrast_unsigned_emp']:.3f} empirically on the 2025-26 subset under the unsigned GLM).",
        f"4. **Project the 120 active FY2027/28 enclosures across four climatological quarters:** Read the active 120-enclosure roster (20 per observatory, FY2027/28 start ages advancing 0.25 yr/quarter, and planned purge shifts) from `radiometry_ops_schedule_FY27.xlsx` (`Enclosure_Roster`) and evaluate expected drift using each observatory's 2022-2026 quarterly mean temperature and normalized dust-soiling index per governance Section 3.2.",
        (
            f"5. Result: Projected FY2027/28 pyrheliometer enclosure thermal-drift exposure totals **{figs['step1_total_golden_h']:,.2f} h/yr** "
            f"across the network: Elqui Ridge **{s1g['Elqui Ridge']:.2f} h/yr** (band {b['s1_elqui_ridge_h'][0]:.2f} to {b['s1_elqui_ridge_h'][1]:.2f} h/yr), "
            f"Copiapo Mesa **{s1g['Copiapo Mesa']:.2f} h/yr** (band {b['s1_copiapo_mesa_h'][0]:.2f} to {b['s1_copiapo_mesa_h'][1]:.2f} h/yr), "
            f"Atacama Crest {s1g['Atacama Crest']:.2f} h/yr, Huasco Bench {s1g['Huasco Bench']:.2f} h/yr, "
            f"Taltal Bluff {s1g['Taltal Bluff']:.2f} h/yr, and Pampa Salar {s1g['Pampa Salar']:.2f} h/yr."
        ),
        "",
        "### Independent step 2: FY2027/28 primary spectral-tracker fault hours by origination tier",
        f"1. **Harmonize five-year daylight-slot spectral irradiance residuals and parse alert episodes:** Load all {figs['spectral_residual_rows']:,} observed clear-sky daylight-slot rows (6 consecutive daylight slots per day from 14:00 to 19:00 UTC) from `spectral_irradiance_residuals_2022_2026.csv` (multiplying the {figs['spectral_mw_cm2_rows']:,} early-2022 `mW_cm2` rows by 10 to convert to `W/m^2`) and parse all {figs['spectral_alert_rows']} alert records spanning {figs['spectral_unique_episodes']} unique episodes ({figs['spectral_single_alert_episodes']} single-alert and {figs['spectral_dual_alert_episodes']} dual-alert) from `spectral_alerts_2022_2026.ndjson`.",
        f"2. **Strip the shared regional synoptic aerosol field and compute quiet own-noise floors:** Center each observatory by its 5-year median residual, subtract the slot-by-slot cross-station median to remove the shared Andean synoptic aerosol signal, and mask a half-open `[-10, +22)` observed daylight-slot window (32 consecutive daylight slots around each episode's earliest logged alert slot) to isolate {diag['n_quiet_slots']} quiet daylight slots. Computing each observatory's robust MAD noise floor reveals tight upstream reference benches (Atacama Crest {figs['step2_quiet_sigma_by_obs']['Atacama Crest']:.2f}, Copiapo Mesa {figs['step2_quiet_sigma_by_obs']['Copiapo Mesa']:.2f}, Elqui Ridge {figs['step2_quiet_sigma_by_obs']['Elqui Ridge']:.2f}, Huasco Bench {figs['step2_quiet_sigma_by_obs']['Huasco Bench']:.2f} W/m^2) against noisy high-gain downstream receivers (Pampa Salar {figs['step2_quiet_sigma_by_obs']['Pampa Salar']:.2f}, Taltal Bluff {figs['step2_quiet_sigma_by_obs']['Taltal Bluff']:.2f} W/m^2).",
        f"3. **Date physical episode origination in standardized own-noise units:** Divide each station's de-synopted residual by its quiet noise floor (`Z = U / sigma`) and scan `[-9, +10]` observed daylight slots around each episode's earliest logged alert slot for the earliest sustained departure (`|Z| >= 3.5` for 2 consecutive daylight slots, breaking exact ties by peak `|Z|`). Credit each episode's pinned `episode_duration_h` once to its single physical originating observatory per governance Section 4.2. De-synopted lag-3 daylight-slot cross-correlation between Huasco Bench and Taltal Bluff shows strong directional forward lead `r(HB_t, TB_{{t+3}}) = {diag['spectral_r_fwd']:.3f}` versus reverse `r(TB_t, HB_{{t+3}}) = {diag['spectral_r_rev']:.3f}` (asymmetry +{diag['spectral_ccf_asym_obs']:.3f}), and {diag['hb_tb_origin_hb']} of {diag['hb_tb_dual']} Huasco-Taltal dual-alert episodes originate at Huasco Bench despite {diag['hb_tb_earliest_hb']} of {diag['hb_tb_dual']} posting the earliest raw 15.0 W/m^2 alert at Huasco Bench.",
        "4. **Annualize over 5 years and scale by FY2027/28 duty ratios and tiers:** Divide 5-year attributed hours by 5, multiply by each observatory's FY2027/28 duty ratio from `radiometry_ops_schedule_FY27.xlsx` (`Spectral_Duty`), and sum into upstream (`Atacama Crest`, `Copiapo Mesa`, `Elqui Ridge`, `Huasco Bench`) and downstream (`Pampa Salar`, `Taltal Bluff`) tiers.",
        (
            f"5. Result: Projected FY2027/28 primary spectral-tracker fault exposure is **{figs['step2_upstream_golden_h']:.2f} h/yr** "
            f"for the upstream tier and **{figs['step2_downstream_golden_h']:.2f} h/yr** for the downstream tier "
            f"(network total {figs['step2_total_golden_h']:,.2f} h/yr): Huasco Bench **{s2g['Huasco Bench']:.2f} h/yr** "
            f"(band {b['s2_huasco_bench_h'][0]:.2f} to {b['s2_huasco_bench_h'][1]:.2f} h/yr), Taltal Bluff **{s2g['Taltal Bluff']:.2f} h/yr** "
            f"(band {b['s2_taltal_bluff_h'][0]:.2f} to {b['s2_taltal_bluff_h'][1]:.2f} h/yr), Atacama Crest {s2g['Atacama Crest']:.2f} h/yr, "
            f"Copiapo Mesa {s2g['Copiapo Mesa']:.2f} h/yr, Elqui Ridge {s2g['Elqui Ridge']:.2f} h/yr, and Pampa Salar {s2g['Pampa Salar']:.2f} h/yr."
        ),
        "",
        "### Independent step 3: FY2027/28 broadband pyranometer watchdog false-alarm dispatch curve",
        f"1. **Align UTC-04:00 DC power-bus telemetry and select latest hardware acceptance certificates:** Load all {figs['pyranometer_check_rows']:,} daylight watchdog checks across {figs['pyranometer_cert_units']} broadband pyranometers from `pyranometer_watchdog_hourly_2022_2026.csv`, convert the {figs['dc_power_bus_rows']:,} local Chilean Standard Time (`UTC-04:00`) rows in `station_dc_power_bus.tsv` to UTC (`+4` hours) for exact 1-to-1 join on `(observatory, slot_utc)`, and select each pyranometer's latest `effective_date` revision from `pyranometer_acceptance_certs.json` per governance Section 2.3 to obtain its active factory `fan_hold_v`.",
        f"2. **Compute per-unit voltage crossing margin and fit ventilated vs stalled residual distributions:** Form `dV = bus_voltage_v - fan_hold_v` on every check. Across `dV = 0` inside `[-0.30, +0.30] V`, mean watchdog residuals jump by +{diag['stall_step_jump_obs_wm2']:.3f} W/m^2 ({diag['s3_mean_below_30']:.2f} W/m^2 below vs {diag['s3_mean_above_30']:.2f} W/m^2 above, versus a within-unit linear voltage slope of {diag['s3_within_unit_slope']:.2f} W/m^2 per V; full joint logistic-mixture MLE confirms a sharp transition width `w = {diag['s3_mix_w_hat']:.4f} V` with log-likelihood gain +{diag['s3_mix_delta_ll']:,.1f} over sharp `dV = 0`). On ventilated checks (`dV >= 0`), fit heteroskedastic zero-mean dispersion `sigma_norm(GHI) = {figs['step3_base_sigma0']:.3f} + {figs['step3_base_sigma_g']:.5f} * GHI` W/m^2 via half-normal OLS (`|qc_residual_wm2| * sqrt(pi/2)` regressed on `GHI`); on fan-stalled checks (`dV < 0`), fit convective dome heating `mu_stall(GHI) = {figs['step3_stall_g0']:.2f} + {figs['step3_stall_g1']:.2f} * (GHI / 1000)` W/m^2 by OLS with residual SD {figs['step3_stall_sd']:.2f} W/m^2.",
        "3. **Integrate exceedance probabilities under FY2027/28 station DC bus shifts:** Read scheduled station float-voltage shifts (`+0.80 V` LiFePO4 upgrades at Atacama Crest, Copiapo Mesa, Elqui Ridge, and Pampa Salar; `-0.70 V` AGM eco step-down at Huasco Bench; `0.00 V` unchanged at Taltal Bluff) and planned annual check volume (220 checks/pyranometer/yr) from `radiometry_ops_schedule_FY27.xlsx` (`Power_Bus_Plan`). For each pyranometer and integer threshold `tau` in `{6..16} W/m^2`, shift each historical station bus reading by the station's FY2027/28 delta, classify crossing status against `fan_hold_v`, evaluate `P(|residual| >= tau | dV_27, GHI)`, and scale to 220 checks/unit/yr.",
        (
            f"4. Result: Projected FY2027/28 network false-alarm dispatches decline from **{figs['step3_fa_network_t06']:,.2f}** at 6 W/m^2 "
            f"to **{figs['step3_fa_network_t08']:,.2f}** at 8 W/m^2, **{figs['step3_fa_network_t10']:,.2f}** at 10 W/m^2, "
            f"**{figs['step3_fa_network_t15']:,.2f}** at 15 W/m^2, and **{figs['step3_fa_network_t16']:,.2f}** at 16 W/m^2. "
            f"At the 8 W/m^2 benchmark, Atacama Crest drops to **{s3g8['Atacama Crest']:.2f}** dispatches/yr "
            f"(band {b['s3_atacama_crest_fa_08'][0]:.2f} to {b['s3_atacama_crest_fa_08'][1]:.2f}), Huasco Bench surges to **{s3g8['Huasco Bench']:.2f}** "
            f"(band {b['s3_huasco_bench_fa_08'][0]:.2f} to {b['s3_huasco_bench_fa_08'][1]:.2f}), with Copiapo Mesa {s3g8['Copiapo Mesa']:.2f}, "
            f"Elqui Ridge {s3g8['Elqui Ridge']:.2f}, Pampa Salar {s3g8['Pampa Salar']:.2f}, and Taltal Bluff {s3g8['Taltal Bluff']:.2f}."
        ),
        "",
        "### Combine",
        f"1. **Evaluate total expected annual QA cost across the eleven-point grid:** Combine network enclosure drift (`D_encl = {figs['step1_total_golden_h']:,.2f} h/yr` from Independent step 1), upstream and downstream primary spectral faults (`H_up = {figs['step2_upstream_golden_h']:.2f} h/yr`, `H_down = {figs['step2_downstream_golden_h']:.2f} h/yr` from Independent step 2), and expected false-alarm dispatches (`N_FA(tau)` from Independent step 3) using the ISO-9060 miss-probability curves in `radiometry_ops_schedule_FY27.xlsx` (`Detector_Miss_Curves`) and unit rates `CLP 985,000` per dispatch, `CLP 760,000` per drift-hour, and `CLP 1,060,000` per fault-hour per governance Section 2.2.",
        f"2. **Select the cost-minimizing discrete threshold:** Total expected QA cost falls from CLP {cc['6']['total_cost_m']:,.2f} M at 6 W/m^2 to a global minimum of **CLP {figs['cost_optimal_m']:,.2f} M at 10 W/m^2** (CLP {cc['10']['cost_dispatch_m']:,.2f} M dispatches + CLP {cc['10']['cost_encl_m']:,.2f} M unflagged enclosure drift + CLP {cc['10']['cost_spec_m']:,.2f} M unflagged spectral faults), then rises to CLP {figs['cost_t11_m']:,.2f} M at 11 W/m^2, CLP {figs['cost_legacy_15_m']:,.2f} M at legacy 15 W/m^2 (net saving **CLP {figs['cost_saving_vs_legacy_m']:.2f} M/yr**, {figs['cost_saving_vs_legacy_pct']:.1f}%), and CLP {figs['cost_t16_m']:,.2f} M at 16 W/m^2. Nearest neighbors 9 W/m^2 (CLP {figs['cost_t09_m']:,.2f} M) and 11 W/m^2 (CLP {figs['cost_t11_m']:,.2f} M) trail by CLP {figs['margin_vs_t09_m']:.2f} M and CLP {figs['margin_vs_t11_m']:.2f} M respectively, selecting **10 W/m^2** cleanly.",
        "",
    ]

    # ------------------------------------------------------------------
    # Alternative Answers / Paths (up to 6 valid routes + 2 tempting wrong approaches)
    # ------------------------------------------------------------------
    lines += [
        "## Alternative Answers / Paths",
        "",
        "**Valid routes that reach the same answer (`10 W/m^2`):**",
        f"1. **Log-OLS with Duan smearing on directional enclosure polarity:** Fitting log(thermal drift) by OLS with Duan smearing gives Elqui Ridge {vr['s1_logols']['elqui_ridge_h']:.2f} h/yr and Copiapo Mesa {vr['s1_logols']['copiapo_mesa_h']:.2f} h/yr (total QA cost at 10 W/m^2 CLP {vr['s1_logols']['cost_t10_m']:,.2f} M) and selects **10 W/m^2**.",
        f"2. **Continuous gauge-pressure interaction or per-station directional Gamma GLM:** Replacing binary `sgn(dP)*du` with normalized continuous `dP*du` gives Elqui Ridge {vr['s1_contdp']['elqui_ridge_h']:.2f} h/yr and Copiapo Mesa {vr['s1_contdp']['copiapo_mesa_h']:.2f} h/yr (cost CLP {vr['s1_contdp']['cost_t10_m']:,.2f} M), while per-observatory directional slopes give {vr['s1_perobs']['elqui_ridge_h']:.2f} h/yr and {vr['s1_perobs']['copiapo_mesa_h']:.2f} h/yr (cost CLP {vr['s1_perobs']['cost_t10_m']:,.2f} M); both select **10 W/m^2**.",
        f"3. **Leave-one-out median synoptic stripping (`LOO-Med/MAD`) on spectral residuals:** Subtracting the median of the other five observatories gives Huasco Bench {vr['s2_loo']['huasco_bench_h']:.2f} h/yr and Taltal Bluff {vr['s2_loo']['taltal_bluff_h']:.2f} h/yr (cost CLP {vr['s2_loo']['cost_t10_m']:,.2f} M) and selects **10 W/m^2**.",
        f"4. **Trimmed-mean/IQR (`|Z| >= 3.2`) or Huber/trimmed-SD (`|Z| >= 3.8`) spectral onset estimators:** Trimmed-mean/IQR gives Huasco Bench {vr['s2_trimmed']['huasco_bench_h']:.2f} h/yr and Taltal Bluff {vr['s2_trimmed']['taltal_bluff_h']:.2f} h/yr (cost CLP {vr['s2_trimmed']['cost_t10_m']:,.2f} M), while Huber/trimmed-SD gives {vr['s2_huber']['huasco_bench_h']:.2f} h/yr and {vr['s2_huber']['taltal_bluff_h']:.2f} h/yr (cost CLP {vr['s2_huber']['cost_t10_m']:,.2f} M); both select **10 W/m^2**.",
        f"5. **Smooth-transition fan-dropout curve (`w = 0.030 V`) or buffered GHI-octile empirical residual pooling:** Fitting with a 0.06 V margin exclusion buffer around `dV = 0` and evaluating with a `w = 0.030 V` logistic transition gives Atacama Crest {vr['s3_smooth']['atacama_crest_08']:.2f} and Huasco Bench {vr['s3_smooth']['huasco_bench_08']:.2f} dispatches at 8 W/m^2 (cost CLP {vr['s3_smooth']['cost_t10_m']:,.2f} M), while nonparametric 8-octile empirical residual pooling using a 0.05 V exclusion buffer (`dV >= 0.05 V` vs `dV < -0.05 V`) with sharp crossing projection gives {vr['s3_empirical']['atacama_crest_08']:.2f} and {vr['s3_empirical']['huasco_bench_08']:.2f} (cost CLP {vr['s3_empirical']['cost_t10_m']:,.2f} M); both select **10 W/m^2**.",
        f"6. **Heteroskedastic Gaussian MLE, Huber stall fit, and full joint logistic-mixture MLE on pyranometers:** Fitting baseline dispersion by exact Gaussian MLE and stalled convective offset by Huber-weighted regression with a 0.05 V buffer and `w = 0.025 V` logistic transition gives Atacama Crest {vr['s3_gauss_mle']['atacama_crest_08']:.2f} and Huasco Bench {vr['s3_gauss_mle']['huasco_bench_08']:.2f} at 8 W/m^2 (cost CLP {vr['s3_gauss_mle']['cost_t10_m']:,.2f} M); full joint logistic-mixture MLE across all 39,600 checks (`w = {diag['s3_mix_w_hat']:.4f} V`) gives {vr['s3_joint_mix']['atacama_crest_08']:.2f} and {vr['s3_joint_mix']['huasco_bench_08']:.2f} (cost CLP {vr['s3_joint_mix']['cost_t10_m']:,.2f} M); and unbuffered exact Gaussian MLE (`dV >= 0` sharp split) gives {vr['s3_unbuf_mle']['atacama_crest_08']:.2f} and {vr['s3_unbuf_mle']['huasco_bench_08']:.2f} (cost CLP {vr['s3_unbuf_mle']['cost_t10_m']:,.2f} M). Every valid specification holds **10 W/m^2** (clearance at least CLP {figs['min_variant_margin_t11_m']:.2f} M across buffered and mixture variants, and at least CLP 32.99 M including unbuffered empirical pooling).",
        "",
        "**Tempting wrong approaches:**",
        (
            f"1. **In-file standard modeling without cross-archive physical links (signed-plus-unsigned enclosure GLM, earliest NDJSON alert timestamp, and OLS linear-probability model of `I(|r| >= tau)` on `V_bus`, `V_bus^2`, `GHI`, and pyranometer fixed effects clipped to `[0, 1]` without `fan_hold_v`):** "
            f"Produces Elqui Ridge {wr['rigorous']['elqui_ridge_h']:.2f} h/yr and Copiapo Mesa {wr['rigorous']['copiapo_mesa_h']:.2f} h/yr, "
            f"Huasco Bench {wr['rigorous']['huasco_bench_h']:.2f} h/yr and Taltal Bluff {wr['rigorous']['taltal_bluff_h']:.2f} h/yr, and "
            f"Atacama Crest {wr['rigorous']['atacama_crest_08']:.2f} vs Huasco Bench {wr['rigorous']['huasco_bench_08']:.2f} dispatches at 8 W/m^2 "
            f"({figs['step3_fa_network_t10_rigorous']:,.2f} network dispatches at 10 W/m^2), falsely selecting **{wr['rigorous']['call']}** "
            f"(projected cost CLP {wr['rigorous']['cost_selected_m']:,.2f} M). Ruled out by `AURC_Watchdog_Governance_FY26_27.pdf` Section 5.1 "
            f"requiring empirical consistency across the complete 2022-2026 operational archives and by three direct data checks: the observed "
            f"+{diag['polarity_contrast_obs']:.3f} stressed-vs-relieved log-drift polarity contrast (0.000 structural, +{diag['polarity_contrast_unsigned_emp']:.3f} empirical unsigned; log R^2 {figs['step1_hur_log_r2']:.3f} vs {figs['step1_gold_log_r2']:.3f}), "
            f"the de-synopted Huasco-to-Taltal lag-3 slot lead `r = {diag['spectral_r_fwd']:.3f}` vs `{diag['spectral_r_rev']:.3f}` (asymmetry +{diag['spectral_ccf_asym_obs']:.3f}; {diag['hb_tb_origin_hb']} of {diag['hb_tb_dual']} dual-alert episodes originated at Huasco Bench vs {diag['hb_tb_earliest_hb']} of {diag['hb_tb_dual']} earliest-alert), "
            f"and the +{diag['stall_step_jump_obs_wm2']:.3f} W/m^2 residual step jump across `dV = 0` inside `[-0.30, +0.30] V` ({diag['s3_mean_below_30']:.2f} vs {diag['s3_mean_above_30']:.2f} W/m^2; joint mixture log-likelihood gain +{diag['s3_mix_delta_ll']:,.1f})."
        ),
        (
            f"2. **Heuristic single-cutoff and historical-baseline projections (`|du| >= 12%` subset GLM, non-desynopted `[-8, +8)` daylight-slot first-crossing scan at `|R0| >= 12.0 W/m^2`, global 12.50 V bus cutoff ignoring unit `fan_hold_v`, or carrying historical exceedance counts forward):** "
            f"Produces Elqui Ridge {wr['cutoff']['elqui_ridge_h']:.2f} h/yr, Huasco Bench {wr['cutoff']['huasco_bench_h']:.2f} h/yr, and "
            f"Atacama Crest {wr['cutoff']['atacama_crest_08']:.2f} vs Huasco Bench {wr['cutoff']['huasco_bench_08']:.2f} dispatches at 8 W/m^2 "
            f"(direct historical baseline: Atacama Crest {wr['direct']['atacama_crest_08']:.2f}, Huasco Bench {wr['direct']['huasco_bench_08']:.2f}), "
            f"likewise recommending **{wr['cutoff']['call']}** (CLP {wr['cutoff']['cost_selected_m']:,.2f} M). Ruled out by governance Section 2.3 and Section 5.1 "
            f"(latest effective-date unit certifications and full-archive consistency; direct and single-cutoff routes contradict all three empirical archive checks above)."
        ),
        "",
    ]

    return "\n".join(lines)


def main():
    figs = json.load(open(WD.FIGURES_JSON, encoding="utf-8"))
    md = build_submission(figs)
    assert "\u2014" not in md, "Em dash found in submission.md!"
    with open(WD.SUBMISSION_MD, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"Wrote {WD.SUBMISSION_MD} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
