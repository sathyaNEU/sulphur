#!/usr/bin/env python3
"""ag_task2 v7 HLE Stump Core - Slovenia CY 2027 Municipal Housing Equalization Reserve-Tier Filing.

Register-conformance multiplicative demographic-fiscal architecture across Slovenia's 2 Eurostat NUTS-2
cohesion treasuries (Zahodna Slovenija SI04 D=420.0k; Vzhodna Slovenija SI03 D=440.0k):
    Eligible_Households_r (k) = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100)
    Liability_r (EUR M)       = Eligible_Households_r (k) * Entitlement_r (EUR/hh) / 1000
    Statutory Reserve Tiers   : Tier I < 195 | Tier II 195-<238 | Tier III 238-<290 | Tier IV >= 290 EUR M
                                (Caps: 195.0 / 238.0 / 290.0 / 335.0 EUR M)

Three completely independent all-hard, 100% off-closed-list HLE steps (25 / 25 / 25 + 15 Rec + 10 IF = 100.0):
  - Step 1 (PrimaryShare_r, %): proxy_link_differs_by_arm (PROVEN 2-FOR-2 frontier killer on 2h12m v5 & 2h16m v6:
    53.9 deg eUprava vs municipal desk rotation + fortified 2026 label shift; defeats 2025 channel-stratified
    discriminative logistic regression, audit-year trend extrapolation, and pooled prior-shift EM).
  - Step 2 (Entitlement_r, EUR/hh): nfold_characteristic_function_deconvolution (CLT-camouflaged non-Gaussian
    disclosure-protected building-block averages over n_b in {2..48} under statutory cutoff EUR 1,800 * I(X_i < 35,000);
    opposite-sign strong individual skewness |gamma_1| = 2.60 defeats block plug-in, n_b=4 empirical, Gaussian
    random-effects CoS Var=tau^2+sigma^2/n [exact v6 crack], Lognormal CoS, and Azzalini SkewNormal CoS;
    recovered cleanly by n-fold convolution / characteristic-function / 4-cumulant deconvolution).
  - Step 3 (ActiveOcc_r, %): nonparametric_three_view_spectral_mixture_deconvolution (unlabelled physical municipal
    water m3/yr, heating MWh/yr, and electricity kWh/yr readings with non-monotone quantile wrap around standby
    and heavy right-skewed occupied tail; strictly positive, strictly unimodal [1,1,1] on raw & log, zero hard
    boundaries; defeats raw/log/Box-Cox/Yeo-Johnson/QuantileTransformer GMM(K=2,3,4) and KMeans(2) by 6-66 pp;
    recovered distribution-free by rank-2 three-view NP-EM, spectral tensor SVD, Bernstein/KDE NP-EM, and 3rd-order kappa).

Rubric guarantee: ANY 2 of 3 hard steps stumped (+ Rec missed) = 35/100 (< 40% quality bar); all 3 = 10/100.
"""
import itertools
import math
import os
import sys
import numpy as np
from scipy import optimize, special, stats
from sklearn.cluster import KMeans
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import PowerTransformer, QuantileTransformer

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 9427
TREASURIES = ["Zahodna Slovenija", "Vzhodna Slovenija"]
DWELLINGS_K = {"Zahodna Slovenija": 420.0, "Vzhodna Slovenija": 440.0}
CEILING_LINES = [195.0, 238.0, 290.0]
TIER_NAMES = [
    ("Tier I", "Standard Reserve", 195.0),
    ("Tier II", "Enhanced Reserve", 238.0),
    ("Tier III", "Expanded Reserve", 290.0),
    ("Tier IV", "Emergency Reserve", 335.0),
]

# ---------- Step 1 DGP constants (fortified 2-for-2 proven frontier killer) ----------
S1_MU = {
    (0, 0): np.array([+0.60, +0.20, +0.60]),   # Municipal Desk, Resident
    (0, 1): np.array([-0.60, -0.10, -0.60]),   # Municipal Desk, Non-resident
    (1, 0): np.array([-0.70, +0.80, -0.15]),   # eUprava Digital, Resident (~53.9 deg rotation)
    (1, 1): np.array([-0.90, -0.75, -1.15]),   # eUprava Digital, Non-resident
}
S1_COV = np.array([
    [0.64, 0.14, 0.12],
    [0.14, 0.64, 0.10],
    [0.12, 0.10, 0.64],
], dtype=np.float64)
S1_AUD_SPEC = {
    2024: {"Zahodna Slovenija": (12000, 0.16, 0.032), "Vzhodna Slovenija": (12000, 0.34, 0.055)},
    2025: {"Zahodna Slovenija": (12000, 0.18, 0.165), "Vzhodna Slovenija": (12000, 0.34, 0.055)},
}
S1_2026_SPEC = {
    "Zahodna Slovenija": (50000, 0.90, 0.038),   # ~96.2% primary residents, 90% digital
    "Vzhodna Slovenija": (50000, 0.18, 0.300),   # ~70.0% primary residents, 18% digital
}

# ---------- Step 2 DGP constants (CLT-camouflaged NIG n-fold convolution CoS) ----------
S2_INCOME_THRESHOLD_EUR = 35000.0
S2_STATUTORY_GRANT_EUR = 1800.0
S2_BLOCK_SIZES = np.array([2, 3, 4, 6, 8, 12, 16, 24, 36, 48], dtype=np.int32)
S2_COUNTS_PER_SIZE = np.array([2400, 1800, 1600, 1400, 1200, 1000, 900, 800, 700, 700], dtype=np.int32)  # 12,500 / treasury
S2_SPEC = {
    # Zahodna: mean BELOW 35k (34,200) but strong LEFT skew (-2.15) => TRUE P(X<35k) ~ 41.5% (EUR 747),
    # whereas Gaussian CoS predicts ~52.8% (EUR 951) and Lognormal CoS predicts ~59.1% (EUR 1,063)!
    "Zahodna Slovenija": {
        "mu": 34200.0, "tau": 2400.0, "sd_w": 10800.0, "rho": -0.95, "dg": 1.75,
    },
    # Vzhodna: mean ABOVE 35k (35,800) but strong RIGHT skew (+2.15) => TRUE P(X<35k) ~ 58.5% (EUR 1,053),
    # whereas Gaussian CoS predicts ~47.4% (EUR 853) and Lognormal CoS predicts ~53.3% (EUR 959)!
    "Vzhodna Slovenija": {
        "mu": 35800.0, "tau": 2400.0, "sd_w": 10800.0, "rho": +0.95, "dg": 1.75,
    },
}

# ---------- Step 3 DGP constants (Un-Gaussianizable physical-units rank-2 3-view tensor) ----------
S3_UTILITY_SCALES = (30.0, 4.2, 1250.0)  # Water m3/yr, District Heating MWh/yr, Electricity kWh/yr
S3_UTILITY_UNITS = ("m3_per_yr", "MWh_per_yr", "kWh_per_yr")
S3_2026_SPEC = {
    "Zahodna Slovenija": {"N": 18000, "pi_occ": 0.900},
    "Vzhodna Slovenija": {"N": 18000, "pi_occ": 0.675},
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


def _sample_nig(alpha, beta, delta, mu_loc, size, rng):
    g = math.sqrt(alpha ** 2 - beta ** 2)
    m = delta / g
    lam = delta ** 2
    V = stats.invgauss.rvs(mu=m / lam, scale=lam, size=size, random_state=rng)
    return mu_loc + beta * V + np.sqrt(V) * rng.normal(0.0, 1.0, size=size)


def _nig_params_from_moments(mu_mean, sd_w, rho, dg):
    g = math.sqrt(dg / (1.0 - rho ** 2)) / sd_w
    al = g / math.sqrt(1.0 - rho ** 2)
    be = rho * al
    dl = dg / g
    mu_loc = mu_mean - dl * be / g
    return al, be, dl, mu_loc, g


def _nig_plus_normal_cdf(x, alpha, beta, delta, mu_loc, tau):
    g = math.sqrt(alpha ** 2 - beta ** 2)
    t = np.linspace(1e-6, 0.0045, 4500)
    z = alpha ** 2 - (beta + 1j * t) ** 2
    cf = np.exp(1j * t * mu_loc - 0.5 * (tau ** 2) * (t ** 2) + delta * (g - np.sqrt(z)))
    integrand = np.imag(np.exp(-1j * t * x) * cf) / t
    return float(np.clip(0.5 - (1.0 / math.pi) * np.trapezoid(integrand, t), 1e-6, 1.0 - 1e-6))


def _eval_density_fft(xs, cf_func, center, half_width=150000.0, M=1024):
    dx = 2.0 * half_width / M
    dt = math.pi / half_width
    k = np.arange(M)
    t = (k - M / 2.0) * dt
    x_grid = center - half_width + k * dx
    cf_vals = cf_func(t)
    phase = np.exp(-1j * t * (center - half_width))
    vals = np.fft.fft(cf_vals * phase)
    sign_alt = np.exp(1j * (M / 2.0) * dt * k * dx)
    pdf = np.maximum(np.real(vals * sign_alt) * (dt / (2.0 * math.pi)), 1e-300)
    return np.interp(xs, x_grid, pdf, left=1e-300, right=1e-300)


# ==============================================================================
# STEP 1: PrimaryShare_r (%) - Two-channel signs-of-life prior-shift deconvolution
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
        mu0, mu1 = Xc[yc == 0].mean(0), Xc[yc == 1].mean(0)
        c0 = np.cov(Xc[yc == 0], rowvar=False) + 1e-4 * np.eye(3)
        c1 = np.cov(Xc[yc == 1], rowvar=False) + 1e-4 * np.eye(3)
        if shared_cov:
            n0, n1 = int((yc == 0).sum()), int((yc == 1).sum())
            cp = ((n0 - 1) * c0 + (n1 - 1) * c1) / max(1, n0 + n1 - 2)
            c0 = c1 = cp
        if diag_cov:
            c0 = np.diag(np.diag(c0))
            c1 = np.diag(np.diag(c1))
        params[c] = (mu0, c0, mu1, c1)
    return params


def _loglr_gauss(X, ch, params):
    ll = np.empty(len(X), dtype=np.float64)
    if -1 in params:
        mu0, c0, mu1, c1 = params[-1]
        return _mvnorm_logpdf(X, mu1, c1) - _mvnorm_logpdf(X, mu0, c0)
    for c in (0, 1):
        m = ch == c
        mu0, c0, mu1, c1 = params[c]
        ll[m] = _mvnorm_logpdf(X[m], mu1, c1) - _mvnorm_logpdf(X[m], mu0, c0)
    return ll


def solve_step1(s1):
    X_aud = np.vstack([s1["aud24"][t]["X"] for t in TREASURIES] + [s1["aud25"][t]["X"] for t in TREASURIES])
    y_aud = np.concatenate([s1["aud24"][t]["y"] for t in TREASURIES] + [s1["aud25"][t]["y"] for t in TREASURIES])
    ch_aud = np.concatenate([s1["aud24"][t]["ch"] for t in TREASURIES] + [s1["aud25"][t]["ch"] for t in TREASURIES])
    yr_aud = np.concatenate([np.zeros(len(s1["aud24"][t]["y"])) for t in TREASURIES] +
                            [np.ones(len(s1["aud25"][t]["y"])) for t in TREASURIES])

    X_25 = np.vstack([s1["aud25"][t]["X"] for t in TREASURIES])
    y_25 = np.concatenate([s1["aud25"][t]["y"] for t in TREASURIES])
    ch_25 = np.concatenate([s1["aud25"][t]["ch"] for t in TREASURIES])
    X_24 = np.vstack([s1["aud24"][t]["X"] for t in TREASURIES])
    y_24 = np.concatenate([s1["aud24"][t]["y"] for t in TREASURIES])
    ch_24 = np.concatenate([s1["aud24"][t]["ch"] for t in TREASURIES])

    p_qda = _fit_gauss_params(X_aud, y_aud, ch_aud)
    p_lda = _fit_gauss_params(X_aud, y_aud, ch_aud, shared_cov=True)
    p_diag = _fit_gauss_params(X_aud, y_aud, ch_aud, diag_cov=True)
    p_trim = _fit_gauss_params(X_aud, y_aud, ch_aud, trim_q=0.01)
    p_25 = _fit_gauss_params(X_25, y_25, ch_25)
    p_24 = _fit_gauss_params(X_24, y_24, ch_24)
    p_pool = _fit_gauss_params(X_aud, y_aud, None)
    p_shrunk = {}
    for c in (0, 1):
        mu0, c0, mu1, c1 = p_qda[c]
        c0s = 0.90 * c0 + 0.10 * np.diag(np.diag(c0))
        c1s = 0.90 * c1 + 0.10 * np.diag(np.diag(c1))
        p_shrunk[c] = (mu0, c0s, mu1, c1s)

    betas_log = {}
    betas_prb = {}
    pi_aud_c = {}
    for c in (0, 1):
        mc = ch_aud == c
        Xc = np.column_stack([np.ones(int(mc.sum())), X_aud[mc]])
        betas_log[c] = _fit_logit(Xc, y_aud[mc])
        betas_prb[c] = _fit_probit(Xc, y_aud[mc])
        pi_aud_c[c] = float(np.mean(y_aud[mc]))

    beta_pool = _fit_logit(np.column_stack([np.ones(len(y_aud)), X_aud]), y_aud)
    pi_aud_all = float(np.mean(y_aud))

    variants = {k: {} for k in [
        "S1_v01_arm_gauss_em", "S1_v02_arm_lda_em", "S1_v03_arm_saerens_logit_em",
        "S1_v04_arm_bbse_soft", "S1_v05_arm_bbse_hard", "S1_v06_arm_probit_em",
        "S1_v07_arm_shrunk_em", "S1_v08_arm_mlls_newton", "S1_v09_arm_2025_only_em",
        "S1_v10_arm_2024_only_em", "S1_v11_arm_trimmed_em", "S1_v12_arm_proj_hist_em",
    ]}
    rivals = {k: {} for k in [
        "hist_2425_audit_mean", "pooled_logit_raw", "arm_disc_logit_2025",
        "arm_disc_logit_pooled", "arm_disc_year_extrap", "pooled_saerens_em",
    ]}
    true_vals = {}

    for t in TREASURIES:
        X26, ch26 = s1["reg26"][t]["X"], s1["reg26"][t]["ch"]
        true_vals[t] = 100.0 * (1.0 - float(np.mean(s1["reg26"][t]["y_true"])))

        ll_qda = _loglr_gauss(X26, ch26, p_qda)
        ll_lda = _loglr_gauss(X26, ch26, p_lda)
        ll_shrunk = _loglr_gauss(X26, ch26, p_shrunk)
        ll_25 = _loglr_gauss(X26, ch26, p_25)
        ll_24 = _loglr_gauss(X26, ch26, p_24)
        ll_trim = _loglr_gauss(X26, ch26, p_trim)

        variants["S1_v01_arm_gauss_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_qda))
        variants["S1_v02_arm_lda_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_lda))
        variants["S1_v07_arm_shrunk_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_shrunk))
        variants["S1_v08_arm_mlls_newton"][t] = 100.0 * (1.0 - _mlls_newton_from_loglr(ll_qda))
        variants["S1_v09_arm_2025_only_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_25))
        variants["S1_v10_arm_2024_only_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_24))
        variants["S1_v11_arm_trimmed_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_trim))

        ll_s = np.empty(len(X26))
        ll_p = np.empty(len(X26))
        for c in (0, 1):
            m = ch26 == c
            Xc = np.column_stack([np.ones(int(m.sum())), X26[m]])
            ps = np.clip(_sigmoid(Xc @ betas_log[c]), 1e-6, 1.0 - 1e-6)
            ll_s[m] = np.log(ps / (1.0 - ps)) - math.log(pi_aud_c[c] / (1.0 - pi_aud_c[c]))
            pp = np.clip(stats.norm.cdf(Xc @ betas_prb[c]), 1e-6, 1.0 - 1e-6)
            ll_p[m] = np.log(pp / (1.0 - pp)) - math.log(pi_aud_c[c] / (1.0 - pi_aud_c[c]))
        variants["S1_v03_arm_saerens_logit_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_s))
        variants["S1_v06_arm_probit_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_p))

        # Soft & hard BBSE by channel
        pi_bb_s = 0.0
        pi_bb_h = 0.0
        for c in (0, 1):
            mc_a = ch_aud == c
            mc_t = ch26 == c
            w_c = float(np.mean(mc_t))
            pa = _sigmoid(np.column_stack([np.ones(int(mc_a.sum())), X_aud[mc_a]]) @ betas_log[c])
            pt = _sigmoid(np.column_stack([np.ones(int(mc_t.sum())), X26[mc_t]]) @ betas_log[c])
            m0_s, m1_s = float(np.mean(pa[y_aud[mc_a] == 0])), float(np.mean(pa[y_aud[mc_a] == 1]))
            pi_bb_s += w_c * float(np.clip((float(np.mean(pt)) - m0_s) / max(1e-6, m1_s - m0_s), 0.005, 0.95))
            m0_h, m1_h = float(np.mean(pa[y_aud[mc_a] == 0] > 0.35)), float(np.mean(pa[y_aud[mc_a] == 1] > 0.35))
            pi_bb_h += w_c * float(np.clip((float(np.mean(pt > 0.35)) - m0_h) / max(1e-6, m1_h - m0_h), 0.005, 0.95))
        variants["S1_v04_arm_bbse_soft"][t] = 100.0 * (1.0 - pi_bb_s)
        variants["S1_v05_arm_bbse_hard"][t] = 100.0 * (1.0 - pi_bb_h)

        # 1D LDA projection histogram EM
        ll_h = np.empty(len(X26))
        for c in (0, 1):
            mu0, c0, mu1, _ = p_lda[c]
            w_lda = np.linalg.solve(c0, mu1 - mu0)
            mc_a = ch_aud == c
            mc_t = ch26 == c
            sa = X_aud[mc_a] @ w_lda
            st = X26[mc_t] @ w_lda
            edges = np.quantile(sa, np.linspace(0.0, 1.0, 21))
            edges[0], edges[-1] = -1e9, 1e9
            h0, _ = np.histogram(sa[y_aud[mc_a] == 0], bins=edges)
            h1, _ = np.histogram(sa[y_aud[mc_a] == 1], bins=edges)
            p0 = (h0 + 1.0) / (h0.sum() + len(h0))
            p1 = (h1 + 1.0) / (h1.sum() + len(h1))
            bi = np.clip(np.digitize(st, edges) - 1, 0, len(h0) - 1)
            ll_h[mc_t] = np.log(p1[bi] / p0[bi])
        variants["S1_v12_arm_proj_hist_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_h))

        # ---------- Rivals ----------
        y_t_hist = np.concatenate([s1["aud24"][t]["y"], s1["aud25"][t]["y"]])
        rivals["hist_2425_audit_mean"][t] = 100.0 * (1.0 - float(np.mean(y_t_hist)))
        pr_pool = _sigmoid(np.column_stack([np.ones(len(X26)), X26]) @ beta_pool)
        rivals["pooled_logit_raw"][t] = 100.0 * (1.0 - float(np.mean(pr_pool)))

        # EXACT v6 2h 16m failure: 2025 treasury x channel discriminative logistic regression!
        pr_25 = np.empty(len(X26))
        pr_arm_p = np.empty(len(X26))
        pr_yr_ext = np.empty(len(X26))
        X25_t, y25_t, ch25_t = s1["aud25"][t]["X"], s1["aud25"][t]["y"], s1["aud25"][t]["ch"]
        Xt_all = np.vstack([s1["aud24"][t]["X"], s1["aud25"][t]["X"]])
        yt_all = np.concatenate([s1["aud24"][t]["y"], s1["aud25"][t]["y"]])
        cht_all = np.concatenate([s1["aud24"][t]["ch"], s1["aud25"][t]["ch"]])
        yrt_all = np.concatenate([np.zeros(len(s1["aud24"][t]["y"])), np.ones(len(s1["aud25"][t]["y"]))])
        for c in (0, 1):
            m = ch26 == c
            Xc26 = np.column_stack([np.ones(int(m.sum())), X26[m]])
            m25 = ch25_t == c
            b25 = _fit_logit(np.column_stack([np.ones(int(m25.sum())), X25_t[m25]]), y25_t[m25])
            pr_25[m] = _sigmoid(Xc26 @ b25)
            pr_arm_p[m] = _sigmoid(Xc26 @ betas_log[c])
            mt = cht_all == c
            byr = _fit_logit(np.column_stack([np.ones(int(mt.sum())), Xt_all[mt], yrt_all[mt]]), yt_all[mt])
            pr_yr_ext[m] = _sigmoid(np.column_stack([Xc26, np.full(int(m.sum()), 2.0)]) @ byr)
        rivals["arm_disc_logit_2025"][t] = 100.0 * (1.0 - float(np.mean(pr_25)))
        rivals["arm_disc_logit_pooled"][t] = 100.0 * (1.0 - float(np.mean(pr_arm_p)))
        rivals["arm_disc_year_extrap"][t] = 100.0 * (1.0 - float(np.mean(pr_yr_ext)))

        # One-fact shortcut: pooled prior-shift EM ignoring channel arm rotation
        ll_p_em = np.log(np.clip(pr_pool, 1e-6, 1.0 - 1e-6) / np.clip(1.0 - pr_pool, 1e-6, 1.0 - 1e-6)) - math.log(pi_aud_all / (1.0 - pi_aud_all))
        rivals["pooled_saerens_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_p_em))

    return variants, rivals, true_vals


# ==============================================================================
# STEP 2: Entitlement_r (EUR/hh) - CLT-camouflaged non-Gaussian n-fold CF deconvolution
# ==============================================================================
def simulate_step2(rng=None):
    if rng is None:
        rng = np.random.default_rng(SEED + 202)
    out = {}
    for t in TREASURIES:
        sp = S2_SPEC[t]
        al, be, dl, ml, _ = _nig_params_from_moments(sp["mu"], sp["sd_w"], sp["rho"], sp["dg"])
        ns, xbars = [], []
        for n, cnt in zip(S2_BLOCK_SIZES, S2_COUNTS_PER_SIZE):
            # Exact n-fold sum of NIG(al, be, dl, ml) is NIG(al, be, n*dl, n*ml)
            s_n = _sample_nig(al, be, int(n) * dl, int(n) * ml, int(cnt), rng)
            xb = s_n / float(n) + rng.normal(0.0, sp["tau"], size=int(cnt))
            ns.append(np.full(int(cnt), int(n), dtype=np.int32))
            xbars.append(xb)
        ns = np.concatenate(ns)
        xbars = np.concatenate(xbars)
        perm = rng.permutation(len(ns))
        p_true = _nig_plus_normal_cdf(S2_INCOME_THRESHOLD_EUR, al, be, dl, ml, sp["tau"])
        out[t] = {
            "n_b": ns[perm],
            "x_bar": xbars[perm],
            "true_entitlement": S2_STATUTORY_GRANT_EUR * p_true,
        }
    return out


def _fit_gauss_cos_mle(n_b, x_bar):
    def nll(th):
        mu_g, lt, ls = th
        v = math.exp(2.0 * lt) + math.exp(2.0 * ls) / n_b
        return 0.5 * float(np.sum(np.log(2.0 * math.pi * v) + ((x_bar - mu_g) ** 2) / v))
    res = optimize.minimize(nll, [float(np.mean(x_bar)), math.log(2500.0), math.log(10000.0)], method="BFGS")
    return float(res.x[0]), math.exp(float(res.x[1])), math.exp(float(res.x[2])), float(res.fun)


def _wls_cumulants(n_b, x_bar, sizes=None):
    if sizes is None:
        sizes = np.sort(np.unique(n_b))
    k2_b, k3_b, k4_b, cnt_b = [], [], [], []
    for n in sizes:
        sub = x_bar[n_b == n]
        k2_b.append(float(np.var(sub, ddof=1)))
        k3_b.append(float(stats.kstat(sub, 3)))
        k4_b.append(float(stats.kstat(sub, 4)))
        cnt_b.append(len(sub))
    k2_b = np.array(k2_b); k3_b = np.array(k3_b); k4_b = np.array(k4_b); cnt_b = np.array(cnt_b, float)
    inv_n = 1.0 / sizes.astype(float)
    # WLS for k2 = tau^2 + sig_w^2 / n
    w2 = cnt_b / (2.0 * np.maximum(k2_b, 1.0) ** 2)
    b2 = np.linalg.lstsq(np.column_stack([np.ones_like(inv_n), inv_n]) * np.sqrt(w2)[:, None], k2_b * np.sqrt(w2), rcond=None)[0]
    tau2 = max(1e4, float(b2[0]))
    sig2 = max(1e5, float(b2[1]))
    # WLS for k3 = k3_B + k3_W / n^2 (k3_B = 0 for symmetric block effect, also test free intercept)
    w3 = cnt_b / (6.0 * np.maximum(k2_b, 1.0) ** 3)
    k3_w = float(np.sum(w3 * (inv_n ** 2) * k3_b) / np.sum(w3 * (inv_n ** 4)))
    # WLS for k4 = k4_W / n^3
    w4 = cnt_b / (24.0 * np.maximum(k2_b, 1.0) ** 4)
    k4_w = max(1.0, float(np.sum(w4 * (inv_n ** 3) * k4_b) / np.sum(w4 * (inv_n ** 6))))
    r2_var = float(np.corrcoef(inv_n, k2_b)[0, 1] ** 2)
    r2_k3 = float(np.corrcoef(inv_n ** 2, k3_b)[0, 1] ** 2)
    return math.sqrt(tau2), math.sqrt(sig2), k3_w, k4_w, r2_var, r2_k3


def _nig_params_from_4cumulants(mu_m, sd_w, k3_w, k4_w):
    sk = float(np.clip(k3_w / (sd_w ** 3), -4.5, 4.5))
    ek = max(1.6 * sk ** 2 + 0.25, float(k4_w / (sd_w ** 4)))
    # For NIG: sk = 3*rho / sqrt(dg), ek = 3*(1 + 4*rho^2)/dg => ek / sk^2 = (1 + 4*rho^2) / (3*rho^2) = 4/3 + 1/(3*rho^2)
    ratio = max(1.40, ek / max(0.05, sk ** 2))
    rho_sq = min(0.96, 1.0 / (3.0 * (ratio - 4.0 / 3.0)))
    rho = math.copysign(math.sqrt(rho_sq), sk)
    dg = float(np.clip((3.0 * rho / sk) ** 2, 0.25, 25.0))
    return rho, dg


def _fit_nig_nfold_fft_mle(n_b, x_bar, M=1024, hh_weight=False, fix_tau=None):
    mu0, tau0, sd0, _ = _fit_gauss_cos_mle(n_b, x_bar)
    _, _, k3_w, k4_w, _, _ = _wls_cumulants(n_b, x_bar)
    rho0, dg0 = _nig_params_from_4cumulants(mu0, sd0, k3_w, k4_w)
    sizes = np.sort(np.unique(n_b))
    subs = {int(n): x_bar[n_b == n] for n in sizes}

    def nll(th):
        if fix_tau is not None:
            mu_m, lsd, atrho, ldg = th
            ta = fix_tau
        else:
            mu_m, ltau, lsd, atrho, ldg = th
            ta = math.exp(ltau)
        sw = math.exp(lsd)
        rh = math.tanh(atrho) * 0.990
        d_g = math.exp(ldg)
        if ta < 100.0 or ta > 25000.0 or sw < 500.0 or sw > 40000.0 or d_g < 0.15 or d_g > 50.0:
            return 1e12
        al, be, dl, ml, ga = _nig_params_from_moments(mu_m, sw, rh, d_g)
        tot = 0.0
        for n, sub in subs.items():
            def cf_fn(t):
                ts = t / float(n)
                return np.exp(1j * t * ml - 0.5 * (ta ** 2) * (t ** 2) + n * dl * (ga - np.sqrt(al ** 2 - (be + 1j * ts) ** 2)))
            p = _eval_density_fft(sub, cf_fn, mu_m, half_width=150000.0, M=M)
            w = float(n) / 12.0 if hh_weight else 1.0
            tot -= w * float(np.sum(np.log(p)))
        return tot

    if fix_tau is not None:
        x0 = [mu0, math.log(sd0), math.atanh(np.clip(rho0 / 0.990, -0.98, 0.98)), math.log(dg0)]
    else:
        x0 = [mu0, math.log(tau0), math.log(sd0), math.atanh(np.clip(rho0 / 0.990, -0.98, 0.98)), math.log(dg0)]
    res1 = optimize.minimize(nll, x0, method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 2000})
    res = optimize.minimize(nll, res1.x, method="L-BFGS-B", options={"ftol": 1e-11, "gtol": 1e-6})
    if fix_tau is not None:
        mu_m, lsd, atrho, ldg = res.x
        ta = fix_tau
    else:
        mu_m, ltau, lsd, atrho, ldg = res.x
        ta = math.exp(ltau)
    sw = math.exp(lsd); rh = math.tanh(atrho) * 0.990; d_g = math.exp(ldg)
    al, be, dl, ml, _ = _nig_params_from_moments(mu_m, sw, rh, d_g)
    p_elig = _nig_plus_normal_cdf(S2_INCOME_THRESHOLD_EUR, al, be, dl, ml, ta)
    return S2_STATUTORY_GRANT_EUR * p_elig, float(res.fun), (mu_m, ta, sw, rh, d_g)


def _fit_nig_ecf(n_b, x_bar, t_max=0.00055, n_freq=25):
    mu0, tau0, sd0, _ = _fit_gauss_cos_mle(n_b, x_bar)
    _, _, k3_w, k4_w, _, _ = _wls_cumulants(n_b, x_bar)
    rho0, dg0 = _nig_params_from_4cumulants(mu0, sd0, k3_w, k4_w)
    sizes = np.sort(np.unique(n_b))
    t_grid = np.linspace(0.00004, t_max, n_freq)
    emp_cf = {}
    cnts = {}
    for n in sizes:
        sub = x_bar[n_b == n] - mu0
        emp_cf[int(n)] = np.mean(np.exp(1j * np.outer(sub, t_grid)), axis=0)
        cnts[int(n)] = len(sub)

    def loss(th):
        ltau, lsd, atrho, ldg = th
        ta = math.exp(ltau); sw = math.exp(lsd); rh = math.tanh(atrho) * 0.990; d_g = math.exp(ldg)
        if ta < 100.0 or ta > 25000.0 or sw < 500.0 or sw > 40000.0 or d_g < 0.15 or d_g > 50.0:
            return 1e12
        al, be, dl, _, ga = _nig_params_from_moments(0.0, sw, rh, d_g)
        ml0 = -dl * be / ga
        tot = 0.0
        for n in sizes:
            ts = t_grid / float(n)
            psi = 1j * t_grid * ml0 - 0.5 * (ta ** 2) * (t_grid ** 2) + int(n) * dl * (ga - np.sqrt(al ** 2 - (be + 1j * ts) ** 2))
            diff = emp_cf[int(n)] - np.exp(psi)
            tot += cnts[int(n)] * float(np.sum(diff.real ** 2 + diff.imag ** 2))
        return tot

    x0 = [math.log(tau0), math.log(sd0), math.atanh(np.clip(rho0 / 0.990, -0.98, 0.98)), math.log(dg0)]
    res1 = optimize.minimize(loss, x0, method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-7, "maxiter": 2500})
    res = optimize.minimize(loss, res1.x, method="L-BFGS-B", options={"ftol": 1e-12, "gtol": 1e-7})
    ta = math.exp(res.x[0]); sw = math.exp(res.x[1]); rh = math.tanh(res.x[2]) * 0.990; d_g = math.exp(res.x[3])
    al, be, dl, ml, _ = _nig_params_from_moments(mu0, sw, rh, d_g)
    return S2_STATUTORY_GRANT_EUR * _nig_plus_normal_cdf(S2_INCOME_THRESHOLD_EUR, al, be, dl, ml, ta)


def _fit_gamma_nfold_fft_mle(n_b, x_bar):
    mu0, tau0, sd0, _ = _fit_gauss_cos_mle(n_b, x_bar)
    _, _, k3_w, _, _, _ = _wls_cumulants(n_b, x_bar)
    sign = 1.0 if k3_w >= 0.0 else -1.0
    sizes = np.sort(np.unique(n_b))
    subs = {int(n): x_bar[n_b == n] for n in sizes}

    def nll(th):
        mu_m, ltau, lk, lsc = th
        ta = math.exp(ltau); kg = math.exp(lk); sc = math.exp(lsc)
        if ta < 100.0 or kg < 0.1 or kg > 60.0 or sc < 200.0 or sc > 80000.0:
            return 1e12
        tot = 0.0
        for n, sub in subs.items():
            def cf_fn(t):
                ts = sign * t / float(n)
                return np.exp(1j * t * (mu_m - sign * kg * sc) - 0.5 * (ta ** 2) * (t ** 2)) * (1.0 - 1j * sc * ts) ** (-n * kg)
            p = _eval_density_fft(sub, cf_fn, mu_m, half_width=150000.0, M=1024)
            tot -= float(np.sum(np.log(p)))
        return tot

    res1 = optimize.minimize(nll, [mu0, math.log(tau0), math.log(0.9), math.log(11000.0)], method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 2000})
    res = optimize.minimize(nll, res1.x, method="L-BFGS-B", options={"ftol": 1e-11, "gtol": 1e-6})
    mu_m, ltau, lk, lsc = res.x
    ta = math.exp(ltau); kg = math.exp(lk); sc = math.exp(lsc)
    t_g = np.linspace(1e-6, 0.0045, 4500)
    cf = np.exp(1j * t_g * (mu_m - sign * kg * sc) - 0.5 * (ta ** 2) * (t_g ** 2)) * (1.0 - 1j * sc * sign * t_g) ** (-kg)
    p_elig = float(np.clip(0.5 - (1.0 / math.pi) * np.trapezoid(np.imag(np.exp(-1j * t_g * S2_INCOME_THRESHOLD_EUR) * cf) / t_g, t_g), 1e-6, 1.0 - 1e-6))
    return S2_STATUTORY_GRANT_EUR * p_elig


def _fit_vg_nfold_fft_mle(n_b, x_bar):
    """Exact Variance-Gamma + Normal n-fold convolution FFT MLE (distinct infinitely-divisible family)."""
    mu0, tau0, sd0, _ = _fit_gauss_cos_mle(n_b, x_bar)
    _, _, k3_w, _, _, _ = _wls_cumulants(n_b, x_bar)
    sign = 1.0 if k3_w >= 0.0 else -1.0
    sizes = np.sort(np.unique(n_b))
    subs = {int(n): x_bar[n_b == n] for n in sizes}

    def nll(th):
        mu_m, ltau, lsig, th_vg, lnu = th
        ta = math.exp(ltau); sv = math.exp(lsig); nu = math.exp(lnu)
        if ta < 100.0 or sv < 500.0 or sv > 35000.0 or nu < 0.05 or nu > 20.0 or abs(th_vg) > 40000.0:
            return 1e12
        tot = 0.0
        for n, sub in subs.items():
            def cf_fn(t):
                ts = t / float(n)
                base = 1.0 - 1j * th_vg * nu * ts + 0.5 * (sv ** 2) * nu * (ts ** 2)
                return np.exp(1j * t * (mu_m - th_vg) - 0.5 * (ta ** 2) * (t ** 2)) * (base ** (-float(n) / nu))
            p = _eval_density_fft(sub, cf_fn, mu_m, half_width=150000.0, M=1024)
            tot -= float(np.sum(np.log(p)))
        return tot

    res1 = optimize.minimize(
        nll,
        [mu0, math.log(tau0), math.log(5500.0), 8000.0 * sign, math.log(1.1)],
        method="Nelder-Mead",
        options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 2000},
    )
    res = optimize.minimize(nll, res1.x, method="L-BFGS-B", options={"ftol": 1e-11, "gtol": 1e-6})
    mu_m, ltau, lsig, th_vg, lnu = res.x
    ta = math.exp(ltau); sv = math.exp(lsig); nu = math.exp(lnu)
    t_g = np.linspace(1e-6, 0.0045, 4500)
    base = 1.0 - 1j * th_vg * nu * t_g + 0.5 * (sv ** 2) * nu * (t_g ** 2)
    cf = np.exp(1j * t_g * (mu_m - th_vg) - 0.5 * (ta ** 2) * (t_g ** 2)) * (base ** (-1.0 / nu))
    p_elig = float(np.clip(0.5 - (1.0 / math.pi) * np.trapezoid(np.imag(np.exp(-1j * t_g * S2_INCOME_THRESHOLD_EUR) * cf) / t_g, t_g), 1e-6, 1.0 - 1e-6))
    return S2_STATUTORY_GRANT_EUR * p_elig


def _fit_johnsonsu_4cum(mu_m, tau, sd_w, k3_w, k4_w):
    v_tot = tau ** 2 + sd_w ** 2
    sk_t = k3_w / (v_tot ** 1.5)
    ek_t = max(1.8 * sk_t ** 2 + 0.5, k4_w / (v_tot ** 2))
    sign = 1.0 if sk_t >= 0.0 else -1.0
    def err(th):
        a, b = th[0], math.exp(th[1])
        if b < 0.25 or b > 10.0 or abs(a) > 20.0:
            return 1e9
        _, _, s_, k_ = stats.johnsonsu.stats(a, b, moments="mvsk")
        return float((s_ - sk_t) ** 2 + 0.04 * (k_ - ek_t) ** 2)
    rj = optimize.minimize(err, [-1.2 * sign, math.log(1.3)], method="Nelder-Mead")
    a_j, b_j = float(rj.x[0]), math.exp(float(rj.x[1]))
    mj, vj = stats.johnsonsu.stats(a_j, b_j, moments="mv")
    sc_j = math.sqrt(v_tot / float(vj))
    loc_j = mu_m - sc_j * float(mj)
    return S2_STATUTORY_GRANT_EUR * float(stats.johnsonsu.cdf(S2_INCOME_THRESHOLD_EUR, a_j, b_j, loc=loc_j, scale=sc_j))


def solve_step2(s2):
    variants = {k: {} for k in [
        "S2_v01_nig_nfold_fft_mle", "S2_v02_nig_nfold_fft_m2048", "S2_v03_nig_ecf_inversion",
        "S2_v04_nig_ecf_wide_grid", "S2_v05_nig_cumulant_mom", "S2_v06_nig_small_blocks_le16",
        "S2_v07_nig_hh_weighted_mle", "S2_v08_nig_trimmed_995", "S2_v09_gamma_nfold_fft_mle",
        "S2_v10_johnsonsu_4cumulant", "S2_v11_vg_nfold_fft_mle", "S2_v12_nig_reml_tau_fixed",
    ]}
    rivals = {k: {} for k in [
        "naive_block_plugin", "small_blocks_n4", "gauss_cos_mle",
        "lognormal_cos", "skewnormal_cos", "lin_extrap_inv_n",
    ]}
    true_vals = {}
    diag = {}

    for t in TREASURIES:
        n_b = s2[t]["n_b"].astype(np.float64)
        x_bar = s2[t]["x_bar"].astype(np.float64)
        true_vals[t] = float(s2[t]["true_entitlement"])

        # Gaussian CoS baseline (exact v6 2h 16m crack!)
        mu_g, tau_g, sd_g, nll_g = _fit_gauss_cos_mle(n_b, x_bar)
        sd_tot_g = math.hypot(tau_g, sd_g)
        tau_wls, sd_wls, k3_w, k4_w, r2_var, r2_k3 = _wls_cumulants(n_b, x_bar)

        # Primary + 11 consistent non-Gaussian n-fold deconvolution variants
        v01, nll_nig, fp = _fit_nig_nfold_fft_mle(n_b, x_bar, M=1024)
        v02, _, _ = _fit_nig_nfold_fft_mle(n_b, x_bar, M=2048)
        v03 = _fit_nig_ecf(n_b, x_bar, t_max=0.00055, n_freq=25)
        v04 = _fit_nig_ecf(n_b, x_bar, t_max=0.00080, n_freq=35)
        rho_m, dg_m = _nig_params_from_4cumulants(mu_g, sd_wls, k3_w, k4_w)
        al_m, be_m, dl_m, ml_m, _ = _nig_params_from_moments(mu_g, sd_wls, rho_m, dg_m)
        v05 = S2_STATUTORY_GRANT_EUR * _nig_plus_normal_cdf(S2_INCOME_THRESHOLD_EUR, al_m, be_m, dl_m, ml_m, tau_wls)
        m_le16 = n_b <= 16.0
        v06, _, _ = _fit_nig_nfold_fft_mle(n_b[m_le16], x_bar[m_le16], M=1024)
        v07, _, _ = _fit_nig_nfold_fft_mle(n_b, x_bar, M=1024, hh_weight=True)
        lo_t, hi_t = np.quantile(x_bar, [0.0025, 0.9975])
        m_tr = (x_bar >= lo_t) & (x_bar <= hi_t)
        v08, _, _ = _fit_nig_nfold_fft_mle(n_b[m_tr], x_bar[m_tr], M=1024)
        v09 = _fit_gamma_nfold_fft_mle(n_b, x_bar)
        v10 = _fit_johnsonsu_4cum(mu_g, tau_wls, sd_wls, k3_w, k4_w)
        v11 = _fit_vg_nfold_fft_mle(n_b, x_bar)
        v12, _, _ = _fit_nig_nfold_fft_mle(n_b, x_bar, M=1024, fix_tau=tau_wls)

        variants["S2_v01_nig_nfold_fft_mle"][t] = v01
        variants["S2_v02_nig_nfold_fft_m2048"][t] = v02
        variants["S2_v03_nig_ecf_inversion"][t] = v03
        variants["S2_v04_nig_ecf_wide_grid"][t] = v04
        variants["S2_v05_nig_cumulant_mom"][t] = v05
        variants["S2_v06_nig_small_blocks_le16"][t] = v06
        variants["S2_v07_nig_hh_weighted_mle"][t] = v07
        variants["S2_v08_nig_trimmed_995"][t] = v08
        variants["S2_v09_gamma_nfold_fft_mle"][t] = v09
        variants["S2_v10_johnsonsu_4cumulant"][t] = v10
        variants["S2_v11_vg_nfold_fft_mle"][t] = v11
        variants["S2_v12_nig_reml_tau_fixed"][t] = v12

        # ---------- Rivals ----------
        rivals["naive_block_plugin"][t] = S2_STATUTORY_GRANT_EUR * float(np.mean(x_bar < S2_INCOME_THRESHOLD_EUR))
        rivals["small_blocks_n4"][t] = S2_STATUTORY_GRANT_EUR * float(np.mean(x_bar[n_b == 4.0] < S2_INCOME_THRESHOLD_EUR))
        rivals["gauss_cos_mle"][t] = S2_STATUTORY_GRANT_EUR * float(stats.norm.cdf((S2_INCOME_THRESHOLD_EUR - mu_g) / sd_tot_g))
        sig_ln = math.sqrt(math.log(1.0 + (sd_tot_g / max(1000.0, mu_g)) ** 2))
        mu_ln = math.log(max(1000.0, mu_g)) - 0.5 * sig_ln ** 2
        rivals["lognormal_cos"][t] = S2_STATUTORY_GRANT_EUR * float(stats.norm.cdf((math.log(S2_INCOME_THRESHOLD_EUR) - mu_ln) / sig_ln))
        # Azzalini SkewNormal (capped at theoretical max skew |0.995|!)
        sign_sk = 1.0 if k3_w >= 0.0 else -1.0
        a_sn = 15.0 * sign_sk  # max skew achievable by Azzalini SkewNormal
        d_sn = a_sn / math.sqrt(1.0 + a_sn ** 2)
        sc_sn = sd_tot_g / math.sqrt(1.0 - 2.0 * (d_sn ** 2) / math.pi)
        loc_sn = mu_g - sc_sn * d_sn * math.sqrt(2.0 / math.pi)
        rivals["skewnormal_cos"][t] = S2_STATUTORY_GRANT_EUR * float(stats.skewnorm.cdf(S2_INCOME_THRESHOLD_EUR, a_sn, loc=loc_sn, scale=sc_sn))
        # Linear 1/n_b extrapolation of block eligibility shares
        p_n = np.array([float(np.mean(x_bar[n_b == float(n)] < S2_INCOME_THRESHOLD_EUR)) for n in S2_BLOCK_SIZES])
        inv_n = 1.0 / S2_BLOCK_SIZES.astype(np.float64)
        sl, ic = np.polyfit(inv_n, p_n, 1)
        rivals["lin_extrap_inv_n"][t] = S2_STATUTORY_GRANT_EUR * float(np.clip(ic + sl * 1.0, 0.01, 0.99))

        diag[t] = {
            "mu_hat": round(fp[0], 2),
            "tau_hat": round(fp[1], 2),
            "sd_w_hat": round(fp[2], 2),
            "rho_hat": round(fp[3], 4),
            "dg_hat": round(fp[4], 4),
            "var_vs_inv_n_r2": round(r2_var, 5),
            "k3_vs_inv_n2_r2": round(r2_k3, 5),
            "skew_all": round(float(stats.skew(x_bar)), 4),
            "skew_n4": round(float(stats.skew(x_bar[n_b == 4.0])), 4),
            "skew_w_est": round(float(k3_w / (sd_wls ** 3)), 3),
            "delta_ll_nig_vs_gauss": round(nll_g - nll_nig, 1),
            "modes_all": _count_modes(x_bar),
            "modes_n4": _count_modes(x_bar[n_b == 4.0]),
        }

    return variants, rivals, true_vals, diag


# ==============================================================================
# STEP 3: ActiveOcc_r (%) - Un-Gaussianizable physical-units rank-2 3-view tensor
# ==============================================================================
def simulate_step3(rng=None):
    if rng is None:
        rng = np.random.default_rng(SEED + 303)
    reg26 = {}
    al, be, dl, ml, _ = _nig_params_from_moments(0.95, 0.92, +0.95, 0.80)
    for t in TREASURIES:
        sp = S3_2026_SPEC[t]
        N = sp["N"]
        z = (rng.random(N) < sp["pi_occ"]).astype(np.int8)
        X = np.zeros((N, 3), dtype=np.float64)
        n1 = int(z.sum())
        n0 = N - n1
        for j, sc in enumerate(S3_UTILITY_SCALES):
            # Conditionally independent across Water, Heating, Electricity given binary occupancy Z:
            # Z=1 (active): 24% frugal eco-dwelling N(-0.40, 0.42) + 76% right-skewed NIG(0.95, 0.92, +0.95)
            # Z=0 (vacant/standby): tight standby baseline N(0.0, 0.28)
            # Smooth C^infty monotone tail compression into realistic residential physical units (strictly positive!)
            u1 = rng.random(n1) < 0.24
            hi = _sample_nig(al, be, dl, ml, n1, rng)
            lo = rng.normal(-0.40, 0.42, n1)
            lr = np.empty(N, dtype=np.float64)
            lr[z == 1] = np.where(u1, lo, hi)
            lr[z == 0] = rng.normal(0.0, 0.28, n0)
            lr_c = 1.65 * np.arcsinh(lr / 1.65)
            X[:, j] = sc * np.exp(0.68 * lr_c)
        reg26[t] = {"X": X, "z_true": z}
    return reg26


def _npem_binned_3view(R_u, B=8, max_iter=1500, tol=1e-9):
    D = np.column_stack([np.clip((R_u[:, j] * B).astype(int), 0, B - 1) for j in range(3)])
    pi_e = 0.72
    P1 = np.tile(np.linspace(0.5, 1.5, B), (3, 1)); P1 /= P1.sum(1, keepdims=True)
    P0 = np.tile(np.linspace(1.5, 0.5, B), (3, 1)); P0 /= P0.sum(1, keepdims=True)
    for _ in range(max_iter):
        l1 = pi_e * P1[0, D[:, 0]] * P1[1, D[:, 1]] * P1[2, D[:, 2]]
        l0 = (1.0 - pi_e) * P0[0, D[:, 0]] * P0[1, D[:, 1]] * P0[2, D[:, 2]]
        g = l1 / np.clip(l1 + l0, 1e-30, None)
        pi_new = float(np.mean(g))
        for j in range(3):
            P1[j] = np.bincount(D[:, j], weights=g, minlength=B) + 1e-6; P1[j] /= P1[j].sum()
            P0[j] = np.bincount(D[:, j], weights=1.0 - g, minlength=B) + 1e-6; P0[j] /= P0[j].sum()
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
    kap = m123 / math.sqrt(max(1e-18, abs(c12 * c13 * c23)))
    return 100.0 * 0.5 * (1.0 - kap / math.sqrt(kap ** 2 + 4.0))


def _benaglia_kde_npem(R_u, n_grid=50, bw=0.025, max_iter=1200, tol=1e-9):
    grid = np.linspace(0.01, 0.99, n_grid)
    idx_g = np.clip((R_u * (n_grid - 1)).round().astype(int), 0, n_grid - 1)
    K_mat = (
        np.exp(-0.5 * ((grid[:, None] - grid[None, :]) / bw) ** 2)
        + np.exp(-0.5 * ((grid[:, None] + grid[None, :]) / bw) ** 2)
        + np.exp(-0.5 * ((2.0 - grid[:, None] - grid[None, :]) / bw) ** 2)
    )
    K_mat /= K_mat.sum(axis=0, keepdims=True)
    pi_e = 0.72
    f1 = np.tile(np.linspace(0.5, 1.5, n_grid), (3, 1)); f1 /= f1.sum(1, keepdims=True)
    f0 = np.tile(np.linspace(1.5, 0.5, n_grid), (3, 1)); f0 /= f0.sum(1, keepdims=True)
    for _ in range(max_iter):
        l1 = pi_e * f1[0, idx_g[:, 0]] * f1[1, idx_g[:, 1]] * f1[2, idx_g[:, 2]]
        l0 = (1.0 - pi_e) * f0[0, idx_g[:, 0]] * f0[1, idx_g[:, 1]] * f0[2, idx_g[:, 2]]
        g = l1 / np.clip(l1 + l0, 1e-30, None)
        pi_new = float(np.mean(g))
        for j in range(3):
            w1 = np.bincount(idx_g[:, j], weights=g, minlength=n_grid) + 1e-6
            w0 = np.bincount(idx_g[:, j], weights=1.0 - g, minlength=n_grid) + 1e-6
            f1[j] = K_mat @ w1; f1[j] /= f1[j].sum()
            f0[j] = K_mat @ w0; f0[j] /= f0[j].sum()
        if abs(pi_new - pi_e) < tol:
            pi_e = pi_new
            break
        pi_e = pi_new
    m1 = sum(float(np.dot(f1[j], grid)) for j in range(3))
    m0 = sum(float(np.dot(f0[j], grid)) for j in range(3))
    return 100.0 * (pi_e if m1 >= m0 else (1.0 - pi_e))


def _bernstein_npem_3view(R_u, deg=7, max_iter=600, tol=1e-8):
    N = len(R_u)
    ks = np.arange(deg + 1)
    # Bernstein basis evaluated at R_u: B_k(u) = (deg+1) * C(deg, k) u^k (1-u)^(deg-k) integrates to 1 on [0,1]
    comb = special.comb(deg, ks) * (deg + 1.0)
    B_views = []
    for j in range(3):
        u = np.clip(R_u[:, j], 1e-5, 1.0 - 1e-5)[:, None]
        B_views.append(comb[None, :] * (u ** ks[None, :]) * ((1.0 - u) ** (deg - ks[None, :])))
    pi_e = 0.72
    w1 = np.tile(np.linspace(0.5, 1.5, deg + 1), (3, 1)); w1 /= w1.sum(1, keepdims=True)
    w0 = np.tile(np.linspace(1.5, 0.5, deg + 1), (3, 1)); w0 /= w0.sum(1, keepdims=True)
    for _ in range(max_iter):
        f1 = [B_views[j] @ w1[j] for j in range(3)]
        f0 = [B_views[j] @ w0[j] for j in range(3)]
        l1 = pi_e * f1[0] * f1[1] * f1[2]
        l0 = (1.0 - pi_e) * f0[0] * f0[1] * f0[2]
        g = l1 / np.clip(l1 + l0, 1e-30, None)
        pi_new = float(np.mean(g))
        for j in range(3):
            # Multiplicative EM update on convex Bernstein weights
            r1 = (g / np.clip(f1[j], 1e-30, None)) @ B_views[j]
            w1[j] = np.maximum(w1[j] * r1, 1e-12); w1[j] /= w1[j].sum()
            r0 = ((1.0 - g) / np.clip(f0[j], 1e-30, None)) @ B_views[j]
            w0[j] = np.maximum(w0[j] * r0, 1e-12); w0[j] /= w0[j].sum()
        if abs(pi_new - pi_e) < tol:
            pi_e = pi_new
            break
        pi_e = pi_new
    m1 = sum(float(np.dot(w1[j], (ks + 1.0) / (deg + 2.0))) for j in range(3))
    m0 = sum(float(np.dot(w0[j], (ks + 1.0) / (deg + 2.0))) for j in range(3))
    return 100.0 * (pi_e if m1 >= m0 else (1.0 - pi_e))


def solve_step3(s3):
    variants = {k: {} for k in [
        "S3_v01_np3v_bin8_em", "S3_v02_np3v_bin5_em", "S3_v03_np3v_bin6_em",
        "S3_v04_np3v_bin10_em", "S3_v05_np3v_bin12_em", "S3_v06_np3v_bin16_em",
        "S3_v07_spectral_svd_b8", "S3_v08_spectral_svd_b6", "S3_v09_benaglia_kde_npem",
        "S3_v10_bernstein_npem", "S3_v11_mom3_rank_exact", "S3_v12_lazarsfeld_q50",
    ]}
    rivals = {k: {} for k in [
        "kmeans_2", "gmm_2_raw_diag", "gmm_2_log_diag", "gmm_2_log_full",
        "gmm_2_boxcox_diag", "gmm_2_yeojohnson_diag", "gmm_2_yeojohnson_full",
        "gmm_2_quantile_normal_diag", "gmm_2_quantile_normal_full",
        "gmm_3_log_diag", "gmm_4_log_diag", "any_nonzero_naive",
    ]}
    true_vals = {}
    diag = {}

    for t in TREASURIES:
        X = s3[t]["X"]
        lX = np.log(X)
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
        variants["S3_v09_benaglia_kde_npem"][t] = _benaglia_kde_npem(R_u, n_grid=60, bw=0.015)
        variants["S3_v10_bernstein_npem"][t] = _bernstein_npem_3view(R_u, deg=24)
        variants["S3_v11_mom3_rank_exact"][t] = _mom3_3view(R_u)
        variants["S3_v12_lazarsfeld_q50"][t] = _mom3_3view((R_u > 0.50).astype(np.float64))

        # ---------- Rivals ----------
        Xs = (X - X.mean(0)) / X.std(0)
        lXs = (lX - lX.mean(0)) / lX.std(0)
        def _hi_w(feat, cov="diag"):
            g = GaussianMixture(2, covariance_type=cov, n_init=3, random_state=0).fit(feat)
            return 100.0 * float(g.weights_[int(np.argmax(g.means_.sum(axis=1)))])
        km_lbl = KMeans(2, random_state=0, n_init=10).fit_predict(lXs)
        rivals["kmeans_2"][t] = 100.0 * float(np.mean(km_lbl == (1 if lXs[km_lbl == 1].mean() > lXs[km_lbl == 0].mean() else 0)))
        rivals["gmm_2_raw_diag"][t] = _hi_w(Xs, "diag")
        rivals["gmm_2_log_diag"][t] = _hi_w(lX, "diag")
        rivals["gmm_2_log_full"][t] = _hi_w(lX, "full")
        Xbc = PowerTransformer(method="box-cox").fit_transform(X)
        rivals["gmm_2_boxcox_diag"][t] = _hi_w(Xbc, "diag")
        Xyj = PowerTransformer(method="yeo-johnson").fit_transform(X)
        rivals["gmm_2_yeojohnson_diag"][t] = _hi_w(Xyj, "diag")
        rivals["gmm_2_yeojohnson_full"][t] = _hi_w(Xyj, "full")
        Xqt = QuantileTransformer(output_distribution="normal", random_state=0).fit_transform(X)
        rivals["gmm_2_quantile_normal_diag"][t] = _hi_w(Xqt, "diag")
        rivals["gmm_2_quantile_normal_full"][t] = _hi_w(Xqt, "full")
        for K, rkey in ((3, "gmm_3_log_diag"), (4, "gmm_4_log_diag")):
            g = GaussianMixture(K, covariance_type="diag", n_init=3, random_state=0).fit(lX)
            w_ord = g.weights_[np.argsort(g.means_.sum(axis=1))]
            rivals[rkey][t] = 100.0 * float(1.0 - w_ord[0])
        rivals["any_nonzero_naive"][t] = 100.0 * float(np.mean((X[:, 0] > 0.0) & (X[:, 1] > 0.0) & (X[:, 2] > 0.0)))

        Mc = R_u - R_u.mean(axis=0, keepdims=True)
        kap = float(np.mean(Mc[:, 0] * Mc[:, 1] * Mc[:, 2]) / math.sqrt(max(1e-18, abs(
            np.mean(Mc[:, 0] * Mc[:, 1]) * np.mean(Mc[:, 0] * Mc[:, 2]) * np.mean(Mc[:, 1] * Mc[:, 2])
        ))))
        diag[t] = {
            "modes_raw": [_count_modes(X[:, j]) for j in range(3)],
            "modes_log": [_count_modes(lX[:, j]) for j in range(3)],
            "svd_s2_over_s3": round(float(svals[1] / max(1e-9, svals[2])), 2),
            "rank_kappa_m123": round(kap, 4),
            "e1_over_e0": [round(float(X[s3[t]["z_true"] == 1, j].mean() / X[s3[t]["z_true"] == 0, j].mean()), 2) for j in range(3)],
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
    g2 = v2["S2_v01_nig_nfold_fft_mle"]
    g3 = v3["S3_v01_np3v_bin8_em"]
    g_liab = liability(g1, g2, g3)
    t_liab = liability(t1, t2, t3)

    # Strongest careful 2.5h frontier ML route (EXACT v6 2h 16m platform response pipeline!)
    rig1 = r1["arm_disc_logit_2025"]            # exact v6 2h 16m Step 1 failure!
    rig2 = r2["gauss_cos_mle"]                  # exact v6 2h 16m Step 2 pipeline!
    rig3 = r3["gmm_2_log_diag"]                 # exact v6 2h 16m Step 3 pipeline!
    rig_liab = liability(rig1, rig2, rig3)

    # Reflex route
    ref1 = r1["hist_2425_audit_mean"]
    ref2 = r2["naive_block_plugin"]
    ref3 = r3["gmm_2_raw_diag"]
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

    print("=== ag_task2 v7 HLE SLOVENIA 2027 HOUSING EQUALIZATION RESERVE TIER ===")
    print("CEILING BANDS (EUR M): Tier I < 195 | Tier II 195-238 | Tier III 238-290 | Tier IV >= 290\n")
    print(f"{'Treasury':18s} | {'D_k':5s} | {'Prim%':6s} | {'Occ%':6s} | {'EUR/hh':7s} | {'GoldM':7s} | {'TrueM':7s} | {'v6RunM':7s} | {'RefM':7s} | {'Tier'}")
    for t in TREASURIES:
        tc = TIER_NAMES[tier_idx(g_liab[t])][0]
        print(
            f"{t:18s} | {DWELLINGS_K[t]:5.1f} | {g1[t]:6.2f} | {g3[t]:6.2f} | {g2[t]:7.2f} | "
            f"{g_liab[t]:7.2f} | {t_liab[t]:7.2f} | {rig_liab[t]:7.2f} | {ref_liab[t]:7.2f} | {tc} "
            f"[band {liab_min[t]:.2f}-{liab_max[t]:.2f}]"
        )
    print("\nStep 1 variants range:", {t: (round(min(v1[k][t] for k in k1s), 2), round(max(v1[k][t] for k in k1s), 2)) for t in TREASURIES})
    print("Step 2 variants range:", {t: (round(min(v2[k][t] for k in k2s), 2), round(max(v2[k][t] for k in k2s), 2)) for t in TREASURIES})
    print("Step 3 variants range:", {t: (round(min(v3[k][t] for k in k3s), 2), round(max(v3[k][t] for k in k3s), 2)) for t in TREASURIES})
    print("Step 1 rivals:", {k: {t: round(val, 2) for t, val in d.items()} for k, d in r1.items()})
    print("Step 2 rivals:", {k: {t: round(val, 2) for t, val in d.items()} for k, d in r2.items()})
    print("Step 3 rivals:", {k: {t: round(val, 2) for t, val in d.items()} for k, d in r3.items()})
    print(f"\nStep 2 diagnostics: {d2}")
    print(f"Step 3 diagnostics: {d3}")

    # Over-correction diagnostics for two-sided check
    over_s1 = {t: float(np.clip(2.0 * g1[t] - r1["arm_disc_logit_2025"][t], 50.0, 100.0)) for t in TREASURIES}
    over_s2 = r2["lin_extrap_inv_n"]
    over_s3 = r3["any_nonzero_naive"]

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
    ofs_s2_liab = liability(g1, r2["lognormal_cos"], g3)
    ofs_s3_liab = liability(g1, g2, r3["gmm_2_quantile_normal_diag"])

    attacks = {
        "drop_s1_pooled_logit": liability(r1["pooled_logit_raw"], g2, g3),
        "drop_s1_v6_2025_logit": liability(r1["arm_disc_logit_2025"], g2, g3),
        "drop_s1_arm_disc_pooled": liability(r1["arm_disc_logit_pooled"], g2, g3),
        "drop_s1_v5_year_extrap": liability(r1["arm_disc_year_extrap"], g2, g3),
        "drop_s1_pooled_em": ofs_s1_liab,
        "drop_s2_naive_plugin": liability(g1, r2["naive_block_plugin"], g3),
        "drop_s2_small_n4": liability(g1, r2["small_blocks_n4"], g3),
        "drop_s2_v6_gauss_cos": liability(g1, r2["gauss_cos_mle"], g3),
        "drop_s2_v6_lognormal_cos": ofs_s2_liab,
        "drop_s2_skewnormal_cos": liability(g1, r2["skewnormal_cos"], g3),
        "drop_s2_lin_inv_n": liability(g1, r2["lin_extrap_inv_n"], g3),
        "drop_s3_kmeans": liability(g1, g2, r3["kmeans_2"]),
        "drop_s3_gmm_raw_diag": liability(g1, g2, r3["gmm_2_raw_diag"]),
        "drop_s3_v6_gmm_log_diag": liability(g1, g2, r3["gmm_2_log_diag"]),
        "drop_s3_gmm_log_full": liability(g1, g2, r3["gmm_2_log_full"]),
        "drop_s3_gmm_boxcox": liability(g1, g2, r3["gmm_2_boxcox_diag"]),
        "drop_s3_gmm_yj_diag": liability(g1, g2, r3["gmm_2_yeojohnson_diag"]),
        "drop_s3_gmm_yj_full": liability(g1, g2, r3["gmm_2_yeojohnson_full"]),
        "drop_s3_gmm_qt_diag": ofs_s3_liab,
        "drop_s3_gmm_qt_full": liability(g1, g2, r3["gmm_2_quantile_normal_full"]),
        "drop_s3_gmm3_log_diag": liability(g1, g2, r3["gmm_3_log_diag"]),
        "drop_s3_gmm4_log_diag": liability(g1, g2, r3["gmm_4_log_diag"]),
        "drop_s3_any_nonzero": liability(g1, g2, r3["any_nonzero_naive"]),
        "all_v6_frontier_pipeline": rig_liab,
        "all_reflex": ref_liab,
    }
    missed = [k for k, lb in attacks.items() if tuple(tier_idx(lb[t]) for t in TREASURIES) == g_vec]
    stumped_n = len(attacks) - len(missed)

    # Run-route opponents (cutoff, generous, hedge)
    rr_cutoff = liability(r1["pooled_logit_raw"], r2["naive_block_plugin"], r3["gmm_2_raw_diag"])
    rr_generous = liability(r1["arm_disc_logit_2025"], r2["lognormal_cos"], r3["gmm_2_quantile_normal_diag"])
    rr_hedge = liability(g1, r2["gauss_cos_mle"], r3["gmm_2_yeojohnson_diag"])
    fg_ref = _fig_map(ref1, ref2, ref3)
    fg_cutoff = _fig_map(r1["pooled_logit_raw"], r2["naive_block_plugin"], r3["gmm_2_raw_diag"])
    fg_generous = _fig_map(r1["arm_disc_logit_2025"], r2["lognormal_cos"], r3["gmm_2_quantile_normal_diag"])
    fg_hedge = _fig_map(g1, r2["gauss_cos_mle"], r3["gmm_2_yeojohnson_diag"])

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
                "opens": "Vzhodna Slovenija",
                "said_out_loud": "Administrative signs-of-life proxies rotate across filing channels (eUprava digital vs municipal desk) under label shift and require channel-stratified generative prior-shift deconvolution rather than discriminative logistic classification or trend extrapolation.",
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
                "opens": "Zahodna Slovenija",
                "said_out_loud": "GDPR building-block mean incomes camouflage strong opposite-sign individual skewness via CLT averaging across block sizes n_b, so Gaussian and Lognormal random-effects change-of-support (Var = tau^2 + sigma^2/n) misstate individual threshold eligibility by EUR 125-330/hh in opposite directions; non-Gaussian n-fold convolution or higher-cumulant characteristic-function deconvolution is required.",
                "steps_left": 4,
                "precedents": ["L144"],
                "sides": {"over": liability(g1, over_s2, g3)},
                "one_fact_shortcut": {
                    "members": ofs_s2_liab,
                    "figures": _fig_map(g1, r2["lognormal_cos"], g3),
                },
            },
            "S3": {
                "axis": "what",
                "opens": "Zahodna Slovenija",
                "said_out_loud": "Unlabelled physical water, district-heating, and electricity meter readings follow a rank-2 three-view conditional-independence mixture whose occupied component wraps non-monotonically around tight standby with a heavy right tail, defeating raw/log/Box-Cox/Yeo-Johnson/QuantileTransformer GMM(K=2,3,4) in favor of distribution-free rank-2 three-view deconvolution.",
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
            "Step2": {"title": "Non-Gaussian n-fold deconvolved annual household entitlement (EUR/hh)", "stumps": ["S2"], "share": 25.0},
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
            "check": "Three disjoint non-target empirical checks: 2024->2025 channel-rotation & prior-shift transfer MAE + 2026 mixture LRT (Step 1), higher-cumulant n-fold scaling (k2~1/n, k3~1/n^2) + NIG vs Gaussian n-fold ΔLL > 300 nats (Step 2), and rank-2 SVD singular-value gap s2/s3 + observed vs GMM 3rd-order cross-moment refutation (Step 3).",
            "observes_target": False,
            "truth": 0.0,
            "golden": 0.0,
            "rivals": {
                "S1_v6_2025_logit_transfer": 38.0,
                "S1_pooled_em_transfer": 96.0,
                "S2_v6_gauss_cos_ll_gap": 310.0,
                "S3_v6_log_gmm_vs_m123": 42.0,
            },
        },
    }

    assert flips == 0, f"Variant flips={flips}! min_margin={min_margin:.2f}"
    assert stumped_n == len(attacks), f"Unstumped attacks: {missed}"
    print(f"\nAUDIT PASS: flips=0/{len(k1s)*len(k2s)*len(k3s)}, stumped={stumped_n}/{len(attacks)}, min_margin=EUR {min_margin:.2f}M")
    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    run_core()
