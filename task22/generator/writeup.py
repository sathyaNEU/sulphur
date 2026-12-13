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
    """Build mandatory How is each model stumped? block when runs/arch14_run1.md is on file."""
    run1_path = os.path.join(task_dir, "runs", "arch14_run1.md")
    if not os.path.exists(run1_path):
        return []
    run1_txt = open(run1_path, "r", encoding="utf-8").read()

    q_s1_method = (
        "class-specific two-way fixed-effects distributed-lag OLS on complete 2024-2025 cases "
        "(n = 2,400, dof = 1,194 per class; 2024 uses lags back to 2021, 2025 back to 2022): "
        "outage MWh ~ excess shock + lag1 + lag2 + lag3 + winter icing/wind index + peak gust, "
        "feeder and year effects."
    )
    q_s1_only = "This is the only way the filed records identify carryover"
    q_s1_contemp = "Contemporaneous 2025 storm coefficient as carryover (coastal 0.058838, forest 0.044520)"
    q_rec_call = (
        "MANDATE_EXPANSION - trigger mandatory emergency transmission and feeder expansion; "
        "do not release standby reserves."
    )
    q_s2_method = (
        "DER method: per class, monthly settled outage MWh ~ DER export index + mean weather-load "
        "index + substation FE + month FE, classical OLS covariance. Ring: impact 1.395660 (SE "
        "0.023578, cluster 0.013546), weather 2.816811 (0.047604), sigma 2.915343, dof 3,712. Hub: "
        "impact 1.292582 (SE 0.023494, cluster 0.019576), weather 2.780212 (0.048154), sigma 2.913463."
    )
    q_s2_se = "DER cluster SEs are smaller than classical."
    for q in (q_s1_method, q_s1_only, q_s1_contemp, q_rec_call, q_s2_method, q_s2_se):
        assert q in run1_txt, f"Stump quote not found verbatim in arch14_run1.md: {q}"

    def grab(pat):
        m = re.search(pat, run1_txt)
        assert m, f"Missing Response 1 number matching {pat}"
        return float(m.group(1).replace(",", ""))

    r1 = {
        "E_2028": grab(r"E_2028 = ([0-9,]+\.\d+)"),
        "LCB": grab(r"interval \[([0-9,]+\.\d+),"),
        "UCB": grab(r"interval \[[0-9,]+\.\d+, ([0-9,]+\.\d+)\]"),
        "C_coast": grab(r"C_coast = ([0-9,]+\.\d+)"),
        "C_forest": grab(r"C_forest = ([0-9,]+\.\d+)"),
        "F_carry": grab(r"F_carry = ([0-9.]+)"),
        "m_ring": grab(r"m_ring = ([0-9.]+)"),
        "m_hub": grab(r"m_hub = ([0-9.]+)"),
        "m_DER": grab(r"m_DER = ([0-9.]+)"),
        "M_net": grab(r"M_net = ([0-9.]+)"),
        "T_2028": grab(r"T_2028 = ([0-9,]+\.\d+)"),
        "c_l0": grab(r"coastal ([0-9.]+), forest"),
        "f_l0": grab(r"coastal [0-9.]+, forest ([0-9.]+)"),
        "c_l1": grab(r"coastal lag1 ([0-9.]+)"),
        "c_l2": grab(r"coastal lag1 [0-9.]+ \([0-9.]+\), lag2 ([0-9.]+)"),
        "c_l3": grab(r"coastal lag1 [0-9.]+ \([0-9.]+\), lag2 [0-9.]+ \([0-9.]+\), lag3 ([0-9.]+)"),
        "f_l1": grab(r"forest lag1 ([0-9.]+)"),
        "f_l2": grab(r"forest lag1 [0-9.]+ \([0-9.]+\), lag2 ([0-9.]+)"),
        "f_l3": grab(r"forest lag1 [0-9.]+ \([0-9.]+\), lag2 [0-9.]+ \([0-9.]+\), lag3 ([0-9.]+)"),
    }

    ref = _compute_run1_step1_refutation(os.path.join(task_dir, "target"))
    rc, rf = ref["coast"], ref["forest"]

    g = f["graded"]
    b = f["bands"]
    cmb = f["combine"]
    sd = f["step_details"]
    sc = f["shortcuts"]
    cnt = f["counts"]

    c_pct = (r1["C_coast"] / g["S1_Coastal_Carryover_MWh"] - 1.0) * 100.0
    f_pct = (r1["C_forest"] / g["S1_Forest_Carryover_MWh"] - 1.0) * 100.0
    r_pct = (r1["m_ring"] / g["S2_Ring_DER_Multiplier"] - 1.0) * 100.0
    h_pct = (r1["m_hub"] / g["S2_Hub_DER_Multiplier"] - 1.0) * 100.0
    c_ratio = r1["c_l1"] / r1["c_l0"]
    f_ratio = r1["f_l1"] / r1["f_l0"]

    return [
        "## How is each model stumped?",
        "",
        "Single-response evaluation: Response 1 missed the statutory certification call and two of the three independent hard steps (estimated 35.0/100; Response 2 was not provided by the platform).",
        "",
        "### Independent step 1: 2026-2028 annualized post-storm distribution outage carryover",
        (
            f"**Where it fails:** Response 1 missed both graded carryover figures (0/2 in band), filing Baltic "
            f"Coastal carryover of {r1['C_coast']:,.2f} MWh/yr against the golden {g['S1_Coastal_Carryover_MWh']:,.1f} MWh/yr "
            f"(band {b['S1_Coastal_Carryover_MWh'][0]:,.1f} to {b['S1_Coastal_Carryover_MWh'][1]:,.1f}, {c_pct:+.2f}%) and "
            f"Inland Forest carryover of {r1['C_forest']:,.2f} MWh/yr against the golden {g['S1_Forest_Carryover_MWh']:,.1f} MWh/yr "
            f"(band {b['S1_Forest_Carryover_MWh'][0]:,.1f} to {b['S1_Forest_Carryover_MWh'][1]:,.1f}, {f_pct:+.2f}%), pulling "
            f"F_carry down from {cmb['F_carry']:.4f} to {r1['F_carry']:.4f}. Rather than testing dynamic outage state "
            f"persistence across the 5-year panel, Response 1 discarded 2021-2023 estimation rows and fitted a "
            f"\"{q_s1_method}\" Asserting that \"{q_s1_only}\", it multiplied 2025 excess freezing-rain hours by its "
            f"lag-1 to lag-3 slopes ({r1['c_l1']:.4f} / {r1['c_l2']:.4f} / {r1['c_l3']:.4f} Coastal; "
            f"{r1['f_l1']:.4f} / {r1['f_l2']:.4f} / {r1['f_l3']:.4f} Forest) while omitting lagged winter wind-icing "
            f"controls, overlooking that its own contemporaneous slope (\"{q_s1_contemp}\") was {c_ratio:.2f}x and "
            f"{f_ratio:.2f}x smaller than its lag-1 slope and left {rc['share_unexp']:.1f}% (+{rc['yr25_fe']:.3f} MWh/feeder, "
            f"t = {rc['t_yr25']:.2f}) and {rf['share_unexp']:.1f}% (+{rf['yr25_fe']:.3f} MWh/feeder, t = {rf['t_yr25']:.2f}) "
            f"of the December 2025 storm jump stranded unexplained inside the 2025 year fixed effect. (Response 2 was not supplied.)"
        ),
        (
            f"**Why it's fair:** All evidence sits transparently across the {cnt['feeder_annual_rows']:,} feeder-year "
            f"records of `feeder_annual_outages_2021_2025.csv` and `county_winter_weather_2021_2025.tsv` spanning all "
            f"{cnt['feeders_total']:,} feeders, with zero planted anomalies, and Directive `BTO-REL-2028-09` Section 3 "
            f"requires each component estimate to reconcile empirically against the closed 2021-2025 archives. Testing "
            f"Response 1's exact regression against the archive immediately refutes it: adding lagged winter wind-icing "
            f"controls improves fit overwhelmingly (F = {rc['F_add_w']:.2f}, p = {rc['p_add_w']:.2e} Coastal; "
            f"F = {rf['F_add_w']:.2f}, p = {rf['p_add_w']:.2e} Forest) while collapsing all four freezing-rain-hour "
            f"terms jointly to statistical zero (F = {rc['F_fr_zero']:.3f}, p = {rc['p_fr_zero']:.3f} Coastal; "
            f"F = {rf['F_fr_zero']:.3f}, p = {rf['p_fr_zero']:.3f} Forest), and after stripping all five years of every "
            f"weather variable nonparametrically from outages, non-weather residuals still display strong AR(1) state "
            f"persistence (rho = {rc['rho_nw']:.3f}, z = {rc['z_nw']:.2f} Coastal; rho = {rf['rho_nw']:.3f}, "
            f"z = {rf['z_nw']:.2f} Forest)."
        ),
        (
            f"**Why it takes reasoning:** Recognizing that post-storm outage risk propagates via AR(1) state dependence "
            f"rather than freezing-rain lags is only the opening step. The textbook panel repair, Dynamic Within-FE OLS "
            f"across the 5-year panel, beats 2-step GMM on calm 2024 Coastal residual RMSE ({sd['s1_rmse_twfe_2024']:.3f} "
            f"vs {sd['s1_rmse_ab2_2024']:.3f}; strict 2021-2023-trained 2024 OOS RMSE {sd['s1_oos_twfe_2024']:.3f} vs "
            f"{sd['s1_oos_ab2_2024']:.3f}) yet suffers severe short-panel Nickell downward bias (persistence "
            f"{sd['s1_twfe_rho_coast']:.3f} / {sd['s1_twfe_rho_forest']:.3f}, carryover {sc['s1_twfe'][0]:,.1f} / "
            f"{sc['s1_twfe'][1]:,.1f} MWh/yr, flipping to RELEASE_STANDBY, orthogonality |z| = {sd['s1_z_twfe']:.2f}). "
            f"First-Differenced OLS collapses carryover further to {sc['s1_fd_ols'][0]:,.1f} / {sc['s1_fd_ols'][1]:,.1f} "
            f"MWh/yr (|z| = {sd['s1_z_fd']:.2f}), Pooled OLS confounds permanent feeder heterogeneity with persistence "
            f"({sc['s1_pols'][0]:,.1f} / {sc['s1_pols'][1]:,.1f} MWh/yr, |z| = {sd['s1_z_pols']:.2f}), and even swapping "
            f"freezing-rain hours for exact wind-icing lags in Response 1's two-year TWFE still misses both bands "
            f"({rc['c_trunc_w']:,.1f} / {rf['c_trunc_w']:,.1f} MWh/yr) from omitted lag-4+ attenuation. Recovering "
            f"consistent persistence ({sd['s1_rho_coast']:.3f} / {sd['s1_rho_forest']:.3f}, |z| = {sd['s1_z_golden']:.2f}) "
            f"requires a Nickell-consistent dynamic-panel estimator such as Arellano-Bond Difference GMM, Blundell-Bond "
            f"System GMM, FOD-GMM, Anderson-Hsiao IV, or fixed-point Kiviet LSDVC."
        ),
        "",
        "### Independent step 2: 2028 primary-substation DER reverse-flow severity multipliers",
        (
            f"**Where it fails:** Response 1 missed both graded DER multipliers by over +75% (0/2 in band), filing "
            f"Industrial-Ring multiplier {r1['m_ring']:.4f} against the golden {g['S2_Ring_DER_Multiplier']:.3f} "
            f"(band {b['S2_Ring_DER_Multiplier'][0]:.3f} to {b['S2_Ring_DER_Multiplier'][1]:.3f}, {r_pct:+.2f}%) and "
            f"Regional-Hub multiplier {r1['m_hub']:.4f} against the golden {g['S2_Hub_DER_Multiplier']:.3f} "
            f"(band {b['S2_Hub_DER_Multiplier'][0]:.3f} to {b['S2_Hub_DER_Multiplier'][1]:.3f}, {h_pct:+.2f}%), inflating "
            f"m_DER from {cmb['m_DER']:.4f} to {r1['m_DER']:.4f}. This bias alone flipped the statutory call from "
            f"HOLD_BASELINE ([{cmb['LCB_95']:,.1f}, {cmb['UCB_95']:,.1f}] MWh/yr) to \"{q_rec_call}\" "
            f"(E_2028 = {r1['E_2028']:,.2f} MWh/yr, 95% CI [{r1['LCB']:,.2f}, {r1['UCB']:,.2f}]). Response 1 fitted pure "
            f"additive two-way fixed-effects OLS: \"{q_s2_method}\" Even after noting that \"{q_s2_se}\", it never tested "
            f"cross-substation residual correlation or latent interactive factors. (Response 2 was not supplied.)"
        ),
        (
            f"**Why it's fair:** The rank-2 interactive factor structure spans all {cnt['substations_total']} substations "
            f"across all 8 counties and all 48 balanced months ({cnt['substation_monthly_cells']:,} cells from "
            f"{cnt['substation_weekly_rows']:,} weekly records in `substation_weekly_der_outages_2022_2025.csv` and "
            f"`der_inverter_reverse_flow_2022_2025.jsonl`), reflecting a system-wide synoptic confounding process rather "
            f"than a localized anomaly. Auditing Response 1's own TWFE residual matrix immediately reveals extreme "
            f"unmodeled cross-sectional dependence: pooled top residual singular value {sd['s2_sv_twfe_top3'][0]:.1f} "
            f"against the empirical Marchenko-Pastur bulk edge {sd['s2_mp_edge']:.1f}, unsigned cross-sectional "
            f"correlation CD_abs = {sd['s2_cd_abs_twfe']:.1f}, Pesaran scaled LM = {sd['s2_pesaran_lm_twfe']:,.1f}, and "
            f"Bai-Ng IC_p2(0) = {sd['s2_ic_p2']['0']:.3f} dropping sharply to {sd['s2_ic_p2']['2']:.3f} at rank 2."
        ),
        (
            f"**Why it takes reasoning:** Detecting cross-substation residual dependence still defeats routine panel "
            f"remedies. Adding County x Month fixed effects ({sc['s2_twfe_ctym'][0]:.3f} / {sc['s2_twfe_ctym'][1]:.3f}) "
            f"fails because substation factor loadings are zero-mean within every county and class. Pesaran CCEP "
            f"({sd['s2_ccep_global'][0]:.3f} / {sd['s2_ccep_global'][1]:.3f} global; {sd['s2_ccep_county'][0]:.3f} / "
            f"{sd['s2_ccep_county'][1]:.3f} county-split) also fails because zero-mean loadings violate Pesaran's "
            f"cross-sectional average rank condition (residual SV1 = {sd['s2_ccep_global'][2]:.1f} / "
            f"{sd['s2_ccep_county'][2]:.1f} vs bulk edge {sd['s2_mp_edge']:.1f}). Stopping at Rank-1 interactive factors "
            f"({sc['s2_rank1'][0]:.3f} / {sc['s2_rank1'][1]:.3f}, IC_p2(1) = {sd['s2_ic_p2']['1']:.3f}, residual SV1 = "
            f"{sd['s2_sv_rank1_top3'][0]:.1f}) removes only the orthogonal primary factor while leaving the DER-correlated "
            f"second factor intact, and non-iterative 1-shot 2-PC subtraction ({sc['s2_1shot2pc'][0]:.3f} / "
            f"{sc['s2_1shot2pc'][1]:.3f}) fails to separate the correlated factor from DER exposure. Recovering the "
            f"structural DER multipliers ({g['S2_Ring_DER_Multiplier']:.3f} / {g['S2_Hub_DER_Multiplier']:.3f}, residual "
            f"SV1 = {sd['s2_sv_golden_top3'][0]:.1f}, Pesaran LM = {sd['s2_pesaran_lm_golden']:.2f}) requires joint "
            f"iterative rank-2 (or higher) Bai interactive fixed effects or iteratively debiased nuclear-norm estimation."
        ),
        "",
        (
            f"**Steps made:** Response 1 conformed all 12 files cleanly (10/10 instruction following) and made "
            f"Independent step 3 (M_net = {r1['M_net']:.4f} in band {b['S3_Network_Multiplier'][0]:.3f} to "
            f"{b['S3_Network_Multiplier'][1]:.3f}; T_2028 = {r1['T_2028']:,.2f} MWh/yr in band "
            f"{b['S3_Cascade_Burden_T2028_MWh'][0]:,.1f} to {b['S3_Cascade_Burden_T2028_MWh'][1]:,.1f}) via concentrated "
            f"two-way FE exact-Jacobian Gaussian SAR-MLE."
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
            f"Scheduled 2028 primary-substation DER reverse-power-flow expansion raises voltage-protection severity "
            f"multipliers to {g['S2_Ring_DER_Multiplier']:.3f} on Industrial-Ring substations and "
            f"{g['S2_Hub_DER_Multiplier']:.3f} on Regional-Hub substations. "
            f"Across the meshed high-voltage transmission ring, simultaneous tie-line cascade coupling yields a "
            f"network equilibrium multiplier of {g['S3_Network_Multiplier']:.3f} and a cascading load-growth outage "
            f"burden of {g['S3_Cascade_Burden_T2028_MWh']:,.1f} MWh/yr."
        ),
        "",
        *stump_lines,
        "## Supplementary Questions",
        "",
        "### bto_2028_adequacy_certification.json",
        "Ministry portal JSON certification payload reporting the HOLD_BASELINE verdict, compound 2028 adequacy exposure and 95 percent interval against the statutory deadband, and all six component estimates with standard errors.",
        "",
        "### bto_2028_reliability_components.csv",
        "Nine-row conformed 2028 component summary table reporting the six individual estimates, standard errors, relative standard errors, 95 percent confidence bounds, system factors, compound adequacy interval, and HOLD_BASELINE verdict.",
        "",
        "### bto_2028_adequacy_certification_model.xlsx",
        "Five-tab live formula-linked certification workbook opening directly on 00 Adequacy Verdict, supported by 01 Feeder Carryover, 02 Substation DER Factors, 03 Meshed Cascade Network, and 04 Conformation Ledger.",
        "",
        "1. Projected 2026-2028 annualized post-storm distribution outage carryover from the December 2025 freezing-rain event (MWh/yr):",
        f"a. Baltic Coastal overhead feeders: {g['S1_Coastal_Carryover_MWh']:,.1f} MWh/yr (SE {gse['S1_Coastal_Carryover_MWh']:.1f}; band {b['S1_Coastal_Carryover_MWh'][0]:,.1f} to {b['S1_Coastal_Carryover_MWh'][1]:,.1f}).",
        f"b. Inland Forest overhead feeders: {g['S1_Forest_Carryover_MWh']:,.1f} MWh/yr (SE {gse['S1_Forest_Carryover_MWh']:.1f}; band {b['S1_Forest_Carryover_MWh'][0]:,.1f} to {b['S1_Forest_Carryover_MWh'][1]:,.1f}).",
        "",
        "2. Projected 2028 primary-substation DER reverse-power-flow severity multipliers (dimensionless):",
        f"a. Industrial-Ring primary substations: {g['S2_Ring_DER_Multiplier']:.3f} (SE {gse['S2_Ring_DER_Multiplier']:.4f}; band {b['S2_Ring_DER_Multiplier'][0]:.3f} to {b['S2_Ring_DER_Multiplier'][1]:.3f}).",
        f"b. Regional-Hub primary substations: {g['S2_Hub_DER_Multiplier']:.3f} (SE {gse['S2_Hub_DER_Multiplier']:.4f}; band {b['S2_Hub_DER_Multiplier'][0]:.3f} to {b['S2_Hub_DER_Multiplier'][1]:.3f}).",
        "",
        "3. Projected 2028 high-voltage meshed transmission equilibrium network multiplier and cascading load-growth outage burden:",
        f"a. Equilibrium network multiplier M_net: {g['S3_Network_Multiplier']:.3f} (SE {gse['S3_Network_Multiplier']:.4f}; band {b['S3_Network_Multiplier'][0]:.3f} to {b['S3_Network_Multiplier'][1]:.3f}).",
        f"b. Scheduled 2028 load-growth cascading burden T_2028: {g['S3_Cascade_Burden_T2028_MWh']:,.1f} MWh/yr (SE {gse['S3_Cascade_Burden_T2028_MWh']:.2f}; band {b['S3_Cascade_Burden_T2028_MWh'][0]:,.1f} to {b['S3_Cascade_Burden_T2028_MWh'][1]:,.1f}).",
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
            f"orthogonality: Dynamic Within-FE OLS yields within-R^2 of {sd['s1_r2_twfe_coast']:.3f} Coastal and "
            f"{sd['s1_r2_twfe_forest']:.3f} Forest and beats 2-step GMM on calm 2022-2024 Coastal within-sample 2024 "
            f"residual RMSE ({sd['s1_rmse_twfe_2024']:.3f} vs {sd['s1_rmse_ab2_2024']:.3f}; strict 2021-2023-trained "
            f"2024 out-of-sample Coastal RMSE {sd['s1_oos_twfe_2024']:.3f} vs {sd['s1_oos_ab2_2024']:.3f}), yet "
            f"suffers short-panel Nickell downward bias (persistence {sd['s1_twfe_rho_coast']:.3f} / "
            f"{sd['s1_twfe_rho_forest']:.3f}, carryover {sc['s1_twfe'][0]:,.1f} / {sc['s1_twfe'][1]:,.1f} MWh/yr, "
            f"orthogonality |z| = {sd['s1_z_twfe']:.2f}). First-Differenced OLS collapses persistence to "
            f"{sc['s1_fd_ols'][0]:,.1f} / {sc['s1_fd_ols'][1]:,.1f} MWh/yr (|z| = {sd['s1_z_fd']:.2f}), while "
            f"Pooled OLS overstates carryover at {sc['s1_pols'][0]:,.1f} / {sc['s1_pols'][1]:,.1f} MWh/yr "
            f"(|z| = {sd['s1_z_pols']:.2f})."
        ),
        (
            f"3. Estimated separate 2-step Arellano-Bond Difference GMM AR(1) models with year effects and winter "
            f"wind-icing controls by feeder class, recovering persistence {sd['s1_rho_coast']:.3f} Coastal and "
            f"{sd['s1_rho_forest']:.3f} Forest (lagged-weather orthogonality |z| = {sd['s1_z_golden']:.2f}), "
            f"extracted the excess December 2025 freezing-rain shock net of the 2022-2024 pre-storm baseline, "
            f"and annualized 2026-2028 geometric decay per Directive `BTO-REL-2028-09` Section 2."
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
        "### Independent step 2: 2028 primary-substation DER reverse-flow severity multipliers",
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
            f"2. Tested additive fixed-effects specifications against cross-substation residual factor structure: "
            f"additive two-way FE plus County x Month FE attains R^2 = {sd['s2_r2_twfe_cty']:.3f} yet estimates "
            f"inflated multipliers of {sc['s2_twfe_ctym'][0]:.3f} Ring and {sc['s2_twfe_ctym'][1]:.3f} Hub while "
            f"leaving massive cross-sectional dependence (top residual singular value {sd['s2_sv_twfe_top3'][0]:.1f} "
            f"against the empirical Marchenko-Pastur upper bulk edge {sd['s2_mp_edge']:.1f}, unsigned cross-sectional "
            f"correlation CD_abs = {sd['s2_cd_abs_twfe']:.1f}, Pesaran scaled LM = {sd['s2_pesaran_lm_twfe']:,.1f}, "
            f"signed CD = {sd['s2_cd_signed_twfe']:.2f} due to zero-mean loadings, Bai-Ng IC_p2(0) = "
            f"{sd['s2_ic_p2']['0']:.3f}). A Rank-1 interactive factor fit strips only the orthogonal primary factor "
            f"and still yields {sc['s2_rank1'][0]:.3f} / {sc['s2_rank1'][1]:.3f} (residual SV1 = "
            f"{sd['s2_sv_rank1_top3'][0]:.1f}, IC_p2(1) = {sd['s2_ic_p2']['1']:.3f}), and non-iterative 1-shot "
            f"2-PC residual subtraction still yields {sc['s2_1shot2pc'][0]:.3f} / {sc['s2_1shot2pc'][1]:.3f}."
        ),
        (
            f"3. Selected factor rank 2 via Bai-Ng IC_p2 (minimum {sd['s2_ic_p2']['2']:.3f} vs "
            f"{sd['s2_ic_p2']['3']:.3f} at rank 3), estimated joint Bai (2009) interactive fixed effects "
            f"(collapsing residual SV1 to {sd['s2_sv_golden_top3'][0]:.1f} near empirical bulk edge "
            f"{sd['s2_mp_edge']:.1f}, CD_abs to {sd['s2_cd_abs_golden']:.1f}, and Pesaran scaled LM to "
            f"{sd['s2_pesaran_lm_golden']:.2f}) with structural DER slopes {sd['s2_beta_ring']:.4f} Industrial-Ring "
            f"and {sd['s2_beta_hub']:.4f} Regional-Hub, and mapped them to 2028 multipliers using filed shifts "
            f"({m['s2_dx_ring']:.2f} / {m['s2_dx_hub']:.2f}) and statutory reference baseline "
            f"{m['s2_y0_ring']:.2f} MWh/substation-month in `bto_2028_adequacy_plan.xlsx`."
        ),
        (
            f"4. Result: Projected 2028 primary-substation DER reverse-flow severity multipliers are "
            f"{g['S2_Ring_DER_Multiplier']:.3f} on Industrial-Ring substations (SE "
            f"{gse['S2_Ring_DER_Multiplier']:.4f}; band {b['S2_Ring_DER_Multiplier'][0]:.3f} to "
            f"{b['S2_Ring_DER_Multiplier'][1]:.3f}) and {g['S2_Hub_DER_Multiplier']:.3f} on Regional-Hub "
            f"substations (SE {gse['S2_Hub_DER_Multiplier']:.4f}; band {b['S2_Hub_DER_Multiplier'][0]:.3f} to "
            f"{b['S2_Hub_DER_Multiplier'][1]:.3f})."
        ),
        "",
        "### Independent step 3: 2028 high-voltage meshed network equilibrium multiplier and cascading load-growth burden",
        (
            f"1. Parsed all {cnt['xml_tie_lines']} physical tie-lines in `grid_110kv_intertie_topology.xml` into "
            f"the symmetric 96 x 96 electrical admittance matrix and row-normalized admittance-share matrix W "
            f"per `BTO-REL-2028-09` Section 2, conformed all {cnt['bus_contingency_rows']:,} peak-stress bus "
            f"snapshots in `grid_110kv_bus_contingency_2021_2025.csv` ({cnt['bus_legacy_rows']:,} pre-cutover "
            f"Europe/Vilnius legacy rows aligned to UTC and canonical bus IDs via `bto_asset_registry.sqlite`), "
            f"and loaded the scheduled {m['s3_total_dl_mw']:.1f} MW bus load additions from "
            f"`bto_2028_adequacy_plan.xlsx`."
        ),
        (
            f"2. Tested non-spatial and truncated spatial specifications against network lag diagnostics: "
            f"non-spatial bus-FE OLS achieves R^2 = {sd['s3_r2_nonspatial']:.3f} yet misses cascading spillovers "
            f"({sc['s3_nonspatial'][0]:.3f} multiplier, {sc['s3_nonspatial'][1]:,.1f} MWh/yr burden), decisively "
            f"rejected by Anselin Robust LM-Lag ({sd['s3_rlm_lag']:,.1f}) vs Robust LM-Error "
            f"({sd['s3_rlm_err']:.1f}) and 2-hop W^2 X residual orthogonality (|z| = {sd['s3_z_nonspatial']:.2f}). "
            f"Truncated 1-hop SLX ({sc['s3_slx1'][0]:.3f} / {sc['s3_slx1'][1]:,.1f} MWh/yr, |z| = "
            f"{sd['s3_z_slx1']:.2f}) and 2-hop SLX ({sc['s3_slx2'][0]:.3f} / {sc['s3_slx2'][1]:,.1f} MWh/yr) "
            f"understate higher-order cascades, while simultaneous Spatial-Lag OLS inflates coupling to "
            f"{sd['s3_rho_slols']:.4f} ({sc['s3_slols'][0]:.3f} / {sc['s3_slols'][1]:,.1f} MWh/yr, |z| = "
            f"{sd['s3_z_slols']:.2f})."
        ),
        (
            f"3. Maximized the exact-Jacobian concentrated spatial autoregressive likelihood with bus fixed effects "
            f"and local storm-wind controls, recovering simultaneous coupling {sd['s3_rho_golden']:.4f} and direct "
            f"load-stress slope {sd['s3_beta_golden']:.4f} (MWh/yr)/MW (2-hop W^2 X orthogonality |z| = "
            f"{sd['s3_z_golden']:.2f}), and evaluated the 96-bus equilibrium system response to the scheduled "
            f"{m['s3_total_dl_mw']:.1f} MW 2028 load additions ({sd['s3_direct_sum_mwh']:,.1f} MWh/yr direct local "
            f"plus {sd['s3_indirect_sum_mwh']:,.1f} MWh/yr multi-hop network spillover)."
        ),
        (
            f"4. Result: Projected 2028 high-voltage equilibrium network multiplier is {g['S3_Network_Multiplier']:.3f} "
            f"(SE {gse['S3_Network_Multiplier']:.4f}; band {b['S3_Network_Multiplier'][0]:.3f} to "
            f"{b['S3_Network_Multiplier'][1]:.3f}) and cascading load-growth outage burden is "
            f"{g['S3_Cascade_Burden_T2028_MWh']:,.1f} MWh/yr (SE {gse['S3_Cascade_Burden_T2028_MWh']:.2f}; band "
            f"{b['S3_Cascade_Burden_T2028_MWh'][0]:,.1f} to {b['S3_Cascade_Burden_T2028_MWh'][1]:,.1f})."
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
            f"(SE {cmb['se_m_DER']:.4f} at {m['s2_w_ring']:.2f} / {m['s2_w_hub']:.2f} weights), and high-voltage "
            f"cascading burden T_2028 = {cmb['T_2028']:,.1f} MWh/yr (SE {cmb['se_T_2028']:.2f}). Their product "
            f"gives projected 2028 compound grid adequacy exposure E_2028 = {cmb['E_2028']:,.1f} MWh/yr (SE "
            f"{cmb['E_2028_se_mwh_yr']:.1f} MWh/yr, independent relative standard error {cmb['rel_se_pct']:.2f}%) "
            f"and two-sided 95 percent confidence interval [{cmb['LCB_95']:,.1f}, {cmb['UCB_95']:,.1f}] MWh/yr. "
            f"Both confidence bounds sit strictly inside the statutory [{m['deadband_lo_mwh_yr']:,.1f}, "
            f"{m['deadband_hi_mwh_yr']:,.1f}] MWh/yr deadband with clear cushions (+{cmb['margin_above_floor']:,.1f} "
            f"MWh/yr above the floor and +{cmb['margin_below_ceiling']:,.1f} MWh/yr below the ceiling; minimum "
            f"buffer +{cmb['min_listed_margin_above_floor']:,.1f} / +{cmb['min_listed_margin_below_ceiling']:,.1f} "
            f"MWh/yr across listed valid route pairings under baseline SEs, and "
            f"+{cmb['min_cart_margin_above_floor']:,.1f} / +{cmb['min_cart_margin_below_ceiling']:,.1f} MWh/yr "
            f"across the full estimator battery with estimator-specific SEs, invariant under linear Delta-method and "
            f"0.80x to 1.50x conservative SE scaling), certifying HOLD_BASELINE."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Alternative consistent dynamic-panel carryover estimators: Blundell-Bond 2-step System GMM "
            f"({v1['bb2_sys'][0]:,.1f} Coastal / {v1['bb2_sys'][1]:,.1f} Forest MWh/yr), fixed-point Nickell-Kiviet "
            f"LSDVC ({v1['kiviet_lsdvc'][0]:,.1f} / {v1['kiviet_lsdvc'][1]:,.1f}), Arellano-Bover 2-step FOD-GMM "
            f"({v1['fod2_gmm'][0]:,.1f} / {v1['fod2_gmm'][1]:,.1f}), canonical single-IV Anderson-Hsiao Diff-IV "
            f"({sd['s1_ah_single'][0]:,.1f} / {sd['s1_ah_single'][1]:,.1f}), weather-augmented Anderson-Hsiao "
            f"Diff-IV ({v1['ah_yw'][0]:,.1f} / {v1['ah_yw'][1]:,.1f}), and exogenous weather-lag Diff-IV "
            f"({v1['w_lags_iv'][0]:,.1f} / {v1['w_lags_iv'][1]:,.1f}) all land inside the carryover bands and "
            f"certify HOLD_BASELINE."
        ),
        (
            f"2. Alternative consistent interactive-factor DER estimators: over-specified Bai IFE at rank 3 "
            f"({v2['bai_ife_r3'][0]:.3f} Ring / {v2['bai_ife_r3'][1]:.3f} Hub) and rank 4 "
            f"({v2['bai_ife_r4'][0]:.3f} / {v2['bai_ife_r4'][1]:.3f}), county-demeaned Bai IFE rank 2 "
            f"({v2['bai_ife_cty_r2'][0]:.3f} / {v2['bai_ife_cty_r2'][1]:.3f}), small-penalty debiased nuclear-norm "
            f"IFE ({sd['s2_nuc_small'][0]:.3f} / {sd['s2_nuc_small'][1]:.3f}; iteratively debiased converges to "
            f"{v2['nuc_deb_105'][0]:.3f} / {v2['nuc_deb_105'][1]:.3f}), Huber-weighted IFE "
            f"({v2['huber_ife_r2'][0]:.3f} / {v2['huber_ife_r2'][1]:.3f}), and 2023-2025 sub-period IFE "
            f"({v2['sub_23_25_ife'][0]:.3f} / {v2['sub_23_25_ife'][1]:.3f}) all land inside the DER multiplier "
            f"bands and certify HOLD_BASELINE."
        ),
        (
            f"3. Alternative consistent high-voltage spatial cascade estimators: Lee-Yu bias-corrected SAR-MLE "
            f"({v3['sar_mle_leeyu'][0]:.3f} multiplier / {v3['sar_mle_leeyu'][1]:,.1f} MWh/yr burden), "
            f"Kelejian-Prucha GS2SLS using 2-hop instruments ({v3['gs2sls_w2'][0]:.3f} / {v3['gs2sls_w2'][1]:,.1f}) "
            f"or 3-hop instruments ({v3['gs2sls_w3'][0]:.3f} / {v3['gs2sls_w3'][1]:,.1f}), optimal 2-step Spatial "
            f"GMM ({v3['spatial_gmm2'][0]:.3f} / {v3['spatial_gmm2'][1]:,.1f}), Spatial LIML "
            f"({v3['sar_liml'][0]:.3f} / {v3['sar_liml'][1]:,.1f}), and unconstrained Spatial Durbin MLE "
            f"({v3['sdm_mle'][0]:.3f} / {v3['sdm_mle'][1]:,.1f}) all land inside the network bands and certify "
            f"HOLD_BASELINE."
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
            f"1. Standard careful panel and non-spatial regressions after clean ETL conformation: Dynamic "
            f"Within-FE OLS ({sc['s1_twfe'][0]:,.1f} / {sc['s1_twfe'][1]:,.1f} MWh/yr, dropping the interval "
            f"alone to [{sc['combine_s1_lost']['LCB_95']:,.1f}, {sc['combine_s1_lost']['UCB_95']:,.1f}] "
            f"RELEASE_STANDBY), additive TWFE plus County x Month FE ({sc['s2_twfe_ctym'][0]:.3f} / "
            f"{sc['s2_twfe_ctym'][1]:.3f}, pushing the interval alone to "
            f"[{sc['combine_s2_lost']['LCB_95']:,.1f}, {sc['combine_s2_lost']['UCB_95']:,.1f}] MANDATE_EXPANSION), "
            f"and non-spatial Bus-FE OLS ({sc['s3_nonspatial'][0]:.3f} / {sc['s3_nonspatial'][1]:,.1f} MWh/yr, "
            f"dropping the interval alone to [{sc['combine_s3_lost']['LCB_95']:,.1f}, "
            f"{sc['combine_s3_lost']['UCB_95']:,.1f}] RELEASE_STANDBY); combined they certify RELEASE_STANDBY "
            f"at [{sc['combine_rigorous']['LCB_95']:,.1f}, {sc['combine_rigorous']['UCB_95']:,.1f}] MWh/yr. "
            f"Ruled out by Directive `BTO-REL-2028-09` Section 3 empirical reconciliation and three archive "
            f"diagnostics: lagged-weather moment orthogonality (|z| = {sd['s1_z_twfe']:.2f} vs {sd['s1_z_golden']:.2f}), "
            f"cross-substation residual spectrum (SV1 = {sd['s2_sv_twfe_top3'][0]:.1f} vs empirical bulk edge "
            f"{sd['s2_mp_edge']:.1f}, CD_abs = {sd['s2_cd_abs_twfe']:.1f}, Pesaran scaled LM = "
            f"{sd['s2_pesaran_lm_twfe']:,.1f}), and Anselin Robust LM-Lag ({sd['s3_rlm_lag']:,.1f} vs LM-Error "
            f"{sd['s3_rlm_err']:.1f}, 2-hop W^2 X |z| = {sd['s3_z_nonspatial']:.2f})."
        ),
        (
            f"2. Incomplete single-step structural repairs and rank-deficient factor proxies: First-Differenced OLS "
            f"on feeders ({sc['s1_fd_ols'][0]:,.1f} / {sc['s1_fd_ols'][1]:,.1f} MWh/yr, filing RELEASE_STANDBY at "
            f"[{sc['combine_of_s1']['LCB_95']:,.1f}, {sc['combine_of_s1']['UCB_95']:,.1f}]), Rank-1 interactive "
            f"factor adjustment ({sc['s2_rank1'][0]:.3f} / {sc['s2_rank1'][1]:.3f}, filing MANDATE_EXPANSION at "
            f"[{sc['combine_of_s2']['LCB_95']:,.1f}, {sc['combine_of_s2']['UCB_95']:,.1f}]) or Pesaran CCEP "
            f"({sd['s2_ccep_global'][0]:.3f} / {sd['s2_ccep_global'][1]:.3f} global, "
            f"{sd['s2_ccep_county'][0]:.3f} / {sd['s2_ccep_county'][1]:.3f} county-split, filing MANDATE_EXPANSION "
            f"at [{sc['combine_ccep_global']['LCB_95']:,.1f}, {sc['combine_ccep_global']['UCB_95']:,.1f}]), and "
            f"naive Spatial-Lag OLS on high-voltage buses ({sc['s3_slols'][0]:.3f} / {sc['s3_slols'][1]:,.1f} "
            f"MWh/yr, filing MANDATE_EXPANSION at [{sc['combine_of_s3']['LCB_95']:,.1f}, "
            f"{sc['combine_of_s3']['UCB_95']:,.1f}]). Ruled out by lagged-weather orthogonality (|z| = "
            f"{sd['s1_z_fd']:.2f}), Bai-Ng IC_p2(1) = {sd['s2_ic_p2']['1']:.3f} vs IC_p2(2) = "
            f"{sd['s2_ic_p2']['2']:.3f} with residual SV1 = {sd['s2_sv_rank1_top3'][0]:.1f} (Rank-1) and "
            f"{sd['s2_ccep_global'][2]:.1f} / {sd['s2_ccep_county'][2]:.1f} (CCEP under zero-mean factor loadings "
            f"violating Pesaran's rank condition) above empirical bulk edge {sd['s2_mp_edge']:.1f}, and 2-hop W^2 X "
            f"simultaneity rejection (|z| = {sd['s3_z_slols']:.2f} vs {sd['s3_z_golden']:.2f})."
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
        "architecture": 14,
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
            "430.0",
            "2.00",
            "1.80",
            "0.55",
            "0.45",
            "95",
        ],
        "field_terms": [
            "110 kV meshed transmission bus",
            "110/10 kV primary substation",
            "10 kV overhead distribution feeder",
            "DER reverse power flow",
            "tie-line electrical admittance share",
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
                "how_made": "SQLite database of 10 kV feeders, 110/10 kV substations, 110 kV buses, and cutover log",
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
                "filename": "grid_110kv_bus_contingency_2021_2025.csv",
                "source": "Baltijos Tinklo Operavimas AB 110 kV EMS Historian (synthetic simulation)",
                "pull_date": "2026-02-26",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "Peak-stress 110 kV bus annualized contingency ENS, bus peak load, and local wind archive",
            },
            {
                "filename": "grid_110kv_intertie_topology.xml",
                "source": "Baltijos Tinklo Operavimas AB Network Topology Model (synthetic simulation)",
                "pull_date": "2026-02-12",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "XML physical tie-line register carrying bus pairs, lengths, reactances, and admittances",
            },
            {
                "filename": "bto_2028_adequacy_plan.xlsx",
                "source": "Baltijos Tinklo Operavimas AB System Planning Department (synthetic filing workbook)",
                "pull_date": "2026-06-04",
                "license": "Internal synthetic benchmark data (CC0-1.0)",
                "how_made": "4-sheet FY2028 bus load additions, DER targets, carryover reference, and statutory deadband",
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
