#!/usr/bin/env python3
"""task33/generator/writeup.py: Emit task33/submission.md purely from generator/figures.json
in exact 2026-12-07 paste order:
  - ## Tags
  - ## Final Recommendation (zero figures/counts in call sentence; single-step deciding figures only; zero Combine figures)
  - ## Supplementary Questions (grouped by the 3 golden files; all 7 observatories across all 3 independent steps + totals)
  - ## Step-by-Step (Independent step 1..3 + Combine; zero cross-step citations inside Independent steps)
  - ## Alternative Answers / Paths (6 valid routes + 2 tempting wrong approaches)

Zero markdown tables, zero em/en dashes, zero banned filler words.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

GF = WD.GOLDEN_FILES
OBS = WD.OBSERVATORIES


def _band(b):
    return f"{b[0]:.2f} h to {b[1]:.2f} h"


def _vmap(fig, step_name):
    return {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == step_name}


def _call_str(c):
    return ", ".join(c) if c else "none suspended"


def _build_stump_block(fig, run1_text):
    """Emit ## How is each model stumped? strictly from figures.json + verified verbatim quotes in runs/run1.md."""
    g1, g2, g3 = fig["step1_golden"], fig["step2_golden"], fig["step3_golden"]
    b1, b2, b3 = fig["step1_bands"], fig["step2_bands"], fig["step3_bands"]
    rt = fig["routes"]
    fal = fig["falsification"]
    am = fig["archive_meta"]
    d2 = fig["step2_diag"]
    d3 = fig["step3_diag"]
    mc = fig["model_constants"]
    v2 = _vmap(fig, "step2")
    otab = {r["observatory"]: r for r in fig["observatory_table"]}

    f2 = fal["F2_stress_relief_log_contrast"]
    f3 = fal["F3_desynopted_ccf_asym_ht"]
    d2_er = d2["by_observatory"]["Elqui Ridge"]
    d2_cm = d2["by_observatory"]["Copiapo Mesa"]
    d3_hb = d3["by_observatory"]["Huasco Bench"]
    d3_tb = d3["by_observatory"]["Taltal Bluff"]

    quotes = [
        "manifold_barometry_weekly.csv: 66,185 raw rows, mixed kPa/hPa (50,292/15,893), not a Section 4 covariate.",
        "Pressures were left unused; if read, hPa would be divided by 10 to kPa per Section 2.2.",
        "observatory intercepts beat enclosure intercepts in every fold, pooled log-RMSE 0.628804087 vs 0.647650040",
        "purge term comparison under identical enclosure-FE design favored symmetric |P| (train log-RMSE 0.6119/held-2026 0.6356) over quadratic P\u00b2 (0.6144/0.6380)",
        "spectral_residuals_hourly.csv: 77,443 raw telemetry rows, retained for spot checks but not needed for Section 5 math.",
        "Residual telemetry was not used to override Section 5's fixed episode durations/identifiers.",
        "Origin rule: row with dominant absolute peak residual; source faults cluster around 25-60 W/m\u00b2 while co-logged secondary rows cluster around 17-22 W/m\u00b2",
        "EP0103 is the only multi-row episode where onset order conflicts (Taltal onset 3480 vs Huasco 3479)",
        "Spectral attribution reconciles exactly to bulletin raw h/yr for pure-source stations Pampa, Taltal, Vallenar",
    ]
    for q in quotes:
        assert q in run1_text, f"Verbatim Response 1 quote not found in runs/run1.md: {q!r}"

    return [
        "## How is each model stumped?",
        "",
        "### Independent step 2: 2027/28 ventilated pyrheliometer enclosure thermal-drift hours by observatory",
        "",
        (
            f"**Where it fails:** Response 1 missed all seven observatories on this step (0 of 7 inside their "
            f"admissible bands), projecting Elqui Ridge at 91.25 h against the golden {g2['Elqui Ridge']:.2f} h "
            f"(band {_band(b2['Elqui Ridge'])}), Copiapo Mesa at 202.42 h against {g2['Copiapo Mesa']:.2f} h "
            f"(band {_band(b2['Copiapo Mesa'])}), Atacama Crest at 154.53 h against {g2['Atacama Crest']:.2f} h "
            f"(band {_band(b2['Atacama Crest'])}), Huasco Bench at 68.65 h against {g2['Huasco Bench']:.2f} h "
            f"(band {_band(b2['Huasco Bench'])}), Pampa Salar at 121.27 h against {g2['Pampa Salar']:.2f} h "
            f"(band {_band(b2['Pampa Salar'])}), Taltal Bluff at 144.84 h against {g2['Taltal Bluff']:.2f} h "
            f"(band {_band(b2['Taltal Bluff'])}), and Vallenar Basin at 94.25 h against {g2['Vallenar Basin']:.2f} h "
            f"(band {_band(b2['Vallenar Basin'])}). Response 1 explicitly excluded the weekly barometry archive, "
            f"stating \"{quotes[0]}\" and \"{quotes[1]}\" Instead, it fit a pooled unsigned lognormal regression "
            f"with global Duan smearing (1.216) on enclosure_drift_quarterly.csv alone (log R^2 = 0.6989), "
            f"self-confirming the omission through five-fold cross-validation inside the drift table where "
            f"\"{quotes[2]}\" and \"{quotes[3]}\". Omitting the opposite-signed purge interaction both inverted "
            f"positively pressurized Elqui Ridge against relieved Copiapo Mesa and left severe residual dispersion "
            f"(sigma = 0.628) that caused global smearing to understate high-shift sites."
        ),
        "",
        (
            f"**Why it's fair:** All required evidence sits openly across every observatory in the shipped archive, "
            f"not in one planted row. Section 2.2 of AURCC_Accreditation_Terms_FY26_27.pdf explicitly instructs "
            f"conforming mixed pressure units to kilopascals prior to estimation, and Section 6.1 requires every "
            f"subsystem estimator to remain empirically consistent with the complete 2022 to 2026 observational "
            f"archives. Joining manifold_barometry_weekly.csv ({am['baro_unique_rows']:,} conformed weekly rows "
            f"across all {d2['total_enclosures']} enclosures, {mc['n_enc_hist']} per observatory over "
            f"{mc['n_weeks']} weeks) to enclosure_drift_quarterly.csv ({am['drift_unique_rows']:,} conformed rows) "
            f"and purge_operating_roster.csv ({am['manifest_rows']} active enclosures, {mc['n_enc_active']} per "
            f"site) on enclosure_id shows that every enclosure maintains a constant physical gauge-pressure polarity "
            f"averaging {d2['mean_abs_dp_network_kpa']:.2f} kPa in magnitude, split {d2['hist_pos_per_obs']} "
            f"positive and {d2['hist_neg_per_obs']} negative per observatory historically, while the 2027/28 roster "
            f"shifts Elqui Ridge to {d2_er['active_pos_enc']} positive and {d2_er['active_neg_enc']} negative under "
            f"a +{d2_er['planned_purge_shift_pct']:.1f}% purge adjustment and Copiapo Mesa to "
            f"{d2_cm['active_pos_enc']} positive and {d2_cm['active_neg_enc']} negative under a "
            f"+{d2_cm['planned_purge_shift_pct']:.1f}% adjustment. On the closed 2025 to 2026 historical archive, "
            f"stressed versus relieved enclosure-quarters show a log mean-drift contrast of {f2['obs']:+.3f} "
            f"(golden {f2['golden']:+.3f}), decisively refuting any model without the directional interaction "
            f"(theoretical contrast {f2['unsigned_glm']:.3f})."
        ),
        "",
        (
            f"**Why it takes reasoning:** Even once an analyst knows that positively and negatively pressurized "
            f"enclosures respond with opposite signs to purge-flow shifts, naive one-step repairs still fail. "
            f"Because station barometric pressure spans a {d2['baro_span_kpa']:.2f} kPa Andean elevation "
            f"gradient from {d2['baro_min_kpa']:.2f} kPa at Atacama Crest to "
            f"{d2['baro_max_kpa']:.2f} kPa at Taltal Bluff, splitting enclosures on raw supply pressure "
            f"above the median is confounded by altitude and still files Elqui Ridge at "
            f"{rt['ofs_S2']['s2']['Elqui Ridge']:.2f} h and Copiapo Mesa at "
            f"{rt['ofs_S2']['s2']['Copiapo Mesa']:.2f} h (missing the call and 0 of 7 sites). Likewise, checking "
            f"pooled signed purge slopes without barometric polarity cancels to t = {d2['pooled_signed_t']:+.2f} "
            f"while the symmetric unsigned term still produces R^2 = {d2['unsigned_r2']:.3f}, masking the "
            f"misspecification. Getting the step right requires harmonizing {am['baro_hpa_rows']:,} hPa SCADA rows "
            f"to kPa, subtracting local barometric pressure per enclosure across {mc['n_weeks']} weeks to uncover "
            f"shuffled polarity, fitting a multiplicative model (log-link Gamma GLM or Log-OLS with Duan smearing, "
            f"which lands Elqui Ridge {v2['log_ols_duan_smearing']['Elqui Ridge']:.2f} h and Copiapo Mesa "
            f"{v2['log_ols_duan_smearing']['Copiapo Mesa']:.2f} h) containing both unsigned and directional "
            f"gauge-pressure purge interactions alongside temperature ({d2['beta_temp']:.4f}), dust "
            f"({d2['beta_dust']:.4f}), and age ({d2['beta_age']:.4f}), and projecting all {mc['n_enc_active']} "
            f"active aged enclosures across four climatological quarters."
        ),
        "",
        "### Independent step 3: 2027/28 primary spectral-tracker fault hours by observatory",
        "",
        (
            f"**Where it fails:** Response 1 missed all seven observatories on this step (0 of 7 inside their "
            f"admissible bands), filing Huasco Bench at 64.48 h against the golden {g3['Huasco Bench']:.2f} h "
            f"(band {_band(b3['Huasco Bench'])}), Taltal Bluff at 252.78 h against {g3['Taltal Bluff']:.2f} h "
            f"(band {_band(b3['Taltal Bluff'])}), Atacama Crest at 197.76 h against {g3['Atacama Crest']:.2f} h "
            f"(band {_band(b3['Atacama Crest'])}), Copiapo Mesa at 70.56 h against {g3['Copiapo Mesa']:.2f} h "
            f"(band {_band(b3['Copiapo Mesa'])}), Elqui Ridge at 67.73 h against {g3['Elqui Ridge']:.2f} h "
            f"(band {_band(b3['Elqui Ridge'])}), Pampa Salar at 156.95 h against {g3['Pampa Salar']:.2f} h "
            f"(band {_band(b3['Pampa Salar'])}), and Vallenar Basin at 190.87 h against {g3['Vallenar Basin']:.2f} h "
            f"(band {_band(b3['Vallenar Basin'])}). Response 1 explicitly set aside the continuous hourly residual "
            f"archive, stating \"{quotes[4]}\" and \"{quotes[5]}\" Instead, it attributed all "
            f"{am['episodes_unique']} episodes strictly inside spectral_alert_events.csv using "
            f"\"{quotes[6]}\" and confirmed its rule because \"{quotes[7]}\" and \"{quotes[8]}\"."
        ),
        "",
        (
            f"**Why it's fair:** Section 5.2 of AURCC_Accreditation_Terms_FY26_27.pdf specifies that every logged "
            f"episode in spectral_alert_events.csv (whether recorded at one observatory or across multiple "
            f"observatories) carries one fixed duration attributed strictly once to the observatory where that "
            f"fault physically originated, and Section 6.1 requires empirical consistency with the complete 2022 to "
            f"2026 archives. Using spectral_residuals_hourly.csv never overrides episode durations; comparing the "
            f"{am['residuals_unique_rows']:,} conformed daylight hourly residuals ({mc['n_hours_s3']:,} hours per "
            f"observatory across all seven sites) against the {am['alerts_unique_rows']} conformed alert rows "
            f"reveals that a shared regional Andean synoptic aerosol field inflates raw standard deviations to "
            f"{d3_hb['raw_sd_wm2']:.2f} W/m^2 at Huasco Bench and {d3_tb['raw_sd_wm2']:.2f} W/m^2 at Taltal Bluff, "
            f"whereas quiet-period idiosyncratic noise floors after synoptic stripping differ nearly fourfold "
            f"(Huasco Bench {d3_hb['quiet_mad_sd_wm2']:.2f} W/m^2 versus Taltal Bluff "
            f"{d3_tb['quiet_mad_sd_wm2']:.2f} W/m^2). Once de-synopted, Huasco Bench leads Taltal Bluff by "
            f"{f3['same_sign_own_norm_lead_h']:+.2f} h on same-sign dual alerts even though Taltal Bluff crosses "
            f"the uniform {mc['alert_thresh_wm2']:.1f} W/m^2 alarm threshold earlier "
            f"({f3['same_sign_alert_lead_h']:+.2f} h), and the closed-archive lag-3 cross-correlation asymmetry is "
            f"{f3['obs']:+.3f} (golden {f3['golden']:+.3f} at fitted transfer gain "
            f"{f3['transfer_gain_ghat']:.3f}) against {f3['earliest_peak_rival']:+.3f} under Response 1's "
            f"peak-residual attribution."
        ),
        "",
        (
            f"**Why it takes reasoning:** Knowing that high-gain downstream receivers alarm earlier and peak higher "
            f"than quiet upstream origins does not yield the answer through a one-step swap. Blindly reassigning "
            f"every multi-alert episode to the smaller-peak observatory still misses 6 of 7 observatories (Huasco "
            f"Bench {rt['ofs_S3']['s3']['Huasco Bench']:.2f} h, Taltal Bluff "
            f"{rt['ofs_S3']['s3']['Taltal Bluff']:.2f} h) and misses the suspension call "
            f"({rt['ofs_S3']['n_suspended']} suspended; Huasco Bench falls to "
            f"{rt['ofs_S3']['total']['Huasco Bench']:.2f} h), because many upstream cascades stay below "
            f"{mc['alert_thresh_wm2']:.1f} W/m^2 at the origin and log only a single downstream alert while genuine "
            f"reverse co-occurring faults truly originate at downstream sites. Similarly, applying a uniform raw "
            f"residual cutoff such as 12 W/m^2 without stripping shared synoptic variation and standardizing by "
            f"each site's quiet noise floor files Huasco Bench at {rt['cutoff']['s3']['Huasco Bench']:.2f} h and "
            f"Taltal Bluff at {rt['cutoff']['s3']['Taltal Bluff']:.2f} h. Solving the step requires stripping the "
            f"cross-observatory synoptic aerosol field at every daylight hour, computing each observatory's "
            f"episode-masked quiet noise floor (masking -{mc['quiet_mask_lo']} to +{mc['quiet_mask_hi']} hours "
            f"around alerts), standardizing all seven residual series to own-norm z-scores, dating the earliest "
            f"sustained own-norm departure (|z| >= {mc['z_crit_median_mad']:.1f} for two consecutive hours inside "
            f"the -{mc['onset_win_lo']} to +{mc['onset_win_hi']} hour window) across all {am['episodes_unique']} "
            f"single-alert and dual-alert episodes, and scaling five-year annual averages by the 2027/28 duty "
            f"ratios (Huasco Bench {d3_hb['duty_2027']:.2f}, Taltal Bluff {d3_tb['duty_2027']:.2f})."
        ),
        "",
        (
            f"Step independence is demonstrated directly by Response 1: Response 1 fully solved Independent step 1: "
            f"2027/28 broadband pyranometer out-of-tolerance daylight hours by observatory (7 of 7 observatories "
            f"in-band via a continuous-time 2-state Markov-Modulated Poisson Process MLE, filing Pampa Salar at "
            f"303.65 h versus golden {g1['Pampa Salar']:.2f} h, band {_band(b1['Pampa Salar'])}; Vallenar Basin at "
            f"94.25 h versus golden {g1['Vallenar Basin']:.2f} h, band {_band(b1['Vallenar Basin'])}; and Atacama "
            f"Crest at 266.48 h versus golden {g1['Atacama Crest']:.2f} h), yet still failed Independent step 2 (0 "
            f"of 7) and Independent step 3 (0 of 7) on distinct analytical errors and missed the overall "
            f"certification recommendation, suspending 3 observatories (Atacama Crest 618.77 h, Pampa Salar 581.87 h, "
            f"Taltal Bluff 536.42 h) and certifying 4 (Copiapo Mesa 391.39 h, Vallenar Basin 379.37 h, Elqui Ridge "
            f"294.09 h, Huasco Bench 253.36 h) against the golden 4 suspended (Atacama Crest "
            f"{otab['Atacama Crest']['total_oot_h']:.2f} h, Pampa Salar {otab['Pampa Salar']['total_oot_h']:.2f} h, "
            f"Elqui Ridge {otab['Elqui Ridge']['total_oot_h']:.2f} h, Huasco Bench "
            f"{otab['Huasco Bench']['total_oot_h']:.2f} h) and 3 certified (Vallenar Basin "
            f"{otab['Vallenar Basin']['total_oot_h']:.2f} h, Taltal Bluff {otab['Taltal Bluff']['total_oot_h']:.2f} "
            f"h, Copiapo Mesa {otab['Copiapo Mesa']['total_oot_h']:.2f} h) relative to the {fig['ceiling_h']:.1f} h "
            f"ceiling."
        ),
        "",
    ]


def build_submission(fig, run1_text=None):
    g1, g2, g3 = fig["step1_golden"], fig["step2_golden"], fig["step3_golden"]
    b1, b2, b3 = fig["step1_bands"], fig["step2_bands"], fig["step3_bands"]
    rt = fig["routes"]
    fal = fig["falsification"]
    am = fig["archive_meta"]
    d1 = fig["step1_diag"]
    d2 = fig["step2_diag"]
    d3 = fig["step3_diag"]
    mc = fig["model_constants"]
    v1 = _vmap(fig, "step1")
    v2 = _vmap(fig, "step2")
    v3 = _vmap(fig, "step3")
    otab = fig["observatory_table"]

    susp_ordered = [r["observatory"] for r in otab if r["certification_status"] == "SUSPEND"]
    cert_ordered = [r["observatory"] for r in otab if r["certification_status"] == "CERTIFY"]
    susp_phrase = ", ".join(susp_ordered[:-1]) + ", and " + susp_ordered[-1]
    cert_phrase = ", ".join(cert_ordered[:-1]) + ", and " + cert_ordered[-1]

    f1 = fal["F1_log_gap_ratio_contrast"]
    f2 = fal["F2_stress_relief_log_contrast"]
    f3 = fal["F3_desynopted_ccf_asym_ht"]
    rms = fal["composite_rms"]
    rat = fal["composite_rms_ratios"]

    supp_item1 = [
        "1. Expected 2027/28 broadband pyranometer out-of-tolerance daylight hours per year by observatory:",
    ]
    supp_item2 = [
        "2. Expected 2027/28 ventilated pyrheliometer enclosure thermal-drift out-of-tolerance hours per year by observatory:",
    ]
    supp_item3 = [
        "3. Expected 2027/28 primary spectral-tracker fault hours per year originating at each observatory:",
    ]
    for idx_o, o in enumerate(OBS):
        ltr = chr(ord("a") + idx_o)
        supp_item1.append(f"{ltr}. {o}: {g1[o]:.2f} h (admissible band {_band(b1[o])})")
        supp_item2.append(f"{ltr}. {o}: {g2[o]:.2f} h (admissible band {_band(b2[o])})")
        supp_item3.append(f"{ltr}. {o}: {g3[o]:.2f} h (admissible band {_band(b3[o])})")

    supp_item4 = [
        f"4. Combined 2027/28 annual out-of-tolerance hours, margin versus the {fig['ceiling_h']:.1f} h suspension ceiling, and Class-A certification status by observatory (sorted descending):",
    ]
    for idx_r, row in enumerate(otab):
        ltr = chr(ord("a") + idx_r)
        supp_item4.append(
            f"{ltr}. {row['observatory']}: {row['total_oot_h']:.2f} h "
            f"(margin {row['margin_vs_420_h']:+.2f} h; status {row['certification_status']})"
        )

    combine_parts = []
    for row in otab:
        combine_parts.append(
            f"{row['observatory']} {row['total_oot_h']:.2f} h "
            f"({row['margin_vs_420_h']:+.2f} h, {row['certification_status']})"
        )
    combine_str = ", ".join(combine_parts[:-1]) + ", and " + combine_parts[-1]

    thinnest_row = min(otab, key=lambda r: abs(r["margin_vs_420_h"]))
    min_ms_row = min(otab, key=lambda r: r["margin_to_spread_ratio"])
    min_pert_margin = min(p["min_margin_h"] for p in fig["perturbations"])

    d1_ps = d1["Pampa Salar"]
    d1_vb = d1["Vallenar Basin"]
    d2_er = d2["by_observatory"]["Elqui Ridge"]
    d2_cm = d2["by_observatory"]["Copiapo Mesa"]
    d3_hb = d3["by_observatory"]["Huasco Bench"]
    d3_tb = d3["by_observatory"]["Taltal Bluff"]

    stump_lines = _build_stump_block(fig, run1_text) if run1_text else []

    lines = [
        "## Tags",
        "",
        "Domain: Physical & Environmental Sciences",
        "Subdomain: Sensor Calibration & Measurement Uncertainty",
        "Analysis type: Data Quality, Monitoring & Alerting",
        "",
        "## Final Recommendation",
        "",
        (
            f"Suspend Class-A certification for four AURCC solar radiometry observatories "
            f"({susp_phrase}) for the upcoming observing season under the consortium accreditation terms and "
            f"retain active Class-A certification for three observatories ({cert_phrase}), rejecting the "
            f"standard-pipeline determination that suspends Atacama Crest, Copiapo Mesa, Taltal Bluff, and "
            f"Vallenar Basin while certifying Elqui Ridge, Huasco Bench, and Pampa Salar. "
            f"Continuous-time broadband pyranometer availability separates Pampa Salar (fault-suppressed check "
            f"arrivals) at {g1['Pampa Salar']:.2f} h from Vallenar Basin (fault-accelerated check arrivals) at "
            f"{g1['Vallenar Basin']:.2f} h. "
            f"Manifold-pressure-conditioned ventilated pyrheliometer enclosure thermal drift separates "
            f"positively pressurized Elqui Ridge at {g2['Elqui Ridge']:.2f} h from relieved Copiapo Mesa at "
            f"{g2['Copiapo Mesa']:.2f} h. "
            f"De-synopted own-norm primary spectral-tracker fault attribution separates quiet upstream "
            f"Huasco Bench at {g3['Huasco Bench']:.2f} h from high-gain downstream Taltal Bluff at "
            f"{g3['Taltal Bluff']:.2f} h."
        ),
        "",
        *stump_lines,
        "## Supplementary Questions",
        "",
        f"### {GF['csv']}",
        "Seven-row accreditation registry export sorted descending by combined annual out-of-tolerance hours, listing observatory, region, elevation, three subsystem expectations, total hours, margin against 420.0 h, and certification status.",
        "",
        *supp_item1,
        "",
        *supp_item2,
        "",
        *supp_item3,
        "",
        *supp_item4,
        "",
        f"### {GF['xlsx']}",
        "Five-sheet metrology verification workbook opening on Accreditation_Summary with live cross-sheet sum, margin, status, and count formulas backed by Pyranometer_Occupancy, Enclosure_Thermal_Drift, Spectral_Tracker_Faults, and Archive_Diagnostics.",
        "",
        f"### {GF['pptx']}",
        "Six-slide auditor briefing opening on Slide 1 with the suspension call and site-level burden chart, followed by subsystem decomposition, empirical findings for each instrument stream, and the verification summary table.",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: 2027/28 broadband pyranometer out-of-tolerance daylight hours by observatory",
        (
            f"1. Conform pyranometer_check_events.csv per AURCC-ACC-2627 Section 2.2 by normalizing mixed "
            f"ISO-8601 and DD-MM-YYYY dates and removing {am['pyranometer_dup_rows']:,} exact upload-retry "
            f"duplicates on check_id from {am['pyranometer_raw_rows']:,} raw records, recovering "
            f"{am['pyranometer_unique_rows']:,} unique timestamped verification checks across all seven "
            f"observatories ordered by cumulative daylight operating hour, paired with scheduled annual "
            f"daylight hours from solar_observing_calendar.csv (Pampa Salar {d1_ps['H_2027']:.1f} h, "
            f"Vallenar Basin {d1_vb['H_2027']:.1f} h)."
        ),
        (
            f"2. Test whether verification check arrivals are independent of latent calibration status by "
            f"comparing mean inter-check gaps immediately preceding OUT_OF_TOLERANCE checks versus "
            f"IN_TOLERANCE checks. At Pampa Salar, inter-check gaps lengthen during faulted spells "
            f"({d1_ps['mean_dt_after_oot_h']:.3f} h vs {d1_ps['mean_dt_after_ok_h']:.3f} h, log gap ratio "
            f"{d1_ps['log_gap_ratio']:+.3f}, fault-suppressed check arrivals), whereas at Vallenar Basin gaps "
            f"compress sharply during faults ({d1_vb['mean_dt_after_oot_h']:.3f} h vs "
            f"{d1_vb['mean_dt_after_ok_h']:.3f} h, log gap ratio {d1_vb['log_gap_ratio']:+.3f}, "
            f"fault-accelerated check arrivals), yielding closed-archive contrast F1 = {f1['obs']:+.3f} and "
            f"proving bidirectional state-dependent observation intensity."
        ),
        (
            f"3. Fit a 4-parameter continuous-time 2-state Markov-Modulated Poisson Process (MMPP) by maximum "
            f"likelihood on each observatory's full 5-year joint inter-check gaps and outcomes using Palm "
            f"initial-state weighting p_init(s) = (pi_s * mu_s) / (pi_0 * mu_0 + pi_1 * mu_1), recovering "
            f"latent occupancy pi_1 = lam01 / (lam01 + lam10) and observation-intensity ratios (Pampa Salar "
            f"pi_1 = {d1_ps['pi1_pct']:.3f}%, mu1/mu0 = {d1_ps['mu1_over_mu0']:.3f}; Vallenar Basin "
            f"pi_1 = {d1_vb['pi1_pct']:.3f}%, mu1/mu0 = {d1_vb['mu1_over_mu0']:.3f}), then multiply by "
            f"scheduled 2027/28 daylight hours per AURCC-ACC-2627 Section 3.1. Raw check-fail shares (reflex) "
            f"file Pampa Salar {rt['reflex']['s1']['Pampa Salar']:.2f} h and Vallenar Basin "
            f"{rt['reflex']['s1']['Vallenar Basin']:.2f} h, midpoint duration weighting files Pampa Salar "
            f"{rt['ofs_S1']['s1']['Pampa Salar']:.2f} h and Vallenar Basin "
            f"{rt['ofs_S1']['s1']['Vallenar Basin']:.2f} h, and a non-informative 2-state CTMC MLE (rigorous) "
            f"files Pampa Salar {rt['rigorous']['s1']['Pampa Salar']:.2f} h and Vallenar Basin "
            f"{rt['rigorous']['s1']['Vallenar Basin']:.2f} h; all three predict {f1['raw_locf_ctmc']:.3f} on "
            f"F1 against observed {f1['obs']:+.3f} (MMPP predicts {f1['golden']:+.3f})."
        ),
        (
            f"4. Result: Expected 2027/28 broadband pyranometer out-of-tolerance hours are Atacama Crest "
            f"{g1['Atacama Crest']:.2f} h (band {_band(b1['Atacama Crest'])}), Copiapo Mesa "
            f"{g1['Copiapo Mesa']:.2f} h ({_band(b1['Copiapo Mesa'])}), Elqui Ridge {g1['Elqui Ridge']:.2f} h "
            f"({_band(b1['Elqui Ridge'])}), Huasco Bench {g1['Huasco Bench']:.2f} h "
            f"({_band(b1['Huasco Bench'])}), Pampa Salar {g1['Pampa Salar']:.2f} h "
            f"({_band(b1['Pampa Salar'])}), Taltal Bluff {g1['Taltal Bluff']:.2f} h "
            f"({_band(b1['Taltal Bluff'])}), and Vallenar Basin {g1['Vallenar Basin']:.2f} h "
            f"({_band(b1['Vallenar Basin'])})."
        ),
        "",
        "### Independent step 2: 2027/28 ventilated pyrheliometer enclosure thermal-drift hours by observatory",
        (
            f"1. Conform enclosure_drift_quarterly.csv and manifold_barometry_weekly.csv per AURCC-ACC-2627 "
            f"Section 2.2, removing {am['drift_dup_rows']:,} duplicate drift rows to recover "
            f"{am['drift_unique_rows']:,} unique enclosure-quarters across {d2['total_enclosures']} enclosures "
            f"({d2['hist_enc_per_obs']} per observatory across 2022 to 2026, preserving continuity on "
            f"enclosure_id across optical mount replacements logged in instrument_mount_history.csv), "
            f"removing {am['baro_dup_rows']:,} duplicate SCADA rows to recover {am['baro_unique_rows']:,} "
            f"weekly pressure rows across {mc['n_weeks']} Mondays, converting {am['baro_hpa_rows']:,} hPa "
            f"readings to kPa by dividing by {mc['hpa_per_kpa']:.0f}, and loading the {am['manifest_rows']} "
            f"unique active enclosures ({mc['n_enc_active']} per observatory) from purge_operating_roster.csv."
        ),
        (
            f"2. Subtract local station barometric pressure from manifold supply pressure per enclosure across "
            f"all {mc['n_weeks']} weeks to remove the {d2['baro_span_kpa']:.2f} kPa Andean elevation gradient "
            f"(deduped archive station means from {d2['baro_min_kpa']:.2f} kPa at {d2['baro_min_obs']} to "
            f"{d2['baro_max_kpa']:.2f} kPa at {d2['baro_max_obs']}). Every enclosure maintains one constant "
            f"physical gauge-pressure polarity (mean |dP| = {d2['mean_abs_dp_network_kpa']:.2f} kPa), "
            f"splitting exactly {d2['hist_pos_per_obs']} positive and {d2['hist_neg_per_obs']} negative per "
            f"observatory historically so pooled signed purge shifts cancel near zero (pooled signed t = "
            f"{d2['pooled_signed_t']:+.2f}) while symmetric unsigned |purge_flow_shift_pct| and climate "
            f"covariates yield R^2 = {d2['unsigned_r2']:.3f}. On the 2027/28 active roster, Elqui Ridge "
            f"retains {d2_er['active_pos_enc']} positive and {d2_er['active_neg_enc']} negative enclosures "
            f"under a +{d2_er['planned_purge_shift_pct']:.1f}% shift, whereas Copiapo Mesa retains "
            f"{d2_cm['active_pos_enc']} positive and {d2_cm['active_neg_enc']} negative enclosures under a "
            f"+{d2_cm['planned_purge_shift_pct']:.1f}% shift."
        ),
        (
            f"3. Fit a log-link Gamma GLM on observatory intercepts, ambient temperature (slope "
            f"{d2['beta_temp']:.4f}), dust index (slope {d2['beta_dust']:.4f}), housing age (slope "
            f"{d2['beta_age']:.4f}), unsigned |purge_flow_shift_pct| (slope {d2['beta_abs_du']:.4f}), and the "
            f"directional gauge-pressure interaction sgn(dP) * purge_flow_shift_pct (slope "
            f"{d2['beta_dir_du']:.4f}), then sum predicted quarterly drift hours over Q1 to Q4 for each "
            f"observatory's {mc['n_enc_active']} active enclosures using 5-year quarterly climatology and "
            f"quarterly age progression (+{mc['quarter_age_step_yr']:.2f} yr per quarter) per AURCC-ACC-2627 "
            f"Section 4.2. An unsigned |purge_shift| GLM (reflex) files Elqui Ridge "
            f"{rt['reflex']['s2']['Elqui Ridge']:.2f} h and Copiapo Mesa {rt['reflex']['s2']['Copiapo Mesa']:.2f} h, "
            f"a pooled signed GLM (rigorous) files Elqui Ridge {rt['rigorous']['s2']['Elqui Ridge']:.2f} h and "
            f"Copiapo Mesa {rt['rigorous']['s2']['Copiapo Mesa']:.2f} h, and splitting on raw supply pressure "
            f"above median files Elqui Ridge {rt['ofs_S2']['s2']['Elqui Ridge']:.2f} h and Copiapo Mesa "
            f"{rt['ofs_S2']['s2']['Copiapo Mesa']:.2f} h; all three are ruled out by closed-archive 2025 to 2026 "
            f"stress-vs-relief contrast F2 (observed {f2['obs']:+.3f} vs golden {f2['golden']:+.3f}, against "
            f"unsigned {f2['unsigned_glm']:.3f} and pooled signed {f2['pooled_signed_glm']:.3f})."
        ),
        (
            f"4. Result: Expected 2027/28 ventilated pyrheliometer enclosure thermal-drift hours are Atacama Crest "
            f"{g2['Atacama Crest']:.2f} h (band {_band(b2['Atacama Crest'])}), Copiapo Mesa "
            f"{g2['Copiapo Mesa']:.2f} h ({_band(b2['Copiapo Mesa'])}), Elqui Ridge {g2['Elqui Ridge']:.2f} h "
            f"({_band(b2['Elqui Ridge'])}), Huasco Bench {g2['Huasco Bench']:.2f} h "
            f"({_band(b2['Huasco Bench'])}), Pampa Salar {g2['Pampa Salar']:.2f} h "
            f"({_band(b2['Pampa Salar'])}), Taltal Bluff {g2['Taltal Bluff']:.2f} h "
            f"({_band(b2['Taltal Bluff'])}), and Vallenar Basin {g2['Vallenar Basin']:.2f} h "
            f"({_band(b2['Vallenar Basin'])})."
        ),
        "",
        "### Independent step 3: 2027/28 primary spectral-tracker fault hours by observatory",
        (
            f"1. Conform spectral_residuals_hourly.csv and spectral_alert_events.csv per AURCC-ACC-2627 "
            f"Section 2.2 by normalizing mixed dates and removing {am['residuals_dup_rows']:,} duplicate "
            f"telemetry rows and {am['alerts_dup_rows']:,} duplicate alert rows, recovering "
            f"{am['residuals_unique_rows']:,} unique daylight hourly clear-sky residuals across seven "
            f"observatories ({mc['n_hours_s3']:,} hours per station) and {am['alerts_unique_rows']:,} unique "
            f"alert rows grouped into {d3['episodes_total']} unique episodes ({d3['single_alert_episodes']} "
            f"single-alert and {d3['multi_alert_episodes']} multi-alert) paired with 2027/28 duty ratios in "
            f"spectral_duty_schedule.csv (Huasco Bench {d3_hb['duty_2027']:.4f}, Taltal Bluff "
            f"{d3_tb['duty_2027']:.4f})."
        ),
        (
            f"2. Strip the shared regional Andean synoptic aerosol field at every daylight hour using the "
            f"cross-observatory median residual, then compute each observatory's quiet-period idiosyncratic "
            f"noise floor via MAD after masking [-{mc['quiet_mask_lo']}, +{mc['quiet_mask_hi']}] daylight "
            f"hours around every episode's earliest alert. Quiet noise floors differ sharply between quiet "
            f"upstream benches (Huasco Bench {d3_hb['quiet_mad_sd_wm2']:.2f} W/m^2 vs raw SD "
            f"{d3_hb['raw_sd_wm2']:.2f} W/m^2) and noisy high-gain downstream receivers (Taltal Bluff "
            f"{d3_tb['quiet_mad_sd_wm2']:.2f} W/m^2 vs raw SD {d3_tb['raw_sd_wm2']:.2f} W/m^2), so downstream "
            f"receivers cross the uniform {mc['alert_thresh_wm2']:.1f} W/m^2 alarm threshold earlier than their "
            f"quiet upstream origin (same-sign dual-alert timestamp lead {f3['same_sign_alert_lead_h']:+.2f} h) "
            f"even though de-synopted own-norm departures start earlier at Huasco Bench (same-sign own-norm "
            f"lead {f3['same_sign_own_norm_lead_h']:+.2f} h; de-synopted lag-3 CCF asymmetry F3 = {f3['obs']:+.3f})."
        ),
        (
            f"3. Standardize each observatory's de-synopted hourly series by its quiet-period median and MAD, "
            f"attribute each episode's single fixed duration strictly once to the observatory showing the "
            f"earliest sustained own-norm departure (two consecutive hours with |z| >= {mc['z_crit_median_mad']:.1f} "
            f"inside the [-{mc['onset_win_lo']}, +{mc['onset_win_hi']}] daylight-hour onset window around the "
            f"episode's earliest alert) per AURCC-ACC-2627 Section 5.2, average over {mc['n_years']} years, "
            f"and scale by 2027/28 duty ratio per Section 5.1. Peak-residual attribution (reflex) files Huasco "
            f"Bench {rt['reflex']['s3']['Huasco Bench']:.2f} h and Taltal Bluff "
            f"{rt['reflex']['s3']['Taltal Bluff']:.2f} h, earliest-alert attribution (rigorous) files Huasco "
            f"Bench {rt['rigorous']['s3']['Huasco Bench']:.2f} h and Taltal Bluff "
            f"{rt['rigorous']['s3']['Taltal Bluff']:.2f} h, raw un-deduplicated alert sums (direct) file "
            f"Huasco Bench {rt['direct']['s3']['Huasco Bench']:.2f} h and Taltal Bluff "
            f"{rt['direct']['s3']['Taltal Bluff']:.2f} h, and assigning every multi-alert episode blindly to "
            f"the smaller-peak observatory files Huasco Bench {rt['ofs_S3']['s3']['Huasco Bench']:.2f} h and "
            f"Taltal Bluff {rt['ofs_S3']['s3']['Taltal Bluff']:.2f} h; all four are ruled out by closed-archive "
            f"F3 using the causal transfer prediction u_T(t) = g_hat * u_H(t - 3) (fitted gain g_hat = "
            f"{f3['transfer_gain_ghat']:.3f} over Huasco/Taltal episode windows [-9, +20]): observed lag-3 "
            f"CCF asymmetry is {f3['obs']:+.3f} vs golden {f3['golden']:+.3f}, against alert/peak rival "
            f"{f3['earliest_peak_rival']:+.3f} and direct {f3['direct_rival']:.3f}."
        ),
        (
            f"4. Result: Expected 2027/28 primary spectral-tracker fault hours are Atacama Crest "
            f"{g3['Atacama Crest']:.2f} h (band {_band(b3['Atacama Crest'])}), Copiapo Mesa "
            f"{g3['Copiapo Mesa']:.2f} h ({_band(b3['Copiapo Mesa'])}), Elqui Ridge {g3['Elqui Ridge']:.2f} h "
            f"({_band(b3['Elqui Ridge'])}), Huasco Bench {g3['Huasco Bench']:.2f} h "
            f"({_band(b3['Huasco Bench'])}), Pampa Salar {g3['Pampa Salar']:.2f} h "
            f"({_band(b3['Pampa Salar'])}), Taltal Bluff {g3['Taltal Bluff']:.2f} h "
            f"({_band(b3['Taltal Bluff'])}), and Vallenar Basin {g3['Vallenar Basin']:.2f} h "
            f"({_band(b3['Vallenar Basin'])})."
        ),
        "",
        "### Combine",
        (
            f"1. Sum the three disjoint subsystem expectations without weighting per AURCC-ACC-2627 Section 2.1 "
            f"(excluding geomagnetic_magnetometer_hourly.csv and seismic_microtremor_survey.csv per Section 1.2) "
            f"and test each observatory against the {fig['ceiling_h']:.1f} h suspension ceiling: {combine_str}."
        ),
        (
            f"2. Step independence and two-sided forcing: dropping Step 1 alone (raw fail share) drops Pampa Salar "
            f"to {rt['S1_dropped']['total']['Pampa Salar']:.2f} h and lifts Vallenar Basin to "
            f"{rt['S1_dropped']['total']['Vallenar Basin']:.2f} h (wrong call {_call_str(rt['S1_dropped']['call'])}); "
            f"dropping Step 2 alone (unsigned GLM) drops Elqui Ridge to {rt['S2_dropped']['total']['Elqui Ridge']:.2f} h "
            f"and lifts Copiapo Mesa to {rt['S2_dropped']['total']['Copiapo Mesa']:.2f} h (wrong call "
            f"{_call_str(rt['S2_dropped']['call'])}); dropping Step 3 alone (peak residual) drops Huasco Bench to "
            f"{rt['S3_dropped']['total']['Huasco Bench']:.2f} h and lifts Taltal Bluff to "
            f"{rt['S3_dropped']['total']['Taltal Bluff']:.2f} h (wrong call {_call_str(rt['S3_dropped']['call'])}). "
            f"Over-correcting any single step also flips the call (Step 1 {mc['over_s1_mult']:.2f}x log-odds "
            f"overshoot files {_call_str(rt['over_S1']['call'])}; Step 2 {mc['over_s2_mult']:.2f}x majority-sign "
            f"overshoot files {_call_str(rt['over_S2']['call'])}; Step 3 {mc['over_s3_mult']:.2f}x blind upstream "
            f"reassignment files {_call_str(rt['over_S3']['call'])})."
        ),
        (
            f"3. Margins and archive verification: the thinnest decision margin sits at {thinnest_row['observatory']} "
            f"({thinnest_row['total_oot_h']:.2f} h, {thinnest_row['margin_vs_420_h']:+.2f} h vs {fig['ceiling_h']:.1f} h, "
            f"{thinnest_row['margin_to_spread_ratio']:.2f}x its {fig['cartesian_variant_count']}-variant spread of "
            f"{thinnest_row['family_spread_h']:.2f} h; minimum margin-to-spread ratio across all seven sites is "
            f"{min_ms_row['margin_to_spread_ratio']:.2f}x at {min_ms_row['observatory']}). "
            f"Across all {fig['cartesian_variant_count']} Cartesian estimator combinations (4 x 4 x 6 variants) there "
            f"are {fig['cartesian_flips']} call flips and minimum clearance stays {fig['cartesian_min_clearance_h']:.2f} h; "
            f"all six +/-{mc['perturb_pct']:.0f}% step-effect forcing perturbations hold the identical four-suspended "
            f"call (minimum margin {min_pert_margin:.2f} h); and composite closed-archive normalized RMS discrepancy "
            f"across F1, F2, and F3 is {rms['golden']:.3f} for the golden against {rms['direct']:.3f} direct "
            f"({rat['direct_over_golden']:.1f}x) and {rms['rigorous']:.3f} for rigorous and reflex pipelines "
            f"({rat['rigorous_over_golden']:.1f}x)."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Conditional 2-state MMPP MLE (omitting the Palm initial-state term) on Step 1: files "
            f"Pampa Salar {v1['mmpp_conditional_mle']['Pampa Salar']:.2f} h and Vallenar Basin "
            f"{v1['mmpp_conditional_mle']['Vallenar Basin']:.2f} h, sitting inside Step 1 bands and holding "
            f"the exact four-suspended call ({_call_str(fig['call_suspended'])})."
        ),
        (
            f"2. Seasonal-stratified Austral Summer/Winter MMPP MLE or weakly regularized MAP MMPP (l2 = "
            f"{mc['l2_reg_map']:.2f}) on Step 1: seasonal MMPP files Pampa Salar "
            f"{v1['mmpp_seasonal_mle']['Pampa Salar']:.2f} h and Vallenar Basin "
            f"{v1['mmpp_seasonal_mle']['Vallenar Basin']:.2f} h; MAP MMPP files Pampa Salar "
            f"{v1['mmpp_map_l2_002']['Pampa Salar']:.2f} h and Vallenar Basin "
            f"{v1['mmpp_map_l2_002']['Vallenar Basin']:.2f} h; both stay inside bands and hold the call."
        ),
        (
            f"3. Log-OLS with Duan smearing or continuous normalized dP * purge_flow_shift_pct Gamma GLM on "
            f"Step 2: log-OLS Duan smearing files Elqui Ridge {v2['log_ols_duan_smearing']['Elqui Ridge']:.2f} h "
            f"and Copiapo Mesa {v2['log_ols_duan_smearing']['Copiapo Mesa']:.2f} h; continuous normalized dP "
            f"Gamma GLM files Elqui Ridge {v2['gamma_log_continuous_dp']['Elqui Ridge']:.2f} h and Copiapo Mesa "
            f"{v2['gamma_log_continuous_dp']['Copiapo Mesa']:.2f} h; both sit inside Step 2 bands and hold the call."
        ),
        (
            f"4. Observatory-specific directional interaction slopes in the log-link Gamma GLM on Step 2: files "
            f"Elqui Ridge {v2['gamma_log_per_obs_sign']['Elqui Ridge']:.2f} h and Copiapo Mesa "
            f"{v2['gamma_log_per_obs_sign']['Copiapo Mesa']:.2f} h, inside Step 2 bands and holding the call."
        ),
        (
            f"5. Cross-observatory trimmed-mean synoptic stripping with IQR scaling (|z| >= "
            f"{mc['z_crit_trimmed_iqr']:.1f}), Huber M-estimator synoptic stripping with trimmed-SD scaling "
            f"(|z| >= {mc['z_crit_huber_sd']:.1f}), or leave-one-out median synoptic stripping with MAD scaling "
            f"(LOO-Med/MAD) on Step 3: trimmed-mean/IQR files Huasco Bench "
            f"{v3['trimmed_iqr_z30']['Huasco Bench']:.2f} h and Taltal Bluff {v3['trimmed_iqr_z30']['Taltal Bluff']:.2f} h; "
            f"Huber/trimmed-SD files Huasco Bench {v3['huber_trimmedsd_z40']['Huasco Bench']:.2f} h and "
            f"Taltal Bluff {v3['huber_trimmedsd_z40']['Taltal Bluff']:.2f} h; LOO-Med/MAD files Huasco Bench "
            f"{v3['loo_median_mad_z35']['Huasco Bench']:.2f} h and Taltal Bluff "
            f"{v3['loo_median_mad_z35']['Taltal Bluff']:.2f} h; all stay inside Step 3 bands and hold the call."
        ),
        (
            f"6. CUSUM change-point onset detection (slack {mc['cusum_slack']:.1f}, trigger {mc['cusum_threshold']:.1f}) "
            f"or alternative [-{mc['alt_win_lo']}, +{mc['alt_win_hi']}] onset window on median/MAD de-synopted "
            f"residuals for Step 3, combined with all {fig['cartesian_variant_count']} Cartesian combinations: "
            f"CUSUM files Huasco Bench {v3['median_mad_cusum']['Huasco Bench']:.2f} h and Taltal Bluff "
            f"{v3['median_mad_cusum']['Taltal Bluff']:.2f} h; [-{mc['alt_win_lo']}, +{mc['alt_win_hi']}] files "
            f"Huasco Bench {v3['win10_6_median_mad_z35']['Huasco Bench']:.2f} h and Taltal Bluff "
            f"{v3['win10_6_median_mad_z35']['Taltal Bluff']:.2f} h; every Cartesian combination clears "
            f"{fig['ceiling_h']:.1f} h by at least {fig['cartesian_min_clearance_h']:.2f} h and calls "
            f"{_call_str(fig['call_suspended'])}."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"1. Standard textbook and reflex pipelines (raw check-fail shares or non-informative 2-state CTMC "
            f"MLE on Step 1, unsigned |purge_shift| or pooled signed Gamma GLM omitting weekly barometry on Step 2, "
            f"and earliest-alert-timestamp or peak-residual attribution on Step 3): reflex files Pampa Salar "
            f"{rt['reflex']['s1']['Pampa Salar']:.2f} h, Vallenar Basin {rt['reflex']['s1']['Vallenar Basin']:.2f} h, "
            f"Elqui Ridge {rt['reflex']['s2']['Elqui Ridge']:.2f} h, Copiapo Mesa "
            f"{rt['reflex']['s2']['Copiapo Mesa']:.2f} h, Huasco Bench {rt['reflex']['s3']['Huasco Bench']:.2f} h, "
            f"and Taltal Bluff {rt['reflex']['s3']['Taltal Bluff']:.2f} h (wrong call {_call_str(rt['reflex']['call'])}); "
            f"rigorous textbook files Pampa Salar {rt['rigorous']['s1']['Pampa Salar']:.2f} h, Vallenar Basin "
            f"{rt['rigorous']['s1']['Vallenar Basin']:.2f} h, Elqui Ridge {rt['rigorous']['s2']['Elqui Ridge']:.2f} h, "
            f"Copiapo Mesa {rt['rigorous']['s2']['Copiapo Mesa']:.2f} h, Huasco Bench "
            f"{rt['rigorous']['s3']['Huasco Bench']:.2f} h, and Taltal Bluff "
            f"{rt['rigorous']['s3']['Taltal Bluff']:.2f} h (wrong call {_call_str(rt['rigorous']['call'])}). Both are "
            f"ruled out by AURCC-ACC-2627 Section 6.1 ('empirically consistent with the complete 2022 to 2026 "
            f"observational archives') and closed-archive data checks F1, F2, and F3 (composite normalized RMS "
            f"{rms['rigorous']:.3f} vs {rms['golden']:.3f} golden)."
        ),
        (
            f"2. Direct raw historical averages, gap/threshold cutoffs, or single-step heuristic repairs "
            f"(midpoint duration weighting giving Pampa Salar {rt['ofs_S1']['s1']['Pampa Salar']:.2f} h and "
            f"wrong call {_call_str(rt['ofs_S1']['call'])}; raw supply_pressure > median split confounded by elevation "
            f"giving Elqui Ridge {rt['ofs_S2']['s2']['Elqui Ridge']:.2f} h and wrong call {_call_str(rt['ofs_S2']['call'])}; "
            f"assigning every multi-alert episode blindly to the smaller-peak observatory giving Huasco Bench "
            f"{rt['ofs_S3']['s3']['Huasco Bench']:.2f} h and Taltal Bluff {rt['ofs_S3']['s3']['Taltal Bluff']:.2f} h "
            f"and wrong call {_call_str(rt['ofs_S3']['call'])}; 12h/12%/12 W/m^2 cutoff filters giving wrong call "
            f"{_call_str(rt['cutoff']['call'])} [{rt['cutoff']['n_suspended']} suspended]; direct raw averages giving "
            f"wrong call {_call_str(rt['direct']['call'])}): every shortcut fails its subsystem bands and misses the "
            f"certification call, ruled out by AURCC-ACC-2627 Section 6.1 and closed-archive data checks F1, F2, "
            f"and F3 (direct composite normalized RMS {rms['direct']:.3f} vs {rms['golden']:.3f} golden)."
        ),
        "",
    ]
    return "\n".join(lines)


def main():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        fig = json.load(fh)
    run1_path = os.path.join(TASK_DIR, "runs", "run1.md")
    run1_text = open(run1_path, "r", encoding="utf-8").read() if os.path.exists(run1_path) else None
    text = build_submission(fig, run1_text=run1_text)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    out_path = os.path.join(TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"Wrote {out_path} ({len(text):,} chars)")


if __name__ == "__main__":
    main()
