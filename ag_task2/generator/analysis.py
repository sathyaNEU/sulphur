#!/usr/bin/env python3
"""Pure file-based analytical engine for ag_task2 v8 HLE.

Reads ONLY the shipped input files in target/ (JSON, XLSX, CSV, TSV, SQLITE) - zero imports from core.py!
Reconstructs all 3 independent HLE steps, all 12 consistent variants per step (36 total, 1,728 combinations),
all 27 rival/shortcut scenarios, and all disjoint non-target empirical verification diagnostics:
  - Step 1 (PrimaryShare_r, %): Channel-stratified signs-of-life prior-shift deconvolution
  - Step 2 (Entitlement_r, EUR/hh): Leave-out (KSS 2020) / exact-trace (Andrews 2008) AKM bias correction
    on the sparse 2-year linked household-employer panel TSV
  - Step 3 (ActiveOcc_r, %): Non-Gaussian Independent Component Analysis (FastICA / JADE / RADICAL Min-MI)
    blind source separation on physical municipal water, district-heating, and electricity meter logs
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
from scipy import linalg, optimize, sparse, stats
from scipy.sparse.csgraph import connected_components as _cc
from scipy.sparse.linalg import lsqr as _lsqr
from sklearn.cluster import KMeans
from sklearn.decomposition import FastICA, PCA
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


def _count_kde_modes(arr, grid_n=350, prominence=0.08):
    a = np.asarray(arr, dtype=np.float64)
    lo, hi = float(np.percentile(a, 0.5)), float(np.percentile(a, 99.5))
    g = np.linspace(lo, hi, grid_n)
    bw = 1.25 * (len(a) ** (-0.2))
    vals = stats.gaussian_kde(a, bw_method=bw)(g)
    pk = float(vals.max())
    pks = [i for i in range(1, grid_n - 1) if vals[i] > vals[i - 1] and vals[i] > vals[i + 1] and vals[i] > prominence * pk]
    return len(pks), g, vals, pks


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

    per_treas_em = {}
    for t in TREASURIES:
        Xt_pt = np.vstack([aud[2024][t]["X"], aud[2025][t]["X"]])
        yt_pt = np.concatenate([aud[2024][t]["y"], aud[2025][t]["y"]])
        cht_pt = np.concatenate([aud[2024][t]["ch"], aud[2025][t]["ch"]])
        X26_pt, ch26_pt = reg26[t]["X"], reg26[t]["ch"]
        ll_pt = np.empty(len(X26_pt))
        for c in (0, 1):
            mc = cht_pt == c
            X0_pt, X1_pt = Xt_pt[mc & (yt_pt == 0)], Xt_pt[mc & (yt_pt == 1)]
            mt = ch26_pt == c
            ll_pt[mt] = (
                _mvnorm_logpdf(X26_pt[mt], X1_pt.mean(axis=0), np.cov(X1_pt.T) + 1e-6 * np.eye(3))
                - _mvnorm_logpdf(X26_pt[mt], X0_pt.mean(axis=0), np.cov(X0_pt.T) + 1e-6 * np.eye(3))
            )
        per_treas_em[t] = round(100.0 * (1.0 - _em_prior_from_loglr(ll_pt)), 2)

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
        "per_treasury_arm_gauss_em": per_treas_em,
    }
    return variants, rivals, diag


# ==============================================================================
# STEP 2: Entitlement_r (EUR/hh) - Sparse Bipartite AKM / KSS (2020) Leave-Out
# ==============================================================================
def _count_bridges_and_components(j1, j2, n_f):
    adj = [[] for _ in range(n_f)]
    e_id = 0
    for u, v in zip(j1, j2):
        u, v = int(u), int(v)
        if u != v:
            adj[u].append((v, e_id))
            adj[v].append((u, e_id))
            e_id += 1
    disc = [-1] * n_f
    low = [0] * n_f
    timer = [0]
    bridges = []
    n_comp = 0
    for start in range(n_f):
        if disc[start] != -1:
            continue
        n_comp += 1
        if not adj[start]:
            disc[start] = low[start] = timer[0]
            timer[0] += 1
            continue
        stack = [(start, -1, 0)]
        disc[start] = low[start] = timer[0]
        timer[0] += 1
        while stack:
            u, pe, idx = stack[-1]
            if idx < len(adj[u]):
                stack[-1] = (u, pe, idx + 1)
                v, ei = adj[u][idx]
                if ei == pe:
                    continue
                if disc[v] == -1:
                    disc[v] = low[v] = timer[0]
                    timer[0] += 1
                    stack.append((v, ei, 0))
                elif disc[v] < low[u]:
                    low[u] = disc[v]
            else:
                stack.pop()
                if pe != -1:
                    pu = stack[-1][0]
                    if low[u] < low[pu]:
                        low[pu] = low[u]
                    if low[u] > disc[pu]:
                        bridges.append((u, pu, pe))
    return n_comp, len(bridges)


def _solve_akm_core(j1, j2, y1, y2, n_f):
    n_w = len(j1)
    dy = y2 - y1
    is_mov = j1 != j2
    mov_w = np.where(is_mov)[0]
    nf_red = n_f - 1
    rows_d, cols_d, data_d = [], [], []
    for k, m in enumerate(mov_w):
        if j2[m] < nf_red:
            rows_d.append(k); cols_d.append(int(j2[m])); data_d.append(1.0)
        if j1[m] < nf_red:
            rows_d.append(k); cols_d.append(int(j1[m])); data_d.append(-1.0)
    D_f = sparse.csr_matrix((data_d, (rows_d, cols_d)), shape=(len(mov_w), nf_red))
    GtG = (D_f.T @ D_f).toarray()
    GtG_inv = np.linalg.inv(GtG)
    psi_hat_red = GtG_inv @ (D_f.T @ dy[mov_w])
    psi_hat = np.append(psi_hat_red, 0.0)
    f_all = np.concatenate([j1, j2])
    psi_hat -= float(psi_hat[f_all].mean())
    alpha_hat = 0.5 * (y1 + y2) - 0.5 * (psi_hat[j1] + psi_hat[j2])
    resid_m = dy[mov_w] - (D_f @ psi_hat_red)
    resid_all_dy = dy - (psi_hat[j2] - psi_hat[j1])
    dof = n_w - nf_red
    sig_e2_hat = float(np.sum(resid_all_dy ** 2) / (2.0 * dof))

    M_bar = sparse.csr_matrix(
        (np.full(2 * n_w, 0.5), (np.concatenate([np.arange(n_w), np.arange(n_w)]), np.concatenate([j1, j2]))),
        shape=(n_w, n_f),
    )
    Mb_mean = np.asarray(M_bar.mean(axis=0)).ravel()
    M_gram = (M_bar.T @ M_bar).toarray() / n_w - np.outer(Mb_mean, Mb_mean)
    w_f = np.bincount(f_all, minlength=n_f) / (2.0 * n_w)
    F_gram = np.diag(w_f) - np.outer(w_f, w_f)
    return {
        "dy": dy, "is_mov": is_mov, "mov_w": mov_w, "D_f": D_f, "GtG": GtG, "GtG_inv": GtG_inv,
        "psi_hat": psi_hat, "alpha_hat": alpha_hat, "resid_m": resid_m, "resid_all_dy": resid_all_dy,
        "sig_e2_hat": sig_e2_hat, "M_bar": M_bar, "M_gram": M_gram, "F_gram": F_gram, "f_all": f_all,
    }


def analyze_step2(target_dir, grant_rule):
    t_cut = float(grant_rule["income_threshold_eur"])
    log_cut = math.log(t_cut)
    grant = float(grant_rule["annual_grant_below_threshold_eur"])

    def _ent_from_var(mu_a, var_a):
        sd_a = math.sqrt(max(float(var_a), 1e-6))
        return grant * float(stats.norm.cdf((log_cut - mu_a) / sd_a))

    raw_rows = 0
    seen_p = set()
    hh_recs = {t: {} for t in TREASURIES}
    with open(os.path.join(target_dir, "linked_household_employer_panel_2025_2026.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            raw_rows += 1
            pid = r["panel_record_id"]
            if pid in seen_p:
                continue
            seen_p.add(pid)
            parse_slovenian_or_iso_date(r["filing_date"])
            t = r["treasury"]
            yr = int(r["tax_year"])
            hh = r["household_id"]
            emp = r["employer_id"]
            inc = float(r["annual_equivalized_income_eur"])
            slot = hh_recs[t].setdefault(hh, {})
            slot[yr] = (emp, math.log(inc))

    vnames = [
        "S2_v01_kss_leaveout_akm",
        "S2_v02_andrews_exact_trace_akm",
        "S2_v03_kss_stayer_sige2_akm",
        "S2_v04_andrews_hutchinson_mc",
        "S2_v05_kss_jlt_proj_akm",
        "S2_v06_split_sample_crossfit",
        "S2_v07_eb_hetero_var_mle",
        "S2_v08_kss_trimmed_1pct_akm",
        "S2_v09_andrews_stayer_mean_akm",
        "S2_v10_blm_grouped_fe_k14",
        "S2_v11_kss_stayer_mean_akm",
        "S2_v12_blm_grouped_fe_k20",
    ]
    rnames = [
        "raw_annual_income_emp",
        "household_2yr_mean_emp",
        "stayer_1d_variance_deconv",
        "akm_plugin_emp",
        "akm_plugin_norm",
        "akm_naive_half_sige2",
        "akm_ridge_shrinkage",
        "crossed_reml_cov0",
    ]
    variants = {k: {} for k in vnames}
    rivals = {k: {} for k in rnames}
    diag = {
        "panel_raw_rows": raw_rows,
        "panel_dedup_rows": len(seen_p),
        "treasury_stats": {},
    }

    for t_idx, t in enumerate(TREASURIES):
        hhs = sorted(hh_recs[t].keys())
        emp_set = sorted({hh_recs[t][h][yr][0] for h in hhs for yr in (2025, 2026)})
        emp_idx = {e: i for i, e in enumerate(emp_set)}
        n_w = len(hhs)
        n_f = len(emp_set)
        j1 = np.array([emp_idx[hh_recs[t][h][2025][0]] for h in hhs], dtype=np.int32)
        j2 = np.array([emp_idx[hh_recs[t][h][2026][0]] for h in hhs], dtype=np.int32)
        y1 = np.array([hh_recs[t][h][2025][1] for h in hhs], dtype=np.float64)
        y2 = np.array([hh_recs[t][h][2026][1] for h in hhs], dtype=np.float64)
        y_all = np.concatenate([y1, y2])
        nf_red = n_f - 1

        n_comp, n_bridges = _count_bridges_and_components(j1, j2, n_f)
        akm = _solve_akm_core(j1, j2, y1, y2, n_f)
        dy, is_mov, mov_w = akm["dy"], akm["is_mov"], akm["mov_w"]
        D_f, GtG, GtG_inv = akm["D_f"], akm["GtG"], akm["GtG_inv"]
        psi_hat, alpha_hat = akm["psi_hat"], akm["alpha_hat"]
        resid_m, sig_e2_hat = akm["resid_m"], akm["sig_e2_hat"]
        M_gram, F_gram, f_all = akm["M_gram"], akm["F_gram"], akm["f_all"]
        mu_a = float(alpha_hat.mean())
        var_a_plug = float(np.var(alpha_hat))
        bias_eps_hom = sig_e2_hat / 2.0 * (1.0 - 1.0 / n_w)

        # V2: Andrews et al. (2008) exact trace correction
        C_psi_hom = np.zeros((n_f, n_f))
        C_psi_hom[:nf_red, :nf_red] = 2.0 * sig_e2_hat * GtG_inv
        bias_psi_hom = float(np.sum(C_psi_hom * M_gram))
        var_a_andrews = var_a_plug - bias_eps_hom - bias_psi_hom
        cov_ap_plug = float(np.cov(alpha_hat, 0.5 * (psi_hat[j1] + psi_hat[j2]), ddof=0)[0, 1])
        variants["S2_v02_andrews_exact_trace_akm"][t] = _ent_from_var(mu_a, var_a_andrews)

        # V1: GOLDEN - Exact Kline-Saggio-Solvsten (2020) Leave-Out KSS estimator
        D_dense = D_f.toarray()
        h_mov = np.einsum("ij,jk,ik->i", D_dense, GtG_inv, D_dense)
        s_dy2_kss = dy[mov_w] * resid_m / (1.0 - h_mov)
        meat = D_dense.T @ (D_dense * s_dy2_kss[:, None])
        C_psi_kss = np.zeros((n_f, n_f))
        C_psi_kss[:nf_red, :nf_red] = GtG_inv @ meat @ GtG_inv
        s_dy2_all = dy ** 2
        s_dy2_all[mov_w] = s_dy2_kss
        bias_eps_kss = float(np.mean(s_dy2_all) / 4.0 * (1.0 - 1.0 / n_w))
        bias_psi_kss = float(np.sum(C_psi_kss * M_gram))
        var_a_kss = var_a_plug - bias_eps_kss - bias_psi_kss
        var_p_plug = float(np.var(psi_hat[f_all]))
        var_p_kss = float(var_p_plug - np.sum(C_psi_kss * F_gram))
        cov_ap_kss = cov_ap_plug + bias_psi_kss
        variants["S2_v01_kss_leaveout_akm"][t] = _ent_from_var(mu_a, var_a_kss)

        # V3: KSS leave-out C_psi + stayer-only half-difference sigma_e^2
        stay = ~is_mov
        sig_e2_stay = float(np.mean(dy[stay] ** 2) / 2.0)
        var_a_kss_st = var_a_plug - sig_e2_stay / 2.0 * (1.0 - 1.0 / n_w) - bias_psi_kss
        variants["S2_v03_kss_stayer_sige2_akm"][t] = _ent_from_var(mu_a, var_a_kss_st)

        # V4: Andrews trace via Rademacher Hutchinson MC (120 probes)
        rng_h = np.random.default_rng(9727 + t_idx)
        M_red = M_gram[:nf_red, :nf_red]
        Z_rad = rng_h.choice([-1.0, 1.0], size=(nf_red, 120))
        GtG_inv_Z = GtG_inv @ Z_rad
        tr_mc = float(np.mean(np.sum((M_red @ GtG_inv_Z) * Z_rad, axis=0)))
        var_a_hutch = var_a_plug - bias_eps_hom - 2.0 * sig_e2_hat * tr_mc
        variants["S2_v04_andrews_hutchinson_mc"][t] = _ent_from_var(mu_a, var_a_hutch)

        # V5: KSS via Johnson-Lindenstrauss random projections (160 projections)
        L_jl = 160
        R_jl = rng_h.choice([-1.0, 1.0], size=(n_w, L_jl)) / math.sqrt(L_jl)
        R_jl -= R_jl.mean(axis=0, keepdims=True)
        Q_jl = (akm["M_bar"].T @ R_jl)[:nf_red, :]
        U_jl = GtG_inv @ Q_jl
        DU_jl = D_dense @ U_jl
        bias_psi_jlt = float(np.sum((DU_jl ** 2) * s_dy2_kss[:, None]) / n_w)
        var_a_jlt = var_a_plug - bias_eps_kss - bias_psi_jlt
        variants["S2_v05_kss_jlt_proj_akm"][t] = _ent_from_var(mu_a, var_a_jlt)

        # V6: Split-sample cross-fitted AKM (20 random 50/50 mover splits via sparse lsqr, standalone seeds 101/102)
        rng_split = np.random.default_rng(101 + t_idx)
        var_splits = []
        for _ in range(20):
            perm = rng_split.permutation(len(mov_w))
            half = len(mov_w) // 2
            m1, m2 = mov_w[perm[:half]], mov_w[perm[half:]]
            def _fit_half(mh):
                rows_h = np.concatenate([np.arange(len(mh)), np.arange(len(mh))])
                cols_h = np.concatenate([j2[mh], j1[mh]])
                vals_h = np.concatenate([np.ones(len(mh)), -np.ones(len(mh))])
                Dh = sparse.csr_matrix((vals_h, (rows_h, cols_h)), shape=(len(mh), n_f))
                ph = _lsqr(Dh, dy[mh], atol=1e-9, btol=1e-9)[0]
                rows_c = np.concatenate([j1[mh], j2[mh]])
                cols_c = np.concatenate([j2[mh], j1[mh]])
                G_adj = sparse.csr_matrix((np.ones(len(rows_c)), (rows_c, cols_c)), shape=(n_f, n_f))
                _, fl = _cc(G_adj, directed=False)
                act = (np.bincount(j1[mh], minlength=n_f) + np.bincount(j2[mh], minlength=n_f)) > 0
                vs, cs = np.unique(fl[act], return_counts=True)
                mc_id = vs[np.argmax(cs)]
                return ph, (act & (fl == mc_id))
            ph1, ok1 = _fit_half(m1)
            ph2, ok2 = _fit_half(m2)
            ok_st = stay & ok1[j1] & ok2[j1]
            a1_st = y1[ok_st] - ph1[j1[ok_st]]
            a2_st = y2[ok_st] - ph2[j1[ok_st]]
            var_splits.append(float(np.cov(a1_st, a2_st, ddof=0)[0, 1]))
        var_a_split = float(np.mean(var_splits))
        variants["S2_v06_split_sample_crossfit"][t] = _ent_from_var(mu_a, var_a_split)

        # V7: Worker-level heteroskedastic Empirical-Bayes marginal-likelihood deconvolution
        w_f_vec = np.bincount(f_all, minlength=n_f) / (2.0 * n_w)
        cw = C_psi_hom @ w_f_vec
        w_cw = float(w_f_vec @ cw)
        C_psi_c = C_psi_hom - cw[:, None] - cw[None, :] + w_cw
        v_i = 0.5 * sig_e2_hat + 0.25 * (C_psi_c[j1, j1] + C_psi_c[j2, j2] + 2.0 * C_psi_c[j1, j2])
        a_diff2 = (alpha_hat - mu_a) ** 2
        def _eb_nll(va):
            tot = np.maximum(va + v_i, 1e-6)
            return 0.5 * float(np.sum(np.log(tot) + a_diff2 / tot))
        var_a_eb = float(optimize.minimize_scalar(_eb_nll, bounds=(1e-4, 0.25), method="bounded").x)
        variants["S2_v07_eb_hetero_var_mle"][t] = _ent_from_var(mu_a, var_a_eb)

        # V8: KSS leave-out with 1% winsorized mover residuals
        lo_r, hi_r = np.quantile(resid_m, [0.005, 0.995])
        s_dy2_tr = dy[mov_w] * np.clip(resid_m, lo_r, hi_r) / (1.0 - h_mov)
        meat_tr = D_dense.T @ (D_dense * s_dy2_tr[:, None])
        C_psi_tr = np.zeros((n_f, n_f))
        C_psi_tr[:nf_red, :nf_red] = GtG_inv @ meat_tr @ GtG_inv
        var_a_tr = var_a_plug - bias_eps_kss - float(np.sum(C_psi_tr * M_gram))
        variants["S2_v08_kss_trimmed_1pct_akm"][t] = _ent_from_var(mu_a, var_a_tr)

        # V9 & V11: Stayer-anchored mean with Andrews & KSS variance
        mu_stay = float((0.5 * (y1[stay] + y2[stay]) - psi_hat[j1[stay]]).mean())
        variants["S2_v09_andrews_stayer_mean_akm"][t] = _ent_from_var(mu_stay, var_a_andrews)
        variants["S2_v11_kss_stayer_mean_akm"][t] = _ent_from_var(mu_stay, var_a_kss)

        # V10 & V12: Bonhomme-Lamadon-Manresa (2019) Grouped FE (K=14 and K=20)
        f_q = np.zeros((n_f, 3))
        order_f = np.argsort(f_all)
        f_sorted = f_all[order_f]
        y_sorted = y_all[order_f]
        splits_f = np.searchsorted(f_sorted, np.arange(n_f + 1))
        for ff in range(n_f):
            seg = y_sorted[splits_f[ff]:splits_f[ff + 1]]
            f_q[ff] = np.quantile(seg, [0.25, 0.50, 0.75])
        for k_blm, vkey in ((14, "S2_v10_blm_grouped_fe_k14"), (20, "S2_v12_blm_grouped_fe_k20")):
            km_f = KMeans(n_clusters=k_blm, n_init=5, random_state=0).fit(f_q)
            g1, g2 = km_f.labels_[j1], km_f.labels_[j2]
            Dg = np.zeros((n_w, k_blm - 1))
            for i in range(n_w):
                if g2[i] < k_blm - 1: Dg[i, g2[i]] += 1.0
                if g1[i] < k_blm - 1: Dg[i, g1[i]] -= 1.0
            psi_g = np.append(np.linalg.lstsq(Dg, dy, rcond=None)[0], 0.0)
            psi_g -= float(psi_g[np.concatenate([g1, g2])].mean())
            alpha_blm = 0.5 * (y1 + y2) - 0.5 * (psi_g[g1] + psi_g[g2])
            var_a_blm = float(np.var(alpha_blm) - sig_e2_hat / 2.0)
            variants[vkey][t] = _ent_from_var(float(alpha_blm.mean()), var_a_blm)

        # ---------- Wrong Rivals ----------
        rivals["raw_annual_income_emp"][t] = grant * float(np.mean(y_all < log_cut))
        rivals["household_2yr_mean_emp"][t] = grant * float(np.mean(0.5 * (y1 + y2) < log_cut))
        var_stay = float(np.cov(y1[stay], y2[stay], ddof=0)[0, 1])
        rivals["stayer_1d_variance_deconv"][t] = _ent_from_var(float(y_all.mean()), var_stay)
        rivals["akm_plugin_emp"][t] = grant * float(np.mean(alpha_hat < log_cut))
        rivals["akm_plugin_norm"][t] = _ent_from_var(mu_a, var_a_plug)
        rivals["akm_naive_half_sige2"][t] = _ent_from_var(mu_a, var_a_plug - bias_eps_hom)
        psi_r = np.append(np.linalg.solve(GtG + 2.0 * np.eye(nf_red), D_f.T @ dy[mov_w]), 0.0)
        psi_r -= float(psi_r[f_all].mean())
        a_r = 0.5 * (y1 + y2) - 0.5 * (psi_r[j1] + psi_r[j2])
        rivals["akm_ridge_shrinkage"][t] = _ent_from_var(float(a_r.mean()), float(np.var(a_r)) - bias_eps_hom)
        # Exact Crossed Random-Effects REML imposing Cov(alpha, psi) = 0
        deg_f = np.bincount(f_all, minlength=n_f).astype(np.float64)
        A_cross = np.zeros((n_f, n_f), dtype=np.float64)
        np.add.at(A_cross, (j1, j2), 1.0)
        np.add.at(A_cross, (j2, j1), 1.0)
        ysum = y1 + y2
        Zy_1 = np.bincount(j1, weights=y1, minlength=n_f) + np.bincount(j2, weights=y2, minlength=n_f)
        Zy_s = np.bincount(j1, weights=ysum, minlength=n_f) + np.bincount(j2, weights=ysum, minlength=n_f)
        sum_y2 = float(np.sum(y1 ** 2 + y2 ** 2))
        sum_ysum2 = float(np.sum(ysum ** 2))
        sum_y = float(np.sum(ysum))
        idx_f = np.arange(n_f)

        def _neg_reml(params):
            sa2, sp2, se2 = np.exp(params)
            d_r = 1.0 / se2
            c_r = sa2 / (se2 * (se2 + 2.0 * sa2))
            rs_r = 1.0 / (se2 + 2.0 * sa2)
            logdet_R = n_w * (math.log(se2) + math.log(se2 + 2.0 * sa2))
            M_r = -c_r * A_cross
            M_r[idx_f, idx_f] += (1.0 / sp2) + (d_r - c_r) * deg_f
            try:
                L_r = linalg.cholesky(M_r, lower=True, check_finite=False)
            except linalg.LinAlgError:
                return 1e18
            logdet_V = logdet_R + n_f * math.log(sp2) + 2.0 * float(np.sum(np.log(np.diag(L_r))))
            v1 = rs_r * deg_f
            w1 = linalg.cho_solve((L_r, True), v1, check_finite=False)
            xVx = 2.0 * n_w * rs_r - float(v1 @ w1)
            vy = d_r * Zy_1 - c_r * Zy_s
            wy = linalg.cho_solve((L_r, True), vy, check_finite=False)
            xVy = rs_r * sum_y - float(v1 @ wy)
            mu_r = xVy / xVx
            yVy = (d_r * sum_y2 - c_r * sum_ysum2) - float(vy @ wy)
            return 0.5 * (logdet_V + math.log(xVx) + (yVy - mu_r * xVy))

        res_reml = optimize.minimize(
            _neg_reml, np.log([0.02, 0.08, 0.08]), method="L-BFGS-B", options={"ftol": 1e-12, "gtol": 1e-8}
        )
        var_a_reml, var_p_reml, _ = np.exp(res_reml.x)
        rivals["crossed_reml_cov0"][t] = _ent_from_var(float(y_all.mean()), float(var_a_reml))

        # Empirical coworker covariance (Hausman diagnostic against Cov(alpha, psi) = 0)
        y_c = y_all - float(y_all.mean())
        sum_y_f = np.bincount(f_all, weights=y_c, minlength=n_f)
        sum_y2_f = np.bincount(f_all, weights=y_c ** 2, minlength=n_f)
        tot_pair_sum = float(np.sum(sum_y_f ** 2 - sum_y2_f))
        tot_pair_cnt = float(np.sum(deg_f * (deg_f - 1.0)))
        # Exclude same-worker stayer pairs
        st_y1 = y1[stay] - float(y_all.mean())
        st_y2 = y2[stay] - float(y_all.mean())
        cov_coworker = (tot_pair_sum - 2.0 * float(np.sum(st_y1 * st_y2))) / (tot_pair_cnt - 2.0 * float(np.sum(stay)))

        elig_kss_pct = 100.0 * variants["S2_v01_kss_leaveout_akm"][t] / grant
        diag["split_sample_seeds"] = [101, 102]
        diag["hutchinson_probes"] = 120
        diag["jlt_projections"] = 160
        diag["hutchinson_jlt_seeds"] = [9727, 9728]
        diag["treasury_stats"][t] = {
            "n_workers": n_w,
            "n_firms": n_f,
            "n_movers": int(len(mov_w)),
            "connected_components": n_comp,
            "graph_bridges": n_bridges,
            "max_leverage_h": round(float(h_mov.max()), 4),
            "mu_alpha_log": round(mu_a, 5),
            "mu_alpha_eur": round(math.exp(mu_a), 2),
            "sig_e_hat": round(math.sqrt(sig_e2_hat), 4),
            "var_a_plug": round(var_a_plug, 5),
            "sd_a_plug": round(math.sqrt(var_a_plug), 4),
            "bias_eps_kss": round(bias_eps_kss, 5),
            "bias_psi_kss": round(bias_psi_kss, 5),
            "var_a_kss": round(var_a_kss, 5),
            "sd_a_kss": round(math.sqrt(max(var_a_kss, 1e-6)), 4),
            "var_a_andrews": round(var_a_andrews, 5),
            "var_inflation_ratio": round(var_a_plug / max(var_a_kss, 1e-6), 2),
            "var_p_plug": round(var_p_plug, 5),
            "var_p_kss": round(var_p_kss, 5),
            "var_a_reml": round(float(var_a_reml), 4),
            "var_p_reml": round(float(var_p_reml), 4),
            "cov_coworker": round(float(cov_coworker), 4),
            "cov_ap_plug": round(cov_ap_plug, 5),
            "cov_ap_kss": round(cov_ap_kss, 5),
            "corr_ap_plug": round(cov_ap_plug / math.sqrt(max(var_a_plug * var_p_plug, 1e-12)), 3),
            "corr_ap_kss": round(cov_ap_kss / math.sqrt(max(var_a_kss * var_p_kss, 1e-12)), 3),
            "elig_share_kss_pct": round(elig_kss_pct, 2),
            "log_inc_modes": _count_kde_modes(y_all)[0],
        }

    return variants, rivals, diag


# ==============================================================================
# STEP 3: ActiveOcc_r (%) - Non-Gaussian ICA / JADE Blind Source Separation
# ==============================================================================
def _jade_3d(X):
    Xc = X - X.mean(axis=0)
    vals, vecs = np.linalg.eigh(np.cov(Xc.T))
    W_w = vecs @ np.diag(1.0 / np.sqrt(vals)) @ vecs.T
    Z = Xc @ W_w.T
    n, d = Z.shape
    mats = []
    for p in range(d):
        for q in range(p, d):
            M = np.zeros((d, d))
            if p == q:
                M[p, p] = 1.0
            else:
                M[p, q] = M[q, p] = 1.0 / math.sqrt(2.0)
            qform = np.einsum("ni,ij,nj->n", Z, M, Z)
            C = (Z.T * qform) @ Z / n - np.trace(M) * np.eye(d) - 2.0 * M
            mats.append(C)
    V = np.eye(d)
    for _ in range(60):
        for p in range(d):
            for q in range(p + 1, d):
                g1 = np.array([M[p, p] - M[q, q] for M in mats])
                g2 = np.array([M[p, q] + M[q, p] for M in mats])
                G = np.array([[np.dot(g1, g1), np.dot(g1, g2)], [np.dot(g1, g2), np.dot(g2, g2)]])
                _, ev = np.linalg.eigh(G)
                v = ev[:, 1]
                if v[0] < 0:
                    v = -v
                r = math.hypot(float(v[0]), float(v[1]))
                c = math.sqrt((1.0 + float(v[0]) / r) / 2.0)
                s = (float(v[1]) / r) / (2.0 * c) if c > 1e-12 else 0.0
                R = np.eye(d)
                R[p, p] = c; R[q, q] = c; R[p, q] = -s; R[q, p] = s
                mats = [R.T @ M @ R for M in mats]
                V = V @ R
    return Z @ V, np.linalg.inv(V.T @ W_w)


def _rot_so3(angles):
    a, b, c = angles
    ca, sa = math.cos(a), math.sin(a)
    cb, sb = math.cos(b), math.sin(b)
    cc, sc = math.cos(c), math.sin(c)
    R1 = np.array([[ca, -sa, 0.0], [sa, ca, 0.0], [0.0, 0.0, 1.0]])
    R2 = np.array([[cb, 0.0, sb], [0.0, 1.0, 0.0], [-sb, 0.0, cb]])
    R3 = np.array([[1.0, 0.0, 0.0], [0.0, cc, -sc], [0.0, sc, cc]])
    return R1 @ R2 @ R3


def _min_mi_ica_3d(X):
    Xc = X - X.mean(axis=0)
    vals, vecs = np.linalg.eigh(np.cov(Xc.T))
    W_w = vecs @ np.diag(1.0 / np.sqrt(vals)) @ vecs.T
    Z = Xc @ W_w.T
    Zs = Z[::3]
    m = 45
    def _vasicek_sum(angles):
        R = _rot_so3(angles)
        Y = Zs @ R
        ent = 0.0
        for j in range(3):
            ys = np.sort(Y[:, j])
            ent += float(np.mean(np.log(np.maximum(ys[m:] - ys[:-m], 1e-12))))
        return ent
    best_x, best_val = None, 1e18
    rng_m = np.random.default_rng(19)
    for k in range(5):
        x0 = np.zeros(3) if k == 0 else rng_m.uniform(-math.pi / 2, math.pi / 2, size=3)
        res = optimize.minimize(_vasicek_sum, x0, method="Powell", options={"xtol": 1e-3, "ftol": 1e-4, "maxiter": 100})
        if res.fun < best_val:
            best_val = res.fun
            best_x = res.x
    R_opt = _rot_so3(best_x)
    return Z @ R_opt, np.linalg.inv(R_opt.T @ W_w)


def _extract_occupancy_from_ica(S_hat, A_hat):
    best = None
    ll_ica = len(S_hat) * math.log(abs(float(np.linalg.det(np.linalg.inv(A_hat)))))
    comp_modes = []
    for j in range(3):
        col = A_hat[:, j]
        sgn = 1.0 if float(col.sum()) >= 0 else -1.0
        col_o = col * sgn
        c = S_hat[:, j] * sgn
        c_std = (c - c.mean()) / c.std()
        n_pks, g, vals_g, pks = _count_kde_modes(c_std)
        comp_modes.append(n_pks)
        g_raw = np.linspace(float(c.min()) - 0.1, float(c.max()) + 0.1, 400)
        d_raw = np.maximum(stats.gaussian_kde(c)(g_raw), 1e-300)
        ll_ica += float(np.sum(np.log(np.interp(c, g_raw, d_raw))))
        gm1 = GaussianMixture(n_components=2, n_init=5, random_state=0).fit(c_std.reshape(-1, 1))
        hi = int(np.argmax(gm1.means_.ravel()))
        sep = abs(float(gm1.means_[0, 0] - gm1.means_[1, 0])) / math.sqrt(
            0.5 * float(gm1.covariances_[0, 0, 0] + gm1.covariances_[1, 0, 0])
        )
        if len(pks) == 2:
            v_idx = pks[0] + int(np.argmin(vals_g[pks[0]:pks[1]]))
            pi_valley = float(np.mean(c_std > g[v_idx]))
        else:
            pi_valley = float(gm1.weights_[hi])
        hc, edges = np.histogram(c_std, bins=200)
        p_h = hc / hc.sum()
        mids = 0.5 * (edges[:-1] + edges[1:])
        w0 = np.cumsum(p_h)
        w1 = 1.0 - w0
        mu_tot = float(np.sum(p_h * mids))
        mu0 = np.cumsum(p_h * mids) / np.maximum(w0, 1e-12)
        mu1 = (mu_tot - np.cumsum(p_h * mids)) / np.maximum(w1, 1e-12)
        thr_otsu = float(mids[int(np.argmax(w0 * w1 * (mu0 - mu1) ** 2))])
        pi_otsu = float(np.mean(c_std > thr_otsu))

        all_pos = bool(np.all(col_o > 0))
        score = (10.0 if (n_pks == 2 and all_pos) else 0.0) + sep
        if best is None or score > best["score"]:
            best = {
                "score": score, "sep": sep, "peaks": n_pks,
                "pi_gmm": float(gm1.weights_[hi]), "pi_valley": pi_valley, "pi_otsu": pi_otsu,
                "dir": (col_o / np.linalg.norm(col_o)).tolist(), "all_pos": all_pos,
                "p_occ": gm1.predict_proba(c_std.reshape(-1, 1))[:, hi],
            }
    best["ll_ica"] = ll_ica
    best["comp_modes"] = sorted(comp_modes)
    return best


def _discrete_lca_24bin(X_log):
    N = len(X_log)
    B = 24
    Xq = np.column_stack([np.minimum(B - 1, (stats.rankdata(X_log[:, j]) - 1) * B // N).astype(int) for j in range(3)])
    pi = 0.72
    P = np.zeros((2, 3, B))
    grid = np.linspace(0.5, 1.5, B)
    P[1] = grid / grid.sum()
    P[0] = grid[::-1] / grid.sum()
    for _ in range(100):
        ll1 = math.log(pi + 1e-12) + sum(np.log(P[1, j, Xq[:, j]] + 1e-12) for j in range(3))
        ll0 = math.log(1.0 - pi + 1e-12) + sum(np.log(P[0, j, Xq[:, j]] + 1e-12) for j in range(3))
        m = np.maximum(ll1, ll0)
        r = np.exp(ll1 - m) / (np.exp(ll1 - m) + np.exp(ll0 - m))
        pi_new = float(r.mean())
        for j in range(3):
            P[1, j] = (np.bincount(Xq[:, j], weights=r, minlength=B) + 1e-6) / (r.sum() + B * 1e-6)
            P[0, j] = (np.bincount(Xq[:, j], weights=1.0 - r, minlength=B) + 1e-6) / ((1.0 - r).sum() + B * 1e-6)
        if abs(pi_new - pi) < 1e-8:
            break
        pi = pi_new
    return pi, r


def analyze_step3(target_dir, munis=None):
    conn = sqlite3.connect(os.path.join(target_dir, "municipal_meter_registry_2026.sqlite"))
    meter_map = {}
    for mid, did, tr_name, usys in conn.execute(
        "SELECT m.meter_id, m.dwelling_id, d.treasury, m.utility_system "
        "FROM meters m JOIN dwellings d ON m.dwelling_id = d.dwelling_id"
    ):
        meter_map[mid] = (did, tr_name, usys)
    n_dwellings_db = conn.execute("SELECT COUNT(*) FROM dwellings").fetchone()[0]
    n_operators_db = conn.execute("SELECT COUNT(*) FROM utility_operators").fetchone()[0]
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

    vnames = [
        "S3_v01_fastica_logcosh_gmm",
        "S3_v02_fastica_exp_gmm",
        "S3_v03_fastica_cube_gmm",
        "S3_v04_jade_4th_cumulant_gmm",
        "S3_v05_fastica_logcosh_kde_valley",
        "S3_v06_jade_kde_valley",
        "S3_v07_fastica_logcosh_otsu",
        "S3_v08_fastica_deflation_gmm",
        "S3_v09_fastica_trimmed_1pct_gmm",
        "S3_v10_radical_min_mi_gmm",
        "S3_v11_fastica_exp_kde_valley",
        "S3_v12_fastica_cube_otsu",
    ]
    rnames = [
        "kmeans_2_log",
        "gmm_2_raw_diag",
        "gmm_2_log_diag",
        "gmm_2_log_full",
        "gmm_2_log_full_lower",
        "gmm_2_log_tied",
        "gmm_3_log_full",
        "gmm_4_log_full",
        "gmm_2_yeojohnson_full",
        "gmm_2_quantile_normal_full",
        "pca_whitened_gmm_diag",
        "pca_whitened_gmm_diag_n10",
        "water_1d_4gmm_run1",
        "ols_water_resid_1dgmm",
        "ols_water_resid_1dgmm_lower",
        "ols_heat_resid_1dgmm",
        "ols_elec_resid_1dgmm",
        "pc1_1dgmm",
        "pc2_1dgmm",
        "pc3_1dgmm",
        "discrete_lca_24bin_v7",
        "any_nonzero_naive",
        "block_mean_naive",
        "block_ols_naive",
        "weakly_sup_logit_naive",
    ]
    variants = {k: {} for k in vnames}
    rivals = {k: {} for k in rnames}
    diag = {
        "meters_raw_rows": raw_rows,
        "meters_dedup_rows": len(seen_r),
        "dwellings_db": n_dwellings_db,
        "operators_db": n_operators_db,
        "water_1d_floors_m3": [7, 7],
        "treasury_stats": {},
    }

    insp_path = os.path.join(target_dir, "municipal_occupancy_inspections_2026.json")
    insp_raw = json.load(open(insp_path, encoding="utf-8"))
    insp_blocks = insp_raw["inspection_blocks"]

    water_floors = {"Zahodna Slovenija": 7.0, "Vzhodna Slovenija": 7.0}
    keys_by_t = {}
    X_phys_by_t = {}
    X_log_by_t = {}
    prob_maps = {t: {} for t in TREASURIES}

    for t in TREASURIES:
        keys = sorted(dw_vals[t].keys())
        keys_by_t[t] = keys
        X_phys = np.array([dw_vals[t][k] for k in keys], dtype=float)
        X_log = np.log(X_phys)
        X_phys_by_t[t] = X_phys
        X_log_by_t[t] = X_log

        marg_modes_log = [_count_kde_modes(X_log[:, j])[0] for j in range(3)]
        marg_modes_raw = [_count_kde_modes(X_phys[:, j])[0] for j in range(3)]

        ica_lc = FastICA(n_components=3, fun="logcosh", random_state=0, max_iter=1500)
        res_lc = _extract_occupancy_from_ica(ica_lc.fit_transform(X_log), ica_lc.mixing_)
        ica_ex = FastICA(n_components=3, fun="exp", random_state=0, max_iter=1500)
        res_ex = _extract_occupancy_from_ica(ica_ex.fit_transform(X_log), ica_ex.mixing_)
        ica_cu = FastICA(n_components=3, fun="cube", random_state=0, max_iter=1500)
        res_cu = _extract_occupancy_from_ica(ica_cu.fit_transform(X_log), ica_cu.mixing_)
        Sj, Aj = _jade_3d(X_log)
        res_jd = _extract_occupancy_from_ica(Sj, Aj)
        ica_df = FastICA(n_components=3, algorithm="deflation", fun="logcosh", random_state=1, max_iter=1500)
        res_df = _extract_occupancy_from_ica(ica_df.fit_transform(X_log), ica_df.mixing_)
        lo_x, hi_x = np.quantile(X_log, [0.005, 0.995], axis=0)
        ica_tr = FastICA(n_components=3, fun="logcosh", random_state=0, max_iter=1500)
        res_tr = _extract_occupancy_from_ica(ica_tr.fit_transform(np.clip(X_log, lo_x, hi_x)), ica_tr.mixing_)
        Sm, Am = _min_mi_ica_3d(X_log)
        res_mi = _extract_occupancy_from_ica(Sm, Am)

        variants["S3_v01_fastica_logcosh_gmm"][t] = 100.0 * res_lc["pi_gmm"]
        variants["S3_v02_fastica_exp_gmm"][t] = 100.0 * res_ex["pi_gmm"]
        variants["S3_v03_fastica_cube_gmm"][t] = 100.0 * res_cu["pi_gmm"]
        variants["S3_v04_jade_4th_cumulant_gmm"][t] = 100.0 * res_jd["pi_gmm"]
        variants["S3_v05_fastica_logcosh_kde_valley"][t] = 100.0 * res_lc["pi_valley"]
        variants["S3_v06_jade_kde_valley"][t] = 100.0 * res_jd["pi_valley"]
        variants["S3_v07_fastica_logcosh_otsu"][t] = 100.0 * res_lc["pi_otsu"]
        variants["S3_v08_fastica_deflation_gmm"][t] = 100.0 * res_df["pi_gmm"]
        variants["S3_v09_fastica_trimmed_1pct_gmm"][t] = 100.0 * res_tr["pi_gmm"]
        variants["S3_v10_radical_min_mi_gmm"][t] = 100.0 * res_mi["pi_gmm"]
        variants["S3_v11_fastica_exp_kde_valley"][t] = 100.0 * res_ex["pi_valley"]
        variants["S3_v12_fastica_cube_otsu"][t] = 100.0 * res_cu["pi_otsu"]

        prob_maps[t]["ica_fastica_logcosh"] = res_lc["p_occ"]
        prob_maps[t]["ica_jade"] = res_jd["p_occ"]
        prob_maps[t]["ica_radical"] = res_mi["p_occ"]

        # ---------- Wrong Rivals ----------
        km = KMeans(n_clusters=2, n_init=8, random_state=0).fit(X_log)
        hi_km = int(np.argmax(km.cluster_centers_.sum(axis=1)))
        rivals["kmeans_2_log"][t] = 100.0 * float(np.mean(km.labels_ == hi_km))
        prob_maps[t]["kmeans_2_log"] = (km.labels_ == hi_km).astype(float)

        def _gmm_hi(Xd, k=2, cov="full"):
            gm = GaussianMixture(n_components=k, covariance_type=cov, n_init=5, random_state=0).fit(Xd)
            hi = int(np.argmax(gm.means_.sum(axis=1)))
            return 100.0 * float(gm.weights_[hi]), float(gm.score(Xd) * len(Xd)), gm.predict_proba(Xd)[:, hi]

        rivals["gmm_2_raw_diag"][t], _, p_raw_d = _gmm_hi(X_phys, 2, "diag")
        rivals["gmm_2_log_diag"][t], _, p_log_d = _gmm_hi(X_log, 2, "diag")
        rivals["gmm_2_log_full"][t], ll_gmm_full, p_log_f = _gmm_hi(X_log, 2, "full")
        rivals["gmm_2_log_full_lower"][t] = 100.0 - rivals["gmm_2_log_full"][t]
        rivals["gmm_2_log_tied"][t], _, p_log_t = _gmm_hi(X_log, 2, "tied")
        rivals["gmm_3_log_full"][t], ll_gmm3_full, _ = _gmm_hi(X_log, 3, "full")
        rivals["gmm_4_log_full"][t], _, _ = _gmm_hi(X_log, 4, "full")
        X_yj = PowerTransformer(method="yeo-johnson").fit_transform(X_phys)
        rivals["gmm_2_yeojohnson_full"][t], _, p_yj = _gmm_hi(X_yj, 2, "full")
        X_qt = QuantileTransformer(output_distribution="normal", subsample=100000, random_state=0).fit_transform(X_phys)
        rivals["gmm_2_quantile_normal_full"][t], _, p_qt = _gmm_hi(X_qt, 2, "full")
        X_pw = PCA(n_components=3, whiten=True).fit_transform(X_log)
        gm_pw = GaussianMixture(n_components=2, covariance_type="diag", n_init=5, random_state=0).fit(X_pw)
        lbl_pw = gm_pw.predict(X_pw)
        hi_pw = int(np.argmax([X_log[lbl_pw == c].sum(axis=1).mean() for c in range(2)]))
        rivals["pca_whitened_gmm_diag"][t] = 100.0 * float(gm_pw.weights_[hi_pw])
        p_pca = gm_pw.predict_proba(X_pw)[:, hi_pw]
        gm_pw10 = GaussianMixture(n_components=2, covariance_type="diag", n_init=10, random_state=0).fit(X_pw)
        lbl_pw10 = gm_pw10.predict(X_pw)
        hi_pw10 = int(np.argmax([X_log[lbl_pw10 == c].sum(axis=1).mean() for c in range(2)]))
        rivals["pca_whitened_gmm_diag_n10"][t] = 100.0 * float(gm_pw10.weights_[hi_pw10])

        # Univariate 4-component shifted-log water GMM (floors 7 / 7 m3/yr)
        w_shift = np.log10(np.maximum(X_phys[:, 0] - water_floors[t], 1e-6)).reshape(-1, 1)
        gm_w4 = GaussianMixture(n_components=4, n_init=10, random_state=0, tol=1e-6, max_iter=500).fit(w_shift)
        lo_w4 = int(np.argmin(gm_w4.means_.ravel()))
        rivals["water_1d_4gmm_run1"][t] = 100.0 * (1.0 - float(gm_w4.weights_[lo_w4]))
        p_w4 = 1.0 - gm_w4.predict_proba(w_shift)[:, lo_w4]

        # Single-utility OLS residual + 1D 2-component GMM shortcuts (ln U_i ~ 1 + ln U_j + ln U_k)
        ols_keys = ("ols_water_resid_1dgmm", "ols_heat_resid_1dgmm", "ols_elec_resid_1dgmm")
        for i_u, ok in enumerate(ols_keys):
            others = [j for j in range(3) if j != i_u]
            M_ols = np.column_stack([np.ones(len(X_log)), X_log[:, others]])
            r_ols = X_log[:, i_u] - M_ols @ np.linalg.lstsq(M_ols, X_log[:, i_u], rcond=None)[0]
            gm_o = GaussianMixture(n_components=2, n_init=5, random_state=0).fit(r_ols.reshape(-1, 1))
            hi_o = int(np.argmax(gm_o.means_.ravel()))
            p_o = gm_o.predict_proba(r_ols.reshape(-1, 1))[:, hi_o]
            rivals[ok][t] = 100.0 * float(gm_o.weights_[hi_o])
            prob_maps[t][ok] = p_o
            if i_u == 0:
                rivals["ols_water_resid_1dgmm_lower"][t] = 100.0 - rivals[ok][t]
                prob_maps[t]["ols_water_resid_1dgmm_lower"] = 1.0 - p_o

        # Principal component 1D 2-component GMM shortcuts (PC1, PC2, PC3 ordered by descending variance)
        Xc_p = X_log - X_log.mean(axis=0)
        _, evec_p = np.linalg.eigh(np.cov(Xc_p.T))
        for k_p, pk_name in enumerate(("pc1_1dgmm", "pc2_1dgmm", "pc3_1dgmm")):
            pv = Xc_p @ evec_p[:, 2 - k_p]
            if float(np.corrcoef(pv, X_log.sum(axis=1))[0, 1]) < 0.0:
                pv = -pv
            gm_p = GaussianMixture(n_components=2, n_init=5, random_state=0).fit(pv.reshape(-1, 1))
            hi_p = int(np.argmax(gm_p.means_.ravel()))
            p_pc = gm_p.predict_proba(pv.reshape(-1, 1))[:, hi_p]
            rivals[pk_name][t] = 100.0 * float(gm_p.weights_[hi_p])
            prob_maps[t][pk_name] = p_pc

        pi_lca, r_lca = _discrete_lca_24bin(X_log)
        rivals["discrete_lca_24bin_v7"][t] = 100.0 * pi_lca
        z_lca = r_lca > 0.5
        corr_wh_in_lca = float(np.corrcoef(X_log[z_lca, 0], X_log[z_lca, 1])[0, 1])
        corr_wh_lo_lca = float(np.corrcoef(X_log[~z_lca, 0], X_log[~z_lca, 1])[0, 1])
        corr_wh_weighted = float(z_lca.mean() * corr_wh_in_lca + (~z_lca).mean() * corr_wh_lo_lca)
        rivals["any_nonzero_naive"][t] = 100.0 * float(np.mean(np.all(X_phys > 0.0, axis=1)))

        prob_maps[t]["all_active"] = np.ones(len(X_log), dtype=float)
        prob_maps[t]["gmm_2_log_full_upper"] = p_log_f
        prob_maps[t]["gmm_2_log_full_lower"] = 1.0 - p_log_f
        prob_maps[t]["gmm_2_log_diag_upper"] = p_log_d
        prob_maps[t]["gmm_2_log_tied_upper"] = p_log_t
        prob_maps[t]["discrete_lca_24bin_v7"] = r_lca
        prob_maps[t]["pca_whitened_gmm_diag"] = p_pca
        prob_maps[t]["gmm_2_yeojohnson_full"] = p_yj
        prob_maps[t]["gmm_2_quantile_normal_full"] = p_qt
        prob_maps[t]["water_1d_4gmm_run1"] = p_w4

        diag["treasury_stats"][t] = {
            "marg_modes_log": marg_modes_log,
            "marg_modes_raw": marg_modes_raw,
            "ica_comp_modes": res_lc["comp_modes"],
            "ica_sep_sigma": round(res_lc["sep"], 2),
            "ica_occ_dir": [round(x, 3) for x in res_lc["dir"]],
            "ll_ica_kde": round(res_lc["ll_ica"], 1),
            "ll_gmm2_full": round(ll_gmm_full, 1),
            "ll_gmm3_full": round(ll_gmm3_full, 1),
            "delta_ll_ica_vs_gmm2": round(res_lc["ll_ica"] - ll_gmm_full, 1),
            "corr_wh_within_lca": round(corr_wh_in_lca, 3),
            "corr_wh_within_lca_weighted": round(corr_wh_weighted, 3),
            "marginal_means": [round(float(X_phys[:, j].mean()), 2) for j in range(3)],
        }

    # ---------- Municipal Field Inspection Block Verification & Weakly-Supervised Shortcuts ----------
    key_idx_by_t = {t: {k: i for i, k in enumerate(keys_by_t[t])} for t in TREASURIES}
    block_rows = []
    block_indices = []
    for blk in insp_blocks:
        t = blk["treasury"]
        idx = np.array([key_idx_by_t[t][did] for did in blk["dwelling_ids"]], dtype=int)
        block_indices.append((blk, t, idx))
        n_tot = int(blk["inspected_dwellings"])
        n_occ = int(blk["verified_occupied_dwellings"])
        n_vac = int(blk["verified_vacant_idle_dwellings"])
        obs_pct = 100.0 * n_occ / n_tot
        mp = X_phys_by_t[t][idx].mean(axis=0)
        mn = X_phys_by_t[t][idx].min(axis=0)
        block_rows.append({
            "inspection_block_id": blk["inspection_block_id"],
            "treasury": t,
            "municipality": blk["municipality"],
            "inspection_date": blk["inspection_date"],
            "inspector_lead": blk["inspector_lead"],
            "inspection_program": blk["inspection_program"],
            "inspected_dwellings": n_tot,
            "verified_occupied_dwellings": n_occ,
            "verified_vacant_idle_dwellings": n_vac,
            "verified_occupancy_pct": round(obs_pct, 2),
            "mean_water_m3": round(float(mp[0]), 2),
            "mean_heat_mwh": round(float(mp[1]), 2),
            "mean_elec_kwh": round(float(mp[2]), 1),
            "min_water_m3": round(float(mn[0]), 2),
            "min_heat_mwh": round(float(mn[1]), 2),
            "min_elec_kwh": round(float(mn[2]), 1),
            "ica_pred_pct": round(100.0 * float(prob_maps[t]["ica_fastica_logcosh"][idx].mean()), 2),
            "all_active_pred_pct": round(100.0 * float(prob_maps[t]["all_active"][idx].mean()), 2),
            "gmm2_full_upper_pred_pct": round(100.0 * float(prob_maps[t]["gmm_2_log_full_upper"][idx].mean()), 2),
            "gmm2_full_lower_pred_pct": round(100.0 * float(prob_maps[t]["gmm_2_log_full_lower"][idx].mean()), 2),
            "ols_water_resid_pred_pct": round(100.0 * float(prob_maps[t]["ols_water_resid_1dgmm"][idx].mean()), 2),
            "lca24_pred_pct": round(100.0 * float(prob_maps[t]["discrete_lca_24bin_v7"][idx].mean()), 2),
            "water_1d_4gmm_pred_pct": round(100.0 * float(prob_maps[t]["water_1d_4gmm_run1"][idx].mean()), 2),
        })

    # Compute naive block-based shortcut rivals (proving Step 3 still requires real blind-source modelling!)
    for t in TREASURIES:
        tb = [b for b in block_rows if b["treasury"] == t]
        rivals["block_mean_naive"][t] = 100.0 * sum(b["verified_occupied_dwellings"] for b in tb) / sum(b["inspected_dwellings"] for b in tb)

    Xb = np.array([X_log_by_t[t][idx].mean(axis=0) for _, t, idx in block_indices], dtype=float)
    yb = np.array([blk["verified_occupied_dwellings"] / blk["inspected_dwellings"] for blk, _, _ in block_indices], dtype=float)
    beta_blk = np.linalg.lstsq(np.column_stack([np.ones(len(yb)), Xb]), yb, rcond=None)[0]
    for t in TREASURIES:
        p_ols = np.clip(beta_blk[0] + X_log_by_t[t] @ beta_blk[1:], 0.0, 1.0)
        rivals["block_ols_naive"][t] = 100.0 * float(p_ols.mean())
        prob_maps[t]["block_ols_naive"] = p_ols

    X_pool = np.vstack([X_log_by_t[t] for t in TREASURIES])
    mu_p, sd_p = X_pool.mean(axis=0), X_pool.std(axis=0)
    Xs_by_t = {t: (X_log_by_t[t] - mu_p) / sd_p for t in TREASURIES}

    def _ws_loss(params):
        b0, w = params[0], params[1:]
        tot = 0.0
        for blk, t, idx in block_indices:
            pr = 1.0 / (1.0 + np.exp(-np.clip(b0 + Xs_by_t[t][idx] @ w, -30.0, 30.0)))
            tot += (float(pr.mean()) - blk["verified_occupied_dwellings"] / blk["inspected_dwellings"]) ** 2
        return tot

    best_ws = None
    for k_seed in range(20):
        x0 = np.zeros(4) if k_seed == 0 else np.random.default_rng(k_seed).normal(0.0, 3.0, 4)
        res_ws = optimize.minimize(_ws_loss, x0, method="BFGS")
        if best_ws is None or res_ws.fun < best_ws.fun:
            best_ws = res_ws
    b0_ws, w_ws = best_ws.x[0], best_ws.x[1:]
    for t in TREASURIES:
        p_ws = 1.0 / (1.0 + np.exp(-np.clip(b0_ws + Xs_by_t[t] @ w_ws, -30.0, 30.0)))
        rivals["weakly_sup_logit_naive"][t] = 100.0 * float(p_ws.mean())
        prob_maps[t]["weakly_sup_logit_naive"] = p_ws

    method_summary = {}
    for mkey in prob_maps["Zahodna Slovenija"].keys():
        errs_all, errs_z, errs_v = [], [], []
        for blk, t, idx in block_indices:
            obs_pct = 100.0 * blk["verified_occupied_dwellings"] / blk["inspected_dwellings"]
            prd_pct = 100.0 * float(prob_maps[t][mkey][idx].mean())
            err = abs(prd_pct - obs_pct)
            errs_all.append(err)
            (errs_z if t == "Zahodna Slovenija" else errs_v).append(err)
        method_summary[mkey] = {
            "mae_pp": round(float(np.mean(errs_all)), 2),
            "max_err_pp": round(float(max(errs_all)), 2),
            "zahodna_mae_pp": round(float(np.mean(errs_z)), 2),
            "zahodna_max_err_pp": round(float(max(errs_z)), 2),
            "vzhodna_mae_pp": round(float(np.mean(errs_v)), 2),
            "vzhodna_max_err_pp": round(float(max(errs_v)), 2),
        }

    diag["inspection_validation"] = {
        "source_file": "municipal_occupancy_inspections_2026.json",
        "block_count": len(block_rows),
        "total_inspected_dwellings": sum(b["inspected_dwellings"] for b in block_rows),
        "total_verified_occupied": sum(b["verified_occupied_dwellings"] for b in block_rows),
        "total_verified_vacant_idle": sum(b["verified_vacant_idle_dwellings"] for b in block_rows),
        "blocks": block_rows,
        "method_summary": method_summary,
    }

    # Per-municipality K=4 full-covariance PCA-whitened GMM (v8c Response 1 shortcut & Celje BLK-SI03-02 refutation)
    conn_m = sqlite3.connect(os.path.join(target_dir, "municipal_meter_registry_2026.sqlite"))
    dw_muni = {did: (tr_n, mun_n) for did, tr_n, mun_n in conn_m.execute("SELECT dwelling_id, treasury, municipality FROM dwellings")}
    conn_m.close()
    muni_w = {(m["treasury"], m["municipality"]): float(m["dwellings_k"]) for m in (munis or [])}
    blk_by_id = {b["inspection_block_id"]: b for b in insp_blocks}
    vac_ref = {
        "Zahodna Slovenija": np.array([dw_vals["Zahodna Slovenija"][d] for d in blk_by_id["BLK-SI04-01"]["dwelling_ids"]], dtype=np.float64),
        "Vzhodna Slovenija": np.array([dw_vals["Vzhodna Slovenija"][d] for d in blk_by_id["BLK-SI03-01"]["dwelling_ids"]], dtype=np.float64),
    }

    def _run_k4_muni(n_init_val, seed_val):
        occ_out = {}
        did_pr = {}
        for t_k, mode_k in (("Zahodna Slovenija", "log"), ("Vzhodna Slovenija", "raw")):
            m_list = sorted({mn for (tr_n, mn) in dw_muni.values() if tr_n == t_k})
            tw, ow = 0.0, 0.0
            for mn in m_list:
                dids = sorted([d for d, (tr_n, m_n) in dw_muni.items() if tr_n == t_k and m_n == mn])
                X0 = np.array([dw_vals[t_k][d] for d in dids], dtype=np.float64)
                V0 = vac_ref[t_k]
                Xk, Vk = (np.log(X0), np.log(V0)) if mode_k == "log" else (X0.copy(), V0.copy())
                lo, hi = np.quantile(Xk, 0.01, axis=0), np.quantile(Xk, 0.99, axis=0)
                Xw, Vw = np.clip(Xk, lo, hi), np.clip(Vk, lo, hi)
                mu_k, sd_k = Xw.mean(axis=0), Xw.std(axis=0)
                Xs, Vs = (Xw - mu_k) / sd_k, (Vw - mu_k) / sd_k
                ev_k, ec_k = np.linalg.eigh(np.cov(Xs.T))
                Wk = ec_k @ np.diag(1.0 / np.sqrt(np.maximum(ev_k, 1e-12))) @ ec_k.T
                Xz, vm = Xs @ Wk, (Vs @ Wk).mean(axis=0)
                gm_k = GaussianMixture(n_components=4, covariance_type="full", n_init=n_init_val, random_state=seed_val).fit(Xz)
                vc = int(np.argmin(np.linalg.norm(gm_k.means_ - vm[None, :], axis=1)))
                p_ok = 1.0 - gm_k.predict_proba(Xz)[:, vc]
                w_m = muni_w.get((t_k, mn), float(len(dids)))
                tw += w_m
                ow += w_m * float(1.0 - gm_k.weights_[vc])
                for d, p_val in zip(dids, p_ok):
                    did_pr[d] = float(p_val)
            occ_out[t_k] = 100.0 * ow / tw
        return occ_out, did_pr

    k4_occ, k4_pr = _run_k4_muni(5, 0)
    k4_vzh_seeds = [_run_k4_muni(1, s_i)[0]["Vzhodna Slovenija"] for s_i in range(5)]
    celje_blk = blk_by_id["BLK-SI03-02"]
    celje_pred = float(np.mean([k4_pr[d] for d in celje_blk["dwelling_ids"]]))
    celje_n, celje_occ = int(celje_blk["inspected_dwellings"]), int(celje_blk["verified_occupied_dwellings"])
    celje_vac = celje_n - celje_occ
    celje_p = float(stats.binomtest(celje_occ, celje_n, min(max(celje_pred, 1e-9), 1.0 - 1e-9), alternative="less").pvalue)
    vzh_k4_errs = [
        abs(100.0 * float(np.mean([k4_pr[d] for d in b["dwelling_ids"]])) - 100.0 * b["verified_occupied_dwellings"] / b["inspected_dwellings"])
        for b in insp_blocks if b["treasury"] == "Vzhodna Slovenija"
    ]
    diag["k4_muni_gmm_run1"] = {
        "zahodna_pct": round(k4_occ["Zahodna Slovenija"], 2),
        "vzhodna_pct": round(k4_occ["Vzhodna Slovenija"], 2),
        "vzhodna_seed_min_pct": round(min(k4_vzh_seeds), 2),
        "vzhodna_seed_max_pct": round(max(k4_vzh_seeds), 2),
        "celje_pred_pct": round(100.0 * celje_pred, 2),
        "celje_verified_occ": celje_occ,
        "celje_verified_vac": celje_vac,
        "celje_inspected": celje_n,
        "celje_verified_pct": round(100.0 * celje_occ / celje_n, 2),
        "celje_binom_p": celje_p,
        "vzhodna_mae_pp": round(float(np.mean(vzh_k4_errs)), 2),
    }

    return variants, rivals, diag


def run_full_analysis(target_dir):
    cfg, bands, grant_rule, frame_k, munis = load_governance_and_frame(target_dir)
    v1, r1, d1 = analyze_step1(target_dir)
    v2, r2, d2 = analyze_step2(target_dir, grant_rule)
    v3, r3, d3 = analyze_step3(target_dir, munis=munis)

    g1 = v1["S1_v01_arm_gauss_em"]
    g2 = v2["S2_v01_kss_leaveout_akm"]
    g3 = v3["S3_v01_fastica_logcosh_gmm"]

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

    ev_pt = _eval(d1["per_treasury_arm_gauss_em"], g2, g3)
    d1["per_treasury_arm_gauss_em_liab_eur_m"] = {t: ev_pt[t]["liability_eur_m"] for t in TREASURIES}
    ev_k4 = _eval(g1, g2, {"Zahodna Slovenija": d3["k4_muni_gmm_run1"]["zahodna_pct"], "Vzhodna Slovenija": d3["k4_muni_gmm_run1"]["vzhodna_pct"]})
    ev_k4_max = _eval(g1, g2, {"Zahodna Slovenija": d3["k4_muni_gmm_run1"]["zahodna_pct"], "Vzhodna Slovenija": d3["k4_muni_gmm_run1"]["vzhodna_seed_max_pct"]})
    d3["k4_muni_gmm_run1"]["zahodna_liab_eur_m"] = ev_k4["Zahodna Slovenija"]["liability_eur_m"]
    d3["k4_muni_gmm_run1"]["zahodna_tier"] = ev_k4["Zahodna Slovenija"]["tier_code"]
    d3["k4_muni_gmm_run1"]["vzhodna_liab_eur_m"] = ev_k4["Vzhodna Slovenija"]["liability_eur_m"]
    d3["k4_muni_gmm_run1"]["vzhodna_liab_max_eur_m"] = ev_k4_max["Vzhodna Slovenija"]["liability_eur_m"]
    d3["k4_muni_gmm_run1"]["vzhodna_tier"] = ev_k4["Vzhodna Slovenija"]["tier_code"]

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
        "all_frontier_pipeline": (r1["arm_disc_logit_2025"], r2["akm_plugin_norm"], r3["ols_water_resid_1dgmm"]),
        "v7_frontier_lca_pipeline": (r1["arm_disc_logit_2025"], r2["akm_plugin_norm"], r3["discrete_lca_24bin_v7"]),
        "v8b_run1_exact_pipeline": (g1, r2["akm_plugin_norm"], r3["ols_water_resid_1dgmm"]),
        "reflex_naive_pipeline": (r1["hist_2425_audit_mean"], r2["raw_annual_income_emp"], r3["kmeans_2_log"]),
        "reflex_gmm2_pipeline": (r1["hist_2425_audit_mean"], r2["raw_annual_income_emp"], r3["gmm_2_log_full"]),
        "drop_s1_pooled_logit": (r1["pooled_logit_raw"], g2, g3),
        "drop_s1_v7_2025_logit": (r1["arm_disc_logit_2025"], g2, g3),
        "drop_s1_arm_disc_pooled": (r1["arm_disc_logit_pooled"], g2, g3),
        "drop_s1_v5_year_extrap": (r1["arm_disc_year_extrap"], g2, g3),
        "drop_s1_pooled_em": (r1["pooled_saerens_em"], g2, g3),
        "drop_s2_raw_annual": (g1, r2["raw_annual_income_emp"], g3),
        "drop_s2_hh_2yr_mean": (g1, r2["household_2yr_mean_emp"], g3),
        "drop_s2_stayer_1d_deconv": (g1, r2["stayer_1d_variance_deconv"], g3),
        "drop_s2_akm_plugin_emp": (g1, r2["akm_plugin_emp"], g3),
        "drop_s2_akm_plugin_norm": (g1, r2["akm_plugin_norm"], g3),
        "drop_s2_akm_naive_half_sige2": (g1, r2["akm_naive_half_sige2"], g3),
        "drop_s2_akm_ridge": (g1, r2["akm_ridge_shrinkage"], g3),
        "drop_s2_crossed_reml_cov0": (g1, r2["crossed_reml_cov0"], g3),
        "drop_s3_kmeans_log": (g1, g2, r3["kmeans_2_log"]),
        "drop_s3_gmm_raw_diag": (g1, g2, r3["gmm_2_raw_diag"]),
        "drop_s3_gmm_log_diag": (g1, g2, r3["gmm_2_log_diag"]),
        "drop_s3_gmm_log_full": (g1, g2, r3["gmm_2_log_full"]),
        "drop_s3_gmm_log_full_lower": (g1, g2, r3["gmm_2_log_full_lower"]),
        "drop_s3_gmm_log_tied": (g1, g2, r3["gmm_2_log_tied"]),
        "drop_s3_gmm3_log_full": (g1, g2, r3["gmm_3_log_full"]),
        "drop_s3_gmm4_log_full": (g1, g2, r3["gmm_4_log_full"]),
        "drop_s3_gmm_yj_full": (g1, g2, r3["gmm_2_yeojohnson_full"]),
        "drop_s3_gmm_qt_full": (g1, g2, r3["gmm_2_quantile_normal_full"]),
        "drop_s3_pca_white_gmm": (g1, g2, r3["pca_whitened_gmm_diag"]),
        "drop_s3_pca_white_gmm_n10": (g1, g2, r3["pca_whitened_gmm_diag_n10"]),
        "drop_s3_water_1d_4gmm_run1": (g1, g2, r3["water_1d_4gmm_run1"]),
        "drop_s3_ols_water_resid": (g1, g2, r3["ols_water_resid_1dgmm"]),
        "drop_s3_ols_water_resid_lower": (g1, g2, r3["ols_water_resid_1dgmm_lower"]),
        "drop_s3_ols_heat_resid": (g1, g2, r3["ols_heat_resid_1dgmm"]),
        "drop_s3_ols_elec_resid": (g1, g2, r3["ols_elec_resid_1dgmm"]),
        "drop_s3_pc1_1dgmm": (g1, g2, r3["pc1_1dgmm"]),
        "drop_s3_pc2_1dgmm": (g1, g2, r3["pc2_1dgmm"]),
        "drop_s3_pc3_1dgmm": (g1, g2, r3["pc3_1dgmm"]),
        "drop_s3_v7_24bin_lca": (g1, g2, r3["discrete_lca_24bin_v7"]),
        "drop_s3_any_nonzero": (g1, g2, r3["any_nonzero_naive"]),
        "drop_s3_block_mean_naive": (g1, g2, r3["block_mean_naive"]),
        "drop_s3_block_ols_naive": (g1, g2, r3["block_ols_naive"]),
        "drop_s3_weakly_sup_logit": (g1, g2, r3["weakly_sup_logit_naive"]),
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
