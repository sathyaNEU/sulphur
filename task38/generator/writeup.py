#!/usr/bin/env python3
"""writeup.py: Emits task38/submission.md purely from generator/figures.json
(zero hand-typed figures, zero em dashes, zero markdown tables, zero 'How is each model stumped?'
block prior to platform Response 1, strict steps_block_check.py and figures_check.py compliance).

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
    corrs = C.CORRIDORS
    C_OUT = figs["corridors"]
    des = figs["call_designated"]
    safe = figs["call_safe"]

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
    frc = figs["forcing"]
    tsum = figs["totals_summary"]

    s1_others = [c for c in corrs if c not in s1["graded_corridors"]]
    s2_others = [c for c in corrs if c not in s2["graded_corridors"]]
    s3_others = [c for c in corrs if c not in s3["graded_corridors"]]

    v1_keys = list(s1["variants"].keys())
    v2_keys = list(s2["variants"].keys())
    v3_keys = list(s3["variants"].keys())

    # Sentence 1 of Final Recommendation carries ZERO figures (only designated vs routine-surveillance call)
    des_list = ", ".join(des[:-1]) + f", and {des[-1]}"
    safe_list = ", ".join(safe[:-1]) + f", and {safe[-1]}"

    lines = [
        f"# task38: {WD.ORG} 2028 Mandatory Remediation Escrow designation",
        "",
        "## Tags",
        "",
        "**Domain:** Banking, Credit & Financial Risk (Fraud & AML Detection).",
        f"**Task type:** 2028 payment corridor mandatory remediation escrow designation under Board Risk Escrow Directive {WD.DIRECTIVE_ID}. **Analysis type:** Anomaly Detection & Diagnostics.",
        "",
        "## Final Recommendation",
        "",
        (
            f"Designate {des_list} into {WD.ORG_SHORT} Mandatory Remediation Escrow for calendar year 2028, "
            f"while keeping {safe_list} on routine surveillance. "
            f"On unauthorized payment disputes and off-rail Nostro settlement write-offs, TRADE_REM reaches "
            f"SGD {C_OUT['TRADE_REM']['stream1_sgd_m']:.2f} M and B2B_API reaches SGD {C_OUT['B2B_API']['stream1_sgd_m']:.2f} M, "
            f"against SGD {C_OUT['PAYNOW_RET']['stream1_sgd_m']:.2f} M for PAYNOW_RET and "
            f"SGD {C_OUT['SGQR_MERCH']['stream1_sgd_m']:.2f} M for SGQR_MERCH. "
            f"On single-transfer velocity evasion and post-plateau sub-threshold batch splits, GIG_PAY reaches "
            f"SGD {C_OUT['GIG_PAY']['stream2_sgd_m']:.2f} M and B2B_API reaches SGD {C_OUT['B2B_API']['stream2_sgd_m']:.2f} M, "
            f"against SGD {C_OUT['TRADE_REM']['stream2_sgd_m']:.2f} M for TRADE_REM and "
            f"SGD {C_OUT['TREAS_SWEEP']['stream2_sgd_m']:.2f} M for TREAS_SWEEP. "
            f"On corporate treasury account takeover under staggered FIDO2 renewal, FAST_CORP reaches "
            f"SGD {C_OUT['FAST_CORP']['stream3_sgd_m']:.2f} M, against SGD {C_OUT['TREAS_SWEEP']['stream3_sgd_m']:.2f} M "
            f"for TREAS_SWEEP, SGD {C_OUT['TRADE_REM']['stream3_sgd_m']:.2f} M for TRADE_REM, and "
            f"SGD {C_OUT['LUX_ACQ']['stream3_sgd_m']:.2f} M for LUX_ACQ."
        ),
        "",
        "## Supplementary Questions",
        "",
        f"### {WD.GOLDEN_XLSX}",
        (
            "Opens on the nine-corridor escrow determination sheet linked by formulas to the dispute and Nostro "
            "deconvolution backup, velocity and batch-split backup, corporate FIDO2 renewal roll-forward backup, "
            "closed-archive diagnostic verification, 64-variant sensitivity matrix, and directive scope notes."
        ),
        "",
        "1. Projected 2028 unauthorized payment dispute and off-rail Nostro settlement anomaly losses, SGD millions:",
        f"   a. TRADE_REM: SGD {C_OUT['TRADE_REM']['stream1_sgd_m']:.2f} M (band {_fmt_band(C_OUT['TRADE_REM']['stream1_band'])}).",
        f"   b. B2B_API: SGD {C_OUT['B2B_API']['stream1_sgd_m']:.2f} M (band {_fmt_band(C_OUT['B2B_API']['stream1_band'])}).",
        f"   c. PAYNOW_RET: SGD {C_OUT['PAYNOW_RET']['stream1_sgd_m']:.2f} M (band {_fmt_band(C_OUT['PAYNOW_RET']['stream1_band'])}).",
        f"   d. SGQR_MERCH: SGD {C_OUT['SGQR_MERCH']['stream1_sgd_m']:.2f} M (band {_fmt_band(C_OUT['SGQR_MERCH']['stream1_band'])}).",
        "2. Projected 2028 velocity-rule and post-plateau sub-threshold batch-split anomaly losses, SGD millions:",
        f"   a. GIG_PAY: SGD {C_OUT['GIG_PAY']['stream2_sgd_m']:.2f} M (band {_fmt_band(C_OUT['GIG_PAY']['stream2_band'])}).",
        f"   b. B2B_API: SGD {C_OUT['B2B_API']['stream2_sgd_m']:.2f} M (band {_fmt_band(C_OUT['B2B_API']['stream2_band'])}).",
        f"   c. TRADE_REM: SGD {C_OUT['TRADE_REM']['stream2_sgd_m']:.2f} M (band {_fmt_band(C_OUT['TRADE_REM']['stream2_band'])}).",
        f"   d. TREAS_SWEEP: SGD {C_OUT['TREAS_SWEEP']['stream2_sgd_m']:.2f} M (band {_fmt_band(C_OUT['TREAS_SWEEP']['stream2_band'])}).",
        "3. Projected 2028 corporate treasury account-takeover anomaly losses under staggered FIDO2 renewal, SGD millions:",
        f"   a. FAST_CORP: SGD {C_OUT['FAST_CORP']['stream3_sgd_m']:.2f} M (band {_fmt_band(C_OUT['FAST_CORP']['stream3_band'])}).",
        f"   b. TREAS_SWEEP: SGD {C_OUT['TREAS_SWEEP']['stream3_sgd_m']:.2f} M (band {_fmt_band(C_OUT['TREAS_SWEEP']['stream3_band'])}).",
        f"   c. TRADE_REM: SGD {C_OUT['TRADE_REM']['stream3_sgd_m']:.2f} M (band {_fmt_band(C_OUT['TRADE_REM']['stream3_band'])}).",
        f"   d. LUX_ACQ: SGD {C_OUT['LUX_ACQ']['stream3_sgd_m']:.2f} M (band {_fmt_band(C_OUT['LUX_ACQ']['stream3_band'])}).",
        "",
        f"### {WD.GOLDEN_DOCX}",
        (
            "Formal Board Risk Remediation Memorandum for MAS supervisory filing stating the four designated "
            "corridors, five routine-surveillance corridors, three-stream loss breakdowns with admissible bands, "
            "closed-archive verification checks, and hygiene controls."
        ),
        "",
        "## Step-by-Step",
        "",
        "**Independent step 1: Projected 2028 unauthorized payment dispute and off-rail Nostro settlement anomaly loss by corridor**",
        (
            f"1. Cleaned `dispute_chargeback_ledger_2025_2027.csv` ({hyg['disputes_active']:,} active bank-corridor-months "
            f"after removing {hyg['disputes_dups']:,} duplicate retries and {hyg['disputes_excluded']:,} pre-2025, "
            f"cancelled, and sandbox entries per `straits_escrow_directive_2028.pdf`) and "
            f"`nostro_settlement_suspense_2025_2027.csv` ({hyg['nostro_active']:,} valid entries after removing "
            f"{hyg['nostro_dups']:,} retries and {hyg['nostro_excluded']:,} cancelled and sandbox entries), excluding "
            "`marina_bay_datacentre_leases_2027.csv` and `mas_liquidity_facility_fees_2027.csv`."
        ),
        (
            f"2. Reconciling internal formal disputes against `interbank_consortium_benchmark_2025_2027.csv` yields "
            f"r = {p1['consortium_r']:.4f} (mean ratio {p1['consortium_mean_ratio']:.4f}) while raw gross Nostro "
            f"suspense rate correlates with pool formal dispute rates at r = {p1['raw_suspense_r']:.4f} because "
            f"{p1['benign_float_share_pct']:.2f}% of gross suspense (SGD {p1['nostro_float_sgd_m']:,.2f} M of "
            f"SGD {p1['nostro_gross_suspense_sgd_m']:,.2f} M; {p1['benign_float_share_float_plus_net_pct']:.2f}% of "
            f"float plus net write-offs, {hyg['nostro_float_rows']:,} entries with zero net write-off) is "
            "self-clearing T+1 to T+3 holiday float. The hurried benchmark-reconciled route "
            f"files only SGD {s1['direct']['TRADE_REM']:.2f} M (direct) to SGD {s1['rigorous']['TRADE_REM']:.2f} M "
            f"(rigorous) for TRADE_REM and SGD {s1['direct']['B2B_API']:.2f} M to SGD {s1['rigorous']['B2B_API']:.2f} M "
            f"for B2B_API, which is ruled out by closed-archive diagnostic F1: top-versus-bottom quartile "
            f"(B2B_API plus TRADE_REM) share months inside POOL_XBORDER and POOL_CORP_API show an observed "
            f"{fal['f1_obs_bps']:.3f} bps aged write-off contrast against {fal['f1_direct_bps']:.3f} bps under formal "
            f"disputes alone and {fal['f1_ofs_bps']:.3f} bps under pro-rata pool volume allocation."
        ),
        (
            f"3. Stripped self-clearing T+1 to T+3 float to aggregate net unrecovered write-downs across the "
            f"{hyg['nostro_aged_rows']:,} aged entries by clearing pool and month, joined dynamic monthly routing shares "
            f"from `clearing_pool_corridor_mix_2025_2027.csv` (design matrix condition number {p1['cond_X_share']:.2f}), "
            "and solved unweighted rate-form OLS deconvolution (equivalently dollar-level WLS weighted by "
            f"1 / pool_vol^2) across all nine corridors (reproducing F1 at {fal['f1_gold_bps']:.3f} bps; "
            f"off-rail rates {min(p1['theta_hat_bps'].values()):.3f} to {max(p1['theta_hat_bps'].values()):.3f} bps; "
            "pool-volume-weighted rate-form WLS also lands inside all bands at TRADE_REM "
            f"SGD {p1['wls_vol_trade_rem_sgd_m']:.2f} M and B2B_API SGD {p1['wls_vol_b2b_api_sgd_m']:.2f} M), "
            "then scaled combined formal plus off-rail rates onto 2028 cleared volumes in `corridor_operating_schedule_2028.xlsx`."
        ),
        (
            "4. Result: projected 2028 dispute and off-rail Nostro anomaly loss, "
            f"TRADE_REM SGD {C_OUT['TRADE_REM']['stream1_sgd_m']:.2f} M (band {_fmt_band(C_OUT['TRADE_REM']['stream1_band'])}), "
            f"B2B_API SGD {C_OUT['B2B_API']['stream1_sgd_m']:.2f} M (band {_fmt_band(C_OUT['B2B_API']['stream1_band'])}), "
            f"PAYNOW_RET SGD {C_OUT['PAYNOW_RET']['stream1_sgd_m']:.2f} M (band {_fmt_band(C_OUT['PAYNOW_RET']['stream1_band'])}), "
            f"SGQR_MERCH SGD {C_OUT['SGQR_MERCH']['stream1_sgd_m']:.2f} M (band {_fmt_band(C_OUT['SGQR_MERCH']['stream1_band'])}); "
            "remaining corridors: "
            + ", ".join(f"{c} SGD {C_OUT[c]['stream1_sgd_m']:.2f} M" for c in s1_others)
            + "."
        ),
        "",
        "**Independent step 2: Projected 2028 velocity-rule and post-plateau sub-threshold batch-split anomaly loss by corridor**",
        (
            f"1. Cleaned `velocity_rule_anomaly_panel_2025_2027.csv` ({hyg['velocity_active']:,} active corridor-tier-months "
            f"after removing {hyg['velocity_dups']:,} duplicate retries and {hyg['velocity_excluded']:,} cancelled and "
            f"sandbox rows) and `batch_subaccount_settlement_2025_2027.csv` ({hyg['batch_active']:,} settled daily batch "
            f"submissions after removing {hyg['batch_dups']:,} retries and {hyg['batch_excluded']:,} cancelled and "
            "sandbox rows), aggregating both to corridor-months."
        ),
        (
            f"2. Single-transfer velocity losses plateau smoothly past rule intensity 5.0 (2025-26 to 2027 held-out "
            f"R^2 = {p2['prim_oos_r2']:.4f}), while benign commercial ERP payroll and supplier batching accounts for "
            f"{p2['benign_erp_share_pct']:.2f}% of gross batch outflows and keeps raw pooled batch-rate correlation with "
            f"rule intensity at r = {p2['raw_batch_k_r']:.4f}. The hurried primary-velocity route projects only "
            f"SGD {s2['direct']['GIG_PAY']:.2f} M (exponential) to SGD {s2['rigorous']['GIG_PAY']:.2f} M (4-knot PWL) "
            f"for GIG_PAY and SGD {s2['direct']['B2B_API']:.2f} M to SGD {s2['rigorous']['B2B_API']:.2f} M for B2B_API, "
            f"which is ruled out by closed-archive diagnostic F2: after stripping commercial payroll and supplier "
            f"baselines, the mean post-plateau minus pre-plateau batch-split slope kink is {fal['f2_obs_bps_per_k']:.3f} "
            f"bps per unit k against {fal['f2_direct_bps_per_k']:.3f} under primary-only and pooled linear fits."
        ),
        (
            "3. Fitted the exponential single-transfer saturation curve alongside a joint corridor-specific ERP-controlled "
            "profile-MSE plateau hinge on monthly corridor batch outflows "
            f"(out_m ~ alpha_c + gamma_1,c * payroll_m + gamma_2,c * supplier_m + beta_c * (vol_m_b * {p2['bps_vol_factor']:.1f}) * max(0, k - k_0)), "
            f"recovering k_0 = {p2['k0_hat']:.2f} and corridor post-plateau displacement slopes "
            f"{min(p2['beta_hat_bps'].values()):.3f} to {max(p2['beta_hat_bps'].values()):.3f} bps per excess unit of k "
            f"(reproducing F2 at {fal['f2_gold_bps_per_k']:.3f} bps per unit k). Excluding the pre-plateau commercial "
            "baseline intercept alpha_c from anomaly totals is forced directly by closed pre-plateau records (k <= 5.0): "
            "corridor mean excess batch rate scales strictly proportionally with routine ERP rate "
            f"(mean_exc_bps = {p2['pre_exc_erp_intercept_bps']:.4f} + {p2['pre_exc_erp_slope']:.4f} * mean_erp_bps, "
            f"r = {p2['pre_exc_erp_r']:.3f}, p = {p2['pre_exc_erp_p']:.4f}), with {p2['daily_neg_diff_pre_pct']:.1f}% "
            f"negative daily diffs on k <= 5.0 ({p2['daily_neg_diff_all_pct']:.1f}% across all {hyg['batch_active']:,} "
            f"settled daily submissions) and zero pre-plateau k slope (p = {p2['pre_resid_k_p']:.3f}), confirming the "
            f"+{p2['pre_exc_erp_slope_pct']:.2f}% residual tracks routine ERP scale rather than anomaly loss. "
            "Evaluated both components at each corridor's scheduled 2028 velocity intensity and cleared volume in "
            "`corridor_operating_schedule_2028.xlsx`."
        ),
        (
            "4. Result: projected 2028 velocity-rule and post-plateau batch-split anomaly loss, "
            f"GIG_PAY SGD {C_OUT['GIG_PAY']['stream2_sgd_m']:.2f} M (band {_fmt_band(C_OUT['GIG_PAY']['stream2_band'])}), "
            f"B2B_API SGD {C_OUT['B2B_API']['stream2_sgd_m']:.2f} M (band {_fmt_band(C_OUT['B2B_API']['stream2_band'])}), "
            f"TRADE_REM SGD {C_OUT['TRADE_REM']['stream2_sgd_m']:.2f} M (band {_fmt_band(C_OUT['TRADE_REM']['stream2_band'])}), "
            f"TREAS_SWEEP SGD {C_OUT['TREAS_SWEEP']['stream2_sgd_m']:.2f} M (band {_fmt_band(C_OUT['TREAS_SWEEP']['stream2_band'])}); "
            "remaining corridors: "
            + ", ".join(f"{c} SGD {C_OUT[c]['stream2_sgd_m']:.2f} M" for c in s2_others)
            + "."
        ),
        "",
        "**Independent step 3: Projected 2028 corporate treasury account-takeover anomaly loss under staggered FIDO2 renewal**",
        (
            f"1. Cleaned `corp_credential_renewal_registry_2025_2027.csv` ({hyg['registry_in_scope']:,} in-scope records "
            f"and {hyg['registry_active_accounts']:,} standing December 2027 accounts after removing "
            f"{hyg['registry_dups']:,} duplicate retries and {hyg['registry_excluded']:,} pre-2025, cancelled, and "
            "sandbox rows) and verified exact exposure-weighted closure onto `corp_treasury_ato_monthly_2025_2027.csv` "
            f"(max discrepancy {hyg['sf8_exposure_closure_max_err']:.6f})."
        ),
        (
            f"2. Across all nine corridors, FIDO2 delivers a uniform {p3['fido2_reduction_pct']:.1f}% ATO reduction "
            f"(volume-weighted pooled RR = {p3['rr_hat']:.4f}), and smooth 2027 adoption curves achieve a 2027-H1 to "
            f"2027-H2 cross-validation MAE of {p3['s3_rollout_cv_mae_pp']:.2f} pp. Projecting 2027 adoption linearly or "
            f"via NLS logistic S-curves drops FAST_CORP to SGD {s3['direct']['FAST_CORP']:.2f} M (linear) or "
            f"SGD {s3['rigorous']['FAST_CORP']:.2f} M (logistic) while inflating LUX_ACQ to "
            f"SGD {s3['direct']['LUX_ACQ']:.2f} M to SGD {s3['rigorous']['LUX_ACQ']:.2f} M and TREAS_SWEEP to "
            f"SGD {s3['direct']['TREAS_SWEEP']:.2f} M to SGD {s3['rigorous']['TREAS_SWEEP']:.2f} M. That shortcut and "
            "deterministic nominal-expiry roll-forward are both ruled out by closed-archive diagnostic F3: settled "
            f"2025-2026 expiries show an observed {fal['f3_obs_pp']:.2f} pp 6-month post-expiry active-legacy retention "
            f"gap between ENTERPRISE_HSM ({fal['obs_ent_6m_pct']:.2f}%) and STANDARD_TOKEN ({fal['obs_std_6m_pct']:.2f}%) "
            f"against {fal['f3_direct_pp']:.2f} pp under trend extrapolation or nominal-expiry rules."
        ),
        (
            f"3. Estimated universal tier off-cycle early-replacement hazards ({p3['h_early_std_pct']:.2f}% per month for "
            f"STANDARD_TOKEN versus {p3['h_early_ent_pct']:.2f}% per month for ENTERPRISE_HSM) and settled 2025-2026 "
            f"continuity grace deferral distributions ({p3['p_grace_ent_pct']:.1f}% deferring mean {p3['d_grace_mean_ent_mo']:.1f} "
            f"months for ENTERPRISE_HSM versus {p3['p_grace_std_pct']:.1f}% deferring mean {p3['d_grace_mean_std_mo']:.1f} "
            f"months for STANDARD_TOKEN; reproducing F3 at {fal['f3_gold_pp']:.2f} pp). Rolled every surviving December "
            "2027 legacy credential forward month by month across 2028 by exposure weight on the exact month-end snapshot "
            "basis forced by `corp_treasury_ato_monthly_2025_2027.csv` (exact exposure closure within 5e-7; stationary 2027 "
            f"month-end FIDO2 rates such as FAST_CORP Jan {p3['fast_corp_2027_fido2_me_jan_bps']:.3f} vs Dec "
            f"{p3['fast_corp_2027_fido2_me_dec_bps']:.3f} bps, SD {p3['fast_corp_2027_fido2_me_sd_bps']:.3f} bps, "
            f"versus a spurious Jan 2027 mid-month spike to {p3['fast_corp_2027_fido2_mid_jan_bps']:.3f} bps, SD "
            f"{p3['fast_corp_2027_fido2_mid_sd_bps']:.3f} bps) using integer-month grace deferral survival (def_m > lag) "
            "and monthly off-cycle replacement hazard, then projected 2028 ATO losses onto "
            "`corridor_operating_schedule_2028.xlsx` volumes."
        ),
        (
            "4. Result: projected 2028 corporate treasury ATO anomaly loss, "
            f"FAST_CORP SGD {C_OUT['FAST_CORP']['stream3_sgd_m']:.2f} M (band {_fmt_band(C_OUT['FAST_CORP']['stream3_band'])}), "
            f"TREAS_SWEEP SGD {C_OUT['TREAS_SWEEP']['stream3_sgd_m']:.2f} M (band {_fmt_band(C_OUT['TREAS_SWEEP']['stream3_band'])}), "
            f"TRADE_REM SGD {C_OUT['TRADE_REM']['stream3_sgd_m']:.2f} M (band {_fmt_band(C_OUT['TRADE_REM']['stream3_band'])}), "
            f"LUX_ACQ SGD {C_OUT['LUX_ACQ']['stream3_sgd_m']:.2f} M (band {_fmt_band(C_OUT['LUX_ACQ']['stream3_band'])}); "
            "remaining corridors: "
            + ", ".join(f"{c} SGD {C_OUT[c]['stream3_sgd_m']:.2f} M" for c in s3_others)
            + "."
        ),
        "",
        "**Combine**",
        (
            "1. Summing the three independent stream projections for every corridor per `straits_escrow_directive_2028.pdf` "
            f"Section 2.1 (TotalLoss_2028 >= SGD {C.ESCROW_THRESHOLD:.2f} M, uncapped) designates four corridors into "
            f"Mandatory Remediation Escrow: B2B_API SGD {C_OUT['B2B_API']['total_sgd_m']:.2f} M, GIG_PAY SGD {C_OUT['GIG_PAY']['total_sgd_m']:.2f} M, "
            f"TRADE_REM SGD {C_OUT['TRADE_REM']['total_sgd_m']:.2f} M, and FAST_CORP SGD {C_OUT['FAST_CORP']['total_sgd_m']:.2f} M "
            f"(combined designated loss SGD {tsum['designated_4_combined_sgd_m']:.2f} M). Five corridors remain on "
            f"Routine Surveillance: TREAS_SWEEP SGD {C_OUT['TREAS_SWEEP']['total_sgd_m']:.2f} M, LUX_ACQ SGD {C_OUT['LUX_ACQ']['total_sgd_m']:.2f} M, "
            f"SGQR_MERCH SGD {C_OUT['SGQR_MERCH']['total_sgd_m']:.2f} M, PAYNOW_RET SGD {C_OUT['PAYNOW_RET']['total_sgd_m']:.2f} M, "
            f"and ECOM_CARD SGD {C_OUT['ECOM_CARD']['total_sgd_m']:.2f} M (all-corridor total SGD {tsum['all_9_combined_sgd_m']:.2f} M)."
        ),
        (
            "2. Independence across the three steps: dropping Step 1 alone flips B2B_API "
            f"(SGD {rts['drop_S1']['totals']['B2B_API']:.2f} M) and TRADE_REM (SGD {rts['drop_S1']['totals']['TRADE_REM']:.2f} M) "
            "below threshold, leaving only FAST_CORP and GIG_PAY; dropping Step 2 alone flips B2B_API "
            f"(SGD {rts['drop_S2']['totals']['B2B_API']:.2f} M) and GIG_PAY (SGD {rts['drop_S2']['totals']['GIG_PAY']:.2f} M) "
            "below threshold, leaving only FAST_CORP and TRADE_REM; dropping Step 3 alone flips FAST_CORP "
            f"(SGD {rts['drop_S3']['totals']['FAST_CORP']:.2f} M) below threshold while pushing LUX_ACQ "
            f"(SGD {rts['drop_S3']['totals']['LUX_ACQ']:.2f} M) and TREAS_SWEEP (SGD {rts['drop_S3']['totals']['TREAS_SWEEP']:.2f} M) "
            "above threshold. Dropping any two steps misses three to four corridors, and fixing any one step alone on "
            "the reflex route leaves at least three corridors misclassified."
        ),
        (
            f"3. Determinism and margins: across all {cart['n_variants']} Cartesian combinations (4 x 4 x 4 grid of "
            "Step 1 [unweighted rate-form OLS / dollar WLS 1/V^2, dollar-level OLS, Huber-IRLS rate, 2-year 2026-2027 NNLS], "
            "Step 2 [exponential + profile-MSE hinge, Michaelis-Menten + tau = 0.20 softplus hinge, 4-knot PWL + two-stage "
            "k <= 5.0 ERP stripping, 2-year exponential + Huber-IRLS hinge], and Step 3 [settled 2025-2026 empirical grace PMF "
            "+ full h_early + VW RR, full-archive Kaplan-Meier grace survival, mean-duration point deferral + corridor-mean RR, "
            "2026-2027 renewal and ATO subset]), every combination designates the exact same four corridors with "
            f"{cart['flips']} flips: max deviation from primary is SGD {cart['max_spread_sgd_m']:.3f} M on B2B_API "
            f"(minimum clearance {cart['min_clearance_to_spread']:.2f}x max deviation on FAST_CORP) and full min-to-max "
            f"range is SGD {cart['max_full_range_sgd_m']:.3f} M on B2B_API (SGD {cart['b2b_api_min_sgd_m']:.2f} M to "
            f"SGD {cart['b2b_api_max_sgd_m']:.2f} M; minimum clearance {cart['min_clearance_to_full_range']:.2f}x full "
            f"range on TREAS_SWEEP, {cart['min_variant_clearance_to_full_range']:.2f}x worst-case variant margin to range "
            f"on FAST_CORP; primary threshold margins TREAS_SWEEP at SGD {abs(C_OUT['TREAS_SWEEP']['margin_vs_threshold_sgd_m']):.2f} M "
            f"below and FAST_CORP at SGD {C_OUT['FAST_CORP']['margin_vs_threshold_sgd_m']:.2f} M above SGD {C.ESCROW_THRESHOLD:.2f} M). "
            "All six +/-20% structural parameter forcing perturbations (Step 1 off-rail rates theta +/-20%, Step 2 "
            "post-plateau split slopes beta +/-20%, and Step 3 Enterprise/Standard grace deferral probability p_grace +/-20%) "
            f"preserve the identical four-corridor set with minimum margin SGD {frc['min_margin_sgd_m']:.2f} M "
            f"(simultaneous 3-channel theta, beta, p_grace +/-20% minimum margin SGD {frc['simultaneous_3ch_min_margin_sgd_m']:.2f} M; "
            "individual +/-20% shifts on grace duration d_grace, early-replacement hazard h_early, and FIDO2 RR all hold "
            f"with margins >= SGD {frc['min_margin_sgd_m']:.2f} M, and direct +/-20% shifts on projected 2028 unconverted "
            f"legacy share u_2028 also hold with minimum margin SGD {frc['u2028_min_margin_sgd_m']:.2f} M). "
            f"Closed-archive diagnostics F1 (adopted {fal['f1_gold_bps']:.3f} vs observed {fal['f1_obs_bps']:.3f} bps; "
            f"{fal['f1_direct_bps']:.3f} in-rail, {fal['f1_ofs_bps']:.3f} pro-rata), F2 (adopted {fal['f2_gold_bps_per_k']:.3f} "
            f"vs observed {fal['f2_obs_bps_per_k']:.3f} bps per unit k; {fal['f2_direct_bps_per_k']:.3f} in-rail and linear), "
            f"and F3 (adopted {fal['f3_gold_pp']:.2f} vs observed {fal['f3_obs_pp']:.2f} pp; {fal['f3_direct_pp']:.2f} in-rail "
            "and nominal-expiry) combine via normalized error sum |F1 - F1_obs|/max(0.05, |F1_obs|/30) + "
            "|F2 - F2_obs|/max(0.05, |F2_obs|/30) + |F3 - F3_obs|/max(1.0, |F3_obs|/30) "
            f"(scales {fal['f1_scale']:.4f} bps, {fal['f2_scale']:.4f} bps per unit k, and {fal['f3_scale']:.4f} pp) "
            f"to {fal['composite_golden']:.2f} for the adopted specification versus {fal['composite_direct']:.2f} for "
            f"standard in-rail routes and {fal['composite_ofs']:.2f} for one-step shortcuts."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Step 1 dollar-level OLS Nostro pool deconvolution (unweighted SGD volume design) and pool-volume-weighted "
            f"rate-form WLS: dollar-level OLS yields TRADE_REM SGD {s1['variants'][v1_keys[1]]['TRADE_REM']:.2f} M and "
            f"B2B_API SGD {s1['variants'][v1_keys[1]]['B2B_API']:.2f} M, while pool-volume-weighted rate-form WLS yields "
            f"TRADE_REM SGD {p1['wls_vol_trade_rem_sgd_m']:.2f} M and B2B_API SGD {p1['wls_vol_b2b_api_sgd_m']:.2f} M "
            "(both inside Step 1 bands; preserve exact four-corridor designation)."
        ),
        (
            f"2. Step 1 two-year (2026-2027) NNLS rate deconvolution: yields TRADE_REM "
            f"SGD {s1['variants'][v1_keys[3]]['TRADE_REM']:.2f} M and B2B_API SGD {s1['variants'][v1_keys[3]]['B2B_API']:.2f} M "
            "(inside Step 1 bands; Huber-IRLS rate deconvolution also lands at TRADE_REM "
            f"SGD {s1['variants'][v1_keys[2]]['TRADE_REM']:.2f} M and B2B_API SGD {s1['variants'][v1_keys[2]]['B2B_API']:.2f} M)."
        ),
        (
            f"3. Step 2 Michaelis-Menten primary curve with smooth softplus hinge (tau = 0.20, excluding pre-plateau "
            f"commercial ERP baseline alpha_c): yields GIG_PAY SGD {s2['variants'][v2_keys[1]]['GIG_PAY']:.2f} M and "
            f"B2B_API SGD {s2['variants'][v2_keys[1]]['B2B_API']:.2f} M (inside Step 2 bands; preserves exact four-corridor designation)."
        ),
        (
            f"4. Step 2 four-knot piecewise-linear primary curve with two-stage pre-plateau (k <= 5.0) ERP stripping: "
            f"yields GIG_PAY SGD {s2['variants'][v2_keys[2]]['GIG_PAY']:.2f} M and B2B_API "
            f"SGD {s2['variants'][v2_keys[2]]['B2B_API']:.2f} M (inside Step 2 bands; two-year Huber-IRLS hinge also "
            f"lands at GIG_PAY SGD {s2['variants'][v2_keys[3]]['GIG_PAY']:.2f} M and B2B_API SGD {s2['variants'][v2_keys[3]]['B2B_API']:.2f} M)."
        ),
        (
            f"5. Step 3 full-archive Kaplan-Meier right-censored grace survival with exposure-weighted RR (on the "
            f"data-forced month-end exposure snapshot basis): yields FAST_CORP SGD {s3['variants'][v3_keys[1]]['FAST_CORP']:.2f} M "
            f"and TREAS_SWEEP SGD {s3['variants'][v3_keys[1]]['TREAS_SWEEP']:.2f} M (inside Step 3 bands; mean-duration "
            f"point deferral with corridor-averaged RR also yields FAST_CORP SGD {s3['variants'][v3_keys[2]]['FAST_CORP']:.2f} M)."
        ),
        (
            f"6. Step 3 recent 2026-2027 renewal and ATO subset estimator: yields FAST_CORP "
            f"SGD {s3['variants'][v3_keys[3]]['FAST_CORP']:.2f} M and TREAS_SWEEP "
            f"SGD {s3['variants'][v3_keys[3]]['TREAS_SWEEP']:.2f} M (inside Step 3 bands; all {cart['n_variants']} "
            f"Cartesian combinations across the four listed estimators per step file the identical four-corridor designation "
            f"set with max deviation SGD {cart['max_spread_sgd_m']:.3f} M and full range SGD {cart['max_full_range_sgd_m']:.3f} M)."
        ),
        "",
        "Tempting wrong approaches:",
        (
            "1. Standard in-rail benchmark, primary velocity spline, and 2027 FIDO2 adoption trend route (reconciling "
            f"formal disputes to the Consortium benchmark at r = {p1['consortium_r']:.4f}, fitting primary velocity "
            f"saturation at OOS R^2 = {p2['prim_oos_r2']:.4f}, and extrapolating 2027 FIDO2 adoption linearly or via "
            f"NLS logistic S-curves at CV MAE = {p3['s3_rollout_cv_mae_pp']:.2f} pp): projects B2B_API "
            f"SGD {rts['rigorous']['totals']['B2B_API']:.2f} M to SGD {rts['reflex']['totals']['B2B_API']:.2f} M, "
            f"FAST_CORP SGD {rts['rigorous']['totals']['FAST_CORP']:.2f} M to SGD {rts['reflex']['totals']['FAST_CORP']:.2f} M, "
            f"GIG_PAY SGD {rts['rigorous']['totals']['GIG_PAY']:.2f} M to SGD {rts['reflex']['totals']['GIG_PAY']:.2f} M, "
            f"and TRADE_REM SGD {rts['rigorous']['totals']['TRADE_REM']:.2f} M to SGD {rts['reflex']['totals']['TRADE_REM']:.2f} M, "
            "designating zero corridors (empty set); ruled out by `straits_escrow_directive_2028.pdf` Sections 3.1 to 3.3 "
            f"and closed-archive data checks F1 ({fal['f1_direct_bps']:.3f} vs observed {fal['f1_obs_bps']:.3f} bps), "
            f"F2 ({fal['f2_direct_bps_per_k']:.3f} vs observed {fal['f2_obs_bps_per_k']:.3f} bps per unit k), and "
            f"F3 ({fal['f3_direct_pp']:.2f} vs observed {fal['f3_obs_pp']:.2f} pp; normalized composite discrepancy "
            f"{fal['composite_direct']:.2f} vs {fal['composite_golden']:.2f})."
        ),
        (
            "2. Partial one-step shortcuts (allocating aged Nostro write-offs pro-rata by corridor volume, pushing "
            f"TREAS_SWEEP to SGD {rts['ofs_S1']['totals']['TREAS_SWEEP']:.2f} M; fitting a pooled linear velocity slope "
            f"without the plateau hinge, dropping GIG_PAY to SGD {rts['ofs_S2']['totals']['GIG_PAY']:.2f} M; or rolling "
            f"credentials deterministically on nominal expiry dates without grace deferrals or early replacement, "
            f"dropping FAST_CORP to SGD {rts['ofs_S3']['totals']['FAST_CORP']:.2f} M): each misclassifies one or more "
            f"corridors across the SGD {C.ESCROW_THRESHOLD:.2f} M threshold and is ruled out by closed-archive data "
            f"checks F1 ({fal['f1_ofs_bps']:.3f} vs {fal['f1_obs_bps']:.3f} bps), F2 ({fal['f2_ofs_bps_per_k']:.3f} vs "
            f"{fal['f2_obs_bps_per_k']:.3f} bps per unit k), and F3 ({fal['f3_ofs_pp']:.2f} vs {fal['f3_obs_pp']:.2f} pp; "
            f"normalized composite discrepancy {fal['composite_ofs']:.2f} vs {fal['composite_golden']:.2f})."
        ),
        "",
    ]

    text = "\n".join(lines)
    assert "\u2014" not in text, "Em dash detected in submission.md!"
    return text


def main():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as fh:
        figs = json.load(fh)
    text = build_submission(figs)
    out_path = os.path.join(TASK, "submission.md")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Wrote {out_path} ({len(text):,} chars, {len(text.splitlines())} lines)")


if __name__ == "__main__":
    main()
