#!/usr/bin/env python3
"""writeup.py: Emits task38/submission.md directly from generator/figures.json (zero hand-typed
figures, zero em dashes, zero 'How is each model stumped?' block since architecture 4 has no
platform response yet, strict steps_block_check.py and figures_check.py compliance).

    python3 task38/generator/writeup.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as C  # noqa: E402
import world as WD  # noqa: E402


def _fmt_band(b):
    return f"{b[0]:.2f} to {b[1]:.2f}"


def build_submission(figs):
    suites = C.SUITES
    ranked = figs["ranked_order"]
    leader = figs["call"]
    runner_up = figs["runner_up"]
    rejects = [m for m in suites if m != leader]

    S = figs["suites"]
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    p1 = s1["params"]
    p2 = s2["params"]
    p3 = s3["params"]
    fal = figs["falsification"]
    hyg = figs["hygiene"]
    cart = figs["cartesian"]
    rts = figs["routes"]

    s1_others = [m for m in suites if m not in ("Suite F", "Suite A", "Suite B", "Suite C")]
    s2_others = [m for m in suites if m not in ("Suite F", "Suite A", "Suite B", "Suite D")]
    s3_others = [m for m in suites if m not in ("Suite F", "Suite A", "Suite B", "Suite E")]

    lines = [
        f"# task38: {WD.ORG} 2028 fraud-control suite selection",
        "",
        "## Tags",
        "",
        "**Domain:** Banking, Credit & Financial Risk (Fraud & AML Detection).",
        "**Task type:** 2028 ten-suite fraud-control configuration selection under Board Risk Mandate LMC-BRM-2028-03. **Analysis type:** Anomaly Detection & Diagnostics.",
        "",
        "## Final Recommendation",
        "",
        (
            f"Adopt {leader} for {WD.ORG} in 2028, rejecting "
            + ", ".join(rejects[:-1])
            + f", and {rejects[-1]}. "
            f"On card-not-present card testing, {leader} prevents CHF {S['Suite F']['stream1_cnp_chf_m']:.2f} M "
            f"in 2028 losses against CHF {S['Suite B']['stream1_cnp_chf_m']:.2f} M for Suite B and "
            f"CHF {S['Suite C']['stream1_cnp_chf_m']:.2f} M for Suite C. "
            f"On instant-wire recall recovery, {leader} recovers CHF {S['Suite F']['stream2_wire_chf_m']:.2f} M "
            f"under desk shift staffing against CHF {S['Suite B']['stream2_wire_chf_m']:.2f} M for Suite B and "
            f"CHF {S['Suite D']['stream2_wire_chf_m']:.2f} M for Suite D. "
            f"On commercial merchant bust-out, {leader} prevents CHF {S['Suite F']['stream3_bustout_chf_m']:.2f} M "
            f"under the 2028 commercial expansion plan against CHF {S['Suite B']['stream3_bustout_chf_m']:.2f} M "
            f"for Suite B and CHF {S['Suite E']['stream3_bustout_chf_m']:.2f} M for Suite E."
        ),
        "",
        "## Supplementary Questions",
        "",
        f"### {WD.GOLDEN_CSV}",
        (
            "Ten ranked rows (Suite A through Suite J) reporting rank, adoption call, projected 2028 "
            "prevented illicit losses across card-not-present card testing, instant-wire recall, merchant "
            "bust-out, total prevented losses, admissible bands, and margin versus the leading suite in CHF millions."
        ),
        "",
        "1. Projected 2028 card-not-present card-testing fraud prevented, CHF millions:",
        f"   a. Suite F: CHF {S['Suite F']['stream1_cnp_chf_m']:.2f} M (band {_fmt_band(S['Suite F']['stream1_band'])}).",
        f"   b. Suite A: CHF {S['Suite A']['stream1_cnp_chf_m']:.2f} M (band {_fmt_band(S['Suite A']['stream1_band'])}).",
        f"   c. Suite B: CHF {S['Suite B']['stream1_cnp_chf_m']:.2f} M (band {_fmt_band(S['Suite B']['stream1_band'])}).",
        f"   d. Suite C: CHF {S['Suite C']['stream1_cnp_chf_m']:.2f} M (band {_fmt_band(S['Suite C']['stream1_band'])}).",
        "2. Projected 2028 instant-wire recall recovery, CHF millions:",
        f"   a. Suite F: CHF {S['Suite F']['stream2_wire_chf_m']:.2f} M (band {_fmt_band(S['Suite F']['stream2_band'])}).",
        f"   b. Suite A: CHF {S['Suite A']['stream2_wire_chf_m']:.2f} M (band {_fmt_band(S['Suite A']['stream2_band'])}).",
        f"   c. Suite B: CHF {S['Suite B']['stream2_wire_chf_m']:.2f} M (band {_fmt_band(S['Suite B']['stream2_band'])}).",
        f"   d. Suite D: CHF {S['Suite D']['stream2_wire_chf_m']:.2f} M (band {_fmt_band(S['Suite D']['stream2_band'])}).",
        "3. Projected 2028 commercial merchant bust-out fraud prevented, CHF millions:",
        f"   a. Suite F: CHF {S['Suite F']['stream3_bustout_chf_m']:.2f} M (band {_fmt_band(S['Suite F']['stream3_band'])}).",
        f"   b. Suite A: CHF {S['Suite A']['stream3_bustout_chf_m']:.2f} M (band {_fmt_band(S['Suite A']['stream3_band'])}).",
        f"   c. Suite B: CHF {S['Suite B']['stream3_bustout_chf_m']:.2f} M (band {_fmt_band(S['Suite B']['stream3_band'])}).",
        f"   d. Suite E: CHF {S['Suite E']['stream3_bustout_chf_m']:.2f} M (band {_fmt_band(S['Suite E']['stream3_band'])}).",
        "",
        f"### {WD.GOLDEN_XLSX}",
        (
            "Opens on the recommended suite and ten-suite ranking linked by formulas to the card-not-present "
            "crossing model, instant-wire queue replay, merchant bust-out churn decomposition, historical "
            "archive calibration checks, 64-variant sensitivity matrix, and mandate scope notes."
        ),
        "",
        "## Step-by-Step",
        "",
        "**Independent step 1: Projected 2028 card-not-present card-testing fraud prevented by candidate suite**",
        (
            f"1. Cleaned `cnp_merchant_monthly_2025_2027.csv` per `limmat_board_risk_mandate_2028.pdf` "
            f"(deduplicating {hyg['cnp_dups_removed']:,} duplicate record IDs and excluding {hyg['cnp_excluded_rows']:,} "
            f"pre-2025 inactive, cancelled, and sandbox rows) to obtain the balanced panel of "
            f"{hyg['cnp_active_rows']:,} active merchant-months ({hyg['cnp_active_merchants']} merchants across "
            "twelve Swiss vertical-tiers over 36 months) and joined quarterly market 3DS2 benchmarks from "
            "`swiss_scheme_quarterly_telemetry.csv`."
        ),
        (
            f"2. Smooth within-merchant fits on raw 3DS2 challenge rates (linear slope {p1['b_lin_bps']:.2f} bps/pp; "
            f"5-knot quadratic B-spline panel R^2 = {p1['r2_panel_spline']:.3f}) credit Suite F only "
            f"CHF {s1['direct']['Suite F']:.2f} M (linear) or CHF {s1['rigorous']['Suite F']:.2f} M (spline) while "
            f"inflating Suite B to CHF {s1['direct']['Suite B']:.2f} M to CHF {s1['rigorous']['Suite B']:.2f} M and "
            f"Suite C to CHF {s1['direct']['Suite C']:.2f} M to CHF {s1['rigorous']['Suite C']:.2f} M. "
            f"Pooled cross-sectional comparisons above versus below market benchmark are sign-inverted "
            f"({p1['raw_cross_diff_bps']:+.2f} bps) by merchant risk selection. Matching historical monthly increases "
            f"of 0.5 to 1.5 percentage points that cross the quarterly benchmark ({fal['f1_n_up_cross']:,} moves) "
            f"against equal-sized non-crossing moves ({fal['f1_n_up_non']:,} moves) shows an observed "
            f"{fal['f1_obs_bps']:.2f} bps drop versus {fal['f1_direct_bps']:.2f} bps (linear) and "
            f"{fal['f1_rigorous_bps']:.2f} bps (spline)."
        ),
        (
            f"3. Fitted balanced merchant-FE plus calendar-month TWFE with below-benchmark slope "
            f"({p1['beta_below_bps']:.2f} bps/pp), above-benchmark slope ({p1['beta_above_bps']:.2f} bps/pp), "
            f"and vertical-specific crossing jumps (reproducing the historical crossing contrast at "
            f"{fal['f1_golden_bps']:.2f} bps), then projected all ten suites from `candidate_fraud_suites_2028.json` "
            "against 2028 gross CNP volumes in `limmat_commercial_outlook_2028.xlsx` and 2028 benchmarks in "
            "`swiss_scheme_quarterly_telemetry.csv`."
        ),
        (
            "4. Result: projected 2028 CNP card-testing fraud prevented, "
            f"Suite F CHF {S['Suite F']['stream1_cnp_chf_m']:.2f} M (band {_fmt_band(S['Suite F']['stream1_band'])}), "
            f"Suite A CHF {S['Suite A']['stream1_cnp_chf_m']:.2f} M (band {_fmt_band(S['Suite A']['stream1_band'])}), "
            f"Suite B CHF {S['Suite B']['stream1_cnp_chf_m']:.2f} M (band {_fmt_band(S['Suite B']['stream1_band'])}), "
            f"Suite C CHF {S['Suite C']['stream1_cnp_chf_m']:.2f} M (band {_fmt_band(S['Suite C']['stream1_band'])}); "
            "remaining suites: "
            + ", ".join(f"{m} CHF {S[m]['stream1_cnp_chf_m']:.2f} M" for m in s1_others)
            + "."
        ),
        "",
        "**Independent step 2: Projected 2028 instant-wire recall recovery by candidate suite**",
        (
            f"1. Cleaned `instant_wire_alerts_2025_2027.csv` ({hyg['wire_alerts_unique']:,} unique alerts after "
            f"removing {hyg['wire_alerts_dups']:,} duplicate gateway retries) and `recall_settlement_log_2025_2027.csv` "
            f"({hyg['recall_unique']:,} unique legacy baseline cases after removing {hyg['recall_dups']:,} retries), "
            f"parsing mixed Swiss and ISO timestamps and confirming {hyg['fifo_violations']} arrival-order FIFO "
            "violations across the entire legacy review archive."
        ),
        (
            f"2. Because hourly desk utilization stays low across every suite (max hourly rho = "
            f"{p2['max_hourly_rho']:.3f}) and individual micro-burst waves remain below single-hour capacity, "
            "zero-wait static rates, hour-of-day Erlang-C queuing, and hourly capacity caps all inflate Suite B "
            f"to CHF {s2['rigorous']['Suite B']:.2f} M, Suite D to CHF {s2['rigorous']['Suite D']:.2f} M, and "
            f"Suite F to CHF {s2['rigorous']['Suite F']:.2f} M. Legacy archive settlement records refute those "
            f"aggregations: observed baseline recall recovery is {fal['f2_obs_pct']:.2f}% versus "
            f"{fal['f2_rigorous_pct']:.2f}% predicted by static rates, Erlang-C, and hourly capacity caps."
        ),
        (
            f"3. Fitted empirical corridor review handling times (means "
            f"{p2['corridor_mean_min'][0]:.2f}, {p2['corridor_mean_min'][1]:.2f}, "
            f"{p2['corridor_mean_min'][2]:.2f}, and {p2['corridor_mean_min'][3]:.2f} minutes) and the three-parameter "
            f"logistic delay-to-recovery curve (R_max = {p2['rmax_hat']:.3f}, D50 = {p2['d50_hat_min']:.2f} minutes, "
            f"kappa = {p2['kappa_hat']:.3f}) on `recall_settlement_log_2025_2027.csv`. Replayed each suite's "
            "triggered alert stream from `candidate_fraud_suites_2028.json` second by second through the 8-slot "
            "non-preemptive FIFO shift roster in `desk_shift_roster_2028.csv` (empirical resampling seed "
            f"{p2['mc_seed']}, 3 draws per suite; reproducing baseline recall at {fal['f2_golden_pct']:.2f}% and "
            f"holding Suite F across 8 consecutive seeds in CHF {s2['mc_suite_f_range'][0]:.2f} M to "
            f"CHF {s2['mc_suite_f_range'][1]:.2f} M), annualized by dividing three-year totals by 3 per mandate."
        ),
        (
            "4. Result: projected 2028 instant-wire recall recovery, "
            f"Suite F CHF {S['Suite F']['stream2_wire_chf_m']:.2f} M (band {_fmt_band(S['Suite F']['stream2_band'])}), "
            f"Suite A CHF {S['Suite A']['stream2_wire_chf_m']:.2f} M (band {_fmt_band(S['Suite A']['stream2_band'])}), "
            f"Suite B CHF {S['Suite B']['stream2_wire_chf_m']:.2f} M (band {_fmt_band(S['Suite B']['stream2_band'])}), "
            f"Suite D CHF {S['Suite D']['stream2_wire_chf_m']:.2f} M (band {_fmt_band(S['Suite D']['stream2_band'])}); "
            "remaining suites: "
            + ", ".join(f"{m} CHF {S[m]['stream2_wire_chf_m']:.2f} M" for m in s2_others)
            + "."
        ),
        "",
        "**Independent step 3: Projected 2028 merchant bust-out fraud prevented by candidate suite**",
        (
            f"1. Cleaned `portfolio_bustout_monthly_2025_2027.csv` ({hyg['bustout_unique']:,} unique "
            f"sub-portfolio-months across 40 sub-portfolios and 36 months after removing {hyg['bustout_dups']:,} "
            f"duplicates) and `merchant_lifecycle_events_2025_2027.csv` ({hyg['lifecycle_in_scope']:,} in-scope "
            f"records after removing {hyg['lifecycle_dups']:,} duplicates and {hyg['lifecycle_excluded']:,} "
            "pre-2025 closed, cancelled, and sandbox rows), rebuilding monthly openings, closures, and mid-month "
            f"active stock (closing onto the monthly panel with maximum residual {hyg['max_stock_closure_err']:.4f})."
        ),
        (
            f"2. Standing-stock loss rates and stock-plus-volume OLS fit historical totals closely "
            f"(mean standing-stock R^2 = {p3['stock_r2_mean']:.3f}), projecting Suite F at "
            f"CHF {s3['direct']['Suite F']:.2f} M (stock rate) or CHF {s3['rigorous']['Suite F']:.2f} M "
            f"(stock-volume OLS) while inflating Suite E to CHF {s3['direct']['Suite E']:.2f} M to "
            f"CHF {s3['rigorous']['Suite E']:.2f} M and Suite B to CHF {s3['direct']['Suite B']:.2f} M to "
            f"CHF {s3['rigorous']['Suite B']:.2f} M. Comparing near-zero-net-stock months (net change at most 3% "
            f"of stock) in the top versus bottom gross-churn quartiles ({fal['f3_n_hi']} vs {fal['f3_n_lo']} "
            f"sub-portfolio-months) exposes an observed CHF {fal['f3_obs_chf_k_per_100']:.2f} k per 100 merchants "
            f"gap versus CHF {fal['f3_direct_chf_k_per_100']:.2f} k predicted by standing-stock models."
        ),
        (
            f"3. Fitted per-segment OLS on (active_stock, openings, closures) across the 1,440 panel rows "
            f"(reproducing the zero-net-stock churn gap at CHF {fal['f3_golden_chf_k_per_100']:.2f} k per 100 "
            "merchants), projected 2028 baseline segment bust-out losses using `limmat_commercial_outlook_2028.xlsx` "
            "(BustOut_Outlook_2028), and applied each suite's segment effectiveness from "
            "`candidate_fraud_suites_2028.json`."
        ),
        (
            "4. Result: projected 2028 merchant bust-out fraud prevented, "
            f"Suite F CHF {S['Suite F']['stream3_bustout_chf_m']:.2f} M (band {_fmt_band(S['Suite F']['stream3_band'])}), "
            f"Suite A CHF {S['Suite A']['stream3_bustout_chf_m']:.2f} M (band {_fmt_band(S['Suite A']['stream3_band'])}), "
            f"Suite B CHF {S['Suite B']['stream3_bustout_chf_m']:.2f} M (band {_fmt_band(S['Suite B']['stream3_band'])}), "
            f"Suite E CHF {S['Suite E']['stream3_bustout_chf_m']:.2f} M (band {_fmt_band(S['Suite E']['stream3_band'])}); "
            "remaining suites: "
            + ", ".join(f"{m} CHF {S[m]['stream3_bustout_chf_m']:.2f} M" for m in s3_others)
            + "."
        ),
        "",
        "**Combine**",
        (
            "1. Summing the three strictly disjoint channels per `limmat_board_risk_mandate_2028.pdf` Section 2.1 "
            "ranks all ten candidate configurations: "
            + ", ".join(f"{m} CHF {S[m]['total_chf_m']:.2f} M" for m in ranked)
            + f". {leader} leads runner-up {runner_up} by CHF {figs['margin_chf_m']:.2f} M."
        ),
        (
            "2. Independence across the three hard steps: dropping Step 1 alone leaves Step 2 and Step 3 unchanged "
            f"and flips the winner to {rts['drop_S1']['winner']} (CHF {rts['drop_S1']['winner_total_chf_m']:.2f} M vs "
            f"Suite F CHF {rts['drop_S1']['suite_f_total_chf_m']:.2f} M); dropping Step 2 alone flips to "
            f"{rts['drop_S2']['winner']} (CHF {rts['drop_S2']['winner_total_chf_m']:.2f} M vs Suite F "
            f"CHF {rts['drop_S2']['suite_f_total_chf_m']:.2f} M); dropping Step 3 alone flips to "
            f"{rts['drop_S3']['winner']} (CHF {rts['drop_S3']['winner_total_chf_m']:.2f} M vs Suite F "
            f"CHF {rts['drop_S3']['suite_f_total_chf_m']:.2f} M). Pairwise drops elect "
            f"{rts['drop_S1_S2']['winner']} (CHF {rts['drop_S1_S2']['winner_total_chf_m']:.2f} M, Step 1 and Step 2 lost), "
            f"{rts['drop_S1_S3']['winner']} (CHF {rts['drop_S1_S3']['winner_total_chf_m']:.2f} M, Step 1 and Step 3 lost), "
            f"and {rts['drop_S2_S3']['winner']} (CHF {rts['drop_S2_S3']['winner_total_chf_m']:.2f} M, Step 2 and Step 3 lost)."
        ),
        (
            f"3. Archive consistency and invariance: the composite historical archive discrepancy across F1, F2, "
            f"and F3 is {fal['composite_golden']:.3f} for the golden specification versus {fal['composite_direct']:.1f} "
            f"(direct reflex), {fal['composite_rigorous']:.1f} (rigorous standard), and {fal['composite_ofs']:.1f} "
            f"(single-step shortcuts). All {cart['n_hold_winner']} of {cart['count']} Cartesian valid-estimator "
            f"combinations elect {leader} (minimum margin CHF {cart['min_margin_chf_m']:.2f} M; maximum spread "
            f"CHF {cart['max_spread_chf_m']:.3f} M; clearance ratio {cart['margin_over_spread']:.2f}x), and all "
            "six +/-20% single-channel perturbations keep Suite F first (thinnest perturbed margin "
            f"CHF {min(fp['margin'] for fp in figs['forcing']):.2f} M)."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            "1. Step 1 estimated via first-difference within-merchant crossing regression gives Suite F "
            f"CHF {s1['variants'][1]['values']['Suite F']:.2f} M, Suite A CHF {s1['variants'][1]['values']['Suite A']:.2f} M, "
            f"Suite B CHF {s1['variants'][1]['values']['Suite B']:.2f} M, and Suite C "
            f"CHF {s1['variants'][1]['values']['Suite C']:.2f} M; selects {leader}."
        ),
        (
            "2. Step 1 estimated via first-difference local-bandwidth crossing RD (adjacent monthly transitions "
            "with |x - R| <= 2.2 pp in either month, controlling for month-demeaned Delta[(x - R)^2] while "
            "projecting with the estimated slopes and vertical crossing jumps) or 2026-2027 volume-weighted "
            f"TWFE gives Suite F CHF {s1['variants'][2]['values']['Suite F']:.2f} M or "
            f"CHF {s1['variants'][3]['values']['Suite F']:.2f} M (Suite C "
            f"CHF {s1['variants'][2]['values']['Suite C']:.2f} M or "
            f"CHF {s1['variants'][3]['values']['Suite C']:.2f} M); selects {leader}."
        ),
        (
            "3. Step 2 estimated via MLE Gamma handling times with 2-minute monotone-binned recall recovery "
            f"gives Suite F CHF {s2['variants'][1]['values']['Suite F']:.2f} M, Suite B "
            f"CHF {s2['variants'][1]['values']['Suite B']:.2f} M, and Suite D "
            f"CHF {s2['variants'][1]['values']['Suite D']:.2f} M; selects {leader}."
        ),
        (
            "4. Step 2 estimated via MLE Lognormal handling times with Weibull recall decay or deterministic "
            f"corridor-mean handling times with logistic decay gives Suite F CHF "
            f"{s2['variants'][2]['values']['Suite F']:.2f} M or CHF {s2['variants'][3]['values']['Suite F']:.2f} M "
            f"(Suite D CHF {s2['variants'][2]['values']['Suite D']:.2f} M or "
            f"CHF {s2['variants'][3]['values']['Suite D']:.2f} M); selects {leader}."
        ),
        (
            "5. Step 3 estimated via heteroscedasticity-weighted WLS (weights 1/active_stock on active_stock, "
            "openings, and closures), robust Huber IRLS on (active_stock, openings, and closures), or 2026-2027 "
            "two-year WLS (weights 1/active_stock) on combined gross churn (active_stock, openings + closures) "
            f"gives Suite F CHF {s3['variants'][1]['values']['Suite F']:.2f} M, "
            f"CHF {s3['variants'][2]['values']['Suite F']:.2f} M, or "
            f"CHF {s3['variants'][3]['values']['Suite F']:.2f} M (Suite E "
            f"CHF {s3['variants'][1]['values']['Suite E']:.2f} M, "
            f"CHF {s3['variants'][2]['values']['Suite E']:.2f} M, or "
            f"CHF {s3['variants'][3]['values']['Suite E']:.2f} M); selects {leader}."
        ),
        (
            f"6. Every one of the {cart['count']} Cartesian combinations across these four valid estimators per "
            f"channel (including 2-year Step 2 annualization and month-start/month-end stock timing) stays inside "
            f"all graded bands and selects {leader} with minimum margin CHF {cart['min_margin_chf_m']:.2f} M."
        ),
        "",
        "Tempting wrong approaches:",
        (
            "1. Rigorous in-file modeling without external benchmark crossing, micro-burst FIFO replay, or "
            "lifecycle churn decomposition (merchant-FE 5-knot spline on raw 3DS2 rate, hour-of-day Erlang-C "
            "queuing, and standing-stock-plus-volume OLS) places Suite B first at "
            f"CHF {rts['rigorous']['winner_total_chf_m']:.2f} M against Suite F at "
            f"CHF {rts['rigorous']['suite_f_total_chf_m']:.2f} M (direct linear/static/stock reflex places "
            f"Suite B first at CHF {rts['drop_all']['winner_total_chf_m']:.2f} M vs Suite F "
            f"CHF {rts['drop_all']['suite_f_total_chf_m']:.2f} M). Ruled out by the historical archive data "
            f"check pinned in Mandate Section 4.1: F1 predicts {fal['f1_rigorous_bps']:.2f} bps vs "
            f"{fal['f1_obs_bps']:.2f} bps observed, F2 predicts {fal['f2_rigorous_pct']:.2f}% vs "
            f"{fal['f2_obs_pct']:.2f}% observed, and F3 predicts CHF {fal['f3_rigorous_chf_k_per_100']:.2f} k "
            f"vs CHF {fal['f3_obs_chf_k_per_100']:.2f} k observed (composite error {fal['composite_rigorous']:.1f} "
            f"vs {fal['composite_golden']:.3f})."
        ),
        (
            "2. Single-step partial shortcuts or over-corrections: pooled cross-sectional x >= R ignoring "
            f"merchant fixed effects gives Suite F CHF {s1['ofs']['Suite F']:.2f} M on Stream 1 (sign-inverted "
            f"F1 = {fal['f1_ofs_bps']:+.2f} bps); hourly-bin capacity caps ignoring 3-4 minute micro-bursts "
            f"inflate Suite D to CHF {s2['ofs']['Suite D']:.2f} M on Stream 2 and elect "
            f"{rts['ofs_S2']['winner']} at CHF {rts['ofs_S2']['winner_total_chf_m']:.2f} M (F2 = "
            f"{fal['f2_ofs_pct']:.2f}% vs {fal['f2_obs_pct']:.2f}%); pure gross-turnover ratios dropping standing "
            f"stock distort Stream 3 (Suite A CHF {s3['ofs']['Suite A']:.2f} M, F3 = "
            f"CHF {fal['f3_ofs_chf_k_per_100']:.2f} k); and three-channel over-correction (scaling golden "
            f"Stream 1 vertical crossing jumps by {p1['over_jump_mult']:.2f}x, writing off all API and "
            "Cross-Border wire recovery to zero while applying static zero-wait corridor-mean logistic recovery "
            "to domestic treasury and SME corridors on Stream 2, and dropping standing stock while scaling "
            f"golden Stream 3 opening and closure coefficients by {p3['over_churn_mult']:.2f}x) elects "
            f"{rts['generous']['winner']} at CHF {rts['generous']['winner_total_chf_m']:.2f} M versus Suite F "
            f"at CHF {rts['generous']['suite_f_total_chf_m']:.2f} M (the corresponding single-channel "
            f"over-corrections likewise flip the call to {rts['over_S1']['winner']} at "
            f"CHF {rts['over_S1']['winner_total_chf_m']:.2f} M on Stream 1, {rts['over_S2']['winner']} at "
            f"CHF {rts['over_S2']['winner_total_chf_m']:.2f} M on Stream 2, and {rts['over_S3']['winner']} at "
            f"CHF {rts['over_S3']['winner_total_chf_m']:.2f} M on Stream 3). Each is ruled out by the "
            f"observable 2025-2027 archive data check (composite shortcut error {fal['composite_ofs']:.1f} vs "
            f"{fal['composite_golden']:.3f}) and standard panel/queueing practice."
        ),
        "",
    ]
    text = "\n".join(lines)
    assert "\u2014" not in text, "em dash found in submission.md"
    return text


def write_submission():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as fh:
        figs = json.load(fh)
    txt = build_submission(figs)
    out = os.path.join(TASK, "submission.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(txt)
    return out


if __name__ == "__main__":
    p = write_submission()
    print("Wrote:", p, f"({os.path.getsize(p)} bytes)")
