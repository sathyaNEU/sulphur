#!/usr/bin/env python3
"""ag_task12/generator/writeup.py: Draft ag_task12/submission.md strictly from
generator/figures.json (Architecture v7) in the exact paste order required by the 2026-12-07 spec:
  ## Tags -> ## Final Recommendation -> ## Supplementary Questions ->
  ## Step-by-Step -> ## Alternative Answers / Paths
(How is each model stumped? is intentionally omitted until Stage 6 after Response 1.)
Read-only on figures.json (H33 clean). Zero markdown tables, zero em dashes, zero LLM filler,
zero typed figures.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

SECTORS = WD.SECTORS
LABELS = WD.SECTOR_LABELS


def _load_figures():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def _fmt_band(lo, hi):
    return f"CAD {lo:.2f} million to CAD {hi:.2f} million"


def render_submission(fig):
    s1 = fig["step1_golden"]
    s2 = fig["step2_golden"]
    s3 = fig["step3_golden"]
    b1 = fig["step1_bands"]
    b2 = fig["step2_bands"]
    b3 = fig["step3_bands"]
    p1 = fig["step1_params"]
    p2 = fig["step2_params"]
    p3 = fig["step3_params"]
    nc = fig["golden_nc"]
    rt = fig["routes"]
    f1 = fig["falsification"]["f1"]
    f2 = fig["falsification"]["f2"]
    f3 = fig["falsification"]["f3"]
    comp = fig["falsification"]["composite"]
    cr = fig["falsification"]["composite_ratios"]
    cart = fig["cartesian"]
    ctrl = fig["controls"]
    fa = fig["fixed_amort_cad_m"]
    hurdle = fig["hurdle_cad_m"]
    vr = fig["valid_routes"]

    clearance_vs_xbdr_full = fig["clearance_vs_xbdr_full_cad_m"]
    clearance_vs_xbdr_disp = fig["clearance_vs_xbdr_display_cad_m"]
    indl_p_str = f"{f3['within_sector_anova']['INDL_CONF']['p']:.6f}"
    nest_p_str = f"{f3['nested_dispersion_anova_p']:.7f}"

    lines = [
        "## Tags",
        "Domain: Banking, Credit & Financial Risk (Quantitative Finance and Trading)",
        "Task type: Expected credit loss & allowance modeling",
        "Analysis type: Opportunity Sizing & Decision Support",
        "",
        "## Final Recommendation",
        (
            "Acquire Core Invoice Discounting for Laurentian Commercial Factoring Inc.'s FY2027/28 commercial "
            "trade-receivables portfolio buyout, rejecting Cross-Border Export Factoring, Industrial Supply-Chain "
            "Confirming, and Pass."
        ),
        (
            f"Projected FY2027/28 deployable factoring fee revenue reaches CAD {s1['CORE_DISC']:.3f} million for Core Invoice "
            f"Discounting, CAD {s1['XBDR_EXPT']:.3f} million for Cross-Border Export Factoring, and CAD {s1['INDL_CONF']:.3f} million "
            f"for Industrial Supply-Chain Confirming. Projected FY2027/28 funded carrying charges total "
            f"CAD {s2['CORE_DISC']:.3f} million for Core Invoice Discounting, CAD {s2['XBDR_EXPT']:.3f} million for Cross-Border "
            f"Export Factoring, and CAD {s2['INDL_CONF']:.3f} million for Industrial Supply-Chain Confirming. Expected FY2027/28 "
            f"retained first-loss credit-insurance losses under the quarterly stop-loss terms stand at "
            f"CAD {s3['CORE_DISC']:.3f} million for Core Invoice Discounting, CAD {s3['XBDR_EXPT']:.3f} million for Cross-Border "
            f"Export Factoring, and CAD {s3['INDL_CONF']:.3f} million for Industrial Supply-Chain Confirming. Net of fixed "
            f"annual acquisition amortization, FY2027/28 Net Economic Contribution stands at CAD {nc['CORE_DISC']:.3f} million "
            f"for Core Invoice Discounting (the sole option clearing Laurentian's CAD {hurdle:.2f} million hurdle), against "
            f"CAD {nc['XBDR_EXPT']:.3f} million for Cross-Border Export Factoring and CAD {nc['INDL_CONF']:.3f} million for "
            f"Industrial Supply-Chain Confirming."
        ),
        "",
        "## Supplementary Questions",
        f"### {WD.GOLDEN_FILES['xlsx']}",
        (
            "Six-sheet Excel valuation workbook opening on the buyout call and tracing every FY2027/28 deployable fee "
            "revenue, funded carrying charge, and retained stop-loss ECL estimate back to Laurentian's archived ledgers."
        ),
        "",
        "1. FY2027/28 deployable factoring fee revenue by buyout option (CAD millions):",
        f"   a. Core Invoice Discounting (CORE_DISC): CAD {s1['CORE_DISC']:.3f} million (band {_fmt_band(*b1['CORE_DISC'])}).",
        f"   b. Cross-Border Export Factoring (XBDR_EXPT): CAD {s1['XBDR_EXPT']:.3f} million (band {_fmt_band(*b1['XBDR_EXPT'])}).",
        f"   c. Industrial Supply-Chain Confirming (INDL_CONF): CAD {s1['INDL_CONF']:.3f} million (band {_fmt_band(*b1['INDL_CONF'])}).",
        "",
        "2. FY2027/28 funded carrying charge by buyout option (CAD millions):",
        f"   a. Core Invoice Discounting (CORE_DISC): CAD {s2['CORE_DISC']:.3f} million (band {_fmt_band(*b2['CORE_DISC'])}).",
        f"   b. Cross-Border Export Factoring (XBDR_EXPT): CAD {s2['XBDR_EXPT']:.3f} million (band {_fmt_band(*b2['XBDR_EXPT'])}).",
        f"   c. Industrial Supply-Chain Confirming (INDL_CONF): CAD {s2['INDL_CONF']:.3f} million (band {_fmt_band(*b2['INDL_CONF'])}).",
        "",
        "3. FY2027/28 expected retained first-loss credit-insurance losses under quarterly stop-loss terms (CAD millions):",
        f"   a. Core Invoice Discounting (CORE_DISC): CAD {s3['CORE_DISC']:.3f} million (band {_fmt_band(*b3['CORE_DISC'])}).",
        f"   b. Cross-Border Export Factoring (XBDR_EXPT): CAD {s3['XBDR_EXPT']:.3f} million (band {_fmt_band(*b3['XBDR_EXPT'])}).",
        f"   c. Industrial Supply-Chain Confirming (INDL_CONF): CAD {s3['INDL_CONF']:.3f} million (band {_fmt_band(*b3['INDL_CONF'])}).",
        "",
        "## Step-by-Step",
        "",
        "Independent step 1: FY2027/28 deployable factoring fee revenue by buyout option",
        (
            f"1. Standardized `facility_daily_balances.csv` ({ctrl['daily_unique_rows']:,} unique facility-business-days "
            f"across 18 facilities and 1,500 banking days through 30 April 2027) and `import_lc_schedules.csv` "
            f"({ctrl['lc_active_rows']:,} active ISSUED and SETTLED documentary import LC contracts after excluding "
            f"{ctrl['lc_void_rows']} CANCELLED_PRE_ISSUE drafts per Laurentian_FY28_Buyout_Term_Sheet.pdf Section 3.1). "
            f"Reconstructed daily concurrent active LC exposure per facility over each contract's inclusive issue-to-expiry "
            f"interval and divided by daily credit limit to form daily utilization and active LC ratio."
        ),
        (
            f"2. Evaluated the hurried capacity shortcuts on the joined ledger: raw headroom ignoring LC reserve blocks "
            f"(alpha = 1.0, phi = 0.0) projects CAD {rt['reflex']['s1']['CORE_DISC']:.3f} million, "
            f"CAD {rt['reflex']['s1']['XBDR_EXPT']:.3f} million, and CAD {rt['reflex']['s1']['INDL_CONF']:.3f} million "
            f"because OLS mean utilization on CORE_DISC slopes upward at +{f1['ols_mean_slopes']['CORE_DISC']:.3f} with "
            f"LC demand co-movement; uniform 1-to-1 banking LC subtraction (alpha = 1.0, phi = 1.0) projects "
            f"CAD {rt['rigorous']['s1']['CORE_DISC']:.3f} million, CAD {rt['rigorous']['s1']['XBDR_EXPT']:.3f} million, "
            f"and CAD {rt['rigorous']['s1']['INDL_CONF']:.3f} million; and a pooled cross-sector frontier "
            f"(alpha = {f1['pooled_params']['alpha']:.4f}, phi = {f1['pooled_params']['phi']:.4f}) projects "
            f"CAD {rt['pooled_S1']['s1']['CORE_DISC']:.3f} million, CAD {rt['pooled_S1']['s1']['XBDR_EXPT']:.3f} million, "
            f"and CAD {rt['pooled_S1']['s1']['INDL_CONF']:.3f} million. All three fail the archive checks: on CORE_DISC, "
            f"drawn balance plus active LCs exceeds credit limits on {f1['core_lc_exceed_all_pct']:.1f}% of all days and "
            f"{f1['core_lc_exceed_q4_pct']:.1f}% of top-quartile LC days; per-facility P97 frontier slopes lie in "
            f"{f1['fac_phi_ranges']['XBDR_EXPT'][0]:.3f} to {f1['fac_phi_ranges']['XBDR_EXPT'][1]:.3f} for XBDR_EXPT and "
            f"{f1['fac_phi_ranges']['INDL_CONF'][0]:.3f} to {f1['fac_phi_ranges']['INDL_CONF'][1]:.3f} for INDL_CONF "
            f"(versus {f1['fac_phi_ranges']['CORE_DISC'][0]:.3f} to {f1['fac_phi_ranges']['CORE_DISC'][1]:.3f} for "
            f"CORE_DISC; facility-slope ANOVA F(2, 15) = {f1['fac_slope_anova_F']:.1f}, p < 1e-25); and top-quartile "
            f"active-LC P97 ceiling MAE is {f1['golden']:.4f} for the fitted sector frontier against "
            f"{f1['rivals']['raw_headroom']:.4f} ({f1['ratios']['raw_headroom']:.1f}x) raw headroom, "
            f"{f1['rivals']['one_to_one_lc']:.4f} ({f1['ratios']['one_to_one_lc']:.1f}x) 1-to-1 subtraction, and "
            f"{f1['rivals']['pooled_frontier']:.4f} ({f1['ratios']['pooled_frontier']:.1f}x) pooled frontier."
        ),
        (
            f"3. Fitted sector-specific upper-envelope linear quantile regressions (exact LP HiGHS, tau = 0.97) of daily "
            f"utilization on concurrent LC ratio, recovering (alpha, phi) = ({p1['CORE_DISC']['alpha']:.4f}, "
            f"{p1['CORE_DISC']['phi']:.4f}) for CORE_DISC (cross-collateralized domestic pools), "
            f"({p1['XBDR_EXPT']['alpha']:.4f}, {p1['XBDR_EXPT']['phi']:.4f}) for XBDR_EXPT (FX-haircut export lines), and "
            f"({p1['INDL_CONF']['alpha']:.4f}, {p1['INDL_CONF']['phi']:.4f}) for INDL_CONF (milestone holdbacks). Applied "
            f"each sector frontier month-by-month across `fy28_facility_lc_plan.csv` (12 fiscal months, capping deployable "
            f"balance at min(pipeline demand, effective capacity) per Section 3.2 at annualized fee rates of 16.8%, 18.4%, "
            f"and 17.8%)."
        ),
        (
            f"4. Result: FY2027/28 deployable factoring fee revenue is CAD {s1['CORE_DISC']:.3f} million for CORE_DISC "
            f"(band {_fmt_band(*b1['CORE_DISC'])}), CAD {s1['XBDR_EXPT']:.3f} million for XBDR_EXPT "
            f"(band {_fmt_band(*b1['XBDR_EXPT'])}), and CAD {s1['INDL_CONF']:.3f} million for INDL_CONF "
            f"(band {_fmt_band(*b1['INDL_CONF'])})."
        ),
        "",
        "Independent step 2: FY2027/28 funded carrying charge by buyout option",
        (
            f"1. Standardized `syndicated_facility_quotes.csv` ({ctrl['quote_final_rows']:,} unique FINAL co-lending quotes "
            f"across {ctrl['syndicate_register_rows']:,} syndicated facilities and 12 syndicate agents over 24 closed "
            f"quarters from Q2 2021 to Q1 2027 after deduplicating exact retransmissions and excluding "
            f"{ctrl['quote_void_rows']:,} VOID_SUPERSEDED preliminary drafts per Section 4.1), reconciled facility "
            f"co-lender counts against `syndicate_facilities_register.csv`, and loaded the 90 seller-quoted buyout "
            f"facilities from `buyout_legacy_spread_quotes.csv` alongside contracted funded EADs (CAD 135.0 million, "
            f"CAD 225.0 million, CAD 315.0 million) and the locked 3.80% CORRA benchmark in `fy28_buyout_funding_schedules.csv`. "
            f"Verified that the three seller agents (SYN_QC_NORD, SYN_ATL_EX, SYN_WEST_IND) share zero directly co-lent "
            f"facilities with LAURENTIAN_REF and sit at minimum graph distance 3 hops from LAURENTIAN_REF."
        ),
        (
            f"2. Evaluated the hurried pricing shortcuts: taking seller spreads at face value "
            f"({p2['CORE_DISC']['weighted_quoted_bps']:.2f} bps, {p2['XBDR_EXPT']['weighted_quoted_bps']:.2f} bps, "
            f"{p2['INDL_CONF']['weighted_quoted_bps']:.2f} bps) projects CAD {rt['direct']['s2']['CORE_DISC']:.3f} million, "
            f"CAD {rt['direct']['s2']['XBDR_EXPT']:.3f} million, and CAD {rt['direct']['s2']['INDL_CONF']:.3f} million; "
            f"raw lender-mean shifts project CAD {rt['reflex']['s2']['CORE_DISC']:.3f} million, "
            f"CAD {rt['reflex']['s2']['XBDR_EXPT']:.3f} million, and CAD {rt['reflex']['s2']['INDL_CONF']:.3f} million; "
            f"textbook additive two-way fixed effects (spread ~ facility FE + agent FE, achieving R^2 = {f2['twfe_r2']:.4f} "
            f"and exact 0.00 bps mean residual per agent) projects CAD {rt['rigorous']['s2']['CORE_DISC']:.3f} million, "
            f"CAD {rt['rigorous']['s2']['XBDR_EXPT']:.3f} million, and CAD {rt['rigorous']['s2']['INDL_CONF']:.3f} million; "
            f"and multiplicative ratio-only log-TWFE (zero intercept, R^2 = {f2['log_twfe_r2']:.4f}) projects "
            f"CAD {rt['log_twfe_S2']['s2']['CORE_DISC']:.3f} million, CAD {rt['log_twfe_S2']['s2']['XBDR_EXPT']:.3f} million, "
            f"and CAD {rt['log_twfe_S2']['s2']['INDL_CONF']:.3f} million. All four fail the deterministic 1-in-4 held-out "
            f"terminal-agent co-lent spread prediction check across {f2['n_hold_pairs']} historical bridge-to-terminal "
            f"pairs: joint affine linking achieves {f2['golden_bps']:.1f} bps MAE ({f2['golden']:.4f} pct pts) against "
            f"{f2['rivals_bps']['additive_twfe']:.1f} bps ({f2['ratios']['additive_twfe']:.1f}x) for additive TWFE, "
            f"{f2['rivals_bps']['log_twfe_ratio']:.1f} bps ({f2['ratios']['log_twfe_ratio']:.1f}x) for log-TWFE, "
            f"{f2['rivals_bps']['raw_lender_mean']:.1f} bps ({f2['ratios']['raw_lender_mean']:.1f}x) for raw lender mean, "
            f"and {f2['rivals_bps']['face_value']:.1f} bps ({f2['ratios']['face_value']:.1f}x) for face value."
        ),
        (
            f"3. Fitted joint bilinear alternating least squares (ALS) affine network linking (y_ij = a_j + b_j * theta_i, "
            f"anchored at LAURENTIAN_REF a = 0.0, b = 1.0) across all {ctrl['quote_final_rows']:,} FINAL co-lending quotes, "
            f"recovering terminal seller agent parameters (a, b) = (+{p2['CORE_DISC']['a_bps']:.2f} bps, "
            f"{p2['CORE_DISC']['b_slope']:.4f}) for SYN_QC_NORD, ({p2['XBDR_EXPT']['a_bps']:.2f} bps, "
            f"{p2['XBDR_EXPT']['b_slope']:.4f}) for SYN_ATL_EX, and (+{p2['INDL_CONF']['a_bps']:.2f} bps, "
            f"{p2['INDL_CONF']['b_slope']:.4f}) for SYN_WEST_IND. Applied the inverse affine map (y - a_j) / b_j to each "
            f"buyout's 30 seller facilities to obtain exposure-weighted LAURENTIAN_REF spreads of "
            f"{p2['CORE_DISC']['restated_ref_bps']:.2f} bps (all-in {p2['CORE_DISC']['all_in_rate_pct']:.4f}%), "
            f"{p2['XBDR_EXPT']['restated_ref_bps']:.2f} bps (all-in {p2['XBDR_EXPT']['all_in_rate_pct']:.4f}%), and "
            f"{p2['INDL_CONF']['restated_ref_bps']:.2f} bps (all-in {p2['INDL_CONF']['all_in_rate_pct']:.4f}%), and "
            f"multiplied by contracted FY2027/28 funded receivables balances (CAD 135.0 million, CAD 225.0 million, "
            f"CAD 315.0 million) per Section 4.2."
        ),
        (
            f"4. Result: FY2027/28 funded carrying charge is CAD {s2['CORE_DISC']:.3f} million for CORE_DISC "
            f"(band {_fmt_band(*b2['CORE_DISC'])}), CAD {s2['XBDR_EXPT']:.3f} million for XBDR_EXPT "
            f"(band {_fmt_band(*b2['XBDR_EXPT'])}), and CAD {s2['INDL_CONF']:.3f} million for INDL_CONF "
            f"(band {_fmt_band(*b2['INDL_CONF'])})."
        ),
        "",
        "Independent step 3: FY2027/28 expected retained first-loss credit-insurance losses under quarterly stop-loss terms",
        (
            f"1. Standardized `obligor_loss_records.csv` to {ctrl['loss_settled_rows']:,} unique SETTLED obligor-quarter "
            f"observations across 7,200 historical underwriting pool-quarters (2,400 pools per sector across 25 quarters "
            f"from 2021Q1 to 2027Q1 in support sizes v in {{2, 3, 4, 6, 8}}), removing exact duplicate exports and "
            f"{ctrl['loss_void_rows']} VOID_REVERSED adjustment entries per Section 5.1."
        ),
        (
            f"2. Evaluated the hurried dispersion shortcuts on `fy28_tranche_treaty_terms.csv` (CAD 475.0 million annual insured "
            f"exposure, 5.90% quarterly stop-loss deductible, contractual tranche block sizes m = 120, 180, and 160 obligors "
            f"per Section 5.2): obligor-grain empirical plug-in min(L_i, 5.90%) severely understates retained ECL at "
            f"CAD {rt['direct']['s3']['CORE_DISC']:.3f} million, CAD {rt['direct']['s3']['XBDR_EXPT']:.3f} million, and "
            f"CAD {rt['direct']['s3']['INDL_CONF']:.3f} million, whereas naive i.i.d. CLT rescaling (Var/m) erases systematic "
            f"tranche variance and inflates retained ECL to CAD {rt['reflex']['s3']['CORE_DISC']:.3f} million, "
            f"CAD {rt['reflex']['s3']['XBDR_EXPT']:.3f} million, and CAD {rt['reflex']['s3']['INDL_CONF']:.3f} million."
        ),
        (
            f"3. Verified change-of-support variance scaling and cross-sector dispersion heterogeneity directly on the "
            f"historical pools: (a) training strictly on smaller pools v <= 6 and predicting held-out v = 8 block SD yields "
            f"MAE {f3['golden']:.5f} for sector-specific variance components against {f3['rivals']['clt_iid']:.5f} "
            f"({f3['ratios']['clt_iid']:.1f}x) for i.i.d. CLT, {f3['rivals']['unrescaled_pq']:.5f} "
            f"({f3['ratios']['unrescaled_pq']:.1f}x) for unrescaled pool SD, and {f3['rivals']['pooled_vc']:.5f} "
            f"({f3['ratios']['pooled_vc']:.1f}x) for pooled global dispersion; (b) within-sector one-way random-effects "
            f"ANOVA rejects zero systematic variance in every sector (CORE_DISC F = {f3['within_sector_anova']['CORE_DISC']['F']:.3f}, "
            f"p < 1e-200; XBDR_EXPT F = {f3['within_sector_anova']['XBDR_EXPT']['F']:.3f}, p < 1e-7; INDL_CONF "
            f"F = {f3['within_sector_anova']['INDL_CONF']['F']:.3f}, p = {indl_p_str}); and (c) across v in {{2, 3, 4, 6, 8}}, "
            f"sector-stratified dispersion tests decisively reject pooled global (tau, se): within-pool Levene ANOVA "
            f"F(2, 33117) = {f3['cross_sector_levene_F']:.2f} (p < 1e-110), Bartlett chi2 = {f3['cross_sector_bartlett_chi2']:.1f} "
            f"(p < 1e-30), full mixed-effects likelihood-ratio test chi2(4) = {f3['cross_sector_lrt_chi2']:.1f} (p < 1e-30), "
            f"and nested pool-variance scaling ANOVA F(4, 7194) = {f3['nested_dispersion_anova_F']:.2f} (p = {nest_p_str})."
        ),
        (
            f"4. Estimated sector unbalanced one-way random-effects ANOVA variance components (mu, tau, se) = "
            f"({p3['CORE_DISC']['mu']:.5f}, {p3['CORE_DISC']['tau']:.5f}, {p3['CORE_DISC']['se']:.5f}) for CORE_DISC, "
            f"({p3['XBDR_EXPT']['mu']:.5f}, {p3['XBDR_EXPT']['tau']:.5f}, {p3['XBDR_EXPT']['se']:.5f}) for XBDR_EXPT, and "
            f"({p3['INDL_CONF']['mu']:.5f}, {p3['INDL_CONF']['tau']:.5f}, {p3['INDL_CONF']['se']:.5f}) for INDL_CONF. "
            f"Rescaled quarterly tranche block SD via sqrt(tau^2 + se^2 / m) to m = 120, 180, and 160 obligors and "
            f"integrated concave E[min(L_block, 5.90%)] under a moment-matched Gamma distribution multiplied by CAD 475.0 million."
        ),
        (
            f"5. Result: FY2027/28 expected retained first-loss stop-loss ECL is CAD {s3['CORE_DISC']:.3f} million for CORE_DISC "
            f"(band {_fmt_band(*b3['CORE_DISC'])}), CAD {s3['XBDR_EXPT']:.3f} million for XBDR_EXPT "
            f"(band {_fmt_band(*b3['XBDR_EXPT'])}), and CAD {s3['INDL_CONF']:.3f} million for INDL_CONF "
            f"(band {_fmt_band(*b3['INDL_CONF'])})."
        ),
        "",
        "Combine",
        (
            f"1. Combining the three independent estimates less pinned fixed acquisition amortization from "
            f"`buyout_pro_forma_summary_fy28.xlsx` and Laurentian_FY28_Buyout_Term_Sheet.pdf Section 2.2 "
            f"(CAD {fa['CORE_DISC']:.2f} million CORE_DISC, CAD {fa['XBDR_EXPT']:.2f} million XBDR_EXPT, "
            f"CAD {fa['INDL_CONF']:.2f} million INDL_CONF) yields FY2027/28 Net Economic Contribution of "
            f"CAD {nc['CORE_DISC']:.3f} million for CORE_DISC, CAD {nc['XBDR_EXPT']:.3f} million for XBDR_EXPT, and "
            f"CAD {nc['INDL_CONF']:.3f} million for INDL_CONF. Only Core Invoice Discounting clears Laurentian's "
            f"CAD {hurdle:.2f} million hurdle (by CAD {cart['min_clearance_cad_m']:.3f} million above Pass, and by "
            f"CAD {clearance_vs_xbdr_full:.3f} million above XBDR_EXPT at full precision: "
            f"{fig['golden_nc_full']['CORE_DISC']:.6f} minus {fig['golden_nc_full']['XBDR_EXPT']:.6f} equals "
            f"{fig['clearance_vs_xbdr_full_6dp']:.6f}, matching CAD {clearance_vs_xbdr_disp:.3f} million display difference)."
        ),
        (
            f"2. Each independent step is necessary and produces a distinct wrong call when replaced by its hurried "
            f"route alone: losing Step 1 alone (raw headroom alpha = 1.0, phi = 0.0) flips the call to Cross-Border "
            f"Export Factoring (CAD {rt['S1_dropped']['nc']['XBDR_EXPT']:.3f} million vs CORE_DISC "
            f"CAD {rt['S1_dropped']['nc']['CORE_DISC']:.3f} million); losing Step 2 alone (raw lender-mean shift) flips "
            f"the call to Industrial Supply-Chain Confirming (CAD {rt['S2_dropped']['nc']['INDL_CONF']:.3f} million vs "
            f"CORE_DISC CAD {rt['S2_dropped']['nc']['CORE_DISC']:.3f} million; additive TWFE alone also flips to "
            f"INDL_CONF at CAD {rt['ofs_S2']['nc']['INDL_CONF']:.3f} million vs CORE_DISC "
            f"CAD {rt['ofs_S2']['nc']['CORE_DISC']:.3f} million); and losing Step 3 alone (i.i.d. CLT) drops CORE_DISC "
            f"to CAD {rt['S3_dropped']['nc']['CORE_DISC']:.3f} million, flipping the call to Pass. Every pair of steps "
            f"lost also fails (Step 1 + Step 2 -> INDL_CONF CAD {rt['S1_S2_dropped']['nc']['INDL_CONF']:.3f} million; "
            f"Step 1 + Step 3 -> XBDR_EXPT CAD {rt['S1_S3_dropped']['nc']['XBDR_EXPT']:.3f} million; "
            f"Step 2 + Step 3 -> INDL_CONF CAD {rt['S2_S3_dropped']['nc']['INDL_CONF']:.3f} million)."
        ),
        (
            f"3. Across all {cart['total']} Cartesian combinations of 10 Step 1 frontier estimators, 10 Step 2 affine "
            f"network linking estimators (spanning joint ALS, full-graph WLS pairwise OLS, Deming/TLS, RMA, Huber, LAD, "
            f"trimmed, tranche-weighted, 4-year, and shortest-path with zero errors-in-variables divergence), and 8 Step 3 "
            f"change-of-support estimators, {cart['flips']} of {cart['total']} flip the call: CORE_DISC spans "
            f"CAD {cart['ranges']['CORE_DISC'][0]:.3f} million to CAD {cart['ranges']['CORE_DISC'][1]:.3f} million against "
            f"XBDR_EXPT CAD {cart['ranges']['XBDR_EXPT'][0]:.3f} million to CAD {cart['ranges']['XBDR_EXPT'][1]:.3f} million "
            f"and INDL_CONF CAD {cart['ranges']['INDL_CONF'][0]:.3f} million to CAD {cart['ranges']['INDL_CONF'][1]:.3f} million. "
            f"Minimum clearance CAD {cart['min_clearance_cad_m']:.3f} million equals {cart['clearance_to_spread_ratio']:.2f}x "
            f"the worst-case half-spread CAD {cart['max_spread_cad_m']:.3f} million. All 6 forcing +/-10% perturbations "
            f"varying the three primary mechanism parameters (phi_s, b_j, tau_s) preserve Core Invoice Discounting. The "
            f"canonical estimation pipeline is deterministic (exact LP HiGHS QR, joint bilinear ALS, unbalanced ANOVA, and "
            f"closed-form Gamma integration), while simulation stability verified across 5 independent seeds (canonical seed "
            f"{fig['seed']}) also preserves Core Invoice Discounting. Composite archive falsification error "
            f"(F1_topQ_MAE + F2_terminal_pct_pts_MAE + 10 * F3_v8_SD_MAE) stands at {comp['golden']:.4f} vs "
            f"{comp['rigorous_1to1_twfe_clt']:.4f} ({cr['rigorous_1to1_twfe_clt']:.1f}x) rigorous standard, "
            f"{comp['onefact_1to1_logtwfe_pl']:.4f} ({cr['onefact_1to1_logtwfe_pl']:.1f}x) 1-to-1/log-TWFE/pooled, "
            f"{comp['reflex_raw_rawmean_clt']:.4f} ({cr['reflex_raw_rawmean_clt']:.1f}x) reflex, and "
            f"{comp['pooled_face_unrescaled']:.4f} ({cr['pooled_face_unrescaled']:.1f}x) pooled/face/unrescaled."
        ),
        "",
        "## Alternative Answers / Paths",
        "Valid routes:",
        (
            f"1. {vr[0]['name']}: files Step 1 deployable fee revenue CAD {vr[0]['s1']['CORE_DISC']:.3f} million, "
            f"CAD {vr[0]['s1']['XBDR_EXPT']:.3f} million, CAD {vr[0]['s1']['INDL_CONF']:.3f} million (CORE_DISC net contribution "
            f"CAD {vr[0]['nc_core']:.3f} million, call Core Invoice Discounting; all figures inside the Step 1 band)."
        ),
        (
            f"2. {vr[1]['name']}: files Step 1 deployable fee revenue CAD {vr[1]['s1']['CORE_DISC']:.3f} million, "
            f"CAD {vr[1]['s1']['XBDR_EXPT']:.3f} million, CAD {vr[1]['s1']['INDL_CONF']:.3f} million (CORE_DISC net contribution "
            f"CAD {vr[1]['nc_core']:.3f} million, call Core Invoice Discounting; all figures inside the Step 1 band)."
        ),
        (
            f"3. {vr[2]['name']}: files Step 2 funded carrying charge CAD {vr[2]['s2']['CORE_DISC']:.3f} million, "
            f"CAD {vr[2]['s2']['XBDR_EXPT']:.3f} million, CAD {vr[2]['s2']['INDL_CONF']:.3f} million (CORE_DISC net contribution "
            f"CAD {vr[2]['nc_core']:.3f} million, call Core Invoice Discounting; all figures inside the Step 2 band)."
        ),
        (
            f"4. {vr[3]['name']}: files Step 2 funded carrying charge CAD {vr[3]['s2']['CORE_DISC']:.3f} million, "
            f"CAD {vr[3]['s2']['XBDR_EXPT']:.3f} million, CAD {vr[3]['s2']['INDL_CONF']:.3f} million (CORE_DISC net contribution "
            f"CAD {vr[3]['nc_core']:.3f} million, call Core Invoice Discounting; all figures inside the Step 2 band)."
        ),
        (
            f"5. {vr[4]['name']}: files Step 3 retained ECL CAD {vr[4]['s3']['CORE_DISC']:.3f} million, "
            f"CAD {vr[4]['s3']['XBDR_EXPT']:.3f} million, CAD {vr[4]['s3']['INDL_CONF']:.3f} million (CORE_DISC net contribution "
            f"CAD {vr[4]['nc_core']:.3f} million, call Core Invoice Discounting; all figures inside the Step 3 band)."
        ),
        (
            f"6. {vr[5]['name']}: files Step 3 retained ECL CAD {vr[5]['s3']['CORE_DISC']:.3f} million, "
            f"CAD {vr[5]['s3']['XBDR_EXPT']:.3f} million, CAD {vr[5]['s3']['INDL_CONF']:.3f} million (CORE_DISC net contribution "
            f"CAD {vr[5]['nc_core']:.3f} million, call Core Invoice Discounting; all figures inside the Step 3 band)."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"1. Rigorous standard banking route (uniform 1-to-1 LC subtraction alpha = 1.0, phi = 1.0; textbook additive "
            f"two-way fixed effects achieving R^2 = {f2['twfe_r2']:.4f} and 0.00 bps mean residual per agent, or "
            f"multiplicative log-TWFE ratio-only linking with a_j = 0; and i.i.d. CLT Var/m tranche rescaling): files "
            f"Step 1 CAD {rt['rigorous']['s1']['CORE_DISC']:.3f} / {rt['rigorous']['s1']['XBDR_EXPT']:.3f} / "
            f"{rt['rigorous']['s1']['INDL_CONF']:.3f} million, Step 2 additive TWFE CAD "
            f"{rt['rigorous']['s2']['CORE_DISC']:.3f} / {rt['rigorous']['s2']['XBDR_EXPT']:.3f} / "
            f"{rt['rigorous']['s2']['INDL_CONF']:.3f} million (alone flipping the call to Industrial Supply-Chain "
            f"Confirming at CAD {rt['ofs_S2']['nc']['INDL_CONF']:.3f} million vs CORE_DISC "
            f"CAD {rt['ofs_S2']['nc']['CORE_DISC']:.3f} million; multiplicative log-TWFE files CAD "
            f"{rt['log_twfe_S2']['s2']['CORE_DISC']:.3f} / {rt['log_twfe_S2']['s2']['XBDR_EXPT']:.3f} / "
            f"{rt['log_twfe_S2']['s2']['INDL_CONF']:.3f} million, missing all three Step 2 bands), and Step 3 CLT CAD "
            f"{rt['rigorous']['s3']['CORE_DISC']:.3f} / {rt['rigorous']['s3']['XBDR_EXPT']:.3f} / "
            f"{rt['rigorous']['s3']['INDL_CONF']:.3f} million, selecting Industrial Supply-Chain Confirming "
            f"(CAD {rt['rigorous']['nc']['INDL_CONF']:.3f} million vs CORE_DISC CAD {rt['rigorous']['nc']['CORE_DISC']:.3f} million); "
            f"ruled out by the direct CORE_DISC ledger identity (drawn + active_lc > credit_limit on "
            f"{f1['core_lc_exceed_all_pct']:.1f}% of all CORE_DISC days and {f1['core_lc_exceed_q4_pct']:.1f}% of "
            f"top-quartile LC days), Term Sheet Section 2.3, Section 3.2, Section 4.1, Section 4.2, and Section 5.2, "
            f"and the archive data checks (high-LC P97 ceiling MAE {f1['rivals']['one_to_one_lc']:.4f} vs "
            f"{f1['golden']:.4f}, held-out terminal-agent spread MAE {f2['rivals_bps']['additive_twfe']:.1f} bps "
            f"additive TWFE and {f2['rivals_bps']['log_twfe_ratio']:.1f} bps log-TWFE vs {f2['golden_bps']:.1f} bps "
            f"affine ALS, held-out v = 8 block-SD MAE {f3['rivals']['clt_iid']:.5f} vs {f3['golden']:.5f}, and "
            f"within-sector ANOVA F = {f3['within_sector_anova']['CORE_DISC']['F']:.3f}, p < 1e-200)."
        ),
        (
            f"2. Step 1 pooled cross-sector frontier and raw/unrescaled shortcuts: fitting one pooled cross-sector "
            f"frontier (alpha = {f1['pooled_params']['alpha']:.4f}, phi = {f1['pooled_params']['phi']:.4f}) files Step 1 "
            f"fees CAD {rt['pooled_S1']['s1']['CORE_DISC']:.3f} / {rt['pooled_S1']['s1']['XBDR_EXPT']:.3f} / "
            f"{rt['pooled_S1']['s1']['INDL_CONF']:.3f} million and flips the call alone to Cross-Border Export Factoring "
            f"(CAD {rt['pooled_S1']['nc']['XBDR_EXPT']:.3f} million vs CORE_DISC CAD {rt['pooled_S1']['nc']['CORE_DISC']:.3f} million), "
            f"ruled out because per-facility P97 frontier slopes across all 12 XBDR_EXPT and INDL_CONF facilities span "
            f"{f1['fac_phi_ranges']['XBDR_INDL'][0]:.3f} to {f1['fac_phi_ranges']['XBDR_INDL'][1]:.3f} "
            f"(XBDR_EXPT {f1['fac_phi_ranges']['XBDR_EXPT'][0]:.3f} to {f1['fac_phi_ranges']['XBDR_EXPT'][1]:.3f}, "
            f"INDL_CONF {f1['fac_phi_ranges']['INDL_CONF'][0]:.3f} to {f1['fac_phi_ranges']['INDL_CONF'][1]:.3f}, vs "
            f"CORE_DISC {f1['fac_phi_ranges']['CORE_DISC'][0]:.3f} to {f1['fac_phi_ranges']['CORE_DISC'][1]:.3f}; "
            f"facility-slope ANOVA F(2, 15) = {f1['fac_slope_anova_F']:.1f}, p < 1e-25) with F1 top-quartile LC P97 MAE "
            f"{f1['rivals']['pooled_frontier']:.4f} vs {f1['golden']:.4f} ({f1['ratios']['pooled_frontier']:.1f}x); "
            f"likewise, the reflex raw-archive route (raw headroom alpha = 1.0, phi = 0.0 at CAD "
            f"{rt['reflex']['s1']['CORE_DISC']:.3f} / {rt['reflex']['s1']['XBDR_EXPT']:.3f} / "
            f"{rt['reflex']['s1']['INDL_CONF']:.3f} million, raw lender-mean spread shifts CAD "
            f"{rt['reflex']['s2']['CORE_DISC']:.3f} / {rt['reflex']['s2']['XBDR_EXPT']:.3f} / "
            f"{rt['reflex']['s2']['INDL_CONF']:.3f} million or seller face value CAD "
            f"{rt['direct']['s2']['CORE_DISC']:.3f} / {rt['direct']['s2']['XBDR_EXPT']:.3f} / "
            f"{rt['direct']['s2']['INDL_CONF']:.3f} million, and CLT or obligor-grain ECL CAD "
            f"{rt['direct']['s3']['CORE_DISC']:.3f} / {rt['direct']['s3']['XBDR_EXPT']:.3f} / "
            f"{rt['direct']['s3']['INDL_CONF']:.3f} million) selects Industrial Supply-Chain Confirming at CAD "
            f"{rt['reflex']['nc']['INDL_CONF']:.3f} million (reflex) or CAD {rt['direct']['nc']['INDL_CONF']:.3f} million "
            f"(direct), ruled out by Term Sheet Section 3.1, Section 3.2, Section 4.1, Section 4.2, and Section 5.2 and "
            f"the composite archive data check ({comp['reflex_raw_rawmean_clt']:.4f} reflex and "
            f"{comp['pooled_face_unrescaled']:.4f} pooled/face/unrescaled vs {comp['golden']:.4f} golden, "
            f"F2 MAE {f2['rivals_bps']['raw_lender_mean']:.1f} bps and {f2['rivals_bps']['face_value']:.1f} bps vs "
            f"{f2['golden_bps']:.1f} bps, F3 unrescaled v = 8 MAE {f3['rivals']['unrescaled_pq']:.5f} vs {f3['golden']:.5f})."
        ),
        "",
    ]
    text = "\n".join(lines)
    assert "\u2014" not in text, "Em dash detected in submission.md!"
    out_path = os.path.join(TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return out_path


def main():
    fig = _load_figures()
    p = render_submission(fig)
    print("Wrote submission.md:", p)


if __name__ == "__main__":
    main()
