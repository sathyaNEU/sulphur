#!/usr/bin/env python3
"""task23 architecture 2: Tallowmere Basin Authority (Tasmania, Australia) FY2027/28 dissolved reactive phosphorus
(DRP) catchment remediation selection.

Three strictly independent analytical steps on disjoint archives, combined multiplicatively (non-additive ratio):
  Step 1 (what):    Minimum-volume enclosing simplex / SISAL end-member unmixing of 4-tracer stream geochemistry
                    with zero pure-source samples (Craig 1994 / Bioucas-Dias 2009 / Lin et al. 2015).
  Step 2 (unit):    Power-law variance-scaling network flow tomography of 9 unmonitored subsurface karst conduits
                    from 3 upstream weir inflows and 3 downstream lake-arm spring outflows (Cao et al. JASA 2000).
  Step 3 (against): Zero-skewness 4th-order DirectLiNGAM causal DAG discovery separating upstream confounder
                    (North Arm), downstream collider (East Arm), and causal mediator (South Arm) across identical
                    hydrochemical variable triples (Shimizu et al. JMLR 2006).

Combine (ungraded ratio, only the #1 ranked proposal recommendation is graded):
  Abatement Yield_p = (L_{s(p)} * eta_p * f_{a(p)->b(p)} * beta_{b(p)}) / Cost_p   (ug/L DRP reduction per AUD M)

This module generates the canonical world arrays, runs the golden estimators, all 12+ defensible variants,
all hurried/direct/rigorous/run routes, one-fact shortcuts, and over-corrections, and passes corelib.run(spec).
"""
import itertools
import os
import sys
import numpy as np
from scipy import linalg, optimize, stats
from sklearn.cluster import KMeans
from sklearn.decomposition import NMF

SEED = 232026

# ---------------------------------------------------------------------------
# World parameters (physical constants & tender specifications filed in target/)
# ---------------------------------------------------------------------------
# Step 1: Basin-wide metered annual DRP load at Tallowmere Main Weir (2021-2025 normal-flow baseline, t P/yr)
TOTAL_DRP_LOAD_TPY = 380.0
SECTORS = ["Kestrel Pastoral", "Cinder Quarry-Mill", "Gorse Horticulture", "Alpine Background"]
TRACERS = ["d15n_permil", "sr_isotope_index", "d18o_po4_permil", "mg_ca_ratio"]

# True geochemical end-member matrix M_true (4 tracers x 4 sources)
M_TRUE = np.array([
    [14.5,  3.2,  5.8,  1.4],   # d15N (permil): Kestrel Pastoral highest
    [ 2.8, 15.6,  4.1,  3.5],   # 87Sr/86Sr scaled index: Cinder Quarry-Mill highest
    [ 4.2,  3.8, 16.4,  2.2],   # d18O_PO4 (permil): Gorse Horticulture highest
    [ 3.0,  2.5,  3.2, 13.8],   # Mg/Ca molar ratio: Alpine Background highest
], dtype=float)
N_GEO_SAMPLES = 10000
GEO_ALPHA = np.array([0.48, 0.30, 0.22, 0.20], dtype=float)
# Physical mixing dilution caps at Tallowmere Main Weir (no pure-source sample ever arrives at the main weir)
GEO_CAPS = np.array([0.46, 0.56, 0.80, 0.72], dtype=float)
SIGMA_LAB = 0.08  # Lab analytical SD (directly measurable from blind duplicate split samples)

# Step 2: 3 upstream recharge sub-basins x 3 receiving lake arms = 9 unmonitored subsurface karst conduits
BASINS = ["Kestrel", "Cinder", "Gorse"]
ARMS = ["North", "East", "South"]
# True mean subsurface conduit flows (ML/day): strongly asymmetric row entropies -> sharp c identification
LAM_TRUE = np.array([
    [72.0, 14.0, 10.0],   # Kestrel -> [North 75.0%, East 14.6%, South 10.4%] (sum 96.0 ML/d)
    [26.0, 32.0, 28.0],   # Cinder  -> [North 30.2%, East 37.2%, South 32.6%] (sum 86.0 ML/d)
    [12.0, 52.0, 18.0],   # Gorse   -> [North 14.6%, East 63.4%, South 22.0%] (sum 82.0 ML/d)
], dtype=float)
T_KARST = 20000  # ~6.85 years of 3-hourly gauging intervals (2019-01-01 to 2025-11-05)
KARST_SHAPE_K = 3.0  # Gamma(k=3, scale=lam/3) -> Var(X_ab) = (1/3) * lam_ab^2 (exact constant CV, c = 2.0)

# Step 3: 3 receiving lake arms, 6,000 synoptic hydrochemistry events each (zero-skew symmetric Laplace shocks)
# Identical 3 variable columns (arm_inflow_load_u, specific_conductance_w, outlet_drp_y), opposite causal DAGs:
#   North Arm: Confounder  W -> U -> Y, W -> Y  (true total causal slope beta_North = 0.62 ug/L per t/yr)
#   East  Arm: Collider    U -> Y -> W, U -> W  (true total causal slope beta_East  = 1.28 ug/L per t/yr)
#   South Arm: Mediator    U -> W -> Y, U -> Y  (direct 0.45 + 0.80*0.95 = 0.76 -> true total beta_South = 1.21)
N_ARM_EVENTS = 6000
ARM_TRUE_BETA = {"North": 0.62, "East": 1.28, "South": 1.21}
ARM_BASELINES = {
    "North": dict(u_mu=42.0, w_mu=210.0, y_mu=38.0),
    "East":  dict(u_mu=39.0, w_mu=225.0, y_mu=44.0),
    "South": dict(u_mu=36.0, w_mu=198.0, y_mu=41.0),
}

# Candidate FY2027/28 capital remediation proposals (filed in Tallowmere Capital Remediation Tender FY27/28 PDF)
# Each proposal targets one upstream sector (Step 1), captures contractual fraction eta_p of its DRP load,
# routed through one subsurface karst conduit (Step 2) into its receiving lake arm (Step 3), at capital cost_aud_m.
PROPOSALS = {
    "Gorse-South Bioreactor": {
        "code": "GSB", "sector_idx": 2, "basin_idx": 2, "arm_idx": 2, "arm": "South",
        "eta": 0.44, "cost_aud_m": 6.40,
    },
    "Gorse-East Wetland": {
        "code": "GEW", "sector_idx": 2, "basin_idx": 2, "arm_idx": 1, "arm": "East",
        "eta": 0.42, "cost_aud_m": 20.80,
    },
    "Cinder-North Diversion": {
        "code": "CND", "sector_idx": 1, "basin_idx": 1, "arm_idx": 0, "arm": "North",
        "eta": 0.45, "cost_aud_m": 3.60,
    },
    "Kestrel-North Interceptor": {
        "code": "KNI", "sector_idx": 0, "basin_idx": 0, "arm_idx": 0, "arm": "North",
        "eta": 0.40, "cost_aud_m": 8.20,
    },
}


# ---------------------------------------------------------------------------
# Data-generating process (world simulation)
# ---------------------------------------------------------------------------
def simulate_world(seed=SEED):
    rng = np.random.default_rng(seed)

    # --- Step 1: Geochemical 4-tracer mixtures on Delta_3 (zero pure pixels) ---
    w_chunks = []
    while sum(len(c) for c in w_chunks) < N_GEO_SAMPLES:
        b = rng.dirichlet(GEO_ALPHA, size=N_GEO_SAMPLES * 2)
        ok = (
            (b[:, 0] <= GEO_CAPS[0])
            & (b[:, 1] <= GEO_CAPS[1])
            & (b[:, 2] <= GEO_CAPS[2])
            & (b[:, 3] <= GEO_CAPS[3])
        )
        w_chunks.append(b[ok])
    W_true = np.vstack(w_chunks)[:N_GEO_SAMPLES]  # (N, 4)
    Y_geo = (M_TRUE @ W_true.T) + rng.normal(0.0, SIGMA_LAB, size=(4, N_GEO_SAMPLES))
    # Blind lab duplicate splits (400 random samples re-analyzed independently to pin analytical precision sigma_lab)
    dup_idx = rng.choice(N_GEO_SAMPLES, size=400, replace=False)
    Y_geo_dup = (M_TRUE @ W_true[dup_idx].T) + rng.normal(0.0, SIGMA_LAB, size=(4, 400))

    # --- Step 2: 3x3 Karst subsurface conduit flows (only R and C margins observed) ---
    X_od = np.zeros((3, 3, T_KARST), dtype=float)
    for a in range(3):
        for b in range(3):
            X_od[a, b] = rng.gamma(shape=KARST_SHAPE_K, scale=LAM_TRUE[a, b] / KARST_SHAPE_K, size=T_KARST)
    R_karst = X_od.sum(axis=1)  # (3, T_KARST) upstream inflow gauges
    C_karst = X_od.sum(axis=0)  # (3, T_KARST) downstream outflow gauges

    # --- Step 3: 3-Arm hydrochemistry events (zero-skew symmetric Laplace shocks) ---
    def sym_lap(n, sd):
        return rng.laplace(0.0, sd / np.sqrt(2.0), size=n)

    arms_data = {}
    # North Arm: Confounder W -> U, W -> Y, U -> Y
    w1 = sym_lap(N_ARM_EVENTS, 1.00)
    u1 = 0.78 * w1 + sym_lap(N_ARM_EVENTS, 0.65)
    y1 = ARM_TRUE_BETA["North"] * u1 + 0.90 * w1 + sym_lap(N_ARM_EVENTS, 0.55)
    arms_data["North"] = (
        ARM_BASELINES["North"]["u_mu"] + 6.0 * u1,
        ARM_BASELINES["North"]["w_mu"] + 18.0 * w1,
        ARM_BASELINES["North"]["y_mu"] + 6.0 * y1,
    )
    # East Arm: Collider U -> Y, U -> W, Y -> W
    u2 = sym_lap(N_ARM_EVENTS, 1.00)
    y2 = ARM_TRUE_BETA["East"] * u2 + sym_lap(N_ARM_EVENTS, 0.80)
    w2 = -0.62 * u2 + 1.10 * y2 + sym_lap(N_ARM_EVENTS, 0.50)
    arms_data["East"] = (
        ARM_BASELINES["East"]["u_mu"] + 6.0 * u2,
        ARM_BASELINES["East"]["w_mu"] + 18.0 * w2,
        ARM_BASELINES["East"]["y_mu"] + 6.0 * y2,
    )
    # South Arm: Mediator U -> W, W -> Y, U -> Y (0.45 + 0.80 * 0.95 = 1.21)
    u3 = sym_lap(N_ARM_EVENTS, 1.00)
    w3 = 0.80 * u3 + sym_lap(N_ARM_EVENTS, 0.62)
    y3 = 0.45 * u3 + 0.95 * w3 + sym_lap(N_ARM_EVENTS, 0.52)
    arms_data["South"] = (
        ARM_BASELINES["South"]["u_mu"] + 6.0 * u3,
        ARM_BASELINES["South"]["w_mu"] + 18.0 * w3,
        ARM_BASELINES["South"]["y_mu"] + 6.0 * y3,
    )

    return {
        "W_true": W_true, "Y_geo": Y_geo, "dup_idx": dup_idx, "Y_geo_dup": Y_geo_dup,
        "X_od": X_od, "R_karst": R_karst, "C_karst": C_karst,
        "arms_data": arms_data,
    }


# ---------------------------------------------------------------------------
# Step 1 Estimators: MVES / SISAL Simplex Unmixing & Rivals
# ---------------------------------------------------------------------------
def _align_and_shares(M_hat, y_mean):
    perm = [int(np.argmax(M_hat[r, :])) for r in range(4)]
    if len(set(perm)) < 4:
        # Fallback greedy matching by normalized column dominance
        used, perm = set(), []
        for r in range(4):
            best = max([j for j in range(4) if j not in used], key=lambda j: M_hat[r, j])
            perm.append(best)
            used.add(best)
    M_ord = M_hat[:, perm]
    w_bar = linalg.lstsq(np.vstack([M_ord, np.ones((1, 4))]), np.append(y_mean.ravel(), 1.0))[0]
    return M_ord, w_bar


def fit_step1_sisal(Y_geo, lam=15000.0, noise_tol=0.010, mode="quad", init_expand=1.35):
    """Minimum-Volume Enclosing Simplex (Bioucas-Dias SISAL) in 3D affine PCA subspace."""
    N = Y_geo.shape[1]
    y_mean = Y_geo.mean(axis=1, keepdims=True)
    U, _, _ = linalg.svd(Y_geo - y_mean, full_matrices=False)
    U3 = U[:, :3]
    Z = U3.T @ (Y_geo - y_mean)  # (3, N)
    Z_a = np.vstack([Z, np.ones((1, N))])

    # Farthest-point deterministic initialization
    idx0 = int(np.argmax(np.linalg.norm(Z, axis=0)))
    pts = [Z[:, idx0]]
    for _ in range(3):
        d = np.min([np.linalg.norm(Z - p[:, None], axis=0) for p in pts], axis=0)
        pts.append(Z[:, int(np.argmax(d))])
    M0 = np.vstack([np.column_stack(pts) * init_expand, np.ones((1, 4))])
    Q0 = linalg.inv(M0)

    def val_and_grad(q_flat):
        Q = np.zeros((4, 4))
        Q[:3, :] = q_flat.reshape(3, 4)
        Q[3, :] = np.array([0.0, 0.0, 0.0, 1.0]) - Q[:3, :].sum(axis=0)
        sign, logdet = np.linalg.slogdet(Q)
        if sign == 0 or not np.isfinite(logdet):
            return 1e12, np.zeros_like(q_flat)
        QinvT = linalg.inv(Q).T
        W_hat = Q @ Z_a
        u = -(W_hat + noise_tol)
        if mode == "quad":
            pos = np.maximum(0.0, u)
            pen = 0.5 * (pos ** 2).mean()
            dpen_dW = -pos / W_hat.size
        elif mode == "huber":
            delta = 0.015
            pos = np.maximum(0.0, u)
            quad_m = pos <= delta
            pen = np.where(quad_m, 0.5 * pos ** 2 / delta, pos - 0.5 * delta).mean()
            dpen_dW = -np.where(quad_m, pos / delta, np.where(pos > 0, 1.0, 0.0)) / W_hat.size
        else:  # softplus
            beta = 150.0
            bu = np.clip(beta * u, -40.0, 40.0)
            sp = np.where(bu > 30.0, u, np.log1p(np.exp(bu)) / beta)
            sig = 1.0 / (1.0 + np.exp(-bu))
            pen = sp.mean()
            dpen_dW = -sig / W_hat.size
        val = -logdet + lam * pen
        G_Q = -QinvT + lam * (dpen_dW @ Z_a.T)
        G_free = G_Q[:3, :] - G_Q[3:4, :]
        return float(val), G_free.ravel()

    res = optimize.minimize(val_and_grad, Q0[:3, :].ravel(), jac=True, method="BFGS",
                            options={"maxiter": 800, "gtol": 1e-7})
    Q = np.zeros((4, 4))
    Q[:3, :] = res.x.reshape(3, 4)
    Q[3, :] = np.array([0.0, 0.0, 0.0, 1.0]) - Q[:3, :].sum(axis=0)
    M_z = linalg.inv(Q)[:3, :]
    M_hat = y_mean + U3 @ M_z
    M_ord, w_bar = _align_and_shares(M_hat, y_mean)
    return M_ord, w_bar, TOTAL_DRP_LOAD_TPY * w_bar


def fit_step1_rivals(Y_geo):
    y_mean = Y_geo.mean(axis=1, keepdims=True)
    U, _, _ = linalg.svd(Y_geo - y_mean, full_matrices=False)
    U3 = U[:, :3]
    Z = U3.T @ (Y_geo - y_mean)

    # Rival 1: VCA / EMMA extreme observed samples (standard geochemical end-member mixing)
    idx0 = int(np.argmax(np.linalg.norm(Z, axis=0)))
    pts = [Z[:, idx0]]
    for _ in range(3):
        d = np.min([np.linalg.norm(Z - p[:, None], axis=0) for p in pts], axis=0)
        pts.append(Z[:, int(np.argmax(d))])
    M_vca = y_mean + U3 @ np.column_stack(pts)
    M_vca, w_vca = _align_and_shares(M_vca, y_mean)

    # Rival 2: EPA PMF / NMF (4 components projected onto affine simplex hyperplane, unique column assignment)
    nmf = NMF(n_components=4, init="nndsvda", random_state=42, max_iter=4000)
    nmf.fit_transform(np.maximum(Y_geo.T, 0.001))
    M_nmf_raw = nmf.components_.T.copy()
    n_plane = U[:, 3]
    d_plane = float(n_plane @ y_mean.ravel())
    M_nmf_sc = M_nmf_raw * (d_plane / (n_plane @ M_nmf_raw))[None, :]
    M_nmf_ord, w_nmf = _align_and_shares(M_nmf_sc, y_mean)

    # Rival 3: Direct dominant standardized tracer share
    Y_std = (Y_geo - Y_geo.min(axis=1, keepdims=True)) / (
        Y_geo.max(axis=1, keepdims=True) - Y_geo.min(axis=1, keepdims=True)
    )
    w_dom = np.array([(np.argmax(Y_std, axis=0) == k).mean() for k in range(4)])

    # Rival 4: K-Means cluster centroids as end-members
    km = KMeans(n_clusters=4, random_state=42, n_init=10).fit(Y_geo.T)
    M_km, w_km = _align_and_shares(km.cluster_centers_.T, y_mean)

    # One-fact shortcut: told "no pure samples exist, extrapolate vertices outside the data cloud", analyst builds
    # synthetic pure end-members from per-tracer extreme 99.5th / 5th quantiles (box-corner extrapolation rather than
    # fitting the 4 oblique simplex facets via MVES/SISAL!)
    q_hi = np.quantile(Y_geo, 0.995, axis=1)
    q_lo = np.quantile(Y_geo, 0.05, axis=1)
    M_box = np.tile(q_lo[:, None], (1, 4))
    for k in range(4):
        M_box[k, k] = q_hi[k]
    M_ofs, w_ofs = _align_and_shares(M_box, y_mean)

    # Over-corrected side: pure zero-background tracer extrapolation (projecting coordinate axes e_k onto the
    # affine mixing hyperplane, pushing vertices all the way out to the non-negative orthant boundary)
    M_axes = np.eye(4) * (d_plane / n_plane)[None, :]
    M_over2, w_over2 = _align_and_shares(M_axes, y_mean)

    return {
        "vca": (M_vca, w_vca, TOTAL_DRP_LOAD_TPY * w_vca),
        "nmf": (M_nmf_ord, w_nmf, TOTAL_DRP_LOAD_TPY * w_nmf),
        "direct": (None, w_dom, TOTAL_DRP_LOAD_TPY * w_dom),
        "kmeans": (M_km, w_km, TOTAL_DRP_LOAD_TPY * w_km),
        "one_fact": (M_ofs, w_ofs, TOTAL_DRP_LOAD_TPY * w_ofs),
        "over_rad": (M_over2, w_over2, TOTAL_DRP_LOAD_TPY * w_over2),
    }


# ---------------------------------------------------------------------------
# Step 2 Estimators: Cao et al. (2000) Power-Law Network Flow Tomography & Rivals
# ---------------------------------------------------------------------------
def _karst_design():
    A = np.zeros((5, 9), dtype=float)
    for a in range(3):
        for b in range(3):
            A[a, a * 3 + b] = 1.0
            if b < 2:
                A[3 + b, a * 3 + b] = 1.0
    return A


def fit_step2_cao(R_karst, C_karst, fixed_c=None):
    """Cao-Davis-Vander Wiel-Yu (JASA 2000) Gaussian Quasi-MLE for power-law network tomography."""
    A_mat = _karst_design()
    Y_obs = np.vstack([R_karst, C_karst[:2]])
    Y_bar = Y_obs.mean(axis=1)
    S_obs = np.cov(Y_obs)
    R_bar, C_bar = R_karst.mean(axis=1), C_karst.mean(axis=1)
    Lam_ipfp = np.outer(R_bar, C_bar) / R_bar.sum()

    def nll_full(lam_log, phi_log, c_val):
        lam = np.exp(np.clip(lam_log, -5.0, 10.0))
        phi = np.exp(np.clip(phi_log, -8.0, 8.0))
        mu = A_mat @ lam
        Sig = A_mat @ np.diag(phi * (lam ** c_val)) @ A_mat.T
        sign, logdet = np.linalg.slogdet(Sig)
        if sign <= 0 or not np.isfinite(logdet):
            return 1e12
        invS = linalg.inv(Sig)
        diff = Y_bar - mu
        return float(0.5 * (logdet + np.trace(invS @ S_obs) + diff @ invS @ diff))

    if fixed_c is None:
        p0 = np.concatenate([np.log(Lam_ipfp.ravel()), [np.log(0.4), 1.6]])
        res = optimize.minimize(lambda p: nll_full(p[:9], p[9], p[10]), p0, method="BFGS",
                                options={"maxiter": 2000, "gtol": 1e-8})
        lam_hat = np.exp(res.x[:9]).reshape(3, 3)
        phi_hat, c_hat = float(np.exp(res.x[9])), float(res.x[10])
    else:
        p0 = np.concatenate([np.log(Lam_ipfp.ravel()), [np.log(0.4)]])
        res = optimize.minimize(lambda p: nll_full(p[:9], p[9], fixed_c), p0, method="BFGS",
                                options={"maxiter": 2000, "gtol": 1e-8})
        lam_hat = np.exp(res.x[:9]).reshape(3, 3)
        phi_hat, c_hat = float(np.exp(res.x[9])), float(fixed_c)
    shares = lam_hat / lam_hat.sum(axis=1, keepdims=True)
    return lam_hat, shares, phi_hat, c_hat, float(res.fun)


def fit_step2_margin_closure(R_karst, C_karst, ipfp_polish=False):
    """Power-law cross-covariance margin closure: Lam(c) proportional to Cov(R_a, C_b)^(1/c)."""
    R_bar, C_bar = R_karst.mean(axis=1), C_karst.mean(axis=1)
    Tot_bar = R_bar.sum()
    Rc, Cc = R_karst - R_bar[:, None], C_karst - C_bar[:, None]
    V_hat = (Rc @ Cc.T) / (R_karst.shape[1] - 1)

    def mloss(c_val):
        P = np.maximum(V_hat, 1e-6) ** (1.0 / c_val)
        L_c = Tot_bar * P / P.sum()
        return float(((L_c.sum(axis=1) - R_bar) ** 2).sum() + ((L_c.sum(axis=0) - C_bar) ** 2).sum())

    res = optimize.minimize_scalar(mloss, bounds=(0.5, 4.0), method="bounded")
    c_hat = float(res.x)
    P = np.maximum(V_hat, 1e-6) ** (1.0 / c_hat)
    L = Tot_bar * P / P.sum()
    if ipfp_polish:
        for _ in range(30):
            L *= (R_bar / L.sum(axis=1))[:, None]
            L *= (C_bar / L.sum(axis=0))[None, :]
    shares = L / L.sum(axis=1, keepdims=True)
    return L, shares, c_hat, float(res.fun), mloss(1.0)


def fit_step2_rivals(R_karst, C_karst):
    T = R_karst.shape[1]
    R_bar, C_bar = R_karst.mean(axis=1), C_karst.mean(axis=1)
    Tot_bar = R_bar.sum()
    Rc, Cc = R_karst - R_bar[:, None], C_karst - C_bar[:, None]
    V_hat = (Rc @ Cc.T) / (T - 1)

    # Rival 1: IPFP / Proportional allocation
    L_ipfp = np.outer(R_bar, C_bar) / Tot_bar
    S_ipfp = L_ipfp / R_bar[:, None]

    # Rival 2: Constrained mass-balance NNLS (C_b ~ R B, B>=0, row sums=1, exact column means!)
    def nnls_obj(bf):
        B = bf.reshape(3, 3)
        return float(((C_karst.T - R_karst.T @ B) ** 2).mean())

    cons = [{"type": "eq", "fun": lambda x, a=a: x.reshape(3, 3)[a].sum() - 1.0} for a in range(3)]
    cons += [{"type": "eq", "fun": lambda x, b=b: (R_bar @ x.reshape(3, 3))[b] - C_bar[b]} for b in range(3)]
    r_nnls = optimize.minimize(nnls_obj, (L_ipfp / R_bar[:, None]).ravel(), bounds=[(0, 1)] * 9,
                               constraints=cons, method="SLSQP", options={"ftol": 1e-12, "maxiter": 500})
    S_nnls = r_nnls.x.reshape(3, 3)
    L_nnls = S_nnls * R_bar[:, None]

    # Rival 3: Unconstrained OLS (C_b ~ 1 + R) normalized to row sums
    X_reg = np.column_stack([np.ones(T), R_karst.T])
    B_ols = np.maximum(np.column_stack([linalg.lstsq(X_reg, C_karst[b])[0][1:] for b in range(3)]), 0.0)
    S_ols = B_ols / B_ols.sum(axis=1, keepdims=True)
    L_ols = S_ols * R_bar[:, None]

    # Rival 4 / One-fact shortcut: Vardi (1996) Poisson c=1 tomography (linear covariance shares!)
    L_vardi, S_vardi, _, _, nll_c1 = fit_step2_cao(R_karst, C_karst, fixed_c=1.0)

    # Cutoff route: fit NNLS only on high-flow storm intervals (top 30% total flow)
    tot_t = R_karst.sum(axis=0)
    hi = tot_t >= np.quantile(tot_t, 0.70)
    R_hi, C_hi = R_karst[:, hi], C_karst[:, hi]
    r_cut = optimize.minimize(
        lambda bf: float(((C_hi.T - R_hi.T @ bf.reshape(3, 3)) ** 2).mean()),
        (L_ipfp / R_bar[:, None]).ravel(), bounds=[(0, 1)] * 9,
        constraints=[{"type": "eq", "fun": lambda x, a=a: x.reshape(3, 3)[a].sum() - 1.0} for a in range(3)],
        method="SLSQP", options={"ftol": 1e-12},
    )
    S_cut = r_cut.x.reshape(3, 3)
    L_cut = S_cut * R_bar[:, None]

    # Over-corrected side: over-smoothing exponent c -> inf (uniform IPFP limit, mirror of c=1/NNLS over-concentration!)
    P_over = np.maximum(V_hat, 1e-6) ** (1.0 / 12.0)
    L_over = Tot_bar * P_over / P_over.sum()
    for _ in range(30):
        L_over *= (R_bar / L_over.sum(axis=1))[:, None]
        L_over *= (C_bar / L_over.sum(axis=0))[None, :]
    S_over = L_over / R_bar[:, None]

    return {
        "ipfp": (L_ipfp, S_ipfp),
        "nnls": (L_nnls, S_nnls),
        "ols": (L_ols, S_ols),
        "vardi": (L_vardi, S_vardi),
        "cutoff": (L_cut, S_cut),
        "over": (L_over, S_over),
        "nll_c1": nll_c1,
    }


# ---------------------------------------------------------------------------
# Step 3 Estimators: 3-Node Zero-Skew DirectLiNGAM & Rivals
# ---------------------------------------------------------------------------
def _ols_resid(y, X):
    X1 = np.column_stack([np.ones(len(y)), X])
    b = linalg.lstsq(X1, y)[0]
    return y - X1 @ b, b


def _dag_ll_score(U, W, Y, dist="laplace"):
    """Exact 6-DAG structural log-likelihood score for non-Gaussian linear SEM."""
    vd = {"U": U, "W": W, "Y": Y}
    scores = {}
    for perm in itertools.permutations(["U", "W", "Y"]):
        a, b, c = vd[perm[0]], vd[perm[1]], vd[perm[2]]
        ra = a - np.mean(a)
        rb, _ = _ols_resid(b, a[:, None])
        rc, _ = _ols_resid(c, np.column_stack([a, b]))
        ll = 0.0
        for z in (ra, rb, rc):
            if dist == "laplace":
                sc = np.mean(np.abs(z - np.median(z)))
                ll += -len(z) * (np.log(2.0 * sc) + 1.0)
            elif dist == "student_t5":
                df = 5.0
                sc = np.sqrt(np.var(z) * (df - 2.0) / df)
                ll += float(stats.t.logpdf(z, df=df, loc=0.0, scale=sc).sum())
            elif dist == "student_t7":
                df = 7.0
                sc = np.sqrt(np.var(z) * (df - 2.0) / df)
                ll += float(stats.t.logpdf(z, df=df, loc=0.0, scale=sc).sum())
            elif dist == "gennorm":
                # Generalized Gaussian with beta=1.2
                b_gg = 1.2
                alpha = (b_gg * np.mean(np.abs(z) ** b_gg)) ** (1.0 / b_gg)
                ll += float(stats.gennorm.logpdf(z, beta=b_gg, loc=0.0, scale=alpha).sum())
        scores["->".join(perm)] = float(ll)
    return scores


def _k22_abs_z(r, x):
    rc = (r - r.mean()) / r.std()
    xc = (x - x.mean()) / x.std()
    z = rc ** 2 * xc ** 2 - 1.0
    return float(abs(z.mean()) / (z.std() / np.sqrt(len(z))))


def fit_step3_lingam(arms_data, method="laplace", robust_slope=False):
    """Identify unique causal DAG per arm and estimate true total causal slope dE[Y|do(U)]/dU."""
    betas = {}
    dags = {}
    gaps = {}
    for arm in ARMS:
        U, W, Y = arms_data[arm]
        if method in ("laplace", "student_t5", "student_t7", "gennorm"):
            sc = _dag_ll_score(U, W, Y, dist=method)
            ranked = sorted(sc.items(), key=lambda kv: -kv[1])
            best_dag = ranked[0][0]
            gap = ranked[0][1] - ranked[1][1]
        elif method == "k22":
            # DirectLiNGAM via 4th-order cross-cumulant residual independence across all 6 DAGs
            vd = {"U": U, "W": W, "Y": Y}
            dep = {}
            for perm in itertools.permutations(["U", "W", "Y"]):
                a, b, c = vd[perm[0]], vd[perm[1]], vd[perm[2]]
                rb, _ = _ols_resid(b, a[:, None])
                rc, _ = _ols_resid(c, np.column_stack([a, b]))
                dep["->".join(perm)] = _k22_abs_z(rb, a) + _k22_abs_z(rc, a) + _k22_abs_z(rc, b)
            ranked = sorted(dep.items(), key=lambda kv: kv[1])
            best_dag = ranked[0][0]
            gap = ranked[1][1] - ranked[0][1]
        else:
            raise ValueError(method)

        dags[arm] = best_dag
        gaps[arm] = gap
        order = best_dag.split("->")
        # Total causal effect of U on Y: adjust for W ONLY if W precedes BOTH U and Y (i.e. W is a confounder!)
        w_is_confounder = order.index("W") < order.index("U") and order.index("W") < order.index("Y")
        if robust_slope:
            # Huber M-estimator on the LiNGAM-identified adjustment set
            X_fit = np.column_stack([np.ones(len(U)), U, W]) if w_is_confounder else np.column_stack([np.ones(len(U)), U])
            res_h = optimize.least_squares(lambda b: X_fit @ b - Y, linalg.lstsq(X_fit, Y)[0], loss="huber", f_scale=4.0)
            betas[arm] = float(res_h.x[1])
        else:
            if w_is_confounder:
                _, b = _ols_resid(Y, np.column_stack([U, W]))
            else:
                _, b = _ols_resid(Y, U[:, None])
            betas[arm] = float(b[1])
    return betas, dags, gaps


def fit_step3_rivals(arms_data):
    b_mult, b_biv, b_onefact, b_huber_mult = {}, {}, {}, {}
    for arm in ARMS:
        U, W, Y = arms_data[arm]
        r_m, bm = _ols_resid(Y, np.column_stack([U, W]))
        _, bb = _ols_resid(Y, U[:, None])
        b_mult[arm] = float(bm[1])
        b_biv[arm] = float(bb[1])
        # Huber multiple regression (always controlling for W)
        Xm = np.column_stack([np.ones(len(U)), U, W])
        rh = optimize.least_squares(lambda b: Xm @ b - Y, bm, loss="huber", f_scale=4.0)
        b_huber_mult[arm] = float(rh.x[1])
        # One-fact shortcut: check ONLY whether Y ~ U + W residual is dependent on W (catches East collider,
        # MISSES South mediator where r_{Y|U,W} IS independent of W!)
        z_yw = _k22_abs_z(r_m, W)
        b_onefact[arm] = float(bb[1]) if z_yw > 3.0 else float(bm[1])
    return {
        "mult_ols": b_mult,      # Careful/rigorous standard route: adjust for W in all arms (favored by R2 & CV!)
        "biv_ols": b_biv,        # Over-corrected / naive route: drop W in all arms (misses North confounder +110%!)
        "huber_mult": b_huber_mult,
        "one_fact": b_onefact,   # Single-equation Y~U+W residual independence check (misses South mediator!)
    }


# ---------------------------------------------------------------------------
# Combine: Multiplicative Abatement Yield Ratio (ug/L DRP reduction per AUD M)
# ---------------------------------------------------------------------------
def compute_yields(loads, conduit_shares, arm_betas):
    out = {}
    for name, p in PROPOSALS.items():
        L_s = float(loads[p["sector_idx"]])
        f_ab = float(conduit_shares[p["basin_idx"], p["arm_idx"]])
        beta_b = float(arm_betas[p["arm"]])
        out[name] = (L_s * p["eta"] * f_ab * beta_b) / p["cost_aud_m"]
    return out


# ---------------------------------------------------------------------------
# Build complete corelib.py spec and run verification
# ---------------------------------------------------------------------------
def build_spec(world=None):
    if world is None:
        world = simulate_world(SEED)

    # ---- Truth ----
    true_loads = TOTAL_DRP_LOAD_TPY * world["W_true"].mean(axis=0)
    true_shares = LAM_TRUE / LAM_TRUE.sum(axis=1, keepdims=True)
    truth_yields = compute_yields(true_loads, true_shares, ARM_TRUE_BETA)

    # ---- Golden estimators ----
    M_gold, w_gold, loads_gold = fit_step1_sisal(world["Y_geo"], lam=15000.0, noise_tol=0.010, mode="quad")
    L_gold, shares_gold, phi_gold, c_gold, nll_gold = fit_step2_cao(world["R_karst"], world["C_karst"], fixed_c=None)
    betas_gold, dags_gold, gaps_gold = fit_step3_lingam(world["arms_data"], method="laplace")
    golden_yields = compute_yields(loads_gold, shares_gold, betas_gold)

    # ---- Rivals ----
    r1 = fit_step1_rivals(world["Y_geo"])
    r2 = fit_step2_rivals(world["R_karst"], world["C_karst"])
    r3 = fit_step3_rivals(world["arms_data"])

    # Hurried (reflex) defaults per step:
    #   S1 hurried: EPA PMF / NMF (standard environmental receptor model)
    #   S2 hurried: Constrained Mass-Balance NNLS (high R^2, exact row+col conservation)
    #   S3 hurried: Multiple OLS controlling for W across all arms (maximizes R^2 & 5-fold CV)
    loads_s1_hur = r1["nmf"][2]
    shares_s2_hur = r2["nnls"][1]
    betas_s3_hur = r3["mult_ols"]

    # ---- 12+ Defensible Variants Battery (crossing valid variants of Step 1, Step 2, Step 3) ----
    # Step 1 valid variants (all MVES / SISAL variants with lab replicate noise tolerance)
    s1_vars = [
        ("sisal_quad_15k", loads_gold),
        ("sisal_quad_8k", fit_step1_sisal(world["Y_geo"], lam=8000.0, noise_tol=0.008, mode="quad")[2]),
        ("sisal_quad_25k", fit_step1_sisal(world["Y_geo"], lam=25000.0, noise_tol=0.012, mode="quad")[2]),
        ("sisal_huber_200", fit_step1_sisal(world["Y_geo"], lam=200.0, noise_tol=0.010, mode="huber")[2]),
        ("sisal_huber_400", fit_step1_sisal(world["Y_geo"], lam=400.0, noise_tol=0.012, mode="huber")[2]),
        ("sisal_sp_250", fit_step1_sisal(world["Y_geo"], lam=250.0, noise_tol=0.012, mode="softplus")[2]),
        ("sisal_sp_400", fit_step1_sisal(world["Y_geo"], lam=400.0, noise_tol=0.015, mode="softplus")[2]),
        ("sisal_half1", fit_step1_sisal(world["Y_geo"][:, :5000], lam=15000.0, noise_tol=0.010, mode="quad")[2]),
        ("sisal_half2", fit_step1_sisal(world["Y_geo"][:, 5000:], lam=15000.0, noise_tol=0.010, mode="quad")[2]),
        ("sisal_init15", fit_step1_sisal(world["Y_geo"], lam=15000.0, noise_tol=0.010, mode="quad", init_expand=1.50)[2]),
        ("sisal_init12", fit_step1_sisal(world["Y_geo"], lam=12000.0, noise_tol=0.009, mode="quad", init_expand=1.20)[2]),
        ("sisal_sub80", fit_step1_sisal(world["Y_geo"][:, :8000], lam=15000.0, noise_tol=0.010, mode="quad")[2]),
    ]
    # Step 2 valid variants (Cao QMLE free c, Cao c=2, Margin Closure, IPFP-polished Margin Closure, sub-periods)
    _, s2_c2, _, _, _ = fit_step2_cao(world["R_karst"], world["C_karst"], fixed_c=2.0)
    _, s2_mc, c_mc, loss_mc, loss_c1 = fit_step2_margin_closure(world["R_karst"], world["C_karst"], ipfp_polish=False)
    _, s2_mcp, _, _, _ = fit_step2_margin_closure(world["R_karst"], world["C_karst"], ipfp_polish=True)
    _, s2_h1, _, _, _ = fit_step2_cao(world["R_karst"][:, :10000], world["C_karst"][:, :10000], fixed_c=None)
    _, s2_h2, _, _, _ = fit_step2_cao(world["R_karst"][:, 10000:], world["C_karst"][:, 10000:], fixed_c=None)
    _, s2_c195, _, _, _ = fit_step2_cao(world["R_karst"], world["C_karst"], fixed_c=1.95)
    _, s2_c205, _, _, _ = fit_step2_cao(world["R_karst"], world["C_karst"], fixed_c=2.05)
    _, s2_sub80, _, _, _ = fit_step2_cao(world["R_karst"][:, :16000], world["C_karst"][:, :16000], fixed_c=None)
    _, s2_sub2, _, _, _ = fit_step2_cao(world["R_karst"][:, 4000:], world["C_karst"][:, 4000:], fixed_c=None)
    _, s2_mc_h1, _, _, _ = fit_step2_margin_closure(world["R_karst"][:, :12000], world["C_karst"][:, :12000], ipfp_polish=True)
    _, s2_mc_h2, _, _, _ = fit_step2_margin_closure(world["R_karst"][:, 8000:], world["C_karst"][:, 8000:], ipfp_polish=True)
    s2_vars = [
        ("cao_free", shares_gold), ("cao_c2", s2_c2), ("margin_clos", s2_mc), ("margin_clos_ipfp", s2_mcp),
        ("cao_half1", s2_h1), ("cao_half2", s2_h2), ("cao_c195", s2_c195), ("cao_c205", s2_c205),
        ("cao_sub80", s2_sub80), ("cao_sub2", s2_sub2), ("mc_h1", s2_mc_h1), ("mc_h2", s2_mc_h2),
    ]
    # Step 3 valid variants (Laplace 6-DAG, Student-t5, Student-t7, GenNorm, k22 DirectLiNGAM, Huber slope, split halves)
    b3_t5, _, _ = fit_step3_lingam(world["arms_data"], method="student_t5")
    b3_t7, _, _ = fit_step3_lingam(world["arms_data"], method="student_t7")
    b3_gn, _, _ = fit_step3_lingam(world["arms_data"], method="gennorm")
    b3_k22, _, _ = fit_step3_lingam(world["arms_data"], method="k22")
    b3_hub, _, _ = fit_step3_lingam(world["arms_data"], method="laplace", robust_slope=True)
    b3_t5h, _, _ = fit_step3_lingam(world["arms_data"], method="student_t5", robust_slope=True)
    arms_h1 = {a: tuple(v[:3500] for v in world["arms_data"][a]) for a in ARMS}
    arms_h2 = {a: tuple(v[2500:] for v in world["arms_data"][a]) for a in ARMS}
    arms_s1 = {a: tuple(v[:4800] for v in world["arms_data"][a]) for a in ARMS}
    arms_s2 = {a: tuple(v[1200:] for v in world["arms_data"][a]) for a in ARMS}
    b3_h1, _, _ = fit_step3_lingam(arms_h1, method="laplace")
    b3_h2, _, _ = fit_step3_lingam(arms_h2, method="laplace")
    b3_s1, _, _ = fit_step3_lingam(arms_s1, method="k22")
    b3_s2, _, _ = fit_step3_lingam(arms_s2, method="gennorm")
    b3_s1h, _, _ = fit_step3_lingam(arms_s1, method="laplace", robust_slope=True)
    s3_vars = [
        ("lingam_laplace", betas_gold), ("lingam_t5", b3_t5), ("lingam_t7", b3_t7), ("lingam_gennorm", b3_gn),
        ("lingam_k22", b3_k22), ("lingam_huber", b3_hub), ("lingam_t5_huber", b3_t5h), ("lingam_h1", b3_h1),
        ("lingam_h2", b3_h2), ("lingam_s1", b3_s1), ("lingam_s2", b3_s2), ("lingam_s1_huber", b3_s1h),
    ]

    # Combined 16-variant battery across members (12 coupled + 4 cross-combinations)
    fam_yields = {m: [] for m in PROPOSALS}
    for i in range(12):
        y_i = compute_yields(s1_vars[i][1], s2_vars[i][1], s3_vars[i][1])
        for m in PROPOSALS:
            fam_yields[m].append(y_i[m])
    for i, j, k in [(1, 2, 4), (3, 0, 5), (5, 3, 1), (0, 1, 6)]:
        y_i = compute_yields(s1_vars[i][1], s2_vars[j][1], s3_vars[k][1])
        for m in PROPOSALS:
            fam_yields[m].append(y_i[m])

    # ---- Lattice: every subset of {S1, S2, S3} hurried ----
    lattice = {}
    for mask in range(1, 8):
        keys = []
        L_cur = loads_s1_hur if (mask & 1) else loads_gold
        S_cur = shares_s2_hur if (mask & 2) else shares_gold
        B_cur = betas_s3_hur if (mask & 4) else betas_gold
        if mask & 1: keys.append("S1")
        if mask & 2: keys.append("S2")
        if mask & 4: keys.append("S3")
        lattice["+".join(keys)] = compute_yields(L_cur, S_cur, B_cur)

    # ---- Routes: direct, rigorous, run_routes (generous, hedge, cutoff) ----
    # Direct route: Dominant-tracer share + IPFP proportional flows + Bivariate OLS (raw direct reading)
    direct_yields = compute_yields(r1["direct"][2], r2["ipfp"][1], r3["biv_ols"])
    # Rigorous standard route: EPA PMF/NMF + Constrained Mass-Balance NNLS + Huber Multiple OLS (all covariates)
    rigorous_yields = compute_yields(r1["nmf"][2], r2["nnls"][1], r3["huber_mult"])
    # Run routes:
    #   generous: VCA/EMMA extreme-sample end-members + Vardi c=1 Poisson tomography + Multiple OLS
    generous_yields = compute_yields(r1["vca"][2], r2["vardi"][1], r3["mult_ols"])
    #   hedge:    NMF/PMF + IPFP proportional + Bivariate OLS (conservative/baseline face-value central estimate)
    hedge_yields = compute_yields(r1["nmf"][2], r2["ipfp"][1], r3["biv_ols"])
    #   cutoff:   VCA extreme-sample cutoff + High-flow top-30% storm NNLS cutoff + CV-selected Multiple OLS
    cutoff_yields = compute_yields(r1["vca"][2], r2["cutoff"][1], r3["mult_ols"])
    # Additional run_route settings (sweeping cutoff/hedge settings!)
    cutoff_km_yields = compute_yields(r1["kmeans"][2], r2["ols"][1], r3["mult_ols"])
    hedge_vca_yields = compute_yields(r1["vca"][2], r2["ipfp"][1], r3["mult_ols"])

    # ---- Over-corrected sides (sides.over) ----
    over_s1 = compute_yields(r1["over_rad"][2], shares_gold, betas_gold)
    over_s2 = compute_yields(loads_gold, r2["over"][1], betas_gold)
    over_s3 = compute_yields(loads_gold, shares_gold, r3["biv_ols"])

    # ---- One-fact shortcuts ----
    ofs_s1_m = compute_yields(r1["one_fact"][2], shares_gold, betas_gold)
    ofs_s2_m = compute_yields(loads_gold, r2["vardi"][1], betas_gold)
    ofs_s3_m = compute_yields(loads_gold, shares_gold, r3["one_fact"])

    # ---- Falsification check (closed conservation / structural diagnostic on observed records, zero target observation) ----
    # Compare Step 2's margin-closure RMSE across golden Cao QMLE vs rivals (Vardi c=1, unconstrained OLS)
    # Wait: compute RMSE of reconstructed 5x5 covariance matrix S_hat vs empirical S_obs (purely on observed R & C!)
    A_mat = _karst_design()
    Y_obs = np.vstack([world["R_karst"], world["C_karst"][:2]])
    S_obs = np.cov(Y_obs)
    def cov_rel_err(lam_mat, phi, c_val):
        Sig = A_mat @ np.diag(phi * (lam_mat.ravel() ** c_val)) @ A_mat.T
        return float(np.linalg.norm(Sig - S_obs, "fro") / np.linalg.norm(S_obs, "fro"))
    fal_gold = cov_rel_err(L_gold, phi_gold, c_gold)
    _, _, phi_v, _, _ = fit_step2_cao(world["R_karst"], world["C_karst"], fixed_c=1.0)
    fal_vardi = cov_rel_err(r2["vardi"][0], phi_v, 1.0)
    # IPFP & NNLS with best-fit phi at c=2:
    def best_phi_err(lam_mat, c_val=2.0):
        M0 = A_mat @ np.diag(lam_mat.ravel() ** c_val) @ A_mat.T
        phi_opt = float(np.sum(M0 * S_obs) / np.sum(M0 * M0))
        return float(np.linalg.norm(phi_opt * M0 - S_obs, "fro") / np.linalg.norm(S_obs, "fro"))
    fal_ipfp = best_phi_err(r2["ipfp"][0], 2.0)
    fal_nnls = best_phi_err(r2["nnls"][0], 2.0)

    # ---- Graded figures (strictly block-diagonal by step: 3 figures per step, zero cross-step Combine figures!) ----
    def step_fig_dict(fid, step_id, g_val, fam_list, lat_vals, r_rig, r_gen, r_hdg, r_cut, band_pct=0.05):
        lo_f, hi_f = min(fam_list + [g_val]), max(fam_list + [g_val])
        half = max(band_pct * abs(g_val), (hi_f - lo_f) * 0.75 + 0.01 * abs(g_val))
        lo = min(lo_f - 0.15 * (hi_f - lo_f), g_val - half)
        hi = max(hi_f + 0.15 * (hi_f - lo_f), g_val + half)
        return {
            "id": fid, "step": step_id, "golden": float(g_val),
            "family": [float(v) for v in fam_list],
            "band": [float(lo), float(hi)],
            "lattice": {k: float(v) for k, v in lat_vals.items()},
            "routes": {
                "rigorous": float(r_rig), "generous": float(r_gen),
                "hedge": float(r_hdg), "cutoff": float(r_cut),
            },
        }

    # Build step-pure lattice maps
    def s1_lat(idx):
        return {k: (loads_s1_hur[idx] if "S1" in k else loads_gold[idx]) for k in lattice}

    def s2_lat(a, b):
        return {k: (100.0 * shares_s2_hur[a, b] if "S2" in k else 100.0 * shares_gold[a, b]) for k in lattice}

    def s3_lat(arm):
        return {k: (betas_s3_hur[arm] if "S3" in k else betas_gold[arm]) for k in lattice}

    figures = [
        # Step 1 (25 pts): 3 managed sector loads (t P/yr)
        step_fig_dict("L_kestrel", "R1", loads_gold[0], [v[1][0] for v in s1_vars], s1_lat(0),
                      r1["nmf"][2][0], r1["vca"][2][0], r1["nmf"][2][0], r1["vca"][2][0], band_pct=0.05),
        step_fig_dict("L_cinder", "R1", loads_gold[1], [v[1][1] for v in s1_vars], s1_lat(1),
                      r1["nmf"][2][1], r1["vca"][2][1], r1["nmf"][2][1], r1["vca"][2][1], band_pct=0.05),
        step_fig_dict("L_gorse", "R1", loads_gold[2], [v[1][2] for v in s1_vars], s1_lat(2),
                      r1["nmf"][2][2], r1["vca"][2][2], r1["nmf"][2][2], r1["vca"][2][2], band_pct=0.05),
        # Step 2 (25 pts): 4 candidate conduit delivery shares (%)
        step_fig_dict("f_gorse_south", "R2", 100.0 * shares_gold[2, 2], [100.0 * v[1][2, 2] for v in s2_vars], s2_lat(2, 2),
                      100.0 * r2["nnls"][1][2, 2], 100.0 * r2["vardi"][1][2, 2], 100.0 * r2["ipfp"][1][2, 2], 100.0 * r2["cutoff"][1][2, 2], band_pct=0.05),
        step_fig_dict("f_gorse_east", "R2", 100.0 * shares_gold[2, 1], [100.0 * v[1][2, 1] for v in s2_vars], s2_lat(2, 1),
                      100.0 * r2["nnls"][1][2, 1], 100.0 * r2["vardi"][1][2, 1], 100.0 * r2["ipfp"][1][2, 1], 100.0 * r2["cutoff"][1][2, 1], band_pct=0.05),
        step_fig_dict("f_cinder_north", "R2", 100.0 * shares_gold[1, 0], [100.0 * v[1][1, 0] for v in s2_vars], s2_lat(1, 0),
                      100.0 * r2["nnls"][1][1, 0], 100.0 * r2["vardi"][1][1, 0], 100.0 * r2["ipfp"][1][1, 0], 100.0 * r2["cutoff"][1][1, 0], band_pct=0.05),
        step_fig_dict("f_kestrel_north", "R2", 100.0 * shares_gold[0, 0], [100.0 * v[1][0, 0] for v in s2_vars], s2_lat(0, 0),
                      100.0 * r2["nnls"][1][0, 0], 100.0 * r2["vardi"][1][0, 0], 100.0 * r2["ipfp"][1][0, 0], 100.0 * r2["cutoff"][1][0, 0], band_pct=0.05),
        # Step 3 (25 pts): 3 lake-arm causal DRP concentration response slopes (ug/L per t/yr)
        step_fig_dict("beta_north", "R3", betas_gold["North"], [v[1]["North"] for v in s3_vars], s3_lat("North"),
                      r3["huber_mult"]["North"], r3["mult_ols"]["North"], r3["biv_ols"]["North"], r3["mult_ols"]["North"], band_pct=0.05),
        step_fig_dict("beta_east", "R3", betas_gold["East"], [v[1]["East"] for v in s3_vars], s3_lat("East"),
                      r3["huber_mult"]["East"], r3["mult_ols"]["East"], r3["biv_ols"]["East"], r3["mult_ols"]["East"], band_pct=0.05),
        step_fig_dict("beta_south", "R3", betas_gold["South"], [v[1]["South"] for v in s3_vars], s3_lat("South"),
                      r3["huber_mult"]["South"], r3["mult_ols"]["South"], r3["biv_ols"]["South"], r3["mult_ols"]["South"], band_pct=0.05),
    ]

    members = {}
    for m in PROPOSALS:
        members[m] = {
            "truth": float(truth_yields[m]),
            "golden": float(golden_yields[m]),
            "family": [float(v) for v in fam_yields[m]],
            "routes": {
                "direct": float(direct_yields[m]),
                "rigorous": float(rigorous_yields[m]),
            },
        }

    spec = {
        "task": "task23",
        "rubric": "v6",
        "v4_hardened": True,
        "call": "top_k",
        "k": 1,
        "profile": "each",
        "members": members,
        "steps": {
            "R1": {"title": "Upstream sector phosphorus loads via minimum-volume simplex unmixing", "stumps": ["S1"], "share": 25.0},
            "R2": {"title": "Subsurface karst conduit delivery fractions via power-law network tomography", "stumps": ["S2"], "share": 25.0},
            "R3": {"title": "Lake-arm causal DRP concentration sensitivities via non-Gaussian DAG discovery", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "Kestrel-North Interceptor",
                "said_out_loud": "No pure-source geochemical sample exists at the mixing weir because asymmetric dilution caps keep every source below 100%, so exterior end-members must be recovered from the minimum-volume enclosing simplex facets rather than NMF/PMF or extreme samples.",
                "steps_left": 4,
                "precedents": ["L08", "N30"],
                "sides": {"over": {m: float(v) for m, v in over_s1.items()}},
                "one_fact_shortcut": {
                    "members": {m: float(v) for m, v in ofs_s1_m.items()},
                    "figures": {
                        "L_kestrel": float(r1["one_fact"][2][0]),
                        "L_cinder": float(r1["one_fact"][2][1]),
                        "L_gorse": float(r1["one_fact"][2][2]),
                    },
                },
            },
            "S2": {
                "axis": "unit",
                "opens": "Gorse-East Wetland",
                "said_out_loud": "Unobserved karst conduit flows obey super-linear constant-CV variance scaling, so margin regression recovers squared variance shares rather than mean flow shares and the conduit matrix must be inverted jointly with the scaling exponent c.",
                "steps_left": 4,
                "precedents": ["L28", "N01"],
                "sides": {"over": {m: float(v) for m, v in over_s2.items()}},
                "one_fact_shortcut": {
                    "members": {m: float(v) for m, v in ofs_s2_m.items()},
                    "figures": {
                        "f_gorse_south": float(100.0 * r2["vardi"][1][2, 2]),
                        "f_gorse_east": float(100.0 * r2["vardi"][1][2, 1]),
                        "f_cinder_north": float(100.0 * r2["vardi"][1][1, 0]),
                        "f_kestrel_north": float(100.0 * r2["vardi"][1][0, 0]),
                    },
                },
            },
            "S3": {
                "axis": "against",
                "opens": "Gorse-South Bioreactor",
                "said_out_loud": "Although specific conductance boosts R^2 and cross-validation in every lake arm, it has a different causal role in each arm (confounder, collider, or mediator), so full 3-node non-Gaussian causal-order discovery is required before choosing each arm's adjustment set.",
                "steps_left": 4,
                "precedents": ["L01", "L29"],
                "sides": {"over": {m: float(v) for m, v in over_s3.items()}},
                "one_fact_shortcut": {
                    "members": {m: float(v) for m, v in ofs_s3_m.items()},
                    "figures": {
                        "beta_north": float(r3["one_fact"]["North"]),
                        "beta_east": float(r3["one_fact"]["East"]),
                        "beta_south": float(r3["one_fact"]["South"]),
                    },
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Relative Frobenius reconstruction error of the observed 5x5 inflow-outflow gauge covariance matrix S_obs under each network tomography routing model (zero conduit flows observed)",
            "observes_target": False,
            "truth": 0.0,
            "golden": fal_gold,
            "rivals": {
                "vardi_poisson_c1": fal_vardi,
                "ipfp_proportional": fal_ipfp,
                "constrained_nnls": fal_nnls,
            },
        },
        "run_routes": {
            "generous": {m: float(v) for m, v in generous_yields.items()},
            "calibrated": {"none": "No shipped file observes pure-source end-members, individual karst conduit flows, or interventional lake-arm experiments; only mixed stream tracers, aggregate inflow-outflow margins, and observational hydrochemistry events ship."},
            "hedge": {m: float(v) for m, v in hedge_yields.items()},
            "cutoff": {m: float(v) for m, v in cutoff_yields.items()},
            "cutoff:kmeans_ols": {m: float(v) for m, v in cutoff_km_yields.items()},
            "hedge:vca_ipfp": {m: float(v) for m, v in hedge_vca_yields.items()},
        },
        "figures": figures,
    }
    diagnostics = {
        "true_loads": true_loads, "golden_loads": loads_gold, "M_gold": M_gold, "w_gold": w_gold,
        "true_shares": true_shares, "golden_shares": shares_gold, "L_gold": L_gold,
        "phi_gold": phi_gold, "c_gold": c_gold, "nll_gold": nll_gold, "nll_c1": r2["nll_c1"],
        "c_mc": c_mc, "loss_mc": loss_mc, "loss_c1": loss_c1,
        "betas_gold": betas_gold, "dags_gold": dags_gold, "gaps_gold": gaps_gold,
        "r1": r1, "r2": r2, "r3": r3,
        "s1_vars": s1_vars, "s2_vars": s2_vars, "s3_vars": s3_vars,
        "golden_yields": golden_yields, "truth_yields": truth_yields,
    }
    return spec, diagnostics


if __name__ == "__main__":
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
    import corelib

    spec, diag = build_spec()
    print("=== GOLDEN DIAGNOSTICS ===")
    print("Step 1 Loads (t P/yr): true =", np.round(diag["true_loads"], 2), "| golden =", np.round(diag["golden_loads"], 2))
    print("Step 2 Cao QMLE: c =", round(diag["c_gold"], 4), "phi =", round(diag["phi_gold"], 4),
          "LR chi2 vs c=1 =", round(2 * T_KARST * (diag["nll_c1"] - diag["nll_gold"]), 1))
    print("Step 3 LiNGAM DAGs:", diag["dags_gold"], "| LL gaps:", {k: round(v, 1) for k, v in diag["gaps_gold"].items()})
    print("Step 3 Betas:", {k: round(v, 4) for k, v in diag["betas_gold"].items()})
    print("Combine Yields (ug/L per AUD M):", {k: round(v, 4) for k, v in diag["golden_yields"].items()})
    print()
    sys.exit(corelib.run(spec))
