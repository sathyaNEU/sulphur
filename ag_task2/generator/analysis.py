#!/usr/bin/env python3
"""Pure file-based analytical engine for ag_task2 v6.

Reads ONLY the shipped input files in target/ (JSON, XLSX, CSV, TSV, SQLITE) — zero imports from core.py!
Reconstructs all 3 independent steps, all 12 consistent variants per step (36 total, 1,728 combinations),
all 18 rival/shortcut scenarios, and all disjoint non-target empirical verification diagnostics.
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
from sklearn.cluster import KMeans
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import PowerTransformer, QuantileTransformer

TREASURIES = ["Zahodna Slovenija", "Vzhodna Slovenija"]


def parse_slovenian_or_iso_date(s):
    s = s.strip()
    if "-" in s:
        return dt.date.fromisoformat(s)
    d, m, y = s.split(".")
    return dt.date(int(y), int(m), int(d))


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def _mvnorm_logpdf(X, mu, cov):
    d = X.shape[1]
    inv_c = np.linalg.inv(cov)
    _, logdet = np.linalg.slogdet(cov)
    diff = X - mu[None, :]
    q = np.einsum("ij,jk,ik->i", diff, inv_c, diff)
    return -0.5 * (d * math.log(2.0 * math.pi) + logdet + q)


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
    def fg(b):
        z = np.clip(X @ b, -7.5, 7.5)
        pr = np.clip(stats.norm.cdf(z), 1e-12, 1.0 - 1e-12)
        pdf = stats.norm.pdf(z)
        loss = -float(np.sum(y * np.log(pr) + (1.0 - y) * np.log(1.0 - pr))) + 0.5 * l2 * float(np.sum(b[1:] ** 2))
        w = (y - pr) * pdf / (pr * (1.0 - pr))
        g = -(X.T @ w)
        g[1:] += l2 * b[1:]
        return loss, g
    return optimize.minimize(fg, np.zeros(p), jac=True, method="BFGS").x


def _em_prior_from_loglr(log_lr, pi_init=0.10, max_iter=400, tol=1e-10):
    pi = float(np.clip(pi_init, 1e-4, 0.95))
    lr = np.exp(np.clip(log_lr, -30.0, 30.0))
    for _ in range(max_iter):
        num = pi * lr
        pi_new = float(np.clip(np.mean(num / (num + (1.0 - pi))), 1e-5, 0.9999))
        if abs(pi_new - pi) < tol:
            return pi_new
        pi = pi_new
    return pi


def _mlls_newton_from_loglr(log_lr, lo=1e-4, hi=0.999):
    lr = np.exp(np.clip(log_lr, -30.0, 30.0))
    def nll(pi):
        return -float(np.mean(np.log(np.clip(pi * lr + (1.0 - pi), 1e-15, None))))
    return float(optimize.minimize_scalar(nll, bounds=(lo, hi), method="bounded").x)


def _tier_info(liab_m, bands):
    for b in bands:
        lo = b["min_liability_eur_m"]
        hi = b["max_liability_eur_m_exclusive"]
        if liab_m >= lo and (hi is None or liab_m < hi):
            return b["tier_code"], b["tier_name"], float(b["statutory_appropriation_cap_eur_m"])
    last = bands[-1]
    return last["tier_code"], last["tier_name"], float(last["statutory_appropriation_cap_eur_m"])


def load_governance_and_frame(target_dir):
    with open(os.path.join(target_dir, "statutory_appropriation_bands_2027.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    bands = cfg["appropriation_ceiling_tiers"]
    grant_rule = cfg["household_entitlement_rule"]
    wb = openpyxl.load_workbook(os.path.join(target_dir, "cadastral_dwelling_frame_2027.xlsx"), data_only=True)
    ws_m = wb["Municipal_Cadastral_Stock"]
    munis = []
    frame_k = {t: 0.0 for t in TREASURIES}
    for row in ws_m.iter_rows(min_row=5, values_only=True):
        if row[1] in frame_k:
            dw = float(row[4])
            frame_k[row[1]] += dw
            munis.append({
                "nuts2": str(row[0]),
                "treasury": str(row[1]),
                "nuts3": str(row[2]),
                "municipality": str(row[3]),
                "dwellings_k": round(dw, 1),
            })
    wb.close()
    return cfg, bands, grant_rule, frame_k, munis


# ==============================================================================
# STEP 1: PrimaryShare_r (%) — Two-channel signs-of-life prior-shift deconvolution
# ==============================================================================
def analyze_step1(target_dir):
    aud_raw = 0
    seen_a = set()
    aud = {2024: {t: {"X": [], "y": [], "ch": []} for t in TREASURIES},
           2025: {t: {"X": [], "y": [], "ch": []} for t in TREASURIES}}
    for yr, fn in ((2024, "field_residency_audits_2024.csv"), (2025, "field_residency_audits_2025.csv")):
        with open(os.path.join(target_dir, fn), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                aud_raw += 1
                aid = r["audit_id"]
                if aid in seen_a:
                    continue
                seen_a.add(aid)
                parse_slovenian_or_iso_date(r["audit_date"])
                t = r["treasury"]
                ch = 1 if r["filing_channel"] == "EUPRAVA_DIGITAL" else 0
                y = 1 if r["verified_primary_resident"] == "NO" else 0
                aud[yr][t]["X"].append([
                    float(r["postal_receipt_index"]),
                    float(r["digital_tax_health_index"]),
                    float(r["municipal_service_index"]),
                ])
                aud[yr][t]["y"].append(y)
                aud[yr][t]["ch"].append(ch)
    for yr in (2024, 2025):
        for t in TREASURIES:
            aud[yr][t] = {
                "X": np.array(aud[yr][t]["X"], dtype=np.float64),
                "y": np.array(aud[yr][t]["y"], dtype=np.int8),
                "ch": np.array(aud[yr][t]["ch"], dtype=np.int8),
            }

    reg_raw = 0
    seen_r = set()
    reg26 = {t: {"X": [], "ch": []} for t in TREASURIES}
    with open(os.path.join(target_dir, "e_uprava_signs_of_life_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            reg_raw += 1
            rid = r["record_id"]
            if rid in seen_r:
                continue
            seen_r.add(rid)
            parse_slovenian_or_iso_date(r["extract_date"])
            t = r["treasury"]
            ch = 1 if r["filing_channel"] == "EUPRAVA_DIGITAL" else 0
            reg26[t]["X"].append([
                float(r["postal_receipt_index"]),
                float(r["digital_tax_health_index"]),
                float(r["municipal_service_index"]),
            ])
            reg26[t]["ch"].append(ch)
    for t in TREASURIES:
        reg26[t] = {
            "X": np.array(reg26[t]["X"], dtype=np.float64),
            "ch": np.array(reg26[t]["ch"], dtype=np.int8),
        }

    X24 = np.vstack([aud[2024][t]["X"] for t in TREASURIES])
    y24 = np.concatenate([aud[2024][t]["y"] for t in TREASURIES])
    c24 = np.concatenate([aud[2024][t]["ch"] for t in TREASURIES])
    X25 = np.vstack([aud[2025][t]["X"] for t in TREASURIES])
    y25 = np.concatenate([aud[2025][t]["y"] for t in TREASURIES])
    c25 = np.concatenate([aud[2025][t]["ch"] for t in TREASURIES])
    X_cal = np.vstack([X24, X25])
    y_cal = np.concatenate([y24, y25])
    c_cal = np.concatenate([c24, c25])

    def _fit_gp(X, y, ch=None, shrink_cov=False, shared_cov=False, trim_q=0.0):
        params = {}
        arms = (0, 1) if ch is not None else (-1,)
        for c in arms:
            mc = (ch == c) if ch is not None else np.ones(len(y), dtype=bool)
            Xc, yc = X[mc], y[mc]
            if trim_q > 0.0:
                Xc = np.clip(Xc, np.quantile(Xc, trim_q, axis=0), np.quantile(Xc, 1.0 - trim_q, axis=0))
            X0, X1 = Xc[yc == 0], Xc[yc == 1]
            mu0, mu1 = X0.mean(axis=0), X1.mean(axis=0)
            if shared_cov:
                cov_p = np.cov(np.vstack([X0 - mu0, X1 - mu1]).T, ddof=1)
                if shrink_cov:
                    cov_p = 0.90 * cov_p + 0.10 * np.diag(np.diag(cov_p))
                cov0 = cov1 = cov_p
            else:
                cov0, cov1 = np.cov(X0.T, ddof=1), np.cov(X1.T, ddof=1)
                if shrink_cov:
                    cov0 = 0.90 * cov0 + 0.10 * np.diag(np.diag(cov0))
                    cov1 = 0.90 * cov1 + 0.10 * np.diag(np.diag(cov1))
            params[c] = (mu0, cov0, mu1, cov1, float(np.mean(yc)))
        return params

    def _gem(Xu, cu, gp, split=False, pooled=False):
        if pooled:
            mu0, s0, mu1, s1, _ = gp[-1]
            return 100.0 * (1.0 - _em_prior_from_loglr(_mvnorm_logpdf(Xu, mu1, s1) - _mvnorm_logpdf(Xu, mu0, s0), 0.08))
        if split:
            tot, ntot = 0.0, len(Xu)
            for c in (0, 1):
                mc = (cu == c)
                if np.any(mc):
                    mu0, s0, mu1, s1, _ = gp[c]
                    tot += (float(np.sum(mc)) / ntot) * _em_prior_from_loglr(_mvnorm_logpdf(Xu[mc], mu1, s1) - _mvnorm_logpdf(Xu[mc], mu0, s0), 0.08)
            return 100.0 * (1.0 - tot)
        llr = np.empty(len(Xu))
        for c in (0, 1):
            mc = (cu == c)
            if np.any(mc):
                mu0, s0, mu1, s1, _ = gp[c]
                llr[mc] = _mvnorm_logpdf(Xu[mc], mu1, s1) - _mvnorm_logpdf(Xu[mc], mu0, s0)
        return 100.0 * (1.0 - _em_prior_from_loglr(llr, 0.08))

    gp_full = _fit_gp(X_cal, y_cal, c_cal, False, False)
    gp_lda = _fit_gp(X_cal, y_cal, c_cal, False, True)
    gp_shr = _fit_gp(X_cal, y_cal, c_cal, True, True)
    gp_trim = _fit_gp(X_cal, y_cal, c_cal, False, True, trim_q=0.01)
    gp_25 = _fit_gp(X25, y25, c25, False, True)
    gp_24 = _fit_gp(X24, y24, c24, False, True)
    gp_pool = _fit_gp(X_cal, y_cal, None, False, False)
    gp_24_pool = _fit_gp(X24, y24, None, False, False)

    logit_arm, logit_arm_l2, probit_arm = {}, {}, {}
    for c in (0, 1):
        mc = (c_cal == c)
        Xa = np.column_stack([np.ones(int(mc.sum())), X_cal[mc]])
        pi_c = float(np.mean(y_cal[mc]))
        logit_arm[c] = (_fit_logit(Xa, y_cal[mc], l2=1e-4), pi_c)
        logit_arm_l2[c] = (_fit_logit(Xa, y_cal[mc], l2=1.0), pi_c)
        probit_arm[c] = (_fit_probit(Xa, y_cal[mc], l2=1e-4), pi_c)

    b_pool = _fit_logit(np.column_stack([np.ones(len(X_cal)), X_cal]), y_cal)

    b_r1_yr = {}
    for t in TREASURIES:
        Xt = np.vstack([aud[2024][t]["X"], aud[2025][t]["X"]])
        yt = np.concatenate([aud[2024][t]["y"], aud[2025][t]["y"]])
        ct = np.concatenate([aud[2024][t]["ch"], aud[2025][t]["ch"]])
        yr_t = np.concatenate([np.zeros(len(aud[2024][t]["y"])), np.ones(len(aud[2025][t]["y"]))])
        for c in (0, 1):
            mc = (ct == c)
            b_r1_yr[(t, c)] = _fit_logit(np.column_stack([np.ones(int(mc.sum())), Xt[mc], yr_t[mc]]), yt[mc], l2=1e-4)

    # Diagnostic 1: Arm rotation angle (degrees) + 2024->2025 held-out transfer MAE
    v0 = gp_lda[0][2] - gp_lda[0][0]
    v1 = gp_lda[1][2] - gp_lda[1][0]
    cos_a = float(np.clip(np.dot(v0, v1) / (np.linalg.norm(v0) * np.linalg.norm(v1)), -1.0, 1.0))
    arm_rot_deg = math.degrees(math.acos(cos_a))
    # 2024->2025 transfer MAE on Zahodna and Vzhodna
    b24_arm = {}
    for c in (0, 1):
        mc = (c24 == c)
        b24_arm[c] = _fit_logit(np.column_stack([np.ones(int(mc.sum())), X24[mc]]), y24[mc], l2=1e-4)
    err_arm_em, err_arm_disc, err_pool_em = [], [], []
    for t in TREASURIES:
        yt25 = 100.0 * (1.0 - float(np.mean(aud[2025][t]["y"])))
        Xt25, ct25 = aud[2025][t]["X"], aud[2025][t]["ch"]
        err_arm_em.append(abs(_gem(Xt25, ct25, gp_24) - yt25))
        err_pool_em.append(abs(_gem(Xt25, ct25, gp_24_pool, pooled=True) - yt25))
        pa = np.empty(len(Xt25))
        for c in (0, 1):
            mc = (ct25 == c)
            if np.any(mc):
                pa[mc] = _sigmoid(np.column_stack([np.ones(int(mc.sum())), Xt25[mc]]) @ b24_arm[c])
        err_arm_disc.append(abs(100.0 * (1.0 - float(np.mean(pa))) - yt25))

    def _saerens(Xu, cu, models, use_mlls=False):
        llr = np.empty(len(Xu))
        for c in (0, 1):
            mc = (cu == c)
            if np.any(mc):
                b, pi_s = models[c]
                llr[mc] = np.column_stack([np.ones(int(mc.sum())), Xu[mc]]) @ b - math.log(pi_s / (1.0 - pi_s))
        fn = _mlls_newton_from_loglr if use_mlls else (lambda z: _em_prior_from_loglr(z, 0.08))
        return 100.0 * (1.0 - fn(llr))

    def _saerens_probit(Xu, cu):
        llr = np.empty(len(Xu))
        for c in (0, 1):
            mc = (cu == c)
            if np.any(mc):
                b, pi_s = probit_arm[c]
                pr = np.clip(stats.norm.cdf(np.clip(np.column_stack([np.ones(int(mc.sum())), Xu[mc]]) @ b, -7.5, 7.5)), 1e-12, 1.0 - 1e-12)
                llr[mc] = np.log(pr / (1.0 - pr)) - math.log(pi_s / (1.0 - pi_s))
        return 100.0 * (1.0 - _em_prior_from_loglr(llr, 0.08))

    def _bbse(Xu, cu, soft=True, thresh=0.20):
        num_w, den_w = 0.0, 0.0
        for c in (0, 1):
            mc_u, mc_c = (cu == c), (c_cal == c)
            if not np.any(mc_u):
                continue
            b, _ = logit_arm[c]
            p_u = _sigmoid(np.column_stack([np.ones(int(mc_u.sum())), Xu[mc_u]]) @ b)
            p_c = _sigmoid(np.column_stack([np.ones(int(mc_c.sum())), X_cal[mc_c]]) @ b)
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
        llr = np.zeros(len(Xu))
        for c in (0, 1):
            mc_u, mc_c = (cu == c), (c_cal == c)
            if not np.any(mc_u):
                continue
            mu0, s0, mu1, s1, _ = gp_trim[c]
            wv = np.linalg.solve(0.5 * (s0 + s1), mu1 - mu0)
            zc, zu, yc = X_cal[mc_c] @ wv, Xu[mc_u] @ wv, y_cal[mc_c]
            edges = np.quantile(zc, np.linspace(0.0, 1.0, n_bins + 1))
            edges[0], edges[-1] = -1e9, 1e9
            bc = np.clip(np.digitize(zc, edges[1:-1]), 0, n_bins - 1)
            bu = np.clip(np.digitize(zu, edges[1:-1]), 0, n_bins - 1)
            c0 = np.bincount(bc[yc == 0], minlength=n_bins).astype(np.float64) + 1.0
            c1 = np.bincount(bc[yc == 1], minlength=n_bins).astype(np.float64) + 0.5
            llr[mc_u] = np.log((c1 / c1.sum())[bu] / (c0 / c0.sum())[bu])
        return 100.0 * (1.0 - _em_prior_from_loglr(llr, 0.08))

    variants = {k: {} for k in [
        "S1_v01_arm_gauss_em", "S1_v02_arm_lda_em", "S1_v03_arm_saerens_logit_em",
        "S1_v04_arm_bbse_soft", "S1_v05_arm_bbse_hard", "S1_v06_arm_probit_em",
        "S1_v07_arm_shrink_em", "S1_v08_arm_split_em", "S1_v09_arm_25cal_em",
        "S1_v10_arm_24cal_em", "S1_v11_arm_mlls_newton", "S1_v12_arm_proj_hist_em",
    ]}
    rivals = {k: {} for k in [
        "pooled_logit_raw", "arm_disc_logit", "arm_disc_year_extrap",
        "pooled_saerens_em", "hist_2425_audit_mean",
    ]}
    for t in TREASURIES:
        Xu, cu = reg26[t]["X"], reg26[t]["ch"]
        variants["S1_v01_arm_gauss_em"][t] = _gem(Xu, cu, gp_full)
        variants["S1_v02_arm_lda_em"][t] = _gem(Xu, cu, gp_lda)
        variants["S1_v03_arm_saerens_logit_em"][t] = _saerens(Xu, cu, logit_arm, False)
        variants["S1_v04_arm_bbse_soft"][t] = _bbse(Xu, cu, True)
        variants["S1_v05_arm_bbse_hard"][t] = _bbse(Xu, cu, False, 0.20)
        variants["S1_v06_arm_probit_em"][t] = _saerens_probit(Xu, cu)
        variants["S1_v07_arm_shrink_em"][t] = _gem(Xu, cu, gp_shr)
        variants["S1_v08_arm_split_em"][t] = _gem(Xu, cu, gp_lda, split=True)
        variants["S1_v09_arm_25cal_em"][t] = _gem(Xu, cu, gp_25)
        variants["S1_v10_arm_24cal_em"][t] = _gem(Xu, cu, gp_24)
        variants["S1_v11_arm_mlls_newton"][t] = _saerens(Xu, cu, logit_arm_l2, True)
        variants["S1_v12_arm_proj_hist_em"][t] = _proj_hist(Xu, cu, 20)

        rivals["pooled_logit_raw"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(np.column_stack([np.ones(len(Xu)), Xu]) @ b_pool))))
        p_arm, p_yr = np.empty(len(Xu)), np.empty(len(Xu))
        for c in (0, 1):
            mc = (cu == c)
            if np.any(mc):
                b, _ = logit_arm[c]
                p_arm[mc] = _sigmoid(np.column_stack([np.ones(int(mc.sum())), Xu[mc]]) @ b)
                p_yr[mc] = _sigmoid(np.column_stack([np.ones(int(mc.sum())), Xu[mc], np.full(int(mc.sum()), 2.0)]) @ b_r1_yr[(t, c)])
        rivals["arm_disc_logit"][t] = 100.0 * (1.0 - float(np.mean(p_arm)))
        rivals["arm_disc_year_extrap"][t] = 100.0 * (1.0 - float(np.mean(p_yr)))
        rivals["pooled_saerens_em"][t] = _gem(Xu, cu, gp_pool, pooled=True)
        rivals["hist_2425_audit_mean"][t] = 100.0 * (1.0 - float(np.mean(np.concatenate([aud[2024][t]["y"], aud[2025][t]["y"]]))))

    diag = {
        "aud_raw_rows": aud_raw,
        "aud_dedup_rows": len(seen_a),
        "reg_raw_rows": reg_raw,
        "reg_dedup_rows": len(seen_r),
        "arm_rotation_deg": round(arm_rot_deg, 2),
        "digital_share_2026": {t: round(float(np.mean(reg26[t]["ch"])), 4) for t in TREASURIES},
        "bt25_mae_arm_em_pp": round(float(np.mean(err_arm_em)), 3),
        "bt25_mae_arm_disc_pp": round(float(np.mean(err_arm_disc)), 3),
        "bt25_mae_pooled_em_pp": round(float(np.mean(err_pool_em)), 3),
    }
    return variants, rivals, diag


# ==============================================================================
# STEP 2: Entitlement_r (EUR/hh) — GDPR building-block change-of-support (support_effect)
# ==============================================================================
def analyze_step2(target_dir, grant_rule):
    T_CUT = float(grant_rule["income_threshold_eur"])
    GRANT = float(grant_rule["annual_grant_below_threshold_eur"])

    raw_rows = 0
    seen = set()
    blk = {t: {"n_b": [], "x_bar": []} for t in TREASURIES}
    with open(os.path.join(target_dir, "household_income_survey_blocks_2026.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            raw_rows += 1
            bid = r["block_id"]
            if bid in seen:
                continue
            seen.add(bid)
            parse_slovenian_or_iso_date(r["release_date"])
            t = r["treasury"]
            blk[t]["n_b"].append(int(r["households_in_block"]))
            blk[t]["x_bar"].append(float(r["block_mean_equivalized_income_eur"]))

    def _het_mle(x_bar, n_b, reml=False):
        inv_n = 1.0 / n_b
        def nll(th):
            mu, lsB, lsW = th
            v = math.exp(2.0 * lsB) + math.exp(2.0 * lsW) * inv_n
            ll = 0.5 * float(np.sum(np.log(v) + ((x_bar - mu) ** 2) / v))
            if reml:
                ll += 0.5 * math.log(float(np.sum(1.0 / v)))
            return ll
        r = optimize.minimize(nll, np.array([float(np.mean(x_bar)), math.log(1100.0), math.log(4500.0)]), method="BFGS").x
        return float(r[0]), math.exp(r[1]), math.exp(r[2])

    def _ent(mu, sB, sW, mode="normal"):
        s_tot = math.hypot(sB, sW)
        if mode == "normal":
            return float(GRANT * stats.norm.cdf((T_CUT - mu) / s_tot))
        scale = s_tot * math.sqrt(28.0 / 30.0)
        return float(GRANT * stats.t.cdf((T_CUT - mu) / scale, df=30))

    variants = {k: {} for k in [
        "S2_v01_cos_het_mle", "S2_v02_cos_reml", "S2_v03_cos_wls_sqres",
        "S2_v04_cos_ols_binvar", "S2_v05_cos_wls_binvar", "S2_v06_cos_huber_binvar",
        "S2_v07_cos_mad_scale", "S2_v08_cos_iqr_scale", "S2_v09_cos_eb_block_post",
        "S2_v10_cos_split_size_mle", "S2_v11_cos_student_t30", "S2_v12_cos_gram_charlier",
    ]}
    rivals = {k: {} for k in [
        "naive_block_plugin", "small_blocks_n4", "raw_block_gaussian",
        "lin_extrap_inv_n", "lin_extrap_inv_sqrt_n",
    ]}
    params_fit = {}
    bin_tables = {}
    diag = {
        "blocks_raw_rows": raw_rows,
        "blocks_dedup_rows": len(seen),
        "income_threshold_eur": T_CUT,
        "statutory_grant_eur": GRANT,
        "var_vs_inv_n_r2": {},
        "skew_n4": {},
        "fitted_params": {},
        "bin_tables": {},
    }

    for t in TREASURIES:
        n_b = np.array(blk[t]["n_b"], dtype=np.float64)
        x_bar = np.array(blk[t]["x_bar"], dtype=np.float64)
        inv_n = 1.0 / n_b

        mu_m, sB_m, sW_m = _het_mle(x_bar, n_b, reml=False)
        variants["S2_v01_cos_het_mle"][t] = _ent(mu_m, sB_m, sW_m)
        mu_r, sB_r, sW_r = _het_mle(x_bar, n_b, reml=True)
        variants["S2_v02_cos_reml"][t] = _ent(mu_r, sB_r, sW_r)

        w_mu = 1.0 / (sB_m ** 2 + (sW_m ** 2) * inv_n)
        mu_w = float(np.sum(w_mu * x_bar) / np.sum(w_mu))
        sq = (x_bar - mu_w) ** 2
        wt = 1.0 / (2.0 * (sB_m ** 2 + (sW_m ** 2) * inv_n) ** 2)
        A = np.column_stack([np.ones(len(n_b)), inv_n])
        bh = np.linalg.lstsq(A * np.sqrt(wt)[:, None], sq * np.sqrt(wt), rcond=None)[0]
        variants["S2_v03_cos_wls_sqres"][t] = _ent(mu_w, math.sqrt(max(1.0, bh[0])), math.sqrt(max(1.0, bh[1])))

        sz_u = np.unique(n_b)
        inv_s = 1.0 / sz_u
        v_bin, cnt_s, v_mad, v_iqr, btab = [], [], [], [], []
        for sz in sz_u:
            xs = x_bar[n_b == sz]
            vb = float(np.var(xs, ddof=1))
            v_bin.append(vb)
            cnt_s.append(len(xs))
            mad = float(np.median(np.abs(xs - np.median(xs)))) * 1.4826
            iqr = float(np.quantile(xs, 0.75) - np.quantile(xs, 0.25)) / 1.3489795
            v_mad.append(mad ** 2)
            v_iqr.append(iqr ** 2)
            btab.append({
                "n_b": int(sz),
                "inv_n": round(1.0 / float(sz), 5),
                "blocks": len(xs),
                "mean_eur": round(float(np.mean(xs)), 2),
                "sd_eur": round(math.sqrt(vb), 2),
                "var_m_eur2": round(vb / 1e6, 4),
                "block_below_cut_pct": round(100.0 * float(np.mean(xs < T_CUT)), 2),
            })
        v_bin, cnt_s = np.array(v_bin), np.array(cnt_s, dtype=np.float64)
        v_mad, v_iqr = np.array(v_mad), np.array(v_iqr)
        Ab = np.column_stack([np.ones(len(sz_u)), inv_s])

        b_ols = np.linalg.lstsq(Ab, v_bin, rcond=None)[0]
        variants["S2_v04_cos_ols_binvar"][t] = _ent(mu_w, math.sqrt(max(1.0, b_ols[0])), math.sqrt(max(1.0, b_ols[1])))
        wb = cnt_s / (2.0 * (v_bin ** 2))
        b_wls = np.linalg.lstsq(Ab * np.sqrt(wb)[:, None], v_bin * np.sqrt(wb), rcond=None)[0]
        variants["S2_v05_cos_wls_binvar"][t] = _ent(mu_w, math.sqrt(max(1.0, b_wls[0])), math.sqrt(max(1.0, b_wls[1])))

        def _hub(th):
            r_ = (v_bin - Ab @ th) / 1e6
            a = np.abs(r_)
            return float(np.sum(np.where(a <= 0.5, 0.5 * r_ ** 2, 0.5 * (a - 0.25))))
        b_hub = optimize.minimize(_hub, b_wls, method="BFGS").x
        variants["S2_v06_cos_huber_binvar"][t] = _ent(mu_w, math.sqrt(max(1.0, b_hub[0])), math.sqrt(max(1.0, b_hub[1])))

        b_mad = np.linalg.lstsq(Ab * np.sqrt(wb)[:, None], v_mad * np.sqrt(wb), rcond=None)[0]
        variants["S2_v07_cos_mad_scale"][t] = _ent(mu_w, math.sqrt(max(1.0, b_mad[0])), math.sqrt(max(1.0, b_mad[1])))
        b_iqr = np.linalg.lstsq(Ab * np.sqrt(wb)[:, None], v_iqr * np.sqrt(wb), rcond=None)[0]
        variants["S2_v08_cos_iqr_scale"][t] = _ent(mu_w, math.sqrt(max(1.0, b_iqr[0])), math.sqrt(max(1.0, b_iqr[1])))

        sd_cond = sW_m * np.sqrt((n_b - 1.0) / n_b)
        p_eb = stats.norm.cdf((T_CUT - x_bar) / sd_cond)
        variants["S2_v09_cos_eb_block_post"][t] = float(GRANT * np.sum(n_b * p_eb) / np.sum(n_b))

        msub = np.isin(n_b, [4.0, 6.0, 16.0, 48.0])
        mu_s, sB_s, sW_s = _het_mle(x_bar[msub], n_b[msub], reml=False)
        variants["S2_v10_cos_split_size_mle"][t] = _ent(mu_s, sB_s, sW_s)
        variants["S2_v11_cos_student_t30"][t] = _ent(mu_m, sB_m, sW_m, mode="student_t30")

        m3_bin = np.array([float(np.mean((x_bar[n_b == sz] - mu_m) ** 3)) for sz in sz_u])
        b3 = np.linalg.lstsq(np.column_stack([np.ones(len(sz_u)), inv_s ** 2]), m3_bin, rcond=None)[0]
        s_tot = math.hypot(sB_m, sW_m)
        g1_est = float(np.clip((b3[0] + b3[1]) / (s_tot ** 3), -0.5, 0.5))
        z_t = (T_CUT - mu_m) / s_tot
        cdf_gc = float(np.clip(stats.norm.cdf(z_t) - (g1_est / 6.0) * (z_t ** 2 - 1.0) * stats.norm.pdf(z_t), 0.0, 1.0))
        variants["S2_v12_cos_gram_charlier"][t] = float(GRANT * cdf_gc)

        # Rivals
        rivals["naive_block_plugin"][t] = float(GRANT * np.sum(n_b * (x_bar < T_CUT)) / np.sum(n_b))
        rivals["small_blocks_n4"][t] = float(GRANT * np.mean(x_bar[n_b == 4.0] < T_CUT))
        mu_raw = float(np.average(x_bar, weights=n_b))
        sd_raw = math.sqrt(float(np.average((x_bar - mu_raw) ** 2, weights=n_b)))
        rivals["raw_block_gaussian"][t] = float(GRANT * stats.norm.cdf((T_CUT - mu_raw) / sd_raw))
        y_el = (x_bar < T_CUT).astype(np.float64)
        b_lin = np.linalg.lstsq(np.column_stack([np.ones(len(n_b)), inv_n]), y_el, rcond=None)[0]
        rivals["lin_extrap_inv_n"][t] = float(GRANT * np.clip(b_lin[0] + b_lin[1], 0.0, 1.0))
        b_sq = np.linalg.lstsq(np.column_stack([np.ones(len(n_b)), np.sqrt(inv_n)]), y_el, rcond=None)[0]
        rivals["lin_extrap_inv_sqrt_n"][t] = float(GRANT * np.clip(b_sq[0] + b_sq[1], 0.0, 1.0))

        r_v, _ = stats.pearsonr(inv_s, v_bin)
        diag["var_vs_inv_n_r2"][t] = round(float(r_v ** 2), 5)
        diag["skew_n4"][t] = round(float(stats.skew(x_bar[n_b == 4.0])), 4)
        diag["fitted_params"][t] = {
            "mu_eur": round(mu_m, 2),
            "sigma_B_eur": round(sB_m, 2),
            "sigma_W_eur": round(sW_m, 2),
            "sigma_tot_eur": round(math.hypot(sB_m, sW_m), 2),
            "elig_share_pct": round(100.0 * stats.norm.cdf((T_CUT - mu_m) / math.hypot(sB_m, sW_m)), 2),
        }
        diag["bin_tables"][t] = btab

    return variants, rivals, diag


# ==============================================================================
# STEP 3: ActiveOcc_r (%) — Distribution-free 3-view skewed spectral deconvolution
# ==============================================================================
def analyze_step3(target_dir):
    conn = sqlite3.connect(os.path.join(target_dir, "municipal_meter_registry_2026.sqlite"))
    cur = conn.cursor()
    cur.execute("""
        SELECT m.meter_id, m.dwelling_id, d.treasury, m.utility_system
        FROM meters m
        JOIN dwellings d ON m.dwelling_id = d.dwelling_id
    """)
    meter_map = {}
    for mid, did, tr_name, usys in cur.fetchall():
        meter_map[mid] = (did, tr_name, usys)
    cur.execute("SELECT COUNT(*) FROM dwellings;")
    n_dwellings_db = int(cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM utility_operators;")
    n_operators_db = int(cur.fetchone()[0])
    conn.close()

    sys_idx = {"WATER_SUPPLY": 0, "DISTRICT_HEATING": 1, "ELECTRIC_GRID": 2}
    raw_rows = 0
    seen_r = set()
    dw_vals = {t: {} for t in TREASURIES}
    with open(os.path.join(target_dir, "municipal_utility_meters_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            raw_rows += 1
            rid = r["reading_id"]
            if rid in seen_r:
                continue
            seen_r.add(rid)
            parse_slovenian_or_iso_date(r["reading_date"])
            did, tr_name, usys = meter_map[r["meter_id"]]
            slot = dw_vals[tr_name].get(did)
            if slot is None:
                slot = [0.0, 0.0, 0.0]
                dw_vals[tr_name][did] = slot
            slot[sys_idx[usys]] = float(r["annual_utility_index"])

    def _npem_binned(R_u, B=8, max_iter=1500, tol=1e-9):
        D = np.column_stack([np.clip((R_u[:, j] * B).astype(int), 0, B - 1) for j in range(3)])
        pi_e = 0.72
        P1 = np.tile(np.linspace(0.5, 1.5, B), (3, 1)); P1 /= P1.sum(1, keepdims=True)
        P0 = np.tile(np.linspace(1.5, 0.5, B), (3, 1)); P0 /= P0.sum(1, keepdims=True)
        for _ in range(max_iter):
            l1 = pi_e * P1[0, D[:, 0]] * P1[1, D[:, 1]] * P1[2, D[:, 2]]
            l0 = (1.0 - pi_e) * P0[0, D[:, 0]] * P0[1, D[:, 1]] * P0[2, D[:, 2]]
            g = l1 / np.clip(l1 + l0, 1e-30, None)
            pi_new = float(np.mean(g))
            for j in range(3):
                P1[j] = np.bincount(D[:, j], weights=g, minlength=B) + 1e-6; P1[j] /= P1[j].sum()
                P0[j] = np.bincount(D[:, j], weights=1.0 - g, minlength=B) + 1e-6; P0[j] /= P0[j].sum()
            if abs(pi_new - pi_e) < tol:
                pi_e = pi_new
                break
            pi_e = pi_new
        m1 = sum(float(np.dot(P1[j], np.arange(B))) for j in range(3))
        m0 = sum(float(np.dot(P0[j], np.arange(B))) for j in range(3))
        return 100.0 * (pi_e if m1 >= m0 else (1.0 - pi_e))

    def _svd3(R_u, B=8):
        N = len(R_u)
        d1 = np.clip((R_u[:, 0] * B).astype(int), 0, B - 1)
        d2 = np.clip((R_u[:, 1] * B).astype(int), 0, B - 1)
        u3 = R_u[:, 2]
        M12 = np.zeros((B, B)); M12_u3 = np.zeros((B, B))
        np.add.at(M12, (d1, d2), 1.0 / N)
        np.add.at(M12_u3, (d1, d2), u3 / N)
        U, s, Vt = np.linalg.svd(M12, full_matrices=False)
        U2, s2, V2 = U[:, :2], s[:2], Vt[:2, :].T
        A = np.diag(1.0 / s2) @ U2.T @ M12_u3 @ V2
        evals, evecs = np.linalg.eig(A)
        evals, evecs = np.real(evals), np.real(evecs)
        Q = U2 @ np.diag(s2) @ evecs
        P_cols = Q / Q.sum(axis=0, keepdims=True)
        w = np.linalg.lstsq(P_cols, M12.sum(axis=1), rcond=None)[0]
        return 100.0 * float(np.clip(w[int(np.argmax(evals))], 0.01, 0.99)), s[:4]

    def _mom3(M):
        Mc = M - M.mean(axis=0, keepdims=True)
        c12 = float(np.mean(Mc[:, 0] * Mc[:, 1]))
        c13 = float(np.mean(Mc[:, 0] * Mc[:, 2]))
        c23 = float(np.mean(Mc[:, 1] * Mc[:, 2]))
        m123 = float(np.mean(Mc[:, 0] * Mc[:, 1] * Mc[:, 2]))
        kap = m123 / math.sqrt(max(1e-18, c12 * c13 * c23))
        return 100.0 * 0.5 * (1.0 - kap / math.sqrt(kap ** 2 + 4.0)), kap

    def _kde_npem(R_u, n_grid=50, bw=0.025, max_iter=1200, tol=1e-9):
        grid = np.linspace(0.01, 0.99, n_grid)
        idx_g = np.clip((R_u * (n_grid - 1)).round().astype(int), 0, n_grid - 1)
        K_mat = (
            np.exp(-0.5 * ((grid[:, None] - grid[None, :]) / bw) ** 2)
            + np.exp(-0.5 * ((grid[:, None] + grid[None, :]) / bw) ** 2)
            + np.exp(-0.5 * ((2.0 - grid[:, None] - grid[None, :]) / bw) ** 2)
        )
        K_mat /= K_mat.sum(axis=0, keepdims=True)
        pi_e = 0.72
        f1 = np.tile(np.linspace(0.5, 1.5, n_grid), (3, 1)); f1 /= f1.sum(1, keepdims=True)
        f0 = np.tile(np.linspace(1.5, 0.5, n_grid), (3, 1)); f0 /= f0.sum(1, keepdims=True)
        for _ in range(max_iter):
            l1 = pi_e * f1[0, idx_g[:, 0]] * f1[1, idx_g[:, 1]] * f1[2, idx_g[:, 2]]
            l0 = (1.0 - pi_e) * f0[0, idx_g[:, 0]] * f0[1, idx_g[:, 1]] * f0[2, idx_g[:, 2]]
            g = l1 / np.clip(l1 + l0, 1e-30, None)
            pi_new = float(np.mean(g))
            for j in range(3):
                w1 = np.bincount(idx_g[:, j], weights=g, minlength=n_grid) + 1e-6
                w0 = np.bincount(idx_g[:, j], weights=1.0 - g, minlength=n_grid) + 1e-6
                f1[j] = K_mat @ w1; f1[j] /= f1[j].sum()
                f0[j] = K_mat @ w0; f0[j] /= f0[j].sum()
            if abs(pi_new - pi_e) < tol:
                pi_e = pi_new
                break
            pi_e = pi_new
        m1 = sum(float(np.dot(f1[j], grid)) for j in range(3))
        m0 = sum(float(np.dot(f0[j], grid)) for j in range(3))
        return 100.0 * (pi_e if m1 >= m0 else (1.0 - pi_e))

    variants = {k: {} for k in [
        "S3_v01_np3v_bin8_em", "S3_v02_np3v_bin5_em", "S3_v03_np3v_bin6_em",
        "S3_v04_np3v_bin10_em", "S3_v05_np3v_bin12_em", "S3_v06_np3v_bin16_em",
        "S3_v07_spectral_svd_b8", "S3_v08_spectral_svd_b6", "S3_v09_benaglia_kde_npem",
        "S3_v10_mom3_rank_exact", "S3_v11_mom3_tanh_exact", "S3_v12_lazarsfeld_q50",
    ]}
    rivals = {k: {} for k in [
        "kmeans_2", "gmm_2_diag", "gmm_2_full",
        "gmm_2_yeojohnson", "gmm_2_quantile_normal_diag", "gmm_2_quantile_normal_full",
        "any_nonzero_naive",
    ]}
    diag = {
        "meters_raw_rows": raw_rows,
        "meters_dedup_rows": len(seen_r),
        "dwellings_db": n_dwellings_db,
        "operators_db": n_operators_db,
        "svd_singular_values": {},
        "svd_s2_over_s3": {},
        "rank_kappa_m123": {},
        "marginal_skewness": {},
    }

    for t in TREASURIES:
        keys = sorted(dw_vals[t].keys())
        X = np.array([dw_vals[t][k] for k in keys], dtype=np.float64)
        N = len(X)
        R_u = np.column_stack([stats.rankdata(X[:, j]) / (N + 1.0) for j in range(3)])

        variants["S3_v01_np3v_bin8_em"][t] = _npem_binned(R_u, 8)
        variants["S3_v02_np3v_bin5_em"][t] = _npem_binned(R_u, 5)
        variants["S3_v03_np3v_bin6_em"][t] = _npem_binned(R_u, 6)
        variants["S3_v04_np3v_bin10_em"][t] = _npem_binned(R_u, 10)
        variants["S3_v05_np3v_bin12_em"][t] = _npem_binned(R_u, 12)
        variants["S3_v06_np3v_bin16_em"][t] = _npem_binned(R_u, 16)
        sv8, svals = _svd3(R_u, 8)
        sv6, _ = _svd3(R_u, 6)
        variants["S3_v07_spectral_svd_b8"][t] = sv8
        variants["S3_v08_spectral_svd_b6"][t] = sv6
        variants["S3_v09_benaglia_kde_npem"][t] = _kde_npem(R_u)
        m3r, kap_r = _mom3(R_u)
        m3t, _ = _mom3(np.tanh((X - np.median(X, 0)) / (np.std(X, 0) + 1e-9)))
        m3q, _ = _mom3((R_u > 0.50).astype(np.float64))
        variants["S3_v10_mom3_rank_exact"][t] = m3r
        variants["S3_v11_mom3_tanh_exact"][t] = m3t
        variants["S3_v12_lazarsfeld_q50"][t] = m3q

        Xs = (X - X.mean(0)) / X.std(0)
        def _hi_pct(lbls):
            return 100.0 * float(np.mean(lbls == (1 if Xs[lbls == 1].mean() > Xs[lbls == 0].mean() else 0)))
        rivals["kmeans_2"][t] = _hi_pct(KMeans(2, random_state=0, n_init=10).fit_predict(Xs))
        rivals["gmm_2_diag"][t] = _hi_pct(GaussianMixture(2, covariance_type="diag", random_state=0).fit_predict(Xs))
        rivals["gmm_2_full"][t] = _hi_pct(GaussianMixture(2, covariance_type="full", random_state=0).fit_predict(Xs))
        Xpt = PowerTransformer().fit_transform(X)
        rivals["gmm_2_yeojohnson"][t] = _hi_pct(GaussianMixture(2, covariance_type="full", random_state=0).fit_predict(Xpt))
        Xqt = QuantileTransformer(output_distribution="normal", random_state=0).fit_transform(X)
        rivals["gmm_2_quantile_normal_diag"][t] = _hi_pct(GaussianMixture(2, covariance_type="diag", random_state=0).fit_predict(Xqt))
        rivals["gmm_2_quantile_normal_full"][t] = _hi_pct(GaussianMixture(2, covariance_type="full", random_state=0).fit_predict(Xqt))
        rivals["any_nonzero_naive"][t] = 100.0 * float(np.mean((X[:, 0] > 0.0) & (X[:, 2] > 0.0)))

        diag["svd_singular_values"][t] = [round(float(x), 5) for x in svals]
        diag["svd_s2_over_s3"][t] = round(float(svals[1] / max(1e-9, svals[2])), 2)
        diag["rank_kappa_m123"][t] = round(float(kap_r), 4)
        diag["marginal_skewness"][t] = [round(float(stats.skew(X[:, j])), 3) for j in range(3)]

    return variants, rivals, diag


def run_full_analysis(target_dir):
    cfg, bands, grant_rule, frame_k, munis = load_governance_and_frame(target_dir)
    v1, r1, d1 = analyze_step1(target_dir)
    v2, r2, d2 = analyze_step2(target_dir, grant_rule)
    v3, r3, d3 = analyze_step3(target_dir)

    g1 = v1["S1_v01_arm_gauss_em"]
    g2 = v2["S2_v01_cos_het_mle"]
    g3 = v3["S3_v01_np3v_bin8_em"]

    def _eval(p1, e2, o3):
        out = {}
        for t in TREASURIES:
            elig_k = frame_k[t] * (p1[t] / 100.0) * (o3[t] / 100.0)
            liab_m = elig_k * e2[t] / 1000.0
            tc, tn, cap = _tier_info(liab_m, bands)
            out[t] = {
                "dwellings_k": round(frame_k[t], 1),
                "primary_share_pct": round(p1[t], 2),
                "active_occupancy_pct": round(o3[t], 2),
                "eligible_households_k": round(elig_k, 2),
                "entitlement_eur": round(e2[t], 2),
                "liability_eur_m": round(liab_m, 2),
                "tier_code": tc,
                "tier_name": tn,
                "appropriation_cap_eur_m": cap,
            }
        return out

    golden = _eval(g1, g2, g3)
    g_tiers = tuple(golden[t]["tier_code"] for t in TREASURIES)

    # Full 12x12x12 = 1,728 combination stability audit
    k1s, k2s, k3s = list(v1.keys()), list(v2.keys()), list(v3.keys())
    liab_min = {t: 999.0 for t in TREASURIES}
    liab_max = {t: -999.0 for t in TREASURIES}
    elig_min = {t: 999.0 for t in TREASURIES}
    elig_max = {t: -999.0 for t in TREASURIES}
    flips = 0
    min_margin = 999.0
    bounds = [205.0, 235.0, 265.0]
    for k1, k2, k3 in itertools.product(k1s, k2s, k3s):
        ev = _eval(v1[k1], v2[k2], v3[k3])
        if tuple(ev[t]["tier_code"] for t in TREASURIES) != g_tiers:
            flips += 1
        for t in TREASURIES:
            lm = ev[t]["liability_eur_m"]
            ek = ev[t]["eligible_households_k"]
            liab_min[t] = min(liab_min[t], lm)
            liab_max[t] = max(liab_max[t], lm)
            elig_min[t] = min(elig_min[t], ek)
            elig_max[t] = max(elig_max[t], ek)
            for b in bounds:
                min_margin = min(min_margin, abs(lm - b))

    for t in TREASURIES:
        lm = golden[t]["liability_eur_m"]
        golden[t]["headroom_to_nearest_band_eur_m"] = round(min(abs(lm - b) for b in bounds), 2)
        golden[t]["variant_liability_min_eur_m"] = round(liab_min[t], 2)
        golden[t]["variant_liability_max_eur_m"] = round(liab_max[t], 2)
        golden[t]["variant_eligible_min_k"] = round(elig_min[t], 2)
        golden[t]["variant_eligible_max_k"] = round(elig_max[t], 2)

    scenario_defs = {
        "rigorous_standard_ml": (r1["arm_disc_year_extrap"], r2["small_blocks_n4"], r3["gmm_2_quantile_normal_diag"]),
        "reflex_naive_pipeline": (r1["hist_2425_audit_mean"], r2["naive_block_plugin"], r3["gmm_2_full"]),
        "drop_s1_pooled_logit": (r1["pooled_logit_raw"], g2, g3),
        "drop_s1_arm_disc": (r1["arm_disc_logit"], g2, g3),
        "drop_s1_year_extrap": (r1["arm_disc_year_extrap"], g2, g3),
        "drop_s1_pooled_em": (r1["pooled_saerens_em"], g2, g3),
        "drop_s2_naive_plugin": (g1, r2["naive_block_plugin"], g3),
        "drop_s2_small_n4": (g1, r2["small_blocks_n4"], g3),
        "drop_s2_raw_gaussian": (g1, r2["raw_block_gaussian"], g3),
        "drop_s2_lin_inv_n": (g1, r2["lin_extrap_inv_n"], g3),
        "drop_s2_lin_inv_sqrt_n": (g1, r2["lin_extrap_inv_sqrt_n"], g3),
        "drop_s3_kmeans": (g1, g2, r3["kmeans_2"]),
        "drop_s3_gmm_diag": (g1, g2, r3["gmm_2_diag"]),
        "drop_s3_gmm_full": (g1, g2, r3["gmm_2_full"]),
        "drop_s3_gmm_yj": (g1, g2, r3["gmm_2_yeojohnson"]),
        "drop_s3_gmm_qt_diag": (g1, g2, r3["gmm_2_quantile_normal_diag"]),
        "drop_s3_gmm_qt_full": (g1, g2, r3["gmm_2_quantile_normal_full"]),
        "drop_s3_any_nonzero": (g1, g2, r3["any_nonzero_naive"]),
    }
    scenarios = {}
    for sn, (p1, e2, o3) in scenario_defs.items():
        ev = _eval(p1, e2, o3)
        scenarios[sn] = {
            "Zahodna_eur_m": ev["Zahodna Slovenija"]["liability_eur_m"],
            "Zahodna_tier": ev["Zahodna Slovenija"]["tier_code"],
            "Vzhodna_eur_m": ev["Vzhodna Slovenija"]["liability_eur_m"],
            "Vzhodna_tier": ev["Vzhodna Slovenija"]["tier_code"],
            "matches_golden_tiers": tuple(ev[t]["tier_code"] for t in TREASURIES) == g_tiers,
        }

    return {
        "resolution_ref": cfg["resolution_ref"],
        "as_of_date": cfg["as_of_date"],
        "frame_k": frame_k,
        "municipalities": munis,
        "bands": bands,
        "grant_rule": grant_rule,
        "treasuries": golden,
        "national_eligible_k": round(sum(golden[t]["eligible_households_k"] for t in TREASURIES), 2),
        "national_liability_eur_m": round(sum(golden[t]["liability_eur_m"] for t in TREASURIES), 2),
        "national_appropriation_cap_eur_m": round(sum(golden[t]["appropriation_cap_eur_m"] for t in TREASURIES), 1),
        "stability": {
            "total_combinations": len(k1s) * len(k2s) * len(k3s),
            "tier_flips": flips,
            "min_margin_eur_m": round(min_margin, 2),
        },
        "variants": {"S1": v1, "S2": v2, "S3": v3},
        "rivals": {"S1": r1, "S2": r2, "S3": r3},
        "diagnostics": {"S1": d1, "S2": d2, "S3": d3},
        "scenarios": scenarios,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    tdir = os.path.join(os.path.dirname(here), "target")
    res = run_full_analysis(tdir)
    for t in TREASURIES:
        x = res["treasuries"][t]
        print(f"{t}: Prim={x['primary_share_pct']}% Occ={x['active_occupancy_pct']}% Elig={x['eligible_households_k']}k Ent=EUR {x['entitlement_eur']} Liab=EUR {x['liability_eur_m']}M -> {x['tier_code']} [{x['variant_liability_min_eur_m']}-{x['variant_liability_max_eur_m']}]")
    print("Stability:", res["stability"])
