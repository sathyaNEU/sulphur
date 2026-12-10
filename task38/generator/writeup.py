#!/usr/bin/env python3
"""task38/generator/writeup.py: Emit task38/submission.md directly from generator/figures.json
in exact 2026-12-07 paste order (Tags, Final Recommendation, Supplementary Questions,
Step-by-Step with Independent step 1..3 + Combine, Alternative Answers / Paths with up to 6
valid routes and 2 tempting wrong approaches). Zero markdown tables, zero em dashes, zero
Combine figures in Final Recommendation, zero cross-step references inside steps.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import world as WD  # noqa: E402

HUBS = WD.HUBS
GF = WD.GOLDEN_FILES


def _fmt_band(b):
    return f"{b[0]:.2f} to {b[1]:.2f}"


def build_submission(fig):
    top3 = fig["call_top3_ordered"]
    other4 = [r["hub_code"] for r in fig["hub_table"][3:]]
    g1 = fig["step1_all_bps"]
    g2 = fig["step2_all_bps"]
    g3 = fig["step3_all_bps"]
    tot = fig["total_all_bps"]
    b1 = fig["step1_bands"]
    b2 = fig["step2_bands"]
    b3 = fig["step3_bands"]
    p1 = fig["step1_params"]
    p2 = fig["step2_params"]
    bal = fig["step2_balance"]
    p3 = fig["step3_params"]
    r1 = fig["r1_controls"]
    fal = fig["r5_falsification"]
    hc = fig["hurried_channels"]
    rt = fig["routes_totals"]
    v1 = fig["variants_step1"]
    v2 = fig["variants_step2"]
    v3 = fig["variants_step3"]
    ab = fig["sf_ablations"]

    lines = [
        "## Tags",
        "",
        "Domain: Banking, Credit & Financial Risk (`banking-credit-financial-risk`)",
        "Subdomain / Task type: Fraud & AML Detection (`fraud-aml-detection`)",
        "Analysis type: Anomaly Detection & Diagnostics (`anomaly-detection`)",
        "",
        "## Final Recommendation",
        "",
        (
            f"Schedule {top3[0]}, {top3[1]}, and {top3[2]} for Group Internal Audit's three mandatory 2027 onsite AML "
            f"and payment-fraud examinations for the 1 January 2027 cutover under KPR-AML-2027, and leave {other4[0]}, {other4[1]}, "
            f"{other4[2]}, and {other4[3]} on routine monitoring. "
            f"Projected 2027 cross-border structuring leakage places ESB-VST highest at {g1['ESB-VST']:.2f} bps "
            f"(with AAR-OST at {g1['AAR-OST']:.2f} bps and ODE-FYN at {g1['ODE-FYN']:.2f} bps). "
            f"Projected 2027 post-sunset APP/BEC push-payment fraud loss places AAR-OST highest at {g2['AAR-OST']:.2f} bps "
            f"(with CPH-MTR at {g2['CPH-MTR']:.2f} bps and ODE-FYN at {g2['ODE-FYN']:.2f} bps). "
            f"Projected 2027 perpetual-KYC active mule-wallet illicit flow places ODE-FYN highest at {g3['ODE-FYN']:.2f} bps "
            f"(with ESB-VST at {g3['ESB-VST']:.2f} bps and KOL-SYD at {g3['KOL-SYD']:.2f} bps)."
        ),
        "",
        "## Supplementary Questions",
        "",
        f"### {GF['csv']}",
        "Seven-row hub triage table carrying each hub's 2027 cleared volume, three independent channel rates (bps), total projected exposure (bps), rank, and examination designation.",
        "",
        "1. Projected 2027 cross-border structuring leakage rate (bps of 2027 cleared DKK volume) by hub:",
        f"a. ESB-VST: {g1['ESB-VST']:.2f} bps (admissible band {_fmt_band(b1['ESB-VST'])} bps)",
        f"b. ROS-SJL: {g1['ROS-SJL']:.2f} bps (admissible band {_fmt_band(b1['ROS-SJL'])} bps)",
        f"c. KOL-SYD: {g1['KOL-SYD']:.2f} bps (admissible band {_fmt_band(b1['KOL-SYD'])} bps)",
        f"d. AAR-OST: {g1['AAR-OST']:.2f} bps (admissible band {_fmt_band(b1['AAR-OST'])} bps)",
        f"e. ODE-FYN: {g1['ODE-FYN']:.2f} bps (admissible band {_fmt_band(b1['ODE-FYN'])} bps)",
        f"f. CPH-MTR: {g1['CPH-MTR']:.2f} bps (admissible band {_fmt_band(b1['CPH-MTR'])} bps)",
        f"g. AAL-NRD: {g1['AAL-NRD']:.2f} bps (admissible band {_fmt_band(b1['AAL-NRD'])} bps)",
        "",
        "2. Projected 2027 post-sunset APP/BEC push-payment fraud loss rate (bps of 2027 cleared DKK volume) after the bilateral clawback pilot ends on 31 December 2026:",
        f"a. AAR-OST: {g2['AAR-OST']:.2f} bps (admissible band {_fmt_band(b2['AAR-OST'])} bps)",
        f"b. CPH-MTR: {g2['CPH-MTR']:.2f} bps (admissible band {_fmt_band(b2['CPH-MTR'])} bps)",
        f"c. KOL-SYD: {g2['KOL-SYD']:.2f} bps (admissible band {_fmt_band(b2['KOL-SYD'])} bps)",
        f"d. ROS-SJL: {g2['ROS-SJL']:.2f} bps (admissible band {_fmt_band(b2['ROS-SJL'])} bps)",
        f"e. ODE-FYN: {g2['ODE-FYN']:.2f} bps (admissible band {_fmt_band(b2['ODE-FYN'])} bps)",
        f"f. AAL-NRD: {g2['AAL-NRD']:.2f} bps (admissible band {_fmt_band(b2['AAL-NRD'])} bps)",
        f"g. ESB-VST: {g2['ESB-VST']:.2f} bps (admissible band {_fmt_band(b2['ESB-VST'])} bps)",
        "",
        "3. Projected 2027 perpetual-KYC active mule-wallet illicit flow rate (bps of 2027 cleared DKK volume) by hub:",
        f"a. ODE-FYN: {g3['ODE-FYN']:.2f} bps (admissible band {_fmt_band(b3['ODE-FYN'])} bps)",
        f"b. ESB-VST: {g3['ESB-VST']:.2f} bps (admissible band {_fmt_band(b3['ESB-VST'])} bps)",
        f"c. KOL-SYD: {g3['KOL-SYD']:.2f} bps (admissible band {_fmt_band(b3['KOL-SYD'])} bps)",
        f"d. CPH-MTR: {g3['CPH-MTR']:.2f} bps (admissible band {_fmt_band(b3['CPH-MTR'])} bps)",
        f"e. AAR-OST: {g3['AAR-OST']:.2f} bps (admissible band {_fmt_band(b3['AAR-OST'])} bps)",
        f"f. ROS-SJL: {g3['ROS-SJL']:.2f} bps (admissible band {_fmt_band(b3['ROS-SJL'])} bps)",
        f"g. AAL-NRD: {g3['AAL-NRD']:.2f} bps (admissible band {_fmt_band(b3['AAL-NRD'])} bps)",
        "",
        f"### {GF['xlsx']}",
        "Multi-sheet audit calculation workbook placing the three-hub examination slate on Executive_Summary with live links to channel schedules, falsification checks, 64-variant sensitivity, and rival route audits.",
        "",
        f"### {GF['pptx']}",
        "Six-slide cutover review briefing deck presenting the Top-3 examination call and stacked seven-hub channel breakdown on Slide 1, channel diagnostics on Slides 2 to 4, robustness on Slide 5, and examination schedule controls on Slide 6.",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: 2027 cross-border structuring leakage rate by hub",
        (
            f"1. Map pre-2025 legacy regional hub codes using hub_code_crosswalk in clearing_hub_crosswalk_and_2027_plan.xlsx, "
            f"parse mixed Danish and ISO dates, deduplicate tm_structuring_alerts_2024_2026.csv and "
            f"fiu_correspondent_inquiries_2024_2026.csv on episode_ref, filter to CONFIRMED_AML_STRUCTURING per KPR-AML-2027 "
            f"Section 3.1, reconcile the 2026-12-18 companion shard clearing_drop_b5_20261218.csv (+{r1['b5_added_conf']} "
            f"confirmed alerts skipped by the 5-minute dwell guard in clearing_etl_ingest_pipeline.py), and exclude "
            f"out-of-scope drops b7 and b8 per Section 1.3. Conformed totals are {r1['tm_confirmed_unique']:,} TM confirmed "
            f"alerts, {r1['fiu_confirmed_unique']:,} FIU confirmed inquiries, and {r1['overlap_confirmed']:,} overlapping episodes."
        ),
        (
            f"2. Join daily structuring counts across all 1,096 days (2024-01-01 to 2026-12-31) to "
            f"clearing_ops_calendar_2024_2026.csv, tagging the 12 quarterly 15-day STATUTORY_CLOSE_FREEZE blocks (180 freeze "
            f"days and 916 normal days). On ESB-VST, raw daily TM alert volume stays nearly flat between normal and freeze "
            f"blocks ({p1['esb_tm_norm_day']:.3f} vs {p1['esb_tm_freeze_day']:.3f} alerts/day), whereas cross-channel overlap "
            f"m11/nA collapses from {fal['F1_rival_pool']:.4f} pooled to {fal['F1_obs']:.4f} inside freeze blocks (falsification check F1)."
        ),
        (
            f"3. Fit system-wide dual-channel capture probabilities by operational regime via conditional-independence MLE "
            f"(normal days pA = {p1['pA_norm']:.4f}, pB = {p1['pB_norm']:.4f}; freeze blocks pA = {p1['pA_freeze']:.4f}, "
            f"pB = {p1['pB_freeze']:.4f}), recover each hub's normal and freeze daily episode rates, and project onto the "
            f"APPROVED_2027 schedule in ops_schedule_2027 (275 normal days and 90 bi-monthly freeze days), multiplied by each "
            f"hub's mean confirmed chain DKK value and divided by APPROVED_2027 cleared DKK volume. A hurried hub-stratified "
            f"Chapman fit pooling freeze and normal days drops ESB-VST to {hc['s1_pooled_chapman']['ESB-VST']:.2f} bps (and "
            f"raw observed counts annualized give {hc['s1_direct']['ESB-VST']:.2f} bps), both ruled out by F1 freeze-block "
            f"overlap collapse ({fal['F1_obs']:.4f} observed vs {fal['F1_rival_pool']:.4f} pooled) and the 2027 90-day freeze schedule."
        ),
        (
            f"4. Result: Projected 2027 cross-border structuring leakage rates are ESB-VST {g1['ESB-VST']:.2f} bps "
            f"(band {_fmt_band(b1['ESB-VST'])}), ROS-SJL {g1['ROS-SJL']:.2f} bps ({_fmt_band(b1['ROS-SJL'])}), "
            f"KOL-SYD {g1['KOL-SYD']:.2f} bps ({_fmt_band(b1['KOL-SYD'])}), AAR-OST {g1['AAR-OST']:.2f} bps "
            f"({_fmt_band(b1['AAR-OST'])}), ODE-FYN {g1['ODE-FYN']:.2f} bps ({_fmt_band(b1['ODE-FYN'])}), "
            f"CPH-MTR {g1['CPH-MTR']:.2f} bps ({_fmt_band(b1['CPH-MTR'])}), and AAL-NRD {g1['AAL-NRD']:.2f} bps "
            f"({_fmt_band(b1['AAL-NRD'])})."
        ),
        "",
        "### Independent step 2: 2027 post-sunset APP/BEC push-payment fraud loss rate by hub",
        (
            f"1. Map legacy pre-2025 hub codes in app_dispute_cases_2023_2026.csv via hub_code_crosswalk and deduplicate on "
            f"case_id to recover all {r1['app_unique_rows']:,} unique matured instant-rail disputes across 2023 to 2026. "
            f"Under the expiring Temporary Bilateral Clawback Pilot (ending 31 December 2026 per KPR-AML-2027 Section 3.2), "
            f"{bal['aar_clawback_share']*100:.1f}% of AAR-OST disputes and {bal['cph_clawback_share']*100:.1f}% of CPH-MTR "
            f"disputes exited early via PILOT_BILATERAL_CLAWBACK."
        ),
        (
            f"2. Audit duration heterogeneity across non-clawback resolutions: although clawback and standard rows are "
            f"balanced in calendar year and DKK ticket size (AAR-OST mean {bal['aar_clawback_mean_dkk_m']:.4f} vs "
            f"{bal['aar_nonclawback_mean_dkk_m']:.4f} DKK M), conditional fraud share rises sharply at long durations in "
            f"AAR-OST while falling sharply at long durations in CPH-MTR, yielding an observed late (>35 business days) minus "
            f"early (<=15 business days) contrast of +{fal['F2_obs']:.4f} between AAR-OST and CPH-MTR (falsification check F2)."
        ),
        (
            f"3. Treat PILOT_BILATERAL_CLAWBACK exits as right-censoring for the two remaining adjudications, fit hub-specific "
            f"cause-specific Weibull hazards by maximum likelihood (e.g., AAR-OST kF = {p2['AAR-OST']['kF']:.3f}, etaF = "
            f"{p2['AAR-OST']['etaF']:.2f}, kC = {p2['AAR-OST']['kC']:.3f}, etaC = {p2['AAR-OST']['etaC']:.2f}; CPH-MTR "
            f"kF = {p2['CPH-MTR']['kF']:.3f}, etaF = {p2['CPH-MTR']['etaF']:.2f}, kC = {p2['CPH-MTR']['kC']:.3f}, etaC = "
            f"{p2['CPH-MTR']['etaC']:.2f}), and numerically integrate the post-sunset fraud incidence over the 120-business-day "
            f"horizon with the clawback hazard set to zero. Multiply each hub's post-sunset fraud probability by APPROVED_2027 "
            f"planned disputes and hub mean confirmed fraud ticket DKK, divided by APPROVED_2027 cleared DKK volume. A hurried "
            f"analyst who deletes clawback rows obtains AAR-OST {hc['s2_naive_delete']['AAR-OST']:.2f} bps and CPH-MTR "
            f"{hc['s2_naive_delete']['CPH-MTR']:.2f} bps (and raw fraud share over all disputes gives AAR-OST "
            f"{hc['s2_direct']['AAR-OST']:.2f} bps), ruled out by F2 (+{fal['F2_obs']:.4f} observed vs 0.0000 under deletion)."
        ),
        (
            f"4. Result: Projected 2027 post-sunset APP/BEC push-payment fraud loss rates are AAR-OST {g2['AAR-OST']:.2f} bps "
            f"(band {_fmt_band(b2['AAR-OST'])}), CPH-MTR {g2['CPH-MTR']:.2f} bps ({_fmt_band(b2['CPH-MTR'])}), "
            f"KOL-SYD {g2['KOL-SYD']:.2f} bps ({_fmt_band(b2['KOL-SYD'])}), ROS-SJL {g2['ROS-SJL']:.2f} bps "
            f"({_fmt_band(b2['ROS-SJL'])}), ODE-FYN {g2['ODE-FYN']:.2f} bps ({_fmt_band(b2['ODE-FYN'])}), "
            f"AAL-NRD {g2['AAL-NRD']:.2f} bps ({_fmt_band(b2['AAL-NRD'])}), and ESB-VST {g2['ESB-VST']:.2f} bps "
            f"({_fmt_band(b2['ESB-VST'])})."
        ),
        "",
        "### Independent step 3: 2027 perpetual-KYC active mule-wallet illicit flow rate by hub",
        (
            f"1. Reconcile pkyc_monitored_wallet_roster_2024_2026.csv (retaining ACTIVE_2024_2026 accounts per KPR-AML-2027 "
            f"Section 3.3 for {r1['pkyc_active_wallets']:,} continuously monitored commercial wallets) with deduplicated "
            f"event-triggered reviews in pkyc_wallet_reviews_2024_2026.csv ({r1['pkyc_unique_reviews']:,} unique reviews, "
            f"legacy pre-2025 hub codes mapped via hub_code_crosswalk) and order each wallet's review timestamps across "
            f"2024-01-01 to 2026-12-31."
        ),
        (
            f"2. Test review-arrival state dependence using the truncation-free 90-day next-review probability contrast "
            f"(for reviews at least 90 days before 31 December 2026): KOL-SYD minus ODE-FYN yields +{fal['F3_obs']:.4f} "
            f"(falsification check F3), showing that ILLICIT_MULE wallets trigger far fewer touchpoints in ODE-FYN "
            f"(sleeper mules) and far more touchpoints in KOL-SYD (noisy mules)."
        ),
        (
            f"3. Fit a 4-parameter 2-state continuous-time Markov-Modulated Poisson Process (MMPP) by exact matrix-exponential "
            f"maximum likelihood per hub (including initial-interval, consecutive-review, right-censored tail, and zero-review "
            f"wallet likelihood terms; deterministic optimization invariant to starting values across repeated random "
            f"initializations). Fitted ODE-FYN parameters are q01 = {p3['ODE-FYN']['q01']:.3f}, q10 = {p3['ODE-FYN']['q10']:.3f}, "
            f"nu0 = {p3['ODE-FYN']['nu0']:.3f}, nu1 = {p3['ODE-FYN']['nu1']:.3f} (occupancy pi1 = {p3['ODE-FYN']['pi1']:.4f}); "
            f"KOL-SYD gives nu0 = {p3['KOL-SYD']['nu0']:.3f}, nu1 = {p3['KOL-SYD']['nu1']:.3f} (pi1 = {p3['KOL-SYD']['pi1']:.4f}). "
            f"Multiply APPROVED_2027 planned active wallets by pi1 and hub mean verified annualized illicit flow DKK, divided by "
            f"APPROVED_2027 cleared DKK volume. A hurried non-informative CTMC or midpoint LOCF model yields ODE-FYN "
            f"{hc['s3_ctmc_noninformative']['ODE-FYN']:.2f} / {hc['s3_midpoint_locf']['ODE-FYN']:.2f} bps and KOL-SYD "
            f"{hc['s3_ctmc_noninformative']['KOL-SYD']:.2f} / {hc['s3_midpoint_locf']['KOL-SYD']:.2f} bps (raw review share "
            f"gives ODE-FYN {hc['s3_direct']['ODE-FYN']:.2f} bps and KOL-SYD {hc['s3_direct']['KOL-SYD']:.2f} bps), ruled out "
            f"by F3 (+{fal['F3_obs']:.4f} observed vs 0.0000 under state-independent reviews)."
        ),
        (
            f"4. Result: Projected 2027 perpetual-KYC active mule-wallet illicit flow rates are ODE-FYN {g3['ODE-FYN']:.2f} bps "
            f"(band {_fmt_band(b3['ODE-FYN'])}), ESB-VST {g3['ESB-VST']:.2f} bps ({_fmt_band(b3['ESB-VST'])}), "
            f"KOL-SYD {g3['KOL-SYD']:.2f} bps ({_fmt_band(b3['KOL-SYD'])}), CPH-MTR {g3['CPH-MTR']:.2f} bps "
            f"({_fmt_band(b3['CPH-MTR'])}), AAR-OST {g3['AAR-OST']:.2f} bps ({_fmt_band(b3['AAR-OST'])}), "
            f"ROS-SJL {g3['ROS-SJL']:.2f} bps ({_fmt_band(b3['ROS-SJL'])}), and AAL-NRD {g3['AAL-NRD']:.2f} bps "
            f"({_fmt_band(b3['AAL-NRD'])})."
        ),
        "",
        "### Combine",
        (
            f"1. Sum each hub's three disjoint channel rates (Ch1 + Ch2 + Ch3) under KPR-AML-2027 Section 2.1: "
            f"ODE-FYN {tot['ODE-FYN']:.2f} bps (#1), AAR-OST {tot['AAR-OST']:.2f} bps (#2), ESB-VST {tot['ESB-VST']:.2f} bps (#3), "
            f"ROS-SJL {tot['ROS-SJL']:.2f} bps (#4), KOL-SYD {tot['KOL-SYD']:.2f} bps (#5), CPH-MTR {tot['CPH-MTR']:.2f} bps (#6), "
            f"and AAL-NRD {tot['AAL-NRD']:.2f} bps (#7). Under the three-hub statutory capacity cap, schedule "
            f"{top3[0]}, {top3[1]}, and {top3[2]} for mandatory onsite examinations."
        ),
        (
            f"2. Independence across steps: dropping Step 1 alone (pooled Chapman) drops ESB-VST to "
            f"{rt['S1_dropped']['totals']['ESB-VST']:.2f} bps and flips the call to {', '.join(rt['S1_dropped']['top3_ordered'])}; "
            f"dropping Step 2 alone (clawback deletion) drops AAR-OST to {rt['S2_dropped']['totals']['AAR-OST']:.2f} bps and lifts "
            f"CPH-MTR to {rt['S2_dropped']['totals']['CPH-MTR']:.2f} bps, flipping the call to {', '.join(rt['S2_dropped']['top3_ordered'])}; "
            f"dropping Step 3 alone (non-informative CTMC) drops ODE-FYN to {rt['S3_dropped']['totals']['ODE-FYN']:.2f} bps and lifts "
            f"KOL-SYD to {rt['S3_dropped']['totals']['KOL-SYD']:.2f} bps, flipping the call to {', '.join(rt['S3_dropped']['top3_ordered'])}. "
            f"Dropping any two steps or all three (reflex route: {', '.join(rt['reflex']['top3_ordered'])}) flips the call completely."
        ),
        (
            f"3. Margin and forcing: the thinnest boundary (#3 ESB-VST {tot['ESB-VST']:.2f} bps vs #4 ROS-SJL {tot['ROS-SJL']:.2f} bps) "
            f"is {fig['margin_34_bps']:.2f} bps, which is {fig['margin_to_spread_ratio']:.2f}x the maximum single-hub deviation "
            f"from golden across all 64 variants ({fig['max_variant_spread_bps']:.2f} bps on {fig['max_dev_hub']}) and "
            f"{fig['margin_to_full_spread_ratio']:.2f}x the maximum full min-to-max hub spread "
            f"({fig['max_full_spread_bps']:.2f} bps on {fig['max_full_spread_hub']}). Defining normalized composite native "
            f"falsification RMSE as sqrt((e1/{fal['f1_scale']:.2f})^2 + (e2/{fal['f2_scale']:.2f})^2 + (e3/{fal['f3_scale']:.2f})^2) "
            f"over prediction errors e1, e2, e3 on F1 ({fal['F1_obs']:.4f} observed vs {fal['F1_gold']:.4f} golden), F2 "
            f"(+{fal['F2_obs']:.4f} vs +{fal['F2_gold']:.4f}), and F3 (+{fal['F3_obs']:.4f} vs +{fal['F3_gold']:.4f}) gives "
            f"{fal['composite_rmse_gold']:.2f} for the golden model against {fal['composite_rmse_pool']:.2f} (pooled Chapman), "
            f"{fal['composite_rmse_del']:.2f} (clawback deletion), {fal['composite_rmse_ctmc']:.2f} (non-informative CTMC), and "
            f"{fal['composite_rmse_reflex']:.2f} (all three shortcuts). Omitting optimization-day ETL shard b5 changes every hub "
            f"by at most {ab['no_b5']['max_tot_diff_bps_3dp']:.3f} bps unrounded ({ab['no_b5']['max_tot_diff_bps_2dp']:.2f} bps "
            f"rounded to two decimals) and keeps the exact Top-3 call."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Unpooled hub-by-regime Chapman capture-recapture on Step 1 (retaining Steps 2 and 3): "
            f"ESB-VST Ch1 {v1['v1_hub_chapman']['ESB-VST']:.2f} bps, AAR-OST {v1['v1_hub_chapman']['AAR-OST']:.2f} bps, "
            f"ODE-FYN {v1['v1_hub_chapman']['ODE-FYN']:.2f} bps; keeps exact Top-3 call ODE-FYN, AAR-OST, ESB-VST."
        ),
        (
            f"2. Recent 2025-2026 two-year system-regime capture-recapture MLE on Step 1: "
            f"ESB-VST Ch1 {v1['v1_sys_2yr']['ESB-VST']:.2f} bps, AAR-OST {v1['v1_sys_2yr']['AAR-OST']:.2f} bps, "
            f"ODE-FYN {v1['v1_sys_2yr']['ODE-FYN']:.2f} bps; keeps exact Top-3 call ODE-FYN, AAR-OST, ESB-VST."
        ),
        (
            f"3. Non-parametric cause-specific competing-risk integration on Step 2: daily Nelson-Aalen with risk-set truncation "
            f"at Y >= 5 and normalized CIF F_F / (F_F + F_C) gives AAR-OST Ch2 {v2['v2_na_1d']['AAR-OST']:.2f} bps, CPH-MTR "
            f"{v2['v2_na_1d']['CPH-MTR']:.2f} bps, ODE-FYN {v2['v2_na_1d']['ODE-FYN']:.2f} bps; exact continuous-time untruncated "
            f"Aalen-Johansen gives AAR-OST {fig['variants_step2_extra']['aj_exact']['AAR-OST']:.2f} bps, CPH-MTR "
            f"{fig['variants_step2_extra']['aj_exact']['CPH-MTR']:.2f} bps, ODE-FYN "
            f"{fig['variants_step2_extra']['aj_exact']['ODE-FYN']:.2f} bps; both keep exact Top-3 call ODE-FYN, AAR-OST, ESB-VST."
        ),
        (
            f"4. Alternative parametric or piecewise-exponential cause-specific hazards on Step 2 (8-knot quantile "
            f"piecewise-exponential, Gamma or Log-logistic cause-specific MLE, 2024-2026 3-year Weibull, DKK-weighted hazards, "
            f"or unconditional 120d CIF): conditional piecewise-exponential gives AAR-OST {v2['v2_pw_8']['AAR-OST']:.2f} bps, "
            f"CPH-MTR {v2['v2_pw_8']['CPH-MTR']:.2f} bps, ODE-FYN {v2['v2_pw_8']['ODE-FYN']:.2f} bps (Gamma MLE gives AAR-OST "
            f"{fig['variants_step2_extra']['gamma']['AAR-OST']:.2f} bps and ODE-FYN "
            f"{fig['variants_step2_extra']['gamma']['ODE-FYN']:.2f} bps; Log-logistic MLE gives AAL-NRD "
            f"{fig['variants_step2_extra']['loglogistic']['AAL-NRD']:.2f} bps and ESB-VST "
            f"{fig['variants_step2_extra']['loglogistic']['ESB-VST']:.2f} bps; DKK-weighted Weibull gives AAR-OST "
            f"{ab['dkk_weighted']['aar_ch2']:.2f} bps); all keep exact Top-3 call ODE-FYN, AAR-OST, ESB-VST."
        ),
        (
            f"5. Conditional-on-first-review MMPP MLE (or discrete 7-day-grid MMPP rounding timestamps to nearest 7-day multiple "
            f"with a {fig['grid_7d_gap_floor_wk']:.2f}-week floor on same-week gaps) on Step 3: conditional MMPP gives ODE-FYN Ch3 "
            f"{v3['v3_mmpp_cond']['ODE-FYN']:.2f} bps, KOL-SYD {v3['v3_mmpp_cond']['KOL-SYD']:.2f} bps, ESB-VST "
            f"{v3['v3_mmpp_cond']['ESB-VST']:.2f} bps (7-day grid gives ODE-FYN {v3['v3_mmpp_7d']['ODE-FYN']:.2f} bps); "
            f"keeps exact Top-3 call ODE-FYN, AAR-OST, ESB-VST."
        ),
        (
            f"6. Recent 2025-2026 two-year MMPP MLE on Step 3 (and all 64 Cartesian combinations of four variants per step): "
            f"2025-2026 MMPP gives ODE-FYN Ch3 {v3['v3_mmpp_2yr']['ODE-FYN']:.2f} bps, KOL-SYD "
            f"{v3['v3_mmpp_2yr']['KOL-SYD']:.2f} bps, ESB-VST {v3['v3_mmpp_2yr']['ESB-VST']:.2f} bps; all 64 combinations "
            f"hold exact Top-3 call ODE-FYN, AAR-OST, ESB-VST with minimum #3-#4 margin {fig['cartesian_64_summary']['min_margin_34']:.2f} bps."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"1. Rigorous standard archive shortcuts (hub-stratified Chapman pooling freeze and normal days on Step 1, deleting "
            f"PILOT_BILATERAL_CLAWBACK rows after checking year and DKK balance on Step 2, and midpoint LOCF or non-informative "
            f"CTMC exp(Q*dt) on Step 3): files CPH-MTR ({rt['rigorous']['totals']['CPH-MTR']:.2f} bps), KOL-SYD "
            f"({rt['rigorous']['totals']['KOL-SYD']:.2f} bps), and ROS-SJL ({rt['rigorous']['totals']['ROS-SJL']:.2f} bps), "
            f"missing all three true examination hubs (ODE-FYN {rt['rigorous']['totals']['ODE-FYN']:.2f}, AAR-OST "
            f"{rt['rigorous']['totals']['AAR-OST']:.2f}, ESB-VST {rt['rigorous']['totals']['ESB-VST']:.2f} bps). Ruled out by "
            f"three native observable data checks: F1 freeze-block overlap collapse (observed {fal['F1_obs']:.4f} vs pooled "
            f"{fal['F1_rival_pool']:.4f}) alongside 2027's expanded 90-day freeze schedule in ops_schedule_2027, F2 late-minus-early "
            f"conditional fraud contrast (+{fal['F2_obs']:.4f} vs 0.0000 under deletion) alongside KPR-AML-2027 Section 3.2 "
            f"ending bilateral clawbacks on 31 December 2026, and F3 truncation-free 90-day next-review arrival contrast "
            f"(+{fal['F3_obs']:.4f} vs 0.0000 under state-independent reviews)."
        ),
        (
            f"2. Direct raw archive rates (annualized deduplicated structuring episodes, raw confirmed APP fraud over all "
            f"disputes, and raw pKYC review-row ILLICIT_MULE share): files KOL-SYD ({rt['direct']['totals']['KOL-SYD']:.2f} bps), "
            f"ROS-SJL ({rt['direct']['totals']['ROS-SJL']:.2f} bps), and CPH-MTR ({rt['direct']['totals']['CPH-MTR']:.2f} bps), "
            f"leaving ESB-VST ({rt['direct']['totals']['ESB-VST']:.2f}), ODE-FYN ({rt['direct']['totals']['ODE-FYN']:.2f}), and "
            f"AAR-OST ({rt['direct']['totals']['AAR-OST']:.2f} bps) outside the Top 3. Ruled out by the prompt and KPR-AML-2027 "
            f"Section 4.1 ('estimates as accurate as the historical clearing record supports'), Section 3.1 (unobserved dual-channel "
            f"leakage), Section 3.2 (bilateral clawback pilot sunset on 31 December 2026), and Section 3.3 (continuous active "
            f"time share rather than event-triggered review counts), confirmed by F1, F2, and F3."
        ),
        "",
    ]
    return "\n".join(lines)


def main():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        fig = json.load(fh)
    text = build_submission(fig)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md"
    out_path = os.path.join(TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"Wrote {out_path} ({len(text):,} chars)")


if __name__ == "__main__":
    main()
