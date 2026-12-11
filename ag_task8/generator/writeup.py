#!/usr/bin/env python3
"""Emit ag_task8/submission.md strictly from generator/figures.json in 2026-12-07 v6 house style."""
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

    order = fig["ranked_regions"]
    rg = fig["regions"]
    ctrl = fig["controls"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    rt = fig["routes"]
    vr = fig["variants"]
    cart = fig["cartesian"]
    int_list = fig["call_intervention"]
    std_list = fig["call_standard"]
    letters = "abcdef"

    def _fmt_ask(key: str, band_key: str) -> str:
        lines = []
        for ch, r in zip(letters, order):
            rec = rg[r]
            lo, hi = rec[band_key]
            lines.append(
                f"   {ch}. {r} ({rec['region_name']}): {rec[key]:.2f} per 1,000 patient-years "
                f"(band {lo:.2f} to {hi:.2f})."
            )
        return "\n".join(lines)

    def _fmt_res(key: str, band_key: str) -> str:
        parts = []
        for r in order:
            rec = rg[r]
            lo, hi = rec[band_key]
            parts.append(f"`{r}` {rec[key]:.2f} (band {lo:.2f} to {hi:.2f})")
        return ", ".join(parts[:-1]) + ", and " + parts[-1]

    kobe, aarh, oden = rg["KOBE-HOV"], rg["AARH-MID"], rg["ODEN-SYD"]
    aalb, rosk, esbj = rg["AALB-NOR"], rg["ROSK-SJA"], rg["ESBJ-VES"]
    p1, p2, p3 = fp["s1"], fp["s2"], fp["s3"]
    b1_m = fig["step_bands"]["S1"]["MEAN_6_REGIONS"]
    b2_m = fig["step_bands"]["S2"]["MEAN_6_REGIONS"]
    b3_m = fig["step_bands"]["S3"]["MEAN_6_REGIONS"]

    int_str = ", ".join(f"`{r}` ({rg[r]['total_nonpersistence_rate']:.2f})" for r in int_list[:-1]) + f", and `{int_list[-1]}` ({rg[int_list[-1]]['total_nonpersistence_rate']:.2f})"
    std_str = f"`{std_list[0]}` ({rg[std_list[0]]['total_nonpersistence_rate']:.2f}) and `{std_list[1]}` ({rg[std_list[1]]['total_nonpersistence_rate']:.2f})"

    combine_str = ", ".join(
        f"`{r}` {rg[r]['total_nonpersistence_rate']:.2f} per 1,000 patient-years "
        f"(F1 {rg[r]['s1_adverse_f1']:.2f}, F2 {rg[r]['s2_lapsing_f2']:.2f}, F3 {rg[r]['s3_formulary_f3']:.2f}, "
        f"{rg[r]['classification']})"
        for r in order
    )

    body = f"""## Tags

Domain: Pharmacology, Pharmacoepidemiology & Safety (medication adherence & persistence)
Task type: Medication Adherence & Chronic Therapy Persistence Triage
Analysis type: Descriptive Distribution

## Final Recommendation

Mandate **Adherence Intervention** (`INTERVENTION_REQUIRED`, inclusive `>= 160` expected discontinuations per 1,000 chronic patient-years under `DRPDN-ADH-2027`) in {int_str}, and retain **Standard Monitoring** (`STANDARD_MONITORING`, `< 160`) in {std_str} for calendar year 2027. Across the three independent clinical channels, estimating the nonlinear jump in adverse discontinuations at consecutive refill cycles 5 and 6 keeps middle-cycle `ROSK-SJA` at `F1 = {rosk['s1_adverse_f1']:.2f}` and lifts aging `KOBE-HOV` to `F1 = {kobe['s1_adverse_f1']:.2f}`, dividing fixed clinical pharmacist outreach capacity by 2027 enrolled panel size lifts expanding `ODEN-SYD` to `F2 = {oden['s2_lapsing_f2']:.2f}`, and integrating renewal-anniversary biosimilar exposure raises `ESBJ-VES` to `F3 = {esbj['s3_formulary_f3']:.2f}` while keeping April-2027 adopter `AALB-NOR` at `F3 = {aalb['s3_formulary_f3']:.2f}`.

## Supplementary Questions

### drpdn_2027_nonpersistence_model.xlsx

Linked seven-tab pharmacovigilance model connecting independent schedules for multi-cycle adverse discontinuations (`F1`), fixed-capacity outreach-adjusted routine lapsing (`F2`), and renewal-anniversary formulary conversion discontinuations (`F3`) into the 2027 regional intervention decision table, threshold comparison chart, {fig['n_step_variants']}-variant sensitivity battery, and historical falsification diagnostics.

### drpdn_2027_regional_interventions.csv

Region-level six-row 2027 intervention classification register carrying each active Danish network's `F1`, `F2`, `F3`, combined non-persistence rate, margin versus 160, and final statutory classification.

### drpdn_2027_safety_board_deck.pptx

Six-slide executive safety briefing opening on the four flagged intervention regions (`{int_list[0]}`, `{int_list[1]}`, `{int_list[2]}`, `{int_list[3]}`) against the 160 line alongside each region's three-channel breakdown, identification diagnostics, and cross-specification robustness audit.

1. **Multi-cycle adverse discontinuation rate `F1` (per 1,000 patient-years) across all six regions (six-region mean {fig['step1_mean']:.2f}, band {b1_m[0]:.2f} to {b1_m[1]:.2f}):**
{_fmt_ask('s1_adverse_f1', 's1_band')}

2. **Outreach-adjusted routine lapsing rate `F2` (per 1,000 patient-years) across all six regions (six-region mean {fig['step2_mean']:.2f}, band {b2_m[0]:.2f} to {b2_m[1]:.2f}):**
{_fmt_ask('s2_lapsing_f2', 's2_band')}

3. **Formulary conversion discontinuation rate `F3` (per 1,000 patient-years) across all six regions (six-region mean {fig['step3_mean']:.2f}, band {b3_m[0]:.2f} to {b3_m[1]:.2f}):**
{_fmt_ask('s3_formulary_f3', 's3_band')}

## Step-by-Step

### Independent step 1: Multi-cycle adverse discontinuation rate (F1)

1. Load `regional_pharmacy_roster_2027.xlsx` (`Regional_Roster_2027`) and `cohort_cycle_mix_plan_2027.xlsx` (`Cohort_Cycle_Mix_2027`), filtering strictly on `status = ACTIVE_2027` to retain the {ctrl['active_regions']} active Danish regions while dropping {ctrl['drafts_dropped_roster']} roster and {ctrl['drafts_dropped_mix']} cycle-mix `DRAFT_2026` rows per `DRPDN_Adherence_Intervention_Standard_2027.pdf` Section 1.1; exclude the three non-clinical support files (`drpdn_depot_courier_audit_2026.pdf`, `pharmacy_packaging_supplies_2026.csv`, and `warehouse_hvac_energy_2026.xlsx`) per Section 1.2.
2. Load `titration_cycle_adverse_events_2024_2026.csv` ({ctrl['s1_raw_rows']:,} raw rows), drop {ctrl['s1_dups_dropped']:,} exact `cycle_obs_id` replays to keep {ctrl['s1_clean_rows']:,} unique patient-cycle observations, standardize {ctrl['s1_slash_dates']:,} Danish slash (`DD/MM/YYYY`) dates, and map {ctrl['s1_legacy_mapped']:,} pre-2025 legacy regional identifiers via `region_code_crosswalk.csv`.
3. Fit an additive region plus discrete cycle-indicator (`k = 1..6`) Poisson rate model across all 36 region-by-cycle strata, recovering flat baseline adverse discontinuation through cycles 1 to 4 (`cycle_1 = {p1['cycle_1']:.2f}`, `cycle_4 = {p1['cycle_4']:.2f}` per 1,000 patient-years) followed by a steep threshold rise at cycles 5 and 6 (`cycle_5 = {p1['cycle_5']:.2f}`, `cycle_6 = {p1['cycle_6']:.2f}`). Weighting each region's fitted cycle rates by its approved 2027 cohort cycle mix per Section 2.1 puts middle-cycle `ROSK-SJA` at `F1 = {rosk['s1_adverse_f1']:.2f}` (versus {rt['rigorous']['s1']['ROSK-SJA']:.2f} under a linear-in-cycle regression and {rt['direct']['s1']['ROSK-SJA']:.2f} raw historical average) and aging `KOBE-HOV` ({kobe['mix_2027_c56_pct']:.1f}% in cycles 5-6) at `F1 = {kobe['s1_adverse_f1']:.2f}` (versus {rt['rigorous']['s1']['KOBE-HOV']:.2f} linear, {rt['ofs_S1']['s1']['KOBE-HOV']:.2f} binary repeated-cycle split, and {rt['direct']['s1']['KOBE-HOV']:.2f} raw average).
4. Validate chronologically by training on 2024-2025 and scoring held-out 2026 cycle-level adverse rates across cycles 1 to 6: discrete cycle modeling achieves F1 RMSE {fal['f1']['golden']:.2f} versus {fal['f1']['rigorous']:.2f} linear-in-cycle, {fal['f1']['direct']:.2f} raw pooled mean, {fal['f1']['ofs']:.2f} binary split, and {fal['f1']['over']:.2f} uniform cycle-3+ peak assumption.

Result: Multi-cycle adverse discontinuation rate `F1` is {_fmt_res('s1_adverse_f1', 's1_band')} (six-region mean {fig['step1_mean']:.2f}, band {b1_m[0]:.2f} to {b1_m[1]:.2f}).

"""

    def _mm(*vals):
        return min(vals), max(vals)

    s1_r_lo, s1_r_hi = _mm(vr['V_S1_wls_add_fe']['s1']['ROSK-SJA'], vr['V_S1_pois_log_fe']['s1']['ROSK-SJA'], vr['V_S1_hinge_spline']['s1']['ROSK-SJA'])
    s1_k_lo, s1_k_hi = _mm(vr['V_S1_wls_add_fe']['s1']['KOBE-HOV'], vr['V_S1_pois_log_fe']['s1']['KOBE-HOV'], vr['V_S1_hinge_spline']['s1']['KOBE-HOV'])
    s1_eb_r_lo, s1_eb_r_hi = _mm(vr['V_S1_cell_eb300']['s1']['ROSK-SJA'], vr['V_S1_yr2526_only']['s1']['ROSK-SJA'])
    s1_eb_k_lo, s1_eb_k_hi = _mm(vr['V_S1_cell_eb300']['s1']['KOBE-HOV'], vr['V_S1_yr2526_only']['s1']['KOBE-HOV'])
    s2_o_lo, s2_o_hi = _mm(vr['V_S2_wls_seas']['s2']['ODEN-SYD'], vr['V_S2_huber_seas']['s2']['ODEN-SYD'], vr['V_S2_pois_mle_noseas']['s2']['ODEN-SYD'])
    s2_a_lo, s2_a_hi = _mm(vr['V_S2_wls_seas']['s2']['AALB-NOR'], vr['V_S2_huber_seas']['s2']['AALB-NOR'], vr['V_S2_pois_mle_noseas']['s2']['AALB-NOR'])
    s2_cf_o_lo, s2_cf_o_hi = _mm(vr['V_S2_count_ols']['s2']['ODEN-SYD'], vr['V_S2_first_diff']['s2']['ODEN-SYD'])
    s2_cf_a_lo, s2_cf_a_hi = _mm(vr['V_S2_count_ols']['s2']['AALB-NOR'], vr['V_S2_first_diff']['s2']['AALB-NOR'])
    s2_al_o_lo, s2_al_o_hi = _mm(vr['V_S2_actlog_cal']['s2']['ODEN-SYD'], vr['V_S2_joint_actlog_mle']['s2']['ODEN-SYD'])
    s2_al_a_lo, s2_al_a_hi = _mm(vr['V_S2_actlog_cal']['s2']['AALB-NOR'], vr['V_S2_joint_actlog_mle']['s2']['AALB-NOR'])
    s2_al_r_lo, s2_al_r_hi = _mm(vr['V_S2_actlog_cal']['s2']['ROSK-SJA'], vr['V_S2_joint_actlog_mle']['s2']['ROSK-SJA'])
    s3_e_lo, s3_e_hi = _mm(vr['V_S3_wls_cell']['s3']['ESBJ-VES'], vr['V_S3_pois_log']['s3']['ESBJ-VES'], vr['V_S3_did_2way']['s3']['ESBJ-VES'])
    s3_a_lo, s3_a_hi = _mm(vr['V_S3_wls_cell']['s3']['AALB-NOR'], vr['V_S3_pois_log']['s3']['AALB-NOR'], vr['V_S3_did_2way']['s3']['AALB-NOR'])
    s3_c_e_lo, s3_c_e_hi = _mm(vr['V_S3_cohort_mo_wls']['s3']['ESBJ-VES'], vr['V_S3_yr2526_only']['s3']['ESBJ-VES'])
    s3_c_a_lo, s3_c_a_hi = _mm(vr['V_S3_cohort_mo_wls']['s3']['AALB-NOR'], vr['V_S3_yr2526_only']['s3']['AALB-NOR'])

    body_step23 = f"""### Independent step 2: Outreach-adjusted routine lapsing rate (F2)

1. Load `monthly_outreach_lapsing_panel_2024_2026.csv` ({ctrl['s2_raw_rows']:,} raw rows), drop {ctrl['s2_dups_dropped']:,} exact `panel_row_id` replays to keep {ctrl['s2_clean_rows']:,} balanced region-month observations, standardize {ctrl['s2_slash_dates']:,} Danish slash dates, and map {ctrl['s2_legacy_mapped']:,} pre-2025 legacy codes via `region_code_crosswalk.csv`. Load `outreach_staffing_plan_2027.xlsx` (`Outreach_Staffing_2027`), retaining the 6 `ACTIVE_2027` rows while dropping {ctrl['drafts_dropped_staff']} `DRAFT_2026` rows.
2. Fit a seasonal Poisson maximum-likelihood rate model with regional gross baselines, first-order Fourier monthly seasonality (`season_t = 1 + c*cos(2*pi*m/12) + s*sin(2*pi*m/12)`), and fixed absolute outreach resolution per team-year (`rate_{{r,t}} = alpha_r * season_t - theta * (teams_{{r,t}} / enrolled_k_{{r,t}})`), recovering `theta = {p2['theta_pois_mle']:.2f}` averted lapses per team-year (corroborated by WLS `{p2['theta_wls']:.2f}`, monthly count OLS `{p2['theta_count_ols']:.2f}`, and weekly case closures in `clinical_outreach_activity_log_2026.csv` at `{p2['theta_actlog']:.2f}`).
3. Evaluate each region at its approved 2027 enrolled panel and team count (`F2_r = alpha_r - theta * (planned_teams_r / planned_enrolled_k_r)`) per Section 2.2: expanding `ODEN-SYD` ({oden['plan_enr_k']:.2f}k enrolled patients on {oden['plan_teams']} team) reaches `F2 = {oden['s2_lapsing_f2']:.2f}` (versus {rt['rigorous']['s2']['ODEN-SYD']:.2f} under a proportional team-count rate model, {rt['ofs_S2']['s2']['ODEN-SYD']:.2f} under a log-proportional team model, and {rt['direct']['s2']['ODEN-SYD']:.2f} carrying 2026 rates forward), while contracting `AALB-NOR` ({aalb['plan_enr_k']:.2f}k on {aalb['plan_teams']} teams) drops to `F2 = {aalb['s2_lapsing_f2']:.2f}` (versus {rt['rigorous']['s2']['AALB-NOR']:.2f} proportional and {rt['over_S2']['s2']['AALB-NOR']:.2f} stripping outreach credit).
4. Validate chronologically by training on 2024-2025 and predicting 2026 regional annual lapsing rates under observed organic enrollment shifts: fixed-count load-dilution modeling achieves F2 RMSE {fal['f2']['golden']:.2f} versus {fal['f2']['rigorous']:.2f} proportional team-count, {fal['f2']['direct']:.2f} 2025 carry-forward, {fal['f2']['ofs']:.2f} log-proportional team, and {fal['f2']['over']:.2f} zero-outreach gross baseline.

Result: Outreach-adjusted routine lapsing rate `F2` is {_fmt_res('s2_lapsing_f2', 's2_band')} (six-region mean {fig['step2_mean']:.2f}, band {b2_m[0]:.2f} to {b2_m[1]:.2f}).

### Independent step 3: Formulary conversion discontinuation rate (F3)

1. Load `formulary_renewal_discontinuations_2024_2026.csv` ({ctrl['s3_raw_rows']:,} raw rows), drop {ctrl['s3_dups_dropped']:,} exact `formulary_obs_id` replays to keep {ctrl['s3_clean_rows']:,} patient-month observations, standardize {ctrl['s3_slash_dates']:,} Danish slash dates, and map {ctrl['s3_legacy_mapped']:,} pre-2025 legacy codes via `region_code_crosswalk.csv`. Load `formulary_transition_schedule_2027.xlsx` (`Formulary_Transition_2027`), retaining the 6 `ACTIVE_2027` schedules while dropping {ctrl['drafts_dropped_form']} `DRAFT_2026` drafts.
2. For each historical patient record, determine exact biosimilar conversion status from the region's `transition_effective_date` and the patient's `renewal_anniversary_month` (`1..12`), since existing patients convert strictly on their first annual renewal anniversary on or after the regional policy effective date. Fit an additive Poisson rate model (`rate_{{r,c}} = alpha_r + delta_bio * converted`), recovering steady-state biosimilar excess discontinuation `delta_bio = {p3['delta_pois_add']:.2f}` per 1,000 patient-years (confirmed by cell WLS `{p3['delta_wls_cell']:.2f}`, converted-exposure-weighted within-region DiD `{p3['delta_did_2way']:.2f}`, and aggregate cohort-share monthly WLS `{p3['delta_cohort_wls']:.2f}`).
3. Integrate each region's exact 2027 monthly biosimilar exposure share across all 12 calendar months per Section 2.3: `ESBJ-VES` (effective `2026-07-01`) moves from {p3['esbj_h2_2026_share_pct']:.1f}% exposure in H2-2026 to {p3['esbj_2027_share_pct']:.1f}% across 2027, lifting `F3` to {esbj['s3_formulary_f3']:.2f} (versus {rt['rigorous']['s3']['ESBJ-VES']:.2f} carrying H2-2026 post-policy run-rates forward and {rt['direct']['s3']['ESBJ-VES']:.2f} full-year 2026 average), while `AALB-NOR` (effective `2027-04-01`) carries {p3['aalb_2027_share_pct']:.1f}% 2027 exposure at `F3 = {aalb['s3_formulary_f3']:.2f}` (versus {rt['over_S3']['s3']['AALB-NOR']:.2f} under an immediate 100% policy-date jump).
4. Validate chronologically by training on 2024-2025 and predicting 2026 half-year rates across converting regions (`AARH-MID`, `ROSK-SJA`, `ESBJ-VES`): renewal-anniversary exposure integration achieves F3 RMSE {fal['f3']['golden']:.2f} versus {fal['f3']['rigorous']:.2f} H2-2025 carry-forward, {fal['f3']['direct']:.2f} 2025 average, {fal['f3']['ofs']:.2f} unadjusted post-policy step, and {fal['f3']['over']:.2f} instant 100% policy-date conversion.

Result: Formulary conversion discontinuation rate `F3` is {_fmt_res('s3_formulary_f3', 's3_band')} (six-region mean {fig['step3_mean']:.2f}, band {b3_m[0]:.2f} to {b3_m[1]:.2f}).

### Combine

Sum each region's three independent clinical channel rates at full precision per `DRPDN_Adherence_Intervention_Standard_2027.pdf` Section 2 (`Total = F1 + F2 + F3`) and classify against the inclusive `160` discontinuations per 1,000 patient-years threshold: {combine_str}. Six-region unweighted mean equals {fig['network_mean_rate']:.2f} (flagged four-region mean {fig['intervention_mean_rate']:.2f}; standard two-region mean {fig['standard_mean_rate']:.2f}), with minimum clearance from 160 equal to {fig['min_clearance']:.2f} (`ODEN-SYD`). Across all {cart['n_combos']:,} Cartesian combinations of the {fig['n_s1_variants']} Step 1, {fig['n_s2_variants']} Step 2, and {fig['n_s3_variants']} Step 3 blind estimators, {cart['n_flips']} flip any region's classification (minimum Cartesian margin {cart['min_margin']:.2f}).

## Alternative Answers / Paths

Valid routes:
- Step 1 exposure-weighted additive cycle-factor WLS, log-link Poisson GLM, and piecewise hinge spline with knots at cycles 3 and 4: place `ROSK-SJA` at {s1_r_lo:.2f} to {s1_r_hi:.2f} and `KOBE-HOV` at {s1_k_lo:.2f} to {s1_k_hi:.2f}, keeping all six classifications unchanged.
- Step 1 empirical-Bayes cell shrinkage and 2025-2026 sub-window cycle Poisson fits: place `ROSK-SJA` at {s1_eb_r_lo:.2f} to {s1_eb_r_hi:.2f} and `KOBE-HOV` at {s1_eb_k_lo:.2f} to {s1_eb_k_hi:.2f}, keeping all six classifications unchanged.
- Step 2 exposure-weighted WLS, Huber-robust regression, and unseasonal Poisson MLE on `teams / enrolled_k`: place `ODEN-SYD` at {s2_o_lo:.2f} to {s2_o_hi:.2f} and `AALB-NOR` at {s2_a_lo:.2f} to {s2_a_hi:.2f}, keeping all six classifications unchanged.
- Step 2 direct monthly count OLS, annual first-difference regression, direct activity-log calibration (`theta = {p2['theta_actlog']:.2f}`), and joint panel plus activity-log Poisson MLE (`theta = {p2['theta_joint_actlog']:.2f}`): place `ODEN-SYD` at {min(s2_cf_o_lo, s2_al_o_lo):.2f} to {max(s2_cf_o_hi, s2_al_o_hi):.2f}, `AALB-NOR` at {min(s2_cf_a_lo, s2_al_a_lo):.2f} to {max(s2_cf_a_hi, s2_al_a_hi):.2f}, and `ROSK-SJA` at {s2_al_r_lo:.2f} to {s2_al_r_hi:.2f}, keeping all six classifications unchanged.
- Step 3 cell WLS, log-link Poisson GLM, and converted-exposure-weighted within-region difference-in-differences on renewal-converted patient exposure: place `ESBJ-VES` at {s3_e_lo:.2f} to {s3_e_hi:.2f} and `AALB-NOR` at {s3_a_lo:.2f} to {s3_a_hi:.2f}, keeping all six classifications unchanged.
- Step 3 aggregate region-month theoretical cohort-share WLS and 2025-2026 sub-window Poisson estimation: place `ESBJ-VES` at {s3_c_e_lo:.2f} to {s3_c_e_hi:.2f} and `AALB-NOR` at {s3_c_a_lo:.2f} to {s3_c_a_hi:.2f}, filing identical intervention designations across all {cart['n_combos']:,} Cartesian combinations.

Tempting wrong approaches:
- Standard rigorous surveillance workflow using linear-in-cycle WLS (Step 1), proportional team-count rate regression ignoring 2027 enrollment dilution (Step 2), and H2-2026 post-policy run-rates ignoring staggered renewal exposure (Step 3): wrongly flags `ROSK-SJA` ({rt['rigorous']['tot']['ROSK-SJA']:.2f}) while wrongly clearing `ODEN-SYD` ({rt['rigorous']['tot']['ODEN-SYD']:.2f}), ruled out by composite out-of-time falsification F1-F3 ({fal['composite']['rigorous']:.2f}x versus 1.00x golden; `F1` {fal['f1']['rigorous']:.2f} vs {fal['f1']['golden']:.2f}, `F2` {fal['f2']['rigorous']:.2f} vs {fal['f2']['golden']:.2f}, `F3` {fal['f3']['rigorous']:.2f} vs {fal['f3']['golden']:.2f}).
- Over-simplified uniform corrections applying peak cycle-6 hazard to all cycles 3-6 (Step 1), stripping clinical outreach protection entirely (Step 2), and assuming immediate 100% biosimilar conversion on policy effective date (Step 3): wrongly flag `ROSK-SJA` ({rt['over_S1']['tot']['ROSK-SJA']:.2f} under Step 1 over-correction) and `AALB-NOR` ({rt['over_S2']['tot']['AALB-NOR']:.2f} under Step 2 over-correction and {rt['over_S3']['tot']['AALB-NOR']:.2f} under Step 3 over-correction), ruled out by composite falsification F1-F3 ({fal['composite']['over']:.2f}x versus 1.00x golden).
"""
    body = body + body_step23

    assert "\u2014" not in body and "\u2013" not in body, "Em/en dash found in submission.md!"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"Wrote {out_path} ({len(body):,} bytes).")


if __name__ == "__main__":
    write_submission()
