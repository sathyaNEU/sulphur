#!/usr/bin/env python3
"""ag_task14 v13 core.py: Reseau Sambre-Meuse S.A. (Wallonia, Belgium, EUR).

Proves three disjoint, virgin, convergent-illusion HLE stumps for FY2028/29
distribution energy-balance loss forecasting and modular 50 MVA primary
substation reinforcement package sizing (N_pkg = ceil((E_tech * kappa - L_cap) / G_pkg)):

  S1 (Step 1): Non-Gaussian Simultaneous Voltage-Load Identification
               (Darmois-Skitovich / Comon / Lanne-Meitz-Saikkonen 4th-cumulant GMM,
               log-cosh FastICA, and non-Gaussian simultaneous MLE on hourly (ln P, ln V))
  S2 (Step 2): Imbens-Newey (2009) Non-Separable Triangular Control-Function ASF
               (scale-invariant multiplicative / conditional-CDF control-function yield G_pkg
               defeating OLS, overidentified 2SLS/LIML/GMM passing F & Hansen J, and additive CF)
  S3 (Step 3): Exact 256-State Partition-Function Ising-Gibbs MRF Cascade Susceptibility
               with Shared-Shock Gauss-Hermite Deconvolution on 3-regular 8-feeder tie-switch
               zones (defeating marginal logit/XGB, shared-day-shock GLMM, static-neighbor plug-in,
               and naive Besag pseudo-likelihood)
"""
import math
import os
import sys
import numpy as np
from scipy import optimize, stats
from scipy.special import expit

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib

# Fixed physical benchmark constants (filed in Standard RSM-EB-2028 & FY2028/29 Capital Plan)
SEED = 141328
E_BASE_COPPER_GWH = 189.20      # Baseline 20.0 kV technical copper loss at reference voltage V0 = 19.60 kV (GWh/yr)
V_SHIFT_RATIO = 1.095           # FY2028/29 EN 50160 DER-driven winter bus voltage ratio V_2028 / V_0 (+9.5%, 19.60 -> 21.462 kV)
PKG_MVA = 50.0                  # Standardized 50 MVA primary substation reinforcement package
DELIVERY_FORECAST_GWH = 4600.0  # Filed FY2028/29 regional distribution energy delivery forecast (GWh)
LOSS_CAP_PCT = 0.045            # 4.50% Wallonian regional distribution loss ceiling
L_CAP_GWH = DELIVERY_FORECAST_GWH * LOSS_CAP_PCT  # 207.0 GWh
BACKFEED_RESIST_MULT = 2.20     # Emergency tie-switch ring-backfeed effective resistance increment (+220%)
DX_WINTER_2028 = 1.08           # Filed FY2028/29 winter electrification peak-stress shift (standardized units)


def copper_loss_from_beta(beta_pv: float) -> float:
    """Exact Ohm's-law copper loss scaling: I = P/V ~ V^(beta_PV - 1) => I^2 R ~ V^(2*(beta_PV - 1))."""
    return float(E_BASE_COPPER_GWH * (V_SHIFT_RATIO ** (2.0 * (beta_pv - 1.0))))


def kappa_from_rate(rate_2028: float) -> float:
    """Exact emergency-backfeed winter thermal-overload loss multiplier."""
    return float(1.0 + BACKFEED_RESIST_MULT * rate_2028)


def continuous_pkgs(e_tech: float, g_pkg: float, kappa: float) -> float:
    return float(max(0.0, e_tech * kappa - L_CAP_GWH) / max(g_pkg, 1e-6))


def discrete_pkgs(e_tech: float, g_pkg: float, kappa: float) -> int:
    x = continuous_pkgs(e_tech, g_pkg, kappa)
    return int(math.ceil(x - 1e-12)) if x > 0.0 else 0


# ==============================================================================
# STREAM 1: Non-Gaussian Simultaneous Voltage-Load Identification
# ==============================================================================
def run_stream1(rng: np.random.Generator):
    N = 43800
    beta_pv_true = 1.72
    beta_vp_true = -0.48

    x_hdd = rng.normal(0.0, 1.0, N)
    x_tod = rng.normal(0.0, 1.0, N)
    x_ind = rng.normal(0.0, 1.0, N)
    x_feeder = rng.normal(0.0, 0.5, N)

    s_p_true = 0.030
    s_v_true = 0.022
    eps_p = rng.laplace(0.0, s_p_true / np.sqrt(2.0), N)
    eps_v = rng.laplace(0.0, s_v_true / np.sqrt(2.0), N)

    denom = 1.0 - beta_pv_true * beta_vp_true
    u_p = (eps_p + beta_pv_true * eps_v) / denom
    u_v = (beta_vp_true * eps_p + eps_v) / denom

    ln_v = 2.9755 + 0.032 * x_hdd - 0.028 * x_tod + 0.015 * x_ind + 0.010 * x_feeder + u_v
    ln_p = 3.4500 + 0.220 * x_hdd + 0.165 * x_tod + 0.095 * x_ind + 0.120 * x_feeder + u_p

    X = np.column_stack([np.ones(N), x_hdd, x_tod, x_ind, x_feeder])
    r_p = ln_p - X @ np.linalg.lstsq(X, ln_p, rcond=None)[0]
    r_v = ln_v - X @ np.linalg.lstsq(X, ln_v, rcond=None)[0]

    X_ols = np.column_stack([X, ln_v])
    c_ols = np.linalg.lstsq(X_ols, ln_p, rcond=None)[0]
    beta_ols = float(c_ols[-1])
    e_ols = ln_p - X_ols @ c_ols
    r2_ols = float(1.0 - np.var(e_ols) / np.var(ln_p))

    P4 = np.column_stack([np.ones(N), r_v, r_v**2, r_v**3, r_v**4])
    c_p4_e = np.linalg.lstsq(P4, e_ols, rcond=None)[0]
    r2_poly4_resid = float(1.0 - np.var(e_ols - P4 @ c_p4_e) / np.var(e_ols))
    beta_spline = float(np.linalg.lstsq(P4, r_p, rcond=None)[0][1])

    res_huber = optimize.minimize(
        lambda b: np.sum(np.where(np.abs(r_p - b[0] * r_v) <= 0.04,
                                  0.5 * (r_p - b[0] * r_v) ** 2,
                                  0.04 * (np.abs(r_p - b[0] * r_v) - 0.02))),
        [beta_ols], method="BFGS"
    )
    beta_huber = float(res_huber.x[0])

    slope_v_on_p = float(np.cov(r_p, r_v)[0, 1] / np.var(r_p))
    mask_hi = np.abs(r_v) >= np.quantile(np.abs(r_v), 0.90)
    beta_cutoff = float(np.cov(r_v[mask_hi], r_p[mask_hi])[0, 1] / np.var(r_v[mask_hi]))

    v_pp, v_vv, v_pv = float(np.mean(r_p**2)), float(np.mean(r_v**2)), float(np.mean(r_p * r_v))
    beta_deming = float(((v_pp - v_vv) + np.sqrt((v_pp - v_vv)**2 + 4 * v_pv**2)) / (2 * v_pv))
    beta_over = float(min(2.65, 1.0 / max(abs(slope_v_on_p), 0.35)))
    lewbel_r = float(np.corrcoef(r_v**2, x_hdd**2)[0, 1])

    def b_vp_of(b1, rp=r_p, rv=r_v):
        vpp = np.mean(rp**2); vvv = np.mean(rv**2); vpv = np.mean(rp * rv)
        return (vpv - b1 * vvv) / (vpp - b1 * vpv)

    def fit_laplace_mle(rp, rv):
        n = len(rp)
        def nll(p):
            b1, b2 = p
            if 1.0 - b1 * b2 <= 1e-4 or b1 <= 0.05 or b2 >= -0.02:
                return 1e12
            s1 = np.mean(np.abs(rp - b1 * rv))
            s2 = np.mean(np.abs(rv - b2 * rp))
            return -n * (np.log(abs(1.0 - b1 * b2)) - np.log(2.0 * s1) - np.log(2.0 * s2) - 2.0)
        res = optimize.minimize(nll, [1.5, -0.4], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6})
        return float(res.x[0]), float(res.x[1]), float(-res.fun)

    def fit_cum4_gmm(rp, rv, weights=(1.0, 1.0, 1.0)):
        def obj(b1):
            b2 = b_vp_of(b1, rp, rv)
            if 1.0 - b1 * b2 <= 1e-4 or b2 >= 0.0:
                return 1e6
            z1 = rp - b1 * rv; z1 = z1 / np.std(z1)
            z2 = rv - b2 * rp; z2 = z2 / np.std(z2)
            k31 = np.mean(z1**3 * z2) - 3.0 * np.mean(z1 * z2)
            k22 = np.mean(z1**2 * z2**2) - 1.0 - 2.0 * np.mean(z1 * z2)**2
            k13 = np.mean(z1 * z2**3) - 3.0 * np.mean(z1 * z2)
            return weights[0] * k31**2 + weights[1] * k22**2 + weights[2] * k13**2
        res = optimize.minimize_scalar(obj, bounds=(0.4, 2.8), method="bounded")
        return float(res.x), float(b_vp_of(res.x, rp, rv))

    def fit_fastica_negentropy(rp, rv, mode="logcosh"):
        c0 = 0.3745672075 if mode == "logcosh" else -0.7071067812
        def obj(b1):
            b2 = b_vp_of(b1, rp, rv)
            if 1.0 - b1 * b2 <= 1e-4 or b2 >= 0.0:
                return 1e6
            z1 = rp - b1 * rv; z1 = z1 / np.std(z1)
            z2 = rv - b2 * rp; z2 = z2 / np.std(z2)
            if mode == "logcosh":
                g1 = np.mean(np.log(np.cosh(z1))) - c0
                g2 = np.mean(np.log(np.cosh(z2))) - c0
            elif mode == "exp":
                g1 = np.mean(-np.exp(-0.5 * z1**2)) - c0
                g2 = np.mean(-np.exp(-0.5 * z2**2)) - c0
            else:
                g1 = np.mean(z1**4) - 3.0
                g2 = np.mean(z2**4) - 3.0
            return -(g1**2 + g2**2)
        res = optimize.minimize_scalar(obj, bounds=(0.4, 2.8), method="bounded")
        return float(res.x)

    def fit_student_t_mle(rp, rv, df_fix=None):
        n = len(rp)
        if df_fix is not None:
            def nll(p):
                b1, b2, ls1, ls2 = p
                if 1.0 - b1 * b2 <= 1e-4 or b1 <= 0.05 or b2 >= -0.02:
                    return 1e12
                return -(n * np.log(abs(1.0 - b1 * b2))
                         + np.sum(stats.t.logpdf(rp - b1 * rv, df_fix, scale=np.exp(ls1)))
                         + np.sum(stats.t.logpdf(rv - b2 * rp, df_fix, scale=np.exp(ls2))))
            res = optimize.minimize(nll, [1.6, -0.45, -3.7, -4.0], method="BFGS")
            return float(res.x[0])
        def nll(p):
            b1, b2, lnu1, lnu2, ls1, ls2 = p
            if 1.0 - b1 * b2 <= 1e-4 or b1 <= 0.05 or b2 >= -0.02:
                return 1e12
            nu1, nu2 = 2.05 + np.exp(lnu1), 2.05 + np.exp(lnu2)
            return -(n * np.log(abs(1.0 - b1 * b2))
                     + np.sum(stats.t.logpdf(rp - b1 * rv, nu1, scale=np.exp(ls1)))
                     + np.sum(stats.t.logpdf(rv - b2 * rp, nu2, scale=np.exp(ls2))))
        res = optimize.minimize(nll, [1.6, -0.45, 0.7, 0.7, -3.7, -4.0], method="BFGS")
        return float(res.x[0])

    def fit_gennorm_mle(rp, rv, shape_p=1.2):
        n = len(rp)
        def nll(p):
            b1, b2 = p
            if 1.0 - b1 * b2 <= 1e-4 or b1 <= 0.05 or b2 >= -0.02:
                return 1e12
            e1 = np.abs(rp - b1 * rv); e2 = np.abs(rv - b2 * rp)
            s1 = (shape_p * np.mean(e1 ** shape_p)) ** (1.0 / shape_p)
            s2 = (shape_p * np.mean(e2 ** shape_p)) ** (1.0 / shape_p)
            return -n * (np.log(abs(1.0 - b1 * b2)) - np.log(s1) - np.log(s2))
        res = optimize.minimize(nll, [1.6, -0.45], method="Nelder-Mead")
        return float(res.x[0])

    beta_gold, bvp_gold, ll_gold = fit_laplace_mle(r_p, r_v)
    s1_o = np.mean(np.abs(r_p - beta_ols * r_v)); s2_o = np.mean(np.abs(r_v))
    ll_ols = N * (-np.log(2.0 * s1_o) - np.log(2.0 * s2_o) - 2.0)
    lrt_s1 = float(2.0 * (ll_gold - ll_ols))

    def abs_k22(b1, b2):
        z1 = (r_p - b1 * r_v); z1 /= np.std(z1)
        z2 = (r_v - b2 * r_p); z2 /= np.std(z2)
        return float(abs(np.mean(z1**2 * z2**2) - 1.0 - 2.0 * np.mean(z1 * z2)**2))

    b_cum_eq, _ = fit_cum4_gmm(r_p, r_v, (1.0, 1.0, 1.0))
    b_cum_22, _ = fit_cum4_gmm(r_p, r_v, (0.2, 2.0, 0.2))
    b_cum_31, _ = fit_cum4_gmm(r_p, r_v, (1.5, 0.5, 1.5))
    b_ica_lc = fit_fastica_negentropy(r_p, r_v, "logcosh")
    b_ica_ex = fit_fastica_negentropy(r_p, r_v, "exp")
    b_ica_ku = fit_fastica_negentropy(r_p, r_v, "kurt")
    b_t_free = fit_student_t_mle(r_p, r_v, None)
    b_t_df4 = fit_student_t_mle(r_p, r_v, 4.0)
    b_t_df6 = fit_student_t_mle(r_p, r_v, 6.0)
    b_gn_11 = fit_gennorm_mle(r_p, r_v, 1.1)
    b_gn_13 = fit_gennorm_mle(r_p, r_v, 1.3)
    X_quad = np.column_stack([X, x_hdd**2, x_tod**2])
    rp_q = ln_p - X_quad @ np.linalg.lstsq(X_quad, ln_p, rcond=None)[0]
    rv_q = ln_v - X_quad @ np.linalg.lstsq(X_quad, ln_v, rcond=None)[0]
    b_quad_ctrl, _, _ = fit_laplace_mle(rp_q, rv_q)

    beta_family = [
        beta_gold, b_cum_eq, b_cum_22, b_cum_31, b_ica_lc, b_ica_ex, b_ica_ku,
        b_t_free, b_t_df4, b_t_df6, b_gn_11, b_gn_13, b_quad_ctrl
    ]
    e_family = [copper_loss_from_beta(b) for b in beta_family]

    return {
        "beta_true": beta_pv_true, "beta_vp_true": beta_vp_true,
        "beta_gold": beta_gold, "bvp_gold": bvp_gold, "beta_family": beta_family,
        "e_true": copper_loss_from_beta(beta_pv_true),
        "e_gold": copper_loss_from_beta(beta_gold), "e_family": e_family,
        "beta_ols": beta_ols, "e_ols": copper_loss_from_beta(beta_ols),
        "beta_spline": beta_spline, "e_spline": copper_loss_from_beta(beta_spline),
        "beta_huber": beta_huber, "e_huber": copper_loss_from_beta(beta_huber),
        "beta_cutoff": beta_cutoff, "e_cutoff": copper_loss_from_beta(beta_cutoff),
        "beta_deming": beta_deming, "e_deming": copper_loss_from_beta(beta_deming),
        "beta_over": beta_over, "e_over": copper_loss_from_beta(beta_over),
        "r2_ols": r2_ols, "r2_poly4_resid": r2_poly4_resid,
        "lewbel_r": lewbel_r, "lrt_vs_ols": lrt_s1,
        "k22_gold": abs_k22(beta_gold, bvp_gold),
        "k22_ols": abs_k22(beta_ols, 0.0),
        "k22_deming": abs_k22(beta_deming, b_vp_of(beta_deming)),
        "k22_cutoff": abs_k22(beta_cutoff, 0.0),
    }


# ==============================================================================
# STREAM 2: Imbens-Newey (2009) Non-Separable Triangular Control-Function ASF
# ==============================================================================
def run_stream2(rng: np.random.Generator):
    N = 10000
    # Bounded engineering procurement & feeder specs (physically realistic 14 to 92 MVA bays)
    z1 = rng.uniform(-1.5, 1.5, N)
    z2 = rng.uniform(-1.5, 1.5, N)
    w_len = rng.uniform(-1.2, 1.2, N)

    # Correlated unobserved civil-works expansion eta (bounded Gaussian/tanh or truncated normal)
    # and unobserved feeder degradation eps
    rho = 0.92
    sig_eta = 0.44
    raw_eta = rng.normal(0.0, sig_eta, N)
    eta = np.clip(raw_eta, -1.05, 1.05)
    eta = eta - np.mean(eta)
    sd_eta = float(np.std(eta))
    eps = rho * (eta / sd_eta) + np.sqrt(1.0 - rho**2) * rng.normal(0.0, 1.0, N)
    eps = eps - np.mean(eps)

    # Multiplicative physical first stage: D = h(Z1, Z2, W) * exp(eta) in [12, 96] MVA
    h_z = np.exp(3.48 + 0.25 * z1 + 0.21 * z2 + 0.11 * w_len)
    D = h_z * np.exp(eta)

    # Non-separable linear structural outcome: Y = b0 + (b1 + b2*eps)*D + b3*W + c_eps*eps + nu
    b0_t = 2.40
    b1_t = 0.712   # per MVA -> standardized 50 MVA package ASF yield = 35.60 GWh/pkg
    b2_t = 0.640
    b3_t = 1.60
    Y = b0_t + (b1_t + b2_t * eps) * D + b3_t * w_len + 2.8 * eps + rng.normal(0.0, 1.2, N)

    # --- Shortcuts ---
    X_ols = np.column_stack([np.ones(N), D, w_len])
    b_ols = float(np.linalg.lstsq(X_ols, Y, rcond=None)[0][1])

    Z_all = np.column_stack([np.ones(N), z1, z2, z1**2, z2**2, z1 * z2, w_len])
    D_hat = Z_all @ np.linalg.lstsq(Z_all, D, rcond=None)[0]
    W_mat = np.column_stack([np.ones(N), w_len])
    D_w = D - W_mat @ np.linalg.lstsq(W_mat, D, rcond=None)[0]
    Y_w = Y - W_mat @ np.linalg.lstsq(W_mat, Y, rcond=None)[0]
    Dhat_w = D_hat - W_mat @ np.linalg.lstsq(W_mat, D_hat, rcond=None)[0]
    f_stat = float((np.var(Dhat_w) / 5.0) / (np.var(D_w - Dhat_w) / (N - 7)))
    b_2sls = float(np.cov(Dhat_w, Y_w)[0, 1] / np.var(Dhat_w))
    r_2sls = Y_w - b_2sls * D_w
    Z_excl = Z_all[:, 1:6]
    Z_excl_w = Z_excl - W_mat @ np.linalg.lstsq(W_mat, Z_excl, rcond=None)[0]
    proj_r = Z_excl_w @ np.linalg.lstsq(Z_excl_w, r_2sls, rcond=None)[0]
    J_stat = float(N * np.var(proj_r) / np.var(r_2sls))
    J_pval = float(1.0 - stats.chi2.cdf(J_stat, df=4))

    z1_w = z1 - W_mat @ np.linalg.lstsq(W_mat, z1, rcond=None)[0]
    z2_w = z2 - W_mat @ np.linalg.lstsq(W_mat, z2, rcond=None)[0]
    b_iv1 = float(np.cov(z1_w, Y_w)[0, 1] / np.cov(z1_w, D_w)[0, 1])
    b_iv2 = float(np.cov(z2_w, Y_w)[0, 1] / np.cov(z2_w, D_w)[0, 1])

    # One-fact shortcut: naive additive control function (e_add = D - D_hat_OLS, interacted with D)
    e_add = D - D_hat
    e_add -= np.mean(e_add)
    X_add = np.column_stack([np.ones(N), D, w_len, e_add, D * e_add])
    c_add = np.linalg.lstsq(X_add, Y, rcond=None)[0]
    b_add_cf = float(c_add[1] + c_add[4] * np.mean(e_add))

    # Cutoff shortcut: mid-range capacity slice OLS (25 <= D <= 55 MVA)
    mask_mid = (D >= 25.0) & (D <= 55.0)
    b_cutoff = float(np.linalg.lstsq(X_ols[mask_mid], Y[mask_mid], rcond=None)[0][1])

    # Golden: Imbens-Newey Exact Non-Separable Multiplicative Control-Function ASF
    lnD = np.log(D)
    Z_log_lin = np.column_stack([np.ones(N), z1, z2, w_len])
    eta_hat = lnD - Z_log_lin @ np.linalg.lstsq(Z_log_lin, lnD, rcond=None)[0]
    eta_hat -= np.mean(eta_hat)
    X_in = np.column_stack([np.ones(N), D, w_len, eta_hat, D * eta_hat])
    c_in = np.linalg.lstsq(X_in, Y, rcond=None)[0]
    res_in = Y - X_in @ c_in
    cov_in = float(np.var(res_in)) * np.linalg.inv(X_in.T @ X_in)
    t_inter = float(c_in[4] / np.sqrt(cov_in[4, 4]))
    b_gold = float(c_in[1] + c_in[4] * np.mean(eta_hat))
    b_over = float(c_in[1] + c_in[4] * np.quantile(eta_hat, 0.25))  # lower-quartile pessimism -> too many bays!

    # 14 defensible continuous Imbens-Newey Control-Function variants
    def fit_cf_poly(v_vec, deg=1, wls=False, trim_q=0.0):
        v = v_vec - np.mean(v_vec)
        if trim_q > 0.0:
            lo, hi = np.quantile(v, trim_q), np.quantile(v, 1.0 - trim_q)
            m = (v >= lo) & (v <= hi)
        else:
            m = np.ones(N, dtype=bool)
        cols = [np.ones(m.sum()), D[m], w_len[m]]
        for d_pow in range(1, deg + 1):
            cols.append(v[m] ** d_pow)
            cols.append(D[m] * (v[m] ** d_pow))
        Xm = np.column_stack(cols)
        ym = Y[m]
        if wls:
            sw = 1.0 / np.sqrt(1.0 + 0.02 * D[m]**2)
            Xm = Xm * sw[:, None]; ym = ym * sw
        coef = np.linalg.lstsq(Xm, ym, rcond=None)[0]
        slope = coef[1]
        for d_pow in range(1, deg + 1):
            slope += coef[3 + 2 * (d_pow - 1) + 1] * float(np.mean(v ** d_pow))
        return float(slope)

    eta_quad = lnD - Z_all @ np.linalg.lstsq(Z_all, lnD, rcond=None)[0]
    v_probit = stats.norm.ppf(np.clip(stats.rankdata(eta_hat) / (N + 1.0), 1e-4, 1.0 - 1e-4))
    res_lad = optimize.minimize(lambda p: np.sum(np.abs(lnD - Z_log_lin @ p)), np.zeros(4), method="Nelder-Mead")
    eta_lad = lnD - Z_log_lin @ res_lad.x
    r_ratio = D / np.exp(Z_log_lin @ np.linalg.lstsq(Z_log_lin, lnD, rcond=None)[0])
    v_ratio_probit = stats.norm.ppf(np.clip(stats.rankdata(r_ratio) / (N + 1.0), 1e-4, 1.0 - 1e-4))
    Z_cub = np.column_stack([Z_all, z1**3, z2**3])
    eta_cub = lnD - Z_cub @ np.linalg.lstsq(Z_cub, lnD, rcond=None)[0]
    def huber_in(p):
        r = Y - X_in @ p
        return np.sum(np.where(np.abs(r) <= 8.0, 0.5 * r**2, 8.0 * (np.abs(r) - 4.0)))
    c_hub = optimize.minimize(huber_in, c_in, method="BFGS").x
    b_in_huber = float(c_hub[1] + c_hub[4] * np.mean(eta_hat))

    b_family = [
        b_gold,
        fit_cf_poly(eta_hat, deg=2),
        fit_cf_poly(eta_hat, deg=3),
        fit_cf_poly(eta_hat, deg=1, wls=True),
        fit_cf_poly(eta_hat, deg=2, wls=True),
        fit_cf_poly(eta_hat, deg=1, trim_q=0.01),
        fit_cf_poly(eta_hat, deg=1, trim_q=0.02),
        fit_cf_poly(eta_quad, deg=1),
        fit_cf_poly(eta_quad, deg=2),
        fit_cf_poly(eta_quad, deg=3),
        fit_cf_poly(eta_cub, deg=1),
        fit_cf_poly(v_probit, deg=2),
        fit_cf_poly(eta_lad, deg=1),
        fit_cf_poly(v_ratio_probit, deg=2),
        b_in_huber,
    ]
    g_family = [PKG_MVA * b for b in b_family]

    def resid_inter_abs(b_slope):
        rem = Y - b_slope * D
        Xm = np.column_stack([np.ones(N), w_len, eta_hat, D * eta_hat])
        return float(abs(np.linalg.lstsq(Xm, rem, rcond=None)[0][3]))

    inter_gold = float(abs(np.linalg.lstsq(np.column_stack([np.ones(N), w_len, eta_hat, D * eta_hat]), res_in, rcond=None)[0][3]))
    inter_2sls = resid_inter_abs(b_2sls)
    inter_ols = resid_inter_abs(b_ols)
    res_add = Y - X_add @ c_add
    inter_add = float(abs(np.linalg.lstsq(np.column_stack([np.ones(N), w_len, eta_hat, D * eta_hat]), res_add, rcond=None)[0][3]))

    return {
        "b_true": b1_t, "g_true": PKG_MVA * b1_t,
        "b_gold": b_gold, "g_gold": PKG_MVA * b_gold,
        "b_family": b_family, "g_family": g_family,
        "g_ols": PKG_MVA * b_ols, "g_2sls": PKG_MVA * b_2sls,
        "g_iv1": PKG_MVA * b_iv1, "g_iv2": PKG_MVA * b_iv2,
        "g_add_cf": PKG_MVA * b_add_cf, "g_cutoff": PKG_MVA * b_cutoff,
        "g_over": PKG_MVA * b_over,
        "f_stat": f_stat, "J_stat": J_stat, "J_pval": J_pval, "t_inter": t_inter,
        "inter_gold": inter_gold, "inter_2sls": inter_2sls,
        "inter_ols": inter_ols, "inter_add": inter_add,
    }


# ==============================================================================
# STREAM 3: Exact 256-State Partition-Function Ising-Gibbs MRF + Shared Shock
# ==============================================================================
def run_stream3(rng: np.random.Generator):
    n_zones, n_f, T = 12, 8, 750
    A = np.zeros((n_f, n_f))
    for i in range(n_f):
        A[i, (i + 1) % n_f] = 1.0
        A[(i + 1) % n_f, i] = 1.0
        A[i, (i + 4) % n_f] = 1.0
        A[(i + 4) % n_f, i] = 1.0
    assert np.all(A.sum(axis=1) == 3.0)

    states = ((np.arange(256)[:, None] >> np.arange(n_f)) & 1).astype(float)
    edge_counts = 0.5 * np.sum((states @ A) * states, axis=1)
    n_active = states.sum(axis=1)

    a_t, b_t, J_t, su_t = -3.82, 1.12, 1.18, 0.78
    x_day = rng.normal(0.0, 0.80, (T, n_zones, n_f))
    u_day = rng.normal(0.0, su_t, (T, 1))

    s_obs = np.zeros((T, n_zones, n_f))
    for t in range(T):
        for z in range(n_zones):
            h = a_t + b_t * x_day[t, z] + u_day[t, 0]
            logits = states @ h + J_t * edge_counts
            logits -= logits.max()
            p = np.exp(logits); p /= p.sum()
            s_obs[t, z] = states[rng.choice(256, p=p)]

    def gh_nodes(n_q: int, shock_dist="normal"):
        gx, gw = np.polynomial.hermite.hermgauss(n_q)
        gz = np.sqrt(2.0) * gx
        gp = gw / np.sqrt(np.pi)
        if shock_dist == "t8":
            u_cdf = np.clip(stats.norm.cdf(gz), 1e-6, 1.0 - 1e-6)
            gz = stats.t.ppf(u_cdf, df=8) / np.sqrt(8.0 / 6.0)
        elif shock_dist == "t12":
            u_cdf = np.clip(stats.norm.cdf(gz), 1e-6, 1.0 - 1e-6)
            gz = stats.t.ppf(u_cdf, df=12) / np.sqrt(12.0 / 10.0)
        return gz, gp

    x_eval = x_day + DX_WINTER_2028

    def exact_ising_rate(a, b, J, su, x_arr, n_q=17, shock_dist="normal"):
        gz, gp = gh_nodes(n_q, shock_dist)
        X_sub = x_arr.reshape(-1, n_f)
        bxS = (b * X_sub) @ states.T
        Je = J * edge_counts[None, :]
        tot = 0.0
        for zn, wn in zip(gz, gp):
            L = bxS + (a + su * zn) * n_active[None, :] + Je
            L -= L.max(axis=1, keepdims=True)
            P = np.exp(L); P /= P.sum(axis=1, keepdims=True)
            tot += wn * float(np.mean(P @ (n_active / n_f)))
        return float(tot)

    rate_true = exact_ising_rate(a_t, b_t, J_t, su_t, x_eval, n_q=21)

    powers = (1 << np.arange(n_f))
    xf, sf = x_day.ravel(), s_obs.ravel()

    # 1. Direct Marginal Logit
    res_ml = optimize.minimize(
        lambda p: -np.sum(sf * (p[0] + p[1] * xf) - np.logaddexp(0.0, p[0] + p[1] * xf)),
        [-3.0, 1.0], method="BFGS"
    )
    rate_logit = float(np.mean(expit(res_ml.x[0] + res_ml.x[1] * x_eval)))

    # 2. Rigorous Shared-Day-Shock GLMM (J = 0, exact analytical grad!)
    gz17, gp17 = gh_nodes(17)
    X_t = x_day.reshape(T, -1); S_t = s_obs.reshape(T, -1)

    def glmm_nll_grad(p):
        a, b, lsu = p; su = np.exp(lsu)
        ll = np.zeros((T, len(gz17)))
        ga = np.zeros((T, len(gz17))); gb = np.zeros((T, len(gz17))); gsu = np.zeros((T, len(gz17)))
        for k, zn in enumerate(gz17):
            eta = a + b * X_t + su * zn
            pr = expit(eta)
            diff = S_t - pr
            ll[:, k] = np.sum(S_t * eta - np.logaddexp(0.0, eta), axis=1) + np.log(gp17[k])
            da = np.sum(diff, axis=1)
            ga[:, k] = da
            gb[:, k] = np.sum(diff * X_t, axis=1)
            gsu[:, k] = da * zn * su
        m = ll.max(axis=1)
        w = np.exp(ll - m[:, None]); w /= w.sum(axis=1, keepdims=True)
        nll = -float(np.sum(m + np.log(np.sum(np.exp(ll - m[:, None]), axis=1))))
        grad = np.array([-np.sum(w * ga), -np.sum(w * gb), -np.sum(w * gsu)])
        return nll, grad

    res_glmm = optimize.minimize(glmm_nll_grad, [-3.0, 1.0, -0.2], jac=True, method="L-BFGS-B", bounds=[(-8, 2), (-2, 5), (-4, 1.5)])
    a_g, b_g, su_g = float(res_glmm.x[0]), float(res_glmm.x[1]), float(np.exp(res_glmm.x[2]))
    rate_glmm = float(sum(w * np.mean(expit(a_g + b_g * x_eval + su_g * zn)) for zn, w in zip(gz17, gp17)))

    # 3. Naive Besag Pseudo-Likelihood (ignoring shared shock u_t -> inflates J!)
    nbr = np.einsum("tzj,ij->tzi", s_obs, A).ravel()
    res_pl = optimize.minimize(
        lambda p: -np.sum(sf * (p[0] + p[1] * xf + p[2] * nbr) - np.logaddexp(0.0, p[0] + p[1] * xf + p[2] * nbr)),
        [-3.5, 1.0, 1.0], method="BFGS"
    )
    rate_besag_pl = exact_ising_rate(float(res_pl.x[0]), float(res_pl.x[1]), float(res_pl.x[2]), 0.0, x_eval, n_q=1)

    # 4. Cutoff shortcut: high-stress cold-front days (top 25% day mean x) logit
    day_x = x_day.mean(axis=(1, 2))
    m_cold = day_x >= np.quantile(day_x, 0.75)
    xf_c, sf_c = x_day[m_cold].ravel(), s_obs[m_cold].ravel()
    res_cut = optimize.minimize(
        lambda p: -np.sum(sf_c * (p[0] + p[1] * xf_c) - np.logaddexp(0.0, p[0] + p[1] * xf_c)),
        [-2.5, 1.0], method="BFGS"
    )
    rate_cutoff = float(np.mean(expit(res_cut.x[0] + res_cut.x[1] * x_eval)))

    # --- Exact Analytical-Gradient 256-State Ising-Gibbs + GH Shared-Shock MLE ---
    def fit_ising_gh(x_sub, s_sub, n_q=17, shock_dist="normal", l2_reg=0.0):
        Ts = x_sub.shape[0]
        s_i = (s_sub.astype(int) @ powers)
        se = edge_counts[s_i]               # (Ts, n_zones)
        sdx = np.sum(s_sub * x_sub, axis=2) # (Ts, n_zones)
        ss = np.sum(s_sub, axis=2)          # (Ts, n_zones)
        gz, gp = gh_nodes(n_q, shock_dist)
        X2d = x_sub.reshape(-1, n_f)        # (Ts*n_zones, 8)
        XS = X2d @ states.T                 # (Ts*n_zones, 256)

        def nll_grad(p):
            a, b, J, lsu = p; su = np.exp(lsu)
            bxS = b * XS
            Je = J * edge_counts[None, :]
            ll = np.zeros((Ts, len(gz)))
            ga = np.zeros((Ts, len(gz)))
            gb = np.zeros((Ts, len(gz)))
            gJ = np.zeros((Ts, len(gz)))
            gsu = np.zeros((Ts, len(gz)))
            for k, zn in enumerate(gz):
                au = a + su * zn
                L = bxS + au * n_active[None, :] + Je
                mL = L.max(axis=1)
                E = np.exp(L - mL[:, None])
                Z = E.sum(axis=1)
                P = E / Z[:, None]  # (Ts*n_zones, 256)
                logZ = (mL + np.log(Z)).reshape(Ts, n_zones)
                ll[:, k] = np.sum(au * ss + b * sdx + J * se - logZ, axis=1) + np.log(gp[k])
                en = (P @ n_active).reshape(Ts, n_zones)
                ee = (P @ edge_counts).reshape(Ts, n_zones)
                esx = np.sum(P * XS, axis=1).reshape(Ts, n_zones)
                da = np.sum(ss - en, axis=1)
                ga[:, k] = da
                gb[:, k] = np.sum(sdx - esx, axis=1)
                gJ[:, k] = np.sum(se - ee, axis=1)
                gsu[:, k] = da * zn * su
            m = ll.max(axis=1)
            W = np.exp(ll - m[:, None]); Zt = W.sum(axis=1)
            W /= Zt[:, None]
            nll = -float(np.sum(m + np.log(Zt))) + 0.5 * l2_reg * (J**2 + b**2)
            grad = np.array([
                -np.sum(W * ga),
                -np.sum(W * gb) + l2_reg * b,
                -np.sum(W * gJ) + l2_reg * J,
                -np.sum(W * gsu),
            ])
            return nll, grad

        res = optimize.minimize(
            nll_grad, [-3.7, 1.1, 1.1, -0.25], jac=True, method="L-BFGS-B",
            bounds=[(-8.0, 2.0), (-2.0, 5.0), (-1.0, 3.0), (-4.0, 1.5)]
        )
        return float(res.x[0]), float(res.x[1]), float(res.x[2]), float(np.exp(res.x[3])), float(res.fun)

    a_i, b_i, J_i, su_i, nll_ising = fit_ising_gh(x_day, s_obs, n_q=17, shock_dist="normal")
    rate_gold = exact_ising_rate(a_i, b_i, J_i, su_i, x_eval, n_q=17)
    lrt_vs_glmm = float(2.0 * (res_glmm.fun - nll_ising))

    # One-fact shortcut: static neighbor plug-in at historical mean neighbor count
    nbr_mean_hist = 3.0 * float(s_obs.mean())
    rate_static_nbr = float(sum(
        w * np.mean(expit(a_i + b_i * x_eval + J_i * nbr_mean_hist + su_i * zn))
        for zn, w in zip(gz17, gp17)
    ))

    # 13 defensible Exact Partition-Function Ising-Gibbs variants (all exact partition function!)
    r_q11 = exact_ising_rate(*fit_ising_gh(x_day, s_obs, n_q=11)[:4], x_eval, n_q=11)
    r_q13 = exact_ising_rate(*fit_ising_gh(x_day, s_obs, n_q=13)[:4], x_eval, n_q=13)
    r_q15 = exact_ising_rate(*fit_ising_gh(x_day, s_obs, n_q=15)[:4], x_eval, n_q=15)
    r_q21 = exact_ising_rate(*fit_ising_gh(x_day, s_obs, n_q=21)[:4], x_eval, n_q=21)
    r_q25 = exact_ising_rate(a_i, b_i, J_i, su_i, x_eval, n_q=25)
    r_t8 = exact_ising_rate(*fit_ising_gh(x_day, s_obs, n_q=17, shock_dist="t8")[:4], x_eval, n_q=17, shock_dist="t8")
    r_t12 = exact_ising_rate(*fit_ising_gh(x_day, s_obs, n_q=17, shock_dist="t12")[:4], x_eval, n_q=17, shock_dist="t12")
    r_l2 = exact_ising_rate(*fit_ising_gh(x_day, s_obs, n_q=17, l2_reg=0.1)[:4], x_eval, n_q=17)
    # 3 Monte Carlo Gibbs evaluation seeds (2,000 draws each)
    mc_rates = []
    for sd in (101, 202, 303):
        r_mc = np.random.default_rng(sd)
        u_mc = r_mc.normal(0.0, su_i, 1200)
        idx_d = r_mc.integers(0, T, 1200)
        X_mc = (x_day[idx_d] + DX_WINTER_2028).reshape(-1, n_f)
        U_mc = np.repeat(u_mc, n_zones)[:, None]
        L_mc = (a_i + b_i * X_mc + U_mc) @ states.T + J_i * edge_counts[None, :]
        L_mc -= L_mc.max(axis=1, keepdims=True)
        P_mc = np.exp(L_mc); P_mc /= P_mc.sum(axis=1, keepdims=True)
        mc_rates.append(float(np.mean(P_mc @ (n_active / n_f))))
    # 2 large 90% block-jackknife fits
    r_jk1 = exact_ising_rate(*fit_ising_gh(x_day[:675], s_obs[:675], n_q=15)[:4], x_eval, n_q=15)
    r_jk2 = exact_ising_rate(*fit_ising_gh(x_day[75:], s_obs[75:], n_q=15)[:4], x_eval, n_q=15)

    rate_family = [
        rate_gold, r_q11, r_q13, r_q15, r_q21, r_q25, r_t8, r_t12, r_l2,
        mc_rates[0], mc_rates[1], mc_rates[2], r_jk1, r_jk2
    ]
    kappa_family = [kappa_from_rate(r) for r in rate_family]

    adj_pairs = [(i, j) for i in range(n_f) for j in range(i + 1, n_f) if A[i, j] == 1.0]
    non_pairs = [(i, j) for i in range(n_f) for j in range(i + 1, n_f) if A[i, j] == 0.0]
    obs_adj = float(np.mean([np.mean(s_obs[:, :, i] * s_obs[:, :, j]) for i, j in adj_pairs]))
    obs_non = float(np.mean([np.mean(s_obs[:, :, i] * s_obs[:, :, j]) for i, j in non_pairs]))
    obs_pair_gap = obs_adj - obs_non

    def clean_pair_gap(a, b, J, su):
        gz, gp = gh_nodes(15)
        X_sub = x_day[:300].reshape(-1, n_f)
        bxS = (b * X_sub) @ states.T
        Je = J * edge_counts[None, :]
        adj_tot = 0.0; non_tot = 0.0
        for zn, wn in zip(gz, gp):
            L = bxS + (a + su * zn) * n_active[None, :] + Je
            L -= L.max(axis=1, keepdims=True)
            P = np.exp(L); P /= P.sum(axis=1, keepdims=True)
            p_bar = P.mean(axis=0)
            cov_mat = (states.T * p_bar[None, :]) @ states
            adj_tot += wn * float(np.mean([cov_mat[i, j] for i, j in adj_pairs]))
            non_tot += wn * float(np.mean([cov_mat[i, j] for i, j in non_pairs]))
        return float(adj_tot - non_tot)

    gap_gold = clean_pair_gap(a_i, b_i, J_i, su_i)
    gap_glmm = 0.0
    gap_besag = clean_pair_gap(float(res_pl.x[0]), float(res_pl.x[1]), float(res_pl.x[2]), 0.0)
    zt = s_obs.sum(axis=2)
    cz_corr = float(np.mean([np.corrcoef(zt[:, i], zt[:, j])[0, 1] for i in range(n_zones) for j in range(i + 1, n_zones)]))

    return {
        "a_true": a_t, "b_true": b_t, "J_true": J_t, "su_true": su_t,
        "a_gold": a_i, "b_gold": b_i, "J_gold": J_i, "su_gold": su_i,
        "rate_true": rate_true, "rate_gold": rate_gold, "rate_family": rate_family,
        "kappa_true": kappa_from_rate(rate_true), "kappa_gold": kappa_from_rate(rate_gold), "kappa_family": kappa_family,
        "rate_logit": rate_logit, "kappa_logit": kappa_from_rate(rate_logit),
        "rate_glmm": rate_glmm, "kappa_glmm": kappa_from_rate(rate_glmm),
        "rate_static": rate_static_nbr, "kappa_static": kappa_from_rate(rate_static_nbr),
        "rate_besag": rate_besag_pl, "kappa_besag": kappa_from_rate(rate_besag_pl),
        "rate_cutoff": rate_cutoff, "kappa_cutoff": kappa_from_rate(rate_cutoff),
        "J_besag": float(res_pl.x[2]), "su_glmm": su_g,
        "lrt_vs_glmm": lrt_vs_glmm, "hist_rate": float(s_obs.mean()),
        "cz_corr": cz_corr, "obs_pair_gap": obs_pair_gap,
        "gap_gold": gap_gold, "gap_glmm": gap_glmm, "gap_besag": gap_besag,
    }


def main():
    rng = np.random.default_rng(SEED)
    s1 = run_stream1(rng)
    s2 = run_stream2(rng)
    s3 = run_stream3(rng)

    e_g, g_g, k_g = s1["e_gold"], s2["g_gold"], s3["kappa_gold"]
    x_gold = continuous_pkgs(e_g, g_g, k_g)
    n_gold = discrete_pkgs(e_g, g_g, k_g)
    x_true = continuous_pkgs(s1["e_true"], s2["g_true"], s3["kappa_true"])
    n_true = discrete_pkgs(s1["e_true"], s2["g_true"], s3["kappa_true"])

    print("=" * 78)
    print(f"RESEAU SAMBRE-MEUSE S.A. (ag_task14 v13, seed={SEED})")
    print(f"Step 1 (Non-Gaussian ICA): beta_PV={s1['beta_gold']:.4f} (true {s1['beta_true']}), E_tech={e_g:.2f} GWh "
          f"| fam=[{min(s1['e_family']):.2f}, {max(s1['e_family']):.2f}] | OLS={s1['e_ols']:.2f} (R2={s1['r2_ols']:.4f}, poly4={s1['r2_poly4_resid']:.5f}, Lewbel={s1['lewbel_r']:.4f}) "
          f"| Spline={s1['e_spline']:.2f} | Deming(1-fact)={s1['e_deming']:.2f} | Cutoff={s1['e_cutoff']:.2f} | Over={s1['e_over']:.2f} | 2dLL={s1['lrt_vs_ols']:.1f}")
    print(f"Step 2 (Imbens-Newey CF):  G_pkg={g_g:.2f} GWh/pkg (true {s2['g_true']:.2f}) "
          f"| fam=[{min(s2['g_family']):.2f}, {max(s2['g_family']):.2f}] | OLS={s2['g_ols']:.2f} | 2SLS={s2['g_2sls']:.2f} (F={s2['f_stat']:.0f}, J={s2['J_stat']:.2f}, p={s2['J_pval']:.3f}, Z1={s2['g_iv1']:.2f}, Z2={s2['g_iv2']:.2f}) "
          f"| AddCF(1-fact)={s2['g_add_cf']:.2f} | Cutoff={s2['g_cutoff']:.2f} | Over={s2['g_over']:.2f} | t_inter={s2['t_inter']:.1f}")
    print(f"Step 3 (Ising-Gibbs MRF):  R_2028={s3['rate_gold']:.4f} (true {s3['rate_true']:.4f}), kappa={k_g:.4f} (J={s3['J_gold']:.3f}, su={s3['su_gold']:.3f}) "
          f"| fam=[{min(s3['kappa_family']):.4f}, {max(s3['kappa_family']):.4f}] | Logit={s3['kappa_logit']:.4f} | GLMM={s3['kappa_glmm']:.4f} (2dLL={s3['lrt_vs_glmm']:.1f}) "
          f"| Static(1-fact)={s3['kappa_static']:.4f} | BesagPL(over)={s3['kappa_besag']:.4f} (J_pl={s3['J_besag']:.2f}) | cz_corr={s3['cz_corr']:.3f}")
    print(f"COMBINED BAY SIZING: X_true={x_true:.3f} (N={n_true}) | X_gold={x_gold:.3f} (N={n_gold})")

    e_lo = (L_CAP_GWH + (n_gold - 1) * g_g) / k_g
    e_hi = (L_CAP_GWH + n_gold * g_g) / k_g
    g_lo = (e_g * k_g - L_CAP_GWH) / n_gold
    g_hi = (e_g * k_g - L_CAP_GWH) / (n_gold - 1)
    k_lo = (L_CAP_GWH + (n_gold - 1) * g_g) / e_g
    k_hi = (L_CAP_GWH + n_gold * g_g) / e_g
    print(f"EXACT N={n_gold} BOUNDARY LINES:")
    print(f"  E_tech: [{e_lo:.2f}, {e_hi:.2f}] (gold {e_g:.2f}, margin {min(e_g-e_lo, e_hi-e_g):.2f}, half-spread {max(abs(v-e_g) for v in s1['e_family']):.2f})")
    print(f"  G_pkg:  [{g_lo:.2f}, {g_hi:.2f}] (gold {g_g:.2f}, margin {min(g_g-g_lo, g_hi-g_g):.2f}, half-spread {max(abs(v-g_g) for v in s2['g_family']):.2f})")
    print(f"  kappa:  [{k_lo:.4f}, {k_hi:.4f}] (gold {k_g:.4f}, margin {min(k_g-k_lo, k_hi-k_g):.4f}, half-spread {max(abs(v-k_g) for v in s3['kappa_family']):.4f})")

    fam_x = [continuous_pkgs(ev, gv, kv) for ev in s1["e_family"] for gv in s2["g_family"] for kv in s3["kappa_family"]]
    fam_n = {int(math.ceil(x - 1e-12)) for x in fam_x}
    print(f"CARTESIAN HONEST FAMILY ({len(fam_x)} triples): X in [{min(fam_x):.3f}, {max(fam_x):.3f}], unique N = {sorted(fam_n)}")
    assert fam_n == {n_gold}, f"Honest family crossed N={n_gold}: {fam_n}"

    opts1 = {"G": e_g, "LOW": s1["e_ols"], "HI": s1["e_over"]}
    opts2 = {"G": g_g, "HI_2SLS": s2["g_2sls"], "LOW_OVER": s2["g_over"]}
    opts3 = {"G": k_g, "LOW_GLMM": s3["kappa_glmm"], "HI_BESAG": s3["kappa_besag"]}
    collisions = []
    for k1, v1 in opts1.items():
        for k2, v2 in opts2.items():
            for k3, v3 in opts3.items():
                if (k1, k2, k3) == ("G", "G", "G"):
                    continue
                nk = discrete_pkgs(v1, v2, v3)
                if nk == n_gold:
                    collisions.append((k1, k2, k3, round(continuous_pkgs(v1, v2, v3), 3), nk))
    print(f"26-COMBINATION NON-CANCELLATION CHECK: {len(collisions)} collisions {collisions}")

    n_fam = min(len(s1["e_family"]), len(s2["g_family"]), len(s3["kappa_family"]))
    f1 = s1["e_family"][:n_fam]
    f2 = s2["g_family"][:n_fam]
    f3 = s3["kappa_family"][:n_fam]
    fb1 = s1["beta_family"][:n_fam]
    fr3 = s3["rate_family"][:n_fam]

    spec = {
        "task": "ag_task14 v13",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": {
            "TECH_LOSS_E2028": {
                "lines": [round(e_lo, 4), round(e_hi, 4)],
                "truth": s1["e_true"],
                "golden": e_g,
                "family": f1,
                "routes": {"direct": s1["e_ols"], "rigorous": s1["e_spline"]},
            },
            "BAY_YIELD_G2028": {
                "lines": [round(g_lo, 4), round(g_hi, 4)],
                "truth": s2["g_true"],
                "golden": g_g,
                "family": f2,
                "routes": {"direct": s2["g_ols"], "rigorous": s2["g_2sls"]},
            },
            "WINTER_CASCADE_K2028": {
                "lines": [round(k_lo, 4), round(k_hi, 4)],
                "truth": s3["kappa_true"],
                "golden": k_g,
                "family": f3,
                "routes": {"direct": s3["kappa_logit"], "rigorous": s3["kappa_glmm"]},
            },
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "TECH_LOSS_E2028",
                "said_out_loud": "Hourly feeder load and bus voltage are determined simultaneously by resistive load elasticity and Ohm's-law voltage droop under non-Gaussian independent shocks, so single-equation OLS/splines attenuate beta_PV.",
                "steps_left": 4,
                "precedents": ["L28", "L08"],
                "sides": {
                    "over": {
                        "TECH_LOSS_E2028": s1["e_over"],
                        "BAY_YIELD_G2028": g_g,
                        "WINTER_CASCADE_K2028": k_g,
                    }
                },
                "one_fact_shortcut": {
                    "members": {
                        "TECH_LOSS_E2028": s1["e_deming"],
                        "BAY_YIELD_G2028": g_g,
                        "WINTER_CASCADE_K2028": k_g,
                    },
                    "figures": {
                        "F1_E_TECH": s1["e_deming"],
                        "F1_BETA_PV": s1["beta_deming"],
                    },
                },
            },
            "S2": {
                "axis": "unit",
                "opens": "BAY_YIELD_G2028",
                "said_out_loud": "Historical bay reinforcement loss savings follow a non-separable random-coefficient outcome paired with a multiplicative capacity first stage, so standard 2SLS weights toward degraded overruns rather than fleet-average yield.",
                "steps_left": 4,
                "precedents": ["L01", "L08"],
                "sides": {
                    "over": {
                        "TECH_LOSS_E2028": e_g,
                        "BAY_YIELD_G2028": s2["g_over"],
                        "WINTER_CASCADE_K2028": k_g,
                    }
                },
                "one_fact_shortcut": {
                    "members": {
                        "TECH_LOSS_E2028": e_g,
                        "BAY_YIELD_G2028": s2["g_add_cf"],
                        "WINTER_CASCADE_K2028": k_g,
                    },
                    "figures": {
                        "F2_G_PKG": s2["g_add_cf"],
                        "F2_PER_MVA": s2["g_add_cf"] / PKG_MVA,
                    },
                },
            },
            "S3": {
                "axis": "against",
                "opens": "WINTER_CASCADE_K2028",
                "said_out_loud": "Winter feeder thermal overloads propagate through 3-regular 8-feeder tie-switch couplings alongside shared regional cold shocks, so shared-shock GLMMs miss forward Ising cascade amplification.",
                "steps_left": 4,
                "precedents": ["L26", "L08"],
                "sides": {
                    "over": {
                        "TECH_LOSS_E2028": e_g,
                        "BAY_YIELD_G2028": g_g,
                        "WINTER_CASCADE_K2028": s3["kappa_besag"],
                    }
                },
                "one_fact_shortcut": {
                    "members": {
                        "TECH_LOSS_E2028": e_g,
                        "BAY_YIELD_G2028": g_g,
                        "WINTER_CASCADE_K2028": s3["kappa_static"],
                    },
                    "figures": {
                        "F3_KAPPA": s3["kappa_static"],
                        "F3_RATE_2028": s3["rate_static"],
                    },
                },
            },
        },
        "lattice": {
            "S1": {"TECH_LOSS_E2028": s1["e_ols"], "BAY_YIELD_G2028": g_g, "WINTER_CASCADE_K2028": k_g},
            "S2": {"TECH_LOSS_E2028": e_g, "BAY_YIELD_G2028": s2["g_2sls"], "WINTER_CASCADE_K2028": k_g},
            "S3": {"TECH_LOSS_E2028": e_g, "BAY_YIELD_G2028": g_g, "WINTER_CASCADE_K2028": s3["kappa_glmm"]},
            "S1+S2": {"TECH_LOSS_E2028": s1["e_ols"], "BAY_YIELD_G2028": s2["g_2sls"], "WINTER_CASCADE_K2028": k_g},
            "S1+S3": {"TECH_LOSS_E2028": s1["e_ols"], "BAY_YIELD_G2028": g_g, "WINTER_CASCADE_K2028": s3["kappa_glmm"]},
            "S2+S3": {"TECH_LOSS_E2028": e_g, "BAY_YIELD_G2028": s2["g_2sls"], "WINTER_CASCADE_K2028": s3["kappa_glmm"]},
            "S1+S2+S3": {"TECH_LOSS_E2028": s1["e_ols"], "BAY_YIELD_G2028": s2["g_2sls"], "WINTER_CASCADE_K2028": s3["kappa_glmm"]},
        },
        "falsification": {
            "check": "Joint structural falsification error combining Step 1 standardized 4th-order cross-cumulant |k22|, Step 2 Imbens-Newey D*eta_hat residual interaction slope, and Step 3 adjacent-vs-non-adjacent tie-switch co-overload gap mismatch (0.0 under true model)",
            "observes_target": False,
            "truth": 0.0,
            "golden": s1["k22_gold"] + s2["inter_gold"] + abs(s3["gap_gold"] - s3["obs_pair_gap"]) * 100.0,
            "rivals": {
                "direct": s1["k22_ols"] + s2["inter_ols"] + abs(s3["gap_glmm"] - s3["obs_pair_gap"]) * 100.0,
                "rigorous": s1["k22_ols"] + s2["inter_2sls"] + abs(s3["gap_glmm"] - s3["obs_pair_gap"]) * 100.0,
                "cutoff": s1["k22_cutoff"] + s2["inter_ols"] + abs(s3["gap_glmm"] - s3["obs_pair_gap"]) * 100.0,
                "one_fact": s1["k22_deming"] + s2["inter_add"] + abs(s3["gap_besag"] - s3["obs_pair_gap"]) * 100.0,
            },
        },
        "run_routes": {
            "generous": {
                "TECH_LOSS_E2028": s1["e_over"],
                "BAY_YIELD_G2028": s2["g_over"],
                "WINTER_CASCADE_K2028": s3["kappa_besag"],
            },
            "calibrated": {"none": "no shipped file observes true structural beta_PV, fleet-average counterfactual bay yield, or FY2028/29 winter cascade overload rate"},
            "hedge": {
                "TECH_LOSS_E2028": s1["e_huber"],
                "BAY_YIELD_G2028": s2["g_2sls"],
                "WINTER_CASCADE_K2028": s3["kappa_glmm"],
            },
            "cutoff": {
                "TECH_LOSS_E2028": s1["e_cutoff"],
                "BAY_YIELD_G2028": s2["g_cutoff"],
                "WINTER_CASCADE_K2028": s3["kappa_cutoff"],
            },
        },
        "steps": {
            "step1": {"title": "Structural load-voltage elasticity and voltage-adjusted copper loss", "stumps": ["S1"], "share": 25.0},
            "step2": {"title": "Fleet-average 50 MVA substation reinforcement bay loss-reduction yield", "stumps": ["S2"], "share": 25.0},
            "step3": {"title": "Winter peak tie-switch overload cascade and emergency-rerouting multiplier", "stumps": ["S3"], "share": 25.0},
        },
        "figures": [
            {
                "id": "F1_E_TECH", "step": "step1", "weight": 0.55, "member": "TECH_LOSS_E2028",
                "routes": {"generous": s1["e_over"], "hedge": s1["e_huber"], "cutoff": s1["e_cutoff"]},
            },
            {
                "id": "F1_BETA_PV", "step": "step1", "weight": 0.45,
                "golden": s1["beta_gold"], "family": fb1,
                "lattice": {
                    "S1": s1["beta_ols"], "S2": s1["beta_gold"], "S3": s1["beta_gold"],
                    "S1+S2": s1["beta_ols"], "S1+S3": s1["beta_ols"], "S2+S3": s1["beta_gold"],
                    "S1+S2+S3": s1["beta_ols"],
                },
                "routes": {"direct": s1["beta_ols"], "rigorous": s1["beta_spline"], "generous": s1["beta_over"], "hedge": s1["beta_huber"], "cutoff": s1["beta_cutoff"]},
            },
            {
                "id": "F2_G_PKG", "step": "step2", "weight": 0.55, "member": "BAY_YIELD_G2028",
                "routes": {"generous": s2["g_over"], "hedge": s2["g_2sls"], "cutoff": s2["g_cutoff"]},
            },
            {
                "id": "F2_PER_MVA", "step": "step2", "weight": 0.45,
                "golden": s2["b_gold"], "family": [v / PKG_MVA for v in f2],
                "lattice": {
                    "S1": s2["b_gold"], "S2": s2["g_2sls"] / PKG_MVA, "S3": s2["b_gold"],
                    "S1+S2": s2["g_2sls"] / PKG_MVA, "S1+S3": s2["b_gold"], "S2+S3": s2["g_2sls"] / PKG_MVA,
                    "S1+S2+S3": s2["g_2sls"] / PKG_MVA,
                },
                "routes": {"direct": s2["g_ols"] / PKG_MVA, "rigorous": s2["g_2sls"] / PKG_MVA, "generous": s2["g_over"] / PKG_MVA, "hedge": s2["g_2sls"] / PKG_MVA, "cutoff": s2["g_cutoff"] / PKG_MVA},
            },
            {
                "id": "F3_KAPPA", "step": "step3", "weight": 0.55, "member": "WINTER_CASCADE_K2028",
                "routes": {"generous": s3["kappa_besag"], "hedge": s3["kappa_glmm"], "cutoff": s3["kappa_cutoff"]},
            },
            {
                "id": "F3_RATE_2028", "step": "step3", "weight": 0.45,
                "golden": s3["rate_gold"], "family": fr3,
                "lattice": {
                    "S1": s3["rate_gold"], "S2": s3["rate_gold"], "S3": s3["rate_glmm"],
                    "S1+S2": s3["rate_gold"], "S1+S3": s3["rate_glmm"], "S2+S3": s3["rate_glmm"],
                    "S1+S2+S3": s3["rate_glmm"],
                },
                "routes": {"direct": s3["rate_logit"], "rigorous": s3["rate_glmm"], "generous": s3["rate_besag"], "hedge": s3["rate_glmm"], "cutoff": s3["rate_cutoff"]},
            },
        ],
    }

    print("=" * 78)
    rc = corelib.run(spec)
    sys.exit(rc)


if __name__ == "__main__":
    main()
