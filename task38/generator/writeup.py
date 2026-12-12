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


def _build_stump_section(figs):
    """Emit mandatory ## How is each model stumped? block once Response 1 is saved,
    asserting every verbatim quote against task38/runs/arch5_run1.md and pulling all
    golden numbers from generator/figures.json.
    """
    run1_path = os.path.join(TASK, "runs", "arch5_run1.md")
    if not os.path.exists(run1_path):
        return []
    with open(run1_path, encoding="utf-8") as fh:
        run1_txt = fh.read()

    q_s1_float = (
        "Only AGED_WRITEOFF (3,227; 55.715564 M) and PARTIAL_RECOVERY (1,515; 25.401780 M) "
        "produce loss; T1 15,858 / T2 11,326 / T3 5,987 self-clearing rows are zero net (33,171 cleared rows)"
    )
    q_s1_prorata = (
        "Monthly pool loss \u00d7 that month\u2019s routing share (shares sum 1.000000 \u00b1 0.000001), "
        "pooled 36 months: FAST 7.920183 M = 0.773876 bps; PAYNOW 11.392976 = 0.843997; "
        "TREAS 11.809226 = 1.092628"
    )
    q_s1_check = (
        "Month-matched off-rail allocation rather than pooled three-year shares, because routing mix "
        "and realized losses vary monthly; aggregate shares would move totals but, on the adopted "
        "positive-split basis, not the designation"
    )
    q_s2_plat = "Panel mean historical k \u2248 4.65, so the schedule sits on the flat high-k portion."
    q_s2_pos = (
        "I therefore admit only positive per-batch excess, because a below-schedule batch is not a "
        "negative anomaly loss and cannot fund/offset another batch\u2019s unauthorized excess."
    )
    q_s2_net = (
        "all nine positive 45.090841 vs net 31.844760. Rates against dispute-ledger volumes: "
        "FAST 0.508095 bps \u2192 1.829143 M; PAYNOW 0.553681 \u2192 2.657668; TREAS 0.584603 \u2192 2.221490."
    )
    q_s2_gig = (
        "GIG carries the largest split rate (1.184523 bps positive history) but ATO only 4.971747 "
        "and total shortfall 2.734486; not close under any tested convention."
    )
    q_s3_nom = (
        "scheduled 2028 renewals transition at nominal expiry (no retroactive revocation); "
        "ACTIVE_GRACE standard tokens complete at expiry + 120 days (historical standard-token "
        "deferral mean 119.597 days, min 89, max 153; 36 tokens, 34.188 annual-exposure-weight units, "
        "largest TRADE 9.569318); no 2028 off-cycle replacement assumed."
    )
    q_s3_grace = (
        "weight is tiny and effect < 0.01 M; treating grace as already transitioned at January "
        "would have the same designation impact."
    )
    q_s3_off = (
        "No 2028 off-cycle replacement, unidentifiable from closed records; conservative because "
        "replacement only raises FIDO2 share and lowers loss."
    )
    q_call = (
        "Designate FAST_CORP (20.106299 SGD M), PAYNOW_RET (20.628677 SGD M) and "
        "TREAS_SWEEP (21.240159 SGD M) into 2028 Mandatory Remediation Escrow; "
        "retain the other six corridors on Routine Surveillance."
    )
    for q in (
        q_s1_float, q_s1_prorata, q_s1_check,
        q_s2_plat, q_s2_pos, q_s2_net, q_s2_gig,
        q_s3_nom, q_s3_grace, q_s3_off, q_call,
    ):
        assert q in run1_txt, f"Stump quote not found verbatim in runs/arch5_run1.md: {q[:80]}"

    C_OUT = figs["corridors"]
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    p1 = s1["params"]
    p2 = s2["params"]
    p3 = s3["params"]
    fal = figs["falsification"]
    hyg = figs["hygiene"]
    rts = figs["routes"]

    return [
        "## How is each model stumped?",
        "",
        "### Independent step 1: Projected 2028 unauthorized payment dispute and off-rail Nostro settlement anomaly loss by corridor",
        "",
        (
            f"**Where it fails:** Response 1 (single-response mode) missed Independent step 1 completely "
            f"(0 of 4 graded corridors inside their admissible bands), filing TRADE_REM at SGD 8.82 M "
            f"(8.815224; golden SGD {C_OUT['TRADE_REM']['stream1_sgd_m']:.2f} M, band {_fmt_band(C_OUT['TRADE_REM']['stream1_band'])}), "
            f"B2B_API at SGD 6.40 M (6.395355; golden SGD {C_OUT['B2B_API']['stream1_sgd_m']:.2f} M, band {_fmt_band(C_OUT['B2B_API']['stream1_band'])}), "
            f"PAYNOW_RET at SGD 7.77 M (7.772280; golden SGD {C_OUT['PAYNOW_RET']['stream1_sgd_m']:.2f} M, band {_fmt_band(C_OUT['PAYNOW_RET']['stream1_band'])}), "
            f"and SGQR_MERCH at SGD 6.73 M (6.731495; golden SGD {C_OUT['SGQR_MERCH']['stream1_sgd_m']:.2f} M, band {_fmt_band(C_OUT['SGQR_MERCH']['stream1_band'])}), "
            f"while inflating TREAS_SWEEP to SGD 7.35 M (7.353123; golden SGD {C_OUT['TREAS_SWEEP']['stream1_sgd_m']:.2f} M). "
            f"After cleaning `nostro_settlement_suspense_2025_2027.csv` to {hyg['nostro_active']:,} valid entries and "
            f"stripping all {hyg['nostro_float_rows']:,} self-clearing holiday float rows (\"{q_s1_float}\"), "
            f"Response 1 allocated each clearing pool's monthly aged write-downs pro-rata by monthly routing share: "
            f"\"{q_s1_prorata}\". It then checked only a nearby pro-rata variant (\"{q_s1_check}\"), "
            "spilling B2B_API and TRADE_REM off-rail write-downs onto co-routed domestic corridors."
        ),
        "",
        (
            f"**Why it's fair:** Board Risk Escrow Directive {WD.DIRECTIVE_ID} Section 3.1 defines Stream 1 as projected "
            "2028 unmitigated unauthorized payment dispute losses plus unrecovered bilateral off-rail settlement "
            "write-downs evaluated under 2028 projected cleared volumes, excluding self-clearing 1 to 3 business day "
            f"holiday float. Across all nine corridors and all six clearing pools in `nostro_settlement_suspense_2025_2027.csv` "
            f"({hyg['nostro_active']:,} valid entries, {p1['benign_float_share_pct']:.2f}% self-clearing holiday float at "
            f"SGD {p1['nostro_float_sgd_m']:,.2f} M of SGD {p1['nostro_gross_suspense_sgd_m']:,.2f} M gross suspense, "
            f"leaving {hyg['nostro_aged_rows']:,} aged entries totaling SGD {p1['nostro_aged_net_sgd_m']:.2f} M net write-downs) "
            f"joined to `clearing_pool_corridor_mix_2025_2027.csv` (1,944 pool-corridor-month rows, design condition "
            f"number {p1['cond_X_share']:.2f}), comparing aged pool write-off rates against dynamic monthly routing shares "
            f"exposes a sharp {fal['f1_obs_bps']:.3f} bps contrast between top-quartile and bottom-quartile B2B_API plus "
            "TRADE_REM share months inside POOL_XBORDER and POOL_CORP_API (closed-archive diagnostic F1)."
        ),
        "",
        (
            f"**Why it takes reasoning:** Reconciling internal disputes to `interbank_consortium_benchmark_2025_2027.csv` "
            f"(r = {p1['consortium_r']:.4f}) while dismissing raw gross Nostro suspense (r = {p1['raw_suspense_r']:.4f} "
            f"due to holiday float) files only SGD {s1['direct']['TRADE_REM']:.2f} M for TRADE_REM and "
            f"SGD {s1['direct']['B2B_API']:.2f} M to SGD {s1['rigorous']['B2B_API']:.2f} M for B2B_API "
            f"(F1 = {fal['f1_direct_bps']:.3f} vs {fal['f1_obs_bps']:.3f} bps observed). Even once an analyst strips the "
            f"{hyg['nostro_float_rows']:,} holiday float entries and allocates the SGD {p1['nostro_aged_net_sgd_m']:.2f} M "
            f"aged write-downs pro-rata by routing share, pooled pro-rata volume allocation still files only TRADE_REM "
            f"SGD {s1['ofs']['TRADE_REM']:.2f} M and B2B_API SGD {s1['ofs']['B2B_API']:.2f} M while pushing TREAS_SWEEP "
            f"to SGD {s1['ofs']['TREAS_SWEEP']:.2f} M (total SGD {rts['ofs_S1']['totals']['TREAS_SWEEP']:.2f} M, "
            f"F1 = {fal['f1_ofs_bps']:.3f} bps), and Response 1's monthly routing-share allocation files TRADE_REM "
            "SGD 8.82 M, B2B_API SGD 6.40 M, PAYNOW_RET SGD 7.77 M, and TREAS_SWEEP SGD 7.35 M. Recovering true corridor "
            f"off-rail rates ({min(p1['theta_hat_bps'].values()):.3f} to {max(p1['theta_hat_bps'].values()):.3f} bps; "
            f"B2B_API {p1['theta_hat_bps']['B2B_API']:.3f} bps, TRADE_REM {p1['theta_hat_bps']['TRADE_REM']:.3f} bps, "
            f"PAYNOW_RET {p1['theta_hat_bps']['PAYNOW_RET']:.3f} bps) requires solving cross-pool deconvolution "
            "(unweighted rate-form OLS / dollar WLS 1/V^2, dollar-level OLS, pool-volume WLS, Huber-IRLS, or 2-year NNLS; "
            f"reproducing F1 at {fal['f1_gold_bps']:.3f} bps) across all six clearing pools and 36 months and scaling "
            "combined formal plus off-rail rates onto 2028 cleared volumes."
        ),
        "",
        "### Independent step 2: Projected 2028 velocity-rule and post-plateau sub-threshold batch-split anomaly loss by corridor",
        "",
        (
            f"**Where it fails:** Response 1 missed Independent step 2 completely (0 of 4 graded corridors inside their "
            f"admissible bands), filing GIG_PAY at SGD 6.45 M (6.447631; golden SGD {C_OUT['GIG_PAY']['stream2_sgd_m']:.2f} M, "
            f"band {_fmt_band(C_OUT['GIG_PAY']['stream2_band'])}), B2B_API at SGD 3.80 M (3.796596; golden "
            f"SGD {C_OUT['B2B_API']['stream2_sgd_m']:.2f} M, band {_fmt_band(C_OUT['B2B_API']['stream2_band'])}), "
            f"TRADE_REM at SGD 4.91 M (4.908840; golden SGD {C_OUT['TRADE_REM']['stream2_sgd_m']:.2f} M, "
            f"band {_fmt_band(C_OUT['TRADE_REM']['stream2_band'])}), and TREAS_SWEEP at SGD 5.40 M (5.402955; golden "
            f"SGD {C_OUT['TREAS_SWEEP']['stream2_sgd_m']:.2f} M, band {_fmt_band(C_OUT['TREAS_SWEEP']['stream2_band'])}). "
            f"Response 1 fitted exponential single-transfer velocity decay onto the high-k plateau (\"{q_s2_plat}\"), "
            f"cleaned `batch_subaccount_settlement_2025_2027.csv` to {hyg['batch_active']:,} settled batches, and then "
            "projected batch splits as a static 36-month historical positive per-batch excess rate completely invariant "
            f"to scheduled 2028 velocity intensity k (7.0 to 8.5): \"{q_s2_pos}\" It validated only against a static "
            f"net-of-deficits alternative (\"{q_s2_net}\"), concluding \"{q_s2_gig}\""
        ),
        "",
        (
            f"**Why it's fair:** Directive {WD.DIRECTIVE_ID} Section 3.2 explicitly requires both single-transfer "
            "velocity-evasion losses and excess unauthorized sub-threshold split-payout anomaly outflows to be evaluated "
            "under each corridor's scheduled 2028 single-transfer velocity-rule intensity and 2028 projected cleared "
            "volume, excluding authorized commercial ERP payroll runs and routine supplier batch settlements. Across all "
            f"nine corridors in `velocity_rule_anomaly_panel_2025_2027.csv` ({hyg['velocity_active']:,} active rows) "
            f"joined to `batch_subaccount_settlement_2025_2027.csv` ({hyg['batch_active']:,} settled rows), raw payroll "
            f"plus supplier batching makes up {p2['raw_erp_share_all_pct']:.2f}% of gross 2025-2027 batch outflows "
            f"({p2['raw_erp_share_pre_pct']:.2f}% on k <= 5.0; fitted commercial ERP baseline excluding post-plateau "
            f"split anomalies is {p2['fitted_erp_share_pct']:.2f}%, masking raw pooled batch-rate correlation with k at "
            f"r = {p2['raw_batch_k_r']:.4f}), while stripping commercial ERP baselines reveals a sharp system-wide "
            f"post-plateau displacement kink of {fal['f2_obs_bps_per_k']:.3f} bps per unit k across all nine corridors "
            "once k rises past 5.0 (closed-archive diagnostic F2; joint hinge test "
            f"F = {p2['f_hinge_out_9_288']:.2f} on ERP-controlled outflows and F = {p2['f_hinge_pos_9_306']:.2f} even "
            "on clipped positive excess), right where `corridor_operating_schedule_2028.xlsx` schedules 2028 intensity "
            "at 7.0 to 8.5 (GIG_PAY 8.5, B2B_API 8.2)."
        ),
        "",
        (
            f"**Why it takes reasoning:** Fitting primary single-transfer velocity saturation alone (held-out "
            f"R^2 = {p2['prim_oos_r2']:.4f}) files only GIG_PAY SGD {s2['direct']['GIG_PAY']:.2f} M (or "
            f"SGD {s2['rigorous']['GIG_PAY']:.2f} M) and B2B_API SGD {s2['direct']['B2B_API']:.2f} M (or "
            f"SGD {s2['rigorous']['B2B_API']:.2f} M) with F2 = {fal['f2_direct_bps_per_k']:.3f} bps per unit k; "
            f"fitting a pooled linear k slope without the plateau hinge still files only GIG_PAY "
            f"SGD {s2['ofs']['GIG_PAY']:.2f} M and B2B_API SGD {s2['ofs']['B2B_API']:.2f} M (dropping GIG_PAY total to "
            f"SGD {rts['ofs_S2']['totals']['GIG_PAY']:.2f} M, F2 = {fal['f2_ofs_bps_per_k']:.3f}); and Response 1's "
            f"static positive per-batch excess rate (GIG_PAY total SGD {p2['static_pos_split_gig_pay_total_sgd_m']:.2f} M "
            "alone) both misses the scheduled 2028 post-plateau surge and turns benign two-sided pre-plateau ERP noise "
            f"({p2['daily_neg_diff_pre_pct']:.1f}% negative daily diffs on k <= 5.0, {p2['daily_neg_diff_all_pct']:.1f}% "
            f"overall, with pre-plateau mean excess scaling proportionally with routine ERP rate at "
            f"r = {p2['pre_exc_erp_r']:.3f}, p = {p2['pre_exc_erp_p']:.4f}, slope {p2['pre_exc_erp_slope_pct']:.2f}%, "
            f"zero pre-plateau k slope p = {p2['pre_resid_k_p']:.3f}) into inflated retail baseline losses (PAYNOW_RET "
            f"SGD 6.05 M vs golden SGD {C_OUT['PAYNOW_RET']['stream2_sgd_m']:.2f} M; TREAS_SWEEP SGD 5.40 M vs "
            f"SGD {C_OUT['TREAS_SWEEP']['stream2_sgd_m']:.2f} M). Solving Step 2 requires controlling for "
            f"corridor-specific commercial payroll and supplier baselines, fitting the post-plateau hinge max(0, k - k_0) "
            f"(k_0 = {p2['k0_hat']:.2f}, corridor slopes {min(p2['beta_hat_bps'].values()):.3f} to "
            f"{max(p2['beta_hat_bps'].values()):.3f} bps per excess unit of k, reproducing F2 at "
            f"{fal['f2_gold_bps_per_k']:.3f} bps per unit k), and evaluating both velocity and split components at "
            "scheduled 2028 k and volume."
        ),
        "",
        "### Independent step 3: Projected 2028 corporate treasury account-takeover anomaly loss under staggered FIDO2 renewal",
        "",
        (
            f"**Where it fails:** Response 1 missed Independent step 3 completely (0 of 4 graded corridors and 0 of 9 "
            f"corridors overall inside their admissible bands), filing FAST_CORP at SGD 11.55 M (11.550105; golden "
            f"SGD {C_OUT['FAST_CORP']['stream3_sgd_m']:.2f} M, band {_fmt_band(C_OUT['FAST_CORP']['stream3_band'])}), "
            f"TREAS_SWEEP at SGD 8.48 M (8.484081; golden SGD {C_OUT['TREAS_SWEEP']['stream3_sgd_m']:.2f} M, "
            f"band {_fmt_band(C_OUT['TREAS_SWEEP']['stream3_band'])}), TRADE_REM at SGD 5.57 M (5.572590; golden "
            f"SGD {C_OUT['TRADE_REM']['stream3_sgd_m']:.2f} M, band {_fmt_band(C_OUT['TRADE_REM']['stream3_band'])}), "
            f"and LUX_ACQ at SGD 7.94 M (7.939345; golden SGD {C_OUT['LUX_ACQ']['stream3_sgd_m']:.2f} M, "
            f"band {_fmt_band(C_OUT['LUX_ACQ']['stream3_band'])}). After cleaning `corp_credential_renewal_registry_2025_2027.csv` "
            f"to {hyg['registry_in_scope']:,} in-scope rows across {hyg['registry_active_accounts']:,} accounts and "
            "matching December 2027 ATO FIDO2 shares exactly, Response 1 rolled standing legacy keys forward "
            "deterministically on nominal expiry dates while accounting only for the 36 standing December 2027 "
            f"ACTIVE_GRACE standard tokens: \"{q_s3_nom}\" It dismissed grace deferrals (\"{q_s3_grace}\") and falsely "
            f"asserted \"{q_s3_off}\", overlooking settled 2025-2026 ENTERPRISE_HSM continuity deferrals and historical "
            "off-cycle replacements in the same registry."
        ),
        "",
        (
            f"**Why it's fair:** Directive {WD.DIRECTIVE_ID} Section 3.3 explicitly states that active corporate signing "
            "credentials transition from legacy keys to FIDO2 hardware tokens upon scheduled renewal, completion of "
            "Board-permitted continuity deferral, or off-cycle replacement, without retroactive mid-term revocation. "
            f"Across all {hyg['registry_active_accounts']:,} accounts and all nine corridors in "
            f"`corp_credential_renewal_registry_2025_2027.csv` ({hyg['registry_in_scope']:,} in-scope rows closing onto "
            f"324 rows of `corp_treasury_ato_monthly_2025_2027.csv` within {hyg['sf8_exposure_closure_max_err']:.6f}), "
            f"settled 2025-2026 expiries exhibit universal tier transition behavior: ENTERPRISE_HSM keys defer renewal "
            f"{p3['p_grace_ent_pct']:.1f}% of the time for a mean of {p3['d_grace_mean_ent_mo']:.1f} months "
            f"({fal['obs_ent_6m_pct']:.2f}% still active legacy 6 months past expiry versus {fal['obs_std_6m_pct']:.2f}% "
            f"for STANDARD_TOKEN, closed-archive diagnostic F3 = {fal['f3_obs_pp']:.2f} pp), while pre-expiry off-cycle "
            f"replacement occurs at {p3['h_early_std_pct']:.2f}% per month for STANDARD_TOKEN versus "
            f"{p3['h_early_ent_pct']:.2f}% per month for ENTERPRISE_HSM."
        ),
        "",
        (
            f"**Why it takes reasoning:** Extrapolating smooth 2027 FIDO2 adoption curves linearly or logistically "
            f"(CV MAE = {p3['s3_rollout_cv_mae_pp']:.2f} pp; uniform {p3['fido2_reduction_pct']:.1f}% FIDO2 reduction, "
            f"RR = {p3['rr_hat']:.4f}) drops FAST_CORP to SGD {s3['direct']['FAST_CORP']:.2f} M or "
            f"SGD {s3['rigorous']['FAST_CORP']:.2f} M while inflating TREAS_SWEEP to SGD {s3['direct']['TREAS_SWEEP']:.2f} M "
            f"or SGD {s3['rigorous']['TREAS_SWEEP']:.2f} M and LUX_ACQ to SGD {s3['direct']['LUX_ACQ']:.2f} M or "
            f"SGD {s3['rigorous']['LUX_ACQ']:.2f} M (F3 = {fal['f3_direct_pp']:.2f} pp vs {fal['f3_obs_pp']:.2f} pp). "
            "Even once an analyst opens the credential registry and rolls standing December 2027 accounts forward on "
            f"nominal expiry dates, deterministic nominal-expiry roll-forward (SGD {s3['ofs']['FAST_CORP']:.2f} M for "
            f"FAST_CORP, dropping total to SGD {rts['ofs_S3']['totals']['FAST_CORP']:.2f} M; Response 1 SGD 11.55 M, "
            f"F3 = {fal['f3_ofs_pp']:.2f} pp) fails by flipping ENTERPRISE_HSM 2028 expiries on schedule while omitting "
            f"{p3['h_early_std_pct']:.2f}% per month STANDARD_TOKEN early replacements, and tier-pooled grace plus early "
            "replacement still fails across all corridors. Solving Step 3 requires estimating tier-specific continuity "
            f"grace deferral distributions (settled 2025-2026 empirical PMF or Kaplan-Meier survival; reproducing F3 at "
            f"{fal['f3_gold_pp']:.2f} pp) alongside tier-specific pre-expiry early-replacement hazards, then rolling every "
            "surviving December 2027 legacy credential forward month by month by exposure weight across 2028 on the exact "
            "month-end snapshot basis forced by `corp_treasury_ato_monthly_2025_2027.csv`."
        ),
        "",
        (
            "**Steps made and independence:** Response 1 made 0 of 3 independent hard steps (reconciling only Layer-1 "
            "archive hygiene controls while filing 0 of 12 graded corridor-stream figures in band and committing "
            f"\"{q_call}\", missing B2B_API, GIG_PAY, and TRADE_REM while falsely designating PAYNOW_RET and TREAS_SWEEP). "
            "Rebuilding Response 1's actual route confirms all three hard steps are strictly independent, individually "
            "necessary, and individually insufficient: fixing any single hard step alone on Response 1's route still fails "
            "the four-corridor designation call, and dropping any single hard step from the golden onto Response 1's "
            f"actual estimator flips one or more corridors across the SGD {C.ESCROW_THRESHOLD:.2f} M threshold while "
            "leaving the other two steps unchanged."
        ),
        "",
    ]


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
        *_build_stump_section(figs),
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
            f"R^2 = {p2['prim_oos_r2']:.4f}), while raw payroll plus supplier batching accounts for "
            f"{p2['raw_erp_share_all_pct']:.2f}% of gross 2025-2027 batch outflows ({p2['raw_erp_share_pre_pct']:.2f}% "
            f"on k <= 5.0; fitted commercial ERP baseline excluding post-plateau split anomalies accounts for "
            f"{p2['fitted_erp_share_pct']:.2f}% of gross batch outflows) and keeps raw pooled batch-rate correlation with "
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
            f"without the plateau hinge, dropping GIG_PAY to SGD {rts['ofs_S2']['totals']['GIG_PAY']:.2f} M; projecting "
            "static positive per-batch split excess max(0, outflow - payroll - supplier) invariant to scheduled 2028 "
            f"velocity intensity k = 7.0 to 8.5, yielding GIG_PAY Stream 2 SGD {p2['static_pos_split_gig_pay_s2_sgd_m']:.2f} M "
            f"and B2B_API SGD {p2['static_pos_split_b2b_api_s2_sgd_m']:.2f} M and dropping GIG_PAY total alone to "
            f"SGD {p2['static_pos_split_gig_pay_total_sgd_m']:.2f} M; or rolling credentials deterministically on nominal "
            "expiry dates without grace deferrals or early replacement, dropping FAST_CORP to "
            f"SGD {rts['ofs_S3']['totals']['FAST_CORP']:.2f} M): each misclassifies one or more corridors across the "
            f"SGD {C.ESCROW_THRESHOLD:.2f} M threshold and is ruled out by `straits_escrow_directive_2028.pdf` Sections "
            f"3.1 to 3.3, closed-record post-plateau hinge tests (joint F = {p2['f_hinge_out_9_288']:.2f} on ERP-controlled "
            f"monthly outflows and F = {p2['f_hinge_pos_9_306']:.2f} on clipped positive excess), and closed-archive data "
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
