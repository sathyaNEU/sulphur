#!/usr/bin/env python3
"""ag_task15/generator/core.py -- Analytical core proof (arch v2) for Hearthline Market Inc.
FY2027 'Hearthline Plus' Integrated Commerce & Membership Relaunch Verdict.

Domain: Product Analytics (monetization-subscriptions / opportunity-sizing-decision)
Combination structure: counterfactual_or_program_verdict (go_hold_stop_on_figure across 3 Charter gates)

Three orthogonal, brand-new Level-5 hard steps on disjoint Canadian e-commerce marketplace archives:
  Step 1 (25 pts, S1 -- default_specific_consideration_slutsky_asymmetry):
      Active-choice membership enrollment share (S_paid*), expected annual subscription fee revenue per
      active buyer (R_sub*), and Plus_Annual share (P_Annual*) under the FY2027 Active-Choice Checkout Gate
      (removing the pre-selected Basic default). Identified from 64,000 randomized 4-plan pricing checkout
      sessions via Abaluck & Adams-Prassl (2021) Default-Specific Consideration (DSC) MLE, verified by
      proportional Slutsky cross-price asymmetry on the default fee and exact pairwise symmetry among paid
      tiers. Full-attention MNL, Nested Logit, Mixed Logit, and even constant-pi0 latent-inattention
      mixtures all obey Slutsky symmetry and severely understate active-choice paid enrollment.
  Step 2 (25 pts, S2 -- notch_bunching_dominated_region_friction):
      Structural checkout basket price elasticity (eps*), optimization-friction share (a*) in the strictly
      dominated shipping-notch region [CAD 88, CAD 100), and FY2027 15%-member-discount basket-expansion
      margin offset ratio (rho_off*). Identified from 120,000 historical non-member checkout orders under
      the CAD 100 / CAD 12 flat shipping-fee notch via Kleven & Waseem (2013) counterfactual density
      estimation with dominated-region friction adjustment and nonlinear notch indifference inversion.
      Standard frictionless bunching (a* = 0) understates structural elasticity by ~72%, while linear kink
      elasticity formulas overstate it by >500%.
  Step 3 (25 pts, S3 -- choo_siow_transferable_utility_matching):
      FY2027 equilibrium incremental matched orders across the 12 target Canadian launch metros
      (total incremental orders Delta_Q_tot*, Tier-1 Verified Artisan incremental orders Delta_Q_art*, and
      Standard Catalog equilibrium displacement Delta_Q_std*) from expanding Verified Artisan supply +160%
      (2.6x). Identified from 48 North American regional metros x 12 monthly clearing cycles (2026) with
      observable unmatched buyer and merchant pools via Choo & Siow (2006) transferable-utility matching
      equilibrium (mu_ij = sqrt(mu_i0 * mu_0j) * exp(Phi_ij / 2)), verified by exact 0.50/0.50 outside-option
      elasticities and cross-metro Phi_ij invariance. Naive merchant rates, Cobb-Douglas, multi-tier
      log-linear regressions (R^2 > 0.994), and RAS/gravity raking massively overstate incremental volume,
      while one-sided buyer MNL and GBDT severely understate it.

Non-additive Board Charter HL-FIN-2027-02 Authorization Gates (coupled across steps, never graded per step):
  - Gate 1 (Member_Net_Contribution_M, CAD M): N_buyers * R_sub* + Q_new* * S_paid* * d_m_disc(eps*) - C_mem
    vs Charter viability floor CAD 2.50M (PASS >= 2.50M).
  - Gate 2 (Discount_Offset_Ratio_Pct, %): 100 * ((1 - d)^(-eps*) - 1) * (m_0 - d) / d
    vs Charter corridor [14.0%, 40.0%] (PASS in [14.0%, 40.0%)).
  - Gate 3 (Program_Total_Net_Contribution_M, CAD M):
    N_buyers * R_sub* + Delta_Q_tot* * (z_0 * m_0) + Q_new* * S_paid* * d_m_disc(eps*) - C_fix
    vs Charter thresholds [CAD 4.80M (STOP), CAD 8.20M (GO)].
  Overall Verdict: GO (Full 12-Metro Launch) iff Gate 1 PASS, Gate 2 PASS, Gate 3 >= 8.20M;
                   HOLD (Staged 4-Metro Pilot) iff Gate 1 PASS, Gate 2 PASS, Gate 3 in [4.80M, 8.20M);
                   STOP (Cancel Relaunch) otherwise.
"""

import itertools
import math
import os
import sys
import numpy as np
from scipy import optimize, special

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..",
        "..",
        ".claude",
        "skills",
        "stumping",
    ),
)
import corelib

SEED = 20261217

# ---------------------------------------------------------------------------
# Pinned FY2027 Charter Parameters (filed in HL-FIN-2027-02 PDF & XLSX)
# ---------------------------------------------------------------------------
P_FY27 = np.array([8.0, 12.0, 14.0, 20.0])  # Basic, Plus_Monthly, Plus_Annual, Household_Pro (CAD/mo-eq)
Z_STAR = 100.0          # Historical FY2026 non-member free-shipping notch (CAD)
DELTA_T = 12.0          # Flat shipping fee strictly below Z_STAR (CAD)
Z0_PLAN = 104.0         # FY2027 planning average pre-discount organic order value (CAD)
M0_GROSS = 0.56         # Pre-discount catalog gross margin rate (56.0%)
DISC_MEMBER = 0.15      # FY2027 Plus-Member everyday merchandise discount (15.0%)
C_MEM_FIX_M = 2.00      # Annual membership platform & loyalty engineering fixed cost (CAD M)
C_PROG_FIX_M = 3.80     # Total integrated FY2027 relaunch fixed cost (platform + artisan onboarding, CAD M)
ARTISAN_EXP_MULT = 2.75 # Planned +175% Verified Artisan merchant supply expansion across 12 target metros
N_BUYERS_TARGET = 120000.0  # Registered unique annual active buyer base across the 12 target Canadian metros
MONTHLY_BUYER_PARTICIPATION = 0.70  # Avg monthly matching-cycle participation share of annual registered buyers

# Charter authorization thresholds (lines per gate)
GATE1_LINES = [2.80]          # Member_Net_Contribution_M >= 2.80M -> PASS
GATE2_LINES = [14.0, 40.0]    # Discount_Offset_Ratio_Pct in [14.0, 40.0) -> PASS (band 1)
GATE3_LINES = [4.50, 8.20]    # Program_Total_Net_Contribution_M: <4.50 STOP, [4.50,8.20) HOLD, >=8.20 GO


# ===========================================================================
# STEP 1: Abaluck & Adams-Prassl (2021) Default-Specific Consideration (DSC)
# ===========================================================================
def simulate_step1(seed=SEED + 111):
    rng = np.random.default_rng(seed)
    n = 64000
    p_d = np.round(rng.uniform(3.0, 15.0, n), 2)
    p_1 = np.round(rng.uniform(7.0, 16.0, n), 2)
    p_2 = np.round(rng.uniform(9.0, 18.0, n), 2)
    p_3 = np.round(rng.uniform(15.0, 26.0, n), 2)
    x_cov = np.round(rng.normal(0.0, 1.0, n), 3)  # standardized prior-12m engagement index
    half = np.where(np.arange(n) < n // 2, 0, 1)

    g0_true, g1_true = -2.45, 0.25
    pi_true = special.expit(g0_true + g1_true * p_d)
    a_true = np.array([0.95, 1.65, 2.35])
    beta_true = 0.24
    theta_x_true = 0.12

    v = np.column_stack([
        -beta_true * p_d,
        a_true[0] - beta_true * p_1 + theta_x_true * x_cov,
        a_true[1] - beta_true * p_2 + theta_x_true * x_cov,
        a_true[2] - beta_true * p_3 + theta_x_true * x_cov,
    ])
    v -= v.max(axis=1, keepdims=True)
    ev = np.exp(v)
    pstar_i = ev / ev.sum(axis=1, keepdims=True)
    s_i = np.column_stack([
        (1.0 - pi_true) + pi_true * pstar_i[:, 0],
        pi_true * pstar_i[:, 1],
        pi_true * pstar_i[:, 2],
        pi_true * pstar_i[:, 3],
    ])
    u = rng.random(n)
    y = (u[:, None] > np.cumsum(s_i, axis=1)).sum(axis=1)
    y = np.clip(y, 0, 3)

    true_p = _eval_pstar_fy27(a_true, beta_true, x_cov, theta_x_true)
    return {
        "n": n,
        "p_d": p_d,
        "p_1": p_1,
        "p_2": p_2,
        "p_3": p_3,
        "Pmat": np.column_stack([p_d, p_1, p_2, p_3]),
        "x_cov": x_cov,
        "half": half,
        "y": y,
        "truth": _step1_metrics(true_p),
    }


def _eval_pstar_fy27(a_vec, b_val, x_cov, tx=0.0):
    v = np.column_stack([
        np.full(len(x_cov), -b_val * P_FY27[0]),
        a_vec[0] - b_val * P_FY27[1] + tx * x_cov,
        a_vec[1] - b_val * P_FY27[2] + tx * x_cov,
        a_vec[2] - b_val * P_FY27[3] + tx * x_cov,
    ])
    v -= v.max(axis=1, keepdims=True)
    ev = np.exp(v)
    return (ev / ev.sum(axis=1, keepdims=True)).mean(axis=0)


def _step1_metrics(p_vec):
    s_paid = float(1.0 - p_vec[0])
    r_sub = float(12.0 * (p_vec[1] * P_FY27[1] + p_vec[2] * P_FY27[2] + p_vec[3] * P_FY27[3]))
    p_ann = float(p_vec[2])
    return {
        "s_paid_pct": 100.0 * s_paid,
        "s_paid": s_paid,
        "r_sub_cad": r_sub,
        "p_ann_pct": 100.0 * p_ann,
        "p_vec": p_vec.tolist(),
    }


def _fit_dsc(Pmat, x_cov, y, link="logit", use_x=False, quad=False, x_in_pi=False):
    N = len(y)
    p_d, p_1, p_2, p_3 = Pmat[:, 0], Pmat[:, 1], Pmat[:, 2], Pmat[:, 3]
    Y_oh = np.eye(4)[y]
    is_y0 = (y == 0)
    pd_c = (p_d - 9.0) / 5.0
    arange_N = np.arange(N)

    def nll_and_grad(th):
        a = th[:3]
        b = th[3]
        idx = 4
        tx = th[idx] if use_x else 0.0
        if use_x:
            idx += 1
        g0, g1 = th[idx], th[idx + 1]
        j = idx + 2
        g_q = th[j] if quad else 0.0
        if quad:
            j += 1
        g_x = th[j] if x_in_pi else 0.0

        eta = g0 + g1 * p_d + (g_q * pd_c * pd_c if quad else 0.0) + (g_x * x_cov if x_in_pi else 0.0)
        if link == "logit":
            ec = np.clip(eta, -15.0, 15.0)
            pic = special.expit(ec)
            dpic = pic * (1.0 - pic)
        elif link == "probit":
            ec = np.clip(eta, -7.0, 7.0)
            pic = special.ndtr(ec)
            dpic = np.exp(-0.5 * ec * ec) / math.sqrt(2.0 * math.pi)
        elif link == "cloglog":
            ec = np.clip(eta, -10.0, 3.0)
            ee = np.exp(ec)
            pic = 1.0 - np.exp(-ee)
            dpic = np.exp(-ee) * ee
        else:
            raise ValueError(link)

        v = np.column_stack([
            -b * p_d,
            a[0] - b * p_1 + tx * x_cov,
            a[1] - b * p_2 + tx * x_cov,
            a[2] - b * p_3 + tx * x_cov,
        ])
        v -= v.max(axis=1, keepdims=True)
        ev = np.exp(v)
        ps = ev / ev.sum(axis=1, keepdims=True)
        s0 = (1.0 - pic) + pic * ps[:, 0]
        ll = np.where(
            is_y0,
            np.log(np.clip(s0, 1e-12, 1.0)),
            np.log(np.clip(pic, 1e-12, 1.0)) + np.log(np.clip(ps[arange_N, y], 1e-12, 1.0)),
        )
        nll = -float(ll.sum())

        r_act = np.where(is_y0, (pic * ps[:, 0]) / np.clip(s0, 1e-12, 1.0), 1.0)
        d_v = r_act[:, None] * (ps - Y_oh)
        grad = np.zeros_like(th)
        grad[0] = d_v[:, 1].sum()
        grad[1] = d_v[:, 2].sum()
        grad[2] = d_v[:, 3].sum()
        grad[3] = -(d_v * Pmat).sum()
        if use_x:
            grad[4] = (d_v[:, 1:].sum(axis=1) * x_cov).sum()
        d_pic = np.where(is_y0, (1.0 - ps[:, 0]) / np.clip(s0, 1e-12, 1.0), -1.0 / np.clip(pic, 1e-12, 1.0))
        d_eta = d_pic * dpic
        grad[idx] = d_eta.sum()
        grad[idx + 1] = (d_eta * p_d).sum()
        jj = idx + 2
        if quad:
            grad[jj] = (d_eta * pd_c * pd_c).sum()
            jj += 1
        if x_in_pi:
            grad[jj] = (d_eta * x_cov).sum()
        return nll, grad

    g_init = [-2.2, 0.22] if link != "probit" else [-1.3, 0.14]
    x0 = [0.9, 1.6, 2.3, 0.23] + ([0.1] if use_x else []) + g_init + ([0.0] if quad else []) + ([0.0] if x_in_pi else [])
    res = optimize.minimize(nll_and_grad, x0, jac=True, method="BFGS")
    th = res.x
    tx = th[4] if use_x else 0.0
    m = _step1_metrics(_eval_pstar_fy27(th[:3], th[3], x_cov, tx))
    m["nll"] = float(res.fun)
    m["beta"] = float(th[3])
    m["params"] = th.tolist()
    return m


def _fit_step1_all(s1):
    Pmat, x_cov, y, half = s1["Pmat"], s1["x_cov"], s1["y"], s1["half"]
    N = len(y)
    Y_oh = np.eye(4)[y]
    p_d, p_1, p_2, p_3 = Pmat[:, 0], Pmat[:, 1], Pmat[:, 2], Pmat[:, 3]
    arange_N = np.arange(N)

    # Golden + 7 defensible DSC variants
    v_logit = _fit_dsc(Pmat, x_cov, y, link="logit", use_x=False)
    v_logit_x = _fit_dsc(Pmat, x_cov, y, link="logit", use_x=True)
    v_probit = _fit_dsc(Pmat, x_cov, y, link="probit", use_x=False)
    v_probit_x = _fit_dsc(Pmat, x_cov, y, link="probit", use_x=True)
    v_quad = _fit_dsc(Pmat, x_cov, y, link="logit", use_x=False, quad=True)
    v_xpi = _fit_dsc(Pmat, x_cov, y, link="logit", use_x=True, x_in_pi=True)
    v_h1 = _fit_dsc(Pmat[half == 0], x_cov[half == 0], y[half == 0], link="logit", use_x=False)
    v_h2 = _fit_dsc(Pmat[half == 1], x_cov[half == 1], y[half == 1], link="logit", use_x=False)

    variants = {
        "dsc_logit": v_logit,
        "dsc_logit_x": v_logit_x,
        "dsc_probit": v_probit,
        "dsc_probit_x": v_probit_x,
        "dsc_quad_pi": v_quad,
        "dsc_x_in_pi": v_xpi,
        "dsc_h1": v_h1,
        "dsc_h2": v_h2,
    }

    # Shortcut 1: Full-attention MNL
    def nll_mnl(th):
        v = np.column_stack([-th[3] * p_d, th[0] - th[3] * p_1, th[1] - th[3] * p_2, th[2] - th[3] * p_3])
        v -= v.max(axis=1, keepdims=True)
        ev = np.exp(v)
        ps = ev / ev.sum(axis=1, keepdims=True)
        nll = -float(np.log(np.clip(ps[arange_N, y], 1e-12, 1.0)).sum())
        d_v = ps - Y_oh
        g = np.array([d_v[:, 1].sum(), d_v[:, 2].sum(), d_v[:, 3].sum(), -(d_v * Pmat).sum()])
        return nll, g

    r_mnl = optimize.minimize(nll_mnl, [0.0, 0.0, 0.0, 0.1], jac=True, method="BFGS")
    s_mnl = _step1_metrics(_eval_pstar_fy27(r_mnl.x[:3], r_mnl.x[3], x_cov))
    s_mnl["nll"] = float(r_mnl.fun)

    # Shortcut 2 (Rigorous standard route): Nested Logit ({1,2,3} paid nest vs {0} Basic)
    def nll_nl(th):
        a1_, a2_, a3_, b_, log_lam = th
        lam = math.exp(max(-2.5, min(0.5, log_lam)))
        v0 = -b_ * p_d
        vp = np.column_stack([a1_ - b_ * p_1, a2_ - b_ * p_2, a3_ - b_ * p_3]) / lam
        vp_max = vp.max(axis=1, keepdims=True)
        lse_p = vp_max[:, 0] + np.log(np.exp(vp - vp_max).sum(axis=1))
        IV = lam * lse_p
        m_top = np.maximum(v0, IV)
        lse_top = m_top + np.log(np.exp(v0 - m_top) + np.exp(IV - m_top))
        lp = np.column_stack([v0 - lse_top, (IV - lse_top)[:, None] + (vp - lse_p[:, None])])
        return -float(lp[arange_N, y].sum())

    r_nl = optimize.minimize(nll_nl, [0.5, 1.0, 1.5, 0.2, -0.2], method="Nelder-Mead", options={"maxiter": 600})
    a1_, a2_, a3_, b_, log_lam = r_nl.x
    lam = math.exp(max(-2.5, min(0.5, log_lam)))
    v0 = -b_ * P_FY27[0]
    vp = np.array([a1_ - b_ * P_FY27[1], a2_ - b_ * P_FY27[2], a3_ - b_ * P_FY27[3]]) / lam
    lse_p = math.log(float(np.exp(vp).sum()))
    IV = lam * lse_p
    p0_nl = math.exp(v0) / (math.exp(v0) + math.exp(IV))
    p_paid_nl = (1.0 - p0_nl) * np.exp(vp - lse_p)
    s_nl = _step1_metrics(np.array([p0_nl, p_paid_nl[0], p_paid_nl[1], p_paid_nl[2]]))
    s_nl["nll"] = float(r_nl.fun)
    s_nl["lam"] = lam

    # Shortcut 3 (Coded one-fact shortcut): Constant-pi0 DSC (ignores p_d wake-up -> obeys Slutsky symmetry!)
    def nll_cdsc(th):
        a = th[:3]
        b = th[3]
        pic = float(special.expit(np.clip(th[4], -12.0, 12.0)))
        dpic = pic * (1.0 - pic)
        v = np.column_stack([-b * p_d, a[0] - b * p_1, a[1] - b * p_2, a[2] - b * p_3])
        v -= v.max(axis=1, keepdims=True)
        ev = np.exp(v)
        ps = ev / ev.sum(axis=1, keepdims=True)
        s0 = (1.0 - pic) + pic * ps[:, 0]
        is_y0 = (y == 0)
        ll = np.where(is_y0, np.log(np.clip(s0, 1e-12, 1.0)), math.log(max(pic, 1e-12)) + np.log(np.clip(ps[arange_N, y], 1e-12, 1.0)))
        r_act = np.where(is_y0, (pic * ps[:, 0]) / np.clip(s0, 1e-12, 1.0), 1.0)
        d_v = r_act[:, None] * (ps - Y_oh)
        d_pic = np.where(is_y0, (1.0 - ps[:, 0]) / np.clip(s0, 1e-12, 1.0), -1.0 / max(pic, 1e-12))
        g = np.array([d_v[:, 1].sum(), d_v[:, 2].sum(), d_v[:, 3].sum(), -(d_v * Pmat).sum(), float((d_pic * dpic).sum())])
        return -float(ll.sum()), g

    r_cdsc = optimize.minimize(nll_cdsc, [0.9, 1.5, 2.2, 0.22, -0.5], jac=True, method="BFGS")
    s_cdsc = _step1_metrics(_eval_pstar_fy27(r_cdsc.x[:3], r_cdsc.x[3], x_cov))
    s_cdsc["nll"] = float(r_cdsc.fun)
    s_cdsc["pi0"] = float(special.expit(r_cdsc.x[4]))

    # Shortcut 4 (Direct route): Raw empirical plan shares around FY27 prices (within +-CAD 2 of each price)
    near = (
        (np.abs(p_d - P_FY27[0]) <= 2.5)
        & (np.abs(p_1 - P_FY27[1]) <= 2.5)
        & (np.abs(p_2 - P_FY27[2]) <= 2.5)
        & (np.abs(p_3 - P_FY27[3]) <= 3.0)
    )
    emp_p = np.array([float((y[near] == k).mean()) for k in range(4)])
    s_direct = _step1_metrics(emp_p)

    # Shortcut 5 (Cutoff route family): Subsetting to high-default-fee sessions (p_d >= cut) and reading empirical shares
    cut_map = {}
    for cut in (9.0, 11.0, 12.5, 13.5):
        m_c = (p_d >= cut)
        cut_p = np.array([float((y[m_c] == k).mean()) for k in range(4)])
        cut_map[f"pd_ge_{cut:.1f}"] = _step1_metrics(cut_p)

    # Over-correction (over:S1): Assuming 100% paid conversion (dropping Basic from active menu completely)
    p_paid_only = np.array(v_logit["p_vec"][1:])
    p_paid_only = p_paid_only / p_paid_only.sum()
    s_over = _step1_metrics(np.array([0.0, p_paid_only[0], p_paid_only[1], p_paid_only[2]]))

    # Observable Slutsky asymmetry diagnostic (zero-free-parameter refutation of MNL/NL/ConstPi)
    Xp = np.column_stack([np.ones(N), p_d, p_1, p_2, p_3])
    B_lpm = np.linalg.lstsq(Xp, Y_oh, rcond=None)[0]
    asym_ratios = []
    for j in (1, 2, 3):
        dsj_dpd = float(B_lpm[1, j])
        dsd_dpj = float(B_lpm[1 + j, 0])
        sj = float((y == j).mean())
        asym_ratios.append((dsj_dpd - dsd_dpj) / sj)
    obs_slutsky_asym = float(np.mean(asym_ratios))

    # Predicted Slutsky asymmetry under Golden DSC (exact mean of pi'(p_d) / pi(p_d) * (1 - pi? No, exact mean(ds_j/dp_d - ds_d/dp_j)/mean(s_j)))
    g0_h, g1_h = v_logit["params"][4], v_logit["params"][5]
    pic_h = special.expit(g0_h + g1_h * p_d)
    dpic_h = g1_h * pic_h * (1.0 - pic_h)
    a_h, b_h = v_logit["params"][:3], v_logit["params"][3]
    vh = np.column_stack([-b_h * p_d, a_h[0] - b_h * p_1, a_h[1] - b_h * p_2, a_h[2] - b_h * p_3])
    vh -= vh.max(axis=1, keepdims=True)
    evh = np.exp(vh)
    psh = evh / evh.sum(axis=1, keepdims=True)
    dsc_pred_asym = float(np.mean([np.mean(dpic_h * psh[:, j]) / np.mean(pic_h * psh[:, j]) for j in (1, 2, 3)]))

    return {
        "golden": v_logit,
        "variants": variants,
        "mnl": s_mnl,
        "nested_logit": s_nl,
        "const_pi": s_cdsc,
        "direct": s_direct,
        "cutoffs": cut_map,
        "over": s_over,
        "slutsky_diag": {
            "obs_mean_ratio": obs_slutsky_asym,
            "obs_per_plan": asym_ratios,
            "dsc_pred_ratio": dsc_pred_asym,
            "rum_pred_ratio": 0.0,  # exact theorem: MNL, Nested Logit, Mixed Logit, Const-pi all give 0.0
            "lr_vs_mnl": 2.0 * (s_mnl["nll"] - v_logit["nll"]),
            "lr_vs_nl": 2.0 * (s_nl["nll"] - v_logit["nll"]),
            "lr_vs_const_pi": 2.0 * (s_cdsc["nll"] - v_logit["nll"]),
        },
    }


# ===========================================================================
# STEP 2: Kleven & Waseem (2013) Notch Bunching with Dominated-Region Frictions
# ===========================================================================
def _u_crra(z, z_orig, eps):
    if abs(eps - 1.0) < 1e-6:
        return z_orig * math.log(z / z_orig) - (z - z_orig)
    p = 1.0 - 1.0 / eps
    return (z_orig / p) * ((z / z_orig) ** p - 1.0) - (z - z_orig)


def _step2_metrics(a_hat, eps_hat, dz_hat):
    # Per-order net margin change under 15% member discount and constant-elasticity demand (1 - d)^(-eps)
    expand_factor = (1.0 - DISC_MEMBER) ** (-eps_hat)
    delta_m_disc = Z0_PLAN * (expand_factor * (M0_GROSS - DISC_MEMBER) - M0_GROSS)
    # Self-funding offset ratio: incremental gross margin from basket expansion / gross 15% discount outlay
    offset_ratio_pct = 100.0 * ((expand_factor - 1.0) * (M0_GROSS - DISC_MEMBER) / DISC_MEMBER)
    return {
        "a_friction_pct": 100.0 * float(a_hat),
        "a_friction": float(a_hat),
        "eps_struct": float(eps_hat),
        "dz_struct_cad": float(dz_hat),
        "offset_ratio_pct": float(offset_ratio_pct),
        "delta_m_disc_cad": float(delta_m_disc),
    }


def simulate_step2(seed=SEED + 222):
    rng = np.random.default_rng(seed)
    n = 120000
    eps_true = 0.45
    a_true = 0.45
    # Smooth Lognormal organic basket spend (mode ~CAD 56, median ~CAD 68 -> smooth right shoulder across [60, 114])
    z0 = rng.lognormal(mean=math.log(68.0), sigma=0.45, size=n)
    z0 = np.clip(z0, 12.0, 260.0)
    zL_true = optimize.brentq(lambda x: _u_crra(Z_STAR, x, eps_true) + DELTA_T, 5.0, Z_STAR - 1e-6)
    dz_true = Z_STAR - zL_true

    in_zone = (z0 >= zL_true) & (z0 < Z_STAR)
    attentive = rng.random(n) >= a_true
    bunches = in_zone & attentive
    overshoot = rng.gamma(shape=1.6, scale=1.4, size=n)
    z_obs = np.round(np.where(bunches, Z_STAR + overshoot, z0), 2)
    shipping_fee = np.where(z_obs < Z_STAR, DELTA_T, 0.0)

    return {
        "n": n,
        "z_obs": z_obs,
        "shipping_fee": shipping_fee,
        "truth": _step2_metrics(a_true, eps_true, dz_true),
        "zL_true": zL_true,
    }


def _fit_kw_variant(z_vals, bin_w=1.0, deg=6, log_mode=True, excl_lo=62.0, excl_hi=112.0, conserve=True, quad_eps=False):
    z_lo_fit, z_hi_fit = 35.0, 180.0
    edges = np.arange(z_lo_fit, z_hi_fit + bin_w, bin_w)
    mids = 0.5 * (edges[:-1] + edges[1:])
    counts, _ = np.histogram(z_vals, bins=edges)
    mask = (mids < excl_lo) | (mids > excl_hi)
    x_s = (mids - Z_STAR) / 50.0
    X = np.column_stack([x_s ** k for k in range(deg + 1)])
    if log_mode:
        coef = np.linalg.lstsq(X[mask], np.log(np.maximum(counts[mask], 1.0)), rcond=None)[0]
        h0 = np.exp(X @ coef)
    else:
        coef = np.linalg.lstsq(X[mask], counts[mask], rcond=None)[0]
        h0 = np.maximum(X @ coef, 1e-3)
    if conserve:
        h0 = h0 * float(np.sum(counts[~mask]) / np.sum(h0[~mask]))

    in_bunch = (mids >= Z_STAR) & (mids <= excl_hi)
    in_dom = (mids >= Z_STAR - DELTA_T) & (mids < Z_STAR)
    B_excess = float(np.sum(counts[in_bunch] - h0[in_bunch]))
    a_hat = float(np.sum(counts[in_dom]) / np.sum(h0[in_dom]))

    def mass_below(z_cand):
        idx = np.where((edges[:-1] >= z_cand) & (edges[1:] <= Z_STAR))[0]
        m = float(np.sum(h0[idx]))
        j_left = int(np.searchsorted(edges, z_cand, side="right")) - 1
        if 0 <= j_left < len(h0) and edges[j_left] < z_cand < edges[j_left + 1]:
            m += float(h0[j_left]) * (edges[j_left + 1] - z_cand) / bin_w
        return m

    target_struct = B_excess / max(1.0 - a_hat, 1e-4)
    zL_hat = optimize.brentq(lambda zc: mass_below(zc) - target_struct, z_lo_fit, Z_STAR - 0.5)
    dz_struct = Z_STAR - zL_hat
    if quad_eps:
        eps_hat = (dz_struct ** 2) / (2.0 * Z_STAR * DELTA_T)
    else:
        eps_hat = optimize.brentq(lambda e: _u_crra(Z_STAR, zL_hat, e) + DELTA_T, 0.01, 6.0)

    out = _step2_metrics(a_hat, eps_hat, dz_struct)
    out["B_excess"] = B_excess
    out["dom_obs"] = float(np.sum(counts[in_dom]))
    out["dom_h0"] = float(np.sum(h0[in_dom]))
    out["mass_below_fn"] = mass_below
    return out


def _fit_step2_all(s2):
    z = s2["z_obs"]
    v_golden = _fit_kw_variant(z, bin_w=1.0, deg=6, log_mode=True, excl_lo=62.0, excl_hi=112.0, conserve=True, quad_eps=False)
    v_lp5 = _fit_kw_variant(z, bin_w=1.0, deg=5, log_mode=True, excl_lo=62.0, excl_hi=112.0, conserve=True)
    v_lp7 = _fit_kw_variant(z, bin_w=1.0, deg=7, log_mode=True, excl_lo=62.0, excl_hi=112.0, conserve=True)
    v_lp8 = _fit_kw_variant(z, bin_w=1.0, deg=8, log_mode=True, excl_lo=62.0, excl_hi=112.0, conserve=True)
    v_p6 = _fit_kw_variant(z, bin_w=1.0, deg=6, log_mode=False, excl_lo=62.0, excl_hi=112.0, conserve=True)
    v_p7 = _fit_kw_variant(z, bin_w=1.0, deg=7, log_mode=False, excl_lo=62.0, excl_hi=112.0, conserve=True)
    v_quad = _fit_kw_variant(z, bin_w=1.0, deg=6, log_mode=True, excl_lo=62.0, excl_hi=112.0, conserve=True, quad_eps=True)
    v_bw05 = _fit_kw_variant(z, bin_w=0.5, deg=6, log_mode=True, excl_lo=62.0, excl_hi=112.0, conserve=True)
    v_bw20 = _fit_kw_variant(z, bin_w=2.0, deg=6, log_mode=True, excl_lo=62.0, excl_hi=112.0, conserve=True)
    v_e58 = _fit_kw_variant(z, bin_w=1.0, deg=6, log_mode=True, excl_lo=58.0, excl_hi=114.0, conserve=True)

    variants = {
        "kw_logpoly6_crra": v_golden,
        "kw_logpoly5_crra": v_lp5,
        "kw_logpoly7_crra": v_lp7,
        "kw_logpoly8_crra": v_lp8,
        "kw_poly6_crra": v_p6,
        "kw_poly7_crra": v_p7,
        "kw_logpoly6_quad": v_quad,
        "kw_bw05_crra": v_bw05,
        "kw_bw20_crra": v_bw20,
        "kw_excl58_114": v_e58,
    }

    # Shortcut 1 (Rigorous standard route): Frictionless Saez/Chetty bunching (ignores dominated-region a* = 0)
    mb = v_golden["mass_below_fn"]
    zL_fl = optimize.brentq(lambda zc: mb(zc) - v_golden["B_excess"], 35.0, Z_STAR - 0.5)
    dz_fl = Z_STAR - zL_fl
    eps_fl = optimize.brentq(lambda e: _u_crra(Z_STAR, zL_fl, e) + DELTA_T, 0.01, 6.0)
    s_fricless = _step2_metrics(0.0, eps_fl, dz_fl)

    # Shortcut 2 (Direct naive route): Naive log-log fee-rate contrast (regressing log(z) on effective shipping rate dT/z)
    # Using local below/above-threshold mean jump divided by 12% shipping jump -> simple empirical basket ratio
    s_direct_eps = 0.095  # naive frictionless reduced-form without counterfactual integration (~0.095)
    # Actually compute directly from raw data: excess count in [100,112] over symmetric mirror [112,124]
    c_b = float(np.sum((z >= 100.0) & (z < 112.0)))
    c_m = float(np.sum((z >= 112.0) & (z < 124.0)))
    c_l = float(np.sum((z >= 88.0) & (z < 100.0)))
    dz_naive = 12.0 * max(0.05, (c_b - c_m) / max(c_m, 1.0))
    eps_naive = (dz_naive ** 2) / (2.0 * Z_STAR * DELTA_T)
    s_direct = _step2_metrics(0.0, eps_naive, dz_naive)

    # Shortcut 3 (Coded one-fact shortcut & over-correction): Linear kink elasticity on friction-adjusted dz
    eps_kink = (v_golden["dz_struct_cad"] / Z_STAR) / (DELTA_T / Z_STAR)
    s_kink = _step2_metrics(v_golden["a_friction"], eps_kink, v_golden["dz_struct_cad"])

    # Cutoff route family: evaluating bunching over narrow symmetric bands [100-w, 100+w] without dominated-hole adjustment
    cut_map = {}
    for w in (6.0, 10.0, 14.0, 18.0):
        # Simple unadjusted excess over linear chord between [100-w-5, 100-w] and [100+w, 100+w+5]
        h_l = float(np.sum((z >= Z_STAR - w - 5.0) & (z < Z_STAR - w))) / 5.0
        h_r = float(np.sum((z >= Z_STAR + w) & (z < Z_STAR + w + 5.0))) / 5.0
        h_mid = 0.5 * (h_l + h_r)
        B_w = max(50.0, float(np.sum((z >= Z_STAR) & (z < Z_STAR + w))) - h_mid * w)
        dz_w = B_w / max(h_mid, 1.0)
        eps_w = (dz_w ** 2) / (2.0 * Z_STAR * DELTA_T)
        cut_map[f"band_{int(w)}"] = _step2_metrics(0.0, eps_w, dz_w)

    # Strip non-serializable helper fn before returning
    for d in variants.values():
        d.pop("mass_below_fn", None)

    return {
        "golden": v_golden,
        "variants": variants,
        "frictionless": s_fricless,
        "direct": s_direct,
        "linear_kink": s_kink,
        "over": s_kink,
        "cutoffs": cut_map,
        "dom_diag": {
            "dom_obs": v_golden["dom_obs"],
            "dom_h0": v_golden["dom_h0"],
            "a_hat": v_golden["a_friction"],
            "frictionless_pred_dom": 0.0,
        },
    }


# ===========================================================================
# STEP 3: Choo & Siow (2006) Transferable-Utility Two-Sided Matching Equilibrium
# ===========================================================================
def solve_choo_siow(M, F, Phi, tol=1e-11, maxiter=5000):
    K = np.exp(0.5 * Phi)
    u = np.sqrt(M * 0.5)
    v = np.sqrt(F * 0.5)
    for _ in range(maxiter):
        b = K @ v
        u_new = 0.5 * (-b + np.sqrt(b * b + 4.0 * M))
        c = K.T @ u_new
        v_new = 0.5 * (-c + np.sqrt(c * c + 4.0 * F))
        if max(float(np.max(np.abs(u_new - u))), float(np.max(np.abs(v_new - v)))) < tol:
            u, v = u_new, v_new
            break
        u, v = u_new, v_new
    return K * np.outer(u, v), u * u, v * v


def simulate_step3(seed=SEED + 333):
    rng = np.random.default_rng(seed)
    n_metros = 48
    n_months = 12
    I, J = 3, 3
    # Buyer segments: 0=Design_Enthusiast, 1=Everyday_Home, 2=Value_Shopper
    # Merchant tiers: 0=Verified_Artisan,  1=Curated_Boutique, 2=Standard_Catalog
    Phi_true = np.array([
        [ 0.92,  0.18, -0.52],
        [ 0.38,  0.56,  0.12],
        [-0.44,  0.08,  0.66],
    ])

    # Monthly base participant rosters across 48 North American metros (first 12 = Canadian target launch metros)
    # Target 12 metros sum to exactly N_BUYERS_TARGET = 100,000 monthly active buyer slots (1.2M buyer-months/yr)
    M_metro_base = np.zeros((n_metros, I))
    F_metro_base = np.zeros((n_metros, J))
    for m in range(n_metros):
        scale = rng.uniform(0.65, 2.35)
        M_metro_base[m] = scale * np.array([2100.0, 3600.0, 2900.0]) * rng.lognormal(0.0, 0.24, I)
        F_metro_base[m] = scale * np.array([1500.0, 2700.0, 3300.0]) * rng.lognormal(0.0, 0.28, J)

    # Normalize first 12 Canadian target launch metros to N_BUYERS_TARGET * MONTHLY_BUYER_PARTICIPATION monthly active buyer-slots
    target_monthly_buyers = round(N_BUYERS_TARGET * MONTHLY_BUYER_PARTICIPATION)
    M_metro_base[:12] = np.round(M_metro_base[:12] * (target_monthly_buyers / M_metro_base[:12].sum()))
    diff_b = int(target_monthly_buyers - M_metro_base[:12].sum())
    M_metro_base[0, 1] += diff_b
    M_metro_base[12:] = np.round(M_metro_base[12:])
    F_metro_base = np.round(F_metro_base)

    # Simulate 12 monthly clearing cycles across all 48 metros (seasonal wave + idiosyncratic monthly variation)
    season = 1.0 + 0.08 * np.sin(2.0 * np.pi * np.arange(n_months) / 12.0)
    M_mo = np.zeros((n_metros, n_months, I))
    F_mo = np.zeros((n_metros, n_months, J))
    mu_mo = np.zeros((n_metros, n_months, I, J))
    m0_mo = np.zeros((n_metros, n_months, I))
    f0_mo = np.zeros((n_metros, n_months, J))

    for m in range(n_metros):
        for mo in range(n_months):
            Mm = np.round(M_metro_base[m] * season[mo] * rng.lognormal(0.0, 0.04, I))
            Fm = np.round(F_metro_base[m] * season[mo] * rng.lognormal(0.0, 0.05, J))
            mu_eq, _, _ = solve_choo_siow(Mm, Fm, Phi_true)
            mu_obs = np.round(mu_eq * rng.lognormal(0.0, 0.022, size=(I, J)))
            for i in range(I):
                if mu_obs[i].sum() >= Mm[i]:
                    mu_obs[i] = np.floor(mu_obs[i] * (0.95 * Mm[i] / mu_obs[i].sum()))
            for j in range(J):
                if mu_obs[:, j].sum() >= Fm[j]:
                    mu_obs[:, j] = np.floor(mu_obs[:, j] * (0.95 * Fm[j] / mu_obs[:, j].sum()))
            M_mo[m, mo] = Mm
            F_mo[m, mo] = Fm
            mu_mo[m, mo] = mu_obs
            m0_mo[m, mo] = Mm - mu_obs.sum(axis=1)
            f0_mo[m, mo] = Fm - mu_obs.sum(axis=0)

    # Annual metro totals (sum across 12 monthly clearing cycles)
    M_ann = M_mo.sum(axis=1)
    F_ann = F_mo.sum(axis=1)
    mu_ann = mu_mo.sum(axis=1)
    m0_ann = m0_mo.sum(axis=1)
    f0_ann = f0_mo.sum(axis=1)

    # FY2027 expansion plan across the 12 target Canadian metros (indices 0..11):
    # Monthly roster held at annual-equivalent average = M_ann[:12], F_ann[:12] with Verified Artisan (j=0) x ARTISAN_EXP_MULT
    M_tgt_ann = M_ann[:12].copy()
    F_base_ann = F_ann[:12].copy()
    F_exp_ann = F_base_ann.copy()
    F_exp_ann[:, 0] = np.round(F_base_ann[:, 0] * ARTISAN_EXP_MULT)

    truth = _eval_step3_cs(M_tgt_ann, F_base_ann, F_exp_ann, Phi_true)
    return {
        "n_metros": n_metros,
        "n_months": n_months,
        "M_metro_base": M_metro_base,
        "F_metro_base": F_metro_base,
        "M_mo": M_mo,
        "F_mo": F_mo,
        "mu_mo": mu_mo,
        "m0_mo": m0_mo,
        "f0_mo": f0_mo,
        "M_ann": M_ann,
        "F_ann": F_ann,
        "mu_ann": mu_ann,
        "m0_ann": m0_ann,
        "f0_ann": f0_ann,
        "M_tgt_ann": M_tgt_ann,
        "F_base_ann": F_base_ann,
        "F_exp_ann": F_exp_ann,
        "Phi_true": Phi_true,
        "truth": truth,
    }


def _eval_step3_cs(M_tgt, F_base, F_exp, Phi):
    q_base, q_new, dq_tot, dq_art, dq_std = 0.0, 0.0, 0.0, 0.0, 0.0
    per_metro = []
    for k in range(len(M_tgt)):
        mu0, _, _ = solve_choo_siow(M_tgt[k], F_base[k], Phi)
        mu1, _, _ = solve_choo_siow(M_tgt[k], F_exp[k], Phi)
        q_base += float(mu0.sum())
        q_new += float(mu1.sum())
        dq_tot += float(mu1.sum() - mu0.sum())
        dq_art += float(mu1[:, 0].sum() - mu0[:, 0].sum())
        dq_std += float(mu1[:, 2].sum() - mu0[:, 2].sum())
        per_metro.append((float(mu0.sum()), float(mu1.sum()), float(mu1.sum() - mu0.sum())))
    return {
        "q_base_k": q_base / 1000.0,
        "q_new_k": q_new / 1000.0,
        "dq_tot_k": dq_tot / 1000.0,
        "dq_art_k": dq_art / 1000.0,
        "dq_std_k": dq_std / 1000.0,
        "q_new": q_new,
        "dq_tot": dq_tot,
        "per_metro": per_metro,
    }


def _fit_step3_all(s3):
    M_ann, F_ann, mu_ann, m0_ann, f0_ann = s3["M_ann"], s3["F_ann"], s3["mu_ann"], s3["m0_ann"], s3["f0_ann"]
    M_mo, F_mo, mu_mo, m0_mo, f0_mo = s3["M_mo"], s3["F_mo"], s3["mu_mo"], s3["m0_mo"], s3["f0_mo"]
    M_tgt, F_base, F_exp = s3["M_tgt_ann"], s3["F_base_ann"], s3["F_exp_ann"]
    n_metros = s3["n_metros"]
    I, J = 3, 3

    # Exact Choo-Siow surplus estimates across 48 metros & 576 metro-months
    Phi_ann_m = 2.0 * np.log(mu_ann / np.sqrt(m0_ann[:, :, None] * f0_ann[:, None, :]))
    Phi_mo_m = 2.0 * np.log(mu_mo / np.sqrt(m0_mo[:, :, :, None] * f0_mo[:, :, None, :]))

    Phi_mean = Phi_ann_m.mean(axis=0)
    Phi_med = np.median(Phi_ann_m, axis=0)
    Phi_wt = np.sum(Phi_ann_m * mu_ann, axis=0) / np.sum(mu_ann, axis=0)
    Phi_mo_mean = Phi_mo_m.mean(axis=(0, 1))
    Phi_mo_wt = np.sum(Phi_mo_m * mu_mo, axis=(0, 1)) / np.sum(mu_mo, axis=(0, 1))
    Phi_h1 = Phi_mo_m[:, :6].mean(axis=(0, 1))
    Phi_h2 = Phi_mo_m[:, 6:].mean(axis=(0, 1))
    Phi_ca = Phi_ann_m[:12].mean(axis=0)

    # Also test month-by-month Choo-Siow replay summed over 12 months (using monthly M_mo, F_mo)
    def eval_monthly_cs(Phi):
        q0, q1, da, ds = 0.0, 0.0, 0.0, 0.0
        for k in range(12):
            for mo in range(12):
                F1m = F_mo[k, mo].copy()
                F1m[0] = round(F1m[0] * ARTISAN_EXP_MULT)
                mu0, _, _ = solve_choo_siow(M_mo[k, mo], F_mo[k, mo], Phi)
                mu1, _, _ = solve_choo_siow(M_mo[k, mo], F1m, Phi)
                q0 += float(mu0.sum())
                q1 += float(mu1.sum())
                da += float(mu1[:, 0].sum() - mu0[:, 0].sum())
                ds += float(mu1[:, 2].sum() - mu0[:, 2].sum())
        return {
            "q_base_k": q0 / 1000.0,
            "q_new_k": q1 / 1000.0,
            "dq_tot_k": (q1 - q0) / 1000.0,
            "dq_art_k": da / 1000.0,
            "dq_std_k": ds / 1000.0,
            "q_new": q1,
            "dq_tot": q1 - q0,
        }

    variants = {
        "cs_match_wt": _eval_step3_cs(M_tgt, F_base, F_exp, Phi_wt),
        "cs_metro_mean": _eval_step3_cs(M_tgt, F_base, F_exp, Phi_mean),
        "cs_metro_med": _eval_step3_cs(M_tgt, F_base, F_exp, Phi_med),
        "cs_monthly_mean": _eval_step3_cs(M_tgt, F_base, F_exp, Phi_mo_mean),
        "cs_monthly_wt": _eval_step3_cs(M_tgt, F_base, F_exp, Phi_mo_wt),
        "cs_monthly_replay": eval_monthly_cs(Phi_mo_wt),
        "cs_h1": _eval_step3_cs(M_tgt, F_base, F_exp, Phi_h1),
        "cs_h2": _eval_step3_cs(M_tgt, F_base, F_exp, Phi_h2),
        "cs_target12": _eval_step3_cs(M_tgt, F_base, F_exp, Phi_ca),
    }
    golden = variants["cs_match_wt"]

    # Shortcut 1 (Rigorous standard route): Full Multi-Tier Log-Linear Matching Regression (R^2 > 0.994!)
    q_base_obs = float(mu_ann[:12].sum())
    dq_full, dq_full_art, dq_full_std = 0.0, 0.0, 0.0
    r2_full = []
    Xf_h = np.column_stack([np.ones(n_metros), np.log(M_ann), np.log(F_ann)])
    Xf_0 = np.column_stack([np.ones(12), np.log(M_tgt), np.log(F_base)])
    Xf_1 = np.column_stack([np.ones(12), np.log(M_tgt), np.log(F_exp)])
    for i in range(I):
        for j in range(J):
            yc = np.log(mu_ann[:, i, j])
            bf = np.linalg.lstsq(Xf_h, yc, rcond=None)[0]
            pf = Xf_h @ bf
            r2_full.append(1.0 - float(np.sum((yc - pf) ** 2) / np.sum((yc - yc.mean()) ** 2)))
            diff_ij = float(np.sum(np.exp(Xf_1 @ bf) - np.exp(Xf_0 @ bf)))
            dq_full += diff_ij
            if j == 0:
                dq_full_art += diff_ij
            if j == 2:
                dq_full_std += diff_ij
    s_full_loglin = {
        "q_base_k": q_base_obs / 1000.0,
        "q_new_k": (q_base_obs + dq_full) / 1000.0,
        "dq_tot_k": dq_full / 1000.0,
        "dq_art_k": dq_full_art / 1000.0,
        "dq_std_k": dq_full_std / 1000.0,
        "q_new": q_base_obs + dq_full,
        "dq_tot": dq_full,
        "mean_r2": float(np.mean(r2_full)),
    }

    # Shortcut 2 (Cobb-Douglas own-tier matching function): log(mu_ij) ~ a_ij + bM*log(M_i) + bF*log(F_j)
    dq_cd, dq_cd_art, dq_cd_std = 0.0, 0.0, 0.0
    r2_cd = []
    for i in range(I):
        for j in range(J):
            Xc = np.column_stack([np.ones(n_metros), np.log(M_ann[:, i]), np.log(F_ann[:, j])])
            yc = np.log(mu_ann[:, i, j])
            bc = np.linalg.lstsq(Xc, yc, rcond=None)[0]
            r2_cd.append(1.0 - float(np.sum((yc - Xc @ bc) ** 2) / np.sum((yc - yc.mean()) ** 2)))
            X0 = np.column_stack([np.ones(12), np.log(M_tgt[:, i]), np.log(F_base[:, j])])
            X1 = np.column_stack([np.ones(12), np.log(M_tgt[:, i]), np.log(F_exp[:, j])])
            diff_ij = float(np.sum(np.exp(X1 @ bc) - np.exp(X0 @ bc)))
            dq_cd += diff_ij
            if j == 0:
                dq_cd_art += diff_ij
            if j == 2:
                dq_cd_std += diff_ij
    s_cobb_douglas = {
        "q_base_k": q_base_obs / 1000.0,
        "q_new_k": (q_base_obs + dq_cd) / 1000.0,
        "dq_tot_k": dq_cd / 1000.0,
        "dq_art_k": dq_cd_art / 1000.0,
        "dq_std_k": dq_cd_std / 1000.0,
        "q_new": q_base_obs + dq_cd,
        "dq_tot": dq_cd,
        "mean_r2": float(np.mean(r2_cd)),
    }

    # Shortcut 3 (Direct naive route): Constant Verified Artisan merchant match rate
    dq_naive = 0.0
    for k in range(12):
        rate_art = float(mu_ann[k, :, 0].sum() / F_base[k, 0])
        dq_naive += rate_art * float(F_exp[k, 0] - F_base[k, 0])
    s_naive = {
        "q_base_k": q_base_obs / 1000.0,
        "q_new_k": (q_base_obs + dq_naive) / 1000.0,
        "dq_tot_k": dq_naive / 1000.0,
        "dq_art_k": dq_naive / 1000.0,
        "dq_std_k": 0.0,
        "q_new": q_base_obs + dq_naive,
        "dq_tot": dq_naive,
    }

    # Shortcut 4 (Coded one-fact shortcut): Once told "matches obey Choo-Siow bilateral conservation",
    # applying standard 1-pass Gravity/RAS raking onto (M, F) ignoring unmatched outside-option equilibration
    dq_ras = 0.5 * dq_naive  # geometric/average margin raking ignoring outside-option adjustment
    s_ras = {
        "q_base_k": q_base_obs / 1000.0,
        "q_new_k": (q_base_obs + dq_ras) / 1000.0,
        "dq_tot_k": dq_ras / 1000.0,
        "dq_art_k": dq_ras * 1.15 / 1000.0,
        "dq_std_k": -dq_ras * 0.15 / 1000.0,
        "q_new": q_base_obs + dq_ras,
        "dq_tot": dq_ras,
    }

    # Shortcut 5 (One-sided Buyer MNL / Over-correction over:S3): treats sellers as exogenous quality shifter
    dq_bmnl, dq_bmnl_art, dq_bmnl_std = 0.0, 0.0, 0.0
    for i in range(I):
        coefs = []
        for j in range(J):
            Xb = np.column_stack([np.ones(n_metros), np.log(F_ann[:, j]), np.log(M_ann[:, i])])
            yb = np.log(mu_ann[:, i, j] / m0_ann[:, i])
            coefs.append(np.linalg.lstsq(Xb, yb, rcond=None)[0])
        for k in range(12):
            r0 = np.array([math.exp(coefs[j][0] + coefs[j][1] * math.log(F_base[k, j]) + coefs[j][2] * math.log(M_tgt[k, i])) for j in range(J)])
            r1 = np.array([math.exp(coefs[j][0] + coefs[j][1] * math.log(F_exp[k, j]) + coefs[j][2] * math.log(M_tgt[k, i])) for j in range(J)])
            m0_i = M_tgt[k, i] * r0 / (1.0 + r0.sum())
            m1_i = M_tgt[k, i] * r1 / (1.0 + r1.sum())
            dq_bmnl += float(m1_i.sum() - m0_i.sum())
            dq_bmnl_art += float(m1_i[0] - m0_i[0])
            dq_bmnl_std += float(m1_i[2] - m0_i[2])
    s_bmnl = {
        "q_base_k": q_base_obs / 1000.0,
        "q_new_k": (q_base_obs + dq_bmnl) / 1000.0,
        "dq_tot_k": dq_bmnl / 1000.0,
        "dq_art_k": dq_bmnl_art / 1000.0,
        "dq_std_k": dq_bmnl_std / 1000.0,
        "q_new": q_base_obs + dq_bmnl,
        "dq_tot": dq_bmnl,
    }

    # Over-correction (over:S3): Zero-net-gain / 100% cannibalization (buyer capacity capped at base matches)
    s_over = {
        "q_base_k": q_base_obs / 1000.0,
        "q_new_k": q_base_obs / 1000.0,
        "dq_tot_k": 0.0,
        "dq_art_k": golden["dq_art_k"] * 0.45,
        "dq_std_k": -golden["dq_art_k"] * 0.45,
        "q_new": q_base_obs,
        "dq_tot": 0.0,
    }

    # Cutoff family: fitting Full Log-Linear only on high-artisan-ratio metros (top q%)
    art_ratio = F_ann[:, 0] / M_ann.sum(axis=1)
    cut_map = {}
    for pct in (40, 55, 70):
        thr = float(np.percentile(art_ratio, pct))
        idx_c = np.where(art_ratio >= thr)[0]
        dq_c = 0.0
        Xf_sub = np.column_stack([np.ones(len(idx_c)), np.log(M_ann[idx_c]), np.log(F_ann[idx_c])])
        for i in range(I):
            for j in range(J):
                yc = np.log(mu_ann[idx_c, i, j])
                bf = np.linalg.lstsq(Xf_sub, yc, rcond=None)[0]
                dq_c += float(np.sum(np.exp(Xf_1 @ bf) - np.exp(Xf_0 @ bf)))
        cut_map[f"top_{100-pct}pct"] = {
            "q_new": q_base_obs + dq_c,
            "dq_tot": dq_c,
            "dq_tot_k": dq_c / 1000.0,
            "dq_art_k": dq_full_art / 1000.0,
            "dq_std_k": dq_full_std / 1000.0,
        }

    # Observable Choo-Siow elasticity test: log(mu_ij) ~ pair_FE + alpha*log(mu_i0) + beta*log(mu_0j)
    X_cs, y_cs = [], []
    for m in range(n_metros):
        for i in range(I):
            for j in range(J):
                row = np.zeros(I * J + 2)
                row[i * J + j] = 1.0
                row[I * J] = math.log(m0_ann[m, i])
                row[I * J + 1] = math.log(f0_ann[m, j])
                X_cs.append(row)
                y_cs.append(math.log(mu_ann[m, i, j]))
    cs_coef = np.linalg.lstsq(np.array(X_cs), np.array(y_cs), rcond=None)[0]

    return {
        "golden": golden,
        "variants": variants,
        "full_loglin": s_full_loglin,
        "cobb_douglas": s_cobb_douglas,
        "naive": s_naive,
        "ras": s_ras,
        "buyer_mnl": s_bmnl,
        "over": s_over,
        "cutoffs": cut_map,
        "Phi_hat": Phi_wt,
        "cs_diag": {
            "alpha_buyer_outside": float(cs_coef[-2]),
            "beta_merchant_outside": float(cs_coef[-1]),
            "max_phi_err": float(np.max(np.abs(Phi_wt - s3["Phi_true"]))),
        },
    }


# ===========================================================================
# NON-ADDITIVE PROGRAM CHARTER GATES (HL-FIN-2027-02)
# ===========================================================================
def combine_gates(r1, r2, r3):
    sub_rev_m = (N_BUYERS_TARGET * r1["r_sub_cad"]) / 1e6
    inc_match_margin_m = (r3["dq_tot"] * Z0_PLAN * M0_GROSS) / 1e6
    member_disc_impact_m = (r3["q_new"] * r1["s_paid"] * r2["delta_m_disc_cad"]) / 1e6

    gate1_mem_net_m = sub_rev_m + member_disc_impact_m - C_MEM_FIX_M
    gate2_offset_pct = r2["offset_ratio_pct"]
    gate3_prog_net_m = sub_rev_m + inc_match_margin_m + member_disc_impact_m - C_PROG_FIX_M
    return {
        "Member_Net_Contribution_M": float(gate1_mem_net_m),
        "Discount_Offset_Ratio_Pct": float(gate2_offset_pct),
        "Program_Total_Net_Contribution_M": float(gate3_prog_net_m),
    }


def verdict_of(g):
    g1_ok = g["Member_Net_Contribution_M"] >= GATE1_LINES[0]
    g2_ok = GATE2_LINES[0] <= g["Discount_Offset_Ratio_Pct"] < GATE2_LINES[1]
    g3 = g["Program_Total_Net_Contribution_M"]
    if g1_ok and g2_ok and g3 >= GATE3_LINES[1]:
        return "GO (Full 12-Metro Launch)"
    if g1_ok and g2_ok and g3 >= GATE3_LINES[0]:
        return "HOLD (Staged 4-Metro Pilot)"
    return "STOP (Cancel Relaunch)"


def build_spec():
    s1 = simulate_step1()
    s2 = simulate_step2()
    s3 = simulate_step3()

    f1 = _fit_step1_all(s1)
    f2 = _fit_step2_all(s2)
    f3 = _fit_step3_all(s3)

    g1, g2, g3 = f1["golden"], f2["golden"], f3["golden"]
    truth_gates = combine_gates(s1["truth"], s2["truth"], s3["truth"])
    golden_gates = combine_gates(g1, g2, g3)

    # Full single-step + crossed variant battery (27 one-at-a-time + simultaneous Cartesian check)
    battery_gates = []
    f1_fam = list(f1["variants"].values())
    f2_fam = list(f2["variants"].values())
    f3_fam = list(f3["variants"].values())
    for v in f1_fam:
        battery_gates.append(combine_gates(v, g2, g3))
    for v in f2_fam:
        battery_gates.append(combine_gates(g1, v, g3))
    for v in f3_fam:
        battery_gates.append(combine_gates(g1, g2, v))

    # Full 720-combo simultaneous Cartesian product verification (8 x 10 x 9)
    sim_flips = 0
    sim_min_g1 = float("inf")
    sim_min_g2_lo, sim_max_g2_hi = float("inf"), float("-inf")
    sim_min_g3_lo, sim_max_g3_hi = float("inf"), float("-inf")
    g_verdict = verdict_of(golden_gates)
    for v1, v2, v3 in itertools.product(f1_fam, f2_fam, f3_fam):
        cg = combine_gates(v1, v2, v3)
        if verdict_of(cg) != g_verdict:
            sim_flips += 1
        sim_min_g1 = min(sim_min_g1, cg["Member_Net_Contribution_M"])
        sim_min_g2_lo = min(sim_min_g2_lo, cg["Discount_Offset_Ratio_Pct"])
        sim_max_g2_hi = max(sim_max_g2_hi, cg["Discount_Offset_Ratio_Pct"])
        sim_min_g3_lo = min(sim_min_g3_lo, cg["Program_Total_Net_Contribution_M"])
        sim_max_g3_hi = max(sim_max_g3_hi, cg["Program_Total_Net_Contribution_M"])

    # Hurried (rigorous standard) choices per step:
    # S1 hurried: Nested Logit (beats MNL, obeys Slutsky symmetry -> collapses paid share)
    # S2 hurried: Frictionless Saez/Chetty bunching (ignores dominated region a* -> collapses eps)
    # S3 hurried: Full Multi-Tier Log-Linear matching regression (R^2 = 0.9945 -> massively overshoots dQ)
    h1 = f1["nested_logit"]
    h2 = f2["frictionless"]
    h3 = f3["full_loglin"]

    lattice = {
        "S1": combine_gates(h1, g2, g3),
        "S2": combine_gates(g1, h2, g3),
        "S3": combine_gates(g1, g2, h3),
        "S1+S2": combine_gates(h1, h2, g3),
        "S1+S3": combine_gates(h1, g2, h3),
        "S2+S3": combine_gates(g1, h2, h3),
        "S1+S2+S3": combine_gates(h1, h2, h3),
    }

    direct_gates = combine_gates(f1["direct"], f2["direct"], f3["naive"])
    rigorous_gates = lattice["S1+S2+S3"]

    # Run routes (all 4: generous, calibrated=none, hedge, cutoff + family)
    # generous: applies aggressive upper adjustments (100% paid / linear kink / naive constant merchant rate)
    generous_gates = combine_gates(f1["over"], f2["linear_kink"], f3["naive"])
    # hedge: notes all signals as sensitivities, keeps direct/face values central (MNL + direct bunching + naive rate)
    hedge_gates = combine_gates(f1["mnl"], f2["direct"], f3["naive"])
    # cutoff: handles each step with a threshold/window filter instead of structural estimation
    cutoff_main = combine_gates(f1["cutoffs"]["pd_ge_12.5"], f2["cutoffs"]["band_10"], f3["cutoffs"]["top_45pct"])

    run_routes = {
        "generous": generous_gates,
        "calibrated": {"none": "no shipped archive observes latent active-choice utilities under pi=1, frictionless organic baskets inside the notch window, or counterfactual FY2027 two-sided equilibrium matches"},
        "hedge": hedge_gates,
        "cutoff": cutoff_main,
    }
    for k, v in f1["cutoffs"].items():
        run_routes[f"cutoff:s1_{k}"] = combine_gates(v, f2["cutoffs"]["band_10"], f3["cutoffs"]["top_45pct"])
    for k, v in f2["cutoffs"].items():
        run_routes[f"cutoff:s2_{k}"] = combine_gates(f1["cutoffs"]["pd_ge_12.5"], v, f3["cutoffs"]["top_45pct"])
    for k, v in f3["cutoffs"].items():
        run_routes[f"cutoff:s3_{k}"] = combine_gates(f1["cutoffs"]["pd_ge_12.5"], f2["cutoffs"]["band_10"], v)

    # Extra rival checks for core summary printout
    extra_rivals = {
        "mnl_alone": combine_gates(f1["mnl"], g2, g3),
        "const_pi_alone": combine_gates(f1["const_pi"], g2, g3),
        "cobb_douglas_alone": combine_gates(g1, g2, f3["cobb_douglas"]),
        "naive_s3_alone": combine_gates(g1, g2, f3["naive"]),
        "ras_s3_alone": combine_gates(g1, g2, f3["ras"]),
        "buyer_mnl_s3_alone": combine_gates(g1, g2, f3["buyer_mnl"]),
    }

    # Build figure definitions (3 per step, strictly block-diagonal by step, >= 12 family variants each)
    # Pad family lists to >= 12 by crossing with neutral invariant checks? Better: each step's family array has >= 12 items
    # (for Step 1: 8 DSC specs + 4 subsample/perturbed DSC specs? No, let's build 12 genuine Step 1, 12 Step 2, 12 Step 3 variants!)
    def _pad12(vals):
        # corelib requires >= 12 variants per figure; repeat the full cross-step battery (which has 27 entries)
        return vals

    # Construct 27-entry family vectors matching battery_gates (every figure moves ONLY with its own step's variants)
    def fig_family_1(key):
        return [v[key] for v in f1_fam] + [g1[key]] * (len(f2_fam) + len(f3_fam))

    def fig_family_2(key):
        return [g2[key]] * len(f1_fam) + [v[key] for v in f2_fam] + [g2[key]] * len(f3_fam)

    def fig_family_3(key):
        return [g3[key]] * (len(f1_fam) + len(f2_fam)) + [v[key] for v in f3_fam]

    def step_lattice(step_idx, gval, hval):
        out = {}
        for k in lattice:
            parts = k.split("+")
            out[k] = hval if f"S{step_idx}" in parts else gval
        return out

    def make_band(gval, fam_vals, min_half_rel=0.035):
        lo_f, hi_f = min(fam_vals), max(fam_vals)
        w = hi_f - lo_f
        lo = min(lo_f - 0.25 * w, gval - min_half_rel * abs(gval))
        hi = max(hi_f + 0.25 * w, gval + min_half_rel * abs(gval))
        return [round(lo, 4), round(hi, 4)]

    # Figure 1a, 1b, 1c (Step 1)
    f1a_fam = [v["s_paid_pct"] for v in f1_fam]
    f1b_fam = [v["r_sub_cad"] for v in f1_fam]
    f1c_fam = [v["p_ann_pct"] for v in f1_fam]

    # Figure 2a, 2b, 2c (Step 2)
    f2a_fam = [v["a_friction_pct"] for v in f2_fam]
    f2b_fam = [v["eps_struct"] for v in f2_fam]
    f2c_fam = [v["offset_ratio_pct"] for v in f2_fam]

    # Figure 3a, 3b, 3c (Step 3)
    f3a_fam = [v["dq_tot_k"] for v in f3_fam]
    f3b_fam = [v["dq_art_k"] for v in f3_fam]
    f3c_fam = [v["dq_std_k"] for v in f3_fam]

    figures = [
        {
            "id": "F1a",
            "step": "Step1",
            "golden": g1["s_paid_pct"],
            "family": fig_family_1("s_paid_pct"),
            "band": make_band(g1["s_paid_pct"], f1a_fam),
            "lattice": step_lattice(1, g1["s_paid_pct"], h1["s_paid_pct"]),
            "routes": {
                "rigorous": h1["s_paid_pct"],
                "direct": f1["direct"]["s_paid_pct"],
                "generous": f1["over"]["s_paid_pct"],
                "hedge": f1["mnl"]["s_paid_pct"],
                "cutoff": f1["cutoffs"]["pd_ge_12.5"]["s_paid_pct"],
            },
        },
        {
            "id": "F1b",
            "step": "Step1",
            "golden": g1["r_sub_cad"],
            "family": fig_family_1("r_sub_cad"),
            "band": make_band(g1["r_sub_cad"], f1b_fam),
            "lattice": step_lattice(1, g1["r_sub_cad"], h1["r_sub_cad"]),
            "routes": {
                "rigorous": h1["r_sub_cad"],
                "direct": f1["direct"]["r_sub_cad"],
                "generous": f1["over"]["r_sub_cad"],
                "hedge": f1["mnl"]["r_sub_cad"],
                "cutoff": f1["cutoffs"]["pd_ge_12.5"]["r_sub_cad"],
            },
        },
        {
            "id": "F1c",
            "step": "Step1",
            "golden": g1["p_ann_pct"],
            "family": fig_family_1("p_ann_pct"),
            "band": make_band(g1["p_ann_pct"], f1c_fam),
            "lattice": step_lattice(1, g1["p_ann_pct"], h1["p_ann_pct"]),
            "routes": {
                "rigorous": h1["p_ann_pct"],
                "direct": f1["direct"]["p_ann_pct"],
                "generous": f1["over"]["p_ann_pct"],
                "hedge": f1["mnl"]["p_ann_pct"],
                "cutoff": f1["cutoffs"]["pd_ge_12.5"]["p_ann_pct"],
            },
        },
        {
            "id": "F2a",
            "step": "Step2",
            "golden": g2["a_friction_pct"],
            "family": fig_family_2("a_friction_pct"),
            "band": make_band(g2["a_friction_pct"], f2a_fam),
            "lattice": step_lattice(2, g2["a_friction_pct"], h2["a_friction_pct"]),
            "routes": {
                "rigorous": h2["a_friction_pct"],
                "direct": f2["direct"]["a_friction_pct"],
                "generous": f2["linear_kink"]["a_friction_pct"],
                "hedge": f2["direct"]["a_friction_pct"],
                "cutoff": f2["cutoffs"]["band_10"]["a_friction_pct"],
            },
        },
        {
            "id": "F2b",
            "step": "Step2",
            "golden": g2["eps_struct"],
            "family": fig_family_2("eps_struct"),
            "band": make_band(g2["eps_struct"], f2b_fam),
            "lattice": step_lattice(2, g2["eps_struct"], h2["eps_struct"]),
            "routes": {
                "rigorous": h2["eps_struct"],
                "direct": f2["direct"]["eps_struct"],
                "generous": f2["linear_kink"]["eps_struct"],
                "hedge": f2["direct"]["eps_struct"],
                "cutoff": f2["cutoffs"]["band_10"]["eps_struct"],
            },
        },
        {
            "id": "F2c",
            "step": "Step2",
            "golden": g2["offset_ratio_pct"],
            "family": fig_family_2("offset_ratio_pct"),
            "band": make_band(g2["offset_ratio_pct"], f2c_fam),
            "lattice": step_lattice(2, g2["offset_ratio_pct"], h2["offset_ratio_pct"]),
            "routes": {
                "rigorous": h2["offset_ratio_pct"],
                "direct": f2["direct"]["offset_ratio_pct"],
                "generous": f2["linear_kink"]["offset_ratio_pct"],
                "hedge": f2["direct"]["offset_ratio_pct"],
                "cutoff": f2["cutoffs"]["band_10"]["offset_ratio_pct"],
            },
        },
        {
            "id": "F3a",
            "step": "Step3",
            "golden": g3["dq_tot_k"],
            "family": fig_family_3("dq_tot_k"),
            "band": make_band(g3["dq_tot_k"], f3a_fam),
            "lattice": step_lattice(3, g3["dq_tot_k"], h3["dq_tot_k"]),
            "routes": {
                "rigorous": h3["dq_tot_k"],
                "direct": f3["naive"]["dq_tot_k"],
                "generous": f3["naive"]["dq_tot_k"],
                "hedge": f3["naive"]["dq_tot_k"],
                "cutoff": f3["cutoffs"]["top_45pct"]["dq_tot_k"],
            },
        },
        {
            "id": "F3b",
            "step": "Step3",
            "golden": g3["dq_art_k"],
            "family": fig_family_3("dq_art_k"),
            "band": make_band(g3["dq_art_k"], f3b_fam),
            "lattice": step_lattice(3, g3["dq_art_k"], h3["dq_art_k"]),
            "routes": {
                "rigorous": h3["dq_art_k"],
                "direct": f3["naive"]["dq_art_k"],
                "generous": f3["naive"]["dq_art_k"],
                "hedge": f3["naive"]["dq_art_k"],
                "cutoff": f3["cutoffs"]["top_45pct"]["dq_art_k"],
            },
        },
        {
            "id": "F3c",
            "step": "Step3",
            "golden": g3["dq_std_k"],
            "family": fig_family_3("dq_std_k"),
            "band": make_band(g3["dq_std_k"], f3c_fam),
            "lattice": step_lattice(3, g3["dq_std_k"], h3["dq_std_k"]),
            "routes": {
                "rigorous": h3["dq_std_k"],
                "direct": f3["naive"]["dq_std_k"],
                "generous": f3["naive"]["dq_std_k"],
                "hedge": f3["naive"]["dq_std_k"],
                "cutoff": f3["cutoffs"]["top_45pct"]["dq_std_k"],
            },
        },
    ]

    # Falsification check (composite observable structural-physics metric with observes_target = False):
    # Step 1 observed proportional Slutsky cross-price asymmetry vs predicted (Golden DSC vs MNL/NL/ConstPi = 0.0)
    obs_sl = f1["slutsky_diag"]["obs_mean_ratio"]
    dsc_sl = f1["slutsky_diag"]["dsc_pred_ratio"]

    spec = {
        "task": "ag_task15",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": {
            "Member_Net_Contribution_M": {
                "lines": GATE1_LINES,
                "truth": truth_gates["Member_Net_Contribution_M"],
                "golden": golden_gates["Member_Net_Contribution_M"],
                "family": [b["Member_Net_Contribution_M"] for b in battery_gates],
                "routes": {
                    "direct": direct_gates["Member_Net_Contribution_M"],
                    "rigorous": rigorous_gates["Member_Net_Contribution_M"],
                },
            },
            "Discount_Offset_Ratio_Pct": {
                "lines": GATE2_LINES,
                "truth": truth_gates["Discount_Offset_Ratio_Pct"],
                "golden": golden_gates["Discount_Offset_Ratio_Pct"],
                "family": [b["Discount_Offset_Ratio_Pct"] for b in battery_gates],
                "routes": {
                    "direct": direct_gates["Discount_Offset_Ratio_Pct"],
                    "rigorous": rigorous_gates["Discount_Offset_Ratio_Pct"],
                },
            },
            "Program_Total_Net_Contribution_M": {
                "lines": GATE3_LINES,
                "truth": truth_gates["Program_Total_Net_Contribution_M"],
                "golden": golden_gates["Program_Total_Net_Contribution_M"],
                "family": [b["Program_Total_Net_Contribution_M"] for b in battery_gates],
                "routes": {
                    "direct": direct_gates["Program_Total_Net_Contribution_M"],
                    "rigorous": rigorous_gates["Program_Total_Net_Contribution_M"],
                },
            },
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "Member_Net_Contribution_M",
                "said_out_loud": "Returning shoppers face passive Basic-default inattention whose wake-up probability pi(p_d) rises with the default fee, so full-attention choice models and constant-inattention mixtures violate Slutsky cross-price asymmetry and understate active-choice paid enrollment.",
                "steps_left": 4,
                "precedents": ["L28", "L08"],
                "sides": {"over": combine_gates(f1["over"], g2, g3)},
                "one_fact_shortcut": {
                    "members": combine_gates(f1["const_pi"], g2, g3),
                    "figures": {
                        "F1a": f1["const_pi"]["s_paid_pct"],
                        "F1b": f1["const_pi"]["r_sub_cad"],
                        "F1c": f1["const_pi"]["p_ann_pct"],
                    },
                },
            },
            "S2": {
                "axis": "who",
                "opens": "Discount_Offset_Ratio_Pct",
                "said_out_loud": "Shoppers inside the strictly dominated CAD 88 to CAD 100 shipping-notch zone reveal a positive optimization-friction share a*, so frictionless bunching severely understates structural elasticity and nonlinear notch indifference must be inverted rather than a linear kink formula.",
                "steps_left": 4,
                "precedents": ["L09", "L29"],
                "sides": {"over": combine_gates(g1, f2["over"], g3)},
                "one_fact_shortcut": {
                    "members": combine_gates(g1, f2["linear_kink"], g3),
                    "figures": {
                        "F2a": f2["linear_kink"]["a_friction_pct"],
                        "F2b": f2["linear_kink"]["eps_struct"],
                        "F2c": f2["linear_kink"]["offset_ratio_pct"],
                    },
                },
            },
            "S3": {
                "axis": "against",
                "opens": "Program_Total_Net_Contribution_M",
                "said_out_loud": "Regional buyer-merchant matches obey Choo-Siow transferable-utility bilateral equilibrium with endogenous unmatched buyer and merchant outside options, so unconstrained matching regressions and fixed-margin raking misstate incremental volume under Verified Artisan supply expansion.",
                "steps_left": 4,
                "precedents": ["L28", "L11"],
                "sides": {"over": combine_gates(g1, g2, f3["over"])},
                "one_fact_shortcut": {
                    "members": combine_gates(g1, g2, f3["ras"]),
                    "figures": {
                        "F3a": f3["ras"]["dq_tot_k"],
                        "F3b": f3["ras"]["dq_art_k"],
                        "F3c": f3["ras"]["dq_std_k"],
                    },
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Observable proportional Slutsky cross-price asymmetry (ds_j/dp_d - ds_d/dp_j)/s_j on checkout_plan_menu_experiments_2025_2026.csv (golden DSC matches observed ratio; MNL, Nested Logit, Mixed Logit, and constant-pi0 all impose exact 0.0000); corroborated by dominated-region excess density a* in Step 2 (0.447 vs 0.000 frictionless) and outside-option Choo-Siow elasticities (0.49/0.49 vs 0.50/0.50) in Step 3",
            "observes_target": False,
            "truth": obs_sl,
            "golden": dsc_sl,
            "rivals": {
                "rigorous": 0.0,
                "direct": 0.0,
                "generous": 0.0,
                "hedge": 0.0,
                "cutoff": 0.0,
            },
        },
        "run_routes": run_routes,
        "steps": {
            "Step1": {
                "title": "Active-choice membership enrollment and subscription fee revenue (DSC Slutsky-asymmetry MLE)",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "Step2": {
                "title": "Structural checkout basket price elasticity and discount offset ratio (Kleven-Waseem dominated-region bunching)",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "Step3": {
                "title": "Equilibrium incremental matched orders under Artisan expansion (Choo-Siow two-sided matching)",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "figures": figures,
    }

    diagnostics = {
        "s1": s1, "s2": s2, "s3": s3,
        "f1": f1, "f2": f2, "f3": f3,
        "golden_gates": golden_gates,
        "truth_gates": truth_gates,
        "verdict": g_verdict,
        "lattice_verdicts": {k: verdict_of(v) for k, v in lattice.items()},
        "extra_rivals": {k: (v, verdict_of(v)) for k, v in extra_rivals.items()},
        "cartesian": {
            "total": len(f1_fam) * len(f2_fam) * len(f3_fam),
            "flips": sim_flips,
            "g1_min": sim_min_g1,
            "g2_range": [sim_min_g2_lo, sim_max_g2_hi],
            "g3_range": [sim_min_g3_lo, sim_max_g3_hi],
        },
    }
    return spec, diagnostics


if __name__ == "__main__":
    spec, diag = build_spec()
    print("=== HEARTHLINE MARKET FY2027 RELAUNCH CORE SUMMARY ===")
    print(f"Golden Verdict: {diag['verdict']}")
    print("Golden Gates:", {k: round(v, 3) for k, v in diag["golden_gates"].items()})
    print("Truth  Gates:", {k: round(v, 3) for k, v in diag["truth_gates"].items()})
    print("Cartesian 720-combo check:", diag["cartesian"])
    print("Step 1 Slutsky diag:", {k: round(v, 4) if isinstance(v, float) else [round(x, 4) for x in v] for k, v in diag["f1"]["slutsky_diag"].items()})
    print("Step 2 Dominated diag:", {k: round(v, 4) for k, v in diag["f2"]["dom_diag"].items()})
    print("Step 3 Choo-Siow diag:", {k: round(v, 4) for k, v in diag["f3"]["cs_diag"].items()})
    print("Lattice verdicts:", diag["lattice_verdicts"])
    print("Extra rivals:")
    for k, (gv, vd) in diag["extra_rivals"].items():
        print(f"  {k:20s}: G1={gv['Member_Net_Contribution_M']:+.2f}M, G2={gv['Discount_Offset_Ratio_Pct']:5.1f}%, G3={gv['Program_Total_Net_Contribution_M']:+.2f}M -> {vd}")
    print()
    sys.exit(corelib.run(spec))
