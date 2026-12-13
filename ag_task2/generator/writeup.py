#!/usr/bin/env python3
"""Generate ag_task2/submission.md strictly from ag_task2/generator/figures.json.

Satisfies submission-writeup, figures_check.py (zero absent numbers), steps_block_check.py
(exact v6 order, zero cross-step mentions, every Independent step ends on Result:), guard.py surface
(zero em/en dashes), and Holistic Audit v6.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402


def write_submission():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    g = fig["golden"]
    gc = g["counties"]
    cl = fig["cleaning"]
    dg = fig["diagnostics"]
    rs = fig["route_summaries"]
    rv = fig["rivals"]
    cart = fig["cartesian"]
    cst = fig["constants"]

    lines = []
    lines.append("## Tags")
    lines.append("")
    lines.append("Domain: Survey Research & Official Statistics")
    lines.append("Subdomain: Census, Register & Administrative Data Quality")
    lines.append("Analysis Type: Data Extraction & Conformation (ETL / Pipeline Build)")
    lines.append("")

    lines.append("## Final Recommendation")
    lines.append("")
    lines.append(
        "Designate Harju Urban, Harju Rural, Tartu, and Saare for Mandatory Field Re-Enumeration rather than "
        "Direct Register Publication, and certify Ida-Viru, Parnu, Laane-Viru, and Viljandi for Direct Register "
        "Publication for Estonia's CY 2026 occupied dwelling census. "
        f"Year-end address-frame drift drives Tartu to {gc['Tartu']['c1_pct']:.2f}% while keeping recently canvassed "
        f"Laane-Viru at {gc['Laane-Viru']['c1_pct']:.2f}%. "
        f"Primary-residence tax-threshold crossing misclassification lifts Harju Rural to {gc['Harju Rural']['c2_pct']:.2f}% "
        f"and holds Parnu at {gc['Parnu']['c2_pct']:.2f}%. "
        f"Origin-attributed inter-county duplicate-registration cascades lift Saare to {gc['Saare']['c3_pct']:.2f}% "
        f"while lowering Ida-Viru to {gc['Ida-Viru']['c3_pct']:.2f}%."
    )
    lines.append("")

    lines.append("## Supplementary Questions")
    lines.append("")
    lines.append("### empdro_2026_dwelling_register_audit.xlsx")
    lines.append("")
    lines.append(
        "Linked six-sheet workbook opening on Certification Summary with all eight counties' C1, C2, C3, and total error rates "
        "against the statutory ceiling, plus component schedules and route comparisons."
    )
    lines.append("")
    lines.append(
        "1. County CY 2026 year-end address-frame drift rate (C1, % of occupied dwellings) at the 31 December 2026 certification date:"
    )
    lines.append(
        f"a. Tartu: {gc['Tartu']['c1_pct']:.2f}% (band {gc['Tartu']['c1_band'][0]:.2f}% to {gc['Tartu']['c1_band'][1]:.2f}%)."
    )
    lines.append(
        f"b. Laane-Viru: {gc['Laane-Viru']['c1_pct']:.2f}% (band {gc['Laane-Viru']['c1_band'][0]:.2f}% to {gc['Laane-Viru']['c1_band'][1]:.2f}%)."
    )
    lines.append(
        "2. County CY 2026 valuation-roll primary-residence misclassification rate (C2, % of occupied dwellings) under 2026 municipal exemption caps:"
    )
    lines.append(
        f"a. Harju Rural: {gc['Harju Rural']['c2_pct']:.2f}% (band {gc['Harju Rural']['c2_band'][0]:.2f}% to {gc['Harju Rural']['c2_band'][1]:.2f}%)."
    )
    lines.append(
        f"b. Parnu: {gc['Parnu']['c2_pct']:.2f}% (band {gc['Parnu']['c2_band'][0]:.2f}% to {gc['Parnu']['c2_band'][1]:.2f}%)."
    )
    lines.append(
        "3. County annual origin-attributed inter-county duplicate-registration error rate (C3, % per year over 2022-2026):"
    )
    lines.append(
        f"a. Saare: {gc['Saare']['c3_pct']:.2f}% (band {gc['Saare']['c3_band'][0]:.2f}% to {gc['Saare']['c3_band'][1]:.2f}%)."
    )
    lines.append(
        f"b. Ida-Viru: {gc['Ida-Viru']['c3_pct']:.2f}% (band {gc['Ida-Viru']['c3_band'][0]:.2f}% to {gc['Ida-Viru']['c3_band'][1]:.2f}%)."
    )
    lines.append("")
    lines.append("### empdro_2026_census_certification_briefing.pptx")
    lines.append("")
    lines.append(
        "Six-slide executive deck opening on the eight county designations and primary drivers, followed by C1, C2, and C3 diagnostic slides and variant stability."
    )
    lines.append("")

    lines.append("## Step-by-Step")
    lines.append("")
    lines.append("### Independent step 1: Nonlinear canvass-cycle address-frame drift (C1)")
    lines.append("")
    lines.append(
        f"1. Read `county_canvass_schedule_2026.xlsx` ({cst['municipality_count']} municipalities), `municipal_field_canvass_register_2016_2026.csv` "
        f"({cl['s1_full_canvass_events']} FULL_CANVASS completions, excluding {cl['s1_spot_check_events']} interim desk SPOT_CHECK events per the operations circular), "
        f"and `municipal_canvass_audit_history_2020_2026.csv` ({cl['s1_raw_rows']} raw rows, dropping {cl['s1_dups_removed']} exact replays to keep {cl['s1_dedup_rows']} unique audits "
        f"across {cl['s1_iso_dates']} ISO and {cl['s1_estonian_dates']} Estonian dates). Reconstruct each audit's elapsed cycle fraction `q(t)` and each county's 31 December 2026 phase "
        f"(Tartu {dg['s1']['q26_county']['Tartu']:.4f}, Laane-Viru {dg['s1']['q26_county']['Laane-Viru']:.4f})."
    )
    lines.append(
        f"2. Test linear versus curved drift across cycle phase. Linear OLS intercepts collapse across all {cst['county_count']} counties around {dg['s1']['b0_pool']:.3f}% "
        f"(homogeneity chi-squared per degree of freedom {dg['s1']['chi2_per_df']:.3f}), tempting a pooled-intercept linear ramp (substituting the inverse-variance-pooled OLS intercept {dg['s1']['b0_pool']:.3f}% into "
        f"unpooled county slopes; joint constrained OLS flips the same two counties) that reads Tartu {rv['s1']['linear_ols_pooled_floor']['Tartu']:.2f}% and Laane-Viru {rv['s1']['linear_ols_pooled_floor']['Laane-Viru']:.2f}% "
        f"(county historical mean reads {rv['s1']['mean_only']['Tartu']:.2f}% and {rv['s1']['mean_only']['Laane-Viru']:.2f}%). "
        f"Adding `q^2` rejects linearity in every county (minimum |t| = {dg['s1']['q2_min_abs_t']:.1f}; Tartu {dg['s1']['q2_tstats']['Tartu']:+.1f}, Laane-Viru {dg['s1']['q2_tstats']['Laane-Viru']:+.1f}), "
        f"and 2026 held-out RMSE favors nonlinear curves ({dg['s1']['rmse_2026_nl']:.3f} vs {dg['s1']['rmse_2026_lin']:.3f} percentage points)."
    )
    lines.append(
        f"3. Fit county-specific weighted nonlinear power/exponential curves (`S1_v01_nls_wls`) and evaluate at each municipality's 31 December 2026 cycle phase "
        f"(identical to county-mean phase evaluation within {dg['s1']['muni_vs_cty_max_diff_pp']:.5f} percentage points). All {cst['county_count']} county estimates: "
        f"Harju Urban {gc['Harju Urban']['c1_pct']:.2f}%, Harju Rural {gc['Harju Rural']['c1_pct']:.2f}%, Tartu {gc['Tartu']['c1_pct']:.2f}%, "
        f"Ida-Viru {gc['Ida-Viru']['c1_pct']:.2f}%, Parnu {gc['Parnu']['c1_pct']:.2f}%, Laane-Viru {gc['Laane-Viru']['c1_pct']:.2f}%, "
        f"Viljandi {gc['Viljandi']['c1_pct']:.2f}%, Saare {gc['Saare']['c1_pct']:.2f}%."
    )
    lines.append(
        f"Result: Year-end address-frame drift C1 equals Tartu {gc['Tartu']['c1_pct']:.2f}% "
        f"(band {gc['Tartu']['c1_band'][0]:.2f}% to {gc['Tartu']['c1_band'][1]:.2f}%) and Laane-Viru {gc['Laane-Viru']['c1_pct']:.2f}% "
        f"(band {gc['Laane-Viru']['c1_band'][0]:.2f}% to {gc['Laane-Viru']['c1_band'][1]:.2f}%)."
    )
    lines.append("")

    lines.append("### Independent step 2: Additive tax-threshold crossing misclassification (C2)")
    lines.append("")
    lines.append(
        f"1. Deduplicate `dwelling_exemption_audits_2022_2026.csv` ({cl['s2_raw_rows']} raw rows, removing {cl['s2_dups_removed']} exact replays to keep {cl['s2_dedup_rows']} unique batches "
        f"across {cl['s2_iso_dates']} ISO and {cl['s2_estonian_dates']} Estonian dates) and join annual `primary_exemption_cap_eur` from `municipal_tax_parameters_2022_2026.csv` "
        f"({cl['s2_tax_param_rows']} district-year rows) onto both historical audits and the {cl['s2_roll_rows']} active 2026 parcels in `parcel_valuation_roll_2026.csv` "
        f"(2026 parcels above cap: Harju Rural {dg['s2']['roll_cross_share_pct']['Harju Rural']:.1f}%, Parnu {dg['s2']['roll_cross_share_pct']['Parnu']:.1f}%)."
    )
    lines.append(
        f"2. Test additive versus multiplicative crossing response across the six-fold county baseline range. Smooth valuation models omitting tax caps read Harju Rural "
        f"{rv['s2']['smooth_v_no_cap']['Harju Rural']:.2f}% when fit on pre-2026 (2022-2025) audits ({dg['s2']['smooth_v_all_years']['Harju Rural']:.2f}% on 2022-2026 audits), "
        f"while standard multiplicative Poisson log-link GLMs read Harju Rural {rv['s2']['poisson_loglink_crossing']['Harju Rural']:.2f}% "
        f"and Parnu {rv['s2']['poisson_loglink_crossing']['Parnu']:.2f}% (Log-OLS reads {rv['s2']['log_ols_crossing']['Harju Rural']:.2f}% and {rv['s2']['log_ols_crossing']['Parnu']:.2f}%). "
        f"Local jumps across the cap stay flat additive ({dg['s2']['add_jump_min']:.2f} to {dg['s2']['add_jump_max']:.2f} percentage points) while log-ratios collapse {dg['s2']['log_ratio_collapse_x']:.2f} times "
        f"({dg['s2']['log_ratio_min']:.2f} to {dg['s2']['log_ratio_max']:.2f}), and additive crossing dominates 2026 held-out RMSE in both linear percentage points "
        f"({dg['s2']['rmse_26_add_pp']:.3f} vs Poisson {dg['s2']['rmse_26_pois_pp']:.3f} and Log-OLS {dg['s2']['rmse_26_lols_pp']:.3f}) and log space "
        f"({dg['s2']['rmse_26_add_log']:.4f} vs Log-OLS {dg['s2']['rmse_26_lols_log']:.4f})."
    )
    lines.append(
        f"3. Fit the weighted identity-scale crossing model (step jump {dg['s2']['delta0_pp']:.3f} percentage points plus {dg['s2']['delta1_pp_per_10k']:.3f} per EUR 10 thousand excess) "
        f"and average predictions across each county's 2026 valuation roll: Harju Urban {gc['Harju Urban']['c2_pct']:.2f}%, Harju Rural {gc['Harju Rural']['c2_pct']:.2f}%, "
        f"Tartu {gc['Tartu']['c2_pct']:.2f}%, Ida-Viru {gc['Ida-Viru']['c2_pct']:.2f}%, Parnu {gc['Parnu']['c2_pct']:.2f}%, Laane-Viru {gc['Laane-Viru']['c2_pct']:.2f}%, "
        f"Viljandi {gc['Viljandi']['c2_pct']:.2f}%, Saare {gc['Saare']['c2_pct']:.2f}%."
    )
    lines.append(
        f"Result: Primary-residence misclassification C2 equals Harju Rural {gc['Harju Rural']['c2_pct']:.2f}% "
        f"(band {gc['Harju Rural']['c2_band'][0]:.2f}% to {gc['Harju Rural']['c2_band'][1]:.2f}%) and Parnu {gc['Parnu']['c2_pct']:.2f}% "
        f"(band {gc['Parnu']['c2_band'][0]:.2f}% to {gc['Parnu']['c2_band'][1]:.2f}%)."
    )
    lines.append("")

    lines.append("### Independent step 3: Synoptic-stripped duplicate-registration cascade source attribution (C3)")
    lines.append("")
    lines.append(
        f"1. Deduplicate `daily_district_duplicate_telemetry_2022_2026.csv` ({cl['s3_raw_rows']} raw rows, dropping {cl['s3_dups_removed']} exact replays to keep {cl['s3_dedup_rows']} district-day rows "
        f"across {cst['registry_district_count']} districts and {cst['s3_archive_days']} days) and average the five districts per county into daily county series alongside the "
        f"{cl['s3_bulletin_count']} certified episodes in `duplication_incident_bulletins_2022_2026.csv`."
    )
    lines.append(
        f"2. Remove each county's baseline median and the daily cross-county median synoptic wave (standard deviation {dg['s3']['synoptic_wave_sd_10k']:.2f} per 10 thousand dwellings), "
        f"then standardize each county's residual by its own quiet-day MAD dispersion scale computed on the {dg['s3']['quiet_days_count']} quiet days outside the four days before through one day after any "
        f"certified bulletin (quiet counties: Saare {dg['s3']['quiet_mad_est']['Saare']:.2f}, Laane-Viru {dg['s3']['quiet_mad_est']['Laane-Viru']:.2f}, "
        f"Viljandi {dg['s3']['quiet_mad_est']['Viljandi']:.2f}, Parnu {dg['s3']['quiet_mad_est']['Parnu']:.2f}; noisy counties: Ida-Viru {dg['s3']['quiet_mad_est']['Ida-Viru']:.2f}, "
        f"Harju Urban {dg['s3']['quiet_mad_est']['Harju Urban']:.2f}; full-series MAD yields identical Saare {dg['s3']['full_mad_c3']['Saare']:.2f}% and Ida-Viru {dg['s3']['full_mad_c3']['Ida-Viru']:.2f}%, inside the band). "
        f"Tabulating bulletins directly by alert county reads Ida-Viru {rv['s3']['alert_log_primary']['Ida-Viru']:.2f}% and Saare "
        f"{rv['s3']['alert_log_primary']['Saare']:.2f}% ({dg['s3']['alert_peak_match_pct']:.1f}% alert-day match), and a raw {cst['s3_alert_threshold_10k']:.1f}/10k residual search still misses Saare "
        f"({rv['s3']['raw_threshold_15_no_z']['Saare']:.2f}%). Standardized lag-3 cross-correlation from Saare to Ida-Viru is +{dg['s3']['ccf_saare_to_idaviru_lag3']:.3f} versus "
        f"{dg['s3']['ccf_idaviru_to_saare_lag3']:+.3f} reverse (asymmetry +{dg['s3']['ccf_asym']:.3f})."
    )
    lines.append(
        f"3. Re-attribute each bulletin to the earliest upstream county clearing z >= {cst['z_thresh_gold']:.1f} within {cst['lookback_days_gold']} days prior to alert date "
        f"({dg['s3']['cascades_saare_to_idaviru']} Saare to Ida-Viru cascades and {dg['s3']['cascades_laaneviru_to_harjuurban']} Laane-Viru to Harju Urban cascades) "
        f"and divide each county's five-year cumulative impact by {cst['s3_archive_years']} per the certification notice: Harju Urban {gc['Harju Urban']['c3_pct']:.2f}%, "
        f"Harju Rural {gc['Harju Rural']['c3_pct']:.2f}%, Tartu {gc['Tartu']['c3_pct']:.2f}%, Ida-Viru {gc['Ida-Viru']['c3_pct']:.2f}%, Parnu {gc['Parnu']['c3_pct']:.2f}%, "
        f"Laane-Viru {gc['Laane-Viru']['c3_pct']:.2f}%, Viljandi {gc['Viljandi']['c3_pct']:.2f}%, Saare {gc['Saare']['c3_pct']:.2f}%."
    )
    lines.append(
        f"Result: Origin-attributed duplicate-registration burden C3 equals Saare {gc['Saare']['c3_pct']:.2f}% "
        f"(band {gc['Saare']['c3_band'][0]:.2f}% to {gc['Saare']['c3_band'][1]:.2f}%) and Ida-Viru {gc['Ida-Viru']['c3_pct']:.2f}% "
        f"(band {gc['Ida-Viru']['c3_band'][0]:.2f}% to {gc['Ida-Viru']['c3_band'][1]:.2f}%)."
    )
    lines.append("")

    lines.append("### Combine")
    lines.append("")
    lines.append(
        f"Load the active 2026 dwelling frame from `county_dwelling_frame_2026.xlsx` (`Active_2026_Frame`, {cl['active_dwellings_total_k']:.1f} thousand occupied dwellings; "
        f"{cl['prelim_frame_rows_excluded']} Preliminary_2025_Frame rows and unrelated facilities, street-lighting, and port-cargo records excluded per the notice). "
        f"Sum `Total = C1 + C2 + C3` against the inclusive {cst['ceiling_pct']:.2f}% Mandatory Field Re-Enumeration ceiling: "
        f"Harju Urban {gc['Harju Urban']['total_error_pct']:.2f}%, Tartu {gc['Tartu']['total_error_pct']:.2f}%, Harju Rural {gc['Harju Rural']['total_error_pct']:.2f}%, "
        f"and Saare {gc['Saare']['total_error_pct']:.2f}% require Mandatory Field Re-Enumeration ({cst['reenumeration_count']} counties); "
        f"Laane-Viru {gc['Laane-Viru']['total_error_pct']:.2f}%, Parnu {gc['Parnu']['total_error_pct']:.2f}%, Ida-Viru {gc['Ida-Viru']['total_error_pct']:.2f}%, "
        f"and Viljandi {gc['Viljandi']['total_error_pct']:.2f}% qualify for Direct Register Publication ({cst['direct_publication_count']} counties). "
        f"Each independent step alone moves the certification call when dropped: dropping Step 1 flips Tartu to {rs['drop_s1_lin_pool']['counties']['Tartu']['total_pct']:.2f}% and "
        f"Laane-Viru to {rs['drop_s1_lin_pool']['counties']['Laane-Viru']['total_pct']:.2f}%; dropping Step 2 alone flips Harju Rural below the ceiling to "
        f"{rs['drop_s2_poisson']['counties']['Harju Rural']['total_pct']:.2f}% (while lifting Parnu to {rs['drop_s2_poisson']['counties']['Parnu']['total_pct']:.2f}%, still below {cst['ceiling_pct']:.2f}%, "
        f"with Parnu breaching at {rs['drop_s1_s2']['counties']['Parnu']['total_pct']:.2f}% when Step 1 is also dropped alongside Step 2, and {rs['rigorous_ml']['counties']['Parnu']['total_pct']:.2f}% when Steps 1 and 3 are both dropped alongside Step 2); "
        f"dropping Step 3 flips Saare to {rs['drop_s3_bulletins']['counties']['Saare']['total_pct']:.2f}% and Ida-Viru to {rs['drop_s3_bulletins']['counties']['Ida-Viru']['total_pct']:.2f}%. "
        f"Across all {cart['total_combos']} full Cartesian combinations of {cst['step_variants_each']} defensible estimators per step, there are {cart['flips']}/{cart['total_combos']} call flips "
        f"with a worst-case ceiling margin of {cart['min_margin_pp']:.3f} percentage points (simulation seed {cst['seed']}; all file-based estimators deterministic)."
    )
    lines.append("")

    lines.append("## Alternative Answers / Paths")
    lines.append("")
    lines.append("Valid routes:")
    lines.append(
        f"1. Alternative Step 1 nonlinear canvass-decay models (12 core variants plus cubic WLS, natural/B-splines, LOESS, and Binomial logit deg-4) stay inside "
        f"Tartu {gc['Tartu']['c1_band'][0]:.2f}% to {gc['Tartu']['c1_band'][1]:.2f}% and Laane-Viru {gc['Laane-Viru']['c1_band'][0]:.2f}% to {gc['Laane-Viru']['c1_band'][1]:.2f}% "
        f"and preserve all eight county calls."
    )
    lines.append(
        f"2. Alternative Step 2 additive tax-crossing estimators (12 variants including OLS, Huber IRLS, ridge, per-county slopes, 2022-2025 / 2024-2026 / 2026-only windows, "
        f"identity-link binomial IRLS, quadratic excess, and 120-district fixed effects) stay inside Harju Rural {gc['Harju Rural']['c2_band'][0]:.2f}% to {gc['Harju Rural']['c2_band'][1]:.2f}% "
        f"and Parnu {gc['Parnu']['c2_band'][0]:.2f}% to {gc['Parnu']['c2_band'][1]:.2f}% and preserve all eight calls."
    )
    lines.append(
        f"3. Alternative Step 3 synoptic-stripped quiet-baseline onset estimators (12 variants varying median/trimmed/Huber/PCA1 synoptic stripping, quiet MAD/SD/IQR or full MAD dispersion, "
        f"z thresholds 4.0 to 5.5, and 3-to-5-day lookbacks) stay inside Saare {gc['Saare']['c3_band'][0]:.2f}% to {gc['Saare']['c3_band'][1]:.2f}% "
        f"and Ida-Viru {gc['Ida-Viru']['c3_band'][0]:.2f}% to {gc['Ida-Viru']['c3_band'][1]:.2f}% and preserve all eight calls."
    )
    lines.append("")
    lines.append("Tempting wrong approaches:")
    lines.append(
        f"1. Rigorous standard-ML route (pooled-intercept linear canvass ramp + multiplicative Poisson log-link crossing GLM + formal incident-bulletin county attribution): "
        f"misclassifies six counties, flipping Tartu down to {rs['rigorous_ml']['counties']['Tartu']['total_pct']:.2f}% (Direct Publication), Harju Rural down to "
        f"{rs['rigorous_ml']['counties']['Harju Rural']['total_pct']:.2f}% (Direct Publication), Saare down to {rs['rigorous_ml']['counties']['Saare']['total_pct']:.2f}% (Direct Publication), "
        f"Laane-Viru up to {rs['rigorous_ml']['counties']['Laane-Viru']['total_pct']:.2f}% (Re-Enumeration), Parnu up to {rs['rigorous_ml']['counties']['Parnu']['total_pct']:.2f}% (Re-Enumeration), "
        f"and Ida-Viru up to {rs['rigorous_ml']['counties']['Ida-Viru']['total_pct']:.2f}% (Re-Enumeration). Ruled out by data checks: quadratic curvature minimum |t| = {dg['s1']['q2_min_abs_t']:.1f} "
        f"and 2026 RMSE ({dg['s1']['rmse_2026_nl']:.3f} vs {dg['s1']['rmse_2026_lin']:.3f} pp), 2026 additive vs Poisson RMSE ({dg['s2']['rmse_26_add_pp']:.3f} vs {dg['s2']['rmse_26_pois_pp']:.3f} pp) "
        f"with {dg['s2']['log_ratio_collapse_x']:.2f} times log-ratio collapse, and the notice's origin-attribution rule backed by lag-3 CCF asymmetry (+{dg['s3']['ccf_asym']:.3f})."
    )
    lines.append(
        f"2. Reflex and partial one-fact fixes (county historical means, unpooled linear canvass slopes, smooth valuation models without caps or multiplicative Log-OLS crossing, "
        f"and synoptic-stripped raw 15.0/10k threshold searches without quiet-MAD standardization): reflex misclassifies five counties (Tartu {rs['reflex']['counties']['Tartu']['total_pct']:.2f}%, "
        f"Harju Rural {rs['reflex']['counties']['Harju Rural']['total_pct']:.2f}%, Saare {rs['reflex']['counties']['Saare']['total_pct']:.2f}%, Ida-Viru {rs['reflex']['counties']['Ida-Viru']['total_pct']:.2f}%, "
        f"Laane-Viru {rs['reflex']['counties']['Laane-Viru']['total_pct']:.2f}%), and each partial one-fact fix (unpooled linear Tartu {rs['drop_s1_lin_unpool']['counties']['Tartu']['total_pct']:.2f}%, "
        f"Log-OLS Parnu {rs['drop_s2_log_ols']['counties']['Parnu']['total_pct']:.2f}%, raw 15/10k Saare {rs['drop_s3_raw15']['counties']['Saare']['total_pct']:.2f}%) flips county calls. "
        f"Ruled out by the same pinned certification definitions and 2026 held-out and directed lag-3 CCF data checks."
    )
    lines.append("")

    out_path = os.path.join(TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Wrote {out_path} ({len(lines)} lines).")


if __name__ == "__main__":
    write_submission()
