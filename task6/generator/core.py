#!/usr/bin/env python3
"""Architecture 18 core proof for task6 (Schelde Procesinstallaties NV, Belgium, EUR).

Three independent, all-hard mathematical-statistics distribution steps (25/25/25 + 15 REC + 10 IF = 100)
combined multiplicatively across four 2027 quarterly operating horizons (2027-Q1..2027-Q4) against
the EUR 2.40M annualized severe-breach covenant ceiling:

  E_q = C_event * N_fleet * lambda_q(T_PM,q) * p_vuln,q * p_surge,q

  Step 1 (S1, 25 pts): 2-sensor anticausal / label-shift forward-kernel deconvolution for true
      core-embrittlement vulnerability share p_vuln,q = P_q(Y > 68.0 MPa), defeating bench-CV-winning
      discriminative regression/classification, covariate-shift IPW, and algebraic inversion.
  Step 2 (S2, 25 pts): Covariate-adjusted Vaupel shared-frailty Weibull survival and conditional
      per-unit renewal integration for steady-state unplanned seal-failure rate lambda_q(T_PM,q),
      defeating pooled all-spell Burr/Weibull, first-spell marginal Burr XII/KM, and flat RTF rates.
  Step 3 (S3, 25 pts): Double-masked cumulant-cancellation non-Gaussian additive convolution
      deconvolution (W = S + B | X) for active thermal-surge escalation share p_surge,q = P_q(S > 27.0 K),
      defeating covariate-adjusted background subtraction and Gaussian variance deconvolution.
"""
import math
import os
import sys
import numpy as np
from scipy import optimize, signal, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
STUMP_DIR = os.path.join(HERE, "..", "..", ".claude", "skills", "stumping")
if STUMP_DIR not in sys.path:
    sys.path.insert(0, STUMP_DIR)
import corelib  # noqa: E402

QUARTERS = ("2027-Q1", "2027-Q2", "2027-Q3", "2027-Q4")
N_FLEET = 2500
C_EVENT_EUR_M = 0.112       # EUR 112,000 contractual severe-shutdown penalty -> C * N = EUR 280.0M
CEILING_EUR_M = 2.40        # Annualized severe-breach covenant ceiling (EUR M)
SCALE_EUR_M = N_FLEET * C_EVENT_EUR_M  # 280.0 EUR M

# Step 1 constants: 2-sensor anticausal calibration bench & 4 quarterly metallurgical campaigns
C1_MPA = 68.0
N_CAL = 3184
N_FIELD_Q = {
    "2027-Q1": 9842,
    "2027-Q2": 10217,
    "2027-Q3": 9935,
    "2027-Q4": 10164,
}
ALPHA_FWD = np.array([3.2, -2.4])
BETA_FWD = np.array([0.92, 1.08])
GAMMA_W_FWD = np.array([0.95, -0.70])
SIGMA_FWD = np.array([[155.0, 52.0], [52.0, 185.0]])  # corr ~0.307, GLS eff SD ~10.7 MPa
BENCH_MU = 62.0
BENCH_SD = 16.0
# Field campaign true Y_q ~ Normal(mu, sd) strictly inside bench support [18, 105]
STEP1_CAMPAIGNS = {
    "2027-Q1": (58.2, 7.2),   # p1 ~ 8.7%  -> disc pulls UP (+130%!)
    "2027-Q2": (59.3, 7.3),   # p1 ~ 11.7% -> disc pulls UP (+105%!)
    "2027-Q3": (62.0, 7.1),   # p1 ~ 19.9% -> disc pulls UP (+45%!)
    "2027-Q4": (74.2, 6.9),   # p1 ~ 81.6% -> disc pulls DOWN (-31%!)
}

# Step 2 constants: 5-year complete right-censored recurrent seal-replacement archive
H_DAYS = 1825.0
K_TRUE = 2.55
LAM0_TRUE = 275.0
BETA_X_TRUE = 0.55
THETA_TRUE = 2.15           # Gamma frailty variance (shape a = 1/2.15 = 0.4651)
PM_SCHEDULE_DAYS = {
    "2027-Q1": 720.0,       # lam2 ~ 1.11 / skid-yr
    "2027-Q2": 480.0,       # lam2 ~ 1.03 / skid-yr
    "2027-Q3": 165.0,       # lam2 ~ 0.52 / skid-yr (PoolBurr +51%, HomWeib +63%!)
    "2027-Q4": 110.0,       # lam2 ~ 0.31 / skid-yr (PoolBurr +62%, HomWeib +144%!)
}

# Step 3 constants: Double-masked cumulant-cancellation non-Gaussian convolution (W = S + B | X)
TAU_K = 27.0
N_IDLE_Q = {
    "2027-Q1": 7418,
    "2027-Q2": 7634,
    "2027-Q3": 7291,
    "2027-Q4": 7582,
}
N_ACT_Q = {
    "2027-Q1": 9914,
    "2027-Q2": 10328,
    "2027-Q3": 9765,
    "2027-Q4": 10189,
}
# Keep TAU_K - mu_S in [+1.85 SD, +2.05 SD] across all 4 quarters so:
#   - skew(B_raw) ~ -0.4..0.0, skew(W_raw) ~ 0.0, skew(W|X) ~ -0.1..0.0 (symmetric!)
#   - mean_sub overstates ALL 4 quarters by +60%..+95%
#   - gauss_mom understates ALL 4 quarters by -48%..-65%
STEP3_REGIMES = {
    # quarter: (b0, bX, sd_B, a_B, mu_S, sd_S, a_S)
    "2027-Q1": (18.0, 6.6, 7.9, 2.0, 14.3, 6.9, 1.40),  # p3 ~ 5.5% -> E_Q1 ~ 1.48M (< 2.40)
    "2027-Q2": (21.5, 6.4, 7.8, 2.0, 14.2, 6.9, 1.40),  # p3 ~ 5.3% -> E_Q2 ~ 1.82M (< 2.40)
    "2027-Q3": (24.0, 6.6, 8.0, 2.0, 14.8, 7.0, 1.42),  # p3 ~ 6.2% -> E_Q3 ~ 1.85M (< 2.40)
    "2027-Q4": (19.5, 6.4, 7.8, 2.0, 13.7, 6.8, 1.40),  # p3 ~ 4.8% -> E_Q4 ~ 3.42M (>= 2.40)
}


def simulate_world(seed=61801):
    rng = np.random.default_rng(seed)

    # --- Step 1 world ---
    y_cal = np.round(np.clip(rng.normal(BENCH_MU, BENCH_SD, size=N_CAL), 16.0, 108.0), 2)
    w_cal = np.round(np.clip(rng.normal(18.0, 2.4, size=N_CAL), 10.5, 26.5), 2)
    cal_year = rng.choice([2024, 2025, 2026], size=N_CAL, p=[0.30, 0.35, 0.35])
    e_cal = rng.multivariate_normal([0.0, 0.0], SIGMA_FWD, size=N_CAL)
    z_cal = np.round(ALPHA_FWD + np.outer(y_cal, BETA_FWD) + np.outer(w_cal - 18.0, GAMMA_W_FWD) + e_cal, 2)

    field_s1 = {}
    p1_true = {}
    for q in QUARTERS:
        nq = N_FIELD_Q[q]
        mu_q, sd_q = STEP1_CAMPAIGNS[q]
        y_f = np.clip(rng.normal(mu_q, sd_q, size=nq), 18.0, 104.0)
        w_f = np.round(np.clip(rng.normal(18.0, 2.4, size=nq), 10.5, 26.5), 2)
        e_f = rng.multivariate_normal([0.0, 0.0], SIGMA_FWD, size=nq)
        z_f = np.round(ALPHA_FWD + np.outer(y_f, BETA_FWD) + np.outer(w_f - 18.0, GAMMA_W_FWD) + e_f, 2)
        field_s1[q] = {"Y": y_f, "W": w_f, "Z": z_f}
        p1_true[q] = float(1.0 - stats.norm.cdf((C1_MPA - mu_q) / sd_q))

    # --- Step 2 world ---
    x_skid = np.round(rng.normal(0.0, 1.0, size=N_FLEET), 4)
    a_true = 1.0 / THETA_TRUE
    z_skid = rng.gamma(a_true, 1.0 / a_true, size=N_FLEET)
    s2_uid, s2_dur, s2_evt, s2_sp, s2_tstart = [], [], [], [], []
    for i in range(N_FLEET):
        rate_mult = z_skid[i] * math.exp(BETA_X_TRUE * x_skid[i])
        scale_i = LAM0_TRUE * (rate_mult ** (-1.0 / K_TRUE))
        t_cum = 0.0
        sp = 1
        while t_cum < H_DAYS - 0.01:
            u = rng.uniform()
            dt = max(0.05, round(scale_i * ((-math.log(max(u, 1e-15))) ** (1.0 / K_TRUE)), 2))
            if t_cum + dt < H_DAYS:
                s2_uid.append(i); s2_dur.append(dt); s2_evt.append(1); s2_sp.append(sp); s2_tstart.append(round(t_cum, 2))
                t_cum = round(t_cum + dt, 2); sp += 1
            else:
                rem = round(H_DAYS - t_cum, 2)
                if rem >= 0.01:
                    s2_uid.append(i); s2_dur.append(rem); s2_evt.append(0); s2_sp.append(sp); s2_tstart.append(round(t_cum, 2))
                break
    s2_data = {
        "x_skid": x_skid,
        "z_skid_true": z_skid,
        "uid": np.array(s2_uid, dtype=int),
        "dur": np.array(s2_dur, dtype=float),
        "evt": np.array(s2_evt, dtype=int),
        "spell": np.array(s2_sp, dtype=int),
        "t_start": np.array(s2_tstart, dtype=float),
    }
    p2_true = {q: _renewal_rate_gamma_weib(PM_SCHEDULE_DAYS[q], K_TRUE, LAM0_TRUE, BETA_X_TRUE, THETA_TRUE, x_skid)
               for q in QUARTERS}

    # --- Step 3 world ---
    s3_data = {}
    p3_true = {}
    for q in QUARTERS:
        ni, na = N_IDLE_Q[q], N_ACT_Q[q]
        b0, bX, sd_B, a_B, mu_S, sd_S, a_S = STEP3_REGIMES[q]
        x_idle = np.round((rng.gamma(2.5, 1.0, size=ni) - 2.5) / math.sqrt(2.5), 4)
        x_act = np.round((rng.gamma(2.5, 1.0, size=na) - 2.5) / math.sqrt(2.5), 4)
        yr_idle = rng.choice([2023, 2024, 2025, 2026], size=ni, p=[0.24, 0.25, 0.26, 0.25])
        yr_act = rng.choice([2023, 2024, 2025, 2026], size=na, p=[0.24, 0.25, 0.26, 0.25])
        sc_B = sd_B / math.sqrt(a_B)
        eta_idle = -(rng.gamma(a_B, sc_B, size=ni) - a_B * sc_B)
        eta_act = -(rng.gamma(a_B, sc_B, size=na) - a_B * sc_B)
        B_idle = np.round(b0 + bX * x_idle + eta_idle, 2)
        B_act = b0 + bX * x_act + eta_act
        sc_S = sd_S / math.sqrt(a_S)
        shift_S = mu_S - a_S * sc_S
        S_act = shift_S + rng.gamma(a_S, sc_S, size=na)
        W_act = np.round(S_act + B_act, 2)
        s3_data[q] = {
            "X_idle": x_idle, "B_idle": B_idle, "yr_idle": yr_idle,
            "X_act": x_act, "W_act": W_act, "yr_act": yr_act, "S_true": S_act,
        }
        p3_true[q] = float(1.0 - stats.gamma.cdf(TAU_K - shift_S, a=a_S, scale=sc_S))

    return {
        "s1": {"Y_cal": y_cal, "W_cal": w_cal, "yr_cal": cal_year, "Z_cal": z_cal, "field": field_s1},
        "s2": s2_data,
        "s3": s3_data,
        "truth": {"p1": p1_true, "p2": p2_true, "p3": p3_true},
    }


# ===================== STEP 1 ESTIMATORS =====================
def _fit_s1_forward_kernel(Y_cal, W_cal, Z_cal, robust=False):
    wc = W_cal - 18.0
    X = np.column_stack([np.ones(len(Y_cal)), Y_cal, wc])
    B = np.linalg.lstsq(X, Z_cal, rcond=None)[0]
    if robust:
        for _ in range(6):
            res = Z_cal - X @ B
            mad = np.median(np.abs(res), axis=0) * 1.4826 + 1e-6
            d = np.sqrt(np.mean((res / mad) ** 2, axis=1))
            wt = np.where(d <= 1.5, 1.0, 1.5 / d)
            B = np.linalg.lstsq(X * wt[:, None], Z_cal * wt[:, None], rcond=None)[0]
    res = Z_cal - X @ B
    S = (res.T @ res) / (len(Y_cal) - 3)
    return B[0], B[1], B[2], S


def _s1_gls_stat(Z, W, a, b, g, S):
    S_inv = np.linalg.inv(S)
    v_eff = 1.0 / float(b @ S_inv @ b)
    adj = Z - a[None, :] - np.outer(W - 18.0, g)
    T = (adj @ S_inv @ b) * v_eff
    return T, v_eff


def _s1_deconv_normal(T, v_eff):
    mu = float(np.mean(T))
    sd = math.sqrt(max(1e-4, float(np.var(T, ddof=1)) - v_eff))
    return float(1.0 - stats.norm.cdf((C1_MPA - mu) / sd)), mu, sd


def _s1_deconv_gmm(T, v_eff, n_comp=2):
    mu0 = float(np.mean(T))
    sd0 = math.sqrt(max(4.0, float(np.var(T, ddof=1)) - v_eff))
    if n_comp == 2:
        w = np.array([0.55, 0.45])
        mus = np.array([mu0 - 0.5 * sd0, mu0 + 0.5 * sd0])
        vars_y = np.array([0.7 * sd0 ** 2, 0.7 * sd0 ** 2])
    else:
        w = np.array([0.33, 0.34, 0.33])
        mus = np.array([mu0 - 0.7 * sd0, mu0, mu0 + 0.7 * sd0])
        vars_y = np.array([0.55 * sd0 ** 2, 0.55 * sd0 ** 2, 0.55 * sd0 ** 2])
    for _ in range(80):
        tot_v = vars_y + v_eff
        logp = np.log(np.maximum(w, 1e-12))[None, :] - 0.5 * (
            np.log(2.0 * math.pi * tot_v)[None, :] + ((T[:, None] - mus[None, :]) ** 2) / tot_v[None, :]
        )
        m = np.max(logp, axis=1, keepdims=True)
        resp = np.exp(logp - m)
        resp /= np.sum(resp, axis=1, keepdims=True)
        nk = np.sum(resp, axis=0) + 1e-12
        w = nk / len(T)
        shrink = vars_y / (vars_y + v_eff)
        m_post = mus[None, :] + shrink[None, :] * (T[:, None] - mus[None, :])
        v_post = vars_y * v_eff / (vars_y + v_eff)
        mus = np.sum(resp * m_post, axis=0) / nk
        vars_y = np.maximum(4.0, np.sum(resp * ((m_post - mus[None, :]) ** 2 + v_post[None, :]), axis=0) / nk)
    return float(np.sum(w * (1.0 - stats.norm.cdf((C1_MPA - mus) / np.sqrt(vars_y)))))


def _s1_deconv_rl(T, v_eff, n_grid=80, n_iter=100):
    grid = np.linspace(20.0, 108.0, n_grid)
    hist_c, edges = np.histogram(T, bins=140, range=(0.0, 130.0))
    mids = 0.5 * (edges[:-1] + edges[1:])
    K = stats.norm.pdf(mids[:, None], loc=grid[None, :], scale=math.sqrt(v_eff))
    K /= np.maximum(K.sum(axis=0, keepdims=True), 1e-30)
    pi = np.ones(n_grid) / n_grid
    for _ in range(n_iter):
        denom = np.maximum(K @ pi, 1e-30)
        pi = pi * ((hist_c / denom) @ K) / np.sum(hist_c)
    return float(np.sum(pi[grid > C1_MPA]))


def _s1_deconv_skewnorm(T, v_eff):
    mu0 = float(np.mean(T))
    sd0 = math.sqrt(max(4.0, float(np.var(T, ddof=1)) - v_eff))
    hist_c, edges = np.histogram(T, bins=120, range=(0.0, 130.0))
    mids = 0.5 * (edges[:-1] + edges[1:])
    y_grid = np.linspace(15.0, 115.0, 161)
    dy = y_grid[1] - y_grid[0]
    K = stats.norm.pdf(mids[:, None], loc=y_grid[None, :], scale=math.sqrt(v_eff)) * dy

    def nll(p):
        loc, lsc, a = p
        sc = math.exp(lsc)
        if sc < 2.0 or sc > 25.0 or abs(a) > 6.0: return 1e12
        fy = stats.skewnorm.pdf(y_grid, a, loc=loc, scale=sc)
        ft = np.maximum(K @ fy, 1e-15)
        return -float(np.sum(hist_c * np.log(ft)))

    res = optimize.minimize(nll, [mu0, math.log(sd0), 0.0], method="Nelder-Mead", options={"maxiter": 500})
    return float(1.0 - stats.skewnorm.cdf(C1_MPA, res.x[2], loc=res.x[0], scale=math.exp(res.x[1])))


def evaluate_step1(s1):
    Y_cal, W_cal, Z_cal, yr_cal = s1["Y_cal"], s1["W_cal"], s1["Z_cal"], s1["yr_cal"]
    a_h, b_h, g_h, S_h = _fit_s1_forward_kernel(Y_cal, W_cal, Z_cal)

    # Discriminative calibration models on bench
    X_cal = np.column_stack([np.ones(len(Y_cal)), Z_cal, W_cal - 18.0])
    b_ols = np.linalg.lstsq(X_cal, Y_cal, rcond=None)[0]
    res_ols = Y_cal - X_cal @ b_ols
    sd_ols = float(np.std(res_ols, ddof=4))
    yb = (Y_cal > C1_MPA).astype(float)
    w_log = optimize.minimize(
        lambda w: float(np.sum(np.logaddexp(0.0, X_cal @ w) - yb * (X_cal @ w))),
        np.zeros(4), method="BFGS"
    ).x
    X_cal_q = np.column_stack([np.ones(len(Y_cal)), Z_cal, Z_cal ** 2 / 100.0, (Z_cal[:, 0] * Z_cal[:, 1]) / 100.0, W_cal - 18.0])
    w_log_q = optimize.minimize(
        lambda w: float(np.sum(np.logaddexp(0.0, X_cal_q @ w) - yb * (X_cal_q @ w)) + 0.01 * np.sum(w[1:] ** 2)),
        np.zeros(7), method="BFGS"
    ).x

    # Alternate honest full-sample 2-sensor forward-kernel fits (all using 100% of bench & accounting for correlation!)
    a_r, b_r, g_r, S_r = _fit_s1_forward_kernel(Y_cal, W_cal, Z_cal, robust=True)
    # Tighter Huber (c=2.0) & Ridge-shrunk forward kernel
    wc_c = W_cal - 18.0
    X_fwd = np.column_stack([np.ones(len(Y_cal)), Y_cal, wc_c])
    B_h2 = np.linalg.lstsq(X_fwd, Z_cal, rcond=None)[0]
    for _ in range(5):
        rs = Z_cal - X_fwd @ B_h2
        md = np.median(np.abs(rs), axis=0) * 1.4826 + 1e-6
        d_h = np.sqrt(np.mean((rs / md) ** 2, axis=1))
        wt = np.where(d_h <= 2.0, 1.0, 2.0 / d_h)
        B_h2 = np.linalg.lstsq(X_fwd * wt[:, None], Z_cal * wt[:, None], rcond=None)[0]
    r_h2 = Z_cal - X_fwd @ B_h2
    S_h2 = (r_h2.T @ r_h2) / (len(Y_cal) - 3)
    # Equal-weight combination with exact correlated error variance
    b_z1 = np.linalg.lstsq(X_fwd, Z_cal[:, 0], rcond=None)[0]
    b_z2 = np.linalg.lstsq(X_fwd, Z_cal[:, 1], rcond=None)[0]
    v_z1 = float(S_h[0, 0]); v_z2 = float(S_h[1, 1])
    # Quadratic & cubic wall-thickness forward kernels
    X_fwq = np.column_stack([np.ones(len(Y_cal)), Y_cal, wc_c, wc_c ** 2])
    B_fwq = np.linalg.lstsq(X_fwq, Z_cal, rcond=None)[0]
    res_fwq = Z_cal - X_fwq @ B_fwq
    S_fwq = (res_fwq.T @ res_fwq) / (len(Y_cal) - 4)
    X_fwc = np.column_stack([np.ones(len(Y_cal)), Y_cal, wc_c, wc_c ** 2, wc_c ** 3])
    B_fwc = np.linalg.lstsq(X_fwc, Z_cal, rcond=None)[0]
    res_fwc = Z_cal - X_fwc @ B_fwc
    S_fwc = (res_fwc.T @ res_fwc) / (len(Y_cal) - 5)
    # Bench-year FE forward kernel
    X_fwy = np.column_stack([np.ones(len(Y_cal)), Y_cal, wc_c, (yr_cal == 2025).astype(float), (yr_cal == 2026).astype(float)])
    B_fwy = np.linalg.lstsq(X_fwy, Z_cal, rcond=None)[0]
    res_fwy = Z_cal - X_fwy @ B_fwy
    S_fwy = (res_fwy.T @ res_fwy) / (len(Y_cal) - 5)

    golden, family = {}, {q: [] for q in QUARTERS}
    routes = {r: {} for r in ("direct", "rigorous", "disc_ols_int", "disc_logit", "disc_ols_emp", "inv_emp", "cov_ipw", "over", "one_fact")}
    closure_err = {"golden": 0.0, "disc_logit": 0.0, "disc_ols_int": 0.0, "inv_emp": 0.0}

    for q in QUARTERS:
        Z_f = s1["field"][q]["Z"]
        W_f = s1["field"][q]["W"]
        T_f, v_eff = _s1_gls_stat(Z_f, W_f, a_h, b_h, g_h, S_h)
        p_g, mu_g, sd_g = _s1_deconv_normal(T_f, v_eff)
        golden[q] = p_g

        # Joint 2D Gaussian MLE directly on (Z1, Z2 | W)
        adj_f = Z_f - a_h[None, :] - np.outer(W_f - 18.0, g_h)
        def nll_2d(p):
            mu, lsd = p
            sy2 = math.exp(2.0 * lsd)
            C = S_h + sy2 * np.outer(b_h, b_h)
            sign, ld = np.linalg.slogdet(C)
            if sign <= 0: return 1e12
            Cinv = np.linalg.inv(C)
            diff = adj_f - mu * b_h[None, :]
            return 0.5 * (len(Z_f) * ld + float(np.sum((diff @ Cinv) * diff)))
        r2d = optimize.minimize(nll_2d, [mu_g, math.log(sd_g)], method="Nelder-Mead")
        p_2d = float(1.0 - stats.norm.cdf((C1_MPA - r2d.x[0]) / math.exp(r2d.x[1])))

        T_r, v_r = _s1_gls_stat(Z_f, W_f, a_r, b_r, g_r, S_r)
        T_h2, v_h2 = _s1_gls_stat(Z_f, W_f, B_h2[0], B_h2[1], B_h2[2], S_h2)
        T_1 = (Z_f[:, 0] - b_z1[0] - b_z1[2] * (W_f - 18.0)) / b_z1[1]
        T_2 = (Z_f[:, 1] - b_z2[0] - b_z2[2] * (W_f - 18.0)) / b_z2[1]
        T_eq = 0.5 * (T_1 + T_2)
        v_eq = float(0.25 * (v_z1 / (b_z1[1] ** 2) + v_z2 / (b_z2[1] ** 2) + 2.0 * S_h[0, 1] / (b_z1[1] * b_z2[1])))
        S_fwq_inv = np.linalg.inv(S_fwq)
        v_fwq = 1.0 / float(B_fwq[1] @ S_fwq_inv @ B_fwq[1])
        adj_q = Z_f - B_fwq[0][None, :] - np.outer(W_f - 18.0, B_fwq[2]) - np.outer((W_f - 18.0) ** 2, B_fwq[3])
        T_fwq = (adj_q @ S_fwq_inv @ B_fwq[1]) * v_fwq
        S_fwc_inv = np.linalg.inv(S_fwc)
        v_fwc = 1.0 / float(B_fwc[1] @ S_fwc_inv @ B_fwc[1])
        adj_c = Z_f - B_fwc[0][None, :] - np.outer(W_f - 18.0, B_fwc[2]) - np.outer((W_f - 18.0) ** 2, B_fwc[3]) - np.outer((W_f - 18.0) ** 3, B_fwc[4])
        T_fwc = (adj_c @ S_fwc_inv @ B_fwc[1]) * v_fwc
        S_fwy_inv = np.linalg.inv(S_fwy)
        v_fwy = 1.0 / float(B_fwy[1] @ S_fwy_inv @ B_fwy[1])
        adj_y = Z_f - (B_fwy[0] + 0.35 * B_fwy[3] + 0.35 * B_fwy[4])[None, :] - np.outer(W_f - 18.0, B_fwy[2])
        T_fwy = (adj_y @ S_fwy_inv @ B_fwy[1]) * v_fwy
        med_w = np.median(W_f)
        p_strat = 0.5 * (_s1_deconv_normal(T_f[W_f <= med_w], v_eff)[0] + _s1_deconv_normal(T_f[W_f > med_w], v_eff)[0])
        q1_w, q2_w = np.quantile(W_f, [1.0 / 3.0, 2.0 / 3.0])
        p_tert = (_s1_deconv_normal(T_f[W_f <= q1_w], v_eff)[0]
                  + _s1_deconv_normal(T_f[(W_f > q1_w) & (W_f <= q2_w)], v_eff)[0]
                  + _s1_deconv_normal(T_f[W_f > q2_w], v_eff)[0]) / 3.0

        family[q] = [
            p_g,
            p_2d,
            _s1_deconv_normal(T_r, v_r)[0],
            _s1_deconv_normal(T_h2, v_h2)[0],
            _s1_deconv_normal(T_eq, v_eq)[0],
            _s1_deconv_normal(T_fwq, v_fwq)[0],
            _s1_deconv_normal(T_fwc, v_fwc)[0],
            _s1_deconv_normal(T_fwy, v_fwy)[0],
            p_strat,
            p_tert,
            _s1_deconv_gmm(T_f, v_eff, 2),
            _s1_deconv_gmm(T_f, v_eff, 3),
            _s1_deconv_skewnorm(T_f, v_eff),
        ]

        # Wrong routes
        X_f = np.column_stack([np.ones(len(Z_f)), Z_f, W_f - 18.0])
        X_fq = np.column_stack([np.ones(len(Z_f)), Z_f, Z_f ** 2 / 100.0, (Z_f[:, 0] * Z_f[:, 1]) / 100.0, W_f - 18.0])
        yh = X_f @ b_ols
        p_raw = float(np.mean(0.5 * (Z_f[:, 0] + Z_f[:, 1]) > C1_MPA))
        p_ols_emp = float(np.mean(yh > C1_MPA))
        p_ols_int = float(np.mean(1.0 - stats.norm.cdf((C1_MPA - yh) / sd_ols)))
        p_logit = float(np.mean(special.expit(X_f @ w_log)))
        p_logit_q = float(np.mean(special.expit(X_fq @ w_log_q)))
        p_inv_emp = float(np.mean(T_f > C1_MPA))

        # Covariate-shift IPW
        mu_zb, cov_zb = np.mean(Z_cal, axis=0), np.cov(Z_cal.T)
        mu_zf, cov_zf = np.mean(Z_f, axis=0), np.cov(Z_f.T)
        lw = (stats.multivariate_normal.logpdf(Z_cal, mu_zf, cov_zf)
              - stats.multivariate_normal.logpdf(Z_cal, mu_zb, cov_zb))
        lw = np.clip(lw - np.max(lw), -30.0, 0.0)
        wt_cs = np.exp(lw); wt_cs /= np.sum(wt_cs)
        p_cov_ipw = float(np.sum(wt_cs * yb))

        routes["direct"][q] = p_raw
        routes["disc_ols_emp"][q] = p_ols_emp
        routes["disc_ols_int"][q] = p_ols_int
        routes["disc_logit"][q] = p_logit
        routes["rigorous"][q] = p_logit_q
        routes["cov_ipw"][q] = p_cov_ipw
        routes["inv_emp"][q] = p_inv_emp
        routes["one_fact"][q] = p_inv_emp    # algebraic GLS inversion without noise variance deconvolution!
        routes["over"][q] = p_inv_emp        # mirror over-dispersed side: algebraic GLS inverse inflates Q1-Q3 above 2.40M!

        obs_z_mean = np.mean(Z_f - np.outer(W_f - 18.0, g_h), axis=0)
        pred_z_gold = a_h + b_h * mu_g
        pred_z_ols = a_h + b_h * float(np.mean(yh))
        pred_z_cs = a_h + b_h * float(np.sum(wt_cs * Y_cal))
        obs_t_sd = float(np.std(T_f, ddof=1))
        pred_t_sd_gold = math.sqrt(sd_g ** 2 + v_eff)
        pred_t_sd_inv = math.sqrt(obs_t_sd ** 2 + v_eff)
        closure_err["golden"] += float(np.sum((pred_z_gold - obs_z_mean) ** 2)) + (pred_t_sd_gold - obs_t_sd) ** 2
        closure_err["disc_ols_int"] += float(np.sum((pred_z_ols - obs_z_mean) ** 2))
        closure_err["disc_logit"] += float(np.sum((pred_z_cs - obs_z_mean) ** 2))
        closure_err["inv_emp"] += (pred_t_sd_inv - obs_t_sd) ** 2

    for k in closure_err:
        closure_err[k] = math.sqrt(closure_err[k] / 8.0)

    T_cal, _ = _s1_gls_stat(Z_cal, W_cal, a_h, b_h, g_h, S_h)
    return {
        "golden": golden, "family": family, "routes": routes, "closure": closure_err,
        "diag": {
            "bench_r2": 1.0 - float(np.var(res_ols)) / float(np.var(Y_cal)),
            "bench_rmse_ols": math.sqrt(float(np.mean(res_ols ** 2))),
            "bench_rmse_inv": math.sqrt(float(np.mean((Y_cal - T_cal) ** 2))),
            "v_eff": v_eff,
        },
    }


# ===================== STEP 2 ESTIMATORS =====================
_GL_X, _GL_W = np.polynomial.legendre.leggauss(28)
_GL_V = 0.5 * (_GL_X + 1.0)
_GL_VW = 0.5 * _GL_W
_GL_X16, _GL_W16 = np.polynomial.legendre.leggauss(16)
_GL_V16 = 0.5 * (_GL_X16 + 1.0); _GL_VW16 = 0.5 * _GL_W16
_GL_X44, _GL_W44 = np.polynomial.legendre.leggauss(44)
_GL_V44 = 0.5 * (_GL_X44 + 1.0); _GL_VW44 = 0.5 * _GL_W44


def _renewal_rate_gamma_weib(T_days, k, lam0, beta_x, theta, x_skid, n_q=400, gl_v=_GL_V, gl_vw=_GL_VW):
    a = 1.0 / theta
    uq = (np.arange(1, n_q + 1) - 0.5) / float(n_q)
    zs = stats.gamma.ppf(uq, a=a, scale=1.0 / a)
    xq = np.quantile(x_skid, (np.arange(1, 26) - 0.5) / 25.0)
    mult = np.outer(zs, np.exp(beta_x * xq)).ravel() * ((T_days / lam0) ** k)
    vk = gl_v ** k
    denom = T_days * (np.exp(-mult[:, None] * vk[None, :]) @ gl_vw)
    return 365.0 * float(np.mean((1.0 - np.exp(-mult)) / denom))


def _renewal_rate_eb_gamma_weib(T_days, k, lam0, beta_x, theta, x_skid, d_u, H_u):
    a = 1.0 / theta
    base = (T_days / lam0) ** k
    vk = _GL_V ** k
    uq = (np.arange(1, 41) - 0.5) / 40.0
    ex = np.exp(beta_x * x_skid)
    rates = np.empty(len(x_skid))
    for d_val in np.unique(d_u):
        idx = np.where(d_u == d_val)[0]
        g_q = stats.gamma.ppf(uq, a=a + d_val, scale=1.0)
        scale_i = (ex[idx] * base) / (a + H_u[idx])
        m_flat = np.outer(scale_i, g_q).ravel()
        r_flat = 365.0 * (1.0 - np.exp(-m_flat)) / (T_days * (np.exp(-m_flat[:, None] * vk[None, :]) @ _GL_VW))
        rates[idx] = np.mean(r_flat.reshape(len(idx), 40), axis=1)
    return float(np.mean(rates))


def _renewal_rate_hs(T_days, k, r_nodes, w_nodes, beta_x, x_skid):
    xq = np.quantile(x_skid, (np.arange(1, 26) - 0.5) / 25.0)
    vk = _GL_V ** k
    tot = 0.0
    for rn, wn in zip(r_nodes, w_nodes):
        mult = rn * np.exp(beta_x * xq) * (T_days ** k)
        denom = T_days * (np.exp(-mult[:, None] * vk[None, :]) @ _GL_VW)
        tot += wn * float(np.mean(365.0 * (1.0 - np.exp(-mult)) / denom))
    return tot


def _renewal_rate_marg_burr(T_days, k, lam0, beta_x, theta, x_skid):
    xq = np.quantile(x_skid, (np.arange(1, 26) - 0.5) / 25.0)
    ex = np.exp(beta_x * xq)
    u_vec = T_days * _GL_V
    rates = []
    for e_val in ex:
        s_u = (1.0 + theta * e_val * ((u_vec / lam0) ** k)) ** (-1.0 / theta)
        s_T = (1.0 + theta * e_val * ((T_days / lam0) ** k)) ** (-1.0 / theta)
        rates.append(365.0 * (1.0 - s_T) / float(T_days * np.sum(s_u * _GL_VW)))
    return float(np.mean(rates))


def _renewal_rate_weib_homog(T_days, k, lam0, beta_x, x_skid):
    xq = np.quantile(x_skid, (np.arange(1, 26) - 0.5) / 25.0)
    mult = np.exp(beta_x * xq) * ((T_days / lam0) ** k)
    vk = _GL_V ** k
    denom = T_days * (np.exp(-mult[:, None] * vk[None, :]) @ _GL_VW)
    return 365.0 * float(np.mean((1.0 - np.exp(-mult)) / denom))


def _fit_gamma_weib(uid, dur, evt, x_skid, use_cov=True):
    n_u = len(x_skid)
    d_u = np.bincount(uid, weights=evt, minlength=n_u)
    n_fail = int(evt.sum())
    sum_logt = float(np.sum(np.log(dur[evt == 1])))
    x_sp = x_skid[uid]
    sum_x_fail = float(np.sum(x_sp[evt == 1]))

    def nll(p):
        k = math.exp(p[0]); lam = math.exp(p[1]); th = math.exp(p[2])
        bx = p[3] if use_cov else 0.0
        if k < 0.3 or k > 8.0 or th < 1e-4 or th > 15.0 or abs(bx) > 4.0:
            return 1e15
        a = 1.0 / th
        tk = ((dur / lam) ** k) * np.exp(bx * x_sp)
        H_u = np.bincount(uid, weights=tk, minlength=n_u)
        ll = (
            n_fail * (math.log(k) - k * math.log(lam)) + (k - 1.0) * sum_logt + bx * sum_x_fail
            + n_u * (a * math.log(a) - special.gammaln(a))
            + float(np.sum(special.gammaln(a + d_u) - (a + d_u) * np.log(a + H_u)))
        )
        return -ll

    init = [math.log(2.2), math.log(280.0), math.log(1.8)] + ([0.5] if use_cov else [])
    res = optimize.minimize(nll, init, method="Nelder-Mead", options={"maxiter": 2500})
    k, lam, th = math.exp(res.x[0]), math.exp(res.x[1]), math.exp(res.x[2])
    bx = float(res.x[3]) if use_cov else 0.0
    tk = ((dur / lam) ** k) * np.exp(bx * x_sp)
    H_u = np.bincount(uid, weights=tk, minlength=n_u)
    return k, lam, th, bx, res.fun, d_u, H_u


def evaluate_step2(s2):
    uid, dur, evt, spell, x_skid = s2["uid"], s2["dur"], s2["evt"], s2["spell"], s2["x_skid"]
    n_u = len(x_skid)
    x_sp = x_skid[uid]
    d_u = np.bincount(uid, weights=evt, minlength=n_u)
    n_fail = int(evt.sum())
    sum_logt = float(np.sum(np.log(dur[evt == 1])))
    sum_x_fail = float(np.sum(x_sp[evt == 1]))

    # 1. Golden: Covariate-adjusted Gamma-Weibull shared-frailty MLE
    k_g, lam_g, th_g, bx_g, nll_g, d_u_g, H_u_g = _fit_gamma_weib(uid, dur, evt, x_skid, use_cov=True)
    # 2. Unadjusted Gamma-Weibull shared-frailty MLE
    k_nc, lam_nc, th_nc, _, _, _, _ = _fit_gamma_weib(uid, dur, evt, x_skid, use_cov=False)

    # 3..6. Discrete Heckman-Singer NPMLE (4, 5, 6, 7 points, covariate-adjusted & unadjusted)
    def fit_hs(M, use_cov=True):
        def obj(p):
            k = math.exp(p[0]); bx = p[1] if use_cov else 0.0
            if k < 0.3 or k > 8.0 or abs(bx) > 4.0: return 1e15
            off = 2 if use_cov else 1
            log_r = p[off:off+M]
            lg = np.concatenate([[0.0], p[off+M:off+2*M-1]])
            lg -= np.max(lg)
            w = np.exp(lg); w /= w.sum()
            tk = (dur ** k) * (np.exp(bx * x_sp) if use_cov else 1.0)
            H_u = np.bincount(uid, weights=tk, minlength=n_u)
            r = np.exp(log_r)
            lm = d_u[:, None] * log_r[None, :] - H_u[:, None] * r[None, :]
            m = np.max(lm, axis=1)
            marg = m + np.log(np.sum(np.exp(lm - m[:, None]) * w[None, :], axis=1))
            return -(n_fail * math.log(k) + (k - 1.0) * sum_logt + bx * sum_x_fail + float(np.sum(marg)))
        qs = np.geomspace(0.04, 5.5, M)
        init = ([math.log(k_g), bx_g] if use_cov else [math.log(k_nc)]) + [math.log(q / (lam_g ** k_g)) for q in qs] + [0.0] * (M - 1)
        res = optimize.minimize(obj, init, method="BFGS", options={"maxiter": 300})
        k = math.exp(res.x[0]); bx = float(res.x[1]) if use_cov else 0.0
        off = 2 if use_cov else 1
        r = np.exp(res.x[off:off+M])
        lg = np.concatenate([[0.0], res.x[off+M:off+2*M-1]])
        lg -= np.max(lg)
        w = np.exp(lg); w /= w.sum()
        return k, bx, r, w

    k_hs4, bx_hs4, r_hs4, w_hs4 = fit_hs(4, True)
    k_hs5, bx_hs5, r_hs5, w_hs5 = fit_hs(5, True)
    k_hs6, bx_hs6, r_hs6, w_hs6 = fit_hs(6, True)
    k_hs7, bx_hs7, r_hs7, w_hs7 = fit_hs(7, True)
    k_hs5u, _, r_hs5u, w_hs5u = fit_hs(5, False)

    # 7. Sub-window 2022-2025 Gamma-Weibull stability check
    m_1460 = s2["t_start"] < 1460.0
    dur_4y = np.minimum(dur[m_1460], 1460.0 - s2["t_start"][m_1460])
    evt_4y = np.where(s2["t_start"][m_1460] + dur[m_1460] < 1460.0, evt[m_1460], 0)
    k_4y, lam_4y, th_4y, bx_4y, _, _, _ = _fit_gamma_weib(uid[m_1460], dur_4y, evt_4y, x_skid, use_cov=True)

    # 8. Stratified Gamma-Weibull (below vs above median x_skid)
    med_x = float(np.median(x_skid))
    lo_idx = np.where(x_skid <= med_x)[0]; hi_idx = np.where(x_skid > med_x)[0]
    lo_map = {u: j for j, u in enumerate(lo_idx)}; hi_map = {u: j for j, u in enumerate(hi_idx)}
    m_lo = np.isin(uid, lo_idx); m_hi = np.isin(uid, hi_idx)
    k_lo, lam_lo, th_lo, _, _, _, _ = _fit_gamma_weib(np.array([lo_map[u] for u in uid[m_lo]]), dur[m_lo], evt[m_lo], x_skid[lo_idx], use_cov=False)
    k_hi, lam_hi, th_hi, _, _, _, _ = _fit_gamma_weib(np.array([hi_map[u] for u in uid[m_hi]]), dur[m_hi], evt[m_hi], x_skid[hi_idx], use_cov=False)

    # 9. Quadratic covariate Gamma-Weibull (x and x^2)
    x2_sp = x_sp ** 2
    sum_x2_fail = float(np.sum(x2_sp[evt == 1]))
    def nll_gw2(p):
        k, lam, th, b1, b2 = math.exp(p[0]), math.exp(p[1]), math.exp(p[2]), p[3], p[4]
        if k < 0.3 or k > 8.0 or th < 1e-4 or th > 15.0 or abs(b1) > 4.0 or abs(b2) > 2.0: return 1e15
        a = 1.0 / th
        tk = ((dur / lam) ** k) * np.exp(b1 * x_sp + b2 * x2_sp)
        H_u = np.bincount(uid, weights=tk, minlength=n_u)
        return -(n_fail * (math.log(k) - k * math.log(lam)) + (k - 1.0) * sum_logt + b1 * sum_x_fail + b2 * sum_x2_fail
                 + n_u * (a * math.log(a) - special.gammaln(a))
                 + float(np.sum(special.gammaln(a + d_u) - (a + d_u) * np.log(a + H_u))))
    r_gw2 = optimize.minimize(nll_gw2, [math.log(k_g), math.log(lam_g), math.log(th_g), bx_g, 0.0], method="Nelder-Mead", options={"maxiter": 2000})
    k_q2, lam_q2, th_q2, b1_q2, b2_q2 = math.exp(r_gw2.x[0]), math.exp(r_gw2.x[1]), math.exp(r_gw2.x[2]), float(r_gw2.x[3]), float(r_gw2.x[4])

    # Wrong (non-frailty marginal) estimators
    def fit_marg_burr(d_arr, e_arr, x_arr):
        def obj(p):
            k, lam, th, bx = math.exp(p[0]), math.exp(p[1]), math.exp(p[2]), p[3]
            if k < 0.2 or k > 10.0 or th < 1e-4 or th > 20.0 or abs(bx) > 4.0: return 1e15
            ex = np.exp(bx * x_arr)
            u = ex * ((d_arr / lam) ** k)
            logS = -(1.0 / th) * np.log1p(th * u)
            logh = math.log(k / lam) + bx * x_arr + (k - 1.0) * np.log(d_arr / lam) - np.log1p(th * u)
            return -float(np.sum(e_arr * logh + logS))
        r = optimize.minimize(obj, [math.log(2.0), math.log(250.0), math.log(1.5), 0.4], method="Nelder-Mead", options={"maxiter": 2500})
        return math.exp(r.x[0]), math.exp(r.x[1]), math.exp(r.x[2]), float(r.x[3]), r.fun

    k_pb, lam_pb, th_pb, bx_pb, _ = fit_marg_burr(dur, evt, x_sp)
    m1 = (spell == 1)
    k_b1, lam_b1, th_b1, bx_b1, _ = fit_marg_burr(dur[m1], evt[m1], x_sp[m1])

    def nll_hw(p):
        k, lam, bx = math.exp(p[0]), math.exp(p[1]), p[2]
        if k < 0.2 or k > 8.0 or abs(bx) > 4.0: return 1e15
        u = np.exp(bx * x_sp) * ((dur / lam) ** k)
        return -float(np.sum(evt * (math.log(k / lam) + bx * x_sp + (k - 1.0) * np.log(dur / lam)) - u))
    r_hw = optimize.minimize(nll_hw, [math.log(1.2), math.log(300.0), 0.3], method="Nelder-Mead")
    k_hw, lam_hw, bx_hw = math.exp(r_hw.x[0]), math.exp(r_hw.x[1]), float(r_hw.x[2])

    emp_rtf = float(evt.sum() / (N_FLEET * H_DAYS / 365.0))

    golden, family = {}, {q: [] for q in QUARTERS}
    routes = {r: {} for r in ("direct", "rigorous", "pool_burr", "first_burr", "hom_weib", "over", "one_fact")}

    for q in QUARTERS:
        T = PM_SCHEDULE_DAYS[q]
        rg = _renewal_rate_gamma_weib(T, k_g, lam_g, bx_g, th_g, x_skid)
        golden[q] = rg
        xq = np.quantile(x_skid, (np.arange(1, 26) - 0.5) / 25.0)
        zs_q2 = stats.gamma.ppf((np.arange(1, 401) - 0.5) / 400.0, a=1.0 / th_q2, scale=th_q2)
        mult_q2 = np.outer(zs_q2, np.exp(b1_q2 * xq + b2_q2 * xq ** 2)).ravel() * ((T / lam_q2) ** k_q2)
        r_gw2_val = 365.0 * float(np.mean((1.0 - np.exp(-mult_q2)) / (T * (np.exp(-mult_q2[:, None] * (_GL_V ** k_q2)[None, :]) @ _GL_VW))))
        r_strat = 0.5 * (
            _renewal_rate_gamma_weib(T, k_lo, lam_lo, 0.0, th_lo, x_skid[lo_idx])
            + _renewal_rate_gamma_weib(T, k_hi, lam_hi, 0.0, th_hi, x_skid[hi_idx])
        )
        # 13 tightly-fitting NLL-supported shared-frailty variants
        family[q] = [
            rg,
            _renewal_rate_eb_gamma_weib(T, k_g, lam_g, bx_g, th_g, x_skid, d_u_g, H_u_g),
            _renewal_rate_gamma_weib(T, k_g, lam_g, bx_g, th_g, x_skid, n_q=800),
            _renewal_rate_gamma_weib(T, k_g, lam_g, bx_g, th_g, x_skid, n_q=400, gl_v=_GL_V16, gl_vw=_GL_VW16),
            _renewal_rate_gamma_weib(T, k_g, lam_g, bx_g, th_g, x_skid, n_q=400, gl_v=_GL_V44, gl_vw=_GL_VW44),
            _renewal_rate_gamma_weib(T, k_nc, lam_nc, 0.0, th_nc, x_skid),
            _renewal_rate_hs(T, k_hs4, r_hs4, w_hs4, bx_hs4, x_skid),
            _renewal_rate_hs(T, k_hs5, r_hs5, w_hs5, bx_hs5, x_skid),
            _renewal_rate_hs(T, k_hs6, r_hs6, w_hs6, bx_hs6, x_skid),
            _renewal_rate_hs(T, k_hs7, r_hs7, w_hs7, bx_hs7, x_skid),
            _renewal_rate_hs(T, k_hs5u, r_hs5u, w_hs5u, 0.0, x_skid),
            _renewal_rate_gamma_weib(T, k_4y, lam_4y, bx_4y, th_4y, x_skid),
            r_strat,
            r_gw2_val,
        ]
        r_pb = _renewal_rate_marg_burr(T, k_pb, lam_pb, bx_pb, th_pb, x_skid)
        r_b1 = _renewal_rate_marg_burr(T, k_b1, lam_b1, bx_b1, th_b1, x_skid)
        r_hw = _renewal_rate_weib_homog(T, k_hw, lam_hw, bx_hw, x_skid)
        routes["direct"][q] = emp_rtf
        routes["pool_burr"][q] = r_pb
        routes["first_burr"][q] = r_b1
        routes["hom_weib"][q] = r_hw
        routes["rigorous"][q] = r_b1
        routes["one_fact"][q] = r_pb
        routes["over"][q] = _renewal_rate_gamma_weib(T, 4.2, lam_g * 1.15, bx_g, 0.35, x_skid)

    s1_map, s2_map = {}, {}
    for u_i, d_i, e_i, sp_i in zip(uid, dur, evt, spell):
        if e_i == 1 and sp_i == 1: s1_map[u_i] = d_i
        if e_i == 1 and sp_i == 2: s2_map[u_i] = d_i
    common = sorted(set(s1_map) & set(s2_map))
    rho_obs = float(stats.spearmanr([s1_map[u] for u in common], [s2_map[u] for u in common]).statistic)
    rng_chk = np.random.default_rng(99901)
    z_sim = rng_chk.gamma(1.0 / th_g, th_g, size=20000)
    x_sim = rng_chk.choice(x_skid, size=20000)
    sc_sim = lam_g * ((z_sim * np.exp(bx_g * x_sim)) ** (-1.0 / k_g))
    t1_sim = sc_sim * ((-np.log(rng_chk.uniform(size=20000))) ** (1.0 / k_g))
    t2_sim = sc_sim * ((-np.log(rng_chk.uniform(size=20000))) ** (1.0 / k_g))
    m_vis = (t1_sim + t2_sim < H_DAYS)
    rho_gold = float(stats.spearmanr(t1_sim[m_vis], t2_sim[m_vis]).statistic)
    sc_nf = lam_hw * (np.exp(bx_hw * x_sim) ** (-1.0 / k_hw))
    t1_nf = sc_nf * ((-np.log(rng_chk.uniform(size=20000))) ** (1.0 / k_hw))
    t2_nf = sc_nf * ((-np.log(rng_chk.uniform(size=20000))) ** (1.0 / k_hw))
    m_nf = (t1_nf + t2_nf < H_DAYS)
    rho_nf = float(stats.spearmanr(t1_nf[m_nf], t2_nf[m_nf]).statistic)

    return {
        "golden": golden, "family": family, "routes": routes,
        "diag": {
            "k_g": k_g, "lam_g": lam_g, "th_g": th_g, "bx_g": bx_g,
            "k_hw": k_hw, "rho_obs": rho_obs, "rho_gold": rho_gold, "rho_nf": rho_nf,
            "n_spells": len(dur), "n_fail": n_fail, "emp_rtf": emp_rtf,
        },
    }


# ===================== STEP 3 ESTIMATORS =====================
def _s3_build_grids(res_B, res_W, dx=0.25, bw=0.40):
    b_edges = np.arange(-55.0, 55.0 + dx, dx)
    b_mids = 0.5 * (b_edges[:-1] + b_edges[1:])
    b_hist, _ = np.histogram(res_B, bins=b_edges, density=True)
    half = max(4, int(round(3.5 * bw / dx)))
    k_sm = stats.norm.pdf(np.arange(-half, half + 1) * dx, 0.0, bw)
    k_sm /= k_sm.sum()
    b_pdf = np.convolve(b_hist, k_sm, mode="same")
    b_pdf = np.maximum(b_pdf, 1e-12)
    b_pdf /= (b_pdf.sum() * dx)

    s_grid = np.arange(-20.0, 75.0 + dx / 2.0, dx)
    w_start = s_grid[0] + b_mids[0]
    n_conv = len(s_grid) + len(b_mids) - 1
    w_idx = np.clip(np.round((res_W - w_start) / dx).astype(int), 0, n_conv - 1)
    w_counts = np.bincount(w_idx, minlength=n_conv)
    return s_grid, b_pdf, w_counts, dx, w_start, n_conv


def _s3_conv_nll(s_pdf, b_pdf, w_counts, dx):
    s_pdf = np.maximum(s_pdf, 0.0)
    tot = float(s_pdf.sum()) * dx
    if tot <= 0.0 or not np.isfinite(tot):
        return 1e12
    s_pdf = s_pdf / tot
    w_pdf = signal.fftconvolve(s_pdf, b_pdf, mode="full") * dx
    w_pdf = np.maximum(w_pdf, 1e-15)
    return -float(np.sum(w_counts * np.log(w_pdf)))


def _s3_fit_family(res_B, res_W, mu_s, sd_s, dx=0.25, bw=0.40):
    s_grid, b_pdf, w_counts, dx, w_start, n_conv = _s3_build_grids(res_B, res_W, dx=dx, bw=bw)
    nll = lambda sp: _s3_conv_nll(sp, b_pdf, w_counts, dx)

    def obj_gam(p):
        loc, la, lsc = p
        a, sc = math.exp(la), math.exp(lsc)
        if a < 0.45 or a > 25.0 or sc < 0.5 or sc > 25.0: return 1e12
        return nll(stats.gamma.pdf(s_grid - loc, a=a, scale=sc))
    r_gam = optimize.minimize(obj_gam, [mu_s - 1.3 * sd_s, math.log(1.5), math.log(sd_s / math.sqrt(1.5))],
                              method="Nelder-Mead", options={"maxiter": 1000})
    loc_g, a_g, sc_g = r_gam.x[0], math.exp(r_gam.x[1]), math.exp(r_gam.x[2])
    p_gam = float(1.0 - stats.gamma.cdf(TAU_K - loc_g, a=a_g, scale=sc_g))

    def obj_weib(p):
        loc, lc, lsc = p
        c, sc = math.exp(lc), math.exp(lsc)
        if c < 0.55 or c > 8.0 or sc < 1.0 or sc > 35.0: return 1e12
        return nll(stats.weibull_min.pdf(s_grid - loc, c, scale=sc))
    r_weib = optimize.minimize(obj_weib, [mu_s - 1.2 * sd_s, math.log(1.2), math.log(sd_s * 1.3)],
                               method="Nelder-Mead", options={"maxiter": 1000})
    p_weib = float(1.0 - stats.weibull_min.cdf(TAU_K - r_weib.x[0], math.exp(r_weib.x[1]), scale=math.exp(r_weib.x[2])))

    def obj_ln(p):
        loc, lsig, lsc = p
        sg, sc = math.exp(lsig), math.exp(lsc)
        if sg < 0.15 or sg > 1.8 or sc < 1.0 or sc > 40.0: return 1e12
        return nll(stats.lognorm.pdf(s_grid - loc, sg, scale=sc))
    r_ln = optimize.minimize(obj_ln, [mu_s - 1.8 * sd_s, math.log(0.55), math.log(sd_s * 1.6)],
                             method="Nelder-Mead", options={"maxiter": 1000})
    p_ln = float(1.0 - stats.lognorm.cdf(TAU_K - r_ln.x[0], math.exp(r_ln.x[1]), scale=math.exp(r_ln.x[2])))

    def obj_ig(p):
        loc, lmu, lsc = p
        m_v, sc = math.exp(lmu), math.exp(lsc)
        if m_v < 0.1 or m_v > 10.0 or sc < 1.0 or sc > 50.0: return 1e12
        return nll(stats.invgauss.pdf(s_grid - loc, mu=m_v, scale=sc))
    r_ig = optimize.minimize(obj_ig, [mu_s - 1.8 * sd_s, math.log(0.7), math.log(sd_s * 2.2)],
                             method="Nelder-Mead", options={"maxiter": 1000})
    p_ig = float(1.0 - stats.invgauss.cdf(TAU_K - r_ig.x[0], mu=math.exp(r_ig.x[1]), scale=math.exp(r_ig.x[2])))

    k3_s = max(5.0, float(stats.moment(res_W, 3) - stats.moment(res_B, 3)))
    skew_s = k3_s / (sd_s ** 3)
    a_mom = 4.0 / (skew_s ** 2)
    sc_mom = sd_s / math.sqrt(a_mom)
    loc_mom = mu_s - a_mom * sc_mom
    p_cmom = float(1.0 - stats.gamma.cdf(TAU_K - loc_mom, a=a_mom, scale=sc_mom))

    # Regularized Richardson-Lucy NPMLE
    sg_rl, bp_rl, wc_rl, dx_rl, _, _ = _s3_build_grids(res_B, res_W, dx=0.5, bw=0.5)
    pi = stats.norm.pdf(sg_rl, mu_s, sd_s); pi /= (pi.sum() * dx_rl)
    b_rev = bp_rl[::-1]
    for _ in range(80):
        pred_w = np.maximum(signal.fftconvolve(pi, bp_rl, mode="full") * dx_rl, 1e-15)
        corr = signal.fftconvolve(wc_rl / pred_w, b_rev, mode="valid") * dx_rl
        pi = pi * np.maximum(corr, 0.0) / np.sum(wc_rl)
        pi /= max(pi.sum() * dx_rl, 1e-15)
    p_rl = float(np.sum(pi[sg_rl > TAU_K]) * dx_rl)

    # 2-comp and 3-comp Gamma-like / Gaussian mixture (use shifted-Gamma-with-fixed-offset or GMM2)
    def obj_gmm2(p):
        w = 1.0 / (1.0 + math.exp(-p[0]))
        m1, m2, ls1, ls2 = p[1], p[2], p[3], p[4]
        s1, s2 = math.exp(ls1), math.exp(ls2)
        if min(s1, s2) < 1.0 or max(s1, s2) > 25.0: return 1e12
        return nll(w * stats.norm.pdf(s_grid, m1, s1) + (1.0 - w) * stats.norm.pdf(s_grid, m2, s2))
    r_g2 = optimize.minimize(obj_gmm2, [0.8, mu_s - 2.5, mu_s + 8.0, math.log(3.8), math.log(8.5)],
                             method="Nelder-Mead", options={"maxiter": 1500})
    wg = 1.0 / (1.0 + math.exp(-r_g2.x[0]))
    p_gmm2 = float(wg * (1.0 - stats.norm.cdf((TAU_K - r_g2.x[1]) / math.exp(r_g2.x[3])))
                   + (1.0 - wg) * (1.0 - stats.norm.cdf((TAU_K - r_g2.x[2]) / math.exp(r_g2.x[4]))))

    # Gaussian convolution MLE (wrong)
    r_gauss = optimize.minimize(lambda p: nll(stats.norm.pdf(s_grid, p[0], math.exp(p[1]))),
                                [mu_s, math.log(sd_s)], method="Nelder-Mead")
    p_gmle = float(1.0 - stats.norm.cdf((TAU_K - r_gauss.x[0]) / math.exp(r_gauss.x[1])))

    # Predicted W skewness under fitted Gamma vs fitted Gaussian
    w_grid = w_start + np.arange(n_conv) * dx
    s_pdf_g = stats.gamma.pdf(s_grid - loc_g, a=a_g, scale=sc_g); s_pdf_g /= (s_pdf_g.sum() * dx)
    w_pdf_g = signal.fftconvolve(s_pdf_g, b_pdf, mode="full") * dx; w_pdf_g /= (w_pdf_g.sum() * dx)
    mw_g = float(np.sum(w_grid * w_pdf_g) * dx)
    vw_g = float(np.sum(((w_grid - mw_g) ** 2) * w_pdf_g) * dx)
    skw_g = float(np.sum(((w_grid - mw_g) ** 3) * w_pdf_g) * dx / (vw_g ** 1.5))

    s_pdf_n = stats.norm.pdf(s_grid, r_gauss.x[0], math.exp(r_gauss.x[1])); s_pdf_n /= (s_pdf_n.sum() * dx)
    w_pdf_n = signal.fftconvolve(s_pdf_n, b_pdf, mode="full") * dx; w_pdf_n /= (w_pdf_n.sum() * dx)
    mw_n = float(np.sum(w_grid * w_pdf_n) * dx)
    vw_n = float(np.sum(((w_grid - mw_n) ** 2) * w_pdf_n) * dx)
    skw_n = float(np.sum(((w_grid - mw_n) ** 3) * w_pdf_n) * dx / (vw_n ** 1.5))

    return {
        "p_gam": p_gam, "p_weib": p_weib, "p_ln": p_ln, "p_ig": p_ig,
        "p_cmom": p_cmom, "p_rl": p_rl, "p_gmm2": p_gmm2,
        "p_gmle": p_gmle, "dnll_vs_gauss": float(r_gauss.fun - r_gam.fun),
        "skw_g": skw_g, "skw_n": skw_n,
    }


def evaluate_step3(s3):
    golden, family = {}, {q: [] for q in QUARTERS}
    routes = {r: {} for r in ("direct", "rigorous", "gauss_mom", "gauss_mle", "mean_sub", "over", "one_fact")}
    diag = {}

    for q in QUARTERS:
        d = s3[q]
        X_i, B_i, yr_i = d["X_idle"], d["B_idle"], d["yr_idle"]
        X_a, W_a, yr_a = d["X_act"], d["W_act"], d["yr_act"]

        Xi_mat = np.column_stack([np.ones(len(X_i)), X_i])
        b_lin = np.linalg.lstsq(Xi_mat, B_i, rcond=None)[0]
        res_B = B_i - Xi_mat @ b_lin
        res_W = W_a - (b_lin[0] + b_lin[1] * X_a)

        mu_s = float(np.mean(res_W) - np.mean(res_B))
        sd_s = math.sqrt(max(1e-4, float(np.var(res_W, ddof=1) - np.var(res_B, ddof=1))))

        f0 = _s3_fit_family(res_B, res_W, mu_s, sd_s, dx=0.25, bw=0.40)
        golden[q] = f0["p_gam"]

        # Full-sample baseline & deconvolution variants (linear/quad/cubic/spline X, fine/coarse grids, 6 parametric/NPMLE families)
        Xi_q = np.column_stack([np.ones(len(X_i)), X_i, X_i ** 2])
        b_qd = np.linalg.lstsq(Xi_q, B_i, rcond=None)[0]
        res_Bq = B_i - Xi_q @ b_qd
        res_Wq = W_a - (b_qd[0] + b_qd[1] * X_a + b_qd[2] * (X_a ** 2))
        fq = _s3_fit_family(res_Bq, res_Wq, float(np.mean(res_Wq) - np.mean(res_Bq)),
                            math.sqrt(max(1e-4, float(np.var(res_Wq, ddof=1) - np.var(res_Bq, ddof=1)))), dx=0.25, bw=0.40)
        Xi_c = np.column_stack([np.ones(len(X_i)), X_i, X_i ** 2, X_i ** 3])
        b_cb = np.linalg.lstsq(Xi_c, B_i, rcond=None)[0]
        res_Bc = B_i - Xi_c @ b_cb
        res_Wc = W_a - (b_cb[0] + b_cb[1] * X_a + b_cb[2] * (X_a ** 2) + b_cb[3] * (X_a ** 3))
        fc = _s3_fit_family(res_Bc, res_Wc, float(np.mean(res_Wc) - np.mean(res_Bc)),
                            math.sqrt(max(1e-4, float(np.var(res_Wc, ddof=1) - np.var(res_Bc, ddof=1)))), dx=0.25, bw=0.40)
        # Piecewise linear spline baseline on X (knot at 0)
        Xi_sp = np.column_stack([np.ones(len(X_i)), X_i, np.maximum(X_i, 0.0)])
        b_sp = np.linalg.lstsq(Xi_sp, B_i, rcond=None)[0]
        res_Bsp = B_i - Xi_sp @ b_sp
        res_Wsp = W_a - (b_sp[0] + b_sp[1] * X_a + b_sp[2] * np.maximum(X_a, 0.0))
        fsp = _s3_fit_family(res_Bsp, res_Wsp, float(np.mean(res_Wsp) - np.mean(res_Bsp)),
                             math.sqrt(max(1e-4, float(np.var(res_Wsp, ddof=1) - np.var(res_Bsp, ddof=1)))), dx=0.25, bw=0.40)
        f_bw = _s3_fit_family(res_B, res_W, mu_s, sd_s, dx=0.20, bw=0.25)
        f_bw2 = _s3_fit_family(res_B, res_W, mu_s, sd_s, dx=0.35, bw=0.55)

        family[q] = [
            f0["p_gam"],
            f0["p_weib"],
            f0["p_ln"],
            f0["p_ig"],
            f0["p_cmom"],
            f0["p_rl"],
            fq["p_gam"],
            fq["p_weib"],
            fc["p_gam"],
            fc["p_weib"],
            fsp["p_gam"],
            f_bw["p_gam"],
            f_bw2["p_gam"],
        ]

        p_sub = float(np.mean(res_W > TAU_K))
        p_gmom = float(1.0 - stats.norm.cdf((TAU_K - mu_s) / sd_s))
        p_gmle = f0["p_gmle"]

        routes["direct"][q] = p_sub
        routes["mean_sub"][q] = p_sub
        routes["gauss_mom"][q] = p_gmom
        routes["gauss_mle"][q] = p_gmle
        routes["rigorous"][q] = p_sub        # covariate-adjusted background subtraction (+65%..+85% too high!)
        routes["one_fact"][q] = p_gmom       # told "deconvolve B instead of subtracting mean(B)" -> Gaussian variance deconvolution (-55%!)
        routes["over"][q] = p_gmom           # mirror over-stripped side: Gaussian deconvolution drops Q4 below 2.40M!

        diag[q] = {
            "skew_B_raw": float(stats.skew(B_i)),
            "skew_W_raw": float(stats.skew(W_a)),
            "skew_B_res": float(stats.skew(res_B)),
            "skew_W_res": float(stats.skew(res_W)),
            "skw_pred_gam": f0["skw_g"],
            "skw_pred_gauss": f0["skw_n"],
            "dnll": f0["dnll_vs_gauss"],
        }

    return {"golden": golden, "family": family, "routes": routes, "diag": diag}


def combine(p1, p2, p3):
    return {q: SCALE_EUR_M * p1[q] * p2[q] * p3[q] for q in QUARTERS}


def build_spec(seed=61801):
    w = simulate_world(seed=seed)
    r1 = evaluate_step1(w["s1"])
    r2 = evaluate_step2(w["s2"])
    r3 = evaluate_step3(w["s3"])

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    t1, t2, t3 = w["truth"]["p1"], w["truth"]["p2"], w["truth"]["p3"]

    E_gold = combine(g1, g2, g3)
    E_truth = combine(t1, t2, t3)

    n_fam = min(len(r1["family"][QUARTERS[0]]), len(r2["family"][QUARTERS[0]]), len(r3["family"][QUARTERS[0]]))
    E_fam = {q: [] for q in QUARTERS}
    for i in range(n_fam):
        for q in QUARTERS:
            E_fam[q].append(SCALE_EUR_M * r1["family"][q][i] * r2["family"][q][i] * r3["family"][q][i])

    # Hurried choices per stump:
    # S1 hurried: bench-CV-winning discriminative quadratic logistic (flips Q1, Q2 UP to Breach, Q4 DOWN to Compliant!)
    h1 = r1["routes"]["rigorous"]
    # S2 hurried: covariate-adjusted pooled all-spell Burr XII marginal renewal (flips Q3 UP to Breach!)
    h2 = r2["routes"]["pool_burr"]
    # S3 hurried: covariate-adjusted background mean subtraction (flips Q1, Q2, Q3 UP to Breach!)
    h3 = r3["routes"]["mean_sub"]

    lat_map = {
        "S1": (h1, g2, g3),
        "S2": (g1, h2, g3),
        "S3": (g1, g2, h3),
        "S1+S2": (h1, h2, g3),
        "S1+S3": (h1, g2, h3),
        "S2+S3": (g1, h2, h3),
        "S1+S2+S3": (h1, h2, h3),
    }
    lattice = {k: combine(*v) for k, v in lat_map.items()}

    # Direct route: raw sensor threshold + flat empirical RTF rate + mean background subtraction
    E_direct = combine(r1["routes"]["direct"], r2["routes"]["direct"], r3["routes"]["direct"])
    # Rigorous standard route: bench-CV quadratic logistic + 1st-spell covariate Burr XII + covariate-adjusted background subtraction
    E_rig = combine(r1["routes"]["rigorous"], r2["routes"]["first_burr"], r3["routes"]["mean_sub"])

    # Four frontier run routes:
    # generous: algebraic GLS inverse (S1) + pooled Burr XII (S2) + mean background subtraction (S3)
    rr_generous = combine(r1["routes"]["inv_emp"], r2["routes"]["pool_burr"], r3["routes"]["mean_sub"])
    # calibrated: bench-calibrated OLS+residual (S1) + first-spell Burr XII (S2) + Gaussian variance deconvolution (S3) -> ALL BELOW!
    rr_calibrated = combine(r1["routes"]["disc_ols_int"], r2["routes"]["first_burr"], r3["routes"]["gauss_mom"])
    # hedge: face-value central figures with signals left in sensitivity
    rr_hedge = E_direct
    # cutoff: hard-threshold / subset shortcuts (disc_ols_emp + hom_weib + mean_sub)
    rr_cutoff = combine(r1["routes"]["disc_ols_emp"], r2["routes"]["hom_weib"], r3["routes"]["mean_sub"])
    # Extra route settings in family
    rr_cal_ipw = combine(r1["routes"]["cov_ipw"], r2["routes"]["first_burr"], r3["routes"]["gauss_mle"])
    rr_cut_gmom = combine(r1["routes"]["disc_logit"], r2["routes"]["hom_weib"], r3["routes"]["gauss_mom"])

    members = {}
    for q in QUARTERS:
        members[q] = {
            "lines": [CEILING_EUR_M],
            "truth": E_truth[q],
            "golden": E_gold[q],
            "family": E_fam[q],
            "routes": {"direct": E_direct[q], "rigorous": E_rig[q]},
        }

    # Graded figures strictly block-diagonal by step (2 sentences per step = 12.5 pts/sentence < 20!)
    figures = []
    for q in QUARTERS:
        sent = "S1_h1" if q in ("2027-Q1", "2027-Q2") else "S1_h2"
        figures.append({
            "id": f"P1_{q[-2:]}", "step": "Step1", "weight": 1.0, "sentence": sent,
            "golden": 100.0 * g1[q],
            "family": [100.0 * v for v in r1["family"][q]],
            "lattice": {k: 100.0 * v[0][q] for k, v in lat_map.items()},
            "routes": {
                "direct": 100.0 * r1["routes"]["direct"][q],
                "rigorous": 100.0 * r1["routes"]["rigorous"][q],
                "generous": 100.0 * r1["routes"]["inv_emp"][q],
                "calibrated": 100.0 * r1["routes"]["disc_ols_int"][q],
                "hedge": 100.0 * r1["routes"]["direct"][q],
                "cutoff": 100.0 * r1["routes"]["disc_ols_emp"][q],
            },
        })
    for q in QUARTERS:
        sent = "S2_long" if q in ("2027-Q1", "2027-Q2") else "S2_short"
        figures.append({
            "id": f"L2_{q[-2:]}", "step": "Step2", "weight": 1.0, "sentence": sent,
            "golden": g2[q],
            "family": list(r2["family"][q]),
            "lattice": {k: v[1][q] for k, v in lat_map.items()},
            "routes": {
                "direct": r2["routes"]["direct"][q],
                "rigorous": r2["routes"]["first_burr"][q],
                "generous": r2["routes"]["pool_burr"][q],
                "calibrated": r2["routes"]["first_burr"][q],
                "hedge": r2["routes"]["direct"][q],
                "cutoff": r2["routes"]["hom_weib"][q],
            },
        })
    for q in QUARTERS:
        sent = "S3_h1" if q in ("2027-Q1", "2027-Q2") else "S3_h2"
        figures.append({
            "id": f"P3_{q[-2:]}", "step": "Step3", "weight": 1.0, "sentence": sent,
            "golden": 100.0 * g3[q],
            "family": [100.0 * v for v in r3["family"][q]],
            "lattice": {k: 100.0 * v[2][q] for k, v in lat_map.items()},
            "routes": {
                "direct": 100.0 * r3["routes"]["direct"][q],
                "rigorous": 100.0 * r3["routes"]["mean_sub"][q],
                "generous": 100.0 * r3["routes"]["mean_sub"][q],
                "calibrated": 100.0 * r3["routes"]["gauss_mom"][q],
                "hedge": 100.0 * r3["routes"]["direct"][q],
                "cutoff": 100.0 * r3["routes"]["mean_sub"][q],
            },
        })

    s3_obs_sk = float(np.mean([r3["diag"][q]["skew_W_res"] for q in QUARTERS]))
    s3_gam_sk = float(np.mean([r3["diag"][q]["skw_pred_gam"] for q in QUARTERS]))
    s3_gau_sk = float(np.mean([r3["diag"][q]["skw_pred_gauss"] for q in QUARTERS]))
    fal_gold = (
        r1["closure"]["golden"] / 10.0
        + abs(r2["diag"]["rho_gold"] - r2["diag"]["rho_obs"])
        + abs(s3_gam_sk - s3_obs_sk)
    )
    fal_rivals = {
        "rigorous": r1["closure"]["disc_logit"] / 10.0 + abs(r2["diag"]["rho_nf"] - r2["diag"]["rho_obs"]) + abs(s3_gau_sk - s3_obs_sk),
        "calibrated": r1["closure"]["disc_ols_int"] / 10.0 + abs(r2["diag"]["rho_nf"] - r2["diag"]["rho_obs"]) + abs(s3_gau_sk - s3_obs_sk),
        "generous": r1["closure"]["inv_emp"] / 10.0 + abs(r2["diag"]["rho_nf"] - r2["diag"]["rho_obs"]) + abs(s3_gau_sk - s3_obs_sk),
        "S1_only": r1["closure"]["disc_logit"] / 10.0,
        "S2_only": abs(r2["diag"]["rho_nf"] - r2["diag"]["rho_obs"]),
        "S3_only": abs(s3_gau_sk - s3_obs_sk),
    }

    stumps = {
        "S1": {
            "axis": "against",
            "opens": "2027-Q1",
            "said_out_loud": "Invert the forward 2-sensor measurement kernel from the laboratory bench instead of fitting a discriminative calibration regression of Y on Z.",
            "steps_left": 4,
            "precedents": ["L143", "L141"],
            "sides": {"over": combine(r1["routes"]["over"], g2, g3)},
            "one_fact_shortcut": {
                "members": combine(r1["routes"]["one_fact"], g2, g3),
                "figures": {f"P1_{q[-2:]}": 100.0 * r1["routes"]["one_fact"][q] for q in QUARTERS},
            },
        },
        "S2": {
            "axis": "when",
            "opens": "2027-Q3",
            "said_out_loud": "Model recurrent seal lifetimes per skid rather than treating spells as independent marginal draws.",
            "steps_left": 4,
            "precedents": ["L135", "L146"],
            "sides": {"over": combine(g1, r2["routes"]["over"], g3)},
            "one_fact_shortcut": {
                "members": combine(g1, r2["routes"]["one_fact"], g3),
                "figures": {f"L2_{q[-2:]}": r2["routes"]["one_fact"][q] for q in QUARTERS},
            },
        },
        "S3": {
            "axis": "what",
            "opens": "2027-Q2",
            "said_out_loud": "Deconvolve the active thermal increment from the idle ambient background rather than subtracting the conditional background mean.",
            "steps_left": 4,
            "precedents": ["L132", "L139", "L145"],
            "sides": {"over": combine(g1, g2, r3["routes"]["over"])},
            "one_fact_shortcut": {
                "members": combine(g1, g2, r3["routes"]["one_fact"]),
                "figures": {f"P3_{q[-2:]}": 100.0 * r3["routes"]["one_fact"][q] for q in QUARTERS},
            },
        },
    }

    spec = {
        "task": "task6",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "falsification": {
            "check": "Composite archive closure error across Step 1 2D sensor push-forward, Step 2 within-skid consecutive-failure Spearman rank correlation, and Step 3 active residual skewness closure",
            "observes_target": False,
            "truth": 0.0,
            "golden": fal_gold,
            "rivals": fal_rivals,
        },
        "run_routes": {
            "generous": rr_generous,
            "calibrated": rr_calibrated,
            "calibrated:cov_ipw": rr_cal_ipw,
            "hedge": rr_hedge,
            "cutoff": rr_cutoff,
            "cutoff:logit_gmom": rr_cut_gmom,
        },
        "steps": {
            "Step1": {"title": "Core embrittlement vulnerability share via 2-sensor anticausal deconvolution", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Steady-state unplanned seal-failure rate via covariate-adjusted shared-frailty renewal", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Active thermal-surge escalation share via cumulant-cancelling non-Gaussian deconvolution", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
    }
    return spec, w, r1, r2, r3


def run_extra_checks(spec, w, r1, r2, r3):
    print("\n=== ARCH 18 EXTRA DIAGNOSTICS ===")
    print(f"Step 1 bench R^2={r1['diag']['bench_r2']:.3f}, OLS RMSE={r1['diag']['bench_rmse_ols']:.2f} vs GLS-inv RMSE={r1['diag']['bench_rmse_inv']:.2f}")
    # Support-overlap check (zero out-of-support extrapolation!)
    y_cal_min, y_cal_max = float(np.min(w["s1"]["Y_cal"])), float(np.max(w["s1"]["Y_cal"]))
    for q in QUARTERS:
        yf = w["s1"]["field"][q]["Y"]
        in_sup = float(np.mean((yf >= y_cal_min) & (yf <= y_cal_max)))
        print(f"  Step 1 {q} support overlap inside bench [{y_cal_min:.1f}, {y_cal_max:.1f}]: {100*in_sup:.2f}%")
    print(f"Step 1 2D push-forward closure error: golden={r1['closure']['golden']:.3f} vs disc_ols={r1['closure']['disc_ols_int']:.3f}, disc_logit={r1['closure']['disc_logit']:.3f}, inv_emp={r1['closure']['inv_emp']:.3f}")
    print(f"Step 2 frailty MLE: k={r2['diag']['k_g']:.3f}, lam={r2['diag']['lam_g']:.1f}, theta={r2['diag']['th_g']:.3f}, bx={r2['diag']['bx_g']:.3f} (homog Weib k={r2['diag']['k_hw']:.3f})")
    print(f"Step 2 consecutive-spell Spearman rho: obs={r2['diag']['rho_obs']:.3f}, golden={r2['diag']['rho_gold']:.3f}, no-frailty={r2['diag']['rho_nf']:.3f}")
    for q in QUARTERS:
        d3 = r3["diag"][q]
        print(f"Step 3 {q}: skew(B_raw)={d3['skew_B_raw']:+.2f}, skew(W_raw)={d3['skew_W_raw']:+.2f}, skew(B_res)={d3['skew_B_res']:+.2f}, skew(W_res)={d3['skew_W_res']:+.2f}, pred_gam={d3['skw_pred_gam']:+.2f}, pred_gauss={d3['skw_pred_gauss']:+.2f}, dNLL={d3['dnll']:+.1f}")

    # Exhaustive 60 all-wrong triple combinations non-cancellation check!
    s1_wrong = {k: r1["routes"][k] for k in ("direct", "rigorous", "disc_ols_int", "inv_emp", "cov_ipw")}
    s2_wrong = {k: r2["routes"][k] for k in ("direct", "pool_burr", "first_burr", "hom_weib")}
    s3_wrong = {k: r3["routes"][k] for k in ("direct", "gauss_mom", "gauss_mle")}
    gcall = tuple(1 if spec["members"][q]["golden"] >= CEILING_EUR_M else 0 for q in QUARTERS)
    accidental = []
    for k1, v1 in s1_wrong.items():
        for k2, v2 in s2_wrong.items():
            for k3, v3 in s3_wrong.items():
                e = combine(v1, v2, v3)
                c = tuple(1 if e[q] >= CEILING_EUR_M else 0 for q in QUARTERS)
                if c == gcall:
                    accidental.append((k1, k2, k3, e))
    print(f"Exhaustive {len(s1_wrong)*len(s2_wrong)*len(s3_wrong)} all-wrong triple combinations: {len(accidental)} accidental golden matches")
    if accidental:
        for a in accidental[:5]:
            print("  ACCIDENTAL MATCH:", a)

    print("\nQuarter summary (EUR M vs 2.40M ceiling):")
    for q in QUARTERS:
        m = spec["members"][q]
        sp = max(abs(v - m["golden"]) for v in m["family"])
        print(f"  {q}: truth={m['truth']:.3f}, golden={m['golden']:.3f} (spread +/-{sp:.3f}, margin {abs(m['golden']-CEILING_EUR_M):.3f}) | "
              f"p1={100*r1['golden'][q]:.2f}%, lam2={r2['golden'][q]:.3f}/yr, p3={100*r3['golden'][q]:.2f}%")


if __name__ == "__main__":
    spec, w, r1, r2, r3 = build_spec(61801)
    run_extra_checks(spec, w, r1, r2, r3)
    rc = corelib.run(spec)
    if "--multiseed" in sys.argv and rc == 0:
        print("\n=== 5-SEED INVARIANCE CHECK (61801..61805) ===")
        for sd in (61801, 61802, 61803, 61804, 61805):
            sp_s, _, _, _, _ = build_spec(sd)
            gc = tuple(1 if sp_s["members"][q]["golden"] >= CEILING_EUR_M else 0 for q in QUARTERS)
            vals = ", ".join(f"{q[-2:]}={sp_s['members'][q]['golden']:.2f}" for q in QUARTERS)
            print(f"  seed {sd}: call={gc} ({vals})")
    sys.exit(rc)
