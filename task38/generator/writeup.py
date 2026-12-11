#!/usr/bin/env python3
"""task38/generator/writeup.py: Emit task38/submission.md directly from generator/figures.json
in exact 2026-12-07 paste order (Tags, Final Recommendation, Supplementary Questions,
Step-by-Step with Independent step 1..3 + Combine, Alternative Answers / Paths with up to 6
valid routes and 2 tempting wrong approaches). Zero markdown tables, zero em dashes, zero
Combine figures in Final Recommendation, zero cross-step references inside steps.
"""
import json
import os
import re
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


def _norm_ws(s):
    return re.sub(r"\s+", " ", s.replace("\u2019", "'").replace("\u2018", "'")).strip()


def _parse_run1_rates(run1_text):
    """Extract Response 1's reported Ch1, Ch2, Ch3, and Total bps per hub directly from runs/run1.md."""
    rates = {}
    pat = re.compile(
        r"(AAL-NRD|AAR-OST|CPH-MTR|ESB-VST|KOL-SYD|ODE-FYN|ROS-SJL)[^\t\n]*\t"
        r"([0-9]+\.[0-9]+)\t([0-9]+\.[0-9]+)\t([0-9]+\.[0-9]+)\t([0-9]+\.[0-9]+)"
    )
    for m in pat.finditer(run1_text):
        rates[m.group(1)] = {
            "ch1": float(m.group(2)),
            "ch2": float(m.group(3)),
            "ch3": float(m.group(4)),
            "tot": float(m.group(5)),
        }
    assert set(rates.keys()) == set(HUBS), f"Missing hubs in runs/run1.md table: {set(HUBS) - set(rates.keys())}"
    return rates


def build_stump_block(fig, task_dir):
    """Emit ## How is each model stumped? directly from runs/run1.md + figures.json with verbatim quote assertions."""
    run1_path = os.path.join(task_dir, "runs", "run1.md")
    if not os.path.exists(run1_path):
        return []
    raw_run1 = open(run1_path, "r", encoding="utf-8").read()
    norm_run1 = _norm_ws(raw_run1)
    r1_rates = _parse_run1_rates(raw_run1)

    quotes = {
        "call": "Place the three mandatory 2027 onsite AML and fraud examinations at CPH-MTR, KOL-SYD and ROS-SJL.",
        "ch1_overlap": "overlap 8,436 (all confirmed; hub, date and chain DKK verified identical row-by-row), union 65,683 records",
        "ch1_pop": "Final confirmed structuring population 20,671 (TM 16,228; FIU-only 4,443)",
        "ch1_method": "for each hub and regime, summed confirmed-episode chain DKK divided by historical regime days gives exposure/day, multiplied by 2027 regime days, then divided by approved volume x 10,000.",
        "ch1_rates": "ESB-VST rises from 2.643013 episodes/day non-freeze to 4.211111 in freezes (Ch1 17.034047 bps on 44 DKKbn), while ROS-SJL falls from 4.803493 to 1.422222 (Ch1 16.673582 bps on 48 DKKbn)",
        "ch2_signal": "Timing is outcome-informative in opposite directions: fraud resolves slower at AAL/AAR/ESB/ODE and faster at CPH/KOL/ROS.",
        "ch2_aipw": "Primary prevalence is AIPW: N^-1 sum_i [m(t_i) + A_i/(1 - s(t_i)) * (Y_i - m(t_i))], A = adjudicated.",
        "ch2_auc": "Selection AUC is modest (0.528-0.587), consistent with pilot being only mildly timing-selective, which is why AIPW barely moves outcome estimates but still corrects the direction-specific naive bias.",
        "ch3_reject": "CTMC/observation-time inference for Ch3: considered because review gaps are state-dependent, but its stationary/observation assumptions are not what \u00a73.3 specifies and snapshot fits were unstable/inconsistent; rejected in favour of transparent observed-interval time weighting with boundary sensitivities.",
        "ch3_ffill": "state held forward from each review timestamp until the next; first review back-extended to 1 Jan 2024 and last to 1 Jan 2027 (1,096-day panel).",
    }
    for key, q in quotes.items():
        assert _norm_ws(q) in norm_run1, f"Verbatim quote '{key}' not found in {run1_path}: {q}"

    g1, g2, g3 = fig["step1_all_bps"], fig["step2_all_bps"], fig["step3_all_bps"]
    b1, b2, b3 = fig["step1_bands"], fig["step2_bands"], fig["step3_bands"]
    p1 = fig["step1_params"]
    bal = fig["step2_balance"]
    p3 = fig["step3_params"]
    r1 = fig["r1_controls"]
    fal = fig["r5_falsification"]
    hc = fig["hurried_channels"]

    tm_only = r1["tm_confirmed_unique"] - r1["overlap_confirmed"]
    fiu_only = r1["fiu_confirmed_unique"] - r1["overlap_confirmed"]
    p_union_freeze = 1.0 - (1.0 - p1["pA_freeze"]) * (1.0 - p1["pB_freeze"])
    missed_freeze_pct = (1.0 - p_union_freeze) * 100.0

    return [
        "## How is each model stumped?",
        "",
        "### Independent step 1: 2027 cross-border structuring leakage rate by hub",
        "",
        (
            f"**Where it fails:** Response 1 missed Independent step 1 completely (0 of 7 hubs inside their admissible bands), "
            f"filing ESB-VST at {r1_rates['ESB-VST']['ch1']:.2f} bps (golden {g1['ESB-VST']:.2f} bps, admissible band {_fmt_band(b1['ESB-VST'])} bps), "
            f"AAR-OST at {r1_rates['AAR-OST']['ch1']:.2f} bps (golden {g1['AAR-OST']:.2f} bps, band {_fmt_band(b1['AAR-OST'])} bps), "
            f"ODE-FYN at {r1_rates['ODE-FYN']['ch1']:.2f} bps (golden {g1['ODE-FYN']:.2f} bps, band {_fmt_band(b1['ODE-FYN'])} bps), "
            f"and ROS-SJL at {r1_rates['ROS-SJL']['ch1']:.2f} bps (golden {g1['ROS-SJL']:.2f} bps, band {_fmt_band(b1['ROS-SJL'])} bps). "
            f"After reconciling the exact dual-channel archive (\"{quotes['ch1_overlap']}\" and \"{quotes['ch1_pop']}\") and separating "
            f"normal from freeze days, Response 1 projected the raw observed union without estimating unobserved episodes missed by both "
            f"channels: \"{quotes['ch1_method']}\" It even reported that \"{quotes['ch1_rates']}\" without checking why observed counts "
            f"dropped roughly 70 percent on ROS-SJL during statutory freezes."
        ),
        "",
        (
            f"**Why it's fair:** KPR-AML-2027 Section 3.1 defines Channel 1 as all confirmed cross-border structuring episodes occurring "
            f"across 2027 observed across two post-clearing channels (TM alerts and FIU Section 26 inquiries), and Section 4.1 requires "
            f"estimates as accurate as the closed 2023 to 2026 archives support. Comparing tm_structuring_alerts_2024_2026.csv (plus "
            f"recovered shard clearing_drop_b5_20261218.csv) against fiu_correspondent_inquiries_2024_2026.csv joined to "
            f"clearing_ops_calendar_2024_2026.csv reveals incomplete capture in both lists ({tm_only:,} TM-only and {fiu_only:,} FIU-only "
            f"episodes) and a nearly 4x system-wide collapse in cross-channel overlap m11/nA across all seven hubs during the 180 "
            f"statutory close-freeze days ({p1['pB_norm']:.4f} normal vs {p1['pB_freeze']:.4f} freeze), while "
            f"clearing_hub_crosswalk_and_2027_plan.xlsx expands 2027 freeze windows from 60 to 90 days."
        ),
        "",
        (
            f"**Why it takes reasoning:** Simply joining the freeze calendar and stratifying observed union counts (Response 1's approach) "
            f"misses {missed_freeze_pct:.1f} percent of freeze-block episodes (ESB-VST {r1_rates['ESB-VST']['ch1']:.2f} bps), standard "
            f"pooled hub-stratified Chapman capture-recapture gives ESB-VST {hc['s1_pooled_chapman']['ESB-VST']:.2f} bps and is refuted "
            f"by the freeze-block overlap collapse ({fal['F1_obs']:.4f} observed vs {fal['F1_rival_pool']:.4f} pooled), and dropping freeze "
            f"days to prorate normal rates gives ESB-VST {hc['s1_drop_freeze_ofs']['ESB-VST']:.2f} bps. Reaching the answer requires fitting "
            f"regime-stratified dual-channel capture-recapture probabilities (normal pA {p1['pA_norm']:.4f}, pB {p1['pB_norm']:.4f}; freeze "
            f"pA {p1['pA_freeze']:.4f}, pB {p1['pB_freeze']:.4f}), recovering each hub's true normal and freeze episode intensities, and "
            f"projecting onto 2027's 275 normal and 90 freeze days."
        ),
        "",
        "### Independent step 2: 2027 post-sunset APP/BEC push-payment fraud loss rate by hub",
        "",
        (
            f"**Where it fails:** Response 1 missed Independent step 2 completely (0 of 7 hubs inside their admissible bands), "
            f"filing AAR-OST at {r1_rates['AAR-OST']['ch2']:.2f} bps (golden {g2['AAR-OST']:.2f} bps, admissible band {_fmt_band(b2['AAR-OST'])} bps), "
            f"CPH-MTR at {r1_rates['CPH-MTR']['ch2']:.2f} bps (golden {g2['CPH-MTR']:.2f} bps, band {_fmt_band(b2['CPH-MTR'])} bps), and "
            f"ODE-FYN at {r1_rates['ODE-FYN']['ch2']:.2f} bps (golden {g2['ODE-FYN']:.2f} bps, band {_fmt_band(b2['ODE-FYN'])} bps). "
            f"Response 1 explicitly detected the opposite-signed duration signal (\"{quotes['ch2_signal']}\"), but applied a cross-sectional "
            f"missing-data adjustment conditioning on observed exit duration t: \"{quotes['ch2_aipw']}\" It then relied on a self-confirming "
            f"check (\"{quotes['ch2_auc']}\"), which moved AAR-OST prevalence only from 0.2564 to 0.2722 and pushed CPH-MTR in the wrong "
            f"direction from 0.6782 up to 0.6938."
        ),
        "",
        (
            f"**Why it's fair:** KPR-AML-2027 Section 3.2 specifies that the expiring Temporary Bilateral Clawback Pilot reversed transfers "
            f"on settlement-window timing prior to full forensic fraud adjudication and terminates permanently on 31 December 2026 so every "
            f"2027 dispute proceeds to commercial clearing or confirmed fraud within 120 business days. Across all seven hubs in "
            f"app_dispute_cases_2023_2026.csv ({r1['app_unique_rows']:,} matured disputes; {bal['aar_clawback_share']*100:.1f} percent "
            f"clawback share in AAR-OST and {bal['cph_clawback_share']*100:.1f} percent in CPH-MTR), adjudicated fraud shares diverge "
            f"sharply in opposite directions with duration, producing an observable late-minus-early contrast of +{fal['F2_obs']:.4f}."
        ),
        "",
        (
            f"**Why it takes reasoning:** Deleting clawback rows yields AAR-OST {hc['s2_naive_delete']['AAR-OST']:.2f} bps and CPH-MTR "
            f"{hc['s2_naive_delete']['CPH-MTR']:.2f} bps (refuted by the +{fal['F2_obs']:.4f} duration contrast vs 0.0000 under deletion), "
            f"a 50/50 clawback split gives {hc['s2_ofs_5050']['AAR-OST']:.2f} and {hc['s2_ofs_5050']['CPH-MTR']:.2f} bps, and conditioning "
            f"AIPW on observed exit time t (Response 1's repair) commits the right-censoring fallacy by plugging an early bilateral recall "
            f"time T_B into P(fraud | T* = t) instead of recognizing that counterfactual post-sunset adjudication occurs strictly after recall "
            f"(T* > T_B). Solving Step 2 requires treating PILOT_BILATERAL_CLAWBACK as right-censoring, estimating hub-specific non-proportional "
            f"cause-specific hazards (Weibull, Gamma, Log-logistic, piecewise-exponential, or Nelson-Aalen/Aalen-Johansen), and integrating "
            f"fraud incidence over 120 business days with the clawback hazard set to zero."
        ),
        "",
        "### Independent step 3: 2027 perpetual-KYC active mule-wallet illicit flow rate by hub",
        "",
        (
            f"**Where it fails:** Response 1 missed Independent step 3 completely (0 of 7 hubs inside their admissible bands), "
            f"filing ODE-FYN at {r1_rates['ODE-FYN']['ch3']:.2f} bps (golden {g3['ODE-FYN']:.2f} bps, admissible band {_fmt_band(b3['ODE-FYN'])} bps), "
            f"KOL-SYD at {r1_rates['KOL-SYD']['ch3']:.2f} bps (golden {g3['KOL-SYD']:.2f} bps, band {_fmt_band(b3['KOL-SYD'])} bps), and "
            f"ESB-VST at {r1_rates['ESB-VST']['ch3']:.2f} bps (golden {g3['ESB-VST']:.2f} bps, band {_fmt_band(b3['ESB-VST'])} bps). "
            f"Although Response 1 detected state-dependent review gaps, it explicitly dismissed continuous-time observation-process modeling "
            f"(\"{quotes['ch3_reject']}\") and fell back to deterministic full-window forward-fill LOCF (\"{quotes['ch3_ffill']}\"), "
            f"understating ODE-FYN occupancy (0.116342 vs golden {p3['ODE-FYN']['pi1']:.4f}) and overstating KOL-SYD occupancy "
            f"(0.218091 vs golden {p3['KOL-SYD']['pi1']:.4f})."
        ),
        "",
        (
            f"**Why it's fair:** KPR-AML-2027 Section 3.3 defines Channel 3 using each hub's continuous active time share in the "
            f"ILLICIT_MULE state across the 2024 to 2026 ACTIVE_2024_2026 panel (pkyc_monitored_wallet_roster_2024_2026.csv, "
            f"{r1['pkyc_active_wallets']:,} active wallets) rather than review-row counts or forward-fill intervals. Joining the roster to "
            f"pkyc_wallet_reviews_2024_2026.csv ({r1['pkyc_unique_reviews']:,} unique reviews) shows strong state-dependent review arrival "
            f"heterogeneity across all seven hubs, with a truncation-free 90-day next-review probability contrast of +{fal['F3_obs']:.4f} "
            f"between KOL-SYD (noisy mules reviewed {p3['KOL-SYD']['nu1_over_nu0']:.2f}x faster) and ODE-FYN (sleeper mules reviewed "
            f"at {p3['ODE-FYN']['nu1_over_nu0']:.2f}x the clean-wallet rate), alongside a sharp divergence in unreviewed active wallets."
        ),
        "",
        (
            f"**Why it takes reasoning:** Moving from raw review shares (ODE-FYN {hc['s3_direct']['ODE-FYN']:.2f} bps, KOL-SYD "
            f"{hc['s3_direct']['KOL-SYD']:.2f} bps) to deterministic forward-fill LOCF (Response 1: {r1_rates['ODE-FYN']['ch3']:.2f} and "
            f"{r1_rates['KOL-SYD']['ch3']:.2f} bps), midpoint LOCF ({hc['s3_midpoint_locf']['ODE-FYN']:.2f} and "
            f"{hc['s3_midpoint_locf']['KOL-SYD']:.2f} bps), empirical inverse-gap weighting ({hc['s3_ofs_inv_gap']['ODE-FYN']:.2f} and "
            f"{hc['s3_ofs_inv_gap']['KOL-SYD']:.2f} bps), or a non-informative CTMC exp(Q * dt) "
            f"({hc['s3_ctmc_noninformative']['ODE-FYN']:.2f} and {hc['s3_ctmc_noninformative']['KOL-SYD']:.2f} bps) all fail the "
            f"+{fal['F3_obs']:.4f} arrival-rate contrast because they ignore unobserved transitions between state-dependent reviews. "
            f"Recovering true continuous active time share requires fitting a 4-parameter 2-state continuous-time Markov-Modulated Poisson "
            f"Process (MMPP) by exact matrix-exponential maximum likelihood per hub (including initial-interval, consecutive-review, "
            f"censored-tail, and zero-review wallet terms, which converges deterministically across random starts) to separate transition "
            f"rates (q01, q10) from state-dependent review intensities (nu0, nu1)."
        ),
        "",
        (
            f"**Steps made and independence:** Response 1 made 0 of 3 independent hard steps (reconciling all Layer-1 archive hygiene "
            f"controls, including B5 recovery, B7/B8 exclusion, crosswalk mapping, deduplication, and APPROVED_2027 supersession, while "
            f"filing 0 of 21 hub-channel figures in band and committing \"{quotes['call']}\", missing all three true hubs ODE-FYN, AAR-OST, "
            f"and ESB-VST for analytical reasons rather than any misread or planted defect). Rebuilding Response 1's route confirms all three "
            f"hard steps are strictly independent, individually necessary, and individually insufficient: fixing any single hard step alone "
            f"on Response 1's actual route still misses the Top-3 call (fixing Step 1 alone leaves CPH-MTR, KOL-SYD, ROS-SJL; fixing Step 2 "
            f"alone gives KOL-SYD, AAR-OST, ROS-SJL; fixing Step 3 alone gives CPH-MTR, ROS-SJL, ODE-FYN), and dropping any single hard step "
            f"from the golden onto Response 1's estimator flips the call while leaving the other two steps unchanged."
        ),
        "",
    ]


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

    stump_lines = build_stump_block(fig, TASK_DIR)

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
        *stump_lines,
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
            f"AAR-OST ({rt['direct']['totals']['AAR-OST']:.2f} bps) outside the Top 3. Ruled out by KPR-AML-2027 "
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
