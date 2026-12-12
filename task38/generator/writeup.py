#!/usr/bin/env python3
"""task38/generator/writeup.py: Emit task38/submission.md strictly from generator/figures.json
for Architecture v3 in the 2026-12-07 v6 answer-block order:
  - Tags
  - Final Recommendation (call + rejected alternatives ONLY in Sentence 1; single-step figures only after)
  - Supplementary Questions (one numbered ask per independent step; zero cross-step Combine ask)
  - Step-by-Step (Independent step 1, Independent step 2, Independent step 3, Combine with explicit BOOTSTRAP_SEED = 380301)
  - Alternative Answers / Paths (Valid routes up to 6, Tempting wrong approaches 2)

Zero How is each model stumped? block (no arch 3 runs saved yet), zero em dashes, zero markdown
tables, zero LLM filler words, and zero cross-step citations inside Independent steps 1 to 3.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402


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
    s1g = fig["step1_detail"]["grid_7d_rule"]
    s1v = fig["step1_detail"]["variants"]
    s1s = fig["step1_detail"]["shortcuts"]
    s2r = fig["step2_detail"]["rails"]
    s2v = fig["step2_detail"]["variants"]
    s2s = fig["step2_detail"]["shortcuts"]
    s3r = fig["step3_detail"]["rails"]
    s3v = fig["step3_detail"]["variants"]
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
            "real-time AML monitoring rule under Board Risk Committee Minute CP-RC-FY28-04, rejecting Keep "
            "Current and Rule A and avoiding the heavier operational friction of Rule C and an emergency "
            "platform throttle. "
            f"Total projected FY2027/28 unmitigated illicit outflows equal {tot['Rule B']:.2f} AUD M under "
            f"Rule B (headroom +{hr['Rule B']:.2f} AUD M below the AUD 50.00 million safeguarding ceiling; "
            f"Qualifies), versus {tot['Keep Current']:.2f} AUD M under Keep Current (headroom "
            f"{hr['Keep Current']:.2f} AUD M; Breaches), {tot['Rule A']:.2f} AUD M under Rule A (headroom "
            f"{hr['Rule A']:.2f} AUD M; Breaches), and {tot['Rule C']:.2f} AUD M under Rule C (headroom "
            f"+{hr['Rule C']:.2f} AUD M; Qualifies at higher disruption). "
            f"Projected FY2027/28 persistent mule-wallet illicit outflows reach {g1['Rule A']:.2f} AUD M under "
            f"Rule A, {g1['Rule B']:.2f} AUD M under Rule B, {g1['Keep Current']:.2f} AUD M under Keep Current, "
            f"and {g1['Rule C']:.2f} AUD M under Rule C. "
            f"Projected FY2027/28 compromised-endpoint scam outflows equal {g2['Rule B']:.2f} AUD M under "
            f"Rule B versus {g2['Keep Current']:.2f} AUD M under Keep Current, {g2['Rule A']:.2f} AUD M under "
            f"Rule A, and {g2['Rule C']:.2f} AUD M under Rule C. "
            f"Projected FY2027/28 disputed instant-transfer ATO and APP scam outflows drop to {g3['Rule B']:.2f} "
            f"AUD M under Rule B versus {g3['Keep Current']:.2f} AUD M under Keep Current, {g3['Rule A']:.2f} "
            f"AUD M under Rule A, and {g3['Rule C']:.2f} AUD M under Rule C."
        ),
        "",
        "## Supplementary Questions",
        "",
        f"### {WD.GOLDEN_FILES['csv']}",
        (
            "Four-row compliance option table ordered by ascending operational disruption carrying each option's "
            "projected FY2027/28 persistent mule-wallet outflows, compromised-endpoint scam outflows, disputed "
            "ATO and APP scam outflows, total projected outflows against the AUD 50.00 million ceiling, "
            "headroom, and qualifying status."
        ),
        "",
        "1. Projected FY2027/28 persistent mule-wallet illicit outflows (AUD millions) by candidate rule:",
        f"a. Keep Current: {g1['Keep Current']:.2f} AUD M (admissible band {b1['Keep Current'][0]:.2f} to {b1['Keep Current'][1]:.2f} AUD M)",
        f"b. Rule A: {g1['Rule A']:.2f} AUD M (admissible band {b1['Rule A'][0]:.2f} to {b1['Rule A'][1]:.2f} AUD M)",
        f"c. Rule B: {g1['Rule B']:.2f} AUD M (admissible band {b1['Rule B'][0]:.2f} to {b1['Rule B'][1]:.2f} AUD M)",
        f"d. Rule C: {g1['Rule C']:.2f} AUD M (admissible band {b1['Rule C'][0]:.2f} to {b1['Rule C'][1]:.2f} AUD M)",
        "",
        "2. Projected FY2027/28 compromised-endpoint scam outflows (AUD millions) by candidate rule:",
        f"a. Keep Current: {g2['Keep Current']:.2f} AUD M (admissible band {b2['Keep Current'][0]:.2f} to {b2['Keep Current'][1]:.2f} AUD M)",
        f"b. Rule A: {g2['Rule A']:.2f} AUD M (admissible band {b2['Rule A'][0]:.2f} to {b2['Rule A'][1]:.2f} AUD M)",
        f"c. Rule B: {g2['Rule B']:.2f} AUD M (admissible band {b2['Rule B'][0]:.2f} to {b2['Rule B'][1]:.2f} AUD M)",
        f"d. Rule C: {g2['Rule C']:.2f} AUD M (admissible band {b2['Rule C'][0]:.2f} to {b2['Rule C'][1]:.2f} AUD M)",
        "",
        "3. Projected FY2027/28 disputed instant-transfer ATO and APP scam outflows (AUD millions) by candidate rule:",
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
            "Seven-slide Board Risk Committee decision deck opening with the Rule B recommendation and option "
            "comparison on Slide 1, independent exposure derivations on Slides 2 to 4, archive diagnostics and "
            "64-variant sensitivity on Slide 5, shortcut audit on Slide 6, and FY2027/28 cutover controls on Slide 7."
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
            f"on outbound_remit), Voronoi half-intervals ({s1r['qr_merchant']['pi1_voronoi_pct']:.2f}% vs "
            f"{s1r['outbound_remit']['pi1_voronoi_pct']:.2f}%), forward-fill LOCF ({s1r['qr_merchant']['pi1_locf_pct']:.2f}% "
            f"vs {s1r['outbound_remit']['pi1_locf_pct']:.2f}%), and non-informative CTMC "
            f"({s1r['qr_merchant']['pi1_ctmc_pct']:.2f}% vs {s1r['outbound_remit']['pi1_ctmc_pct']:.2f}%) all "
            f"assume state-independent review arrivals (implying a 0.0000 contrast against observed {fal['F1_obs']:.4f})."
        ),
        (
            "3. Fit the exact four-parameter 2-state continuous-time Markov-Modulated Poisson Process (MMPP) "
            "maximum likelihood model per rail using initial-review, interior inter-review, right-censored tail, "
            "and zero-review wallet terms over the 3-year closed window, recovering continuous mule occupancy "
            f"pi1 = q01/(q01 + q10) and arrival ratios nu1/nu0: payid_p2p {s1r['payid_p2p']['pi1_mmpp_pct']:.2f}% "
            f"(ratio {s1r['payid_p2p']['nu_ratio']:.2f}), qr_merchant {s1r['qr_merchant']['pi1_mmpp_pct']:.2f}% "
            f"(ratio {s1r['qr_merchant']['nu_ratio']:.2f}), outbound_remit {s1r['outbound_remit']['pi1_mmpp_pct']:.2f}% "
            f"(ratio {s1r['outbound_remit']['nu_ratio']:.2f}), and gig_payout {s1r['gig_payout']['pi1_mmpp_pct']:.2f}% "
            f"(ratio {s1r['gig_payout']['nu_ratio']:.2f}), reproducing the 90-day arrival contrast at {fal['F1_gold']:.4f}. "
            f"Multiply each rail's pi1 by projected FY2027/28 active wallets in {WD.FILES['forecast_xlsx']} "
            "(rail_wallet_forecast) and mean verified annualised mule outflow, then apply each option's rail "
            f"velocity cap reductions from {WD.FILES['rule_json']} per CP-RC-FY28-04 Section 3.1. By contrast, "
            f"Voronoi half-intervals drop Rule A to {s1s['voronoi_locf']['Rule A']:.2f} AUD M and inflate Rule B "
            f"to {s1s['voronoi_locf']['Rule B']:.2f} AUD M (non-informative CTMC gives "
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
        "### Independent step 2: Projected FY2027/28 compromised-endpoint scam outflows by candidate rule",
        (
            f"1. Deduplicate {WD.FILES['ep_audits_csv']} on audit_id ({ctrl['audits_duplicates_removed']} "
            f"duplicates removed, retaining {ctrl['audits_unique_rows']:,} unique periodic forensic audits) and "
            f"deduplicate {WD.FILES['ep_claims_csv']} on claim_week_id ({ctrl['claims_duplicates_removed']:,} "
            f"duplicates removed, retaining {ctrl['claims_unique_rows']:,} unique weekly ledgers across all "
            f"{ctrl['active_endpoints_total']} active commercial endpoints and {ctrl['weeks_per_endpoint']} "
            "consecutive clearing weeks), parsing mixed Australian DD/MM/YYYY and ISO-8601 audit week dates."
        ),
        (
            "2. Join each endpoint's periodic audit weeks to its continuous 156-week total_unauth_claims_aud "
            "series and infer each endpoint's constant inter-audit cycle length L_e and elapsed-week index "
            "tau = (week_idx - first_audit_week) mod L_e. Although pooled and volume- and billing-dispute-adjusted "
            f"audit-week claim differences look flat or negative on every rail (payid_p2p pooled "
            f"{s2r['payid_p2p']['pooled_u_diff']:.1f} and volume- and billing-dispute-adjusted "
            f"{s2r['payid_p2p']['ols_vol_coef_is_audit']:.1f} AUD/wk; qr_merchant pooled "
            f"{s2r['qr_merchant']['pooled_u_diff']:.1f} and volume- and billing-dispute-adjusted "
            f"+{s2r['qr_merchant']['ols_vol_coef_is_audit']:.1f} AUD/wk) because shorter probation audit cadences "
            "cluster on lower-benign-dispute endpoints, the within-endpoint net-of-calendar-week immediate "
            f"post-audit drop U_(e, t+1) - U_(e, t) averages {fal['F2_obs_drop_aud']:.1f} AUD/wk across "
            f"payid_p2p ({s2r['payid_p2p']['obs_post_audit_drop_aud']:.1f}) and qr_merchant "
            f"({s2r['qr_merchant']['obs_post_audit_drop_aud']:.1f}) while settled_volume_aud "
            f"({s2r['payid_p2p']['placebo_vol_drop_aud']:.1f} and {s2r['qr_merchant']['placebo_vol_drop_aud']:.1f} AUD/wk) "
            f"and billing_disputes_aud ({s2r['payid_p2p']['placebo_bill_disp_drop_aud']:.1f} and "
            f"{s2r['qr_merchant']['placebo_bill_disp_drop_aud']:.1f} AUD/wk) remain flat, proving that audits "
            "inspect endpoints at their pre-remediation cycle peak prior to post-audit remediation resets."
        ),
        (
            "3. Fit exact within-endpoint and calendar-week two-way fixed-effects (TWFE) regressions of "
            "total_unauth_claims_aud on 10 right-closed equal-width normalized cycle-progress bins on [0, 1] "
            "for (tau - 1)/(L_e - 1) relative to audit week tau = 0 per rail, then combine each rail's "
            "equal-weighted endpoint audit-peak mean with its mean cycle-progress offset delta_bar to recover "
            f"continuous weekly compromised-endpoint scam outflow rates (payid_p2p {s2r['payid_p2p']['s_wk_aud']:.1f} "
            f"vs audit peak {s2r['payid_p2p']['s_aud_bar_aud']:.1f} AUD/wk, delta_bar "
            f"{s2r['payid_p2p']['delta_bar_aud']:.1f}; qr_merchant {s2r['qr_merchant']['s_wk_aud']:.1f} vs "
            f"{s2r['qr_merchant']['s_aud_bar_aud']:.1f}, delta_bar {s2r['qr_merchant']['delta_bar_aud']:.1f}; "
            f"outbound_remit {s2r['outbound_remit']['s_wk_aud']:.1f} vs "
            f"{s2r['outbound_remit']['s_aud_bar_aud']:.1f}, delta_bar {s2r['outbound_remit']['delta_bar_aud']:.1f}; "
            f"gig_payout {s2r['gig_payout']['s_wk_aud']:.1f} vs {s2r['gig_payout']['s_aud_bar_aud']:.1f}, "
            f"delta_bar {s2r['gig_payout']['delta_bar_aud']:.1f}), reproducing the immediate post-audit drop "
            f"at {fal['F2_gold_drop_aud']:.1f} AUD/wk. Annualise by 52 weeks across projected FY2027/28 commercial "
            f"endpoints in {WD.FILES['forecast_xlsx']} (endpoint_count_forecast) and apply each option's rail API "
            f"screening reductions from {WD.FILES['rule_json']} per CP-RC-FY28-04 Section 3.2. By contrast, "
            f"audit-trained supervised OLS inflates Rule B to {s2s['rigorous_audit_ols']['Rule B']:.2f} AUD M "
            f"and Keep Current to {s2s['rigorous_audit_ols']['Keep Current']:.2f} AUD M (raw audit means give "
            f"{s2s['direct_audit_mean']['Rule B']:.2f} and {s2s['direct_audit_mean']['Keep Current']:.2f} AUD M; "
            f"audit-ratio scaling gives {s2s['audit_ratio_scale']['Rule B']:.2f} AUD M), all implying a 0.0 AUD/wk "
            f"post-audit drop and ruled out by observed {fal['F2_obs_drop_aud']:.1f} AUD/wk."
        ),
        (
            f"4. Result: Projected FY2027/28 compromised-endpoint scam outflows are Keep Current "
            f"{g2['Keep Current']:.2f} AUD M (band {b2['Keep Current'][0]:.2f} to {b2['Keep Current'][1]:.2f}), "
            f"Rule A {g2['Rule A']:.2f} AUD M ({b2['Rule A'][0]:.2f} to {b2['Rule A'][1]:.2f}), "
            f"Rule B {g2['Rule B']:.2f} AUD M ({b2['Rule B'][0]:.2f} to {b2['Rule B'][1]:.2f}), and "
            f"Rule C {g2['Rule C']:.2f} AUD M ({b2['Rule C'][0]:.2f} to {b2['Rule C'][1]:.2f})."
        ),
        "",
        "### Independent step 3: Projected FY2027/28 disputed instant-transfer ATO and APP scam outflows by candidate rule",
        (
            f"1. Deduplicate {WD.FILES['disputes_csv']} on claim_id ({ctrl['disputes_duplicates_removed']} "
            f"duplicates removed, retaining {ctrl['disputes_unique_rows']:,} unique confirmed disputed transfers) "
            f"and deduplicate {WD.FILES['auth_posture_csv']} on posture_id ({ctrl['posture_duplicates_removed']} "
            f"duplicates removed, retaining {ctrl['posture_unique_rows']:,} unique quarterly posture rows across "
            f"{ctrl['active_accounts_total']:,} clearing accounts and {ctrl['quarters_per_account']} quarters), "
            "parsing mixed Australian DD/MM/YYYY and ISO-8601 claim dates and aggregating confirmed AUD losses "
            "onto the balanced account-quarter panel."
        ),
        (
            "2. Audit claimant-reported intake labels against quarterly authentication exposure before assigning "
            "ATO versus APP scam controls: although claimant_reported_type tags 83.7% to 86.4% of disputed AUD "
            "as UNAUTHORISED_ATO on every rail and raw account-quarter-level correlation corr(x, y) between "
            "legacy_sms_session_share and disputed AUD is negative on all four rails (payid_p2p "
            f"{s3r['payid_p2p']['raw_corr_x_y']:.4f}, qr_merchant {s3r['qr_merchant']['raw_corr_x_y']:.4f}, "
            f"outbound_remit {s3r['outbound_remit']['raw_corr_x_y']:.4f}, gig_payout "
            f"{s3r['gig_payout']['raw_corr_x_y']:.4f}) because higher-turnover accounts adopt hardware passkeys "
            "faster, normalizing by quarterly_npp_outflow_aud exposes massive UNAUTHORISED_ATO claim persistence "
            "among zero-SMS hardware-passkey account-quarters (x = 0.0000): the turnover-normalized reported-ATO "
            "claim rate at x = 0 equals "
            f"{fal['F3_obs_ratio']:.4f} of the high-SMS (x > 0.5) rate averaged across payid_p2p "
            f"({s3r['payid_p2p']['zero_sms_rep_ato_bps']:.2f} vs {s3r['payid_p2p']['high_sms_rep_ato_bps']:.2f} bps) "
            f"and qr_merchant ({s3r['qr_merchant']['zero_sms_rep_ato_bps']:.2f} vs "
            f"{s3r['qr_merchant']['high_sms_rep_ato_bps']:.2f} bps), refuting literal intake tags (0.0000 ratio)."
        ),
        (
            "3. Fit the per-rail turnover-weighted additive-intensity Poisson MLE E[y_iq] = V_iq * (lam_scam + "
            "beta_ato * x_iq) over total confirmed disputed losses y_iq to separate exposure-invariant APP scam "
            "intensity lam_scam from legacy-SMS-dependent credential ATO slope beta_ato (payid_p2p "
            f"{s3r['payid_p2p']['lam_scam_bps']:.2f} / {s3r['payid_p2p']['beta_ato_bps']:.2f} bps; qr_merchant "
            f"{s3r['qr_merchant']['lam_scam_bps']:.2f} / {s3r['qr_merchant']['beta_ato_bps']:.2f} bps; "
            f"outbound_remit {s3r['outbound_remit']['lam_scam_bps']:.2f} / {s3r['outbound_remit']['beta_ato_bps']:.2f} "
            f"bps; gig_payout {s3r['gig_payout']['lam_scam_bps']:.2f} / {s3r['gig_payout']['beta_ato_bps']:.2f} bps), "
            f"reproducing the zero-SMS persistence ratio at {fal['F3_gold_ratio']:.4f}. Annualise over 3.0 years and "
            f"scale by rail dispute growth multipliers in {WD.FILES['forecast_xlsx']} (dispute_volume_growth) to "
            f"obtain FY2027/28 ATO / APP scam baselines (payid_p2p {s3r['payid_p2p']['est_ato_fy28_aud_m']:.2f} / "
            f"{s3r['payid_p2p']['est_scam_fy28_aud_m']:.2f} AUD M, qr_merchant "
            f"{s3r['qr_merchant']['est_ato_fy28_aud_m']:.2f} / {s3r['qr_merchant']['est_scam_fy28_aud_m']:.2f} AUD M, "
            f"outbound_remit {s3r['outbound_remit']['est_ato_fy28_aud_m']:.2f} / "
            f"{s3r['outbound_remit']['est_scam_fy28_aud_m']:.2f} AUD M, gig_payout "
            f"{s3r['gig_payout']['est_ato_fy28_aud_m']:.2f} / {s3r['gig_payout']['est_scam_fy28_aud_m']:.2f} AUD M), "
            f"then apply rail-specific ato_control_eff and app_scam_control_eff from {WD.FILES['rule_json']} per "
            "CP-RC-FY28-04 Section 3.3. By contrast, 2-year FY2025/26 to FY2026/27 recent intake-tag averages "
            f"scaled by FY2027/28 growth drop Keep Current to {s3s['rigorous_intake_trend']['Keep Current']:.2f} AUD M "
            f"and lift Rule B to {s3s['rigorous_intake_trend']['Rule B']:.2f} AUD M (3-year raw intake tags give "
            f"{s3s['direct_intake_tags']['Keep Current']:.2f} and {s3s['direct_intake_tags']['Rule B']:.2f} AUD M), "
            f"ruled out by observed zero-SMS persistence {fal['F3_obs_ratio']:.4f}."
        ),
        (
            f"4. Result: Projected FY2027/28 disputed instant-transfer ATO and APP scam outflows are Keep Current "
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
            f"Keep Current {tot['Keep Current']:.2f} AUD M (headroom {hr['Keep Current']:.2f} AUD M, breaches ceiling), "
            f"Rule A {tot['Rule A']:.2f} AUD M (headroom {hr['Rule A']:.2f} AUD M, breaches ceiling), "
            f"Rule B {tot['Rule B']:.2f} AUD M (headroom +{hr['Rule B']:.2f} AUD M, qualifies), and "
            f"Rule C {tot['Rule C']:.2f} AUD M (headroom +{hr['Rule C']:.2f} AUD M, qualifies at higher disruption). "
            "Selecting the least-disruptive qualifying option under Section 2.2 (disruption ranks 1 through 4: "
            "18,400, 24,800, 33,500, and 46,200 estimated annual alerts) adopts Rule B."
        ),
        (
            "2. Independence across all three steps: dropping Step 1 alone (Voronoi half-intervals) pulls Rule A "
            f"to {rt['S1_dropped']['totals']['Rule A']:.2f} AUD M and pushes Rule B to "
            f"{rt['S1_dropped']['totals']['Rule B']:.2f} AUD M, flipping the call to {rt['S1_dropped']['call']}; "
            f"dropping Step 2 alone (audit-trained OLS) pushes Rule B to "
            f"{rt['S2_dropped']['totals']['Rule B']:.2f} AUD M while Keep Current "
            f"({rt['S2_dropped']['totals']['Keep Current']:.2f} AUD M) and Rule A "
            f"({rt['S2_dropped']['totals']['Rule A']:.2f} AUD M) stay above ceiling, flipping the call to "
            f"{rt['S2_dropped']['call']}; dropping Step 3 alone (2-year FY2025/26 to FY2026/27 recent intake-tag "
            f"averages scaled by FY2027/28 growth) pulls Keep Current to "
            f"{rt['S3_dropped']['totals']['Keep Current']:.2f} AUD M and pushes Rule B to "
            f"{rt['S3_dropped']['totals']['Rule B']:.2f} AUD M, flipping the call to {rt['S3_dropped']['call']}. "
            f"Dropping any pair (S1+S2 -> {rt['S1_S2_dropped']['call']}, S1+S3 -> {rt['S1_S3_dropped']['call']}, "
            f"S2+S3 -> {rt['S2_S3_dropped']['call']}) or all three (reflex -> {rt['reflex']['call']} at "
            f"{rt['reflex']['totals']['Rule A']:.2f} AUD M vs Rule B at {rt['reflex']['totals']['Rule B']:.2f} AUD M) "
            "misses Rule B, and fixing any single step alone from the reflex route still misses Rule B."
        ),
        (
            f"3. Margins, bootstrap precision, and archive checks: nearest clearance to AUD 50.00 million is "
            f"{rob['nearest_clearance_aud_m']:.2f} AUD M on Rule B ({tot['Rule B']:.2f} vs 50.00 AUD M), equal to "
            f"{rob['margin_to_spread_ratio']:.2f} times the maximum 64-variant spread ({rob['max_variant_spread_3dp']:.3f} "
            f"AUD M). All {rob['variants_matching_call']} of {rob['variants_total']} Cartesian estimator combinations "
            f"and all {rob['forcing_perturbations_holding']} of {rob['forcing_perturbations_total']} +/-20% layer "
            "forcing perturbations adopt Rule B (Rule B perturbation range "
            f"{rob['rule_b_pert_min']:.2f} to {rob['rule_b_pert_max']:.2f} AUD M). Running B = {rob['bootstrap_reps']} "
            "cluster-bootstrap replicates over active endpoints (Layer 2) and clearing accounts (Layer 3) sorted by ID "
            f"per rail while holding Layer 1 at its exact MLE at fixed random seed BOOTSTRAP_SEED = {rob['bootstrap_seed']} "
            f"yields L2+L3 SE = {rob['bootstrap_se_by_rule']['Rule B']:.3f} AUD M on Rule B "
            f"({rob['bootstrap_se_clearance_by_rule']['Rule B']:.1f} SE below AUD 50.00 million; Keep Current SE = "
            f"{rob['bootstrap_se_by_rule']['Keep Current']:.3f} AUD M, "
            f"{rob['bootstrap_se_clearance_by_rule']['Keep Current']:.1f} SE above ceiling; Rule A SE = "
            f"{rob['bootstrap_se_by_rule']['Rule A']:.3f} AUD M, {rob['bootstrap_se_clearance_by_rule']['Rule A']:.1f} "
            "SE above ceiling). Composite native-unit archive diagnostic error across F1, F2, and F3 (Euclidean norm "
            f"with scales ({cs[0]:.3f}, {cs[1]:.1f}, {cs[2]:.2f})) is {fal['composite_golden']:.2f} against "
            f"{fal['composite_S1']:.2f} (S1 Voronoi/CTMC, {fal['ratio_S1']:.1f} times), {fal['composite_S2']:.2f} "
            f"(S2 audit-OLS, {fal['ratio_S2']:.1f} times), {fal['composite_S3']:.2f} (S3 intake tags, {fal['ratio_S3']:.1f} times), "
            f"and {fal['composite_reflex']:.2f} (combined reflex, {fal['ratio_reflex']:.1f} times)."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Conditional-on-first-review MMPP MLE (interior plus right-censored tail) on Step 1 gives Keep Current "
            f"{s1v['mmpp_cond_tail']['Keep Current']:.2f}, Rule A {s1v['mmpp_cond_tail']['Rule A']:.2f}, Rule B "
            f"{s1v['mmpp_cond_tail']['Rule B']:.2f}, and Rule C {s1v['mmpp_cond_tail']['Rule C']:.2f} AUD M, "
            "landing inside Step 1 bands and keeping Rule B."
        ),
        (
            f"2. Seven-day rounded grid MMPP MLE (rounding review timestamps from 1 July 2024 UTC to the nearest "
            f"{s1g['step_days']}-day multiple floored at {s1g['min_first_days']:.1f} days, flooring consecutive "
            f"same-wallet intervals at {s1g['min_dt_days']:.2f} days, and capping final review times "
            f"{s1g['tail_cap_days']:.1f} days before the 3-year window end) or 2-year FY2025/26 to FY2026/27 MMPP MLE "
            f"on Step 1 gives Rule A {s1v['mmpp_grid_7d']['Rule A']:.2f} / {s1v['mmpp_2yr']['Rule A']:.2f} AUD M and "
            f"Rule B {s1v['mmpp_grid_7d']['Rule B']:.2f} / {s1v['mmpp_2yr']['Rule B']:.2f} AUD M, both inside Step 1 "
            "bands and keeping Rule B."
        ),
        (
            f"3. Quadratic cycle-progress TWFE on Step 2 gives Keep Current {s2v['twfe_poly2']['Keep Current']:.2f}, "
            f"Rule A {s2v['twfe_poly2']['Rule A']:.2f}, Rule B {s2v['twfe_poly2']['Rule B']:.2f}, and Rule C "
            f"{s2v['twfe_poly2']['Rule C']:.2f} AUD M, landing inside Step 2 bands and keeping Rule B."
        ),
        (
            f"4. Audit-remainder benign TWFE U - (B_hat_e + gamma_hat_t) (Rule B {s2v['anchor_benign_twfe']['Rule B']:.2f} "
            f"AUD M), 2-year FY2025/26 to FY2026/27 TWFE (Rule B {s2v['twfe_2yr']['Rule B']:.2f} AUD M), or "
            f"post-first-audit-only TWFE dropping pre-first-audit weeks (Rule B "
            f"{s2v['twfe_post_first_audit']['Rule B']:.2f} AUD M) on Step 2 all land inside Step 2 bands and keep Rule B."
        ),
        (
            f"5. Turnover-weighted rate WLS (Keep Current {s3v['wls_rate']['Keep Current']:.2f}, Rule B "
            f"{s3v['wls_rate']['Rule B']:.2f} AUD M), 10-bin exposure-decile WLS (Keep Current "
            f"{s3v['decile_bins']['Keep Current']:.2f}, Rule B {s3v['decile_bins']['Rule B']:.2f} AUD M), "
            f"2-year FY2025/26 to FY2026/27 Poisson MLE (Keep Current {s3v['mle_2yr']['Keep Current']:.2f}, Rule B "
            f"{s3v['mle_2yr']['Rule B']:.2f} AUD M), or within-account FE WLS (Keep Current "
            f"{s3v['acct_fe_wls']['Keep Current']:.2f}, Rule B {s3v['acct_fe_wls']['Rule B']:.2f} AUD M, total Rule B "
            f"{fig['step3_detail']['acct_fe_wls_tot_b']:.2f} AUD M) on Step 3 all land inside Step 3 bands and keep Rule B."
        ),
        (
            f"6. All {rob['variants_matching_call']} of {rob['variants_total']} Cartesian combinations across the "
            "four Step 1, four Step 2, and four Step 3 estimators above land inside every graded band and file the "
            f"identical Rule B decision (maximum 64-variant spread {rob['max_variant_spread_3dp']:.3f} AUD M vs "
            f"{rob['nearest_clearance_aud_m']:.2f} AUD M clearance)."
        ),
        "",
        "Tempting wrong approaches:",
        (
            "1. Standard single-file shortcuts (Voronoi half-intervals, forward-fill LOCF, or non-informative CTMC "
            "on pKYC wallet reviews; pre-remediation audit-week means, audit-trained supervised OLS, or audit-ratio "
            "scaling on endpoint security audits; and literal 3-year or 2-year recent FY2025/26 to FY2026/27 "
            "claimant_reported_type averages on disputed transfers): combined reflex places Keep Current at "
            f"{rt['reflex']['totals']['Keep Current']:.2f}, Rule A at {rt['reflex']['totals']['Rule A']:.2f}, and "
            f"Rule B at {rt['reflex']['totals']['Rule B']:.2f} AUD M, recommending {rt['reflex']['call']} (rigorous "
            f"CTMC + audit-ratio + 2-year recent intake-tag variant puts Rule A at "
            f"{rt['rigorous']['totals']['Rule A']:.2f} and Rule B at {rt['rigorous']['totals']['Rule B']:.2f} AUD M, "
            f"also calling {rt['rigorous']['call']}); individually, Voronoi alone calls {rt['S1_dropped']['call']} "
            f"({rt['S1_dropped']['totals']['Rule A']:.2f} AUD M), audit-OLS alone calls {rt['S2_dropped']['call']} "
            f"(Rule B at {rt['S2_dropped']['totals']['Rule B']:.2f} AUD M), and 2-year recent intake tags alone call "
            f"{rt['S3_dropped']['call']} ({rt['S3_dropped']['totals']['Keep Current']:.2f} AUD M). Every one is "
            "ruled out by CP-RC-FY28-04 Sections 2.3 and 3.1 to 4.1 and observable archive data checks F1 "
            f"({fal['F1_obs']:.4f} vs 0.0000), F2 ({fal['F2_obs_drop_aud']:.1f} vs 0.0 AUD/wk), and F3 "
            f"({fal['F3_obs_ratio']:.4f} vs 0.0000)."
        ),
        (
            "2. Direct face-value aggregates or single-step partial adjustments (raw review shares + raw audit means "
            f"+ 3-year raw intake tags place Rule A at {rt['direct']['totals']['Rule A']:.2f} and Rule B at "
            f"{rt['direct']['totals']['Rule B']:.2f} AUD M, calling {rt['direct']['call']}; empirical inverse-gap "
            f"weighting on Step 1 puts Rule A at {rt['ofs_S1']['totals']['Rule A']:.2f} AUD M calling "
            f"{rt['ofs_S1']['call']}; raw pooled non-audit minus audit difference on Step 2 pushes Rule B to "
            f"{rt['ofs_S2']['totals']['Rule B']:.2f} AUD M calling {rt['ofs_S2']['call']}; and strict x > 0 "
            f"legacy-SMS cutoff on Step 3 drops Keep Current to {rt['ofs_S3']['totals']['Keep Current']:.2f} AUD M "
            f"calling {rt['ofs_S3']['call']}): all are ruled out by CP-RC-FY28-04 Sections 3.1 to 4.1 (continuous "
            "active occupancy, continuous all-weeks endpoint rates, and rail-level ATO versus APP scam decomposition) "
            "and observable closed-archive checks F1, F2, and F3."
        ),
        "",
    ]

    text = "\n".join(lines)
    assert "\u2014" not in text, "Em dash detected in submission.md!"
    out_path = os.path.join(WD.TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Wrote {out_path} ({len(text):,} chars)")
    return out_path


if __name__ == "__main__":
    write_submission()
