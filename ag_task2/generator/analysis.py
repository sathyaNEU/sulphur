#!/usr/bin/env python3
"""Pure file-based analytical solver for ag_task2 v5 (reads ONLY shipped target/ files; zero oracle imports).

Reconstructs all four independent steps from the 10 active multi-format files in target/
(JSON, XLSX, CSV, TSV, SQLITE), evaluates the 48-variant (20,736-combination) stability grid,
computes all 19 adversarial/shortcut diagnostics and non-target empirical verifications, and
returns the complete structured payload consumed by results.py, deliver.py, writeup.py, and checks.py.
"""
import csv
import datetime as dt
import itertools
import json
import math
import os
import sqlite3
import numpy as np
import openpyxl
from scipy import optimize, stats

TREASURIES = ["Zahodna Slovenija", "Vzhodna Slovenija"]


def _parse_date(s):
    s = s.strip()
    if "-" in s:
        y, m, d = s.split("-")
        return dt.date(int(y), int(m), int(d))
    d, m, y = s.split(".")
    return dt.date(int(y), int(m), int(d))


def _sigmoid(x):
    x = np.clip(x, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-x))


def _mvnorm_logpdf(X, mu, cov):
    d = X.shape[1]
    inv_c = np.linalg.inv(cov)
    _, logdet = np.linalg.slogdet(cov)
    diff = X - mu[None, :]
    q = np.einsum("ij,jk,ik->i", diff, inv_c, diff)
    return -0.5 * (d * math.log(2.0 * math.pi) + logdet + q)


def _fit_gauss_params(X, y, ch=None, diag_cov=False, shared_cov=False, trim_q=0.0):
    params = {}
    arms = (0, 1) if ch is not None else (-1,)
    for c in arms:
        mc = (ch == c) if ch is not None else np.ones(len(y), dtype=bool)
        Xc, yc = X[mc], y[mc]
        if trim_q > 0.0:
            lo = np.quantile(Xc, trim_q, axis=0)
            hi = np.quantile(Xc, 1.0 - trim_q, axis=0)
            Xc = np.clip(Xc, lo, hi)
        X0, X1 = Xc[yc == 0], Xc[yc == 1]
        mu0, mu1 = X0.mean(axis=0), X1.mean(axis=0)
        if shared_cov:
            R_all = np.vstack([X0 - mu0, X1 - mu1])
            cov_p = np.cov(R_all.T, ddof=1)
            if diag_cov:
                cov_p = np.diag(np.diag(cov_p))
            cov0 = cov1 = cov_p
        else:
            cov0 = np.cov(X0.T, ddof=1)
            cov1 = np.cov(X1.T, ddof=1)
            if diag_cov:
                cov0 = np.diag(np.diag(cov0))
                cov1 = np.diag(np.diag(cov1))
        params[c] = (mu0, cov0, mu1, cov1, float(np.mean(yc)))
    return params


def _em_prior_from_loglr(log_lr, pi_init=0.08, max_iter=400, tol=1e-10):
    pi = float(np.clip(pi_init, 1e-4, 0.7))
    lr = np.exp(np.clip(log_lr, -30.0, 30.0))
    for _ in range(max_iter):
        num = pi * lr
        post = num / (num + (1.0 - pi))
        pi_new = float(np.clip(np.mean(post), 1e-5, 0.7))
        if abs(pi_new - pi) < tol:
            return pi_new
        pi = pi_new
    return pi


def _mlls_newton_from_loglr(log_lr):
    lr = np.exp(np.clip(log_lr, -30.0, 30.0))
    def nll(pi):
        return -float(np.mean(np.log(np.clip(pi * lr + (1.0 - pi), 1e-15, None))))
    return float(optimize.minimize_scalar(nll, bounds=(1e-4, 0.7), method="bounded").x)


def _gauss_em_prim(X_u, ch_u, g_params, split_channels=False, pooled=False):
    if pooled:
        mu0, cov0, mu1, cov1, _ = g_params[-1]
        llr = _mvnorm_logpdf(X_u, mu1, cov1) - _mvnorm_logpdf(X_u, mu0, cov0)
        return 100.0 * (1.0 - _em_prior_from_loglr(llr))
    if split_channels:
        tot, n_tot = 0.0, len(X_u)
        for c in (0, 1):
            mc = (ch_u == c)
            if not np.any(mc):
                continue
            mu0, cov0, mu1, cov1, _ = g_params[c]
            llr = _mvnorm_logpdf(X_u[mc], mu1, cov1) - _mvnorm_logpdf(X_u[mc], mu0, cov0)
            tot += (float(np.sum(mc)) / n_tot) * _em_prior_from_loglr(llr)
        return 100.0 * (1.0 - tot)
    llr = np.empty(len(X_u), dtype=np.float64)
    for c in (0, 1):
        mc = (ch_u == c)
        if np.any(mc):
            mu0, cov0, mu1, cov1, _ = g_params[c]
            llr[mc] = _mvnorm_logpdf(X_u[mc], mu1, cov1) - _mvnorm_logpdf(X_u[mc], mu0, cov0)
    return 100.0 * (1.0 - _em_prior_from_loglr(llr))


def _fit_logit(X, y, l2=1e-4):
    p = X.shape[1]
    def fg(b):
        z = np.clip(X @ b, -30.0, 30.0)
        pr = 1.0 / (1.0 + np.exp(-z))
        loss = -float(np.sum(y * np.log(np.clip(pr, 1e-15, 1.0)) + (1.0 - y) * np.log(np.clip(1.0 - pr, 1e-15, 1.0))))
        loss += 0.5 * l2 * float(np.sum(b[1:] ** 2))
        g = X.T @ (pr - y)
        g[1:] += l2 * b[1:]
        return loss, g
    return optimize.minimize(fg, np.zeros(p), jac=True, method="BFGS").x


def _fit_probit(X, y, l2=1e-4):
    p = X.shape[1]
    def nll(b):
        z = np.clip(X @ b, -8.0, 8.0)
        pr = np.clip(stats.norm.cdf(z), 1e-15, 1.0 - 1e-15)
        return -float(np.sum(y * np.log(pr) + (1.0 - y) * np.log(1.0 - pr))) + 0.5 * l2 * float(np.sum(b[1:] ** 2))
    return optimize.minimize(nll, np.zeros(p), method="BFGS").x


def _fit_cloglog(X, y):
    def nll(b):
        z = np.clip(X @ b, -20.0, 5.0)
        pr = np.clip(1.0 - np.exp(-np.exp(z)), 1e-15, 1.0 - 1e-15)
        return -float(np.sum(y * np.log(pr) + (1.0 - y) * np.log(1.0 - pr)))
    return optimize.minimize(nll, np.zeros(X.shape[1]), method="BFGS").x


def _tier_info(val, bands):
    for b in bands:
        lo = float(b["min_liability_eur_m"])
        hi = b["max_liability_eur_m_exclusive"]
        if val >= lo and (hi is None or val < float(hi)):
            return b["tier_code"], b["tier_name"], float(b["statutory_appropriation_cap_eur_m"])
    raise ValueError(f"Unclassified liability {val}")


def load_frame_and_bands(target_dir):
    with open(os.path.join(target_dir, "statutory_appropriation_bands_2027.json"), encoding="utf-8") as f:
        bands_json = json.load(f)
    bands = bands_json["appropriation_ceiling_tiers"]
    ceiling_lines = sorted(
        float(b["max_liability_eur_m_exclusive"])
        for b in bands
        if b["max_liability_eur_m_exclusive"] is not None
    )

    wb = openpyxl.load_workbook(os.path.join(target_dir, "cadastral_dwelling_frame_2027.xlsx"), data_only=True)
    ws_m = wb["Municipal_Cadastral_Stock"]
    frame_k = {t: 0.0 for t in TREASURIES}
    munis = []
    for row in ws_m.iter_rows(min_row=5, values_only=True):
        if row[1] in frame_k:
            frame_k[row[1]] += float(row[4])
            munis.append({
                "nuts2_code": str(row[0]),
                "treasury": str(row[1]),
                "nuts3_subregion": str(row[2]),
                "municipality": str(row[3]),
                "dwellings_k": float(row[4]),
            })
    wb.close()
    return bands_json, bands, ceiling_lines, frame_k, munis


def solve_step1_from_files(target_dir):
    aud_seen = set()
    aud_raw = 0
    aud_by_yt = {(2024, t): [[], [], []] for t in TREASURIES}
    aud_by_yt.update({(2025, t): [[], [], []] for t in TREASURIES})
    with open(os.path.join(target_dir, "field_residency_audits_2024_2025.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            aud_raw += 1
            aid = r["audit_id"]
            if aid in aud_seen:
                continue
            aud_seen.add(aid)
            _ = _parse_date(r["audit_date"])
            yr = int(r["audit_year"])
            t = r["treasury"]
            ch = 1 if r["filing_channel"] == "EUPRAVA_DIGITAL" else 0
            y = 1 if r["verified_primary_resident"] == "NO" else 0
            x = [float(r["postal_receipt_index"]), float(r["digital_tax_health_index"]), float(r["municipal_service_index"])]
            aud_by_yt[(yr, t)][0].append(ch)
            aud_by_yt[(yr, t)][1].append(y)
            aud_by_yt[(yr, t)][2].append(x)

    reg_seen = set()
    reg_raw = 0
    reg_by_t = {t: [[], []] for t in TREASURIES}
    with open(os.path.join(target_dir, "e_uprava_signs_of_life_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            reg_raw += 1
            rid = r["record_id"]
            if rid in reg_seen:
                continue
            reg_seen.add(rid)
            _ = _parse_date(r["extract_date"])
            t = r["treasury"]
            ch = 1 if r["filing_channel"] == "EUPRAVA_DIGITAL" else 0
            x = [float(r["postal_receipt_index"]), float(r["digital_tax_health_index"]), float(r["municipal_service_index"])]
            reg_by_t[t][0].append(ch)
            reg_by_t[t][1].append(x)

    aud24, aud25, reg26 = {}, {}, {}
    for t in TREASURIES:
        aud24[t] = {
            "ch": np.array(aud_by_yt[(2024, t)][0], dtype=np.int8),
            "y": np.array(aud_by_yt[(2024, t)][1], dtype=np.int8),
            "X": np.array(aud_by_yt[(2024, t)][2], dtype=np.float64),
        }
        aud25[t] = {
            "ch": np.array(aud_by_yt[(2025, t)][0], dtype=np.int8),
            "y": np.array(aud_by_yt[(2025, t)][1], dtype=np.int8),
            "X": np.array(aud_by_yt[(2025, t)][2], dtype=np.float64),
        }
        reg26[t] = {
            "ch": np.array(reg_by_t[t][0], dtype=np.int8),
            "X": np.array(reg_by_t[t][1], dtype=np.float64),
        }

    X24 = np.vstack([aud24[t]["X"] for t in TREASURIES])
    y24 = np.concatenate([aud24[t]["y"] for t in TREASURIES])
    c24 = np.concatenate([aud24[t]["ch"] for t in TREASURIES])
    X25 = np.vstack([aud25[t]["X"] for t in TREASURIES])
    y25 = np.concatenate([aud25[t]["y"] for t in TREASURIES])
    c25 = np.concatenate([aud25[t]["ch"] for t in TREASURIES])
    X_cal, y_cal, c_cal = np.vstack([X24, X25]), np.concatenate([y24, y25]), np.concatenate([c24, c25])

    gp_full = _fit_gauss_params(X_cal, y_cal, c_cal, False, False)
    gp_lda = _fit_gauss_params(X_cal, y_cal, c_cal, False, True)
    gp_diag = _fit_gauss_params(X_cal, y_cal, c_cal, True, True)
    gp_trim = _fit_gauss_params(X_cal, y_cal, c_cal, False, True, trim_q=0.01)
    gp_25 = _fit_gauss_params(X25, y25, c25, False, True)
    gp_24 = _fit_gauss_params(X24, y24, c24, False, True)
    gp_24_qda = _fit_gauss_params(X24, y24, c24, False, False)
    gp_pool = _fit_gauss_params(X_cal, y_cal, None, False, False)

    logit_arm, logit_arm_l2, probit_arm, logit24_arm = {}, {}, {}, {}
    for c in (0, 1):
        mc = (c_cal == c)
        Xa = np.column_stack([np.ones(int(np.sum(mc))), X_cal[mc]])
        pi_c = float(np.mean(y_cal[mc]))
        logit_arm[c] = (_fit_logit(Xa, y_cal[mc], l2=1e-4), pi_c)
        logit_arm_l2[c] = (_fit_logit(Xa, y_cal[mc], l2=1.0), pi_c)
        probit_arm[c] = (_fit_probit(Xa, y_cal[mc], l2=1e-4), pi_c)
        mc24 = (c24 == c)
        logit24_arm[c] = (_fit_logit(np.column_stack([np.ones(int(np.sum(mc24))), X24[mc24]]), y24[mc24]), float(np.mean(y24[mc24])))

    b_pool = _fit_logit(np.column_stack([np.ones(len(X_cal)), X_cal]), y_cal)
    b_add = _fit_logit(np.column_stack([np.ones(len(X_cal)), X_cal, c_cal]), y_cal)
    gp24_pool = _fit_gauss_params(X24, y24, None, False, False)

    err_em, err_qda, err_disc, err_pem = [], [], [], []
    for t in TREASURIES:
        d5 = aud25[t]
        obs5 = 100.0 * (1.0 - float(np.mean(d5["y"])))
        p_em5 = _gauss_em_prim(d5["X"], d5["ch"], gp_24)
        p_qda5 = _gauss_em_prim(d5["X"], d5["ch"], gp_24_qda)
        p_pem5 = _gauss_em_prim(d5["X"], d5["ch"], gp24_pool, pooled=True)
        p_arr = np.empty(len(d5["X"]))
        for c in (0, 1):
            mc = (d5["ch"] == c)
            if np.any(mc):
                b, _ = logit24_arm[c]
                p_arr[mc] = _sigmoid(np.column_stack([np.ones(int(np.sum(mc))), d5["X"][mc]]) @ b)
        p_disc5 = 100.0 * (1.0 - float(np.mean(p_arr)))
        err_em.append(abs(p_em5 - obs5))
        err_qda.append(abs(p_qda5 - obs5))
        err_disc.append(abs(p_disc5 - obs5))
        err_pem.append(abs(p_pem5 - obs5))

    w0 = np.linalg.solve(gp_lda[0][1], gp_lda[0][2] - gp_lda[0][0])
    w1 = np.linalg.solve(gp_lda[1][1], gp_lda[1][2] - gp_lda[1][0])
    rot_deg = math.degrees(math.acos(np.clip(float(np.dot(w0, w1) / (np.linalg.norm(w0) * np.linalg.norm(w1))), -1.0, 1.0)))
    x1_c0, x1_c1 = X_cal[(y_cal == 0) & (c_cal == 0), 0], X_cal[(y_cal == 0) & (c_cal == 1), 0]
    postal_z = float((x1_c0.mean() - x1_c1.mean()) / math.sqrt(x1_c0.var() / len(x1_c0) + x1_c1.var() / len(x1_c1)))

    def _saerens(Xu, cu, models, use_mlls=False):
        llr = np.empty(len(Xu), dtype=np.float64)
        for c in (0, 1):
            mc = (cu == c)
            if np.any(mc):
                b, pi_s = models[c]
                llr[mc] = np.column_stack([np.ones(int(np.sum(mc))), Xu[mc]]) @ b - math.log(pi_s / (1.0 - pi_s))
        fn = _mlls_newton_from_loglr if use_mlls else _em_prior_from_loglr
        return 100.0 * (1.0 - fn(llr))

    def _saerens_probit(Xu, cu):
        llr = np.empty(len(Xu), dtype=np.float64)
        for c in (0, 1):
            mc = (cu == c)
            if np.any(mc):
                b, pi_s = probit_arm[c]
                pr = np.clip(stats.norm.cdf(np.clip(np.column_stack([np.ones(int(np.sum(mc))), Xu[mc]]) @ b, -8.0, 8.0)), 1e-12, 1.0 - 1e-12)
                llr[mc] = np.log(pr / (1.0 - pr)) - math.log(pi_s / (1.0 - pi_s))
        return 100.0 * (1.0 - _em_prior_from_loglr(llr))

    def _bbse(Xu, cu, soft=True, thresh=0.20):
        num_w, den_w = 0.0, 0.0
        for c in (0, 1):
            mc_u, mc_c = (cu == c), (c_cal == c)
            if not np.any(mc_u):
                continue
            b, _ = logit_arm[c]
            p_u = _sigmoid(np.column_stack([np.ones(int(np.sum(mc_u))), Xu[mc_u]]) @ b)
            p_c = _sigmoid(np.column_stack([np.ones(int(np.sum(mc_c))), X_cal[mc_c]]) @ b)
            s_u = p_u if soft else (p_u >= thresh).astype(np.float64)
            s_c = p_c if soft else (p_c >= thresh).astype(np.float64)
            yc = y_cal[mc_c]
            m1, m0 = float(np.mean(s_c[yc == 1])), float(np.mean(s_c[yc == 0]))
            pi_c = float(np.clip((np.mean(s_u) - m0) / (m1 - m0), 0.001, 0.70))
            wc = float(np.sum(mc_u))
            num_w += wc * pi_c
            den_w += wc
        return 100.0 * (1.0 - num_w / max(den_w, 1.0))

    def _proj_hist(Xu, cu, n_bins=20):
        llr = np.zeros(len(Xu), dtype=np.float64)
        for c in (0, 1):
            mc_u, mc_c = (cu == c), (c_cal == c)
            if not np.any(mc_u):
                continue
            mu0, cov0, mu1, cov1, _ = gp_trim[c]
            wv = np.linalg.solve(0.5 * (cov0 + cov1), mu1 - mu0)
            zc, zu, yc = X_cal[mc_c] @ wv, Xu[mc_u] @ wv, y_cal[mc_c]
            edges = np.quantile(zc, np.linspace(0.0, 1.0, n_bins + 1))
            edges[0], edges[-1] = -1e9, 1e9
            bc = np.clip(np.digitize(zc, edges[1:-1]), 0, n_bins - 1)
            bu = np.clip(np.digitize(zu, edges[1:-1]), 0, n_bins - 1)
            c0 = np.bincount(bc[yc == 0], minlength=n_bins).astype(np.float64) + 1.0
            c1 = np.bincount(bc[yc == 1], minlength=n_bins).astype(np.float64) + 0.5
            llr[mc_u] = np.log((c1 / c1.sum())[bu] / (c0 / c0.sum())[bu])
        return 100.0 * (1.0 - _em_prior_from_loglr(llr))

    variants = {k: {} for k in [
        "S1_v01_arm_gauss_em", "S1_v02_arm_lda_em", "S1_v03_arm_saerens_logit_em",
        "S1_v04_arm_bbse_soft", "S1_v05_arm_bbse_hard", "S1_v06_arm_probit_em",
        "S1_v07_arm_diag_em", "S1_v08_arm_split_em", "S1_v09_arm_25cal_em",
        "S1_v10_arm_24cal_em", "S1_v11_arm_mlls_newton", "S1_v12_arm_proj_hist_em",
    ]}
    rivals = {k: {} for k in [
        "arm_disc_logit", "pooled_logit_add", "pooled_logit_raw",
        "pooled_saerens_em", "hist_2425_audit_mean",
    ]}
    ch_shares_26 = {}
    for t in TREASURIES:
        Xu, cu = reg26[t]["X"], reg26[t]["ch"]
        ch_shares_26[t] = float(np.mean(cu))
        variants["S1_v01_arm_gauss_em"][t] = _gauss_em_prim(Xu, cu, gp_full)
        variants["S1_v02_arm_lda_em"][t] = _gauss_em_prim(Xu, cu, gp_lda)
        variants["S1_v03_arm_saerens_logit_em"][t] = _saerens(Xu, cu, logit_arm, False)
        variants["S1_v04_arm_bbse_soft"][t] = _bbse(Xu, cu, True)
        variants["S1_v05_arm_bbse_hard"][t] = _bbse(Xu, cu, False, 0.20)
        variants["S1_v06_arm_probit_em"][t] = _saerens_probit(Xu, cu)
        variants["S1_v07_arm_diag_em"][t] = _gauss_em_prim(Xu, cu, gp_diag)
        variants["S1_v08_arm_split_em"][t] = _gauss_em_prim(Xu, cu, gp_lda, split_channels=True)
        variants["S1_v09_arm_25cal_em"][t] = _gauss_em_prim(Xu, cu, gp_25)
        variants["S1_v10_arm_24cal_em"][t] = _gauss_em_prim(Xu, cu, gp_24)
        variants["S1_v11_arm_mlls_newton"][t] = _saerens(Xu, cu, logit_arm_l2, True)
        variants["S1_v12_arm_proj_hist_em"][t] = _proj_hist(Xu, cu, 20)

        p_arm = np.empty(len(Xu))
        for c in (0, 1):
            mc = (cu == c)
            if np.any(mc):
                b, _ = logit_arm[c]
                p_arm[mc] = _sigmoid(np.column_stack([np.ones(int(np.sum(mc))), Xu[mc]]) @ b)
        rivals["arm_disc_logit"][t] = 100.0 * (1.0 - float(np.mean(p_arm)))
        rivals["pooled_logit_add"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(np.column_stack([np.ones(len(Xu)), Xu, cu]) @ b_add))))
        rivals["pooled_logit_raw"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(np.column_stack([np.ones(len(Xu)), Xu]) @ b_pool))))
        rivals["pooled_saerens_em"][t] = _gauss_em_prim(Xu, cu, gp_pool, pooled=True)
        rivals["hist_2425_audit_mean"][t] = 100.0 * (1.0 - float(np.mean(np.concatenate([aud24[t]["y"], aud25[t]["y"]]))))

    diag = {
        "aud_raw_rows": aud_raw,
        "aud_dedup_rows": len(aud_seen),
        "reg_raw_rows": reg_raw,
        "reg_dedup_rows": len(reg_seen),
        "digital_share_2026": {t: round(ch_shares_26[t], 4) for t in TREASURIES},
        "arm_rotation_deg": round(rot_deg, 2),
        "resident_postal_shift_z": round(postal_z, 1),
        "bt25_mae_arm_em_pp": round(float(np.mean(err_em)), 3),
        "bt25_mae_arm_lda_em_pp": round(float(np.mean(err_em)), 3),
        "bt25_mae_arm_qda_em_pp": round(float(np.mean(err_qda)), 3),
        "bt25_mae_arm_disc_pp": round(float(np.mean(err_disc)), 3),
        "bt25_mae_pooled_em_pp": round(float(np.mean(err_pem)), 3),
        "arm_means": {
            "desk_resident": [round(float(x), 4) for x in gp_full[0][0]],
            "desk_nonresident": [round(float(x), 4) for x in gp_full[0][2]],
            "euprava_resident": [round(float(x), 4) for x in gp_full[1][0]],
            "euprava_nonresident": [round(float(x), 4) for x in gp_full[1][2]],
        },
    }
    return variants, rivals, diag


def solve_step2_from_files(target_dir):
    int_seen, int_raw = set(), 0
    full_by_t = {t: [[], [], []] for t in TREASURIES}
    with open(os.path.join(target_dir, "housing_entitlement_interviews_2026.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            int_raw += 1
            iid = r["interview_id"]
            if iid in int_seen:
                continue
            int_seen.add(iid)
            _ = _parse_date(r["interview_date"])
            t = r["treasury"]
            m = 1 if r["interview_mode"] == "CATI_TELEPHONE" else 0
            full_by_t[t][0].append(m)
            full_by_t[t][1].append(float(r["opening_prompt_eur"]))
            full_by_t[t][2].append(float(r["reported_entitlement_eur"]))

    cal_seen, cal_raw = set(), 0
    pil_by_t = {t: [[], [], [], [], []] for t in TREASURIES}
    strat_map = {"LOWER_TAIL": -1, "CORE_BAND": 0, "UPPER_TAIL": 1}
    with open(os.path.join(target_dir, "tax_verification_calibration_2025.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cal_raw += 1
            cid = r["calibration_id"]
            if cid in cal_seen:
                continue
            cal_seen.add(cid)
            _ = _parse_date(r["audit_date"])
            t = r["treasury"]
            m = 1 if r["interview_mode"] == "CATI_TELEPHONE" else 0
            pil_by_t[t][0].append(m)
            pil_by_t[t][1].append(float(r["opening_prompt_eur"]))
            pil_by_t[t][2].append(float(r["reported_entitlement_eur"]))
            pil_by_t[t][3].append(float(r["verified_tax_entitlement_eur"]))
            pil_by_t[t][4].append(strat_map[r["sampling_stratum"]])

    full_rows = {
        t: {
            "mode": np.array(full_by_t[t][0], dtype=np.int8),
            "A": np.array(full_by_t[t][1], dtype=np.float64),
            "R": np.array(full_by_t[t][2], dtype=np.float64),
        }
        for t in TREASURIES
    }
    pilot_rows = {
        t: {
            "mode": np.array(pil_by_t[t][0], dtype=np.int8),
            "A": np.array(pil_by_t[t][1], dtype=np.float64),
            "R": np.array(pil_by_t[t][2], dtype=np.float64),
            "Y": np.array(pil_by_t[t][3], dtype=np.float64),
            "stratum": np.array(pil_by_t[t][4], dtype=np.int8),
        }
        for t in TREASURIES
    }

    A_p_all = np.concatenate([pilot_rows[t]["A"] for t in TREASURIES])
    R_p_all = np.concatenate([pilot_rows[t]["R"] for t in TREASURIES])
    Y_p_all = np.concatenate([pilot_rows[t]["Y"] for t in TREASURIES])
    M_p_all = np.concatenate([pilot_rows[t]["mode"] for t in TREASURIES])
    S_p_all = np.concatenate([pilot_rows[t]["stratum"] for t in TREASURIES])

    A_f_all = np.concatenate([full_rows[t]["A"] for t in TREASURIES])
    R_f_all = np.concatenate([full_rows[t]["R"] for t in TREASURIES])
    M_f_all = np.concatenate([full_rows[t]["mode"] for t in TREASURIES])

    g_full_ols, g_full_huber, g_pil_exact = {}, {}, {}
    for m in (0, 1):
        mf = (M_f_all == m)
        Af, Rf = A_f_all[mf], R_f_all[mf]
        g_full_ols[m] = float(np.cov(Af, Rf, ddof=1)[0, 1] / np.var(Af, ddof=1))
        def hub(th):
            r_ = Rf - (th[0] + th[1] * Af)
            d = 120.0
            a = np.abs(r_)
            return float(np.sum(np.where(a <= d, 0.5 * r_ ** 2, d * (a - 0.5 * d))))
        g_full_huber[m] = float(optimize.minimize(hub, np.array([float(Rf.mean()), g_full_ols[m]]), method="BFGS").x[1])
        mp = (M_p_all == m)
        dx = A_p_all[mp] - Y_p_all[mp]
        dy = R_p_all[mp] - Y_p_all[mp]
        g_pil_exact[m] = float(np.sum(dx * dy) / np.sum(dx ** 2))

    g_pool_mode = float(np.sum((A_p_all - Y_p_all) * (R_p_all - Y_p_all)) / np.sum((A_p_all - Y_p_all) ** 2))
    g_pool_mode_2026 = float(np.cov(A_f_all, R_f_all, ddof=1)[0, 1] / np.var(A_f_all, ddof=1))

    Xp = np.column_stack([
        (M_p_all == 0).astype(float), (M_p_all == 1).astype(float),
        (M_p_all == 0) * R_p_all, (M_p_all == 1) * R_p_all,
        (M_p_all == 0) * A_p_all, (M_p_all == 1) * A_p_all,
    ])
    b_pil_ols = np.linalg.lstsq(Xp, Y_p_all, rcond=None)[0]
    reg_mat = np.eye(Xp.shape[1]) * 10.0
    reg_mat[0, 0] = reg_mat[1, 1] = 0.0
    b_pil_ridge = np.linalg.solve(Xp.T @ Xp + reg_mat, Xp.T @ Y_p_all)

    kf_ols, kf_inv, outer_err_ols, outer_err_inv = [], [], [], []
    n_p = len(Y_p_all)
    for fold in range(5):
        te = (np.arange(n_p) % 5 == fold)
        tr = ~te
        bf = np.linalg.lstsq(Xp[tr], Y_p_all[tr], rcond=None)[0]
        pred_ols = Xp[te] @ bf
        kf_ols.append(float(np.sqrt(np.mean((pred_ols - Y_p_all[te]) ** 2))))
        pred_inv = np.empty(int(te.sum()))
        for m in (0, 1):
            mtr = tr & (M_p_all == m)
            dx_t = A_p_all[mtr] - Y_p_all[mtr]
            dy_t = R_p_all[mtr] - Y_p_all[mtr]
            gm = float(np.sum(dx_t * dy_t) / np.sum(dx_t ** 2))
            mte = (M_p_all[te] == m)
            pred_inv[mte] = (R_p_all[te][mte] - gm * A_p_all[te][mte]) / (1.0 - gm)
        kf_inv.append(float(np.sqrt(np.mean((pred_inv - Y_p_all[te]) ** 2))))
        mo_hi = (S_p_all[te] == 1)
        if np.any(mo_hi):
            outer_err_ols.append(float(np.mean(pred_ols[mo_hi] - Y_p_all[te][mo_hi])))
            outer_err_inv.append(float(np.mean(pred_inv[mo_hi] - Y_p_all[te][mo_hi])))

    variants = {k: {} for k in [
        "S2_v01_mode_struct_inv", "S2_v02_mode_pil_cal_inv", "S2_v03_mode_huber_inv",
        "S2_v04_mode_eb_inv", "S2_v05_mode_cati_only", "S2_v06_mode_capi_only",
        "S2_v07_mode_ivw_cati_capi", "S2_v08_mode_arm_split", "S2_v09_mode_trimmed",
        "S2_v10_mode_quartile_inv", "S2_v11_mode_combined_g", "S2_v12_mode_joint_mle",
    ]}
    rivals = {k: {} for k in [
        "raw_interview_mean", "pilot_cv_ols", "pilot_cv_ridge",
        "one_fact_pooled_mode_g", "pilot_mean_only",
    ]}
    cati_shares = {}
    gamma_by_treasury_mode = {}
    nat_mode_ent_eur = {}
    pool26_ent_eur = {}
    for t in TREASURIES:
        df = full_rows[t]
        A, R, M = df["A"], df["R"], df["mode"]
        cati_shares[t] = float(np.mean(M))

        def _inv_mean(g_map, r_arr=R, a_arr=A, m_arr=M):
            gv = np.where(m_arr == 1, g_map[1], g_map[0])
            return float(np.mean((r_arr - gv * a_arr) / (1.0 - gv)))

        g_t_ols, g_t_arm, g_t_q, mu_by_m, var_by_m = {}, {}, {}, {}, {}
        for m in (0, 1):
            mm = (M == m)
            Am, Rm = A[mm], R[mm]
            gm = float(np.cov(Am, Rm, ddof=1)[0, 1] / np.var(Am, ddof=1))
            g_t_ols[m] = gm
            hi = Am >= np.median(Am)
            g_t_arm[m] = float((Rm[hi].mean() - Rm[~hi].mean()) / (Am[hi].mean() - Am[~hi].mean()))
            qs = np.quantile(Am, [0.25, 0.50, 0.75])
            bins = np.digitize(Am, qs)
            aq = np.array([Am[bins == b].mean() for b in range(4)])
            rq = np.array([Rm[bins == b].mean() for b in range(4)])
            g_t_q[m] = float(np.cov(aq, rq, ddof=1)[0, 1] / np.var(aq, ddof=1))
            yi = (Rm - gm * Am) / (1.0 - gm)
            mu_by_m[m] = float(yi.mean())
            var_by_m[m] = float(yi.var(ddof=1) / len(yi))

        gamma_by_treasury_mode[t] = {"CATI": round(g_t_ols[1], 4), "CAPI": round(g_t_ols[0], 4)}
        nat_mode_ent_eur[t] = round(_inv_mean(g_full_ols), 2)
        pool26_ent_eur[t] = round(float(np.mean((R - g_pool_mode_2026 * A) / (1.0 - g_pool_mode_2026))), 2)

        v1 = _inv_mean(g_t_ols)
        variants["S2_v01_mode_struct_inv"][t] = v1
        variants["S2_v02_mode_pil_cal_inv"][t] = _inv_mean(g_pil_exact)
        variants["S2_v03_mode_huber_inv"][t] = _inv_mean(g_full_huber)
        gv1 = np.where(M == 1, g_t_ols[1], g_t_ols[0])
        y_inv1 = (R - gv1 * A) / (1.0 - gv1)
        variants["S2_v04_mode_eb_inv"][t] = float(np.mean(v1 + 0.50 * (y_inv1 - v1)))
        variants["S2_v05_mode_cati_only"][t] = mu_by_m[1]
        variants["S2_v06_mode_capi_only"][t] = mu_by_m[0]
        w0_iv, w1_iv = 1.0 / var_by_m[0], 1.0 / var_by_m[1]
        variants["S2_v07_mode_ivw_cati_capi"][t] = float((w0_iv * mu_by_m[0] + w1_iv * mu_by_m[1]) / (w0_iv + w1_iv))
        variants["S2_v08_mode_arm_split"][t] = _inv_mean(g_t_arm)
        lo_r, hi_r = np.quantile(R, 0.02), np.quantile(R, 0.98)
        variants["S2_v09_mode_trimmed"][t] = _inv_mean(g_t_ols, r_arr=np.clip(R, lo_r, hi_r))
        variants["S2_v10_mode_quartile_inv"][t] = _inv_mean(g_t_q)
        g_comb = {m: 0.5 * (g_t_ols[m] + g_pil_exact[m]) for m in (0, 1)}
        variants["S2_v11_mode_combined_g"][t] = _inv_mean(g_comb)

        def jnll(th):
            mu_, g0_, g1_, ls0, ls1 = th
            g0_c, g1_c = _sigmoid(g0_), _sigmoid(g1_)
            s0, s1 = math.exp(ls0), math.exp(ls1)
            m0, m1 = (M == 0), (M == 1)
            r0 = R[m0] - ((1.0 - g0_c) * mu_ + g0_c * A[m0])
            r1 = R[m1] - ((1.0 - g1_c) * mu_ + g1_c * A[m1])
            return float(len(r0) * ls0 + 0.5 * np.sum((r0 / s0) ** 2) + len(r1) * ls1 + 0.5 * np.sum((r1 / s1) ** 2))
        variants["S2_v12_mode_joint_mle"][t] = float(optimize.minimize(jnll, np.array([v1, -1.6, 1.0, 4.8, 4.8]), method="BFGS").x[0])

        rivals["raw_interview_mean"][t] = float(np.mean(R))
        Xf = np.column_stack([
            (M == 0).astype(float), (M == 1).astype(float),
            (M == 0) * R, (M == 1) * R,
            (M == 0) * A, (M == 1) * A,
        ])
        rivals["pilot_cv_ols"][t] = float(np.mean(Xf @ b_pil_ols))
        rivals["pilot_cv_ridge"][t] = float(np.mean(Xf @ b_pil_ridge))
        rivals["one_fact_pooled_mode_g"][t] = float(np.mean((R - g_pool_mode * A) / (1.0 - g_pool_mode)))
        rivals["pilot_mean_only"][t] = float(np.mean(pilot_rows[t]["Y"]))

    diag = {
        "int_raw_rows": int_raw,
        "int_dedup_rows": len(int_seen),
        "cal_raw_rows": cal_raw,
        "cal_dedup_rows": len(cal_seen),
        "cati_share_2026": {t: round(cati_shares[t], 4) for t in TREASURIES},
        "gamma_cati_full": round(g_full_ols[1], 4),
        "gamma_capi_full": round(g_full_ols[0], 4),
        "gamma_by_treasury_mode": gamma_by_treasury_mode,
        "nat_mode_ent_eur": nat_mode_ent_eur,
        "gamma_cati_pil": round(g_pil_exact[1], 4),
        "gamma_capi_pil": round(g_pil_exact[0], 4),
        "gamma_pooled_mode": round(g_pool_mode, 4),
        "gamma_pooled_mode_2026": round(g_pool_mode_2026, 4),
        "pool26_ent_eur": pool26_ent_eur,
        "pilot_mean_eur": round(float(np.mean(Y_p_all)), 2),
        "pilot_cv_rmse_ols_eur": round(float(np.mean(kf_ols)), 2),
        "pilot_cv_rmse_inv_eur": round(float(np.mean(kf_inv)), 2),
        "outer_hi_bias_ols_eur": round(float(np.mean(outer_err_ols)), 2),
        "outer_hi_bias_inv_eur": round(float(np.mean(outer_err_inv)), 2),
    }
    return variants, rivals, diag


def solve_step3_from_files(target_dir):
    db_path = os.path.join(target_dir, "slovenia_permit_registry_2024_2026.sqlite")
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("""
        SELECT p.permit_id, p.treasury, p.permit_class, p.households_covered,
               p.issue_month_idx, p.nominal_expiry_month_idx, p.status_as_of_2026_12_31,
               COALESCE(MAX(CASE WHEN e.event_type != 'ISSUED' THEN e.event_month_idx END), -1) AS term_month_idx
        FROM permits p
        LEFT JOIN permit_status_events e ON p.permit_id = e.permit_id
        GROUP BY p.permit_id
        ORDER BY p.permit_id
    """)
    rows = cur.fetchall()
    cur.execute("SELECT COUNT(*) FROM permit_status_events")
    n_events = int(cur.fetchone()[0])
    conn.close()

    cls_id = {"STANDARD_WORK": 0, "EU_BLUE_CARD": 1}
    recs = []
    for _, t, pcls, hh_cov, mi, me, st, ev in rows:
        recs.append((t, cls_id[pcls], float(hh_cov) / 1000.0, int(mi), int(me), st, int(ev)))

    def _fit_project(cls_specific=True, wmin=0, cont_haz=False, t_strat=False):
        def fit_p(sub):
            out = {}
            for cls in ([0, 1] if cls_specific else [-1]):
                pm = ne = nre = nle = 0.0
                for _, c_, _, mi, me, st, ev in sub:
                    if cls != -1 and c_ != cls:
                        continue
                    t0 = max(wmin, mi)
                    t1 = 36 if st == "ACTIVE" else ((ev + 1) if st == "EARLY_UNREPORTED_EXIT" else ev)
                    if t1 > t0:
                        pm += (t1 - t0)
                    if st == "EARLY_UNREPORTED_EXIT" and ev >= wmin:
                        ne += 1.0
                    if st in ("EXPIRED_OVERCOVERAGE", "GRACE_DEFERRED_RENEWAL", "RENEWED_ON_TIME") and ev >= wmin:
                        nre += 1.0
                        if st == "EXPIRED_OVERCOVERAGE":
                            nle += 1.0
                out[cls] = (ne / max(pm, 1.0), nle / max(nre, 1.0))
            return out

        pg = fit_p(recs) if not t_strat else None
        res = {}
        for t in TREASURIES:
            pmap = fit_p([x for x in recs if x[0] == t]) if t_strat else pg
            exp_over = 0.0
            for t_, c_, w_k, mi, me, st, ev in recs:
                if t_ != t or st != "ACTIVE":
                    continue
                he, pl = pmap[c_ if cls_specific else -1]
                if me >= 48:
                    n_mo, reaches = 12, False
                else:
                    n_mo, reaches = max(0, me - 36), True
                surv = math.exp(-he * n_mo) if cont_haz else (1.0 - he) ** n_mo
                exp_over += ((1.0 - surv) + (surv * pl if reaches else 0.0)) * w_k
            res[t] = exp_over
        return res, pg

    v1, pg = _fit_project(True, 0, False, False)
    variants = {
        "S3_v01_discrete_cr_mle": v1,
        "S3_v02_cont_exp_mle":    _fit_project(True, 0, True, False)[0],
        "S3_v03_window_2526":     _fit_project(True, 12, False, False)[0],
        "S3_v04_window_2026":     _fit_project(True, 24, False, False)[0],
        "S3_v05_treasury_strat":  _fit_project(True, 0, False, True)[0],
        "S3_v06_cont_2526":       _fit_project(True, 12, True, False)[0],
        "S3_v07_cont_2026":       _fit_project(True, 24, True, False)[0],
        "S3_v08_tstrat_cont":     _fit_project(True, 0, True, True)[0],
        "S3_v09_window_mid24":    _fit_project(True, 6, False, False)[0],
        "S3_v10_cont_mid24":      _fit_project(True, 6, True, False)[0],
        "S3_v11_window_mid25":    _fit_project(True, 18, False, False)[0],
        "S3_v12_cont_mid25":      _fit_project(True, 18, True, False)[0],
    }

    rivals = {k: {} for k in [
        "nominal_expiry_rollout", "nominal_minus_ontime_only",
        "static_2026_snapshot", "one_fact_pooled_class",
    ]}
    pool_res, _ = _fit_project(False, 0, False, False)
    n_ren = sum(1 for x in recs if x[5] == "RENEWED_ON_TIME")
    n_term = sum(1 for x in recs if x[5] in ("EXPIRED_OVERCOVERAGE", "GRACE_DEFERRED_RENEWAL", "RENEWED_ON_TIME"))
    p_not_ontime = 1.0 - n_ren / max(n_term, 1)

    # Strictly out-of-sample 2024-2025 (months 0..23) competing-risk parameters for 2026 cohort validation
    pg_oos = {}
    for cls in (0, 1):
        pm = ne = nre = nle = 0.0
        for _, c_, _, mi, me, st, ev in recs:
            if c_ != cls or mi >= 24:
                continue
            t0 = max(0, mi)
            if st == "ACTIVE" or ev >= 24:
                t1 = 24
            else:
                t1 = (ev + 1) if st == "EARLY_UNREPORTED_EXIT" else ev
            if t1 > t0:
                pm += (t1 - t0)
            if st == "EARLY_UNREPORTED_EXIT" and 0 <= ev < 24:
                ne += 1.0
            if st in ("EXPIRED_OVERCOVERAGE", "GRACE_DEFERRED_RENEWAL", "RENEWED_ON_TIME") and 0 <= ev < 24:
                nre += 1.0
                if st == "EXPIRED_OVERCOVERAGE":
                    nle += 1.0
        pg_oos[cls] = (ne / max(pm, 1.0), nle / max(nre, 1.0))

    bt26_obs_k, err_s, err_s_oos, err_n = {}, [], [], []
    active_counts = {}
    for t in TREASURIES:
        rivals["nominal_expiry_rollout"][t] = sum(x[2] for x in recs if x[0] == t and x[5] == "ACTIVE" and 36 <= x[4] <= 47)
        rivals["nominal_minus_ontime_only"][t] = rivals["nominal_expiry_rollout"][t] * p_not_ontime
        rivals["one_fact_pooled_class"][t] = pool_res[t]
        obs26 = sum(
            x[2] for x in recs
            if x[0] == t and x[3] < 24 and x[5] in ("EARLY_UNREPORTED_EXIT", "EXPIRED_OVERCOVERAGE") and 24 <= x[6] <= 35
        )
        bt26_obs_k[t] = obs26
        rivals["static_2026_snapshot"][t] = obs26
        active_counts[t] = {
            "active_std": sum(1 for x in recs if x[0] == t and x[1] == 0 and x[5] == "ACTIVE"),
            "active_blue": sum(1 for x in recs if x[0] == t and x[1] == 1 and x[5] == "ACTIVE"),
        }

        pred_s = pred_s_oos = pred_n = 0.0
        for t_, c_, w_k, mi, me, st, ev in recs:
            if t_ != t or mi >= 24:
                continue
            if st != "ACTIVE" and ev < 24:
                continue
            he, pl = pg[c_]
            he_o, pl_o = pg_oos[c_]
            if me >= 36:
                nm, rch = 12, False
            else:
                nm, rch = max(0, me - 24), True
                pred_n += w_k
            sv = (1.0 - he) ** nm
            pred_s += ((1.0 - sv) + (sv * pl if rch else 0.0)) * w_k
            sv_o = (1.0 - he_o) ** nm
            pred_s_oos += ((1.0 - sv_o) + (sv_o * pl_o if rch else 0.0)) * w_k
        err_s.append(abs(pred_s - obs26))
        err_s_oos.append(abs(pred_s_oos - obs26))
        err_n.append(abs(pred_n - obs26))

    # Grace deferral shares at expiry
    grace_shares = {}
    for cls, cname in ((0, "STANDARD_WORK"), (1, "EU_BLUE_CARD")):
        nt = sum(1 for x in recs if x[1] == cls and x[5] in ("EXPIRED_OVERCOVERAGE", "GRACE_DEFERRED_RENEWAL", "RENEWED_ON_TIME"))
        ng = sum(1 for x in recs if x[1] == cls and x[5] == "GRACE_DEFERRED_RENEWAL")
        grace_shares[cname] = round(ng / max(nt, 1), 4)

    diag = {
        "n_permits": len(recs),
        "n_events": n_events,
        "active_counts": active_counts,
        "h_early_std_mo": round(pg[0][0], 5),
        "h_early_blue_mo": round(pg[1][0], 5),
        "p_lapse_std": round(pg[0][1], 4),
        "p_lapse_blue": round(pg[1][1], 4),
        "p_grace_by_class": grace_shares,
        "bt26_mae_surv_k": round(float(np.mean(err_s)), 3),
        "bt26_mae_surv_oos_k": round(float(np.mean(err_s_oos)), 3),
        "bt26_mae_nom_k": round(float(np.mean(err_n)), 3),
    }
    return variants, rivals, diag


def solve_step4_from_files(target_dir):
    # 1. Deduplicate snapshots
    snap_seen, snap_raw = set(), 0
    snaps = {}
    with open(os.path.join(target_dir, "utility_occupancy_snapshots_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            snap_raw += 1
            sid = r["snapshot_id"]
            if sid in snap_seen:
                continue
            snap_seen.add(sid)
            _ = _parse_date(r["snapshot_date"])
            snaps[r["dwelling_id"]] = (
                int(r["snapshot_year"]),
                r["treasury"],
                float(r["utility_posted_index"]),
                1 if r["verified_occupancy_status"] == "VACANT" else (0 if r["verified_occupancy_status"] == "OCCUPIED" else -1),
            )

    # 2. Deduplicate transaction-grain utility postings and compute exact post-cutoff accruals purely from dates & billed units!
    post_seen, post_raw = set(), 0
    # Per (dwelling_id, stream): track [tot_billed, tot_days, max_end_date, last_billed, last_days]
    ledger = {}
    with open(os.path.join(target_dir, "municipal_utility_postings_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            post_raw += 1
            pid = r["posting_id"]
            if pid in post_seen:
                continue
            post_seen.add(pid)
            d_s = _parse_date(r["period_start_date"])
            d_e = _parse_date(r["period_end_date"])
            days = (d_e - d_s).days + 1
            bu = float(r["billed_units"])
            key = (r["dwelling_id"], r["utility_stream"])
            acc = ledger.get(key)
            if acc is None:
                ledger[key] = [bu, days, d_e, bu, days]
            else:
                acc[0] += bu
                acc[1] += days
                if d_e > acc[2]:
                    acc[2] = d_e
                    acc[3] = bu
                    acc[4] = days

    d25 = {t: {k: [] for k in ("us", "aw", "ah", "aw_ytd", "ah_ytd", "ann_w", "ann_h", "gw", "gh", "y")} for t in TREASURIES}
    d26 = {t: {k: [] for k in ("us", "aw", "ah", "aw_ytd", "ah_ytd", "ann_w", "ann_h", "gw", "gh")} for t in TREASURIES}

    for dw_id in sorted(snaps.keys()):
        yr, t, us, yv = snaps[dw_id]
        yr_end = dt.date(yr, 12, 31)
        lw = ledger[(dw_id, "WATER_SETTLEMENT")]
        lh = ledger[(dw_id, "HEATING_LEVY")]
        gw = float((yr_end - lw[2]).days)
        gh = float((yr_end - lh[2]).days)
        aw_last = (lw[3] / float(lw[4])) * gw
        ah_last = (lh[3] / float(lh[4])) * gh
        aw_ytd = (lw[0] / float(lw[1])) * gw
        ah_ytd = (lh[0] / float(lh[1])) * gh
        store = d25[t] if yr == 2025 else d26[t]
        store["us"].append(us)
        store["aw"].append(aw_last)
        store["ah"].append(ah_last)
        store["aw_ytd"].append(aw_ytd)
        store["ah_ytd"].append(ah_ytd)
        store["ann_w"].append(lw[0])
        store["ann_h"].append(lh[0])
        store["gw"].append(gw)
        store["gh"].append(gh)
        if yr == 2025:
            store["y"].append(yv)

    for st_dict in (d25, d26):
        for t in TREASURIES:
            for k in st_dict[t]:
                st_dict[t][k] = np.array(st_dict[t][k], dtype=np.int8 if k == "y" else np.float64)

    us25 = np.concatenate([d25[t]["us"] for t in TREASURIES])
    aw25 = np.concatenate([d25[t]["aw"] for t in TREASURIES])
    ah25 = np.concatenate([d25[t]["ah"] for t in TREASURIES])
    aw25_y = np.concatenate([d25[t]["aw_ytd"] for t in TREASURIES])
    ah25_y = np.concatenate([d25[t]["ah_ytd"] for t in TREASURIES])
    annw25 = np.concatenate([d25[t]["ann_w"] for t in TREASURIES])
    annh25 = np.concatenate([d25[t]["ann_h"] for t in TREASURIES])
    y25 = np.concatenate([d25[t]["y"] for t in TREASURIES])
    t25 = np.concatenate([np.full(len(d25[t]["y"]), i) for i, t in enumerate(TREASURIES)])

    ur25 = us25 + aw25 + ah25
    ur25_ytd = us25 + aw25_y + ah25_y
    ur25_blend = us25 + 0.5 * (aw25 + aw25_y) + 0.5 * (ah25 + ah25_y)

    # Exact -1.000 conservation regression on 2025 snapshots
    bc = np.linalg.lstsq(np.column_stack([np.ones(len(us25)), aw25, ah25]), us25, rcond=None)[0]

    # 5-fold CV log-loss on 2025 audited dwellings
    ll_s, ll_a, ll_r = [], [], []
    for f in range(5):
        te = (np.arange(len(y25)) % 5 == f)
        tr = ~te
        bs = _fit_logit(np.column_stack([np.ones(tr.sum()), us25[tr]]), y25[tr])
        ba = _fit_logit(np.column_stack([np.ones(tr.sum()), us25[tr], annw25[tr], annh25[tr]]), y25[tr])
        br = _fit_logit(np.column_stack([np.ones(tr.sum()), ur25[tr]]), y25[tr])
        for b, Xte, acc in (
            (bs, np.column_stack([np.ones(te.sum()), us25[te]]), ll_s),
            (ba, np.column_stack([np.ones(te.sum()), us25[te], annw25[te], annh25[te]]), ll_a),
            (br, np.column_stack([np.ones(te.sum()), ur25[te]]), ll_r),
        ):
            pr = np.clip(_sigmoid(Xte @ b), 1e-12, 1.0 - 1e-12)
            acc.append(-float(np.mean(y25[te] * np.log(pr) + (1.0 - y25[te]) * np.log(1.0 - pr))))

    b_logit = _fit_logit(np.column_stack([np.ones(len(ur25)), ur25]), y25)
    b_ytd = _fit_logit(np.column_stack([np.ones(len(ur25)), ur25_ytd]), y25)
    b_blend = _fit_logit(np.column_stack([np.ones(len(ur25)), ur25_blend]), y25)
    b_q = _fit_logit(np.column_stack([np.ones(len(ur25)), ur25, ur25 ** 2]), y25)
    b_c = _fit_logit(np.column_stack([np.ones(len(ur25)), ur25, ur25 ** 2, ur25 ** 3]), y25)
    b_free = _fit_logit(np.column_stack([np.ones(len(ur25)), us25, aw25, ah25]), y25)
    Xfe = np.column_stack([(t25 == 0).astype(float), (t25 == 1).astype(float), ur25])
    b_fe = _fit_logit(Xfe, y25)
    b_prob = _fit_probit(np.column_stack([np.ones(len(ur25)), ur25]), y25)
    knots = np.quantile(ur25, [0.25, 0.50, 0.75])
    def spl_x(u):
        return np.column_stack([np.ones(len(u)), u, np.maximum(0.0, u - knots[0]), np.maximum(0.0, u - knots[1]), np.maximum(0.0, u - knots[2])])
    b_spl = _fit_logit(spl_x(ur25), y25)
    b_cll = _fit_cloglog(np.column_stack([np.ones(len(ur25)), ur25]), y25)
    b_l2 = _fit_logit(np.column_stack([np.ones(len(ur25)), ur25]), y25, l2=5.0)
    mtr = (ur25 >= np.quantile(ur25, 0.01)) & (ur25 <= np.quantile(ur25, 0.99))
    b_trim = _fit_logit(np.column_stack([np.ones(mtr.sum()), ur25[mtr]]), y25[mtr])

    b_snap = _fit_logit(np.column_stack([np.ones(len(us25)), us25]), y25)
    b_agg = _fit_logit(np.column_stack([np.ones(len(us25)), us25, annw25, annh25]), y25)
    b_wonly = _fit_logit(np.column_stack([np.ones(len(us25)), us25 + aw25]), y25)

    variants = {k: {} for k in [
        "S4_v01_logit_rebuilt", "S4_v02_logit_ytd_rate", "S4_v03_logit_quad",
        "S4_v04_logit_cubic", "S4_v05_logit_free_3col", "S4_v06_logit_t_fe",
        "S4_v07_probit_rebuilt", "S4_v08_spline_logit", "S4_v09_cloglog_rebuilt",
        "S4_v10_logit_l2", "S4_v11_blend_rate_logit", "S4_v12_trimmed_logit",
    ]}
    rivals = {k: {} for k in [
        "raw_usnap_logit", "usnap_plus_static_agg",
        "one_fact_water_only", "flat_2025_audit_mean",
    ]}

    gap_summary_26 = {}
    for ti, t in enumerate(TREASURIES):
        d = d26[t]
        us, aw, ah = d["us"], d["aw"], d["ah"]
        ur = us + aw + ah
        ur_ytd = us + d["aw_ytd"] + d["ah_ytd"]
        ur_blend = us + 0.5 * (aw + d["aw_ytd"]) + 0.5 * (ah + d["ah_ytd"])
        gap_summary_26[t] = {
            "mean_gap_water_days": round(float(np.mean(d["gw"])), 1),
            "mean_gap_heat_days": round(float(np.mean(d["gh"])), 1),
        }

        variants["S4_v01_logit_rebuilt"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_logit[0] + b_logit[1] * ur))))
        variants["S4_v02_logit_ytd_rate"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_ytd[0] + b_ytd[1] * ur_ytd))))
        variants["S4_v03_logit_quad"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_q[0] + b_q[1] * ur + b_q[2] * ur ** 2))))
        variants["S4_v04_logit_cubic"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_c[0] + b_c[1] * ur + b_c[2] * ur ** 2 + b_c[3] * ur ** 3))))
        variants["S4_v05_logit_free_3col"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_free[0] + b_free[1] * us + b_free[2] * aw + b_free[3] * ah))))
        variants["S4_v06_logit_t_fe"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_fe[ti] + b_fe[2] * ur))))
        variants["S4_v07_probit_rebuilt"][t] = 100.0 * (1.0 - float(np.mean(stats.norm.cdf(b_prob[0] + b_prob[1] * ur))))
        variants["S4_v08_spline_logit"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(spl_x(ur) @ b_spl))))
        variants["S4_v09_cloglog_rebuilt"][t] = 100.0 * (1.0 - float(np.mean(1.0 - np.exp(-np.exp(np.clip(b_cll[0] + b_cll[1] * ur, -20.0, 5.0))))))
        variants["S4_v10_logit_l2"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_l2[0] + b_l2[1] * ur))))
        variants["S4_v11_blend_rate_logit"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_blend[0] + b_blend[1] * ur_blend))))
        variants["S4_v12_trimmed_logit"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_trim[0] + b_trim[1] * ur))))

        rivals["raw_usnap_logit"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_snap[0] + b_snap[1] * us))))
        rivals["usnap_plus_static_agg"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_agg[0] + b_agg[1] * us + b_agg[2] * d["ann_w"] + b_agg[3] * d["ann_h"]))))
        rivals["one_fact_water_only"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_wonly[0] + b_wonly[1] * (us + aw)))))
        rivals["flat_2025_audit_mean"][t] = 100.0 * (1.0 - float(np.mean(d25[t]["y"])))

    diag = {
        "snap_raw_rows": snap_raw,
        "snap_dedup_rows": len(snap_seen),
        "post_raw_rows": post_raw,
        "post_dedup_rows": len(post_seen),
        "gap_summary_2026": gap_summary_26,
        "cons_slope_water": round(float(bc[1]), 4),
        "cons_slope_heat": round(float(bc[2]), 4),
        "cv_logloss_snap": round(float(np.mean(ll_s)), 5),
        "cv_logloss_agg": round(float(np.mean(ll_a)), 5),
        "cv_logloss_rebuilt": round(float(np.mean(ll_r)), 5),
        "agg_gain": round(float(np.mean(ll_s) - np.mean(ll_a)), 5),
        "rebuilt_gain": round(float(np.mean(ll_s) - np.mean(ll_r)), 5),
    }
    return variants, rivals, diag


def run_full_analysis(target_dir):
    bands_json, bands, ceiling_lines, frame_k, munis = load_frame_and_bands(target_dir)
    v1, r1, d1 = solve_step1_from_files(target_dir)
    v2, r2, d2 = solve_step2_from_files(target_dir)
    v3, r3, d3 = solve_step3_from_files(target_dir)
    v4, r4, d4 = solve_step4_from_files(target_dir)

    g1 = v1["S1_v01_arm_gauss_em"]
    g2 = v2["S2_v01_mode_struct_inv"]
    g3 = v3["S3_v01_discrete_cr_mle"]
    g4 = v4["S4_v01_logit_rebuilt"]

    def _combine(p1, e2, l3, o4):
        elig, liab = {}, {}
        for t in TREASURIES:
            ek = frame_k[t] * (p1[t] / 100.0) * (o4[t] / 100.0) - l3[t]
            elig[t] = float(ek)
            liab[t] = float(ek * e2[t] / 1000.0)
        return elig, liab

    def _tier_vec(liab):
        return tuple(sum(1 for ln in ceiling_lines if liab[t] >= ln) for t in sorted(TREASURIES))

    g_elig, g_liab = _combine(g1, g2, g3, g4)
    g_vec = _tier_vec(g_liab)

    # Full 20,736-combination stability sweep
    k1s, k2s, k3s, k4s = list(v1.keys()), list(v2.keys()), list(v3.keys()), list(v4.keys())
    flips = 0
    min_margin = 999.0
    liab_min = {t: 999.0 for t in TREASURIES}
    liab_max = {t: -999.0 for t in TREASURIES}
    for k1, k2, k3, k4 in itertools.product(k1s, k2s, k3s, k4s):
        _, lb = _combine(v1[k1], v2[k2], v3[k3], v4[k4])
        if _tier_vec(lb) != g_vec:
            flips += 1
        for t in TREASURIES:
            liab_min[t] = min(liab_min[t], lb[t])
            liab_max[t] = max(liab_max[t], lb[t])
            for ln in ceiling_lines:
                min_margin = min(min_margin, abs(lb[t] - ln))

    treasury_results = {}
    for t in TREASURIES:
        t_code, t_name, t_cap = _tier_info(g_liab[t], bands)
        b_match = [b for b in bands if b["tier_code"] == t_code][0]
        lo_b = float(b_match["min_liability_eur_m"])
        hi_b = b_match["max_liability_eur_m_exclusive"]
        dist_lo = g_liab[t] - lo_b
        dist_hi = (float(hi_b) - g_liab[t]) if hi_b is not None else 999.0
        treasury_results[t] = {
            "nuts2_code": "SI04" if t == "Zahodna Slovenija" else "SI03",
            "dwellings_k": round(frame_k[t], 1),
            "primary_share_pct": round(g1[t], 4),
            "active_occupancy_pct": round(g4[t], 4),
            "permit_lapse_k": round(g3[t], 4),
            "eligible_households_k": round(g_elig[t], 4),
            "entitlement_eur": round(g2[t], 2),
            "liability_eur_m": round(g_liab[t], 4),
            "tier_code": t_code,
            "tier_name": t_name,
            "appropriation_cap_eur_m": t_cap,
            "headroom_to_nearest_band_eur_m": round(min(dist_lo, dist_hi), 4),
            "variant_liability_min_eur_m": round(liab_min[t], 4),
            "variant_liability_max_eur_m": round(liab_max[t], 4),
        }

    # Build key shortcut / alternative scenarios
    rig1, rig2, rig3, rig4 = r1["pooled_logit_raw"], r2["pilot_cv_ols"], r3["nominal_expiry_rollout"], r4["usnap_plus_static_agg"]
    ref1, ref2, ref3, ref4 = r1["hist_2425_audit_mean"], r2["raw_interview_mean"], r3["static_2026_snapshot"], r4["raw_usnap_logit"]
    scenario_specs = {
        "rigorous_ml_standard": (rig1, rig2, rig3, rig4),
        "reflex_raw": (ref1, ref2, ref3, ref4),
        "s1_arm_disc_only": (r1["arm_disc_logit"], g2, g3, g4),
        "s1_pooled_raw_only": (r1["pooled_logit_raw"], g2, g3, g4),
        "s1_pooled_em_only": (r1["pooled_saerens_em"], g2, g3, g4),
        "s2_pilot_cv_ols_only": (g1, r2["pilot_cv_ols"], g3, g4),
        "s2_raw_interview_only": (g1, r2["raw_interview_mean"], g3, g4),
        "s2_pooled_mode_g_only": (g1, r2["one_fact_pooled_mode_g"], g3, g4),
        "s3_nominal_expiry_only": (g1, g2, r3["nominal_expiry_rollout"], g4),
        "s3_pooled_class_only": (g1, g2, r3["one_fact_pooled_class"], g4),
        "s4_raw_snapshot_only": (g1, g2, g3, r4["raw_usnap_logit"]),
        "s4_static_agg_only": (g1, g2, g3, r4["usnap_plus_static_agg"]),
        "s4_water_only": (g1, g2, g3, r4["one_fact_water_only"]),
    }
    scenarios = {}
    for sname, (a1, a2, a3, a4) in scenario_specs.items():
        el, lb = _combine(a1, a2, a3, a4)
        scenarios[sname] = {
            t: {
                "eligible_k": round(el[t], 3),
                "liability_eur_m": round(lb[t], 3),
                "tier_code": _tier_info(lb[t], bands)[0],
            }
            for t in TREASURIES
        }
        scenarios[sname]["matches_golden_tiers"] = (_tier_vec(lb) == g_vec)

    _, lb_nat_mode = _combine(g1, d2["nat_mode_ent_eur"], g3, g4)
    _, lb_pool26 = _combine(g1, d2["pool26_ent_eur"], g3, g4)
    d2["nat_mode_liab_eur_m"] = {t: round(lb_nat_mode[t], 2) for t in TREASURIES}
    d2["pool26_liab_eur_m"] = {t: round(lb_pool26[t], 2) for t in TREASURIES}

    return {
        "bands_json": bands_json,
        "bands": bands,
        "ceiling_lines": ceiling_lines,
        "frame_k": frame_k,
        "municipalities": munis,
        "treasuries": treasury_results,
        "national_eligible_k": round(sum(g_elig.values()), 4),
        "national_liability_eur_m": round(sum(g_liab.values()), 4),
        "national_appropriation_cap_eur_m": round(sum(treasury_results[t]["appropriation_cap_eur_m"] for t in TREASURIES), 1),
        "variants": {"S1": v1, "S2": v2, "S3": v3, "S4": v4},
        "rivals": {"S1": r1, "S2": r2, "S3": r3, "S4": r4},
        "diagnostics": {"S1": d1, "S2": d2, "S3": d3, "S4": d4},
        "stability": {
            "total_combinations": len(k1s) * len(k2s) * len(k3s) * len(k4s),
            "tier_flips": flips,
            "min_margin_eur_m": round(min_margin, 4),
        },
        "scenarios": scenarios,
    }


if __name__ == "__main__":
    tdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "target")
    res = run_full_analysis(tdir)
    for t in TREASURIES:
        tr = res["treasuries"][t]
        print(
            f"{t:18s} | Prim={tr['primary_share_pct']:6.2f}% | Occ={tr['active_occupancy_pct']:6.2f}% | "
            f"Lapse={tr['permit_lapse_k']:6.2f}k | Elig={tr['eligible_households_k']:6.2f}k | "
            f"Ent=EUR {tr['entitlement_eur']:6.2f} | Liab=EUR {tr['liability_eur_m']:6.2f}M -> {tr['tier_code']} ({tr['tier_name']})"
        )
    print(f"National Total: EUR {res['national_liability_eur_m']:.2f}M | Stability: {res['stability']}")
    for sn, sc in res["scenarios"].items():
        print(f"  scenario {sn:24s}: Zah={sc['Zahodna Slovenija']['liability_eur_m']:6.2f} ({sc['Zahodna Slovenija']['tier_code']}) "
              f"Vzh={sc['Vzhodna Slovenija']['liability_eur_m']:6.2f} ({sc['Vzhodna Slovenija']['tier_code']}) match={sc['matches_golden_tiers']}")
