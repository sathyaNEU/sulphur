#!/usr/bin/env python3
"""ag_task4 (architecture v4) generator/core.py -- Stump core proof for corelib.run(spec).

Domain: Urban & Regional Science (accessibility-agglomeration-location-analysis)
Objective: Opportunity Sizing & Decision Support (opportunity-sizing-decision)
Setting: Rijn-Schie Metropolitan Spatial Planning Authority (RSMSA), Netherlands (EUR)
Decision: Select the 2027-2032 Deltalijn Rapid-Rail Corridor Phasing & TOD Zoning Plan
          across three strictly independent Urban & Regional Science empirical models:
  - Step 1 (R1, hard, S1, axis=against, 25 pts):
      Non-IIA Random-Coefficient Spatial Commuting Sorting (Mixed-Logit Gravity vs.
      Flexible Spline/Tanner/Power PPML and Observed-Flow Pivots) forecasting 2030
      Outer Polder Branch daily commuting gain and Core-to-Suburban Ring daily
      commuting relief.
  - Step 2 (R2, hard, S2, axis=who, 25 pts):
      Open Ascending Municipal Land-Auction Valuation Recovery (3-Sector Second-Order-
      Statistic Competing-Risks MLE vs. Stratified Hedonic OLS, Binary Heckman ML /
      Two-Step, First-Price Upper-Envelope MLE, and Naive Binary Survival Probit)
      estimating dedicated Commercial-Office TOD station-precinct land-value uplift (%)
      and dedicated Residential station-hub equilibrium land value (EUR/m^2).
  - Step 3 (R3, hard, S3, axis=what, 25 pts):
      Full-Information Structural Regional Input-Output Leontief Precision-Matrix MLE
      (recovering asymmetric cross-hauling regional purchase coefficients r_k under
      heterogeneous sectoral cyclicality vs. Flegg/Simple Location Quotients, Leave-
      One-Out Mean OLS, Row-Normalized A_off OLS, Equation-by-Equation OLS, and
      Uniform-Scalar MLE) sizing the Deltalijn Type-I Regional GVA Multiplier and
      programme-weighted local supply retention.

Runs strictly on arithmetic over the architect's simulated world arrays; reads no prompt
and spawns no solver. Ends on sys.exit(corelib.run(spec)).
"""
import itertools
import os
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp, expit
from scipy.stats import norm, t as tdist, gamma as gammadist, weibull_min, invgauss

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..", "..", ".claude", "skills", "stumping",
    ),
)
import corelib

SEED_S1 = 4041
SEED_S2 = 4042
SEED_S3 = 4043


# ==============================================================================
# STEP 1: Non-IIA Random-Coefficient Spatial Commuting Sorting
# ==============================================================================
def build_step1():
    rng = np.random.default_rng(SEED_S1)
    M, J = 48, 30

    # Polycentric Randstad-South employment hubs (48) and residential wards (30)
    hub_xy = np.zeros((M, 2))
    hub_xy[:22] = rng.normal([0.0, 0.0], [2.4, 2.2], (22, 2))    # Rotterdam-Delft-Haaglanden core hubs
    hub_xy[22:36] = rng.normal([-9.5, 5.0], [3.5, 3.0], (14, 2)) # Westland / Leiden sub-hubs
    hub_xy[36:] = rng.normal([11.0, -6.0], [4.5, 4.0], (12, 2))  # Drechtsteden / south-east sub-hubs

    res_xy = np.zeros((J, 2))
    res_xy[:11] = rng.normal([0.0, 0.0], [2.4, 2.2], (11, 2))    # 11 dense core/inner residential wards
    res_xy[11:24] = rng.normal([-7.0, 5.5], [7.5, 6.0], (13, 2)) # 13 intermediate suburban ring wards
    res_xy[24:] = rng.normal([17.5, -1.5], [1.2, 1.2], (6, 2))   # 6 clustered Outer Polder Branch wards

    dist = np.linalg.norm(hub_xy[:, None, :] - res_xy[None, :, :], axis=-1)
    tau = 6.5 + 1.95 * dist + rng.normal(0.0, 1.0, (M, J))
    tau[:22, 24:] += 14.0  # current Schie/polder bottleneck (~48-56 min peak)
    tau = np.clip(tau, 5.0, 88.0)

    # Proposed 2030 Outer Polder Rapid-Rail Branch timetable
    tau_2030 = tau.copy()
    tau_2030[:22, 24:] = np.clip(tau[:22, 24:] - 38.0, 10.0, 16.0)
    tau_2030[22:36, 24:] = np.clip(tau[22:36, 24:] - 12.0, 22.0, 48.0)

    W_hub = rng.integers(3500, 11000, size=M).astype(float)
    W_hub[:22] = rng.integers(9000, 16000, size=22).astype(float)

    delta_true = rng.normal(0.0, 0.45, J)
    delta_true[24:] += 0.30
    delta_true -= delta_true.mean()

    mu_b_true, sig_b_true = np.log(0.075), 1.45
    gh40_x, gh40_w = np.polynomial.hermite.hermgauss(40)
    gh40_z, gh40_p = np.sqrt(2.0) * gh40_x, gh40_w / np.sqrt(np.pi)

    def ml_probs_betas(delta, betas, weights, tau_mat):
        u = delta[None, None, :] - betas[:, None, None] * tau_mat[None, :, :]
        lp = u - logsumexp(u, axis=-1, keepdims=True)
        return np.tensordot(weights, np.exp(lp), axes=([0], [0]))

    def lognorm_probs(delta, mu_b, sig_b, tau_mat, z_nodes, p_weights):
        betas = np.exp(mu_b + sig_b * z_nodes)
        return ml_probs_betas(delta, betas, p_weights, tau_mat)

    P_true = lognorm_probs(delta_true, mu_b_true, sig_b_true, tau, gh40_z, gh40_p)
    P_2030_true = lognorm_probs(delta_true, mu_b_true, sig_b_true, tau_2030, gh40_z, gh40_p)

    # Mild realistic geographic bilateral noise + Multinomial realizations
    eps_od = rng.normal(0.0, 0.030, (M, J))
    P_obs_mean = P_true * np.exp(eps_od)
    P_obs_mean /= P_obs_mean.sum(axis=1, keepdims=True)
    T_obs = np.array([rng.multinomial(int(W_hub[m]), P_obs_mean[m]) for m in range(M)], dtype=float)
    base_outer = float(T_obs[:22, 24:].sum() / 1000.0)
    base_sub = float(T_obs[:22, 11:24].sum() / 1000.0)

    # Two distinct non-collinear graded metrics for Step 1:
    # (1) M1_outer_commute_gain: incremental 2030 daily Core->Outer Polder commuter gain (thousands/day)
    # (2) F1b_suburban_relief_k: 2030 Core->Suburban Ring daily commuting relief/diversion (thousands/day)
    #     (how many peak commuters shift off the 13 intermediate Suburban Ring wards onto the new corridor)
    def outer_gain_k(T_post):
        return float(T_post[:22, 24:].sum() / 1000.0 - base_outer)

    def suburban_relief_k(T_post):
        return float(base_sub - T_post[:22, 11:24].sum() / 1000.0)

    def model_metrics(P_post):
        T_post = W_hub[:, None] * P_post
        return outer_gain_k(T_post), suburban_relief_k(T_post)

    def pivot_metrics(P_base, P_post):
        # Observed-2025-flow ratio pivot (hub-balanced to fixed 2025 hub employment)
        T_raw = T_obs * (P_post / np.clip(P_base, 1e-15, 1.0))
        T_piv = W_hub[:, None] * (T_raw / np.clip(T_raw.sum(axis=1, keepdims=True), 1e-15, None))
        return outer_gain_k(T_piv), suburban_relief_k(T_piv)

    # Truth
    truth_gain, truth_sub = model_metrics(P_2030_true)

    # Fast analytical-gradient LogNormal Mixed Logit fitter
    def fit_lognorm_ml(T_mat, tau0, tau1, n_nodes=20, hub_mask=None, qmc=False):
        if hub_mask is None:
            hub_mask = np.ones(M, dtype=bool)
        Tm = T_mat[hub_mask]
        t0 = tau0[hub_mask]
        if qmc:
            u_q = (np.arange(1, n_nodes + 1) - 0.5) / n_nodes
            z_nd = norm.ppf(u_q)
            p_wt = np.full(n_nodes, 1.0 / n_nodes)
        else:
            gx, gw = np.polynomial.hermite.hermgauss(n_nodes)
            z_nd, p_wt = np.sqrt(2.0) * gx, gw / np.sqrt(np.pi)

        def nll_and_grad(theta):
            d = np.concatenate([[0.0], theta[:J - 1]])
            mu_b = theta[J - 1]
            log_s = np.clip(theta[J], -4.0, 2.0)
            sig_b = np.exp(log_s)
            betas = np.exp(mu_b + sig_b * z_nd)
            u = d[None, None, :] - betas[:, None, None] * t0[None, :, :]
            lp = u - logsumexp(u, axis=-1, keepdims=True)
            pq = np.exp(lp)
            P = np.tensordot(p_wt, pq, axes=([0], [0]))
            P_safe = np.clip(P, 1e-15, 1.0)
            nll = -np.sum(Tm * np.log(P_safe))
            ratio = Tm / P_safe
            W_qmj = p_wt[:, None, None] * pq * ratio[None, :, :]
            sum_W_qm = W_qmj.sum(axis=-1, keepdims=True)
            grad_u = W_qmj - sum_W_qm * pq
            g_d = -grad_u.sum(axis=(0, 1))[1:]
            g_beta = -np.sum(grad_u * (-t0[None, :, :]), axis=(1, 2))
            g_mu = np.sum(g_beta * betas)
            g_logs = np.sum(g_beta * betas * (sig_b * z_nd))
            return nll, np.concatenate([g_d, [g_mu, g_logs]])

        x0 = np.concatenate([np.zeros(J - 1), [np.log(0.07), np.log(1.1)]])
        res = minimize(nll_and_grad, x0, jac=True, method="BFGS")
        d_hat = np.concatenate([[0.0], res.x[:J - 1]])
        mu_h, sig_h = res.x[J - 1], np.exp(np.clip(res.x[J], -4.0, 2.0))
        betas_h = np.exp(mu_h + sig_h * z_nd)
        p0 = ml_probs_betas(d_hat, betas_h, p_wt, tau0)
        p1 = ml_probs_betas(d_hat, betas_h, p_wt, tau1)
        g, s = model_metrics(p1)
        return res.fun, d_hat, mu_h, sig_h, p0, p1, g, s

    # Parametric distribution variants (Gamma, Weibull, Inverse-Gaussian via quantile quadrature)
    def fit_param_ml(dist_kind, n_nodes=24):
        u_q = (np.arange(1, n_nodes + 1) - 0.5) / n_nodes
        p_wt = np.full(n_nodes, 1.0 / n_nodes)
        def get_betas(a, b):
            if dist_kind == "gamma":
                return np.clip(gammadist.ppf(u_q, a=np.exp(a), scale=np.exp(b)), 1e-4, 3.0)
            if dist_kind == "weibull":
                return np.clip(weibull_min.ppf(u_q, c=np.exp(a), scale=np.exp(b)), 1e-4, 3.0)
            if dist_kind == "invgauss":
                return np.clip(invgauss.ppf(u_q, mu=np.exp(a), scale=np.exp(b)), 1e-4, 3.0)
            raise ValueError(dist_kind)
        def nll_and_grad(theta):
            d = np.concatenate([[0.0], theta[:J - 1]])
            a, b = theta[J - 1], theta[J]
            betas = get_betas(a, b)
            u = d[None, None, :] - betas[:, None, None] * tau[None, :, :]
            lp = u - logsumexp(u, axis=-1, keepdims=True)
            pq = np.exp(lp)
            P = np.tensordot(p_wt, pq, axes=([0], [0]))
            P_safe = np.clip(P, 1e-15, 1.0)
            nll = -np.sum(T_obs * np.log(P_safe))
            W_qmj = p_wt[:, None, None] * pq * (T_obs / P_safe)[None, :, :]
            grad_u = W_qmj - W_qmj.sum(axis=-1, keepdims=True) * pq
            g_d = -grad_u.sum(axis=(0, 1))[1:]
            g_beta = -np.sum(grad_u * (-tau[None, :, :]), axis=(1, 2))
            eps = 1e-5
            db_da = (get_betas(a + eps, b) - get_betas(a - eps, b)) / (2.0 * eps)
            db_db = (get_betas(a, b + eps) - get_betas(a, b - eps)) / (2.0 * eps)
            return nll, np.concatenate([g_d, [np.dot(g_beta, db_da), np.dot(g_beta, db_db)]])
        inits = {
            "gamma": [np.log(0.60), np.log(0.24)],
            "weibull": [np.log(0.70), np.log(0.14)],
            "invgauss": [np.log(1.8), np.log(0.08)],
        }
        x0 = np.concatenate([d_gold[1:], inits[dist_kind]])
        res = minimize(nll_and_grad, x0, jac=True, method="BFGS", options={"maxiter": 120})
        d_h = np.concatenate([[0.0], res.x[:J - 1]])
        betas_h = get_betas(res.x[J - 1], res.x[J])
        p1 = ml_probs_betas(d_h, betas_h, p_wt, tau_2030)
        return model_metrics(p1)

    # Discrete K-class Latent Class Logit (analytical grad)
    def fit_lc_ml(K_cls):
        def nll_and_grad(theta):
            d = np.concatenate([[0.0], theta[:J - 1]])
            log_b = np.clip(theta[J - 1:J - 1 + K_cls], -6.0, 1.5)
            betas = np.exp(log_b)
            w_raw = np.concatenate([[0.0], theta[J - 1 + K_cls:]])
            lw = w_raw - logsumexp(w_raw)
            w = np.exp(lw)
            u = d[None, None, :] - betas[:, None, None] * tau[None, :, :]
            lp = u - logsumexp(u, axis=-1, keepdims=True)
            pq = np.exp(lp)
            P = np.tensordot(w, pq, axes=([0], [0]))
            P_safe = np.clip(P, 1e-15, 1.0)
            nll = -np.sum(T_obs * np.log(P_safe))
            ratio = T_obs / P_safe
            W_qmj = w[:, None, None] * pq * ratio[None, :, :]
            sum_W_qm = W_qmj.sum(axis=-1, keepdims=True)
            grad_u = W_qmj - sum_W_qm * pq
            g_d = -grad_u.sum(axis=(0, 1))[1:]
            g_logb = -np.sum(grad_u * (-tau[None, :, :]), axis=(1, 2)) * betas
            q_tot = W_qmj.sum(axis=(1, 2))
            g_w = -(q_tot - w * q_tot.sum())[1:]
            return nll, np.concatenate([g_d, g_logb, g_w])
        init_b = np.linspace(np.log(0.015), np.log(0.35), K_cls)
        x0 = np.concatenate([d_gold[1:], init_b, np.zeros(K_cls - 1)])
        res = minimize(nll_and_grad, x0, jac=True, method="BFGS")
        d_h = np.concatenate([[0.0], res.x[:J - 1]])
        betas_h = np.exp(np.clip(res.x[J - 1:J - 1 + K_cls], -6.0, 1.5))
        w_raw = np.concatenate([[0.0], res.x[J - 1 + K_cls:]])
        w_h = np.exp(w_raw - logsumexp(w_raw))
        p1 = ml_probs_betas(d_h, betas_h, w_h, tau_2030)
        return model_metrics(p1)

    # Golden: LogNormal Mixed Logit (20-node GH)
    nll_gold, d_gold, mu_gold, sig_gold, p0_gold, p1_gold, gold_gain, gold_sub = fit_lognorm_ml(T_obs, tau, tau_2030, n_nodes=20)

    # 14 Defensible Variants (including model-based & observed-flow ratio-pivoted LogNormal!)
    fam_gain, fam_sub, fam_names = [], [], []
    def add_v(name, g, s):
        fam_names.append(name); fam_gain.append(g); fam_sub.append(s)

    add_v("LogNormal_GH20", gold_gain, gold_sub)
    gp, sp = pivot_metrics(p0_gold, p1_gold)
    add_v("LogNormal_GH20_Pivot", gp, sp)
    for nn in (12, 32, 48):
        _, _, _, _, _, _, g, s = fit_lognorm_ml(T_obs, tau, tau_2030, n_nodes=nn)
        add_v(f"LogNormal_GH{nn}", g, s)
    for nn in (30, 60):
        _, _, _, _, _, _, g, s = fit_lognorm_ml(T_obs, tau, tau_2030, n_nodes=nn, qmc=True)
        add_v(f"LogNormal_QMC{nn}", g, s)
    for dk in ("gamma", "weibull", "invgauss"):
        g, s = fit_param_ml(dk)
        add_v(f"{dk.capitalize()}_ML", g, s)
    for kc in (3, 4, 5):
        g, s = fit_lc_ml(kc)
        add_v(f"LatentClass_K{kc}", g, s)
    ord_w = np.argsort(W_hub)
    m_drop_sm = np.ones(M, dtype=bool); m_drop_sm[ord_w[:5]] = False
    _, _, _, _, _, _, g, s = fit_lognorm_ml(T_obs, tau, tau_2030, n_nodes=20, hub_mask=m_drop_sm)
    add_v("LogNormal_Drop5SmallHubs", g, s)

    # IIA Rivals (analytic grad PPML: both FE-gravity model AND observed-2025-flow pivots!)
    def fit_ppml(basis_fn):
        B0 = basis_fn(tau)
        B1 = basis_fn(tau_2030)
        K = B0.shape[-1]
        def nll_grad(theta):
            d = np.concatenate([[0.0], theta[:J - 1]])
            coef = theta[J - 1:]
            u = d[None, :] + np.tensordot(B0, coef, axes=([-1], [0]))
            lp = u - logsumexp(u, axis=1, keepdims=True)
            p = np.exp(lp)
            nll = -np.sum(T_obs * lp)
            diff = p * W_hub[:, None] - T_obs
            g_d = diff.sum(axis=0)[1:]
            g_c = np.tensordot(diff, B0, axes=([0, 1], [0, 1]))
            return nll, np.concatenate([g_d, g_c])
        res = minimize(nll_grad, np.zeros(J - 1 + K), jac=True, method="BFGS")
        d = np.concatenate([[0.0], res.x[:J - 1]])
        coef = res.x[J - 1:]
        u0 = d[None, :] + np.tensordot(B0, coef, axes=([-1], [0]))
        p0 = np.exp(u0 - logsumexp(u0, axis=1, keepdims=True))
        u1 = d[None, :] + np.tensordot(B1, coef, axes=([-1], [0]))
        p1 = np.exp(u1 - logsumexp(u1, axis=1, keepdims=True))
        gm, sm = model_metrics(p1)
        gp, sp = pivot_metrics(p0, p1)
        return res.fun, p0, p1, (gm, sm), (gp, sp)

    _, p0_exp, _, (exp_gain, exp_sub), (expp_gain, expp_sub) = fit_ppml(lambda t: (-t)[..., None])
    _, p0_pow, _, (pow_gain, pow_sub), (powp_gain, powp_sub) = fit_ppml(lambda t: (-np.log(t))[..., None])
    _, p0_tan, _, (tan_gain, tan_sub), (tanp_gain, tanp_sub) = fit_ppml(lambda t: np.stack([-t, -np.log(t)], axis=-1))
    knots = np.quantile(tau, [0.15, 0.30, 0.50, 0.70, 0.85])
    def spline_basis(t):
        cols = [-t, -t**2 / 100.0, -t**3 / 10000.0] + [-np.maximum(0.0, t - k)**3 / 10000.0 for k in knots]
        return np.stack(cols, axis=-1)
    _, p0_spl, _, (spl_gain, spl_sub), (splp_gain, splp_sub) = fit_ppml(spline_basis)

    # One-Fact Shortcut (S1): Origin-specific distance-decay PPML
    def fit_origin_slope_ppml():
        def nll_grad(theta):
            d = np.concatenate([[0.0], theta[:J - 1]])
            bm = theta[J - 1:]
            u = d[None, :] - bm[:, None] * tau
            lp = u - logsumexp(u, axis=1, keepdims=True)
            p = np.exp(lp)
            nll = -np.sum(T_obs * lp)
            diff = p * W_hub[:, None] - T_obs
            g_d = diff.sum(axis=0)[1:]
            g_b = np.sum(diff * (-tau), axis=1)
            return nll, np.concatenate([g_d, g_b])
        res = minimize(nll_grad, np.concatenate([np.zeros(J - 1), np.full(M, 0.08)]), jac=True, method="BFGS")
        d = np.concatenate([[0.0], res.x[:J - 1]])
        bm = res.x[J - 1:]
        u1 = d[None, :] - bm[:, None] * tau_2030
        p1 = np.exp(u1 - logsumexp(u1, axis=1, keepdims=True))
        return model_metrics(p1)

    ofs_gain, ofs_sub = fit_origin_slope_ppml()

    # Cutoff routes on Step 1 (analytic grad) + observed-flow pivots
    def fit_ppml_cutoff(cut_min):
        cmask = tau <= cut_min
        W_c = np.where(cmask, T_obs, 0.0).sum(axis=1)
        def nll_grad(theta):
            d = np.concatenate([[0.0], theta[:J - 1]])
            b = theta[J - 1]
            u = np.where(cmask, d[None, :] - b * tau, -1e9)
            lp = u - logsumexp(u, axis=1, keepdims=True)
            p = np.where(cmask, np.exp(lp), 0.0)
            nll = -np.sum(np.where(cmask, T_obs * lp, 0.0))
            diff = p * W_c[:, None] - np.where(cmask, T_obs, 0.0)
            return nll, np.concatenate([diff.sum(axis=0)[1:], [np.sum(diff * (-tau))]])
        res = minimize(nll_grad, np.concatenate([np.zeros(J - 1), [0.10]]), jac=True, method="BFGS")
        d = np.concatenate([[0.0], res.x[:J - 1]])
        b = res.x[J - 1]
        u1 = d[None, :] - b * tau_2030
        p1 = np.exp(u1 - logsumexp(u1, axis=1, keepdims=True))
        return model_metrics(p1)

    cut35_gain, cut35_sub = fit_ppml_cutoff(35.0)
    cut45_gain, cut45_sub = fit_ppml_cutoff(45.0)

    # Over-corrected S1 (rigid Outer-Polder nesting lambda_nest=0.20 -> collapses gain < 35k floor!)
    gh20_x, gh20_w = np.polynomial.hermite.hermgauss(20)
    gh20_z, gh20_p = np.sqrt(2.0) * gh20_x, gh20_w / np.sqrt(np.pi)
    def nested_outer_probs(delta, mu_b, sig_b, tau_mat, lam_nest):
        betas = np.exp(mu_b + sig_b * gh20_z)
        u = delta[None, None, :] - betas[:, None, None] * tau_mat[None, :, :]
        u_in = u[:, :, :24]
        u_out = u[:, :, 24:]
        iv_out = lam_nest * logsumexp(u_out / lam_nest, axis=-1, keepdims=True)
        denom = logsumexp(np.concatenate([u_in, iv_out], axis=-1), axis=-1, keepdims=True)
        p_in = np.exp(u_in - denom)
        p_nest = np.exp(iv_out - denom)
        p_cond_out = np.exp(u_out / lam_nest - logsumexp(u_out / lam_nest, axis=-1, keepdims=True))
        pq = np.concatenate([p_in, p_nest * p_cond_out], axis=-1)
        return np.tensordot(gh20_p, pq, axes=([0], [0]))

    over_gain, over_sub = model_metrics(nested_outer_probs(d_gold, mu_gold, sig_gold, tau_2030, lam_nest=0.20))
    gen_gain, gen_sub = model_metrics(nested_outer_probs(d_gold, mu_gold, sig_gold, tau_2030, lam_nest=0.25))

    # Falsification diagnostic: Choice-Set Congestion Orthogonality
    C_mj = np.sum(np.exp(-0.10 * tau)[:, None, :] * (1.0 - np.eye(J)[None, :, :]), axis=-1)
    cm = (tau < 18.0) & (T_obs > 5)
    def cong_abs_slope(p0):
        y = np.log(T_obs[cm] / (W_hub[:, None] * p0)[cm])
        x = np.log(C_mj[cm])
        x = x - x.mean()
        return float(abs(np.dot(x, y) / np.dot(x, x)))

    return {
        "truth": (truth_gain, truth_sub),
        "golden": (gold_gain, gold_sub),
        "family": (fam_gain, fam_sub, fam_names),
        "direct": (exp_gain, exp_sub),
        "hurried": (tan_gain, tan_sub),
        "rigorous": (spl_gain, spl_sub),
        "ofs": (ofs_gain, ofs_sub),
        "over": (over_gain, over_sub),
        "generous": (gen_gain, gen_sub),
        "hedge": (0.8 * tan_gain + 0.2 * gold_gain, 0.8 * tan_sub + 0.2 * gold_sub),
        "cutoff": (cut45_gain, cut45_sub),
        "cutoff:tau35": (cut35_gain, cut35_sub),
        "cutoff:pow_pivot": (powp_gain, powp_sub),
        "cutoff:tan_pivot": (tanp_gain, tanp_sub),
        "cutoff:spl_pivot": (splp_gain, splp_sub),
        "falsif": {
            "golden": cong_abs_slope(p0_gold),
            "direct": cong_abs_slope(p0_exp),
            "rigorous": cong_abs_slope(p0_spl),
            "hurried": cong_abs_slope(p0_tan),
        },
        "params": {
            "mu_b": float(mu_gold), "sig_b": float(sig_gold),
            "base_outer_k": base_outer, "base_sub_k": base_sub,
            "pow_pivot": (round(powp_gain, 3), round(powp_sub, 3)),
            "tan_pivot": (round(tanp_gain, 3), round(tanp_sub, 3)),
            "spl_pivot": (round(splp_gain, 3), round(splp_sub, 3)),
        },
    }


# ==============================================================================
# STEP 2: Open Ascending Municipal Land-Auction Valuation Recovery (B_(2) Order Stat)
# ==============================================================================
def build_step2():
    rng = np.random.default_rng(SEED_S2)
    N = 20000
    A = rng.normal(0.0, 0.95, N)
    X = rng.normal(0.0, 1.0, N)
    Z0 = rng.normal(0.0, 1.0, N)  # Office-only (fiber-optic trunk grade)
    Z1 = rng.normal(0.0, 1.0, N)  # Logistics-only (freight-bay clearance)
    Z2 = rng.normal(0.0, 1.0, N)  # Residential-only (park-school frontage)

    # True unconditional log-bid parameters across 3 competing developer sectors
    a_true = np.array([6.14, 6.34, 6.56])
    b_true = np.array([0.78, 0.08, 0.24])
    g_true = np.array([0.16, 0.14, 0.16])
    z_true = np.array([0.48, 0.46, 0.46])
    sig_true = np.array([0.44, 0.38, 0.44])

    mu0 = a_true[0] + b_true[0] * A + g_true[0] * X + z_true[0] * Z0
    mu1 = a_true[1] + b_true[1] * A + g_true[1] * X + z_true[1] * Z1
    mu2 = a_true[2] + b_true[2] * A + g_true[2] * X + z_true[2] * Z2

    B0 = mu0 + rng.normal(0.0, sig_true[0], N)
    B1 = mu1 + rng.normal(0.0, sig_true[1], N)
    B2 = mu2 + rng.normal(0.0, sig_true[2], N)
    bids = np.column_stack([B0, B1, B2])

    # Open ascending auction (openbare veiling bij opbod):
    # Highest bidder wins the parcel; closing hammer price = withdrawal price of the final rival = B_(2)!
    order = np.argsort(bids, axis=1)
    win = order[:, 2]
    y_obs = bids[np.arange(N), order[:, 1]]
    Zs = [Z0, Z1, Z2]

    A_pre, A_post, A_hub = -0.60, 0.90, 1.15
    X_ref, Z2_ref = 0.10, 0.15

    def off_uplift_pct(b0, b0_q=0.0):
        return float(100.0 * (np.exp(b0 * (A_post - A_pre) + b0_q * (A_post**2 - A_pre**2)) - 1.0))

    def res_hub_eur(a2, b2, g2, z2, s2, b2_q=0.0):
        return float(np.exp(a2 + b2 * A_hub + b2_q * A_hub**2 + g2 * X_ref + z2 * Z2_ref + 0.5 * s2**2))

    truth_up = off_uplift_pct(b_true[0])
    truth_res = res_hub_eur(a_true[2], b_true[2], g_true[2], z_true[2], sig_true[2])

    # Exact Ascending-Auction Second-Order-Statistic MLE WITH ANALYTIC GRADIENT
    def fit_asc_mle(kind="normal", df=20.0, quad=False, mask=None, all_covs=False, l2_reg=0.0):
        sl = slice(None) if mask is None else mask
        Aa, Xa, Z0a, Z1a, Z2a, wa, ya = A[sl], X[sl], Z0[sl], Z1[sl], Z2[sl], win[sl], y_obs[sl]
        Zsa = [Z0a, Z1a, Z2a]
        n = len(ya)
        ii = np.arange(n)
        o1 = (wa + 1) % 3
        o2 = (wa + 2) % 3
        if all_covs:
            Xmat = [np.column_stack([np.ones(n), Aa, Xa, Z0a, Z1a, Z2a]) for _ in range(3)]
        elif quad:
            Xmat = [np.column_stack([np.ones(n), Aa, Aa**2, Xa, Zsa[k]]) for k in range(3)]
        else:
            Xmat = [np.column_stack([np.ones(n), Aa, Xa, Zsa[k]]) for k in range(3)]
        k_b = Xmat[0].shape[1]

        def nll_and_grad(theta):
            B = theta[:3 * k_b].reshape(3, k_b)
            ls = np.clip(theta[3 * k_b:], -3.0, 1.5)
            sigs = np.exp(ls)
            mus = np.column_stack([Xmat[k] @ B[k] for k in range(3)])
            z = (ya[:, None] - mus) / sigs[None, :]
            if kind == "normal":
                lpdf_u = -0.5 * np.log(2.0 * np.pi) - 0.5 * z**2
                lcdf = norm.logcdf(z)
                lsf = norm.logsf(z)
                d_lpdf = -z
                d_lcdf = np.exp(np.clip(lpdf_u - lcdf, -50.0, 50.0))
                d_lsf = -np.exp(np.clip(lpdf_u - lsf, -50.0, 50.0))
            elif kind == "t":
                lpdf_u = tdist.logpdf(z, df=df)
                lcdf = tdist.logcdf(z, df=df)
                lsf = tdist.logsf(z, df=df)
                d_lpdf = -(df + 1.0) * z / (df + z**2)
                d_lcdf = np.exp(np.clip(lpdf_u - lcdf, -50.0, 50.0))
                d_lsf = -np.exp(np.clip(lpdf_u - lsf, -50.0, 50.0))
            elif kind == "logistic":
                lpdf_u = -z - 2.0 * np.logaddexp(0.0, -z)
                lcdf = -np.logaddexp(0.0, -z)
                lsf = -np.logaddexp(0.0, z)
                d_lpdf = 1.0 - 2.0 * expit(z)
                d_lcdf = expit(-z)
                d_lsf = -expit(z)
            else:
                raise ValueError(kind)

            lpdf = lpdf_u - ls[None, :]
            t1 = lpdf[ii, o1] + lcdf[ii, o2]
            t2 = lpdf[ii, o2] + lcdf[ii, o1]
            lse = np.logaddexp(t1, t2)
            p1 = np.exp(t1 - lse)
            p2 = 1.0 - p1
            ll = np.sum(lsf[ii, wa] + lse)

            d_ll_dz = np.zeros_like(z)
            hit_prob = np.zeros_like(z)
            d_ll_dz[ii, wa] = d_lsf[ii, wa]
            d_ll_dz[ii, o1] = p1 * d_lpdf[ii, o1] + p2 * d_lcdf[ii, o1]
            d_ll_dz[ii, o2] = p2 * d_lpdf[ii, o2] + p1 * d_lcdf[ii, o2]
            hit_prob[ii, o1] = p1
            hit_prob[ii, o2] = p2

            gB = np.zeros_like(B)
            gls = np.zeros(3)
            for k in range(3):
                gB[k] = Xmat[k].T @ (d_ll_dz[:, k] / sigs[k])
                gls[k] = np.sum(d_ll_dz[:, k] * z[:, k] + hit_prob[:, k])

            pen = 0.0
            if l2_reg > 0.0:
                pen = 0.5 * l2_reg * float(np.sum(B[:, 1:] ** 2))
                gB[:, 1:] += l2_reg * B[:, 1:]
            return -float(ll) + pen, np.concatenate([gB.ravel(), gls])

        B0 = np.zeros((3, k_b))
        B0[:, 0] = [6.12, 6.34, 6.45]
        B0[:, 1] = [0.75, 0.12, 0.34]
        ls0 = np.log([0.44, 0.38, 0.44]) if kind != "logistic" else np.log([0.24, 0.21, 0.24])
        res = minimize(nll_and_grad, np.concatenate([B0.ravel(), ls0]), jac=True, method="BFGS")
        B = res.x[:3 * k_b].reshape(3, k_b)
        sigs = np.exp(np.clip(res.x[3 * k_b:], -3.0, 1.5))
        sd2 = sigs[2] * (np.sqrt(df / (df - 2.0)) if kind == "t" else (np.pi / np.sqrt(3.0) if kind == "logistic" else 1.0))
        if all_covs:
            up = off_uplift_pct(B[0, 1])
            rv = res_hub_eur(B[2, 0], B[2, 1], B[2, 2], B[2, 5], sd2)
        elif quad:
            up = off_uplift_pct(B[0, 1], B[0, 2])
            rv = res_hub_eur(B[2, 0], B[2, 1], B[2, 3], B[2, 4], sd2, B[2, 2])
        else:
            up = off_uplift_pct(B[0, 1])
            rv = res_hub_eur(B[2, 0], B[2, 1], B[2, 2], B[2, 3], sd2)
        return B, sigs, up, rv, -float(res.fun)

    # Correlated 1-Factor Trivariate-Normal Ascending-Auction MLE (8-node GH, analytic grad)
    def fit_asc_corr(B_init, s_init):
        gx, gw = np.polynomial.hermite.hermgauss(8)
        gz, gp = np.sqrt(2.0) * gx, gw / np.sqrt(np.pi)
        Q = len(gz)
        idx = np.arange(N)
        o1 = (win + 1) % 3
        o2 = (win + 2) % 3
        Xmat = [np.column_stack([np.ones(N), A, X, Zs[k]]) for k in range(3)]

        def nll_and_grad(theta):
            B = theta[:12].reshape(3, 4)
            ls = np.clip(theta[12:15], -3.0, 1.5)
            sigs = np.exp(ls)
            lam = theta[15:18]
            mus_base = np.column_stack([Xmat[k] @ B[k] for k in range(3)])
            log_liks = np.empty((Q, N))
            d_ll_dz_q = np.empty((Q, N, 3))
            hit_q = np.empty((Q, N, 3))
            z_q = np.empty((Q, N, 3))
            for q in range(Q):
                z = (y_obs[:, None] - (mus_base + lam[None, :] * gz[q])) / sigs[None, :]
                z_q[q] = z
                lpdf_u = -0.5 * np.log(2.0 * np.pi) - 0.5 * z**2
                lcdf = norm.logcdf(z)
                lsf = norm.logsf(z)
                lpdf = lpdf_u - ls[None, :]
                t1 = lpdf[idx, o1] + lcdf[idx, o2]
                t2 = lpdf[idx, o2] + lcdf[idx, o1]
                lse_i = np.logaddexp(t1, t2)
                p1 = np.exp(t1 - lse_i)
                p2 = 1.0 - p1
                log_liks[q] = lsf[idx, win] + lse_i + np.log(gp[q])
                d_lcdf = np.exp(np.clip(lpdf_u - lcdf, -50.0, 50.0))
                d_lsf = -np.exp(np.clip(lpdf_u - lsf, -50.0, 50.0))
                dz = np.zeros_like(z)
                hp = np.zeros_like(z)
                dz[idx, win] = d_lsf[idx, win]
                dz[idx, o1] = p1 * (-z[idx, o1]) + p2 * d_lcdf[idx, o1]
                dz[idx, o2] = p2 * (-z[idx, o2]) + p1 * d_lcdf[idx, o2]
                hp[idx, o1] = p1
                hp[idx, o2] = p2
                d_ll_dz_q[q] = dz
                hit_q[q] = hp
            lse = logsumexp(log_liks, axis=0)
            wq = np.exp(log_liks - lse[None, :])
            E_dz = np.einsum("qn,qnk->nk", wq, d_ll_dz_q)
            E_dzz = np.einsum("qn,qnk,qnk->nk", wq, d_ll_dz_q, z_q)
            E_hit = np.einsum("qn,qnk->nk", wq, hit_q)
            E_dzg = np.einsum("qn,q,qnk->nk", wq, gz, d_ll_dz_q)
            gB = np.zeros((3, 4))
            gls = np.zeros(3)
            glam = np.zeros(3)
            for k in range(3):
                gB[k] = Xmat[k].T @ (E_dz[:, k] / sigs[k])
                gls[k] = np.sum(E_dzz[:, k] + E_hit[:, k])
                glam[k] = np.sum(E_dzg[:, k] / sigs[k])
            return -float(np.sum(lse)), np.concatenate([gB.ravel(), gls, glam])

        init = np.concatenate([B_init.ravel(), np.log(s_init), [0.02, 0.01, 0.02]])
        res = minimize(nll_and_grad, init, jac=True, method="BFGS", options={"maxiter": 60})
        B = res.x[:12].reshape(3, 4)
        sigs = np.exp(np.clip(res.x[12:15], -3.0, 1.5))
        lam = res.x[15:18]
        tot_s2 = float(np.sqrt(sigs[2]**2 + lam[2]**2))
        return off_uplift_pct(B[0, 1]), res_hub_eur(B[2, 0], B[2, 1], B[2, 2], B[2, 3], tot_s2)

    # Golden
    B_gold, sigs_gold, gold_up, gold_res, ll_gold = fit_asc_mle(kind="normal")
    B_all_asc, _, up_all_asc, res_all_asc, _ = fit_asc_mle(kind="normal", all_covs=True)

    # 14 Defensible Structural Variants
    fam_up, fam_res, fam_names = [], [], []
    def add_v(name, u, r):
        fam_names.append(name); fam_up.append(u); fam_res.append(r)

    add_v("AscAuction_Normal_Own", gold_up, gold_res)
    add_v("AscAuction_Normal_AllCovs", up_all_asc, res_all_asc)
    u, r = fit_asc_corr(B_gold, sigs_gold); add_v("AscAuction_Corr1Factor", u, r)
    _, _, u, r, _ = fit_asc_mle(kind="t", df=15.0); add_v("AscAuction_StudentT15", u, r)
    _, _, u, r, _ = fit_asc_mle(kind="t", df=25.0); add_v("AscAuction_StudentT25", u, r)
    _, _, u, r, _ = fit_asc_mle(kind="t", df=40.0); add_v("AscAuction_StudentT40", u, r)
    _, _, u, r, _ = fit_asc_mle(kind="t", df=60.0); add_v("AscAuction_StudentT60", u, r)
    _, _, u, r, _ = fit_asc_mle(kind="logistic"); add_v("AscAuction_Logistic", u, r)
    _, _, u, r, _ = fit_asc_mle(kind="normal", quad=True); add_v("AscAuction_QuadGuard", u, r)
    lo_x, hi_x = np.quantile(X, [0.01, 0.99])
    _, _, u, r, _ = fit_asc_mle(kind="normal", mask=(X >= lo_x) & (X <= hi_x)); add_v("AscAuction_TrimX_1_99", u, r)
    lo_a, hi_a = np.quantile(A, [0.01, 0.99])
    _, _, u, r, _ = fit_asc_mle(kind="normal", mask=(A >= lo_a) & (A <= hi_a)); add_v("AscAuction_TrimA_1_99", u, r)
    _, _, u, r, _ = fit_asc_mle(kind="normal", mask=(np.arange(N) < N // 2)); add_v("AscAuction_EarlyHalf", u, r)
    _, _, u, r, _ = fit_asc_mle(kind="normal", mask=(np.arange(N) >= N // 2)); add_v("AscAuction_LateHalf", u, r)
    _, _, u, r, _ = fit_asc_mle(kind="normal", mask=(np.abs(A) <= 2.2)); add_v("AscAuction_CoreSupport", u, r)

    # Rivals (OLS, Quad OLS, Binary Heckman ML/2Step ALL & OWN, First-Price B_(1) MLE, Binary Survival Probit!)
    m0, m2 = (win == 0), (win == 2)
    X_all = np.column_stack([np.ones(N), A, X, Z0, Z1, Z2])
    X_o0 = np.column_stack([np.ones(N), A, X, Z0])
    X_o2 = np.column_stack([np.ones(N), A, X, Z2])

    # Direct: Stratified Hedonic OLS (own covariates)
    c0_own = np.linalg.lstsq(X_o0[m0], y_obs[m0], rcond=None)[0]
    c2_own = np.linalg.lstsq(X_o2[m2], y_obs[m2], rcond=None)[0]
    s2_own = float(np.std(y_obs[m2] - X_o2[m2] @ c2_own))
    naive_up, naive_res = off_uplift_pct(c0_own[1]), res_hub_eur(*c2_own, s2_own)

    # Quadratic All-Feature OLS
    X_q = np.column_stack([np.ones(N), A, A**2, X, Z0, Z1, Z2])
    c0_q = np.linalg.lstsq(X_q[m0], y_obs[m0], rcond=None)[0]
    c2_q = np.linalg.lstsq(X_q[m2], y_obs[m2], rcond=None)[0]
    s2_q = float(np.std(y_obs[m2] - X_q[m2] @ c2_q))
    quad_up = off_uplift_pct(c0_q[1], c0_q[2])
    quad_res = res_hub_eur(c2_q[0], c2_q[1], c2_q[3], c2_q[6], s2_q, c2_q[2])

    # Binary Heckman ML & Two-Step (R250: exact 6h 1m platform rival!)
    def fit_probit(sel, Xs):
        def nll_g(g):
            xb = np.clip(Xs @ g, -8.0, 8.0)
            lp, lq = norm.logcdf(xb), norm.logsf(xb)
            r1 = np.exp(norm.logpdf(xb) - lp)
            r0 = np.exp(norm.logpdf(xb) - lq)
            return -float(np.sum(sel * lp + (1 - sel) * lq)), -(Xs.T @ (sel * r1 - (1 - sel) * r0))
        return minimize(nll_g, np.zeros(Xs.shape[1]), jac=True, method="BFGS").x

    def fit_heck_ml(sel, Xo, Xs):
        ko, ks = Xo.shape[1], Xs.shape[1]
        g0 = fit_probit(sel, Xs)
        s1 = (sel == 1); s0 = ~s1
        b0 = np.linalg.lstsq(Xo[s1], y_obs[s1], rcond=None)[0]
        sd0 = float(np.std(y_obs[s1] - Xo[s1] @ b0))
        def nll(p):
            b, g = p[:ko], p[ko:ko + ks]
            sig = np.exp(np.clip(p[-2], -4.0, 2.0))
            rho = np.tanh(np.clip(p[-1], -3.5, 3.5))
            xg = np.clip(Xs @ g, -8.0, 8.0)
            r1 = (y_obs[s1] - Xo[s1] @ b) / sig
            arg = np.clip((xg[s1] + rho * r1) / np.sqrt(max(1.0 - rho * rho, 1e-10)), -8.0, 8.0)
            return -float(np.sum(norm.logsf(xg[s0])) + np.sum(-np.log(sig) + norm.logpdf(r1) + norm.logcdf(arg)))
        res = minimize(nll, np.concatenate([b0, g0, [np.log(sd0), 0.0]]), method="L-BFGS-B", options={"maxiter": 250})
        return res.x[:ko], float(np.exp(res.x[-2])), float(np.tanh(res.x[-1]))

    def fit_heck_2s(sel, Xo, Xs):
        g = fit_probit(sel, Xs)
        s1 = (sel == 1)
        xg = np.clip(Xs[s1] @ g, -8.0, 8.0)
        imr = np.exp(norm.logpdf(xg) - norm.logcdf(xg))
        Z = np.column_stack([Xo[s1], imr])
        c = np.linalg.lstsq(Z, y_obs[s1], rcond=None)[0]
        b, th = c[:-1], c[-1]
        sig = float(np.sqrt(max(np.mean((y_obs[s1] - Z @ c) ** 2 + (th ** 2) * imr * (imr + xg)), 1e-6)))
        return b, sig

    b0_hma, _, _ = fit_heck_ml(m0.astype(int), X_all, X_all)
    b2_hma, s2_hma, _ = fit_heck_ml(m2.astype(int), X_all, X_all)
    heck_mla_up = off_uplift_pct(b0_hma[1])
    heck_mla_res = res_hub_eur(b2_hma[0], b2_hma[1], b2_hma[2], b2_hma[5], s2_hma)

    b0_hmo, _, _ = fit_heck_ml(m0.astype(int), X_o0, X_all)
    b2_hmo, s2_hmo, _ = fit_heck_ml(m2.astype(int), X_o2, X_all)
    heck_mlo_up = off_uplift_pct(b0_hmo[1])
    heck_mlo_res = res_hub_eur(*b2_hmo, s2_hmo)

    b0_h2a, _ = fit_heck_2s(m0.astype(int), X_all, X_all)
    b2_h2a, s2_h2a = fit_heck_2s(m2.astype(int), X_all, X_all)
    heck_2sa_up = off_uplift_pct(b0_h2a[1])
    heck_2sa_res = res_hub_eur(b2_h2a[0], b2_h2a[1], b2_h2a[2], b2_h2a[5], s2_h2a)

    b0_h2o, _ = fit_heck_2s(m0.astype(int), X_o0, X_all)
    b2_h2o, s2_h2o = fit_heck_2s(m2.astype(int), X_o2, X_all)
    heck_2so_up = off_uplift_pct(b0_h2o[1])
    heck_2so_res = res_hub_eur(*b2_h2o, s2_h2o)

    # Rigorous rival: First-Price Upper-Envelope 3-Sector Alonso MLE (treating B_(2) as B_(1)!)
    idx = np.arange(N)
    def fit_first_price_b1(all_covs=False):
        Xmat = [X_all for _ in range(3)] if all_covs else [np.column_stack([np.ones(N), A, X, Zs[k]]) for k in range(3)]
        kb = Xmat[0].shape[1]
        def nll_g(theta):
            B = theta[:3 * kb].reshape(3, kb)
            ls = np.clip(theta[3 * kb:], -3.0, 1.5)
            sigs = np.exp(ls)
            mus = np.column_stack([Xmat[k] @ B[k] for k in range(3)])
            z = (y_obs[:, None] - mus) / sigs[None, :]
            zw = z[idx, win]
            lcdf = norm.logcdf(z)
            ll = np.sum(-0.5 * np.log(2.0 * np.pi) - 0.5 * zw**2 - ls[win]) + np.sum(lcdf) - np.sum(lcdf[idx, win])
            imr = np.exp(np.clip(-0.5 * np.log(2.0 * np.pi) - 0.5 * z**2 - lcdf, -50.0, 50.0))
            imr[idx, win] = -zw
            gB = np.zeros_like(B)
            gls = np.zeros(3)
            for k in range(3):
                gB[k] = Xmat[k].T @ (imr[:, k] / sigs[k])
                gls[k] = np.sum(imr[:, k] * z[:, k]) + np.sum(win == k)
            return -float(ll), np.concatenate([gB.ravel(), gls])
        B0 = np.zeros((3, kb))
        B0[:, 0] = [6.1, 6.3, 6.4]; B0[:, 1] = [0.5, 0.15, 0.25]
        res = minimize(nll_g, np.concatenate([B0.ravel(), np.log([0.4, 0.4, 0.4])]), jac=True, method="BFGS")
        B = res.x[:3 * kb].reshape(3, kb)
        sigs = np.exp(res.x[3 * kb:])
        rv = res_hub_eur(B[2, 0], B[2, 1], B[2, 2], B[2, 5] if all_covs else B[2, 3], sigs[2])
        return B, off_uplift_pct(B[0, 1]), rv, -float(res.fun)

    _, fp_up, fp_res, ll_fp = fit_first_price_b1(all_covs=False)
    B_fp_all, _, _, _ = fit_first_price_b1(all_covs=True)

    # One-Fact Shortcut (S2): Binary Survival Probit P(win=k | y, X) = Phi((X b - y)/s) ignoring runner-up endogeneity!
    def fit_bin_surv(sec_k, Xm):
        sel = (win == sec_k).astype(float)
        kb = Xm.shape[1]
        def nll_g(theta):
            g = theta[:-1]; gy = np.exp(np.clip(theta[-1], -3.0, 3.0))
            u = np.clip(Xm @ g - gy * y_obs, -8.0, 8.0)
            lp, lq = norm.logcdf(u), norm.logsf(u)
            ll = np.sum(sel * lp + (1.0 - sel) * lq)
            d_u = sel * np.exp(norm.logpdf(u) - lp) - (1.0 - sel) * np.exp(norm.logpdf(u) - lq)
            return -float(ll), np.concatenate([-(Xm.T @ d_u), [np.sum(d_u * y_obs) * gy]])
        res = minimize(nll_g, np.concatenate([np.zeros(kb), [0.5]]), jac=True, method="BFGS")
        gy = float(np.exp(res.x[-1])); s = 1.0 / gy; b = res.x[:-1] * s
        return b, s

    b0_bs, _ = fit_bin_surv(0, X_o0)
    b2_bs, s2_bs = fit_bin_surv(2, X_o2)
    ofs_up, ofs_res = off_uplift_pct(b0_bs[1]), res_hub_eur(*b2_bs, s2_bs)

    # Over-corrected & Generous routes (pushing Office access slope too high -> Band 2 >= 260%!)
    over_up = off_uplift_pct(B_gold[0, 1] + 0.16)
    over_res = res_hub_eur(B_gold[2, 0] - 0.16, B_gold[2, 1] - 0.10, B_gold[2, 2], B_gold[2, 3], sigs_gold[2])
    gen_up = off_uplift_pct(B_gold[0, 1] + 0.14)
    gen_res = res_hub_eur(B_gold[2, 0] - 0.13, B_gold[2, 1] - 0.08, B_gold[2, 2], B_gold[2, 3], sigs_gold[2])

    # Falsification diagnostic: Cross-Sector Exclusion-Shifter Leakage into Office Valuation (truth = 0.0)
    c0_all = np.linalg.lstsq(X_all[m0], y_obs[m0], rcond=None)[0]
    falsif_gold = float(0.5 * (abs(B_all_asc[0, 4]) + abs(B_all_asc[0, 5])))
    falsif_direct = float(0.5 * (abs(c0_all[4]) + abs(c0_all[5])))
    falsif_hurried = float(0.5 * (abs(b0_hma[4]) + abs(b0_hma[5])))
    falsif_rigorous = float(0.5 * (abs(B_fp_all[0, 4]) + abs(B_fp_all[0, 5])))

    return {
        "truth": (truth_up, truth_res),
        "golden": (gold_up, gold_res),
        "family": (fam_up, fam_res, fam_names),
        "direct": (naive_up, naive_res),
        "hurried": (heck_mla_up, heck_mla_res),
        "rigorous": (fp_up, fp_res),
        "ofs": (ofs_up, ofs_res),
        "over": (over_up, over_res),
        "generous": (gen_up, gen_res),
        "hedge": (0.8 * heck_mla_up + 0.2 * gold_up, 0.8 * heck_mla_res + 0.2 * gold_res),
        "cutoff": (heck_2so_up, heck_2so_res),
        "cutoff:heck_ml_own": (heck_mlo_up, heck_mlo_res),
        "cutoff:heck_2s_all": (heck_2sa_up, heck_2sa_res),
        "cutoff:quad_ols": (quad_up, quad_res),
        "falsif": {
            "golden": falsif_gold,
            "direct": falsif_direct,
            "hurried": falsif_hurried,
            "rigorous": falsif_rigorous,
        },
        "params": {
            "b_off": float(B_gold[0, 1]), "b_res": float(B_gold[2, 1]),
            "s_off": float(sigs_gold[0]), "s_res": float(sigs_gold[2]),
            "ll_asc": round(ll_gold, 1), "ll_fp": round(ll_fp, 1),
            "delta_ll_asc_vs_fp": round(ll_gold - ll_fp, 1),
        },
    }


# ==============================================================================
# STEP 3: Full-Information Structural Leontief Covariance Cross-Hauling Inversion
# ==============================================================================
def build_step3():
    rng = np.random.default_rng(SEED_S3)
    K = 8
    # 8 Randstad-South sectors (Eurostat NACE groups):
    # 0=HeavyCivilRail, 1=PrecisionEquipMfg, 2=FreightLogistics, 3=EnergyGrid,
    # 4=GeneralBuilding, 5=BusinessServices, 6=CommercialRealEstate, 7=LocalTradeHosp
    # Realistic block-structured national technical matrix:
    # Tradable capital/corridor intermediates (0..3) have heavy intermediate row sums (~0.94-1.02)
    # while all 8 column VA shares sit cleanly in [0.24, 0.30] and spectral radius = 0.7255 < 1.
    A_nat = np.array([
        [0.18, 0.16, 0.16, 0.16, 0.12, 0.08, 0.08, 0.07],
        [0.18, 0.18, 0.16, 0.16, 0.12, 0.08, 0.07, 0.07],
        [0.16, 0.16, 0.16, 0.14, 0.12, 0.08, 0.08, 0.08],
        [0.14, 0.14, 0.14, 0.18, 0.10, 0.08, 0.08, 0.08],
        [0.02, 0.02, 0.02, 0.02, 0.12, 0.12, 0.12, 0.12],
        [0.02, 0.02, 0.02, 0.02, 0.06, 0.14, 0.12, 0.12],
        [0.02, 0.02, 0.02, 0.02, 0.05, 0.10, 0.12, 0.11],
        [0.02, 0.02, 0.02, 0.02, 0.04, 0.08, 0.08, 0.10],
    ], dtype=float)
    v_nat = 1.0 - A_nat.sum(axis=0)
    LQ = np.array([1.26, 0.96, 1.48, 1.14, 1.08, 1.38, 1.18, 1.12])
    r_true = np.array([0.27, 0.26, 0.31, 0.29, 0.90, 0.94, 0.92, 0.94])
    w_prog = np.array([0.38, 0.28, 0.14, 0.12, 0.04, 0.02, 0.01, 0.01])

    def metrics_from_r(r_vec):
        A_rr = np.diag(r_vec) @ A_nat
        L = np.linalg.inv(np.eye(K) - A_rr)
        gva_m = float(v_nat @ (L @ w_prog)) / float(v_nat @ w_prog)
        prog_ret_pct = float(100.0 * (w_prog @ r_vec))
        return gva_m, prog_ret_pct

    # Simulate 48 economic sub-regions x 50 quarters = 2,400 subzone-quarter observations
    # Realistic heterogeneous cyclical volatility: capital/corridor sectors (0..3) 3x more cyclical than local services (4..7)
    n_zones, n_q = 48, 50
    N_obs = n_zones * n_q
    d_sd = np.array([5.4, 5.0, 4.6, 4.4, 1.5, 1.4, 1.4, 1.3])
    L_true = np.linalg.inv(np.eye(K) - np.diag(r_true) @ A_nat)
    F_shocks = rng.normal(0.0, d_sd, (n_zones, n_q, K))
    X_idiosync = np.einsum("ij,ztj->zti", L_true, F_shocks)

    # Common national macro cycle + common regional subzone growth factor + sector-subzone FE
    macro_q = rng.normal(0.0, 2.8, n_q)
    gamma_macro = np.array([1.15, 1.10, 1.05, 0.95, 0.90, 0.85, 0.80, 0.85])
    z_common = rng.normal(0.0, 1.6, (n_zones, 1, 1))
    z_load = np.array([1.05, 1.00, 1.00, 0.95, 1.00, 0.95, 1.00, 0.95])[None, None, :]
    zone_fe = z_common * z_load + rng.normal(0.0, 0.6, (n_zones, 1, K))
    Y_panel = zone_fe + macro_q[None, :, None] * gamma_macro[None, None, :] + X_idiosync

    def demean_2way(Yp):
        return Yp - Yp.mean(axis=0, keepdims=True) - Yp.mean(axis=1, keepdims=True) + Yp.mean(axis=(0, 1), keepdims=True)

    def strip_macro_ols(Yp):
        Yd = Yp - Yp.mean(axis=1, keepdims=True)
        mc = macro_q - macro_q.mean()
        out = np.empty_like(Yd)
        for k in range(K):
            b = np.sum(Yd[:, :, k] * mc[None, :]) / (n_zones * np.dot(mc, mc))
            out[:, :, k] = Yd[:, :, k] - b * mc[None, :]
        return out

    X_2w = demean_2way(Y_panel).reshape(N_obs, K)
    S_2w = (X_2w.T @ X_2w) / N_obs

    def fit_leontief_mle(S_mat, n_eff=N_obs):
        def nll(r_vec):
            M_mat = np.eye(K) - np.diag(r_vec) @ A_nat
            sign, ld = np.linalg.slogdet(M_mat)
            if sign <= 0:
                return 1e12
            C = M_mat @ S_mat @ M_mat.T
            dh = np.diag(C)
            if np.any(dh <= 1e-12):
                return 1e12
            return 0.5 * n_eff * (np.sum(np.log(dh)) - 2.0 * ld)
        res = minimize(nll, np.full(K, 0.45), bounds=[(0.02, 1.0)] * K, method="L-BFGS-B")
        return res.x

    def fit_leontief_decorr(S_mat, weighted=False):
        iu = np.triu_indices(K, 1)
        def obj(r_vec):
            M_mat = np.eye(K) - np.diag(r_vec) @ A_nat
            C = M_mat @ S_mat @ M_mat.T
            if weighted:
                sd = np.sqrt(np.clip(np.diag(C), 1e-12, None))
                R = C / np.outer(sd, sd)
                return float(np.sum(R[iu] ** 2))
            return float(np.sum(C[iu] ** 2))
        return minimize(obj, np.full(K, 0.45), bounds=[(0.02, 1.0)] * K, method="L-BFGS-B").x

    def fit_leontief_qml_t(X_mat, df=15.0):
        n_eff = X_mat.shape[0]
        def nll(theta):
            r_vec = theta[:K]
            log_d = np.clip(theta[K:], -4.0, 6.0)
            d_vec = np.exp(log_d)
            M_mat = np.eye(K) - np.diag(r_vec) @ A_nat
            sign, ld = np.linalg.slogdet(M_mat)
            if sign <= 0:
                return 1e12
            F_hat = X_mat @ M_mat.T
            q_term = np.sum((F_hat ** 2) / d_vec[None, :], axis=1)
            ll = n_eff * ld - 0.5 * n_eff * np.sum(log_d) - 0.5 * (df + K) * np.sum(np.log1p(q_term / df))
            return -float(ll)
        r0 = r_gold
        d0 = np.diag((np.eye(K) - np.diag(r0) @ A_nat) @ S_2w @ (np.eye(K) - np.diag(r0) @ A_nat).T)
        res = minimize(nll, np.concatenate([r0, np.log(d0)]), bounds=[(0.02, 1.0)] * K + [(-4.0, 6.0)] * K, method="L-BFGS-B")
        return res.x[:K]

    truth_gm, truth_pr = metrics_from_r(r_true)
    r_gold = fit_leontief_mle(S_2w)
    gold_gm, gold_pr = metrics_from_r(r_gold)

    # 14 Defensible Variants
    fam_gm, fam_pr, fam_names = [], [], []
    def add_v(name, rv):
        gm, pr = metrics_from_r(rv)
        fam_names.append(name); fam_gm.append(gm); fam_pr.append(pr)

    add_v("Leontief_MLE_2Way", r_gold)
    add_v("Decorr_GMM_Corr", fit_leontief_decorr(S_2w, weighted=True))
    add_v("MinDist_Frobenius", fit_leontief_decorr(S_2w, weighted=False))
    add_v("Leontief_QML_t15", fit_leontief_qml_t(X_2w, df=15.0))
    add_v("Leontief_QML_t30", fit_leontief_qml_t(X_2w, df=30.0))

    X_mac = strip_macro_ols(Y_panel).reshape(N_obs, K)
    add_v("Leontief_MLE_MacroReg", fit_leontief_mle((X_mac.T @ X_mac) / N_obs))
    Y_fd = np.diff(Y_panel, axis=1)
    X_fd = (Y_fd - Y_fd.mean(axis=0, keepdims=True)).reshape(n_zones * (n_q - 1), K)
    add_v("Leontief_MLE_FirstDiff", fit_leontief_mle((X_fd.T @ X_fd) / X_fd.shape[0]))
    add_v("Decorr_GMM_FirstDiff", fit_leontief_decorr((X_fd.T @ X_fd) / X_fd.shape[0], weighted=True))

    X_e = demean_2way(Y_panel[:, :25, :]).reshape(n_zones * 25, K)
    X_l = demean_2way(Y_panel[:, 25:, :]).reshape(n_zones * 25, K)
    add_v("Leontief_MLE_Early", fit_leontief_mle((X_e.T @ X_e) / X_e.shape[0]))
    add_v("Leontief_MLE_Late", fit_leontief_mle((X_l.T @ X_l) / X_l.shape[0]))

    X_ev = demean_2way(Y_panel[0::2, :, :]).reshape((n_zones // 2) * n_q, K)
    X_od = demean_2way(Y_panel[1::2, :, :]).reshape((n_zones // 2) * n_q, K)
    add_v("Leontief_MLE_EvenZones", fit_leontief_mle((X_ev.T @ X_ev) / X_ev.shape[0]))
    add_v("Leontief_MLE_OddZones", fit_leontief_mle((X_od.T @ X_od) / X_od.shape[0]))

    lo_x, hi_x = np.quantile(X_2w, [0.01, 0.99], axis=0)
    X_win = np.clip(X_2w, lo_x, hi_x)
    add_v("Leontief_MLE_Wins1", fit_leontief_mle((X_win.T @ X_win) / N_obs))
    S_shr = 0.98 * S_2w + 0.02 * np.diag(np.diag(S_2w))
    add_v("Leontief_MLE_Shrink02", fit_leontief_mle(S_shr))

    # Rivals (SLQ, FLQ, LOO-Mean OLS [R251], Row-Normalized A_off OLS, Eq-by-Eq A_off OLS, QtrOnly FIML, Uniform FIML!)
    r_slq = np.minimum(1.0, LQ)
    def r_flq_fn(delta):
        return np.minimum(1.0, LQ * ((np.log2(1.0 + 0.22)) ** delta))
    r_flq30 = r_flq_fn(0.30)

    A_off = A_nat.copy()
    np.fill_diagonal(A_off, 0.0)

    # Leave-one-out unweighted mean OLS (R251: exact 6h 1m platform rival!)
    r_loo_ols = np.zeros(K)
    r_rn_ols = np.zeros(K)
    r_eq_ols = np.zeros(K)
    for k in range(K):
        w_loo = np.ones(K) / (K - 1.0)
        w_loo[k] = 0.0
        r_loo_ols[k] = np.clip((S_2w[k] @ w_loo) / (w_loo @ S_2w @ w_loo), 0.0, 1.0)
        w_rn = A_off[k] / A_off[k].sum()
        r_rn_ols[k] = np.clip((S_2w[k] @ w_rn) / (w_rn @ S_2w @ w_rn), 0.0, 1.0)
        w_eq = A_off[k]
        r_eq_ols[k] = np.clip((S_2w[k] @ w_eq) / (w_eq @ S_2w @ w_eq), 0.0, 1.0)

    # Quarter-only demeaned FIML (omitting subzone fixed effects)
    X_qonly = (Y_panel - Y_panel.mean(axis=0, keepdims=True)).reshape(N_obs, K)
    r_qonly = fit_leontief_mle((X_qonly.T @ X_qonly) / N_obs)

    # One-Fact Shortcut (S3): Single uniform scalar r_bar fitted by MLE across all 8 sectors
    def nll_unif(x):
        rv = np.full(K, x[0])
        M_mat = np.eye(K) - np.diag(rv) @ A_nat
        sign, ld = np.linalg.slogdet(M_mat)
        if sign <= 0:
            return 1e12
        C = M_mat @ S_2w @ M_mat.T
        dh = np.diag(C)
        return 0.5 * N_obs * (np.sum(np.log(dh)) - 2.0 * ld)
    r_unif = np.full(K, minimize(nll_unif, [0.45], bounds=[(0.02, 1.0)], method="L-BFGS-B").x[0])

    # Over-corrected S3 (excessive import leakage: drops cleanly below 1.26 floor!)
    r_over = r_gold * 0.35
    r_gen = r_gold * 0.42

    def rms_off_corr(rv):
        M_mat = np.eye(K) - np.diag(rv) @ A_nat
        C = M_mat @ S_2w @ M_mat.T
        sd = np.sqrt(np.clip(np.diag(C), 1e-12, None))
        R = C / np.outer(sd, sd)
        return float(np.sqrt(np.mean(R[np.triu_indices(K, 1)] ** 2)))

    slq_gm, slq_pr = metrics_from_r(r_slq)
    flq30_gm, flq30_pr = metrics_from_r(r_flq30)
    loo_gm, loo_pr = metrics_from_r(r_loo_ols)
    rn_gm, rn_pr = metrics_from_r(r_rn_ols)
    eq_gm, eq_pr = metrics_from_r(r_eq_ols)
    qonly_gm, qonly_pr = metrics_from_r(r_qonly)
    unif_gm, unif_pr = metrics_from_r(r_unif)
    over_gm, over_pr = metrics_from_r(r_over)
    gen_gm, gen_pr = metrics_from_r(r_gen)

    return {
        "truth": (truth_gm, truth_pr),
        "golden": (gold_gm, gold_pr),
        "family": (fam_gm, fam_pr, fam_names),
        "direct": (slq_gm, slq_pr),
        "hurried": (loo_gm, loo_pr),
        "rigorous": (rn_gm, rn_pr),
        "ofs": (unif_gm, unif_pr),
        "over": (over_gm, over_pr),
        "generous": (gen_gm, gen_pr),
        "hedge": (0.8 * loo_gm + 0.2 * gold_gm, 0.8 * loo_pr + 0.2 * gold_pr),
        "cutoff": (flq30_gm, flq30_pr),
        "cutoff:eq_ols": (eq_gm, eq_pr),
        "cutoff:qtr_fiml": (qonly_gm, qonly_pr),
        "falsif": {
            "golden": rms_off_corr(r_gold),
            "direct": rms_off_corr(r_slq),
            "hurried": rms_off_corr(r_loo_ols),
            "rigorous": rms_off_corr(r_rn_ols),
        },
        "params": {
            "r_gold": [round(float(x), 4) for x in r_gold],
            "r_unif": round(float(r_unif[0]), 4),
            "r_loo": [round(float(x), 3) for x in r_loo_ols],
            "r_rn": [round(float(x), 3) for x in r_rn_ols],
        },
    }


def build_spec():
    s1 = build_step1()
    s2 = build_step2()
    s3 = build_step3()

    lines = {
        "M1_outer_commute_gain": [35.0, 58.0],
        "M2_office_tod_uplift": [190.0, 260.0],
        "M3_regional_gva_mult": [1.26, 1.59],
    }

    gold_m = {
        "M1_outer_commute_gain": s1["golden"][0],
        "M2_office_tod_uplift": s2["golden"][0],
        "M3_regional_gva_mult": s3["golden"][0],
    }
    hurr_m = {
        "M1_outer_commute_gain": s1["hurried"][0],
        "M2_office_tod_uplift": s2["hurried"][0],
        "M3_regional_gva_mult": s3["hurried"][0],
    }

    members = {
        "M1_outer_commute_gain": {
            "lines": lines["M1_outer_commute_gain"],
            "truth": s1["truth"][0],
            "golden": s1["golden"][0],
            "family": s1["family"][0],
            "routes": {"direct": s1["direct"][0], "rigorous": s1["rigorous"][0]},
        },
        "M2_office_tod_uplift": {
            "lines": lines["M2_office_tod_uplift"],
            "truth": s2["truth"][0],
            "golden": s2["golden"][0],
            "family": s2["family"][0],
            "routes": {"direct": s2["direct"][0], "rigorous": s2["rigorous"][0]},
        },
        "M3_regional_gva_mult": {
            "lines": lines["M3_regional_gva_mult"],
            "truth": s3["truth"][0],
            "golden": s3["golden"][0],
            "family": s3["family"][0],
            "routes": {"direct": s3["direct"][0], "rigorous": s3["rigorous"][0]},
        },
    }

    s_to_m = {"S1": "M1_outer_commute_gain", "S2": "M2_office_tod_uplift", "S3": "M3_regional_gva_mult"}
    combos = [c for r in (1, 2, 3) for c in itertools.combinations(["S1", "S2", "S3"], r)]
    lattice = {}
    for c in combos:
        k = "+".join(c)
        lattice[k] = {
            m: (hurr_m[m] if s in c else gold_m[m])
            for s, m in s_to_m.items()
        }

    sides_over = {
        "S1": {**gold_m, "M1_outer_commute_gain": s1["over"][0]},
        "S2": {**gold_m, "M2_office_tod_uplift": s2["over"][0]},
        "S3": {**gold_m, "M3_regional_gva_mult": s3["over"][0]},
    }

    ofs = {
        "S1": {
            "members": {**gold_m, "M1_outer_commute_gain": s1["ofs"][0]},
            "figures": {"F1b_suburban_relief_k": s1["ofs"][1]},
        },
        "S2": {
            "members": {**gold_m, "M2_office_tod_uplift": s2["ofs"][0]},
            "figures": {"F2b_res_tod_hub_eur": s2["ofs"][1]},
        },
        "S3": {
            "members": {**gold_m, "M3_regional_gva_mult": s3["ofs"][0]},
            "figures": {"F3b_prog_retention_pct": s3["ofs"][1]},
        },
    }

    stumps = {
        "S1": {
            "axis": "against",
            "opens": "M1_outer_commute_gain",
            "said_out_loud": (
                "Workers have unobserved heterogeneous commute-time disutility across destinations, "
                "breaking Independence of Irrelevant Alternatives when clustered Outer Polder stations "
                "all enter short-commute reach simultaneously"
            ),
            "steps_left": 4,
            "precedents": ["L28", "L08"],
            "sides": {"over": sides_over["S1"]},
            "one_fact_shortcut": ofs["S1"],
        },
        "S2": {
            "axis": "who",
            "opens": "M2_office_tod_uplift",
            "said_out_loud": (
                "Unrestricted mixed-use municipal land sales clear via open ascending auctions where "
                "the winning developer sector pays the withdrawal price of the final rival bidder, so "
                "recovering unconditional single-use bid valuations requires second-order-statistic "
                "competing-risks deconvolution rather than conditional OLS or binary Heckman"
            ),
            "steps_left": 4,
            "precedents": ["L08", "L01"],
            "sides": {"over": sides_over["S2"]},
            "one_fact_shortcut": ofs["S2"],
        },
        "S3": {
            "axis": "what",
            "opens": "M3_regional_gva_mult",
            "said_out_loud": (
                "Open-economy inter-regional cross-hauling lowers tradable local supply retention far "
                "below location quotients while heterogeneous sectoral cyclicality biases both "
                "leave-one-out mean and row-normalized OLS upward, requiring full-information "
                "structural Leontief precision-matrix inversion"
            ),
            "steps_left": 4,
            "precedents": ["L26", "L08"],
            "sides": {"over": sides_over["S3"]},
            "one_fact_shortcut": ofs["S3"],
        },
    }

    run_routes = {
        "generous": {
            "M1_outer_commute_gain": s1["generous"][0],
            "M2_office_tod_uplift": s2["generous"][0],
            "M3_regional_gva_mult": s3["generous"][0],
        },
        "calibrated": {
            "none": (
                "no shipped file directly observes 2030 post-rail Outer-Branch commuting flows, "
                "exclusionary single-use station-precinct private valuations, or customs-metered regional sector imports"
            )
        },
        "hedge": {
            "M1_outer_commute_gain": s1["hedge"][0],
            "M2_office_tod_uplift": s2["hedge"][0],
            "M3_regional_gva_mult": s3["hedge"][0],
        },
        "cutoff": {
            "M1_outer_commute_gain": s1["cutoff"][0],
            "M2_office_tod_uplift": s2["cutoff"][0],
            "M3_regional_gva_mult": s3["cutoff"][0],
        },
        "cutoff:s1_pow_pivot": {
            "M1_outer_commute_gain": s1["cutoff:pow_pivot"][0],
            "M2_office_tod_uplift": s2["cutoff"][0],
            "M3_regional_gva_mult": s3["cutoff"][0],
        },
        "cutoff:s1_spl_pivot": {
            "M1_outer_commute_gain": s1["cutoff:spl_pivot"][0],
            "M2_office_tod_uplift": s2["cutoff"][0],
            "M3_regional_gva_mult": s3["cutoff"][0],
        },
        "cutoff:s2_heck_ml_own": {
            "M1_outer_commute_gain": s1["cutoff"][0],
            "M2_office_tod_uplift": s2["cutoff:heck_ml_own"][0],
            "M3_regional_gva_mult": s3["cutoff"][0],
        },
        "cutoff:s2_heck_2s_all": {
            "M1_outer_commute_gain": s1["cutoff"][0],
            "M2_office_tod_uplift": s2["cutoff:heck_2s_all"][0],
            "M3_regional_gva_mult": s3["cutoff"][0],
        },
        "cutoff:s2_quad_ols": {
            "M1_outer_commute_gain": s1["cutoff"][0],
            "M2_office_tod_uplift": s2["cutoff:quad_ols"][0],
            "M3_regional_gva_mult": s3["cutoff"][0],
        },
        "cutoff:s3_eq_ols": {
            "M1_outer_commute_gain": s1["cutoff"][0],
            "M2_office_tod_uplift": s2["cutoff"][0],
            "M3_regional_gva_mult": s3["cutoff:eq_ols"][0],
        },
        "cutoff:s3_qtr_fiml": {
            "M1_outer_commute_gain": s1["cutoff"][0],
            "M2_office_tod_uplift": s2["cutoff"][0],
            "M3_regional_gva_mult": s3["cutoff:qtr_fiml"][0],
        },
    }

    def sec_fig_lattice(stump_id, gold_val, hurr_val):
        return {"+".join(c): (hurr_val if stump_id in c else gold_val) for c in combos}

    figures = [
        {"id": "F1a_outer_gain_k", "step": "R1", "weight": 1.0, "member": "M1_outer_commute_gain"},
        {
            "id": "F1b_suburban_relief_k", "step": "R1", "weight": 1.0,
            "golden": s1["golden"][1], "family": s1["family"][1],
            "lattice": sec_fig_lattice("S1", s1["golden"][1], s1["hurried"][1]),
            "routes": {
                "rigorous": s1["rigorous"][1], "generous": s1["generous"][1],
                "hedge": s1["hedge"][1], "cutoff": s1["cutoff"][1],
                "cutoff:s1_pow_pivot": s1["cutoff:pow_pivot"][1],
                "cutoff:s1_spl_pivot": s1["cutoff:spl_pivot"][1],
            },
        },
        {"id": "F2a_office_uplift_pct", "step": "R2", "weight": 1.0, "member": "M2_office_tod_uplift"},
        {
            "id": "F2b_res_tod_hub_eur", "step": "R2", "weight": 1.0,
            "golden": s2["golden"][1], "family": s2["family"][1],
            "lattice": sec_fig_lattice("S2", s2["golden"][1], s2["hurried"][1]),
            "routes": {
                "rigorous": s2["rigorous"][1], "generous": s2["generous"][1],
                "hedge": s2["hedge"][1], "cutoff": s2["cutoff"][1],
                "cutoff:s2_heck_ml_own": s2["cutoff:heck_ml_own"][1],
                "cutoff:s2_heck_2s_all": s2["cutoff:heck_2s_all"][1],
                "cutoff:s2_quad_ols": s2["cutoff:quad_ols"][1],
            },
        },
        {"id": "F3a_regional_gva_mult", "step": "R3", "weight": 1.0, "member": "M3_regional_gva_mult"},
        {
            "id": "F3b_prog_retention_pct", "step": "R3", "weight": 1.0,
            "golden": s3["golden"][1], "family": s3["family"][1],
            "lattice": sec_fig_lattice("S3", s3["golden"][1], s3["hurried"][1]),
            "routes": {
                "rigorous": s3["rigorous"][1], "generous": s3["generous"][1],
                "hedge": s3["hedge"][1], "cutoff": s3["cutoff"][1],
                "cutoff:s3_eq_ols": s3["cutoff:eq_ols"][1],
                "cutoff:s3_qtr_fiml": s3["cutoff:qtr_fiml"][1],
            },
        },
    ]

    def comp_falsif(key):
        return s1["falsif"][key] + s2["falsif"][key] + s3["falsif"][key]

    falsification = {
        "check": (
            "Composite three-system structural-invariant violation: Step 1 choice-set congestion "
            "residual slope + Step 2 cross-sector exclusion-shifter Office-price leakage + "
            "Step 3 Leontief structural-shock off-diagonal RMS correlation (truth = 0.0)"
        ),
        "observes_target": False,
        "truth": 0.0,
        "golden": comp_falsif("golden"),
        "rivals": {
            "direct": comp_falsif("direct"),
            "hurried": comp_falsif("hurried"),
            "rigorous": comp_falsif("rigorous"),
        },
    }

    spec = {
        "task": "ag_task4",
        "rubric": "v6",
        "profile": "each",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "steps": {
            "R1": {"title": "2030 Outer Polder Branch commuting gain and suburban ring relief", "stumps": ["S1"], "share": 25.0},
            "R2": {"title": "Dedicated transit-oriented station-precinct land-value capture", "stumps": ["S2"], "share": 25.0},
            "R3": {"title": "Metropolitan input-output cross-hauling and regional GVA multiplier", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "falsification": falsification,
        "run_routes": run_routes,
    }
    return spec, {"s1": s1, "s2": s2, "s3": s3}


if __name__ == "__main__":
    spec, details = build_spec()
    if "--details" in sys.argv:
        for k, d in details.items():
            print(f"\n--- {k.upper()} DETAILS ---")
            print("truth:   ", [round(x, 4) for x in d["truth"]])
            print("golden:  ", [round(x, 4) for x in d["golden"]])
            print("direct:  ", [round(x, 4) for x in d["direct"]])
            print("hurried: ", [round(x, 4) for x in d["hurried"]])
            print("rigorous:", [round(x, 4) for x in d["rigorous"]])
            print("ofs:     ", [round(x, 4) for x in d["ofs"]])
            print("over:    ", [round(x, 4) for x in d["over"]])
            print("generous:", [round(x, 4) for x in d["generous"]])
            print("hedge:   ", [round(x, 4) for x in d["hedge"]])
            print("cutoff:  ", [round(x, 4) for x in d["cutoff"]])
            print("falsif:  ", {fk: round(fv, 4) for fk, fv in d["falsif"].items()})
            print("params:  ", d["params"])
            print("family (14 variants):")
            for nm, v1, v2 in zip(d["family"][2], d["family"][0], d["family"][1]):
                print(f"   {nm:26s}: {v1:8.3f} | {v2:8.3f}")
    sys.exit(corelib.run(spec))
