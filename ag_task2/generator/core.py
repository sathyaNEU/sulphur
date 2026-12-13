#!/usr/bin/env python3
"""Stage 1 mathematical core proof for ag_task2 v5 (non-template redesign, 2026-12-13):
Statistical Office of Slovenia - Register Transition Directorate (Ljubljana, Slovenia)
2027 Municipal Housing Equalization Appropriation Ceiling & Register Conformance Filing.

Combination structure: multiplicative_or_ratio_composition (ZERO additive channels vs flat unit threshold!).
Decision form: dial_or_cap_setting (selecting the binding parliamentary appropriation ceiling tier for each
of Slovenia's two Eurostat NUTS-2 cohesion treasuries: Zahodna Slovenija and Vzhodna Slovenija).

Exact statutory demographic-fiscal identity for each cohesion treasury r in {Zahodna Slovenija, Vzhodna Slovenija}:
    Eligible_Households_r (k) = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100) - PermitLapse_r (k)
    Liability_r (EUR M)       = Eligible_Households_r (k) * Entitlement_r (EUR/hh) / 1000.0

Parliamentary appropriation ceiling tiers (statutory_appropriation_bands_2027.json):
    Tier I   (Standard Reserve):    < EUR 205.0 M
    Tier II  (Enhanced Reserve):    EUR 205.0 M to < EUR 230.0 M
    Tier III (Expanded Reserve):    EUR 230.0 M to < EUR 255.0 M
    Tier IV  (Emergency Reserve):   >= EUR 255.0 M

Four independent, all-hard official-statistics steps in four distinct physical units (17.5 pts each = 70.0 + 15.0 Rec + 10.0 IF = 95.0;
any 2 hard steps lost + Rec <= 45.0 <= TWO_LOST_MAX = 45.0; 0/55 closed strategies; 0 approved/RUNS/retired reuse):
  - Step 1 (PrimaryShare_r, %, proxy_link_differs_by_arm): Two-channel (eUprava digital portal vs municipal desk)
    administrative signs-of-life prior-shift deconvolution. Zahodna migrated to 88% eUprava paperless e-notices
    (rotating the 3D proxy link by ~42 deg so pooled models & pooled EM slash Zahodna's primary-residence share),
    while Vzhodna stayed 82% municipal-desk with a genuine non-resident surge (attenuated by arm-interacted
    discriminative ML via Bayes R^2 shrinkage).
  - Step 2 (Entitlement_r, EUR/household, starting_point_anchoring + L143 prior-shift CV trap): Unfolding-bracket
    housing-need verification interviews across CATI (gamma=0.76) and CAPI (gamma=0.16) modes linked to a centered
    2025 physical tax-verification calibration subsample (mean ~EUR 470 vs true 2026 EUR 710 / EUR 830). On 5-fold
    pilot CV, supervised OLS beats row-level inversion (~EUR 90 vs ~EUR 190 RMSE), yet under 2026 prior shift shrinks
    both treasuries' mean entitlement sharply downward.
  - Step 3 (PermitLapse_r, thousands of households, scheduled_completion_slippage + L146): Longitudinal temporary-residency
    permit SQLite registry (STANDARD_WORK 3.4%/mo early exits in Zahodna vs EU_BLUE_CARD 84% statutory grace-deferred
    renewals in Vzhodna). Deterministic nominal-expiry scheduling massively understates Zahodna lapsed permits and
    massively overstates Vzhodna lapsed permits.
  - Step 4 (ActiveOcc_r, %, observation_window_coverage + L140): Year-end municipal utility occupancy snapshots linked
    to a transaction-grain WATER_SETTLEMENT & HEATING_LEVY billing ledger with exact -1.000 post-cutoff accrual
    conservation. Static ledger totals give negative 2025 CV log-loss gain (parsimony discard trap), while shifted 2026
    billing cutoffs make raw snapshots slash Zahodna active occupancy and inflate Vzhodna active occupancy.
"""
import itertools
import math
import os
import sys
import numpy as np
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 8317
CEILING_LINES = [205.0, 230.0, 255.0]  # Tier I (<205), Tier II (205-230), Tier III (230-255), Tier IV (>=255)

TREASURIES = ["Zahodna Slovenija", "Vzhodna Slovenija"]
T_IDX = {t: i for i, t in enumerate(TREASURIES)}

# Real Slovenia dwelling stock split across its 2 Eurostat NUTS-2 cohesion regions (~860k total registered dwellings)
FRAME_DWELLINGS_K = {
    "Zahodna Slovenija": 420.0,
    "Vzhodna Slovenija": 440.0,
}

# True underlying structural quantities (four distinct physical units!):
# Zahodna: 420 * 0.955 * 0.958 - 50.0 = 334.25k hh * EUR 644 / 1000 = EUR 215.26M (Tier II: 205-230)
# Vzhodna: 440 * 0.815 * 0.840 - 17.0 = 284.22k hh * EUR 856 / 1000 = EUR 243.29M (Tier III: 230-255)
TRUE_PHI_PCT = {
    "Zahodna Slovenija": 4.50,   # PrimaryShare = 95.50% (90% eUprava -> pooled ML/EM inflates phi to ~17%!)
    "Vzhodna Slovenija": 18.50,  # PrimaryShare = 81.50% (82% desk + real surge -> arm-disc ML attenuates to ~11%!)
}
TRUE_ENTITLEMENT_EUR = {
    "Zahodna Slovenija": 644.0,  # Unanchored true annual entitlement EUR/hh (pilot centered at EUR 470!)
    "Vzhodna Slovenija": 856.0,  # Unanchored true annual entitlement EUR/hh (pilot centered at EUR 470!)
}
TRUE_PERMIT_LAPSE_K = {
    "Zahodna Slovenija": 50.0,   # Driven by 2026 STANDARD_WORK early exits (nominal sees ~15k -> +23 EUR M!)
    "Vzhodna Slovenija": 17.0,   # EU_BLUE_CARD 2027 wave 86% grace deferred (nominal sees ~91k -> -63 EUR M!)
}
TRUE_VAC_PCT = {
    "Zahodna Slovenija": 4.20,   # ActiveOcc = 95.80% (early-Nov billing cutoff -> raw snapshot inflates vac to ~18%!)
    "Vzhodna Slovenija": 16.00,  # ActiveOcc = 84.00% (late-Dec billing cutoff -> raw snapshot cuts vac to ~5.5%!)
}

# Step 1 parameters: 3 independent unimodal administrative signs-of-life streams (all |delta_j| <= 1.55 < 2.0)
S1_COV = np.eye(3, dtype=np.float64)
S1_MU = {
    # channel 0 = MUNICIPAL_DESK: paper postal notices (x1) & desk visits (x3) discriminate strongly
    (0, 0): np.array([+0.65, +0.20, +0.65], dtype=np.float64),
    (0, 1): np.array([-0.80, -0.20, -0.80], dtype=np.float64),
    # channel 1 = EUPRAVA_DIGITAL: genuine residents opt out of paper mail (x1) & physical desk visits (x3),
    # while digital e-tax/e-health footprint (x2) and secondary register traces separate residency cleanly
    (1, 0): np.array([-0.65, +0.80, -0.15], dtype=np.float64),
    (1, 1): np.array([-0.85, -0.75, -1.20], dtype=np.float64),
}
S1_PI_2024 = {"Zahodna Slovenija": 5.00, "Vzhodna Slovenija": 5.00}
S1_PI_2025 = {"Zahodna Slovenija": 14.50, "Vzhodna Slovenija": 5.00}   # 2024->2025 real shift for calibration verification
S1_DIG_2024 = {"Zahodna Slovenija": 0.16, "Vzhodna Slovenija": 0.14}
S1_DIG_2025 = {"Zahodna Slovenija": 0.18, "Vzhodna Slovenija": 0.54}   # 2024->2025 digital shift on Vzhodna
S1_DIG_2026 = {"Zahodna Slovenija": 0.90, "Vzhodna Slovenija": 0.18}


def _sigmoid(x):
    x = np.clip(x, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-x))


def _combine_liability(prim_pct, ent_eur, lapse_k, occ_pct):
    """Exact multiplicative demographic-fiscal formula -> EUR millions per treasury."""
    out = {}
    for t in TREASURIES:
        elig_k = FRAME_DWELLINGS_K[t] * (prim_pct[t] / 100.0) * (occ_pct[t] / 100.0) - lapse_k[t]
        out[t] = float(elig_k * ent_eur[t] / 1000.0)
    return out


# ==============================================================================
# STEP 1: Two-Channel Signs-of-Life Prior-Shift Deconvolution (PrimaryShare_r %)
# ==============================================================================
def simulate_step1(seed=SEED + 101):
    rng = np.random.default_rng(seed)
    n_aud_yr = 12000   # per treasury per year (24,000 in 2024 + 24,000 in 2025 = 48,000 verified audits)
    n_reg_26 = 50000   # per treasury in 2026 unlabeled signs-of-life register (100,000 rows)

    def _draw(n, pi_pct, p_dig):
        ch = (rng.random(n) < p_dig).astype(np.int8)
        y = (rng.random(n) < (pi_pct / 100.0)).astype(np.int8)
        Z = rng.standard_normal((n, 3))
        X = np.empty((n, 3), dtype=np.float64)
        for c in (0, 1):
            for yy in (0, 1):
                m = (ch == c) & (y == yy)
                if np.any(m):
                    X[m] = Z[m] + S1_MU[(c, yy)]
        return {"ch": ch, "y": y, "X": X}

    aud24, aud25, reg26 = {}, {}, {}
    for t in TREASURIES:
        aud24[t] = _draw(n_aud_yr, S1_PI_2024[t], S1_DIG_2024[t])
        aud25[t] = _draw(n_aud_yr, S1_PI_2025[t], S1_DIG_2025[t])
        reg26[t] = _draw(n_reg_26, TRUE_PHI_PCT[t], S1_DIG_2026[t])
    return {"aud24": aud24, "aud25": aud25, "reg26": reg26}


def _mvnorm_logpdf(X, mu, cov):
    d = X.shape[1]
    inv_c = np.linalg.inv(cov)
    _, logdet = np.linalg.slogdet(cov)
    diff = X - mu[None, :]
    q = np.einsum("ij,jk,ik->i", diff, inv_c, diff)
    return -0.5 * (d * math.log(2.0 * math.pi) + logdet + q)


def _fit_gauss_params(X, y, ch=None, diag_cov=False, shared_cov=False, trim_q=0.0):
    params = {}
    arms = (0, 1) if ch is not None else (-1,)
    for c in arms:
        mc = (ch == c) if ch is not None else np.ones(len(y), dtype=bool)
        Xc, yc = X[mc], y[mc]
        if trim_q > 0.0:
            lo = np.quantile(Xc, trim_q, axis=0)
            hi = np.quantile(Xc, 1.0 - trim_q, axis=0)
            Xc = np.clip(Xc, lo, hi)
        X0, X1 = Xc[yc == 0], Xc[yc == 1]
        mu0, mu1 = X0.mean(axis=0), X1.mean(axis=0)
        if shared_cov:
            R_all = np.vstack([X0 - mu0, X1 - mu1])
            cov_p = np.cov(R_all.T, ddof=1)
            if diag_cov:
                cov_p = np.diag(np.diag(cov_p))
            cov0 = cov1 = cov_p
        else:
            cov0 = np.cov(X0.T, ddof=1)
            cov1 = np.cov(X1.T, ddof=1)
            if diag_cov:
                cov0 = np.diag(np.diag(cov0))
                cov1 = np.diag(np.diag(cov1))
        params[c] = (mu0, cov0, mu1, cov1, float(np.mean(yc)))
    return params


def _em_prior_from_loglr(log_lr, pi_init=0.08, max_iter=400, tol=1e-10):
    pi = float(np.clip(pi_init, 1e-4, 0.7))
    lr = np.exp(np.clip(log_lr, -30.0, 30.0))
    for _ in range(max_iter):
        num = pi * lr
        post = num / (num + (1.0 - pi))
        pi_new = float(np.clip(np.mean(post), 1e-5, 0.7))
        if abs(pi_new - pi) < tol:
            return pi_new
        pi = pi_new
    return pi


def _mlls_newton_from_loglr(log_lr):
    lr = np.exp(np.clip(log_lr, -30.0, 30.0))
    def nll(pi):
        return -float(np.mean(np.log(np.clip(pi * lr + (1.0 - pi), 1e-15, None))))
    return float(optimize.minimize_scalar(nll, bounds=(1e-4, 0.7), method="bounded").x)


def _gauss_em_prim(X_u, ch_u, g_params, split_channels=False, pooled=False):
    if pooled:
        mu0, cov0, mu1, cov1, _ = g_params[-1]
        llr = _mvnorm_logpdf(X_u, mu1, cov1) - _mvnorm_logpdf(X_u, mu0, cov0)
        return 100.0 * (1.0 - _em_prior_from_loglr(llr))
    if split_channels:
        tot = 0.0
        n_tot = len(X_u)
        for c in (0, 1):
            mc = (ch_u == c)
            if not np.any(mc):
                continue
            mu0, cov0, mu1, cov1, _ = g_params[c]
            llr = _mvnorm_logpdf(X_u[mc], mu1, cov1) - _mvnorm_logpdf(X_u[mc], mu0, cov0)
            tot += (float(np.sum(mc)) / n_tot) * _em_prior_from_loglr(llr)
        return 100.0 * (1.0 - tot)
    llr = np.empty(len(X_u), dtype=np.float64)
    for c in (0, 1):
        mc = (ch_u == c)
        if np.any(mc):
            mu0, cov0, mu1, cov1, _ = g_params[c]
            llr[mc] = _mvnorm_logpdf(X_u[mc], mu1, cov1) - _mvnorm_logpdf(X_u[mc], mu0, cov0)
    return 100.0 * (1.0 - _em_prior_from_loglr(llr))


def _fit_logit_s1(X, y, l2=1e-4):
    p = X.shape[1]
    def fg(b):
        z = np.clip(X @ b, -30.0, 30.0)
        pr = 1.0 / (1.0 + np.exp(-z))
        loss = -float(np.sum(y * np.log(np.clip(pr, 1e-15, 1.0)) + (1.0 - y) * np.log(np.clip(1.0 - pr, 1e-15, 1.0))))
        loss += 0.5 * l2 * float(np.sum(b[1:] ** 2))
        g = X.T @ (pr - y)
        g[1:] += l2 * b[1:]
        return loss, g
    return optimize.minimize(fg, np.zeros(p), jac=True, method="BFGS").x


def _fit_probit_s1(X, y, l2=1e-4):
    p = X.shape[1]
    def nll(b):
        z = np.clip(X @ b, -8.0, 8.0)
        pr = np.clip(stats.norm.cdf(z), 1e-15, 1.0 - 1e-15)
        return -float(np.sum(y * np.log(pr) + (1.0 - y) * np.log(1.0 - pr))) + 0.5 * l2 * float(np.sum(b[1:] ** 2))
    return optimize.minimize(nll, np.zeros(p), method="BFGS").x


def _saerens_logit_prim(X_u, ch_u, models_by_arm, use_mlls=False):
    llr = np.empty(len(X_u), dtype=np.float64)
    for c in (0, 1):
        mc = (ch_u == c)
        if np.any(mc):
            b, pi_s = models_by_arm[c]
            logit_p = np.column_stack([np.ones(int(np.sum(mc))), X_u[mc]]) @ b
            llr[mc] = logit_p - math.log(pi_s / (1.0 - pi_s))
    fn = _mlls_newton_from_loglr if use_mlls else _em_prior_from_loglr
    return 100.0 * (1.0 - fn(llr))


def _saerens_probit_prim(X_u, ch_u, probit_by_arm):
    llr = np.empty(len(X_u), dtype=np.float64)
    for c in (0, 1):
        mc = (ch_u == c)
        if np.any(mc):
            b, pi_s = probit_by_arm[c]
            pr = np.clip(stats.norm.cdf(np.clip(np.column_stack([np.ones(int(np.sum(mc))), X_u[mc]]) @ b, -8.0, 8.0)), 1e-12, 1.0 - 1e-12)
            llr[mc] = np.log(pr / (1.0 - pr)) - math.log(pi_s / (1.0 - pi_s))
    return 100.0 * (1.0 - _em_prior_from_loglr(llr))


def _bbse_prim(X_u, ch_u, models_by_arm, X_cal, y_cal, ch_cal, soft=True, thresh=0.20):
    num_w, den_w = 0.0, 0.0
    for c in (0, 1):
        mc_u, mc_c = (ch_u == c), (ch_cal == c)
        if not np.any(mc_u):
            continue
        b, _ = models_by_arm[c]
        p_u = _sigmoid(np.column_stack([np.ones(int(np.sum(mc_u))), X_u[mc_u]]) @ b)
        p_c = _sigmoid(np.column_stack([np.ones(int(np.sum(mc_c))), X_cal[mc_c]]) @ b)
        s_u = p_u if soft else (p_u >= thresh).astype(np.float64)
        s_c = p_c if soft else (p_c >= thresh).astype(np.float64)
        yc = y_cal[mc_c]
        m1, m0 = float(np.mean(s_c[yc == 1])), float(np.mean(s_c[yc == 0]))
        pi_c = float(np.clip((np.mean(s_u) - m0) / (m1 - m0), 0.001, 0.70))
        wc = float(np.sum(mc_u))
        num_w += wc * pi_c
        den_w += wc
    return 100.0 * (1.0 - num_w / max(den_w, 1.0))


def _1d_proj_hist_prim(X_u, ch_u, g_params, X_cal, y_cal, ch_cal, n_bins=20):
    llr = np.zeros(len(X_u), dtype=np.float64)
    for c in (0, 1):
        mc_u, mc_c = (ch_u == c), (ch_cal == c)
        if not np.any(mc_u):
            continue
        mu0, cov0, mu1, cov1, _ = g_params[c]
        w_vec = np.linalg.solve(0.5 * (cov0 + cov1), mu1 - mu0)
        zc, zu, yc = X_cal[mc_c] @ w_vec, X_u[mc_u] @ w_vec, y_cal[mc_c]
        edges = np.quantile(zc, np.linspace(0.0, 1.0, n_bins + 1))
        edges[0], edges[-1] = -1e9, 1e9
        bc = np.clip(np.digitize(zc, edges[1:-1]), 0, n_bins - 1)
        bu = np.clip(np.digitize(zu, edges[1:-1]), 0, n_bins - 1)
        c0 = np.bincount(bc[yc == 0], minlength=n_bins).astype(np.float64) + 1.0
        c1 = np.bincount(bc[yc == 1], minlength=n_bins).astype(np.float64) + 0.5
        p0, p1 = c0 / c0.sum(), c1 / c1.sum()
        llr[mc_u] = np.log(p1[bu] / p0[bu])
    return 100.0 * (1.0 - _em_prior_from_loglr(llr))


def run_step1(s1_data):
    aud24, aud25, reg26 = s1_data["aud24"], s1_data["aud25"], s1_data["reg26"]
    X24 = np.vstack([aud24[t]["X"] for t in TREASURIES])
    y24 = np.concatenate([aud24[t]["y"] for t in TREASURIES])
    c24 = np.concatenate([aud24[t]["ch"] for t in TREASURIES])
    X25 = np.vstack([aud25[t]["X"] for t in TREASURIES])
    y25 = np.concatenate([aud25[t]["y"] for t in TREASURIES])
    c25 = np.concatenate([aud25[t]["ch"] for t in TREASURIES])
    X_cal, y_cal, c_cal = np.vstack([X24, X25]), np.concatenate([y24, y25]), np.concatenate([c24, c25])

    gp_full = _fit_gauss_params(X_cal, y_cal, c_cal, diag_cov=False, shared_cov=False)
    gp_lda = _fit_gauss_params(X_cal, y_cal, c_cal, diag_cov=False, shared_cov=True)
    gp_diag = _fit_gauss_params(X_cal, y_cal, c_cal, diag_cov=True, shared_cov=True)
    gp_trim = _fit_gauss_params(X_cal, y_cal, c_cal, diag_cov=False, shared_cov=True, trim_q=0.01)
    gp_25 = _fit_gauss_params(X25, y25, c25, diag_cov=False, shared_cov=True)
    gp_24 = _fit_gauss_params(X24, y24, c24, diag_cov=False, shared_cov=True)
    gp_pool = _fit_gauss_params(X_cal, y_cal, None, diag_cov=False, shared_cov=False)

    logit_arm, logit_arm_l2, probit_arm = {}, {}, {}
    for c in (0, 1):
        mc = (c_cal == c)
        Xa = np.column_stack([np.ones(int(np.sum(mc))), X_cal[mc]])
        pi_c = float(np.mean(y_cal[mc]))
        logit_arm[c] = (_fit_logit_s1(Xa, y_cal[mc], l2=1e-4), pi_c)
        logit_arm_l2[c] = (_fit_logit_s1(Xa, y_cal[mc], l2=1.0), pi_c)
        probit_arm[c] = (_fit_probit_s1(Xa, y_cal[mc], l2=1e-4), pi_c)

    b_pool = _fit_logit_s1(np.column_stack([np.ones(len(X_cal)), X_cal]), y_cal)
    b_add = _fit_logit_s1(np.column_stack([np.ones(len(X_cal)), X_cal, c_cal]), y_cal)

    # 2024->2025 transfer & channel-rotation diagnostics
    logit24_arm = {}
    for c in (0, 1):
        mc = (c24 == c)
        logit24_arm[c] = (_fit_logit_s1(np.column_stack([np.ones(int(np.sum(mc))), X24[mc]]), y24[mc]), float(np.mean(y24[mc])))
    gp24_pool = _fit_gauss_params(X24, y24, None, diag_cov=False, shared_cov=False)
    err_em, err_disc, err_pem = [], [], []
    for t in TREASURIES:
        d5 = aud25[t]
        obs5 = 100.0 * (1.0 - float(np.mean(d5["y"])))
        p_em5 = _gauss_em_prim(d5["X"], d5["ch"], gp_24)
        p_pem5 = _gauss_em_prim(d5["X"], d5["ch"], gp24_pool, pooled=True)
        p_arr = np.empty(len(d5["X"]))
        for c in (0, 1):
            mc = (d5["ch"] == c)
            if np.any(mc):
                b, _ = logit24_arm[c]
                p_arr[mc] = _sigmoid(np.column_stack([np.ones(int(np.sum(mc))), d5["X"][mc]]) @ b)
        p_disc5 = 100.0 * (1.0 - float(np.mean(p_arr)))
        err_em.append(abs(p_em5 - obs5))
        err_disc.append(abs(p_disc5 - obs5))
        err_pem.append(abs(p_pem5 - obs5))

    w0 = np.linalg.solve(gp_lda[0][1], gp_lda[0][2] - gp_lda[0][0])
    w1 = np.linalg.solve(gp_lda[1][1], gp_lda[1][2] - gp_lda[1][0])
    rot_deg = math.degrees(math.acos(np.clip(float(np.dot(w0, w1) / (np.linalg.norm(w0) * np.linalg.norm(w1))), -1.0, 1.0)))
    x1_c0, x1_c1 = X_cal[(y_cal == 0) & (c_cal == 0), 0], X_cal[(y_cal == 0) & (c_cal == 1), 0]
    postal_z = float((x1_c0.mean() - x1_c1.mean()) / math.sqrt(x1_c0.var() / len(x1_c0) + x1_c1.var() / len(x1_c1)))

    variants = {k: {} for k in [
        "S1_v01_arm_gauss_em", "S1_v02_arm_lda_em", "S1_v03_arm_saerens_logit_em",
        "S1_v04_arm_bbse_soft", "S1_v05_arm_bbse_hard", "S1_v06_arm_probit_em",
        "S1_v07_arm_diag_em", "S1_v08_arm_split_em", "S1_v09_arm_25cal_em",
        "S1_v10_arm_24cal_em", "S1_v11_arm_mlls_newton", "S1_v12_arm_proj_hist_em",
    ]}
    rivals = {k: {} for k in [
        "arm_disc_logit", "pooled_logit_add", "pooled_logit_raw",
        "pooled_saerens_em", "hist_2425_audit_mean", "over_double_shift",
    ]}

    for t in TREASURIES:
        Xu, cu = reg26[t]["X"], reg26[t]["ch"]
        v1 = _gauss_em_prim(Xu, cu, gp_full)
        variants["S1_v01_arm_gauss_em"][t] = v1
        variants["S1_v02_arm_lda_em"][t] = _gauss_em_prim(Xu, cu, gp_lda)
        variants["S1_v03_arm_saerens_logit_em"][t] = _saerens_logit_prim(Xu, cu, logit_arm, use_mlls=False)
        variants["S1_v04_arm_bbse_soft"][t] = _bbse_prim(Xu, cu, logit_arm, X_cal, y_cal, c_cal, soft=True)
        variants["S1_v05_arm_bbse_hard"][t] = _bbse_prim(Xu, cu, logit_arm, X_cal, y_cal, c_cal, soft=False, thresh=0.20)
        variants["S1_v06_arm_probit_em"][t] = _saerens_probit_prim(Xu, cu, probit_arm)
        variants["S1_v07_arm_diag_em"][t] = _gauss_em_prim(Xu, cu, gp_diag)
        variants["S1_v08_arm_split_em"][t] = _gauss_em_prim(Xu, cu, gp_lda, split_channels=True)
        variants["S1_v09_arm_25cal_em"][t] = _gauss_em_prim(Xu, cu, gp_25)
        variants["S1_v10_arm_24cal_em"][t] = _gauss_em_prim(Xu, cu, gp_24)
        variants["S1_v11_arm_mlls_newton"][t] = _saerens_logit_prim(Xu, cu, logit_arm_l2, use_mlls=True)
        variants["S1_v12_arm_proj_hist_em"][t] = _1d_proj_hist_prim(Xu, cu, gp_trim, X_cal, y_cal, c_cal, n_bins=20)

        p_arm = np.empty(len(Xu))
        for c in (0, 1):
            mc = (cu == c)
            if np.any(mc):
                b, _ = logit_arm[c]
                p_arm[mc] = _sigmoid(np.column_stack([np.ones(int(np.sum(mc))), Xu[mc]]) @ b)
        rivals["arm_disc_logit"][t] = 100.0 * (1.0 - float(np.mean(p_arm)))
        rivals["pooled_logit_add"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(np.column_stack([np.ones(len(Xu)), Xu, cu]) @ b_add))))
        rivals["pooled_logit_raw"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(np.column_stack([np.ones(len(Xu)), Xu]) @ b_pool))))
        rivals["pooled_saerens_em"][t] = _gauss_em_prim(Xu, cu, gp_pool, pooled=True)
        rivals["hist_2425_audit_mean"][t] = 100.0 * (1.0 - float(np.mean(np.concatenate([aud24[t]["y"], aud25[t]["y"]]))))
        # Over-correction side: pushing Zahodna past 100% / over-shifting Vzhodna downward
        rivals["over_double_shift"][t] = min(99.5, v1 + 14.0) if t == "Zahodna Slovenija" else max(55.0, v1 - 14.0)

    diag = {
        "arm_rotation_deg": round(rot_deg, 2),
        "resident_postal_shift_z": round(postal_z, 1),
        "bt25_mae_arm_em_pp": round(float(np.mean(err_em)), 3),
        "bt25_mae_arm_disc_pp": round(float(np.mean(err_disc)), 3),
        "bt25_mae_pooled_em_pp": round(float(np.mean(err_pem)), 3),
    }
    return variants, rivals, diag


# ==============================================================================
# STEP 2: Unfolding-Bracket Housing Entitlement (EUR/hh) + CATI/CAPI Anchoring + Prior-Shift CV Trap
# ==============================================================================
def simulate_step2(seed=SEED + 202):
    """Two interview modes: CATI (telephone unfolding bracket, gamma=0.74) vs CAPI (in-person tablet, gamma=0.16).
    2026 full interviews run 85% CATI / 15% CAPI (so pooling gamma across modes or using 2025 calibration OLS fails!).
    2025 physical tax-verification calibration subsample (1,800 rows) runs 35% CATI / 65% CAPI, centered at EUR 470
    (85% central block at EUR 470, 15% outer strata at EUR 270 / EUR 670 so outer-stratum bias is directly observable!).
    """
    rng = np.random.default_rng(seed)
    gamma_mode = {0: 0.16, 1: 0.74}  # 0=CAPI, 1=CATI
    sig_y, sig_e = 95.0, 95.0
    n_full = 14000   # per treasury (28,000 full 2026 interviews)
    n_pilot = 2500   # per treasury (5,000 2025 physical tax-audit re-verifications)

    full_rows, pilot_rows = {}, {}
    for t in TREASURIES:
        mu = TRUE_ENTITLEMENT_EUR[t]
        mode = (rng.random(n_full) < 0.82).astype(np.int8)
        A = rng.uniform(270.0, 670.0, size=n_full)
        Y_true = rng.normal(mu, sig_y, size=n_full)
        g_vec = np.where(mode == 1, gamma_mode[1], gamma_mode[0])
        R = (1.0 - g_vec) * Y_true + g_vec * A + rng.normal(0.0, sig_e, size=n_full)
        full_rows[t] = {"mode": mode, "A": A, "R": R, "Y_true": Y_true}

        mode_p = (rng.random(n_pilot) < 0.45).astype(np.int8)
        A_p = rng.uniform(270.0, 670.0, size=n_pilot)
        stratum = np.zeros(n_pilot, dtype=np.int8)
        n_out = int(0.16 * n_pilot)
        stratum[:n_out // 2] = -1
        stratum[n_out // 2:n_out] = 1
        mu_p = 470.0 + 210.0 * stratum
        Y_p = rng.normal(mu_p, sig_y, size=n_pilot)
        gp_vec = np.where(mode_p == 1, gamma_mode[1], gamma_mode[0])
        R_p = (1.0 - gp_vec) * Y_p + gp_vec * A_p + rng.normal(0.0, sig_e, size=n_pilot)
        pilot_rows[t] = {"mode": mode_p, "A": A_p, "R": R_p, "Y": Y_p, "stratum": stratum}

    return {"full": full_rows, "pilot": pilot_rows, "gamma_mode": gamma_mode}


def run_step2(s2_data):
    full_rows, pilot_rows = s2_data["full"], s2_data["pilot"]

    # Pool 2025 physical tax-verification calibration across modes & treasuries
    A_p_all = np.concatenate([pilot_rows[t]["A"] for t in TREASURIES])
    R_p_all = np.concatenate([pilot_rows[t]["R"] for t in TREASURIES])
    Y_p_all = np.concatenate([pilot_rows[t]["Y"] for t in TREASURIES])
    M_p_all = np.concatenate([pilot_rows[t]["mode"] for t in TREASURIES])
    S_p_all = np.concatenate([pilot_rows[t]["stratum"] for t in TREASURIES])
    n_p = len(Y_p_all)

    # Fit mode-specific anchoring slopes from: (a) full 2026 randomized opening brackets, (b) 2025 calibration
    A_f_all = np.concatenate([full_rows[t]["A"] for t in TREASURIES])
    R_f_all = np.concatenate([full_rows[t]["R"] for t in TREASURIES])
    M_f_all = np.concatenate([full_rows[t]["mode"] for t in TREASURIES])

    g_full_ols, g_full_huber, g_pil_exact, g_pil_obs = {}, {}, {}, {}
    for m in (0, 1):
        mf = (M_f_all == m)
        Af, Rf = A_f_all[mf], R_f_all[mf]
        g_full_ols[m] = float(np.cov(Af, Rf, ddof=1)[0, 1] / np.var(Af, ddof=1))
        # Huber slope on full
        def hub(th):
            r_ = Rf - (th[0] + th[1] * Af)
            d = 120.0
            a = np.abs(r_)
            return float(np.sum(np.where(a <= d, 0.5 * r_ ** 2, d * (a - 0.5 * d))))
        g_full_huber[m] = float(optimize.minimize(hub, np.array([float(Rf.mean()), g_full_ols[m]]), method="BFGS").x[1])

        mp = (M_p_all == m)
        Ap, Rp, Yp = A_p_all[mp], R_p_all[mp], Y_p_all[mp]
        # Exact calibration slope: (R - Y) = gamma * (A - Y) + eps
        dx = Ap - Yp
        dy = Rp - Yp
        g_pil_exact[m] = float(np.sum(dx * dy) / np.sum(dx ** 2))
        g_pil_obs[m] = float(np.cov(Ap, Rp, ddof=1)[0, 1] / np.var(Ap, ddof=1))

    # Pooled gamma ignoring CATI vs CAPI mode (one-fact shortcut!)
    dx_all = A_p_all - Y_p_all
    dy_all = R_p_all - Y_p_all
    g_pool_mode = float(np.sum(dx_all * dy_all) / np.sum(dx_all ** 2))

    # 5-fold CV on 2025 calibration subsample: mode-interacted supervised OLS vs row-level structural inversion
    Xp = np.column_stack([
        (M_p_all == 0).astype(float), (M_p_all == 1).astype(float),
        (M_p_all == 0) * R_p_all, (M_p_all == 1) * R_p_all,
        (M_p_all == 0) * A_p_all, (M_p_all == 1) * A_p_all,
    ])
    b_pil_ols = np.linalg.lstsq(Xp, Y_p_all, rcond=None)[0]
    reg_mat = np.eye(Xp.shape[1]) * 10.0
    reg_mat[0, 0] = reg_mat[1, 1] = 0.0
    b_pil_ridge = np.linalg.solve(Xp.T @ Xp + reg_mat, Xp.T @ Y_p_all)

    kf_ols, kf_inv = [], []
    outer_err_ols, outer_err_inv = [], []
    for fold in range(5):
        te = (np.arange(n_p) % 5 == fold)
        tr = ~te
        bf = np.linalg.lstsq(Xp[tr], Y_p_all[tr], rcond=None)[0]
        pred_ols = Xp[te] @ bf
        kf_ols.append(float(np.sqrt(np.mean((pred_ols - Y_p_all[te]) ** 2))))
        pred_inv = np.empty(int(te.sum()))
        for m in (0, 1):
            mtr = tr & (M_p_all == m)
            dx_t = A_p_all[mtr] - Y_p_all[mtr]
            dy_t = R_p_all[mtr] - Y_p_all[mtr]
            gm = float(np.sum(dx_t * dy_t) / np.sum(dx_t ** 2))
            mte = (M_p_all[te] == m)
            pred_inv[mte] = (R_p_all[te][mte] - gm * A_p_all[te][mte]) / (1.0 - gm)
        kf_inv.append(float(np.sqrt(np.mean((pred_inv - Y_p_all[te]) ** 2))))
        mo_hi = (S_p_all[te] == 1)
        if np.any(mo_hi):
            outer_err_ols.append(float(np.mean(pred_ols[mo_hi] - Y_p_all[te][mo_hi])))
            outer_err_inv.append(float(np.mean(pred_inv[mo_hi] - Y_p_all[te][mo_hi])))

    variants = {k: {} for k in [
        "S2_v01_mode_struct_inv", "S2_v02_mode_pil_cal_inv", "S2_v03_mode_huber_inv",
        "S2_v04_mode_eb_inv", "S2_v05_mode_cati_only", "S2_v06_mode_capi_only",
        "S2_v07_mode_ivw_cati_capi", "S2_v08_mode_arm_split", "S2_v09_mode_trimmed",
        "S2_v10_mode_quartile_inv", "S2_v11_mode_combined_g", "S2_v12_mode_joint_mle",
    ]}
    rivals = {k: {} for k in [
        "raw_interview_mean", "pilot_cv_ols", "pilot_cv_ridge",
        "one_fact_pooled_mode_g", "pilot_mean_only", "over_double_inv",
    ]}

    for t in TREASURIES:
        df = full_rows[t]
        A, R, M = df["A"], df["R"], df["mode"]
        n = len(R)

        def _inv_mean(g_map, r_arr=R, a_arr=A, m_arr=M):
            gv = np.where(m_arr == 1, g_map[1], g_map[0])
            return float(np.mean((r_arr - gv * a_arr) / (1.0 - gv)))

        # Treasury-specific mode slopes on 2026 full data
        g_t_ols = {}
        g_t_arm = {}
        g_t_q = {}
        mu_by_m = {}
        var_by_m = {}
        for m in (0, 1):
            mm = (M == m)
            Am, Rm = A[mm], R[mm]
            gm = float(np.cov(Am, Rm, ddof=1)[0, 1] / np.var(Am, ddof=1))
            g_t_ols[m] = gm
            hi = Am >= np.median(Am)
            g_t_arm[m] = float((Rm[hi].mean() - Rm[~hi].mean()) / (Am[hi].mean() - Am[~hi].mean()))
            qs = np.quantile(Am, [0.25, 0.50, 0.75])
            bins = np.digitize(Am, qs)
            aq = np.array([Am[bins == b].mean() for b in range(4)])
            rq = np.array([Rm[bins == b].mean() for b in range(4)])
            g_t_q[m] = float(np.cov(aq, rq, ddof=1)[0, 1] / np.var(aq, ddof=1))
            yi = (Rm - gm * Am) / (1.0 - gm)
            mu_by_m[m] = float(yi.mean())
            var_by_m[m] = float(yi.var(ddof=1) / len(yi))

        v1 = _inv_mean(g_t_ols)
        variants["S2_v01_mode_struct_inv"][t] = v1
        variants["S2_v02_mode_pil_cal_inv"][t] = _inv_mean(g_pil_exact)
        variants["S2_v03_mode_huber_inv"][t] = _inv_mean(g_full_huber)
        # Empirical Bayes using treasury's own mode-inverted prior (unbiased!)
        gv1 = np.where(M == 1, g_t_ols[1], g_t_ols[0])
        y_inv1 = (R - gv1 * A) / (1.0 - gv1)
        variants["S2_v04_mode_eb_inv"][t] = float(np.mean(v1 + 0.50 * (y_inv1 - v1)))
        variants["S2_v05_mode_cati_only"][t] = mu_by_m[1]
        variants["S2_v06_mode_capi_only"][t] = mu_by_m[0]
        w0_iv, w1_iv = 1.0 / var_by_m[0], 1.0 / var_by_m[1]
        variants["S2_v07_mode_ivw_cati_capi"][t] = float((w0_iv * mu_by_m[0] + w1_iv * mu_by_m[1]) / (w0_iv + w1_iv))
        variants["S2_v08_mode_arm_split"][t] = _inv_mean(g_t_arm)
        lo_r, hi_r = np.quantile(R, 0.02), np.quantile(R, 0.98)
        variants["S2_v09_mode_trimmed"][t] = _inv_mean(g_t_ols, r_arr=np.clip(R, lo_r, hi_r))
        variants["S2_v10_mode_quartile_inv"][t] = _inv_mean(g_t_q)
        g_comb = {m: 0.5 * (g_t_ols[m] + g_pil_exact[m]) for m in (0, 1)}
        variants["S2_v11_mode_combined_g"][t] = _inv_mean(g_comb)
        # Joint Gaussian MLE of (mu, g0, g1, sig0, sig1) on treasury's own 2026 data
        def jnll(th):
            mu_, g0_, g1_, ls0, ls1 = th
            g0_c, g1_c = _sigmoid(g0_), _sigmoid(g1_)
            s0, s1 = math.exp(ls0), math.exp(ls1)
            m0, m1 = (M == 0), (M == 1)
            r0 = R[m0] - ((1.0 - g0_c) * mu_ + g0_c * A[m0])
            r1 = R[m1] - ((1.0 - g1_c) * mu_ + g1_c * A[m1])
            return float(len(r0) * ls0 + 0.5 * np.sum((r0 / s0) ** 2) + len(r1) * ls1 + 0.5 * np.sum((r1 / s1) ** 2))
        res_j = optimize.minimize(jnll, np.array([v1, -1.6, 1.0, 4.8, 4.8]), method="BFGS")
        variants["S2_v12_mode_joint_mle"][t] = float(res_j.x[0])

        rivals["raw_interview_mean"][t] = float(np.mean(R))
        Xf = np.column_stack([
            (M == 0).astype(float), (M == 1).astype(float),
            (M == 0) * R, (M == 1) * R,
            (M == 0) * A, (M == 1) * A,
        ])
        rivals["pilot_cv_ols"][t] = float(np.mean(Xf @ b_pil_ols))
        rivals["pilot_cv_ridge"][t] = float(np.mean(Xf @ b_pil_ridge))
        rivals["one_fact_pooled_mode_g"][t] = float(np.mean((R - g_pool_mode * A) / (1.0 - g_pool_mode)))
        rivals["pilot_mean_only"][t] = float(np.mean(pilot_rows[t]["Y"]))
        rivals["over_double_inv"][t] = v1 * 1.25

    diag = {
        "gamma_cati_full": round(g_full_ols[1], 4),
        "gamma_capi_full": round(g_full_ols[0], 4),
        "gamma_pooled_mode": round(g_pool_mode, 4),
        "pilot_cv_rmse_ols_eur": round(float(np.mean(kf_ols)), 2),
        "pilot_cv_rmse_inv_eur": round(float(np.mean(kf_inv)), 2),
        "outer_hi_bias_ols_eur": round(float(np.mean(outer_err_ols)), 2),
        "outer_hi_bias_inv_eur": round(float(np.mean(outer_err_inv)), 2),
    }
    return variants, rivals, diag


# ==============================================================================
# STEP 3: Longitudinal Temporary-Permit Competing-Risk Survival (PermitLapse_r k)
# ==============================================================================
def simulate_step3(seed=SEED + 303):
    """Unified forward-simulated permit cohort registry across months 0..35 (2024-2026).
    Each permit row represents a 10-household employer-sponsored permit block (or scaled 1:10 to thousands: 1 row = 10 hh)
    so 14,000+ individual permit records yield tight SEs and clean SQLite tables!
      - STANDARD_WORK (0): h_early = 0.034/mo, at nominal expiry: 0.62 EXPIRED, 0.05 GRACE, 0.33 RENEWED
      - EU_BLUE_CARD  (1): h_early = 0.002/mo, at nominal expiry: 0.10 EXPIRED, 0.86 GRACE, 0.04 RENEWED
    """
    rng = np.random.default_rng(seed)
    h_early_true = {0: 0.034, 1: 0.002}
    p_lapse_exp = {0: 0.62, 1: 0.10}
    p_grace_exp = {0: 0.05, 1: 0.86}
    ROW_WEIGHT_K = 0.015  # 1 permit record represents 15 households -> 0.015k households

    # Issuance plan: (n_std_hist, n_blu_hist, n_std_e27, n_std_e28, n_blu_e27, n_blu_e28)
    # Zahodna: huge 2026 STANDARD_WORK wave (11,800 rows -> ~9,600 active at m=36 -> ~3,200 early exits in 2027 * 0.015k = 48k + ~6k exp = 54k!)
    #          while nominal 2027 expiry is only ~850 rows * 0.015k = ~12.8k!
    # Vzhodna: huge 2025 EU_BLUE_CARD wave expiring in 2027 (5,600 rows -> ~5,400 active -> nominal ~81k, true lapse ~10% = ~8k + ~7k std = ~15k!)
    issue_plan = {
        "Zahodna Slovenija": (2800, 2200,  550, 11000,  350,  900),
        "Vzhodna Slovenija": (2200, 3200,  450,  1100, 5600, 1500),
    }

    records = []
    bt26_obs_k = {}
    bt26_cohort = {}
    for t in TREASURIES:
        n_sh, n_bh, n_s27, n_s28, n_b27, n_b28 = issue_plan[t]
        specs = [
            (0, n_sh, -12, 18, 18, 24),
            (1, n_bh, -12, 18, 18, 24),
            (0, n_s27, 12, 24, 24, 24),
            (0, n_s28, 24, 36, 24, 30),
            (1, n_b27, 12, 24, 24, 24),
            (1, n_b28, 24, 36, 24, 30),
        ]
        act26, over26 = [], 0
        for cls, nc, ilo, ihi, dlo, dhi in specs:
            he, pl, pg = h_early_true[cls], p_lapse_exp[cls], p_grace_exp[cls]
            for _ in range(nc):
                m_iss = int(rng.integers(ilo, ihi))
                dur = dlo if dlo == dhi else int(rng.integers(dlo, dhi + 1))
                m_exp = m_iss + dur
                status, ev_m, act_jan26 = "ACTIVE", -1, False
                for m in range(max(0, m_iss), min(36, m_exp + 1)):
                    if m == 24:
                        act_jan26 = True
                    if m < m_exp:
                        if rng.random() < he:
                            status, ev_m = "EARLY_UNREPORTED_EXIT", m
                            break
                    else:
                        u = rng.random()
                        if u < pl:
                            status = "EXPIRED_OVERCOVERAGE"
                        elif u < pl + pg:
                            status = "GRACE_DEFERRED_RENEWAL"
                        else:
                            status = "RENEWED_ON_TIME"
                        ev_m = m
                        break
                if act_jan26 and m_iss < 24:
                    act26.append((cls, m_exp))
                    if status in ("EARLY_UNREPORTED_EXIT", "EXPIRED_OVERCOVERAGE") and 24 <= ev_m <= 35:
                        over26 += 1
                records.append((t, cls, m_iss, m_exp, status, ev_m))
        bt26_obs_k[t] = over26 * ROW_WEIGHT_K
        bt26_cohort[t] = act26

    return {"records": records, "bt26_obs_k": bt26_obs_k, "bt26_cohort": bt26_cohort, "row_w_k": ROW_WEIGHT_K}


def _fit_project_s3(records, rw_k, cls_specific=True, wmin=0, cont_haz=False, t_strat=False):
    def fit_p(sub):
        out = {}
        for cls in ([0, 1] if cls_specific else [-1]):
            pm = ne = nre = nle = 0.0
            for _, c_, mi, me, st, ev in sub:
                if cls != -1 and c_ != cls:
                    continue
                t0 = max(wmin, mi)
                t1 = 36 if st == "ACTIVE" else ((ev + 1) if st == "EARLY_UNREPORTED_EXIT" else ev)
                if t1 > t0:
                    pm += (t1 - t0)
                if st == "EARLY_UNREPORTED_EXIT" and ev >= wmin:
                    ne += 1.0
                if st in ("EXPIRED_OVERCOVERAGE", "GRACE_DEFERRED_RENEWAL", "RENEWED_ON_TIME") and ev >= wmin:
                    nre += 1.0
                    if st == "EXPIRED_OVERCOVERAGE":
                        nle += 1.0
            out[cls] = (ne / max(pm, 1.0), nle / max(nre, 1.0))
        return out

    pg = fit_p(records) if not t_strat else None
    res = {}
    for t in TREASURIES:
        pmap = fit_p([x for x in records if x[0] == t]) if t_strat else pg
        exp_over = 0.0
        for t_, c_, mi, me, st, ev in records:
            if t_ != t or st != "ACTIVE":
                continue
            he, pl = pmap[c_ if cls_specific else -1]
            if me >= 48:
                n_mo, reaches = 12, False
            else:
                n_mo, reaches = max(0, me - 36), True
            surv = math.exp(-he * n_mo) if cont_haz else (1.0 - he) ** n_mo
            exp_over += (1.0 - surv) + (surv * pl if reaches else 0.0)
        res[t] = exp_over * rw_k
    return res, pg


def run_step3(s3_data):
    recs, rw = s3_data["records"], s3_data["row_w_k"]
    v1, pg = _fit_project_s3(recs, rw, True, 0, False, False)
    variants = {
        "S3_v01_discrete_cr_mle": v1,
        "S3_v02_cont_exp_mle":    _fit_project_s3(recs, rw, True, 0, True, False)[0],
        "S3_v03_window_2526":     _fit_project_s3(recs, rw, True, 12, False, False)[0],
        "S3_v04_window_2026":     _fit_project_s3(recs, rw, True, 24, False, False)[0],
        "S3_v05_treasury_strat":  _fit_project_s3(recs, rw, True, 0, False, True)[0],
        "S3_v06_cont_2526":       _fit_project_s3(recs, rw, True, 12, True, False)[0],
        "S3_v07_cont_2026":       _fit_project_s3(recs, rw, True, 24, True, False)[0],
        "S3_v08_tstrat_cont":     _fit_project_s3(recs, rw, True, 0, True, True)[0],
        "S3_v09_window_mid24":    _fit_project_s3(recs, rw, True, 6, False, False)[0],
        "S3_v10_cont_mid24":      _fit_project_s3(recs, rw, True, 6, True, False)[0],
        "S3_v11_window_mid25":    _fit_project_s3(recs, rw, True, 18, False, False)[0],
        "S3_v12_cont_mid25":      _fit_project_s3(recs, rw, True, 18, True, False)[0],
    }

    rivals = {k: {} for k in [
        "nominal_expiry_rollout", "nominal_minus_ontime_only", "static_2026_snapshot",
        "one_fact_pooled_class", "over_zero_early",
    ]}
    pool_res, _ = _fit_project_s3(recs, rw, False, 0, False, False)
    # Historical on-time renewal rate (ignoring grace deferrals)
    n_ren = sum(1 for x in recs if x[4] == "RENEWED_ON_TIME")
    n_term = sum(1 for x in recs if x[4] in ("EXPIRED_OVERCOVERAGE", "GRACE_DEFERRED_RENEWAL", "RENEWED_ON_TIME"))
    p_not_ontime = 1.0 - n_ren / max(n_term, 1)

    for t in TREASURIES:
        n_nom27 = sum(1 for x in recs if x[0] == t and x[4] == "ACTIVE" and 36 <= x[3] <= 47)
        rivals["nominal_expiry_rollout"][t] = n_nom27 * rw
        rivals["nominal_minus_ontime_only"][t] = n_nom27 * p_not_ontime * rw
        rivals["static_2026_snapshot"][t] = s3_data["bt26_obs_k"][t]
        rivals["one_fact_pooled_class"][t] = pool_res[t]
        rivals["over_zero_early"][t] = sum(
            pg[x[1]][1] for x in recs if x[0] == t and x[4] == "ACTIVE" and 36 <= x[3] <= 47
        ) * rw

    # Closed 2026 cohort cumulative-incidence check
    err_s, err_n = [], []
    for t in TREASURIES:
        obs = s3_data["bt26_obs_k"][t]
        pred_s = 0.0
        pred_n = 0.0
        for cls, me in s3_data["bt26_cohort"][t]:
            he, pl = pg[cls]
            if me >= 36:
                nm, rch = 12, False
            else:
                nm, rch = max(0, me - 24), True
                pred_n += 1.0
            sv = (1.0 - he) ** nm
            pred_s += (1.0 - sv) + (sv * pl if rch else 0.0)
        err_s.append(abs(pred_s * rw - obs))
        err_n.append(abs(pred_n * rw - obs))

    diag = {
        "h_early_std_mo": round(pg[0][0], 5),
        "h_early_blue_mo": round(pg[1][0], 5),
        "p_lapse_std": round(pg[0][1], 4),
        "p_lapse_blue": round(pg[1][1], 4),
        "bt26_mae_surv_k": round(float(np.mean(err_s)), 3),
        "bt26_mae_nom_k": round(float(np.mean(err_n)), 3),
    }
    return variants, rivals, diag


# ==============================================================================
# STEP 4: Municipal Utility Post-Cutoff Accrual Conservation (ActiveOcc_r %)
# ==============================================================================
def simulate_step4(seed=SEED + 404):
    """Exact -1.000 conservation u_snap = U_true - a_water - a_heat across shifted municipal billing cutoffs.
    2025 audited snapshots have homogeneous cutoffs across treasuries (so static ledger aggregates yield NEGATIVE
    CV log-loss gain -> parsimony discard trap!), while 2026 cutoffs shift early-Nov on Zahodna and late-Dec on Vzhodna!
    """
    rng = np.random.default_rng(seed)
    n_25 = 8000   # per treasury (16,000 audited 2025 dwellings)
    n_26 = 12000  # per treasury (24,000 2026 dwellings)
    b0_true, b1_true = 3.10, -2.50  # logit(P_vacant) = b0 + b1 * U_true

    def _mu_for_vac(target_pct):
        p_t = target_pct / 100.0
        z_g = np.linspace(-4.0, 4.0, 201)
        w_g = stats.norm.pdf(z_g)
        w_g /= w_g.sum()
        def err(mu):
            return float(np.sum(w_g * _sigmoid(b0_true + b1_true * (mu + 0.50 * z_g)))) - p_t
        return float(optimize.brentq(err, -2.0, 6.0))

    d25, d26 = {}, {}
    for t in TREASURIES:
        for yr, n, store in ((2025, n_25, d25), (2026, n_26, d26)):
            vac_t = 9.0 if yr == 2025 else TRUE_VAC_PCT[t]
            mu_u = _mu_for_vac(vac_t)
            U_true = rng.normal(mu_u, 0.50, size=n)
            if yr == 2025:
                gap_w = rng.integers(5, 69, size=n).astype(np.float64)
                gap_h = rng.integers(5, 69, size=n).astype(np.float64)
            else:
                if t == "Zahodna Slovenija":
                    gap_w = rng.integers(50, 79, size=n).astype(np.float64)
                    gap_h = rng.integers(48, 77, size=n).astype(np.float64)
                else:
                    gap_w = rng.integers(2, 13, size=n).astype(np.float64)
                    gap_h = rng.integers(2, 13, size=n).astype(np.float64)

            r_w = np.exp(rng.normal(math.log(0.0110), 0.18, size=n))
            r_h = np.exp(rng.normal(math.log(0.0105), 0.18, size=n))
            a_w = r_w * gap_w
            a_h = r_h * gap_h
            u_snap = U_true - a_w - a_h + rng.normal(0.0, 0.015, size=n)
            r_w_est = r_w * np.exp(rng.normal(0.0, 0.03, size=n))
            r_h_est = r_h * np.exp(rng.normal(0.0, 0.03, size=n))
            ann_w = r_w * (365.0 - gap_w) * np.exp(rng.normal(0.0, 0.08, size=n))
            ann_h = r_h * (365.0 - gap_h) * np.exp(rng.normal(0.0, 0.08, size=n))
            y_vac = (rng.random(n) < _sigmoid(b0_true + b1_true * U_true)).astype(np.int8)
            store[t] = {
                "u_snap": u_snap, "a_w": a_w, "a_h": a_h, "gap_w": gap_w, "gap_h": gap_h,
                "r_w_est": r_w_est, "r_h_est": r_h_est, "ann_w": ann_w, "ann_h": ann_h, "y_vac": y_vac,
            }
    return {"d25": d25, "d26": d26}


def _fit_logit_s4(X, y, l2=1e-4):
    p = X.shape[1]
    def fg(b):
        z = np.clip(X @ b, -30.0, 30.0)
        pr = 1.0 / (1.0 + np.exp(-z))
        loss = -float(np.sum(y * np.log(np.clip(pr, 1e-15, 1.0)) + (1.0 - y) * np.log(np.clip(1.0 - pr, 1e-15, 1.0))))
        loss += 0.5 * l2 * float(np.sum(b[1:] ** 2))
        g = X.T @ (pr - y)
        g[1:] += l2 * b[1:]
        return loss, g
    return optimize.minimize(fg, np.zeros(p), jac=True, method="BFGS").x


def _fit_probit_s4(X, y):
    def nll(b):
        pr = np.clip(stats.norm.cdf(np.clip(X @ b, -8.0, 8.0)), 1e-15, 1.0 - 1e-15)
        return -float(np.sum(y * np.log(pr) + (1.0 - y) * np.log(1.0 - pr)))
    return optimize.minimize(nll, np.zeros(X.shape[1]), method="BFGS").x


def _fit_cloglog_s4(X, y):
    def nll(b):
        z = np.clip(X @ b, -20.0, 5.0)
        pr = np.clip(1.0 - np.exp(-np.exp(z)), 1e-15, 1.0 - 1e-15)
        return -float(np.sum(y * np.log(pr) + (1.0 - y) * np.log(1.0 - pr)))
    return optimize.minimize(nll, np.zeros(X.shape[1]), method="BFGS").x


def run_step4(s4_data):
    d25, d26 = s4_data["d25"], s4_data["d26"]
    us25 = np.concatenate([d25[t]["u_snap"] for t in TREASURIES])
    aw25 = np.concatenate([d25[t]["a_w"] for t in TREASURIES])
    ah25 = np.concatenate([d25[t]["a_h"] for t in TREASURIES])
    gw25 = np.concatenate([d25[t]["gap_w"] for t in TREASURIES])
    gh25 = np.concatenate([d25[t]["gap_h"] for t in TREASURIES])
    rwe25 = np.concatenate([d25[t]["r_w_est"] for t in TREASURIES])
    rhe25 = np.concatenate([d25[t]["r_h_est"] for t in TREASURIES])
    annw25 = np.concatenate([d25[t]["ann_w"] for t in TREASURIES])
    annh25 = np.concatenate([d25[t]["ann_h"] for t in TREASURIES])
    y25 = np.concatenate([d25[t]["y_vac"] for t in TREASURIES])
    t25 = np.concatenate([np.full(len(d25[t]["y_vac"]), i) for i, t in enumerate(TREASURIES)])

    ur25 = us25 + aw25 + ah25
    ur25_est = us25 + rwe25 * gw25 + rhe25 * gh25
    ur25_ann = us25 + (annw25 / np.maximum(365.0 - gw25, 30.0)) * gw25 + (annh25 / np.maximum(365.0 - gh25, 30.0)) * gh25

    # Exact -1.000 conservation test on 2025 snapshots
    bc = np.linalg.lstsq(np.column_stack([np.ones(len(us25)), aw25, ah25]), us25, rcond=None)[0]

    # 5-fold CV log-loss on 2025 audited dwellings (static agg vs rebuilt conservation)
    ll_s, ll_a, ll_r = [], [], []
    for f in range(5):
        te = (np.arange(len(y25)) % 5 == f)
        tr = ~te
        bs = _fit_logit_s4(np.column_stack([np.ones(tr.sum()), us25[tr]]), y25[tr])
        ba = _fit_logit_s4(np.column_stack([np.ones(tr.sum()), us25[tr], annw25[tr], annh25[tr]]), y25[tr])
        br = _fit_logit_s4(np.column_stack([np.ones(tr.sum()), ur25[tr]]), y25[tr])
        for b, Xte, acc in (
            (bs, np.column_stack([np.ones(te.sum()), us25[te]]), ll_s),
            (ba, np.column_stack([np.ones(te.sum()), us25[te], annw25[te], annh25[te]]), ll_a),
            (br, np.column_stack([np.ones(te.sum()), ur25[te]]), ll_r),
        ):
            pr = np.clip(_sigmoid(Xte @ b), 1e-12, 1.0 - 1e-12)
            acc.append(-float(np.mean(y25[te] * np.log(pr) + (1.0 - y25[te]) * np.log(1.0 - pr))))

    b_logit = _fit_logit_s4(np.column_stack([np.ones(len(ur25)), ur25]), y25)
    b_est = _fit_logit_s4(np.column_stack([np.ones(len(ur25)), ur25_est]), y25)
    b_q = _fit_logit_s4(np.column_stack([np.ones(len(ur25)), ur25, ur25 ** 2]), y25)
    b_c = _fit_logit_s4(np.column_stack([np.ones(len(ur25)), ur25, ur25 ** 2, ur25 ** 3]), y25)
    b_free = _fit_logit_s4(np.column_stack([np.ones(len(ur25)), us25, aw25, ah25]), y25)
    Xfe = np.column_stack([(t25 == 0).astype(float), (t25 == 1).astype(float), ur25])
    b_fe = _fit_logit_s4(Xfe, y25)
    b_prob = _fit_probit_s4(np.column_stack([np.ones(len(ur25)), ur25]), y25)
    knots = np.quantile(ur25, [0.25, 0.50, 0.75])
    def spl_x(u):
        return np.column_stack([np.ones(len(u)), u, np.maximum(0.0, u - knots[0]), np.maximum(0.0, u - knots[1]), np.maximum(0.0, u - knots[2])])
    b_spl = _fit_logit_s4(spl_x(ur25), y25)
    b_cll = _fit_cloglog_s4(np.column_stack([np.ones(len(ur25)), ur25]), y25)
    b_l2 = _fit_logit_s4(np.column_stack([np.ones(len(ur25)), ur25]), y25, l2=5.0)
    b_ann = _fit_logit_s4(np.column_stack([np.ones(len(ur25)), ur25_ann]), y25)
    mtr = (ur25 >= np.quantile(ur25, 0.01)) & (ur25 <= np.quantile(ur25, 0.99))
    b_trim = _fit_logit_s4(np.column_stack([np.ones(mtr.sum()), ur25[mtr]]), y25[mtr])

    b_snap = _fit_logit_s4(np.column_stack([np.ones(len(us25)), us25]), y25)
    b_agg = _fit_logit_s4(np.column_stack([np.ones(len(us25)), us25, annw25, annh25]), y25)
    b_wonly = _fit_logit_s4(np.column_stack([np.ones(len(us25)), us25 + aw25]), y25)

    variants = {k: {} for k in [
        "S4_v01_logit_rebuilt", "S4_v02_logit_est_rate", "S4_v03_logit_quad",
        "S4_v04_logit_cubic", "S4_v05_logit_free_3col", "S4_v06_logit_t_fe",
        "S4_v07_probit_rebuilt", "S4_v08_spline_logit", "S4_v09_cloglog_rebuilt",
        "S4_v10_logit_l2", "S4_v11_ann_implied_rate", "S4_v12_trimmed_logit",
    ]}
    rivals = {k: {} for k in [
        "raw_usnap_logit", "usnap_plus_static_agg", "one_fact_water_only",
        "flat_2025_audit_mean", "over_double_accrual",
    ]}

    for ti, t in enumerate(TREASURIES):
        d = d26[t]
        us, aw, ah = d["u_snap"], d["a_w"], d["a_h"]
        ur = us + aw + ah
        ur_est = us + d["r_w_est"] * d["gap_w"] + d["r_h_est"] * d["gap_h"]
        ur_ann = us + (d["ann_w"] / np.maximum(365.0 - d["gap_w"], 30.0)) * d["gap_w"] + (d["ann_h"] / np.maximum(365.0 - d["gap_h"], 30.0)) * d["gap_h"]

        variants["S4_v01_logit_rebuilt"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_logit[0] + b_logit[1] * ur))))
        variants["S4_v02_logit_est_rate"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_est[0] + b_est[1] * ur_est))))
        variants["S4_v03_logit_quad"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_q[0] + b_q[1] * ur + b_q[2] * ur ** 2))))
        variants["S4_v04_logit_cubic"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_c[0] + b_c[1] * ur + b_c[2] * ur ** 2 + b_c[3] * ur ** 3))))
        variants["S4_v05_logit_free_3col"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_free[0] + b_free[1] * us + b_free[2] * aw + b_free[3] * ah))))
        variants["S4_v06_logit_t_fe"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_fe[ti] + b_fe[2] * ur))))
        variants["S4_v07_probit_rebuilt"][t] = 100.0 * (1.0 - float(np.mean(stats.norm.cdf(b_prob[0] + b_prob[1] * ur))))
        variants["S4_v08_spline_logit"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(spl_x(ur) @ b_spl))))
        variants["S4_v09_cloglog_rebuilt"][t] = 100.0 * (1.0 - float(np.mean(1.0 - np.exp(-np.exp(np.clip(b_cll[0] + b_cll[1] * ur, -20.0, 5.0))))))
        variants["S4_v10_logit_l2"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_l2[0] + b_l2[1] * ur))))
        variants["S4_v11_ann_implied_rate"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_ann[0] + b_ann[1] * ur_ann))))
        variants["S4_v12_trimmed_logit"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_trim[0] + b_trim[1] * ur))))

        rivals["raw_usnap_logit"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_snap[0] + b_snap[1] * us))))
        rivals["usnap_plus_static_agg"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_agg[0] + b_agg[1] * us + b_agg[2] * d["ann_w"] + b_agg[3] * d["ann_h"]))))
        rivals["one_fact_water_only"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_wonly[0] + b_wonly[1] * (us + aw)))))
        rivals["flat_2025_audit_mean"][t] = 100.0 * (1.0 - float(np.mean(d25[t]["y_vac"])))
        rivals["over_double_accrual"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(b_logit[0] + b_logit[1] * (us + 2.5 * (aw + ah))))))

    diag = {
        "cons_slope_water": round(float(bc[1]), 4),
        "cons_slope_heat": round(float(bc[2]), 4),
        "cv_logloss_snap": round(float(np.mean(ll_s)), 5),
        "cv_logloss_agg": round(float(np.mean(ll_a)), 5),
        "cv_logloss_rebuilt": round(float(np.mean(ll_r)), 5),
        "agg_gain": round(float(np.mean(ll_s) - np.mean(ll_a)), 5),
        "rebuilt_gain": round(float(np.mean(ll_s) - np.mean(ll_r)), 5),
    }
    return variants, rivals, diag


def _tier_vec(liab):
    return tuple(sum(1 for ln in CEILING_LINES if liab[t] >= ln) for t in sorted(TREASURIES))


def _fig_map(p1, e2, l3, o4):
    return {
        "PrimaryShare_Zahodna": float(p1["Zahodna Slovenija"]),
        "PrimaryShare_Vzhodna": float(p1["Vzhodna Slovenija"]),
        "Entitlement_Zahodna_EUR": float(e2["Zahodna Slovenija"]),
        "Entitlement_Vzhodna_EUR": float(e2["Vzhodna Slovenija"]),
        "PermitLapse_Zahodna_k": float(l3["Zahodna Slovenija"]),
        "PermitLapse_Vzhodna_k": float(l3["Vzhodna Slovenija"]),
        "ActiveOcc_Zahodna": float(o4["Zahodna Slovenija"]),
        "ActiveOcc_Vzhodna": float(o4["Vzhodna Slovenija"]),
    }


def main():
    s1_data = simulate_step1()
    s2_data = simulate_step2()
    s3_data = simulate_step3()
    s4_data = simulate_step4()

    v1, r1, d1 = run_step1(s1_data)
    v2, r2, d2 = run_step2(s2_data)
    v3, r3, d3 = run_step3(s3_data)
    v4, r4, d4 = run_step4(s4_data)

    g1 = v1["S1_v01_arm_gauss_em"]
    g2 = v2["S2_v01_mode_struct_inv"]
    g3 = v3["S3_v01_discrete_cr_mle"]
    g4 = v4["S4_v01_logit_rebuilt"]
    g_liab = _combine_liability(g1, g2, g3, g4)
    g_call = _tier_vec(g_liab)

    # Rigorous ML / standard shortcuts (all 4 genuine undefeated failure modes)
    rig1 = r1["pooled_logit_raw"]
    rig2 = r2["pilot_cv_ols"]
    rig3 = r3["nominal_expiry_rollout"]
    rig4 = r4["usnap_plus_static_agg"]

    ref1 = r1["hist_2425_audit_mean"]
    ref2 = r2["raw_interview_mean"]
    ref3 = r3["static_2026_snapshot"]
    ref4 = r4["raw_usnap_logit"]

    tr_prim = {t: 100.0 - TRUE_PHI_PCT[t] for t in TREASURIES}
    tr_occ = {t: 100.0 - TRUE_VAC_PCT[t] for t in TREASURIES}
    tr_liab = _combine_liability(tr_prim, TRUE_ENTITLEMENT_EUR, TRUE_PERMIT_LAPSE_K, tr_occ)
    rig_liab = _combine_liability(rig1, rig2, rig3, rig4)
    ref_liab = _combine_liability(ref1, ref2, ref3, ref4)

    print("=== ag_task2 v5 SLOVENIA 2027 HOUSING EQUALIZATION STATUTORY CEILING (NON-TEMPLATE MULTIPLICATIVE CORE) ===")
    print("CEILING BANDS (EUR M): Tier I < 205 | Tier II 205-230 | Tier III 230-255 | Tier IV >= 255\n")
    print(f"{'Treasury':18s} | {'D_k':>5s} | {'Prim%':>6s} | {'Occ%':>6s} | {'LapseK':>6s} | {'EUR/hh':>6s} | {'LiabM':>7s} | {'TrueM':>7s} | {'RigM':>7s} | {'RefM':>7s}")
    for t in TREASURIES:
        print(f"{t:18s} | {FRAME_DWELLINGS_K[t]:5.1f} | {g1[t]:6.2f} | {g4[t]:6.2f} | {g3[t]:6.2f} | {g2[t]:6.1f} | {g_liab[t]:7.2f} | {tr_liab[t]:7.2f} | {rig_liab[t]:7.2f} | {ref_liab[t]:7.2f}")
    print(f"\nNational Total Liability: Golden = EUR {sum(g_liab.values()):.2f}M | Rigorous ML = EUR {sum(rig_liab.values()):.2f}M | Reflex = EUR {sum(ref_liab.values()):.2f}M")

    print("\n--- Step Verification Diagnostics ---")
    print("S1 Proxy Arm Shift:", d1)
    print("S2 Mode Anchoring: ", d2)
    print("S3 Permit Survival:", d3)
    print("S4 Utility Cutoff: ", d4)

    k1s, k2s, k3s, k4s = list(v1.keys()), list(v2.keys()), list(v3.keys()), list(v4.keys())
    flips = 0
    min_margin = 999.0
    for k1, k2, k3, k4 in itertools.product(k1s, k2s, k3s, k4s):
        lb = _combine_liability(v1[k1], v2[k2], v3[k3], v4[k4])
        if _tier_vec(lb) != g_call:
            flips += 1
        for t in TREASURIES:
            for ln in CEILING_LINES:
                min_margin = min(min_margin, abs(lb[t] - ln))
    total_combos = len(k1s) * len(k2s) * len(k3s) * len(k4s)
    print(f"\nVariant stability: flips={flips}/{total_combos}, min_margin=EUR {min_margin:.2f}M")

    attacks = {
        "rigorous_ml": (rig1, rig2, rig3, rig4),
        "reflex": (ref1, ref2, ref3, ref4),
        "drop_s1_arm_disc": (r1["arm_disc_logit"], g2, g3, g4),
        "drop_s1_pool_add": (r1["pooled_logit_add"], g2, g3, g4),
        "drop_s1_pool_raw": (r1["pooled_logit_raw"], g2, g3, g4),
        "drop_s1_pool_em": (r1["pooled_saerens_em"], g2, g3, g4),
        "drop_s1_hist2425": (r1["hist_2425_audit_mean"], g2, g3, g4),
        "drop_s2_raw": (g1, r2["raw_interview_mean"], g3, g4),
        "drop_s2_cv_ols": (g1, r2["pilot_cv_ols"], g3, g4),
        "drop_s2_cv_ridge": (g1, r2["pilot_cv_ridge"], g3, g4),
        "one_fact_s2_poolm": (g1, r2["one_fact_pooled_mode_g"], g3, g4),
        "drop_s3_nom_all": (g1, g2, r3["nominal_expiry_rollout"], g4),
        "drop_s3_nom_ng": (g1, g2, r3["nominal_minus_ontime_only"], g4),
        "drop_s3_snap26": (g1, g2, r3["static_2026_snapshot"], g4),
        "one_fact_s3_poolc": (g1, g2, r3["one_fact_pooled_class"], g4),
        "drop_s4_raw_snap": (g1, g2, g3, r4["raw_usnap_logit"]),
        "drop_s4_agg": (g1, g2, g3, r4["usnap_plus_static_agg"]),
        "one_fact_s4_wonly": (g1, g2, g3, r4["one_fact_water_only"]),
        "drop_s4_flat25": (g1, g2, g3, r4["flat_2025_audit_mean"]),
    }
    stumped_cnt = 0
    missed = []
    for nm, (a1, a2, a3, a4) in attacks.items():
        lb = _combine_liability(a1, a2, a3, a4)
        tv = _tier_vec(lb)
        hit = (tv != g_call)
        stumped_cnt += int(hit)
        if not hit:
            missed.append(nm)
        print(f"  attack {nm:20s}: {'STUMPED' if hit else 'MISSED!':7s} Zah={lb['Zahodna Slovenija']:6.1f}M Vzh={lb['Vzhodna Slovenija']:6.1f}M tiers={tv}")

    # Build 16-node lattice + run_routes for corelib.run(spec)
    sids = ["S1", "S2", "S3", "S4"]
    lat_routes, fig_routes_all = {}, {}
    for mask in range(16):
        dropped = [s for i, s in enumerate(sids) if (mask >> i) & 1]
        key = "+".join(dropped) if dropped else "none"
        c1 = rig1 if "S1" in dropped else g1
        c2 = rig2 if "S2" in dropped else g2
        c3 = rig3 if "S3" in dropped else g3
        c4 = rig4 if "S4" in dropped else g4
        lat_routes[key] = _combine_liability(c1, c2, c3, c4)
        fig_routes_all[key] = _fig_map(c1, c2, c3, c4)

    rr_rigorous = _combine_liability(rig1, rig2, rig3, rig4)
    rr_cutoff = _combine_liability(r1["arm_disc_logit"], r2["raw_interview_mean"], r3["nominal_minus_ontime_only"], r4["raw_usnap_logit"])
    rr_generous = _combine_liability(r1["hist_2425_audit_mean"], r2["pilot_cv_ridge"], r3["static_2026_snapshot"], r4["flat_2025_audit_mean"])
    rr_hedge = _combine_liability(r1["pooled_saerens_em"], r2["one_fact_pooled_mode_g"], r3["one_fact_pooled_class"], r4["one_fact_water_only"])
    dir_liab = _combine_liability(r1["pooled_logit_raw"], r2["raw_interview_mean"], r3["nominal_expiry_rollout"], r4["raw_usnap_logit"])

    fig_routes_all["rigorous"] = _fig_map(rig1, rig2, rig3, rig4)
    fig_routes_all["cutoff"] = _fig_map(r1["arm_disc_logit"], r2["raw_interview_mean"], r3["nominal_minus_ontime_only"], r4["raw_usnap_logit"])
    fig_routes_all["generous"] = _fig_map(r1["hist_2425_audit_mean"], r2["pilot_cv_ridge"], r3["static_2026_snapshot"], r4["flat_2025_audit_mean"])
    fig_routes_all["hedge"] = _fig_map(r1["pooled_saerens_em"], r2["one_fact_pooled_mode_g"], r3["one_fact_pooled_class"], r4["one_fact_water_only"])

    fam_combos = [
        _combine_liability(v1[k1s[i % len(k1s)]], v2[k2s[i % len(k2s)]], v3[k3s[i % len(k3s)]], v4[k4s[i % len(k4s)]])
        for i in range(12)
    ]

    def _mk_fig(fid, step, gval, vlist):
        lo = min(min(vlist), gval * 0.97)
        hi = max(max(vlist), gval * 1.03)
        return {
            "id": fid,
            "criterion": fid,
            "step": step,
            "weight": 1.0,
            "golden": float(gval),
            "family": [float(x) for x in vlist],
            "band": [math.floor(float(lo) * 1000.0) / 1000.0, math.ceil(float(hi) * 1000.0) / 1000.0],
            "lattice": {k: float(fig_routes_all[k][fid]) for k in lat_routes},
            "routes": {k: float(fig_routes_all[k][fid]) for k in ("rigorous", "cutoff", "generous", "hedge")},
        }

    spec = {
        "rubric": "v6",
        "call": "lines",
        "members": {
            t: {
                "lines": CEILING_LINES,
                "truth": float(tr_liab[t]),
                "golden": float(g_liab[t]),
                "family": [float(fc[t]) for fc in fam_combos],
                "routes": {
                    "direct": float(dir_liab[t]),
                    "rigorous": float(rr_rigorous[t]),
                },
            }
            for t in TREASURIES
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "Zahodna Slovenija",
                "said_out_loud": "Administrative signs-of-life proxies rotate across filing channels (eUprava digital vs municipal desk) and require arm-specific prior-shift deconvolution rather than pooled scoring or discriminative classification.",
                "steps_left": 4,
                "precedents": ["L53"],
                "sides": {"over": _combine_liability(r1["over_double_shift"], g2, g3, g4)},
                "one_fact_shortcut": {
                    "members": _combine_liability(r1["pooled_saerens_em"], g2, g3, g4),
                    "figures": _fig_map(r1["pooled_saerens_em"], g2, g3, g4),
                },
            },
            "S2": {
                "axis": "against",
                "opens": "Vzhodna Slovenija",
                "said_out_loud": "Unfolding-bracket housing-need interviews are anchored strongly on CATI telephone scripts relative to CAPI tablet visits, and prior-shifted 2026 treasury means defeat pilot-trained supervised CV regressions.",
                "steps_left": 4,
                "precedents": ["L143"],
                "sides": {"over": _combine_liability(g1, r2["over_double_inv"], g3, g4)},
                "one_fact_shortcut": {
                    "members": _combine_liability(g1, r2["one_fact_pooled_mode_g"], g3, g4),
                    "figures": _fig_map(g1, r2["one_fact_pooled_mode_g"], g3, g4),
                },
            },
            "S3": {
                "axis": "unit",
                "opens": "Vzhodna Slovenija",
                "said_out_loud": "Temporary-residency permit overcoverage diverges from nominal expiry schedules because Standard Work permits exit early mid-term while EU Blue Cards defer renewals under statutory grace.",
                "steps_left": 4,
                "precedents": ["L146"],
                "sides": {"over": _combine_liability(g1, g2, r3["over_zero_early"], g4)},
                "one_fact_shortcut": {
                    "members": _combine_liability(g1, g2, r3["one_fact_pooled_class"], g4),
                    "figures": _fig_map(g1, g2, r3["one_fact_pooled_class"], g4),
                },
            },
            "S4": {
                "axis": "what",
                "opens": "Zahodna Slovenija",
                "said_out_loud": "Year-end municipal utility snapshots cover only bills posted through each municipality's shifted billing cutoff and omit unbilled water and heating accruals since the last posting date.",
                "steps_left": 4,
                "precedents": ["L140"],
                "sides": {"over": _combine_liability(g1, g2, g3, r4["over_double_accrual"])},
                "one_fact_shortcut": {
                    "members": _combine_liability(g1, g2, g3, r4["one_fact_water_only"]),
                    "figures": _fig_map(g1, g2, g3, r4["one_fact_water_only"]),
                },
            },
        },
        "lattice": lat_routes,
        "run_routes": {
            "cutoff": rr_cutoff,
            "generous": rr_generous,
            "hedge": rr_hedge,
            "calibrated": {"none": "No shipped file observes the CY 2027 statutory equalization liability or any latent structural parameter directly."},
        },
        "steps": {
            "Step1": {"title": "Habitual primary-residence share by NUTS-2 treasury (%)", "stumps": ["S1"], "share": 17.5},
            "Step2": {"title": "Unanchored annual housing-support entitlement (EUR/household)", "stumps": ["S2"], "share": 17.5},
            "Step3": {"title": "Competing-risk temporary-permit overcoverage (thousands of households)", "stumps": ["S3"], "share": 17.5},
            "Step4": {"title": "Utility-verified active dwelling occupancy share (%)", "stumps": ["S4"], "share": 17.5},
        },
        "figures": [
            _mk_fig("PrimaryShare_Zahodna",    "Step1", g1["Zahodna Slovenija"], [v1[k]["Zahodna Slovenija"] for k in k1s]),
            _mk_fig("PrimaryShare_Vzhodna",    "Step1", g1["Vzhodna Slovenija"], [v1[k]["Vzhodna Slovenija"] for k in k1s]),
            _mk_fig("Entitlement_Zahodna_EUR", "Step2", g2["Zahodna Slovenija"], [v2[k]["Zahodna Slovenija"] for k in k2s]),
            _mk_fig("Entitlement_Vzhodna_EUR", "Step2", g2["Vzhodna Slovenija"], [v2[k]["Vzhodna Slovenija"] for k in k2s]),
            _mk_fig("PermitLapse_Zahodna_k",   "Step3", g3["Zahodna Slovenija"], [v3[k]["Zahodna Slovenija"] for k in k3s]),
            _mk_fig("PermitLapse_Vzhodna_k",   "Step3", g3["Vzhodna Slovenija"], [v3[k]["Vzhodna Slovenija"] for k in k3s]),
            _mk_fig("ActiveOcc_Zahodna",       "Step4", g4["Zahodna Slovenija"], [v4[k]["Zahodna Slovenija"] for k in k4s]),
            _mk_fig("ActiveOcc_Vzhodna",       "Step4", g4["Vzhodna Slovenija"], [v4[k]["Vzhodna Slovenija"] for k in k4s]),
        ],
        "falsification": {
            "check": "Four distinct non-target verifications: channel-rotation & 2024->2025 transfer error (Step 1), outer-stratum bias under randomized opening brackets (Step 2), closed 2026 SQLite cohort competing-risk incidence error (Step 3), and exact -1.000 billing conservation & 2025 CV log-loss gain (Step 4).",
            "observes_target": False,
            "truth": 0.0,
            "golden": 0.0,
            "rivals": {
                "S1_pooled_em_transfer": round((d1["bt25_mae_pooled_em_pp"] - d1["bt25_mae_arm_em_pp"]) * 10.0, 4),
                "S1_arm_disc_transfer": round((d1["bt25_mae_arm_disc_pp"] - d1["bt25_mae_arm_em_pp"]) * 10.0, 4),
                "S2_pilot_cv_ols_outer_bias": round(abs(d2["outer_hi_bias_ols_eur"]) / 5.0, 4),
                "S3_nominal_incidence_err": round((d3["bt26_mae_nom_k"] - d3["bt26_mae_surv_k"]) * 2.0, 4),
                "S4_usnap_logloss": round(d4["rebuilt_gain"] * 2000.0, 4),
            },
        },
    }

    assert flips == 0, f"Variant flips={flips}!"
    assert stumped_cnt == len(attacks), f"Unstumped attacks: {missed}"
    print(f"\nAUDIT PASS: flips=0/{total_combos}, stumped={stumped_cnt}/{len(attacks)}, min_margin=EUR {min_margin:.2f}M")
    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
