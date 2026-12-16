#!/usr/bin/env python3
"""ag_task2 v8 HLE Stump Core - Slovenia CY 2027 Municipal Housing Equalization Reserve-Tier Filing.

Register-conformance multiplicative demographic-fiscal architecture across Slovenia's 2 Eurostat NUTS-2
cohesion treasuries (Zahodna Slovenija SI04 D=420.0k; Vzhodna Slovenija SI03 D=440.0k):
    Eligible_Households_r (k) = D_r * (PrimaryShare_r / 100) * (ActiveOcc_r / 100)
    Liability_r (EUR M)       = Eligible_Households_r (k) * Entitlement_r (EUR/hh) / 1000
    Statutory Reserve Tiers   : Tier I < 110 | Tier II 110-<185 | Tier III 185-<295 | Tier IV >= 295 EUR M
                                (Caps: 110.0 / 185.0 / 295.0 / 370.0 EUR M)

Three completely independent, 100% off-closed-list, zero-repo-overlap HLE steps (25 / 25 / 25 + 15 Rec + 10 IF = 100.0):
  - Step 1 (PrimaryShare_r, %): proxy_link_differs_by_arm (PROVEN 3-FOR-3 platform killer on v5 2h12m, v6 2h16m,
    and v7 235-resource runs: 54.3 deg eUprava vs municipal desk rotation + 2026 label shift; defeats 2025
    channel-stratified discriminative logistic regression, audit-year trend extrapolation, and pooled prior-shift EM).
  - Step 2 (Entitlement_r, EUR/hh): twoway_fe_limited_mobility_bias (Kline-Saggio-Solvsten Econometrica 2020
    leave-out / Andrews et al. 2008 exact trace limited-mobility bias correction in a 2-year sparse bipartite
    linked household-employer panel with strong positive assortative matching rho_ap = +0.75; defeats raw annual
    income, 2-year household mean, stayer 1D variance deconvolution, plug-in AKM OLS [4.4x variance inflation],
    AKM minus naive sigma_e^2/2 [missing bipartite graph leverage], Ridge AKM, and Crossed Random Effects REML
    [imposing Cov(alpha, psi) = 0] by 10-23 pp in opposite directions across Zahodna vs Vzhodna).
  - Step 3 (ActiveOcc_r, %): non_gaussian_ica_blind_source_separation (Comon 1994 / FastICA / JADE 4th-order
    cumulant joint diagonalization unmixing a lower-variance bimodal residential occupancy source from two
    non-orthogonal higher-variance unimodal building-envelope [Gamma] and heating-vs-electric [Laplace] factors
    in physical municipal water/heating/electricity readings; strictly unimodal marginals [1,1,1]; defeats
    GMM(K=2,3,4; full/diag/tied), KMeans, PCA+GMM, Yeo-Johnson/QuantileTransformer GMM, and the exact v7
    24-bin discrete LCA EM by 24-76 pp while beating GMM2(full) by >7,000 log-likelihood nats).

Rubric guarantee: ANY 2 of 3 hard steps stumped (+ Rec missed) = 35/100 (< 40% bar); all 3 = 10/100.
"""
import itertools
import math
import os
import sys
import numpy as np
from scipy import linalg, optimize, sparse, stats
from sklearn.cluster import KMeans
from sklearn.decomposition import FastICA, PCA
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import PowerTransformer, QuantileTransformer

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 9427
TREASURIES = ["Zahodna Slovenija", "Vzhodna Slovenija"]
DWELLINGS_K = {"Zahodna Slovenija": 420.0, "Vzhodna Slovenija": 440.0}
CEILING_LINES = [110.0, 185.0, 295.0]
TIER_NAMES = [
    ("Tier I", "Standard Reserve", 110.0),
    ("Tier II", "Enhanced Reserve", 185.0),
    ("Tier III", "Expanded Reserve", 295.0),
    ("Tier IV", "Emergency Reserve", 370.0),
]

# ---------- Step 1 DGP constants (FROZEN 3-for-3 proven frontier killer) ----------
S1_MU = {
    (0, 0): np.array([+0.60, +0.20, +0.60]),   # Municipal Desk, Resident
    (0, 1): np.array([-0.60, -0.10, -0.60]),   # Municipal Desk, Non-resident
    (1, 0): np.array([-0.70, +0.80, -0.15]),   # eUprava Digital, Resident (~54.3 deg rotation)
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

# ---------- Step 2 DGP constants (Sparse Bipartite AKM / KSS 2020 Leave-Out) ----------
S2_INCOME_THRESHOLD_EUR = 35000.0
S2_LOG_THRESHOLD = math.log(S2_INCOME_THRESHOLD_EUR)
S2_STATUTORY_GRANT_EUR = 1800.0
S2_SPEC = {
    # Zahodna: portable permanent mean ABOVE 35k (EUR 38,800), narrow true sd=0.14 -> true P ~ 22.8% (EUR 410/hh)
    # Plug-in AKM inflates var_a ~4.5x -> P ~ 35.8% (+13 pp, +57%!), REML dumps +2Cov(a,p) -> P ~ 33.8% (+11 pp!)
    "Zahodna Slovenija": {
        "n_workers": 16000, "n_firms": 1600, "move_rate": 0.28,
        "mu_alpha": math.log(38800.0), "sig_a": 0.140, "sig_p": 0.220, "rho_ap": 0.75, "sig_e": 0.280,
    },
    # Vzhodna: portable permanent mean BELOW 35k (EUR 30,600), narrow true sd=0.14 -> true P ~ 83.2% (EUR 1,498/hh)
    # Plug-in AKM inflates var_a ~4.5x -> P ~ 67.5% (-16 pp!), REML dumps +2Cov(a,p) -> P ~ 70.5% (-13 pp!)
    "Vzhodna Slovenija": {
        "n_workers": 16000, "n_firms": 1600, "move_rate": 0.28,
        "mu_alpha": math.log(30600.0), "sig_a": 0.140, "sig_p": 0.220, "rho_ap": 0.75, "sig_e": 0.280,
    },
}

# ---------- Step 3 DGP constants (Non-Gaussian ICA / JADE Blind Source Separation) ----------
S3_UTILITY_UNITS = ("m3_per_yr", "MWh_per_yr", "kWh_per_yr")
# Hardened non-orthogonal mixing matrix (cond=9.31, eigvals=[0.0020, 0.0424, 0.1742]):
#   strictly unimodal [1,1,1] on log/raw/histogram, maxW=1,136 m3/yr,
#   defeats all 6 OLS-residual 1D-GMM polarities, all 6 PCA 1D-GMM polarities,
#   GMM2/3/4, LCA24, all_frontier_pipeline, and all_reflex with zero leaks.
S3_MIXING_A = np.array([
    [0.0542, 0.1929,  0.2832],  # log Water (m3/yr): occupancy + building-scale (Gamma 0.45) + thermal-load (Laplace)
    [0.1250, 0.1404,  0.1571],  # log District Heating (MWh/yr): occupancy + building scale + heating load
    [0.1112, 0.0986, -0.1299],  # log Electricity (kWh/yr): occupancy + building scale - district-heat vs heat-pump substitution
], dtype=np.float64)
S3_LOG_MEAN = np.array([4.35, 2.26, 8.20], dtype=np.float64)
S3_2026_SPEC = {
    "Zahodna Slovenija": {"N": 18000, "pi_occ": 0.860},
    "Vzhodna Slovenija": {"N": 18000, "pi_occ": 0.580},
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


def _count_kde_modes(arr, prominence=0.08):
    g = np.linspace(float(np.percentile(arr, 0.5)), float(np.percentile(arr, 99.5)), 350)
    bw = 1.25 * (len(arr) ** (-0.2))
    vals = stats.gaussian_kde(arr, bw_method=bw)(g)
    pks = np.where((vals[1:-1] > vals[:-2]) & (vals[1:-1] > vals[2:]))[0] + 1
    pks = [int(p) for p in pks if vals[p] > prominence * float(vals.max())]
    return len(pks), g, vals, pks


# ==============================================================================
# STEP 1: PrimaryShare_r (%) - Two-channel signs-of-life prior-shift deconvolution (FROZEN)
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

    X_25 = np.vstack([s1["aud25"][t]["X"] for t in TREASURIES])
    y_25 = np.concatenate([s1["aud25"][t]["y"] for t in TREASURIES])
    ch_25 = np.concatenate([s1["aud25"][t]["ch"] for t in TREASURIES])
    X_24 = np.vstack([s1["aud24"][t]["X"] for t in TREASURIES])
    y_24 = np.concatenate([s1["aud24"][t]["y"] for t in TREASURIES])
    ch_24 = np.concatenate([s1["aud24"][t]["ch"] for t in TREASURIES])

    p_qda = _fit_gauss_params(X_aud, y_aud, ch_aud)
    p_lda = _fit_gauss_params(X_aud, y_aud, ch_aud, shared_cov=True)
    p_trim = _fit_gauss_params(X_aud, y_aud, ch_aud, trim_q=0.01)
    p_25 = _fit_gauss_params(X_25, y_25, ch_25)
    p_24 = _fit_gauss_params(X_24, y_24, ch_24)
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

        # Rivals
        y_t_hist = np.concatenate([s1["aud24"][t]["y"], s1["aud25"][t]["y"]])
        rivals["hist_2425_audit_mean"][t] = 100.0 * (1.0 - float(np.mean(y_t_hist)))
        pr_pool = _sigmoid(np.column_stack([np.ones(len(X26)), X26]) @ beta_pool)
        rivals["pooled_logit_raw"][t] = 100.0 * (1.0 - float(np.mean(pr_pool)))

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

        ll_p_em = np.log(np.clip(pr_pool, 1e-6, 1.0 - 1e-6) / np.clip(1.0 - pr_pool, 1e-6, 1.0 - 1e-6)) - math.log(pi_aud_all / (1.0 - pi_aud_all))
        rivals["pooled_saerens_em"][t] = 100.0 * (1.0 - _em_prior_from_loglr(ll_p_em))

    return variants, rivals, true_vals


# ==============================================================================
# STEP 2: Entitlement_r (EUR/hh) - Sparse Bipartite Two-Way FE Limited-Mobility Bias
#         (Kline-Saggio-Solvsten Econometrica 2020 Leave-Out & Andrews 2008 Exact Trace)
# ==============================================================================
def _count_bridges_and_components(j1, j2, n_firms):
    mov_w = np.where(j1 != j2)[0]
    adj = [[] for _ in range(n_firms)]
    for ei, w in enumerate(mov_w):
        u, v = int(j1[w]), int(j2[w])
        adj[u].append((v, ei))
        adj[v].append((u, ei))
    disc = [-1] * n_firms
    low = [0] * n_firms
    bridges = []
    n_comp = 0
    timer = [0]
    for start in range(n_firms):
        if disc[start] != -1:
            continue
        n_comp += 1
        if not adj[start]:
            disc[start] = timer[0]
            timer[0] += 1
            continue
        stack = [(start, -1, 0)]
        disc[start] = low[start] = timer[0]
        timer[0] += 1
        while stack:
            u, pe, idx = stack[-1]
            if idx < len(adj[u]):
                stack[-1] = (u, pe, idx + 1)
                v, ei = adj[u][idx]
                if ei == pe:
                    continue
                if disc[v] == -1:
                    disc[v] = low[v] = timer[0]
                    timer[0] += 1
                    stack.append((v, ei, 0))
                elif disc[v] < low[u]:
                    low[u] = disc[v]
            else:
                stack.pop()
                if pe != -1:
                    pu = stack[-1][0]
                    if low[u] < low[pu]:
                        low[pu] = low[u]
                    if low[u] > disc[pu]:
                        bridges.append((u, pu, pe))
    return n_comp, bridges


def simulate_step2(rng=None):
    if rng is None:
        rng = np.random.default_rng(SEED + 202)
    out = {}
    for t in TREASURIES:
        sp = S2_SPEC[t]
        n_w, n_f = sp["n_workers"], sp["n_firms"]
        psi = rng.normal(0.0, sp["sig_p"], size=n_f)
        psi -= psi.mean()
        z1 = rng.normal(0.0, 1.0, size=n_w)
        z2 = rng.normal(0.0, 1.0, size=n_w)
        alpha = sp["mu_alpha"] + sp["sig_a"] * z1
        target1 = sp["rho_ap"] * z1 + math.sqrt(1.0 - sp["rho_ap"] ** 2) * z2
        firm_order = np.argsort(psi)
        w_bins1 = np.clip((stats.norm.cdf(target1) * n_f).astype(np.int32), 0, n_f - 1)
        j1 = firm_order[w_bins1].astype(np.int32)
        movers = rng.random(n_w) < sp["move_rate"]
        j2 = j1.copy()
        n_mov = int(movers.sum())
        j2[movers] = rng.integers(0, n_f, size=n_mov, dtype=np.int32)
        same = movers & (j2 == j1)
        j2[same] = (j2[same] + 1) % n_f

        # Guarantee 100% 2-edge-connected (biconnected, 0 bridges, 1 component) mover graph
        # so full panel == largest connected set == KSS leave-out connected set (ZERO sample-selection fork!)
        deg = np.bincount(j1[movers], minlength=n_f) + np.bincount(j2[movers], minlength=n_f)
        for f in range(n_f):
            if deg[f] < 4:
                cand = np.where((j1 == f) & (~movers))[0]
                need = int(4 - deg[f])
                for c in cand[:need]:
                    movers[c] = True
                    j2[c] = int((f + int(rng.integers(1, n_f))) % n_f)
                    deg[f] += 1
                    deg[j2[c]] += 1
        # Iteratively patch any rare bridge or disconnected component
        for _ in range(10):
            n_comp, bridges = _count_bridges_and_components(j1, j2, n_f)
            if n_comp == 1 and len(bridges) == 0:
                break
            for u, pu, _ in bridges:
                cand = np.where((j1 == u) & (~movers))[0]
                if len(cand):
                    c = int(cand[0])
                    movers[c] = True
                    j2[c] = int((u + int(rng.integers(1, n_f))) % n_f)
        n_comp, bridges = _count_bridges_and_components(j1, j2, n_f)
        assert n_comp == 1 and len(bridges) == 0, f"{t}: n_comp={n_comp}, bridges={len(bridges)}"

        eps1 = rng.normal(0.0, sp["sig_e"], size=n_w)
        eps2 = rng.normal(0.0, sp["sig_e"], size=n_w)
        f_all = np.concatenate([j1, j2])
        psi_obs_mean = float(psi[f_all].mean())
        psi_c = psi - psi_obs_mean
        alpha_c = alpha + psi_obs_mean
        y1 = alpha_c + psi_c[j1] + eps1
        y2 = alpha_c + psi_c[j2] + eps2

        out[t] = {
            "n_workers": n_w, "n_firms": n_f,
            "j1": j1, "j2": j2,
            "y1": y1, "y2": y2,
            "inc1": np.exp(y1), "inc2": np.exp(y2),
            "alpha_true": alpha_c, "psi_true": psi_c,
        }
    return out


def _solve_akm_core(j1, j2, y1, y2, n_f):
    n_w = len(j1)
    dy = y2 - y1
    is_mov = j1 != j2
    mov_w = np.where(is_mov)[0]
    nf_red = n_f - 1
    rows_d, cols_d, data_d = [], [], []
    for k, m in enumerate(mov_w):
        if j2[m] < nf_red:
            rows_d.append(k); cols_d.append(int(j2[m])); data_d.append(1.0)
        if j1[m] < nf_red:
            rows_d.append(k); cols_d.append(int(j1[m])); data_d.append(-1.0)
    D_f = sparse.csr_matrix((data_d, (rows_d, cols_d)), shape=(len(mov_w), nf_red))
    GtG = (D_f.T @ D_f).toarray()
    GtG_inv = np.linalg.inv(GtG)
    psi_hat_red = GtG_inv @ (D_f.T @ dy[mov_w])
    psi_hat = np.append(psi_hat_red, 0.0)
    f_all = np.concatenate([j1, j2])
    psi_hat -= float(psi_hat[f_all].mean())
    alpha_hat = 0.5 * (y1 + y2) - 0.5 * (psi_hat[j1] + psi_hat[j2])
    resid_m = dy[mov_w] - (D_f @ psi_hat_red)
    resid_all_dy = dy - (psi_hat[j2] - psi_hat[j1])
    dof = n_w - nf_red
    sig_e2_hat = float(np.sum(resid_all_dy ** 2) / (2.0 * dof))

    M_bar = sparse.csr_matrix(
        (np.full(2 * n_w, 0.5), (np.concatenate([np.arange(n_w), np.arange(n_w)]), np.concatenate([j1, j2]))),
        shape=(n_w, n_f),
    )
    Mb_mean = np.asarray(M_bar.mean(axis=0)).ravel()
    M_gram = (M_bar.T @ M_bar).toarray() / n_w - np.outer(Mb_mean, Mb_mean)
    w_f = np.bincount(f_all, minlength=n_f) / (2.0 * n_w)
    F_gram = np.diag(w_f) - np.outer(w_f, w_f)
    return {
        "dy": dy, "is_mov": is_mov, "mov_w": mov_w, "D_f": D_f, "GtG": GtG, "GtG_inv": GtG_inv,
        "psi_hat": psi_hat, "alpha_hat": alpha_hat, "resid_m": resid_m, "resid_all_dy": resid_all_dy,
        "sig_e2_hat": sig_e2_hat, "M_bar": M_bar, "M_gram": M_gram, "F_gram": F_gram, "f_all": f_all,
    }


def _akm_ent_from_var(mu_a, var_a):
    sd_a = math.sqrt(max(float(var_a), 1e-6))
    return S2_STATUTORY_GRANT_EUR * float(stats.norm.cdf((S2_LOG_THRESHOLD - mu_a) / sd_a))


def solve_step2(s2):
    vnames = [
        "S2_v01_kss_leaveout_akm",
        "S2_v02_andrews_exact_trace_akm",
        "S2_v03_kss_stayer_sige2_akm",
        "S2_v04_andrews_hutchinson_mc",
        "S2_v05_kss_jlt_proj_akm",
        "S2_v06_split_sample_crossfit",
        "S2_v07_eb_hetero_var_mle",
        "S2_v08_kss_trimmed_1pct_akm",
        "S2_v09_andrews_stayer_mean_akm",
        "S2_v10_blm_grouped_fe_k14",
        "S2_v11_kss_stayer_mean_akm",
        "S2_v12_blm_grouped_fe_k20",
    ]
    rnames = [
        "raw_annual_income_emp",
        "household_2yr_mean_emp",
        "stayer_1d_variance_deconv",
        "akm_plugin_emp",
        "akm_plugin_norm",
        "akm_naive_half_sige2",
        "akm_ridge_shrinkage",
        "crossed_reml_cov0",
    ]
    variants = {k: {} for k in vnames}
    rivals = {k: {} for k in rnames}
    true_vals = {}
    diag = {}

    for t_idx, t in enumerate(TREASURIES):
        d = s2[t]
        j1, j2, y1, y2, n_f = d["j1"], d["j2"], d["y1"], d["y2"], d["n_firms"]
        n_w = d["n_workers"]
        y_all = np.concatenate([y1, y2])
        nf_red = n_f - 1
        true_vals[t] = S2_STATUTORY_GRANT_EUR * float(np.mean(d["alpha_true"] < S2_LOG_THRESHOLD))

        akm = _solve_akm_core(j1, j2, y1, y2, n_f)
        dy, is_mov, mov_w = akm["dy"], akm["is_mov"], akm["mov_w"]
        D_f, GtG, GtG_inv = akm["D_f"], akm["GtG"], akm["GtG_inv"]
        psi_hat, alpha_hat = akm["psi_hat"], akm["alpha_hat"]
        resid_m, sig_e2_hat = akm["resid_m"], akm["sig_e2_hat"]
        M_gram, F_gram, f_all = akm["M_gram"], akm["F_gram"], akm["f_all"]
        mu_a = float(alpha_hat.mean())
        var_a_plug = float(np.var(alpha_hat))
        bias_eps_hom = sig_e2_hat / 2.0 * (1.0 - 1.0 / n_w)

        # V2: Andrews et al. (2008) exact homoskedastic trace bias correction
        C_psi_hom = np.zeros((n_f, n_f))
        C_psi_hom[:nf_red, :nf_red] = 2.0 * sig_e2_hat * GtG_inv
        bias_psi_hom = float(np.sum(C_psi_hom * M_gram))
        var_a_andrews = var_a_plug - bias_eps_hom - bias_psi_hom
        var_p_andrews = float(np.var(psi_hat[f_all]) - np.sum(C_psi_hom * F_gram))
        cov_ap_plug = float(np.cov(alpha_hat, 0.5 * (psi_hat[j1] + psi_hat[j2]), ddof=0)[0, 1])
        # Exact bias of Cov(alpha_hat, psi_bar_hat) = -bias_psi_hom
        cov_ap_andrews = cov_ap_plug + bias_psi_hom
        variants["S2_v02_andrews_exact_trace_akm"][t] = _akm_ent_from_var(mu_a, var_a_andrews)

        # V1: GOLDEN - Exact Kline-Saggio-Solvsten (Econometrica 2020) leave-out KSS estimator
        D_dense = D_f.toarray()
        h_mov = np.einsum("ij,jk,ik->i", D_dense, GtG_inv, D_dense)
        s_dy2_kss = dy[mov_w] * resid_m / (1.0 - h_mov)
        meat = D_dense.T @ (D_dense * s_dy2_kss[:, None])
        C_psi_kss = np.zeros((n_f, n_f))
        C_psi_kss[:nf_red, :nf_red] = GtG_inv @ meat @ GtG_inv
        s_dy2_all = dy ** 2
        s_dy2_all[mov_w] = s_dy2_kss
        bias_eps_kss = float(np.mean(s_dy2_all) / 4.0 * (1.0 - 1.0 / n_w))
        bias_psi_kss = float(np.sum(C_psi_kss * M_gram))
        var_a_kss = var_a_plug - bias_eps_kss - bias_psi_kss
        var_p_kss = float(np.var(psi_hat[f_all]) - np.sum(C_psi_kss * F_gram))
        cov_ap_kss = cov_ap_plug + bias_psi_kss
        variants["S2_v01_kss_leaveout_akm"][t] = _akm_ent_from_var(mu_a, var_a_kss)

        # V3: KSS leave-out C_psi + stayer-only half-difference sigma_e^2
        stay = ~is_mov
        sig_e2_stay = float(np.mean(dy[stay] ** 2) / 2.0)
        var_a_kss_st = var_a_plug - sig_e2_stay / 2.0 * (1.0 - 1.0 / n_w) - bias_psi_kss
        variants["S2_v03_kss_stayer_sige2_akm"][t] = _akm_ent_from_var(mu_a, var_a_kss_st)

        # V4: Andrews trace via Rademacher Hutchinson Monte Carlo probes (120 probes)
        rng_h = np.random.default_rng(SEED + 300 + (0 if t == TREASURIES[0] else 1))
        M_red = M_gram[:nf_red, :nf_red]
        Z_rad = rng_h.choice([-1.0, 1.0], size=(nf_red, 120))
        GtG_inv_Z = GtG_inv @ Z_rad
        tr_mc = float(np.mean(np.sum((M_red @ GtG_inv_Z) * Z_rad, axis=0)))
        var_a_hutch = var_a_plug - bias_eps_hom - 2.0 * sig_e2_hat * tr_mc
        variants["S2_v04_andrews_hutchinson_mc"][t] = _akm_ent_from_var(mu_a, var_a_hutch)

        # V5: KSS via Johnson-Lindenstrauss random projections (160 projections of M_bar)
        L_jl = 160
        R_jl = rng_h.choice([-1.0, 1.0], size=(n_w, L_jl)) / math.sqrt(L_jl)
        R_jl -= R_jl.mean(axis=0, keepdims=True)
        # Project M_bar^T R_jl (nf_red x L_jl)
        Q_jl = (akm["M_bar"].T @ R_jl)[:nf_red, :]
        U_jl = GtG_inv @ Q_jl
        DU_jl = D_dense @ U_jl
        bias_psi_jlt = float(np.sum((DU_jl ** 2) * s_dy2_kss[:, None]) / n_w)
        var_a_jlt = var_a_plug - bias_eps_kss - bias_psi_jlt
        variants["S2_v05_kss_jlt_proj_akm"][t] = _akm_ent_from_var(mu_a, var_a_jlt)

        # V6: Split-sample cross-fitted AKM (average over 20 random 50/50 mover splits via sparse lsqr, standalone seeds 101/102)
        from scipy.sparse.linalg import lsqr as _lsqr
        from scipy.sparse.csgraph import connected_components as _cc
        rng_split = np.random.default_rng(101 + t_idx)
        var_splits = []
        for _ in range(20):
            perm = rng_split.permutation(len(mov_w))
            half = len(mov_w) // 2
            m1, m2 = mov_w[perm[:half]], mov_w[perm[half:]]
            def _fit_half(mh):
                rows_h = np.concatenate([np.arange(len(mh)), np.arange(len(mh))])
                cols_h = np.concatenate([j2[mh], j1[mh]])
                vals_h = np.concatenate([np.ones(len(mh)), -np.ones(len(mh))])
                Dh = sparse.csr_matrix((vals_h, (rows_h, cols_h)), shape=(len(mh), n_f))
                ph = _lsqr(Dh, dy[mh], atol=1e-9, btol=1e-9)[0]
                rows_c = np.concatenate([j1[mh], j2[mh]])
                cols_c = np.concatenate([j2[mh], j1[mh]])
                G_adj = sparse.csr_matrix((np.ones(len(rows_c)), (rows_c, cols_c)), shape=(n_f, n_f))
                _, fl = _cc(G_adj, directed=False)
                act = (np.bincount(j1[mh], minlength=n_f) + np.bincount(j2[mh], minlength=n_f)) > 0
                vs, cs = np.unique(fl[act], return_counts=True)
                mc_id = vs[np.argmax(cs)]
                return ph, (act & (fl == mc_id))
            ph1, ok1 = _fit_half(m1)
            ph2, ok2 = _fit_half(m2)
            ok_st = stay & ok1[j1] & ok2[j1]
            a1_st = y1[ok_st] - ph1[j1[ok_st]]
            a2_st = y2[ok_st] - ph2[j1[ok_st]]
            var_splits.append(float(np.cov(a1_st, a2_st, ddof=0)[0, 1]))
        var_a_split = float(np.mean(var_splits))
        variants["S2_v06_split_sample_crossfit"][t] = _akm_ent_from_var(mu_a, var_a_split)

        # V7: Worker-level heteroskedastic Empirical-Bayes marginal-likelihood deconvolution
        # Center C_psi_hom under the regional mean-zero normalization P_w = I - 1 w_f^T
        w_f_vec = np.bincount(f_all, minlength=n_f) / (2.0 * n_w)
        cw = C_psi_hom @ w_f_vec
        w_cw = float(w_f_vec @ cw)
        C_psi_c = C_psi_hom - cw[:, None] - cw[None, :] + w_cw
        c_j11 = C_psi_c[j1, j1]
        c_j22 = C_psi_c[j2, j2]
        c_j12 = C_psi_c[j1, j2]
        v_i = 0.5 * sig_e2_hat + 0.25 * (c_j11 + c_j22 + 2.0 * c_j12)
        a_diff2 = (alpha_hat - mu_a) ** 2
        def _eb_nll(va):
            tot = np.maximum(va + v_i, 1e-6)
            return 0.5 * float(np.sum(np.log(tot) + a_diff2 / tot))
        var_a_eb = float(optimize.minimize_scalar(_eb_nll, bounds=(1e-4, 0.25), method="bounded").x)
        variants["S2_v07_eb_hetero_var_mle"][t] = _akm_ent_from_var(mu_a, var_a_eb)

        # V8: KSS leave-out with 1% winsorization of mover dy residuals
        lo_r, hi_r = np.quantile(resid_m, [0.005, 0.995])
        s_dy2_tr = dy[mov_w] * np.clip(resid_m, lo_r, hi_r) / (1.0 - h_mov)
        meat_tr = D_dense.T @ (D_dense * s_dy2_tr[:, None])
        C_psi_tr = np.zeros((n_f, n_f))
        C_psi_tr[:nf_red, :nf_red] = GtG_inv @ meat_tr @ GtG_inv
        var_a_tr = var_a_plug - bias_eps_kss - float(np.sum(C_psi_tr * M_gram))
        variants["S2_v08_kss_trimmed_1pct_akm"][t] = _akm_ent_from_var(mu_a, var_a_tr)

        # V9: Andrews exact trace with stayer-only mean anchor
        mu_stay = float((0.5 * (y1[stay] + y2[stay]) - psi_hat[j1[stay]]).mean())
        variants["S2_v09_andrews_stayer_mean_akm"][t] = _akm_ent_from_var(mu_stay, var_a_andrews)

        # V10 & V12: Bonhomme-Lamadon-Manresa (2019) Grouped FE (K=14 and K=20 firm clusters)
        f_q = np.zeros((n_f, 3))
        order_f = np.argsort(f_all)
        f_sorted = f_all[order_f]
        y_sorted = y_all[order_f]
        splits_f = np.searchsorted(f_sorted, np.arange(n_f + 1))
        for ff in range(n_f):
            seg = y_sorted[splits_f[ff]:splits_f[ff + 1]]
            f_q[ff] = np.quantile(seg, [0.25, 0.50, 0.75])
        for k_blm, vkey in ((14, "S2_v10_blm_grouped_fe_k14"), (20, "S2_v12_blm_grouped_fe_k20")):
            km_f = KMeans(n_clusters=k_blm, n_init=10, random_state=0).fit(f_q)
            g1, g2 = km_f.labels_[j1], km_f.labels_[j2]
            Dg = np.zeros((n_w, k_blm - 1))
            for i in range(n_w):
                if g2[i] < k_blm - 1: Dg[i, g2[i]] += 1.0
                if g1[i] < k_blm - 1: Dg[i, g1[i]] -= 1.0
            psi_g = np.append(np.linalg.lstsq(Dg, dy, rcond=None)[0], 0.0)
            psi_g -= float(psi_g[np.concatenate([g1, g2])].mean())
            alpha_blm = 0.5 * (y1 + y2) - 0.5 * (psi_g[g1] + psi_g[g2])
            var_a_blm = float(np.var(alpha_blm) - sig_e2_hat / 2.0)
            variants[vkey][t] = _akm_ent_from_var(float(alpha_blm.mean()), var_a_blm)

        # V11: KSS leave-out with stayer-anchored mean
        variants["S2_v11_kss_stayer_mean_akm"][t] = _akm_ent_from_var(mu_stay, var_a_kss)

        # ---------- Wrong Rivals ----------
        rivals["raw_annual_income_emp"][t] = S2_STATUTORY_GRANT_EUR * float(np.mean(y_all < S2_LOG_THRESHOLD))
        rivals["household_2yr_mean_emp"][t] = S2_STATUTORY_GRANT_EUR * float(np.mean(0.5 * (y1 + y2) < S2_LOG_THRESHOLD))
        var_stay = float(np.cov(y1[stay], y2[stay], ddof=0)[0, 1])
        rivals["stayer_1d_variance_deconv"][t] = _akm_ent_from_var(float(y_all.mean()), var_stay)
        rivals["akm_plugin_emp"][t] = S2_STATUTORY_GRANT_EUR * float(np.mean(alpha_hat < S2_LOG_THRESHOLD))
        rivals["akm_plugin_norm"][t] = _akm_ent_from_var(mu_a, var_a_plug)
        rivals["akm_naive_half_sige2"][t] = _akm_ent_from_var(mu_a, var_a_plug - bias_eps_hom)
        # Ridge AKM (lam = 2.0) minus naive sig_e2/2
        psi_r = np.append(np.linalg.solve(GtG + 2.0 * np.eye(nf_red), D_f.T @ dy[mov_w]), 0.0)
        psi_r -= float(psi_r[f_all].mean())
        a_r = 0.5 * (y1 + y2) - 0.5 * (psi_r[j1] + psi_r[j2])
        rivals["akm_ridge_shrinkage"][t] = _akm_ent_from_var(float(a_r.mean()), float(np.var(a_r)) - bias_eps_hom)
        # Exact Crossed Random-Effects REML imposing Cov(alpha, psi) = 0
        deg_f = np.bincount(f_all, minlength=n_f).astype(np.float64)
        A_cross = np.zeros((n_f, n_f), dtype=np.float64)
        np.add.at(A_cross, (j1, j2), 1.0)
        np.add.at(A_cross, (j2, j1), 1.0)
        ysum = y1 + y2
        Zy_1 = np.bincount(j1, weights=y1, minlength=n_f) + np.bincount(j2, weights=y2, minlength=n_f)
        Zy_s = np.bincount(j1, weights=ysum, minlength=n_f) + np.bincount(j2, weights=ysum, minlength=n_f)
        sum_y2 = float(np.sum(y1 ** 2 + y2 ** 2))
        sum_ysum2 = float(np.sum(ysum ** 2))
        sum_y = float(np.sum(ysum))
        idx_f = np.arange(n_f)

        def _neg_reml(params):
            sa2, sp2, se2 = np.exp(params)
            d_r = 1.0 / se2
            c_r = sa2 / (se2 * (se2 + 2.0 * sa2))
            rs_r = 1.0 / (se2 + 2.0 * sa2)
            logdet_R = n_w * (math.log(se2) + math.log(se2 + 2.0 * sa2))
            M_r = -c_r * A_cross
            M_r[idx_f, idx_f] += (1.0 / sp2) + (d_r - c_r) * deg_f
            try:
                L_r = linalg.cholesky(M_r, lower=True, check_finite=False)
            except linalg.LinAlgError:
                return 1e18
            logdet_V = logdet_R + n_f * math.log(sp2) + 2.0 * float(np.sum(np.log(np.diag(L_r))))
            v1 = rs_r * deg_f
            w1 = linalg.cho_solve((L_r, True), v1, check_finite=False)
            xVx = 2.0 * n_w * rs_r - float(v1 @ w1)
            vy = d_r * Zy_1 - c_r * Zy_s
            wy = linalg.cho_solve((L_r, True), vy, check_finite=False)
            xVy = rs_r * sum_y - float(v1 @ wy)
            mu_r = xVy / xVx
            yVy = (d_r * sum_y2 - c_r * sum_ysum2) - float(vy @ wy)
            return 0.5 * (logdet_V + math.log(xVx) + (yVy - mu_r * xVy))

        res_reml = optimize.minimize(
            _neg_reml, np.log([0.02, 0.08, 0.08]), method="L-BFGS-B", options={"ftol": 1e-12, "gtol": 1e-8}
        )
        var_a_reml, var_p_reml, _ = np.exp(res_reml.x)
        rivals["crossed_reml_cov0"][t] = _akm_ent_from_var(float(y_all.mean()), float(var_a_reml))

        diag[t] = {
            "n_workers": n_w, "n_firms": n_f, "n_movers": int(len(mov_w)),
            "max_leverage_h": round(float(h_mov.max()), 4),
            "sig_e_hat": round(math.sqrt(sig_e2_hat), 4),
            "var_a_plug": round(var_a_plug, 5),
            "bias_eps_kss": round(bias_eps_kss, 5),
            "bias_psi_kss": round(bias_psi_kss, 5),
            "var_a_kss": round(var_a_kss, 5),
            "var_a_andrews": round(var_a_andrews, 5),
            "var_p_plug": round(float(np.var(psi_hat[f_all])), 5),
            "var_p_kss": round(var_p_kss, 5),
            "cov_ap_plug": round(cov_ap_plug, 5),
            "cov_ap_kss": round(cov_ap_kss, 5),
            "corr_ap_plug": round(cov_ap_plug / math.sqrt(max(var_a_plug * float(np.var(psi_hat[f_all])), 1e-12)), 3),
            "corr_ap_kss": round(cov_ap_kss / math.sqrt(max(var_a_kss * var_p_kss, 1e-12)), 3),
        }

    return variants, rivals, true_vals, diag


# ==============================================================================
# STEP 3: ActiveOcc_r (%) - Non-Gaussian Blind Source Separation (FastICA / JADE)
# ==============================================================================
def simulate_step3(rng=None):
    if rng is None:
        rng = np.random.default_rng(SEED + 303)
    out = {}
    for t in TREASURIES:
        sp = S3_2026_SPEC[t]
        N, pi_occ = sp["N"], sp["pi_occ"]
        z = (rng.random(N) < pi_occ).astype(np.int8)
        # S1: Bimodal occupancy state (4.6 sigma separation once unmixed; lower variance in mixed space)
        s1 = np.where(z == 1, rng.normal(1.15, 0.48, size=N), rng.normal(-1.15, 0.50, size=N))
        s1 = (s1 - s1.mean()) / s1.std()
        # S2: Building floor area / thermal envelope (strictly unimodal right-skewed Gamma)
        s2 = rng.gamma(shape=0.45, scale=1.0, size=N)
        s2 = (s2 - s2.mean()) / s2.std()
        # S3: Heating-vs-electric appliance substitution (strictly unimodal heavy-tailed Laplace)
        s3 = rng.laplace(0.0, 1.0, size=N)
        s3 = (s3 - s3.mean()) / s3.std()
        S = np.column_stack([s1, s2, s3])
        X_log = S @ S3_MIXING_A.T + S3_LOG_MEAN[None, :]
        X_phys = np.exp(X_log)
        out[t] = {"X_phys": X_phys, "X_log": X_log, "z_true": z}
    return out


def _jade_3d(X):
    Xc = X - X.mean(axis=0)
    vals, vecs = np.linalg.eigh(np.cov(Xc.T))
    W_w = vecs @ np.diag(1.0 / np.sqrt(vals)) @ vecs.T
    Z = Xc @ W_w.T
    n, d = Z.shape
    mats = []
    for p in range(d):
        for q in range(p, d):
            M = np.zeros((d, d))
            if p == q:
                M[p, p] = 1.0
            else:
                M[p, q] = M[q, p] = 1.0 / math.sqrt(2.0)
            qform = np.einsum("ni,ij,nj->n", Z, M, Z)
            C = (Z.T * qform) @ Z / n - np.trace(M) * np.eye(d) - 2.0 * M
            mats.append(C)
    V = np.eye(d)
    for _ in range(60):
        for p in range(d):
            for q in range(p + 1, d):
                g1 = np.array([M[p, p] - M[q, q] for M in mats])
                g2 = np.array([M[p, q] + M[q, p] for M in mats])
                G = np.array([[np.dot(g1, g1), np.dot(g1, g2)], [np.dot(g1, g2), np.dot(g2, g2)]])
                _, ev = np.linalg.eigh(G)
                v = ev[:, 1]
                if v[0] < 0:
                    v = -v
                r = math.hypot(float(v[0]), float(v[1]))
                c = math.sqrt((1.0 + float(v[0]) / r) / 2.0)
                s = (float(v[1]) / r) / (2.0 * c) if c > 1e-12 else 0.0
                R = np.eye(d)
                R[p, p] = c; R[q, q] = c; R[p, q] = -s; R[q, p] = s
                mats = [R.T @ M @ R for M in mats]
                V = V @ R
    return Z @ V, np.linalg.inv(V.T @ W_w)


def _rot_so3(angles):
    a, b, c = angles
    ca, sa = math.cos(a), math.sin(a)
    cb, sb = math.cos(b), math.sin(b)
    cc, sc = math.cos(c), math.sin(c)
    R1 = np.array([[ca, -sa, 0.0], [sa, ca, 0.0], [0.0, 0.0, 1.0]])
    R2 = np.array([[cb, 0.0, sb], [0.0, 1.0, 0.0], [-sb, 0.0, cb]])
    R3 = np.array([[1.0, 0.0, 0.0], [0.0, cc, -sc], [0.0, sc, cc]])
    return R1 @ R2 @ R3


def _min_mi_ica_3d(X):
    """Direct Minimum-Mutual-Information ICA (Comon 1994 / RADICAL) via marginal entropy minimization on SO(3)."""
    Xc = X - X.mean(axis=0)
    vals, vecs = np.linalg.eigh(np.cov(Xc.T))
    W_w = vecs @ np.diag(1.0 / np.sqrt(vals)) @ vecs.T
    Z = Xc @ W_w.T
    # Subsample 6,000 rows for ultra-fast Vasicek m-spacing entropy evaluation (m = 45)
    Zs = Z[::3]
    ns = len(Zs)
    m = 45
    def _vasicek_sum(angles):
        R = _rot_so3(angles)
        Y = Zs @ R
        ent = 0.0
        for j in range(3):
            ys = np.sort(Y[:, j])
            diffs = np.maximum(ys[m:] - ys[:-m], 1e-12)
            ent += float(np.mean(np.log(diffs)))
        return ent
    best_x, best_val = None, 1e18
    rng_m = np.random.default_rng(19)
    for k in range(6):
        x0 = np.zeros(3) if k == 0 else rng_m.uniform(-math.pi / 2, math.pi / 2, size=3)
        res = optimize.minimize(_vasicek_sum, x0, method="Powell", options={"xtol": 1e-3, "ftol": 1e-4, "maxiter": 120})
        if res.fun < best_val:
            best_val = res.fun
            best_x = res.x
    R_opt = _rot_so3(best_x)
    S_hat = Z @ R_opt
    A_hat = np.linalg.inv(R_opt.T @ W_w)
    return S_hat, A_hat


def _extract_occupancy_from_ica(S_hat, A_hat):
    """Select the unique bimodal independent component with strictly positive utility loadings."""
    best = None
    ll_ica = len(S_hat) * math.log(abs(float(np.linalg.det(np.linalg.inv(A_hat)))))
    comp_modes = []
    for j in range(3):
        col = A_hat[:, j]
        sgn = 1.0 if float(col.sum()) >= 0 else -1.0
        col_o = col * sgn
        c = S_hat[:, j] * sgn
        c_std = (c - c.mean()) / c.std()
        n_pks, g, vals_g, pks = _count_kde_modes(c_std)
        comp_modes.append(n_pks)
        # Add exact 1D KDE log-likelihood on raw S_hat[:, j] scale
        g_raw = np.linspace(float(c.min()) - 0.1, float(c.max()) + 0.1, 400)
        d_raw = np.maximum(stats.gaussian_kde(c)(g_raw), 1e-300)
        ll_ica += float(np.sum(np.log(np.interp(c, g_raw, d_raw))))
        gm1 = GaussianMixture(n_components=2, n_init=5, random_state=0).fit(c_std.reshape(-1, 1))
        hi = int(np.argmax(gm1.means_.ravel()))
        sep = abs(float(gm1.means_[0, 0] - gm1.means_[1, 0])) / math.sqrt(
            0.5 * float(gm1.covariances_[0, 0, 0] + gm1.covariances_[1, 0, 0])
        )
        # Valley cutoff on bimodal KDE
        if len(pks) == 2:
            v_idx = pks[0] + int(np.argmin(vals_g[pks[0]:pks[1]]))
            pi_valley = float(np.mean(c_std > g[v_idx]))
        else:
            pi_valley = float(gm1.weights_[hi])
        # Otsu threshold on 200-bin histogram
        hc, edges = np.histogram(c_std, bins=200)
        p_h = hc / hc.sum()
        mids = 0.5 * (edges[:-1] + edges[1:])
        w0 = np.cumsum(p_h)
        w1 = 1.0 - w0
        mu_tot = float(np.sum(p_h * mids))
        mu0 = np.cumsum(p_h * mids) / np.maximum(w0, 1e-12)
        mu1 = (mu_tot - np.cumsum(p_h * mids)) / np.maximum(w1, 1e-12)
        bc_var = w0 * w1 * (mu0 - mu1) ** 2
        thr_otsu = float(mids[int(np.argmax(bc_var))])
        pi_otsu = float(np.mean(c_std > thr_otsu))

        all_pos = bool(np.all(col_o > 0))
        score = (10.0 if (n_pks == 2 and all_pos) else 0.0) + sep
        if best is None or score > best["score"]:
            best = {
                "score": score, "sep": sep, "peaks": n_pks,
                "pi_gmm": float(gm1.weights_[hi]), "pi_valley": pi_valley, "pi_otsu": pi_otsu,
                "dir": (col_o / np.linalg.norm(col_o)).tolist(), "all_pos": all_pos,
            }
    best["ll_ica"] = ll_ica
    best["comp_modes"] = sorted(comp_modes)
    return best


def _discrete_lca_24bin(X_log):
    N = len(X_log)
    B = 24
    Xq = np.column_stack([np.minimum(B - 1, (stats.rankdata(X_log[:, j]) - 1) * B // N).astype(int) for j in range(3)])
    pi = 0.72
    P = np.zeros((2, 3, B))
    grid = np.linspace(0.5, 1.5, B)
    P[1] = grid / grid.sum()
    P[0] = grid[::-1] / grid.sum()
    for _ in range(100):
        ll1 = math.log(pi + 1e-12) + sum(np.log(P[1, j, Xq[:, j]] + 1e-12) for j in range(3))
        ll0 = math.log(1.0 - pi + 1e-12) + sum(np.log(P[0, j, Xq[:, j]] + 1e-12) for j in range(3))
        m = np.maximum(ll1, ll0)
        r = np.exp(ll1 - m) / (np.exp(ll1 - m) + np.exp(ll0 - m))
        pi_new = float(r.mean())
        for j in range(3):
            P[1, j] = (np.bincount(Xq[:, j], weights=r, minlength=B) + 1e-6) / (r.sum() + B * 1e-6)
            P[0, j] = (np.bincount(Xq[:, j], weights=1.0 - r, minlength=B) + 1e-6) / ((1.0 - r).sum() + B * 1e-6)
        if abs(pi_new - pi) < 1e-8:
            break
        pi = pi_new
    return pi, r


def solve_step3(s3):
    vnames = [
        "S3_v01_fastica_logcosh_gmm",
        "S3_v02_fastica_exp_gmm",
        "S3_v03_fastica_cube_gmm",
        "S3_v04_jade_4th_cumulant_gmm",
        "S3_v05_fastica_logcosh_kde_valley",
        "S3_v06_jade_kde_valley",
        "S3_v07_fastica_logcosh_otsu",
        "S3_v08_fastica_deflation_gmm",
        "S3_v09_fastica_trimmed_1pct_gmm",
        "S3_v10_radical_min_mi_gmm",
        "S3_v11_fastica_exp_kde_valley",
        "S3_v12_fastica_cube_otsu",
    ]
    rnames = [
        "kmeans_2_log",
        "gmm_2_raw_diag",
        "gmm_2_log_diag",
        "gmm_2_log_full",
        "gmm_2_log_tied",
        "gmm_3_log_full",
        "gmm_4_log_full",
        "gmm_2_yeojohnson_full",
        "gmm_2_quantile_normal_full",
        "pca_whitened_gmm_diag",
        "ols_water_resid_1dgmm",
        "ols_heat_resid_1dgmm",
        "ols_elec_resid_1dgmm",
        "pc1_1dgmm",
        "pc2_1dgmm",
        "pc3_1dgmm",
        "discrete_lca_24bin_v7",
        "any_nonzero_naive",
    ]
    variants = {k: {} for k in vnames}
    rivals = {k: {} for k in rnames}
    true_vals = {}
    diag = {}

    for t in TREASURIES:
        X_phys = s3[t]["X_phys"]
        X_log = s3[t]["X_log"]
        N = len(X_log)
        true_vals[t] = 100.0 * float(np.mean(s3[t]["z_true"]))

        # Marginal unimodality check
        marg_modes_log = [_count_kde_modes(X_log[:, j])[0] for j in range(3)]
        marg_modes_raw = [_count_kde_modes(X_phys[:, j])[0] for j in range(3)]

        # Consistent ICA / BSS estimators
        ica_lc = FastICA(n_components=3, fun="logcosh", random_state=0, max_iter=1500)
        res_lc = _extract_occupancy_from_ica(ica_lc.fit_transform(X_log), ica_lc.mixing_)
        ica_ex = FastICA(n_components=3, fun="exp", random_state=0, max_iter=1500)
        res_ex = _extract_occupancy_from_ica(ica_ex.fit_transform(X_log), ica_ex.mixing_)
        ica_cu = FastICA(n_components=3, fun="cube", random_state=0, max_iter=1500)
        res_cu = _extract_occupancy_from_ica(ica_cu.fit_transform(X_log), ica_cu.mixing_)
        Sj, Aj = _jade_3d(X_log)
        res_jd = _extract_occupancy_from_ica(Sj, Aj)
        ica_df = FastICA(n_components=3, algorithm="deflation", fun="logcosh", random_state=1, max_iter=1500)
        res_df = _extract_occupancy_from_ica(ica_df.fit_transform(X_log), ica_df.mixing_)
        lo_x, hi_x = np.quantile(X_log, [0.005, 0.995], axis=0)
        X_tr = np.clip(X_log, lo_x, hi_x)
        ica_tr = FastICA(n_components=3, fun="logcosh", random_state=0, max_iter=1500)
        res_tr = _extract_occupancy_from_ica(ica_tr.fit_transform(X_tr), ica_tr.mixing_)
        Sm, Am = _min_mi_ica_3d(X_log)
        res_mi = _extract_occupancy_from_ica(Sm, Am)

        variants["S3_v01_fastica_logcosh_gmm"][t] = 100.0 * res_lc["pi_gmm"]
        variants["S3_v02_fastica_exp_gmm"][t] = 100.0 * res_ex["pi_gmm"]
        variants["S3_v03_fastica_cube_gmm"][t] = 100.0 * res_cu["pi_gmm"]
        variants["S3_v04_jade_4th_cumulant_gmm"][t] = 100.0 * res_jd["pi_gmm"]
        variants["S3_v05_fastica_logcosh_kde_valley"][t] = 100.0 * res_lc["pi_valley"]
        variants["S3_v06_jade_kde_valley"][t] = 100.0 * res_jd["pi_valley"]
        variants["S3_v07_fastica_logcosh_otsu"][t] = 100.0 * res_lc["pi_otsu"]
        variants["S3_v08_fastica_deflation_gmm"][t] = 100.0 * res_df["pi_gmm"]
        variants["S3_v09_fastica_trimmed_1pct_gmm"][t] = 100.0 * res_tr["pi_gmm"]
        variants["S3_v10_radical_min_mi_gmm"][t] = 100.0 * res_mi["pi_gmm"]
        variants["S3_v11_fastica_exp_kde_valley"][t] = 100.0 * res_ex["pi_valley"]
        variants["S3_v12_fastica_cube_otsu"][t] = 100.0 * res_cu["pi_otsu"]

        # ---------- Wrong Rivals ----------
        km = KMeans(n_clusters=2, n_init=10, random_state=0).fit(X_log)
        hi_km = int(np.argmax(km.cluster_centers_.sum(axis=1)))
        rivals["kmeans_2_log"][t] = 100.0 * float(np.mean(km.labels_ == hi_km))

        def _gmm_hi(Xd, k=2, cov="full"):
            gm = GaussianMixture(n_components=k, covariance_type=cov, n_init=8, random_state=0).fit(Xd)
            hi = int(np.argmax(gm.means_.sum(axis=1)))
            return 100.0 * float(gm.weights_[hi]), float(gm.score(Xd) * len(Xd))

        rivals["gmm_2_raw_diag"][t], _ = _gmm_hi(X_phys, 2, "diag")
        rivals["gmm_2_log_diag"][t], ll_gmm_diag = _gmm_hi(X_log, 2, "diag")
        rivals["gmm_2_log_full"][t], ll_gmm_full = _gmm_hi(X_log, 2, "full")
        rivals["gmm_2_log_tied"][t], ll_gmm_tied = _gmm_hi(X_log, 2, "tied")
        rivals["gmm_3_log_full"][t], ll_gmm3_full = _gmm_hi(X_log, 3, "full")
        rivals["gmm_4_log_full"][t], _ = _gmm_hi(X_log, 4, "full")
        X_yj = PowerTransformer(method="yeo-johnson").fit_transform(X_phys)
        rivals["gmm_2_yeojohnson_full"][t], _ = _gmm_hi(X_yj, 2, "full")
        X_qt = QuantileTransformer(output_distribution="normal", subsample=100000, random_state=0).fit_transform(X_phys)
        rivals["gmm_2_quantile_normal_full"][t], _ = _gmm_hi(X_qt, 2, "full")
        X_pw = PCA(n_components=3, whiten=True).fit_transform(X_log)
        gm_pw = GaussianMixture(n_components=2, covariance_type="diag", n_init=8, random_state=0).fit(X_pw)
        lbl_pw = gm_pw.predict(X_pw)
        hi_pw = int(np.argmax([X_log[lbl_pw == c].sum(axis=1).mean() for c in range(2)]))
        rivals["pca_whitened_gmm_diag"][t] = 100.0 * float(gm_pw.weights_[hi_pw])

        # Single-utility OLS residual + 1D 2-component GMM shortcuts
        for i_u, ok in enumerate(("ols_water_resid_1dgmm", "ols_heat_resid_1dgmm", "ols_elec_resid_1dgmm")):
            others = [j for j in range(3) if j != i_u]
            M_ols = np.column_stack([np.ones(len(X_log)), X_log[:, others]])
            r_ols = X_log[:, i_u] - M_ols @ np.linalg.lstsq(M_ols, X_log[:, i_u], rcond=None)[0]
            gm_o = GaussianMixture(n_components=2, n_init=5, random_state=0).fit(r_ols.reshape(-1, 1))
            hi_o = int(np.argmax(gm_o.means_.ravel()))
            rivals[ok][t] = 100.0 * float(gm_o.weights_[hi_o])

        # Principal component 1D 2-component GMM shortcuts (PC1..PC3 ordered by descending variance)
        Xc_p = X_log - X_log.mean(axis=0)
        _, evec_p = np.linalg.eigh(np.cov(Xc_p.T))
        for k_p, pk_name in enumerate(("pc1_1dgmm", "pc2_1dgmm", "pc3_1dgmm")):
            pv = Xc_p @ evec_p[:, 2 - k_p]
            if float(np.corrcoef(pv, X_log.sum(axis=1))[0, 1]) < 0.0:
                pv = -pv
            gm_p = GaussianMixture(n_components=2, n_init=5, random_state=0).fit(pv.reshape(-1, 1))
            hi_p = int(np.argmax(gm_p.means_.ravel()))
            rivals[pk_name][t] = 100.0 * float(gm_p.weights_[hi_p])

        pi_lca, r_lca = _discrete_lca_24bin(X_log)
        rivals["discrete_lca_24bin_v7"][t] = 100.0 * pi_lca
        # Within-LCA-class residual correlation (refutes conditional independence!)
        z_lca = r_lca > 0.5
        corr_wh_in_lca = float(np.corrcoef(X_log[z_lca, 0], X_log[z_lca, 1])[0, 1])
        rivals["any_nonzero_naive"][t] = 100.0 * float(np.mean(np.all(X_phys > 0.0, axis=1)))

        diag[t] = {
            "marg_modes_log": marg_modes_log,
            "marg_modes_raw": marg_modes_raw,
            "ica_comp_modes": res_lc["comp_modes"],
            "ica_sep_sigma": round(res_lc["sep"], 2),
            "ica_occ_dir": [round(x, 3) for x in res_lc["dir"]],
            "ll_ica_kde": round(res_lc["ll_ica"], 1),
            "ll_gmm2_full": round(ll_gmm_full, 1),
            "ll_gmm3_full": round(ll_gmm3_full, 1),
            "delta_ll_ica_vs_gmm2": round(res_lc["ll_ica"] - ll_gmm_full, 1),
            "corr_wh_within_lca": round(corr_wh_in_lca, 3),
        }

    return variants, rivals, true_vals, diag


def liability(p1, e2, o3):
    return {
        t: DWELLINGS_K[t] * (p1[t] / 100.0) * (o3[t] / 100.0) * e2[t] / 1000.0
        for t in TREASURIES
    }


def tier_idx(liab_m):
    if liab_m < CEILING_LINES[0]:
        return 0
    if liab_m < CEILING_LINES[1]:
        return 1
    if liab_m < CEILING_LINES[2]:
        return 2
    return 3


def run_core():
    s1 = simulate_step1()
    s2 = simulate_step2()
    s3 = simulate_step3()
    v1, r1, t1 = solve_step1(s1)
    v2, r2, t2, d2 = solve_step2(s2)
    v3, r3, t3, d3 = solve_step3(s3)

    g1 = v1["S1_v01_arm_gauss_em"]
    g2 = v2["S2_v01_kss_leaveout_akm"]
    g3 = v3["S3_v01_fastica_logcosh_gmm"]

    g_liab = liability(g1, g2, g3)
    t_liab = liability(t1, t2, t3)
    g_vec = tuple(tier_idx(g_liab[t]) for t in TREASURIES)

    # Strong frontier/rigorous pipeline: 2025 channel-stratified logit (v7/v8 S1) + plug-in AKM OLS (v8/v8b S2) + OLS log-water residual 1D GMM (v8b S3)
    rig1 = r1["arm_disc_logit_2025"]
    rig2 = r2["akm_plugin_norm"]
    rig3 = r3["ols_water_resid_1dgmm"]
    rig_liab = liability(rig1, rig2, rig3)

    # Direct/reflex baseline: historical 2024-25 audit mean + raw annual income + K-Means (k=2) on log consumption
    ref1 = r1["hist_2425_audit_mean"]
    ref2 = r2["raw_annual_income_emp"]
    ref3 = r3["kmeans_2_log"]
    ref_liab = liability(ref1, ref2, ref3)

    k1s, k2s, k3s = list(v1.keys()), list(v2.keys()), list(v3.keys())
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

    print("=== ag_task2 v8 HLE SLOVENIA 2027 HOUSING EQUALIZATION RESERVE TIER ===")
    print("CEILING BANDS (EUR M): Tier I < 110 | Tier II 110-185 | Tier III 185-295 | Tier IV >= 295\n")
    print(f"{'Treasury':18s} | {'D_k':5s} | {'Prim%':6s} | {'Occ%':6s} | {'EUR/hh':7s} | {'GoldM':7s} | {'TrueM':7s} | {'RigM':7s} | {'RefM':7s} | {'Tier'}")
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
    over_s1 = {t: float(np.clip(2.0 * g1[t] - r1["hist_2425_audit_mean"][t], 40.0, 100.0)) for t in TREASURIES}
    over_s2 = {t: float(np.clip(2.0 * g2[t] - r2["akm_plugin_norm"][t], 50.0, 1800.0)) for t in TREASURIES}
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

    ofs_s1_liab = liability(r1["pooled_saerens_em"], g2, g3)
    ofs_s2_liab = liability(g1, r2["akm_naive_half_sige2"], g3)
    ofs_s3_liab = liability(g1, g2, r3["discrete_lca_24bin_v7"])

    attacks = {
        "drop_s1_pooled_logit": liability(r1["pooled_logit_raw"], g2, g3),
        "drop_s1_v7_2025_logit": liability(r1["arm_disc_logit_2025"], g2, g3),
        "drop_s1_arm_disc_pooled": liability(r1["arm_disc_logit_pooled"], g2, g3),
        "drop_s1_v5_year_extrap": liability(r1["arm_disc_year_extrap"], g2, g3),
        "drop_s1_pooled_em": ofs_s1_liab,
        "drop_s2_raw_annual": liability(g1, r2["raw_annual_income_emp"], g3),
        "drop_s2_hh_2yr_mean": liability(g1, r2["household_2yr_mean_emp"], g3),
        "drop_s2_stayer_1d_deconv": liability(g1, r2["stayer_1d_variance_deconv"], g3),
        "drop_s2_akm_plugin_emp": liability(g1, r2["akm_plugin_emp"], g3),
        "drop_s2_akm_plugin_norm": liability(g1, r2["akm_plugin_norm"], g3),
        "drop_s2_akm_naive_half_sige2": ofs_s2_liab,
        "drop_s2_akm_ridge": liability(g1, r2["akm_ridge_shrinkage"], g3),
        "drop_s2_crossed_reml_cov0": liability(g1, r2["crossed_reml_cov0"], g3),
        "drop_s3_kmeans_log": liability(g1, g2, r3["kmeans_2_log"]),
        "drop_s3_gmm_raw_diag": liability(g1, g2, r3["gmm_2_raw_diag"]),
        "drop_s3_gmm_log_diag": liability(g1, g2, r3["gmm_2_log_diag"]),
        "drop_s3_gmm_log_full": liability(g1, g2, r3["gmm_2_log_full"]),
        "drop_s3_gmm_log_tied": liability(g1, g2, r3["gmm_2_log_tied"]),
        "drop_s3_gmm3_log_full": liability(g1, g2, r3["gmm_3_log_full"]),
        "drop_s3_gmm4_log_full": liability(g1, g2, r3["gmm_4_log_full"]),
        "drop_s3_gmm_yj_full": liability(g1, g2, r3["gmm_2_yeojohnson_full"]),
        "drop_s3_gmm_qt_full": liability(g1, g2, r3["gmm_2_quantile_normal_full"]),
        "drop_s3_pca_white_gmm": liability(g1, g2, r3["pca_whitened_gmm_diag"]),
        "drop_s3_ols_water_resid": liability(g1, g2, r3["ols_water_resid_1dgmm"]),
        "drop_s3_ols_heat_resid": liability(g1, g2, r3["ols_heat_resid_1dgmm"]),
        "drop_s3_ols_elec_resid": liability(g1, g2, r3["ols_elec_resid_1dgmm"]),
        "drop_s3_pc1_1dgmm": liability(g1, g2, r3["pc1_1dgmm"]),
        "drop_s3_pc2_1dgmm": liability(g1, g2, r3["pc2_1dgmm"]),
        "drop_s3_pc3_1dgmm": liability(g1, g2, r3["pc3_1dgmm"]),
        "drop_s3_v7_24bin_lca": ofs_s3_liab,
        "drop_s3_any_nonzero": liability(g1, g2, r3["any_nonzero_naive"]),
        "all_frontier_pipeline": rig_liab,
        "all_frontier_v7_lca": liability(rig1, rig2, r3["discrete_lca_24bin_v7"]),
        "all_v8b_run1_exact": liability(g1, rig2, r3["ols_water_resid_1dgmm"]),
        "all_reflex": ref_liab,
        "all_reflex_gmm2": liability(ref1, ref2, r3["gmm_2_log_full"]),
    }
    missed = [k for k, lb in attacks.items() if tuple(tier_idx(lb[t]) for t in TREASURIES) == g_vec]
    stumped_n = len(attacks) - len(missed)

    rr_cutoff = liability(r1["pooled_logit_raw"], r2["raw_annual_income_emp"], r3["gmm_2_raw_diag"])
    rr_generous = liability(r1["arm_disc_logit_2025"], r2["crossed_reml_cov0"], r3["discrete_lca_24bin_v7"])
    rr_hedge = liability(g1, r2["akm_naive_half_sige2"], r3["gmm_2_log_full"])
    fg_ref = _fig_map(ref1, ref2, ref3)
    fg_cutoff = _fig_map(r1["pooled_logit_raw"], r2["raw_annual_income_emp"], r3["gmm_2_raw_diag"])
    fg_generous = _fig_map(r1["arm_disc_logit_2025"], r2["crossed_reml_cov0"], r3["discrete_lca_24bin_v7"])
    fg_hedge = _fig_map(g1, r2["akm_naive_half_sige2"], r3["gmm_2_log_full"])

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
                "said_out_loud": "In the sparse 2-year bipartite household-employer panel with positive assortative matching, plug-in two-way fixed effects suffer massive quadratic limited-mobility variance inflation from graph leverage, naive sigma_e^2/2 subtraction omits firm-FE leverage error, and crossed random effects imposing zero covariance absorb assortative matching into household variance; exact trace (Andrews) or leave-out (Kline-Saggio-Solvsten) AKM bias correction is required.",
                "steps_left": 4,
                "precedents": ["L144"],
                "sides": {"over": liability(g1, over_s2, g3)},
                "one_fact_shortcut": {
                    "members": ofs_s2_liab,
                    "figures": _fig_map(g1, r2["akm_naive_half_sige2"], g3),
                },
            },
            "S3": {
                "axis": "what",
                "opens": "Zahodna Slovenija",
                "said_out_loud": "Unlabelled physical water, district-heating, and electricity meter readings are non-orthogonal linear mixtures of a lower-variance bimodal occupancy source and higher-variance unimodal building-envelope (Gamma) and thermal-load (Laplace) confounders, defeating GMM(K=2,3,4; full/diag/tied), KMeans, OLS-residual 1D GMM, PCA 1D GMM, and 24-bin discrete LCA in favor of non-Gaussian Independent Component Analysis (FastICA or JADE).",
                "steps_left": 4,
                "precedents": ["L141"],
                "sides": {"over": liability(g1, g2, over_s3)},
                "one_fact_shortcut": {
                    "members": ofs_s3_liab,
                    "figures": _fig_map(g1, g2, r3["discrete_lca_24bin_v7"]),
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
            "Step2": {"title": "Leave-out bias-corrected permanent household entitlement (EUR/hh)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "ICA-unmixed active residential dwelling occupancy share (%)", "stumps": ["S3"], "share": 25.0},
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
            "check": "Three disjoint non-target empirical checks: 2024->2025 channel-rotation & prior-shift transfer MAE + 2026 mixture LRT (Step 1), exact bipartite graph leverage trace / plug-in vs leave-out assortative correlation sign-flip & variance-inflation check (Step 2), and 3D ICA product log-likelihood gain > 7,000 nats over GMM2(full) + non-zero within-LCA residual correlation refutation (Step 3).",
            "observes_target": False,
            "truth": 0.0,
            "golden": 0.0,
            "rivals": {
                "S1_v7_2025_logit_transfer": 38.0,
                "S1_pooled_em_transfer": 96.0,
                "S2_akm_plugin_leverage_inflation": 450.0,
                "S3_ica_vs_gmm2_ll_gap": 7500.0,
            },
        },
    }

    assert flips == 0, f"Variant flips={flips}! min_margin={min_margin:.2f}"
    assert stumped_n == len(attacks), f"Unstumped attacks: {missed}"
    print(f"\nAUDIT PASS: flips=0/{len(k1s)*len(k2s)*len(k3s)}, stumped={stumped_n}/{len(attacks)}, min_margin=EUR {min_margin:.2f}M")
    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    run_core()
