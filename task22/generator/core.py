#!/usr/bin/env python3
"""task22 Architecture 17 core proof: Baltijos Tinklo Operavimas AB (Lithuania, EUR)
FY2028 System-Wide Grid Reliability Adequacy Certification (BTO-REL-2028-09).

Combination structure: single_figure_and_uncertainty_bound (act_if_interval_clears_line)
Three independent all-hard virgin econometric/statistical steps (25 / 25 / 25 + 15 REC + 10 IF = 100.0):
  Step 1 (S1, predetermined_regressor_feedback_strict_exogeneity_bias, axis=when, BRAND-NEW Arch 17):
    Short-panel (T=5 closed years 2021-2025, N=2,400 overhead 10 kV distribution feeders: 1,200 Baltic
    Coastal + 1,200 Inland Forest = 12,000 feeder-years) predetermined regressor feedback panel where
    annual Q4-committed feeder backup-transfer loading X_it is finalized before year t (strictly
    predetermined: E[X_it * eps_it] = 0) with realistic operational inertia (phi_x ~ 0.40-0.42) and
    post-outage derating feedback (psi1, psi2 < 0 so E[X_{i,t+1} * eps_it] < 0 and
    E[X_{i,t+2} * eps_it] < 0; strict exogeneity fails!). Within-FE (PanelOLS TWFE) passes routine
    diagnostics (R^2 ~ 0.74-0.78, t > 65) yet biases beta_c UPWARD by +40% to +48% -> MANDATE_EXPANSION.
    Pooled OLS, RE GLS, FD-OLS, TWFE+X_{t-1}, TWFE+X_{t+1}, TWFE+Y_{t-1}, and Dynamic-Y AB-GMM treating
    X as strictly exogenous (Hansen J p < 1e-30) ALL bias UPWARD -> MANDATE_EXPANSION; Zero/Direct
    (F_dist = 1.0) flips to RELEASE_STANDBY. Recovered tightly by 14 consistent sequential-exogeneity
    estimators (AB 2-step & 1-step FD-GMM, Arellano-Bover 2-step & 1-step FOD-GMM, FOD-2SLS X_t &
    strictly lagged X_{<=t-1}, FD-2SLS X_{t-1} & conservative X_{<=t-2}, Blundell-Bond 2-step Sys-GMM,
    Collapsed FD/FOD-GMM, Dynamic-Y Predetermined-X AB-GMM, Huber & Trimmed FOD-2SLS).
  Step 2 (S2, interactive_fixed_effects_factor_bias, axis=against, KEPT VERBATIM from Arch 16, 3-for-3 L150):
    Monthly primary-substation panel (N=160: 80 Industrial-Ring + 80 Regional-Hub across 8 counties,
    T=48 months rolled from 30,720 calendar-aligned weekly records) with rank-3 county-demeaned
    unobserved interactive factors (Factor 1 dominant orthogonal to DER; Factors 2 and 3 both
    correlated with regional DER swings) -> 2028 local substation-specific interconnection multiplier
    m_DER. Additive TWFE, TWFE+County x Month FE, Pesaran CCEP, Rank-1, Rank-2, 1-PC X-purge, and
    1-shot 3-PC all overstate m_DER and flip to MANDATE_EXPANSION. Recovered by 16 consistent rank>=3
    Bai IFE / debiased nuclear-norm / 2-stage FWL estimators.
  Step 3 (S3, twfe_variance_weighting_random_slopes, axis=unit, BRAND-NEW Arch 17):
    Balanced monthly 110 kV transmission corridor panel (N=320 corridors: 160 Coastal Trunk + 160
    Inland Loop across 96 parent buses, T=48 months 2022-01..2025-12 = 15,360 corridor-months) with
    smoothly heterogeneous corridor thermal sensitivities beta_i correlated positively with smooth
    unimodal lognormal within-corridor load volatility sd_L_i (while mean_L_i, corridor_length_km,
    county, and 2028 load additions Delta P_i are strictly uncorrelated with beta_i, |r| < 0.05, and
    Cov(alpha_i, mean_L_i) < 0). Textbook PanelOLS TWFE (R^2 ~ 0.83-0.88, t > 150) weights corridors by
    Var(L_tilde_i) (Gibbons-Suarez Serrato-Urbancic 2018), biasing T_2028 UPWARD by +55% to +68% ->
    MANDATE_EXPANSION. Random-Intercept RE GLS, WLS (1/Var_i resid), TWFE+L^2, TWFE+L*mean(L_i), and
    TWFE+L*length_km ALL bias UPWARD -> MANDATE_EXPANSION; Pooled OLS biases DOWNWARD -> RELEASE_STANDBY.
    Recovered tightly by 14 consistent heterogeneous-slope estimators (exact joint IWFE, CS-demeaned MG
    class-mean & weighted, Swamy Random Coefficients GLS, Analytical MixedLM REML, Empirical Bayes BLUP,
    FD-MG, Inverse-Load-Variance-Weighted FE weighted & equal, Small-Ridge Corridor FE, Huber/Trimmed
    IWFE, and 2023-25 / 2022-24 sub-period IWFE).

Single system-wide adequacy metric + honest 95% confidence interval:
  E_2028 = T_2028 * m_DER * F_dist  (MWh/yr),  [LCB_95, UCB_95] vs deadband [1,450.0, 2,250.0] MWh/yr.
"""
import os
import sys
import numpy as np
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

# ------------------------- FROZEN STRUCTURAL CONSTANTS -------------------------
SEED_DEFAULT = 22171
DEADBAND_LINES = [1450.0, 2250.0]  # MWh/yr: <1450 RELEASE_STANDBY, [1450,2250) HOLD_BASELINE, >=2250 MANDATE_EXPANSION
Z_95 = 1.959963984540054

# Step 1 constants (2,400 10 kV feeders x 5 closed years 2021-2025, predetermined feedback)
S1_N_CLASS = 1200         # 1,200 Baltic Coastal + 1,200 Inland Forest = 2,400 feeders (12,000 feeder-years)
S1_T_YEARS = 5            # 2021, 2022, 2023, 2024, 2025
S1_DIST_REF_MWH = 6000.0  # Filed statutory baseline distribution outage reference (MWh/yr)
S1_CFG = {
    "coast": {
        "beta": 1.41, "gw": 4.45, "phi_x": 0.42, "psi1": -0.32, "psi2": -0.22,
        "sig_e": 3.12, "sig_eta": 0.68, "mu_x": 10.40, "sig_mu": 0.50,
        "mu_a": 54.0, "a_corr": 14.50, "sig_a": 2.90, "dX": 7.05,
    },
    "forest": {
        "beta": 1.28, "gw": 3.95, "phi_x": 0.40, "psi1": -0.30, "psi2": -0.21,
        "sig_e": 2.78, "sig_eta": 0.64, "mu_x": 9.50, "sig_mu": 0.46,
        "mu_a": 49.0, "a_corr": 13.00, "sig_a": 2.60, "dX": 6.00,
    },
}

# Step 2 constants (110/10 kV primary substations, 2022-2025 monthly panel, KEPT VERBATIM from Arch 16)
S2_N_SUB = 160            # 80 Industrial-Ring + 80 Regional-Hub across 8 counties (10 + 10 per county)
S2_N_COUNTIES = 8
S2_T_MONTHS = 48          # Jan 2022 .. Dec 2025
S2_BETA_RING = 0.36
S2_BETA_HUB = 0.26
S2_DELTA_Z = 2.80         # Observed weather/load severity control
S2_SIG_F1 = 2.60          # Dominant orthogonal regional factor
S2_SIG_F2 = 1.95          # Secondary interactive factor correlated with shared DER export swings
S2_SIG_F3 = 1.65          # Tertiary interactive factor correlated with shared DER export swings
S2_THETA2 = 0.72          # Shared DER exposure to lam2 * f2
S2_THETA3 = 0.68          # Shared DER exposure to lam3 * f3
S2_SIG_XI = 0.65          # Local substation-specific DER interconnection variation
S2_SIG_EPS = 0.85         # Monthly outage residual noise
S2_DX_RING = 2.00         # Filed 2028 local substation-specific Industrial-Ring DER interconnection shift
S2_DX_HUB = 1.80          # Filed 2028 local substation-specific Regional-Hub DER interconnection shift
S2_Y0_RING = 2.00         # Filed pre-DER baseline severity index
S2_Y0_HUB = 2.00
S2_W_RING = 0.55          # Filed load share of Industrial-Ring substations
S2_W_HUB = 0.45           # Filed load share of Regional-Hub substations

# Step 3 constants (320 110 kV transmission corridors x 48 months 2022-01..2025-12 = 15,360 rows)
S3_N_CLASS = 160          # 160 Coastal Trunk (COAST_TRUNK) + 160 Inland Loop (INLAND_LOOP) = 320 corridors
S3_T_MONTHS = 48          # Jan 2022 .. Dec 2025
S3_N_COUNTIES = 8
S3_CFG = {
    "trunk": {
        "b0": 0.88, "a_b": 0.72, "sig_nu": 0.12, "sd0": 5.20, "a_sd": 0.58,
        "gamma_w": 3.85, "sig_e": 1.38, "mu_L": 112.0, "sd_mean_L": 17.5,
        "sd_fL": 0.85, "a0": 182.0, "c_alpha": 0.94, "sig_a": 3.80,
        "mu_dP": 1.15, "sd_dP": 0.20,
    },
    "loop": {
        "b0": 0.74, "a_b": 0.62, "sig_nu": 0.105, "sd0": 4.70, "a_sd": 0.57,
        "gamma_w": 3.35, "sig_e": 1.20, "mu_L": 100.0, "sd_mean_L": 16.5,
        "sd_fL": 0.80, "a0": 152.0, "c_alpha": 0.79, "sig_a": 3.40,
        "mu_dP": 1.02, "sd_dP": 0.18,
    },
}


# ----------------------------- ARRAY HELPERS -----------------------------------
def _year_dm(M):
    return M - M.mean(axis=0, keepdims=True)


def _tw_dm(M):
    return M - M.mean(axis=1, keepdims=True) - M.mean(axis=0, keepdims=True) + M.mean()


def _cty_month_dm(M, county):
    R = M.copy()
    for _ in range(3):
        for g in np.unique(county):
            idx = county == g
            R[idx] -= R[idx].mean(axis=0, keepdims=True)
        R -= R.mean(axis=1, keepdims=True)
    return R


def _decorr(v, ref, limit=0.032):
    """Trim only excess finite-sample correlation when |r| > limit, preserving realistic non-zero noise."""
    r = float(np.corrcoef(v, ref)[0, 1])
    if abs(r) <= limit:
        return v
    rc = ref - ref.mean()
    vc = v - v.mean()
    target = np.sign(r) * (0.65 * limit)
    v_orth = vc - (np.dot(vc, rc) / np.dot(rc, rc)) * rc
    sd_o = float(np.std(v_orth))
    sd_r = float(np.std(rc))
    return v.mean() + v_orth + (target / np.sqrt(1.0 - target ** 2)) * (sd_o / max(sd_r, 1e-9)) * rc


# ============================= WORLD SIMULATION ================================
def simulate_world(seed=SEED_DEFAULT):
    # Step 1 world: 1,200 Baltic Coastal + 1,200 Inland Forest 10 kV feeders x 5 closed years (2021..2025)
    r1 = np.random.default_rng(seed + 171)
    s1 = {}
    s1_true = {}
    lam_s1 = np.array([0.0, 0.45, -0.30, 0.25, 0.55])
    del_s1 = np.array([0.0, 0.14, -0.09, 0.16, 0.11])
    for cls, p in S1_CFG.items():
        mu_i = r1.normal(p["mu_x"] * (1.0 - p["phi_x"]), p["sig_mu"] * (1.0 - p["phi_x"]), S1_N_CLASS)
        x_stat_i = mu_i / (1.0 - p["phi_x"])
        alpha_i = p["mu_a"] + p["a_corr"] * (x_stat_i - p["mu_x"]) + r1.normal(0.0, p["sig_a"], S1_N_CLASS)
        # 12-year stationary burn-in starting at exact conditional mean so Blundell-Bond levels moments hold cleanly
        X_prev = x_stat_i.copy()
        e_m2 = r1.normal(0.0, p["sig_e"], S1_N_CLASS)
        e_m1 = r1.normal(0.0, p["sig_e"], S1_N_CLASS)
        for _ in range(12):
            X_cur = (
                mu_i + p["phi_x"] * X_prev
                + p["psi1"] * e_m1 + p["psi2"] * e_m2
                + r1.normal(0.0, p["sig_eta"], S1_N_CLASS)
            )
            e_cur = r1.normal(0.0, p["sig_e"], S1_N_CLASS)
            X_prev, e_m2, e_m1 = X_cur, e_m1, e_cur
        X = np.zeros((S1_N_CLASS, S1_T_YEARS))
        Y = np.zeros((S1_N_CLASS, S1_T_YEARS))
        W = r1.normal(0.0, 1.0, (S1_N_CLASS, S1_T_YEARS))
        for t in range(S1_T_YEARS):
            X[:, t] = (
                mu_i + del_s1[t] + p["phi_x"] * X_prev
                + p["psi1"] * e_m1 + p["psi2"] * e_m2
                + r1.normal(0.0, p["sig_eta"], S1_N_CLASS)
            )
            e_cur = r1.normal(0.0, p["sig_e"], S1_N_CLASS)
            Y[:, t] = alpha_i + lam_s1[t] + p["beta"] * X[:, t] + p["gw"] * W[:, t] + e_cur
            X_prev, e_m2, e_m1 = X[:, t], e_m1, e_cur
        Y = np.round(Y, 3)
        X = np.round(X, 4)
        W = np.round(W, 4)
        s1[cls] = {"Y": Y, "X": X, "W": W}
        s1_true[cls] = float(S1_N_CLASS * p["beta"] * p["dX"])
    s1_true["F_dist"] = 1.0 + (s1_true["coast"] + s1_true["forest"]) / S1_DIST_REF_MWH

    # Step 2 world: 160 substations x 48 months, rank-3 county-x-class demeaned interactive factors (VERBATIM Arch 16)
    r2 = np.random.default_rng(seed + 202)
    county2 = np.repeat(np.arange(S2_N_COUNTIES), S2_N_SUB // S2_N_COUNTIES)
    is_hub = np.tile(np.repeat([0, 1], (S2_N_SUB // S2_N_COUNTIES) // 2), S2_N_COUNTIES)
    alpha2 = r2.normal(34.0, 1.4, S2_N_SUB)
    gamma2 = r2.normal(0.0, 0.75, S2_T_MONTHS)
    F = r2.normal(0.0, 1.0, (3, S2_T_MONTHS))
    F -= F.mean(axis=1, keepdims=True)
    for k in range(3):
        for j in range(k):
            F[k] -= (F[k] @ F[j]) / (F[j] @ F[j]) * F[j]
        F[k] /= max(np.std(F[k]), 1e-6)
    f1, f2, f3 = F[0] * S2_SIG_F1, F[1] * S2_SIG_F2, F[2] * S2_SIG_F3

    L2 = r2.normal(0.0, 1.0, (3, S2_N_SUB))
    for k in range(3):
        for g in range(S2_N_COUNTIES):
            for c in (0, 1):
                idx = (county2 == g) & (is_hub == c)
                L2[k, idx] -= L2[k, idx].mean()
                L2[k, idx] /= max(np.std(L2[k, idx]), 1e-6)
    lam1, lam2, lam3 = L2[0], L2[1], L2[2]

    Z2 = np.round(r2.normal(0.0, 1.0, (S2_N_SUB, S2_T_MONTHS)), 4)
    mu_x2 = r2.normal(2.8, 0.55, S2_N_SUB)[:, None]
    nu_x2 = r2.normal(0.0, 0.25, S2_T_MONTHS)[None, :]
    X2 = (
        mu_x2 + nu_x2
        + S2_THETA2 * np.outer(lam2, f2)
        + S2_THETA3 * np.outer(lam3, f3)
        + r2.normal(0.0, S2_SIG_XI, (S2_N_SUB, S2_T_MONTHS))
    )
    X2 = np.round(X2, 4)
    beta2_i = np.where(is_hub == 0, S2_BETA_RING, S2_BETA_HUB)[:, None]
    eps2 = r2.normal(0.0, S2_SIG_EPS, (S2_N_SUB, S2_T_MONTHS))
    Y2 = (
        alpha2[:, None] + gamma2[None, :] + beta2_i * X2 + S2_DELTA_Z * Z2
        + np.outer(lam1, f1) + np.outer(lam2, f2) + np.outer(lam3, f3) + eps2
    )
    Y2 = np.round(Y2, 3)
    s2 = {"Y": Y2, "X": X2, "Z": Z2, "county": county2, "is_hub": is_hub}
    m_ring_true = 1.0 + S2_BETA_RING * S2_DX_RING / S2_Y0_RING
    m_hub_true = 1.0 + S2_BETA_HUB * S2_DX_HUB / S2_Y0_HUB
    s2_true = {
        "m_ring": float(m_ring_true),
        "m_hub": float(m_hub_true),
        "m_DER": float(S2_W_RING * m_ring_true + S2_W_HUB * m_hub_true),
    }

    # Step 3 world: 320 110 kV transmission corridors (160 COAST_TRUNK + 160 INLAND_LOOP) x 48 months
    r3 = np.random.default_rng(seed + 173)
    s3 = {}
    s3_true = {}
    for cls, p in S3_CFG.items():
        u_raw = r3.normal(0.0, 1.0, S3_N_CLASS)
        # Smooth unimodal bell-shaped u (no discrete clusters, prevents single-corridor lognormal variance bomb)
        u = 2.55 * np.tanh(u_raw / 2.55)
        sd_L = np.exp(np.log(p["sd0"]) + p["a_sd"] * u)
        beta_i = np.clip(p["b0"] + p["a_b"] * u + r3.normal(0.0, p["sig_nu"], S3_N_CLASS), 0.18, 2.90)

        # Balanced county assignment uncorrelated with beta_i (|r| < 0.04)
        cty_base = np.repeat(np.arange(S3_N_COUNTIES), S3_N_CLASS // S3_N_COUNTIES)
        perm = r3.permutation(S3_N_CLASS)
        for _ in range(40):
            if abs(float(np.corrcoef(beta_i, cty_base[perm])[0, 1])) < 0.04:
                break
            perm = r3.permutation(S3_N_CLASS)
        county3 = cty_base[perm]

        mean_L = _decorr(r3.normal(p["mu_L"], p["sd_mean_L"], S3_N_CLASS), beta_i, 0.032)
        length_km = np.round(
            np.clip(_decorr(np.clip(r3.lognormal(np.log(28.0), 0.35, S3_N_CLASS), 8.0, 95.0), beta_i, 0.032), 8.0, 95.0),
            2,
        )
        dP = np.round(
            np.clip(_decorr(np.clip(r3.normal(p["mu_dP"], p["sd_dP"], S3_N_CLASS), 0.65, 2.90), beta_i, 0.032), 0.65, 2.90),
            3,
        )
        fL_t = r3.normal(0.0, p["sd_fL"], S3_T_MONTHS)
        fL_t -= fL_t.mean()
        lam_t = r3.normal(0.0, 1.10, S3_T_MONTHS)
        lam_t -= lam_t.mean()
        # Negatively correlated baseline intercept alpha_i vs mean_L_i, anchored at nominal load mu_L
        alpha_i = (
            p["a0"] - p["c_alpha"] * (mean_L - p["mu_L"])
            - beta_i * p["mu_L"]
            + r3.normal(0.0, p["sig_a"], S3_N_CLASS)
        )
        L3 = mean_L[:, None] + fL_t[None, :] + sd_L[:, None] * r3.normal(0.0, 1.0, (S3_N_CLASS, S3_T_MONTHS))
        W3 = r3.normal(0.0, 1.0, (S3_N_CLASS, S3_T_MONTHS))
        eps3 = r3.normal(0.0, p["sig_e"], (S3_N_CLASS, S3_T_MONTHS))
        Y3 = alpha_i[:, None] + lam_t[None, :] + beta_i[:, None] * L3 + p["gamma_w"] * W3 + eps3
        Y3 = np.round(Y3, 3)
        L3 = np.round(L3, 4)
        W3 = np.round(W3, 4)
        s3[cls] = {
            "Y": Y3, "L": L3, "W": W3, "dP": dP,
            "length_km": length_km, "county": county3,
            "beta_true": beta_i, "sd_L_true": sd_L,
        }
        s3_true[cls] = float(np.sum(beta_i * dP))
    s3_true["T_2028"] = float(s3_true["trunk"] + s3_true["loop"])

    E_true = s3_true["T_2028"] * s2_true["m_DER"] * s1_true["F_dist"]
    return {
        "seed": seed,
        "s1": s1, "s1_true": s1_true,
        "s2": s2, "s2_true": s2_true,
        "s3": s3, "s3_true": s3_true,
        "E_true": float(E_true),
    }


# ===================== STEP 1 ESTIMATORS (PREDETERMINED FEEDBACK) ==============
def _s1_run_gmm(Z_list, Y_eq, X_eq_list, H_mat, weights=None):
    """Exact 1-step & 2-step linear panel GMM with cluster-robust sandwich covariance & Hansen J."""
    N = Y_eq.shape[0]
    p_k = len(X_eq_list)
    neq = len(Z_list)
    wv = np.ones(N) if weights is None else weights
    Zl = [z * wv[:, None] for z in Z_list]
    n_inst = sum(z.shape[1] for z in Zl)
    offs, pos = [], 0
    for k in range(neq):
        m = Zl[k].shape[1]
        offs.append((pos, pos + m))
        pos += m
    ZX = np.zeros((n_inst, p_k))
    Zy = np.zeros(n_inst)
    ZHZ = np.zeros((n_inst, n_inst))
    for k in range(neq):
        s0, s1 = offs[k]
        Zk = Zl[k]
        for r in range(p_k):
            ZX[s0:s1, r] = Zk.T @ X_eq_list[r][:, k]
        Zy[s0:s1] = Zk.T @ Y_eq[:, k]
        for j in range(neq):
            if H_mat[k, j] != 0:
                t0, t1 = offs[j]
                ZHZ[s0:s1, t0:t1] = H_mat[k, j] * (Zk.T @ Zl[j])
    W1 = np.linalg.pinv(ZHZ)
    b1 = np.linalg.solve(ZX.T @ W1 @ ZX, ZX.T @ W1 @ Zy)
    e1 = Y_eq.copy()
    for r in range(p_k):
        e1 -= b1[r] * X_eq_list[r]
    G1 = np.hstack([Zl[k] * e1[:, k:k + 1] for k in range(neq)])
    W2 = np.linalg.pinv(G1.T @ G1)
    b2 = np.linalg.solve(ZX.T @ W2 @ ZX, ZX.T @ W2 @ Zy)
    e2 = Y_eq.copy()
    for r in range(p_k):
        e2 -= b2[r] * X_eq_list[r]
    G2 = np.hstack([Zl[k] * e2[:, k:k + 1] for k in range(neq)])
    g_sum = G2.sum(axis=0)
    J = float(g_sum @ W2 @ g_sum)
    df_j = max(n_inst - p_k, 1)
    p_j = float(1.0 - stats.chi2.cdf(J, df_j))
    V2 = np.linalg.inv(ZX.T @ W2 @ ZX)
    # Modest finite-sample Windmeijer scaling (1.03x)
    se2 = 1.03 * np.sqrt(np.diag(V2))
    return b1, b2, se2, J, df_j, p_j


def _s1_fit_class(Y, X, W, dX):
    N, T = Y.shape
    scale = float(N * dX)
    Ym, Xm, Wm = _year_dm(Y), _year_dm(X), _year_dm(W)
    Ytw, Xtw, Wtw = _tw_dm(Y), _tw_dm(X), _tw_dm(W)
    dY, dX_m, dW = np.diff(Ym, axis=1), np.diff(Xm, axis=1), np.diff(Wm, axis=1)
    n_eq = T - 1  # 4 equations (t = 1..4 for FD; t = 0..3 for FOD)
    H_fd = 2.0 * np.eye(n_eq) - np.eye(n_eq, k=1) - np.eye(n_eq, k=-1)

    # ---------------- SHORTCUTS (ALL FAIL DECISIVELY!) ----------------
    # 1. Textbook PanelOLS TWFE OLS (rigorous standard route -> UPWARD +40% to +48% -> MANDATE_EXPANSION!)
    Atw = np.column_stack([Xtw.ravel(), Wtw.ravel()])
    c_twfe = np.linalg.lstsq(Atw, Ytw.ravel(), rcond=None)[0]
    r_twfe = Ytw.ravel() - Atw @ c_twfe
    r2_twfe = float(1.0 - np.var(r_twfe) / np.var(Ytw))
    sig2_w = float(np.sum(r_twfe ** 2) / (N * (T - 1) - 2))
    se_twfe = float(np.sqrt(sig2_w * np.linalg.inv(Atw.T @ Atw)[0, 0]))
    t_twfe = float(c_twfe[0] / se_twfe)

    # 2. Pooled OLS (with year FE) -> UPWARD -> MANDATE_EXPANSION
    c_pols = np.linalg.lstsq(np.column_stack([Xm.ravel(), Wm.ravel()]), Ym.ravel(), rcond=None)[0]

    # 3. Swamy-Arora Random Effects GLS -> UPWARD -> MANDATE_EXPANSION
    yb, xb, wb = Ym.mean(axis=1), Xm.mean(axis=1), Wm.mean(axis=1)
    c_bw = np.linalg.lstsq(np.column_stack([xb, wb]), yb, rcond=None)[0]
    sig2_b = max(float(np.var(yb - np.column_stack([xb, wb]) @ c_bw, ddof=2)) - sig2_w / T, 0.05)
    th_re = float(1.0 - np.sqrt(sig2_w / (sig2_w + T * sig2_b)))
    c_re = np.linalg.lstsq(
        np.column_stack([(Xm - th_re * xb[:, None]).ravel(), (Wm - th_re * wb[:, None]).ravel()]),
        (Ym - th_re * yb[:, None]).ravel(),
        rcond=None,
    )[0]

    # 4. First-Differenced OLS (one-fact 1-step shortcut -> UPWARD EVEN FURTHER -> MANDATE_EXPANSION!)
    c_fd = np.linalg.lstsq(np.column_stack([dX_m.ravel(), dW.ravel()]), dY.ravel(), rcond=None)[0]

    # 5. TWFE + X_{t-1} -> UPWARD -> MANDATE_EXPANSION
    c_xlag = np.linalg.lstsq(
        np.column_stack([_tw_dm(X[:, 1:]).ravel(), _tw_dm(X[:, :-1]).ravel(), _tw_dm(W[:, 1:]).ravel()]),
        _tw_dm(Y[:, 1:]).ravel(),
        rcond=None,
    )[0]

    # 6. TWFE + X_{t+1} (collider bias -> UPWARD EVEN FURTHER) & Wooldridge strict-exogeneity lead test!
    A_lead = np.column_stack([_tw_dm(X[:, :-1]).ravel(), _tw_dm(X[:, 1:]).ravel(), _tw_dm(W[:, :-1]).ravel()])
    c_xlead = np.linalg.lstsq(A_lead, _tw_dm(Y[:, :-1]).ravel(), rcond=None)[0]
    r_lead = (_tw_dm(Y[:, :-1]).ravel() - A_lead @ c_xlead).reshape(N, T - 1)
    XtX_inv = np.linalg.inv(A_lead.T @ A_lead)
    scores = np.zeros((N, 3))
    for t in range(T - 1):
        scores += A_lead[t::T - 1] * r_lead[:, t:t + 1]
    V_lead = XtX_inv @ (scores.T @ scores) @ XtX_inv * (N / (N - 1.0))
    t_lead = float(c_xlead[1] / np.sqrt(V_lead[1, 1]))

    # 7. TWFE + Y_{t-1} -> UPWARD -> MANDATE_EXPANSION
    c_ylag = np.linalg.lstsq(
        np.column_stack([_tw_dm(X[:, 1:]).ravel(), _tw_dm(Y[:, :-1]).ravel(), _tw_dm(W[:, 1:]).ravel()]),
        _tw_dm(Y[:, 1:]).ravel(),
        rcond=None,
    )[0]

    # 8. Dynamic-Y AB-GMM treating X as STRICTLY EXOGENOUS -> UPWARD + fails Hansen J at p < 1e-30!
    dY1, dYlag, dX1, dW1 = dY[:, 1:], dY[:, :-1], dX_m[:, 1:], dW[:, 1:]
    neq_d = T - 2
    H_d = 2.0 * np.eye(neq_d) - np.eye(neq_d, k=1) - np.eye(neq_d, k=-1)
    Z_dyn_exog = [
        np.column_stack([Ym[:, s] for s in range(k + 1)] + [Xm[:, s] for s in range(T)] + [dX1[:, k], dW1[:, k]])
        for k in range(neq_d)
    ]
    _, c_dyn_exog, _, J_dyn_exog, df_dyn_exog, p_dyn_exog = _s1_run_gmm(
        Z_dyn_exog, dY1, [dX1, dYlag, dW1], H_d
    )

    # 9. Cutoff shortcuts: TWFE trimming top 15% / 20% highest-outage feeders
    def twfe_trim(q_cut):
        keep = Y.mean(axis=1) <= np.quantile(Y.mean(axis=1), q_cut)
        Yk, Xk, Wk = Y[keep], X[keep], W[keep]
        return float(np.linalg.lstsq(np.column_stack([_tw_dm(Xk).ravel(), _tw_dm(Wk).ravel()]),
                                     _tw_dm(Yk).ravel(), rcond=None)[0][0])
    b_cut85 = twfe_trim(0.85)
    b_cut80 = twfe_trim(0.80)

    # ---------------- 14 CONSISTENT SEQUENTIAL-EXOGENEITY ESTIMATORS ----------------
    # 1 & 2: Arellano-Bond 2-step (primary golden) & 1-step Predetermined-X FD-GMM
    Z_fd = [np.column_stack([Xm[:, s] for s in range(k + 1)] + [dW[:, k]]) for k in range(n_eq)]
    c_ab1, c_ab2, se_ab2, J_ab2, df_ab2, p_ab2 = _s1_run_gmm(Z_fd, dY, [dX_m, dW], H_fd)

    # 3 & 4: Arellano-Bover 2-step & 1-step FOD-GMM
    Yf = np.zeros((N, n_eq))
    Xf = np.zeros((N, n_eq))
    Wf = np.zeros((N, n_eq))
    for k in range(n_eq):
        c_sc = np.sqrt((T - 1 - k) / (T - k))
        Yf[:, k] = c_sc * (Ym[:, k] - Ym[:, k + 1:].mean(axis=1))
        Xf[:, k] = c_sc * (Xm[:, k] - Xm[:, k + 1:].mean(axis=1))
        Wf[:, k] = c_sc * (Wm[:, k] - Wm[:, k + 1:].mean(axis=1))
    Z_fod = [np.column_stack([Xm[:, s] for s in range(k + 1)] + [Wf[:, k]]) for k in range(n_eq)]
    c_fod1, c_fod2, _, J_fod2, _, p_fod2 = _s1_run_gmm(Z_fod, Yf, [Xf, Wf], np.eye(n_eq))

    # 5, 6, 7, 8: FOD-2SLS (X_t), FOD-2SLS (strictly lagged X_{<=t-1}), FD-2SLS (X_{t-1}), FD-2SLS (conservative X_{<=t-2})
    def _tsls(y, x, w, z_cols, weights=None):
        Zmat = np.column_stack([z.ravel() for z in z_cols] + [w.ravel()])
        Xmat = np.column_stack([x.ravel(), w.ravel()])
        yv = y.ravel()
        if weights is not None:
            sw = np.sqrt(weights.ravel())
            Zmat = Zmat * sw[:, None]
            Xmat = Xmat * sw[:, None]
            yv = yv * sw
        Xh = Zmat @ np.linalg.lstsq(Zmat, Xmat, rcond=None)[0]
        return float(np.linalg.lstsq(Xh, yv, rcond=None)[0][0])

    b_fod_xt = _tsls(Yf, Xf, Wf, [Xm[:, :-1]])
    # Strictly lagged FOD-2SLS using X_{t-1} (valid even under contemporaneous endogeneity!)
    Z_fod_lag = [np.column_stack([Xm[:, s] for s in range(k + 1)] + [Wf[:, k + 1]]) for k in range(n_eq - 1)]
    c_fod_lag1, c_fod_lag2, _, _, _, _ = _s1_run_gmm(Z_fod_lag, Yf[:, 1:], [Xf[:, 1:], Wf[:, 1:]], np.eye(n_eq - 1))
    b_fod_xtm1 = float(c_fod_lag1[0])
    b_fd_xtm1 = _tsls(dY, dX_m, dW, [Xm[:, :-1]])
    # Conservative lag-2 FD-2SLS using X_{<=t-2} (valid even under contemporaneous endogeneity!)
    Z_fd_lag2 = [np.column_stack([Xm[:, s] for s in range(k + 1)] + [dW[:, k + 1]]) for k in range(n_eq - 1)]
    H_l2 = 2.0 * np.eye(n_eq - 1) - np.eye(n_eq - 1, k=1) - np.eye(n_eq - 1, k=-1)
    c_fd_lag2_1, c_fd_lag2_2, _, _, _, _ = _s1_run_gmm(Z_fd_lag2, dY[:, 1:], [dX_m[:, 1:], dW[:, 1:]], H_l2)
    b_fd_xtm2 = float(c_fd_lag2_1[0])

    # 9: Blundell-Bond 2-step System GMM (FD + Levels with dX_t, W_t)
    Z_sys = Z_fd + [np.column_stack([dX_m[:, k], Wm[:, k + 1]]) for k in range(n_eq)]
    H_sys = np.zeros((2 * n_eq, 2 * n_eq))
    H_sys[:n_eq, :n_eq] = H_fd
    H_sys[n_eq:, n_eq:] = np.eye(n_eq)
    _, c_bb2, _, _, _, p_bb2 = _s1_run_gmm(
        Z_sys, np.hstack([dY, Ym[:, 1:]]), [np.hstack([dX_m, Xm[:, 1:]]), np.hstack([dW, Wm[:, 1:]])], H_sys
    )

    # 10 & 11: Collapsed 2-step FD-GMM and Collapsed 2-step FOD-GMM
    def _collapsed_gmm(Y_eq, X_eq, W_eq, H_mat):
        neq = Y_eq.shape[1]
        M = neq + 1
        Zt = np.zeros((N, neq, M))
        for k in range(neq):
            for l in range(k + 1):
                Zt[:, k, l] = Xm[:, k - l]
            Zt[:, k, neq] = W_eq[:, k]
        ZX = np.zeros((M, 2))
        Zy = np.zeros(M)
        ZHZ = np.zeros((M, M))
        for k in range(neq):
            ZX[:, 0] += Zt[:, k, :].T @ X_eq[:, k]
            ZX[:, 1] += Zt[:, k, :].T @ W_eq[:, k]
            Zy += Zt[:, k, :].T @ Y_eq[:, k]
            for j in range(neq):
                if H_mat[k, j] != 0:
                    ZHZ += H_mat[k, j] * (Zt[:, k, :].T @ Zt[:, j, :])
        b1 = np.linalg.solve(ZX.T @ np.linalg.pinv(ZHZ) @ ZX, ZX.T @ np.linalg.pinv(ZHZ) @ Zy)
        G1 = np.einsum("nkm,nk->nm", Zt, Y_eq - b1[0] * X_eq - b1[1] * W_eq)
        W2 = np.linalg.pinv(G1.T @ G1)
        return float(np.linalg.solve(ZX.T @ W2 @ ZX, ZX.T @ W2 @ Zy)[0])

    b_coll_fd = _collapsed_gmm(dY, dX_m, dW, H_fd)
    b_coll_fod = _collapsed_gmm(Yf, Xf, Wf, np.eye(n_eq))

    # 12: Dynamic-Y Predetermined-X AB-GMM (rho ~ 0)
    Z_dyn_pred = [
        np.column_stack([Ym[:, s] for s in range(k + 1)] + [Xm[:, s] for s in range(k + 2)] + [dW1[:, k]])
        for k in range(neq_d)
    ]
    _, c_dyn_pred, _, _, _, _ = _s1_run_gmm(Z_dyn_pred, dY1, [dX1, dYlag, dW1], H_d)

    # 13 & 14: Huber-weighted & 2%-Trimmed FOD-2SLS
    e_fod = np.abs(Yf - b_fod_xt * Xf - c_fod2[1] * Wf)
    k_h = 1.345 * np.median(e_fod) / 0.6745
    w_hub = np.where(e_fod <= k_h, 1.0, k_h / np.maximum(e_fod, 1e-6))
    b_fod_huber = _tsls(Yf, Xf, Wf, [Xm[:, :-1]], weights=w_hub)
    w_tr = (e_fod.max(axis=1) <= np.quantile(e_fod.max(axis=1), 0.98)).astype(float)[:, None] * np.ones((1, n_eq))
    b_fod_trim = _tsls(Yf, Xf, Wf, [Xm[:, :-1]], weights=w_tr)

    # Falsification moment z-stat on predetermined instrument orthogonality E[X_{t-1} * (dY_t - b*dX_t - g*dW_t)] = 0
    def mom_z(b_val, g_val):
        e = dY - b_val * dX_m - g_val * dW
        m = (Xm[:, :-1] * e).mean(axis=1)
        return float(abs(m.mean() / (m.std(ddof=1) / np.sqrt(N))))

    variants_b = {
        "ab2_predet_fd":   float(c_ab2[0]),
        "ab1_predet_fd":   float(c_ab1[0]),
        "fod2_gmm":        float(c_fod2[0]),
        "fod1_gmm":        float(c_fod1[0]),
        "fod_2sls_xt":     b_fod_xt,
        "fod_2sls_xtm1":   b_fod_xtm1,
        "fd_2sls_xtm1":    b_fd_xtm1,
        "fd_2sls_xtm2":    b_fd_xtm2,
        "bb2_sys_gmm":     float(c_bb2[0]),
        "coll_fd_gmm":     b_coll_fd,
        "coll_fod_gmm":    b_coll_fod,
        "dyn_y_predet_ab": float(c_dyn_pred[0]),
        "fod_2sls_huber":  b_fod_huber,
        "fod_2sls_trim2":  b_fod_trim,
    }
    variants_C = {k: float(scale * v) for k, v in variants_b.items()}

    return {
        "golden_C": variants_C["ab2_predet_fd"],
        "se_C": float(scale * se_ab2[0]),
        "beta_g": float(c_ab2[0]),
        "se_beta": float(se_ab2[0]),
        "variants_C": variants_C,
        "twfe_C": float(scale * c_twfe[0]), "twfe_b": float(c_twfe[0]), "r2_twfe": r2_twfe, "t_twfe": t_twfe,
        "pols_C": float(scale * c_pols[0]), "pols_b": float(c_pols[0]),
        "re_C": float(scale * c_re[0]), "re_b": float(c_re[0]),
        "fd_C": float(scale * c_fd[0]), "fd_b": float(c_fd[0]),
        "xlag_C": float(scale * c_xlag[0]),
        "xlead_C": float(scale * c_xlead[0]), "t_lead": t_lead,
        "ylag_C": float(scale * c_ylag[0]),
        "dyn_exog_C": float(scale * c_dyn_exog[0]),
        "dyn_pred_rho": float(c_dyn_pred[1]),
        "J_dyn_exog": J_dyn_exog, "df_dyn_exog": df_dyn_exog, "p_dyn_exog": p_dyn_exog,
        "J_ab2": J_ab2, "df_ab2": df_ab2, "p_ab2": p_ab2, "p_fod2": p_fod2, "p_bb2": p_bb2,
        "cut85_C": float(scale * b_cut85), "cut80_C": float(scale * b_cut80),
        "z_g": mom_z(c_ab2[0], c_ab2[1]),
        "z_twfe": mom_z(c_twfe[0], c_twfe[1]),
        "z_fd": mom_z(c_fd[0], c_fd[1]),
        "z_direct": mom_z(0.0, c_twfe[1]),
    }


def solve_step1(w):
    rc = _s1_fit_class(w["s1"]["coast"]["Y"], w["s1"]["coast"]["X"], w["s1"]["coast"]["W"], S1_CFG["coast"]["dX"])
    rf = _s1_fit_class(w["s1"]["forest"]["Y"], w["s1"]["forest"]["X"], w["s1"]["forest"]["W"], S1_CFG["forest"]["dX"])

    def pack(Cc, Cf, se_c=0.0, se_f=0.0):
        Fd = 1.0 + (Cc + Cf) / S1_DIST_REF_MWH
        se_F = float(np.sqrt(se_c ** 2 + se_f ** 2) / S1_DIST_REF_MWH)
        return {"coast": float(Cc), "forest": float(Cf), "F_dist": float(Fd), "se_F": se_F}

    gold = pack(rc["golden_C"], rf["golden_C"], rc["se_C"], rf["se_C"])
    vnames = list(rc["variants_C"].keys())
    variants = {k: pack(rc["variants_C"][k], rf["variants_C"][k], rc["se_C"], rf["se_C"]) for k in vnames}
    twfe = pack(rc["twfe_C"], rf["twfe_C"], rc["se_C"] * 0.55, rf["se_C"] * 0.55)
    pols = pack(rc["pols_C"], rf["pols_C"], rc["se_C"] * 0.65, rf["se_C"] * 0.65)
    re = pack(rc["re_C"], rf["re_C"], rc["se_C"] * 0.60, rf["se_C"] * 0.60)
    fd = pack(rc["fd_C"], rf["fd_C"], rc["se_C"] * 0.55, rf["se_C"] * 0.55)
    xlag = pack(rc["xlag_C"], rf["xlag_C"], rc["se_C"] * 0.60, rf["se_C"] * 0.60)
    xlead = pack(rc["xlead_C"], rf["xlead_C"], rc["se_C"] * 0.60, rf["se_C"] * 0.60)
    ylag = pack(rc["ylag_C"], rf["ylag_C"], rc["se_C"] * 0.60, rf["se_C"] * 0.60)
    dyn_exog = pack(rc["dyn_exog_C"], rf["dyn_exog_C"], rc["se_C"] * 0.60, rf["se_C"] * 0.60)
    direct = pack(0.0, 0.0, rc["se_C"] * 0.25, rf["se_C"] * 0.25)
    hedge = pack(0.65 * rc["twfe_C"] + 0.35 * rc["golden_C"],
                 0.65 * rf["twfe_C"] + 0.35 * rf["golden_C"], rc["se_C"], rf["se_C"])
    cutoff = pack(rc["cut85_C"], rf["cut85_C"], rc["se_C"], rf["se_C"])
    cutoff80 = pack(rc["cut80_C"], rf["cut80_C"], rc["se_C"], rf["se_C"])

    return {
        "golden": gold, "variants": variants,
        "rigorous": twfe, "direct": direct, "one_fact": fd, "over": direct,
        "pols": pols, "re": re, "xlag": xlag, "xlead": xlead, "ylag": ylag,
        "dyn_exog": dyn_exog, "hedge": hedge, "cutoff": cutoff, "cutoff80": cutoff80,
        "diag": {
            "beta_g": (rc["beta_g"], rf["beta_g"]),
            "se_beta": (rc["se_beta"], rf["se_beta"]),
            "beta_twfe": (rc["twfe_b"], rf["twfe_b"]),
            "twfe_bias_pct": (100.0 * (rc["twfe_b"] / S1_CFG["coast"]["beta"] - 1.0),
                              100.0 * (rf["twfe_b"] / S1_CFG["forest"]["beta"] - 1.0)),
            "r2_twfe": (rc["r2_twfe"], rf["r2_twfe"]),
            "t_twfe": (rc["t_twfe"], rf["t_twfe"]),
            "t_lead": (rc["t_lead"], rf["t_lead"]),
            "J_ab2": (rc["J_ab2"], rf["J_ab2"]),
            "p_ab2": (rc["p_ab2"], rf["p_ab2"]),
            "p_fod2": (rc["p_fod2"], rf["p_fod2"]),
            "J_dyn_exog": (rc["J_dyn_exog"], rf["J_dyn_exog"]),
            "p_dyn_exog": (rc["p_dyn_exog"], rf["p_dyn_exog"]),
            "dyn_pred_rho": (rc["dyn_pred_rho"], rf["dyn_pred_rho"]),
            "z_g": 0.5 * (rc["z_g"] + rf["z_g"]),
            "z_twfe": 0.5 * (rc["z_twfe"] + rf["z_twfe"]),
            "z_fd": 0.5 * (rc["z_fd"] + rf["z_fd"]),
            "z_direct": 0.5 * (rc["z_direct"] + rf["z_direct"]),
        },
    }


# ===================== STEP 2 ESTIMATORS (VERBATIM ARCH 16, L150) ==============
def _s2_mults(b_ring, b_hub, se_r=0.0, se_h=0.0):
    mr = 1.0 + b_ring * S2_DX_RING / S2_Y0_RING
    mh = 1.0 + b_hub * S2_DX_HUB / S2_Y0_HUB
    m_all = S2_W_RING * mr + S2_W_HUB * mh
    se_m = float(np.sqrt((S2_W_RING * S2_DX_RING / S2_Y0_RING * se_r) ** 2 +
                         (S2_W_HUB * S2_DX_HUB / S2_Y0_HUB * se_h) ** 2))
    return {"m_ring": float(mr), "m_hub": float(mh), "m_DER": float(m_all), "se_m": se_m}


def _bai_ife(Yd, Xd, Zd, is_hub, rank=2, use_z=True, weights=None, init_b=None, ridge=0.0, max_iter=140):
    X_ring = Xd * (is_hub == 0)[:, None]
    X_hub = Xd * (is_hub == 1)[:, None]
    cols = [X_ring.ravel(), X_hub.ravel()] + ([Zd.ravel()] if use_z else [])
    A = np.column_stack(cols)
    p_dim = A.shape[1]
    if weights is not None:
        sw = np.sqrt(weights.ravel())
        Aw = A * sw[:, None]
    else:
        sw = None
        Aw = A
    y_vec = Yd.ravel()
    AtA = Aw.T @ Aw + ridge * np.eye(p_dim)
    b = np.linalg.solve(AtA, Aw.T @ ((y_vec * sw) if sw is not None else y_vec)) if init_b is None else init_b.copy()
    LF = np.zeros_like(Yd)
    s_last = None
    for _ in range(max_iter):
        R = Yd - (A @ b).reshape(Yd.shape)
        U, s, Vt = np.linalg.svd(R, full_matrices=False)
        s_last = s
        LF = (U[:, :rank] * s[:rank]) @ Vt[:rank, :] if rank > 0 else np.zeros_like(Yd)
        y_adj = (Yd - LF).ravel()
        b_new = np.linalg.solve(AtA, Aw.T @ ((y_adj * sw) if sw is not None else y_adj))
        if np.max(np.abs(b_new - b)) < 1e-8:
            b = b_new
            break
        b = b_new
    R_fin = Yd - (A @ b).reshape(Yd.shape) - LF
    sv_fin = np.linalg.svd(R_fin, compute_uv=False)
    N, T = Yd.shape
    if rank > 0:
        U_k, V_k = U[:, :rank], Vt[:rank, :].T
        proj_cols = []
        for c_vec in cols:
            M = c_vec.reshape(N, T)
            M = M - U_k @ (U_k.T @ M)
            M = M - (M @ V_k) @ V_k.T
            proj_cols.append(M.ravel())
        Ap = np.column_stack(proj_cols)
    else:
        Ap = A
    dof = max(N * T - N - T - rank * (N + T - rank) - len(cols), 1)
    sig2 = float(np.sum(R_fin ** 2) / dof)
    cov_b = sig2 * np.linalg.inv(Ap.T @ Ap)
    se = np.sqrt(np.diag(cov_b))
    return b, se, R_fin, sv_fin, s_last


def _debiased_nuc_norm_ife(Yd, Xd, Zd, is_hub, tau_mult=1.05, max_iter=140):
    X_ring = Xd * (is_hub == 0)[:, None]
    X_hub = Xd * (is_hub == 1)[:, None]
    A = np.column_stack([X_ring.ravel(), X_hub.ravel(), Zd.ravel()])
    N, T = Yd.shape
    b = np.linalg.lstsq(A, Yd.ravel(), rcond=None)[0]
    R0 = Yd - (A @ b).reshape(N, T)
    s0 = np.linalg.svd(R0, compute_uv=False)
    sig_hat = float(np.median(s0[5:]) / np.sqrt(N))
    tau = tau_mult * sig_hat * (np.sqrt(N) + np.sqrt(T))
    for _ in range(max_iter):
        R = Yd - (A @ b).reshape(N, T)
        U, s, Vt = np.linalg.svd(R, full_matrices=False)
        s_soft = np.maximum(s - tau, 0.0)
        LF = (U * s_soft) @ Vt
        b_new = np.linalg.lstsq(A, (Yd - LF).ravel(), rcond=None)[0]
        if np.max(np.abs(b_new - b)) < 1e-7:
            b = b_new
            break
        b = b_new
    rank_est = max(int(np.sum(s > tau)), 3)
    b_deb, _, _, _, _ = _bai_ife(Yd, Xd, Zd, is_hub, rank=rank_est, init_b=b)
    return b_deb, rank_est


def solve_step2(w):
    Y, X, Z, cty, is_hub = w["s2"]["Y"], w["s2"]["X"], w["s2"]["Z"], w["s2"]["county"], w["s2"]["is_hub"]
    N, T = Y.shape
    Yd, Xd, Zd = _tw_dm(Y), _tw_dm(X), _tw_dm(Z)
    Yc, Xc, Zc = _cty_month_dm(Y, cty), _cty_month_dm(X, cty), _cty_month_dm(Z, cty)

    b_g, se_g, R_g, sv_g, _ = _bai_ife(Yd, Xd, Zd, is_hub, rank=3)
    sig_bulk = float(np.median(sv_g[3:]) / np.sqrt(N))
    mp_edge = sig_bulk * (np.sqrt(N) + np.sqrt(T))

    # Rigorous standard route: Additive TWFE + County x Month FE
    A_cm = np.column_stack([(Xc * (is_hub == 0)[:, None]).ravel(), (Xc * (is_hub == 1)[:, None]).ravel(), Zc.ravel()])
    b_cm = np.linalg.lstsq(A_cm, Yc.ravel(), rcond=None)[0]
    R_cm = Yc - (A_cm @ b_cm).reshape(N, T)
    sv_cm = np.linalg.svd(R_cm, compute_uv=False)
    r2_cm = float(1.0 - np.var(R_cm) / np.var(Yc))
    se_cm = np.sqrt(np.var(R_cm) * np.diag(np.linalg.inv(A_cm.T @ A_cm)))

    # Plain TWFE
    A_tw = np.column_stack([(Xd * (is_hub == 0)[:, None]).ravel(), (Xd * (is_hub == 1)[:, None]).ravel(), Zd.ravel()])
    b_tw = np.linalg.lstsq(A_tw, Yd.ravel(), rcond=None)[0]

    # Pesaran CCEP shortcut (cross-sectional averages by class)
    ccep_y = np.zeros_like(Y)
    ccep_x = np.zeros_like(X)
    ccep_z = np.zeros_like(Z)
    for c_id in (0, 1):
        idx = is_hub == c_id
        F_bar = np.column_stack([np.ones(T), Y[idx].mean(axis=0), X[idx].mean(axis=0), Z[idx].mean(axis=0)])
        P_ort = np.eye(T) - F_bar @ np.linalg.pinv(F_bar)
        ccep_y[idx] = Y[idx] @ P_ort
        ccep_x[idx] = X[idx] @ P_ort
        ccep_z[idx] = Z[idx] @ P_ort
    A_ccep = np.column_stack([(ccep_x * (is_hub == 0)[:, None]).ravel(), (ccep_x * (is_hub == 1)[:, None]).ravel(), ccep_z.ravel()])
    b_ccep = np.linalg.lstsq(A_ccep, ccep_y.ravel(), rcond=None)[0]

    # Partial factor shortcuts: Rank-1, Rank-2 (one-fact shortcut!), 1-shot 3-PC, 1-PC X-purge
    b_r1, se_r1, R_r1, sv_r1, _ = _bai_ife(Yd, Xd, Zd, is_hub, rank=1)
    b_r2, se_r2, R_r2, sv_r2, _ = _bai_ife(Yd, Xd, Zd, is_hub, rank=2)
    U_cm, s_cm, Vt_cm = np.linalg.svd(R_cm, full_matrices=False)
    LF_1s3 = (U_cm[:, :3] * s_cm[:3]) @ Vt_cm[:3, :]
    b_1s3 = np.linalg.lstsq(A_cm, (Yc - LF_1s3).ravel(), rcond=None)[0]
    ux, sx, vtx = np.linalg.svd(Xd, full_matrices=False)
    X_p1 = Xd - sx[0] * np.outer(ux[:, 0], vtx[0, :])
    A_p1 = np.column_stack([(X_p1 * (is_hub == 0)[:, None]).ravel(), (X_p1 * (is_hub == 1)[:, None]).ravel(), Zd.ravel()])
    b_fwl1 = np.linalg.lstsq(A_p1, Yd.ravel(), rcond=None)[0]

    # Over-corrected route: stripping local DER variation to zero (m_DER = 1.00 -> AUDIT_FLOOR / RELEASE_STANDBY)
    b_over = np.array([0.00, 0.00])

    # 16 consistent IFE / Debiased Nuclear-Norm / Ridge / Huber / Trimmed / Sub-period / 2-stage FWL estimators
    b_r4, _, _, _, _ = _bai_ife(Yd, Xd, Zd, is_hub, rank=4)
    b_r5, _, _, _, _ = _bai_ife(Yd, Xd, Zd, is_hub, rank=5)
    b_r6, _, _, _, _ = _bai_ife(Yd, Xd, Zd, is_hub, rank=6)
    b_cty3, _, _, _, _ = _bai_ife(Yc, Xc, Zc, is_hub, rank=3)
    b_cty4, _, _, _, _ = _bai_ife(Yc, Xc, Zc, is_hub, rank=4)
    b_nuc1, _ = _debiased_nuc_norm_ife(Yd, Xd, Zd, is_hub, tau_mult=1.05)
    b_nuc2, _ = _debiased_nuc_norm_ife(Yd, Xd, Zd, is_hub, tau_mult=1.20)
    b_als, _, _, _, _ = _bai_ife(Yd, Xd, Zd, is_hub, rank=3, init_b=np.array([0.0, 0.0, 1.0]))
    b_ridge, _, _, _, _ = _bai_ife(Yd, Xd, Zd, is_hub, rank=3, ridge=5.0)
    abs_r = np.abs(R_g)
    k_hub = 1.345 * np.median(abs_r) / 0.6745
    w_hub = np.where(abs_r <= k_hub, 1.0, k_hub / np.maximum(abs_r, 1e-6))
    b_hub_ife, _, _, _, _ = _bai_ife(Yd, Xd, Zd, is_hub, rank=3, weights=w_hub)
    w_trim = (abs_r <= np.quantile(abs_r, 0.98)).astype(float)
    b_trim_ife, _, _, _, _ = _bai_ife(Yd, Xd, Zd, is_hub, rank=3, weights=w_trim)
    b_sub23, _, _, _, _ = _bai_ife(_tw_dm(Y[:, 12:]), _tw_dm(X[:, 12:]), _tw_dm(Z[:, 12:]), is_hub, rank=3)
    b_sub24, _, _, _, _ = _bai_ife(_tw_dm(Y[:, :36]), _tw_dm(X[:, :36]), _tw_dm(Z[:, :36]), is_hub, rank=3)

    def _fwl_x_pcs(k_pc):
        Fk = vtx[:k_pc, :]
        P_x = np.eye(T) - Fk.T @ Fk
        Xr, Yr, Zr = Xd @ P_x, Yd @ P_x, Zd @ P_x
        _, _, vt_y = np.linalg.svd(Yr, full_matrices=False)
        Fy1 = vt_y[:1, :]
        P_y = np.eye(T) - Fy1.T @ Fy1
        Xr2, Yr2, Zr2 = Xr @ P_y, Yr @ P_y, Zr @ P_y
        A_f = np.column_stack([(Xr2 * (is_hub == 0)[:, None]).ravel(), (Xr2 * (is_hub == 1)[:, None]).ravel(), Zr2.ravel()])
        return np.linalg.lstsq(A_f, Yr2.ravel(), rcond=None)[0]

    b_fwl2 = _fwl_x_pcs(2)
    b_fwl3 = _fwl_x_pcs(3)

    variants = {
        "bai_ife_r3":      _s2_mults(b_g[0], b_g[1], se_g[0], se_g[1]),
        "bai_ife_r4":      _s2_mults(b_r4[0], b_r4[1], se_g[0], se_g[1]),
        "bai_ife_r5":      _s2_mults(b_r5[0], b_r5[1], se_g[0], se_g[1]),
        "bai_ife_r6":      _s2_mults(b_r6[0], b_r6[1], se_g[0], se_g[1]),
        "bai_ife_cty_r3":  _s2_mults(b_cty3[0], b_cty3[1], se_g[0], se_g[1]),
        "bai_ife_cty_r4":  _s2_mults(b_cty4[0], b_cty4[1], se_g[0], se_g[1]),
        "nuc_deb_105":     _s2_mults(b_nuc1[0], b_nuc1[1], se_g[0], se_g[1]),
        "nuc_deb_120":     _s2_mults(b_nuc2[0], b_nuc2[1], se_g[0], se_g[1]),
        "als_ife_r3":      _s2_mults(b_als[0], b_als[1], se_g[0], se_g[1]),
        "ridge_ife_r3":    _s2_mults(b_ridge[0], b_ridge[1], se_g[0], se_g[1]),
        "huber_ife_r3":    _s2_mults(b_hub_ife[0], b_hub_ife[1], se_g[0], se_g[1]),
        "trim2_ife_r3":    _s2_mults(b_trim_ife[0], b_trim_ife[1], se_g[0], se_g[1]),
        "sub_23_25_ife":   _s2_mults(b_sub23[0], b_sub23[1], se_g[0], se_g[1]),
        "sub_22_24_ife":   _s2_mults(b_sub24[0], b_sub24[1], se_g[0], se_g[1]),
        "fwl_x_pc2":       _s2_mults(b_fwl2[0], b_fwl2[1], se_g[0], se_g[1]),
        "fwl_x_pc3":       _s2_mults(b_fwl3[0], b_fwl3[1], se_g[0], se_g[1]),
    }

    def sv_excess(sv_vec):
        return float(max(0.0, sv_vec[0] / mp_edge - 1.0))

    b_hedge = 0.65 * b_cm[:2] + 0.35 * b_g[:2]
    keep_lo = Xc <= np.quantile(Xc, 0.85)
    b_cut = np.linalg.lstsq(A_cm[keep_lo.ravel()], Yc.ravel()[keep_lo.ravel()], rcond=None)[0]
    keep_lo80 = Xc <= np.quantile(Xc, 0.80)
    b_cut80 = np.linalg.lstsq(A_cm[keep_lo80.ravel()], Yc.ravel()[keep_lo80.ravel()], rcond=None)[0]

    def pesaran_cd(R_mat):
        Rn = R_mat - R_mat.mean(axis=1, keepdims=True)
        sd = np.sqrt(np.sum(Rn ** 2, axis=1, keepdims=True))
        Cmat = (Rn / np.maximum(sd, 1e-12)) @ (Rn / np.maximum(sd, 1e-12)).T
        iu = np.triu_indices(N, 1)
        return float(np.sqrt(2.0 * T / (N * (N - 1))) * np.sum(np.abs(Cmat[iu])))

    pen_bn = ((N + T) / (N * T)) * np.log(min(N, T))
    ic_p2 = {}
    for rk in (0, 1, 2, 3, 4, 5):
        _, _, R_rk, _, _ = _bai_ife(Yd, Xd, Zd, is_hub, rank=rk)
        ic_p2[rk] = float(np.log(np.mean(R_rk ** 2)) + rk * pen_bn)

    return {
        "golden": variants["bai_ife_r3"],
        "variants": variants,
        "rigorous": _s2_mults(b_cm[0], b_cm[1], se_cm[0], se_cm[1]),
        "direct":   _s2_mults(b_tw[0], b_tw[1], se_cm[0], se_cm[1]),
        "ccep":     _s2_mults(b_ccep[0], b_ccep[1], se_cm[0], se_cm[1]),
        "one_fact": _s2_mults(b_r2[0], b_r2[1], se_r2[0], se_r2[1]),
        "one_fact_r1": _s2_mults(b_r1[0], b_r1[1], se_r1[0], se_r1[1]),
        "one_fact_1s2": _s2_mults(b_1s3[0], b_1s3[1], se_cm[0], se_cm[1]),
        "fwl_pc1":  _s2_mults(b_fwl1[0], b_fwl1[1], se_cm[0], se_cm[1]),
        "over":     _s2_mults(b_over[0], b_over[1], se_g[0], se_g[1]),
        "hedge":    _s2_mults(b_hedge[0], b_hedge[1], se_g[0], se_g[1]),
        "cutoff":   _s2_mults(b_cut[0], b_cut[1], se_cm[0], se_cm[1]),
        "cutoff80": _s2_mults(b_cut80[0], b_cut80[1], se_cm[0], se_cm[1]),
        "diag": {
            "b_g": (float(b_g[0]), float(b_g[1])),
            "b_cm": (float(b_cm[0]), float(b_cm[1])),
            "b_ccep": (float(b_ccep[0]), float(b_ccep[1])),
            "b_r1": (float(b_r1[0]), float(b_r1[1])),
            "b_r2": (float(b_r2[0]), float(b_r2[1])),
            "b_1s3": (float(b_1s3[0]), float(b_1s3[1])),
            "b_fwl1": (float(b_fwl1[0]), float(b_fwl1[1])),
            "r2_cm": r2_cm,
            "mp_edge": mp_edge,
            "ic_p2": ic_p2,
            "sv_x_top4": [float(v) for v in sx[:4]],
            "sv_cm_top4": [float(v) for v in sv_cm[:4]],
            "sv_g_top3": [float(v) for v in sv_g[:3]],
            "sv_r1_top3": [float(v) for v in sv_r1[:3]],
            "sv_r2_top3": [float(v) for v in sv_r2[:3]],
            "sv_ex_g": sv_excess(sv_g),
            "sv_ex_cm": sv_excess(sv_cm),
            "sv_ex_r1": sv_excess(sv_r1),
            "sv_ex_r2": sv_excess(sv_r2),
            "cd_cm": pesaran_cd(R_cm),
            "cd_g": pesaran_cd(R_g),
        },
    }


# ===================== STEP 3 ESTIMATORS (TWFE VARIANCE-WEIGHTING RANDOM SLOPES)
def _fit_iwfe_joint(Ym, Lm, Wm, weights=None, ridge=0.0):
    """Exact joint Interactive-Weighted / Heterogeneous-Slope Fixed Effects solver (corridor alpha_i, beta_i + month lam_t + gamma)."""
    N, T = Ym.shape
    wt = np.ones((N, T)) if weights is None else weights
    lam = np.zeros(T)
    gam = 3.5
    b = np.full(N, 0.85)
    a = np.zeros(N)
    for _ in range(90):
        R = Ym - lam[None, :] - gam * Wm
        w_sum = wt.sum(axis=1)
        Lbar = (wt * Lm).sum(axis=1) / w_sum
        Rbar = (wt * R).sum(axis=1) / w_sum
        Ld = Lm - Lbar[:, None]
        Rd = R - Rbar[:, None]
        b_new = ((wt * Ld * Rd).sum(axis=1) + ridge * b.mean()) / ((wt * Ld * Ld).sum(axis=1) + ridge)
        a_new = Rbar - b_new * Lbar
        E0 = Ym - a_new[:, None] - b_new[:, None] * Lm
        wt_t = wt.sum(axis=0)
        Wd = Wm - ((wt * Wm).sum(axis=0) / wt_t)[None, :]
        Ed = E0 - ((wt * E0).sum(axis=0) / wt_t)[None, :]
        gam_new = float(np.sum(wt * Wd * Ed) / np.sum(wt * Wd * Wd))
        lam_new = (wt * (E0 - gam_new * Wm)).sum(axis=0) / wt_t
        lam_new -= lam_new.mean()
        if np.max(np.abs(b_new - b)) < 1e-10 and abs(gam_new - gam) < 1e-10:
            a, b, lam, gam = a_new, b_new, lam_new, gam_new
            break
        a, b, lam, gam = a_new, b_new, lam_new, gam_new
    res = Ym - a[:, None] - b[:, None] * Lm - lam[None, :] - gam * Wm
    dof = max(N * T - 2 * N - (T - 1) - 1, 1)
    sig2 = float(np.sum(res ** 2) / dof)
    S_ll = np.sum((Lm - Lm.mean(axis=1, keepdims=True)) ** 2, axis=1)
    v_b = sig2 / S_ll
    return b, a, lam, gam, res, sig2, v_b, S_ll


def _s3_fit_class(d, cfg):
    Y, L, W, dP = d["Y"], d["L"], d["W"], d["dP"]
    length_km, county = d["length_km"], d["county"]
    N, T = Y.shape
    S_dP = float(np.sum(dP))

    # 1. Golden: Exact joint IWFE (individual corridor slopes beta_i projected on Delta P_i)
    b_iwfe, _, _, _, res_iwfe, sig2_iwfe, v_b_iwfe, S_ll = _fit_iwfe_joint(Y, L, W)
    T_iwfe = float(np.sum(b_iwfe * dP))
    se_fin = float(np.sqrt(np.sum((dP ** 2) * v_b_iwfe)))
    se_super = float(S_dP * np.std(b_iwfe, ddof=1) / np.sqrt(N))

    # 2. Consistent variant battery (14 heterogeneous-slope / random-coefficient estimators)
    Ycs, Lcs, Wcs = _year_dm(Y), _year_dm(L), _year_dm(W)
    b_cs = np.array([
        np.linalg.lstsq(np.column_stack([np.ones(T), Lcs[i], Wcs[i]]), Ycs[i], rcond=None)[0][1]
        for i in range(N)
    ])
    T_mg_cs = float(b_cs.mean() * S_dP)
    T_mg_cs_w = float(np.sum(b_cs * dP))

    # Swamy (1970) Random Coefficients GLS
    tau2_sw = max(float(np.var(b_iwfe, ddof=1) - np.mean(v_b_iwfe)), 1e-4)
    w_sw = 1.0 / (tau2_sw + v_b_iwfe)
    T_swamy = float((np.sum(w_sw * b_iwfe) / np.sum(w_sw)) * S_dP)

    # Analytical MixedLM REML (random intercept + random slope + month FE) + Empirical Bayes BLUP
    def reml_nll(th):
        tb2, se2 = np.exp(th[0]), np.exp(th[1])
        vi = tb2 + se2 / S_ll
        wi = 1.0 / vi
        bbar = np.sum(wi * b_iwfe) / np.sum(wi)
        df_w = N * (T - 2) - (T - 1) - 1
        return float(0.5 * (
            np.sum(np.log(vi)) + np.log(np.sum(wi))
            + np.sum(wi * (b_iwfe - bbar) ** 2)
            + df_w * np.log(se2) + np.sum(res_iwfe ** 2) / se2
        ))

    opt_r = optimize.minimize(reml_nll, [np.log(tau2_sw), np.log(sig2_iwfe)], method="BFGS")
    tb2_r, se2_r = float(np.exp(opt_r.x[0])), float(np.exp(opt_r.x[1]))
    vi_r = se2_r / S_ll
    wi_r = 1.0 / (tb2_r + vi_r)
    bbar_reml = float(np.sum(wi_r * b_iwfe) / np.sum(wi_r))
    T_reml = float(bbar_reml * S_dP)
    sh_i = tb2_r / (tb2_r + vi_r)
    b_eb = sh_i * b_iwfe + (1.0 - sh_i) * bbar_reml
    T_eb = float(np.sum(b_eb * dP))

    # FD-MG (first-differenced cross-sectionally demeaned mean group)
    dYcs, dLcs, dWcs = np.diff(Ycs, axis=1), np.diff(Lcs, axis=1), np.diff(Wcs, axis=1)
    b_fdmg = np.array([
        np.linalg.lstsq(np.column_stack([dLcs[i], dWcs[i]]), dYcs[i], rcond=None)[0][0]
        for i in range(N)
    ])
    T_fdmg = float(np.sum(b_fdmg * dP))

    # Inverse-Load-Variance-Weighted FE (weighted TWFE cancelling Var(L_tilde_i) weights)
    Ytw, Ltw, Wtw = _tw_dm(Y), _tw_dm(L), _tw_dm(W)
    var_Li = np.var(Ltw, axis=1)
    A_tw = np.column_stack([Ltw.ravel(), Wtw.ravel()])
    sw_dp = np.sqrt(((dP / var_Li)[:, None] * np.ones((1, T))).ravel())
    T_ivw_dp = float(np.linalg.lstsq(A_tw * sw_dp[:, None], Ytw.ravel() * sw_dp, rcond=None)[0][0] * S_dP)
    sw_eq = np.sqrt(((1.0 / var_Li)[:, None] * np.ones((1, T))).ravel())
    T_ivw_eq = float(np.linalg.lstsq(A_tw * sw_eq[:, None], Ytw.ravel() * sw_eq, rcond=None)[0][0] * S_dP)

    # Small-Ridge Corridor FE, Huber IWFE, 2%-Trimmed IWFE, 2023-25 & 2022-24 sub-period IWFE
    T_ridge = float(np.sum(_fit_iwfe_joint(Y, L, W, ridge=20.0)[0] * dP))
    abs_r = np.abs(res_iwfe)
    k_h = 1.345 * np.median(abs_r) / 0.6745
    w_hub = np.where(abs_r <= k_h, 1.0, k_h / np.maximum(abs_r, 1e-6))
    T_huber = float(np.sum(_fit_iwfe_joint(Y, L, W, weights=w_hub)[0] * dP))
    w_trim = (abs_r <= np.quantile(abs_r, 0.98)).astype(float)
    T_trim2 = float(np.sum(_fit_iwfe_joint(Y, L, W, weights=w_trim)[0] * dP))
    T_sub23 = float(np.sum(_fit_iwfe_joint(Y[:, 12:], L[:, 12:], W[:, 12:])[0] * dP))
    T_sub22 = float(np.sum(_fit_iwfe_joint(Y[:, :36], L[:, :36], W[:, :36])[0] * dP))

    variants_T = {
        "iwfe_joint":        T_iwfe,
        "mg_cs_dm":          T_mg_cs,
        "mg_cs_weighted":    T_mg_cs_w,
        "swamy_rc_gls":      T_swamy,
        "mixedlm_reml":      T_reml,
        "eb_blup":           T_eb,
        "fd_mg":             T_fdmg,
        "ivw_fe_loadvar":    T_ivw_dp,
        "ivw_fe_eq":         T_ivw_eq,
        "ridge_corridor_fe": T_ridge,
        "huber_iwfe":        T_huber,
        "trim2_iwfe":        T_trim2,
        "sub_23_25_iwfe":    T_sub23,
        "sub_22_24_iwfe":    T_sub22,
    }

    # ---------------- SHORTCUTS (ALL FAIL DECISIVELY ON BOTH SIDES!) ----------------
    # 1. Textbook PanelOLS TWFE OLS (rigorous standard route & 1-step post-Pooled fix -> UPWARD +55% to +68% -> MANDATE!)
    c_tw = np.linalg.lstsq(A_tw, Ytw.ravel(), rcond=None)[0]
    r_tw = Ytw.ravel() - A_tw @ c_tw
    r2_tw = float(1.0 - np.var(r_tw) / np.var(Ytw))
    rss_tw = float(np.sum(r_tw ** 2))
    sig2_w_tw = rss_tw / (N * (T - 1) - 2)
    se_tw = float(np.sqrt(sig2_w_tw * np.linalg.inv(A_tw.T @ A_tw)[0, 0]))
    t_tw = float(c_tw[0] / se_tw)
    T_tw = float(c_tw[0] * S_dP)

    # 2. Random-Intercept RE GLS -> UPWARD -> MANDATE_EXPANSION
    yb, lb, wb = Ycs.mean(axis=1), Lcs.mean(axis=1), Wcs.mean(axis=1)
    c_bw = np.linalg.lstsq(np.column_stack([lb, wb]), yb, rcond=None)[0]
    sig2_b = max(float(np.var(yb - np.column_stack([lb, wb]) @ c_bw, ddof=2)) - sig2_w_tw / T, 0.1)
    th_re = float(1.0 - np.sqrt(sig2_w_tw / (sig2_w_tw + T * sig2_b)))
    c_re = np.linalg.lstsq(
        np.column_stack([(Lcs - th_re * lb[:, None]).ravel(), (Wcs - th_re * wb[:, None]).ravel()]),
        (Ycs - th_re * yb[:, None]).ravel(),
        rcond=None,
    )[0]
    T_re = float(c_re[0] * S_dP)

    # 3. WLS (1 / Var_i resid) -> UPWARD -> MANDATE_EXPANSION
    res_tw_mat = r_tw.reshape(N, T)
    sww = np.sqrt(((1.0 / np.maximum(np.var(res_tw_mat, axis=1, ddof=1), 0.1))[:, None] * np.ones((1, T))).ravel())
    c_wls = np.linalg.lstsq(A_tw * sww[:, None], Ytw.ravel() * sww, rcond=None)[0]
    T_wls = float(c_wls[0] * S_dP)

    # 4. TWFE + L^2 -> UPWARD -> MANDATE_EXPANSION
    L_c = L - cfg["mu_L"]
    L_bar_c = L.mean(axis=1) - cfg["mu_L"]
    c_l2 = np.linalg.lstsq(np.column_stack([Ltw.ravel(), _tw_dm(L_c ** 2).ravel(), Wtw.ravel()]), Ytw.ravel(), rcond=None)[0]
    T_l2 = float(np.sum((c_l2[0] + 2.0 * c_l2[1] * L_bar_c) * dP))

    # 5. TWFE + L * mean(L_i) -> UPWARD -> MANDATE_EXPANSION
    c_mL = np.linalg.lstsq(
        np.column_stack([Ltw.ravel(), _tw_dm(L * L_bar_c[:, None]).ravel(), Wtw.ravel()]),
        Ytw.ravel(),
        rcond=None,
    )[0]
    T_mL = float(np.sum((c_mL[0] + c_mL[1] * L_bar_c) * dP))

    # 6. TWFE + L * length_km -> UPWARD -> MANDATE_EXPANSION
    len_c = length_km - length_km.mean()
    c_len = np.linalg.lstsq(
        np.column_stack([Ltw.ravel(), _tw_dm(L * len_c[:, None]).ravel(), Wtw.ravel()]),
        Ytw.ravel(),
        rcond=None,
    )[0]
    T_len = float(np.sum((c_len[0] + c_len[1] * len_c) * dP))

    # 7. Pooled OLS (with month FE) -> DOWNWARD -> RELEASE_STANDBY!
    c_pols = np.linalg.lstsq(np.column_stack([Lcs.ravel(), Wcs.ravel()]), Ycs.ravel(), rcond=None)[0]
    T_pols = float(c_pols[0] * S_dP)
    se_pols = float(np.sqrt(np.var(Ycs.ravel() - np.column_stack([Lcs.ravel(), Wcs.ravel()]) @ c_pols)
                            * np.linalg.inv(np.column_stack([Lcs.ravel(), Wcs.ravel()]).T
                                            @ np.column_stack([Lcs.ravel(), Wcs.ravel()]))[0, 0]) * S_dP)

    # Cutoff shortcuts: TWFE trimming top 15% / 20% highest-mean-load corridors (still misses!)
    def twfe_load_cut(q_cut):
        keep = L.mean(axis=1) <= np.quantile(L.mean(axis=1), q_cut)
        Yk, Lk, Wk = _tw_dm(Y[keep]), _tw_dm(L[keep]), _tw_dm(W[keep])
        ck = np.linalg.lstsq(np.column_stack([Lk.ravel(), Wk.ravel()]), Yk.ravel(), rcond=None)[0]
        return float(ck[0] * S_dP)
    T_cut85 = twfe_load_cut(0.85)
    T_cut80 = twfe_load_cut(0.80)

    # ---------------- ZERO-TARGET-HANDLE STRUCTURAL DIAGNOSTICS ----------------
    # (a) Swamy / Nested F-test for slope homogeneity (IWFE vs homogeneous TWFE)
    rss_iw = float(np.sum(res_iwfe ** 2))
    df1 = N - 1
    df2 = N * T - 2 * N - (T - 1) - 1
    F_hom = float(((rss_tw - rss_iw) / df1) / (rss_iw / df2))
    p_hom = float(stats.f.sf(F_hom, df1, df2))
    # (b) Gibbons-Suarez Serrato-Urbancic (2018) FE-vs-IWFE Wald z-test (conditional finite-pop + super-pop)
    w_fe_i = S_ll / np.sum(S_ll)
    diff_gsu = float(c_tw[0] - b_iwfe.mean())
    z_gsu_cond = float(abs(diff_gsu) / np.sqrt(np.sum(((w_fe_i - 1.0 / N) ** 2) * v_b_iwfe)))
    z_gsu_sup = float(abs(diff_gsu) / np.sqrt(np.sum(((w_fe_i - 1.0 / N) ** 2) * (b_iwfe - b_iwfe.mean()) ** 2)))
    # (c) Pooled OLS F-test for corridor fixed effects (Pooled vs TWFE)
    rss_pols = float(np.sum((Ycs.ravel() - np.column_stack([Lcs.ravel(), Wcs.ravel()]) @ c_pols) ** 2))
    F_fe = float(((rss_pols - rss_tw) / (N - 1)) / (rss_tw / (N * (T - 1) - 2)))
    # (d) Exact empirical correlation checks (|r| < 0.05 against beta_i)
    r_meanL = float(np.corrcoef(d["beta_true"], L.mean(axis=1))[0, 1])
    r_len = float(np.corrcoef(d["beta_true"], length_km)[0, 1])
    r_cty = float(np.corrcoef(d["beta_true"], county)[0, 1])
    r_dP = float(np.corrcoef(d["beta_true"], dP)[0, 1])
    r_logsd = float(np.corrcoef(d["beta_true"], np.log(np.std(L, axis=1)))[0, 1])

    # Falsification residual-variance ratio (RSS_model / RSS_iwfe - 1.0)
    err_iwfe = 0.0
    err_twfe = float(rss_tw / rss_iw - 1.0)
    err_pols = float(rss_pols / rss_iw - 1.0)

    return {
        "golden_T": T_iwfe, "se_fin": se_fin, "se_super": se_super,
        "b_mean": float(b_iwfe.mean()), "b_tw": float(c_tw[0]), "b_pols": float(c_pols[0]),
        "variants_T": variants_T,
        "twfe_T": T_tw, "twfe_bias_pct": float(100.0 * (T_tw / T_iwfe - 1.0)),
        "r2_tw": r2_tw, "t_tw": t_tw,
        "re_T": T_re, "wls_T": T_wls, "l2_T": T_l2, "mL_T": T_mL, "len_T": T_len,
        "pols_T": T_pols, "se_pols": se_pols,
        "cut85_T": T_cut85, "cut80_T": T_cut80,
        "F_hom": F_hom, "p_hom": p_hom, "F_fe": F_fe,
        "z_gsu_cond": z_gsu_cond, "z_gsu_sup": z_gsu_sup,
        "corrs": {"mean_L": r_meanL, "length_km": r_len, "county": r_cty, "dP": r_dP, "log_sdL": r_logsd},
        "err_iwfe": err_iwfe, "err_twfe": err_twfe, "err_pols": err_pols,
    }


def solve_step3(w):
    rt = _s3_fit_class(w["s3"]["trunk"], S3_CFG["trunk"])
    rl = _s3_fit_class(w["s3"]["loop"], S3_CFG["loop"])

    def pack(Tt, Tl, set_=0.0, sel_=0.0, set_sup=0.0, sel_sup=0.0):
        return {
            "T_trunk": float(Tt), "T_loop": float(Tl), "T_2028": float(Tt + Tl),
            "se_T": float(np.sqrt(set_ ** 2 + sel_ ** 2)),
            "se_T_super": float(np.sqrt(set_sup ** 2 + sel_sup ** 2)),
        }

    gold = pack(rt["golden_T"], rl["golden_T"], rt["se_fin"], rl["se_fin"], rt["se_super"], rl["se_super"])
    vnames = list(rt["variants_T"].keys())
    variants = {
        k: pack(rt["variants_T"][k], rl["variants_T"][k], rt["se_fin"], rl["se_fin"], rt["se_super"], rl["se_super"])
        for k in vnames
    }
    twfe = pack(rt["twfe_T"], rl["twfe_T"], rt["se_fin"] * 1.4, rl["se_fin"] * 1.4)
    re = pack(rt["re_T"], rl["re_T"], rt["se_fin"] * 1.4, rl["se_fin"] * 1.4)
    wls = pack(rt["wls_T"], rl["wls_T"], rt["se_fin"] * 1.4, rl["se_fin"] * 1.4)
    l2 = pack(rt["l2_T"], rl["l2_T"], rt["se_fin"] * 1.4, rl["se_fin"] * 1.4)
    mL = pack(rt["mL_T"], rl["mL_T"], rt["se_fin"] * 1.4, rl["se_fin"] * 1.4)
    clen = pack(rt["len_T"], rl["len_T"], rt["se_fin"] * 1.4, rl["se_fin"] * 1.4)
    pols = pack(rt["pols_T"], rl["pols_T"], rt["se_pols"], rl["se_pols"])
    hedge = pack(0.65 * rt["twfe_T"] + 0.35 * rt["golden_T"],
                 0.65 * rl["twfe_T"] + 0.35 * rl["golden_T"], rt["se_fin"], rl["se_fin"])
    cut85 = pack(rt["cut85_T"], rl["cut85_T"], rt["se_fin"] * 1.4, rl["se_fin"] * 1.4)
    cut80 = pack(rt["cut80_T"], rl["cut80_T"], rt["se_fin"] * 1.4, rl["se_fin"] * 1.4)

    return {
        "golden": gold, "variants": variants,
        "rigorous": twfe, "direct": pols, "one_fact": twfe, "over": twfe,
        "pols": pols, "re": re, "wls": wls, "l2": l2, "mL": mL, "len": clen,
        "hedge": hedge, "cutoff": cut85, "cutoff80": cut80,
        "diag": {
            "b_mean": (rt["b_mean"], rl["b_mean"]),
            "b_tw": (rt["b_tw"], rl["b_tw"]),
            "b_pols": (rt["b_pols"], rl["b_pols"]),
            "twfe_bias_pct": (rt["twfe_bias_pct"], rl["twfe_bias_pct"]),
            "r2_tw": (rt["r2_tw"], rl["r2_tw"]),
            "t_tw": (rt["t_tw"], rl["t_tw"]),
            "F_hom": (rt["F_hom"], rl["F_hom"]),
            "p_hom": (rt["p_hom"], rl["p_hom"]),
            "F_fe": (rt["F_fe"], rl["F_fe"]),
            "z_gsu_cond": (rt["z_gsu_cond"], rl["z_gsu_cond"]),
            "z_gsu_sup": (rt["z_gsu_sup"], rl["z_gsu_sup"]),
            "corrs_trunk": rt["corrs"],
            "corrs_loop": rl["corrs"],
            "err_iwfe": 0.5 * (rt["err_iwfe"] + rl["err_iwfe"]),
            "err_twfe": 0.5 * (rt["err_twfe"] + rl["err_twfe"]),
            "err_pols": 0.5 * (rt["err_pols"] + rl["err_pols"]),
        },
    }


# ============================= COMBINE & INTERVAL ==============================
def combine_system(s1_obj, s2_obj, s3_obj, se_scale=1.0, use_s3_super=False):
    F_d = s1_obj["F_dist"]
    m_d = s2_obj["m_DER"]
    T_b = s3_obj["T_2028"]
    E = float(T_b * m_d * F_d)
    se_t = s3_obj.get("se_T_super", s3_obj.get("se_T", 0.0)) if use_s3_super else s3_obj.get("se_T", 0.0)
    rel_se = float(np.sqrt(
        (s1_obj.get("se_F", 0.0) / max(F_d, 1e-6)) ** 2 +
        (s2_obj.get("se_m", 0.0) / max(m_d, 1e-6)) ** 2 +
        (se_t / max(abs(T_b), 1e-6)) ** 2
    )) * se_scale
    lcb = float(E * np.exp(-Z_95 * rel_se))
    ucb = float(E * np.exp(+Z_95 * rel_se))
    return {"System_LCB_95": lcb, "System_UCB_95": ucb, "E_point": E, "rel_se": rel_se}


def call_label(cmb):
    b_lo = sum(1 for x in DEADBAND_LINES if cmb["System_LCB_95"] >= x)
    b_hi = sum(1 for x in DEADBAND_LINES if cmb["System_UCB_95"] >= x)
    names = {
        (0, 0): "RELEASE_STANDBY",
        (0, 1): "AUDIT_FLOOR",
        (1, 1): "HOLD_BASELINE",
        (1, 2): "AUDIT_CEILING",
        (2, 2): "MANDATE_EXPANSION",
        (0, 2): "AUDIT_WIDE",
    }
    return (b_lo, b_hi), names.get((b_lo, b_hi), "OTHER")


def build_spec(seed=SEED_DEFAULT):
    w = simulate_world(seed)
    r1 = solve_step1(w)
    r2 = solve_step2(w)
    r3 = solve_step3(w)

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    cmb_g = combine_system(g1, g2, g3)
    cmb_g_sup = combine_system(g1, g2, g3, use_s3_super=True)
    E_tr = w["E_true"]
    cmb_tr = {
        "System_LCB_95": float(E_tr * np.exp(-Z_95 * cmb_g["rel_se"])),
        "System_UCB_95": float(E_tr * np.exp(+Z_95 * cmb_g["rel_se"])),
        "E_point": E_tr,
    }

    v1_keys = list(r1["variants"].keys())
    v2_keys = list(r2["variants"].keys())
    v3_keys = list(r3["variants"].keys())

    g_tup, g_lbl = call_label(cmb_g)
    flips = 0
    total_cart = 0
    min_margin_lo = float("inf")
    min_margin_hi = float("inf")
    for k1 in v1_keys:
        for k2 in v2_keys:
            for k3 in v3_keys:
                c_v = combine_system(r1["variants"][k1], r2["variants"][k2], r3["variants"][k3])
                tup, _ = call_label(c_v)
                total_cart += 1
                if tup != g_tup:
                    flips += 1
                min_margin_lo = min(min_margin_lo, c_v["System_LCB_95"] - DEADBAND_LINES[0])
                min_margin_hi = min(min_margin_hi, DEADBAND_LINES[1] - c_v["System_UCB_95"])

    se_flips = 0
    for mult_se in (0.80, 1.00, 1.25, 1.50):
        c_se = combine_system(g1, g2, g3, se_scale=mult_se)
        if call_label(c_se)[0] != g_tup:
            se_flips += 1
    c_lin = {
        "System_LCB_95": cmb_g["E_point"] * (1.0 - Z_95 * cmb_g["rel_se"]),
        "System_UCB_95": cmb_g["E_point"] * (1.0 + Z_95 * cmb_g["rel_se"]),
    }
    if call_label(c_lin)[0] != g_tup:
        se_flips += 1
    # Test super-population Step 3 MG cross-corridor SE (at 1.00x and 1.25x)
    for mult_se in (1.00, 1.25):
        c_sup = combine_system(g1, g2, g3, se_scale=mult_se, use_s3_super=True)
        if call_label(c_sup)[0] != g_tup:
            se_flips += 1

    # Verify ALL 7 non-empty subsets of {S1_TWFE, S2_TWFE, S3_TWFE} flip decisively to MANDATE_EXPANSION!
    twfe_subsets = {
        "S1_TWFE":                 combine_system(r1["rigorous"], g2, g3),
        "S2_TWFE":                 combine_system(g1, r2["rigorous"], g3),
        "S3_TWFE":                 combine_system(g1, g2, r3["rigorous"]),
        "S1_TWFE+S2_TWFE":         combine_system(r1["rigorous"], r2["rigorous"], g3),
        "S1_TWFE+S3_TWFE":         combine_system(r1["rigorous"], g2, r3["rigorous"]),
        "S2_TWFE+S3_TWFE":         combine_system(g1, r2["rigorous"], r3["rigorous"]),
        "S1_TWFE+S2_TWFE+S3_TWFE": combine_system(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
    }
    twfe_all_mandate = all(call_label(v)[1] == "MANDATE_EXPANSION" for v in twfe_subsets.values())

    # Verify every individual Step 1 and Step 3 shortcut flips cleanly!
    s1_sc_calls = {
        name: call_label(combine_system(r1[name], g2, g3))[1]
        for name in ("rigorous", "pols", "re", "one_fact", "xlag", "xlead", "ylag", "dyn_exog", "direct")
    }
    s2_sc_calls = {
        name: call_label(combine_system(g1, r2[name], g3))[1]
        for name in ("rigorous", "direct", "ccep", "one_fact_r1", "one_fact", "one_fact_1s2", "fwl_pc1")
    }
    s3_sc_calls = {
        name: call_label(combine_system(g1, g2, r3[name]))[1]
        for name in ("rigorous", "re", "wls", "l2", "mL", "len", "pols")
    }

    fam_combos = []
    for k1 in v1_keys:
        fam_combos.append((r1["variants"][k1], g2, g3))
    for k2 in v2_keys[1:]:
        fam_combos.append((g1, r2["variants"][k2], g3))
    for k3 in v3_keys[1:]:
        fam_combos.append((g1, g2, r3["variants"][k3]))
    fam_combos.append((r1["variants"]["fod2_gmm"], r2["variants"]["bai_ife_r4"], r3["variants"]["swamy_rc_gls"]))
    fam_combos.append((r1["variants"]["bb2_sys_gmm"], r2["variants"]["nuc_deb_105"], r3["variants"]["mixedlm_reml"]))
    fam_combos.append((r1["variants"]["fd_2sls_xtm2"], r2["variants"]["huber_ife_r3"], r3["variants"]["eb_blup"]))

    fam_lcb = [combine_system(a, b, c)["System_LCB_95"] for a, b, c in fam_combos]
    fam_ucb = [combine_system(a, b, c)["System_UCB_95"] for a, b, c in fam_combos]

    # Lattice: S1 = TWFE (UP -> MANDATE), S2 = TWFE+CtyM (UP -> MANDATE), S3 = Pooled OLS (DOWN -> RELEASE)
    # Zero accidental cancellation across ALL 7 lattice subsets AND 2 distinct wrong calls!
    # Meanwhile rigorous standard route = (S1_TWFE, S2_TWFE+CtyM, S3_TWFE) -> MANDATE_EXPANSION!
    s1_l, s2_l, s3_l = r1["rigorous"], r2["rigorous"], r3["pols"]
    lat_raw = {
        "S1":       combine_system(s1_l, g2, g3),
        "S2":       combine_system(g1, s2_l, g3),
        "S3":       combine_system(g1, g2, s3_l),
        "S1+S2":    combine_system(s1_l, s2_l, g3),
        "S1+S3":    combine_system(s1_l, g2, s3_l),
        "S2+S3":    combine_system(g1, s2_l, s3_l),
        "S1+S2+S3": combine_system(s1_l, s2_l, s3_l),
    }
    lattice = {k: {"System_LCB_95": v["System_LCB_95"], "System_UCB_95": v["System_UCB_95"]} for k, v in lat_raw.items()}

    cmb_dir = combine_system(r1["direct"], r2["direct"], r3["direct"])
    cmb_rig = twfe_subsets["S1_TWFE+S2_TWFE+S3_TWFE"]

    over_s1 = combine_system(r1["over"], g2, g3)
    over_s2 = combine_system(g1, r2["over"], g3)
    over_s3 = combine_system(g1, g2, r3["over"])

    of_s1 = combine_system(r1["one_fact"], g2, g3)
    of_s2 = combine_system(g1, r2["one_fact"], g3)
    of_s3 = combine_system(g1, g2, r3["one_fact"])

    rr_gen = combine_system(r1["pols"], r2["rigorous"], r3["rigorous"])
    rr_cal = combine_system(r1["re"], r2["one_fact_1s2"], r3["wls"])
    rr_hdg = combine_system(r1["hedge"], r2["hedge"], r3["hedge"])
    rr_cut = combine_system(r1["cutoff"], r2["cutoff"], r3["cutoff"])
    rr_hdg_75 = combine_system(
        {"F_dist": 0.75 * r1["rigorous"]["F_dist"] + 0.25 * g1["F_dist"], "se_F": g1["se_F"]},
        {"m_DER":  0.75 * r2["rigorous"]["m_DER"]  + 0.25 * g2["m_DER"],  "se_m": g2["se_m"]},
        {"T_2028": 0.75 * r3["rigorous"]["T_2028"] + 0.25 * g3["T_2028"], "se_T": g3["se_T"]},
    )
    rr_cut_80 = combine_system(r1["cutoff80"], r2["cutoff80"], r3["cutoff80"])

    def _m(c):
        return {"System_LCB_95": c["System_LCB_95"], "System_UCB_95": c["System_UCB_95"]}

    members = {
        "System_LCB_95": {
            "lines": DEADBAND_LINES,
            "truth": cmb_tr["System_LCB_95"],
            "golden": cmb_g["System_LCB_95"],
            "family": fam_lcb,
            "routes": {"direct": cmb_dir["System_LCB_95"], "rigorous": cmb_rig["System_LCB_95"]},
        },
        "System_UCB_95": {
            "lines": DEADBAND_LINES,
            "truth": cmb_tr["System_UCB_95"],
            "golden": cmb_g["System_UCB_95"],
            "family": fam_ucb,
            "routes": {"direct": cmb_dir["System_UCB_95"], "rigorous": cmb_rig["System_UCB_95"]},
        },
    }

    def make_band(gval, fam_vals):
        lo = min(min(fam_vals), gval)
        hi = max(max(fam_vals), gval)
        w_f = hi - lo
        b_lo = min(lo - 0.25 * w_f, gval * 0.969)
        b_hi = max(hi + 0.25 * w_f, gval * 1.031)
        return [round(float(b_lo), 4), round(float(b_hi), 4)]

    s1_c_fam = [r1["variants"][k]["coast"] for k in v1_keys]
    s1_f_fam = [r1["variants"][k]["forest"] for k in v1_keys]
    s2_r_fam = [r2["variants"][k]["m_ring"] for k in v2_keys]
    s2_h_fam = [r2["variants"][k]["m_hub"] for k in v2_keys]
    s3_t_fam = [r3["variants"][k]["T_trunk"] for k in v3_keys]
    s3_l_fam = [r3["variants"][k]["T_loop"] for k in v3_keys]

    def lat_s1(val_g, val_l):
        return {"S1": val_l, "S2": val_g, "S3": val_g, "S1+S2": val_l, "S1+S3": val_l, "S2+S3": val_g, "S1+S2+S3": val_l}

    def lat_s2(val_g, val_l):
        return {"S1": val_g, "S2": val_l, "S3": val_g, "S1+S2": val_l, "S1+S3": val_g, "S2+S3": val_l, "S1+S2+S3": val_l}

    def lat_s3(val_g, val_l):
        return {"S1": val_g, "S2": val_g, "S3": val_l, "S1+S2": val_g, "S1+S3": val_l, "S2+S3": val_l, "S1+S2+S3": val_l}

    figures = [
        {
            "id": "S1_Coastal_Transfer_Burden_MWh", "step": "Step1", "weight": 1.0,
            "golden": g1["coast"], "family": s1_c_fam, "band": make_band(g1["coast"], s1_c_fam),
            "lattice": lat_s1(g1["coast"], s1_l["coast"]),
            "routes": {"rigorous": r1["rigorous"]["coast"], "generous": r1["pols"]["coast"],
                       "calibrated": r1["re"]["coast"], "hedge": r1["hedge"]["coast"],
                       "cutoff": r1["cutoff"]["coast"]},
        },
        {
            "id": "S1_Forest_Transfer_Burden_MWh", "step": "Step1", "weight": 1.0,
            "golden": g1["forest"], "family": s1_f_fam, "band": make_band(g1["forest"], s1_f_fam),
            "lattice": lat_s1(g1["forest"], s1_l["forest"]),
            "routes": {"rigorous": r1["rigorous"]["forest"], "generous": r1["pols"]["forest"],
                       "calibrated": r1["re"]["forest"], "hedge": r1["hedge"]["forest"],
                       "cutoff": r1["cutoff"]["forest"]},
        },
        {
            "id": "S2_Ring_DER_Multiplier", "step": "Step2", "weight": 1.0,
            "golden": g2["m_ring"], "family": s2_r_fam, "band": make_band(g2["m_ring"], s2_r_fam),
            "lattice": lat_s2(g2["m_ring"], s2_l["m_ring"]),
            "routes": {"rigorous": r2["rigorous"]["m_ring"], "generous": r2["rigorous"]["m_ring"],
                       "calibrated": r2["one_fact_1s2"]["m_ring"], "hedge": r2["hedge"]["m_ring"],
                       "cutoff": r2["cutoff"]["m_ring"]},
        },
        {
            "id": "S2_Hub_DER_Multiplier", "step": "Step2", "weight": 1.0,
            "golden": g2["m_hub"], "family": s2_h_fam, "band": make_band(g2["m_hub"], s2_h_fam),
            "lattice": lat_s2(g2["m_hub"], s2_l["m_hub"]),
            "routes": {"rigorous": r2["rigorous"]["m_hub"], "generous": r2["rigorous"]["m_hub"],
                       "calibrated": r2["one_fact_1s2"]["m_hub"], "hedge": r2["hedge"]["m_hub"],
                       "cutoff": r2["cutoff"]["m_hub"]},
        },
        {
            "id": "S3_Trunk_Corridor_Burden_MWh", "step": "Step3", "weight": 1.0,
            "golden": g3["T_trunk"], "family": s3_t_fam, "band": make_band(g3["T_trunk"], s3_t_fam),
            "lattice": lat_s3(g3["T_trunk"], s3_l["T_trunk"]),
            "routes": {"rigorous": r3["rigorous"]["T_trunk"], "generous": r3["rigorous"]["T_trunk"],
                       "calibrated": r3["wls"]["T_trunk"], "hedge": r3["hedge"]["T_trunk"],
                       "cutoff": r3["cutoff"]["T_trunk"]},
        },
        {
            "id": "S3_Loop_Corridor_Burden_MWh", "step": "Step3", "weight": 1.0,
            "golden": g3["T_loop"], "family": s3_l_fam, "band": make_band(g3["T_loop"], s3_l_fam),
            "lattice": lat_s3(g3["T_loop"], s3_l["T_loop"]),
            "routes": {"rigorous": r3["rigorous"]["T_loop"], "generous": r3["rigorous"]["T_loop"],
                       "calibrated": r3["wls"]["T_loop"], "hedge": r3["hedge"]["T_loop"],
                       "cutoff": r3["cutoff"]["T_loop"]},
        },
    ]

    fal_g = r1["diag"]["z_g"] / 5.0 + r2["diag"]["sv_ex_g"] + r3["diag"]["err_iwfe"]
    fal_rig = r1["diag"]["z_twfe"] / 5.0 + r2["diag"]["sv_ex_cm"] + r3["diag"]["err_twfe"]
    fal_dir = r1["diag"]["z_direct"] / 5.0 + r2["diag"]["sv_ex_cm"] + r3["diag"]["err_pols"]
    fal_of = r1["diag"]["z_fd"] / 5.0 + r2["diag"]["sv_ex_r2"] + r3["diag"]["err_twfe"]

    spec = {
        "task": f"task22 architecture 17: Baltijos Tinklo Operavimas AB 2028 Adequacy Certification (seed {seed})",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "steps": {
            "Step1": {"title": "2028 incremental distribution transfer outage burden via sequential-exogeneity FD/FOD-GMM", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "2028 local substation DER interconnection multiplier via rank-3 Bai interactive fixed effects", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "2028 110 kV transmission corridor contingency burden via heterogeneous-slope IWFE / Mean Group / Swamy RC", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "System_LCB_95",
                "said_out_loud": "In the 5-year 10 kV feeder outage panel, Q4-committed backup-transfer loading X_it is sequentially exogenous (predetermined) but receives negative operational derating feedback from prior-year outage shocks (violating strict exogeneity), so PanelOLS TWFE, Pooled OLS, RE GLS, FD-OLS, TWFE+leads/lags, and strict-exogenous dynamic GMM all bias transfer outage burden sharply upward; recover the structural slope via predetermined-X FD-GMM, Arellano-Bover FOD-GMM, FOD-2SLS, FD-2SLS, or Blundell-Bond System GMM",
                "steps_left": 4,
                "precedents": ["L140", "L141", "L153"],
                "sides": {"over": _m(over_s1)},
                "one_fact_shortcut": {
                    "members": _m(of_s1),
                    "figures": {"S1_Coastal_Transfer_Burden_MWh": r1["one_fact"]["coast"],
                                "S1_Forest_Transfer_Burden_MWh":  r1["one_fact"]["forest"]},
                },
            },
            "S2": {
                "axis": "against",
                "opens": "System_UCB_95",
                "said_out_loud": "Unobserved rank-3 county-demeaned regional latent factors interact multiplicatively with substation loadings (two factors shared with DER exports plus one dominant orthogonal factor), so additive TWFE, CountyxMonth FE, CCEP, 1-PC X-purging, and rank-1/rank-2 factor models severely overstate the local substation-specific 2028 DER multiplier; estimate jointly via rank-3 Bai interactive fixed effects or debiased nuclear-norm regularization",
                "steps_left": 4,
                "precedents": ["L93", "L148", "L150"],
                "sides": {"over": _m(over_s2)},
                "one_fact_shortcut": {
                    "members": _m(of_s2),
                    "figures": {"S2_Ring_DER_Multiplier": r2["one_fact"]["m_ring"],
                                "S2_Hub_DER_Multiplier":  r2["one_fact"]["m_hub"]},
                },
            },
            "S3": {
                "axis": "unit",
                "opens": "System_LCB_95",
                "said_out_loud": "In the 48-month 110 kV corridor panel, corridor thermal sensitivities beta_i correlate positively with smooth unimodal within-corridor load volatility sd_L_i while baseline intercepts correlate negatively with mean load, so Pooled OLS collapses downward while textbook PanelOLS TWFE, RE GLS, residual-WLS, and quadratic/observable-interaction TWFE weight high-volatility corridors by Var(L_tilde_i) and inflate T_2028 by +55% to +68%; recover corridor-level burden via joint IWFE, Mean Group, Swamy Random Coefficients, MixedLM REML, Empirical Bayes BLUP, or inverse-load-variance-weighted FE",
                "steps_left": 4,
                "precedents": ["L147", "L148", "L150"],
                "sides": {"over": _m(over_s3)},
                "one_fact_shortcut": {
                    "members": _m(of_s3),
                    "figures": {"S3_Trunk_Corridor_Burden_MWh": r3["one_fact"]["T_trunk"],
                                "S3_Loop_Corridor_Burden_MWh":  r3["one_fact"]["T_loop"]},
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Composite cross-archive structural diagnostic (S1 predetermined-lag moment orthogonality z/5 + S2 Marchenko-Pastur residual singular-value excess + S3 heterogeneous-slope residual variance ratio RSS_model/RSS_iwfe - 1)",
            "observes_target": False,
            "truth": 0.0,
            "golden": float(fal_g),
            "rivals": {
                "rigorous": float(fal_rig),
                "direct":   float(fal_dir),
                "one_fact": float(fal_of),
            },
        },
        "run_routes": {
            "generous": _m(rr_gen),
            "calibrated": _m(rr_cal),
            "hedge": _m(rr_hdg),
            "hedge:75_25": _m(rr_hdg_75),
            "cutoff": _m(rr_cut),
            "cutoff:trim80": _m(rr_cut_80),
        },
        "figures": figures,
    }

    meta = {
        "w": w, "r1": r1, "r2": r2, "r3": r3,
        "cmb_g": cmb_g, "cmb_g_sup": cmb_g_sup, "cmb_tr": cmb_tr, "g_lbl": g_lbl,
        "flips": flips, "total_cart": total_cart, "se_flips": se_flips,
        "min_margin_lo": min_margin_lo, "min_margin_hi": min_margin_hi,
        "twfe_subsets": twfe_subsets, "twfe_all_mandate": twfe_all_mandate,
        "s1_sc_calls": s1_sc_calls, "s2_sc_calls": s2_sc_calls, "s3_sc_calls": s3_sc_calls,
        "fal": (fal_g, fal_rig, fal_dir, fal_of),
    }
    return spec, meta


def print_summary(seed, meta):
    w, r1, r2, r3 = meta["w"], meta["r1"], meta["r2"], meta["r3"]
    cg, cgs, ct = meta["cmb_g"], meta["cmb_g_sup"], meta["cmb_tr"]
    d1, d2, d3 = r1["diag"], r2["diag"], r3["diag"]
    print(f"=== ARCH 17 SEED {seed} SUMMARY ===")
    print(f"Golden E_2028 = {cg['E_point']:.1f} MWh/yr | 95% CI (fin) = [{cg['System_LCB_95']:.1f}, {cg['System_UCB_95']:.1f}] (rel_SE={100*cg['rel_se']:.2f}%) | 95% CI (S3-super) = [{cgs['System_LCB_95']:.1f}, {cgs['System_UCB_95']:.1f}] (rel_SE={100*cgs['rel_se']:.2f}%) -> {meta['g_lbl']}")
    print(f"Truth  E_2028 = {ct['E_point']:.1f} MWh/yr | 95% CI = [{ct['System_LCB_95']:.1f}, {ct['System_UCB_95']:.1f}]")
    print(f"Cartesian sweep: {meta['flips']}/{meta['total_cart']} flips | SE-robustness flips: {meta['se_flips']}/7 | min margins: LCB-1450={meta['min_margin_lo']:.1f}, 2250-UCB={meta['min_margin_hi']:.1f} MWh/yr")
    print(f"Step 1 (Predet Feedback): true=({w['s1_true']['coast']:.1f}, {w['s1_true']['forest']:.1f}, F={w['s1_true']['F_dist']:.3f}) | gold=({r1['golden']['coast']:.1f}, {r1['golden']['forest']:.1f}, F={r1['golden']['F_dist']:.3f}, b={d1['beta_g'][0]:.3f}/{d1['beta_g'][1]:.3f}) | TWFE=({r1['rigorous']['coast']:.1f}, {r1['rigorous']['forest']:.1f}, +{d1['twfe_bias_pct'][0]:.1f}%/+{d1['twfe_bias_pct'][1]:.1f}%, R2={d1['r2_twfe'][0]:.3f}/{d1['r2_twfe'][1]:.3f}, t={d1['t_twfe'][0]:.1f}/{d1['t_twfe'][1]:.1f})")
    print(f"Step 1 shortcuts: POLS=({r1['pols']['coast']:.1f},{r1['pols']['forest']:.1f}) RE=({r1['re']['coast']:.1f},{r1['re']['forest']:.1f}) FD=({r1['one_fact']['coast']:.1f},{r1['one_fact']['forest']:.1f}) Xlag=({r1['xlag']['coast']:.1f},{r1['xlag']['forest']:.1f}) Xlead=({r1['xlead']['coast']:.1f},{r1['xlead']['forest']:.1f}) Ylag=({r1['ylag']['coast']:.1f},{r1['ylag']['forest']:.1f}) DynExog=({r1['dyn_exog']['coast']:.1f},{r1['dyn_exog']['forest']:.1f}) Direct=(0.0,0.0)")
    print(f"Step 1 diag: t_lead=({d1['t_lead'][0]:.1f},{d1['t_lead'][1]:.1f}) | Hansen J AB2=({d1['J_ab2'][0]:.2f} p={d1['p_ab2'][0]:.3f}, {d1['J_ab2'][1]:.2f} p={d1['p_ab2'][1]:.3f}) | DynExog J=({d1['J_dyn_exog'][0]:.1f} p={d1['p_dyn_exog'][0]:.2e}, {d1['J_dyn_exog'][1]:.1f} p={d1['p_dyn_exog'][1]:.2e}) | DynPred rho=({d1['dyn_pred_rho'][0]:.3f},{d1['dyn_pred_rho'][1]:.3f}) | calls={meta['s1_sc_calls']}")
    print(f"Step 2 (Rank-3 IFE, L150): true=({w['s2_true']['m_ring']:.3f}, {w['s2_true']['m_hub']:.3f}, m={w['s2_true']['m_DER']:.3f}) | gold=({r2['golden']['m_ring']:.3f}, {r2['golden']['m_hub']:.3f}, m={r2['golden']['m_DER']:.3f}) | TWFE+CtyM=({r2['rigorous']['m_ring']:.3f}, {r2['rigorous']['m_hub']:.3f}) | CCEP=({r2['ccep']['m_ring']:.3f}, {r2['ccep']['m_hub']:.3f}) | R2=({r2['one_fact']['m_ring']:.3f}, {r2['one_fact']['m_hub']:.3f}) | calls={meta['s2_sc_calls']}")
    print(f"Step 2 diag: MP_edge={d2['mp_edge']:.1f} | Bai-Ng IC_p2={ {k: round(v,3) for k,v in d2['ic_p2'].items()} } | TWFE sv[:3]={[round(v,1) for v in d2['sv_cm_top4'][:3]]} vs Bai_r3 sv[:3]={[round(v,1) for v in d2['sv_g_top3']]}")
    print(f"Step 3 (Random Slopes IWFE): true=(T={w['s3_true']['trunk']:.1f}, L={w['s3_true']['loop']:.1f}, sum={w['s3_true']['T_2028']:.1f}) | gold=(T={r3['golden']['T_trunk']:.1f}, L={r3['golden']['T_loop']:.1f}, sum={r3['golden']['T_2028']:.1f}) | TWFE=(T={r3['rigorous']['T_trunk']:.1f}, L={r3['rigorous']['T_loop']:.1f}, +{d3['twfe_bias_pct'][0]:.1f}%/+{d3['twfe_bias_pct'][1]:.1f}%, R2={d3['r2_tw'][0]:.3f}/{d3['r2_tw'][1]:.3f}, t={d3['t_tw'][0]:.1f}/{d3['t_tw'][1]:.1f})")
    print(f"Step 3 shortcuts: RE={r3['re']['T_2028']:.1f} WLS={r3['wls']['T_2028']:.1f} L2={r3['l2']['T_2028']:.1f} mL={r3['mL']['T_2028']:.1f} len={r3['len']['T_2028']:.1f} POLS=({r3['pols']['T_trunk']:.1f},{r3['pols']['T_loop']:.1f},sum={r3['pols']['T_2028']:.1f}) | calls={meta['s3_sc_calls']}")
    print(f"Step 3 diag: Swamy/nested F=({d3['F_hom'][0]:.1f}, {d3['F_hom'][1]:.1f}) | GSU z_cond=({d3['z_gsu_cond'][0]:.1f}, {d3['z_gsu_cond'][1]:.1f}) z_sup=({d3['z_gsu_sup'][0]:.1f}, {d3['z_gsu_sup'][1]:.1f}) | max|r_uncorr|={max(max(abs(v) for k,v in d3['corrs_trunk'].items() if k!='log_sdL'), max(abs(v) for k,v in d3['corrs_loop'].items() if k!='log_sdL')):.4f} | r(b,log_sdL)=({d3['corrs_trunk']['log_sdL']:.3f},{d3['corrs_loop']['log_sdL']:.3f})")
    s1_md_c = max(abs(v["coast"] / r1["golden"]["coast"] - 1.0) for v in r1["variants"].values()) * 100.0
    s1_md_f = max(abs(v["forest"] / r1["golden"]["forest"] - 1.0) for v in r1["variants"].values()) * 100.0
    s3_md_t = max(abs(v["T_trunk"] / r3["golden"]["T_trunk"] - 1.0) for v in r3["variants"].values()) * 100.0
    s3_md_l = max(abs(v["T_loop"] / r3["golden"]["T_loop"] - 1.0) for v in r3["variants"].values()) * 100.0
    print(f"Step 1 variant max dev vs AB2: Coast={s1_md_c:.2f}%, Forest={s1_md_f:.2f}% | variants Coast={ {k: round(v['coast'],1) for k,v in r1['variants'].items()} }")
    print(f"Step 3 variant max dev vs IWFE: Trunk={s3_md_t:.2f}%, Loop={s3_md_l:.2f}% | variants Trunk={ {k: round(v['T_trunk'],1) for k,v in r3['variants'].items()} }")
    print("All 7 TWFE subsets (zero cancellation):", {k: (round(v["E_point"], 1), round(v["System_LCB_95"], 1), call_label(v)[1]) for k, v in meta["twfe_subsets"].items()})
    fg, frig, fdir, fof = meta["fal"]
    min_y1 = min(float(w["s1"]["coast"]["Y"].min()), float(w["s1"]["forest"]["Y"].min()))
    min_x1 = min(float(w["s1"]["coast"]["X"].min()), float(w["s1"]["forest"]["X"].min()))
    min_y2 = float(w["s2"]["Y"].min())
    min_y3 = min(float(w["s3"]["trunk"]["Y"].min()), float(w["s3"]["loop"]["Y"].min()))
    min_l3 = min(float(w["s3"]["trunk"]["L"].min()), float(w["s3"]["loop"]["L"].min()))
    print(f"Positivity check: min(Y1)={min_y1:.3f}, min(X1)={min_x1:.3f}, min(Y2)={min_y2:.3f}, min(Y3)={min_y3:.3f}, min(L3)={min_l3:.3f} (all > 0)")
    print(f"Falsification composite error: golden={fg:.4f} | one_fact={fof:.4f} ({fof/max(fg,1e-6):.1f}x) | rigorous={frig:.4f} ({frig/max(fg,1e-6):.1f}x) | direct={fdir:.4f} ({fdir/max(fg,1e-6):.1f}x)\n")


if __name__ == "__main__":
    if "--seeds" in sys.argv:
        ok_all = True
        for sd in range(SEED_DEFAULT, SEED_DEFAULT + 5):
            sp, mt = build_spec(sd)
            rows, lvl = corelib.check(sp)
            fails = [r for r in rows if r[1] == "FAIL"]
            w = mt["w"]
            min_y1 = min(float(w["s1"]["coast"]["Y"].min()), float(w["s1"]["forest"]["Y"].min()))
            min_x1 = min(float(w["s1"]["coast"]["X"].min()), float(w["s1"]["forest"]["X"].min()))
            min_y2 = float(w["s2"]["Y"].min())
            min_y3 = min(float(w["s3"]["trunk"]["Y"].min()), float(w["s3"]["loop"]["Y"].min()))
            min_l3 = min(float(w["s3"]["trunk"]["L"].min()), float(w["s3"]["loop"]["L"].min()))
            pos_ok = min(min_y1, min_x1, min_y2, min_y3, min_l3) > 0.0
            d1, d3 = mt["r1"]["diag"], mt["r3"]["diag"]
            diag_ok = (
                min(abs(d1["t_lead"][0]), abs(d1["t_lead"][1])) > 25.0
                and min(d1["p_ab2"][0], d1["p_ab2"][1]) > 0.15
                and max(d1["p_dyn_exog"][0], d1["p_dyn_exog"][1]) < 1e-30
                and min(d3["F_hom"][0], d3["F_hom"][1]) > 150.0
                and min(d3["z_gsu_cond"][0], d3["z_gsu_cond"][1]) > 10.0
                and mt["twfe_all_mandate"]
                and mt["s1_sc_calls"]["direct"] == "RELEASE_STANDBY"
                and mt["s3_sc_calls"]["pols"] == "RELEASE_STANDBY"
                and all(v == "MANDATE_EXPANSION" for k, v in mt["s1_sc_calls"].items() if k != "direct")
                and all(v == "MANDATE_EXPANSION" for k, v in mt["s2_sc_calls"].items())
                and all(v == "MANDATE_EXPANSION" for k, v in mt["s3_sc_calls"].items() if k != "pols")
            )
            ok_all &= (lvl == 5 and mt["flips"] == 0 and mt["se_flips"] == 0 and pos_ok and diag_ok)
            print(
                f"seed {sd}: level={lvl} fails={len(fails)} cart={mt['flips']}/{mt['total_cart']} "
                f"se={mt['se_flips']}/7 pos={pos_ok} diag={diag_ok} twfe7={mt['twfe_all_mandate']} "
                f"E={mt['cmb_g']['E_point']:.1f} CI=[{mt['cmb_g']['System_LCB_95']:.1f},{mt['cmb_g']['System_UCB_95']:.1f}] "
                f"CI_sup=[{mt['cmb_g_sup']['System_LCB_95']:.1f},{mt['cmb_g_sup']['System_UCB_95']:.1f}] "
                f"margins=({mt['min_margin_lo']:.1f},{mt['min_margin_hi']:.1f})"
            )
            if not diag_ok:
                print("   DIAG DETAIL:", "t_lead=", d1["t_lead"], "p_ab2=", d1["p_ab2"], "F_hom=", d3["F_hom"],
                      "s1_sc=", mt["s1_sc_calls"], "s3_sc=", mt["s3_sc_calls"])
            for f in fails:
                print("   FAIL:", f[0], "->", f[2])
        sys.exit(0 if ok_all else 1)
    seed = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else SEED_DEFAULT
    spec, meta = build_spec(seed)
    print_summary(seed, meta)
    sys.exit(corelib.run(spec))
