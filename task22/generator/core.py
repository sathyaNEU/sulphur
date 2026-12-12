#!/usr/bin/env python3
"""
task22/generator/core.py
========================
Architecture 10 core proof for Pohjanmaa Alueverkko Oy (Northern & Central Finland
110/20 kV substation overhaul window scheduling across 6 regional districts:
Kajaani, Kokkola, Kuopio, Oulu, Rovaniemi, Vaasa).

Four independent all-hard open-lesson ETL/analytical steps (17.5 pts each = 70.0 + 15 REC + 10 IF):
  Step 1 (R1, S1, anchored_second_reading, L143):
      Power transformer thermal-overload outage exposure (E1, MWh/yr) after structural
      anchoring decompression across LEGACY_OIL_RELAY vs FIBER_PILOT substations (opens Oulu).
  Step 2 (R2, S2, customer_specific_response, L130/L136):
      110 kV overhead conductor thermal-sag outage exposure (E2, MWh/yr) via baseline-centered
      busbar phase-angle flow polarity interacting with signed 2028 load shifts (opens Vaasa).
  Step 3 (R3, S3, uncounted_state_rebuilt_from_own_cycle, L140):
      MV circuit-breaker switching-failure outage exposure (E3, MWh/yr) via transaction-grain
      post-service contact-dress kA and spring-recharge cycle accrual rebuild (opens Kajaani).
  Step 4 (R4, S4, noisy_label_information, L141-class):
      Underground cable-joint insulation failure exposure (E4, MWh/yr) via 4-state HMM
      deconvolution of 2026 diverging symmetric partial-discharge grading noise (opens Rovaniemi
      downward and Kuopio upward).

Decision rule:
  E_tot(d) = E1(d) + E2(d) + E3(d) + E4(d) (expected 2028 forced equipment-outage MWh/yr)
  < 420.0 -> Defer 2029 (0); [420.0, 620.0) -> Autumn 2028 (1); >= 620.0 -> Spring 2028 (2).
"""
import itertools
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
STUMPING = os.path.join(REPO, ".claude", "skills", "stumping")
if STUMPING not in sys.path:
    sys.path.insert(0, STUMPING)

import corelib  # noqa: E402

SEED = 22101
DISTRICTS = ["Kajaani", "Kokkola", "Kuopio", "Oulu", "Rovaniemi", "Vaasa"]
LINES = [420.0, 620.0]

# ---------------------------------------------------------------------------
# Shared district operational parameters (filed in district_asset_outlook_2028.csv)
# ---------------------------------------------------------------------------
XFMR_SCALE_2028 = {
    "Kajaani": 1.06, "Kokkola": 1.12, "Kuopio": 0.96,
    "Oulu": 1.14, "Rovaniemi": 1.04, "Vaasa": 1.09,
}
JOINT_SCALE_2028 = {
    "Kajaani": 1.04, "Kokkola": 1.08, "Kuopio": 0.98,
    "Oulu": 1.07, "Rovaniemi": 1.12, "Vaasa": 1.05,
}
BREAKER_SCALE_2028 = {
    "Kajaani": 1.10, "Kokkola": 1.08, "Kuopio": 0.97,
    "Oulu": 1.05, "Rovaniemi": 1.02, "Vaasa": 1.06,
}

# ===========================================================================
# STEP 1 (E1): Power Transformer Thermal-Overload Outage Anchoring Decompression
# ===========================================================================
S1_PARAMS = {
    "Kajaani":   {"n_ev": 3600, "base_mwh": 0.095, "k": 0.30, "mu_leg": -0.38, "sig_leg": 0.38},
    "Kokkola":   {"n_ev": 3800, "base_mwh": 0.105, "k": 0.34, "mu_leg":  0.58, "sig_leg": 0.42},
    "Kuopio":    {"n_ev": 3500, "base_mwh": 0.155, "k": 0.27, "mu_leg": -0.62, "sig_leg": 0.38},
    "Oulu":      {"n_ev": 4000, "base_mwh": 0.088, "k": 0.23, "mu_leg":  0.90, "sig_leg": 0.44},
    "Rovaniemi": {"n_ev": 3550, "base_mwh": 0.052, "k": 0.56, "mu_leg":  0.52, "sig_leg": 0.40},
    "Vaasa":     {"n_ev": 3750, "base_mwh": 0.098, "k": 0.62, "mu_leg":  0.34, "sig_leg": 0.39},
}
S1_SIG_PIL = 0.42
S1_SIG_REV = 0.135
S1_SIG_FIBER = 0.025


def simulate_step1(seed):
    rng = np.random.default_rng(seed + 101)
    data = {}
    truth = {}
    for d in DISTRICTS:
        p = S1_PARAMS[d]
        n = p["n_ev"]
        years = rng.integers(2023, 2027, size=n)
        is_pilot = rng.random(n) < 0.18
        sub_idx = np.where(
            is_pilot,
            rng.integers(1, 5, size=n),
            rng.integers(5, 25, size=n),
        )
        scada = p["base_mwh"] * np.exp(rng.normal(0.0, 0.34, size=n))
        delta_pil = rng.normal(0.0, S1_SIG_PIL, size=n)
        delta_leg = rng.normal(p["mu_leg"], p["sig_leg"], size=n)
        delta = np.where(is_pilot, delta_pil, delta_leg)
        true_mwh = scada * np.exp(delta)
        audited = np.where(is_pilot, True, rng.random(n) < 0.50)
        y_rev = p["k"] * delta + rng.normal(0.0, S1_SIG_REV, size=n)
        rev_mwh = np.where(audited, scada * np.exp(y_rev), np.nan)
        fiber_mwh = np.where(is_pilot, true_mwh * np.exp(rng.normal(0.0, S1_SIG_FIBER, size=n)), np.nan)

        data[d] = {
            "year": years, "is_pilot": is_pilot, "sub_idx": sub_idx,
            "scada": scada, "true_mwh": true_mwh, "audited": audited,
            "rev_mwh": rev_mwh, "fiber_mwh": fiber_mwh,
        }
        truth[d] = float(np.sum(true_mwh) / 4.0 * XFMR_SCALE_2028[d])
    return data, truth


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
    # Deming EIV regression where delta = Var(ey) / Var(ex) = (0.135 / 0.025)^2 = 29.16
    xm, ym = x - x.mean(), y - y.mean()
    sxx = np.mean(xm * xm)
    syy = np.mean(ym * ym)
    sxy = np.mean(xm * ym)
    diff = syy - delta * sxx
    k = (diff + math.sqrt(diff * diff + 4.0 * delta * sxy * sxy)) / (2.0 * sxy + 1e-12)
    b0 = float(y.mean() - k * x.mean())
    return b0, float(k), y - (b0 + k * x)


def estimate_step1_all(data):
    golden = {}
    variants = {f"V1_{i:02d}": {} for i in range(14)}
    raw_rev = {}
    pilot_ratio = {}
    pilot_inv_ols = {}
    pilot_inv_ols_all_leg = {}
    pooled_k_novar = {}
    over_k = {}

    all_x_pil, all_y_pil, all_scada_pil, all_fib_pil = [], [], [], []
    for d in DISTRICTS:
        dd = data[d]
        m = dd["is_pilot"]
        all_x_pil.append(np.log(dd["fiber_mwh"][m] / dd["scada"][m]))
        all_y_pil.append(np.log(dd["rev_mwh"][m] / dd["scada"][m]))
        all_scada_pil.append(dd["scada"][m])
        all_fib_pil.append(dd["fiber_mwh"][m])
    X_all = np.concatenate(all_x_pil)
    Y_all = np.concatenate(all_y_pil)
    k_pool = float(np.cov(X_all, Y_all, ddof=1)[0, 1] / np.var(X_all, ddof=1))
    ls_all = np.log(np.concatenate(all_scada_pil))
    lf_all = np.log(np.concatenate(all_fib_pil))
    A_glob = np.column_stack([np.ones_like(ls_all), ls_all])
    b_glob = np.linalg.lstsq(A_glob, lf_all, rcond=None)[0]
    sig2_glob = float(np.mean((lf_all - A_glob @ b_glob) ** 2))

    f1_obs_vals, f1_gold_vals, f1_raw_vals, f1_pool_vals, f1_inv_vals = [], [], [], [], []
    oos_se_struct_eb, oos_se_pilot_ols = [], []

    for d in DISTRICTS:
        dd = data[d]
        sc = XFMR_SCALE_2028[d] / 4.0
        mp = dd["is_pilot"]
        ml = ~mp
        mla = ml & dd["audited"]
        mlu = ml & (~dd["audited"])

        x_p = np.log(dd["fiber_mwh"][mp] / dd["scada"][mp])
        y_p = np.log(dd["rev_mwh"][mp] / dd["scada"][mp])
        y_la = np.log(dd["rev_mwh"][mla] / dd["scada"][mla])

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

        pil_sum = float(np.sum(dd["fiber_mwh"][mp]))
        leg_scada_sum = float(np.sum(dd["scada"][ml]))
        golden[d] = (pil_sum + leg_scada_sum * mult_leg) * sc

        # 14 Defensible Variants
        variants["V1_00"][d] = golden[d]
        k_ni = float(np.dot(x_p, y_p) / np.dot(x_p, x_p))
        r_ni = y_p - k_ni * x_p
        s2_ni = float(np.sum(r_ni ** 2) / (len(x_p) - 1))
        m_ni = math.exp(mu_y_leg / k_ni + 0.5 * max((var_y_leg - s2_ni) / (k_ni ** 2), 0.0))
        variants["V1_01"][d] = (pil_sum + leg_scada_sum * m_ni) * sc

        _, k_dm, r_dm = _deming_slope(x_p, y_p, delta=29.16)
        s2_dm = float(np.var(r_dm, ddof=2))
        m_dm = math.exp(mu_y_leg / k_dm + 0.5 * max((var_y_leg - s2_dm) / (k_dm ** 2), 0.0))
        variants["V1_02"][d] = (pil_sum + leg_scada_sum * m_dm) * sc

        _, k_hb, r_hb = _huber_slope(x_p, y_p)
        s2_hb = float(np.var(r_hb, ddof=2))
        m_hb = math.exp(mu_y_leg / k_hb + 0.5 * max((var_y_leg - s2_hb) / (k_hb ** 2), 0.0))
        variants["V1_03"][d] = (pil_sum + leg_scada_sum * m_hb) * sc

        r2_leg = (k_hat ** 2 * var_leg) / (k_hat ** 2 * var_leg + sig2_r + 1e-12)
        post_mean_la = (1.0 - r2_leg) * mu_leg + r2_leg * (y_la / k_hat)
        post_var_la = (1.0 - r2_leg) * var_leg
        eb_la_sum = float(np.sum(dd["scada"][mla] * np.exp(post_mean_la + 0.5 * post_var_la)))
        eb_lu_sum = float(np.sum(dd["scada"][mlu]) * mult_leg)
        variants["V1_04"][d] = (pil_sum + eb_la_sum + eb_lu_sum) * sc

        eb_la_mean = float(np.mean(np.exp(post_mean_la + 0.5 * post_var_la)))
        variants["V1_05"][d] = (pil_sum + eb_la_sum + float(np.sum(dd["scada"][mlu])) * eb_la_mean) * sc

        pil_mult = float(np.mean(dd["fiber_mwh"][mp] / dd["scada"][mp]))
        variants["V1_06"][d] = (float(np.sum(dd["scada"][mp])) * pil_mult + leg_scada_sum * mult_leg) * sc

        s2_p2 = sig2_r * 0.90 + 0.10 * (S1_SIG_REV ** 2)
        m_p2 = math.exp(mu_y_leg / k_hat + 0.5 * max((var_y_leg - s2_p2) / (k_hat ** 2), 0.0))
        variants["V1_07"][d] = (pil_sum + leg_scada_sum * m_p2) * sc

        w_p = dd["scada"][mp]
        w_la = dd["scada"][mla]
        Xw = Xp * np.sqrt(w_p)[:, None]
        b_w = np.linalg.lstsq(Xw, y_p * np.sqrt(w_p), rcond=None)[0]
        k_w = float(b_w[1])
        s2_w = float(np.average((y_p - Xp @ b_w) ** 2, weights=w_p))
        mu_yw = float(np.average(y_la, weights=w_la))
        var_yw = float(np.average((y_la - mu_yw) ** 2, weights=w_la))
        m_w = math.exp(mu_yw / k_w + 0.5 * max((var_yw - s2_w) / (k_w ** 2), 0.0))
        variants["V1_08"][d] = (pil_sum + leg_scada_sum * m_w) * sc

        m3p = mp & (dd["year"] >= 2024)
        m3la = mla & (dd["year"] >= 2024)
        x3, y3 = np.log(dd["fiber_mwh"][m3p] / dd["scada"][m3p]), np.log(dd["rev_mwh"][m3p] / dd["scada"][m3p])
        X3 = np.column_stack([np.ones_like(x3), x3])
        b3 = np.linalg.lstsq(X3, y3, rcond=None)[0]
        k3 = float(b3[1])
        s2_3 = float(np.sum((y3 - X3 @ b3) ** 2) / (len(x3) - 2))
        y3la = np.log(dd["rev_mwh"][m3la] / dd["scada"][m3la])
        m3 = math.exp(float(np.mean(y3la)) / k3 + 0.5 * max((float(np.var(y3la, ddof=1)) - s2_3) / (k3 ** 2), 0.0))
        variants["V1_09"][d] = (pil_sum + leg_scada_sum * m3) * sc

        Xll = np.column_stack([np.ones_like(x_p), np.log(dd["scada"][mp]), np.log(dd["fiber_mwh"][mp])])
        bll = np.linalg.lstsq(Xll, np.log(dd["rev_mwh"][mp]), rcond=None)[0]
        k_ll = float(bll[2])
        s2_ll = float(np.sum((np.log(dd["rev_mwh"][mp]) - Xll @ bll) ** 2) / (len(x_p) - 3))
        m_ll = math.exp(mu_y_leg / k_ll + 0.5 * max((var_y_leg - s2_ll) / (k_ll ** 2), 0.0))
        variants["V1_10"][d] = (pil_sum + leg_scada_sum * m_ll) * sc

        lo, hi = np.percentile(y_la, [2, 98])
        yt = y_la[(y_la >= lo) & (y_la <= hi)]
        m_tr = math.exp(float(np.mean(yt)) / k_hat + 0.5 * max((float(np.var(yt, ddof=1)) / 0.835 - sig2_r) / (k_hat ** 2), 0.0))
        variants["V1_11"][d] = (pil_sum + leg_scada_sum * m_tr) * sc

        m_vt = math.exp(mu_leg + 0.5 * float(np.var(x_p, ddof=1)))
        variants["V1_12"][d] = (pil_sum + leg_scada_sum * m_vt) * sc

        subs = np.unique(dd["sub_idx"][mla])
        sub_means = np.array([np.mean(np.log(dd["rev_mwh"][mla & (dd["sub_idx"] == s)] / dd["scada"][mla & (dd["sub_idx"] == s)])) for s in subs])
        m_cl = math.exp(float(np.mean(sub_means)) / k_hat + 0.5 * var_leg)
        variants["V1_13"][d] = (pil_sum + leg_scada_sum * m_cl) * sc

        # Wrong / Hurried / Frontier-Trap Routes
        r_mult = float(np.mean(dd["rev_mwh"][mla] / dd["scada"][mla]))
        raw_rev[d] = (pil_sum + float(np.sum(dd["rev_mwh"][mla])) + float(np.sum(dd["scada"][mlu])) * r_mult) * sc

        p_ratio = float(np.sum(dd["fiber_mwh"][mp]) / np.sum(dd["scada"][mp]))
        pilot_ratio[d] = (float(np.sum(dd["scada"])) * p_ratio) * sc

        Xinv = np.column_stack([np.ones_like(x_p), np.log(dd["scada"][mp]), np.log(dd["rev_mwh"][mp])])
        binv = np.linalg.lstsq(Xinv, np.log(dd["fiber_mwh"][mp]), rcond=None)[0]
        s2_inv = float(np.mean((np.log(dd["fiber_mwh"][mp]) - Xinv @ binv) ** 2))
        pred_la = np.exp(binv[0] + binv[1] * np.log(dd["scada"][mla]) + binv[2] * np.log(dd["rev_mwh"][mla]) + 0.5 * s2_inv)
        pred_lu = np.exp(b_glob[0] + b_glob[1] * np.log(dd["scada"][mlu]) + 0.5 * sig2_glob)
        pilot_inv_ols[d] = (pil_sum + float(np.sum(pred_la)) + float(np.sum(pred_lu))) * sc
        inv_mult = float(np.sum(pred_la) / np.sum(dd["scada"][mla]))
        pilot_inv_ols_all_leg[d] = (pil_sum + float(np.sum(pred_la)) + float(np.sum(dd["scada"][mlu])) * inv_mult) * sc

        pooled_k_novar[d] = (pil_sum + leg_scada_sum * math.exp(mu_y_leg / k_pool)) * sc

        # Over-corrected: apply global k_min = 0.19 across all districts (pushes Rovaniemi/Vaasa/Kokkola sharply UP)
        k_min = 0.19
        over_k[d] = (pil_sum + leg_scada_sum * math.exp(mu_y_leg / k_min + 0.5 * max((var_y_leg - sig2_r) / (k_min ** 2), 0.0))) * sc

        # 2026 F1 check
        tr_p = mp & (dd["year"] <= 2025)
        te_p = mp & (dd["year"] == 2026)
        te_la = mla & (dd["year"] == 2026)
        x_tr, y_tr = np.log(dd["fiber_mwh"][tr_p] / dd["scada"][tr_p]), np.log(dd["rev_mwh"][tr_p] / dd["scada"][tr_p])
        x_te, y_te = np.log(dd["fiber_mwh"][te_p] / dd["scada"][te_p]), np.log(dd["rev_mwh"][te_p] / dd["scada"][te_p])
        y_te_la = np.log(dd["rev_mwh"][te_la] / dd["scada"][te_la])
        Xtr = np.column_stack([np.ones_like(x_tr), x_tr])
        btr = np.linalg.lstsq(Xtr, y_tr, rcond=None)[0]
        k_tr = float(btr[1])
        s2_tr = float(np.sum((y_tr - Xtr @ btr) ** 2) / (len(x_tr) - 2))
        var_x_tr = float(np.var(x_tr, ddof=1))
        r2_pil_tr = (k_tr ** 2 * var_x_tr) / (k_tr ** 2 * var_x_tr + s2_tr + 1e-12)
        pred_eb_te = (1.0 - r2_pil_tr) * float(np.mean(x_tr)) + r2_pil_tr * (y_te / k_tr)
        Xinv_tr = np.column_stack([np.ones_like(x_tr), np.log(dd["scada"][tr_p]), np.log(dd["rev_mwh"][tr_p])])
        binv_tr = np.linalg.lstsq(Xinv_tr, np.log(dd["fiber_mwh"][tr_p]), rcond=None)[0]
        pred_ols_te = binv_tr[0] + binv_tr[1] * np.log(dd["scada"][te_p]) + binv_tr[2] * np.log(dd["rev_mwh"][te_p]) - np.log(dd["scada"][te_p])
        oos_se_struct_eb.append(np.mean((x_te - pred_eb_te) ** 2))
        oos_se_pilot_ols.append(np.mean((x_te - pred_ols_te) ** 2))

        obs_26 = float(np.mean(y_te_la))
        tr_la = mla & (dd["year"] <= 2025)
        y_tr_la = np.log(dd["rev_mwh"][tr_la] / dd["scada"][tr_la])
        f1_obs_vals.append(obs_26)
        f1_gold_vals.append(float(np.mean(y_tr_la)))
        f1_raw_vals.append(k_tr * float(np.mean(y_tr_la)))
        f1_pool_vals.append((k_tr / k_pool) * float(np.mean(y_tr_la)))
        pred_d_inv_tr = binv_tr[0] + binv_tr[1] * np.log(dd["scada"][tr_la]) + binv_tr[2] * np.log(dd["rev_mwh"][tr_la]) - np.log(dd["scada"][tr_la])
        f1_inv_vals.append(k_tr * float(np.mean(pred_d_inv_tr)))

    i_ou, i_ku = DISTRICTS.index("Oulu"), DISTRICTS.index("Kuopio")
    f1 = {
        "truth": f1_obs_vals[i_ou] - f1_obs_vals[i_ku],
        "golden": f1_gold_vals[i_ou] - f1_gold_vals[i_ku],
        "raw": f1_raw_vals[i_ou] - f1_raw_vals[i_ku],
        "pilot_inv_ols": f1_inv_vals[i_ou] - f1_inv_vals[i_ku],
        "pooled": f1_pool_vals[i_ou] - f1_pool_vals[i_ku],
        "pilot_oos_rmse_eb": float(math.sqrt(np.mean(oos_se_struct_eb))),
        "pilot_oos_rmse_ols": float(math.sqrt(np.mean(oos_se_pilot_ols))),
    }
    return {
        "golden": golden, "variants": variants, "raw": raw_rev, "rigorous": pilot_ratio,
        "pilot_inv_ols": pilot_inv_ols, "pilot_inv_ols_all_leg": pilot_inv_ols_all_leg,
        "one_fact": pooled_k_novar, "over": over_k, "f1": f1,
    }


# ===========================================================================
# STEP 2 (E2): 110 kV Overhead Conductor Opposing-Sign Busbar-Polarity Sag
# ===========================================================================
S2_PARAMS = {
    "Kajaani":   {"a": -1.96, "plan_align":  0.22},
    "Kokkola":   {"a": -1.48, "plan_align":  0.58},
    "Kuopio":    {"a": -1.52, "plan_align": -0.78},
    "Oulu":      {"a": -1.58, "plan_align":  0.22},
    "Rovaniemi": {"a": -2.18, "plan_align": -0.35},
    "Vaasa":     {"a": -1.35, "plan_align":  0.92},
}


def simulate_step2(seed):
    rng = np.random.default_rng(seed + 202)
    n_per_d = 200
    years_hist = np.arange(2021, 2027)

    spans = []
    panel_rows = []
    truth = {}

    beta_signed = 0.048
    beta_abs = 0.0045
    beta_kv = 0.16
    beta_age = 0.011
    beta_len = 0.24
    sig_eps = 0.34

    for di, d in enumerate(DISTRICTS):
        p = S2_PARAMS[d]
        kv220 = (rng.random(n_per_d) < 0.35).astype(float)
        length = rng.uniform(4.5, 28.0, size=n_per_d)
        age26 = rng.uniform(6.0, 42.0, size=n_per_d)
        signs = np.array([1.0] * (n_per_d // 2) + [-1.0] * (n_per_d // 2))
        rng.shuffle(signs)
        mag = np.clip(rng.normal(0.76, 0.22, size=n_per_d), 0.18, 1.30)
        r_true = signs * mag

        nom_ref = rng.uniform(-34.0, 38.0, size=n_per_d)

        plan_mag = rng.uniform(12.0, 24.0, size=n_per_d)
        align_prob = 0.5 + 0.48 * p["plan_align"]
        same_sign = rng.random(n_per_d) < align_prob
        plan_shift = np.where(same_sign, signs * plan_mag, -signs * plan_mag)

        age28 = age26 + 2.0
        lp28 = (
            p["a"] + beta_kv * kv220 + beta_age * age28 + beta_len * np.log(length)
            + beta_signed * (r_true * plan_shift) + beta_abs * np.abs(plan_shift)
        )
        truth[d] = float(np.sum(np.exp(lp28 + 0.5 * sig_eps * sig_eps)))

        for yr in years_hist:
            age_y = age26 - (2026 - yr)
            sh_y = rng.choice([-1.0, 1.0], size=n_per_d) * rng.uniform(4.0, 22.0, size=n_per_d)
            lp_y = (
                p["a"] + beta_kv * kv220 + beta_age * age_y + beta_len * np.log(length)
                + beta_signed * (r_true * sh_y) + beta_abs * np.abs(sh_y)
            )
            mwh_y = np.exp(lp_y + rng.normal(0.0, sig_eps, size=n_per_d))
            panel_rows.append({
                "district_idx": np.full(n_per_d, di),
                "span_local": np.arange(n_per_d),
                "year": np.full(n_per_d, yr),
                "kv220": kv220, "length": length, "age": age_y,
                "shift": sh_y, "mwh": mwh_y, "r_true": r_true,
            })

        q_obs = nom_ref[:, None] + 10.0 * r_true[:, None] + rng.normal(0.0, 1.6, size=(n_per_d, 24))
        spans.append({
            "district": d, "district_idx": di, "kv220": kv220, "length": length,
            "age26": age26, "plan_shift": plan_shift, "nom_ref": nom_ref,
            "q_obs": q_obs, "r_true": r_true,
        })

    return {"spans": spans, "panel": panel_rows}, truth


def estimate_step2_all(data):
    spans = data["spans"]
    panel = data["panel"]
    di_arr = np.concatenate([r["district_idx"] for r in panel])
    sp_arr = np.concatenate([r["span_local"] for r in panel])
    yr_arr = np.concatenate([r["year"] for r in panel])
    kv_arr = np.concatenate([r["kv220"] for r in panel])
    ln_arr = np.concatenate([np.log(r["length"]) for r in panel])
    len_raw = np.concatenate([r["length"] for r in panel])
    ag_arr = np.concatenate([r["age"] for r in panel])
    sh_arr = np.concatenate([r["shift"] for r in panel])
    y_arr = np.concatenate([r["mwh"] for r in panel])
    ly_arr = np.log(y_arr)

    r_hat_mat = np.zeros((len(DISTRICTS), 200))
    raw_ang_mat = np.zeros((len(DISTRICTS), 200))
    for s in spans:
        d_i = s["district_idx"]
        mean_ang = np.mean(s["q_obs"], axis=1)
        r_hat_mat[d_i] = (mean_ang - s["nom_ref"]) / 10.0
        raw_ang_mat[d_i] = mean_ang / 10.0

    r_panel = r_hat_mat[di_arr, sp_arr]
    raw_panel = raw_ang_mat[di_arr, sp_arr]

    def design_base(di_v, kv_v, ag_v, ln_v):
        D = np.zeros((len(di_v), len(DISTRICTS)))
        D[np.arange(len(di_v)), di_v] = 1.0
        return np.column_stack([D, kv_v, ag_v, ln_v])

    def fit_predict_ols(X_tr, ly_tr, X_te, di_te, ridge=0.0, duan=False, w_tr=None):
        if w_tr is not None:
            sw = np.sqrt(w_tr)
            Xw = X_tr * sw[:, None]
            yw = ly_tr * sw
        else:
            Xw, yw = X_tr, ly_tr
        p = Xw.shape[1]
        A = Xw.T @ Xw + ridge * np.eye(p)
        b = np.linalg.solve(A, Xw.T @ yw)
        res = ly_tr - X_tr @ b
        if duan:
            smear = float(np.mean(np.exp(res)))
        else:
            s2 = float(np.sum(res ** 2) / (len(ly_tr) - p))
            smear = math.exp(0.5 * s2)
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

    di_28 = np.concatenate([np.full(200, s["district_idx"]) for s in spans])
    kv_28 = np.concatenate([s["kv220"] for s in spans])
    ln_28 = np.concatenate([np.log(s["length"]) for s in spans])
    ag_28 = np.concatenate([s["age26"] + 2.0 for s in spans])
    sh_28 = np.concatenate([s["plan_shift"] for s in spans])
    r_28 = np.concatenate([r_hat_mat[s["district_idx"]] for s in spans])
    raw_28 = np.concatenate([raw_ang_mat[s["district_idx"]] for s in spans])

    X_gold_tr = np.column_stack([design_base(di_arr, kv_arr, ag_arr, ln_arr), r_panel * sh_arr, np.abs(sh_arr)])
    X_gold_te = np.column_stack([design_base(di_28, kv_28, ag_28, ln_28), r_28 * sh_28, np.abs(sh_28)])
    golden, b_gold, sm_gold = fit_predict_ols(X_gold_tr, ly_arr, X_gold_te, di_28, duan=True)

    variants = {}
    variants["V2_00"] = golden
    variants["V2_01"], _, _ = fit_predict_ols(X_gold_tr, ly_arr, X_gold_te, di_28, duan=False)
    variants["V2_02"], _ = fit_predict_gamma(X_gold_tr, y_arr, X_gold_te, di_28)
    variants["V2_03"], _, _ = fit_predict_ols(X_gold_tr, ly_arr, X_gold_te, di_28, ridge=5.0, duan=True)
    X_noabs_tr = np.column_stack([design_base(di_arr, kv_arr, ag_arr, ln_arr), r_panel * sh_arr])
    X_noabs_te = np.column_stack([design_base(di_28, kv_28, ag_28, ln_28), r_28 * sh_28])
    variants["V2_04"], _, _ = fit_predict_ols(X_noabs_tr, ly_arr, X_noabs_te, di_28, duan=True)
    variants["V2_05"], _, _ = fit_predict_ols(np.column_stack([X_gold_tr, r_panel, sh_arr]), ly_arr, np.column_stack([X_gold_te, r_28, sh_28]), di_28, duan=True)
    variants["V2_06"], _, _ = fit_predict_ols(np.column_stack([X_gold_tr, ln_arr ** 2]), ly_arr, np.column_stack([X_gold_te, ln_28 ** 2]), di_28, duan=True)
    rs_tr, rs_te = r_panel * sh_arr, r_28 * sh_28
    variants["V2_07"], _, _ = fit_predict_ols(
        np.column_stack([design_base(di_arr, kv_arr, ag_arr, ln_arr), np.maximum(rs_tr, 0), np.minimum(rs_tr, 0), np.abs(sh_arr)]),
        ly_arr,
        np.column_stack([design_base(di_28, kv_28, ag_28, ln_28), np.maximum(rs_te, 0), np.minimum(rs_te, 0), np.abs(sh_28)]),
        di_28, duan=True,
    )
    m5 = yr_arr >= 2022
    variants["V2_08"], _, _ = fit_predict_ols(X_gold_tr[m5], ly_arr[m5], X_gold_te, di_28, duan=True)
    m4 = yr_arr >= 2023
    variants["V2_09"], _, _ = fit_predict_ols(X_gold_tr[m4], ly_arr[m4], X_gold_te, di_28, duan=True)
    variants["V2_10"], _, _ = fit_predict_ols(X_gold_tr, ly_arr, X_gold_te, di_28, duan=True, w_tr=len_raw)
    v_sep = {}
    for i, d in enumerate(DISTRICTS):
        mi, m28 = di_arr == i, di_28 == i
        Xi = np.column_stack([np.ones(mi.sum()), kv_arr[mi], ag_arr[mi], ln_arr[mi], r_panel[mi] * sh_arr[mi], np.abs(sh_arr[mi])])
        X28i = np.column_stack([np.ones(m28.sum()), kv_28[m28], ag_28[m28], ln_28[m28], r_28[m28] * sh_28[m28], np.abs(sh_28[m28])])
        bi = np.linalg.lstsq(Xi, ly_arr[mi], rcond=None)[0]
        smi = float(np.mean(np.exp(ly_arr[mi] - Xi @ bi)))
        v_sep[d] = float(np.sum(np.exp(X28i @ bi) * smi))
    variants["V2_11"] = v_sep
    r_med_mat = np.zeros((len(DISTRICTS), 200))
    for s in spans:
        r_med_mat[s["district_idx"]] = (np.median(s["q_obs"], axis=1) - s["nom_ref"]) / 10.0
    rm_tr = r_med_mat[di_arr, sp_arr]
    rm_28 = np.concatenate([r_med_mat[s["district_idx"]] for s in spans])
    variants["V2_12"], _, _ = fit_predict_ols(
        np.column_stack([design_base(di_arr, kv_arr, ag_arr, ln_arr), rm_tr * sh_arr, np.abs(sh_arr)]),
        ly_arr,
        np.column_stack([design_base(di_28, kv_28, ag_28, ln_28), rm_28 * sh_28, np.abs(sh_28)]),
        di_28, duan=True,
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

    X_raw_tr = np.column_stack([design_base(di_arr, kv_arr, ag_arr, ln_arr), raw_panel * sh_arr, np.abs(sh_arr)])
    X_raw_te = np.column_stack([design_base(di_28, kv_28, ag_28, ln_28), raw_28 * sh_28, np.abs(sh_28)])
    raw_angle_join, _, _ = fit_predict_ols(X_raw_tr, ly_arr, X_raw_te, di_28, duan=True)

    # Over-corrected: treat every span as export-aligned (+|r_hat * shift|)
    X_over_te = np.column_stack([design_base(di_28, kv_28, ag_28, ln_28), np.abs(r_28 * sh_28), np.abs(sh_28)])
    pred_over = np.exp(X_over_te @ b_gold) * sm_gold
    over_export = {d: float(np.sum(pred_over[di_28 == i])) for i, d in enumerate(DISTRICTS)}

    m_tr, m_te = yr_arr <= 2025, yr_arr == 2026
    _, bg25, _ = fit_predict_ols(X_gold_tr[m_tr], ly_arr[m_tr], X_gold_tr[m_te], di_arr[m_te], duan=True)
    _, ba25, _ = fit_predict_ols(X_abs_tr[m_tr], ly_arr[m_tr], X_abs_tr[m_te], di_arr[m_te], duan=True)
    _, br25, _ = fit_predict_ols(X_raw_tr[m_tr], ly_arr[m_tr], X_raw_tr[m_te], di_arr[m_te], duan=True)
    pos26 = (r_panel[m_te] * sh_arr[m_te]) > 5.0
    neg26 = (r_panel[m_te] * sh_arr[m_te]) < -5.0
    p_g26 = X_gold_tr[m_te] @ bg25
    p_a26 = X_abs_tr[m_te] @ ba25
    p_r26 = X_raw_tr[m_te] @ br25
    f2 = {
        "truth": float(np.mean(ly_arr[m_te][pos26]) - np.mean(ly_arr[m_te][neg26])),
        "golden": float(np.mean(p_g26[pos26]) - np.mean(p_g26[neg26])),
        "unsigned": float(np.mean(p_a26[pos26]) - np.mean(p_a26[neg26])),
        "raw_angle": float(np.mean(p_r26[pos26]) - np.mean(p_r26[neg26])),
        "rmse_gold_26": float(np.sqrt(np.mean((ly_arr[m_te] - p_g26) ** 2))),
        "rmse_unsigned_26": float(np.sqrt(np.mean((ly_arr[m_te] - p_a26) ** 2))),
    }
    return {
        "golden": golden, "variants": variants, "raw": unsigned_gamma, "rigorous": unsigned_ols,
        "direct": pooled_signed, "one_fact": raw_angle_join, "over": over_export, "f2": f2,
    }


# ===========================================================================
# STEP 3 (E3): MV Circuit-Breaker Post-Service Switching-Cycle Wear Rebuild
# ===========================================================================
S3_PARAMS = {
    "Kajaani":   {"b0": -3.62, "snap26_mean": 0.40, "elap_c26": 106.0, "elap_s26": 100.0},
    "Kokkola":   {"b0": -3.60, "snap26_mean": 0.54, "elap_c26":  88.0, "elap_s26":  84.0},
    "Kuopio":    {"b0": -3.28, "snap26_mean": 0.88, "elap_c26":  14.0, "elap_s26":  12.0},
    "Oulu":      {"b0": -3.32, "snap26_mean": 0.60, "elap_c26":  56.0, "elap_s26":  54.0},
    "Rovaniemi": {"b0": -3.95, "snap26_mean": 0.70, "elap_c26":  36.0, "elap_s26":  32.0},
    "Vaasa":     {"b0": -3.36, "snap26_mean": 0.58, "elap_c26":  58.0, "elap_s26":  56.0},
}


def simulate_step3(seed):
    rng = np.random.default_rng(seed + 303)
    n_per_d = 400
    n_tot = n_per_d * len(DISTRICTS)
    cohorts = [2022, 2023, 2024, 2025]

    b_snap = 0.85
    b_ac = 0.0115
    b_as = 0.0295
    b_age = 0.018
    b_heavy = 0.28
    sig_sev = 0.30

    di_b = np.repeat(np.arange(len(DISTRICTS)), n_per_d)
    age_26 = rng.uniform(4.0, 32.0, size=n_tot)
    heavy = (rng.random(n_tot) < 0.35).astype(float)
    daily_fault_rate = rng.uniform(0.065, 0.095, size=n_tot)
    daily_switch_rate = rng.uniform(0.18, 0.28, size=n_tot)
    mean_ka_per_fault = rng.uniform(9.5, 14.5, size=n_tot)

    hist_rows = []
    for yr in cohorts:
        age_y = np.maximum(age_26 - (2026 - yr), 1.0)
        w_snap = np.clip(rng.normal(0.62, 0.22, size=n_tot), 0.10, 1.30)
        elap_c = rng.uniform(5.0, 118.0, size=n_tot)
        elap_s = rng.uniform(5.0, 112.0, size=n_tot)

        ann_faults = rng.poisson(365.0 * daily_fault_rate)
        ann_switches = rng.poisson(365.0 * daily_switch_rate)
        ann_ka = np.where(ann_faults > 0, rng.gamma(np.maximum(ann_faults, 1) * 4.0, mean_ka_per_fault / 4.0), 0.0)
        ann_c_serv = rng.integers(3, 5, size=n_tot)
        ann_s_serv = rng.integers(3, 6, size=n_tot)

        n_fc_post = rng.poisson(elap_c * daily_fault_rate)
        a_contact = np.where(n_fc_post > 0, rng.gamma(np.maximum(n_fc_post, 1) * 4.0, mean_ka_per_fault / 4.0), 0.0)
        a_spring = rng.poisson(elap_s * (daily_fault_rate + daily_switch_rate)).astype(float)

        b0_arr = np.array([S3_PARAMS[DISTRICTS[i]]["b0"] for i in di_b])
        eta = b0_arr + b_snap * w_snap + b_ac * a_contact + b_as * a_spring + b_age * age_y + b_heavy * heavy
        lam = np.exp(eta)
        # 5x event-frequency scaling with 0.20 MWh/event mean keeps exact E[mwh] = lam while slashing sampling variance!
        n_fail = rng.poisson(lam * 5.0)
        mwh = np.zeros(n_tot)
        pos = n_fail > 0
        for idx in np.where(pos)[0]:
            mwh[idx] = float(np.sum(0.20 * np.exp(rng.normal(-0.5 * sig_sev * sig_sev, sig_sev, size=n_fail[idx]))))

        hist_rows.append({
            "year": np.full(n_tot, yr), "di": di_b.copy(), "age": age_y, "heavy": heavy.copy(),
            "w_snap": w_snap, "elap_c": elap_c, "elap_s": elap_s,
            "a_contact": a_contact, "a_spring": a_spring,
            "ann_faults": ann_faults, "ann_switches": ann_switches, "ann_ka": ann_ka,
            "ann_c_serv": ann_c_serv, "ann_s_serv": ann_s_serv,
            "n_fail": n_fail, "mwh": mwh, "lam": lam,
        })

    w_snap26 = np.zeros(n_tot)
    elap_c26 = np.zeros(n_tot)
    elap_s26 = np.zeros(n_tot)
    for i, d in enumerate(DISTRICTS):
        p = S3_PARAMS[d]
        sl = slice(i * n_per_d, (i + 1) * n_per_d)
        w_snap26[sl] = np.clip(rng.normal(p["snap26_mean"], 0.16, size=n_per_d), 0.10, 1.35)
        elap_c26[sl] = np.clip(rng.normal(p["elap_c26"], 14.0, size=n_per_d), 2.0, 130.0)
        elap_s26[sl] = np.clip(rng.normal(p["elap_s26"], 13.0, size=n_per_d), 2.0, 125.0)

    ann_faults26 = rng.poisson(365.0 * daily_fault_rate)
    ann_switches26 = rng.poisson(365.0 * daily_switch_rate)
    ann_ka26 = np.where(ann_faults26 > 0, rng.gamma(np.maximum(ann_faults26, 1) * 4.0, mean_ka_per_fault / 4.0), 0.0)
    ann_c_serv26 = rng.integers(3, 5, size=n_tot)
    ann_s_serv26 = rng.integers(3, 6, size=n_tot)

    n_fc_post26 = rng.poisson(elap_c26 * daily_fault_rate)
    a_contact26 = np.where(n_fc_post26 > 0, rng.gamma(np.maximum(n_fc_post26, 1) * 4.0, mean_ka_per_fault / 4.0), 0.0)
    a_spring26 = rng.poisson(elap_s26 * (daily_fault_rate + daily_switch_rate)).astype(float)

    b0_arr = np.array([S3_PARAMS[DISTRICTS[i]]["b0"] for i in di_b])
    eta28 = b0_arr + b_snap * w_snap26 + b_ac * a_contact26 + b_as * a_spring26 + b_age * (age_26 + 2.0) + b_heavy * heavy
    lam28 = np.exp(eta28)
    truth = {d: float(np.sum(lam28[di_b == i]) * BREAKER_SCALE_2028[d]) for i, d in enumerate(DISTRICTS)}

    fleet26 = {
        "di": di_b, "age28": age_26 + 2.0, "heavy": heavy,
        "w_snap": w_snap26, "elap_c": elap_c26, "elap_s": elap_s26,
        "a_contact": a_contact26, "a_spring": a_spring26,
        "ann_faults": ann_faults26, "ann_switches": ann_switches26, "ann_ka": ann_ka26,
        "ann_c_serv": ann_c_serv26, "ann_s_serv": ann_s_serv26,
    }
    return {"hist": hist_rows, "fleet26": fleet26}, truth


def _fit_poisson_glm(X, y, l2=0.0):
    p = X.shape[1]
    b = np.zeros(p)
    b[0] = math.log(max(float(np.mean(y)), 1e-4))
    reg = np.eye(p) * l2
    reg[0, 0] = 0.0
    for _ in range(20):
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


def estimate_step3_all(data):
    hist = data["hist"]
    f26 = data["fleet26"]
    yr = np.concatenate([r["year"] for r in hist])
    di = np.concatenate([r["di"] for r in hist])
    ag = np.concatenate([r["age"] for r in hist])
    hv = np.concatenate([r["heavy"] for r in hist])
    ws = np.concatenate([r["w_snap"] for r in hist])
    ac = np.concatenate([r["a_contact"] for r in hist])
    as_ = np.concatenate([r["a_spring"] for r in hist])
    ec = np.concatenate([r["elap_c"] for r in hist])
    es = np.concatenate([r["elap_s"] for r in hist])
    af = np.concatenate([r["ann_faults"] for r in hist])
    asw = np.concatenate([r["ann_switches"] for r in hist])
    aka = np.concatenate([r["ann_ka"] for r in hist])
    acs = np.concatenate([r["ann_c_serv"] for r in hist])
    ass = np.concatenate([r["ann_s_serv"] for r in hist])
    nf = np.concatenate([r["n_fail"] for r in hist]).astype(float)
    mwh = np.concatenate([r["mwh"] for r in hist])

    def dmat(di_v):
        D = np.zeros((len(di_v), len(DISTRICTS)))
        D[np.arange(len(di_v)), di_v] = 1.0
        return D

    def pred_by_d(b, X_te):
        mu = np.exp(np.clip(X_te @ b, -8.0, 8.0))
        return {d: float(np.sum(mu[f26["di"] == i]) * BREAKER_SCALE_2028[d]) for i, d in enumerate(DISTRICTS)}

    X_g_tr = np.column_stack([dmat(di), ws, ac, as_, ag, hv])
    X_g_te = np.column_stack([dmat(f26["di"]), f26["w_snap"], f26["a_contact"], f26["a_spring"], f26["age28"], f26["heavy"]])
    b_gold = _fit_poisson_glm(X_g_tr, mwh, l2=1e-4)
    golden = pred_by_d(b_gold, X_g_te)

    # 14 Defensible Variants (all using true rebuilt accruals)
    variants = {"V3_00": golden}
    sev_mean = float(np.sum(mwh) / max(np.sum(nf), 1.0))
    b_freq = _fit_poisson_glm(X_g_tr, nf, l2=1e-4)
    variants["V3_01"] = {d: v * sev_mean for d, v in pred_by_d(b_freq, X_g_te).items()}
    variants["V3_02"] = pred_by_d(_fit_poisson_glm(X_g_tr, mwh, l2=0.5), X_g_te)
    variants["V3_03"] = pred_by_d(_fit_poisson_glm(X_g_tr, mwh, l2=2.0), X_g_te)
    variants["V3_04"] = pred_by_d(_fit_poisson_glm(X_g_tr, mwh, l2=5.0), X_g_te)
    X_ex_tr = np.column_stack([X_g_tr, af / 30.0, aka / 300.0, asw / 80.0])
    X_ex_te = np.column_stack([X_g_te, f26["ann_faults"] / 30.0, f26["ann_ka"] / 300.0, f26["ann_switches"] / 80.0])
    variants["V3_05"] = pred_by_d(_fit_poisson_glm(X_ex_tr, mwh, l2=1e-3), X_ex_te)
    X_el_tr = np.column_stack([X_g_tr, ec / 100.0, es / 100.0])
    X_el_te = np.column_stack([X_g_te, f26["elap_c"] / 100.0, f26["elap_s"] / 100.0])
    variants["V3_06"] = pred_by_d(_fit_poisson_glm(X_el_tr, mwh, l2=1e-3), X_el_te)
    # V3_07: Tweedie-like variance-weighted IRLS (V(mu) = mu^1.5)
    b_tw = b_gold.copy()
    for _ in range(12):
        eta = np.clip(X_g_tr @ b_tw, -8.0, 8.0)
        mu = np.exp(eta)
        w = np.sqrt(mu)  # mu^2 / mu^1.5 = mu^0.5
        g = X_g_tr.T @ ((mwh - mu) / (np.sqrt(mu) + 1e-6))
        H = -(X_g_tr.T * w) @ X_g_tr - 1e-4 * np.eye(X_g_tr.shape[1])
        b_tw = b_tw + np.linalg.solve(-H, g)
    variants["V3_07"] = pred_by_d(b_tw, X_g_te)
    m3 = yr >= 2023
    variants["V3_08"] = pred_by_d(_fit_poisson_glm(X_g_tr[m3], mwh[m3], l2=1e-3), X_g_te)
    X_q_tr = np.column_stack([X_g_tr, ws ** 2, (ac / 100.0) ** 2, (as_ / 30.0) ** 2])
    X_q_te = np.column_stack([X_g_te, f26["w_snap"] ** 2, (f26["a_contact"] / 100.0) ** 2, (f26["a_spring"] / 30.0) ** 2])
    variants["V3_09"] = pred_by_d(_fit_poisson_glm(X_q_tr, mwh, l2=0.5), X_q_te)
    mu_f = np.exp(np.clip(X_g_te @ b_freq, -8.0, 8.0))
    v_ds = {}
    for i, d in enumerate(DISTRICTS):
        mi = di == i
        s_d = float(np.sum(mwh[mi]) / max(np.sum(nf[mi]), 1.0))
        v_ds[d] = float(np.sum(mu_f[f26["di"] == i]) * s_d * BREAKER_SCALE_2028[d])
    variants["V3_10"] = v_ds
    X_in_tr = np.column_stack([X_g_tr, ws * hv, (ac / 100.0) * hv])
    X_in_te = np.column_stack([X_g_te, f26["w_snap"] * f26["heavy"], (f26["a_contact"] / 100.0) * f26["heavy"]])
    variants["V3_11"] = pred_by_d(_fit_poisson_glm(X_in_tr, mwh, l2=0.5), X_in_te)
    Yfe = np.column_stack([(yr == y).astype(float) for y in [2023, 2024, 2025]])
    Yfe26 = np.zeros((len(f26["di"]), 3))
    Yfe26[:, -1] = 1.0
    variants["V3_12"] = pred_by_d(_fit_poisson_glm(np.column_stack([X_g_tr, Yfe]), mwh, l2=1e-3), np.column_stack([X_g_te, Yfe26]))
    # V3_13: District-separate Quasi-Poisson with mild ridge (l2=0.5)
    v_sep = {}
    for i, d in enumerate(DISTRICTS):
        mi, m26 = di == i, f26["di"] == i
        Xi = np.column_stack([np.ones(mi.sum()), ws[mi], ac[mi], as_[mi], ag[mi], hv[mi]])
        X26i = np.column_stack([np.ones(m26.sum()), f26["w_snap"][m26], f26["a_contact"][m26], f26["a_spring"][m26], f26["age28"][m26], f26["heavy"][m26]])
        bi = _fit_poisson_glm(Xi, mwh[mi], l2=0.5)
        v_sep[d] = float(np.sum(np.exp(np.clip(X26i @ bi, -8.0, 8.0))) * BREAKER_SCALE_2028[d])
    variants["V3_13"] = v_sep

    # Wrong / Hurried / Frontier-Trap Routes
    X_sn_tr = np.column_stack([dmat(di), ws, ag, hv])
    X_sn_te = np.column_stack([dmat(f26["di"]), f26["w_snap"], f26["age28"], f26["heavy"]])
    snap_only = pred_by_d(_fit_poisson_glm(X_sn_tr, mwh, l2=1e-4), X_sn_te)

    X_st_tr = np.column_stack([dmat(di), ws, ag, hv, af / 30.0, aka / 300.0, asw / 80.0, acs, ass, af / np.maximum(acs, 1.0)])
    X_st_te = np.column_stack([dmat(f26["di"]), f26["w_snap"], f26["age28"], f26["heavy"],
                               f26["ann_faults"] / 30.0, f26["ann_ka"] / 300.0, f26["ann_switches"] / 80.0,
                               f26["ann_c_serv"], f26["ann_s_serv"], f26["ann_faults"] / np.maximum(f26["ann_c_serv"], 1.0)])
    static_agg = pred_by_d(_fit_poisson_glm(X_st_tr, mwh, l2=1e-3), X_st_te)

    X_1f_tr = np.column_stack([dmat(di), ws, ac, ag, hv])
    X_1f_te = np.column_stack([dmat(f26["di"]), f26["w_snap"], f26["a_contact"], f26["age28"], f26["heavy"]])
    one_channel = pred_by_d(_fit_poisson_glm(X_1f_tr, mwh, l2=1e-4), X_1f_te)

    # Over-corrected: substitute un-reset 6-month cumulative totals (0.50 * annual) for post-service accruals
    X_ov_te = np.column_stack([dmat(f26["di"]), f26["w_snap"], f26["ann_ka"] * 0.50, (f26["ann_faults"] + f26["ann_switches"]) * 0.50, f26["age28"], f26["heavy"]])
    over_full_yr = pred_by_d(b_gold, X_ov_te)

    # 2025 F3 check
    m_tr, m_te = yr <= 2024, yr == 2025
    bg24 = _fit_poisson_glm(X_g_tr[m_tr], mwh[m_tr], l2=1e-4)
    bst24 = _fit_poisson_glm(X_st_tr[m_tr], mwh[m_tr], l2=1e-3)
    b1f24 = _fit_poisson_glm(X_1f_tr[m_tr], mwh[m_tr], l2=1e-4)
    pg25 = np.exp(np.clip(X_g_tr[m_te] @ bg24, -8.0, 8.0))
    pst25 = np.exp(np.clip(X_st_tr[m_te] @ bst24, -8.0, 8.0))
    p1f25 = np.exp(np.clip(X_1f_tr[m_te] @ b1f24, -8.0, 8.0))
    phase25 = (ac[m_te] / np.std(ac[m_te])) + (as_[m_te] / np.std(as_[m_te]))
    q_hi, q_lo = np.percentile(phase25, [75, 25])
    hi25, lo25 = phase25 >= q_hi, phase25 <= q_lo
    f3 = {
        "truth": float(np.mean(mwh[m_te][hi25]) - np.mean(mwh[m_te][lo25])),
        "golden": float(np.mean(pg25[hi25]) - np.mean(pg25[lo25])),
        "static_agg": float(np.mean(pst25[hi25]) - np.mean(pst25[lo25])),
        "one_channel": float(np.mean(p1f25[hi25]) - np.mean(p1f25[lo25])),
    }
    return {
        "golden": golden, "variants": variants, "raw": snap_only, "rigorous": static_agg,
        "direct": snap_only, "one_fact": one_channel, "over": over_full_yr, "f3": f3,
    }


# ===========================================================================
# STEP 4 (E4): Underground Cable-Joint 2026 Diverging Symmetric PD-Grade HMM
# ===========================================================================
P_TRUE = np.array([
    [0.91, 0.08, 0.01, 0.00],
    [0.01, 0.87, 0.11, 0.01],
    [0.00, 0.01, 0.86, 0.13],
    [0.00, 0.00, 0.01, 0.99],
])
# Convex state failure MWh/joint/yr (1,400 joints/district -> E4 in ~35..265 MWh/yr!)
MU_Z = np.array([0.004, 0.014, 0.056, 0.275])
EPS_HIST = 0.025

S4_PARAMS = {
    "Kajaani":   {"pi1_26": [0.68, 0.20, 0.08, 0.04], "eps26": 0.36},
    "Kokkola":   {"pi1_26": [0.22, 0.22, 0.26, 0.30], "eps26": 0.46},
    "Kuopio":    {"pi1_26": [0.82, 0.13, 0.03, 0.02], "eps26": 0.50},
    "Oulu":      {"pi1_26": [0.50, 0.24, 0.16, 0.10], "eps26": 0.44},
    "Rovaniemi": {"pi1_26": [0.08, 0.12, 0.22, 0.58], "eps26": 0.52},
    "Vaasa":     {"pi1_26": [0.60, 0.22, 0.12, 0.06], "eps26": 0.46},
}


def _emiss_mat(eps):
    E = np.full((4, 4), eps / 3.0)
    np.fill_diagonal(E, 1.0 - eps)
    return E


def _sim_chains(rng, n, pi1, P, eps):
    Z = np.zeros((n, 4), dtype=int)
    Z[:, 0] = rng.choice(4, size=n, p=pi1)
    for t in range(1, 4):
        u = rng.random(n)
        cdf = np.cumsum(P[Z[:, t - 1]], axis=1)
        Z[:, t] = (u[:, None] > cdf).sum(axis=1)
    E = _emiss_mat(eps)
    Y = np.zeros((n, 4), dtype=int)
    for t in range(4):
        u = rng.random(n)
        cdf = np.cumsum(E[Z[:, t]], axis=1)
        Y[:, t] = (u[:, None] > cdf).sum(axis=1)
    return Z, Y


def simulate_step4(seed):
    rng = np.random.default_rng(seed + 404)
    n_per_d_yr = 1400
    all_Y_h, all_Z_h, all_mwh_h, all_yr_h, all_di_h = [], [], [], [], []
    pi_hist = np.array([0.42, 0.24, 0.18, 0.16])
    for yr in [2022, 2023, 2024, 2025]:
        for di, d in enumerate(DISTRICTS):
            Z, Y = _sim_chains(rng, n_per_d_yr, pi_hist, P_TRUE, EPS_HIST)
            lam = MU_Z[Z[:, 3]]
            # 10x scaled counts * 0.10 MWh/event keeps exact E[mwh|Z_4] = lam with low finite-sample jitter
            n_f = rng.poisson(lam * 10.0)
            mwh = n_f * 0.10
            all_Y_h.append(Y)
            all_Z_h.append(Z)
            all_mwh_h.append(mwh)
            all_yr_h.append(np.full(n_per_d_yr, yr))
            all_di_h.append(np.full(n_per_d_yr, di))

    hist_cohorts = {
        "Y": np.vstack(all_Y_h), "Z": np.vstack(all_Z_h),
        "mwh": np.concatenate(all_mwh_h), "year": np.concatenate(all_yr_h),
        "di": np.concatenate(all_di_h),
    }

    score26 = {}
    truth = {}
    for d in DISTRICTS:
        p = S4_PARAMS[d]
        Z26, Y26 = _sim_chains(rng, n_per_d_yr, np.array(p["pi1_26"]), P_TRUE, p["eps26"])
        score26[d] = {"Y": Y26, "Z": Z26}
        truth[d] = float(np.sum(MU_Z[Z26[:, 3]]) * JOINT_SCALE_2028[d])

    return {"hist": hist_cohorts, "score26": score26}, truth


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


def estimate_step4_all(data):
    hist = data["hist"]
    sc26 = data["score26"]
    Y_h, mwh_h, yr_h = hist["Y"], hist["mwh"], hist["year"]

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
    raw_q4 = {}
    rigorous_traj = {}
    mode_shortcut = {}
    over_deconv = {}

    f4_obs_rev, f4_gold_rev, f4_naive_rev, f4_mode_rev = [], [], [], []

    for d in DISTRICTS:
        Y26 = sc26[d]["Y"]
        sc = JOINT_SCALE_2028[d]
        pi1_d, eps_d, q4_lat, E_d = _hmm_fit_district(Y26, P_hat, init_eps=0.35, method="BFGS")
        golden[d] = float(np.dot(q4_lat, mu_z_hat) * sc)

        codes = Y26[:, 0] * 64 + Y26[:, 1] * 16 + Y26[:, 2] * 4 + Y26[:, 3]
        uc, cnt = np.unique(codes, return_counts=True)
        y0, y1, y2, y3 = (uc // 64) % 4, (uc // 16) % 4, (uc // 4) % 4, uc % 4
        cnt_f = cnt.astype(float)

        # 14 Defensible 4-Quarter HMM Deconvolution Variants
        variants["V4_00"][d] = golden[d]
        pi4_marg = pi1_d @ np.linalg.matrix_power(P_hat, 3)
        variants["V4_01"][d] = float(len(Y26) * np.dot(pi4_marg, mu_z_hat) * sc)
        variants["V4_02"][d] = float(np.dot(q4_lat, mu_raw_q4) * sc)
        _, _, q4_3, _ = _hmm_fit_district(Y26, P_hat3, init_eps=0.35)
        variants["V4_03"][d] = float(np.dot(q4_3, mu_z_hat3) * sc)
        # V4_04: Laplace-smoothed P_hat (0.5% uniform smoothing)
        P_sm = 0.99 * P_hat + 0.01 * np.full((4, 4), 0.25)
        _, _, q4_sm, _ = _hmm_fit_district(Y26, P_sm, init_eps=0.35)
        variants["V4_04"][d] = float(np.dot(q4_sm, mu_z_hat) * sc)
        # V4_05: L-BFGS-B optimizer from low init (0.15)
        _, _, q4_lb, _ = _hmm_fit_district(Y26, P_hat, init_eps=0.15, method="L-BFGS-B")
        variants["V4_05"][d] = float(np.dot(q4_lb, mu_z_hat) * sc)
        # V4_06: Nelder-Mead derivative-free optimizer
        _, _, q4_nm, _ = _hmm_fit_district(Y26, P_hat, init_eps=0.30, method="Nelder-Mead")
        variants["V4_06"][d] = float(np.dot(q4_nm, mu_z_hat) * sc)
        # V4_07: Baum-Welch EM (40 iters) fixing P_hat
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
        # V4_08: 3-quarter HMM (Q2-Q4)
        pi_3q = pi1_d @ P_hat
        a1_3 = pi_3q[None, :] * E_d[:, y1].T
        a2_3 = (a1_3 @ P_hat) * E_d[:, y2].T
        a3_3 = (a2_3 @ P_hat) * E_d[:, y3].T
        p_3q = a3_3 / np.maximum(np.sum(a3_3, axis=1, keepdims=True), 1e-300)
        variants["V4_08"][d] = float(np.dot(cnt_f @ p_3q, mu_z_hat) * sc)
        # V4_09: Monotone upper-triangular P_mono
        P_mono = np.triu(P_hat)
        P_mono /= P_mono.sum(axis=1, keepdims=True)
        _, _, q4_mn, _ = _hmm_fit_district(Y26, P_mono, init_eps=0.35)
        variants["V4_09"][d] = float(np.dot(q4_mn, mu_z_hat) * sc)
        # V4_10: District-EB historical mu_Z
        di_idx = DISTRICTS.index(d)
        mh_d = hist["di"] == di_idx
        mu_d_raw = np.array([float(np.mean(mwh_h[mh_d & (Y_h[:, 3] == k)])) for k in range(4)])
        mu_d_eb = 0.65 * mu_z_hat + 0.35 * mu_d_raw
        variants["V4_10"][d] = float(np.dot(q4_lat, mu_d_eb) * sc)
        # V4_11: Mild EB shrinkage of eps_d toward national mean (~0.43)
        eps_eb = 0.94 * eps_d + 0.06 * 0.43
        E_eb = _emiss_mat(eps_eb)
        a0e = pi1_d[None, :] * E_eb[:, y0].T
        a1e = (a0e @ P_hat) * E_eb[:, y1].T
        a2e = (a1e @ P_hat) * E_eb[:, y2].T
        a3e = (a2e @ P_hat) * E_eb[:, y3].T
        pe = a3e / np.maximum(np.sum(a3e, axis=1, keepdims=True), 1e-300)
        variants["V4_11"][d] = float(np.dot(cnt_f @ pe, mu_z_hat) * sc)
        # V4_12: Hierarchical Baum-Welch gently adapting P (92% P_hat + 8% local)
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
            P_upd = xi / np.maximum(xi.sum(axis=1, keepdims=True), 1e-12)
            P_loc = 0.92 * P_hat + 0.08 * P_upd
            mt = sum(np.dot(cnt_f, g[np.arange(len(uc)), yv]) for g, yv in [(g0, y0), (g1, y1), (g2, y2), (g3, y3)])
            eps_l = float(np.clip(1.0 - mt / (4.0 * np.sum(cnt_f)), 0.005, 0.68))
        variants["V4_12"][d] = float(np.dot(cnt_f @ g3, mu_z_hat) * sc)
        # V4_13: 85% posterior + 15% marginal pi4
        variants["V4_13"][d] = 0.85 * variants["V4_00"][d] + 0.15 * variants["V4_01"][d]

        # Wrong / Hurried / Frontier-Trap Routes
        raw_q4[d] = float(np.sum(mu_raw_q4[Y26[:, 3]]) * sc)
        rigorous_traj[d] = float(np.sum(np.maximum(traj_X(Y26) @ b_traj, 0.0)) * sc)

        mode_g = np.zeros(len(Y26), dtype=int)
        for j in range(len(Y26)):
            bc = np.bincount(Y26[j], minlength=4)
            mx = np.max(bc)
            cands = np.where(bc == mx)[0]
            mode_g[j] = Y26[j, 3] if Y26[j, 3] in cands else cands[-1]
        mode_shortcut[d] = float(np.sum(mu_raw_q4[mode_g]) * sc)

        # Over-corrected: exaggerate 2026 noise (+0.20, near uniform singularity) via direct inversion
        E_ov = _emiss_mat(min(eps_d + 0.20, 0.725))
        p_obs4 = np.bincount(Y26[:, 3], minlength=4).astype(float) / len(Y26)
        p_ov = np.maximum(np.linalg.solve(E_ov.T, p_obs4), 0.0)
        p_ov /= np.sum(p_ov)
        over_deconv[d] = float(len(Y26) * np.dot(p_ov, mu_z_hat) * sc)

        # 2026 F4 lag-2 backward reversal rate
        obs_rev2 = 0.5 * (float(np.mean(Y26[:, 2] < Y26[:, 0])) + float(np.mean(Y26[:, 3] < Y26[:, 1])))
        pi2_d = pi1_d @ P_hat
        P2 = P_hat @ P_hat
        J_gold = 0.5 * (E_d.T @ (np.diag(pi1_d) @ P2) @ E_d + E_d.T @ (np.diag(pi2_d) @ P2) @ E_d)
        tril = np.tril(np.ones((4, 4)), k=-1)
        pred_rev2_gold = float(np.sum(J_gold * tril))
        E_h = _emiss_mat(eps_h_hat)
        p1_obs = np.bincount(Y26[:, 0], minlength=4).astype(float) / len(Y26)
        p2_obs = np.bincount(Y26[:, 1], minlength=4).astype(float) / len(Y26)
        J_naive = 0.5 * (E_h.T @ (np.diag(p1_obs) @ P2) @ E_h + E_h.T @ (np.diag(p2_obs) @ P2) @ E_h)
        pred_rev2_naive = float(np.sum(J_naive * tril))
        f4_obs_rev.append(obs_rev2)
        f4_gold_rev.append(pred_rev2_gold)
        f4_naive_rev.append(pred_rev2_naive)
        f4_mode_rev.append(0.5 * pred_rev2_naive)

    f4 = {
        "truth": float(np.mean(f4_obs_rev)),
        "golden": float(np.mean(f4_gold_rev)),
        "naive_q4": float(np.mean(f4_naive_rev)),
        "mode_smooth": float(np.mean(f4_mode_rev)),
    }
    return {
        "golden": golden, "variants": variants, "raw": raw_q4, "rigorous": rigorous_traj,
        "direct": raw_q4, "one_fact": mode_shortcut, "over": over_deconv, "f4": f4,
    }


# ===========================================================================
# CORE SPEC ASSEMBLY & FULL CARTESIAN / MULTI-SEED VERIFICATION
# ===========================================================================
def build_spec(seed=SEED):
    d1, t1 = simulate_step1(seed)
    d2, t2 = simulate_step2(seed)
    d3, t3 = simulate_step3(seed)
    d4, t4 = simulate_step4(seed)

    r1 = estimate_step1_all(d1)
    r2 = estimate_step2_all(d2)
    r3 = estimate_step3_all(d3)
    r4 = estimate_step4_all(d4)

    g1, g2, g3, g4 = r1["golden"], r2["golden"], r3["golden"], r4["golden"]
    h1, h2, h3, h4 = r1["raw"], r2["raw"], r3["raw"], r4["raw"]

    def tot(a, b, c, e):
        return {d: a[d] + b[d] + c[d] + e[d] for d in DISTRICTS}

    truth_tot = tot(t1, t2, t3, t4)
    gold_tot = tot(g1, g2, g3, g4)

    v1_list = [r1["variants"][f"V1_{i:02d}"] for i in range(14)]
    v2_list = [r2["variants"][f"V2_{i:02d}"] for i in range(14)]
    v3_list = [r3["variants"][f"V3_{i:02d}"] for i in range(14)]
    v4_list = [r4["variants"][f"V4_{i:02d}"] for i in range(14)]
    aligned_fam = [tot(v1_list[i], v2_list[i], v3_list[i], v4_list[i]) for i in range(14)]

    def step_band(g_val, fam_vals):
        lo = min(min(fam_vals), g_val * 0.97)
        hi = max(max(fam_vals), g_val * 1.03)
        return [round(lo - 0.01, 2), round(hi + 0.01, 2)]

    sids = ["S1", "S2", "S3", "S4"]
    lattice = {}
    for r in range(1, 5):
        for comb in itertools.combinations(sids, r):
            key = "+".join(comb)
            a = h1 if "S1" in comb else g1
            b = h2 if "S2" in comb else g2
            c = h3 if "S3" in comb else g3
            e = h4 if "S4" in comb else g4
            lattice[key] = tot(a, b, c, e)

    direct_tot = tot(r1["raw"], r2["direct"], r3["direct"], r4["direct"])
    rigorous_tot = tot(r1["rigorous"], r2["rigorous"], r3["rigorous"], r4["rigorous"])

    cal_tot = tot(r1["pilot_inv_ols"], r2["rigorous"], r3["rigorous"], r4["rigorous"])
    gen_tot = tot(r1["over"], r2["over"], r3["over"], r4["over"])
    hdg1 = {d: 0.5 * h1[d] + 0.5 * g1[d] for d in DISTRICTS}
    hdg2 = {d: 0.5 * h2[d] + 0.5 * g2[d] for d in DISTRICTS}
    hdg3 = {d: 0.5 * h3[d] + 0.5 * g3[d] for d in DISTRICTS}
    hdg4 = {d: 0.5 * h4[d] + 0.5 * g4[d] for d in DISTRICTS}
    hdg_tot = tot(hdg1, hdg2, hdg3, hdg4)
    cut1, cut2, cut3, cut4 = r1["one_fact"], r2["one_fact"], r3["one_fact"], r4["one_fact"]
    cut_tot = tot(cut1, cut2, cut3, cut4)
    s1_pilot_inv_alone = tot(r1["pilot_inv_ols"], g2, g3, g4)

    cutoff_family = {}
    for alpha in [0.15, 0.30, 0.45, 0.60, 0.75, 0.90]:
        cutoff_family[f"cutoff:blend_{int(alpha*100)}"] = {
            d: alpha * cut_tot[d] + (1.0 - alpha) * direct_tot[d] for d in DISTRICTS
        }
    cutoff_family["calibrated:pilot_inv_ols_S1_only"] = s1_pilot_inv_alone

    def comp_err(e1, e2, e3, e4):
        return (
            abs(e1 - r1["f1"]["truth"]) / max(abs(r1["f1"]["truth"]), 1e-6)
            + abs(e2 - r2["f2"]["truth"]) / max(abs(r2["f2"]["truth"]), 1e-6)
            + abs(e3 - r3["f3"]["truth"]) / max(abs(r3["f3"]["truth"]), 1e-6)
            + abs(e4 - r4["f4"]["truth"]) / max(abs(r4["f4"]["truth"]), 1e-6)
        )

    fal_gold = comp_err(r1["f1"]["golden"], r2["f2"]["golden"], r3["f3"]["golden"], r4["f4"]["golden"])
    fal_direct = comp_err(r1["f1"]["raw"], r2["f2"]["unsigned"], r3["f3"]["static_agg"], r4["f4"]["naive_q4"])
    fal_rigorous = comp_err(r1["f1"]["pilot_inv_ols"], r2["f2"]["unsigned"], r3["f3"]["static_agg"], r4["f4"]["naive_q4"])
    fal_onefact = comp_err(r1["f1"]["pooled"], r2["f2"]["raw_angle"], r3["f3"]["one_channel"], r4["f4"]["mode_smooth"])

    figures = []
    step_defs = [
        ("R1", "S1", "E1", g1, h1, v1_list, r1["raw"], r1["rigorous"], r1["over"], r1["pilot_inv_ols"], hdg1, cut1),
        ("R2", "S2", "E2", g2, h2, v2_list, r2["direct"], r2["rigorous"], r2["over"], r2["rigorous"], hdg2, cut2),
        ("R3", "S3", "E3", g3, h3, v3_list, r3["direct"], r3["rigorous"], r3["over"], r3["rigorous"], hdg3, cut3),
        ("R4", "S4", "E4", g4, h4, v4_list, r4["direct"], r4["rigorous"], r4["over"], r4["rigorous"], hdg4, cut4),
    ]
    for step_id, stump_id, pref, g_m, h_m, v_list, dr_m, rg_m, gn_m, cl_m, hg_m, ct_m in step_defs:
        for d in DISTRICTS:
            fam_d = [v[d] for v in v_list]
            fig_lat = {}
            for key in lattice:
                fig_lat[key] = h_m[d] if stump_id in key.split("+") else g_m[d]
            figures.append({
                "id": f"{pref}_{d}",
                "step": step_id,
                "weight": 1.0,
                "golden": g_m[d],
                "family": fam_d,
                "band": step_band(g_m[d], fam_d),
                "lattice": fig_lat,
                "routes": {
                    "direct": dr_m[d], "rigorous": rg_m[d],
                    "generous": gn_m[d], "calibrated": cl_m[d],
                    "hedge": hg_m[d], "cutoff": ct_m[d],
                },
            })

    members = {}
    for d in DISTRICTS:
        members[d] = {
            "lines": list(LINES),
            "truth": truth_tot[d],
            "golden": gold_tot[d],
            "family": [f[d] for f in aligned_fam],
            "routes": {"direct": direct_tot[d], "rigorous": rigorous_tot[d]},
        }

    steps = {
        "R1": {"title": "2028 power transformer thermal-overload outage MWh (E1)", "stumps": ["S1"], "share": 17.5},
        "R2": {"title": "2028 110 kV overhead conductor thermal-sag outage MWh (E2)", "stumps": ["S2"], "share": 17.5},
        "R3": {"title": "2028 MV circuit-breaker switching-failure outage MWh (E3)", "stumps": ["S3"], "share": 17.5},
        "R4": {"title": "2028 underground cable-joint insulation failure MWh (E4)", "stumps": ["S4"], "share": 17.5},
    }

    stumps = {
        "S1": {
            "opens": "Oulu",
            "axis": "what",
            "steps_left": 4,
            "said_out_loud": "Engineer postmortem reviews are anchored to pre-populated SCADA provisional MWh and legacy oil-relay substations carry non-zero prior shift relative to fiber-optic pilot substations.",
            "precedents": ["L143"],
            "sides": {"over": tot(r1["over"], g2, g3, g4)},
            "one_fact_shortcut": {
                "members": tot(r1["one_fact"], g2, g3, g4),
                "figures": {f"E1_{d}": r1["one_fact"][d] for d in DISTRICTS},
            },
        },
        "S2": {
            "opens": "Vaasa",
            "axis": "against",
            "steps_left": 4,
            "said_out_loud": "Overhead spans split evenly between export and counter-flow import regimes governed by sending-busbar phase-angle anomaly relative to nominal tap reference, reversing the sign of thermal-sag load shifts.",
            "precedents": ["L130", "L136"],
            "sides": {"over": tot(g1, r2["over"], g3, g4)},
            "one_fact_shortcut": {
                "members": tot(g1, r2["one_fact"], g3, g4),
                "figures": {f"E2_{d}": r2["one_fact"][d] for d in DISTRICTS},
            },
        },
        "S3": {
            "opens": "Kajaani",
            "axis": "when",
            "steps_left": 4,
            "said_out_loud": "Year-end breaker depot wear snapshots exclude unposted post-service contact-dress fault kA and spring-recharge switching cycles accrued since each breaker's own last field service dates.",
            "precedents": ["L140"],
            "sides": {"over": tot(g1, g2, r3["over"], g4)},
            "one_fact_shortcut": {
                "members": tot(g1, g2, r3["one_fact"], g4),
                "figures": {f"E3_{d}": r3["one_fact"][d] for d in DISTRICTS},
            },
        },
        "S4": {
            "opens": "Rovaniemi",
            "axis": "unit",
            "steps_left": 4,
            "said_out_loud": "2026 rapid field partial-discharge inspection grades carry diverging district-specific symmetric misclassification error relative to clean 2022-2025 cohorts, requiring 4-state quarterly HMM deconvolution.",
            "precedents": ["L141"],
            "sides": {"over": tot(g1, g2, g3, r4["over"])},
            "one_fact_shortcut": {
                "members": tot(g1, g2, g3, r4["one_fact"]),
                "figures": {f"E4_{d}": r4["one_fact"][d] for d in DISTRICTS},
            },
        },
    }

    run_routes = {
        "generous": gen_tot,
        "calibrated": cal_tot,
        "hedge": hdg_tot,
        "cutoff": cut_tot,
        **cutoff_family,
    }

    spec = {
        "name": f"task22 architecture 10: Pohjanmaa Alueverkko Oy 2028 substation overhaul schedule (seed {seed})",
        "task": "task22",
        "call": "lines",
        "profile": "each",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "steps": steps,
        "figures": figures,
        "run_routes": run_routes,
        "falsification": {
            "observes_target": False,
            "truth": 0.0,
            "golden": fal_gold,
            "rivals": {
                "direct": fal_direct,
                "rigorous": fal_rigorous,
                "one_fact": fal_onefact,
            },
        },
    }

    gcall = tuple(corelib._band(gold_tot[d], LINES) for d in DISTRICTS)
    cart_flips = 0
    min_cart_margin = 1e9
    for d in DISTRICTS:
        lo_tot = min(v[d] for v in v1_list) + min(v[d] for v in v2_list) + min(v[d] for v in v3_list) + min(v[d] for v in v4_list)
        hi_tot = max(v[d] for v in v1_list) + max(v[d] for v in v2_list) + max(v[d] for v in v3_list) + max(v[d] for v in v4_list)
        c_g = corelib._band(gold_tot[d], LINES)
        if corelib._band(lo_tot, LINES) != c_g or corelib._band(hi_tot, LINES) != c_g:
            cart_flips += 1
        for val in (lo_tot, hi_tot):
            for ln in LINES:
                min_cart_margin = min(min_cart_margin, abs(val - ln))

    forcing_flips = 0
    for st_g, st_h in [(g1, h1), (g2, h2), (g3, h3), (g4, h4)]:
        for mult in (0.80, 1.20):
            pert = {d: gold_tot[d] + (mult - 1.0) * (st_g[d] - st_h[d]) for d in DISTRICTS}
            if tuple(corelib._band(pert[d], LINES) for d in DISTRICTS) != gcall:
                forcing_flips += 1

    diag = {
        "r1": r1, "r2": r2, "r3": r3, "r4": r4,
        "truth_tot": truth_tot, "gold_tot": gold_tot,
        "gcall": gcall, "cart_flips": cart_flips,
        "min_cart_margin": min_cart_margin, "forcing_flips": forcing_flips,
        "s1_pilot_inv_alone": s1_pilot_inv_alone,
    }
    return spec, diag


def main():
    args = sys.argv[1:]
    if "--multiseed" in args:
        all_ok = True
        for sd in range(SEED, SEED + 5):
            spec, diag = build_spec(sd)
            rows, level = corelib.check(spec)
            fails = [r for r in rows if r[1] == "FAIL"]
            ok = (level == 5 and not fails and diag["cart_flips"] == 0 and diag["forcing_flips"] == 0)
            all_ok = all_ok and ok
            print(
                f"seed {sd}: level={level} fails={len(fails)} cart_flips={diag['cart_flips']} "
                f"min_cart_margin={diag['min_cart_margin']:.2f} forcing_flips={diag['forcing_flips']} "
                f"call={diag['gcall']}"
            )
            for f in fails:
                print("   FAIL:", f)
        sys.exit(0 if all_ok else 1)

    spec, diag = build_spec(SEED)
    print("\n=== STEP COMPONENTS (GOLDEN vs HURRIED vs PILOT_INV_OLS / ONE_FACT) ===")
    print(f"{'District':10s} | {'E1 g/h/pio':20s} | {'E2 g/h/1f':20s} | {'E3 g/h/1f':20s} | {'E4 g/h/1f':20s} | {'Tot':7s} | Call")
    names_c = {0: "Defer29", 1: "Autumn28", 2: "Spring28"}
    for d in DISTRICTS:
        r1, r2, r3, r4 = diag["r1"], diag["r2"], diag["r3"], diag["r4"]
        c = corelib._band(diag["gold_tot"][d], LINES)
        print(
            f"{d:10s} | {r1['golden'][d]:5.1f}/{r1['raw'][d]:5.1f}/{r1['pilot_inv_ols'][d]:5.1f}   "
            f"| {r2['golden'][d]:5.1f}/{r2['raw'][d]:5.1f}/{r2['one_fact'][d]:5.1f}   "
            f"| {r3['golden'][d]:5.1f}/{r3['raw'][d]:5.1f}/{r3['one_fact'][d]:5.1f}   "
            f"| {r4['golden'][d]:5.1f}/{r4['raw'][d]:5.1f}/{r4['one_fact'][d]:5.1f}   "
            f"| {diag['gold_tot'][d]:6.1f} | {names_c[c]}"
        )
    print(f"\nCartesian (38,416 combos) flips: {diag['cart_flips']}, min_margin: {diag['min_cart_margin']:.2f} MWh/yr")
    print(f"Forcing (+/-20% across 4 streams, 8 checks) flips: {diag['forcing_flips']}")
    print(f"F1 (2026 legacy forward spread): {diag['r1']['f1']}")
    print(f"F2 (2026 signed alignment contrast): {diag['r2']['f2']}")
    print(f"F3 (2025 phase-quartile contrast): {diag['r3']['f3']}")
    print(f"F4 (2026 lag-2 reversal rate): {diag['r4']['f4']}")
    print(f"S1 pilot_inv_ols ALONE totals: { {d: round(v,1) for d, v in diag['s1_pilot_inv_alone'].items()} }")
    print("")
    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
