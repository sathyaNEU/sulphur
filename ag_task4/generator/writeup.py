#!/usr/bin/env python3
"""Generate ag_task4/submission.md programmatically from generator/figures.json (architecture v4).

Strict compliance with submission-writeup, steps_block_check.py, figures_check.py,
and anti-templating-audit-2026-12-13.md:
  - Exact heading order: Tags, Final Recommendation, [How is each model stumped? when runs/run1.md exists],
    Supplementary Questions, Step-by-Step, Alternative Answers / Paths.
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
    """Populated during /triage-runs once a v4 platform response is saved in ag_task4/runs/run1.md."""
    run1_path = os.path.join(TASK_DIR, "runs", "run1.md")
    if not os.path.exists(run1_path):
        return []
    return []


def write_submission():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as fh:
        f = json.load(fh)

    s1, s2, s3 = f["step1"], f["step2"], f["step3"]
    ac = f["assembly_counts"]
    inv = f["structural_invariants"]
    comb = f["combine_totals"]

    m1 = f["F1a_outer_gain_k"]
    m1_lo, m1_hi = f["F1a_band"]
    f1b = f["F1b_suburban_relief_k"]
    f1b_lo, f1b_hi = f["F1b_band"]

    m2 = f["F2a_office_uplift_pct"]
    m2_lo, m2_hi = f["F2a_band"]
    f2b = f["F2b_res_tod_hub_eur"]
    f2b_lo, f2b_hi = f["F2b_band"]

    m3 = f["F3a_regional_gva_mult"]
    m3_lo, m3_hi = f["F3a_band"]
    f3b = f["F3b_prog_retention_pct"]
    f3b_lo, f3b_hi = f["F3b_band"]

    # Step 1 rounded numbers (all from figures.json)
    s1_spl_g = round(s1["routes"]["rigorous"]["gain_k"], 2)
    s1_spl_s = round(s1["routes"]["rigorous"]["sub_k"], 2)
    s1_tan_g = round(s1["routes"]["hurried"]["gain_k"], 2)
    s1_tan_s = round(s1["routes"]["hurried"]["sub_k"], 2)
    s1_exp_g = round(s1["routes"]["direct"]["gain_k"], 2)
    s1_exp_s = round(s1["routes"]["direct"]["sub_k"], 2)
    s1_powp_g = round(s1["routes"]["pow_pivot"]["gain_k"], 2)
    s1_powp_s = round(s1["routes"]["pow_pivot"]["sub_k"], 2)
    s1_lc4_g = round(s1["variants"]["LatentClass_K4"]["gain_k"], 2)
    s1_lc4_s = round(s1["variants"]["LatentClass_K4"]["sub_k"], 2)
    s1_gam_g = round(s1["variants"]["Gamma_ML"]["gain_k"], 2)
    s1_gam_s = round(s1["variants"]["Gamma_ML"]["sub_k"], 2)
    s1_nll_gain = round(s1["diagnostics"]["nll_gain_over_spline"], 1)
    s1_r2 = round(s1["diagnostics"]["spline_r2"], 3)
    s1_cg = round(s1["diagnostics"]["cong_slope_gold"], 4)
    s1_cr = round(s1["diagnostics"]["cong_slope_rigorous"], 4)
    s1_base_out = round(s1["diagnostics"]["base_outer_k"], 2)
    s1_base_sub = round(s1["diagnostics"]["base_sub_k"], 2)

    hv = s1["historical_validation"]
    hv_ln = hv["backcast_2025_fit"]["lognormal_mxl"]
    hv_sp = hv["backcast_2025_fit"]["spline_ppml"]
    hv_tn = hv["backcast_2025_fit"]["tanner_ppml"]
    hv_pp = hv["backcast_2025_fit"]["power_pivot"]
    hv_ex = hv["backcast_2025_fit"]["exp_ppml"]
    hv_ll = hv["backcast_2025_fit"]["unconstrained_loglog_fe"]
    hv_oos_ln = hv["oos_2022_to_2025"]["lognormal_mxl"]
    hv_oos_sp = hv["oos_2022_to_2025"]["spline_ppml"]
    hv_pool = hv["pooled_2022_2025_lognormal_mxl"]

    # Step 2 rounded numbers (all from figures.json)
    s2_dir_u = round(s2["routes"]["direct"]["up_pct"], 1)
    s2_dir_r = round(s2["routes"]["direct"]["res_eur"], 0)
    s2_hur_u = round(s2["routes"]["hurried"]["up_pct"], 1)
    s2_hur_r = round(s2["routes"]["hurried"]["res_eur"], 0)
    s2_rig_u = round(s2["routes"]["rigorous"]["up_pct"], 1)
    s2_rig_r = round(s2["routes"]["rigorous"]["res_eur"], 0)
    s2_h2o_u = round(s2["routes"]["cutoff"]["up_pct"], 1)
    s2_h2o_r = round(s2["routes"]["cutoff"]["res_eur"], 0)
    s2_all_u = round(s2["variants"]["AscAuction_Normal_AllCovs"]["up_pct"], 1)
    s2_all_r = round(s2["variants"]["AscAuction_Normal_AllCovs"]["res_eur"], 0)
    s2_cor_u = round(s2["variants"]["AscAuction_Corr1Factor"]["up_pct"], 1)
    s2_cor_r = round(s2["variants"]["AscAuction_Corr1Factor"]["res_eur"], 0)
    s2_fg = round(s2["diagnostics"]["falsif_gold"], 4)
    s2_fd = round(s2["diagnostics"]["falsif_direct"], 4)
    s2_fh = round(s2["diagnostics"]["falsif_hurried"], 4)
    s2_fr = round(s2["diagnostics"]["falsif_rigorous"], 4)
    s2_dll = round(s2["diagnostics"]["delta_ll_asc_vs_fp"], 1)
    s2_tz1 = round(s2["diagnostics"]["t_z1_office_ols"], 1)
    s2_tz2 = round(s2["diagnostics"]["t_z2_office_ols"], 1)

    # Step 3 rounded numbers (all from figures.json)
    s3_dir_m = round(s3["routes"]["direct"]["gva_mult"], 3)
    s3_dir_p = round(s3["routes"]["direct"]["retention_pct"], 2)
    s3_hur_m = round(s3["routes"]["hurried"]["gva_mult"], 3)
    s3_hur_p = round(s3["routes"]["hurried"]["retention_pct"], 2)
    s3_rig_m = round(s3["routes"]["rigorous"]["gva_mult"], 3)
    s3_rig_p = round(s3["routes"]["rigorous"]["retention_pct"], 2)
    s3_flq_m = round(s3["routes"]["cutoff"]["gva_mult"], 3)
    s3_flq_p = round(s3["routes"]["cutoff"]["retention_pct"], 2)
    s3_eq_m = round(s3["routes"]["cutoff_eq_ols"]["gva_mult"], 3)
    s3_eq_p = round(s3["routes"]["cutoff_eq_ols"]["retention_pct"], 2)
    s3_gmm_m = round(s3["variants"]["Decorr_GMM_Corr"]["gva_mult"], 3)
    s3_gmm_p = round(s3["variants"]["Decorr_GMM_Corr"]["retention_pct"], 2)
    s3_fd_m = round(s3["variants"]["Leontief_MLE_FirstDiff"]["gva_mult"], 3)
    s3_fd_p = round(s3["variants"]["Leontief_MLE_FirstDiff"]["retention_pct"], 2)
    s3_rms_g = round(s3["diagnostics"]["rms_gold"], 4)
    s3_rms_r = round(s3["diagnostics"]["rms_rigorous"], 4)
    s3_rms_h = round(s3["diagnostics"]["rms_hurried"], 4)
    s3_rms_f = round(s3["diagnostics"]["rms_flq30"], 4)
    s3_rmsr_r = round(s3["diagnostics"]["rms_ratio_rigorous"], 1)
    s3_rmsr_h = round(s3["diagnostics"]["rms_ratio_hurried"], 1)
    s3_rmsr_f = round(s3["diagnostics"]["rms_ratio_flq30"], 1)
    s3_dll_r = round(s3["diagnostics"]["dll_rigorous"], 1)
    s3_dll_h = round(s3["diagnostics"]["dll_hurried"], 1)
    s3_dll_f = round(s3["diagnostics"]["dll_flq30"], 1)

    lines = [
        "## Tags",
        "",
        "Domain: Urban & Regional Science (Accessibility, agglomeration & location analysis)",
        "Task type: Accessibility, agglomeration & location analysis",
        "Analysis type: Opportunity Sizing & Decision Support",
        "",
        "## Final Recommendation",
        "",
        (
            f"Authorize Plan P2-Standard (Core Rail plus Outer Express BRT Feeder, Standard Commercial-Anchor TOD "
            f"Land-Value Capture, and 6-Year Standard National Co-Financing over 2027-2032) for the Rijn-Schie metropolitan "
            f"Deltalijn corridor, rejecting Full Dual-Branch Heavy Rail, Deficit-Grant Required TOD, and an Accelerated 4-Year "
            f"Growth Bond. Across the three independent spatial appraisals, 2030 Outer Polder Branch daily commuting rises by "
            f"{m1:.2f} thousand commuters per day with {f1b:.2f} thousand daily commuters diverted off the intermediate "
            f"Suburban Ring wards, placing the corridor inside the 35.0 to 58.0 thousand Express BRT band. Dedicated "
            f"Commercial-Office station-precinct land value rises by {m2:.1f} percent (with dedicated Residential station-hub "
            f"land value at EUR {f2b:,.0f} per square meter), clearing the 190.0 to 260.0 percent Standard TOD Land-Value "
            f"Capture band, while the Deltalijn Type-I regional gross value added multiplier reaches {m3:.3f} (at {f3b:.2f} "
            f"percent programme-weighted local supply retention), sitting squarely inside the 1.26 to 1.59 6-Year Standard "
            f"National Co-Financing band."
        ),
        "",
        *_build_stump_block(f),
        "## Supplementary Questions",
        "",
        "### deltalijn_spatial_appraisal.xlsx",
        "",
        "Six-tab linked spatial appraisal workbook connecting the 2030 commuting redistribution model, open ascending station-precinct land-auction valuation model, metropolitan open-economy input-output model, and 2027-2032 capital phasing trajectory into the executive Plan P2-Standard authorization.",
        "",
        "1. **2030 Outer Polder Branch daily commuting gain and Core-to-Suburban Ring daily commuting relief:**",
        f"   a. 2030 Core-to-Outer Polder Branch incremental daily commuting gain: {m1:.2f} thousand commuters per day (band {m1_lo:.2f} to {m1_hi:.2f} thousand per day).",
        f"   b. 2030 Core-to-Suburban Ring daily commuting relief across the 13 intermediate Suburban Ring wards: {f1b:.2f} thousand commuters per day (band {f1b_lo:.2f} to {f1b_hi:.2f} thousand per day).",
        "",
        "2. **Dedicated station-precinct TOD land-value estimates (exclusionary single-use zoning):**",
        f"   a. Dedicated Commercial-Office TOD percentage land-value uplift from pre-rail to post-rail accessibility: {m2:.1f} percent (band {m2_lo:.1f} to {m2_hi:.1f} percent).",
        f"   b. Dedicated Residential station-hub arithmetic expected land value: EUR {f2b:,.0f} per square meter (band EUR {f2b_lo:,.0f} to EUR {f2b_hi:,.0f} per square meter).",
        "",
        "3. **Metropolitan Type-I regional gross value added multiplier and local supply retention:**",
        f"   a. Deltalijn Type-I regional gross value added multiplier: {m3:.3f} EUR per EUR of direct programme GVA (band {m3_lo:.3f} to {m3_hi:.3f}).",
        f"   b. Programme-weighted local supply retention across the eight Eurostat NACE sectors: {f3b:.2f} percent (band {f3b_lo:.2f} to {f3b_hi:.2f} percent).",
        "",
        "### deltalijn_phasing_forecast.csv",
        "",
        f"Six-row annual 2027-2032 Plan P2-Standard phasing schedule aligning EUR {comb['total_capex_eur_m']:,.1f} million direct capital expenditure, {f['evaluation_constants']['national_grant_pct']} percent national co-financing, annual Type-I regional GVA, indicative office LVC inflows, and the committed 2030 spatial benchmark figures.",
        "",
        "### deltalijn_board_briefing.pptx",
        "",
        "Six-slide executive briefing opening on the Plan P2-Standard authorization with charts comparing mixed-logit commuting capture, ascending-auction station land-value uplift, open-economy sector supply retention, and the 2027-2032 capital phasing curve.",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: 2030 Outer Polder Branch commuting redistribution and Suburban Ring relief",
        "",
        f"1. Query `deltalijn_mobility_network.sqlite` (`employment_hubs`, `residential_wards`, `commuting_od_flows_2025`, `peak_travel_times_2025_2030`, and `historical_commuting_2022`) to assemble the {ac['hubs']} employment hubs ({ac['core_hubs']} Rotterdam-Delft-Haaglanden core hubs), {ac['wards']} residential wards ({ac['suburban_wards']} intermediate Suburban Ring wards and {ac['outer_wards']} clustered Outer Polder Branch wards), {ac['od_pairs']:,} origin-destination pairs, {ac['total_daily_commuters_2025']:,} daily weekday commuters (2025 baseline core-to-outer flow {s1_base_out:.2f} thousand per day and baseline core-to-Suburban Ring flow {s1_base_sub:.2f} thousand per day), and the {hv['upgraded_pairs']} upgraded 2022-2025 timetable acceleration pairs (observed net shift +{hv['obs_upg_gain_k']:.2f} thousand commuters per day). Hold 2025 hub employment fixed while residential ward totals respond freely and retain peak door-to-door rail and transit-equivalent travel times per `rsmsa_deltalijn_spatial_planning_framework.pdf` Sections 2.1 and 2.2, setting aside off-peak highway road times and excluding the recreational bicycle counter and listed-monument files per Section 1.4.",
        f"2. Test homogeneous Independence-of-Irrelevant-Alternatives gravity specifications and observed-flow pivots against both the 2025 flow matrix and the Section 2.3 2022-2025 timetable acceleration benchmark: an 8-basis cubic-spline PPML (five quantile interior knots at the 15th, 30th, 50th, 70th, and 85th travel-time percentiles) with full hub and ward fixed effects achieves R^2 of {s1_r2:.3f} on 2025 counts and exact origin-destination margin closure, yet projects {s1_spl_g:.2f} thousand commuters per day onto the Outer Polder Branch and {s1_spl_s:.2f} thousand daily Suburban Ring relief (Tanner-Gamma PPML gives {s1_tan_g:.2f} thousand gain and {s1_tan_s:.2f} thousand relief; exponential PPML gives {s1_exp_g:.2f} thousand gain and {s1_exp_s:.2f} thousand relief; observed-2025-flow power-law pivoting gives {s1_powp_g:.2f} thousand gain and {s1_powp_s:.2f} thousand relief). On the {hv['upgraded_pairs']} upgraded 2022-2025 OD pairs, homogeneous IIA models and pivots produce large pair-level shift errors (RMSE {hv_sp['upg_rmse']:.2f} and R^2 {hv_sp['upg_r2']:.4f} for cubic-spline PPML; {hv_tn['upg_rmse']:.2f} for Tanner-Gamma; forward 2022-to-2025 pivot RMSE {hv_pp['upg_rmse']:.2f} for the power-law pivot; {hv_ex['upg_rmse']:.2f} for exponential; {hv_ll['upg_rmse']:.2f} for unconstrained log-log FE), and regressing close-pair 2025 log-flow residuals (pairs under 18 minutes with over 5 commuters) on log competing close-alternative mass `log(sum_{{k != j}} exp(-T_{{ik}}/10))` exposes a systematic absolute choice-set congestion slope of {s1_cr:.4f} (signed -{s1_cr:.4f}) under cubic-spline PPML, confirming that IIA violates substitution across clustered wards.",
        f"3. Fit an origin-constrained 20-node Gauss-Hermite LogNormal random-coefficient mixed-logit destination-choice model with ward fixed effects over the 2025 network, recovering log-travel-disutility mean {s1['diagnostics']['mu_b']:.4f} and dispersion {s1['diagnostics']['sig_b']:.4f}. Accounting for continuous worker heterogeneity in travel-time aversion cuts 2022-2025 upgraded-pair shift RMSE from {hv_sp['upg_rmse']:.2f} to {hv_ln['upg_rmse']:.2f} (R^2 {hv_ln['upg_r2']:.4f}; strict 2022-to-2025 out-of-sample RMSE {hv_oos_ln['upg_rmse']:.2f} versus {hv_oos_sp['upg_rmse']:.2f} for cubic-spline PPML), improves 2025 log-likelihood by {s1_nll_gain:,.1f} nats over cubic-spline PPML, and collapses the absolute choice-set congestion residual slope from {s1_cr:.4f} to {s1_cg:.4f}.",
        f"4. Integrate 2030 rapid-rail choice probabilities over the fitted preference distribution while holding 2025 hub employment fixed to compute incremental daily commuters from the 22 core hubs to the 6 Outer Polder Branch wards ({m1:.2f} thousand per day) and net daily commuter relief from the 22 core hubs to the 13 intermediate Suburban Ring wards ({f1b:.2f} thousand per day). Fitting jointly across the pooled 2022 and 2025 OD matrices confirms the same forecast ({hv_pool['gain_k']:.2f} thousand gain and {hv_pool['sub_k']:.2f} thousand Suburban Ring relief).",
        f"5. Result: 2030 Core-to-Outer Polder Branch daily commuting gain is {m1:.2f} thousand commuters per day (band {m1_lo:.2f} to {m1_hi:.2f} thousand per day) and 2030 Core-to-Suburban Ring daily commuting relief is {f1b:.2f} thousand commuters per day (band {f1b_lo:.2f} to {f1b_hi:.2f} thousand per day).",
        "",
        "### Independent step 2: Dedicated station-precinct TOD land-value recovery from open ascending auctions",
        "",
        f"1. Parse `zuid_holland_mixed_use_parcel_sales.csv` using semicolon field delimiters and European comma decimals to load all {ac['parcel_sales']:,} unrestricted 2020-2025 mixed-use municipal open ascending auction closings (`openbare veiling bij opbod`: {s2['diagnostics']['n_office']:,} Commercial Office, {s2['diagnostics']['n_logistics']:,} Logistics, and {s2['diagnostics']['n_residential']:,} Residential winners). Convert the {ac['legacy_are_rows']} pre-2021 Dutch are records to EUR per square meter by dividing reported price by {f['evaluation_constants']['are_to_sqm']} per `rsmsa_deltalijn_spatial_planning_framework.pdf` Section 3.3, and load the target accessibility coordinates and reference parcel profile from `deltalijn_station_precinct_zoning_plan.json`.",
        f"2. Test models that treat recorded closing prices as the winning developer's private valuation: stratified linear hedonic OLS estimates dedicated Commercial-Office TOD uplift at {s2_dir_u:.1f} percent and dedicated Residential station-hub land value at EUR {s2_dir_r:,.0f} per square meter; bivariate-normal Binary Heckman maximum likelihood collapses Office uplift to {s2_hur_u:.1f} percent (EUR {s2_hur_r:,.0f} per square meter Residential; two-step Binary Heckman with own-sector exclusions gives {s2_h2o_u:.1f} percent and EUR {s2_h2o_r:,.0f}); and three-sector first-price maximum-order-statistic MLE gives {s2_rig_u:.1f} percent and EUR {s2_rig_r:,.0f} per square meter. Inspecting observed Office-winning prices exposes massive positive slopes on Logistics-only heavy-freight bay clearance (t = {s2_tz1:.1f}) and Residential-only park-school frontage (t = {s2_tz2:.1f}, mean cross-sector leakage {s2_fd:.4f} in OLS, {s2_fh:.4f} in Binary Heckman ML, and {s2_fr:.4f} in first-price MLE) because under open ascending auctions (`openbare veiling bij opbod`, Charter Section 3.3) bidding stops at the withdrawal price of the final competing bidder (the second-order statistic `B_(2)`), so Office closing prices directly measure Logistics and Residential runner-up valuations rather than Office private values.",
        f"3. Maximize the 15-parameter three-sector ascending-auction second-order-statistic competing-risks Normal log-likelihood `p(w = j, y | X) = S_j(y) * sum_{{k != j}} f_k(y) F_{{m != j,k}}(y)` jointly across all {ac['parcel_sales']:,} transactions using each sector's own physical attribute (fiber trunk grade for Office, freight bay clearance for Logistics, park and school frontage for Residential). This beats first-price maximum-order-statistic MLE by +{s2_dll:,.1f} log-likelihood nats (LR = {s2['diagnostics']['lr_asc_vs_fp']:,.1f}), recovers an unconditional Office accessibility slope of {s2['params']['office']['b']:.4f} and Residential parameters (intercept {s2['params']['residential']['a']:.4f}, slope {s2['params']['residential']['b']:.4f}, lot frontage {s2['params']['residential']['g']:.4f}, park frontage {s2['params']['residential']['z']:.4f}, log-dispersion {s2['params']['residential']['sig']:.4f}), and collapses cross-sector exclusion leakage inside unrestricted all-covariate latent Office valuation from {s2_fd:.4f} to {s2_fg:.4f}.",
        f"4. Evaluate exclusionary single-use Office TOD percentage uplift from log accessibility {f['evaluation_constants']['A_pre']:.2f} to {f['evaluation_constants']['A_post']:.2f} per Section 3.1 ({m2:.1f} percent) and arithmetic expected Residential station-hub land value at log accessibility {f['evaluation_constants']['A_hub']:.2f} with reference frontage {f['evaluation_constants']['X_ref']:.2f} and park-school score {f['evaluation_constants']['Z2_ref']:.2f} per Section 3.2 (EUR {f2b:,.0f} per square meter).",
        f"5. Result: Dedicated Commercial-Office TOD land-value uplift is {m2:.1f} percent (band {m2_lo:.1f} to {m2_hi:.1f} percent) and dedicated Residential station-hub expected land value is EUR {f2b:,.0f} per square meter (band EUR {f2b_lo:,.0f} to EUR {f2b_hi:,.0f} per square meter).",
        "",
        "### Independent step 3: Metropolitan input-output cross-hauling and regional GVA multiplier",
        "",
        f"1. Load the 8-sector Eurostat NACE national technical coefficient matrix, value-added shares, Zuid-Holland regional employment share (22.0 percent of national FTE), Location Quotients, and EUR {comb['total_capex_eur_m']:,.1f} million Deltalijn direct demand weights from `cbs_national_io_and_accounts.xlsx`, together with `zuid_holland_subzone_directory.tsv` and `nl_macro_business_cycle_index.tsv`. Per `rsmsa_deltalijn_spatial_planning_framework.pdf` Section 4.2, RSMSA regional purchase coefficients measure observed metropolitan supply retention empirically from `regional_subzone_sector_output_panel.csv` rather than non-survey proxies imputed from regional employment ratios or location quotients; filter the {ac['panel_raw_rows']:,} raw panel rows strictly to the latest `DEFINITIVE` CBS vintage per Section 4.3, dropping {ac['panel_provisional_rows']:,} superseded `PROVISIONAL` rows to recover the balanced {ac['panel_definitive_rows']:,}-row panel across 48 Zuid-Holland sub-regions, {f['evaluation_constants']['n_quarters']} closed quarters (2013Q2 to 2025Q3), and 8 NACE sectors.",
        f"2. Apply two-way sub-region and quarter demeaning to remove permanent municipal level differences and the common national business cycle, and benchmark standard non-survey and single-equation panel estimators against the demeaned sectoral covariance matrix: non-survey Simple Location Quotients yield a {s3_dir_m:.3f} Type-I GVA multiplier ({s3_dir_p:.2f} percent retention); non-survey Flegg Location Quotients at delta 0.30 yield {s3_flq_m:.3f} ({s3_flq_p:.2f} percent retention); two-way fixed-effects leave-one-out mean panel OLS yields {s3_hur_m:.3f} ({s3_hur_p:.2f} percent retention); row-normalized off-diagonal `A_off` panel OLS yields {s3_rig_m:.3f} ({s3_rig_p:.2f} percent retention); and unnormalized equation-by-equation `A_off` OLS yields {s3_eq_m:.3f} ({s3_eq_p:.2f} percent retention). Checking the implied structural demand shocks across all 28 off-diagonal sector pairs shows large residual cross-sector correlation under FLQ ({s3_rms_f:.4f} RMS), leave-one-out mean OLS ({s3_rms_h:.4f} RMS), and row-normalized OLS ({s3_rms_r:.4f} RMS) because location quotients ignore intra-sector cross-hauling while single-equation panel regressions suffer severe upward simultaneity bias from bidirectional Leontief feedback and heterogeneous sectoral shock volatility.",
        f"3. Maximize the full-information Gaussian Leontief precision-matrix log-likelihood retaining the exact simultaneous-equations Jacobian term `2 * log det(I - diag(r) A_nat)` over bounded sector regional purchase coefficients `r_k` in `[0.02, 1.00]`. This recovers asymmetric open-economy retention ranging from {f['rpc_bounds_pct']['tradable_min_pct']:.1f} to {f['rpc_bounds_pct']['tradable_max_pct']:.1f} percent across the four tradable capital and corridor sectors (Civil and Rail, Rail Equipment, Freight Logistics, Energy Grid) versus {f['rpc_bounds_pct']['local_min_pct']:.1f} to {f['rpc_bounds_pct']['local_max_pct']:.1f} percent across local urban building, professional services, real estate, and retail, lowering off-diagonal shock RMS correlation from {s3_rms_r:.4f} to {s3_rms_g:.4f}.",
        f"4. Invert `(I - diag(r_hat) A_nat)` and evaluate the Deltalijn Type-I regional GVA multiplier per Section 4.1 ({m3:.3f} EUR per EUR of direct programme GVA, generating EUR {comb['total_type1_regional_gva_eur_m']:,.1f} million total Type-I regional GVA on EUR {comb['total_direct_gva_eur_m']:,.1f} million direct GVA) and programme-weighted local supply retention per Section 4.2 ({f3b:.2f} percent).",
        f"5. Result: Deltalijn Type-I regional gross value added multiplier is {m3:.3f} (band {m3_lo:.3f} to {m3_hi:.3f}) and programme-weighted local supply retention is {f3b:.2f} percent (band {f3b_lo:.2f} to {f3b_hi:.2f} percent).",
        "",
        "### Combine",
        "",
        f"Mapping each independent spatial benchmark into the `rsmsa_deltalijn_spatial_planning_framework.pdf` Section 1.2 statutory matrix yields Band 1 across all three tracks: 2030 Outer Polder Branch commuting gain of {m1:.2f} thousand per day sits inside 35.0 to 58.0 thousand (selecting Core Rail plus Outer Express BRT Feeder over Full Dual-Branch Heavy Rail by an {f['threshold_margins']['M1_below_upper']:.2f} thousand per day margin), dedicated Commercial-Office TOD uplift of {m2:.1f} percent sits inside 190.0 to 260.0 percent (selecting Standard Commercial-Anchor TOD Land-Value Capture over Deficit-Grant TOD by a {f['threshold_margins']['M2_above_lower']:.1f} percentage point margin), and the Deltalijn Type-I regional GVA multiplier of {m3:.3f} sits inside 1.26 to 1.59 (selecting 6-Year Standard National Co-Financing 2027-2032 over an Accelerated 4-Year Growth Bond by a {f['threshold_margins']['M3_below_upper']:.3f} margin). Together, the ordered band profile (1, 1, 1) authorizes **Plan P2-Standard**, phasing EUR {comb['total_capex_eur_m']:,.1f} million of direct capital across 2027-2032 (EUR {comb['total_national_cofinancing_eur_m']:,.1f} million national grant and EUR {comb['total_regional_share_eur_m']:,.1f} million regional-municipal share) with EUR {comb['total_type1_regional_gva_eur_m']:,.1f} million cumulative Type-I regional GVA and EUR {comb['indicative_office_lvc_eur_m']:,.1f} million in indicative commercial-office LVC inflows. Failing to resolve non-IIA commuting substitution, open ascending-auction runner-up bid recovery, or simultaneous Leontief cross-hauling moves its respective benchmark cleanly across a statutory boundary and selects an unsustainable heavy-rail, deficit-grant, or accelerated-bond plan.",
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        f"1. Four-class discrete Latent-Class destination-choice logit for commuting redistribution: estimates 2030 Outer Polder Branch gain at {s1_lc4_g:.2f} thousand commuters per day and Core-to-Suburban Ring daily commuting relief at {s1_lc4_s:.2f} thousand commuters per day (inside the Step 1 bands), keeping the authorization on Plan P2-Standard.",
        f"2. Pooled 2022 and 2025 20-node Gauss-Hermite LogNormal mixed-logit estimation across both timetable snapshots (and Gamma mixed logit at {s1_gam_g:.2f} thousand commuters per day gain and {s1_gam_s:.2f} thousand Suburban Ring relief): estimates 2030 Outer Polder Branch gain at {hv_pool['gain_k']:.2f} thousand commuters per day and Core-to-Suburban Ring daily commuting relief at {hv_pool['sub_k']:.2f} thousand commuters per day (inside the Step 1 bands), keeping the authorization on Plan P2-Standard.",
        f"3. Unrestricted all-covariate ascending-auction second-order-statistic MLE (entering all three sector shifters into every sector equation without imposing exclusion restrictions): estimates dedicated Commercial-Office TOD uplift at {s2_all_u:.1f} percent and dedicated Residential station-hub land value at EUR {s2_all_r:,.0f} per square meter (inside the Step 2 bands), keeping the authorization on Plan P2-Standard.",
        f"4. Correlated one-factor trivariate-Normal ascending-auction second-order-statistic MLE (allowing unobserved parcel-level correlation across competing developer bids): estimates dedicated Commercial-Office TOD uplift at {s2_cor_u:.1f} percent and dedicated Residential station-hub land value at EUR {s2_cor_r:,.0f} per square meter (inside the Step 2 bands), keeping the authorization on Plan P2-Standard.",
        f"5. Off-diagonal structural shock decorrelation GMM for regional input-output cross-hauling: estimates the Deltalijn Type-I regional GVA multiplier at {s3_gmm_m:.3f} and programme-weighted local supply retention at {s3_gmm_p:.2f} percent (inside the Step 3 bands), keeping the authorization on Plan P2-Standard.",
        f"6. Quarter-demeaned first-differenced Leontief precision-matrix maximum likelihood (eliminating sub-region fixed effects by quarterly differencing and the common national business cycle by quarter demeaning): estimates the Type-I regional GVA multiplier at {s3_fd_m:.3f} and programme-weighted local supply retention at {s3_fd_p:.2f} percent (inside the Step 3 bands), keeping the authorization on Plan P2-Standard.",
        "",
        "Tempting wrong approaches:",
        f"1. Flexible IIA gravity or observed-flow pivots, first-price three-sector auction MLE, and row-normalized regional panel OLS (8-basis cubic-spline PPML filing {s1_spl_g:.2f} thousand commuters per day and {s1_spl_s:.2f} thousand Suburban Ring relief, or observed-2025-flow power-law pivoting filing {s1_powp_g:.2f} thousand and {s1_powp_s:.2f} thousand; first-price B_(1) three-sector MLE filing {s2_rig_u:.1f} percent Office uplift and EUR {s2_rig_r:,.0f} per square meter Residential hub value; and row-normalized A_off panel OLS filing a {s3_rig_m:.3f} GVA multiplier and {s3_rig_p:.2f} percent retention): authorizes hybrid Plan P3-0-2 (Full Dual-Branch Heavy Rail, Deficit-Grant TOD, and Accelerated 4-Year Growth Bond). Ruled out by the Charter and archive checks: on the {hv['upgraded_pairs']} upgraded 2022-2025 timetable acceleration pairs (Charter Section 2.3), cubic-spline PPML leaves pair-shift RMSE {hv_sp['upg_rmse']:.2f} (R^2 {hv_sp['upg_r2']:.4f}; forward power-law pivot RMSE {hv_pp['upg_rmse']:.2f}) versus {hv_ln['upg_rmse']:.2f} (R^2 {hv_ln['upg_r2']:.4f}) for mixed logit alongside a {s1_cr:.4f} choice-set congestion slope and {s1_nll_gain:,.1f}-nat log-likelihood deficit; `zuid_holland_mixed_use_parcel_sales.csv` rejects first-price B_(1) MLE by a {s2_dll:,.1f}-nat log-likelihood deficit under Charter Section 3.3 open ascending auctions (`openbare veiling bij opbod`) while leaving {s2_fr:.4f} cross-sector shifter leakage; and `regional_subzone_sector_output_panel.csv` shows {s3_rms_r:.4f} RMS off-diagonal shock correlation under row-normalized panel OLS ({s3_rmsr_r:.1f}x higher off-diagonal shock RMS correlation and {s3_dll_r:.1f}-nat log-likelihood deficit versus the structural model).",
        f"2. Standard parametric gravity, Binary Heckman selection ML or stratified hedonic OLS, and leave-one-out mean panel OLS or Flegg Location Quotients (Tanner-Gamma PPML filing {s1_tan_g:.2f} thousand commuters per day and {s1_tan_s:.2f} thousand Suburban Ring relief, Binary Heckman ML filing {s2_hur_u:.1f} percent Office uplift and EUR {s2_hur_r:,.0f} per square meter Residential value or stratified OLS filing {s2_dir_u:.1f} percent and EUR {s2_dir_r:,.0f}, and leave-one-out mean panel OLS filing a {s3_hur_m:.3f} GVA multiplier and {s3_hur_p:.2f} percent retention or FLQ at delta 0.30 filing {s3_flq_m:.3f} and {s3_flq_p:.2f} percent): authorizes hybrid Plan P3-0-2 instead of Plan P2-Standard. Charter Section 2.1 pins fixed 2025 hub employment with freely adjusting ward totals while Section 2.3 historical acceleration RMSE ({hv_tn['upg_rmse']:.2f} for Tanner-Gamma and {hv_ll['upg_rmse']:.2f} for unconstrained log-log FE versus {hv_ln['upg_rmse']:.2f} for mixed logit) rules out IIA gravity; Charter Section 3.3 establishes open ascending auctions where observed closing prices are runner-up withdrawal bids (leaving t = {s2_tz1:.1f} and t = {s2_tz2:.1f} cross-sector shifter leakage under OLS and {s2_fh:.4f} under Binary Heckman ML); and Charter Section 4.2 pins empirical CBS output-panel measurement rather than non-survey LQ proxies while structural shock decorrelation ({s3_rms_g:.4f} versus {s3_rms_h:.4f} for LOO-mean OLS and {s3_rms_f:.4f} for FLQ) rules out simultaneity-biased regressions ({s3_rmsr_h:.1f}x higher off-diagonal shock RMS correlation and {s3_dll_h:.1f}-nat log-likelihood deficit for LOO-mean OLS, and {s3_rmsr_f:.1f}x higher off-diagonal shock RMS correlation and {s3_dll_f:.1f}-nat deficit for FLQ).",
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
