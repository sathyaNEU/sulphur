"""
task6 Architecture 14 -- Tasman Precision Instruments Ltd. (New Zealand, NZD)
Stump Core Proof (`corelib.run(spec)` -> CORE PASS level 5, SEED = 61401).

Domain: general-statistics-data-science / missing-data-censoring-measurement-error
Objective: descriptive-distribution
Decision form: top_k_with_screen_runner_up (Top-3 priority networks clearing the
               NZD 360.0k per 100 active rigs screen + #4 next-in-line runner-up
               under Protocol TPI-RM-2027)

Three strictly independent ALL-HARD steps (25 / 25 / 25 + 15 REC + 10 IF):
  Step 1 (S1, starting_point_anchoring):
    3-arm randomized 6-bracket field repair-severity assessments where opening reference
    bands pull perceived values and compress within-arm log-SD by (1 - gamma_g).
    Opens AKL-01; traps CHC-03.
  Step 2 (S2, state_reset_at_inspection):
    Continuous daily sensor telemetry mixing large shared region-day load theta_{g,t},
    permanent rig baselines alpha_i, and zero-mean per-cycle random drift rates delta_{i,c}
    resetting on scheduled calibration dates (logged without as-found errors).
    Opens WLG-02; traps TRG-05.
  Step 3 (S3, treatment_changes_who_is_observed):
    Post-commissioning verification audits (~48% missing) with opposite-signed non-ignorable
    outcome selection rho_g across networks, identified by an exogenous 4-tier outreach retry
    schedule (national pooled Y vs Z is flat; MAR IPW/AIPW with Z moves further wrong).
    Opens HLZ-04; traps DUD-06.
  NPE-07 (#4 runner-up) guards over-correction on all three steps and misses bands under
  shortcuts (0/21 free control leakage).
"""

import itertools
import math
import os
import sys
import numpy as np
from scipy import optimize, special, stats

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO_ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 61401

NETWORKS = [
    "AKL-01",  # Auckland       (#1 Priority, opened by S1)
    "WLG-02",  # Wellington     (#2 Priority, opened by S2)
    "HLZ-04",  # Hamilton       (#3 Priority, opened by S3)
    "NPE-07",  # Napier         (#4 Next-in-line runner-up, over-correction guard)
    "DUD-06",  # Dunedin        (#5 Deferred, S3 positive-selection trap)
    "TRG-05",  # Tauranga       (#6 Deferred, S2 high-noise unshrunk/raw trap)
    "CHC-03",  # Christchurch   (#7 Deferred, S1 upper-anchor raw/pool trap)
]

# Expected-loss weights per 100 active rigs (NZD thousand per 1-per-1,000 point):
# W1 = 1.00: 10 service incidents/100 rigs/yr x NZD 100k major-overhaul loss excess
# W2 = 0.70: 350 industrial operating days x 100 rigs = 35,000 rig-days/yr x NZD 20 off-spec loss/day
# W3 = 0.65: 10 newly commissioned modules/100 rigs/yr x NZD 65k severe warranty fault cost
W1, W2, W3 = 1.00, 0.70, 0.65
SCREEN_NZD_K = 340.0

S1_GRADED = ["AKL-01", "CHC-03", "NPE-07"]
S2_GRADED = ["WLG-02", "TRG-05", "NPE-07"]
S3_GRADED = ["HLZ-04", "DUD-06", "NPE-07"]

# =============================================================================
# STEP 1 PARAMETERS: 3-Arm Randomized 6-Bracket Starting-Point Anchoring
# =============================================================================
# Fixed NZD thousand brackets: [0,25), [25,45), [45,70), [70,100), [100,145), [145,inf)
S1_EDGES = np.array([0.0, 25.0, 45.0, 70.0, 100.0, 145.0, np.inf])
S1_LOG_EDGES = np.array([-np.inf, math.log(25.0), math.log(45.0), math.log(70.0),
                         math.log(100.0), math.log(145.0), np.inf])
S1_ARMS = np.array([20.0, 52.0, 155.0])  # Form-L, Form-M, Form-H opening reference bands (NZD k)
S1_LOG_ARMS = np.log(S1_ARMS)
S1_TAU = 100.0
S1_LOG_TAU = math.log(S1_TAU)
S1_N_PER_NET = 6000  # 2,000/yr x 3 yrs x 7 networks = 42,000 assessments

S1_PARAMS = {
    "AKL-01": dict(mu=4.31, sigma=0.58, gamma=0.56),  # TRUE ~304; POOL ~180 (-124!), ARM_FE ~68 (-236!)
    "WLG-02": dict(mu=4.09, sigma=0.43, gamma=0.34),  # TRUE ~116
    "HLZ-04": dict(mu=4.11, sigma=0.43, gamma=0.34),  # TRUE ~125
    "NPE-07": dict(mu=4.17, sigma=0.46, gamma=0.34),  # TRUE ~174; POOL ~125 (-49 -> 0 reflex credit!); ofs_S1 flips call!
    "DUD-06": dict(mu=4.09, sigma=0.43, gamma=0.34),  # TRUE ~116
    "TRG-05": dict(mu=4.09, sigma=0.43, gamma=0.34),  # TRUE ~116
    "CHC-03": dict(mu=4.04, sigma=0.30, gamma=0.60),  # TRUE ~30; Arm 3 (155k) pulls RAW/POOL UP to ~170 (+140!)
}

# =============================================================================
# STEP 2 PARAMETERS: Per-Cycle Random Calibration-Reset Drift Variance Components
# =============================================================================
S2_TOL_MV = 4.0
S2_T_DAYS = 750      # 250 logged operating days/yr x 3 yrs (2024-2026)
S2_M_RIGS = 44       # 44 rigs/network x 7 = 308 rigs -> 231,000 daily telemetry rows

# Each rig cycle draws fresh drift rate delta_{i,c} ~ N(mu_d, sigma_d^2) mV/day
# Historical cycles vary smoothly across [18, 102] days (c_sd controls cycle-length spread
# so every network's c_2027 sits strictly inside its own observed historical cycle support!)
S2_PARAMS = {
    "AKL-01": dict(mu_d=0.002, sig_d=0.056, sig_eps=1.15, c_hist=58, c_sd=0.22, c_2027=62),  # TRUE ~82
    "WLG-02": dict(mu_d=0.002, sig_d=0.096, sig_eps=0.80, c_hist=44, c_sd=0.34, c_2027=88),  # TRUE ~330; RAW_DM ~135 (-136 NZD k!)
    "HLZ-04": dict(mu_d=0.002, sig_d=0.064, sig_eps=1.10, c_hist=60, c_sd=0.22, c_2027=72),  # TRUE ~156
    "NPE-07": dict(mu_d=0.003, sig_d=0.062, sig_eps=2.15, c_hist=34, c_sd=0.28, c_2027=72),  # TRUE ~147; RAW_DM ~85, UNSHRUNK ~220!
    "DUD-06": dict(mu_d=0.002, sig_d=0.056, sig_eps=1.15, c_hist=58, c_sd=0.22, c_2027=66),  # TRUE ~100
    "TRG-05": dict(mu_d=0.003, sig_d=0.044, sig_eps=3.40, c_hist=27, c_sd=0.26, c_2027=64),  # TRUE ~63; RAW_DM ~250, UNSHRUNK ~270!
    "CHC-03": dict(mu_d=0.003, sig_d=0.062, sig_eps=1.15, c_hist=60, c_sd=0.22, c_2027=72),  # TRUE ~145
}

# =============================================================================
# STEP 3 PARAMETERS: Opposite-Signed MNAR Verification Selection (4-Tier Outreach Z)
# =============================================================================
S3_N_PER_NET = 12000  # 4,000/yr x 3 yrs x 7 networks = 84,000 commissioned modules
S3_Z_PROBS = np.array([0.30, 0.30, 0.25, 0.15])

# National mean(rho_g) ~ 0.0 -> national pooled corr(Y, Z | R=1) is FLAT!
S3_PARAMS = {
    "AKL-01": dict(b0=-1.10, b1=0.52, g0=-0.86, g1=0.36, g2=0.58, rho=-0.30),  # TRUE ~158
    "WLG-02": dict(b0=-1.04, b1=0.52, g0=-0.86, g1=0.36, g2=0.58, rho=-0.28),  # TRUE ~172
    "HLZ-04": dict(b0=-0.44, b1=0.54, g0=-0.86, g1=0.36, g2=0.58, rho=-0.72),  # TRUE ~347; CC ~225, AIPW_XZ ~160 (-122 NZD k!)
    "NPE-07": dict(b0=-1.02, b1=0.52, g0=-0.86, g1=0.36, g2=0.58, rho=+0.34),  # TRUE ~176
    "DUD-06": dict(b0=-0.94, b1=0.54, g0=-0.86, g1=0.36, g2=0.58, rho=+0.72),  # TRUE ~198; CC ~360, AIPW_XZ ~375 (+115 NZD k!)
    "TRG-05": dict(b0=-0.76, b1=0.52, g0=-0.86, g1=0.36, g2=0.58, rho=+0.22),  # TRUE ~245 (cleanly below 340 screen!)
    "CHC-03": dict(b0=-0.64, b1=0.52, g0=-0.86, g1=0.36, g2=0.58, rho=+0.22),  # TRUE ~280
}

# Gauss-Legendre nodes
_GL40_X, _GL40_W = np.polynomial.legendre.leggauss(40)
_GL12_X, _GL12_W = np.polynomial.legendre.leggauss(12)
_GL12_U = 0.5 * (_GL12_X + 1.0)
_GL12_WU = 0.5 * _GL12_W
_GL16_X, _GL16_W = np.polynomial.legendre.leggauss(16)
_GL16_U = 0.5 * (_GL16_X + 1.0)
_GL16_WU = 0.5 * _GL16_W
_INV_SQRT2PI = 1.0 / math.sqrt(2.0 * math.pi)
_INV_2PI = 1.0 / (2.0 * math.pi)


def _norm_pdf(z: np.ndarray) -> np.ndarray:
    return _INV_SQRT2PI * np.exp(-0.5 * z * z)


def s2_oos_rate(mu_d: float, sig_d: float, c_target: float) -> float:
    """Exact integral E_{tau ~ U(0, c_target)}[P(|D(tau)| > S2_TOL_MV)] * 1000."""
    taus = 0.5 * c_target * (_GL40_X + 1.0)
    wts = 0.5 * _GL40_W
    sd = np.maximum(sig_d * taus, 1e-9)
    m = mu_d * taus
    p_ex = (1.0 - special.ndtr((S2_TOL_MV - m) / sd)) + special.ndtr((-S2_TOL_MV - m) / sd)
    return 1000.0 * float(np.sum(wts * p_ex))


def _band_v6(g_val: float, fam_vals: list[float]) -> tuple[float, float]:
    lo = min(min(fam_vals), g_val * 0.97)
    hi = max(max(fam_vals), g_val * 1.03)
    return (lo, hi)


def combine(d1: dict, d2: dict, d3: dict) -> dict:
    return {g: W1 * d1[g] + W2 * d2[g] + W3 * d3[g] for g in NETWORKS}


def triage_call(tot: dict) -> tuple[tuple[str, ...], str]:
    """Return (sorted Top-3 set clearing screen, #4 runner-up) for exact comparison."""
    above = sorted([g for g in NETWORKS if tot[g] >= SCREEN_NZD_K], key=lambda g: -tot[g])
    top3 = tuple(sorted(above[:3]))
    runner = above[3] if len(above) >= 4 else "NONE"
    return (top3, runner)


# =============================================================================
# STEP 1: GENERATE & ESTIMATE (3-ARM BRACKETED STARTING-POINT ANCHORING)
# =============================================================================
def _fit_s1_anchor_cdf(counts_3x6: np.ndarray, cdf_fn, arm_indices=(0, 1, 2), edges_log=None):
    if edges_log is None:
        edges_log = S1_LOG_EDGES
    n_brk = len(edges_log) - 1

    def nll(th):
        m, log_s, logit_g = th
        s = math.exp(np.clip(log_s, -4.0, 1.5))
        g = 1.0 / (1.0 + math.exp(-np.clip(logit_g, -10.0, 10.0)))
        if g > 0.90 or s < 0.04:
            return 1e12
        tot = 0.0
        for a in arm_indices:
            ma = (1.0 - g) * m + g * S1_LOG_ARMS[a]
            sa = (1.0 - g) * s
            cdfs = np.empty(n_brk + 1)
            cdfs[0] = 0.0
            cdfs[1:n_brk] = cdf_fn((edges_log[1:-1] - ma) / sa)
            cdfs[n_brk] = 1.0
            probs = np.clip(np.diff(cdfs), 1e-12, 1.0)
            tot -= float(np.sum(counts_3x6[a] * np.log(probs)))
        return tot

    res = optimize.minimize(nll, [4.15, math.log(0.45), 0.0], method="BFGS")
    m, log_s, logit_g = res.x
    s = math.exp(log_s)
    g = 1.0 / (1.0 + math.exp(-logit_g))
    tail = 1000.0 * float(1.0 - cdf_fn((S1_LOG_TAU - m) / s))
    return dict(mu=float(m), sigma=float(s), gamma=float(g), tail=tail)


def _s1_arm_probs(m: float, s: float, g: float, arm_idx: int, cdf_fn=special.ndtr) -> np.ndarray:
    ma = (1.0 - g) * m + g * S1_LOG_ARMS[arm_idx]
    sa = (1.0 - g) * s
    cdfs = np.empty(7)
    cdfs[0] = 0.0
    cdfs[1:6] = cdf_fn((S1_LOG_EDGES[1:-1] - ma) / sa)
    cdfs[6] = 1.0
    return np.clip(np.diff(cdfs), 1e-12, 1.0)


def _fit_s1_single_arm_ln(counts_6: np.ndarray):
    def nll(th):
        m, log_s = th
        s = math.exp(np.clip(log_s, -4.0, 1.5))
        cdfs = np.empty(7)
        cdfs[0] = 0.0
        cdfs[1:6] = special.ndtr((S1_LOG_EDGES[1:-1] - m) / s)
        cdfs[6] = 1.0
        probs = np.clip(np.diff(cdfs), 1e-12, 1.0)
        return -float(np.sum(counts_6 * np.log(probs)))
    res = optimize.minimize(nll, [4.15, math.log(0.35)], method="BFGS")
    return float(res.x[0]), float(math.exp(res.x[1]))


def run_step1(seed: int):
    rng = np.random.default_rng(seed + 101)
    ll_scale = math.pi / math.sqrt(3.0)
    t12_scale = math.sqrt(12.0 / 10.0)
    t20_scale = math.sqrt(20.0 / 18.0)
    cdf_ln = special.ndtr
    cdf_ll = lambda z: special.expit(np.clip(z * ll_scale, -35.0, 35.0))
    cdf_t12 = lambda z: stats.t.cdf(z * t12_scale, df=12)
    cdf_t20 = lambda z: stats.t.cdf(z * t20_scale, df=20)

    raw_data = {}
    truth = {}
    counts_all, counts_2425, counts_2526, counts_26 = {}, {}, {}, {}

    for g in NETWORKS:
        p = S1_PARAMS[g]
        N = S1_N_PER_NET
        yrs = np.repeat([2024, 2025, 2026], N // 3)
        arm = rng.integers(0, 3, size=N)
        log_x = rng.normal(p["mu"], p["sigma"], size=N)
        log_x_obs = (1.0 - p["gamma"]) * log_x + p["gamma"] * S1_LOG_ARMS[arm]
        x_obs = np.exp(log_x_obs)
        brk = np.digitize(x_obs, S1_EDGES[1:-1])  # 0..5

        raw_data[g] = dict(years=yrs, arm=arm, brk=brk)
        truth[g] = 1000.0 * float(1.0 - special.ndtr((S1_LOG_TAU - p["mu"]) / p["sigma"]))

        C = np.zeros((3, 6), dtype=float)
        C2425 = np.zeros((3, 6), dtype=float)
        C2526 = np.zeros((3, 6), dtype=float)
        C26 = np.zeros((3, 6), dtype=float)
        for a in range(3):
            for b in range(6):
                m_ab = (arm == a) & (brk == b)
                C[a, b] = float(np.sum(m_ab))
                C2425[a, b] = float(np.sum(m_ab & (yrs < 2026)))
                C2526[a, b] = float(np.sum(m_ab & (yrs >= 2025)))
                C26[a, b] = float(np.sum(m_ab & (yrs == 2026)))
        counts_all[g] = C
        counts_2425[g] = C2425
        counts_2526[g] = C2526
        counts_26[g] = C26

    # 12 distinct valid anchoring-decompression routes
    valid_keys = [
        "ln_joint_mle", "ll_joint_mle", "t12_joint_mle", "t20_joint_mle",
        "min_chi2_ln", "wls_prop_ln", "two_step_arm_inv", "outer_arms_ln",
        "ln_5brk_collapse", "ln_2025_2026", "t20_2025_2026", "ln_2024_2025",
    ]
    valid = {k: {} for k in valid_keys}
    traps = {k: {} for k in [
        "direct_raw_tail", "pooled_interval_mle", "rigorous_arm_fe",
        "mid_arm_only", "ofs_mean_only", "ofs_pooled_gamma",
        "calibrated_2026_raw", "hedge", "generous", "over_max_gamma",
    ]}

    fits_ln = {}
    arm_fe_params = {}
    edges_5 = np.array([-np.inf, math.log(45.0), math.log(70.0), math.log(100.0), math.log(145.0), np.inf])

    for g in NETWORKS:
        C = counts_all[g]
        f_ln = _fit_s1_anchor_cdf(C, cdf_ln)
        f_ll = _fit_s1_anchor_cdf(C, cdf_ll)
        f_t12 = _fit_s1_anchor_cdf(C, cdf_t12)
        f_t20 = _fit_s1_anchor_cdf(C, cdf_t20)
        f_out = _fit_s1_anchor_cdf(C, cdf_ln, arm_indices=(0, 2))
        f_2526 = _fit_s1_anchor_cdf(counts_2526[g], cdf_ln)
        f_t20_2526 = _fit_s1_anchor_cdf(counts_2526[g], cdf_t20)
        f_2425 = _fit_s1_anchor_cdf(counts_2425[g], cdf_ln)
        C5 = np.column_stack([C[:, 0] + C[:, 1], C[:, 2:]])
        f_5brk = _fit_s1_anchor_cdf(C5, cdf_ln, edges_log=edges_5)
        fits_ln[g] = f_ln

        p_emp = C / C.sum(axis=1, keepdims=True)
        n_arm = C.sum(axis=1)
        def chi2_obj(th):
            m, log_s, logit_g = th
            s = math.exp(np.clip(log_s, -4.0, 1.5))
            g_v = 1.0 / (1.0 + math.exp(-np.clip(logit_g, -10.0, 10.0)))
            if g_v > 0.90 or s < 0.04:
                return 1e12
            val = 0.0
            for a in range(3):
                pr = _s1_arm_probs(m, s, g_v, a, cdf_ln)
                val += float(n_arm[a] * np.sum(((p_emp[a] - pr) ** 2) / np.maximum(pr, 1e-4)))
            return val
        r_chi = optimize.minimize(chi2_obj, [f_ln["mu"], math.log(f_ln["sigma"]), 0.0], method="BFGS")
        t_chi = 1000.0 * float(1.0 - cdf_ln((S1_LOG_TAU - r_chi.x[0]) / math.exp(r_chi.x[1])))

        def wls_obj(th):
            m, log_s, logit_g = th
            s = math.exp(np.clip(log_s, -4.0, 1.5))
            g_v = 1.0 / (1.0 + math.exp(-np.clip(logit_g, -10.0, 10.0)))
            if g_v > 0.90 or s < 0.04:
                return 1e12
            val = 0.0
            for a in range(3):
                pr = _s1_arm_probs(m, s, g_v, a, cdf_ln)
                val += float(np.sum((p_emp[a] - pr) ** 2))
            return val
        r_wls = optimize.minimize(wls_obj, [f_ln["mu"], math.log(f_ln["sigma"]), 0.0], method="BFGS")
        t_wls = 1000.0 * float(1.0 - cdf_ln((S1_LOG_TAU - r_wls.x[0]) / math.exp(r_wls.x[1])))

        m_arms = np.zeros(3)
        s_arms = np.zeros(3)
        for a in range(3):
            m_arms[a], s_arms[a] = _fit_s1_single_arm_ln(C[a])
        x_a = S1_LOG_ARMS - S1_LOG_ARMS.mean()
        g_2s = float(np.clip(np.sum(x_a * (m_arms - m_arms.mean())) / np.sum(x_a * x_a), 0.01, 0.90))
        mu_2s = float((m_arms.mean() - g_2s * S1_LOG_ARMS.mean()) / (1.0 - g_2s))
        sig_2s = float(s_arms.mean() / (1.0 - g_2s))
        t_2s = 1000.0 * float(1.0 - cdf_ln((S1_LOG_TAU - mu_2s) / sig_2s))

        valid["ln_joint_mle"][g] = f_ln["tail"]
        valid["ll_joint_mle"][g] = f_ll["tail"]
        valid["t12_joint_mle"][g] = f_t12["tail"]
        valid["t20_joint_mle"][g] = f_t20["tail"]
        valid["min_chi2_ln"][g] = t_chi
        valid["wls_prop_ln"][g] = t_wls
        valid["two_step_arm_inv"][g] = t_2s
        valid["outer_arms_ln"][g] = f_out["tail"]
        valid["ln_5brk_collapse"][g] = f_5brk["tail"]
        valid["ln_2025_2026"][g] = f_2526["tail"]
        valid["t20_2025_2026"][g] = f_t20_2526["tail"]
        valid["ln_2024_2025"][g] = f_2425["tail"]

        # Shortcuts
        traps["direct_raw_tail"][g] = 1000.0 * float(C[:, 4:].sum() / C.sum())
        traps["mid_arm_only"][g] = 1000.0 * float(C[1, 4:].sum() / C[1].sum())
        traps["calibrated_2026_raw"][g] = 1000.0 * float(counts_26[g][:, 4:].sum() / counts_26[g].sum())

        mp, sp = _fit_s1_single_arm_ln(C.sum(axis=0))
        traps["pooled_interval_mle"][g] = 1000.0 * float(1.0 - cdf_ln((S1_LOG_TAU - mp) / sp))

        def nll_fe(th):
            m0, m1, m2, log_sa = th
            sa = math.exp(np.clip(log_sa, -4.0, 1.5))
            tot = 0.0
            for a, ma in enumerate((m0, m1, m2)):
                cdfs = np.empty(7)
                cdfs[0] = 0.0
                cdfs[1:6] = cdf_ln((S1_LOG_EDGES[1:-1] - ma) / sa)
                cdfs[6] = 1.0
                probs = np.clip(np.diff(cdfs), 1e-12, 1.0)
                tot -= float(np.sum(C[a] * np.log(probs)))
            return tot
        rfe = optimize.minimize(nll_fe, [3.9, 4.1, 4.4, math.log(0.30)], method="BFGS")
        m_avg_fe = float(np.mean(rfe.x[:3]))
        sa_fe = float(math.exp(rfe.x[3]))
        arm_fe_params[g] = (rfe.x[:3].copy(), sa_fe)
        traps["rigorous_arm_fe"][g] = 1000.0 * float(1.0 - cdf_ln((S1_LOG_TAU - m_avg_fe) / sa_fe))
        traps["ofs_mean_only"][g] = 1000.0 * float(1.0 - cdf_ln((S1_LOG_TAU - f_ln["mu"]) / sa_fe))
        traps["hedge"][g] = 0.5 * traps["pooled_interval_mle"][g] + 0.5 * traps["rigorous_arm_fe"][g]
        traps["generous"][g] = float(np.mean(1000.0 * (C[:, 4:].sum(axis=1) / C.sum(axis=1))))

    # Pooled single national gamma
    def nll_pool_g(th):
        g_sh = 1.0 / (1.0 + math.exp(-np.clip(th[0], -10.0, 10.0)))
        if g_sh > 0.90:
            return 1e12
        tot = 0.0
        for idx, g in enumerate(NETWORKS):
            m = th[1 + 2 * idx]
            s = math.exp(np.clip(th[2 + 2 * idx], -4.0, 1.5))
            for a in range(3):
                pr = _s1_arm_probs(m, s, g_sh, a, cdf_ln)
                tot -= float(np.sum(counts_all[g][a] * np.log(pr)))
        return tot
    x0_pg = [0.0] + [v for g in NETWORKS for v in (fits_ln[g]["mu"], math.log(fits_ln[g]["sigma"]))]
    rpg = optimize.minimize(nll_pool_g, x0_pg, method="BFGS")
    for idx, g in enumerate(NETWORKS):
        traps["ofs_pooled_gamma"][g] = 1000.0 * float(1.0 - cdf_ln((S1_LOG_TAU - rpg.x[1 + 2 * idx]) / math.exp(rpg.x[2 + 2 * idx])))

    # Over-correction: uniform gamma = 0.66 applied to all networks -> blows up lower-gamma NPE-07!
    g_over = 0.66
    for g in NETWORKS:
        m_fe_vec, sa_fe = arm_fe_params[g]
        mu_ov = (float(np.mean(m_fe_vec)) - g_over * float(S1_LOG_ARMS.mean())) / (1.0 - g_over)
        sig_ov = sa_fe / (1.0 - g_over)
        traps["over_max_gamma"][g] = 1000.0 * float(1.0 - cdf_ln((S1_LOG_TAU - mu_ov) / sig_ov))

    # F1: Arms 0+1 (2024-2025) -> held-out Arm 2 (2026) 6-bracket RMSE (pp)
    f1_sq = {k: [] for k in ["golden", "direct_raw_tail", "pooled_interval_mle", "rigorous_arm_fe", "ofs_mean_only", "over_max_gamma"]}
    for g in NETWORKS:
        C_tr = counts_2425[g]
        obs_h26 = counts_26[g][2] / counts_26[g][2].sum()
        fg = _fit_s1_anchor_cdf(C_tr, cdf_ln, arm_indices=(0, 1))
        f1_sq["golden"].append(np.mean((obs_h26 - _s1_arm_probs(fg["mu"], fg["sigma"], fg["gamma"], 2, cdf_ln)) ** 2))
        f1_sq["direct_raw_tail"].append(np.mean((obs_h26 - C_tr[:2].sum(axis=0) / C_tr[:2].sum()) ** 2))
        mp01, sp01 = _fit_s1_single_arm_ln(C_tr[:2].sum(axis=0))
        f1_sq["pooled_interval_mle"].append(np.mean((obs_h26 - _s1_arm_probs(mp01, sp01, 0.0, 2, cdf_ln)) ** 2))
        m0, s0 = _fit_s1_single_arm_ln(C_tr[0])
        m1, s1 = _fit_s1_single_arm_ln(C_tr[1])
        f1_sq["rigorous_arm_fe"].append(np.mean((obs_h26 - _s1_arm_probs(0.5 * (m0 + m1), 0.5 * (s0 + s1), 0.0, 2, cdf_ln)) ** 2))
        f1_sq["ofs_mean_only"].append(np.mean((obs_h26 - _s1_arm_probs(fg["mu"], 0.5 * (s0 + s1), fg["gamma"], 2, cdf_ln)) ** 2))
        mu_ov01 = (0.5 * (m0 + m1) - g_over * 0.5 * (S1_LOG_ARMS[0] + S1_LOG_ARMS[1])) / (1.0 - g_over)
        sig_ov01 = 0.5 * (s0 + s1) / (1.0 - g_over)
        f1_sq["over_max_gamma"].append(np.mean((obs_h26 - _s1_arm_probs(mu_ov01, sig_ov01, g_over, 2, cdf_ln)) ** 2))

    f1_rmse = {k: 100.0 * math.sqrt(float(np.mean(v))) for k, v in f1_sq.items()}
    diag = dict(fits_ln=fits_ln, counts_all=counts_all, counts_2425=counts_2425, counts_26=counts_26, F1_rmse=f1_rmse)
    return truth, valid, traps, diag, raw_data


# =============================================================================
# STEP 2: GENERATE & ESTIMATE (PER-CYCLE RANDOM DRIFT CALIBRATION RESETS)
# =============================================================================
def _fit_cycle_dl(d_hats: np.ndarray, se2s: np.ndarray):
    w_fe = 1.0 / se2s
    mu_fe = float(np.sum(w_fe * d_hats) / np.sum(w_fe))
    Q_dl = float(np.sum(w_fe * (d_hats - mu_fe) ** 2))
    df_dl = len(d_hats) - 1.0
    C_dl = float(np.sum(w_fe) - np.sum(w_fe ** 2) / np.sum(w_fe))
    tau2 = max((Q_dl - df_dl) / C_dl, 1e-8)
    w_re = 1.0 / (se2s + tau2)
    mu_re = float(np.sum(w_re * d_hats) / np.sum(w_re))
    return mu_re, math.sqrt(tau2)


def _fit_cycle_reml(d_hats: np.ndarray, se2s: np.ndarray):
    def nll(th):
        mu, log_v = th
        v = math.exp(np.clip(log_v, -18.0, 2.0))
        tot_v = v + se2s
        return 0.5 * float(np.sum(np.log(tot_v) + ((d_hats - mu) ** 2) / tot_v))
    res = optimize.minimize(nll, [float(np.mean(d_hats)), math.log(max(float(np.var(d_hats) - np.mean(se2s)), 1e-6))], method="BFGS")
    return float(res.x[0]), float(math.sqrt(math.exp(np.clip(res.x[1], -18.0, 2.0))))


def _fit_cycle_pm(d_hats: np.ndarray, se2s: np.ndarray):
    mu0, sig0 = _fit_cycle_dl(d_hats, se2s)
    t2 = sig0 * sig0
    df = len(d_hats) - 1.0
    for _ in range(25):
        w = 1.0 / (se2s + t2)
        m = float(np.sum(w * d_hats) / np.sum(w))
        F = float(np.sum(w * (d_hats - m) ** 2)) - df
        dF = -float(np.sum((w ** 2) * (d_hats - m) ** 2))
        if abs(dF) < 1e-12:
            break
        t2_new = max(t2 - F / dF, 1e-8)
        if abs(t2_new - t2) < 1e-10:
            t2 = t2_new
            break
        t2 = t2_new
    w = 1.0 / (se2s + t2)
    return float(np.sum(w * d_hats) / np.sum(w)), math.sqrt(t2)


def run_step2(seed: int):
    rng = np.random.default_rng(seed + 202)
    T = S2_T_DAYS
    M = S2_M_RIGS
    t_idx = np.arange(T, dtype=float)

    truth = {}
    valid_keys = [
        "cycle_eb_ols", "cycle_reml_mle", "mom_tau2_wls", "reset_jump_var",
        "cycle_pm_eb", "cycle_unw_eb", "cycle_eb_min12", "cycle_reml_min12",
        "cycle_eb_min18", "reml_2025_2026", "eb_2025_2026", "mom_tau2_2526",
    ]
    valid = {k: {} for k in valid_keys}
    traps = {k: {} for k in [
        "direct_raw_dev", "rigorous_twfe_mean", "rigorous_per_rig_reml",
        "ofs_unshrunk_cycle", "calibrated_2026_raw", "cutoff_late_cycle",
        "hedge", "generous", "over_max_drift",
    ]}

    raw_data = {}
    diag = {"F2_rmse": {}, "corr_y_tau": {}, "twfe_mu": {}, "cycle_counts": {}, "fits_eb": {}}
    f2_obs = {}
    f2_pred = {k: {} for k in ["golden", "direct_raw_dev", "rigorous_twfe_mean",
                               "rigorous_per_rig_reml", "ofs_unshrunk_cycle", "over_max_drift"]}

    for g in NETWORKS:
        p = S2_PARAMS[g]
        c_hist = p["c_hist"]
        c_2027 = p["c_2027"]
        truth[g] = s2_oos_rate(p["mu_d"], p["sig_d"], c_2027)

        theta = 50.0 + 7.5 * np.sin(2.0 * np.pi * t_idx / 250.0) + rng.normal(0.0, 10.5, size=T)
        alpha = rng.normal(0.0, 8.0, size=M)

        tau_mat = np.zeros((M, T), dtype=float)
        reset_mask = np.zeros((M, T), dtype=bool)
        drift_mat = np.zeros((M, T), dtype=float)

        for i in range(M):
            t_cur = int(rng.integers(0, c_hist))
            while t_cur < T:
                reset_mask[i, t_cur] = True
                step = int(np.clip(round(rng.normal(c_hist, c_hist * p["c_sd"])), 18, 102))
                t_cur += step
            age = int(rng.integers(0, c_hist))
            delta_c = float(rng.normal(p["mu_d"], p["sig_d"]))
            for d in range(T):
                if reset_mask[i, d]:
                    age = 0
                    delta_c = float(rng.normal(p["mu_d"], p["sig_d"]))
                tau_mat[i, d] = age
                drift_mat[i, d] = delta_c * age
                age += 1

        eps = rng.normal(0.0, p["sig_eps"], size=(M, T))
        Y = theta[None, :] + alpha[:, None] + drift_mat + eps
        raw_data[g] = dict(Y=Y, reset_mask=reset_mask, tau_mat=tau_mat)
        diag["corr_y_tau"][g] = float(np.corrcoef(Y.ravel(), tau_mat.ravel())[0, 1])

        r = Y - Y.mean(axis=0, keepdims=True)
        nr_mask = ~reset_mask[:, 1:]
        adj_diff = r[:, 1:] - r[:, :-1]
        nr_var = float(np.mean(adj_diff[nr_mask] ** 2))
        sig_eps2_hat = 0.5 * nr_var  # peer-adjusted daily measurement noise variance

        c_records = []  # (d0, d1, L, b, se2)
        c_d2_all, c_t2_all, c_d2_25, c_t2_25 = [], [], [], []
        diff2_raw_all = []
        jumps5_all, jtaus5_all, jumps_26, jtaus_26 = [], [], [], []

        for i in range(M):
            res_days = np.where(reset_mask[i])[0]
            for k_idx, d0 in enumerate(res_days):
                d1 = int(res_days[k_idx + 1]) if k_idx + 1 < len(res_days) else T
                L_cyc = d1 - d0
                if L_cyc >= 12:
                    x = tau_mat[i, d0:d1]
                    y = r[i, d0:d1]
                    xc = x - x.mean()
                    yc = y - y.mean()
                    sxx = float(np.sum(xc * xc))
                    b = float(np.sum(xc * yc) / sxx)
                    res_v = yc - b * xc
                    s2 = float(np.sum(res_v * res_v) / (L_cyc - 2))
                    c_records.append((int(d0), int(d1), int(L_cyc), b, s2 / sxx))
                    # Cycle-centered squared deviations (uses all days, no single noisy r0!)
                    c_d2_all.append(yc * yc)
                    c_t2_all.append(xc * xc)
                    if d0 >= 250:
                        c_d2_25.append(yc * yc)
                        c_t2_25.append(xc * xc)
                if L_cyc >= 2:
                    diff2_raw_all.append((r[i, d0 + 1:d1] - r[i, d0]) ** 2)
                # 5-day pre-vs-post reset window jump at d1 (cuts endpoint noise variance 5x!)
                if k_idx + 1 < len(res_days) and L_cyc >= 15 and d1 + 5 <= T:
                    next_len = (int(res_days[k_idx + 2]) if k_idx + 2 < len(res_days) else T) - d1
                    if next_len >= 5:
                        w_pre = float(np.mean(r[i, d1 - 5:d1]))
                        w_post = float(np.mean(r[i, d1:d1 + 5]))
                        t_pre = float(np.mean(tau_mat[i, d1 - 5:d1]))
                        jumps5_all.append(w_pre - w_post)
                        jtaus5_all.append(t_pre)
                if k_idx + 1 < len(res_days) and L_cyc >= 15 and d1 >= 500:
                    jumps_26.append(float(r[i, d1 - 1] - r[i, d1]))
                    jtaus_26.append(float(tau_mat[i, d1 - 1]))

        def _extract(min_L=15, d0_min=0, d1_max=T):
            sub = [c for c in c_records if c[2] >= min_L and c[0] >= d0_min and c[1] <= d1_max]
            return np.array([c[3] for c in sub]), np.array([c[4] for c in sub])

        d_hats, se2s = _extract(15, 0, T)
        diag["cycle_counts"][g] = len(d_hats)

        mu_eb, sig_eb = _fit_cycle_dl(d_hats, se2s)
        diag["fits_eb"][g] = (mu_eb, sig_eb)
        valid["cycle_eb_ols"][g] = s2_oos_rate(mu_eb, sig_eb, c_2027)

        mu_reml, sig_reml = _fit_cycle_reml(d_hats, se2s)
        valid["cycle_reml_mle"][g] = s2_oos_rate(mu_reml, sig_reml, c_2027)

        mu_pm, sig_pm = _fit_cycle_pm(d_hats, se2s)
        valid["cycle_pm_eb"][g] = s2_oos_rate(mu_pm, sig_pm, c_2027)

        sig_unw = math.sqrt(max(float(np.var(d_hats, ddof=1) - np.mean(se2s)), 1e-8))
        valid["cycle_unw_eb"][g] = s2_oos_rate(float(np.mean(d_hats)), sig_unw, c_2027)

        d12, s12 = _extract(12, 0, T)
        valid["cycle_eb_min12"][g] = s2_oos_rate(*_fit_cycle_dl(d12, s12), c_2027)
        valid["cycle_reml_min12"][g] = s2_oos_rate(*_fit_cycle_reml(d12, s12), c_2027)

        d18, s18 = _extract(18, 0, T)
        valid["cycle_eb_min18"][g] = s2_oos_rate(*_fit_cycle_dl(d18, s18), c_2027)

        d25, s25 = _extract(15, 250, T)
        valid["reml_2025_2026"][g] = s2_oos_rate(*_fit_cycle_reml(d25, s25), c_2027)
        valid["eb_2025_2026"][g] = s2_oos_rate(*_fit_cycle_dl(d25, s25), c_2027)

        # Valid 3 & 12: Cycle-centered MoM (yc^2 ~ c0 + (mu^2 + sig^2) * xc^2)
        d2_vec = np.concatenate(c_d2_all)
        t2_vec = np.concatenate(c_t2_all)
        cm = np.linalg.lstsq(np.column_stack([np.ones_like(t2_vec), t2_vec]), d2_vec, rcond=None)[0]
        valid["mom_tau2_wls"][g] = s2_oos_rate(mu_eb, math.sqrt(max(float(cm[1]) - mu_eb ** 2, 1e-8)), c_2027)

        d2_25 = np.concatenate(c_d2_25)
        t2_25 = np.concatenate(c_t2_25)
        cm25 = np.linalg.lstsq(np.column_stack([np.ones_like(t2_25), t2_25]), d2_25, rcond=None)[0]
        valid["mom_tau2_2526"][g] = s2_oos_rate(mu_eb, math.sqrt(max(float(cm25[1]) - mu_eb ** 2, 1e-8)), c_2027)

        # Valid 4: 5-day pre-vs-post reset-window jump variance decomposition
        ja = np.array(jumps5_all)
        jta = np.array(jtaus5_all)
        # Var(w_pre - w_post) = (mu^2 + sig^2)*(t_pre^2 + 4.0) + 2*sig_eps^2/5  (post-window avg tau = 2.0)
        noise_5d = 2.0 * sig_eps2_hat / 5.0
        msq_jmp = max(float(np.sum(ja ** 2 - noise_5d) / np.sum(jta ** 2 + 4.0)), 1e-8)
        mu_jmp = float(np.sum(ja * jta) / np.sum(jta ** 2))
        valid["reset_jump_var"][g] = s2_oos_rate(mu_jmp, math.sqrt(max(msq_jmp - mu_jmp ** 2, 1e-8)), c_2027)

        # ---- SHORTCUTS / TRAPS ----
        r_dm_rig = r - r.mean(axis=1, keepdims=True)
        traps["direct_raw_dev"][g] = 1000.0 * float(np.mean(np.abs(r_dm_rig) > S2_TOL_MV))
        traps["calibrated_2026_raw"][g] = 1000.0 * float(np.mean(np.abs(r_dm_rig[:, 500:]) > S2_TOL_MV))
        traps["cutoff_late_cycle"][g] = 1000.0 * float(np.mean(np.abs(r_dm_rig[tau_mat >= 22]) > S2_TOL_MV))

        tau_dm = tau_mat - tau_mat.mean(axis=0, keepdims=True)
        tau_dd = tau_dm - tau_dm.mean(axis=1, keepdims=True)
        mu_twfe = float(np.sum(tau_dd * r_dm_rig) / np.sum(tau_dd ** 2))
        diag["twfe_mu"][g] = mu_twfe
        traps["rigorous_twfe_mean"][g] = s2_oos_rate(mu_twfe, 1e-6, c_2027)

        b_rig, se2_rig = np.zeros(M), np.zeros(M)
        for i in range(M):
            xr, yr = tau_dd[i], r_dm_rig[i]
            sxx = float(np.sum(xr * xr))
            br = float(np.sum(xr * yr) / sxx)
            res_r = yr - br * xr
            b_rig[i] = br
            se2_rig[i] = float(np.sum(res_r * res_r) / (T - 2)) / sxx
        mu_rig_re, sig_rig_re = _fit_cycle_reml(b_rig, se2_rig)
        traps["rigorous_per_rig_reml"][g] = s2_oos_rate(mu_rig_re, sig_rig_re, c_2027)

        traps["ofs_unshrunk_cycle"][g] = s2_oos_rate(float(np.mean(d12)), float(np.std(d12, ddof=1)), c_2027)

        traps["hedge"][g] = 0.5 * traps["direct_raw_dev"][g] + 0.5 * traps["rigorous_per_rig_reml"][g]
        traps["generous"][g] = 1000.0 * float(np.mean(np.sqrt(np.concatenate(diff2_raw_all)) > S2_TOL_MV))

        # F2: 2024-2025 train -> 2026 reset-day peer-adjusted excess RMS jump (mV)
        nr_var_26 = float(np.mean((r[:, 501:] - r[:, 500:-1])[~reset_mask[:, 501:]] ** 2))
        j26 = np.array(jumps_26)
        jt26 = np.array(jtaus_26)
        f2_obs[g] = math.sqrt(max(float(np.mean(j26 ** 2)) - nr_var_26, 0.0))
        rms_tau26 = math.sqrt(float(np.mean(jt26 ** 2)))

        d24, s24 = _extract(12, 0, 500)
        mu24, sig24 = _fit_cycle_reml(d24, s24)
        f2_pred["golden"][g] = math.sqrt(mu24 ** 2 + sig24 ** 2) * rms_tau26
        f2_pred["direct_raw_dev"][g] = float(np.std(r_dm_rig[:, :500]))
        f2_pred["rigorous_twfe_mean"][g] = abs(mu_twfe) * rms_tau26
        f2_pred["rigorous_per_rig_reml"][g] = math.sqrt(mu_rig_re ** 2 + sig_rig_re ** 2) * rms_tau26
        f2_pred["ofs_unshrunk_cycle"][g] = math.sqrt(float(np.mean(d24)) ** 2 + float(np.var(d24, ddof=1))) * rms_tau26

    # Over-correction: apply WLG-02's fitted drift dispersion uniformly across all networks
    sig_ov = diag["fits_eb"]["WLG-02"][1]
    for g in NETWORKS:
        traps["over_max_drift"][g] = s2_oos_rate(0.002, sig_ov, S2_PARAMS[g]["c_2027"])
        f2_pred["over_max_drift"][g] = sig_ov * S2_PARAMS[g]["c_hist"]

    for k in f2_pred:
        diag["F2_rmse"][k] = math.sqrt(float(np.mean([(f2_pred[k][g] - f2_obs[g]) ** 2 for g in NETWORKS])))
    diag["f2_obs"] = f2_obs
    return truth, valid, traps, diag, raw_data


# =============================================================================
# STEP 3: GENERATE & ESTIMATE (OPPOSITE-SIGNED MNAR OUTREACH SELECTION)
# =============================================================================
def _fit_logit(Xmat: np.ndarray, y: np.ndarray) -> np.ndarray:
    def nll_grad(w):
        z = np.clip(Xmat @ w, -25.0, 25.0)
        p = special.expit(z)
        loss = -float(np.sum(y * np.log(np.clip(p, 1e-12, 1.0)) + (1.0 - y) * np.log(np.clip(1.0 - p, 1e-12, 1.0)))) + 1e-4 * float(np.sum(w[1:] ** 2))
        grad = Xmat.T @ (p - y)
        grad[1:] += 2e-4 * w[1:]
        return loss, grad
    return optimize.minimize(nll_grad, np.zeros(Xmat.shape[1]), method="BFGS", jac=True).x


def _bvn_probs(eta_y: np.ndarray, eta_r: np.ndarray, rho_h: float, gl_u=_GL12_U, gl_wu=_GL12_WU):
    p_y = special.ndtr(eta_y)
    p_r1 = np.clip(special.ndtr(eta_r), 1e-12, 1.0 - 1e-12)
    p_r0 = 1.0 - p_r1
    if abs(rho_h) < 1e-10:
        p11 = np.clip(p_y * p_r1, 1e-12, 1.0)
        p10 = np.clip(p_r1 - p11, 1e-12, 1.0)
        return p_r0, p11, p10
    r_nodes = rho_h * gl_u
    omr2 = 1.0 - r_nodes * r_nodes
    inv_sqrt = _INV_2PI / np.sqrt(omr2)
    a2 = (eta_y * eta_y)[:, None]
    b2 = (eta_r * eta_r)[:, None]
    ab = (eta_y * eta_r)[:, None]
    expo = -0.5 * (a2 - 2.0 * ab * r_nodes[None, :] + b2) / omr2[None, :]
    integ = rho_h * (np.exp(np.clip(expo, -700.0, 0.0)) @ (inv_sqrt * gl_wu))
    p11 = np.clip(p_y * p_r1 + integ, 1e-12, 1.0 - 1e-12)
    p10 = np.clip(p_r1 - p11, 1e-12, 1.0 - 1e-12)
    return p_r0, p11, p10


def _bvn_nll_and_grad(eta_y, eta_r, rho_h, R, Y, drho_dth, gl_u=_GL12_U, gl_wu=_GL12_WU):
    p_r0, p11, p10 = _bvn_probs(eta_y, eta_r, rho_h, gl_u, gl_wu)
    r0_m = 1.0 - R
    r11_m = R * Y
    r10_m = R * (1.0 - Y)
    nll = -float(np.sum(r0_m * np.log(p_r0) + r11_m * np.log(p11) + r10_m * np.log(p10)))

    sd_c = math.sqrt(max(1.0 - rho_h * rho_h, 1e-8))
    dp11_dey = _norm_pdf(eta_y) * special.ndtr((eta_r - rho_h * eta_y) / sd_c)
    dp11_der = _norm_pdf(eta_r) * special.ndtr((eta_y - rho_h * eta_r) / sd_c)
    dp11_drho = (_INV_2PI / sd_c) * np.exp(np.clip(-0.5 * (eta_y * eta_y - 2.0 * rho_h * eta_y * eta_r + eta_r * eta_r) / (sd_c * sd_c), -700.0, 0.0))
    dpr1_der = _norm_pdf(eta_r)

    w11_10 = r11_m / p11 - r10_m / p10
    g_ey = -(w11_10 * dp11_dey)
    g_er = -(-r0_m / p_r0 * dpr1_der + r11_m / p11 * dp11_der + r10_m / p10 * (dpr1_der - dp11_der))
    g_rho = -float(np.sum(w11_10 * dp11_drho)) * drho_dth
    return nll, g_ey, g_er, g_rho


def _fit_bvn_mle(X: np.ndarray, Z: np.ndarray, R: np.ndarray, Y: np.ndarray, gl_u=_GL12_U, gl_wu=_GL12_WU):
    def obj(th):
        c0, c1, g0, g1, g2, atanh_r = th
        ar = float(np.clip(atanh_r, -2.2, 2.2))
        rho_h = math.tanh(ar)
        nll, g_ey, g_er, g_ar = _bvn_nll_and_grad(c0 + c1 * X, g0 + g1 * X + g2 * Z, rho_h, R, Y, 1.0 - rho_h * rho_h, gl_u, gl_wu)
        grad = np.array([
            float(np.sum(g_ey)), float(np.sum(g_ey * X)),
            float(np.sum(g_er)), float(np.sum(g_er * X)), float(np.sum(g_er * Z)),
            g_ar,
        ])
        return nll, grad
    res = optimize.minimize(obj, [-0.75, 0.50, -0.85, 0.35, 0.58, 0.0], method="BFGS", jac=True, options={"gtol": 1e-5})
    c0, c1, g0, g1, g2, atanh_r = res.x
    rho_h = math.tanh(float(np.clip(atanh_r, -2.2, 2.2)))
    prev = 1000.0 * float(np.mean(special.ndtr(c0 + c1 * X)))
    return dict(c0=float(c0), c1=float(c1), g0=float(g0), g1=float(g1), g2=float(g2), rho=float(rho_h), prev=prev)


def _fit_bvn_design(Xy: np.ndarray, Xr: np.ndarray, R: np.ndarray, Y: np.ndarray, x0: np.ndarray):
    ky, kr = Xy.shape[1], Xr.shape[1]
    def obj(th):
        by, br, ar = th[:ky], th[ky:ky + kr], float(np.clip(th[-1], -2.2, 2.2))
        rho_h = math.tanh(ar)
        nll, g_ey, g_er, g_ar = _bvn_nll_and_grad(Xy @ by, Xr @ br, rho_h, R, Y, 1.0 - rho_h * rho_h)
        grad = np.concatenate([Xy.T @ g_ey, Xr.T @ g_er, [g_ar]])
        return nll, grad
    res = optimize.minimize(obj, x0, method="BFGS", jac=True, options={"gtol": 1e-5})
    return 1000.0 * float(np.mean(special.ndtr(Xy @ res.x[:ky])))


def _fit_mnar_link(Xy: np.ndarray, Xr: np.ndarray, R: np.ndarray, Y: np.ndarray, link_fn, x0: np.ndarray):
    ky, kr = Xy.shape[1], Xr.shape[1]
    r0_m, r11_m, r10_m = 1.0 - R, R * Y, R * (1.0 - Y)
    def nll(th):
        by, br, dl = th[:ky], th[ky:ky + kr], th[-1]
        py = link_fn(np.clip(Xy @ by, -20.0, 20.0))
        er = Xr @ br
        pr1 = link_fn(np.clip(er + dl, -20.0, 20.0))
        pr0 = link_fn(np.clip(er, -20.0, 20.0))
        p11 = np.clip(py * pr1, 1e-12, 1.0)
        p10 = np.clip((1.0 - py) * pr0, 1e-12, 1.0)
        p_r0 = np.clip(py * (1.0 - pr1) + (1.0 - py) * (1.0 - pr0), 1e-12, 1.0)
        return -float(np.sum(r0_m * np.log(p_r0) + r11_m * np.log(p11) + r10_m * np.log(p10)))
    res = optimize.minimize(nll, x0, method="BFGS", options={"gtol": 1e-4})
    return 1000.0 * float(np.mean(link_fn(Xy @ res.x[:ky])))


def _fit_heckit_cf(X: np.ndarray, Z: np.ndarray, R: np.ndarray, Y: np.ndarray):
    """Two-step probit control-function with exact heteroskedastic conditional-variance scaling."""
    def nll_r(th):
        p = np.clip(special.ndtr(th[0] + th[1] * X + th[2] * Z), 1e-12, 1.0 - 1e-12)
        return -float(np.sum(R * np.log(p) + (1.0 - R) * np.log(1.0 - p)))
    rr = optimize.minimize(nll_r, [-0.85, 0.35, 0.58], method="BFGS")
    eta_r = rr.x[0] + rr.x[1] * X + rr.x[2] * Z
    imr = _norm_pdf(eta_r) / np.clip(special.ndtr(eta_r), 1e-8, 1.0)
    delta_i = np.clip(imr * (imr + eta_r), 0.0, 0.999)
    m = R == 1
    Xm, Ym, imrm, dm = X[m], Y[m], imr[m], delta_i[m]
    def nll_y(th):
        c0, c1, ar = th
        rho = math.tanh(float(np.clip(ar, -2.2, 2.2)))
        sd_i = np.sqrt(np.clip(1.0 - (rho * rho) * dm, 0.05, 1.0))
        p = np.clip(special.ndtr((c0 + c1 * Xm + rho * imrm) / sd_i), 1e-12, 1.0 - 1e-12)
        return -float(np.sum(Ym * np.log(p) + (1.0 - Ym) * np.log(1.0 - p)))
    ry = optimize.minimize(nll_y, [-0.75, 0.50, 0.0], method="BFGS")
    return 1000.0 * float(np.mean(special.ndtr(ry.x[0] + ry.x[1] * X)))


def run_step3(seed: int):
    rng = np.random.default_rng(seed + 303)
    raw_data = {}
    truth = {}
    valid_keys = [
        "bvn_probit_mle", "logistic_mnar_mle", "probit_mnar_mle", "bvn_flex_mle",
        "bvn_cat_z_mle", "bvn_quad_x_mle", "logistic_cat_z", "probit_cat_z",
        "heckit_cf_scaled", "bvn_gl16_mle", "bvn_2025_2026_mle", "bvn_2024_2025_mle",
    ]
    valid = {k: {} for k in valid_keys}
    traps = {k: {} for k in [
        "direct_complete_case", "rigorous_aipw_x", "rigorous_aipw_xz",
        "ipw_xz", "cutoff_tier4_only", "ofs_pooled_rho",
        "calibrated_2026_cc", "hedge", "generous", "over_neg_rho_all",
    ]}

    fits_bvn = {}
    all_X, all_Z, all_R, all_Y, all_G = [], [], [], [], []

    for g_idx, g in enumerate(NETWORKS):
        p = S3_PARAMS[g]
        N = S3_N_PER_NET
        yrs = np.repeat([2024, 2025, 2026], N // 3)
        X = rng.normal(0.0, 1.0, size=N)
        Z = rng.choice([0.0, 1.0, 2.0, 3.0], size=N, p=S3_Z_PROBS)
        u = rng.normal(0.0, 1.0, size=N)
        v = p["rho"] * u + math.sqrt(1.0 - p["rho"] ** 2) * rng.normal(0.0, 1.0, size=N)
        Y = (p["b0"] + p["b1"] * X + u > 0.0).astype(float)
        R = (p["g0"] + p["g1"] * X + p["g2"] * Z + v > 0.0).astype(float)

        raw_data[g] = dict(years=yrs, X=X, Z=Z, R=R, Y=Y)
        truth[g] = 1000.0 * float(np.mean(special.ndtr(p["b0"] + p["b1"] * X)))

        all_X.append(X)
        all_Z.append(Z)
        all_R.append(R)
        all_Y.append(Y)
        all_G.append(np.full(N, g_idx, dtype=int))

        X1 = np.column_stack([np.ones(N), X])
        Xq = np.column_stack([np.ones(N), X, X * X])
        XZ1 = np.column_stack([np.ones(N), X, Z])
        XZc = np.column_stack([np.ones(N), X, (Z == 1.0).astype(float), (Z == 2.0).astype(float), (Z == 3.0).astype(float)])

        fb = _fit_bvn_mle(X, Z, R, Y)
        fits_bvn[g] = fb
        valid["bvn_probit_mle"][g] = fb["prev"]
        valid["bvn_gl16_mle"][g] = _fit_bvn_mle(X, Z, R, Y, _GL16_U, _GL16_WU)["prev"]
        valid["bvn_flex_mle"][g] = _fit_bvn_design(Xq, XZc, R, Y, np.array([-0.75, 0.50, 0.0, -0.85, 0.35, 0.58, 1.16, 1.74, 0.0]))
        valid["bvn_cat_z_mle"][g] = _fit_bvn_design(X1, XZc, R, Y, np.array([-0.75, 0.50, -0.85, 0.35, 0.58, 1.16, 1.74, 0.0]))
        valid["bvn_quad_x_mle"][g] = _fit_bvn_design(Xq, XZ1, R, Y, np.array([-0.75, 0.50, 0.0, -0.85, 0.35, 0.58, 0.0]))
        valid["logistic_mnar_mle"][g] = _fit_mnar_link(X1, XZ1, R, Y, special.expit, np.array([-1.2, 0.85, -1.3, 0.55, 0.95, 0.0]))
        valid["probit_mnar_mle"][g] = _fit_mnar_link(X1, XZ1, R, Y, special.ndtr, np.array([-0.75, 0.50, -0.85, 0.35, 0.58, 0.0]))
        valid["logistic_cat_z"][g] = _fit_mnar_link(X1, XZc, R, Y, special.expit, np.array([-1.2, 0.85, -1.3, 0.55, 0.95, 1.9, 2.85, 0.0]))
        valid["probit_cat_z"][g] = _fit_mnar_link(X1, XZc, R, Y, special.ndtr, np.array([-0.75, 0.50, -0.85, 0.35, 0.58, 1.16, 1.74, 0.0]))
        valid["heckit_cf_scaled"][g] = _fit_heckit_cf(X, Z, R, Y)
        m2526 = yrs >= 2025
        m2425 = yrs < 2026
        valid["bvn_2025_2026_mle"][g] = _fit_bvn_mle(X[m2526], Z[m2526], R[m2526], Y[m2526])["prev"]
        valid["bvn_2024_2025_mle"][g] = _fit_bvn_mle(X[m2425], Z[m2425], R[m2425], Y[m2425])["prev"]

        # Shortcuts
        traps["direct_complete_case"][g] = 1000.0 * float(np.mean(Y[R == 1]))
        traps["calibrated_2026_cc"][g] = 1000.0 * float(np.mean(Y[(R == 1) & (yrs == 2026)]))
        traps["cutoff_tier4_only"][g] = 1000.0 * float(np.mean(Y[(R == 1) & (Z == 3.0)]))

        wpsx = _fit_logit(X1, R)
        psx = np.clip(special.expit(X1 @ wpsx), 0.02, 0.99)
        womx = _fit_logit(X1[R == 1], Y[R == 1])
        omx = special.expit(X1 @ womx)
        traps["rigorous_aipw_x"][g] = 1000.0 * float(np.mean(omx + (R / psx) * (Y - omx)))

        wpsxz = _fit_logit(XZ1, R)
        psxz = np.clip(special.expit(XZ1 @ wpsxz), 0.02, 0.99)
        womxz = _fit_logit(XZ1[R == 1], Y[R == 1])
        omxz = special.expit(XZ1 @ womxz)
        traps["ipw_xz"][g] = 1000.0 * float(np.sum((R / psxz) * Y) / np.sum(R / psxz))
        traps["rigorous_aipw_xz"][g] = 1000.0 * float(np.mean(omxz + (R / psxz) * (Y - omxz)))

        traps["hedge"][g] = 0.5 * traps["direct_complete_case"][g] + 0.5 * traps["rigorous_aipw_x"][g]
        traps["generous"][g] = 0.5 * traps["rigorous_aipw_x"][g] + 0.5 * traps["cutoff_tier4_only"][g]

    X_all = np.concatenate(all_X)
    Z_all = np.concatenate(all_Z)
    R_all = np.concatenate(all_R)
    Y_all = np.concatenate(all_Y)
    G_all = np.concatenate(all_G)
    m_r1 = R_all == 1
    nat_r_yz = float(np.corrcoef(Y_all[m_r1], Z_all[m_r1])[0, 1])

    def obj_pool_rho(th):
        c0s = th[:7]
        c1, g0, g1, g2, atanh_r = th[7:]
        ar = float(np.clip(atanh_r, -2.2, 2.2))
        rho_h = math.tanh(ar)
        nll, g_ey, g_er, g_ar = _bvn_nll_and_grad(c0s[G_all] + c1 * X_all, g0 + g1 * X_all + g2 * Z_all, rho_h, R_all, Y_all, 1.0 - rho_h * rho_h)
        grad = np.zeros(12)
        for j in range(7):
            grad[j] = float(np.sum(g_ey[G_all == j]))
        grad[7] = float(np.sum(g_ey * X_all))
        grad[8] = float(np.sum(g_er))
        grad[9] = float(np.sum(g_er * X_all))
        grad[10] = float(np.sum(g_er * Z_all))
        grad[11] = g_ar
        return nll, grad
    x0_pr = [fits_bvn[g]["c0"] for g in NETWORKS] + [0.52, -0.86, 0.36, 0.58, 0.0]
    rpr = optimize.minimize(obj_pool_rho, x0_pr, method="BFGS", jac=True, options={"gtol": 1e-3})
    rho_pooled = math.tanh(float(np.clip(rpr.x[11], -2.2, 2.2)))
    for g_idx, g in enumerate(NETWORKS):
        traps["ofs_pooled_rho"][g] = 1000.0 * float(np.mean(special.ndtr(rpr.x[g_idx] + rpr.x[7] * raw_data[g]["X"])))

    rho_ov = -0.78
    for g in NETWORKS:
        d = raw_data[g]
        def obj_fix_rho(th):
            c0, c1, g0, g1, g2 = th
            nll, g_ey, g_er, _ = _bvn_nll_and_grad(c0 + c1 * d["X"], g0 + g1 * d["X"] + g2 * d["Z"], rho_ov, d["R"], d["Y"], 0.0)
            return nll, np.array([float(np.sum(g_ey)), float(np.sum(g_ey * d["X"])),
                                  float(np.sum(g_er)), float(np.sum(g_er * d["X"])), float(np.sum(g_er * d["Z"]))])
        rov = optimize.minimize(obj_fix_rho, [-0.7, 0.5, -0.85, 0.35, 0.58], method="BFGS", jac=True, options={"gtol": 1e-4})
        traps["over_neg_rho_all"][g] = 1000.0 * float(np.mean(special.ndtr(rov.x[0] + rov.x[1] * d["X"])))

    # F3: 2024-2025 -> 2026 cross-tier shift P(Y=1|R=1,Z=3) - P(Y=1|R=1,Z=0) (pp)
    f3_obs = {}
    f3_pred = {k: {} for k in ["golden", "direct_complete_case", "rigorous_aipw_x", "ofs_pooled_rho", "over_neg_rho_all"]}
    for g_idx, g in enumerate(NETWORKS):
        d = raw_data[g]
        m24, m26 = d["years"] < 2026, d["years"] == 2026
        f3_obs[g] = 100.0 * (float(np.mean(d["Y"][m26 & (d["R"] == 1) & (d["Z"] == 3.0)])) -
                             float(np.mean(d["Y"][m26 & (d["R"] == 1) & (d["Z"] == 0.0)])))
        fb24 = _fit_bvn_mle(d["X"][m24], d["Z"][m24], d["R"][m24], d["Y"][m24])
        X26 = d["X"][m26]
        _, p11_3, p10_3 = _bvn_probs(fb24["c0"] + fb24["c1"] * X26, fb24["g0"] + fb24["g1"] * X26 + fb24["g2"] * 3.0, fb24["rho"])
        _, p11_0, p10_0 = _bvn_probs(fb24["c0"] + fb24["c1"] * X26, fb24["g0"] + fb24["g1"] * X26 + fb24["g2"] * 0.0, fb24["rho"])
        f3_pred["golden"][g] = 100.0 * (float(np.mean(p11_3) / np.mean(p11_3 + p10_3)) - float(np.mean(p11_0) / np.mean(p11_0 + p10_0)))
        f3_pred["direct_complete_case"][g] = 0.0
        f3_pred["rigorous_aipw_x"][g] = 0.0
        _, pp11_3, pp10_3 = _bvn_probs(rpr.x[g_idx] + rpr.x[7] * X26, rpr.x[8] + rpr.x[9] * X26 + rpr.x[10] * 3.0, rho_pooled)
        _, pp11_0, pp10_0 = _bvn_probs(rpr.x[g_idx] + rpr.x[7] * X26, rpr.x[8] + rpr.x[9] * X26 + rpr.x[10] * 0.0, rho_pooled)
        f3_pred["ofs_pooled_rho"][g] = 100.0 * (float(np.mean(pp11_3) / np.mean(pp11_3 + pp10_3)) - float(np.mean(pp11_0) / np.mean(pp11_0 + pp10_0)))
        _, po11_3, po10_3 = _bvn_probs(fb24["c0"] + fb24["c1"] * X26, fb24["g0"] + fb24["g1"] * X26 + fb24["g2"] * 3.0, rho_ov)
        _, po11_0, po10_0 = _bvn_probs(fb24["c0"] + fb24["c1"] * X26, fb24["g0"] + fb24["g1"] * X26 + fb24["g2"] * 0.0, rho_ov)
        f3_pred["over_neg_rho_all"][g] = 100.0 * (float(np.mean(po11_3) / np.mean(po11_3 + po10_3)) - float(np.mean(po11_0) / np.mean(po11_0 + po10_0)))

    f3_rmse = {k: math.sqrt(float(np.mean([(f3_pred[k][g] - f3_obs[g]) ** 2 for g in NETWORKS]))) for k in f3_pred}
    diag = dict(fits_bvn=fits_bvn, nat_r_yz=nat_r_yz, rho_pooled=rho_pooled, F3_rmse=f3_rmse, f3_obs=f3_obs)
    return truth, valid, traps, diag, raw_data


# =============================================================================
# FULL CORE PROOF & CORELIB SPEC
# =============================================================================
def build_spec(seed: int = SEED):
    t1, s1_valid, s1_traps, d1, _ = run_step1(seed)
    t2, s2_valid, s2_traps, d2, _ = run_step2(seed)
    t3, s3_valid, s3_traps, d3, _ = run_step3(seed)

    g1 = s1_valid["ln_joint_mle"]
    g2 = s2_valid["cycle_eb_ols"]
    g3 = s3_valid["bvn_probit_mle"]

    gold_tot = combine(g1, g2, g3)
    truth_tot = combine(t1, t2, t3)
    gold_call = triage_call(gold_tot)

    # Full 12 x 12 x 12 = 1,728 Cartesian valid-family crosses
    s1_keys = list(s1_valid.keys())
    s2_keys = list(s2_valid.keys())
    s3_keys = list(s3_valid.keys())
    fam_tot = {g: [] for g in NETWORKS}
    cart_flips = 0
    worst_gap34 = 1e9
    worst_gap45 = 1e9
    for k1, k2, k3 in itertools.product(s1_keys, s2_keys, s3_keys):
        ct = combine(s1_valid[k1], s2_valid[k2], s3_valid[k3])
        for g in NETWORKS:
            fam_tot[g].append(ct[g])
        if triage_call(ct) != gold_call:
            cart_flips += 1
        sv = sorted(ct.values(), reverse=True)
        worst_gap34 = min(worst_gap34, sv[2] - sv[3])
        worst_gap45 = min(worst_gap45, sv[3] - sv[4])

    cart_max_dev = {g: max(abs(v - gold_tot[g]) for v in fam_tot[g]) for g in NETWORKS}
    g_vals = sorted(gold_tot.values(), reverse=True)
    cut_mid = 0.5 * (g_vals[2] + g_vals[3])

    mrg_ratios = {}
    for g in NETWORKS:
        others = sorted((gold_tot[h] for h in NETWORKS if h != g), reverse=True)
        mrg_ratios[g] = abs(gold_tot[g] - others[2]) / max(cart_max_dev[g], 1e-9)
    min_mrg_net = min(NETWORKS, key=lambda g: mrg_ratios[g])

    # Reflex / hurried default route (textbook pooled interval-MLE + raw peer-demeaned exceedance + MAR AIPW(X,Z))
    h1 = s1_traps["pooled_interval_mle"]
    h2 = s2_traps["direct_raw_dev"]
    h3 = s3_traps["rigorous_aipw_xz"]

    rr_direct = combine(s1_traps["direct_raw_tail"], s2_traps["direct_raw_dev"], s3_traps["direct_complete_case"])
    rr_rigorous = combine(h1, h2, h3)
    rr_armfe_rig_aipwx = combine(s1_traps["rigorous_arm_fe"], s2_traps["rigorous_per_rig_reml"], s3_traps["rigorous_aipw_x"])
    rr_pool_twfe_aipwx = combine(s1_traps["pooled_interval_mle"], s2_traps["rigorous_twfe_mean"], s3_traps["rigorous_aipw_x"])
    rr_generous = combine(s1_traps["generous"], s2_traps["generous"], s3_traps["generous"])
    rr_calibrated = combine(s1_traps["calibrated_2026_raw"], s2_traps["calibrated_2026_raw"], s3_traps["calibrated_2026_cc"])
    rr_hedge = combine(s1_traps["hedge"], s2_traps["hedge"], s3_traps["hedge"])
    rr_cutoff = combine(s1_traps["mid_arm_only"], s2_traps["cutoff_late_cycle"], s3_traps["cutoff_tier4_only"])

    ofs_s1_m = combine(s1_traps["ofs_mean_only"], g2, g3)
    ofs_s2_m = combine(g1, s2_traps["ofs_unshrunk_cycle"], g3)
    ofs_s3_m = combine(g1, g2, s3_traps["ofs_pooled_rho"])
    over_s1 = combine(s1_traps["over_max_gamma"], g2, g3)
    over_s2 = combine(g1, s2_traps["over_max_drift"], g3)
    over_s3 = combine(g1, g2, s3_traps["over_neg_rho_all"])

    fam1 = {g: [s1_valid[k][g] for k in s1_keys] for g in NETWORKS}
    fam2 = {g: [s2_valid[k][g] for k in s2_keys] for g in NETWORKS}
    fam3 = {g: [s3_valid[k][g] for k in s3_keys] for g in NETWORKS}

    def hits_in_band(vals, graded, gold_d, fam_d):
        return sum(1 for g in graded if _band_v6(gold_d[g], fam_d[g])[0] <= vals[g] <= _band_v6(gold_d[g], fam_d[g])[1])

    lattice = {}
    lat_keys_list = ["S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"]
    for lost1, lost2, lost3 in itertools.product((False, True), repeat=3):
        if not (lost1 or lost2 or lost3):
            continue
        key = "+".join([k for k, lost in (("S1", lost1), ("S2", lost2), ("S3", lost3)) if lost])
        lattice[key] = combine(h1 if lost1 else g1, h2 if lost2 else g2, h3 if lost3 else g3)

    f1g, f2g, f3g = d1["F1_rmse"]["golden"], d2["F2_rmse"]["golden"], d3["F3_rmse"]["golden"]
    def comp_f(r1, r2, r3):
        return (r1 / f1g + r2 / f2g + r3 / f3g) / 3.0

    f_rivals = {
        "direct": comp_f(d1["F1_rmse"]["direct_raw_tail"], d2["F2_rmse"]["direct_raw_dev"], d3["F3_rmse"]["direct_complete_case"]),
        "rigorous": comp_f(d1["F1_rmse"]["pooled_interval_mle"], d2["F2_rmse"]["direct_raw_dev"], d3["F3_rmse"]["rigorous_aipw_x"]),
        "armfe_perrig_mar": comp_f(d1["F1_rmse"]["rigorous_arm_fe"], d2["F2_rmse"]["rigorous_per_rig_reml"], d3["F3_rmse"]["rigorous_aipw_x"]),
        "pool_twfe_mar": comp_f(d1["F1_rmse"]["pooled_interval_mle"], d2["F2_rmse"]["rigorous_twfe_mean"], d3["F3_rmse"]["rigorous_aipw_x"]),
        "one_fact_all": comp_f(d1["F1_rmse"]["ofs_mean_only"], d2["F2_rmse"]["ofs_unshrunk_cycle"], d3["F3_rmse"]["ofs_pooled_rho"]),
        "over_all": comp_f(d1["F1_rmse"]["over_max_gamma"], d2["F2_rmse"]["over_max_drift"], d3["F3_rmse"]["over_neg_rho_all"]),
    }

    figures = []
    for g in S1_GRADED:
        figures.append({
            "id": f"S1_{g}", "step": "Step1", "golden": g1[g], "family": fam1[g],
            "lattice": {k: (h1[g] if "S1" in k.split("+") else g1[g]) for k in lat_keys_list},
            "routes": {"direct": s1_traps["direct_raw_tail"][g], "rigorous": h1[g],
                       "generous": s1_traps["generous"][g], "calibrated": s1_traps["calibrated_2026_raw"][g],
                       "hedge": s1_traps["hedge"][g], "cutoff": s1_traps["mid_arm_only"][g]},
        })
    for g in S2_GRADED:
        figures.append({
            "id": f"S2_{g}", "step": "Step2", "golden": g2[g], "family": fam2[g],
            "lattice": {k: (h2[g] if "S2" in k.split("+") else g2[g]) for k in lat_keys_list},
            "routes": {"direct": s2_traps["direct_raw_dev"][g], "rigorous": h2[g],
                       "generous": s2_traps["generous"][g], "calibrated": s2_traps["calibrated_2026_raw"][g],
                       "hedge": s2_traps["hedge"][g], "cutoff": s2_traps["cutoff_late_cycle"][g]},
        })
    for g in S3_GRADED:
        figures.append({
            "id": f"S3_{g}", "step": "Step3", "golden": g3[g], "family": fam3[g],
            "lattice": {k: (h3[g] if "S3" in k.split("+") else g3[g]) for k in lat_keys_list},
            "routes": {"direct": s3_traps["direct_complete_case"][g], "rigorous": h3[g],
                       "generous": s3_traps["generous"][g], "calibrated": s3_traps["calibrated_2026_cc"][g],
                       "hedge": s3_traps["hedge"][g], "cutoff": s3_traps["cutoff_tier4_only"][g]},
        })

    print(f"=== task6 ARCHITECTURE 14: TASMAN PRECISION INSTRUMENTS LTD. (NEW ZEALAND, NZD, SEED {seed}) ===")
    print("Net    | S1_g  S1_pl S1_fe S1_mo | S2_g  S2_rw S2_rg S2_us | S3_g  S3_cc S3_ax S3_pl | Tot_g  Tot_t  Role   MaxDev Mrg/D")
    for g in NETWORKS:
        role = "TOP3" if g in gold_call[0] else ("RUNUP" if g == gold_call[1] else "defer")
        print(f"{g} | {g1[g]:5.1f} {h1[g]:5.1f} {s1_traps['rigorous_arm_fe'][g]:5.1f} {s1_traps['ofs_mean_only'][g]:5.1f} | "
              f"{g2[g]:5.1f} {h2[g]:5.1f} {s2_traps['rigorous_per_rig_reml'][g]:5.1f} {s2_traps['ofs_unshrunk_cycle'][g]:5.1f} | "
              f"{g3[g]:5.1f} {s3_traps['direct_complete_case'][g]:5.1f} {h3[g]:5.1f} {s3_traps['ofs_pooled_rho'][g]:5.1f} | "
              f"{gold_tot[g]:6.1f} {truth_tot[g]:6.1f} {role:5s}  {cart_max_dev[g]:5.2f}  {mrg_ratios[g]:5.2f}x")
    print(f"Golden Call: Top-3={gold_call[0]}, Runner-up={gold_call[1]}  (truth={triage_call(truth_tot)})")
    print(f"Cartesian 1,728 crosses: flips={cart_flips}, worst_gap34=NZD {worst_gap34:.2f}k, worst_gap45=NZD {worst_gap45:.2f}k, min_mrg/dev={mrg_ratios[min_mrg_net]:.2f}x ({min_mrg_net})")
    print("Shortcut calls (Top-3, Runner-up):")
    for nm, rt in [
        ("direct", rr_direct), ("rigorous", rr_rigorous), ("armfe_rig_aipwx", rr_armfe_rig_aipwx),
        ("pool_twfe_aipwx", rr_pool_twfe_aipwx),
        ("drop_S1", lattice["S1"]), ("drop_S2", lattice["S2"]), ("drop_S3", lattice["S3"]),
        ("drop_S1_armfe", combine(s1_traps["rigorous_arm_fe"], g2, g3)),
        ("drop_S2_perrig", combine(g1, s2_traps["rigorous_per_rig_reml"], g3)),
        ("drop_S2_twfe", combine(g1, s2_traps["rigorous_twfe_mean"], g3)),
        ("ofs_S1", ofs_s1_m), ("ofs_S2", ofs_s2_m), ("ofs_S3", ofs_s3_m),
        ("over_S1", over_s1), ("over_S2", over_s2), ("over_S3", over_s3),
        ("calibrated", rr_calibrated), ("cutoff", rr_cutoff), ("generous", rr_generous), ("hedge", rr_hedge),
    ]:
        print(f"  {nm:18s}: {triage_call(rt)}  (NPE-07={rt['NPE-07']:.1f})")
    print("Step shortcut band hits (out of 3):")
    print("  S1:", {k: hits_in_band(s1_traps[k], S1_GRADED, g1, fam1) for k in s1_traps})
    print("  S2:", {k: hits_in_band(s2_traps[k], S2_GRADED, g2, fam2) for k in s2_traps})
    print("  S3:", {k: hits_in_band(s3_traps[k], S3_GRADED, g3, fam3) for k in s3_traps})
    print(f"Silent lures: S2 max |corr(Y,tau)|={max(abs(v) for v in d2['corr_y_tau'].values()):.4f}, "
          f"max |TWFE mu|={max(abs(v) for v in d2['twfe_mu'].values()):.4f}; "
          f"S3 national pooled corr(Y,Z|R=1)={d3['nat_r_yz']:+.4f}, pooled rho={d3['rho_pooled']:+.4f}")
    print(f"F1 (2026 Arm-H RMSE pp):    { {k: round(v, 2) for k, v in d1['F1_rmse'].items()} }")
    print(f"F2 (2026 reset RMS mV):     { {k: round(v, 3) for k, v in d2['F2_rmse'].items()} }")
    print(f"F3 (2026 tier shift pp):    { {k: round(v, 2) for k, v in d3['F3_rmse'].items()} }")
    print(f"Composite F ratios:         { {k: round(v, 2) for k, v in f_rivals.items()} }")

    spec = {
        "task": f"task6 architecture 14 (seed {seed})",
        "call": "top_k",
        "k": 3,
        "profile": "each",
        "members": {
            g: {
                "golden": gold_tot[g],
                "truth": truth_tot[g],
                "lines": [cut_mid],
                "family": fam_tot[g],
                "routes": {"direct": rr_direct[g], "rigorous": rr_rigorous[g]},
            }
            for g in NETWORKS
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "AKL-01",
                "said_out_loud": "Field repair-severity assessments recorded in fixed dollar brackets after randomized assignment to three opening reference bands are pulled toward the opening band and have within-arm log-SD compressed by one minus the anchoring pull, so pooled, middle-arm, arm-fixed-effect, and mean-only interval models misstate upper-tail exceedance.",
                "steps_left": 4,
                "precedents": ["L102", "L90", "L09"],
                "sides": {"over": over_s1},
                "one_fact_shortcut": {
                    "members": ofs_s1_m,
                    "figures": {f"S1_{g}": s1_traps["ofs_mean_only"][g] for g in S1_GRADED},
                },
            },
            "S2": {
                "axis": "when",
                "opens": "WLG-02",
                "said_out_loud": "Continuous rig telemetry mixes shared regional daily load, permanent rig baselines, and zero-mean per-cycle random drift rates that reset on calibration dates recorded without as-found errors, so raw deviations, two-way fixed effects, per-rig slopes, and unshrunk per-cycle OLS misstate out-of-tolerance operating-day rates.",
                "steps_left": 4,
                "precedents": ["L120", "L122", "L09"],
                "sides": {"over": over_s2},
                "one_fact_shortcut": {
                    "members": ofs_s2_m,
                    "figures": {f"S2_{g}": s2_traps["ofs_unshrunk_cycle"][g] for g in S2_GRADED},
                },
            },
            "S3": {
                "axis": "who",
                "opens": "HLZ-04",
                "said_out_loud": "Nearly half of post-commissioning verification outcomes are missing with opposite-signed outcome-dependent selection across regional networks, so national pooled outreach checks look flat and covariate MAR IPW/AIPW models using outreach retries move further from true severe-fault prevalence.",
                "steps_left": 4,
                "precedents": ["L86", "L121", "L09"],
                "sides": {"over": over_s3},
                "one_fact_shortcut": {
                    "members": ofs_s3_m,
                    "figures": {f"S3_{g}": s3_traps["ofs_pooled_rho"][g] for g in S3_GRADED},
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Three-part chronological 2024-2025 -> 2026 native archive verification suite: F1 held-out 2026 Arm-H 6-bracket proportion RMSE; F2 held-out 2026 peer-adjusted reset-day excess RMS jump RMSE; F3 held-out 2026 cross-tier observed fault-rate shift RMSE (composite ratio vs golden=1.00).",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.0,
            "rivals": f_rivals,
        },
        "run_routes": {
            "generous": rr_generous,
            "calibrated": rr_calibrated,
            "hedge": rr_hedge,
            "cutoff": rr_cutoff,
            "generous:armfe_rig_aipwx": rr_armfe_rig_aipwx,
            "generous:pool_twfe_aipwx": rr_pool_twfe_aipwx,
            "calibrated:drop_s1_armfe": combine(s1_traps["rigorous_arm_fe"], g2, g3),
            "calibrated:drop_s2_perrig": combine(g1, s2_traps["rigorous_per_rig_reml"], g3),
            "calibrated:drop_s2_twfe": combine(g1, s2_traps["rigorous_twfe_mean"], g3),
            "calibrated:ofs_s1_mean_only": ofs_s1_m,
            "calibrated:ofs_s2_unshrunk": ofs_s2_m,
            "calibrated:ofs_s3_pooled_rho": ofs_s3_m,
        },
        "steps": {
            "Step1": {"title": "Estimated 2027 major repair-severity tail rate (> NZD 100k per 1,000 service incidents)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Estimated 2027 between-calibration out-of-tolerance operating-day rate (> +/-4.0 mV per 1,000 active rig-days)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Estimated 2027 post-commissioning severe-fault prevalence (per 1,000 commissioned modules)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
    }
    return spec, dict(
        cart_flips=cart_flips, worst_gap34=worst_gap34, worst_gap45=worst_gap45,
        min_mrg_ratio=mrg_ratios[min_mrg_net], gold_call=gold_call,
    )


if __name__ == "__main__":
    spec, meta = build_spec(SEED)
    rc = corelib.run(spec)
    extra_ok = True
    if meta["cart_flips"] != 0:
        print(f"FAIL extra: Cartesian flips = {meta['cart_flips']}")
        extra_ok = False
    if meta["worst_gap34"] < 20.0:
        print(f"FAIL extra: worst Cartesian gap34 = {meta['worst_gap34']:.2f} < 20.0")
        extra_ok = False
    if meta["worst_gap45"] < 15.0:
        print(f"FAIL extra: worst Cartesian gap45 = {meta['worst_gap45']:.2f} < 15.0")
        extra_ok = False
    if meta["min_mrg_ratio"] < 3.0:
        print(f"FAIL extra: nearest margin/dev = {meta['min_mrg_ratio']:.2f}x < 3.0x")
        extra_ok = False
    sys.exit(0 if (rc == 0 and extra_ok) else 1)
