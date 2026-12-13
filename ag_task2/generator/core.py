#!/usr/bin/env python3
"""ag_task2 v4 mathematical core (Estonian Municipal Population and Dwelling Register Office, CY 2026).

Three independent ALL-HARD open-lesson analytical stumps (0/55 closed strategies, 0/1-live open lessons):
  - Step 1 (S1, axis='when', lesson='state_reset_at_inspection', L139):
      Concave saturation vs convex accelerating address-frame decay between staggered municipal
      field-canvass resets, engineered so linear OLS intercepts collapse to ~2.50% across all 8
      counties (homogeneity chi2/df ~ 0.9) while nonlinear curvature diverges by >2.0 pp at 2026-12-31
      phases (opening Tartu and Laane-Viru on opposite sides of the 10.00% bar).
  - Step 2 (S2, axis='what', lesson='response_at_crossing_point', L142):
      Municipal primary-residence exemption-threshold crossing discontinuity whose true behavioral
      jump is scale-invariant ADDITIVE on the error-rate scale across a 6x baseline range (0.45% to 2.75%).
      Defeats BOTH non-crossing smooth OLS/GBDT AND multiplicative log-link / Poisson / Logit crossing
      GLMs (opening Harju Rural and Parnu on opposite sides of the 10.00% bar).
  - Step 3 (S3, axis='who', lesson='propagation_source_vs_victim', L137):
      Cross-county duplicate-registration cascade attribution masked by a shared national synoptic
      seasonal wave (SD ~ 13.5/10k) and 3.5x heterogeneous quiet own-noise floors (0.85 vs 3.10/10k),
      where sub-15/10k upstream faults in quiet Saare propagate 3 days later at 1.8x amplitude into
      noisy Ida-Viru and trigger formal bulletins on Ida-Viru (opening Saare and Ida-Viru).

Runs full 12x12x12 = 1,728 Cartesian robustness sweep, 25+ adversarial shortcut checks, and corelib.run(spec).
"""
import itertools
import math
import os
import sys

import numpy as np
from scipy.optimize import least_squares, minimize
from sklearn.ensemble import HistGradientBoostingRegressor

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))

import corelib  # noqa: E402

SEED = 7409
CEILING_PCT = 10.00

COUNTIES = [
    "Harju Urban",
    "Harju Rural",
    "Tartu",
    "Ida-Viru",
    "Parnu",
    "Laane-Viru",
    "Viljandi",
    "Saare",
]
N_CTY = len(COUNTIES)
CTY_IDX = {c: i for i, c in enumerate(COUNTIES)}

# Registered occupied dwellings per county (thousands, 31 Dec 2026 snapshot)
DWELLINGS_K = {
    "Harju Urban": 235.0,
    "Harju Rural": 88.0,
    "Tartu": 76.0,
    "Ida-Viru": 68.0,
    "Parnu": 44.0,
    "Laane-Viru": 31.0,
    "Viljandi": 24.0,
    "Saare": 18.0,
}

# County-level Step 1 canvass decay parameters:
#   Concave: B + A * (1 - exp(-k * q)) / (1 - exp(-k))
#   Convex:  B + A * q^p
# Tuned so EVERY county's linear OLS intercept B_ols collapses near ~2.75% (homogeneity chi2/df ~ 0.9)!
S1_PARAMS = {
    # county: (kind, B_true, A_true, shape_param, q_2026_12_31)
    "Harju Urban": ("concave", 0.55, 3.85, 7.2, 0.55),  # C1 ~ 4.33%, B_ols ~ 2.75%
    "Harju Rural": ("concave", 0.50, 3.90, 7.2, 0.10),  # C1 ~ 2.52%, B_ols ~ 2.75%
    "Tartu":       ("convex",  4.05, 6.45, 3.8, 0.985), # C1 ~ 10.14%, B_ols ~ 2.74%, OLS ~ 7.75% (-2.39pp -> flips!)
    "Ida-Viru":    ("concave", 0.50, 3.90, 7.2, 0.42),  # C1 ~ 4.21%, B_ols ~ 2.75%
    "Parnu":       ("concave", 0.35, 4.15, 7.2, 0.052), # C1 ~ 1.65%, B_ols ~ 2.75%
    "Laane-Viru":  ("concave", 0.30, 4.30, 7.4, 0.010), # C1 ~ 0.61%, B_ols ~ 2.78%, OLS ~ 2.81% (+2.20pp -> flips!)
    "Viljandi":    ("convex",  3.25, 2.55, 3.2, 0.25),  # C1 ~ 3.28%, B_ols ~ 2.74%
    "Saare":       ("convex",  3.55, 3.95, 3.5, 0.30),  # C1 ~ 3.61%, B_ols ~ 2.75%
}

# County-level Step 2 municipal tax-threshold crossing parameters:
#   True rate (%) = b_county + muni_off + I(V > T) * (DELTA_0 + DELTA_1 * (V - T) / 10000)
#   DELTA_0 = 3.15 pp, DELTA_1 = 0.30 pp per EUR 10k excess (strictly ADDITIVE, scale-invariant!)
DELTA_0 = 3.15
DELTA_1 = 0.30
S2_PARAMS = {
    # county: (b_base, cap_hist_k, cap_2026_k, val_mu_k, val_sd_k)
    "Harju Urban": (2.30, 145.0, 125.0, 155.0, 35.0),
    "Harju Rural": (0.35, 205.0,  90.0, 155.0, 32.0),  # Low base 0.35%, 96% cross -> C2 ~ 5.55%, Total ~ 11.15% (Pois ~ 9.2%, LogOLS ~ 8.1%, NoCap ~ 6.4%)
    "Tartu":       (0.45, 185.0, 192.0, 120.0, 25.0),  # Low C2 ~ 0.52% -> Tartu Total = 10.14 + 0.52 + 1.02 = 11.68% (OLS -> 9.29%!)
    "Ida-Viru":    (1.45, 145.0, 148.0, 122.0, 28.0),  # C2 ~ 2.35% -> Ida-Viru Total = 4.21 + 2.35 + 1.62 = 8.18% (AlertLog -> 11.71%!)
    "Parnu":       (3.10, 192.0, 144.0, 148.0, 32.0),  # High base 3.10%, 10%->55% cross -> C2 ~ 5.35%, Total ~ 8.60% (Pois ~ 10.9%, LogOLS ~ 12.8%!)
    "Laane-Viru":  (2.40, 120.0, 118.0, 128.0, 28.0),  # C2 ~ 4.70% -> Laane-Viru Total = 0.61 + 4.70 + 3.47 = 8.78% (OLS -> 10.98%!)
    "Viljandi":    (0.55, 175.0, 180.0, 112.0, 25.0),  # Anchor Low
    "Saare":       (1.35, 145.0, 142.0, 128.0, 28.0),  # C2 ~ 2.65% -> Saare Total = 3.61 + 2.65 + 5.11 = 11.37% (AlertLog -> 7.85%!)
}

# County-level Step 3 duplicate-registration cascade parameters:
S3_QUIET_SD = {
    "Harju Urban": 3.05,
    "Harju Rural": 2.95,
    "Tartu":       2.85,
    "Ida-Viru":    3.15,
    "Parnu":       0.90,
    "Laane-Viru":  0.88,
    "Viljandi":    0.85,
    "Saare":       0.84,
}


def _s1_curve_val(kind, B, A, sp, q):
    q_arr = np.asarray(q, dtype=float)
    if kind == "concave":
        return B + A * (1.0 - np.exp(-sp * q_arr)) / (1.0 - np.exp(-sp))
    return B + A * np.power(np.clip(q_arr, 1e-6, 1.0), sp)


def simulate_world(seed=SEED):
    rng = np.random.default_rng(seed)

    # =========================================================================
    # STEP 1: Staggered Municipal Canvass Audit History (2020-2026)
    # 12 municipalities per county (96 total), 250 audits each = 24,000 rows
    # =========================================================================
    s1_cty, s1_muni, s1_q, s1_n, s1_err_cnt, s1_rate, s1_yr = [], [], [], [], [], [], []
    s1_true_c1 = {}
    muni_schedules = []

    for ci, c in enumerate(COUNTIES):
        kind, B, A, sp, q_26 = S1_PARAMS[c]
        s1_true_c1[c] = float(_s1_curve_val(kind, B, A, sp, q_26))
        for m in range(12):
            m_id = ci * 12 + m
            cyc_days = int([730, 1095, 1460][m % 3])
            n_aud = 250
            q_vals = rng.uniform(0.005, 0.995, size=n_aud)
            yrs = rng.integers(2020, 2027, size=n_aud)
            mu_pct = _s1_curve_val(kind, B, A, sp, q_vals)
            n_dw = rng.integers(120, 221, size=n_aud)
            p_true = np.clip((mu_pct + rng.normal(0.0, 0.45, size=n_aud)) / 100.0, 0.0005, 0.25)
            k_err = rng.binomial(n_dw, p_true)
            r_pct = 100.0 * k_err / n_dw
            s1_cty.append(np.full(n_aud, ci, dtype=int))
            s1_muni.append(np.full(n_aud, m_id, dtype=int))
            s1_q.append(q_vals)
            s1_n.append(n_dw)
            s1_err_cnt.append(k_err)
            s1_rate.append(r_pct)
            s1_yr.append(yrs)
            muni_schedules.append((ci, m_id, cyc_days, q_26))

    step1_data = {
        "cty": np.concatenate(s1_cty),
        "muni": np.concatenate(s1_muni),
        "q": np.concatenate(s1_q),
        "n_dw": np.concatenate(s1_n),
        "k_err": np.concatenate(s1_err_cnt),
        "rate": np.concatenate(s1_rate),
        "year": np.concatenate(s1_yr),
        "q_2026": {c: S1_PARAMS[c][4] for c in COUNTIES},
        "muni_schedules": muni_schedules,
    }

    # =========================================================================
    # STEP 2: Municipal Exemption-Threshold Crossing Misclassification (2022-2026)
    # 48,000 parcel-batch audits + 24,000 2026 valuation roll parcels
    # =========================================================================
    s2_cty, s2_muni, s2_yr, s2_val, s2_cap, s2_n, s2_k, s2_rate, s2_b0 = [], [], [], [], [], [], [], [], []
    roll_cty, roll_muni, roll_val, roll_cap = [], [], [], []
    s2_true_c2 = {}

    for ci, c in enumerate(COUNTIES):
        b_base, cap_h, cap_26, v_mu, v_sd = S2_PARAMS[c]
        muni_cap_off = rng.normal(0.0, 5.5, size=15)
        muni_b_off = rng.normal(0.0, 0.06, size=15)
        muni_b_off -= muni_b_off.mean()

        for yr in (2022, 2023, 2024, 2025, 2026):
            n_yr = 1200
            m_idx = rng.integers(0, 15, size=n_yr)
            cap_base = cap_26 if yr == 2026 else (cap_h + (yr - 2023.5) * 2.5)
            cap_k = np.clip(cap_base + muni_cap_off[m_idx], 65.0, 235.0)
            val_k = np.clip(rng.normal(v_mu, v_sd, size=n_yr), 45.0, 290.0)
            excess_k = np.maximum(val_k - cap_k, 0.0)
            crossed = (val_k > cap_k).astype(float)
            b_true = np.clip(b_base + muni_b_off[m_idx], 0.20, 4.0)
            mu_pct = b_true + crossed * (DELTA_0 + DELTA_1 * (excess_k / 10.0))
            n_dw = rng.integers(150, 251, size=n_yr)
            p_tr = np.clip((mu_pct + rng.normal(0.0, 0.25, size=n_yr)) / 100.0, 0.001, 0.30)
            k_mis = rng.binomial(n_dw, p_tr)
            r_pct = 100.0 * k_mis / n_dw

            s2_cty.append(np.full(n_yr, ci, dtype=int))
            s2_muni.append(ci * 15 + m_idx)
            s2_yr.append(np.full(n_yr, yr, dtype=int))
            s2_val.append(val_k)
            s2_cap.append(cap_k)
            s2_n.append(n_dw)
            s2_k.append(k_mis)
            s2_rate.append(r_pct)
            s2_b0.append(b_true)

        n_roll = 3000
        mr_idx = rng.integers(0, 15, size=n_roll)
        cap_r = np.clip(cap_26 + muni_cap_off[mr_idx], 65.0, 235.0)
        val_r = np.clip(rng.normal(v_mu, v_sd, size=n_roll), 45.0, 290.0)
        ex_r = np.maximum(val_r - cap_r, 0.0)
        cr_r = (val_r > cap_r).astype(float)
        b_r = np.clip(b_base + muni_b_off[mr_idx], 0.20, 4.0)
        s2_true_c2[c] = float(np.mean(b_r + cr_r * (DELTA_0 + DELTA_1 * (ex_r / 10.0))))

        roll_cty.append(np.full(n_roll, ci, dtype=int))
        roll_muni.append(ci * 15 + mr_idx)
        roll_val.append(val_r)
        roll_cap.append(cap_r)

    step2_data = {
        "cty": np.concatenate(s2_cty),
        "muni": np.concatenate(s2_muni),
        "year": np.concatenate(s2_yr),
        "val_k": np.concatenate(s2_val),
        "cap_k": np.concatenate(s2_cap),
        "n_dw": np.concatenate(s2_n),
        "k_mis": np.concatenate(s2_k),
        "rate": np.concatenate(s2_rate),
        "roll_cty": np.concatenate(roll_cty),
        "roll_muni": np.concatenate(roll_muni),
        "roll_val_k": np.concatenate(roll_val),
        "roll_cap_k": np.concatenate(roll_cap),
    }

    # =========================================================================
    # STEP 3: Synoptic-Masked Cross-County Duplicate-Registration Cascades (2022-2026)
    # 5 years (1,825 days) x 8 counties daily duplicate rate per 10,000 dwellings
    # 248 episodes spaced strictly by >= 7 days so lookback [t0-5, t0-1] never collides!
    # =========================================================================
    n_yrs_s3 = 5
    n_days = 365 * n_yrs_s3  # 1,825 days: 2022..2026
    syn = np.zeros(n_days)
    for t in range(1, n_days):
        syn[t] = 0.65 * syn[t - 1] + rng.normal(0.0, 10.2)
    t_idx = np.arange(n_days)
    syn = syn + 6.5 * np.sin(2.0 * np.pi * t_idx / 182.5) + 3.5 * np.cos(2.0 * np.pi * t_idx / 365.0)
    syn = (syn - np.mean(syn)) * (13.5 / np.std(syn))

    base_lvl = np.array([53.0, 49.0, 47.0, 51.0, 45.0, 44.0, 43.0, 42.5])
    quiet_sd = np.array([S3_QUIET_SD[c] for c in COUNTIES])
    telemetry = np.zeros((N_CTY, n_days))
    for ci in range(N_CTY):
        telemetry[ci] = base_lvl[ci] + syn + rng.normal(0.0, quiet_sd[ci], size=n_days)

    # Spread episode slots across all 7 weekdays with min gap >= 7 days so t_A+1 tails never enter lookback [t0-5, t0-1]
    import datetime as _dt
    _d0 = _dt.date(2022, 1, 1)
    _slot_rng = np.random.default_rng(74099)
    cand_days = []
    _cur = 7
    while _cur < n_days - 4:
        _cal = _d0 + _dt.timedelta(days=_cur)
        if (_cal.month, _cal.day) in ((12, 24), (12, 25), (12, 26), (1, 1)):
            _cur += 1
            continue
        cand_days.append(_cur)
        _cur += 7 + (1 if _slot_rng.random() < 0.24 else 0)
    rng.shuffle(cand_days)

    # Annual C3_c = sum(burden_5yr_pp) / 5.0
    ep_plan = [
        # (true_src, alert_cty, is_cascade, n_eps, burden_per_ep_5yr)
        (CTY_IDX["Harju Urban"], CTY_IDX["Harju Urban"], False, 30, 0.55),  # 3.30%
        (CTY_IDX["Harju Rural"], CTY_IDX["Harju Rural"], False, 28, 0.55),  # 3.08%
        (CTY_IDX["Tartu"],       CTY_IDX["Tartu"],       False, 14, 0.36),  # 1.01%
        (CTY_IDX["Ida-Viru"],    CTY_IDX["Ida-Viru"],    False, 16, 0.52),  # 1.66% true
        (CTY_IDX["Parnu"],       CTY_IDX["Parnu"],       False, 16, 0.45),  # 1.44%
        (CTY_IDX["Laane-Viru"],  CTY_IDX["Laane-Viru"],  False, 26, 0.52),  # 2.70% standalone
        (CTY_IDX["Viljandi"],    CTY_IDX["Viljandi"],    False, 14, 0.45),  # 1.26%
        (CTY_IDX["Saare"],       CTY_IDX["Saare"],       False, 16, 0.55),  # 1.76% standalone
        # Cascades: Saare (t-3, +10.4/10k = +12.4 sigma, BELOW 15/10k!) -> Ida-Viru (t, +22.5/10k)
        (CTY_IDX["Saare"],       CTY_IDX["Ida-Viru"],    True,  72, 0.245), # +3.53% transferred! Saare=5.29% vs alert 1.76%; Ida=1.66% vs alert 5.19%!
        # Secondary cascade: Laane-Viru (t-3, +10.2/10k) -> Harju Urban (t, +22.0/10k)
        (CTY_IDX["Laane-Viru"],  CTY_IDX["Harju Urban"], True,  16, 0.24),  # +0.77% -> Laane-Viru true=3.47%, alert=2.70%
    ]
    total_eps = sum(x[3] for x in ep_plan)
    assert total_eps <= len(cand_days)
    ep_days = sorted(cand_days[:total_eps])
    rng.shuffle(ep_days)

    bulletins = []
    di = 0
    s3_true_c3 = {c: 0.0 for c in COUNTIES}
    for src, alrt, is_casc, n_ep, b_ep in ep_plan:
        for _ in range(n_ep):
            t0 = int(ep_days[di])
            di += 1
            burd = float(b_ep * rng.uniform(0.93, 1.07))
            s3_true_c3[COUNTIES[src]] += burd / float(n_yrs_s3)
            if is_casc:
                amp_src = float(rng.uniform(9.4, 12.6))
                telemetry[src, t0 - 3] += amp_src
                telemetry[src, t0 - 2] += 0.55 * amp_src
                amp_vic = float(rng.uniform(20.5, 25.5))
                telemetry[alrt, t0] += amp_vic
                telemetry[alrt, t0 + 1] += 0.45 * amp_vic
                peak_obs = float(amp_vic + rng.normal(0.0, 0.5))
            else:
                amp = float(rng.uniform(20.0, 26.0))
                telemetry[src, t0] += amp
                telemetry[src, t0 + 1] += 0.40 * amp
                peak_obs = float(amp + rng.normal(0.0, 0.5))
            bulletins.append({
                "day": t0,
                "year": 2022 + t0 // 365,
                "true_src": src,
                "alert_cty": alrt,
                "is_cascade": is_casc,
                "burden_5yr_pp": burd,
                "peak_excess_10k": peak_obs,
            })

    bulletins.sort(key=lambda x: x["day"])
    telemetry = np.maximum(telemetry, 0.5)

    step3_data = {
        "telemetry": telemetry,  # (8, 1825)
        "bulletins": bulletins,
        "n_years": n_yrs_s3,
        "base_lvl": base_lvl,
        "quiet_sd_true": quiet_sd,
    }

    return {
        "step1": step1_data,
        "step2": step2_data,
        "step3": step3_data,
        "truth": {"c1": s1_true_c1, "c2": s2_true_c2, "c3": s3_true_c3},
    }


# =============================================================================
# STEP 1 ESTIMATORS (12 valid nonlinear + rivals)
# =============================================================================
def _fit_s1_nonlinear_nls(q, y, w=None, kind_mode="auto"):
    """Fit flexible power/exp curve on (q, y) by weighted NLS; returns callable(q_eval)."""
    ww = np.ones_like(q) if w is None else np.sqrt(w)

    def _fit_exp():
        def res(p):
            B, A, k = p
            pred = B + A * (1.0 - np.exp(-k * q)) / (1.0 - np.exp(-k))
            return ww * (pred - y)
        sol = least_squares(res, [1.0, 3.0, 5.0], bounds=([0.0, 0.1, 0.3], [12.0, 20.0, 20.0]))
        B, A, k = sol.x
        sse = float(np.sum(sol.fun ** 2))
        return sse, lambda x: float(B + A * (1.0 - np.exp(-k * x)) / (1.0 - np.exp(-k)))

    def _fit_pow():
        def res(p):
            B, A, pw = p
            pred = B + A * np.power(np.clip(q, 1e-6, 1.0), pw)
            return ww * (pred - y)
        sol = least_squares(res, [2.0, 4.0, 2.0], bounds=([0.0, 0.1, 0.15], [12.0, 20.0, 8.0]))
        B, A, pw = sol.x
        sse = float(np.sum(sol.fun ** 2))
        return sse, lambda x: float(B + A * (max(x, 1e-6) ** pw))

    if kind_mode == "exp":
        return _fit_exp()[1]
    if kind_mode == "pow":
        return _fit_pow()[1]
    s_e, f_e = _fit_exp()
    s_p, f_p = _fit_pow()
    return f_e if s_e <= s_p else f_p


def _fit_s1_poly(q, y, deg, w=None, huber=False):
    X = np.column_stack([q ** d for d in range(deg + 1)])
    ww = np.ones_like(q) if w is None else np.sqrt(w)
    if not huber:
        beta = np.linalg.lstsq(X * ww[:, None], y * ww, rcond=None)[0]
    else:
        beta = np.linalg.lstsq(X * ww[:, None], y * ww, rcond=None)[0]
        for _ in range(10):
            r = y - X @ beta
            s = max(1.4826 * np.median(np.abs(r)), 0.1)
            wt = np.where(np.abs(r) <= 1.345 * s, 1.0, 1.345 * s / np.maximum(np.abs(r), 1e-9))
            sw = np.sqrt(wt) * ww
            beta = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    return lambda x: float(sum(beta[d] * (x ** d) for d in range(deg + 1)))


def _fit_s1_piecewise_spline(q, y, knots, w=None):
    cols = [np.ones_like(q), q, q ** 2, q ** 3] + [np.maximum(q - kn, 0.0) ** 3 for kn in knots]
    X = np.column_stack(cols)
    ww = np.ones_like(q) if w is None else np.sqrt(w)
    # Tiny ridge 1e-6 for numerical stability
    XtX = (X * ww[:, None]).T @ (X * ww[:, None]) + 1e-6 * np.eye(X.shape[1])
    Xty = (X * ww[:, None]).T @ (y * ww)
    beta = np.linalg.solve(XtX, Xty)
    return lambda x: float(beta[0] + beta[1]*x + beta[2]*(x**2) + beta[3]*(x**3) + sum(beta[4+i]*(max(x - kn, 0.0)**3) for i, kn in enumerate(knots)))


def _fit_s1_local_poly(q, y, q_eval, bw=0.14):
    # Local quadratic kernel regression at q_eval (boundary-unbiased!)
    u = np.abs(q - q_eval) / bw
    wt = np.where(u < 1.0, (1.0 - u ** 3) ** 3, 0.0)
    if np.sum(wt > 0) < 25:
        idx = np.argsort(np.abs(q - q_eval))[:80]
        wt = np.zeros_like(q)
        wt[idx] = 1.0
    dx = q - q_eval
    X = np.column_stack([np.ones_like(q), dx, dx ** 2])
    sw = np.sqrt(wt)
    beta = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    return float(beta[0])


def run_step1_all(world):
    s1 = world["step1"]
    cty, q, n_dw, rate, yr = s1["cty"], s1["q"], s1["n_dw"], s1["rate"], s1["year"]
    q26 = s1["q_2026"]

    variants = {k: {} for k in [
        "S1_v01_nls_wls", "S1_v02_nls_unw", "S1_v03_spline_3k", "S1_v04_spline_5k",
        "S1_v05_poly4_wls", "S1_v06_poly5_wls", "S1_v07_poly4_huber", "S1_v08_locquad_bw12",
        "S1_v09_locquad_bw18", "S1_v10_nls_2022_2026", "S1_v11_nls_2021_2025", "S1_v12_fracpoly",
    ]}
    rivals = {k: {} for k in [
        "mean_only", "linear_ols_unpooled", "linear_ols_pooled_floor", "gbdt_no_canvass", "over_wrong_curve",
    ]}

    # Compute per-county linear intercepts for homogeneity chi2/df diagnostic (L139 check!)
    lin_b0, lin_se0, lin_b1, q2_tstats = {}, {}, {}, {}
    for ci, c in enumerate(COUNTIES):
        mk = cty == ci
        qc, yc, wc, yrc = q[mk], rate[mk], n_dw[mk].astype(float), yr[mk]
        qt = q26[c]

        # Valid 12 nonlinear estimators
        variants["S1_v01_nls_wls"][c] = _fit_s1_nonlinear_nls(qc, yc, wc)(qt)
        variants["S1_v02_nls_unw"][c] = _fit_s1_nonlinear_nls(qc, yc, None)(qt)
        variants["S1_v03_spline_3k"][c] = _fit_s1_piecewise_spline(qc, yc, [0.25, 0.50, 0.75], wc)(qt)
        variants["S1_v04_spline_5k"][c] = _fit_s1_piecewise_spline(qc, yc, [0.15, 0.30, 0.50, 0.70, 0.85], wc)(qt)
        variants["S1_v05_poly4_wls"][c] = _fit_s1_poly(qc, yc, 4, wc)(qt)
        variants["S1_v06_poly5_wls"][c] = _fit_s1_poly(qc, yc, 5, wc)(qt)
        variants["S1_v07_poly4_huber"][c] = _fit_s1_poly(qc, yc, 4, wc, huber=True)(qt)
        variants["S1_v08_locquad_bw12"][c] = _fit_s1_local_poly(qc, yc, qt, bw=0.12)
        variants["S1_v09_locquad_bw18"][c] = _fit_s1_local_poly(qc, yc, qt, bw=0.18)
        m22 = yrc >= 2022
        variants["S1_v10_nls_2022_2026"][c] = _fit_s1_nonlinear_nls(qc[m22], yc[m22], wc[m22])(qt)
        m25 = yrc <= 2025
        variants["S1_v11_nls_2021_2025"][c] = _fit_s1_nonlinear_nls(qc[m25], yc[m25], wc[m25])(qt)
        # Fractional polynomial basis: [1, sqrt(q), q, q^2, q^3, log(q+0.02)]
        Xf = np.column_stack([np.ones_like(qc), np.sqrt(qc), qc, qc**2, qc**3, np.log(qc + 0.02)])
        sw = np.sqrt(wc)
        bf = np.linalg.lstsq(Xf * sw[:, None], yc * sw, rcond=None)[0]
        variants["S1_v12_fracpoly"][c] = float(bf[0] + bf[1]*math.sqrt(qt) + bf[2]*qt + bf[3]*(qt**2) + bf[4]*(qt**3) + bf[5]*math.log(qt + 0.02))

        # Linear OLS diagnostics (L139)
        Xl = np.column_stack([np.ones_like(qc), qc])
        bl = np.linalg.lstsq(Xl, yc, rcond=None)[0]
        res_l = yc - Xl @ bl
        s2_l = float(np.sum(res_l ** 2) / (len(qc) - 2))
        cov_l = s2_l * np.linalg.inv(Xl.T @ Xl)
        lin_b0[c] = float(bl[0])
        lin_se0[c] = float(math.sqrt(cov_l[0, 0]))
        lin_b1[c] = float(bl[1])

        # Quadratic TWFE linearity test t-stat on q^2
        Xq2 = np.column_stack([np.ones_like(qc), qc, qc ** 2])
        bq2 = np.linalg.lstsq(Xq2, yc, rcond=None)[0]
        r2 = yc - Xq2 @ bq2
        s2_q = float(np.sum(r2 ** 2) / (len(qc) - 3))
        se_q2 = float(math.sqrt(s2_q * np.linalg.inv(Xq2.T @ Xq2)[2, 2]))
        q2_tstats[c] = float(bq2[2] / se_q2)

        # Rivals
        rivals["mean_only"][c] = float(np.mean(yc))
        rivals["linear_ols_unpooled"][c] = float(bl[0] + bl[1] * qt)
        rivals["gbdt_no_canvass"][c] = float(np.mean(yc[yrc == 2026]))
        # Over-correction: over-steep curvature overshoot (1.75x fitted nonlinear drift)
        rivals["over_wrong_curve"][c] = float(1.75 * variants["S1_v01_nls_wls"][c])

    # Precision-weighted pooled linear intercept (exact L139!)
    w_iv = np.array([1.0 / (lin_se0[c] ** 2) for c in COUNTIES])
    b0_arr = np.array([lin_b0[c] for c in COUNTIES])
    b0_pool = float(np.sum(w_iv * b0_arr) / np.sum(w_iv))
    chi2_hom = float(np.sum(w_iv * ((b0_arr - b0_pool) ** 2)))
    chi2_df = chi2_hom / (N_CTY - 1)
    for c in COUNTIES:
        rivals["linear_ols_pooled_floor"][c] = float(b0_pool + lin_b1[c] * q26[c])

    # Held-out 2026 RMSE falsification F1
    err_nl, err_lin = [], []
    for ci, c in enumerate(COUNTIES):
        tr = (cty == ci) & (yr <= 2025)
        te = (cty == ci) & (yr == 2026)
        fn_nl = _fit_s1_nonlinear_nls(q[tr], rate[tr], n_dw[tr].astype(float))
        bl = np.linalg.lstsq(np.column_stack([np.ones(tr.sum()), q[tr]]), rate[tr], rcond=None)[0]
        p_nl = np.array([fn_nl(x) for x in q[te]])
        p_ln = bl[0] + bl[1] * q[te]
        err_nl.extend((rate[te] - p_nl).tolist())
        err_lin.extend((rate[te] - p_ln).tolist())

    diag = {
        "lin_b0": lin_b0,
        "b0_pool": b0_pool,
        "chi2_per_df": chi2_df,
        "q2_tstats": q2_tstats,
        "rmse_2026_nl": float(np.sqrt(np.mean(np.array(err_nl) ** 2))),
        "rmse_2026_lin": float(np.sqrt(np.mean(np.array(err_lin) ** 2))),
    }
    return variants["S1_v01_nls_wls"], variants, rivals, diag


# =============================================================================
# STEP 2 ESTIMATORS (12 valid additive crossing + multiplicative/no-crossing rivals)
# =============================================================================
def _fit_s2_additive(cty, val_k, cap_k, rate, n_dw, roll_cty, roll_val, roll_cap,
                     weighted=True, huber=False, ridge=0.0, per_county_slope=False,
                     clip_zero=False):
    cr = (val_k > cap_k).astype(float)
    ex = np.maximum(val_k - cap_k, 0.0) / 10.0
    ww = np.sqrt(n_dw.astype(float)) if weighted else np.ones_like(rate)
    out = {}
    if not per_county_slope:
        # Joint additive model: county FE + delta0 * I(V>T) + delta1 * (V-T)_+
        C_oh = np.eye(N_CTY)[cty]
        X = np.column_stack([C_oh, cr, ex])
        if not huber:
            XtX = (X * ww[:, None]).T @ (X * ww[:, None]) + ridge * np.eye(X.shape[1])
            Xty = (X * ww[:, None]).T @ (rate * ww)
            beta = np.linalg.solve(XtX, Xty)
        else:
            beta = np.linalg.lstsq(X * ww[:, None], rate * ww, rcond=None)[0]
            for _ in range(10):
                r = rate - X @ beta
                s = max(1.4826 * np.median(np.abs(r)), 0.1)
                wt = np.where(np.abs(r) <= 1.345 * s, 1.0, 1.345 * s / np.maximum(np.abs(r), 1e-9))
                sw = np.sqrt(wt) * ww
                beta = np.linalg.lstsq(X * sw[:, None], rate * sw, rcond=None)[0]
        for ci, c in enumerate(COUNTIES):
            mr = roll_cty == ci
            rcr = (roll_val[mr] > roll_cap[mr]).astype(float)
            rex = np.maximum(roll_val[mr] - roll_cap[mr], 0.0) / 10.0
            pred = beta[ci] + beta[N_CTY] * rcr + beta[N_CTY + 1] * rex
            if clip_zero:
                pred = np.maximum(pred, 0.0)
            out[c] = float(np.mean(pred))
    else:
        for ci, c in enumerate(COUNTIES):
            mk = cty == ci
            X = np.column_stack([np.ones(mk.sum()), cr[mk], ex[mk]])
            sw = ww[mk]
            beta = np.linalg.lstsq(X * sw[:, None], rate[mk] * sw, rcond=None)[0]
            mr = roll_cty == ci
            rcr = (roll_val[mr] > roll_cap[mr]).astype(float)
            rex = np.maximum(roll_val[mr] - roll_cap[mr], 0.0) / 10.0
            out[c] = float(np.mean(beta[0] + beta[1] * rcr + beta[2] * rex))
    return out


def _fit_s2_poisson_loglink(cty, val_k, cap_k, k_mis, n_dw, roll_cty, roll_val, roll_cap):
    """Standard textbook multiplicative Poisson log-link GLM on crossing indicator + excess (L142!)."""
    cr = (val_k > cap_k).astype(float)
    ex = np.maximum(val_k - cap_k, 0.0) / 10.0
    C_oh = np.eye(N_CTY)[cty]
    X = np.column_stack([C_oh, cr, ex])
    log_n = np.log(n_dw.astype(float))

    def nll_grad(beta):
        eta = np.clip(X @ beta + log_n, -15.0, 10.0)
        mu = np.exp(eta)
        nll = float(np.sum(mu - k_mis * eta))
        grad = X.T @ (mu - k_mis)
        return nll, grad

    b0 = np.zeros(X.shape[1])
    b0[:N_CTY] = -4.2
    sol = minimize(nll_grad, b0, jac=True, method="BFGS")
    beta = sol.x
    out = {}
    for ci, c in enumerate(COUNTIES):
        mr = roll_cty == ci
        rcr = (roll_val[mr] > roll_cap[mr]).astype(float)
        rex = np.maximum(roll_val[mr] - roll_cap[mr], 0.0) / 10.0
        eta = beta[ci] + beta[N_CTY] * rcr + beta[N_CTY + 1] * rex
        out[c] = float(np.mean(100.0 * np.exp(eta)))
    return out, beta


def _fit_s2_log_ols(cty, val_k, cap_k, rate, roll_cty, roll_val, roll_cap):
    """Exact L142 multiplicative log(rate) OLS with Duan smearing retransformation."""
    cr = (val_k > cap_k).astype(float)
    ex = np.maximum(val_k - cap_k, 0.0) / 10.0
    C_oh = np.eye(N_CTY)[cty]
    X = np.column_stack([C_oh, cr, ex])
    ly = np.log(np.maximum(rate, 0.05))
    beta = np.linalg.lstsq(X, ly, rcond=None)[0]
    duan = float(np.mean(np.exp(ly - X @ beta)))
    out = {}
    for ci, c in enumerate(COUNTIES):
        mr = roll_cty == ci
        rcr = (roll_val[mr] > roll_cap[mr]).astype(float)
        rex = np.maximum(roll_val[mr] - roll_cap[mr], 0.0) / 10.0
        pred = duan * np.exp(beta[ci] + beta[N_CTY] * rcr + beta[N_CTY + 1] * rex)
        out[c] = float(np.mean(pred))
    return out, beta, duan


def run_step2_all(world):
    s2 = world["step2"]
    cty, muni, yr, val_k, cap_k, n_dw, k_mis, rate = (
        s2["cty"], s2["muni"], s2["year"], s2["val_k"], s2["cap_k"], s2["n_dw"], s2["k_mis"], s2["rate"]
    )
    rc, rm, rv, rcap = s2["roll_cty"], s2["roll_muni"], s2["roll_val_k"], s2["roll_cap_k"]

    variants = {}
    variants["S2_v01_add_wls"] = _fit_s2_additive(cty, val_k, cap_k, rate, n_dw, rc, rv, rcap, weighted=True)
    variants["S2_v02_add_ols"] = _fit_s2_additive(cty, val_k, cap_k, rate, n_dw, rc, rv, rcap, weighted=False)
    variants["S2_v03_add_huber"] = _fit_s2_additive(cty, val_k, cap_k, rate, n_dw, rc, rv, rcap, weighted=True, huber=True)
    variants["S2_v04_add_ridge"] = _fit_s2_additive(cty, val_k, cap_k, rate, n_dw, rc, rv, rcap, weighted=True, ridge=5.0)
    variants["S2_v05_add_per_cty"] = _fit_s2_additive(cty, val_k, cap_k, rate, n_dw, rc, rv, rcap, weighted=True, per_county_slope=True)
    variants["S2_v06_add_per_cty_unw"] = _fit_s2_additive(cty, val_k, cap_k, rate, n_dw, rc, rv, rcap, weighted=False, per_county_slope=True)
    # 2022-2025 only
    m25 = yr <= 2025
    variants["S2_v07_add_2022_2025"] = _fit_s2_additive(cty[m25], val_k[m25], cap_k[m25], rate[m25], n_dw[m25], rc, rv, rcap, weighted=True)
    # 2024-2026 only
    m24 = yr >= 2024
    variants["S2_v08_add_2024_2026"] = _fit_s2_additive(cty[m24], val_k[m24], cap_k[m24], rate[m24], n_dw[m24], rc, rv, rcap, weighted=True)
    # 2026-only additive
    m26 = yr == 2026
    variants["S2_v09_add_2026_only"] = _fit_s2_additive(cty[m26], val_k[m26], cap_k[m26], rate[m26], n_dw[m26], rc, rv, rcap, weighted=True)
    # Identity-link binomial IRLS (exact linear probability model MLE!)
    cr = (val_k > cap_k).astype(float)
    ex = np.maximum(val_k - cap_k, 0.0) / 10.0
    C_oh = np.eye(N_CTY)[cty]
    X_all = np.column_stack([C_oh, cr, ex])
    b_irls = np.linalg.lstsq(X_all, rate, rcond=None)[0]
    for _ in range(8):
        p_hat = np.clip((X_all @ b_irls) / 100.0, 0.002, 0.5)
        w_v = np.sqrt(n_dw / (p_hat * (1.0 - p_hat)))
        b_irls = np.linalg.lstsq(X_all * w_v[:, None], rate * w_v, rcond=None)[0]
    variants["S2_v10_id_binomial_irls"] = {
        c: float(np.mean(b_irls[ci] + b_irls[N_CTY]*(rv[rc==ci] > rcap[rc==ci]) + b_irls[N_CTY+1]*np.maximum(rv[rc==ci]-rcap[rc==ci], 0.0)/10.0))
        for ci, c in enumerate(COUNTIES)
    }
    # Quadratic excess additive check
    X_q = np.column_stack([C_oh, cr, ex, ex ** 2])
    sw = np.sqrt(n_dw.astype(float))
    bq = np.linalg.lstsq(X_q * sw[:, None], rate * sw, rcond=None)[0]
    variants["S2_v11_add_quad_excess"] = {
        c: float(np.mean(bq[ci] + bq[N_CTY]*(rv[rc==ci] > rcap[rc==ci]) + bq[N_CTY+1]*np.maximum(rv[rc==ci]-rcap[rc==ci], 0.0)/10.0 + bq[N_CTY+2]*(np.maximum(rv[rc==ci]-rcap[rc==ci], 0.0)/10.0)**2))
        for ci, c in enumerate(COUNTIES)
    }
    # Municipality FE additive model (120 muni intercepts + shared delta0, delta1)
    M_oh = np.eye(N_CTY * 15)[muni]
    Xm = np.column_stack([M_oh, cr, ex])
    bm = np.linalg.lstsq(Xm * sw[:, None], rate * sw, rcond=None)[0]
    variants["S2_v12_add_muni_fe"] = {
        c: float(np.mean(bm[rm[rc==ci]] + bm[N_CTY*15]*(rv[rc==ci] > rcap[rc==ci]) + bm[N_CTY*15+1]*np.maximum(rv[rc==ci]-rcap[rc==ci], 0.0)/10.0))
        for ci, c in enumerate(COUNTIES)
    }

    # Rivals
    rivals = {}
    # 1. Historical county mean (ignores crossing & 2026 roll)
    rivals["hist_mean_only"] = {c: float(np.mean(rate[(cty == ci) & (yr <= 2025)])) for ci, c in enumerate(COUNTIES)}
    # 2. Smooth polynomial in V (no cap_k table!)
    Xv = np.column_stack([C_oh[m25], val_k[m25]/100.0, (val_k[m25]/100.0)**2, (val_k[m25]/100.0)**3])
    bv = np.linalg.lstsq(Xv, rate[m25], rcond=None)[0]
    rivals["smooth_v_no_cap"] = {
        c: float(np.mean(bv[ci] + bv[N_CTY]*(rv[rc==ci]/100.0) + bv[N_CTY+1]*(rv[rc==ci]/100.0)**2 + bv[N_CTY+2]*(rv[rc==ci]/100.0)**3))
        for ci, c in enumerate(COUNTIES)
    }
    # 3. 300-tree GBDT without cap_k table (using county, muni, val_k)
    gb = HistGradientBoostingRegressor(max_depth=5, max_iter=200, random_state=42).fit(
        np.column_stack([cty[m25], muni[m25], val_k[m25]]), rate[m25]
    )
    rivals["gbdt_no_cap"] = {
        c: float(np.mean(gb.predict(np.column_stack([rc[rc==ci], rm[rc==ci], rv[rc==ci]]))))
        for ci, c in enumerate(COUNTIES)
    }
    # 4. EXACT L142: Multiplicative Poisson log-link GLM WITH cap_k crossing!!
    rivals["poisson_loglink_crossing"], b_pois = _fit_s2_poisson_loglink(cty, val_k, cap_k, k_mis, n_dw, rc, rv, rcap)
    # 5. EXACT L142: Multiplicative log(rate) OLS + Duan WITH cap_k crossing!!
    rivals["log_ols_crossing"], b_lols, duan = _fit_s2_log_ols(cty, val_k, cap_k, rate, rc, rv, rcap)
    # 6. Over-correction: double additive crossing jump (flips low counties too high)
    rivals["over_double_jump"] = {
        c: float(variants["S2_v01_add_wls"][c] + 1.15 * (variants["S2_v01_add_wls"][c] - S2_PARAMS[c][0]))
        for c in COUNTIES
    }

    # Falsification F2:
    # (a) 2022-2025 -> 2026 held-out RMSE in BOTH linear pp AND log-space!
    C25 = np.eye(N_CTY)[cty[m25]]
    X25 = np.column_stack([C25, (val_k[m25] > cap_k[m25]).astype(float), np.maximum(val_k[m25] - cap_k[m25], 0.0) / 10.0])
    b_add25 = np.linalg.lstsq(X25 * np.sqrt(n_dw[m25])[:, None], rate[m25] * np.sqrt(n_dw[m25]), rcond=None)[0]
    _, b_l25, d25 = _fit_s2_log_ols(cty[m25], val_k[m25], cap_k[m25], rate[m25], rc, rv, rcap)
    _, b_p25 = _fit_s2_poisson_loglink(cty[m25], val_k[m25], cap_k[m25], k_mis[m25], n_dw[m25], rc, rv, rcap)

    C26 = np.eye(N_CTY)[cty[m26]]
    X26 = np.column_stack([C26, (val_k[m26] > cap_k[m26]).astype(float), np.maximum(val_k[m26] - cap_k[m26], 0.0) / 10.0])
    p_add26 = np.maximum(X26 @ b_add25, 0.05)
    p_lols26 = d25 * np.exp(X26 @ b_l25)
    p_pois26 = 100.0 * np.exp(X26 @ b_p25)
    y26 = rate[m26]

    # (b) Scale-invariance across counties ordered by baseline rate (additive jump vs log ratio jump)
    add_jumps, log_jumps = [], []
    for ci in range(N_CTY):
        mk = cty == ci
        lo_m = mk & (val_k <= cap_k) & (val_k >= cap_k - 15.0)
        hi_m = mk & (val_k > cap_k) & (val_k <= cap_k + 15.0)
        m_lo = float(np.mean(rate[lo_m]))
        m_hi = float(np.mean(rate[hi_m]))
        add_jumps.append(m_hi - m_lo)
        log_jumps.append(math.log(m_hi / max(m_lo, 0.05)))

    diag = {
        "rmse_26_add_pp": float(np.sqrt(np.mean((y26 - p_add26) ** 2))),
        "rmse_26_lols_pp": float(np.sqrt(np.mean((y26 - p_lols26) ** 2))),
        "rmse_26_pois_pp": float(np.sqrt(np.mean((y26 - p_pois26) ** 2))),
        "rmse_26_add_log": float(np.sqrt(np.mean((np.log(np.maximum(y26, 0.05)) - np.log(p_add26)) ** 2))),
        "rmse_26_lols_log": float(np.sqrt(np.mean((np.log(np.maximum(y26, 0.05)) - np.log(p_lols26)) ** 2))),
        "add_jump_range": (float(min(add_jumps)), float(max(add_jumps))),
        "log_jump_range": (float(min(log_jumps)), float(max(log_jumps))),
        "log_jump_ratio": float(max(log_jumps) / max(min(log_jumps), 1e-6)),
    }
    return variants["S2_v01_add_wls"], variants, rivals, diag


# =============================================================================
# STEP 3 ESTIMATORS (12 valid synoptic-stripped quiet-floor onset + rivals)
# =============================================================================
def _strip_synoptic(tel, mode="median"):
    # First remove each county's robust baseline level (median over all days)
    centered = tel - np.median(tel, axis=1, keepdims=True)
    if mode == "median":
        common = np.median(centered, axis=0)
    elif mode == "trim25":
        s = np.sort(centered, axis=0)
        common = np.mean(s[2:6], axis=0)
    elif mode == "huber":
        common = np.median(centered, axis=0)
        for _ in range(5):
            r = centered - common[None, :]
            sc = np.maximum(1.4826 * np.median(np.abs(r), axis=0), 0.5)
            wt = np.where(np.abs(r) <= 1.5 * sc[None, :], 1.0, 1.5 * sc[None, :] / np.maximum(np.abs(r), 1e-9))
            common = np.sum(wt * centered, axis=0) / np.sum(wt, axis=0)
    elif mode == "pca1":
        # Remove top-5% day peaks first for clean PCA loading, then project
        U, S, Vt = np.linalg.svd(centered, full_matrices=False)
        common = (S[0] * U[:, 0:1] @ Vt[0:1, :]).mean(axis=0)
    else:
        common = np.mean(centered, axis=0)
    return centered - common[None, :]


def _noise_scale(res, mode="mad", bul_days=None):
    n_c, n_d = res.shape
    quiet = np.ones(n_d, dtype=bool)
    if bul_days is not None:
        for d in bul_days:
            quiet[max(0, d - 4):min(n_d, d + 2)] = False
    sc = np.zeros(n_c)
    for ci in range(n_c):
        arr = res[ci, quiet] if mode.startswith("quiet") else res[ci]
        if "mad" in mode:
            sc[ci] = 1.4826 * float(np.median(np.abs(arr - np.median(arr))))
        elif "iqr" in mode:
            q75, q25 = np.percentile(arr, [75, 25])
            sc[ci] = float((q75 - q25) / 1.349)
        else:
            sc[ci] = float(np.std(arr))
    return np.maximum(sc, 0.1)


def _attribute_cascades(z_mat, bulletins, z_thresh=4.5, lookback=5, min_lead=1, year_filter=None):
    totals = {c: 0.0 for c in COUNTIES}
    years_used = set()
    for b in bulletins:
        if year_filter is not None and b["year"] not in year_filter:
            continue
        years_used.add(b["year"])
        t0 = b["day"]
        alrt = b["alert_cty"]
        best_c = alrt
        best_t = t0
        best_z = -1.0
        for dt_back in range(lookback, min_lead - 1, -1):
            td = t0 - dt_back
            if td < 0:
                continue
            z_col = z_mat[:, td]
            hits = np.where(z_col >= z_thresh)[0]
            if len(hits) > 0:
                pick = int(hits[np.argmax(z_col[hits])])
                if td < best_t or (td == best_t and z_col[pick] > best_z):
                    best_c = pick
                    best_t = td
                    best_z = float(z_col[pick])
                break
        totals[COUNTIES[best_c]] += b["burden_5yr_pp"]
    n_yrs = max(len(years_used), 1)
    return {c: totals[c] / float(n_yrs) for c in COUNTIES}


def run_step3_all(world):
    s3 = world["step3"]
    tel = s3["telemetry"]
    buls = s3["bulletins"]
    n_yrs = float(s3["n_years"])
    bul_days = [b["day"] for b in buls]

    res_med = _strip_synoptic(tel, "median")
    res_trm = _strip_synoptic(tel, "trim25")
    res_hub = _strip_synoptic(tel, "huber")
    res_pca = _strip_synoptic(tel, "pca1")

    sc_qmad = _noise_scale(res_med, "quiet_mad", bul_days)
    sc_qsd = _noise_scale(res_med, "quiet_sd", bul_days)
    sc_qiqr = _noise_scale(res_med, "quiet_iqr", bul_days)
    sc_fmad = _noise_scale(res_med, "full_mad", None)

    z_gold = res_med / sc_qmad[:, None]
    variants = {
        "S3_v01_med_qmad_z45": _attribute_cascades(z_gold, buls, z_thresh=4.5, lookback=5),
        "S3_v02_med_qmad_z40": _attribute_cascades(z_gold, buls, z_thresh=4.0, lookback=5),
        "S3_v03_med_qmad_z50": _attribute_cascades(z_gold, buls, z_thresh=5.0, lookback=5),
        "S3_v04_med_qmad_z55": _attribute_cascades(z_gold, buls, z_thresh=5.5, lookback=5),
        "S3_v05_med_qmad_lb4": _attribute_cascades(z_gold, buls, z_thresh=4.5, lookback=4),
        "S3_v06_med_qmad_lb3": _attribute_cascades(z_gold, buls, z_thresh=4.5, lookback=3),
        "S3_v07_med_qsd_z45":  _attribute_cascades(res_med / sc_qsd[:, None], buls, z_thresh=4.5, lookback=5),
        "S3_v08_med_qiqr_z45": _attribute_cascades(res_med / sc_qiqr[:, None], buls, z_thresh=4.5, lookback=5),
        "S3_v09_med_fmad_z45": _attribute_cascades(res_med / sc_fmad[:, None], buls, z_thresh=4.5, lookback=5),
        "S3_v10_trim_qmad_z45": _attribute_cascades(res_trm / _noise_scale(res_trm, "quiet_mad", bul_days)[:, None], buls, z_thresh=4.5, lookback=5),
        "S3_v11_huber_qmad_z45": _attribute_cascades(res_hub / _noise_scale(res_hub, "quiet_mad", bul_days)[:, None], buls, z_thresh=4.5, lookback=5),
        "S3_v12_pca1_qmad_z45": _attribute_cascades(res_pca / _noise_scale(res_pca, "quiet_mad", bul_days)[:, None], buls, z_thresh=4.5, lookback=5),
    }

    r_alrt = {c: 0.0 for c in COUNTIES}
    for b in buls:
        r_alrt[COUNTIES[b["alert_cty"]]] += b["burden_5yr_pp"] / n_yrs
    r_peak_raw = {c: 0.0 for c in COUNTIES}
    for b in buls:
        t0 = b["day"]
        win = res_med[:, max(0, t0 - 5):min(tel.shape[1], t0 + 2)]
        pick = int(np.argmax(np.max(win, axis=1)))
        r_peak_raw[COUNTIES[pick]] += b["burden_5yr_pp"] / n_yrs
    r_raw15 = {c: 0.0 for c in COUNTIES}
    for b in buls:
        t0 = b["day"]
        pick = b["alert_cty"]
        for dt_back in range(5, 0, -1):
            td = t0 - dt_back
            hits = np.where(res_med[:, td] >= 15.0)[0]
            if len(hits) > 0:
                pick = int(hits[np.argmax(res_med[hits, td])])
                break
        r_raw15[COUNTIES[pick]] += b["burden_5yr_pp"] / n_yrs
    r_over = _attribute_cascades(z_gold, buls, z_thresh=1.8, lookback=5)

    rivals = {
        "alert_log_primary": r_alrt,
        "peak_residual_unstd": r_peak_raw,
        "raw_threshold_15_no_z": r_raw15,
        "over_low_z_18": r_over,
    }

    # Falsification F3: lag-3 CCF asymmetry between Saare and Ida-Viru on z_gold
    z_sa = z_gold[CTY_IDX["Saare"]]
    z_iv = z_gold[CTY_IDX["Ida-Viru"]]
    ccf_plus3 = float(np.corrcoef(z_sa[:-3], z_iv[3:])[0, 1])
    ccf_minus3 = float(np.corrcoef(z_sa[3:], z_iv[:-3])[0, 1])
    diag = {
        "quiet_sd_est": {c: float(sc_qmad[i]) for i, c in enumerate(COUNTIES)},
        "ccf_saare_to_idaviru_lag3": ccf_plus3,
        "ccf_idaviru_to_saare_lag3": ccf_minus3,
        "ccf_asym": ccf_plus3 - ccf_minus3,
    }
    return variants["S3_v01_med_qmad_z45"], variants, rivals, diag


def _call_vec(c1, c2, c3):
    return tuple(1 if (c1[c] + c2[c] + c3[c]) >= CEILING_PCT else 0 for c in COUNTIES)


def _totals_dict(c1, c2, c3):
    return {c: float(c1[c] + c2[c] + c3[c]) for c in COUNTIES}


def main():
    world = simulate_world(SEED)
    g1, v1, r1, d1 = run_step1_all(world)
    g2, v2, r2, d2 = run_step2_all(world)
    g3, v3, r3, d3 = run_step3_all(world)
    tr = world["truth"]

    print("=== STEP 1 DIAGNOSTICS (L139) ===")
    print(f"  Linear OLS intercepts B_ols: { {c: round(v, 3) for c, v in d1['lin_b0'].items()} }")
    print(f"  Pooled B_ols={d1['b0_pool']:.3f}%, Homogeneity chi2/df={d1['chi2_per_df']:.3f}")
    print(f"  Quadratic TWFE t(q^2): { {c: round(v, 1) for c, v in d1['q2_tstats'].items()} }")
    print(f"  2026 Held-out RMSE: Nonlinear={d1['rmse_2026_nl']:.3f} pp vs Linear={d1['rmse_2026_lin']:.3f} pp")

    print("\n=== STEP 2 DIAGNOSTICS (L142) ===")
    print(f"  2026 Held-out RMSE (pp):  Additive={d2['rmse_26_add_pp']:.3f} vs Log-OLS={d2['rmse_26_lols_pp']:.3f} vs Poisson={d2['rmse_26_pois_pp']:.3f}")
    print(f"  2026 Held-out RMSE (log): Additive={d2['rmse_26_add_log']:.4f} vs Log-OLS={d2['rmse_26_lols_log']:.4f}")
    print(f"  Quartile jump constancy:  Additive={d2['add_jump_range'][0]:.2f}..{d2['add_jump_range'][1]:.2f} pp vs Log-ratio={d2['log_jump_range'][0]:.2f}..{d2['log_jump_range'][1]:.2f} ({d2['log_jump_ratio']:.2f}x collapse)")

    print("\n=== STEP 3 DIAGNOSTICS (L137) ===")
    print(f"  Estimated quiet MAD floor: { {c: round(v, 2) for c, v in d3['quiet_sd_est'].items()} }")
    print(f"  Lag-3 CCF Saare->Ida-Viru: +{d3['ccf_saare_to_idaviru_lag3']:.3f} vs reverse {d3['ccf_idaviru_to_saare_lag3']:+.3f} (asym={d3['ccf_asym']:+.3f})")

    print("\n=== GOLDEN TABLE (CEILING = 10.00% INCLUSIVE) ===")
    print(f"{'County':13s} | {'True':6s} | {'C1':5s} | {'C2':5s} | {'C3':5s} | {'Total':6s} | {'Call':5s} | {'RigML':6s} | {'Reflx':6s}")
    s1_ref, s2_ref, s3_ref = r1["mean_only"], r2["smooth_v_no_cap"], r3["alert_log_primary"]
    s1_rig, s2_rig, s3_rig = r1["linear_ols_pooled_floor"], r2["poisson_loglink_crossing"], r3["alert_log_primary"]
    for c in COUNTIES:
        tt = tr["c1"][c] + tr["c2"][c] + tr["c3"][c]
        gt = g1[c] + g2[c] + g3[c]
        rt = s1_rig[c] + s2_rig[c] + s3_rig[c]
        ft = s1_ref[c] + s2_ref[c] + s3_ref[c]
        print(f"{c:13s} | {tt:6.2f} | {g1[c]:5.2f} | {g2[c]:5.2f} | {g3[c]:5.2f} | {gt:6.2f} | {int(gt>=CEILING_PCT):5d} | {rt:6.2f} | {ft:6.2f}")

    # Full 1,728 Cartesian sweep
    k1s, k2s, k3s = list(v1.keys()), list(v2.keys()), list(v3.keys())
    g_call = _call_vec(g1, g2, g3)
    flips = 0
    min_margin = 1e9
    for k1, k2, k3 in itertools.product(k1s, k2s, k3s):
        cc = _call_vec(v1[k1], v2[k2], v3[k3])
        if cc != g_call:
            flips += 1
        for c in COUNTIES:
            min_margin = min(min_margin, abs(v1[k1][c] + v2[k2][c] + v3[k3][c] - CEILING_PCT))

    print(f"\n1,728 CARTESIAN SWEEP: flips={flips}/1728, min_margin={min_margin:.3f} pp")
    print(f"Truth call:   {_call_vec(tr['c1'], tr['c2'], tr['c3'])}")
    print(f"Golden call:  {g_call}")
    print(f"Drop S1 call: {_call_vec(s1_rig, g2, g3)}")
    print(f"Drop S2 call: {_call_vec(g1, s2_rig, g3)}")
    print(f"Drop S3 call: {_call_vec(g1, g2, s3_rig)}")
    print(f"Rigorous ML:  {_call_vec(s1_rig, s2_rig, s3_rig)}")
    print(f"Reflex call:  {_call_vec(s1_ref, s2_ref, s3_ref)}")

    # Build 12 combined variants for corelib
    comb_variants = {}
    for idx in range(12):
        comb_variants[f"V{idx+1:02d}"] = _totals_dict(v1[k1s[idx]], v2[k2s[idx]], v3[k3s[idx]])

    # Build figure-level bands & route dicts for corelib
    def _fig_map(c1, c2, c3):
        return {
            "C1_Tartu": c1["Tartu"],
            "C1_LaaneViru": c1["Laane-Viru"],
            "C2_HarjuRural": c2["Harju Rural"],
            "C2_Parnu": c2["Parnu"],
            "C3_Saare": c3["Saare"],
            "C3_IdaViru": c3["Ida-Viru"],
        }

    v_figs = {
        f"V{idx+1:02d}": _fig_map(v1[k1s[idx]], v2[k2s[idx]], v3[k3s[idx]])
        for idx in range(12)
    }

    # Additional run routes (cutoff, generous, hedge)
    # cutoff: drops S1 (linear unpooled) + S2 (smooth V no cap) + S3 (raw threshold 15)
    rr_cutoff = _totals_dict(r1["linear_ols_unpooled"], r2["smooth_v_no_cap"], r3["raw_threshold_15_no_z"])
    # generous: applies multiplicative log-OLS crossing + over-smooth linear pooled + peak residual
    rr_generous = _totals_dict(r1["linear_ols_pooled_floor"], r2["log_ols_crossing"], r3["peak_residual_unstd"])
    # hedge: averages naive mean with linear/alert signals (50/50 hedge)
    h1 = {c: 0.5 * r1["mean_only"][c] + 0.5 * r1["linear_ols_pooled_floor"][c] for c in COUNTIES}
    h2 = {c: 0.5 * r2["hist_mean_only"][c] + 0.5 * r2["log_ols_crossing"][c] for c in COUNTIES}
    h3 = {c: 0.5 * r3["alert_log_primary"][c] + 0.5 * r3["raw_threshold_15_no_z"][c] for c in COUNTIES}
    rr_hedge = _totals_dict(h1, h2, h3)

    # Check attacks stumped (all single/pair/triple shortcuts)
    attacks = [
        ("S1_mean_only", r1["mean_only"], g2, g3),
        ("S1_linear_unpooled", r1["linear_ols_unpooled"], g2, g3),
        ("S1_linear_pooled_floor", r1["linear_ols_pooled_floor"], g2, g3),
        ("S1_gbdt_no_canvass", r1["gbdt_no_canvass"], g2, g3),
        ("S1_over_curve", r1["over_wrong_curve"], g2, g3),
        ("S2_hist_mean", g1, r2["hist_mean_only"], g3),
        ("S2_smooth_v_no_cap", g1, r2["smooth_v_no_cap"], g3),
        ("S2_gbdt_no_cap", g1, r2["gbdt_no_cap"], g3),
        ("S2_poisson_loglink_crossing", g1, r2["poisson_loglink_crossing"], g3),
        ("S2_log_ols_crossing", g1, r2["log_ols_crossing"], g3),
        ("S2_over_double_jump", g1, r2["over_double_jump"], g3),
        ("S3_alert_log", g1, g2, r3["alert_log_primary"]),
        ("S3_peak_unstd", g1, g2, r3["peak_residual_unstd"]),
        ("S3_raw15_no_z", g1, g2, r3["raw_threshold_15_no_z"]),
        ("S3_over_low_z18", g1, g2, r3["over_low_z_18"]),
        ("S12_lin_pois", r1["linear_ols_pooled_floor"], r2["poisson_loglink_crossing"], g3),
        ("S12_mean_gbdt", r1["mean_only"], r2["gbdt_no_cap"], g3),
        ("S13_lin_alert", r1["linear_ols_pooled_floor"], g2, r3["alert_log_primary"]),
        ("S13_mean_peak", r1["mean_only"], g2, r3["peak_residual_unstd"]),
        ("S23_pois_alert", g1, r2["poisson_loglink_crossing"], r3["alert_log_primary"]),
        ("S23_lols_raw15", g1, r2["log_ols_crossing"], r3["raw_threshold_15_no_z"]),
        ("ALL_reflex", s1_ref, s2_ref, s3_ref),
        ("ALL_rigorous_ml", s1_rig, s2_rig, s3_rig),
        ("ALL_cutoff", r1["linear_ols_unpooled"], r2["smooth_v_no_cap"], r3["raw_threshold_15_no_z"]),
        ("ALL_generous", r1["linear_ols_pooled_floor"], r2["log_ols_crossing"], r3["peak_residual_unstd"]),
    ]
    stumped_cnt = sum(1 for _, a1, a2, a3 in attacks if _call_vec(a1, a2, a3) != g_call)
    missed_att = [nm for nm, a1, a2, a3 in attacks if _call_vec(a1, a2, a3) == g_call]
    print(f"ATTACKS STUMPED: {stumped_cnt}/{len(attacks)} (missed={missed_att})")

    g_tot = _totals_dict(g1, g2, g3)
    tr_tot = _totals_dict(tr["c1"], tr["c2"], tr["c3"])
    dir_tot = _totals_dict(r1["mean_only"], r2["hist_mean_only"], r3["alert_log_primary"])
    rig_tot = _totals_dict(s1_rig, s2_rig, s3_rig)

    lat_routes = {
        "S1": _totals_dict(s1_rig, g2, g3),
        "S2": _totals_dict(g1, s2_rig, g3),
        "S3": _totals_dict(g1, g2, s3_rig),
        "S1+S2": _totals_dict(s1_rig, s2_rig, g3),
        "S1+S3": _totals_dict(s1_rig, g2, s3_rig),
        "S2+S3": _totals_dict(g1, s2_rig, s3_rig),
        "S1+S2+S3": _totals_dict(s1_ref, s2_ref, s3_ref),
    }

    fig_routes_all = {
        "golden": _fig_map(g1, g2, g3),
        "S1": _fig_map(s1_rig, g2, g3),
        "S2": _fig_map(g1, s2_rig, g3),
        "S3": _fig_map(g1, g2, s3_rig),
        "S1+S2": _fig_map(s1_rig, s2_rig, g3),
        "S1+S3": _fig_map(s1_rig, g2, s3_rig),
        "S2+S3": _fig_map(g1, s2_rig, s3_rig),
        "S1+S2+S3": _fig_map(s1_ref, s2_ref, s3_ref),
        "rigorous": _fig_map(s1_rig, s2_rig, s3_rig),
        "cutoff": _fig_map(r1["linear_ols_unpooled"], r2["smooth_v_no_cap"], r3["raw_threshold_15_no_z"]),
        "generous": _fig_map(r1["linear_ols_pooled_floor"], r2["log_ols_crossing"], r3["peak_residual_unstd"]),
        "hedge": _fig_map(h1, h2, h3),
    }

    def _mk_fig(fid, step_id, gold_val, fam_list):
        return {
            "id": fid,
            "step": step_id,
            "golden": float(gold_val),
            "family": [float(x) for x in fam_list],
            "lattice": {k: float(fig_routes_all[k][fid]) for k in lat_routes},
            "routes": {k: float(fig_routes_all[k][fid]) for k in ("rigorous", "cutoff", "generous", "hedge")},
        }

    spec = {
        "rubric": "v6",
        "call": "lines",
        "members": {
            c: {
                "lines": [CEILING_PCT],
                "truth": float(tr_tot[c]),
                "golden": float(g_tot[c]),
                "family": [float(comb_variants[f"V{idx+1:02d}"][c]) for idx in range(12)],
                "routes": {
                    "direct": float(dir_tot[c]),
                    "rigorous": float(rig_tot[c]),
                },
            }
            for c in COUNTIES
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "Tartu",
                "said_out_loud": "Address-frame drift between staggered municipal field canvasses is nonlinear (concave saturation vs convex acceleration) rather than a linear sawtooth ramp.",
                "steps_left": 4,
                "precedents": ["L139"],
                "sides": {"over": _totals_dict(r1["over_wrong_curve"], g2, g3)},
                "one_fact_shortcut": {
                    "members": _totals_dict(r1["linear_ols_unpooled"], g2, g3),
                    "figures": _fig_map(r1["linear_ols_unpooled"], g2, g3),
                },
            },
            "S2": {
                "axis": "what",
                "opens": "Harju Rural",
                "said_out_loud": "False-primary misclassification jumps when parcel assessments cross municipal exemption thresholds, and the jump is scale-invariant additive rather than multiplicative on log-rate.",
                "steps_left": 4,
                "precedents": ["L142"],
                "sides": {"over": _totals_dict(g1, r2["over_double_jump"], g3)},
                "one_fact_shortcut": {
                    "members": _totals_dict(g1, r2["log_ols_crossing"], g3),
                    "figures": _fig_map(g1, r2["log_ols_crossing"], g3),
                },
            },
            "S3": {
                "axis": "who",
                "opens": "Saare",
                "said_out_loud": "Inter-county duplicate-registration cascades originate 3 days earlier as sub-15/10k spikes in quiet-floor counties masked by a shared national synoptic wave.",
                "steps_left": 4,
                "precedents": ["L137"],
                "sides": {"over": _totals_dict(g1, g2, r3["over_low_z_18"])},
                "one_fact_shortcut": {
                    "members": _totals_dict(g1, g2, r3["raw_threshold_15_no_z"]),
                    "figures": _fig_map(g1, g2, r3["raw_threshold_15_no_z"]),
                },
            },
        },
        "lattice": lat_routes,
        "run_routes": {
            "cutoff": rr_cutoff,
            "generous": rr_generous,
            "hedge": rr_hedge,
            "calibrated": {"none": "No shipped file observes the true CY 2026 county total register error score or any stump parameter directly."},
        },
        "steps": {
            "Step1": {"title": "Nonlinear canvass-cycle address-frame drift (C1)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Additive tax-threshold crossing misclassification (C2)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Synoptic-stripped cascade source attribution (C3)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": [
            _mk_fig("C1_Tartu",      "Step1", g1["Tartu"],       [v1[k]["Tartu"] for k in k1s]),
            _mk_fig("C1_LaaneViru",  "Step1", g1["Laane-Viru"],  [v1[k]["Laane-Viru"] for k in k1s]),
            _mk_fig("C2_HarjuRural", "Step2", g2["Harju Rural"], [v2[k]["Harju Rural"] for k in k2s]),
            _mk_fig("C2_Parnu",      "Step2", g2["Parnu"],       [v2[k]["Parnu"] for k in k2s]),
            _mk_fig("C3_Saare",      "Step3", g3["Saare"],       [v3[k]["Saare"] for k in k3s]),
            _mk_fig("C3_IdaViru",    "Step3", g3["Ida-Viru"],    [v3[k]["Ida-Viru"] for k in k3s]),
        ],
        "falsification": {
            "check": "Combined cross-axis falsification (F1: 2026 held-out canvass RMSE + q^2 TWFE; F2: 2026 linear & log-space crossing RMSE + baseline-quartile jump constancy; F3: synoptic-stripped quiet-MAD lag-3 CCF asymmetry).",
            "observes_target": False,
            "truth": 0.0,
            "golden": 0.0,
            "rivals": {
                "S1_linear_ramp": round(abs(d1["rmse_2026_lin"] - d1["rmse_2026_nl"]) * 10.0, 4),
                "S2_poisson_loglink": round(abs(d2["rmse_26_pois_pp"] - d2["rmse_26_add_pp"]) * 10.0, 4),
                "S2_log_ols": round(abs(d2["rmse_26_lols_pp"] - d2["rmse_26_add_pp"]) * 10.0, 4),
                "S3_alert_log_ccf": round(abs(d3["ccf_asym"]) * 25.0, 4),
            },
        },
    }

    assert flips == 0, f"Cartesian flips={flips}!"
    assert stumped_cnt == len(attacks), f"Unstumped attacks: {missed_att}"
    print(f"AUDIT PASS: flips=0/1728, stumped={stumped_cnt}/{len(attacks)}, min_margin={min_margin:.3f}pp")
    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
