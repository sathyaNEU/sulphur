#!/usr/bin/env python3
"""Generate ag_task2/submission.md strictly from ag_task2/generator/figures.json.

Satisfies submission-writeup, figures_check.py (zero absent numbers), steps_block_check.py
(every Independent step ends on a 'Result:' line), guard.py surface (zero em/en dashes), and Holistic Audit v6.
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
    gp = g["provinces"]
    nat = g["national"]
    cl = fig["cleaning"]
    dg = fig["diagnostics"]
    rs = fig["route_summaries"]
    cart = fig["cartesian"]
    cst = fig["constants"]

    lines = []
    lines.append("## Final Recommendation")
    lines.append("")
    lines.append(
        f"Denmark's reconciled CY 2026 official active resident employment totals **{nat['official_employed_k']:.2f} thousand** "
        f"against {nat['raw_payroll_k']:.1f} thousand raw payroll jobs (net national discrepancy {nat['net_gap_k']:+.2f} thousand, "
        f"or {nat['net_gap_pct']:+.2f}%). Four of the eight statistical provinces fall outside JILRO's inclusive +/-{cst['tolerance_pct']:.1f}% "
        f"payroll-register accuracy tolerance: **Overstated** (< {cst['neg_tolerance_pct']:.1f}%): **West Zealand** "
        f"({gp['West Zealand']['official_employed_k']:.2f} thousand vs {gp['West Zealand']['raw_payroll_k']:.1f} thousand raw, "
        f"{gp['West Zealand']['net_gap_pct']:+.2f}%) and **North Zealand** ({gp['North Zealand']['official_employed_k']:.2f} thousand "
        f"vs {gp['North Zealand']['raw_payroll_k']:.1f} thousand raw, {gp['North Zealand']['net_gap_pct']:+.2f}%); "
        f"**Understated** (> +{cst['tolerance_pct']:.1f}%): **North Jutland** ({gp['North Jutland']['official_employed_k']:.2f} thousand "
        f"vs {gp['North Jutland']['raw_payroll_k']:.1f} thousand raw, {gp['North Jutland']['net_gap_pct']:+.2f}%) and **South Jutland** "
        f"({gp['South Jutland']['official_employed_k']:.2f} thousand vs {gp['South Jutland']['raw_payroll_k']:.1f} thousand raw, "
        f"{gp['South Jutland']['net_gap_pct']:+.2f}%). The remaining four provinces stay **Within Tolerance** "
        f"([{cst['neg_tolerance_pct']:.1f}%, +{cst['tolerance_pct']:.1f}%]): **Copenhagen City** "
        f"({gp['Copenhagen City']['official_employed_k']:.2f} thousand, {gp['Copenhagen City']['net_gap_pct']:+.2f}%), "
        f"**Copenhagen Suburbs** ({gp['Copenhagen Suburbs']['official_employed_k']:.2f} thousand, {gp['Copenhagen Suburbs']['net_gap_pct']:+.2f}%), "
        f"**East Jutland** ({gp['East Jutland']['official_employed_k']:.2f} thousand, {gp['East Jutland']['net_gap_pct']:+.2f}%), and "
        f"**Funen** ({gp['Funen']['official_employed_k']:.2f} thousand, {gp['Funen']['net_gap_pct']:+.2f}%). "
        f"Ranked nationally by absolute magnitude, the coverage-error reconciliation bridge is: "
        f"**#1 Phantom Payroll Overcoverage** (-{nat['phantom_overcov_k']:.2f} thousand, leading #2 by +{cst['bridge_gap_1_vs_2_k']:.2f} thousand), "
        f"**#2 Informal Self-Employment Undercoverage** (+{nat['informal_selfemp_k']:.2f} thousand, leading #3 by +{cst['bridge_gap_2_vs_3_k']:.2f} thousand), and "
        f"**#3 Non-Payroll Core Workers** (+{nat['nonpayroll_core_k']:.2f} thousand). "
        f"Exclude the superseded 2025 preliminary pilot schedule and the three non-labour administrative records "
        f"(Aarhus office lease, municipal district heating tariffs, and coastal ferry traffic)."
    )
    lines.append("")
    lines.append("| Province | Raw Payroll (k) | -S1 Phantom (k) | +S2 Informal (k) | +S3 Non-Payroll (k) | Official Active (k) | Net Gap (%) | Tolerance Classification | Official Band (k) |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for p in analysis.PROVINCES:
        d = gp[p]
        lines.append(
            f"| {p} | {d['raw_payroll_k']:.1f} | -{d['phantom_overcov_k']:.2f} | +{d['informal_selfemp_k']:.2f} | "
            f"+{d['nonpayroll_core_k']:.2f} | {d['official_employed_k']:.2f} | {d['net_gap_pct']:+.2f}% | "
            f"{d['classification']} | {d['official_band'][0]:.2f} to {d['official_band'][1]:.2f} |"
        )
    lines.append(
        f"| **Denmark Total** | **{nat['raw_payroll_k']:.1f}** | **-{nat['phantom_overcov_k']:.2f}** | "
        f"**+{nat['informal_selfemp_k']:.2f}** | **+{nat['nonpayroll_core_k']:.2f}** | **{nat['official_employed_k']:.2f}** | "
        f"**{nat['net_gap_pct']:+.2f}%** | **2 Over / 4 Tol / 2 Under** | - |"
    )
    lines.append("")
    lines.append(
        "Deliverables: `jilro_2026_conformed_province_employment_register.csv` (8-province publication pipeline table), "
        "`jilro_2026_employment_reconciliation_workbook.xlsx` (6 linked Calc-cached worksheets opening on `Register Summary` "
        "with provincial reconciliation, ranked coverage bridge, chart, channel models, and 1,728-variant robustness audit), "
        "and `jilro_2026_register_quality_briefing.pptx` (6-slide briefing deck opening on the provincial tolerance calls and ranked coverage bridge)."
    )
    lines.append("")

    lines.append("## How is each model stumped?")
    lines.append("")
    lines.append("Awaiting platform Response 1 run on v3.")
    lines.append("")

    lines.append("## Supplementary Questions")
    lines.append("")
    se_s = dg["s1"]["se_gold"]["Small"]
    se_m = dg["s1"]["se_gold"]["Medium"]
    se_l = dg["s1"]["se_gold"]["Large"]
    lines.append(
        f"1. **Provincial Phantom Payroll Overcoverage (-S1, thousands) and employer-tier screen reliability (Independent Step 1):** "
        f"Across all eight provinces, tier-stratified unsupervised 3-screen Dawid-Skene MLE estimates national phantom payroll overcoverage "
        f"at **{nat['phantom_overcov_k']:.2f} thousand**: **Copenhagen City** {gp['Copenhagen City']['phantom_overcov_k']:.2f} thousand "
        f"(band {gp['Copenhagen City']['s1_band'][0]:.2f} to {gp['Copenhagen City']['s1_band'][1]:.2f} thousand), "
        f"**Copenhagen Suburbs** {gp['Copenhagen Suburbs']['phantom_overcov_k']:.2f} thousand "
        f"(band {gp['Copenhagen Suburbs']['s1_band'][0]:.2f} to {gp['Copenhagen Suburbs']['s1_band'][1]:.2f} thousand), "
        f"**North Zealand** {gp['North Zealand']['phantom_overcov_k']:.2f} thousand, **East Jutland** {gp['East Jutland']['phantom_overcov_k']:.2f} thousand, "
        f"**West Zealand** {gp['West Zealand']['phantom_overcov_k']:.2f} thousand, **Funen** {gp['Funen']['phantom_overcov_k']:.2f} thousand, "
        f"**South Jutland** {gp['South Jutland']['phantom_overcov_k']:.2f} thousand, and **North Jutland** {gp['North Jutland']['phantom_overcov_k']:.2f} thousand. "
        f"Without reference audit labels, screen sensitivity rotates sharply across tiers: Municipal Residency is crisp in Small employers "
        f"(sensitivity {se_s[2]:.6f} vs Tax {se_s[0]:.6f} and Social {se_s[1]:.6f}), Social Insurance is crisp in Medium employers "
        f"({se_m[1]:.6f} vs Tax {se_m[0]:.6f} and Municipal {se_m[2]:.6f}), and Tax Withholding is crisp in Large employers "
        f"({se_l[0]:.6f} vs Social {se_l[1]:.6f} and Municipal {se_l[2]:.6f}). On held-out Q4 8-cell multinomial patterns (n = {dg['s1']['n_q4']}), "
        f"tier-stratified MLE beats pooled Dawid-Skene by +{dg['s1']['delta_ll_vs_pool_ds']:.3f} log-likelihood points and symmetric Dawid-Skene by "
        f"+{dg['s1']['delta_ll_vs_sym_ds']:.3f}."
    )
    lines.append(
        f"2. **Provincial Informal Self-Employment Undercoverage (+S2, thousands) under complete diary disclosure (Independent Step 2):** "
        f"Province-specific randomized-encouragement 2SLS on the 48,000 deduplicated household interviews (minimum first-stage F = {dg['s2']['first_stage_F_min']:.2f}) "
        f"estimates national informal self-employment undercoverage at **{nat['informal_selfemp_k']:.2f} thousand**: "
        f"**Copenhagen City** {gp['Copenhagen City']['informal_selfemp_k']:.2f} thousand, **Copenhagen Suburbs** {gp['Copenhagen Suburbs']['informal_selfemp_k']:.2f} thousand, "
        f"**East Jutland** {gp['East Jutland']['informal_selfemp_k']:.2f} thousand (band {gp['East Jutland']['s2_band'][0]:.2f} to {gp['East Jutland']['s2_band'][1]:.2f} thousand; "
        f"2SLS Delta = {dg['s2']['delta_2sls']['East Jutland']:.6f} vs OLS slope {dg['s2']['delta_ols']['East Jutland']:.6f}), "
        f"**Funen** {gp['Funen']['informal_selfemp_k']:.2f} thousand (band {gp['Funen']['s2_band'][0]:.2f} to {gp['Funen']['s2_band'][1]:.2f} thousand; "
        f"2SLS Delta = {dg['s2']['delta_2sls']['Funen']:.6f} vs OLS slope {dg['s2']['delta_ols']['Funen']:.6f}), "
        f"**North Zealand** {gp['North Zealand']['informal_selfemp_k']:.2f} thousand, **South Jutland** {gp['South Jutland']['informal_selfemp_k']:.2f} thousand, "
        f"**North Jutland** {gp['North Jutland']['informal_selfemp_k']:.2f} thousand, and **West Zealand** {gp['West Zealand']['informal_selfemp_k']:.2f} thousand. "
        f"Because high-informal households voluntarily select into the diary unencouraged, OLS ({rs['drop_s2_ols']['s2_total_k']:.2f} thousand) and a 300-tree GBDT T-learner "
        f"({rs['drop_s2_gbdt']['s2_total_k']:.2f} thousand) severely overstate East Jutland and Funen; on split-instrument reduced-form prediction, IV RMSE "
        f"({dg['s2']['rmse_rf_jump_iv']:.6f}) beats OLS ({dg['s2']['rmse_rf_jump_ols']:.6f}) by {dg['s2']['f2_ratio_vs_ols']:.3f} times and GBDT "
        f"({dg['s2']['rmse_rf_jump_gbdt']:.6f}) by {dg['s2']['f2_ratio_vs_gbdt']:.3f} times."
    )
    lines.append(
        f"3. **Provincial Non-Payroll Core Workers (+S3, thousands) reconciling complete 2026 marginals with the voluntary sub-register (Independent Step 3):** "
        f"Raking the complete 2021 Census joint sector-by-age matrix to exact 2026 Tax-Sector and Social-Security Age-Band marginals via Deming-Stephan IPF "
        f"and applying 2D cell core rates yields **{nat['nonpayroll_core_k']:.2f} thousand** non-payroll core workers nationally: "
        f"**Copenhagen City** {gp['Copenhagen City']['nonpayroll_core_k']:.2f} thousand, **South Jutland** {gp['South Jutland']['nonpayroll_core_k']:.2f} thousand "
        f"(band {gp['South Jutland']['s3_band'][0]:.2f} to {gp['South Jutland']['s3_band'][1]:.2f} thousand), "
        f"**Copenhagen Suburbs** {gp['Copenhagen Suburbs']['nonpayroll_core_k']:.2f} thousand, **North Jutland** {gp['North Jutland']['nonpayroll_core_k']:.2f} thousand "
        f"(band {gp['North Jutland']['s3_band'][0]:.2f} to {gp['North Jutland']['s3_band'][1]:.2f} thousand), "
        f"**East Jutland** {gp['East Jutland']['nonpayroll_core_k']:.2f} thousand, **North Zealand** {gp['North Zealand']['nonpayroll_core_k']:.2f} thousand, "
        f"**Funen** {gp['Funen']['nonpayroll_core_k']:.2f} thousand, and **West Zealand** {gp['West Zealand']['nonpayroll_core_k']:.2f} thousand. "
        f"Although 1-way sector coverage ({dg['s3']['sec_cov_1way_range'][0]:.4f} to {dg['s3']['sec_cov_1way_range'][1]:.4f}) and 1-way age coverage "
        f"({dg['s3']['age_cov_1way_range'][0]:.4f} to {dg['s3']['age_cov_1way_range'][1]:.4f}) look flat, cell coverage alternates across a 4 by 4 chessboard "
        f"(even cells {dg['s3']['even_cell_cov_mean']:.4f} coverage at {dg['s3']['even_core_rate_mean']:.4f} core rate vs odd cells "
        f"{dg['s3']['odd_cell_cov_mean']:.4f} coverage at {dg['s3']['odd_core_rate_mean']:.4f} core rate). 2D cell rates beat 1-way sector by "
        f"{dg['s3']['f3_ratio_vs_1way_sector']:.3f} times on 2025->2026 RMSE ({dg['s3']['rmse_25to26_cell_2d']:.6f} vs {dg['s3']['rmse_25to26_cell_1way_sector']:.6f}), "
        f"and Census-IPF preserves 2021 cross-product log-odds exactly ({dg['s3']['lodds_dev_census_ipf']:.6f} vs {dg['s3']['lodds_dev_subreg_ipf']:.6f} for sub-register IPF)."
    )
    lines.append("")

    lines.append("## Step-by-Step")
    lines.append("")
    lines.append("### Independent step 1: Unsupervised 3-screen phantom payroll overcoverage deconvolution (-S1)")
    lines.append("")
    lines.append(
        f"1. **Load active payroll baseline and deduplicate screening feed:** Read the {cst['province_count']} `FINAL_2026` rows from "
        f"`provincial_payroll_summary_2026.xlsx` (`Active_2026_Payroll`, total {nat['raw_payroll_k']:.1f} thousand jobs; Small {cst['small_tier_share_pct']}%, "
        f"Medium {cst['medium_tier_share_pct']}%, Large {cst['large_tier_share_pct']}%), excluding the {cl['pilot_rows_excluded']} superseded "
        f"`PRELIMINARY_2025` rows. Load `agency_validation_screens_2026.csv` ({cl['s1_raw_rows']} raw rows), parse mixed ISO ({cl['s1_iso_dates']}) "
        f"and Danish DD/MM/YYYY ({cl['s1_slash_dates']}) dates (max {cl['s1_max_date']}), and drop {cl['s1_dups_removed']} exact `spell_id` batch replays "
        f"to retain {cl['s1_dedup_rows']} unique spells."
    )
    lines.append(
        f"2. **Diagnose tier-flipping screen reliability:** Stratify spells by `employer_tier` (`Small`, `Medium`, `Large`) and fit 3-screen "
        f"Dawid-Skene / Hui-Walter latent-class EM MLE separately per tier (shared screen sensitivities and specificities within tier, province-specific "
        f"prevalences `pi_pt`, label-switching broken by `mean(Se + Sp - 1) > 0`). In every tier, one agency screen is sharp (Municipal {se_s[2]:.6f} in Small, "
        f"Social Insurance {se_m[1]:.6f} in Medium, Tax Withholding {se_l[0]:.6f} in Large) while the other two screens miss most true phantoms."
    )
    lines.append(
        f"3. **Validate out-of-sample on Q4 and compute provincial -S1:** Train on Q1-Q3 and score the exact 8-cell multinomial log-likelihood on held-out "
        f"Q4 (n = {dg['s1']['n_q4']}); tier-stratified MLE improves log-likelihood by +{dg['s1']['delta_ll_vs_pool_ds']:.3f} over pooled Dawid-Skene and "
        f"+{dg['s1']['delta_ll_vs_sym_ds']:.3f} over equal-reliability symmetric Dawid-Skene. Weight `pi_pt` by statutory tier payroll shares and multiply "
        f"by raw provincial payroll across all {cst['step_variants_each']} latent-class variants."
    )
    lines.append(
        f"Result: Provincial phantom payroll overcoverage `-S1` equals Copenhagen City -{gp['Copenhagen City']['phantom_overcov_k']:.2f} thousand "
        f"(band {gp['Copenhagen City']['s1_band'][0]:.2f} to {gp['Copenhagen City']['s1_band'][1]:.2f} thousand), Copenhagen Suburbs "
        f"-{gp['Copenhagen Suburbs']['phantom_overcov_k']:.2f} thousand (band {gp['Copenhagen Suburbs']['s1_band'][0]:.2f} to "
        f"{gp['Copenhagen Suburbs']['s1_band'][1]:.2f} thousand), and national total -{nat['phantom_overcov_k']:.2f} thousand."
    )
    lines.append("")

    lines.append("### Independent step 2: Randomized-encouragement informal self-employment noncompliance scaling (+S2)")
    lines.append("")
    lines.append(
        f"1. **Load household frame and deduplicate interview module:** Read the {cst['province_count']} provincial working-age household frames from "
        f"`provincial_household_frame_2026.xlsx` (total {fig['r1_conformed_spine']['households_total_k']:.1f} thousand households). Load "
        f"`household_informal_diary_2025_2026.csv` ({cl['s2_raw_rows']} raw rows), parse mixed ISO ({cl['s2_iso_dates']}) and Danish DD/MM/YYYY "
        f"({cl['s2_slash_dates']}) dates (max {cl['s2_max_date']}), and drop {cl['s2_dups_removed']} exact `interview_id` replays to retain "
        f"{cl['s2_dedup_rows']} unique household interviews (verifying `informal_weekly_hours / {cst['statutory_week_hours']} = informal_fte_equiv`)."
    )
    lines.append(
        f"2. **Identify causal diary disclosure lift via randomized encouragements:** Encode the two independent randomized outreach assignments "
        f"`Z1` (`anonymity_letter == SENT`) and `Z2` (`enumerator_type == INDEPENDENT_UNI`) and endogenous diary indicator `D` (`DIARY_COMPLETED`). "
        f"Fit province-specific 2SLS of `Y` on `D` instrumented by `(Z1, Z2)`. First-stage strength is decisive in every province (minimum F = "
        f"{dg['s2']['first_stage_F_min']:.2f}; compliance jump `(1,1) vs (0,0)` from {dg['s2']['compliance_min_val']:.4f} in {dg['s2']['compliance_min_prov']} "
        f"to {dg['s2']['compliance_max_val']:.4f} in {dg['s2']['compliance_max_prov']}), exposing massive positive always-taker selection in East Jutland "
        f"(2SLS Delta = {dg['s2']['delta_2sls']['East Jutland']:.6f} vs OLS slope {dg['s2']['delta_ols']['East Jutland']:.6f}) and Funen "
        f"(2SLS Delta = {dg['s2']['delta_2sls']['Funen']:.6f} vs OLS slope {dg['s2']['delta_ols']['Funen']:.6f})."
    )
    lines.append(
        f"3. **Validate via split-instrument reduced-form jump and scale to full disclosure:** Fitting on `Z1 = 0` using `Z2` alone to predict the "
        f"observed `(Z1=1, Z2=1) - (Z1=0, Z2=0)` reduced-form jump confirms IV RMSE {dg['s2']['rmse_rf_jump_iv']:.6f} vs OLS {dg['s2']['rmse_rf_jump_ols']:.6f} "
        f"({dg['s2']['f2_ratio_vs_ols']:.3f} times) and 300-tree GBDT {dg['s2']['rmse_rf_jump_gbdt']:.6f} ({dg['s2']['f2_ratio_vs_gbdt']:.3f} times). "
        f"Evaluate full-disclosure population mean `mu_p(1) = E[Y] + (1 - E[D]) * Delta_p` times `working_age_households_k` across all {cst['step_variants_each']} IV variants."
    )
    lines.append(
        f"Result: Provincial informal self-employment undercoverage `+S2` equals East Jutland +{gp['East Jutland']['informal_selfemp_k']:.2f} thousand "
        f"(band {gp['East Jutland']['s2_band'][0]:.2f} to {gp['East Jutland']['s2_band'][1]:.2f} thousand), Funen +{gp['Funen']['informal_selfemp_k']:.2f} thousand "
        f"(band {gp['Funen']['s2_band'][0]:.2f} to {gp['Funen']['s2_band'][1]:.2f} thousand), and national total +{nat['informal_selfemp_k']:.2f} thousand."
    )
    lines.append("")

    lines.append("### Independent step 3: Census-2021-seeded Deming-Stephan IPF dual-marginal non-payroll raking (+S3)")
    lines.append("")
    lines.append(
        f"1. **Assemble complete frames and deduplicate voluntary sub-registers:** Load the {cst['census_cells_count']}-cell complete 2021 Census joint "
        f"table (`census_2021_nonpayroll_joint.csv`), complete 2025-2026 1-way Tax-Sector marginals (`tax_nonpayroll_sector_marginals_2025_2026.csv`), "
        f"and complete 2025-2026 1-way Social-Security Age-Band marginals (`social_nonpayroll_age_marginals_2025_2026.csv`). Deduplicate "
        f"`voluntary_nonpayroll_subregister_2026.csv` ({cl['s3_2026_raw_rows']} raw rows, dropping {cl['s3_2026_dups_removed']} exact `filing_id` replays to retain "
        f"{cl['s3_2026_dedup_rows']} unique filings) and load `voluntary_nonpayroll_subregister_2025.csv` ({cl['s3_2025_dedup_rows']} filings)."
    )
    lines.append(
        f"2. **Reconstruct complete 2026 joint cell weights via Census-seeded IPF:** For each province, rake the complete 2021 Census `4 x 4` "
        f"(sector x age_band) matrix to the exact 2026 Tax-Sector row totals and Social-Security Age-Band column totals via Deming-Stephan IPF. "
        f"Comparing sub-register headcounts against the raked complete frame exposes the 4 by 4 chessboard selection pattern (even cells "
        f"{dg['s3']['even_cell_cov_mean']:.4f} coverage with {dg['s3']['even_core_rate_mean']:.4f} core rate; odd cells "
        f"{dg['s3']['odd_cell_cov_mean']:.4f} coverage with {dg['s3']['odd_core_rate_mean']:.4f} core rate) hidden behind flat 1-way marginals "
        f"({dg['s3']['sec_cov_1way_range'][0]:.4f} to {dg['s3']['sec_cov_1way_range'][1]:.4f} by sector; "
        f"{dg['s3']['age_cov_1way_range'][0]:.4f} to {dg['s3']['age_cov_1way_range'][1]:.4f} by age)."
    )
    lines.append(
        f"3. **Validate cell structure and compute provincial +S3:** Applying 2025 cell rates to 2026 sub-register cells confirms 2D cell RMSE "
        f"{dg['s3']['rmse_25to26_cell_2d']:.6f} beats 1-way sector {dg['s3']['rmse_25to26_cell_1way_sector']:.6f} by "
        f"{dg['s3']['f3_ratio_vs_1way_sector']:.3f} times, while Census-IPF preserves every 2021 cross-product log-odds ratio exactly "
        f"({dg['s3']['lodds_dev_census_ipf']:.6f} vs {dg['s3']['lodds_dev_subreg_ipf']:.6f} for sub-register-seeded IPF). Multiply each complete "
        f"IPF cell count by its 2026 cell core rate and sum per province across all {cst['step_variants_each']} raking variants."
    )
    lines.append(
        f"Result: Provincial non-payroll core workers `+S3` equals South Jutland +{gp['South Jutland']['nonpayroll_core_k']:.2f} thousand "
        f"(band {gp['South Jutland']['s3_band'][0]:.2f} to {gp['South Jutland']['s3_band'][1]:.2f} thousand), North Jutland "
        f"+{gp['North Jutland']['nonpayroll_core_k']:.2f} thousand (band {gp['North Jutland']['s3_band'][0]:.2f} to "
        f"{gp['North Jutland']['s3_band'][1]:.2f} thousand), and national total +{nat['nonpayroll_core_k']:.2f} thousand."
    )
    lines.append("")

    lines.append("### Combine")
    lines.append("")
    lines.append(
        f"Combine the three independent channel estimates with statutory raw payroll (`Official_c = Raw_c - S1_c + S2_c + S3_c`), compute "
        f"`Net_Gap_Pct_c = {cst['pct_scale']} * (Official_c - Raw_c) / Raw_c`, classify against inclusive `[{cst['neg_tolerance_pct']:.1f}%, "
        f"+{cst['tolerance_pct']:.1f}%]` tolerance, and rank national channels by `abs(Delta)`. Across all {cart['total_combos']} full Cartesian "
        f"combinations (`12 x 12 x 12` blind variants), there are **{cart['flips_prov']}/{cart['total_combos']}** province classification flips and "
        f"**{cart['flips_bridge']}/{cart['total_combos']}** national bridge rank flips, with worst-case tolerance margin "
        f"**{cart['min_prov_margin_pp']:.4f} pp** and worst-case national bridge gaps **+{cart['min_br_gap12_k']:.4f} thousand** (#1 vs #2) and "
        f"**+{cart['min_br_gap23_k']:.4f} thousand** (#2 vs #3). Seed for simulation reproducibility: `SEED = {cst['seed']}` (deterministic across all file-based estimators)."
    )
    lines.append("")

    lines.append("## Alternative Answers / Paths")
    lines.append("")
    lines.append("### Valid routes")
    lines.append("")
    lines.append(
        f"1. **Step 1 alternative consistent latent-class estimators (12 variants):** Direct L-BFGS-B multinomial MLE, closed-form Hui-Walter "
        f"Method of Moments, MAP EM (`alpha = 1` or `2`), spell-level posterior expectations, cell-independent MAP EM, alternate EM initializations, "
        f"Q1-Q3 / Q2-Q4 subsamples, information-weighted deconvolution, and best-screen-per-tier Rogan-Gladen all land inside Copenhagen City "
        f"{gp['Copenhagen City']['s1_band'][0]:.2f} to {gp['Copenhagen City']['s1_band'][1]:.2f} thousand and Copenhagen Suburbs "
        f"{gp['Copenhagen Suburbs']['s1_band'][0]:.2f} to {gp['Copenhagen Suburbs']['s1_band'][1]:.2f} thousand and preserve every provincial call."
    )
    lines.append(
        f"2. **Step 2 alternative consistent IV estimators (12 variants):** Province-specific 2SLS with demographic controls, saturated `(Z1, Z2, Z1*Z2)` "
        f"2SLS, single-instrument Wald (`Z1`, `Z2`, `Z1|Z2`, `Z1+Z2`), LIML with or without covariates, two-step optimal heteroskedasticity-robust GMM IV, "
        f"and 2026-only 2SLS (with or without covariates) all land inside East Jutland {gp['East Jutland']['s2_band'][0]:.2f} to {gp['East Jutland']['s2_band'][1]:.2f} thousand and Funen "
        f"{gp['Funen']['s2_band'][0]:.2f} to {gp['Funen']['s2_band'][1]:.2f} thousand and preserve every provincial call."
    )
    lines.append(
        f"3. **Step 3 alternative complete-frame raking and cell-rate estimators (12 variants):** Unweighted, median, 10%-trimmed, 2025-2026 pooled, and "
        f"Empirical-Bayes shrunk cell core rates, minimum chi-squared raking, minimum Hellinger raking, national Census-2021 seed, two-step 2025->2026 IPF, "
        f"and independence-product marginals all land inside South Jutland {gp['South Jutland']['s3_band'][0]:.2f} to {gp['South Jutland']['s3_band'][1]:.2f} thousand "
        f"and North Jutland {gp['North Jutland']['s3_band'][0]:.2f} to {gp['North Jutland']['s3_band'][1]:.2f} thousand and preserve every provincial call."
    )
    lines.append("")
    lines.append("### Tempting wrong approaches")
    lines.append("")
    lines.append(
        f"1. **Reflex shortcut route (Majority Vote + OLS + 1-Way Sector):** Files national S1 = {rs['reflex']['s1_total_k']:.2f} thousand, "
        f"S2 = {rs['reflex']['s2_total_k']:.2f} thousand, S3 = {rs['reflex']['s3_total_k']:.2f} thousand, inverting the national bridge rank (#1 Informal > #2 Phantom) "
        f"and misclassifying six provinces (flipping Copenhagen City to {rs['reflex']['provinces']['Copenhagen City']['net_gap_pct']:+.2f}% Understated, "
        f"East Jutland to {rs['reflex']['provinces']['East Jutland']['net_gap_pct']:+.2f}% Understated, and South Jutland to "
        f"{rs['reflex']['provinces']['South Jutland']['net_gap_pct']:+.2f}% Within Tolerance). Ruled out by held-out Q4 8-cell log-likelihood, "
        f"split-instrument reduced-form prediction RMSE ({dg['s2']['f2_ratio_vs_ols']:.3f} times worse than IV), and 2025->2026 2D cell RMSE ({dg['s3']['f3_ratio_vs_1way_sector']:.3f} times worse than 2D cells)."
    )
    lines.append(
        f"2. **Rigorous standard ML route (Pooled Dawid-Skene + 300-Tree GBDT T-Learner + Sub-Register-Seeded IPF, plus partial one-fact fixes):** Files national "
        f"S1 = {rs['rigorous_ml']['s1_total_k']:.2f} thousand, S2 = {rs['rigorous_ml']['s2_total_k']:.2f} thousand, S3 = {rs['rigorous_ml']['s3_total_k']:.2f} thousand, "
        f"misclassifying six of the eight provinces (Copenhagen City {rs['rigorous_ml']['provinces']['Copenhagen City']['net_gap_pct']:+.2f}% Overstated, "
        f"East Jutland {rs['rigorous_ml']['provinces']['East Jutland']['net_gap_pct']:+.2f}% Understated, South Jutland "
        f"{rs['rigorous_ml']['provinces']['South Jutland']['net_gap_pct']:+.2f}% Within Tolerance); partial fixes (symmetric Dawid-Skene {rs['one_fact_s1']['s1_total_k']:.2f} thousand, "
        f"pooled national IV {rs['one_fact_s2']['s2_total_k']:.2f} thousand, or Census-IPF with pooled rates {rs['one_fact_s3']['s3_total_k']:.2f} thousand) also fail provincial calls. "
        f"Ruled out by Q4 8-cell LL (+{dg['s1']['delta_ll_vs_pool_ds']:.3f} vs pooled DS, +{dg['s1']['delta_ll_vs_sym_ds']:.3f} vs symmetric DS), "
        f"split-Z reduced-form RMSE ({dg['s2']['f2_ratio_vs_gbdt']:.3f} times vs GBDT), and 2021 Census log-odds invariance ({dg['s3']['lodds_dev_subreg_ipf']:.6f} vs 0.000000)."
    )
    lines.append("")

    out_path = os.path.join(TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Wrote {out_path} ({len(lines)} lines).")


if __name__ == "__main__":
    write_submission()
