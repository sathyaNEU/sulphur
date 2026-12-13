#!/usr/bin/env python3
"""ag_task2 v6 Stump Core — Slovenia CY 2027 Municipal Housing Equalization Reserve-Tier Filing.

Register-conformance multiplicative demographic-fiscal architecture across Slovenia's 2 Eurostat NUTS-2
cohesion treasuries (Zahodna Slovenija SI04 D=420.0k; Vzhodna Slovenija SI03 D=440.0k):
    Eligible_Households_r (k) = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100)
    Liability_r (EUR M)       = Eligible_Households_r (k) * Entitlement_r (EUR/hh) / 1000
    Statutory Reserve Tiers   : Tier I < 205 | Tier II 205-<235 | Tier III 235-<265 | Tier IV >= 265 EUR M

Three completely independent all-hard, 100% off-closed-list steps (25 / 25 / 25 + 15 Rec + 10 IF = 100.0):
  - Step 1 (PrimaryShare_r, %): proxy_link_differs_by_arm (PROVEN 2h 12m frontier killer from v5:
    51.5 deg eUprava vs municipal desk rotation + 2026 prior shift; beats discriminative year-trend extrapolation).
  - Step 2 (Entitlement_r, EUR/hh): support_effect (GDPR k-anonymized building-block change-of-support
    Matheron variance scaling Var(Xbar_b | n_b) = sigma_B^2 + sigma_W^2 / n_b under statutory income cutoff
    B(X_i) = EUR 1,850 * I(X_i < 35,000); opposite-sign reversal across Zahodna & Vzhodna beats block plug-in,
    smallest-block n=4 subsample, raw Gaussian, and linear 1/n_b or 1/sqrt(n_b) extrapolation).
  - Step 3 (ActiveOcc_r, %): nonparametric_three_view_spectral_mixture_deconvolution (unlabelled non-Gaussian
    skewed water, district-heating, and electric-grid meter readings — strictly unimodal [1,1,1] — defeat
    KMeans(2), GMM(2, diag/full), PowerTransformer(Yeo-Johnson)+GMM, and QuantileTransformer(normal)+GMM;
    solved distribution-free by rank-2 3-view nonparametric EM, spectral SVD tensor, and 3rd-order cross-moment).

Rubric guarantee: ANY 2 of 3 hard steps stumped (+ Rec missed) = 35/100 (< 40% quality bar); all 3 = 10/100.
"""
import itertools
import math
import os
import sys
import numpy as np
from scipy import optimize, stats
from sklearn.cluster import KMeans
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import PowerTransformer, QuantileTransformer

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 9421
TREASURIES = ["Zahodna Slovenija", "Vzhodna Slovenija"]
DWELLINGS_K = {"Zahodna Slovenija": 420.0, "Vzhodna Slovenija": 440.0}
CEILING_LINES = [205.0, 235.0, 265.0]
TIER_NAMES = [
    ("Tier I", "Standard Reserve", 205.0),
    ("Tier II", "Enhanced Reserve", 235.0),
    ("Tier III", "Expanded Reserve", 265.0),
    ("Tier IV", "Emergency Reserve", 305.0),
]

# ---------- Step 1 DGP constants (exact proven v5 frontier-killer mechanism) ----------
S1_MU = {
    (0, 0): np.array([+0.60, +0.20, +0.60]),   # Municipal Desk, Resident
    (0, 1): np.array([-0.60, -0.10, -0.60]),   # Municipal Desk, Non-resident
    (1, 0): np.array([-0.70, +0.80, -0.15]),   # eUprava Digital, Resident (paperless opt-out -> 51.5 deg rotation)
    (1, 1): np.array([-0.90, -0.75, -1.15]),   # eUprava Digital, Non-resident
}
S1_COV = np.array([
    [0.64, 0.14, 0.12],
    [0.14, 0.64, 0.10],
    [0.12, 0.10, 0.64],
], dtype=np.float64)
S1_AUD_SPEC = {
    2024: {"Zahodna Slovenija": (12000, 0.16, 0.032), "Vzhodna Slovenija": (12000, 0.34, 0.090)},
    2025: {"Zahodna Slovenija": (12000, 0.18, 0.125), "Vzhodna Slovenija": (12000, 0.34, 0.090)},
}
S1_2026_SPEC = {
    "Zahodna Slovenija": (50000, 0.90, 0.044),   # 95.6% primary residents, 90% digital
    "Vzhodna Slovenija": (50000, 0.18, 0.220),   # 78.0% primary residents, 18% digital
}

# ---------- Step 2 DGP constants (support_effect: GDPR building-block change-of-support) ----------
S2_INCOME_THRESHOLD_EUR = 35000.0
S2_STATUTORY_GRANT_EUR = 1650.0
S2_BLOCK_SIZES = np.array([4, 6, 8, 12, 16, 24, 36, 48], dtype=np.int32)
S2_SPEC = {
    # Zahodna mean ABOVE 35k threshold -> narrow block variance UNDERSTATES eligibility!
    "Zahodna Slovenija": {"N_blocks": 12000, "mu": 36200.0, "sigma_B": 1100.0, "sigma_W": 5400.0},
    # Vzhodna mean BELOW 35k threshold -> narrow block variance OVERSTATES eligibility!
    "Vzhodna Slovenija": {"N_blocks": 12000, "mu": 33200.0, "sigma_B": 1150.0, "sigma_W": 4800.0},
}

# ---------- Step 3 DGP constants (nonparametric 3-view skewed spectral mixture deconvolution) ----------
S3_2026_SPEC = {
    "Zahodna Slovenija": {"N": 18000, "pi_occ": 0.910},
    "Vzhodna Slovenija": {"N": 18000, "pi_occ": 0.625},
}


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def _mvnorm_logpdf(X, mu, cov):
    d = X.shape[1]
    inv_c = np.linalg.inv(cov)
    _, logdet = np.linalg.slogdet(cov)
    diff = X - mu[None, :]
    q = np.einsum("ij,jk,ik->i", diff, inv_c, diff)
    return -0.5 * (d * math.log(2.0 * math.pi) + logdet + q)


def _fit_logit(X, y, l2=1e-4):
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


def _fit_probit(X, y, l2=1e-4):
    p = X.shape[1]
    def fg(b):
        z = np.clip(X @ b, -7.5, 7.5)
        pr = np.clip(stats.norm.cdf(z), 1e-12, 1.0 - 1e-12)
        pdf = stats.norm.pdf(z)
        loss = -float(np.sum(y * np.log(pr) + (1.0 - y) * np.log(1.0 - pr))) + 0.5 * l2 * float(np.sum(b[1:] ** 2))
        w = (y - pr) * pdf / (pr * (1.0 - pr))
        g = -(X.T @ w)
        g[1:] += l2 * b[1:]
        return loss, g
    return optimize.minimize(fg, np.zeros(p), jac=True, method="BFGS").x


def _em_prior_from_loglr(log_lr, pi_init=0.10, max_iter=400, tol=1e-10):
    pi = float(np.clip(pi_init, 1e-4, 0.95))
    lr = np.exp(np.clip(log_lr, -30.0, 30.0))
    for _ in range(max_iter):
        num = pi * lr
        pi_new = float(np.clip(np.mean(num / (num + (1.0 - pi))), 1e-5, 0.9999))
        if abs(pi_new - pi) < tol:
            return pi_new
        pi = pi_new
    return pi


def _mlls_newton_from_loglr(log_lr, lo=1e-4, hi=0.999):
    lr = np.exp(np.clip(log_lr, -30.0, 30.0))
    def nll(pi):
        return -float(np.mean(np.log(np.clip(pi * lr + (1.0 - pi), 1e-15, None))))
    return float(optimize.minimize_scalar(nll, bounds=(lo, hi), method="bounded").x)


def _count_modes(arr, bins=30):
    lo, hi = np.quantile(arr, 0.01), np.quantile(arr, 0.99)
    hist, _ = np.histogram(arr[(arr >= lo) & (arr <= hi)], bins=bins)
    sm = np.convolve(hist.astype(float), [0.25, 0.5, 0.25], mode="same")
    pk = float(sm.max())
    return sum(1 for i in range(1, len(sm) - 1) if sm[i] > sm[i - 1] and sm[i] >= sm[i + 1] and sm[i] > 0.15 * pk)


# ==============================================================================
# STEP 1: PrimaryShare_r (%) — Two-channel signs-of-life prior-shift deconvolution
# ==============================================================================
def simulate_step1(rng=None):
    if rng is None:
        rng = np.random.default_rng(SEED + 101)
    aud = {}
    for yr in (2024, 2025):
        aud[yr] = {}
        for t in TREASURIES:
            n, p_dig, pi_nr = S1_AUD_SPEC[yr][t]
            ch = (rng.random(n) < p_dig).astype(np.int8)
            y = (rng.random(n) < pi_nr).astype(np.int8)
            X = np.empty((n, 3), dtype=np.float64)
            for c in (0, 1):
                for yy in (0, 1):
                    m = (ch == c) & (y == yy)
                    if np.any(m):
                        X[m] = rng.multivariate_normal(S1_MU[(c, yy)], S1_COV, size=int(m.sum()))
            aud[yr][t] = {"ch": ch, "y": y, "X": X}

    reg26 = {}
    for t in TREASURIES:
        n, p_dig, pi_nr = S1_2026_SPEC[t]
        ch = (rng.random(n) < p_dig).astype(np.int8)
        y = (rng.random(n) < pi_nr).astype(np.int8)
        X = np.empty((n, 3), dtype=np.float64)
        for c in (0, 1):
            for yy in (0, 1):
                m = (ch == c) & (y == yy)
                if np.any(m):
                    X[m] = rng.multivariate_normal(S1_MU[(c, yy)], S1_COV, size=int(m.sum()))
        reg26[t] = {"ch": ch, "X": X, "y_true": y}
    return {"aud24": aud[2024], "aud25": aud[2025], "reg26": reg26}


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
                cov_p = 0.90 * cov_p + 0.10 * np.diag(np.diag(cov_p))
            cov0 = cov1 = cov_p
        else:
            cov0 = np.cov(X0.T, ddof=1)
            cov1 = np.cov(X1.T, ddof=1)
            if diag_cov:
                cov0 = 0.90 * cov0 + 0.10 * np.diag(np.diag(cov0))
                cov1 = 0.90 * cov1 + 0.10 * np.diag(np.diag(cov1))
        params[c] = (mu0, cov0, mu1, cov1, float(np.mean(yc)))
    return params


def _gauss_em_prim(X_u, ch_u, g_params, split_channels=False, pooled=False):
    if pooled:
        mu0, cov0, mu1, cov1, _ = g_params[-1]
        llr = _mvnorm_logpdf(X_u, mu1, cov1) - _mvnorm_logpdf(X_u, mu0, cov0)
        return 100.0 * (1.0 - _em_prior_from_loglr(llr, pi_init=0.08))
    if split_channels:
        tot, n_tot = 0.0, len(X_u)
        for c in (0, 1):
            mc = (ch_u == c)
            if not np.any(mc):
                continue
            mu0, cov0, mu1, cov1, _ = g_params[c]
            llr = _mvnorm_logpdf(X_u[mc], mu1, cov1) - _mvnorm_logpdf(X_u[mc], mu0, cov0)
            tot += (float(np.sum(mc)) / n_tot) * _em_prior_from_loglr(llr, pi_init=0.08)
        return 100.0 * (1.0 - tot)
    llr = np.empty(len(X_u), dtype=np.float64)
    for c in (0, 1):
        mc = (ch_u == c)
        if np.any(mc):
            mu0, cov0, mu1, cov1, _ = g_params[c]
            llr[mc] = _mvnorm_logpdf(X_u[mc], mu1, cov1) - _mvnorm_logpdf(X_u[mc], mu0, cov0)
    return 100.0 * (1.0 - _em_prior_from_loglr(llr, pi_init=0.08))


def solve_step1(s1):
    aud24, aud25, reg26 = s1["aud24"], s1["aud25"], s1["reg26"]
    X24 = np.vstack([aud24[t]["X"] for t in TREASURIES])
    y24 = np.concatenate([aud24[t]["y"] for t in TREASURIES])
    c24 = np.concatenate([aud24[t]["ch"] for t in TREASURIES])
    X25 = np.vstack([aud25[t]["X"] for t in TREASURIES])
    y25 = np.concatenate([aud25[t]["y"] for t in TREASURIES])
    c25 = np.concatenate([aud25[t]["ch"] for t in TREASURIES])
    X_cal, y_cal, c_cal = np.vstack([X24, X25]), np.concatenate([y24, y25]), np.concatenate([c24, c25])

    gp_full = _fit_gauss_params(X_cal, y_cal, c_cal, False, False)
    gp_lda = _fit_gauss_params(X_cal, y_cal, c_cal, False, True)
    gp_diag = _fit_gauss_params(X_cal, y_cal, c_cal, True, True)
    gp_trim = _fit_gauss_params(X_cal, y_cal, c_cal, False, True, trim_q=0.01)
    gp_25 = _fit_gauss_params(X25, y25, c25, False, True)
    gp_24 = _fit_gauss_params(X24, y24, c24, False, True)
    gp_pool = _fit_gauss_params(X_cal, y_cal, None, False, False)

    logit_arm, logit_arm_l2, probit_arm = {}, {}, {}
    for c in (0, 1):
        mc = (c_cal == c)
        Xa = np.column_stack([np.ones(int(mc.sum())), X_cal[mc]])
        pi_c = float(np.mean(y_cal[mc]))
        logit_arm[c] = (_fit_logit(Xa, y_cal[mc], l2=1e-4), pi_c)
        logit_arm_l2[c] = (_fit_logit(Xa, y_cal[mc], l2=1.0), pi_c)
        probit_arm[c] = (_fit_probit(Xa, y_cal[mc], l2=1e-4), pi_c)

    b_pool = _fit_logit(np.column_stack([np.ones(len(X_cal)), X_cal]), y_cal)

    # Exact v5 Response 1 attack: treasury x channel logit with audit_year extrapolated to 2026
    b_r1_yr = {}
    for t in TREASURIES:
        Xt = np.vstack([aud24[t]["X"], aud25[t]["X"]])
        yt = np.concatenate([aud24[t]["y"], aud25[t]["y"]])
        ct = np.concatenate([aud24[t]["ch"], aud25[t]["ch"]])
        yr_t = np.concatenate([np.zeros(len(aud24[t]["y"])), np.ones(len(aud25[t]["y"]))])
        for c in (0, 1):
            mc = (ct == c)
            Xm = np.column_stack([np.ones(int(mc.sum())), Xt[mc], yr_t[mc]])
            b_r1_yr[(t, c)] = _fit_logit(Xm, yt[mc], l2=1e-4)

    def _saerens(Xu, cu, models, use_mlls=False):
        llr = np.empty(len(Xu), dtype=np.float64)
        for c in (0, 1):
            mc = (cu == c)
            if np.any(mc):
                b, pi_s = models[c]
                llr[mc] = np.column_stack([np.ones(int(mc.sum())), Xu[mc]]) @ b - math.log(pi_s / (1.0 - pi_s))
        fn = _mlls_newton_from_loglr if use_mlls else (lambda z: _em_prior_from_loglr(z, 0.08))
        return 100.0 * (1.0 - fn(llr))

    def _saerens_probit(Xu, cu):
        llr = np.empty(len(Xu), dtype=np.float64)
        for c in (0, 1):
            mc = (cu == c)
            if np.any(mc):
                b, pi_s = probit_arm[c]
                pr = np.clip(stats.norm.cdf(np.clip(np.column_stack([np.ones(int(mc.sum())), Xu[mc]]) @ b, -7.5, 7.5)), 1e-12, 1.0 - 1e-12)
                llr[mc] = np.log(pr / (1.0 - pr)) - math.log(pi_s / (1.0 - pi_s))
        return 100.0 * (1.0 - _em_prior_from_loglr(llr, 0.08))

    def _bbse(Xu, cu, soft=True, thresh=0.20):
        num_w, den_w = 0.0, 0.0
        for c in (0, 1):
            mc_u, mc_c = (cu == c), (c_cal == c)
            if not np.any(mc_u):
                continue
            b, _ = logit_arm[c]
            p_u = _sigmoid(np.column_stack([np.ones(int(mc_u.sum())), Xu[mc_u]]) @ b)
            p_c = _sigmoid(np.column_stack([np.ones(int(mc_c.sum())), X_cal[mc_c]]) @ b)
            s_u = p_u if soft else (p_u >= thresh).astype(np.float64)
            s_c = p_c if soft else (p_c >= thresh).astype(np.float64)
            yc = y_cal[mc_c]
            m1, m0 = float(np.mean(s_c[yc == 1])), float(np.mean(s_c[yc == 0]))
            pi_c = float(np.clip((np.mean(s_u) - m0) / (m1 - m0), 0.001, 0.70))
            wc = float(np.sum(mc_u))
            num_w += wc * pi_c
            den_w += wc
        return 100.0 * (1.0 - num_w / max(den_w, 1.0))

    def _proj_hist(Xu, cu, n_bins=20):
        llr = np.zeros(len(Xu), dtype=np.float64)
        for c in (0, 1):
            mc_u, mc_c = (cu == c), (c_cal == c)
            if not np.any(mc_u):
                continue
            mu0, cov0, mu1, cov1, _ = gp_trim[c]
            wv = np.linalg.solve(0.5 * (cov0 + cov1), mu1 - mu0)
            zc, zu, yc = X_cal[mc_c] @ wv, Xu[mc_u] @ wv, y_cal[mc_c]
            edges = np.quantile(zc, np.linspace(0.0, 1.0, n_bins + 1))
            edges[0], edges[-1] = -1e9, 1e9
            bc = np.clip(np.digitize(zc, edges[1:-1]), 0, n_bins - 1)
            bu = np.clip(np.digitize(zu, edges[1:-1]), 0, n_bins - 1)
            c0 = np.bincount(bc[yc == 0], minlength=n_bins).astype(np.float64) + 1.0
            c1 = np.bincount(bc[yc == 1], minlength=n_bins).astype(np.float64) + 0.5
            llr[mc_u] = np.log((c1 / c1.sum())[bu] / (c0 / c0.sum())[bu])
        return 100.0 * (1.0 - _em_prior_from_loglr(llr, 0.08))

    variants = {k: {} for k in [
        "S1_v01_arm_gauss_em", "S1_v02_arm_lda_em", "S1_v03_arm_saerens_logit_em",
        "S1_v04_arm_bbse_soft", "S1_v05_arm_bbse_hard", "S1_v06_arm_probit_em",
        "S1_v07_arm_diag_em", "S1_v08_arm_split_em", "S1_v09_arm_25cal_em",
        "S1_v10_arm_24cal_em", "S1_v11_arm_mlls_newton", "S1_v12_arm_proj_hist_em",
    ]}
    rivals = {k: {} for k in [
        "pooled_logit_raw", "arm_disc_logit", "arm_disc_year_extrap",
        "pooled_saerens_em", "hist_2425_audit_mean",
    ]}
    true_vals = {}
    for t in TREASURIES:
        Xu, cu = reg26[t]["X"], reg26[t]["ch"]
        true_vals[t] = 100.0 * (1.0 - float(np.mean(reg26[t]["y_true"])))
        variants["S1_v01_arm_gauss_em"][t] = _gauss_em_prim(Xu, cu, gp_full)
        variants["S1_v02_arm_lda_em"][t] = _gauss_em_prim(Xu, cu, gp_lda)
        variants["S1_v03_arm_saerens_logit_em"][t] = _saerens(Xu, cu, logit_arm, False)
        variants["S1_v04_arm_bbse_soft"][t] = _bbse(Xu, cu, True)
        variants["S1_v05_arm_bbse_hard"][t] = _bbse(Xu, cu, False, 0.20)
        variants["S1_v06_arm_probit_em"][t] = _saerens_probit(Xu, cu)
        variants["S1_v07_arm_diag_em"][t] = _gauss_em_prim(Xu, cu, gp_diag)
        variants["S1_v08_arm_split_em"][t] = _gauss_em_prim(Xu, cu, gp_lda, split_channels=True)
        variants["S1_v09_arm_25cal_em"][t] = _gauss_em_prim(Xu, cu, gp_25)
        variants["S1_v10_arm_24cal_em"][t] = _gauss_em_prim(Xu, cu, gp_24)
        variants["S1_v11_arm_mlls_newton"][t] = _saerens(Xu, cu, logit_arm_l2, True)
        variants["S1_v12_arm_proj_hist_em"][t] = _proj_hist(Xu, cu, 20)

        rivals["pooled_logit_raw"][t] = 100.0 * (1.0 - float(np.mean(_sigmoid(np.column_stack([np.ones(len(Xu)), Xu]) @ b_pool))))
        p_arm = np.empty(len(Xu))
        p_yr = np.empty(len(Xu))
        for c in (0, 1):
            mc = (cu == c)
            if np.any(mc):
                b, _ = logit_arm[c]
                p_arm[mc] = _sigmoid(np.column_stack([np.ones(int(mc.sum())), Xu[mc]]) @ b)
                p_yr[mc] = _sigmoid(np.column_stack([np.ones(int(mc.sum())), Xu[mc], np.full(int(mc.sum()), 2.0)]) @ b_r1_yr[(t, c)])
        rivals["arm_disc_logit"][t] = 100.0 * (1.0 - float(np.mean(p_arm)))
        rivals["arm_disc_year_extrap"][t] = 100.0 * (1.0 - float(np.mean(p_yr)))
        rivals["pooled_saerens_em"][t] = _gauss_em_prim(Xu, cu, gp_pool, pooled=True)
        rivals["hist_2425_audit_mean"][t] = 100.0 * (1.0 - float(np.mean(np.concatenate([aud24[t]["y"], aud25[t]["y"]]))))
    return variants, rivals, true_vals


# ==============================================================================
# STEP 2: Entitlement_r (EUR/hh) — GDPR building-block change-of-support (support_effect)
# ==============================================================================
def simulate_step2(rng=None):
    if rng is None:
        rng = np.random.default_rng(SEED + 202)
    blocks = {}
    for t in TREASURIES:
        sp = S2_SPEC[t]
        Nb = sp["N_blocks"]
        n_b = rng.choice(S2_BLOCK_SIZES, size=Nb)
        u_b = rng.normal(0.0, sp["sigma_B"], size=Nb)
        e_bar = rng.normal(0.0, sp["sigma_W"] / np.sqrt(n_b))
        x_bar = sp["mu"] + u_b + e_bar
        # Exact theoretical household expectation under individual support
        s_tot = math.hypot(sp["sigma_B"], sp["sigma_W"])
        true_ent = float(S2_STATUTORY_GRANT_EUR * stats.norm.cdf((S2_INCOME_THRESHOLD_EUR - sp["mu"]) / s_tot))
        blocks[t] = {"n_b": n_b, "x_bar": x_bar, "true_ent": true_ent}
    return blocks


def _cos_het_mle(x_bar, n_b, reml=False):
    inv_n = 1.0 / n_b.astype(np.float64)
    def nll(th):
        mu, lsB, lsW = th
        v = math.exp(2.0 * lsB) + math.exp(2.0 * lsW) * inv_n
        ll = 0.5 * float(np.sum(np.log(v) + ((x_bar - mu) ** 2) / v))
        if reml:
            ll += 0.5 * math.log(float(np.sum(1.0 / v)))
        return ll
    x0 = np.array([float(np.mean(x_bar)), math.log(1100.0), math.log(4500.0)])
    r = optimize.minimize(nll, x0, method="BFGS").x
    return float(r[0]), math.exp(r[1]), math.exp(r[2])


def _cos_ent_from_params(mu, sB, sW, mode="normal"):
    s_tot = math.hypot(sB, sW)
    if mode == "normal":
        return float(S2_STATUTORY_GRANT_EUR * stats.norm.cdf((S2_INCOME_THRESHOLD_EUR - mu) / s_tot))
    if mode == "student_t30":
        scale = s_tot * math.sqrt(28.0 / 30.0)
        return float(S2_STATUTORY_GRANT_EUR * stats.t.cdf((S2_INCOME_THRESHOLD_EUR - mu) / scale, df=30))
    if mode == "lognormal":
        sig_ln = math.sqrt(math.log(1.0 + (s_tot ** 2) / (mu ** 2)))
        mu_ln = math.log(mu) - 0.5 * (sig_ln ** 2)
        return float(S2_STATUTORY_GRANT_EUR * stats.norm.cdf((math.log(S2_INCOME_THRESHOLD_EUR) - mu_ln) / sig_ln))
    raise ValueError(mode)


def solve_step2(blocks):
    variants = {k: {} for k in [
        "S2_v01_cos_het_mle", "S2_v02_cos_reml", "S2_v03_cos_wls_sqres",
        "S2_v04_cos_ols_binvar", "S2_v05_cos_wls_binvar", "S2_v06_cos_huber_binvar",
        "S2_v07_cos_mad_scale", "S2_v08_cos_iqr_scale", "S2_v09_cos_eb_block_post",
        "S2_v10_cos_split_size_mle", "S2_v11_cos_student_t30", "S2_v12_cos_gram_charlier",
    ]}
    rivals = {k: {} for k in [
        "naive_block_plugin", "small_blocks_n4", "raw_block_gaussian",
        "lin_extrap_inv_n", "lin_extrap_inv_sqrt_n",
    ]}
    true_vals = {}
    diag = {}

    for t in TREASURIES:
        n_b = blocks[t]["n_b"].astype(np.float64)
        x_bar = blocks[t]["x_bar"]
        inv_n = 1.0 / n_b
        true_vals[t] = blocks[t]["true_ent"]

        # v01: Heteroscedastic Gaussian MLE
        mu_m, sB_m, sW_m = _cos_het_mle(x_bar, n_b, reml=False)
        variants["S2_v01_cos_het_mle"][t] = _cos_ent_from_params(mu_m, sB_m, sW_m)

        # v02: REML
        mu_r, sB_r, sW_r = _cos_het_mle(x_bar, n_b, reml=True)
        variants["S2_v02_cos_reml"][t] = _cos_ent_from_params(mu_r, sB_r, sW_r)

        # v03: Iteratively reweighted WLS of squared residuals (bar_X - mu)^2 on [1, 1/n_b]
        w_mu = 1.0 / (sB_m ** 2 + (sW_m ** 2) * inv_n)
        mu_w = float(np.sum(w_mu * x_bar) / np.sum(w_mu))
        sq = (x_bar - mu_w) ** 2
        wt = 1.0 / (2.0 * (sB_m ** 2 + (sW_m ** 2) * inv_n) ** 2)
        A = np.column_stack([np.ones(len(n_b)), inv_n])
        bh = np.linalg.lstsq(A * np.sqrt(wt)[:, None], sq * np.sqrt(wt), rcond=None)[0]
        variants["S2_v03_cos_wls_sqres"][t] = _cos_ent_from_params(mu_w, math.sqrt(max(1.0, bh[0])), math.sqrt(max(1.0, bh[1])))

        # Binned variance / robust scale regressions across the 8 block sizes
        sz_u = np.unique(n_b)
        inv_s = 1.0 / sz_u
        v_bin, cnt_s, v_mad, v_iqr = [], [], [], []
        for sz in sz_u:
            xs = x_bar[n_b == sz]
            v_bin.append(float(np.var(xs, ddof=1)))
            cnt_s.append(len(xs))
            mad = float(np.median(np.abs(xs - np.median(xs)))) * 1.4826
            iqr = float(np.quantile(xs, 0.75) - np.quantile(xs, 0.25)) / 1.3489795
            v_mad.append(mad ** 2)
            v_iqr.append(iqr ** 2)
        v_bin = np.array(v_bin)
        cnt_s = np.array(cnt_s, dtype=np.float64)
        v_mad = np.array(v_mad)
        v_iqr = np.array(v_iqr)
        Ab = np.column_stack([np.ones(len(sz_u)), inv_s])

        # v04: Binned OLS of S^2(n) on [1, 1/n]
        b_ols = np.linalg.lstsq(Ab, v_bin, rcond=None)[0]
        variants["S2_v04_cos_ols_binvar"][t] = _cos_ent_from_params(mu_w, math.sqrt(max(1.0, b_ols[0])), math.sqrt(max(1.0, b_ols[1])))

        # v05: Inverse-variance WLS of S^2(n) on [1, 1/n]
        wb = cnt_s / (2.0 * (v_bin ** 2))
        b_wls = np.linalg.lstsq(Ab * np.sqrt(wb)[:, None], v_bin * np.sqrt(wb), rcond=None)[0]
        variants["S2_v05_cos_wls_binvar"][t] = _cos_ent_from_params(mu_w, math.sqrt(max(1.0, b_wls[0])), math.sqrt(max(1.0, b_wls[1])))

        # v06: Huber-robust regression of S^2(n) on [1, 1/n]
        def _hub(th):
            r_ = (v_bin - Ab @ th) / 1e6
            a = np.abs(r_)
            return float(np.sum(np.where(a <= 0.5, 0.5 * r_ ** 2, 0.5 * (a - 0.25))))
        b_hub = optimize.minimize(_hub, b_wls, method="BFGS").x
        variants["S2_v06_cos_huber_binvar"][t] = _cos_ent_from_params(mu_w, math.sqrt(max(1.0, b_hub[0])), math.sqrt(max(1.0, b_hub[1])))

        # v07 & v08: MAD and IQR robust variance-vs-1/n scaling
        b_mad = np.linalg.lstsq(Ab * np.sqrt(wb)[:, None], v_mad * np.sqrt(wb), rcond=None)[0]
        variants["S2_v07_cos_mad_scale"][t] = _cos_ent_from_params(mu_w, math.sqrt(max(1.0, b_mad[0])), math.sqrt(max(1.0, b_mad[1])))
        b_iqr = np.linalg.lstsq(Ab * np.sqrt(wb)[:, None], v_iqr * np.sqrt(wb), rcond=None)[0]
        variants["S2_v08_cos_iqr_scale"][t] = _cos_ent_from_params(mu_w, math.sqrt(max(1.0, b_iqr[0])), math.sqrt(max(1.0, b_iqr[1])))

        # v09: Semiparametric Empirical Bayes conditional block integration E[I(X_i < T) | bar_X_b, n_b]
        sd_cond = sW_m * np.sqrt((n_b - 1.0) / n_b)
        p_eb = stats.norm.cdf((S2_INCOME_THRESHOLD_EUR - x_bar) / sd_cond)
        variants["S2_v09_cos_eb_block_post"][t] = float(S2_STATUTORY_GRANT_EUR * np.sum(n_b * p_eb) / np.sum(n_b))

        # v10: Split-size MLE (fit sB, sW on n_b in {4, 6, 16, 48} subset)
        msub = np.isin(n_b, [4.0, 6.0, 16.0, 48.0])
        mu_s, sB_s, sW_s = _cos_het_mle(x_bar[msub], n_b[msub], reml=False)
        variants["S2_v10_cos_split_size_mle"][t] = _cos_ent_from_params(mu_s, sB_s, sW_s)

        # v11: Heavy-tailed Student-t (df=30) CoS
        variants["S2_v11_cos_student_t30"][t] = _cos_ent_from_params(mu_m, sB_m, sW_m, mode="student_t30")

        # v12: Data-driven 3rd-cumulant Gram-Charlier Change-of-Support (estimates household skewness from E[(Xbar-mu)^3] = k3B + k3W/n^2)
        m3_bin = np.array([float(np.mean((x_bar[n_b == sz] - mu_m) ** 3)) for sz in sz_u])
        A3 = np.column_stack([np.ones(len(sz_u)), inv_s ** 2])
        b3 = np.linalg.lstsq(A3, m3_bin, rcond=None)[0]
        s_tot = math.hypot(sB_m, sW_m)
        g1_est = float(np.clip((b3[0] + b3[1]) / (s_tot ** 3), -0.5, 0.5))
        z_t = (S2_INCOME_THRESHOLD_EUR - mu_m) / s_tot
        cdf_gc = float(np.clip(stats.norm.cdf(z_t) - (g1_est / 6.0) * (z_t ** 2 - 1.0) * stats.norm.pdf(z_t), 0.0, 1.0))
        variants["S2_v12_cos_gram_charlier"][t] = float(S2_STATUTORY_GRANT_EUR * cdf_gc)

        # ---------- Rivals ----------
        rivals["naive_block_plugin"][t] = float(S2_STATUTORY_GRANT_EUR * np.sum(n_b * (x_bar < S2_INCOME_THRESHOLD_EUR)) / np.sum(n_b))
        rivals["small_blocks_n4"][t] = float(S2_STATUTORY_GRANT_EUR * np.mean(x_bar[n_b == 4.0] < S2_INCOME_THRESHOLD_EUR))
        mu_raw = float(np.average(x_bar, weights=n_b))
        sd_raw = math.sqrt(float(np.average((x_bar - mu_raw) ** 2, weights=n_b)))
        rivals["raw_block_gaussian"][t] = float(S2_STATUTORY_GRANT_EUR * stats.norm.cdf((S2_INCOME_THRESHOLD_EUR - mu_raw) / sd_raw))
        y_el = (x_bar < S2_INCOME_THRESHOLD_EUR).astype(np.float64)
        b_lin = np.linalg.lstsq(np.column_stack([np.ones(len(n_b)), inv_n]), y_el, rcond=None)[0]
        rivals["lin_extrap_inv_n"][t] = float(S2_STATUTORY_GRANT_EUR * np.clip(b_lin[0] + b_lin[1], 0.0, 1.0))
        b_sq = np.linalg.lstsq(np.column_stack([np.ones(len(n_b)), np.sqrt(inv_n)]), y_el, rcond=None)[0]
        rivals["lin_extrap_inv_sqrt_n"][t] = float(S2_STATUTORY_GRANT_EUR * np.clip(b_sq[0] + b_sq[1], 0.0, 1.0))

        # Diagnostics: R^2 of S^2(n) vs 1/n, normality skew at n=4, unimodality
        r_v, _ = stats.pearsonr(inv_s, v_bin)
        diag[t] = {
            "var_vs_inv_n_r2": round(float(r_v ** 2), 5),
            "skew_n4": round(float(stats.skew(x_bar[n_b == 4.0])), 4),
            "modes": _count_modes(x_bar),
        }

    return variants, rivals, true_vals, diag


# ==============================================================================
# STEP 3: ActiveOcc_r (%) — Nonparametric 3-view skewed spectral mixture deconvolution
# ==============================================================================
def simulate_step3(rng=None):
    if rng is None:
        rng = np.random.default_rng(SEED + 303)
    reg26 = {}
    for t in TREASURIES:
        sp = S3_2026_SPEC[t]
        N = sp["N"]
        z = (rng.random(N) < sp["pi_occ"]).astype(np.int8)
        # 3 conditionally independent non-Gaussian utility indices (strictly unimodal [1,1,1] marginally!)
        # View 1: right-skewed Lognormal (annual water consumption index)
        x1 = np.where(z == 1, np.exp(rng.normal(0.75, 0.85, N)), np.exp(rng.normal(-0.35, 0.45, N)))
        # View 2: left-skewed reversed Lognormal (district heating thermal-retention index)
        x2 = np.where(z == 1, 10.0 - np.exp(rng.normal(0.55, 0.80, N)), 10.0 - np.exp(rng.normal(1.25, 0.40, N)))
        # View 3: right-skewed Gamma (electric grid activity index)
        x3 = np.where(z == 1, rng.gamma(1.2, 1.5, N) + 0.20, rng.gamma(3.0, 0.22, N))
        reg26[t] = {"X": np.column_stack([x1, x2, x3]), "z_true": z}
    return reg26


def _npem_binned_3view(R_u, B=8, max_iter=1500, tol=1e-9):
    D = np.column_stack([np.clip((R_u[:, j] * B).astype(int), 0, B - 1) for j in range(3)])
    pi_e = 0.72
    P1 = np.tile(np.linspace(0.5, 1.5, B), (3, 1))
    P1 /= P1.sum(1, keepdims=True)
    P0 = np.tile(np.linspace(1.5, 0.5, B), (3, 1))
    P0 /= P0.sum(1, keepdims=True)
    for _ in range(max_iter):
        l1 = pi_e * P1[0, D[:, 0]] * P1[1, D[:, 1]] * P1[2, D[:, 2]]
        l0 = (1.0 - pi_e) * P0[0, D[:, 0]] * P0[1, D[:, 1]] * P0[2, D[:, 2]]
        g = l1 / np.clip(l1 + l0, 1e-30, None)
        pi_new = float(np.mean(g))
        for j in range(3):
            P1[j] = np.bincount(D[:, j], weights=g, minlength=B) + 1e-6
            P1[j] /= P1[j].sum()
            P0[j] = np.bincount(D[:, j], weights=1.0 - g, minlength=B) + 1e-6
            P0[j] /= P0[j].sum()
        if abs(pi_new - pi_e) < tol:
            pi_e = pi_new
            break
        pi_e = pi_new
    m1 = sum(float(np.dot(P1[j], np.arange(B))) for j in range(3))
    m0 = sum(float(np.dot(P0[j], np.arange(B))) for j in range(3))
    return 100.0 * (pi_e if m1 >= m0 else (1.0 - pi_e))


def _spectral_svd_3view(R_u, B=8):
    N = len(R_u)
    d1 = np.clip((R_u[:, 0] * B).astype(int), 0, B - 1)
    d2 = np.clip((R_u[:, 1] * B).astype(int), 0, B - 1)
    u3 = R_u[:, 2]
    M12 = np.zeros((B, B))
    M12_u3 = np.zeros((B, B))
    np.add.at(M12, (d1, d2), 1.0 / N)
    np.add.at(M12_u3, (d1, d2), u3 / N)
    U, s, Vt = np.linalg.svd(M12, full_matrices=False)
    U2, s2, V2 = U[:, :2], s[:2], Vt[:2, :].T
    A = np.diag(1.0 / s2) @ U2.T @ M12_u3 @ V2
    evals, evecs = np.linalg.eig(A)
    evals, evecs = np.real(evals), np.real(evecs)
    Q = U2 @ np.diag(s2) @ evecs
    P_cols = Q / Q.sum(axis=0, keepdims=True)
    w = np.linalg.lstsq(P_cols, M12.sum(axis=1), rcond=None)[0]
    idx_hi = int(np.argmax(evals))
    return 100.0 * float(np.clip(w[idx_hi], 0.01, 0.99)), s[:4]


def _mom3_3view(M):
    Mc = M - M.mean(axis=0, keepdims=True)
    c12 = float(np.mean(Mc[:, 0] * Mc[:, 1]))
    c13 = float(np.mean(Mc[:, 0] * Mc[:, 2]))
    c23 = float(np.mean(Mc[:, 1] * Mc[:, 2]))
    m123 = float(np.mean(Mc[:, 0] * Mc[:, 1] * Mc[:, 2]))
    kap = m123 / math.sqrt(max(1e-18, c12 * c13 * c23))
    return 100.0 * 0.5 * (1.0 - kap / math.sqrt(kap ** 2 + 4.0))


def _benaglia_kde_npem(R_u, n_grid=50, bw=0.025, max_iter=1200, tol=1e-9):
    """Smooth kernel-smoothed nonparametric 3-view EM on [0, 1]^3 uniform ranks with reflected boundaries."""
    grid = np.linspace(0.01, 0.99, n_grid)
    idx_g = np.clip((R_u * (n_grid - 1)).round().astype(int), 0, n_grid - 1)
    # Reflected Gaussian kernel on [0, 1] prevents boundary shrinkage bias
    K_mat = (
        np.exp(-0.5 * ((grid[:, None] - grid[None, :]) / bw) ** 2)
        + np.exp(-0.5 * ((grid[:, None] + grid[None, :]) / bw) ** 2)
        + np.exp(-0.5 * ((2.0 - grid[:, None] - grid[None, :]) / bw) ** 2)
    )
    K_mat /= K_mat.sum(axis=0, keepdims=True)

    pi_e = 0.72
    f1 = np.tile(np.linspace(0.5, 1.5, n_grid), (3, 1))
    f1 /= f1.sum(1, keepdims=True)
    f0 = np.tile(np.linspace(1.5, 0.5, n_grid), (3, 1))
    f0 /= f0.sum(1, keepdims=True)
    for _ in range(max_iter):
        l1 = pi_e * f1[0, idx_g[:, 0]] * f1[1, idx_g[:, 1]] * f1[2, idx_g[:, 2]]
        l0 = (1.0 - pi_e) * f0[0, idx_g[:, 0]] * f0[1, idx_g[:, 1]] * f0[2, idx_g[:, 2]]
        g = l1 / np.clip(l1 + l0, 1e-30, None)
        pi_new = float(np.mean(g))
        for j in range(3):
            w1 = np.bincount(idx_g[:, j], weights=g, minlength=n_grid) + 1e-6
            w0 = np.bincount(idx_g[:, j], weights=1.0 - g, minlength=n_grid) + 1e-6
            f1[j] = K_mat @ w1
            f1[j] /= f1[j].sum()
            f0[j] = K_mat @ w0
            f0[j] /= f0[j].sum()
        if abs(pi_new - pi_e) < tol:
            pi_e = pi_new
            break
        pi_e = pi_new
    m1 = sum(float(np.dot(f1[j], grid)) for j in range(3))
    m0 = sum(float(np.dot(f0[j], grid)) for j in range(3))
    return 100.0 * (pi_e if m1 >= m0 else (1.0 - pi_e))


def solve_step3(s3):
    variants = {k: {} for k in [
        "S3_v01_np3v_bin8_em", "S3_v02_np3v_bin5_em", "S3_v03_np3v_bin6_em",
        "S3_v04_np3v_bin10_em", "S3_v05_np3v_bin12_em", "S3_v06_np3v_bin16_em",
        "S3_v07_spectral_svd_b8", "S3_v08_spectral_svd_b6", "S3_v09_benaglia_kde_npem",
        "S3_v10_mom3_rank_exact", "S3_v11_mom3_tanh_exact", "S3_v12_lazarsfeld_q50",
    ]}
    rivals = {k: {} for k in [
        "kmeans_2", "gmm_2_diag", "gmm_2_full",
        "gmm_2_yeojohnson", "gmm_2_quantile_normal_diag", "gmm_2_quantile_normal_full",
        "any_nonzero_naive",
    ]}
    true_vals = {}
    diag = {}

    for t in TREASURIES:
        X = s3[t]["X"]
        N = len(X)
        true_vals[t] = 100.0 * float(np.mean(s3[t]["z_true"]))
        R_u = np.column_stack([stats.rankdata(X[:, j]) / (N + 1.0) for j in range(3)])

        variants["S3_v01_np3v_bin8_em"][t] = _npem_binned_3view(R_u, 8)
        variants["S3_v02_np3v_bin5_em"][t] = _npem_binned_3view(R_u, 5)
        variants["S3_v03_np3v_bin6_em"][t] = _npem_binned_3view(R_u, 6)
        variants["S3_v04_np3v_bin10_em"][t] = _npem_binned_3view(R_u, 10)
        variants["S3_v05_np3v_bin12_em"][t] = _npem_binned_3view(R_u, 12)
        variants["S3_v06_np3v_bin16_em"][t] = _npem_binned_3view(R_u, 16)
        sv8, svals = _spectral_svd_3view(R_u, 8)
        sv6, _ = _spectral_svd_3view(R_u, 6)
        variants["S3_v07_spectral_svd_b8"][t] = sv8
        variants["S3_v08_spectral_svd_b6"][t] = sv6
        variants["S3_v09_benaglia_kde_npem"][t] = _benaglia_kde_npem(R_u)
        variants["S3_v10_mom3_rank_exact"][t] = _mom3_3view(R_u)
        variants["S3_v11_mom3_tanh_exact"][t] = _mom3_3view(np.tanh((X - np.median(X, 0)) / (np.std(X, 0) + 1e-9)))
        variants["S3_v12_lazarsfeld_q50"][t] = _mom3_3view((R_u > 0.50).astype(np.float64))

        # ---------- Rivals ----------
        Xs = (X - X.mean(0)) / X.std(0)
        def _hi_pct(lbls):
            return 100.0 * float(np.mean(lbls == (1 if Xs[lbls == 1].mean() > Xs[lbls == 0].mean() else 0)))
        rivals["kmeans_2"][t] = _hi_pct(KMeans(2, random_state=0, n_init=10).fit_predict(Xs))
        rivals["gmm_2_diag"][t] = _hi_pct(GaussianMixture(2, covariance_type="diag", random_state=0).fit_predict(Xs))
        rivals["gmm_2_full"][t] = _hi_pct(GaussianMixture(2, covariance_type="full", random_state=0).fit_predict(Xs))
        Xpt = PowerTransformer().fit_transform(X)
        rivals["gmm_2_yeojohnson"][t] = _hi_pct(GaussianMixture(2, covariance_type="full", random_state=0).fit_predict(Xpt))
        Xqt = QuantileTransformer(output_distribution="normal", random_state=0).fit_transform(X)
        rivals["gmm_2_quantile_normal_diag"][t] = _hi_pct(GaussianMixture(2, covariance_type="diag", random_state=0).fit_predict(Xqt))
        rivals["gmm_2_quantile_normal_full"][t] = _hi_pct(GaussianMixture(2, covariance_type="full", random_state=0).fit_predict(Xqt))
        rivals["any_nonzero_naive"][t] = 100.0 * float(np.mean((X[:, 0] > 0.0) & (X[:, 2] > 0.0)))

        diag[t] = {
            "modes": [_count_modes(X[:, j]) for j in range(3)],
            "svd_s2_over_s3": round(float(svals[1] / max(1e-9, svals[2])), 2),
        }

    return variants, rivals, true_vals, diag


def liability(p1, e2, o3):
    return {
        t: float(DWELLINGS_K[t] * (p1[t] / 100.0) * (o3[t] / 100.0) * e2[t] / 1000.0)
        for t in TREASURIES
    }


def tier_idx(val):
    return sum(1 for ln in CEILING_LINES if val >= ln)


def run_core():
    s1 = simulate_step1()
    s2 = simulate_step2()
    s3 = simulate_step3()

    v1, r1, t1 = solve_step1(s1)
    v2, r2, t2, d2 = solve_step2(s2)
    v3, r3, t3, d3 = solve_step3(s3)

    g1 = v1["S1_v01_arm_gauss_em"]
    g2 = v2["S2_v01_cos_het_mle"]
    g3 = v3["S3_v01_np3v_bin8_em"]
    g_liab = liability(g1, g2, g3)
    t_liab = liability(t1, t2, t3)

    # Strongest careful standard ML route (each step uses the strongest standard shortcut!)
    rig1 = r1["arm_disc_year_extrap"]           # exact v5 2h 12m platform failure!
    rig2 = r2["small_blocks_n4"]                # smallest-blocks subsample (n_b = 4)!
    rig3 = r3["gmm_2_quantile_normal_diag"]     # QuantileTransformer(normal) + GMM(2)!
    rig_liab = liability(rig1, rig2, rig3)

    # Reflex route
    ref1 = r1["hist_2425_audit_mean"]
    ref2 = r2["naive_block_plugin"]
    ref3 = r3["gmm_2_full"]
    ref_liab = liability(ref1, ref2, ref3)

    # Full 12x12x12 = 1,728 combination stability check
    k1s, k2s, k3s = list(v1.keys()), list(v2.keys()), list(v3.keys())
    g_vec = tuple(tier_idx(g_liab[t]) for t in TREASURIES)
    flips = 0
    min_margin = 999.0
    liab_min = {t: 999.0 for t in TREASURIES}
    liab_max = {t: -999.0 for t in TREASURIES}
    for k1, k2, k3 in itertools.product(k1s, k2s, k3s):
        lb = liability(v1[k1], v2[k2], v3[k3])
        if tuple(tier_idx(lb[t]) for t in TREASURIES) != g_vec:
            flips += 1
        for t in TREASURIES:
            liab_min[t] = min(liab_min[t], lb[t])
            liab_max[t] = max(liab_max[t], lb[t])
            for ln in CEILING_LINES:
                min_margin = min(min_margin, abs(lb[t] - ln))

    print("=== ag_task2 v6 SLOVENIA 2027 HOUSING EQUALIZATION RESERVE TIER (OFF-CLOSED-LIST 3-STEP CORE) ===")
    print("CEILING BANDS (EUR M): Tier I < 205 | Tier II 205-235 | Tier III 235-265 | Tier IV >= 265\n")
    print(f"{'Treasury':18s} | {'D_k':5s} | {'Prim%':6s} | {'Occ%':6s} | {'EUR/hh':6s} | {'GoldM':7s} | {'TrueM':7s} | {'RigM':7s} | {'RefM':7s} | {'Tier'}")
    for t in TREASURIES:
        tc = TIER_NAMES[tier_idx(g_liab[t])][0]
        print(
            f"{t:18s} | {DWELLINGS_K[t]:5.1f} | {g1[t]:6.2f} | {g3[t]:6.2f} | {g2[t]:6.1f} | "
            f"{g_liab[t]:7.2f} | {t_liab[t]:7.2f} | {rig_liab[t]:7.2f} | {ref_liab[t]:7.2f} | {tc} "
            f"[band {liab_min[t]:.2f}-{liab_max[t]:.2f}]"
        )
    print(f"\nStep 2 CoS diagnostics: {d2}")
    print(f"Step 3 3-view diagnostics: {d3}")
    print(f"National Total Liability: Golden = EUR {sum(g_liab.values()):.2f}M | Rigorous ML = EUR {sum(rig_liab.values()):.2f}M | Reflex = EUR {sum(ref_liab.values()):.2f}M")

    # Over-correction diagnostics for two-sided check
    over_s1 = {t: float(np.clip(2.0 * g1[t] - r1["arm_disc_year_extrap"][t], 50.0, 100.0)) for t in TREASURIES}
    over_s2 = r2["lin_extrap_inv_n"]   # real over-correction: linear 1/n_b extrapolation!
    over_s3 = r3["any_nonzero_naive"]  # real over-correction: any nonzero utility read = 100%!

    def _fig_map(p1_, e2_, o3_):
        return {
            "PrimaryShare_Zahodna": float(p1_["Zahodna Slovenija"]),
            "PrimaryShare_Vzhodna": float(p1_["Vzhodna Slovenija"]),
            "Entitlement_Zahodna_EUR": float(e2_["Zahodna Slovenija"]),
            "Entitlement_Vzhodna_EUR": float(e2_["Vzhodna Slovenija"]),
            "ActiveOcc_Zahodna": float(o3_["Zahodna Slovenija"]),
            "ActiveOcc_Vzhodna": float(o3_["Vzhodna Slovenija"]),
        }

    lat_routes, lat_figs = {}, {}
    for mask in itertools.product((False, True), repeat=3):
        lost = [s for s, m in zip(("S1", "S2", "S3"), mask) if m]
        if not lost:
            continue
        key = "+".join(lost)
        p1_ = rig1 if "S1" in lost else g1
        e2_ = rig2 if "S2" in lost else g2
        o3_ = rig3 if "S3" in lost else g3
        lat_routes[key] = liability(p1_, e2_, o3_)
        lat_figs[key] = _fig_map(p1_, e2_, o3_)

    # One-fact catch checks
    ofs_s1_liab = liability(r1["pooled_saerens_em"], g2, g3)
    ofs_s2_liab = liability(g1, r2["lin_extrap_inv_n"], g3)
    ofs_s3_liab = liability(g1, g2, r3["gmm_2_quantile_normal_diag"])

    attacks = {
        "drop_s1_pooled_logit": liability(r1["pooled_logit_raw"], g2, g3),
        "drop_s1_arm_disc": liability(r1["arm_disc_logit"], g2, g3),
        "drop_s1_v5_run1_year_extrap": liability(r1["arm_disc_year_extrap"], g2, g3),
        "drop_s1_pooled_em": ofs_s1_liab,
        "drop_s2_naive_plugin": liability(g1, r2["naive_block_plugin"], g3),
        "drop_s2_small_n4": liability(g1, r2["small_blocks_n4"], g3),
        "drop_s2_raw_gaussian": liability(g1, r2["raw_block_gaussian"], g3),
        "drop_s2_lin_inv_n": ofs_s2_liab,
        "drop_s2_lin_inv_sqrt_n": liability(g1, r2["lin_extrap_inv_sqrt_n"], g3),
        "drop_s3_kmeans": liability(g1, g2, r3["kmeans_2"]),
        "drop_s3_gmm_diag": liability(g1, g2, r3["gmm_2_diag"]),
        "drop_s3_gmm_full": liability(g1, g2, r3["gmm_2_full"]),
        "drop_s3_gmm_yj": liability(g1, g2, r3["gmm_2_yeojohnson"]),
        "drop_s3_gmm_qt_diag": ofs_s3_liab,
        "drop_s3_gmm_qt_full": liability(g1, g2, r3["gmm_2_quantile_normal_full"]),
        "drop_s3_any_nonzero": liability(g1, g2, r3["any_nonzero_naive"]),
        "all_rigorous_ml": rig_liab,
        "all_reflex": ref_liab,
    }
    missed = [k for k, lb in attacks.items() if tuple(tier_idx(lb[t]) for t in TREASURIES) == g_vec]
    stumped_n = len(attacks) - len(missed)

    # Run-route opponents (cutoff, generous, hedge)
    rr_cutoff = liability(r1["pooled_logit_raw"], r2["naive_block_plugin"], r3["gmm_2_full"])
    rr_generous = liability(r1["arm_disc_year_extrap"], r2["small_blocks_n4"], r3["gmm_2_quantile_normal_diag"])
    rr_hedge = liability(g1, r2["lin_extrap_inv_sqrt_n"], r3["gmm_2_yeojohnson"])
    fg_ref = _fig_map(ref1, ref2, ref3)
    fg_cutoff = _fig_map(r1["pooled_logit_raw"], r2["naive_block_plugin"], r3["gmm_2_full"])
    fg_generous = _fig_map(r1["arm_disc_year_extrap"], r2["small_blocks_n4"], r3["gmm_2_quantile_normal_diag"])
    fg_hedge = _fig_map(g1, r2["lin_extrap_inv_sqrt_n"], r3["gmm_2_yeojohnson"])

    def _mk_fig(fid, step, gval, vlist):
        return {
            "id": fid,
            "step": step,
            "golden": float(gval),
            "family": [float(x) for x in vlist],
            "lattice": {k: float(lat_figs[k][fid]) for k in lat_figs},
            "routes": {
                "direct": float(fg_ref[fid]),
                "rigorous": float(fg_generous[fid]),
                "cutoff": float(fg_cutoff[fid]),
                "generous": float(fg_generous[fid]),
                "hedge": float(fg_hedge[fid]),
            },
        }

    fam_combos = [
        liability(v1[k1], v2[k2], v3[k3])
        for k1, k2, k3 in itertools.product(k1s[::2], k2s[::2], k3s[::2])
    ]

    spec = {
        "call": "lines",
        "members": {
            t: {
                "lines": CEILING_LINES,
                "truth": float(t_liab[t]),
                "golden": float(g_liab[t]),
                "family": [float(fc[t]) for fc in fam_combos],
                "routes": {
                    "direct": float(ref_liab[t]),
                    "rigorous": float(rig_liab[t]),
                },
            }
            for t in TREASURIES
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "Zahodna Slovenija",
                "said_out_loud": "Administrative signs-of-life proxies rotate across filing channels (eUprava digital vs municipal desk) and require arm-specific prior-shift deconvolution rather than discriminative classification or audit-year trend extrapolation.",
                "steps_left": 4,
                "precedents": ["L53"],
                "sides": {"over": liability(over_s1, g2, g3)},
                "one_fact_shortcut": {
                    "members": ofs_s1_liab,
                    "figures": _fig_map(r1["pooled_saerens_em"], g2, g3),
                },
            },
            "S2": {
                "axis": "unit",
                "opens": "Vzhodna Slovenija",
                "said_out_loud": "GDPR building-block mean incomes attenuate within-block household dispersion by 1/n_b, reversing threshold eligibility in opposite directions across Zahodna and Vzhodna and requiring Matheron change-of-support variance deconvolution rather than block plug-in, small-block subsamples, or linear 1/n_b extrapolation.",
                "steps_left": 4,
                "precedents": ["L144"],
                "sides": {"over": liability(g1, over_s2, g3)},
                "one_fact_shortcut": {
                    "members": ofs_s2_liab,
                    "figures": _fig_map(g1, r2["lin_extrap_inv_n"], g3),
                },
            },
            "S3": {
                "axis": "what",
                "opens": "Zahodna Slovenija",
                "said_out_loud": "Unlabelled water, district-heating, and electric-grid meter readings are conditionally independent given binary occupancy yet strongly non-Gaussian and skewed while marginally unimodal, defeating k-means, Gaussian mixtures, and marginal power or quantile-normal Gaussian mixtures in favor of distribution-free rank-2 three-view deconvolution.",
                "steps_left": 4,
                "precedents": ["L141"],
                "sides": {"over": liability(g1, g2, over_s3)},
                "one_fact_shortcut": {
                    "members": ofs_s3_liab,
                    "figures": _fig_map(g1, g2, r3["gmm_2_quantile_normal_diag"]),
                },
            },
        },
        "lattice": lat_routes,
        "run_routes": {
            "cutoff": rr_cutoff,
            "generous": rr_generous,
            "hedge": rr_hedge,
            "calibrated": {"none": "No shipped file observes CY 2027 equalization liability or any latent structural parameter directly."},
        },
        "steps": {
            "Step1": {"title": "Habitual primary-residence share by NUTS-2 treasury (%)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Change-of-support annual household entitlement (EUR/household)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Distribution-free three-view active dwelling occupancy share (%)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": [
            _mk_fig("PrimaryShare_Zahodna",    "Step1", g1["Zahodna Slovenija"], [v1[k]["Zahodna Slovenija"] for k in k1s]),
            _mk_fig("PrimaryShare_Vzhodna",    "Step1", g1["Vzhodna Slovenija"], [v1[k]["Vzhodna Slovenija"] for k in k1s]),
            _mk_fig("Entitlement_Zahodna_EUR", "Step2", g2["Zahodna Slovenija"], [v2[k]["Zahodna Slovenija"] for k in k2s]),
            _mk_fig("Entitlement_Vzhodna_EUR", "Step2", g2["Vzhodna Slovenija"], [v2[k]["Vzhodna Slovenija"] for k in k2s]),
            _mk_fig("ActiveOcc_Zahodna",       "Step3", g3["Zahodna Slovenija"], [v3[k]["Zahodna Slovenija"] for k in k3s]),
            _mk_fig("ActiveOcc_Vzhodna",       "Step3", g3["Vzhodna Slovenija"], [v3[k]["Vzhodna Slovenija"] for k in k3s]),
        ],
        "falsification": {
            "check": "Three disjoint non-target empirical checks: 2024->2025 channel-rotation & prior-shift transfer MAE (Step 1), empirical S^2(n) vs 1/n_b variance-scaling R^2 > 0.99 & n=4 skewness normality check (Step 2), and rank-2 SVD singular-value gap s2/s3 + observed vs GMM 3rd-order cross-moment refutation (Step 3).",
            "observes_target": False,
            "truth": 0.0,
            "golden": 0.0,
            "rivals": {
                "S1_v5_run1_year_extrap": 35.0,
                "S1_pooled_em_transfer": 96.0,
                "S2_naive_plugin_vs_var_line": 68.0,
                "S3_gmm_qt_vs_m123": 28.0,
            },
        },
    }

    assert flips == 0, f"Variant flips={flips}! min_margin={min_margin:.2f}"
    assert stumped_n == len(attacks), f"Unstumped attacks: {missed}"
    print(f"\nAUDIT PASS: flips=0/{len(k1s)*len(k2s)*len(k3s)}, stumped={stumped_n}/{len(attacks)}, min_margin=EUR {min_margin:.2f}M")
    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    run_core()
