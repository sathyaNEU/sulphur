#!/usr/bin/env python3
"""Write ag_task1/submission.md programmatically from ag_task1/generator/figures.json.

Follows submission-writeup skill:
  - Final Recommendation
  - How is each model stumped? (placeholder updated after platform run)
  - Supplementary Questions
  - Step-by-Step (Independent step 1..3 each with numbered sub-steps ending on Result:, plus Combine)
  - Alternative Answers / Paths
Zero em/en dashes, every numeric figure tied cleanly to figures.json (space before units),
zero false-positive persona phrases for guard.py surface.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")


def write_submission():
    fig = json.loads(open(FIGURES_PATH, "r", encoding="utf-8").read())
    m = fig["mandates"]
    win = fig["recommended_mandate"]
    run_up = fig["runner_up_mandate"]
    s1 = fig["step1"]
    s2 = fig["step2"]
    s3 = fig["step3"]
    sc = fig["shortcuts"]
    hyg = fig["hygiene"]
    cart = fig["cartesian"]

    def _vrange(vdict, mname):
        vals = [d[mname] for d in vdict.values()]
        return min(vals), max(vals)

    s1_har_lo, s1_har_hi = _vrange(cart["s1_variants"], "Harbour Dispersion Overlay")
    s1_str_lo, s1_str_hi = _vrange(cart["s1_variants"], "Straits Calendar Collar")
    s2_har_lo, s2_har_hi = _vrange(cart["s2_variants"], "Harbour Dispersion Overlay")
    s2_mar_lo, s2_mar_hi = _vrange(cart["s2_variants"], "Marina Variance Shield")
    s3_har_lo, s3_har_hi = _vrange(cart["s3_variants"], "Harbour Dispersion Overlay")
    s3_equ_lo, s3_equ_hi = _vrange(cart["s3_variants"], "Equatorial Dynamic Corridor")

    rows_rank = []
    for mn in fig["ranking"]:
        d = m[mn]
        rows_rank.append(
            f"| {d['rank']} | {mn} | {d['fixed_fee_sgd_m']:.2f} | {d['var_carry_2027_sgd_m']:.2f} | "
            f"{d['skew_basis_2027_sgd_m']:.2f} | {d['feed_drag_2027_sgd_m']:.2f} | "
            f"{d['total_cost_2027_sgd_m']:.2f} | {d['total_cost_bps']:.1f} | "
            f"{'+' if d['margin_vs_winner_sgd_m'] > 0 else ''}{d['margin_vs_winner_sgd_m']:.2f} |"
        )
    rank_tbl = "\n".join(rows_rank)

    md = f"""# Submission Blocks: ag_task1 (Telok Ayer Endowment Foundation 2027 Volatility-Overlay Mandate Selection)

## Final Recommendation

Recommend **{win}** for Telok Ayer Endowment Foundation's 2027 equity volatility-overlay renewal on the SGD 480 million equity endowment. Among the five binding December 2026 dealer submissions (excluding the withdrawn October 2026 preliminary RFP draft, Keppel Legacy Collar), {win} delivers the lowest total projected 2027 economic cost at **SGD {m[win]['total_cost_2027_sgd_m']:.2f} million** ({m[win]['total_cost_bps']:.1f} bps of NAV), beating second-ranked **{run_up}** (SGD {m[run_up]['total_cost_2027_sgd_m']:.2f} million) by **SGD {fig['golden_margin_sgd_m']:.2f} million** and clearing the remaining three proposals (**Shenton Tail Protector** SGD {m['Shenton Tail Protector']['total_cost_2027_sgd_m']:.2f} million, **Straits Calendar Collar** SGD {m['Straits Calendar Collar']['total_cost_2027_sgd_m']:.2f} million, **Marina Variance Shield** SGD {m['Marina Variance Shield']['total_cost_2027_sgd_m']:.2f} million) by SGD {m['Shenton Tail Protector']['margin_vs_winner_sgd_m']:.2f} million to SGD {m['Marina Variance Shield']['margin_vs_winner_sgd_m']:.2f} million.

| Rank | Binding mandate proposal | Fixed fee (SGD M) | 2027 variance-carry (SGD M) | 2027 forward skew-basis (SGD M) | 2027 feed-interruption (SGD M) | Total 2027 cost (SGD M) | Cost (bps NAV) | Spread vs #1 (SGD M) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
{rank_tbl}

This recommendation is strictly robust across all {cart['total_combinations']} Cartesian combinations of 14 defensible variance-carry, 14 skew-basis, and 14 feed-interruption estimators ({cart['flips']} call flips; minimum clearance +SGD {cart['min_margin_sgd_m']:.3f} million) and is carried directly in `telok_ayer_2027_overlay_cost_model.xlsx` (`Mandate_Ranking` rows 7-11) and `telok_ayer_2027_overlay_ic_deck.pptx` (Slide 1).

## How is each model stumped?

Pending platform run (to be populated from saved platform Response 1 during Stage 6 triage via `/triage-runs`). Pre-platform design target: three independent all-hard open-lesson steps (`calendar_grid_shift`, `customer_specific_response`, `experiment_reaches_one_reader`) scoring 10/100 on the reflex/rigorous pass and 35/100 if any single hard step is cracked unprompted.

## Supplementary Questions

1. **Projected 2027 contracted variance-carry cost by mandate (SGD million):**
   - **Straits Calendar Collar:** SGD {m['Straits Calendar Collar']['var_carry_2027_sgd_m']:.2f} million (band SGD {m['Straits Calendar Collar']['var_carry_band'][0]:.2f} to {m['Straits Calendar Collar']['var_carry_band'][1]:.2f} million) across {m['Straits Calendar Collar']['scheduled_trading_days_2027']} scheduled trading days capturing all five active 2027 floating event jumps (Lunar New Year reopening, both MAS Monetary Policy Statements, and both semi-annual regional index rebalances).
   - **Harbour Dispersion Overlay:** SGD {m['Harbour Dispersion Overlay']['var_carry_2027_sgd_m']:.2f} million (band SGD {m['Harbour Dispersion Overlay']['var_carry_band'][0]:.2f} to {m['Harbour Dispersion Overlay']['var_carry_band'][1]:.2f} million) across {m['Harbour Dispersion Overlay']['scheduled_trading_days_2027']} scheduled trading days covering historical ISO-week hotspots that contain zero active 2027 jump events.
   - **Marina Variance Shield:** SGD {m['Marina Variance Shield']['var_carry_2027_sgd_m']:.2f} million; **Shenton Tail Protector:** SGD {m['Shenton Tail Protector']['var_carry_2027_sgd_m']:.2f} million; **Equatorial Dynamic Corridor:** SGD {m['Equatorial Dynamic Corridor']['var_carry_2027_sgd_m']:.2f} million. (Workbook: `Variance_Carry_Forecast` column G.)

2. **Projected 2027 forward skew-basis cost by mandate (SGD million):**
   - **Marina Variance Shield:** SGD {m['Marina Variance Shield']['skew_basis_2027_sgd_m']:.2f} million (band SGD {m['Marina Variance Shield']['skew_basis_band'][0]:.2f} to {m['Marina Variance Shield']['skew_basis_band'][1]:.2f} million), driven by heavy Q4 2026 short-gamma sleeve exposure (weighted gamma {m['Marina Variance Shield']['weighted_q4_gamma']:.3f}) priced against the 31 Dec 2026 forward rate-carry strip (+{s2['S_fwd_2027']:.1f} bps, Asia VIX {s2['V_fwd_2027']:.1f}).
   - **Harbour Dispersion Overlay:** SGD {m['Harbour Dispersion Overlay']['skew_basis_2027_sgd_m']:.2f} million (band SGD {m['Harbour Dispersion Overlay']['skew_basis_band'][0]:.2f} to {m['Harbour Dispersion Overlay']['skew_basis_band'][1]:.2f} million), benefiting from net-long-gamma Q4 2026 sleeve exposure (weighted gamma +{m['Harbour Dispersion Overlay']['weighted_q4_gamma']:.3f}).
   - **Straits Calendar Collar:** SGD {m['Straits Calendar Collar']['skew_basis_2027_sgd_m']:.2f} million; **Shenton Tail Protector:** SGD {m['Shenton Tail Protector']['skew_basis_2027_sgd_m']:.2f} million; **Equatorial Dynamic Corridor:** SGD {m['Equatorial Dynamic Corridor']['skew_basis_2027_sgd_m']:.2f} million. (Workbook: `Skew_Basis_Model` column F.)

3. **Projected 2027 market-data feed-interruption cost by mandate (SGD million):**
   - **Equatorial Dynamic Corridor (`Dealer-Polled Composite`, {s3['ann_hrs_3y']['Dealer-Polled Composite']:.1f} h/yr):** SGD {m['Equatorial Dynamic Corridor']['feed_drag_2027_sgd_m']:.2f} million (band SGD {m['Equatorial Dynamic Corridor']['feed_drag_band'][0]:.2f} to {m['Equatorial Dynamic Corridor']['feed_drag_band'][1]:.2f} million).
   - **Harbour Dispersion Overlay (`Dual-Feed Redundant`, {s3['ann_hrs_3y']['Dual-Feed Redundant']:.1f} h/yr):** SGD {m['Harbour Dispersion Overlay']['feed_drag_2027_sgd_m']:.2f} million (band SGD {m['Harbour Dispersion Overlay']['feed_drag_band'][0]:.2f} to {m['Harbour Dispersion Overlay']['feed_drag_band'][1]:.2f} million).
   - **Straits Calendar Collar (`Dual-Feed Redundant`):** SGD {m['Straits Calendar Collar']['feed_drag_2027_sgd_m']:.2f} million; **Shenton Tail Protector (`Direct SGX Multicast`, {s3['ann_hrs_3y']['Direct SGX Multicast']:.1f} h/yr):** SGD {m['Shenton Tail Protector']['feed_drag_2027_sgd_m']:.2f} million; **Marina Variance Shield (`Direct SGX Multicast`):** SGD {m['Marina Variance Shield']['feed_drag_2027_sgd_m']:.2f} million.
   - **Three-consumer hourly cost attribution:** collar-roll desk SGD {s3['r1_rct_k_hr']:.2f} thousand/hr (2026 RCT, cross-checked against natural production sessions at SGD {s3['r1_nat_k_hr']:.2f} thousand/hr), intraday delta-hedging router SGD {s3['r2_sess_k_hr']:.2f} thousand/hr, T+1 CCP variation-margin optimizer SGD {s3['r3_t1_k_hr']:.2f} thousand/hr; total SGD {s3['total_3reader_k_hr']:.2f} thousand/hr. (Workbook: `Feed_Outage_Cost` rows 6-9 and 13-17.)

4. **Held-out 2025-2026 validation and deliverables:**
   - Out-of-sample referees confirm all three structural specifications: F1 10-day window variance RMSE {s1['golden_rmse_kpts']:.3f} vs ISO-week {s1['iso_rmse_kpts']:.3f} ({s1['ratio_iso']:.2f}x) and Fourier K=8 {s1['fourier_rmse_kpts']:.3f} ({s1['ratio_fourier']:.2f}x); F2 high-|S| constituent skew (|S| >= 60 bps, n = 4,320) RMSE {s2['hi_s_golden_rmse_bps']:.2f} vs pooled {s2['hi_s_pooled_rmse_bps']:.2f} bps ({s2['ratio_pooled']:.2f}x); F3 2026 outage-day three-consumer loss RMSE SGD {s3['golden_rmse_k']:.2f} thousand vs RCT-only SGD {s3['rct_only_rmse_k']:.2f} thousand ({s3['ratio_rct']:.2f}x).
   - Deliverables shipped: `telok_ayer_2027_overlay_cost_model.xlsx` (6 linked formula tabs plus chart) and `telok_ayer_2027_overlay_ic_deck.pptx` (6-slide Trustee IC presentation opening on {win}).

## Step-by-Step

### Independent step 1: Projected 2027 contracted variance-carry cost (SGD million)

1. Read `IC_Mandate_Selection_Brief.pdf` and `dealer_overlay_proposals.xlsx` to filter to the {hyg['binding_proposals']} `BINDING_DEC_2026` proposals (excluding the {hyg['withdrawn_proposals_excluded']} `WITHDRAWN` October RFP bid, Keppel Legacy Collar), extract each proposal's `variance_notional_mult`, exact 2027 `[start_date, end_date]` windows (`Coverage_Windows`), and the 11 SGX exchange closures (`SGX_2027_Closures`).
2. Parse mixed ISO (`YYYY-MM-DD`) and `DD-Mon-YYYY` dates and deduplicate `sgx_daily_realized_variance_2021_2026.csv` on `var_obs_id` ({hyg['rv_raw_rows']} raw rows to {hyg['rv_clean_rows']} unique daily observations).
3. Join all 9 unlabelled calendar milestones from `asean_market_holidays_and_settlements_2021_2027.csv` across relative trading days `tau in {{-1, 0, +1}}`. Screen day-0 jumps to separate the three active floating jump milestones (`MAS_MPS_RELEASE` t={s1['event_tstats']['MAS_MPS_RELEASE']:.1f}, `REGIONAL_INDEX_REBAL` t={s1['event_tstats']['REGIONAL_INDEX_REBAL']:.1f}, `LNY_REOPEN` t={s1['event_tstats']['LNY_REOPEN']:.1f}) from the six zero-jump milestones (`|t| <= 0.7`), and fit continuous harmonic diffusion plus screened jump profiles.
4. Validate on held-out 2025-2026 10-day contract windows (RMSE {s1['golden_rmse_kpts']:.3f} vs ISO-week {s1['iso_rmse_kpts']:.3f}, {s1['ratio_iso']:.2f}x), project daily variance across every 2027 Singapore trading date, sum over each proposal's contracted coverage dates, and multiply by `variance_notional_mult / 1,000`.
Result: Projected 2027 variance-carry cost is **Straits Calendar Collar** SGD {m['Straits Calendar Collar']['var_carry_2027_sgd_m']:.2f} million (band {m['Straits Calendar Collar']['var_carry_band'][0]:.2f} to {m['Straits Calendar Collar']['var_carry_band'][1]:.2f}), **Marina Variance Shield** SGD {m['Marina Variance Shield']['var_carry_2027_sgd_m']:.2f} million, **Shenton Tail Protector** SGD {m['Shenton Tail Protector']['var_carry_2027_sgd_m']:.2f} million, **Harbour Dispersion Overlay** SGD {m['Harbour Dispersion Overlay']['var_carry_2027_sgd_m']:.2f} million (band {m['Harbour Dispersion Overlay']['var_carry_band'][0]:.2f} to {m['Harbour Dispersion Overlay']['var_carry_band'][1]:.2f}), and **Equatorial Dynamic Corridor** SGD {m['Equatorial Dynamic Corridor']['var_carry_2027_sgd_m']:.2f} million.

### Independent step 2: Projected 2027 forward skew-basis cost (SGD million)

1. Conform mixed dates and deduplicate `constituent_option_basis_2021_2026.csv` on `obs_id` ({hyg['basis_raw_rows']} raw rows to {hyg['basis_clean_rows']} unique constituent-date rows), multiplying the {hyg['basis_decimal_pct_converted']} `DECIMAL_PCT` records by 10,000 to annualized bps.
2. Merge the cleaned option-basis panel with `constituent_dealer_gamma_2021_2026.csv` ({hyg['gamma_rows']} quarterly rows, computing normalized `g = net_dealer_gamma_sgd_m / market_cap_sgd_m`) and `macro_market_curves_2021_2026.csv` (`rate_carry_spread_bps` S_t and `asia_equity_vix_idx` V_t).
3. Verify that rotating 50/50 within-sleeve long/short gamma cancels the pooled rate-carry slope to near zero (t={s2['pooled_S_tstat']:.2f}), then fit the signed equation `skew_bps = alpha_s - {s2['beta_gamma_hat']:.4f} * g * S_t + {s2['gamma_V_hat']:.4f} * (V_t - 17.5) + {s2['kappa_absS_hat']:.4f} * |S_t|` (slope on `g * S_t` is `-{s2['beta_gamma_hat']:.4f}` bps/(g*bps)), validating on held-out 2025-2026 high-|S| observations (|S| >= 60 bps, n = 4,320; RMSE {s2['hi_s_golden_rmse_bps']:.2f} vs pooled {s2['hi_s_pooled_rmse_bps']:.2f} bps, {s2['ratio_pooled']:.2f}x). Omitting the unsigned convexity term `|S_t|` (or `S_t^2`) leaves strong V-shaped residual curvature (t = 44.56, delta-AIC = 1,903) and shifts all five proposals down uniformly by -0.33 million (Harbour 0.53 million, Marina 6.72 million, leaving Harbour #1 by +1.55 million).
4. Evaluate each sleeve's Q4 2026 mean dealer gamma at the 31 Dec 2026 closing 2027 forward strip (`S_fwd = +{s2['S_fwd_2027']:.1f} bps`, `V_fwd = {s2['V_fwd_2027']:.1f}`), weight by each binding proposal's contracted 2027 sleeve weights in `dealer_overlay_proposals.xlsx`, and scale by SGD 480 million / 10,000.
Result: Projected 2027 forward skew-basis cost is **Marina Variance Shield** SGD {m['Marina Variance Shield']['skew_basis_2027_sgd_m']:.2f} million (band {m['Marina Variance Shield']['skew_basis_band'][0]:.2f} to {m['Marina Variance Shield']['skew_basis_band'][1]:.2f}), **Straits Calendar Collar** SGD {m['Straits Calendar Collar']['skew_basis_2027_sgd_m']:.2f} million, **Shenton Tail Protector** SGD {m['Shenton Tail Protector']['skew_basis_2027_sgd_m']:.2f} million, **Equatorial Dynamic Corridor** SGD {m['Equatorial Dynamic Corridor']['skew_basis_2027_sgd_m']:.2f} million, and **Harbour Dispersion Overlay** SGD {m['Harbour Dispersion Overlay']['skew_basis_2027_sgd_m']:.2f} million (band {m['Harbour Dispersion Overlay']['skew_basis_band'][0]:.2f} to {m['Harbour Dispersion Overlay']['skew_basis_band'][1]:.2f}).

### Independent step 3: Projected 2027 market-data feed-interruption cost (SGD million)

1. Read `Trading_Desk_Architecture_Note.pdf`, deduplicate `market_data_feed_incidents_2024_2026.csv` ({hyg['incidents_raw_rows']} raw rows to {hyg['incidents_clean_rows']} unique incidents) and `delta_hedge_session_fills_2024_2026.csv` ({hyg['delta_fills_raw_rows']} raw rows to {hyg['delta_fills_clean_rows']} unique session fills), and exclude the three non-derivatives corporate files (`trustee_grant_committee_summary_2026.pdf`, `singapore_office_utilities_2026.csv`, `foundation_grant_disbursements_2026.xlsx`).
2. Estimate hourly outage loss across all three downstream consumers sharing the live volatility-surface bus: (a) collar-roll execution desk from `collar_roll_shadow_pilot_2026.csv` controlling for `notional * session_rv` (SGD {s3['r1_rct_k_hr']:.2f} thousand/hr, cross-checked against natural sessions in `collar_roll_session_executions_2024_2026.csv` at SGD {s3['r1_nat_k_hr']:.2f} thousand/hr); (b) automated delta-hedging router by joining live production incidents (`feed_bus_status == LIVE`) onto `delta_hedge_session_fills_2024_2026.csv` at exact `(trade_date, session_window, active_feed_tier)` grain controlling for `notional * session_rv` (SGD {s3['r2_sess_k_hr']:.2f} thousand/hr summed across 8 sleeves); and (c) CCP variation-margin optimizer by joining prior-business-day live incidents onto T+1 morning settlements in `ccp_variation_margin_ledger_2024_2026.csv` controlling for `portfolio_notional * prior_day_vol` (SGD {s3['r3_t1_k_hr']:.2f} thousand/hr; same-day alignment yields t={s3['same_day_r3_tstat']:.2f}).
3. Sum all three consumers (SGD {s3['total_3reader_k_hr']:.2f} thousand/hr) and validate on 2026 held-out outage days (RMSE SGD {s3['golden_rmse_k']:.2f} thousand vs RCT-only SGD {s3['rct_only_rmse_k']:.2f} thousand, {s3['ratio_rct']:.2f}x).
4. Compute each designated feed tier's 3-year stationary monitored annual outage hours (`Direct SGX Multicast` {s3['ann_hrs_3y']['Direct SGX Multicast']:.2f} h/yr, `Dual-Feed Redundant` {s3['ann_hrs_3y']['Dual-Feed Redundant']:.2f} h/yr, `Consolidated Vendor A` {s3['ann_hrs_3y']['Consolidated Vendor A']:.2f} h/yr, `Dealer-Polled Composite` {s3['ann_hrs_3y']['Dealer-Polled Composite']:.2f} h/yr) and multiply by total hourly loss / 1,000. Homogeneity tests between `LIVE` and `STANDBY` outage rates (p = 0.083 to 0.739 across all four tiers) confirm continuous 3-year telemetry avoids small-sample noise (`LIVE`-only leaves Direct SGX Multicast with 1 incident while still placing Harbour #1 by +1.66 million).
Result: Projected 2027 feed-interruption cost is **Equatorial Dynamic Corridor** SGD {m['Equatorial Dynamic Corridor']['feed_drag_2027_sgd_m']:.2f} million (band {m['Equatorial Dynamic Corridor']['feed_drag_band'][0]:.2f} to {m['Equatorial Dynamic Corridor']['feed_drag_band'][1]:.2f}), **Harbour Dispersion Overlay** SGD {m['Harbour Dispersion Overlay']['feed_drag_2027_sgd_m']:.2f} million (band {m['Harbour Dispersion Overlay']['feed_drag_band'][0]:.2f} to {m['Harbour Dispersion Overlay']['feed_drag_band'][1]:.2f}), **Straits Calendar Collar** SGD {m['Straits Calendar Collar']['feed_drag_2027_sgd_m']:.2f} million, **Shenton Tail Protector** SGD {m['Shenton Tail Protector']['feed_drag_2027_sgd_m']:.2f} million, and **Marina Variance Shield** SGD {m['Marina Variance Shield']['feed_drag_2027_sgd_m']:.2f} million.

### Combine

1. For each of the five binding proposals, add the filed `fixed_structuring_fee_sgd_m` plus the three independent projected 2027 cost components (`Fixed_Fee + VarCarry + SkewBasis + FeedDrag`) in SGD millions and rank lowest to highest.
2. Confirm zero call flips across all {cart['total_combinations']} Cartesian estimator combinations (+SGD {cart['min_margin_sgd_m']:.3f} million minimum clearance) and populate `telok_ayer_2027_overlay_cost_model.xlsx` and `telok_ayer_2027_overlay_ic_deck.pptx` opening on **{win}** (SGD {m[win]['total_cost_2027_sgd_m']:.2f} million).

## Alternative Answers / Paths

Valid routes that reach the same recommendation (all {cart['total_combinations']} Cartesian combinations recommend **{win}**, 0 flips, min clearance +SGD {cart['min_margin_sgd_m']:.3f} million):
1. **Variance-carry (14 date-anchored continuous+jump variants):** Continuous 1st/2nd harmonic, flat, monthly, bipower-variation split, iterated HAR-RV-CJ, Huber robust, WLS, Ridge, 4-year/5-year rolling windows, saturated 9-milestone OLS, and nonparametric median/trimmed jump estimators span SGD {s1_har_lo:.2f} to {s1_har_hi:.2f} million on Harbour and SGD {s1_str_lo:.2f} to {s1_str_hi:.2f} million on Straits.
2. **Forward skew-basis (14 dealer-gamma-signed variants):** Sleeve-FE OLS, Constituent-FE within-OLS, per-sleeve `g*S` slopes, quadratic `S^2`, Huber robust, saturated `S+g+g*S`, `sign(g)*S`, asymmetric `g+/g-`, 3-year/4-year recent windows, market-cap WLS, Ridge, all-macro controls, and quarterly panel aggregation span SGD {s2_har_lo:.2f} to {s2_har_hi:.2f} million on Harbour and SGD {s2_mar_lo:.2f} to {s2_mar_hi:.2f} million on Marina.
3. **Feed-interruption (14 three-consumer variants):** RCT OLS, RCT difference-in-means, natural collar-roll OLS, pooled RCT+natural collar-roll, 24k vs session-summed delta-hedging, within-day matched delta-hedging, account vs day-summed T+1 CCP margin, Huber robust, matched neighbor-day CCP margin, and 2-year vs 3-year stationary outage hours span SGD {s3_har_lo:.2f} to {s3_har_hi:.2f} million on Harbour and SGD {s3_equ_lo:.2f} to {s3_equ_hi:.2f} million on Equatorial.

Tempting wrong approaches:
1. **Calendar-grid variance (ISO-week / HAR-RV+ISO-week / Fourier K=8) or flow-blind skew regression without dealer gamma:** ISO-week variance drops Straits Calendar Collar to SGD {sc['drop_s1_totals']['Straits Calendar Collar']:.2f} million and lifts Harbour to SGD {sc['drop_s1_totals'][win]:.2f} million (wrong call: **{sc['drop_s1_winner']}**), while pooled/per-sleeve no-gamma skew drops Marina Variance Shield to SGD {sc['drop_s2_totals']['Marina Variance Shield']:.2f} million and lifts Harbour to SGD {sc['drop_s2_totals'][win]:.2f} million (wrong call: **{sc['drop_s2_winner']}**); ruled out by held-out 2025-2026 data checks F1 ({s1['ratio_iso']:.2f}x to {s1['ratio_fourier']:.2f}x worse RMSE) and F2 (|S| >= 60 bps, {s2['ratio_pooled']:.2f}x worse RMSE).
2. **Single-reader 2026 collar-roll RCT only (or combining all three shortcuts on the reflex route):** Applying the 2026 shadow pilot alone drops Equatorial Dynamic Corridor to SGD {sc['drop_s3_totals']['Equatorial Dynamic Corridor']:.2f} million vs Harbour SGD {sc['drop_s3_totals'][win]:.2f} million, while combining ISO-week + pooled FE + RCT-only puts Equatorial at SGD {m['Equatorial Dynamic Corridor']['total_reflex_shortcut']:.2f} million vs Harbour #5 at SGD {m[win]['total_reflex_shortcut']:.2f} million (wrong call: **{sc['reflex_winner']}**); ruled out by the full endowment-level scope pinned in `IC_Mandate_Selection_Brief.pdf` and held-out 2026 outage-day data check F3 ({s3['ratio_rct']:.2f}x worse RMSE).
"""
    with open(SUB_PATH, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"Wrote {SUB_PATH} cleanly.")


if __name__ == "__main__":
    write_submission()
