#!/usr/bin/env python3
"""ag_task4 (architecture v3) generator/core.py -- Stump core proof for corelib.run(spec).

Domain: Urban & Regional Science (accessibility-agglomeration-location-analysis)
Objective: Opportunity Sizing & Decision Support (opportunity-sizing-decision)
Setting: Rijn-Schie Metropolitan Spatial Planning Authority (RSMSA), Netherlands (EUR)
Decision: Select the 2027-2032 Deltalijn Rapid-Rail Corridor Phasing & TOD Zoning Plan
          across three strictly independent Urban & Regional Science empirical models:
  - Step 1 (R1, hard, S1, axis=against, 25 pts):
      Non-IIA Random-Coefficient Spatial Commuting Sorting (Mixed-Logit Gravity vs.
      Flexible Spline/Tanner-Gamma PPML) forecasting 2030 Outer Polder Branch daily
      rail-corridor commuter gain and commuter-weighted effective accessibility gain.
  - Step 2 (R2, hard, S2, axis=who, 25 pts):
      Alonso 3-Sector Competing-Bid Upper-Envelope Land-Auction Equilibrium (Structural
      Competing-Bid MLE vs. Stratified Hedonic OLS/Quadratic/All-Feature Regressions)
      estimating dedicated Commercial-Office TOD station-precinct land-value uplift (%)
      and dedicated Residential station-hub equilibrium land value (EUR/m^2).
  - Step 3 (R3, hard, S3, axis=what, 25 pts):
      Full-Information Structural Regional Input-Output Leontief Precision-Matrix MLE
      (recovering asymmetric cross-hauling regional purchase coefficients r_k vs.
      Flegg/Simple Location Quotients and equation-by-equation OLS) sizing the
      Deltalijn Capital Programme Type-I Regional GVA Multiplier and local supply retention.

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
    res_xy[11:24] = rng.normal([-7.0, 5.5], [7.5, 6.0], (13, 2)) # 13 varied suburban wards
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
    base_outer = T_obs[:22, 24:].sum() / 1000.0

    # Two distinct graded metrics for Step 1:
    # (1) M1_outer_commute_gain: incremental 2030 daily Outer-Branch commuter gain from core hubs (thousands/day)
    # (2) F1b_commute_hrs_saved_k: total metropolitan daily commute hours saved across all 48 hubs (thousands of hours/day)
    base_tot_hrs_k = float(np.sum(T_obs * tau) / 60000.0)
    def outer_gain_k(P_post):
        return float((W_hub[:22, None] * P_post[:22, 24:]).sum() / 1000.0 - base_outer)

    def commute_hrs_saved_k(P_base, P_post):
        # Expected net reduction in total daily commute hours across all 48 hubs (thousands of hrs/day)
        h0 = np.sum((W_hub[:, None] * P_base) * tau) / 60000.0
        h1 = np.sum((W_hub[:, None] * P_post) * tau_2030) / 60000.0
        return float(h0 - h1)

    # Truth
    truth_gain = outer_gain_k(P_2030_true)
    truth_acc = commute_hrs_saved_k(P_true, P_2030_true)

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
            betas = np.exp(mu_b + sig_b * z_nd)  # (Q,)
            u = d[None, None, :] - betas[:, None, None] * t0[None, :, :]  # (Q, Mm, J)
            lp = u - logsumexp(u, axis=-1, keepdims=True)
            pq = np.exp(lp)  # (Q, Mm, J)
            P = np.tensordot(p_wt, pq, axes=([0], [0]))  # (Mm, J)
            P_safe = np.clip(P, 1e-15, 1.0)
            nll = -np.sum(Tm * np.log(P_safe))
            # Posterior weight r_qmj = (T_mj / P_mj) * p_wt[q] * pq[q, m, j]
            ratio = Tm / P_safe  # (Mm, J)
            W_qmj = p_wt[:, None, None] * pq * ratio[None, :, :]  # (Q, Mm, J)
            # d log pq / d u_k = 1_{k=j} - pq_{qmk}
            sum_W_qm = W_qmj.sum(axis=-1, keepdims=True)  # (Q, Mm, 1)
            grad_u = W_qmj - sum_W_qm * pq  # (Q, Mm, J), note nll has minus sign
            g_d = -grad_u.sum(axis=(0, 1))[1:]
            # du / d beta_q = -t0
            g_beta = -np.sum(grad_u * (-t0[None, :, :]), axis=(1, 2))  # (Q,)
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
        return res.fun, d_hat, mu_h, sig_h, p0, p1, outer_gain_k(p1), commute_hrs_saved_k(p0, p1)

    # Parametric distribution variants (Gamma, Weibull, Inverse-Gaussian via quantile quadrature + hybrid analytic/2D-FD grad)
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
        p0 = ml_probs_betas(d_h, betas_h, p_wt, tau)
        p1 = ml_probs_betas(d_h, betas_h, p_wt, tau_2030)
        return outer_gain_k(p1), commute_hrs_saved_k(p0, p1)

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
        p0 = ml_probs_betas(d_h, betas_h, w_h, tau)
        p1 = ml_probs_betas(d_h, betas_h, w_h, tau_2030)
        return outer_gain_k(p1), commute_hrs_saved_k(p0, p1)

    # Golden: LogNormal Mixed Logit (20-node GH)
    nll_gold, d_gold, mu_gold, sig_gold, p0_gold, p1_gold, gold_gain, gold_acc = fit_lognorm_ml(T_obs, tau, tau_2030, n_nodes=20)

    # 14 Defensible Variants
    fam_gain, fam_acc, fam_names = [], [], []
    def add_v(name, g, a):
        fam_names.append(name); fam_gain.append(g); fam_acc.append(a)

    add_v("LogNormal_GH20", gold_gain, gold_acc)
    for nn in (12, 32, 48):
        _, _, _, _, _, _, g, a = fit_lognorm_ml(T_obs, tau, tau_2030, n_nodes=nn)
        add_v(f"LogNormal_GH{nn}", g, a)
    for nn in (30, 60):
        _, _, _, _, _, _, g, a = fit_lognorm_ml(T_obs, tau, tau_2030, n_nodes=nn, qmc=True)
        add_v(f"LogNormal_QMC{nn}", g, a)
    for dk in ("gamma", "weibull", "invgauss"):
        g, a = fit_param_ml(dk)
        add_v(f"{dk.capitalize()}_ML", g, a)
    for kc in (3, 4, 5):
        g, a = fit_lc_ml(kc)
        add_v(f"LatentClass_K{kc}", g, a)
    ord_w = np.argsort(W_hub)
    m_drop_sm = np.ones(M, dtype=bool); m_drop_sm[ord_w[:5]] = False
    m_drop_lg = np.ones(M, dtype=bool); m_drop_lg[ord_w[-5:]] = False
    _, _, _, _, _, _, g, a = fit_lognorm_ml(T_obs, tau, tau_2030, n_nodes=20, hub_mask=m_drop_sm)
    add_v("LogNormal_Drop5SmallHubs", g, a)
    _, _, _, _, _, _, g, a = fit_lognorm_ml(T_obs, tau, tau_2030, n_nodes=20, hub_mask=m_drop_lg)
    add_v("LogNormal_Drop5LargeHubs", g, a)

    # IIA Rivals (analytic grad PPML)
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
        return res.fun, p0, p1, outer_gain_k(p1), commute_hrs_saved_k(p0, p1)

    _, p0_exp, _, exp_gain, exp_acc = fit_ppml(lambda t: (-t)[..., None])
    _, p0_pow, _, pow_gain, pow_acc = fit_ppml(lambda t: (-np.log(t))[..., None])
    _, p0_tan, _, tan_gain, tan_acc = fit_ppml(lambda t: np.stack([-t, -np.log(t)], axis=-1))
    knots = np.quantile(tau, [0.15, 0.30, 0.50, 0.70, 0.85])
    def spline_basis(t):
        cols = [-t, -t**2/100.0, -t**3/10000.0] + [-np.maximum(0.0, t - k)**3/10000.0 for k in knots]
        return np.stack(cols, axis=-1)
    _, p0_spl, _, spl_gain, spl_acc = fit_ppml(spline_basis)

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
        u0 = d[None, :] - bm[:, None] * tau
        p0 = np.exp(u0 - logsumexp(u0, axis=1, keepdims=True))
        u1 = d[None, :] - bm[:, None] * tau_2030
        p1 = np.exp(u1 - logsumexp(u1, axis=1, keepdims=True))
        return outer_gain_k(p1), commute_hrs_saved_k(p0, p1)

    ofs_gain, ofs_acc = fit_origin_slope_ppml()

    # Cutoff routes on Step 1 (analytic grad)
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
        u0 = d[None, :] - b * tau
        p0 = np.exp(u0 - logsumexp(u0, axis=1, keepdims=True))
        u1 = d[None, :] - b * tau_2030
        p1 = np.exp(u1 - logsumexp(u1, axis=1, keepdims=True))
        return outer_gain_k(p1), commute_hrs_saved_k(p0, p1)

    cut35_gain, cut35_acc = fit_ppml_cutoff(35.0)
    cut45_gain, cut45_acc = fit_ppml_cutoff(45.0)

    # Over-corrected S1 (over-correcting IIA cannibalization via rigid Outer-Polder nesting lambda_nest=0.22,
    # treating the 6 Outer Polder wards as near-perfect substitutes -> collapses gain cleanly below 35k floor!)
    def nested_outer_probs(delta, mu_b, sig_b, tau_mat, lam_nest):
        betas = np.exp(mu_b + sig_b * gh20_z)
        u = delta[None, None, :] - betas[:, None, None] * tau_mat[None, :, :]  # (Q, M, J)
        u_in = u[:, :, :24]
        u_out = u[:, :, 24:]
        iv_out = lam_nest * logsumexp(u_out / lam_nest, axis=-1, keepdims=True)  # (Q, M, 1)
        denom = logsumexp(np.concatenate([u_in, iv_out], axis=-1), axis=-1, keepdims=True)
        p_in = np.exp(u_in - denom)
        p_nest = np.exp(iv_out - denom)
        p_cond_out = np.exp(u_out / lam_nest - logsumexp(u_out / lam_nest, axis=-1, keepdims=True))
        pq = np.concatenate([p_in, p_nest * p_cond_out], axis=-1)
        return np.tensordot(gh20_p, pq, axes=([0], [0]))

    gh20_x, gh20_w = np.polynomial.hermite.hermgauss(20)
    gh20_z, gh20_p = np.sqrt(2.0) * gh20_x, gh20_w / np.sqrt(np.pi)
    p0_over = nested_outer_probs(d_gold, mu_gold, sig_gold, tau, lam_nest=0.20)
    p1_over = nested_outer_probs(d_gold, mu_gold, sig_gold, tau_2030, lam_nest=0.20)
    over_gain = outer_gain_k(p1_over)
    over_acc = commute_hrs_saved_k(p0_over, p1_over)

    p0_gen = nested_outer_probs(d_gold, mu_gold, sig_gold, tau, lam_nest=0.25)
    p1_gen = nested_outer_probs(d_gold, mu_gold, sig_gold, tau_2030, lam_nest=0.25)
    gen_gain = outer_gain_k(p1_gen)
    gen_acc = commute_hrs_saved_k(p0_gen, p1_gen)

    # Falsification diagnostic: Choice-Set Congestion Orthogonality
    C_mj = np.sum(np.exp(-0.10 * tau)[:, None, :] * (1.0 - np.eye(J)[None, :, :]), axis=-1)
    cm = (tau < 18.0) & (T_obs > 5)
    def cong_abs_slope(p0):
        y = np.log(T_obs[cm] / (W_hub[:, None] * p0)[cm])
        x = np.log(C_mj[cm])
        x = x - x.mean()
        return float(abs(np.dot(x, y) / np.dot(x, x)))

    return {
        "truth": (truth_gain, truth_acc),
        "golden": (gold_gain, gold_acc),
        "family": (fam_gain, fam_acc, fam_names),
        "direct": (exp_gain, exp_acc),
        "hurried": (tan_gain, tan_acc),
        "rigorous": (spl_gain, spl_acc),
        "ofs": (ofs_gain, ofs_acc),
        "over": (over_gain, over_acc),
        "generous": (gen_gain, gen_acc),
        "hedge": (0.8 * tan_gain + 0.2 * gold_gain, 0.8 * tan_acc + 0.2 * gold_acc),
        "cutoff": (cut45_gain, cut45_acc),
        "cutoff:tau35": (cut35_gain, cut35_acc),
        "cutoff:tau45": (cut45_gain, cut45_acc),
        "falsif": {
            "golden": cong_abs_slope(p0_gold),
            "direct": cong_abs_slope(p0_exp),
            "rigorous": cong_abs_slope(p0_spl),
            "hurried": cong_abs_slope(p0_tan),
        },
        "params": {"mu_b": float(mu_gold), "sig_b": float(sig_gold), "base_outer_k": float(base_outer)},
    }


# ==============================================================================
# STEP 2: Alonso 3-Sector Competing-Bid Upper-Envelope Land-Auction Equilibrium
# ==============================================================================
def build_step2():
    rng = np.random.default_rng(SEED_S2)
    N = 20000
    A = rng.normal(0.0, 0.95, N)
    X = rng.normal(0.0, 1.0, N)
    Z0 = rng.normal(0.0, 1.0, N)  # Office-only (fiber-optic trunk / glass floorplate grade)
    Z1 = rng.normal(0.0, 1.0, N)  # Logistics-only (arterial heavy-freight ramp clearance)
    Z2 = rng.normal(0.0, 1.0, N)  # Residential-only (canal-park / primary-school frontage)

    a_true = np.array([6.25, 6.45, 6.60])
    b_true = np.array([0.78, 0.25, 0.14])
    g_true = np.array([0.15, 0.14, 0.16])
    z_true = np.array([0.42, 0.40, 0.40])
    sig_true = np.array([0.42, 0.26, 0.44])

    mu0 = a_true[0] + b_true[0] * A + g_true[0] * X + z_true[0] * Z0
    mu1 = a_true[1] + b_true[1] * A + g_true[1] * X + z_true[1] * Z1
    mu2 = a_true[2] + b_true[2] * A + g_true[2] * X + z_true[2] * Z2

    B0 = mu0 + rng.normal(0.0, sig_true[0], N)
    B1 = mu1 + rng.normal(0.0, sig_true[1], N)
    B2 = mu2 + rng.normal(0.0, sig_true[2], N)
    bids = np.column_stack([B0, B1, B2])
    win = np.argmax(bids, axis=1)
    y_obs = np.max(bids, axis=1)
    Zs = [Z0, Z1, Z2]

    A_pre, A_post, A_hub = -0.60, 0.90, 1.15
    X_ref, Z2_ref = 0.10, 0.15

    def off_uplift_pct(b0, b0_q=0.0):
        return float(100.0 * (np.exp(b0 * (A_post - A_pre) + b0_q * (A_post**2 - A_pre**2)) - 1.0))

    def res_hub_eur(a2, b2, g2, z2, s2, b2_q=0.0):
        return float(np.exp(a2 + b2 * A_hub + b2_q * A_hub**2 + g2 * X_ref + z2 * Z2_ref + 0.5 * s2**2))

    truth_up = off_uplift_pct(b_true[0])
    truth_res = res_hub_eur(a_true[2], b_true[2], g_true[2], z_true[2], sig_true[2])

    # Fast analytical-gradient Alonso 3-Sector Competing-Bid Normal MLE
    def fit_alonso_normal(mask=None, quad=False):
        if mask is None:
            mask = np.ones(N, dtype=bool)
        Am, Xm, ym, wm = A[mask], X[mask], y_obs[mask], win[mask]
        Zsm = [z[mask] for z in Zs]
        Nm = len(ym)
        idx = np.arange(Nm)
        k_cols = 6 if quad else 5

        def nll_and_grad(theta):
            p = theta.reshape(3, k_cols)
            sigs = np.exp(np.clip(p[:, -1], -3.0, 1.5))
            mus = np.empty((Nm, 3))
            for k in range(3):
                if quad:
                    mus[:, k] = p[k, 0] + p[k, 1] * Am + p[k, 2] * (Am**2) + p[k, 3] * Xm + p[k, 4] * Zsm[k]
                else:
                    mus[:, k] = p[k, 0] + p[k, 1] * Am + p[k, 2] * Xm + p[k, 3] * Zsm[k]
            z = (ym[:, None] - mus) / sigs[None, :]
            z_w = z[idx, wm]
            lpdf_w = -0.5 * np.log(2.0 * np.pi) - 0.5 * z_w**2 - np.log(sigs[wm])
            lcdf = norm.logcdf(z)
            ll = np.sum(lpdf_w) + np.sum(lcdf) - np.sum(lcdf[idx, wm])
            imr = np.exp(np.clip(-0.5 * np.log(2.0 * np.pi) - 0.5 * z**2 - lcdf, -50.0, 50.0))
            d_ll_dz = imr.copy()
            d_ll_dz[idx, wm] = -z_w
            d_nll_dmu = d_ll_dz / sigs[None, :]
            grad = np.zeros_like(p)
            for k in range(3):
                gk = d_nll_dmu[:, k]
                is_w = (wm == k).astype(float)
                if quad:
                    grad[k, 0] = np.sum(gk)
                    grad[k, 1] = np.sum(gk * Am)
                    grad[k, 2] = np.sum(gk * (Am**2))
                    grad[k, 3] = np.sum(gk * Xm)
                    grad[k, 4] = np.sum(gk * Zsm[k])
                else:
                    grad[k, 0] = np.sum(gk)
                    grad[k, 1] = np.sum(gk * Am)
                    grad[k, 2] = np.sum(gk * Xm)
                    grad[k, 3] = np.sum(gk * Zsm[k])
                grad[k, -1] = np.sum(d_ll_dz[:, k] * z[:, k]) + np.sum(is_w)
            return -ll, grad.ravel()

        if quad:
            init = np.array([
                [6.25, 0.75, 0.0, 0.15, 0.40, np.log(0.42)],
                [6.45, 0.25, 0.0, 0.14, 0.40, np.log(0.26)],
                [6.60, 0.15, 0.0, 0.16, 0.40, np.log(0.44)],
            ]).ravel()
        else:
            init = np.array([
                [6.25, 0.75, 0.15, 0.40, np.log(0.42)],
                [6.45, 0.25, 0.14, 0.40, np.log(0.26)],
                [6.60, 0.15, 0.16, 0.40, np.log(0.44)],
            ]).ravel()
        res = minimize(nll_and_grad, init, jac=True, method="BFGS")
        p = res.x.reshape(3, k_cols)
        sigs = np.exp(np.clip(p[:, -1], -3.0, 1.5))
        if quad:
            up = off_uplift_pct(p[0, 1], p[0, 2])
            vr = res_hub_eur(p[2, 0], p[2, 1], p[2, 3], p[2, 4], sigs[2], p[2, 2])
        else:
            up = off_uplift_pct(p[0, 1])
            vr = res_hub_eur(p[2, 0], p[2, 1], p[2, 2], p[2, 3], sigs[2])
        return p, sigs, up, vr

    # Heavy-tailed Student-t and Logistic competing-bid variants WITH EXACT ANALYTIC GRADIENTS
    def fit_alonso_dist(kind, df=15.0):
        idx = np.arange(N)
        def nll_and_grad(theta):
            p = theta.reshape(3, 5)
            sigs = np.exp(np.clip(p[:, 4], -3.0, 1.5))
            mus = np.column_stack([p[k, 0] + p[k, 1] * A + p[k, 2] * X + p[k, 3] * Zs[k] for k in range(3)])
            z = (y_obs[:, None] - mus) / sigs[None, :]
            zw = z[idx, win]
            if kind == "t":
                lpdf_all = tdist.logpdf(z, df=df)
                lcdf_all = tdist.logcdf(z, df=df)
                ll = np.sum(lpdf_all[idx, win] - np.log(sigs[win])) + np.sum(lcdf_all) - np.sum(lcdf_all[idx, win])
                d_ll_dz = np.exp(np.clip(lpdf_all - lcdf_all, -50.0, 50.0))
                d_ll_dz[idx, win] = -(df + 1.0) * zw / (df + zw**2)
            elif kind == "logistic":
                # F(z) = expit(z); log F(z) = -logaddexp(0, -z); f(z)/F(z) = 1 - expit(z) = expit(-z)
                # d/dz log f(z) = -1 + 2*expit(-z) = 1 - 2*expit(z)
                lcdf_all = -np.logaddexp(0.0, -z)
                lpdf_w = -zw - 2.0 * np.logaddexp(0.0, -zw) - np.log(sigs[win])
                ll = np.sum(lpdf_w) + np.sum(lcdf_all) - np.sum(lcdf_all[idx, win])
                d_ll_dz = expit(-z)
                d_ll_dz[idx, win] = 1.0 - 2.0 * expit(zw)
            else:
                raise ValueError(kind)
            d_nll_dmu = d_ll_dz / sigs[None, :]
            grad = np.zeros_like(p)
            for k in range(3):
                gk = d_nll_dmu[:, k]
                grad[k, 0] = np.sum(gk)
                grad[k, 1] = np.sum(gk * A)
                grad[k, 2] = np.sum(gk * X)
                grad[k, 3] = np.sum(gk * Zs[k])
                grad[k, 4] = np.sum(d_ll_dz[:, k] * z[:, k]) + np.sum(win == k)
            return -float(ll), grad.ravel()
        init = p_gold.copy()
        if kind == "logistic":
            init[:, 4] = np.log(np.exp(init[:, 4]) * np.sqrt(3.0) / np.pi)
        res = minimize(nll_and_grad, init.ravel(), jac=True, method="BFGS")
        p = res.x.reshape(3, 5)
        sigs = np.exp(np.clip(p[:, 4], -3.0, 1.5))
        sd2 = sigs[2] * (np.sqrt(df / (df - 2.0)) if kind == "t" else np.pi / np.sqrt(3.0))
        return off_uplift_pct(p[0, 1]), res_hub_eur(p[2, 0], p[2, 1], p[2, 2], p[2, 3], sd2)

    # Correlated Trivariate-Normal Alonso MLE WITH EXACT ANALYTIC GRADIENT (8-node GH)
    def fit_alonso_corr():
        gx, gw = np.polynomial.hermite.hermgauss(8)
        gz, gp = np.sqrt(2.0) * gx, gw / np.sqrt(np.pi)
        Q = len(gz)
        idx = np.arange(N)
        def nll_and_grad(theta):
            p = theta[:15].reshape(3, 5)
            lam = theta[15:18]
            sigs = np.exp(np.clip(p[:, 4], -3.0, 1.5))
            mus = np.column_stack([p[k, 0] + p[k, 1] * A + p[k, 2] * X + p[k, 3] * Zs[k] for k in range(3)])
            log_liks = np.empty((Q, N))
            d_ll_dz_all = np.empty((Q, N, 3))
            z_all = np.empty((Q, N, 3))
            for q in range(Q):
                zq = gz[q]
                z = (y_obs[:, None] - (mus + lam[None, :] * zq)) / sigs[None, :]
                z_all[q] = z
                zw = z[idx, win]
                lpdf_w = -0.5 * np.log(2.0 * np.pi) - 0.5 * zw**2 - np.log(sigs[win])
                lcdf = norm.logcdf(z)
                log_liks[q] = lpdf_w + lcdf.sum(axis=1) - lcdf[idx, win] + np.log(gp[q])
                imr = np.exp(np.clip(-0.5 * np.log(2.0 * np.pi) - 0.5 * z**2 - lcdf, -50.0, 50.0))
                imr[idx, win] = -zw
                d_ll_dz_all[q] = imr
            lse = logsumexp(log_liks, axis=0)
            wq = np.exp(log_liks - lse[None, :])  # (Q, N)
            # Expected d_ll_dz across posterior weights wq
            E_dll_dz = np.einsum("qn,qnk->nk", wq, d_ll_dz_all)
            E_dll_dz_z = np.einsum("qn,qnk,qnk->nk", wq, d_ll_dz_all, z_all)
            E_dll_dz_zq = np.einsum("qn,q,qnk->nk", wq, gz, d_ll_dz_all)
            d_nll_dmu = E_dll_dz / sigs[None, :]
            grad_p = np.zeros_like(p)
            grad_lam = np.zeros(3)
            for k in range(3):
                gk = d_nll_dmu[:, k]
                grad_p[k, 0] = np.sum(gk)
                grad_p[k, 1] = np.sum(gk * A)
                grad_p[k, 2] = np.sum(gk * X)
                grad_p[k, 3] = np.sum(gk * Zs[k])
                grad_p[k, 4] = np.sum(E_dll_dz_z[:, k]) + np.sum(win == k)
                grad_lam[k] = np.sum(E_dll_dz_zq[:, k]) / sigs[k]
            return -float(np.sum(lse)), np.concatenate([grad_p.ravel(), grad_lam])
        init = np.concatenate([p_gold.ravel(), [0.02, 0.01, 0.02]])
        res = minimize(nll_and_grad, init, jac=True, method="BFGS", options={"maxiter": 60})
        p = res.x[:15].reshape(3, 5)
        lam = res.x[15:18]
        sigs = np.exp(np.clip(p[:, 4], -3.0, 1.5))
        tot_s2 = np.sqrt(sigs[2]**2 + lam[2]**2)
        return off_uplift_pct(p[0, 1]), res_hub_eur(p[2, 0], p[2, 1], p[2, 2], p[2, 3], tot_s2)

    # Dahl (2002) & Lee (1983) / BFG (2007) Multinomial Selectivity Control Functions
    W_mnl = np.column_stack([np.ones(N), A, X, Z0, Z1, Z2])
    def fit_mnl_probs():
        def nll_g(theta):
            B = theta.reshape(2, W_mnl.shape[1])
            U = np.column_stack([np.zeros(N), W_mnl @ B[0], W_mnl @ B[1]])
            lp = U - logsumexp(U, axis=1, keepdims=True)
            P = np.exp(lp)
            nll = -np.sum(lp[np.arange(N), win])
            Y = np.column_stack([(win == 1).astype(float), (win == 2).astype(float)])
            G = (P[:, 1:] - Y).T @ W_mnl
            return nll, G.ravel()
        res = minimize(nll_g, np.zeros(2 * W_mnl.shape[1]), jac=True, method="BFGS")
        B = res.x.reshape(2, W_mnl.shape[1])
        U = np.column_stack([np.zeros(N), W_mnl @ B[0], W_mnl @ B[1]])
        return np.exp(U - logsumexp(U, axis=1, keepdims=True))

    P_mnl = fit_mnl_probs()
    m0, m2 = (win == 0), (win == 2)

    def fit_dahl(deg=2):
        def run_sec(mask, Z_own, p_own, p_other):
            q = 1.0 - p_own[mask]
            po = p_other[mask]
            cols = [np.ones(mask.sum()), A[mask], X[mask], Z_own[mask], q, q**2]
            if deg >= 3:
                cols.append(q**3)
            cols.append(q * po)
            Xd = np.column_stack(cols)
            c, *_ = np.linalg.lstsq(Xd, y_obs[mask], rcond=None)
            hi = mask & (p_own > 0.65)
            pred_hi = c[0] + c[1] * A[hi] + c[2] * X[hi] + c[3] * Z_own[hi]
            s_hi = float(np.std(y_obs[hi] - pred_hi))
            return c, s_hi
        c0, _ = run_sec(m0, Z0, P_mnl[:, 0], P_mnl[:, 2])
        c2, s2 = run_sec(m2, Z2, P_mnl[:, 2], P_mnl[:, 0])
        return off_uplift_pct(c0[1]), res_hub_eur(c2[0], c2[1], c2[2], c2[3], s2)

    def fit_lee_bfg():
        def run_sec(mask, Z_own, p_own):
            pk = np.clip(p_own[mask], 1e-6, 1.0 - 1e-6)
            z_star = norm.ppf(pk)
            lam = norm.pdf(z_star) / pk
            Xl = np.column_stack([np.ones(mask.sum()), A[mask], X[mask], Z_own[mask], lam])
            c, *_ = np.linalg.lstsq(Xl, y_obs[mask], rcond=None)
            resid = y_obs[mask] - Xl @ c
            s_u = float(np.sqrt(max(1e-4, np.mean(resid**2) + (c[4]**2) * np.mean(lam * (lam + z_star)))))
            return c, s_u
        c0, _ = run_sec(m0, Z0, P_mnl[:, 0])
        c2, s2 = run_sec(m2, Z2, P_mnl[:, 2])
        return off_uplift_pct(c0[1]), res_hub_eur(c2[0], c2[1], c2[2], c2[3], s2)

    # Golden
    p_gold, sigs_gold, gold_up, gold_res = fit_alonso_normal()

    # 14 Defensible Variants
    fam_up, fam_res, fam_names = [], [], []
    def add_v(name, u, r):
        fam_names.append(name); fam_up.append(u); fam_res.append(r)

    add_v("Alonso_Normal_MLE", gold_up, gold_res)
    u, r = fit_alonso_corr(); add_v("Alonso_Correlated_MLE", u, r)
    u, r = fit_alonso_dist("t", 15.0); add_v("Alonso_StudentT15_MLE", u, r)
    u, r = fit_alonso_dist("t", 25.0); add_v("Alonso_StudentT25_MLE", u, r)
    u, r = fit_alonso_dist("t", 40.0); add_v("Alonso_StudentT40_MLE", u, r)
    u, r = fit_alonso_dist("logistic"); add_v("Alonso_Logistic_MLE", u, r)
    _, _, u, r = fit_alonso_normal(quad=True); add_v("Alonso_QuadGuard_MLE", u, r)
    lo_x, hi_x = np.quantile(X, [0.01, 0.99])
    _, _, u, r = fit_alonso_normal(mask=(X >= lo_x) & (X <= hi_x)); add_v("Alonso_TrimX_1_99", u, r)
    _, _, u, r = fit_alonso_normal(mask=(np.arange(N) < N // 2)); add_v("Alonso_EarlyHalf", u, r)
    _, _, u, r = fit_alonso_normal(mask=(np.arange(N) >= N // 2)); add_v("Alonso_LateHalf", u, r)
    _, _, u, r = fit_alonso_normal(mask=(np.abs(A) <= 2.2)); add_v("Alonso_CoreSupport", u, r)
    u, r = fit_dahl(deg=2); add_v("Dahl_Poly2_CF", u, r)
    u, r = fit_dahl(deg=3); add_v("Dahl_Poly3_CF", u, r)
    u, r = fit_lee_bfg(); add_v("Lee1983_MNL_IMR", u, r)

    # Naive / Hurried / Rigorous Rivals
    X0 = np.column_stack([np.ones(m0.sum()), A[m0], X[m0], Z0[m0]])
    c0, *_ = np.linalg.lstsq(X0, y_obs[m0], rcond=None)
    X2 = np.column_stack([np.ones(m2.sum()), A[m2], X[m2], Z2[m2]])
    c2, *_ = np.linalg.lstsq(X2, y_obs[m2], rcond=None)
    s2_ols = float(np.std(y_obs[m2] - X2 @ c2))
    naive_up, naive_res = off_uplift_pct(c0[1]), res_hub_eur(*c2, s2_ols)

    X0_all = np.column_stack([np.ones(m0.sum()), A[m0], A[m0]**2, X[m0], Z0[m0], Z1[m0], Z2[m0]])
    c0_all, *_ = np.linalg.lstsq(X0_all, y_obs[m0], rcond=None)
    X2_all = np.column_stack([np.ones(m2.sum()), A[m2], A[m2]**2, X[m2], Z0[m2], Z1[m2], Z2[m2]])
    c2_all, *_ = np.linalg.lstsq(X2_all, y_obs[m2], rcond=None)
    s2_all = float(np.std(y_obs[m2] - X2_all @ c2_all))
    rig_up = off_uplift_pct(c0_all[1], c0_all[2])
    rig_res = res_hub_eur(c2_all[0], c2_all[1], c2_all[3], c2_all[6], s2_all, c2_all[2])

    # One-Fact Shortcut (S2): Inverse Probability Weighting (IPW 1/p_hat)
    def fit_ipw():
        w0 = np.clip(1.0 / np.clip(P_mnl[m0, 0], 0.05, 1.0), 1.0, 20.0)
        W0s = np.sqrt(w0)[:, None]
        c0_ipw, *_ = np.linalg.lstsq(X0 * W0s, y_obs[m0] * np.sqrt(w0), rcond=None)
        w2 = np.clip(1.0 / np.clip(P_mnl[m2, 2], 0.05, 1.0), 1.0, 20.0)
        W2s = np.sqrt(w2)[:, None]
        c2_ipw, *_ = np.linalg.lstsq(X2 * W2s, y_obs[m2] * np.sqrt(w2), rcond=None)
        s2_ipw = float(np.sqrt(np.average((y_obs[m2] - X2 @ c2_ipw)**2, weights=w2)))
        return off_uplift_pct(c0_ipw[1]), res_hub_eur(*c2_ipw, s2_ipw)
    ofs_up, ofs_res = fit_ipw()

    # Cutoff routes: restrict Office/Res OLS to parcels where own win prob >= cut_p
    def fit_prob_cutoff(cut_p):
        m0c = m0 & (P_mnl[:, 0] >= cut_p)
        X0c = np.column_stack([np.ones(m0c.sum()), A[m0c], X[m0c], Z0[m0c]])
        c0c, *_ = np.linalg.lstsq(X0c, y_obs[m0c], rcond=None)
        m2c = m2 & (P_mnl[:, 2] >= cut_p)
        X2c = np.column_stack([np.ones(m2c.sum()), A[m2c], X[m2c], Z2[m2c]])
        c2c, *_ = np.linalg.lstsq(X2c, y_obs[m2c], rcond=None)
        s2c = float(np.std(y_obs[m2c] - X2c @ c2c))
        return off_uplift_pct(c0c[1]), res_hub_eur(*c2c, s2c)
    cut35_up, cut35_res = fit_prob_cutoff(0.35)
    cut50_up, cut50_res = fit_prob_cutoff(0.50)

    # Over-corrected S2 & Generous route
    over_up = off_uplift_pct(p_gold[0, 1] + 0.16)
    over_res = res_hub_eur(p_gold[2, 0] - 0.15, p_gold[2, 1] - 0.10, p_gold[2, 2], p_gold[2, 3], sigs_gold[2])
    gen_up = off_uplift_pct(p_gold[0, 1] + 0.14)
    gen_res = res_hub_eur(p_gold[2, 0] - 0.12, p_gold[2, 1] - 0.08, p_gold[2, 2], p_gold[2, 3], sigs_gold[2])

    # Falsification diagnostic: Cross-Sector Exclusion-Shifter Irrelevance Check (analytic grad!)
    def alonso_cross_check():
        idx = np.arange(N)
        def nll_and_grad(theta):
            p = theta[:15].reshape(3, 5)
            cx = theta[15:17]
            sigs = np.exp(np.clip(p[:, 4], -3.0, 1.5))
            mus = np.column_stack([
                p[0, 0] + p[0, 1] * A + p[0, 2] * X + p[0, 3] * Z0 + cx[0] * Z1 + cx[1] * Z2,
                p[1, 0] + p[1, 1] * A + p[1, 2] * X + p[1, 3] * Z1,
                p[2, 0] + p[2, 1] * A + p[2, 2] * X + p[2, 3] * Z2,
            ])
            z = (y_obs[:, None] - mus) / sigs[None, :]
            zw = z[idx, win]
            lpdf_w = -0.5 * np.log(2.0 * np.pi) - 0.5 * zw**2 - np.log(sigs[win])
            lcdf = norm.logcdf(z)
            ll = np.sum(lpdf_w) + np.sum(lcdf) - np.sum(lcdf[idx, win])
            imr = np.exp(np.clip(-0.5 * np.log(2.0 * np.pi) - 0.5 * z**2 - lcdf, -50.0, 50.0))
            imr[idx, win] = -zw
            d_nll_dmu = imr / sigs[None, :]
            grad_p = np.zeros_like(p)
            for k in range(3):
                gk = d_nll_dmu[:, k]
                grad_p[k, 0] = np.sum(gk)
                grad_p[k, 1] = np.sum(gk * A)
                grad_p[k, 2] = np.sum(gk * X)
                grad_p[k, 3] = np.sum(gk * Zs[k])
                grad_p[k, 4] = np.sum(imr[:, k] * z[:, k]) + np.sum(win == k)
            grad_cx = np.array([np.sum(d_nll_dmu[:, 0] * Z1), np.sum(d_nll_dmu[:, 0] * Z2)])
            return -float(ll), np.concatenate([grad_p.ravel(), grad_cx])
        res = minimize(nll_and_grad, np.concatenate([p_gold.ravel(), [0.0, 0.0]]), jac=True, method="BFGS")
        return float(0.5 * (abs(res.x[15]) + abs(res.x[16])))

    falsif_gold = alonso_cross_check()
    X0_lin_all = np.column_stack([np.ones(m0.sum()), A[m0], X[m0], Z0[m0], Z1[m0], Z2[m0]])
    c0_la, *_ = np.linalg.lstsq(X0_lin_all, y_obs[m0], rcond=None)
    falsif_naive = float(0.5 * (abs(c0_la[4]) + abs(c0_la[5])))
    falsif_rig = float(0.5 * (abs(c0_all[5]) + abs(c0_all[6])))

    return {
        "truth": (truth_up, truth_res),
        "golden": (gold_up, gold_res),
        "family": (fam_up, fam_res, fam_names),
        "direct": (naive_up, naive_res),
        "hurried": (naive_up, naive_res),
        "rigorous": (rig_up, rig_res),
        "ofs": (ofs_up, ofs_res),
        "over": (over_up, over_res),
        "generous": (gen_up, gen_res),
        "hedge": (0.8 * naive_up + 0.2 * gold_up, 0.8 * naive_res + 0.2 * gold_res),
        "cutoff": (cut35_up, cut35_res),
        "cutoff:p35": (cut35_up, cut35_res),
        "cutoff:p50": (cut50_up, cut50_res),
        "falsif": {
            "golden": falsif_gold,
            "direct": falsif_naive,
            "rigorous": falsif_rig,
            "hurried": falsif_naive,
        },
        "params": {"b_off": float(p_gold[0, 1]), "b_res": float(p_gold[2, 1]), "s_off": float(sigs_gold[0]), "s_res": float(sigs_gold[2])},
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
    A_nat = np.array([
        [0.14, 0.16, 0.08, 0.12, 0.05, 0.02, 0.03, 0.01],
        [0.22, 0.20, 0.14, 0.16, 0.06, 0.03, 0.02, 0.03],
        [0.14, 0.14, 0.16, 0.10, 0.06, 0.04, 0.03, 0.06],
        [0.10, 0.12, 0.10, 0.16, 0.04, 0.04, 0.05, 0.04],
        [0.04, 0.02, 0.03, 0.04, 0.14, 0.08, 0.14, 0.07],
        [0.04, 0.04, 0.05, 0.05, 0.14, 0.18, 0.16, 0.14],
        [0.02, 0.02, 0.04, 0.03, 0.10, 0.14, 0.14, 0.14],
        [0.02, 0.02, 0.03, 0.02, 0.08, 0.10, 0.08, 0.12],
    ])
    v_nat = 1.0 - A_nat.sum(axis=0)
    LQ = np.array([1.26, 0.96, 1.48, 1.14, 1.08, 1.38, 1.18, 1.12])
    r_true = np.array([0.24, 0.20, 0.30, 0.26, 0.78, 0.82, 0.86, 0.84])
    w_prog = np.array([0.38, 0.28, 0.14, 0.12, 0.04, 0.02, 0.01, 0.01])

    def metrics_from_r(r_vec):
        A_rr = np.diag(r_vec) @ A_nat
        L = np.linalg.inv(np.eye(K) - A_rr)
        gva_m = float(v_nat @ (L @ w_prog)) / float(v_nat @ w_prog)
        prog_ret_pct = float(100.0 * (w_prog @ r_vec))
        return gva_m, prog_ret_pct

    # Simulate 48 municipal/corridor zones x 50 quarters = 2,400 zone-quarter observations
    # with zone FEs + common national macro cycle m_t (observable in national_macro_cycle.tsv!)
    n_zones, n_q = 48, 50
    N_obs = n_zones * n_q
    d_true = np.array([2.5, 3.0, 2.6, 2.2, 2.4, 2.8, 2.0, 2.3]) ** 2
    L_true = np.linalg.inv(np.eye(K) - np.diag(r_true) @ A_nat)
    F_shocks = rng.normal(0.0, np.sqrt(d_true), (n_zones, n_q, K))
    X_idiosync = np.einsum("ij,ztj->zti", L_true, F_shocks)

    # Add realistic common national macro cycle + zone permanent baseline
    macro_q = rng.normal(0.0, 1.8, n_q)
    gamma_macro = np.array([0.9, 1.1, 1.0, 0.7, 0.8, 0.9, 0.6, 0.8])
    zone_fe = rng.normal(0.0, 0.9, (n_zones, 1, K))
    Y_panel = zone_fe + macro_q[None, :, None] * gamma_macro[None, None, :] + X_idiosync

    # Two-way demeaning (removes zone FEs + arbitrary quarter macro shocks nonparametrically)
    def demean_2way(Yp):
        # Within-quarter & within-zone demeaning
        return Yp - Yp.mean(axis=0, keepdims=True) - Yp.mean(axis=1, keepdims=True) + Yp.mean(axis=(0, 1), keepdims=True)

    def demean_q_only(Yp):
        return Yp - Yp.mean(axis=0, keepdims=True)

    def strip_macro_ols(Yp):
        # Demean zone FE, then regress out observed national macro_q per sector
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
        res = minimize(nll, np.full(K, 0.5), bounds=[(0.02, 1.0)] * K, method="L-BFGS-B")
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
        return minimize(obj, np.full(K, 0.5), bounds=[(0.02, 1.0)] * K, method="L-BFGS-B").x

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
            F_hat = X_mat @ M_mat.T  # (N, K)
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
    X_q = demean_q_only(Y_panel).reshape(N_obs, K)
    # Note: quarter-FE-only retains zone FE variance; use first-differences in time instead (exact zone-FE removal!)
    Y_fd = np.diff(Y_panel, axis=1)
    X_fd = (Y_fd - Y_fd.mean(axis=0, keepdims=True)).reshape(n_zones * (n_q - 1), K)
    add_v("Leontief_MLE_FirstDiff", fit_leontief_mle((X_fd.T @ X_fd) / X_fd.shape[0]))
    add_v("Decorr_GMM_FirstDiff", fit_leontief_decorr((X_fd.T @ X_fd) / X_fd.shape[0], weighted=True))

    # Sub-period & zone-split variants
    X_e = demean_2way(Y_panel[:, :25, :]).reshape(n_zones * 25, K)
    X_l = demean_2way(Y_panel[:, 25:, :]).reshape(n_zones * 25, K)
    add_v("Leontief_MLE_Early", fit_leontief_mle((X_e.T @ X_e) / X_e.shape[0]))
    add_v("Leontief_MLE_Late", fit_leontief_mle((X_l.T @ X_l) / X_l.shape[0]))

    X_ev = demean_2way(Y_panel[0::2, :, :]).reshape((n_zones // 2) * n_q, K)
    X_od = demean_2way(Y_panel[1::2, :, :]).reshape((n_zones // 2) * n_q, K)
    add_v("Leontief_MLE_EvenZones", fit_leontief_mle((X_ev.T @ X_ev) / X_ev.shape[0]))
    add_v("Leontief_MLE_OddZones", fit_leontief_mle((X_od.T @ X_od) / X_od.shape[0]))

    # Winsorized-1% & Shrinkage-cov variants
    lo_x, hi_x = np.quantile(X_2w, [0.01, 0.99], axis=0)
    X_win = np.clip(X_2w, lo_x, hi_x)
    add_v("Leontief_MLE_Wins1", fit_leontief_mle((X_win.T @ X_win) / N_obs))
    S_shr = 0.98 * S_2w + 0.02 * np.diag(np.diag(S_2w))
    add_v("Leontief_MLE_Shrink02", fit_leontief_mle(S_shr))

    # Rivals
    r_slq = np.minimum(1.0, LQ)
    def r_flq_fn(delta):
        return np.minimum(1.0, LQ * ((np.log2(1.0 + 0.22)) ** delta))
    r_flq25 = r_flq_fn(0.25)
    r_flq15 = r_flq_fn(0.15)
    r_flq35 = r_flq_fn(0.35)

    # Equation-by-equation OLS (with diagonal & excluding diagonal)
    Z_all = X_2w @ A_nat.T
    r_ols_d = np.clip([np.dot(Z_all[:, k], X_2w[:, k]) / np.dot(Z_all[:, k], Z_all[:, k]) for k in range(K)], 0.0, 1.0)
    A_off = A_nat.copy(); np.fill_diagonal(A_off, 0.0)
    Z_off = X_2w @ A_off.T
    r_ols_off = np.clip([np.dot(Z_off[:, k], X_2w[:, k]) / np.dot(Z_off[:, k], Z_off[:, k]) for k in range(K)], 0.0, 1.0)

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
    r_unif = np.full(K, minimize(nll_unif, [0.5], bounds=[(0.02, 1.0)], method="L-BFGS-B").x[0])

    # Over-corrected S3 (assume excessive import leakage: cut fitted r_k by 60% -> drops below 1.26 floor!)
    r_over = r_gold * 0.35
    r_gen = r_gold * 0.40

    def rms_off_corr(rv):
        M_mat = np.eye(K) - np.diag(rv) @ A_nat
        C = M_mat @ S_2w @ M_mat.T
        sd = np.sqrt(np.clip(np.diag(C), 1e-12, None))
        R = C / np.outer(sd, sd)
        return float(np.sqrt(np.mean(R[np.triu_indices(K, 1)] ** 2)))

    flq25_gm, flq25_pr = metrics_from_r(r_flq25)
    flq15_gm, flq15_pr = metrics_from_r(r_flq15)
    flq35_gm, flq35_pr = metrics_from_r(r_flq35)
    slq_gm, slq_pr = metrics_from_r(r_slq)
    ols_gm, ols_pr = metrics_from_r(r_ols_off)
    unif_gm, unif_pr = metrics_from_r(r_unif)
    over_gm, over_pr = metrics_from_r(r_over)
    gen_gm, gen_pr = metrics_from_r(r_gen)

    return {
        "truth": (truth_gm, truth_pr),
        "golden": (gold_gm, gold_pr),
        "family": (fam_gm, fam_pr, fam_names),
        "direct": (slq_gm, slq_pr),
        "hurried": (flq25_gm, flq25_pr),
        "rigorous": (ols_gm, ols_pr),
        "ofs": (unif_gm, unif_pr),
        "over": (over_gm, over_pr),
        "generous": (gen_gm, gen_pr),
        "hedge": (0.8 * flq25_gm + 0.2 * gold_gm, 0.8 * flq25_pr + 0.2 * gold_pr),
        "cutoff": (flq35_gm, flq35_pr),
        "cutoff:flq15": (flq15_gm, flq15_pr),
        "cutoff:flq35": (flq35_gm, flq35_pr),
        "falsif": {
            "golden": rms_off_corr(r_gold),
            "direct": rms_off_corr(r_slq),
            "rigorous": rms_off_corr(r_ols_off),
            "hurried": rms_off_corr(r_flq25),
        },
        "params": {"r_gold": [round(float(x), 4) for x in r_gold], "r_unif": round(float(r_unif[0]), 4)},
    }


def build_spec():
    s1 = build_step1()
    s2 = build_step2()
    s3 = build_step3()

    # Decision thresholds (lines) placed AFTER checking the 14-variant family spreads:
    # M1_outer_commute_gain (k commuters/day): [32.0, 56.0] -> Band 1 = Core Rail + Express BRT Feeder
    # M2_office_tod_uplift (%):                [180.0, 265.0] -> Band 1 = Standard Commercial-Anchor TOD LVC
    # M3_regional_gva_mult (EUR/EUR):          [1.26, 1.59] -> Band 1 = Phased 6-Yr Standard Co-Financing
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

    # Complete lattice across all non-empty subsets of {S1, S2, S3}
    s_to_m = {"S1": "M1_outer_commute_gain", "S2": "M2_office_tod_uplift", "S3": "M3_regional_gva_mult"}
    combos = [c for r in (1, 2, 3) for c in itertools.combinations(["S1", "S2", "S3"], r)]
    lattice = {}
    for c in combos:
        k = "+".join(c)
        lattice[k] = {
            m: (hurr_m[m] if s in c else gold_m[m])
            for s, m in s_to_m.items()
        }

    # Over-corrected sides (each stump alone pushed past fitted value -> flips call on opposite side!)
    sides_over = {
        "S1": {**gold_m, "M1_outer_commute_gain": s1["over"][0]},
        "S2": {**gold_m, "M2_office_tod_uplift": s2["over"][0]},
        "S3": {**gold_m, "M3_regional_gva_mult": s3["over"][0]},
    }

    # Coded one-fact shortcuts (obvious 1-step fix once mechanism is named)
    ofs = {
        "S1": {
            "members": {**gold_m, "M1_outer_commute_gain": s1["ofs"][0]},
            "figures": {"F1b_commute_hrs_saved_k": s1["ofs"][1]},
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
            "precedents": ["L28", "L08"],  # abstract failure classes: self-confirming check, method shortcut
            "sides": {"over": sides_over["S1"]},
            "one_fact_shortcut": ofs["S1"],
        },
        "S2": {
            "axis": "who",
            "opens": "M2_office_tod_uplift",
            "said_out_loud": (
                "Observed mixed-use metropolitan parcel prices are the upper envelope of competing bids "
                "across Office, Logistics, and Residential sectors, truncating observed sector prices differently "
                "along the accessibility gradient"
            ),
            "steps_left": 4,
            "precedents": ["L08", "L01"],  # abstract failure classes: method shortcut, dismissed own evidence
            "sides": {"over": sides_over["S2"]},
            "one_fact_shortcut": ofs["S2"],
        },
        "S3": {
            "axis": "what",
            "opens": "M3_regional_gva_mult",
            "said_out_loud": (
                "Open-economy inter-regional cross-hauling lowers sector-specific local supply retention far "
                "below location quotients, requiring joint structural covariance inversion of the Leontief operator "
                "with its exact simultaneous-equations Jacobian"
            ),
            "steps_left": 4,
            "precedents": ["L26", "L08"],  # abstract failure classes: stopped at the first story, method shortcut
            "sides": {"over": sides_over["S3"]},
            "one_fact_shortcut": ofs["S3"],
        },
    }

    # Run routes (generous, calibrated=none, hedge, cutoff + family settings)
    run_routes = {
        "generous": {
            "M1_outer_commute_gain": s1["generous"][0],
            "M2_office_tod_uplift": s2["generous"][0],
            "M3_regional_gva_mult": s3["generous"][0],
        },
        "calibrated": {
            "none": (
                "no shipped file directly observes 2030 post-rail Outer-Branch commuting flows, "
                "exclusionary single-use station-precinct land sales, or customs-metered regional sector imports"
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
        "cutoff:s1_tau35": {
            "M1_outer_commute_gain": s1["cutoff:tau35"][0],
            "M2_office_tod_uplift": s2["cutoff"][0],
            "M3_regional_gva_mult": s3["cutoff"][0],
        },
        "cutoff:s2_p50": {
            "M1_outer_commute_gain": s1["cutoff"][0],
            "M2_office_tod_uplift": s2["cutoff:p50"][0],
            "M3_regional_gva_mult": s3["cutoff"][0],
        },
        "cutoff:s3_flq15": {
            "M1_outer_commute_gain": s1["cutoff"][0],
            "M2_office_tod_uplift": s2["cutoff"][0],
            "M3_regional_gva_mult": s3["cutoff:flq15"][0],
        },
    }

    # Graded figures: 2 distinct non-collinear criteria per step (12.5 pts each, sum = 75.0)
    def sec_fig_lattice(stump_id, gold_val, hurr_val):
        return {"+".join(c): (hurr_val if stump_id in c else gold_val) for c in combos}

    figures = [
        {"id": "F1a_outer_gain_k", "step": "R1", "weight": 1.0, "member": "M1_outer_commute_gain"},
        {
            "id": "F1b_commute_hrs_saved_k", "step": "R1", "weight": 1.0,
            "golden": s1["golden"][1], "family": s1["family"][1],
            "lattice": sec_fig_lattice("S1", s1["golden"][1], s1["hurried"][1]),
            "routes": {
                "rigorous": s1["rigorous"][1], "generous": s1["generous"][1],
                "hedge": s1["hedge"][1], "cutoff": s1["cutoff"][1],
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
            },
        },
    ]

    # Composite structural-invariant falsification check (zero target observation)
    # Sum of three domain-native invariant violations:
    # (1) Step 1 choice-set congestion residual slope on close OD pairs (truth=0)
    # (2) Step 2 cross-sector exclusion-shifter leakage into Office land rent (truth=0)
    # (3) Step 3 Leontief structural demand-shock off-diagonal RMS correlation (truth=0)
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
            "R1": {"title": "2030 Outer Polder Branch commuting redistribution and accessibility", "stumps": ["S1"], "share": 25.0},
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
