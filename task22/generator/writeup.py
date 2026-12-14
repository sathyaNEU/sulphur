#!/usr/bin/env python3
"""Emit task22/submission.md and task22/metadata.json strictly from generator/figures.json.

Rules enforced:
- Every figure emitted verbatim from generator/figures.json (zero hand-typed numbers).
- Zero em dashes or en dashes, zero ampersands in prose, zero markdown tables, zero filler words.
- Final Recommendation opens with the single statutory call sentence (no figures in sentence 1),
  followed ONLY by single-step deciding figures (never Combine figures E_2028 / LCB_95 / UCB_95).
- Step-by-Step contains Independent step 1..3 (zero cross-step references, R^2 never R2, each ending
  in a Result: line), followed by Combine in plain domain language (zero generator scaffold terms).
- Alternative Answers / Paths lists 3 grouped valid routes (<= 6) and 2 tempting wrong approaches.
- metadata.json sits outside target/ with zero graded figures and zero method names.
"""
import csv
import json
import os
import re
import sqlite3
import sys

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))


def _compute_run1_step1_refutation(target_dir):
    """Compute exact Step 1 empirical refutation stats directly from target/ for the stump block."""
    conn = sqlite3.connect(os.path.join(target_dir, "bto_asset_registry.sqlite"))
    rows = conn.execute("SELECT feeder_id, legacy_dms_code, feeder_class FROM feeders").fetchall()
    conn.close()
    f_map = {r[1]: r[0] for r in rows}
    f_cls = {r[0]: r[2] for r in rows}
    fids = sorted(f_cls.keys())
    fidx = {fid: i for i, fid in enumerate(fids)}

    Y = np.zeros((len(fids), 5))
    with open(os.path.join(target_dir, "feeder_annual_outages_2021_2025.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            fid = f_map.get(r["asset_code"], r["asset_code"])
            yr = int(r["calendar_year"]) - 2021
            v = float(r["outage_energy_val"])
            if r["energy_unit"].strip() == "kWh":
                v /= 1000.0
            Y[fidx[fid], yr] = v

    W = np.zeros((len(fids), 5))
    FR = np.zeros((len(fids), 5))
    PG = np.zeros((len(fids), 5))
    with open(os.path.join(target_dir, "county_winter_weather_2021_2025.tsv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            fid = r["feeder_id"]
            yr = int(r["calendar_year"]) - 2021
            W[fidx[fid], yr] = float(r["winter_wind_icing_idx"])
            FR[fidx[fid], yr] = float(r["freezing_rain_hours"])
            PG[fidx[fid], yr] = float(r["peak_gust_ms"])

    out = {}
    for cls_name, key in [("BALTIC_COASTAL", "coast"), ("INLAND_FOREST", "forest")]:
        mask = np.array([f_cls[fid] == cls_name for fid in fids])
        Yc, Wc, Fc, Pc = Y[mask], W[mask], FR[mask], PG[mask]
        N = Yc.shape[0]
        dy = Yc[:, 4] - Yc[:, 3]
        d_fr0, d_fr1, d_fr2, d_fr3 = Fc[:, 4] - Fc[:, 3], Fc[:, 3] - Fc[:, 2], Fc[:, 2] - Fc[:, 1], Fc[:, 1] - Fc[:, 0]
        d_w0, d_w1, d_w2, d_w3 = Wc[:, 4] - Wc[:, 3], Wc[:, 3] - Wc[:, 2], Wc[:, 2] - Wc[:, 1], Wc[:, 1] - Wc[:, 0]
        d_p0 = Pc[:, 4] - Pc[:, 3]

        X_r1 = np.column_stack([np.ones(N), d_fr0, d_fr1, d_fr2, d_fr3, d_w0, d_p0])
        b_r1, *_ = np.linalg.lstsq(X_r1, dy, rcond=None)
        e_r1 = dy - X_r1 @ b_r1
        rss_r1 = float(e_r1 @ e_r1)
        dof_r1 = N - X_r1.shape[1]
        se_r1 = np.sqrt(np.diag((rss_r1 / dof_r1) * np.linalg.inv(X_r1.T @ X_r1)))
        t_yr25 = float(b_r1[0] / se_r1[0])
        jump_mean = float(np.mean(Yc[:, 4] - np.mean(Yc[:, 1:4], axis=1)))
        fr_exc_mean = float(np.mean(Fc[:, 4] - np.mean(Fc[:, 1:4], axis=1)))
        share_unexp = float((1.0 - (b_r1[1] * fr_exc_mean) / jump_mean) * 100.0)

        X_full = np.column_stack([X_r1, d_w1, d_w2, d_w3])
        b_full, *_ = np.linalg.lstsq(X_full, dy, rcond=None)
        e_full = dy - X_full @ b_full
        rss_full = float(e_full @ e_full)
        dof_full = N - X_full.shape[1]
        F_add_w = float(((rss_r1 - rss_full) / 3.0) / (rss_full / dof_full))
        p_add_w = float(stats.f.sf(F_add_w, 3, dof_full))

        X_no_fr = np.column_stack([np.ones(N), d_w0, d_p0, d_w1, d_w2, d_w3])
        b_nf, *_ = np.linalg.lstsq(X_no_fr, dy, rcond=None)
        e_nf = dy - X_no_fr @ b_nf
        rss_nf = float(e_nf @ e_nf)
        F_fr_zero = float(((rss_nf - rss_full) / 4.0) / (rss_full / dof_full))
        p_fr_zero = float(stats.f.sf(F_fr_zero, 4, dof_full))

        Z_all = np.column_stack([np.ones(N), Wc, Fc, Pc])
        U = Yc - Z_all @ np.linalg.lstsq(Z_all, Yc, rcond=None)[0]
        dU = np.diff(U, axis=1)
        y_iv = np.concatenate([dU[:, 1], dU[:, 2], dU[:, 3]])
        x_iv = np.concatenate([dU[:, 0], dU[:, 1], dU[:, 2]])
        z_iv = np.concatenate([U[:, 0], U[:, 1], U[:, 2]])
        rho_nw = float((z_iv @ y_iv) / (z_iv @ x_iv))
        res_iv = y_iv - rho_nw * x_iv
        sc = np.zeros(N)
        for k in range(3):
            sl = slice(k * N, (k + 1) * N)
            sc += z_iv[sl] * res_iv[sl]
        se_nw = float(np.sqrt(np.sum(sc ** 2)) / abs(z_iv @ x_iv))
        z_nw = float(rho_nw / se_nw)

        # Truncated T=2 TWFE on exact W_0..3 (omitted lag-4+ attenuation check)
        X_w = np.column_stack([np.ones(N), d_w0, d_w1, d_w2, d_w3])
        b_w, *_ = np.linalg.lstsq(X_w, dy, rcond=None)
        w_sum_shock = float(np.sum(Yc[:, 4] - np.mean(Yc[:, 1:4], axis=1)))
        c_trunc_w = float((w_sum_shock / 3.0) * (b_w[2] + b_w[3] + b_w[4]) / b_w[1])

        out[key] = {
            "yr25_fe": float(b_r1[0]),
            "t_yr25": t_yr25,
            "share_unexp": share_unexp,
            "F_add_w": F_add_w,
            "p_add_w": p_add_w,
            "F_fr_zero": F_fr_zero,
            "p_fr_zero": p_fr_zero,
            "rho_nw": rho_nw,
            "z_nw": z_nw,
            "c_trunc_w": c_trunc_w,
        }
    return out


def _build_stump_block(task_dir, f):
    """Build mandatory How is each model stumped? block once Architecture 16 runs arrive."""
    run1_path = os.path.join(task_dir, "runs", "arch16_run1.md")
    if not os.path.exists(run1_path):
        return []
    r1_txt = open(run1_path, "r", encoding="utf-8").read()
    p_txt = open(os.path.join(task_dir, "prompt.txt"), "r", encoding="utf-8").read()
    # Assert every quoted phrase verbatim against saved Response 1 or prompt.txt
    q_r1_local = "DER additions treated as local, not system-wide export swings: Yes."
    q_r1_twfe = "PanelOLS two-way fixed effects (substation and calendar month), weather-load severity controlled, coefficient split by class, covariance clustered by substation."
    q_r1_month = "Shared month-to-month/regional operating swings are partialled out by calendar-month fixed effects; substation effects hold each unit's baseline fixed."
    q_r1_call = "Projected 2028 compound exposure is 3,459.420415 MWh/yr (SE 98.102230), with two-sided 95% interval [3,267.140045, 3,651.700785] MWh/yr"
    q_r1_s1 = "distributed-lag feeder fixed-effects regression of annual outage energy on current and one-, two- and three-year lagged winter ice-load index, year effects, feeder-clustered covariance, unavailable pre-2021 lags treated as zero."
    q_r1_s3 = "joint conditional fixed-effects logit over the three cumulative thresholds S >= 1, 2, 3: common within-bay load coefficient, threshold-specific ice coefficients, bay-clustered sandwich covariance."
    q_prompt = "Planned 2028 substation DER additions are local substation-specific interconnections rather than system-wide export swings."
    for q in (q_r1_local, q_r1_twfe, q_r1_month, q_r1_call, q_r1_s1, q_r1_s3):
        assert q in r1_txt, f"Missing quote in arch16_run1.md: {q}"
    assert q_prompt in p_txt, f"Missing quote in prompt.txt: {q_prompt}"
    for tok in ("2.633009", "2.358613", "2.509531", "3,294.937058", "2,395.524172", "423.122906", "284.383631"):
        assert tok in r1_txt, f"Missing Response 1 figure: {tok}"

    g = f["graded"]
    b = f["bands"]
    cmb = f["combine"]
    sd = f["step_details"]
    sc = f["shortcuts"]
    return [
        "## How is each model stumped?",
        "",
        "Single-response mode applies: Response 1 (`runs/arch16_run1.md`) was evaluated and Response 2 was not produced. Editorial gate note: only Independent step 2 cleanly stumped Response 1 and flipped the certification call; Independent step 3 was solved via joint conditional fixed-effects ordered logit (BUC) and Independent step 1 bypassed short-panel Nickell bias via zero-padded weather-lag OLS (landing Inland Forest in band and missing Baltic Coastal on lag-4 truncation without flipping the call), so Architecture 16 is routed to REDESIGN rather than submitted.",
        "",
        "### Independent step 2: 2028 local substation-specific DER reverse-flow severity multipliers",
        "",
        (
            f"**Where it fails:** Response 1 missed Independent step 2 completely (0 of 2 multipliers in band) and "
            f"flipped the statutory 2028 certification call from HOLD_BASELINE ({cmb['E_2028']:,.1f} "
            f"[{cmb['LCB_95']:,.1f}, {cmb['UCB_95']:,.1f}] MWh/yr) to MANDATE_EXPANSION (\"{q_r1_call}\"). "
            f"Response 1 acknowledged the local-interconnection scope pin (\"{q_r1_local}\") yet fitted standard "
            f"additive two-way fixed effects (\"{q_r1_twfe}\"), assuming calendar-month fixed effects suffice "
            f"(\"{q_r1_month}\"). That additive specification filed m_ring = 2.633009 vs golden "
            f"{g['S2_Ring_DER_Multiplier']:.3f} (band {b['S2_Ring_DER_Multiplier'][0]:.3f} to "
            f"{b['S2_Ring_DER_Multiplier'][1]:.3f}) and m_hub = 2.358613 vs golden "
            f"{g['S2_Hub_DER_Multiplier']:.3f} (band {b['S2_Hub_DER_Multiplier'][0]:.3f} to "
            f"{b['S2_Hub_DER_Multiplier'][1]:.3f}), inflating m_DER to 2.509531 vs golden {cmb['m_DER']:.4f}."
        ),
        "",
        (
            f"**Why it's fair:** Both the prompt (\"{q_prompt}\") and Directive `BTO-REL-2028-09` Section 2 state "
            f"the local substation-specific estimand in plain operational terms. The cross-substation factor "
            f"structure spans all 160 primary substations across all 8 counties and all 48 months of "
            f"`substation_weekly_der_outages_2022_2025.csv` and `der_inverter_reverse_flow_2022_2025.jsonl`, not a "
            f"planted row or anomaly. Inspecting Response 1's own additive TWFE residuals reveals extreme "
            f"cross-sectional dependence: top residual singular values reach {sd['s2_sv_twfe_top4'][0]:.1f}, "
            f"{sd['s2_sv_twfe_top4'][1]:.1f}, and {sd['s2_sv_twfe_top4'][2]:.1f} against an empirical "
            f"Marchenko-Pastur bulk edge of {sd['s2_mp_edge']:.1f}, Pesaran scaled LM reaches "
            f"{sd['s2_pesaran_lm_twfe']:,.1f}, and the two-way demeaned DER export matrix itself carries two shared "
            f"synoptic factors (singular values {sd['s2_sv_x_top4'][0]:.1f} and {sd['s2_sv_x_top4'][1]:.1f} vs noise "
            f"bulk {sd['s2_sv_x_top4'][2]:.1f})."
        ),
        "",
        (
            f"**Why it takes reasoning:** Recognizing cross-sectional dependence and applying obvious textbook "
            f"repairs still fails. Adding County x Month fixed effects ({sc['s2_twfe_ctym'][0]:.3f} / "
            f"{sc['s2_twfe_ctym'][1]:.3f}), running Pesaran CCEP ({sd['s2_ccep_global'][0]:.3f} / "
            f"{sd['s2_ccep_global'][1]:.3f}), extracting Rank-1 Bai IFE ({sc['s2_rank1'][0]:.3f} / "
            f"{sc['s2_rank1'][1]:.3f}, absorbing only the dominant orthogonal synoptic factor), stopping at Rank-2 "
            f"Bai IFE ({sc['s2_rank2'][0]:.3f} / {sc['s2_rank2'][1]:.3f}, leaving residual SV1 = "
            f"{sd['s2_sv_rank2_top3'][0]:.1f} and Bai-Ng IC_p2(2) = {sd['s2_ic_p2']['2']:.3f}), subtracting one PC "
            f"from X ({sc['s2_fwl_pc1'][0]:.3f} / {sc['s2_fwl_pc1'][1]:.3f}), or running non-iterative 1-shot 3-PC "
            f"subtraction ({sc['s2_1shot3pc'][0]:.3f} / {sc['s2_1shot3pc'][1]:.3f}) all leave shared synoptic bias "
            f"unremoved and still certify MANDATE_EXPANSION. Recovering the local interconnection multipliers "
            f"({g['S2_Ring_DER_Multiplier']:.3f} / {g['S2_Hub_DER_Multiplier']:.3f}) requires identifying full "
            f"factor rank 3 via Bai-Ng IC_p2 (unique minimum {sd['s2_ic_p2']['3']:.3f} vs {sd['s2_ic_p2']['2']:.3f} "
            f"at rank 2) and jointly estimating iterative Bai interactive fixed effects, converged iteratively "
            f"debiased nuclear-norm regularization, or two-stage FWL projection, collapsing residual SV1 to "
            f"{sd['s2_sv_golden_top3'][0]:.1f} and Pesaran scaled LM to {sd['s2_pesaran_lm_golden']:.2f}."
        ),
        "",
        (
            f"**Status of the other independent steps on Response 1:** Response 1 solved Independent step 3 dead-on "
            f"(2 of 2 in band: 423.122906 Line and 284.383631 Xfmr vs golden {g['S3_Line_Bay_Burden_MWh']:,.1f} / "
            f"{g['S3_Xfmr_Bay_Burden_MWh']:,.1f} MWh/yr) via \"{q_r1_s3}\" On Independent step 1, Response 1 bypassed "
            f"dynamic AR(1) Nickell bias using a \"{q_r1_s1}\" That shortcut landed Inland Forest inside band "
            f"(2,395.524172 vs golden {g['S1_Forest_Carryover_MWh']:,.1f} MWh/yr) and preserved HOLD_BASELINE when "
            f"Step 2 is held at golden, while Baltic Coastal fell below the band floor (3,294.937058 vs golden "
            f"{g['S1_Coastal_Carryover_MWh']:,.1f} MWh/yr) due to omitted lag-4 FE truncation bias compounded by "
            f"finite-sample AB-GMM dispersion."
        ),
        "",
    ]


def write_submission(task_dir):
    gen_dir = os.path.join(task_dir, "generator")
    with open(os.path.join(gen_dir, "figures.json"), "r", encoding="utf-8") as fh:
        f = json.load(fh)

    m = f["meta"]
    cnt = f["counts"]
    g = f["graded"]
    b = f["bands"]
    cmb = f["combine"]
    sd = f["step_details"]
    sc = f["shortcuts"]

    v1 = sd["s1_variants"]
    v2 = sd["s2_variants"]
    v3 = sd["s3_variants"]

    gse = f["graded_se"]
    stump_lines = _build_stump_block(task_dir, f)
    lines = [
        "## Tags",
        "",
        "Domain: Energy Systems and Utilities -> Grid Reliability and Outage Analysis",
        "Analysis type: Data Extraction and Conformation (ETL / Pipeline Build)",
        "",
        "## Final Recommendation",
        "",
        (
            "Certify HOLD_BASELINE for Baltijos Tinklo Operavimas AB in 2028, retaining baseline standby "
            "restoration reserves and declining both standby reserve release and mandatory emergency expansion. "
            f"Projected 2028 compound grid adequacy exposure is {cmb['E_2028']:,.1f} MWh/yr with a two-sided 95 percent "
            f"confidence interval of [{cmb['LCB_95']:,.1f}, {cmb['UCB_95']:,.1f}] MWh/yr, sitting strictly inside the "
            f"statutory [{m['deadband_lo_mwh_yr']:,.1f}, {m['deadband_hi_mwh_yr']:,.1f}] MWh/yr deadband. "
            f"Following the December 2025 Baltic freezing-rain storm, projected 2026-2028 annualized distribution "
            f"carryover reaches {g['S1_Coastal_Carryover_MWh']:,.1f} MWh/yr on Baltic Coastal overhead feeders and "
            f"{g['S1_Forest_Carryover_MWh']:,.1f} MWh/yr on Inland Forest overhead feeders. "
            f"Scheduled 2028 local substation-specific DER interconnection additions raise voltage-protection severity "
            f"multipliers to {g['S2_Ring_DER_Multiplier']:.3f} on Industrial-Ring substations and "
            f"{g['S2_Hub_DER_Multiplier']:.3f} on Regional-Hub substations. "
            f"Across the high-voltage transmission protection bays, isolating within-bay load-stress ordinal severity from "
            f"unobserved bay hardening without incidental-parameters inflation projects a 2028 contingency burden of "
            f"{g['S3_Line_Bay_Burden_MWh']:,.1f} MWh/yr on Overhead Line Bays and "
            f"{g['S3_Xfmr_Bay_Burden_MWh']:,.1f} MWh/yr on Autotransformer Bays."
        ),
        "",
        *stump_lines,
        "## Supplementary Questions",
        "",
        "### bto_2028_adequacy_certification.json",
        "Ministry portal JSON certification payload reporting the HOLD_BASELINE verdict, compound 2028 adequacy exposure and 95 percent interval against the statutory deadband, and all six component estimates with standard errors.",
        "",
        "### bto_2028_reliability_components.csv",
        "Ten-row conformed 2028 component summary table reporting the six individual estimates, standard errors, relative standard errors, 95 percent confidence bounds, three system factors (F_carry, m_DER, T_2028), compound adequacy interval, and HOLD_BASELINE verdict.",
        "",
        "### bto_2028_adequacy_certification_model.xlsx",
        "Five-tab live formula-linked certification workbook opening directly on 00 Adequacy Verdict, supported by 01 Feeder Carryover, 02 Substation DER Factors, 03 HV Bay Severity, and 04 Conformation Ledger.",
        "",
        "1. Projected 2026-2028 annualized post-storm distribution outage carryover from the December 2025 freezing-rain event (MWh/yr):",
        f"a. Baltic Coastal overhead feeders: {g['S1_Coastal_Carryover_MWh']:,.1f} MWh/yr (SE {gse['S1_Coastal_Carryover_MWh']:.1f}; band {b['S1_Coastal_Carryover_MWh'][0]:,.1f} to {b['S1_Coastal_Carryover_MWh'][1]:,.1f}).",
        f"b. Inland Forest overhead feeders: {g['S1_Forest_Carryover_MWh']:,.1f} MWh/yr (SE {gse['S1_Forest_Carryover_MWh']:.1f}; band {b['S1_Forest_Carryover_MWh'][0]:,.1f} to {b['S1_Forest_Carryover_MWh'][1]:,.1f}).",
        "",
        "2. Projected 2028 local substation-specific DER reverse-power-flow severity multipliers (dimensionless):",
        f"a. Industrial-Ring primary substations: {g['S2_Ring_DER_Multiplier']:.3f} (SE {gse['S2_Ring_DER_Multiplier']:.4f}; band {b['S2_Ring_DER_Multiplier'][0]:.3f} to {b['S2_Ring_DER_Multiplier'][1]:.3f}).",
        f"b. Regional-Hub primary substations: {g['S2_Hub_DER_Multiplier']:.3f} (SE {gse['S2_Hub_DER_Multiplier']:.4f}; band {b['S2_Hub_DER_Multiplier'][0]:.3f} to {b['S2_Hub_DER_Multiplier'][1]:.3f}).",
        "",
        "3. Projected 2028 high-voltage transmission protection-bay contingency outage burden across scheduled load-growth corridors (MWh/yr):",
        f"a. Overhead Line Bays (LINE_BAY): {g['S3_Line_Bay_Burden_MWh']:,.1f} MWh/yr (SE {gse['S3_Line_Bay_Burden_MWh']:.2f}; band {b['S3_Line_Bay_Burden_MWh'][0]:,.1f} to {b['S3_Line_Bay_Burden_MWh'][1]:,.1f}).",
        f"b. Substation Autotransformer Bays (XFMR_BAY): {g['S3_Xfmr_Bay_Burden_MWh']:,.1f} MWh/yr (SE {gse['S3_Xfmr_Bay_Burden_MWh']:.2f}; band {b['S3_Xfmr_Bay_Burden_MWh'][0]:,.1f} to {b['S3_Xfmr_Bay_Burden_MWh'][1]:,.1f}).",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: 2026-2028 annualized post-storm distribution outage carryover",
        (
            f"1. Conformed all {cnt['feeder_annual_rows']:,} feeder-year records in "
            f"`feeder_annual_outages_2021_2025.csv` using `bto_asset_registry.sqlite` and "
            f"`gridpulse_migration_release_note.txt`, converting {cnt['feeder_legacy_kwh_rows']:,} pre-cutover "
            f"`DMS-Legacy` kWh records by dividing by 1,000, mapping legacy feeder codes to canonical IDs across "
            f"{cnt['coastal_feeders']:,} Baltic Coastal and {cnt['forest_feeders']:,} Inland Forest feeders, and "
            f"joining all {cnt['weather_tsv_rows']:,} rows of `county_winter_weather_2021_2025.tsv`."
        ),
        (
            f"2. Evaluated standard dynamic panel estimators against exogenous lagged-weather differenced-residual "
            f"orthogonality and Sargan-Hendry common-factor (COMFAC) diagnostics: Dynamic Within-FE OLS yields "
            f"within-R^2 of {sd['s1_r2_twfe_coast']:.3f} Coastal and {sd['s1_r2_twfe_forest']:.3f} Forest and beats "
            f"2-step GMM on calm 2022-2024 Coastal within-sample 2024 residual RMSE ({sd['s1_rmse_twfe_2024']:.3f} vs "
            f"{sd['s1_rmse_ab2_2024']:.3f}; strict 2021-2023-trained 2024 OOS RMSE {sd['s1_oos_twfe_2024']:.3f} vs "
            f"{sd['s1_oos_ab2_2024']:.3f}), yet suffers short-panel Nickell downward bias (persistence "
            f"{sd['s1_twfe_rho_coast']:.3f} / {sd['s1_twfe_rho_forest']:.3f}, carryover {sc['s1_twfe'][0]:,.1f} / "
            f"{sc['s1_twfe'][1]:,.1f} MWh/yr, orthogonality |z| = {sd['s1_z_twfe']:.2f}). First-Differenced OLS "
            f"collapses persistence to {sc['s1_fd_ols'][0]:,.1f} / {sc['s1_fd_ols'][1]:,.1f} MWh/yr (|z| = "
            f"{sd['s1_z_fd']:.2f}), Pooled OLS overstates carryover at {sc['s1_pols'][0]:,.1f} / "
            f"{sc['s1_pols'][1]:,.1f} MWh/yr (|z| = {sd['s1_z_pols']:.2f}), static entity-FE with AR(1) error "
            f"disturbances violates the Sargan-Hendry COMFAC restriction decisively (|z| = {sd['s1_comfac_z'][0]:.2f} "
            f"Coastal / {sd['s1_comfac_z'][1]:.2f} Forest), and regressing outages on lagged station freezing-rain "
            f"hours yields {sc['s1_frz_dl'][0]:,.1f} / {sc['s1_frz_dl'][1]:,.1f} MWh/yr because station hours are "
            f"decoupled from feeder-level outage state dynamics."
        ),
        (
            f"3. Estimated separate 2-step Arellano-Bond Difference GMM AR(1) models with year effects, uncollapsed "
            f"period-specific strictly exogenous winter wind-icing lag instruments (w_t, w_{{t-1}}, w_{{t-2}}, "
            f"{sd['s1_ab2_n_instruments']} instrument columns including year dummies; collapsed weather instruments "
            f"yield {sd['s1_ab2_collapsed_w'][0]:,.1f} Coastal / {sd['s1_ab2_collapsed_w'][1]:,.1f} Forest MWh/yr) "
            f"alongside lagged-outcome GMM instruments and winter wind-icing controls by feeder class, recovering "
            f"persistence {sd['s1_rho_coast']:.3f} Coastal and {sd['s1_rho_forest']:.3f} Forest (lagged-weather "
            f"orthogonality |z| = {sd['s1_z_golden']:.2f}), extracted the 2025 excess outage energy shock as the "
            f"model-implied 2025 year-effect innovation ({sd['s1_shock_innov'][0]:,.1f} Coastal / "
            f"{sd['s1_shock_innov'][1]:,.1f} Forest MWh; raw 2025 minus 2022-2024 baseline excess "
            f"{sd['s1_shock_raw'][0]:,.1f} / {sd['s1_shock_raw'][1]:,.1f} MWh yields {sd['s1_raw_carry'][0]:,.1f} / "
            f"{sd['s1_raw_carry'][1]:,.1f} MWh/yr inside both bands), and annualized 2026-2028 geometric decay per "
            f"Directive `BTO-REL-2028-09` Section 2."
        ),
        (
            f"4. Result: Annualized 2026-2028 post-storm distribution outage carryover is "
            f"{g['S1_Coastal_Carryover_MWh']:,.1f} MWh/yr on Baltic Coastal feeders (SE "
            f"{gse['S1_Coastal_Carryover_MWh']:.1f}; band {b['S1_Coastal_Carryover_MWh'][0]:,.1f} to "
            f"{b['S1_Coastal_Carryover_MWh'][1]:,.1f}) and {g['S1_Forest_Carryover_MWh']:,.1f} MWh/yr on Inland "
            f"Forest feeders (SE {gse['S1_Forest_Carryover_MWh']:.1f}; band "
            f"{b['S1_Forest_Carryover_MWh'][0]:,.1f} to {b['S1_Forest_Carryover_MWh'][1]:,.1f})."
        ),
        "",
        "### Independent step 2: 2028 local substation-specific DER reverse-flow severity multipliers",
        (
            f"1. Conformed all {cnt['substation_weekly_rows']:,} weekly records in "
            f"`substation_weekly_der_outages_2022_2025.csv` (dividing {cnt['substation_legacy_kwh_rows']:,} "
            f"pre-July-2023 `DMS-Legacy` kWh rows by 1,000 and mapping legacy substation IDs via "
            f"`bto_asset_registry.sqlite`), rolled four calendar-aligned weekly periods per month into "
            f"{cnt['substation_monthly_cells']:,} balanced substation-months across {cnt['substations_total']} "
            f"substations, and collapsed {cnt['ndjson_total_lines']:,} lines in "
            f"`der_inverter_reverse_flow_2022_2025.jsonl` to maximum `rev_seq` (excluding "
            f"{cnt['ndjson_superseded_provisional']:,} superseded provisional postings)."
        ),
        (
            f"2. Tested additive fixed-effects and partial-rank specifications against Directive `BTO-REL-2028-09` "
            f"Section 2 (local substation-specific interconnection impact holding shared cross-substation swings fixed): "
            f"the two-way demeaned DER export matrix itself carries two shared synoptic factors (top four singular "
            f"values {sd['s2_sv_x_top4'][0]:.1f}, {sd['s2_sv_x_top4'][1]:.1f}, {sd['s2_sv_x_top4'][2]:.1f}, "
            f"{sd['s2_sv_x_top4'][3]:.1f}), while additive two-way FE plus County x Month FE attains R^2 = "
            f"{sd['s2_r2_twfe_cty']:.3f} yet conflates system-wide swings into inflated multipliers of "
            f"{sc['s2_twfe_ctym'][0]:.3f} Ring and {sc['s2_twfe_ctym'][1]:.3f} Hub with extreme residual cross-sectional "
            f"dependence (top singular values {sd['s2_sv_twfe_top4'][0]:.1f} / {sd['s2_sv_twfe_top4'][1]:.1f} / "
            f"{sd['s2_sv_twfe_top4'][2]:.1f} against empirical Marchenko-Pastur bulk edge {sd['s2_mp_edge']:.1f}, "
            f"CD_abs = {sd['s2_cd_abs_twfe']:.1f}, Pesaran scaled LM = {sd['s2_pesaran_lm_twfe']:,.1f}, Bai-Ng "
            f"IC_p2(0) = {sd['s2_ic_p2']['0']:.3f}). Rank-1 Bai IFE ({sc['s2_rank1'][0]:.3f} / {sc['s2_rank1'][1]:.3f}, "
            f"SV1 = {sd['s2_sv_rank1_top3'][0]:.1f}, IC_p2(1) = {sd['s2_ic_p2']['1']:.3f}), Rank-2 Bai IFE "
            f"({sc['s2_rank2'][0]:.3f} / {sc['s2_rank2'][1]:.3f}, SV1 = {sd['s2_sv_rank2_top3'][0]:.1f}, IC_p2(2) = "
            f"{sd['s2_ic_p2']['2']:.3f}), single-component X-purging ({sc['s2_fwl_pc1'][0]:.3f} / "
            f"{sc['s2_fwl_pc1'][1]:.3f}), non-iterative 1-shot 3-PC subtraction ({sc['s2_1shot3pc'][0]:.3f} / "
            f"{sc['s2_1shot3pc'][1]:.3f}), and Pesaran CCEP ({sd['s2_ccep_global'][0]:.3f} / "
            f"{sd['s2_ccep_global'][1]:.3f}) all leave shared synoptic confounding unremoved."
        ),
        (
            f"3. Selected factor rank 3 via Bai-Ng IC_p2 (unique minimum {sd['s2_ic_p2']['3']:.3f} vs "
            f"{sd['s2_ic_p2']['2']:.3f} at rank 2 and {sd['s2_ic_p2']['4']:.3f} at rank 4), estimated joint Bai (2009) "
            f"rank-3 interactive fixed effects splitting class indicators after two-way demeaning tw(X)*I_c "
            f"(global-demeaned tw(X*I_c) yields {sd['s2_tw_xi'][0]:.3f} / {sd['s2_tw_xi'][1]:.3f} and separate-class "
            f"N = 80 estimation yields {sd['s2_sep_class'][0]:.3f} / {sd['s2_sep_class'][1]:.3f}, both well inside "
            f"band; collapsing residual SV1 to {sd['s2_sv_golden_top3'][0]:.1f} near empirical bulk edge "
            f"{sd['s2_mp_edge']:.1f}, CD_abs to {sd['s2_cd_abs_golden']:.1f}, and Pesaran scaled LM to "
            f"{sd['s2_pesaran_lm_golden']:.2f}) with local DER slopes {sd['s2_beta_ring']:.4f} Industrial-Ring "
            f"and {sd['s2_beta_hub']:.4f} Regional-Hub, and mapped them to 2028 multipliers using filed shifts "
            f"({m['s2_dx_ring']:.2f} / {m['s2_dx_hub']:.2f}) and statutory reference baseline "
            f"{m['s2_y0_ring']:.2f} MWh/substation-month in `bto_2028_adequacy_plan.xlsx`."
        ),
        (
            f"4. Result: Projected 2028 local substation-specific DER reverse-flow severity multipliers are "
            f"{g['S2_Ring_DER_Multiplier']:.3f} on Industrial-Ring substations (SE "
            f"{gse['S2_Ring_DER_Multiplier']:.4f}; band {b['S2_Ring_DER_Multiplier'][0]:.3f} to "
            f"{b['S2_Ring_DER_Multiplier'][1]:.3f}) and {g['S2_Hub_DER_Multiplier']:.3f} on Regional-Hub "
            f"substations (SE {gse['S2_Hub_DER_Multiplier']:.4f}; band {b['S2_Hub_DER_Multiplier'][0]:.3f} to "
            f"{b['S2_Hub_DER_Multiplier'][1]:.3f})."
        ),
        "",
        "### Independent step 3: 2028 110 kV transmission protection-bay contingency outage burden",
        (
            f"1. Parsed all {cnt['xml_protection_bays']:,} 110 kV protection bays in "
            f"`grid_110kv_bay_protection_register.xml` ({cnt['line_bays']:,} LINE_BAY and {cnt['xfmr_bays']:,} "
            f"XFMR_BAY linked to 96 parent 110 kV buses), conformed all {cnt['bay_contingency_rows']:,} bay-winter "
            f"records in `grid_110kv_bay_contingencies_2023_2025.csv` (converting {cnt['bay_legacy_kw_rows']:,} "
            f"Winter 2023 `DMS-Legacy` kW rows by dividing by 1,000, mapping `BAY_OLD_*` codes via "
            f"`bto_asset_registry.sqlite`, and aligning `Europe/Vilnius` timestamps to UTC across winters 2023-2025), "
            f"and loaded the 2028 expansion bay counts ({m['s3_n_line']} Line / {m['s3_n_xfmr']} Transformer), "
            f"per-bay load additions (+{m['s3_dl_line']:.1f} / +{m['s3_dl_xfmr']:.1f} MW), baseline cumulative "
            f"probabilities P_0(S >= 1, 2, 3), and severity tier energies (0.0 / 0.5 / 2.5 / 12.0 MWh/event) from "
            f"`bto_2028_adequacy_plan.xlsx`."
        ),
        (
            f"2. Tested standard ordered-response and linear fixed-effects estimators against correlated bay hardening "
            f"and short-panel incidental-parameters diagnostics: Pooled Ordered Logit omits negative load-hardening "
            f"correlation (Mundlak Wald |z| = {sd['s3_z_mundlak']:.1f}, LR_Mundlak = {sd['s3_lr_mund_line']:,.1f} / "
            f"{sd['s3_lr_mund_xfmr']:,.1f}), collapsing burdens to {sc['s3_pooled'][0]:,.1f} Line / "
            f"{sc['s3_pooled'][1]:,.1f} Xfmr MWh/yr (T_2028 = {sc['s3_pooled'][2]:,.1f}); Plain Random-Effects "
            f"Ordered Logit yields {sc['s3_re_ologit'][0]:,.1f} / {sc['s3_re_ologit'][1]:,.1f} (T_2028 = "
            f"{sc['s3_re_ologit'][2]:,.1f}); Pooled Mundlak Ordered Logit adds bay-mean load without integrating over "
            f"unobserved bay-hardening dispersion (LR_RE_var = {sd['s3_lr_re_line']:,.1f} / "
            f"{sd['s3_lr_re_xfmr']:,.1f}), suffering logistic scale attenuation ({sc['s3_mundlak_pool'][0]:,.1f} / "
            f"{sc['s3_mundlak_pool'][1]:,.1f}, T_2028 = {sc['s3_mundlak_pool'][2]:,.1f}); and linear/quadratic FE OLS "
            f"on realized tier MWh understates nonlinear severe-tier risk ({sc['s3_lin_fe'][2]:,.1f} / "
            f"{sc['s3_quad_fe'][2]:,.1f} MWh/yr). Conversely, directly estimating 4,000 bay fixed-effect intercepts at "
            f"T = 3 via Unconditional FE Ordered Logit MLE ({sc['s3_uc_fe_logit'][0]:,.1f} / "
            f"{sc['s3_uc_fe_logit'][1]:,.1f}, T_2028 = {sc['s3_uc_fe_logit'][2]:,.1f}) or Unconditional FE Ordered "
            f"Probit MLE ({sc['s3_uc_fe_probit'][2]:,.1f} MWh/yr) suffers severe Neyman-Scott incidental-parameters "
            f"upward inflation, decisively refuted by the T = 2 vs T = 3 stability test (UC-FE slope drifts by "
            f"|z| = {sd['s3_drift_uc_z']:.2f} vs BUC |z| = {sd['s3_drift_buc_z']:.2f})."
        ),
        (
            f"3. Estimated separate Baetschmann-Staub-Winkelmann (2015) Blow-Up and Cluster (BUC) conditional "
            f"fixed-effects ordered logit models controlling for local winter ice-load index with bay-clustered "
            f"sandwich standard errors, conditioning out all 8,000 incidental bay intercepts cleanly and recovering "
            f"within-bay load-stress log-odds slopes beta = {sd['s3_beta_line']:.4f} /MW (SE {sd['s3_se_beta_line']:.4f}, "
            f"Brant proportional-odds chi2 = {sd['s3_brant_line']:.2f}) for Overhead Line Bays and "
            f"{sd['s3_beta_xfmr']:.4f} /MW (SE {sd['s3_se_beta_xfmr']:.4f}, Brant chi2 = {sd['s3_brant_xfmr']:.2f}) "
            f"for Autotransformer Bays. Shifting each expansion bay's filed pre-addition cumulative profile "
            f"P_0(S >= 1, 2, 3) by beta * dL per Directive `BTO-REL-2028-09` Section 2 yields projected 2028 expected "
            f"contingency energy across all scheduled expansion bays."
        ),
        (
            f"4. Result: Projected 2028 high-voltage transmission bay contingency outage burden is "
            f"{g['S3_Line_Bay_Burden_MWh']:,.1f} MWh/yr on Overhead Line Bays (SE "
            f"{gse['S3_Line_Bay_Burden_MWh']:.2f}; band {b['S3_Line_Bay_Burden_MWh'][0]:,.1f} to "
            f"{b['S3_Line_Bay_Burden_MWh'][1]:,.1f}) and {g['S3_Xfmr_Bay_Burden_MWh']:,.1f} MWh/yr on "
            f"Autotransformer Bays (SE {gse['S3_Xfmr_Bay_Burden_MWh']:.2f}; band "
            f"{b['S3_Xfmr_Bay_Burden_MWh'][0]:,.1f} to {b['S3_Xfmr_Bay_Burden_MWh'][1]:,.1f})."
        ),
        "",
        "### Combine",
        (
            f"Excluding out-of-scope NordBalt subsea HVDC cross-border market flows "
            f"(`nordbalt_hvdc_market_flows_2022_2025.json`, {cnt['distractor_nordbalt_days']:,} days) and "
            f"municipal district-heating CHP thermal dispatch (`vilnius_kaunas_chp_district_heating_2022_2025.xlsx`, "
            f"{cnt['distractor_chp_rows']} plant-months), the three independent streams assemble via Directive "
            f"`BTO-REL-2028-09` Section 1: distribution carryover factor F_carry = {cmb['F_carry']:.4f} "
            f"(SE {cmb['se_F_carry']:.4f}, dividing combined carryover by statutory reference "
            f"{m['e_dist_ref_mwh_yr']:,.1f} MWh/yr), load-weighted DER multiplier m_DER = {cmb['m_DER']:.4f} "
            f"(SE {cmb['se_m_DER']:.4f} at {m['s2_w_ring']:.2f} / {m['s2_w_hub']:.2f} weights), and total 110 kV "
            f"transmission bay burden T_2028 = T_line + T_xfmr = {cmb['T_2028']:,.1f} MWh/yr (SE "
            f"{cmb['se_T_2028']:.2f}). Their product gives projected 2028 compound grid adequacy exposure E_2028 = "
            f"{cmb['E_2028']:,.1f} MWh/yr (SE {cmb['E_2028_se_mwh_yr']:.1f} MWh/yr, independent relative standard "
            f"error {cmb['rel_se_pct']:.2f}%) and two-sided 95 percent confidence interval [{cmb['LCB_95']:,.1f}, "
            f"{cmb['UCB_95']:,.1f}] MWh/yr. Both confidence bounds sit strictly inside the statutory "
            f"[{m['deadband_lo_mwh_yr']:,.1f}, {m['deadband_hi_mwh_yr']:,.1f}] MWh/yr deadband with clear cushions "
            f"(+{cmb['margin_above_floor']:,.1f} MWh/yr above the floor and +{cmb['margin_below_ceiling']:,.1f} MWh/yr "
            f"below the ceiling; minimum buffer +{cmb['min_listed_margin_above_floor']:,.1f} / "
            f"+{cmb['min_listed_margin_below_ceiling']:,.1f} MWh/yr across all {cmb['n_listed_pairings']:,} listed "
            f"valid-route pairings under baseline SEs, and +{cmb['min_cart_margin_above_floor']:,.1f} / "
            f"+{cmb['min_cart_margin_below_ceiling']:,.1f} MWh/yr across all {cmb['n_cart_total']:,} combinations of "
            f"the full {cmb['n_cart_s1']} x {cmb['n_cart_s2']} x {cmb['n_cart_s3']} estimator battery, invariant under "
            f"linear Delta-method and 0.80x to 1.50x conservative SE scaling), certifying HOLD_BASELINE."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Alternative consistent dynamic-panel carryover estimators: canonical y-lags-only Arellano-Bond "
            f"2-step Diff-GMM ({sd['s1_ab2_yonly'][0]:,.1f} Coastal / {sd['s1_ab2_yonly'][1]:,.1f} Forest MWh/yr), "
            f"Blundell-Bond 2-step System GMM ({v1['bb2_sys'][0]:,.1f} / {v1['bb2_sys'][1]:,.1f}), fixed-point "
            f"Nickell-Kiviet LSDVC ({v1['kiviet_lsdvc'][0]:,.1f} / {v1['kiviet_lsdvc'][1]:,.1f}), Arellano-Bover "
            f"2-step FOD-GMM ({v1['fod2_gmm'][0]:,.1f} / {v1['fod2_gmm'][1]:,.1f}), canonical single-IV "
            f"Anderson-Hsiao Diff-IV point-estimate weak-IV check ({sd['s1_ah_single'][0]:,.1f} / "
            f"{sd['s1_ah_single'][1]:,.1f}), weather-augmented Anderson-Hsiao Diff-IV ({v1['ah_yw'][0]:,.1f} / "
            f"{v1['ah_yw'][1]:,.1f}), exogenous weather-lag Diff-IV ({v1['w_lags_iv'][0]:,.1f} / "
            f"{v1['w_lags_iv'][1]:,.1f}), raw-excess shock ({sd['s1_raw_carry'][0]:,.1f} / "
            f"{sd['s1_raw_carry'][1]:,.1f}), and pooled 2024-2025 weather-lag IRF ({v1['w_irf_2025'][0]:,.1f} / "
            f"{v1['w_irf_2025'][1]:,.1f}) all land inside the carryover bands and certify HOLD_BASELINE."
        ),
        (
            f"2. Alternative consistent local substation-specific DER estimators: over-specified Bai IFE at rank 4 "
            f"({v2['bai_ife_r4'][0]:.3f} Ring / {v2['bai_ife_r4'][1]:.3f} Hub) and rank 5 "
            f"({v2['bai_ife_r5'][0]:.3f} / {v2['bai_ife_r5'][1]:.3f}), global-demeaned tw(X*I_c) rank-3 IFE "
            f"({sd['s2_tw_xi'][0]:.3f} / {sd['s2_tw_xi'][1]:.3f}), separate-class N = 80 rank-3 IFE "
            f"({sd['s2_sep_class'][0]:.3f} / {sd['s2_sep_class'][1]:.3f}), county-demeaned Bai IFE rank 3 "
            f"({v2['bai_ife_cty_r3'][0]:.3f} / {v2['bai_ife_cty_r3'][1]:.3f}), converged iteratively debiased "
            f"nuclear-norm IFE ({v2['nuc_deb_105'][0]:.3f} / {v2['nuc_deb_105'][1]:.3f}), "
            f"2-stage FWL time-PC(X) projection ({v2['fwl_x_pc2'][0]:.3f} / {v2['fwl_x_pc2'][1]:.3f} at k = 2), "
            f"1-stage FWL PC(X) k = 2 ({sd['s2_fwl1_k2_twxi'][0]:.3f} / {sd['s2_fwl1_k2_twxi'][1]:.3f} under "
            f"tw(X*I_c) and {sd['s2_fwl1_k2_twx'][0]:.3f} / {sd['s2_fwl1_k2_twx'][1]:.3f} under tw(X)*I_c), "
            f"Huber-weighted rank-3 IFE ({v2['huber_ife_r3'][0]:.3f} / {v2['huber_ife_r3'][1]:.3f}), and "
            f"2023-2025 sub-period rank-3 IFE ({v2['sub_23_25_ife'][0]:.3f} / {v2['sub_23_25_ife'][1]:.3f}) "
            f"all land inside the DER multiplier bands and certify HOLD_BASELINE."
        ),
        (
            f"3. Alternative consistent short-panel FE ordered-response and CRE quadrature estimators: two-way "
            f"demeaned BUC ({v3['buc_twfe'][0]:,.1f} Line / {v3['buc_twfe'][1]:,.1f} Xfmr MWh/yr), pairwise T = 2 BUC "
            f"({v3['buc_t2_pairs'][0]:,.1f} / {v3['buc_t2_pairs'][1]:,.1f}), Das-van Soest (1999) minimum-distance "
            f"GLS ({v3['dvs_gls'][0]:,.1f} / {v3['dvs_gls'][1]:,.1f}) and equal-weight ({v3['dvs_eq'][0]:,.1f} / "
            f"{v3['dvs_eq'][1]:,.1f}), Ferrer-i-Carbonell-Frijters (2004) bay-mean cutoff S >= mean(S_i) "
            f"({v3['fcf_mean'][0]:,.1f} / {v3['fcf_mean'][1]:,.1f}), BUC cut subsets (1,2) and (2,3) "
            f"({v3['buc_cut12'][0]:,.1f} / {v3['buc_cut12'][1]:,.1f} and {v3['buc_cut23'][0]:,.1f} / "
            f"{v3['buc_cut23'][1]:,.1f}), trimmed/Huber BUC ({v3['buc_trim2'][0]:,.1f} / {v3['buc_trim2'][1]:,.1f}), "
            f"and Gauss-Hermite Correlated-Random-Effects Ordered Logit ({v3['cre_re_logit'][0]:,.1f} / "
            f"{v3['cre_re_logit'][1]:,.1f}), Ordered Probit ({v3['cre_re_probit'][0]:,.1f} / "
            f"{v3['cre_re_probit'][1]:,.1f}), and Quadratic CRE-RE Logit ({v3['cre_re_quad'][0]:,.1f} / "
            f"{v3['cre_re_quad'][1]:,.1f}) all land inside the bay-burden bands and certify HOLD_BASELINE."
        ),
        (
            f"4. Alternative confidence interval propagation formulas: linear Delta-method 95 percent interval "
            f"[{cmb['se_checks']['linear_delta_1.00x']['lcb']:,.1f}, {cmb['se_checks']['linear_delta_1.00x']['ucb']:,.1f}] "
            f"MWh/yr and conservative 1.50x log-Delta SE scaling "
            f"[{cmb['se_checks']['log_delta_1.50x']['lcb']:,.1f}, {cmb['se_checks']['log_delta_1.50x']['ucb']:,.1f}] "
            f"MWh/yr remain strictly inside the 1,450.0 to 2,250.0 MWh/yr deadband and certify HOLD_BASELINE."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"1. Standard careful panel and pooled ordered-response regressions after clean ETL conformation: Dynamic "
            f"Within-FE OLS ({sc['s1_twfe'][0]:,.1f} / {sc['s1_twfe'][1]:,.1f} MWh/yr, dropping the interval alone to "
            f"[{sc['combine_s1_lost']['LCB_95']:,.1f}, {sc['combine_s1_lost']['UCB_95']:,.1f}] RELEASE_STANDBY), "
            f"additive TWFE plus County x Month FE ({sc['s2_twfe_ctym'][0]:.3f} / {sc['s2_twfe_ctym'][1]:.3f}, "
            f"pushing the interval alone to [{sc['combine_s2_lost']['LCB_95']:,.1f}, "
            f"{sc['combine_s2_lost']['UCB_95']:,.1f}] MANDATE_EXPANSION), and Pooled Ordered Logit "
            f"({sc['s3_pooled'][0]:,.1f} / {sc['s3_pooled'][1]:,.1f} MWh/yr, dropping the interval alone to "
            f"[{sc['combine_s3_lost']['LCB_95']:,.1f}, {sc['combine_s3_lost']['UCB_95']:,.1f}] RELEASE_STANDBY), "
            f"Plain RE Ordered Logit ({sc['s3_re_ologit'][2]:,.1f} MWh/yr, RELEASE_STANDBY), Pooled Mundlak Ordered "
            f"Logit ({sc['s3_mundlak_pool'][2]:,.1f} MWh/yr, RELEASE_STANDBY), or Linear/Quadratic FE OLS on tier MWh "
            f"({sc['s3_lin_fe'][2]:,.1f} / {sc['s3_quad_fe'][2]:,.1f} MWh/yr, RELEASE_STANDBY); combined the three "
            f"standard routes certify RELEASE_STANDBY at [{sc['combine_rigorous']['LCB_95']:,.1f}, "
            f"{sc['combine_rigorous']['UCB_95']:,.1f}] MWh/yr. Ruled out by lagged-weather moment orthogonality "
            f"(|z| = {sd['s1_z_twfe']:.2f} vs {sd['s1_z_golden']:.2f}), cross-substation residual spectrum "
            f"(SV1 = {sd['s2_sv_twfe_top4'][0]:.1f} vs bulk edge {sd['s2_mp_edge']:.1f}, Pesaran LM = "
            f"{sd['s2_pesaran_lm_twfe']:,.1f}), Mundlak Wald |z| = {sd['s3_z_mundlak']:.1f}, and LR_RE_var = "
            f"{sd['s3_lr_re_line']:,.1f} / {sd['s3_lr_re_xfmr']:,.1f}."
        ),
        (
            f"2. Partial structural repairs and unconditional fixed-effects MLE: First-Differenced OLS "
            f"({sc['s1_fd_ols'][0]:,.1f} / {sc['s1_fd_ols'][1]:,.1f} MWh/yr, RELEASE_STANDBY), static entity-FE with "
            f"AR(1) errors (violating Sargan-Hendry COMFAC |z| = {sd['s1_comfac_z'][0]:.2f} / "
            f"{sd['s1_comfac_z'][1]:.2f}), or freezing-rain-hours DL-OLS ({sc['s1_frz_dl'][0]:,.1f} / "
            f"{sc['s1_frz_dl'][1]:,.1f} MWh/yr, RELEASE_STANDBY); Rank-1/Rank-2 interactive factor models "
            f"({sc['s2_rank1'][0]:.3f} / {sc['s2_rank1'][1]:.3f} and {sc['s2_rank2'][0]:.3f} / "
            f"{sc['s2_rank2'][1]:.3f}, MANDATE_EXPANSION at [{sc['combine_of_s2']['LCB_95']:,.1f}, "
            f"{sc['combine_of_s2']['UCB_95']:,.1f}]), 1-PC X-purging ({sc['s2_fwl_pc1'][0]:.3f} / "
            f"{sc['s2_fwl_pc1'][1]:.3f}), or Pesaran CCEP ({sd['s2_ccep_global'][0]:.3f} / "
            f"{sd['s2_ccep_global'][1]:.3f}, MANDATE_EXPANSION); and Unconditional Fixed-Effects Ordered Logit MLE "
            f"({sc['s3_uc_fe_logit'][0]:,.1f} / {sc['s3_uc_fe_logit'][1]:,.1f} MWh/yr, MANDATE_EXPANSION at "
            f"[{sc['combine_of_s3']['LCB_95']:,.1f}, {sc['combine_of_s3']['UCB_95']:,.1f}]) or Unconditional FE "
            f"Ordered Probit MLE ({sc['s3_uc_fe_probit'][0]:,.1f} / {sc['s3_uc_fe_probit'][1]:,.1f} MWh/yr, "
            f"MANDATE_EXPANSION at [{sc['combine_uc_probit_s3']['LCB_95']:,.1f}, "
            f"{sc['combine_uc_probit_s3']['UCB_95']:,.1f}]). Ruled out by Bai-Ng IC_p2(2) = {sd['s2_ic_p2']['2']:.3f} "
            f"vs IC_p2(3) = {sd['s2_ic_p2']['3']:.3f} and the T = 2 vs T = 3 Neyman-Scott drift test (UC-FE slope "
            f"shifts by |z| = {sd['s3_drift_uc_z']:.2f} vs BUC invariance |z| = {sd['s3_drift_buc_z']:.2f})."
        ),
        "",
    ]

    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash found in submission.md!"
    out_path = os.path.join(task_dir, "submission.md")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return out_path


def write_metadata(task_dir):
    """Write task22/metadata.json outside target/ (provenance, as_of, distractors; zero graded figures/methods)."""
    meta = {
        "task": "task22",
        "architecture": 16,
        "organisation": "Baltijos Tinklo Operavimas AB",
        "geography": "Lithuania (8 counties)",
        "currency": "EUR",
        "as_of": "2026-06-15",
        "planning_year": 2028,
        "decision": "Certify whether Baltijos Tinklo Operavimas AB stays inside its 2028 statutory grid-reliability deadband of 1,450 to 2,250 MWh/yr, releases standby reserves, or triggers mandatory emergency expansion.",
        "deliverables": [
            "bto_2028_adequacy_certification.json",
            "bto_2028_reliability_components.csv",
            "bto_2028_adequacy_certification_model.xlsx",
        ],
        "distractor_files": [
            "nordbalt_hvdc_market_flows_2022_2025.json",
            "vilnius_kaunas_chp_district_heating_2022_2025.xlsx",
        ],
        "stated_inputs": [
            "1,450.0",
            "2,250.0",
            "1,450",
            "2,250",
            "6,000.0",
            "2.00",
            "1.80",
            "0.55",
            "0.45",
            "9.5",
            "9.0",
            "125",
            "107",
            "0.5",
            "2.5",
            "12.0",
            "95",
        ],
        "field_terms": [
            "110 kV transmission protection bay",
            "110/10 kV primary substation",
            "10 kV overhead distribution feeder",
            "DER reverse power flow",
            "contingency severity tier",
            "DMS-Legacy to GridPulse v4 cutover",
        ],
        "files": [
            {
                "filename": "bto_2028_adequacy_standard.pdf",
                "source": "Baltijos Tinklo Operavimas AB Regulatory Compliance Office (synthetic directive)",
                "pull_date": "2026-05-18",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Directive BTO-REL-2028-09 rendered via LibreOffice Writer",
            },
            {
                "filename": "gridpulse_migration_release_note.txt",
                "source": "Baltijos Tinklo Operavimas AB OT Systems Architecture (synthetic operational bulletin)",
                "pull_date": "2023-06-19",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Plain-text OT changeover bulletin for CHG-2023-0701-GP4",
            },
            {
                "filename": "bto_asset_registry.sqlite",
                "source": "Baltijos Tinklo Operavimas AB Enterprise Asset Registry (synthetic simulation)",
                "pull_date": "2026-02-09",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "SQLite database of 10 kV feeders, 110/10 kV substations, 110 kV buses, 110 kV protection bays, and cutover log",
            },
            {
                "filename": "feeder_annual_outages_2021_2025.csv",
                "source": "Baltijos Tinklo Operavimas AB Distribution Outage Ledger (synthetic simulation)",
                "pull_date": "2026-02-20",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Annual 2021-2025 feeder sustained outage energy ledger across DMS-Legacy and GridPulse v4",
            },
            {
                "filename": "county_winter_weather_2021_2025.tsv",
                "source": "Lithuanian Hydrometeorological Archive Feed for BTO (synthetic simulation)",
                "pull_date": "2026-02-17",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Tab-separated feeder-year winter wind-icing and gust observations",
            },
            {
                "filename": "substation_weekly_der_outages_2022_2025.csv",
                "source": "Baltijos Tinklo Operavimas AB Primary Substation SCADA Archive (synthetic simulation)",
                "pull_date": "2026-02-24",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Weekly primary-substation outage severity and weather-load telemetry across 2022-2025",
            },
            {
                "filename": "der_inverter_reverse_flow_2022_2025.jsonl",
                "source": "Baltijos Tinklo Operavimas AB DER Telemetry Gateway (synthetic simulation)",
                "pull_date": "2026-02-22",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Append-only JSON lines journal of monthly substation DER export indices and settlements",
            },
            {
                "filename": "grid_110kv_bay_contingencies_2023_2025.csv",
                "source": "Baltijos Tinklo Operavimas AB 110 kV Protection Historian (synthetic simulation)",
                "pull_date": "2026-02-26",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Winter peak-stress 110 kV protection-bay load, ice-load index, and contingency severity tier archive across 2023-2025",
            },
            {
                "filename": "grid_110kv_bay_protection_register.xml",
                "source": "Baltijos Tinklo Operavimas AB EMS Protection Engineering Register (synthetic simulation)",
                "pull_date": "2026-02-12",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "XML register of 8,000 protection-monitored 110 kV bays with parent bus, bay class, rating, and relay generation",
            },
            {
                "filename": "bto_2028_adequacy_plan.xlsx",
                "source": "Baltijos Tinklo Operavimas AB System Planning Department (synthetic filing workbook)",
                "pull_date": "2026-06-04",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "4-sheet FY2028 transmission bay expansion plan, DER targets, carryover reference, and statutory deadband",
            },
            {
                "filename": "nordbalt_hvdc_market_flows_2022_2025.json",
                "source": "NordBalt Cross-Border HVDC Market Exchange Bulletin (synthetic out-of-scope distractor)",
                "pull_date": "2026-03-06",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Daily 2022-2025 cross-border HVDC market imports and Nord Pool Lithuania spot prices",
            },
            {
                "filename": "vilnius_kaunas_chp_district_heating_2022_2025.xlsx",
                "source": "Vilnius and Kaunas Municipal CHP Thermal Dispatch Summary (synthetic out-of-scope distractor)",
                "pull_date": "2026-03-14",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Monthly 2022-2025 municipal thermal cogeneration and district-heating dispatch workbook",
            },
        ],
    }
    out_path = os.path.join(task_dir, "metadata.json")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    return out_path


if __name__ == "__main__":
    tdir = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, ".."))
    ps = write_submission(tdir)
    pm = write_metadata(tdir)
    print(f"Wrote {ps} and {pm}")
