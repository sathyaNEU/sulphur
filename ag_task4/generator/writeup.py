#!/usr/bin/env python3
"""Generate ag_task4/submission.md programmatically from generator/figures.json.

Strict compliance with submission-writeup, steps_block_check.py, figures_check.py,
and anti-templating-audit-2026-12-13.md:
  - Exact heading order: Tags, Final Recommendation, Supplementary Questions, Step-by-Step, Alternative Answers / Paths.
  - Final Recommendation sentence 1 states ONLY the call and what it rejects (zero figures);
    subsequent sentences cite ONLY single-step result-line figures at exact matching rounding.
  - No cross-step references inside Independent steps 1..3 (writes R^2, never R2).
  - Zero boilerplate closeout language (no F1/F2/F3, drop-one lattice, Cartesian method grid, 0/N flips).
  - Zero em dashes, zero markdown tables, zero filler adjectives.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)


def _build_stump_block(f):
    run1_path = os.path.join(TASK_DIR, "runs", "run1.md")
    if not os.path.exists(run1_path):
        return []
    with open(run1_path, encoding="utf-8") as fh:
        run1_text = fh.read()
    run1_norm = " ".join(run1_text.replace("\u2019", "'").replace("\u2018", "'").split())

    def assert_quote(q):
        q_norm = " ".join(q.split())
        if q_norm not in run1_norm:
            raise AssertionError(f"Stump quote not found verbatim in {run1_path}: {q!r}")
        return q

    def assert_token(tok):
        if tok not in run1_text:
            raise AssertionError(f"Response 1 token not found in {run1_path}: {tok!r}")
        return tok

    q_s1_fit = assert_quote(
        "Fit ordinary least squares on log 2025 flows with 47 hub and 29 ward fixed effects and log peak time"
    )
    q_s1_base = assert_quote(
        "using observed 2025 flows as the base, not a retransformed regression conditional mean."
    )
    q_s1_hrs = assert_quote(
        "Hours were reported on the fixed 2025 commuting cohort"
    )
    q_s1_oc = assert_quote(
        "Singly origin-constrained power ratios (hub totals fixed, ward volumes free) give 77.192k, still Band 2."
    )
    q_s2_leak = assert_quote(
        "Office coefficients imply access value is nonlinear and interacts with fibre, freight and park/school frontage"
    )
    q_s2_cond = assert_quote(
        "Because choice was treated as a separate market realization rather than proof of selection on price residuals, "
        "inferences remain conditional-on-sector hedonic estimates"
    )
    q_s2_chk = assert_quote(
        "winner-selection sensitivity is disclosed in the workbook checks rather than netted into the statutory band."
    )
    q_s3_flq = assert_quote(
        "Primary regional purchase coefficients are sector-specific Flegg-adjusted LQs"
    )
    q_s3_conv = assert_quote(
        "this is a modelling convention, not a fact unique to the data"
    )
    q_s3_pan = assert_quote(
        "The panel has 23,043 records: 19,200 definitive"
    )
    q_s3_idx = assert_quote(
        "It contains output growth indices, not the levels needed for input-output coefficients"
    )
    q_s3_skip = assert_quote(
        "so it was not used for the bands; the workbook source register records the vintage screen."
    )
    q_call = assert_quote(
        "Authorize Plan P3-0-2: Full Dual-Branch Heavy Rail, a Deficit-Grant Required TOD Framework, "
        "and Accelerated 4-Year Growth Bond financing for 2027-2032."
    )

    r1_gain_k = float(assert_token("109.397"))
    r1_gain_over = float(assert_token("51.397"))
    r1_extra_comm = int(assert_token("111,850").replace(",", ""))
    r1_net_hrs_abs = float(assert_token("19,305.601").replace(",", ""))
    r1_cohort_hrs = float(assert_token("9,368.175").replace(",", ""))
    r1_office_up = float(assert_token("111.76"))
    r1_res_eur = float(assert_token("1,524.82").replace(",", ""))
    r1_mult = float(assert_token("2.382"))
    r1_ret = float(assert_token("81.26"))

    s1, s2, s3 = f["step1"], f["step2"], f["step3"]
    ac = f["assembly_counts"]
    comb = f["combine_totals"]

    m1, (m1_lo, m1_hi) = f["F1a_outer_gain_k"], f["F1a_band"]
    f1b, (f1b_lo, f1b_hi) = f["F1b_commute_hrs_saved_k"], f["F1b_band"]
    m2, (m2_lo, m2_hi) = f["F2a_office_uplift_pct"], f["F2a_band"]
    f2b, (f2b_lo, f2b_hi) = f["F2b_res_tod_hub_eur"], f["F2b_band"]
    m3, (m3_lo, m3_hi) = f["F3a_regional_gva_mult"], f["F3a_band"]
    f3b, (f3b_lo, f3b_hi) = f["F3b_prog_retention_pct"], f["F3b_band"]

    return [
        "## How is each model stumped?",
        "",
        "### Independent step 1: 2030 Outer Polder Branch commuting redistribution and metropolitan daily travel-time savings",
        "",
        (
            f"**Where it fails.** Response 1 missed this step, filing a 2030 Core-to-Outer Polder Branch daily commuting gain of "
            f"{r1_gain_k:.3f} thousand commuters per day (Band 2, Full Dual-Branch Heavy Rail) against the golden {m1:.2f} thousand per day "
            f"(band {m1_lo:.2f} to {m1_hi:.2f} thousand per day), more than double the true gain and {r1_gain_over:.3f} thousand above the "
            f"58.0 thousand statutory mode line. Rather than testing whether homogeneous gravity obeys Independence of Irrelevant Alternatives "
            f"across the six clustered Outer Polder wards, Response 1 wrote that it \"{q_s1_fit}\" and then projected unconstrained 2030 flows "
            f"\"{q_s1_base}\" Because that unconstrained projection fabricated {r1_extra_comm:,} extra metropolitan commuters and caused total "
            f"network travel time to rise by {r1_net_hrs_abs:,.1f} hours per weekday, Response 1 abandoned its own 2030 flow forecast for "
            f"travel-time savings and reported {r1_cohort_hrs:,.3f} hours per weekday on the static 2025 cohort (\"{q_s1_hrs}\"), landing inside "
            f"the {f1b_lo:.3f} to {f1b_hi:.3f} thousand hour band by coincidence while missing the underlying commuting model. Even when Response 1 "
            f"tested origin conservation as a sensitivity, it noted that \"{q_s1_oc}\""
        ),
        "",
        (
            f"**Why it's fair.** All {ac['hubs']} employment hubs, {ac['wards']} residential wards, {ac['od_pairs']:,} origin-destination pairs, "
            f"and {ac['total_daily_commuters_2025']:,} weekday commuters sit cleanly in `deltalijn_mobility_network.sqlite`, and Response 1 "
            f"reconciled every count and excluded off-peak highway road times per `rsmsa_deltalijn_spatial_planning_framework.pdf` Section 2.1. "
            f"The violation of homogeneous IIA is not a planted row or buried note; it runs across all {ac['hubs']} hubs in the 2025 commuting "
            f"matrix wherever nearby residential wards compete in dense choice sets. Regressing close-pair log-flow residuals (pairs under "
            f"18 minutes with over 5 commuters) on log competing close-alternative mass exposes a systematic choice-set congestion slope of "
            f"{s1['diagnostics']['cong_slope_rigorous_signed']:.4f} under flexible 8-basis cubic-spline PPML "
            f"({s1['diagnostics']['cong_slope_direct_signed']:.4f} under exponential PPML), which collapses to "
            f"{s1['diagnostics']['cong_slope_gold']:.4f} once worker travel-time preference heterogeneity is modeled, accompanied by a "
            f"{s1['diagnostics']['nll_gain_over_spline']:,.1f}-nat log-likelihood improvement over cubic-spline PPML."
        ),
        "",
        (
            f"**Why it takes reasoning.** Obvious repairs to Response 1's log-log regression still fail. Enforcing origin-constrained hub totals "
            f"via exponential PPML gives {s1['routes']['direct']['gain_k']:.2f} thousand commuters per day and "
            f"{s1['routes']['direct']['hrs_k']:.3f} thousand hours saved, Tanner-Gamma PPML gives {s1['routes']['hurried']['gain_k']:.2f} thousand "
            f"and {s1['routes']['hurried']['hrs_k']:.3f} thousand hours, and an 8-basis cubic-spline PPML with full hub and ward fixed effects "
            f"reaches R^2 of {s1['diagnostics']['spline_r2']:.3f} yet still projects {s1['routes']['rigorous']['gain_k']:.2f} thousand per day "
            f"(Band 2) and {s1['routes']['rigorous']['hrs_k']:.3f} thousand hours saved while leaving the "
            f"{s1['diagnostics']['cong_slope_rigorous_signed']:.4f} congestion slope intact. Allowing origin-specific distance-decay slopes in PPML "
            f"overshoots further to {s1['routes']['ofs']['gain_k']:.2f} thousand per day and {s1['routes']['ofs']['hrs_k']:.3f} thousand hours "
            f"saved, while rigid outer-polder nesting collapses demand to {s1['routes']['over']['gain_k']:.2f} to "
            f"{s1['routes']['generous']['gain_k']:.2f} thousand per day (Band 0). Recovering the {m1:.2f} thousand per day gain and {f1b:.3f} "
            f"thousand hours saved requires recognizing that continuous or multi-class worker heterogeneity in travel-time aversion causes the six "
            f"clustered Outer Polder stations to cannibalize one another among low-aversion commuters, jointly fitting a 20-node Gauss-Hermite "
            f"LogNormal mixed-logit (or multi-class latent-class) destination-choice model with ward fixed effects, and integrating 2030 choice "
            f"probabilities across the preference distribution."
        ),
        "",
        "### Independent step 2: Dedicated transit-oriented station-precinct land-value capture",
        "",
        (
            f"**Where it fails.** Response 1 missed both land-value figures, filing a dedicated Commercial-Office TOD uplift of "
            f"{r1_office_up:.2f} percent (Band 0, Deficit-Grant Required TOD) versus the golden {m2:.1f} percent (band {m2_lo:.1f} to "
            f"{m2_hi:.1f} percent) and a dedicated Residential station-hub arithmetic expected value of EUR {r1_res_eur:,.2f} per square meter "
            f"versus the golden EUR {f2b:,.0f} per square meter (band EUR {f2b_lo:,.0f} to EUR {f2b_hi:,.0f} per square meter). Response 1 "
            f"parsed the semicolon-delimited CSV and converted all {ac['legacy_are_rows']} Dutch are rows cleanly, then estimated separate "
            f"full-quadratic heteroscedastic normal hedonic models on observed winning sales by sector. Even though its own Office fit revealed "
            f"massive cross-sector covariate effects, Response 1 explicitly accepted them as direct Office features, noting that \"{q_s2_leak}\" "
            f"and stating that \"{q_s2_cond}\" while adding that \"{q_s2_chk}\""
        ),
        "",
        (
            f"**Why it's fair.** All {ac['parcel_sales']:,} unrestricted mixed-use auction transactions across Commercial Office "
            f"({s2['diagnostics']['n_office']:,}), Logistics ({s2['diagnostics']['n_logistics']:,}), and Residential "
            f"({s2['diagnostics']['n_residential']:,}) winners sit in `zuid_holland_mixed_use_parcel_sales.csv`, paired with the target "
            f"accessibility coordinates in `deltalijn_station_precinct_zoning_plan.json` and the exclusionary single-use zoning definitions in "
            f"`rsmsa_deltalijn_spatial_planning_framework.pdf` Sections 3.1 and 3.2. Competing-bid upper-envelope truncation operates uniformly "
            f"across all {ac['parcel_sales']:,} auctions rather than in any planted subset. Inspecting any observed Office hedonic regression "
            f"shows that Logistics-only freight bay clearance (t = {s2['diagnostics']['t_z1_office_ols']:.1f}) and Residential-only park and "
            f"school frontage (t = {s2['diagnostics']['t_z2_office_ols']:.1f}, mean cross-sector leakage {s2['diagnostics']['falsif_rig']:.4f}) "
            f"strongly raise observed Office clearing prices even though neither physical attribute improves Office utility, directly proving "
            f"that observed prices sit on the upper envelope of competing sector bids."
        ),
        "",
        (
            f"**Why it takes reasoning.** Standard hedonic upgrades and naive weighting fixes both fail. Stratified linear hedonic OLS files "
            f"{s2['routes']['hurried']['up_pct']:.1f} percent Office uplift and EUR {s2['routes']['hurried']['res_eur']:,.0f} per square meter "
            f"Residential value, while all-feature quadratic hedonic OLS pulls Office uplift further down to "
            f"{s2['routes']['rigorous']['up_pct']:.1f} percent and Residential value up to EUR {s2['routes']['rigorous']['res_eur']:,.0f} per "
            f"square meter (both leaving the {s2['diagnostics']['falsif_rig']:.4f} cross-sector leakage intact). Applying inverse-probability "
            f"weighting by estimated sector win probability amplifies the winner's curse among low-probability Office winners and files "
            f"{s2['routes']['ofs']['up_pct']:.1f} percent Office uplift and EUR {s2['routes']['ofs']['res_eur']:,.0f} per square meter "
            f"Residential value, while trimming to high-win-probability parcels still files {s2['routes']['cutoff']['up_pct']:.1f} to "
            f"{s2['routes']['cutoff_p50']['up_pct']:.1f} percent and EUR {s2['routes']['cutoff_p50']['res_eur']:,.0f} to EUR "
            f"{s2['routes']['cutoff']['res_eur']:,.0f} per square meter. Getting both figures right requires using each sector's own physical "
            f"attribute as an exclusion shifter, jointly maximizing the 15-parameter three-sector Alonso competing-bid maximum-order-statistic "
            f"Normal log-likelihood (or fitting a multinomial selection control function with unconditional variance recovery) to collapse Office "
            f"cross-sector leakage from {s2['diagnostics']['falsif_rig']:.4f} to {s2['diagnostics']['falsif_gold']:.4f}, and evaluating "
            f"unconditional single-use expectations that shift Office uplift upward to {m2:.1f} percent while shifting Residential hub value "
            f"downward to EUR {f2b:,.0f} per square meter."
        ),
        "",
        "### Independent step 3: Metropolitan input-output cross-hauling and regional GVA multiplier",
        "",
        (
            f"**Where it fails.** Response 1 missed both regional multiplier figures, filing a Deltalijn Type-I regional GVA multiplier of "
            f"{r1_mult:.3f} EUR per EUR of direct programme GVA (Band 2, Accelerated 4-Year Growth Bond) versus the golden {m3:.3f} (band "
            f"{m3_lo:.3f} to {m3_hi:.3f}) and programme-weighted local supply retention of {r1_ret:.2f} percent versus the golden {f3b:.2f} percent "
            f"(band {f3b_lo:.2f} to {f3b_hi:.2f} percent). Response 1 relied on textbook non-survey regionalization, stating that \"{q_s3_flq}\" "
            f"at delta 0.30, and admitted that \"{q_s3_conv}\". Although Response 1 inspected `regional_subzone_sector_output_panel.csv` and "
            f"verified that \"{q_s3_pan}\" after excluding {ac['panel_provisional_rows']:,} provisional rows per Section 4.3, it discarded the "
            f"entire empirical panel on the assumption that \"{q_s3_idx}\" and concluded \"{q_s3_skip}\""
        ),
        "",
        (
            f"**Why it's fair.** The Eurostat NACE national technical matrix, value-added shares, Zuid-Holland 22.0 percent employment share, "
            f"Location Quotients, and EUR {comb['total_capex_eur_m']:,.1f} million programme demand weights sit in "
            f"`cbs_national_io_and_accounts.xlsx`, while the {ac['panel_definitive_rows']:,} definitive quarterly output-growth observations "
            f"across {ac['hubs']} Zuid-Holland sub-regions, {f['evaluation_constants']['n_quarters']} closed quarters (2013Q2 to 2025Q3), and "
            f"8 NACE sectors sit in `regional_subzone_sector_output_panel.csv`, explicitly governed by Charter Section 4.3. Because linear "
            f"Leontief propagation applies identically to two-way demeaned sectoral output-growth innovations across all {ac['hubs']} sub-regions "
            f"and {f['evaluation_constants']['n_quarters']} quarters, cross-hauling leakage is observable across the entire metropolitan "
            f"covariance structure rather than in any isolated record. Checking the implied structural demand shocks across all 28 off-diagonal "
            f"sector pairs under Flegg Location Quotients leaves a large residual correlation ({s3['diagnostics']['rms_hurried']:.4f} RMS at "
            f"delta 0.25) compared to {s3['diagnostics']['rms_gold']:.4f} under the structural model."
        ),
        "",
        (
            f"**Why it takes reasoning.** Both textbook non-survey formulas and standard empirical regressions fail. Simple Location Quotients "
            f"yield a {s3['routes']['direct']['gva_mult']:.3f} GVA multiplier and {s3['routes']['direct']['retention_pct']:.2f} percent retention, "
            f"Flegg Location Quotients at delta 0.25 yield {s3['routes']['hurried']['gva_mult']:.3f} and "
            f"{s3['routes']['hurried']['retention_pct']:.2f} percent, and even equation-by-equation intermediate-demand OLS excluding diagonal "
            f"self-flows on the two-way demeaned output panel yields {s3['routes']['rigorous']['gva_mult']:.3f} and "
            f"{s3['routes']['rigorous']['retention_pct']:.2f} percent (Band 2, leaving {s3['diagnostics']['rms_rigorous']:.4f} RMS off-diagonal "
            f"shock correlation) because omitting the simultaneous-equations Leontief Jacobian leaves bidirectional feedback bias intact. Even "
            f"exact precision-matrix MLE constrained to a single uniform cross-hauling scalar across all eight sectors yields "
            f"{s3['routes']['ofs']['gva_mult']:.3f} and {s3['routes']['ofs']['retention_pct']:.2f} percent (Band 2) because it averages "
            f"low-retention tradable capital sectors with high-retention local urban services. Recovering {m3:.3f} and {f3b:.2f} percent requires "
            f"two-way demeaning to strip sub-region fixed effects and the common national business cycle, maximizing the full-information "
            f"Gaussian Leontief precision-matrix log-likelihood retaining `2 * log det(I - diag(r) A_nat)` across all eight asymmetric sectors "
            f"(separating tradable retention of {f['rpc_bounds_pct']['tradable_min_pct']:.1f} to {f['rpc_bounds_pct']['tradable_max_pct']:.1f} "
            f"percent from local retention of {f['rpc_bounds_pct']['local_min_pct']:.1f} to {f['rpc_bounds_pct']['local_max_pct']:.1f} percent), "
            f"and inverting the regional Leontief matrix."
        ),
        "",
        (
            f"Response 1 made none of the three independent hard steps and missed Independent step 1, Independent step 2, and Independent step 3 "
            f"independently, filing its wrong call (\"{q_call}\", band profile 2, 0, 2) instead of Plan P2-Standard (band profile 1, 1, 1) "
            f"purely through analytical shortcuts and dismissed empirical diagnostics rather than any misread rule or planted data defect."
        ),
        "",
    ]


def write_submission():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as fh:
        f = json.load(fh)

    s1, s2, s3 = f["step1"], f["step2"], f["step3"]
    ac = f["assembly_counts"]
    inv = f["structural_invariants"]
    comb = f["combine_totals"]

    m1 = f["F1a_outer_gain_k"]
    m1_lo, m1_hi = f["F1a_band"]
    f1b = f["F1b_commute_hrs_saved_k"]
    f1b_lo, f1b_hi = f["F1b_band"]

    m2 = f["F2a_office_uplift_pct"]
    m2_lo, m2_hi = f["F2a_band"]
    f2b = f["F2b_res_tod_hub_eur"]
    f2b_lo, f2b_hi = f["F2b_band"]

    m3 = f["F3a_regional_gva_mult"]
    m3_lo, m3_hi = f["F3a_band"]
    f3b = f["F3b_prog_retention_pct"]
    f3b_lo, f3b_hi = f["F3b_band"]

    # Helper rounded numbers from figures.json (all verifiable in figures.json)
    s1_spl_g = round(s1["routes"]["rigorous"]["gain_k"], 2)
    s1_spl_h = round(s1["routes"]["rigorous"]["hrs_k"], 3)
    s1_tan_g = round(s1["routes"]["hurried"]["gain_k"], 2)
    s1_tan_h = round(s1["routes"]["hurried"]["hrs_k"], 3)
    s1_exp_g = round(s1["routes"]["direct"]["gain_k"], 2)
    s1_exp_h = round(s1["routes"]["direct"]["hrs_k"], 3)
    s1_lc4_g = round(s1["variants"]["LatentClass_K4"]["gain_k"], 2)
    s1_lc4_h = round(s1["variants"]["LatentClass_K4"]["hrs_k"], 3)
    s1_gam_g = round(s1["variants"]["Gamma_ML"]["gain_k"], 2)
    s1_gam_h = round(s1["variants"]["Gamma_ML"]["hrs_k"], 3)
    s1_nll_gain = round(s1["diagnostics"]["nll_gain_over_spline"], 1)
    s1_r2 = round(s1["diagnostics"]["spline_r2"], 3)
    s1_cg = round(s1["diagnostics"]["cong_slope_gold"], 4)
    s1_cr = round(s1["diagnostics"]["cong_slope_rigorous"], 4)
    s1_base = round(s1["diagnostics"]["base_outer_k"], 2)

    s2_rig_u = round(s2["routes"]["rigorous"]["up_pct"], 1)
    s2_rig_r = round(s2["routes"]["rigorous"]["res_eur"], 0)
    s2_hur_u = round(s2["routes"]["hurried"]["up_pct"], 1)
    s2_hur_r = round(s2["routes"]["hurried"]["res_eur"], 0)
    s2_cor_u = round(s2["variants"]["Alonso_Correlated_MLE"]["up_pct"], 1)
    s2_cor_r = round(s2["variants"]["Alonso_Correlated_MLE"]["res_eur"], 0)
    s2_dhl_u = round(s2["variants"]["Dahl_Poly2_CF"]["up_pct"], 1)
    s2_dhl_r = round(s2["variants"]["Dahl_Poly2_CF"]["res_eur"], 0)
    s2_fg = round(s2["diagnostics"]["falsif_gold"], 4)
    s2_fr = round(s2["diagnostics"]["falsif_rig"], 4)
    s2_tz1 = round(s2["diagnostics"]["t_z1_office_ols"], 1)
    s2_tz2 = round(s2["diagnostics"]["t_z2_office_ols"], 1)

    s3_rig_m = round(s3["routes"]["rigorous"]["gva_mult"], 3)
    s3_rig_p = round(s3["routes"]["rigorous"]["retention_pct"], 2)
    s3_hur_m = round(s3["routes"]["hurried"]["gva_mult"], 3)
    s3_hur_p = round(s3["routes"]["hurried"]["retention_pct"], 2)
    s3_dir_m = round(s3["routes"]["direct"]["gva_mult"], 3)
    s3_dir_p = round(s3["routes"]["direct"]["retention_pct"], 2)
    s3_gmm_m = round(s3["variants"]["Decorr_GMM_Corr"]["gva_mult"], 3)
    s3_gmm_p = round(s3["variants"]["Decorr_GMM_Corr"]["retention_pct"], 2)
    s3_fd_m = round(s3["variants"]["Leontief_MLE_FirstDiff"]["gva_mult"], 3)
    s3_fd_p = round(s3["variants"]["Leontief_MLE_FirstDiff"]["retention_pct"], 2)
    s3_rms_g = round(s3["diagnostics"]["rms_gold"], 4)
    s3_rms_r = round(s3["diagnostics"]["rms_rigorous"], 4)
    s3_rms_h = round(s3["diagnostics"]["rms_hurried"], 4)

    hv = s1["historical_validation"]
    hv_ln = hv["backcast_2025_fit"]["lognormal_mxl"]
    hv_sp = hv["backcast_2025_fit"]["spline_ppml"]
    hv_tn = hv["backcast_2025_fit"]["tanner_ppml"]
    hv_ex = hv["backcast_2025_fit"]["exp_ppml"]
    hv_ll = hv["backcast_2025_fit"]["unconstrained_loglog_fe"]
    hv_oos_ln = hv["oos_2022_to_2025"]["lognormal_mxl"]
    hv_oos_sp = hv["oos_2022_to_2025"]["spline_ppml"]
    hv_pool = hv["pooled_2022_2025_lognormal_mxl"]

    lines = [
        "## Tags",
        "",
        "Domain: Urban & Regional Science (Accessibility, agglomeration & location analysis)",
        "Task type: Accessibility, agglomeration & location analysis",
        "Analysis type: Opportunity Sizing & Decision Support",
        "",
        "## Final Recommendation",
        "",
        "Authorize Plan P2-Standard (Core Rail plus Outer Express BRT Feeder, Standard Commercial-Anchor TOD Land-Value Capture, and 6-Year Standard National Co-Financing over 2027-2032) for the Rijn-Schie metropolitan Deltalijn corridor, rejecting Full Dual-Branch Heavy Rail, Deficit-Grant Required TOD, and an Accelerated 4-Year Growth Bond. Across the three independent spatial appraisals, 2030 Outer Polder Branch daily commuting rises by 46.58 thousand commuters per day with 9.559 thousand metropolitan daily commute-hours saved, placing the corridor inside the 35.0 to 58.0 thousand Express BRT band. Dedicated Commercial-Office station-precinct land value rises by 222.7 percent (with dedicated Residential station-hub land value at EUR 1,036 per square meter), clearing the 190.0 to 260.0 percent Standard TOD Land-Value Capture band, while the Deltalijn Type-I regional gross value added multiplier reaches 1.488 (at 28.78 percent programme-weighted local supply retention), sitting squarely inside the 1.26 to 1.59 6-Year Standard National Co-Financing band.",
        "",
        *_build_stump_block(f),
        "## Supplementary Questions",
        "",
        "### deltalijn_spatial_appraisal.xlsx",
        "",
        "Six-tab linked spatial appraisal workbook connecting the 2030 commuting redistribution model, station-precinct competing-bid land-value model, metropolitan open-economy input-output model, and 2027-2032 capital phasing trajectory into the executive Plan P2-Standard authorization.",
        "",
        f"1. **2030 Outer Polder Branch daily commuting gain and metropolitan daily travel-time savings:**",
        f"   a. 2030 Core-to-Outer Polder Branch incremental daily commuting gain: {m1:.2f} thousand commuters per day (band {m1_lo:.2f} to {m1_hi:.2f} thousand per day).",
        f"   b. Metropolitan daily commute-hours saved across all 48 employment hubs: {f1b:.3f} thousand hours per day (band {f1b_lo:.3f} to {f1b_hi:.3f} thousand hours per day).",
        "",
        f"2. **Dedicated station-precinct TOD land-value estimates (exclusionary single-use zoning):**",
        f"   a. Dedicated Commercial-Office TOD percentage land-value uplift from pre-rail to post-rail accessibility: {m2:.1f} percent (band {m2_lo:.1f} to {m2_hi:.1f} percent).",
        f"   b. Dedicated Residential station-hub arithmetic expected land value: EUR {f2b:,.0f} per square meter (band EUR {f2b_lo:,.0f} to EUR {f2b_hi:,.0f} per square meter).",
        "",
        f"3. **Metropolitan Type-I regional gross value added multiplier and local supply retention:**",
        f"   a. Deltalijn Type-I regional gross value added multiplier: {m3:.3f} EUR per EUR of direct programme GVA (band {m3_lo:.3f} to {m3_hi:.3f}).",
        f"   b. Programme-weighted local supply retention across the eight Eurostat NACE sectors: {f3b:.2f} percent (band {f3b_lo:.2f} to {f3b_hi:.2f} percent).",
        "",
        "### deltalijn_phasing_forecast.csv",
        "",
        f"Six-row annual 2027-2032 Plan P2-Standard phasing schedule aligning EUR {comb['total_capex_eur_m']:,.1f} million direct capital expenditure, {f['evaluation_constants']['national_grant_pct']} percent national co-financing, annual Type-I regional GVA, indicative office LVC inflows, and the committed 2030 spatial benchmark figures.",
        "",
        "### deltalijn_board_briefing.pptx",
        "",
        "Six-slide executive briefing opening on the Plan P2-Standard authorization with charts comparing mixed-logit commuting capture, competing-bid station land-value uplift, open-economy sector supply retention, and the 2027-2032 capital phasing curve.",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: 2030 Outer Polder Branch commuting redistribution and metropolitan daily travel-time savings",
        "",
        f"1. Query `deltalijn_mobility_network.sqlite` (`employment_hubs`, `residential_wards`, `commuting_od_flows_2025`, `peak_travel_times_2025_2030`, and `historical_commuting_2022`) to assemble the {ac['hubs']} employment hubs ({ac['core_hubs']} Rotterdam-Delft-Haaglanden core hubs), {ac['wards']} residential wards ({ac['outer_wards']} clustered Outer Polder Branch wards), {ac['od_pairs']:,} origin-destination pairs, {ac['total_daily_commuters_2025']:,} daily weekday commuters (2025 baseline core-to-outer flow {s1_base:.2f} thousand commuters per day), and the {hv['upgraded_pairs']} upgraded 2022-2025 timetable acceleration pairs (observed net shift +{hv['obs_upg_gain_k']:.2f} thousand commuters per day). Hold 2025 hub employment fixed while residential ward totals respond freely and retain peak door-to-door rail and transit-equivalent travel times per `rsmsa_deltalijn_spatial_planning_framework.pdf` Section 2.1, setting aside off-peak highway road times and excluding the recreational bicycle counter and listed-monument files per Section 1.4.",
        f"2. Test homogeneous Independence-of-Irrelevant-Alternatives gravity specifications against both the 2025 flow matrix and the Section 2.3 2022-2025 timetable acceleration benchmark: an 8-basis cubic-spline PPML with full hub and ward fixed effects achieves R^2 of {s1_r2:.3f} on 2025 counts and exact origin-destination margin closure, yet projects {s1_spl_g:.2f} thousand commuters per day onto the Outer Polder Branch and {s1_spl_h:.3f} thousand daily commute-hours saved (Tanner-Gamma PPML gives {s1_tan_g:.2f} thousand per day and {s1_tan_h:.3f} thousand hours; exponential PPML gives {s1_exp_g:.2f} thousand per day and {s1_exp_h:.3f} thousand hours). On the {hv['upgraded_pairs']} upgraded 2022-2025 OD pairs, homogeneous IIA models produce large pair-level shift errors (RMSE {hv_sp['upg_rmse']:.2f} and R^2 {hv_sp['upg_r2']:.4f} for cubic-spline PPML; {hv_tn['upg_rmse']:.2f} for Tanner-Gamma; {hv_ex['upg_rmse']:.2f} for exponential; {hv_ll['upg_rmse']:.2f} for unconstrained log-log FE), and regressing close-pair 2025 log-flow residuals (pairs under 18 minutes with over 5 commuters) on log competing close-alternative mass `log(sum_{{k != j}} exp(-T_{{ik}}/10))` exposes a systematic absolute choice-set congestion slope of {s1_cr:.4f} (signed -{s1_cr:.4f}) under cubic-spline PPML, confirming that IIA violates substitution across clustered wards.",
        f"3. Fit an origin-constrained 20-node Gauss-Hermite LogNormal random-coefficient mixed-logit destination-choice model with ward fixed effects over the 2025 network, recovering log-travel-disutility mean {s1['diagnostics']['mu_b']:.4f} and dispersion {s1['diagnostics']['sig_b']:.4f}. Accounting for continuous worker heterogeneity in travel-time aversion cuts 2022-2025 upgraded-pair shift RMSE from {hv_sp['upg_rmse']:.2f} to {hv_ln['upg_rmse']:.2f} (R^2 {hv_ln['upg_r2']:.4f}; strict 2022-to-2025 out-of-sample RMSE {hv_oos_ln['upg_rmse']:.2f} versus {hv_oos_sp['upg_rmse']:.2f} for cubic-spline PPML), improves 2025 log-likelihood by {s1_nll_gain:,.1f} nats over cubic-spline PPML, and collapses the absolute choice-set congestion residual slope from {s1_cr:.4f} to {s1_cg:.4f}.",
        f"4. Integrate 2030 rapid-rail choice probabilities over the fitted preference distribution while holding 2025 hub employment fixed to compute incremental daily commuters from the 22 core hubs to the 6 Outer Polder Branch wards ({m1:.2f} thousand per day) and total expected weekday travel-time reduction across all 48 hubs and 30 wards ({f1b:.3f} thousand hours per day). Fitting jointly across the pooled 2022 and 2025 OD matrices confirms the same forecast ({hv_pool['gain_k']:.2f} thousand commuters per day and {hv_pool['hrs_k']:.3f} thousand hours per day).",
        f"5. Result: 2030 Core-to-Outer Polder Branch daily commuting gain is {m1:.2f} thousand commuters per day (band {m1_lo:.2f} to {m1_hi:.2f} thousand per day) and metropolitan daily commute-hours saved are {f1b:.3f} thousand hours per day (band {f1b_lo:.3f} to {f1b_hi:.3f} thousand hours per day).",
        "",
        "### Independent step 2: Dedicated transit-oriented station-precinct land-value capture",
        "",
        f"1. Parse `zuid_holland_mixed_use_parcel_sales.csv` using semicolon field delimiters and European comma decimals to load all {ac['parcel_sales']:,} unrestricted 2020-2025 mixed-use land auction records ({s2['diagnostics']['n_office']:,} Commercial Office, {s2['diagnostics']['n_logistics']:,} Logistics, and {s2['diagnostics']['n_residential']:,} Residential closings). Convert the {ac['legacy_are_rows']} pre-2021 Dutch are records to EUR per square meter by dividing reported price by {f['evaluation_constants']['are_to_sqm']} per `rsmsa_deltalijn_spatial_planning_framework.pdf` Section 3.3, and load the target accessibility coordinates and reference parcel profile from `deltalijn_station_precinct_zoning_plan.json`.",
        f"2. Test standard hedonic pricing models on the observed mixed-use sales: stratified linear hedonic OLS estimates dedicated Commercial-Office TOD uplift at {s2_hur_u:.1f} percent and dedicated Residential station-hub land value at EUR {s2_hur_r:,.0f} per square meter, while all-feature hedonic OLS with quadratic accessibility (log_access_index^2) shifts them to {s2_rig_u:.1f} percent and EUR {s2_rig_r:,.0f} per square meter. Inspecting that observed Office regression reveals highly significant positive coefficients on Logistics-only heavy-freight bay clearance (t = {s2_tz1:.1f}) and Residential-only canal-park and school frontage (t = {s2_tz2:.1f}, mean cross-sector leakage {s2_fr:.4f}), proving that observed auction clearing prices sit on the upper envelope of competing sector bids rather than unconditional single-use bid functions.",
        f"3. Maximize the 15-parameter three-sector Alonso competing-bid maximum-order-statistic Normal log-likelihood jointly across Office, Logistics, and Residential transactions using each sector's own physical attribute as its exclusion shifter (fiber trunk grade for Office, freight bay clearance for Logistics, park and school frontage for Residential). This recovers an unconditional Office accessibility slope of {s2['params']['office']['b']:.4f} and Residential parameters (intercept {s2['params']['residential']['a']:.4f}, slope {s2['params']['residential']['b']:.4f}, lot frontage {s2['params']['residential']['g']:.4f}, park frontage {s2['params']['residential']['z']:.4f}, log-dispersion {s2['params']['residential']['sig']:.4f}), collapsing cross-sector exclusion leakage inside latent Office valuation from {s2_fr:.4f} to {s2_fg:.4f}.",
        f"4. Evaluate exclusionary single-use Office TOD percentage uplift from log accessibility {f['evaluation_constants']['A_pre']:.2f} to {f['evaluation_constants']['A_post']:.2f} per Section 3.1 ({m2:.1f} percent) and arithmetic expected Residential station-hub land value at log accessibility {f['evaluation_constants']['A_hub']:.2f} with reference frontage {f['evaluation_constants']['X_ref']:.2f} and park-school score {f['evaluation_constants']['Z2_ref']:.2f} per Section 3.2 (EUR {f2b:,.0f} per square meter).",
        f"5. Result: Dedicated Commercial-Office TOD land-value uplift is {m2:.1f} percent (band {m2_lo:.1f} to {m2_hi:.1f} percent) and dedicated Residential station-hub expected land value is EUR {f2b:,.0f} per square meter (band EUR {f2b_lo:,.0f} to EUR {f2b_hi:,.0f} per square meter).",
        "",
        "### Independent step 3: Metropolitan input-output cross-hauling and regional GVA multiplier",
        "",
        f"1. Load the 8-sector Eurostat NACE national technical coefficient matrix, value-added shares, Zuid-Holland regional employment share (22.0 percent of national FTE), Location Quotients, and EUR {comb['total_capex_eur_m']:,.1f} million Deltalijn direct demand weights from `cbs_national_io_and_accounts.xlsx`, together with `zuid_holland_subzone_directory.tsv` and `nl_macro_business_cycle_index.tsv`. Per `rsmsa_deltalijn_spatial_planning_framework.pdf` Section 4.2, RSMSA regional purchase coefficients measure observed metropolitan supply retention empirically from `regional_subzone_sector_output_panel.csv` rather than non-survey proxies imputed from regional employment ratios or location quotients; filter the {ac['panel_raw_rows']:,} raw panel rows strictly to the latest `DEFINITIVE` CBS vintage per Section 4.3, dropping {ac['panel_provisional_rows']:,} superseded `PROVISIONAL` rows to recover the balanced {ac['panel_definitive_rows']:,}-row panel across 48 Zuid-Holland sub-regions, {f['evaluation_constants']['n_quarters']} closed quarters (2013Q2 to 2025Q3), and 8 NACE sectors.",
        f"2. Apply two-way sub-region and quarter demeaning to remove permanent municipal level differences and the common national business cycle, and benchmark standard regionalization methods against the demeaned sectoral covariance matrix: non-survey Simple Location Quotients yield a {s3_dir_m:.3f} Type-I GVA multiplier ({s3_dir_p:.2f} percent retention), non-survey Flegg Location Quotients at delta 0.25 yield {s3_hur_m:.3f} ({s3_hur_p:.2f} percent retention), and equation-by-equation intermediate-demand OLS excluding diagonal self-flows on the demeaned panel yields {s3_rig_m:.3f} ({s3_rig_p:.2f} percent retention). Checking the implied structural demand shocks across all 28 off-diagonal sector pairs shows large residual cross-sector correlation under FLQ ({s3_rms_h:.4f} RMS) and equation-by-equation OLS ({s3_rms_r:.4f} RMS) because location quotients ignore intra-sector cross-hauling while equation-by-equation OLS omits simultaneous Leontief feedback.",
        f"3. Maximize the full-information Gaussian Leontief precision-matrix log-likelihood retaining the exact simultaneous-equations Jacobian term `2 * log det(I - diag(r) A_nat)` over bounded sector regional purchase coefficients `r_k` in `[0.02, 1.00]`. This recovers asymmetric open-economy retention ranging from {f['rpc_bounds_pct']['tradable_min_pct']:.1f} to {f['rpc_bounds_pct']['tradable_max_pct']:.1f} percent across the four tradable capital and corridor sectors (Civil and Rail, Rail Equipment, Freight Logistics, Energy Grid) versus {f['rpc_bounds_pct']['local_min_pct']:.1f} to {f['rpc_bounds_pct']['local_max_pct']:.1f} percent across local urban building, professional services, real estate, and retail, lowering off-diagonal shock RMS correlation from {s3_rms_r:.4f} to {s3_rms_g:.4f}.",
        f"4. Invert `(I - diag(r_hat) A_nat)` and evaluate the Deltalijn Type-I regional GVA multiplier per Section 4.1 ({m3:.3f} EUR per EUR of direct programme GVA, generating EUR {comb['total_type1_regional_gva_eur_m']:,.1f} million total Type-I regional GVA on EUR {comb['total_direct_gva_eur_m']:,.1f} million direct GVA) and programme-weighted local supply retention per Section 4.2 ({f3b:.2f} percent).",
        f"5. Result: Deltalijn Type-I regional gross value added multiplier is {m3:.3f} (band {m3_lo:.3f} to {m3_hi:.3f}) and programme-weighted local supply retention is {f3b:.2f} percent (band {f3b_lo:.2f} to {f3b_hi:.2f} percent).",
        "",
        "### Combine",
        "",
        f"Mapping each independent spatial benchmark into the `rsmsa_deltalijn_spatial_planning_framework.pdf` Section 1.2 statutory matrix yields Band 1 across all three tracks: 2030 Outer Polder Branch commuting gain of {m1:.2f} thousand per day sits inside 35.0 to 58.0 thousand (selecting Core Rail plus Outer Express BRT Feeder over Full Dual-Branch Heavy Rail by an {f['threshold_margins']['M1_below_upper']:.2f} thousand per day margin), dedicated Commercial-Office TOD uplift of {m2:.1f} percent sits inside 190.0 to 260.0 percent (selecting Standard Commercial-Anchor TOD Land-Value Capture over Deficit-Grant TOD by a {f['threshold_margins']['M2_above_lower']:.1f} percentage point margin), and the Deltalijn Type-I regional GVA multiplier of {m3:.3f} sits inside 1.26 to 1.59 (selecting 6-Year Standard National Co-Financing 2027-2032 over an Accelerated 4-Year Growth Bond by a {f['threshold_margins']['M3_below_upper']:.3f} margin). Together, the ordered band profile (1, 1, 1) authorizes **Plan P2-Standard**, phasing EUR {comb['total_capex_eur_m']:,.1f} million of direct capital across 2027-2032 (EUR {comb['total_national_cofinancing_eur_m']:,.1f} million national grant and EUR {comb['total_regional_share_eur_m']:,.1f} million regional-municipal share) with EUR {comb['total_type1_regional_gva_eur_m']:,.1f} million cumulative Type-I regional GVA and EUR {comb['indicative_office_lvc_eur_m']:,.1f} million in indicative commercial-office LVC inflows. Failing to resolve non-IIA commuting substitution, mixed-use auction selection, or regional cross-hauling moves its respective benchmark cleanly across a statutory boundary and selects an unsustainable heavy-rail, deficit-grant, or accelerated-bond plan.",
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        f"1. Four-class discrete Latent-Class destination-choice logit for commuting redistribution: estimates 2030 Outer Polder Branch gain at {s1_lc4_g:.2f} thousand commuters per day and metropolitan daily travel-time savings at {s1_lc4_h:.3f} thousand hours per day (inside the Step 1 bands), keeping the authorization on Plan P2-Standard.",
        f"2. Pooled 2022 and 2025 20-node Gauss-Hermite LogNormal mixed-logit estimation across both timetable snapshots (and Gamma mixed logit at {s1_gam_g:.2f} thousand commuters per day and {s1_gam_h:.3f} thousand hours): estimates 2030 Outer Polder Branch gain at {hv_pool['gain_k']:.2f} thousand commuters per day and metropolitan daily travel-time savings at {hv_pool['hrs_k']:.3f} thousand hours per day (inside the Step 1 bands), keeping the authorization on Plan P2-Standard.",
        f"3. Correlated trivariate-Normal Alonso competing-bid maximum likelihood for station land values: estimates dedicated Commercial-Office TOD uplift at {s2_cor_u:.1f} percent and dedicated Residential station-hub land value at EUR {s2_cor_r:,.0f} per square meter (inside the Step 2 bands), keeping the authorization on Plan P2-Standard.",
        f"4. Dahl (2002) degree-2 multinomial selection control function for station land values: estimates dedicated Commercial-Office TOD uplift at {s2_dhl_u:.1f} percent and dedicated Residential station-hub land value at EUR {s2_dhl_r:,.0f} per square meter (inside the Step 2 bands), keeping the authorization on Plan P2-Standard.",
        f"5. Off-diagonal structural shock decorrelation GMM for regional input-output cross-hauling: estimates the Deltalijn Type-I regional GVA multiplier at {s3_gmm_m:.3f} and programme-weighted local supply retention at {s3_gmm_p:.2f} percent (inside the Step 3 bands), keeping the authorization on Plan P2-Standard.",
        f"6. Quarter-demeaned first-differenced Leontief precision-matrix maximum likelihood (eliminating sub-region fixed effects by quarterly differencing and the common national business cycle by quarter demeaning): estimates the Type-I regional GVA multiplier at {s3_fd_m:.3f} and programme-weighted local supply retention at {s3_fd_p:.2f} percent (inside the Step 3 bands), keeping the authorization on Plan P2-Standard.",
        "",
        "Tempting wrong approaches:",
        f"1. Textbook flexible IIA gravity, all-feature hedonic regression, and equation-by-equation regional output OLS (8-basis cubic-spline PPML filing {s1_spl_g:.2f} thousand commuters per day and {s1_spl_h:.3f} thousand hours saved, all-feature hedonic OLS with quadratic accessibility (log_access_index^2) filing {s2_rig_u:.1f} percent Office uplift and EUR {s2_rig_r:,.0f} per square meter Residential hub value, and equation-by-equation intermediate-demand OLS filing a {s3_rig_m:.3f} GVA multiplier and {s3_rig_p:.2f} percent retention): authorizes hybrid Plan P3-0-2 (Full Dual-Branch Heavy Rail, Deficit-Grant TOD, and Accelerated 4-Year Growth Bond). Ruled out by the Charter and archive checks: on the {hv['upgraded_pairs']} upgraded 2022-2025 timetable acceleration pairs (Charter Section 2.3), cubic-spline PPML leaves pair-shift RMSE {hv_sp['upg_rmse']:.2f} (R^2 {hv_sp['upg_r2']:.4f}) versus {hv_ln['upg_rmse']:.2f} (R^2 {hv_ln['upg_r2']:.4f}) for mixed logit alongside a {s1_cr:.4f} choice-set congestion slope and {s1_nll_gain:,.1f}-nat log-likelihood deficit; `zuid_holland_mixed_use_parcel_sales.csv` shows cross-sector exclusion-shifter leakage of {s2_fr:.4f} (t = {s2_tz1:.1f} and t = {s2_tz2:.1f}) inside observed Office sales; and `regional_subzone_sector_output_panel.csv` shows {s3_rms_r:.4f} RMS off-diagonal shock correlation under equation-by-equation OLS (composite structural error {inv['ratio_rigorous_vs_golden']:.1f}x the structural model).",
        f"2. Unconstrained log-log elasticity pivots, doubly-constrained matrix rebalancing, standard parametric gravity, stratified hedonic OLS, and non-survey Flegg Location Quotient regionalization (Tanner-Gamma PPML filing {s1_tan_g:.2f} thousand commuters per day, stratified linear hedonic OLS filing {s2_hur_u:.1f} percent Office uplift and EUR {s2_hur_r:,.0f} per square meter Residential value, and FLQ at delta 0.25 filing a {s3_hur_m:.3f} GVA multiplier and {s3_hur_p:.2f} percent retention): authorizes Plan P3-0-2 (or Band 0 mode under doubly-constrained IPF) instead of Plan P2-Standard. Charter Section 2.1 pins fixed 2025 hub employment with freely adjusting ward totals (ruling out unconstrained log-log pivots and doubly-constrained IPF) while Section 2.3 historical acceleration RMSE ({hv_tn['upg_rmse']:.2f} for Tanner-Gamma and {hv_ll['upg_rmse']:.2f} for unconstrained log-log FE versus {hv_ln['upg_rmse']:.2f} for mixed logit) rules out IIA gravity; Charter Section 4.2 defines regional purchase coefficients empirically from the CBS sub-regional output panel rather than non-survey employment ratios or location quotients, reinforced by the composite structural violation ({inv['composite_hurried']:.4f} versus {inv['composite_golden']:.4f}, or {inv['ratio_hurried_vs_golden']:.1f}x higher).",
        "",
    ]

    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md"
    out_path = os.path.join(TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return out_path


if __name__ == "__main__":
    p = write_submission()
    print(f"WRITEUP OK: {p}")
