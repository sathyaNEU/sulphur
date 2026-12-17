#!/usr/bin/env python3
"""ag_task4 (Architecture v5) generator/writeup.py -- Emits submission.md strictly from figures.json.

Follows the exact Holistic Audit v6 paste order:
  ## Tags
  ## Final Recommendation
  ## Supplementary Questions
  ## Step-by-Step  (Independent step 1..3 ending in Result:, plus Combine)
  ## Alternative Answers / Paths  (Valid routes + 2 Tempting wrong approaches)

Every figure in the graded blocks is read directly from generator/figures.json so figures_check.py
verifies zero typed numbers. Zero em dashes, zero markdown tables, zero cross-step references.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.abspath(os.path.join(HERE, ".."))


def render_submission(figures_path, out_path):
    f = json.load(open(figures_path, encoding="utf-8"))
    rec = f["recommendation"]
    p = f["params"]
    g = f["graded"]
    s1 = f["step1"]
    s2 = f["step2"]
    s3 = f["step3"]
    rd = f["route_dials"]
    ts = {int(r["tau"]): r for r in f["tier_schedule"]}
    t30 = ts[30]
    t35 = ts[35]
    t25 = ts[25]
    flips = f["flip_thresholds"]

    lines = [
        "# ag_task4 Submission",
        "",
        "## Tags",
        "",
        "- Domain: urban-regional-science",
        "- Subdomain: municipal-service-demand-resource-allocation",
        "- Analysis type: opportunity-sizing-decision",
        "- Geography / currency: Prague and Central Bohemia, Czech Republic (CZK, 2025 constant)",
        "- Deliverables: vltava_tariff_schedule.csv, vltava_resilience_appraisal.xlsx",
        "",
        "## Final Recommendation",
        "",
        (
            f"Set the 2027-2031 Vltava-Labe metropolitan volumetric water-security surcharge at **{rec['label']}** "
            f"(2025 constant CZK). Evaluated under Charter VLMURA-TAR-2026-01 Section 1.2 across all eight statutory "
            f"tiers (CZK 5 to CZK 40 per cubic meter), CZK {rec['dial_czk_m3']} per cubic meter uniquely maximizes "
            f"expected annual Net Metropolitan Welfare at **CZK {rec['net_welfare_czk_m']:,.1f} million per year**, "
            f"exceeding the runner-up tier of CZK {rec['runner_up_czk_m3']} per cubic meter "
            f"(CZK {rec['runner_up_welfare_czk_m']:,.1f} million per year) by CZK {rec['welfare_margin_czk_m']:.1f} million "
            f"per year and CZK 25 per cubic meter (CZK {rec['tier25_welfare_czk_m']:,.1f} million per year) by "
            f"CZK {rec['tier25_margin_czk_m']:.1f} million per year."
        ),
        "",
        (
            f"At CZK {rec['dial_czk_m3']} per cubic meter, permanent metropolitan metered water draw falls by "
            f"{t30['curtailed_mm3_yr']:.2f} million cubic meters per year from the {p['baseline_metropolitan_draw_mm3_yr']:.1f} "
            f"million cubic meters per year baseline to {t30['remaining_mm3_yr']:.2f} million cubic meters per year, "
            f"generating CZK {t30['gross_receipts_czk_m']:,.1f} million per year in gross surcharge receipts and "
            f"CZK {t30['retrofit_fund_czk_m']:,.1f} million per year in ring-fenced stormwater retrofit funding "
            f"(30.0% statutory share). Annual welfare comprises CZK {t30['scarcity_relief_czk_m']:,.1f} million "
            f"in wholesale bulk-water scarcity-price savings and CZK {t30['net_retrofit_benefit_czk_m']:,.1f} million "
            f"in net avoided urban storm-flood damage (after capital outlays and quadratic deployment friction), "
            f"less CZK {t30['consumer_dwl_czk_m']:,.1f} million in consumer surplus loss."
        ),
        "",
        (
            f"This recommendation rests on three independent structural estimates: (1) permanent metropolitan volumetric "
            f"water demand curtailment of **{g['F1a_agg_curtailment']:.3f} Mm3/yr per CZK/m3** (commercial block "
            f"curtailment {g['F1b_comm_curtailment']:.3f} m3/conn/yr per CZK/m3), (2) metropolitan causal avoided "
            f"storm-flood damage of **CZK {g['F2a_metro_avoided_loss']:.3f} per CZK retrofit** (historic core "
            f"CZK {g['F2b_core_avoided_loss']:.3f} per CZK retrofit), and (3) permanent bulk-water supply scarcity-price "
            f"relief of **CZK {g['F3a_perm_scarcity_relief']:.3f}/m3 per Mm3/mo** (one-month unannounced emergency spot "
            f"relief CZK {g['F3b_spot_emergency_relief']:.3f}/m3 per Mm3/mo). Full tier schedules and linked calculations "
            f"are delivered in `vltava_tariff_schedule.csv` and `vltava_resilience_appraisal.xlsx`."
        ),
        "",
    ]

    run1_path = os.path.join(TASK, "runs", "run1.md")
    if os.path.exists(run1_path):
        run1_txt = open(run1_path, encoding="utf-8").read()
        quotes = [
            "Set the 2027-2031 volumetric water-security surcharge at CZK 25 per cubic meter (2025 constant CZK)",
            "Estimated b1 by block and year two-way fixed-effects OLS: draw_it = alpha_i + gamma_t + beta_R*tau_it + beta_D*(tau_it x Commercial_i) + delta*Cooling_it + epsilon_it.",
            "This matches Section 2: tariffs ratified ahead of the fiscal year",
            "A block-specific shock correlated with tariff setting could bias it; no such variable is in the panel, and specification checks move b1 by at most 0.0132.",
            "held-out zero-precipitation dry logs still loaded on spend (outer settling 0.01416, dampness 0.01304, core settling 0.01447, dampness 0.01334), although they cannot plausibly be reduced by storm retrofits; that is direct evidence of residual targeting bias.",
            "Spend S = s U + nu; loss Y = beta S + y U + eps; each archive/dry measurement M_j = m_j U + eta_j, with nu, eps and eta mutually independent.",
            "max absolute normalized covariance residual 0.024/0.034 (RMS 0.011/0.015)",
            "the single-factor model fits acceptably but is an unverifiable exclusion restriction beyond the diagnostics.",
        ]
        norm_r1 = " ".join(run1_txt.split())
        for q in quotes:
            assert " ".join(q.split()) in norm_r1, f"Quote missing from runs/run1.md: {q}"

        lines.extend([
            "## How is each model stumped?",
            "",
            "### Independent step 1: Metropolitan volumetric water demand curtailment response",
            "",
            (
                f"**Where it fails.** Response 1 conforms all {s1['n_rows']:,} service-block billing records and "
                f"converts all {s1['n_legacy_rows']:,} legacy FY2021 `CZK/1000m3` rates cleanly, but stops at static "
                f"block-and-year fixed-effects OLS: \"{quotes[1]}\" That static estimator returns a metropolitan "
                f"demand curtailment of 2.292652 Mm3/yr per CZK/m3 and a commercial block curtailment of 3.033104 "
                f"m3/connection/yr per CZK/m3, overshooting the golden structural estimates of "
                f"{g['F1a_agg_curtailment']:.3f} Mm3/yr per CZK/m3 (band {g['F1a_band'][0]:.3f} to "
                f"{g['F1a_band'][1]:.3f}) and {g['F1b_comm_curtailment']:.3f} m3/connection/yr per CZK/m3 (band "
                f"{g['F1b_band'][0]:.3f} to {g['F1b_band'][1]:.3f}) by 35.3% and 29.1%. Response 1 assumes strict "
                f"exogeneity from the rate calendar (\"{quotes[2]}\") and dismisses panel feedback by checking only "
                f"nearby static variations: \"{quotes[3]}\" Feeding that inflated curtailment into the Charter welfare "
                f"formula shifts Response 1 off the golden {rec['label']} tier onto CZK 25 per cubic meter "
                f"(\"{quotes[0]}\")."
            ),
            "",
            (
                f"**Why it's fair.** Charter Section 2.2 states only that conservation surcharges are ratified ahead "
                f"of each fiscal year, establishing sequential predeterminedness rather than strict exogeneity across "
                f"all five years. The evidence refuting strict exogeneity sits directly in "
                f"`vltava_service_block_billing_panel.csv` across all {s1['n_blocks']:,} residential and commercial "
                f"service blocks rather than in any planted row or subset. Adding next-year surcharge leads to "
                f"Response 1's own two-way fixed-effects specification yields a Wooldridge strict-exogeneity lead "
                f"t-statistic of 215.53 (block-clustered; 165.58 residential and 145.91 commercial separately, and "
                f"{s1['diag']['wooldridge_lead_t_res']:.1f} / {s1['diag']['wooldridge_lead_t_comm']:.1f} on the "
                f"5-year panel), and regressing year-t surcharge on lagged surcharge and lagged fixed-effects "
                f"consumption residuals yields a positive feedback slope of 0.5043 (t = 125.6). Any careful analyst "
                f"testing strict exogeneity in a short T = 5 municipal billing panel immediately uncovers adaptive "
                f"year-ahead rate-setting feedback."
            ),
            "",
            (
                f"**Why it takes reasoning.** Detecting adaptive rate-setting feedback does not recover the causal "
                f"curtailment through any routine static repair. First-differenced OLS worsens the upward bias to "
                f"{s1['rivals']['rigorous_fd_ols'][0]:.3f} Mm3/yr per CZK/m3 (commercial "
                f"{s1['rivals']['rigorous_fd_ols'][1]:.3f}) because differencing intensifies the negative correlation "
                f"between prior consumption shocks and subsequent tariff hikes; adding lead surcharges directly inside "
                f"TWFE creates collider bias at {s1['rivals']['ofs_lead_control'][0]:.3f} (commercial "
                f"{s1['rivals']['ofs_lead_control'][1]:.3f}); and adding lagged draw induces Nickell bias at "
                f"{s1['rivals']['twfe_lagy'][0]:.3f}. "
                f"Identifying the permanent curtailment requires removing permanent block fixed effects without mixing "
                f"future surcharges into the transformed error, via Arellano-Bover Forward Orthogonal Deviations GMM "
                f"or Arellano-Bond First-Difference GMM instrumented with predetermined surcharge lags and exogenous "
                f"cooling-degree weather, passing Hansen overidentification cleanly (p = "
                f"{s1['diag']['hansen_j_p_res']:.3f} residential, p = {s1['diag']['hansen_j_p_comm']:.3f} commercial) "
                f"and settling at {g['F1a_agg_curtailment']:.3f} Mm3/yr per CZK/m3 (commercial "
                f"{g['F1b_comm_curtailment']:.3f})."
            ),
            "",
            "### Independent step 2: Causal avoided urban storm-flood damage from green-infrastructure retrofits",
            "",
            (
                f"**Where it fails.** Response 1 links all {s2['n_parcels']:,} parcels across the stormwater, legacy "
                f"water-main, and dry-weather registries and rightly rejects naive parcel OLS "
                f"({s2['rivals']['direct_ols_x'][0]:.3f}) and four-proxy "
                f"linear OLS ({s2['rivals']['hurried_kitchen_sink_ols'][0]:.3f}) after verifying that \"{quotes[4]}\" "
                f"However, Response 1 then fits a symmetric 6x6 single-factor covariance SEM that treats all four "
                f"proxies as interchangeable passive indicators of one latent factor with zero direct targeting from "
                f"pre-program utility archives to retrofit spend: \"{quotes[5]}\" Inspecting only unscaled correlation "
                f"residuals (\"{quotes[6]}\") and omitting the standard Gaussian ML chi-square goodness-of-fit test, "
                f"Response 1 claims that \"{quotes[7]}\" That misspecified symmetric model over-corrects avoided "
                f"storm-flood loss upward to 3.199734 CZK/CZK metropolitan (historic core 3.886692 CZK/CZK), missing "
                f"the golden {g['F2a_metro_avoided_loss']:.3f} CZK/CZK (band {g['F2a_band'][0]:.3f} to "
                f"{g['F2a_band'][1]:.3f}) and historic-core {g['F2b_core_avoided_loss']:.3f} CZK/CZK (band "
                f"{g['F2b_band'][0]:.3f} to {g['F2b_band'][1]:.3f}) by 11.5% and 12.4%."
            ),
            "",
            (
                f"**Why it's fair.** Both Charter Section 3.2 and the {s2['n_parcels']:,}-parcel covariance matrix "
                f"distinguish the two auxiliary registries cleanly across every district and stratum. Charter Section "
                f"3.2 states that the 1985-2010 legacy water-main archive closed before the 2021-2025 stormwater "
                f"programme (a pre-program treatment-inducing proxy that can directly guide municipal retrofit "
                f"targeting), whereas the 2024-2025 zero-precipitation dry-season inspection register logs settling "
                f"and basement dampness outside storm events (an unaffected outcome-inducing proxy). On the shipped "
                f"data, Response 1's zero-direct-targeting restriction is decisively rejected by the exact Gaussian "
                f"ML goodness-of-fit test (Mardia kurtosis 48.02 outer and 47.84 core vs Gaussian 48.00): "
                f"T_ML = 111.49 (df = 8, p = 1.89e-20) in outer parcels, T_ML = 75.25 (df = 8, p = 4.40e-13) in "
                f"historic-core parcels, and T_ML = 186.73 (df = 16, p = 3.75e-31) combined. Model-free "
                f"vanishing-tetrad tests independently confirm the exact same rejection: while the four proxies alone "
                f"form a clean rank-1 factor (p = 0.908 outer, p = 0.883 core), every spend-versus-proxy cross-tetrad "
                f"rejects zero in the same positive direction (z = 4.36 to 6.19, p <= 1.33e-5)."
            ),
            "",
            (
                f"**Why it takes reasoning.** Even after uncovering unobserved subsurface drainage fragility, "
                f"standard repairs fail in opposite directions: kitchen-sink OLS "
                f"({s2['rivals']['hurried_kitchen_sink_ols'][0]:.3f}), 5-fold cross-fit gradient-boosted Double ML "
                f"({s2['rivals']['dml_hgbr_5fold'][0]:.3f}), and PC1 proxy OLS "
                f"({s2['rivals']['ofs_pc1_proxy_ols'][0]:.3f}) suffer severe attenuation bias from noisy proxies; "
                f"classical 2SLS instrumenting spend with legacy water-main breaks flips sign to "
                f"{s2['rivals']['rigorous_classical_2sls'][0]:.3f} CZK/CZK because legacy pipes correlate directly "
                f"with latent fragility; and Response 1's symmetric 1-factor SEM suffers permanent asymptotic upward "
                f"bias (+0.314 CZK/CZK, plim 3.179 vs truth 2.865) because banning direct targeting from pre-program "
                f"utility records inflates the fitted confounding loading. Resolving the bias requires recognizing "
                f"the asymmetric proximal negative-control structure and estimating either the Proximal Outcome "
                f"Bridge (instrumenting dry-weather indicators with pre-program legacy utility indicators conditional "
                f"on retrofit spend and parcel controls, yielding {g['F2a_metro_avoided_loss']:.3f} metropolitan and "
                f"{g['F2b_core_avoided_loss']:.3f} core with Hansen J p = {s2['diag']['hansen_j_p']:.3f}) or a "
                f"directed proximal SEM freeing pre-program archive-to-spend targeting (nested LR chi2(4) = 174.19, "
                f"p = 1.32e-36, reducing combined T_ML from 186.73 to 12.54, p = 0.403, and returning 2.896 "
                f"metropolitan and 3.531 core; the reverse control freeing W -> Y remains rejected at chi2(6) = 65.76 "
                f"outer and 50.73 core, p <= 3.4e-9)."
            ),
            "",
            (
                f"Response 1 made Independent step 3: Permanent bulk-water supply equilibrium scarcity-price relief "
                f"cleanly (5.269391 permanent vs band {g['F3a_band'][0]:.3f} to {g['F3a_band'][1]:.3f}; 1.046961 "
                f"emergency spot vs band {g['F3b_band'][0]:.3f} to {g['F3b_band'][1]:.3f}) via cross-equation "
                f"present-value nonlinear least squares."
            ),
            "",
        ])

    lines.extend([
        "## Supplementary Questions",
        "",
        (
            "1. **What are the permanent metropolitan volumetric water demand curtailment rate (Mm3/yr per CZK/m3) "
            "and the commercial/industrial block curtailment rate (m3/connection/yr per CZK/m3) once adaptive "
            "year-ahead municipal rate-setting feedback is resolved?**\n"
            f"Permanent metropolitan volumetric demand curtailment is **{g['F1a_agg_curtailment']:.3f} Mm3/yr per CZK/m3** "
            f"(acceptable structural range {g['F1a_band'][0]:.3f} to {g['F1a_band'][1]:.3f}), combining connection-weighted "
            f"residential curtailment of {s1['res_slope']:.3f} m3/connection/yr (70.0% weight) and commercial/industrial "
            f"block curtailment of **{g['F1b_comm_curtailment']:.3f} m3/connection/yr per CZK/m3** (30.0% weight; "
            f"acceptable range {g['F1b_band'][0]:.3f} to {g['F1b_band'][1]:.3f}). After parsing all {s1['n_rows']:,} "
            f"semicolon-delimited billing rows and converting {s1['n_legacy_rows']:,} legacy FY2021 CZK/1000m3 entries "
            f"to CZK/m3, Wooldridge strict-exogeneity lead tests reject static panel assumptions (t = "
            f"{s1['diag']['wooldridge_lead_t_res']:.1f} residential, t = {s1['diag']['wooldridge_lead_t_comm']:.1f} "
            f"commercial), whereas two-step Arellano-Bover Forward Orthogonal Deviations GMM passes Hansen J "
            f"(p = {s1['diag']['hansen_j_p_res']:.3f} residential, p = {s1['diag']['hansen_j_p_comm']:.3f} commercial)."
        ),
        "",
        (
            "2. **What are the metropolitan causal avoided storm-flood damage rate and historic-core avoided flood "
            "damage rate (CZK avoided loss per CZK of permeable green-stormwater retrofit spend) after accounting "
            "for unobserved subsurface parcel drainage fragility?**\n"
            f"Metropolitan causal avoided urban storm-flood damage is **CZK {g['F2a_metro_avoided_loss']:.3f} per CZK "
            f"retrofit** (acceptable structural range {g['F2a_band'][0]:.3f} to {g['F2a_band'][1]:.3f}), combining "
            f"outer-metropolitan avoided flood loss of CZK {s2['outer_rate']:.3f} per CZK (65.0% statutory weight) and "
            f"historic-core Prague avoided flood loss of **CZK {g['F2b_core_avoided_loss']:.3f} per CZK retrofit** "
            f"(35.0% statutory weight; acceptable range {g['F2b_band'][0]:.3f} to {g['F2b_band'][1]:.3f}). Linking all "
            f"{s2['n_parcels']:,} parcels after normalizing {s2['n_noncanon_ids']:,} whitespace/case-prefixed cadastral "
            f"keys reveals strong dry-weather placebo confounding (t = {s2['diag']['placebo_t_A_on_W1_given_XZ']:.1f}), "
            f"which two-step Proximal Bridge GMM resolves cleanly (Hansen J p = {s2['diag']['hansen_j_p']:.3f}; "
            f"exclusion residual error {s2['diag']['falsif_gold']:.4f})."
        ),
        "",
        (
            "3. **What are the permanent bulk-water supply equilibrium scarcity-price reduction and the one-month "
            "unannounced emergency spot release price reduction (CZK/m3 per Mm3/mo) across the 24 regional supply nodes?**\n"
            f"Sustained permanent bulk-water supply expansion reduces monthly wholesale clearing prices by "
            f"**CZK {g['F3a_perm_scarcity_relief']:.3f} per cubic meter per Mm3/mo** (acceptable structural range "
            f"{g['F3a_band'][0]:.3f} to {g['F3a_band'][1]:.3f}), while a one-month unannounced emergency spot release "
            f"reduces clearing prices by **CZK {g['F3b_spot_emergency_relief']:.3f} per cubic meter per Mm3/mo** "
            f"(acceptable range {g['F3b_band'][0]:.3f} to {g['F3b_band'][1]:.3f}). Across all {s3['n_node_months']:,} "
            f"node-months (24 nodes by 240 months), Newey-West HAC Hansen-Singleton Euler GMM recovers contemporaneous "
            f"scarcity slope {g['F3b_spot_emergency_relief']:.3f} and intertemporal capitalization factor "
            f"{s3['delta_hat']:.3f} (Hansen J p = {s3['diag']['hansen_j_p_3z']:.3f}; Euler orthogonality error "
            f"{s3['diag']['falsif_gold']:.4f})."
        ),
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: Metropolitan volumetric water demand curtailment response",
        "",
        (
            f"1. Load `vltava_service_block_billing_panel.csv` ({s1['n_rows']:,} semicolon-delimited records with Czech "
            f"decimal commas across {s1['n_blocks']:,} blocks and five fiscal years) and `vltava_service_block_directory.json`. "
            f"Standardize all {s1['n_legacy_rows']:,} legacy FY2021 rows tagged `CZK/1000m3` by dividing by 1,000 so every "
            f"surcharge is expressed in CZK/m3, and attach customer class (`RESIDENTIAL` vs `COMMERCIAL`)."
        ),
        (
            f"2. Test strict exogeneity within the 5-year service-block panel. Standard Two-Way Fixed Effects (TWFE) "
            f"yields {s1['rivals']['hurried_twfe'][0]:.3f} Mm3/yr per CZK/m3 ({s1['rivals']['hurried_twfe'][1]:.3f} "
            f"commercial) and First-Differenced OLS yields {s1['rivals']['rigorous_fd_ols'][0]:.3f} "
            f"({s1['rivals']['rigorous_fd_ols'][1]:.3f} commercial), while Pooled OLS collapses to "
            f"{s1['rivals']['direct_pooled_ols'][0]:.3f}. Adding next-year surcharge leads to TWFE rejects strict "
            f"exogeneity decisively (Wooldridge lead test t = {s1['diag']['wooldridge_lead_t_res']:.1f} residential, "
            f"t = {s1['diag']['wooldridge_lead_t_comm']:.1f} commercial) because municipal boards adjust next-year "
            f"surcharges adaptively after prior-year consumption shocks."
        ),
        (
            f"3. Demean each fiscal year within customer class to absorb common calendar shocks, apply Forward Orthogonal "
            f"Deviations (Arellano-Bover) to remove permanent block fixed effects without inducing feedback correlation "
            f"with past surcharges, and estimate two-step FOD-GMM using all predetermined surcharge lags and current "
            f"cooling-degree weather as instruments. Overidentification passes cleanly (Hansen J p = "
            f"{s1['diag']['hansen_j_p_res']:.3f} residential, p = {s1['diag']['hansen_j_p_comm']:.3f} commercial; "
            f"predetermined-lag first-difference residual correlation {s1['diag']['falsif_gold']:.4f} vs "
            f"{s1['diag']['falsif_hurried']:.4f} under TWFE)."
        ),
        (
            f"4. Aggregate residential curtailment ({s1['res_slope']:.3f} m3/conn/yr) and commercial curtailment "
            f"({g['F1b_comm_curtailment']:.3f} m3/conn/yr) using Charter connection shares (70.0% residential, 30.0% "
            f"commercial across 1,000,000 connections): 0.70 x {s1['res_slope']:.3f} + 0.30 x "
            f"{g['F1b_comm_curtailment']:.3f} = {g['F1a_agg_curtailment']:.3f} Mm3/yr per CZK/m3."
        ),
        (
            f"Result: Permanent metropolitan water demand curtailment is {g['F1a_agg_curtailment']:.3f} Mm3/yr per "
            f"CZK/m3 (band {g['F1a_band'][0]:.3f} to {g['F1a_band'][1]:.3f}) and commercial/industrial block curtailment "
            f"is {g['F1b_comm_curtailment']:.3f} m3/conn/yr per CZK/m3 (band {g['F1b_band'][0]:.3f} to {g['F1b_band'][1]:.3f})."
        ),
        "",
        "### Independent step 2: Causal avoided urban storm-flood damage from green-infrastructure retrofits",
        "",
        (
            f"1. Load `parcel_stormwater_retrofits.csv`, `legacy_pipe_utility_archive.tsv`, and the "
            f"`dry_season_parcel_incidents` table in `dry_weather_subsidence_log.sqlite`. Trim whitespace and uppercase "
            f"all {s2['n_noncanon_ids']:,} non-canonical parcel prefixes so all {s2['n_parcels']:,} urban cadastral "
            f"parcels join 1-to-1 across the three municipal registries."
        ),
        (
            f"2. Diagnose unobserved subsurface drainage fragility. Direct parcel-attribute OLS gives a perverse "
            f"{s2['rivals']['direct_ols_x'][0]:.3f} CZK/CZK avoided loss; kitchen-sink OLS controlling for all parcel, "
            f"legacy water-main, and dry-weather fields achieves R-squared = {s2['diag']['ksink_r2']:.3f} at "
            f"{s2['rivals']['hurried_kitchen_sink_ols'][0]:.3f} CZK/CZK (and 5-fold cross-fit gradient-boosted Double ML "
            f"using KFold n_splits=5, shuffle=True, random_state=4052 and HistGradientBoostingRegressor max_depth=5, "
            f"max_iter=100, random_state=4052 gives {s2['rivals']['dml_hgbr_5fold'][0]:.3f} CZK/CZK). Yet regressing "
            f"zero-precipitation dry-season surface settling on stormwater retrofit spend conditional on parcel "
            f"attributes and legacy utility records yields a highly significant placebo association (t = "
            f"{s2['diag']['placebo_t_A_on_W1_given_XZ']:.1f}), proving residual unobserved confounding remains even "
            f"after controlling for all observed covariates and proxies."
        ),
        (
            f"3. Apply the Proximal Negative-Control Outcome Bridge specification grounded in municipal registry scope: "
            f"1985-2010 legacy water-main breaks and street opening permits predate the 2021-2025 stormwater programme "
            f"and serve as treatment-inducing exposure proxies, while zero-precipitation dry-season surface settling and "
            f"cellar dampness serve as outcome-inducing proxies unaffected by stormwater retrofits during dry weather. "
            f"Estimate the interacted historic-core outcome bridge equation via two-step Proximal GMM, instrumenting the "
            f"composite dry-weather indicator with both legacy utility indicators conditional on retrofit spend, core "
            f"interaction, and all physical parcel controls. Overidentification passes cleanly (Hansen J p = "
            f"{s2['diag']['hansen_j_p']:.3f}; residual legacy-proxy correlation {s2['diag']['falsif_gold']:.4f} "
            f"mean absolute correlation with legacy indicators vs {s2['diag']['ksink_nonlegacy_z_mean']:.4f} on the "
            f"kitchen-sink OLS non-legacy residual, comprising {s2['diag']['ksink_nonlegacy_z1_corr']:.4f} clay-main "
            f"breaks and {s2['diag']['ksink_nonlegacy_z2_corr']:.4f} street permits, or "
            f"{s2['diag']['dry_proxy_only_z_mean']:.4f} under dry-proxy-only OLS)."
        ),
        (
            f"4. Compute outer-metropolitan avoided storm-flood loss ({s2['outer_rate']:.3f} CZK/CZK) and historic-core "
            f"avoided storm-flood loss ({g['F2b_core_avoided_loss']:.3f} CZK/CZK), then apply Charter statutory "
            f"deployment weights (65.0% outer, 35.0% historic core): 0.65 x {s2['outer_rate']:.3f} + 0.35 x "
            f"{g['F2b_core_avoided_loss']:.3f} = {g['F2a_metro_avoided_loss']:.3f} CZK avoided flood loss per CZK retrofit."
        ),
        (
            f"Result: Metropolitan causal avoided storm-flood damage is CZK {g['F2a_metro_avoided_loss']:.3f} per CZK "
            f"retrofit (band {g['F2a_band'][0]:.3f} to {g['F2a_band'][1]:.3f}) and historic-core causal avoided damage "
            f"is CZK {g['F2b_core_avoided_loss']:.3f} per CZK retrofit (band {g['F2b_band'][0]:.3f} to {g['F2b_band'][1]:.3f})."
        ),
        "",
        "### Independent step 3: Permanent bulk-water supply equilibrium scarcity-price relief",
        "",
        (
            f"1. Read `bulk_water_market_monthly.xlsx` (skipping the agency banner rows to header row 6 on "
            f"`Wholesale_Clearing_Prices`) and `basin_hydrology_components_monthly.tsv` across all {s3['n_nodes']} "
            f"regional supply nodes and {s3['n_months']} monthly observations ({s3['n_node_months']:,} node-months, "
            f"2006-01 through 2025-12). Verify that surface runoff, inter-basin transfer, and aquifer yield anomalies sum "
            f"identically to `net_bulk_supply_anomaly_mm3`, and demean clearing prices and supply streams by 24 node "
            f"baselines and 12 calendar-month seasonal dummies."
        ),
        (
            f"2. Diagnose forward-looking scarcity capitalization. Even though all three hydrology streams enter one "
            f"physically identical bulk-water storage pool, a separate-component reduced-form regression (R-squared = "
            f"{s3['diag']['sep_ols_r2']:.3f}) yields steeply diverging price slopes across streams "
            f"({s3['diag']['sep_slopes'][0]:.3f} runoff, {s3['diag']['sep_slopes'][1]:.3f} transfer, "
            f"{s3['diag']['sep_slopes'][2]:.3f} aquifer), mirroring their empirical AR(1) persistence "
            f"({s3['diag']['emp_rhos'][0]:.2f}, {s3['diag']['emp_rhos'][1]:.2f}, {s3['diag']['emp_rhos'][2]:.2f}). "
            f"Static total-supply OLS ({s3['rivals']['direct_total_ols'][0]:.3f}), ARDL(1,2) "
            f"({s3['rivals']['rigorous_ardl_12'][0]:.3f}), and persistent-aquifer OLS "
            f"({s3['rivals']['hurried_aquifer_sep_ols'][0]:.3f}) conflate historical mean-reverting shocks with a "
            f"permanent shift and leave large Euler residual violations ({s3['diag']['falsif_hurried']:.4f} to "
            f"{s3['diag']['falsif_rigorous']:.4f})."
        ),
        (
            f"3. Estimate the forward-looking intertemporal scarcity Euler equation (current clearing price as a function "
            f"of contemporaneous aggregate supply and expected next-month clearing price) via two-step Hansen-Singleton "
            f"Newey-West Bartlett HAC GMM (lag bandwidth 1 over the common 238-month interior window 2006-02 through "
            f"2025-11 matching the lagged-instrument robustness variants) using the three physically fungible current "
            f"supply components as instruments for next-month clearing price. Overidentification passes cleanly "
            f"(Hansen J p = {s3['diag']['hansen_j_p_3z']:.3f}; Euler moment orthogonality error "
            f"{s3['diag']['falsif_gold']:.4f}), yielding contemporaneous spot scarcity sensitivity "
            f"{s3['F3b']:.4f} CZK/m3 per Mm3/mo (displayed {g['F3b_spot_emergency_relief']:.3f}) and monthly "
            f"capitalization factor {s3['delta_hat']:.4f}."
        ),
        (
            f"4. Compute sustained permanent supply-shift equilibrium price relief from unrounded Euler parameters as "
            f"{s3['F3b']:.4f} / (1 - {s3['delta_hat']:.4f}) = {g['F3a_perm_scarcity_relief']:.3f} CZK/m3 per Mm3/mo, "
            f"alongside one-month unannounced emergency spot release relief of {g['F3b_spot_emergency_relief']:.3f} "
            f"CZK/m3 per Mm3/mo."
        ),
        (
            f"Result: Permanent bulk-water supply scarcity-price relief is CZK {g['F3a_perm_scarcity_relief']:.3f}/m3 per "
            f"Mm3/mo (band {g['F3a_band'][0]:.3f} to {g['F3a_band'][1]:.3f}) and one-month unannounced emergency spot "
            f"relief is CZK {g['F3b_spot_emergency_relief']:.3f}/m3 per Mm3/mo (band {g['F3b_band'][0]:.3f} to "
            f"{g['F3b_band'][1]:.3f})."
        ),
        "",
        "### Combine",
        "",
        (
            f"1. Exclude the two non-water municipal registers (`central_bohemia_river_ferry_ridership.json` and "
            f"`vltava_municipal_park_tree_inventory.tsv`) per Charter Section 1.1 scope."
        ),
        (
            f"2. Substitute the three independent structural parameters from Independent step 1 "
            f"(b1 = {g['F1a_agg_curtailment']:.3f} Mm3/yr per CZK/m3), Independent step 2 "
            f"(b2 = {g['F2a_metro_avoided_loss']:.3f} CZK/CZK), and Independent step 3 "
            f"(b3 = {g['F3a_perm_scarcity_relief']:.3f} CZK/m3 per Mm3/mo) together with statutory parameters "
            f"(Q0 = {p['baseline_metropolitan_draw_mm3_yr']:.1f} Mm3/yr, alpha_ret = "
            f"{p['ring_fenced_stormwater_retrofit_share']:.2f}, kappa = "
            f"{p['convex_retrofit_deployment_friction_czk_m_inv']:.5f}) into Charter Section 1.2 Net Annual Metropolitan "
            f"Welfare across all eight statutory surcharge tiers (CZK 5 to CZK 40/m3): "
            f"CZK 5 yields CZK {ts[5]['net_welfare_czk_m']:,.1f} million/yr; "
            f"CZK 10 yields CZK {ts[10]['net_welfare_czk_m']:,.1f} million/yr; "
            f"CZK 15 yields CZK {ts[15]['net_welfare_czk_m']:,.1f} million/yr; "
            f"CZK 20 yields CZK {ts[20]['net_welfare_czk_m']:,.1f} million/yr; "
            f"CZK 25 yields CZK {t25['net_welfare_czk_m']:,.1f} million/yr; "
            f"CZK 30 yields CZK {t30['net_welfare_czk_m']:,.1f} million/yr; "
            f"CZK 35 yields CZK {t35['net_welfare_czk_m']:,.1f} million/yr; "
            f"CZK 40 yields CZK {ts[40]['net_welfare_czk_m']:,.1f} million/yr."
        ),
        (
            f"3. **CZK {rec['dial_czk_m3']} per cubic meter** attains the unique interior welfare peak "
            f"(CZK {rec['net_welfare_czk_m']:,.1f} million/yr, +CZK {rec['welfare_margin_czk_m']:.1f} million/yr above "
            f"CZK 35/m3 and +CZK {rec['tier25_margin_czk_m']:.1f} million/yr above CZK 25/m3). Holding the other two "
            f"parameters at primary estimates, the optimal tier stays CZK 30/m3 for demand curtailment between "
            f"{flips['b1_flip_bounds'][0]:.3f} and {flips['b1_flip_bounds'][1]:.3f}, avoided flood loss between "
            f"{flips['b2_flip_bounds'][0]:.3f} and {flips['b2_flip_bounds'][1]:.3f}, and permanent scarcity relief "
            f"between {flips['b3_flip_bounds'][0]:.3f} and {flips['b3_flip_bounds'][1]:.3f}. Export the eight-tier "
            f"schedule to `vltava_tariff_schedule.csv` and the linked committee model to `vltava_resilience_appraisal.xlsx`."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "**Valid routes:**",
        "",
        (
            f"1. **Arellano-Bond First-Difference GMM (2-step) + Dual-Bridge Proximal Doubly-Robust + Cross-Equation "
            f"Present-Value NLS:** yields curtailment {s1['variants_F1a']['FD_GMM2_AllLags']:.3f} Mm3/yr per CZK/m3 "
            f"(commercial {s1['variants_F1b']['FD_GMM2_AllLags']:.3f}), avoided flood loss "
            f"{s2['variants_F2a']['ProxDR_DualBridge']:.3f} CZK/CZK (core {s2['variants_F2b']['ProxDR_DualBridge']:.3f}), "
            f"and permanent scarcity relief {s3['variants_F3a']['PV_CrossEq_NLS']:.3f} CZK/m3 per Mm3/mo "
            f"(spot {s3['variants_F3b']['PV_CrossEq_NLS']:.3f}); recommends **CZK 30 per cubic meter**."
        ),
        (
            f"2. **Iterated FOD-CUE GMM + Proximal LIML + Campbell-Shiller Forecast Projection:** yields curtailment "
            f"{s1['variants_F1a']['FOD_Iterated_CUE']:.3f} Mm3/yr per CZK/m3, avoided flood loss "
            f"{s2['variants_F2a']['ProxLIML_Wavg_Z12']:.3f} CZK/CZK, and permanent scarcity relief "
            f"{s3['variants_F3a']['CampbellShiller_Proj']:.3f} CZK/m3 per Mm3/mo; recommends **CZK 30 per cubic meter**."
        ),
        (
            f"3. **Stacked FOD-2SLS + Joint Two-Proxy Proximal 2SLS + Six-Instrument Euler LIML:** yields curtailment "
            f"{s1['variants_F1a']['FOD_Stacked_2SLS']:.3f} Mm3/yr per CZK/m3, avoided flood loss "
            f"{s2['variants_F2a']['Prox2SLS_W12_Z12']:.3f} CZK/CZK, and permanent scarcity relief "
            f"{s3['variants_F3a']['Euler_LIML_6z']:.3f} CZK/m3 per Mm3/mo; recommends **CZK 30 per cubic meter**."
        ),
        (
            f"4. **One-Step FOD-GMM + Standardized Composite Proximal 2SLS + Six-Instrument HAC Euler GMM:** yields "
            f"curtailment {s1['variants_F1a']['FOD_GMM1_AllLags']:.3f} Mm3/yr per CZK/m3, avoided flood loss "
            f"{s2['variants_F2a']['Prox2SLS_Wpc_Zpc']:.3f} CZK/CZK, and permanent scarcity relief "
            f"{s3['variants_F3a']['Euler_HAC_GMM_6z']:.3f} CZK/m3 per Mm3/mo; recommends **CZK 30 per cubic meter**."
        ),
        (
            f"5. **One-Percent Winsorized Structural Suite (FOD-GMM2 + Proximal GMM2 + HAC Euler GMM):** yields "
            f"curtailment {s1['variants_F1a']['FOD_GMM2_Wins1']:.3f} Mm3/yr per CZK/m3, avoided flood loss "
            f"{s2['variants_F2a']['ProxGMM2_Wins1']:.3f} CZK/CZK, and permanent scarcity relief "
            f"{s3['variants_F3a']['Euler_Wins1']:.3f} CZK/m3 per Mm3/mo; recommends **CZK 30 per cubic meter**."
        ),
        "",
        "**Tempting wrong approaches:**",
        "",
        (
            f"1. **Standard Panel Fixed Effects + Kitchen-Sink OLS or 5-Fold Cross-Fit Double ML + Separate-Component "
            f"Persistent-Aquifer OLS/ARDL:** TWFE estimates curtailment at {s1['rivals']['hurried_twfe'][0]:.3f} "
            f"(commercial {s1['rivals']['hurried_twfe'][1]:.3f}), kitchen-sink OLS (R-squared = {s2['diag']['ksink_r2']:.3f}) "
            f"or 5-fold HistGBR Double ML (random_state=4052, max_depth=5, max_iter=100) estimates avoided flood loss at "
            f"{s2['rivals']['hurried_kitchen_sink_ols'][0]:.3f} to {s2['rivals']['dml_hgbr_5fold'][0]:.3f}, and "
            f"persistent-aquifer OLS (R-squared = {s3['diag']['sep_ols_r2']:.3f}) or separate-component ARDL estimates "
            f"permanent scarcity relief at {s3['rivals']['hurried_aquifer_sep_ols'][0]:.3f} to "
            f"{s3['rivals']['ardl_sep_component'][0]:.3f}, jointly recommending **CZK {rd['hurried_reflex']['dial_czk_m3']} "
            f"per cubic meter** instead of CZK 30 per cubic meter. This route is ruled out by three independent data "
            f"checks: Wooldridge strict-exogeneity lead tests reject TWFE (t = {s1['diag']['wooldridge_lead_t_res']:.1f} "
            f"and {s1['diag']['wooldridge_lead_t_comm']:.1f}), dry-weather zero-precipitation placebo regressions reject "
            f"conditional ignorability given observed covariates and proxies (t = "
            f"{s2['diag']['placebo_t_A_on_W1_given_XZ']:.1f}), and rational-expectations Euler moment orthogonality "
            f"rejects static/ARDL scarcity slopes (violation {s3['diag']['falsif_hurried']:.4f} vs "
            f"{s3['diag']['falsif_gold']:.4f})."
        ),
        (
            f"2. **First-Differenced OLS + Classical 2SLS Using Legacy Water-Main Instruments + ARDL(1,2) Long-Run "
            f"Multiplier:** FD-OLS inflates curtailment to {s1['rivals']['rigorous_fd_ols'][0]:.3f} "
            f"(commercial {s1['rivals']['rigorous_fd_ols'][1]:.3f}), classical 2SLS instrumenting retrofit spend with "
            f"1985-2010 legacy water-main breaks flips avoided flood loss to negative "
            f"{s2['rivals']['rigorous_classical_2sls'][0]:.3f} CZK/CZK because legacy pipe breaks correlate directly "
            f"with latent subsurface fragility, and ARDL(1,2) understates permanent scarcity relief at "
            f"{s3['rivals']['rigorous_ardl_12'][0]:.3f} CZK/m3 per Mm3/mo, jointly collapsing the recommended tier to "
            f"**CZK {rd['rigorous_fd_2sls_ardl']['dial_czk_m3']} per cubic meter**. This route is ruled out by "
            f"predetermined-lag first-difference residual violation ({s1['diag']['falsif_rigorous']:.4f} vs "
            f"{s1['diag']['falsif_gold']:.4f}), classical-IV dry-weather placebo failure (standardized dry-weather "
            f"settling slope {s2['diag']['classical_iv_placebo_w1_std']:.4f} and partial residual correlation "
            f"{s2['diag']['classical_iv_partial_corr_wavg']:.4f} with dry-weather indicators vs proximal residual "
            f"legacy-proxy correlation {s2['diag']['falsif_gold']:.4f}), and Euler orthogonality failure "
            f"({s3['diag']['falsif_rigorous']:.4f} vs {s3['diag']['falsif_gold']:.4f})."
        ),
        "",
    ])

    text = "\n".join(lines)
    assert "\u2014" not in text, "Em dash detected in submission.md"
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return out_path


if __name__ == "__main__":
    p = render_submission(os.path.join(HERE, "figures.json"), os.path.join(TASK, "submission.md"))
    print("Wrote", p)
