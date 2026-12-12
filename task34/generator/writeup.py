#!/usr/bin/env python3
"""task34/generator/writeup.py: Emit task34/submission.md purely from generator/figures.json
in exact 2026-12-07 paste order:
  ## Tags
  ## Final Recommendation
  ## Supplementary Questions
  ## Step-by-Step  (Independent step 1..3 + Combine)
  ## Alternative Answers / Paths  (6 valid routes + 2 tempting wrong approaches)

No ## How is each model stumped? yet (Architecture 5 has no platform run).
Zero em/en dashes, zero markdown tables, zero hard-coded figures absent from figures.json.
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
REGIONS = WD.REGIONS
RN = WD.REGION_NAMES


def _band(b):
    return f"{b[0]:.3f}% to {b[1]:.3f}%"


def _vmap(fig, step_name):
    return {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == step_name}


def build_submission(fig):
    g1, g2, g3 = fig["step1_golden"], fig["step2_golden"], fig["step3_golden"]
    b1, b2, b3 = fig["step1_bands"], fig["step2_bands"], fig["step3_bands"]
    rt = fig["routes"]
    fal = fig["falsification"]
    am = fig["archive_meta"]
    d1 = fig["step1_diag"]
    d2 = fig["step2_diag"]
    d3 = fig["step3_diag"]
    cs1 = d1["cycle_summary"]
    mc = fig["model_constants"]
    p1d = d2["p1_diag_pct"]
    v1 = _vmap(fig, "step1")
    v2 = _vmap(fig, "step2")
    v3 = _vmap(fig, "step3")
    ns_g = rt["golden"]["net_spread_bps"]
    m_bps = fig["margins_bps"]
    reg_tbl = fig["region_table"]

    def _call_str(c):
        return ", ".join(c) if c else "none clear the 200.0 bps screen"

    funded_names = [row["region_name"] for row in reg_tbl if row["funding_decision"] == "FUND"]
    runner_name = next(row["region_name"] for row in reg_tbl if row["funding_decision"] == "RUNNER_UP")
    declined_names = [row["region_name"] for row in reg_tbl if row["funding_decision"] == "DECLINE"]
    funded_phrase = f"{funded_names[0]}, {funded_names[1]}, and {funded_names[2]}"
    declined_phrase = f"{declined_names[0]}, {declined_names[1]}, and {declined_names[2]}"

    supp_item4_lines = [
        "4. Combined 2027 risk-adjusted net credit spread (bps), 200.0 bps screen status, funding decision, and allocated SEK sleeve by regional commercial desk (ranked descending):",
    ]
    for idx_r, row in enumerate(reg_tbl):
        letter = chr(ord("a") + idx_r)
        hurdle_txt = "clears 200.0 bps screen" if row["clears_200bps_hurdle"] else "below 200.0 bps screen"
        supp_item4_lines.append(
            f"{letter}. {row['region_code']} ({row['region_name']}): {row['net_spread_2027_bps']:.2f} bps "
            f"({hurdle_txt}; decision {row['funding_decision']}; sleeve SEK {row['allocated_sleeve_sekm']:.1f}M)"
        )

    combine_desk_parts = []
    for row in reg_tbl:
        rc = row["region_code"]
        if row["funding_decision"] == "FUND":
            tag = f"FUND SEK {row['allocated_sleeve_sekm']:.1f}M"
        elif row["funding_decision"] == "RUNNER_UP":
            tag = "closest runner-up, clears 200.0 bps screen"
        else:
            tag = "DECLINE"
        combine_desk_parts.append(
            f"{rc} {m_bps[rc]:.1f} margin gives {ns_g[rc]:.2f} bps ({tag})"
        )
    combine_desk_str = ", ".join(combine_desk_parts[:-1]) + ", and " + combine_desk_parts[-1]

    third_row = reg_tbl[fig["top_k"] - 1]
    fourth_row = reg_tbl[fig["top_k"]]

    lines = [
        "## Tags",
        "",
        "Domain: Banking, Credit & Financial Risk",
        "Subdomain: Credit Scoring & PD Modeling",
        "Analysis type: Forecasting & Predictive Modeling",
        "",
        "## Final Recommendation",
        "",
        (
            f"Fund {funded_phrase} with equal sleeves from Svealand Kredit- och Handelsbank's "
            f"2027 SME credit-expansion budget under {WD.BRIEF_CODE}, keeping {runner_name} as the closest "
            f"runner-up and declining {declined_phrase} rather than funding Jonkoping, Karlstad, and Orebro "
            "as standard single-book credit scorecards indicate. "
            f"Cycle-rebuilt working-capital overdraft default rates separate late-December cleared Uppsala at "
            f"{g1['UPP']:.3f}% from stretched high-turnover Orebro at {g1['ORB']:.3f}%. "
            f"Deconvolved active SME term-loan default rates separate prime Linkoping at {g2['LNK']:.3f}% "
            f"from distressed Jonkoping at {g2['JNK']:.3f}%. "
            f"Parent-maturity-adjusted commercial real estate SPV default rates separate resilient Malmo at "
            f"{g3['MLM']:.3f}% from bond-wall-exposed Karlstad at {g3['KRL']:.3f}%."
        ),
        "",
        "## Supplementary Questions",
        "",
        f"### {GF['csv']}",
        "Seven-row regional forecast export listing each desk's 2027 12-month default rates by sub-book, expected loss, risk-adjusted net credit spread, screen pass flag, funding decision, and SEK sleeve.",
        "",
        "1. Projected 2027 12-month SME working-capital overdraft default rate (%) by regional commercial desk:",
        f"a. UPP (Uppsala): {g1['UPP']:.3f}% (admissible band {_band(b1['UPP'])})",
        f"b. LNK (Linkoping): {g1['LNK']:.3f}% (admissible band {_band(b1['LNK'])})",
        f"c. MLM (Malmo): {g1['MLM']:.3f}% (admissible band {_band(b1['MLM'])})",
        f"d. UME (Umea): {g1['UME']:.3f}% (admissible band {_band(b1['UME'])})",
        f"e. ORB (Orebro): {g1['ORB']:.3f}% (admissible band {_band(b1['ORB'])})",
        f"f. JNK (Jonkoping): {g1['JNK']:.3f}% (admissible band {_band(b1['JNK'])})",
        f"g. KRL (Karlstad): {g1['KRL']:.3f}% (admissible band {_band(b1['KRL'])})",
        "",
        "2. Projected 2027 12-month active SME term-loan portfolio default rate (%) by regional commercial desk:",
        f"a. UPP (Uppsala): {g2['UPP']:.3f}% (admissible band {_band(b2['UPP'])})",
        f"b. LNK (Linkoping): {g2['LNK']:.3f}% (admissible band {_band(b2['LNK'])})",
        f"c. MLM (Malmo): {g2['MLM']:.3f}% (admissible band {_band(b2['MLM'])})",
        f"d. UME (Umea): {g2['UME']:.3f}% (admissible band {_band(b2['UME'])})",
        f"e. ORB (Orebro): {g2['ORB']:.3f}% (admissible band {_band(b2['ORB'])})",
        f"f. JNK (Jonkoping): {g2['JNK']:.3f}% (admissible band {_band(b2['JNK'])})",
        f"g. KRL (Karlstad): {g2['KRL']:.3f}% (admissible band {_band(b2['KRL'])})",
        "",
        "3. Projected 2027 12-month commercial real estate SPV portfolio default rate (%) by regional commercial desk:",
        f"a. UPP (Uppsala): {g3['UPP']:.3f}% (admissible band {_band(b3['UPP'])})",
        f"b. LNK (Linkoping): {g3['LNK']:.3f}% (admissible band {_band(b3['LNK'])})",
        f"c. MLM (Malmo): {g3['MLM']:.3f}% (admissible band {_band(b3['MLM'])})",
        f"d. UME (Umea): {g3['UME']:.3f}% (admissible band {_band(b3['UME'])})",
        f"e. ORB (Orebro): {g3['ORB']:.3f}% (admissible band {_band(b3['ORB'])})",
        f"f. JNK (Jonkoping): {g3['JNK']:.3f}% (admissible band {_band(b3['JNK'])})",
        f"g. KRL (Karlstad): {g3['KRL']:.3f}% (admissible band {_band(b3['KRL'])})",
        "",
        *supp_item4_lines,
        "",
        f"### {GF['xlsx']}",
        "Seven-sheet calculation workbook opening on Executive_Call and linking Regional_Net_Spreads live to WC_Cycle_Book, Term_Loan_Book, CRE_SPV_Book, Model_Checks, and Method_Comparisons.",
        "",
        f"### {GF['pptx']}",
        "Six-slide Board of Directors briefing opening on Slide 1 with the funding recommendation and spread chart, book-level empirical risk cases on Slides 2 to 4, archive consistency and specification stability on Slide 5, and the final regional schedule on Slide 6.",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: 2027 SME working-capital overdraft default rate by regional desk",
        (
            f"1. Normalize whitespace and case variations in regional desk codes, parse mixed ISO and DD/MM/YYYY "
            f"dates, and deduplicate exact batch re-runs across wc_closed_book_2022_2025.csv "
            f"({am['wc_closed_unique']:,} unique closed 2022 to 2025 snapshots covering 2023 to 2026 performance "
            f"years), wc_active_book_2026q4.csv ({am['wc_active_unique']:,} performing year-end 2026 lines), "
            f"wc_clearing_flows_2022_2026.csv ({am['wc_flows_unique']:,} unique dated operating-account clearing "
            f"transactions), and macro_credit_index_2022_2027.csv (2027 neutral baseline {mc['macro_2027']:.2f} "
            f"per {WD.BRIEF_CODE} Section 3.1). Compute unclipped net overdraft utilization "
            f"u_snap = net_drawn_sek / committed_limit_sek directly per {WD.BRIEF_CODE} Section 3.1."
        ),
        (
            f"2. For each borrower-year, parse recurring SUPPLIER_SETTLEMENT and TAX_REMITTANCE clearing dates "
            f"and positive integer SEK batch amounts from wc_clearing_flows_2022_2026.csv to obtain elapsed days "
            f"since each rail's last clearing before 31 December (s_sup, s_tax) and inter-event daily accrual "
            f"run-rates normalized by committed limit (sum of batches after the first clearing divided by the "
            f"day span from first to last clearing and committed_limit_sek). Reconstruct off-ledger accrued "
            f"payables a_sup = r_sup * s_sup and a_tax = r_tax * s_tax and peak working-capital utilization "
            f"u_rebuilt = u_snap + a_sup + a_tax. Across the closed 2022 to 2025 book, u_snap moves one-for-one "
            f"against accrued off-ledger payables with conservation slope {d1['cons_slope']:.3f} (theory {mc['cons_slope_theory']:.3f}), "
            f"and within the matched utilization band {mc['f1_u_lo']:.2f} to {mc['f1_u_hi']:.2f}, high-accrual "
            f"borrowers (a_tot >= {mc['f1_accr_hi']:.2f}) defaulted at {d1['f1_hi_obs_pct']:.2f}% vs "
            f"{d1['f1_lo_obs_pct']:.2f}% for low-accrual borrowers (a_tot <= {mc['f1_accr_lo']:.2f}), an observed "
            f"gap of {fal['F1_wc_accrual_gap_pp']['obs']:.2f} percentage points."
        ),
        (
            f"3. Compare hurried scorecards against the cycle-rebuilt model on the active 2026Q4 book (all binary "
            f"GLMs fitted by deterministic BFGS with L2 ridge penalty {mc['glm_l2_penalty']:.4f}): a face-value "
            f"u_snap logit misreads late-December cleared Uppsala (mean u_snap {cs1['UPP']['u_snap_mean']:.3f}, "
            f"mean a_tot {cs1['UPP']['a_tot_mean']:.3f}, rebuilt {cs1['UPP']['u_rebuilt_mean']:.3f}) at "
            f"{rt['reflex']['wc']['UPP']:.3f}% and mid-October cleared high-turnover Orebro (mean u_snap "
            f"{cs1['ORB']['u_snap_mean']:.3f}, mean a_tot {cs1['ORB']['a_tot_mean']:.3f}, rebuilt "
            f"{cs1['ORB']['u_rebuilt_mean']:.3f}) at {rt['reflex']['wc']['ORB']:.3f}% (closed-book check "
            f"{fal['F1_wc_accrual_gap_pp']['reflex']:.2f} pp vs observed {fal['F1_wc_accrual_gap_pp']['obs']:.2f} pp). "
            f"A region-FE logit adding annual clearing ratios, settlement counts, mean batch sizes, and December "
            f"outflows still files UPP {rt['rigorous']['wc']['UPP']:.3f}% and ORB "
            f"{rt['rigorous']['wc']['ORB']:.3f}% (check {fal['F1_wc_accrual_gap_pp']['rigorous']:.2f} pp). "
            f"Adding raw elapsed days without firm daily run-rates fails because low-turnover Umea also has long "
            f"elapsed days, filing UPP {rt['ofs_S1']['wc']['UPP']:.3f}%, ORB {rt['ofs_S1']['wc']['ORB']:.3f}%, "
            f"and UME {rt['ofs_S1']['wc']['UME']:.3f}% (check {fal['F1_wc_accrual_gap_pp']['one_fact']:.2f} pp), "
            f"while rebuilding supplier accruals without VAT files UPP {rt['sup_only_S1']['wc']['UPP']:.3f}% and "
            f"ORB {rt['sup_only_S1']['wc']['ORB']:.3f}%."
        ),
        (
            f"4. Fit the deterministic probit GLM (L2 ridge penalty {mc['glm_l2_penalty']:.4f}) on the "
            f"{am['wc_closed_unique']:,} closed 2022 to 2025 lines using u_rebuilt, uc_score_z, equity_ratio_z, "
            f"and performance_year macro index (matches the closed-book matched-band gap at "
            f"{fal['F1_wc_accrual_gap_pp']['golden']:.2f} pp vs observed {fal['F1_wc_accrual_gap_pp']['obs']:.2f} pp; "
            f"error {fal['F1_err_pp']['golden']:.3f} pp), then score all {am['wc_active_unique']:,} active "
            f"year-end 2026 lines at M_2027 = {mc['macro_2027']:.2f} with equal facility counts by desk "
            f"(deterministic BFGS optimization; data archive seed {fig['seed']})."
        ),
        (
            f"5. Result: 2027 working-capital overdraft default rates are UPP {g1['UPP']:.3f}% (band {_band(b1['UPP'])}), "
            f"LNK {g1['LNK']:.3f}% (band {_band(b1['LNK'])}), MLM {g1['MLM']:.3f}% (band {_band(b1['MLM'])}), "
            f"UME {g1['UME']:.3f}% (band {_band(b1['UME'])}), ORB {g1['ORB']:.3f}% (band {_band(b1['ORB'])}), "
            f"JNK {g1['JNK']:.3f}% (band {_band(b1['JNK'])}), and KRL {g1['KRL']:.3f}% (band {_band(b1['KRL'])})."
        ),
        "",
        "### Independent step 2: 2027 active SME term-loan default rate by regional desk",
        (
            f"1. Deduplicate exact batch re-runs and standardize regional desk codes in "
            f"tl_quarterly_ratings_2022_2025.csv ({am['tl_hist_unique']:,} unique loan-years across 2022 to 2025) "
            f"and tl_quarterly_ratings_2026.csv ({am['tl_2026_unique']:,} unique active 2026 term loans) into "
            f"exact {d2['tl_path_state_count']}-state quarterly grade path count vectors across (G1, G2, G3, G4)^4."
        ),
        (
            f"2. Compare 2026 quarterly transition behavior against 2022 to 2025 using unweighted 4-grade diagonal "
            f"means for 1-step retention mean(diag(P1)) and Chapman-Kolmogorov 2-step excess "
            f"mean(diag(P2) - diag(P1^2)): 1-step retention averaged {d2['hist_p1_diag_pct']:.1f}% in 2022 to 2025 "
            f"across all desks, and stays high in 2026 for ORB ({p1d['ORB']:.1f}%) and KRL ({p1d['KRL']:.1f}%), "
            f"but collapses to {p1d['LNK']:.1f}% in LNK and {p1d['JNK']:.1f}% in JNK, accompanied by a non-monotone "
            f"Chapman-Kolmogorov 2-step excess (peaking at {d2['ck_obs_pp']['UPP']:.3f} and "
            f"{d2['ck_obs_pp']['MLM']:.3f} pp in moderate-noise UPP and MLM, and compressing to "
            f"{d2['ck_obs_pp']['LNK']:.3f} and {d2['ck_obs_pp']['JNK']:.3f} pp in high-noise LNK and JNK; LNK/JNK "
            f"mean {fal['F2_tl_ck_excess_diag_pp']['obs']:.2f} pp). Hurried empirical Q4 grade PDs file LNK "
            f"{rt['reflex']['tl']['LNK']:.3f}% and JNK {rt['reflex']['tl']['JNK']:.3f}%, a 4-quarter lagged logit "
            f"trained on 2022 to 2025 files LNK {rt['rigorous']['tl']['LNK']:.3f}% and JNK "
            f"{rt['rigorous']['tl']['JNK']:.3f}%, and a 4-quarter rounded median grade suffers boundary truncation "
            f"to LNK {rt['ofs_S2']['tl']['LNK']:.3f}% and JNK {rt['ofs_S2']['tl']['JNK']:.3f}%; all three predict "
            f"0.00 pp Chapman-Kolmogorov excess and are ruled out."
        ),
        (
            f"3. Jointly fit the 4-state latent Markov transition matrix T4, baseline misclassification rate and "
            f"geometric decay (fitted at {d2['hist_decay_hat']:.3f}, rounding to {d2['hist_decay_2dp']:.2f} on "
            f"2022 to 2025), and latent 12-month default rates ({d2['d_latent_pct'][0]:.3f}%, "
            f"{d2['d_latent_pct'][1]:.3f}%, {d2['d_latent_pct'][2]:.3f}%, {d2['d_latent_pct'][3]:.3f}%) by maximum "
            f"likelihood on the 2022 to 2025 panel. Then fit each desk's 2026 initial latent mix and row-normalized "
            f"geometric distance-decay symmetric ordinal emission "
            f"P(obs=j | true=i) = eps_b * decay_b^(|i-j|-1) / sum_(k!=i) decay_b^(|i-k|-1) over (pi0_b, eps_b, decay_b) "
            f"via multi-start MLE (eps_hat {d2['eps_2026_hats']['LNK']:.3f} LNK, {d2['eps_2026_hats']['JNK']:.3f} JNK, "
            f"{d2['eps_2026_hats']['UME']:.3f} UME vs {d2['eps_2026_hats']['ORB']:.3f} ORB and "
            f"{d2['eps_2026_hats']['KRL']:.3f} KRL; beating Gaussian-binned boundary emission by "
            f"{d2['sf11_delta_ll_total']:.2f} log-likelihood points on LNK, JNK, and UME and "
            f"{d2['sf11_delta_ll_all7']:.2f} across all seven desks). Compute each loan's posterior expected 2027 "
            f"default probability from its 4-quarter path (matches Chapman-Kolmogorov excess at "
            f"{fal['F2_tl_ck_excess_diag_pp']['golden']:.2f} pp vs observed "
            f"{fal['F2_tl_ck_excess_diag_pp']['obs']:.2f} pp; deterministic MLE, data archive seed {fig['seed']})."
        ),
        (
            f"4. Result: 2027 active SME term-loan default rates are UPP {g2['UPP']:.3f}% (band {_band(b2['UPP'])}), "
            f"LNK {g2['LNK']:.3f}% (band {_band(b2['LNK'])}), MLM {g2['MLM']:.3f}% (band {_band(b2['MLM'])}), "
            f"UME {g2['UME']:.3f}% (band {_band(b2['UME'])}), ORB {g2['ORB']:.3f}% (band {_band(b2['ORB'])}), "
            f"JNK {g2['JNK']:.3f}% (band {_band(b2['JNK'])}), and KRL {g2['KRL']:.3f}% (band {_band(b2['KRL'])})."
        ),
        "",
        "### Independent step 3: 2027 commercial real estate SPV default rate by regional desk",
        (
            f"1. Deduplicate cre_spv_history_2022_2025.csv ({am['cre_hist_unique']:,} closed SPV-years) and load "
            f"performing year-end 2026 exposures from cre_spv_book_2026q4.csv ({am['cre_book26_rows']:,} SPVs "
            f"marked PERFORMING per {WD.BRIEF_CODE} Section 3.3), joining every SPV on (parent_group_id, "
            f"snapshot_year) to parent_group_register.csv ({am['cre_parents_rows']:,} parent snapshots) and "
            f"aggregating all eight forward quarters (dq = 1 to 8) of nordic_debt_maturity_schedule.csv "
            f"({am['cre_maturity_rows']:,} scheduled obligations) divided by consolidated_assets_sekm."
        ),
        (
            f"2. Audit lead-time cross-default timing in the closed 2022 to 2025 archive: SPVs whose parent "
            f"faces a next-year Q1 to Q3 (dq = 5 to 7) unrefinanced maturity shortfall of at least "
            f"{mc['f3_hi_thresh_pct']:.0f}% of consolidated assets (with same-year Q1 to Q2 shortfall below "
            f"{mc['f3_lo_thresh_pct']:.0f}%) defaulted at {d3['hist_next_q1q3_obs_pd_pct']:.2f}%, whereas "
            f"performing SPVs with same-year Q1 to Q2 shortfall of at least {mc['f3_hi_thresh_pct']:.0f}% "
            f"(and next-year Q1 to Q3 shortfall below {mc['f3_lo_thresh_pct']:.0f}%) defaulted at "
            f"{d3['hist_curr_q1q2_obs_pd_pct']:.2f}%, a gap of {fal['F3_cre_premat_gap_pp']['obs']:.2f} "
            f"percentage points. Hurried standalone SPV scorecards file MLM {rt['reflex']['cre']['MLM']:.3f}% "
            f"and KRL {rt['reflex']['cre']['KRL']:.3f}% (gap {fal['F3_cre_premat_gap_pp']['reflex']:.2f} pp), "
            f"parent-linked same-year 2027 shortfall scorecards file MLM {rt['rigorous']['cre']['MLM']:.3f}% "
            f"and KRL {rt['rigorous']['cre']['KRL']:.3f}% (gap {fal['F3_cre_premat_gap_pp']['rigorous']:.2f} pp), "
            f"and raw {mc['cre_horizon_months']}-month parent debt over assets files MLM {rt['ofs_S3']['cre']['MLM']:.3f}% and KRL "
            f"{rt['ofs_S3']['cre']['KRL']:.3f}% (gap {fal['F3_cre_premat_gap_pp']['one_fact']:.2f} pp); all "
            f"three are ruled out by closed-archive cross-default dynamics."
        ),
        (
            f"3. Fit the joint Gaussian lead-time kernel logistic MLE across all 8 forward maturity quarters "
            f"using pooled parent liquidity against kernel-weighted maturities "
            f"(max(0, sum_q w_q * mat_q - liquidity) / assets, peaking at {d3['mu_q_hat']:.2f} quarters with "
            f"log-likelihood gain {d3['delta_ll_over_spv']:.2f} (LR statistic {d3['lr_stat_over_spv']:,.2f}) over "
            f"standalone SPV controls, NLL {d3['kernel_mle_nll']:.2f} vs {d3['kernel_sumsf_nll']:.2f} for "
            f"per-quarter shortfall weighting), matching the closed-archive gap at {d3['f3_golden_2dp']:.2f} pp vs "
            f"observed {fal['F3_cre_premat_gap_pp']['obs']:.2f} pp. Score all {am['cre_book26_rows']:,} performing "
            f"Dec-2026 SPVs (where MLM concentrates in survived Q1 to Q2 2027 walls at "
            f"{d3['wall_summary']['MLM']['share_q12_2027_shortfall_pct']:.1f}% vs KRL concentrated in 2028 Q1 to "
            f"Q3 walls at {d3['wall_summary']['KRL']['share_q1_q3_2028_shortfall_pct']:.1f}%; deterministic MLE, "
            f"data archive seed {fig['seed']})."
        ),
        (
            f"4. Result: 2027 commercial real estate SPV default rates are UPP {g3['UPP']:.3f}% (band {_band(b3['UPP'])}), "
            f"LNK {g3['LNK']:.3f}% (band {_band(b3['LNK'])}), MLM {g3['MLM']:.3f}% (band {_band(b3['MLM'])}), "
            f"UME {g3['UME']:.3f}% (band {_band(b3['UME'])}), ORB {g3['ORB']:.3f}% (band {_band(b3['ORB'])}), "
            f"JNK {g3['JNK']:.3f}% (band {_band(b3['JNK'])}), and KRL {g3['KRL']:.3f}% (band {_band(b3['KRL'])})."
        ),
        "",
        "### Combine",
        (
            f"1. Apply the pinned {WD.BRIEF_CODE} Section 2.2 net credit spread identity "
            f"NetSpread_b = Margin_b - 100 * (0.35 * 0.65 * PD_WC_b + 0.35 * 0.60 * PD_TL_b + 0.30 * 0.56 * PD_CRE_b) "
            f"using DESK_MARGINS in book_parameters_2027.xlsx: {combine_desk_str}. All three Top-3 desks clear "
            f"the 200.0 bps screen and absorb the full SEK {fig['budget_sekm']:.1f}M budget in equal SEK "
            f"{fig['sleeve_sekm']:.1f}M sleeves; UME is the closest runner-up."
        ),
        (
            f"2. Independence across the three books: dropping any single latent correction flips a trap desk "
            f"into the Top-3 slate (omitting WC accrual reconstruction gives {_call_str(rt['S1_dropped']['call'])} "
            f"with ORB {rt['S1_dropped']['net_spread_bps']['ORB']:.2f} bps; omitting TL HMM deconvolution gives "
            f"{_call_str(rt['S2_dropped']['call'])} with LNK {rt['S2_dropped']['net_spread_bps']['LNK']:.2f} bps "
            f"and JNK {rt['S2_dropped']['net_spread_bps']['JNK']:.2f} bps; omitting CRE 2028 maturity walls gives "
            f"{_call_str(rt['S3_dropped']['call'])} with KRL {rt['S3_dropped']['net_spread_bps']['KRL']:.2f} bps). "
            f"Dropping any two books flips the slate to {_call_str(rt['S1+S2_dropped']['call'])} (WC+TL), "
            f"{_call_str(rt['S1+S3_dropped']['call'])} (WC+CRE), or {_call_str(rt['S2+S3_dropped']['call'])} "
            f"(TL+CRE), while fixing any single book alone on baseline scorecards still calls "
            f"{_call_str(rt['S1_only_fixed']['call'])}, {_call_str(rt['S2_only_fixed']['call'])}, or "
            f"{_call_str(rt['S3_only_fixed']['call'])}. Two-sided over-corrections also flip the call (adding "
            f"full clearing batch sizes onto WC u_snap at scoring time gives {_call_str(rt['over_S1']['call'])}, "
            f"and refitting on full batch sizes flips the slate to {_call_str(rt['over_S1_refit']['call'])}; "
            f"uniform TL eps = {mc['over_s2_eps']:.2f} inversion gives {_call_str(rt['over_S2']['call'])}; "
            f"scaling CRE shortfall {mc['over_s3_mult']:.1f}x gives {_call_str(rt['over_S3']['call'])})."
        ),
        (
            f"3. Margins and empirical forcing: third-ranked {third_row['region_code']} "
            f"({third_row['net_spread_2027_bps']:.2f} bps) clears fourth-ranked runner-up {fourth_row['region_code']} "
            f"({fourth_row['net_spread_2027_bps']:.2f} bps) by {fig['golden_top3_gap_bps']:.2f} bps, with every desk "
            f"at least {fig['min_margin_to_spread_ratio']:.2f}x its {mc['family_variant_count']}-variant spread "
            f"clear of the funding line. Across all {fig['cartesian_variant_count']:,} Cartesian combinations "
            f"(15 x 13 x 13 specifications) there are {fig['cartesian_flips']} flips and minimum Top-3 clearance "
            f"stays {fig['cartesian_min_top3_gap_bps']:.2f} bps; all six +/-10% channel PD stress perturbations "
            f"preserve the identical funded slate (LNK, MLM, UPP), and composite closed-archive MAE across the "
            f"three archive checks is {fal['composite_mae_pp']['golden']:.3f} pp vs "
            f"{fal['composite_mae_pp']['rigorous']:.2f} pp for standard multi-feature scorecards and "
            f"{fal['composite_mae_pp']['reflex']:.2f} pp for baseline single-book scorecards."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Alternative binary links (logit or cloglog) or unconstrained multi-slope accrual terms "
            f"(free 2-term u_snap + a_tot or free 3-term u_snap, a_sup, a_tax, L2 ridge {mc['glm_l2_penalty']:.4f}) "
            f"on Step 1: logit link gives UPP {v1['logit_comb_gap_22_25']['UPP']:.3f}% and ORB "
            f"{v1['logit_comb_gap_22_25']['ORB']:.3f}%; free 3-term probit gives UPP "
            f"{v1['probit_free3_gap_22_25']['UPP']:.3f}% and ORB {v1['probit_free3_gap_22_25']['ORB']:.3f}%; "
            f"quadratic and piecewise hinge splines (knots {mc['wc_spline_knot_1']:.2f} and "
            f"{mc['wc_spline_knot_2']:.2f}) give UPP {v1['probit_quad_gap_22_25']['UPP']:.3f}% to "
            f"{v1['probit_spline_gap_22_25']['UPP']:.3f}% and ORB {v1['probit_quad_gap_22_25']['ORB']:.3f}% to "
            f"{v1['probit_spline_gap_22_25']['ORB']:.3f}%; all land inside Step 1 bands and keep the identical "
            f"funded call (LNK, MLM, UPP)."
        ),
        (
            f"2. Alternative clearing-rate estimators (annual total divided by year days, last batch divided by "
            f"last gap, or median batch-to-gap ratio), region fixed effects, or 2023 to 2025 estimation window "
            f"on Step 1: annual rate gives UPP {v1['probit_comb_ann_22_25']['UPP']:.3f}% and ORB "
            f"{v1['probit_comb_ann_22_25']['ORB']:.3f}%; last-gap rate gives UPP "
            f"{v1['probit_comb_last_22_25']['UPP']:.3f}% and ORB {v1['probit_comb_last_22_25']['ORB']:.3f}%; "
            f"region FE gives UPP {v1['probit_comb_regFE']['UPP']:.3f}% and ORB "
            f"{v1['probit_comb_regFE']['ORB']:.3f}%; 2023 to 2025 window gives UPP "
            f"{v1['probit_comb_23_25']['UPP']:.3f}% and ORB {v1['probit_comb_23_25']['ORB']:.3f}%; all hold the call."
        ),
        (
            f"3. Free 3-parameter row-equal symmetric emission, fixed decay (0.40 or 0.60), or regional marginal "
            f"deconvolution (pi_Q4 @ d) on Step 2: free 3-parameter symmetric gives LNK "
            f"{v2['hmm_freesym_post']['LNK']:.3f}% and JNK {v2['hmm_freesym_post']['JNK']:.3f}%; regional marginal "
            f"deconvolution gives LNK {v2['hmm_joint_4q_marg']['LNK']:.3f}% and JNK "
            f"{v2['hmm_joint_4q_marg']['JNK']:.3f}%; all stay inside Step 2 bands and hold the call."
        ),
        (
            f"4. Three-quarter (Q2 to Q4 2026) path likelihood or shorter historical training windows (2023 to 2025 "
            f"or 2024 to 2025) on Step 2: Q1-marginalized 3-quarter path likelihood gives LNK "
            f"{v2['hmm_joint_3q_post']['LNK']:.3f}% and JNK {v2['hmm_joint_3q_post']['JNK']:.3f}% (direct "
            f"Q2-start 3-quarter HMM with free decay gives LNK {d2['hmm_3q_q2start']['LNK']:.3f}% and JNK "
            f"{d2['hmm_3q_q2start']['JNK']:.3f}%); 2023 to 2025 history gives LNK "
            f"{v2['hmm_joint_2023_25']['LNK']:.3f}% and JNK {v2['hmm_joint_2023_25']['JNK']:.3f}%; all hold the call."
        ),
        (
            f"5. Non-parametric horizon-bucket shortfall GLMs separating Q1-Q2 from Q3 onward on Step 3: "
            f"4-bucket (Q1-Q2, Q3-Q4, Q5-Q7, Q8) logit gives MLM {v3['cre_buckets4_logit']['MLM']:.3f}% and "
            f"KRL {v3['cre_buckets4_logit']['KRL']:.3f}%; 8-quarter individual dq = 1 to 8 logit gives MLM "
            f"{v3['cre_buckets8_logit']['MLM']:.3f}% and KRL {v3['cre_buckets8_logit']['KRL']:.3f}%; "
            f"Q3 to Q7 window (Q1-Q2, Q3-Q7, Q8) gives MLM {v3['cre_win_q3_q7_logit']['MLM']:.3f}% and KRL "
            f"{v3['cre_win_q3_q7_logit']['KRL']:.3f}%; Q4 to Q7 window (Q1-Q2, Q3, Q4-Q7, Q8) gives MLM "
            f"{v3['cre_win_q4_q7_logit']['MLM']:.3f}% and KRL {v3['cre_win_q4_q7_logit']['KRL']:.3f}%; "
            f"all stay inside Step 3 bands and hold the call."
        ),
        (
            f"6. Kernel probit, region fixed effects, or 2023 to 2025 training window on Step 3 across all "
            f"{fig['cartesian_variant_count']:,} Cartesian combinations: kernel probit gives MLM "
            f"{v3['cre_kernel_probit_22_25']['MLM']:.3f}% and KRL {v3['cre_kernel_probit_22_25']['KRL']:.3f}%; "
            f"every Cartesian combination clears UME by at least {fig['cartesian_min_top3_gap_bps']:.2f} bps and "
            f"funds LNK, MLM, and UPP."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"1. Standard baseline and multi-feature single-book credit scorecards (face-value u_snap or region-FE "
            f"with annual clearing ratios and December outflows on WC, empirical 2022 to 2025 Q4 grade PDs or "
            f"4-quarter lagged logit on TL, and standalone SPV LTV/DSCR or parent-linked same-year 2027 shortfall "
            f"on CRE): baseline files UPP WC {rt['reflex']['wc']['UPP']:.3f}%, ORB WC "
            f"{rt['reflex']['wc']['ORB']:.3f}%, LNK TL {rt['reflex']['tl']['LNK']:.3f}%, JNK TL "
            f"{rt['reflex']['tl']['JNK']:.3f}%, MLM CRE {rt['reflex']['cre']['MLM']:.3f}%, and KRL CRE "
            f"{rt['reflex']['cre']['KRL']:.3f}% (call {_call_str(rt['reflex']['call'])}); multi-feature rigorous "
            f"scorecards file UPP WC {rt['rigorous']['wc']['UPP']:.3f}%, ORB WC "
            f"{rt['rigorous']['wc']['ORB']:.3f}%, LNK TL {rt['rigorous']['tl']['LNK']:.3f}%, JNK TL "
            f"{rt['rigorous']['tl']['JNK']:.3f}%, MLM CRE {rt['rigorous']['cre']['MLM']:.3f}%, and KRL CRE "
            f"{rt['rigorous']['cre']['KRL']:.3f}% (call {_call_str(rt['rigorous']['call'])}). Both are ruled out "
            f"by {WD.BRIEF_CODE} Section 4.1 ('selected and verified on out-of-sample predictive accuracy and "
            f"cross-archive empirical consistency across closed 2022 to 2026 historical periods') and closed-archive "
            f"data checks (composite MAE {fal['composite_mae_pp']['rigorous']:.2f} pp multi-feature and "
            f"{fal['composite_mae_pp']['reflex']:.2f} pp baseline vs {fal['composite_mae_pp']['golden']:.3f} pp adopted)."
        ),
        (
            f"2. Direct raw historical close-out averages, close-out recalibration, or partial one-fact fixes "
            f"(raw elapsed days without firm daily accrual rates giving UPP {rt['ofs_S1']['wc']['UPP']:.3f}%, "
            f"ORB {rt['ofs_S1']['wc']['ORB']:.3f}%, UME {rt['ofs_S1']['wc']['UME']:.3f}%, and call "
            f"{_call_str(rt['ofs_S1']['call'])}; supplier-only rebuild omitting VAT giving UPP "
            f"{rt['sup_only_S1']['wc']['UPP']:.3f}% and ORB {rt['sup_only_S1']['wc']['ORB']:.3f}%; 4-quarter "
            f"median TL grade giving LNK {rt['ofs_S2']['tl']['LNK']:.3f}% and JNK "
            f"{rt['ofs_S2']['tl']['JNK']:.3f}% and call {_call_str(rt['ofs_S2']['call'])}; raw {mc['cre_horizon_months']}-month parent "
            f"debt ratio giving MLM {rt['ofs_S3']['cre']['MLM']:.3f}% and KRL {rt['ofs_S3']['cre']['KRL']:.3f}% "
            f"and call {_call_str(rt['ofs_S3']['call'])}; recalibrated close-out scaling giving call "
            f"{_call_str(rt['calibrated']['call'])}): all invert the funded regional slate and are ruled out by "
            f"{WD.BRIEF_CODE} Section 4.1 and closed-archive data checks (composite MAE "
            f"{fal['composite_mae_pp']['one_fact']:.2f} pp partial fixes and "
            f"{fal['composite_mae_pp']['direct']:.2f} pp raw averages vs {fal['composite_mae_pp']['golden']:.3f} pp "
            f"adopted) plus {WD.BRIEF_CODE} Section 4.2."
        ),
        "",
    ]
    return "\n".join(lines)


def main():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        fig = json.load(fh)
    text = build_submission(fig)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    out_path = os.path.join(TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"Wrote {out_path} ({len(text):,} chars)")


if __name__ == "__main__":
    main()
