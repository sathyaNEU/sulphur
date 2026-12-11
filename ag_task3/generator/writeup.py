#!/usr/bin/env python3
"""Emit ag_task3/submission.md strictly from generator/figures.json in 2026-12-07 v6 house style."""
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

    order = fig["ranked_districts"]
    ds = fig["districts"]
    ctrl = fig["controls"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    rt = fig["routes"]
    vr = fig["variants"]
    cart = fig["cartesian"]
    s2_list = fig["call_stage2"]
    s1_list = fig["call_stage1"]
    letters = "abcdef"

    def _fmt_ask(key: str, band_key: str) -> str:
        lines = []
        for ch, d in zip(letters, order):
            rec = ds[d]
            lo, hi = rec[band_key]
            lines.append(
                f"   {ch}. {d} ({rec['district_name']}): {rec[key]:.2f} per 100,000 resident-months "
                f"(band {lo:.2f} to {hi:.2f})."
            )
        return "\n".join(lines)

    def _fmt_res(key: str, band_key: str) -> str:
        parts = []
        for d in order:
            rec = ds[d]
            lo, hi = rec[band_key]
            parts.append(f"`{d}` {rec[key]:.2f} (band {lo:.2f} to {hi:.2f})")
        return ", ".join(parts[:-1]) + ", and " + parts[-1]

    beir, nort, cent = ds["BEIR-VIS"], ds["NORT-POR"], ds["CENT-COI"]
    alen, alga, lisb = ds["ALEN-EVO"], ds["ALGA-FAR"], ds["LISB-TEJ"]
    p1, p2, p3 = fp["s1"], fp["s2"], fp["s3"]
    b1_m = fig["step_bands"]["S1"]["MEAN_6_DISTRICTS"]
    b2_m = fig["step_bands"]["S2"]["MEAN_6_DISTRICTS"]
    b3_m = fig["step_bands"]["S3"]["MEAN_6_DISTRICTS"]

    combine_str = ", ".join(
        f"`{d}` {ds[d]['total_anomaly_index']:.2f} per 100,000 resident-months "
        f"(A1 {ds[d]['s1_local_a1']:.2f}, A2 {ds[d]['s2_washout_a2']:.2f}, A3 {ds[d]['s3_sentinel_a3']:.2f}, "
        f"{ds[d]['designation']})"
        for d in order
    )

    body = f"""## Tags

Domain: Epidemiology & Public Health (disease surveillance, outbreak & anomaly detection)
Task type: Disease Surveillance & Outbreak Anomaly Detection
Analysis type: Anomaly Detection

## Final Recommendation

Activate **Stage 2 Outbreak Response** (`STAGE_2_RESPONSE`, inclusive `>= 90` excess episodes per 100,000 resident-months) in `{s2_list[0]}` ({ds[s2_list[0]]['total_anomaly_index']:.2f}), `{s2_list[1]}` ({ds[s2_list[1]]['total_anomaly_index']:.2f}), and `{s2_list[2]}` ({ds[s2_list[2]]['total_anomaly_index']:.2f}), and maintain **Stage 1 Monitoring** (`STAGE_1_MONITORING`, `< 90`) in `{s1_list[0]}` ({ds[s1_list[0]]['total_anomaly_index']:.2f}), `{s1_list[1]}` ({ds[s1_list[1]]['total_anomaly_index']:.2f}), and `{s1_list[2]}` ({ds[s1_list[2]]['total_anomaly_index']:.2f}) for the 2027 winter-spring surveillance cycle. Across the three independent surveillance streams, stripping 1-2 week directed commuter/hospital-referral outbreak waves drops downstream hub `LISB-TEJ` to local-origin `A1 = {lisb['s1_local_a1']:.2f}`, tier-stratified 36-month washout equalisation across the July 2025 EHR platform cutover places chronic-heavy `ALGA-FAR` at `A2 = {alga['s2_washout_a2']:.2f}`, and split-sample replicate de-attenuation lifts high-load `BEIR-VIS` to sentinel excess `A3 = {beir['s3_sentinel_a3']:.2f}`.

## Supplementary Questions

### irvep_2027_surveillance_triage_model.xlsx

Linked seven-tab epidemiological surveillance triage workbook connecting independent schedules for local-origin transmission (`A1`), 36-month washout incident episodes (`A2`), and de-attenuated environmental-sentinel excess incidence (`A3`) into the Winter-Spring 2027 Stage 2 activation decision table, threshold comparison chart, {fig['n_step_variants']}-variant sensitivity battery, and historical falsification diagnostics.

### irvep_2027_outbreak_alert_deck.pptx

Six-slide executive surveillance briefing opening on the three Stage 2 activation districts (`{s2_list[0]}`, `{s2_list[1]}`, `{s2_list[2]}`) against the 90 activation line alongside each district's component rate breakdown, stream-by-stream identification diagnostics, and cross-specification robustness audit.

1. **Local-origin transmission anomaly `A1` (excess episodes per 100,000 resident-months) across all six districts (six-district mean {fig['step1_mean']:.2f}, band {b1_m[0]:.2f} to {b1_m[1]:.2f}):**
{_fmt_ask('s1_local_a1', 's1_band')}

2. **36-month washout incident episode excess `A2` (excess episodes per 100,000 resident-months) across all six districts (six-district mean {fig['step2_mean']:.2f}, band {b2_m[0]:.2f} to {b2_m[1]:.2f}):**
{_fmt_ask('s2_washout_a2', 's2_band')}

3. **Environmental-sentinel excess incidence `A3` (excess episodes per 100,000 resident-months) across all six districts (six-district mean {fig['step3_mean']:.2f}, band {b3_m[0]:.2f} to {b3_m[1]:.2f}):**
{_fmt_ask('s3_sentinel_a3', 's3_band')}

## Step-by-Step

### Independent step 1: Local-origin transmission anomaly (A1)

1. Load `surveillance_district_roster_2027.xlsx` (`District_Roster_2027`) and filter strictly on `status = ACTIVE_2027` to retain the {ctrl['active_districts']} regional health districts while dropping {ctrl['drafts_dropped_roster']} superseded `DRAFT_2026` rows per `IRVEP_Surveillance_Response_Standard_2027.pdf` Section 1.1; set aside the three non-clinical support files (`irvep_cold_chain_fleet_audit_2026.pdf`, `hospital_canteen_procurement_2026.csv`, and `clinic_auxiliary_power_tests_2026.xlsx`) per Section 1.2.
2. Load `clinic_weekly_syndromic_panel_2024_2026.csv` ({ctrl['s1_raw_rows']:,} raw rows), drop {ctrl['s1_dups_dropped']:,} exact `syndromic_obs_id` replays to keep {ctrl['s1_clean_rows']:,} unique clinic-week observations across {fig['clinics_total']} clinics ({fig['clinics_per_district']} per district) and {fig['epi_weeks_total']} epidemiological weeks, standardize {ctrl['s1_slash_dates']:,} Portuguese slash (`DD/MM/YYYY`) dates, and map {ctrl['s1_legacy_mapped']:,} pre-2025 legacy codes (`ARS-01` through `ARS-06`) via `district_code_crosswalk.csv`. Average the 24 clinics per district-week and load the directed commuter/hospital-referral flow matrix `W` from `interdistrict_referral_flow_matrix_2026.csv`.
3. Fit a 2-lag directed spatial-lag panel regression with district intercepts and week fixed effects (`Y_{{i,t}} = alpha_i + s_t + phi_1 (W Y_{{t-1}})_i + phi_2 (W Y_{{t-2}})_i + eps_{{i,t}}`) across the {fig['epi_weeks_est']}-week estimation sample (`week_index` 2 to 155), recovering directed wave propagation slopes `phi_1 = {p1['phi_1']:.3f}` and `phi_2 = {p1['phi_2']:.3f}`, and compute each district's mean local-origin rate `A1_i = mean_t(Y_{{i,t}} - phi_1 (W Y_{{t-1}})_i - phi_2 (W Y_{{t-2}})_i)` per Section 2.1. Downstream hub `LISB-TEJ` drops from its {fig['epi_weeks_est']}-week estimation-sample raw weekly mean {lisb['hist_direct_s1']:.2f} (full {fig['epi_weeks_total']}-week mean {p1['lisb_raw_mean_156w']:.2f}; univariate AR(1) long-run level {rt['rigorous']['s1']['LISB-TEJ']:.2f}) to local-origin `A1 = {lisb['s1_local_a1']:.2f}` (whereas fitting 1-lag only leaves `LISB-TEJ` at {rt['ofs_S1']['s1']['LISB-TEJ']:.2f}), while true upstream origin `NORT-POR` stays at {nort['s1_local_a1']:.2f} (versus {rt['over_S1']['s1']['NORT-POR']:.2f} under symmetric undirected lag-1 subtraction `mean_t max(0, Y_t - 0.5 (W + W^T) Y_{{t-1}})`).
4. Validate chronologically by training on 2024-2025 (`week_index < 104`) and scoring held-out 2026 (`week_index >= 104`) weekly `LISB-TEJ` syndromic consultation RMSE (F1 RMSE {fal['f1']['golden']:.2f} versus {fal['f1']['rigorous']:.2f} univariate AR(1), {fal['f1']['direct']:.2f} raw mean, {fal['f1']['ofs']:.2f} 1-lag spatial only, and {fal['f1']['over']:.2f} symmetric undirected subtraction plus seasonality).

Result: Local-origin transmission anomaly `A1` is {_fmt_res('s1_local_a1', 's1_band')} (six-district mean {fig['step1_mean']:.2f}, band {b1_m[0]:.2f} to {b1_m[1]:.2f}).

### Independent step 2: 36-month washout incident episode excess (A2)

1. Load `ehr_patient_encounter_history_2020_2026.csv` ({ctrl['s2_raw_rows']:,} raw rows), drop {ctrl['s2_dups_dropped']:,} exact `encounter_id` replays to keep {ctrl['s2_clean_rows']:,} unique clinical encounters across {p2['n_patients_2026']:,} patients seen in 2026 (patient-level first-2026 scoring and all-2026 encounter scoring produce identical 36-month washout counts because any same-year repeat has a prior encounter within 12 months), standardize {ctrl['s2_slash_dates']:,} Portuguese slash dates, and map {ctrl['s2_legacy_mapped']:,} pre-2025 legacy codes via `district_code_crosswalk.csv`. Join `ehr_platform_cutover_log_2026.csv` to obtain each district's warehouse onboarding month (`ALGA-FAR` month 66 = July 2025 versus month 0 or 24 across the five full-history reference districts) and enrolled sentinel catchment population (`12 * enrolled_catchment_pop_100k` resident-months).
2. For each patient's first 2026 encounter (`month_index` 72 to 83), compute visible look-back depth `L_obs = month_index - cutover_month_index` and prior inter-episode gap. On the five full-history districts (`L_obs >= 36`), estimate tier-specific empirical survival ratios `R_tier(L) = P(no prior in 36m | no prior in L, tier)` for `L = 1..36`: `CHRONIC_HIGH` exhibits steep mid-window recurrence (`R_chronic(6) = {p2['s36_s6_chronic']:.3f}`, `R_chronic(12) = {p2['s36_s12_chronic']:.3f}`) compared with `GENERAL` (`R_general(6) = {p2['s36_s6_general']:.3f}`, `R_general(12) = {p2['s36_s12_general']:.3f}`), whereas the unstratified pooled 12-month ratio reads `{p2['s36_s12_pooled']:.3f}`.
3. Score exact observed 36-month washout incident rates in the five full-history districts and weight every apparent 2026 clean encounter in `ALGA-FAR` (`{alga['chronic_share_2026_pct']:.1f}%` `CHRONIC_HIGH` share) by `R_tier(L_obs)` divided by `12 * enrolled_catchment_pop_100k` per Section 2.2: `ALGA-FAR` lands at `A2 = {alga['s2_washout_a2']:.2f}` (versus {rt['rigorous']['s2']['ALGA-FAR']:.2f} under a common 6-month washout window, {rt['direct']['s2']['ALGA-FAR']:.2f} first-in-file raw, and {rt['ofs_S2']['s2']['ALGA-FAR']:.2f} pooled unstratified equalisation), while `CENT-COI` records {cent['s2_washout_a2']:.2f} (versus {rt['over_S2']['s2']['CENT-COI']:.2f} when applying `R_chronic(6) = {p2['s36_s6_chronic']:.3f}` uniformly to all 6-month washout counts).
4. Validate by leave-one-district-out synthetic July-2025 truncation across the five full-history districts, artificially censoring pre-month-66 encounters and scoring predicted versus true 36-month washout rates across `district x clinical_risk_tier` cells (F2 RMSE {fal['f2']['golden']:.2f} versus {fal['f2']['rigorous']:.2f} common 6-month washout, {fal['f2']['direct']:.2f} raw truncated, {fal['f2']['ofs']:.2f} pooled unstratified ratio, and {fal['f2']['over']:.2f} uniform `R_chronic(6)` applied to 6-month clean counts).

Result: 36-month washout incident episode excess `A2` is {_fmt_res('s2_washout_a2', 's2_band')} (six-district mean {fig['step2_mean']:.2f}, band {b2_m[0]:.2f} to {b2_m[1]:.2f}).

### Independent step 3: Environmental-sentinel excess incidence (A3)

1. Load `sentinel_exposure_surveillance_2024_2026.csv` ({ctrl['s3_raw_rows']:,} raw rows; drop {ctrl['s3_dups_dropped']:,} exact `sentinel_obs_id` replays to keep {ctrl['s3_clean_rows']:,} rows; standardize {ctrl['s3_slash_dates']:,} slash dates; map {ctrl['s3_legacy_mapped']:,} legacy codes), `paired_assay_qc_panel_2025_2026.csv` ({ctrl['rep_raw_rows']:,} raw rows; drop {ctrl['rep_dups_dropped']:,} exact `replicate_pair_id` replays to keep {ctrl['rep_clean_rows']:,} paired aliquots), and `environmental_outlook_2027.xlsx` (`Environmental_Outlook_2027`), retaining the 6 `ACTIVE_2027` rows while dropping {ctrl['drafts_dropped_outlook']} superseded `DRAFT_2026` rows.
2. Estimate classical assay measurement-error variance by platform directly from the blinded split-sample replicate differences (`var_u = 0.5 * Var(reading_split_a - reading_split_b)`): `FIELD_PORTABLE` exhibits error variance `{p3['var_u_portable']:.3f}` (reliability `lambda_port = {p3['lam_portable']:.3f}`) and `REGIONAL_LAB` exhibits error variance `{p3['var_u_lab']:.3f}` (reliability `lambda_lab = {p3['lam_lab']:.3f}`; pooled reliability `{p3['lam_pool']:.3f}`). Partial out district fixed effects, annual Fourier seasonality, and platform indicator, then run tier-specific regression calibration (`x_hat = lambda_tier * w_resid`) to recover de-attenuated exposure sensitivity `beta_regcal = {p3['beta_regcal']:.2f}` (confirmed by symmetric cross-aliquot IV `beta_iv_sym = {p3['beta_iv_sym']:.2f}` and tier MoM `{p3['beta_mom_tier']:.2f}`). By contrast, district-season FE-OLS attenuates by ~74% to `{p3['beta_fe_ols']:.2f}`, regional-lab-only OLS reads `{p3['beta_lab_ols']:.2f}`, and dividing lab-only OLS by pooled reliability overshoots to `{p3['beta_over']:.2f}`.
3. Compute each district's underlying baseline (`alpha_d = mean(y_d - beta * w_d)`) and project Winter-Spring 2027 sentinel excess `A3_d = alpha_d + beta * outlook_sentinel_load_2027` per Section 2.3: high-load `BEIR-VIS` (outlook `{beir['outlook_2027']:.2f}`) reaches `A3 = {beir['s3_sentinel_a3']:.2f}` (versus {rt['rigorous']['s3']['BEIR-VIS']:.2f} under FE-OLS and {rt['ofs_S3']['s3']['BEIR-VIS']:.2f} under lab-only OLS), while `ALEN-EVO` (outlook `{alen['outlook_2027']:.2f}`) sits at {alen['s3_sentinel_a3']:.2f} (versus {rt['over_S3']['s3']['ALEN-EVO']:.2f} under mixed-tier over-correction).
4. Validate on the 2,400 blinded split-sample replicates by grouping residualized Split-B calibrated exposure into quartiles and scoring each slope's predicted quartile excess incidence against observed replicate incidence (F3 RMSE {fal['f3']['golden']:.2f} versus {fal['f3']['rigorous']:.2f} FE-OLS, {fal['f3']['direct']:.2f} pooled OLS, {fal['f3']['ofs']:.2f} lab-only OLS, and {fal['f3']['over']:.2f} mixed-tier over-correction).

Result: Environmental-sentinel excess incidence `A3` is {_fmt_res('s3_sentinel_a3', 's3_band')} (six-district mean {fig['step3_mean']:.2f}, band {b3_m[0]:.2f} to {b3_m[1]:.2f}).

### Combine

Sum each district's three independent component rates at full floating-point precision per `IRVEP_Surveillance_Response_Standard_2027.pdf` Section 2 (`Total = A1 + A2 + A3`) and classify against the inclusive `90` excess episodes per 100,000 resident-months Stage 2 activation threshold: {combine_str}. Six-district unweighted mean index equals {fig['network_mean_anomaly_index']:.2f} (Stage 2 three-district mean {fig['stage2_mean_anomaly_index']:.2f}), with minimum clearance from the 90 line equal to {fig['min_clearance']:.2f} (`ALEN-EVO`). Across all {cart['n_combos']:,} Cartesian combinations of the {fig['n_per_step_variants']} Step 1, {fig['n_per_step_variants']} Step 2, and {fig['n_per_step_variants']} Step 3 blind estimators, {cart['n_flips']} flip any district's Stage 2 designation (minimum Cartesian margin {cart['min_margin']:.2f}).

## Alternative Answers / Paths

Valid routes:
- Step 1 three-lag spatial-lag panel with 2-harmonic Fourier seasonality, 1-harmonic Fourier 2-lag panel, and dynamic VARX including own 1-week lag: place `LISB-TEJ` at {vr['V_S1_spatial_2lag_four1']['s1']['LISB-TEJ']:.2f} to {vr['V_S1_spatial_3lag_four']['s1']['LISB-TEJ']:.2f} and `NORT-POR` at {vr['V_S1_spatial_2lag_four1']['s1']['NORT-POR']:.2f} to {vr['V_S1_spatial_3lag_four']['s1']['NORT-POR']:.2f}, keeping every designation unchanged.
- Step 1 Huber-robust spatial-lag regression and ridge-regularized spatial-lag panel: place `LISB-TEJ` at {vr['V_S1_ridge_spatial']['s1']['LISB-TEJ']:.2f} to {vr['V_S1_huber_four']['s1']['LISB-TEJ']:.2f} and `NORT-POR` at {vr['V_S1_ridge_spatial']['s1']['NORT-POR']:.2f} to {vr['V_S1_huber_four']['s1']['NORT-POR']:.2f}, keeping every designation unchanged.
- Step 2 parametric inter-episode survival models (right-censored 36-month Weibull MLE and 36-month mixture Weibull/lognormal fits): place `ALGA-FAR` at {vr['V_S2_weibull_36m']['s2']['ALGA-FAR']:.2f} to {vr['V_S2_lognorm_tier']['s2']['ALGA-FAR']:.2f} and `CENT-COI` at {vr['V_S2_weibull_tier']['s2']['CENT-COI']:.2f}, keeping every designation unchanged.
- Step 2 common 6-month washout anchor rescaled by empirical-KM and parametric Weibull tier washout ratios: place `ALGA-FAR` at {vr['V_S2_common6m_km']['s2']['ALGA-FAR']:.2f} to {vr['V_S2_common6m_weib']['s2']['ALGA-FAR']:.2f} and `CENT-COI` at {vr['V_S2_common6m_weib']['s2']['CENT-COI']:.2f} to {vr['V_S2_common6m_km']['s2']['CENT-COI']:.2f}, keeping every designation unchanged.
- Step 3 symmetric split-sample cross-aliquot IV, tier-specific method-of-moments EIV, and plug-in Gaussian structural EIV MLE: place `BEIR-VIS` at {vr['V_S3_iv_sym']['s3']['BEIR-VIS']:.2f} to {vr['V_S3_eiv_mle']['s3']['BEIR-VIS']:.2f} and `ALEN-EVO` at {vr['V_S3_iv_sym']['s3']['ALEN-EVO']:.2f} to {vr['V_S3_eiv_mle']['s3']['ALEN-EVO']:.2f}, keeping every designation unchanged.
- Step 3 closed-form inverse SIMEX and MoM-calibrated Deming orthogonal regression: both agree identically at `BEIR-VIS` {vr['V_S3_simex_inv']['s3']['BEIR-VIS']:.2f} and `ALEN-EVO` {vr['V_S3_simex_inv']['s3']['ALEN-EVO']:.2f}, filing identical Stage 2 designations across all {cart['n_combos']:,} Cartesian combinations.

Tempting wrong approaches:
- Standard rigorous surveillance workflow using univariate district AR(1) baselines without directed spatial lags (Step 1), common 6-month EHR washout equalisation across districts (Step 2), and district-season FE-OLS on noisy sentinel readings without replicate de-attenuation (Step 3): wrongly activates `LISB-TEJ` ({rt['rigorous']['tot']['LISB-TEJ']:.2f}) and `ALGA-FAR` ({rt['rigorous']['tot']['ALGA-FAR']:.2f}) while wrongly clearing `BEIR-VIS` ({rt['rigorous']['tot']['BEIR-VIS']:.2f}), ruled out by composite out-of-sample falsification F1-F3 ({fal['composite']['rigorous']:.2f}x versus 1.00x golden; `F1` {fal['f1']['rigorous']:.2f} vs {fal['f1']['golden']:.2f}, `F2` {fal['f2']['rigorous']:.2f} vs {fal['f2']['golden']:.2f}, `F3` {fal['f3']['rigorous']:.2f} vs {fal['f3']['golden']:.2f}).
- Over-simplified uniform corrections applying symmetric undirected lag-1 subtraction `mean_t max(0, Y_t - 0.5 (W + W^T) Y_{{t-1}})` (Step 1), uniform `R_chronic(6)` applied to all 6-month washout counts (Step 2), and dividing regional-lab OLS by pooled reliability (Step 3): wrongly clear `NORT-POR` ({rt['over_S1']['tot']['NORT-POR']:.2f} under Step 1 over-correction) and `CENT-COI` ({rt['over_S2']['tot']['CENT-COI']:.2f} under Step 2 over-correction) while wrongly activating `ALEN-EVO` ({rt['over_S3']['tot']['ALEN-EVO']:.2f} under Step 3 over-correction), ruled out by composite falsification F1-F3 ({fal['composite']['over']:.2f}x versus 1.00x golden).
"""

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"Wrote {out_path} ({len(body):,} bytes).")


if __name__ == "__main__":
    write_submission()
