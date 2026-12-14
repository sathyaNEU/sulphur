#!/usr/bin/env python3
"""task22 Architecture 16 core proof: Baltijos Tinklo Operavimas AB (Lithuania, EUR)
FY2028 System-Wide Grid Reliability Adequacy Certification (BTO-REL-2028-09).

Combination structure: single_figure_and_uncertainty_bound (act_if_interval_clears_line)
Three independent all-hard virgin econometric/statistical steps (25 / 25 / 25 + 15 REC + 10 IF = 100.0):
  Step 1 (S1, dynamic_panel_nickell_bias, axis=when, FROZEN from Arch 15):
    Short-panel (T=5, N=2,400 feeders: 1,200 Baltic Coastal + 1,200 Inland Forest) AR(1) post-storm
    outage persistence and annualized 2026-2028 carryover from the documented Dec 2025 excess outage
    shock -> F_carry. Within-FE OLS suffers Nickell bias (~0.42 vs 0.68/0.62); FD-OLS collapses;
    Pooled OLS overshoots; static-FE AR(1)-error MLE violates Sargan-Hendry COMFAC. Recovered by
    Arellano-Bond/Blundell-Bond GMM, Anderson-Hsiao IV, Kiviet bias-corrected LSDV, FOD-GMM, and IRF.
  Step 2 (S2, interactive_fixed_effects_factor_bias, axis=against, FROZEN from Arch 15):
    Monthly primary-substation panel (N=160: 80 Industrial-Ring + 80 Regional-Hub across 8 counties,
    T=48 months rolled from 30,720 calendar-aligned weekly records) with rank-3 county-demeaned
    unobserved interactive factors (Factor 1 dominant orthogonal to DER; Factors 2 and 3 both
    correlated with regional DER swings) -> 2028 local substation-specific interconnection multiplier
    m_DER (explicitly defined in business terms as local substation-specific interconnection additions
    holding shared cross-substation swings fixed, not system-wide export swings). Additive TWFE +
    CountyxMonth FE, Pesaran CCEP, rank-1 IFE, rank-2 IFE, 1-PC X-purging, and 1-shot 3-PC PCA all
    overstate m_DER and flip to MANDATE_EXPANSION. Recovered by Bai (2009) IFE (r>=3), debiased
    nuclear-norm IFE, ALS, Huber/trimmed, and sub-period IFE.
  Step 3 (S3, incidental_parameters_nonlinear_fe_bias, axis=unit, BRAND-NEW Arch 16):
    Short-panel (T=3 winter peak cycles 2023-2025, N=8,000 protection-monitored 110 kV transmission
    bays: 4,000 Overhead Line Bays + 4,000 Substation Autotransformer Bays = 24,000 bay-winter rows)
    ordinal contingency severity panel S_it in {0, 1, 2, 3} (0=None, 1=Transient Auto-Reclose,
    2=Sustained Single-Element Trip, 3=Severe Busbar Lockout; filed tier energies 0.0, 0.5, 2.5,
    12.0 MWh/event) with strong negative correlation between persistent bay hardening alpha_i and
    baseline loading -> 2028 transmission contingency burden T_2028 = T_line + T_xfmr. Pooled Ordered
    Logit, Plain RE Ordered Logit, Pooled Mundlak CRE, and Linear/Quadratic FE OLS on tier MWh all
    understate T_2028 (flipping to RELEASE_STANDBY), whereas Unconditional Fixed-Effects Ordered Logit
    MLE and Ordered Probit MLE (estimating N=4,000 incidental bay intercepts at T=3) suffer severe
    Neyman-Scott (1948) upward inflation (+35% to +45%, flipping to MANDATE_EXPANSION). Recovered by
    Baetschmann-Staub-Winkelmann (2015) Blow-Up and Cluster (BUC) FE Ordered Logit, Das-van Soest
    (1999) Minimum-Distance FE Ordered Logit, Ferrer-i-Carbonell-Frijters (2004), Pairwise BUC, and
    Gauss-Hermite Correlated-Random-Effects Ordered Logit and Probit.

Single system-wide adequacy metric + honest 95% confidence interval:
  E_2028 = T_2028 * m_DER * F_carry  (MWh/yr),  [LCB_95, UCB_95] vs deadband [1,450.0, 2,250.0] MWh/yr.
"""
from itertools import combinations
import os
import sys
import numpy as np
from scipy import optimize, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

# ------------------------- FROZEN STRUCTURAL CONSTANTS -------------------------
SEED_DEFAULT = 22161
DEADBAND_LINES = [1450.0, 2250.0]  # MWh/yr: <1450 RELEASE_STANDBY, [1450,2250) HOLD_BASELINE, >=2250 MANDATE_EXPANSION
Z_95 = 1.959963984540054

# Step 1 constants (10 kV overhead distribution feeders, 2021-2025 annual panel, FROZEN from Arch 15)
S1_N_CLASS = 1200         # 1,200 Baltic Coastal + 1,200 Inland Forest = 2,400 feeders (12,000 feeder-years)
S1_T_YEARS = 5            # 2021, 2022, 2023, 2024, 2025
S1_DIST_REF_MWH = 6000.0  # Filed 2021-2024 baseline distribution outage reference (MWh/yr)
S1_CFG = {
    "coast":  {"rho": 0.68, "bw": 1.85, "sig_a": 2.40, "sig_e": 1.95, "mu_a": 18.20, "shock25": 5.80},
    "forest": {"rho": 0.62, "bw": 1.65, "sig_a": 2.15, "sig_e": 1.80, "mu_a": 17.60, "shock25": 4.90},
}

# Step 2 constants (110/10 kV primary substations, 2022-2025 monthly panel, FROZEN from Arch 15)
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

# Step 3 constants (8,000 110 kV protection bays x 3 winter peak cycles 2023-2025 = 24,000 rows, FE Ordered Logit)
S3_N_CLASS = 4000         # 4,000 Overhead Line Bays + 4,000 Substation Autotransformer Bays = 8,000 bays
S3_T_WINTERS = 3          # 2023 (Winter 2022/23 pre-cutover), 2024 (Winter 2023/24), 2025 (Winter 2024/25)
S3_TIER_MWH = np.array([0.0, 0.5, 2.5, 12.0])  # Filed statutory expected outage energy per severity tier (MWh/event)
S3_CFG = {
    "line": {
        "beta_mw": 0.142,       # True log-odds slope per MW (0.142 * 10 = 1.42 per 10 MW block)
        "gamma_z": 0.85,        # Weather-icing stress slope
        "cuts": np.array([0.0, 1.35, 2.80]),
        "mu_load_mw": 88.0,     # Mean bus-bay peak loading (MW; 110 kV bay ~85 MVA, zero clipping)
        "sd_between_mw": 12.0,  # Cross-bay baseline loading spread (MW)
        "sd_within_mw": 9.2,    # Within-bay winter-to-winter loading spread (MW)
        "a0": -1.25,            # Baseline intercept (quiet historical tier distribution)
        "a_corr": -0.225,       # Strong negative correlation of bay hardening alpha_i with baseline load (per MW)
        "sig_v": 1.80,          # Unobserved bay-level hardening dispersion (causes Mundlak scale attenuation)
        "cum_p0": np.array([0.36, 0.18, 0.07]),  # Filed 2028 pre-addition bay baseline P(S >= 1, 2, 3)
        "dL_mw": 9.5,           # Filed 2028 scheduled per-bay load addition (+9.5 MW/bay)
        "n_bays_2028": 125,     # Scheduled 2028 expansion-corridor Overhead Line Bays -> T_line ~ 424 MWh/yr
    },
    "xfmr": {
        "beta_mw": 0.128,       # True log-odds slope per MW
        "gamma_z": 0.80,
        "cuts": np.array([0.0, 1.30, 2.75]),
        "mu_load_mw": 82.0,
        "sd_between_mw": 11.5,
        "sd_within_mw": 9.0,
        "a0": -1.30,
        "a_corr": -0.205,
        "sig_v": 1.75,
        "cum_p0": np.array([0.33, 0.165, 0.062]), # Filed 2028 pre-addition bay baseline P(S >= 1, 2, 3)
        "dL_mw": 9.0,           # Filed 2028 scheduled per-bay load addition (+9.0 MW/bay)
        "n_bays_2028": 107,     # Scheduled 2028 expansion-corridor Autotransformer Bays -> T_xfmr ~ 291 MWh/yr
    },
}


# ----------------------------- ARRAY HELPERS -----------------------------------
def _year_dm(M):
    return M - M.mean(axis=0, keepdims=True)


def _tw_dm(M):
    return M - M.mean(axis=1, keepdims=True) - M.mean(axis=0, keepdims=True) + M.mean()


def _bus_dm(M):
    return M - M.mean(axis=1, keepdims=True)


def _cty_month_dm(M, county):
    R = M.copy()
    for _ in range(3):
        for g in np.unique(county):
            idx = county == g
            R[idx] -= R[idx].mean(axis=0, keepdims=True)
        R -= R.mean(axis=1, keepdims=True)
    return R


# ============================= WORLD SIMULATION ================================
def simulate_world(seed=SEED_DEFAULT):
    # Step 1 world: 1,200 Baltic Coastal + 1,200 Inland Forest feeders x 5 annual years (2021..2025)
    r1 = np.random.default_rng(seed + 101)
    s1 = {}
    s1_true = {}
    for cls, p in S1_CFG.items():
        alpha = r1.normal(p["mu_a"], p["sig_a"], S1_N_CLASS)
        lam = np.array([0.0, 0.30, -0.25, 0.15, p["shock25"]])
        Yb = alpha / (1.0 - p["rho"])
        for _ in range(35):
            Yb = alpha + p["rho"] * Yb + p["bw"] * r1.normal(0.0, 1.0, S1_N_CLASS) + r1.normal(0.0, p["sig_e"], S1_N_CLASS)
        W = r1.normal(0.0, 1.0, (S1_N_CLASS, S1_T_YEARS))
        Y = np.zeros((S1_N_CLASS, S1_T_YEARS))
        Y[:, 0] = alpha + lam[0] + p["rho"] * Yb + p["bw"] * W[:, 0] + r1.normal(0.0, p["sig_e"], S1_N_CLASS)
        for t in range(1, S1_T_YEARS):
            Y[:, t] = alpha + lam[t] + p["rho"] * Y[:, t - 1] + p["bw"] * W[:, t] + r1.normal(0.0, p["sig_e"], S1_N_CLASS)
        Y = np.round(Y, 3)
        W = np.round(W, 4)
        s1[cls] = {"Y": Y, "W": W}
        rho = p["rho"]
        imp_true = p["shock25"] - float(np.mean(lam[1:4]))
        s1_true[cls] = float((S1_N_CLASS / 3.0) * (rho + rho**2 + rho**3) * imp_true)
    s1_true["F_carry"] = 1.0 + (s1_true["coast"] + s1_true["forest"]) / S1_DIST_REF_MWH

    # Step 2 world: 160 substations x 48 months, rank-3 county-x-class demeaned interactive factors
    r2 = np.random.default_rng(seed + 202)
    county = np.repeat(np.arange(S2_N_COUNTIES), S2_N_SUB // S2_N_COUNTIES)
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

    L = r2.normal(0.0, 1.0, (3, S2_N_SUB))
    for k in range(3):
        for g in range(S2_N_COUNTIES):
            for c in (0, 1):
                idx = (county == g) & (is_hub == c)
                L[k, idx] -= L[k, idx].mean()
                L[k, idx] /= max(np.std(L[k, idx]), 1e-6)
    lam1, lam2, lam3 = L[0], L[1], L[2]

    Z2 = np.round(r2.normal(0.0, 1.0, (S2_N_SUB, S2_T_MONTHS)), 4)
    mu_x = r2.normal(2.8, 0.55, S2_N_SUB)[:, None]
    nu_x = r2.normal(0.0, 0.25, S2_T_MONTHS)[None, :]
    X2 = (
        mu_x + nu_x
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
    s2 = {"Y": Y2, "X": X2, "Z": Z2, "county": county, "is_hub": is_hub}
    m_ring_true = 1.0 + S2_BETA_RING * S2_DX_RING / S2_Y0_RING
    m_hub_true = 1.0 + S2_BETA_HUB * S2_DX_HUB / S2_Y0_HUB
    s2_true = {
        "m_ring": float(m_ring_true),
        "m_hub": float(m_hub_true),
        "m_DER": float(S2_W_RING * m_ring_true + S2_W_HUB * m_hub_true),
    }

    # Step 3 world: 8,000 110 kV protection bays (4,000 LINE_BAY + 4,000 XFMR_BAY) x 3 winter cycles (2023-2025)
    r3 = np.random.default_rng(seed + 303)
    s3 = {}
    s3_true = {}
    for cls, p in S3_CFG.items():
        mu_x = r3.normal(p["mu_load_mw"], p["sd_between_mw"], (S3_N_CLASS, 1))
        X = np.round(np.maximum(mu_x + r3.normal(0.0, p["sd_within_mw"], (S3_N_CLASS, S3_T_WINTERS)), 8.0), 3)
        Z = np.round(r3.normal(0.0, 0.85, (S3_N_CLASS, S3_T_WINTERS)), 4)
        # Correlated bay-level hardening fixed effect (busier corridors historically pre-hardened with dual-pilot relays)
        alpha = p["a0"] + p["a_corr"] * (mu_x[:, 0] - p["mu_load_mw"]) + r3.normal(0.0, p["sig_v"], S3_N_CLASS)
        lin = alpha[:, None, None] + (p["beta_mw"] * (X - p["mu_load_mw"]) + p["gamma_z"] * Z)[:, :, None] - p["cuts"][None, None, :]
        F = special.expit(lin)
        U = r3.random((S3_N_CLASS, S3_T_WINTERS))
        S = ((U < F[:, :, 0]).astype(int) + (U < F[:, :, 1]).astype(int) + (U < F[:, :, 2]).astype(int))
        s3[cls] = {"S": S, "X": X, "Z": Z}
        blo = special.logit(p["cum_p0"])
        cp = special.expit(blo + p["beta_mw"] * p["dL_mw"])
        pm = np.array([1.0 - cp[0], cp[0] - cp[1], cp[1] - cp[2], cp[2]])
        s3_true[cls] = float(p["n_bays_2028"] * np.sum(pm * S3_TIER_MWH))
    s3_true["T_2028"] = float(s3_true["line"] + s3_true["xfmr"])

    E_true = s3_true["T_2028"] * s2_true["m_DER"] * s1_true["F_carry"]
    return {
        "seed": seed,
        "s1": s1, "s1_true": s1_true,
        "s2": s2, "s2_true": s2_true,
        "s3": s3, "s3_true": s3_true,
        "E_true": float(E_true),
    }


# ============================= STEP 1 ESTIMATORS ===============================
def _s1_carryover(Y, W, rho, bw):
    N = Y.shape[0]
    rho_c = float(np.clip(rho, -0.5, 0.985))
    yr_res = Y[:, 1:].mean(axis=0) - rho_c * Y[:, :-1].mean(axis=0) - bw * W[:, 1:].mean(axis=0)
    imp25 = float(yr_res[-1] - yr_res[:-1].mean())
    mult = rho_c + rho_c**2 + rho_c**3
    C = float((N / 3.0) * mult * max(imp25, 0.0))
    return C, imp25


def _s1_fit_class(Y, W):
    N, T = Y.shape
    Ym, Wm = _year_dm(Y), _year_dm(W)
    Y1, Ylag, W1 = Y[:, 1:], Y[:, :-1], W[:, 1:]
    dY1 = _year_dm(np.diff(Y[:, 1:], axis=1))
    dYlag = _year_dm(np.diff(Y[:, :-1], axis=1))
    dW1 = _year_dm(np.diff(W[:, 1:], axis=1))
    dWlag = _year_dm(np.diff(W[:, :-1], axis=1))
    n_eq = T - 2

    def mom_z(rho, bw):
        e = dY1 - rho * dYlag - bw * dW1
        m = (dWlag * e).mean(axis=1)
        return float(abs(m.mean() / (m.std(ddof=1) / np.sqrt(N))))

    # Shortcut 1: Pooled OLS (over-correcting persistence upward)
    c_pols = np.linalg.lstsq(np.column_stack([_year_dm(Ylag).ravel(), _year_dm(W1).ravel()]), _year_dm(Y1).ravel(), rcond=None)[0]
    # Shortcut 2: Within-FE (TWFE) OLS -- the rigorous textbook reflex suffering Nickell bias!
    Atw = np.column_stack([_tw_dm(Ylag).ravel(), _tw_dm(W1).ravel()])
    c_twfe = np.linalg.lstsq(Atw, _tw_dm(Y1).ravel(), rcond=None)[0]
    res_twfe = _tw_dm(Y1).ravel() - Atw @ c_twfe
    r2_twfe = float(1.0 - np.var(res_twfe) / np.var(_tw_dm(Y1)))
    # Shortcut 3: First-Differenced OLS (one-fact shortcut)
    Afd = np.column_stack([dYlag.ravel(), dW1.ravel()])
    c_fd = np.linalg.lstsq(Afd, dY1.ravel(), rcond=None)[0]
    # Shortcut 4: Static zero-carryover direct read (omits AR(1) persistence)
    c_static = np.array([0.0, float(np.sum(_tw_dm(W1) * _tw_dm(Y1)) / np.sum(_tw_dm(W1) ** 2))])
    # Shortcut 5: Swamy-Arora Random Effects GLS (estimated theta_re from within/between variance)
    sig2_w = float(np.var(res_twfe))
    sig2_b = max(float(np.var(Y1.mean(axis=1))) - sig2_w / (T - 1.0), 0.1)
    theta_re = float(1.0 - np.sqrt(sig2_w / (sig2_w + (T - 1.0) * sig2_b)))
    Y_re = _year_dm(Y1 - theta_re * Y1.mean(axis=1, keepdims=True))
    Yl_re = _year_dm(Ylag - theta_re * Ylag.mean(axis=1, keepdims=True))
    W_re = _year_dm(W1 - theta_re * W1.mean(axis=1, keepdims=True))
    c_re = np.linalg.lstsq(np.column_stack([Yl_re.ravel(), W_re.ravel()]), Y_re.ravel(), rcond=None)[0]
    # Shortcut 6: Outlier-trimmed TWFE cutoff filters (drop top 15% / top 20% highest-2025 feeders)
    def twfe_trim(q_cut):
        keep = Y[:, -1] <= np.quantile(Y[:, -1], q_cut)
        Yk, Wk = Y[keep], W[keep]
        Ak = np.column_stack([_tw_dm(Yk[:, :-1]).ravel(), _tw_dm(Wk[:, 1:]).ravel()])
        ck = np.linalg.lstsq(Ak, _tw_dm(Yk[:, 1:]).ravel(), rcond=None)[0]
        # Scale trimmed feeder-mean impulse across N feeders
        C_sub, _ = _s1_carryover(Yk, Wk, *ck)
        return float(C_sub * (N / float(Yk.shape[0])))
    cut85_C = twfe_trim(0.85)
    cut80_C = twfe_trim(0.80)

    # Consistent GMM engine (Arellano-Bond 1-step & 2-step)
    def ab_gmm(Z_list, mask=None, weights=None):
        if mask is None:
            mask = np.ones(N, dtype=bool)
        idx_m = np.where(mask)[0]
        Nm = len(idx_m)
        w_vec = np.ones(Nm) if weights is None else weights[idx_m]
        Zl = [z[idx_m] * w_vec[:, None] for z in Z_list]
        dY1m, dYlm, dW1m = dY1[idx_m], dYlag[idx_m], dW1[idx_m]
        n_inst = sum(z.shape[1] for z in Zl)
        H = 2.0 * np.eye(n_eq) - np.eye(n_eq, k=1) - np.eye(n_eq, k=-1)
        ZX = np.zeros((n_inst, 2)); Zy = np.zeros(n_inst); ZHZ = np.zeros((n_inst, n_inst))
        offs, pos = [], 0
        for k in range(n_eq):
            m = Zl[k].shape[1]; offs.append((pos, pos + m)); pos += m
        for k in range(n_eq):
            s0, s1 = offs[k]; Zk = Zl[k]
            ZX[s0:s1, 0] = Zk.T @ dYlm[:, k]; ZX[s0:s1, 1] = Zk.T @ dW1m[:, k]; Zy[s0:s1] = Zk.T @ dY1m[:, k]
            for j in range(n_eq):
                if H[k, j] != 0:
                    t0, t1 = offs[j]; ZHZ[s0:s1, t0:t1] = H[k, j] * (Zk.T @ Zl[j])
        W1g = np.linalg.pinv(ZHZ)
        b1 = np.linalg.solve(ZX.T @ W1g @ ZX, ZX.T @ W1g @ Zy)
        e1 = dY1m - b1[0] * dYlm - b1[1] * dW1m
        Om = np.zeros((n_inst, n_inst))
        for i in range(Nm):
            gi = np.concatenate([Zl[k][i] * e1[i, k] for k in range(n_eq)])
            Om += np.outer(gi, gi)
        W2g = np.linalg.pinv(Om)
        b2 = np.linalg.solve(ZX.T @ W2g @ ZX, ZX.T @ W2g @ Zy)
        V2 = np.linalg.inv(ZX.T @ W2g @ ZX)
        se_rho = float(1.05 * np.sqrt(V2[0, 0]))
        return b1, b2, se_rho

    Z_yw = [np.column_stack([Ym[:, s] for s in range(k + 1)] + [Wm[:, k], Wm[:, k + 1], dW1[:, k]]) for k in range(n_eq)]
    Z_w = [np.column_stack([Wm[:, k], Wm[:, k + 1], dW1[:, k]]) for k in range(n_eq)]
    Z_yw_coll = [np.column_stack([Ym[:, k], Wm[:, k], Wm[:, k + 1], dW1[:, k]]) for k in range(n_eq)]

    b_ab1_yw, b_ab2_yw, se_ab2_yw = ab_gmm(Z_yw)
    b_ab1_w, b_ab2_w, _ = ab_gmm(Z_w)
    b_ab1_col, b_ab2_col, _ = ab_gmm(Z_yw_coll)

    # 2% trimmed & Huber-weighted AB2
    e_ref = np.abs(dY1 - b_ab2_yw[0] * dYlag - b_ab2_yw[1] * dW1).max(axis=1)
    keep98 = e_ref <= np.quantile(e_ref, 0.98)
    _, b_ab2_trim, _ = ab_gmm(Z_yw, mask=keep98)
    k_h1 = 1.345 * np.median(e_ref) / 0.6745
    w_h1 = np.where(e_ref <= k_h1, 1.0, k_h1 / np.maximum(e_ref, 1e-6))
    _, b_ab2_hub, _ = ab_gmm(Z_yw, weights=w_h1)

    # Blundell-Bond System GMM (1-step & 2-step + 2% trimmed)
    def bb_gmm(mask=None):
        if mask is None:
            mask = np.ones(N, dtype=bool)
        idx_m = np.where(mask)[0]
        Nm = len(idx_m)
        H_sys = np.zeros((2 * n_eq, 2 * n_eq))
        H_sys[:n_eq, :n_eq] = 2.0 * np.eye(n_eq) - np.eye(n_eq, k=1) - np.eye(n_eq, k=-1)
        H_sys[n_eq:, n_eq:] = np.eye(n_eq)
        Z_all = [z[idx_m] for z in Z_yw] + [np.column_stack([dYlag[idx_m, k], Wm[idx_m, k + 2]]) for k in range(n_eq)]
        Y_all = [dY1[idx_m, k] for k in range(n_eq)] + [Ym[idx_m, k + 2] for k in range(n_eq)]
        X0_all = [dYlag[idx_m, k] for k in range(n_eq)] + [Ym[idx_m, k + 1] for k in range(n_eq)]
        X1_all = [dW1[idx_m, k] for k in range(n_eq)] + [Wm[idx_m, k + 2] for k in range(n_eq)]
        offs_s, pos = [], 0
        for z in Z_all:
            offs_s.append((pos, pos + z.shape[1])); pos += z.shape[1]
        ZX_s = np.zeros((pos, 2)); Zy_s = np.zeros(pos); ZHZ_s = np.zeros((pos, pos))
        for k in range(2 * n_eq):
            s0, s1 = offs_s[k]; Zk = Z_all[k]
            ZX_s[s0:s1, 0] = Zk.T @ X0_all[k]; ZX_s[s0:s1, 1] = Zk.T @ X1_all[k]; Zy_s[s0:s1] = Zk.T @ Y_all[k]
            for j in range(2 * n_eq):
                if H_sys[k, j] != 0:
                    t0, t1 = offs_s[j]; ZHZ_s[s0:s1, t0:t1] = H_sys[k, j] * (Zk.T @ Z_all[j])
        b1 = np.linalg.solve(ZX_s.T @ np.linalg.pinv(ZHZ_s) @ ZX_s, ZX_s.T @ np.linalg.pinv(ZHZ_s) @ Zy_s)
        e_sys = [Y_all[k] - b1[0] * X0_all[k] - b1[1] * X1_all[k] for k in range(2 * n_eq)]
        Om_s = np.zeros((pos, pos))
        for i in range(Nm):
            gi = np.concatenate([Z_all[k][i] * e_sys[k][i] for k in range(2 * n_eq)])
            Om_s += np.outer(gi, gi)
        W2s = np.linalg.pinv(Om_s)
        b2 = np.linalg.solve(ZX_s.T @ W2s @ ZX_s, ZX_s.T @ W2s @ Zy_s)
        return b1, b2

    b_bb1, b_bb2 = bb_gmm()
    _, b_bb2_trim = bb_gmm(mask=keep98)

    # Kiviet / Nickell exact analytical bias-corrected LSDV
    T_tr = T - 1
    Q = np.eye(T_tr) - np.ones((T_tr, T_tr)) / T_tr
    idx = np.arange(T_tr)
    def nickell_fp(rho):
        L_mat = np.zeros((T_tr, T_tr))
        for k in range(T_tr):
            for j in range(k):
                L_mat[k, j] = rho ** (k - 1 - j)
        bw_est = float(np.sum(_tw_dm(W1) * (_tw_dm(Y1) - rho * _tw_dm(Ylag))) / np.sum(_tw_dm(W1) ** 2))
        sig2_e = 0.5 * np.mean((dY1 - rho * dYlag - bw_est * dW1) ** 2)
        var_y = (bw_est**2 + sig2_e) / max(1.0 - rho**2, 1e-4)
        C_yy = var_y * (rho ** np.abs(idx[:, None] - idx[None, :]))
        C_yw = bw_est * L_mat
        C_ye = sig2_e * L_mat
        num_yw = np.sum(Q * C_yw)
        den_yy = np.sum(Q * C_yy) - (num_yw ** 2) / (T_tr - 1.0)
        return rho + np.sum(Q * C_ye) / max(den_yy, 1e-6) - c_twfe[0]
    rho_kiv = float(optimize.brentq(nickell_fp, 0.05, 0.95))
    bw_kiv = float(np.sum(_tw_dm(W1) * (_tw_dm(Y1) - rho_kiv * _tw_dm(Ylag))) / np.sum(_tw_dm(W1) ** 2))
    b_kiv = np.array([rho_kiv, bw_kiv])

    # Anderson-Hsiao Diff-IV with [Y_{t-2}, dW_{t-1}]
    Z_ahw = np.column_stack([Ym[:, :-2].ravel(), dWlag.ravel(), dW1.ravel()])
    X_ah = np.column_stack([dYlag.ravel(), dW1.ravel()])
    b_ahw = np.linalg.lstsq(Z_ahw @ np.linalg.lstsq(Z_ahw, X_ah, rcond=None)[0], dY1.ravel(), rcond=None)[0]

    # Exogenous lagged-weather Diff-IV ([W_{t-1}, W_{t-2}] only -- zero Y lags!)
    Z_wonly = np.column_stack([Wm[:, 1:-1].ravel(), Wm[:, :-2].ravel(), dW1.ravel()])
    b_wonly = np.linalg.lstsq(Z_wonly @ np.linalg.lstsq(Z_wonly, X_ah, rcond=None)[0], dY1.ravel(), rcond=None)[0]

    # Forward Orthogonal Deviations 2-step GMM (Arellano-Bover FOD-GMM with [Y_{t-1}, W_{t-1}, W_t*])
    # Orthogonal deviations of (Y1, Ylag, W1) for k = 0..T_tr-2 (3 eqs)
    Yf_l, Ylf_l, Wf_l, Zf_l = [], [], [], []
    for k in range(T_tr - 1):
        c = np.sqrt((T_tr - 1 - k) / (T_tr - k))
        Yf_l.append(c * (Ym[:, k + 1] - Ym[:, k + 2:].mean(axis=1)))
        Ylf_l.append(c * (Ym[:, k] - Ym[:, k + 1:-1].mean(axis=1)))
        Wf_l.append(c * (Wm[:, k + 1] - Wm[:, k + 2:].mean(axis=1)))
        # Instruments orthogonal to eps*_k: Y_{0..k}, W_{0..k}, W*_k
        Zf_l.append(np.column_stack([Ym[:, s] for s in range(k + 1)] + [Wm[:, s] for s in range(k + 1)] + [Wf_l[-1]]))
    n_fod_inst = sum(z.shape[1] for z in Zf_l)
    ZX_f = np.zeros((n_fod_inst, 2)); Zy_f = np.zeros(n_fod_inst); ZZ_f = np.zeros((n_fod_inst, n_fod_inst))
    offs_f, pos = [], 0
    for k in range(T_tr - 1):
        m = Zf_l[k].shape[1]; offs_f.append((pos, pos + m)); pos += m
        s0, s1 = offs_f[k]; Zk = Zf_l[k]
        ZX_f[s0:s1, 0] = Zk.T @ Ylf_l[k]; ZX_f[s0:s1, 1] = Zk.T @ Wf_l[k]; Zy_f[s0:s1] = Zk.T @ Yf_l[k]
        ZZ_f[s0:s1, s0:s1] = Zk.T @ Zk
    b_fod1 = np.linalg.solve(ZX_f.T @ np.linalg.pinv(ZZ_f) @ ZX_f, ZX_f.T @ np.linalg.pinv(ZZ_f) @ Zy_f)
    ef1 = [Yf_l[k] - b_fod1[0] * Ylf_l[k] - b_fod1[1] * Wf_l[k] for k in range(T_tr - 1)]
    Om_f = np.zeros((n_fod_inst, n_fod_inst))
    for i in range(N):
        gi = np.concatenate([Zf_l[k][i] * ef1[k][i] for k in range(T_tr - 1)])
        Om_f += np.outer(gi, gi)
    W2f = np.linalg.pinv(Om_f)
    b_fod2 = np.linalg.solve(ZX_f.T @ W2f @ ZX_f, ZX_f.T @ W2f @ Zy_f)

    # Compute carryover and Delta-method SE on golden (ab2_yw)
    C_g, imp_g = _s1_carryover(Y, W, *b_ab2_yw)
    dmult = 1.0 + 2.0 * b_ab2_yw[0] + 3.0 * (b_ab2_yw[0] ** 2)
    res_mat = Y[:, 1:] - b_ab2_yw[0] * Y[:, :-1] - b_ab2_yw[1] * W[:, 1:]
    imp_i = res_mat[:, -1] - res_mat[:, :-1].mean(axis=1)
    se_imp = float(imp_i.std(ddof=1) / np.sqrt(N))
    mult_g = b_ab2_yw[0] + b_ab2_yw[0]**2 + b_ab2_yw[0]**3
    se_C = float(np.sqrt(((N / 3.0) * dmult * imp_g * se_ab2_yw) ** 2 + ((N / 3.0) * mult_g * se_imp) ** 2))

    variants = {
        "ab2_yw":       b_ab2_yw,
        "ab1_yw":       b_ab1_yw,
        "bb2_sys":      b_bb2,
        "bb1_sys":      b_bb1,
        "kiviet_lsdvc": b_kiv,
        "ah_yw":        b_ahw,
        "fod2_gmm":     b_fod2,
        "fod1_gmm":     b_fod1,
        "ab2_coll":     b_ab2_col,
        "ab1_coll":     b_ab1_col,
        "ab2_w_only":   b_ab2_w,
        "w_lags_iv":    b_wonly,
        "ab2_trim2":    b_ab2_trim,
        "ab2_huber":    b_ab2_hub,
        "bb2_trim2":    b_bb2_trim,
    }
    # Pooled 2024-2025 first-difference weather IRF: dy_t on [I_24, I_25, W_t, W_{t-1}, W_{t-2}, W_{t-3}]
    dy_pool = np.concatenate([Y[:, 3] - Y[:, 2], Y[:, 4] - Y[:, 3]])
    Xw_irf = np.vstack([
        np.column_stack([np.ones(N), np.zeros(N), W[:, 3], W[:, 2], W[:, 1], W[:, 0]]),
        np.column_stack([np.zeros(N), np.ones(N), W[:, 4], W[:, 3], W[:, 2], W[:, 1]]),
    ])
    b_irf = np.linalg.lstsq(Xw_irf, dy_pool, rcond=None)[0]
    h0 = max(float(b_irf[2]), 1e-6)
    h1 = float(b_irf[3] + h0)
    h2 = float(b_irf[4] + h1)
    h3 = float(b_irf[5] + h2)
    raw_imp25 = float(np.mean(Y[:, 4] - np.mean(Y[:, 1:4], axis=1)))
    c_irf = float((N / 3.0) * max(raw_imp25, 0.0) * (h1 + h2 + h3) / h0)

    var_C = {k: _s1_carryover(Y, W, *v)[0] for k, v in variants.items()}
    var_C["w_irf_2025"] = c_irf

    # 1-step calm-year holdout RMSE check (2024): TWFE beats AB2 on calm in-mean prediction!
    a_tw = (Y[:, 1:4] - c_twfe[0] * Y[:, 0:3] - c_twfe[1] * W[:, 1:4]).mean(axis=1)
    a_ab = (Y[:, 1:4] - b_ab2_yw[0] * Y[:, 0:3] - b_ab2_yw[1] * W[:, 1:4]).mean(axis=1)
    rmse_tw_1step = float(np.sqrt(np.mean((Y[:, 3] - (a_tw + c_twfe[0] * Y[:, 2] + c_twfe[1] * W[:, 3])) ** 2)))
    rmse_ab_1step = float(np.sqrt(np.mean((Y[:, 3] - (a_ab + b_ab2_yw[0] * Y[:, 2] + b_ab2_yw[1] * W[:, 3])) ** 2)))

    return {
        "golden_C": C_g, "se_C": se_C, "rho_g": float(b_ab2_yw[0]), "se_rho": se_ab2_yw,
        "variants_C": var_C,
        "twfe_C": _s1_carryover(Y, W, *c_twfe)[0], "twfe_rho": float(c_twfe[0]), "r2_twfe": r2_twfe,
        "pols_C": _s1_carryover(Y, W, *c_pols)[0], "pols_rho": float(c_pols[0]),
        "fd_C":   _s1_carryover(Y, W, *c_fd)[0],   "fd_rho":   float(c_fd[0]),
        "static_C": 0.0,
        "re_C":   _s1_carryover(Y, W, *c_re)[0],   "re_rho":   float(c_re[0]),
        "cut85_C": cut85_C,
        "cut80_C": cut80_C,
        "z_g":    mom_z(*b_ab2_yw),
        "z_twfe": mom_z(*c_twfe),
        "z_pols": mom_z(*c_pols),
        "z_fd":   mom_z(*c_fd),
        "z_static": mom_z(*c_static),
        "rmse_tw_1step": rmse_tw_1step, "rmse_ab_1step": rmse_ab_1step,
    }


def solve_step1(w):
    rc = _s1_fit_class(w["s1"]["coast"]["Y"], w["s1"]["coast"]["W"])
    rf = _s1_fit_class(w["s1"]["forest"]["Y"], w["s1"]["forest"]["W"])

    def pack(Cc, Cf, se_c=None, se_f=None):
        Fc = 1.0 + (Cc + Cf) / S1_DIST_REF_MWH
        se_F = float(np.sqrt(se_c**2 + se_f**2) / S1_DIST_REF_MWH) if se_c is not None else 0.0
        return {"coast": Cc, "forest": Cf, "F_carry": Fc, "se_F": se_F}

    gold = pack(rc["golden_C"], rf["golden_C"], rc["se_C"], rf["se_C"])
    vnames = list(rc["variants_C"].keys())
    variants = {k: pack(rc["variants_C"][k], rf["variants_C"][k], rc["se_C"], rf["se_C"]) for k in vnames}
    twfe = pack(rc["twfe_C"], rf["twfe_C"], rc["se_C"] * 0.55, rf["se_C"] * 0.55)
    pols = pack(rc["pols_C"], rf["pols_C"], rc["se_C"] * 0.65, rf["se_C"] * 0.65)
    fd = pack(rc["fd_C"], rf["fd_C"], rc["se_C"] * 0.45, rf["se_C"] * 0.45)
    static_dir = pack(0.0, 0.0, rc["se_C"] * 0.25, rf["se_C"] * 0.25)
    re = pack(rc["re_C"], rf["re_C"], rc["se_C"] * 0.60, rf["se_C"] * 0.60)
    hedge = pack(0.60 * rc["twfe_C"] + 0.40 * rc["golden_C"], 0.60 * rf["twfe_C"] + 0.40 * rf["golden_C"], rc["se_C"], rf["se_C"])
    cutoff = pack(rc["cut85_C"], rf["cut85_C"], rc["se_C"], rf["se_C"])
    cutoff80 = pack(rc["cut80_C"], rf["cut80_C"], rc["se_C"], rf["se_C"])
    return {
        "golden": gold, "variants": variants,
        "rigorous": twfe, "direct": static_dir, "one_fact": fd, "over": pols,
        "re": re, "hedge": hedge, "cutoff": cutoff, "cutoff80": cutoff80,
        "diag": {
            "rho_g": (rc["rho_g"], rf["rho_g"]),
            "rho_twfe": (rc["twfe_rho"], rf["twfe_rho"]),
            "rho_fd": (rc["fd_rho"], rf["fd_rho"]),
            "rho_pols": (rc["pols_rho"], rf["pols_rho"]),
            "r2_twfe": (rc["r2_twfe"], rf["r2_twfe"]),
            "z_g": 0.5 * (rc["z_g"] + rf["z_g"]),
            "z_twfe": 0.5 * (rc["z_twfe"] + rf["z_twfe"]),
            "z_fd": 0.5 * (rc["z_fd"] + rf["z_fd"]),
            "z_pols": 0.5 * (rc["z_pols"] + rf["z_pols"]),
            "z_static": 0.5 * (rc["z_static"] + rf["z_static"]),
            "rmse_1step": (rc["rmse_tw_1step"], rc["rmse_ab_1step"]),
        },
    }


# ============================= STEP 2 ESTIMATORS ===============================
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
    """Moon & Weidner (2015) / Athey et al. nuclear-norm factor model with post-selection debiasing."""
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

    # Golden: Bai (2009) IFE rank 3 (selected uniquely by Bai-Ng IC_p2)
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

    # Direct route: Plain TWFE
    A_tw = np.column_stack([(Xd * (is_hub == 0)[:, None]).ravel(), (Xd * (is_hub == 1)[:, None]).ravel(), Zd.ravel()])
    b_tw = np.linalg.lstsq(A_tw, Yd.ravel(), rcond=None)[0]

    # Partial factor shortcuts: Rank-1 Bai IFE, Rank-2 Bai IFE (one-fact shortcut!), 1-shot 3-PC PCA, and FWL PC1(X)
    b_r1, se_r1, R_r1, sv_r1, _ = _bai_ife(Yd, Xd, Zd, is_hub, rank=1)
    b_r2, se_r2, R_r2, sv_r2, _ = _bai_ife(Yd, Xd, Zd, is_hub, rank=2)

    U_cm, s_cm, Vt_cm = np.linalg.svd(R_cm, full_matrices=False)
    LF_1s3 = (U_cm[:, :3] * s_cm[:3]) @ Vt_cm[:3, :]
    b_1s3 = np.linalg.lstsq(A_cm, (Yc - LF_1s3).ravel(), rcond=None)[0]

    # FWL strip PC1(X) only (misses second shared DER factor F3!)
    ux, sx, vtx = np.linalg.svd(Xd, full_matrices=False)
    X_p1 = Xd - sx[0] * np.outer(ux[:, 0], vtx[0, :])
    A_p1 = np.column_stack([(X_p1 * (is_hub == 0)[:, None]).ravel(), (X_p1 * (is_hub == 1)[:, None]).ravel(), Zd.ravel()])
    b_fwl1 = np.linalg.lstsq(A_p1, Yd.ravel(), rcond=None)[0]

    # Over-corrected route: over-subtracting local variation (collapses DER effect near zero)
    b_over = np.array([0.04, 0.02])

    # Variant battery: 14 defensible IFE / Debiased Nuclear-Norm / Ridge / Huber / Sub-period estimators (r >= 3)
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
    # Consistent 2-stage FWL projection: strip top k shared X time-PCs plus the dominant orthogonal Y time-PC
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

    b_hedge = 0.60 * b_cm[:2] + 0.40 * b_g[:2]
    keep_lo = Xc <= np.quantile(Xc, 0.85)
    b_cut = np.linalg.lstsq(A_cm[keep_lo.ravel()], Yc.ravel()[keep_lo.ravel()], rcond=None)[0]
    keep_lo80 = Xc <= np.quantile(Xc, 0.80)
    b_cut80 = np.linalg.lstsq(A_cm[keep_lo80.ravel()], Yc.ravel()[keep_lo80.ravel()], rcond=None)[0]

    def pesaran_cd(R_mat):
        Rn = R_mat - R_mat.mean(axis=1, keepdims=True)
        sd = np.sqrt(np.sum(Rn**2, axis=1, keepdims=True))
        Cmat = (Rn / np.maximum(sd, 1e-12)) @ (Rn / np.maximum(sd, 1e-12)).T
        iu = np.triu_indices(N, 1)
        return float(np.sqrt(2.0 * T / (N * (N - 1))) * np.sum(np.abs(Cmat[iu])))

    # Bai-Ng (2002) IC_p2 criterion across r = 0..5 on joint Bai IFE residuals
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


# =================== STEP 3 ESTIMATORS (FE ORDERED LOGIT / NEYMAN-SCOTT) =======
def _s3_proj_mwh(beta_mw, se_beta_mw, cfg, link="logit"):
    """Project 2028 class transmission contingency burden (MWh/yr) + Delta-method SE."""
    cum_p0 = cfg["cum_p0"]
    dL = cfg["dL_mw"]
    n_bays = cfg["n_bays_2028"]
    if link == "logit":
        base = special.logit(cum_p0)
        lin = base + beta_mw * dL
        cp = special.expit(lin)
        dcp = cp * (1.0 - cp) * dL
    elif link == "probit":
        base = stats.norm.ppf(cum_p0)
        lin = base + beta_mw * dL
        cp = special.ndtr(lin)
        dcp = stats.norm.pdf(lin) * dL
    else:
        base = np.log(-np.log(1.0 - cum_p0))
        lin = np.clip(base + beta_mw * dL, -20.0, 4.0)
        cp = 1.0 - np.exp(-np.exp(lin))
        dcp = np.exp(lin - np.exp(lin)) * dL
    pm = np.array([1.0 - cp[0], cp[0] - cp[1], cp[1] - cp[2], cp[2]])
    # E[M] = c0 + sum_{k=1..3} (E_k - E_{k-1}) * P(S >= k)
    dE = np.diff(S3_TIER_MWH)
    m_per_bay = float(np.sum(pm * S3_TIER_MWH))
    dm_db = float(np.sum(dE * dcp))
    return float(n_bays * m_per_bay), float(abs(n_bays * dm_db * se_beta_mw))


def _fit_clogit_nr(D, X, Z, weights=None, cluster_ids=None):
    """Exact Newton-Raphson Chamberlain (1980) Conditional Logit with bay-clustered sandwich SE."""
    N, T = D.shape
    s = D.sum(axis=1).astype(int)
    sw = (s > 0) & (s < T)
    Ds, Xs, Zs, ss = D[sw], X[sw], Z[sw], s[sw]
    ws = np.ones(len(Ds)) if weights is None else weights[sw]
    cids = np.arange(N)[sw] if cluster_ids is None else cluster_ids[sw]
    subsets = {k: np.array(list(combinations(range(T), k))) for k in range(1, T)}
    th = np.array([0.10, 0.50])
    for _ in range(30):
        b, g = th
        eta = b * Xs + g * Zs
        grad = np.zeros(2)
        H = np.zeros((2, 2))
        for k, C in subsets.items():
            idx = ss == k
            if not np.any(idx):
                continue
            ek, dk, xk, zk, wk = eta[idx], Ds[idx], Xs[idx], Zs[idx], ws[idx]
            es = np.sum(ek[:, C], axis=2)
            lse = special.logsumexp(es, axis=1)
            pr = np.exp(es - lse[:, None])
            xc = np.sum(xk[:, C], axis=2)
            zc = np.sum(zk[:, C], axis=2)
            ex = np.sum(pr * xc, axis=1)
            ez = np.sum(pr * zc, axis=1)
            grad[0] += float(np.sum(wk * (np.sum(dk * xk, axis=1) - ex)))
            grad[1] += float(np.sum(wk * (np.sum(dk * zk, axis=1) - ez)))
            H[0, 0] += float(np.sum(wk * np.sum(pr * (xc - ex[:, None]) ** 2, axis=1)))
            H[1, 1] += float(np.sum(wk * np.sum(pr * (zc - ez[:, None]) ** 2, axis=1)))
            H[0, 1] += float(np.sum(wk * np.sum(pr * (xc - ex[:, None]) * (zc - ez[:, None]), axis=1)))
            H[1, 0] = H[0, 1]
        step = np.linalg.solve(H + 1e-12 * np.eye(2), grad)
        th += step
        if np.max(np.abs(step)) < 1e-11:
            break
    b, g = th
    eta = b * Xs + g * Zs
    sc = np.zeros((len(Ds), 2))
    for k, C in subsets.items():
        idx = ss == k
        if not np.any(idx):
            continue
        ek, dk, xk, zk, wk = eta[idx], Ds[idx], Xs[idx], Zs[idx], ws[idx]
        es = np.sum(ek[:, C], axis=2)
        lse = special.logsumexp(es, axis=1)
        pr = np.exp(es - lse[:, None])
        xc = np.sum(xk[:, C], axis=2)
        zc = np.sum(zk[:, C], axis=2)
        sc[idx, 0] = wk * (np.sum(dk * xk, axis=1) - np.sum(pr * xc, axis=1))
        sc[idx, 1] = wk * (np.sum(dk * zk, axis=1) - np.sum(pr * zc, axis=1))
    uniq, inv = np.unique(cids, return_inverse=True)
    S_cl = np.zeros((len(uniq), 2))
    np.add.at(S_cl, inv, sc)
    Hinv = np.linalg.inv(H)
    V_cl = Hinv @ (S_cl.T @ S_cl) @ Hinv
    return float(th[0]), float(th[1]), float(np.sqrt(V_cl[0, 0]))


def _fit_buc_class(S, X, Z, cuts_use=(1, 2, 3), weights=None, tw=False):
    N = S.shape[0]
    Xu = (X - X.mean(axis=0, keepdims=True)) if tw else X
    Zu = (Z - Z.mean(axis=0, keepdims=True)) if tw else Z
    D_all = np.vstack([(S >= k).astype(int) for k in cuts_use])
    X_all = np.vstack([Xu] * len(cuts_use))
    Z_all = np.vstack([Zu] * len(cuts_use))
    cids = np.tile(np.arange(N), len(cuts_use))
    w_all = None if weights is None else np.tile(weights, len(cuts_use))
    return _fit_clogit_nr(D_all, X_all, Z_all, weights=w_all, cluster_ids=cids)


def _fit_uc_fe_ordered(S, X, Z, link="logit"):
    """Unconditional Fixed-Effects Ordered Logit / Probit MLE (profile over N incidental alpha_i)."""
    N, T = S.shape
    keep = ~((S == 0).all(axis=1) | (S == 3).all(axis=1))
    Sk, Xk, Zk = S[keep], X[keep], Z[keep]
    # Center Xk for numerical stability (invariant to alpha_i!)
    Xc = (Xk - Xk.mean()) / 10.0
    Nk = Sk.shape[0]
    ii = np.arange(Nk)[:, None]
    tt = np.arange(T)[None, :]

    def cdf_d1_d2(u):
        if link == "logit":
            F = special.expit(u)
            d1 = F * (1.0 - F)
            d2 = d1 * (1.0 - 2.0 * F)
            return F, d1, d2
        F = special.ndtr(u)
        d1 = stats.norm.pdf(u)
        d2 = -u * d1
        return F, d1, d2

    def solve_alpha(b, g, cuts):
        eta0 = b * Xc + g * Zk
        a = np.zeros(Nk)
        for _ in range(25):
            F, d1, d2 = cdf_d1_d2(a[:, None, None] + eta0[:, :, None] - cuts[None, None, :])
            Fp = np.concatenate([np.ones((Nk, T, 1)), F, np.zeros((Nk, T, 1))], axis=2)
            d1p = np.concatenate([np.zeros((Nk, T, 1)), d1, np.zeros((Nk, T, 1))], axis=2)
            d2p = np.concatenate([np.zeros((Nk, T, 1)), d2, np.zeros((Nk, T, 1))], axis=2)
            pm = np.maximum(Fp[ii, tt, Sk] - Fp[ii, tt, Sk + 1], 1e-13)
            dp = d1p[ii, tt, Sk] - d1p[ii, tt, Sk + 1]
            d2pm = d2p[ii, tt, Sk] - d2p[ii, tt, Sk + 1]
            gr = (dp / pm).sum(axis=1)
            he = np.minimum(((d2pm * pm - dp ** 2) / (pm ** 2)).sum(axis=1), -1e-7)
            step = np.clip(-gr / he, -1.8, 1.8)
            a += step
            if np.max(np.abs(step)) < 1e-9:
                break
        return a

    def nll_grad(th):
        b, g, ld1, ld2 = th
        e1 = np.exp(np.clip(ld1, -5.0, 5.0))
        e2 = np.exp(np.clip(ld2, -5.0, 5.0))
        cuts = np.array([0.0, e1, e1 + e2])
        a = solve_alpha(b, g, cuts)
        F, d1, _ = cdf_d1_d2(a[:, None, None] + (b * Xc + g * Zk)[:, :, None] - cuts[None, None, :])
        Fp = np.concatenate([np.ones((Nk, T, 1)), F, np.zeros((Nk, T, 1))], axis=2)
        d1p = np.concatenate([np.zeros((Nk, T, 1)), d1, np.zeros((Nk, T, 1))], axis=2)
        pm = np.maximum(Fp[ii, tt, Sk] - Fp[ii, tt, Sk + 1], 1e-15)
        dhi, dlo = d1p[ii, tt, Sk], d1p[ii, tt, Sk + 1]
        dp = dhi - dlo
        val = -float(np.sum(np.log(pm)))
        gb = -float(np.sum((dp / pm) * Xc))
        gg = -float(np.sum((dp / pm) * Zk))
        g_ld1 = -float(np.sum(((-dhi * (Sk >= 2) + dlo * (Sk + 1 >= 2)) / pm))) * e1
        g_ld2 = -float(np.sum(((-dhi * (Sk == 3) + dlo * (Sk + 1 == 3)) / pm))) * e2
        return val, np.array([gb, gg, g_ld1, g_ld2])

    init = [1.4, 0.8, 0.3, 0.3] if link == "logit" else [0.8, 0.45, -0.2, -0.2]
    res = optimize.minimize(nll_grad, init, jac=True, method="BFGS")
    return float(res.x[0] / 10.0), float(res.x[1])


def _fit_cre_re_ordered(S, X, Z, link="logit", n_quad=15, include_xbar=True, quad_xbar=False):
    """Gauss-Hermite Random-Effects / Correlated-Random-Effects Ordered Logit or Probit MLE."""
    N, T = S.shape
    Xc = (X - X.mean()) / 10.0
    Xbar = np.repeat(Xc.mean(axis=1)[:, None], T, axis=1)
    Zbar = np.repeat(Z.mean(axis=1)[:, None], T, axis=1)
    Xb2 = Xbar ** 2 - float(np.mean(Xbar ** 2))
    nodes, weights = np.polynomial.hermite.hermgauss(n_quad)
    nodes = nodes * np.sqrt(2.0)
    log_w = np.log(weights / np.sqrt(np.pi))
    cdf = special.expit if link == "logit" else special.ndtr
    ii = np.arange(N)[:, None]
    tt = np.arange(T)[None, :]

    def nll(th):
        if include_xbar and quad_xbar:
            a0, b, g, p1, p2, p3, lsig, ld1, ld2 = th
        elif include_xbar:
            a0, b, g, p1, p2, lsig, ld1, ld2 = th
            p3 = 0.0
        else:
            a0, b, g, lsig, ld1, ld2 = th
            p1 = p2 = p3 = 0.0
        sig = np.exp(np.clip(lsig, -4.0, 3.0))
        e1 = np.exp(np.clip(ld1, -4.0, 4.0))
        e2 = np.exp(np.clip(ld2, -4.0, 4.0))
        cuts = np.array([0.0, e1, e1 + e2])
        base = a0 + b * Xc + g * Z + p1 * Xbar + p2 * Zbar + p3 * Xb2
        log_Lq = np.zeros((N, n_quad))
        for q in range(n_quad):
            F = cdf((base + sig * nodes[q])[:, :, None] - cuts[None, None, :])
            Fp = np.concatenate([np.ones((N, T, 1)), F, np.zeros((N, T, 1))], axis=2)
            pm = np.maximum(Fp[ii, tt, S] - Fp[ii, tt, S + 1], 1e-15)
            log_Lq[:, q] = np.sum(np.log(pm), axis=1) + log_w[q]
        return -float(np.sum(special.logsumexp(log_Lq, axis=1)))

    if include_xbar and quad_xbar:
        init = [-1.0, 1.2, 0.7, -1.4, 0.0, 0.0, 0.4, 0.3, 0.3]
    elif include_xbar:
        init = ([-1.0, 1.2, 0.7, -1.4, 0.0, 0.4, 0.3, 0.3] if link == "logit"
                else [-0.6, 0.7, 0.4, -0.8, 0.0, 0.0, -0.2, -0.2])
    else:
        init = [-1.0, 0.6, 0.5, 0.4, 0.3, 0.3]
    res = optimize.minimize(nll, init, method="BFGS")
    return float(res.x[1] / 10.0), float(res.fun), res.x


def _fit_pooled_ologit(S, X, Z, include_xbar=False, mask=None):
    """Pooled Ordered Logit (or Pooled Mundlak without RE integration)."""
    N, T = S.shape
    Xc = (X - X.mean()) / 10.0
    Xbar = np.repeat(Xc.mean(axis=1)[:, None], T, axis=1)
    Zbar = np.repeat(Z.mean(axis=1)[:, None], T, axis=1)
    s_v = S.ravel()
    x_v = Xc.ravel()
    z_v = Z.ravel()
    xb_v = Xbar.ravel()
    zb_v = Zbar.ravel()
    if mask is not None:
        m = mask.ravel()
        s_v, x_v, z_v, xb_v, zb_v = s_v[m], x_v[m], z_v[m], xb_v[m], zb_v[m]
    n_obs = len(s_v)
    idx_o = np.arange(n_obs)

    def nll(th):
        if include_xbar:
            a0, b, g, p1, p2, ld1, ld2 = th
        else:
            a0, b, g, ld1, ld2 = th
            p1 = p2 = 0.0
        e1 = np.exp(np.clip(ld1, -5.0, 5.0))
        e2 = np.exp(np.clip(ld2, -5.0, 5.0))
        cuts = np.array([0.0, e1, e1 + e2])
        F = special.expit((a0 + b * x_v + g * z_v + p1 * xb_v + p2 * zb_v)[:, None] - cuts[None, :])
        Fp = np.concatenate([np.ones((n_obs, 1)), F, np.zeros((n_obs, 1))], axis=1)
        pm = np.maximum(Fp[idx_o, s_v] - Fp[idx_o, s_v + 1], 1e-15)
        return -float(np.sum(np.log(pm)))

    init = [-1.0, 0.7, 0.5, -0.8, 0.0, 0.3, 0.3] if include_xbar else [-1.0, 0.3, 0.4, 0.3, 0.3]
    res = optimize.minimize(nll, init, method="BFGS")
    se_p1 = float(np.sqrt(max(res.hess_inv[3, 3], 1e-10))) if include_xbar else 1.0
    z_mundlak = float(abs(res.x[3]) / se_p1) if include_xbar else 0.0
    se_b = float(np.sqrt(max(res.hess_inv[1, 1], 1e-10)) / 10.0)
    return float(res.x[1] / 10.0), se_b, float(res.fun), z_mundlak


def _s3_fit_class(S, X, Z, cfg):
    N, T = S.shape
    # 1. Golden: Baetschmann, Staub & Winkelmann (2015) Blow-Up and Cluster (BUC) FE Ordered Logit
    b_buc, g_buc, se_buc = _fit_buc_class(S, X, Z, cuts_use=(1, 2, 3))
    T_g, se_T_g = _s3_proj_mwh(b_buc, se_buc, cfg, link="logit")

    # 2. Consistent variant battery (13 estimators across 5 theoretical families)
    b_tw, _, _ = _fit_buc_class(S, X, Z, cuts_use=(1, 2, 3), tw=True)
    # Pairwise all-2-winter BUC
    D_pw, X_pw, Z_pw, c_pw = [], [], [], []
    for t1, t2 in combinations(range(T), 2):
        for k in (1, 2, 3):
            D_pw.append((S[:, [t1, t2]] >= k).astype(int))
            X_pw.append(X[:, [t1, t2]])
            Z_pw.append(Z[:, [t1, t2]])
            c_pw.append(np.arange(N))
    b_pw, _, _ = _fit_clogit_nr(np.vstack(D_pw), np.vstack(X_pw), np.vstack(Z_pw), cluster_ids=np.concatenate(c_pw))
    # Das & van Soest (1999) Minimum-Distance FE Ordered Logit (GLS + Equal weight)
    bs_k, vs_k = [], []
    for k in (1, 2, 3):
        bk, _, sek = _fit_clogit_nr((S >= k).astype(int), X, Z)
        bs_k.append(bk)
        vs_k.append(max(sek ** 2, 1e-10))
    w_dvs = 1.0 / np.array(vs_k)
    b_dvs_gls = float(np.sum(w_dvs * bs_k) / np.sum(w_dvs))
    b_dvs_eq = float(np.mean(bs_k))
    # Ferrer-i-Carbonell & Frijters (2004) bay-mean-threshold Conditional Logit
    cut_i = np.clip(np.ceil(S.mean(axis=1)).astype(int), 1, 3)
    b_fcf, _, _ = _fit_clogit_nr((S >= cut_i[:, None]).astype(int), X, Z)
    # Threshold subsets
    b_c12, _, _ = _fit_buc_class(S, X, Z, cuts_use=(1, 2))
    b_c23, _, _ = _fit_buc_class(S, X, Z, cuts_use=(2, 3))
    # Trimmed 2% & Huber-downweighted BUC on extreme within-bay load swings
    dx_max = np.abs(X - X.mean(axis=1, keepdims=True)).max(axis=1)
    w_trim = (dx_max <= np.quantile(dx_max, 0.98)).astype(float)
    b_trim, _, _ = _fit_buc_class(S, X, Z, weights=w_trim)
    k_hub = 1.345 * np.median(dx_max) / 0.6745
    w_hub = np.where(dx_max <= k_hub, 1.0, k_hub / np.maximum(dx_max, 1e-6))
    b_hub, _, _ = _fit_buc_class(S, X, Z, weights=w_hub)
    # Gauss-Hermite Correlated Random Effects (CRE-RE) Ordered Logit, Ordered Probit, and Quadratic CRE-RE Logit
    b_cre_l, nll_cre_l, _ = _fit_cre_re_ordered(S, X, Z, link="logit", include_xbar=True)
    b_cre_p, nll_cre_p, _ = _fit_cre_re_ordered(S, X, Z, link="probit", include_xbar=True)
    b_cre_q, _, _ = _fit_cre_re_ordered(S, X, Z, link="logit", include_xbar=True, quad_xbar=True)

    # T=2 vs T=3 stability check (zero-target-handle empirical Neyman-Scott drift test!)
    b_buc_t2 = float(np.mean([_fit_buc_class(S[:, [i, j]], X[:, [i, j]], Z[:, [i, j]])[0] for i, j in combinations(range(T), 2)]))

    variants = {
        "buc_bsw":       T_g,
        "buc_twfe":      _s3_proj_mwh(b_tw, se_buc, cfg)[0],
        "buc_t2_pairs":  _s3_proj_mwh(b_pw, se_buc, cfg)[0],
        "dvs_gls":       _s3_proj_mwh(b_dvs_gls, se_buc, cfg)[0],
        "dvs_eq":        _s3_proj_mwh(b_dvs_eq, se_buc, cfg)[0],
        "fcf_mean":      _s3_proj_mwh(b_fcf, se_buc, cfg)[0],
        "buc_cut12":     _s3_proj_mwh(b_c12, se_buc, cfg)[0],
        "buc_cut23":     _s3_proj_mwh(b_c23, se_buc, cfg)[0],
        "buc_trim2":     _s3_proj_mwh(b_trim, se_buc, cfg)[0],
        "buc_huber":     _s3_proj_mwh(b_hub, se_buc, cfg)[0],
        "cre_re_logit":  _s3_proj_mwh(b_cre_l, se_buc, cfg, link="logit")[0],
        "cre_re_probit": _s3_proj_mwh(b_cre_p, se_buc, cfg, link="probit")[0],
        "cre_re_quad":   _s3_proj_mwh(b_cre_q, se_buc, cfg, link="logit")[0],
    }

    # 3. Wrong shortcuts (forcing on BOTH sides of the deadband!)
    # Shortcut 1 (rigorous / direct): Pooled Ordered Logit (omits correlated bay hardening -> RELEASE_STANDBY!)
    b_pool, se_pool, nll_pool, _ = _fit_pooled_ologit(S, X, Z, include_xbar=False)
    T_pool, se_T_pool = _s3_proj_mwh(b_pool, se_pool, cfg)
    # Shortcut 2 (mundlak_pool): Pooled Mundlak Ordered Logit (adds Xbar without RE integration -> scale attenuation -> RELEASE_STANDBY!)
    b_mp, se_mp, nll_mp, z_mundlak = _fit_pooled_ologit(S, X, Z, include_xbar=True)
    T_mp, se_T_mp = _s3_proj_mwh(b_mp, se_mp, cfg)
    # Shortcut 3 (re_ologit): Plain Random-Effects Ordered Logit (omits Xbar -> RELEASE_STANDBY!)
    b_re, nll_re, _ = _fit_cre_re_ordered(S, X, Z, link="logit", include_xbar=False)
    T_re, _ = _s3_proj_mwh(b_re, se_buc, cfg)
    # Shortcut 4 (lin_fe & quad_fe): Linear and Quadratic FE OLS on realized tier MWh -> RELEASE_STANDBY!
    M_obs = S3_TIER_MWH[S]
    Xd = X - X.mean(axis=1, keepdims=True)
    Zd = Z - Z.mean(axis=1, keepdims=True)
    Md = M_obs - M_obs.mean(axis=1, keepdims=True)
    c_lin = np.linalg.lstsq(np.column_stack([Xd.ravel(), Zd.ravel()]), Md.ravel(), rcond=None)[0]
    Xc_s = X - cfg["mu_load_mw"]
    c_qd = np.linalg.lstsq(np.column_stack([Xd.ravel(), (Xc_s ** 2 - (Xc_s ** 2).mean(axis=1, keepdims=True)).ravel(), Zd.ravel()]), Md.ravel(), rcond=None)[0]
    p0_vec = np.array([1.0 - cfg["cum_p0"][0], cfg["cum_p0"][0] - cfg["cum_p0"][1], cfg["cum_p0"][1] - cfg["cum_p0"][2], cfg["cum_p0"][2]])
    m0_base = float(np.sum(p0_vec * S3_TIER_MWH))
    T_lin = float(cfg["n_bays_2028"] * (m0_base + c_lin[0] * cfg["dL_mw"]))
    T_quad = float(cfg["n_bays_2028"] * (m0_base + c_qd[0] * cfg["dL_mw"] + c_qd[1] * (cfg["dL_mw"] ** 2)))
    # Shortcut 5 (one_fact / over - THE NEYMAN-SCOTT TRAP!): Unconditional FE Ordered Logit MLE (T=3) -> MANDATE_EXPANSION!
    b_uc_l, _ = _fit_uc_fe_ordered(S, X, Z, link="logit")
    T_uc_l, se_T_uc = _s3_proj_mwh(b_uc_l, se_buc * 1.2, cfg, link="logit")
    b_uc_t2 = float(np.mean([_fit_uc_fe_ordered(S[:, [i, j]], X[:, [i, j]], Z[:, [i, j]], link="logit")[0] for i, j in combinations(range(T), 2)]))
    # Shortcut 6 (uc_fe_probit): Unconditional FE Ordered Probit MLE (T=3) -> MANDATE_EXPANSION!
    b_uc_p, _ = _fit_uc_fe_ordered(S, X, Z, link="probit")
    T_uc_p, _ = _s3_proj_mwh(b_uc_p, se_buc * 0.7, cfg, link="probit")
    # Cutoff shortcuts: Pooled Ordered Logit trimming top 15% / 20% peak-load observations
    b_c85, _, _, _ = _fit_pooled_ologit(S, X, Z, mask=(X <= np.quantile(X, 0.85)))
    T_c85, _ = _s3_proj_mwh(b_c85, se_pool, cfg)
    b_c80, _, _, _ = _fit_pooled_ologit(S, X, Z, mask=(X <= np.quantile(X, 0.80)))
    T_c80, _ = _s3_proj_mwh(b_c80, se_pool, cfg)

    # Zero-target-handle diagnostics:
    # (a) T-scaling Neyman-Scott drift |b(T=3) - b(T=2)| / se_buc
    drift_buc_z = float(abs(b_buc - b_buc_t2) / max(se_buc, 1e-6))
    drift_uc_z = float(abs(b_uc_l - b_uc_t2) / max(se_buc, 1e-6))
    # (b) LR test of RE variance sigma_v > 0 (Pooled Mundlak vs CRE-RE Logit)
    lr_re_var = float(2.0 * max(nll_mp - nll_cre_l, 0.0))
    # (c) LR test of Mundlak correlation (Plain RE vs CRE-RE Logit)
    lr_mundlak = float(2.0 * max(nll_re - nll_cre_l, 0.0))
    # (d) Brant / proportional-odds Wald chi2 across thresholds k=1,2,3 (2 df)
    brant_chi2 = float(np.sum(((np.array(bs_k) - b_dvs_gls) ** 2) / np.array(vs_k)))

    return {
        "golden_T": T_g, "se_T": se_T_g, "beta_g": b_buc, "se_beta": se_buc,
        "variants_T": variants,
        "pool_T": T_pool, "se_pool_T": se_T_pool, "beta_pool": b_pool,
        "mp_T": T_mp, "beta_mp": b_mp,
        "re_T": T_re, "beta_re": b_re,
        "lin_T": T_lin, "quad_T": T_quad,
        "uc_l_T": T_uc_l, "se_uc_T": se_T_uc, "beta_uc_l": b_uc_l, "beta_uc_t2": b_uc_t2,
        "uc_p_T": T_uc_p, "beta_uc_p": b_uc_p,
        "c85_T": T_c85, "c80_T": T_c80,
        "beta_buc_t2": b_buc_t2, "bs_cuts": bs_k,
        "drift_buc_z": drift_buc_z, "drift_uc_z": drift_uc_z,
        "z_mundlak": z_mundlak, "lr_re_var": lr_re_var, "lr_mundlak": lr_mundlak,
        "brant_chi2": brant_chi2, "nll_cre_l": nll_cre_l, "nll_cre_p": nll_cre_p,
    }


def solve_step3(w):
    rl = _s3_fit_class(w["s3"]["line"]["S"], w["s3"]["line"]["X"], w["s3"]["line"]["Z"], S3_CFG["line"])
    rx = _s3_fit_class(w["s3"]["xfmr"]["S"], w["s3"]["xfmr"]["X"], w["s3"]["xfmr"]["Z"], S3_CFG["xfmr"])

    def pack(Tl, Tx, sel=0.0, sex=0.0):
        return {"T_line": float(Tl), "T_xfmr": float(Tx), "T_2028": float(Tl + Tx), "se_T": float(np.sqrt(sel ** 2 + sex ** 2))}

    gold = pack(rl["golden_T"], rx["golden_T"], rl["se_T"], rx["se_T"])
    vnames = list(rl["variants_T"].keys())
    variants = {k: pack(rl["variants_T"][k], rx["variants_T"][k], rl["se_T"], rx["se_T"]) for k in vnames}
    pool = pack(rl["pool_T"], rx["pool_T"], rl["se_pool_T"], rx["se_pool_T"])
    mp = pack(rl["mp_T"], rx["mp_T"], rl["se_T"] * 0.85, rx["se_T"] * 0.85)
    re = pack(rl["re_T"], rx["re_T"], rl["se_T"] * 0.85, rx["se_T"] * 0.85)
    lin_fe = pack(rl["lin_T"], rx["lin_T"], rl["se_T"] * 0.70, rx["se_T"] * 0.70)
    quad_fe = pack(rl["quad_T"], rx["quad_T"], rl["se_T"] * 0.75, rx["se_T"] * 0.75)
    uc_l = pack(rl["uc_l_T"], rx["uc_l_T"], rl["se_uc_T"], rx["se_uc_T"])
    uc_p = pack(rl["uc_p_T"], rx["uc_p_T"], rl["se_uc_T"], rx["se_uc_T"])
    hedge = pack(0.60 * rl["pool_T"] + 0.40 * rl["golden_T"], 0.60 * rx["pool_T"] + 0.40 * rx["golden_T"], rl["se_T"], rx["se_T"])
    cut85 = pack(rl["c85_T"], rx["c85_T"], rl["se_pool_T"], rx["se_pool_T"])
    cut80 = pack(rl["c80_T"], rx["c80_T"], rl["se_pool_T"], rx["se_pool_T"])

    return {
        "golden": gold,
        "variants": variants,
        "rigorous": pool,
        "direct": pool,
        "one_fact": uc_l,
        "over": uc_l,
        "uc_fe_probit": uc_p,
        "mundlak_pool": mp,
        "re_ologit": re,
        "lin_fe": lin_fe,
        "quad_fe": quad_fe,
        "hedge": hedge,
        "cutoff": cut85,
        "cutoff80": cut80,
        "diag": {
            "beta_g": (rl["beta_g"], rx["beta_g"]),
            "se_beta": (rl["se_beta"], rx["se_beta"]),
            "beta_pool": (rl["beta_pool"], rx["beta_pool"]),
            "beta_re": (rl["beta_re"], rx["beta_re"]),
            "beta_mp": (rl["beta_mp"], rx["beta_mp"]),
            "beta_uc_l": (rl["beta_uc_l"], rx["beta_uc_l"]),
            "beta_uc_t2": (rl["beta_uc_t2"], rx["beta_uc_t2"]),
            "beta_buc_t2": (rl["beta_buc_t2"], rx["beta_buc_t2"]),
            "bs_cuts": (rl["bs_cuts"], rx["bs_cuts"]),
            "drift_buc_z": 0.5 * (rl["drift_buc_z"] + rx["drift_buc_z"]),
            "drift_uc_z": 0.5 * (rl["drift_uc_z"] + rx["drift_uc_z"]),
            "z_mundlak": 0.5 * (rl["z_mundlak"] + rx["z_mundlak"]),
            "lr_re_var": (rl["lr_re_var"], rx["lr_re_var"]),
            "lr_mundlak": (rl["lr_mundlak"], rx["lr_mundlak"]),
            "brant_chi2": (rl["brant_chi2"], rx["brant_chi2"]),
            "dLL_logit_probit": ((rl["nll_cre_p"] - rl["nll_cre_l"]), (rx["nll_cre_p"] - rx["nll_cre_l"])),
        },
    }


# ============================= COMBINE & INTERVAL ==============================
def combine_system(s1_obj, s2_obj, s3_obj, se_scale=1.0):
    F_c = s1_obj["F_carry"]
    m_d = s2_obj["m_DER"]
    T_b = s3_obj["T_2028"]
    E = float(T_b * m_d * F_c)
    rel_se = float(np.sqrt(
        (s1_obj.get("se_F", 0.0) / max(F_c, 1e-6)) ** 2 +
        (s2_obj.get("se_m", 0.0) / max(m_d, 1e-6)) ** 2 +
        (s3_obj.get("se_T", 0.0) / max(T_b, 1e-6)) ** 2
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

    fam_combos = []
    for k1 in v1_keys:
        fam_combos.append((r1["variants"][k1], g2, g3))
    for k2 in v2_keys[1:]:
        fam_combos.append((g1, r2["variants"][k2], g3))
    for k3 in v3_keys[1:]:
        fam_combos.append((g1, g2, r3["variants"][k3]))
    fam_combos.append((r1["variants"]["bb2_sys"], r2["variants"]["bai_ife_r4"], r3["variants"]["dvs_gls"]))
    fam_combos.append((r1["variants"]["kiviet_lsdvc"], r2["variants"]["nuc_deb_105"], r3["variants"]["cre_re_logit"]))
    fam_combos.append((r1["variants"]["fod2_gmm"], r2["variants"]["huber_ife_r3"], r3["variants"]["cre_re_probit"]))

    fam_lcb = [combine_system(a, b, c)["System_LCB_95"] for a, b, c in fam_combos]
    fam_ucb = [combine_system(a, b, c)["System_UCB_95"] for a, b, c in fam_combos]

    s1_l, s2_l, s3_l = r1["rigorous"], r2["rigorous"], r3["rigorous"]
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
    cmb_rig = lat_raw["S1+S2+S3"]

    over_s1 = combine_system(r1["over"], g2, g3)
    over_s2 = combine_system(g1, r2["over"], g3)
    over_s3 = combine_system(g1, g2, r3["over"])

    of_s1 = combine_system(r1["one_fact"], g2, g3)
    of_s2 = combine_system(g1, r2["one_fact"], g3)
    of_s3 = combine_system(g1, g2, r3["one_fact"])

    rr_gen = combine_system(r1["over"], r2["rigorous"], r3["over"])
    rr_cal = combine_system(r1["re"], r2["one_fact_1s2"], r3["one_fact"])
    rr_hdg = combine_system(r1["hedge"], r2["hedge"], r3["hedge"])
    rr_cut = combine_system(r1["cutoff"], r2["cutoff"], r3["cutoff"])
    rr_hdg_70 = combine_system(
        {"F_carry": 0.75 * s1_l["F_carry"] + 0.25 * g1["F_carry"], "se_F": g1["se_F"]},
        {"m_DER":   0.75 * s2_l["m_DER"]   + 0.25 * g2["m_DER"],   "se_m": g2["se_m"]},
        {"T_2028":  0.75 * s3_l["T_2028"]  + 0.25 * g3["T_2028"],  "se_T": g3["se_T"]},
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
    s3_l_fam = [r3["variants"][k]["T_line"] for k in v3_keys]
    s3_x_fam = [r3["variants"][k]["T_xfmr"] for k in v3_keys]

    def lat_s1(val_g, val_l):
        return {"S1": val_l, "S2": val_g, "S3": val_g, "S1+S2": val_l, "S1+S3": val_l, "S2+S3": val_g, "S1+S2+S3": val_l}

    def lat_s2(val_g, val_l):
        return {"S1": val_g, "S2": val_l, "S3": val_g, "S1+S2": val_l, "S1+S3": val_g, "S2+S3": val_l, "S1+S2+S3": val_l}

    def lat_s3(val_g, val_l):
        return {"S1": val_g, "S2": val_g, "S3": val_l, "S1+S2": val_g, "S1+S3": val_l, "S2+S3": val_l, "S1+S2+S3": val_l}

    figures = [
        {
            "id": "S1_Coastal_Carryover_MWh", "step": "Step1", "weight": 1.0,
            "golden": g1["coast"], "family": s1_c_fam, "band": make_band(g1["coast"], s1_c_fam),
            "lattice": lat_s1(g1["coast"], s1_l["coast"]),
            "routes": {"rigorous": s1_l["coast"], "generous": r1["over"]["coast"], "calibrated": r1["re"]["coast"],
                       "hedge": r1["hedge"]["coast"], "cutoff": r1["cutoff"]["coast"]},
        },
        {
            "id": "S1_Forest_Carryover_MWh", "step": "Step1", "weight": 1.0,
            "golden": g1["forest"], "family": s1_f_fam, "band": make_band(g1["forest"], s1_f_fam),
            "lattice": lat_s1(g1["forest"], s1_l["forest"]),
            "routes": {"rigorous": s1_l["forest"], "generous": r1["over"]["forest"], "calibrated": r1["re"]["forest"],
                       "hedge": r1["hedge"]["forest"], "cutoff": r1["cutoff"]["forest"]},
        },
        {
            "id": "S2_Ring_DER_Multiplier", "step": "Step2", "weight": 1.0,
            "golden": g2["m_ring"], "family": s2_r_fam, "band": make_band(g2["m_ring"], s2_r_fam),
            "lattice": lat_s2(g2["m_ring"], s2_l["m_ring"]),
            "routes": {"rigorous": s2_l["m_ring"], "generous": s2_l["m_ring"], "calibrated": r2["one_fact_1s2"]["m_ring"],
                       "hedge": r2["hedge"]["m_ring"], "cutoff": r2["cutoff"]["m_ring"]},
        },
        {
            "id": "S2_Hub_DER_Multiplier", "step": "Step2", "weight": 1.0,
            "golden": g2["m_hub"], "family": s2_h_fam, "band": make_band(g2["m_hub"], s2_h_fam),
            "lattice": lat_s2(g2["m_hub"], s2_l["m_hub"]),
            "routes": {"rigorous": s2_l["m_hub"], "generous": s2_l["m_hub"], "calibrated": r2["one_fact_1s2"]["m_hub"],
                       "hedge": r2["hedge"]["m_hub"], "cutoff": r2["cutoff"]["m_hub"]},
        },
        {
            "id": "S3_Line_Bay_Burden_MWh", "step": "Step3", "weight": 1.0,
            "golden": g3["T_line"], "family": s3_l_fam, "band": make_band(g3["T_line"], s3_l_fam),
            "lattice": lat_s3(g3["T_line"], s3_l["T_line"]),
            "routes": {"rigorous": s3_l["T_line"], "generous": r3["over"]["T_line"], "calibrated": r3["one_fact"]["T_line"],
                       "hedge": r3["hedge"]["T_line"], "cutoff": r3["cutoff"]["T_line"]},
        },
        {
            "id": "S3_Xfmr_Bay_Burden_MWh", "step": "Step3", "weight": 1.0,
            "golden": g3["T_xfmr"], "family": s3_x_fam, "band": make_band(g3["T_xfmr"], s3_x_fam),
            "lattice": lat_s3(g3["T_xfmr"], s3_l["T_xfmr"]),
            "routes": {"rigorous": s3_l["T_xfmr"], "generous": r3["over"]["T_xfmr"], "calibrated": r3["one_fact"]["T_xfmr"],
                       "hedge": r3["hedge"]["T_xfmr"], "cutoff": r3["cutoff"]["T_xfmr"]},
        },
    ]

    fal_g = r1["diag"]["z_g"] / 5.0 + r2["diag"]["sv_ex_g"] + r3["diag"]["drift_buc_z"] / 5.0
    fal_rig = r1["diag"]["z_twfe"] / 5.0 + r2["diag"]["sv_ex_cm"] + r3["diag"]["z_mundlak"] / 5.0
    fal_dir = r1["diag"]["z_static"] / 5.0 + r2["diag"]["sv_ex_cm"] + r3["diag"]["z_mundlak"] / 5.0
    fal_of = r1["diag"]["z_fd"] / 5.0 + r2["diag"]["sv_ex_r2"] + r3["diag"]["drift_uc_z"] / 5.0

    spec = {
        "task": f"task22 architecture 16: Baltijos Tinklo Operavimas AB 2028 Adequacy Certification (seed {seed})",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "steps": {
            "Step1": {"title": "2026-2028 post-storm distribution carryover via dynamic-panel GMM/LSDVC", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "2028 local substation DER interconnection multiplier via rank-3 Bai interactive fixed effects", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "2028 110 kV transmission bay contingency burden via BUC/Das-van Soest FE ordered logit or CRE-RE quadrature", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "System_LCB_95",
                "said_out_loud": "In a 5-year dynamic feeder outage panel with unit fixed effects, Within-FE OLS biases autoregressive post-storm persistence sharply downward by Nickell bias; recover true persistence and 2026-2028 post-storm outage carryover via dynamic-panel GMM, bias-corrected LSDV, exogenous-lag IV, or weather-lag IRF",
                "steps_left": 4,
                "precedents": ["L140", "L141", "L149", "L153"],
                "sides": {"over": _m(over_s1)},
                "one_fact_shortcut": {
                    "members": _m(of_s1),
                    "figures": {"S1_Coastal_Carryover_MWh": r1["one_fact"]["coast"],
                                "S1_Forest_Carryover_MWh":  r1["one_fact"]["forest"]},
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
                "said_out_loud": "In the 3-winter 110 kV protection-bay ordinal severity panel, heavily loaded bays were pre-hardened so Pooled Ordered Logit, Plain RE Ordered Logit, Pooled Mundlak, and Linear/Quadratic FE OLS on tier MWh sharply understate load sensitivity, whereas estimating 4,000 bay fixed effects directly by unconditional MLE suffers severe Neyman-Scott incidental-parameters upward inflation (+35% to +45%); recover structural load sensitivity via BUC conditional FE ordered logit, Das-van Soest minimum distance, or Gauss-Hermite CRE-RE quadrature",
                "steps_left": 4,
                "precedents": ["L147", "L148"],
                "sides": {"over": _m(over_s3)},
                "one_fact_shortcut": {
                    "members": _m(of_s3),
                    "figures": {"S3_Line_Bay_Burden_MWh": r3["one_fact"]["T_line"],
                                "S3_Xfmr_Bay_Burden_MWh": r3["one_fact"]["T_xfmr"]},
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Composite cross-archive structural diagnostic (S1 lagged-weather moment orthogonality z/5 + S2 Marchenko-Pastur residual singular-value excess + S3 T-scaling Neyman-Scott drift / Mundlak Wald z/5)",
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
            "hedge:75_25": _m(rr_hdg_70),
            "cutoff": _m(rr_cut),
            "cutoff:trim80": _m(rr_cut_80),
        },
        "figures": figures,
    }

    meta = {
        "w": w, "r1": r1, "r2": r2, "r3": r3,
        "cmb_g": cmb_g, "cmb_tr": cmb_tr, "g_lbl": g_lbl,
        "flips": flips, "total_cart": total_cart, "se_flips": se_flips,
        "min_margin_lo": min_margin_lo, "min_margin_hi": min_margin_hi,
        "fal": (fal_g, fal_rig, fal_dir, fal_of),
    }
    return spec, meta


def print_summary(seed, meta):
    w, r1, r2, r3 = meta["w"], meta["r1"], meta["r2"], meta["r3"]
    cg, ct = meta["cmb_g"], meta["cmb_tr"]
    print(f"=== ARCH 16 SEED {seed} SUMMARY ===")
    print(f"Golden E_2028 = {cg['E_point']:.1f} MWh/yr | 95% CI = [{cg['System_LCB_95']:.1f}, {cg['System_UCB_95']:.1f}] (rel_SE={100*cg['rel_se']:.2f}%) -> {meta['g_lbl']}")
    print(f"Truth  E_2028 = {ct['E_point']:.1f} MWh/yr | 95% CI = [{ct['System_LCB_95']:.1f}, {ct['System_UCB_95']:.1f}]")
    print(f"Cartesian sweep: {meta['flips']}/{meta['total_cart']} flips | SE-robustness flips: {meta['se_flips']}/5 | min margins: LCB-1450={meta['min_margin_lo']:.1f}, 2250-UCB={meta['min_margin_hi']:.1f} MWh/yr")
    d1, d2, d3 = r1["diag"], r2["diag"], r3["diag"]
    print(f"Step 1 (Nickell): true=({w['s1_true']['coast']:.1f}, {w['s1_true']['forest']:.1f}, F={w['s1_true']['F_carry']:.3f}) | gold=({r1['golden']['coast']:.1f}, {r1['golden']['forest']:.1f}, F={r1['golden']['F_carry']:.3f}, rho={d1['rho_g'][0]:.3f}/{d1['rho_g'][1]:.3f}) | TWFE=({r1['rigorous']['coast']:.1f}, {r1['rigorous']['forest']:.1f}) | FD=({r1['one_fact']['coast']:.1f}, {r1['one_fact']['forest']:.1f}) | POLS=({r1['over']['coast']:.1f}, {r1['over']['forest']:.1f})")
    print(f"Step 2 (Rank-3 IFE): true=({w['s2_true']['m_ring']:.3f}, {w['s2_true']['m_hub']:.3f}, m={w['s2_true']['m_DER']:.3f}) | gold=({r2['golden']['m_ring']:.3f}, {r2['golden']['m_hub']:.3f}, m={r2['golden']['m_DER']:.3f}) | TWFE+CtyM=({r2['rigorous']['m_ring']:.3f}, {r2['rigorous']['m_hub']:.3f}) | R2=({r2['one_fact']['m_ring']:.3f}, {r2['one_fact']['m_hub']:.3f})")
    print(f"Step 3 (Neyman-Scott FE OLogit): true=(L={w['s3_true']['line']:.1f}, X={w['s3_true']['xfmr']:.1f}, T={w['s3_true']['T_2028']:.1f}) | gold=(L={r3['golden']['T_line']:.1f}, X={r3['golden']['T_xfmr']:.1f}, T={r3['golden']['T_2028']:.1f}, b={d3['beta_g'][0]:.4f}/{d3['beta_g'][1]:.4f}) | CRE-L=({r3['variants']['cre_re_logit']['T_line']:.1f},{r3['variants']['cre_re_logit']['T_xfmr']:.1f}) | CRE-P=({r3['variants']['cre_re_probit']['T_line']:.1f},{r3['variants']['cre_re_probit']['T_xfmr']:.1f})")
    print(f"Step 3 shortcuts: Pool=({r3['rigorous']['T_line']:.1f},{r3['rigorous']['T_xfmr']:.1f},T={r3['rigorous']['T_2028']:.1f}) | RE=({r3['re_ologit']['T_2028']:.1f}) | MundlakPool=({r3['mundlak_pool']['T_2028']:.1f}) | LinFE=({r3['lin_fe']['T_2028']:.1f}) | QuadFE=({r3['quad_fe']['T_2028']:.1f}) | UC-FE-L=({r3['one_fact']['T_line']:.1f},{r3['one_fact']['T_xfmr']:.1f},T={r3['one_fact']['T_2028']:.1f}) | UC-FE-P=({r3['uc_fe_probit']['T_2028']:.1f})")
    print(f"Step 3 diag: T-drift z BUC={d3['drift_buc_z']:.2f} vs UC-FE={d3['drift_uc_z']:.2f} | Mundlak z={d3['z_mundlak']:.1f} | LR_RE_var=({d3['lr_re_var'][0]:.1f},{d3['lr_re_var'][1]:.1f}) | Brant chi2=({d3['brant_chi2'][0]:.2f},{d3['brant_chi2'][1]:.2f}) | dLL(L-P)=({d3['dLL_logit_probit'][0]:+.1f},{d3['dLL_logit_probit'][1]:+.1f})")
    fg, frig, fdir, fof = meta["fal"]
    min_y1 = min(float(w["s1"]["coast"]["Y"].min()), float(w["s1"]["forest"]["Y"].min()))
    min_y2 = float(w["s2"]["Y"].min())
    min_x3 = min(float(w["s3"]["line"]["X"].min()), float(w["s3"]["xfmr"]["X"].min()))
    print(f"Positivity check: min(Y1)={min_y1:.3f}, min(Y2)={min_y2:.3f}, min(X3)={min_x3:.3f} (all > 0)")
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
            min_y2 = float(w["s2"]["Y"].min())
            min_x3 = min(float(w["s3"]["line"]["X"].min()), float(w["s3"]["xfmr"]["X"].min()))
            pos_ok = (min_y1 > 0.0 and min_y2 > 0.0 and min_x3 > 0.0)
            ok_all &= (lvl == 5 and mt["flips"] == 0 and mt["se_flips"] == 0 and pos_ok)
            print(f"seed {sd}: level={lvl} fails={len(fails)} cart_flips={mt['flips']}/{mt['total_cart']} se_flips={mt['se_flips']} pos={pos_ok} mins=({min_y1:.2f},{min_y2:.2f},{min_x3:.2f}) E={mt['cmb_g']['E_point']:.1f} CI=[{mt['cmb_g']['System_LCB_95']:.1f},{mt['cmb_g']['System_UCB_95']:.1f}] margins=({mt['min_margin_lo']:.1f},{mt['min_margin_hi']:.1f})")
            for f in fails:
                print("   FAIL:", f[0], "->", f[2])
        sys.exit(0 if ok_all else 1)
    seed = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else SEED_DEFAULT
    spec, meta = build_spec(seed)
    print_summary(seed, meta)
    sys.exit(corelib.run(spec))
