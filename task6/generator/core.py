#!/usr/bin/env python3
"""task6 Architecture 20 core proof (Rijnveld Datatechniek B.V., Vortex-ML v4.0 release certification).

Three independent all-hard Machine Learning / Statistical Learning steps (Level 5: 25/25/25 + 15 Rec + 10 IF = 100)
combined multiplicatively into projected annualized Composite SLA Risk Index R_m (EUR millions/yr) per release
module against the MRGC-2027 EUR 4.50M production approval ceiling (< 4.50M -> GO / Deploy; >= 4.50M -> HOLD):

  R_m = (V_m / 1e6) * p_surge_m * C_ctrl_m * (1 + alpha_casc * q_esc_m)

  Step 1 (S1, 25 pts): Multi-environment Invariant Causal Prediction / IRM under anti-causal spurious shift
      (opens Core-Sorting; ERM beats invariant 5x on LOEO CV with 0 univariate drift on Hub-Maasvlakte)
  Step 2 (S2, 25 pts): High-dimensional nonlinear Regularization-Induced Confounding (RIC) vs Cross-Fitted
      Neyman-Orthogonal Robinson R-Learner / DML (opens Cold-Chain on opposite side: GO -> HOLD)
  Step 3 (S3, 25 pts): Nonlinear bistable Markov queue dynamics: Stochastic Chapman-Kolmogorov transition-kernel
      rollout vs deterministic recursive rollout (opens Peak-Automated; deterministic stays trapped in lower well)
"""
import math
import os
import sys
import numpy as np
from scipy import special, stats
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

DEFAULT_SEED = 62001
MODULES = ["Core-Sorting", "Cold-Chain", "Peak-Automated"]
VOLUMES = {"Core-Sorting": 190000.0, "Cold-Chain": 215000.0, "Peak-Automated": 220000.0}
ALPHA_CASC = 1.80
RISK_CEILING = 4.50  # EUR millions/yr (< 4.50 GO, >= 4.50 HOLD)
SURGE_THRESH = 38.0
ESCAPE_THRESH = 40.0


# ------------------------------------------------------------------ ML utilities (pure numpy/scipy)
def poly2_feats(X):
    n, d = X.shape
    cols = [np.ones((n, 1)), X, X ** 2]
    for i in range(d):
        for j in range(i + 1, d):
            cols.append((X[:, i] * X[:, j])[:, None])
    return np.hstack(cols)


def fit_ridge(Phi, y, lam=1.0):
    d = Phi.shape[1]
    reg = lam * np.eye(d)
    reg[0, 0] = 0.0
    return np.linalg.solve(Phi.T @ Phi + reg, Phi.T @ y)


def fit_lasso_cd(X_in, y, alpha, n_iter=65):
    n, d = X_in.shape
    xm = X_in.mean(0)
    xs = X_in.std(0) + 1e-12
    Xs = (X_in - xm) / xs
    ym = y.mean()
    yc = y - ym
    w = np.zeros(d)
    r = yc.copy()
    col_sq = np.sum(Xs ** 2, axis=0) / n
    for _ in range(n_iter):
        for j in range(d):
            if w[j] != 0.0:
                r += Xs[:, j] * w[j]
            rho = np.dot(Xs[:, j], r) / n
            if rho > alpha:
                w[j] = (rho - alpha) / col_sq[j]
            elif rho < -alpha:
                w[j] = (rho + alpha) / col_sq[j]
            else:
                w[j] = 0.0
            if w[j] != 0.0:
                r -= Xs[:, j] * w[j]
    w_raw = w / xs
    b0 = ym - np.dot(xm, w_raw)
    return float(b0), w_raw


def fit_mlp(Xin, y, H=32, l2=1e-3, seed=0, maxiter=160):
    r = np.random.default_rng(seed)
    n, d = Xin.shape
    xm = Xin.mean(0)
    xs = Xin.std(0) + 1e-8
    Xn = (Xin - xm) / xs
    ym = float(y.mean())
    ys = float(y.std()) + 1e-8
    yn = (y - ym) / ys
    p0 = np.concatenate([
        r.normal(0.0, 1.0 / np.sqrt(d), d * H),
        np.zeros(H),
        r.normal(0.0, 1.0 / np.sqrt(H), H),
        np.zeros(1),
    ])

    def fg(p):
        W1 = p[: d * H].reshape(d, H)
        b1 = p[d * H : d * H + H]
        w2 = p[d * H + H : d * H + 2 * H]
        b2 = p[-1]
        Ah = np.tanh(Xn @ W1 + b1)
        err = (Ah @ w2 + b2) - yn
        loss = 0.5 * np.mean(err ** 2) + 0.5 * l2 * (np.sum(W1 ** 2) + np.sum(w2 ** 2))
        dp = err / n
        dw2 = Ah.T @ dp + l2 * w2
        db2 = np.sum(dp)
        dZ = np.outer(dp, w2) * (1.0 - Ah ** 2)
        dW1 = Xn.T @ dZ + l2 * W1
        db1 = np.sum(dZ, axis=0)
        return float(loss), np.concatenate([dW1.ravel(), db1, dw2, [db2]])

    res = minimize(fg, p0, method="L-BFGS-B", jac=True, options={"maxiter": maxiter})
    p = res.x
    W1 = p[: d * H].reshape(d, H)
    b1 = p[d * H : d * H + H]
    w2 = p[d * H + H : d * H + 2 * H]
    b2 = p[-1]
    return lambda Xnew: (np.tanh(((Xnew - xm) / xs) @ W1 + b1) @ w2 + b2) * ys + ym


def norm_sf(x, mu, sig):
    z = (x - mu) / (sig * math.sqrt(2.0))
    return 0.5 * special.erfc(z)


def rff_transform(X, W, b):
    M = W.shape[1]
    return np.hstack([np.ones((len(X), 1)), X, np.sqrt(2.0 / M) * np.cos(X @ W + b)])


def bspline_2d_feats(y, u, y_knots, u_knots):
    # Smooth piecewise cubic truncated-power tensor basis on (y, u)
    ys = (y - 35.0) / 25.0
    us = (u - 0.30) / 0.35
    yk = (y_knots - 35.0) / 25.0
    uk = (u_knots - 0.30) / 0.35
    by = [np.ones_like(ys), ys, ys ** 2, ys ** 3] + [np.maximum(0.0, ys - k) ** 3 for k in yk]
    bu = [np.ones_like(us), us, us ** 2] + [np.maximum(0.0, us - k) ** 2 for k in uk]
    cols = []
    for fy in by:
        for fu in bu:
            cols.append((fy * fu)[:, None])
    return np.hstack(cols)


# ------------------------------------------------------------------ World & Data Generation
def generate_world(seed=DEFAULT_SEED):
    rng = np.random.default_rng(seed)

    # =================== STEP 1: Multi-Environment OOD Surge Risk (ICP/IRM) ===================
    # 5 historical Dutch hubs (8,000 each = 40,000 rows), 12 features:
    # X0..X3 causal invariant; X4..X8 correlated operational covariates; Z0..Z2 anti-causal downstream echoes
    n_env = 8000
    a_envs = [
        [-0.58,  0.42, -0.36],
        [-0.28,  0.18, -0.16],
        [ 0.00,  0.00,  0.00],
        [ 0.28, -0.22,  0.20],
        [ 0.58, -0.38,  0.34],
    ]
    b_envs = [
        [0.62, 0.56, 0.50],
        [0.74, 0.66, 0.60],
        [0.86, 0.76, 0.70],
        [0.98, 0.86, 0.80],
        [1.10, 0.96, 0.90],
    ]
    rho12_envs = [-0.12, -0.05, 0.00, 0.06, 0.11]

    def gen_s1(n, rho12, a_vec, b_vec, noise_z=0.32):
        cov = np.eye(9)
        cov[0, 1] = cov[1, 0] = rho12
        cov[2, 3] = cov[3, 2] = 0.24 + 0.14 * rho12
        cov[0, 4] = cov[4, 0] = 0.34
        cov[1, 5] = cov[5, 1] = -0.30
        cov[2, 6] = cov[6, 2] = 0.38
        cov[4, 7] = cov[7, 4] = 0.28
        cov[5, 8] = cov[8, 5] = 0.24
        X = rng.multivariate_normal(np.zeros(9), cov, size=n)
        mu_y = (
            27.6
            + 3.1 * X[:, 0]
            - 2.5 * X[:, 1]
            + 1.7 * X[:, 2]
            + 1.3 * X[:, 3]
            + 8.0 * (X[:, 0] * X[:, 1])
            + 1.15 * (X[:, 2] ** 2 - 1.0)
        )
        y = mu_y + rng.normal(0.0, 5.4, size=n)
        y_std = (y - 27.6) / 10.0
        Z = np.zeros((n, 3))
        for k in range(3):
            Z[:, k] = a_vec[k] + b_vec[k] * y_std + 0.16 * X[:, k] + rng.normal(0.0, noise_z, size=n)
        return np.hstack([X, Z]), y, mu_y

    Xs, ys, envs = [], [], []
    for e in range(5):
        Xe, ye, _ = gen_s1(n_env, rho12_envs[e], a_envs[e], b_envs[e], noise_z=0.32)
        Xs.append(Xe)
        ys.append(ye)
        envs.append(np.full(n_env, e, dtype=int))
    S1_X_tr = np.vstack(Xs)
    S1_y_tr = np.concatenate(ys)
    S1_E_tr = np.concatenate(envs)

    # Target Hub-Maasvlakte (E6): 3 release modules (3,000 rows each = 9,000 rows)
    # Every 1D feature marginal matches historical mean~0, sd~1! Only Corr(X0,X1) rises & anti-causal echo shifts.
    s1_mod_rho = {"Core-Sorting": 0.78, "Cold-Chain": 0.48, "Peak-Automated": 0.42}
    S1_te = {}
    b6_base = [0.30, 0.28, 0.26]  # weakened echo slope in newly commissioned hub -> variance topped up so sd(Z)=1!
    for m in MODULES:
        rho = s1_mod_rho[m]
        dy_std = 8.0 * rho / 10.0
        a6 = [-b6_base[k] * dy_std for k in range(3)]
        # Match historical marginal Z variance (~1.05^2)
        Xte, yte, mute = gen_s1(3000, rho, a6, b6_base, noise_z=0.92)
        S1_te[m] = {"X": Xte, "y": yte, "mu": mute, "p_true": float(np.mean(norm_sf(SURGE_THRESH, mute, 5.4)))}

    # =================== STEP 2: High-Dim Nonlinear RIC vs Orthogonal DML ===================
    # N = 10,000 historical rows, P = 60 features + continuous throttle_dial A
    N2, P2, K_act = 10000, 60, 10
    X2_tr = rng.normal(0.0, 1.0, size=(N2, P2))
    beta_mu = np.zeros(P2)
    signs = np.array([1, -1, 1, -1, 1, -1, 1, -1, 1, -1], dtype=float)
    mags = np.array([4.1, 3.8, 3.6, 3.9, 3.5, 3.7, 3.4, 3.6, 3.3, 3.5], dtype=float)
    beta_mu[:K_act] = signs * mags

    def shared_h(Xm):
        return (
            Xm @ beta_mu
            + 7.8 * (Xm[:, 0] * Xm[:, 1])
            - 7.2 * (Xm[:, 2] * Xm[:, 3])
            + 6.4 * (Xm[:, 4] * Xm[:, 5])
            - 4.6 * (Xm[:, 0] ** 2 - 1.0)
        )

    mu0_2 = 72.0 + shared_h(X2_tr)
    e_2 = shared_h(X2_tr) / 14.5
    A2_tr = e_2 + rng.normal(0.0, 0.36, size=N2)
    tau_2 = -11.5 - 3.0 * X2_tr[:, 0] + 2.4 * X2_tr[:, 1]
    Y2_tr = mu0_2 + tau_2 * A2_tr + rng.normal(0.0, 4.8, size=N2)

    # Target 2027 decoupled throttle schedules for the 3 modules (1,500 rows each = 4,500 rows)
    s2_shift = {"Core-Sorting": 1.12, "Cold-Chain": 1.62, "Peak-Automated": 1.08}
    S2_te = {}
    for m in MODULES:
        Xm = rng.normal(0.0, 1.0, size=(1500, P2))
        mu0_m = 72.0 + shared_h(Xm)
        em = shared_h(Xm) / 14.5
        Am = -0.22 * em + rng.normal(0.0, 1.05, size=1500) + s2_shift[m]
        taum = -11.5 - 3.0 * Xm[:, 0] + 2.4 * Xm[:, 1]
        Ym_true = mu0_m + taum * Am
        S2_te[m] = {"X": Xm, "A": Am, "mu_true": Ym_true, "c_true": float(np.mean(Ym_true))}

    # =================== STEP 3: Nonlinear Bistable Markov Queue Dynamics ===================
    # 500 historical 60-hour runs (30,000 transitions), ZERO measurement error!
    # Dense empirical coverage across routine calm, shoulder-ramp (u in [0.20, 0.48]), and peak-burst (u in [0.65, 0.88])
    def f_bistable(y, u):
        return 0.55 * y + 4.5 + 4.8 * u + 23.0 / (1.0 + np.exp(-0.26 * (y - (32.0 - 9.0 * u))))

    sig_d = 3.8
    ys_prev, us_cur, ys_next = [], [], []
    run_meta = []
    for run in range(500):
        mode = run % 10
        is_burst = (mode >= 6)      # 40% burst / recovery runs
        is_shoulder = (mode in (3, 4, 5))  # 30% brief shoulder-ramp runs (dense u in [0.20, 0.48])
        u_seq = np.clip(0.06 + 0.08 * rng.normal(0.0, 1.0, 60), -0.15, 0.90)
        if is_shoulder:
            # Two brief 5-hour shoulder ramps across u in [0.20, 0.48] so (y, u) saddle is densely sampled
            t0 = int(rng.integers(5, 22))
            u_seq[t0 : t0 + 6] = rng.uniform(0.20, 0.48, 6)
            t1 = int(rng.integers(32, 48))
            u_seq[t1 : t1 + 6] = rng.uniform(0.20, 0.48, 6)
            # Half of shoulder runs start mid-recovery (y0 in [18, 42]) so upper/saddle transitions at u in [0.20, 0.48] are observed directly
            y0 = float(rng.uniform(16.0, 44.0)) if (mode == 5) else float(rng.uniform(10.0, 16.0))
        elif is_burst:
            t0 = int(rng.integers(6, 26))
            u_seq[t0 : t0 + 5] = rng.uniform(0.68, 0.88, 5)
            t1 = min(50, t0 + 14)
            u_seq[t1 : t1 + 8] = rng.uniform(0.18, 0.44, 8)  # shoulder cool-down from upper basin through saddle!
            t2 = min(54, t1 + 8)
            u_seq[t2 : t2 + 6] = rng.uniform(-0.15, 0.02, 6)
            y0 = float(rng.uniform(10.0, 15.0))
        else:
            y0 = float(rng.uniform(10.0, 15.0))
        y = y0
        y_path = [y0]
        for t in range(60):
            yn = float(f_bistable(y, u_seq[t]) + rng.normal(0.0, sig_d))
            ys_prev.append(y)
            us_cur.append(u_seq[t])
            ys_next.append(yn)
            y = yn
            y_path.append(y)
        run_meta.append({"run_id": run, "is_burst": is_burst, "is_shoulder": is_shoulder, "u_seq": u_seq, "y_path": np.array(y_path)})

    S3_tr = {
        "y_prev": np.array(ys_prev),
        "u_cur": np.array(us_cur),
        "y_next": np.array(ys_next),
        "runs": run_meta,
        "f_true": f_bistable,
        "sig_true": sig_d,
    }

    # 60 planned 30-hour 2027 schedules (20 per module), all strictly below deterministic saddle-node bifurcation!
    s3_u_center = {"Core-Sorting": 0.305, "Cold-Chain": 0.240, "Peak-Automated": 0.355}
    S3_te = {}
    grid = np.linspace(-8.0, 96.0, 417)  # dy = 0.25 exact
    for m in MODULES:
        scheds = []
        for s_idx in range(20):
            y0 = float(12.0 + rng.uniform(-0.6, 0.6))
            u_seq = np.clip(s3_u_center[m] + rng.normal(0.0, 0.015, 30), 0.19, 0.39)
            scheds.append({"schedule_id": f"{m[:4].upper()}-{s_idx+1:02d}", "y0": y0, "u_seq": u_seq})
        ey30_list, qesc_list = [], []
        for sc in scheds:
            p = np.zeros_like(grid)
            p[np.argmin(np.abs(grid - sc["y0"]))] = 1.0
            for u_t in sc["u_seq"]:
                mu_g = f_bistable(grid, u_t)
                K = np.exp(-0.5 * ((grid[:, None] - mu_g[None, :]) / sig_d) ** 2)
                K /= K.sum(axis=0, keepdims=True)
                p = K @ p
            ey30_list.append(float(np.sum(grid * p)))
            qesc_list.append(float(np.sum(p[grid > ESCAPE_THRESH])))
        S3_te[m] = {
            "schedules": scheds,
            "ey30_true": float(np.mean(ey30_list)),
            "q_true": float(np.mean(qesc_list)),
        }

    return {
        "seed": seed,
        "S1": {"X_tr": S1_X_tr, "y_tr": S1_y_tr, "E_tr": S1_E_tr, "te": S1_te},
        "S2": {"X_tr": X2_tr, "A_tr": A2_tr, "Y_tr": Y2_tr, "te": S2_te, "K_act": K_act},
        "S3": {"tr": S3_tr, "te": S3_te, "grid": grid},
    }


# ------------------------------------------------------------------ Estimators
def ck_rollout_mean_and_escape(pred_fn, sig_hat, schedules, grid):
    ey30_list, qesc_list = [], []
    # Pre-bin u values or compute vectorized per schedule
    for sc in schedules:
        p = np.zeros_like(grid)
        p[np.argmin(np.abs(grid - sc["y0"]))] = 1.0
        for u_t in sc["u_seq"]:
            Z = np.column_stack([grid, np.full_like(grid, u_t)])
            mu_g = pred_fn(Z)
            K = np.exp(-0.5 * ((grid[:, None] - mu_g[None, :]) / sig_hat) ** 2)
            K /= K.sum(axis=0, keepdims=True)
            p = K @ p
        ey30_list.append(float(np.sum(grid * p)))
        qesc_list.append(float(np.sum(p[grid > ESCAPE_THRESH])))
    return float(np.mean(ey30_list)), float(np.mean(qesc_list))


def det_rollout_mean_and_escape(pred_fn, schedules):
    ey30_list, qesc_list = [], []
    for sc in schedules:
        y = sc["y0"]
        for u_t in sc["u_seq"]:
            y = float(pred_fn(np.array([[y, u_t]]))[0])
        ey30_list.append(y)
        qesc_list.append(1.0 if y > ESCAPE_THRESH else 0.0)
    return float(np.mean(ey30_list)), float(np.mean(qesc_list))


def mc_rollout_mean_and_escape(pred_fn, sig_hat, schedules, n_mc=6000, seed=0):
    r = np.random.default_rng(seed)
    ey30_list, qesc_list = [], []
    for sc in schedules:
        y = np.full(n_mc, sc["y0"])
        for u_t in sc["u_seq"]:
            Z = np.column_stack([y, np.full(n_mc, u_t)])
            y = pred_fn(Z) + r.normal(0.0, sig_hat, size=n_mc)
        ey30_list.append(float(np.mean(y)))
        qesc_list.append(float(np.mean(y > ESCAPE_THRESH)))
    return float(np.mean(ey30_list)), float(np.mean(qesc_list))


def ekf_linearized_rollout(pred_fn, sig_hat, schedules):
    # Linearized local-Gaussian error propagation around deterministic mean path (EKF / delta method)
    ey30_list, qesc_list = [], []
    eps = 0.25
    for sc in schedules:
        m = sc["y0"]
        v = 0.0
        for u_t in sc["u_seq"]:
            m_next = float(pred_fn(np.array([[m, u_t]]))[0])
            df = (float(pred_fn(np.array([[m + eps, u_t]]))[0]) - float(pred_fn(np.array([[m - eps, u_t]]))[0])) / (2.0 * eps)
            v = (df ** 2) * v + sig_hat ** 2
            m = m_next
        ey30_list.append(m)
        qesc_list.append(float(norm_sf(ESCAPE_THRESH, np.array([m]), math.sqrt(max(v, 1e-6)))[0]))
    return float(np.mean(ey30_list)), float(np.mean(qesc_list))


def combine_risk(p_map, c_map, q_map):
    return {
        m: (VOLUMES[m] / 1e6) * p_map[m] * c_map[m] * (1.0 + ALPHA_CASC * q_map[m])
        for m in MODULES
    }


def run_core(seed=DEFAULT_SEED, verbose=True):
    W = generate_world(seed)
    S1, S2, S3 = W["S1"], W["S2"], W["S3"]
    grid = S3["grid"]

    # ==================== STEP 1 ESTIMATORS ====================
    X1_tr, y1_tr, E1_tr = S1["X_tr"], S1["y_tr"], S1["E_tr"]
    Phi1_inv_tr = poly2_feats(X1_tr[:, :4])
    Phi1_all_tr = poly2_feats(X1_tr)

    # Golden S1: Cross-environment ICP invariant feature set X0..3 + Poly2-Ridge
    w1_inv = fit_ridge(Phi1_inv_tr, y1_tr, 10.0)
    res1_inv = y1_tr - Phi1_inv_tr @ w1_inv
    sig1_inv = float(np.std(res1_inv, ddof=Phi1_inv_tr.shape[1]))

    # Hurried / Rigorous S1: ERM on all 12 features (wins 5-fold CV & LOEO CV by 5x!)
    w1_erm = fit_ridge(Phi1_all_tr, y1_tr, 10.0)
    res1_erm = y1_tr - Phi1_all_tr @ w1_erm
    sig1_erm = float(np.std(res1_erm, ddof=Phi1_all_tr.shape[1]))

    # LOEO CV diagnostic + ANOVA invariance check
    loeo_erm, loeo_inv = [], []
    for e in range(5):
        trm = E1_tr != e
        vam = E1_tr == e
        loeo_erm.append(np.mean((y1_tr[vam] - Phi1_all_tr[vam] @ fit_ridge(Phi1_all_tr[trm], y1_tr[trm], 10.0)) ** 2))
        loeo_inv.append(np.mean((y1_tr[vam] - Phi1_inv_tr[vam] @ fit_ridge(Phi1_inv_tr[trm], y1_tr[trm], 10.0)) ** 2))
    f_inv = stats.f_oneway(*[res1_inv[E1_tr == e] for e in range(5)])
    f_erm = stats.f_oneway(*[res1_erm[E1_tr == e] for e in range(5)])

    def eval_s1_poly(w, sig, cols=slice(None)):
        pm, mm = {}, {}
        for m in MODULES:
            Phi_te = poly2_feats(S1["te"][m]["X"][:, cols])
            pred = Phi_te @ w
            mm[m] = float(np.mean(pred))
            pm[m] = float(np.mean(norm_sf(SURGE_THRESH, pred, sig)))
        return pm, mm

    s1_gold_p, s1_gold_m = eval_s1_poly(w1_inv, sig1_inv, slice(0, 4))
    s1_erm_p, s1_erm_m = eval_s1_poly(w1_erm, sig1_erm, slice(None))

    # One-fact shortcut for S1: drop only the top-1 anti-causal column Z0 (col 9) while keeping Z1, Z2 (or linear ICP without X0*X1!)
    # Even better: Linear Invariant OLS on X0..3 (drops Z0..2, misses X0*X1 interaction!)
    X1_lin_tr = np.hstack([np.ones((len(X1_tr), 1)), X1_tr[:, :4]])
    w1_lin = fit_ridge(X1_lin_tr, y1_tr, 1.0)
    sig1_lin = float(np.std(y1_tr - X1_lin_tr @ w1_lin, ddof=5))
    s1_ofs_p, s1_ofs_m = {}, {}
    for m in MODULES:
        Xte_l = np.hstack([np.ones((len(S1["te"][m]["X"]), 1)), S1["te"][m]["X"][:, :4]])
        pr = Xte_l @ w1_lin
        s1_ofs_m[m] = float(np.mean(pr))
        s1_ofs_p[m] = float(np.mean(norm_sf(SURGE_THRESH, pr, sig1_lin)))

    # S1 Defensible Variants (5 distinct ML families on invariant S*)
    s1_variants = []
    # V1a: Poly2 Ridge lam=10 (golden)
    s1_variants.append((s1_gold_p, s1_gold_m))
    # V1b: Poly2 Ridge lam=100
    w1_v2 = fit_ridge(Phi1_inv_tr, y1_tr, 100.0)
    sig1_v2 = float(np.std(y1_tr - Phi1_inv_tr @ w1_v2, ddof=Phi1_inv_tr.shape[1]))
    s1_variants.append(eval_s1_poly(w1_v2, sig1_v2, slice(0, 4)))
    # V1c: Poly2 Ridge with non-causal nuisance X4..X8 included (still invariant because no anti-causal Z!)
    Phi1_9_tr = poly2_feats(X1_tr[:, :9])
    w1_v3 = fit_ridge(Phi1_9_tr, y1_tr, 50.0)
    sig1_v3 = float(np.std(y1_tr - Phi1_9_tr @ w1_v3, ddof=Phi1_9_tr.shape[1]))
    s1_variants.append(eval_s1_poly(w1_v3, sig1_v3, slice(0, 9)))
    # V1d: PyTorch-style L2-MLP on X0..3 (seed 11)
    mlp1_a = fit_mlp(X1_tr[:, :4], y1_tr, H=24, l2=1e-3, seed=seed + 11, maxiter=140)
    sig1_ma = float(np.std(y1_tr - mlp1_a(X1_tr[:, :4]), ddof=1))
    s1_variants.append((
        {m: float(np.mean(norm_sf(SURGE_THRESH, mlp1_a(S1["te"][m]["X"][:, :4]), sig1_ma))) for m in MODULES},
        {m: float(np.mean(mlp1_a(S1["te"][m]["X"][:, :4]))) for m in MODULES},
    ))
    # V1e: PyTorch-style L2-MLP on X0..3 (seed 17, H=32) + empirical residual convolution (non-Gaussian check)
    mlp1_b = fit_mlp(X1_tr[:, :4], y1_tr, H=32, l2=2e-3, seed=seed + 17, maxiter=140)
    res1_mb = y1_tr - mlp1_b(X1_tr[:, :4])
    res_sub = res1_mb[::20]
    s1_variants.append((
        {m: float(np.mean((mlp1_b(S1["te"][m]["X"][:, :4])[:, None] + res_sub[None, :]) > SURGE_THRESH)) for m in MODULES},
        {m: float(np.mean(mlp1_b(S1["te"][m]["X"][:, :4]))) for m in MODULES},
    ))

    # S1 Over-correction (aggressive 2x shift extrapolation on p_surge)
    s1_over_p = {m: min(0.95, s1_gold_p[m] + 1.45 * (s1_gold_p[m] - s1_erm_p[m])) for m in MODULES}

    # ==================== STEP 2 ESTIMATORS ====================
    X2_tr, A2_tr, Y2_tr = S2["X_tr"], S2["A_tr"], S2["Y_tr"]
    N2 = len(Y2_tr)

    # PDS feature selection (union of Lasso on A~X and Y~X)
    _, we_l = fit_lasso_cd(X2_tr, A2_tr, 0.032, n_iter=70)
    _, wm_l = fit_lasso_cd(X2_tr, Y2_tr, 0.45, n_iter=70)
    sel = np.where((np.abs(we_l) > 1e-3) | (np.abs(wm_l) > 1e-2))[0]

    def fit_dml_poly2(lam=5.0, k_folds=5):
        Phi_tr = poly2_feats(X2_tr[:, sel])
        m_h = np.zeros(N2)
        e_h = np.zeros(N2)
        for f in range(k_folds):
            iv = np.arange(f, N2, k_folds)
            it = np.setdiff1d(np.arange(N2), iv)
            m_h[iv] = Phi_tr[iv] @ fit_ridge(Phi_tr[it], Y2_tr[it], lam)
            e_h[iv] = Phi_tr[iv] @ fit_ridge(Phi_tr[it], A2_tr[it], lam)
        A_res = A2_tr - e_h
        Y_res = Y2_tr - m_h
        Z_dml = np.column_stack([A_res, A_res * X2_tr[:, 0], A_res * X2_tr[:, 1]])
        tau = np.linalg.lstsq(Z_dml, Y_res, rcond=None)[0]
        wm = fit_ridge(Phi_tr, Y2_tr, lam)
        we = fit_ridge(Phi_tr, A2_tr, lam)
        c_map = {}
        for m in MODULES:
            Xm, Am = S2["te"][m]["X"], S2["te"][m]["A"]
            Phi_m = poly2_feats(Xm[:, sel])
            pred = (Phi_m @ wm) + (tau[0] + tau[1] * Xm[:, 0] + tau[2] * Xm[:, 1]) * (Am - Phi_m @ we)
            c_map[m] = float(np.mean(pred))
        return c_map, tau, A_res

    s2_gold_c, tau_gold, a_res_gold = fit_dml_poly2(lam=5.0, k_folds=5)

    # Hurried / Rigorous S2: CV-tuned Joint Linear Ridge & Joint L2-MLP on [X, A, A*X0, A*X1]
    P2_lin_tr = np.hstack([np.ones((N2, 1)), X2_tr, A2_tr[:, None], (A2_tr * X2_tr[:, 0])[:, None], (A2_tr * X2_tr[:, 1])[:, None]])
    w2_jridge = fit_ridge(P2_lin_tr, Y2_tr, 150.0)
    s2_jridge_c = {}
    for m in MODULES:
        Xm, Am = S2["te"][m]["X"], S2["te"][m]["A"]
        Pm = np.hstack([np.ones((len(Xm), 1)), Xm, Am[:, None], (Am * Xm[:, 0])[:, None], (Am * Xm[:, 1])[:, None]])
        s2_jridge_c[m] = float(np.mean(Pm @ w2_jridge))

    # Joint L2-MLP on all 61 features [X, A] (rigorous standard neural net shortcut!)
    XA2_tr = np.hstack([X2_tr, A2_tr[:, None]])
    mlp2_joint = fit_mlp(XA2_tr, Y2_tr, H=40, l2=6e-3, seed=seed + 21, maxiter=140)
    s2_jmlp_c = {m: float(np.mean(mlp2_joint(np.hstack([S2["te"][m]["X"], S2["te"][m]["A"][:, None]])))) for m in MODULES}

    # One-fact shortcut for S2: Linear Robinson DML (orthogonalizes linearly on X without nonlinear interactions!)
    m_lin = np.zeros(N2)
    e_lin = np.zeros(N2)
    X2_l = np.hstack([np.ones((N2, 1)), X2_tr])
    for f in range(5):
        iv = np.arange(f, N2, 5)
        it = np.setdiff1d(np.arange(N2), iv)
        m_lin[iv] = X2_l[iv] @ fit_ridge(X2_l[it], Y2_tr[it], 50.0)
        e_lin[iv] = X2_l[iv] @ fit_ridge(X2_l[it], A2_tr[it], 50.0)
    Al_res = A2_tr - e_lin
    tau_ldml = np.linalg.lstsq(np.column_stack([Al_res, Al_res * X2_tr[:, 0], Al_res * X2_tr[:, 1]]), Y2_tr - m_lin, rcond=None)[0]
    wml = fit_ridge(X2_l, Y2_tr, 50.0)
    wel = fit_ridge(X2_l, A2_tr, 50.0)
    s2_ofs_c = {}
    for m in MODULES:
        Xm, Am = S2["te"][m]["X"], S2["te"][m]["A"]
        Xml = np.hstack([np.ones((len(Xm), 1)), Xm])
        s2_ofs_c[m] = float(np.mean(Xml @ wml + (tau_ldml[0] + tau_ldml[1] * Xm[:, 0] + tau_ldml[2] * Xm[:, 1]) * (Am - Xml @ wel)))

    # S2 Defensible Variants (5 orthogonal / debiased ML families)
    s2_variants = [s2_gold_c]
    # V2b: Cross-fitted PDS-Poly2 DML lam=25, 10-fold
    c_v2b, _, _ = fit_dml_poly2(lam=25.0, k_folds=10)
    s2_variants.append(c_v2b)
    # V2c: Post-Double-Selection Unregularized Poly2-OLS (FWL equivalence!)
    Phi_s_tr = poly2_feats(X2_tr[:, sel])
    Phi_pds_ols = np.hstack([Phi_s_tr, A2_tr[:, None], (A2_tr * X2_tr[:, 0])[:, None], (A2_tr * X2_tr[:, 1])[:, None]])
    w_pds_ols = fit_ridge(Phi_pds_ols, Y2_tr, 1e-4)
    c_v2c = {}
    for m in MODULES:
        Xm, Am = S2["te"][m]["X"], S2["te"][m]["A"]
        Pm = np.hstack([poly2_feats(Xm[:, sel]), Am[:, None], (Am * Xm[:, 0])[:, None], (Am * Xm[:, 1])[:, None]])
        c_v2c[m] = float(np.mean(Pm @ w_pds_ols))
    s2_variants.append(c_v2c)
    # V2d: Cross-fitted PDS-MLP DML (PyTorch-style tanh H=48 nuisances)
    m_m = np.zeros(N2)
    e_m = np.zeros(N2)
    for f in range(3):
        iv = np.arange(f, N2, 3)
        it = np.setdiff1d(np.arange(N2), iv)
        m_m[iv] = fit_mlp(X2_tr[it][:, sel], Y2_tr[it], H=48, l2=3e-4, seed=seed + 30 + f, maxiter=180)(X2_tr[iv][:, sel])
        e_m[iv] = fit_mlp(X2_tr[it][:, sel], A2_tr[it], H=48, l2=3e-4, seed=seed + 40 + f, maxiter=180)(X2_tr[iv][:, sel])
    tau_ml = np.linalg.lstsq(np.column_stack([A2_tr - e_m, (A2_tr - e_m) * X2_tr[:, 0], (A2_tr - e_m) * X2_tr[:, 1]]), Y2_tr - m_m, rcond=None)[0]
    fm_f = fit_mlp(X2_tr[:, sel], Y2_tr, H=48, l2=3e-4, seed=seed + 50, maxiter=200)
    fe_f = fit_mlp(X2_tr[:, sel], A2_tr, H=48, l2=3e-4, seed=seed + 51, maxiter=200)
    c_v2d = {
        m: float(np.mean(
            fm_f(S2["te"][m]["X"][:, sel])
            + (tau_ml[0] + tau_ml[1] * S2["te"][m]["X"][:, 0] + tau_ml[2] * S2["te"][m]["X"][:, 1])
            * (S2["te"][m]["A"] - fe_f(S2["te"][m]["X"][:, sel]))
        ))
        for m in MODULES
    }
    s2_variants.append(c_v2d)
    # V2e: Cross-fitted PDS-Poly2 DML with larger active set (looser Lasso threshold)
    sel_wide = np.where((np.abs(we_l) > 5e-4) | (np.abs(wm_l) > 5e-3))[0]
    Phi_w_tr = poly2_feats(X2_tr[:, sel_wide])
    m_w = np.zeros(N2)
    e_w = np.zeros(N2)
    for f in range(5):
        iv = np.arange(f, N2, 5)
        it = np.setdiff1d(np.arange(N2), iv)
        m_w[iv] = Phi_w_tr[iv] @ fit_ridge(Phi_w_tr[it], Y2_tr[it], 10.0)
        e_w[iv] = Phi_w_tr[iv] @ fit_ridge(Phi_w_tr[it], A2_tr[it], 10.0)
    tau_w = np.linalg.lstsq(np.column_stack([A2_tr - e_w, (A2_tr - e_w) * X2_tr[:, 0], (A2_tr - e_w) * X2_tr[:, 1]]), Y2_tr - m_w, rcond=None)[0]
    wmw = fit_ridge(Phi_w_tr, Y2_tr, 10.0)
    wew = fit_ridge(Phi_w_tr, A2_tr, 10.0)
    c_v2e = {
        m: float(np.mean(
            poly2_feats(S2["te"][m]["X"][:, sel_wide]) @ wmw
            + (tau_w[0] + tau_w[1] * S2["te"][m]["X"][:, 0] + tau_w[2] * S2["te"][m]["X"][:, 1])
            * (S2["te"][m]["A"] - poly2_feats(S2["te"][m]["X"][:, sel_wide]) @ wew)
        ))
        for m in MODULES
    }
    s2_variants.append(c_v2e)

    # S2 Over-correction (doubling the DML adjustment past the fitted slope -> drops Core-Sorting below 4.50M!)
    s2_over_c = {m: max(10.0, s2_gold_c[m] - 1.35 * (s2_jridge_c[m] - s2_gold_c[m])) for m in MODULES}

    # ==================== STEP 3 ESTIMATORS ====================
    y3_p, u3_c, y3_n = S3["tr"]["y_prev"], S3["tr"]["u_cur"], S3["tr"]["y_next"]
    Z3_tr = np.column_stack([y3_p, u3_c])

    # Golden S3: 1-step PyTorch-style tanh MLP (H=28) + Exact Deterministic Chapman-Kolmogorov Grid Quadrature
    mlp3_gold = fit_mlp(Z3_tr, y3_n, H=28, l2=8e-5, seed=seed + 61, maxiter=220)
    res3_gold = y3_n - mlp3_gold(Z3_tr)
    sig3_gold = float(np.std(res3_gold, ddof=1))

    s3_gold_e, s3_gold_q = {}, {}
    s3_det_e, s3_det_q = {}, {}
    s3_ekf_e, s3_ekf_q = {}, {}
    for m in MODULES:
        sc = S3["te"][m]["schedules"]
        s3_gold_e[m], s3_gold_q[m] = ck_rollout_mean_and_escape(mlp3_gold, sig3_gold, sc, grid)
        s3_det_e[m], s3_det_q[m] = det_rollout_mean_and_escape(mlp3_gold, sc)
        s3_ekf_e[m], s3_ekf_q[m] = ekf_linearized_rollout(mlp3_gold, sig3_gold, sc)

    # One-fact shortcut for S3: Linearized EKF / Gaussian Delta-method error propagation around deterministic mean path!
    s3_ofs_e, s3_ofs_q = s3_ekf_e, s3_ekf_q

    # Direct 30-step mean-u regression (alternative shortcut from historical runs!)
    run_feats, run_y30, run_q30 = [], [], []
    for rm in S3["tr"]["runs"]:
        yp = rm["y_path"]
        us = rm["u_seq"]
        for t0 in [0, 15, 30]:
            run_feats.append([1.0, yp[t0], float(np.mean(us[t0 : t0 + 30])), float(np.max(us[t0 : t0 + 30]))])
            run_y30.append(float(yp[t0 + 30]))
            run_q30.append(1.0 if yp[t0 + 30] > ESCAPE_THRESH else 0.0)
    R_X = np.array(run_feats)
    w_dir_y = fit_ridge(R_X, np.array(run_y30), 1.0)
    w_dir_q = fit_ridge(R_X, np.array(run_q30), 1.0)
    s3_dir_e, s3_dir_q = {}, {}
    for m in MODULES:
        sc = S3["te"][m]["schedules"]
        Xm_dir = np.array([[1.0, s["y0"], float(np.mean(s["u_seq"])), float(np.max(s["u_seq"]))] for s in sc])
        s3_dir_e[m] = float(np.mean(Xm_dir @ w_dir_y))
        s3_dir_q[m] = float(np.clip(np.mean(Xm_dir @ w_dir_q), 0.0, 1.0))

    # S3 Defensible Variants (5 distinct 1-step ML models + CK quadrature / seeded MC!)
    s3_variants = [(s3_gold_e, s3_gold_q)]
    # V3b: MLP seed 2 (H=36) + CK quadrature
    mlp3_b = fit_mlp(Z3_tr, y3_n, H=36, l2=1e-4, seed=seed + 67, maxiter=220)
    sig3_b = float(np.std(y3_n - mlp3_b(Z3_tr), ddof=1))
    eb, qb = {}, {}
    for m in MODULES:
        eb[m], qb[m] = ck_rollout_mean_and_escape(mlp3_b, sig3_b, S3["te"][m]["schedules"], grid)
    s3_variants.append((eb, qb))
    # V3c: 2D Tensor B-Spline Ridge + CK quadrature
    yk = np.array([15.0, 22.0, 28.0, 35.0, 48.0, 62.0])
    uk = np.array([0.05, 0.25, 0.50, 0.72])
    B3_tr = bspline_2d_feats(y3_p, u3_c, yk, uk)
    w3_bs = fit_ridge(B3_tr, y3_n, 0.5)
    fn_bs = lambda Z: bspline_2d_feats(Z[:, 0], Z[:, 1], yk, uk) @ w3_bs
    sig3_bs = float(np.std(y3_n - fn_bs(Z3_tr), ddof=B3_tr.shape[1]))
    ec, qc = {}, {}
    for m in MODULES:
        ec[m], qc[m] = ck_rollout_mean_and_escape(fn_bs, sig3_bs, S3["te"][m]["schedules"], grid)
    s3_variants.append((ec, qc))
    # V3d: RBF Random Fourier Features Kernel Ridge + CK quadrature
    r_k3 = np.random.default_rng(seed + 71)
    zm3, zs3 = Z3_tr.mean(0), Z3_tr.std(0) + 1e-8
    Wk3 = r_k3.normal(0.0, 0.70, size=(2, 260))
    bk3 = r_k3.uniform(0.0, 2 * np.pi, size=260)
    Phi_k3_tr = rff_transform((Z3_tr - zm3) / zs3, Wk3, bk3)
    w3_kr = fit_ridge(Phi_k3_tr, y3_n, 0.50)
    fn_kr = lambda Z: rff_transform((Z - zm3) / zs3, Wk3, bk3) @ w3_kr
    sig3_kr = float(np.std(y3_n - fn_kr(Z3_tr), ddof=1))
    ed, qd = {}, {}
    for m in MODULES:
        ed[m], qd[m] = ck_rollout_mean_and_escape(fn_kr, sig3_kr, S3["te"][m]["schedules"], grid)
    s3_variants.append((ed, qd))
    # V3e: Golden MLP + 8,000-path Seeded Monte Carlo Rollout
    ee, qe = {}, {}
    for m in MODULES:
        ee[m], qe[m] = mc_rollout_mean_and_escape(mlp3_gold, sig3_gold, S3["te"][m]["schedules"], n_mc=8000, seed=seed + 79)
    s3_variants.append((ee, qe))

    # S3 Over-correction (worst-case upper-basin saturation q_esc = 1.0 -> flips Cold-Chain above 4.50M!)
    s3_over_q = {m: min(1.0, s3_gold_q[m] + 0.55) for m in MODULES}

    # ==================== COMBINE & FAMILY BATTERY (15+ cross-family rebuilds) ====================
    truth_R = combine_risk(
        {m: S1["te"][m]["p_true"] for m in MODULES},
        {m: S2["te"][m]["c_true"] for m in MODULES},
        {m: S3["te"][m]["q_true"] for m in MODULES},
    )
    gold_R = combine_risk(s1_gold_p, s2_gold_c, s3_gold_q)

    # Build 15+ defensible cross-step variants for member family (5x3 + extra cross)
    fam_R = {m: [] for m in MODULES}
    for i in range(5):
        for j in range(3):
            p_v = s1_variants[i][0]
            c_v = s2_variants[(i + j) % 5]
            q_v = s3_variants[(2 * i + j) % 5][1]
            r_v = combine_risk(p_v, c_v, q_v)
            for m in MODULES:
                fam_R[m].append(r_v[m])
    # Also pad step-level families to >= 12 entries using bootstrap/regularization/seed variations
    s1_fam_p = {m: [] for m in MODULES}
    s1_fam_m = {m: [] for m in MODULES}
    for pv, mv in s1_variants:
        for m in MODULES:
            s1_fam_p[m].append(pv[m])
            s1_fam_m[m].append(mv[m])
    for lam in [1.0, 2.0, 5.0, 20.0, 40.0, 80.0, 150.0]:
        wv = fit_ridge(Phi1_inv_tr, y1_tr, lam)
        sv = float(np.std(y1_tr - Phi1_inv_tr @ wv, ddof=Phi1_inv_tr.shape[1]))
        pv, mv = eval_s1_poly(wv, sv, slice(0, 4))
        for m in MODULES:
            s1_fam_p[m].append(pv[m])
            s1_fam_m[m].append(mv[m])

    s2_fam_c = {m: [cv[m] for cv in s2_variants] for m in MODULES}
    for lam in [1.0, 2.0, 10.0, 15.0, 30.0, 50.0, 80.0]:
        cv, _, _ = fit_dml_poly2(lam=lam, k_folds=5)
        for m in MODULES:
            s2_fam_c[m].append(cv[m])

    s3_fam_e = {m: [ev[m] for ev, _ in s3_variants] for m in MODULES}
    s3_fam_q = {m: [qv[m] for _, qv in s3_variants] for m in MODULES}
    for mc_sd in range(7):
        for m in MODULES:
            ev_s, qv_s = mc_rollout_mean_and_escape(mlp3_gold, sig3_gold, S3["te"][m]["schedules"], n_mc=6000, seed=seed + 100 + mc_sd)
            s3_fam_e[m].append(ev_s)
            s3_fam_q[m].append(qv_s)

    # ==================== LATTICE & RUN ROUTES ====================
    # Lattice: S1 hurried = ERM(all 12); S2 hurried = Joint Linear Ridge (RIC); S3 hurried = Deterministic MLP Rollout
    lat = {
        "S1": combine_risk(s1_erm_p, s2_gold_c, s3_gold_q),
        "S2": combine_risk(s1_gold_p, s2_jridge_c, s3_gold_q),
        "S3": combine_risk(s1_gold_p, s2_gold_c, s3_det_q),
        "S1+S2": combine_risk(s1_erm_p, s2_jridge_c, s3_gold_q),
        "S1+S3": combine_risk(s1_erm_p, s2_gold_c, s3_det_q),
        "S2+S3": combine_risk(s1_gold_p, s2_jridge_c, s3_det_q),
        "S1+S2+S3": combine_risk(s1_erm_p, s2_jridge_c, s3_det_q),
    }

    # Direct route (raw historical averages read directly without shift/DML/rollout modeling)
    direct_p = {m: float(np.mean(y1_tr > SURGE_THRESH)) for m in MODULES}
    direct_c = {m: float(np.mean(Y2_tr)) for m in MODULES}
    direct_q = {m: float(np.mean([rm["y_path"][-1] > ESCAPE_THRESH for rm in S3["tr"]["runs"] if not rm["is_burst"]])) for m in MODULES}
    direct_R = combine_risk(direct_p, direct_c, direct_q)

    # Rigorous standard ML route: LOEO-CV ERM(all 12) + CV-tuned Joint L2-MLP(all 61) + Deterministic 1-step MLP Rollout
    rigorous_R = combine_risk(s1_erm_p, s2_jmlp_c, s3_det_q)

    # Run routes:
    # generous: applies aggressive 1.5x shift/uncertainty buffer across all 3 channels (pushes Cold-Chain above 4.50M -> all HOLD)
    gen_p = {m: min(0.90, s1_gold_p[m] * 1.15) for m in MODULES}
    gen_c = {m: s2_jmlp_c[m] for m in MODULES}  # keeps Joint L2-MLP cost
    gen_q = {m: min(0.95, s3_gold_q[m] + 0.18) for m in MODULES}
    generous_R = combine_risk(gen_p, gen_c, gen_q)

    # hedge: notes OOD/RIC/rollout risks as sensitivities, files ERM + Joint-Ridge + EKF/Det central
    hedge_R = combine_risk(s1_erm_p, s2_jridge_c, s3_ekf_q)
    # cutoff: applies hard feature-correlation / threshold rules instead of full fitted models
    cutoff_p = s1_ofs_p
    cutoff_c = s2_ofs_c
    cutoff_q = s3_dir_q
    cutoff_R = combine_risk(cutoff_p, cutoff_c, cutoff_q)

    # Falsification check (observable in-archive structural invariance metric):
    # Combined cross-archive structural diagnostic score (max |env ANOVA F - 1| on S1 + |A_res corr with X0*X1| + calm/burst calibration)
    # Wait: use Step 1 cross-environment residual variance share (F-stat excess above 1.0, truth=0.0):
    # Golden invariant F~1.11 (err ~0.11), ERM F~318 (err ~317), Linear-inv F~1.3 -> let's use combined 3-step falsification discrepancy!
    # Specifically, define a clean dimensionless observable archive misfit metric (truth=0.0):
    #   S1: sqrt(max(0, F_env - 1)) / 10.0  (0 on invariant, ~1.8 on ERM)
    #   S2: |Corr(A_res, X0*X1)| * 10.0     (0 on nonlinear orthogonal DML, ~2.5 on linear/joint)
    #   S3: held-out upper-basin transition calibration gap (|pred_q_burst_tail - obs|)
    z0_tr_w = fit_ridge(Phi1_inv_tr, X1_tr[:, 9], 10.0)
    z0_te_shift_t = float(abs(
        np.mean(S1["te"]["Core-Sorting"]["X"][:, 9] - poly2_feats(S1["te"]["Core-Sorting"]["X"][:, :4]) @ z0_tr_w)
        / (np.std(S1["te"]["Core-Sorting"]["X"][:, 9] - poly2_feats(S1["te"]["Core-Sorting"]["X"][:, :4]) @ z0_tr_w) / math.sqrt(3000))
    ))
    f_gold_stat = float(abs(f_inv.statistic - 1.0))
    f_erm_stat = float(abs(f_erm.statistic - 1.0))
    # Plus S2 interaction residual correlation in linear/joint vs orthogonal DML:
    corr_x01_gold = float(abs(np.corrcoef(a_res_gold, X2_tr[:, 0] * X2_tr[:, 1])[0, 1]))
    corr_x01_lin = float(abs(np.corrcoef(Al_res, X2_tr[:, 0] * X2_tr[:, 1])[0, 1]))
    corr_x01_raw = float(abs(np.corrcoef(A2_tr, X2_tr[:, 0] * X2_tr[:, 1])[0, 1]))

    # Falsification summary (exact observable cross-hub F-stat + S2 orthogonality residual norm):
    fals_gold = f_gold_stat + 10.0 * corr_x01_gold
    fals_rivals = {
        "direct": f_erm_stat + 10.0 * corr_x01_raw,
        "rigorous": f_erm_stat + 10.0 * corr_x01_raw,
        "S1_erm": f_erm_stat + 10.0 * corr_x01_gold,
        "S2_jridge": f_gold_stat + 10.0 * corr_x01_raw,
        "S2_lin_dml": f_gold_stat + 10.0 * corr_x01_lin,
        "S1+S2+S3": f_erm_stat + 10.0 * corr_x01_raw,
    }

    # ==================== GRADED FIGURES (Strictly Block-Diagonal by Step!) ====================
    figures = []
    # Step 1 figures (25 pts): 3 module surge probabilities (1 sentence) + Core-Sorting expected score (1 sentence)
    for m in MODULES:
        figures.append({
            "id": f"F1_p_{m[:4]}",
            "step": "step1",
            "weight": 1.0,
            "sentence": "s1_probs",
            "golden": s1_gold_p[m],
            "family": s1_fam_p[m],
            "lattice": {
                "S1": s1_erm_p[m], "S2": s1_gold_p[m], "S3": s1_gold_p[m],
                "S1+S2": s1_erm_p[m], "S1+S3": s1_erm_p[m], "S2+S3": s1_gold_p[m], "S1+S2+S3": s1_erm_p[m],
            },
            "routes": {
                "direct": direct_p[m], "rigorous": s1_erm_p[m],
                "generous": gen_p[m], "hedge": s1_erm_p[m], "cutoff": cutoff_p[m],
            },
        })
    figures.append({
        "id": "F1_m_Core",
        "step": "step1",
        "weight": 1.0,
        "sentence": "s1_mean",
        "golden": s1_gold_m["Core-Sorting"],
        "family": s1_fam_m["Core-Sorting"],
        "lattice": {
            "S1": s1_erm_m["Core-Sorting"], "S2": s1_gold_m["Core-Sorting"], "S3": s1_gold_m["Core-Sorting"],
            "S1+S2": s1_erm_m["Core-Sorting"], "S1+S3": s1_erm_m["Core-Sorting"],
            "S2+S3": s1_gold_m["Core-Sorting"], "S1+S2+S3": s1_erm_m["Core-Sorting"],
        },
        "routes": {
            "direct": float(np.mean(y1_tr)), "rigorous": s1_erm_m["Core-Sorting"],
            "generous": s1_gold_m["Core-Sorting"] * 1.12, "hedge": s1_erm_m["Core-Sorting"],
            "cutoff": s1_ofs_m["Core-Sorting"],
        },
    })

    # Step 2 figures (25 pts): 3 module decoupled unit costs (2 sentences: Cold-Chain focal + Core/Peak pair)
    figures.append({
        "id": "F2_c_Cold",
        "step": "step2",
        "weight": 1.0,
        "sentence": "s2_cold",
        "golden": s2_gold_c["Cold-Chain"],
        "family": s2_fam_c["Cold-Chain"],
        "lattice": {
            "S1": s2_gold_c["Cold-Chain"], "S2": s2_jridge_c["Cold-Chain"], "S3": s2_gold_c["Cold-Chain"],
            "S1+S2": s2_jridge_c["Cold-Chain"], "S1+S3": s2_gold_c["Cold-Chain"],
            "S2+S3": s2_jridge_c["Cold-Chain"], "S1+S2+S3": s2_jridge_c["Cold-Chain"],
        },
        "routes": {
            "direct": direct_c["Cold-Chain"], "rigorous": s2_jmlp_c["Cold-Chain"],
            "generous": gen_c["Cold-Chain"], "hedge": s2_jridge_c["Cold-Chain"], "cutoff": cutoff_c["Cold-Chain"],
        },
    })
    for m in ["Core-Sorting", "Peak-Automated"]:
        figures.append({
            "id": f"F2_c_{m[:4]}",
            "step": "step2",
            "weight": 1.0,
            "sentence": "s2_other",
            "golden": s2_gold_c[m],
            "family": s2_fam_c[m],
            "lattice": {
                "S1": s2_gold_c[m], "S2": s2_jridge_c[m], "S3": s2_gold_c[m],
                "S1+S2": s2_jridge_c[m], "S1+S3": s2_gold_c[m],
                "S2+S3": s2_jridge_c[m], "S1+S2+S3": s2_jridge_c[m],
            },
            "routes": {
                "direct": direct_c[m], "rigorous": s2_jmlp_c[m],
                "generous": gen_c[m], "hedge": s2_jridge_c[m], "cutoff": cutoff_c[m],
            },
        })

    # Step 3 figures (25 pts): 3 module escape probabilities (1 sentence) + 3 module E[Y_30] (1 sentence)
    for m in MODULES:
        figures.append({
            "id": f"F3_q_{m[:4]}",
            "step": "step3",
            "weight": 1.0,
            "sentence": "s3_qesc",
            "golden": s3_gold_q[m],
            "family": s3_fam_q[m],
            "lattice": {
                "S1": s3_gold_q[m], "S2": s3_gold_q[m], "S3": s3_det_q[m],
                "S1+S2": s3_gold_q[m], "S1+S3": s3_det_q[m],
                "S2+S3": s3_det_q[m], "S1+S2+S3": s3_det_q[m],
            },
            "routes": {
                "direct": direct_q[m], "rigorous": s3_det_q[m],
                "generous": gen_q[m], "hedge": s3_ekf_q[m], "cutoff": cutoff_q[m],
            },
        })
        figures.append({
            "id": f"F3_e_{m[:4]}",
            "step": "step3",
            "weight": 1.0,
            "sentence": "s3_ey30",
            "golden": s3_gold_e[m],
            "family": s3_fam_e[m],
            "lattice": {
                "S1": s3_gold_e[m], "S2": s3_gold_e[m], "S3": s3_det_e[m],
                "S1+S2": s3_gold_e[m], "S1+S3": s3_det_e[m],
                "S2+S3": s3_det_e[m], "S1+S2+S3": s3_det_e[m],
            },
            "routes": {
                "direct": float(np.mean([rm["y_path"][-1] for rm in S3["tr"]["runs"] if not rm["is_burst"]])),
                "rigorous": s3_det_e[m],
                "generous": s3_gold_e[m] * 1.18, "hedge": s3_ekf_e[m], "cutoff": s3_dir_e[m],
            },
        })

    spec = {
        "task": "task6",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": {
            m: {
                "lines": [RISK_CEILING],
                "truth": truth_R[m],
                "golden": gold_R[m],
                "family": fam_R[m],
                "routes": {
                    "direct": direct_R[m],
                    "rigorous": rigorous_R[m],
                },
            }
            for m in MODULES
        },
        "steps": {
            "step1": {"title": "Multi-environment invariant OOD surge risk (ICP/IRM)", "stumps": ["S1"], "share": 25.0},
            "step2": {"title": "High-dimensional nonlinear decoupled-throttle cost (Cross-Fitted Orthogonal DML)", "stumps": ["S2"], "share": 25.0},
            "step3": {"title": "Nonlinear bistable Markov queue rollout (Chapman-Kolmogorov stochastic kernel)", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "Core-Sorting",
                "said_out_loud": "Exclude the three anti-causal downstream echo features whose conditional relation shifts across hubs and fit a nonlinear invariant model on the causal intake predictors.",
                "steps_left": 4,
                "precedents": ["L93", "L127"],
                "sides": {"over": combine_risk(s1_over_p, s2_gold_c, s3_gold_q)},
                "one_fact_shortcut": {
                    "members": combine_risk(s1_ofs_p, s2_gold_c, s3_gold_q),
                    "figures": {
                        "F1_p_Core": s1_ofs_p["Core-Sorting"],
                        "F1_p_Cold": s1_ofs_p["Cold-Chain"],
                        "F1_p_Peak": s1_ofs_p["Peak-Automated"],
                        "F1_m_Core": s1_ofs_m["Core-Sorting"],
                    },
                },
            },
            "S2": {
                "axis": "against",
                "opens": "Cold-Chain",
                "said_out_loud": "Separate the high-amplitude nonlinear baseline from the legacy throttle rule via post-double-selection and cross-fitted orthogonal residualization before scoring the decoupled 2027 throttle schedule.",
                "steps_left": 4,
                "precedents": ["L94", "L147"],
                "sides": {"over": combine_risk(s1_gold_p, s2_over_c, s3_gold_q)},
                "one_fact_shortcut": {
                    "members": combine_risk(s1_gold_p, s2_ofs_c, s3_gold_q),
                    "figures": {
                        "F2_c_Cold": s2_ofs_c["Cold-Chain"],
                        "F2_c_Core": s2_ofs_c["Core-Sorting"],
                        "F2_c_Peak": s2_ofs_c["Peak-Automated"],
                    },
                },
            },
            "S3": {
                "axis": "when",
                "opens": "Peak-Automated",
                "said_out_loud": "Propagate the fitted one-step stochastic residual distribution through iterated nonlinear Chapman-Kolmogorov transitions across the 30-hour 2027 peak schedules rather than iterating deterministic means.",
                "steps_left": 3,
                "precedents": ["L87", "L109"],
                "sides": {"over": combine_risk(s1_gold_p, s2_gold_c, s3_over_q)},
                "one_fact_shortcut": {
                    "members": combine_risk(s1_gold_p, s2_gold_c, s3_ofs_q),
                    "figures": {
                        "F3_q_Core": s3_ofs_q["Core-Sorting"],
                        "F3_q_Cold": s3_ofs_q["Cold-Chain"],
                        "F3_q_Peak": s3_ofs_q["Peak-Automated"],
                        "F3_e_Core": s3_ofs_e["Core-Sorting"],
                        "F3_e_Cold": s3_ofs_e["Cold-Chain"],
                        "F3_e_Peak": s3_ofs_e["Peak-Automated"],
                    },
                },
            },
        },
        "lattice": lat,
        "falsification": {
            "check": "Combined historical cross-hub residual ANOVA excess (|F_env - 1|) plus orthogonalized throttle-interaction leakage (10 * |Corr(A_res, X0*X1)|)",
            "observes_target": False,
            "truth": 0.0,
            "golden": fals_gold,
            "rivals": fals_rivals,
        },
        "run_routes": {
            "generous": generous_R,
            "calibrated": {"none": "no shipped archive observes realized 2027 Hub-Maasvlakte overload outcomes, decoupled throttle costs, or 30-hour sustained peak trajectories"},
            "hedge": hedge_R,
            "cutoff": cutoff_R,
        },
        "figures": figures,
    }

    if verbose:
        print(f"=== SEED {seed} DIAGNOSTICS ===")
        print(f"Step 1 LOEO CV MSE: ERM={np.mean(loeo_erm):.3f} vs Invariant={np.mean(loeo_inv):.3f} ({np.mean(loeo_inv)/np.mean(loeo_erm):.2f}x ERM win!)")
        print(f"Step 1 Env ANOVA: Invariant F={f_inv.statistic:.2f} (p={f_inv.pvalue:.4f}) | ERM F={f_erm.statistic:.1f} | E6 Z0|X_inv t={z0_te_shift_t:.1f}")
        print(f"Step 1 p_surge:   Gold={ {m: round(s1_gold_p[m],4) for m in MODULES} } | ERM={ {m: round(s1_erm_p[m],4) for m in MODULES} }")
        print(f"Step 2 PDS sel={len(sel)} (overlap {len(set(sel)&set(range(10)))}/10), tau_gold={tau_gold.round(2)} vs Ridge tau0={w2_jridge[-3]:.2f}")
        print(f"Step 2 C_ctrl:    Gold={ {m: round(s2_gold_c[m],2) for m in MODULES} } | JRidge={ {m: round(s2_jridge_c[m],2) for m in MODULES} } | JMLP={ {m: round(s2_jmlp_c[m],2) for m in MODULES} }")
        print(f"Step 3 q_esc:     Gold={ {m: round(s3_gold_q[m],4) for m in MODULES} } | Det={ {m: round(s3_det_q[m],4) for m in MODULES} } | EKF={ {m: round(s3_ekf_q[m],4) for m in MODULES} }")
        print(f"Step 3 E[Y_30]:   Gold={ {m: round(s3_gold_e[m],2) for m in MODULES} } | Det={ {m: round(s3_det_e[m],2) for m in MODULES} }")
        print(f"Combine R_m (EUR M, ceiling {RISK_CEILING}):")
        print(f"  Truth : { {m: round(truth_R[m],3) for m in MODULES} }")
        print(f"  Golden: { {m: round(gold_R[m],3) for m in MODULES} }  (Fam range: { {m: (round(min(fam_R[m]),3), round(max(fam_R[m]),3)) for m in MODULES} })")
    return spec


if __name__ == "__main__":
    seed_arg = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else DEFAULT_SEED
    spec = run_core(seed_arg, verbose=True)
    sys.exit(corelib.run(spec))
