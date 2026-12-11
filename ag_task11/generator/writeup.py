#!/usr/bin/env python3
"""Emit ag_task11/submission.md strictly from generator/figures.json in 2026-12-07 v6 house style."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")


def write_submission(figures_path: str | None = None, out_path: str | None = None) -> None:
    fig = json.load(open(figures_path or FIGURES_PATH, encoding="utf-8"))
    out_path = out_path or SUB_PATH

    rg = fig["regions"]
    auth_list = fig["auth_regions"]
    hold_list = fig["hold_regions"]
    order = auth_list + hold_list
    ctrl = fig["controls"]
    r1c = fig["r1_controls"]
    p1 = fig["params"]["s1"]
    p2 = fig["params"]["s2"]
    sc = fig["summary_scalars"]
    fal = fig["falsification"]
    rt = fig["routes"]
    ar = fig["alt_ranges"]
    cart = fig["cartesian"]
    letters = "abcdef"

    def _fmt_ask(key: str, band_key: str) -> str:
        lines = []
        for ch, r in zip(letters, order):
            rec = rg[r]
            lo, hi = rec[band_key]
            lines.append(
                f"   {ch}. {r} ({rec['region_name']}): {rec[key]:.2f} EUR k "
                f"(band {lo:.2f} to {hi:.2f} EUR k)."
            )
        return "\n".join(lines)

    def _fmt_res(key: str, band_key: str) -> str:
        parts = []
        for r in order:
            rec = rg[r]
            lo, hi = rec[band_key]
            parts.append(f"`{r}` {rec[key]:.2f} (band {lo:.2f} to {hi:.2f})")
        return ", ".join(parts[:-1]) + ", and " + parts[-1]

    barc, vigo, vale = rg["BARC-CAT"], rg["VIGO-GAL"], rg["VALE-LEV"]
    bilb, sevi, madr = rg["BILB-EUS"], rg["SEVI-AND"], rg["MADR-CEN"]
    b1_m = fig["step1_mean_band"]
    b2_m = fig["step2_mean_band"]
    b3_m = fig["step3_mean_band"]

    auth_str = ", ".join(f"`{r}` ({rg[r]['total_eurk']:.2f} EUR k)" for r in auth_list[:-1]) + f", and `{auth_list[-1]}` ({rg[auth_list[-1]]['total_eurk']:.2f} EUR k)"
    hold_str = f"`{hold_list[0]}` ({rg[hold_list[0]]['total_eurk']:.2f} EUR k) and `{hold_list[1]}` ({rg[hold_list[1]]['total_eurk']:.2f} EUR k)"
    combine_str = ", ".join(
        f"`{r}` {rg[r]['total_eurk']:.2f} EUR k "
        f"(C1 {rg[r]['s1_c1']:.2f}, C2 {rg[r]['s2_c2']:.2f}, C3 {rg[r]['s3_c3']:.2f}, {rg[r]['tier']})"
        for r in order
    )

    body = f"""## Tags

Domain: Marketing & Consumer Research (brand, campaign & ad effectiveness measurement)
Task type: Regional Brand Campaign Rollout Authorization
Analysis type: Experiment / Causal Inference

## Final Recommendation

Authorize the 2027 regional brand campaign rollout (`AUTHORIZE_ROLLOUT`, inclusive `>= 180` EUR k Projected 2027 Net Incremental Campaign Contribution under `SOLT-MKT-2027`) in {auth_str}, and hold (`HOLD_CAMPAIGN`, `< 180` EUR k) in {hold_str}. Across the three independent commercial streams, estimating dynamic event-time Connected-TV brand equity against never-treated clusters recovers mature Wave 1 lift for `BARC-CAT` (`C1 = {barc['s1_c1']:.2f}` EUR k) while restraining newly launched `VIGO-GAL` (`C1 = {vigo['s1_c1']:.2f}` EUR k), fitting the full 3x3 coffee cross-price demand matrix accounts for cross-line switching under `VALE-LEV`'s simultaneous 25% three-line discount (`C2 = {vale['s2_c2']:.2f}` EUR k) while preserving `BILB-EUS`'s targeted promo lift (`C2 = {bilb['s2_c2']:.2f}` EUR k), and re-estimating true digital adoption across unlabelled households via universal behavioral scores recovers `SEVI-AND`'s QR-masked lift (`C3 = {sevi['s3_c3']:.2f}` EUR k) while keeping `VIGO-GAL` at `C3 = {vigo['s3_c3']:.2f}` EUR k.

## Supplementary Questions

### solterra_2027_campaign_eval_model.xlsx

Linked seven-tab commercial analytics workbook connecting independent schedules for dynamic staggered Connected-TV brand-equity margin (`C1`), coordinated 3x3 cross-price coffee campaign gross margin (`C2`), and unlabelled-adjusted digital-conversion margin (`C3`) into the 2027 regional rollout authorization table, threshold chart, {fig['n_step_variants']}-variant sensitivity battery, and native-unit 2026 falsification audit.

### solterra_2027_brand_board_deck.pptx

Six-slide executive board presentation opening on the four authorized Spanish regions (`{auth_list[0]}`, `{auth_list[1]}`, `{auth_list[2]}`, `{auth_list[3]}`) and two held regions (`{hold_list[0]}`, `{hold_list[1]}`) against the EUR 180 thousand authorization line alongside each stream's causal diagnostics and cross-specification robustness audit.

1. **Staggered Connected-TV brand-equity incremental margin `C1` (EUR k) across all six regions (six-region mean {fig['step1_mean']:.2f} EUR k, band {b1_m[0]:.2f} to {b1_m[1]:.2f} EUR k):**
{_fmt_ask('s1_c1', 's1_band')}

2. **Coordinated multi-line price-campaign 12-week gross margin `C2` (EUR k) across all six regions (six-region mean {fig['step2_mean']:.2f} EUR k, band {b2_m[0]:.2f} to {b2_m[1]:.2f} EUR k):**
{_fmt_ask('s2_c2', 's2_band')}

3. **Unlabelled-adjusted digital-conversion incremental margin `C3` (EUR k) across all six regions (six-region mean {fig['step3_mean']:.2f} EUR k, band {b3_m[0]:.2f} to {b3_m[1]:.2f} EUR k):**
{_fmt_ask('s3_c3', 's3_band')}

## Step-by-Step

### Independent step 1: Staggered Connected-TV brand-equity incremental margin (C1)

1. Load `commercial_region_roster_2027.xlsx` (`Region_Roster_2027`) and `ctv_rollout_plan_2027.xlsx` (`CTV_Rollout_2027`), retaining strictly `status = ACTIVE_2027` to keep the {ctrl['active_regions']} active Spanish commercial regions while dropping {ctrl['drafts_dropped_roster']} roster and {ctrl['drafts_dropped_s1']} CTV-plan `DRAFT_2026` rows per `SOLT_Brand_Campaign_Standard_2027.pdf` Section 1.1; exclude the three non-commercial administrative files (`solt_roastery_safety_review_2026.pdf`, `warehouse_forklift_service_2026.csv`, and `office_catering_invoices_2026.xlsx`) per Section 1.2.
2. Load `ctv_regional_panel_2024_2026.csv` ({ctrl['s1_raw_rows']:,} raw rows), deduplicate {ctrl['s1_dups_dropped']:,} exact `ctv_obs_id` export replays to retain {ctrl['s1_clean_rows']:,} balanced store-cluster-month observations (180 retail clusters across 36 months), parse {ctrl['s1_slash_dates']:,} European slash (`DD/MM/YYYY`) dates, and map {ctrl['s1_legacy_mapped']:,} pre-2025 legacy region codes via `region_code_crosswalk.csv`.
3. Infer each store cluster's first active CTV month (`t0`) from `ctv_active_flag` and estimate event-time brand-equity lift using a Q1-2024 (`m < 3`) pre-treatment baseline relative to never-treated control clusters (`Callaway-Sant'Anna` quarterly event-time bins `tau = 0-2` through `21+` months), recovering a steep maturity ramp from {p1['q_bins'][0]:.2f} EUR k/cluster-month in months 0-2 to {p1['q_bins'][3]:.2f} in months 9-11 and {p1['q_bins'][-1]:.2f} at months 21+. Summing each region's 12 monthly 2027 event-time lifts across its planned cluster cohort net of approved annual CTV media fees per Section 2 puts mature Wave 1 `BARC-CAT` (`age0 = {barc['age0']}` months) at `C1 = {barc['s1_c1']:.2f}` EUR k (versus `{rt['rigorous']['s1']['BARC-CAT']:.2f}` EUR k under static two-way fixed-effects DiD, where negative Goodman-Bacon weights collapse `beta_twfe = {p1['beta_twfe']:.3f}`, and `{rt['direct']['s1']['BARC-CAT']:.2f}` EUR k under pooled DiD) and newly launched `VIGO-GAL` (`age0 = {vigo['age0']}` months) at `C1 = {vigo['s1_c1']:.2f}` EUR k (versus `{rt['over_S1']['s1']['VIGO-GAL']:.2f}` EUR k applying mature lift uniformly).
4. Validate chronologically by training on 2024-2025 and predicting 2026 wave-month incremental margins across Waves 1, 2, and 3: dynamic event-time estimation achieves F1 RMSE {fal['f1']['golden']:.3f} versus {fal['f1']['rigorous']:.3f} static TWFE, {fal['f1']['direct']:.3f} pooled DiD, {fal['f1']['ofs']:.3f} binary 6-month split, and {fal['f1']['over']:.3f} mature-lift extrapolation.

Result: Staggered Connected-TV brand-equity incremental margin `C1` is {_fmt_res('s1_c1', 's1_band')} EUR k (six-region mean {fig['step1_mean']:.2f} EUR k, band {b1_m[0]:.2f} to {b1_m[1]:.2f} EUR k).

### Independent step 2: Coordinated multi-line price-campaign 12-week gross margin (C2)

1. Load `weekly_sku_price_volume_2024_2026.csv` ({ctrl['s2_raw_rows']:,} raw rows), drop {ctrl['s2_dups_dropped']:,} exact `pos_row_id` export replays to retain {ctrl['s2_clean_rows']:,} weekly region-tier-SKU records across 156 weeks, parse {ctrl['s2_slash_dates']:,} European slash dates, and map {ctrl['s2_legacy_mapped']:,} pre-2025 legacy codes via `region_code_crosswalk.csv`. Load `sku_campaign_pricing_plan_2027.xlsx` (`Pricing_Plan_2027`) and `coffee_sku_cost_schedule_2027.xlsx` (`SKU_Cost_Schedule_2027`), retaining strictly `ACTIVE_2027` rows while dropping {ctrl['drafts_dropped_s2']} pricing and {ctrl['drafts_dropped_sku']} cost `DRAFT_2026` rows.
2. Estimate the full 3x3 seasonal log-log own- and cross-price demand elasticity matrix across `CAPSULE_ESPRESSO`, `WHOLE_BEAN_ROAST`, and `COLD_BREW_RTD` with region-by-tier fixed effects and annual Fourier seasonality, recovering large own-price diagonal elasticities (mean `{sc['e_own_mean']:.2f}`, with Capsules `{sc['e_cap_own']:.2f}`, Whole Bean `{sc['e_bean_own']:.2f}`, and Cold-Brew `{sc['e_rtd_own']:.2f}`) offset by strong positive cross-price substitution (Capsules cross-elasticities `{sc['e_cap_cross_bean']:+.2f}` from Whole Bean and `{sc['e_cap_cross_rtd']:+.2f}` from Cold-Brew, leaving a net simultaneous elasticity of `{sc['e_cap_net']:.2f}` and portfolio mean `{sc['e_net_mean']:.2f}`).
3. Evaluate each region's approved 12-week 2027 SKU pricing plan (`Q_j = Q0_j * exp(sum_k E_jk * ln(P_k / P0_k))`) net of approved unit variable costs per Section 2: `VALE-LEV`'s simultaneous 25% all-3-line cut delivers `C2 = {vale['s2_c2']:.2f}` EUR k (versus `{rt['rigorous']['s2']['VALE-LEV']:.2f}` EUR k under single-SKU own-price regression, which wrongly authorizes `VALE-LEV` at `{rt['drop_S2']['tot']['VALE-LEV']:.2f}` EUR k), while `BILB-EUS`'s targeted 2-SKU promo delivers `C2 = {bilb['s2_c2']:.2f}` EUR k (versus `{rt['over_S2']['s2']['BILB-EUS']:.2f}` EUR k under a zero-expansion over-correction).
4. Validate chronologically by training strictly on single-line promotion weeks (2024-2025) and predicting realized 2026 `BUNDLE_TRIAL_2026` simultaneous 3-line discount weeks: the full 3x3 cross-price matrix achieves F2 RMSE {fal['f2']['golden']:.2f} versus {fal['f2']['rigorous']:.2f} single-SKU own-price regression, {fal['f2']['ofs']:.2f} 30% own-price haircut, and {fal['f2']['over']:.2f} zero-expansion assumption.

Result: Coordinated multi-line price-campaign 12-week gross margin `C2` is {_fmt_res('s2_c2', 's2_band')} EUR k (six-region mean {fig['step2_mean']:.2f} EUR k, band {b2_m[0]:.2f} to {b2_m[1]:.2f} EUR k).

### Independent step 3: Unlabelled-adjusted digital-conversion incremental margin (C3)

1. Load `shopper_campaign_panel_2025_2026.csv` ({ctrl['s3_raw_rows']:,} raw rows), drop {ctrl['s3_dups_dropped']:,} exact `panel_record_id` export replays to retain {ctrl['s3_clean_rows']:,} household exposure records ({ctrl['s3_scanned_rows']:,} `SCANNED` and {ctrl['s3_unlabelled_rows']:,} `UNLABELLED`), parse {ctrl['s3_slash_dates']:,} European slash dates, and map {ctrl['s3_legacy_mapped']:,} legacy codes if present. Load `digital_audience_plan_2027.xlsx` (`Digital_Audience_2027`), retaining the 6 `ACTIVE_2027` rows while dropping {ctrl['drafts_dropped_s3']} `DRAFT_2026` rows.
2. Verify differential receipt-scan volunteering across arms: in `SEVI-AND`, the Treatment QR scan prompt raises scan rates to {sc['sevi_scan_trt_pct']:.1f}% versus {sc['sevi_scan_ctrl_pct']:.1f}% in Control, selectively drawing in non-adopting Treatment shoppers so raw labelled conversion rates fall from {sc['sevi_lab_ctrl_pct']:.1f}% in Control to {sc['sevi_lab_trt_pct']:.1f}% in Treatment (`{sc['sevi_lab_lift_pp']:+.1f}` pp). Calibrate class-conditional bivariate Gaussian densities over the universal syndicated behavioral signals (`basket_affinity_z`, `category_velocity_z`) separately by campaign arm (`CONTROL` and `TREATMENT`) on `SCANNED` rows and estimate each arm's true population adoption prevalence via expectation-maximization (`GMM-EM`) across all households.
3. Multiply each region's recovered population incremental adoption lift (`pi_trt - pi_ctrl`) by its approved 2027 addressable household base and unit adoption margin per Section 2: `SEVI-AND` recovers a true lift of `+{sc['sevi_true_lift_pp']:.1f}` pp and `C3 = {sevi['s3_c3']:.2f}` EUR k (versus `{rt['rigorous']['s3']['SEVI-AND']:.2f}` EUR k under labelled covariate-adjusted logistic regression and `{rt['direct']['s3']['SEVI-AND']:.2f}` EUR k under raw labelled difference), while `VIGO-GAL` lands at `C3 = {vigo['s3_c3']:.2f}` EUR k (versus `{rt['over_S3']['s3']['VIGO-GAL']:.2f}` EUR k when pairing raw labelled Treatment adoption against the EM Control baseline).
4. Validate chronologically by calibrating class-conditional behavioral densities on 2025 scanned households and predicting 2026 full-panel regional behavioral signal means across both arms: prior-shift EM achieves F3 RMSE {fal['f3']['golden']:.2f} versus {fal['f3']['rigorous']:.2f} labelled logistic regression, {fal['f3']['direct']:.2f} raw labelled difference, {fal['f3']['ofs']:.2f} arm-specific labelled logistic scorer, and {fal['f3']['over']:.2f} raw labelled treatment adoption.

Result: Unlabelled-adjusted digital-conversion incremental margin `C3` is {_fmt_res('s3_c3', 's3_band')} EUR k (six-region mean {fig['step3_mean']:.2f} EUR k, band {b3_m[0]:.2f} to {b3_m[1]:.2f} EUR k).

### Combine

Sum each region's three independent campaign streams at full precision per `SOLT_Brand_Campaign_Standard_2027.pdf` Section 2 (`Total = C1 + C2 + C3`) and classify against the inclusive `180` EUR k authorization line: {combine_str}. Six-region unweighted mean equals {fig['network_mean_eurk']:.2f} EUR k (authorized four-region mean {fig['auth_mean_eurk']:.2f} EUR k; held two-region mean {fig['hold_mean_eurk']:.2f} EUR k), with minimum clearance from 180 equal to {fig['min_clearance_eurk']:.2f} EUR k (`{fig['min_clearance_region']}`). Across all {cart['n_combos']:,} Cartesian combinations of the {fig['n_s1_variants']} Step 1, {fig['n_s2_variants']} Step 2, and {fig['n_s3_variants']} Step 3 blind estimators, {cart['n_flips']} flip any region's authorization call (minimum Cartesian margin {cart['min_margin']:.2f} EUR k).

## Alternative Answers / Paths

Valid routes:
- Step 1 Callaway-Sant'Anna dynamic event-time DiD against not-yet-treated or never-treated clusters (exact-month, 4-bin, and median-robust estimators): place `BARC-CAT` at {ar['s1_cs_barc'][0]:.2f} to {ar['s1_cs_barc'][1]:.2f} EUR k and `VIGO-GAL` at {ar['s1_cs_vigo'][0]:.2f} to {ar['s1_cs_vigo'][1]:.2f} EUR k, keeping all six authorization calls unchanged.
- Step 1 Sun-Abraham cohort-interacted event study, piecewise-linear spline, cubic polynomial, and dynamic event-study TWFE indicators: place `BARC-CAT` at {ar['s1_sa_barc'][0]:.2f} to {ar['s1_sa_barc'][1]:.2f} EUR k and `VIGO-GAL` at {ar['s1_sa_vigo'][0]:.2f} to {ar['s1_sa_vigo'][1]:.2f} EUR k, keeping all six authorization calls unchanged.
- Step 2 full 3x3 cross-price demand estimation via Huber-robust regression, volume-weighted WLS, symmetric cross-elasticity (`E_ij = E_ji`) constrained least squares, and unseasonal log-log OLS: place `VALE-LEV` at {ar['s2_rob_vale'][0]:.2f} to {ar['s2_rob_vale'][1]:.2f} EUR k and `BILB-EUS` at {ar['s2_rob_bilb'][0]:.2f} to {ar['s2_rob_bilb'][1]:.2f} EUR k, keeping all six authorization calls unchanged.
- Step 2 pre-joint-trial single-line cross-price OLS, 2024-2025 or 2025-2026 sub-window fits, and ridge-regularized 3x3 cross-price estimation: place `VALE-LEV` at {ar['s2_sub_vale'][0]:.2f} to {ar['s2_sub_vale'][1]:.2f} EUR k and `BILB-EUS` at {ar['s2_sub_bilb'][0]:.2f} to {ar['s2_sub_bilb'][1]:.2f} EUR k, keeping all six authorization calls unchanged.
- Step 3 pooled-calibrated Gaussian-mixture EM, unlabelled-only EM, pooled-covariance EM, and arm-calibrated Saerens logistic prior-shift EM: place `SEVI-AND` at {ar['s3_em_sevi'][0]:.2f} to {ar['s3_em_sevi'][1]:.2f} EUR k and `VIGO-GAL` at {ar['s3_em_vigo'][0]:.2f} to {ar['s3_em_vigo'][1]:.2f} EUR k, keeping all six authorization calls unchanged.
- Step 3 universal behavioral-score moment matching, soft-score BBSE, hard-threshold LDA BBSE confusion-matrix inversion, and pooled Saerens prior-shift EM: place `SEVI-AND` at {ar['s3_bb_sevi'][0]:.2f} to {ar['s3_bb_sevi'][1]:.2f} EUR k and `VIGO-GAL` at {ar['s3_bb_vigo'][0]:.2f} to {ar['s3_bb_vigo'][1]:.2f} EUR k, filing identical authorizations across all {cart['n_combos']:,} Cartesian combinations.

Tempting wrong approaches:
- Standard rigorous marketing analytics workflow using static TWFE DiD on the staggered CTV panel (Step 1), single-SKU own-price log-log elasticities on simultaneous multi-line cuts (Step 2), and labelled covariate-adjusted logistic regression on QR-biased receipt scans (Step 3): wrongly holds `BARC-CAT` ({rt['rigorous']['tot']['BARC-CAT']:.2f} EUR k), `SEVI-AND` ({rt['rigorous']['tot']['SEVI-AND']:.2f} EUR k), `MADR-CEN` ({rt['rigorous']['tot']['MADR-CEN']:.2f} EUR k), and `BILB-EUS` ({rt['rigorous']['tot']['BILB-EUS']:.2f} EUR k) while wrongly authorizing `VALE-LEV` at {rt['drop_S2']['tot']['VALE-LEV']:.2f} EUR k on Step 2 alone, ruled out by composite 2026 falsification F1-F3 ({fal['composite']['rigorous']:.2f}x versus 1.00x golden; `F1` {fal['f1']['rigorous']:.3f} vs {fal['f1']['golden']:.3f}, `F2` {fal['f2']['rigorous']:.2f} vs {fal['f2']['golden']:.2f}, `F3` {fal['f3']['rigorous']:.2f} vs {fal['f3']['golden']:.2f}).
- Over-simplified uniform corrections applying mature CTV lift to brand-new `VIGO-GAL` launches (Step 1), assuming zero volume expansion on price cuts in `BILB-EUS` (Step 2), and taking raw labelled Treatment adoption in `VIGO-GAL` (Step 3): wrongly authorize `VIGO-GAL` ({rt['over_S1']['tot']['VIGO-GAL']:.2f} EUR k under Step 1 over-correction and {rt['over_S3']['tot']['VIGO-GAL']:.2f} EUR k under Step 3 over-correction) and hold `BILB-EUS` ({rt['over_S2']['tot']['BILB-EUS']:.2f} EUR k under Step 2 over-correction), ruled out by composite 2026 falsification F1-F3 ({fal['composite']['over']:.2f}x versus 1.00x golden).
"""

    assert "\u2014" not in body and "\u2013" not in body, "Em/en dash found in submission.md!"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"Wrote {out_path} ({len(body):,} bytes).")


if __name__ == "__main__":
    write_submission()
