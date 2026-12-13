#!/usr/bin/env python3
"""Emit task22/submission.md and task22/metadata.json strictly from generator/figures.json.

Rules enforced:
- Every figure emitted verbatim from generator/figures.json (zero hand-typed numbers).
- Zero em dashes or en dashes, zero ampersands in prose, zero markdown tables, zero filler words.
- Final Recommendation opens with the single statutory call sentence (no figures in sentence 1),
  followed ONLY by single-step deciding figures (never Combine figures E_2028 / LCB_95 / UCB_95).
- Step-by-Step contains Independent step 1..3 (zero cross-step references, R^2 never R2, each ending
  in a Result: line), followed by Combine in plain domain language (zero generator scaffold terms).
- Alternative Answers / Paths lists 3 grouped valid routes (<= 6) and 2 tempting wrong approaches.
- metadata.json sits outside target/ with zero graded figures and zero method names.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def write_submission(task_dir):
    gen_dir = os.path.join(task_dir, "generator")
    with open(os.path.join(gen_dir, "figures.json"), "r", encoding="utf-8") as fh:
        f = json.load(fh)

    m = f["meta"]
    cnt = f["counts"]
    g = f["graded"]
    b = f["bands"]
    cmb = f["combine"]
    sd = f["step_details"]
    sc = f["shortcuts"]

    v1 = sd["s1_variants"]
    v2 = sd["s2_variants"]
    v3 = sd["s3_variants"]

    gse = f["graded_se"]
    lines = [
        "## Tags",
        "",
        "Domain: Energy Systems and Utilities -> Grid Reliability and Outage Analysis",
        "Analysis type: Data Extraction and Conformation (ETL / Pipeline Build)",
        "",
        "## Final Recommendation",
        "",
        (
            "Certify HOLD_BASELINE for Baltijos Tinklo Operavimas AB in 2028, retaining baseline standby "
            "restoration reserves and declining both standby reserve release and mandatory emergency expansion. "
            f"Projected 2028 compound grid adequacy exposure is {cmb['E_2028']:,.1f} MWh/yr with a two-sided 95 percent "
            f"confidence interval of [{cmb['LCB_95']:,.1f}, {cmb['UCB_95']:,.1f}] MWh/yr, sitting strictly inside the "
            f"statutory [{m['deadband_lo_mwh_yr']:,.1f}, {m['deadband_hi_mwh_yr']:,.1f}] MWh/yr deadband. "
            f"Following the December 2025 Baltic freezing-rain storm, projected 2026-2028 annualized distribution "
            f"carryover reaches {g['S1_Coastal_Carryover_MWh']:,.1f} MWh/yr on Baltic Coastal overhead feeders and "
            f"{g['S1_Forest_Carryover_MWh']:,.1f} MWh/yr on Inland Forest overhead feeders. "
            f"Scheduled 2028 primary-substation DER reverse-power-flow expansion raises voltage-protection severity "
            f"multipliers to {g['S2_Ring_DER_Multiplier']:.3f} on Industrial-Ring substations and "
            f"{g['S2_Hub_DER_Multiplier']:.3f} on Regional-Hub substations. "
            f"Across the meshed high-voltage transmission ring, simultaneous tie-line cascade coupling yields a "
            f"network equilibrium multiplier of {g['S3_Network_Multiplier']:.3f} and a cascading load-growth outage "
            f"burden of {g['S3_Cascade_Burden_T2028_MWh']:,.1f} MWh/yr."
        ),
        "",
        "## Supplementary Questions",
        "",
        "### bto_2028_adequacy_certification.json",
        "Ministry portal JSON certification payload reporting the HOLD_BASELINE verdict, compound 2028 adequacy exposure and 95 percent interval against the statutory deadband, and all six component estimates with standard errors.",
        "",
        "### bto_2028_reliability_components.csv",
        "Nine-row conformed 2028 component summary table reporting the six individual estimates, standard errors, relative standard errors, 95 percent confidence bounds, system factors, compound adequacy interval, and HOLD_BASELINE verdict.",
        "",
        "### bto_2028_adequacy_certification_model.xlsx",
        "Five-tab live formula-linked certification workbook opening directly on 00 Adequacy Verdict, supported by 01 Feeder Carryover, 02 Substation DER Factors, 03 Meshed Cascade Network, and 04 Conformation Ledger.",
        "",
        "1. Projected 2026-2028 annualized post-storm distribution outage carryover from the December 2025 freezing-rain event (MWh/yr):",
        f"a. Baltic Coastal overhead feeders: {g['S1_Coastal_Carryover_MWh']:,.1f} MWh/yr (SE {gse['S1_Coastal_Carryover_MWh']:.1f}; band {b['S1_Coastal_Carryover_MWh'][0]:,.1f} to {b['S1_Coastal_Carryover_MWh'][1]:,.1f}).",
        f"b. Inland Forest overhead feeders: {g['S1_Forest_Carryover_MWh']:,.1f} MWh/yr (SE {gse['S1_Forest_Carryover_MWh']:.1f}; band {b['S1_Forest_Carryover_MWh'][0]:,.1f} to {b['S1_Forest_Carryover_MWh'][1]:,.1f}).",
        "",
        "2. Projected 2028 primary-substation DER reverse-power-flow severity multipliers (dimensionless):",
        f"a. Industrial-Ring primary substations: {g['S2_Ring_DER_Multiplier']:.3f} (SE {gse['S2_Ring_DER_Multiplier']:.4f}; band {b['S2_Ring_DER_Multiplier'][0]:.3f} to {b['S2_Ring_DER_Multiplier'][1]:.3f}).",
        f"b. Regional-Hub primary substations: {g['S2_Hub_DER_Multiplier']:.3f} (SE {gse['S2_Hub_DER_Multiplier']:.4f}; band {b['S2_Hub_DER_Multiplier'][0]:.3f} to {b['S2_Hub_DER_Multiplier'][1]:.3f}).",
        "",
        "3. Projected 2028 high-voltage meshed transmission equilibrium network multiplier and cascading load-growth outage burden:",
        f"a. Equilibrium network multiplier M_net: {g['S3_Network_Multiplier']:.3f} (SE {gse['S3_Network_Multiplier']:.4f}; band {b['S3_Network_Multiplier'][0]:.3f} to {b['S3_Network_Multiplier'][1]:.3f}).",
        f"b. Scheduled 2028 load-growth cascading burden T_2028: {g['S3_Cascade_Burden_T2028_MWh']:,.1f} MWh/yr (SE {gse['S3_Cascade_Burden_T2028_MWh']:.2f}; band {b['S3_Cascade_Burden_T2028_MWh'][0]:,.1f} to {b['S3_Cascade_Burden_T2028_MWh'][1]:,.1f}).",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: 2026-2028 annualized post-storm distribution outage carryover",
        (
            f"1. Conformed all {cnt['feeder_annual_rows']:,} feeder-year records in "
            f"`feeder_annual_outages_2021_2025.csv` using `bto_asset_registry.sqlite` and "
            f"`gridpulse_migration_release_note.txt`, converting {cnt['feeder_legacy_kwh_rows']:,} pre-cutover "
            f"`DMS-Legacy` kWh records by dividing by 1,000, mapping legacy feeder codes to canonical IDs across "
            f"{cnt['coastal_feeders']:,} Baltic Coastal and {cnt['forest_feeders']:,} Inland Forest feeders, and "
            f"joining all {cnt['weather_tsv_rows']:,} rows of `county_winter_weather_2021_2025.tsv`."
        ),
        (
            f"2. Evaluated standard dynamic panel estimators against exogenous lagged-weather differenced-residual "
            f"orthogonality: Dynamic Within-FE OLS yields within-R^2 of {sd['s1_r2_twfe_coast']:.3f} Coastal and "
            f"{sd['s1_r2_twfe_forest']:.3f} Forest and beats 2-step GMM on calm 2022-2024 Coastal within-sample 2024 "
            f"residual RMSE ({sd['s1_rmse_twfe_2024']:.3f} vs {sd['s1_rmse_ab2_2024']:.3f}; strict 2021-2023-trained "
            f"2024 out-of-sample Coastal RMSE {sd['s1_oos_twfe_2024']:.3f} vs {sd['s1_oos_ab2_2024']:.3f}), yet "
            f"suffers short-panel Nickell downward bias (persistence {sd['s1_twfe_rho_coast']:.3f} / "
            f"{sd['s1_twfe_rho_forest']:.3f}, carryover {sc['s1_twfe'][0]:,.1f} / {sc['s1_twfe'][1]:,.1f} MWh/yr, "
            f"orthogonality |z| = {sd['s1_z_twfe']:.2f}). First-Differenced OLS collapses persistence to "
            f"{sc['s1_fd_ols'][0]:,.1f} / {sc['s1_fd_ols'][1]:,.1f} MWh/yr (|z| = {sd['s1_z_fd']:.2f}), while "
            f"Pooled OLS overstates carryover at {sc['s1_pols'][0]:,.1f} / {sc['s1_pols'][1]:,.1f} MWh/yr "
            f"(|z| = {sd['s1_z_pols']:.2f})."
        ),
        (
            f"3. Estimated separate 2-step Arellano-Bond Difference GMM AR(1) models with year effects and winter "
            f"wind-icing controls by feeder class, recovering persistence {sd['s1_rho_coast']:.3f} Coastal and "
            f"{sd['s1_rho_forest']:.3f} Forest (lagged-weather orthogonality |z| = {sd['s1_z_golden']:.2f}), "
            f"extracted the excess December 2025 freezing-rain shock net of the 2022-2024 pre-storm baseline, "
            f"and annualized 2026-2028 geometric decay per Directive `BTO-REL-2028-09` Section 2."
        ),
        (
            f"4. Result: Annualized 2026-2028 post-storm distribution outage carryover is "
            f"{g['S1_Coastal_Carryover_MWh']:,.1f} MWh/yr on Baltic Coastal feeders (SE "
            f"{gse['S1_Coastal_Carryover_MWh']:.1f}; band {b['S1_Coastal_Carryover_MWh'][0]:,.1f} to "
            f"{b['S1_Coastal_Carryover_MWh'][1]:,.1f}) and {g['S1_Forest_Carryover_MWh']:,.1f} MWh/yr on Inland "
            f"Forest feeders (SE {gse['S1_Forest_Carryover_MWh']:.1f}; band "
            f"{b['S1_Forest_Carryover_MWh'][0]:,.1f} to {b['S1_Forest_Carryover_MWh'][1]:,.1f})."
        ),
        "",
        "### Independent step 2: 2028 primary-substation DER reverse-flow severity multipliers",
        (
            f"1. Conformed all {cnt['substation_weekly_rows']:,} weekly records in "
            f"`substation_weekly_der_outages_2022_2025.csv` (dividing {cnt['substation_legacy_kwh_rows']:,} "
            f"pre-July-2023 `DMS-Legacy` kWh rows by 1,000 and mapping legacy substation IDs via "
            f"`bto_asset_registry.sqlite`), rolled four calendar-aligned weekly periods per month into "
            f"{cnt['substation_monthly_cells']:,} balanced substation-months across {cnt['substations_total']} "
            f"substations, and collapsed {cnt['ndjson_total_lines']:,} lines in "
            f"`der_inverter_reverse_flow_2022_2025.jsonl` to maximum `rev_seq` (excluding "
            f"{cnt['ndjson_superseded_provisional']:,} superseded provisional postings)."
        ),
        (
            f"2. Tested additive fixed-effects specifications against cross-substation residual factor structure: "
            f"additive two-way FE plus County x Month FE attains R^2 = {sd['s2_r2_twfe_cty']:.3f} yet estimates "
            f"inflated multipliers of {sc['s2_twfe_ctym'][0]:.3f} Ring and {sc['s2_twfe_ctym'][1]:.3f} Hub while "
            f"leaving massive cross-sectional dependence (top residual singular value {sd['s2_sv_twfe_top3'][0]:.1f} "
            f"against the empirical Marchenko-Pastur upper bulk edge {sd['s2_mp_edge']:.1f}, unsigned cross-sectional "
            f"correlation CD_abs = {sd['s2_cd_abs_twfe']:.1f}, Pesaran scaled LM = {sd['s2_pesaran_lm_twfe']:,.1f}, "
            f"signed CD = {sd['s2_cd_signed_twfe']:.2f} due to zero-mean loadings, Bai-Ng IC_p2(0) = "
            f"{sd['s2_ic_p2']['0']:.3f}). A Rank-1 interactive factor fit strips only the orthogonal primary factor "
            f"and still yields {sc['s2_rank1'][0]:.3f} / {sc['s2_rank1'][1]:.3f} (residual SV1 = "
            f"{sd['s2_sv_rank1_top3'][0]:.1f}, IC_p2(1) = {sd['s2_ic_p2']['1']:.3f}), and non-iterative 1-shot "
            f"2-PC residual subtraction still yields {sc['s2_1shot2pc'][0]:.3f} / {sc['s2_1shot2pc'][1]:.3f}."
        ),
        (
            f"3. Selected factor rank 2 via Bai-Ng IC_p2 (minimum {sd['s2_ic_p2']['2']:.3f} vs "
            f"{sd['s2_ic_p2']['3']:.3f} at rank 3), estimated joint Bai (2009) interactive fixed effects "
            f"(collapsing residual SV1 to {sd['s2_sv_golden_top3'][0]:.1f} near empirical bulk edge "
            f"{sd['s2_mp_edge']:.1f}, CD_abs to {sd['s2_cd_abs_golden']:.1f}, and Pesaran scaled LM to "
            f"{sd['s2_pesaran_lm_golden']:.2f}) with structural DER slopes {sd['s2_beta_ring']:.4f} Industrial-Ring "
            f"and {sd['s2_beta_hub']:.4f} Regional-Hub, and mapped them to 2028 multipliers using filed shifts "
            f"({m['s2_dx_ring']:.2f} / {m['s2_dx_hub']:.2f}) and statutory reference baseline "
            f"{m['s2_y0_ring']:.2f} MWh/substation-month in `bto_2028_adequacy_plan.xlsx`."
        ),
        (
            f"4. Result: Projected 2028 primary-substation DER reverse-flow severity multipliers are "
            f"{g['S2_Ring_DER_Multiplier']:.3f} on Industrial-Ring substations (SE "
            f"{gse['S2_Ring_DER_Multiplier']:.4f}; band {b['S2_Ring_DER_Multiplier'][0]:.3f} to "
            f"{b['S2_Ring_DER_Multiplier'][1]:.3f}) and {g['S2_Hub_DER_Multiplier']:.3f} on Regional-Hub "
            f"substations (SE {gse['S2_Hub_DER_Multiplier']:.4f}; band {b['S2_Hub_DER_Multiplier'][0]:.3f} to "
            f"{b['S2_Hub_DER_Multiplier'][1]:.3f})."
        ),
        "",
        "### Independent step 3: 2028 high-voltage meshed network equilibrium multiplier and cascading load-growth burden",
        (
            f"1. Parsed all {cnt['xml_tie_lines']} physical tie-lines in `grid_110kv_intertie_topology.xml` into "
            f"the symmetric 96 x 96 electrical admittance matrix and row-normalized admittance-share matrix W "
            f"per `BTO-REL-2028-09` Section 2, conformed all {cnt['bus_contingency_rows']:,} peak-stress bus "
            f"snapshots in `grid_110kv_bus_contingency_2021_2025.csv` ({cnt['bus_legacy_rows']:,} pre-cutover "
            f"Europe/Vilnius legacy rows aligned to UTC and canonical bus IDs via `bto_asset_registry.sqlite`), "
            f"and loaded the scheduled {m['s3_total_dl_mw']:.1f} MW bus load additions from "
            f"`bto_2028_adequacy_plan.xlsx`."
        ),
        (
            f"2. Tested non-spatial and truncated spatial specifications against network lag diagnostics: "
            f"non-spatial bus-FE OLS achieves R^2 = {sd['s3_r2_nonspatial']:.3f} yet misses cascading spillovers "
            f"({sc['s3_nonspatial'][0]:.3f} multiplier, {sc['s3_nonspatial'][1]:,.1f} MWh/yr burden), decisively "
            f"rejected by Anselin Robust LM-Lag ({sd['s3_rlm_lag']:,.1f}) vs Robust LM-Error "
            f"({sd['s3_rlm_err']:.1f}) and 2-hop W^2 X residual orthogonality (|z| = {sd['s3_z_nonspatial']:.2f}). "
            f"Truncated 1-hop SLX ({sc['s3_slx1'][0]:.3f} / {sc['s3_slx1'][1]:,.1f} MWh/yr, |z| = "
            f"{sd['s3_z_slx1']:.2f}) and 2-hop SLX ({sc['s3_slx2'][0]:.3f} / {sc['s3_slx2'][1]:,.1f} MWh/yr) "
            f"understate higher-order cascades, while simultaneous Spatial-Lag OLS inflates coupling to "
            f"{sd['s3_rho_slols']:.4f} ({sc['s3_slols'][0]:.3f} / {sc['s3_slols'][1]:,.1f} MWh/yr, |z| = "
            f"{sd['s3_z_slols']:.2f})."
        ),
        (
            f"3. Maximized the exact-Jacobian concentrated spatial autoregressive likelihood with bus fixed effects "
            f"and local storm-wind controls, recovering simultaneous coupling {sd['s3_rho_golden']:.4f} and direct "
            f"load-stress slope {sd['s3_beta_golden']:.4f} (MWh/yr)/MW (2-hop W^2 X orthogonality |z| = "
            f"{sd['s3_z_golden']:.2f}), and evaluated the 96-bus equilibrium system response to the scheduled "
            f"{m['s3_total_dl_mw']:.1f} MW 2028 load additions ({sd['s3_direct_sum_mwh']:,.1f} MWh/yr direct local "
            f"plus {sd['s3_indirect_sum_mwh']:,.1f} MWh/yr multi-hop network spillover)."
        ),
        (
            f"4. Result: Projected 2028 high-voltage equilibrium network multiplier is {g['S3_Network_Multiplier']:.3f} "
            f"(SE {gse['S3_Network_Multiplier']:.4f}; band {b['S3_Network_Multiplier'][0]:.3f} to "
            f"{b['S3_Network_Multiplier'][1]:.3f}) and cascading load-growth outage burden is "
            f"{g['S3_Cascade_Burden_T2028_MWh']:,.1f} MWh/yr (SE {gse['S3_Cascade_Burden_T2028_MWh']:.2f}; band "
            f"{b['S3_Cascade_Burden_T2028_MWh'][0]:,.1f} to {b['S3_Cascade_Burden_T2028_MWh'][1]:,.1f})."
        ),
        "",
        "### Combine",
        (
            f"Excluding out-of-scope NordBalt subsea HVDC cross-border market flows "
            f"(`nordbalt_hvdc_market_flows_2022_2025.json`, {cnt['distractor_nordbalt_days']:,} days) and "
            f"municipal district-heating CHP thermal dispatch (`vilnius_kaunas_chp_district_heating_2022_2025.xlsx`, "
            f"{cnt['distractor_chp_rows']} plant-months), the three independent streams assemble via Directive "
            f"`BTO-REL-2028-09` Section 1: distribution carryover factor F_carry = {cmb['F_carry']:.4f} "
            f"(SE {cmb['se_F_carry']:.4f}, dividing combined carryover by statutory reference "
            f"{m['e_dist_ref_mwh_yr']:,.1f} MWh/yr), load-weighted DER multiplier m_DER = {cmb['m_DER']:.4f} "
            f"(SE {cmb['se_m_DER']:.4f} at {m['s2_w_ring']:.2f} / {m['s2_w_hub']:.2f} weights), and high-voltage "
            f"cascading burden T_2028 = {cmb['T_2028']:,.1f} MWh/yr (SE {cmb['se_T_2028']:.2f}). Their product "
            f"gives projected 2028 compound grid adequacy exposure E_2028 = {cmb['E_2028']:,.1f} MWh/yr (SE "
            f"{cmb['E_2028_se_mwh_yr']:.1f} MWh/yr, independent relative standard error {cmb['rel_se_pct']:.2f}%) "
            f"and two-sided 95 percent confidence interval [{cmb['LCB_95']:,.1f}, {cmb['UCB_95']:,.1f}] MWh/yr. "
            f"Both confidence bounds sit strictly inside the statutory [{m['deadband_lo_mwh_yr']:,.1f}, "
            f"{m['deadband_hi_mwh_yr']:,.1f}] MWh/yr deadband with clear cushions (+{cmb['margin_above_floor']:,.1f} "
            f"MWh/yr above the floor and +{cmb['margin_below_ceiling']:,.1f} MWh/yr below the ceiling; minimum "
            f"buffer +{cmb['min_listed_margin_above_floor']:,.1f} / +{cmb['min_listed_margin_below_ceiling']:,.1f} "
            f"MWh/yr across listed valid route pairings under baseline SEs, and "
            f"+{cmb['min_cart_margin_above_floor']:,.1f} / +{cmb['min_cart_margin_below_ceiling']:,.1f} MWh/yr "
            f"across the full estimator battery with estimator-specific SEs, invariant under linear Delta-method and "
            f"0.80x to 1.50x conservative SE scaling), certifying HOLD_BASELINE."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Alternative consistent dynamic-panel carryover estimators: Blundell-Bond 2-step System GMM "
            f"({v1['bb2_sys'][0]:,.1f} Coastal / {v1['bb2_sys'][1]:,.1f} Forest MWh/yr), fixed-point Nickell-Kiviet "
            f"LSDVC ({v1['kiviet_lsdvc'][0]:,.1f} / {v1['kiviet_lsdvc'][1]:,.1f}), Arellano-Bover 2-step FOD-GMM "
            f"({v1['fod2_gmm'][0]:,.1f} / {v1['fod2_gmm'][1]:,.1f}), canonical single-IV Anderson-Hsiao Diff-IV "
            f"({sd['s1_ah_single'][0]:,.1f} / {sd['s1_ah_single'][1]:,.1f}), weather-augmented Anderson-Hsiao "
            f"Diff-IV ({v1['ah_yw'][0]:,.1f} / {v1['ah_yw'][1]:,.1f}), and exogenous weather-lag Diff-IV "
            f"({v1['w_lags_iv'][0]:,.1f} / {v1['w_lags_iv'][1]:,.1f}) all land inside the carryover bands and "
            f"certify HOLD_BASELINE."
        ),
        (
            f"2. Alternative consistent interactive-factor DER estimators: over-specified Bai IFE at rank 3 "
            f"({v2['bai_ife_r3'][0]:.3f} Ring / {v2['bai_ife_r3'][1]:.3f} Hub) and rank 4 "
            f"({v2['bai_ife_r4'][0]:.3f} / {v2['bai_ife_r4'][1]:.3f}), county-demeaned Bai IFE rank 2 "
            f"({v2['bai_ife_cty_r2'][0]:.3f} / {v2['bai_ife_cty_r2'][1]:.3f}), small-penalty debiased nuclear-norm "
            f"IFE ({sd['s2_nuc_small'][0]:.3f} / {sd['s2_nuc_small'][1]:.3f}; iteratively debiased converges to "
            f"{v2['nuc_deb_105'][0]:.3f} / {v2['nuc_deb_105'][1]:.3f}), Huber-weighted IFE "
            f"({v2['huber_ife_r2'][0]:.3f} / {v2['huber_ife_r2'][1]:.3f}), and 2023-2025 sub-period IFE "
            f"({v2['sub_23_25_ife'][0]:.3f} / {v2['sub_23_25_ife'][1]:.3f}) all land inside the DER multiplier "
            f"bands and certify HOLD_BASELINE."
        ),
        (
            f"3. Alternative consistent high-voltage spatial cascade estimators: Lee-Yu bias-corrected SAR-MLE "
            f"({v3['sar_mle_leeyu'][0]:.3f} multiplier / {v3['sar_mle_leeyu'][1]:,.1f} MWh/yr burden), "
            f"Kelejian-Prucha GS2SLS using 2-hop instruments ({v3['gs2sls_w2'][0]:.3f} / {v3['gs2sls_w2'][1]:,.1f}) "
            f"or 3-hop instruments ({v3['gs2sls_w3'][0]:.3f} / {v3['gs2sls_w3'][1]:,.1f}), optimal 2-step Spatial "
            f"GMM ({v3['spatial_gmm2'][0]:.3f} / {v3['spatial_gmm2'][1]:,.1f}), Spatial LIML "
            f"({v3['sar_liml'][0]:.3f} / {v3['sar_liml'][1]:,.1f}), and unconstrained Spatial Durbin MLE "
            f"({v3['sdm_mle'][0]:.3f} / {v3['sdm_mle'][1]:,.1f}) all land inside the network bands and certify "
            f"HOLD_BASELINE."
        ),
        (
            f"4. Alternative confidence interval propagation formulas: linear Delta-method 95 percent interval "
            f"[{cmb['se_checks']['linear_delta_1.00x']['lcb']:,.1f}, {cmb['se_checks']['linear_delta_1.00x']['ucb']:,.1f}] "
            f"MWh/yr and conservative 1.50x log-Delta SE scaling "
            f"[{cmb['se_checks']['log_delta_1.50x']['lcb']:,.1f}, {cmb['se_checks']['log_delta_1.50x']['ucb']:,.1f}] "
            f"MWh/yr remain strictly inside the 1,450.0 to 2,250.0 MWh/yr deadband and certify HOLD_BASELINE."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"1. Standard careful panel and non-spatial regressions after clean ETL conformation: Dynamic "
            f"Within-FE OLS ({sc['s1_twfe'][0]:,.1f} / {sc['s1_twfe'][1]:,.1f} MWh/yr, dropping the interval "
            f"alone to [{sc['combine_s1_lost']['LCB_95']:,.1f}, {sc['combine_s1_lost']['UCB_95']:,.1f}] "
            f"RELEASE_STANDBY), additive TWFE plus County x Month FE ({sc['s2_twfe_ctym'][0]:.3f} / "
            f"{sc['s2_twfe_ctym'][1]:.3f}, pushing the interval alone to "
            f"[{sc['combine_s2_lost']['LCB_95']:,.1f}, {sc['combine_s2_lost']['UCB_95']:,.1f}] MANDATE_EXPANSION), "
            f"and non-spatial Bus-FE OLS ({sc['s3_nonspatial'][0]:.3f} / {sc['s3_nonspatial'][1]:,.1f} MWh/yr, "
            f"dropping the interval alone to [{sc['combine_s3_lost']['LCB_95']:,.1f}, "
            f"{sc['combine_s3_lost']['UCB_95']:,.1f}] RELEASE_STANDBY); combined they certify RELEASE_STANDBY "
            f"at [{sc['combine_rigorous']['LCB_95']:,.1f}, {sc['combine_rigorous']['UCB_95']:,.1f}] MWh/yr. "
            f"Ruled out by Directive `BTO-REL-2028-09` Section 3 empirical reconciliation and three archive "
            f"diagnostics: lagged-weather moment orthogonality (|z| = {sd['s1_z_twfe']:.2f} vs {sd['s1_z_golden']:.2f}), "
            f"cross-substation residual spectrum (SV1 = {sd['s2_sv_twfe_top3'][0]:.1f} vs empirical bulk edge "
            f"{sd['s2_mp_edge']:.1f}, CD_abs = {sd['s2_cd_abs_twfe']:.1f}, Pesaran scaled LM = "
            f"{sd['s2_pesaran_lm_twfe']:,.1f}), and Anselin Robust LM-Lag ({sd['s3_rlm_lag']:,.1f} vs LM-Error "
            f"{sd['s3_rlm_err']:.1f}, 2-hop W^2 X |z| = {sd['s3_z_nonspatial']:.2f})."
        ),
        (
            f"2. Incomplete single-step structural repairs and rank-deficient factor proxies: First-Differenced OLS "
            f"on feeders ({sc['s1_fd_ols'][0]:,.1f} / {sc['s1_fd_ols'][1]:,.1f} MWh/yr, filing RELEASE_STANDBY at "
            f"[{sc['combine_of_s1']['LCB_95']:,.1f}, {sc['combine_of_s1']['UCB_95']:,.1f}]), Rank-1 interactive "
            f"factor adjustment ({sc['s2_rank1'][0]:.3f} / {sc['s2_rank1'][1]:.3f}, filing MANDATE_EXPANSION at "
            f"[{sc['combine_of_s2']['LCB_95']:,.1f}, {sc['combine_of_s2']['UCB_95']:,.1f}]) or Pesaran CCEP "
            f"({sd['s2_ccep_global'][0]:.3f} / {sd['s2_ccep_global'][1]:.3f} global, "
            f"{sd['s2_ccep_county'][0]:.3f} / {sd['s2_ccep_county'][1]:.3f} county-split, filing MANDATE_EXPANSION "
            f"at [{sc['combine_ccep_global']['LCB_95']:,.1f}, {sc['combine_ccep_global']['UCB_95']:,.1f}]), and "
            f"naive Spatial-Lag OLS on high-voltage buses ({sc['s3_slols'][0]:.3f} / {sc['s3_slols'][1]:,.1f} "
            f"MWh/yr, filing MANDATE_EXPANSION at [{sc['combine_of_s3']['LCB_95']:,.1f}, "
            f"{sc['combine_of_s3']['UCB_95']:,.1f}]). Ruled out by lagged-weather orthogonality (|z| = "
            f"{sd['s1_z_fd']:.2f}), Bai-Ng IC_p2(1) = {sd['s2_ic_p2']['1']:.3f} vs IC_p2(2) = "
            f"{sd['s2_ic_p2']['2']:.3f} with residual SV1 = {sd['s2_sv_rank1_top3'][0]:.1f} (Rank-1) and "
            f"{sd['s2_ccep_global'][2]:.1f} / {sd['s2_ccep_county'][2]:.1f} (CCEP under zero-mean factor loadings "
            f"violating Pesaran's rank condition) above empirical bulk edge {sd['s2_mp_edge']:.1f}, and 2-hop W^2 X "
            f"simultaneity rejection (|z| = {sd['s3_z_slols']:.2f} vs {sd['s3_z_golden']:.2f})."
        ),
        "",
    ]

    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash found in submission.md!"
    out_path = os.path.join(task_dir, "submission.md")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return out_path


def write_metadata(task_dir):
    """Write task22/metadata.json outside target/ (provenance, as_of, distractors; zero graded figures/methods)."""
    meta = {
        "task": "task22",
        "architecture": 14,
        "organisation": "Baltijos Tinklo Operavimas AB",
        "geography": "Lithuania (8 counties)",
        "currency": "EUR",
        "as_of": "2026-06-15",
        "planning_year": 2028,
        "decision": "Certify whether Baltijos Tinklo Operavimas AB stays inside its 2028 statutory grid-reliability deadband of 1,450 to 2,250 MWh/yr, releases standby reserves, or triggers mandatory emergency expansion.",
        "deliverables": [
            "bto_2028_adequacy_certification.json",
            "bto_2028_reliability_components.csv",
            "bto_2028_adequacy_certification_model.xlsx",
        ],
        "distractor_files": [
            "nordbalt_hvdc_market_flows_2022_2025.json",
            "vilnius_kaunas_chp_district_heating_2022_2025.xlsx",
        ],
        "stated_inputs": [
            "1,450.0",
            "2,250.0",
            "1,450",
            "2,250",
            "6,000.0",
            "430.0",
            "2.00",
            "1.80",
            "0.55",
            "0.45",
            "95",
        ],
        "field_terms": [
            "110 kV meshed transmission bus",
            "110/10 kV primary substation",
            "10 kV overhead distribution feeder",
            "DER reverse power flow",
            "tie-line electrical admittance share",
            "DMS-Legacy to GridPulse v4 cutover",
        ],
        "files": [
            {
                "filename": "bto_2028_adequacy_standard.pdf",
                "source": "Baltijos Tinklo Operavimas AB Regulatory Compliance Office (synthetic directive)",
                "pull_date": "2026-05-18",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Directive BTO-REL-2028-09 rendered via LibreOffice Writer",
            },
            {
                "filename": "gridpulse_migration_release_note.txt",
                "source": "Baltijos Tinklo Operavimas AB OT Systems Architecture (synthetic operational bulletin)",
                "pull_date": "2023-06-19",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Plain-text OT changeover bulletin for CHG-2023-0701-GP4",
            },
            {
                "filename": "bto_asset_registry.sqlite",
                "source": "Baltijos Tinklo Operavimas AB Enterprise Asset Registry (synthetic simulation)",
                "pull_date": "2026-02-09",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "SQLite database of 10 kV feeders, 110/10 kV substations, 110 kV buses, and cutover log",
            },
            {
                "filename": "feeder_annual_outages_2021_2025.csv",
                "source": "Baltijos Tinklo Operavimas AB Distribution Outage Ledger (synthetic simulation)",
                "pull_date": "2026-02-20",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Annual 2021-2025 feeder sustained outage energy ledger across DMS-Legacy and GridPulse v4",
            },
            {
                "filename": "county_winter_weather_2021_2025.tsv",
                "source": "Lithuanian Hydrometeorological Archive Feed for BTO (synthetic simulation)",
                "pull_date": "2026-02-17",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Tab-separated feeder-year winter wind-icing and gust observations",
            },
            {
                "filename": "substation_weekly_der_outages_2022_2025.csv",
                "source": "Baltijos Tinklo Operavimas AB Primary Substation SCADA Archive (synthetic simulation)",
                "pull_date": "2026-02-24",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Weekly primary-substation outage severity and weather-load telemetry across 2022-2025",
            },
            {
                "filename": "der_inverter_reverse_flow_2022_2025.jsonl",
                "source": "Baltijos Tinklo Operavimas AB DER Telemetry Gateway (synthetic simulation)",
                "pull_date": "2026-02-22",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Append-only JSON lines journal of monthly substation DER export indices and settlements",
            },
            {
                "filename": "grid_110kv_bus_contingency_2021_2025.csv",
                "source": "Baltijos Tinklo Operavimas AB 110 kV EMS Historian (synthetic simulation)",
                "pull_date": "2026-02-26",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Peak-stress 110 kV bus annualized contingency ENS, bus peak load, and local wind archive",
            },
            {
                "filename": "grid_110kv_intertie_topology.xml",
                "source": "Baltijos Tinklo Operavimas AB Network Topology Model (synthetic simulation)",
                "pull_date": "2026-02-12",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "XML physical tie-line register carrying bus pairs, lengths, reactances, and admittances",
            },
            {
                "filename": "bto_2028_adequacy_plan.xlsx",
                "source": "Baltijos Tinklo Operavimas AB System Planning Department (synthetic filing workbook)",
                "pull_date": "2026-06-04",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "4-sheet FY2028 bus load additions, DER targets, carryover reference, and statutory deadband",
            },
            {
                "filename": "nordbalt_hvdc_market_flows_2022_2025.json",
                "source": "NordBalt Cross-Border HVDC Market Exchange Bulletin (synthetic out-of-scope distractor)",
                "pull_date": "2026-03-06",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Daily 2022-2025 cross-border HVDC market imports and Nord Pool Lithuania spot prices",
            },
            {
                "filename": "vilnius_kaunas_chp_district_heating_2022_2025.xlsx",
                "source": "Vilnius and Kaunas Municipal CHP Thermal Dispatch Summary (synthetic out-of-scope distractor)",
                "pull_date": "2026-03-14",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Monthly 2022-2025 municipal thermal cogeneration and district-heating dispatch workbook",
            },
        ],
    }
    out_path = os.path.join(task_dir, "metadata.json")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    return out_path


if __name__ == "__main__":
    tdir = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, ".."))
    ps = write_submission(tdir)
    pm = write_metadata(tdir)
    print(f"Wrote {ps} and {pm}")
