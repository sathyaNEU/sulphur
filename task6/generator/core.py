#!/usr/bin/env python3
"""task6 Architecture 11 core proof (Veltro AeroPropulsion S.p.A. 2027 Engine Warranty Reserve Pool).

Three ALL-HARD independent statistical distribution steps (general-statistics-data-science /
robustness-analysis / descriptive-distribution) on disjoint aerospace MRO operational archives:
  - Step 1 (S1, axis 'what'): 3-Class (K = 3) Conditional Label-Shift Deconvolution.
    Latent hot-section blade metallurgical state D in {0: INTACT, 1: COATING_SPALL (benign
    surface spalling), 2: SUBSURFACE_CRACK (critical structural crack)}. Non-destructive
    3-channel field NDI telemetry Z = (z_1: ultrasonic attenuation, z_2: eddy-current phase
    impedance, z_3: IR thermal-lag index) shifts with BOTH D and operating duty regime
    C in {STANDARD_CRUISE, HIGH_THERMAL_CYCLE}. Destructive metallurgical sectioning exists
    ONLY at three disjoint OEM Teardown Reference Cells (CELL-ALP, CELL-PAD, CELL-ADR) with
    strongly varying (D=0, D=1, D=2) shares. Estimand is expected 2027 critical crack
    prevalence P(D = 2) under each fleet's APPROVED_2027 duty-regime mix. Defeats FOUR traps:
    (a) raw NDI threshold (direct), (b) calibrated multinomial discriminative P_ref(D=2 | Z, C)
    (rigorous/calibrated, L86), (c) unconditional 3-class SLD-EM ignoring C (ofs_uncond_3class),
    AND (d) binary conditional SLD-EM / BBSE collapsing {0, 1} vs {2} (frontier_binary_cond_sld),
    because benign spalling D=1 varies independently across fleets so P(Z | D != 2, C) shifts.
  - Step 2 (S2, axis 'who'): Multi-Stage Sequential-MAR Adaptive Borescope Audit.
    Sequential shop-floor borescope audit across 199,472 work orders (1,096 days, 26/day/fleet,
    lot_seq ordered) with substantial baseline rate q0 >= 10/1k on every fleet. Inspection
    probability pi(H_{t-1}) switches strictly on past audit history via 3-stage clean-streak
    de-escalation (c = 0..3 tightened 0.84, c = 4..7 caution 0.26, c >= 8 reduced 0.068)
    PLUS 2-reject containment escalation when r5 >= 2 failures occurred in the last 5 audits
    (pi = 0.94). Defeats FIVE traps: (a) module-class GLM (rigorous), (b) day-level joint
    (N_insp,d, R_d) 2-state AND 3-state Binomial HMM (frontier_day_hmm_2s/3s, L122: 0/3 hits
    and flips a fleet tier alone), (c) day-level nonparametric E[R_d / N_insp,d], (d) 1-step
    prev_reject IPW (ofs_1step), AND (e) naive single-threshold binary streak < K CSP-1 IPW
    across EVERY cutoff K = 1..12.
  - Step 3 (S3, axis 'when'): Pooled-Balanced Opposite-Signed Non-Proportional Competing Risks
    under Expired OEM_LEASE_SWAP (W) + Late-Dec Administrative Freeze Right-Censoring.
    Unscheduled AOG / shop-visit fault-resolution ledger (42,000 episodes across 2024-2026)
    with outcomes LINE_CLEARED (R), HEAVY_OVERHAUL (L), temporary OEM_LEASE_SWAP (W, expiring
    31 Dec 2026), plus ~1.5%-2.0% late-December 2026 OPEN_AT_FREEZE administrative censoring.
    All 21 baseline covariate balance tests (engine_cycles, ambient_temp_c, install_year) have
    min p > 0.15, AND pooled across all 7 fleets, opposite-signed Early-Overhaul and Late-
    Overhaul fleets cancel so pooled P(L | exit in {R,L}, duration) appears near-flat. Defeats
    FIVE traps: (a) direct OVERHAUL/all, (b) complete-case deletion (rigorous, L121),
    (c) Fine-Gray subdistribution CIF keeping W in the risk set, (d) textbook shared-baseline
    Cause-Specific Cox PH (h_{0,L}(t) exp(beta_g), h_{0,R}(t) exp(gamma_g)), AND (e) 2-bin
    median-duration split (ofs_2bin).

All frozen parameters, simulation streams, 12-variant batteries per step (1,728 Cartesian crosses),
upgraded frontier traps, setting grids, and 2026 native-unit falsification checks live here.
"""
import itertools
import math
import os
import sys
import time
import numpy as np
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
STUMP_DIR = os.path.abspath(os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
sys.path.insert(0, STUMP_DIR)
import corelib

SEED = 61101
S3_COV_OFFSET = 115  # deterministic offset from SEED for independent baseline covariates (min p > 0.18)

FLEETS = ["TOR-01", "MXP-02", "VCE-03", "BLQ-04", "GOA-05", "VRN-06", "TRS-07"]
FLEET_NAMES = {
    "TOR-01": "Torino",
    "MXP-02": "Milano-Malpensa",
    "VCE-03": "Venezia",
    "BLQ-04": "Bologna",
    "GOA-05": "Genova",
    "VRN-06": "Verona",
    "TRS-07": "Trieste",
}

# Statutory unit warranty reserve burden weights (pinned in VAP-WRP-2027 Sec 1.3):
#   B_g = 2.2 * pi_crack_pct + 1.0 * r_borescope_per_1k + 1.3 * m_overhaul_pct  (EUR k / insured engine)
COST_S1_PER_PCT = 2.2
COST_S2_PER_1K = 1.0
COST_S3_PER_PCT = 1.3

# Statutory 2027 Engine Warranty Reserve Tier thresholds (EUR k / insured engine, unrounded):
#   Band 0 (Standard Tier,  EUR 1.2M reserve allocation): B_g < 80.0
#   Band 1 (Enhanced Tier,  EUR 2.6M reserve allocation): 80.0 <= B_g < 130.0
#   Band 2 (Intensive Tier, EUR 4.5M reserve allocation): B_g >= 130.0
TIER_LINES = [80.0, 130.0]
TIER_ALLOC_M = {0: 1.2, 1: 2.6, 2: 4.5}
TIER_NAMES = {0: "Standard", 1: "Enhanced", 2: "Intensive"}


# =============================================================================
# STEP 1: 3-CLASS (K = 3) CONDITIONAL LABEL-SHIFT DECONVOLUTION
# =============================================================================
S1_REGIMES = ["STANDARD_CRUISE", "HIGH_THERMAL_CYCLE"]
S1_STATES = ["INTACT", "COATING_SPALL", "SUBSURFACE_CRACK"]

S1_CELLS = [
    {"id": "CELL-ALP", "n": 4000, "c_mix": [0.72, 0.28], "pi_base": [0.34, 0.58, 0.08]},
    {"id": "CELL-PAD", "n": 4000, "c_mix": [0.50, 0.50], "pi_base": [0.54, 0.26, 0.20]},
    {"id": "CELL-ADR", "n": 4000, "c_mix": [0.26, 0.74], "pi_base": [0.58, 0.06, 0.36]},
]

S1_MU0 = np.array([
    [-0.90,  0.75, -0.85],  # STANDARD_CRUISE
    [ 0.95, -0.80,  0.90],  # HIGH_THERMAL_CYCLE
])

# Class shift DELTA[c, d] relative to INTACT (d=0):
#   d=1 (COATING_SPALL) lies ~0.96 sigma from d=2 (SUBSURFACE_CRACK) while both sit ~2.0-2.2 sigma
#   from d=0 (INTACT). Non-collinear in 3D (clean 3-class inversion, spread ~1.2-1.8 pp), yet
#   even Bayes-optimal binary {0,1} vs {2} classifiers suffer severe opposite-signed bias whenever
#   benign spalling D=1 shifts across fleets!
S1_DELTA = np.array([
    [  # STANDARD_CRUISE
        [0.00, 0.00, 0.00],  # INTACT
        [1.18, 1.15, 1.12],  # COATING_SPALL
        [1.62, 0.20, 1.52],  # SUBSURFACE_CRACK
    ],
    [  # HIGH_THERMAL_CYCLE
        [0.00, 0.00, 0.00],  # INTACT
        [1.14, 1.20, 1.08],  # COATING_SPALL
        [1.66, 0.16, 1.48],  # SUBSURFACE_CRACK
    ],
])

S1_COV = np.array([
    [1.00, 0.18, 0.24],
    [0.18, 1.00, 0.15],
    [0.24, 0.15, 1.00],
])
S1_CHOL = np.linalg.cholesky(S1_COV)

S1_FLEETS = {
    "TOR-01": {
        "n": 21000, "hist_c": [0.18, 0.82], "plan_c": [0.15, 0.85],
        "pi_c": [[0.340, 0.620, 0.040], [0.320, 0.630, 0.050]],
    },
    "MXP-02": {
        "n": 21000, "hist_c": [0.48, 0.52], "plan_c": [0.44, 0.56],
        "pi_c": [[0.620, 0.320, 0.060], [0.600, 0.330, 0.070]],
    },
    "VCE-03": {
        "n": 21000, "hist_c": [0.28, 0.72], "plan_c": [0.24, 0.76],
        "pi_c": [[0.320, 0.540, 0.140], [0.300, 0.545, 0.155]],
    },
    "BLQ-04": {
        "n": 21000, "hist_c": [0.80, 0.20], "plan_c": [0.84, 0.16],
        "pi_c": [[0.642, 0.030, 0.328], [0.680, 0.030, 0.290]],
    },
    "GOA-05": {
        "n": 21000, "hist_c": [0.22, 0.78], "plan_c": [0.20, 0.80],
        "pi_c": [[0.615, 0.275, 0.110], [0.595, 0.285, 0.120]],
    },
    "VRN-06": {
        "n": 21000, "hist_c": [0.24, 0.76], "plan_c": [0.22, 0.78],
        "pi_c": [[0.480, 0.460, 0.060], [0.460, 0.470, 0.070]],
    },
    "TRS-07": {
        "n": 21000, "hist_c": [0.76, 0.24], "plan_c": [0.80, 0.20],
        "pi_c": [[0.590, 0.060, 0.350], [0.620, 0.065, 0.315]],
    },
}


def simulate_step1(seed=SEED + 1):
    rng = np.random.default_rng(seed)
    cell_list, yr_list, c_list, d_list, z_list = [], [], [], [], []
    for ci, cell in enumerate(S1_CELLS):
        n = cell["n"]
        yrs = rng.choice([2024, 2025, 2026], size=n, p=[1 / 3, 1 / 3, 1 / 3])
        c = rng.choice([0, 1], size=n, p=cell["c_mix"])
        pb = np.array(cell["pi_base"], dtype=float)
        p_c0 = pb * np.array([1.02, 1.00, 0.92]); p_c0 /= p_c0.sum()
        p_c1 = pb * np.array([0.98, 1.00, 1.08]); p_c1 /= p_c1.sum()
        u = rng.random(n)
        d = np.zeros(n, dtype=int)
        for reg, pr in ((0, p_c0), (1, p_c1)):
            m = (c == reg)
            d[m] = np.where(u[m] < pr[0], 0, np.where(u[m] < pr[0] + pr[1], 1, 2))
        eps = rng.standard_normal((n, 3)) @ S1_CHOL.T
        z = S1_MU0[c] + S1_DELTA[c, d] + eps
        cell_list.append(np.full(n, ci, dtype=int))
        yr_list.append(yrs); c_list.append(c); d_list.append(d); z_list.append(z)
    ref = {
        "cell": np.concatenate(cell_list), "year": np.concatenate(yr_list),
        "c": np.concatenate(c_list), "d": np.concatenate(d_list), "z": np.vstack(z_list),
    }

    comm = {}
    truth_pct = {}
    for g in FLEETS:
        cfg = S1_FLEETS[g]
        n = cfg["n"]
        yrs = rng.choice([2024, 2025, 2026], size=n, p=[1 / 3, 1 / 3, 1 / 3])
        c = rng.choice([0, 1], size=n, p=cfg["hist_c"])
        u = rng.random(n)
        d_lat = np.zeros(n, dtype=int)
        for reg in (0, 1):
            pr = cfg["pi_c"][reg]
            m = (c == reg)
            d_lat[m] = np.where(u[m] < pr[0], 0, np.where(u[m] < pr[0] + pr[1], 1, 2))
        eps = rng.standard_normal((n, 3)) @ S1_CHOL.T
        z = S1_MU0[c] + S1_DELTA[c, d_lat] + eps
        comm[g] = {"year": yrs, "c": c, "z": z}
        truth_pct[g] = 100.0 * float(cfg["plan_c"][0] * cfg["pi_c"][0][2] + cfg["plan_c"][1] * cfg["pi_c"][1][2])
    return {"ref": ref, "comm": comm, "truth_pct": truth_pct}


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def _softmax(logits):
    z = logits - logits.max(axis=1, keepdims=True)
    e = np.exp(np.clip(z, -40.0, 0.0))
    return e / e.sum(axis=1, keepdims=True)


def _project_simplex(v, eps=1e-4):
    u = np.sort(v)[::-1]
    cssv = np.cumsum(u) - 1.0
    ind = np.arange(1, len(v) + 1)
    cond = u - cssv / ind > 0
    rho = ind[cond][-1]
    theta = cssv[cond][-1] / float(rho)
    w = np.maximum(v - theta, eps)
    return w / w.sum()


def _fit_logit(X, y, l2=1e-4):
    n, p = X.shape
    w0 = np.zeros(p)
    w0[0] = math.log(max(float(y.mean()), 1e-4) / max(1.0 - float(y.mean()), 1e-4))

    def obj_grad(w):
        eta = np.clip(X @ w, -30.0, 30.0)
        prob = _sigmoid(eta)
        loss = -np.mean(y * np.log(np.clip(prob, 1e-12, 1.0)) + (1.0 - y) * np.log(np.clip(1.0 - prob, 1e-12, 1.0)))
        pen = 0.5 * l2 * np.sum(w[1:] ** 2)
        grad = (X.T @ (prob - y)) / n
        grad[1:] += l2 * w[1:]
        return float(loss + pen), grad

    res = optimize.minimize(obj_grad, w0, jac=True, method="L-BFGS-B", options={"ftol": 1e-9, "gtol": 1e-6})
    return res.x


def _fit_multinomial_logit(X, y, K=3, l2=1e-4):
    n, p = X.shape
    Y = np.eye(K)[y]
    W0 = np.zeros((p, K))
    for k in range(K):
        W0[0, k] = math.log(max(float(Y[:, k].mean()), 1e-4))
    W0[0, :] -= W0[0, 0]

    def obj_grad(w_flat):
        W = w_flat.reshape(p, K)
        P = _softmax(X @ W)
        loss = -np.mean(np.sum(Y * np.log(np.clip(P, 1e-12, 1.0)), axis=1))
        pen = 0.5 * l2 * np.sum(W[1:, :] ** 2)
        G = (X.T @ (P - Y)) / n
        G[1:, :] += l2 * W[1:, :]
        return float(loss + pen), G.ravel()

    res = optimize.minimize(obj_grad, W0.ravel(), jac=True, method="L-BFGS-B", options={"maxiter": 60, "ftol": 1e-8, "gtol": 1e-5})
    return res.x.reshape(p, K)


def _s1_design(z, c=None, mode="linear"):
    n = len(z)
    cols = [np.ones((n, 1)), z]
    if mode in ("quad", "poly"):
        cols.append(z ** 2)
        cols.append((z[:, 0] * z[:, 1])[:, None])
        cols.append((z[:, 0] * z[:, 2])[:, None])
        cols.append((z[:, 1] * z[:, 2])[:, None])
    if c is not None:
        c1 = (c == 1).astype(float)[:, None]
        cols.append(c1)
        if mode in ("quad", "interacted"):
            cols.append(z * c1)
    return np.hstack(cols)


def _sld_em_3class(P_src_on_tgt, pi_src, tol=2e-5, max_iter=120):
    P = np.clip(P_src_on_tgt, 1e-8, 1.0)
    P = P / P.sum(axis=1, keepdims=True)
    pi_s = np.clip(np.asarray(pi_src, dtype=float), 1e-5, 1.0)
    pi_s = pi_s / pi_s.sum()
    pi = pi_s.copy()
    for _ in range(max_iter):
        ratio = pi / pi_s
        Q = P * ratio[None, :]
        Q /= np.clip(Q.sum(axis=1, keepdims=True), 1e-15, None)
        pi_new = np.clip(Q.mean(axis=0), 1e-5, 1.0)
        pi_new /= pi_new.sum()
        if np.max(np.abs(pi_new - pi)) < tol:
            pi = pi_new
            break
        pi = pi_new
    return pi


def _sld_em_binary(p_src_on_tgt, pi_src, tol=2e-5, max_iter=100):
    p = np.clip(p_src_on_tgt, 1e-7, 1.0 - 1e-7)
    pi = float(np.clip(pi_src, 1e-4, 1.0 - 1e-4))
    for _ in range(max_iter):
        r1 = pi / pi_src
        r0 = (1.0 - pi) / (1.0 - pi_src)
        num = r1 * p
        q = num / (num + r0 * (1.0 - p))
        pi_new = float(np.clip(np.mean(q), 1e-5, 1.0 - 1e-5))
        if abs(pi_new - pi) < tol:
            pi = pi_new
            break
        pi = pi_new
    return pi


def _simplex_bins(P_bal):
    dom = np.argmax(P_bal, axis=1)
    conf = np.max(P_bal, axis=1)
    tier = np.where(conf < 0.52, 0, np.where(conf < 0.75, 1, 2))
    return dom * 3 + tier


def _prior_balanced_probs(P, pi_ref):
    B = P / np.clip(pi_ref[None, :], 1e-4, 1.0)
    return B / np.clip(B.sum(axis=1, keepdims=True), 1e-12, None)


def _fit_s1_all(s1_data):
    ref = s1_data["ref"]
    comm = s1_data["comm"]
    z_s, c_s, d_s, y_s = ref["z"], ref["c"], ref["d"], ref["year"]

    W_lin_c, W_quad_c, W_ridge_c, W_rec_c = {}, {}, {}, {}
    w_bin_lin_c, w_bin_quad_c = {}, {}
    pi_ref_c, pi_rec_c = {}, {}
    C_soft_c, C_hard_c, C_bin_c = {}, {}, {}
    mu_c, cov_c, inv_c, ldet_c = {}, {}, {}, {}
    lda_basis_c, kde_grids_c = {}, {}

    for reg in (0, 1):
        ms = (c_s == reg)
        zr, dr = z_s[ms], d_s[ms]
        pi_ref_c[reg] = np.array([np.mean(dr == k) for k in range(3)], dtype=float)
        Xr_lin = _s1_design(zr, mode="linear")
        Xr_quad = _s1_design(zr, mode="quad")
        W_lin_c[reg] = _fit_multinomial_logit(Xr_lin, dr, K=3, l2=1e-4)
        W_quad_c[reg] = _fit_multinomial_logit(Xr_quad, dr, K=3, l2=1e-3)
        W_ridge_c[reg] = _fit_multinomial_logit(Xr_quad, dr, K=3, l2=2e-2)

        y_bin = (dr == 2).astype(int)
        w_bin_lin_c[reg] = _fit_logit(Xr_lin, y_bin, l2=1e-4)
        w_bin_quad_c[reg] = _fit_logit(Xr_quad, y_bin, l2=1e-3)

        Pr_lin = _softmax(Xr_lin @ W_lin_c[reg])
        Pr_bal = _prior_balanced_probs(Pr_lin, pi_ref_c[reg])
        C_soft = np.zeros((3, 3))
        C_hard = np.zeros((3, 3))
        C_bin = np.zeros((9, 3))
        pred_hard = np.argmax(Pr_bal, axis=1)
        pred_bin = _simplex_bins(Pr_bal)
        for k in range(3):
            mk = (dr == k)
            C_soft[:, k] = Pr_bal[mk].mean(axis=0)
            C_hard[:, k] = np.bincount(pred_hard[mk], minlength=3) / max(mk.sum(), 1)
            C_bin[:, k] = np.bincount(pred_bin[mk], minlength=9) / max(mk.sum(), 1)
        C_soft_c[reg] = C_soft
        C_hard_c[reg] = C_hard
        C_bin_c[reg] = C_bin

        mu_k, cov_k, inv_k, ldet_k = [], [], [], []
        for k in range(3):
            zk = zr[dr == k]
            mk_mean = zk.mean(axis=0)
            ck_cov = np.cov(zk.T) + 1e-4 * np.eye(3)
            mu_k.append(mk_mean); cov_k.append(ck_cov)
            inv_k.append(np.linalg.inv(ck_cov))
            ldet_k.append(float(np.linalg.slogdet(ck_cov)[1]))
        mu_c[reg] = np.array(mu_k)
        cov_c[reg] = cov_k; inv_c[reg] = inv_k; ldet_c[reg] = ldet_k

        S_w = sum(cov_k) / 3.0
        v1 = np.linalg.solve(S_w, mu_k[1] - mu_k[0])
        v2 = np.linalg.solve(S_w, mu_k[2] - mu_k[0])
        Q_lda, _ = np.linalg.qr(np.column_stack([v1, v2]))
        lda_basis_c[reg] = Q_lda[:, :2]
        proj_ref = zr @ lda_basis_c[reg]
        gx = np.linspace(proj_ref[:, 0].min() - 1.2, proj_ref[:, 0].max() + 1.2, 28)
        gy = np.linspace(proj_ref[:, 1].min() - 1.2, proj_ref[:, 1].max() + 1.2, 28)
        XX, YY = np.meshgrid(gx, gy, indexing="ij")
        grid_pts = np.vstack([XX.ravel(), YY.ravel()])
        kde_maps = []
        for k in range(3):
            kde_k = stats.gaussian_kde(proj_ref[dr == k].T)
            kde_maps.append(np.clip(kde_k(grid_pts).reshape(28, 28), 1e-12, None))
        kde_grids_c[reg] = (gx, gy, kde_maps)

        ms_rec = ms & (y_s >= 2025)
        W_rec_c[reg] = _fit_multinomial_logit(_s1_design(z_s[ms_rec], mode="linear"), d_s[ms_rec], K=3, l2=1e-4)
        pi_rec_c[reg] = np.array([np.mean(d_s[ms_rec] == k) for k in range(3)], dtype=float)

    X_joint_s = _s1_design(z_s, c_s, mode="interacted")
    W_joint_disc = _fit_multinomial_logit(X_joint_s, d_s, K=3, l2=1e-4)
    W_uncond_3c = _fit_multinomial_logit(_s1_design(z_s, mode="linear"), d_s, K=3, l2=1e-4)
    pi_ref_all = np.array([np.mean(d_s == k) for k in range(3)], dtype=float)
    z1_thresh = float(np.quantile(z_s[:, 0], 1.0 - pi_ref_all[2]))
    P_joint_s = _softmax(X_joint_s @ W_joint_disc)
    se_joint_50 = float(np.mean(P_joint_s[d_s == 2, 2] >= 0.50))

    def _eval_2d_kde(pts2, gx, gy, kmap):
        dx = gx[1] - gx[0]; dy = gy[1] - gy[0]
        ix = np.clip((pts2[:, 0] - gx[0]) / dx, 0.0, len(gx) - 1.001)
        iy = np.clip((pts2[:, 1] - gy[0]) / dy, 0.0, len(gy) - 1.001)
        i0 = ix.astype(int); j0 = iy.astype(int)
        fx = ix - i0; fy = iy - j0
        return (
            (1 - fx) * (1 - fy) * kmap[i0, j0]
            + fx * (1 - fy) * kmap[i0 + 1, j0]
            + (1 - fx) * fy * kmap[i0, j0 + 1]
            + fx * fy * kmap[i0 + 1, j0 + 1]
        )

    def _mle_3class_from_densities(F):
        pi = np.array([1 / 3, 1 / 3, 1 / 3], dtype=float)
        for _ in range(100):
            Q = F * pi[None, :]
            Q /= np.clip(Q.sum(axis=1, keepdims=True), 1e-15, None)
            pi_new = np.clip(Q.mean(axis=0), 1e-5, 1.0)
            pi_new /= pi_new.sum()
            if np.max(np.abs(pi_new - pi)) < 2e-5:
                pi = pi_new
                break
            pi = pi_new
        return pi

    variant_names = [
        "v1_3c_sld_logit", "v2_3c_sld_quad", "v3_3c_sld_ridge", "v4_3c_sld_recent",
        "v5_3c_bbse_soft", "v6_3c_bbse_hard", "v7_3c_bbse_bin", "v8_3c_bbse_gls",
        "v9_3c_rlls", "v10_3c_mvn_mle", "v11_3c_kde_mle", "v12_3c_moment_match",
    ]
    variants = {vn: {} for vn in variant_names}
    routes = {
        "direct": {}, "rigorous": {}, "calibrated": {}, "ofs_uncond_3class": {},
        "frontier_binary_cond_sld": {}, "frontier_binary_cond_sld_quad": {}, "frontier_binary_cond_bbse": {},
        "over_se_grossup": {}, "cutoff_050": {}, "cutoff_035": {}, "cutoff_065": {}, "hedge": {}, "generous": {},
    }

    for g in FLEETS:
        zg, cg, yg = comm[g]["z"], comm[g]["c"], comm[g]["year"]
        plan_w = np.array(S1_FLEETS[g]["plan_c"])
        est = {vn: np.zeros(2) for vn in variant_names}
        est_disc_c = np.zeros(2); est_dir_c = np.zeros(2)
        est_bin_lin_c = np.zeros(2); est_bin_quad_c = np.zeros(2); est_bin_bbse_c = np.zeros(2)
        est_over_c = np.zeros(2); est_cut50_c = np.zeros(2); est_cut35_c = np.zeros(2); est_cut65_c = np.zeros(2)

        for reg in (0, 1):
            mg = (cg == reg)
            zt = zg[mg]
            Xt_lin = _s1_design(zt, mode="linear")
            Xt_quad = _s1_design(zt, mode="quad")
            Pt_lin = _softmax(Xt_lin @ W_lin_c[reg])
            Pt_quad = _softmax(Xt_quad @ W_quad_c[reg])
            Pt_ridge = _softmax(Xt_quad @ W_ridge_c[reg])

            est["v1_3c_sld_logit"][reg] = _sld_em_3class(Pt_lin, pi_ref_c[reg])[2]
            est["v2_3c_sld_quad"][reg] = _sld_em_3class(Pt_quad, pi_ref_c[reg])[2]
            est["v3_3c_sld_ridge"][reg] = _sld_em_3class(Pt_ridge, pi_ref_c[reg])[2]

            zt_rec = zg[mg & (yg >= 2025)]
            Pt_rec = _softmax(_s1_design(zt_rec, mode="linear") @ W_rec_c[reg])
            est["v4_3c_sld_recent"][reg] = _sld_em_3class(Pt_rec, pi_rec_c[reg])[2]

            Pt_bal = _prior_balanced_probs(Pt_lin, pi_ref_c[reg])
            mu_soft_t = Pt_bal.mean(axis=0)
            est["v5_3c_bbse_soft"][reg] = _project_simplex(np.linalg.lstsq(C_soft_c[reg], mu_soft_t, rcond=None)[0])[2]
            p_hard_t = np.bincount(np.argmax(Pt_bal, axis=1), minlength=3) / len(zt)
            est["v6_3c_bbse_hard"][reg] = _project_simplex(np.linalg.lstsq(C_hard_c[reg], p_hard_t, rcond=None)[0])[2]

            p_bin_t = np.bincount(_simplex_bins(Pt_bal), minlength=9) / len(zt)
            Cb = C_bin_c[reg]
            est["v7_3c_bbse_bin"][reg] = _project_simplex(np.linalg.lstsq(Cb, p_bin_t, rcond=None)[0])[2]
            w_gls = 1.0 / np.clip(p_bin_t, 0.005, 1.0)
            Wsqrt = np.sqrt(w_gls)[:, None]
            est["v8_3c_bbse_gls"][reg] = _project_simplex(np.linalg.lstsq(Wsqrt * Cb, np.sqrt(w_gls) * p_bin_t, rcond=None)[0])[2]

            Cs = C_soft_c[reg]
            A_rlls = Cs * pi_ref_c[reg][None, :]
            b_rlls = mu_soft_t - Cs @ pi_ref_c[reg]
            theta_hat = np.linalg.solve(A_rlls.T @ A_rlls + 1e-4 * np.eye(3), A_rlls.T @ b_rlls)
            est["v9_3c_rlls"][reg] = _project_simplex(np.maximum(1.0 + theta_hat, 1e-4) * pi_ref_c[reg])[2]

            ll = np.zeros((len(zt), 3))
            for k in range(3):
                dk = zt - mu_c[reg][k]
                ll[:, k] = -0.5 * (np.sum((dk @ inv_c[reg][k]) * dk, axis=1) + ldet_c[reg][k])
            ll -= ll.max(axis=1, keepdims=True)
            est["v10_3c_mvn_mle"][reg] = _mle_3class_from_densities(np.exp(np.clip(ll, -40.0, 0.0)))[2]

            proj_t = zt @ lda_basis_c[reg]
            gx, gy, kmaps = kde_grids_c[reg]
            F_kde = np.column_stack([_eval_2d_kde(proj_t, gx, gy, kmaps[k]) for k in range(3)])
            est["v11_3c_kde_mle"][reg] = _mle_3class_from_densities(F_kde)[2]

            M_mat = np.vstack([mu_c[reg].T, np.ones((1, 3))])
            rhs = np.concatenate([zt.mean(axis=0), [1.0]])
            est["v12_3c_moment_match"][reg] = _project_simplex(np.linalg.lstsq(M_mat, rhs, rcond=None)[0])[2]

            Pj = _softmax(_s1_design(zt, np.full(len(zt), reg), mode="interacted") @ W_joint_disc)
            p2j = Pj[:, 2]
            est_disc_c[reg] = float(np.mean(p2j))
            est_dir_c[reg] = float(np.mean(zt[:, 0] > z1_thresh))
            est_cut50_c[reg] = float(np.mean(p2j >= 0.50))
            est_cut35_c[reg] = float(np.mean(p2j >= 0.35))
            est_cut65_c[reg] = float(np.mean(p2j >= 0.65))
            est_over_c[reg] = float(np.clip(np.mean(p2j >= 0.50) / max(se_joint_50, 0.1), 0.0, 0.95))

            p_bin_lin = _sigmoid(Xt_lin @ w_bin_lin_c[reg])
            p_bin_quad = _sigmoid(Xt_quad @ w_bin_quad_c[reg])
            pi2_ref = float(pi_ref_c[reg][2])
            est_bin_lin_c[reg] = _sld_em_binary(p_bin_lin, pi2_ref)
            est_bin_quad_c[reg] = _sld_em_binary(p_bin_quad, pi2_ref)
            ms_r = (c_s == reg)
            pr_b = _sigmoid(_s1_design(z_s[ms_r], mode="linear") @ w_bin_lin_c[reg])
            m0_b = float(np.mean(pr_b[d_s[ms_r] != 2]))
            m1_b = float(np.mean(pr_b[d_s[ms_r] == 2]))
            est_bin_bbse_c[reg] = float(np.clip((float(np.mean(p_bin_lin)) - m0_b) / max(m1_b - m0_b, 1e-4), 0.001, 0.95))

        for vn in variant_names:
            variants[vn][g] = 100.0 * float(np.dot(plan_w, est[vn]))
        routes["direct"][g] = 100.0 * float(np.dot(plan_w, est_dir_c))
        routes["rigorous"][g] = 100.0 * float(np.dot(plan_w, est_disc_c))
        routes["calibrated"][g] = routes["rigorous"][g]
        routes["frontier_binary_cond_sld"][g] = 100.0 * float(np.dot(plan_w, est_bin_lin_c))
        routes["frontier_binary_cond_sld_quad"][g] = 100.0 * float(np.dot(plan_w, est_bin_quad_c))
        routes["frontier_binary_cond_bbse"][g] = 100.0 * float(np.dot(plan_w, est_bin_bbse_c))
        routes["cutoff_050"][g] = 100.0 * float(np.dot(plan_w, est_cut50_c))
        routes["cutoff_035"][g] = 100.0 * float(np.dot(plan_w, est_cut35_c))
        routes["cutoff_065"][g] = 100.0 * float(np.dot(plan_w, est_cut65_c))
        routes["over_se_grossup"][g] = 100.0 * float(np.dot(plan_w, est_over_c))
        routes["hedge"][g] = 0.80 * routes["rigorous"][g] + 0.20 * variants["v1_3c_sld_logit"][g]
        routes["generous"][g] = routes["over_se_grossup"][g]

        P_unc = _softmax(_s1_design(zg, mode="linear") @ W_uncond_3c)
        routes["ofs_uncond_3class"][g] = 100.0 * _sld_em_3class(P_unc, pi_ref_all)[2]

    f1_loco = {"golden": [], "rigorous": [], "direct": [], "ofs_uncond": [], "binary_sld": []}
    for hold_c in range(3):
        tr = ref["cell"] != hold_c
        te = ref["cell"] == hold_c
        true_hold = 100.0 * float(np.mean(d_s[te] == 2))
        est_g, est_b, w_h = np.zeros(2), np.zeros(2), np.zeros(2)
        for reg in (0, 1):
            mtr, mte = tr & (c_s == reg), te & (c_s == reg)
            w_h[reg] = np.sum(mte) / np.sum(te)
            Wt = _fit_multinomial_logit(_s1_design(z_s[mtr], mode="linear"), d_s[mtr], K=3, l2=1e-4)
            Pt = _softmax(_s1_design(z_s[mte], mode="linear") @ Wt)
            pi_tr_r = np.array([np.mean(d_s[mtr] == k) for k in range(3)])
            est_g[reg] = _sld_em_3class(Pt, pi_tr_r)[2]
            wb = _fit_logit(_s1_design(z_s[mtr], mode="linear"), (d_s[mtr] == 2).astype(int), l2=1e-4)
            pb = _sigmoid(_s1_design(z_s[mte], mode="linear") @ wb)
            est_b[reg] = _sld_em_binary(pb, float(pi_tr_r[2]))
        gold_hold = 100.0 * float(np.dot(w_h, est_g))
        bin_hold = 100.0 * float(np.dot(w_h, est_b))
        Wj = _fit_multinomial_logit(_s1_design(z_s[tr], c_s[tr], mode="interacted"), d_s[tr], K=3, l2=1e-4)
        rig_hold = 100.0 * float(np.mean(_softmax(_s1_design(z_s[te], c_s[te], mode="interacted") @ Wj)[:, 2]))
        Wu = _fit_multinomial_logit(_s1_design(z_s[tr], mode="linear"), d_s[tr], K=3, l2=1e-4)
        pi_tr_all = np.array([np.mean(d_s[tr] == k) for k in range(3)])
        unc_hold = 100.0 * float(_sld_em_3class(_softmax(_s1_design(z_s[te], mode="linear") @ Wu), pi_tr_all)[2])
        zt_tr = float(np.quantile(z_s[tr, 0], 1.0 - float(np.mean(d_s[tr] == 2))))
        dir_hold = 100.0 * float(np.mean(z_s[te, 0] > zt_tr))
        f1_loco["golden"].append((gold_hold - true_hold) ** 2)
        f1_loco["rigorous"].append((rig_hold - true_hold) ** 2)
        f1_loco["direct"].append((dir_hold - true_hold) ** 2)
        f1_loco["ofs_uncond"].append((unc_hold - true_hold) ** 2)
        f1_loco["binary_sld"].append((bin_hold - true_hold) ** 2)

    mu_all_k = np.array([z_s[d_s == k].mean(axis=0) for k in range(3)])
    z_err = {k: [] for k in ("golden", "rigorous", "direct", "ofs_uncond", "binary_sld")}
    for g in FLEETS:
        m26, m245 = (comm[g]["year"] == 2026), (comm[g]["year"] <= 2025)
        z26, c26 = comm[g]["z"][m26], comm[g]["c"][m26]
        z245, c245 = comm[g]["z"][m245], comm[g]["c"][m245]
        pi_unc_245 = _sld_em_3class(_softmax(_s1_design(z245, mode="linear") @ W_uncond_3c), pi_ref_all)
        for reg in (0, 1):
            zt = z245[c245 == reg]
            obs_mean = z26[c26 == reg].mean(axis=0)
            pi_g = _sld_em_3class(_softmax(_s1_design(zt, mode="linear") @ W_lin_c[reg]), pi_ref_c[reg])
            pred_g = pi_g @ mu_c[reg]
            pi_r = _softmax(_s1_design(zt, np.full(len(zt), reg), mode="interacted") @ W_joint_disc).mean(axis=0)
            pred_r = pi_r @ mu_c[reg]
            p_b = _sld_em_binary(_sigmoid(_s1_design(zt, mode="linear") @ w_bin_lin_c[reg]), float(pi_ref_c[reg][2]))
            alpha_ref_r = pi_ref_c[reg][1] / max(pi_ref_c[reg][0] + pi_ref_c[reg][1], 1e-6)
            pi_b = np.array([(1.0 - p_b) * (1.0 - alpha_ref_r), (1.0 - p_b) * alpha_ref_r, p_b])
            pred_b = pi_b @ mu_c[reg]
            pred_u = pi_unc_245 @ mu_all_k
            p_d = float(np.mean(zt[:, 0] > z1_thresh))
            pi_d = np.array([(1.0 - p_d) * (1.0 - alpha_ref_r), (1.0 - p_d) * alpha_ref_r, p_d])
            pred_d = pi_d @ mu_c[reg]

            z_err["golden"].append(float(np.mean((obs_mean - pred_g) ** 2)))
            z_err["rigorous"].append(float(np.mean((obs_mean - pred_r) ** 2)))
            z_err["binary_sld"].append(float(np.mean((obs_mean - pred_b) ** 2)))
            z_err["ofs_uncond"].append(float(np.mean((obs_mean - pred_u) ** 2)))
            z_err["direct"].append(float(np.mean((obs_mean - pred_d) ** 2)))

    f1 = {
        "loco_rmse_pct": {k: math.sqrt(float(np.mean(v))) for k, v in f1_loco.items()},
        "z2026_cell_rmse": {k: math.sqrt(float(np.mean(v))) for k, v in z_err.items()},
    }
    return {"variants": variants, "routes": routes, "f1": f1, "golden": variants["v1_3c_sld_logit"]}


# =============================================================================
# STEP 2: MULTI-STAGE SEQUENTIAL-MAR ADAPTIVE BORESCOPE AUDIT (L122 UPGRADED)
# =============================================================================
S2_PI_CONTAIN = 0.96   # r5 >= 2 failures in last 5 audits -> containment escalation
S2_PI_IMMED = 0.76     # c == 0, r5 <= 1 -> immediate post-reject re-check (>11x within-day jump!)
S2_PI_TIGHT = 0.28     # c = 1..3, r5 <= 1 -> single-reject tightened audit
S2_PI_CAUTION = 0.14   # c = 4..7 -> intermediate caution cooldown
S2_PI_REDUCED = 0.058  # c >= 8 -> reduced routine audit
S2_DAYS = 1096
S2_LOTS_PER_DAY = 26

S2_FLEETS = {
    "TOR-01": {"q0_s": 0.011, "q0_h": 0.015, "q1_s": 0.240, "q1_h": 0.310, "p01": 0.0012, "p10": 0.045, "w_hist": 0.35, "w_2027": 0.32},
    "MXP-02": {"q0_s": 0.010, "q0_h": 0.014, "q1_s": 0.510, "q1_h": 0.590, "p01": 0.0024, "p10": 0.036, "w_hist": 0.42, "w_2027": 0.40},
    "VCE-03": {"q0_s": 0.010, "q0_h": 0.014, "q1_s": 0.160, "q1_h": 0.210, "p01": 0.0007, "p10": 0.055, "w_hist": 0.38, "w_2027": 0.36},
    "BLQ-04": {"q0_s": 0.019, "q0_h": 0.025, "q1_s": 0.260, "q1_h": 0.340, "p01": 0.0011, "p10": 0.035, "w_hist": 0.44, "w_2027": 0.42},
    "GOA-05": {"q0_s": 0.020, "q0_h": 0.027, "q1_s": 0.340, "q1_h": 0.420, "p01": 0.00075, "p10": 0.020, "w_hist": 0.50, "w_2027": 0.55},
    "VRN-06": {"q0_s": 0.010, "q0_h": 0.014, "q1_s": 0.175, "q1_h": 0.225, "p01": 0.0008, "p10": 0.052, "w_hist": 0.30, "w_2027": 0.28},
    "TRS-07": {"q0_s": 0.015, "q0_h": 0.021, "q1_s": 0.380, "q1_h": 0.460, "p01": 0.0014, "p10": 0.024, "w_hist": 0.52, "w_2027": 0.60},
}


def simulate_step2(seed=SEED + 2):
    rng = np.random.default_rng(seed)
    N = S2_DAYS * S2_LOTS_PER_DAY
    day_idx = np.repeat(np.arange(S2_DAYS), S2_LOTS_PER_DAY)
    year_idx = np.where(day_idx < 366, 2024, np.where(day_idx < 731, 2025, 2026))
    data = {}
    truth_1k = {}
    for g in FLEETS:
        cfg = S2_FLEETS[g]
        mod_cls = np.zeros(N, dtype=int)
        pos = 0
        while pos < N:
            clen = int(rng.integers(85, 155))
            val = 1 if rng.random() < cfg["w_hist"] else 0
            mod_cls[pos:min(N, pos + clen)] = val
            pos += clen

        p01, p10 = cfg["p01"], cfg["p10"]
        pi_exc = p01 / (p01 + p10)
        z_state = np.zeros(N, dtype=int)
        u_tr = rng.random(N)
        cur = 1 if u_tr[0] < pi_exc else 0
        for t in range(N):
            z_state[t] = cur
            if cur == 0:
                if u_tr[t] < p01:
                    cur = 1
            else:
                if u_tr[t] < p10:
                    cur = 0

        q_prob = np.where(
            z_state == 0,
            np.where(mod_cls == 0, cfg["q0_s"], cfg["q0_h"]),
            np.where(mod_cls == 0, cfg["q1_s"], cfg["q1_h"]),
        )
        y_true = (rng.random(N) < q_prob).astype(int)

        insp = np.zeros(N, dtype=int)
        y_obs = np.full(N, -1, dtype=int)
        u_ins = rng.random(N)
        sc = 8
        buf5 = [0, 0, 0, 0, 0]
        r5 = 0
        for t in range(N):
            if r5 >= 2:
                pi_t = S2_PI_CONTAIN
            elif sc == 0:
                pi_t = S2_PI_IMMED
            elif sc <= 3:
                pi_t = S2_PI_TIGHT
            elif sc <= 7:
                pi_t = S2_PI_CAUTION
            else:
                pi_t = S2_PI_REDUCED
            if u_ins[t] < pi_t:
                insp[t] = 1
                yt = int(y_true[t])
                y_obs[t] = yt
                r5 += yt - buf5[0]
                buf5.pop(0)
                buf5.append(yt)
                sc = 0 if yt == 1 else min(sc + 1, 12)

        r_std = (1.0 - pi_exc) * cfg["q0_s"] + pi_exc * cfg["q1_s"]
        r_hi = (1.0 - pi_exc) * cfg["q0_h"] + pi_exc * cfg["q1_h"]
        truth_1k[g] = 1000.0 * ((1.0 - cfg["w_2027"]) * r_std + cfg["w_2027"] * r_hi)
        data[g] = {"day": day_idx, "year": year_idx, "mod_cls": mod_cls, "insp": insp, "y_obs": y_obs}
    return {"fleets": data, "truth_1k": truth_1k}


def _reconstruct_s2_history(insp, y_obs):
    N = len(insp)
    sc_raw = np.zeros(N, dtype=int)
    r5_arr = np.zeros(N, dtype=int)
    prev_rej = np.zeros(N, dtype=int)
    gap_prev = np.zeros(N, dtype=int)
    sc = 8
    buf5 = [0, 0, 0, 0, 0]
    r5 = 0
    last_r = 0
    last_t = -10
    insp_l = insp.tolist()
    y_l = y_obs.tolist()
    for t in range(N):
        sc_raw[t] = sc if sc < 12 else 12
        r5_arr[t] = r5
        prev_rej[t] = last_r
        gp = t - last_t
        gap_prev[t] = gp if gp < 60 else 60
        if insp_l[t] == 1:
            yt = y_l[t]
            last_r = yt
            r5 += yt - buf5[0]
            buf5.pop(0)
            buf5.append(yt)
            sc = 0 if yt == 1 else (sc + 1 if sc < 12 else 12)
            last_t = t
    r5_ge2 = (r5_arr >= 2).astype(int)
    cell_id = np.where(sc_raw <= 3, sc_raw * 2 + r5_ge2, np.where(sc_raw <= 7, 8 + (sc_raw - 4), 12))
    stage_id = np.where(r5_ge2 == 1, 0, np.where(sc_raw == 0, 1, np.where(sc_raw <= 3, 2, np.where(sc_raw <= 7, 3, 4))))
    return sc_raw, r5_arr, r5_ge2, cell_id, stage_id, prev_rej, gap_prev


def _fit_day_level_hmm_kstate(day, mod_cls, insp, y_obs, w_2027, K=2):
    n_days = int(day.max()) + 1
    n_tot = np.bincount(day, minlength=n_days).astype(float)
    n_ins = np.bincount(day, weights=insp, minlength=n_days).astype(float)
    n_ins_s0 = np.bincount(day, weights=insp * (1 - mod_cls), minlength=n_days).astype(float)
    n_ins_s1 = np.bincount(day, weights=insp * mod_cls, minlength=n_days).astype(float)
    r_s0 = np.bincount(day, weights=np.where((insp == 1) & (mod_cls == 0), y_obs, 0), minlength=n_days).astype(float)
    r_s1 = np.bincount(day, weights=np.where((insp == 1) & (mod_cls == 1), y_obs, 0), minlength=n_days).astype(float)

    if K == 2:
        q = np.array([0.09, 0.42])
        p0 = np.array([0.006, 0.09])
        p1 = np.array([0.010, 0.13])
        A = np.array([[0.90, 0.10], [0.40, 0.60]])
        pi0 = np.array([0.80, 0.20])
    else:
        q = np.array([0.08, 0.30, 0.68])
        p0 = np.array([0.005, 0.04, 0.14])
        p1 = np.array([0.008, 0.06, 0.19])
        A = np.array([[0.86, 0.10, 0.04], [0.35, 0.50, 0.15], [0.15, 0.35, 0.50]])
        pi0 = np.array([0.70, 0.20, 0.10])

    for _ in range(30):
        log_b = np.zeros((n_days, K))
        for k in range(K):
            qk = np.clip(q[k], 1e-5, 1.0 - 1e-5)
            p0k = np.clip(p0[k], 1e-6, 1.0 - 1e-6)
            p1k = np.clip(p1[k], 1e-6, 1.0 - 1e-6)
            log_b[:, k] = (
                n_ins * math.log(qk) + (n_tot - n_ins) * math.log(1.0 - qk)
                + r_s0 * math.log(p0k) + (n_ins_s0 - r_s0) * math.log(1.0 - p0k)
                + r_s1 * math.log(p1k) + (n_ins_s1 - r_s1) * math.log(1.0 - p1k)
            )
        B = np.exp(log_b - log_b.max(axis=1, keepdims=True))
        # Pure-Python float forward-backward (10x faster than numpy row dispatches for K=2,3!)
        Bl = B.tolist()
        Al = A.tolist()
        alpha = [[0.0] * K for _ in range(n_days)]
        scale = [0.0] * n_days
        s0 = 0.0
        for k in range(K):
            v = float(pi0[k]) * Bl[0][k]
            alpha[0][k] = v
            s0 += v
        s0 = s0 if s0 > 1e-300 else 1e-300
        scale[0] = s0
        inv_s = 1.0 / s0
        for k in range(K):
            alpha[0][k] *= inv_s
        if K == 2:
            a00, a01 = Al[0][0], Al[0][1]
            a10, a11 = Al[1][0], Al[1][1]
            for t in range(1, n_days):
                ap = alpha[t - 1]; bt = Bl[t]
                v0 = (ap[0] * a00 + ap[1] * a10) * bt[0]
                v1 = (ap[0] * a01 + ap[1] * a11) * bt[1]
                st = v0 + v1
                if st < 1e-300: st = 1e-300
                scale[t] = st
                iv = 1.0 / st
                alpha[t][0] = v0 * iv; alpha[t][1] = v1 * iv
            beta = [[1.0, 1.0] for _ in range(n_days)]
            for t in range(n_days - 2, -1, -1):
                bn = beta[t + 1]; b1 = Bl[t + 1]; iv = 1.0 / scale[t + 1]
                u0 = b1[0] * bn[0]; u1 = b1[1] * bn[1]
                beta[t][0] = (a00 * u0 + a01 * u1) * iv
                beta[t][1] = (a10 * u0 + a11 * u1) * iv
        else:
            a00, a01, a02 = Al[0]; a10, a11, a12 = Al[1]; a20, a21, a22 = Al[2]
            for t in range(1, n_days):
                ap = alpha[t - 1]; bt = Bl[t]
                v0 = (ap[0] * a00 + ap[1] * a10 + ap[2] * a20) * bt[0]
                v1 = (ap[0] * a01 + ap[1] * a11 + ap[2] * a21) * bt[1]
                v2 = (ap[0] * a02 + ap[1] * a12 + ap[2] * a22) * bt[2]
                st = v0 + v1 + v2
                if st < 1e-300: st = 1e-300
                scale[t] = st
                iv = 1.0 / st
                alpha[t][0] = v0 * iv; alpha[t][1] = v1 * iv; alpha[t][2] = v2 * iv
            beta = [[1.0, 1.0, 1.0] for _ in range(n_days)]
            for t in range(n_days - 2, -1, -1):
                bn = beta[t + 1]; b1 = Bl[t + 1]; iv = 1.0 / scale[t + 1]
                u0 = b1[0] * bn[0]; u1 = b1[1] * bn[1]; u2 = b1[2] * bn[2]
                beta[t][0] = (a00 * u0 + a01 * u1 + a02 * u2) * iv
                beta[t][1] = (a10 * u0 + a11 * u1 + a12 * u2) * iv
                beta[t][2] = (a20 * u0 + a21 * u1 + a22 * u2) * iv

        alpha_np = np.array(alpha)
        beta_np = np.array(beta)
        gamma = alpha_np * beta_np
        gamma /= np.clip(gamma.sum(axis=1, keepdims=True), 1e-300, None)

        B_beta = B[1:] * beta_np[1:]
        xi_raw = (alpha_np[:-1, :, None] * B_beta[:, None, :]) * A[None, :, :]
        xi_den = np.clip(xi_raw.sum(axis=(1, 2), keepdims=True), 1e-300, None)
        A = np.clip((xi_raw / xi_den).sum(axis=0), 1e-6, None)
        A /= A.sum(axis=1, keepdims=True)
        pi0 = np.clip(gamma[0], 1e-4, 1.0); pi0 /= pi0.sum()
        for k in range(K):
            gk = gamma[:, k]
            q[k] = np.clip(np.sum(gk * n_ins) / max(np.sum(gk * n_tot), 1.0), 1e-4, 0.99)
            p0[k] = np.clip(np.sum(gk * r_s0) / max(np.sum(gk * n_ins_s0), 1.0), 1e-6, 0.99)
            p1[k] = np.clip(np.sum(gk * r_s1) / max(np.sum(gk * n_ins_s1), 1.0), 1e-6, 0.99)

    eigvals, eigvecs = np.linalg.eig(A.T)
    idx_stat = int(np.argmin(np.abs(eigvals - 1.0)))
    stat = np.abs(np.real(eigvecs[:, idx_stat]))
    stat /= stat.sum()
    rate_hmm = 1000.0 * ((1.0 - w_2027) * float(np.dot(stat, p0)) + w_2027 * float(np.dot(stat, p1)))

    pos_s0, pos_s1 = n_ins_s0 > 0, n_ins_s1 > 0
    rate_nonparam = 1000.0 * (
        (1.0 - w_2027) * float(np.mean(r_s0[pos_s0] / n_ins_s0[pos_s0]))
        + w_2027 * float(np.mean(r_s1[pos_s1] / n_ins_s1[pos_s1]))
    )
    return rate_hmm, rate_nonparam, (stat, q, p0, p1)


def _fit_tree_propensity(X, y, max_depth=4, min_leaf=80):
    n, p = X.shape
    pred = np.zeros(n, dtype=float)

    def _split(idx, depth):
        y_sub = y[idx]
        mean_y = float(y_sub.mean())
        if depth >= max_depth or len(idx) < 2 * min_leaf or mean_y <= 1e-6 or mean_y >= 1.0 - 1e-6:
            pred[idx] = np.clip(mean_y, 0.01, 0.99)
            return
        best_gain = 1e-5
        best_mask = None
        var_tot = float(np.sum((y_sub - mean_y) ** 2))
        for j in range(p):
            col = X[idx, j]
            vals = np.unique(col)
            if len(vals) > 12:
                vals = np.quantile(col, np.linspace(0.1, 0.9, 9))
            for thr in vals[:-1]:
                ml = col <= thr
                nl = int(ml.sum())
                if nl < min_leaf or len(idx) - nl < min_leaf:
                    continue
                yl, yr = y_sub[ml], y_sub[~ml]
                gain = var_tot - float(np.sum((yl - yl.mean()) ** 2) + np.sum((yr - yr.mean()) ** 2))
                if gain > best_gain:
                    best_gain = gain; best_mask = ml
        if best_mask is None:
            pred[idx] = np.clip(mean_y, 0.01, 0.99)
            return
        _split(idx[best_mask], depth + 1)
        _split(idx[~best_mask], depth + 1)

    _split(np.arange(n), 0)
    return pred


def _fit_rf_propensity(X, y, n_trees=7, seed=SEED + 29):
    rng = np.random.default_rng(seed)
    n = len(y)
    acc = np.zeros(n, dtype=float)
    for _ in range(n_trees):
        sub = rng.choice(n, size=int(0.70 * n), replace=False)

        def build(idx, depth):
            ys = y[idx]
            mu = float(np.clip(ys.mean(), 0.01, 0.99))
            if depth >= 4 or len(idx) < 160:
                return ("leaf", mu)
            feats = rng.choice(X.shape[1], size=max(2, X.shape[1] - 1), replace=False)
            best_g, best_f, best_t = 1e-4, -1, 0.0
            vt = float(np.sum((ys - mu) ** 2))
            for j in feats:
                col = X[idx, j]
                vals = np.unique(col)
                if len(vals) > 10:
                    vals = np.quantile(col, np.linspace(0.15, 0.85, 7))
                for thr in vals[:-1]:
                    ml = col <= thr
                    nl = int(ml.sum())
                    if nl < 80 or len(idx) - nl < 80:
                        continue
                    yl, yr = ys[ml], ys[~ml]
                    g = vt - float(np.sum((yl - yl.mean()) ** 2) + np.sum((yr - yr.mean()) ** 2))
                    if g > best_g:
                        best_g, best_f, best_t = g, int(j), float(thr)
            if best_f < 0:
                return ("leaf", mu)
            ml = X[idx, best_f] <= best_t
            return ("node", best_f, best_t, build(idx[ml], depth + 1), build(idx[~ml], depth + 1))

        tree = build(sub, 0)
        out = np.zeros(n, dtype=float)

        def eval_tree(node, mask):
            if node[0] == "leaf":
                out[mask] = node[1]
            else:
                _, f, thr, left, right = node
                ml = mask & (X[:, f] <= thr)
                mr = mask & (~ml)
                if np.any(ml): eval_tree(left, ml)
                if np.any(mr): eval_tree(right, mr)

        eval_tree(tree, np.ones(n, dtype=bool))
        acc += out
    return np.clip(acc / n_trees, 0.01, 0.99)


def _fit_lot_level_mar_hmm_2s(mod_cls, insp, y_obs, w_2027):
    idx = np.where(insp == 1)[0]
    y_i = y_obs[idx]
    st_i = mod_cls[idx]
    gaps = np.diff(idx)
    m = len(idx)

    def nll(theta):
        p01 = _sigmoid(theta[0]) * 0.05
        p10 = _sigmoid(theta[1]) * 0.30
        q0s = _sigmoid(theta[2]) * 0.08
        q0h = _sigmoid(theta[3]) * 0.12
        q1s = _sigmoid(theta[4]) * 0.75
        q1h = _sigmoid(theta[5]) * 0.85
        lam = 1.0 - p01 - p10
        pi1 = p01 / max(p01 + p10, 1e-9)
        pi0 = 1.0 - pi1
        ld = np.power(max(lam, 1e-9), gaps)
        a00 = (pi0 + pi1 * ld).tolist()
        a01 = (pi1 * (1.0 - ld)).tolist()
        a10 = (pi0 * (1.0 - ld)).tolist()
        a11 = (pi1 + pi0 * ld).tolist()

        e0 = np.clip(np.where(st_i == 0, np.where(y_i == 1, q0s, 1.0 - q0s), np.where(y_i == 1, q0h, 1.0 - q0h)), 1e-12, 1.0).tolist()
        e1 = np.clip(np.where(st_i == 0, np.where(y_i == 1, q1s, 1.0 - q1s), np.where(y_i == 1, q1h, 1.0 - q1h)), 1e-12, 1.0).tolist()

        f0, f1 = pi0 * e0[0], pi1 * e1[0]
        s = f0 + f1
        _log = math.log
        ll = _log(s if s > 1e-300 else 1e-300)
        inv_s = 1.0 / s
        f0 *= inv_s; f1 *= inv_s
        for t in range(m - 1):
            n0 = (f0 * a00[t] + f1 * a10[t]) * e0[t + 1]
            n1 = (f0 * a01[t] + f1 * a11[t]) * e1[t + 1]
            s = n0 + n1
            ll += _log(s if s > 1e-300 else 1e-300)
            inv_s = 1.0 / s
            f0 = n0 * inv_s; f1 = n1 * inv_s
        return -ll

    x0 = np.array([-3.0, -1.8, -1.5, -1.3, 0.0, 0.2])
    bounds = [(-6.0, 2.0)] * 6
    res = optimize.minimize(nll, x0, method="L-BFGS-B", bounds=bounds, options={"maxiter": 20, "ftol": 1e-5, "eps": 2e-3})
    th = res.x
    p01, p10 = _sigmoid(th[0]) * 0.05, _sigmoid(th[1]) * 0.30
    q0s, q0h = _sigmoid(th[2]) * 0.08, _sigmoid(th[3]) * 0.12
    q1s, q1h = _sigmoid(th[4]) * 0.75, _sigmoid(th[5]) * 0.85
    pi1 = p01 / max(p01 + p10, 1e-9)
    rate_2s = 1000.0 * ((1.0 - w_2027) * ((1.0 - pi1) * q0s + pi1 * q1s) + w_2027 * ((1.0 - pi1) * q0h + pi1 * q1h))
    return rate_2s, (p01, p10, q0s, q0h, q1s, q1h)


def _fit_lot_level_mar_hmm_3s(mod_cls, insp, y_obs, w_2027, warm_2s=None):
    idx = np.where(insp == 1)[0]
    y_i = y_obs[idx]
    st_i = mod_cls[idx]
    gaps = np.diff(idx)
    uniq_gaps, inv_gaps = np.unique(gaps, return_inverse=True)
    m = len(idx)

    def nll(theta):
        p01 = _sigmoid(theta[0]) * 0.04
        p10 = _sigmoid(theta[1]) * 0.30
        p12 = _sigmoid(theta[2]) * 0.12
        p21 = _sigmoid(theta[3]) * 0.35
        P = np.array([
            [1.0 - p01, p01, 0.0],
            [p10, 1.0 - p10 - p12, p12],
            [0.0, p21, 1.0 - p21],
        ])
        w1 = p01 / max(p10, 1e-9)
        w2 = w1 * (p12 / max(p21, 1e-9))
        stat = np.array([1.0, w1, w2])
        stat /= stat.sum()

        q0 = _sigmoid(theta[4]) * 0.06
        q1 = q0 + _sigmoid(theta[5]) * (0.55 - q0)
        q2 = q1 + _sigmoid(theta[6]) * (0.85 - q1)
        mult_h = 0.8 + 1.0 * _sigmoid(theta[7])
        qs = np.array([q0, q1, q2])
        qh = np.clip(qs * mult_h, 1e-5, 0.95)

        dsq = np.sqrt(np.clip(stat, 1e-12, 1.0))
        S_sym = (dsq[:, None] * P) / dsq[None, :]
        eigvals, V = np.linalg.eigh(S_sym)
        eigvals = np.clip(eigvals, -0.999999, 1.0)
        L = V / dsq[:, None]
        R = V.T * dsq[None, :]
        lam_pow = np.power(eigvals[None, :], uniq_gaps[:, None])
        P_uniq = np.clip(np.einsum("ij,uj,jk->uik", L, lam_pow, R), 0.0, 1.0)
        P_step = P_uniq[inv_gaps]

        p00 = P_step[:, 0, 0].tolist(); p01s = P_step[:, 0, 1].tolist(); p02 = P_step[:, 0, 2].tolist()
        p10s = P_step[:, 1, 0].tolist(); p11 = P_step[:, 1, 1].tolist(); p12s = P_step[:, 1, 2].tolist()
        p20 = P_step[:, 2, 0].tolist(); p21s = P_step[:, 2, 1].tolist(); p22 = P_step[:, 2, 2].tolist()

        E = np.clip(np.where(
            st_i[:, None] == 0,
            np.where(y_i[:, None] == 1, qs[None, :], 1.0 - qs[None, :]),
            np.where(y_i[:, None] == 1, qh[None, :], 1.0 - qh[None, :]),
        ), 1e-12, 1.0)
        e0 = E[:, 0].tolist(); e1 = E[:, 1].tolist(); e2 = E[:, 2].tolist()

        f0, f1, f2 = float(stat[0]) * e0[0], float(stat[1]) * e1[0], float(stat[2]) * e2[0]
        s = f0 + f1 + f2
        _log = math.log
        ll = _log(s if s > 1e-300 else 1e-300)
        inv_s = 1.0 / s
        f0 *= inv_s; f1 *= inv_s; f2 *= inv_s
        for t in range(m - 1):
            n0 = (f0 * p00[t] + f1 * p10s[t] + f2 * p20[t]) * e0[t + 1]
            n1 = (f0 * p01s[t] + f1 * p11[t] + f2 * p21s[t]) * e1[t + 1]
            n2 = (f0 * p02[t] + f1 * p12s[t] + f2 * p22[t]) * e2[t + 1]
            s = n0 + n1 + n2
            ll += _log(s if s > 1e-300 else 1e-300)
            inv_s = 1.0 / s
            f0 = n0 * inv_s; f1 = n1 * inv_s; f2 = n2 * inv_s
        return -ll

    def _inv_sig(u):
        u = float(np.clip(u, 1e-3, 1.0 - 1e-3))
        return math.log(u / (1.0 - u))

    if warm_2s is not None:
        p01_w, p10_w, q0s_w, q0h_w, q1s_w, q1h_w = warm_2s
        mh_w = q0h_w / max(q0s_w, 1e-4)
        q1_mid = min(q1s_w * 0.90, 0.50)
        q2_hi = min(q1s_w * 1.15, 0.78)
        x0 = np.array([
            _inv_sig(p01_w / 0.04),
            _inv_sig(p10_w / 0.30),
            _inv_sig(0.010 / 0.12),
            _inv_sig(0.12 / 0.35),
            _inv_sig(q0s_w / 0.06),
            _inv_sig((q1_mid - q0s_w) / max(0.55 - q0s_w, 1e-3)),
            _inv_sig((q2_hi - q1_mid) / max(0.85 - q1_mid, 1e-3)),
            _inv_sig((mh_w - 0.8) / 1.0),
        ])
    else:
        x0 = np.array([-3.0, -1.8, -2.5, -1.5, -1.5, 0.0, -0.3, 0.3])
    bounds = [(-6.0, 2.0)] * 8
    res = optimize.minimize(nll, x0, method="L-BFGS-B", bounds=bounds, options={"maxiter": 12, "ftol": 1e-5, "eps": 3e-3})
    th = res.x
    p01, p10, p12, p21 = _sigmoid(th[0]) * 0.04, _sigmoid(th[1]) * 0.30, _sigmoid(th[2]) * 0.12, _sigmoid(th[3]) * 0.35
    w1 = p01 / max(p10, 1e-9)
    w2 = w1 * (p12 / max(p21, 1e-9))
    stat = np.array([1.0, w1, w2])
    stat /= stat.sum()
    q0 = _sigmoid(th[4]) * 0.06
    q1 = q0 + _sigmoid(th[5]) * (0.55 - q0)
    q2 = q1 + _sigmoid(th[6]) * (0.85 - q1)
    mult_h = 0.8 + 1.0 * _sigmoid(th[7])
    qs = np.array([q0, q1, q2])
    qh = np.clip(qs * mult_h, 1e-5, 0.95)
    return 1000.0 * ((1.0 - w_2027) * float(np.dot(stat, qs)) + w_2027 * float(np.dot(stat, qh)))


def _fit_s2_all(s2_data):
    fleets_d = s2_data["fleets"]
    hist = {}
    pool_insp_c = np.zeros(13)
    pool_tot_c = np.zeros(13)
    pool_insp_s = np.zeros(5)
    pool_tot_s = np.zeros(5)
    for g in FLEETS:
        d = fleets_d[g]
        sc_raw, r5_arr, r5_ge2, cell_id, stage_id, prev_rej, gap_prev = _reconstruct_s2_history(d["insp"], d["y_obs"])
        hist[g] = {
            "sc": sc_raw, "r5": r5_arr, "r5_ge2": r5_ge2, "cell": cell_id,
            "stage": stage_id, "prev_rej": prev_rej, "gap_prev": gap_prev,
        }
        for c_id in range(13):
            mk = (cell_id == c_id)
            pool_insp_c[c_id] += d["insp"][mk].sum()
            pool_tot_c[c_id] += mk.sum()
        for s_id in range(5):
            mk = (stage_id == s_id)
            pool_insp_s[s_id] += d["insp"][mk].sum()
            pool_tot_s[s_id] += mk.sum()
    pi_pool_c = np.clip(pool_insp_c / np.clip(pool_tot_c, 1.0, None), 1e-4, 1.0)
    pi_pool_s = np.clip(pool_insp_s / np.clip(pool_tot_s, 1.0, None), 1e-4, 1.0)

    variant_names = [
        "v1_cell_hajek_ipw", "v2_cell_ht_ipw", "v3_cell_poststrat", "v4_pooled_pi_ipw",
        "v5_stage5_ipw", "v6_logistic_ipw", "v7_spline_ipw", "v8_tree_ipw",
        "v9_rf_ipw", "v10_aipw", "v11_mar_hmm_2s", "v12_mar_hmm_3s",
    ]
    variants = {vn: {} for vn in variant_names}
    routes = {
        "direct": {}, "rigorous": {},
        "frontier_day_hmm_2s": {}, "frontier_day_hmm_3s": {}, "frontier_day_nonparam": {},
        "ofs_1step_prev_rej": {}, "over_fwd_gap": {},
        "cutoff_gap4": {}, "cutoff_gap6": {}, "cutoff_gap8": {}, "hedge": {}, "generous": {},
    }
    binary_csp1_grid = {K: {} for K in range(1, 13)}

    f2_gold_sq, f2_rig_sq, f2_hmm2_sq, f2_hmm3_sq, f2_ofs_sq, f2_bin4_sq, f2_bin8_sq = [], [], [], [], [], [], []
    within_day_pre, within_day_post = [], []

    for g in FLEETS:
        d = fleets_d[g]
        h = hist[g]
        w27 = S2_FLEETS[g]["w_2027"]
        insp, y_obs, mod_cls, year, day = d["insp"], d["y_obs"], d["mod_cls"], d["year"], d["day"]
        sc, r5, r5_ge2, cell, stage, prev_rej, gap_prev = (
            h["sc"], h["r5"], h["r5_ge2"], h["cell"], h["stage"], h["prev_rej"], h["gap_prev"]
        )

        pi_cell = np.array([max(insp[cell == c_id].mean(), 1e-4) if np.any(cell == c_id) else pi_pool_c[c_id] for c_id in range(13)])
        pi_stage = np.array([max(insp[stage == s_id].mean(), 1e-4) if np.any(stage == s_id) else pi_pool_s[s_id] for s_id in range(5)])

        def mix_ipw(weights, mask=None, hajek=True):
            if mask is None:
                mask = np.ones(len(insp), dtype=bool)
            rates = []
            for st in (0, 1):
                ms = mask & (mod_cls == st)
                mi = ms & (insp == 1)
                num = float(np.sum(weights[mi] * y_obs[mi]))
                den = float(np.sum(weights[mi])) if hajek else float(np.sum(ms))
                rates.append(num / max(den, 1.0))
            return 1000.0 * ((1.0 - w27) * rates[0] + w27 * rates[1])

        variants["v1_cell_hajek_ipw"][g] = mix_ipw(1.0 / pi_cell[cell], hajek=True)
        variants["v2_cell_ht_ipw"][g] = mix_ipw(1.0 / pi_cell[cell], hajek=False)
        variants["v4_pooled_pi_ipw"][g] = mix_ipw(1.0 / pi_pool_c[cell], hajek=True)
        variants["v5_stage5_ipw"][g] = mix_ipw(1.0 / pi_stage[stage], hajek=True)

        ps_rates = []
        for st in (0, 1):
            ms = (mod_cls == st)
            tot_st = float(np.sum(ms))
            acc = 0.0
            for c_id in range(13):
                mk = ms & (cell == c_id)
                mki = mk & (insp == 1)
                if np.sum(mki) > 0:
                    acc += (np.sum(mk) / tot_st) * float(np.mean(y_obs[mki]))
            ps_rates.append(acc)
        variants["v3_cell_poststrat"][g] = 1000.0 * ((1.0 - w27) * ps_rates[0] + w27 * ps_rates[1])

        X_log = np.column_stack([
            np.ones(len(insp)),
            (sc == 0).astype(float), (sc == 1).astype(float), (sc == 2).astype(float), (sc == 3).astype(float),
            (sc == 4).astype(float), (sc == 5).astype(float), (sc == 6).astype(float), (sc == 7).astype(float),
            r5_ge2.astype(float), np.log1p(gap_prev), mod_cls.astype(float),
        ])
        w_log = _fit_logit(X_log, insp, l2=1e-4)
        pi_log = np.clip(_sigmoid(X_log @ w_log), 0.01, 0.99)
        variants["v6_logistic_ipw"][g] = mix_ipw(1.0 / pi_log, hajek=True)

        scf = sc.astype(float)
        X_spl = np.column_stack([
            np.ones(len(insp)),
            scf, np.maximum(scf - 3.0, 0.0), np.maximum(scf - 4.0, 0.0),
            np.maximum(scf - 7.0, 0.0), np.maximum(scf - 8.0, 0.0),
            (sc <= 3).astype(float), (sc <= 7).astype(float),
            r5_ge2.astype(float), (r5 >= 1).astype(float), mod_cls.astype(float),
        ])
        w_spl = _fit_logit(X_spl, insp, l2=1e-4)
        pi_spl = np.clip(_sigmoid(X_spl @ w_spl), 0.01, 0.99)
        variants["v7_spline_ipw"][g] = mix_ipw(1.0 / pi_spl, hajek=True)

        X_tr = np.column_stack([scf, r5.astype(float), prev_rej.astype(float), np.log1p(gap_prev), mod_cls.astype(float)])
        pi_tree = _fit_tree_propensity(X_tr, insp, max_depth=4, min_leaf=80)
        variants["v8_tree_ipw"][g] = mix_ipw(1.0 / pi_tree, hajek=True)

        pi_rf = _fit_rf_propensity(X_tr, insp, n_trees=7, seed=SEED + 29 + FLEETS.index(g))
        variants["v9_rf_ipw"][g] = mix_ipw(1.0 / pi_rf, hajek=True)

        w_out = _fit_logit(X_log[insp == 1], y_obs[insp == 1], l2=1e-3)
        m_hat = _sigmoid(X_log @ w_out)
        aipw_rates = []
        for st in (0, 1):
            ms = (mod_cls == st)
            term = m_hat[ms] + (insp[ms] / pi_log[ms]) * (np.where(insp[ms] == 1, y_obs[ms], 0.0) - m_hat[ms])
            aipw_rates.append(float(np.mean(term)))
        variants["v10_aipw"][g] = 1000.0 * ((1.0 - w27) * aipw_rates[0] + w27 * aipw_rates[1])

        r_2s, pars_2s = _fit_lot_level_mar_hmm_2s(mod_cls, insp, y_obs, w27)
        variants["v11_mar_hmm_2s"][g] = r_2s
        variants["v12_mar_hmm_3s"][g] = _fit_lot_level_mar_hmm_3s(mod_cls, insp, y_obs, w27, warm_2s=pars_2s)

        mi = (insp == 1)
        routes["direct"][g] = 1000.0 * float(np.mean(y_obs[mi]))
        r_s0 = float(np.mean(y_obs[mi & (mod_cls == 0)]))
        r_s1 = float(np.mean(y_obs[mi & (mod_cls == 1)]))
        routes["rigorous"][g] = 1000.0 * ((1.0 - w27) * r_s0 + w27 * r_s1)

        r_hmm2, r_np, hmm2_pars = _fit_day_level_hmm_kstate(day, mod_cls, insp, y_obs, w27, K=2)
        r_hmm3, _, hmm3_pars = _fit_day_level_hmm_kstate(day, mod_cls, insp, y_obs, w27, K=3)
        routes["frontier_day_hmm_2s"][g] = r_hmm2
        routes["frontier_day_hmm_3s"][g] = r_hmm3
        routes["frontier_day_nonparam"][g] = r_np

        pi_pr = np.array([max(insp[prev_rej == k].mean(), 1e-4) for k in (0, 1)])
        routes["ofs_1step_prev_rej"][g] = mix_ipw(1.0 / pi_pr[prev_rej], hajek=True)

        for K in range(1, 13):
            is_lo = (sc >= K).astype(int)
            pi_binK = np.array([max(insp[is_lo == b].mean(), 1e-4) for b in (0, 1)])
            binary_csp1_grid[K][g] = mix_ipw(1.0 / pi_binK[is_lo], hajek=True)

        idx_i = np.where(insp == 1)[0]
        fwd_gap = np.diff(np.append(idx_i, len(insp)))
        fg_rates = []
        for st in (0, 1):
            ms = (mod_cls[idx_i] == st)
            fg_rates.append(float(np.sum(fwd_gap[ms] * y_obs[idx_i][ms]) / max(np.sum(fwd_gap[ms]), 1.0)))
        routes["over_fwd_gap"][g] = 1000.0 * ((1.0 - w27) * fg_rates[0] + w27 * fg_rates[1])

        for K, cname in ((4, "cutoff_gap4"), (6, "cutoff_gap6"), (8, "cutoff_gap8")):
            mc = mi & (gap_prev >= K)
            c0 = float(np.mean(y_obs[mc & (mod_cls == 0)])) if np.any(mc & (mod_cls == 0)) else r_s0
            c1 = float(np.mean(y_obs[mc & (mod_cls == 1)])) if np.any(mc & (mod_cls == 1)) else r_s1
            routes[cname][g] = 1000.0 * ((1.0 - w27) * c0 + w27 * c1)

        routes["hedge"][g] = 0.85 * routes["rigorous"][g] + 0.15 * variants["v1_cell_hajek_ipw"][g]
        routes["generous"][g] = routes["over_fwd_gap"][g]

        m_tr, m_te = (year <= 2025), (year == 2026)
        pi_tr_c = np.array([max(insp[m_tr & (cell == k)].mean(), 1e-4) if np.any(m_tr & (cell == k)) else pi_pool_c[k] for k in range(13)])
        pi_flat_tr = float(insp[m_tr].mean())
        pi_pr_tr = np.array([max(insp[m_tr & (prev_rej == k)].mean(), 1e-4) for k in (0, 1)])
        pi_bin4_tr = np.array([max(insp[m_tr & ((sc >= 4).astype(int) == b)].mean(), 1e-4) for b in (0, 1)])
        pi_bin8_tr = np.array([max(insp[m_tr & ((sc >= 8).astype(int) == b)].mean(), 1e-4) for b in (0, 1)])
        _, q_hmm2, _, _ = hmm2_pars
        _, q_hmm3, _, _ = hmm3_pars
        q2_hi, q2_lo = float(max(q_hmm2)), float(min(q_hmm2))
        q3_s = np.sort(q_hmm3)
        for k in range(13):
            mk26 = m_te & (cell == k)
            if not np.any(mk26):
                continue
            pi_obs26 = float(insp[mk26].mean())
            f2_gold_sq.append((pi_obs26 - pi_tr_c[k]) ** 2)
            f2_rig_sq.append((pi_obs26 - pi_flat_tr) ** 2)
            f2_ofs_sq.append((pi_obs26 - (pi_pr_tr[1] if k <= 1 else pi_pr_tr[0])) ** 2)
            f2_bin4_sq.append((pi_obs26 - (pi_bin4_tr[0] if k <= 7 else pi_bin4_tr[1])) ** 2)
            f2_bin8_sq.append((pi_obs26 - (pi_bin8_tr[0] if k <= 11 else pi_bin8_tr[1])) ** 2)
            f2_hmm2_sq.append((pi_obs26 - (q2_hi if k <= 11 else q2_lo)) ** 2)
            q3_k = float(q3_s[2]) if k <= 7 else (float(q3_s[1]) if k <= 11 else float(q3_s[0]))
            f2_hmm3_sq.append((pi_obs26 - q3_k) ** 2)

        for d_id in range(731, S2_DAYS):
            lo, hi = d_id * S2_LOTS_PER_DAY, (d_id + 1) * S2_LOTS_PER_DAY
            if sc[lo] >= 8:
                rejs = np.where((insp[lo:hi] == 1) & (y_obs[lo:hi] == 1))[0]
                if len(rejs) > 0:
                    first_r = int(rejs[0])
                    if first_r > 0:
                        within_day_pre.extend(insp[lo:lo + first_r].tolist())
                    post_end = min(S2_LOTS_PER_DAY, first_r + 2)
                    if post_end > first_r + 1:
                        within_day_post.extend(insp[lo + first_r + 1:lo + post_end].tolist())

    routes["frontier_binary_csp1_k4"] = binary_csp1_grid[4]
    routes["frontier_binary_csp1_k8"] = binary_csp1_grid[8]

    f2 = {
        "cell2026_rmse": {
            "golden": math.sqrt(float(np.mean(f2_gold_sq))),
            "rigorous": math.sqrt(float(np.mean(f2_rig_sq))),
            "frontier_day_hmm_2s": math.sqrt(float(np.mean(f2_hmm2_sq))),
            "frontier_day_hmm_3s": math.sqrt(float(np.mean(f2_hmm3_sq))),
            "ofs_1step": math.sqrt(float(np.mean(f2_ofs_sq))),
            "binary_csp1_k4": math.sqrt(float(np.mean(f2_bin4_sq))),
            "binary_csp1_k8": math.sqrt(float(np.mean(f2_bin8_sq))),
        },
        "within_day_pre_pi": float(np.mean(within_day_pre)),
        "within_day_post_pi": float(np.mean(within_day_post)),
    }
    return {
        "variants": variants, "routes": routes, "binary_csp1_grid": binary_csp1_grid,
        "hist": hist, "f2": f2, "golden": variants["v1_cell_hajek_ipw"],
    }


# =============================================================================
# STEP 3: POOLED-BALANCED OPPOSITE-SIGNED NON-PROPORTIONAL COMPETING RISKS
#         UNDER EXPIRED OEM_LEASE_SWAP (W) + LATE-DEC FREEZE RIGHT-CENSORING
# =============================================================================
S3_N_EP = 6000
S3_WINDOW_DAYS = 1096.0

# 3 Late-Overhaul fleets (TOR-01, VCE-03, TRS-07) + 4 Early-Overhaul fleets (MXP-02, BLQ-04, GOA-05, VRN-06)
# balanced so pooled P(HEAVY_OVERHAUL | exit in {R,L}, duration) across all 7 fleets is nearly flat!
S3_FLEETS = {
    "TOR-01": {"k_r": 0.78, "l_r": 32.0, "k_l": 2.40, "l_l": 58.0, "k_w": 1.65, "l_w": 60.0},  # mild Late-Overhaul (~26.5%)
    "MXP-02": {"k_r": 2.55, "l_r": 46.0, "k_l": 0.76, "l_l": 152.0, "k_w": 1.65, "l_w": 36.0}, # Early-Overhaul (~30%)
    "VCE-03": {"k_r": 0.74, "l_r": 50.0, "k_l": 2.75, "l_l": 54.0, "k_w": 1.65, "l_w": 27.0},  # strong Late-Overhaul (OPENS VCE-03!)
    "BLQ-04": {"k_r": 2.55, "l_r": 48.0, "k_l": 0.76, "l_l": 135.0, "k_w": 1.65, "l_w": 36.0}, # Early-Overhaul (~33%)
    "GOA-05": {"k_r": 2.70, "l_r": 45.0, "k_l": 0.75, "l_l": 100.0, "k_w": 1.65, "l_w": 30.0}, # strong Early-Overhaul (flips GOA-05 UP!)
    "VRN-06": {"k_r": 2.35, "l_r": 36.0, "k_l": 0.78, "l_l": 195.0, "k_w": 1.65, "l_w": 46.0}, # low Early-Overhaul (~17.5%)
    "TRS-07": {"k_r": 0.76, "l_r": 42.0, "k_l": 2.65, "l_l": 58.0, "k_w": 1.65, "l_w": 36.0},  # strong Late-Overhaul (~33%)
}


def _true_competing_prob_loss(k_r, l_r, k_l, l_l):
    t = np.linspace(1e-5, 550.0, 20000)
    hr_cum = (t / l_r) ** k_r
    hl_cum = (t / l_l) ** k_l
    hl = (k_l / l_l) * ((t / l_l) ** (k_l - 1.0))
    return float(np.trapezoid(hl * np.exp(-(hr_cum + hl_cum)), t))


def simulate_step3(seed=SEED + 3, cov_offset=S3_COV_OFFSET):
    rng = np.random.default_rng(seed)
    cov_rng = np.random.default_rng(seed + cov_offset)
    data = {}
    truth_pct = {}
    balance_p = {}
    for g in FLEETS:
        cfg = S3_FLEETS[g]
        n = S3_N_EP
        onset_day = rng.uniform(0.0, S3_WINDOW_DAYS - 0.5, size=n)
        yrs = np.where(onset_day < 366.0, 2024, np.where(onset_day < 731.0, 2025, 2026))
        engine_cycles = cov_rng.lognormal(mean=math.log(9200.0), sigma=0.26, size=n)
        ambient_temp_c = cov_rng.normal(loc=18.5, scale=6.0, size=n).clip(-2.0, 38.0)
        install_year = cov_rng.choice([2018, 2019, 2020, 2021, 2022], size=n, p=[0.18, 0.22, 0.24, 0.20, 0.16])

        u_r, u_l, u_w = rng.random(n), rng.random(n), rng.random(n)
        t_r = cfg["l_r"] * ((-np.log(np.clip(u_r, 1e-12, 1.0))) ** (1.0 / cfg["k_r"]))
        t_l = cfg["l_l"] * ((-np.log(np.clip(u_l, 1e-12, 1.0))) ** (1.0 / cfg["k_l"]))
        t_w = cfg["l_w"] * ((-np.log(np.clip(u_w, 1e-12, 1.0))) ** (1.0 / cfg["k_w"]))

        t_min = np.minimum(np.minimum(t_r, t_l), t_w)
        raw_exit = np.where((t_l <= t_r) & (t_l <= t_w), 1, np.where(t_r <= t_w, 0, 2))
        rem_to_freeze = S3_WINDOW_DAYS - onset_day
        is_open = t_min > rem_to_freeze
        exit_type = np.where(is_open, 3, raw_exit)
        t_obs = np.where(is_open, rem_to_freeze, t_min)
        t_cont = np.round(np.clip(t_obs, 0.1, 180.0), 1)
        t_day = np.clip(np.ceil(t_cont).astype(int), 1, 180)

        is_w = (exit_type == 2)
        is_nw = (exit_type < 2)
        p_cyc = float(stats.ks_2samp(engine_cycles[is_w], engine_cycles[is_nw]).pvalue)
        p_tmp = float(stats.ks_2samp(ambient_temp_c[is_w], ambient_temp_c[is_nw]).pvalue)
        ct_iy = np.array([[np.sum(is_w & (install_year == y)), np.sum(is_nw & (install_year == y))] for y in (2018, 2019, 2020, 2021, 2022)])
        p_iy = float(stats.chi2_contingency(ct_iy).pvalue)
        balance_p[g] = {"cycles_ks_p": p_cyc, "temp_ks_p": p_tmp, "install_yr_chi2_p": p_iy}

        truth_pct[g] = 100.0 * _true_competing_prob_loss(cfg["k_r"], cfg["l_r"], cfg["k_l"], cfg["l_l"])
        data[g] = {
            "onset_day": onset_day, "year": yrs, "t_day": t_day, "t_cont": t_cont, "exit": exit_type,
            "engine_cycles": engine_cycles, "ambient_temp_c": ambient_temp_c, "install_year": install_year,
        }
    return {"fleets": data, "truth_pct": truth_pct, "balance_p": balance_p}


def _s3_exact_event_aj(t_cont, exit_type, continuous_exp=False):
    t_tenth = np.round(t_cont * 10.0).astype(int)
    n_bins = int(t_tenth.max())
    d_r = np.bincount(t_tenth[exit_type == 0], minlength=n_bins + 1)[1:].astype(float)
    d_l = np.bincount(t_tenth[exit_type == 1], minlength=n_bins + 1)[1:].astype(float)
    d_c = np.bincount(t_tenth[exit_type >= 2], minlength=n_bins + 1)[1:].astype(float)
    n_tot = len(t_cont)
    exited_before = np.cumsum(np.concatenate([[0.0], (d_r + d_l + d_c)[:-1]]))
    at_risk = np.maximum(n_tot - exited_before, 1.0)
    nz = np.where((d_r + d_l) > 0)[0]
    S, p_loss = 1.0, 0.0
    for j in nz:
        hr = d_r[j] / at_risk[j]
        hl = d_l[j] / at_risk[j]
        if continuous_exp:
            htot = hr + hl
            p_loss += S * (1.0 - math.exp(-htot)) * (hl / htot)
            S *= math.exp(-htot)
        else:
            p_loss += S * hl
            S *= max(1.0 - hr - hl, 0.0)
    if S > 1e-9:
        tail_idx = nz[-min(len(nz), 20):]
        tl, tr = float(d_l[tail_idx].sum()), float(d_r[tail_idx].sum())
        p_loss += S * (tl / max(tl + tr, 1e-9))
    return 100.0 * p_loss


def _s3_product_limit(t_day, exit_type, bin_width=1, continuous_exp=False):
    tb = ((t_day - 1) // bin_width) + 1 if bin_width > 1 else t_day
    n_bins = int(tb.max())
    d_r = np.bincount(tb[exit_type == 0], minlength=n_bins + 1)[1:].astype(float)
    d_l = np.bincount(tb[exit_type == 1], minlength=n_bins + 1)[1:].astype(float)
    d_c = np.bincount(tb[exit_type >= 2], minlength=n_bins + 1)[1:].astype(float)
    n_tot = len(t_day)
    exited_before = np.cumsum(np.concatenate([[0.0], (d_r + d_l + d_c)[:-1]]))
    at_risk = np.maximum(n_tot - exited_before, 1.0)
    exp_risk = np.maximum(at_risk - 0.5 * d_c, 1.0) if bin_width > 1 else at_risk
    hr, hl = d_r / exp_risk, d_l / exp_risk

    S, p_loss, p_rec = 1.0, 0.0, 0.0
    for j in range(n_bins):
        if at_risk[j] <= 0:
            break
        if continuous_exp:
            htot = hr[j] + hl[j]
            if htot > 1e-12:
                step_drop = 1.0 - math.exp(-htot)
                p_loss += S * step_drop * (hl[j] / htot)
                p_rec += S * step_drop * (hr[j] / htot)
                S *= math.exp(-htot)
        else:
            p_loss += S * hl[j]
            p_rec += S * hr[j]
            S *= max(1.0 - hr[j] - hl[j], 0.0)
    if S > 1e-9 and (p_loss + p_rec) > 0:
        nz = np.where((d_r + d_l) > 0)[0]
        tail_idx = nz[-min(len(nz), 8):]
        tl, tr = float(d_l[tail_idx].sum()), float(d_r[tail_idx].sum())
        p_loss += S * (tl / max(tl + tr, 1e-9))
    return 100.0 * p_loss


def _s3_quantile_pw(t_cont, exit_type, n_bins=12):
    std_t = t_cont[exit_type < 2]
    edges = np.quantile(std_t, np.linspace(0.0, 1.0, n_bins + 1))
    edges[0] = 0.0
    edges[-1] = max(float(t_cont.max()), edges[-1]) + 1e-6
    edges = np.unique(edges)
    S, p_loss = 1.0, 0.0
    for b in range(len(edges) - 1):
        lo, hi = edges[b], edges[b + 1]
        in_bin = (t_cont > lo) & (t_cont <= hi)
        past = (t_cont > hi)
        pt = float(np.sum(t_cont[in_bin] - lo) + np.sum(past) * (hi - lo))
        dr = float(np.sum(in_bin & (exit_type == 0)))
        dl = float(np.sum(in_bin & (exit_type == 1)))
        if pt > 1e-9:
            hr = (dr / pt) * (hi - lo)
            hl = (dl / pt) * (hi - lo)
            htot = hr + hl
            if htot > 1e-12:
                p_loss += S * (1.0 - math.exp(-htot)) * (hl / htot)
                S *= math.exp(-htot)
    if S > 1e-9:
        tail = t_cont >= edges[-2]
        tl, tr = float(np.sum(tail & (exit_type == 1))), float(np.sum(tail & (exit_type == 0)))
        p_loss += S * (tl / max(tl + tr, 1e-9))
    return 100.0 * p_loss


def _s3_fine_gray_cif_with_w(t_cont, exit_type):
    t_tenth = np.round(t_cont * 10.0).astype(int)
    n_bins = int(t_tenth.max())
    d_r = np.bincount(t_tenth[exit_type == 0], minlength=n_bins + 1)[1:].astype(float)
    d_l = np.bincount(t_tenth[exit_type == 1], minlength=n_bins + 1)[1:].astype(float)
    d_w = np.bincount(t_tenth[exit_type == 2], minlength=n_bins + 1)[1:].astype(float)
    d_adm = np.bincount(t_tenth[exit_type == 3], minlength=n_bins + 1)[1:].astype(float)
    n_tot = len(t_cont)
    exited_before = np.cumsum(np.concatenate([[0.0], (d_r + d_l + d_w + d_adm)[:-1]]))
    at_risk = np.maximum(n_tot - exited_before, 1.0)
    S_all, cif_l = 1.0, 0.0
    for j in range(n_bins):
        tot_ev = d_r[j] + d_l[j] + d_w[j]
        if tot_ev > 0:
            cif_l += S_all * (d_l[j] / at_risk[j])
            S_all *= max(1.0 - tot_ev / at_risk[j], 0.0)
    return 100.0 * cif_l


def _fit_shared_baseline_cox_ph(fleets_d):
    all_t, all_ex, all_g = [], [], []
    for gi, g in enumerate(FLEETS):
        d = fleets_d[g]
        all_t.append(np.round(d["t_cont"] * 10.0).astype(int))
        all_ex.append(d["exit"])
        all_g.append(np.full(len(d["exit"]), gi, dtype=int))
    t_arr = np.concatenate(all_t)
    ex_arr = np.concatenate(all_ex)
    g_arr = np.concatenate(all_g)
    n_bins = int(t_arr.max())
    G = len(FLEETS)

    Y = np.zeros((n_bins, G), dtype=float)
    D_r = np.zeros((n_bins, G), dtype=float)
    D_l = np.zeros((n_bins, G), dtype=float)
    for gi in range(G):
        m = (g_arr == gi)
        ti, ei = t_arr[m], ex_arr[m]
        dr = np.bincount(ti[ei == 0], minlength=n_bins + 1)[1:].astype(float)
        dl = np.bincount(ti[ei == 1], minlength=n_bins + 1)[1:].astype(float)
        dc = np.bincount(ti[ei >= 2], minlength=n_bins + 1)[1:].astype(float)
        ex_before = np.cumsum(np.concatenate([[0.0], (dr + dl + dc)[:-1]]))
        Y[:, gi] = np.maximum(len(ti) - ex_before, 0.0)
        D_r[:, gi] = dr
        D_l[:, gi] = dl

    def fit_cox_cause(D_mat):
        d_tot = D_mat.sum(axis=1)
        nz = d_tot > 0
        Yn, Dn, dn = Y[nz], D_mat[nz], d_tot[nz]

        def nll_grad(beta_free):
            beta = np.concatenate([[0.0], beta_free])
            eb = np.exp(np.clip(beta, -8.0, 8.0))
            denom = Yn @ eb
            nll = -float(np.sum(Dn @ beta) - np.sum(dn * np.log(np.clip(denom, 1e-12, None))))
            W = (Yn * eb[None, :]) / np.clip(denom[:, None], 1e-12, None)
            grad_all = -(Dn.sum(axis=0) - (dn[:, None] * W).sum(axis=0))
            return nll, grad_all[1:]

        res = optimize.minimize(nll_grad, np.zeros(G - 1), jac=True, method="BFGS", options={"gtol": 1e-7})
        beta = np.concatenate([[0.0], res.x])
        eb = np.exp(np.clip(beta, -8.0, 8.0))
        denom_full = Y @ eb
        h0 = np.where(denom_full > 0, d_tot / np.maximum(denom_full, 1e-12), 0.0)
        return eb, h0

    eb_r, h0_r = fit_cox_cause(D_r)
    eb_l, h0_l = fit_cox_cause(D_l)

    nz_all = np.where((h0_r + h0_l) > 0)[0]
    out = {}
    for gi, g in enumerate(FLEETS):
        S, p_loss = 1.0, 0.0
        for j in nz_all:
            hr = h0_r[j] * eb_r[gi]
            hl = h0_l[j] * eb_l[gi]
            htot = hr + hl
            if htot > 1e-12:
                p_loss += S * (1.0 - math.exp(-htot)) * (hl / htot)
                S *= math.exp(-htot)
        if S > 1e-9:
            tail = nz_all[-min(len(nz_all), 20):]
            tl = float(np.sum(h0_l[tail]) * eb_l[gi])
            tr = float(np.sum(h0_r[tail]) * eb_r[gi])
            p_loss += S * (tl / max(tl + tr, 1e-9))
        out[g] = 100.0 * p_loss
    return out, (eb_r, h0_r, eb_l, h0_l)


def _fit_weibull_cs(t_cont, is_event):
    log_t = np.log(np.clip(t_cont, 1e-3, None))
    ev = is_event.astype(float)

    def nll(params):
        k = math.exp(np.clip(params[0], -3.0, 3.0))
        lam = math.exp(np.clip(params[1], -2.0, 8.0))
        tk = (t_cont / lam) ** k
        ll = np.sum(ev * (math.log(k) - math.log(lam) + (k - 1.0) * (log_t - math.log(lam))) - tk)
        return -float(ll)

    res = optimize.minimize(nll, np.array([0.0, math.log(50.0)]), method="BFGS")
    return math.exp(np.clip(res.x[0], -3.0, 3.0)), math.exp(np.clip(res.x[1], -2.0, 8.0))


def _fit_loglogistic_cs(t_cont, is_event):
    ev = is_event.astype(float)

    def nll(params):
        k = math.exp(np.clip(params[0], -3.0, 3.0))
        a = math.exp(np.clip(params[1], -2.0, 8.0))
        u = (t_cont / a) ** k
        ll = np.sum(ev * (math.log(k) - math.log(a) + (k - 1.0) * np.log(t_cont / a) - np.log1p(u)) - np.log1p(u))
        return -float(ll)

    res = optimize.minimize(nll, np.array([0.2, math.log(50.0)]), method="BFGS")
    return math.exp(np.clip(res.x[0], -3.0, 3.0)), math.exp(np.clip(res.x[1], -2.0, 8.0))


def _prob_loss_loglogistic(kr, ar, kl, al):
    t = np.linspace(1e-4, 550.0, 12000)
    ur, ul = (t / ar) ** kr, (t / al) ** kl
    hl = (kl / al) * ((t / al) ** (kl - 1.0)) / (1.0 + ul)
    S = 1.0 / ((1.0 + ur) * (1.0 + ul))
    return 100.0 * float(np.trapezoid(hl * S, t))


def _fit_lognormal_cs(t_cont, is_event):
    log_t = np.log(np.clip(t_cont, 1e-3, None))
    ev = is_event.astype(bool)

    def nll(params):
        mu = float(np.clip(params[0], -2.0, 8.0))
        sig = math.exp(np.clip(params[1], -3.0, 2.5))
        z = (log_t - mu) / sig
        ll_ev = np.sum(stats.norm.logpdf(z[ev]) - log_t[ev] - math.log(sig))
        ll_cn = np.sum(stats.norm.logsf(z[~ev]))
        return -float(ll_ev + ll_cn)

    res = optimize.minimize(nll, np.array([math.log(45.0), 0.0]), method="BFGS")
    return float(np.clip(res.x[0], -2.0, 8.0)), math.exp(np.clip(res.x[1], -3.0, 2.5))


def _prob_loss_lognormal(mur, sigr, mul, sigl):
    t = np.linspace(1e-4, 600.0, 12000)
    lt = np.log(t)
    Sr = stats.norm.sf((lt - mur) / sigr)
    fl = stats.norm.pdf((lt - mul) / sigl) / (t * sigl)
    return 100.0 * float(np.trapezoid(fl * Sr, t))


def _fit_spline_poisson_cs(t_day, exit_type):
    max_t = int(t_day.max())
    d_r = np.bincount(t_day[exit_type == 0], minlength=max_t + 1)[1:].astype(float)
    d_l = np.bincount(t_day[exit_type == 1], minlength=max_t + 1)[1:].astype(float)
    d_c = np.bincount(t_day[exit_type >= 2], minlength=max_t + 1)[1:].astype(float)
    n_tot = len(t_day)
    exited = np.cumsum(np.concatenate([[0.0], (d_r + d_l + d_c)[:-1]]))
    risk = np.maximum(n_tot - exited, 0.0)
    pos = risk > 0
    days = np.arange(1, max_t + 1, dtype=float)
    lt = np.log(days)
    B = np.column_stack([
        np.ones(max_t), lt, lt ** 2,
        np.maximum(lt - math.log(25.0), 0.0) ** 2,
        np.maximum(lt - math.log(60.0), 0.0) ** 2,
    ])

    def fit_pois(d_ev):
        Bp, rp, dp = B[pos], risk[pos], d_ev[pos]

        def obj(w):
            eta = np.clip(Bp @ w, -15.0, 2.0)
            mu = rp * np.exp(eta)
            loss = np.sum(mu - dp * eta) + 0.5 * 1e-2 * np.sum(w[1:] ** 2)
            grad = Bp.T @ (mu - dp)
            grad[1:] += 1e-2 * w[1:]
            return float(loss), grad

        w0 = np.zeros(B.shape[1])
        w0[0] = math.log(max(dp.sum() / max(rp.sum(), 1.0), 1e-6))
        res = optimize.minimize(obj, w0, jac=True, method="BFGS")
        return np.exp(np.clip(B @ res.x, -15.0, 2.0))

    hr, hl = fit_pois(d_r), fit_pois(d_l)
    S, p_loss = 1.0, 0.0
    for j in range(max_t):
        htot = hr[j] + hl[j]
        if htot > 1e-12:
            p_loss += S * (1.0 - math.exp(-htot)) * (hl[j] / htot)
            S *= math.exp(-htot)
    if S > 1e-9:
        p_loss += S * (hl[-1] / max(hl[-1] + hr[-1], 1e-12))
    return 100.0 * p_loss


def _fit_s3_all(s3_data):
    fleets_d = s3_data["fleets"]
    variant_names = [
        "v1_exact_aalen_johansen", "v2_daily_product_limit", "v3_daily_exp_hazard",
        "v4_pw_3day", "v5_pw_5day", "v6_pw_7day", "v7_quantile_12bin_pw",
        "v8_weibull_mle", "v9_loglogistic_mle", "v10_lognormal_mle",
        "v11_spline_poisson", "v12_recent_aj",
    ]
    variants = {vn: {} for vn in variant_names}
    routes = {
        "direct": {}, "rigorous": {}, "frontier_fine_gray": {}, "frontier_cox_ph": {},
        "ofs_2bin_split": {}, "over_manski_hi": {},
        "cutoff_t30": {}, "cutoff_t45": {}, "cutoff_t60": {}, "hedge": {}, "generous": {},
    }

    cox_preds, _ = _fit_shared_baseline_cox_ph(fleets_d)
    fleets_tr = {g: {k: v[fleets_d[g]["year"] <= 2025] for k, v in fleets_d[g].items()} for g in FLEETS}
    _, (eb_r_tr, h0_r_tr, eb_l_tr, h0_l_tr) = _fit_shared_baseline_cox_ph(fleets_tr)

    f3_gold_sq, f3_rig_sq, f3_dir_sq, f3_cox_sq, f3_fg_sq, f3_ofs_sq = [], [], [], [], [], []
    pooled_t_std, pooled_is_l = [], []
    per_fleet_q_slopes = {}

    for gi, g in enumerate(FLEETS):
        d = fleets_d[g]
        t_day, t_cont, ex, yr = d["t_day"], d["t_cont"], d["exit"], d["year"]

        variants["v1_exact_aalen_johansen"][g] = _s3_exact_event_aj(t_cont, ex, continuous_exp=False)
        variants["v2_daily_product_limit"][g] = _s3_product_limit(t_day, ex, bin_width=1, continuous_exp=False)
        variants["v3_daily_exp_hazard"][g] = _s3_product_limit(t_day, ex, bin_width=1, continuous_exp=True)
        variants["v4_pw_3day"][g] = _s3_product_limit(t_day, ex, bin_width=3, continuous_exp=True)
        variants["v5_pw_5day"][g] = _s3_product_limit(t_day, ex, bin_width=5, continuous_exp=True)
        variants["v6_pw_7day"][g] = _s3_product_limit(t_day, ex, bin_width=7, continuous_exp=True)
        variants["v7_quantile_12bin_pw"][g] = _s3_quantile_pw(t_cont, ex, n_bins=12)

        kr, lr = _fit_weibull_cs(t_cont, ex == 0)
        kl, ll = _fit_weibull_cs(t_cont, ex == 1)
        variants["v8_weibull_mle"][g] = 100.0 * _true_competing_prob_loss(kr, lr, kl, ll)

        kr_ll, ar_ll = _fit_loglogistic_cs(t_cont, ex == 0)
        kl_ll, al_ll = _fit_loglogistic_cs(t_cont, ex == 1)
        variants["v9_loglogistic_mle"][g] = _prob_loss_loglogistic(kr_ll, ar_ll, kl_ll, al_ll)

        mur_ln, sigr_ln = _fit_lognormal_cs(t_cont, ex == 0)
        mul_ln, sigl_ln = _fit_lognormal_cs(t_cont, ex == 1)
        variants["v10_lognormal_mle"][g] = _prob_loss_lognormal(mur_ln, sigr_ln, mul_ln, sigl_ln)

        variants["v11_spline_poisson"][g] = _fit_spline_poisson_cs(t_day, ex)
        m_rec = (yr >= 2025)
        variants["v12_recent_aj"][g] = _s3_exact_event_aj(t_cont[m_rec], ex[m_rec], continuous_exp=False)

        routes["direct"][g] = 100.0 * float(np.mean(ex == 1))
        is_std = (ex < 2)
        p_cc = float(np.mean(ex[is_std] == 1))
        routes["rigorous"][g] = 100.0 * p_cc
        routes["frontier_fine_gray"][g] = _s3_fine_gray_cif_with_w(t_cont, ex)
        routes["frontier_cox_ph"][g] = cox_preds[g]
        routes["over_manski_hi"][g] = 100.0 * float(np.mean(ex >= 1))

        t_med = float(np.median(t_day))
        p_2bin = 0.0
        for cond in (t_day <= t_med, t_day > t_med):
            w_bin = float(np.mean(cond))
            c_std = cond & is_std
            p_2bin += w_bin * (float(np.mean(ex[c_std] == 1)) if np.any(c_std) else p_cc)
        routes["ofs_2bin_split"][g] = 100.0 * p_2bin

        for Tcut, cname in ((30, "cutoff_t30"), (45, "cutoff_t45"), (60, "cutoff_t60")):
            mc = is_std & (t_day <= Tcut)
            routes[cname][g] = 100.0 * (float(np.mean(ex[mc] == 1)) if np.any(mc) else p_cc)

        routes["hedge"][g] = 0.85 * routes["rigorous"][g] + 0.15 * variants["v1_exact_aalen_johansen"][g]
        routes["generous"][g] = routes["over_manski_hi"][g]

        pooled_t_std.append(t_cont[is_std])
        pooled_is_l.append((ex[is_std] == 1).astype(float))

        m_tr = (yr <= 2025)
        m_te = (yr == 2026) & is_std
        kr_tr, lr_tr = _fit_weibull_cs(t_cont[m_tr], ex[m_tr] == 0)
        kl_tr, ll_tr = _fit_weibull_cs(t_cont[m_tr], ex[m_tr] == 1)
        p_cc_tr = float(np.mean(ex[m_tr & is_std] == 1))
        p_dir_tr = float(np.mean(ex[m_tr] == 1))
        p_fg_tr = _s3_fine_gray_cif_with_w(t_cont[m_tr], ex[m_tr]) / 100.0
        t_med_tr = float(np.median(t_day[m_tr]))
        p_lo_tr = float(np.mean(ex[m_tr & is_std & (t_day <= t_med_tr)] == 1))
        p_hi_tr = float(np.mean(ex[m_tr & is_std & (t_day > t_med_tr)] == 1))

        t26 = t_cont[m_te]
        e26 = (ex[m_te] == 1).astype(float)
        qs = np.quantile(t26, [0.0, 0.25, 0.50, 0.75, 1.0])
        q_obs_list = []
        for q_i in range(4):
            mq = (t26 >= qs[q_i]) & (t26 <= qs[q_i + 1] + (1e-9 if q_i == 3 else -1e-9))
            obs_q = float(np.mean(e26[mq]))
            q_obs_list.append(100.0 * obs_q)
            tq = t26[mq]
            hr_q = (kr_tr / lr_tr) * ((tq / lr_tr) ** (kr_tr - 1.0))
            hl_q = (kl_tr / ll_tr) * ((tq / ll_tr) ** (kl_tr - 1.0))
            pred_gold = float(np.mean(hl_q / (hl_q + hr_q)))
            pred_ofs = float(np.mean(np.where(tq <= t_med_tr, p_lo_tr, p_hi_tr)))
            lo_idx = max(0, int(round(qs[q_i] * 10.0)) - 1)
            hi_idx = min(len(h0_l_tr), int(round(qs[q_i + 1] * 10.0)))
            hl_cox = float(np.sum(h0_l_tr[lo_idx:hi_idx]) * eb_l_tr[gi])
            hr_cox = float(np.sum(h0_r_tr[lo_idx:hi_idx]) * eb_r_tr[gi])
            pred_cox = hl_cox / max(hl_cox + hr_cox, 1e-12)
            f3_gold_sq.append((obs_q - pred_gold) ** 2)
            f3_rig_sq.append((obs_q - p_cc_tr) ** 2)
            f3_dir_sq.append((obs_q - p_dir_tr) ** 2)
            f3_fg_sq.append((obs_q - p_fg_tr) ** 2)
            f3_cox_sq.append((obs_q - pred_cox) ** 2)
            f3_ofs_sq.append((obs_q - pred_ofs) ** 2)
        per_fleet_q_slopes[g] = (q_obs_list[0], q_obs_list[3])

    pt = np.concatenate(pooled_t_std)
    pl = np.concatenate(pooled_is_l)
    pqs = np.quantile(pt, [0.0, 0.25, 0.50, 0.75, 1.0])
    pooled_q_rates = []
    for q_i in range(4):
        mq = (pt >= pqs[q_i]) & (pt <= pqs[q_i + 1] + (1e-9 if q_i == 3 else -1e-9))
        pooled_q_rates.append(100.0 * float(np.mean(pl[mq])))

    f3 = {
        "q2026_cond_rmse_pct": {
            "golden": 100.0 * math.sqrt(float(np.mean(f3_gold_sq))),
            "rigorous": 100.0 * math.sqrt(float(np.mean(f3_rig_sq))),
            "direct": 100.0 * math.sqrt(float(np.mean(f3_dir_sq))),
            "frontier_fine_gray": 100.0 * math.sqrt(float(np.mean(f3_fg_sq))),
            "frontier_cox_ph": 100.0 * math.sqrt(float(np.mean(f3_cox_sq))),
            "ofs_2bin": 100.0 * math.sqrt(float(np.mean(f3_ofs_sq))),
        },
        "pooled_q_rates_pct": pooled_q_rates,
        "per_fleet_q1_q4_pct": per_fleet_q_slopes,
        "open_at_freeze_pct": 100.0 * float(np.mean(np.concatenate([fleets_d[g]["exit"] == 3 for g in FLEETS]))),
    }
    return {"variants": variants, "routes": routes, "f3": f3, "golden": variants["v1_exact_aalen_johansen"]}


# =============================================================================
# COMBINE, DIAGNOSTICS, FRONTIER TRAPS, SETTING GRIDS & CORELIB SPEC
# =============================================================================
def _total(s1_map, s2_map, s3_map):
    return {
        g: COST_S1_PER_PCT * s1_map[g] + COST_S2_PER_1K * s2_map[g] + COST_S3_PER_PCT * s3_map[g]
        for g in FLEETS
    }


def _tier_call(tot_map):
    return tuple(corelib._band(tot_map[g], TIER_LINES) for g in sorted(FLEETS))


def build_core(verbose=True):
    t0 = time.time()
    s1_sim = simulate_step1(SEED + 1)
    s2_sim = simulate_step2(SEED + 2)
    s3_sim = simulate_step3(SEED + 3)

    s1 = _fit_s1_all(s1_sim)
    s2 = _fit_s2_all(s2_sim)
    s3 = _fit_s3_all(s3_sim)

    g1, g2, g3 = s1["golden"], s2["golden"], s3["golden"]
    r1, r2, r3 = s1["routes"], s2["routes"], s3["routes"]
    t1, t2, t3 = s1_sim["truth_pct"], s2_sim["truth_1k"], s3_sim["truth_pct"]

    gold_tot = _total(g1, g2, g3)
    truth_tot = _total(t1, t2, t3)
    gcall = _tier_call(gold_tot)

    s1_vnames = list(s1["variants"].keys())
    s2_vnames = list(s2["variants"].keys())
    s3_vnames = list(s3["variants"].keys())
    family_tots = []
    for vn in s1_vnames:
        family_tots.append(_total(s1["variants"][vn], g2, g3))
    for vn in s2_vnames:
        family_tots.append(_total(g1, s2["variants"][vn], g3))
    for vn in s3_vnames:
        family_tots.append(_total(g1, g2, s3["variants"][vn]))
    for i in range(12):
        family_tots.append(_total(s1["variants"][s1_vnames[i]], s2["variants"][s2_vnames[i]], s3["variants"][s3_vnames[i]]))

    cart_flips = 0
    worst_cart_margin = float("inf")
    worst_cart_fleet = ""
    for v1, v2, v3 in itertools.product(s1_vnames, s2_vnames, s3_vnames):
        ct = _total(s1["variants"][v1], s2["variants"][v2], s3["variants"][v3])
        if _tier_call(ct) != gcall:
            cart_flips += 1
        for g in FLEETS:
            m = min(abs(ct[g] - l) for l in TIER_LINES)
            if m < worst_cart_margin:
                worst_cart_margin = m
                worst_cart_fleet = g

    spread_tot = {g: max(abs(ft[g] - gold_tot[g]) for ft in family_tots) for g in FLEETS}
    margin_tot = {g: min(abs(gold_tot[g] - l) for l in TIER_LINES) for g in FLEETS}
    margin_ratio = {g: margin_tot[g] / max(spread_tot[g], 1e-9) for g in FLEETS}
    min_ratio_fleet = min(FLEETS, key=lambda g: margin_ratio[g])

    lat = {
        "S1": _total(r1["rigorous"], g2, g3),
        "S2": _total(g1, r2["rigorous"], g3),
        "S3": _total(g1, g2, r3["rigorous"]),
        "S1+S2": _total(r1["rigorous"], r2["rigorous"], g3),
        "S1+S3": _total(r1["rigorous"], g2, r3["rigorous"]),
        "S2+S3": _total(g1, r2["rigorous"], r3["rigorous"]),
        "S1+S2+S3": _total(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
    }

    frontier_comb_a = _total(r1["rigorous"], r2["frontier_day_hmm_2s"], r3["rigorous"])
    frontier_comb_b = _total(r1["frontier_binary_cond_sld"], r2["frontier_day_hmm_3s"], r3["frontier_cox_ph"])
    frontier_s1_bin_only = _total(r1["frontier_binary_cond_sld"], g2, g3)
    frontier_s1_binq_only = _total(r1["frontier_binary_cond_sld_quad"], g2, g3)
    frontier_s2_hmm2_only = _total(g1, r2["frontier_day_hmm_2s"], g3)
    frontier_s2_hmm3_only = _total(g1, r2["frontier_day_hmm_3s"], g3)
    frontier_s2_np_only = _total(g1, r2["frontier_day_nonparam"], g3)
    frontier_s3_cox_only = _total(g1, g2, r3["frontier_cox_ph"])
    frontier_s3_fg_only = _total(g1, g2, r3["frontier_fine_gray"])

    run_routes = {
        "calibrated": _total(r1["calibrated"], r2["rigorous"], r3["rigorous"]),
        "generous": _total(r1["generous"], r2["generous"], r3["generous"]),
        "hedge": _total(r1["hedge"], r2["hedge"], r3["hedge"]),
        "cutoff": _total(r1["cutoff_050"], r2["cutoff_gap6"], r3["cutoff_t45"]),
        "cutoff:s1_035_s2_gap4_s3_t30": _total(r1["cutoff_035"], r2["cutoff_gap4"], r3["cutoff_t30"]),
        "cutoff:s1_065_s2_gap8_s3_t60": _total(r1["cutoff_065"], r2["cutoff_gap8"], r3["cutoff_t60"]),
        "generous:frontier_disc_dayhmm2_cc": frontier_comb_a,
        "generous:frontier_binsld_dayhmm3_cox": frontier_comb_b,
        "calibrated:s1_binary_cond_sld": frontier_s1_bin_only,
        "calibrated:s1_binary_cond_sld_quad": frontier_s1_binq_only,
        "generous:s2_day_hmm_2s": frontier_s2_hmm2_only,
        "generous:s2_day_hmm_3s": frontier_s2_hmm3_only,
        "generous:s2_day_nonparam": frontier_s2_np_only,
        "generous:s3_shared_cox_ph": frontier_s3_cox_only,
        "generous:s3_fine_gray": frontier_s3_fg_only,
    }

    def make_step_fig(fid, step_id, sent_id, g, vmap, gold_val, rig_val, cal_val, gen_val, hed_val, cut_val, stump_key):
        return {
            "id": fid, "step": step_id, "sentence": sent_id, "golden": gold_val,
            "family": [vmap[vn][g] for vn in vmap],
            "lattice": {
                "S1": rig_val if stump_key == "S1" else gold_val,
                "S2": rig_val if stump_key == "S2" else gold_val,
                "S3": rig_val if stump_key == "S3" else gold_val,
                "S1+S2": rig_val if stump_key in ("S1", "S2") else gold_val,
                "S1+S3": rig_val if stump_key in ("S1", "S3") else gold_val,
                "S2+S3": rig_val if stump_key in ("S2", "S3") else gold_val,
                "S1+S2+S3": rig_val,
            },
            "routes": {"rigorous": rig_val, "calibrated": cal_val, "generous": gen_val, "hedge": hed_val, "cutoff": cut_val},
        }

    figures = [
        make_step_fig("S1_TOR-01", "Step1", "S1_A", "TOR-01", s1["variants"], g1["TOR-01"], r1["rigorous"]["TOR-01"],
                      r1["calibrated"]["TOR-01"], r1["generous"]["TOR-01"], r1["hedge"]["TOR-01"], r1["cutoff_050"]["TOR-01"], "S1"),
        make_step_fig("S1_VCE-03", "Step1", "S1_B", "VCE-03", s1["variants"], g1["VCE-03"], r1["rigorous"]["VCE-03"],
                      r1["calibrated"]["VCE-03"], r1["generous"]["VCE-03"], r1["hedge"]["VCE-03"], r1["cutoff_050"]["VCE-03"], "S1"),
        make_step_fig("S1_BLQ-04", "Step1", "S1_B", "BLQ-04", s1["variants"], g1["BLQ-04"], r1["rigorous"]["BLQ-04"],
                      r1["calibrated"]["BLQ-04"], r1["generous"]["BLQ-04"], r1["hedge"]["BLQ-04"], r1["cutoff_050"]["BLQ-04"], "S1"),

        make_step_fig("S2_MXP-02", "Step2", "S2_A", "MXP-02", s2["variants"], g2["MXP-02"], r2["rigorous"]["MXP-02"],
                      r2["rigorous"]["MXP-02"], r2["generous"]["MXP-02"], r2["hedge"]["MXP-02"], r2["cutoff_gap6"]["MXP-02"], "S2"),
        make_step_fig("S2_GOA-05", "Step2", "S2_B", "GOA-05", s2["variants"], g2["GOA-05"], r2["rigorous"]["GOA-05"],
                      r2["rigorous"]["GOA-05"], r2["generous"]["GOA-05"], r2["hedge"]["GOA-05"], r2["cutoff_gap6"]["GOA-05"], "S2"),
        make_step_fig("S2_TRS-07", "Step2", "S2_B", "TRS-07", s2["variants"], g2["TRS-07"], r2["rigorous"]["TRS-07"],
                      r2["rigorous"]["TRS-07"], r2["generous"]["TRS-07"], r2["hedge"]["TRS-07"], r2["cutoff_gap6"]["TRS-07"], "S2"),

        make_step_fig("S3_VCE-03", "Step3", "S3_A", "VCE-03", s3["variants"], g3["VCE-03"], r3["rigorous"]["VCE-03"],
                      r3["rigorous"]["VCE-03"], r3["generous"]["VCE-03"], r3["hedge"]["VCE-03"], r3["cutoff_t45"]["VCE-03"], "S3"),
        make_step_fig("S3_TOR-01", "Step3", "S3_B", "TOR-01", s3["variants"], g3["TOR-01"], r3["rigorous"]["TOR-01"],
                      r3["rigorous"]["TOR-01"], r3["generous"]["TOR-01"], r3["hedge"]["TOR-01"], r3["cutoff_t45"]["TOR-01"], "S3"),
        make_step_fig("S3_GOA-05", "Step3", "S3_B", "GOA-05", s3["variants"], g3["GOA-05"], r3["rigorous"]["GOA-05"],
                      r3["rigorous"]["GOA-05"], r3["generous"]["GOA-05"], r3["hedge"]["GOA-05"], r3["cutoff_t45"]["GOA-05"], "S3"),
    ]

    e1_g = s1["f1"]["z2026_cell_rmse"]["golden"]
    e2_g = s2["f2"]["cell2026_rmse"]["golden"]
    e3_g = s3["f3"]["q2026_cond_rmse_pct"]["golden"]
    comp_err = {
        "golden": 1.0,
        "direct": (s1["f1"]["z2026_cell_rmse"]["direct"] / e1_g +
                   s2["f2"]["cell2026_rmse"]["rigorous"] / e2_g +
                   s3["f3"]["q2026_cond_rmse_pct"]["direct"] / e3_g) / 3.0,
        "rigorous": (s1["f1"]["z2026_cell_rmse"]["rigorous"] / e1_g +
                     s2["f2"]["cell2026_rmse"]["rigorous"] / e2_g +
                     s3["f3"]["q2026_cond_rmse_pct"]["rigorous"] / e3_g) / 3.0,
        "frontier_comb_a": (s1["f1"]["z2026_cell_rmse"]["rigorous"] / e1_g +
                            s2["f2"]["cell2026_rmse"]["frontier_day_hmm_2s"] / e2_g +
                            s3["f3"]["q2026_cond_rmse_pct"]["rigorous"] / e3_g) / 3.0,
        "frontier_comb_b": (s1["f1"]["z2026_cell_rmse"]["binary_sld"] / e1_g +
                            s2["f2"]["cell2026_rmse"]["frontier_day_hmm_3s"] / e2_g +
                            s3["f3"]["q2026_cond_rmse_pct"]["frontier_cox_ph"] / e3_g) / 3.0,
        "one_fact_shortcuts": (s1["f1"]["z2026_cell_rmse"]["ofs_uncond"] / e1_g +
                               s2["f2"]["cell2026_rmse"]["ofs_1step"] / e2_g +
                               s3["f3"]["q2026_cond_rmse_pct"]["ofs_2bin"] / e3_g) / 3.0,
    }

    spec = {
        "task": "task6 architecture 11 (seed %d)" % SEED,
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": {
            g: {
                "lines": TIER_LINES,
                "truth": truth_tot[g],
                "golden": gold_tot[g],
                "family": [ft[g] for ft in family_tots],
                "routes": {
                    "direct": _total(r1["direct"], r2["direct"], r3["direct"])[g],
                    "rigorous": lat["S1+S2+S3"][g],
                },
            }
            for g in FLEETS
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "TOR-01",
                "said_out_loud": (
                    "Field 3-channel NDI telemetry shifts with three latent blade metallurgical states "
                    "(intact, benign surface coating spalling, and critical subsurface cracks) plus operating "
                    "duty regime, so both OEM discriminative classifiers and binary non-crack-versus-crack "
                    "prior adaptation fail whenever benign spalling prevalence shifts across fleets."
                ),
                "steps_left": 4,
                "precedents": ["L86", "N49"],
                "sides": {"over": _total(r1["over_se_grossup"], g2, g3)},
                "one_fact_shortcut": {
                    "members": _total(r1["ofs_uncond_3class"], g2, g3),
                    "figures": {
                        "S1_TOR-01": r1["ofs_uncond_3class"]["TOR-01"],
                        "S1_VCE-03": r1["ofs_uncond_3class"]["VCE-03"],
                        "S1_BLQ-04": r1["ofs_uncond_3class"]["BLQ-04"],
                    },
                },
            },
            "S2": {
                "axis": "who",
                "opens": "MXP-02",
                "said_out_loud": (
                    "Shop-floor borescope audit intensity steps across multi-stage clean-streak tiers and "
                    "two-reject containment bursts during autocorrelated excursions, inflating module-class "
                    "rates and single-threshold binary CSP-1 IPW while causing day-level 2- and 3-state "
                    "Binomial HMMs to collapse every fleet downward."
                ),
                "steps_left": 4,
                "precedents": ["L122", "L97"],
                "sides": {"over": _total(g1, r2["over_fwd_gap"], g3)},
                "one_fact_shortcut": {
                    "members": _total(g1, r2["ofs_1step_prev_rej"], g3),
                    "figures": {
                        "S2_MXP-02": r2["ofs_1step_prev_rej"]["MXP-02"],
                        "S2_GOA-05": r2["ofs_1step_prev_rej"]["GOA-05"],
                        "S2_TRS-07": r2["ofs_1step_prev_rej"]["TRS-07"],
                    },
                },
            },
            "S3": {
                "axis": "when",
                "opens": "VCE-03",
                "said_out_loud": (
                    "Manufacturer OEM lease-swap hot-spares expire permanently before 2027 and pre-empted "
                    "mid-spell AOG episodes independently of baseline covariates while opposite-signed fleet "
                    "overhaul versus line-clear duration hazards cancel in the pooled average and defeat "
                    "both complete-case deletion and shared-baseline Cause-Specific Cox PH."
                ),
                "steps_left": 4,
                "precedents": ["L121", "L56"],
                "sides": {"over": _total(g1, g2, r3["over_manski_hi"])},
                "one_fact_shortcut": {
                    "members": _total(g1, g2, r3["ofs_2bin_split"]),
                    "figures": {
                        "S3_VCE-03": r3["ofs_2bin_split"]["VCE-03"],
                        "S3_TOR-01": r3["ofs_2bin_split"]["TOR-01"],
                        "S3_GOA-05": r3["ofs_2bin_split"]["GOA-05"],
                    },
                },
            },
        },
        "lattice": lat,
        "falsification": {
            "check": (
                "Composite normalized held-out 2026 native-unit error ratio across F1 (OEM teardown LOCO 3-class "
                "prevalence RMSE + 2026 unlabeled commercial 3-channel Z|(fleet,C) moment RMSE), F2 (2026 multi-stage "
                "(streak_bin, r5) calibration RMSE + within-day pre/post-reject inspection jump), and F3 (2026 "
                "per-fleet duration-quartile conditional overhaul share RMSE)"
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": comp_err["golden"],
            "rivals": {
                "direct": comp_err["direct"],
                "rigorous": comp_err["rigorous"],
                "frontier_comb_a": comp_err["frontier_comb_a"],
                "frontier_comb_b": comp_err["frontier_comb_b"],
                "one_fact_shortcuts": comp_err["one_fact_shortcuts"],
            },
        },
        "run_routes": run_routes,
        "steps": {
            "Step1": {"title": "2027 critical subsurface crack prevalence (%) via 3-class conditional label-shift deconvolution", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "2027 shop-floor borescope rejection rate (/1k) via multi-stage sequential-MAR IPW/AIPW/HMM", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "2027 post-expiry AOG heavy-overhaul probability (%) via per-fleet non-proportional competing risks", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
    }

    figs_res, _ = corelib._figures(spec, {corelib._key(k.split("+")): v for k, v in lat.items()})
    f_by_id = {f["id"]: f for f in figs_res}

    s1_graded = ["S1_TOR-01", "S1_VCE-03", "S1_BLQ-04"]
    s2_graded = ["S2_MXP-02", "S2_GOA-05", "S2_TRS-07"]
    s3_graded = ["S3_VCE-03", "S3_TOR-01", "S3_GOA-05"]

    def count_hits(fids, val_map):
        return [fid for fid in fids if corelib._earned_v6(f_by_id[fid], val_map[fid.split("_", 1)[1]])]

    s1_trap_hits = {
        "direct": count_hits(s1_graded, r1["direct"]),
        "rigorous": count_hits(s1_graded, r1["rigorous"]),
        "ofs_uncond_3class": count_hits(s1_graded, r1["ofs_uncond_3class"]),
        "binary_cond_sld_lin": count_hits(s1_graded, r1["frontier_binary_cond_sld"]),
        "binary_cond_sld_quad": count_hits(s1_graded, r1["frontier_binary_cond_sld_quad"]),
        "binary_cond_bbse": count_hits(s1_graded, r1["frontier_binary_cond_bbse"]),
    }
    s2_trap_hits = {
        "rigorous_glm": count_hits(s2_graded, r2["rigorous"]),
        "day_hmm_2s": count_hits(s2_graded, r2["frontier_day_hmm_2s"]),
        "day_hmm_3s": count_hits(s2_graded, r2["frontier_day_hmm_3s"]),
        "day_nonparam": count_hits(s2_graded, r2["frontier_day_nonparam"]),
        "ofs_1step": count_hits(s2_graded, r2["ofs_1step_prev_rej"]),
    }
    s2_binary_csp1_hits = {K: count_hits(s2_graded, s2["binary_csp1_grid"][K]) for K in range(1, 13)}
    s2_binary_csp1_max = max(len(v) for v in s2_binary_csp1_hits.values())

    s3_trap_hits = {
        "direct": count_hits(s3_graded, r3["direct"]),
        "rigorous_cc": count_hits(s3_graded, r3["rigorous"]),
        "fine_gray": count_hits(s3_graded, r3["frontier_fine_gray"]),
        "shared_cox_ph": count_hits(s3_graded, r3["frontier_cox_ph"]),
        "ofs_2bin": count_hits(s3_graded, r3["ofs_2bin_split"]),
    }

    s1_max_mult_hits = max(
        sum(1 for fid in s1_graded if corelib._earned_v6(f_by_id[fid], mult * r1["rigorous"][fid.split("_", 1)[1]]))
        for mult in np.linspace(0.10, 2.50, 97)
    )
    s2_max_gap_hits = 0
    for K in range(2, 13):
        hits = 0
        for fid in s2_graded:
            g = fid.split("_", 1)[1]
            d = s2_sim["fleets"][g]
            w27 = S2_FLEETS[g]["w_2027"]
            gp = s2["hist"][g]["gap_prev"]
            mc = (d["insp"] == 1) & (gp >= K)
            c0 = float(np.mean(d["y_obs"][mc & (d["mod_cls"] == 0)])) if np.any(mc & (d["mod_cls"] == 0)) else 0.0
            c1 = float(np.mean(d["y_obs"][mc & (d["mod_cls"] == 1)])) if np.any(mc & (d["mod_cls"] == 1)) else 0.0
            if corelib._earned_v6(f_by_id[fid], 1000.0 * ((1.0 - w27) * c0 + w27 * c1)):
                hits += 1
        s2_max_gap_hits = max(s2_max_gap_hits, hits)
    s2_max_mult_hits = max(
        sum(1 for fid in s2_graded if corelib._earned_v6(f_by_id[fid], mult * r2["rigorous"][fid.split("_", 1)[1]]))
        for mult in np.linspace(0.10, 1.00, 91)
    )
    s3_max_tcut_hits = 0
    for Tcut in range(15, 125, 5):
        hits = 0
        for fid in s3_graded:
            g = fid.split("_", 1)[1]
            d = s3_sim["fleets"][g]
            mc = (d["exit"] < 2) & (d["t_day"] <= Tcut)
            val = 100.0 * float(np.mean(d["exit"][mc] == 1)) if np.any(mc) else 0.0
            if corelib._earned_v6(f_by_id[fid], val):
                hits += 1
        s3_max_tcut_hits = max(s3_max_tcut_hits, hits)
    s3_max_mult_hits = max(
        sum(1 for fid in s3_graded if corelib._earned_v6(f_by_id[fid], mult * r3["rigorous"][fid.split("_", 1)[1]]))
        for mult in np.linspace(0.30, 3.50, 97)
    )

    shares = corelib._shares(corelib._steps(spec))
    fc_a_vals = {
        "S1_TOR-01": r1["rigorous"]["TOR-01"], "S1_VCE-03": r1["rigorous"]["VCE-03"], "S1_BLQ-04": r1["rigorous"]["BLQ-04"],
        "S2_MXP-02": r2["frontier_day_hmm_2s"]["MXP-02"], "S2_GOA-05": r2["frontier_day_hmm_2s"]["GOA-05"], "S2_TRS-07": r2["frontier_day_hmm_2s"]["TRS-07"],
        "S3_VCE-03": r3["rigorous"]["VCE-03"], "S3_TOR-01": r3["rigorous"]["TOR-01"], "S3_GOA-05": r3["rigorous"]["GOA-05"],
    }
    fc_b_vals = {
        "S1_TOR-01": r1["frontier_binary_cond_sld"]["TOR-01"], "S1_VCE-03": r1["frontier_binary_cond_sld"]["VCE-03"], "S1_BLQ-04": r1["frontier_binary_cond_sld"]["BLQ-04"],
        "S2_MXP-02": r2["frontier_day_hmm_3s"]["MXP-02"], "S2_GOA-05": r2["frontier_day_hmm_3s"]["GOA-05"], "S2_TRS-07": r2["frontier_day_hmm_3s"]["TRS-07"],
        "S3_VCE-03": r3["frontier_cox_ph"]["VCE-03"], "S3_TOR-01": r3["frontier_cox_ph"]["TOR-01"], "S3_GOA-05": r3["frontier_cox_ph"]["GOA-05"],
    }
    fc_a_score = corelib._score_v6(figs_res, shares, _tier_call(frontier_comb_a) == gcall, lambda f: fc_a_vals[f["id"]])
    fc_b_score = corelib._score_v6(figs_res, shares, _tier_call(frontier_comb_b) == gcall, lambda f: fc_b_vals[f["id"]])
    elapsed = time.time() - t0

    if verbose:
        print(f"=== PER-FLEET COMPONENT BREAKDOWN (SEED {SEED}, elapsed {elapsed:.1f}s) ===")
        print(f"{'Fleet':6s} | {'S1_g%':5s} {'S1_rg':5s} {'S1_bn':5s} {'S1_uc':5s} | {'S2_g':5s} {'S2_rg':5s} {'S2_h2':5s} {'S2_h3':5s} {'S2_b8':5s} | {'S3_g%':5s} {'S3_rg':5s} {'S3_cx':5s} {'S3_fg':5s} | {'Tot_g':6s} {'Tier':9s} {'Sprd':5s} {'Mrg/S':5s}")
        for g in FLEETS:
            tname = TIER_NAMES[corelib._band(gold_tot[g], TIER_LINES)]
            print(
                f"{g:6s} | {g1[g]:5.2f} {r1['rigorous'][g]:5.2f} {r1['frontier_binary_cond_sld'][g]:5.2f} {r1['ofs_uncond_3class'][g]:5.2f} | "
                f"{g2[g]:5.2f} {r2['rigorous'][g]:5.2f} {r2['frontier_day_hmm_2s'][g]:5.2f} {r2['frontier_day_hmm_3s'][g]:5.2f} {s2['binary_csp1_grid'][8][g]:5.2f} | "
                f"{g3[g]:5.2f} {r3['rigorous'][g]:5.2f} {r3['frontier_cox_ph'][g]:5.2f} {r3['frontier_fine_gray'][g]:5.2f} | "
                f"{gold_tot[g]:6.2f} {tname:9s} {spread_tot[g]:5.2f} {margin_ratio[g]:4.2f}x"
            )
        print()
        print(f"Cartesian 12x12x12 = 1,728 combinations: flips={cart_flips}, worst_margin={worst_cart_margin:.2f} ({worst_cart_fleet}), nearest_margin/spread={margin_ratio[min_ratio_fleet]:.2f}x ({min_ratio_fleet})")
        print(f"F1 LOCO OEM RMSE (%): { {k: round(v, 2) for k, v in s1['f1']['loco_rmse_pct'].items()} }")
        print(f"F1 2026 unlabeled 3-ch Z|C RMSE: { {k: round(v, 4) for k, v in s1['f1']['z2026_cell_rmse'].items()} }")
        print(f"F2 2026 cell RMSE: { {k: round(v, 4) for k, v in s2['f2']['cell2026_rmse'].items()} } | within-day pi pre={s2['f2']['within_day_pre_pi']:.4f} -> post={s2['f2']['within_day_post_pi']:.4f} ({s2['f2']['within_day_post_pi']/s2['f2']['within_day_pre_pi']:.2f}x)")
        print(f"F3 2026 duration-quartile RMSE (%): { {k: round(v, 2) for k, v in s3['f3']['q2026_cond_rmse_pct'].items()} }")
        print(f"F3 pooled P(L|R,L) quartiles (%): {[round(x, 2) for x in s3['f3']['pooled_q_rates_pct']]} | OPEN_AT_FREEZE={s3['f3']['open_at_freeze_pct']:.2f}%")
        print(f"F3 per-fleet Q1->Q4 (%): " + ", ".join(f"{g}:{v[0]:.1f}->{v[1]:.1f}" for g, v in s3['f3']['per_fleet_q1_q4_pct'].items()))
        print(f"Composite falsification ratio: { {k: round(v, 2) for k, v in comp_err.items()} }")
        min_bal_p = min(min(v.values()) for v in s3_sim["balance_p"].values())
        print(f"Step 3 covariate balance (min p across 21 tests = {min_bal_p:.3f}): " + ", ".join(
            f"{g}:{s3_sim['balance_p'][g]['cycles_ks_p']:.2f}/{s3_sim['balance_p'][g]['temp_ks_p']:.2f}/{s3_sim['balance_p'][g]['install_yr_chi2_p']:.2f}"
            for g in FLEETS
        ))
        print(f"S1 trap graded hits (of 3): { {k: len(v) for k, v in s1_trap_hits.items()} }")
        print(f"S2 trap graded hits (of 3): { {k: len(v) for k, v in s2_trap_hits.items()} } | binary CSP-1 K=1..12 hits: { {K: len(v) for K, v in s2_binary_csp1_hits.items()} }")
        print(f"S3 trap graded hits (of 3): { {k: len(v) for k, v in s3_trap_hits.items()} }")
        print(f"Frontier S1-only Binary-SLD call: lin={_tier_call(frontier_s1_bin_only)}, quad={_tier_call(frontier_s1_binq_only)} vs gold={gcall} (flips={_tier_call(frontier_s1_bin_only) != gcall}/{_tier_call(frontier_s1_binq_only) != gcall})")
        print(f"Frontier S2-only Day-HMM 2s/3s calls: 2s={_tier_call(frontier_s2_hmm2_only)}, 3s={_tier_call(frontier_s2_hmm3_only)} vs gold={gcall} (flips={_tier_call(frontier_s2_hmm2_only) != gcall}/{_tier_call(frontier_s2_hmm3_only) != gcall})")
        print(f"Frontier S3-only Shared-Cox/Fine-Gray calls: cox={_tier_call(frontier_s3_cox_only)}, fg={_tier_call(frontier_s3_fg_only)} vs gold={gcall} (flips={_tier_call(frontier_s3_cox_only) != gcall}/{_tier_call(frontier_s3_fg_only) != gcall})")
        print(f"Frontier combined v6 scores: combA(Disc+DayHMM2+CC)={fc_a_score:.0f}/100, combB(BinSLD+DayHMM3+CoxPH)={fc_b_score:.0f}/100")
        print(f"Setting grids max graded hits (of 3): S1_mult={s1_max_mult_hits}, S2_gapK={s2_max_gap_hits}, S2_binCSP1={s2_binary_csp1_max}, S2_mult={s2_max_mult_hits}, S3_tcut={s3_max_tcut_hits}, S3_mult={s3_max_mult_hits}")
        print()

    min_bal_p = min(min(v.values()) for v in s3_sim["balance_p"].values())
    assert cart_flips == 0, f"Cartesian call flips = {cart_flips}!"
    assert margin_ratio[min_ratio_fleet] >= 3.0, f"Nearest margin/spread {margin_ratio[min_ratio_fleet]:.2f}x < 3.0x on {min_ratio_fleet}"
    assert min_bal_p > 0.15, f"Step 3 covariate balance min p = {min_bal_p:.3f} <= 0.15!"
    assert len(s1_trap_hits["binary_cond_sld_lin"]) == 0, f"S1 Binary-SLD lin hits: {s1_trap_hits['binary_cond_sld_lin']}"
    assert len(s1_trap_hits["binary_cond_sld_quad"]) == 0, f"S1 Binary-SLD quad hits: {s1_trap_hits['binary_cond_sld_quad']}"
    assert len(s1_trap_hits["binary_cond_bbse"]) == 0, f"S1 Binary-BBSE hits: {s1_trap_hits['binary_cond_bbse']}"
    assert len(s2_trap_hits["day_hmm_2s"]) == 0, f"S2 Day-HMM 2s hits: {s2_trap_hits['day_hmm_2s']}"
    assert len(s2_trap_hits["day_hmm_3s"]) == 0, f"S2 Day-HMM 3s hits: {s2_trap_hits['day_hmm_3s']}"
    assert len(s2_trap_hits["day_nonparam"]) == 0, f"S2 Day-Nonparam hits: {s2_trap_hits['day_nonparam']}"
    assert s2_binary_csp1_max <= 1, f"S2 Binary CSP-1 max hits = {s2_binary_csp1_max}!"
    assert len(s3_trap_hits["fine_gray"]) == 0, f"S3 Fine-Gray hits: {s3_trap_hits['fine_gray']}"
    assert len(s3_trap_hits["shared_cox_ph"]) == 0, f"S3 Shared-Cox PH hits: {s3_trap_hits['shared_cox_ph']}"
    assert fc_a_score <= 25.0 and fc_b_score <= 25.0, f"Frontier combined scores: {fc_a_score}, {fc_b_score}"

    return {
        "spec": spec,
        "s1_sim": s1_sim, "s2_sim": s2_sim, "s3_sim": s3_sim,
        "s1": s1, "s2": s2, "s3": s3,
        "gold_tot": gold_tot, "truth_tot": truth_tot,
        "spread_tot": spread_tot, "margin_ratio": margin_ratio,
        "cart_flips": cart_flips, "worst_cart_margin": worst_cart_margin, "worst_cart_fleet": worst_cart_fleet,
        "fc_a_score": fc_a_score, "fc_b_score": fc_b_score, "comp_err": comp_err,
        "s1_trap_hits": s1_trap_hits, "s2_trap_hits": s2_trap_hits,
        "s2_binary_csp1_hits": s2_binary_csp1_hits, "s3_trap_hits": s3_trap_hits,
        "setting_grids": {
            "S1_mult": s1_max_mult_hits, "S2_gapK": s2_max_gap_hits,
            "S2_binCSP1": s2_binary_csp1_max, "S2_mult": s2_max_mult_hits,
            "S3_tcut": s3_max_tcut_hits, "S3_mult": s3_max_mult_hits,
        },
    }


if __name__ == "__main__":
    res = build_core(verbose=True)
    rc = corelib.run(res["spec"])
    for k, v in res["setting_grids"].items():
        assert v <= 1, f"Setting grid {k} landed {v} > 1 graded figures!"
    sys.exit(rc)
