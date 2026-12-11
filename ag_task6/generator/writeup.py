#!/usr/bin/env python3
"""Emit ag_task6/submission.md strictly from generator/figures.json in 2026-12-07 v6 house style."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")


def write_submission(figures_path=None, out_path=None):
    fig = json.load(open(figures_path or FIGURES_PATH, encoding="utf-8"))
    out_path = out_path or SUB_PATH

    order = fig["ranked_clusters"]
    cls = fig["clusters"]
    ctrl = fig["controls"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    rt = fig["routes"]
    vr = fig["variants"]
    cart = fig["cartesian"]
    fr = fig["call_full_renewal"]
    tr = fig["call_transition"]
    su = fig["call_sunset"]
    letters = "abcdef"

    n_s1_v = sum(1 for v in vr.values() if v["step"] == "Step1")
    n_s2_v = sum(1 for v in vr.values() if v["step"] == "Step2")
    n_s3_v = sum(1 for v in vr.values() if v["step"] == "Step3")

    def _fmt_ask(key, band_key):
        lines = []
        for ch, c in zip(letters, order):
            rec = cls[c]
            lo, hi = rec[band_key]
            lines.append(
                f"   {ch}. {c} ({rec['cluster_name']}): NOK {rec[key]:.2f} million per year "
                f"(band NOK {lo:.2f} million to NOK {hi:.2f} million)."
            )
        return "\n".join(lines)

    def _fmt_res(key, band_key):
        parts = []
        for c in order:
            rec = cls[c]
            lo, hi = rec[band_key]
            parts.append(f"`{c}` NOK {rec[key]:.2f} million (band {lo:.2f} to {hi:.2f})")
        return ", ".join(parts[:-1]) + ", and " + parts[-1]

    orda, stei, trond = cls["ORDA-MET"], cls["STEI-AGR"], cls["TROND-MAR"]
    verd, stjo, nams = cls["VERD-FAB"], cls["STJO-LOG"], cls["NAMS-FOR"]
    p1, p2, p3 = fp["s1"], fp["s2"], fp["s3"]
    b1_tot = fig["step_bands"]["S1"]["PORTFOLIO_TOTAL"]
    b2_tot = fig["step_bands"]["S2"]["PORTFOLIO_TOTAL"]
    b3_tot = fig["step_bands"]["S3"]["PORTFOLIO_TOTAL"]

    combine_str = ", ".join(
        f"`{c}` NOK {cls[c]['total_causal_va_m']:.2f} million per year "
        f"(grant lift NOK {cls[c]['s1_grant_m']:.2f} million, stabilization lift NOK {cls[c]['s2_stab_m']:.2f} million, "
        f"net voucher value-added NOK {cls[c]['s3_voucher_m']:.2f} million, classification {cls[c]['renewal_tier']})"
        for c in order
    )

    body = f"""## Tags

Domain: Economics & Econometrics (causal identification: DiD, IV, RD, synthetic control)
Task type: Causal Identification (DiD, IV, RD, Synthetic Control)
Analysis type: Experimental & Causal Inference

## Final Recommendation

Place `{fr[0]}`, `{fr[1]}`, and `{fr[2]}` under full renewal, place `{tr[0]}` under transition support, and sunset `{su[0]}` and `{su[1]}` on the Trondelag Regional Enterprise Board portfolio. Across the three independent causal schedules, the full-renewal clusters retain high post-stratified grant lifts (`STEI-AGR` NOK {stei['s1_grant_m']:.2f} million, `ORDA-MET` NOK {orda['s1_grant_m']:.2f} million, `TROND-MAR` NOK {trond['s1_grant_m']:.2f} million versus `VERD-FAB` NOK {verd['s1_grant_m']:.2f} million), substantial stabilization lifts (`ORDA-MET` NOK {orda['s2_stab_m']:.2f} million, `STEI-AGR` NOK {stei['s2_stab_m']:.2f} million, `TROND-MAR` NOK {trond['s2_stab_m']:.2f} million versus `STJO-LOG` NOK {stjo['s2_stab_m']:.2f} million), and resilient net catchment export-voucher gains (`TROND-MAR` NOK {trond['s3_voucher_m']:.2f} million, `ORDA-MET` NOK {orda['s3_voucher_m']:.2f} million, `STEI-AGR` NOK {stei['s3_voucher_m']:.2f} million versus `NAMS-FOR` NOK {nams['s3_voucher_m']:.2f} million).

## Supplementary Questions

### treb_2027_cluster_renewal_model.xlsx

Linked seven-tab econometric workbook connecting independent cluster schedules for stratified SME modernization grant lift, distress stabilization credit lift, and net catchment export-voucher regional value-added into the 2027 three-tier renewal decision table, threshold comparison chart, {fig['n_step_variants']}-variant sensitivity battery, and historical falsification diagnostics.

1. **Projected 2027 SME modernization grant causal value-added (NOK millions per year) across all six clusters (six-cluster total NOK {fig['step1_total_m']:.2f} million per year, band NOK {b1_tot[0]:.2f} million to NOK {b1_tot[1]:.2f} million):**
{_fmt_ask('s1_grant_m', 's1_band')}

2. **Projected 2027 distress stabilization credit causal value-added (NOK millions per year) across all six clusters (six-cluster total NOK {fig['step2_total_m']:.2f} million per year, band NOK {b2_tot[0]:.2f} million to NOK {b2_tot[1]:.2f} million):**
{_fmt_ask('s2_stab_m', 's2_band')}

3. **Projected 2027 net catchment export-voucher regional value-added (NOK millions per year) across all six clusters (six-cluster total NOK {fig['step3_total_m']:.2f} million per year, band NOK {b3_tot[0]:.2f} million to NOK {b3_tot[1]:.2f} million):**
{_fmt_ask('s3_voucher_m', 's3_band')}

## Step-by-Step

### Independent step 1: Projected 2027 SME modernization grant causal value-added

1. Load `cluster_renewal_proposals_2027.xlsx` (`Cluster_Renewal_Proposals`) and filter strictly on `status = PROPOSED_2027` to retain the {ctrl['active_clusters']} eligible regional clusters while dropping {ctrl['drafts_dropped_proposals']} superseded `DRAFT_2026` rows per `TREB_Regional_Renewal_Policy_2027.pdf` Section 1.1; set aside the three administrative overhead distractors (`trondheim_office_facilities_report_2026.pdf`, `nordic_trade_fair_travel_expenses_2026.csv`, and `regional_broadband_tower_uptime_2026.xlsx`) per Section 1.2.
2. Load `sme_modernization_grant_panel_2023_2026.csv` ({ctrl['s1_raw_rows']:,} raw rows), drop {ctrl['s1_dups_dropped']:,} exact `grant_obs_id` replays to keep {ctrl['s1_clean_rows']:,} unique firm-year records across {fig['s1_n_firms']:,} SMEs, standardize {ctrl['s1_slash_dates']:,} European slash (`DD/MM/YYYY`) filing dates, and map {ctrl['s1_legacy_mapped']:,} pre-2025 legacy district codes (`TRD-C1` through `TRD-C6`) via `cluster_code_crosswalk.csv`. Load `cluster_firm_register_2027.xlsx` (`Eligible_Grant_Mix_2027`), retaining the 6 `PROPOSED_2027` firm-size schedules while dropping {ctrl['drafts_dropped_firm_mix']} superseded `DRAFT_2026` rows.
3. Verify stratified lottery assignment odds by firm-size tier (`MICRO_LOCAL` {p1['obs_odds_micro_pct']:.1f}%, `MID_DOMESTIC` {p1['obs_odds_mid_pct']:.1f}%, `LARGE_EXPORTER` {p1['obs_odds_large_pct']:.1f}%) and fit Lin (2013) covariate-interacted OLS separately inside each tier (controlling for centered firm age, centered FTE employment, their treatment interactions, and fiscal-year dummies), recovering heterogeneous causal lifts of {p1['tau_micro_knok']:.2f} kNOK per `MICRO_LOCAL` firm, {p1['tau_mid_knok']:.2f} kNOK per `MID_DOMESTIC` firm, and {p1['tau_large_knok']:.2f} kNOK per `LARGE_EXPORTER` firm. By contrast, unadjusted treated-minus-control reads {p1['tau_raw_diff_knok']:.2f} kNOK per firm due to size-tier confounding, Angrist variance-weighted tier-FE OLS pools at {p1['tau_fe_angrist_knok']:.2f} kNOK per firm, and un-post-stratified pooled IPW reads {p1['tau_ipw_pool_knok']:.2f} kNOK per firm.
4. Post-stratify each tier's CATE to each cluster's scheduled 2027 firm-size counts in `cluster_firm_register_2027.xlsx` and divide by 1,000 per `TREB_Regional_Renewal_Policy_2027.pdf` Section 2.1: `VERD-FAB` ({verd['s1_large_firms']} `LARGE_EXPORTER`, {verd['s1_mid_firms']} `MID_DOMESTIC`, {verd['s1_micro_firms']} `MICRO_LOCAL`) yields NOK {verd['s1_grant_m']:.2f} million (versus NOK {rt['rigorous']['s1']['VERD-FAB']:.2f} million under Angrist tier-FE OLS), while `STEI-AGR` ({stei['s1_micro_firms']} `MICRO_LOCAL`, {stei['s1_mid_firms']} `MID_DOMESTIC`, {stei['s1_large_firms']} `LARGE_EXPORTER`) yields NOK {stei['s1_grant_m']:.2f} million (versus NOK {rt['ofs_S1']['s1']['STEI-AGR']:.2f} million under pooled IPW ATE). Validate on 2023-2025 training predicting held-out 2026 tier-specific experimental lifts (F1 MAE {fal['f1']['golden']:.2f} kNOK versus {fal['f1']['rigorous']:.2f} kNOK tier-FE OLS, {fal['f1']['ofs']:.2f} kNOK pooled IPW, and {fal['f1']['direct']:.2f} kNOK unadjusted).

Result: Projected 2027 SME modernization grant causal value-added is {_fmt_res('s1_grant_m', 's1_band')} (six-cluster total NOK {fig['step1_total_m']:.2f} million, band {b1_tot[0]:.2f} to {b1_tot[1]:.2f}).

### Independent step 2: Projected 2027 distress stabilization credit causal value-added

1. Load `stabilization_credit_quarterly_panel_2024_2026.csv` ({ctrl['s2_raw_rows']:,} raw rows), deduplicate {ctrl['s2_dups_dropped']:,} exact `panel_obs_id` replays to keep {ctrl['s2_clean_rows']:,} unique firm-quarters across {ctrl['s2_firms']:,} firms and {fig['s2_n_quarters']} quarters (`2024-Q1` through `2026-Q2`), standardize {ctrl['s2_slash_dates']:,} European slash dates, and map {ctrl['s2_legacy_mapped']:,} pre-2025 legacy codes via `cluster_code_crosswalk.csv`. Reshape to one firm-level panel with pre-program quarters (`0` to `4`), post-program mean (`5` to `9`), `capital_intensity_index`, `baseline_dip_score`, and enrollment status ({p2['n_enrolled_hist']:,} enrolled firms at `baseline_dip_score <= {fig['s2_cutoff']:.2f}`).
2. Fit a local-linear triangular-kernel regression discontinuity at `baseline_dip_score = {fig['s2_cutoff']:.2f}` (bandwidth {fig['s2_rd_bw']:.2f}) interacted with `capital_intensity_index` and controlling for pre-dip baseline quarters (`2024-Q1`/`2024-Q2` mean, `2024-Q3`, and `2024-Q4`/`2025-Q1` mean), recovering base quarterly causal lift `b0 = {p2['rd_b0_q']:.3f}` kNOK per quarter and capital-intensity slope `b1 = {p2['rd_b1_q']:.3f}` kNOK per quarter. Because program entry selects on a transitory two-quarter revenue dip, before-after bounce reads {p2['ba_lift_q']:.2f} kNOK per quarter and TWFE DiD differencing post quarters `5..9` against the `2024-Q3` through `2025-Q1` (`q2..q4`) pre-window absorbs AR(1) regression-to-the-mean (`b0_did = {p2['did_b0_q']:.2f}` kNOK per quarter), while pooled cutoff RD controlling for `capital_intensity_index` and pre-dip quarters without treatment interaction omits slope heterogeneity (`{p2['rd_pool_q']:.2f}` kNOK per quarter).
3. Score every 2027 eligible applicant in `stabilization_eligibility_2027.xlsx` (`Eligible_Firms_2027`) at `4 * (b0 + b1 * capital_intensity_index) / 1000` per `TREB_Regional_Renewal_Policy_2027.pdf` Section 2.2: low-capital `STJO-LOG` (mean capital intensity {stjo['s2_mean_cap_int']:.3f}) yields NOK {stjo['s2_stab_m']:.2f} million (versus NOK {rt['rigorous']['s2']['STJO-LOG']:.2f} million under `q2..q4` TWFE DiD), whereas high-capital `ORDA-MET` (mean {orda['s2_mean_cap_int']:.3f}) yields NOK {orda['s2_stab_m']:.2f} million (versus NOK {rt['ofs_S2']['s2']['ORDA-MET']:.2f} million under pooled cutoff RD and NOK {rt['over_S2']['s2']['ORDA-MET']:.2f} million under flat {fig['s2_over_const_q']:.1f} kNOK/qtr dismissal).
4. Validate by fitting each estimator on 2025 post quarters (`q5..q7`) and scoring MAE on held-out 2026-H1 (`2026-Q1`/`2026-Q2`) untreated-residualized near-cutoff (`|baseline_dip_score - ({fig['s2_cutoff']:.2f})| <= 0.09`) treated-minus-control lifts across four equal-width `capital_intensity_index` quartiles (F2 MAE {fal['f2']['golden']:.2f} kNOK/qtr versus {fal['f2']['rigorous']:.2f} `q2..q4` TWFE DiD, {fal['f2']['direct']:.2f} before-after, {fal['f2']['ofs']:.2f} pooled RD, and {fal['f2']['over']:.2f} flat {fig['s2_over_const_q']:.1f} kNOK/qtr dismissal).

Result: Projected 2027 distress stabilization credit causal value-added is {_fmt_res('s2_stab_m', 's2_band')} (six-cluster total NOK {fig['step2_total_m']:.2f} million, band {b2_tot[0]:.2f} to {b2_tot[1]:.2f}).

### Independent step 3: Projected 2027 net catchment export-voucher regional value-added

1. Load `export_voucher_establishment_sales_2023_2026.csv` ({ctrl['s3_raw_rows']:,} raw rows), drop {ctrl['s3_dups_dropped']:,} exact `sales_obs_id` replays to keep {ctrl['s3_clean_rows']:,} unique establishment-months across {ctrl['s3_estabs']} establishments and {fig['s3_n_months']} monthly periods, standardize {ctrl['s3_slash_dates']:,} European slash dates, and map {ctrl['s3_legacy_mapped']:,} pre-2025 legacy codes. Join `catchment_market_structure_2026.csv` and `voucher_rollout_schedule_2025_2026.csv` to assign each establishment's role (`RECIPIENT`, paired `SAME_CATCHMENT_NONRECIP`, or `DISTANT_CONTROL`), staggered activation month, and catchment `local_market_share`.
2. Subtract monthly `DISTANT_CONTROL` mean VAT value-added to absorb regional seasonality and macro drift, then fit unit-level linear-trend DiD regressions (`y_adj = a + b * month_index + tau * post`) separately across recipients and paired same-catchment non-recipient competitors, recovering gross monthly recipient lift `{p3['gross_m_knok']:.3f}` kNOK per month and local-share competitor cannibalization slope `{p3['cannib_slope_m_knok']:.3f}` kNOK per month per unit of `local_market_share` (implied business-stealing share `{p3['cannib_beta']:.3f}`).
3. Project 2027 annualized net catchment value-added (`12 * planned_2027_voucher_estabs * (gross_m - cannib_slope * cluster_local_market_share) / 1000`) per `TREB_Regional_Renewal_Policy_2027.pdf` Section 2.3: domestic-focused `NAMS-FOR` (`local_market_share = {nams['s3_local_share']:.2f}`) nets NOK {nams['s3_voucher_m']:.2f} million (versus NOK {rt['rigorous']['s3']['NAMS-FOR']:.2f} million recipient-only trend DiD and NOK {rt['direct']['s3']['NAMS-FOR']:.2f} million recipient-only TWFE absorbing its upward pre-trend), while export-oriented `TROND-MAR` (`local_market_share = {trond['s3_local_share']:.2f}`) preserves NOK {trond['s3_voucher_m']:.2f} million (versus NOK {rt['over_S3']['s3']['TROND-MAR']:.2f} million under a flat {fig['s3_over_haircut_pct']}% cannibalization haircut).
4. Validate by fitting pre-detrended slopes on 2023-2025 (`calendar_year < 2026`) and scoring MAE against held-out 2026 post-activation pre-detrended `SAME_CATCHMENT_NONRECIP` sales drops across four `local_market_share` quartiles (F3 MAE {fal['f3']['golden']:.3f} kNOK/mo versus {fal['f3']['rigorous']:.3f} recipient-only, {fal['f3']['ofs']:.3f} flat {fig['s3_ofs_haircut_pct']}% haircut, and {fal['f3']['over']:.3f} flat {fig['s3_over_haircut_pct']}% haircut).

Result: Projected 2027 net catchment export-voucher regional value-added is {_fmt_res('s3_voucher_m', 's3_band')} (six-cluster total NOK {fig['step3_total_m']:.2f} million, band {b3_tot[0]:.2f} to {b3_tot[1]:.2f}).

### Combine

Sum each cluster's three independent causal schedules using unrounded floating-point arithmetic per `TREB_Regional_Renewal_Policy_2027.pdf` Section 2 (`Total = Step1_Grant + Step2_Stabilization + Step3_Net_Voucher`) and classify against the inclusive NOK 44 million full-renewal line and inclusive NOK 28 million transition-support line: {combine_str}. Portfolio total value-added across all six clusters equals NOK {fig['portfolio_total_va_m']:.2f} million per year, with every cluster clearing its nearest policy threshold by at least NOK {fig['min_clearance_m']:.2f} million per year. Across all {cart['n_combos']:,} Cartesian combinations of the {n_s1_v} Step 1, {n_s2_v} Step 2, and {n_s3_v} Step 3 blind estimators (including canonical unadjusted sharp local-linear RD and non-parametric binned RD), {cart['n_flips']} flip any cluster's classification (minimum Cartesian margin NOK {cart['min_margin_m']:.2f} million per year).

## Alternative Answers / Paths

Valid routes:
- Stratified Doubly Robust AIPW for Step 1 (`V_S1_aipw`): places `VERD-FAB` at NOK {vr['V_S1_aipw']['s1']['VERD-FAB']:.2f} million and `STEI-AGR` at NOK {vr['V_S1_aipw']['s1']['STEI-AGR']:.2f} million, keeping every cluster's classification unchanged.
- Stratified Hajek IPW and Huber-robust tier regression for Step 1 (`V_S1_hajek_ipw`, `V_S1_huber`): place `VERD-FAB` at NOK {vr['V_S1_hajek_ipw']['s1']['VERD-FAB']:.2f} million to NOK {vr['V_S1_huber']['s1']['VERD-FAB']:.2f} million and `STEI-AGR` at NOK {vr['V_S1_hajek_ipw']['s1']['STEI-AGR']:.2f} million to NOK {vr['V_S1_huber']['s1']['STEI-AGR']:.2f} million, keeping every classification unchanged.
- Canonical unadjusted sharp local-linear RD (`V_S2_unadj_rd_14`, no pre-period covariates) and non-parametric 3-bin sharp RD (`V_S2_bin3_unadj`) for Step 2: place `STJO-LOG` at NOK {vr['V_S2_unadj_rd_14']['s2']['STJO-LOG']:.2f} million to NOK {vr['V_S2_bin3_unadj']['s2']['STJO-LOG']:.2f} million and `ORDA-MET` at NOK {vr['V_S2_unadj_rd_14']['s2']['ORDA-MET']:.2f} million to NOK {vr['V_S2_bin3_unadj']['s2']['ORDA-MET']:.2f} million, keeping every classification unchanged.
- Pre-dip dynamic ANCOVA with cubic score controls (`V_S2_ancova_p3`) and untreated-panel AR(1) dynamic counterfactual (`V_S2_dyn_cf_ar`) for Step 2: place `STJO-LOG` at NOK {vr['V_S2_ancova_p3']['s2']['STJO-LOG']:.2f} million to NOK {vr['V_S2_dyn_cf_ar']['s2']['STJO-LOG']:.2f} million and `ORDA-MET` at NOK {vr['V_S2_ancova_p3']['s2']['ORDA-MET']:.2f} million to NOK {vr['V_S2_dyn_cf_ar']['s2']['ORDA-MET']:.2f} million, keeping every classification unchanged.
- Quadratic unit-trend joint DiD for Step 3 (`V_S3_trend2_joint`): places `NAMS-FOR` at NOK {vr['V_S3_trend2_joint']['s3']['NAMS-FOR']:.2f} million and `TROND-MAR` at NOK {vr['V_S3_trend2_joint']['s3']['TROND-MAR']:.2f} million, keeping every classification unchanged.
- Paired and direct cluster-by-cluster catchment-sum DiD for Step 3 (`V_S3_catchment_agg`, `V_S3_direct_catch_lin`, `V_S3_direct_catch_predet`, without linear-in-local-share pooling; matching `V_JOINT_robust` across all {cart['n_combos']:,} Cartesian combinations with zero flips): place `VERD-FAB` at NOK {vr['V_S3_direct_catch_lin']['s3']['VERD-FAB']:.2f} million to NOK {vr['V_S3_catchment_agg']['s3']['VERD-FAB']:.2f} million, `NAMS-FOR` at NOK {vr['V_S3_direct_catch_predet']['s3']['NAMS-FOR']:.2f} million to NOK {vr['V_S3_direct_catch_lin']['s3']['NAMS-FOR']:.2f} million, and `TROND-MAR` at NOK {vr['V_S3_direct_catch_predet']['s3']['TROND-MAR']:.2f} million to NOK {vr['V_S3_direct_catch_lin']['s3']['TROND-MAR']:.2f} million, filing identical classifications across all six clusters.

Tempting wrong approaches:
- Standard rigorous workflow using Angrist tier-FE OLS without tier-by-treatment post-stratification (Step 1), TWFE DiD differencing post quarters `5..9` against the `q2..q4` (`2024-Q3` through `2025-Q1`) pre-window across the revenue dip (Step 2), and recipient-only unit-trend DiD omitting same-catchment competitor displacement (Step 3): classifies all six clusters as `FULL_RENEWAL` (`VERD-FAB` NOK {rt['rigorous']['net']['VERD-FAB']:.2f} million, `STJO-LOG` NOK {rt['rigorous']['net']['STJO-LOG']:.2f} million, `NAMS-FOR` NOK {rt['rigorous']['net']['NAMS-FOR']:.2f} million), ruled out by composite out-of-time falsification F1-F3 ({fal['composite']['rigorous']:.2f}x versus 1.00x golden; `F1` {fal['f1']['rigorous']:.2f} vs {fal['f1']['golden']:.2f} kNOK, `F2` {fal['f2']['rigorous']:.2f} vs {fal['f2']['golden']:.2f} kNOK/qtr, `F3` {fal['f3']['rigorous']:.3f} vs {fal['f3']['golden']:.3f} kNOK/mo).
- Over-simplified uniform corrections applying the uniform mid/large midpoint grant lift ({p1['tau_over_knok']:.2f} kNOK per firm per year in Step 1), flat {fig['s2_over_const_q']:.1f} kNOK per quarter pure-RTM dismissal (Step 2), and a flat {fig['s3_over_haircut_pct']}% cannibalization haircut (Step 3): falsely demote `STEI-AGR` (NOK {rt['over_S1']['net']['STEI-AGR']:.2f} million under Step 1 uniform low lift), `ORDA-MET` (NOK {rt['over_S2']['net']['ORDA-MET']:.2f} million under Step 2 flat {fig['s2_over_const_q']:.1f} kNOK/qtr dismissal), and `TROND-MAR` (NOK {rt['over_S3']['net']['TROND-MAR']:.2f} million under Step 3 flat {fig['s3_over_haircut_pct']}% haircut) out of `FULL_RENEWAL`, ruled out by composite falsification F1-F3 ({fal['composite']['over']:.2f}x versus 1.00x golden).
"""

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"Wrote {out_path} ({len(body):,} bytes).")


if __name__ == "__main__":
    write_submission()
