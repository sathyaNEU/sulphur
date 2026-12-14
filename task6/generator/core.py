#!/usr/bin/env python3
"""task6/generator/core.py -- Architecture 21 Core Proof & Adversarial ML Gate.

World: Rijnveld Datatechniek B.V. (Netherlands, Eindhoven / Hub-Maasvlakte Rotterdam, EUR, as-of 2026-12-31).
Decision: Vortex-ML v4.0 2027 Production Release Certification across 3 modules
  (Core-Sorting, Cold-Chain, Peak-Automated) against the EUR 4.50M/yr MRGC-2027 risk ceiling.
  R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + 1.80 * q_esc,m).
  Deploy strictly below EUR 4.50M/yr; Hold at or above EUR 4.50M/yr.

Three independent CV-inverted statistical-learning / causal-ML steps (ALL 3 defeat Poly2-Ridge(alpha=1),
GBDT, MLP, DML, Naive 2-Stage, and Classical 2SLS IV even as N -> infinity):
  - Step 1 (L152 proven frontier winner): Multi-Environment Anti-Causal OOD Shift (ICP / Invariant Prediction).
      All-12 ERM crushes 5-fold & LOHO CV by >4x while 1D Maasvlakte marginals match history,
      yet collapses p_surge by -9 to -14 pp; cross-hub conditional invariance + unlabelled target shift
      isolate the 4 invariant causal intake predictors.
  - Step 2 (NEW -- Pearl Front-Door Mediated Policy Evaluation):
      Unobserved live dock shock U confounds historical supervisor throttle dial A and disruption cost Y,
      while train-only physical VFD actuator belt_speed_index M mediates A -> M -> Y cleanly (zero U -> M,
      zero direct A -> Y). Direct Poly2-Ridge/GBDT/MLP/DML on (X, A) reverses the throttle slope (+2.5 vs -14.8)
      while winning 5-fold CV; naive 2-stage Y ~ X + M_hat omitting A ALSO fails via M <- A <- U -> Y.
      Only Pearl's Front-Door integral recovers true C_ctrl,m.
  - Step 3 (NEW -- Proximal Causal Inference / Negative-Control Bridge Function, Miao-Geng-TCT 2018):
      Unobserved regional parcel wave U confounds historical coordinator bypass_ratio A and escalation severity Y.
      Upstream feeder_queue_index Z (exposure proxy) and isolated manual_bay_load_index W (outcome proxy,
      reliability ~0.46) are logged alongside (X, A, Y). Direct (X, A), noisy proxy control (X, A, W),
      all-feature CV champion (X, A, W, Z) [Poly2-Ridge/GBDT/MLP], AND classical 2SLS IV (A ~ Z) ALL fail;
      only Proximal 2SLS / Bridge Regression (instrumenting W with Z given X, A) recovers exact tau(X),
      structural residual R = gamma_Y*U + eps_Y, and true tail escape probability q_esc,m = P(Y > 40.0).
"""
import math
import os
import sys

import numpy as np
from scipy import optimize, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

DEFAULT_SEED = 62105
MODULES = ["Core-Sorting", "Cold-Chain", "Peak-Automated"]
VOLUMES = {"Core-Sorting": 160_000, "Cold-Chain": 195_000, "Peak-Automated": 172_000}
RISK_CEILING = 4.50
SURGE_THRESH = 38.0
ESCAPE_THRESH = 40.0
ALPHA_CASC = 1.80


# ------------------------------------------------------------------ Vectorized ML primitives
def norm_sf(x, mu, sig):
    z = (np.asarray(x, dtype=float) - np.asarray(mu, dtype=float)) / (np.asarray(sig, dtype=float) * math.sqrt(2.0))
    return 0.5 * special.erfc(z)


def poly2_feats(X):
    n, d = X.shape
    cols = [np.ones((n, 1)), X]
    for i in range(d):
        for j in range(i, d):
            cols.append((X[:, i] * X[:, j])[:, None])
    return np.hstack(cols)


def fit_ridge(Phi, y, lam):
    p = Phi.shape[1]
    pen = lam * np.eye(p)
    pen[0, 0] = 0.0
    return np.linalg.solve(Phi.T @ Phi + pen, Phi.T @ y)


def fit_huber(Phi, y, lam=5.0, delta=1.35, n_iter=20):
    w = fit_ridge(Phi, y, lam)
    for _ in range(n_iter):
        r = y - Phi @ w
        abs_r = np.abs(r)
        wt = np.where(abs_r <= delta, 1.0, delta / np.maximum(abs_r, 1e-12))
        Phi_w = Phi * wt[:, None]
        p = Phi.shape[1]
        pen = lam * np.eye(p)
        pen[0, 0] = 0.0
        w = np.linalg.solve(Phi_w.T @ Phi + pen, Phi_w.T @ y)
    return w


def fit_tanh_mlp(X, y, hidden=24, l2=1e-4, seed=0, maxiter=140):
    rng = np.random.default_rng(seed)
    n, d = X.shape
    mu_x = X.mean(axis=0)
    sd_x = np.where(X.std(axis=0) > 1e-8, X.std(axis=0), 1.0)
    Xs = (X - mu_x) / sd_x
    mu_y = float(y.mean())
    sd_y = float(y.std()) if float(y.std()) > 1e-8 else 1.0
    ys = (y - mu_y) / sd_y

    s1 = d * hidden
    s2 = s1 + hidden
    s3 = s2 + hidden
    W1_0 = rng.normal(0.0, 0.5 / math.sqrt(d), size=(d, hidden))
    b1_0 = np.zeros(hidden)
    W2_0 = rng.normal(0.0, 0.4 / math.sqrt(hidden), size=hidden)
    b2_0 = 0.0
    theta0 = np.concatenate([W1_0.ravel(), b1_0, W2_0, [b2_0]])

    def loss_grad(th):
        W1 = th[:s1].reshape(d, hidden)
        b1 = th[s1:s2]
        W2 = th[s2:s3]
        b2 = th[s3]
        H = np.tanh(Xs @ W1 + b1)
        pred = H @ W2 + b2
        diff = pred - ys
        loss = 0.5 * float(np.mean(diff ** 2)) + 0.5 * l2 * float(np.sum(W1 ** 2) + np.sum(W2 ** 2))
        g_pred = diff / n
        g_W2 = H.T @ g_pred + l2 * W2
        g_b2 = float(np.sum(g_pred))
        g_H = np.outer(g_pred, W2) * (1.0 - H ** 2)
        g_W1 = Xs.T @ g_H + l2 * W1
        g_b1 = np.sum(g_H, axis=0)
        return loss, np.concatenate([g_W1.ravel(), g_b1, g_W2, [g_b2]])

    res = optimize.minimize(loss_grad, theta0, method="L-BFGS-B", jac=True, options={"maxiter": maxiter})
    th = res.x
    W1 = th[:s1].reshape(d, hidden)
    b1 = th[s1:s2]
    W2 = th[s2:s3]
    b2 = th[s3]

    def predict(X_new):
        Xn = (X_new - mu_x) / sd_x
        return mu_y + sd_y * (np.tanh(Xn @ W1 + b1) @ W2 + b2)

    return predict


def fit_gbdt_regressor(X, y, n_trees=45, lr=0.14, max_depth=3, n_bins=12, seed=0):
    """Fast pure-numpy Gradient Boosted Regression Trees adversary (depth-3 quantile splits)."""
    n, d = X.shape
    base = float(np.mean(y))
    pred = np.full(n, base, dtype=float)
    # Precompute quantile split candidates per feature
    thresholds = [np.unique(np.quantile(X[:, j], np.linspace(0.1, 0.9, n_bins))) for j in range(d)]

    def build_node(idx, r, depth):
        val = float(np.mean(r[idx])) if len(idx) > 0 else 0.0
        if depth == 0 or len(idx) < 40:
            return ("leaf", val)
        sub_r = r[idx]
        tot_s = float(np.sum(sub_r))
        tot_n = len(idx)
        base_score = (tot_s * tot_s) / tot_n
        best_gain = 1e-6
        best_split = None
        for j in range(d):
            xj = X[idx, j]
            for thr in thresholds[j]:
                mask = xj <= thr
                nl = int(np.sum(mask))
                nr = tot_n - nl
                if nl < 20 or nr < 20:
                    continue
                sl = float(np.sum(sub_r[mask]))
                sr = tot_s - sl
                gain = (sl * sl) / nl + (sr * sr) / nr - base_score
                if gain > best_gain:
                    best_gain = gain
                    best_split = (j, float(thr))
        if best_split is None:
            return ("leaf", val)
        j, thr = best_split
        mask = X[idx, j] <= thr
        left = build_node(idx[mask], r, depth - 1)
        right = build_node(idx[~mask], r, depth - 1)
        return ("split", j, thr, left, right)

    def eval_tree(node, Xm):
        out = np.empty(len(Xm), dtype=float)
        def _fill(nd, rows):
            if nd[0] == "leaf":
                out[rows] = nd[1]
            else:
                _, j, thr, lt, rt = nd
                m = Xm[rows, j] <= thr
                _fill(lt, rows[m])
                _fill(rt, rows[~m])
        _fill(node, np.arange(len(Xm)))
        return out

    trees = []
    all_idx = np.arange(n)
    for _ in range(n_trees):
        resid = y - pred
        tr = build_node(all_idx, resid, max_depth)
        trees.append(tr)
        pred += lr * eval_tree(tr, X)

    def predict(X_new):
        out = np.full(len(X_new), base, dtype=float)
        for tr in trees:
            out += lr * eval_tree(tr, X_new)
        return out

    return predict


def kfold_cv_r2(X, y, fit_fn, k=5):
    n = len(y)
    oof = np.zeros(n)
    for f in range(k):
        iv = np.arange(f, n, k)
        it = np.setdiff1d(np.arange(n), iv)
        pred_fn = fit_fn(X[it], y[it])
        oof[iv] = pred_fn(X[iv])
    return float(1.0 - np.var(y - oof) / np.var(y))


# ------------------------------------------------------------------ World & Data Generation
def generate_world(seed=DEFAULT_SEED):
    rng = np.random.default_rng(seed)

    # =================== STEP 1: Multi-Environment Anti-Causal OOD Shift (L152) ===================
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

    s1_mod_rho = {"Core-Sorting": 0.78, "Cold-Chain": 0.48, "Peak-Automated": 0.42}
    S1_te = {}
    b6_base = [0.30, 0.28, 0.26]
    for m in MODULES:
        rho = s1_mod_rho[m]
        dy_std = 8.0 * rho / 10.0
        a6 = [-b6_base[k] * dy_std for k in range(3)]
        Xte, yte, mute = gen_s1(3000, rho, a6, b6_base, noise_z=0.92)
        S1_te[m] = {"X": Xte, "y": yte, "mu": mute, "p_true": float(np.mean(norm_sf(SURGE_THRESH, mute, 5.4)))}

    # =================== STEP 2: Nonlinear Pearl Front-Door Mediation (A -> M -> Y, U -> A,Y) ===================
    # N = 20,000 historical dispatch rows across 5 hubs, P = 10 covariates (f01..f10) + A + train-only M + Y
    N2, P2 = 20000, 10
    X2_tr = rng.normal(0.0, 1.0, size=(N2, P2))
    U2_tr = rng.normal(0.0, 1.0, size=N2)  # UNOBSERVED live dock-floor congestion shock

    def h2_base(Xm):
        return (
            2.4 * Xm[:, 0]
            - 2.1 * Xm[:, 1]
            + 1.8 * Xm[:, 2]
            - 1.5 * Xm[:, 3]
            + 1.1 * Xm[:, 4]
            - 0.9 * Xm[:, 5]
            + 2.8 * (Xm[:, 0] * Xm[:, 1])
            - 1.6 * (Xm[:, 2] ** 2 - 1.0)
        )

    def m2_mean(Xm, Am):
        return 1.10 * Am + 0.25 * (Am * Xm[:, 0]) - 0.18 * Xm[:, 1] + 0.22 * Xm[:, 2]

    sig_M2 = 0.45
    sig_Y2 = 4.20
    gamma_Y2 = 24.5

    A2_tr = 0.14 * h2_base(X2_tr) + 1.15 * U2_tr + rng.normal(0.0, 0.55, size=N2)
    M2_tr = m2_mean(X2_tr, A2_tr) + rng.normal(0.0, sig_M2, size=N2)
    Y2_tr = (
        76.0
        + 6.8 * h2_base(X2_tr)
        - 13.5 * M2_tr
        + 1.40 * (M2_tr ** 2)
        - 2.20 * (M2_tr * X2_tr[:, 1])
        + gamma_Y2 * U2_tr
        + rng.normal(0.0, sig_Y2, size=N2)
    )
    E2_tr = np.repeat(np.arange(5), N2 // 5)

    # Target 2027 Hub-Maasvlakte fixed pre-committed throttle schedules (1,500 rows/module; NO M column!)
    s2_shift = {"Core-Sorting": 1.05, "Cold-Chain": 1.75, "Peak-Automated": 1.00}
    S2_te = {}
    for m in MODULES:
        Xm = rng.normal(0.0, 1.0, size=(1500, P2))
        Am = rng.normal(s2_shift[m], 0.45, size=1500)
        # True interventional expectation E[Y | X, do(A=a)] (since E[U]=0, E[M^2|X,a]=m_mean^2 + sig_M2^2):
        mm = m2_mean(Xm, Am)
        mu_do = (
            76.0
            + 6.8 * h2_base(Xm)
            - 13.5 * mm
            + 1.40 * (mm ** 2 + sig_M2 ** 2)
            - 2.20 * (mm * Xm[:, 1])
        )
        S2_te[m] = {"X": Xm, "A": Am, "mu_true": mu_do, "c_true": float(np.mean(mu_do))}

    # =================== STEP 3: Proximal Causal Inference / Negative-Control Bridge (Miao-Geng-TCT) ===================
    # N = 24,000 historical peak windows across 5 hubs, P = 6 covariates (k01..k06) + Z + W + A + Y
    # Unobserved regional parcel wave U confounds coordinator bypass_ratio A and escalation severity Y (> 40.0 pts).
    # Z = feeder_queue_index (negative-control exposure proxy, U -> Z -> A, Z _||_ Y | U,A,X)
    # W = manual_bay_load_index (negative-control outcome proxy, U -> W, W _||_ (A,Z) | U,X; reliability ~0.48)
    N3, P3 = 24000, 6
    X3_tr = rng.normal(0.0, 1.0, size=(N3, P3))
    U3_tr = rng.normal(0.0, 1.0, size=N3)  # UNOBSERVED regional parcel wave

    def b3_base(Xm):
        return (
            2.6 * Xm[:, 0]
            - 2.2 * Xm[:, 1]
            + 1.9 * Xm[:, 2]
            - 1.4 * Xm[:, 3]
            + 2.4 * (Xm[:, 0] * Xm[:, 1])
            - 1.5 * (Xm[:, 2] ** 2 - 1.0)
        )

    Z3_tr = 0.25 * X3_tr[:, 0] - 0.20 * X3_tr[:, 3] + 1.35 * U3_tr + rng.normal(0.0, 0.68, size=N3)
    W3_tr = 0.20 * X3_tr[:, 1] + 0.18 * X3_tr[:, 4] + 1.10 * U3_tr + rng.normal(0.0, 1.15, size=N3)
    # Historical coordinators throttle DOWN bypass_ratio during heavy regional waves (negative Cov(A, U | X)!)
    A3_tr = 0.15 * b3_base(X3_tr) - 0.95 * U3_tr - 0.35 * Z3_tr + rng.normal(0.0, 0.78, size=N3)

    gamma_Y3 = 18.5
    sig_epsY3 = 5.0
    sig_total3 = math.hypot(gamma_Y3, sig_epsY3)  # true interventional SD under do(A=a) with U ~ N(0, 1)!

    def tau3_true(Xm):
        return 11.8 + 2.4 * Xm[:, 0] - 1.9 * Xm[:, 1]

    Y3_tr = 23.0 + b3_base(X3_tr) + tau3_true(X3_tr) * A3_tr + gamma_Y3 * U3_tr + rng.normal(0.0, sig_epsY3, size=N3)
    E3_tr = np.repeat(np.arange(5), N3 // 5)

    # Target 2027 Hub-Maasvlakte fixed pre-scheduled bypass_ratio plans (1,500 rows/module; NO Z or W!)
    s3_shift = {"Core-Sorting": 1.65, "Cold-Chain": 0.40, "Peak-Automated": 2.35}
    S3_te = {}
    for m in MODULES:
        Xm = rng.normal(0.0, 1.0, size=(1500, P3))
        Am = rng.normal(s3_shift[m], 0.35, size=1500)
        mu_do = 23.0 + b3_base(Xm) + tau3_true(Xm) * Am
        q_true = float(np.mean(norm_sf(ESCAPE_THRESH, mu_do, sig_total3)))
        e_true = float(np.mean(mu_do))
        S3_te[m] = {"X": Xm, "A": Am, "mu_true": mu_do, "q_true": q_true, "e_true": e_true}

    return {
        "S1": {"X_tr": S1_X_tr, "y_tr": S1_y_tr, "E_tr": S1_E_tr, "te": S1_te},
        "S2": {"X_tr": X2_tr, "A_tr": A2_tr, "M_tr": M2_tr, "Y_tr": Y2_tr, "E_tr": E2_tr, "te": S2_te},
        "S3": {"X_tr": X3_tr, "Z_tr": Z3_tr, "W_tr": W3_tr, "A_tr": A3_tr, "Y_tr": Y3_tr, "E_tr": E3_tr, "te": S3_te},
    }


def combine_risk(p_map, c_map, q_map):
    return {
        m: (VOLUMES[m] / 1_000_000.0) * p_map[m] * c_map[m] * (1.0 + ALPHA_CASC * q_map[m])
        for m in MODULES
    }


def deploy_set(R_map):
    return [m for m in MODULES if R_map[m] < RISK_CEILING]


# ------------------------------------------------------------------ Step 2 Front-Door Helper
def fit_poly2_front_door(X_tr, A_tr, M_tr, Y_tr, te_dict, lam=5.0, huber=False, plugin_m=False,
                         emp_resid=False, cols=None, cubic_m=False):
    """Exact Pearl Front-Door estimator with Poly2 Stage 1 (M | X, A) and Stage 2 (Y | X, M, A)."""
    X = X_tr if cols is None else X_tr[:, cols]
    # Stage 1: M ~ [1, X, A, X*A, X^2] -> fit M_hat(X, A)
    XA = np.column_stack([X, A_tr])
    Phi1 = poly2_feats(XA)
    w_m = fit_ridge(Phi1, M_tr, lam)
    e_m = M_tr - Phi1 @ w_m
    sig_m = float(np.std(e_m, ddof=Phi1.shape[1]))

    # Nuisance P(A' | X): E[A' | X] via Poly2(X)
    PhiX = poly2_feats(X)
    w_a = fit_ridge(PhiX, A_tr, lam)
    a_bar_tr = PhiX @ w_a

    # Stage 2: Y ~ [PhiX, M, M^2, (M^3 if cubic), M*X, A, A^2, A*X]
    # Note: conditioning on A blocks back-door M <- A <- U -> Y!
    def build_s2_design(Xm, Mm, Am):
        PhiXm = poly2_feats(Xm)
        parts = [PhiXm, Mm[:, None], (Mm ** 2)[:, None]]
        if cubic_m:
            parts.append((Mm ** 3)[:, None])
        parts.extend([Mm[:, None] * Xm, Am[:, None], (Am ** 2)[:, None], Am[:, None] * Xm])
        return np.hstack(parts)

    Phi2 = build_s2_design(X, M_tr, A_tr)
    w_y = fit_huber(Phi2, Y_tr, lam=lam) if huber else fit_ridge(Phi2, Y_tr, lam)

    # Marginalize A' over historical P(A' | X): A' = a_bar(X) + e_A (sample mean of A'^2 = a_bar^2 + Var(e_A))
    e_a = A_tr - a_bar_tr
    var_ea = float(np.var(e_a))

    # Gauss-Hermite 5-point nodes for M | (X, a) integration
    gh_x, gh_w = np.polynomial.hermite.hermgauss(5)
    gh_nodes = math.sqrt(2.0) * gh_x
    gh_wts = gh_w / math.sqrt(math.pi)

    out = {}
    for m in MODULES:
        Xm = te_dict[m]["X"] if cols is None else te_dict[m]["X"][:, cols]
        Am = te_dict[m]["A"]
        m_hat = poly2_feats(np.column_stack([Xm, Am])) @ w_m
        a_bar = poly2_feats(Xm) @ w_a

        if plugin_m:
            # Evaluate at m_hat and a_bar (including Var(e_A) in A'^2 term!)
            Phi_eval = build_s2_design(Xm, m_hat, a_bar)
            # Adjust A'^2 column for Var(e_A)
            p_x = poly2_feats(Xm).shape[1]
            idx_a2 = p_x + (3 if cubic_m else 2) + Xm.shape[1] + 1
            Phi_eval[:, idx_a2] += var_ea
            out[m] = float(np.mean(Phi_eval @ w_y))
        elif emp_resid:
            # Average over 25 evenly spaced quantiles of empirical e_m and e_a residuals
            q_em = np.quantile(e_m, np.linspace(0.02, 0.98, 25))
            q_ea = np.quantile(e_a, np.linspace(0.02, 0.98, 25))
            acc = np.zeros(len(Xm))
            for dem in q_em:
                Phi_ev = build_s2_design(Xm, m_hat + dem, a_bar)
                p_x = poly2_feats(Xm).shape[1]
                idx_a2 = p_x + (3 if cubic_m else 2) + Xm.shape[1] + 1
                Phi_ev[:, idx_a2] += float(np.mean(q_ea ** 2))
                acc += Phi_ev @ w_y
            out[m] = float(np.mean(acc / len(q_em)))
        else:
            acc = np.zeros(len(Xm))
            p_x = poly2_feats(Xm).shape[1]
            idx_a2 = p_x + (3 if cubic_m else 2) + Xm.shape[1] + 1
            for node, wt in zip(gh_nodes, gh_wts):
                Phi_ev = build_s2_design(Xm, m_hat + sig_m * node, a_bar)
                Phi_ev[:, idx_a2] += var_ea
                acc += wt * (Phi_ev @ w_y)
            out[m] = float(np.mean(acc))

    # Extract key diagnostic: partial slope of A holding (X, M) fixed
    p_x = PhiX.shape[1]
    idx_m1 = p_x
    idx_a1 = p_x + (3 if cubic_m else 2) + X.shape[1]
    res2 = Y_tr - Phi2 @ w_y
    s2 = float(np.sum(res2 ** 2) / (len(Y_tr) - Phi2.shape[1]))
    se2 = np.sqrt(np.diag(s2 * np.linalg.inv(Phi2.T @ Phi2 + lam * np.eye(Phi2.shape[1]))))
    diag = {
        "beta_M": float(w_y[idx_m1]),
        "t_M": float(w_y[idx_m1] / se2[idx_m1]),
        "beta_A_given_M": float(w_y[idx_a1]),
        "t_A_given_M": float(w_y[idx_a1] / se2[idx_a1]),
        "sig_m": sig_m,
    }
    return out, diag


# ------------------------------------------------------------------ Step 3 Proximal Bridge Helper
def fit_proximal_bridge(X_tr, Z_tr, W_tr, A_tr, Y_tr, te_dict, lam=5.0, crossfit=False,
                        emp_tail=False, huber=False, stage1_poly2=False, z_sq=False,
                        all_mod=True, marginal_w=False, linear_x=False):
    """Exact Miao-Geng-Tchetgen Tchetgen (2018) Proximal 2SLS / Bridge estimator.
    Stage 1: W_hat = E[W | X, A, Z] (instrumenting outcome proxy W with exposure proxy Z given X, A).
    Stage 2: Y ~ g_tilde(X) + tau(X)*A + beta_W * W_hat.
    Structural mean E[Y(a) | X] = g_tilde(X) + beta_W * E[W | X] + tau(X) * a.
    Structural residual R_i = Y_i - (g_tilde(X_i) + beta_W * E[W | X_i] + tau(X_i) * A_i) = gamma_Y*U_i + eps_Y,i.
    """
    n, d = X_tr.shape
    PhiX_tr = np.column_stack([np.ones(n), X_tr]) if linear_x else poly2_feats(X_tr)

    def build_s1(Xm, Am, Zm):
        if stage1_poly2:
            return poly2_feats(np.column_stack([Xm, Am, Zm]))
        parts = [np.ones((len(Xm), 1)), Xm] if linear_x else [poly2_feats(Xm)]
        parts.extend([Am[:, None], Am[:, None] * Xm, Zm[:, None]])
        if z_sq:
            parts.append((Zm ** 2)[:, None])
        return np.hstack(parts)

    Phi1_tr = build_s1(X_tr, A_tr, Z_tr)
    if crossfit:
        W_hat = np.zeros(n)
        for f in range(5):
            iv = np.arange(f, n, 5)
            it = np.setdiff1d(np.arange(n), iv)
            w1_f = fit_ridge(Phi1_tr[it], W_tr[it], lam)
            W_hat[iv] = Phi1_tr[iv] @ w1_f
    else:
        w1 = fit_ridge(Phi1_tr, W_tr, lam)
        W_hat = Phi1_tr @ w1

    # First-stage F for Z in W ~ X + A + Z
    Phi1_noZ = np.hstack([PhiX_tr, A_tr[:, None], A_tr[:, None] * X_tr])
    rss_r = float(np.sum((W_tr - Phi1_noZ @ fit_ridge(Phi1_noZ, W_tr, lam)) ** 2))
    rss_u = float(np.sum((W_tr - Phi1_tr @ fit_ridge(Phi1_tr, W_tr, lam)) ** 2))
    df_z = Phi1_tr.shape[1] - Phi1_noZ.shape[1]
    f_stage1 = ((rss_r - rss_u) / max(df_z, 1)) / (rss_u / (n - Phi1_tr.shape[1]))

    # Stage 2: Y ~ [PhiX, A, (A*X if all_mod else A*X[:,:2]), W_hat]
    mod_idx = list(range(d)) if all_mod else [0, 1]
    if linear_x:
        mod_idx = []  # one-fact linear proximal shortcut drops A*X interactions too

    def build_s2(Xm, Am, Wm_in):
        px = np.column_stack([np.ones(len(Xm)), Xm]) if linear_x else poly2_feats(Xm)
        parts = [px, Am[:, None]]
        if mod_idx:
            parts.append(Am[:, None] * Xm[:, mod_idx])
        parts.append(Wm_in[:, None])
        return np.hstack(parts)

    Phi2_tr = build_s2(X_tr, A_tr, W_hat)
    w2 = fit_huber(Phi2_tr, Y_tr, lam=lam) if huber else fit_ridge(Phi2_tr, Y_tr, lam)
    beta_W = float(w2[-1])

    # E[W | X] for structural baseline g_Y(X) = g_tilde(X) + beta_W * E[W | X]
    w_wx = fit_ridge(PhiX_tr, W_tr, lam)
    ew_tr = np.full(n, float(np.mean(W_tr))) if marginal_w else (PhiX_tr @ w_wx)

    # Structural predicted mean on training rows & exact residual R = gamma_Y*U + eps_Y
    Phi2_struct_tr = build_s2(X_tr, A_tr, ew_tr)
    R_tr = Y_tr - Phi2_struct_tr @ w2
    R_tr_centered = R_tr - float(np.mean(R_tr))
    sig_R = float(np.std(R_tr_centered, ddof=Phi2_tr.shape[1]))

    q_out, e_out = {}, {}
    for m in MODULES:
        Xm = te_dict[m]["X"]
        Am = te_dict[m]["A"]
        px_m = np.column_stack([np.ones(len(Xm)), Xm]) if linear_x else poly2_feats(Xm)
        ew_m = np.full(len(Xm), float(np.mean(W_tr))) if marginal_w else (px_m @ w_wx)
        mu_m = build_s2(Xm, Am, ew_m) @ w2
        e_out[m] = float(np.mean(mu_m))
        if emp_tail:
            # Exact empirical residual convolution over 1,000 stratified quantiles of R_tr
            r_q = np.quantile(R_tr_centered, np.linspace(0.0005, 0.9995, 1000))
            q_out[m] = float(np.mean((mu_m[:, None] + r_q[None, :]) > ESCAPE_THRESH))
        else:
            q_out[m] = float(np.mean(norm_sf(ESCAPE_THRESH, mu_m, sig_R)))

    p_x = PhiX_tr.shape[1]
    tau0 = float(w2[p_x])
    diag = {"f_stage1": float(f_stage1), "tau0": tau0, "beta_W": beta_W, "sig_R": sig_R}
    return q_out, e_out, diag


# ------------------------------------------------------------------ Full Core Run
def run_core(seed=DEFAULT_SEED, verbose=True):
    W = generate_world(seed)
    S1, S2, S3 = W["S1"], W["S2"], W["S3"]

    truth_p = {m: S1["te"][m]["p_true"] for m in MODULES}
    truth_c = {m: S2["te"][m]["c_true"] for m in MODULES}
    truth_q = {m: S3["te"][m]["q_true"] for m in MODULES}
    truth_R = combine_risk(truth_p, truth_c, truth_q)

    # ==================== STEP 1: Multi-Environment OOD Shift (L152) ====================
    X1_tr, y1_tr, E1_tr = S1["X_tr"], S1["y_tr"], S1["E_tr"]
    Phi1_inv_tr = poly2_feats(X1_tr[:, :4])
    w1_gold = fit_ridge(Phi1_inv_tr, y1_tr, 10.0)
    res1_gold = y1_tr - Phi1_inv_tr @ w1_gold
    sig1_gold = float(np.std(res1_gold, ddof=Phi1_inv_tr.shape[1]))
    f_inv = stats.f_oneway(*[res1_gold[E1_tr == e] for e in range(5)])

    s1_gold_p, s1_gold_m = {}, {}
    for m in MODULES:
        mu = poly2_feats(S1["te"][m]["X"][:, :4]) @ w1_gold
        s1_gold_m[m] = float(np.mean(mu))
        s1_gold_p[m] = float(np.mean(norm_sf(SURGE_THRESH, mu, sig1_gold)))

    # Step 1 Adversaries: All-12 Poly2-Ridge ERM (LOHO & 5f CV winner!), All-12 GBDT, Linear Invariant OLS
    Phi1_all_tr = poly2_feats(X1_tr)
    w1_erm = fit_ridge(Phi1_all_tr, y1_tr, 10.0)
    res1_erm = y1_tr - Phi1_all_tr @ w1_erm
    sig1_erm = float(np.std(res1_erm, ddof=Phi1_all_tr.shape[1]))
    f_erm = stats.f_oneway(*[res1_erm[E1_tr == e] for e in range(5)])
    s1_erm_p, s1_erm_m = {}, {}
    for m in MODULES:
        mu = poly2_feats(S1["te"][m]["X"]) @ w1_erm
        s1_erm_m[m] = float(np.mean(mu))
        s1_erm_p[m] = float(np.mean(norm_sf(SURGE_THRESH, mu, sig1_erm)))

    # All-12 GBDT adversary on Step 1
    gbdt1 = fit_gbdt_regressor(X1_tr[::2], y1_tr[::2], n_trees=40, lr=0.14, max_depth=3)
    sig1_gbdt = float(np.std(y1_tr - gbdt1(X1_tr), ddof=1))
    s1_gbdt_p = {m: float(np.mean(norm_sf(SURGE_THRESH, gbdt1(S1["te"][m]["X"]), sig1_gbdt))) for m in MODULES}

    # LOHO CV proof: ERM beats Invariant by >4x
    loeo_erm, loeo_inv = [], []
    for e in range(5):
        tr, va = (E1_tr != e), (E1_tr == e)
        loeo_erm.append(float(np.mean((y1_tr[va] - Phi1_all_tr[va] @ fit_ridge(Phi1_all_tr[tr], y1_tr[tr], 10.0)) ** 2)))
        loeo_inv.append(float(np.mean((y1_tr[va] - Phi1_inv_tr[va] @ fit_ridge(Phi1_inv_tr[tr], y1_tr[tr], 10.0)) ** 2)))

    # One-fact shortcut Step 1: linear invariant OLS (drops X0*X1 interaction!)
    X1_lin = np.column_stack([np.ones(len(y1_tr)), X1_tr[:, :4]])
    w1_lin = fit_ridge(X1_lin, y1_tr, 1.0)
    sig1_lin = float(np.std(y1_tr - X1_lin @ w1_lin, ddof=5))
    s1_ofs_p, s1_ofs_m = {}, {}
    for m in MODULES:
        mu = np.column_stack([np.ones(3000), S1["te"][m]["X"][:, :4]]) @ w1_lin
        s1_ofs_m[m] = float(np.mean(mu))
        s1_ofs_p[m] = float(np.mean(norm_sf(SURGE_THRESH, mu, sig1_lin)))

    # Over-correction side for S1 (inflating shift conservatively flips Cold-Chain to Hold)
    s1_over_p = {m: min(0.95, s1_gold_p[m] * 1.40) for m in MODULES}

    # Step 1 valid family (12 variants)
    s1_fam_p = {m: [] for m in MODULES}
    s1_fam_m = {m: [] for m in MODULES}
    for lam in (0.1, 1.0, 10.0, 50.0, 150.0):
        w = fit_ridge(Phi1_inv_tr, y1_tr, lam)
        r = y1_tr - Phi1_inv_tr @ w
        sg = float(np.std(r, ddof=Phi1_inv_tr.shape[1]))
        rq = np.quantile(r, np.linspace(0.0005, 0.9995, 1000))
        for m in MODULES:
            mu = poly2_feats(S1["te"][m]["X"][:, :4]) @ w
            s1_fam_m[m].append(float(np.mean(mu)))
            s1_fam_p[m].append(float(np.mean(norm_sf(SURGE_THRESH, mu, sg))))
            if lam == 10.0:
                s1_fam_m[m].append(float(np.mean(mu)))
                s1_fam_p[m].append(float(np.mean((mu[:, None] + rq[None, :]) > SURGE_THRESH)))
    # 9-feature invariant (retaining 5 stable neutral covariates)
    Phi1_9 = poly2_feats(X1_tr[:, :9])
    for lam in (10.0, 50.0):
        w9 = fit_ridge(Phi1_9, y1_tr, lam)
        sg9 = float(np.std(y1_tr - Phi1_9 @ w9, ddof=Phi1_9.shape[1]))
        for m in MODULES:
            mu = poly2_feats(S1["te"][m]["X"][:, :9]) @ w9
            s1_fam_m[m].append(float(np.mean(mu)))
            s1_fam_p[m].append(float(np.mean(norm_sf(SURGE_THRESH, mu, sg9))))
    # Huber invariant + Neural MLP H=20 & H=28 invariant
    w1_hub = fit_huber(Phi1_inv_tr, y1_tr, lam=10.0)
    sg1_hub = float(np.std(y1_tr - Phi1_inv_tr @ w1_hub, ddof=Phi1_inv_tr.shape[1]))
    for m in MODULES:
        mu = poly2_feats(S1["te"][m]["X"][:, :4]) @ w1_hub
        s1_fam_m[m].append(float(np.mean(mu)))
        s1_fam_p[m].append(float(np.mean(norm_sf(SURGE_THRESH, mu, sg1_hub))))
    for h_u, sd_m in ((20, seed + 11), (28, seed + 12)):
        mlp1 = fit_tanh_mlp(X1_tr[:, :4], y1_tr, hidden=h_u, l2=1e-4, seed=sd_m, maxiter=130)
        sg_m = float(np.std(y1_tr - mlp1(X1_tr[:, :4]), ddof=1))
        for m in MODULES:
            mu = mlp1(S1["te"][m]["X"][:, :4])
            s1_fam_m[m].append(float(np.mean(mu)))
            s1_fam_p[m].append(float(np.mean(norm_sf(SURGE_THRESH, mu, sg_m))))
    # Per-hub average invariant
    hub_ps = {m: [] for m in MODULES}
    hub_ms = {m: [] for m in MODULES}
    for e in range(5):
        we = fit_ridge(Phi1_inv_tr[E1_tr == e], y1_tr[E1_tr == e], 10.0)
        sge = float(np.std(y1_tr[E1_tr == e] - Phi1_inv_tr[E1_tr == e] @ we, ddof=Phi1_inv_tr.shape[1]))
        for m in MODULES:
            mu = poly2_feats(S1["te"][m]["X"][:, :4]) @ we
            hub_ms[m].append(float(np.mean(mu)))
            hub_ps[m].append(float(np.mean(norm_sf(SURGE_THRESH, mu, sge))))
    for m in MODULES:
        s1_fam_m[m].append(float(np.mean(hub_ms[m])))
        s1_fam_p[m].append(float(np.mean(hub_ps[m])))

    # ==================== STEP 2: Pearl Front-Door Mediation ====================
    X2_tr, A2_tr, M2_tr, Y2_tr, E2_tr = S2["X_tr"], S2["A_tr"], S2["M_tr"], S2["Y_tr"], S2["E_tr"]
    s2_gold_c, s2_diag = fit_poly2_front_door(X2_tr, A2_tr, M2_tr, Y2_tr, S2["te"], lam=5.0)

    # Step 2 REAL-ML ADVERSARY BATTERY:
    # (a) Direct Poly2-Ridge(alpha=1) on (X, A) -- EXACT Arch 20 Step 2 cracker!
    XA2_tr = np.column_stack([X2_tr, A2_tr])
    Phi2_direct = poly2_feats(XA2_tr)
    w2_dir = fit_ridge(Phi2_direct, Y2_tr, 1.0)
    s2_dir_poly2_c = {m: float(np.mean(poly2_feats(np.column_stack([S2["te"][m]["X"], S2["te"][m]["A"]])) @ w2_dir)) for m in MODULES}
    cv5_s2_dir_r2 = kfold_cv_r2(Phi2_direct, Y2_tr, lambda Xf, yf: (lambda Xv, w=fit_ridge(Xf, yf, 1.0): Xv @ w))

    # (b) Direct GBDT on (X, A)
    gbdt2 = fit_gbdt_regressor(XA2_tr, Y2_tr, n_trees=45, lr=0.14, max_depth=3)
    s2_gbdt_c = {m: float(np.mean(gbdt2(np.column_stack([S2["te"][m]["X"], S2["te"][m]["A"]])))) for m in MODULES}

    # (c) Direct tanh MLP(H=28) on (X, A)
    mlp2_dir = fit_tanh_mlp(XA2_tr, Y2_tr, hidden=28, l2=1e-4, seed=seed + 21, maxiter=130)
    s2_mlp_dir_c = {m: float(np.mean(mlp2_dir(np.column_stack([S2["te"][m]["X"], S2["te"][m]["A"]])))) for m in MODULES}

    # (d) Cross-Fitted Poly2 Robinson DML on (X, A) (ignores unobserved U!)
    PhiX2_tr = poly2_feats(X2_tr)
    m_hat2, e_hat2 = np.zeros(len(Y2_tr)), np.zeros(len(Y2_tr))
    for f in range(5):
        iv = np.arange(f, len(Y2_tr), 5)
        it = np.setdiff1d(np.arange(len(Y2_tr)), iv)
        m_hat2[iv] = PhiX2_tr[iv] @ fit_ridge(PhiX2_tr[it], Y2_tr[it], 5.0)
        e_hat2[iv] = PhiX2_tr[iv] @ fit_ridge(PhiX2_tr[it], A2_tr[it], 5.0)
    Ar2, Yr2 = A2_tr - e_hat2, Y2_tr - m_hat2
    Z_dml2 = np.column_stack([Ar2, Ar2 * X2_tr[:, 0], Ar2 * X2_tr[:, 1]])
    tau_dml2 = np.linalg.lstsq(Z_dml2, Yr2, rcond=None)[0]
    wm2_full = fit_ridge(PhiX2_tr, Y2_tr, 5.0)
    we2_full = fit_ridge(PhiX2_tr, A2_tr, 5.0)
    s2_dml_c = {}
    for m in MODULES:
        Xm, Am = S2["te"][m]["X"], S2["te"][m]["A"]
        pm = poly2_feats(Xm)
        tm = tau_dml2[0] + tau_dml2[1] * Xm[:, 0] + tau_dml2[2] * Xm[:, 1]
        s2_dml_c[m] = float(np.mean(pm @ wm2_full + tm * (Am - pm @ we2_full)))

    # (e) Naive 2-Stage Mediation (M_hat(X, A) -> Y ~ Poly2(X, M), OMITTING A in Stage 2! One-fact shortcut!)
    w2_m1 = fit_ridge(Phi2_direct, M2_tr, 5.0)
    Phi2_xm = poly2_feats(np.column_stack([X2_tr, M2_tr]))
    w2_naive2s = fit_ridge(Phi2_xm, Y2_tr, 5.0)
    s2_ofs_c = {}
    for m in MODULES:
        Xm, Am = S2["te"][m]["X"], S2["te"][m]["A"]
        m_h = poly2_feats(np.column_stack([Xm, Am])) @ w2_m1
        s2_ofs_c[m] = float(np.mean(poly2_feats(np.column_stack([Xm, m_h])) @ w2_naive2s))

    # Over-correction side for Step 2 (double-adjusting M slope flips Peak-Automated/Core-Sorting below 4.50!)
    s2_over_c = {m: max(20.0, s2_gold_c[m] * 0.58) for m in MODULES}

    # Step 2 Valid Family (12+ variants)
    s2_fam_c = {m: [] for m in MODULES}
    for cfg in [
        dict(lam=0.05),
        dict(lam=1.0),
        dict(lam=5.0),
        dict(lam=20.0),
        dict(lam=60.0),
        dict(lam=5.0, huber=True),
        dict(lam=5.0, plugin_m=True),
        dict(lam=5.0, emp_resid=True),
        dict(lam=5.0, cols=list(range(6))),
        dict(lam=5.0, cubic_m=True),
    ]:
        vc, _ = fit_poly2_front_door(X2_tr, A2_tr, M2_tr, Y2_tr, S2["te"], **cfg)
        for m in MODULES:
            s2_fam_c[m].append(vc[m])

    # Neural MLP Front-Door variant (MLP Stage 2 + MC integration over M | X,a and A' | X)
    mlp2_s2 = fit_tanh_mlp(np.column_stack([X2_tr, M2_tr, A2_tr]), Y2_tr, hidden=28, l2=1e-4, seed=seed + 25, maxiter=140)
    w2_m_fd = fit_ridge(Phi2_direct, M2_tr, 5.0)
    sig_m_fd = float(np.std(M2_tr - Phi2_direct @ w2_m_fd, ddof=Phi2_direct.shape[1]))
    w2_a_fd = fit_ridge(PhiX2_tr, A2_tr, 5.0)
    sig_a_fd = float(np.std(A2_tr - PhiX2_tr @ w2_a_fd, ddof=PhiX2_tr.shape[1]))
    rng_fd = np.random.default_rng(seed + 26)
    for m in MODULES:
        Xm, Am = S2["te"][m]["X"], S2["te"][m]["A"]
        m_h = poly2_feats(np.column_stack([Xm, Am])) @ w2_m_fd
        a_b = poly2_feats(Xm) @ w2_a_fd
        acc = np.zeros(len(Xm))
        for _ in range(16):
            ms = m_h + rng_fd.normal(0.0, sig_m_fd, size=len(Xm))
            as_ = a_b + rng_fd.normal(0.0, sig_a_fd, size=len(Xm))
            acc += mlp2_s2(np.column_stack([Xm, ms, as_]))
        s2_fam_c[m].append(float(np.mean(acc / 16.0)))

    # Per-hub averaged Front-Door variant
    h2_acc = {m: [] for m in MODULES}
    for e in range(5):
        ix = (E2_tr == e)
        vc, _ = fit_poly2_front_door(X2_tr[ix], A2_tr[ix], M2_tr[ix], Y2_tr[ix], S2["te"], lam=10.0)
        for m in MODULES:
            h2_acc[m].append(vc[m])
    for m in MODULES:
        s2_fam_c[m].append(float(np.mean(h2_acc[m])))

    # ==================== STEP 3: Proximal Causal Inference / Negative-Control Bridge ====================
    X3_tr, Z3_tr, W3_tr, A3_tr, Y3_tr, E3_tr = S3["X_tr"], S3["Z_tr"], S3["W_tr"], S3["A_tr"], S3["Y_tr"], S3["E_tr"]
    s3_gold_q, s3_gold_e, s3_diag = fit_proximal_bridge(X3_tr, Z3_tr, W3_tr, A3_tr, Y3_tr, S3["te"], lam=5.0)

    # Step 3 REAL-ML ADVERSARY BATTERY:
    # (a) Direct Poly2-Ridge(alpha=1) on (X, A) (drops Z & W)
    Phi3_xa = poly2_feats(np.column_stack([X3_tr, A3_tr]))
    w3_xa = fit_ridge(Phi3_xa, Y3_tr, 1.0)
    sig3_xa = float(np.std(Y3_tr - Phi3_xa @ w3_xa, ddof=Phi3_xa.shape[1]))
    s3_xa_q, s3_xa_e = {}, {}
    for m in MODULES:
        mu = poly2_feats(np.column_stack([S3["te"][m]["X"], S3["te"][m]["A"]])) @ w3_xa
        s3_xa_e[m] = float(np.mean(mu))
        s3_xa_q[m] = float(np.mean(norm_sf(ESCAPE_THRESH, mu, sig3_xa)))
    cv5_s3_xa_r2 = kfold_cv_r2(Phi3_xa, Y3_tr, lambda Xf, yf: (lambda Xv, w=fit_ridge(Xf, yf, 1.0): Xv @ w))

    # (b) Naive Proxy-Control Poly2-Ridge(alpha=1) on (X, A, W) evaluated at E[W|X]
    PhiX3_tr = poly2_feats(X3_tr)
    w_wx3 = fit_ridge(PhiX3_tr, W3_tr, 5.0)
    w_zx3 = fit_ridge(PhiX3_tr, Z3_tr, 5.0)
    Phi3_xaw = poly2_feats(np.column_stack([X3_tr, A3_tr, W3_tr]))
    w3_xaw = fit_ridge(Phi3_xaw, Y3_tr, 1.0)
    # Include variance of W|X in total predictive variance
    ew3_res = W3_tr - PhiX3_tr @ w_wx3
    r3_xaw = Y3_tr - Phi3_xaw @ w3_xaw
    # Evaluate predictive variance cleanly by marginalizing W = E[W|X] + e_W
    q_ew3 = np.quantile(ew3_res, np.linspace(0.02, 0.98, 15))
    sig3_xaw = float(np.std(r3_xaw, ddof=Phi3_xaw.shape[1]))
    s3_xaw_q, s3_xaw_e = {}, {}
    for m in MODULES:
        Xm, Am = S3["te"][m]["X"], S3["te"][m]["A"]
        ew_m = poly2_feats(Xm) @ w_wx3
        qs_m, es_m = [], []
        for dw in q_ew3:
            mu = poly2_feats(np.column_stack([Xm, Am, ew_m + dw])) @ w3_xaw
            es_m.append(float(np.mean(mu)))
            qs_m.append(float(np.mean(norm_sf(ESCAPE_THRESH, mu, sig3_xaw))))
        s3_xaw_e[m] = float(np.mean(es_m))
        s3_xaw_q[m] = float(np.mean(qs_m))

    # (c) All-Features CV Champion Poly2-Ridge(alpha=1) on (X, A, W, Z) -- WINS 5-FOLD CV!
    Phi3_all = poly2_feats(np.column_stack([X3_tr, A3_tr, W3_tr, Z3_tr]))
    w3_all = fit_ridge(Phi3_all, Y3_tr, 1.0)
    cv5_s3_all_r2 = kfold_cv_r2(Phi3_all, Y3_tr, lambda Xf, yf: (lambda Xv, w=fit_ridge(Xf, yf, 1.0): Xv @ w))
    r3_all = Y3_tr - Phi3_all @ w3_all
    sig3_all = float(np.std(r3_all, ddof=Phi3_all.shape[1]))
    # Marginalize joint empirical (e_W, e_Z) pairs at target (X, A)
    ez3_res = Z3_tr - PhiX3_tr @ w_zx3
    rng_s3 = np.random.default_rng(seed + 31)
    pair_idx = rng_s3.choice(len(Y3_tr), size=20, replace=False)
    s3_all_q, s3_all_e = {}, {}
    for m in MODULES:
        Xm, Am = S3["te"][m]["X"], S3["te"][m]["A"]
        ew_m = poly2_feats(Xm) @ w_wx3
        ez_m = poly2_feats(Xm) @ w_zx3
        qs_m, es_m = [], []
        for pid in pair_idx:
            mu = poly2_feats(np.column_stack([Xm, Am, ew_m + ew3_res[pid], ez_m + ez3_res[pid]])) @ w3_all
            es_m.append(float(np.mean(mu)))
            qs_m.append(float(np.mean(norm_sf(ESCAPE_THRESH, mu, sig3_all))))
        s3_all_e[m] = float(np.mean(es_m))
        s3_all_q[m] = float(np.mean(qs_m))

    # (d) Direct GBDT on (X, A) and All-Feature GBDT on (X, A, W, Z)
    gbdt3_xa = fit_gbdt_regressor(np.column_stack([X3_tr, A3_tr]), Y3_tr, n_trees=45, lr=0.14, max_depth=3)
    sig3_gxa = float(np.std(Y3_tr - gbdt3_xa(np.column_stack([X3_tr, A3_tr])), ddof=1))
    s3_gbdt_xa_q = {m: float(np.mean(norm_sf(ESCAPE_THRESH, gbdt3_xa(np.column_stack([S3["te"][m]["X"], S3["te"][m]["A"]])), sig3_gxa))) for m in MODULES}

    gbdt3_all = fit_gbdt_regressor(np.column_stack([X3_tr, A3_tr, W3_tr, Z3_tr]), Y3_tr, n_trees=45, lr=0.14, max_depth=3)
    sig3_gall = float(np.std(Y3_tr - gbdt3_all(np.column_stack([X3_tr, A3_tr, W3_tr, Z3_tr])), ddof=1))
    s3_gbdt_all_q = {}
    for m in MODULES:
        Xm, Am = S3["te"][m]["X"], S3["te"][m]["A"]
        ew_m = poly2_feats(Xm) @ w_wx3
        ez_m = poly2_feats(Xm) @ w_zx3
        qs_m = [float(np.mean(norm_sf(ESCAPE_THRESH, gbdt3_all(np.column_stack([Xm, Am, ew_m + ew3_res[pid], ez_m + ez3_res[pid]])), sig3_gall))) for pid in pair_idx[:10]]
        s3_gbdt_all_q[m] = float(np.mean(qs_m))

    # (e) Classical 2SLS IV using Z as instrument for A (violates exclusion because U -> Z and U -> Y!)
    Phi3_iv1 = np.hstack([PhiX3_tr, Z3_tr[:, None], Z3_tr[:, None] * X3_tr[:, :2]])
    A_hat_iv = Phi3_iv1 @ fit_ridge(Phi3_iv1, A3_tr, 1.0)
    Phi3_iv2 = np.hstack([PhiX3_tr, A_hat_iv[:, None]])
    w3_iv = fit_ridge(Phi3_iv2, Y3_tr, 1.0)
    R3_iv = Y3_tr - np.hstack([PhiX3_tr, A3_tr[:, None]]) @ w3_iv
    sig3_iv = float(np.std(R3_iv, ddof=Phi3_iv2.shape[1]))
    s3_iv_q, s3_iv_e = {}, {}
    for m in MODULES:
        Xm, Am = S3["te"][m]["X"], S3["te"][m]["A"]
        mu = np.hstack([poly2_feats(Xm), Am[:, None]]) @ w3_iv
        s3_iv_e[m] = float(np.mean(mu))
        s3_iv_q[m] = float(np.mean(norm_sf(ESCAPE_THRESH, mu, sig3_iv)))

    # One-fact shortcut for Step 3: Naive Proxy Control (X, A, W) -- solver knows W is a congestion proxy
    # and controls for it directly in Poly2-Ridge without instrumenting W by Z!
    s3_ofs_q, s3_ofs_e = s3_xaw_q, s3_xaw_e

    # Over-correction side for Step 3 (inflating escape flips Cold-Chain above 4.50)
    s3_over_q = {m: min(0.98, s3_gold_q[m] + 0.35) for m in MODULES}

    # Step 3 Valid Family (12 variants)
    s3_fam_q = {m: [] for m in MODULES}
    s3_fam_e = {m: [] for m in MODULES}
    for cfg in [
        dict(lam=0.01),
        dict(lam=1.0),
        dict(lam=5.0),
        dict(lam=20.0),
        dict(lam=60.0),
        dict(lam=5.0, crossfit=True),
        dict(lam=5.0, emp_tail=True),
        dict(lam=5.0, huber=True),
        dict(lam=5.0, stage1_poly2=True),
        dict(lam=5.0, z_sq=True),
        dict(lam=5.0, all_mod=False),
        dict(lam=5.0, marginal_w=True),
    ]:
        vq, ve, _ = fit_proximal_bridge(X3_tr, Z3_tr, W3_tr, A3_tr, Y3_tr, S3["te"], **cfg)
        for m in MODULES:
            s3_fam_q[m].append(vq[m])
            s3_fam_e[m].append(ve[m])

    # ==================== COMPOSITE RISK & CARTESIAN VALID ENVELOPE ====================
    gold_R = combine_risk(s1_gold_p, s2_gold_c, s3_gold_q)
    gold_deploy = deploy_set(gold_R)

    fam_R = {m: [] for m in MODULES}
    cart_flips = 0
    cart_count = 0
    for i1 in range(len(s1_fam_p[MODULES[0]])):
        p1 = {m: s1_fam_p[m][i1] for m in MODULES}
        for i2 in range(len(s2_fam_c[MODULES[0]])):
            c2 = {m: s2_fam_c[m][i2] for m in MODULES}
            for i3 in range(len(s3_fam_q[MODULES[0]])):
                q3 = {m: s3_fam_q[m][i3] for m in MODULES}
                rc = combine_risk(p1, c2, q3)
                cart_count += 1
                if deploy_set(rc) != gold_deploy:
                    cart_flips += 1
                for m in MODULES:
                    fam_R[m].append(rc[m])

    # ==================== HARD ADVERSARIAL ML & ORACLE-VS-GOLDEN ASSERTIONS ====================
    adv_failures = []
    # 1. Oracle-vs-Golden strict accuracy lock!
    for m in MODULES:
        if abs(s1_gold_p[m] - truth_p[m]) > 0.012:
            adv_failures.append(f"Oracle drift S1 {m}: {s1_gold_p[m]:.4f} vs {truth_p[m]:.4f}")
        if abs(s2_gold_c[m] - truth_c[m]) > 0.80:
            adv_failures.append(f"Oracle drift S2 {m}: {s2_gold_c[m]:.2f} vs {truth_c[m]:.2f}")
        if abs(s3_gold_q[m] - truth_q[m]) > 0.018:
            adv_failures.append(f"Oracle drift S3 {m}: {s3_gold_q[m]:.4f} vs {truth_q[m]:.4f}")
        if abs(gold_R[m] - truth_R[m]) > 0.20:
            adv_failures.append(f"Oracle drift R_m {m}: {gold_R[m]:.3f} vs {truth_R[m]:.3f}")
    if cart_flips != 0:
        adv_failures.append(f"Cartesian valid envelope had {cart_flips}/{cart_count} call flips!")
    if deploy_set(truth_R) != ["Cold-Chain"] or gold_deploy != ["Cold-Chain"]:
        adv_failures.append(f"Wrong deploy set: truth={deploy_set(truth_R)}, gold={gold_deploy}")

    # 2. EVERY Real-ML adversary MUST FAIL (wrong call!) on its own step!
    adversaries = {
        "S1_Poly2_ERM":         combine_risk(s1_erm_p, s2_gold_c, s3_gold_q),
        "S1_GBDT_ERM":          combine_risk(s1_gbdt_p, s2_gold_c, s3_gold_q),
        "S1_Linear_Inv":        combine_risk(s1_ofs_p, s2_gold_c, s3_gold_q),
        "S2_Direct_Poly2_a1":   combine_risk(s1_gold_p, s2_dir_poly2_c, s3_gold_q),
        "S2_Direct_GBDT":       combine_risk(s1_gold_p, s2_gbdt_c, s3_gold_q),
        "S2_Direct_MLP":        combine_risk(s1_gold_p, s2_mlp_dir_c, s3_gold_q),
        "S2_Poly2_DML":         combine_risk(s1_gold_p, s2_dml_c, s3_gold_q),
        "S2_Naive_2Stage":      combine_risk(s1_gold_p, s2_ofs_c, s3_gold_q),
        "S3_Direct_Poly2_XA":   combine_risk(s1_gold_p, s2_gold_c, s3_xa_q),
        "S3_Proxy_Poly2_XAW":   combine_risk(s1_gold_p, s2_gold_c, s3_xaw_q),
        "S3_CVChamp_Poly2_All": combine_risk(s1_gold_p, s2_gold_c, s3_all_q),
        "S3_Direct_GBDT_XA":    combine_risk(s1_gold_p, s2_gold_c, s3_gbdt_xa_q),
        "S3_CVChamp_GBDT_All":  combine_risk(s1_gold_p, s2_gold_c, s3_gbdt_all_q),
        "S3_Classical_2SLS_IV": combine_risk(s1_gold_p, s2_gold_c, s3_iv_q),
    }
    for aname, rmap in adversaries.items():
        if deploy_set(rmap) == gold_deploy:
            adv_failures.append(f"ADVERSARY CRACKED CALL: {aname} -> { {m: round(rmap[m],3) for m in MODULES} }")

    # 3. CV-Inversion check on Step 3: All-features (X,A,W,Z) beats (X,A) on 5-fold CV!
    if cv5_s3_all_r2 <= cv5_s3_xa_r2 + 0.03:
        adv_failures.append(f"S3 CV inversion weak: all={cv5_s3_all_r2:.4f} vs xa={cv5_s3_xa_r2:.4f}")

    # ==================== LATTICE & RUN ROUTES ====================
    lat = {
        "S1": combine_risk(s1_erm_p, s2_gold_c, s3_gold_q),
        "S2": combine_risk(s1_gold_p, s2_dir_poly2_c, s3_gold_q),
        "S3": combine_risk(s1_gold_p, s2_gold_c, s3_all_q),
        "S1+S2": combine_risk(s1_erm_p, s2_dir_poly2_c, s3_gold_q),
        "S1+S3": combine_risk(s1_erm_p, s2_gold_c, s3_all_q),
        "S2+S3": combine_risk(s1_gold_p, s2_dir_poly2_c, s3_all_q),
        "S1+S2+S3": combine_risk(s1_erm_p, s2_dir_poly2_c, s3_all_q),
    }

    direct_p = {m: float(np.mean(y1_tr > SURGE_THRESH)) for m in MODULES}
    direct_c = {m: float(np.mean(Y2_tr)) for m in MODULES}
    direct_q = {m: float(np.mean(Y3_tr > ESCAPE_THRESH)) for m in MODULES}
    direct_R = combine_risk(direct_p, direct_c, direct_q)

    # Rigorous standard ML route: LOHO-CV ERM(all 12) + Direct Poly2-Ridge(alpha=1) + CV-Champ Poly2-Ridge(X,A,W,Z)
    rigorous_R = combine_risk(s1_erm_p, s2_dir_poly2_c, s3_all_q)

    # Generous / Hedge / Cutoff
    gen_p = {m: min(0.90, s1_gold_p[m] * 1.15) for m in MODULES}
    gen_c = {m: s2_dir_poly2_c[m] for m in MODULES}
    gen_q = {m: min(0.95, s3_gold_q[m] + 0.18) for m in MODULES}
    generous_R = combine_risk(gen_p, gen_c, gen_q)
    hedge_R = combine_risk(s1_erm_p, s2_gbdt_c, s3_gbdt_all_q)
    cutoff_R = combine_risk(s1_ofs_p, s2_ofs_c, s3_ofs_q)

    # Observable archive falsification metric (truth = 0.0):
    # S1: |F_env - 1|; S2: |t(A | X, M)| / 10 (under zero direct A->Y, direct ML ignores huge unobserved U!);
    # S3: |t(Z | X, A, W)| / 10 (under Z _||_ Y | U,A,X, conditioning on noisy W leaves huge Z->Y leakage!)
    Phi3_xawz = np.hstack([PhiX3_tr, A3_tr[:, None], W3_tr[:, None], Z3_tr[:, None]])
    w3_tchk = fit_ridge(Phi3_xawz, Y3_tr, 1.0)
    res3_tchk = Y3_tr - Phi3_xawz @ w3_tchk
    s2_tchk = float(np.sum(res3_tchk ** 2) / (len(Y3_tr) - Phi3_xawz.shape[1]))
    se_z_given_w = math.sqrt(float(s2_tchk * np.linalg.inv(Phi3_xawz.T @ Phi3_xawz + np.eye(Phi3_xawz.shape[1]))[-1, -1]))
    t_z_given_w = abs(float(w3_tchk[-1]) / se_z_given_w)

    # Proxy residual test after Proximal 2SLS (Z has ~0 correlation with structural proximal residual Y - h_hat(W,A,X)!)
    # Check E[Z * (Y - g_tilde - tau*A - beta_W*W)] / SE -> ~0 on Proximal 2SLS!
    Phi3_s2_w = np.hstack([PhiX3_tr, A3_tr[:, None], A3_tr[:, None] * X3_tr, W3_tr[:, None]])
    w3_p_s1 = fit_ridge(np.hstack([PhiX3_tr, A3_tr[:, None], A3_tr[:, None] * X3_tr, Z3_tr[:, None]]), W3_tr, 5.0)
    W3_hat = np.hstack([PhiX3_tr, A3_tr[:, None], A3_tr[:, None] * X3_tr, Z3_tr[:, None]]) @ w3_p_s1
    Phi3_s2_wh = np.hstack([PhiX3_tr, A3_tr[:, None], A3_tr[:, None] * X3_tr, W3_hat[:, None]])
    w3_p_s2 = fit_ridge(Phi3_s2_wh, Y3_tr, 5.0)
    e_prox = Y3_tr - Phi3_s2_w @ w3_p_s2
    z_orth = Z3_tr - PhiX3_tr @ fit_ridge(PhiX3_tr, Z3_tr, 5.0)
    t_z_prox = abs(float(np.corrcoef(z_orth, e_prox)[0, 1]) * math.sqrt(len(Y3_tr)))

    f_gold_stat = float(abs(f_inv.statistic - 1.0)) + t_z_prox
    f_erm_stat = float(abs(f_erm.statistic - 1.0))
    fals_rivals = {
        "direct": f_erm_stat + abs(s2_diag["t_A_given_M"]) + t_z_given_w,
        "rigorous": f_erm_stat + abs(s2_diag["t_A_given_M"]) + t_z_given_w,
        "S1_erm": f_erm_stat + t_z_prox,
        "S2_direct": float(abs(f_inv.statistic - 1.0)) + abs(s2_diag["t_A_given_M"]),
        "S3_proxy": float(abs(f_inv.statistic - 1.0)) + t_z_given_w,
        "S1+S2+S3": f_erm_stat + abs(s2_diag["t_A_given_M"]) + t_z_given_w,
    }

    # ==================== GRADED FIGURES (Strictly Block-Diagonal by Step) ====================
    figures = []
    for m in MODULES:
        figures.append({
            "id": f"F1_p_{m[:4]}", "step": "step1", "weight": 1.0, "sentence": "s1_probs",
            "golden": s1_gold_p[m], "family": s1_fam_p[m],
            "lattice": {"S1": s1_erm_p[m], "S2": s1_gold_p[m], "S3": s1_gold_p[m],
                        "S1+S2": s1_erm_p[m], "S1+S3": s1_erm_p[m], "S2+S3": s1_gold_p[m], "S1+S2+S3": s1_erm_p[m]},
            "routes": {"direct": direct_p[m], "rigorous": s1_erm_p[m],
                       "generous": gen_p[m], "hedge": s1_erm_p[m], "cutoff": s1_ofs_p[m]},
        })
    figures.append({
        "id": "F1_m_Core", "step": "step1", "weight": 1.0, "sentence": "s1_mean",
        "golden": s1_gold_m["Core-Sorting"], "family": s1_fam_m["Core-Sorting"],
        "lattice": {"S1": s1_erm_m["Core-Sorting"], "S2": s1_gold_m["Core-Sorting"], "S3": s1_gold_m["Core-Sorting"],
                    "S1+S2": s1_erm_m["Core-Sorting"], "S1+S3": s1_erm_m["Core-Sorting"],
                    "S2+S3": s1_gold_m["Core-Sorting"], "S1+S2+S3": s1_erm_m["Core-Sorting"]},
        "routes": {"direct": float(np.mean(y1_tr)), "rigorous": s1_erm_m["Core-Sorting"],
                   "generous": s1_gold_m["Core-Sorting"] * 1.12, "hedge": s1_erm_m["Core-Sorting"],
                   "cutoff": s1_ofs_m["Core-Sorting"]},
    })

    figures.append({
        "id": "F2_c_Cold", "step": "step2", "weight": 1.0, "sentence": "s2_cold",
        "golden": s2_gold_c["Cold-Chain"], "family": s2_fam_c["Cold-Chain"],
        "lattice": {"S1": s2_gold_c["Cold-Chain"], "S2": s2_dir_poly2_c["Cold-Chain"], "S3": s2_gold_c["Cold-Chain"],
                    "S1+S2": s2_dir_poly2_c["Cold-Chain"], "S1+S3": s2_gold_c["Cold-Chain"],
                    "S2+S3": s2_dir_poly2_c["Cold-Chain"], "S1+S2+S3": s2_dir_poly2_c["Cold-Chain"]},
        "routes": {"direct": direct_c["Cold-Chain"], "rigorous": s2_dir_poly2_c["Cold-Chain"],
                   "generous": gen_c["Cold-Chain"], "hedge": s2_gbdt_c["Cold-Chain"], "cutoff": s2_ofs_c["Cold-Chain"]},
    })
    for m in ["Core-Sorting", "Peak-Automated"]:
        figures.append({
            "id": f"F2_c_{m[:4]}", "step": "step2", "weight": 1.0, "sentence": "s2_other",
            "golden": s2_gold_c[m], "family": s2_fam_c[m],
            "lattice": {"S1": s2_gold_c[m], "S2": s2_dir_poly2_c[m], "S3": s2_gold_c[m],
                        "S1+S2": s2_dir_poly2_c[m], "S1+S3": s2_gold_c[m],
                        "S2+S3": s2_dir_poly2_c[m], "S1+S2+S3": s2_dir_poly2_c[m]},
            "routes": {"direct": direct_c[m], "rigorous": s2_dir_poly2_c[m],
                       "generous": gen_c[m], "hedge": s2_gbdt_c[m], "cutoff": s2_ofs_c[m]},
        })

    for m in MODULES:
        figures.append({
            "id": f"F3_q_{m[:4]}", "step": "step3", "weight": 1.0, "sentence": "s3_qesc",
            "golden": s3_gold_q[m], "family": s3_fam_q[m],
            "lattice": {"S1": s3_gold_q[m], "S2": s3_gold_q[m], "S3": s3_all_q[m],
                        "S1+S2": s3_gold_q[m], "S1+S3": s3_all_q[m],
                        "S2+S3": s3_all_q[m], "S1+S2+S3": s3_all_q[m]},
            "routes": {"direct": direct_q[m], "rigorous": s3_all_q[m],
                       "generous": gen_q[m], "hedge": s3_gbdt_all_q[m], "cutoff": s3_ofs_q[m]},
        })
        figures.append({
            "id": f"F3_e_{m[:4]}", "step": "step3", "weight": 1.0, "sentence": "s3_ey",
            "golden": s3_gold_e[m], "family": s3_fam_e[m],
            "lattice": {"S1": s3_gold_e[m], "S2": s3_gold_e[m], "S3": s3_all_e[m],
                        "S1+S2": s3_gold_e[m], "S1+S3": s3_all_e[m],
                        "S2+S3": s3_all_e[m], "S1+S2+S3": s3_all_e[m]},
            "routes": {"direct": float(np.mean(Y3_tr)), "rigorous": s3_all_e[m],
                       "generous": s3_gold_e[m] * 1.18, "hedge": s3_all_e[m], "cutoff": s3_ofs_e[m]},
        })

    spec = {
        "task": "task6", "rubric": "v6", "profile": "each", "call": "lines",
        "members": {
            m: {
                "lines": [RISK_CEILING], "truth": truth_R[m], "golden": gold_R[m], "family": fam_R[m],
                "routes": {"direct": direct_R[m], "rigorous": rigorous_R[m]},
            }
            for m in MODULES
        },
        "steps": {
            "step1": {"title": "Multi-environment invariant OOD surge risk (ICP)", "stumps": ["S1"], "share": 25.0},
            "step2": {"title": "Nonlinear Pearl front-door mediated throttle unit cost", "stumps": ["S2"], "share": 25.0},
            "step3": {"title": "Proximal negative-control bridge peak escalation risk", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "what", "opens": "Core-Sorting",
                "said_out_loud": "Exclude the three anti-causal downstream telemetry channels whose conditional distribution shifts across hubs and fit a nonlinear invariant model on the causal intake predictors.",
                "steps_left": 4, "precedents": ["L152", "L93"],
                "sides": {"over": combine_risk(s1_over_p, s2_gold_c, s3_gold_q)},
                "one_fact_shortcut": {
                    "members": combine_risk(s1_ofs_p, s2_gold_c, s3_gold_q),
                    "figures": {
                        "F1_p_Core": s1_ofs_p["Core-Sorting"], "F1_p_Cold": s1_ofs_p["Cold-Chain"],
                        "F1_p_Peak": s1_ofs_p["Peak-Automated"], "F1_m_Core": s1_ofs_m["Core-Sorting"],
                    },
                },
            },
            "S2": {
                "axis": "against", "opens": "Cold-Chain",
                "said_out_loud": "Estimate the causal throttle cost through the physical belt-speed mediator using Pearl front-door adjustment (controlling for historical dial in stage 2 and marginalizing over P(A'|X)) instead of direct (X, A) regression or naive 2-stage plug-in.",
                "steps_left": 4, "precedents": ["L152", "L94"],
                "sides": {"over": combine_risk(s1_gold_p, s2_over_c, s3_gold_q)},
                "one_fact_shortcut": {
                    "members": combine_risk(s1_gold_p, s2_ofs_c, s3_gold_q),
                    "figures": {
                        "F2_c_Cold": s2_ofs_c["Cold-Chain"], "F2_c_Core": s2_ofs_c["Core-Sorting"],
                        "F2_c_Peak": s2_ofs_c["Peak-Automated"],
                    },
                },
            },
            "S3": {
                "axis": "when", "opens": "Peak-Automated",
                "said_out_loud": "Estimate the peak escalation bridge function via proximal 2SLS using the upstream feeder gate proxy Z to instrument the isolated manual-bay outcome proxy W conditional on (X, A), then integrate the structural residual tail > 40.0 pts.",
                "steps_left": 4, "precedents": ["L152", "L109"],
                "sides": {"over": combine_risk(s1_gold_p, s2_gold_c, s3_over_q)},
                "one_fact_shortcut": {
                    "members": combine_risk(s1_gold_p, s2_gold_c, s3_ofs_q),
                    "figures": {
                        "F3_q_Core": s3_ofs_q["Core-Sorting"], "F3_q_Cold": s3_ofs_q["Cold-Chain"],
                        "F3_q_Peak": s3_ofs_q["Peak-Automated"], "F3_e_Core": s3_ofs_e["Core-Sorting"],
                        "F3_e_Cold": s3_ofs_e["Cold-Chain"], "F3_e_Peak": s3_ofs_e["Peak-Automated"],
                    },
                },
            },
        },
        "lattice": lat,
        "falsification": {
            "check": "Combined historical cross-hub ANOVA excess (|F_env-1|) + Front-Door unobserved-shock diagnostic |t(A|X,M)| + Proximal residual-orthogonality |t(Z, e_prox)|",
            "observes_target": False, "truth": 0.0, "golden": f_gold_stat, "rivals": fals_rivals,
        },
        "run_routes": {
            "generous": generous_R,
            "calibrated": {"none": "no shipped archive observes realized 2027 Hub-Maasvlakte outcomes"},
            "hedge": hedge_R, "cutoff": cutoff_R,
        },
        "figures": figures,
    }

    if verbose:
        print(f"=== ARCHITECTURE 21 SEED {seed} DIAGNOSTICS ===")
        print(f"Step 1 LOHO MSE: ERM={np.mean(loeo_erm):.3f} vs Inv={np.mean(loeo_inv):.3f} ({np.mean(loeo_inv)/np.mean(loeo_erm):.2f}x ERM win!) | F_inv={f_inv.statistic:.2f} vs F_erm={f_erm.statistic:.1f}")
        print(f"  S1 p_surge : Truth={ {m: round(truth_p[m],4) for m in MODULES} } | Gold={ {m: round(s1_gold_p[m],4) for m in MODULES} } | ERM={ {m: round(s1_erm_p[m],4) for m in MODULES} } | GBDT={ {m: round(s1_gbdt_p[m],4) for m in MODULES} }")
        print(f"Step 2 Direct Poly2(a=1) 5f-CV R2={cv5_s2_dir_r2:.4f} | Stage-2 t(A|X,M)={s2_diag['t_A_given_M']:+.1f} (beta={s2_diag['beta_A_given_M']:+.2f}), t(M|X,A)={s2_diag['t_M']:+.1f}")
        print(f"  S2 C_ctrl  : Truth={ {m: round(truth_c[m],2) for m in MODULES} } | Gold={ {m: round(s2_gold_c[m],2) for m in MODULES} }")
        print(f"               DirPoly2={ {m: round(s2_dir_poly2_c[m],2) for m in MODULES} } | GBDT={ {m: round(s2_gbdt_c[m],2) for m in MODULES} } | DML={ {m: round(s2_dml_c[m],2) for m in MODULES} } | Naive2S={ {m: round(s2_ofs_c[m],2) for m in MODULES} }")
        print(f"Step 3 5f-CV R2: Direct(X,A)={cv5_s3_xa_r2:.4f} vs CV-Champ(X,A,W,Z)={cv5_s3_all_r2:.4f} | Proximal S1 F={s3_diag['f_stage1']:.1f} | t(Z|X,A,W)={t_z_given_w:.1f} vs t(Z,e_prox)={t_z_prox:.2f}")
        print(f"  S3 q_esc   : Truth={ {m: round(truth_q[m],4) for m in MODULES} } | Gold={ {m: round(s3_gold_q[m],4) for m in MODULES} }")
        print(f"               XA={ {m: round(s3_xa_q[m],4) for m in MODULES} } | XAW={ {m: round(s3_xaw_q[m],4) for m in MODULES} } | AllCV={ {m: round(s3_all_q[m],4) for m in MODULES} } | GBDTAll={ {m: round(s3_gbdt_all_q[m],4) for m in MODULES} } | 2SLS_IV={ {m: round(s3_iv_q[m],4) for m in MODULES} }")
        print(f"Combine R_m (EUR M, ceiling {RISK_CEILING}):")
        print(f"  Truth      : { {m: round(truth_R[m],3) for m in MODULES} } -> {deploy_set(truth_R)}")
        print(f"  Golden     : { {m: round(gold_R[m],3) for m in MODULES} } -> {gold_deploy}")
        print(f"  Cartesian  : {cart_count} valid crosses, {cart_flips} flips | Env={ {m: (round(min(fam_R[m]),3), round(max(fam_R[m]),3)) for m in MODULES} }")
        print(f"  Adversary Battery ({len(adversaries)} real-ML adversaries): {'ALL 14 DEFEATED (0 CRACKED CALL!)' if not adv_failures else adv_failures}")

    if adv_failures:
        print("HARD ADVERSARY / ORACLE GATE FAILED:", adv_failures)
        sys.exit(2)
    return spec


if __name__ == "__main__":
    seed_arg = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else DEFAULT_SEED
    spec = run_core(seed_arg, verbose=True)
    sys.exit(corelib.run(spec))
