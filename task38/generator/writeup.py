#!/usr/bin/env python3
"""task38/generator/writeup.py: Emit task38/submission.md strictly from generator/figures.json
in the 2026-12-07 v6 answer-block order (Tags, Final Recommendation, Supplementary Questions,
Step-by-Step with Independent steps 1 to 3 plus Combine, Alternative Answers / Paths).

Zero em dashes, zero markdown tables, zero LLM filler words, and zero cross-step citations
inside Independent steps 1 to 3.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402


def _norm_ws(s):
    return re.sub(r"\s+", " ", s.replace("\u2019", "'").replace("\u2018", "'")).strip()


def _stump_block_lines(fig):
    """Emit the mandatory Valid Stump? block directly after Final Recommendation once runs/run1.md exists,
    asserting every golden figure against figures.json and every quoted phrase verbatim against runs/run1.md."""
    run1_path = os.path.join(WD.TASK_DIR, "runs", "run1.md")
    if not os.path.exists(run1_path):
        return []
    run1_text = _norm_ws(open(run1_path, "r", encoding="utf-8").read())

    g1 = fig["step1_golden"]
    b1 = fig["bands"]["step1"]
    s1r = fig["step1_detail"]["rails"]
    s1s = fig["step1_detail"]["shortcuts"]
    fal = fig["falsification"]
    ctrl = fig["controls"]

    quotes = [
        "rejected because review cadence/panel touchpoints are not state time and it materially distorts rails",
        (
            "For each rail I sorted each wallet's reviews and assigned each state to a Voronoi interval "
            "halfway to its neighbours, bounded by 1 July 2024 and 1 July 2027 (exclusive), then summed "
            "state-time across wallets. This is the continuous time-in-state prevalence, not the share of "
            "review records."
        ),
        (
            "Layer 1 convention sensitivity: midpoint/Voronoi adopted, A 49.067 / B 50.163; forward-fill "
            "to panel edges A 49.013 / B 50.070; observed-window-only A 48.681 / B 50.952. Calls unchanged; "
            "B is consistently above 50."
        ),
        (
            "Adopt Rule A - the least-disruptive FY2027/28 NPP monitoring rule with projected annual "
            "unmitigated illicit outflows strictly below AUD 50.00 million."
        ),
        (
            "19,793 of 20,000 active wallets had at least one review "
            "(PayID 4,915, QR 4,908, Remittance 4,982, Gig 4,988)."
        ),
        "This affects at most about 1% of wallets",
    ]
    for q in quotes:
        assert _norm_ws(q) in run1_text, f"Stump quote not found verbatim in runs/run1.md: {q!r}"

    # Verify Run 1's reported figures appear verbatim in runs/run1.md
    for num_s in (
        "17.286902", "11.871795", "21.807568", "7.134074", "49.066635", "50.162704",
        "22.770553", "23.707408", "20.450463", "14.202254",
        "20.423424", "13.487432", "7.904672", "5.163675",
    ):
        assert num_s in run1_text, f"Run 1 figure {num_s!r} not found in runs/run1.md"

    r1_l1_keep, r1_l1_a, r1_l1_b, r1_l1_c = 17.29, 11.87, 21.81, 7.13
    diff_a = g1["Rule A"] - r1_l1_a
    diff_b = r1_l1_b - g1["Rule B"]
    qr_pp = 100.0 * (fal["F1_qr_mule_p90"] - fal["F1_qr_std_p90"])
    or_pp = 100.0 * (fal["F1_or_mule_p90"] - fal["F1_or_std_p90"])

    return [
        "## How is each model stumped?",
        "",
        "### Independent step 1: Projected FY2027/28 persistent mule-wallet illicit outflows by candidate rule",
        (
            f"**Where it fails:** Response 1 missed Independent step 1 completely (0 of 4 candidate rules "
            f"inside their admissible bands), filing Keep Current at {r1_l1_keep:.2f} AUD M (golden "
            f"{g1['Keep Current']:.2f} AUD M, admissible band {b1['Keep Current'][0]:.2f} to "
            f"{b1['Keep Current'][1]:.2f} AUD M), Rule A at {r1_l1_a:.2f} AUD M (golden {g1['Rule A']:.2f} "
            f"AUD M, band {b1['Rule A'][0]:.2f} to {b1['Rule A'][1]:.2f} AUD M), Rule B at {r1_l1_b:.2f} "
            f"AUD M (golden {g1['Rule B']:.2f} AUD M, band {b1['Rule B'][0]:.2f} to {b1['Rule B'][1]:.2f} "
            f"AUD M), and Rule C at {r1_l1_c:.2f} AUD M (golden {g1['Rule C']:.2f} AUD M, band "
            f"{b1['Rule C'][0]:.2f} to {b1['Rule C'][1]:.2f} AUD M). Although Response 1 cleaned all "
            f"{ctrl['reviews_unique_rows']:,} unique pKYC reviews across the {ctrl['registry_active_wallets']:,} "
            f"active wallets and rejected raw review-row shares (\"{quotes[0]}\"), it substituted "
            f"deterministic Voronoi half-intervals (\"{quotes[1]}\") and certified that choice only against "
            f"nearby deterministic interval conventions (\"{quotes[2]}\"). Understating Rule A by "
            f"{diff_a:.2f} AUD M and inflating Rule B by {diff_b:.2f} AUD M caused Response 1 to commit "
            f"the wrong recommendation (\"{quotes[3]}\") at 49.07 AUD M while falsely rejecting Rule B at "
            "50.16 AUD M."
        ),
        "",
        (
            "**Why it's fair:** Board Risk Committee Minute CP-RC-FY28-04 Section 3.1 defines Layer 1 "
            "using the continuous active time-in-state prevalence of mule status across the active "
            "FY2024/25 to FY2026/27 monitored panel, and Section 4.1 requires estimates checked against "
            f"observable historical archive diagnostics. Comparing {WD.FILES['registry_csv']} "
            f"({ctrl['registry_active_wallets']:,} active wallets, 5,000 per rail) against "
            f"{WD.FILES['reviews_csv']} ({ctrl['reviews_unique_rows']:,} unique reviews) reveals strong, "
            "opposite-signed event-triggered review arrival dependence across every single rail: the "
            f"truncation-free 90-day next-review probability jumps +{qr_pp:.1f} percentage points after "
            f"an ACTIVE_MULE review on qr_merchant ({fal['F1_qr_mule_p90']:.4f} vs {fal['F1_qr_std_p90']:.4f}) "
            f"yet drops {or_pp:.1f} percentage points on outbound_remit ({fal['F1_or_mule_p90']:.4f} vs "
            f"{fal['F1_or_std_p90']:.4f}), producing a cross-rail arrival contrast of {fal['F1_obs']:.4f} "
            "alongside a 7.7x divergence in 3-year unreviewed active wallets (92 on qr_merchant and 85 on "
            "payid_p2p vs 18 on outbound_remit and 12 on gig_payout, counts Response 1 itself reported as "
            f"\"{quotes[4]}\" yet dismissed as \"{quotes[5]}\")."
        ),
        "",
        (
            f"**Why it takes reasoning:** Moving from raw review shares (Rule A "
            f"{s1s['direct_raw_share']['Rule A']:.2f} / Rule B {s1s['direct_raw_share']['Rule B']:.2f} "
            f"AUD M) to Voronoi half-intervals (Response 1: {r1_l1_a:.2f} / {r1_l1_b:.2f} AUD M), "
            f"full-window forward-fill LOCF ({s1s['forward_fill_locf']['Rule A']:.2f} / "
            f"{s1s['forward_fill_locf']['Rule B']:.2f} AUD M), empirical inverse-gap weighting "
            f"({s1s['ofs_inv_gap']['Rule A']:.2f} / {s1s['ofs_inv_gap']['Rule B']:.2f} AUD M), or a "
            f"non-informative CTMC ({s1s['ctmc_noninformative']['Rule A']:.2f} / "
            f"{s1s['ctmc_noninformative']['Rule B']:.2f} AUD M) fails on every count, because all of "
            f"them assume state-independent visit arrivals (implying a 0.0000 arrival contrast against "
            f"observed {fal['F1_obs']:.4f}) and still select Rule A. On outbound_remit and gig_payout, "
            "most mule episodes start and finish unreviewed between two STANDARD reviews and receive zero "
            "mule time under deterministic interpolation; on qr_merchant and payid_p2p, rapid mule "
            "re-reviews versus slow clean reviews stretch observed mule labels across long clean gaps. "
            "Recovering true continuous active occupancy requires fitting a 4-parameter 2-state "
            "continuous-time Markov-Modulated Poisson Process (MMPP) by exact matrix-exponential maximum "
            "likelihood per rail (including initial-interval, interior-transition, right-censored tail, "
            "and zero-review wallet terms) to separate transition rates (q01, q10) from state-dependent "
            f"review intensities (nu0, nu1), recovering continuous mule occupancies (payid_p2p "
            f"{s1r['payid_p2p']['pi1_mmpp_pct']:.2f}%, qr_merchant {s1r['qr_merchant']['pi1_mmpp_pct']:.2f}%, "
            f"outbound_remit {s1r['outbound_remit']['pi1_mmpp_pct']:.2f}%, gig_payout "
            f"{s1r['gig_payout']['pi1_mmpp_pct']:.2f}%) that reproduce the 90-day arrival contrast at "
            f"{fal['F1_gold']:.4f}."
        ),
        "",
        (
            "**Steps made:** Response 1 made Independent step 2 (filing Keep Current 22.77, Rule A 23.71, "
            "Rule B 20.45, and Rule C 14.20 AUD M, all 4 rules inside their admissible bands via "
            "common-prevalence Dawid-Skene EM and signal-squared exponential learning-curve fitting) and "
            "Independent step 3 (filing Keep Current 20.42, Rule A 13.49, Rule B 7.90, and Rule C 5.16 "
            "AUD M, all 4 rules inside their admissible bands via 168-hour AEST clean baselines and "
            "12-17 minute matched-filter burst onset scanning); only Independent step 1 stumped "
            "Response 1 (single-response mode: no Response 2 was produced)."
        ),
        "",
    ]


def write_submission():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        fig = json.load(fh)

    ctrl = fig["controls"]
    g1 = fig["step1_golden"]
    g2 = fig["step2_golden"]
    g3 = fig["step3_golden"]
    tot = fig["combine_totals"]
    hr = fig["combine_headroom"]
    b1 = fig["bands"]["step1"]
    b2 = fig["bands"]["step2"]
    b3 = fig["bands"]["step3"]
    s1r = fig["step1_detail"]["rails"]
    s1v = fig["step1_detail"]["variants"]
    s1g = fig["step1_detail"]["grid_7d_rule"]
    s1s = fig["step1_detail"]["shortcuts"]
    s2f = fig["step2_detail"]["feeds"]
    s2c = fig["step2_detail"]["curve_mm"]
    s2p = fig["step2_detail"]["rule_pools"]
    s2v = fig["step2_detail"]["variants"]
    s2s = fig["step2_detail"]["shortcuts"]
    s3e = fig["step3_rail_exposure"]
    s3v = fig["step3_detail"]["variants"]
    s3r = fig["step3_detail"]["additional_rivals"]["sustained_2sd_full_win"]
    s3s = fig["step3_detail"]["shortcuts"]
    fal = fig["falsification"]
    cs = fal["composite_scales"]
    rob = fig["robustness"]
    rt = fig["routes"]

    lines = [
        "## Tags",
        "",
        "Domain: Banking, Credit & Financial Risk",
        "Subdomain: Fraud & AML Detection",
        "Analysis type: Anomaly Detection & Diagnostics",
        "",
        "## Final Recommendation",
        "",
        (
            "Adopt Rule B as CoralPay Instant Clearing Pty Ltd's least-disruptive qualifying FY2027/28 NPP "
            "real-time AML monitoring rule under Board Risk Committee Minute CP-RC-FY28-04, with total projected "
            f"FY2027/28 unmitigated illicit outflows of {tot['Rule B']:.2f} AUD M (headroom +{hr['Rule B']:.2f} "
            "AUD M below the AUD 50.00 million safeguarding ceiling; Qualifies), rejecting Keep Current at "
            f"{tot['Keep Current']:.2f} AUD M (headroom {hr['Keep Current']:.2f} AUD M; Breaches) and Rule A at "
            f"{tot['Rule A']:.2f} AUD M (headroom {hr['Rule A']:.2f} AUD M; Breaches), and avoiding the heavier "
            f"operational friction of Rule C at {tot['Rule C']:.2f} AUD M (headroom +{hr['Rule C']:.2f} AUD M; "
            "Qualifies) and an emergency platform throttle. "
            f"Projected FY2027/28 persistent mule-wallet illicit outflows reach {g1['Rule A']:.2f} AUD M under "
            f"Rule A, {g1['Rule B']:.2f} AUD M under Rule B, {g1['Keep Current']:.2f} AUD M under Keep Current, "
            f"and {g1['Rule C']:.2f} AUD M under Rule C. "
            f"Projected FY2027/28 real-time scam and account-takeover detector leakage equals "
            f"{g2['Rule B']:.2f} AUD M under Rule B versus {g2['Rule A']:.2f} AUD M under Rule A, "
            f"{g2['Keep Current']:.2f} AUD M under Keep Current, and {g2['Rule C']:.2f} AUD M under Rule C. "
            f"Projected FY2027/28 multi-hop instant-rail cascade outflows fall to {g3['Rule B']:.2f} AUD M "
            f"under Rule B versus {g3['Keep Current']:.2f} AUD M under Keep Current, {g3['Rule A']:.2f} AUD M "
            f"under Rule A, and {g3['Rule C']:.2f} AUD M under Rule C."
        ),
        "",
    ]
    lines.extend(_stump_block_lines(fig))
    lines.extend([
        "## Supplementary Questions",
        "",
        f"### {WD.GOLDEN_FILES['csv']}",
        (
            "Four-row compliance option table ordered by ascending operational disruption carrying each option's "
            "projected FY2027/28 persistent mule-wallet outflows, scam and account-takeover detector leakage, "
            "multi-hop cascade outflows, total projected outflows against the AUD 50.00 million ceiling, "
            "headroom, and qualifying status."
        ),
        "",
        "1. Projected FY2027/28 persistent mule-wallet illicit outflows (AUD millions) by candidate rule:",
        f"a. Keep Current: {g1['Keep Current']:.2f} AUD M (admissible band {b1['Keep Current'][0]:.2f} to {b1['Keep Current'][1]:.2f} AUD M)",
        f"b. Rule A: {g1['Rule A']:.2f} AUD M (admissible band {b1['Rule A'][0]:.2f} to {b1['Rule A'][1]:.2f} AUD M)",
        f"c. Rule B: {g1['Rule B']:.2f} AUD M (admissible band {b1['Rule B'][0]:.2f} to {b1['Rule B'][1]:.2f} AUD M)",
        f"d. Rule C: {g1['Rule C']:.2f} AUD M (admissible band {b1['Rule C'][0]:.2f} to {b1['Rule C'][1]:.2f} AUD M)",
        "",
        "2. Projected FY2027/28 real-time scam and account-takeover detector leakage (AUD millions) by candidate rule:",
        f"a. Keep Current: {g2['Keep Current']:.2f} AUD M (admissible band {b2['Keep Current'][0]:.2f} to {b2['Keep Current'][1]:.2f} AUD M)",
        f"b. Rule A: {g2['Rule A']:.2f} AUD M (admissible band {b2['Rule A'][0]:.2f} to {b2['Rule A'][1]:.2f} AUD M)",
        f"c. Rule B: {g2['Rule B']:.2f} AUD M (admissible band {b2['Rule B'][0]:.2f} to {b2['Rule B'][1]:.2f} AUD M)",
        f"d. Rule C: {g2['Rule C']:.2f} AUD M (admissible band {b2['Rule C'][0]:.2f} to {b2['Rule C'][1]:.2f} AUD M)",
        "",
        "3. Projected FY2027/28 multi-hop instant-rail cascade outflows (AUD millions) by candidate rule:",
        f"a. Keep Current: {g3['Keep Current']:.2f} AUD M (admissible band {b3['Keep Current'][0]:.2f} to {b3['Keep Current'][1]:.2f} AUD M)",
        f"b. Rule A: {g3['Rule A']:.2f} AUD M (admissible band {b3['Rule A'][0]:.2f} to {b3['Rule A'][1]:.2f} AUD M)",
        f"c. Rule B: {g3['Rule B']:.2f} AUD M (admissible band {b3['Rule B'][0]:.2f} to {b3['Rule B'][1]:.2f} AUD M)",
        f"d. Rule C: {g3['Rule C']:.2f} AUD M (admissible band {b3['Rule C'][0]:.2f} to {b3['Rule C'][1]:.2f} AUD M)",
        "",
        "4. Total projected FY2027/28 unmitigated illicit outflows against the AUD 50.00 million safeguarding ceiling, headroom, and qualifying status (unrounded layer sums prior to two-decimal display):",
        f"a. Keep Current: {tot['Keep Current']:.2f} AUD M, headroom {hr['Keep Current']:.2f} AUD M, Breaches",
        f"b. Rule A: {tot['Rule A']:.2f} AUD M, headroom {hr['Rule A']:.2f} AUD M, Breaches",
        f"c. Rule B: {tot['Rule B']:.2f} AUD M, headroom +{hr['Rule B']:.2f} AUD M, Qualifies",
        f"d. Rule C: {tot['Rule C']:.2f} AUD M, headroom +{hr['Rule C']:.2f} AUD M, Qualifies",
        "",
        f"### {WD.GOLDEN_FILES['pptx']}",
        (
            "Seven-slide Board Risk Committee decision deck opening with the Rule B recommendation and stacked "
            "option comparison on Slide 1, independent exposure derivations on Slides 2 to 4, archive diagnostics "
            "and 64-variant sensitivity on Slide 5, shortcut audit on Slide 6, and FY2027/28 cutover controls on Slide 7."
        ),
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: Projected FY2027/28 persistent mule-wallet illicit outflows by candidate rule",
        (
            f"1. Filter {WD.FILES['registry_csv']} to the {ctrl['registry_active_wallets']:,} active FY2024/25 "
            f"to FY2026/27 monitored wallets (excluding {ctrl['registry_closed_pre_fy25']:,} pre-FY25 closed "
            f"accounts per CP-RC-FY28-04 Section 3.1), parse mixed Australian DD/MM/YYYY and ISO-8601 UTC "
            f"timestamps in {WD.FILES['reviews_csv']}, and deduplicate on review_id ({ctrl['reviews_duplicates_removed']:,} "
            f"batch duplicates removed), retaining {ctrl['reviews_unique_rows']:,} unique pKYC wallet reviews "
            "across the four NPP rails."
        ),
        (
            "2. Check event-triggered review arrival dependence across rails before fitting occupancy: in "
            f"{WD.FILES['reviews_csv']}, truncation-free 90-day next-review probabilities diverge sharply in "
            f"opposite directions across states (qr_merchant {fal['F1_qr_mule_p90']:.4f} active mule vs "
            f"{fal['F1_qr_std_p90']:.4f} standard; outbound_remit {fal['F1_or_mule_p90']:.4f} active mule vs "
            f"{fal['F1_or_std_p90']:.4f} standard; cross-rail contrast {fal['F1_obs']:.4f}). Raw review shares "
            f"({s1r['qr_merchant']['pi1_raw_pct']:.2f}% on qr_merchant vs {s1r['outbound_remit']['pi1_raw_pct']:.2f}% "
            f"on outbound_remit), forward-fill LOCF ({s1r['qr_merchant']['pi1_locf_pct']:.2f}% vs "
            f"{s1r['outbound_remit']['pi1_locf_pct']:.2f}%), and non-informative CTMC ({s1r['qr_merchant']['pi1_ctmc_pct']:.2f}% "
            f"vs {s1r['outbound_remit']['pi1_ctmc_pct']:.2f}%) all assume state-independent observation arrivals "
            f"(implying a 0.0000 contrast against observed {fal['F1_obs']:.4f})."
        ),
        (
            "3. Fit the exact four-parameter 2-state continuous-time Markov-Modulated Poisson Process (MMPP) "
            "maximum likelihood model per rail using initial-review, interior inter-review, right-censored tail, "
            "and zero-review wallet terms over the 3-year closed window, recovering continuous mule occupancy "
            f"pi1 = q01/(q01 + q10) and arrival ratios nu1/nu0: payid_p2p {s1r['payid_p2p']['pi1_mmpp_pct']:.2f}% "
            f"({s1r['payid_p2p']['nu_ratio']:.2f}x), qr_merchant {s1r['qr_merchant']['pi1_mmpp_pct']:.2f}% "
            f"({s1r['qr_merchant']['nu_ratio']:.2f}x), outbound_remit {s1r['outbound_remit']['pi1_mmpp_pct']:.2f}% "
            f"({s1r['outbound_remit']['nu_ratio']:.2f}x), and gig_payout {s1r['gig_payout']['pi1_mmpp_pct']:.2f}% "
            f"({s1r['gig_payout']['nu_ratio']:.2f}x), reproducing the 90-day arrival contrast at {fal['F1_gold']:.4f}. "
            f"Multiply each rail's pi1 by projected FY2027/28 active wallets in {WD.FILES['forecast_xlsx']} "
            "(rail_wallet_forecast) and mean verified annualised mule outflow, then apply each option's rail "
            f"velocity cap reductions from {WD.FILES['rule_json']} per CP-RC-FY28-04 Section 3.1. By contrast, "
            f"forward-fill LOCF drops Rule A to {s1s['forward_fill_locf']['Rule A']:.2f} AUD M and inflates Rule B "
            f"to {s1s['forward_fill_locf']['Rule B']:.2f} AUD M (non-informative CTMC gives "
            f"{s1s['ctmc_noninformative']['Rule A']:.2f} and {s1s['ctmc_noninformative']['Rule B']:.2f} AUD M; "
            f"raw shares give {s1s['direct_raw_share']['Rule A']:.2f} and {s1s['direct_raw_share']['Rule B']:.2f} AUD M), "
            f"all ruled out by the {fal['F1_obs']:.4f} arrival contrast."
        ),
        (
            f"4. Result: Projected FY2027/28 persistent mule-wallet illicit outflows are Keep Current "
            f"{g1['Keep Current']:.2f} AUD M (band {b1['Keep Current'][0]:.2f} to {b1['Keep Current'][1]:.2f}), "
            f"Rule A {g1['Rule A']:.2f} AUD M ({b1['Rule A'][0]:.2f} to {b1['Rule A'][1]:.2f}), "
            f"Rule B {g1['Rule B']:.2f} AUD M ({b1['Rule B'][0]:.2f} to {b1['Rule B'][1]:.2f}), and "
            f"Rule C {g1['Rule C']:.2f} AUD M ({b1['Rule C'][0]:.2f} to {b1['Rule C'][1]:.2f})."
        ),
        "",
        "### Independent step 2: Projected FY2027/28 real-time scam and account-takeover detector leakage by candidate rule",
        (
            f"1. Deduplicate {WD.FILES['concordance_csv']} on pair_id ({ctrl['concordance_duplicates_removed']:,} "
            f"duplicates removed, leaving {ctrl['concordance_unique_rows']:,} unique unlabelled dual-reviewer "
            f"pairs: 18,000 within-feed and 12,000 cross-feed) and deduplicate {WD.FILES['retraining_csv']} on "
            f"cycle_id ({ctrl['cycles_duplicates_removed']} duplicates removed, leaving {ctrl['cycles_unique_rows']} "
            "historical FY2024/25 to FY2026/27 refresh cycles across the three legacy feeds)."
        ),
        (
            "2. Invert each feed's within-feed disagreement rate p_disagree = 2e(1 - e) to recover symmetric "
            f"label flip rate e_hat = 0.5*(1 - sqrt(1 - 2*p_disagree)) and squared information weight "
            f"s^2 = (1 - 2e_hat)^2: feed_forensic_desk e_hat = {s2f['feed_forensic_desk']['e_hat']:.4f} "
            f"(s^2 = {s2f['feed_forensic_desk']['s_sq']:.4f}), feed_partner_bank {s2f['feed_partner_bank']['e_hat']:.4f} "
            f"({s2f['feed_partner_bank']['s_sq']:.4f}), feed_legacy_ops {s2f['feed_legacy_ops']['e_hat']:.4f} "
            f"({s2f['feed_legacy_ops']['s_sq']:.4f}), feed_branch_escalations {s2f['feed_branch_escalations']['e_hat']:.4f} "
            f"({s2f['feed_branch_escalations']['s_sq']:.4f}), and feed_crowd_report {s2f['feed_crowd_report']['e_hat']:.4f} "
            f"({s2f['feed_crowd_report']['s_sq']:.4f}). Verify the scaling exponent on historical cycles: joint "
            f"within-and-cross concordance MLE with a free noise exponent estimates beta_hat = "
            f"{fig['step2_detail']['free_exponent_beta_hat']:.4f} (confirming squared scaling)."
        ),
        (
            "3. Convert every historical cycle into effective information N_eff = sum(N_f * (1 - 2e_hat_f)^2), "
            f"fit the Michaelis-Menten learning curve miss(N_eff) = {s2c['L_floor']:.4f} + {s2c['A_drop']:.4f} / "
            f"(1 + N_eff / {s2c['K_half']:.1f}), and evaluate each candidate option's FY2027/28 training pool from "
            f"{WD.FILES['rule_json']} onto the approved AUD {fig['meta']['g_scam_fy28_aud_m']:.1f} million gross "
            f"baseline in {WD.FILES['forecast_xlsx']} (scam_exposure_baseline) per CP-RC-FY28-04 Section 3.2 "
            f"(Rule B N_eff = {s2p['Rule B']['n_eff_s2']:.1f} giving {s2p['Rule B']['miss_rate_golden_pct']:.2f}% "
            f"miss rate vs Rule A N_eff = {s2p['Rule A']['n_eff_s2']:.1f} giving "
            f"{s2p['Rule A']['miss_rate_golden_pct']:.2f}%). By contrast, fitting Michaelis-Menten on "
            f"accuracy-weighted counts N*(1 - e_hat) drops Rule A to {s2s['acc_weighted']['Rule A']:.2f} AUD M and "
            f"inflates Rule B to {s2s['acc_weighted']['Rule B']:.2f} AUD M (raw N gives "
            f"{s2s['direct_raw_n']['Rule A']:.2f} and {s2s['direct_raw_n']['Rule B']:.2f} AUD M; linear N*(1 - 2e) "
            f"gives {s2s['ofs_linear_signal']['Rule A']:.2f} and {s2s['ofs_linear_signal']['Rule B']:.2f} AUD M); "
            f"all three are refuted by single-feed historical retraining RMSE ({fal['F2_gold_sf_rmse']:.4f} golden "
            f"vs {fal['F2_rival_acc_rmse']:.4f} accuracy-weighted, {fal['F2_rival_lin_rmse']:.4f} linear, and "
            f"{fal['F2_rival_dir_rmse']:.4f} raw)."
        ),
        (
            f"4. Result: Projected FY2027/28 real-time scam and account-takeover detector leakage is Keep Current "
            f"{g2['Keep Current']:.2f} AUD M (band {b2['Keep Current'][0]:.2f} to {b2['Keep Current'][1]:.2f}), "
            f"Rule A {g2['Rule A']:.2f} AUD M ({b2['Rule A'][0]:.2f} to {b2['Rule A'][1]:.2f}), "
            f"Rule B {g2['Rule B']:.2f} AUD M ({b2['Rule B'][0]:.2f} to {b2['Rule B'][1]:.2f}), and "
            f"Rule C {g2['Rule C']:.2f} AUD M ({b2['Rule C'][0]:.2f} to {b2['Rule C'][1]:.2f})."
        ),
        "",
        "### Independent step 3: Projected FY2027/28 multi-hop instant-rail cascade outflows by candidate rule",
        (
            f"1. Deduplicate {WD.FILES['cascades_csv']} on cascade_id ({ctrl['cascades_duplicates_removed']} "
            f"duplicates removed, leaving {ctrl['cascades_unique_rows']} unique historical cascades) and "
            f"{WD.FILES['telemetry_csv']} on telemetry_id ({ctrl['telemetry_duplicates_removed']:,} duplicates "
            f"removed, leaving {ctrl['telemetry_unique_rows']:,} unique rows: {ctrl['telemetry_background_rows']:,} "
            f"clean 168-hour AEST baseline rows and {ctrl['telemetry_incident_rows']:,} incident-window minute rows)."
        ),
        (
            "2. Compute each rail's 168-hour-of-week AEST baseline mean and sample standard deviation (ddof=1) of "
            "gross_flow_aud from clean background rows (blank cascade_id) and standardize every cascade's 60-minute "
            f"gross_flow_aud series into hour-of-week z-scores. Across the {fal['F3_n_triggered']} historical "
            "cascades where qr_merchant crosses z >= 4.0 at minute t_q >= 5, the F3 pre-alert upstream lead contrast "
            "(mean across triggered cascades of pointwise max(z_outbound_remit, z_gig_payout) - z_qr_merchant over "
            f"[t_q - 4, t_q - 1]) averages +{fal['F3_obs_lead_sd']:.3f} SD before downstream cash-out fan-in surges, "
            "proving that peak anomalies on qr_merchant reflect downstream cash-out amplification rather than "
            "cascade origin."
        ),
        (
            "3. Detect each rail's earliest sustained onset by maximizing the post-10-minute minus full-pre-window "
            "jump argmax_{t in [8, 43]} (mean(z[t:t+10]) - mean(z[0:t])) >= 1.85 SD (breaking cross-rail ties by "
            "earliest minute t, then largest jump), attribute each cascade's net_external_outflow_aud to its "
            "earliest originating rail (81.7% attributed to outbound_remit and gig_payout; model-implied pre-alert "
            f"lead +{fal['F3_gold_lead_sd']:.3f} SD from the mean across the {fal['F3_n_triggered']} triggered "
            f"cascades of the attributed rail's fitted onset jump on the {fal['F3_n_upstream_before_tq']} upstream "
            f"cascades with t_on < t_q and 0.0 otherwise, or +{fal['F3_orig_pre_237_sd']:.3f} SD from the attributed "
            f"rail's realized [t_q - 4, t_q - 1] excess over those {fal['F3_n_triggered']} cascades and "
            f"+{fal['F3_up_pre_240_sd']:.3f} SD for the pointwise upstream lead scaled over all "
            f"{ctrl['cascades_unique_rows']} cascades, vs observed +{fal['F3_obs_lead_sd']:.3f} SD), annualise over "
            f"3.0 years, and scale by FY2027/28 rail growth multipliers in {WD.FILES['forecast_xlsx']} "
            f"(cascade_volume_growth) to obtain originating-rail FY2027/28 exposure: outbound_remit "
            f"{s3e['outbound_remit']:.2f}, gig_payout {s3e['gig_payout']:.2f}, qr_merchant {s3e['qr_merchant']:.2f}, "
            f"and payid_p2p {s3e['payid_p2p']:.2f} AUD M. Apply each rule's circuit breakers from "
            f"{WD.FILES['rule_json']} using 0.80 originating-rail interception and 0.15 downstream-only interception "
            f"per CP-RC-FY28-04 Section 3.3. By contrast, attributing cascades to the highest peak hour-of-week "
            f"z-score rail drops Keep Current to {s3s['peak_how_z']['Keep Current']:.2f} AUD M and inflates Rule B "
            f"to {s3s['peak_how_z']['Rule B']:.2f} AUD M (primary_alert_rail gives "
            f"{s3s['direct_primary_alert']['Keep Current']:.2f} and {s3s['direct_primary_alert']['Rule B']:.2f} AUD M; "
            f"flat 24/7 onset gives {s3s['ofs_flat_2sd']['Keep Current']:.2f} and "
            f"{s3s['ofs_flat_2sd']['Rule B']:.2f} AUD M), all refuted by the +{fal['F3_obs_lead_sd']:.3f} SD "
            "pre-alert lead contrast (0.000 SD under victim-as-source)."
        ),
        (
            f"4. Result: Projected FY2027/28 multi-hop instant-rail cascade outflows are Keep Current "
            f"{g3['Keep Current']:.2f} AUD M (band {b3['Keep Current'][0]:.2f} to {b3['Keep Current'][1]:.2f}), "
            f"Rule A {g3['Rule A']:.2f} AUD M ({b3['Rule A'][0]:.2f} to {b3['Rule A'][1]:.2f}), "
            f"Rule B {g3['Rule B']:.2f} AUD M ({b3['Rule B'][0]:.2f} to {b3['Rule B'][1]:.2f}), and "
            f"Rule C {g3['Rule C']:.2f} AUD M ({b3['Rule C'][0]:.2f} to {b3['Rule C'][1]:.2f})."
        ),
        "",
        "### Combine",
        (
            "1. Sum each candidate option's three disjoint annual unmitigated outflow layers (unrounded before "
            "two-decimal display) against the binding AUD 50.00 million safeguarding ceiling under CP-RC-FY28-04 "
            "Section 2.1 (excluding corporate office attendance and wholesale scheme fee rebates per Section 1.3): "
            f"Keep Current {tot['Keep Current']:.2f} AUD M (headroom {hr['Keep Current']:.2f} M, breaches ceiling), "
            f"Rule A {tot['Rule A']:.2f} AUD M (headroom {hr['Rule A']:.2f} M, breaches ceiling), "
            f"Rule B {tot['Rule B']:.2f} AUD M (headroom +{hr['Rule B']:.2f} M, qualifies), and "
            f"Rule C {tot['Rule C']:.2f} AUD M (headroom +{hr['Rule C']:.2f} M, qualifies at higher disruption). "
            "Selecting the least-disruptive qualifying option under Section 2.2 (disruption ranks 1 through 4: "
            "18,400, 24,800, 33,500, and 46,200 estimated annual alerts) adopts Rule B."
        ),
        (
            "2. Independence across all three steps: dropping Step 1 alone (forward-fill LOCF) pulls Rule A to "
            f"{rt['S1_dropped']['totals']['Rule A']:.2f} AUD M and pushes Rule B to "
            f"{rt['S1_dropped']['totals']['Rule B']:.2f} AUD M, flipping the call to {rt['S1_dropped']['call']}; "
            f"dropping Step 2 alone (accuracy-weighted N*(1 - e)) pushes Rule B to "
            f"{rt['S2_dropped']['totals']['Rule B']:.2f} AUD M while Keep Current "
            f"({rt['S2_dropped']['totals']['Keep Current']:.2f} M) and Rule A "
            f"({rt['S2_dropped']['totals']['Rule A']:.2f} M) remain above ceiling, flipping the call to "
            f"{rt['S2_dropped']['call']}; dropping Step 3 alone (peak hour-of-week z-score) pulls Keep Current to "
            f"{rt['S3_dropped']['totals']['Keep Current']:.2f} AUD M and pushes Rule B to "
            f"{rt['S3_dropped']['totals']['Rule B']:.2f} AUD M, flipping the call to {rt['S3_dropped']['call']}. "
            f"Dropping any pair (S1+S2 -> {rt['S1_S2_dropped']['call']}, S1+S3 -> {rt['S1_S3_dropped']['call']}, "
            f"S2+S3 -> {rt['S2_S3_dropped']['call']}) or all three (reflex -> {rt['reflex']['call']} at "
            f"{rt['reflex']['totals']['Keep Current']:.2f} AUD M vs Rule B at {rt['reflex']['totals']['Rule B']:.2f} AUD M) "
            "misses Rule B, and fixing any single step alone from the reflex route still misses Rule B."
        ),
        (
            f"3. Margins and archive checks: nearest clearance to AUD 50.00 million is {rob['nearest_clearance_aud_m']:.2f} "
            f"AUD M on Rule B ({tot['Rule B']:.2f} vs 50.00 AUD M), equal to {rob['margin_to_spread_ratio']:.2f}x "
            f"the maximum 64-variant spread ({rob['max_variant_spread_3dp']:.3f} AUD M). All "
            f"{rob['variants_matching_call']} of {rob['variants_total']} Cartesian estimator combinations and all "
            f"{rob['forcing_perturbations_holding']} of {rob['forcing_perturbations_total']} +/-20% layer forcing "
            "perturbations adopt Rule B; Step 1 MMPP and Step 2 nonlinear least-squares fits are invariant across "
            "multi-start optimizer initializations, and combining analytical Fisher SE (Step 1) with bootstrap SEs "
            f"(Steps 2 and 3) yields SE = {rob['sampling_se_rule_b_aud_m']:.3f} AUD M on Rule B "
            f"({rob['sampling_se_clearance_rule_b']:.1f} SEs below the AUD 50.00 million ceiling; Keep Current sits "
            f"{rob['sampling_se_clearance_keep_current']:.1f} SEs above and Rule A sits "
            f"{rob['sampling_se_clearance_rule_a']:.1f} SEs above). Composite native-unit archive diagnostic error "
            f"across F1, F2, and F3 (Euclidean norm with normalization scales ({cs[0]:.3f}, {cs[1]:.3f}, {cs[2]:.2f})) "
            f"is {fal['composite_golden']:.2f} against {fal['composite_S1']:.2f} (S1 LOCF/CTMC, {fal['ratio_S1']:.1f}x), "
            f"{fal['composite_S2']:.2f} (S2 accuracy-weighted, {fal['ratio_S2']:.1f}x), {fal['composite_S3']:.2f} "
            f"(S3 peak-z, {fal['ratio_S3']:.1f}x), and {fal['composite_reflex']:.2f} (combined reflex, "
            f"{fal['ratio_reflex']:.1f}x)."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Conditional-on-first-review MMPP MLE (tail plus interior transitions) on Step 1 gives Keep Current "
            f"{s1v['mmpp_cond_tail']['Keep Current']:.2f}, Rule A {s1v['mmpp_cond_tail']['Rule A']:.2f}, Rule B "
            f"{s1v['mmpp_cond_tail']['Rule B']:.2f}, and Rule C {s1v['mmpp_cond_tail']['Rule C']:.2f} AUD M, "
            "landing inside Step 1 bands and keeping Rule B."
        ),
        (
            f"2. Seven-day rounded grid MMPP MLE (rounding each review timestamp from 1 July 2024 UTC to the nearest "
            f"{s1g['step_days']}-day multiple floored at {s1g['min_first_days']:.1f} days, flooring consecutive "
            f"same-wallet intervals at {s1g['min_dt_days']:.2f} days, and capping final review times "
            f"{s1g['tail_cap_days']:.1f} days before the 3-year window end) or 2-year FY2025/26 to FY2026/27 MMPP MLE "
            f"on Step 1 gives Rule A {s1v['mmpp_grid_7d']['Rule A']:.2f} / {s1v['mmpp_2yr']['Rule A']:.2f} AUD M and "
            f"Rule B {s1v['mmpp_grid_7d']['Rule B']:.2f} / {s1v['mmpp_2yr']['Rule B']:.2f} AUD M, both inside bands "
            "and keeping Rule B."
        ),
        (
            f"3. Shifted power-law learning curve on signal-squared counts N*(1 - 2e)^2 on Step 2 gives Keep Current "
            f"{s2v['power_theory']['Keep Current']:.2f}, Rule A {s2v['power_theory']['Rule A']:.2f}, Rule B "
            f"{s2v['power_theory']['Rule B']:.2f}, and Rule C {s2v['power_theory']['Rule C']:.2f} AUD M, inside "
            "Step 2 bands and keeping Rule B."
        ),
        (
            f"4. Joint within-and-cross concordance MLE with free noise exponent (beta_hat = "
            f"{fig['step2_detail']['free_exponent_beta_hat']:.4f}) or 2-year FY2025/26 to FY2026/27 joint "
            f"Michaelis-Menten fit on Step 2 gives Rule A {s2v['cross_free_beta']['Rule A']:.2f} / "
            f"{s2v['mm_2yr_joint']['Rule A']:.2f} AUD M and Rule B {s2v['cross_free_beta']['Rule B']:.2f} / "
            f"{s2v['mm_2yr_joint']['Rule B']:.2f} AUD M, inside Step 2 bands and keeping Rule B."
        ),
        (
            "5. Earliest 2-minute sustained hour-of-week z >= 2.0 crossing (scanning minutes [8..59] gives Keep "
            f"Current {s3v['sustained_2sd']['Keep Current']:.2f} and Rule B {s3v['sustained_2sd']['Rule B']:.2f} "
            f"AUD M; literal full-window [0..59] scan gives Keep Current {s3r['Keep Current']:.2f} and Rule B "
            f"{s3r['Rule B']:.2f} AUD M), median/MAD hour-of-week jump onset (Keep Current "
            f"{s3v['robust_mad_cusum']['Keep Current']:.2f}, Rule B {s3v['robust_mad_cusum']['Rule B']:.2f} AUD M), "
            "or 2-year FY2025/26 to FY2026/27 jump onset attribution (Keep Current "
            f"{s3v['xcorr_2yr']['Keep Current']:.2f}, Rule B {s3v['xcorr_2yr']['Rule B']:.2f} AUD M) on Step 3 all "
            "land inside Step 3 bands and keep Rule B."
        ),
        (
            f"6. All {rob['variants_matching_call']} of {rob['variants_total']} Cartesian combinations across the "
            "four Step 1, four Step 2, and four Step 3 estimators above land inside every graded band and file the "
            f"identical Rule B decision (maximum deviation {rob['max_variant_spread_3dp']:.3f} AUD M vs "
            f"{rob['nearest_clearance_aud_m']:.2f} AUD M clearance)."
        ),
        "",
        "Tempting wrong approaches:",
        (
            "1. Standard single-file shortcuts (forward-fill LOCF or non-informative CTMC on pKYC wallet reviews, "
            "nonlinear Michaelis-Menten on accuracy-weighted counts N*(1 - e), and peak hour-of-week z-score "
            f"cascade attribution): combined reflex places Keep Current at {rt['reflex']['totals']['Keep Current']:.2f} "
            f"AUD M, Rule A at {rt['reflex']['totals']['Rule A']:.2f} AUD M, and Rule B at "
            f"{rt['reflex']['totals']['Rule B']:.2f} AUD M, recommending {rt['reflex']['call']} (rigorous CTMC "
            f"variant places Keep Current at {rt['rigorous']['totals']['Keep Current']:.2f} and Rule B at "
            f"{rt['rigorous']['totals']['Rule B']:.2f} AUD M, also recommending {rt['rigorous']['call']}); "
            "individually, LOCF alone calls Rule A (48.43 AUD M), accuracy-weighted N*(1 - e) alone calls Rule C "
            "(Rule B at 52.06 AUD M), and peak-z alone calls Keep Current (46.46 AUD M). Every one is ruled out by "
            "CP-RC-FY28-04 Sections 3.1 to 4.1 and observable archive data checks F1 (0.5181 observed vs 0.0000 "
            f"state-independent), F2 (single-feed RMSE {fal['F2_gold_sf_rmse']:.4f} vs {fal['F2_rival_acc_rmse']:.4f}), "
            f"and F3 (pre-alert lead +{fal['F3_obs_lead_sd']:.3f} vs 0.000 SD)."
        ),
        (
            "2. Direct face-value counts, partial one-fact adjustments, or rigid cutoffs (raw pKYC review shares, "
            f"raw label counts N, and primary_alert_rail gross spikes place Keep Current at "
            f"{rt['direct']['totals']['Keep Current']:.2f}, Rule A at {rt['direct']['totals']['Rule A']:.2f}, and "
            f"Rule B at {rt['direct']['totals']['Rule B']:.2f} AUD M, calling {rt['direct']['call']}; empirical "
            f"inverse-gap weighting alone puts Rule A at {rt['ofs_S1']['totals']['Rule A']:.2f} AUD M calling "
            f"{rt['ofs_S1']['call']}; flat 24/7 onset alone puts Rule B at {rt['ofs_S3']['totals']['Rule B']:.2f} "
            f"AUD M calling {rt['ofs_S3']['call']}; strict rev >= 4 / drop e > 0.35 / z >= 4.5 cutoffs push Rule B "
            f"to {rt['cutoff']['totals']['Rule B']:.2f} AUD M calling {rt['cutoff']['call']}): all are ruled out "
            "by CP-RC-FY28-04 Sections 3.1 to 4.1 (continuous active prevalence, historical refresh accuracy, and "
            f"originating-rail attribution) and closed-archive checks F1, F2 ({fal['F2_rival_dir_rmse']:.4f} raw / "
            f"{fal['F2_rival_lin_rmse']:.4f} linear vs {fal['F2_gold_sf_rmse']:.4f} golden), and F3."
        ),
        "",
    ])

    text = "\n".join(lines)
    assert "\u2014" not in text, "Em dash detected in submission.md!"
    out_path = os.path.join(WD.TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Wrote {out_path} ({len(text):,} chars)")
    return out_path


if __name__ == "__main__":
    write_submission()
