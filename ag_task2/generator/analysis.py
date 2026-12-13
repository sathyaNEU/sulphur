#!/usr/bin/env python3
"""Pure file-based analytical engine for ag_task2 v7 HLE.

Reads ONLY the shipped input files in target/ (JSON, XLSX, CSV, TSV, SQLITE) - zero imports from core.py!
Reconstructs all 3 independent HLE steps, all 12 consistent variants per step (36 total, 1,728 combinations),
all 25 rival/shortcut scenarios, and all disjoint non-target empirical verification diagnostics.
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
from scipy import optimize, special, stats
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


def _count_modes(arr, bins=30):
    lo, hi = np.quantile(arr, 0.01), np.quantile(arr, 0.99)
    hist, _ = np.histogram(arr[(arr >= lo) & (arr <= hi)], bins=bins)
    sm = np.convolve(hist.astype(float), [0.25, 0.5, 0.25], mode="same")
    pk = float(sm.max())
    return sum(1 for i in range(1, len(sm) - 1) if sm[i] > sm[i - 1] and sm[i] >= sm[i + 1] and sm[i] > 0.15 * pk)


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
# STEP 1: PrimaryShare_r (%) - Two-channel signs-of-life prior-shift deconvolution
# ==============================================================================
def analyze_step1(target_dir):
    aud_raw = 0
    seen_a = set()
    aud = {
        2024: {t: {"X": [], "y": [], "ch": []} for t in TREASURIES},
        2025: {t: {"X": [], "y": [], "ch": []} for t in TREASURIES},
    }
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
    X_aud = np.vstack([X24, X25])
    y_aud = np.concatenate([y24, y25])
    ch_aud = np.concatenate([c24, c25])

    def _fit_gp(X, y, ch=None, shared_cov=False, trim_q=0.0):
        params = {}
        arms = (0, 1) if ch is not None else (-1,)
        for c in arms:
            mc = (ch == c) if ch is not None else np.ones(len(y), dtype=bool)
            Xc, yc = X[mc], y[mc]
            if trim_q > 0.0:
                Xc = np.clip(Xc, np.quantile(Xc, trim_q, axis=0), np.quantile(Xc, 1.0 - trim_q, axis=0))
            mu0, mu1 = Xc[yc == 0].mean(0), Xc[yc == 1].mean(0)
            c0 = np.cov(Xc[yc == 0], rowvar=False) + 1e-4 * np.eye(3)
            c1 = np.cov(Xc[yc == 1], rowvar=False) + 1e-4 * np.eye(3)
            if shared_cov:
                n0, n1 = int((yc == 0).sum()), int((yc == 1).sum())
                cp = ((n0 - 1) * c0 + (n1 - 1) * c1) / max(1, n0 + n1 - 2)
                c0 = c1 = cp
            params[c] = (mu0, c0, mu1, c1)
        return params

    def _loglr_gp(X, ch, gp):
        if -1 in gp:
            mu0, c0, mu1, c1 = gp[-1]
            return _mvnorm_logpdf(X, mu1, c1) - _mvnorm_logpdf(X, mu0, c0)
        ll = np.empty(len(X), dtype=np.float64)
        for c in (0, 1):
            m = ch == c
            if np.any(m):
                mu0, c0, mu1, c1 = gp[c]
                ll[m] = _mvnorm_logpdf(X[m], mu1, c1) - _mvnorm_logpdf(X[m], mu0, c0)
        return ll

    p_qda = _fit_gp(X_aud, y_aud, ch_aud)
    p_lda = _fit_gp(X_aud, y_aud, ch_aud, shared_cov=True)
    p_trim = _fit_gp(X_aud, y_aud, ch_aud, trim_q=0.01)
    p_25 = _fit_gp(X25, y25, c25)
    p_24 = _fit_gp(X24, y24, c24)
    p_24_pool = _fit_gp(X24, y24, None)
    p_shrunk = {}
    for c in (0, 1):
        mu0, c0, mu1, c1 = p_qda[c]
        p_shrunk[c] = (
            mu0,
            0.90 * c0 + 0.10 * np.diag(np.diag(c0)),
            mu1,
            0.90 * c1 + 0.10 * np.diag(np.diag(c1)),
        )

    betas_log, betas_prb, pi_aud_c = {}, {}, {}
    for c in (0, 1):
        mc = ch_aud == c
        Xc = np.column_stack([np.ones(int(mc.sum())), X_aud[mc]])
        betas_log[c] = _fit_logit(Xc, y_aud[mc])
        betas_prb[c] = _fit_probit(Xc, y_aud[mc])
        pi_aud_c[c] = float(np.mean(y_aud[mc]))
    beta_pool = _fit_logit(np.column_stack([np.ones(len(y_aud)), X_aud]), y_aud)
    pi_aud_all = float(np.mean(y_aud))

    # Disjoint non-target diagnostic: arm rotation angle & 2024->2025 transfer MAE
    v0 = p_lda[0][2] - p_lda[0][0]
    v1 = p_lda[1][2] - p_lda[1][0]
    arm_rot_deg = math.degrees(math.acos(float(np.clip(np.dot(v0, v1) / (np.linalg.norm(v0) * np.linalg.norm(v1)), -1.0, 1.0))))
    b24_arm = {}
    for c in (0, 1):
        mc = c24 == c
        b24_arm[c] = _fit_logit(np.column_stack([np.ones(int(mc.sum())), X24[mc]]), y24[mc])
    err_arm_em, err_arm_disc, err_pool_em = [], [], []
    for t in TREASURIES:
        yt25 = 100.0 * (1.0 - float(np.mean(aud[2025][t]["y"])))
        Xt25, ct25 = aud[2025][t]["X"], aud[2025][t]["ch"]
        err_arm_em.append(abs(100.0 * (1.0 - _em_prior_from_loglr(_loglr_gp(Xt25, ct25, p_24))) - yt25))
        err_pool_em.append(abs(100.0 * (1.0 - _em_prior_from_loglr(_loglr_gp(Xt25, ct25, p_24_pool))) - yt25))
        pa = np.empty(len(Xt25))
        for c in (0, 1):
            mc = ct25 == c
            if np.any(mc):
                pa[mc] = _sigmoid(np.column_stack([np.ones(int(mc.sum())), Xt25[mc]]) @ b24_arm[c])
        err_arm_disc.append(abs(100.0 * (1.0 - float(np.mean(pa))) - yt25))

    variants = {k: {} for k in [
        "S1_v01_arm_gauss_em", "S1_v02_arm_lda_em", "S1_v03_arm_saerens_logit_em",
        "S1_v04_arm_bbse_soft", "S1_v05_arm_bbse_hard", "S1_v06_arm_probit_em",
        "S1_v07_arm_shrunk_em", "S1_v08_arm_mlls_newton", "S1_v09_arm_2025_only_em",
        "S1_v10_arm_2024_only_em", "S1_v11_arm_trimmed_em", "S1_v12_arm_proj_hist_em",
    ]}
    rivals = {k: {} for k in [
        "hist_2425_audit_mean", "pooled_logit_raw", "arm_disc_logit_2025",
        "arm_disc_logit_pooled", "arm_disc_year_extrap", "pooled_saerens_em",
    ]}

    for t in TREASURIES:
        X26, ch26 = reg26[t]["X"], reg26[t]["ch"]
        ll_qda = _loglr_gp(X26, ch26, p_qda)
        ll_lda = _loglr_gp(X26, ch26, p_lda)
        ll_shrunk = _loglr_gp(X26, ch26, p_shrunk)
        ll_25 = _loglr_gp(X26, ch26, p_25)
        ll_24 = _loglr_gp(X26, ch26, p_24)
        ll_trim = _loglr_gp(X26, ch26, p_trim)

        variants["S1_v01_arm_gauss_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_qda))
        variants["S1_v02_arm_lda_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_lda))
        variants["S1_v07_arm_shrunk_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_shrunk))
        variants["S1_v08_arm_mlls_newton"][t] = 100.0 * (1.0 - _mlls_newton_from_loglr(ll_qda))
        variants["S1_v09_arm_2025_only_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_25))
        variants["S1_v10_arm_2024_only_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_24))
        variants["S1_v11_arm_trimmed_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_trim))

        ll_s = np.empty(len(X26))
        ll_p = np.empty(len(X26))
        for c in (0, 1):
            m = ch26 == c
            Xc = np.column_stack([np.ones(int(m.sum())), X26[m]])
            ps = np.clip(_sigmoid(Xc @ betas_log[c]), 1e-6, 1.0 - 1e-6)
            ll_s[m] = np.log(ps / (1.0 - ps)) - math.log(pi_aud_c[c] / (1.0 - pi_aud_c[c]))
            pp = np.clip(stats.norm.cdf(Xc @ betas_prb[c]), 1e-6, 1.0 - 1e-6)
            ll_p[m] = np.log(pp / (1.0 - pp)) - math.log(pi_aud_c[c] / (1.0 - pi_aud_c[c]))
        variants["S1_v03_arm_saerens_logit_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_s))
        variants["S1_v06_arm_probit_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_p))

        pi_bb_s, pi_bb_h = 0.0, 0.0
        for c in (0, 1):
            mc_a, mc_t = (ch_aud == c), (ch26 == c)
            w_c = float(np.mean(mc_t))
            pa = _sigmoid(np.column_stack([np.ones(int(mc_a.sum())), X_aud[mc_a]]) @ betas_log[c])
            pt = _sigmoid(np.column_stack([np.ones(int(mc_t.sum())), X26[mc_t]]) @ betas_log[c])
            m0_s, m1_s = float(np.mean(pa[y_aud[mc_a] == 0])), float(np.mean(pa[y_aud[mc_a] == 1]))
            pi_bb_s += w_c * float(np.clip((float(np.mean(pt)) - m0_s) / max(1e-6, m1_s - m0_s), 0.005, 0.95))
            m0_h, m1_h = float(np.mean(pa[y_aud[mc_a] == 0] > 0.35)), float(np.mean(pa[y_aud[mc_a] == 1] > 0.35))
            pi_bb_h += w_c * float(np.clip((float(np.mean(pt > 0.35)) - m0_h) / max(1e-6, m1_h - m0_h), 0.005, 0.95))
        variants["S1_v04_arm_bbse_soft"][t] = 100.0 * (1.0 - pi_bb_s)
        variants["S1_v05_arm_bbse_hard"][t] = 100.0 * (1.0 - pi_bb_h)

        ll_h = np.empty(len(X26))
        for c in (0, 1):
            mu0, c0, mu1, _ = p_lda[c]
            w_lda = np.linalg.solve(c0, mu1 - mu0)
            mc_a, mc_t = (ch_aud == c), (ch26 == c)
            sa, st_ = X_aud[mc_a] @ w_lda, X26[mc_t] @ w_lda
            edges = np.quantile(sa, np.linspace(0.0, 1.0, 21))
            edges[0], edges[-1] = -1e9, 1e9
            h0, _ = np.histogram(sa[y_aud[mc_a] == 0], bins=edges)
            h1, _ = np.histogram(sa[y_aud[mc_a] == 1], bins=edges)
            p0 = (h0 + 1.0) / (h0.sum() + len(h0))
            p1 = (h1 + 1.0) / (h1.sum() + len(h1))
            bi = np.clip(np.digitize(st_, edges) - 1, 0, len(h0) - 1)
            ll_h[mc_t] = np.log(p1[bi] / p0[bi])
        variants["S1_v12_arm_proj_hist_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_h))

        # Rivals
        y_t_hist = np.concatenate([aud[2024][t]["y"], aud[2025][t]["y"]])
        rivals["hist_2425_audit_mean"][t] = 100.0 * (1.0 - float(np.mean(y_t_hist)))
        pr_pool = _sigmoid(np.column_stack([np.ones(len(X26)), X26]) @ beta_pool)
        rivals["pooled_logit_raw"][t] = 100.0 * (1.0 - float(np.mean(pr_pool)))

        pr_25, pr_arm_p, pr_yr_ext = np.empty(len(X26)), np.empty(len(X26)), np.empty(len(X26))
        X25_t, y25_t, ch25_t = aud[2025][t]["X"], aud[2025][t]["y"], aud[2025][t]["ch"]
        Xt_all = np.vstack([aud[2024][t]["X"], aud[2025][t]["X"]])
        yt_all = np.concatenate([aud[2024][t]["y"], aud[2025][t]["y"]])
        cht_all = np.concatenate([aud[2024][t]["ch"], aud[2025][t]["ch"]])
        yrt_all = np.concatenate([np.zeros(len(aud[2024][t]["y"])), np.ones(len(aud[2025][t]["y"]))])
        for c in (0, 1):
            m = ch26 == c
            Xc26 = np.column_stack([np.ones(int(m.sum())), X26[m]])
            m25 = ch25_t == c
            b25 = _fit_logit(np.column_stack([np.ones(int(m25.sum())), X25_t[m25]]), y25_t[m25])
            pr_25[m] = _sigmoid(Xc26 @ b25)
            pr_arm_p[m] = _sigmoid(Xc26 @ betas_log[c])
            mt = cht_all == c
            byr = _fit_logit(np.column_stack([np.ones(int(mt.sum())), Xt_all[mt], yrt_all[mt]]), yt_all[mt])
            pr_yr_ext[m] = _sigmoid(np.column_stack([Xc26, np.full(int(m.sum()), 2.0)]) @ byr)
        rivals["arm_disc_logit_2025"][t] = 100.0 * (1.0 - float(np.mean(pr_25)))
        rivals["arm_disc_logit_pooled"][t] = 100.0 * (1.0 - float(np.mean(pr_arm_p)))
        rivals["arm_disc_year_extrap"][t] = 100.0 * (1.0 - float(np.mean(pr_yr_ext)))
        ll_p_em = np.log(np.clip(pr_pool, 1e-6, 1.0 - 1e-6) / np.clip(1.0 - pr_pool, 1e-6, 1.0 - 1e-6)) - math.log(pi_aud_all / (1.0 - pi_aud_all))
        rivals["pooled_saerens_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_p_em))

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
# STEP 2: Entitlement_r (EUR/hh) - Non-Gaussian n-fold CF deconvolution
# ==============================================================================
def _nig_params_from_moments(mu_mean, sd_w, rho, dg):
    g = math.sqrt(dg / (1.0 - rho ** 2)) / sd_w
    al = g / math.sqrt(1.0 - rho ** 2)
    be = rho * al
    dl = dg / g
    mu_loc = mu_mean - dl * be / g
    return al, be, dl, mu_loc, g


def _nig_plus_normal_cdf(x, alpha, beta, delta, mu_loc, tau):
    g = math.sqrt(alpha ** 2 - beta ** 2)
    t = np.linspace(1e-6, 0.0045, 4500)
    z = alpha ** 2 - (beta + 1j * t) ** 2
    cf = np.exp(1j * t * mu_loc - 0.5 * (tau ** 2) * (t ** 2) + delta * (g - np.sqrt(z)))
    integrand = np.imag(np.exp(-1j * t * x) * cf) / t
    return float(np.clip(0.5 - (1.0 / math.pi) * np.trapezoid(integrand, t), 1e-6, 1.0 - 1e-6))


def _eval_density_fft(xs, cf_func, center, half_width=150000.0, M=1024):
    dx = 2.0 * half_width / M
    dt_ = math.pi / half_width
    k = np.arange(M)
    t = (k - M / 2.0) * dt_
    x_grid = center - half_width + k * dx
    cf_vals = cf_func(t)
    phase = np.exp(-1j * t * (center - half_width))
    vals = np.fft.fft(cf_vals * phase)
    sign_alt = np.exp(1j * (M / 2.0) * dt_ * k * dx)
    pdf = np.maximum(np.real(vals * sign_alt) * (dt_ / (2.0 * math.pi)), 1e-300)
    return np.interp(xs, x_grid, pdf, left=1e-300, right=1e-300)


def _fit_gauss_cos_mle(n_b, x_bar):
    def nll(th):
        mu_g, lt, ls = th
        v = math.exp(2.0 * lt) + math.exp(2.0 * ls) / n_b
        return 0.5 * float(np.sum(np.log(2.0 * math.pi * v) + ((x_bar - mu_g) ** 2) / v))
    res = optimize.minimize(nll, [float(np.mean(x_bar)), math.log(2500.0), math.log(10000.0)], method="BFGS")
    return float(res.x[0]), math.exp(float(res.x[1])), math.exp(float(res.x[2])), float(res.fun)


def _wls_cumulants(n_b, x_bar):
    sizes = np.sort(np.unique(n_b))
    k2_b, k3_b, k4_b, cnt_b = [], [], [], []
    for n in sizes:
        sub = x_bar[n_b == n]
        k2_b.append(float(np.var(sub, ddof=1)))
        k3_b.append(float(stats.kstat(sub, 3)))
        k4_b.append(float(stats.kstat(sub, 4)))
        cnt_b.append(len(sub))
    k2_b = np.array(k2_b); k3_b = np.array(k3_b); k4_b = np.array(k4_b); cnt_b = np.array(cnt_b, float)
    inv_n = 1.0 / sizes.astype(float)
    w2 = cnt_b / (2.0 * np.maximum(k2_b, 1.0) ** 2)
    b2 = np.linalg.lstsq(np.column_stack([np.ones_like(inv_n), inv_n]) * np.sqrt(w2)[:, None], k2_b * np.sqrt(w2), rcond=None)[0]
    tau2 = max(1e4, float(b2[0]))
    sig2 = max(1e5, float(b2[1]))
    w3 = cnt_b / (6.0 * np.maximum(k2_b, 1.0) ** 3)
    k3_w = float(np.sum(w3 * (inv_n ** 2) * k3_b) / np.sum(w3 * (inv_n ** 4)))
    w4 = cnt_b / (24.0 * np.maximum(k2_b, 1.0) ** 4)
    k4_w = max(1.0, float(np.sum(w4 * (inv_n ** 3) * k4_b) / np.sum(w4 * (inv_n ** 6))))
    r2_var = float(np.corrcoef(inv_n, k2_b)[0, 1] ** 2)
    r2_k3 = float(np.corrcoef(inv_n ** 2, k3_b)[0, 1] ** 2)
    return math.sqrt(tau2), math.sqrt(sig2), k3_w, k4_w, r2_var, r2_k3


def _nig_params_from_4cumulants(sd_w, k3_w, k4_w):
    sk = float(np.clip(k3_w / (sd_w ** 3), -4.5, 4.5))
    ek = max(1.6 * sk ** 2 + 0.25, float(k4_w / (sd_w ** 4)))
    ratio = max(1.40, ek / max(0.05, sk ** 2))
    rho_sq = min(0.96, 1.0 / (3.0 * (ratio - 4.0 / 3.0)))
    rho = math.copysign(math.sqrt(rho_sq), sk)
    dg = float(np.clip((3.0 * rho / sk) ** 2, 0.25, 25.0))
    return rho, dg


def _fit_nig_nfold_fft_mle(n_b, x_bar, T_CUT, GRANT, M=1024, hh_weight=False, fix_tau=None):
    mu0, tau0, sd0, _ = _fit_gauss_cos_mle(n_b, x_bar)
    _, _, k3_w, k4_w, _, _ = _wls_cumulants(n_b, x_bar)
    rho0, dg0 = _nig_params_from_4cumulants(sd0, k3_w, k4_w)
    sizes = np.sort(np.unique(n_b))
    subs = {int(n): x_bar[n_b == n] for n in sizes}

    def nll(th):
        if fix_tau is not None:
            mu_m, lsd, atrho, ldg = th
            ta = fix_tau
        else:
            mu_m, ltau, lsd, atrho, ldg = th
            ta = math.exp(ltau)
        sw = math.exp(lsd); rh = math.tanh(atrho) * 0.990; d_g = math.exp(ldg)
        if ta < 100.0 or ta > 25000.0 or sw < 500.0 or sw > 40000.0 or d_g < 0.15 or d_g > 50.0:
            return 1e12
        al, be, dl, ml, ga = _nig_params_from_moments(mu_m, sw, rh, d_g)
        tot = 0.0
        for n, sub in subs.items():
            def cf_fn(t):
                ts = t / float(n)
                return np.exp(1j * t * ml - 0.5 * (ta ** 2) * (t ** 2) + n * dl * (ga - np.sqrt(al ** 2 - (be + 1j * ts) ** 2)))
            p = _eval_density_fft(sub, cf_fn, mu_m, half_width=150000.0, M=M)
            w = float(n) / 12.0 if hh_weight else 1.0
            tot -= w * float(np.sum(np.log(p)))
        return tot

    if fix_tau is not None:
        x0 = [mu0, math.log(sd0), math.atanh(np.clip(rho0 / 0.990, -0.98, 0.98)), math.log(dg0)]
    else:
        x0 = [mu0, math.log(tau0), math.log(sd0), math.atanh(np.clip(rho0 / 0.990, -0.98, 0.98)), math.log(dg0)]
    res1 = optimize.minimize(nll, x0, method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 2000})
    res = optimize.minimize(nll, res1.x, method="L-BFGS-B", options={"ftol": 1e-11, "gtol": 1e-6})
    if fix_tau is not None:
        mu_m, lsd, atrho, ldg = res.x
        ta = fix_tau
    else:
        mu_m, ltau, lsd, atrho, ldg = res.x
        ta = math.exp(ltau)
    sw = math.exp(lsd); rh = math.tanh(atrho) * 0.990; d_g = math.exp(ldg)
    al, be, dl, ml, _ = _nig_params_from_moments(mu_m, sw, rh, d_g)
    p_elig = _nig_plus_normal_cdf(T_CUT, al, be, dl, ml, ta)
    return GRANT * p_elig, float(res.fun), (mu_m, ta, sw, rh, d_g, p_elig)


def _fit_nig_ecf(n_b, x_bar, T_CUT, GRANT, t_max=0.00055, n_freq=25):
    mu0, tau0, sd0, _ = _fit_gauss_cos_mle(n_b, x_bar)
    _, _, k3_w, k4_w, _, _ = _wls_cumulants(n_b, x_bar)
    rho0, dg0 = _nig_params_from_4cumulants(sd0, k3_w, k4_w)
    sizes = np.sort(np.unique(n_b))
    t_grid = np.linspace(0.00004, t_max, n_freq)
    emp_cf = {}
    cnts = {}
    for n in sizes:
        sub = x_bar[n_b == n] - mu0
        emp_cf[int(n)] = np.mean(np.exp(1j * np.outer(sub, t_grid)), axis=0)
        cnts[int(n)] = len(sub)

    def loss(th):
        ltau, lsd, atrho, ldg = th
        ta = math.exp(ltau); sw = math.exp(lsd); rh = math.tanh(atrho) * 0.990; d_g = math.exp(ldg)
        if ta < 100.0 or ta > 25000.0 or sw < 500.0 or sw > 40000.0 or d_g < 0.15 or d_g > 50.0:
            return 1e12
        al, be, dl, _, ga = _nig_params_from_moments(0.0, sw, rh, d_g)
        ml0 = -dl * be / ga
        tot = 0.0
        for n in sizes:
            ts = t_grid / float(n)
            psi = 1j * t_grid * ml0 - 0.5 * (ta ** 2) * (t_grid ** 2) + int(n) * dl * (ga - np.sqrt(al ** 2 - (be + 1j * ts) ** 2))
            diff = emp_cf[int(n)] - np.exp(psi)
            tot += cnts[int(n)] * float(np.sum(diff.real ** 2 + diff.imag ** 2))
        return tot

    x0 = [math.log(tau0), math.log(sd0), math.atanh(np.clip(rho0 / 0.990, -0.98, 0.98)), math.log(dg0)]
    res1 = optimize.minimize(loss, x0, method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-7, "maxiter": 2500})
    res = optimize.minimize(loss, res1.x, method="L-BFGS-B", options={"ftol": 1e-12, "gtol": 1e-7})
    ta = math.exp(res.x[0]); sw = math.exp(res.x[1]); rh = math.tanh(res.x[2]) * 0.990; d_g = math.exp(res.x[3])
    al, be, dl, ml, _ = _nig_params_from_moments(mu0, sw, rh, d_g)
    return GRANT * _nig_plus_normal_cdf(T_CUT, al, be, dl, ml, ta)


def _fit_gamma_nfold_fft_mle(n_b, x_bar, T_CUT, GRANT):
    mu0, tau0, _, _ = _fit_gauss_cos_mle(n_b, x_bar)
    _, _, k3_w, _, _, _ = _wls_cumulants(n_b, x_bar)
    sign = 1.0 if k3_w >= 0.0 else -1.0
    sizes = np.sort(np.unique(n_b))
    subs = {int(n): x_bar[n_b == n] for n in sizes}

    def nll(th):
        mu_m, ltau, lk, lsc = th
        ta = math.exp(ltau); kg = math.exp(lk); sc = math.exp(lsc)
        if ta < 100.0 or kg < 0.1 or kg > 60.0 or sc < 200.0 or sc > 80000.0:
            return 1e12
        tot = 0.0
        for n, sub in subs.items():
            def cf_fn(t):
                ts = sign * t / float(n)
                return np.exp(1j * t * (mu_m - sign * kg * sc) - 0.5 * (ta ** 2) * (t ** 2)) * (1.0 - 1j * sc * ts) ** (-n * kg)
            p = _eval_density_fft(sub, cf_fn, mu_m, half_width=150000.0, M=1024)
            tot -= float(np.sum(np.log(p)))
        return tot

    res1 = optimize.minimize(nll, [mu0, math.log(tau0), math.log(0.9), math.log(11000.0)], method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 2000})
    res = optimize.minimize(nll, res1.x, method="L-BFGS-B", options={"ftol": 1e-11, "gtol": 1e-6})
    mu_m, ltau, lk, lsc = res.x
    ta = math.exp(ltau); kg = math.exp(lk); sc = math.exp(lsc)
    t_g = np.linspace(1e-6, 0.0045, 4500)
    cf = np.exp(1j * t_g * (mu_m - sign * kg * sc) - 0.5 * (ta ** 2) * (t_g ** 2)) * (1.0 - 1j * sc * sign * t_g) ** (-kg)
    p_elig = float(np.clip(0.5 - (1.0 / math.pi) * np.trapezoid(np.imag(np.exp(-1j * t_g * T_CUT) * cf) / t_g, t_g), 1e-6, 1.0 - 1e-6))
    return GRANT * p_elig


def _fit_vg_nfold_fft_mle(n_b, x_bar, T_CUT, GRANT):
    mu0, tau0, _, _ = _fit_gauss_cos_mle(n_b, x_bar)
    _, _, k3_w, _, _, _ = _wls_cumulants(n_b, x_bar)
    sign = 1.0 if k3_w >= 0.0 else -1.0
    sizes = np.sort(np.unique(n_b))
    subs = {int(n): x_bar[n_b == n] for n in sizes}

    def nll(th):
        mu_m, ltau, lsig, th_vg, lnu = th
        ta = math.exp(ltau); sv = math.exp(lsig); nu = math.exp(lnu)
        if ta < 100.0 or sv < 500.0 or sv > 35000.0 or nu < 0.05 or nu > 20.0 or abs(th_vg) > 40000.0:
            return 1e12
        tot = 0.0
        for n, sub in subs.items():
            def cf_fn(t):
                ts = t / float(n)
                base = 1.0 - 1j * th_vg * nu * ts + 0.5 * (sv ** 2) * nu * (ts ** 2)
                return np.exp(1j * t * (mu_m - th_vg) - 0.5 * (ta ** 2) * (t ** 2)) * (base ** (-float(n) / nu))
            p = _eval_density_fft(sub, cf_fn, mu_m, half_width=150000.0, M=1024)
            tot -= float(np.sum(np.log(p)))
        return tot

    res1 = optimize.minimize(
        nll,
        [mu0, math.log(tau0), math.log(5500.0), 8000.0 * sign, math.log(1.1)],
        method="Nelder-Mead",
        options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 2000},
    )
    res = optimize.minimize(nll, res1.x, method="L-BFGS-B", options={"ftol": 1e-11, "gtol": 1e-6})
    mu_m, ltau, lsig, th_vg, lnu = res.x
    ta = math.exp(ltau); sv = math.exp(lsig); nu = math.exp(lnu)
    t_g = np.linspace(1e-6, 0.0045, 4500)
    base = 1.0 - 1j * th_vg * nu * t_g + 0.5 * (sv ** 2) * nu * (t_g ** 2)
    cf = np.exp(1j * t_g * (mu_m - th_vg) - 0.5 * (ta ** 2) * (t_g ** 2)) * (base ** (-1.0 / nu))
    p_elig = float(np.clip(0.5 - (1.0 / math.pi) * np.trapezoid(np.imag(np.exp(-1j * t_g * T_CUT) * cf) / t_g, t_g), 1e-6, 1.0 - 1e-6))
    return GRANT * p_elig


def _fit_johnsonsu_4cum(mu_m, tau, sd_w, k3_w, k4_w, T_CUT, GRANT):
    v_tot = tau ** 2 + sd_w ** 2
    sk_t = k3_w / (v_tot ** 1.5)
    ek_t = max(1.8 * sk_t ** 2 + 0.5, k4_w / (v_tot ** 2))
    sign = 1.0 if sk_t >= 0.0 else -1.0
    def err(th):
        a, b = th[0], math.exp(th[1])
        if b < 0.25 or b > 10.0 or abs(a) > 20.0:
            return 1e9
        _, _, s_, k_ = stats.johnsonsu.stats(a, b, moments="mvsk")
        return float((s_ - sk_t) ** 2 + 0.04 * (k_ - ek_t) ** 2)
    rj = optimize.minimize(err, [-1.2 * sign, math.log(1.3)], method="Nelder-Mead")
    a_j, b_j = float(rj.x[0]), math.exp(float(rj.x[1]))
    mj, vj = stats.johnsonsu.stats(a_j, b_j, moments="mv")
    sc_j = math.sqrt(v_tot / float(vj))
    loc_j = mu_m - sc_j * float(mj)
    return GRANT * float(stats.johnsonsu.cdf(T_CUT, a_j, b_j, loc=loc_j, scale=sc_j))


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

    variants = {k: {} for k in [
        "S2_v01_nig_nfold_fft_mle", "S2_v02_nig_nfold_fft_m2048", "S2_v03_nig_ecf_inversion",
        "S2_v04_nig_ecf_wide_grid", "S2_v05_nig_cumulant_mom", "S2_v06_nig_small_blocks_le16",
        "S2_v07_nig_hh_weighted_mle", "S2_v08_nig_trimmed_995", "S2_v09_gamma_nfold_fft_mle",
        "S2_v10_johnsonsu_4cumulant", "S2_v11_vg_nfold_fft_mle", "S2_v12_nig_reml_tau_fixed",
    ]}
    rivals = {k: {} for k in [
        "naive_block_plugin", "small_blocks_n2", "small_blocks_n4", "gauss_cos_mle",
        "lognormal_cos", "skewnormal_cos", "lin_extrap_inv_n",
    ]}
    diag = {
        "blocks_raw_rows": raw_rows,
        "blocks_dedup_rows": len(seen),
        "income_threshold_eur": T_CUT,
        "statutory_grant_eur": GRANT,
        "var_vs_inv_n_r2": {},
        "k3_vs_inv_n2_r2": {},
        "skew_all": {},
        "skew_n2": {},
        "skew_n4": {},
        "skew_w_est": {},
        "delta_ll_nig_vs_gauss": {},
        "fitted_params": {},
        "bin_tables": {},
    }

    for t in TREASURIES:
        n_b = np.array(blk[t]["n_b"], dtype=np.float64)
        x_bar = np.array(blk[t]["x_bar"], dtype=np.float64)

        mu_g, tau_g, sd_g, nll_g = _fit_gauss_cos_mle(n_b, x_bar)
        sd_tot_g = math.hypot(tau_g, sd_g)
        tau_wls, sd_wls, k3_w, k4_w, r2_var, r2_k3 = _wls_cumulants(n_b, x_bar)

        v01, nll_nig, fp = _fit_nig_nfold_fft_mle(n_b, x_bar, T_CUT, GRANT, M=1024)
        v02, _, _ = _fit_nig_nfold_fft_mle(n_b, x_bar, T_CUT, GRANT, M=2048)
        v03 = _fit_nig_ecf(n_b, x_bar, T_CUT, GRANT, t_max=0.00055, n_freq=25)
        v04 = _fit_nig_ecf(n_b, x_bar, T_CUT, GRANT, t_max=0.00080, n_freq=35)
        rho_m, dg_m = _nig_params_from_4cumulants(sd_wls, k3_w, k4_w)
        al_m, be_m, dl_m, ml_m, _ = _nig_params_from_moments(mu_g, sd_wls, rho_m, dg_m)
        v05 = GRANT * _nig_plus_normal_cdf(T_CUT, al_m, be_m, dl_m, ml_m, tau_wls)
        m_le16 = n_b <= 16.0
        v06, _, _ = _fit_nig_nfold_fft_mle(n_b[m_le16], x_bar[m_le16], T_CUT, GRANT, M=1024)
        v07, _, _ = _fit_nig_nfold_fft_mle(n_b, x_bar, T_CUT, GRANT, M=1024, hh_weight=True)
        lo_t, hi_t = np.quantile(x_bar, [0.0025, 0.9975])
        m_tr = (x_bar >= lo_t) & (x_bar <= hi_t)
        v08, _, _ = _fit_nig_nfold_fft_mle(n_b[m_tr], x_bar[m_tr], T_CUT, GRANT, M=1024)
        v09 = _fit_gamma_nfold_fft_mle(n_b, x_bar, T_CUT, GRANT)
        v10 = _fit_johnsonsu_4cum(mu_g, tau_wls, sd_wls, k3_w, k4_w, T_CUT, GRANT)
        v11 = _fit_vg_nfold_fft_mle(n_b, x_bar, T_CUT, GRANT)
        v12, _, _ = _fit_nig_nfold_fft_mle(n_b, x_bar, T_CUT, GRANT, M=1024, fix_tau=tau_wls)

        variants["S2_v01_nig_nfold_fft_mle"][t] = v01
        variants["S2_v02_nig_nfold_fft_m2048"][t] = v02
        variants["S2_v03_nig_ecf_inversion"][t] = v03
        variants["S2_v04_nig_ecf_wide_grid"][t] = v04
        variants["S2_v05_nig_cumulant_mom"][t] = v05
        variants["S2_v06_nig_small_blocks_le16"][t] = v06
        variants["S2_v07_nig_hh_weighted_mle"][t] = v07
        variants["S2_v08_nig_trimmed_995"][t] = v08
        variants["S2_v09_gamma_nfold_fft_mle"][t] = v09
        variants["S2_v10_johnsonsu_4cumulant"][t] = v10
        variants["S2_v11_vg_nfold_fft_mle"][t] = v11
        variants["S2_v12_nig_reml_tau_fixed"][t] = v12

        # Rivals
        rivals["naive_block_plugin"][t] = GRANT * float(np.mean(x_bar < T_CUT))
        rivals["small_blocks_n2"][t] = GRANT * float(np.mean(x_bar[n_b == 2.0] < T_CUT))
        rivals["small_blocks_n4"][t] = GRANT * float(np.mean(x_bar[n_b == 4.0] < T_CUT))
        rivals["gauss_cos_mle"][t] = GRANT * float(stats.norm.cdf((T_CUT - mu_g) / sd_tot_g))
        sig_ln = math.sqrt(math.log(1.0 + (sd_tot_g / max(1000.0, mu_g)) ** 2))
        mu_ln = math.log(max(1000.0, mu_g)) - 0.5 * sig_ln ** 2
        rivals["lognormal_cos"][t] = GRANT * float(stats.norm.cdf((math.log(T_CUT) - mu_ln) / sig_ln))
        sign_sk = 1.0 if k3_w >= 0.0 else -1.0
        a_sn = 15.0 * sign_sk
        d_sn = a_sn / math.sqrt(1.0 + a_sn ** 2)
        sc_sn = sd_tot_g / math.sqrt(1.0 - 2.0 * (d_sn ** 2) / math.pi)
        loc_sn = mu_g - sc_sn * d_sn * math.sqrt(2.0 / math.pi)
        rivals["skewnormal_cos"][t] = GRANT * float(stats.skewnorm.cdf(T_CUT, a_sn, loc=loc_sn, scale=sc_sn))
        sz_u = np.sort(np.unique(n_b))
        p_n = np.array([float(np.mean(x_bar[n_b == sz] < T_CUT)) for sz in sz_u])
        sl, ic = np.polyfit(1.0 / sz_u, p_n, 1)
        rivals["lin_extrap_inv_n"][t] = GRANT * float(np.clip(ic + sl * 1.0, 0.01, 0.99))

        btab = []
        for sz in sz_u:
            xs = x_bar[n_b == sz]
            vb = float(np.var(xs, ddof=1))
            k3s = float(stats.kstat(xs, 3))
            btab.append({
                "n_b": int(sz),
                "inv_n": round(1.0 / float(sz), 5),
                "inv_n2": round(1.0 / (float(sz) ** 2), 6),
                "blocks": len(xs),
                "mean_eur": round(float(np.mean(xs)), 2),
                "sd_eur": round(math.sqrt(vb), 2),
                "skew": round(float(stats.skew(xs)), 4),
                "k3_bn_eur3": round(k3s / 1e9, 4),
                "block_below_cut_pct": round(100.0 * float(np.mean(xs < T_CUT)), 2),
            })

        diag["var_vs_inv_n_r2"][t] = round(r2_var, 5)
        diag["k3_vs_inv_n2_r2"][t] = round(r2_k3, 5)
        diag["skew_all"][t] = round(float(stats.skew(x_bar)), 4)
        diag["skew_n2"][t] = round(float(stats.skew(x_bar[n_b == 2.0])), 4)
        diag["skew_n4"][t] = round(float(stats.skew(x_bar[n_b == 4.0])), 4)
        diag["skew_w_est"][t] = round(float(k3_w / (sd_wls ** 3)), 3)
        diag["delta_ll_nig_vs_gauss"][t] = round(nll_g - nll_nig, 1)
        diag["fitted_params"][t] = {
            "mu_eur": round(fp[0], 2),
            "tau_eur": round(fp[1], 2),
            "sd_w_eur": round(fp[2], 2),
            "sd_tot_eur": round(math.hypot(fp[1], fp[2]), 2),
            "rho": round(fp[3], 4),
            "delta_gamma": round(fp[4], 4),
            "elig_share_pct": round(100.0 * fp[5], 2),
        }
        diag["bin_tables"][t] = btab

    return variants, rivals, diag


# ==============================================================================
# STEP 3: ActiveOcc_r (%) - Un-Gaussianizable physical-units rank-2 3-view tensor
# ==============================================================================
def _npem_binned_3view(R_u, B=8, max_iter=1500, tol=1e-9):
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


def _spectral_svd_3view(R_u, B=8):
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


def _mom3_3view(M):
    Mc = M - M.mean(axis=0, keepdims=True)
    c12 = float(np.mean(Mc[:, 0] * Mc[:, 1]))
    c13 = float(np.mean(Mc[:, 0] * Mc[:, 2]))
    c23 = float(np.mean(Mc[:, 1] * Mc[:, 2]))
    m123 = float(np.mean(Mc[:, 0] * Mc[:, 1] * Mc[:, 2]))
    kap = m123 / math.sqrt(max(1e-18, abs(c12 * c13 * c23)))
    return 100.0 * 0.5 * (1.0 - kap / math.sqrt(kap ** 2 + 4.0)), kap


def _benaglia_kde_npem(R_u, n_grid=60, bw=0.015, max_iter=1200, tol=1e-9):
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


def _bernstein_npem_3view(R_u, deg=24, max_iter=600, tol=1e-8):
    ks = np.arange(deg + 1)
    comb = special.comb(deg, ks) * (deg + 1.0)
    B_views = []
    for j in range(3):
        u = np.clip(R_u[:, j], 1e-5, 1.0 - 1e-5)[:, None]
        B_views.append(comb[None, :] * (u ** ks[None, :]) * ((1.0 - u) ** (deg - ks[None, :])))
    pi_e = 0.72
    w1 = np.tile(np.linspace(0.5, 1.5, deg + 1), (3, 1)); w1 /= w1.sum(1, keepdims=True)
    w0 = np.tile(np.linspace(1.5, 0.5, deg + 1), (3, 1)); w0 /= w0.sum(1, keepdims=True)
    for _ in range(max_iter):
        f1 = [B_views[j] @ w1[j] for j in range(3)]
        f0 = [B_views[j] @ w0[j] for j in range(3)]
        l1 = pi_e * f1[0] * f1[1] * f1[2]
        l0 = (1.0 - pi_e) * f0[0] * f0[1] * f0[2]
        g = l1 / np.clip(l1 + l0, 1e-30, None)
        pi_new = float(np.mean(g))
        for j in range(3):
            r1 = (g / np.clip(f1[j], 1e-30, None)) @ B_views[j]
            w1[j] = np.maximum(w1[j] * r1, 1e-12); w1[j] /= w1[j].sum()
            r0 = ((1.0 - g) / np.clip(f0[j], 1e-30, None)) @ B_views[j]
            w0[j] = np.maximum(w0[j] * r0, 1e-12); w0[j] /= w0[j].sum()
        if abs(pi_new - pi_e) < tol:
            pi_e = pi_new
            break
        pi_e = pi_new
    m1 = sum(float(np.dot(w1[j], (ks + 1.0) / (deg + 2.0))) for j in range(3))
    m0 = sum(float(np.dot(w0[j], (ks + 1.0) / (deg + 2.0))) for j in range(3))
    return 100.0 * (pi_e if m1 >= m0 else (1.0 - pi_e))


def analyze_step3(target_dir):
    conn = sqlite3.connect(os.path.join(target_dir, "municipal_meter_registry_2026.sqlite"))
    cur = conn.cursor()
    cur.execute("""
        SELECT m.meter_id, m.dwelling_id, d.treasury, m.utility_system
        FROM meters m
        JOIN dwellings d ON m.dwelling_id = d.dwelling_id
    """)
    meter_map = {mid: (did, tr_name, usys) for mid, did, tr_name, usys in cur.fetchall()}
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
            slot[sys_idx[usys]] = float(r["annual_consumption_value"])

    variants = {k: {} for k in [
        "S3_v01_np3v_bin8_em", "S3_v02_np3v_bin5_em", "S3_v03_np3v_bin6_em",
        "S3_v04_np3v_bin10_em", "S3_v05_np3v_bin12_em", "S3_v06_np3v_bin16_em",
        "S3_v07_spectral_svd_b8", "S3_v08_spectral_svd_b6", "S3_v09_benaglia_kde_npem",
        "S3_v10_bernstein_npem", "S3_v11_mom3_rank_exact", "S3_v12_lazarsfeld_q50",
    ]}
    rivals = {k: {} for k in [
        "kmeans_2", "gmm_2_raw_diag", "gmm_2_log_diag", "gmm_2_log_full",
        "gmm_2_boxcox_diag", "gmm_2_yeojohnson_diag", "gmm_2_yeojohnson_full",
        "gmm_2_quantile_normal_diag", "gmm_2_quantile_normal_full",
        "gmm_3_log_diag", "gmm_4_log_diag", "any_nonzero_naive",
    ]}
    diag = {
        "meters_raw_rows": raw_rows,
        "meters_dedup_rows": len(seen_r),
        "dwellings_db": n_dwellings_db,
        "operators_db": n_operators_db,
        "svd_singular_values": {},
        "svd_s2_over_s3": {},
        "rank_kappa_m123": {},
        "modes_raw": {},
        "modes_log": {},
        "marginal_means": {},
        "marginal_skewness": {},
    }

    for t in TREASURIES:
        keys = sorted(dw_vals[t].keys())
        X = np.array([dw_vals[t][k] for k in keys], dtype=np.float64)
        lX = np.log(X)
        N = len(X)
        R_u = np.column_stack([stats.rankdata(X[:, j]) / (N + 1.0) for j in range(3)])

        variants["S3_v01_np3v_bin8_em"][t] = _npem_binned_3view(R_u, 8)
        variants["S3_v02_np3v_bin5_em"][t] = _npem_binned_3view(R_u, 5)
        variants["S3_v03_np3v_bin6_em"][t] = _npem_binned_3view(R_u, 6)
        variants["S3_v04_np3v_bin10_em"][t] = _npem_binned_3view(R_u, 10)
        variants["S3_v05_np3v_bin12_em"][t] = _npem_binned_3view(R_u, 12)
        variants["S3_v06_np3v_bin16_em"][t] = _npem_binned_3view(R_u, 16)
        sv8, svals = _spectral_svd_3view(R_u, 8)
        sv6, _ = _spectral_svd_3view(R_u, 6)
        variants["S3_v07_spectral_svd_b8"][t] = sv8
        variants["S3_v08_spectral_svd_b6"][t] = sv6
        variants["S3_v09_benaglia_kde_npem"][t] = _benaglia_kde_npem(R_u, n_grid=60, bw=0.015)
        variants["S3_v10_bernstein_npem"][t] = _bernstein_npem_3view(R_u, deg=24)
        m3r, kap_r = _mom3_3view(R_u)
        m3q, _ = _mom3_3view((R_u > 0.50).astype(np.float64))
        variants["S3_v11_mom3_rank_exact"][t] = m3r
        variants["S3_v12_lazarsfeld_q50"][t] = m3q

        Xs = (X - X.mean(0)) / X.std(0)
        lXs = (lX - lX.mean(0)) / lX.std(0)
        def _hi_w(feat, cov="diag"):
            g = GaussianMixture(2, covariance_type=cov, n_init=3, random_state=0).fit(feat)
            return 100.0 * float(g.weights_[int(np.argmax(g.means_.sum(axis=1)))])
        km_lbl = KMeans(2, random_state=0, n_init=10).fit_predict(lXs)
        rivals["kmeans_2"][t] = 100.0 * float(np.mean(km_lbl == (1 if lXs[km_lbl == 1].mean() > lXs[km_lbl == 0].mean() else 0)))
        rivals["gmm_2_raw_diag"][t] = _hi_w(Xs, "diag")
        rivals["gmm_2_log_diag"][t] = _hi_w(lX, "diag")
        rivals["gmm_2_log_full"][t] = _hi_w(lX, "full")
        Xbc = PowerTransformer(method="box-cox").fit_transform(X)
        rivals["gmm_2_boxcox_diag"][t] = _hi_w(Xbc, "diag")
        Xyj = PowerTransformer(method="yeo-johnson").fit_transform(X)
        rivals["gmm_2_yeojohnson_diag"][t] = _hi_w(Xyj, "diag")
        rivals["gmm_2_yeojohnson_full"][t] = _hi_w(Xyj, "full")
        Xqt = QuantileTransformer(output_distribution="normal", random_state=0).fit_transform(X)
        rivals["gmm_2_quantile_normal_diag"][t] = _hi_w(Xqt, "diag")
        rivals["gmm_2_quantile_normal_full"][t] = _hi_w(Xqt, "full")
        for K, rkey in ((3, "gmm_3_log_diag"), (4, "gmm_4_log_diag")):
            g = GaussianMixture(K, covariance_type="diag", n_init=3, random_state=0).fit(lX)
            w_ord = g.weights_[np.argsort(g.means_.sum(axis=1))]
            rivals[rkey][t] = 100.0 * float(1.0 - w_ord[0])
        rivals["any_nonzero_naive"][t] = 100.0 * float(np.mean((X[:, 0] > 0.0) & (X[:, 1] > 0.0) & (X[:, 2] > 0.0)))

        diag["svd_singular_values"][t] = [round(float(x), 5) for x in svals]
        diag["svd_s2_over_s3"][t] = round(float(svals[1] / max(1e-9, svals[2])), 2)
        diag["rank_kappa_m123"][t] = round(float(kap_r), 4)
        diag["modes_raw"][t] = [_count_modes(X[:, j]) for j in range(3)]
        diag["modes_log"][t] = [_count_modes(lX[:, j]) for j in range(3)]
        diag["marginal_means"][t] = [round(float(X[:, j].mean()), 2) for j in range(3)]
        diag["marginal_skewness"][t] = [round(float(stats.skew(X[:, j])), 3) for j in range(3)]

    return variants, rivals, diag


def run_full_analysis(target_dir):
    cfg, bands, grant_rule, frame_k, munis = load_governance_and_frame(target_dir)
    v1, r1, d1 = analyze_step1(target_dir)
    v2, r2, d2 = analyze_step2(target_dir, grant_rule)
    v3, r3, d3 = analyze_step3(target_dir)

    g1 = v1["S1_v01_arm_gauss_em"]
    g2 = v2["S2_v01_nig_nfold_fft_mle"]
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

    k1s, k2s, k3s = list(v1.keys()), list(v2.keys()), list(v3.keys())
    liab_min = {t: 999.0 for t in TREASURIES}
    liab_max = {t: -999.0 for t in TREASURIES}
    elig_min = {t: 999.0 for t in TREASURIES}
    elig_max = {t: -999.0 for t in TREASURIES}
    flips = 0
    min_margin = 999.0
    bounds = [float(b["max_liability_eur_m_exclusive"]) for b in bands if b["max_liability_eur_m_exclusive"] is not None]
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
        "all_v6_frontier_pipeline": (r1["arm_disc_logit_2025"], r2["gauss_cos_mle"], r3["gmm_2_log_diag"]),
        "reflex_naive_pipeline": (r1["hist_2425_audit_mean"], r2["naive_block_plugin"], r3["gmm_2_raw_diag"]),
        "drop_s1_pooled_logit": (r1["pooled_logit_raw"], g2, g3),
        "drop_s1_v6_2025_logit": (r1["arm_disc_logit_2025"], g2, g3),
        "drop_s1_arm_disc_pooled": (r1["arm_disc_logit_pooled"], g2, g3),
        "drop_s1_v5_year_extrap": (r1["arm_disc_year_extrap"], g2, g3),
        "drop_s1_pooled_em": (r1["pooled_saerens_em"], g2, g3),
        "drop_s2_naive_plugin": (g1, r2["naive_block_plugin"], g3),
        "drop_s2_small_n2": (g1, r2["small_blocks_n2"], g3),
        "drop_s2_small_n4": (g1, r2["small_blocks_n4"], g3),
        "drop_s2_v6_gauss_cos": (g1, r2["gauss_cos_mle"], g3),
        "drop_s2_v6_lognormal_cos": (g1, r2["lognormal_cos"], g3),
        "drop_s2_skewnormal_cos": (g1, r2["skewnormal_cos"], g3),
        "drop_s2_lin_inv_n": (g1, r2["lin_extrap_inv_n"], g3),
        "drop_s3_kmeans": (g1, g2, r3["kmeans_2"]),
        "drop_s3_gmm_raw_diag": (g1, g2, r3["gmm_2_raw_diag"]),
        "drop_s3_v6_gmm_log_diag": (g1, g2, r3["gmm_2_log_diag"]),
        "drop_s3_gmm_log_full": (g1, g2, r3["gmm_2_log_full"]),
        "drop_s3_gmm_boxcox": (g1, g2, r3["gmm_2_boxcox_diag"]),
        "drop_s3_gmm_yj_diag": (g1, g2, r3["gmm_2_yeojohnson_diag"]),
        "drop_s3_gmm_yj_full": (g1, g2, r3["gmm_2_yeojohnson_full"]),
        "drop_s3_gmm_qt_diag": (g1, g2, r3["gmm_2_quantile_normal_diag"]),
        "drop_s3_gmm_qt_full": (g1, g2, r3["gmm_2_quantile_normal_full"]),
        "drop_s3_gmm3_log_diag": (g1, g2, r3["gmm_3_log_diag"]),
        "drop_s3_gmm4_log_diag": (g1, g2, r3["gmm_4_log_diag"]),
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
