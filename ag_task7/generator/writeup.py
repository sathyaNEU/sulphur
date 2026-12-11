#!/usr/bin/env python3
"""Generate ag_task7/submission.md strictly from ag_task7/generator/figures.json (zero em/en dashes)."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)


def _rng_pair(*vals: float) -> tuple[float, float]:
    return min(vals), max(vals)


def write_submission(figures_path: str | None = None) -> None:
    figures_path = figures_path or os.path.join(HERE, "figures.json")
    fig = json.load(open(figures_path, encoding="utf-8"))

    order = fig["ranked_networks"]
    nets = fig["networks"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    rt = fig["routes"]
    ctrl = fig["controls"]
    cart = fig["cartesian"]
    rem_list = fig["call_remediation"]
    ok_list = fig["call_compliant"]
    vr = fig["variants"]

    # Always order valid-route interval endpoints ascending from figures.json (zero reversed bounds!)
    s1_z_lo, s1_z_hi = _rng_pair(vr["V_S1_ols_hub_proc"]["s1"]["ZURI-KSP"], vr["V_S1_ipw_proc_std"]["s1"]["ZURI-KSP"], vr["V_S1_huber_hub_proc"]["s1"]["ZURI-KSP"])
    s1_t_lo, s1_t_hi = _rng_pair(vr["V_S1_ols_hub_proc"]["s1"]["TICI-EOC"], vr["V_S1_ipw_proc_std"]["s1"]["TICI-EOC"], vr["V_S1_huber_hub_proc"]["s1"]["TICI-EOC"])
    s1_eb_lo, s1_eb_hi = _rng_pair(vr["V_S1_cell_std_eb25"]["s1"]["ZURI-KSP"], vr["V_S1_yr2026_only"]["s1"]["ZURI-KSP"])
    s2_g_lo, s2_g_hi = _rng_pair(vr["V_S2_iv_sym"]["s2"]["GENV-HUG"], vr["V_S2_mom_pool"]["s2"]["GENV-HUG"], vr["V_S2_mom_ch"]["s2"]["GENV-HUG"])
    s2_v_lo, s2_v_hi = _rng_pair(vr["V_S2_iv_sym"]["s2"]["VAUD-CHU"], vr["V_S2_mom_pool"]["s2"]["VAUD-CHU"], vr["V_S2_mom_ch"]["s2"]["VAUD-CHU"])
    s2_sd_lo, s2_sd_hi = _rng_pair(vr["V_S2_simex_inv"]["s2"]["GENV-HUG"], vr["V_S2_deming"]["s2"]["GENV-HUG"])
    s3_tm_lo, s3_tm_hi = _rng_pair(vr["V_S3_trim82_z25"]["s3"]["BASE-UNI"], vr["V_S3_mad_z28_lb4"]["s3"]["BASE-UNI"])
    s3_iq_lo, s3_iq_hi = _rng_pair(vr["V_S3_iqr_z25_lb4"]["s3"]["BASE-UNI"], vr["V_S3_logmad_z25"]["s3"]["BASE-UNI"])

    denom_str = ", ".join(f"`{h}` {fig['overrun_ep_denom_by_network'][h]}" for h in order)
    min_h = min(order, key=lambda h: abs(nets[h]["margin_vs_30500"]))
    f3_exact_str = (
        f"{fp['s3']['f3_2026_exact_pct']:.2f}% ({fp['s3']['f3_2026_miss_cnt']}/{fp['s3']['f3_2026_total_cnt']}"
        + (", floored at 0.50% for composite ratios)" if fp["s3"]["f3_2026_exact_pct"] < 0.5 else ")")
    )

    lines = [
        "# Submission Answer Blocks: ag_task7 (HMHQC Switzerland 2027 Surgical Episode Cost Remediation Benchmark)",
        "",
        "## Final Recommendation",
        "",
        f"Before the 2027 cantonal contracting freeze, the Helvetic Mutual Hospital Quality Consortium (HMHQC) should classify **{', '.join(rem_list)}** as **REMEDIATION_REQUIRED** (at or above the inclusive CHF 30,500 per comparable surgical episode benchmark under HMHQC-QUAL-2027) and classify **{', '.join(ok_list)}** as **BENCHMARK_COMPLIANT** (strictly below CHF 30,500). The three remediation networks average **CHF {fig['remediation_mean_episode_cost_chf']:,.2f}** per episode (`ZURI-KSP` CHF {nets['ZURI-KSP']['total_episode_cost_chf']:,.2f}, `BERN-INS` CHF {nets['BERN-INS']['total_episode_cost_chf']:,.2f}, `BASE-UNI` CHF {nets['BASE-UNI']['total_episode_cost_chf']:,.2f}), while the three compliant networks average **CHF {fig['compliant_mean_episode_cost_chf']:,.2f}** per episode (`GENV-HUG` CHF {nets['GENV-HUG']['total_episode_cost_chf']:,.2f}, `VAUD-CHU` CHF {nets['VAUD-CHU']['total_episode_cost_chf']:,.2f}, `TICI-EOC` CHF {nets['TICI-EOC']['total_episode_cost_chf']:,.2f}; consortium unweighted mean CHF {fig['consortium_mean_episode_cost_chf']:,.2f} per episode). Every active network clears the CHF 30,500 threshold by at least **CHF {fig['min_clearance']:,.2f}** (`{min_h}` at {nets[min_h]['margin_vs_30500']:+,.2f}), and all **{cart['n_combos']:,}** blind cross-specification combinations across the {fig['n_step_variants']}-variant battery file the exact same six compliance verdicts with **{cart['n_flips']} flips** (minimum Cartesian margin **CHF {cart['min_margin']:,.2f}**).",
        "",
        "| Rank | Network | Cantonal Hospital Network | C1 Hub Complication (CHF) | C2 Ref-Acuity Base (CHF) | C3 Surgical Overrun (CHF) | Total Episode Cost (CHF) | Margin vs 30,500 | 2027 Compliance Verdict |",
        "|---:|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for h in order:
        r = nets[h]
        lines.append(
            f"| {r['rank']} | `{h}` | {r['network_name']} | {r['s1_comp_c1']:,.2f} | {r['s2_base_c2']:,.2f} | {r['s3_overrun_c3']:,.2f} | **{r['total_episode_cost_chf']:,.2f}** | {r['margin_vs_30500']:+,.2f} | **{r['verdict']}** |"
        )

    lines += [
        "",
        "Deliverable shipped in `golden.zip`: linked, LibreOffice Calc-verified Excel workbook `hmhqc_2027_surgical_cost_benchmark.xlsx` (7 sheets: `00_Executive_Summary` with stacked component chart, `01_Step1_Hub_Complications`, `02_Step2_Acuity_EIV`, `03_Step3_Ward_Overruns`, `04_Sensitivity_43_Variants`, `05_Falsification_F1_F3`, `06_Data_Controls`).",
        "",
        "## How is each model stumped?",
        "",
        "Pending platform response (single-response workflow; will be populated verbatim after platform Response 1 is triaged).",
        "",
        "## Supplementary Questions",
        "",
        f"1. **Step 1 (Ask 1): Originating-hub procedure-standardized bundled complication cost `C1` (CHF per episode).** Attributing settled post-operative complications to `staging_hub` across the consortium's equal one-third reference procedure mix (`CARDIAC_VALVE`, `ORTHO_REVISION`, `VASCULAR_GRAFT`) gives `ZURI-KSP` **CHF {nets['ZURI-KSP']['s1_comp_c1']:,.2f}** (band CHF {nets['ZURI-KSP']['s1_band'][0]:,.1f} to {nets['ZURI-KSP']['s1_band'][1]:,.1f}), `BERN-INS` CHF {nets['BERN-INS']['s1_comp_c1']:,.2f}, `BASE-UNI` CHF {nets['BASE-UNI']['s1_comp_c1']:,.2f}, `GENV-HUG` CHF {nets['GENV-HUG']['s1_comp_c1']:,.2f}, `VAUD-CHU` CHF {nets['VAUD-CHU']['s1_comp_c1']:,.2f}, and `TICI-EOC` **CHF {nets['TICI-EOC']['s1_comp_c1']:,.2f}** (band CHF {nets['TICI-EOC']['s1_band'][0]:,.1f} to {nets['TICI-EOC']['s1_band'][1]:,.1f}; 6-network mean CHF {fig['step1_mean_chf']:,.2f}). Standard discharge-hospital averaging misprices `ZURI-KSP` at CHF {rt['rigorous']['s1']['ZURI-KSP']:,.2f} (and raw discharge mean CHF {rt['direct']['s1']['ZURI-KSP']:,.2f}) while inflating receiving step-down network `TICI-EOC` to CHF {rt['rigorous']['s1']['TICI-EOC']:,.2f}, and unstandardized staging-hub averaging misses `ZURI-KSP`'s {fp['s1']['zuri_ortho_pct']:.1f}% `ORTHO_REVISION` mix (reading CHF {rt['ofs_S1']['s1']['ZURI-KSP']:,.2f}).",
        f"2. **Step 2 (Ask 2): Acuity-standardized baseline surgical cost `C2` at Reference Acuity `X* = 0` (CHF per episode).** Calibrating intake-channel classical screening noise from the {ctrl['rep_clean_rows']:,} clean paired pre-op workups (`PRIMARY_CARE_REFERRAL` reliability {fp['s2']['lam_pc']:.4f}, variance {fp['s2']['var_u_pc']:.4f}; `HOSPITAL_PREADMIT` reliability {fp['s2']['lam_hosp']:.4f}, variance {fp['s2']['var_u_hosp']:.4f}) yields a de-attenuated acuity slope of **CHF {fp['s2']['beta_regcal']:,.2f}** per acuity unit (confirmed by symmetric paired-workup IV CHF {fp['s2']['beta_iv_sym']:,.2f} and channel MoM CHF {fp['s2']['beta_mom_ch']:,.2f}, versus heavily attenuated hospital-season FE-OLS CHF {fp['s2']['beta_fe_ols']:,.2f}). Evaluating each network at `X* = 0` yields `GENV-HUG` **CHF {nets['GENV-HUG']['s2_base_c2']:,.2f}** (band CHF {nets['GENV-HUG']['s2_band'][0]:,.1f} to {nets['GENV-HUG']['s2_band'][1]:,.1f}), `VAUD-CHU` **CHF {nets['VAUD-CHU']['s2_base_c2']:,.2f}** (band CHF {nets['VAUD-CHU']['s2_band'][0]:,.1f} to {nets['VAUD-CHU']['s2_band'][1]:,.1f}), `BERN-INS` CHF {nets['BERN-INS']['s2_base_c2']:,.2f}, `BASE-UNI` CHF {nets['BASE-UNI']['s2_base_c2']:,.2f}, `ZURI-KSP` CHF {nets['ZURI-KSP']['s2_base_c2']:,.2f}, and `TICI-EOC` CHF {nets['TICI-EOC']['s2_base_c2']:,.2f} (mean CHF {fig['step2_mean_chf']:,.2f}). Hospital-season FE-OLS inflates high-acuity `GENV-HUG` to CHF {rt['rigorous']['s2']['GENV-HUG']:,.2f} and pushes it wrongly into remediation.",
        f"3. **Step 3 (Ask 3): Surgical-originated bottleneck overrun cost `C3` (CHF per episode).** Standardizing each network-ward's daily telemetry to its own historical median and MAD scale (mean per-network MAD SD: `SURGICAL_THEATRE` {fp['s3']['surg_mad_sd']:.3f} vs `PHARMACY_DISPENSING` {fp['s3']['pharm_mad_sd']:.3f} and `REHAB_DISCHARGE` {fp['s3']['rehab_mad_sd']:.3f}) and dating each of the {ctrl['inc_clean_rows']:,} overrun incidents to the earliest unit departure (`z >= 2.5`) across `[t-4, t]` attributes {fp['s3']['total_surg_origin_incidents']:,} incidents to `SURGICAL_THEATRE` and divides each network's surgical-originated overrun CHF by its active 2027 roster denominator ({denom_str}): `BASE-UNI` **CHF {nets['BASE-UNI']['s3_overrun_c3']:,.2f}** (band CHF {nets['BASE-UNI']['s3_band'][0]:,.1f} to {nets['BASE-UNI']['s3_band'][1]:,.1f}), `BERN-INS` CHF {nets['BERN-INS']['s3_overrun_c3']:,.2f}, `ZURI-KSP` CHF {nets['ZURI-KSP']['s3_overrun_c3']:,.2f}, `GENV-HUG` CHF {nets['GENV-HUG']['s3_overrun_c3']:,.2f}, `VAUD-CHU` CHF {nets['VAUD-CHU']['s3_overrun_c3']:,.2f}, and `TICI-EOC` **CHF {nets['TICI-EOC']['s3_overrun_c3']:,.2f}** (band CHF {nets['TICI-EOC']['s3_band'][0]:,.1f} to {nets['TICI-EOC']['s3_band'][1]:,.1f}; mean CHF {fig['step3_mean_chf']:,.2f}). Attributing by final discharge signoff (`BASE-UNI` CHF {rt['direct']['s3']['BASE-UNI']:,.2f}) or same-day peak z-score (`BASE-UNI` CHF {rt['rigorous']['s3']['BASE-UNI']:,.2f}) hides `BASE-UNI` below CHF 30,500 while over-attributing downstream holds to `TICI-EOC` (CHF {rt['rigorous']['s3']['TICI-EOC']:,.2f}).",
        "",
        "## Step-by-Step",
        "",
        "### Data Ingestion, Scope Filtering, and Register Conformance",
        f"1. Read `HMHQC_Quality_Cost_Standard_2027.pdf` (`HMHQC-QUAL-2027`) and `HMHQC_Clinical_Operations_Manual_2026.pdf`; filter `hospital_network_roster_2027.xlsx` (`Network_Roster_2027`) and `procedure_reference_weights_2027.xlsx` strictly on `status = ACTIVE_2027` to retain the {ctrl['active_networks']} active cantonal networks (`ZURI-KSP`, `BERN-INS`, `BASE-UNI`, `GENV-HUG`, `VAUD-CHU`, `TICI-EOC`), per-network active overrun denominators ({denom_str}), equal one-third procedure weights, Reference Acuity `X* = 0.0`, and inclusive threshold `CHF 30,500`, dropping {ctrl['drafts_dropped_roster']} roster and {ctrl['drafts_dropped_weights']} parameter `DRAFT_2026` rows. Exclude the three non-clinical campus and housekeeping files (`hmhqc_campus_parking_review_2026.pdf`, `hospital_laundry_linen_log_2026.csv`, `canteen_refrigeration_checks_2026.xlsx`) per the standard.",
        f"2. Load `hospital_code_crosswalk.csv` mapping pre-2025 legacy codes `CH-H1` through `CH-H6` to canonical identifiers, parse mixed ISO (`YYYY-MM-DD`) and European (`DD/MM/YYYY`) dates, and drop exact primary-ID nightly-sync replays across all five operational CSV extracts: `bundled_complication_ledger_2025_2026.csv` ({ctrl['s1_raw_rows']:,} raw -> {ctrl['s1_clean_rows']:,} clean; {ctrl['s1_dups_dropped']} replays dropped), `surgical_acuity_cost_panel_2024_2026.csv` ({ctrl['s2_raw_rows']:,} -> {ctrl['s2_clean_rows']:,}; {ctrl['s2_dups_dropped']} dropped), `paired_acuity_workups_2025_2026.csv` ({ctrl['rep_raw_rows']:,} -> {ctrl['rep_clean_rows']:,}; {ctrl['rep_dups_dropped']} dropped), `daily_ward_telemetry_2024_2026.csv` ({ctrl['tele_raw_rows']:,} -> {ctrl['tele_clean_rows']:,}; {ctrl['tele_dups_dropped']} dropped), and `ward_overrun_incidents_2024_2026.csv` ({ctrl['inc_raw_rows']:,} -> {ctrl['inc_clean_rows']:,}; {ctrl['inc_dups_dropped']} dropped).",
        "",
        "### Independent step 1: Originating-Hub Standardized Complication Cost (C1)",
        f"1. Cross-tabulate the {ctrl['s1_clean_rows']:,} settled episodes by `(staging_hub, procedure_class)` across `CARDIAC_VALVE`, `ORTHO_REVISION`, and `VASCULAR_GRAFT`. Because {fp['s1']['external_trf_episodes_total']:,} episodes transfer across cantons for downstream discharge (including {fp['s1']['zuri_trf_out_pct']:.1f}% of `ZURI-KSP` staged patients) and procedure shares vary sharply across hubs (`ZURI-KSP` {fp['s1']['zuri_ortho_pct']:.1f}% `ORTHO_REVISION`), compute each hub's equal-weight `(1/3, 1/3, 1/3)` cell mean to obtain `C1`.",
        f"2. Validate out-of-time on 2026 externally transferred episodes trained solely on 2025 (F1): originating-hub `(staging_hub, procedure_class)` RMSE is **CHF {fal['f1']['golden']:,.2f}** versus **CHF {fal['f1']['rigorous']:,.2f}** for procedure-standardized discharge hospital, **CHF {fal['f1']['direct']:,.2f}** for raw discharge mean, and **CHF {fal['f1']['ofs']:,.2f}** for unstandardized staging-hub mean.",
        f"Result: `ZURI-KSP` CHF {nets['ZURI-KSP']['s1_comp_c1']:,.2f} (band CHF {nets['ZURI-KSP']['s1_band'][0]:,.1f} to {nets['ZURI-KSP']['s1_band'][1]:,.1f}), `BERN-INS` CHF {nets['BERN-INS']['s1_comp_c1']:,.2f}, `BASE-UNI` CHF {nets['BASE-UNI']['s1_comp_c1']:,.2f}, `GENV-HUG` CHF {nets['GENV-HUG']['s1_comp_c1']:,.2f}, `VAUD-CHU` CHF {nets['VAUD-CHU']['s1_comp_c1']:,.2f}, `TICI-EOC` CHF {nets['TICI-EOC']['s1_comp_c1']:,.2f} (band CHF {nets['TICI-EOC']['s1_band'][0]:,.1f} to {nets['TICI-EOC']['s1_band'][1]:,.1f}).",
        "",
        "### Independent step 2: Reference-Acuity Baseline Surgical Cost (C2)",
        f"1. Estimate channel-specific classical pre-op acuity measurement-error variance from within-patient differences across the {ctrl['rep_clean_rows']:,} clean paired workups (`0.5 * Var(W1 - W2)`): `PRIMARY_CARE_REFERRAL` error variance {fp['s2']['var_u_pc']:.4f} (reliability {fp['s2']['lam_pc']:.4f}) and `HOSPITAL_PREADMIT` error variance {fp['s2']['var_u_hosp']:.4f} (reliability {fp['s2']['lam_hosp']:.4f}).",
        f"2. Residualize main surgical cost and observed acuity on hospital, month harmonic seasonality, and intake channel; apply channel-specific regression calibration to obtain de-attenuated slope **CHF {fp['s2']['beta_regcal']:,.2f}** per acuity unit (vs FE-OLS CHF {fp['s2']['beta_fe_ols']:,.2f}), and project each network to `X* = 0` via `mean(Y_h - beta * W_h)`.",
        f"3. Validate on independent paired-workup acuity quartiles (F2): de-attenuated RMSE is **CHF {fal['f2']['golden']:,.2f}** versus **CHF {fal['f2']['rigorous']:,.2f}** for FE-OLS, **CHF {fal['f2']['direct']:,.2f}** unadjusted, and **CHF {fal['f2']['ofs']:,.2f}** for pre-admit-only OLS.",
        f"Result: `GENV-HUG` CHF {nets['GENV-HUG']['s2_base_c2']:,.2f} (band CHF {nets['GENV-HUG']['s2_band'][0]:,.1f} to {nets['GENV-HUG']['s2_band'][1]:,.1f}), `VAUD-CHU` CHF {nets['VAUD-CHU']['s2_base_c2']:,.2f} (band CHF {nets['VAUD-CHU']['s2_band'][0]:,.1f} to {nets['VAUD-CHU']['s2_band'][1]:,.1f}), `BERN-INS` CHF {nets['BERN-INS']['s2_base_c2']:,.2f}, `BASE-UNI` CHF {nets['BASE-UNI']['s2_base_c2']:,.2f}, `ZURI-KSP` CHF {nets['ZURI-KSP']['s2_base_c2']:,.2f}, `TICI-EOC` CHF {nets['TICI-EOC']['s2_base_c2']:,.2f}.",
        "",
        "### Independent step 3: Surgical-Originated Bottleneck Overrun Cost (C3)",
        f"1. Compute robust per-(network, unit) historical baseline norms (median and Gaussian-consistent MAD dispersion) over all {ctrl['tele_clean_rows']:,} clean daily telemetry records, placing `SURGICAL_THEATRE` (mean per-network MAD SD {fp['s3']['surg_mad_sd']:.3f}), `PHARMACY_DISPENSING` ({fp['s3']['pharm_mad_sd']:.3f}), and `REHAB_DISCHARGE` ({fp['s3']['rehab_mad_sd']:.3f}) on a comparable z-score scale.",
        f"2. For each of the {ctrl['inc_clean_rows']:,} overrun incidents at discharge day `t`, scan backward across `[t-4, t]` and attribute origin to the earliest day on which any unit exceeds `z >= 2.5` (highest z-score on that earliest day). Sum overrun CHF across the {fp['s3']['total_surg_origin_incidents']:,} surgical-originated incidents per network and divide by each network's active 2027 roster denominator ({denom_str}).",
        f"3. Validate blindly on held-out 2026 incidents via `t-3` onset precursor consistency (F3): earliest own-norm attribution misses only **{f3_exact_str}** of 2026 precursors versus **{fal['f3']['rigorous']:.2f}%** for same-day peak attribution, **{fal['f3']['direct']:.2f}%** for final discharge signoff, and **{fal['f3']['ofs']:.2f}%** for raw unstandardized deviations.",
        f"Result: `BASE-UNI` CHF {nets['BASE-UNI']['s3_overrun_c3']:,.2f} (band CHF {nets['BASE-UNI']['s3_band'][0]:,.1f} to {nets['BASE-UNI']['s3_band'][1]:,.1f}), `BERN-INS` CHF {nets['BERN-INS']['s3_overrun_c3']:,.2f}, `ZURI-KSP` CHF {nets['ZURI-KSP']['s3_overrun_c3']:,.2f}, `GENV-HUG` CHF {nets['GENV-HUG']['s3_overrun_c3']:,.2f}, `VAUD-CHU` CHF {nets['VAUD-CHU']['s3_overrun_c3']:,.2f}, `TICI-EOC` CHF {nets['TICI-EOC']['s3_overrun_c3']:,.2f} (band CHF {nets['TICI-EOC']['s3_band'][0]:,.1f} to {nets['TICI-EOC']['s3_band'][1]:,.1f}).",
        "",
        "### Combine",
        f"1. Sum `Total = C1 + C2 + C3` at full precision per network and apply the inclusive CHF 30,500 benchmark under `HMHQC-QUAL-2027`: `ZURI-KSP` CHF {nets['ZURI-KSP']['total_episode_cost_chf']:,.2f}, `BERN-INS` CHF {nets['BERN-INS']['total_episode_cost_chf']:,.2f}, and `BASE-UNI` CHF {nets['BASE-UNI']['total_episode_cost_chf']:,.2f} classify as `REMEDIATION_REQUIRED`; `GENV-HUG` CHF {nets['GENV-HUG']['total_episode_cost_chf']:,.2f}, `VAUD-CHU` CHF {nets['VAUD-CHU']['total_episode_cost_chf']:,.2f}, and `TICI-EOC` CHF {nets['TICI-EOC']['total_episode_cost_chf']:,.2f} classify as `BENCHMARK_COMPLIANT`.",
        f"2. Stress-test across all {fig['n_step_variants']} blind single-step variants, all {cart['n_combos']:,} simultaneous Cartesian combinations, and +/-2% component perturbations: **0 verdict flips** across every grid (minimum Cartesian margin CHF {cart['min_margin']:,.2f}).",
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes (all inside bands, 0 flips across 2,940 Cartesian combinations):",
        f"- **Step 1 additive hub-and-procedure OLS, IPW, and Huber standardization:** `ZURI-KSP` C1 lands at CHF {s1_z_lo:,.2f} to {s1_z_hi:,.2f} and `TICI-EOC` at CHF {s1_t_lo:,.2f} to {s1_t_hi:,.2f}, keeping all six compliance verdicts unchanged (minimum clearance CHF {vr['V_S1_ols_hub_proc']['min_clearance']:,.2f}).",
        f"- **Step 1 empirical-Bayes cell shrinkage and 2026-only staging-hub standardization:** `ZURI-KSP` C1 lands at CHF {s1_eb_lo:,.2f} to {s1_eb_hi:,.2f}, filing identical verdicts.",
        f"- **Step 2 symmetric paired-workup IV and channel/pooled method-of-moments EIV:** `GENV-HUG` C2 lands at CHF {s2_g_lo:,.2f} to {s2_g_hi:,.2f} and `VAUD-CHU` at CHF {s2_v_lo:,.2f} to {s2_v_hi:,.2f}, filing identical verdicts.",
        f"- **Step 2 closed-form inverse SIMEX and MoM-calibrated Deming regression:** `GENV-HUG` C2 lands at CHF {s2_sd_lo:,.2f} to {s2_sd_hi:,.2f}, filing identical verdicts.",
        f"- **Step 3 trimmed-SD own-norm, quiet-day classical SD, and stricter onset threshold detection:** `BASE-UNI` C3 lands at CHF {s3_tm_lo:,.2f} to {s3_tm_hi:,.2f}, filing identical verdicts (naive unscreened all-day classical SD is inflated by cascade spikes and suffers outlier masking unless calibrated or spike-trimmed).",
        f"- **Step 3 IQR and log-MAD own-norm onset detection:** `BASE-UNI` C3 lands at CHF {s3_iq_lo:,.2f} to {s3_iq_hi:,.2f}, filing identical compliance verdicts across all six networks.",
        "",
        "Tempting wrong approaches:",
        f"- **Standard rigorous workflow (procedure-standardized discharge hospital + hospital-season FE-OLS + same-day peak z-score):** Wrongly clears `ZURI-KSP` (CHF {rt['rigorous']['tot']['ZURI-KSP']:,.2f}) and `BASE-UNI` (CHF {rt['rigorous']['tot']['BASE-UNI']:,.2f}) while wrongly flagging `GENV-HUG` (CHF {rt['rigorous']['tot']['GENV-HUG']:,.2f}) and `TICI-EOC` (CHF {rt['rigorous']['tot']['TICI-EOC']:,.2f}); ruled out by native-unit falsification F1-F3 (composite error **{fal['composite']['rigorous']:.2f} times** versus 1.00 times golden, with unadjusted direct naive at **{fal['composite']['direct']:.2f} times**).",
        f"- **Partial single-fact or over-correction shortcuts (unstandardized staging-hub mean CHF {rt['ofs_S1']['s1']['ZURI-KSP']:,.2f} on `ZURI-KSP`, pre-admit-only OLS CHF {rt['ofs_S2']['s2']['GENV-HUG']:,.2f} on `GENV-HUG`, raw telemetry deviation CHF {rt['ofs_S3']['s3']['BASE-UNI']:,.2f} on `BASE-UNI`, or mixed-channel over-correction flipping `VAUD-CHU` to CHF {rt['over_S2']['tot']['VAUD-CHU']:,.2f}):** Each misclassifies at least one network against CHF 30,500 and is ruled out by F1-F3 falsification (**{fal['composite']['ofs']:.2f} times** single-fact and **{fal['composite']['over']:.2f} times** over-correction versus 1.00 times golden).",
    ]

    out_path = os.path.join(TASK_DIR, "submission.md")
    text = "\n".join(lines) + "\n"
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash found in submission.md!"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {out_path} ({len(text):,} bytes).")


if __name__ == "__main__":
    write_submission()
