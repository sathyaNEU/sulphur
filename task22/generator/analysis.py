#!/usr/bin/env python3
"""
task22/generator/analysis.py
============================
Reads strictly from task22/target/ CSVs (zero imports from core.py for any
estimates), conforms raw operational extracts per Directive PAV-OPS-2028-11
Section 5, computes all four independent subsystem estimates (E1..E4), all
14 defensible variants per step (38,416 Cartesian combinations), all hurried/
frontier/shortcut routes, all four closed diagnostic checks (F1..F4), +/-20%
forcing perturbations, and emits:
  - task22/generator/figures.json
  - task22/generator/effort.json
"""
import datetime as dt
import itertools
import json
import math
import os
import sys

import numpy as np
import pandas as pd
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")

DISTRICTS = ["Kajaani", "Kokkola", "Kuopio", "Oulu", "Rovaniemi", "Vaasa"]
WINDOW_NAMES = {0: "Defer 2029", 1: "Autumn 2028", 2: "Spring 2028"}
WINDOW_SHORT = {0: "Defer", 1: "Autumn", 2: "Spring"}
GRADE_MAP = {"G1_HEALTHY": 0, "G2_WATCH": 1, "G3_DEGRADED": 2, "G4_CRITICAL": 3}


def _canon_district(s):
    return s.astype(str).str.strip().str.title()


def _parse_mixed_date(series):
    """Parse mixed ISO YYYY-MM-DD and Finnish DD.MM.YYYY calendar strings."""
    s = series.astype(str).str.strip()
    is_fin = s.str.contains(r"\.", regex=True)
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    if (~is_fin).any():
        out.loc[~is_fin] = pd.to_datetime(s.loc[~is_fin], format="%Y-%m-%d")
    if is_fin.any():
        out.loc[is_fin] = pd.to_datetime(s.loc[is_fin], format="%d.%m.%Y")
    assert not out.isna().any(), "Unparsed dates remain"
    return out


def _conform_table(path, id_col, has_status=True):
    df = pd.read_csv(path)
    raw_n = len(df)
    if has_status and "export_batch" in df.columns:
        # Sort so canonical batch precedes retry batch before dropping duplicate IDs
        is_retry = df["export_batch"].astype(str).str.endswith("_RETRY")
        df = df.loc[np.argsort(is_retry.to_numpy(dtype=int), kind="mergesort")]
    df_dedup = df.drop_duplicates(subset=[id_col], keep="first").copy()
    dedup_n = len(df_dedup)
    if has_status and "record_status" in df_dedup.columns:
        df_val = df_dedup[df_dedup["record_status"].astype(str).str.strip().str.upper() == "VALID"].copy()
    else:
        df_val = df_dedup
    if "district" in df_val.columns:
        df_val["district"] = _canon_district(df_val["district"])
        bad = set(df_val["district"].unique()) - set(DISTRICTS)
        assert not bad, f"Unexpected districts in {path}: {bad}"
    return df_val.reset_index(drop=True), {"raw": int(raw_n), "dedup": int(dedup_n), "valid": int(len(df_val))}


def _window_code(val, lines):
    if val < lines[0]:
        return 0
    if val < lines[1]:
        return 1
    return 2


def _call_vec(tot_map, lines):
    return tuple(_window_code(tot_map[d], lines) for d in DISTRICTS)


def _call_str(vec):
    parts = [f"{d}:{WINDOW_SHORT[c]}" for d, c in zip(DISTRICTS, vec)]
    spring = [d for d, c in zip(DISTRICTS, vec) if c == 2]
    autumn = [d for d, c in zip(DISTRICTS, vec) if c == 1]
    defer = [d for d, c in zip(DISTRICTS, vec) if c == 0]
    return (
        f"Spring 2028 ({', '.join(spring) if spring else 'none'}); "
        f"Autumn 2028 ({', '.join(autumn) if autumn else 'none'}); "
        f"Defer 2029 ({', '.join(defer) if defer else 'none'}) "
        f"[{','.join(parts)}]"
    )


def _huber_slope(x, y, c=1.345, iters=15):
    X = np.column_stack([np.ones_like(x), x])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    for _ in range(iters):
        r = y - X @ beta
        s = np.median(np.abs(r)) / 0.6745 + 1e-9
        u = np.abs(r) / (c * s)
        w = np.where(u <= 1.0, 1.0, 1.0 / u)
        Xw = X * w[:, None]
        beta = np.linalg.lstsq(Xw, y * w, rcond=None)[0]
    return float(beta[0]), float(beta[1]), y - X @ beta


def _deming_slope(x, y, delta=29.16):
    xm, ym = x - x.mean(), y - y.mean()
    sxx = np.mean(xm * xm)
    syy = np.mean(ym * ym)
    sxy = np.mean(xm * ym)
    diff = syy - delta * sxx
    k = (diff + math.sqrt(diff * diff + 4.0 * delta * sxy * sxy)) / (2.0 * sxy + 1e-12)
    b0 = float(y.mean() - k * x.mean())
    return b0, float(k), y - (b0 + k * x)


def _fit_poisson_glm(X, y, l2=0.0):
    p = X.shape[1]
    b = np.zeros(p)
    b[0] = math.log(max(float(np.mean(y)), 1e-4))
    reg = np.eye(p) * l2
    reg[0, 0] = 0.0
    for _ in range(25):
        eta = np.clip(X @ b, -8.0, 8.0)
        mu = np.exp(eta)
        g = X.T @ (y - mu) - reg @ b
        H = -(X.T * mu) @ X - reg - 1e-9 * np.eye(p)
        step = np.linalg.solve(-H, g)
        b_new = b + step
        if np.max(np.abs(step)) < 1e-7:
            b = b_new
            break
        b = b_new
    return b


def _emiss_mat(eps):
    E = np.full((4, 4), eps / 3.0)
    np.fill_diagonal(E, 1.0 - eps)
    return E


def _hmm_estimate_hist(Y_h, mwh_h):
    codes = Y_h[:, 0] * 64 + Y_h[:, 1] * 16 + Y_h[:, 2] * 4 + Y_h[:, 3]
    uc, cnt = np.unique(codes, return_counts=True)
    y0, y1, y2, y3 = (uc // 64) % 4, (uc // 16) % 4, (uc // 4) % 4, uc % 4
    cnt_f = cnt.astype(float)

    C = np.zeros((4, 4))
    for t in range(3):
        np.add.at(C, (Y_h[:, t], Y_h[:, t + 1]), 1.0)
    P_obs = C / np.maximum(C.sum(axis=1, keepdims=True), 1.0)

    P_warm = np.array([
        [0.90, 0.09, 0.01, 0.00],
        [0.01, 0.87, 0.11, 0.01],
        [0.00, 0.01, 0.86, 0.13],
        [0.00, 0.00, 0.01, 0.99],
    ])
    P = 0.5 * P_obs + 0.5 * P_warm
    P = P / P.sum(axis=1, keepdims=True)
    pi1 = np.bincount(Y_h[:, 0], minlength=4).astype(float) / len(Y_h)
    eps = 0.03

    for _ in range(30):
        E = _emiss_mat(eps)
        a0 = pi1[None, :] * E[:, y0].T
        a1 = (a0 @ P) * E[:, y1].T
        a2 = (a1 @ P) * E[:, y2].T
        a3 = (a2 @ P) * E[:, y3].T
        lik = np.maximum(np.sum(a3, axis=1, keepdims=True), 1e-300)

        b3 = np.ones_like(a3)
        b2 = (b3 * E[:, y3].T) @ P.T
        b1 = (b2 * E[:, y2].T) @ P.T
        b0 = (b1 * E[:, y1].T) @ P.T

        g0, g1, g2, g3 = (a0 * b0) / lik, (a1 * b1) / lik, (a2 * b2) / lik, (a3 * b3) / lik
        pi1 = (cnt_f @ g0) / np.sum(cnt_f)
        xi = np.zeros((4, 4))
        for a_t, b_np, y_np in [(a0, b1, y1), (a1, b2, y2), (a2, b3, y3)]:
            be = b_np * E[:, y_np].T
            w_a = (cnt_f[:, None] / lik) * a_t
            xi += (w_a.T @ be) * P
        P = xi / np.maximum(xi.sum(axis=1, keepdims=True), 1e-12)
        match = sum(np.dot(cnt_f, g[np.arange(len(uc)), yv]) for g, yv in [(g0, y0), (g1, y1), (g2, y2), (g3, y3)])
        eps = float(np.clip(1.0 - match / (4.0 * np.sum(cnt_f)), 0.002, 0.35))

    E_h = _emiss_mat(eps)
    a0 = pi1[None, :] * E_h[:, y0].T
    a1 = (a0 @ P) * E_h[:, y1].T
    a2 = (a1 @ P) * E_h[:, y2].T
    a3 = (a2 @ P) * E_h[:, y3].T
    post_u = a3 / np.maximum(np.sum(a3, axis=1, keepdims=True), 1e-300)
    lut = np.zeros((256, 4))
    lut[uc] = post_u
    W_post = lut[codes]
    mu_z_hat = np.maximum(np.linalg.lstsq(W_post, mwh_h, rcond=None)[0], 0.001)
    mu_raw_q4 = np.array([float(np.mean(mwh_h[Y_h[:, 3] == k])) for k in range(4)])
    return P, eps, mu_z_hat, mu_raw_q4


def _hmm_fit_district(Y, P_mat, init_eps=0.35, method="BFGS"):
    codes = Y[:, 0] * 64 + Y[:, 1] * 16 + Y[:, 2] * 4 + Y[:, 3]
    uc, cnt = np.unique(codes, return_counts=True)
    y0, y1, y2, y3 = (uc // 64) % 4, (uc // 16) % 4, (uc // 4) % 4, uc % 4
    cnt_f = cnt.astype(float)

    def unpack(theta):
        z = np.array([theta[0], theta[1], theta[2], 0.0])
        z = z - np.max(z)
        pi1 = np.exp(z)
        pi1 = pi1 / np.sum(pi1)
        eps = 0.005 + 0.695 / (1.0 + math.exp(-float(np.clip(theta[3], -12, 12))))
        return pi1, eps

    def nll(theta):
        pi1, eps = unpack(theta)
        E = _emiss_mat(eps)
        a0 = pi1[None, :] * E[:, y0].T
        a1 = (a0 @ P_mat) * E[:, y1].T
        a2 = (a1 @ P_mat) * E[:, y2].T
        a3 = (a2 @ P_mat) * E[:, y3].T
        lik = np.maximum(np.sum(a3, axis=1), 1e-300)
        return -float(np.dot(cnt_f, np.log(lik)))

    x0 = np.array([0.0, 0.0, 0.0, math.log((init_eps - 0.005) / (0.70 - init_eps))])
    res = minimize(nll, x0, method=method)
    pi1_hat, eps_hat = unpack(res.x)
    E = _emiss_mat(eps_hat)
    a0 = pi1_hat[None, :] * E[:, y0].T
    a1 = (a0 @ P_mat) * E[:, y1].T
    a2 = (a1 @ P_mat) * E[:, y2].T
    a3 = (a2 @ P_mat) * E[:, y3].T
    post_z4 = a3 / np.maximum(np.sum(a3, axis=1, keepdims=True), 1e-300)
    q4_latent_counts = cnt_f @ post_z4
    return pi1_hat, eps_hat, q4_latent_counts, E


def run_step1(target_dir, outlook_map):
    df_s, c_s = _conform_table(os.path.join(target_dir, "xfmr_scada_provisional_2023_2026.csv"), "episode_id")
    df_r, c_r = _conform_table(os.path.join(target_dir, "xfmr_engineer_postmortem_2023_2026.csv"), "review_id")
    df_f, c_f = _conform_table(os.path.join(target_dir, "xfmr_fiber_blind_audit_2023_2026.csv"), "fiber_audit_id")

    # Verify calendar dates parse cleanly
    _ = _parse_mixed_date(df_s["event_date"])
    _ = _parse_mixed_date(df_r["review_date"])

    m = df_s.merge(df_r[["episode_id", "reviewed_outage_mwh"]], on="episode_id", how="left")
    m = m.merge(df_f[["episode_id", "fiber_verified_mwh"]], on="episode_id", how="left")
    m["is_pilot"] = m["substation_class"].astype(str).str.strip() == "FIBER_PILOT"
    m["audited"] = m["reviewed_outage_mwh"].notna()

    # Global pilot pools for pooled k and global SCADA-only OLS
    mp_all = m["is_pilot"].to_numpy()
    X_all = np.log(m.loc[mp_all, "fiber_verified_mwh"].to_numpy() / m.loc[mp_all, "provisional_scada_mwh"].to_numpy())
    Y_all = np.log(m.loc[mp_all, "reviewed_outage_mwh"].to_numpy() / m.loc[mp_all, "provisional_scada_mwh"].to_numpy())
    k_pool = float(np.cov(X_all, Y_all, ddof=1)[0, 1] / np.var(X_all, ddof=1))
    ls_all = np.log(m.loc[mp_all, "provisional_scada_mwh"].to_numpy())
    lf_all = np.log(m.loc[mp_all, "fiber_verified_mwh"].to_numpy())
    A_glob = np.column_stack([np.ones_like(ls_all), ls_all])
    b_glob = np.linalg.lstsq(A_glob, lf_all, rcond=None)[0]
    sig2_glob = float(np.mean((lf_all - A_glob @ b_glob) ** 2))

    golden = {}
    variants = {f"V1_{i:02d}": {} for i in range(14)}
    raw_rev, pilot_ratio, pilot_inv_ols, pilot_inv_ols_all_leg, pooled_k_novar, over_k = {}, {}, {}, {}, {}, {}
    params_by_d = {}
    f1_obs_vals, f1_gold_vals, f1_raw_vals, f1_pool_vals, f1_inv_vals = [], [], [], [], []
    oos_se_eb, oos_se_ols = [], []

    for d in DISTRICTS:
        sub = m[m["district"] == d]
        sc = float(outlook_map[d]["xfmr_load_scale_2028"]) / 4.0
        mp = sub["is_pilot"].to_numpy()
        ml = ~mp
        mla = ml & sub["audited"].to_numpy()
        mlu = ml & (~sub["audited"].to_numpy())

        scada = sub["provisional_scada_mwh"].to_numpy(dtype=float)
        rev = sub["reviewed_outage_mwh"].to_numpy(dtype=float)
        fib = sub["fiber_verified_mwh"].to_numpy(dtype=float)
        yr = sub["event_year"].to_numpy(dtype=int)
        sids = sub["substation_id"].to_numpy()

        x_p = np.log(fib[mp] / scada[mp])
        y_p = np.log(rev[mp] / scada[mp])
        y_la = np.log(rev[mla] / scada[mla])

        Xp = np.column_stack([np.ones_like(x_p), x_p])
        beta = np.linalg.lstsq(Xp, y_p, rcond=None)[0]
        k_hat = float(beta[1])
        resid = y_p - Xp @ beta
        sig2_r = float(np.sum(resid ** 2) / (len(x_p) - 2))

        mu_y_leg = float(np.mean(y_la))
        var_y_leg = float(np.var(y_la, ddof=1))
        mu_leg = mu_y_leg / k_hat
        var_leg = max((var_y_leg - sig2_r) / (k_hat ** 2), 0.0)
        mult_leg = math.exp(mu_leg + 0.5 * var_leg)

        pil_sum = float(np.sum(fib[mp]))
        leg_scada_sum = float(np.sum(scada[ml]))
        golden[d] = (pil_sum + leg_scada_sum * mult_leg) * sc

        params_by_d[d] = {
            "n_episodes": int(len(sub)), "n_pilot": int(mp.sum()),
            "n_leg_audited": int(mla.sum()), "n_leg_unaudited": int(mlu.sum()),
            "b0_pilot": round(float(beta[0]), 6), "k_hat": round(k_hat, 6),
            "sig_rev": round(math.sqrt(sig2_r), 6), "mu_y_leg": round(mu_y_leg, 6),
            "var_y_leg": round(var_y_leg, 6), "mu_leg_hat": round(mu_leg, 6),
            "sig_leg_hat": round(math.sqrt(var_leg), 6), "mult_leg": round(mult_leg, 6),
            "pil_sum_4yr": round(pil_sum, 4), "leg_scada_4yr": round(leg_scada_sum, 4),
            "scale_2028": float(outlook_map[d]["xfmr_load_scale_2028"]),
        }

        # 14 Defensible Variants
        variants["V1_00"][d] = golden[d]
        k_ni = float(np.dot(x_p, y_p) / np.dot(x_p, x_p))
        s2_ni = float(np.sum((y_p - k_ni * x_p) ** 2) / (len(x_p) - 1))
        variants["V1_01"][d] = (pil_sum + leg_scada_sum * math.exp(mu_y_leg / k_ni + 0.5 * max((var_y_leg - s2_ni) / (k_ni ** 2), 0.0))) * sc

        _, k_dm, r_dm = _deming_slope(x_p, y_p, delta=29.16)
        s2_dm = float(np.var(r_dm, ddof=2))
        variants["V1_02"][d] = (pil_sum + leg_scada_sum * math.exp(mu_y_leg / k_dm + 0.5 * max((var_y_leg - s2_dm) / (k_dm ** 2), 0.0))) * sc

        _, k_hb, r_hb = _huber_slope(x_p, y_p)
        s2_hb = float(np.var(r_hb, ddof=2))
        variants["V1_03"][d] = (pil_sum + leg_scada_sum * math.exp(mu_y_leg / k_hb + 0.5 * max((var_y_leg - s2_hb) / (k_hb ** 2), 0.0))) * sc

        r2_leg = (k_hat ** 2 * var_leg) / (k_hat ** 2 * var_leg + sig2_r + 1e-12)
        post_mean_la = (1.0 - r2_leg) * mu_leg + r2_leg * (y_la / k_hat)
        post_var_la = (1.0 - r2_leg) * var_leg
        eb_la_sum = float(np.sum(scada[mla] * np.exp(post_mean_la + 0.5 * post_var_la)))
        variants["V1_04"][d] = (pil_sum + eb_la_sum + float(np.sum(scada[mlu])) * mult_leg) * sc

        eb_la_mean = float(np.mean(np.exp(post_mean_la + 0.5 * post_var_la)))
        variants["V1_05"][d] = (pil_sum + eb_la_sum + float(np.sum(scada[mlu])) * eb_la_mean) * sc

        pil_mult = float(np.mean(fib[mp] / scada[mp]))
        variants["V1_06"][d] = (float(np.sum(scada[mp])) * pil_mult + leg_scada_sum * mult_leg) * sc

        s2_p2 = sig2_r * 0.90 + 0.10 * (0.135 ** 2)
        variants["V1_07"][d] = (pil_sum + leg_scada_sum * math.exp(mu_y_leg / k_hat + 0.5 * max((var_y_leg - s2_p2) / (k_hat ** 2), 0.0))) * sc

        w_p, w_la = scada[mp], scada[mla]
        Xw = Xp * np.sqrt(w_p)[:, None]
        b_w = np.linalg.lstsq(Xw, y_p * np.sqrt(w_p), rcond=None)[0]
        k_w = float(b_w[1])
        s2_w = float(np.average((y_p - Xp @ b_w) ** 2, weights=w_p))
        mu_yw = float(np.average(y_la, weights=w_la))
        var_yw = float(np.average((y_la - mu_yw) ** 2, weights=w_la))
        variants["V1_08"][d] = (pil_sum + leg_scada_sum * math.exp(mu_yw / k_w + 0.5 * max((var_yw - s2_w) / (k_w ** 2), 0.0))) * sc

        m3p, m3la = mp & (yr >= 2024), mla & (yr >= 2024)
        x3, y3 = np.log(fib[m3p] / scada[m3p]), np.log(rev[m3p] / scada[m3p])
        X3 = np.column_stack([np.ones_like(x3), x3])
        b3 = np.linalg.lstsq(X3, y3, rcond=None)[0]
        k3 = float(b3[1])
        s2_3 = float(np.sum((y3 - X3 @ b3) ** 2) / (len(x3) - 2))
        y3la = np.log(rev[m3la] / scada[m3la])
        variants["V1_09"][d] = (pil_sum + leg_scada_sum * math.exp(float(np.mean(y3la)) / k3 + 0.5 * max((float(np.var(y3la, ddof=1)) - s2_3) / (k3 ** 2), 0.0))) * sc

        Xll = np.column_stack([np.ones_like(x_p), np.log(scada[mp]), np.log(fib[mp])])
        bll = np.linalg.lstsq(Xll, np.log(rev[mp]), rcond=None)[0]
        k_ll = float(bll[2])
        s2_ll = float(np.sum((np.log(rev[mp]) - Xll @ bll) ** 2) / (len(x_p) - 3))
        variants["V1_10"][d] = (pil_sum + leg_scada_sum * math.exp(mu_y_leg / k_ll + 0.5 * max((var_y_leg - s2_ll) / (k_ll ** 2), 0.0))) * sc

        lo, hi = np.percentile(y_la, [2, 98])
        yt = y_la[(y_la >= lo) & (y_la <= hi)]
        variants["V1_11"][d] = (pil_sum + leg_scada_sum * math.exp(float(np.mean(yt)) / k_hat + 0.5 * max((float(np.var(yt, ddof=1)) / 0.835 - sig2_r) / (k_hat ** 2), 0.0))) * sc

        variants["V1_12"][d] = (pil_sum + leg_scada_sum * math.exp(mu_leg + 0.5 * float(np.var(x_p, ddof=1)))) * sc

        subs_u = np.unique(sids[mla])
        sub_means = np.array([np.mean(np.log(rev[mla & (sids == s)] / scada[mla & (sids == s)])) for s in subs_u])
        variants["V1_13"][d] = (pil_sum + leg_scada_sum * math.exp(float(np.mean(sub_means)) / k_hat + 0.5 * var_leg)) * sc

        # Wrong / Hurried / Frontier-Trap Routes
        r_mult = float(np.mean(rev[mla] / scada[mla]))
        raw_rev[d] = (pil_sum + float(np.sum(rev[mla])) + float(np.sum(scada[mlu])) * r_mult) * sc

        p_ratio = float(np.sum(fib[mp]) / np.sum(scada[mp]))
        pilot_ratio[d] = float(np.sum(scada)) * p_ratio * sc

        Xinv = np.column_stack([np.ones_like(x_p), np.log(scada[mp]), np.log(rev[mp])])
        binv = np.linalg.lstsq(Xinv, np.log(fib[mp]), rcond=None)[0]
        s2_inv = float(np.mean((np.log(fib[mp]) - Xinv @ binv) ** 2))
        pred_la = np.exp(binv[0] + binv[1] * np.log(scada[mla]) + binv[2] * np.log(rev[mla]) + 0.5 * s2_inv)
        pred_lu = np.exp(b_glob[0] + b_glob[1] * np.log(scada[mlu]) + 0.5 * sig2_glob)
        pilot_inv_ols[d] = (pil_sum + float(np.sum(pred_la)) + float(np.sum(pred_lu))) * sc
        inv_mult = float(np.sum(pred_la) / np.sum(scada[mla]))
        pilot_inv_ols_all_leg[d] = (pil_sum + float(np.sum(pred_la)) + float(np.sum(scada[mlu])) * inv_mult) * sc

        pooled_k_novar[d] = (pil_sum + leg_scada_sum * math.exp(mu_y_leg / k_pool)) * sc

        k_min = 0.19
        over_k[d] = (pil_sum + leg_scada_sum * math.exp(mu_y_leg / k_min + 0.5 * max((var_y_leg - sig2_r) / (k_min ** 2), 0.0))) * sc

        # 2026 F1 check
        tr_p, te_p = mp & (yr <= 2025), mp & (yr == 2026)
        tr_la, te_la = mla & (yr <= 2025), mla & (yr == 2026)
        x_tr, y_tr = np.log(fib[tr_p] / scada[tr_p]), np.log(rev[tr_p] / scada[tr_p])
        x_te, y_te = np.log(fib[te_p] / scada[te_p]), np.log(rev[te_p] / scada[te_p])
        y_tr_la, y_te_la = np.log(rev[tr_la] / scada[tr_la]), np.log(rev[te_la] / scada[te_la])

        Xtr = np.column_stack([np.ones_like(x_tr), x_tr])
        btr = np.linalg.lstsq(Xtr, y_tr, rcond=None)[0]
        k_tr = float(btr[1])
        s2_tr = float(np.sum((y_tr - Xtr @ btr) ** 2) / (len(x_tr) - 2))
        var_x_tr = float(np.var(x_tr, ddof=1))
        r2_pil_tr = (k_tr ** 2 * var_x_tr) / (k_tr ** 2 * var_x_tr + s2_tr + 1e-12)
        pred_eb_te = (1.0 - r2_pil_tr) * float(np.mean(x_tr)) + r2_pil_tr * (y_te / k_tr)

        Xinv_tr = np.column_stack([np.ones_like(x_tr), np.log(scada[tr_p]), np.log(rev[tr_p])])
        binv_tr = np.linalg.lstsq(Xinv_tr, np.log(fib[tr_p]), rcond=None)[0]
        pred_ols_te = binv_tr[0] + binv_tr[1] * np.log(scada[te_p]) + binv_tr[2] * np.log(rev[te_p]) - np.log(scada[te_p])
        oos_se_eb.append(np.mean((x_te - pred_eb_te) ** 2))
        oos_se_ols.append(np.mean((x_te - pred_ols_te) ** 2))

        f1_obs_vals.append(float(np.mean(y_te_la)))
        f1_gold_vals.append(float(np.mean(y_tr_la)))
        f1_raw_vals.append(k_tr * float(np.mean(y_tr_la)))
        f1_pool_vals.append((k_tr / k_pool) * float(np.mean(y_tr_la)))
        pred_d_inv_tr = binv_tr[0] + binv_tr[1] * np.log(scada[tr_la]) + binv_tr[2] * np.log(rev[tr_la]) - np.log(scada[tr_la])
        f1_inv_vals.append(k_tr * float(np.mean(pred_d_inv_tr)))

    i_ou, i_ku = DISTRICTS.index("Oulu"), DISTRICTS.index("Kuopio")
    f1 = {
        "truth": round(f1_obs_vals[i_ou] - f1_obs_vals[i_ku], 4),
        "golden": round(f1_gold_vals[i_ou] - f1_gold_vals[i_ku], 4),
        "raw": round(f1_raw_vals[i_ou] - f1_raw_vals[i_ku], 4),
        "pilot_inv_ols": round(f1_inv_vals[i_ou] - f1_inv_vals[i_ku], 4),
        "pooled": round(f1_pool_vals[i_ou] - f1_pool_vals[i_ku], 4),
        "pilot_oos_rmse_eb": round(float(math.sqrt(np.mean(oos_se_eb))), 4),
        "pilot_oos_rmse_ols": round(float(math.sqrt(np.mean(oos_se_ols))), 4),
    }
    return {
        "counts": {"xfmr_scada": c_s, "xfmr_review": c_r, "xfmr_fiber": c_f},
        "params": params_by_d, "k_pool": round(k_pool, 6),
        "golden": golden, "variants": variants, "raw": raw_rev, "rigorous": pilot_ratio,
        "pilot_inv_ols": pilot_inv_ols, "pilot_inv_ols_all_leg": pilot_inv_ols_all_leg,
        "one_fact": pooled_k_novar, "over": over_k, "f1": f1,
    }


def run_step2(target_dir):
    df_reg, c_reg = _conform_table(os.path.join(target_dir, "conductor_span_register.csv"), "span_id", has_status=False)
    df_pan, c_pan = _conform_table(os.path.join(target_dir, "conductor_span_panel_2021_2026.csv"), "panel_record_id")
    df_bus, c_bus = _conform_table(os.path.join(target_dir, "busbar_angle_telemetry_2021_2026.csv"), "telemetry_id")

    # Convert mrad to degrees per Directive Section 5
    is_mrad = df_bus["unit_code"].astype(str).str.strip().str.lower() == "mrad"
    df_bus["angle_deg"] = np.where(
        is_mrad,
        df_bus["measured_angle_raw"].to_numpy(dtype=float) * (180.0 / (1000.0 * math.pi)),
        df_bus["measured_angle_raw"].to_numpy(dtype=float),
    )

    bus_agg = df_bus.groupby("span_id", as_index=False).agg(
        mean_angle_deg=("angle_deg", "mean"),
        med_angle_deg=("angle_deg", "median"),
        nom_ref_deg=("nominal_tap_ref_deg", "first"),
    )
    bus_agg["r_hat"] = (bus_agg["mean_angle_deg"] - bus_agg["nom_ref_deg"]) / 10.0
    bus_agg["r_med"] = (bus_agg["med_angle_deg"] - bus_agg["nom_ref_deg"]) / 10.0
    bus_agg["raw_ang"] = bus_agg["mean_angle_deg"] / 10.0

    reg = df_reg.merge(bus_agg, on="span_id", how="left")
    pan = df_pan.merge(bus_agg, on="span_id", how="left")
    assert not reg["r_hat"].isna().any() and not pan["r_hat"].isna().any()

    d_idx = {d: i for i, d in enumerate(DISTRICTS)}
    di_arr = pan["district"].map(d_idx).to_numpy(dtype=int)
    yr_arr = pan["panel_year"].to_numpy(dtype=int)
    kv_arr = (pan["voltage_kv"].to_numpy(dtype=float) > 150.0).astype(float)
    len_raw = pan["length_km"].to_numpy(dtype=float)
    ln_arr = np.log(len_raw)
    ag_arr = pan["conductor_age"].to_numpy(dtype=float)
    sh_arr = pan["dispatch_shift_pct"].to_numpy(dtype=float)
    y_arr = pan["forced_outage_mwh"].to_numpy(dtype=float)
    ly_arr = np.log(y_arr)
    r_pan = pan["r_hat"].to_numpy(dtype=float)
    rm_pan = pan["r_med"].to_numpy(dtype=float)
    raw_pan = pan["raw_ang"].to_numpy(dtype=float)

    di_28 = reg["district"].map(d_idx).to_numpy(dtype=int)
    kv_28 = (reg["voltage_kv"].to_numpy(dtype=float) > 150.0).astype(float)
    ln_28 = np.log(reg["length_km"].to_numpy(dtype=float))
    ag_28 = reg["conductor_age_2026"].to_numpy(dtype=float) + 2.0
    sh_28 = reg["planned_dispatch_shift_2028_pct"].to_numpy(dtype=float)
    r_28 = reg["r_hat"].to_numpy(dtype=float)
    rm_28 = reg["r_med"].to_numpy(dtype=float)
    raw_28 = reg["raw_ang"].to_numpy(dtype=float)

    def design_base(di_v, kv_v, ag_v, ln_v):
        D = np.zeros((len(di_v), len(DISTRICTS)))
        D[np.arange(len(di_v)), di_v] = 1.0
        return np.column_stack([D, kv_v, ag_v, ln_v])

    def fit_predict_ols(X_tr, ly_tr, X_te, di_te, ridge=0.0, duan=False, w_tr=None):
        if w_tr is not None:
            sw = np.sqrt(w_tr)
            Xw, yw = X_tr * sw[:, None], ly_tr * sw
        else:
            Xw, yw = X_tr, ly_tr
        p = Xw.shape[1]
        b = np.linalg.solve(Xw.T @ Xw + ridge * np.eye(p), Xw.T @ yw)
        res = ly_tr - X_tr @ b
        smear = float(np.mean(np.exp(res))) if duan else math.exp(0.5 * float(np.sum(res ** 2) / (len(ly_tr) - p)))
        pred = np.exp(X_te @ b) * smear
        return {d: float(np.sum(pred[di_te == i])) for i, d in enumerate(DISTRICTS)}, b, smear

    def fit_predict_gamma(X_tr, y_tr, X_te, di_te):
        b = np.linalg.lstsq(X_tr, np.log(y_tr), rcond=None)[0]
        for _ in range(15):
            eta = np.clip(X_tr @ b, -10, 10)
            mu = np.exp(eta)
            z = eta + (y_tr - mu) / mu
            b_new = np.linalg.lstsq(X_tr, z, rcond=None)[0]
            if np.max(np.abs(b_new - b)) < 1e-8:
                b = b_new
                break
            b = b_new
        pred = np.exp(X_te @ b)
        return {d: float(np.sum(pred[di_te == i])) for i, d in enumerate(DISTRICTS)}, b

    X_gold_tr = np.column_stack([design_base(di_arr, kv_arr, ag_arr, ln_arr), r_pan * sh_arr, np.abs(sh_arr)])
    X_gold_te = np.column_stack([design_base(di_28, kv_28, ag_28, ln_28), r_28 * sh_28, np.abs(sh_28)])
    golden, b_gold, sm_gold = fit_predict_ols(X_gold_tr, ly_arr, X_gold_te, di_28, duan=True)

    variants = {"V2_00": golden}
    variants["V2_01"], _, _ = fit_predict_ols(X_gold_tr, ly_arr, X_gold_te, di_28, duan=False)
    variants["V2_02"], _ = fit_predict_gamma(X_gold_tr, y_arr, X_gold_te, di_28)
    variants["V2_03"], _, _ = fit_predict_ols(X_gold_tr, ly_arr, X_gold_te, di_28, ridge=5.0, duan=True)
    variants["V2_04"], _, _ = fit_predict_ols(
        np.column_stack([design_base(di_arr, kv_arr, ag_arr, ln_arr), r_pan * sh_arr]), ly_arr,
        np.column_stack([design_base(di_28, kv_28, ag_28, ln_28), r_28 * sh_28]), di_28, duan=True,
    )
    variants["V2_05"], _, _ = fit_predict_ols(
        np.column_stack([X_gold_tr, r_pan, sh_arr]), ly_arr,
        np.column_stack([X_gold_te, r_28, sh_28]), di_28, duan=True,
    )
    variants["V2_06"], _, _ = fit_predict_ols(
        np.column_stack([X_gold_tr, ln_arr ** 2]), ly_arr,
        np.column_stack([X_gold_te, ln_28 ** 2]), di_28, duan=True,
    )
    rs_tr, rs_te = r_pan * sh_arr, r_28 * sh_28
    variants["V2_07"], _, _ = fit_predict_ols(
        np.column_stack([design_base(di_arr, kv_arr, ag_arr, ln_arr), np.maximum(rs_tr, 0), np.minimum(rs_tr, 0), np.abs(sh_arr)]), ly_arr,
        np.column_stack([design_base(di_28, kv_28, ag_28, ln_28), np.maximum(rs_te, 0), np.minimum(rs_te, 0), np.abs(sh_28)]), di_28, duan=True,
    )
    m5, m4 = yr_arr >= 2022, yr_arr >= 2023
    variants["V2_08"], _, _ = fit_predict_ols(X_gold_tr[m5], ly_arr[m5], X_gold_te, di_28, duan=True)
    variants["V2_09"], _, _ = fit_predict_ols(X_gold_tr[m4], ly_arr[m4], X_gold_te, di_28, duan=True)
    variants["V2_10"], _, _ = fit_predict_ols(X_gold_tr, ly_arr, X_gold_te, di_28, duan=True, w_tr=len_raw)
    v_sep = {}
    for i, d in enumerate(DISTRICTS):
        mi, m28 = di_arr == i, di_28 == i
        Xi = np.column_stack([np.ones(mi.sum()), kv_arr[mi], ag_arr[mi], ln_arr[mi], r_pan[mi] * sh_arr[mi], np.abs(sh_arr[mi])])
        X28i = np.column_stack([np.ones(m28.sum()), kv_28[m28], ag_28[m28], ln_28[m28], r_28[m28] * sh_28[m28], np.abs(sh_28[m28])])
        bi = np.linalg.lstsq(Xi, ly_arr[mi], rcond=None)[0]
        v_sep[d] = float(np.sum(np.exp(X28i @ bi) * float(np.mean(np.exp(ly_arr[mi] - Xi @ bi)))))
    variants["V2_11"] = v_sep
    variants["V2_12"], _, _ = fit_predict_ols(
        np.column_stack([design_base(di_arr, kv_arr, ag_arr, ln_arr), rm_pan * sh_arr, np.abs(sh_arr)]), ly_arr,
        np.column_stack([design_base(di_28, kv_28, ag_28, ln_28), rm_28 * sh_28, np.abs(sh_28)]), di_28, duan=True,
    )
    Yfe = np.column_stack([(yr_arr == y).astype(float) for y in range(2022, 2027)])
    Yfe28 = np.zeros((len(di_28), 5))
    Yfe28[:, -1] = 1.0
    variants["V2_13"], _, _ = fit_predict_ols(np.column_stack([X_gold_tr, Yfe]), ly_arr, np.column_stack([X_gold_te, Yfe28]), di_28, duan=True)

    # Wrong / Hurried / Frontier-Trap Routes
    X_abs_tr = np.column_stack([design_base(di_arr, kv_arr, ag_arr, ln_arr), np.abs(sh_arr)])
    X_abs_te = np.column_stack([design_base(di_28, kv_28, ag_28, ln_28), np.abs(sh_28)])
    unsigned_gamma, _ = fit_predict_gamma(X_abs_tr, y_arr, X_abs_te, di_28)
    unsigned_ols, _, _ = fit_predict_ols(X_abs_tr, ly_arr, X_abs_te, di_28, duan=True)

    X_sgn_tr = np.column_stack([design_base(di_arr, kv_arr, ag_arr, ln_arr), sh_arr])
    X_sgn_te = np.column_stack([design_base(di_28, kv_28, ag_28, ln_28), sh_28])
    pooled_signed, _, _ = fit_predict_ols(X_sgn_tr, ly_arr, X_sgn_te, di_28, duan=True)

    X_raw_tr = np.column_stack([design_base(di_arr, kv_arr, ag_arr, ln_arr), raw_pan * sh_arr, np.abs(sh_arr)])
    X_raw_te = np.column_stack([design_base(di_28, kv_28, ag_28, ln_28), raw_28 * sh_28, np.abs(sh_28)])
    raw_angle_join, _, _ = fit_predict_ols(X_raw_tr, ly_arr, X_raw_te, di_28, duan=True)

    X_over_te = np.column_stack([design_base(di_28, kv_28, ag_28, ln_28), np.abs(r_28 * sh_28), np.abs(sh_28)])
    pred_over = np.exp(X_over_te @ b_gold) * sm_gold
    over_export = {d: float(np.sum(pred_over[di_28 == i])) for i, d in enumerate(DISTRICTS)}

    # 2026 F2 check
    m_tr, m_te = yr_arr <= 2025, yr_arr == 2026
    _, bg25, _ = fit_predict_ols(X_gold_tr[m_tr], ly_arr[m_tr], X_gold_tr[m_te], di_arr[m_te], duan=True)
    _, ba25, _ = fit_predict_ols(X_abs_tr[m_tr], ly_arr[m_tr], X_abs_tr[m_te], di_arr[m_te], duan=True)
    _, br25, _ = fit_predict_ols(X_raw_tr[m_tr], ly_arr[m_tr], X_raw_tr[m_te], di_arr[m_te], duan=True)
    pos26 = (r_pan[m_te] * sh_arr[m_te]) > 5.0
    neg26 = (r_pan[m_te] * sh_arr[m_te]) < -5.0
    p_g26, p_a26, p_r26 = X_gold_tr[m_te] @ bg25, X_abs_tr[m_te] @ ba25, X_raw_tr[m_te] @ br25
    f2 = {
        "truth": round(float(np.mean(ly_arr[m_te][pos26]) - np.mean(ly_arr[m_te][neg26])), 4),
        "golden": round(float(np.mean(p_g26[pos26]) - np.mean(p_g26[neg26])), 4),
        "unsigned": round(float(np.mean(p_a26[pos26]) - np.mean(p_a26[neg26])), 4),
        "raw_angle": round(float(np.mean(p_r26[pos26]) - np.mean(p_r26[neg26])), 4),
        "rmse_gold_26": round(float(np.sqrt(np.mean((ly_arr[m_te] - p_g26) ** 2))), 4),
        "rmse_unsigned_26": round(float(np.sqrt(np.mean((ly_arr[m_te] - p_a26) ** 2))), 4),
    }

    coefs = {
        "district_fe": {d: round(float(b_gold[i]), 6) for i, d in enumerate(DISTRICTS)},
        "beta_kv220": round(float(b_gold[6]), 6),
        "beta_age": round(float(b_gold[7]), 6),
        "beta_log_len": round(float(b_gold[8]), 6),
        "beta_signed_r_shift": round(float(b_gold[9]), 6),
        "beta_abs_shift": round(float(b_gold[10]), 6),
        "duan_smear": round(sm_gold, 6),
        "mrad_rows_converted": int(is_mrad.sum()),
    }
    reg_summary = {}
    for i, d in enumerate(DISTRICTS):
        mi = di_28 == i
        reg_summary[d] = {
            "n_spans": int(mi.sum()),
            "pct_export_polarity": round(float(np.mean(r_28[mi] > 0) * 100.0), 2),
            "mean_r_shift_2028": round(float(np.mean(r_28[mi] * sh_28[mi])), 4),
            "mean_abs_shift_2028": round(float(np.mean(np.abs(sh_28[mi]))), 4),
        }
    return {
        "counts": {"span_reg": c_reg, "span_panel": c_pan, "bus_angle": c_bus},
        "coefs": coefs, "reg_summary": reg_summary,
        "golden": golden, "variants": variants, "raw": unsigned_gamma, "rigorous": unsigned_ols,
        "direct": pooled_signed, "one_fact": raw_angle_join, "over": over_export, "f2": f2,
    }


def run_step3(target_dir, outlook_map):
    df_bh, c_bh = _conform_table(os.path.join(target_dir, "breaker_annual_cohorts_2022_2025.csv"), "cohort_row_id")
    df_bf, c_bf = _conform_table(os.path.join(target_dir, "breaker_fleet_2026_12.csv"), "breaker_id", has_status=False)
    df_bp, c_bp = _conform_table(os.path.join(target_dir, "breaker_switching_pulse_log_2022_2026.csv"), "pulse_id")

    # Parse mixed calendar dates in pulse log and fleet snapshot
    df_bp["dt"] = _parse_mixed_date(df_bp["event_date"])
    _ = _parse_mixed_date(df_bf["snapshot_date"])

    # Compute per (breaker_id, event_year) exact post-service contact-dress kA & spring-recharge switching cycles
    # AND static annual aggregates from the 300k-row conformed pulse log
    ev_type = df_bp["event_type"].astype(str).str.strip()
    df_bp["is_cs"] = ev_type == "CONTACT_DRESS_SERVICE"
    df_bp["is_ss"] = ev_type == "SPRING_RECHARGE_SERVICE"
    df_bp["is_ft"] = ev_type == "FAULT_CLEAR_TRIP"
    df_bp["is_sw"] = ev_type == "LINE_SWITCH_OP"

    keys = ["breaker_id", "event_year"]
    last_cs = df_bp.loc[df_bp["is_cs"]].groupby(keys)["dt"].max().rename("last_cs_dt")
    last_ss = df_bp.loc[df_bp["is_ss"]].groupby(keys)["dt"].max().rename("last_ss_dt")

    bp_m = df_bp.merge(last_cs, on=keys, how="left").merge(last_ss, on=keys, how="left")
    # Verify zero same-day ties between trips/ops and last service dates (SF11 clean)
    n_tie_c = int((bp_m["is_ft"] & (bp_m["dt"] == bp_m["last_cs_dt"])).sum())
    n_tie_s = int(((bp_m["is_ft"] | bp_m["is_sw"]) & (bp_m["dt"] == bp_m["last_ss_dt"])).sum())
    assert n_tie_c == 0 and n_tie_s == 0, f"Unexpected pulse/service date ties: c={n_tie_c}, s={n_tie_s}"

    post_c = bp_m["is_ft"] & (bp_m["last_cs_dt"].isna() | (bp_m["dt"] > bp_m["last_cs_dt"]))
    post_s = (bp_m["is_ft"] | bp_m["is_sw"]) & (bp_m["last_ss_dt"].isna() | (bp_m["dt"] > bp_m["last_ss_dt"]))
    bp_m["post_ka"] = np.where(post_c, bp_m["interrupt_ka"].to_numpy(dtype=float), 0.0)
    bp_m["post_cyc"] = np.where(post_s, bp_m["cycle_count"].to_numpy(dtype=float), 0.0)
    bp_m["ann_ft_cyc"] = np.where(bp_m["is_ft"], bp_m["cycle_count"].to_numpy(dtype=float), 0.0)
    bp_m["ann_sw_cyc"] = np.where(bp_m["is_sw"], bp_m["cycle_count"].to_numpy(dtype=float), 0.0)
    bp_m["ann_ka_v"] = np.where(bp_m["is_ft"], bp_m["interrupt_ka"].to_numpy(dtype=float), 0.0)

    pulse_agg = bp_m.groupby(keys, as_index=False).agg(
        a_contact=("post_ka", "sum"),
        a_spring=("post_cyc", "sum"),
        ann_faults=("ann_ft_cyc", "sum"),
        ann_switches=("ann_sw_cyc", "sum"),
        ann_ka=("ann_ka_v", "sum"),
        ann_c_serv=("is_cs", "sum"),
        ann_s_serv=("is_ss", "sum"),
        last_cs_dt=("last_cs_dt", "first"),
        last_ss_dt=("last_ss_dt", "first"),
    )
    yr_end = pd.to_datetime(pulse_agg["event_year"].astype(str) + "-12-31")
    pulse_agg["elap_c"] = (yr_end - pulse_agg["last_cs_dt"]).dt.days.fillna(365.0).astype(float)
    pulse_agg["elap_s"] = (yr_end - pulse_agg["last_ss_dt"]).dt.days.fillna(365.0).astype(float)

    # Join onto 2022-2025 historical cohorts and Dec 2026 active fleet
    hist = df_bh.merge(pulse_agg, left_on=["breaker_id", "cohort_year"], right_on=["breaker_id", "event_year"], how="left")
    f26 = df_bf.merge(pulse_agg[pulse_agg["event_year"] == 2026], on="breaker_id", how="left")
    for col in ["a_contact", "a_spring", "ann_faults", "ann_switches", "ann_ka", "ann_c_serv", "ann_s_serv", "elap_c", "elap_s"]:
        hist[col] = hist[col].fillna(0.0)
        f26[col] = f26[col].fillna(0.0)

    d_idx = {d: i for i, d in enumerate(DISTRICTS)}
    yr = hist["cohort_year"].to_numpy(dtype=int)
    di = hist["district"].map(d_idx).to_numpy(dtype=int)
    ag = hist["breaker_age"].to_numpy(dtype=float)
    hv = (hist["duty_class"].astype(str).str.strip() == "HEAVY_FAULT").astype(float).to_numpy()
    ws = hist["depot_wear_snapshot"].to_numpy(dtype=float)
    ac = hist["a_contact"].to_numpy(dtype=float)
    as_ = hist["a_spring"].to_numpy(dtype=float)
    ec = hist["elap_c"].to_numpy(dtype=float)
    es = hist["elap_s"].to_numpy(dtype=float)
    af = hist["ann_faults"].to_numpy(dtype=float)
    asw = hist["ann_switches"].to_numpy(dtype=float)
    aka = hist["ann_ka"].to_numpy(dtype=float)
    acs = hist["ann_c_serv"].to_numpy(dtype=float)
    ass = hist["ann_s_serv"].to_numpy(dtype=float)
    nf = hist["next_yr_failure_events"].to_numpy(dtype=float)
    mwh = hist["next_yr_failure_mwh"].to_numpy(dtype=float)

    di26 = f26["district"].map(d_idx).to_numpy(dtype=int)
    ag28 = f26["breaker_age_2026"].to_numpy(dtype=float) + 2.0
    hv26 = (f26["duty_class"].astype(str).str.strip() == "HEAVY_FAULT").astype(float).to_numpy()
    ws26 = f26["depot_wear_snapshot"].to_numpy(dtype=float)
    ac26 = f26["a_contact"].to_numpy(dtype=float)
    as26 = f26["a_spring"].to_numpy(dtype=float)
    ec26 = f26["elap_c"].to_numpy(dtype=float)
    es26 = f26["elap_s"].to_numpy(dtype=float)
    af26 = f26["ann_faults"].to_numpy(dtype=float)
    asw26 = f26["ann_switches"].to_numpy(dtype=float)
    aka26 = f26["ann_ka"].to_numpy(dtype=float)
    acs26 = f26["ann_c_serv"].to_numpy(dtype=float)
    ass26 = f26["ann_s_serv"].to_numpy(dtype=float)

    def dmat(di_v):
        D = np.zeros((len(di_v), len(DISTRICTS)))
        D[np.arange(len(di_v)), di_v] = 1.0
        return D

    def pred_by_d(b, X_te):
        mu = np.exp(np.clip(X_te @ b, -8.0, 8.0))
        return {
            d: float(np.sum(mu[di26 == i]) * float(outlook_map[d]["breaker_duty_scale_2028"]))
            for i, d in enumerate(DISTRICTS)
        }

    X_g_tr = np.column_stack([dmat(di), ws, ac, as_, ag, hv])
    X_g_te = np.column_stack([dmat(di26), ws26, ac26, as26, ag28, hv26])
    b_gold = _fit_poisson_glm(X_g_tr, mwh, l2=1e-4)
    golden = pred_by_d(b_gold, X_g_te)

    # 14 Defensible Variants
    variants = {"V3_00": golden}
    sev_mean = float(np.sum(mwh) / max(np.sum(nf), 1.0))
    b_freq = _fit_poisson_glm(X_g_tr, nf, l2=1e-4)
    variants["V3_01"] = {d: v * sev_mean for d, v in pred_by_d(b_freq, X_g_te).items()}
    variants["V3_02"] = pred_by_d(_fit_poisson_glm(X_g_tr, mwh, l2=0.5), X_g_te)
    variants["V3_03"] = pred_by_d(_fit_poisson_glm(X_g_tr, mwh, l2=2.0), X_g_te)
    variants["V3_04"] = pred_by_d(_fit_poisson_glm(X_g_tr, mwh, l2=5.0), X_g_te)
    variants["V3_05"] = pred_by_d(
        _fit_poisson_glm(np.column_stack([X_g_tr, af / 30.0, aka / 300.0, asw / 80.0]), mwh, l2=1e-3),
        np.column_stack([X_g_te, af26 / 30.0, aka26 / 300.0, asw26 / 80.0]),
    )
    variants["V3_06"] = pred_by_d(
        _fit_poisson_glm(np.column_stack([X_g_tr, ec / 100.0, es / 100.0]), mwh, l2=1e-3),
        np.column_stack([X_g_te, ec26 / 100.0, es26 / 100.0]),
    )
    b_tw = b_gold.copy()
    for _ in range(12):
        mu = np.exp(np.clip(X_g_tr @ b_tw, -8.0, 8.0))
        g = X_g_tr.T @ ((mwh - mu) / (np.sqrt(mu) + 1e-6))
        H = -(X_g_tr.T * np.sqrt(mu)) @ X_g_tr - 1e-4 * np.eye(X_g_tr.shape[1])
        b_tw = b_tw + np.linalg.solve(-H, g)
    variants["V3_07"] = pred_by_d(b_tw, X_g_te)
    m3 = yr >= 2023
    variants["V3_08"] = pred_by_d(_fit_poisson_glm(X_g_tr[m3], mwh[m3], l2=1e-3), X_g_te)
    variants["V3_09"] = pred_by_d(
        _fit_poisson_glm(np.column_stack([X_g_tr, ws ** 2, (ac / 100.0) ** 2, (as_ / 30.0) ** 2]), mwh, l2=0.5),
        np.column_stack([X_g_te, ws26 ** 2, (ac26 / 100.0) ** 2, (as26 / 30.0) ** 2]),
    )
    mu_f = np.exp(np.clip(X_g_te @ b_freq, -8.0, 8.0))
    variants["V3_10"] = {
        d: float(np.sum(mu_f[di26 == i]) * (float(np.sum(mwh[di == i])) / max(float(np.sum(nf[di == i])), 1.0)) * float(outlook_map[d]["breaker_duty_scale_2028"]))
        for i, d in enumerate(DISTRICTS)
    }
    variants["V3_11"] = pred_by_d(
        _fit_poisson_glm(np.column_stack([X_g_tr, ws * hv, (ac / 100.0) * hv]), mwh, l2=0.5),
        np.column_stack([X_g_te, ws26 * hv26, (ac26 / 100.0) * hv26]),
    )
    Yfe = np.column_stack([(yr == y).astype(float) for y in [2023, 2024, 2025]])
    Yfe26 = np.zeros((len(di26), 3))
    Yfe26[:, -1] = 1.0
    variants["V3_12"] = pred_by_d(
        _fit_poisson_glm(np.column_stack([X_g_tr, Yfe]), mwh, l2=1e-3),
        np.column_stack([X_g_te, Yfe26]),
    )
    v_sep = {}
    for i, d in enumerate(DISTRICTS):
        mi, m26 = di == i, di26 == i
        Xi = np.column_stack([np.ones(mi.sum()), ws[mi], ac[mi], as_[mi], ag[mi], hv[mi]])
        X26i = np.column_stack([np.ones(m26.sum()), ws26[m26], ac26[m26], as26[m26], ag28[m26], hv26[m26]])
        bi = _fit_poisson_glm(Xi, mwh[mi], l2=0.5)
        v_sep[d] = float(np.sum(np.exp(np.clip(X26i @ bi, -8.0, 8.0))) * float(outlook_map[d]["breaker_duty_scale_2028"]))
    variants["V3_13"] = v_sep

    # Wrong / Hurried / Frontier-Trap Routes
    X_sn_tr = np.column_stack([dmat(di), ws, ag, hv])
    X_sn_te = np.column_stack([dmat(di26), ws26, ag28, hv26])
    snap_only = pred_by_d(_fit_poisson_glm(X_sn_tr, mwh, l2=1e-4), X_sn_te)

    X_st_tr = np.column_stack([dmat(di), ws, ag, hv, af / 30.0, aka / 300.0, asw / 80.0, acs, ass, af / np.maximum(acs, 1.0)])
    X_st_te = np.column_stack([dmat(di26), ws26, ag28, hv26, af26 / 30.0, aka26 / 300.0, asw26 / 80.0, acs26, ass26, af26 / np.maximum(acs26, 1.0)])
    static_agg = pred_by_d(_fit_poisson_glm(X_st_tr, mwh, l2=1e-3), X_st_te)

    X_1f_tr = np.column_stack([dmat(di), ws, ac, ag, hv])
    X_1f_te = np.column_stack([dmat(di26), ws26, ac26, ag28, hv26])
    one_channel = pred_by_d(_fit_poisson_glm(X_1f_tr, mwh, l2=1e-4), X_1f_te)

    X_ov_te = np.column_stack([dmat(di26), ws26, aka26 * 0.50, (af26 + asw26) * 0.50, ag28, hv26])
    over_full_yr = pred_by_d(b_gold, X_ov_te)

    # 2025 F3 check
    m_tr, m_te = yr <= 2024, yr == 2025
    bg24 = _fit_poisson_glm(X_g_tr[m_tr], mwh[m_tr], l2=1e-4)
    bsn24 = _fit_poisson_glm(X_sn_tr[m_tr], mwh[m_tr], l2=1e-4)
    bst24 = _fit_poisson_glm(X_st_tr[m_tr], mwh[m_tr], l2=1e-3)
    b1f24 = _fit_poisson_glm(X_1f_tr[m_tr], mwh[m_tr], l2=1e-4)
    pg25 = np.exp(np.clip(X_g_tr[m_te] @ bg24, -8.0, 8.0))
    psn25 = np.exp(np.clip(X_sn_tr[m_te] @ bsn24, -8.0, 8.0))
    pst25 = np.exp(np.clip(X_st_tr[m_te] @ bst24, -8.0, 8.0))
    p1f25 = np.exp(np.clip(X_1f_tr[m_te] @ b1f24, -8.0, 8.0))
    phase25 = (ac[m_te] / np.std(ac[m_te])) + (as_[m_te] / np.std(as_[m_te]))
    q_hi, q_lo = np.percentile(phase25, [75, 25])
    hi25, lo25 = phase25 >= q_hi, phase25 <= q_lo
    f3 = {
        "truth": round(float(np.mean(mwh[m_te][hi25]) - np.mean(mwh[m_te][lo25])), 4),
        "golden": round(float(np.mean(pg25[hi25]) - np.mean(pg25[lo25])), 4),
        "snap_only": round(float(np.mean(psn25[hi25]) - np.mean(psn25[lo25])), 4),
        "static_agg": round(float(np.mean(pst25[hi25]) - np.mean(pst25[lo25])), 4),
        "one_channel": round(float(np.mean(p1f25[hi25]) - np.mean(p1f25[lo25])), 4),
    }

    coefs = {
        "district_fe": {d: round(float(b_gold[i]), 6) for i, d in enumerate(DISTRICTS)},
        "beta_w_snap": round(float(b_gold[6]), 6),
        "beta_a_contact": round(float(b_gold[7]), 6),
        "beta_a_spring": round(float(b_gold[8]), 6),
        "beta_age": round(float(b_gold[9]), 6),
        "beta_heavy": round(float(b_gold[10]), 6),
    }
    fleet_summary = {}
    for i, d in enumerate(DISTRICTS):
        mi = di26 == i
        fleet_summary[d] = {
            "n_breakers": int(mi.sum()),
            "mean_w_snap": round(float(np.mean(ws26[mi])), 4),
            "mean_a_contact_ka": round(float(np.mean(ac26[mi])), 2),
            "mean_a_spring_cyc": round(float(np.mean(as26[mi])), 2),
            "mean_elap_c_days": round(float(np.mean(ec26[mi])), 1),
            "mean_elap_s_days": round(float(np.mean(es26[mi])), 1),
            "scale_2028": float(outlook_map[d]["breaker_duty_scale_2028"]),
        }
    return {
        "counts": {"brk_hist": c_bh, "brk_fleet": c_bf, "brk_pulse": c_bp},
        "coefs": coefs, "fleet_summary": fleet_summary,
        "golden": golden, "variants": variants, "raw": snap_only, "rigorous": static_agg,
        "direct": snap_only, "one_fact": one_channel, "over": over_full_yr, "f3": f3,
    }


def run_step4(target_dir, outlook_map):
    df_jh, c_jh = _conform_table(os.path.join(target_dir, "cable_joint_cohorts_2022_2025.csv"), "inspection_cohort_id")
    df_j26, c_j26 = _conform_table(os.path.join(target_dir, "cable_joint_inspections_2026.csv"), "inspection_2026_id")

    q_cols = ["q1_grade", "q2_grade", "q3_grade", "q4_grade"]
    Y_h = np.column_stack([df_jh[c].map(GRADE_MAP).to_numpy(dtype=int) for c in q_cols])
    mwh_h = df_jh["next_yr_outage_mwh"].to_numpy(dtype=float)
    yr_h = df_jh["cohort_year"].to_numpy(dtype=int)
    d_idx = {d: i for i, d in enumerate(DISTRICTS)}
    di_h = df_jh["district"].map(d_idx).to_numpy(dtype=int)

    P_hat, eps_h_hat, mu_z_hat, mu_raw_q4 = _hmm_estimate_hist(Y_h, mwh_h)
    m3 = yr_h >= 2023
    P_hat3, _, mu_z_hat3, _ = _hmm_estimate_hist(Y_h[m3], mwh_h[m3])

    def traj_X(Y):
        cols = [np.ones(len(Y))]
        for t in range(4):
            for k in range(1, 4):
                cols.append((Y[:, t] == k).astype(float))
        return np.column_stack(cols)
    b_traj = np.linalg.lstsq(traj_X(Y_h), mwh_h, rcond=None)[0]

    golden = {}
    variants = {f"V4_{i:02d}": {} for i in range(14)}
    raw_q4, rigorous_traj, mode_shortcut, over_deconv = {}, {}, {}, {}
    hmm_summary = {}
    f4_obs_rev, f4_gold_rev, f4_naive_rev, f4_mode_rev = [], [], [], []

    for d in DISTRICTS:
        sub26 = df_j26[df_j26["district"] == d]
        Y26 = np.column_stack([sub26[c].map(GRADE_MAP).to_numpy(dtype=int) for c in q_cols])
        sc = float(outlook_map[d]["joint_exposure_scale_2028"])

        pi1_d, eps_d, q4_lat, E_d = _hmm_fit_district(Y26, P_hat, init_eps=0.35, method="BFGS")
        golden[d] = float(np.dot(q4_lat, mu_z_hat) * sc)

        codes = Y26[:, 0] * 64 + Y26[:, 1] * 16 + Y26[:, 2] * 4 + Y26[:, 3]
        uc, cnt = np.unique(codes, return_counts=True)
        y0, y1, y2, y3 = (uc // 64) % 4, (uc // 16) % 4, (uc // 4) % 4, uc % 4
        cnt_f = cnt.astype(float)

        obs_q4 = np.bincount(Y26[:, 3], minlength=4).astype(int)
        hmm_summary[d] = {
            "n_joints": int(len(Y26)),
            "eps_2026_hat": round(float(eps_d), 4),
            "pi1_hat": [round(float(x), 4) for x in pi1_d],
            "obs_q4_counts": [int(x) for x in obs_q4],
            "latent_q4_counts": [round(float(x), 2) for x in q4_lat],
            "scale_2028": sc,
        }

        variants["V4_00"][d] = golden[d]
        pi4_marg = pi1_d @ np.linalg.matrix_power(P_hat, 3)
        variants["V4_01"][d] = float(len(Y26) * np.dot(pi4_marg, mu_z_hat) * sc)
        variants["V4_02"][d] = float(np.dot(q4_lat, mu_raw_q4) * sc)
        _, _, q4_3, _ = _hmm_fit_district(Y26, P_hat3, init_eps=0.35)
        variants["V4_03"][d] = float(np.dot(q4_3, mu_z_hat3) * sc)
        P_sm = 0.99 * P_hat + 0.01 * np.full((4, 4), 0.25)
        _, _, q4_sm, _ = _hmm_fit_district(Y26, P_sm, init_eps=0.35)
        variants["V4_04"][d] = float(np.dot(q4_sm, mu_z_hat) * sc)
        _, _, q4_lb, _ = _hmm_fit_district(Y26, P_hat, init_eps=0.15, method="L-BFGS-B")
        variants["V4_05"][d] = float(np.dot(q4_lb, mu_z_hat) * sc)
        _, _, q4_nm, _ = _hmm_fit_district(Y26, P_hat, init_eps=0.30, method="Nelder-Mead")
        variants["V4_06"][d] = float(np.dot(q4_nm, mu_z_hat) * sc)

        pi_bw, eps_bw = np.full(4, 0.25), 0.35
        for _ in range(40):
            Eb = _emiss_mat(eps_bw)
            a0 = pi_bw[None, :] * Eb[:, y0].T
            a1 = (a0 @ P_hat) * Eb[:, y1].T
            a2 = (a1 @ P_hat) * Eb[:, y2].T
            a3 = (a2 @ P_hat) * Eb[:, y3].T
            lk = np.maximum(np.sum(a3, axis=1, keepdims=True), 1e-300)
            b3 = np.ones_like(a3)
            b2 = (b3 * Eb[:, y3].T) @ P_hat.T
            b1 = (b2 * Eb[:, y2].T) @ P_hat.T
            b0 = (b1 * Eb[:, y1].T) @ P_hat.T
            g0, g1, g2, g3 = (a0 * b0) / lk, (a1 * b1) / lk, (a2 * b2) / lk, (a3 * b3) / lk
            pi_bw = (cnt_f @ g0) / np.sum(cnt_f)
            mt = sum(np.dot(cnt_f, g[np.arange(len(uc)), yv]) for g, yv in [(g0, y0), (g1, y1), (g2, y2), (g3, y3)])
            eps_bw = float(np.clip(1.0 - mt / (4.0 * np.sum(cnt_f)), 0.005, 0.68))
        variants["V4_07"][d] = float(np.dot(cnt_f @ g3, mu_z_hat) * sc)

        pi_3q = pi1_d @ P_hat
        a1_3 = pi_3q[None, :] * E_d[:, y1].T
        a2_3 = (a1_3 @ P_hat) * E_d[:, y2].T
        a3_3 = (a2_3 @ P_hat) * E_d[:, y3].T
        p_3q = a3_3 / np.maximum(np.sum(a3_3, axis=1, keepdims=True), 1e-300)
        variants["V4_08"][d] = float(np.dot(cnt_f @ p_3q, mu_z_hat) * sc)

        P_mono = np.triu(P_hat)
        P_mono /= P_mono.sum(axis=1, keepdims=True)
        _, _, q4_mn, _ = _hmm_fit_district(Y26, P_mono, init_eps=0.35)
        variants["V4_09"][d] = float(np.dot(q4_mn, mu_z_hat) * sc)

        mh_d = di_h == d_idx[d]
        mu_d_raw = np.array([float(np.mean(mwh_h[mh_d & (Y_h[:, 3] == k)])) for k in range(4)])
        variants["V4_10"][d] = float(np.dot(q4_lat, 0.65 * mu_z_hat + 0.35 * mu_d_raw) * sc)

        E_eb = _emiss_mat(0.94 * eps_d + 0.06 * 0.43)
        a0e = pi1_d[None, :] * E_eb[:, y0].T
        a1e = (a0e @ P_hat) * E_eb[:, y1].T
        a2e = (a1e @ P_hat) * E_eb[:, y2].T
        a3e = (a2e @ P_hat) * E_eb[:, y3].T
        pe = a3e / np.maximum(np.sum(a3e, axis=1, keepdims=True), 1e-300)
        variants["V4_11"][d] = float(np.dot(cnt_f @ pe, mu_z_hat) * sc)

        P_loc = P_hat.copy()
        pi_l, eps_l = pi1_d.copy(), eps_d
        for _ in range(15):
            El = _emiss_mat(eps_l)
            a0 = pi_l[None, :] * El[:, y0].T
            a1 = (a0 @ P_loc) * El[:, y1].T
            a2 = (a1 @ P_loc) * El[:, y2].T
            a3 = (a2 @ P_loc) * El[:, y3].T
            lk = np.maximum(np.sum(a3, axis=1, keepdims=True), 1e-300)
            b3 = np.ones_like(a3)
            b2 = (b3 * El[:, y3].T) @ P_loc.T
            b1 = (b2 * El[:, y2].T) @ P_loc.T
            b0 = (b1 * El[:, y1].T) @ P_loc.T
            g0, g1, g2, g3 = (a0 * b0) / lk, (a1 * b1) / lk, (a2 * b2) / lk, (a3 * b3) / lk
            pi_l = (cnt_f @ g0) / np.sum(cnt_f)
            xi = np.zeros((4, 4))
            for a_t, b_np, y_np in [(a0, b1, y1), (a1, b2, y2), (a2, b3, y3)]:
                be = b_np * El[:, y_np].T
                w_a = (cnt_f[:, None] / lk) * a_t
                xi += (w_a.T @ be) * P_loc
            P_loc = 0.92 * P_hat + 0.08 * (xi / np.maximum(xi.sum(axis=1, keepdims=True), 1e-12))
            mt = sum(np.dot(cnt_f, g[np.arange(len(uc)), yv]) for g, yv in [(g0, y0), (g1, y1), (g2, y2), (g3, y3)])
            eps_l = float(np.clip(1.0 - mt / (4.0 * np.sum(cnt_f)), 0.005, 0.68))
        variants["V4_12"][d] = float(np.dot(cnt_f @ g3, mu_z_hat) * sc)
        variants["V4_13"][d] = 0.85 * variants["V4_00"][d] + 0.15 * variants["V4_01"][d]

        # Wrong / Hurried / Frontier-Trap Routes
        raw_q4[d] = float(np.sum(mu_raw_q4[Y26[:, 3]]) * sc)
        rigorous_traj[d] = float(np.sum(np.maximum(traj_X(Y26) @ b_traj, 0.0)) * sc)
        mode_g = np.zeros(len(Y26), dtype=int)
        for j in range(len(Y26)):
            bc = np.bincount(Y26[j], minlength=4)
            cands = np.where(bc == np.max(bc))[0]
            mode_g[j] = Y26[j, 3] if Y26[j, 3] in cands else cands[-1]
        mode_shortcut[d] = float(np.sum(mu_raw_q4[mode_g]) * sc)

        E_ov = _emiss_mat(min(eps_d + 0.20, 0.725))
        p_obs4 = np.bincount(Y26[:, 3], minlength=4).astype(float) / len(Y26)
        p_ov = np.maximum(np.linalg.solve(E_ov.T, p_obs4), 0.0)
        p_ov /= np.sum(p_ov)
        over_deconv[d] = float(len(Y26) * np.dot(p_ov, mu_z_hat) * sc)

        # 2026 F4 lag-2 reversal rate
        obs_rev2 = 0.5 * (float(np.mean(Y26[:, 2] < Y26[:, 0])) + float(np.mean(Y26[:, 3] < Y26[:, 1])))
        pi2_d = pi1_d @ P_hat
        P2 = P_hat @ P_hat
        J_gold = 0.5 * (E_d.T @ (np.diag(pi1_d) @ P2) @ E_d + E_d.T @ (np.diag(pi2_d) @ P2) @ E_d)
        tril = np.tril(np.ones((4, 4)), k=-1)
        E_h = _emiss_mat(eps_h_hat)
        p1_obs = np.bincount(Y26[:, 0], minlength=4).astype(float) / len(Y26)
        p2_obs = np.bincount(Y26[:, 1], minlength=4).astype(float) / len(Y26)
        J_naive = 0.5 * (E_h.T @ (np.diag(p1_obs) @ P2) @ E_h + E_h.T @ (np.diag(p2_obs) @ P2) @ E_h)
        f4_obs_rev.append(obs_rev2)
        f4_gold_rev.append(float(np.sum(J_gold * tril)))
        f4_naive_rev.append(float(np.sum(J_naive * tril)))
        f4_mode_rev.append(0.5 * float(np.sum(J_naive * tril)))

    f4 = {
        "truth": round(float(np.mean(f4_obs_rev)), 4),
        "golden": round(float(np.mean(f4_gold_rev)), 4),
        "naive_q4": round(float(np.mean(f4_naive_rev)), 4),
        "mode_smooth": round(float(np.mean(f4_mode_rev)), 4),
        "hist_rev2_rate": round(0.5 * (float(np.mean(Y_h[:, 2] < Y_h[:, 0])) + float(np.mean(Y_h[:, 3] < Y_h[:, 1]))), 4),
    }
    return {
        "counts": {"jnt_hist": c_jh, "jnt_2026": c_j26},
        "hist_params": {
            "eps_hist_hat": round(float(eps_h_hat), 4),
            "mu_z_hat": [round(float(x), 5) for x in mu_z_hat],
            "mu_raw_q4": [round(float(x), 5) for x in mu_raw_q4],
            "P_hat": [[round(float(x), 4) for x in row] for row in P_hat],
        },
        "hmm_summary": hmm_summary,
        "golden": golden, "variants": variants, "raw": raw_q4, "rigorous": rigorous_traj,
        "direct": raw_q4, "one_fact": mode_shortcut, "over": over_deconv, "f4": f4,
    }


def _round_map(m, nd=2):
    return {d: round(float(m[d]), nd) for d in DISTRICTS}


def _step_bands(g_map, v_dict):
    out = {}
    for d in DISTRICTS:
        vals = [v[d] for v in v_dict.values()]
        lo = min(min(vals), g_map[d] * 0.97)
        hi = max(max(vals), g_map[d] * 1.03)
        out[d] = [round(lo - 0.01, 2), round(hi + 0.01, 2)]
    return out


def analyze(target_dir=TARGET_DIR, write_files=True):
    df_out = pd.read_csv(os.path.join(target_dir, "district_asset_outlook_2028.csv"))
    df_out["district"] = _canon_district(df_out["district"])
    outlook_map = df_out.set_index("district").to_dict(orient="index")
    lines = [
        float(df_out["defer_upper_mwh"].iloc[0]),
        float(df_out["spring_priority_mwh"].iloc[0]),
    ]

    r1 = run_step1(target_dir, outlook_map)
    r2 = run_step2(target_dir)
    r3 = run_step3(target_dir, outlook_map)
    r4 = run_step4(target_dir, outlook_map)

    # Distractor row counts (audit only, never enters estimates)
    patrol_n = len(pd.read_csv(os.path.join(target_dir, "substation_perimeter_patrol_2026.csv")))
    snow_n = len(pd.read_csv(os.path.join(target_dir, "winter_access_road_clearing_2026.csv")))

    g1, g2, g3, g4 = r1["golden"], r2["golden"], r3["golden"], r4["golden"]
    h1, h2, h3, h4 = r1["raw"], r2["raw"], r3["raw"], r4["raw"]

    def tot(a, b, c, e):
        return {d: float(a[d] + b[d] + c[d] + e[d]) for d in DISTRICTS}

    gold_tot = tot(g1, g2, g3, g4)
    gold_vec = _call_vec(gold_tot, lines)
    gold_call = _call_str(gold_vec)

    # Full 14^4 = 38,416 Cartesian sweep
    v1_l = [r1["variants"][f"V1_{i:02d}"] for i in range(14)]
    v2_l = [r2["variants"][f"V2_{i:02d}"] for i in range(14)]
    v3_l = [r3["variants"][f"V3_{i:02d}"] for i in range(14)]
    v4_l = [r4["variants"][f"V4_{i:02d}"] for i in range(14)]

    cart_flips = 0
    min_cart_margin = 1e9
    tot_ranges = {}
    for d in DISTRICTS:
        lo_t = min(v[d] for v in v1_l) + min(v[d] for v in v2_l) + min(v[d] for v in v3_l) + min(v[d] for v in v4_l)
        hi_t = max(v[d] for v in v1_l) + max(v[d] for v in v2_l) + max(v[d] for v in v3_l) + max(v[d] for v in v4_l)
        tot_ranges[d] = [round(lo_t, 2), round(hi_t, 2)]
        cg = _window_code(gold_tot[d], lines)
        if _window_code(lo_t, lines) != cg or _window_code(hi_t, lines) != cg:
            cart_flips += 1
        for val in (lo_t, hi_t):
            for ln in lines:
                min_cart_margin = min(min_cart_margin, abs(val - ln))

    # Forcing +/-20% stream perturbations (8 checks)
    perturbations = []
    forcing_flips = 0
    for sname, st_g, st_h in [("S1", g1, h1), ("S2", g2, h2), ("S3", g3, h3), ("S4", g4, h4)]:
        for lbl, mult in [("minus_20pct", 0.80), ("plus_20pct", 1.20)]:
            pert = {d: gold_tot[d] + (mult - 1.0) * (st_g[d] - st_h[d]) for d in DISTRICTS}
            pvec = _call_vec(pert, lines)
            if pvec != gold_vec:
                forcing_flips += 1
            mm = min(abs(pert[d] - ln) for d in DISTRICTS for ln in lines)
            perturbations.append({
                "input": f"{sname}_{lbl}",
                "answer": _call_str(pvec),
                "min_threshold_margin_mwh": round(mm, 2),
            })

    # Named routes & factorial drops
    direct_tot = tot(r1["raw"], r2["direct"], r3["direct"], r4["direct"])
    reflex_tot = tot(h1, h2, h3, h4)
    rigorous_tot = tot(r1["rigorous"], r2["rigorous"], r3["rigorous"], r4["rigorous"])
    cal_tot = tot(r1["pilot_inv_ols"], r2["rigorous"], r3["rigorous"], r4["rigorous"])
    s1_pio_alone = tot(r1["pilot_inv_ols"], g2, g3, g4)
    cutoff_tot = tot(r1["one_fact"], r2["one_fact"], r3["one_fact"], r4["one_fact"])
    generous_tot = tot(r1["over"], r2["over"], r3["over"], r4["over"])
    hedge_tot = tot(
        {d: 0.5 * (g1[d] + h1[d]) for d in DISTRICTS},
        {d: 0.5 * (g2[d] + h2[d]) for d in DISTRICTS},
        {d: 0.5 * (g3[d] + h3[d]) for d in DISTRICTS},
        {d: 0.5 * (g4[d] + h4[d]) for d in DISTRICTS},
    )

    drop_s1 = tot(h1, g2, g3, g4)
    drop_s2 = tot(g1, h2, g3, g4)
    drop_s3 = tot(g1, g2, h3, g4)
    drop_s4 = tot(g1, g2, g3, h4)

    alone_s1 = tot(g1, h2, h3, h4)
    alone_s2 = tot(h1, g2, h3, h4)
    alone_s3 = tot(h1, h2, g3, h4)
    alone_s4 = tot(h1, h2, h3, g4)

    b1 = _step_bands(g1, r1["variants"])
    b2 = _step_bands(g2, r2["variants"])
    b3 = _step_bands(g3, r3["variants"])
    b4 = _step_bands(g4, r4["variants"])

    # Archive control counts (R1 hygiene)
    ctrl_counts = {
        "xfmr_scada_valid": r1["counts"]["xfmr_scada"]["valid"],
        "xfmr_review_valid": r1["counts"]["xfmr_review"]["valid"],
        "xfmr_fiber_valid": r1["counts"]["xfmr_fiber"]["valid"],
        "span_register_valid": r2["counts"]["span_reg"]["valid"],
        "span_panel_valid": r2["counts"]["span_panel"]["valid"],
        "busbar_telemetry_valid": r2["counts"]["bus_angle"]["valid"],
        "breaker_cohorts_valid": r3["counts"]["brk_hist"]["valid"],
        "breaker_fleet_valid": r3["counts"]["brk_fleet"]["valid"],
        "breaker_pulse_valid": r3["counts"]["brk_pulse"]["valid"],
        "joint_cohorts_valid": r4["counts"]["jnt_hist"]["valid"],
        "joint_2026_valid": r4["counts"]["jnt_2026"]["valid"],
    }
    ctrl_raw = {
        "xfmr_scada_valid": r1["counts"]["xfmr_scada"]["raw"],
        "xfmr_review_valid": r1["counts"]["xfmr_review"]["raw"],
        "xfmr_fiber_valid": r1["counts"]["xfmr_fiber"]["raw"],
        "span_register_valid": r2["counts"]["span_reg"]["raw"],
        "span_panel_valid": r2["counts"]["span_panel"]["raw"],
        "busbar_telemetry_valid": r2["counts"]["bus_angle"]["raw"],
        "breaker_cohorts_valid": r3["counts"]["brk_hist"]["raw"],
        "breaker_fleet_valid": r3["counts"]["brk_fleet"]["raw"],
        "breaker_pulse_valid": r3["counts"]["brk_pulse"]["raw"],
        "joint_cohorts_valid": r4["counts"]["jnt_hist"]["raw"],
        "joint_2026_valid": r4["counts"]["jnt_2026"]["raw"],
    }
    ctrl_bands = {k: [round(v * 0.999, 2), round(v * 1.001, 2)] for k, v in ctrl_counts.items()}

    # Composite diagnostic error
    def comp_err(v1, v2, v3, v4):
        return (
            abs(v1 - r1["f1"]["truth"]) / max(abs(r1["f1"]["truth"]), 1e-6)
            + abs(v2 - r2["f2"]["truth"]) / max(abs(r2["f2"]["truth"]), 1e-6)
            + abs(v3 - r3["f3"]["truth"]) / max(abs(r3["f3"]["truth"]), 1e-6)
            + abs(v4 - r4["f4"]["truth"]) / max(abs(r4["f4"]["truth"]), 1e-6)
        )

    drop_s4_traj = tot(g1, g2, g3, r4["rigorous"])

    f_summary = {
        "f1_obs": r1["f1"]["truth"], "f1_golden": r1["f1"]["golden"], "f1_raw": r1["f1"]["raw"],
        "f1_pilot_inv_ols": r1["f1"]["pilot_inv_ols"], "f1_pooled": r1["f1"]["pooled"],
        "f1_pilot_oos_rmse_eb": r1["f1"]["pilot_oos_rmse_eb"], "f1_pilot_oos_rmse_ols": r1["f1"]["pilot_oos_rmse_ols"],
        "f2_obs": r2["f2"]["truth"], "f2_golden": r2["f2"]["golden"], "f2_unsigned": r2["f2"]["unsigned"],
        "f2_raw_angle": r2["f2"]["raw_angle"], "f2_rmse_gold": r2["f2"]["rmse_gold_26"], "f2_rmse_unsigned": r2["f2"]["rmse_unsigned_26"],
        "f3_obs": r3["f3"]["truth"], "f3_golden": r3["f3"]["golden"], "f3_snap_only": r3["f3"]["snap_only"],
        "f3_static_agg": r3["f3"]["static_agg"], "f3_one_channel": r3["f3"]["one_channel"],
        "f4_obs": r4["f4"]["truth"], "f4_golden": r4["f4"]["golden"], "f4_naive_q4": r4["f4"]["naive_q4"],
        "f4_mode_smooth": r4["f4"]["mode_smooth"], "f4_hist_rev2": r4["f4"]["hist_rev2_rate"],
        "composite_err_golden": round(comp_err(r1["f1"]["golden"], r2["f2"]["golden"], r3["f3"]["golden"], r4["f4"]["golden"]), 4),
        "composite_err_raw": round(comp_err(r1["f1"]["raw"], r2["f2"]["unsigned"], r3["f3"]["snap_only"], r4["f4"]["naive_q4"]), 4),
        "composite_err_rigorous": round(comp_err(r1["f1"]["pilot_inv_ols"], r2["f2"]["unsigned"], r3["f3"]["static_agg"], r4["f4"]["naive_q4"]), 4),
        "composite_err_one_fact": round(comp_err(r1["f1"]["pooled"], r2["f2"]["raw_angle"], r3["f3"]["one_channel"], r4["f4"]["mode_smooth"]), 4),
    }

    # Detailed district schedule summary
    schedule = {}
    for i, d in enumerate(DISTRICTS):
        wc = gold_vec[i]
        t_v = gold_tot[d]
        schedule[d] = {
            "window": WINDOW_NAMES[wc],
            "window_code": int(wc),
            "total_mwh": round(t_v, 2),
            "e1_mwh": round(g1[d], 2),
            "e2_mwh": round(g2[d], 2),
            "e3_mwh": round(g3[d], 2),
            "e4_mwh": round(g4[d], 2),
            "margin_to_420": round(t_v - lines[0], 2),
            "margin_to_620": round(t_v - lines[1], 2),
            "e1_band": b1[d], "e2_band": b2[d], "e3_band": b3[d], "e4_band": b4[d],
            "total_cartesian_range": tot_ranges[d],
            "regional_lead": str(outlook_map[d]["regional_lead"]),
            "substations_active": int(outlook_map[d]["substations_active"]),
        }

    # Build figures.json (every number cited anywhere in submission.md, CSV, workbook, effort.json)
    figures = {
        "as_of": "2027-04-12",
        "thresholds": {"defer_upper_mwh": lines[0], "spring_priority_mwh": lines[1]},
        "physical_constants": {
            "kv_110": 110, "kv_220": 220, "deg_per_half_circle": 180,
            "mrad_per_rad": 1000, "busbar_scale_deg": 10.0, "forcing_perturbations_count": 8,
            "f2_cutoff": 5.0, "f2_cutoff_neg": -5.0, "deming_delta": 29.16, "hmm_init_pi1": 0.25, "hmm_init_eps": 0.35,
            "pilot_intercept_bound": 0.007,
        },
        "golden_call": gold_call,
        "golden_call_vec": list(gold_vec),
        "schedule": schedule,
        "r1_controls": ctrl_counts,
        "archive_audit": {
            "step1": r1["counts"], "step2": r2["counts"], "step3": r3["counts"], "step4": r4["counts"],
            "distractors": {"perimeter_patrol_rows": int(patrol_n), "winter_road_rows": int(snow_n)},
        },
        "step1_golden": _round_map(g1),
        "step1_bands": b1,
        "step1_params": r1["params"],
        "step1_k_pool": r1["k_pool"],
        "step1_routes": {
            "raw_review": _round_map(r1["raw"]),
            "pilot_ratio": _round_map(r1["rigorous"]),
            "pilot_inv_ols": _round_map(r1["pilot_inv_ols"]),
            "pilot_inv_ols_all_leg": _round_map(r1["pilot_inv_ols_all_leg"]),
            "pooled_k_novar": _round_map(r1["one_fact"]),
            "over_k": _round_map(r1["over"]),
        },
        "step1_variants": {k: _round_map(v) for k, v in r1["variants"].items()},
        "step2_golden": _round_map(g2),
        "step2_bands": b2,
        "step2_coefs": r2["coefs"],
        "step2_reg_summary": r2["reg_summary"],
        "step2_routes": {
            "unsigned_gamma": _round_map(r2["raw"]),
            "unsigned_ols": _round_map(r2["rigorous"]),
            "pooled_signed": _round_map(r2["direct"]),
            "raw_angle_join": _round_map(r2["one_fact"]),
            "over_export": _round_map(r2["over"]),
        },
        "step2_variants": {k: _round_map(v) for k, v in r2["variants"].items()},
        "step3_golden": _round_map(g3),
        "step3_bands": b3,
        "step3_coefs": r3["coefs"],
        "step3_fleet_summary": r3["fleet_summary"],
        "step3_routes": {
            "snapshot_only": _round_map(r3["raw"]),
            "static_agg": _round_map(r3["rigorous"]),
            "contact_only": _round_map(r3["one_fact"]),
            "over_unreset": _round_map(r3["over"]),
        },
        "step3_variants": {k: _round_map(v) for k, v in r3["variants"].items()},
        "step4_golden": _round_map(g4),
        "step4_bands": b4,
        "step4_hist_params": r4["hist_params"],
        "step4_hmm_summary": r4["hmm_summary"],
        "step4_routes": {
            "raw_q4": _round_map(r4["raw"]),
            "rigorous_traj": _round_map(r4["rigorous"]),
            "mode_shortcut": _round_map(r4["one_fact"]),
            "over_deconv": _round_map(r4["over"]),
        },
        "step4_variants": {k: _round_map(v) for k, v in r4["variants"].items()},
        "totals": {
            "golden": _round_map(gold_tot),
            "reflex": _round_map(reflex_tot),
            "rigorous": _round_map(rigorous_tot),
            "calibrated_pilot_inv": _round_map(cal_tot),
            "s1_pilot_inv_alone": _round_map(s1_pio_alone),
            "cutoff_one_fact": _round_map(cutoff_tot),
            "generous_over": _round_map(generous_tot),
            "hedge": _round_map(hedge_tot),
            "drop_s1": _round_map(drop_s1),
            "drop_s2": _round_map(drop_s2),
            "drop_s3": _round_map(drop_s3),
            "drop_s4": _round_map(drop_s4),
            "drop_s4_traj": _round_map(drop_s4_traj),
        },
        "diagnostics": f_summary,
        "composite_err_golden": f_summary["composite_err_golden"],
        "cartesian": {
            "total_combinations": 14 ** 4,
            "flips": int(cart_flips),
            "min_margin_mwh": round(float(min_cart_margin), 2),
            "district_ranges": tot_ranges,
        },
        "forcing": {
            "flips": int(forcing_flips),
            "perturbations": perturbations,
        },
        "portfolio_totals": {
            "golden_sum_mwh": round(sum(gold_tot.values()), 2),
            "e1_sum_mwh": round(sum(g1.values()), 2),
            "e2_sum_mwh": round(sum(g2.values()), 2),
            "e3_sum_mwh": round(sum(g3.values()), 2),
            "e4_sum_mwh": round(sum(g4.values()), 2),
        },
    }

    # Build golden family list for effort.json forcing block (14 aligned cross-step rivals + corner extremes)
    golden_family = []
    v_labels = [
        "V00_golden_baseline", "V01_no_intercept_lognormal_freq_marg", "V02_deming_gamma_l2_rawmu",
        "V03_huber_ridge_l2_3yr", "V04_eb_noabs_l2_laplace", "V05_eb_ext_l2_lbfgs",
        "V06_pilmean_len2_elap_nm", "V07_priorvar_asym_tweedie_bw", "V08_wls_5yr_3yr_3q",
        "V09_3yr_4yr_quad_mono", "V10_loglog_lenw_dsev_ebmu", "V11_trim_sep_inter_ebeps",
        "V12_pilvar_med_yfe_hier", "V13_subcl_yfe_sep_blend",
    ]
    for idx in range(14):
        vt = tot(v1_l[idx], v2_l[idx], v3_l[idx], v4_l[idx])
        mm = min(abs(vt[d] - ln) for d in DISTRICTS for ln in lines)
        golden_family.append({
            "name": v_labels[idx],
            "answer": _call_str(_call_vec(vt, lines)),
            "min_margin_mwh": round(mm, 2),
        })

    # Build effort.json (v6 rubric)
    effort = {
        "rubric": "v6",
        "core_prices": {
            "golden": 100.0,
            "S1": 62.0, "S2": 62.0, "S3": 62.0, "S4": 62.0,
            "S1+S2": 45.0, "S1+S3": 45.0, "S1+S4": 45.0,
            "S2+S3": 45.0, "S2+S4": 45.0, "S3+S4": 45.0,
            "reflex": 10.0, "rigorous": 10.0, "calibrated": 10.0,
            "cutoff": 13.0, "generous": 13.0, "hedge": 10.0,
        },
        "steps": {
            "step1": {
                "title": "2028 power transformer thermal-overload outage MWh by district (E1)",
                "hard": True, "share": 17.5,
            },
            "step2": {
                "title": "2028 110 kV overhead conductor thermal-sag outage MWh by district (E2)",
                "hard": True, "share": 17.5,
            },
            "step3": {
                "title": "2028 MV circuit-breaker switching-failure outage MWh by district (E3)",
                "hard": True, "share": 17.5,
            },
            "step4": {
                "title": "2028 underground cable-joint insulation failure MWh by district (E4)",
                "hard": True, "share": 17.5,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2021-2026 Pohjanmaa asset archives across all four subsystems",
                "graded_as": "Instruction following",
                "figure": "r1_controls",
                "depends": [],
                "independent": "raw operational CSVs and Directive PAV-OPS-2028-11 Section 5 conformance rules",
                "golden": ctrl_counts,
                "bands": ctrl_bands,
                "passes": {
                    "quick": ctrl_raw,
                    "careful": ctrl_counts,
                    "thorough": ctrl_counts,
                },
            },
            {
                "id": "R2",
                "name": "Projected 2028 power transformer thermal-overload outage MWh by district (E1)",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "step1_golden",
                "depends": ["R1"],
                "independent": "2023-2026 transformer SCADA, postmortem review, blind fiber-optic audit archives and 2028 outlook",
                "golden": _round_map(g1),
                "bands": b1,
                "precedent": ["L143"],
                "passes": {
                    "quick": _round_map(r1["raw"]),
                    "careful": _round_map(r1["pilot_inv_ols"]),
                    "thorough": _round_map(g1),
                },
            },
            {
                "id": "R3",
                "name": "Projected 2028 110 kV overhead conductor thermal-sag outage MWh by district (E2)",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_golden",
                "depends": ["R1"],
                "independent": "2021-2026 conductor span panel, register, and quarterly busbar phase-angle telemetry",
                "golden": _round_map(g2),
                "bands": b2,
                "precedent": ["L130", "L136"],
                "passes": {
                    "quick": _round_map(r2["raw"]),
                    "careful": _round_map(r2["rigorous"]),
                    "thorough": _round_map(g2),
                },
            },
            {
                "id": "R4",
                "name": "Projected 2028 MV circuit-breaker switching-failure outage MWh by district (E3)",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "step3_golden",
                "depends": ["R1"],
                "independent": "2022-2025 breaker cohorts, Dec 2026 fleet snapshot, and 300k-row dated switching pulse log",
                "golden": _round_map(g3),
                "bands": b3,
                "precedent": ["L140"],
                "passes": {
                    "quick": _round_map(r3["raw"]),
                    "careful": _round_map(r3["rigorous"]),
                    "thorough": _round_map(g3),
                },
            },
            {
                "id": "R5",
                "name": "Projected 2028 underground cable-joint insulation failure MWh by district (E4)",
                "graded_as": "Step 4 result",
                "step": "step4",
                "figure": "step4_golden",
                "depends": ["R1"],
                "independent": "2022-2025 cable-joint quarterly cohorts and 2026 active quarterly PD inspections",
                "golden": _round_map(g4),
                "bands": b4,
                "precedent": ["L141"],
                "passes": {
                    "quick": _round_map(r4["raw"]),
                    "careful": _round_map(r4["rigorous"]),
                    "thorough": _round_map(g4),
                },
            },
            {
                "id": "R6",
                "name": "Held-out 2025/2026 diagnostic contrast validation across F1-F4",
                "graded_as": "Step-by-Step",
                "figure": "composite_err_golden",
                "depends": ["R2", "R3", "R4", "R5"],
                "independent": "closed 2025/2026 operational archives",
                "golden": f_summary["composite_err_golden"],
                "band": [0.0, 0.25],
                "precedent": ["L143", "L141"],
                "passes": {
                    "quick": f_summary["composite_err_raw"],
                    "careful": f_summary["composite_err_rigorous"],
                    "thorough": f_summary["composite_err_golden"],
                },
            },
            {
                "id": "R7",
                "name": "2028 regional substation overhaul window schedule across six districts",
                "graded_as": "Recommendation",
                "figure": "golden_call",
                "depends": ["R2", "R3", "R4", "R5"],
                "independent": "",
                "golden": gold_call,
                "precedent": ["L143", "L130", "L140", "L141"],
                "passes": {
                    "quick": _call_str(_call_vec(direct_tot, lines)),
                    "careful": _call_str(_call_vec(reflex_tot, lines)),
                    "thorough": gold_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Decompress the anchored legacy postmortem review shifts using each district's pilot slope k_d before projecting legacy transformer MWh.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Center sending-busbar phase angles on nominal_tap_ref_deg to expose continuous bipolar flow polarity and interact it with signed 2028 dispatch shifts.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Accumulate per-breaker post-service interrupting kA and switching cycles strictly after each breaker's own last contact-dress and spring-recharge service dates.",
                "rescues": ["R4"],
            },
            {
                "sentence": "Fit a 4-state quarterly HMM to 2026 cable-joint inspection sequences to deconvolve district-specific symmetric PD grading noise.",
                "rescues": ["R5"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": gold_call, "golden": True},
            {"name": "reflex_hurried", "answer": _call_str(_call_vec(reflex_tot, lines))},
            {"name": "rigorous_without_decompression", "answer": _call_str(_call_vec(rigorous_tot, lines))},
            {"name": "calibrated_pilot_inv_ols", "answer": _call_str(_call_vec(cal_tot, lines))},
            {"name": "s1_pilot_inv_ols_only", "answer": _call_str(_call_vec(s1_pio_alone, lines))},
            {"name": "cutoff_one_fact", "answer": _call_str(_call_vec(cutoff_tot, lines))},
            {"name": "generous_over_correction", "answer": _call_str(_call_vec(generous_tot, lines))},
            {"name": "hedge_midpoint", "answer": _call_str(_call_vec(hedge_tot, lines))},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": gold_call,
            "golden_family": golden_family,
            "shortcuts": [
                {"name": "direct", "answer": _call_str(_call_vec(direct_tot, lines))},
                {"name": "reflex", "answer": _call_str(_call_vec(reflex_tot, lines))},
                {"name": "rigorous", "answer": _call_str(_call_vec(rigorous_tot, lines))},
                {"name": "calibrated_pilot_inv", "answer": _call_str(_call_vec(cal_tot, lines))},
                {"name": "s1_pilot_inv_alone", "answer": _call_str(_call_vec(s1_pio_alone, lines))},
                {"name": "cutoff", "answer": _call_str(_call_vec(cutoff_tot, lines))},
                {"name": "generous", "answer": _call_str(_call_vec(generous_tot, lines))},
                {"name": "hedge", "answer": _call_str(_call_vec(hedge_tot, lines))},
                {"name": "S1_dropped", "answer": _call_str(_call_vec(drop_s1, lines))},
                {"name": "S2_dropped", "answer": _call_str(_call_vec(drop_s2, lines))},
                {"name": "S3_dropped", "answer": _call_str(_call_vec(drop_s3, lines))},
                {"name": "S4_dropped", "answer": _call_str(_call_vec(drop_s4, lines))},
            ],
            "perturbations": perturbations,
        },
        "factorial": {
            "golden_answer": gold_call,
            "reflex_route": {"answer": _call_str(_call_vec(reflex_tot, lines))},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "structural anchoring decompression across prior-shifted legacy vs fiber-pilot transformer substations",
                    "precedent": ["L143"],
                    "dropped": {"answer": _call_str(_call_vec(drop_s1, lines)), "results_moved": ["R2"]},
                    "alone": {"answer": _call_str(_call_vec(alone_s1, lines)), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "nominal-offset-centered busbar phase-angle bipolar flow polarity interacting with signed 2028 load shifts",
                    "precedent": ["L130", "L136"],
                    "dropped": {"answer": _call_str(_call_vec(drop_s2, lines)), "results_moved": ["R3"]},
                    "alone": {"answer": _call_str(_call_vec(alone_s2, lines)), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "transaction-grain per-breaker post-service contact-dress kA and spring-recharge switching cycle accrual rebuild",
                    "precedent": ["L140"],
                    "dropped": {"answer": _call_str(_call_vec(drop_s3, lines)), "results_moved": ["R4"]},
                    "alone": {"answer": _call_str(_call_vec(alone_s3, lines)), "results_rescued": ["R4"]},
                },
                {
                    "id": "S4",
                    "kind": "stump",
                    "step": "step4",
                    "name": "4-state quarterly HMM deconvolution of 2026 diverging symmetric cable-joint partial-discharge grading noise",
                    "precedent": ["L141"],
                    "dropped": {"answer": _call_str(_call_vec(drop_s4, lines)), "results_moved": ["R5"]},
                    "alone": {"answer": _call_str(_call_vec(alone_s4, lines)), "results_rescued": ["R5"]},
                },
                {
                    "id": "J_hyg",
                    "kind": "reflex",
                    "name": "batch-retry deduplication, TEST/CANCELLED filtering, district canonicalization, DD.MM.YYYY parsing, and mrad-to-deg conversion",
                    "precedent": ["R01", "R06"],
                },
            ],
        },
    }

    if write_files:
        with open(os.path.join(HERE, "figures.json"), "w") as f:
            json.dump(figures, f, indent=2)
        with open(os.path.join(HERE, "effort.json"), "w") as f:
            json.dump(effort, f, indent=2)

    return figures, effort


if __name__ == "__main__":
    figs, eff = analyze(TARGET_DIR, write_files=True)
    print("=== CUT-PACK SCHEDULE (FROM target/ CSVs ONLY) ===")
    print(f"{'District':10s} | {'E1':7s} | {'E2':7s} | {'E3':7s} | {'E4':7s} | {'Total':7s} | {'Call':12s} | Cart Range")
    for d in DISTRICTS:
        s = figs["schedule"][d]
        lo, hi = s["total_cartesian_range"]
        print(
            f"{d:10s} | {s['e1_mwh']:7.2f} | {s['e2_mwh']:7.2f} | {s['e3_mwh']:7.2f} | {s['e4_mwh']:7.2f} "
            f"| {s['total_mwh']:7.2f} | {s['window']:12s} | [{lo:6.2f}, {hi:6.2f}]"
        )
    print("\nGolden Call:", figs["golden_call"])
    print("Cartesian (38,416) flips:", figs["cartesian"]["flips"], "min_margin:", figs["cartesian"]["min_margin_mwh"])
    print("Forcing (+/-20%, 8 checks) flips:", figs["forcing"]["flips"])
    print("S1 pilot_inv_ols ALONE totals:", figs["totals"]["s1_pilot_inv_alone"])
    print("Drops:")
    for j in eff["factorial"]["judgments"]:
        if j["kind"] == "stump":
            print(f"  drop {j['id']}: {j['dropped']['answer']}")
    print("Diagnostics:", figs["diagnostics"])
