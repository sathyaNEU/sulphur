#!/usr/bin/env python3
"""task6/generator/core.py -- Architecture 22 Core Proof & Adversarial ML Gate.

World: Waalkade Datatechniek B.V. (Netherlands, Eindhoven / Hub-Maasvlakte Rotterdam, EUR, as-of 2026-12-31).
Decision: Vortex-ML v4.0 2027 Production Release Certification across 3 modules
  (Core-Sorting, Cold-Chain, Peak-Automated) against the EUR 4.50M/yr MRGC-2027 risk ceiling.
  R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + 3.60 * q_esc,m).
  Deploy strictly below EUR 4.50M/yr; Hold at or above EUR 4.50M/yr.

Three independent, zero-prose-telegraphing, asymptotically CV-inverted statistical-learning steps
(ALL 3 defeat Poly2-Ridge, GBDT, MLP, LogisticRegression, Hub-FE averaging, Covariate-Shift IWERM/DR,
Linear Mixed Models / Gaussian Copulas, Exact 1D Heavy-Tail Marginals, AND Heteroskedastic Independent-Lane
models EVEN AS N -> infinity):

  - Step 1 (L152 / L154 proven 2-for-2 frontier winner): Multi-Environment Anti-Causal OOD Shift (ICP).
      All-12 ERM crushes 5-fold & LOHO CV by >4x while all 1D Maasvlakte marginals match history,
      yet collapses p_surge by -9 to -14 pp; cross-hub conditional invariance + unlabelled target shift
      isolate the 4 invariant causal intake predictors.

  - Step 2 (NEW VIRGIN -- Multi-Environment Latent-Regime Prior Shift, Zero Extra Columns):
      Five historical hubs mix two unlabelled latent operating regimes whose multivariate feature
      covariance matrices (matched 1D N(0,1) marginals!) and conditional cost regression surfaces stay
      invariant while only latent regime prevalence pi_e shifts across hubs and onto Hub-Maasvlakte.
      Because feature regimes overlap, pooled Poly2/GBDT/MLP, hub-FE averaging, covariate-shift
      IWERM/DR, AND EVEN THE INFINITE-SAMPLE TRAINING BAYES REGRESSOR E_tr[Y|X] all suffer >= +18 EUR
      asymptotic bias on Cold-Chain (flipping Cold-Chain to Hold!), while multi-environment joint EM
      and unsupervised X-GMM + 5-hub moment regression recover exact oracle C_ctrl,m within +/- EUR 0.5.

  - Step 3 (NEW VIRGIN -- Zero-Correlation Covariate-Gated Shared-Volatility Tail-Dependence Copula,
      Parallel-Bank Scaling K_hist = 5 -> K_targ = 12):
      Historical 5-lane peak windows carry a covariate-gated window-level multiplicative shared-volatility
      scale mixture (calm vs turbulent). Cross-lane residuals exhibit ZERO Pearson correlation, ZERO
      Spearman correlation, and ZERO Linear Mixed Model ICC, yet strong |e| and e^2 dependence and 5-lane
      joint exceedance far above independence. Scaling to 12-lane Hub-Maasvlakte windows (>= 6 of 12
      simultaneous breaches of |lane_deviation_pts| > 32.0), independent Gaussian, exact 1D heavy-tail,
      direct 1-lane Logit/GBDT/MLP + Poisson-Binomial, Gaussian copula/LMM, heteroskedastic independent-lane
      Gaussian, AND unconditional scale EM (ignoring window covariates) ALL collapse q_esc and flip
      Peak-Automated / Core-Sorting to Deploy; covariate-gated shared-volatility EM & two-stage window-RMS
      models match historical 5-lane joint exceedance and nail exact oracle 12-lane q_esc.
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

DEFAULT_SEED = 62201
MODULES = ["Core-Sorting", "Cold-Chain", "Peak-Automated"]
VOLUMES = {"Core-Sorting": 168_000, "Cold-Chain": 295_000, "Peak-Automated": 182_000}
RISK_CEILING = 4.50
SURGE_THRESH = 38.0
DEV_THRESH = 32.0
ALPHA_CASC = 3.60
K_HIST = 5
K_TARG = 12
K_MIN = 6


# ------------------------------------------------------------------ Vectorized ML primitives
def norm_sf(x, mu, sig):
    z = (np.asarray(x, dtype=float) - np.asarray(mu, dtype=float)) / (np.asarray(sig, dtype=float) * math.sqrt(2.0))
    return 0.5 * special.erfc(z)


def norm_twosided_sf(tau, mu, sig):
    m = np.asarray(mu, dtype=float)
    s = np.asarray(sig, dtype=float) * math.sqrt(2.0)
    return 0.5 * special.erfc((tau - m) / s) + 0.5 * special.erfc((tau + m) / s)


def poiss_bin_ge(p_mat, k_req):
    """Exact Poisson-Binomial P(sum_{k=1}^K B_k >= k_req) for row-wise probabilities p_mat (N, K)."""
    n, k_tot = p_mat.shape
    dp = np.zeros((n, k_tot + 1), dtype=float)
    dp[:, 0] = 1.0
    for k in range(k_tot):
        pk = p_mat[:, k:k + 1]
        dn = np.zeros_like(dp)
        dn[:, 0] = dp[:, 0] * (1.0 - pk[:, 0])
        dn[:, 1:] = dp[:, 1:] * (1.0 - pk) + dp[:, :-1] * pk
        dp = dn
    return np.sum(dp[:, k_req:], axis=1)


def poly2_feats(X):
    n, d = X.shape
    cols = [np.ones((n, 1)), X]
    for i in range(d):
        for j in range(i, d):
            cols.append((X[:, i] * X[:, j])[:, None])
    return np.hstack(cols)


def fit_ridge(Phi, y, lam, w=None):
    p = Phi.shape[1]
    pen = lam * np.eye(p)
    pen[0, 0] = 0.0
    if w is None:
        return np.linalg.solve(Phi.T @ Phi + pen, Phi.T @ y)
    Phi_w = Phi * w[:, None]
    return np.linalg.solve(Phi_w.T @ Phi + pen, Phi_w.T @ y)


def fit_huber(Phi, y, lam=5.0, delta=1.35, n_iter=20, w=None):
    base_w = np.ones(len(y), dtype=float) if w is None else np.asarray(w, dtype=float)
    beta = fit_ridge(Phi, y, lam, w=base_w)
    for _ in range(n_iter):
        r = y - Phi @ beta
        abs_r = np.abs(r)
        wt = base_w * np.where(abs_r <= delta, 1.0, delta / np.maximum(abs_r, 1e-12))
        beta = fit_ridge(Phi, y, lam, w=wt)
    return beta


def fit_logit(Phi, y, lam=2.0, maxiter=250):
    p = Phi.shape[1]
    pen = np.full(p, lam, dtype=float)
    pen[0] = 0.0

    def lg(w):
        z = np.clip(Phi @ w, -30.0, 30.0)
        pr = special.expit(z)
        loss = float(np.sum(np.logaddexp(0.0, z) - y * z)) + 0.5 * float(np.sum(pen * w * w))
        grad = Phi.T @ (pr - y) + pen * w
        return loss, grad

    return optimize.minimize(lg, np.zeros(p), method="L-BFGS-B", jac=True, options={"maxiter": maxiter}).x


def fit_tanh_mlp(X, y, hidden=24, l2=1e-4, seed=0, maxiter=140, w=None):
    rng = np.random.default_rng(seed)
    n, d = X.shape
    wt = np.full(n, 1.0 / n) if w is None else (np.asarray(w, dtype=float) / float(np.sum(w)))
    mu_x = X.mean(axis=0)
    sd_x = np.where(X.std(axis=0) > 1e-8, X.std(axis=0), 1.0)
    Xs = (X - mu_x) / sd_x
    mu_y = float(np.sum(wt * y))
    sd_y = float(math.sqrt(max(float(np.sum(wt * (y - mu_y) ** 2)), 1e-8)))
    ys = (y - mu_y) / sd_y

    s1 = d * hidden
    s2 = s1 + hidden
    s3 = s2 + hidden
    theta0 = np.concatenate([
        rng.normal(0.0, 0.5 / math.sqrt(d), size=s1),
        np.zeros(hidden),
        rng.normal(0.0, 0.4 / math.sqrt(hidden), size=hidden),
        [0.0],
    ])

    def loss_grad(th):
        W1 = th[:s1].reshape(d, hidden)
        b1 = th[s1:s2]
        W2 = th[s2:s3]
        b2 = th[s3]
        H = np.tanh(Xs @ W1 + b1)
        pred = H @ W2 + b2
        diff = pred - ys
        loss = 0.5 * float(np.sum(wt * (diff ** 2))) + 0.5 * l2 * float(np.sum(W1 ** 2) + np.sum(W2 ** 2))
        gp = wt * diff
        gW2 = H.T @ gp + l2 * W2
        gb2 = float(np.sum(gp))
        gH = np.outer(gp, W2) * (1.0 - H ** 2)
        gW1 = Xs.T @ gH + l2 * W1
        gb1 = np.sum(gH, axis=0)
        return loss, np.concatenate([gW1.ravel(), gb1, gW2, [gb2]])

    th = optimize.minimize(loss_grad, theta0, method="L-BFGS-B", jac=True, options={"maxiter": maxiter}).x
    W1 = th[:s1].reshape(d, hidden)
    b1 = th[s1:s2]
    W2 = th[s2:s3]
    b2 = th[s3]
    return lambda X_new: mu_y + sd_y * (np.tanh(((X_new - mu_x) / sd_x) @ W1 + b1) @ W2 + b2)


def fit_tanh_mlp_cls(X, y, hidden=20, l2=1e-3, seed=0, maxiter=140):
    rng = np.random.default_rng(seed)
    n, d = X.shape
    mu_x = X.mean(axis=0)
    sd_x = np.where(X.std(axis=0) > 1e-8, X.std(axis=0), 1.0)
    Xs = (X - mu_x) / sd_x
    p0 = float(np.clip(np.mean(y), 1e-4, 1.0 - 1e-4))
    s1 = d * hidden
    s2 = s1 + hidden
    s3 = s2 + hidden
    theta0 = np.concatenate([
        rng.normal(0.0, 0.5 / math.sqrt(d), size=s1),
        np.zeros(hidden),
        rng.normal(0.0, 0.4 / math.sqrt(hidden), size=hidden),
        [math.log(p0 / (1.0 - p0))],
    ])

    def loss_grad(th):
        W1 = th[:s1].reshape(d, hidden)
        b1 = th[s1:s2]
        W2 = th[s2:s3]
        b2 = th[s3]
        H = np.tanh(Xs @ W1 + b1)
        z = np.clip(H @ W2 + b2, -25.0, 25.0)
        pr = special.expit(z)
        loss = float(np.mean(np.logaddexp(0.0, z) - y * z)) + 0.5 * l2 * float(np.sum(W1 ** 2) + np.sum(W2 ** 2))
        gp = (pr - y) / n
        gW2 = H.T @ gp + l2 * W2
        gb2 = float(np.sum(gp))
        gH = np.outer(gp, W2) * (1.0 - H ** 2)
        gW1 = Xs.T @ gH + l2 * W1
        gb1 = np.sum(gH, axis=0)
        return loss, np.concatenate([gW1.ravel(), gb1, gW2, [gb2]])

    th = optimize.minimize(loss_grad, theta0, method="L-BFGS-B", jac=True, options={"maxiter": maxiter}).x
    W1 = th[:s1].reshape(d, hidden)
    b1 = th[s1:s2]
    W2 = th[s2:s3]
    b2 = th[s3]
    return lambda X_new: special.expit(np.clip(np.tanh(((X_new - mu_x) / sd_x) @ W1 + b1) @ W2 + b2, -25.0, 25.0))


def fit_gbdt_regressor(X, y, n_trees=45, lr=0.14, max_depth=3, n_bins=12, w=None):
    """Fast pure-numpy Gradient Boosted Regression Trees adversary."""
    n, d = X.shape
    wt = np.ones(n, dtype=float) if w is None else np.asarray(w, dtype=float)
    base = float(np.sum(wt * y) / np.sum(wt))
    pred = np.full(n, base, dtype=float)
    thresholds = [np.unique(np.quantile(X[:, j], np.linspace(0.1, 0.9, n_bins))) for j in range(d)]

    def build_node(idx, r, depth):
        w_i = wt[idx]
        ws = float(np.sum(w_i))
        val = float(np.sum(w_i * r[idx]) / ws) if ws > 1e-12 else 0.0
        if depth == 0 or len(idx) < 40:
            return ("leaf", val)
        sub_r = r[idx]
        tot_s = float(np.sum(w_i * sub_r))
        base_score = (tot_s * tot_s) / max(ws, 1e-12)
        best_gain = 1e-6
        best_split = None
        for j in range(d):
            xj = X[idx, j]
            for thr in thresholds[j]:
                mask = xj <= thr
                nl = int(np.sum(mask))
                if nl < 20 or len(idx) - nl < 20:
                    continue
                wl = float(np.sum(w_i[mask]))
                wr = ws - wl
                if wl < 1e-9 or wr < 1e-9:
                    continue
                sl = float(np.sum(w_i[mask] * sub_r[mask]))
                sr = tot_s - sl
                gain = (sl * sl) / wl + (sr * sr) / wr - base_score
                if gain > best_gain:
                    best_gain = gain
                    best_split = (j, float(thr))
        if best_split is None:
            return ("leaf", val)
        j, thr = best_split
        mask = X[idx, j] <= thr
        return ("split", j, thr, build_node(idx[mask], r, depth - 1), build_node(idx[~mask], r, depth - 1))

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
        tr = build_node(all_idx, y - pred, max_depth)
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
        oof[iv] = fit_fn(X[it], y[it])(X[iv])
    return float(1.0 - np.var(y - oof) / np.var(y))


# ------------------------------------------------------------------ World & Data Generation
def generate_world(seed=DEFAULT_SEED):
    rng = np.random.default_rng(seed)

    # =================== STEP 1: Multi-Environment Anti-Causal OOD Shift (L152 / L154) ===================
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

    # =================== STEP 2: Multi-Hub Latent-Regime Prior Shift (Zero Extra Columns!) ===================
    # N = 24,000 historical rows (4,800 per hub across 5 hubs), P = 8 standardized features (f01..f08)
    # Two unlabelled latent operating regimes Z in {0, 1}:
    #   diag(S0) = diag(S1) = 1 -> IDENTICAL 1D N(0,1) marginals across all 8 features & all hubs/modules!
    #   S0 has +rho2 on pairs (0,1),(2,3),(4,5); S1 has -rho2 on pairs (0,1),(2,3),(4,5).
    #   Invariance: P(X, Y | Z=z) is identical across all 5 hubs and Hub-Maasvlakte; only pi_e = P_e(Z=1) shifts!
    d2 = 8
    rho2 = 0.48
    S0 = np.eye(d2)
    S1 = np.eye(d2)
    for k in range(3):
        S0[2 * k, 2 * k + 1] = S0[2 * k + 1, 2 * k] = rho2
        S1[2 * k, 2 * k + 1] = S1[2 * k + 1, 2 * k] = -rho2

    def mu2_0(Xm):
        return (
            48.0
            + 3.0 * Xm[:, 0] - 2.6 * Xm[:, 1]
            + 2.2 * Xm[:, 2] - 1.9 * Xm[:, 3]
            + 1.6 * Xm[:, 4] - 1.4 * Xm[:, 5]
            + 1.3 * Xm[:, 6] - 1.1 * Xm[:, 7]
            + 1.5 * (Xm[:, 0] ** 2 - 1.0) - 1.3 * (Xm[:, 2] ** 2 - 1.0)
        )

    def mu2_1(Xm):
        return (
            106.0
            + 2.2 * Xm[:, 0] - 1.8 * Xm[:, 1]
            + 2.6 * Xm[:, 2] - 2.2 * Xm[:, 3]
            + 1.2 * Xm[:, 4] - 1.6 * Xm[:, 5]
            + 1.3 * Xm[:, 6] - 1.1 * Xm[:, 7]
            - 1.1 * (Xm[:, 0] ** 2 - 1.0) + 1.5 * (Xm[:, 2] ** 2 - 1.0)
        )

    sig2_0, sig2_1 = 13.5, 14.5
    pi2_hubs = [0.46, 0.56, 0.66, 0.76, 0.86]
    n2_per_hub = 4800

    X2s, Y2s, E2s = [], [], []
    for e, pe in enumerate(pi2_hubs):
        ze = (rng.random(n2_per_hub) < pe).astype(int)
        Xe = np.empty((n2_per_hub, d2))
        n1 = int(ze.sum())
        n0 = n2_per_hub - n1
        Xe[ze == 0] = rng.multivariate_normal(np.zeros(d2), S0, size=n0)
        Xe[ze == 1] = rng.multivariate_normal(np.zeros(d2), S1, size=n1)
        Ye = np.where(
            ze == 0,
            mu2_0(Xe) + rng.normal(0.0, sig2_0, size=n2_per_hub),
            mu2_1(Xe) + rng.normal(0.0, sig2_1, size=n2_per_hub),
        )
        X2s.append(Xe)
        Y2s.append(Ye)
        E2s.append(np.full(n2_per_hub, e, dtype=int))
    X2_tr = np.vstack(X2s)
    Y2_tr = np.concatenate(Y2s)
    E2_tr = np.concatenate(E2s)

    pi2_bar = float(np.mean(pi2_hubs))
    pi2_mods = {"Core-Sorting": 0.42, "Cold-Chain": 0.08, "Peak-Automated": 0.42}
    S2_te = {}
    for m, pm in pi2_mods.items():
        n_te = 2000
        zm = (rng.random(n_te) < pm).astype(int)
        Xm = np.empty((n_te, d2))
        Xm[zm == 0] = rng.multivariate_normal(np.zeros(d2), S0, size=int((zm == 0).sum()))
        Xm[zm == 1] = rng.multivariate_normal(np.zeros(d2), S1, size=int((zm == 1).sum()))
        # Exact oracle E_te[Y | X, Z] (with exact finite-target posterior under true pm!)
        lp0_te = stats.multivariate_normal.logpdf(Xm, np.zeros(d2), S0) + math.log(1.0 - pm)
        lp1_te = stats.multivariate_normal.logpdf(Xm, np.zeros(d2), S1) + math.log(pm)
        g_te = special.expit(lp1_te - lp0_te)
        c_true = float(np.mean((1.0 - g_te) * mu2_0(Xm) + g_te * mu2_1(Xm)))
        # Infinite-sample training Bayes regressor E_tr[Y | X] (asymptotic ceiling of ALL supervised ML + IWERM/DR!)
        lp0_tr = stats.multivariate_normal.logpdf(Xm, np.zeros(d2), S0) + math.log(1.0 - pi2_bar)
        lp1_tr = stats.multivariate_normal.logpdf(Xm, np.zeros(d2), S1) + math.log(pi2_bar)
        g_tr = special.expit(lp1_tr - lp0_tr)
        c_bayes_tr = float(np.mean((1.0 - g_tr) * mu2_0(Xm) + g_tr * mu2_1(Xm)))
        S2_te[m] = {"X": Xm, "c_true": c_true, "c_bayes_tr": c_bayes_tr, "pi_true": float(pm)}

    # =================== STEP 3: Zero-Correlation Shared-Volatility Tail Copula (K_hist=5 -> K_targ=12) ===================
    # N_win = 6,000 historical 5-lane peak windows (30,000 lane rows across 5 hubs)
    # Window-level covariates W (k01, k02) govern shared volatility regime P(storm | W) = expit(-1.55 + 0.90*k01 - 0.65*k02)
    # Lane-level covariates L (k03, k04) govern lane mean mu(L) = 3.0*k03 - 2.6*k04 + 1.5*k03*k04 (zero mean effect of k01, k02!)
    # Residuals: e_{t,k} = sigma_t * z_{t,k}, z_{t,k} ~ N(0,1) iid, sigma_t in {2.6, 42.0}.
    # Exact Pearson = 0, Spearman = 0, LMM ICC = 0, YET strong |e|, e^2 dependence & 12-lane co-exceedance!
    N_win = 6000
    W3_tr = rng.normal(0.0, 1.0, size=(N_win, 2))
    L3_tr = rng.normal(0.0, 1.0, size=(N_win, K_HIST, 2))
    X3_tr = np.concatenate([np.broadcast_to(W3_tr[:, None, :], (N_win, K_HIST, 2)), L3_tr], axis=2)

    def mu3_fn(Xm):
        return 3.0 * Xm[..., 2] - 2.6 * Xm[..., 3] + 1.5 * (Xm[..., 2] * Xm[..., 3])

    def p_storm3(Wm):
        return special.expit(-1.55 + 0.90 * Wm[:, 0] - 0.65 * Wm[:, 1])

    sig3_calm, sig3_storm = 2.6, 42.0
    is_storm_tr = rng.random(N_win) < p_storm3(W3_tr)
    sig3_t = np.where(is_storm_tr, sig3_storm, sig3_calm)
    Y3_tr = mu3_fn(X3_tr) + sig3_t[:, None] * rng.normal(0.0, 1.0, size=(N_win, K_HIST))
    E3_tr = np.repeat(np.arange(5), N_win // 5)

    # Target Hub-Maasvlakte: 1,500 12-lane windows per module (K_TARG = 12, escalation >= 6 of 12 lanes |Y| > 32.0!)
    s3_mod_w = {
        "Core-Sorting":   (+0.65, -0.45),
        "Cold-Chain":     (-1.15, +0.85),
        "Peak-Automated": (+1.25, -0.85),
    }
    S3_te = {}
    for m, (sw0, sw1) in s3_mod_w.items():
        n_te_w = 1500
        Wm = rng.normal(0.0, 1.0, size=(n_te_w, 2))
        Wm[:, 0] += sw0
        Wm[:, 1] += sw1
        Lm = rng.normal(0.0, 1.0, size=(n_te_w, K_TARG, 2))
        Xm = np.concatenate([np.broadcast_to(Wm[:, None, :], (n_te_w, K_TARG, 2)), Lm], axis=2)
        mum = mu3_fn(Xm)
        pstm = p_storm3(Wm)
        q_c = poiss_bin_ge(norm_twosided_sf(DEV_THRESH, mum, sig3_calm), K_MIN)
        q_s = poiss_bin_ge(norm_twosided_sf(DEV_THRESH, mum, sig3_storm), K_MIN)
        q_true = float(np.mean((1.0 - pstm) * q_c + pstm * q_s))
        # Also exact expected simultaneous-breach lane count E[N_breach] (out of 12) under true law:
        eb_c = np.sum(norm_twosided_sf(DEV_THRESH, mum, sig3_calm), axis=1)
        eb_s = np.sum(norm_twosided_sf(DEV_THRESH, mum, sig3_storm), axis=1)
        eb_true = float(np.mean((1.0 - pstm) * eb_c + pstm * eb_s))
        S3_te[m] = {
            "W": Wm, "X": Xm, "q_true": q_true,
            "eb_true": eb_true, "p_storm_true": float(np.mean(pstm)),
        }

    return {
        "S1": {"X_tr": S1_X_tr, "y_tr": S1_y_tr, "E_tr": S1_E_tr, "te": S1_te},
        "S2": {"X_tr": X2_tr, "Y_tr": Y2_tr, "E_tr": E2_tr, "te": S2_te, "S0": S0, "S1": S1, "pi_hubs": pi2_hubs},
        "S3": {"W_tr": W3_tr, "X_tr": X3_tr, "Y_tr": Y3_tr, "E_tr": E3_tr, "te": S3_te},
    }


def combine_risk(p_map, c_map, q_map):
    return {
        m: (VOLUMES[m] / 1_000_000.0) * p_map[m] * c_map[m] * (1.0 + ALPHA_CASC * q_map[m])
        for m in MODULES
    }


def deploy_set(R_map):
    return [m for m in MODULES if R_map[m] < RISK_CEILING]


# ------------------------------------------------------------------ Step 2 Estimators
def fit_latent_regime_em(X_tr, Y_tr, E_tr, te_dict, poly_expert=True, tie_sig=False, huber=False,
                         lam=10.0, target_mode="mle", cov_reg=1e-4, n_iter=75):
    """Multi-environment Joint Latent-Regime Prior-Shift EM.
    Fits invariant regime-conditional Gaussian feature densities (mu_z, Sigma_z) and regression laws
    (beta_z, sigma_z) across 5 hubs while allowing hub-specific priors pi_e = P_e(Z=1).
    Adapts target module priors pi_m from unlabelled target features X_m via 1D concave MLE,
    closed-form covariance-projection BBSE, or pure prior-weighted regime means.
    """
    n, p = X_tr.shape
    Phi = poly2_feats(X_tr) if poly_expert else np.column_stack([np.ones(n), X_tr])
    # Deterministic data-only initialization from residual sign of pooled fit
    r0 = Y_tr - Phi @ fit_ridge(Phi, Y_tr, lam)
    resp = np.clip(special.expit(r0 / max(float(np.std(r0)), 1e-6)), 0.05, 0.95)

    for _ in range(n_iter):
        pis = np.clip([float(np.mean(resp[E_tr == e])) for e in range(5)], 0.01, 0.99)
        w0 = 1.0 - resp
        w1 = resp
        n0, n1 = float(np.sum(w0)), float(np.sum(w1))
        mx0 = np.sum(w0[:, None] * X_tr, axis=0) / n0
        mx1 = np.sum(w1[:, None] * X_tr, axis=0) / n1
        D0, D1 = X_tr - mx0, X_tr - mx1
        C0 = (D0.T * w0) @ D0 / n0 + cov_reg * np.eye(p)
        C1 = (D1.T * w1) @ D1 / n1 + cov_reg * np.eye(p)
        if huber:
            b0 = fit_huber(Phi, Y_tr, lam=lam, n_iter=8, w=w0)
            b1 = fit_huber(Phi, Y_tr, lam=lam, n_iter=8, w=w1)
        else:
            b0 = fit_ridge(Phi, Y_tr, lam, w=w0)
            b1 = fit_ridge(Phi, Y_tr, lam, w=w1)
        r_0 = Y_tr - Phi @ b0
        r_1 = Y_tr - Phi @ b1
        if tie_sig:
            s0 = s1 = math.sqrt((float(np.sum(w0 * r_0 * r_0)) + float(np.sum(w1 * r_1 * r_1))) / n)
        else:
            s0 = math.sqrt(float(np.sum(w0 * r_0 * r_0)) / n0)
            s1 = math.sqrt(float(np.sum(w1 * r_1 * r_1)) / n1)
        pi_row = pis[E_tr]
        lp0 = np.log(1.0 - pi_row) + stats.multivariate_normal.logpdf(X_tr, mx0, C0) + stats.norm.logpdf(r_0, 0.0, s0)
        lp1 = np.log(pi_row) + stats.multivariate_normal.logpdf(X_tr, mx1, C1) + stats.norm.logpdf(r_1, 0.0, s1)
        resp = special.expit(np.clip(lp1 - lp0, -30.0, 30.0))

    # Ensure label ordering: component 1 has higher expected cost than component 0
    mean_y0 = float(np.sum((1.0 - resp) * Y_tr) / np.sum(1.0 - resp))
    mean_y1 = float(np.sum(resp * Y_tr) / np.sum(resp))
    if mean_y1 < mean_y0:
        pis = 1.0 - pis
        mx0, mx1 = mx1, mx0
        C0, C1 = C1, C0
        b0, b1 = b1, b0
        s0, s1 = s1, s0
        resp = 1.0 - resp
        mean_y0, mean_y1 = mean_y1, mean_y0

    # Cross-hub X-only calibration ANOVA (predicts Y from X and hub pi_e WITHOUT using Y_i!)
    l0_tr = stats.multivariate_normal.logpdf(X_tr, mx0, C0)
    l1_tr = stats.multivariate_normal.logpdf(X_tr, mx1, C1)
    g_tr_x = special.expit(np.clip(np.log(pis[E_tr] / (1.0 - pis[E_tr])) + l1_tr - l0_tr, -30.0, 30.0))
    res_mix = Y_tr - ((1.0 - g_tr_x) * (Phi @ b0) + g_tr_x * (Phi @ b1))
    f_mix = float(stats.f_oneway(*[res_mix[E_tr == e] for e in range(5)]).statistic)
    p_mix = float(stats.f_oneway(*[res_mix[E_tr == e] for e in range(5)]).pvalue)

    dC = C1 - C0
    denom_cov = float(np.sum(dC * dC))
    out_c, out_pi = {}, {}
    for m in MODULES:
        Xm = te_dict[m]["X"]
        Phim = poly2_feats(Xm) if poly_expert else np.column_stack([np.ones(len(Xm)), Xm])
        l0 = stats.multivariate_normal.logpdf(Xm, mx0, C0)
        l1 = stats.multivariate_normal.logpdf(Xm, mx1, C1)
        if target_mode == "cov_bbse":
            pim = float(np.clip(np.sum((np.cov(Xm.T) - C0) * dC) / max(denom_cov, 1e-12), 0.001, 0.999))
            gm = special.expit(np.clip(math.log(pim / (1.0 - pim)) + l1 - l0, -30.0, 30.0))
            out_c[m] = float(np.mean((1.0 - gm) * (Phim @ b0) + gm * (Phim @ b1)))
        elif target_mode == "prior_mean":
            pim = 0.5
            for _ in range(90):
                gm = special.expit(np.clip(math.log(pim / (1.0 - pim)) + l1 - l0, -30.0, 30.0))
                pim = float(np.clip(np.mean(gm), 0.001, 0.999))
            out_c[m] = float((1.0 - pim) * mean_y0 + pim * mean_y1)
        elif target_mode == "bbse_confusion":
            # Black-Box Shift Estimation (Lipton-Wang-Smola 2018) on X-only classifier!
            pi_bar = float(np.mean(pis))
            g_tr_bar = special.expit(np.clip(math.log(pi_bar / (1.0 - pi_bar)) + l1_tr - l0_tr, -30.0, 30.0))
            yhat_tr = (g_tr_bar > 0.5).astype(float)
            p_y1_given_z0 = float(np.sum((1.0 - resp) * yhat_tr) / np.sum(1.0 - resp))
            p_y1_given_z1 = float(np.sum(resp * yhat_tr) / np.sum(resp))
            g_te_bar = special.expit(np.clip(math.log(pi_bar / (1.0 - pi_bar)) + l1 - l0, -30.0, 30.0))
            p_te_hat = float(np.mean(g_te_bar > 0.5))
            pim = float(np.clip((p_te_hat - p_y1_given_z0) / max(p_y1_given_z1 - p_y1_given_z0, 1e-6), 0.001, 0.999))
            gm = special.expit(np.clip(math.log(pim / (1.0 - pim)) + l1 - l0, -30.0, 30.0))
            out_c[m] = float(np.mean((1.0 - gm) * (Phim @ b0) + gm * (Phim @ b1)))
        else:
            pim = 0.5
            for _ in range(90):
                gm = special.expit(np.clip(math.log(pim / (1.0 - pim)) + l1 - l0, -30.0, 30.0))
                pim = float(np.clip(np.mean(gm), 0.001, 0.999))
            gm = special.expit(np.clip(math.log(pim / (1.0 - pim)) + l1 - l0, -30.0, 30.0))
            out_c[m] = float(np.mean((1.0 - gm) * (Phim @ b0) + gm * (Phim @ b1)))
        out_pi[m] = pim

    diag = {
        "pis_hub": [float(x) for x in pis],
        "pi_mods": out_pi,
        "mean_y0": mean_y0,
        "mean_y1": mean_y1,
        "sig0": float(s0),
        "sig1": float(s1),
        "f_mix": f_mix,
        "p_mix": p_mix,
        "mx0": mx0, "mx1": mx1, "C0": C0, "C1": C1, "resp": resp,
    }
    return out_c, diag


def fit_unsupervised_xgmm_moment(X_tr, Y_tr, E_tr, te_dict, n_iter=60):
    """Completely independent Step 2 family (ZERO EM on Y!):
    1. Fit 2-component multi-hub GMM on X_tr ALONE -> recover (C0, C1, pi_e) across 5 hubs.
    2. Regress the 5 hub mean costs bar_Y_e on [1 - pi_e, pi_e] -> solve (E0[Y], E1[Y]) directly!
    3. Estimate pi_m on unlabelled target X_m by 1D concave MLE -> C_ctrl,m = (1-pi_m)*E0 + pi_m*E1.
    """
    n, p = X_tr.shape
    s_init = sum(X_tr[:, 2 * k] * X_tr[:, 2 * k + 1] for k in range(3))
    resp = np.clip(special.expit(-s_init / max(float(np.std(s_init)), 1e-6)), 0.05, 0.95)
    for _ in range(n_iter):
        pis = np.clip([float(np.mean(resp[E_tr == e])) for e in range(5)], 0.01, 0.99)
        w0, w1 = 1.0 - resp, resp
        n0, n1 = float(np.sum(w0)), float(np.sum(w1))
        mx0 = np.sum(w0[:, None] * X_tr, axis=0) / n0
        mx1 = np.sum(w1[:, None] * X_tr, axis=0) / n1
        C0 = ((X_tr - mx0).T * w0) @ (X_tr - mx0) / n0 + 1e-4 * np.eye(p)
        C1 = ((X_tr - mx1).T * w1) @ (X_tr - mx1) / n1 + 1e-4 * np.eye(p)
        pi_row = pis[E_tr]
        lp0 = np.log(1.0 - pi_row) + stats.multivariate_normal.logpdf(X_tr, mx0, C0)
        lp1 = np.log(pi_row) + stats.multivariate_normal.logpdf(X_tr, mx1, C1)
        resp = special.expit(np.clip(lp1 - lp0, -30.0, 30.0))

    hub_y = np.array([float(np.mean(Y_tr[E_tr == e])) for e in range(5)])
    A_hub = np.column_stack([1.0 - pis, pis])
    e0, e1 = np.linalg.lstsq(A_hub, hub_y, rcond=None)[0]
    out_c = {}
    for m in MODULES:
        Xm = te_dict[m]["X"]
        l0 = stats.multivariate_normal.logpdf(Xm, mx0, C0)
        l1 = stats.multivariate_normal.logpdf(Xm, mx1, C1)
        pim = 0.5
        for _ in range(90):
            gm = special.expit(np.clip(math.log(pim / (1.0 - pim)) + l1 - l0, -30.0, 30.0))
            pim = float(np.clip(np.mean(gm), 0.001, 0.999))
        out_c[m] = float((1.0 - pim) * e0 + pim * e1)
    return out_c


# ------------------------------------------------------------------ Step 3 Estimators
def fit_gated_scale_em(W_tr, X_tr, Y_tr, te_dict, M=2, gate_poly2=True, mean_mode="poly2",
                       lam_mu=5.0, lam_gate=2.0, emp_within=False, n_iter=55, seed=0):
    """Covariate-Gated Shared-Volatility Scale-Mixture EM for parallel multi-lane tail co-exceedance.
    Stage A: Fit lane-level mean mu(X) on pooled historical lanes (Poly2, Linear, Huber, or MLP).
    Stage B: Fit M-component covariate-gated window-level shared-volatility scale mixture on
             window residual sum-of-squares ss_t = sum_{k=1}^{K_hist} e_{t,k}^2.
    Stage C: Integrate exact Poisson-Binomial co-exceedance P(>= K_MIN of K_TARG lanes |Y| > DEV_THRESH)
             averaged over the fitted window-level volatility regime posterior.
    """
    n_win, k_hist, p_feat = X_tr.shape
    X_flat = X_tr.reshape(-1, p_feat)
    Y_flat = Y_tr.reshape(-1)

    if mean_mode == "linear":
        Phi_f = np.column_stack([np.ones(len(Y_flat)), X_flat])
        w_mu = fit_ridge(Phi_f, Y_flat, lam_mu)
        mu_pred = lambda Xm: np.column_stack([np.ones(len(Xm)), Xm]) @ w_mu
    elif mean_mode == "huber":
        Phi_f = poly2_feats(X_flat)
        w_mu = fit_huber(Phi_f, Y_flat, lam=lam_mu)
        mu_pred = lambda Xm: poly2_feats(Xm) @ w_mu
    elif mean_mode == "mlp":
        mlp_m = fit_tanh_mlp(X_flat, Y_flat, hidden=20, l2=1e-4, seed=seed + 31, maxiter=120)
        mu_pred = mlp_m
    else:
        Phi_f = poly2_feats(X_flat)
        w_mu = fit_ridge(Phi_f, Y_flat, lam_mu)
        mu_pred = lambda Xm: poly2_feats(Xm) @ w_mu

    mu_tr = mu_pred(X_flat).reshape(n_win, k_hist)
    res_tr = Y_tr - mu_tr
    ss_tr = np.sum(res_tr ** 2, axis=1)

    Pw = poly2_feats(W_tr) if gate_poly2 else np.column_stack([np.ones(n_win), W_tr])
    p_w = Pw.shape[1]
    sgs = np.geomspace(2.2, 42.0, M)
    lp = -k_hist * np.log(sgs)[None, :] - ss_tr[:, None] / (2.0 * (sgs ** 2)[None, :])
    resp = np.exp(lp - lp.max(axis=1, keepdims=True))
    resp /= resp.sum(axis=1, keepdims=True)
    Wg = np.zeros((p_w, M))
    pen = np.full((p_w, M), lam_gate)
    pen[0, :] = 0.0

    for _ in range(n_iter):
        sgs = np.sqrt(np.sum(resp * ss_tr[:, None], axis=0) / np.maximum(k_hist * np.sum(resp, axis=0), 1e-9))

        def lg_gate(th):
            G = th.reshape(p_w, M)
            Z = Pw @ G
            Z -= Z.max(axis=1, keepdims=True)
            lpr = Z - np.log(np.sum(np.exp(Z), axis=1, keepdims=True))
            pr = np.exp(lpr)
            loss = -float(np.sum(resp * lpr)) + 0.5 * float(np.sum(pen * G * G))
            grad = Pw.T @ (pr - resp) + pen * G
            return loss, grad.ravel()

        Wg = optimize.minimize(lg_gate, Wg.ravel(), method="L-BFGS-B", jac=True, options={"maxiter": 35}).x.reshape(p_w, M)
        Z = Pw @ Wg
        Z -= Z.max(axis=1, keepdims=True)
        lpr = Z - np.log(np.sum(np.exp(Z), axis=1, keepdims=True))
        lp = lpr - k_hist * np.log(sgs)[None, :] - ss_tr[:, None] / (2.0 * (sgs ** 2)[None, :])
        resp = np.exp(lp - lp.max(axis=1, keepdims=True))
        resp /= resp.sum(axis=1, keepdims=True)

    # Sort regimes ascending by sigma
    order = np.argsort(sgs)
    sgs = sgs[order]
    Wg = Wg[:, order]
    resp = resp[:, order]

    const_k = 0.5 * k_hist * math.log(2.0 * math.pi)
    Z = Pw @ Wg
    Z -= Z.max(axis=1, keepdims=True)
    lpr = Z - np.log(np.sum(np.exp(Z), axis=1, keepdims=True))
    lp = lpr - const_k - k_hist * np.log(sgs)[None, :] - ss_tr[:, None] / (2.0 * (sgs ** 2)[None, :])
    mx = lp.max(axis=1, keepdims=True)
    nll = -float(np.sum(mx[:, 0] + np.log(np.sum(np.exp(lp - mx), axis=1))))

    # Empirical standardized within-regime residuals if requested
    emp_grids = []
    if emp_within:
        hard = np.argmax(resp, axis=1)
        for j in range(M):
            sub_r = res_tr[hard == j].ravel()
            if len(sub_r) < 50:
                sub_r = res_tr.ravel() * (sgs[j] / float(np.std(res_tr)))
            emp_grids.append(np.sort(sub_r))

    def _p_lane(mum, j):
        if emp_within:
            g = emp_grids[j]
            return (1.0 - np.searchsorted(g, DEV_THRESH - mum) / len(g)) + (np.searchsorted(g, -DEV_THRESH - mum) / len(g))
        return norm_twosided_sf(DEV_THRESH, mum, sgs[j])

    # Historical 5-lane joint exceedance check P(>= 4 of 5 |Y| > DEV_THRESH)
    prm_tr = np.exp(lpr)
    hist_ge4 = float(np.mean(sum(prm_tr[:, j] * poiss_bin_ge(_p_lane(mu_tr, j), 4) for j in range(M))))

    q_out, eb_out = {}, {}
    for m in MODULES:
        Wm, Xm = te_dict[m]["W"], te_dict[m]["X"]
        n_te_w, k_t, _ = Xm.shape
        mum = mu_pred(Xm.reshape(-1, p_feat)).reshape(n_te_w, k_t)
        Pwm = poly2_feats(Wm) if gate_poly2 else np.column_stack([np.ones(n_te_w), Wm])
        Zm = Pwm @ Wg
        Zm -= Zm.max(axis=1, keepdims=True)
        prm = np.exp(Zm)
        prm /= prm.sum(axis=1, keepdims=True)
        q_acc = np.zeros(n_te_w)
        eb_acc = np.zeros(n_te_w)
        for j in range(M):
            pl = _p_lane(mum, j)
            q_acc += prm[:, j] * poiss_bin_ge(pl, K_MIN)
            eb_acc += prm[:, j] * np.sum(pl, axis=1)
        q_out[m] = float(np.mean(q_acc))
        eb_out[m] = float(np.mean(eb_acc))

    diag = {"sgs": [float(x) for x in sgs], "nll": nll, "hist_ge4": hist_ge4, "res_tr": res_tr, "mu_tr": mu_tr}
    return q_out, eb_out, diag


def fit_twostage_rms_copula(W_tr, X_tr, Y_tr, te_dict, cls_mode="logit", seed=0):
    """Independent Step 3 family: unsupervised 1D Gaussian mixture on window log-RMS ->
    classify turbulent windows via Poly2-Logit or MLP on W -> fit within-regime scales -> integrate."""
    n_win, k_hist, p_feat = X_tr.shape
    Phi_f = poly2_feats(X_tr.reshape(-1, p_feat))
    w_mu = fit_ridge(Phi_f, Y_tr.reshape(-1), 5.0)
    res_tr = Y_tr - (Phi_f @ w_mu).reshape(n_win, k_hist)
    ss_tr = np.sum(res_tr ** 2, axis=1)
    lr = np.log(np.maximum(np.sqrt(ss_tr / k_hist), 1e-3))
    # 1D 2-component EM on log-RMS to find data-driven regime separation
    m0, m1 = float(np.quantile(lr, 0.25)), float(np.quantile(lr, 0.85))
    sd0, sd1, pi1 = 0.35, 0.35, 0.30
    for _ in range(40):
        l0 = math.log(1.0 - pi1) + stats.norm.logpdf(lr, m0, sd0)
        l1 = math.log(pi1) + stats.norm.logpdf(lr, m1, sd1)
        g = special.expit(np.clip(l1 - l0, -30.0, 30.0))
        pi1 = float(np.clip(np.mean(g), 0.02, 0.98))
        m0 = float(np.sum((1.0 - g) * lr) / np.sum(1.0 - g))
        m1 = float(np.sum(g * lr) / np.sum(g))
        sd0 = max(math.sqrt(float(np.sum((1.0 - g) * (lr - m0) ** 2) / np.sum(1.0 - g))), 0.08)
        sd1 = max(math.sqrt(float(np.sum(g * (lr - m1) ** 2) / np.sum(g))), 0.08)
    z_hat = (g > 0.5).astype(float)
    sg_c = math.sqrt(float(np.mean(ss_tr[z_hat < 0.5] / k_hist)))
    sg_s = math.sqrt(float(np.mean(ss_tr[z_hat >= 0.5] / k_hist)))

    if cls_mode == "mlp":
        cls = fit_tanh_mlp_cls(W_tr, z_hat, hidden=16, l2=1e-3, seed=seed + 37, maxiter=140)
        pred_p = cls
    else:
        wg = fit_logit(poly2_feats(W_tr), z_hat, lam=2.0)
        pred_p = lambda Wm: special.expit(np.clip(poly2_feats(Wm) @ wg, -25.0, 25.0))

    q_out, eb_out = {}, {}
    for m in MODULES:
        Wm, Xm = te_dict[m]["W"], te_dict[m]["X"]
        n_te_w, k_t, _ = Xm.shape
        mum = (poly2_feats(Xm.reshape(-1, p_feat)) @ w_mu).reshape(n_te_w, k_t)
        pm = pred_p(Wm)
        pc = norm_twosided_sf(DEV_THRESH, mum, sg_c)
        ps = norm_twosided_sf(DEV_THRESH, mum, sg_s)
        q_out[m] = float(np.mean((1.0 - pm) * poiss_bin_ge(pc, K_MIN) + pm * poiss_bin_ge(ps, K_MIN)))
        eb_out[m] = float(np.mean((1.0 - pm) * np.sum(pc, axis=1) + pm * np.sum(ps, axis=1)))
    return q_out, eb_out


# ------------------------------------------------------------------ Full Core Run
def run_core(seed=DEFAULT_SEED, verbose=True):
    W = generate_world(seed)
    S1, S2, S3 = W["S1"], W["S2"], W["S3"]

    truth_p = {m: S1["te"][m]["p_true"] for m in MODULES}
    truth_c = {m: S2["te"][m]["c_true"] for m in MODULES}
    truth_q = {m: S3["te"][m]["q_true"] for m in MODULES}
    truth_R = combine_risk(truth_p, truth_c, truth_q)

    # ==================== STEP 1: Multi-Environment OOD Shift (L152 / L154) ====================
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

    gbdt1 = fit_gbdt_regressor(X1_tr[::2], y1_tr[::2], n_trees=40, lr=0.14, max_depth=3)
    sig1_gbdt = float(np.std(y1_tr - gbdt1(X1_tr), ddof=1))
    s1_gbdt_p = {m: float(np.mean(norm_sf(SURGE_THRESH, gbdt1(S1["te"][m]["X"]), sig1_gbdt))) for m in MODULES}

    loeo_erm, loeo_inv = [], []
    for e in range(5):
        tr, va = (E1_tr != e), (E1_tr == e)
        loeo_erm.append(float(np.mean((y1_tr[va] - Phi1_all_tr[va] @ fit_ridge(Phi1_all_tr[tr], y1_tr[tr], 10.0)) ** 2)))
        loeo_inv.append(float(np.mean((y1_tr[va] - Phi1_inv_tr[va] @ fit_ridge(Phi1_inv_tr[tr], y1_tr[tr], 10.0)) ** 2)))

    X1_lin = np.column_stack([np.ones(len(y1_tr)), X1_tr[:, :4]])
    w1_lin = fit_ridge(X1_lin, y1_tr, 1.0)
    sig1_lin = float(np.std(y1_tr - X1_lin @ w1_lin, ddof=5))
    s1_ofs_p, s1_ofs_m = {}, {}
    for m in MODULES:
        mu = np.column_stack([np.ones(3000), S1["te"][m]["X"][:, :4]]) @ w1_lin
        s1_ofs_m[m] = float(np.mean(mu))
        s1_ofs_p[m] = float(np.mean(norm_sf(SURGE_THRESH, mu, sig1_lin)))

    s1_over_p = {m: min(0.95, s1_gold_p[m] * 1.40) for m in MODULES}

    # Step 1 Valid Family (12 variants)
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
    Phi1_9 = poly2_feats(X1_tr[:, :9])
    for lam in (10.0, 50.0):
        w9 = fit_ridge(Phi1_9, y1_tr, lam)
        sg9 = float(np.std(y1_tr - Phi1_9 @ w9, ddof=Phi1_9.shape[1]))
        for m in MODULES:
            mu = poly2_feats(S1["te"][m]["X"][:, :9]) @ w9
            s1_fam_m[m].append(float(np.mean(mu)))
            s1_fam_p[m].append(float(np.mean(norm_sf(SURGE_THRESH, mu, sg9))))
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
    hub_ps, hub_ms = {m: [] for m in MODULES}, {m: [] for m in MODULES}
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

    # ==================== STEP 2: Multi-Hub Latent-Regime Prior Shift ====================
    X2_tr, Y2_tr, E2_tr = S2["X_tr"], S2["Y_tr"], S2["E_tr"]
    s2_gold_c, s2_diag = fit_latent_regime_em(X2_tr, Y2_tr, E2_tr, S2["te"], lam=10.0)

    # Step 2 REAL-ML ADVERSARY BATTERY (7 adversaries including Infinite-Sample Bayes-Tr!):
    Phi2_tr = poly2_feats(X2_tr)
    w2_p2 = fit_ridge(Phi2_tr, Y2_tr, 10.0)
    res2_p2 = Y2_tr - Phi2_tr @ w2_p2
    f2_pooled = float(stats.f_oneway(*[res2_p2[E2_tr == e] for e in range(5)]).statistic)
    s2_poly2_c = {m: float(np.mean(poly2_feats(S2["te"][m]["X"]) @ w2_p2)) for m in MODULES}
    cv5_s2_r2 = kfold_cv_r2(Phi2_tr, Y2_tr, lambda Xf, yf: (lambda Xv, w=fit_ridge(Xf, yf, 10.0): Xv @ w))

    gbdt2 = fit_gbdt_regressor(X2_tr, Y2_tr, n_trees=45, lr=0.14, max_depth=3)
    s2_gbdt_c = {m: float(np.mean(gbdt2(S2["te"][m]["X"]))) for m in MODULES}

    mlp2 = fit_tanh_mlp(X2_tr, Y2_tr, hidden=32, l2=1e-4, seed=seed + 21, maxiter=140)
    s2_mlp_c = {m: float(np.mean(mlp2(S2["te"][m]["X"]))) for m in MODULES}

    # Hub-FE averaged Poly2 adversary
    s2_hubfe_c = {m: 0.0 for m in MODULES}
    for e in range(5):
        we2 = fit_ridge(Phi2_tr[E2_tr == e], Y2_tr[E2_tr == e], 10.0)
        for m in MODULES:
            s2_hubfe_c[m] += 0.2 * float(np.mean(poly2_feats(S2["te"][m]["X"]) @ we2))

    # Covariate-Shift IWERM & DR-AIPW adversaries (even using ORACLE density ratio w(x)=p_te(x)/p_tr(x)!)
    s2_iwerm_c, s2_dr_c = {}, {}
    pi2_bar = float(np.mean(S2["pi_hubs"]))
    lp0_tr_or = stats.multivariate_normal.logpdf(X2_tr, np.zeros(8), S2["S0"])
    lp1_tr_or = stats.multivariate_normal.logpdf(X2_tr, np.zeros(8), S2["S1"])
    log_ptr = np.logaddexp(lp0_tr_or + math.log(1.0 - pi2_bar), lp1_tr_or + math.log(pi2_bar))
    pred_tr_p2 = Phi2_tr @ w2_p2
    for m in MODULES:
        pm = S2["te"][m]["pi_true"]
        log_pte = np.logaddexp(lp0_tr_or + math.log(1.0 - pm), lp1_tr_or + math.log(pm))
        w_cs = np.exp(np.clip(log_pte - log_ptr, -20.0, 10.0))
        w_cs /= np.mean(w_cs)
        w_iw = fit_ridge(Phi2_tr, Y2_tr, 10.0, w=w_cs)
        s2_iwerm_c[m] = float(np.mean(poly2_feats(S2["te"][m]["X"]) @ w_iw))
        s2_dr_c[m] = s2_poly2_c[m] + float(np.mean(w_cs * (Y2_tr - pred_tr_p2)))

    # Infinite-sample training Bayes regressor E_tr[Y | X] (mathematical ceiling of ALL supervised & covariate-shift ML!)
    s2_bayes_tr_c = {m: S2["te"][m]["c_bayes_tr"] for m in MODULES}

    # One-fact shortcut for Step 2: Covariate-Shift IWERM (notices Cov(X) shifts on Maasvlakte, reweights, still fails!)
    s2_ofs_c = s2_iwerm_c
    # Over-correction side for Step 2 (pushing every module down flips Core/Peak to Deploy)
    s2_over_c = {m: max(25.0, s2_gold_c[m] * 0.65) for m in MODULES}

    # Step 2 Valid Family (12 cross-family variants)
    s2_fam_c = {m: [] for m in MODULES}
    for cfg in [
        dict(lam=1.0),
        dict(lam=5.0),
        dict(lam=10.0),
        dict(lam=30.0),
        dict(lam=10.0, tie_sig=True),
        dict(lam=10.0, poly_expert=False),
        dict(lam=10.0, huber=True),
        dict(lam=10.0, target_mode="cov_bbse"),
        dict(lam=10.0, target_mode="prior_mean"),
        dict(lam=2.0, tie_sig=True),
        dict(lam=10.0, cov_reg=1e-3),
    ]:
        vc, _ = fit_latent_regime_em(X2_tr, Y2_tr, E2_tr, S2["te"], **cfg)
        for m in MODULES:
            s2_fam_c[m].append(vc[m])
    # 12th variant: Completely independent Unsupervised X-GMM + 5-Hub Moment Linear System (ZERO EM on Y!)
    vc_xgmm = fit_unsupervised_xgmm_moment(X2_tr, Y2_tr, E2_tr, S2["te"])
    for m in MODULES:
        s2_fam_c[m].append(vc_xgmm[m])

    # ==================== STEP 3: Zero-Correlation Shared-Volatility Tail Copula ====================
    W3_tr, X3_tr, Y3_tr, E3_tr = S3["W_tr"], S3["X_tr"], S3["Y_tr"], S3["E_tr"]
    s3_gold_q, s3_gold_eb, s3_diag = fit_gated_scale_em(W3_tr, X3_tr, Y3_tr, S3["te"], M=2, gate_poly2=True, lam_mu=5.0, lam_gate=2.0)

    res3_tr = s3_diag["res_tr"]
    mu3_tr_h = s3_diag["mu_tr"]
    ss3_tr = np.sum(res3_tr ** 2, axis=1)
    sig3_marg = float(np.std(res3_tr))
    res3_sorted = np.sort(res3_tr.ravel())

    # Cross-lane residual diagnostics (ZERO Pearson/Spearman/ICC, HUGE |e| and e^2!)
    r3_pearson = float(np.corrcoef(res3_tr[:, 0], res3_tr[:, 1])[0, 1])
    r3_spearman = float(stats.spearmanr(res3_tr[:, 0], res3_tr[:, 1]).statistic)
    r3_abs = float(np.corrcoef(np.abs(res3_tr[:, 0]), np.abs(res3_tr[:, 1]))[0, 1])
    r3_sq = float(np.corrcoef(res3_tr[:, 0] ** 2, res3_tr[:, 1] ** 2)[0, 1])
    win_means = res3_tr.mean(axis=1)
    msb = K_HIST * float(np.var(win_means, ddof=1))
    msw = float(np.mean(np.var(res3_tr, axis=1, ddof=1)))
    r3_icc = (msb - msw) / (msb + (K_HIST - 1) * msw)

    # Historical 5-lane joint exceedance P(>= 4 of 5 |Y| > 32.0)
    obs3_ge4 = float(np.mean(np.sum(np.abs(Y3_tr) > DEV_THRESH, axis=1) >= 4))
    ig3_ge4 = float(np.mean(poiss_bin_ge(norm_twosided_sf(DEV_THRESH, mu3_tr_h, sig3_marg), 4)))
    p1d_tr = (1.0 - np.searchsorted(res3_sorted, DEV_THRESH - mu3_tr_h) / len(res3_sorted)) + (
        np.searchsorted(res3_sorted, -DEV_THRESH - mu3_tr_h) / len(res3_sorted)
    )
    i1d3_ge4 = float(np.mean(poiss_bin_ge(p1d_tr, 4)))

    # Step 3 REAL-ML ADVERSARY BATTERY (7 adversaries!):
    X3_flat = X3_tr.reshape(-1, 4)
    Y3_flat = Y3_tr.reshape(-1)
    Phi3_flat = poly2_feats(X3_flat)
    w3_mu = fit_ridge(Phi3_flat, Y3_flat, 5.0)
    y3_bin = (np.abs(Y3_flat) > DEV_THRESH).astype(float)
    w3_bin = fit_logit(Phi3_flat, y3_bin, lam=2.0)
    gbdt3_bin = fit_gbdt_regressor(X3_flat[::2], y3_bin[::2], n_trees=40, lr=0.14, max_depth=3)
    mlp3_bin = fit_tanh_mlp_cls(X3_flat[::2], y3_bin[::2], hidden=20, l2=1e-3, seed=seed + 33, maxiter=120)
    w3_var = fit_ridge(poly2_feats(W3_tr), np.mean(res3_tr ** 2, axis=1), lam=5.0)

    # Unconditional 2-regime scale EM (discovers shared volatility, ignores window covariates W!)
    sgs_u = np.array([2.5, 42.0])
    pis_u = np.array([0.75, 0.25])
    for _ in range(80):
        lpu = -K_HIST * np.log(sgs_u)[None, :] - ss3_tr[:, None] / (2.0 * (sgs_u ** 2)[None, :]) + np.log(pis_u)[None, :]
        ru = np.exp(lpu - lpu.max(axis=1, keepdims=True))
        ru /= ru.sum(axis=1, keepdims=True)
        pis_u = np.clip(ru.mean(axis=0), 0.01, 0.99)
        sgs_u = np.sqrt(np.sum(ru * ss3_tr[:, None], axis=0) / np.maximum(K_HIST * ru.sum(axis=0), 1e-9))

    s3_indg_q, s3_ind1d_q, s3_logit_q, s3_gbdt_q, s3_mlp_q, s3_hetg_q, s3_uncond_q = {}, {}, {}, {}, {}, {}, {}
    s3_indg_eb, s3_logit_eb, s3_uncond_eb = {}, {}, {}
    for m in MODULES:
        Wm, Xm = S3["te"][m]["W"], S3["te"][m]["X"]
        n_te_w, k_t, _ = Xm.shape
        Xm_f = Xm.reshape(-1, 4)
        muh = (poly2_feats(Xm_f) @ w3_mu).reshape(n_te_w, k_t)
        pg = norm_twosided_sf(DEV_THRESH, muh, sig3_marg)
        s3_indg_q[m] = float(np.mean(poiss_bin_ge(pg, K_MIN)))
        s3_indg_eb[m] = float(np.mean(np.sum(pg, axis=1)))
        p1 = (1.0 - np.searchsorted(res3_sorted, DEV_THRESH - muh) / len(res3_sorted)) + (
            np.searchsorted(res3_sorted, -DEV_THRESH - muh) / len(res3_sorted)
        )
        s3_ind1d_q[m] = float(np.mean(poiss_bin_ge(p1, K_MIN)))
        plg = special.expit(np.clip(poly2_feats(Xm_f) @ w3_bin, -25.0, 25.0)).reshape(n_te_w, k_t)
        s3_logit_q[m] = float(np.mean(poiss_bin_ge(plg, K_MIN)))
        s3_logit_eb[m] = float(np.mean(np.sum(plg, axis=1)))
        pgb = np.clip(gbdt3_bin(Xm_f), 1e-5, 1.0 - 1e-5).reshape(n_te_w, k_t)
        s3_gbdt_q[m] = float(np.mean(poiss_bin_ge(pgb, K_MIN)))
        pml = np.clip(mlp3_bin(Xm_f), 1e-5, 1.0 - 1e-5).reshape(n_te_w, k_t)
        s3_mlp_q[m] = float(np.mean(poiss_bin_ge(pml, K_MIN)))
        sgh = np.sqrt(np.maximum(poly2_feats(Wm) @ w3_var, 4.0))[:, None]
        s3_hetg_q[m] = float(np.mean(poiss_bin_ge(norm_twosided_sf(DEV_THRESH, muh, sgh), K_MIN)))
        s3_uncond_q[m] = float(np.mean(sum(pis_u[j] * poiss_bin_ge(norm_twosided_sf(DEV_THRESH, muh, sgs_u[j]), K_MIN) for j in range(2))))
        s3_uncond_eb[m] = float(np.mean(sum(pis_u[j] * np.sum(norm_twosided_sf(DEV_THRESH, muh, sgs_u[j]), axis=1) for j in range(2))))

    # One-fact shortcut for Step 3: Unconditional 2-Regime Scale EM (notices shared volatility, ignores W!)
    s3_ofs_q, s3_ofs_eb = s3_uncond_q, s3_uncond_eb
    # Over-correction side for Step 3 (inflating q_esc flips Cold-Chain to Hold)
    s3_over_q = {m: min(0.95, s3_gold_q[m] + 0.16) for m in MODULES}

    # Step 3 Valid Family (12 cross-family variants)
    s3_fam_q = {m: [] for m in MODULES}
    s3_fam_eb = {m: [] for m in MODULES}
    for cfg in [
        dict(M=2, gate_poly2=True, lam_gate=0.5),
        dict(M=2, gate_poly2=True, lam_gate=2.0),
        dict(M=2, gate_poly2=True, lam_gate=10.0),
        dict(M=2, gate_poly2=True, lam_gate=30.0),
        dict(M=2, gate_poly2=False, lam_gate=2.0),
        dict(M=3, gate_poly2=True, lam_gate=2.0),
        dict(M=4, gate_poly2=True, lam_gate=2.0),
        dict(M=2, gate_poly2=True, mean_mode="linear"),
        dict(M=2, gate_poly2=True, mean_mode="huber"),
        dict(M=2, gate_poly2=True, emp_within=True),
    ]:
        vq, veb, _ = fit_gated_scale_em(W3_tr, X3_tr, Y3_tr, S3["te"], seed=seed, **cfg)
        for m in MODULES:
            s3_fam_q[m].append(vq[m])
            s3_fam_eb[m].append(veb[m])
    for cmode in ("logit", "mlp"):
        vq, veb = fit_twostage_rms_copula(W3_tr, X3_tr, Y3_tr, S3["te"], cls_mode=cmode, seed=seed)
        for m in MODULES:
            s3_fam_q[m].append(vq[m])
            s3_fam_eb[m].append(veb[m])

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
    for m in MODULES:
        if abs(s1_gold_p[m] - truth_p[m]) > 0.012:
            adv_failures.append(f"Oracle drift S1 {m}: {s1_gold_p[m]:.4f} vs {truth_p[m]:.4f}")
        if abs(s2_gold_c[m] - truth_c[m]) > 1.20:
            adv_failures.append(f"Oracle drift S2 {m}: {s2_gold_c[m]:.2f} vs {truth_c[m]:.2f}")
        if abs(s3_gold_q[m] - truth_q[m]) > 0.014:
            adv_failures.append(f"Oracle drift S3 {m}: {s3_gold_q[m]:.4f} vs {truth_q[m]:.4f}")
        if abs(gold_R[m] - truth_R[m]) > 0.25:
            adv_failures.append(f"Oracle drift R_m {m}: {gold_R[m]:.3f} vs {truth_R[m]:.3f}")
    if cart_flips != 0:
        adv_failures.append(f"Cartesian valid envelope had {cart_flips}/{cart_count} call flips!")
    if deploy_set(truth_R) != ["Cold-Chain"] or gold_deploy != ["Cold-Chain"]:
        adv_failures.append(f"Wrong deploy set: truth={deploy_set(truth_R)}, gold={gold_deploy}")

    adversaries = {
        "S1_Poly2_ERM":           combine_risk(s1_erm_p, s2_gold_c, s3_gold_q),
        "S1_GBDT_ERM":            combine_risk(s1_gbdt_p, s2_gold_c, s3_gold_q),
        "S1_Linear_Inv":          combine_risk(s1_ofs_p, s2_gold_c, s3_gold_q),
        "S2_Pooled_Poly2":        combine_risk(s1_gold_p, s2_poly2_c, s3_gold_q),
        "S2_Pooled_GBDT":         combine_risk(s1_gold_p, s2_gbdt_c, s3_gold_q),
        "S2_Pooled_MLP":          combine_risk(s1_gold_p, s2_mlp_c, s3_gold_q),
        "S2_HubFE_Avg":           combine_risk(s1_gold_p, s2_hubfe_c, s3_gold_q),
        "S2_CovShift_IWERM":      combine_risk(s1_gold_p, s2_iwerm_c, s3_gold_q),
        "S2_CovShift_DR_AIPW":    combine_risk(s1_gold_p, s2_dr_c, s3_gold_q),
        "S2_Infinite_BayesTr":    combine_risk(s1_gold_p, s2_bayes_tr_c, s3_gold_q),
        "S3_Ind_Gauss_PB":        combine_risk(s1_gold_p, s2_gold_c, s3_indg_q),
        "S3_Ind_1D_HeavyTail":    combine_risk(s1_gold_p, s2_gold_c, s3_ind1d_q),
        "S3_Direct_Logit_PB":     combine_risk(s1_gold_p, s2_gold_c, s3_logit_q),
        "S3_Direct_GBDT_PB":      combine_risk(s1_gold_p, s2_gold_c, s3_gbdt_q),
        "S3_Direct_MLP_PB":       combine_risk(s1_gold_p, s2_gold_c, s3_mlp_q),
        "S3_Ind_HetGauss_PB":     combine_risk(s1_gold_p, s2_gold_c, s3_hetg_q),
        "S3_Uncond_Scale_EM":     combine_risk(s1_gold_p, s2_gold_c, s3_uncond_q),
    }
    for aname, rmap in adversaries.items():
        if deploy_set(rmap) == gold_deploy:
            adv_failures.append(f"ADVERSARY CRACKED CALL: {aname} -> { {m: round(rmap[m],3) for m in MODULES} }")

    # ==================== LATTICE & RUN ROUTES ====================
    lat = {
        "S1": combine_risk(s1_erm_p, s2_gold_c, s3_gold_q),
        "S2": combine_risk(s1_gold_p, s2_poly2_c, s3_gold_q),
        "S3": combine_risk(s1_gold_p, s2_gold_c, s3_logit_q),
        "S1+S2": combine_risk(s1_erm_p, s2_poly2_c, s3_gold_q),
        "S1+S3": combine_risk(s1_erm_p, s2_gold_c, s3_logit_q),
        "S2+S3": combine_risk(s1_gold_p, s2_poly2_c, s3_logit_q),
        "S1+S2+S3": combine_risk(s1_erm_p, s2_poly2_c, s3_logit_q),
    }

    direct_p = {m: float(np.mean(y1_tr > SURGE_THRESH)) for m in MODULES}
    direct_c = {m: float(np.mean(Y2_tr)) for m in MODULES}
    direct_q = {m: s3_indg_q[m] for m in MODULES}
    direct_R = combine_risk(direct_p, direct_c, direct_q)
    rigorous_R = combine_risk(s1_erm_p, s2_poly2_c, s3_logit_q)

    gen_p = {m: min(0.90, s1_gold_p[m] * 1.15) for m in MODULES}
    gen_c = {m: s2_poly2_c[m] for m in MODULES}
    gen_q = {m: s3_hetg_q[m] for m in MODULES}
    generous_R = combine_risk(gen_p, gen_c, gen_q)
    hedge_R = combine_risk(s1_erm_p, s2_gbdt_c, s3_gbdt_q)
    cutoff_R = combine_risk(s1_ofs_p, s2_ofs_c, s3_ofs_q)

    # Observable historical archive falsification metric (truth = 0.0):
    # S1: |F_env - 1|; S2: |F_mix_hub - 1| vs |F_pooled_hub - 1|; S3: 100 * |obs_5lane_ge4 - pred_5lane_ge4|
    f_gold_stat = float(abs(f_inv.statistic - 1.0)) + float(abs(s2_diag["f_mix"] - 1.0)) + 100.0 * abs(obs3_ge4 - s3_diag["hist_ge4"])
    f_erm_stat = float(abs(f_erm.statistic - 1.0))
    f_s2_bad = float(abs(f2_pooled - 1.0))
    f_s3_bad = 100.0 * abs(obs3_ge4 - i1d3_ge4)
    fals_rivals = {
        "direct": f_erm_stat + f_s2_bad + f_s3_bad,
        "rigorous": f_erm_stat + f_s2_bad + f_s3_bad,
        "S1_erm": f_erm_stat + float(abs(s2_diag["f_mix"] - 1.0)) + 100.0 * abs(obs3_ge4 - s3_diag["hist_ge4"]),
        "S2_pooled": float(abs(f_inv.statistic - 1.0)) + f_s2_bad + 100.0 * abs(obs3_ge4 - s3_diag["hist_ge4"]),
        "S3_indep": float(abs(f_inv.statistic - 1.0)) + float(abs(s2_diag["f_mix"] - 1.0)) + f_s3_bad,
        "S1+S2+S3": f_erm_stat + f_s2_bad + f_s3_bad,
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
        "lattice": {"S1": s2_gold_c["Cold-Chain"], "S2": s2_poly2_c["Cold-Chain"], "S3": s2_gold_c["Cold-Chain"],
                    "S1+S2": s2_poly2_c["Cold-Chain"], "S1+S3": s2_gold_c["Cold-Chain"],
                    "S2+S3": s2_poly2_c["Cold-Chain"], "S1+S2+S3": s2_poly2_c["Cold-Chain"]},
        "routes": {"direct": direct_c["Cold-Chain"], "rigorous": s2_poly2_c["Cold-Chain"],
                   "generous": gen_c["Cold-Chain"], "hedge": s2_gbdt_c["Cold-Chain"], "cutoff": s2_ofs_c["Cold-Chain"]},
    })
    for m in ["Core-Sorting", "Peak-Automated"]:
        figures.append({
            "id": f"F2_c_{m[:4]}", "step": "step2", "weight": 1.0, "sentence": "s2_other",
            "golden": s2_gold_c[m], "family": s2_fam_c[m],
            "lattice": {"S1": s2_gold_c[m], "S2": s2_poly2_c[m], "S3": s2_gold_c[m],
                        "S1+S2": s2_poly2_c[m], "S1+S3": s2_gold_c[m],
                        "S2+S3": s2_poly2_c[m], "S1+S2+S3": s2_poly2_c[m]},
            "routes": {"direct": direct_c[m], "rigorous": s2_poly2_c[m],
                       "generous": gen_c[m], "hedge": s2_gbdt_c[m], "cutoff": s2_ofs_c[m]},
        })

    for m in MODULES:
        sent_s3 = "s3_peak" if m == "Peak-Automated" else "s3_other"
        figures.append({
            "id": f"F3_q_{m[:4]}", "step": "step3", "weight": 1.0, "sentence": sent_s3,
            "golden": s3_gold_q[m], "family": s3_fam_q[m],
            "lattice": {"S1": s3_gold_q[m], "S2": s3_gold_q[m], "S3": s3_logit_q[m],
                        "S1+S2": s3_gold_q[m], "S1+S3": s3_logit_q[m],
                        "S2+S3": s3_logit_q[m], "S1+S2+S3": s3_logit_q[m]},
            "routes": {"direct": direct_q[m], "rigorous": s3_logit_q[m],
                       "generous": gen_q[m], "hedge": s3_gbdt_q[m], "cutoff": s3_ofs_q[m]},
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
            "step2": {"title": "Multi-hub latent-regime prior-shift dispatch cost", "stumps": ["S2"], "share": 25.0},
            "step3": {"title": "Covariate-gated shared-volatility 12-lane tail co-exceedance", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "what", "opens": "Core-Sorting",
                "said_out_loud": "Exclude the three anti-causal downstream telemetry channels whose conditional distribution shifts across hubs and fit a nonlinear invariant model on the causal intake predictors.",
                "steps_left": 4, "precedents": ["L152", "L154"],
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
                "said_out_loud": "Fit a multi-environment two-regime latent mixture model across the five hubs (invariant regime feature covariances and regression surfaces with hub-varying regime priors) and adapt each 2027 module's latent prior from its unlabelled multivariate feature covariance before evaluating Bayes-posterior unit costs.",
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
                "said_out_loud": "Fit a covariate-gated window-level shared-volatility scale mixture on historical 5-lane residual sums of squares and integrate exact 12-lane Poisson-Binomial co-exceedance (>= 6 of 12 lanes |Y| > 32.0) over the conditional volatility regimes.",
                "steps_left": 4, "precedents": ["L152", "L109"],
                "sides": {"over": combine_risk(s1_gold_p, s2_gold_c, s3_over_q)},
                "one_fact_shortcut": {
                    "members": combine_risk(s1_gold_p, s2_gold_c, s3_ofs_q),
                    "figures": {
                        "F3_q_Core": s3_ofs_q["Core-Sorting"], "F3_q_Cold": s3_ofs_q["Cold-Chain"],
                        "F3_q_Peak": s3_ofs_q["Peak-Automated"],
                    },
                },
            },
        },
        "lattice": lat,
        "falsification": {
            "check": "Combined historical cross-hub ANOVA excess (S1 |F_env-1| + S2 |F_mix-1|) + S3 5-lane joint co-exceedance calibration error",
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
        print(f"=== ARCHITECTURE 22 SEED {seed} DIAGNOSTICS ===")
        print(f"Step 1 LOHO MSE: ERM={np.mean(loeo_erm):.3f} vs Inv={np.mean(loeo_inv):.3f} ({np.mean(loeo_inv)/np.mean(loeo_erm):.2f}x ERM win!) | F_inv={f_inv.statistic:.2f} vs F_erm={f_erm.statistic:.1f}")
        print(f"  S1 p_surge : Truth={ {m: round(truth_p[m],4) for m in MODULES} } | Gold={ {m: round(s1_gold_p[m],4) for m in MODULES} } | ERM={ {m: round(s1_erm_p[m],4) for m in MODULES} }")
        print(f"Step 2 Pooled 5f-CV R2={cv5_s2_r2:.4f} | Hub ANOVA Pooled F={f2_pooled:.1f} vs Mixture F={s2_diag['f_mix']:.2f} (p={s2_diag['p_mix']:.3f}) | pis={[round(x,3) for x in s2_diag['pis_hub']]}")
        print(f"  S2 C_ctrl  : Truth={ {m: round(truth_c[m],2) for m in MODULES} } | Gold={ {m: round(s2_gold_c[m],2) for m in MODULES} }")
        print(f"               Poly2={ {m: round(s2_poly2_c[m],2) for m in MODULES} } | GBDT={ {m: round(s2_gbdt_c[m],2) for m in MODULES} } | IWERM={ {m: round(s2_iwerm_c[m],2) for m in MODULES} } | BayesTr={ {m: round(s2_bayes_tr_c[m],2) for m in MODULES} }")
        print(f"Step 3 Cross-lane Corr: Pearson={r3_pearson:+.4f}, Spearman={r3_spearman:+.4f}, ICC={r3_icc:+.4f} | |e|={r3_abs:+.4f}, e^2={r3_sq:+.4f} | Hist5 P(>=4/5): Obs={obs3_ge4:.4f}, Gold={s3_diag['hist_ge4']:.4f}, Ind1D={i1d3_ge4:.4f}")
        print(f"  S3 q_esc   : Truth={ {m: round(truth_q[m],4) for m in MODULES} } | Gold={ {m: round(s3_gold_q[m],4) for m in MODULES} }")
        print(f"               IndG={ {m: round(s3_indg_q[m],4) for m in MODULES} } | Logit={ {m: round(s3_logit_q[m],4) for m in MODULES} } | HetG={ {m: round(s3_hetg_q[m],4) for m in MODULES} } | UncondEM={ {m: round(s3_uncond_q[m],4) for m in MODULES} }")
        print(f"Combine R_m (EUR M, ceiling {RISK_CEILING}):")
        print(f"  Truth      : { {m: round(truth_R[m],3) for m in MODULES} } -> {deploy_set(truth_R)}")
        print(f"  Golden     : { {m: round(gold_R[m],3) for m in MODULES} } -> {gold_deploy}")
        print(f"  Cartesian  : {cart_count} valid crosses, {cart_flips} flips | Env={ {m: (round(min(fam_R[m]),3), round(max(fam_R[m]),3)) for m in MODULES} }")
        print(f"  Adversary Battery ({len(adversaries)} real-ML adversaries): {'ALL 17 DEFEATED (0 CRACKED CALL!)' if not adv_failures else adv_failures}")

    if adv_failures:
        print("HARD ADVERSARY / ORACLE GATE FAILED:", adv_failures)
        sys.exit(2)
    return spec


if __name__ == "__main__":
    seed_arg = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else DEFAULT_SEED
    spec = run_core(seed_arg, verbose=True)
    sys.exit(corelib.run(spec))
