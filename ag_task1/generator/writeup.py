#!/usr/bin/env python3
"""Emit ag_task1/submission.md strictly from generator/figures.json in the 2026-12-07 v6 house style.

Enforced by construction:
- ## Tags block at top (not pasted).
- Zero markdown tables, zero em/en dashes, zero banned filler words, zero Critical Components.
- ## Final Recommendation: sentence 1 is pure call + rejected sleeves with zero digits; sentence 2 cites
  ONLY single-step figures at identical 2-decimal rounding (zero Combine net figures).
- ## Supplementary Questions: grouped under both golden deliverable files, 3 single-step asks (a.-f.).
- ## Step-by-Step: Independent step 1, Independent step 2, Independent step 3 (zero cross-step refs and
  zero R1-R6 tokens inside any step), each ending on Result:, followed by Combine.
- ## Alternative Answers / Paths: Valid routes: (6 routes) and Tempting wrong approaches: (2 routes).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")


def write_submission(figures_path=None, out_path=None):
    fig = json.load(open(figures_path or FIGURES_PATH, encoding="utf-8"))
    out_path = out_path or SUB_PATH

    order = fig["ranked_sleeves"]
    sls = fig["sleeves"]
    ctrl = fig["controls"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    rt = fig["routes"]
    vr = fig["variants"]
    cart = fig["cartesian"]
    app_r = fig["call_approved_ranked"]
    held = fig["call_held"]

    letters = "abcdef"

    def _fmt_ask(key, band_key, unit):
        lines = []
        for ch, sl in zip(letters, order):
            rec = sls[sl]
            lo, hi = rec[band_key]
            lines.append(
                f"   {ch}. {sl} ({rec['sleeve_name']}): {rec[key]:.2f}{unit} (band {lo:.2f}{unit} to {hi:.2f}{unit})."
            )
        return "\n".join(lines)

    def _fmt_res(key, band_key, unit):
        parts = []
        for sl in order:
            rec = sls[sl]
            lo, hi = rec[band_key]
            parts.append(f"`{sl}` {rec[key]:.2f}{unit} (band {lo:.2f}{unit} to {hi:.2f}{unit})")
        return ", ".join(parts[:-1]) + ", and " + parts[-1]

    oren = sls["OREN-VAL"]
    katt = sls["KATT-VOL"]
    jyll = sls["JYLL-QUAL"]
    nord = sls["NORD-MOM"]
    skag = sls["SKAG-REV"]
    balt = sls["BALT-CAR"]

    p1_nord = fp["s1"]["NORD-MOM"]
    p1_oren = fp["s1"]["OREN-VAL"]
    p2 = fp["s2"]
    p3_balt = fp["s3"]["by_sleeve"]["BALT-CAR"]
    p3_jyll = fp["s3"]["by_sleeve"]["JYLL-QUAL"]

    combine_str = ", ".join(
        f"`{sl}` {sls[sl]['net_active_return_pct']:+.2f}% per year "
        f"(gross {sls[sl]['s1_alpha_pct']:.2f}%, execution {sls[sl]['s2_exec_pct']:.2f}%, "
        f"short financing {sls[sl]['s3_borrow_pct']:.2f}%, margin {sls[sl]['margin_vs_hurdle_pp']:+.2f} pp)"
        for sl in order
    )

    body = f"""## Tags

Domain: Quantitative Finance (strategy backtesting evaluation)
Task type: Strategy Backtesting & Evaluation
Analysis type: Forecasting & Predictive Modeling

## Final Recommendation

Approve `{app_r[0]}`, `{app_r[1]}`, and `{app_r[2]}` for Nordhavn Systematic Capital live production deployment while holding `{held[0]}`, `{held[1]}`, and `{held[2]}` in research. Across the three independent component models, the approved sleeves preserve strong selection-adjusted gross active returns (`OREN-VAL` {oren['s1_alpha_pct']:.2f}%, `KATT-VOL` {katt['s1_alpha_pct']:.2f}%, `JYLL-QUAL` {jyll['s1_alpha_pct']:.2f}% versus `NORD-MOM` {nord['s1_alpha_pct']:.2f}%), manageable production execution costs (`OREN-VAL` {oren['s2_exec_pct']:.2f}%, `KATT-VOL` {katt['s2_exec_pct']:.2f}%, `JYLL-QUAL` {jyll['s2_exec_pct']:.2f}% versus `SKAG-REV` {skag['s2_exec_pct']:.2f}%), and low post-footprint short-leg financing costs (`OREN-VAL` {oren['s3_borrow_pct']:.2f}%, `KATT-VOL` {katt['s3_borrow_pct']:.2f}%, `JYLL-QUAL` {jyll['s3_borrow_pct']:.2f}% versus `BALT-CAR` {balt['s3_borrow_pct']:.2f}%).

## Supplementary Questions

### nsc_sleeve_deployment_review_2027.xlsx

Linked seven-tab valuation workbook connecting independent sleeve schedules for selection-adjusted gross active return, causal EUR 250 million execution cost, and post-footprint short-leg financing cost into the 2027 launch decision table, comparison chart, variant battery, and falsification diagnostics.

1. **Expected 2027 annualized gross active return (% per year) across all six sleeves:**
{_fmt_ask('s1_alpha_pct', 's1_band', '%')}

2. **Expected 2027 annualized execution and market-impact cost (% per year at EUR 250 million sleeve capital) across all six sleeves:**
{_fmt_ask('s2_exec_pct', 's2_band', '%')}

3. **Expected 2027 annualized short-leg stock-loan and mandatory recall financing cost (% per year across the EUR 250 million target short basket) across all six sleeves (six-sleeve equal-weight mean {fig['step3_port_avg_borrow_pct']:.2f}%, band {fig['step3_port_avg_band'][0]:.2f}% to {fig['step3_port_avg_band'][1]:.2f}%):**
{_fmt_ask('s3_borrow_pct', 's3_band', '%')}

### nsc_sleeve_deployment_manifest_2027.json

Order-management JSON deployment manifest listing the approved and held sleeve sets alongside each sleeve's approval status, expected 2027 gross active return, execution cost, short-leg financing cost, net active return, margin versus the 4.50 percent hurdle, and component sensitivity bands.

## Step-by-Step

### Independent step 1: Selection-adjusted 2027 expected gross active return

1. Load `sleeve_deployment_plan_2027.xlsx` (`Production_Deployment_2027`) and filter strictly on `status = PROPOSED_2027` to retain the {ctrl['active_sleeves']} eligible sleeves while excluding {ctrl['drafts_dropped']} superseded `DRAFT_2026` rows per `NSC_Sleeve_Deployment_Policy_2027.pdf` Section 1.1; set aside the three firm-wide overhead distractors (`office_facilities_sustainability_2026.pdf`, `copenhagen_vendor_market_data_invoices_2026.csv`, and `research_compute_cluster_usage_2026.xlsx`) per Section 1.2.
2. Load `research_backtest_trials_2017_2026.csv` ({ctrl['s1_trial_rows']:,} trial-months across {ctrl['s1_total_models']} candidate configurations and 120 monthly observations from January 2017 through December 2026) and `sleeve_champion_registry_2026.csv`, mapping {ctrl['s1_legacy_mapped']:,} pre-2024 legacy codes (`NSC-S1` through `NSC-S6`) through `sleeve_code_crosswalk.csv` per `NSC_Trading_Operations_Handbook_2026.pdf` Section 1.1.
3. For each sleeve's 120-month by M configuration return panel, separate the common monthly sleeve factor from idiosyncratic trial-level noise to estimate each sleeve's annualized idiosyncratic mean-error variance and true cross-configuration alpha dispersion (`NORD-MOM` spans {p1_nord['n_trials']} nearly orthogonal configurations with mean cross-trial correlation {p1_nord['rho_hat']:.3f} and Empirical Bayes shrinkage factor {p1_nord['shrinkage_B']:.3f}, pulling its raw champion from {p1_nord['raw_champ']:.2f}% down to {nord['s1_alpha_pct']:.2f}%; `OREN-VAL` spans {p1_oren['n_trials']} tightly correlated configurations with mean correlation {p1_oren['rho_hat']:.3f} and shrinkage factor {p1_oren['shrinkage_B']:.3f}, preserving {oren['s1_alpha_pct']:.2f}% from its {p1_oren['raw_champ']:.2f}% champion). By contrast, taking raw or 2%-Winsorized champion returns leaves `NORD-MOM` inflated at {rt['direct']['s1']['NORD-MOM']:.2f}% to {rt['rigorous']['s1']['NORD-MOM']:.2f}%, whereas applying a naive independent-trial multiple-testing haircut on raw M and total champion volatility crushes `OREN-VAL` down to {rt['ofs_S1']['s1']['OREN-VAL']:.2f}% (or {rt['over_S1']['s1']['OREN-VAL']:.2f}% at full extreme-value scaling).
4. Validate on five-block out-of-sample selected-champion excess return over the sleeve cross-sectional mean (selecting the winner on four contiguous two-year blocks and scoring its excess return on the held-out two-year block): covariance-aware Empirical Bayes reaches {fal['f1']['golden']:.3f} pp MAE versus {fal['f1']['direct']:.3f} pp direct, {fal['f1']['rigorous']:.3f} pp Winsorized champion, {fal['f1']['cutoff']:.3f} pp top-5 trial average, {fal['f1']['ofs']:.3f} pp raw-M independent haircut, and {fal['f1']['over']:.3f} pp full independent extreme-value haircut.

Result: Expected 2027 annualized gross active returns are {_fmt_res('s1_alpha_pct', 's1_band', '%')}.

### Independent step 2: Causal EUR 250 million 2027 execution and market-impact cost

1. Load `execution_parent_orders_2024_2026.csv` ({ctrl['s2_raw_orders']:,} raw rows), remove {ctrl['s2_dups_dropped']:,} exact duplicate `order_id` export replays to retain {ctrl['s2_clean_orders']:,} unique parent orders, standardize {ctrl['s2_slash_dates']:,} European slash (`DD/MM/YYYY`) trade dates to ISO format, and map {ctrl['s2_legacy_mapped']:,} Q1 2024 legacy sleeve codes via `sleeve_code_crosswalk.csv`.
2. Join `fund_capital_flows_2024_2026.csv` ({ctrl['s2_flow_days']:,} daily commingled-fund subscription and redemption records) one-to-one on standardized `trade_date` to compute daily exogenous external LP flow intensity (`abs(net_flow_eur_m) / fund_nav_eur_m`) alongside each order's participation rate (`order_notional_eur / adv_eur`), daily volatility, and quoted half-spread.
3. Fit the nonlinear Control Function execution impact model using linear, square-root, and quadratic daily external LP flow intensity (`abs(net_flow_eur_m) / fund_nav_eur_m`, its square root, and its square), `log(adv_eur)`, `log(daily_vol_bps)`, and sleeve indicators in the `log(pov)` first stage to isolate smart-router toxicity throttling (`v_hat`), then estimate second-stage arrival implementation shortfall with a volatility-scaled toxicity control term (`IS = c0 * half_spread + Y * daily_vol * pov^delta + gamma * daily_vol * v_hat`, equivalently volatility-normalized `IS / daily_vol`, giving `c0 = {p2['c0_cf']:.3f}`, structural impact coefficient `Y = {p2['Y_cf']:.3f}`, concave exponent `delta = {p2['delta_cf']:.3f}`). By contrast, observational nonlinear least squares without LP-flow identification (fixing concave exponent `delta = {p2['delta_ols']:.2f}`, as unconstrained three-parameter observational NLS collapses under smart-router throttling) yields an attenuated yet realistic positive slope (`Y_ols = {p2['Y_ols']:.3f}`), projecting `SKAG-REV` at only {rt['rigorous']['s2']['SKAG-REV']:.2f}% (and pilot carry at {rt['direct']['s2']['SKAG-REV']:.2f}%), whereas instrumenting linearly in participation (`delta = 1.0`) extrapolates `KATT-VOL`'s 10.0x capital scale-up linearly and explodes its execution cost to {rt['ofs_S2']['s2']['KATT-VOL']:.2f}% under linear-in-POV GMM (or {rt['over_S2']['s2']['KATT-VOL']:.2f}% under linear-in-POV 2SLS).
4. Scale each sleeve's historical parent order notionals proportionally from pilot capital to EUR 250.0 million (`target_aum_eur_m / pilot_aum_eur_m`), weight predicted 2027 implementation shortfall in basis points by 2027 scaled order notional, multiply by `planned_annual_turnover_2027` converting basis points to annualized percentage points per `NSC_Sleeve_Deployment_Policy_2027.pdf` Section 2.2, and verify on five held-out 2026 exogenous LP-flow quantile bins with cutpoints at {', '.join(str(q) for q in p2['f2_quantiles_pct'][:-1])}, and {p2['f2_quantiles_pct'][-1]} percent of 2026 flow intensity (F2 MAE {fal['f2']['golden']:.3f} bps versus {fal['f2']['direct']:.3f} bps pilot carry, {fal['f2']['rigorous']:.3f} bps constrained observational NLS, {fal['f2']['cutoff']:.3f} bps equal-weight observational NLS, {fal['f2']['ofs']:.3f} bps linear-in-POV GMM IV, and {fal['f2']['over']:.3f} bps linear-in-POV 2SLS).

Result: Expected 2027 annualized execution and market-impact costs are {_fmt_res('s2_exec_pct', 's2_band', '%')}.

### Independent step 3: Post-footprint 2027 short-leg stock-loan and mandatory recall financing cost

1. Load `prime_broker_borrow_invoices_2024_2026.csv` ({ctrl['s3_inv_raw']:,} raw rows), deduplicate {ctrl['s3_inv_dups_dropped']:,} exact `invoice_id` replays to keep {ctrl['s3_inv_clean']:,} unique monthly short-position records, and map {ctrl['s3_inv_legacy_mapped']:,} Q1 2024 legacy sleeve codes via `sleeve_code_crosswalk.csv`.
2. Left-join `prime_broker_recall_notices_2024_2026.csv` ({ctrl['s3_recall_notices']:,} mandatory recall and forced buy-in notices) one-to-one on `invoice_id` so every position-month records both ongoing annualized borrow fee (`12 * invoiced_borrow_fee_eur / short_notional_eur`, expressed as an annualized percentage) and forced recall buy-in cost (`12 * buyin_cost_eur / short_notional_eur`, expressed as an annualized percentage) per `NSC_Sleeve_Deployment_Policy_2027.pdf` Section 2.3.
3. Fit the two-part specialness-boundary model across the dense historical utilization support ({ctrl['s3_u_min_pct']:.1f}% to {ctrl['s3_u_max_pct']:.1f}%): a piecewise spline for ongoing invoiced borrow fees plus a kinked-logit monthly mandatory recall probability model paired with conditional buy-in penalty severity, showing sharp escalation past roughly {fig['s3_kink_pct']:.0f}% stock-loan utilization where mid-month recalls censor ongoing borrow invoices. Compute each target equity's 2027 post-footprint market utilization from `stock_loan_availability_2026.csv` and `target_short_baskets_2027.csv` (`(market_borrowed_ex_nsc_eur_m + target_short_notional_eur_m) / lendable_supply_eur_m`): `BALT-CAR` shifts from {p3_balt['wmean_u_pilot_pct']:.1f}% pilot utilization to {p3_balt['wmean_u_2027_pct']:.1f}% post-footprint utilization (ongoing borrow fee {p3_balt['ongoing_inv_2027_pct']:.2f}% plus recall buy-in drag {p3_balt['recall_buyin_2027_pct']:.2f}% equals {balt['s3_borrow_pct']:.2f}% under unrounded component arithmetic), while `JYLL-QUAL` moves from {p3_jyll['wmean_u_pilot_pct']:.1f}% to {p3_jyll['wmean_u_2027_pct']:.1f}% (safely below the specialness boundary at {jyll['s3_borrow_pct']:.2f}%). By contrast, pilot utilization carry leaves `BALT-CAR` at {rt['direct']['s3']['BALT-CAR']:.2f}%, fitting ongoing borrow invoices alone puts `BALT-CAR` at {rt['rigorous']['s3']['BALT-CAR']:.2f}% (adding the pooled general-collateral average recall drag below {fig['s3_f3_thresh_pct']:.0f}% utilization gives {rt['ofs_S3']['s3']['BALT-CAR']:.2f}%), and linear utilization OLS on total cost puts `BALT-CAR` at {rt['cutoff']['s3']['BALT-CAR']:.2f}%.
4. Weight stock-level predicted 2027 total financing rates by `short_weight` across all 30 equities per sleeve and validate on held-out 2026 high-utilization bins (utilization >= {fig['s3_f3_thresh_pct']:.0f}%, F3 MAE {fal['f3']['golden']:.3f} pp versus {fal['f3']['direct']:.3f} pp pilot carry, {fal['f3']['rigorous']:.3f} pp invoice-only spline, {fal['f3']['ofs']:.3f} pp flat-recall spline, and {fal['f3']['cutoff']:.3f} pp linear utilization).

Result: Expected 2027 annualized short-leg financing costs are {_fmt_res('s3_borrow_pct', 's3_band', '%')} (six-sleeve equal-weight mean {fig['step3_port_avg_borrow_pct']:.2f}%, band {fig['step3_port_avg_band'][0]:.2f}% to {fig['step3_port_avg_band'][1]:.2f}%).

### Combine

Subtract each sleeve's Step 2 execution cost and Step 3 short-leg financing cost from its Step 1 gross active return using unrounded component arithmetic per `NSC_Sleeve_Deployment_Policy_2027.pdf` Section 2 (`Net = Gross_Alpha - Execution_Cost - Short_Financing_Cost`) and compare against the inclusive 4.50% launch hurdle: {combine_str}. Three sleeves (`OREN-VAL`, `KATT-VOL`, and `JYLL-QUAL`) clear 4.50% by at least +{fig['min_clearance_pp']:.2f} pp and are approved for 2027 live production deployment; three sleeves (`NORD-MOM`, `SKAG-REV`, and `BALT-CAR`) fall below 4.50% by at least {fig['min_hold_clearance_pp']:.2f} pp and remain held in research. Across all {cart['n_combos']:,} Cartesian combinations of the 16 Step 1, 15 Step 2, and 15 Step 3 blind estimators, {cart['n_flips']} flip any sleeve's deployment call (minimum Cartesian clearance {cart['min_margin_pp']:.2f} pp).

## Alternative Answers / Paths

Valid routes:
- REML Normal-Normal hierarchical Empirical Bayes for Step 1 (`V_S1_eb_reml`): places `NORD-MOM` at {vr['V_S1_eb_reml']['s1']['NORD-MOM']:.2f}% and `OREN-VAL` at {vr['V_S1_eb_reml']['s1']['OREN-VAL']:.2f}%, approving the same three sleeves (`OREN-VAL`, `KATT-VOL`, `JYLL-QUAL`).
- Ten-block Combinatorial Purged Cross-Validation re-selection for Step 1 (`V_S1_cv_cpcv10_5`): places `NORD-MOM` at {vr['V_S1_cv_cpcv10_5']['s1']['NORD-MOM']:.2f}% and `OREN-VAL` at {vr['V_S1_cv_cpcv10_5']['s1']['OREN-VAL']:.2f}%, keeping the exact same approval set.
- Empirical-Bayes-recentered three-month circular multivariate block bootstrap Winner's Curse debiasing for Step 1 (`V_S1_boot_mbb3`, centering simulated candidate means at `mu_bar + sqrt(B_shrink) * (ann - mu_bar)` across {fig['s1_boot_mbb3_n']} resamples with fixed seed `{fig['s1_boot_seed_base']} + len(sleeve_code)`, invariant across alternative seeds): places `NORD-MOM` at {vr['V_S1_boot_mbb3']['s1']['NORD-MOM']:.2f}% and `OREN-VAL` at {vr['V_S1_boot_mbb3']['s1']['OREN-VAL']:.2f}%, keeping the exact same approval set.
- Two-step nonlinear GMM using separate LP subscription and redemption flow instruments for Step 2 (`V_S2_gmm_subred`): places `SKAG-REV` at {vr['V_S2_gmm_subred']['s2']['SKAG-REV']:.2f}% and `KATT-VOL` at {vr['V_S2_gmm_subred']['s2']['KATT-VOL']:.2f}%, keeping the exact same approval set.
- Nonparametric 20-bin exogenous LP-flow Wald estimator for Step 2 (`V_S2_wald_bins20`): places `SKAG-REV` at {vr['V_S2_wald_bins20']['s2']['SKAG-REV']:.2f}% and `KATT-VOL` at {vr['V_S2_wald_bins20']['s2']['KATT-VOL']:.2f}%, keeping the exact same approval set.
- Joint piecewise-hinge total short-financing regression on invoice plus recall cost for Step 3 (`V_S3_joint_profile_hinge`, matching the joint robust corner `V_JOINT_robust` across all {cart['n_combos']:,} Cartesian combinations with zero flips): places `BALT-CAR` at {vr['V_S3_joint_profile_hinge']['s3']['BALT-CAR']:.2f}% and `JYLL-QUAL` at {vr['V_S3_joint_profile_hinge']['s3']['JYLL-QUAL']:.2f}%, approving `OREN-VAL`, `KATT-VOL`, and `JYLL-QUAL`.

Tempting wrong approaches:
- Standard rigorous workflow using 2%-Winsorized full-sample champion gross returns, constrained observational square-root nonlinear least squares on parent execution orders (`delta = {p2['delta_ols']:.2f}`, yielding a realistic positive attenuated impact slope), and a post-footprint nonlinear borrow-invoice spline omitting forced recall buy-ins: approves all six sleeves (`NORD-MOM` {rt['rigorous']['net']['NORD-MOM']:.2f}%, `SKAG-REV` {rt['rigorous']['net']['SKAG-REV']:.2f}%, `BALT-CAR` {rt['rigorous']['net']['BALT-CAR']:.2f}%). Ruled out by standard multiple-testing practice on `NORD-MOM` (`M = {p1_nord['n_trials']}`, mean correlation {p1_nord['rho_hat']:.3f}, where {fig['s1_nord_noise_share_pct']:.1f}% of cross-model variance is sampling noise), strong smart-router endogeneity in parent execution orders (`excluded-IV F = {p2['first_stage_iv_f']:,.1f}`, Control Function Hausman `t = {p2['cf_hausman_t']:.1f}`), and `NSC_Sleeve_Deployment_Policy_2027.pdf` Section 2.3 explicitly requiring both ongoing stock-loan borrow fees and forced mandatory recall buy-in charges, corroborated by composite out-of-time falsification F1-F3 ({fal['composite']['rigorous']:.2f}x versus 1.00x golden; `F1` {fal['f1']['rigorous']:.3f} vs {fal['f1']['golden']:.3f} pp, `F2` {fal['f2']['rigorous']:.3f} vs {fal['f2']['golden']:.3f} bps, `F3` {fal['f3']['rigorous']:.3f} vs {fal['f3']['golden']:.3f} pp).
- Over-simplified multiple-testing and linear-impact correction applying a raw-M independent-trial haircut without cross-trial correlation alongside causal linear-in-participation 2SLS (`delta = 1.0`, holding Step 3 at golden): falsely holds `OREN-VAL` ({rt['over_S1']['net']['OREN-VAL']:.2f}% net under Step 1 over-correction) and `KATT-VOL` ({rt['over_S2']['net']['KATT-VOL']:.2f}% net under Step 2 linear-in-POV 2SLS). Ruled out by standard correlation-adjusted multiple-testing practice (`OREN-VAL` spans {p1_oren['n_trials']} highly collinear trials at mean correlation {p1_oren['rho_hat']:.3f}, not independent draws) and direct rejection of linear market impact (`delta = {p2['delta_cf']:.3f}`, rejecting `delta = 1.0` at `t = {p2['delta_eq_1_t']:.1f}`), corroborated by `F1` ({fal['f1']['over']:.3f} vs {fal['f1']['golden']:.3f} pp) and `F2` ({fal['f2']['over']:.3f} vs {fal['f2']['golden']:.3f} bps across the five 2026 exogenous LP-flow quantile bins at {', '.join(str(q) for q in p2['f2_quantiles_pct'][:-1])}, and {p2['f2_quantiles_pct'][-1]} percent, two-step mean {fig['over_s1_s2_mean']:.2f}x versus 1.00x golden).
"""

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"Wrote {out_path} ({len(body):,} bytes).")


if __name__ == "__main__":
    write_submission()
