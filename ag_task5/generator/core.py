#!/usr/bin/env python3
"""Core mathematical engine and v4-hardened corelib verification for ag_task5.

Organisation: Tasman Rail Operations Control Centre (Melbourne & Regional Victoria, Australia, AUD)
Domain: human-factors-ergonomics / workload-fatigue-shift-analysis / root-cause (Shape 18)
Decision: True 2027 safety-critical signalling alarm overrun rate (per 1,000 active dispatch hours,
statutory > 15.0 s acknowledgement threshold) across 7 Victorian train-control desks:
  - Console Split & Roster Redesign (>= 18.0 / 1,000 hrs)
  - Targeted Roster Stagger (11.0 to < 18.0 / 1,000 hrs)
  - Routine Monitoring (< 11.0 / 1,000 hrs)

Zero artificial pins: every figure is a literal physical count of > 15.0 s human signalling overruns
per 1,000 active dispatch hours, decomposing exhaustively into three mutually exclusive operational
shift regimes across 6 tightly interlinked production datasets (D1..D6):
  - C1 (S1: propagation_source_vs_victim): Steady single-desk human overruns (hours 3-8), unwinding
    SCADA alarms (D1) + dated console-to-gateway topology (D3) + weekly gateway burst-load latency
    diagnostics & 12s auto-suppress relay logs (D4) + onboard locomotive ATP ground-truth triggers (D5).
  - C2 (S2: non_additive_aggregation + unlabelled_pool_apportioned_by_varying_mix): Amalgamated
    multi-desk night/weekend console overruns, unwinding console-level night pools (D1) + shift rosters
    (D2) + week-varying desk-pairing amalgamations (D3) + night train movements (D5, D6) via nonlinear
    joint cognitive-load intensity regression.
  - C3 (S3: asymmetric_response + turnover_not_stock_driver): Post-handover & circadian-transition
    overruns (hours 1-2 of shift + backward rotations + cross-desk swap handovers), unwinding
    longitudinal operator shift chains (D2) + D1/D3/D5 + 2027 planned timetable roster mix (D6).
"""
import os
import sys
import numpy as np
from scipy.optimize import least_squares, minimize
from scipy.special import erf, erfc

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 5057
SLA_SEC = 15.0
SUPPRESS_CAP_SEC = 12.0
TIER_LINES = [11.0, 18.0]  # Routine < 11.0 | Roster Stagger 11.0 to < 18.0 | Console Split >= 18.0

DESKS = ["MEL-EAST", "MEL-WEST", "GEEL-COR", "BEND-LIN", "BALL-COR", "GIPP-REG", "ALBU-FRT"]
GATEWAYS = ["GW-METRO-1", "GW-REG-WEST", "GW-REG-EAST"]

# True operational parameters across 7 Victorian regional rail control desks
# Open members (each opened by a distinct stump):
#   BEND-LIN -> S1 (runs on GW-REG-WEST with 12s auto-suppress truncation + high human tail; raw/flat drops < 18)
#   BALL-COR -> S2 (high marginal night-console cognitive intensity on amalgamated shifts; equal split drops < 18)
#   GIPP-REG -> S3 (2027 timetable introduces heavy backward circadian rotations + swap handovers; static/symmetric drops < 18)
# Forced members:
#   MEL-EAST, MEL-WEST -> Roster Stagger (11..18), but raw GW-METRO-1 burst queue inflates raw > 18!
#   GEEL-COR -> Roster Stagger (11..18)
#   ALBU-FRT -> Routine Monitoring (< 11.0)
DESK_PARAMS = {
    "MEL-EAST": dict(
        gw_primary=0, gw_switch_wk=None, hours_2027_k=10.4,
        s1_mu=2.07, s1_sig=0.40, s1_alarms_per_1k=188.0, burst_mean=0.68,
        s2_lam=0.10, s2_night_trains_per_shift=13.5, s2_2027_blocks=52, s2_partner="MEL-WEST",
        s3_base_trans=125.0, s3_back_share_26=0.16, s3_back_share_27=0.36,
        s3_swap_share_26=0.10, s3_swap_share_27=0.28, s3_sens=0.95,
    ),
    "MEL-WEST": dict(
        gw_primary=0, gw_switch_wk=None, hours_2027_k=9.8,
        s1_mu=2.07, s1_sig=0.40, s1_alarms_per_1k=188.0, burst_mean=0.66,
        s2_lam=0.16, s2_night_trains_per_shift=13.0, s2_2027_blocks=52, s2_partner="MEL-EAST",
        s3_base_trans=122.0, s3_back_share_26=0.15, s3_back_share_27=0.35,
        s3_swap_share_26=0.10, s3_swap_share_27=0.28, s3_sens=0.93,
    ),
    "GEEL-COR": dict(
        gw_primary=2, gw_switch_wk=28, hours_2027_k=8.2,
        s1_mu=2.04, s1_sig=0.40, s1_alarms_per_1k=180.0, burst_mean=0.36,
        s2_lam=0.38, s2_night_trains_per_shift=11.0, s2_2027_blocks=52, s2_partner="ALBU-FRT",
        s3_base_trans=128.0, s3_back_share_26=0.17, s3_back_share_27=0.38,
        s3_swap_share_26=0.11, s3_swap_share_27=0.29, s3_sens=0.96,
    ),
    "BEND-LIN": dict(
        gw_primary=1, gw_switch_wk=None, hours_2027_k=7.6,
        s1_mu=2.14, s1_sig=0.44, s1_alarms_per_1k=172.0, burst_mean=0.30,
        s2_lam=0.20, s2_night_trains_per_shift=10.5, s2_2027_blocks=52, s2_partner="GEEL-COR",
        s3_base_trans=125.0, s3_back_share_26=0.16, s3_back_share_27=0.38,
        s3_swap_share_26=0.10, s3_swap_share_27=0.30, s3_sens=0.95,
    ),
    "BALL-COR": dict(
        gw_primary=2, gw_switch_wk=None, hours_2027_k=7.2,
        s1_mu=1.88, s1_sig=0.40, s1_alarms_per_1k=158.0, burst_mean=0.34,
        s2_lam=1.68, s2_night_trains_per_shift=14.8, s2_2027_blocks=52, s2_partner="GEEL-COR",
        s3_base_trans=124.0, s3_back_share_26=0.16, s3_back_share_27=0.38,
        s3_swap_share_26=0.10, s3_swap_share_27=0.28, s3_sens=0.95,
    ),
    "GIPP-REG": dict(
        gw_primary=2, gw_switch_wk=None, hours_2027_k=7.4,
        s1_mu=1.90, s1_sig=0.40, s1_alarms_per_1k=160.0, burst_mean=0.33,
        s2_lam=0.36, s2_night_trains_per_shift=10.0, s2_2027_blocks=52, s2_partner="ALBU-FRT",
        s3_base_trans=176.0, s3_back_share_26=0.26, s3_back_share_27=0.68,
        s3_swap_share_26=0.18, s3_swap_share_27=0.58, s3_sens=1.22,
    ),
    "ALBU-FRT": dict(
        gw_primary=2, gw_switch_wk=None, hours_2027_k=8.0,
        s1_mu=1.84, s1_sig=0.38, s1_alarms_per_1k=148.0, burst_mean=0.24,
        s2_lam=0.18, s2_night_trains_per_shift=9.5, s2_2027_blocks=52, s2_partner="GEEL-COR",
        s3_base_trans=100.0, s3_back_share_26=0.15, s3_back_share_27=0.17,
        s3_swap_share_26=0.09, s3_swap_share_27=0.11, s3_sens=0.86,
    ),
}

# True SCADA gateway burst-queueing parameters: tau(g, rho) = a_g + b_g * rho / (1 - c_g * rho)
# GW-METRO-1 (0): strong convex burst congestion; GW-REG-WEST (1): low latency + 12.0s auto-suppress relay!
# GW-REG-EAST (2): mild congestion, clean unclipped manual readouts
GW_TRUE = {
    0: dict(a=0.45, b=2.85, c=0.84, auto_suppress=False),
    1: dict(a=0.28, b=0.65, c=0.45, auto_suppress=True),
    2: dict(a=0.32, b=0.85, c=0.50, auto_suppress=False),
}

# True S2 joint multi-desk super-additive cognitive load parameter kappa (per combined night train)
TRUE_S2_KAPPA = 0.055
S2_SCALE_DIV = 28.0

# True S3 asymmetric circadian & handover transition overrun probabilities per handover
# Forward base = 0.010, Backward extra = +0.034, Swap-cover extra = +0.032, Backward x Swap synergy = +0.074!
TRUE_S3 = dict(p_fwd=0.010, d_back=0.034, d_swap=0.032, d_back_swap=0.074)


def _norm_sf(z):
    return 0.5 * erfc(z / np.sqrt(2.0))


def _norm_cdf(z):
    return 0.5 * (1.0 + erf(z / np.sqrt(2.0)))


def _gw_delay(g_idx, rho):
    p = GW_TRUE[g_idx]
    return p["a"] + p["b"] * rho / np.maximum(0.08, 1.0 - p["c"] * rho)


def simulate_world(seed=SEED):
    """Simulate all 6 interlinked 2026 production datasets (D1..D6) from physical/human processes."""
    rng = np.random.default_rng(seed)

    # 1. D4: SCADA gateway weekly burst-load vs ping-latency diagnostic table (3 gateways x 52 wks x 10 pings = 1,560)
    d4_gw = []
    for g in range(3):
        n_diag = 520
        rho_d = rng.beta(2.2, 1.8 if g == 0 else 2.8, size=n_diag) * (0.90 if g == 0 else 0.72)
        lat_true = _gw_delay(g, rho_d)
        lat_obs = np.maximum(0.08, lat_true + rng.normal(0.0, 0.18 + 0.05 * lat_true, size=n_diag))
        d4_gw.append({"gw": g, "rho": rho_d, "lat_obs": lat_obs})

    # 2. D1 + D3 + D5 (S1 steady single-desk alarms, 28,000 primary alarms across 7 desks)
    # Note: GEEL-COR switches from GW-REG-EAST (2) to GW-METRO-1 (0) at week 28 in D3!
    # Also simulate 550 independent onboard locomotive ATP trigger events (D5) paired to D1 alarms!
    s1_alarms = {}
    atp_pairs = []  # (desk, gw, rho, raw_ack, is_suppress, true_human_sec, atp_human_obs)
    for d in DESKS:
        dp = DESK_PARAMS[d]
        n_a = 4000  # 7 x 4,000 = 28,000 steady single-desk alarms
        wks = rng.integers(1, 53, size=n_a)
        gw_arr = np.full(n_a, dp["gw_primary"], dtype=int)
        if dp["gw_switch_wk"] is not None:
            gw_arr[wks >= dp["gw_switch_wk"]] = 0  # topology reroute in D3!

        # Smooth beta burst load distribution (zero dead zones!)
        a_b = 2.8 if dp["burst_mean"] > 0.5 else 1.8
        b_b = a_b * (1.0 - dp["burst_mean"]) / dp["burst_mean"]
        rho = np.clip(rng.beta(a_b, b_b, size=n_a), 0.03, 0.91)
        # On GEEL-COR post-switch weeks on GW-METRO-1, burst load reflects metro concentrator
        if dp["gw_switch_wk"] is not None:
            m_sw = gw_arr == 0
            rho[m_sw] = np.clip(rng.beta(2.6, 1.5, size=m_sw.sum()), 0.05, 0.90)

        t_human = np.exp(rng.normal(dp["s1_mu"], dp["s1_sig"], size=n_a))
        tau = np.array([_gw_delay(int(g), float(r)) for g, r in zip(gw_arr, rho)])
        raw_total = t_human + tau + rng.normal(0.0, 0.14, size=n_a)
        raw_total = np.maximum(0.4, raw_total)

        # GW-REG-WEST auto-suppression relay clips recorded SCADA ack at 12.0s when raw_total >= 12.0s
        # (and flags ack_mode = AUTO_SUPPRESS; true human latency continues until manual override / ATP!)
        is_sup = np.zeros(n_a, dtype=int)
        rec_ack = raw_total.copy()
        for g_i in (1,):
            m_s = (gw_arr == g_i) & (raw_total >= SUPPRESS_CAP_SEC)
            is_sup[m_s] = 1
            rec_ack[m_s] = SUPPRESS_CAP_SEC

        # Independent onboard locomotive ATP validation sample (~120 events per desk where ATP triggered >= 10s)
        cand = np.where(t_human >= 9.5)[0]
        pick = rng.choice(cand, size=min(110, len(cand)), replace=False)
        for idx in pick:
            atp_obs = float(max(1.0, t_human[idx] + rng.normal(0.0, 0.25)))
            atp_pairs.append({
                "desk": d, "gw": int(gw_arr[idx]), "rho": float(rho[idx]),
                "rec_ack": float(rec_ack[idx]), "is_sup": int(is_sup[idx]),
                "atp_human": atp_obs, "true_over15": int(t_human[idx] > SLA_SEC),
            })

        s1_alarms[d] = {
            "wks": wks, "gw": gw_arr, "rho": rho, "rec_ack": rec_ack,
            "is_sup": is_sup, "t_human_true": t_human,
            "p_over15_true": float(_norm_sf((np.log(SLA_SEC) - dp["s1_mu"]) / dp["s1_sig"])),
        }

    # 3. D3 + D2 + D1 (S2 amalgamated night-console shifts, 980 night console shifts across 2026)
    # Varying 2-desk and 3-desk amalgamation combinations across all 7 desks so every desk's
    # marginal intensity lambda_d and joint overload kappa are cleanly identified from pool totals!
    pair_templates = [
        ("MEL-EAST", "MEL-WEST"),
        ("MEL-EAST", "GEEL-COR"),
        ("MEL-WEST", "BALL-COR"),
        ("GEEL-COR", "BALL-COR"),
        ("GEEL-COR", "ALBU-FRT"),
        ("BALL-COR", "ALBU-FRT"),
        ("BEND-LIN", "BALL-COR"),
        ("BEND-LIN", "GIPP-REG"),
        ("BEND-LIN", "GEEL-COR"),
        ("GIPP-REG", "ALBU-FRT"),
        ("GIPP-REG", "MEL-EAST"),
        ("MEL-WEST", "BEND-LIN"),
        ("BALL-COR", "GEEL-COR", "ALBU-FRT"),
        ("BEND-LIN", "GIPP-REG", "ALBU-FRT"),
        ("MEL-EAST", "MEL-WEST", "GEEL-COR"),
        ("BALL-COR", "BEND-LIN", "GIPP-REG"),
    ]
    n_night = 960
    night_shifts = []
    for i in range(n_night):
        grp = pair_templates[i % len(pair_templates)]
        m_map = {}
        for d in grp:
            base_m = DESK_PARAMS[d]["s2_night_trains_per_shift"]
            m_map[d] = float(max(3.0, base_m * rng.uniform(0.70, 1.32)))
        tot_m = sum(m_map.values())
        # Super-additive joint console overrun mean per weekly night block
        mu_pool = sum(DESK_PARAMS[d]["s2_lam"] * m_map[d] for d in grp) * (1.0 + TRUE_S2_KAPPA * tot_m) / S2_SCALE_DIV
        # Slight Gamma-Poisson realistic overdispersion (alpha=30)
        rate_draw = rng.gamma(shape=30.0, scale=mu_pool / 30.0)
        y_pool = int(rng.poisson(rate_draw))
        night_shifts.append({
            "shift_idx": i, "desks": grp, "trains": m_map, "tot_trains": tot_m,
            "y_pool": y_pool, "mu_true": mu_pool,
        })

    # 4. D2 + D1 + D5 (S3 shift-rotation & handover-churn longitudinal roster chains across 2026)
    # 7 desks x 2,400 shift handovers = 16,800 shift transitions across 2026!
    s3_shifts = {}
    for d in DESKS:
        dp = DESK_PARAMS[d]
        n_sh = 2400
        is_back = (rng.random(n_sh) < dp["s3_back_share_26"]).astype(int)
        is_swap = (rng.random(n_sh) < dp["s3_swap_share_26"]).astype(int)
        shift_len_hr = rng.choice([8.0, 8.5, 9.0, 10.0], size=n_sh, p=[0.45, 0.25, 0.20, 0.10])
        # Transition overrun probability per shift handover (each shift has ~2.5 critical handover alarms)
        p_ov = dp["s3_sens"] * (
            TRUE_S3["p_fwd"]
            + TRUE_S3["d_back"] * is_back
            + TRUE_S3["d_swap"] * is_swap
            + TRUE_S3["d_back_swap"] * is_back * is_swap
            + 0.0012 * (shift_len_hr - 8.0)
        )
        p_ov = np.clip(p_ov, 0.002, 0.45)
        y_ov = rng.binomial(1, p_ov)
        s3_shifts[d] = {
            "is_back": is_back, "is_swap": is_swap, "shift_len_hr": shift_len_hr,
            "y_ov": y_ov, "p_true": p_ov,
        }

    return {
        "d4_gw": d4_gw,
        "s1": s1_alarms,
        "atp": atp_pairs,
        "s2_night": night_shifts,
        "s3": s3_shifts,
    }


def true_components(data):
    """Exact analytical ground truth for C1, C2, C3 (overruns per 1,000 active dispatch hours)."""
    c1, c2, c3 = {}, {}, {}
    for d in DESKS:
        dp = DESK_PARAMS[d]
        p_ov = float(_norm_sf((np.log(SLA_SEC) - dp["s1_mu"]) / dp["s1_sig"]))
        c1[d] = dp["s1_alarms_per_1k"] * p_ov

        # S2 true 2027 amalgamated night contribution: desk's own marginal share of its 52 weekly night blocks
        partner = dp["s2_partner"]
        m_d = dp["s2_night_trains_per_shift"]
        m_p = DESK_PARAMS[partner]["s2_night_trains_per_shift"]
        tot_m = m_d + m_p
        ov_per_block_d = dp["s2_lam"] * m_d * (1.0 + TRUE_S2_KAPPA * tot_m) / S2_SCALE_DIV
        c2[d] = (ov_per_block_d * dp["s2_2027_blocks"]) / dp["hours_2027_k"]

        # S3 true 2027 post-handover & rotation transition overruns per 1,000 active dispatch hours
        b27, sw27 = dp["s3_back_share_27"], dp["s3_swap_share_27"]
        p27 = dp["s3_sens"] * (
            TRUE_S3["p_fwd"]
            + TRUE_S3["d_back"] * b27
            + TRUE_S3["d_swap"] * sw27
            + TRUE_S3["d_back_swap"] * b27 * sw27
            + 0.0012 * 0.55
        )
        c3[d] = dp["s3_base_trans"] * p27
    return c1, c2, c3


# =============================================================================
# S1 BLIND ESTIMATORS: Nonlinear Gateway Queue Deconvolution + Clipped-Tail MLE
# =============================================================================
def _fit_gw_curves(d4_gw, loss="linear", gw_form="mm1"):
    """Fit gateway burst-queue latency curve strictly from D4 diagnostic pings."""
    params = {}
    for rec in d4_gw:
        g = rec["gw"]
        rho, lat = rec["rho"], rec["lat_obs"]
        if gw_form == "mm1_pow":
            def res(p):
                return (p[0] + p[1] * np.power(np.maximum(1e-4, rho), p[3]) / np.maximum(0.06, 1.0 - p[2] * rho)) - lat
            sol = least_squares(res, x0=[0.3, 1.5, 0.6, 1.0], bounds=([0.0, 0.05, 0.05, 0.6], [3.0, 20.0, 0.96, 1.8]), loss=loss, f_scale=0.3)
            params[g] = ("mm1_pow", sol.x)
        elif gw_form == "exp":
            def res(p):
                return (p[0] + p[1] * (np.exp(p[2] * rho) - 1.0)) - lat
            sol = least_squares(res, x0=[0.3, 0.5, 2.5], bounds=([0.0, 0.01, 0.2], [3.0, 15.0, 6.0]), loss=loss, f_scale=0.3)
            params[g] = ("exp", sol.x)
        else:  # mm1 rational queueing curve a + b*rho / (1 - c*rho)
            def res(p):
                return (p[0] + p[1] * rho / np.maximum(0.06, 1.0 - p[2] * rho)) - lat
            sol = least_squares(res, x0=[0.3, 1.5, 0.6], bounds=([0.0, 0.05, 0.05], [3.0, 20.0, 0.96]), loss=loss, f_scale=0.3)
            params[g] = ("mm1", sol.x)
    return params


def _eval_gw(gw_params, g_arr, rho_arr):
    out = np.zeros(len(rho_arr), dtype=float)
    for g, (form, p) in gw_params.items():
        m = g_arr == g
        if not np.any(m):
            continue
        r = rho_arr[m]
        if form == "mm1_pow":
            out[m] = p[0] + p[1] * np.power(np.maximum(1e-4, r), p[3]) / np.maximum(0.06, 1.0 - p[2] * r)
        elif form == "exp":
            out[m] = p[0] + p[1] * (np.exp(p[2] * r) - 1.0)
        else:
            out[m] = p[0] + p[1] * r / np.maximum(0.06, 1.0 - p[2] * r)
    return out


def fit_s1_golden(data, loss="linear", gw_form="mm1", tail_family="lognormal", use_atp_prior=False):
    """Blindly deconvolve gateway queue delay from D4+D3+D1 and fit right-censored human response tail."""
    gw_p = _fit_gw_curves(data["d4_gw"], loss=loss, gw_form=gw_form)

    c1_out = {}
    par_out = {"gw": {g: [float(v) for v in gw_p[g][1]] for g in range(3)}, "desks": {}}
    for d in DESKS:
        sd = data["s1"][d]
        dp = DESK_PARAMS[d]
        tau_hat = _eval_gw(gw_p, sd["gw"], sd["rho"])
        # Deconvolved human response time (right-censored at SUPPRESS_CAP_SEC - tau_hat where is_sup == 1!)
        h_obs = np.maximum(0.25, sd["rec_ack"] - tau_hat)
        is_c = sd["is_sup"] == 1

        if not np.any(is_c):
            # Unclipped desks: either parametric fit or empirical > 15s share
            if tail_family == "empirical":
                p15 = float(np.mean(h_obs > SLA_SEC))
                par_out["desks"][d] = {"p15": p15}
            elif tail_family == "weibull":
                y = np.log(h_obs)
                def nll_w(par):
                    mu, ls = par
                    s = np.exp(ls)
                    z = np.clip((y - mu) / s, -20.0, 20.0)
                    ez = np.exp(z)
                    val = -float(np.sum(-ls + z - ez))
                    dmu = -float(np.sum((-1.0 + ez) / s))
                    dls = -float(np.sum(-1.0 + z * (-1.0 + ez)))
                    return val, np.array([dmu, dls])
                sol = minimize(nll_w, x0=[np.mean(y), np.log(0.4)], jac=True, method="BFGS")
                mu, s = float(sol.x[0]), float(np.exp(sol.x[1]))
                p15 = float(np.exp(-np.exp((np.log(SLA_SEC) - mu) / s)))
                par_out["desks"][d] = {"mu": mu, "sig": s, "p15": p15}
            else:
                # Log-normal (or empirical blend) on unclipped deconvolved observations
                p15_emp = float(np.mean(h_obs > SLA_SEC))
                ly = np.log(h_obs)
                mu, sig = float(np.mean(ly)), float(np.std(ly, ddof=1))
                p15 = float(_norm_sf((np.log(SLA_SEC) - mu) / sig)) if tail_family == "lognormal_param" else p15_emp
                par_out["desks"][d] = {"mu": mu, "sig": sig, "p15": p15}
        else:
            # Right-censored MLE on deconvolved human response times (is_sup == 1 censored at 12.0 - tau_hat)
            y = np.log(h_obs)
            ev = (~is_c).astype(float)
            ce = 1.0 - ev
            if tail_family == "weibull":
                def nll_wc(par):
                    mu, ls = par
                    s = np.exp(ls)
                    z = np.clip((y - mu) / s, -20.0, 20.0)
                    ez = np.exp(z)
                    ll = ev * (-ls + z - ez) + ce * (-ez)
                    dll_dz = ev * (1.0 - ez) + ce * (-ez)
                    dmu = -float(np.sum(dll_dz * (-1.0 / s)))
                    dls = -float(np.sum(-ev + dll_dz * (-z)))
                    return -float(np.sum(ll)), np.array([dmu, dls])
                sol = minimize(nll_wc, x0=[2.1, np.log(0.42)], jac=True, method="BFGS")
                mu, s = float(sol.x[0]), float(np.exp(sol.x[1]))
                p15 = float(np.exp(-np.exp((np.log(SLA_SEC) - mu) / s)))
            elif tail_family == "loglogistic":
                def nll_ll(par):
                    mu, ls = par
                    s = np.exp(ls)
                    z = np.clip((y - mu) / s, -20.0, 20.0)
                    sig_z = 1.0 / (1.0 + np.exp(-z))
                    ll = ev * (-ls + z - 2.0 * np.logaddexp(0.0, z)) + ce * (-np.logaddexp(0.0, z))
                    dll_dz = ev * (1.0 - 2.0 * sig_z) + ce * (-sig_z)
                    dmu = -float(np.sum(dll_dz * (-1.0 / s)))
                    dls = -float(np.sum(-ev + dll_dz * (-z)))
                    return -float(np.sum(ll)), np.array([dmu, dls])
                sol = minimize(nll_ll, x0=[2.1, np.log(0.25)], jac=True, method="BFGS")
                mu, s = float(sol.x[0]), float(np.exp(sol.x[1]))
                p15 = float(1.0 / (1.0 + np.exp((np.log(SLA_SEC) - mu) / s)))
            else:
                inv_rt2pi = 1.0 / np.sqrt(2.0 * np.pi)
                def nll_ln(par):
                    mu, ls = par
                    s = np.exp(ls)
                    z = (y - mu) / s
                    sf = np.maximum(1e-15, _norm_sf(z))
                    pdf = inv_rt2pi * np.exp(-0.5 * z * z)
                    ll = ev * (-ls - 0.5 * z * z - 0.5 * np.log(2.0 * np.pi)) + ce * np.log(sf)
                    dll_dz = ev * (-z) + ce * (-pdf / sf)
                    dmu = -float(np.sum(dll_dz * (-1.0 / s)))
                    dls = -float(np.sum(-ev + dll_dz * (-z)))
                    return -float(np.sum(ll)), np.array([dmu, dls])
                sol = minimize(nll_ln, x0=[2.1, np.log(0.45)], jac=True, method="BFGS")
                mu, s = float(sol.x[0]), float(np.exp(sol.x[1]))
                p15 = float(_norm_sf((np.log(SLA_SEC) - mu) / s))
            if use_atp_prior:
                # Blend with D5 ATP conditional P(>15 | auto_suppress) empirical validation rate
                sup_atp = [a for a in data["atp"] if a["desk"] == d and a["is_sup"] == 1]
                if sup_atp:
                    p_cond = float(np.mean([a["atp_human"] > SLA_SEC for a in sup_atp]))
                    p15_atp = float(np.mean(is_c)) * p_cond
                    p15 = 0.85 * p15 + 0.15 * p15_atp
            par_out["desks"][d] = {"mu": mu, "sig": s, "p15": p15}

        c1_out[d] = dp["s1_alarms_per_1k"] * p15

    # Falsification F1: RMSE (seconds) against independent D5 onboard locomotive ATP human response times
    # on unclipped high-load metro alerts + P(>15s) calibration on suppressed GW-REG-WEST alerts
    atp_errs = []
    for a in data["atp"]:
        if a["is_sup"] == 0:
            tau_a = float(_eval_gw(gw_p, np.array([a["gw"]]), np.array([a["rho"]]))[0])
            pred_h = max(0.25, a["rec_ack"] - tau_a)
            atp_errs.append((pred_h - a["atp_human"]) ** 2)
        else:
            # Expected E[H | H > 12 - tau] under fitted truncated log-normal
            tau_a = float(_eval_gw(gw_p, np.array([a["gw"]]), np.array([a["rho"]]))[0])
            c_thr = max(0.5, SUPPRESS_CAP_SEC - tau_a)
            mu = par_out["desks"][a["desk"]].get("mu", 2.1)
            sig = par_out["desks"][a["desk"]].get("sig", 0.45)
            z0 = (np.log(c_thr) - mu) / sig
            # E[exp(Y) | Y > ln(c)] = exp(mu + 0.5*sig^2) * Phi(sig - z0) / Phi(-z0)
            num = float(_norm_cdf(sig - z0))
            den = max(1e-9, float(_norm_sf(z0)))
            pred_h = float(np.exp(mu + 0.5 * sig * sig) * (num / den))
            atp_errs.append((pred_h - a["atp_human"]) ** 2)
    f1_sec = float(np.sqrt(np.mean(atp_errs)))
    return c1_out, par_out, f1_sec


def fit_s1_shortcuts(data):
    """Shortcuts & over-corrections for S1."""
    out = {}
    mean_gw = {rec["gw"]: float(np.mean(rec["lat_obs"])) for rec in data["d4_gw"]}

    def _f1_for(pred_fn):
        errs = [(pred_fn(a) - a["atp_human"]) ** 2 for a in data["atp"]]
        return float(np.sqrt(np.mean(errs)))

    # 1. Direct: raw_ack > 15s (inflates MEL-EAST/MEL-WEST, drops BEND-LIN to 0.0 because capped at 12s!)
    c1_dir = {d: DESK_PARAMS[d]["s1_alarms_per_1k"] * float(np.mean(data["s1"][d]["rec_ack"] > SLA_SEC)) for d in DESKS}
    out["direct"] = (c1_dir, _f1_for(lambda a: a["rec_ack"]))

    # 2. Rigorous Standard: subtract flat mean gateway latency per gateway (ignores convex burst tail & 12s truncation!)
    c1_flat = {}
    for d in DESKS:
        sd = data["s1"][d]
        taus = np.array([mean_gw[int(g)] for g in sd["gw"]])
        c1_flat[d] = DESK_PARAMS[d]["s1_alarms_per_1k"] * float(np.mean((sd["rec_ack"] - taus) > SLA_SEC))
    out["flat_mean_gw"] = (c1_flat, _f1_for(lambda a: max(0.25, a["rec_ack"] - mean_gw[a["gw"]])))

    # 3. One-Fact Shortcut (OFS_S1): told about gateway latency & 12s auto-suppress, subtracts flat mean latency
    # and treats 100% of AUTO_SUPPRESS rows as > 15s overruns (ignoring 12s-to-15s non-breach mass -> massively overstates BEND-LIN & leaves metro wrong!)
    c1_ofs = {}
    for d in DESKS:
        sd = data["s1"][d]
        taus = np.array([mean_gw[int(g)] for g in sd["gw"]])
        c1_ofs[d] = DESK_PARAMS[d]["s1_alarms_per_1k"] * float(np.mean(((sd["rec_ack"] - taus) > SLA_SEC) | (sd["is_sup"] == 1)))
    out["ofs_all_suppress"] = (c1_ofs, _f1_for(lambda a: 18.0 if a["is_sup"] else max(0.25, a["rec_ack"] - mean_gw[a["gw"]])))

    # 4. Over-correction (sides.over): assume all desks suffer worst-case BEND-LIN 12s truncation & zero burst subtraction
    c1_over = {d: DESK_PARAMS[d]["s1_alarms_per_1k"] * float(np.mean(data["s1"][d]["rec_ack"] >= 11.5)) for d in DESKS}
    out["over"] = (c1_over, _f1_for(lambda a: a["rec_ack"] * 1.45))

    return out


# =============================================================================
# S2 BLIND ESTIMATORS: Varying-Pairing Amalgamated Night-Console Joint Intensity
# =============================================================================
def fit_s2_golden(data, loss="poisson", include_kappa=True, trim_top=0.0, attribution="proportional"):
    """Blindly identify each desk's marginal night intensity lambda_d and super-additive cognitive
    load parameter kappa strictly from console-level night pools (D1) + varying pairings (D3) + train counts (D5/D6).
    """
    ns = data["s2_night"]
    n_rows = len(ns)
    M = np.zeros((n_rows, len(DESKS)), dtype=float)
    y = np.zeros(n_rows, dtype=float)
    tot_m = np.zeros(n_rows, dtype=float)
    for i, r in enumerate(ns):
        for d, mv in r["trains"].items():
            M[i, DESKS.index(d)] = mv
        y[i] = r["y_pool"]
        tot_m[i] = r["tot_trains"]

    if trim_top > 0.0:
        cap = np.quantile(y, 1.0 - trim_top)
        keep = y <= cap
        M_f, y_f, tm_f = M[keep], y[keep], tot_m[keep]
    else:
        M_f, y_f, tm_f = M, y, tot_m

    if loss == "poisson":
        def nll(par):
            lam = np.exp(par[:len(DESKS)])
            kap = float(np.exp(par[len(DESKS)])) if include_kappa else 0.0
            ml = M_f @ lam
            fac = (1.0 + kap * tm_f) / S2_SCALE_DIV
            mu = np.maximum(1e-6, ml * fac)
            val = float(np.sum(mu - y_f * np.log(mu)))
            w = 1.0 - y_f / mu
            g_lam = ((w * fac)[:, None] * M_f).sum(axis=0) * lam
            if include_kappa:
                g_kap = float(np.sum(w * ml * (kap * tm_f / S2_SCALE_DIV)))
                return val, np.append(g_lam, g_kap)
            return val, g_lam
        x0 = np.array([-0.7] * len(DESKS) + ([-3.0] if include_kappa else []))
        sol = minimize(nll, x0=x0, jac=True, method="BFGS")
        lam_hat = np.exp(sol.x[:len(DESKS)])
        kap_hat = float(np.exp(sol.x[len(DESKS)])) if include_kappa else 0.0
    elif loss == "negbin":
        from scipy.special import gammaln
        def nll_nb(par):
            lam = np.exp(par[:len(DESKS)])
            kap = float(np.exp(par[len(DESKS)])) if include_kappa else 0.0
            r_nb = float(np.exp(par[-1]))
            mu = np.maximum(1e-6, (M_f @ lam) * (1.0 + kap * tm_f) / S2_SCALE_DIV)
            ll = gammaln(y_f + r_nb) - gammaln(r_nb) + r_nb * np.log(r_nb / (r_nb + mu)) + y_f * np.log(mu / (r_nb + mu))
            return -float(np.sum(ll))
        x0 = np.array([-0.7] * len(DESKS) + ([-3.0] if include_kappa else []) + [np.log(25.0)])
        sol = minimize(nll_nb, x0=x0, method="BFGS")
        lam_hat = np.exp(sol.x[:len(DESKS)])
        kap_hat = float(np.exp(sol.x[len(DESKS)])) if include_kappa else 0.0
    else:  # nonlinear OLS / 2-step fixed-weight IRLS / Huber / soft_l1 / arctan (unbiased count mean!)
        def res_ols(par):
            lam = par[:len(DESKS)]
            kap = par[len(DESKS)] if include_kappa else 0.0
            mu = (M_f @ lam) * (1.0 + kap * tm_f) / S2_SCALE_DIV
            return mu - y_f
        x0 = np.array([0.5] * len(DESKS) + ([0.05] if include_kappa else []))
        lb = np.array([0.02] * len(DESKS) + ([0.0] if include_kappa else []))
        ub = np.array([6.0] * len(DESKS) + ([0.35] if include_kappa else []))
        sol0 = least_squares(res_ols, x0=x0, bounds=(lb, ub), loss="linear")
        if loss == "linear":
            # 2-step fixed-weight Poisson IRLS using frozen Stage-1 weights w = 1/sqrt(mu_hat0)
            mu0 = np.maximum(0.5, (M_f @ sol0.x[:len(DESKS)]) * (1.0 + (sol0.x[len(DESKS)] if include_kappa else 0.0) * tm_f) / S2_SCALE_DIV)
            w_fix = 1.0 / np.sqrt(mu0)
            sol = least_squares(lambda par: w_fix * res_ols(par), x0=sol0.x, bounds=(lb, ub), loss="linear")
        else:
            sol = least_squares(res_ols, x0=sol0.x, bounds=(lb, ub), loss=loss, f_scale=2.5)
        lam_hat = sol.x[:len(DESKS)]
        kap_hat = float(sol.x[len(DESKS)]) if include_kappa else 0.0

    # Falsification F2: RMSE on held-out 3-desk & BALL-COR amalgamation shifts
    pred_all = (M @ lam_hat) * (1.0 + kap_hat * tot_m) / S2_SCALE_DIV
    by_tpl = {}
    for i, r in enumerate(ns):
        if len(r["desks"]) == 3 or "BALL-COR" in r["desks"]:
            key = r["desks"]
            by_tpl.setdefault(key, [[], []])
            by_tpl[key][0].append(pred_all[i])
            by_tpl[key][1].append(y[i])
    f2_rmse = float(np.sqrt(np.mean([(np.mean(v[0]) - np.mean(v[1])) ** 2 for v in by_tpl.values()])))

    c2_out = {}
    for idx_d, d in enumerate(DESKS):
        dp = DESK_PARAMS[d]
        partner = dp["s2_partner"]
        idx_p = DESKS.index(partner)
        m_d = dp["s2_night_trains_per_shift"]
        m_p = DESK_PARAMS[partner]["s2_night_trains_per_shift"]
        if attribution == "shapley":
            mu_d_alone = float(lam_hat[idx_d] * m_d * (1.0 + kap_hat * m_d) / S2_SCALE_DIV)
            mu_p_alone = float(lam_hat[idx_p] * m_p * (1.0 + kap_hat * m_p) / S2_SCALE_DIV)
            mu_pool = float((lam_hat[idx_d] * m_d + lam_hat[idx_p] * m_p) * (1.0 + kap_hat * (m_d + m_p)) / S2_SCALE_DIV)
            ov_block = 0.5 * (mu_d_alone + mu_pool - mu_p_alone)
        else:
            ov_block = float(lam_hat[idx_d] * m_d * (1.0 + kap_hat * (m_d + m_p)) / S2_SCALE_DIV)
        c2_out[d] = (ov_block * dp["s2_2027_blocks"]) / dp["hours_2027_k"]

    return c2_out, {"lam_hat": [float(v) for v in lam_hat], "kappa_hat": kap_hat}, f2_rmse


def fit_s2_shortcuts(data):
    """Shortcuts & over-corrections for S2."""
    ns = data["s2_night"]
    out = {}

    def _f2_tpl(pred_shift_fn):
        by_tpl = {}
        for r in ns:
            if len(r["desks"]) == 3 or "BALL-COR" in r["desks"]:
                by_tpl.setdefault(r["desks"], [[], []])
                by_tpl[r["desks"]][0].append(pred_shift_fn(r))
                by_tpl[r["desks"]][1].append(r["y_pool"])
        return float(np.sqrt(np.mean([(np.mean(v[0]) - np.mean(v[1])) ** 2 for v in by_tpl.values()])))

    # 1. Direct: ignore shared console pools (or credit only home-desk first-listed -> misses amalgamated burden!)
    c2_dir = {}
    for d in DESKS:
        dp = DESK_PARAMS[d]
        hom = [r["y_pool"] for r in ns if r["desks"][0] == d]
        avg_h = float(np.mean(hom)) * 0.25 if hom else 0.35
        c2_dir[d] = (avg_h * dp["s2_2027_blocks"]) / dp["hours_2027_k"]
    out["direct"] = (c2_dir, _f2_tpl(lambda r: 0.45))

    # 2. Rigorous Standard: Equal split (1/|S_t|) of each amalgamated night console's overruns across paired desks
    eq_acc = {d: [] for d in DESKS}
    for r in ns:
        k = len(r["desks"])
        for d in r["desks"]:
            eq_acc[d].append(r["y_pool"] / k)
    eq_rate = {d: float(np.mean(eq_acc[d])) for d in DESKS}
    c2_eq = {d: (eq_rate[d] * DESK_PARAMS[d]["s2_2027_blocks"]) / DESK_PARAMS[d]["hours_2027_k"] for d in DESKS}
    mean_per_desk = float(np.mean([r["y_pool"] / len(r["desks"]) for r in ns]))
    out["equal_split"] = (c2_eq, _f2_tpl(lambda r: mean_per_desk * len(r["desks"])))

    # 3. One-Fact Shortcut (OFS_S2): Proportional train-count split (allocates pool by M_d / tot_M assuming identical lam_d & kappa=0!)
    tot_y = sum(r["y_pool"] for r in ns)
    tot_tr = sum(r["tot_trains"] for r in ns)
    pool_per_train = tot_y / tot_tr
    c2_ofs = {}
    for d in DESKS:
        dp = DESK_PARAMS[d]
        c2_ofs[d] = (pool_per_train * dp["s2_night_trains_per_shift"] * dp["s2_2027_blocks"]) / dp["hours_2027_k"]
    out["ofs_prop_trains"] = (c2_ofs, _f2_tpl(lambda r: pool_per_train * r["tot_trains"]))

    # 4. Over-correction (sides.over): Double-count full joint console overrun pool onto EVERY constituent desk
    full_acc = {d: [] for d in DESKS}
    for r in ns:
        for d in r["desks"]:
            full_acc[d].append(r["y_pool"])
    c2_over = {d: (float(np.mean(full_acc[d])) * DESK_PARAMS[d]["s2_2027_blocks"]) / DESK_PARAMS[d]["hours_2027_k"] for d in DESKS}
    out["over"] = (c2_over, _f2_tpl(lambda r: sum(float(np.mean(full_acc[d])) for d in r["desks"])))

    return out


# =============================================================================
# S3 BLIND ESTIMATORS: Asymmetric Circadian Rotation & Handover-Churn Model
# =============================================================================
def fit_s3_golden(data, model="logit", pooled_sens=False, include_len=True, include_inter=True, l2_reg=0.0):
    """Blindly fit asymmetric backward-vs-forward rotation & cross-desk swap handover hazard on D2+D1."""
    c3_out = {}
    par_out = {}
    f3_errs = []

    if pooled_sens:
        rows_X, rows_y = [], []
        for i_d, d in enumerate(DESKS):
            sd = data["s3"][d]
            n = len(sd["y_ov"])
            dfes = np.zeros((n, len(DESKS)))
            dfes[:, i_d] = 1.0
            feats = [dfes, sd["is_back"][:, None], sd["is_swap"][:, None]]
            if include_inter:
                feats.append((sd["is_back"] * sd["is_swap"])[:, None])
            if include_len:
                feats.append((sd["shift_len_hr"] - 8.0)[:, None])
            rows_X.append(np.hstack(feats))
            rows_y.append(sd["y_ov"].astype(float))
        X = np.vstack(rows_X)
        y = np.concatenate(rows_y)
        if model == "lpm":
            beta, *_ = np.linalg.lstsq(X, y, rcond=None)
            def _pred(Xm):
                return np.clip(Xm @ beta, 0.001, 0.8)
        else:
            def nll_p(b):
                z = np.clip(X @ b, -15.0, 15.0)
                p = 1.0 / (1.0 + np.exp(-z))
                return float(np.sum(np.logaddexp(0.0, z) - y * z)), X.T @ (p - y)
            sol = minimize(nll_p, x0=np.zeros(X.shape[1]), jac=True, method="BFGS")
            beta = sol.x
            def _pred(Xm):
                return 1.0 / (1.0 + np.exp(-np.clip(Xm @ beta, -15.0, 15.0)))
        for i_d, d in enumerate(DESKS):
            dp = DESK_PARAMS[d]
            sd = data["s3"][d]
            b27, sw27 = dp["s3_back_share_27"], dp["s3_swap_share_27"]
            cells = [((1 - b27) * (1 - sw27), 0, 0), ((1 - b27) * sw27, 0, 1), (b27 * (1 - sw27), 1, 0), (b27 * sw27, 1, 1)]
            p27 = 0.0
            for wt, bv, sv in cells:
                xv = np.zeros((1, X.shape[1]))
                xv[0, i_d] = 1.0
                col = len(DESKS)
                xv[0, col] = bv
                xv[0, col + 1] = sv
                col += 2
                if include_inter:
                    xv[0, col] = bv * sv
                    col += 1
                if include_len:
                    xv[0, col] = 0.55
                p27 += wt * float(_pred(xv)[0])
            c3_out[d] = dp["s3_base_trans"] * p27
            m_bs = (sd["is_back"] == 1) & (sd["is_swap"] == 1)
            xv_bs = np.zeros((1, X.shape[1]))
            xv_bs[0, i_d] = 1.0
            col = len(DESKS)
            xv_bs[0, col] = 1.0
            xv_bs[0, col + 1] = 1.0
            col += 2
            if include_inter:
                xv_bs[0, col] = 1.0
                col += 1
            if include_len:
                xv_bs[0, col] = float(np.mean(sd["shift_len_hr"][m_bs] - 8.0))
            f3_errs.append((100.0 * (float(_pred(xv_bs)[0]) - float(np.mean(sd["y_ov"][m_bs])))) ** 2)
        par_out["pooled_beta"] = [float(v) for v in beta]
    else:
        inv_rt2pi = 1.0 / np.sqrt(2.0 * np.pi)
        for d in DESKS:
            dp = DESK_PARAMS[d]
            sd = data["s3"][d]
            b = sd["is_back"].astype(float)
            sw = sd["is_swap"].astype(float)
            sl = sd["shift_len_hr"] - 8.0
            y = sd["y_ov"].astype(float)
            cols = [np.ones(len(y)), b, sw]
            if include_inter:
                cols.append(b * sw)
            if include_len:
                cols.append(sl)
            X = np.column_stack(cols)
            if model == "lpm":
                beta, *_ = np.linalg.lstsq(X, y, rcond=None)
                def _pr(Xm, bb=beta):
                    return np.clip(Xm @ bb, 0.001, 0.8)
            elif model == "probit":
                def nll_pr(bb):
                    z = np.clip(X @ bb, -6.0, 6.0)
                    p = np.clip(_norm_cdf(z), 1e-9, 1.0 - 1e-9)
                    pdf = inv_rt2pi * np.exp(-0.5 * z * z)
                    val = -float(np.sum(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))
                    g = -X.T @ ((y / p - (1.0 - y) / (1.0 - p)) * pdf)
                    return val, g
                x0_pr = np.array([-2.2, 0.6, 0.3] + ([0.3] if include_inter else []) + ([0.05] if include_len else []))
                sol = minimize(nll_pr, x0=x0_pr, jac=True, method="BFGS")
                beta = sol.x
                def _pr(Xm, bb=beta):
                    return _norm_cdf(np.clip(Xm @ bb, -6.0, 6.0))
            elif model == "cloglog":
                def nll_cll(bb):
                    z = np.clip(X @ bb, -12.0, 2.5)
                    ez = np.exp(z)
                    p = np.clip(1.0 - np.exp(-ez), 1e-12, 1.0 - 1e-12)
                    val = -float(np.sum(y * np.log(p) + (1.0 - y) * (-ez)))
                    dp_dz = ez * (1.0 - p)
                    g = -X.T @ ((y / p) * dp_dz - (1.0 - y) * ez)
                    return val, g
                x0_cl = np.array([-4.0, 1.2, 0.8] + ([0.4] if include_inter else []) + ([0.05] if include_len else []))
                sol = minimize(nll_cll, x0=x0_cl, jac=True, method="BFGS")
                beta = sol.x
                def _pr(Xm, bb=beta):
                    return 1.0 - np.exp(-np.exp(np.clip(Xm @ bb, -12.0, 2.5)))
            else:  # logit MLE (default, optional L2 ridge penalty on non-intercept slopes)
                def nll_lg(bb):
                    z = np.clip(X @ bb, -15.0, 15.0)
                    p = 1.0 / (1.0 + np.exp(-z))
                    val = float(np.sum(np.logaddexp(0.0, z) - y * z))
                    g = X.T @ (p - y)
                    if l2_reg > 0.0:
                        val += 0.5 * l2_reg * float(np.sum(bb[1:] ** 2))
                        g[1:] += l2_reg * bb[1:]
                    return val, g
                x0_lg = np.array([-4.0, 1.5, 0.8] + ([0.5] if include_inter else []) + ([0.1] if include_len else []))
                sol = minimize(nll_lg, x0=x0_lg, jac=True, method="BFGS")
                beta = sol.x
                def _pr(Xm, bb=beta):
                    return 1.0 / (1.0 + np.exp(-np.clip(Xm @ bb, -15.0, 15.0)))

            b27, sw27 = dp["s3_back_share_27"], dp["s3_swap_share_27"]
            cells = [((1 - b27) * (1 - sw27), 0, 0), ((1 - b27) * sw27, 0, 1), (b27 * (1 - sw27), 1, 0), (b27 * sw27, 1, 1)]
            p27 = 0.0
            for wt, bv, sv in cells:
                xv = np.array([[1.0, bv, sv] + ([bv * sv] if include_inter else []) + ([0.55] if include_len else [])])
                p27 += wt * float(_pr(xv)[0])
            c3_out[d] = dp["s3_base_trans"] * p27
            par_out[d] = [float(v) for v in beta]

            for bv, sv in ((0, 0), (0, 1), (1, 0), (1, 1)):
                m_c = (sd["is_back"] == bv) & (sd["is_swap"] == sv)
                if np.sum(m_c) >= 15:
                    xv = np.array([[1.0, bv, sv] + ([bv * sv] if include_inter else []) + ([float(np.mean(sl[m_c]))] if include_len else [])])
                    f3_errs.append((100.0 * (float(_pr(xv)[0]) - float(np.mean(y[m_c])))) ** 2)

    f3_pp = float(np.sqrt(np.mean(f3_errs)))
    return c3_out, par_out, f3_pp


def fit_s3_shortcuts(data):
    """Shortcuts & over-corrections for S3."""
    out = {}

    def _f3_for(pred_cell_fn):
        errs = []
        for d in DESKS:
            sd = data["s3"][d]
            for bv, sv in ((0, 0), (0, 1), (1, 0), (1, 1)):
                m_c = (sd["is_back"] == bv) & (sd["is_swap"] == sv)
                if np.sum(m_c) >= 15:
                    errs.append((100.0 * (pred_cell_fn(d, bv, sv) - float(np.mean(sd["y_ov"][m_c])))) ** 2)
        return float(np.sqrt(np.mean(errs)))

    # 1. Direct: Carry 2026 static average transition overrun rate flat into 2027 (ignores 2027 rotation & swap surge!)
    mean_26 = {d: float(np.mean(data["s3"][d]["y_ov"])) for d in DESKS}
    c3_dir = {d: DESK_PARAMS[d]["s3_base_trans"] * mean_26[d] for d in DESKS}
    out["direct"] = (c3_dir, _f3_for(lambda d, bv, sv: mean_26[d]))

    # 2. Rigorous Standard: Regression on shift_len_hr only (static hours stock, ignoring backward rotation & swap churn!)
    c3_hr = {}
    hr_fn_map = {}
    for d in DESKS:
        sd = data["s3"][d]
        X = np.column_stack([np.ones(len(sd["y_ov"])), sd["shift_len_hr"] - 8.0])
        beta, *_ = np.linalg.lstsq(X, sd["y_ov"].astype(float), rcond=None)
        p27 = float(np.clip(beta[0] + beta[1] * 0.55, 0.001, 0.8))
        c3_hr[d] = DESK_PARAMS[d]["s3_base_trans"] * p27
        hr_fn_map[d] = p27
    out["hours_only"] = (c3_hr, _f3_for(lambda d, bv, sv: hr_fn_map[d]))

    # 3. One-Fact Shortcut (OFS_S3): Additive main-effect-only model on backward share alone (ignores swap churn & back*swap synergy!)
    c3_ofs = {}
    ofs_b = {}
    for d in DESKS:
        dp = DESK_PARAMS[d]
        sd = data["s3"][d]
        X = np.column_stack([np.ones(len(sd["y_ov"])), sd["is_back"].astype(float)])
        beta, *_ = np.linalg.lstsq(X, sd["y_ov"].astype(float), rcond=None)
        ofs_b[d] = beta
        p27 = float(np.clip(beta[0] + beta[1] * dp["s3_back_share_27"], 0.001, 0.8))
        c3_ofs[d] = dp["s3_base_trans"] * p27
    out["ofs_back_only"] = (c3_ofs, _f3_for(lambda d, bv, sv: float(np.clip(ofs_b[d][0] + ofs_b[d][1] * bv, 0.001, 0.8))))

    # 4. Over-correction (sides.over): Apply worst-case backward+swap peak hazard to ALL shift transitions
    p_bs = {d: float(np.mean(data["s3"][d]["y_ov"][(data["s3"][d]["is_back"] == 1) & (data["s3"][d]["is_swap"] == 1)])) for d in DESKS}
    c3_over = {d: DESK_PARAMS[d]["s3_base_trans"] * p_bs[d] for d in DESKS}
    out["over"] = (c3_over, _f3_for(lambda d, bv, sv: p_bs[d]))

    return out


# =============================================================================
# ASSEMBLY & v4-HARDENED CORELIB SPEC
# =============================================================================
def assemble(c1, c2, c3):
    """Exact physical conservation identity: Total Overrun Rate = C1 + C2 + C3 (per 1,000 active hrs)."""
    members = {d: float(c1[d] + c2[d] + c3[d]) for d in DESKS}
    hrs = {d: DESK_PARAMS[d]["hours_2027_k"] for d in DESKS}
    tot_hrs = sum(hrs.values())
    w = {d: hrs[d] / tot_hrs for d in DESKS}

    c1_net = float(sum(w[d] * c1[d] for d in DESKS))
    c2_net = float(sum(w[d] * c2[d] for d in DESKS))
    c3_net = float(sum(w[d] * c3[d] for d in DESKS))
    net_rate = float(sum(w[d] * members[d] for d in DESKS))
    tot_overruns_2027 = float(sum(members[d] * hrs[d] for d in DESKS))
    split_desks = [d for d in DESKS if members[d] >= TIER_LINES[1]]
    split_mean = float(np.mean([members[d] for d in ("BEND-LIN", "BALL-COR", "GIPP-REG")]))
    split_overruns = float(sum(members[d] * hrs[d] for d in ("BEND-LIN", "BALL-COR", "GIPP-REG")))

    figs = {
        "C1_bendigo_single_desk_rate": float(c1["BEND-LIN"]),
        "C1_mel_east_single_desk_rate": float(c1["MEL-EAST"]),
        "C1_mel_west_single_desk_rate": float(c1["MEL-WEST"]),
        "C1_geelong_single_desk_rate": float(c1["GEEL-COR"]),
        "C2_ballarat_night_amalg_rate": float(c2["BALL-COR"]),
        "C2_mel_west_night_amalg_rate": float(c2["MEL-WEST"]),
        "C2_bendigo_night_amalg_rate": float(c2["BEND-LIN"]),
        "C3_gippsland_rotation_rate": float(c3["GIPP-REG"]),
        "C3_bendigo_rotation_rate": float(c3["BEND-LIN"]),
        "C3_ballarat_rotation_rate": float(c3["BALL-COR"]),
        "A_network_overrun_rate": net_rate,
        "A_total_annual_overruns": tot_overruns_2027,
        "A_split_cohort_mean": split_mean,
        "A_split_cohort_overruns": split_overruns,
    }
    for d in DESKS:
        figs[f"A_{d.replace('-', '_')}"] = members[d]
    return members, figs


def run_variant_battery(data, return_cartesian=False):
    """26 estimand-faithful blind variants across S1, S2, S3 (including Shapley S2, additive GLMs, and Ridge S3)."""
    c1_base, _, _ = fit_s1_golden(data, loss="linear", gw_form="mm1", tail_family="lognormal")
    c1_hub, _, _ = fit_s1_golden(data, loss="huber", gw_form="mm1", tail_family="lognormal")
    c1_soft, _, _ = fit_s1_golden(data, loss="soft_l1", gw_form="mm1", tail_family="lognormal")
    c1_poly, _, _ = fit_s1_golden(data, loss="linear", gw_form="mm1_pow", tail_family="lognormal")
    c1_exp, _, _ = fit_s1_golden(data, loss="linear", gw_form="exp", tail_family="lognormal")
    c1_ll, _, _ = fit_s1_golden(data, loss="linear", gw_form="mm1", tail_family="loglogistic")
    c1_lnp, _, _ = fit_s1_golden(data, loss="linear", gw_form="mm1", tail_family="lognormal_param")
    c1_atp, _, _ = fit_s1_golden(data, loss="linear", gw_form="mm1", tail_family="lognormal", use_atp_prior=True)

    c2_pois, _, _ = fit_s2_golden(data, loss="poisson", include_kappa=True)
    c2_nb, _, _ = fit_s2_golden(data, loss="negbin", include_kappa=True)
    c2_ols, _, _ = fit_s2_golden(data, loss="linear", include_kappa=True)
    c2_hub, _, _ = fit_s2_golden(data, loss="huber", include_kappa=True)
    c2_soft, _, _ = fit_s2_golden(data, loss="soft_l1", include_kappa=True)
    c2_arc, _, _ = fit_s2_golden(data, loss="arctan", include_kappa=True)
    c2_shap, _, _ = fit_s2_golden(data, loss="poisson", include_kappa=True, attribution="shapley")

    c3_lg, _, _ = fit_s3_golden(data, model="logit", pooled_sens=False, include_len=True)
    c3_pr, _, _ = fit_s3_golden(data, model="probit", pooled_sens=False, include_len=True)
    c3_lpm, _, _ = fit_s3_golden(data, model="lpm", pooled_sens=False, include_len=True)
    c3_cll, _, _ = fit_s3_golden(data, model="cloglog", pooled_sens=False, include_len=True)
    c3_nolen, _, _ = fit_s3_golden(data, model="logit", pooled_sens=False, include_len=False)
    c3_pool, _, _ = fit_s3_golden(data, model="logit", pooled_sens=True, include_len=True)
    c3_add_lg, _, _ = fit_s3_golden(data, model="logit", pooled_sens=False, include_len=True, include_inter=False)
    c3_add_cll, _, _ = fit_s3_golden(data, model="cloglog", pooled_sens=False, include_len=True, include_inter=False)
    c3_ridge, _, _ = fit_s3_golden(data, model="logit", pooled_sens=False, include_len=True, include_inter=True, l2_reg=1.0)

    combos = [
        ("V01_base", c1_base, c2_pois, c3_lg),
        ("V02_s1_huber_gw", c1_hub, c2_pois, c3_lg),
        ("V03_s1_softl1_gw", c1_soft, c2_pois, c3_lg),
        ("V04_s1_poly2_gw", c1_poly, c2_pois, c3_lg),
        ("V05_s1_exp_gw", c1_exp, c2_pois, c3_lg),
        ("V06_s1_loglog_tail", c1_ll, c2_pois, c3_lg),
        ("V07_s1_ln_param", c1_lnp, c2_pois, c3_lg),
        ("V08_s1_atp_blend", c1_atp, c2_pois, c3_lg),
        ("V09_s2_negbin", c1_base, c2_nb, c3_lg),
        ("V10_s2_wls", c1_base, c2_ols, c3_lg),
        ("V11_s2_huber", c1_base, c2_hub, c3_lg),
        ("V12_s2_softl1", c1_base, c2_soft, c3_lg),
        ("V13_s2_arctan", c1_base, c2_arc, c3_lg),
        ("V14_s2_shapley", c1_base, c2_shap, c3_lg),
        ("V15_s3_probit", c1_base, c2_pois, c3_pr),
        ("V16_s3_lpm", c1_base, c2_pois, c3_lpm),
        ("V17_s3_cloglog", c1_base, c2_pois, c3_cll),
        ("V18_s3_nolen", c1_base, c2_pois, c3_nolen),
        ("V19_s3_pooled_fe", c1_base, c2_pois, c3_pool),
        ("V20_s3_add_logit", c1_base, c2_pois, c3_add_lg),
        ("V21_s3_add_cloglog", c1_base, c2_pois, c3_add_cll),
        ("V22_s3_ridge", c1_base, c2_pois, c3_ridge),
        ("V23_joint_a", c1_hub, c2_nb, c3_pr),
        ("V24_joint_b", c1_poly, c2_shap, c3_add_lg),
        ("V25_joint_c", c1_atp, c2_ols, c3_ridge),
        ("V26_joint_d", c1_soft, c2_arc, c3_add_cll),
    ]
    out = {}
    for name, a1, a2, a3 in combos:
        m, f = assemble(a1, a2, a3)
        out[name] = {"vals": m, "figs": f}
    if not return_cartesian:
        return out
    s1_pool = [c1_base, c1_hub, c1_soft, c1_poly, c1_exp, c1_ll, c1_lnp, c1_atp]
    s2_pool = [c2_pois, c2_nb, c2_ols, c2_hub, c2_soft, c2_arc, c2_shap]
    s3_pool = [c3_lg, c3_pr, c3_lpm, c3_cll, c3_nolen, c3_pool, c3_add_lg, c3_add_cll, c3_ridge]
    cart = [assemble(a1, a2, a3) for a1 in s1_pool for a2 in s2_pool for a3 in s3_pool]
    return out, cart


def build_spec():
    data = simulate_world(SEED)
    tc1, tc2, tc3 = true_components(data)
    truth_vals, _ = assemble(tc1, tc2, tc3)

    c1_g, _, f1_g = fit_s1_golden(data)
    c2_g, _, f2_g = fit_s2_golden(data)
    c3_g, _, f3_g = fit_s3_golden(data)
    gold_vals, gold_figs = assemble(c1_g, c2_g, c3_g)

    s1_sc = fit_s1_shortcuts(data)
    s2_sc = fit_s2_shortcuts(data)
    s3_sc = fit_s3_shortcuts(data)

    c1_dir, f1_dir = s1_sc["direct"]
    c1_flt, f1_flt = s1_sc["flat_mean_gw"]
    c1_ofs, f1_ofs = s1_sc["ofs_all_suppress"]
    c1_ovr, f1_ovr = s1_sc["over"]

    c2_dir, f2_dir = s2_sc["direct"]
    c2_eq, f2_eq = s2_sc["equal_split"]
    c2_ofs, f2_ofs = s2_sc["ofs_prop_trains"]
    c2_ovr, f2_ovr = s2_sc["over"]

    c3_dir, f3_dir = s3_sc["direct"]
    c3_hr, f3_hr = s3_sc["hours_only"]
    c3_ofs, f3_ofs = s3_sc["ofs_back_only"]
    c3_ovr, f3_ovr = s3_sc["over"]

    variants = run_variant_battery(data)
    v_list = list(variants.values())

    # 8-point lattice keyed by LOST stumps (rigorous shortcuts: flat_mean_gw, equal_split, hours_only)
    lattice_keys = [
        ("none", 0, 0, 0), ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
        ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1),
    ]
    lattice_vals, lattice_figs = {}, {}
    for lk, l1, l2, l3 in lattice_keys:
        v, f = assemble(c1_flt if l1 else c1_g, c2_eq if l2 else c2_g, c3_hr if l3 else c3_g)
        lattice_vals[lk] = v
        lattice_figs[lk] = f

    direct_vals, direct_figs = assemble(c1_dir, c2_dir, c3_dir)
    rig_vals, rig_figs = lattice_vals["S1+S2+S3"], lattice_figs["S1+S2+S3"]

    ofs1_v, ofs1_f = assemble(c1_ofs, c2_g, c3_g)
    ofs2_v, ofs2_f = assemble(c1_g, c2_ofs, c3_g)
    ofs3_v, ofs3_f = assemble(c1_g, c2_g, c3_ofs)

    over1_v, _ = assemble(c1_ovr, c2_g, c3_g)
    over2_v, _ = assemble(c1_g, c2_ovr, c3_g)
    over3_v, _ = assemble(c1_g, c2_g, c3_ovr)

    # Run routes (cutoff, generous, hedge)
    rr_cut_v, rr_cut_f = assemble(c1_dir, c2_dir, c3_dir)
    rr_cut2_v, rr_cut2_f = assemble(c1_flt, c2_dir, c3_dir)
    rr_gen_v, rr_gen_f = assemble(c1_ovr, c2_ovr, c3_ovr)

    def _blend(a):
        return assemble(
            {d: a * c1_g[d] + (1.0 - a) * c1_flt[d] for d in DESKS},
            {d: a * c2_g[d] + (1.0 - a) * c2_eq[d] for d in DESKS},
            {d: a * c3_g[d] + (1.0 - a) * c3_hr[d] for d in DESKS},
        )

    rr_hdg_v, rr_hdg_f = _blend(0.35)
    rr_hdg50_v, rr_hdg50_f = _blend(0.50)
    rr_hdg20_v, rr_hdg20_f = _blend(0.20)

    def f_idx(f1, f2, f3):
        return float(np.mean([f1 / f1_g, f2 / f2_g, f3 / f3_g]))

    print(f"=== ag_task5 Core Diagnostic (Seed {SEED}) ===")
    print(f"{'Desk':10s} {'Truth':>6s} {'Gold':>6s} {'C1':>5s} {'C2':>5s} {'C3':>5s} | {'Dir':>6s} {'Rig':>6s} {'OFS1':>6s} {'OFS2':>6s} {'OFS3':>6s}")
    for d in DESKS:
        print(
            f"{d:10s} {truth_vals[d]:6.2f} {gold_vals[d]:6.2f} {c1_g[d]:5.2f} {c2_g[d]:5.2f} {c3_g[d]:5.2f} | "
            f"{direct_vals[d]:6.2f} {rig_vals[d]:6.2f} {ofs1_v[d]:6.2f} {ofs2_v[d]:6.2f} {ofs3_v[d]:6.2f}"
        )
    print(f"Falsification (golden): F1={f1_g:.3f}s ATP, F2={f2_g:.3f} pool, F3={f3_g:.3f}pp")
    print(f"  direct   : {f_idx(f1_dir, f2_dir, f3_dir):6.2f}x  (F1={f1_dir:.2f}, F2={f2_dir:.2f}, F3={f3_dir:.2f})")
    print(f"  rigorous : {f_idx(f1_flt, f2_eq, f3_hr):6.2f}x  (F1={f1_flt:.2f}, F2={f2_eq:.2f}, F3={f3_hr:.2f})")
    print(f"  over_all : {f_idx(f1_ovr, f2_ovr, f3_ovr):6.2f}x  (F1={f1_ovr:.2f}, F2={f2_ovr:.2f}, F3={f3_ovr:.2f})")

    members_spec = {}
    for d in DESKS:
        members_spec[d] = {
            "lines": list(TIER_LINES),
            "truth": truth_vals[d],
            "golden": gold_vals[d],
            "family": [v["vals"][d] for v in v_list],
            "routes": {"direct": direct_vals[d], "rigorous": rig_vals[d]},
        }

    stumps_spec = {
        "S1": {
            "axis": "against",
            "opens": "BEND-LIN",
            "said_out_loud": (
                "SCADA alarm timestamps mix nonlinear metro gateway burst-queue delay with a 12.0 s "
                "auto-suppress relay cap on GW-REG-WEST, requiring queue deconvolution from D4+D3 "
                "and right-censored tail reconstruction validated against D5 ATP logs."
            ),
            "steps_left": 4,
            "precedents": ["L22", "N03", "N13"],
            "sides": {"over": over1_v},
            "one_fact_shortcut": {
                "members": ofs1_v,
                "component": ofs1_f["C1_bendigo_single_desk_rate"],
                "figures": {
                    "C1_bendigo_single_desk_rate": ofs1_f["C1_bendigo_single_desk_rate"],
                    "C1_mel_east_single_desk_rate": ofs1_f["C1_mel_east_single_desk_rate"],
                    "C1_mel_west_single_desk_rate": ofs1_f["C1_mel_west_single_desk_rate"],
                    "C1_geelong_single_desk_rate": ofs1_f["C1_geelong_single_desk_rate"],
                },
            },
        },
        "S2": {
            "axis": "who",
            "opens": "BALL-COR",
            "said_out_loud": (
                "Night-shift alarms are logged at amalgamated multi-desk console level under super-additive "
                "joint cognitive load, requiring marginal intensity and joint-load inversion across week-varying "
                "desk pairings from D1+D2+D3+D5+D6."
            ),
            "steps_left": 4,
            "precedents": ["L46", "N18", "N03"],
            "sides": {"over": over2_v},
            "one_fact_shortcut": {
                "members": ofs2_v,
                "component": ofs2_f["C2_ballarat_night_amalg_rate"],
                "figures": {
                    "C2_ballarat_night_amalg_rate": ofs2_f["C2_ballarat_night_amalg_rate"],
                    "C2_mel_west_night_amalg_rate": ofs2_f["C2_mel_west_night_amalg_rate"],
                    "C2_bendigo_night_amalg_rate": ofs2_f["C2_bendigo_night_amalg_rate"],
                },
            },
        },
        "S3": {
            "axis": "when",
            "opens": "GIPP-REG",
            "said_out_loud": (
                "Handover overruns respond asymmetrically to backward circadian rotations, cross-desk swap cover, "
                "and their interaction, so 2027 roster evaluation requires chaining D2 longitudinal operator shifts "
                "to D1 alarms and projecting over D6 2027 timetable rotation mix."
            ),
            "steps_left": 4,
            "precedents": ["L09", "N32", "L44"],
            "sides": {"over": over3_v},
            "one_fact_shortcut": {
                "members": ofs3_v,
                "component": ofs3_f["C3_gippsland_rotation_rate"],
                "figures": {
                    "C3_gippsland_rotation_rate": ofs3_f["C3_gippsland_rotation_rate"],
                    "C3_bendigo_rotation_rate": ofs3_f["C3_bendigo_rotation_rate"],
                    "C3_ballarat_rotation_rate": ofs3_f["C3_ballarat_rotation_rate"],
                },
            },
        },
    }

    run_routes_spec = {
        "generous": rr_gen_v,
        "calibrated": {
            "none": (
                "No shipped file observes 2027 single-desk human overruns, 2027 amalgamated night pools, "
                "or 2027 timetable handover failures; forcing rests on native-unit 2026 falsification F1 to F3."
            )
        },
        "hedge": rr_hdg_v,
        "hedge:50_50": rr_hdg50_v,
        "hedge:20_80": rr_hdg20_v,
        "cutoff": rr_cut_v,
        "cutoff:std_ovr": rr_cut2_v,
    }

    def _nm(fid, step, sentence=None):
        return {
            "id": fid, "step": step, "sentence": sentence or fid,
            "golden": gold_figs[fid],
            "family": [v["figs"][fid] for v in v_list],
            "lattice": {lk: lattice_figs[lk][fid] for lk in lattice_figs},
            "routes": {
                "rigorous": rig_figs[fid],
                "generous": rr_gen_f[fid],
                "hedge": rr_hdg_f[fid],
                "hedge:50_50": rr_hdg50_f[fid],
                "hedge:20_80": rr_hdg20_f[fid],
                "cutoff": rr_cut_f[fid],
                "cutoff:std_ovr": rr_cut2_f[fid],
            },
        }

    steps_spec = {
        "Step1": {
            "title": "Steady single-desk SCADA burst-queue deconvolution and right-censored 12.0 s tail MLE",
            "stumps": ["S1"],
            "share": 25.0,
        },
        "Step2": {
            "title": "Varying-pairing amalgamated night-console joint cognitive-load inversion",
            "stumps": ["S2"],
            "share": 25.0,
        },
        "Step3": {
            "title": "Asymmetric backward circadian rotation and cross-desk swap handover hazard",
            "stumps": ["S3"],
            "share": 25.0,
        },
    }

    figures_spec = [
        _nm("C1_bendigo_single_desk_rate", "Step1"),
        _nm("C1_mel_east_single_desk_rate", "Step1"),
        _nm("C1_mel_west_single_desk_rate", "Step1"),
        _nm("C1_geelong_single_desk_rate", "Step1"),
        _nm("C2_ballarat_night_amalg_rate", "Step2"),
        _nm("C2_mel_west_night_amalg_rate", "Step2"),
        _nm("C2_bendigo_night_amalg_rate", "Step2"),
        _nm("C3_gippsland_rotation_rate", "Step3"),
        _nm("C3_bendigo_rotation_rate", "Step3"),
        _nm("C3_ballarat_rotation_rate", "Step3"),
    ]

    spec = {
        "task": "ag_task5",
        "rubric": "v6",
        "v4_hardened": True,
        "call": "lines",
        "members": members_spec,
        "stumps": stumps_spec,
        "steps": steps_spec,
        "lattice": lattice_vals,
        "falsification": {
            "check": (
                "Three native-unit 2026 falsification checks (zero 2027 target observed): "
                "F1 onboard locomotive ATP human latency RMSE (s); "
                "F2 3-desk & BALL-COR amalgamated night-console template RMSE (overruns/block); "
                "F3 4-cell rotation x swap handover overrun RMSE (pp)."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.0,
            "rivals": {
                "direct": f_idx(f1_dir, f2_dir, f3_dir),
                "rigorous": f_idx(f1_flt, f2_eq, f3_hr),
                "cutoff": f_idx(f1_dir, f2_dir, f3_dir),
                "over_all": f_idx(f1_ovr, f2_ovr, f3_ovr),
            },
        },
        "run_routes": run_routes_spec,
        "figures": figures_spec,
    }
    return spec, data


if __name__ == "__main__":
    spec, _ = build_spec()
    sys.exit(corelib.run(spec))
