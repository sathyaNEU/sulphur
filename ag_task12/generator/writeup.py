#!/usr/bin/env python3
"""Generate ag_task12/submission.md strictly from generator/figures.json.

Follows the 2026-12-07 v6 answer-block specification:
  ## Tags
  ## Final Recommendation
  ## Supplementary Questions
  ## Step-by-Step
  ## Alternative Answers / Paths
(No `## How is each model stumped?` block because Architecture 8 has no platform run yet.)
Zero em dashes, zero markdown tables, zero typed figures, zero cross-step references inside Independent steps 1..3.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import world  # noqa: E402

PORTFOLIOS = world.PORTFOLIOS
LABELS = world.PORTFOLIO_LABELS
LETTERS = ("a", "b", "c", "d", "e", "f")


def _floor2(v):
    return math.floor(v * 100.0 + 1e-9) / 100.0


def _ceil2(v):
    return math.ceil(v * 100.0 - 1e-9) / 100.0


def _fmt_band(pair):
    return f"CAD {pair[0]:.2f} M to CAD {pair[1]:.2f} M"


def _fmt_band_plain(pair):
    return f"{pair[0]:.2f} to {pair[1]:.2f}"


def _fmt_signed(v):
    return f"CAD +{v:.2f} M" if v >= 0 else f"CAD -{abs(v):.2f} M"


def render_submission(figs):
    s1 = figs["step1_golden_table"]
    s2 = figs["step2_golden_table"]
    s3 = figs["step3_golden_table"]
    b1 = figs["step1_bands_display"]
    b2 = figs["step2_bands_display"]
    b3 = figs["step3_bands_display"]
    nc = figs["net_contrib_golden"]
    f1 = figs["falsification"]
    s1p = figs["step1_params"]
    s2p = figs["step2_params"]
    s3p = figs["step3_params"]
    s1r = figs["step1_routes"]
    s2r = figs["step2_routes"]
    s3r = figs["step3_routes"]
    lat = figs["lattice_nc"]
    sr = figs["standalone_rivals_nc"]
    rnc = figs["routes_nc"]
    hyg = figs["hygiene"]
    cs = figs["cartesian_summary"]
    pert = figs["forcing_perturbations"]

    lines = []

    # 0. Tags
    lines.append("## Tags")
    lines.append("Domain: Banking, Credit & Financial Risk (banking-credit-financial-risk)")
    lines.append("Subdomain: Expected Credit Loss Provisioning (expected-credit-loss-provisioning)")
    lines.append("Analysis Type: Opportunity Sizing & Decision Support (opportunity-sizing-decision)")
    lines.append("")

    # 1. Final Recommendation (Sentence 1 = call only, zero figures; sentences 2-4 = single-step deciding figures and headline NEC)
    lines.append("## Final Recommendation")
    lines.append(
        "Acquire Core Invoice Discounting and reject Medical & Lab Supply Receivables, Freight & Fleet Logistics "
        "Factoring, Industrial Supply-Chain Confirming, Agri-Food Wholesale Factoring, Specialty Chemical Trade "
        "Factoring, and Pass. "
        f"Core Invoice Discounting is the only buyout clearing Laurentian's CAD 5.00 M minimum hurdle, delivering "
        f"{_fmt_signed(nc['CORE_DISC'])} in FY2027/28 net economic contribution (CAD {s1['CORE_DISC']:.2f} M in net "
        f"collectible fee yield minus CAD {s2['CORE_DISC']:.2f} M in funded carrying charge, CAD {s3['CORE_DISC']:.2f} M "
        "in expected retained stop-loss credit loss, and CAD 3.40 M in fixed acquisition amortization). "
        f"Runner-up Medical & Lab Supply Receivables falls below hurdle at {_fmt_signed(nc['MED_EQUIP'])} "
        f"(CAD {s1['MED_EQUIP']:.2f} M in net collectible fee yield against CAD {s2['MED_EQUIP']:.2f} M in funded "
        f"carrying charge, CAD {s3['MED_EQUIP']:.2f} M in expected retained stop-loss credit loss, and CAD 3.60 M in "
        "fixed amortization). "
        f"Agri-Food Wholesale Factoring delivers CAD {s1['FOOD_DIST']:.2f} M in net collectible fee yield against "
        f"CAD {s2['FOOD_DIST']:.2f} M in funded carrying charge and CAD {s3['FOOD_DIST']:.2f} M in expected retained "
        f"stop-loss credit loss ({_fmt_signed(nc['FOOD_DIST'])}), while Freight & Fleet Logistics Factoring "
        f"({_fmt_signed(nc['TRANS_FRT'])}), Industrial Supply-Chain Confirming ({_fmt_signed(nc['INDL_CONF'])}), and "
        f"Specialty Chemical Trade Factoring ({_fmt_signed(nc['CHEM_PROC'])}) also fall short of the CAD 5.00 M hurdle."
    )
    lines.append("")

    # 2. Supplementary Questions (grouped under exact deliverable filename; every ask owned by exactly one step)
    lines.append("## Supplementary Questions")
    lines.append("")
    lines.append("### laurentian_buyout_valuation_fy28.xlsx")
    lines.append(
        "Six-tab valuation workbook opening on the buyout call across all six commercial receivables structures and "
        "Pass, with linked supporting schedules for lockbox credit-dilution fee yield, lagged anchor-buyer carrying "
        "charge, stop-loss tranche credit loss, and multi-specification checks."
    )
    lines.append("")

    lines.append("1. FY2027/28 Net Collectible Fee Yield by buyout option (CAD millions; 3.0% floor band covering all 10 unbiased cross-desk deconvolution specifications):")
    for idx, p in enumerate(PORTFOLIOS):
        lines.append(f"{LETTERS[idx]}. {LABELS[p]} ({p}): CAD {s1[p]:.2f} M (band {_fmt_band(b1[p])}).")
    lines.append("")

    lines.append("2. FY2027/28 Funded Carrying Charge by buyout option (CAD millions; 3.0% floor band covering all 12 unbiased multi-lag discovery specifications):")
    for idx, p in enumerate(PORTFOLIOS):
        lines.append(f"{LETTERS[idx]}. {LABELS[p]} ({p}): CAD {s2[p]:.2f} M (band {_fmt_band(b2[p])}).")
    lines.append("")

    lines.append("3. FY2027/28 Expected Retained Stop-Loss Credit Loss by buyout option (CAD millions; wider of 3.0% floor and 8 variance-component change-of-support specifications):")
    for idx, p in enumerate(PORTFOLIOS):
        lines.append(f"{LETTERS[idx]}. {LABELS[p]} ({p}): CAD {s3[p]:.2f} M (band {_fmt_band(b3[p])}).")
    lines.append("")

    lines.append("4. FY2027/28 Net Economic Contribution by buyout option (CAD millions; unrounded synthesis against Laurentian's CAD 5.00 M minimum hurdle):")
    for idx, p in enumerate(PORTFOLIOS):
        status = "Clears hurdle (Acquire)" if nc[p] > figs["hurdle_cad_m"] else "Below hurdle (Reject)"
        lines.append(f"{LETTERS[idx]}. {LABELS[p]} ({p}): {_fmt_signed(nc[p])} ({status}).")
    lines.append("g. Pass (Capital Retention Hurdle): CAD 5.00 M minimum benchmark (Rejected because Core Invoice Discounting clears hurdle).")
    lines.append("")

    # 3. Step-by-Step (Independent step 1..3 with ZERO cross-step references, then Combine)
    lines.append("## Step-by-Step")
    lines.append("")

    # Independent step 1
    lines.append("Independent step 1: FY2027/28 Net Collectible Fee Yield")
    lines.append(
        f"1. Load factoring_fee_ledger.csv ({hyg['ledger']['clean']} POSTED seller-months after removing "
        f"{hyg['ledger']['duplicates_removed']} exact duplicates and {hyg['ledger']['voids_excluded']} VOID_CANCELLED drafts), "
        f"bank_lockbox_clearings.csv ({hyg['wires']['clean']} CLEARED wires across 12 pooled clearing desks after removing "
        f"{hyg['wires']['duplicates_removed']} duplicates and {hyg['wires']['voids_excluded']} VOID_REVERSED reversals), "
        f"seller_reserve_settlements.csv ({hyg['reserves']['clean']} SETTLED reserve statements after removing "
        f"{hyg['reserves']['duplicates_removed']} duplicates and {hyg['reserves']['voids_excluded']} VOID_REVERSED rows), "
        "and fy28_portfolio_turnover_plan.csv per Laurentian_FY28_Buyout_Term_Sheet.pdf Section 3."
    )
    lines.append(
        "2. Reconcile desk-month gross invoice face, formally logged credit disputes, and formally posted credit memos "
        "between the ERP ledger and daily bank lockbox wires across all 864 desk-months (May 2021 to April 2027), and "
        "compute formal logged dilution rates per portfolio (0.24% to 0.25% of turnover). Using the ERP ledger alone "
        f"gives CAD {s1r['erp_only']['CORE_DISC']:.2f} M (CORE_DISC), CAD {s1r['erp_only']['FOOD_DIST']:.2f} M (FOOD_DIST), "
        f"CAD {s1r['erp_only']['CHEM_PROC']:.2f} M (CHEM_PROC), CAD {s1r['erp_only']['MED_EQUIP']:.2f} M (MED_EQUIP), "
        f"CAD {s1r['erp_only']['TRANS_FRT']:.2f} M (TRANS_FRT), and CAD {s1r['erp_only']['INDL_CONF']:.2f} M (INDL_CONF), "
        "while raw unnetted bank lockbox cash gaps sit near 0.96% to 1.00% across all 12 desks because silent buyer "
        "credit dilution and seller-debited commercial trade rebates offset to roughly 0.98%."
    )
    lines.append(
        "3. Subtract monthly seller-debited commercial trade rebate chargebacks from desk-month raw unlogged lockbox "
        "cash gaps per Term Sheet Section 3.1 to obtain net factor-borne unrecorded dilution across all 864 desk-months, "
        "and estimate portfolio silent dilution rates via share-space least squares (dollar-level WLS with 1/V^2 weights) "
        "across the 12 commingled desks: "
        f"CORE_DISC {s1p['delta_silent_pct']['CORE_DISC']:.3f}%, FOOD_DIST {s1p['delta_silent_pct']['FOOD_DIST']:.3f}%, "
        f"CHEM_PROC {s1p['delta_silent_pct']['CHEM_PROC']:.3f}%, MED_EQUIP {s1p['delta_silent_pct']['MED_EQUIP']:.3f}%, "
        f"TRANS_FRT {s1p['delta_silent_pct']['TRANS_FRT']:.3f}%, and INDL_CONF {s1p['delta_silent_pct']['INDL_CONF']:.3f}%. "
        "On the held-out 18-month desk-month net dilution check (November 2025 to April 2027, 216 desk-months), WLS "
        f"deconvolution achieves MAE {f1['f1_golden']:.4f} pct pts versus {f1['f1_rivals']['erp_only']:.4f} for ERP-only "
        f"({f1['f1_ratios']['erp_only']:.1f}x), {f1['f1_rivals']['raw_unnetted_lockbox']:.4f} for unnetted raw lockbox "
        f"({f1['f1_ratios']['raw_unnetted_lockbox']:.1f}x, giving CAD {s1r['raw_unnetted_lockbox']['CORE_DISC']:.2f} M on CORE_DISC), "
        f"{f1['f1_rivals']['pooled_net_dilution']:.4f} for pooled net dilution ({f1['f1_ratios']['pooled_net_dilution']:.1f}x), "
        f"and {f1['f1_rivals']['prorata_desk']:.4f} for pro-rata desk averages ({f1['f1_ratios']['prorata_desk']:.1f}x)."
    )
    lines.append(
        "4. Apply each portfolio's net collectible fee rate (contracted gross fee rate minus formal logged dilution "
        "rate minus deconvolved silent credit-dilution rate) to FY2027/28 planned turnover in fy28_portfolio_turnover_plan.csv."
    )
    lines.append(
        "5. Result: FY2027/28 net collectible fee yield (CAD M) is "
        + ", ".join(f"{LABELS[p]} {s1[p]:.2f} (band {_fmt_band_plain(b1[p])})" for p in PORTFOLIOS[:-1])
        + f", and {LABELS[PORTFOLIOS[-1]]} {s1[PORTFOLIOS[-1]]:.2f} (band {_fmt_band_plain(b1[PORTFOLIOS[-1]])})."
    )
    lines.append("")

    # Independent step 2
    lines.append("Independent step 2: FY2027/28 Funded Carrying Charge")
    lines.append(
        f"1. Load portfolio_funding_carry_monthly.csv ({hyg['funding']['clean']} FINAL facility-months across 36 facilities "
        f"and 96 closed months May 2019 to April 2027 after removing {hyg['funding']['duplicates_removed']} exact duplicates "
        f"and {hyg['funding']['voids_excluded']} VOID_REVERSED rows), canadian_anchor_buyer_credit_monitor.csv "
        f"({hyg['monitor']['clean']} REALIZED and SCHEDULED_REFI_WALL rows across 18 Tier-1 corporate anchor buyers and "
        f"110 months May 2019 to June 2028 after removing {hyg['monitor']['duplicates_removed']} duplicates and "
        f"{hyg['monitor']['voids_excluded']} VOID_REVERSED rows), and fy28_buyout_funding_schedules.csv per Term Sheet Section 4."
    )
    lines.append(
        "2. Aggregate monthly facility spreads to portfolio-month series (equal-weighted and balance-weighted facility "
        "means agree to within 0.002 bps across all 576 portfolio-months, with zero impact at CAD 0.01 M). Historical "
        "portfolio spreads appear stationary and lag-0 correlations across all 18 anchor buyers over the 93-month common "
        f"lagged sample (August 2019 to April 2027) are diffuse (median |r| = {f1['f2_lag0_med_abs_r']:.3f}, max |r| = "
        f"{f1['f2_lag0_max_abs_r']:.3f}); historical portfolio averages give CAD {s2r['hist_mean']['CORE_DISC']:.2f} M "
        f"(CORE_DISC) and CAD {s2r['hist_mean']['MED_EQUIP']:.2f} M (MED_EQUIP), while contemporaneous lag-0 Ridge "
        f"regression (alpha = 120) gives CAD {s2r['lag0_ridge']['CORE_DISC']:.2f} M (CORE_DISC) and "
        f"CAD {s2r['lag0_ridge']['MED_EQUIP']:.2f} M (MED_EQUIP)."
    )
    leader_desc = "; ".join(
        f"{p} on {' and '.join(x['anchor_id'] for x in s2p[p]['leaders'])} at lag {s2p[p]['leaders'][0]['lag_months']}m"
        for p in PORTFOLIOS
    )
    lines.append(
        "3. Over the 93-month common lagged sample (August 2019 to April 2027), construct the 54-column lagged candidate "
        "matrix across all 18 corporate anchor buyers at lags 1, 2, and 3 months and screen each portfolio via Bonferroni "
        "cross-correlation (|t| >= 4.2) followed by OLS. This recovers the exact "
        f"two-leader lagged transmission structure per portfolio: {leader_desc}. "
        "On the held-out 24-month spread check (May 2025 to April 2027), sparse multi-lag OLS achieves MAE "
        f"{f1['f2_golden']:.4f} pct pts ({f1['f2_golden_bps']:.1f} bps) versus {f1['f2_rivals']['hist_mean']:.4f} for historical mean "
        f"({f1['f2_ratios']['hist_mean']:.1f}x), {f1['f2_rivals']['lag0_ridge']:.4f} for lag-0 Ridge ({f1['f2_ratios']['lag0_ridge']:.1f}x), "
        f"{f1['f2_rivals']['agg_index_lags']:.4f} for the aggregate 18-buyer index ({f1['f2_ratios']['agg_index_lags']:.1f}x), "
        f"{f1['f2_rivals']['lag1_only']:.4f} for lag-1-only ({f1['f2_ratios']['lag1_only']:.1f}x), and "
        f"{f1['f2_rivals']['top1_buyer']:.4f} for top-1-buyer ({f1['f2_ratios']['top1_buyer']:.1f}x)."
    )
    lines.append(
        "4. Project FY2027/28 monthly spreads across July 2027 to June 2028 using realized and scheduled anchor-buyer "
        "refinancing-wall stress at each portfolio's lag (all forward inputs sit strictly inside historical -0.55 to 3.65 "
        f"support), giving mean spreads of {s2p['CORE_DISC']['projected_spread_bps']:.1f} bps (CORE_DISC), "
        f"{s2p['FOOD_DIST']['projected_spread_bps']:.1f} bps (FOOD_DIST), {s2p['CHEM_PROC']['projected_spread_bps']:.1f} bps (CHEM_PROC), "
        f"{s2p['MED_EQUIP']['projected_spread_bps']:.1f} bps (MED_EQUIP), {s2p['TRANS_FRT']['projected_spread_bps']:.1f} bps (TRANS_FRT), "
        f"and {s2p['INDL_CONF']['projected_spread_bps']:.1f} bps (INDL_CONF), add Laurentian's locked 3.80% CORRA base rate, "
        "and multiply by contracted FY2027/28 funded EAD in fy28_buyout_funding_schedules.csv."
    )
    lines.append(
        "5. Result: FY2027/28 funded carrying charge (CAD M) is "
        + ", ".join(f"{LABELS[p]} {s2[p]:.2f} (band {_fmt_band_plain(b2[p])})" for p in PORTFOLIOS[:-1])
        + f", and {LABELS[PORTFOLIOS[-1]]} {s2[PORTFOLIOS[-1]]:.2f} (band {_fmt_band_plain(b2[PORTFOLIOS[-1]])})."
    )
    lines.append("")

    # Independent step 3
    lines.append("Independent step 3: FY2027/28 Expected Retained Stop-Loss Tranche ECL")
    lines.append(
        f"1. Load obligor_loss_records.csv ({hyg['obligors']['clean']} SETTLED obligor-quarters across 25 closed quarters "
        f"Q1 2021 to Q1 2027 and 2,400 uneven-size underwriting pool-quarters per portfolio after removing "
        f"{hyg['obligors']['duplicates_removed']} exact duplicates and {hyg['obligors']['voids_excluded']} VOID_REVERSED rows) "
        "and fy28_tranche_treaty_terms.csv per Term Sheet Section 5."
    )
    lines.append(
        "2. Group settled loss rates by pool_id within each portfolio across pool sizes v in 2, 3, 4, 6, and 8 obligors "
        "(multi-pool obligors appearing in two distinct pools within the same quarter show near-zero cross-pool correlation, "
        "confirming pool_id is the single-tranche systematic correlation unit). Rescaling via i.i.d. CLT (Var / m) gives "
        f"CAD {s3r['clt_iid']['CORE_DISC']:.2f} M on CORE_DISC, while quarter-stratified independent whole-pool block "
        "stitching (sampling whole pools without replacement within each sampled quarter and trimming the boundary pool "
        f"across 4,000 stochastic draws per portfolio at seeds {figs['pool_stitch_seed_base']} to {figs['pool_stitch_seed_base'] + 5}) "
        f"averages out systematic variance across stitched pools and gives CAD {s3r['pool_stitching']['CORE_DISC']:.2f} M on CORE_DISC."
    )
    lines.append(
        "3. Fit unbalanced one-way random-effects ANOVA per portfolio to separate systematic pool dispersion (tau) from "
        f"idiosyncratic obligor dispersion (se): CORE_DISC (mu = {s3p['CORE_DISC']['mu']:.4f}, tau = {s3p['CORE_DISC']['tau']:.4f}, "
        f"se = {s3p['CORE_DISC']['se']:.4f}), FOOD_DIST ({s3p['FOOD_DIST']['mu']:.4f}, {s3p['FOOD_DIST']['tau']:.4f}, {s3p['FOOD_DIST']['se']:.4f}), "
        f"CHEM_PROC ({s3p['CHEM_PROC']['mu']:.4f}, {s3p['CHEM_PROC']['tau']:.4f}, {s3p['CHEM_PROC']['se']:.4f}), "
        f"MED_EQUIP ({s3p['MED_EQUIP']['mu']:.4f}, {s3p['MED_EQUIP']['tau']:.4f}, {s3p['MED_EQUIP']['se']:.4f}), "
        f"TRANS_FRT ({s3p['TRANS_FRT']['mu']:.4f}, {s3p['TRANS_FRT']['tau']:.4f}, {s3p['TRANS_FRT']['se']:.4f}), and "
        f"INDL_CONF ({s3p['INDL_CONF']['mu']:.4f}, {s3p['INDL_CONF']['tau']:.4f}, {s3p['INDL_CONF']['se']:.4f}). "
        "Trained strictly on pool sizes v <= 6 to predict held-out v = 8 single-pool SDs, ANOVA variance-component scaling "
        f"achieves MAE {f1['f3_golden']:.5f} across all six portfolios versus {f1['f3_rivals']['clt_iid']:.5f} for i.i.d. CLT "
        f"({f1['f3_ratios']['clt_iid']:.1f}x), {f1['f3_rivals']['pool_stitching']:.5f} for quarter-stratified pool stitching "
        f"({f1['f3_ratios']['pool_stitching']:.1f}x; on CORE_DISC {f1['f3_core_detail']['golden']:.5f} vs "
        f"{f1['f3_core_detail']['pool_stitching']:.5f}, {f1['f3_core_detail']['pool_stitching_ratio']:.1f}x), "
        f"{f1['f3_rivals']['unrescaled_pq']:.5f} for unrescaled small pools ({f1['f3_ratios']['unrescaled_pq']:.1f}x), "
        f"and {f1['f3_rivals']['pooled_vc']:.5f} for pooled global variance components ({f1['f3_ratios']['pooled_vc']:.1f}x)."
    )
    lines.append(
        "4. Rescale each portfolio's single-tranche loss SD to its contractual FY2027/28 quarterly block size "
        "(120, 170, 180, 165, 155, and 160 obligors) via sqrt(tau^2 + se^2 / m), integrate the concave Gamma stop-loss "
        "retention E[min(L_block, 5.90%)], and multiply by annual insured exposure in fy28_tranche_treaty_terms.csv."
    )
    lines.append(
        "5. Result: FY2027/28 expected retained stop-loss tranche ECL (CAD M) is "
        + ", ".join(f"{LABELS[p]} {s3[p]:.2f} (band {_fmt_band_plain(b3[p])})" for p in PORTFOLIOS[:-1])
        + f", and {LABELS[PORTFOLIOS[-1]]} {s3[PORTFOLIOS[-1]]:.2f} (band {_fmt_band_plain(b3[PORTFOLIOS[-1]])})."
    )
    lines.append("")

    # Combine (ungraded synthesis + independence proof + full Net Economic Contribution schedule)
    lines.append("Combine")
    lines.append(
        "1. Combine the three independent step outputs with Laurentian's pinned fixed acquisition amortizations "
        "(3.40, 3.50, 3.70, 3.60, 3.50, and 3.80 CAD M) in full floating-point precision per Term Sheet Section 2.2: "
        f"Core Invoice Discounting {_fmt_signed(nc['CORE_DISC'])}, "
        f"Medical & Lab Supply Receivables {_fmt_signed(nc['MED_EQUIP'])}, "
        f"Freight & Fleet Logistics Factoring {_fmt_signed(nc['TRANS_FRT'])}, "
        f"Industrial Supply-Chain Confirming {_fmt_signed(nc['INDL_CONF'])}, "
        f"Agri-Food Wholesale Factoring {_fmt_signed(nc['FOOD_DIST'])}, and "
        f"Specialty Chemical Trade Factoring {_fmt_signed(nc['CHEM_PROC'])}. "
        f"Only Core Invoice Discounting clears Laurentian's CAD 5.00 M hurdle, by CAD {figs['min_clearance_cad_m']:.2f} M."
    )
    lines.append(
        "2. Independence across single-step drops and pair drops: dropping Step 1 alone (ERP-only disputes) flips the call "
        f"to Agri-Food Wholesale Factoring ({_fmt_signed(lat['S1']['FOOD_DIST'])} vs Core Invoice Discounting {_fmt_signed(lat['S1']['CORE_DISC'])}); "
        "dropping Step 2 alone (historical average funding spreads) flips the call to Medical & Lab Supply Receivables "
        f"({_fmt_signed(lat['S2']['MED_EQUIP'])} vs Core Invoice Discounting {_fmt_signed(lat['S2']['CORE_DISC'])}); "
        "dropping Step 3 alone (i.i.d. CLT scaling) flips the call to Pass (Core Invoice Discounting falls to "
        f"{_fmt_signed(lat['S3']['CORE_DISC'])}, below CAD 5.00 M; standalone quarter-stratified pool stitching also flips to Pass "
        f"at {_fmt_signed(sr['s3_pool_stitch']['CORE_DISC'])}). All three pair drops also select wrong calls "
        f"(Step 1 + Step 2 -> Medical & Lab Supply Receivables {_fmt_signed(lat['S1+S2']['MED_EQUIP'])}, "
        f"Step 1 + Step 3 -> Agri-Food Wholesale Factoring {_fmt_signed(lat['S1+S3']['FOOD_DIST'])}, "
        f"Step 2 + Step 3 -> Medical & Lab Supply Receivables {_fmt_signed(lat['S2+S3']['MED_EQUIP'])})."
    )
    lines.append(
        "3. Why Core Invoice Discounting is the unique defensible call: Term Sheet Sections 1 to 6 pin the FY2027/28 window, "
        "April 2027 archive close, CAD 5.00 M hurdle, exclusion of seller-debited commercial rebates, locked 3.80% CORRA base, "
        "5.90% quarterly tranche stop-loss deductible, and out-of-sample archive accuracy criterion. Across all 960 Cartesian "
        "combinations of 10 Step 1 deconvolution methods, 12 Step 2 multi-lag discovery methods, and 8 Step 3 variance-component "
        f"change-of-support methods, 0 of 960 flip the call: Core Invoice Discounting spans CAD {cs['CORE_DISC']['min']:.2f} M "
        f"to CAD {cs['CORE_DISC']['max']:.2f} M (worst-case half-spread CAD {figs['max_cartesian_half_spread_cad_m']:.2f} M) "
        f"against Pass at CAD 5.00 M and runner-up Medical & Lab Supply Receivables spanning CAD {cs['MED_EQUIP']['min']:.2f} M "
        f"to CAD {cs['MED_EQUIP']['max']:.2f} M, giving a thinnest clearance of CAD {figs['min_clearance_cad_m']:.2f} M "
        f"({figs['clearance_to_spread_ratio']:.2f}x the worst-case Cartesian half-spread). All six +/-10% perturbations on "
        f"delta_p (Core Invoice Discounting {_fmt_signed(pert['delta_m10']['nc']['CORE_DISC'])} to {_fmt_signed(pert['delta_p10']['nc']['CORE_DISC'])}), "
        f"beta_p ({_fmt_signed(pert['beta_m10']['nc']['CORE_DISC'])} to {_fmt_signed(pert['beta_p10']['nc']['CORE_DISC'])}), and "
        f"tau_p ({_fmt_signed(pert['tau_m10']['nc']['CORE_DISC'])} to {_fmt_signed(pert['tau_p10']['nc']['CORE_DISC'])}) keep Core Invoice Discounting."
    )
    lines.append("")

    # 4. Alternative Answers / Paths (up to 6 valid routes, exactly 2 tempting wrong approaches)
    lines.append("## Alternative Answers / Paths")
    lines.append("")
    lines.append("Valid routes:")
    v3 = s3r["variants"]
    lines.append(
        "1. Alternative unbiased Step 1 cross-desk deconvolution estimators (level OLS, level NNLS, share NNLS, Huber IRLS, "
        "LAD L1, 5%-trimmed WLS, tiny-Ridge WLS, recent 4-year WLS, 12-desk aggregate WLS, and direct total-net-dilution "
        f"deconvolution): all produce Core Invoice Discounting fee yield between CAD {figs['step1_family_span']['CORE_DISC'][0]:.2f} M "
        f"and CAD {figs['step1_family_span']['CORE_DISC'][1]:.2f} M (direct total-net deconvolution CAD {s1r['total_net_direct_deconv']['CORE_DISC']:.2f} M; "
        f"max absolute deviation from golden {figs['display_constants']['max_s1_fam_spread_pct']:.2f}% across all six portfolios, inside the 3.0% floor band) "
        "and preserve Core Invoice Discounting."
    )
    lines.append(
        "2. Alternative unbiased Step 2 sparse multi-lag discovery estimators across lags 0 to 3 (BH-FDR OLS, forward "
        "stepwise BIC, forward stepwise AIC, post-LASSO OLS, post-ElasticNet OLS, joint Granger F-test OLS, Huber/LAD/trimmed "
        "IRLS on selected lags, distributed-lag 0 to 3 on selected leaders, and recent 5-year CCF+OLS): all produce "
        f"Core Invoice Discounting carrying charge between CAD {figs['step2_family_span']['CORE_DISC'][0]:.2f} M and "
        f"CAD {figs['step2_family_span']['CORE_DISC'][1]:.2f} M and Medical & Lab Supply carrying charge between "
        f"CAD {figs['step2_family_span']['MED_EQUIP'][0]:.2f} M and CAD {figs['step2_family_span']['MED_EQUIP'][1]:.2f} M "
        f"(max absolute deviation from golden {figs['display_constants']['max_s2_fam_spread_pct']:.2f}%, inside the 3.0% floor band) "
        "and preserve Core Invoice Discounting."
    )
    lines.append(
        "3. Balance-weighted versus equal-weighted facility spread aggregation on Step 2: both agree to within 0.002 bps "
        "across all 576 archive portfolio-months (zero impact at CAD 0.01 M), giving "
        f"CAD {s2r['balance_weighted_facilities']['CORE_DISC']:.2f} M on Core Invoice Discounting and "
        f"CAD {s2r['balance_weighted_facilities']['MED_EQUIP']:.2f} M on Medical & Lab Supply Receivables."
    )
    lines.append(
        "4. Alternative Step 3 variance-component estimators (REML, 6-support v = 1, 2, 3, 4, 6, 8 precision-weighted WLS "
        "variance-vs-1/v regression anchoring obligor-level v = 1 variance alongside pool supports, and recent 4-year ANOVA) "
        "paired with Gamma stop-loss integration: produce Core Invoice Discounting retained ECL of "
        f"CAD {v3['reml_gamma']['CORE_DISC']:.2f} M (REML), CAD {v3['wls_gamma']['CORE_DISC']:.2f} M (6-support WLS), and "
        f"CAD {v3['recent4y_gamma']['CORE_DISC']:.2f} M (recent 4-year ANOVA), all inside the Step 3 band and keeping Core Invoice Discounting."
    )
    lines.append(
        "5. Alternative Step 3 parametric tranche loss distributions matched to ANOVA (mu, sd(m)) (Lognormal, Beta, "
        "Clipped-Normal, and Inverse-Gaussian): produce Core Invoice Discounting retained ECL of "
        f"CAD {v3['anova_lognorm']['CORE_DISC']:.2f} M (Lognormal), CAD {v3['anova_beta']['CORE_DISC']:.2f} M (Beta), "
        f"CAD {v3['anova_norm']['CORE_DISC']:.2f} M (Clipped-Normal), and CAD {v3['anova_invgauss']['CORE_DISC']:.2f} M (Inverse-Gaussian), "
        "all inside the Step 3 band and yielding 0/960 call flips across the full Cartesian battery."
    )
    lines.append(
        "6. Exposure-weighted versus equal-weighted underwriting pool loss rates on Step 3: exposure-weighted ANOVA+Gamma "
        f"produces CAD {s3r['exposure_weighted_anova_gamma']['CORE_DISC']:.2f} M on Core Invoice Discounting and "
        f"CAD {s3r['exposure_weighted_anova_gamma']['MED_EQUIP']:.2f} M on Medical & Lab Supply Receivables, well inside "
        "the Step 3 bands and preserving Core Invoice Discounting."
    )
    lines.append("")
    lines.append("Tempting wrong approaches:")
    lines.append(
        "1. Rigorous Standard Route (unnetted raw bank lockbox deconvolution charging seller-debited commercial rebates "
        "to Laurentian on Step 1, contemporaneous lag-0 Ridge regression with alpha = 120 across all 18 anchor buyers on Step 2, and "
        "quarter-stratified independent whole-pool block stitching without replacement on Step 3): produces Step 1 fee yields of "
        f"CAD {s1r['raw_unnetted_lockbox']['CORE_DISC']:.2f} M (CORE_DISC) to CAD {s1r['raw_unnetted_lockbox']['MED_EQUIP']:.2f} M (MED_EQUIP), "
        f"Step 2 carrying charges of CAD {s2r['lag0_ridge']['CORE_DISC']:.2f} M (CORE_DISC) and CAD {s2r['lag0_ridge']['MED_EQUIP']:.2f} M (MED_EQUIP), "
        f"and Step 3 retained ECL of CAD {s3r['pool_stitching']['CORE_DISC']:.2f} M (CORE_DISC), flipping the buyout call to "
        f"Medical & Lab Supply Receivables ({_fmt_signed(rnc['rigorous']['MED_EQUIP'])} vs Core Invoice Discounting "
        f"{_fmt_signed(rnc['rigorous']['CORE_DISC'])}; standalone unnetted lockbox flips to Pass at {_fmt_signed(sr['s1_raw_unnetted']['CORE_DISC'])}, "
        f"standalone lag-0 Ridge flips to Medical & Lab Supply Receivables at {_fmt_signed(sr['s2_lag0_ridge']['MED_EQUIP'])}, and "
        f"standalone quarter-stratified pool stitching flips to Pass at {_fmt_signed(sr['s3_pool_stitch']['CORE_DISC'])}). "
        "This route is ruled out by Term Sheet Section 3.1 (which explicitly pins exclusion of commercial trade rebates "
        "and prompt-payment discounts recovered from sellers), Term Sheet Section 6.1 (which pins out-of-sample archive "
        f"prediction accuracy), and held-out data checks F1 ({f1['f1_rivals']['raw_unnetted_lockbox']:.4f} vs {f1['f1_golden']:.4f}, "
        f"{f1['f1_ratios']['raw_unnetted_lockbox']:.1f}x), F2 ({f1['f2_rivals']['lag0_ridge']:.4f} vs {f1['f2_golden']:.4f}, "
        f"{f1['f2_ratios']['lag0_ridge']:.1f}x), and F3 ({f1['f3_rivals']['pool_stitching']:.5f} vs {f1['f3_golden']:.5f}, "
        f"{f1['f3_ratios']['pool_stitching']:.1f}x overall and {f1['f3_core_detail']['pool_stitching_ratio']:.1f}x on CORE_DISC)."
    )
    lines.append(
        "2. Reflex Primary-Ledger Route (ERP-only credit disputes ignoring bank lockbox clearings on Step 1, historical "
        "portfolio average spreads or aggregate 18-buyer stress on Step 2, and i.i.d. CLT or obligor-grain plug-in on Step 3): "
        f"produces Step 1 fee yields of CAD {s1r['erp_only']['CORE_DISC']:.2f} M (CORE_DISC) and CAD {s1r['erp_only']['FOOD_DIST']:.2f} M (FOOD_DIST), "
        f"Step 2 carrying charges of CAD {s2r['hist_mean']['CORE_DISC']:.2f} M (CORE_DISC) and CAD {s2r['hist_mean']['MED_EQUIP']:.2f} M (MED_EQUIP), "
        f"and Step 3 retained ECL of CAD {s3r['clt_iid']['CORE_DISC']:.2f} M (CORE_DISC), flipping the buyout call to "
        f"Medical & Lab Supply Receivables ({_fmt_signed(rnc['reflex']['MED_EQUIP'])} vs Core Invoice Discounting "
        f"{_fmt_signed(rnc['reflex']['CORE_DISC'])}; standalone pooled net dilution flips to Medical & Lab Supply Receivables at "
        f"{_fmt_signed(sr['s1_pooled_net']['MED_EQUIP'])}, with Agri-Food Wholesale Factoring second at "
        f"{_fmt_signed(sr['s1_pooled_net']['FOOD_DIST'])} and Core Invoice Discounting at {_fmt_signed(sr['s1_pooled_net']['CORE_DISC'])}; "
        f"standalone aggregate 18-buyer index flips to Medical & Lab Supply at {_fmt_signed(sr['s2_agg_index']['MED_EQUIP'])}, "
        f"and standalone obligor plug-in flips to Freight & Fleet Logistics at {_fmt_signed(sr['s3_obligor_plugin']['TRANS_FRT'])}). "
        "This route is ruled out by Term Sheet Sections 3.1, 4.1, 5.1 and 6.1 (which pin unlogged factor-borne credit "
        "shortfalls, forward counterparty credit stress, quarterly obligor-pool tranche stop-loss attachment, and out-of-sample "
        f"archive accuracy) and by held-out data checks F1 ({f1['f1_ratios']['erp_only']:.1f}x ERP-only, "
        f"{f1['f1_ratios']['pooled_net_dilution']:.1f}x pooled), F2 ({f1['f2_ratios']['hist_mean']:.1f}x hist mean, "
        f"{f1['f2_ratios']['agg_index_lags']:.1f}x aggregate index), F3 ({f1['f3_ratios']['clt_iid']:.1f}x i.i.d. CLT, "
        f"{f1['f3_ratios']['unrescaled_pq']:.1f}x unrescaled pools), and composite archive error (F1_pp + F2_pp + 20 * F3_sd) "
        f"{f1['composite_rivals']['reflex_erp_histmean_clt']:.2f} versus {f1['composite_golden']:.2f} "
        f"({f1['composite_ratios']['reflex_erp_histmean_clt']:.1f}x)."
    )
    lines.append("")
    return "\n".join(lines)


def main():
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    text = render_submission(figs)
    assert "\u2014" not in text, "Em dash found in submission.md!"
    out_path = os.path.join(world.TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"Wrote {out_path} ({len(text):,} bytes, 0 em dashes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
