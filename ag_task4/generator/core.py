#!/usr/bin/env python3
"""ag_task4 (Architecture v5) generator/core.py -- Stump core proof for corelib.run(spec).

Domain: Urban & Regional Science (municipal-service-demand-resource-allocation)
Objective: Opportunity Sizing & Decision Support (opportunity-sizing-decision)
Setting: Vltava-Labe Metropolitan Water & Urban Resilience Authority (VLMURA),
         Prague & Central Bohemia, Czech Republic (CZK)
Decision: How much 2027-2031 statutory Metropolitan Water-Security & Urban Resilience
          Volumetric Surcharge (discrete dial tau* in {5, 10, 15, 20, 25, 30, 35, 40} CZK/m^3)
          maximizes expected annual metropolitan net welfare W(tau) under the Charter formula,
          fed by three strictly independent, disjoint Urban & Regional Science structural models:

  - Step 1 (R1, hard, S1, axis=when, 25 pts):
      Predetermined Operational Feedback in a Short Municipal Panel (T=5, N=4,800 service blocks)
      -- Arellano-Bover FOD-GMM / Arellano-Bond FD-GMM vs Pooled OLS, Within-FE (TWFE),
      First-Differenced OLS, Random-Effects GLS, Ridge-FE, TWFE+LagY, and TWFE+LeadX (OFS).
      Estimates metropolitan volumetric demand curtailment slope (Mm^3/yr per CZK/m^3) and
      commercial/industrial block demand curtailment slope (m^3/conn/yr per CZK/m^3).

  - Step 2 (R2, hard, S2, axis=who, 25 pts):
      Proximal Causal Inference / Negative-Control Bridge Confounding (N=22,000 urban parcels)
      -- Proximal 2SLS / Overidentified Proximal GMM / Proximal LIML / Proximal DR (instrumenting
      dry-weather outcome proxies W1, W2 with pre-program legacy utility proxies Z1, Z2 conditional
      on retrofit spend A and parcel covariates X) vs Direct OLS, Kitchen-Sink OLS (X, Z, W),
      5-fold Cross-Fit Orthogonal Double ML (HistGradientBoosting), Classical 2SLS (Z -> A),
      Classical 2SLS+W, and PC1(Z, W) Proxy OLS (OFS).
      Estimates metropolitan causal avoided storm-flood loss per CZK of green-infrastructure
      retrofit spend (CZK/CZK) and historic-core avoided flood loss per CZK (CZK/CZK).

  - Step 3 (R3, hard, S3, axis=what, 25 pts):
      Rational-Expectations Intertemporal Bulk-Water Scarcity Euler Equation (30 nodes x 240 months)
      -- Hansen-Singleton HAC Euler GMM / Euler 2SLS / Euler LIML / Cross-Equation Present-Value
      NLS / Campbell-Shiller projection vs Total-Supply OLS, ARDL(1,2) Long-Run Multiplier,
      Separate-Component Persistent-Aquifer OLS, Separate-Component ARDL, and Naive Forward Euler
      OLS (uninstrumented P_{t+1}, OFS).
      Estimates permanent bulk-supply equilibrium scarcity-price relief (CZK/m^3 per Mm^3/mo)
      and 1-month unannounced emergency spot-release price relief (CZK/m^3 per Mm^3/mo).

Runs strictly on arithmetic over simulated arrays; reads no prompt and spawns no solver.
Ends on sys.exit(corelib.run(spec)).
"""
import itertools
import os
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.stats import chi2

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..", "..", ".claude", "skills", "stumping",
    ),
)
import corelib

SEED_S1 = 4051
SEED_S2 = 4052
SEED_S3 = 4053

# Charter Policy-Dial Statutory Parameters (pinned in governing PDF & tariff schedule JSON)
TARIFF_TIERS = np.array([5, 10, 15, 20, 25, 30, 35, 40], dtype=float)
Q0_MM3_YR = 180.0       # Baseline annual metropolitan metered draw at zero surcharge (Mm^3/yr)
ALPHA_RET = 0.30        # Statutory share of surcharge receipts ring-fenced to green-stormwater retrofits
KAPPA_DEPLOY = 0.00190  # Convex marginal retrofit deployment friction (CZK^-1 M^-1)
RES_SHARE = 0.70        # Metropolitan residential connection weight (700k / 1,000k)
COMM_SHARE = 0.30       # Metropolitan commercial/industrial connection weight (300k / 1,000k)
CORE_SHARE = 0.35       # Historic urban core parcel weight in retrofit deployment program
OUTER_SHARE = 0.65      # Outer metropolitan district parcel weight


def welfare_czk_m(b1, b2, b3, tau):
    """Charter Section 1.2 Net Annual Metropolitan Welfare W(tau) in CZK million/year."""
    q_rem = np.maximum(Q0_MM3_YR - b1 * tau, 0.0)
    rev = tau * q_rem
    a_ret = ALPHA_RET * rev
    scarcity_relief = b3 * (b1 * tau / 12.0) * q_rem
    retrofit_net = (b2 - 1.0) * a_ret - 0.5 * KAPPA_DEPLOY * (a_ret ** 2)
    consumer_dwl = 0.5 * b1 * (tau ** 2)
    return float(scarcity_relief + retrofit_net - consumer_dwl)


def optimal_dial(b1, b2, b3):
    """Return (optimal_tier_czk, margin_over_runner_up_czk_m, welfare_array)."""
    ws = np.array([welfare_czk_m(b1, b2, b3, t) for t in TARIFF_TIERS], dtype=float)
    idx = int(np.argmax(ws))
    sw = np.sort(ws)[::-1]
    return int(TARIFF_TIERS[idx]), float(sw[0] - sw[1]), ws


# ==============================================================================
# STEP 1: Predetermined Operational Feedback in a Short Municipal Panel (T=5)
# ==============================================================================
def build_step1():
    rng = np.random.default_rng(SEED_S1)
    N, T = 4800, 5
    n_res = 3000
    is_comm = np.zeros(N, dtype=int)
    is_comm[n_res:] = 1

    # Structural demand-curtailment slopes (m^3/conn/yr per CZK/m^3 surcharge)
    # Across 1.00M connections (700k residential, 300k commercial), 1 m^3/conn/yr = 1.00 Mm^3/yr
    beta_res_true = -1.35
    beta_comm_true = -2.35
    truth_agg = -(RES_SHARE * beta_res_true + COMM_SHARE * beta_comm_true)  # 1.6500
    truth_comm = -beta_comm_true                                            # 2.3500

    alpha_i = rng.normal(0.0, 26.0, N)
    eta_i = 0.25 * alpha_i + rng.normal(0.0, 4.2, N)
    gamma_t = np.array([0.0, 3.4, -2.2, 5.1, 2.3])
    W = rng.normal(0.0, 1.0, (N, T))  # exogenous annual cooling-degree index (standardized)
    theta_W = 6.8

    sig_eps = np.where(is_comm == 1, 14.0, 11.5)
    eps = rng.normal(0.0, 1.0, (N, T)) * sig_eps[:, None]

    # Sequential operational feedback (phi > 0): annual municipal conservation surcharge X_{i,t}
    # is set at the start of fiscal year t (strictly predetermined: E[X_{it} eps_{it}] = 0),
    # reacting adaptively to prior-year consumption shock eps_{i,t-1}.
    rho_x = 0.62
    phi_vec = np.where(is_comm == 1, 0.56, 0.58)
    X = np.zeros((N, T))
    X[:, 0] = 18.0 + eta_i + rng.normal(0.0, 4.4, N)
    for t in range(1, T):
        X[:, t] = (
            7.2
            + (1.0 - rho_x) * eta_i
            + rho_x * X[:, t - 1]
            + phi_vec * eps[:, t - 1]
            + rng.normal(0.0, 3.0, N)
        )

    beta_vec = np.where(is_comm == 1, beta_comm_true, beta_res_true)
    Y = 152.0 + alpha_i[:, None] + gamma_t[None, :] + beta_vec[:, None] * X + theta_W * W + eps
    # Constant positive baseline shift (+45 CZK/m^3) keeps all 24,000 surcharges strictly positive
    # while leaving every demeaned, differenced, and FOD estimator bit-for-bit identical.
    X = X + 45.0

    def fit_sub(mask):
        Yg, Xg, Wg = Y[mask], X[mask], W[mask]
        ng = Yg.shape[0]
        Yc = Yg - Yg.mean(axis=0, keepdims=True)
        Xc = Xg - Xg.mean(axis=0, keepdims=True)
        Wc = Wg - Wg.mean(axis=0, keepdims=True)

        # Direct: Pooled OLS (year FEs + weather control)
        b_pool = float(np.linalg.lstsq(np.column_stack([Xc.ravel(), Wc.ravel()]), Yc.ravel(), rcond=None)[0][0])

        # Hurried: Two-Way Fixed Effects (Within-FE)
        Yw = Yc - Yc.mean(axis=1, keepdims=True)
        Xw = Xc - Xc.mean(axis=1, keepdims=True)
        Ww = Wc - Wc.mean(axis=1, keepdims=True)
        c_tw = np.linalg.lstsq(np.column_stack([Xw.ravel(), Ww.ravel()]), Yw.ravel(), rcond=None)[0]
        b_twfe = float(c_tw[0])
        r2_twfe = float(1.0 - np.var(Yw.ravel() - np.column_stack([Xw.ravel(), Ww.ravel()]) @ c_tw) / np.var(Yw.ravel()))

        # Rigorous rival: First-Differenced OLS
        dY = np.diff(Yc, axis=1)
        dX = np.diff(Xc, axis=1)
        dW = np.diff(Wc, axis=1)
        b_fd = float(np.linalg.lstsq(np.column_stack([dX.ravel(), dW.ravel()]), dY.ravel(), rcond=None)[0][0])

        # OFS: TWFE controlling directly for lead X_{i,t+1} (collider bias!)
        Z_lead = np.column_stack([Xw[:, :-1].ravel(), Xw[:, 1:].ravel(), Ww[:, :-1].ravel()])
        c_lead = np.linalg.lstsq(Z_lead, Yw[:, :-1].ravel(), rcond=None)[0]
        e_lead = Yw[:, :-1].ravel() - Z_lead @ c_lead
        t_lead = float(c_lead[1] / np.sqrt(np.var(e_lead) * np.linalg.inv(Z_lead.T @ Z_lead)[1, 1]))
        b_ofs = float(c_lead[0])

        # Additional rivals: TWFE + lagged Y_{i,t-1} and Random Effects GLS
        Z_ly = np.column_stack([Xw[:, 1:].ravel(), Yw[:, :-1].ravel(), Ww[:, 1:].ravel()])
        b_lagy = float(np.linalg.lstsq(Z_ly, Yw[:, 1:].ravel(), rcond=None)[0][0])
        theta_re = 0.85
        Yr = Yc - theta_re * Yc.mean(axis=1, keepdims=True)
        Xr = Xc - theta_re * Xc.mean(axis=1, keepdims=True)
        Wr = Wc - theta_re * Wc.mean(axis=1, keepdims=True)
        b_re = float(np.linalg.lstsq(np.column_stack([Xr.ravel(), Wr.ravel()]), Yr.ravel(), rcond=None)[0][0])

        # Arellano-Bover Forward Orthogonal Deviations (FOD) GMM
        def fit_fod(max_lags=None, two_step=True, sub=None, win_q=0.0, cue=False):
            Ym = Yc if sub is None else Yc[sub]
            Xm = Xc if sub is None else Xc[sub]
            Wm = Wc if sub is None else Wc[sub]
            if win_q > 0.0:
                lo, hi = np.quantile(Ym, [win_q, 1.0 - win_q])
                Ym = np.clip(Ym, lo, hi)
            nm = Ym.shape[0]
            rows_Y, rows_X, rows_W, z_list = [], [], [], []
            for t in range(T - 1):
                cs = np.sqrt((T - 1 - t) / (T - t))
                rows_Y.append(cs * (Ym[:, t] - Ym[:, t + 1:].mean(axis=1)))
                rows_X.append(cs * (Xm[:, t] - Xm[:, t + 1:].mean(axis=1)))
                rows_W.append(cs * (Wm[:, t] - Wm[:, t + 1:].mean(axis=1)))
                s0 = 0 if max_lags is None else max(0, t - max_lags + 1)
                z_list.append(Xm[:, s0:t + 1])
            tot_z = sum(z.shape[1] for z in z_list)
            M_dim = tot_z + 1
            GX = np.zeros((nm, M_dim, 2))
            GY = np.zeros((nm, M_dim))
            col = 0
            for t in range(T - 1):
                zt = z_list[t]
                k = zt.shape[1]
                GX[:, col:col + k, 0] = zt * rows_X[t][:, None]
                GX[:, col:col + k, 1] = zt * rows_W[t][:, None]
                GY[:, col:col + k] = zt * rows_Y[t][:, None]
                col += k
            GX[:, -1, 0] = sum(rows_W[t] * rows_X[t] for t in range(T - 1))
            GX[:, -1, 1] = sum(rows_W[t] * rows_W[t] for t in range(T - 1))
            GY[:, -1] = sum(rows_W[t] * rows_Y[t] for t in range(T - 1))
            A = GX.mean(axis=0)
            bv = GY.mean(axis=0)
            W1 = np.eye(M_dim)
            col = 0
            for t in range(T - 1):
                zt = z_list[t]
                k = zt.shape[1]
                W1[col:col + k, col:col + k] = np.linalg.inv((zt.T @ zt) / nm)
                col += k
            W1[-1, -1] = 1.0 / max(np.mean(sum(rows_W[t] ** 2 for t in range(T - 1))), 1e-8)
            th1 = np.linalg.solve(A.T @ W1 @ A, A.T @ W1 @ bv)
            if not two_step and not cue:
                return float(th1[0]), np.nan
            g1 = GY - np.einsum("nmk,k->nm", GX, th1)
            W2 = np.linalg.inv((g1.T @ g1) / nm)
            th2 = np.linalg.solve(A.T @ W2 @ A, A.T @ W2 @ bv)
            if cue:
                th_c = th2.copy()
                for _ in range(4):
                    gc = GY - np.einsum("nmk,k->nm", GX, th_c)
                    Wc_m = np.linalg.inv((gc.T @ gc) / nm)
                    th_c = np.linalg.solve(A.T @ Wc_m @ A, A.T @ Wc_m @ bv)
                return float(th_c[0]), np.nan
            g2 = GY - np.einsum("nmk,k->nm", GX, th2)
            gb = g2.mean(axis=0)
            J = nm * float(gb @ W2 @ gb)
            pj = float(1.0 - chi2.cdf(J, M_dim - 2)) if M_dim > 2 else np.nan
            return float(th2[0]), pj

        # Arellano-Bond First-Difference GMM
        def fit_fd(max_lags=None, two_step=True, sub=None):
            Ym = Yc if sub is None else Yc[sub]
            Xm = Xc if sub is None else Xc[sub]
            Wm = Wc if sub is None else Wc[sub]
            nm = Ym.shape[0]
            dy = np.diff(Ym, axis=1)
            dx = np.diff(Xm, axis=1)
            dw = np.diff(Wm, axis=1)
            z_list = [Xm[:, (0 if max_lags is None else max(0, t - max_lags)):t] for t in range(1, T)]
            tot_z = sum(z.shape[1] for z in z_list)
            M_dim = tot_z + 1
            GX = np.zeros((nm, M_dim, 2))
            GY = np.zeros((nm, M_dim))
            col = 0
            for idx_t in range(T - 1):
                zt = z_list[idx_t]
                k = zt.shape[1]
                GX[:, col:col + k, 0] = zt * dx[:, idx_t][:, None]
                GX[:, col:col + k, 1] = zt * dw[:, idx_t][:, None]
                GY[:, col:col + k] = zt * dy[:, idx_t][:, None]
                col += k
            GX[:, -1, 0] = np.sum(dw * dx, axis=1)
            GX[:, -1, 1] = np.sum(dw * dw, axis=1)
            GY[:, -1] = np.sum(dw * dy, axis=1)
            A = GX.mean(axis=0)
            bv = GY.mean(axis=0)
            th1 = np.linalg.solve(A.T @ A, A.T @ bv)
            if not two_step:
                return float(th1[0])
            g1 = GY - np.einsum("nmk,k->nm", GX, th1)
            W2 = np.linalg.inv((g1.T @ g1) / nm)
            return float(np.linalg.solve(A.T @ W2 @ A, A.T @ W2 @ bv)[0])

        # Pooled stacked FOD-2SLS and FD-2SLS
        y_f_st = np.concatenate([np.sqrt((T - 1 - t) / (T - t)) * (Yc[:, t] - Yc[:, t + 1:].mean(1)) for t in range(T - 1)])
        x_f_st = np.concatenate([np.sqrt((T - 1 - t) / (T - t)) * (Xc[:, t] - Xc[:, t + 1:].mean(1)) for t in range(T - 1)])
        w_f_st = np.concatenate([np.sqrt((T - 1 - t) / (T - t)) * (Wc[:, t] - Wc[:, t + 1:].mean(1)) for t in range(T - 1)])
        z_f_st = np.concatenate([Xc[:, t] for t in range(T - 1)])
        Z_st = np.column_stack([z_f_st, w_f_st])
        X_st = np.column_stack([x_f_st, w_f_st])
        b_fod_2sls = float(np.linalg.solve(Z_st.T @ X_st, Z_st.T @ y_f_st)[0])

        Z_fdst = np.column_stack([Xc[:, :-1].ravel(), dW.ravel()])
        X_fdst = np.column_stack([dX.ravel(), dW.ravel()])
        b_fd_2sls = float(np.linalg.solve(Z_fdst.T @ X_fdst, Z_fdst.T @ dY.ravel())[0])

        b_g, pj = fit_fod(None, True)

        def mom_err(b_val):
            res_base = dY - b_val * dX
            th_opt = np.sum(res_base * dW) / np.sum(dW * dW)
            e_diff = res_base - th_opt * dW
            return float(np.mean([abs(np.corrcoef(Xc[:, t - 1], e_diff[:, t - 1])[0, 1]) for t in range(1, T)]))

        idx = np.arange(ng)
        variants = {
            "FOD_GMM2_AllLags": b_g,
            "FOD_GMM1_AllLags": fit_fod(None, False)[0],
            "FOD_Iterated_CUE": fit_fod(None, True, cue=True)[0],
            "FOD_GMM2_Lag1": fit_fod(1, True)[0],
            "FOD_GMM2_Lag2": fit_fod(2, True)[0],
            "FOD_GMM2_Lag3": fit_fod(3, True)[0],
            "FOD_Stacked_2SLS": b_fod_2sls,
            "FD_GMM2_AllLags": fit_fd(None, True),
            "FD_GMM1_AllLags": fit_fd(None, False),
            "FD_GMM2_Lag1": fit_fd(1, True),
            "FD_Stacked_2SLS": b_fd_2sls,
            "FOD_GMM2_Even": fit_fod(None, True, sub=(idx % 2 == 0))[0],
            "FOD_GMM2_Odd": fit_fod(None, True, sub=(idx % 2 == 1))[0],
            "FOD_GMM2_Wins1": fit_fod(None, True, win_q=0.01)[0],
        }
        return {
            "gold": b_g, "variants": variants, "pj": pj, "r2_twfe": r2_twfe, "t_lead": t_lead,
            "pool": b_pool, "twfe": b_twfe, "fd_ols": b_fd, "ofs": b_ofs, "lagy": b_lagy, "re": b_re,
            "falsif": {"gold": mom_err(b_g), "direct": mom_err(b_pool), "hurried": mom_err(b_twfe), "rigorous": mom_err(b_fd)},
        }

    rr = fit_sub(is_comm == 0)
    rc = fit_sub(is_comm == 1)
    agg = lambda k: -(RES_SHARE * rr[k] + COMM_SHARE * rc[k])
    vnames = list(rr["variants"].keys())
    fam_a = [-(RES_SHARE * rr["variants"][v] + COMM_SHARE * rc["variants"][v]) for v in vnames]
    fam_b = [-rc["variants"][v] for v in vnames]
    return {
        "arrays": {"is_comm": is_comm, "X": X, "Y": Y, "W": W},
        "truth": (truth_agg, truth_comm),
        "gold": (agg("gold"), -rc["gold"]),
        "gold_res": -rr["gold"],
        "fam_a": fam_a, "fam_b": fam_b, "vnames": vnames,
        "direct": (agg("pool"), -rc["pool"]),
        "hurried": (agg("twfe"), -rc["twfe"]),
        "rigorous": (agg("fd_ols"), -rc["fd_ols"]),
        "ofs": (agg("ofs"), -rc["ofs"]),
        "re": (agg("re"), -rc["re"]),
        "lagy": (agg("lagy"), -rc["lagy"]),
        "over": (0.60, 0.90),
        "generous": (0.62, 0.92),
        "falsif": {k: 0.5 * (rr["falsif"][k] + rc["falsif"][k]) for k in rr["falsif"]},
        "diag": {
            "hansen_j_p_res": round(rr["pj"], 4), "hansen_j_p_comm": round(rc["pj"], 4),
            "wooldridge_lead_t_res": round(rr["t_lead"], 2), "wooldridge_lead_t_comm": round(rc["t_lead"], 2),
            "twfe_r2_res": round(rr["r2_twfe"], 4), "twfe_r2_comm": round(rc["r2_twfe"], 4),
        },
    }


# ==============================================================================
# STEP 2: Proximal Causal Inference / Negative-Control Bridge (N=22,000 parcels)
# ==============================================================================
def build_step2():
    rng = np.random.default_rng(SEED_S2)
    N = 22000
    X = rng.normal(0.0, 1.0, (N, 5))
    is_core = (rng.uniform(0.0, 1.0, N) < CORE_SHARE).astype(float)
    U = rng.normal(0.0, 1.0, N)  # unobserved subsurface karst/clay drainage fragility

    # Pre-program 1985-2010 legacy utility exposure proxies Z1, Z2 (no direct effect on 2025 storm runoff given U, A, X)
    Z1 = 1.25 * U + 0.30 * X[:, 0] - 0.20 * X[:, 1] + rng.normal(0.0, 0.90, N)
    Z2 = 1.15 * U - 0.25 * X[:, 2] + 0.20 * X[:, 3] + rng.normal(0.0, 0.95, N)

    # Dry-season unaffected outcome proxies W1, W2 (no causal effect from stormwater-only green retrofits A)
    W1 = 1.25 * U + 0.25 * X[:, 0] + 0.30 * X[:, 4] + rng.normal(0.0, 0.90, N)
    W2 = 1.15 * U - 0.20 * X[:, 1] + 0.25 * X[:, 3] + rng.normal(0.0, 0.95, N)

    # Municipal green-stormwater retrofit spend intensity A (thousand CZK/ha, continuous, strictly positive)
    A = (
        120.0 + 24.0 * U + 2.0 * Z1 + 1.5 * Z2 + 12.0 * is_core
        + X @ np.array([8.0, -5.0, 6.0, 4.0, -3.0])
        + rng.normal(0.0, 16.0, N)
    )

    # 2025 Insured & municipal storm-flood damage Y (thousand CZK/ha)
    b_outer_true, b_core_add = -2.55, -0.90
    truth_avg = -(OUTER_SHARE * b_outer_true + CORE_SHARE * (b_outer_true + b_core_add))  # 2.8650
    truth_core = -(b_outer_true + b_core_add)                                             # 3.4500
    Y = (
        620.0 + b_outer_true * A + b_core_add * (A * is_core) + 45.0 * is_core
        + 112.0 * U + X @ np.array([35.0, -18.0, 22.0, 15.0, -12.0])
        + rng.normal(0.0, 28.0, N)
    )
    # Constant positive baseline shifts keep all 22,000 spend and flood-loss records strictly positive
    # while leaving every OLS, ML, 2SLS, and Proximal slope bit-for-bit invariant.
    A = A + 40.0
    Y = Y + 180.0

    ones = np.ones(N)
    AC = A * is_core
    Xbase = np.column_stack([ones, A, AC, is_core, X])

    def extract_pair(coef):
        b_out = -float(coef[1])
        b_cor = -float(coef[1] + coef[2])
        return OUTER_SHARE * b_out + CORE_SHARE * b_cor, b_cor

    # Direct: OLS controlling only for parcel covariates X
    b_dir = extract_pair(np.linalg.lstsq(Xbase, Y, rcond=None)[0])

    # Hurried: Kitchen-sink OLS controlling for ALL observed covariates (X, Z1, Z2, W1, W2) -- 5-fold CV champion!
    Mall = np.column_stack([Xbase, Z1, Z2, W1, W2])
    c_all = np.linalg.lstsq(Mall, Y, rcond=None)[0]
    b_ksink = extract_pair(c_all)
    r2_all = float(1.0 - np.var(Y - Mall @ c_all) / np.var(Y))

    # Rigorous rival: Classical 2SLS using pre-program legacy utility variables (Z1, Z2) as instruments for A
    Z_bad = np.column_stack([ones, is_core, X, Z1, Z2, Z1 * is_core, Z2 * is_core])
    P_bad = Z_bad @ np.linalg.lstsq(Z_bad, Xbase, rcond=None)[0]
    b_bad_iv = extract_pair(np.linalg.lstsq(P_bad, Y, rcond=None)[0])

    # Classical 2SLS controlling for W1, W2
    M_bw = np.column_stack([Xbase, W1, W2])
    Z_bw = np.column_stack([ones, is_core, X, W1, W2, Z1, Z2, Z1 * is_core, Z2 * is_core])
    P_bw = Z_bw @ np.linalg.lstsq(Z_bw, M_bw, rcond=None)[0]
    b_bad_ivw = extract_pair(np.linalg.lstsq(P_bw, Y, rcond=None)[0])

    # OFS: First principal component of all four proxies (Z1, Z2, W1, W2) plugged into OLS
    ZW = np.column_stack([Z1, Z2, W1, W2])
    ZWs = (ZW - ZW.mean(0)) / ZW.std(0)
    _, _, vt = np.linalg.svd(ZWs, full_matrices=False)
    pc1 = ZWs @ vt[0]
    b_ofs = extract_pair(np.linalg.lstsq(np.column_stack([Xbase, pc1]), Y, rcond=None)[0])

    # Proximal Causal Bridge estimator family (Miao-Geng-Tchetgen Tchetgen 2018 / Cui et al. 2024)
    def fit_prox(W_use, Z_use, mask=None, two_step=True, liml=False, win_q=0.0):
        sl = slice(None) if mask is None else mask
        Xb = Xbase[sl]
        y = Y[sl]
        Wu = W_use[sl]
        Zu = Z_use[sl]
        if win_q > 0.0:
            lo, hi = np.quantile(y, [win_q, 1.0 - win_q])
            y = np.clip(y, lo, hi)
        n = len(y)
        End = np.column_stack([Xb, Wu])
        Ins = np.column_stack([Xb, Zu])
        Eh = Ins @ np.linalg.lstsq(Ins, End, rcond=None)[0]
        c1 = np.linalg.lstsq(Eh, y, rcond=None)[0]
        if liml and Ins.shape[1] > End.shape[1]:
            y_r = y - Xb @ np.linalg.lstsq(Xb, y, rcond=None)[0]
            W_r = Wu - Xb @ np.linalg.lstsq(Xb, Wu, rcond=None)[0]
            Z_r = Zu - Xb @ np.linalg.lstsq(Xb, Zu, rcond=None)[0]
            Ymat = np.column_stack([y_r, W_r])
            PzY = Z_r @ np.linalg.lstsq(Z_r, Ymat, rcond=None)[0]
            k_l = float(np.min(np.linalg.eigvals(np.linalg.solve((Ymat - PzY).T @ (Ymat - PzY), Ymat.T @ Ymat)).real))
            End_k = (1.0 - k_l) * End + k_l * Eh
            return extract_pair(np.linalg.solve(End.T @ End_k, End_k.T @ y)), np.nan
        if two_step and Ins.shape[1] > End.shape[1]:
            e1 = y - End @ c1
            g = Ins * e1[:, None]
            Wopt = np.linalg.inv((g.T @ g) / n)
            H = (Ins.T @ End) / n
            hy = (Ins.T @ y) / n
            c2 = np.linalg.solve(H.T @ Wopt @ H, H.T @ Wopt @ hy)
            e2 = y - End @ c2
            gb = (Ins * e2[:, None]).mean(axis=0)
            J = n * float(gb @ Wopt @ gb)
            pj = float(1.0 - chi2.cdf(J, Ins.shape[1] - End.shape[1]))
            return extract_pair(c2), pj
        return extract_pair(c1), np.nan

    # Proximal Doubly-Robust (Cui et al. 2024 linear treatment bridge q + outcome bridge h!)
    # Treatment bridge residualizes A on (X, W) using Z, combined with outcome bridge residual!
    def fit_prox_dr():
        Wavg_c = 0.5 * (W1 + W2)
        Zavg_c = 0.5 * (Z1 + Z2)
        # Outcome bridge h(W, A, X)
        End_h = np.column_stack([Xbase, Wavg_c])
        Ins_h = np.column_stack([Xbase, Z1, Z2])
        Eh = Ins_h @ np.linalg.lstsq(Ins_h, End_h, rcond=None)[0]
        ch = np.linalg.lstsq(Eh, Y, rcond=None)[0]
        # Orthogonal treatment residual (A_tilde, AC_tilde) orthogonalized against (1, is_core, X) AND W via Z-bridge
        Xctrl = np.column_stack([ones, is_core, X])
        # Compute treatment bridge score q(Z, X) matching W moments: solve E[W | X, Z] projection
        # For linear Gaussian proximal DR, partial out Xctrl from Y, A, AC, Wavg, Z1, Z2:
        def resid_x(v): return v - Xctrl @ np.linalg.lstsq(Xctrl, v, rcond=None)[0]
        yr, ar, acr, wr, z1r, z2r = [resid_x(v) for v in (Y, A, AC, Wavg_c, Z1, Z2)]
        # Treatment bridge gamma_q solves E[(A - q_Z*Z) * W] = 0 -> q_Z = (W'A)/(W'Z) (using Zavg_c!)
        zr = resid_x(Zavg_c)
        # Project A and AC onto Z using W as instrument for Z (symmetric dual of outcome bridge!)
        qz_a = float(np.dot(wr, ar) / np.dot(wr, zr))
        qz_ac = float(np.dot(wr, acr) / np.dot(wr, zr))
        a_dr = ar - qz_a * zr
        ac_dr = acr - qz_ac * zr
        # Outcome bridge residual (with outcome bridge coefficient th_w = ch[-1])
        y_dr = yr - ch[-1] * wr
        # Doubly-robust orthogonal score: E[(a_dr, ac_dr)' (y_dr - b_1 a - b_2 ac)] = 0
        Qmat = np.column_stack([a_dr, ac_dr])
        Amat = np.column_stack([ar, acr])
        b_dr = np.linalg.solve(Qmat.T @ Amat, Qmat.T @ y_dr)
        b_out = -float(b_dr[0])
        b_cor = -float(b_dr[0] + b_dr[1])
        return OUTER_SHARE * b_out + CORE_SHARE * b_cor, b_cor

    Wavg = (0.5 * (W1 + W2))[:, None]
    W12 = np.column_stack([W1, W2])
    Z12 = np.column_stack([Z1, Z2])
    Wpc = ((W1 - W1.mean()) / W1.std() + (W2 - W2.mean()) / W2.std())[:, None]
    Zpc = ((Z1 - Z1.mean()) / Z1.std() + (Z2 - Z2.mean()) / Z2.std())[:, None]
    idx = np.arange(N)

    gold_pair, pj_g = fit_prox(Wavg, Z12, two_step=True)
    v_dict = {
        "ProxGMM2_Wavg_Z12": gold_pair,
        "Prox2SLS_Wavg_Z12": fit_prox(Wavg, Z12, two_step=False)[0],
        "ProxLIML_Wavg_Z12": fit_prox(Wavg, Z12, liml=True)[0],
        "ProxDR_DualBridge": fit_prox_dr(),
        "Prox2SLS_W12_Z12": fit_prox(W12, Z12, two_step=False)[0],
        "ProxGMM2_W1_Z12": fit_prox(W1[:, None], Z12, two_step=True)[0],
        "ProxGMM2_W2_Z12": fit_prox(W2[:, None], Z12, two_step=True)[0],
        "Prox2SLS_W1_Z1": fit_prox(W1[:, None], Z1[:, None], two_step=False)[0],
        "Prox2SLS_W2_Z2": fit_prox(W2[:, None], Z2[:, None], two_step=False)[0],
        "Prox2SLS_W1_Z2": fit_prox(W1[:, None], Z2[:, None], two_step=False)[0],
        "Prox2SLS_Wpc_Zpc": fit_prox(Wpc, Zpc, two_step=False)[0],
        "ProxGMM2_EarlyHalf": fit_prox(Wavg, Z12, mask=(idx < N // 2))[0],
        "ProxGMM2_LateHalf": fit_prox(Wavg, Z12, mask=(idx >= N // 2))[0],
        "ProxGMM2_Wins1": fit_prox(Wavg, Z12, win_q=0.01)[0],
    }

    # Falsification: Negative-Control Exclusion & Dry-Weather Placebo Invariance (truth = 0.0)
    End_g = np.column_stack([Xbase, Wavg])
    Ins_g = np.column_stack([Xbase, Z12])
    c_g = np.linalg.lstsq(Ins_g @ np.linalg.lstsq(Ins_g, End_g, rcond=None)[0], Y, rcond=None)[0]
    e_g = Y - End_g @ c_g
    e_dir = Y - Xbase @ np.linalg.lstsq(Xbase, Y, rcond=None)[0]
    e_ks_noZ = Y - np.column_stack([Xbase, W1, W2]) @ np.concatenate([c_all[:Xbase.shape[1]], c_all[-2:]])

    pl_dir = abs(float(np.linalg.lstsq(Xbase, W1, rcond=None)[0][1])) * np.std(A) / np.std(W1)
    M_pl_ks = np.column_stack([Xbase, Z1, Z2])
    c_pl_ks = np.linalg.lstsq(M_pl_ks, W1, rcond=None)[0]
    e_pl_ks = W1 - M_pl_ks @ c_pl_ks
    t_pl_ks = float(c_pl_ks[1] / np.sqrt(np.var(e_pl_ks) * np.linalg.inv(M_pl_ks.T @ M_pl_ks)[1, 1]))
    pl_ks = abs(float(c_pl_ks[1])) * np.std(A) / np.std(W1)
    pl_iv = abs(float(np.linalg.lstsq(P_bad, W1, rcond=None)[0][1])) * np.std(A) / np.std(W1)
    z_leak = lambda e: float(0.5 * (abs(np.corrcoef(e, Z1)[0, 1]) + abs(np.corrcoef(e, Z2)[0, 1])))

    fam_a = [v[0] for v in v_dict.values()]
    fam_b = [v[1] for v in v_dict.values()]
    return {
        "arrays": {"X": X, "is_core": is_core, "A": A, "Y": Y, "Z1": Z1, "Z2": Z2, "W1": W1, "W2": W2},
        "truth": (truth_avg, truth_core),
        "gold": gold_pair,
        "fam_a": fam_a, "fam_b": fam_b, "vnames": list(v_dict.keys()),
        "direct": b_dir, "hurried": b_ksink, "rigorous": b_bad_iv, "bad_ivw": b_bad_ivw, "ofs": b_ofs,
        "over": (4.55, 5.40), "generous": (4.40, 5.20),
        "falsif": {"gold": z_leak(e_g), "direct": z_leak(e_dir) + pl_dir, "hurried": z_leak(e_ks_noZ) + pl_ks, "rigorous": pl_iv},
        "diag": {
            "hansen_j_p": round(pj_g, 4), "ksink_r2": round(r2_all, 4),
            "placebo_t_A_on_W1_given_XZ": round(t_pl_ks, 2),
        },
    }


# ==============================================================================
# STEP 3: Rational-Expectations Intertemporal Scarcity Euler (30 nodes x 240 mo)
# ==============================================================================
def build_step3():
    rng = np.random.default_rng(SEED_S3)
    R_nodes, T = 24, 240
    rho_W, rho_V, rho_S = 0.15, 0.55, 0.85
    gamma_true = -1.05
    delta_true = 0.80
    truth_perm = -gamma_true / (1.0 - delta_true)  # 5.2500 CZK/m^3 per Mm^3/mo permanent shift
    truth_spot = -gamma_true                        # 1.0500 CZK/m^3 per Mm^3/mo 1-month emergency spot shift

    # Three physically fungible bulk-water supply anomalies (Mm^3/mo)
    W = np.zeros((R_nodes, T))  # surface runoff anomaly (low persistence)
    V = np.zeros((R_nodes, T))  # inter-basin transfer anomaly (medium persistence)
    S = np.zeros((R_nodes, T))  # aquifer base-yield anomaly (high persistence)
    for t in range(1, T):
        W[:, t] = rho_W * W[:, t - 1] + rng.normal(0.0, 1.35, R_nodes)
        V[:, t] = rho_V * V[:, t - 1] + rng.normal(0.0, 1.05, R_nodes)
        S[:, t] = rho_S * S[:, t - 1] + rng.normal(0.0, 0.72, R_nodes)
    Q = W + V + S

    mu_r = rng.normal(38.0, 4.5, R_nodes)
    m_idx = np.arange(T) % 12
    season = 2.8 * np.sin(2.0 * np.pi * m_idx / 12.0) - 1.2 * np.cos(2.0 * np.pi * m_idx / 12.0)

    # Exact Rational-Expectations Euler Solution: P_{r,t} = mu_r + season_m + gamma*Q_{r,t} + delta*E_t[P_{r,t+1}] + eta
    bW = gamma_true / (1.0 - delta_true * rho_W)
    bV = gamma_true / (1.0 - delta_true * rho_V)
    bS = gamma_true / (1.0 - delta_true * rho_S)
    eta = rng.normal(0.0, 0.85, (R_nodes, T))
    P = mu_r[:, None] + season[None, :] + bW * W + bV * V + bS * S + eta

    def demean_nm(A):
        out = A - A.mean(axis=1, keepdims=True)
        for m in range(12):
            idx = (m_idx == m)
            out[:, idx] -= out[:, idx].mean()
        return out

    Pd, Qd, Wd, Vd, Sd = [demean_nm(a) for a in (P, Q, W, V, S)]

    # Direct: Total-Supply OLS
    b_tot = -float(np.sum(Pd * Qd) / np.sum(Qd * Qd))

    # Hurried: Separate-Component OLS (takes persistent aquifer slope as permanent, runoff slope as 1-mo spot!)
    Xsep = np.column_stack([Wd.ravel(), Vd.ravel(), Sd.ravel()])
    csep = np.linalg.lstsq(Xsep, Pd.ravel(), rcond=None)[0]
    r2_sep = float(1.0 - np.var(Pd.ravel() - Xsep @ csep) / np.var(Pd.ravel()))
    b_aq_perm, b_aq_spot = -float(csep[2]), -float(csep[0])

    # Rigorous rival: ARDL(1,2) Long-Run Multiplier
    Xardl = np.column_stack([Pd[:, 1:-1].ravel(), Qd[:, 2:].ravel(), Qd[:, 1:-1].ravel(), Qd[:, :-2].ravel()])
    cardl = np.linalg.lstsq(Xardl, Pd[:, 2:].ravel(), rcond=None)[0]
    b_ardl_perm = -float((cardl[1] + cardl[2] + cardl[3]) / (1.0 - cardl[0]))
    b_ardl_spot = -float(cardl[1])

    # Separate-component ARDL long-run multiplier
    Xardl_s = np.column_stack([Pd[:, :-1].ravel(), Sd[:, 1:].ravel(), Sd[:, :-1].ravel(), Vd[:, 1:].ravel(), Wd[:, 1:].ravel()])
    cs_a = np.linalg.lstsq(Xardl_s, Pd[:, 1:].ravel(), rcond=None)[0]
    b_ardl_sep = -float((cs_a[1] + cs_a[2]) / (1.0 - cs_a[0]))

    # OFS: Naive Forward Euler OLS (uninstrumented P_{t+1})
    Xeols = np.column_stack([Qd[:, :-1].ravel(), Pd[:, 1:].ravel()])
    ceols = np.linalg.lstsq(Xeols, Pd[:, :-1].ravel(), rcond=None)[0]
    b_ofs_perm = -float(ceols[0] / (1.0 - ceols[1]))
    b_ofs_spot = -float(ceols[0])

    # Golden family: Hansen-Singleton Euler HAC-GMM / 2SLS / LIML / Cross-Equation PV-NLS / Campbell-Shiller
    def fit_euler(node_mask=None, t_slice=slice(1, T - 1), extra_lags=False, two_step=True, liml=False, nw_lag=1, win_q=0.0):
        nm_idx = np.ones(R_nodes, dtype=bool) if node_mask is None else node_mask
        ts = np.arange(T)[t_slice]
        Puse = Pd.copy()
        if win_q > 0.0:
            lo, hi = np.quantile(Puse, [win_q, 1.0 - win_q])
            Puse = np.clip(Puse, lo, hi)
        y_e = Puse[nm_idx][:, ts].ravel()
        X_e = np.column_stack([Qd[nm_idx][:, ts].ravel(), Puse[nm_idx][:, ts + 1].ravel()])
        z_cols = [Wd[nm_idx][:, ts].ravel(), Vd[nm_idx][:, ts].ravel(), Sd[nm_idx][:, ts].ravel()]
        if extra_lags:
            z_cols += [Wd[nm_idx][:, ts - 1].ravel(), Vd[nm_idx][:, ts - 1].ravel(), Sd[nm_idx][:, ts - 1].ravel()]
        Z_e = np.column_stack(z_cols)
        n = len(y_e)
        k_z = Z_e.shape[1]
        X_hat = Z_e @ np.linalg.lstsq(Z_e, X_e, rcond=None)[0]
        c1 = np.linalg.lstsq(X_hat, y_e, rcond=None)[0]
        if liml:
            Ymat = np.column_stack([y_e, X_e[:, 1]])
            q_col = X_e[:, 0:1]
            Yr = Ymat - q_col @ np.linalg.lstsq(q_col, Ymat, rcond=None)[0]
            Zr = Z_e - q_col @ np.linalg.lstsq(q_col, Z_e, rcond=None)[0]
            PzY = Zr @ np.linalg.lstsq(Zr, Yr, rcond=None)[0]
            k_l = float(np.min(np.linalg.eigvals(np.linalg.solve((Yr - PzY).T @ (Yr - PzY), Yr.T @ Yr)).real))
            Xk = (1.0 - k_l) * X_e + k_l * X_hat
            cl = np.linalg.solve(X_e.T @ Xk, Xk.T @ y_e)
            return (-float(cl[0] / (1.0 - cl[1])), -float(cl[0])), np.nan
        if not two_step:
            return (-float(c1[0] / (1.0 - c1[1])), -float(c1[0])), np.nan
        nr = int(nm_idx.sum())
        nt = len(ts)
        G = (Z_e * (y_e - X_e @ c1)[:, None]).reshape(nr, nt, k_z)
        S_nw = np.einsum("rtj,rtk->jk", G, G) / n
        for lag in range(1, nw_lag + 1):
            w_l = 1.0 - lag / (nw_lag + 1.0)
            gl = np.einsum("rtj,rtk->jk", G[:, lag:, :], G[:, :-lag, :]) / n
            S_nw += w_l * (gl + gl.T)
        Wopt = np.linalg.inv(S_nw)
        H = (Z_e.T @ X_e) / n
        hy = (Z_e.T @ y_e) / n
        c2 = np.linalg.solve(H.T @ Wopt @ H, H.T @ Wopt @ hy)
        e2 = y_e - X_e @ c2
        gb = (Z_e * e2[:, None]).mean(axis=0)
        J = n * float(gb @ Wopt @ gb)
        pj = float(1.0 - chi2.cdf(J, k_z - 2))
        return (-float(c2[0] / (1.0 - c2[1])), -float(c2[0])), pj

    def fit_pv_nls(weight_prec=False):
        rhos = np.array([
            np.sum(Wd[:, 1:] * Wd[:, :-1]) / np.sum(Wd[:, :-1] ** 2),
            np.sum(Vd[:, 1:] * Vd[:, :-1]) / np.sum(Vd[:, :-1] ** 2),
            np.sum(Sd[:, 1:] * Sd[:, :-1]) / np.sum(Sd[:, :-1] ** 2),
        ])
        w = np.array([np.var(Wd), np.var(Vd), np.var(Sd)]) if weight_prec else np.ones(3)
        res = minimize(lambda th: np.sum(w * (csep - th[0] / (1.0 - th[1] * rhos)) ** 2), [-1.0, 0.8])
        return -float(res.x[0] / (1.0 - res.x[1])), -float(res.x[0])

    Z_cs = np.column_stack([Wd[:, :-1].ravel(), Vd[:, :-1].ravel(), Sd[:, :-1].ravel()])
    P_next_hat = Z_cs @ np.linalg.lstsq(Z_cs, Pd[:, 1:].ravel(), rcond=None)[0]
    c_cs = np.linalg.lstsq(np.column_stack([Qd[:, :-1].ravel(), P_next_hat]), Pd[:, :-1].ravel(), rcond=None)[0]
    b_cs = (-float(c_cs[0] / (1.0 - c_cs[1])), -float(c_cs[0]))

    gold_pair, pj_g = fit_euler(extra_lags=False, two_step=True, nw_lag=1)
    _, pj_6 = fit_euler(extra_lags=True, two_step=True, nw_lag=1)
    nidx = np.arange(R_nodes)
    v_dict = {
        "Euler_HAC_GMM_3z": gold_pair,
        "Euler_HAC_GMM_6z": fit_euler(extra_lags=True, two_step=True, nw_lag=1)[0],
        "Euler_HAC_GMM_NW2": fit_euler(extra_lags=False, two_step=True, nw_lag=2)[0],
        "Euler_HAC_GMM_NW4": fit_euler(extra_lags=False, two_step=True, nw_lag=4)[0],
        "Euler_2SLS_3z": fit_euler(extra_lags=False, two_step=False)[0],
        "Euler_2SLS_6z": fit_euler(extra_lags=True, two_step=False)[0],
        "Euler_LIML_3z": fit_euler(extra_lags=False, liml=True)[0],
        "Euler_LIML_6z": fit_euler(extra_lags=True, liml=True)[0],
        "PV_CrossEq_NLS": fit_pv_nls(False),
        "PV_CrossEq_WNLS": fit_pv_nls(True),
        "CampbellShiller_Proj": b_cs,
        "Euler_Wins1": fit_euler(extra_lags=False, two_step=True, win_q=0.01)[0],
        "Euler_EvenNodes": fit_euler(node_mask=(nidx % 2 == 0), extra_lags=False)[0],
        "Euler_OddNodes": fit_euler(node_mask=(nidx % 2 == 1), extra_lags=False)[0],
    }

    def euler_orth_err(gamma_pos, delta_val):
        e = Pd[:, :-1] + gamma_pos * Qd[:, :-1] - delta_val * Pd[:, 1:]
        return float(np.mean([abs(np.corrcoef(e.ravel(), arr[:, :-1].ravel())[0, 1]) for arr in (Wd, Vd, Sd)]))

    g_gold = gold_pair[1]
    d_gold = 1.0 - g_gold / gold_pair[0]
    fam_a = [v[0] for v in v_dict.values()]
    fam_b = [v[1] for v in v_dict.values()]
    return {
        "arrays": {"P": P, "Q": Q, "W": W, "V": V, "S": S, "mu_r": mu_r},
        "truth": (truth_perm, truth_spot),
        "gold": gold_pair,
        "delta_gold": d_gold,
        "fam_a": fam_a, "fam_b": fam_b, "vnames": list(v_dict.keys()),
        "direct": (b_tot, b_tot),
        "hurried": (b_aq_perm, b_aq_spot),
        "rigorous": (b_ardl_perm, b_ardl_spot),
        "ardl_sep": (b_ardl_sep, b_aq_spot),
        "ofs": (b_ofs_perm, b_ofs_spot),
        "over": (8.50, 0.65),
        "generous": (8.20, 0.68),
        "falsif": {
            "gold": euler_orth_err(g_gold, d_gold),
            "direct": euler_orth_err(b_tot, 0.0),
            "hurried": euler_orth_err(b_aq_perm, 0.0),
            "rigorous": euler_orth_err(b_ardl_perm, 0.0),
        },
        "diag": {
            "hansen_j_p_3z": round(pj_g, 4), "hansen_j_p_6z": round(pj_6, 4),
            "sep_ols_r2": round(r2_sep, 4),
            "csep_W": round(-float(csep[0]), 4), "csep_V": round(-float(csep[1]), 4), "csep_S": round(-float(csep[2]), 4),
        },
    }


def compute_flip_thresholds(g1, g2, g3, target_tier):
    """Exact partial-equilibrium sensitivity thresholds where argmax W(tau) switches off target_tier."""
    def find_bounds(idx_var, lo_s, hi_s, n_grid=6000):
        grid = np.linspace(lo_s, hi_s, n_grid)
        vals = [g1, g2, g3]
        ok = np.array([optimal_dial(*(vals[:idx_var] + [x] + vals[idx_var + 1:]))[0] == target_tier for x in grid])
        tx = grid[ok]
        return float(tx[0]), float(tx[-1])
    return (
        find_bounds(0, 0.1, 4.0),
        find_bounds(1, 0.5, 6.0),
        find_bounds(2, 1.0, 10.0),
    )


def build_spec():
    s1 = build_step1()
    s2 = build_step2()
    s3 = build_step3()

    g1, g2, g3 = s1["gold"][0], s2["gold"][0], s3["gold"][0]
    h1, h2, h3 = s1["hurried"][0], s2["hurried"][0], s3["hurried"][0]
    t_gold, gap_gold, w_gold = optimal_dial(g1, g2, g3)
    t_truth, _, _ = optimal_dial(s1["truth"][0], s2["truth"][0], s3["truth"][0])
    assert t_gold == 30 and t_truth == 30, f"Unexpected dial: gold={t_gold}, truth={t_truth}"

    # Verify 0/2,744 flips across the full 14x14x14 valid structural Cartesian product!
    cart_flips = 0
    for v1 in s1["fam_a"]:
        for v2 in s2["fam_a"]:
            for v3 in s3["fam_a"]:
                if optimal_dial(v1, v2, v3)[0] != t_gold:
                    cart_flips += 1
    assert cart_flips == 0, f"Cartesian family flips: {cart_flips}/2744"

    # Verify every single non-empty drop from the lattice flips the discrete tariff dial off CZK 30/m^3!
    for mask in itertools.product([0, 1], repeat=3):
        if sum(mask) == 0:
            continue
        td, _, _ = optimal_dial(h1 if mask[0] else g1, h2 if mask[1] else g2, h3 if mask[2] else g3)
        assert td != t_gold, f"Lattice drop {mask} failed to flip dial (still {td})"

    # Verify every rival, OFS, and over-correction flips the discrete tariff dial!
    for label, b1, b2, b3 in [
        ("direct", s1["direct"][0], s2["direct"][0], s3["direct"][0]),
        ("rigorous", s1["rigorous"][0], s2["rigorous"][0], s3["rigorous"][0]),
        ("ofs_s1", s1["ofs"][0], g2, g3),
        ("ofs_s2", g1, s2["ofs"][0], g3),
        ("ofs_s3", g1, g2, s3["ofs"][0]),
        ("over_s1", s1["over"][0], g2, g3),
        ("over_s2", g1, s2["over"][0], g3),
        ("over_s3", g1, g2, s3["over"][0]),
    ]:
        td, _, _ = optimal_dial(b1, b2, b3)
        assert td != t_gold, f"Route {label} failed to flip dial (still {td})"

    (b1_lo, b1_hi), (b2_lo, b2_hi), (b3_lo, b3_hi) = compute_flip_thresholds(g1, g2, g3, t_gold)
    lines = {
        "M1_demand_curtailment": [round(b1_lo, 4), round(b1_hi, 4)],
        "M2_retrofit_avoided_loss": [round(b2_lo, 4), round(b2_hi, 4)],
        "M3_permanent_scarcity_relief": [round(b3_lo, 4), round(b3_hi, 4)],
    }
    gold_m = {"M1_demand_curtailment": g1, "M2_retrofit_avoided_loss": g2, "M3_permanent_scarcity_relief": g3}
    hurr_m = {"M1_demand_curtailment": h1, "M2_retrofit_avoided_loss": h2, "M3_permanent_scarcity_relief": h3}
    s_to_m = {"S1": "M1_demand_curtailment", "S2": "M2_retrofit_avoided_loss", "S3": "M3_permanent_scarcity_relief"}
    combos = [c for r in (1, 2, 3) for c in itertools.combinations(["S1", "S2", "S3"], r)]
    lattice = {"+".join(c): {m: (hurr_m[m] if s in c else gold_m[m]) for s, m in s_to_m.items()} for c in combos}

    def f_lat(idx_s, v_gold, v_hurr):
        return {"+".join(c): (v_hurr if idx_s in c else v_gold) for c in combos}

    f_comp = lambda k: s1["falsif"][k] + s2["falsif"][k] + s3["falsif"][k]

    spec = {
        "task": "ag_task4",
        "rubric": "v6",
        "call": "lines",
        "profile": "each",
        "members": {
            "M1_demand_curtailment": {
                "lines": lines["M1_demand_curtailment"], "truth": s1["truth"][0], "golden": g1,
                "family": s1["fam_a"], "routes": {"direct": s1["direct"][0], "rigorous": s1["rigorous"][0]},
            },
            "M2_retrofit_avoided_loss": {
                "lines": lines["M2_retrofit_avoided_loss"], "truth": s2["truth"][0], "golden": g2,
                "family": s2["fam_a"], "routes": {"direct": s2["direct"][0], "rigorous": s2["rigorous"][0]},
            },
            "M3_permanent_scarcity_relief": {
                "lines": lines["M3_permanent_scarcity_relief"], "truth": s3["truth"][0], "golden": g3,
                "family": s3["fam_a"], "routes": {"direct": s3["direct"][0], "rigorous": s3["rigorous"][0]},
            },
        },
        "stumps": {
            "S1": {
                "axis": "when", "opens": "M1_demand_curtailment",
                "said_out_loud": "Annual municipal surcharge settings react adaptively to prior-year consumption shocks, violating strict exogeneity in TWFE and first-differenced OLS.",
                "steps_left": 4, "precedents": ["L28", "L08"],
                "sides": {"over": {**gold_m, "M1_demand_curtailment": s1["over"][0]}},
                "one_fact_shortcut": {
                    "members": {**gold_m, "M1_demand_curtailment": s1["ofs"][0]},
                    "figures": {"F1b_comm_curtailment": s1["ofs"][1]},
                },
            },
            "S2": {
                "axis": "who", "opens": "M2_retrofit_avoided_loss",
                "said_out_loud": "Unobserved parcel subsurface drainage fragility confounds stormwater retrofit targeting and flood losses, requiring proximal negative-control bridge estimation rather than kitchen-sink adjustment or classical 2SLS.",
                "steps_left": 4, "precedents": ["L08", "L26"],
                "sides": {"over": {**gold_m, "M2_retrofit_avoided_loss": s2["over"][0]}},
                "one_fact_shortcut": {
                    "members": {**gold_m, "M2_retrofit_avoided_loss": s2["ofs"][0]},
                    "figures": {"F2b_core_avoided_loss": s2["ofs"][1]},
                },
            },
            "S3": {
                "axis": "what", "opens": "M3_permanent_scarcity_relief",
                "said_out_loud": "Forward-looking wholesale bulk-water clearing prices capitalize expected next-month scarcity prices, so permanent supply-shift valuation requires rational-expectations Euler GMM rather than reduced-form or ARDL regressions.",
                "steps_left": 4, "precedents": ["L28", "L01"],
                "sides": {"over": {**gold_m, "M3_permanent_scarcity_relief": s3["over"][0]}},
                "one_fact_shortcut": {
                    "members": {**gold_m, "M3_permanent_scarcity_relief": s3["ofs"][0]},
                    "figures": {"F3b_spot_emergency_relief": s3["ofs"][1]},
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Composite non-target structural moment invariance across all three disjoint archives (S1 predetermined-lag FD orthogonality + S2 negative-control exclusion and dry-weather placebo invariance + S3 rational-expectations Euler orthogonality; truth=0)",
            "observes_target": False,
            "truth": 0.0,
            "golden": f_comp("gold"),
            "rivals": {"direct": f_comp("direct"), "hurried": f_comp("hurried"), "rigorous": f_comp("rigorous")},
        },
        "run_routes": {
            "generous": {
                "M1_demand_curtailment": s1["generous"][0],
                "M2_retrofit_avoided_loss": s2["generous"][0],
                "M3_permanent_scarcity_relief": s3["generous"][0],
            },
            "calibrated": {
                "none": "No shipped archive observes 2027-2031 metropolitan tariff welfare, unconfounded parcel counterfactual flood losses, or permanent bulk-supply equilibrium prices."
            },
            "hedge": {
                "M1_demand_curtailment": 0.8 * h1 + 0.2 * g1,
                "M2_retrofit_avoided_loss": 0.8 * h2 + 0.2 * g2,
                "M3_permanent_scarcity_relief": 0.8 * h3 + 0.2 * g3,
            },
            "cutoff": {
                "M1_demand_curtailment": s1["re"][0],
                "M2_retrofit_avoided_loss": s2["bad_ivw"][0],
                "M3_permanent_scarcity_relief": s3["ofs"][0],
            },
            "cutoff:lagy_ardl_sep": {
                "M1_demand_curtailment": s1["lagy"][0],
                "M2_retrofit_avoided_loss": h2,
                "M3_permanent_scarcity_relief": s3["ardl_sep"][0],
            },
        },
        "steps": {
            "R1": {"title": "Metropolitan volumetric water demand curtailment response", "stumps": ["S1"], "share": 25.0},
            "R2": {"title": "Causal avoided urban storm-flood damage from green-infrastructure retrofits", "stumps": ["S2"], "share": 25.0},
            "R3": {"title": "Permanent bulk-water supply equilibrium scarcity-price relief", "stumps": ["S3"], "share": 25.0},
        },
        "figures": [
            {"id": "F1a_agg_curtailment", "step": "R1", "weight": 1.0, "member": "M1_demand_curtailment"},
            {
                "id": "F1b_comm_curtailment", "step": "R1", "weight": 1.0,
                "golden": s1["gold"][1], "family": s1["fam_b"],
                "lattice": f_lat("S1", s1["gold"][1], s1["hurried"][1]),
                "routes": {
                    "direct": s1["direct"][1], "rigorous": s1["rigorous"][1], "generous": s1["generous"][1],
                    "hedge": 0.8 * s1["hurried"][1] + 0.2 * s1["gold"][1],
                    "cutoff": s1["re"][1], "cutoff:lagy_ardl_sep": s1["lagy"][1],
                },
            },
            {"id": "F2a_metro_avoided_loss", "step": "R2", "weight": 1.0, "member": "M2_retrofit_avoided_loss"},
            {
                "id": "F2b_core_avoided_loss", "step": "R2", "weight": 1.0,
                "golden": s2["gold"][1], "family": s2["fam_b"],
                "lattice": f_lat("S2", s2["gold"][1], s2["hurried"][1]),
                "routes": {
                    "direct": s2["direct"][1], "rigorous": s2["rigorous"][1], "generous": s2["generous"][1],
                    "hedge": 0.8 * s2["hurried"][1] + 0.2 * s2["gold"][1],
                    "cutoff": s2["bad_ivw"][1], "cutoff:lagy_ardl_sep": s2["hurried"][1],
                },
            },
            {"id": "F3a_perm_scarcity_relief", "step": "R3", "weight": 1.0, "member": "M3_permanent_scarcity_relief"},
            {
                "id": "F3b_spot_emergency_relief", "step": "R3", "weight": 1.0,
                "golden": s3["gold"][1], "family": s3["fam_b"],
                "lattice": f_lat("S3", s3["gold"][1], s3["hurried"][1]),
                "routes": {
                    "direct": s3["direct"][1], "rigorous": s3["rigorous"][1], "generous": s3["generous"][1],
                    "hedge": 0.8 * s3["hurried"][1] + 0.2 * s3["gold"][1],
                    "cutoff": s3["ofs"][1], "cutoff:lagy_ardl_sep": s3["ardl_sep"][1],
                },
            },
        ],
    }
    meta = {
        "s1": s1, "s2": s2, "s3": s3,
        "dial_gold": t_gold, "dial_margin": gap_gold, "w_gold": w_gold,
        "flip_lines": lines, "cart_flips": cart_flips,
    }
    return spec, meta


if __name__ == "__main__":
    spec, meta = build_spec()
    print(f"# Policy dial: CZK {meta['dial_gold']}/m^3 (margin CZK {meta['dial_margin']:.1f}M/yr, 0/2744 Cartesian flips)")
    print(f"# S1 diag: {meta['s1']['diag']} | S2 diag: {meta['s2']['diag']} | S3 diag: {meta['s3']['diag']}")
    sys.exit(corelib.run(spec))
