#!/usr/bin/env python3
"""task22/generator/core.py -- Architecture 19 analytical stump core.

World: Waitaki-Canterbury Grid Lines Ltd (WCGL), South Island, New Zealand (NZD),
regulated Electricity Distribution Business (EDB) under NZ Commerce Commission DPP4
quality-path governance (as-of 2026-06-30; planning year FY2028/29: 1 April 2028 to
31 March 2029).

Decision (constrained_allocation_or_schedule / allocation_under_budget):
Allocate WCGL's binding FY2028/29 NZD 32.0M Reliability Capital Budget (up to 4 tranches
of NZD 8.0M each; annualized DPP4 capital charge NZD 1.20M/yr per Base Tranche) across
three completely independent network modernization workstreams:
  - W1_Feeder     (Step 1, 25 pts): 11 kV feeder load-transfer hardening
  - W2_Substation (Step 2, 25 pts): 33/11 kV transformer-bay post-trip thermal reconditioning
  - W3_Automation (Step 3, 25 pts): 66 kV/11 kV two-stage regional fault-isolation & backfeed automation

Statutory tranche rule (WCGL-AMP-2028-04):
  - BCR_k < 1.25         -> DEFER (0 tranches, NZD 0.0M)
  - 1.25 <= BCR_k < 2.25 -> BASE TRANCHE (1 tranche, NZD 8.0M)
  - BCR_k >= 2.25        -> FULL EXPANSION (2 tranches, NZD 16.0M; secondary tranche
                            has 55.56% marginal productivity, clearing 1.25 iff BCR >= 2.25)
  - Portfolio Cap: max 4 tranches (NZD 32.0M) funded in descending marginal BCR order;
    unallocated budget retained in Contingency Reserve.

Three orthogonal, virgin, blind-read-clean Level-5 analytical identification failures:
  - S1 (Step 1, axis=what, simultaneous_non_gaussian_cumulant_identification, live win L158):
    Bidirectional contemporaneous feedback between 11 kV feeder load-transfer duty X and
    unplanned outages Y with symmetric leptokurtic innovations (zero external IV, zero
    lag feedback, zero heteroskedasticity, flat SVD(tw(X)), near-linear E[Y|X]).
    TWFE, FD-OLS, Cubic/GAM, and Heteroskedastic Exog MLE bias -75% (DEFER);
    Simultaneous Non-Gaussian PML / 4th-Order Cumulant GMM / FastICA uniquely recover beta.
  - S2 (Step 2, axis=when, dynamic_binary_panel_initial_conditions_state_dependence):
    Heckman (1981) / Wooldridge (2005) / Honore-Kyriazidou (2000) true thermal state
    dependence vs spurious persistence from unobserved permanent bay fragility in a short
    T=6 transition binary panel (FY2019/20..FY2025/26, 6,400 transformer bays = 44,800 rows).
    Standard Random-Effects Dynamic Logit GLMM (ignoring Heckman initial conditions Y_0)
    converges to an interior sigma_alpha > 1.7 beating Pooled Logit by LR > +70 yet still
    overstates avoided trips by ~2x (FULL EXPANSION), alongside Pooled Dynamic Logit,
    Pooled+Y0+Xbar (1-fact shortcut), and Linear Arellano-Bond / Blundell-Bond GMM (R223,
    switcher-weighting bias -> FULL EXPANSION); meanwhile Linear TWFE OLS (Nickell bias),
    Unconditional Dummy FE Logit (incidental parameters), and Static Conditional FE Logit
    (R217 BUC, exact beta but collapsed gamma) all crash to DEFER.
    Heckman Joint Initial-Conditions MLE / Wooldridge CMLE / Rabe-Hesketh-Skrondal /
    Heckman-Singer discrete-mass / 2-component mixture / Probit CMLE uniquely recover the
    exact direct and steady-state avoided thermal trips (algebraically identical).
  - S3 (Step 3, axis=against, time_varying_confounder_feedback_gformula):
    Robins (1986) pure time-varying collider-confounder feedback with ZERO direct L2 -> Y
    mediation (0% overlap with OS-49) across 28,000 unplanned two-stage regional storm
    restoration events (160 66 kV circuits in XML; chronological timestamps t_stage1 <
    t_backlog < t_stage2 < t_restoration). Post-isolation backlog L2 is simultaneously a
    post-A1 collider (A1 -> L2 <- U -> Y) and a pre-A2 confounder (L2 -> A2).
    Careful all-covariate OLS/Ridge/QuantReg(q=0.50) controlling for L2 achieves high R^2
    (~0.86) with strictly positive total savings yet collider-biases A1 and drops W3 to
    DEFER (< 1.25); careful OLS omitting L2 ("don't adjust for post-treatment variable"),
    single-stage IPW on Z, raw (0,0)-(1,1), and the 1-fact shortcut (b_A1 from Y~A1+Z plus
    b_A2 from Y~A1+A2+L2+Z) all inflate W3 to FULL EXPANSION (>= 2.25).
    Robins G-methods (Sequential ICE, Parametric G-Comp, SNMM G-Estimation, MSM-IPTW,
    Sequential DR-AIPW, Sequential 1-Step TMLE) uniquely recover E[Y^{0,0} - Y^{1,1}].
"""
import os
import sys
import numpy as np
from numpy.polynomial.hermite import hermgauss
from scipy import optimize, stats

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
import corelib  # noqa: E402

DEFAULT_SEED = 22191

# Statutory governance constants (pinned in wcgl_amp_fy2029_capital_standard.pdf & parameters XLSX)
BUDGET_CAP_NZDM = 32.0
TRANCHE_CAPEX_NZDM = 8.0
ANNUAL_CAPEX_CHARGE_NZDM = 1.20     # 15.0% DPP4 annual capital recovery charge on NZD 8.0M Base Tranche
BCR_FLOOR = 1.25                     # Base Tranche hurdle
BCR_EXPANSION = 2.25                 # Full Expansion hurdle (secondary tranche productivity 1.25/2.25 = 0.5556)
VOLL_NZDM_PER_MWH = 0.024            # NZD 24,000 / MWh (NZ statutory Value of Lost Load)

# Step 1 (11 kV feeders -- live-proven undefeated Arch 18 S1, L158)
S1_N_CLASS = 120
S1_T = 60
S1_DX_PLAINS = 0.19                  # MW sustained transfer-duty relief per Plains feeder
S1_DX_COASTAL = 0.18                 # MW sustained transfer-duty relief per Coastal feeder

# Step 2 (33/11 kV transformer bays -- dynamic binary panel initial conditions & state dependence)
S2_N_CLASS = 3000                    # 3,000 bays per class (6,000 total x 7 FYs = 42,000 rows)
S2_T = 6                             # 6 annual transitions (FY2020/21..FY2025/26) + initial FY2019/20
S2_MWH_PER_TRIP_IND = 0.172          # Filed mean outage energy per Industrial Baseload bay thermal trip (MWh/trip)
S2_MWH_PER_TRIP_SUB = 0.164          # Filed mean outage energy per Suburban Mixed bay thermal trip (MWh/trip)

# Step 3 (66 kV/11 kV two-stage regional storm restoration automation -- Robins G-formula)
S3_N_ZONE = 14000                    # 14,000 active unplanned storm events per zone (28,000 active / 30,800 raw)
S3_N_CIRCUITS_ZONE = 80              # 80 circuits per zone (160 total in subtransmission_circuit_register.xml)
S3_TARIFF_PLAINS_NZDM = 0.0298       # NZD 29,800/yr per expected restoration-minute saved (Canterbury Plains)
S3_TARIFF_FOOTHILLS_NZDM = 0.0284    # NZD 28,400/yr per expected restoration-minute saved (Foothills & Coastal)


def _tw(M):
    return M - M.mean(axis=1, keepdims=True) - M.mean(axis=0, keepdims=True) + M.mean()


def _resid_w(Y_mat, X_mat, W_mat, extra_W=None):
    Yt, Xt, Wt = _tw(Y_mat).ravel(), _tw(X_mat).ravel(), _tw(W_mat).ravel()
    if extra_W is None:
        bw_y = float(np.dot(Wt, Yt) / np.dot(Wt, Wt))
        bw_x = float(np.dot(Wt, Xt) / np.dot(Wt, Wt))
        return Yt - bw_y * Wt, Xt - bw_x * Wt, Yt, Xt, Wt
    Et = _tw(extra_W).ravel()
    C = np.column_stack([Wt, Et])
    by = np.linalg.lstsq(C, Yt, rcond=None)[0]
    bx = np.linalg.lstsq(C, Xt, rcond=None)[0]
    return Yt - C @ by, Xt - C @ bx, Yt, Xt, Wt


# =============================================================================
# STEP 1: NON-GAUSSIAN SIMULTANEOUS-EQUATION STRUCTURAL IDENTIFICATION (L158)
# =============================================================================

def simulate_step1(seed):
    rng = np.random.default_rng(seed + 101)
    N, T = S1_N_CLASS, S1_T
    classes = {
        "plains": {
            "beta": 0.182, "delta": -1.85, "g1": 0.42, "g2": 0.55,
            "df1": 3.8, "df2": 4.2, "sig_eps": 0.260, "sig_eta": 1.00,
            "a_mu": 5.8, "m_mu": 10.5, "dx": S1_DX_PLAINS,
        },
        "coastal": {
            "beta": 0.158, "delta": -1.80, "g1": 0.38, "g2": 0.50,
            "df1": 4.0, "df2": 4.4, "sig_eps": 0.240, "sig_eta": 0.96,
            "a_mu": 5.2, "m_mu": 9.8, "dx": S1_DX_COASTAL,
        },
    }
    data = {}
    for cname, p in classes.items():
        alpha_i = rng.normal(p["a_mu"], 0.42, size=(N, 1))
        lam_t = rng.normal(0.0, 0.20, size=(1, T))
        mu_i = rng.normal(p["m_mu"], 0.65, size=(N, 1))
        nu_t = rng.normal(0.0, 0.45, size=(1, T))
        W = rng.normal(0.0, 1.0, size=(N, T))
        W_extra = rng.normal(0.0, 1.0, size=(N, T))

        t1 = rng.standard_t(p["df1"], size=(N, T)) / np.sqrt(p["df1"] / (p["df1"] - 2.0))
        t2 = rng.standard_t(p["df2"], size=(N, T)) / np.sqrt(p["df2"] / (p["df2"] - 2.0))
        eps = p["sig_eps"] * (12.0 * np.tanh(t1 / 12.0))
        eta = p["sig_eta"] * (12.0 * np.tanh(t2 / 12.0))

        denom = 1.0 - p["beta"] * p["delta"]
        rhs_y = alpha_i + lam_t + p["g1"] * W + 0.015 * W_extra + eps
        rhs_x = mu_i + nu_t + p["g2"] * W + 0.020 * W_extra + eta
        Y = (rhs_y + p["beta"] * rhs_x) / denom + 3.5
        X = (rhs_x + p["delta"] * rhs_y) / denom + 18.0
        data[cname] = {
            "Y": Y, "X": X, "W": W, "W_extra": W_extra,
            "beta_true": p["beta"], "delta_true": p["delta"], "dx": p["dx"],
            "truth_mwh": N * 12.0 * p["beta"] * p["dx"],
        }
    return data


def _s1_fit_sim_t(yr, xr, weights=None):
    n = len(yr)
    w = np.ones(n) if weights is None else weights
    wsum = float(np.sum(w))
    s_y, s_x = float(np.std(yr)), float(np.std(xr))
    y_s, x_s = yr / s_y, xr / s_x

    def nll(params):
        bs, ds, lnu1, lnu2, ls1, ls2 = params
        if bs <= 0.02 or ds >= -0.02 or 1.0 - bs * ds <= 1e-4:
            return 1e12
        nu1 = 2.05 + np.exp(np.clip(lnu1, -4, 4))
        nu2 = 2.05 + np.exp(np.clip(lnu2, -4, 4))
        s1 = np.exp(np.clip(ls1, -4, 4))
        s2 = np.exp(np.clip(ls2, -4, 4))
        u1 = y_s - bs * x_s
        u2 = x_s - ds * y_s
        ll1 = stats.t.logpdf(u1, df=nu1, scale=s1)
        ll2 = stats.t.logpdf(u2, df=nu2, scale=s2)
        return -(float(np.sum(w * (ll1 + ll2))) + wsum * np.log(abs(1.0 - bs * ds)))

    b_init = 0.17 * (s_x / s_y)
    d_init = -2.0 * (s_y / s_x)
    res = optimize.minimize(
        nll, [b_init, d_init, np.log(2.5), np.log(2.5), np.log(0.7), np.log(0.7)],
        method="BFGS",
    )
    bs, ds = float(res.x[0]), float(res.x[1])
    return bs * (s_y / s_x), ds * (s_x / s_y), -float(res.fun)


def _s1_fit_sim_laplace(yr, xr):
    n = len(yr)
    s_y, s_x = float(np.std(yr)), float(np.std(xr))
    y_s, x_s = yr / s_y, xr / s_x

    def nll(params):
        bs, ds, ls1, ls2 = params
        if bs <= 0.02 or ds >= -0.02 or 1.0 - bs * ds <= 1e-4:
            return 1e12
        s1, s2 = np.exp(np.clip(ls1, -4, 4)), np.exp(np.clip(ls2, -4, 4))
        u1 = y_s - bs * x_s
        u2 = x_s - ds * y_s
        ll = -np.log(2 * s1) - np.abs(u1) / s1 - np.log(2 * s2) - np.abs(u2) / s2
        return -(float(np.sum(ll)) + n * np.log(abs(1.0 - bs * ds)))

    b_init = 0.17 * (s_x / s_y)
    d_init = -2.0 * (s_y / s_x)
    res = optimize.minimize(nll, [b_init, d_init, np.log(0.6), np.log(0.6)], method="Nelder-Mead", options={"maxiter": 2500})
    return float(res.x[0]) * (s_y / s_x), float(res.x[1]) * (s_x / s_y)


def _s1_fit_sim_gg(yr, xr, power=1.25):
    from scipy.special import gammaln
    n = len(yr)
    s_y, s_x = float(np.std(yr)), float(np.std(xr))
    y_s, x_s = yr / s_y, xr / s_x
    c_p = np.log(power / 2.0) - gammaln(1.0 / power)

    def nll(params):
        bs, ds, ls1, ls2 = params
        if bs <= 0.02 or ds >= -0.02 or 1.0 - bs * ds <= 1e-4:
            return 1e12
        s1, s2 = np.exp(np.clip(ls1, -4, 4)), np.exp(np.clip(ls2, -4, 4))
        u1 = np.abs(y_s - bs * x_s) / s1
        u2 = np.abs(x_s - ds * y_s) / s2
        ll = 2 * c_p - np.log(s1) - np.log(s2) - (u1 ** power) - (u2 ** power)
        return -(float(np.sum(ll)) + n * np.log(abs(1.0 - bs * ds)))

    b_init = 0.17 * (s_x / s_y)
    d_init = -2.0 * (s_y / s_x)
    res = optimize.minimize(nll, [b_init, d_init, np.log(0.7), np.log(0.7)], method="Nelder-Mead", options={"maxiter": 2500})
    return float(res.x[0]) * (s_y / s_x)


def _s1_fit_sim_sech(yr, xr):
    n = len(yr)
    s_y, s_x = float(np.std(yr)), float(np.std(xr))
    y_s, x_s = yr / s_y, xr / s_x

    def nll(params):
        bs, ds, ls1, ls2 = params
        if bs <= 0.02 or ds >= -0.02 or 1.0 - bs * ds <= 1e-4:
            return 1e12
        s1, s2 = np.exp(np.clip(ls1, -4, 4)), np.exp(np.clip(ls2, -4, 4))
        z1 = np.abs((y_s - bs * x_s) * (np.pi / (2.0 * s1)))
        z2 = np.abs((x_s - ds * y_s) * (np.pi / (2.0 * s2)))
        ll1 = -np.log(2.0 * s1) + np.log(2.0) - z1 - np.log1p(np.exp(-2.0 * z1))
        ll2 = -np.log(2.0 * s2) + np.log(2.0) - z2 - np.log1p(np.exp(-2.0 * z2))
        return -(float(np.sum(ll1 + ll2)) + n * np.log(abs(1.0 - bs * ds)))

    b_init = 0.17 * (s_x / s_y)
    d_init = -2.0 * (s_y / s_x)
    res = optimize.minimize(nll, [b_init, d_init, np.log(0.7), np.log(0.7)], method="Nelder-Mead", options={"maxiter": 2500})
    return float(res.x[0]) * (s_y / s_x)


def _s1_fit_sim_skewt(yr, xr):
    n = len(yr)
    s_y, s_x = float(np.std(yr)), float(np.std(xr))
    y_s, x_s = yr / s_y, xr / s_x

    def nll(params):
        bs, ds, lnu1, lnu2, ls1, ls2, lg1, lg2 = params
        if bs <= 0.02 or ds >= -0.02 or 1.0 - bs * ds <= 1e-4:
            return 1e12
        nu1, nu2 = 2.05 + np.exp(np.clip(lnu1, -4, 4)), 2.05 + np.exp(np.clip(lnu2, -4, 4))
        s1, s2 = np.exp(np.clip(ls1, -4, 4)), np.exp(np.clip(ls2, -4, 4))
        g1, g2 = np.exp(np.clip(lg1, -1.5, 1.5)), np.exp(np.clip(lg2, -1.5, 1.5))
        u1 = (y_s - bs * x_s) / s1
        u2 = (x_s - ds * y_s) / s2
        z1 = np.where(u1 >= 0, u1 / g1, u1 * g1)
        z2 = np.where(u2 >= 0, u2 / g2, u2 * g2)
        ll1 = np.log(2.0 / (g1 + 1.0 / g1)) - np.log(s1) + stats.t.logpdf(z1, df=nu1)
        ll2 = np.log(2.0 / (g2 + 1.0 / g2)) - np.log(s2) + stats.t.logpdf(z2, df=nu2)
        return -(float(np.sum(ll1 + ll2)) + n * np.log(abs(1.0 - bs * ds)))

    b_init = 0.17 * (s_x / s_y)
    d_init = -2.0 * (s_y / s_x)
    res = optimize.minimize(
        nll, [b_init, d_init, np.log(2.5), np.log(2.5), np.log(0.7), np.log(0.7), 0.0, 0.0],
        method="BFGS",
    )
    return float(res.x[0]) * (s_y / s_x)


def _s1_fit_cumulant_gmm(yr, xr, mode="2step"):
    s_y, s_x = float(np.std(yr)), float(np.std(xr))
    y_s, x_s = yr / s_y, xr / s_x
    b_init = 0.17 * (s_x / s_y)
    d_init = -2.0 * (s_y / s_x)

    def moments_mat(bs, ds):
        u1 = y_s - bs * x_s
        u2 = x_s - ds * y_s
        z1 = u1 / np.std(u1)
        z2 = u2 / np.std(u2)
        m1 = z1 * z2
        m2 = (z1 ** 3) * z2 - 3.0 * m1
        m3 = z1 * (z2 ** 3) - 3.0 * m1
        m4 = (z1 ** 2) * (z2 ** 2) - 1.0 - 2.0 * (np.mean(m1) ** 2)
        return np.column_stack([m1, m2, m3, m4])

    W1 = np.diag([25.0, 1.0, 1.0, 2.0])

    def obj(p, W):
        bs, ds = p
        if bs <= 0.02 or ds >= -0.02 or 1.0 - bs * ds <= 1e-4:
            return 1e12
        g = moments_mat(bs, ds).mean(axis=0)
        return float(g @ W @ g)

    r1 = optimize.minimize(obj, [b_init, d_init], args=(W1,), method="Nelder-Mead", options={"maxiter": 2000})
    if mode == "equal":
        return float(r1.x[0]) * (s_y / s_x)
    M1 = moments_mat(r1.x[0], r1.x[1])
    S1 = (M1.T @ M1) / len(yr) + 1e-6 * np.eye(4)
    W2 = np.linalg.inv(S1)
    if mode == "2step":
        r2 = optimize.minimize(obj, r1.x, args=(W2,), method="Nelder-Mead", options={"maxiter": 2000})
        return float(r2.x[0]) * (s_y / s_x)

    def cue(p):
        bs, ds = p
        if bs <= 0.02 or ds >= -0.02 or 1.0 - bs * ds <= 1e-4:
            return 1e12
        M = moments_mat(bs, ds)
        g = M.mean(axis=0)
        S = (M.T @ M) / len(yr) + 1e-5 * np.eye(4)
        return float(g @ np.linalg.solve(S, g))

    rc = optimize.minimize(cue, r1.x, method="Nelder-Mead", options={"maxiter": 2000})
    return float(rc.x[0]) * (s_y / s_x)


def _s1_fit_fastica(yr, xr, contrast="logcosh"):
    M = np.vstack([yr, xr])
    C = (M @ M.T) / M.shape[1]
    evals, evecs = np.linalg.eigh(C)
    W_white = (evecs / np.sqrt(np.maximum(evals, 1e-12))) @ evecs.T
    Z = W_white @ M

    def neg_obj(theta):
        ct, st = np.cos(theta), np.sin(theta)
        u1 = ct * Z[0] + st * Z[1]
        u2 = -st * Z[0] + ct * Z[1]
        if contrast == "logcosh":
            g1 = np.abs(u1) + np.log1p(np.exp(-2.0 * np.abs(u1))) - np.log(2.0)
            g2 = np.abs(u2) + np.log1p(np.exp(-2.0 * np.abs(u2))) - np.log(2.0)
            c0 = 0.3745672075
            return -((float(np.mean(g1)) - c0) ** 2 + (float(np.mean(g2)) - c0) ** 2)
        k1 = float(np.mean(u1 ** 4)) - 3.0
        k2 = float(np.mean(u2 ** 4)) - 3.0
        return -(k1 ** 2 + k2 ** 2)

    grid = np.linspace(0.0, 0.5 * np.pi, 90, endpoint=False)
    best_th = float(grid[int(np.argmin([neg_obj(th) for th in grid]))])
    res = optimize.minimize_scalar(neg_obj, bounds=(best_th - 0.05, best_th + 0.05), method="bounded")
    th = float(res.x)
    R = np.array([[np.cos(th), np.sin(th)], [-np.sin(th), np.cos(th)]])
    U = R @ W_white
    slopes = [-U[0, 1] / U[0, 0], -U[1, 1] / U[1, 0]]
    pos = [s for s in slopes if s > 0]
    return float(pos[0]) if pos else float(max(slopes))


def _s1_fit_exog_het_t(yr, xr):
    s_y, s_x = float(np.std(yr)), float(np.std(xr))
    y_s, x_s = yr / s_y, xr / s_x
    b0 = float(np.dot(x_s, y_s) / np.dot(x_s, x_s))

    def nll_hom(p):
        bs, lnu1, lnu2, ls1, ls2 = p
        nu1, nu2 = 2.05 + np.exp(np.clip(lnu1, -4, 4)), 2.05 + np.exp(np.clip(lnu2, -4, 4))
        s1, s2 = np.exp(np.clip(ls1, -4, 4)), np.exp(np.clip(ls2, -4, 4))
        return -(float(np.sum(stats.t.logpdf(y_s - bs * x_s, df=nu1, scale=s1))) + float(np.sum(stats.t.logpdf(x_s, df=nu2, scale=s2))))

    def nll_het(p):
        bs, lnu1, lnu2, ls1, c_h, ls2 = p
        nu1, nu2 = 2.05 + np.exp(np.clip(lnu1, -4, 4)), 2.05 + np.exp(np.clip(lnu2, -4, 4))
        s1 = np.exp(np.clip(ls1 + c_h * np.log1p(x_s ** 2), -4, 4))
        s2 = np.exp(np.clip(ls2, -4, 4))
        return -(float(np.sum(stats.t.logpdf(y_s - bs * x_s, df=nu1, scale=s1))) + float(np.sum(stats.t.logpdf(x_s, df=nu2, scale=s2))))

    r_hom = optimize.minimize(nll_hom, [b0, np.log(2.5), np.log(2.5), np.log(0.8), np.log(0.8)], method="BFGS")
    r_het = optimize.minimize(nll_het, [b0, np.log(2.5), np.log(2.5), np.log(0.8), 0.1, np.log(0.8)], method="BFGS")
    return float(r_het.x[0]) * (s_y / s_x), -float(r_hom.fun), -float(r_het.fun)


def analyze_step1(s1_data):
    out = {}
    Y_all = np.vstack([s1_data["plains"]["Y"], s1_data["coastal"]["Y"]])
    X_all = np.vstack([s1_data["plains"]["X"], s1_data["coastal"]["X"]])
    W_all = np.vstack([s1_data["plains"]["W"], s1_data["coastal"]["W"]])
    yr_all, xr_all, _, _, _ = _resid_w(Y_all, X_all, W_all)
    n_p = S1_N_CLASS * S1_T

    for idx_c, cname in enumerate(("plains", "coastal")):
        d = s1_data[cname]
        Y, X, W, We = d["Y"], d["X"], d["W"], d["W_extra"]
        scale_mwh = S1_N_CLASS * 12.0 * d["dx"]
        yr, xr, Yt, Xt, Wt = _resid_w(Y, X, W)

        b_gold, d_gold, ll_sim = _s1_fit_sim_t(yr, xr)
        b_twfe = float(np.dot(xr, yr) / np.dot(xr, xr))
        e_twfe = yr - b_twfe * xr
        r2_twfe = 1.0 - float(np.var(Yt - b_twfe * Xt - (np.dot(Wt, Yt - b_twfe * Xt) / np.dot(Wt, Wt)) * Wt) / np.var(Yt))
        A_pols = np.column_stack([np.ones(len(Y.ravel())), X.ravel(), W.ravel()])
        b_pols = float(np.linalg.lstsq(A_pols, Y.ravel(), rcond=None)[0][1])
        dY = (Y[:, 1:] - Y[:, :-1]) - (Y[:, 1:] - Y[:, :-1]).mean(axis=0, keepdims=True)
        dX = (X[:, 1:] - X[:, :-1]) - (X[:, 1:] - X[:, :-1]).mean(axis=0, keepdims=True)
        dW = (W[:, 1:] - W[:, :-1]) - (W[:, 1:] - W[:, :-1]).mean(axis=0, keepdims=True)
        b_fd = float(np.linalg.lstsq(np.column_stack([dX.ravel(), dW.ravel()]), dY.ravel(), rcond=None)[0][0])
        b_cub = float(np.linalg.lstsq(np.column_stack([xr, xr ** 2, xr ** 3]), yr, rcond=None)[0][0])
        b_het, ll_hom, ll_het = _s1_fit_exog_het_t(yr, xr)
        m5 = (np.abs(xr) <= np.percentile(np.abs(xr), 95)) & (np.abs(yr) <= np.percentile(np.abs(yr), 95))
        m10 = (np.abs(xr) <= np.percentile(np.abs(xr), 90)) & (np.abs(yr) <= np.percentile(np.abs(yr), 90))
        b_trim5 = float(np.dot(xr[m5], yr[m5]) / np.dot(xr[m5], xr[m5]))
        b_trim10 = float(np.dot(xr[m10], yr[m10]) / np.dot(xr[m10], xr[m10]))

        def k_stat(u1, u2):
            z1, z2 = u1 / np.std(u1), u2 / np.std(u2)
            m11 = np.mean(z1 * z2)
            k22 = np.mean((z1 ** 2) * (z2 ** 2)) - 1.0 - 2 * m11 ** 2
            k31 = np.mean((z1 ** 3) * z2) - 3 * m11
            k13 = np.mean(z1 * (z2 ** 3)) - 3 * m11
            return float(np.sqrt(k22 ** 2 + k31 ** 2 + k13 ** 2)), float(k22), float(k31)

        k_gold, _, _ = k_stat(yr - b_gold * xr, xr - d_gold * yr)
        k_twfe, k22_tw, k31_tw = k_stat(e_twfe, xr)
        k_het, _, _ = k_stat(yr - b_het * xr, xr)
        sv_x = np.linalg.svd(_tw(X), compute_uv=False)

        b_lap, _ = _s1_fit_sim_laplace(yr, xr)
        b_gg115 = _s1_fit_sim_gg(yr, xr, 1.15)
        b_gg130 = _s1_fit_sim_gg(yr, xr, 1.30)
        b_sech = _s1_fit_sim_sech(yr, xr)
        b_skewt = _s1_fit_sim_skewt(yr, xr)
        b_gmm2 = _s1_fit_cumulant_gmm(yr, xr, "2step")
        b_cue = _s1_fit_cumulant_gmm(yr, xr, "cue")
        b_gmmeq = _s1_fit_cumulant_gmm(yr, xr, "equal")
        b_fica_lc = _s1_fit_fastica(yr, xr, "logcosh")
        b_fica_k = _s1_fit_fastica(yr, xr, "cube")
        yr_g = yr_all[:n_p] if idx_c == 0 else yr_all[n_p:]
        xr_g = xr_all[:n_p] if idx_c == 0 else xr_all[n_p:]
        b_glob, _, _ = _s1_fit_sim_t(yr_g, xr_g)
        u_init = yr - b_gold * xr
        w_hub = np.minimum(1.0, (2.5 * np.std(u_init)) / np.maximum(np.abs(u_init), 1e-8))
        b_hub, _, _ = _s1_fit_sim_t(yr, xr, weights=w_hub)
        yr_e, xr_e, _, _, _ = _resid_w(Y, X, W, extra_W=We)
        b_exw, _, _ = _s1_fit_sim_t(yr_e, xr_e)
        yr_48, xr_48, _, _, _ = _resid_w(Y[:, 12:], X[:, 12:], W[:, 12:])
        b_48, _, _ = _s1_fit_sim_t(yr_48, xr_48)
        yr_42, xr_42, _, _, _ = _resid_w(Y[:, 18:], X[:, 18:], W[:, 18:])
        b_42, _, _ = _s1_fit_sim_t(yr_42, xr_42)

        fam_betas = [
            b_gold, b_lap, b_gg115, b_gg130, b_sech, b_skewt,
            b_gmm2, b_cue, b_gmmeq, b_fica_lc, b_fica_k,
            b_glob, b_hub, b_exw, b_48, b_42,
        ]
        b_inv = float(np.dot(yr, yr) / np.dot(xr, yr))
        b_over = b_gold * 1.48

        out[cname] = {
            "truth_mwh": d["truth_mwh"],
            "golden_mwh": b_gold * scale_mwh,
            "beta_gold": b_gold, "delta_gold": d_gold,
            "family_mwh": [b * scale_mwh for b in fam_betas],
            "twfe_mwh": b_twfe * scale_mwh,
            "pols_mwh": b_pols * scale_mwh,
            "fd_mwh": b_fd * scale_mwh,
            "cub_mwh": b_cub * scale_mwh,
            "het_mwh": b_het * scale_mwh,
            "trim5_mwh": b_trim5 * scale_mwh,
            "trim10_mwh": b_trim10 * scale_mwh,
            "inv_mwh": b_inv * scale_mwh,
            "over_mwh": b_over * scale_mwh,
            "r2_twfe": r2_twfe,
            "lr_vs_hom": 2.0 * (ll_sim - ll_hom),
            "lr_vs_het": 2.0 * (ll_sim - ll_het),
            "k_gold": k_gold, "k_twfe": k_twfe, "k_het": k_het,
            "k22_twfe": k22_tw, "k31_twfe": k31_tw,
            "sv1_sv2": float(sv_x[0] / sv_x[1]),
            "min_Y": float(Y.min()), "min_X": float(X.min()),
        }
    return out


# =============================================================================
# STEP 2: DYNAMIC BINARY PANEL INITIAL CONDITIONS & STATE DEPENDENCE
# (Heckman 1981 / Wooldridge 2005 / Rabe-Hesketh-Skrondal 2013 / Honore-Kyriazidou 2000)
# =============================================================================

_GH16_X, _GH16_W = hermgauss(16)
_GH16_Z = np.sqrt(2.0) * _GH16_X
_GH16_P = _GH16_W / np.sqrt(np.pi)

_GH20_X, _GH20_W = hermgauss(20)
_GH20_Z = np.sqrt(2.0) * _GH20_X
_GH20_P = _GH20_W / np.sqrt(np.pi)

_GH32_X, _GH32_W = hermgauss(32)
_GH32_Z = np.sqrt(2.0) * _GH32_X
_GH32_P = _GH32_W / np.sqrt(np.pi)


def simulate_step2(seed):
    """3,000 33/11 kV transformer bays per class x 7 NZ FYs (FY2019/20..FY2025/26).

    Stationary burned-in dynamic binary Logit panel:
        P(Y_{it} = 1 | Y_{i,t-1}, X_{it}, W_{it}, alpha_i) = Lambda(alpha_i + gamma*Y_{i,t-1} + beta_x*X_std_{it} + 0.02*W_extra_{it})
    Observed peak bay load X_{it} (MW) is strictly positive (min > 7 MW).
    Exact avoided annual trips from post-trip reconditioning (removing prior-trip carryover gamma -> 0):
        Avoided_Rate = E[ Y_{i,t-1} * (Lambda(alpha_i + gamma + beta*X_{it}) - Lambda(alpha_i + beta*X_{it})) ]
                     = E[ Y_{it} ] - E[ Lambda(alpha_i + beta*X_{it}) ]   (1-year == steady-state identically!)
    """
    rng = np.random.default_rng(seed + 202)
    N, T, burn = S2_N_CLASS, S2_T, 30
    Ttot = burn + T + 1
    classes = {
        "ind": {
            "mu_a": -0.90, "sig_a": 2.75, "gamma": 1.38, "beta": 0.72,
            "x_mu": 16.5, "mwh_per_trip": S2_MWH_PER_TRIP_IND,
        },
        "sub": {
            "mu_a": -0.85, "sig_a": 2.70, "gamma": 1.32, "beta": 0.68,
            "x_mu": 13.8, "mwh_per_trip": S2_MWH_PER_TRIP_SUB,
        },
    }
    data = {}
    for cname, p in classes.items():
        alpha = rng.normal(p["mu_a"], p["sig_a"], size=N)
        mx = rng.normal(0.0, 0.45, size=N)
        X_std_all = mx[:, None] + rng.normal(0.0, 0.85, size=(N, Ttot))
        W_extra_all = rng.normal(0.0, 1.0, size=(N, Ttot))
        Y_all = np.zeros((N, Ttot), dtype=int)
        p0_init = 1.0 / (1.0 + np.exp(-np.clip(alpha + p["beta"] * X_std_all[:, 0], -25, 25)))
        Y_all[:, 0] = (rng.random(N) < p0_init).astype(int)
        for t in range(1, Ttot):
            eta = alpha + p["gamma"] * Y_all[:, t - 1] + p["beta"] * X_std_all[:, t] + 0.015 * W_extra_all[:, t]
            Y_all[:, t] = (rng.random(N) < 1.0 / (1.0 + np.exp(-np.clip(eta, -25, 25)))).astype(int)

        Y = Y_all[:, burn:]
        X_std = X_std_all[:, burn:]
        W_extra = W_extra_all[:, burn:]
        # Strictly positive physical peak bay load X_mw (MW)
        X_mw = p["x_mu"] + 1.25 * X_std
        # Exact sample-population truth over transition periods t=1..T
        eta0 = alpha[:, None] + p["beta"] * X_std[:, 1:] + 0.015 * W_extra[:, 1:]
        p1 = 1.0 / (1.0 + np.exp(-np.clip(eta0 + p["gamma"], -25, 25)))
        p0 = 1.0 / (1.0 + np.exp(-np.clip(eta0, -25, 25)))
        true_avoid_rate = float(np.mean(Y[:, :-1] * (p1 - p0)))
        data[cname] = {
            "Y": Y, "X": X_mw, "X_std": X_std, "W_extra": W_extra,
            "gamma_true": p["gamma"], "beta_true": p["beta"],
            "mwh_per_trip": p["mwh_per_trip"],
            "truth_avoid_rate": true_avoid_rate,
            "truth_mwh": N * true_avoid_rate * p["mwh_per_trip"],
        }
    return data


def _s2_fit_logit_glm(A, y):
    def f(w):
        z = np.clip(A @ w, -25, 25)
        pr = 1.0 / (1.0 + np.exp(-z))
        return float(np.sum(np.log1p(np.exp(z)) - y * z)), A.T @ (pr - y)
    return optimize.minimize(f, np.zeros(A.shape[1]), jac=True, method="BFGS")


def _s2_heckman_joint(Y, Xc, link="logit", gh_z=_GH20_Z, gh_p=_GH20_P):
    """Heckman (1981) Joint Initial-Conditions RE Logit/Probit MLE."""
    N = Y.shape[0]
    Y_tr, Y_lg, X_tr = Y[:, 1:], Y[:, :-1], Xc[:, 1:]
    Y0, X0 = Y[:, 0].astype(float), Xc[:, 0]
    y_bar = float(Y_tr.mean())
    sc = 1.0 if link == "logit" else 0.58

    def f(p):
        a0, g, b, lsig, d0, d1, th = p
        sig = np.exp(np.clip(lsig, -3.0, 2.5))
        u_q = sig * gh_z[None, :]
        a_q = a0 + u_q
        eta_0 = d0 + d1 * X0[:, None] + th * u_q
        eta = a_q[:, None, :] + g * Y_lg[:, :, None] + b * X_tr[:, :, None]
        if link == "logit":
            pr0 = 1.0 / (1.0 + np.exp(-np.clip(eta_0, -25, 25)))
            prt = 1.0 / (1.0 + np.exp(-np.clip(eta, -25, 25)))
            lp0 = Y0[:, None] * eta_0 - np.logaddexp(0.0, eta_0)
            lpt = Y_tr[:, :, None] * eta - np.logaddexp(0.0, eta)
            s0 = Y0[:, None] - pr0
            st = Y_tr[:, :, None] - prt
        else:
            e0c = np.clip(eta_0, -7.5, 7.5)
            etc = np.clip(eta, -7.5, 7.5)
            pr0 = np.clip(stats.norm.cdf(e0c), 1e-12, 1.0 - 1e-12)
            prt = np.clip(stats.norm.cdf(etc), 1e-12, 1.0 - 1e-12)
            lp0 = Y0[:, None] * np.log(pr0) + (1.0 - Y0[:, None]) * np.log(1.0 - pr0)
            lpt = Y_tr[:, :, None] * np.log(prt) + (1.0 - Y_tr[:, :, None]) * np.log(1.0 - prt)
            s0 = stats.norm.pdf(e0c) * (Y0[:, None] / pr0 - (1.0 - Y0[:, None]) / (1.0 - pr0))
            st = stats.norm.pdf(etc) * (Y_tr[:, :, None] / prt - (1.0 - Y_tr[:, :, None]) / (1.0 - prt))
        log_li = lp0 + lpt.sum(axis=1)
        m = log_li.max(axis=1, keepdims=True)
        w = np.exp(log_li - m) * gh_p[None, :]
        s = w.sum(axis=1, keepdims=True)
        ll = float(np.sum(m[:, 0] + np.log(s[:, 0])))
        wp = w / s
        set_i = st.sum(axis=1)
        gr = -np.array([
            float(np.sum(wp * set_i)),
            float(np.sum(wp * np.sum(st * Y_lg[:, :, None], axis=1))),
            float(np.sum(wp * np.sum(st * X_tr[:, :, None], axis=1))),
            float(np.sum(wp * (set_i + th * s0) * u_q)),
            float(np.sum(wp * s0)),
            float(np.sum(wp * s0 * X0[:, None])),
            float(np.sum(wp * s0 * u_q)),
        ])
        return -ll, gr

    init = [-0.9 * sc, 1.3 * sc, 0.7 * sc, np.log(2.6 * sc), -0.4 * sc, 0.6 * sc, 1.0]
    res = optimize.minimize(f, init, jac=True, method="BFGS", options={"gtol": 1e-4})
    a0, g, b, lsig, d0, d1, th = res.x
    sig = np.exp(lsig)
    u_q = sig * gh_z[None, :]
    a_q = a0 + u_q
    eta_0 = d0 + d1 * X0[:, None] + th * u_q
    eta0_cf = a_q[:, None, :] + b * X_tr[:, :, None]
    eta = eta0_cf + g * Y_lg[:, :, None]
    if link == "logit":
        lp0 = Y0[:, None] * eta_0 - np.logaddexp(0.0, eta_0)
        lpt = Y_tr[:, :, None] * eta - np.logaddexp(0.0, eta)
        p1_q = 1.0 / (1.0 + np.exp(-np.clip(eta0_cf + g, -25, 25)))
        p0_q = 1.0 / (1.0 + np.exp(-np.clip(eta0_cf, -25, 25)))
    else:
        e0c, etc = np.clip(eta_0, -7.5, 7.5), np.clip(eta, -7.5, 7.5)
        pr0 = np.clip(stats.norm.cdf(e0c), 1e-12, 1.0 - 1e-12)
        prt = np.clip(stats.norm.cdf(etc), 1e-12, 1.0 - 1e-12)
        lp0 = Y0[:, None] * np.log(pr0) + (1.0 - Y0[:, None]) * np.log(1.0 - pr0)
        lpt = Y_tr[:, :, None] * np.log(prt) + (1.0 - Y_tr[:, :, None]) * np.log(1.0 - prt)
        p1_q = stats.norm.cdf(np.clip(eta0_cf + g, -7.5, 7.5))
        p0_q = stats.norm.cdf(np.clip(eta0_cf, -7.5, 7.5))
    log_li = lp0 + lpt.sum(axis=1)
    m = log_li.max(axis=1, keepdims=True)
    w = np.exp(log_li - m) * gh_p[None, :]
    wp = w / w.sum(axis=1, keepdims=True)
    diff_q = p1_q - p0_q
    av_post = float(np.mean(Y_lg * np.sum(diff_q * wp[:, None, :], axis=2)))
    av_last = float(np.mean(Y_lg[:, -1] * np.sum(diff_q[:, -1, :] * wp, axis=1)))
    av_marg = y_bar - float(np.mean(np.sum(p0_q * gh_p[None, None, :], axis=2)))

    # Predicted distant-lag recurrence P(Y_t=1 | Y_{t-1}=0, Y_0=1) for t >= 2 using posterior p(alpha | Y_0=1, X_0)
    m_y0 = Y0 == 1.0
    l0_y1 = lp0[m_y0]
    m0 = l0_y1.max(axis=1, keepdims=True)
    w_y0 = np.exp(l0_y1 - m0) * gh_p[None, :]
    w_y0 /= w_y0.sum(axis=1, keepdims=True)
    # Exact conditional probability given Y_0=1 and Y_{t-1}=0 via full posterior wp on the (Y_0=1, Y_{t-1}=0) cells
    mask_dl = (Y0[:, None] == 1.0) & (Y_lg[:, 1:] == 0)
    pred_p0_dl = np.sum(p0_q[:, 1:, :] * wp[:, None, :], axis=2)
    p_dl_pred = float(np.mean(pred_p0_dl[mask_dl]))
    return {
        "g": float(g), "sig": float(sig), "ll": -float(res.fun),
        "av_post": av_post, "av_marg": av_marg, "av_last": av_last,
        "p_dl_pred": p_dl_pred,
    }


def _s2_wooldridge_cmle(Y, Xc, Z_init, extra_cov=None, year_fe=False, het_y0=False,
                        link="logit", include_init=True, gh_z=_GH20_Z, gh_p=_GH20_P):
    """Wooldridge (2005) Conditional Dynamic RE Logit/Probit CMLE (and Naive RE when include_init=False)."""
    N, Tp1 = Y.shape
    T = Tp1 - 1
    Y_tr, Y_lg, X_tr = Y[:, 1:], Y[:, :-1], Xc[:, 1:]
    Y0 = Y[:, 0].astype(float)
    y_bar = float(Y_tr.mean())
    sc = 1.0 if link == "logit" else 0.58
    k_z = Z_init.shape[1] if include_init else 0
    k_ex = 1 if extra_cov is not None else 0
    k_yr = (T - 1) if year_fe else 0
    k_ls = 2 if (include_init and het_y0) else 1

    # Layout: [a0, g, b, (b_ex), (yr_1..yr_{T-1}), (z_coefs), (lsig0, [lsig1])]
    def unpack(p):
        idx = 0
        a0, g, b = p[0], p[1], p[2]
        idx = 3
        b_ex = p[idx] if k_ex else 0.0
        idx += k_ex
        yr_c = np.concatenate([[0.0], p[idx : idx + k_yr]]) if k_yr else np.zeros(T)
        idx += k_yr
        zc = p[idx : idx + k_z]
        idx += k_z
        lsc = p[idx : idx + k_ls]
        return a0, g, b, b_ex, yr_c, zc, lsc

    def f(p):
        a0, g, b, b_ex, yr_c, zc, lsc = unpack(p)
        mu = a0 + (Z_init @ zc if k_z else 0.0)
        if np.ndim(mu) == 0:
            mu = np.full(N, mu)
        if k_ls == 2:
            sig = np.exp(np.clip(lsc[0] + lsc[1] * Y0, -3.0, 2.5))
        else:
            sig = np.full(N, np.exp(np.clip(lsc[0], -3.0, 2.5)))
        u_q = sig[:, None] * gh_z[None, :]
        a_q = mu[:, None] + u_q
        base = b * X_tr + (b_ex * extra_cov[:, 1:] if k_ex else 0.0) + yr_c[None, :]
        eta = a_q[:, None, :] + g * Y_lg[:, :, None] + base[:, :, None]
        if link == "logit":
            prt = 1.0 / (1.0 + np.exp(-np.clip(eta, -25, 25)))
            lpt = Y_tr[:, :, None] * eta - np.logaddexp(0.0, eta)
            st = Y_tr[:, :, None] - prt
        else:
            etc = np.clip(eta, -7.5, 7.5)
            prt = np.clip(stats.norm.cdf(etc), 1e-12, 1.0 - 1e-12)
            lpt = Y_tr[:, :, None] * np.log(prt) + (1.0 - Y_tr[:, :, None]) * np.log(1.0 - prt)
            st = stats.norm.pdf(etc) * (Y_tr[:, :, None] / prt - (1.0 - Y_tr[:, :, None]) / (1.0 - prt))
        log_li = lpt.sum(axis=1)
        m = log_li.max(axis=1, keepdims=True)
        w = np.exp(log_li - m) * gh_p[None, :]
        s = w.sum(axis=1, keepdims=True)
        ll = float(np.sum(m[:, 0] + np.log(s[:, 0])))
        wp = w / s
        set_i = st.sum(axis=1)
        d_mu = np.sum(wp * set_i, axis=1)
        grad = [
            float(d_mu.sum()),
            float(np.sum(wp * np.sum(st * Y_lg[:, :, None], axis=1))),
            float(np.sum(wp * np.sum(st * X_tr[:, :, None], axis=1))),
        ]
        if k_ex:
            grad.append(float(np.sum(wp * np.sum(st * extra_cov[:, 1:, None], axis=1))))
        if k_yr:
            st_t = np.sum(wp[:, None, :] * st, axis=2)  # (N, T)
            for tt in range(1, T):
                grad.append(float(st_t[:, tt].sum()))
        if k_z:
            grad.extend(list(Z_init.T @ d_mu))
        d_ls = np.sum(wp * set_i * u_q, axis=1)
        grad.append(float(d_ls.sum()))
        if k_ls == 2:
            grad.append(float(np.dot(d_ls, Y0)))
        return -ll, -np.array(grad)

    init = [-1.5 * sc if include_init else -0.8 * sc, 1.3 * sc if include_init else 1.8 * sc, 0.7 * sc]
    if k_ex:
        init.append(0.0)
    if k_yr:
        init.extend([0.0] * k_yr)
    if k_z:
        init.extend([2.5 * sc] + [0.0] * (k_z - 1))
    init.append(np.log(1.9 * sc))
    if k_ls == 2:
        init.append(0.0)
    res = optimize.minimize(f, init, jac=True, method="BFGS", options={"gtol": 1e-4})
    a0, g, b, b_ex, yr_c, zc, lsc = unpack(res.x)
    mu = a0 + (Z_init @ zc if k_z else 0.0)
    if np.ndim(mu) == 0:
        mu = np.full(N, mu)
    sig = np.exp(lsc[0] + lsc[1] * Y0) if k_ls == 2 else np.full(N, np.exp(lsc[0]))
    a_q = mu[:, None] + sig[:, None] * gh_z[None, :]
    base = b * X_tr + (b_ex * extra_cov[:, 1:] if k_ex else 0.0) + yr_c[None, :]
    eta0_cf = a_q[:, None, :] + base[:, :, None]
    eta = eta0_cf + g * Y_lg[:, :, None]
    if link == "logit":
        lpt = Y_tr[:, :, None] * eta - np.logaddexp(0.0, eta)
        p1_q = 1.0 / (1.0 + np.exp(-np.clip(eta0_cf + g, -25, 25)))
        p0_q = 1.0 / (1.0 + np.exp(-np.clip(eta0_cf, -25, 25)))
    else:
        etc = np.clip(eta, -7.5, 7.5)
        prt = np.clip(stats.norm.cdf(etc), 1e-12, 1.0 - 1e-12)
        lpt = Y_tr[:, :, None] * np.log(prt) + (1.0 - Y_tr[:, :, None]) * np.log(1.0 - prt)
        p1_q = stats.norm.cdf(np.clip(eta0_cf + g, -7.5, 7.5))
        p0_q = stats.norm.cdf(np.clip(eta0_cf, -7.5, 7.5))
    log_li = lpt.sum(axis=1)
    m = log_li.max(axis=1, keepdims=True)
    w = np.exp(log_li - m) * gh_p[None, :]
    wp = w / w.sum(axis=1, keepdims=True)
    av_post = float(np.mean(Y_lg * np.sum((p1_q - p0_q) * wp[:, None, :], axis=2)))
    av_marg = y_bar - float(np.mean(np.sum(p0_q * gh_p[None, None, :], axis=2)))

    # Model-implied distant-lag recurrence P(Y_t=1 | Y_{t-1}=0, Y_0=1) for t >= 2
    # Crucial: under Naive RE (include_init=False), the prior assumes alpha _|_ Y_0, so
    # integrating over the model's prior p(alpha | Y_0=1) = p(alpha) misses the Y_0=1 shift!
    # Even better: simulate forward conditional on Y_0=1 using the model's own generative law!
    mask_dl = (Y0[:, None] == 1.0) & (Y_lg[:, 1:] == 0)
    # Forward-exact probability of (Y_{t-1}=0, Y_t=1) vs (Y_{t-1}=0) given Y_0=1 under model's p(alpha | Y_0, X):
    # Compute exact Markov chain state probabilities P(Y_t=1 | alpha_q, Y_0) recursively for t=1..T!
    p_state = Y0[:, None].repeat(len(gh_z), axis=1)  # P(Y_0=1 | Y_0) in {0, 1}
    num_dl, den_dl = 0.0, 0.0
    for tt in range(T):
        p_t_1 = p1_q[:, tt, :]
        p_t_0 = p0_q[:, tt, :]
        if tt >= 1:
            # Among Y_0=1 bays: joint P(Y_{tt-1}=0 and Y_tt=1) and marginal P(Y_{tt-1}=0)
            p_prev0 = 1.0 - p_state[Y0 == 1.0]
            num_dl += float(np.mean(np.sum(p_prev0 * p_t_0[Y0 == 1.0] * gh_p[None, :], axis=1)))
            den_dl += float(np.mean(np.sum(p_prev0 * gh_p[None, :], axis=1)))
        p_state = p_state * p_t_1 + (1.0 - p_state) * p_t_0
    p_dl_fwd = num_dl / max(den_dl, 1e-9)
    return {
        "g": float(g), "sig": float(np.mean(sig)), "ll": -float(res.fun),
        "av_post": av_post, "av_marg": av_marg, "p_dl_fwd": p_dl_fwd,
    }


def _s2_wooldridge_mix2(Y, Xc, Z_init):
    """2-Component Gaussian-Mixture Random-Effects Wooldridge CMLE (semi-nonparametric alpha_i)."""
    Y_tr, Y_lg, X_tr = Y[:, 1:], Y[:, :-1], Xc[:, 1:]
    gh_z, gh_p = _GH16_Z, _GH16_P
    Q = len(gh_z)

    def f(p):
        a0, dm, g, b, a1, a2, ls1, ls2, lpi = p
        pi1 = 1.0 / (1.0 + np.exp(-lpi))
        s1, s2 = np.exp(ls1), np.exp(ls2)
        mu_base = a0 + a1 * Z_init[:, 0] + a2 * Z_init[:, 1]
        a_q = np.concatenate([
            mu_base[:, None] - (1.0 - pi1) * dm + s1 * gh_z[None, :],
            mu_base[:, None] + pi1 * dm + s2 * gh_z[None, :],
        ], axis=1)
        w_q = np.concatenate([pi1 * gh_p, (1.0 - pi1) * gh_p])
        eta = a_q[:, None, :] + g * Y_lg[:, :, None] + b * X_tr[:, :, None]
        prt = 1.0 / (1.0 + np.exp(-np.clip(eta, -25, 25)))
        lpt = Y_tr[:, :, None] * eta - np.logaddexp(0.0, eta)
        log_li = lpt.sum(axis=1)
        m = log_li.max(axis=1, keepdims=True)
        w = np.exp(log_li - m) * w_q[None, :]
        s = w.sum(axis=1, keepdims=True)
        ll = float(np.sum(m[:, 0] + np.log(s[:, 0])))
        wp = w / s
        st = Y_tr[:, :, None] - prt
        se = st.sum(axis=1)
        wp1, wp2 = wp[:, :Q], wp[:, Q:]
        se1, se2 = se[:, :Q], se[:, Q:]
        d_mu = np.sum(wp * se, axis=1)
        d_dm = float(np.sum(wp1 * se1 * (-(1.0 - pi1)) + wp2 * se2 * pi1))
        d_g = float(np.sum(wp * np.sum(st * Y_lg[:, :, None], axis=1)))
        d_b = float(np.sum(wp * np.sum(st * X_tr[:, :, None], axis=1)))
        d_ls1 = float(np.sum(wp1 * se1 * (s1 * gh_z[None, :])))
        d_ls2 = float(np.sum(wp2 * se2 * (s2 * gh_z[None, :])))
        d_lpi = float(np.sum(wp1 * (1.0 - pi1) - wp2 * pi1) + pi1 * (1.0 - pi1) * dm * np.sum(d_mu))
        gr = -np.array([
            float(d_mu.sum()), d_dm, d_g, d_b,
            float(np.dot(d_mu, Z_init[:, 0])), float(np.dot(d_mu, Z_init[:, 1])),
            d_ls1, d_ls2, d_lpi,
        ])
        return -ll, gr

    bounds = [(-8, 8), (-4, 4), (-2, 6), (-4, 4), (-2, 10), (-4, 4), (-2.0, 2.0), (-2.0, 2.0), (-3.0, 3.0)]
    res = optimize.minimize(
        f, [-1.6, 0.8, 1.35, 0.70, 2.6, 0.0, np.log(1.5), np.log(2.0), 0.0],
        jac=True, method="L-BFGS-B", bounds=bounds, options={"maxiter": 40},
    )
    a0, dm, g, b, a1, a2, ls1, ls2, lpi = res.x
    pi1 = 1.0 / (1.0 + np.exp(-lpi))
    s1, s2 = np.exp(ls1), np.exp(ls2)
    mu_base = a0 + a1 * Z_init[:, 0] + a2 * Z_init[:, 1]
    a_q = np.concatenate([
        mu_base[:, None] - (1.0 - pi1) * dm + s1 * gh_z[None, :],
        mu_base[:, None] + pi1 * dm + s2 * gh_z[None, :],
    ], axis=1)
    w_q = np.concatenate([pi1 * gh_p, (1.0 - pi1) * gh_p])
    eta0_cf = a_q[:, None, :] + b * X_tr[:, :, None]
    eta = eta0_cf + g * Y_lg[:, :, None]
    lpt = Y_tr[:, :, None] * eta - np.logaddexp(0.0, eta)
    log_li = lpt.sum(axis=1)
    m = log_li.max(axis=1, keepdims=True)
    w = np.exp(log_li - m) * w_q[None, :]
    wp = w / w.sum(axis=1, keepdims=True)
    diff_q = 1.0 / (1.0 + np.exp(-np.clip(eta0_cf + g, -25, 25))) - 1.0 / (1.0 + np.exp(-np.clip(eta0_cf, -25, 25)))
    return float(np.mean(Y_lg * np.sum(diff_q * wp[:, None, :], axis=2)))


def _s2_heckman_singer(Y, Xc, Z_init, K=5):
    """Heckman-Singer (1984) K-point discrete-mass nonparametric initial-conditions Dynamic Logit MLE."""
    Y_tr, Y_lg, X_tr = Y[:, 1:], Y[:, :-1], Xc[:, 1:]

    def f(p):
        g, b, a1, a2 = p[0], p[1], p[2], p[3]
        locs = p[4 : 4 + K]
        logits = np.concatenate([[0.0], p[4 + K : 4 + 2 * K - 1]])
        logits = logits - logits.max()
        w_k = np.exp(logits) / np.sum(np.exp(logits))
        mu_base = a1 * Z_init[:, 0] + a2 * Z_init[:, 1]
        a_q = mu_base[:, None] + locs[None, :]
        eta = a_q[:, None, :] + g * Y_lg[:, :, None] + b * X_tr[:, :, None]
        prt = 1.0 / (1.0 + np.exp(-np.clip(eta, -25, 25)))
        lpt = Y_tr[:, :, None] * eta - np.logaddexp(0.0, eta)
        log_li = lpt.sum(axis=1)
        m = log_li.max(axis=1, keepdims=True)
        w = np.exp(log_li - m) * w_k[None, :]
        s = w.sum(axis=1, keepdims=True)
        ll = float(np.sum(m[:, 0] + np.log(s[:, 0])))
        wp = w / s
        st = Y_tr[:, :, None] - prt
        se = st.sum(axis=1)
        d_mu = np.sum(wp * se, axis=1)
        d_g = float(np.sum(wp * np.sum(st * Y_lg[:, :, None], axis=1)))
        d_b = float(np.sum(wp * np.sum(st * X_tr[:, :, None], axis=1)))
        d_locs = np.sum(wp * se, axis=0)
        d_logits = np.sum(wp[:, 1:] - w_k[None, 1:], axis=0)
        gr = -np.concatenate([
            [d_g, d_b, float(np.dot(d_mu, Z_init[:, 0])), float(np.dot(d_mu, Z_init[:, 1]))],
            d_locs,
            d_logits,
        ])
        return -ll, gr

    locs0 = np.linspace(-4.5, 1.5, K)
    init = [1.35, 0.70, 2.5, 0.0] + list(locs0) + [0.0] * (K - 1)
    bounds = [(-2, 6), (-4, 4), (-2, 10), (-4, 4)] + [(-10, 10)] * K + [(-6, 6)] * (K - 1)
    res = optimize.minimize(f, init, jac=True, method="L-BFGS-B", bounds=bounds, options={"maxiter": 80})
    p = res.x
    g, b, a1, a2 = p[0], p[1], p[2], p[3]
    locs = p[4 : 4 + K]
    logits = np.concatenate([[0.0], p[4 + K : 4 + 2 * K - 1]])
    logits = logits - logits.max()
    w_k = np.exp(logits) / np.sum(np.exp(logits))
    mu_base = a1 * Z_init[:, 0] + a2 * Z_init[:, 1]
    a_q = mu_base[:, None] + locs[None, :]
    eta0_cf = a_q[:, None, :] + b * X_tr[:, :, None]
    eta = eta0_cf + g * Y_lg[:, :, None]
    lpt = Y_tr[:, :, None] * eta - np.logaddexp(0.0, eta)
    log_li = lpt.sum(axis=1)
    m = log_li.max(axis=1, keepdims=True)
    w = np.exp(log_li - m) * w_k[None, :]
    wp = w / w.sum(axis=1, keepdims=True)
    diff_q = 1.0 / (1.0 + np.exp(-np.clip(eta0_cf + g, -25, 25))) - 1.0 / (1.0 + np.exp(-np.clip(eta0_cf, -25, 25)))
    return float(np.mean(Y_lg * np.sum(diff_q * wp[:, None, :], axis=2)))


def _s2_honore_kyriazidou(Y, Xc, bw=0.45):
    """Honore-Kyriazidou (2000) Semiparametric Kernel Conditional Dynamic Logit verification of (gamma, beta)."""
    T = Y.shape[1] - 1
    rows = []
    for s in range(1, T - 1):
        m = (Y[:, s] + Y[:, s + 1]) == 1
        dX_m = Xc[m, s + 1] - Xc[m, s + 2]
        kw = stats.norm.pdf(dX_m / bw)
        ind_A = (Y[m, s + 1] == 1).astype(float)
        dY_end = (Y[m, s + 2] - Y[m, s - 1]).astype(float)
        dX_eff = Xc[m, s + 1] - Xc[m, s]
        rows.append((ind_A, dY_end, dX_eff, kw))
    ia = np.concatenate([r[0] for r in rows])
    dy = np.concatenate([r[1] for r in rows])
    dx = np.concatenate([r[2] for r in rows])
    kw = np.concatenate([r[3] for r in rows])

    def f(p):
        z = np.clip(p[0] * dy + p[1] * dx, -25, 25)
        pr = 1.0 / (1.0 + np.exp(-z))
        return (
            float(np.sum(kw * (np.log1p(np.exp(z)) - ia * z))),
            np.array([float(np.sum(kw * (pr - ia) * dy)), float(np.sum(kw * (pr - ia) * dx))]),
        )

    res = optimize.minimize(f, [1.2, 0.6], jac=True, method="BFGS")
    return float(res.x[0]), float(res.x[1])


def analyze_step2(s2_data):
    out = {}
    for cname in ("ind", "sub"):
        d = s2_data[cname]
        Y, X_mw, We = d["Y"], d["X"], d["W_extra"]
        N, Tp1 = Y.shape
        T = Tp1 - 1
        scale_mwh = N * d["mwh_per_trip"]
        # Standardize observed MW load cleanly for numerical conditioning (exact invariant transformation)
        Xc = (X_mw - X_mw.mean()) / X_mw.std()
        Y_tr, Y_lg, X_tr = Y[:, 1:], Y[:, :-1], Xc[:, 1:]
        Y0, X0 = Y[:, 0].astype(float), Xc[:, 0]
        Xb = Xc[:, 1:].mean(axis=1)
        Z_w = np.column_stack([Y0, Xb])
        Z_rhs = np.column_stack([Y0, Xb, X0])
        Z_full = np.column_stack([Y0] + [Xc[:, t] for t in range(1, Tp1)])
        y_lag_bar = float(Y_lg.mean())

        # Empirical distant-lag recurrence P_obs(Y_t=1 | Y_{t-1}=0, Y_0=1) across t >= 2 (zero-target-handle check!)
        mask_dl = (Y0[:, None] == 1.0) & (Y_lg[:, 1:] == 0)
        p_dl_obs = float(np.mean(Y_tr[:, 1:][mask_dl]))

        # 16 Defensible Consistent Step 2 Variants:
        # V1 (Golden Primary): Heckman (1981) Joint Initial-Conditions RE Logit MLE (Q=20)
        hj20 = _s2_heckman_joint(Y, Xc, link="logit", gh_z=_GH20_Z, gh_p=_GH20_P)
        # V2: Heckman (1981) Joint RE Logit MLE (Q=32)
        hj32 = _s2_heckman_joint(Y, Xc, link="logit", gh_z=_GH32_Z, gh_p=_GH32_P)
        # V3: Heckman (1981) Joint RE Logit Marginal Steady-State Identity (bar_Y - E[Lambda(a+bX)])
        av_hj_marg = hj20["av_marg"]
        # V4: Heckman (1981) Joint RE Logit FY2025/26 Final-Year Evaluation
        av_hj_last = hj20["av_last"]
        # V5: Heckman (1981) Joint RE Probit MLE
        hjp = _s2_heckman_joint(Y, Xc, link="probit", gh_z=_GH16_Z, gh_p=_GH16_P)
        # V6: Wooldridge (2005) CMLE Logit (Q=20, posterior)
        wl20 = _s2_wooldridge_cmle(Y, Xc, Z_w, link="logit", include_init=True)
        # V7: Wooldridge (2005) CMLE Logit (Q=20, marginal steady-state identity)
        av_wl_marg = wl20["av_marg"]
        # V8: Wooldridge (2005) CMLE Logit (Q=32)
        wl32 = _s2_wooldridge_cmle(Y, Xc, Z_w, link="logit", include_init=True, gh_z=_GH32_Z, gh_p=_GH32_P)
        # V9: Wooldridge (2005) CMLE Probit (Q=16)
        wpr = _s2_wooldridge_cmle(Y, Xc, Z_w, link="probit", include_init=True, gh_z=_GH16_Z, gh_p=_GH16_P)
        # V10: Wooldridge (2005) Heteroskedastic-Variance sig(Y0) CMLE
        whet = _s2_wooldridge_cmle(Y, Xc, Z_w, het_y0=True, link="logit", include_init=True, gh_z=_GH16_Z, gh_p=_GH16_P)
        # V11: Rabe-Hesketh & Skrondal (2013) Constrained Initial-Conditions CMLE (Y0, Xbar, X0)
        wrhs = _s2_wooldridge_cmle(Y, Xc, Z_rhs, link="logit", include_init=True, gh_z=_GH16_Z, gh_p=_GH16_P)
        # V12: Full-Mundlak Period-Specific (X1..XT) Wooldridge CMLE
        wfm = _s2_wooldridge_cmle(Y, Xc, Z_full, link="logit", include_init=True, gh_z=_GH16_Z, gh_p=_GH16_P)
        # V13: 2-Component Gaussian-Mixture Random-Effects Wooldridge CMLE
        av_mix2 = _s2_wooldridge_mix2(Y, Xc, Z_w)
        # V14: Heckman-Singer K=5 Discrete-Mass Nonparametric Dynamic Logit MLE
        av_hs5 = _s2_heckman_singer(Y, Xc, Z_w, K=5)
        # V15: Year-FE + Extra-Weather Wooldridge CMLE
        wyex = _s2_wooldridge_cmle(Y, Xc, Z_w, extra_cov=We, year_fe=True, link="logit", include_init=True, gh_z=_GH16_Z, gh_p=_GH16_P)
        # V16: Subperiod (FY2020/21..FY2024/25, T-1 transitions) Wooldridge CMLE
        wsub = _s2_wooldridge_cmle(Y[:, :-1], Xc[:, :-1], np.column_stack([Y0, Xc[:, 1:-1].mean(axis=1)]), link="logit", include_init=True, gh_z=_GH16_Z, gh_p=_GH16_P)

        # Honore-Kyriazidou (2000) distribution-free semiparametric check on (gamma, beta)
        hk_g, hk_b = _s2_honore_kyriazidou(Y, Xc)

        fam_rates = [
            hj20["av_post"], hj32["av_post"], av_hj_marg, av_hj_last, hjp["av_post"],
            wl20["av_post"], av_wl_marg, wl32["av_post"], wpr["av_post"], whet["av_post"],
            wrhs["av_post"], wfm["av_post"], av_mix2, av_hs5, wyex["av_post"], wsub["av_post"],
        ]

        # WRONG ROUTES (BOTH SIDES OF [1.25, 2.25]):
        # 1. Naive RE Dynamic Logit GLMM (omitting Y_0 initial condition -- Rigorous standard & Hurried/Reflex!)
        nre = _s2_wooldridge_cmle(Y, Xc, Z_w, link="logit", include_init=False, gh_z=_GH16_Z, gh_p=_GH16_P)
        # 2. Pooled Dynamic Logit (Direct)
        yc, yl, xc = Y_tr.ravel(), Y_lg.ravel(), X_tr.ravel()
        rp = _s2_fit_logit_glm(np.column_stack([np.ones(len(yc)), yl, xc]), yc)
        wp = rp.x
        ll_pool = -float(rp.fun)
        p0_pool = 1.0 / (1.0 + np.exp(-(wp[0] + wp[2] * xc)))
        p1_pool = 1.0 / (1.0 + np.exp(-(wp[0] + wp[1] + wp[2] * xc)))
        av_pool = float(np.mean(yl * (p1_pool - p0_pool)))
        # Pooled model-implied P(Y_t=1 | Y_{t-1}=0, Y_0=1) == P(Y_t=1 | Y_{t-1}=0)
        p_dl_pool = float(np.mean(1.0 / (1.0 + np.exp(-(wp[0] + wp[2] * X_tr[:, 1:][mask_dl])))))
        # 3. Raw Transition Gap
        av_raw = float((Y_tr[Y_lg == 1].mean() - Y_tr[Y_lg == 0].mean()) * y_lag_bar)
        # 4. One-Fact Shortcut (Pooled Dynamic Logit + Y0 + Xbar WITHOUT Random Effect u_i!)
        y0r, xbr = np.repeat(Y0, T), np.repeat(Xb, T)
        rp0 = _s2_fit_logit_glm(np.column_stack([np.ones(len(yc)), yl, xc, y0r, xbr]), yc)
        wp0 = rp0.x
        av_onefact = float(np.mean(yl * (
            1.0 / (1.0 + np.exp(-(wp0[0] + wp0[1] + wp0[2] * xc + wp0[3] * y0r + wp0[4] * xbr)))
            - 1.0 / (1.0 + np.exp(-(wp0[0] + wp0[2] * xc + wp0[3] * y0r + wp0[4] * xbr)))
        )))
        # 5. Linear Arellano-Bond FD-2SLS (Generous / R223 dynamic panel GMM!)
        dY = Y[:, 2:] - Y[:, 1:-1]
        dYl = Y[:, 1:-1] - Y[:, :-2]
        dX = Xc[:, 2:] - Xc[:, 1:-1]
        Yl2 = Y[:, :-2]
        b_ab = np.linalg.solve(
            np.column_stack([Yl2.ravel(), dX.ravel()]).T @ np.column_stack([dYl.ravel(), dX.ravel()]),
            np.column_stack([Yl2.ravel(), dX.ravel()]).T @ dY.ravel(),
        )
        av_ab = float(b_ab[0] * y_lag_bar)
        # 6. Linear Blundell-Bond Levels-IV
        Ylev = Y[:, 2:].ravel()
        A_lev = np.column_stack([np.ones(len(Ylev)), Y[:, 1:-1].ravel(), Xc[:, 2:].ravel()])
        Z_lev = np.column_stack([np.ones(len(Ylev)), dYl.ravel(), Xc[:, 2:].ravel()])
        b_bb = np.linalg.solve(Z_lev.T @ A_lev, Z_lev.T @ Ylev)
        av_bb = float(b_bb[1] * y_lag_bar)
        # 7. Linear TWFE OLS (Hedge / Nickell bias -> DEFER!)
        Yt = Y_tr - Y_tr.mean(axis=1, keepdims=True)
        Ylt = Y_lg - Y_lg.mean(axis=1, keepdims=True)
        Xt = X_tr - X_tr.mean(axis=1, keepdims=True)
        b_tw = np.linalg.lstsq(np.column_stack([Ylt.ravel(), Xt.ravel()]), Yt.ravel(), rcond=None)[0]
        av_tw = float(b_tw[0] * y_lag_bar)
        # 8. Static Conditional FE Logit (BUC pairwise, R217 reflex -> DEFER! Also serves as opposite-side over!)
        diffs_y, diffs_yl, diffs_x = [], [], []
        for t1 in range(T):
            for t2 in range(t1 + 1, T):
                m_sw = Y_tr[:, t1] != Y_tr[:, t2]
                diffs_y.append((Y_tr[m_sw, t2] > Y_tr[m_sw, t1]).astype(float))
                diffs_yl.append(Y_lg[m_sw, t2] - Y_lg[m_sw, t1])
                diffs_x.append(X_tr[m_sw, t2] - X_tr[m_sw, t1])
        w_buc = _s2_fit_logit_glm(np.column_stack([np.concatenate(diffs_yl), np.concatenate(diffs_x)]), np.concatenate(diffs_y)).x
        # Evaluated at fleet mean probability (exact upper bound on BUC implied avoided trips)
        pbar = float(Y_tr.mean())
        a_cal = np.log(pbar / (1.0 - pbar))
        av_buc = float(y_lag_bar * (1.0 / (1.0 + np.exp(-(a_cal + w_buc[0]))) - pbar))
        # 9. Cutoff routes: restricting to active switcher bays (0 < sum(Y) < T+1) and running TWFE or unscaled Pooled Logit
        sw_mask = (Y.sum(axis=1) > 0) & (Y.sum(axis=1) < Tp1)
        A_sw = np.column_stack([np.ones(sw_mask.sum() * T), Y_lg[sw_mask].ravel(), X_tr[sw_mask].ravel()])
        w_swp = _s2_fit_logit_glm(A_sw, Y_tr[sw_mask].ravel()).x
        yl_sw, xc_sw = Y_lg[sw_mask].ravel(), X_tr[sw_mask].ravel()
        # Switcher-only Pooled Logit applied across the fleet (dropping chronic all-0/all-1 bays as "constant")
        av_cut_swp = float(np.mean(yl_sw * (
            1.0 / (1.0 + np.exp(-(w_swp[0] + w_swp[1] + w_swp[2] * xc_sw)))
            - 1.0 / (1.0 + np.exp(-(w_swp[0] + w_swp[2] * xc_sw)))
        )))
        # Switcher-only TWFE OLS
        Yt_s = Y_tr[sw_mask] - Y_tr[sw_mask].mean(axis=1, keepdims=True)
        Ylt_s = Y_lg[sw_mask] - Y_lg[sw_mask].mean(axis=1, keepdims=True)
        Xt_s = X_tr[sw_mask] - X_tr[sw_mask].mean(axis=1, keepdims=True)
        b_swtw = np.linalg.lstsq(np.column_stack([Ylt_s.ravel(), Xt_s.ravel()]), Yt_s.ravel(), rcond=None)[0]
        av_cut_swtw = float(b_swtw[0] * y_lag_bar)

        # Distant-lag calibration errors |P_obs(Y_t=1 | Y_{t-1}=0, Y_0=1) - P_pred|
        dl_err_gold = abs(p_dl_obs - wl20["p_dl_fwd"])
        dl_err_nre = abs(p_dl_obs - nre["p_dl_fwd"])
        dl_err_pool = abs(p_dl_obs - p_dl_pool)
        # Linear AB/TWFE distant-lag implied: under linear AR(1) without Y_0 heterogeneity, P(Y_t=1|Y_{t-1}=0, Y_0=1) ~ P(Y_t=1|Y_{t-1}=0)
        p_y_lag0 = float(Y_tr[Y_lg == 0].mean())
        dl_err_lin = abs(p_dl_obs - p_y_lag0)

        out[cname] = {
            "truth_mwh": d["truth_mwh"],
            "golden_mwh": hj20["av_post"] * scale_mwh,
            "gamma_gold": hj20["g"], "gamma_wl": wl20["g"], "gamma_hk": hk_g, "beta_hk": hk_b,
            "family_mwh": [v * scale_mwh for v in fam_rates],
            "nre_mwh": nre["av_post"] * scale_mwh,
            "nre_g": nre["g"], "nre_sig": nre["sig"],
            "pool_mwh": av_pool * scale_mwh,
            "raw_mwh": av_raw * scale_mwh,
            "onefact_mwh": av_onefact * scale_mwh,
            "ab_mwh": av_ab * scale_mwh,
            "bb_mwh": av_bb * scale_mwh,
            "twfe_mwh": av_tw * scale_mwh,
            "buc_mwh": av_buc * scale_mwh,
            "buc_g": float(w_buc[0]), "buc_b": float(w_buc[1]),
            "cut_swp_mwh": av_cut_swp * scale_mwh,
            "cut_swtw_mwh": av_cut_swtw * scale_mwh,
            "lr_nre_vs_pool": 2.0 * (nre["ll"] - ll_pool),
            "lr_wl_vs_nre": 2.0 * (wl20["ll"] - nre["ll"]),
            "p_dl_obs": p_dl_obs, "p_dl_gold": wl20["p_dl_fwd"], "p_dl_nre": nre["p_dl_fwd"],
            "dl_err_gold": dl_err_gold, "dl_err_nre": dl_err_nre,
            "dl_err_pool": dl_err_pool, "dl_err_lin": dl_err_lin,
            "min_Y": float(Y.min()), "min_X": float(X_mw.min()),
        }
    return out


# =============================================================================
# STEP 3: ROBINS (1986) TIME-VARYING CONFOUNDER-COLLIDER FEEDBACK (G-FORMULA)
# Pure A1 -> L2 <- U -> Y, L2 -> A2 with ZERO direct L2 -> Y mediation (0% OS-49!)
# =============================================================================

def simulate_step3(seed):
    rng = np.random.default_rng(seed + 303)
    N = S3_N_ZONE
    n_circ = S3_N_CIRCUITS_ZONE
    zones = {
        "plains": {
            "mu": 235.0, "b1": -16.0, "b2": -22.0, "bU": 36.0,
            "c1": 16.0, "c2": 12.0, "sig_y": 8.5,
        },
        "foothills": {
            "mu": 220.0, "b1": -15.0, "b2": -20.5, "bU": 33.5,
            "c1": 15.0, "c2": 11.0, "sig_y": 8.0,
        },
    }
    data = {}
    for zname, p in zones.items():
        z1_circ_raw = 2.0 * np.tanh(rng.normal(0.0, 1.0, size=n_circ) / 2.0)
        z1_circ = (z1_circ_raw - z1_circ_raw.mean()) / z1_circ_raw.std() * 0.85
        circuit_idx = rng.integers(0, n_circ, size=N)
        Z1 = z1_circ[circuit_idx]
        Z2 = 2.0 * np.tanh(rng.normal(0.0, 1.0, size=N) / 2.0)
        Z_extra = rng.normal(0.0, 1.0, size=N)
        U = 2.0 * np.tanh(rng.normal(0.0, 1.0, size=N) / 2.0)
        eL = 2.0 * np.tanh(rng.normal(0.0, 1.0, size=N) / 2.0)

        # Stage 1 A1: automated fault isolation (depends strictly on baseline Z1, Z2; independent of U!)
        p1 = 1.0 / (1.0 + np.exp(-(0.10 - 0.50 * Z1 - 0.40 * Z2)))
        A1 = (rng.random(N) < p1).astype(float)

        # Intermediate post-isolation backlog L2: PURE COLLIDER A1 -> L2 <- U (ZERO direct L2 -> Y!)
        L2 = 5.0 - 1.75 * A1 + 1.85 * U + 0.20 * Z1 + 0.15 * Z2 + 0.65 * eL

        # Stage 2 A2: automated backfeed switching (strong negative on L2, strong positive on A1)
        # Keep propensity strictly inside [0.035, 0.965] with smooth bounded logit so IPTW/DR/TMLE are super tight!
        lp2_raw = -0.95 + 1.95 * A1 - 0.88 * (L2 - 4.0) - 0.15 * Z1 - 0.12 * Z2
        lp2 = 3.25 * np.tanh(lp2_raw / 3.25)
        p2 = 1.0 / (1.0 + np.exp(-lp2))
        A2 = (rng.random(N) < p2).astype(float)

        # Outcome Y: restoration duration (minutes) -- strictly positive, ZERO L2 -> Y term!
        Y = (
            p["mu"] + p["c1"] * Z1 + p["c2"] * Z2 + 0.25 * Z_extra
            + p["b1"] * A1 + p["b2"] * A2 + p["bU"] * U + rng.normal(0.0, p["sig_y"], size=N)
        )

        # Chronological operational timestamps (minutes from fault onset): t1 < t_L < t2 < Y
        t_stage1 = rng.uniform(3.0, 9.0, size=N)
        t_backlog = t_stage1 + rng.uniform(5.0, 12.0, size=N)
        t_stage2 = t_backlog + rng.uniform(6.0, 14.0, size=N)

        data[zname] = {
            "Y": Y, "A1": A1, "A2": A2, "L2": L2, "Z1": Z1, "Z2": Z2, "Z_extra": Z_extra,
            "circuit_idx": circuit_idx, "z1_circ": z1_circ,
            "t_stage1": t_stage1, "t_backlog": t_backlog, "t_stage2": t_stage2,
            "p1_true": p1, "p2_true": p2,
            "truth_saved_min": -(p["b1"] + p["b2"]),
        }
    return data


def _s3_fit_propensity(A, y, link="logit"):
    if link == "logit":
        def f(w):
            z = np.clip(A @ w, -25, 25)
            pr = 1.0 / (1.0 + np.exp(-z))
            return float(np.sum(np.log1p(np.exp(z)) - y * z) + 1e-4 * np.sum(w[1:] ** 2)), A.T @ (pr - y) + np.concatenate([[0.0], 2e-4 * w[1:]])
        res = optimize.minimize(f, np.zeros(A.shape[1]), jac=True, method="BFGS")
        return 1.0 / (1.0 + np.exp(-np.clip(A @ res.x, -25, 25)))
    def fp(w):
        z = np.clip(A @ w, -7.5, 7.5)
        pr = np.clip(stats.norm.cdf(z), 1e-12, 1.0 - 1e-12)
        phi = stats.norm.pdf(z)
        ll = float(np.sum(y * np.log(pr) + (1.0 - y) * np.log(1.0 - pr)) - 1e-4 * np.sum(w[1:] ** 2))
        gr = A.T @ (phi * (y / pr - (1.0 - y) / (1.0 - pr))) - np.concatenate([[0.0], 2e-4 * w[1:]])
        return -ll, -gr
    res = optimize.minimize(fp, np.zeros(A.shape[1]), jac=True, method="BFGS")
    return np.clip(stats.norm.cdf(np.clip(A @ res.x, -7.5, 7.5)), 1e-6, 1.0 - 1e-6)


def _s3_fit_qr(A, y, tau=0.50):
    b = np.linalg.lstsq(A, y, rcond=None)[0]
    for eps_ir, iters in ((1.0, 10), (0.15, 10)):
        for _ in range(iters):
            r = y - A @ b
            w = np.where(r >= 0, tau, 1.0 - tau) / np.maximum(np.abs(r), eps_ir)
            Aw = A * w[:, None]
            b = np.linalg.solve(Aw.T @ A + 1e-10 * np.eye(A.shape[1]), Aw.T @ y)
    return b


def analyze_step3(s3_data):
    out = {}
    for zname in ("plains", "foothills"):
        d = s3_data[zname]
        Y, A1, A2, L2, Z1, Z2, Ze = d["Y"], d["A1"], d["A2"], d["L2"], d["Z1"], d["Z2"], d["Z_extra"]
        N = len(Y)

        # Helper: Sequential ICE for regime (a1, a2) under specified feature basis
        def run_ice(basis="inter", ridge=0.0, use_extra=False, sl=None):
            if sl is None:
                Ys, A1s, A2s, L2s, Z1s, Z2s, Zes = Y, A1, A2, L2, Z1, Z2, Ze
            else:
                Ys, A1s, A2s, L2s, Z1s, Z2s, Zes = Y[sl], A1[sl], A2[sl], L2[sl], Z1[sl], Z2[sl], Ze[sl]
            Ns = len(Ys)

            def build_x2(l2, z1, z2, ze):
                cols = [np.ones(len(l2)), l2, z1, z2]
                if basis in ("inter", "quad"):
                    cols.extend([l2 * z1, l2 * z2, z1 * z2])
                if basis == "quad":
                    cols.extend([l2 ** 2, z1 ** 2, z2 ** 2])
                if basis == "spline":
                    k1, k2 = np.percentile(L2s, [33.3, 66.7])
                    cols.extend([np.maximum(0.0, l2 - k1), np.maximum(0.0, l2 - k2), l2 * z1, l2 * z2])
                if use_extra:
                    cols.append(ze)
                return np.column_stack(cols)

            def build_x1(z1, z2, ze):
                cols = [np.ones(len(z1)), z1, z2]
                if basis in ("inter", "quad", "spline"):
                    cols.append(z1 * z2)
                if basis == "quad":
                    cols.extend([z1 ** 2, z2 ** 2])
                if use_extra:
                    cols.append(ze)
                return np.column_stack(cols)

            def solve_reg(X, y):
                if ridge <= 0.0:
                    return np.linalg.lstsq(X, y, rcond=None)[0]
                P = ridge * np.eye(X.shape[1])
                P[0, 0] = 0.0
                return np.linalg.solve(X.T @ X + P, X.T @ y)

            X2_full = build_x2(L2s, Z1s, Z2s, Zes)
            X1_full = build_x1(Z1s, Z2s, Zes)
            preds = {}
            q2_map, q1_map = {}, {}
            for a1v, a2v in ((1.0, 1.0), (0.0, 0.0)):
                m2 = (A1s == a1v) & (A2s == a2v)
                c2 = solve_reg(X2_full[m2], Ys[m2])
                Q2 = X2_full @ c2
                m1 = A1s == a1v
                c1 = solve_reg(X1_full[m1], Q2[m1])
                Q1 = X1_full @ c1
                preds[(int(a1v), int(a2v))] = float(np.mean(Q1))
                q2_map[(int(a1v), int(a2v))] = Q2
                q1_map[(int(a1v), int(a2v))] = Q1
            return preds[(0, 0)] - preds[(1, 1)], q2_map, q1_map

        # V1 (Golden Primary): Sequential ICE (full interactions)
        v_ice_inter, q2_g, q1_g = run_ice("inter")
        # V2: Sequential ICE (linear)
        v_ice_lin, _, _ = run_ice("linear")
        # V3: Sequential ICE (quadratic L2/Z)
        v_ice_quad, _, _ = run_ice("quad")
        # V4: Sequential ICE (Ridge alpha=1.0)
        v_ice_ridge, _, _ = run_ice("inter", ridge=1.0)
        # V5: Sequential ICE (piecewise linear / spline knots in L2)
        v_ice_spl, _, _ = run_ice("spline")

        # V6, V7, V8: Parametric G-Computation (linear, quadratic, interacted)
        # Linear G-comp
        XL_lin = np.column_stack([np.ones(N), A1, Z1, Z2])
        bL_lin = np.linalg.lstsq(XL_lin, L2, rcond=None)[0]
        XY_lin = np.column_stack([np.ones(N), A1, A2, L2, Z1, Z2])
        bY_lin = np.linalg.lstsq(XY_lin, Y, rcond=None)[0]
        L2_1 = bL_lin[0] + bL_lin[1] + bL_lin[2] * Z1 + bL_lin[3] * Z2
        L2_0 = bL_lin[0] + bL_lin[2] * Z1 + bL_lin[3] * Z2
        v_gc_lin = float(np.mean(
            (bY_lin[0] + bY_lin[3] * L2_0 + bY_lin[4] * Z1 + bY_lin[5] * Z2)
            - (bY_lin[0] + bY_lin[1] + bY_lin[2] + bY_lin[3] * L2_1 + bY_lin[4] * Z1 + bY_lin[5] * Z2)
        ))
        # Quadratic G-comp (integrating over empirical residuals eL_hat!)
        XL_q = np.column_stack([np.ones(N), A1, Z1, Z2, Z1 ** 2, Z2 ** 2, A1 * Z1, A1 * Z2])
        bL_q = np.linalg.lstsq(XL_q, L2, rcond=None)[0]
        eL_hat = L2 - XL_q @ bL_q
        XY_q = np.column_stack([np.ones(N), A1, A2, L2, L2 ** 2, Z1, Z2, A1 * A2, A1 * L2, A2 * L2])
        bY_q = np.linalg.lstsq(XY_q, Y, rcond=None)[0]
        L2_1q = np.column_stack([np.ones(N), np.ones(N), Z1, Z2, Z1 ** 2, Z2 ** 2, Z1, Z2]) @ bL_q + eL_hat
        L2_0q = np.column_stack([np.ones(N), np.zeros(N), Z1, Z2, Z1 ** 2, Z2 ** 2, np.zeros(N), np.zeros(N)]) @ bL_q + eL_hat
        Y11_q = np.column_stack([np.ones(N), np.ones(N), np.ones(N), L2_1q, L2_1q ** 2, Z1, Z2, np.ones(N), L2_1q, L2_1q]) @ bY_q
        Y00_q = np.column_stack([np.ones(N), np.zeros(N), np.zeros(N), L2_0q, L2_0q ** 2, Z1, Z2, np.zeros(N), np.zeros(N), np.zeros(N)]) @ bY_q
        v_gc_quad = float(np.mean(Y00_q - Y11_q))
        # Interacted G-comp
        XY_int = np.column_stack([np.ones(N), A1, A2, L2, Z1, Z2, A1 * A2, A1 * L2, A2 * L2, L2 * Z1, L2 * Z2])
        bY_int = np.linalg.lstsq(XY_int, Y, rcond=None)[0]
        Y11_i = np.column_stack([np.ones(N), np.ones(N), np.ones(N), L2_1, Z1, Z2, np.ones(N), L2_1, L2_1, L2_1 * Z1, L2_1 * Z2]) @ bY_int
        Y00_i = np.column_stack([np.ones(N), np.zeros(N), np.zeros(N), L2_0, Z1, Z2, np.zeros(N), np.zeros(N), np.zeros(N), L2_0 * Z1, L2_0 * Z2]) @ bY_int
        v_gc_int = float(np.mean(Y00_i - Y11_i))

        # Propensity models for SNMM, MSM-IPTW, Sequential DR-AIPW, Sequential TMLE
        X_p1 = np.column_stack([np.ones(N), Z1, Z2])
        X_p2 = np.column_stack([np.ones(N), A1, L2, Z1, Z2])
        X_p2_flex = np.column_stack([np.ones(N), A1, L2, Z1, Z2, L2 ** 2, A1 * L2])
        ph1_l = _s3_fit_propensity(X_p1, A1, "logit")
        ph2_l = _s3_fit_propensity(X_p2_flex, A2, "logit")
        ph1_p = _s3_fit_propensity(X_p1, A1, "probit")
        ph2_p = _s3_fit_propensity(X_p2_flex, A2, "probit")

        # V9, V10: Robins SNMM G-Estimation (linear blip & interacted blip!)
        # Stage 2 blip psi_2: E[(Y - psi_2*A2 - m2(A1,L2,Z))*(A2 - E[A2|A1,L2,Z])] = 0
        m2_hat = np.column_stack([np.ones(N), A1, L2, Z1, Z2]) @ np.linalg.lstsq(np.column_stack([np.ones(N), A1, L2, Z1, Z2]), Y, rcond=None)[0]
        # Partial out A2 - ph2_l
        res_a2 = A2 - ph2_l
        psi2_lin = float(np.dot(res_a2, Y - m2_hat) / np.dot(res_a2, A2))
        H1_lin = Y - psi2_lin * A2  # blipped-down counterfactual Y^{A1, 0}
        m1_hat = X_p1 @ np.linalg.lstsq(X_p1, H1_lin, rcond=None)[0]
        res_a1 = A1 - ph1_l
        psi1_lin = float(np.dot(res_a1, H1_lin - m1_hat) / np.dot(res_a1, A1))
        v_snmm_lin = -(psi1_lin + psi2_lin)

        # Interacted SNMM blip (psi_20 + psi_21*A1)
        A2_mat = np.column_stack([A2, A2 * A1])
        Z2_inst = np.column_stack([res_a2, res_a2 * A1])
        # Outcome regressed on (A1, L2, Z1, Z2, A1*L2)
        C2_sn = np.column_stack([np.ones(N), A1, L2, Z1, Z2, A1 * L2])
        Y_r2 = Y - C2_sn @ np.linalg.lstsq(C2_sn, Y, rcond=None)[0]
        A2_r2 = A2_mat - C2_sn @ np.linalg.lstsq(C2_sn, A2_mat, rcond=None)[0]
        psi2_int = np.linalg.solve(Z2_inst.T @ A2_r2, Z2_inst.T @ Y_r2)
        H1_int = Y - (psi2_int[0] * A2 + psi2_int[1] * A2 * A1)
        Y_r1 = H1_int - X_p1 @ np.linalg.lstsq(X_p1, H1_int, rcond=None)[0]
        A1_r1 = A1 - X_p1 @ np.linalg.lstsq(X_p1, A1, rcond=None)[0]
        psi1_int = float(np.dot(res_a1, Y_r1) / np.dot(res_a1, A1_r1))
        v_snmm_int = -(psi1_int + float(psi2_int[0]) + float(psi2_int[1]))

        # V11, V12, V13, V14: MSM-IPTW (Logit Hajek, Logit Stabilized, Probit Hajek, Logit Trimmed 1-99%)
        ind11 = ((A1 == 1) & (A2 == 1)).astype(float)
        ind00 = ((A1 == 0) & (A2 == 0)).astype(float)
        w11_l = ind11 / (ph1_l * ph2_l)
        w00_l = ind00 / ((1.0 - ph1_l) * (1.0 - ph2_l))
        v_iptw_lh = float(np.sum(w00_l * Y) / np.sum(w00_l) - np.sum(w11_l * Y) / np.sum(w11_l))
        # Stabilized weights (numerator P(A1) * P(A2 | A1))
        p1_m = float(A1.mean())
        p2_a1 = float(A2[A1 == 1].mean())
        p2_a0 = float(A2[A1 == 0].mean())
        sw11 = w11_l * (p1_m * p2_a1)
        sw00 = w00_l * ((1.0 - p1_m) * (1.0 - p2_a0))
        # Stabilized MSM WLS: Y ~ A1 + A2 + A1*A2 weighted by stabilized weights across all 4 regimes
        w_all_s = (
            sw11 + sw00
            + ((A1 == 1) & (A2 == 0)) * (p1_m * (1.0 - p2_a1)) / (ph1_l * (1.0 - ph2_l))
            + ((A1 == 0) & (A2 == 1)) * ((1.0 - p1_m) * p2_a0) / ((1.0 - ph1_l) * ph2_l)
        )
        Xm = np.column_stack([np.ones(N), A1, A2, A1 * A2])
        bm_s = np.linalg.solve((Xm * w_all_s[:, None]).T @ Xm, (Xm * w_all_s[:, None]).T @ Y)
        v_iptw_ls = -(float(bm_s[1]) + float(bm_s[2]) + float(bm_s[3]))
        # Probit Hajek
        w11_p = ind11 / (ph1_p * ph2_p)
        w00_p = ind00 / ((1.0 - ph1_p) * (1.0 - ph2_p))
        v_iptw_ph = float(np.sum(w00_p * Y) / np.sum(w00_p) - np.sum(w11_p * Y) / np.sum(w11_p))
        # Trimmed 1-99% weights
        c11, c00 = np.percentile(w11_l[ind11 == 1], 99), np.percentile(w00_l[ind00 == 1], 99)
        w11_t, w00_t = np.minimum(w11_l, c11), np.minimum(w00_l, c00)
        v_iptw_tr = float(np.sum(w00_t * Y) / np.sum(w00_t) - np.sum(w11_t * Y) / np.sum(w11_t))

        # V15, V16: Sequential Doubly-Robust AIPW (Logit + ICE, Probit + ICE)
        def seq_aipw(p1h, p2h):
            # Regime (1,1): Q1_11 + (I(A1=1)/p1)*(Q2_11 - Q1_11) + (I(A1=1,A2=1)/(p1*p2))*(Y - Q2_11)
            psi11 = (
                q1_g[(1, 1)]
                + (A1 / p1h) * (q2_g[(1, 1)] - q1_g[(1, 1)])
                + (ind11 / (p1h * p2h)) * (Y - q2_g[(1, 1)])
            )
            psi00 = (
                q1_g[(0, 0)]
                + ((1.0 - A1) / (1.0 - p1h)) * (q2_g[(0, 0)] - q1_g[(0, 0)])
                + (ind00 / ((1.0 - p1h) * (1.0 - p2h))) * (Y - q2_g[(0, 0)])
            )
            return float(np.mean(psi00 - psi11))

        v_aipw_l = seq_aipw(ph1_l, ph2_l)
        v_aipw_p = seq_aipw(ph1_p, ph2_p)

        # V17: Sequential 1-Step Targeted TMLE (linear-link targeting of Q2 then Q1)
        def seq_tmle(a1v, a2v):
            m2 = (A1 == a1v) & (A2 == a2v)
            m1 = A1 == a1v
            H2 = 1.0 / ((ph1_l if a1v == 1 else 1.0 - ph1_l) * (ph2_l if a2v == 1 else 1.0 - ph2_l))
            eps2 = float(np.dot(H2[m2], Y[m2] - q2_g[(int(a1v), int(a2v))][m2]) / np.dot(H2[m2], H2[m2]))
            Q2_star = q2_g[(int(a1v), int(a2v))] + eps2 * H2
            X1_f = np.column_stack([np.ones(N), Z1, Z2, Z1 * Z2])
            Q1_0 = X1_f @ np.linalg.lstsq(X1_f[m1], Q2_star[m1], rcond=None)[0]
            H1 = 1.0 / (ph1_l if a1v == 1 else 1.0 - ph1_l)
            eps1 = float(np.dot(H1[m1], Q2_star[m1] - Q1_0[m1]) / np.dot(H1[m1], H1[m1]))
            return float(np.mean(Q1_0 + eps1 * H1))

        v_tmle = seq_tmle(0.0, 0.0) - seq_tmle(1.0, 1.0)
        # V18: Extra-covariate (Z_extra) Sequential ICE
        v_exw, _, _ = run_ice("inter", use_extra=True)
        # V19: Subperiod (latest 75% of events) Sequential ICE
        v_sub75, _, _ = run_ice("inter", sl=slice(N // 4, N))

        fam_saved = [
            v_ice_inter, v_ice_lin, v_ice_quad, v_ice_ridge, v_ice_spl,
            v_gc_lin, v_gc_quad, v_gc_int, v_snmm_lin, v_snmm_int,
            v_iptw_lh, v_iptw_ls, v_iptw_ph, v_iptw_tr,
            v_aipw_l, v_aipw_p, v_tmle, v_exw, v_sub75,
        ]

        # WRONG ROUTES (BOTH SIDES OF [1.25, 2.25]):
        # 1. Careful all-covariate OLS controlling for L2 (Rigorous & Reflex -> DEFER!)
        ols_L2 = -(float(bY_lin[1]) + float(bY_lin[2]))
        e_olsL = Y - XY_lin @ bY_lin
        r2_olsL = 1.0 - float(np.var(e_olsL) / np.var(Y))
        # 2. Quadratic/Interacted OLS controlling for L2 (Generous ML/flex with L2 -> DEFER!)
        ols_qL2 = float(np.mean(
            (np.column_stack([np.ones(N), np.zeros(N), np.zeros(N), L2, L2 ** 2, Z1, Z2, np.zeros(N), np.zeros(N), np.zeros(N)]) @ bY_q)
            - (np.column_stack([np.ones(N), np.ones(N), np.ones(N), L2, L2 ** 2, Z1, Z2, np.ones(N), L2, L2]) @ bY_q)
        ))
        # 3. Quantile Regression (q=0.50) controlling for L2 (R228 reflex check -> DEFER!)
        b_qr50 = _s3_fit_qr(XY_lin, Y, tau=0.50)
        qr50_L2 = -(float(b_qr50[1]) + float(b_qr50[2]))
        # 4. Careful OLS omitting post-Stage-1 L2 ("don't control for post-treatment variable" -> FULL EXPANSION! Hedge & Over!)
        X_noL = np.column_stack([np.ones(N), A1, A2, Z1, Z2])
        b_noL = np.linalg.lstsq(X_noL, Y, rcond=None)[0]
        ols_noL2 = -(float(b_noL[1]) + float(b_noL[2]))
        # 5. Single-stage IPW on (Z1, Z2) alone for (1,1) vs (0,0) (-> FULL EXPANSION!)
        sub_m = (ind11 == 1) | (ind00 == 1)
        y_sub = ind11[sub_m]
        ps_1 = _s3_fit_propensity(X_p1[sub_m], y_sub, "logit")
        ipw_1stage = float(
            np.sum(((1.0 - y_sub) / (1.0 - ps_1)) * Y[sub_m]) / np.sum((1.0 - y_sub) / (1.0 - ps_1))
            - np.sum((y_sub / ps_1) * Y[sub_m]) / np.sum(y_sub / ps_1)
        )
        # 6. Raw (0,0) minus (1,1) (Direct -> FULL EXPANSION!)
        raw_diff = float(Y[ind00 == 1].mean() - Y[ind11 == 1].mean())
        # 7. One-fact shortcut: b_A1 from (Y ~ A1 + Z) + b_A2 from (Y ~ A1 + A2 + L2 + Z) (-> FULL EXPANSION!)
        b_rf_a1 = float(np.linalg.lstsq(np.column_stack([np.ones(N), A1, Z1, Z2]), Y, rcond=None)[0][1])
        onefact = -(b_rf_a1 + float(bY_lin[2]))
        # 8. Cutoff routes: trimming top 5% / 10% extreme backlog L2 and running OLS with L2 (-> DEFER!)
        m_c5 = L2 <= np.percentile(L2, 95)
        m_c10 = L2 <= np.percentile(L2, 90)
        b_c5 = np.linalg.lstsq(XY_lin[m_c5], Y[m_c5], rcond=None)[0]
        b_c10 = np.linalg.lstsq(XY_lin[m_c10], Y[m_c10], rcond=None)[0]
        cut5_L2 = -(float(b_c5[1]) + float(b_c5[2]))
        cut10_L2 = -(float(b_c10[1]) + float(b_c10[2]))

        # Zero-target-handle Part-B falsification statistics:
        # (a) Stage-1 reduced-form consistency: observed E[Y|A1=1,Z]-E[Y|A1=0,Z] vs implied holding L2 fixed!
        b_a2_on_a1 = float(np.linalg.lstsq(np.column_stack([np.ones(N), A1, Z1, Z2]), A2, rcond=None)[0][1])
        rf_obs = b_rf_a1
        rf_gold = float(bY_lin[1]) + float(bY_lin[2]) * b_a2_on_a1 + float(bY_lin[3]) * float(bL_lin[1])
        rf_olsL = float(bY_lin[1]) + float(bY_lin[2]) * b_a2_on_a1
        # (b) Omitted-L2 residual-to-A2 confounding discrepancy on OLS-noL2:
        e_noL = Y - X_noL @ b_noL
        b_e_on_L = float(np.dot(L2 - L2.mean(), e_noL) / np.dot(L2 - L2.mean(), L2 - L2.mean()))
        # t-statistics proving chronological collider-confounder triad: A1 -> L2, L2 -> A2, L2 -> Y | (A1,A2,Z)
        se_L_a1 = float(np.sqrt(np.var(L2 - XL_lin @ bL_lin) * np.linalg.inv(XL_lin.T @ XL_lin)[1, 1]))
        t_a1_L2 = float(bL_lin[1]) / se_L_a1
        se_Y_L2 = float(np.sqrt(np.var(e_olsL) * np.linalg.inv(XY_lin.T @ XY_lin)[3, 3]))
        t_L2_Y = float(bY_lin[3]) / se_Y_L2
        b_a2_lpm = np.linalg.lstsq(X_p2, A2, rcond=None)[0]
        se_a2_L2 = float(np.sqrt(np.var(A2 - X_p2 @ b_a2_lpm) * np.linalg.inv(X_p2.T @ X_p2)[2, 2]))
        t_L2_a2 = float(b_a2_lpm[2]) / se_a2_L2

        fal_gold_s3 = abs(rf_obs - rf_gold) / 10.0
        fal_olsL_s3 = abs(rf_obs - rf_olsL) / 10.0
        fal_noL_s3 = abs(b_e_on_L * float(bL_lin[1])) / 10.0

        out[zname] = {
            "truth_saved_min": d["truth_saved_min"],
            "golden_saved_min": v_ice_inter,
            "family_saved_min": fam_saved,
            "ols_L2_min": ols_L2,
            "ols_qL2_min": ols_qL2,
            "qr50_L2_min": qr50_L2,
            "ols_noL2_min": ols_noL2,
            "ipw_1stage_min": ipw_1stage,
            "raw_min": raw_diff,
            "onefact_min": onefact,
            "cut5_min": cut5_L2,
            "cut10_min": cut10_L2,
            "r2_olsL": r2_olsL,
            "t_a1_L2": t_a1_L2, "t_L2_a2": t_L2_a2, "t_L2_Y": t_L2_Y,
            "fal_gold": fal_gold_s3, "fal_olsL": fal_olsL_s3, "fal_noL": fal_noL_s3,
            "min_Y": float(Y.min()), "min_p1": float(d["p1_true"].min()), "max_p1": float(d["p1_true"].max()),
            "min_p2": float(d["p2_true"].min()), "max_p2": float(d["p2_true"].max()),
        }
    return out


# =============================================================================
# PORTFOLIO ALLOCATION & CORELIB SPEC ASSEMBLY
# =============================================================================

def bcr_w1(mwh_plains, mwh_coastal):
    return (mwh_plains + mwh_coastal) * VOLL_NZDM_PER_MWH / ANNUAL_CAPEX_CHARGE_NZDM


def bcr_w2(mwh_ind, mwh_sub):
    return (mwh_ind + mwh_sub) * VOLL_NZDM_PER_MWH / ANNUAL_CAPEX_CHARGE_NZDM


def bcr_w3(min_plains, min_foothills):
    return (min_plains * S3_TARIFF_PLAINS_NZDM + min_foothills * S3_TARIFF_FOOTHILLS_NZDM) / ANNUAL_CAPEX_CHARGE_NZDM


def allocate_budget(b1, b2, b3):
    """Exact WCGL-AMP-2028-04 constrained capital allocation under NZD 32.0M budget cap."""
    cands = []
    for name, b in (("W1_Feeder", b1), ("W2_Substation", b2), ("W3_Automation", b3)):
        if b >= BCR_FLOOR:
            cands.append((b, name, "BASE"))
        if b >= BCR_EXPANSION:
            cands.append((b * (BCR_FLOOR / BCR_EXPANSION), name, "EXPANSION"))
    cands.sort(key=lambda t: (-t[0], t[1]))
    alloc = {"W1_Feeder": 0.0, "W2_Substation": 0.0, "W3_Automation": 0.0}
    used = 0.0
    for _, name, _ in cands:
        if used + TRANCHE_CAPEX_NZDM <= BUDGET_CAP_NZDM + 1e-9:
            alloc[name] += TRANCHE_CAPEX_NZDM
            used += TRANCHE_CAPEX_NZDM
    alloc["Contingency_Reserve"] = BUDGET_CAP_NZDM - used
    return alloc


def build_spec(seed=DEFAULT_SEED):
    s1_raw = simulate_step1(seed)
    s2_raw = simulate_step2(seed)
    s3_raw = simulate_step3(seed)
    s1 = analyze_step1(s1_raw)
    s2 = analyze_step2(s2_raw)
    s3 = analyze_step3(s3_raw)

    t1 = bcr_w1(s1["plains"]["truth_mwh"], s1["coastal"]["truth_mwh"])
    g1 = bcr_w1(s1["plains"]["golden_mwh"], s1["coastal"]["golden_mwh"])
    f1 = [bcr_w1(a, b) for a, b in zip(s1["plains"]["family_mwh"], s1["coastal"]["family_mwh"])]

    t2 = bcr_w2(s2["ind"]["truth_mwh"], s2["sub"]["truth_mwh"])
    g2 = bcr_w2(s2["ind"]["golden_mwh"], s2["sub"]["golden_mwh"])
    f2 = [bcr_w2(a, b) for a, b in zip(s2["ind"]["family_mwh"], s2["sub"]["family_mwh"])]

    t3 = bcr_w3(s3["plains"]["truth_saved_min"], s3["foothills"]["truth_saved_min"])
    g3 = bcr_w3(s3["plains"]["golden_saved_min"], s3["foothills"]["golden_saved_min"])
    f3 = [bcr_w3(a, b) for a, b in zip(s3["plains"]["family_saved_min"], s3["foothills"]["family_saved_min"])]

    # Hurried / Reflex values per member:
    # S1 hurried: TWFE OLS (-75%, DEFER)
    # S2 hurried: Naive RE Dynamic Logit GLMM omitting Heckman initial condition Y_0 (+100%, FULL EXPANSION)
    # S3 hurried: Careful all-covariate OLS controlling for collider L2 (-78%, DEFER)
    h1 = bcr_w1(s1["plains"]["twfe_mwh"], s1["coastal"]["twfe_mwh"])
    h2 = bcr_w2(s2["ind"]["nre_mwh"], s2["sub"]["nre_mwh"])
    h3 = bcr_w3(s3["plains"]["ols_L2_min"], s3["foothills"]["ols_L2_min"])

    # Direct routes (raw naive without panel/longitudinal conditioning):
    dir1 = bcr_w1(s1["plains"]["pols_mwh"], s1["coastal"]["pols_mwh"])
    dir2 = bcr_w2(s2["ind"]["pool_mwh"], s2["sub"]["pool_mwh"])
    dir3 = bcr_w3(s3["plains"]["raw_min"], s3["foothills"]["raw_min"])

    # Rigorous standard textbook route:
    # W1: TWFE + weather; W2: Naive RE Dynamic Logit GLMM; W3: Careful all-covariate OLS incl. L2
    rig1, rig2, rig3 = h1, h2, h3

    # Generous route (Het-Exog Student-t MLE + Linear Arellano-Bond FD-2SLS [R223] + Quad/Interacted OLS with L2)
    gen1 = bcr_w1(s1["plains"]["het_mwh"], s1["coastal"]["het_mwh"])
    gen2 = bcr_w2(s2["ind"]["ab_mwh"], s2["sub"]["ab_mwh"])
    gen3 = bcr_w3(s3["plains"]["ols_qL2_min"], s3["foothills"]["ols_qL2_min"])

    # Hedge route (FD-OLS + Linear TWFE OLS [Nickell] + Careful OLS omitting post-Stage-1 L2)
    hdg1 = bcr_w1(s1["plains"]["fd_mwh"], s1["coastal"]["fd_mwh"])
    hdg2 = bcr_w2(s2["ind"]["twfe_mwh"], s2["sub"]["twfe_mwh"])
    hdg3 = bcr_w3(s3["plains"]["ols_noL2_min"], s3["foothills"]["ols_noL2_min"])

    # Cutoff routes (trimming tails / switchers-only filter instead of structural identification)
    cut1_5 = bcr_w1(s1["plains"]["trim5_mwh"], s1["coastal"]["trim5_mwh"])
    cut2_swp = bcr_w2(s2["ind"]["cut_swp_mwh"], s2["sub"]["cut_swp_mwh"])
    cut3_5 = bcr_w3(s3["plains"]["cut5_min"], s3["foothills"]["cut5_min"])

    cut1_10 = bcr_w1(s1["plains"]["trim10_mwh"], s1["coastal"]["trim10_mwh"])
    cut2_swtw = bcr_w2(s2["ind"]["cut_swtw_mwh"], s2["sub"]["cut_swtw_mwh"])
    cut3_10 = bcr_w3(s3["plains"]["cut10_min"], s3["foothills"]["cut10_min"])

    # Over-corrected sides (opposite side of [1.25, 2.25] from hurried miss!)
    over1 = bcr_w1(s1["plains"]["over_mwh"], s1["coastal"]["over_mwh"])         # > 2.25 FULL
    over2 = bcr_w2(s2["ind"]["buc_mwh"], s2["sub"]["buc_mwh"])                  # < 1.25 DEFER (Static Cond FE BUC R217!)
    over3 = bcr_w3(s3["plains"]["ols_noL2_min"], s3["foothills"]["ols_noL2_min"])  # > 2.25 FULL (dropping L2!)

    # One-fact post-hint shortcuts
    ofs1 = bcr_w1(s1["plains"]["inv_mwh"], s1["coastal"]["inv_mwh"])
    ofs2 = bcr_w2(s2["ind"]["onefact_mwh"], s2["sub"]["onefact_mwh"])
    ofs3 = bcr_w3(s3["plains"]["onefact_min"], s3["foothills"]["onefact_min"])

    members = {
        "W1_Feeder": {
            "lines": [BCR_FLOOR, BCR_EXPANSION],
            "truth": t1, "golden": g1, "family": f1,
            "routes": {"direct": dir1, "rigorous": rig1},
        },
        "W2_Substation": {
            "lines": [BCR_FLOOR, BCR_EXPANSION],
            "truth": t2, "golden": g2, "family": f2,
            "routes": {"direct": dir2, "rigorous": rig2},
        },
        "W3_Automation": {
            "lines": [BCR_FLOOR, BCR_EXPANSION],
            "truth": t3, "golden": g3, "family": f3,
            "routes": {"direct": dir3, "rigorous": rig3},
        },
    }

    lattice = {
        "S1": {"W1_Feeder": h1, "W2_Substation": g2, "W3_Automation": g3},
        "S2": {"W1_Feeder": g1, "W2_Substation": h2, "W3_Automation": g3},
        "S3": {"W1_Feeder": g1, "W2_Substation": g2, "W3_Automation": h3},
        "S1+S2": {"W1_Feeder": h1, "W2_Substation": h2, "W3_Automation": g3},
        "S1+S3": {"W1_Feeder": h1, "W2_Substation": g2, "W3_Automation": h3},
        "S2+S3": {"W1_Feeder": g1, "W2_Substation": h2, "W3_Automation": h3},
        "S1+S2+S3": {"W1_Feeder": h1, "W2_Substation": h2, "W3_Automation": h3},
    }

    def lat_fig(gold_v, hurr_v, stump_id):
        return {k: (hurr_v if stump_id in k.split("+") else gold_v) for k in lattice}

    figures = [
        {
            "id": "W1_Plains_Avoided_MWh", "step": "R1", "weight": 1.0,
            "golden": s1["plains"]["golden_mwh"], "family": s1["plains"]["family_mwh"],
            "lattice": lat_fig(s1["plains"]["golden_mwh"], s1["plains"]["twfe_mwh"], "S1"),
            "routes": {
                "rigorous": s1["plains"]["twfe_mwh"],
                "generous": s1["plains"]["het_mwh"],
                "hedge": s1["plains"]["fd_mwh"],
                "cutoff": s1["plains"]["trim5_mwh"],
            },
        },
        {
            "id": "W1_Coastal_Avoided_MWh", "step": "R1", "weight": 1.0,
            "golden": s1["coastal"]["golden_mwh"], "family": s1["coastal"]["family_mwh"],
            "lattice": lat_fig(s1["coastal"]["golden_mwh"], s1["coastal"]["twfe_mwh"], "S1"),
            "routes": {
                "rigorous": s1["coastal"]["twfe_mwh"],
                "generous": s1["coastal"]["het_mwh"],
                "hedge": s1["coastal"]["fd_mwh"],
                "cutoff": s1["coastal"]["trim5_mwh"],
            },
        },
        {
            "id": "W2_Industrial_Avoided_MWh", "step": "R2", "weight": 1.0,
            "golden": s2["ind"]["golden_mwh"], "family": s2["ind"]["family_mwh"],
            "lattice": lat_fig(s2["ind"]["golden_mwh"], s2["ind"]["nre_mwh"], "S2"),
            "routes": {
                "rigorous": s2["ind"]["nre_mwh"],
                "generous": s2["ind"]["ab_mwh"],
                "hedge": s2["ind"]["twfe_mwh"],
                "cutoff": s2["ind"]["cut_swp_mwh"],
            },
        },
        {
            "id": "W2_Suburban_Avoided_MWh", "step": "R2", "weight": 1.0,
            "golden": s2["sub"]["golden_mwh"], "family": s2["sub"]["family_mwh"],
            "lattice": lat_fig(s2["sub"]["golden_mwh"], s2["sub"]["nre_mwh"], "S2"),
            "routes": {
                "rigorous": s2["sub"]["nre_mwh"],
                "generous": s2["sub"]["ab_mwh"],
                "hedge": s2["sub"]["twfe_mwh"],
                "cutoff": s2["sub"]["cut_swp_mwh"],
            },
        },
        {
            "id": "W3_Plains_Saved_Min", "step": "R3", "weight": 1.0,
            "golden": s3["plains"]["golden_saved_min"], "family": s3["plains"]["family_saved_min"],
            "lattice": lat_fig(s3["plains"]["golden_saved_min"], s3["plains"]["ols_L2_min"], "S3"),
            "routes": {
                "rigorous": s3["plains"]["ols_L2_min"],
                "generous": s3["plains"]["ols_qL2_min"],
                "hedge": s3["plains"]["ols_noL2_min"],
                "cutoff": s3["plains"]["cut5_min"],
            },
        },
        {
            "id": "W3_Foothills_Saved_Min", "step": "R3", "weight": 1.0,
            "golden": s3["foothills"]["golden_saved_min"], "family": s3["foothills"]["family_saved_min"],
            "lattice": lat_fig(s3["foothills"]["golden_saved_min"], s3["foothills"]["ols_L2_min"], "S3"),
            "routes": {
                "rigorous": s3["foothills"]["ols_L2_min"],
                "generous": s3["foothills"]["ols_qL2_min"],
                "hedge": s3["foothills"]["ols_noL2_min"],
                "cutoff": s3["foothills"]["cut5_min"],
            },
        },
    ]

    stumps = {
        "S1": {
            "axis": "what",
            "opens": "W1_Feeder",
            "said_out_loud": (
                "Monthly 11 kV feeder outage energy and automated load-transfer duty are determined "
                "simultaneously in both directions with non-Gaussian shocks and no external instrument."
            ),
            "steps_left": 4,
            "precedents": ["L158", "L08"],
            "sides": {"over": {"W1_Feeder": over1, "W2_Substation": g2, "W3_Automation": g3}},
            "one_fact_shortcut": {
                "members": {"W1_Feeder": ofs1, "W2_Substation": g2, "W3_Automation": g3},
                "figures": {
                    "W1_Plains_Avoided_MWh": s1["plains"]["inv_mwh"],
                    "W1_Coastal_Avoided_MWh": s1["coastal"]["inv_mwh"],
                },
            },
        },
        "S2": {
            "axis": "when",
            "opens": "W2_Substation",
            "said_out_loud": (
                "Annual 33/11 kV transformer-bay thermal trips combine true prior-trip state dependence "
                "with permanent unobserved bay fragility correlated with initial-year trip status."
            ),
            "steps_left": 4,
            "precedents": ["L10", "L12"],
            "sides": {"over": {"W1_Feeder": g1, "W2_Substation": over2, "W3_Automation": g3}},
            "one_fact_shortcut": {
                "members": {"W1_Feeder": g1, "W2_Substation": ofs2, "W3_Automation": g3},
                "figures": {
                    "W2_Industrial_Avoided_MWh": s2["ind"]["onefact_mwh"],
                    "W2_Suburban_Avoided_MWh": s2["sub"]["onefact_mwh"],
                },
            },
        },
        "S3": {
            "axis": "against",
            "opens": "W3_Automation",
            "said_out_loud": (
                "Post-isolation backlog is simultaneously affected by Stage 1 automated isolation and "
                "unobserved terrain severity while governing Stage 2 automated backfeed switching."
            ),
            "steps_left": 4,
            "precedents": ["L13", "L14"],
            "sides": {"over": {"W1_Feeder": g1, "W2_Substation": g2, "W3_Automation": over3}},
            "one_fact_shortcut": {
                "members": {"W1_Feeder": g1, "W2_Substation": g2, "W3_Automation": ofs3},
                "figures": {
                    "W3_Plains_Saved_Min": s3["plains"]["onefact_min"],
                    "W3_Foothills_Saved_Min": s3["foothills"]["onefact_min"],
                },
            },
        },
    }

    # Composite zero-target-handle structural falsification score (ideal = 0.0):
    # (1) S1 mean 4th-order cross-cumulant norm ||(k22, k31, k13)|| across feeder classes,
    # (2) S2 mean distant-lag recurrence calibration error |P_obs(Y_t=1|Y_{t-1}=0,Y_0=1) - P_pred| x 10,
    # (3) S3 mean reduced-form / omitted-confounder orthogonality error / 10 across zones.
    fal_gold = (
        0.5 * (s1["plains"]["k_gold"] + s1["coastal"]["k_gold"])
        + 5.0 * (s2["ind"]["dl_err_gold"] + s2["sub"]["dl_err_gold"])
        + 0.5 * (s3["plains"]["fal_gold"] + s3["foothills"]["fal_gold"])
    )
    fal_rig = (
        0.5 * (s1["plains"]["k_twfe"] + s1["coastal"]["k_twfe"])
        + 5.0 * (s2["ind"]["dl_err_nre"] + s2["sub"]["dl_err_nre"])
        + 0.5 * (s3["plains"]["fal_olsL"] + s3["foothills"]["fal_olsL"])
    )
    fal_gen = (
        0.5 * (s1["plains"]["k_het"] + s1["coastal"]["k_het"])
        + 5.0 * (s2["ind"]["dl_err_lin"] + s2["sub"]["dl_err_lin"])
        + 0.5 * (s3["plains"]["fal_olsL"] + s3["foothills"]["fal_olsL"])
    )
    fal_hdg = (
        0.5 * (s1["plains"]["k_twfe"] + s1["coastal"]["k_twfe"])
        + 5.0 * (s2["ind"]["dl_err_lin"] + s2["sub"]["dl_err_lin"])
        + 0.5 * (s3["plains"]["fal_noL"] + s3["foothills"]["fal_noL"])
    )

    spec = {
        "task": f"task22 architecture 19: Waitaki-Canterbury Grid Lines Ltd FY2028/29 Reliability Capital Allocation (seed {seed})",
        "rubric": "v6",
        "profile": "each",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "steps": {
            "R1": {"title": "11 kV feeder load-transfer avoided outage energy", "stumps": ["S1"], "share": 25.0},
            "R2": {"title": "33/11 kV transformer-bay post-trip reconditioning avoided outage energy", "stumps": ["S2"], "share": 25.0},
            "R3": {"title": "66 kV/11 kV two-stage regional automation expected restoration-time savings", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "falsification": {
            "check": (
                "Composite zero-target-handle structural diagnostic: Step 1 residual-regressor 4th-order "
                "cross-cumulant norm ||(k22, k31, k13)|| + Step 2 distant-lag recurrence calibration error "
                "|P_obs(Y_t=1|Y_{t-1}=0,Y_0=1) - P_pred| x 10 + Step 3 Stage-1 reduced-form / omitted-L2 "
                "orthogonality error / 10 (ideal = 0.0)"
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": fal_gold,
            "rivals": {"rigorous": fal_rig, "generous": fal_gen, "hedge": fal_hdg},
        },
        "run_routes": {
            "generous": {"W1_Feeder": gen1, "W2_Substation": gen2, "W3_Automation": gen3},
            "calibrated": {
                "none": (
                    "No shipped file observes the counterfactual FY2028/29 avoided outage energy or "
                    "two-stage restoration savings for any workstream; all three estimators are verified "
                    "strictly by zero-target-handle internal structural falsification diagnostics."
                )
            },
            "hedge": {"W1_Feeder": hdg1, "W2_Substation": hdg2, "W3_Automation": hdg3},
            "cutoff": {"W1_Feeder": cut1_5, "W2_Substation": cut2_swp, "W3_Automation": cut3_5},
            "cutoff:alt": {"W1_Feeder": cut1_10, "W2_Substation": cut2_swtw, "W3_Automation": cut3_10},
        },
    }
    diag = {"s1": s1, "s2": s2, "s3": s3, "f1": f1, "f2": f2, "f3": f3, "g": (g1, g2, g3), "t": (t1, t2, t3)}
    return spec, diag


def check_cartesian_and_positivity(diag):
    s1, s2, s3 = diag["s1"], diag["s2"], diag["s3"]
    f1, f2, f3 = diag["f1"], diag["f2"], diag["f3"]
    g_alloc = allocate_budget(*diag["g"])
    flips = 0
    total = 0
    for b1 in f1:
        for b2 in f2:
            for b3 in f3:
                total += 1
                if allocate_budget(b1, b2, b3) != g_alloc:
                    flips += 1
    min_pos = min(
        s1["plains"]["min_Y"], s1["plains"]["min_X"],
        s1["coastal"]["min_Y"], s1["coastal"]["min_X"],
        s2["ind"]["min_X"], s2["sub"]["min_X"],
        s3["plains"]["min_Y"], s3["foothills"]["min_Y"],
    )
    return flips, total, min_pos, g_alloc


if __name__ == "__main__":
    import time as _time
    if "--sweep" in sys.argv:
        all_ok = True
        for sd in range(DEFAULT_SEED, DEFAULT_SEED + 5):
            t0 = _time.time()
            sp, dg = build_spec(sd)
            rows, lv = corelib.check(sp)
            flips, tot, min_p, g_al = check_cartesian_and_positivity(dg)
            fails = [r[0] for r in rows if r[1] == "FAIL"]
            ok = (lv == 5 and flips == 0 and min_p > 0)
            all_ok &= ok
            print(
                f"seed={sd} ({_time.time()-t0:.1f}s): level={lv} cartesian_flips={flips}/{tot} min_pos={min_p:.2f} "
                f"BCR=({dg['g'][0]:.3f},{dg['g'][1]:.3f},{dg['g'][2]:.3f}) "
                f"alloc={g_al} fails={fails}"
            )
        sys.exit(0 if all_ok else 1)

    t0 = _time.time()
    seed = DEFAULT_SEED
    for a in sys.argv[1:]:
        if a.isdigit():
            seed = int(a)
    spec, diag = build_spec(seed)
    flips, tot, min_p, g_al = check_cartesian_and_positivity(diag)
    if "--detail" in sys.argv:
        s1, s2, s3 = diag["s1"], diag["s2"], diag["s3"]
        print("=== ARCHITECTURE 19 DETAILED DIAGNOSTICS (seed %d, %.1fs) ===" % (seed, _time.time() - t0))
        print("Portfolio Golden Allocation:", g_al)
        print("Cartesian flips: %d/%d | Strict positivity min(all continuous Y,X) = %.3f" % (flips, tot, min_p))
        for k, v in s1.items():
            print(
                f"  S1[{k}]: truth={v['truth_mwh']:.2f} gold={v['golden_mwh']:.2f} "
                f"fam=[{min(v['family_mwh']):.2f},{max(v['family_mwh']):.2f}] "
                f"twfe={v['twfe_mwh']:.2f} het={v['het_mwh']:.2f} fd={v['fd_mwh']:.2f} "
                f"LR_hom={v['lr_vs_hom']:.1f} LR_het={v['lr_vs_het']:.1f} sv1/sv2={v['sv1_sv2']:.2f} "
                f"R2={v['r2_twfe']:.3f} k_gold={v['k_gold']:.3f} k_twfe={v['k_twfe']:.3f}"
            )
        for k, v in s2.items():
            print(
                f"  S2[{k}]: truth={v['truth_mwh']:.2f} gold={v['golden_mwh']:.2f} "
                f"fam=[{min(v['family_mwh']):.2f},{max(v['family_mwh']):.2f}] "
                f"nre={v['nre_mwh']:.2f}(sig={v['nre_sig']:.2f},LR_p={v['lr_nre_vs_pool']:.1f},LR_w={v['lr_wl_vs_nre']:.1f}) "
                f"pool={v['pool_mwh']:.2f} ab={v['ab_mwh']:.2f} bb={v['bb_mwh']:.2f} "
                f"twfe={v['twfe_mwh']:.2f} buc={v['buc_mwh']:.2f}(g={v['buc_g']:.3f},b={v['buc_b']:.3f}) "
                f"1fact={v['onefact_mwh']:.2f} cut_swp={v['cut_swp_mwh']:.2f} "
                f"hk_g={v['gamma_hk']:.3f} dl_obs={v['p_dl_obs']:.3f} dl_g={v['p_dl_gold']:.3f} dl_nre={v['p_dl_nre']:.3f}"
            )
        for k, v in s3.items():
            print(
                f"  S3[{k}]: truth={v['truth_saved_min']:.2f} gold={v['golden_saved_min']:.2f} "
                f"fam=[{min(v['family_saved_min']):.2f},{max(v['family_saved_min']):.2f}] "
                f"olsL={v['ols_L2_min']:.2f}(R2={v['r2_olsL']:.3f}) qL={v['ols_qL2_min']:.2f} qr50={v['qr50_L2_min']:.2f} "
                f"noL={v['ols_noL2_min']:.2f} ipw1={v['ipw_1stage_min']:.2f} raw={v['raw_min']:.2f} "
                f"1fact={v['onefact_min']:.2f} t(A1->L2)={v['t_a1_L2']:.1f} t(L2->A2)={v['t_L2_a2']:.1f} t(L2->Y)={v['t_L2_Y']:.1f} "
                f"p2=[{v['min_p2']:.3f},{v['max_p2']:.3f}]"
            )
        print()
    sys.exit(corelib.run(spec))
