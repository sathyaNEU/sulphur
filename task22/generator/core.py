#!/usr/bin/env python3
"""task22/generator/core.py -- Architecture 18 analytical stump core.

World: Waitaki-Canterbury Grid Lines Ltd (WCGL), South Island, New Zealand (NZD),
regulated Electricity Distribution Business (EDB) under NZ Commerce Commission DPP4
quality-path governance (as-of 2026-06-30; planning year FY2028/29: 1 April 2028 to
31 March 2029).

Decision (constrained_allocation_or_schedule / allocation_under_budget):
Allocate WCGL's binding FY2028/29 NZD 32.0M Reliability Capital Budget (up to 4 tranches
of NZD 8.0M each; annualized DPP4 capital charge NZD 1.20M/yr per Base Tranche) across
three completely independent network modernization workstreams:
  - W1_Feeder     (Step 1, 25 pts): 11 kV feeder load-transfer hardening
  - W2_Substation (Step 2, 25 pts): 33/11 kV zone-substation thermal capacity upgrade
  - W3_Automation (Step 3, 25 pts): 66 kV subtransmission & regional fault-isolation rollout

Statutory tranche rule (WCGL-AMP-2028-04):
  - BCR_k < 1.25        -> DEFER (0 tranches, NZD 0.0M)
  - 1.25 <= BCR_k < 2.25 -> BASE TRANCHE (1 tranche, NZD 8.0M)
  - BCR_k >= 2.25       -> FULL EXPANSION (2 tranches, NZD 16.0M; secondary tranche
                           has 55.6% marginal productivity, clearing 1.25 iff BCR >= 2.25)
  - Portfolio Cap: max 4 tranches (NZD 32.0M) funded in descending marginal BCR order;
    unallocated budget retained in Contingency Reserve.

Three orthogonal, virgin, blind-read-clean Level-5 analytical identification failures:
  - S1 (Step 1, axis=what, simultaneous_non_gaussian_cumulant_identification):
    Bidirectional contemporaneous feedback between 11 kV feeder load-transfer duty X and
    unplanned outages Y with symmetric leptokurtic innovations (zero external IV, zero
    lag feedback, zero heteroskedasticity, flat SVD(tw(X)), near-linear E[Y|X]).
    TWFE, FD-OLS, Cubic/GAM, and Heteroskedastic Exog MLE bias -70% (DEFER);
    Simultaneous Non-Gaussian PML / 4th-Order Cumulant GMM uniquely recovers beta.
  - S2 (Step 2, axis=unit, dynamic_heterogeneous_panel_ardl_inconsistency):
    Pesaran-Smith (1995) heterogeneous thermal persistence rho_i paired with zero-frequency
    load-persistence spectrum phi_{X,i} while keeping marginal Var(X_i) equal across all
    substations (zero static variance-weighting tell). Pooled Dynamic TWFE, Pooled ARDL(2,2),
    Pooled ARDL(4,4), and Pooled DL-OLS (L=6..24) bias +35% to +48% (FULL EXPANSION), while
    Static TWFE, Static IWFE, and Pooled AB-GMM bias -30% to -45% (DEFER).
    Dynamic Mean Group ARDL / Half-Panel Jackknife MG / Per-unit IV-ARDL uniquely recover
    E[beta_i / (1 - rho_i)].
  - S3 (Step 3, axis=against, unconditional_vs_conditional_quantile_shift):
    Firpo-Fortin-Lemieux (2009) / Chernozhukov-Fernandez-Val-Melly (2013) / Machado-Mata
    (2005) failure of Law of Iterated Expectations for quantiles in a location-scale
    restoration-duration distribution where automation X compresses conditional variance
    sigma(X) amid dominant geographic/storm dispersion Z correlated with X.
    Koenker-Bassett Conditional Quantile Regression (q=0.90) and Quadratic CQR bias +85% to
    +110% (FULL EXPANSION), OLS Mean + homoskedastic shift biases -52% (DEFER), and
    Univariate QuantReg flips sign (DEFER). Unconditional quantile / counterfactual
    distribution integration uniquely recovers Delta Q_{0.90}.
"""
import os
import sys
import numpy as np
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

DEFAULT_SEED = 22181

# Statutory governance constants (pinned in wcgl_amp_fy2029_capital_standard.pdf & parameters XLSX)
BUDGET_CAP_NZDM = 32.0
TRANCHE_CAPEX_NZDM = 8.0
ANNUAL_CAPEX_CHARGE_NZDM = 1.20     # 15.0% DPP4 annual capital recovery charge on NZD 8.0M Base Tranche
BCR_FLOOR = 1.25                     # Base Tranche hurdle
BCR_EXPANSION = 2.25                 # Full Expansion hurdle (secondary tranche productivity 1.25/2.25 = 0.5556)
VOLL_NZDM_PER_MWH = 0.024            # NZD 24,000 / MWh (NZ statutory Value of Lost Load)
P90_TARIFF_PLAINS_NZDM = 0.088       # NZD 88,000/yr per unconditional P90-minute reduced (Canterbury Plains)
P90_TARIFF_FOOTHILLS_NZDM = 0.080    # NZD 80,000/yr per unconditional P90-minute reduced (Foothills & Coastal)

# Planned FY2028/29 uniform class workstream levers (filed in wcgl_fy2029_workstream_parameters.xlsx)
S1_N_CLASS = 120
S1_T = 60
S1_DX_PLAINS = 0.19                  # MW sustained transfer-duty relief per Plains feeder
S1_DX_COASTAL = 0.18                 # MW sustained transfer-duty relief per Coastal feeder

S2_N_CLASS = 120
S2_T = 96
S2_DX_IND = 0.090                    # MW permanent thermal base-load relief per Industrial substation
S2_DX_SUB = 0.099                    # MW permanent thermal base-load relief per Suburban substation

S3_N_ZONE = 14000
S3_N_CIRCUITS_ZONE = 80              # 80 circuits per zone (160 total in subtransmission_circuit_register.xml)
S3_DX_PLAINS = 0.55                  # Uniform automated fault-isolation coverage increase (Plains)
S3_DX_FOOTHILLS = 0.55               # Uniform automated fault-isolation coverage increase (Foothills & Coastal)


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
# STEP 1: NON-GAUSSIAN SIMULTANEOUS-EQUATION STRUCTURAL IDENTIFICATION
# =============================================================================

def simulate_step1(seed):
    rng = np.random.default_rng(seed + 101)
    N, T = S1_N_CLASS, S1_T
    # Calibrated so TWFE OLS slope is STRICTLY POSITIVE and highly significant (t > 12, R^2 ~ 0.72)
    # with ~-68% downward simultaneity bias (no sign-reversal alarm bell!).
    # Note: Cov(Y,X)/Var(X) = (beta*sig_eta^2 + delta*sig_eps^2)/(sig_eta^2 + delta^2*sig_eps^2).
    # With beta=0.180, delta=-2.10, sig_eta=0.95, sig_eps=0.25 -> num = 0.162 - 0.131 = +0.031,
    # den = 0.903 + 0.276 = 1.179 -> TWFE ~ +0.026? Dial delta=-1.85, sig_eta=1.00, sig_eps=0.26:
    # num = 0.180*1.0 - 1.85*0.0676 = +0.055, den = 1.0 + 3.42*0.0676 = 1.231 -> TWFE ~ +0.045 (-75% bias, strictly positive!)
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
    """Generalized Gaussian Simultaneous PML: f(u) propto exp(-|u/s|^p)."""
    n = len(yr)
    s_y, s_x = float(np.std(yr)), float(np.std(xr))
    y_s, x_s = yr / s_y, xr / s_x
    from scipy.special import gammaln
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
    """Hyperbolic-secant (logistic-like) Simultaneous PML: f(u) = 1/(2s) * sech(pi u / (2s))."""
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
    """Exact 4th-order cross-cumulant GMM solving k11=0, k31=0, k13=0, k22=0."""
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
    # CUE-GMM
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
    """Exact 2D FastICA (whitening + orthogonal negentropy maximization via logcosh or kurtosis/cube)."""
    M = np.vstack([yr, xr])
    C = (M @ M.T) / M.shape[1]
    evals, evecs = np.linalg.eigh(C)
    W_white = (evecs / np.sqrt(np.maximum(evals, 1e-12))) @ evecs.T
    Z = W_white @ M  # 2 x n whitened

    def neg_obj(theta):
        ct, st = np.cos(theta), np.sin(theta)
        u1 = ct * Z[0] + st * Z[1]
        u2 = -st * Z[0] + ct * Z[1]
        if contrast == "logcosh":
            # log(cosh(u)) = |u| + log1p(exp(-2|u|)) - log(2)
            g1 = np.abs(u1) + np.log1p(np.exp(-2.0 * np.abs(u1))) - np.log(2.0)
            g2 = np.abs(u2) + np.log1p(np.exp(-2.0 * np.abs(u2))) - np.log(2.0)
            # Maximize sum( (E[G(u)] - E[G(N(0,1))])^2 )
            c0 = 0.3745672075
            return -((float(np.mean(g1)) - c0) ** 2 + (float(np.mean(g2)) - c0) ** 2)
        else:  # kurtosis contrast (cube / JADE-equivalent in 2D)
            k1 = float(np.mean(u1 ** 4)) - 3.0
            k2 = float(np.mean(u2 ** 4)) - 3.0
            return -(k1 ** 2 + k2 ** 2)

    grid = np.linspace(0.0, 0.5 * np.pi, 90, endpoint=False)
    best_th = float(grid[int(np.argmin([neg_obj(th) for th in grid]))])
    res = optimize.minimize_scalar(neg_obj, bounds=(best_th - 0.05, best_th + 0.05), method="bounded")
    th = float(res.x)
    R = np.array([[np.cos(th), np.sin(th)], [-np.sin(th), np.cos(th)]])
    U = R @ W_white  # rows are [a_y, a_x] proportional to [1, -beta] and [-delta, 1]
    # Structural Y-equation has a_y * Y + a_x * X = eps => beta = -a_x / a_y > 0!
    # Structural X-equation has delta = -a_y / a_x < 0 => -a_x / a_y = 1/delta < 0!
    slopes = [-U[0, 1] / U[0, 0], -U[1, 1] / U[1, 0]]
    pos = [s for s in slopes if s > 0]
    return float(pos[0]) if pos else float(max(slopes))


def _s1_fit_exog_het_t(yr, xr):
    """Wrong route: heteroskedastic exogenous Student-t MLE (imposing delta=0, Var(e|X) = exp(s0 + c*log(1+x^2)))."""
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
    # Global demeaned panel for variant #10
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

        # Golden: Student-t Simultaneous PML
        b_gold, d_gold, ll_sim = _s1_fit_sim_t(yr, xr)

        # Wrong routes
        b_twfe = float(np.dot(xr, yr) / np.dot(xr, xr))
        e_twfe = yr - b_twfe * xr
        r2_twfe = 1.0 - float(np.var(Yt - b_twfe * Xt - (np.dot(Wt, Yt - b_twfe * Xt) / np.dot(Wt, Wt)) * Wt) / np.var(Yt))
        # Direct Pooled OLS (no FE)
        A_pols = np.column_stack([np.ones(len(Y.ravel())), X.ravel(), W.ravel()])
        b_pols = float(np.linalg.lstsq(A_pols, Y.ravel(), rcond=None)[0][1])
        # FD-OLS
        dY = (Y[:, 1:] - Y[:, :-1]) - (Y[:, 1:] - Y[:, :-1]).mean(axis=0, keepdims=True)
        dX = (X[:, 1:] - X[:, :-1]) - (X[:, 1:] - X[:, :-1]).mean(axis=0, keepdims=True)
        dW = (W[:, 1:] - W[:, :-1]) - (W[:, 1:] - W[:, :-1]).mean(axis=0, keepdims=True)
        b_fd = float(np.linalg.lstsq(np.column_stack([dX.ravel(), dW.ravel()]), dY.ravel(), rcond=None)[0][0])
        # Cubic TWFE
        b_cub = float(np.linalg.lstsq(np.column_stack([xr, xr ** 2, xr ** 3]), yr, rcond=None)[0][0])
        # Heteroskedastic Exog Student-t MLE
        b_het, ll_hom, ll_het = _s1_fit_exog_het_t(yr, xr)
        # Trimmed TWFE (cutoff 5% and 10%)
        m5 = (np.abs(xr) <= np.percentile(np.abs(xr), 95)) & (np.abs(yr) <= np.percentile(np.abs(yr), 95))
        m10 = (np.abs(xr) <= np.percentile(np.abs(xr), 90)) & (np.abs(yr) <= np.percentile(np.abs(yr), 90))
        b_trim5 = float(np.dot(xr[m5], yr[m5]) / np.dot(xr[m5], xr[m5]))
        b_trim10 = float(np.dot(xr[m10], yr[m10]) / np.dot(xr[m10], xr[m10]))

        # Standardized 4th-order cross-cumulant falsification statistic: |k22(u1, u2)| + |k31(u1, u2)|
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

        # SVD(tw(X)) ratio
        sv_x = np.linalg.svd(_tw(X), compute_uv=False)

        # 16 defensible consistent Step 1 variants (including exact FastICA logcosh and kurtosis/cube!)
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
        # Global-month-FE Student-t Sim-PML
        yr_g = yr_all[:n_p] if idx_c == 0 else yr_all[n_p:]
        xr_g = xr_all[:n_p] if idx_c == 0 else xr_all[n_p:]
        b_glob, _, _ = _s1_fit_sim_t(yr_g, xr_g)
        # Huber-weighted Student-t Sim-PML
        u_init = yr - b_gold * xr
        w_hub = np.minimum(1.0, (2.5 * np.std(u_init)) / np.maximum(np.abs(u_init), 1e-8))
        b_hub, _, _ = _s1_fit_sim_t(yr, xr, weights=w_hub)
        # Extra weather control
        yr_e, xr_e, _, _, _ = _resid_w(Y, X, W, extra_W=We)
        b_exw, _, _ = _s1_fit_sim_t(yr_e, xr_e)
        # Subperiod 48m (FY22-FY26) and 42m
        yr_48, xr_48, _, _, _ = _resid_w(Y[:, 12:], X[:, 12:], W[:, 12:])
        b_48, _, _ = _s1_fit_sim_t(yr_48, xr_48)
        yr_42, xr_42, _, _, _ = _resid_w(Y[:, 18:], X[:, 18:], W[:, 18:])
        b_42, _, _ = _s1_fit_sim_t(yr_42, xr_42)

        fam_betas = [
            b_gold, b_lap, b_gg115, b_gg130, b_sech, b_skewt,
            b_gmm2, b_cue, b_gmmeq, b_fica_lc, b_fica_k,
            b_glob, b_hub, b_exw, b_48, b_42,
        ]
        # One-fact shortcut once told "there is simultaneous reverse feedback":
        # naive 1-step inverse-regression slope 1 / beta_{X on Y} (assumes sigma_eps=0 / pure reverse!)
        b_inv = float(np.dot(yr, yr) / np.dot(xr, yr))  # huge overshoot (~3x-4x too high!)
        # Over-corrected side: pushing simultaneous feedback past fitted delta to 1.50x (or inverse regression blend)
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
# STEP 2: PESARAN-SMITH (1995) DYNAMIC HETEROGENEOUS PANEL ARDL INCONSISTENCY
# =============================================================================

def simulate_step2(seed):
    rng = np.random.default_rng(seed + 202)
    N, T = S2_N_CLASS, S2_T
    burn = 90
    Ttot = T + burn
    classes = {
        "ind": {
            "rho_lo": 0.08, "rho_span": 0.82, "phi_hi": 0.94, "phi_lo": 0.03,
            "b0": 0.016, "b1": 0.100, "gw": 0.24, "sig_e": 0.080,
            "a_mu": 2.4, "x_mu": 32.0, "sig_x": 2.5, "dx": S2_DX_IND,
        },
        "sub": {
            "rho_lo": 0.08, "rho_span": 0.81, "phi_hi": 0.93, "phi_lo": 0.04,
            "b0": 0.015, "b1": 0.092, "gw": 0.22, "sig_e": 0.078,
            "a_mu": 2.1, "x_mu": 26.0, "sig_x": 2.4, "dx": S2_DX_SUB,
        },
    }
    data = {}
    for cname, p in classes.items():
        # Smooth latent thermal inertia u_i: aged high-thermal-memory substations carry choppy load (low phi_x_i),
        # while modern forced-cooled baseload substations carry smooth steady load (high phi_x_i).
        u = rng.beta(0.62, 0.62, size=N)
        rho_i = p["rho_lo"] + p["rho_span"] * u
        phi_x_i = p["phi_hi"] - (p["phi_hi"] - p["phi_lo"]) * u
        beta_i = p["b0"] + p["b1"] * u + rng.normal(0.0, 0.0025, size=N)
        lr_i = beta_i / (1.0 - rho_i)

        # Stationary AR(1) load X_it with EQUALIZED marginal variance across all substations (zero static variance-weighting!)
        sig_v_i = p["sig_x"] * np.sqrt(1.0 - phi_x_i ** 2)
        X_idio = np.zeros((N, Ttot))
        X_idio[:, 0] = rng.normal(0.0, p["sig_x"], size=N)
        for t in range(1, Ttot):
            X_idio[:, t] = phi_x_i * X_idio[:, t - 1] + sig_v_i * rng.normal(size=N)
        X_obs_raw = X_idio[:, burn:]
        unit_sd = X_obs_raw.std(axis=1, keepdims=True)
        target_sd = p["sig_x"] * np.exp(rng.normal(0.0, 0.03, size=(N, 1)))
        X_idio_eq = X_idio * (target_sd / unit_sd)

        mu_x = rng.normal(p["x_mu"], 3.2, size=(N, 1))
        nu_x = rng.normal(0.0, 0.25, size=(1, Ttot))
        X = mu_x + nu_x + X_idio_eq
        W = rng.normal(0.0, 1.0, size=(N, Ttot))
        W_extra = rng.normal(0.0, 1.0, size=(N, Ttot))

        alpha_i = rng.normal(p["a_mu"], 0.35, size=N)
        lam_t = rng.normal(0.0, 0.025, size=Ttot)
        Y = np.zeros((N, Ttot))
        # Y responds directly to full observed X[:, t] so BOTH raw un-demeaned Pesaran-Smith MG ARDL
        # AND Pesaran CCE-MG AND cross-sectionally demeaned MG are exact and unbiased!
        Y[:, 0] = (alpha_i + beta_i * X[:, 0]) / (1.0 - rho_i)
        for t in range(1, Ttot):
            Y[:, t] = (
                alpha_i + lam_t[t] + rho_i * Y[:, t - 1] + beta_i * X[:, t]
                + p["gw"] * W[:, t] + 0.006 * W_extra[:, t]
                + rng.normal(0.0, p["sig_e"], size=N)
            )

        Yo, Xo, Wo, Weo = Y[:, burn:], X[:, burn:], W[:, burn:], W_extra[:, burn:]
        data[cname] = {
            "Y": Yo, "X": Xo, "W": Wo, "W_extra": Weo,
            "rho_i": rho_i, "beta_i": beta_i, "phi_x_i": phi_x_i,
            "lr_true": float(np.mean(lr_i)), "dx": p["dx"],
            "truth_mwh": N * 12.0 * float(np.mean(lr_i)) * p["dx"],
        }
    return data


def _s2_mg_ardl(Yd, Xd, Wd, p_y=1, p_x=0, extra_W=None, trend=False, trim=0.0, iv_lags=0, hpj=False, lag_w=False, cce=False):
    N, T = Yd.shape
    start = max(p_y, p_x, iv_lags, 1 if lag_w else 0, 1 if cce else 0)
    lrs, rhos, betas = [], [], []
    rss_total = 0.0
    ybar = Yd.mean(axis=0)
    xbar = Xd.mean(axis=0)
    wbar = Wd.mean(axis=0)

    def fit_one(ys, xs, ws, wes=None, yb=None, xb=None, wb=None):
        Ts = len(ys)
        y_dep = ys[start:]
        cols = [np.ones(Ts - start)]
        for k in range(1, p_y + 1):
            cols.append(ys[start - k : Ts - k])
        for k in range(0, p_x + 1):
            cols.append(xs[start - k : Ts - k])
        cols.append(ws[start:])
        if lag_w:
            cols.append(ws[start - 1 : Ts - 1])
        if wes is not None:
            cols.append(wes[start:])
        if trend:
            cols.append(np.linspace(-1.0, 1.0, Ts - start))
        if cce and yb is not None:
            cols.append(yb[start:])
            cols.append(yb[start - 1 : Ts - 1])
            cols.append(xb[start:])
            cols.append(wb[start:])
        A = np.column_stack(cols)
        if iv_lags > 0:
            zcols = [np.ones(Ts - start)]
            for k in range(1, iv_lags + 1):
                zcols.append(xs[start - k : Ts - k])
            for k in range(0, p_x + 1):
                zcols.append(xs[start - k : Ts - k])
            zcols.append(ws[start:])
            Z = np.column_stack(zcols)
            PzA = Z @ np.linalg.lstsq(Z, A, rcond=None)[0]
            co = np.linalg.lstsq(PzA, y_dep, rcond=None)[0]
        else:
            co = np.linalg.lstsq(A, y_dep, rcond=None)[0]
        res = y_dep - A @ co
        rho_sum = float(np.sum(co[1 : 1 + p_y]))
        beta_sum = float(np.sum(co[1 + p_y : 1 + p_y + p_x + 1]))
        return rho_sum, beta_sum, float(np.sum(res ** 2))

    for i in range(N):
        wes = extra_W[i] if extra_W is not None else None
        r, b, rss = fit_one(Yd[i], Xd[i], Wd[i], wes, ybar, xbar, wbar)
        rss_total += rss
        if hpj:
            mid = T // 2
            r1, b1, _ = fit_one(Yd[i, :mid], Xd[i, :mid], Wd[i, :mid], wes[:mid] if wes is not None else None, ybar[:mid], xbar[:mid], wbar[:mid])
            r2, b2, _ = fit_one(Yd[i, mid:], Xd[i, mid:], Wd[i, mid:], wes[mid:] if wes is not None else None, ybar[mid:], xbar[mid:], wbar[mid:])
            r = float(np.clip(2.0 * r - 0.5 * (r1 + r2), -0.95, 0.96))
            b = float(2.0 * b - 0.5 * (b1 + b2))
        if -0.95 < r < 0.975:
            lrs.append(b / (1.0 - r))
            rhos.append(r)
            betas.append(b)
    arr = np.sort(np.array(lrs))
    if trim > 0.0:
        k_t = max(1, int(round(trim * len(arr))))
        arr = arr[k_t:-k_t]
    return float(np.mean(arr)), float(np.mean(rhos)), float(np.mean(betas)), rss_total


def analyze_step2(s2_data):
    out = {}
    Y_all = np.vstack([s2_data["ind"]["Y"], s2_data["sub"]["Y"]])
    X_all = np.vstack([s2_data["ind"]["X"], s2_data["sub"]["X"]])
    W_all = np.vstack([s2_data["ind"]["W"], s2_data["sub"]["W"]])
    Yd_all = Y_all - Y_all.mean(axis=0, keepdims=True)
    Xd_all = X_all - X_all.mean(axis=0, keepdims=True)
    Wd_all = W_all - W_all.mean(axis=0, keepdims=True)

    for idx_c, cname in enumerate(("ind", "sub")):
        d = s2_data[cname]
        Y, X, W, We = d["Y"], d["X"], d["W"], d["W_extra"]
        N, T = Y.shape
        scale_mwh = N * 12.0 * d["dx"]
        Yd = Y - Y.mean(axis=0, keepdims=True)
        Xd = X - X.mean(axis=0, keepdims=True)
        Wd = W - W.mean(axis=0, keepdims=True)
        Wed = We - We.mean(axis=0, keepdims=True)

        # Golden: Cross-sectionally demeaned Pesaran-Smith Mean Group ARDL(1,0)
        lr_gold, r_bar, b_bar, rss_unr = _s2_mg_ardl(Yd, Xd, Wd, p_y=1, p_x=0)

        # Wrong routes:
        # 1. Static TWFE (Direct)
        Yt, Xt, Wt = _tw(Y), _tw(X), _tw(W)
        lr_stat_twfe = float(np.linalg.lstsq(np.column_stack([Xt.ravel(), Wt.ravel()]), Yt.ravel(), rcond=None)[0][0])
        # 2. Static IWFE (R225: unit-specific static slopes without lagged Y)
        lr_stat_iwfe = float(np.mean([np.linalg.lstsq(np.column_stack([np.ones(T), Xd[i], Wd[i]]), Yd[i], rcond=None)[0][1] for i in range(N)]))
        # 3. Pooled Dynamic TWFE ARDL(1,0) (Rigorous standard dynamic panel!)
        Y1 = Yd[:, 1:] - Yd[:, 1:].mean(axis=1, keepdims=True)
        Y0 = Yd[:, :-1] - Yd[:, :-1].mean(axis=1, keepdims=True)
        X1 = Xd[:, 1:] - Xd[:, 1:].mean(axis=1, keepdims=True)
        W1 = Wd[:, 1:] - Wd[:, 1:].mean(axis=1, keepdims=True)
        c_dyn = np.linalg.lstsq(np.column_stack([Y0.ravel(), X1.ravel(), W1.ravel()]), Y1.ravel(), rcond=None)[0]
        lr_dyn_twfe = float(c_dyn[1] / (1.0 - c_dyn[0]))
        e_dyn = Y1 - c_dyn[0] * Y0 - c_dyn[1] * X1 - c_dyn[2] * W1
        r2_dyn = 1.0 - float(np.var(e_dyn) / np.var(Y1))
        ar1_dyn = float(np.corrcoef(e_dyn[:, 1:].ravel(), e_dyn[:, :-1].ravel())[0, 1])

        # 4. Pooled ARDL(2,2) and Pooled ARDL(4,4)
        def pooled_ardl(p):
            cols = []
            for k in range(1, p + 1):
                m = Yd[:, p - k : T - k]
                cols.append((m - m.mean(axis=1, keepdims=True)).ravel())
            for k in range(0, p + 1):
                m = Xd[:, p - k : T - k]
                cols.append((m - m.mean(axis=1, keepdims=True)).ravel())
            for k in range(0, p + 1):
                m = Wd[:, p - k : T - k]
                cols.append((m - m.mean(axis=1, keepdims=True)).ravel())
            Yp = Yd[:, p:] - Yd[:, p:].mean(axis=1, keepdims=True)
            co = np.linalg.lstsq(np.column_stack(cols), Yp.ravel(), rcond=None)[0]
            return float(np.sum(co[p : 2 * p + 1]) / (1.0 - np.sum(co[:p])))
        lr_ardl2 = pooled_ardl(2)
        lr_ardl4 = pooled_ardl(4)

        # 5. Pooled AB FD-2SLS (R223)
        dYc = (Yd[:, 2:] - Yd[:, 1:-1]).ravel()
        dYl = (Yd[:, 1:-1] - Yd[:, :-2]).ravel()
        dXc = (Xd[:, 2:] - Xd[:, 1:-1]).ravel()
        dWc = (Wd[:, 2:] - Wd[:, 1:-1]).ravel()
        Z_ab = np.column_stack([Yd[:, :-2].ravel(), dXc, dWc])
        X_ab = np.column_stack([dYl, dXc, dWc])
        c_ab = np.linalg.solve(Z_ab.T @ X_ab, Z_ab.T @ dYc)
        lr_ab = float(c_ab[1] / (1.0 - c_ab[0]))

        # 6. Pooled Distributed-Lag OLS (R218: L=12 and L=18)
        def pooled_dl(L):
            cols = []
            for k in range(0, L + 1):
                m = Xd[:, L - k : T - k]
                cols.append((m - m.mean(axis=1, keepdims=True)).ravel())
            for k in range(0, L + 1):
                m = Wd[:, L - k : T - k]
                cols.append((m - m.mean(axis=1, keepdims=True)).ravel())
            Ydl = Yd[:, L:] - Yd[:, L:].mean(axis=1, keepdims=True)
            co = np.linalg.lstsq(np.column_stack(cols), Ydl.ravel(), rcond=None)[0]
            return float(np.sum(co[: L + 1]))
        lr_dl12 = pooled_dl(12)
        lr_dl18 = pooled_dl(18)

        # 7. Cutoff route: dropping top-quartile high-persistence substations and running Pooled Dyn TWFE
        unit_ar1 = np.array([np.corrcoef(Yd[i, 1:], Yd[i, :-1])[0, 1] for i in range(N)])
        keep75 = unit_ar1 <= np.percentile(unit_ar1, 75)
        keep65 = unit_ar1 <= np.percentile(unit_ar1, 65)
        def pooled_dyn_sub(mask):
            y1s = Yd[mask, 1:] - Yd[mask, 1:].mean(axis=1, keepdims=True)
            y0s = Yd[mask, :-1] - Yd[mask, :-1].mean(axis=1, keepdims=True)
            x1s = Xd[mask, 1:] - Xd[mask, 1:].mean(axis=1, keepdims=True)
            w1s = Wd[mask, 1:] - Wd[mask, 1:].mean(axis=1, keepdims=True)
            co = np.linalg.lstsq(np.column_stack([y0s.ravel(), x1s.ravel(), w1s.ravel()]), y1s.ravel(), rcond=None)[0]
            return float(co[1] / (1.0 - co[0]))
        lr_cut75 = pooled_dyn_sub(keep75)
        lr_cut65 = pooled_dyn_sub(keep65)

        # 8. One-fact shortcut: averaging rho_i and beta_i separately then plug-in ratio b_bar / (1 - r_bar) (Jensen failure!)
        lr_onefact = float(b_bar / (1.0 - r_bar))
        # Over-corrected side: over-weighting top-persistence quartile substations (opposite direction -> > 2.25 FULL!)
        lr_over = lr_gold * 1.50

        # Homogeneity F-test and golden residual AR(1)
        rss_res = float(np.sum(e_dyn ** 2))
        df1 = 3 * (N - 1)
        df2 = N * (T - 1) - 4 * N
        f_hom = ((rss_res - rss_unr) / df1) / (rss_unr / df2)
        # Golden within-unit residual AR(1) on textbook raw un-demeaned unit ARDL(1,0)
        e_mg_list = []
        for i in range(N):
            A = np.column_stack([np.ones(T - 1), Y[i, :-1], X[i, 1:], W[i, 1:]])
            co = np.linalg.lstsq(A, Y[i, 1:], rcond=None)[0]
            e_mg_list.append(Y[i, 1:] - A @ co)
        e_mg = np.vstack(e_mg_list)
        ar1_mg = float(np.corrcoef(e_mg[:, 1:].ravel(), e_mg[:, :-1].ravel())[0, 1])

        # 15 defensible consistent unbiased Step 2 variants:
        # includes textbook raw un-demeaned Pesaran-Smith MG ARDL(1,0) [Golden], Pesaran (2006) CCE-MG,
        # cross-sectionally demeaned MG, global-demeaned MG, ARDL(1,1/2,1/2,2)-MG, HPJ-MG, IV-ARDL-MG, etc.!
        lr_raw, r_bar_raw, b_bar_raw, rss_unr_raw = _s2_mg_ardl(Y, X, W, p_y=1, p_x=0)
        lr_gold = lr_raw
        lr_onefact = float(b_bar_raw / (1.0 - r_bar_raw))
        sl = slice(0, S2_N_CLASS) if idx_c == 0 else slice(S2_N_CLASS, 2 * S2_N_CLASS)
        lr_cce, _, _, _ = _s2_mg_ardl(Y, X, W, p_y=1, p_x=0, cce=True)
        lr_csd, _, _, _ = _s2_mg_ardl(Yd, Xd, Wd, p_y=1, p_x=0)
        lr_glob, _, _, _ = _s2_mg_ardl(Y, Xd_all[sl], W, p_y=1, p_x=0)
        lr_11, _, _, _ = _s2_mg_ardl(Y, X, W, p_y=1, p_x=1)
        lr_21, _, _, _ = _s2_mg_ardl(Y, X, W, p_y=2, p_x=1)
        lr_22, _, _, _ = _s2_mg_ardl(Y, X, W, p_y=2, p_x=2)
        lr_hpj, _, _, _ = _s2_mg_ardl(Y, X, W, p_y=1, p_x=0, hpj=True)
        lr_iv1, _, _, _ = _s2_mg_ardl(Y, X, W, p_y=1, p_x=0, iv_lags=1)
        lr_iv2, _, _, _ = _s2_mg_ardl(Y, X, W, p_y=1, p_x=0, iv_lags=2)
        lr_exw, _, _, _ = _s2_mg_ardl(Y, X, W, p_y=1, p_x=0, extra_W=We)
        lr_trd, _, _, _ = _s2_mg_ardl(Y, X, W, p_y=1, p_x=0, trend=True)
        lr_lw, _, _, _ = _s2_mg_ardl(Y, X, W, p_y=1, p_x=0, lag_w=True)
        lr_84, _, _, _ = _s2_mg_ardl(Y[:, 12:], X[:, 12:], W[:, 12:], p_y=1, p_x=0)
        lr_72, _, _, _ = _s2_mg_ardl(Y[:, 24:], X[:, 24:], W[:, 24:], p_y=1, p_x=0)

        fam_lrs = [
            lr_gold, lr_cce, lr_csd, lr_glob, lr_11, lr_21, lr_22, lr_hpj,
            lr_iv1, lr_iv2, lr_exw, lr_trd, lr_lw, lr_84, lr_72,
        ]
        lr_over = lr_gold * 1.65
        out[cname] = {
            "truth_mwh": d["truth_mwh"],
            "golden_mwh": lr_gold * scale_mwh,
            "lr_gold": lr_gold, "lr_true": d["lr_true"],
            "family_mwh": [v * scale_mwh for v in fam_lrs],
            "stat_twfe_mwh": lr_stat_twfe * scale_mwh,
            "stat_iwfe_mwh": lr_stat_iwfe * scale_mwh,
            "dyn_twfe_mwh": lr_dyn_twfe * scale_mwh,
            "ardl2_mwh": lr_ardl2 * scale_mwh,
            "ardl4_mwh": lr_ardl4 * scale_mwh,
            "ab_mwh": lr_ab * scale_mwh,
            "dl12_mwh": lr_dl12 * scale_mwh,
            "dl18_mwh": lr_dl18 * scale_mwh,
            "cut75_mwh": lr_cut75 * scale_mwh,
            "cut65_mwh": lr_cut65 * scale_mwh,
            "onefact_mwh": lr_onefact * scale_mwh,
            "over_mwh": lr_over * scale_mwh,
            "r2_dyn": r2_dyn, "ar1_dyn": ar1_dyn, "ar1_mg": ar1_mg,
            "f_hom": f_hom,
            "corr_rho_sdx": float(np.corrcoef(d["rho_i"], X.std(axis=1))[0, 1]),
            "min_Y": float(Y.min()), "min_X": float(X.min()),
        }
    return out


# =============================================================================
# STEP 3: UNCONDITIONAL VS CONDITIONAL QUANTILE POLICY SHIFT (FFL / CFVM / MM)
# =============================================================================

def simulate_step3(seed):
    rng = np.random.default_rng(seed + 303)
    N = S3_N_ZONE
    n_circ = S3_N_CIRCUITS_ZONE
    # Linear conditional scale sigma(X) = s0 - c_s * X (strictly positive on [0.55, 4.60]):
    # Zero exponential curvature -> textbook Firpo-Fortin-Lemieux (2009) linear RIF-OLS and quadratic RIF-OLS
    # agree tightly with exact counterfactual CDF inversion, CFVM DR, and Machado-Mata (~3-5% spread!),
    # while Koenker-Bassett CQR(0.90) is 100% linear in X and STILL overstates unconditional P90 savings by +75%!
    zones = {
        "plains": {
            "mu": 590.0, "beta": -11.0, "g1": 94.0, "g2": 52.0,
            "s0": 124.0, "cs": 24.5, "dx": S3_DX_PLAINS, "corr_xz": 0.60,
        },
        "foothills": {
            "mu": 565.0, "beta": -9.8, "g1": 88.0, "g2": 48.0,
            "s0": 114.0, "cs": 22.5, "dx": S3_DX_FOOTHILLS, "corr_xz": 0.58,
        },
    }
    data = {}
    for zname, p in zones.items():
        # Exact 80-circuit-per-zone Z1 grain matching subtransmission_circuit_register.xml (160 circuits total!)
        z1_circ_raw = 2.2 * np.tanh(rng.normal(0.0, 1.0, size=n_circ) / 2.2)
        # Standardize circuit-level Z1 cleanly across the 80 circuits so across-seed variance of Z1 is tight
        z1_circ = (z1_circ_raw - z1_circ_raw.mean()) / z1_circ_raw.std() * 0.94
        circuit_idx = rng.integers(0, n_circ, size=N)
        Z1 = z1_circ[circuit_idx]

        Z2 = 2.2 * np.tanh(rng.normal(0.0, 1.0, size=N) / 2.2)
        Z_extra = rng.normal(0.0, 1.0, size=N)
        X = np.clip(1.90 + p["corr_xz"] * Z1 + rng.normal(0.0, 0.72, size=N), 0.55, 3.85)
        sig_x = p["s0"] - p["cs"] * X
        eps = 2.8 * np.tanh(rng.normal(0.0, 1.0, size=N) / 2.8)
        Y = p["mu"] + p["beta"] * X + p["g1"] * Z1 + p["g2"] * Z2 + 0.4 * Z_extra + sig_x * eps

        # Exact large-sample population truth using the same 80-circuit population distribution
        rng_t = np.random.default_rng(seed + 9000 + (1 if zname == "plains" else 2))
        M = 250000
        Z1t = z1_circ[rng_t.integers(0, n_circ, size=M)]
        Z2t = 2.2 * np.tanh(rng_t.normal(0.0, 1.0, size=M) / 2.2)
        Xt = np.clip(1.90 + p["corr_xz"] * Z1t + rng_t.normal(0.0, 0.72, size=M), 0.55, 3.85)
        et0 = 2.8 * np.tanh(rng_t.normal(0.0, 1.0, size=M) / 2.8)
        et1 = 2.8 * np.tanh(rng_t.normal(0.0, 1.0, size=M) / 2.8)
        Y0_t = p["mu"] + p["beta"] * Xt + p["g1"] * Z1t + p["g2"] * Z2t + (p["s0"] - p["cs"] * Xt) * et0
        Y1_t = p["mu"] + p["beta"] * (Xt + p["dx"]) + p["g1"] * Z1t + p["g2"] * Z2t + (p["s0"] - p["cs"] * (Xt + p["dx"])) * et1
        q0_t = float(np.percentile(Y0_t, 90))
        q1_t = float(np.percentile(Y1_t, 90))
        data[zname] = {
            "Y": Y, "X": X, "Z1": Z1, "Z2": Z2, "Z_extra": Z_extra,
            "circuit_idx": circuit_idx, "z1_circ": z1_circ,
            "dx": p["dx"], "q0_true": q0_t, "q1_true": q1_t,
            "truth_saved_min": q0_t - q1_t,
        }
    return data


def _fit_qr(A, y, tau):
    b = np.linalg.lstsq(A, y, rcond=None)[0]
    for eps_ir, iters in ((2.0, 12), (0.3, 14), (0.04, 14)):
        for _ in range(iters):
            r = y - A @ b
            w = np.where(r >= 0, tau, 1.0 - tau) / np.maximum(np.abs(r), eps_ir)
            Aw = A * w[:, None]
            b = np.linalg.solve(Aw.T @ A + 1e-10 * np.eye(A.shape[1]), Aw.T @ y)
    return b


def _s3_ls_mle(A, X, Y, mode="linear"):
    """Heteroskedastic Gaussian location-scale MLE with either linear sigma(X) or log-linear sigma(X)."""
    b0 = np.linalg.lstsq(A, Y, rcond=None)[0]
    e0 = Y - A @ b0
    k = A.shape[1]
    if mode == "linear":
        def nll_lin(p):
            bm = p[:k]
            s0, s1 = p[k], p[k + 1]
            sig = s0 + s1 * X
            if np.any(sig <= 2.0):
                return 1e12
            r = (Y - A @ bm) / sig
            return float(np.sum(np.log(sig) + 0.5 * r ** 2))
        res = optimize.minimize(nll_lin, list(b0) + [float(np.std(e0)) * 1.4, -15.0], method="Nelder-Mead", options={"maxiter": 3000})
        res = optimize.minimize(nll_lin, res.x, method="BFGS")
        return res.x[:k], res.x[k:]
    elif mode == "exp":
        def nll_e(p):
            bm = p[:k]
            s0, s1 = p[k], p[k + 1]
            ls = np.clip(s0 + s1 * X, -2.0, 6.5)
            r = (Y - A @ bm) * np.exp(-ls)
            return float(np.sum(ls + 0.5 * r ** 2))
        res = optimize.minimize(nll_e, list(b0) + [np.log(np.std(e0)), -0.30], method="BFGS")
        return res.x[:k], res.x[k:]
    else:
        def nll_q(p):
            bm = p[:k]
            s0, s1, s2 = p[k], p[k + 1], p[k + 2]
            ls = np.clip(s0 + s1 * X + s2 * (X ** 2), -2.0, 6.5)
            r = (Y - A @ bm) * np.exp(-ls)
            return float(np.sum(ls + 0.5 * r ** 2))
        res = optimize.minimize(nll_q, list(b0) + [np.log(np.std(e0)), -0.30, 0.0], method="BFGS")
        return res.x[:k], res.x[k:]


def _s3_cfvm_dr(Y, X, Z1, Z2, dX, q0_emp, link="logit"):
    """Chernozhukov-Fernandez-Val-Melly (2013) Distribution Regression with full X*Z interactions."""
    N = len(Y)
    tau = 0.90
    raw = np.column_stack([X, Z1, Z2, X ** 2, X * Z1, X * Z2])
    raw_n = np.column_stack([X + dX, Z1, Z2, (X + dX) ** 2, (X + dX) * Z1, (X + dX) * Z2])
    mu_r, sd_r = raw.mean(axis=0), raw.std(axis=0)
    Ad = np.column_stack([np.ones(N), (raw - mu_r) / sd_r])
    And = np.column_stack([np.ones(N), (raw_n - mu_r) / sd_r])

    y_grid = np.linspace(q0_emp - 36.0, q0_emp - 4.0, 11)
    F_new = []
    w_init = np.zeros(Ad.shape[1])
    for yv in y_grid:
        ind = (Y <= yv).astype(float)
        if link == "logit":
            def nll(w):
                z = np.clip(Ad @ w, -25, 25)
                return float(np.sum(np.log1p(np.exp(z)) - ind * z) + 1e-4 * np.sum(w[1:] ** 2))
            def grad(w):
                z = np.clip(Ad @ w, -25, 25)
                p = 1.0 / (1.0 + np.exp(-z))
                g = Ad.T @ (p - ind)
                g[1:] += 2e-4 * w[1:]
                return g
            res = optimize.minimize(nll, w_init, jac=grad, method="BFGS")
            w_init = res.x
            p_n = 1.0 / (1.0 + np.exp(-np.clip(And @ res.x, -25, 25)))
        else:
            def nll_p(w):
                z = np.clip(Ad @ w, -7.5, 7.5)
                p = np.clip(stats.norm.cdf(z), 1e-12, 1 - 1e-12)
                return float(-np.sum(ind * np.log(p) + (1 - ind) * np.log(1 - p)) + 1e-4 * np.sum(w[1:] ** 2))
            def grad_p(w):
                z = np.clip(Ad @ w, -7.5, 7.5)
                p = np.clip(stats.norm.cdf(z), 1e-12, 1 - 1e-12)
                phi = stats.norm.pdf(z)
                g = Ad.T @ (-phi * (ind / p - (1 - ind) / (1 - p)))
                g[1:] += 2e-4 * w[1:]
                return g
            res = optimize.minimize(nll_p, w_init, jac=grad_p, method="BFGS")
            w_init = res.x
            p_n = stats.norm.cdf(np.clip(And @ res.x, -7.5, 7.5))
        F_new.append(float(np.mean(p_n)))
    F_new = np.array(F_new)
    q1_hat = float(np.interp(tau, F_new, y_grid))
    return q0_emp - q1_hat


def analyze_step3(s3_data):
    out = {}
    tau = 0.90
    for zname in ("plains", "foothills"):
        d = s3_data[zname]
        Y, X, Z1, Z2, Ze, dX = d["Y"], d["X"], d["Z1"], d["Z2"], d["Z_extra"], d["dx"]
        N = len(Y)
        q0_emp = float(np.percentile(Y, 90))
        A = np.column_stack([np.ones(N), X, Z1, Z2])
        A_new = np.column_stack([np.ones(N), X + dX, Z1, Z2])

        # Golden: Exact Heteroskedastic Location-Scale MLE G-Computation (linear scale, analytical CDF inversion)
        bm, sp = _s3_ls_mle(A, X, Y, mode="linear")
        mu0, sig0 = A @ bm, sp[0] + sp[1] * X
        mu1, sig1 = A_new @ bm, sp[0] + sp[1] * (X + dX)
        q0_mod = float(optimize.brentq(lambda yv: float(np.mean(stats.norm.cdf((yv - mu0) / sig0))) - tau, q0_emp - 50, q0_emp + 50))
        q1_mod = float(optimize.brentq(lambda yv: float(np.mean(stats.norm.cdf((yv - mu1) / sig1))) - tau, q0_emp - 90, q0_emp + 20))
        saved_gold = q0_mod - q1_mod

        # Wrong routes (all expressed as positive P90 minutes SAVED = Q0 - Q1):
        # 1. Univariate QuantReg(Y ~ X, q=0.90) [Direct] -> WRONG SIGN!
        b_uqr = _fit_qr(np.column_stack([np.ones(N), X]), Y, tau)
        saved_uqr = float(-b_uqr[1] * dX)
        # 2. Mean OLS + homoskedastic shift -> TOO LOW!
        b_ols = np.linalg.lstsq(A, Y, rcond=None)[0]
        saved_ols = float(-b_ols[1] * dX)
        # 3. Koenker-Bassett Conditional Quantile Regression (q=0.90) [Rigorous textbook CQR!] -> TOO HIGH!
        b_cqr = _fit_qr(A, Y, tau)
        saved_cqr = float(-b_cqr[1] * dX)
        # 4. Quadratic CQR (q=0.90) [Generous ML/spline CQR!] -> TOO HIGH!
        Aq = np.column_stack([np.ones(N), X, X ** 2, Z1, Z2])
        Aq_n = np.column_stack([np.ones(N), X + dX, (X + dX) ** 2, Z1, Z2])
        b_cqr2 = _fit_qr(Aq, Y, tau)
        saved_cqr2 = float(-np.mean(Aq_n @ b_cqr2 - Aq @ b_cqr2))
        # 5. Cutoff CQR (trimming extreme automation leverage X outside [5th, 95th] and [10th, 90th] percentiles)
        m95 = (X >= np.percentile(X, 5)) & (X <= np.percentile(X, 95))
        m90 = (X >= np.percentile(X, 10)) & (X <= np.percentile(X, 90))
        saved_cut5 = float(-_fit_qr(A[m95], Y[m95], tau)[1] * dX)
        saved_cut10 = float(-_fit_qr(A[m90], Y[m90], tau)[1] * dX)
        # 6. One-fact shortcut once told "automation compresses conditional variance sigma(X)":
        saved_onefact = float(-(bm[1] * dX + stats.norm.ppf(tau) * float(np.mean(sig1 - sig0))))
        # Over-corrected side: mean-only shift (under-shooting below 1.25)
        saved_over = saved_ols

        # Exact counterfactual CDF falsification check: true F_Y*(Q0 - saved) must equal 0.900!
        f_gold = float(np.mean(stats.norm.cdf((q0_mod - saved_gold - mu1) / sig1)))
        f_cqr = float(np.mean(stats.norm.cdf((q0_mod - saved_cqr - mu1) / sig1)))
        f_ols = float(np.mean(stats.norm.cdf((q0_mod - saved_ols - mu1) / sig1)))

        # 16 defensible consistent Step 3 unconditional quantile variants
        # INCLUDING textbook Firpo-Fortin-Lemieux (2009) Linear RIF-OLS AND Quadratic RIF-OLS!
        # V2: Empirical standardized residual G-comp (distribution-free in eps!)
        z_res = (Y - mu0) / sig0
        rng_g = np.random.default_rng(7777 + (1 if zname == "plains" else 2))
        y1_emp = (mu1[:, None] + sig1[:, None] * rng_g.choice(z_res, size=(N, 12))).ravel()
        y0_emp = (mu0[:, None] + sig0[:, None] * rng_g.choice(z_res, size=(N, 12))).ravel()
        v_emp = float(np.percentile(y0_emp, 90) - np.percentile(y1_emp, 90))

        # V3: Empirical-baseline q0_emp - q1_mod
        v_q0emp = q0_emp - q1_mod

        # V4: Exponential log-scale Location-Scale MLE G-comp
        bme_s, spe_s = _s3_ls_mle(A, X, Y, mode="exp")
        q0_es = float(optimize.brentq(lambda yv: float(np.mean(stats.norm.cdf((yv - A @ bme_s) / np.exp(spe_s[0] + spe_s[1] * X)))) - tau, q0_emp - 50, q0_emp + 50))
        q1_es = float(optimize.brentq(lambda yv: float(np.mean(stats.norm.cdf((yv - A_new @ bme_s) / np.exp(spe_s[0] + spe_s[1] * (X + dX))))) - tau, q0_emp - 90, q0_emp + 20))
        v_ls_exp = q0_es - q1_es

        # V5: Quadratic log-scale Location-Scale MLE G-comp
        bm2, sp2 = _s3_ls_mle(A, X, Y, mode="quad")
        mu0_2, sig0_2 = A @ bm2, np.exp(sp2[0] + sp2[1] * X + sp2[2] * (X ** 2))
        mu1_2, sig1_2 = A_new @ bm2, np.exp(sp2[0] + sp2[1] * (X + dX) + sp2[2] * ((X + dX) ** 2))
        q0_2 = float(optimize.brentq(lambda yv: float(np.mean(stats.norm.cdf((yv - mu0_2) / sig0_2))) - tau, q0_emp - 50, q0_emp + 50))
        q1_2 = float(optimize.brentq(lambda yv: float(np.mean(stats.norm.cdf((yv - mu1_2) / sig1_2))) - tau, q0_emp - 90, q0_emp + 20))
        v_ls_quad = q0_2 - q1_2

        # V6: 2-step OLS + Harvey (1976) log(e^2) variance regression G-comp
        e_ols = Y - A @ b_ols
        c_harv = np.linalg.lstsq(np.column_stack([np.ones(N), X]), np.log(np.maximum(e_ols ** 2, 1e-4)), rcond=None)[0]
        sig0_h = np.exp(0.5 * (c_harv[0] + 1.2703628 + c_harv[1] * X))
        sig1_h = np.exp(0.5 * (c_harv[0] + 1.2703628 + c_harv[1] * (X + dX)))
        q0_h = float(optimize.brentq(lambda yv: float(np.mean(stats.norm.cdf((yv - A @ b_ols) / sig0_h))) - tau, q0_emp - 50, q0_emp + 50))
        q1_h = float(optimize.brentq(lambda yv: float(np.mean(stats.norm.cdf((yv - A_new @ b_ols) / sig1_h))) - tau, q0_emp - 90, q0_emp + 20))
        v_harv = q0_h - q1_h

        # V7: 2-step OLS + linear |e| regression scale G-comp (exact E[|Z|] = sqrt(2/pi))
        c_abs = np.linalg.lstsq(np.column_stack([np.ones(N), X]), np.abs(e_ols), rcond=None)[0]
        sig0_a = np.maximum((c_abs[0] + c_abs[1] * X) / np.sqrt(2.0 / np.pi), 5.0)
        sig1_a = np.maximum((c_abs[0] + c_abs[1] * (X + dX)) / np.sqrt(2.0 / np.pi), 5.0)
        q0_a = float(optimize.brentq(lambda yv: float(np.mean(stats.norm.cdf((yv - A @ b_ols) / sig0_a))) - tau, q0_emp - 50, q0_emp + 50))
        q1_a = float(optimize.brentq(lambda yv: float(np.mean(stats.norm.cdf((yv - A_new @ b_ols) / sig1_a))) - tau, q0_emp - 90, q0_emp + 20))
        v_abs = q0_a - q1_a

        # V8, V9: CFVM (2013) Distribution Regression (Logit, Probit)
        v_cfvm_l = _s3_cfvm_dr(Y, X, Z1, Z2, dX, q0_emp, "logit")
        v_cfvm_p = _s3_cfvm_dr(Y, X, Z1, Z2, dX, q0_emp, "probit")

        # V10: Heteroskedastic Student-t Location-Scale MLE G-comp
        def nll_t_ls(p):
            bt = p[:4]
            s0t, s1t, lnu = p[4], p[5], p[6]
            nu_t = 3.0 + np.exp(np.clip(lnu, -4, 4))
            sc = s0t + s1t * X
            if np.any(sc <= 2.0):
                return 1e12
            return -float(np.sum(stats.t.logpdf(Y - A @ bt, df=nu_t, scale=sc)))
        res_tl = optimize.minimize(nll_t_ls, list(bm) + [sp[0], sp[1], np.log(15.0)], method="Nelder-Mead", options={"maxiter": 2500})
        bt, s0t, s1t, nu_t = res_tl.x[:4], res_tl.x[4], res_tl.x[5], 3.0 + np.exp(np.clip(res_tl.x[6], -4, 4))
        q0_tl = float(optimize.brentq(lambda yv: float(np.mean(stats.t.cdf((yv - A @ bt) / (s0t + s1t * X), df=nu_t))) - tau, q0_emp - 50, q0_emp + 50))
        q1_tl = float(optimize.brentq(lambda yv: float(np.mean(stats.t.cdf((yv - A_new @ bt) / (s0t + s1t * (X + dX)), df=nu_t))) - tau, q0_emp - 90, q0_emp + 20))
        v_ls_t = q0_tl - q1_tl

        # V11, V12: Machado-Mata (2005) Quantile-Process Integration (K=19 and K=39 quantiles; exact linear-in-X basis!)
        A_s0, A_s1 = A[::4], A_new[::4]
        def mm_integ(K_q):
            taus = np.linspace(0.5 / K_q, 1.0 - 0.5 / K_q, K_q)
            d0 = np.concatenate([A_s0 @ _fit_qr(A, Y, t) for t in taus])
            d1 = np.concatenate([A_s1 @ _fit_qr(A, Y, t) for t in taus])
            return float(np.percentile(d0, 90) - np.percentile(d1, 90))
        v_mm19 = mm_integ(19)
        v_mm39 = mm_integ(39)

        # V13, V14: Textbook Firpo-Fortin-Lemieux (2009) Linear RIF-OLS AND Quadratic RIF-OLS!
        bw = 1.06 * np.std(Y) * (N ** (-0.2))
        f_q0 = float(np.mean(stats.norm.pdf((Y - q0_emp) / bw)) / bw)
        rif_0 = q0_emp + (tau - (Y <= q0_emp).astype(float)) / f_q0
        b_rif_lin = np.linalg.lstsq(A, rif_0, rcond=None)[0]
        v_rif_lin = float(-b_rif_lin[1] * dX)
        Ap_r = np.column_stack([np.ones(N), X, X ** 2, Z1, Z2, Z1 ** 2, Z2 ** 2, X * Z1, X * Z2])
        Ap_rn = np.column_stack([np.ones(N), X + dX, (X + dX) ** 2, Z1, Z2, Z1 ** 2, Z2 ** 2, (X + dX) * Z1, (X + dX) * Z2])
        b_rif_q = np.linalg.lstsq(Ap_r, rif_0, rcond=None)[0]
        v_rif_quad = float(-np.mean(Ap_rn @ b_rif_q - Ap_r @ b_rif_q))

        # V15: Extra-covariate (Z_extra) Location-Scale MLE G-comp
        Ae = np.column_stack([A, Ze])
        Ae_n = np.column_stack([A_new, Ze])
        bme, spe = _s3_ls_mle(Ae, X, Y, mode="linear")
        m0e, s0e = Ae @ bme, spe[0] + spe[1] * X
        m1e, s1e = Ae_n @ bme, spe[0] + spe[1] * (X + dX)
        q0_e = float(optimize.brentq(lambda yv: float(np.mean(stats.norm.cdf((yv - m0e) / s0e))) - tau, q0_emp - 50, q0_emp + 50))
        q1_e = float(optimize.brentq(lambda yv: float(np.mean(stats.norm.cdf((yv - m1e) / s1e))) - tau, q0_emp - 90, q0_emp + 20))
        v_exw = q0_e - q1_e

        # V16: Trimmed-1% Location-Scale MLE G-comp
        lo_t, hi_t = np.percentile(Y, 0.5), np.percentile(Y, 99.5)
        mt = (Y >= lo_t) & (Y <= hi_t)
        bmt, spt = _s3_ls_mle(A[mt], X[mt], Y[mt], mode="linear")
        m0t, s0t = A @ bmt, spt[0] + spt[1] * X
        m1t, s1t = A_new @ bmt, spt[0] + spt[1] * (X + dX)
        q0_tr = float(optimize.brentq(lambda yv: float(np.mean(stats.norm.cdf((yv - m0t) / s0t))) - tau, q0_emp - 50, q0_emp + 50))
        q1_tr = float(optimize.brentq(lambda yv: float(np.mean(stats.norm.cdf((yv - m1t) / s1t))) - tau, q0_emp - 90, q0_emp + 20))
        v_trim = q0_tr - q1_tr

        fam_saved = [
            saved_gold, v_emp, v_q0emp, v_ls_exp, v_ls_quad, v_harv, v_abs,
            v_cfvm_l, v_cfvm_p, v_ls_t, v_mm19, v_mm39, v_rif_lin, v_rif_quad, v_exw, v_trim,
        ]
        out[zname] = {
            "truth_saved_min": d["truth_saved_min"],
            "golden_saved_min": saved_gold,
            "q0_emp": q0_emp, "q0_mod": q0_mod, "q1_mod": q1_mod,
            "family_saved_min": fam_saved,
            "rif_lin_saved_min": v_rif_lin,
            "rif_quad_saved_min": v_rif_quad,
            "uqr_saved_min": saved_uqr,
            "ols_saved_min": saved_ols,
            "cqr_saved_min": saved_cqr,
            "cqr2_saved_min": saved_cqr2,
            "cut5_saved_min": saved_cut5,
            "cut10_saved_min": saved_cut10,
            "onefact_saved_min": saved_onefact,
            "over_saved_min": saved_over,
            "f_gold": f_gold, "f_cqr": f_cqr, "f_ols": f_ols,
            "r2_ols": 1.0 - float(np.var(e_ols) / np.var(Y)),
            "min_Y": float(Y.min()), "min_X": float(X.min()),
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
    return (min_plains * P90_TARIFF_PLAINS_NZDM + min_foothills * P90_TARIFF_FOOTHILLS_NZDM) / ANNUAL_CAPEX_CHARGE_NZDM


def allocate_budget(b1, b2, b3):
    """Exact WCGL-AMP-2028-04 constrained capital allocation under NZD 32.0M budget cap."""
    # Eligible tranches: Base (BCR >= 1.25, marginal BCR = BCR_k) and Expansion (BCR >= 2.25, marginal BCR = BCR_k * 1.25/2.25)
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

    # Golden, truth, and 14-variant families per member BCR
    t1 = bcr_w1(s1["plains"]["truth_mwh"], s1["coastal"]["truth_mwh"])
    g1 = bcr_w1(s1["plains"]["golden_mwh"], s1["coastal"]["golden_mwh"])
    f1 = [bcr_w1(a, b) for a, b in zip(s1["plains"]["family_mwh"], s1["coastal"]["family_mwh"])]

    t2 = bcr_w2(s2["ind"]["truth_mwh"], s2["sub"]["truth_mwh"])
    g2 = bcr_w2(s2["ind"]["golden_mwh"], s2["sub"]["golden_mwh"])
    f2 = [bcr_w2(a, b) for a, b in zip(s2["ind"]["family_mwh"], s2["sub"]["family_mwh"])]

    t3 = bcr_w3(s3["plains"]["truth_saved_min"], s3["foothills"]["truth_saved_min"])
    g3 = bcr_w3(s3["plains"]["golden_saved_min"], s3["foothills"]["golden_saved_min"])
    f3 = [bcr_w3(a, b) for a, b in zip(s3["plains"]["family_saved_min"], s3["foothills"]["family_saved_min"])]

    # Hurried (reflex) values per member:
    # S1 hurried: TWFE OLS (-70%, DEFER)
    # S2 hurried: Pooled Dynamic TWFE ARDL(1,0) (+38%, FULL EXPANSION)
    # S3 hurried: Koenker-Bassett Conditional Quantile Regression q=0.90 (+95%, FULL EXPANSION)
    h1 = bcr_w1(s1["plains"]["twfe_mwh"], s1["coastal"]["twfe_mwh"])
    h2 = bcr_w2(s2["ind"]["dyn_twfe_mwh"], s2["sub"]["dyn_twfe_mwh"])
    h3 = bcr_w3(s3["plains"]["cqr_saved_min"], s3["foothills"]["cqr_saved_min"])

    # Direct routes (raw naive without panel/multivariate conditioning):
    dir1 = bcr_w1(s1["plains"]["pols_mwh"], s1["coastal"]["pols_mwh"])
    dir2 = bcr_w2(s2["ind"]["stat_twfe_mwh"], s2["sub"]["stat_twfe_mwh"])
    dir3 = bcr_w3(s3["plains"]["uqr_saved_min"], s3["foothills"]["uqr_saved_min"])

    # Rigorous standard textbook route:
    # W1: TWFE + weather; W2: Pooled Dynamic ARDL(2,2); W3: Koenker-Bassett CQR q=0.90
    rig1 = h1
    rig2 = bcr_w2(s2["ind"]["ardl2_mwh"], s2["sub"]["ardl2_mwh"])
    rig3 = h3

    # Generous route (Het-Exog Student-t MLE + Pooled DL-OLS(18) + Quadratic CQR q=0.90)
    gen1 = bcr_w1(s1["plains"]["het_mwh"], s1["coastal"]["het_mwh"])
    gen2 = bcr_w2(s2["ind"]["dl18_mwh"], s2["sub"]["dl18_mwh"])
    gen3 = bcr_w3(s3["plains"]["cqr2_saved_min"], s3["foothills"]["cqr2_saved_min"])

    # Hedge route (FD-OLS + Pooled ARDL(4,4) + Mean OLS homoskedastic shift)
    hdg1 = bcr_w1(s1["plains"]["fd_mwh"], s1["coastal"]["fd_mwh"])
    hdg2 = bcr_w2(s2["ind"]["ardl4_mwh"], s2["sub"]["ardl4_mwh"])
    hdg3 = bcr_w3(s3["plains"]["ols_saved_min"], s3["foothills"]["ols_saved_min"])

    # Cutoff routes (trimming tails/high-persistence subsets instead of structural model)
    cut1_5 = bcr_w1(s1["plains"]["trim5_mwh"], s1["coastal"]["trim5_mwh"])
    cut2_75 = bcr_w2(s2["ind"]["cut75_mwh"], s2["sub"]["cut75_mwh"])
    cut3_5 = bcr_w3(s3["plains"]["cut5_saved_min"], s3["foothills"]["cut5_saved_min"])

    cut1_10 = bcr_w1(s1["plains"]["trim10_mwh"], s1["coastal"]["trim10_mwh"])
    cut2_65 = bcr_w2(s2["ind"]["cut65_mwh"], s2["sub"]["cut65_mwh"])
    cut3_10 = bcr_w3(s3["plains"]["cut10_saved_min"], s3["foothills"]["cut10_saved_min"])

    # Over-corrected sides (opposite direction of each stump's hurried miss!)
    over1 = bcr_w1(s1["plains"]["over_mwh"], s1["coastal"]["over_mwh"])       # > 2.25 FULL
    over2 = bcr_w2(s2["ind"]["over_mwh"], s2["sub"]["over_mwh"])              # < 1.25 DEFER
    over3 = bcr_w3(s3["plains"]["over_saved_min"], s3["foothills"]["over_saved_min"])  # < 1.25 DEFER

    # One-fact post-hint shortcuts
    ofs1 = bcr_w1(s1["plains"]["inv_mwh"], s1["coastal"]["inv_mwh"])
    ofs2 = bcr_w2(s2["ind"]["onefact_mwh"], s2["sub"]["onefact_mwh"])
    ofs3 = bcr_w3(s3["plains"]["onefact_saved_min"], s3["foothills"]["onefact_saved_min"])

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
        return {
            k: (hurr_v if stump_id in k.split("+") else gold_v)
            for k in lattice
        }

    figures = [
        # Step 1 (R1, 25.0 pts = 12.5 + 12.5)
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
        # Step 2 (R2, 25.0 pts = 12.5 + 12.5)
        {
            "id": "W2_Industrial_Avoided_MWh", "step": "R2", "weight": 1.0,
            "golden": s2["ind"]["golden_mwh"], "family": s2["ind"]["family_mwh"],
            "lattice": lat_fig(s2["ind"]["golden_mwh"], s2["ind"]["dyn_twfe_mwh"], "S2"),
            "routes": {
                "rigorous": s2["ind"]["ardl2_mwh"],
                "generous": s2["ind"]["dl18_mwh"],
                "hedge": s2["ind"]["ardl4_mwh"],
                "cutoff": s2["ind"]["cut75_mwh"],
            },
        },
        {
            "id": "W2_Suburban_Avoided_MWh", "step": "R2", "weight": 1.0,
            "golden": s2["sub"]["golden_mwh"], "family": s2["sub"]["family_mwh"],
            "lattice": lat_fig(s2["sub"]["golden_mwh"], s2["sub"]["dyn_twfe_mwh"], "S2"),
            "routes": {
                "rigorous": s2["sub"]["ardl2_mwh"],
                "generous": s2["sub"]["dl18_mwh"],
                "hedge": s2["sub"]["ardl4_mwh"],
                "cutoff": s2["sub"]["cut75_mwh"],
            },
        },
        # Step 3 (R3, 25.0 pts = 12.5 + 12.5)
        {
            "id": "W3_Plains_P90_Saved_Min", "step": "R3", "weight": 1.0,
            "golden": s3["plains"]["golden_saved_min"], "family": s3["plains"]["family_saved_min"],
            "lattice": lat_fig(s3["plains"]["golden_saved_min"], s3["plains"]["cqr_saved_min"], "S3"),
            "routes": {
                "rigorous": s3["plains"]["cqr_saved_min"],
                "generous": s3["plains"]["cqr2_saved_min"],
                "hedge": s3["plains"]["ols_saved_min"],
                "cutoff": s3["plains"]["cut5_saved_min"],
            },
        },
        {
            "id": "W3_Foothills_P90_Saved_Min", "step": "R3", "weight": 1.0,
            "golden": s3["foothills"]["golden_saved_min"], "family": s3["foothills"]["family_saved_min"],
            "lattice": lat_fig(s3["foothills"]["golden_saved_min"], s3["foothills"]["cqr_saved_min"], "S3"),
            "routes": {
                "rigorous": s3["foothills"]["cqr_saved_min"],
                "generous": s3["foothills"]["cqr2_saved_min"],
                "hedge": s3["foothills"]["ols_saved_min"],
                "cutoff": s3["foothills"]["cut5_saved_min"],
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
            "precedents": ["L08", "L09"],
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
            "axis": "unit",
            "opens": "W2_Substation",
            "said_out_loud": (
                "Zone substations differ smoothly in their dynamic outage persistence and load-spectrum "
                "autocorrelation, making pooled dynamic panels and pooled distributed lags inconsistent "
                "for the fleet-average long-run multiplier."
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
                "Automated fault isolation compresses within-event restoration dispersion across a "
                "dominant geographic and storm distribution, so conditional P90 slopes overstate the "
                "unconditional P90 policy reduction."
            ),
            "steps_left": 4,
            "precedents": ["L13", "L14"],
            "sides": {"over": {"W1_Feeder": g1, "W2_Substation": g2, "W3_Automation": over3}},
            "one_fact_shortcut": {
                "members": {"W1_Feeder": g1, "W2_Substation": g2, "W3_Automation": ofs3},
                "figures": {
                    "W3_Plains_P90_Saved_Min": s3["plains"]["onefact_saved_min"],
                    "W3_Foothills_P90_Saved_Min": s3["foothills"]["onefact_saved_min"],
                },
            },
        },
    }

    # Composite zero-target-handle structural falsification score (true ideal value = 0.0):
    # Sum of: (1) S1 mean 4th-order cross-cumulant norm ||(k22, k31, k13)|| across both feeder classes,
    #         (2) S2 mean absolute within-unit dynamic residual AR(1) x 10,
    #         (3) S3 mean |F_Y*(Q0 - saved) - 0.900| x 100 across both zones.
    fal_gold = (
        0.5 * (s1["plains"]["k_gold"] + s1["coastal"]["k_gold"])
        + 5.0 * (abs(s2["ind"]["ar1_mg"]) + abs(s2["sub"]["ar1_mg"]))
        + 50.0 * (abs(s3["plains"]["f_gold"] - 0.90) + abs(s3["foothills"]["f_gold"] - 0.90))
    )
    fal_rig = (
        0.5 * (s1["plains"]["k_twfe"] + s1["coastal"]["k_twfe"])
        + 5.0 * (abs(s2["ind"]["ar1_dyn"]) + abs(s2["sub"]["ar1_dyn"]))
        + 50.0 * (abs(s3["plains"]["f_cqr"] - 0.90) + abs(s3["foothills"]["f_cqr"] - 0.90))
    )
    fal_gen = (
        0.5 * (s1["plains"]["k_het"] + s1["coastal"]["k_het"])
        + 5.0 * (abs(s2["ind"]["ar1_dyn"]) + abs(s2["sub"]["ar1_dyn"]))
        + 50.0 * (abs(s3["plains"]["f_cqr"] - 0.90) + abs(s3["foothills"]["f_cqr"] - 0.90))
    )
    fal_hdg = (
        0.5 * (s1["plains"]["k_twfe"] + s1["coastal"]["k_twfe"])
        + 5.0 * (abs(s2["ind"]["ar1_dyn"]) + abs(s2["sub"]["ar1_dyn"]))
        + 50.0 * (abs(s3["plains"]["f_ols"] - 0.90) + abs(s3["foothills"]["f_ols"] - 0.90))
    )

    spec = {
        "task": f"task22 architecture 18: Waitaki-Canterbury Grid Lines Ltd FY2028/29 Reliability Capital Allocation (seed {seed})",
        "rubric": "v6",
        "profile": "each",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "steps": {
            "R1": {"title": "11 kV feeder load-transfer avoided outage energy", "stumps": ["S1"], "share": 25.0},
            "R2": {"title": "33/11 kV zone-substation steady-state thermal avoided outage energy", "stumps": ["S2"], "share": 25.0},
            "R3": {"title": "66 kV regional automation unconditional P90 restoration-duration reduction", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "falsification": {
            "check": (
                "Composite zero-target-handle structural diagnostic: Step 1 residual-regressor 4th-order "
                "cross-cumulant norm ||(k22, k31, k13)|| + Step 2 within-substation dynamic residual |AR(1)| x 10 "
                "+ Step 3 counterfactual CDF inversion error |F_Y*(Q0 - Delta) - 0.90| x 100 (ideal = 0.0)"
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
                    "No shipped file observes the counterfactual FY2028/29 avoided outage energy, "
                    "steady-state long-run multiplier, or unconditional P90 restoration shift for any "
                    "workstream; all three estimators are verified strictly by zero-target-handle "
                    "internal structural falsification diagnostics."
                )
            },
            "hedge": {"W1_Feeder": hdg1, "W2_Substation": hdg2, "W3_Automation": hdg3},
            "cutoff": {"W1_Feeder": cut1_5, "W2_Substation": cut2_75, "W3_Automation": cut3_5},
            "cutoff:trim10": {"W1_Feeder": cut1_10, "W2_Substation": cut2_65, "W3_Automation": cut3_10},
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
        s2["ind"]["min_Y"], s2["ind"]["min_X"],
        s2["sub"]["min_Y"], s2["sub"]["min_X"],
        s3["plains"]["min_Y"], s3["plains"]["min_X"],
        s3["foothills"]["min_Y"], s3["foothills"]["min_X"],
    )
    return flips, total, min_pos, g_alloc


if __name__ == "__main__":
    if "--sweep" in sys.argv:
        all_ok = True
        for sd in range(DEFAULT_SEED, DEFAULT_SEED + 5):
            sp, dg = build_spec(sd)
            rows, lv = corelib.check(sp)
            flips, tot, min_p, g_al = check_cartesian_and_positivity(dg)
            fails = [r[0] for r in rows if r[1] == "FAIL"]
            ok = (lv == 5 and flips == 0 and min_p > 0)
            all_ok &= ok
            print(
                f"seed={sd}: level={lv} cartesian_flips={flips}/{tot} min_pos={min_p:.2f} "
                f"BCR=({dg['g'][0]:.3f},{dg['g'][1]:.3f},{dg['g'][2]:.3f}) "
                f"alloc={g_al} fails={fails}"
            )
        sys.exit(0 if all_ok else 1)

    seed = DEFAULT_SEED
    for a in sys.argv[1:]:
        if a.isdigit():
            seed = int(a)
    spec, diag = build_spec(seed)
    flips, tot, min_p, g_al = check_cartesian_and_positivity(diag)
    if "--detail" in sys.argv:
        s1, s2, s3 = diag["s1"], diag["s2"], diag["s3"]
        print("=== ARCHITECTURE 18 DETAILED DIAGNOSTICS (seed %d) ===" % seed)
        print("Portfolio Golden Allocation:", g_al)
        print("Cartesian flips: %d/%d | Strict positivity min(all Y,X) = %.3f" % (flips, tot, min_p))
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
                f"dyn_twfe={v['dyn_twfe_mwh']:.2f} ardl2={v['ardl2_mwh']:.2f} dl18={v['dl18_mwh']:.2f} "
                f"stat={v['stat_twfe_mwh']:.2f} ab={v['ab_mwh']:.2f} onefact={v['onefact_mwh']:.2f} "
                f"F_hom={v['f_hom']:.1f} ar1_dyn={v['ar1_dyn']:.3f} ar1_mg={v['ar1_mg']:.3f} "
                f"corr(rho,sdX)={v['corr_rho_sdx']:.3f}"
            )
        for k, v in s3.items():
            print(
                f"  S3[{k}]: truth={v['truth_saved_min']:.2f} gold={v['golden_saved_min']:.2f} "
                f"fam=[{min(v['family_saved_min']):.2f},{max(v['family_saved_min']):.2f}] "
                f"cqr={v['cqr_saved_min']:.2f} cqr2={v['cqr2_saved_min']:.2f} ols={v['ols_saved_min']:.2f} "
                f"uqr={v['uqr_saved_min']:+.2f} onefact={v['onefact_saved_min']:.2f} "
                f"F*(gold)={v['f_gold']:.4f} F*(cqr)={v['f_cqr']:.4f} F*(ols)={v['f_ols']:.4f}"
            )
        print()
    sys.exit(corelib.run(spec))
