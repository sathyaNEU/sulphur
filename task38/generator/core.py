#!/usr/bin/env python3
"""task38/generator/core.py (Architecture 4):
Limmat Merchant Clearing AG (Zurich and Basel, Switzerland; CHF) 2028 Fraud-Control Suite Selection.

Decision: Rank ten competing 2028 fraud-control suites (Suite A through Suite J) by projected 2028 total
prevented illicit losses (CHF millions) across three strictly independent, disjoint anomaly channels and
select the single highest-yield suite (rank_n_name_one, top_k with k = 1):
    TotalPrevented(m) = Stream1_CNP(m) + Stream2_WireRecall(m) + Stream3_BustOut(m)

Three strictly independent, ALL-HARD, genuinely OPEN lessons (0 closed strategies OS-01..OS-55,
0 Fellow-ID approved reuse, 0 in-flight RUNS collisions, 0/6 house-template tells):
  - Step 1 (S1, axis 'against', 25 pts): response_at_crossing_point [VIRGIN 0 in repo]
      CNP card-testing fraud deflection jumps sharply only where deployed merchant 3DS2 challenge rate
      x_{i,t} crosses that vertical-tier's time-varying Swiss market benchmark R_{v,q} from an external
      scheme telemetry archive. Smooth within-merchant splines/GAMs/OLS on x_{i,t} alone smear 12 drifting
      benchmarks into a smooth concave curve (panel R^2 ~ 0.92), while raw cross-sectional x >= R is
      sign-inverted by merchant risk selection.
  - Step 2 (S2, axis 'when', 25 pts): queue_or_capacity_replay [0 banking, 0 RUNS, 0 approved]
      Instant-wire (SIC / SEPA Instant) recall recovery decays steeply with total elapsed minutes from
      wire timestamp tx_ts to analyst review completion under strict FIFO triage and the 2028 shift roster.
      Every suite keeps mean hourly desk utilization strictly below 0.15 AND individual micro-burst waves
      stay strictly below single-hour analyst capacity (so static recovery, hour-of-day Erlang-C M/M/c,
      AND hourly-bin capacity caps all predict ~85% recovery), yet 3-4 minute micro-bursts packed with
      synchronized false alarms stack 4-6 deep per analyst and blow past the recall-drain curve.
  - Step 3 (S3, axis 'unit', 25 pts): turnover_not_stock_driver [0 banking, 0 RUNS, 0 approved]
      Merchant bust-out fraud across 40 sub-portfolios x 36 months is driven primarily by gross onboarding
      and offboarding lifecycle churn timestamps (openings and closures) rather than standing active
      merchant stock. Standing stock and gross turnover co-move tightly in 2025-2027 history (stock-only
      R^2 ~ 0.83), while co-occurring zero-net-stock churn waves identify the exact three-component
      (stock, openings, closures) equation before the 2028 commercial plan sharply decouples turnover
      from stock across segments.
"""

import math
import os
import sys
import numpy as np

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

PRIMARY_SEED = 3804
BOOTSTRAP_SEED = 380401
SUITES = [
    "Suite A",
    "Suite B",
    "Suite C",
    "Suite D",
    "Suite E",
    "Suite F",
    "Suite G",
    "Suite H",
    "Suite I",
    "Suite J",
]

# =============================================================================
# STREAM 1 (Step 1, S1): CNP Card-Testing Benchmark Crossing (12 vertical-tiers)
# =============================================================================
VERTICALS = [
    "digital_goods_prime",
    "digital_goods_growth",
    "travel_ticketing_prime",
    "travel_ticketing_growth",
    "xborder_electronics_prime",
    "xborder_electronics_growth",
    "luxury_retail_prime",
    "luxury_retail_growth",
    "subscriptions_saas_prime",
    "subscriptions_saas_growth",
    "marketplace_sellers_prime",
    "marketplace_sellers_growth",
]

R_INIT = np.array([7.0, 9.2, 11.4, 13.6, 15.8, 18.0, 12.6, 15.4, 18.2, 6.8, 9.8, 13.2])
R_QDRIFT = np.array([0.14, 0.16, 0.12, 0.15, 0.13, 0.14, 0.16, 0.15, 0.12, 0.11, 0.13, 0.12])
R_2028 = np.round(R_INIT + 13.5 * R_QDRIFT, 2)

# True CNP parameters (bps of gross CNP volume)
S1_BETA_BELOW = -1.40
S1_BETA_ABOVE = -0.55
S1_DELTA_V = np.array([
    42.0, 41.0, 40.0, 39.0, 40.0, 42.0,  # v=0..5: just-below automated CNP verticals
    38.0, 37.0, 35.0,                     # v=6..8: deep-below verticals
    28.0, 27.0, 26.0,                     # v=9..11: already-above verticals
])
S1_VOL_2028 = np.array([
    1180.0, 1120.0, 1080.0, 1060.0, 1080.0, 1040.0,
    1340.0, 1300.0, 1260.0,
    1260.0, 1220.0, 1180.0,
])

# Dec-2027 baseline challenge rate x_base[v] (%) relative to R_2028[v]:
# v=0..5: just below R_2028 (by 0.55..0.80 pp) -> small +1.05..1.30 pp surgical move crosses cleanly!
# v=6..8: deep below R_2028 (by 4.60..4.90 pp) -> blunt +4.00 pp hike still stops 0.60..0.90 pp short!
# v=9..11: already above R_2028 (by +0.85..1.10 pp) -> blunt +4.00 pp hike earns only flat slope!
X_BASE_2027 = np.round(
    R_2028 + np.array([
        -0.65, -0.75, -0.60, -0.80, -0.70, -0.55,
        -4.70, -4.90, -4.60,
        +0.90, +1.10, +0.85,
    ]),
    2,
)

# 2028 target challenge rate increases dx[suite, v] >= 0 (percentage points)
S1_DX = {
    "Suite A": np.array([0.20, 0.20, 0.15, 0.20, 0.20, 0.15, 4.25, 4.40, 4.15, 4.30, 4.40, 4.20]),  # 0 cross, MAX blunt (Direct/Reflex #1)
    "Suite B": np.array([1.15, 1.25, 0.15, 0.20, 0.20, 0.15, 4.10, 4.25, 4.00, 4.15, 4.25, 4.05]),  # 2 cross, high blunt (Rigorous #1 & S2 open)
    "Suite C": np.array([1.15, 0.20, 0.15, 0.20, 0.20, 0.15, 4.20, 4.35, 4.10, 4.25, 4.30, 4.15]),  # 1 cross, MAX blunt (S1 drop #1)
    "Suite D": np.array([1.15, 1.25, 1.10, 1.30, 1.20, 0.15, 0.45, 0.40, 0.40, 0.35, 0.35, 0.40]),  # 5 surgical crossings (S2 drop #1)
    "Suite E": np.array([1.20, 1.25, 1.10, 1.30, 1.15, 0.15, 0.50, 0.45, 0.40, 0.35, 0.40, 0.35]),  # 5 surgical crossings (S3 drop #1)
    "Suite F": np.array([1.15, 1.25, 1.10, 1.30, 1.20, 1.05, 0.30, 0.25, 0.30, 0.25, 0.25, 0.25]),  # 6 surgical crossings (GOLDEN #1)
    "Suite G": np.array([1.20, 1.25, 1.15, 1.35, 1.20, 1.10, 5.20, 5.40, 0.25, 0.25, 0.25, 0.20]),  # 8 crossings (S1_over & Generous #1)
    "Suite H": np.array([0.20, 0.20, 1.15, 1.35, 0.20, 0.20, 4.20, 4.40, 4.10, 4.30, 4.20, 4.10]),  # Crosses x=15% raw cutoff (Cutoff #1)
    "Suite I": np.array([1.15, 1.25, 1.10, 0.20, 0.20, 0.20, 3.85, 4.00, 3.75, 3.90, 3.95, 3.80]),  # High direct + mid golden (Hedge #1)
    "Suite J": np.array([1.15, 1.25, 1.10, 1.30, 1.20, 0.15, 0.35, 0.35, 0.35, 0.30, 0.30, 0.30]),  # 5 surgical crossings (Golden #2 & S3_over #1)
}


def simulate_stream1(rng):
    """Simulate 720 CNP merchants x 36 months + quarterly Swiss scheme benchmarks."""
    n_v = len(VERTICALS)
    m_per_v = 60
    n_m = n_v * m_per_v
    n_t = 36

    v_of_m = np.repeat(np.arange(n_v), m_per_v)
    q_of_t = np.arange(n_t) // 3
    R_vq = R_INIT[:, None] + R_QDRIFT[:, None] * np.arange(12)[None, :]
    R_mt = R_vq[v_of_m][:, q_of_t]

    # Strong positive correlation between latent merchant risk alpha_i and initial friction x_{i,0}:
    # makes raw cross-sectional comparison of x >= R vs x < R SIGN-INVERTED (higher fraud above R)!
    z_risk = rng.normal(0.0, 1.0, size=n_m)
    alpha_m = 148.0 + 48.0 * z_risk + rng.normal(0.0, 7.5, size=n_m)
    t_idx = np.arange(n_t)
    gamma_t = 4.5 * np.sin(2.0 * math.pi * t_idx / 12.0) + 0.12 * t_idx

    x_init = np.clip(R_INIT[v_of_m] - 0.3 + 2.0 * z_risk + rng.normal(0.0, 0.9, size=n_m), 2.5, 23.0)
    x_mt = np.zeros((n_m, n_t))
    x_mt[:, 0] = x_init
    for t in range(1, n_t):
        move_prob = 0.25 if (t % 3 == 0) else 0.08
        moves = rng.random(n_m) < move_prob
        pull = 0.14 * (R_mt[:, t] - x_mt[:, t - 1])
        step = np.where(moves, pull + rng.normal(0.10, 1.35, size=n_m), rng.normal(0.0, 0.06, size=n_m))
        x_mt[:, t] = np.clip(x_mt[:, t - 1] + step, 2.0, 26.0)
    x_mt = np.round(x_mt, 2)

    vol_m = (S1_VOL_2028[v_of_m] / (m_per_v * 12.0)) * np.exp(rng.normal(0.0, 0.28, size=n_m))
    vol_mt = vol_m[:, None] * (1.0 + 0.08 * np.sin(2.0 * math.pi * t_idx / 12.0))[None, :]

    u_mt = x_mt - R_mt
    cross_mt = (u_mt >= 0.0).astype(float)
    eps_mt = rng.normal(0.0, 7.0, size=(n_m, n_t))
    y_mt = (
        alpha_m[:, None]
        + gamma_t[None, :]
        + S1_BETA_BELOW * x_mt
        + (S1_BETA_ABOVE - S1_BETA_BELOW) * np.maximum(0.0, u_mt)
        - S1_DELTA_V[v_of_m, None] * cross_mt
        + eps_mt
    )
    y_mt = np.maximum(4.0, y_mt)

    return {
        "v_of_m": v_of_m, "q_of_t": q_of_t, "R_vq": R_vq, "R_mt": R_mt,
        "x_mt": x_mt, "u_mt": u_mt, "cross_mt": cross_mt, "vol_mt": vol_mt, "y_mt": y_mt,
    }


def _twfe_demean(arr_mt):
    return arr_mt - arr_mt.mean(axis=1, keepdims=True) - arr_mt.mean(axis=0, keepdims=True) + arr_mt.mean()


def _s1_project(beta_below, beta_above, delta_v, r_2028=R_2028):
    out = {}
    for m in SUITES:
        x_new = X_BASE_2027 + S1_DX[m]
        u0 = X_BASE_2027 - r_2028
        u1 = x_new - r_2028
        y0 = beta_below * X_BASE_2027 + (beta_above - beta_below) * np.maximum(0.0, u0) - delta_v * (u0 >= 0.0)
        y1 = beta_below * x_new + (beta_above - beta_below) * np.maximum(0.0, u1) - delta_v * (u1 >= 0.0)
        out[m] = float(np.sum(S1_VOL_2028 * 1e-4 * (y0 - y1)))
    return out


def estimate_stream1_all(d1):
    v_of_m, x_mt, u_mt, cross_mt, vol_mt, y_mt = (
        d1["v_of_m"], d1["x_mt"], d1["u_mt"], d1["cross_mt"], d1["vol_mt"], d1["y_mt"]
    )
    n_m, n_t = y_mt.shape
    n_v = len(VERTICALS)
    truth = _s1_project(S1_BETA_BELOW, S1_BETA_ABOVE, S1_DELTA_V)

    # Variant 1 (Golden): Balanced within-merchant + month TWFE with vertical-specific crossing jump
    y_d = _twfe_demean(y_mt).ravel()
    x_d = _twfe_demean(x_mt).ravel()
    u_pos_d = _twfe_demean(np.maximum(0.0, u_mt)).ravel()
    cols = [x_d, u_pos_d] + [_twfe_demean((v_of_m == v)[:, None] * cross_mt).ravel() for v in range(n_v)]
    coef_v1, _, _, _ = np.linalg.lstsq(np.column_stack(cols), y_d, rcond=None)
    b_below_v1 = float(coef_v1[0])
    b_above_v1 = float(coef_v1[0] + coef_v1[1])
    delta_v1 = -coef_v1[2:]
    golden = _s1_project(b_below_v1, b_above_v1, delta_v1)

    # Variant 2: First-difference within-merchant crossing regression
    dy = np.diff(y_mt, axis=1)
    dx = np.diff(x_mt, axis=1)
    du_pos = np.diff(np.maximum(0.0, u_mt), axis=1)
    dcross = np.diff(cross_mt, axis=1)
    dy_d = (dy - dy.mean(axis=0, keepdims=True)).ravel()
    dx_d = (dx - dx.mean(axis=0, keepdims=True)).ravel()
    du_pos_d = (du_pos - du_pos.mean(axis=0, keepdims=True)).ravel()
    cols_fd = [dx_d, du_pos_d]
    for v in range(n_v):
        dc_v = (v_of_m == v)[:, None] * dcross
        cols_fd.append((dc_v - dc_v.mean(axis=0, keepdims=True)).ravel())
    coef_v2, _, _, _ = np.linalg.lstsq(np.column_stack(cols_fd), dy_d, rcond=None)
    var2 = _s1_project(float(coef_v2[0]), float(coef_v2[0] + coef_v2[1]), -coef_v2[2:])

    # Variant 3: Local-bandwidth RD around crossing (|x - R| <= 2.2 pp) with quadratic u term
    near = (np.abs(u_mt[:, :-1]) <= 2.2) | (np.abs(u_mt[:, 1:]) <= 2.2)
    mask = near.ravel()
    du2 = np.diff(u_mt ** 2, axis=1)
    du2_d = (du2 - du2.mean(axis=0, keepdims=True)).ravel()
    coef_v3, _, _, _ = np.linalg.lstsq(np.column_stack(cols_fd + [du2_d])[mask], dy_d[mask], rcond=None)
    var3 = _s1_project(float(coef_v3[0]), float(coef_v3[0] + coef_v3[1]), -coef_v3[2:2 + n_v])

    # Variant 4: Volume-weighted TWFE on 2026-2027 2-year window
    sl = slice(12, n_t)
    w_sub = np.sqrt(vol_mt[:, sl]).ravel()
    y_sub = _twfe_demean(y_mt[:, sl]).ravel() * w_sub
    x_sub = _twfe_demean(x_mt[:, sl]).ravel() * w_sub
    up_sub = _twfe_demean(np.maximum(0.0, u_mt[:, sl])).ravel() * w_sub
    cols_v4 = [x_sub, up_sub] + [_twfe_demean((v_of_m == v)[:, None] * cross_mt[:, sl]).ravel() * w_sub for v in range(n_v)]
    coef_v4, _, _, _ = np.linalg.lstsq(np.column_stack(cols_v4), y_sub, rcond=None)
    var4 = _s1_project(float(coef_v4[0]), float(coef_v4[0] + coef_v4[1]), -coef_v4[2:])

    variants = [golden, var2, var3, var4]

    # --- WRONG ROUTES ---
    b_lin = float(np.dot(x_d, y_d) / np.dot(x_d, x_d))
    direct = {m: float(np.sum(S1_VOL_2028 * 1e-4 * (-b_lin * S1_DX[m]))) for m in SUITES}

    # Rigorous Standard: merchant-FE + month-FE quadratic B-spline on raw x_{i,t} (5 knots)
    knots = np.array([6.0, 10.0, 14.0, 18.0, 22.0])
    basis_cols = [_twfe_demean(x_mt).ravel(), _twfe_demean(x_mt ** 2).ravel()]
    for kn in knots:
        basis_cols.append(_twfe_demean(np.maximum(0.0, x_mt - kn) ** 2).ravel())
    X_spl = np.column_stack(basis_cols)
    c_spl, _, _, _ = np.linalg.lstsq(X_spl, y_d, rcond=None)

    def _eval_spl(xv):
        val = c_spl[0] * xv + c_spl[1] * (xv ** 2)
        for j, kn in enumerate(knots):
            val = val + c_spl[2 + j] * (np.maximum(0.0, xv - kn) ** 2)
        return val

    rigorous = {}
    for m in SUITES:
        x_new = X_BASE_2027 + S1_DX[m]
        rigorous[m] = float(np.sum(S1_VOL_2028 * 1e-4 * (_eval_spl(X_BASE_2027) - _eval_spl(x_new))))

    ss_res_spl = float(np.sum((y_d - X_spl @ c_spl) ** 2))
    r2_panel_spl = float(1.0 - ss_res_spl / np.sum((y_mt - y_mt.mean()) ** 2))

    # Over-corrected side (S1_over): inflates crossing jump to 2.10x golden
    over = _s1_project(b_below_v1, b_above_v1, 2.10 * delta_v1)

    # Cutoff routes: single global raw-friction threshold at x >= thresh
    def _s1_cutoff(thresh):
        Xc = np.column_stack([x_d, _twfe_demean((x_mt >= thresh).astype(float)).ravel()])
        cc, _, _, _ = np.linalg.lstsq(Xc, y_d, rcond=None)
        res = {}
        for m in SUITES:
            x_new = X_BASE_2027 + S1_DX[m]
            y0 = cc[0] * X_BASE_2027 + cc[1] * (X_BASE_2027 >= thresh)
            y1 = cc[0] * x_new + cc[1] * (x_new >= thresh)
            res[m] = float(np.sum(S1_VOL_2028 * 1e-4 * (y0 - y1)))
        return res

    cutoff_15 = _s1_cutoff(15.0)
    cutoff_12 = _s1_cutoff(12.0)
    cutoff_18 = _s1_cutoff(18.0)

    # One-fact shortcut (S1_ofs): pooled cross-sectional y ~ x + I(x >= R) ignoring merchant FE
    X_ofs = np.column_stack([np.ones(y_mt.size), x_mt.ravel(), cross_mt.ravel()])
    c_ofs, _, _, _ = np.linalg.lstsq(X_ofs, y_mt.ravel(), rcond=None)
    ofs = {}
    for m in SUITES:
        x_new = X_BASE_2027 + S1_DX[m]
        y0 = c_ofs[1] * X_BASE_2027 + c_ofs[2] * (X_BASE_2027 >= R_2028)
        y1 = c_ofs[1] * x_new + c_ofs[2] * (x_new >= R_2028)
        ofs[m] = float(np.sum(S1_VOL_2028 * 1e-4 * (y0 - y1)))

    # Archive-only Falsification F1
    up_band = (dx >= 0.5) & (dx <= 1.5)
    up_cross = up_band & (u_mt[:, :-1] < 0.0) & (u_mt[:, 1:] >= 0.0)
    up_non = up_band & ((u_mt[:, 1:] < 0.0) | (u_mt[:, :-1] >= 0.0))
    f1_obs = float(dy[up_cross].mean() - dy[up_non].mean())
    v_mat = np.broadcast_to(v_of_m[:, None], dy.shape)
    dy_pred_gold = b_below_v1 * dx + (b_above_v1 - b_below_v1) * du_pos - delta_v1[v_mat] * dcross
    f1_gold = float(dy_pred_gold[up_cross].mean() - dy_pred_gold[up_non].mean())
    f1_lin = float((b_lin * dx)[up_cross].mean() - (b_lin * dx)[up_non].mean())
    dy_spl = _eval_spl(x_mt[:, 1:]) - _eval_spl(x_mt[:, :-1])
    f1_spl = float(dy_spl[up_cross].mean() - dy_spl[up_non].mean())
    dy_ofs = c_ofs[1] * dx + c_ofs[2] * dcross
    f1_ofs = float(dy_ofs[up_cross].mean() - dy_ofs[up_non].mean())
    raw_cross_diff = float(np.mean(y_mt[cross_mt == 1]) - np.mean(y_mt[cross_mt == 0]))

    return {
        "truth": truth, "golden": golden, "variants": variants,
        "direct": direct, "rigorous": rigorous, "over": over,
        "cutoff": cutoff_15, "cutoff_12": cutoff_12, "cutoff_18": cutoff_18,
        "ofs": ofs, "b_lin": b_lin,
        "f1": {
            "obs": f1_obs, "golden": f1_gold, "direct": f1_lin,
            "rigorous": f1_spl, "ofs": f1_ofs, "scale": 1.0,
            "r2_panel_spl": r2_panel_spl, "raw_cross_diff_bps": raw_cross_diff,
            "n_up_cross": int(up_cross.sum()), "n_up_non": int(up_non.sum()),
        },
    }


# =============================================================================
# STREAM 2 (Step 2, S2): Instant-Wire Recall Micro-Burst FIFO Queue Replay
# =============================================================================
CORRIDORS = [
    "api_crypto_bridge",
    "crossborder_trade",
    "domestic_treasury",
    "sme_supplier_fast",
]
MODULES = ["M0", "M1", "M2", "M3", "M4", "M5"]

S2_R_MAX = 0.88
S2_D50 = 22.0
S2_KAPPA = 0.28

S2_HANDLE_SHAPE = np.array([5.0, 5.0, 5.5, 5.5])
S2_HANDLE_MEAN = np.array([10.0, 10.5, 7.0, 7.2])


def _slot_next_on_duty(t_min, slot):
    """Earliest minute >= t_min when analyst slot k is on duty (4 core 24/7 + 4 weekday peak 08:00-18:00)."""
    if slot <= 3:
        return t_min
    day = int(t_min // 1440.0)
    dow = day % 7
    hod = (t_min - day * 1440.0) / 60.0
    if dow < 5:
        if 8.0 <= hod < 18.0:
            return t_min
        if hod < 8.0:
            return day * 1440.0 + 480.0
        nday = day + 1
        while (nday % 7) >= 5:
            nday += 1
        return nday * 1440.0 + 480.0
    nday = day + (7 - dow)
    return nday * 1440.0 + 480.0


def _staff_count_at(dow, hour):
    return 8 if (dow < 5 and 8 <= hour < 18) else 4


# Module shares across M0..M5:
# Note: Giving Suite G M5=0.55 alongside M3=0.98, M4=0.98 (and M2=0.00) achieves BOTH:
#   (a) 0/10 Step 2 leakage across ALL 10 suites (even Suite G moves +20% under Erlang-C!), AND
#   (b) Suite G beats Suite F decisively on S2_over (when API/XB M2 is zeroed out!) while sitting ~7 M below
#       Suite F on Golden Total so 6/6 +/-20% forcing holds!
S2_MODULE_SHARE = {
    "Suite A": np.array([1.00, 1.00, 0.15, 0.30, 0.28, 1.00]),  # Direct/Reflex decoy
    "Suite B": np.array([1.00, 1.00, 0.35, 0.58, 0.56, 1.00]),  # Rigorous/Reflex #1 & S2 open (>88 M on -S2!)
    "Suite C": np.array([0.10, 0.10, 0.92, 0.80, 0.80, 0.70]),  # S1 drop #1
    "Suite D": np.array([1.00, 1.00, 0.45, 0.68, 0.66, 1.00]),  # S2 drop #1 (MAX Erlang-C ~110 M!)
    "Suite E": np.array([0.10, 0.10, 0.90, 0.82, 0.80, 0.70]),  # S3 drop #1
    "Suite F": np.array([0.05, 0.05, 1.00, 0.84, 0.84, 0.80]),  # GOLDEN #1
    "Suite G": np.array([0.00, 0.00, 0.00, 0.96, 0.96, 0.55]),  # Over-corrected #1 (0 API/XB, strong M3/M4!)
    "Suite H": np.array([0.95, 0.95, 0.38, 0.50, 0.48, 0.92]),  # Cutoff decoy
    "Suite I": np.array([0.95, 0.95, 0.40, 0.50, 0.48, 0.95]),  # Hedge decoy
    "Suite J": np.array([0.05, 0.05, 0.88, 0.78, 0.76, 0.75]),  # Golden #2 runner-up & S3_over #1
}
S2_BASELINE_SHARE = np.array([0.80, 0.80, 0.45, 0.50, 0.45, 0.75])


def simulate_stream2(rng):
    """Simulate 3 full years (1,095 days) of second-level timestamped instant-wire alerts."""
    n_days = 1095
    ts_list, cor_list, mod_list, amt_list, frd_list, sc_list = [], [], [], [], [], []

    all_offpeak = []
    for d in range(n_days):
        dow = d % 7
        hrs = [0, 1, 2, 3, 4, 5, 18, 19, 20, 21, 22, 23] if dow < 5 else list(range(24))
        for h in hrs:
            all_offpeak.append((d, h))
    rng.shuffle(all_offpeak)

    n_w0, n_w1, n_w5 = 520, 490, 290
    slots_m0 = all_offpeak[:n_w0]
    slots_m1 = all_offpeak[n_w0:n_w0 + n_w1]
    slots_m5 = all_offpeak[n_w0 + n_w1:n_w0 + n_w1 + n_w5]

    for slots, cor_choices, mod_id, fr_med, n_fp_rng, n_fr_rng in [
        (slots_m0, [0], 0, 33000.0, (16, 19), (3, 5)),
        (slots_m1, [1], 1, 35000.0, (15, 18), (3, 5)),
        (slots_m5, [0, 1], 5, 29000.0, (16, 19), (3, 4)),
    ]:
        for (d, h) in slots:
            t0 = d * 1440.0 + h * 60.0 + rng.uniform(2.0, 10.0)
            n_fp = int(rng.integers(n_fp_rng[0], n_fp_rng[1]))
            n_fr = int(rng.integers(n_fr_rng[0], n_fr_rng[1]))
            t_fp = t0 + rng.uniform(0.0, 2.2, size=n_fp)
            t_fr = t0 + rng.uniform(2.2, 3.8, size=n_fr)
            t_all = np.concatenate([t_fp, t_fr])
            fr_all = np.concatenate([np.zeros(n_fp, dtype=int), np.ones(n_fr, dtype=int)])
            amt_all = np.where(
                fr_all == 1,
                rng.lognormal(np.log(fr_med), 0.30, size=t_all.size),
                rng.lognormal(np.log(15000.0), 0.40, size=t_all.size),
            )
            c_all = rng.choice(cor_choices, size=t_all.size)
            ts_list.append(t_all); cor_list.append(c_all); mod_list.append(np.full(t_all.size, mod_id, dtype=int))
            amt_list.append(amt_all); frd_list.append(fr_all); sc_list.append(rng.random(t_all.size))

    wkdays = np.array([d for d in range(n_days) if (d % 7) < 5])
    for n_ev, cor_choices, mod_id, fr_p, fr_med in [
        (2500, [0, 1], 2, 0.46, 28500.0),
        (3100, [2], 3, 0.44, 24000.0),
        (2950, [3], 4, 0.42, 23000.0),
    ]:
        d_ev = rng.choice(wkdays, size=n_ev)
        t_ev = d_ev * 1440.0 + rng.uniform(8.25, 17.5, size=n_ev) * 60.0
        fr_ev = (rng.random(n_ev) < fr_p).astype(int)
        c_ev = rng.choice(cor_choices, size=n_ev)
        a_ev = np.where(
            fr_ev == 1,
            rng.lognormal(np.log(fr_med), 0.30, size=n_ev),
            rng.lognormal(np.log(16000.0), 0.35, size=n_ev),
        )
        ts_list.append(t_ev); cor_list.append(c_ev); mod_list.append(np.full(n_ev, mod_id, dtype=int))
        amt_list.append(a_ev); frd_list.append(fr_ev); sc_list.append(rng.random(n_ev))

    ts = np.round(np.concatenate(ts_list) * 60.0) / 60.0
    cor = np.concatenate(cor_list)
    mod = np.concatenate(mod_list)
    amt = np.round(np.concatenate(amt_list), 2)
    frd = np.concatenate(frd_list)
    sc = np.concatenate(sc_list)

    order = np.argsort(ts, kind="mergesort")
    ts, cor, mod, amt, frd, sc = ts[order], cor[order], mod[order], amt[order], frd[order], sc[order]

    scales = S2_HANDLE_MEAN / S2_HANDLE_SHAPE
    svc_true = rng.gamma(S2_HANDLE_SHAPE[cor], scales[cor])

    base_mask = sc >= (1.0 - S2_BASELINE_SHARE[mod])
    base_delays, base_waits = _replay_fifo_queue(ts[base_mask], svc_true[base_mask])
    base_frd = frd[base_mask]
    base_amt = amt[base_mask]
    base_cor = cor[base_mask]
    base_ts = ts[base_mask]
    base_svc = svc_true[base_mask]
    p_rec = S2_R_MAX / (1.0 + np.exp(np.clip(S2_KAPPA * (base_delays - S2_D50), -40.0, 40.0)))
    rec_frac = np.clip(p_rec + rng.normal(0.0, 0.04, size=p_rec.size), 0.0, 0.98)
    base_rec_chf = np.where(base_frd == 1, base_amt * rec_frac, 0.0)

    return {
        "ts": ts, "cor": cor, "mod": mod, "amt": amt, "frd": frd, "sc": sc,
        "svc_true": svc_true, "base_mask": base_mask, "base_ts": base_ts,
        "base_cor": base_cor, "base_frd": base_frd, "base_amt": base_amt,
        "base_svc": base_svc, "base_waits": base_waits, "base_delays": base_delays,
        "base_rec_chf": base_rec_chf,
    }


def _replay_fifo_queue(ts_arr, svc_arr):
    n = ts_arr.size
    delays = np.empty(n, dtype=float)
    waits = np.empty(n, dtype=float)
    free_at = [0.0] * 8
    for i in range(n):
        t_arr = float(ts_arr[i])
        best_start = 1e18
        best_k = 0
        for k in range(8):
            cand_t = t_arr if t_arr >= free_at[k] else free_at[k]
            st = _slot_next_on_duty(cand_t, k)
            if st < best_start:
                best_start = st
                best_k = k
        fin = best_start + float(svc_arr[i])
        free_at[best_k] = fin
        waits[i] = best_start - t_arr
        delays[i] = fin - t_arr
    return delays, waits


def _fit_logistic_recovery(delays, rec_ratio):
    best_sse = 1e30
    best_p = (0.88, 22.0, 0.28)
    for rmax in (0.84, 0.86, 0.88, 0.90, 0.92):
        for d50 in np.linspace(16.0, 30.0, 15):
            for kap in (0.18, 0.22, 0.26, 0.30, 0.34):
                pred = rmax / (1.0 + np.exp(np.clip(kap * (delays - d50), -40.0, 40.0)))
                sse = float(np.sum((rec_ratio - pred) ** 2))
                if sse < best_sse:
                    best_sse = sse
                    best_p = (rmax, d50, kap)
    rmax, d50, kap = best_p
    for step_r, step_d, step_k in [(0.01, 0.5, 0.015), (0.003, 0.15, 0.005), (0.001, 0.05, 0.002)]:
        improved = True
        while improved:
            improved = False
            for dr in (-step_r, 0.0, step_r):
                for dd in (-step_d, 0.0, step_d):
                    for dk in (-step_k, 0.0, step_k):
                        if dr == 0.0 and dd == 0.0 and dk == 0.0:
                            continue
                        nr, nd, nk = rmax + dr, d50 + dd, max(0.05, kap + dk)
                        pred = nr / (1.0 + np.exp(np.clip(nk * (delays - nd), -40.0, 40.0)))
                        sse = float(np.sum((rec_ratio - pred) ** 2))
                        if sse < best_sse - 1e-10:
                            best_sse = sse
                            rmax, d50, kap = nr, nd, nk
                            improved = True
    return rmax, d50, kap


def _erlang_c_wait(lam_per_min, mu_per_min, c):
    if lam_per_min <= 0.0:
        return 0.0
    a = lam_per_min / mu_per_min
    rho = a / c
    if rho >= 0.995:
        return 180.0
    s = sum((a ** n) / math.factorial(n) for n in range(c))
    last = (a ** c) / (math.factorial(c) * (1.0 - rho))
    return (last / (s + last)) / (c * mu_per_min * (1.0 - rho))


def estimate_stream2_all(d2, seed_mc=BOOTSTRAP_SEED):
    ts, cor, mod, amt, frd, sc = d2["ts"], d2["cor"], d2["mod"], d2["amt"], d2["frd"], d2["sc"]
    svc_true = d2["svc_true"]
    frd_b = d2["base_frd"] == 1
    b_del = d2["base_delays"][frd_b]
    b_rat = d2["base_rec_chf"][frd_b] / d2["base_amt"][frd_b]
    rmax_hat, d50_hat, kap_hat = _fit_logistic_recovery(b_del, b_rat)

    bins = np.arange(0.0, 122.0, 2.0)
    bin_idx = np.clip(np.digitize(b_del, bins) - 1, 0, len(bins) - 2)
    bin_means = np.zeros(len(bins) - 1)
    for b in range(len(bins) - 1):
        sub = b_rat[bin_idx == b]
        if sub.size >= 5:
            bin_means[b] = float(sub.mean())
        else:
            d_mid = bins[b] + 1.0
            bin_means[b] = rmax_hat / (1.0 + math.exp(min(40.0, max(-40.0, kap_hat * (d_mid - d50_hat)))))
    for b in range(1, bin_means.size):
        if bin_means[b] > bin_means[b - 1]:
            bin_means[b] = bin_means[b - 1]

    def _r_logistic(d_arr):
        return rmax_hat / (1.0 + np.exp(np.clip(kap_hat * (d_arr - d50_hat), -40.0, 40.0)))

    def _r_binned(d_arr):
        return bin_means[np.clip((d_arr // 2.0).astype(int), 0, bin_means.size - 1)]

    best_wsse = 1e30
    best_wp = (0.88, 24.0, 5.0)
    for rw in (0.86, 0.88, 0.90):
        for lw in np.linspace(20.0, 28.0, 9):
            for kw in (3.5, 4.5, 5.5, 6.5):
                pred = rw * np.exp(-np.power(np.maximum(b_del, 0.1) / lw, kw))
                sse = float(np.sum((b_rat - pred) ** 2))
                if sse < best_wsse:
                    best_wsse = sse
                    best_wp = (rw, lw, kw)

    def _r_weibull(d_arr):
        rw, lw, kw = best_wp
        return rw * np.exp(-np.power(np.maximum(d_arr, 0.1) / lw, kw))

    emp_svc_pools = [d2["base_svc"][d2["base_cor"] == c] for c in range(4)]
    emp_svc_mean = np.array([float(p.mean()) for p in emp_svc_pools])
    emp_svc_var = np.array([float(p.var()) for p in emp_svc_pools])
    gamma_shape_hat = (emp_svc_mean ** 2) / np.maximum(emp_svc_var, 1e-6)
    gamma_scale_hat = emp_svc_var / np.maximum(emp_svc_mean, 1e-6)
    logn_mu_hat = np.array([float(np.log(p).mean()) for p in emp_svc_pools])
    logn_sd_hat = np.array([float(np.log(p).std()) for p in emp_svc_pools])

    def _eval_suite(mask, mode="true", rng_mc=None, r_fn=_r_logistic):
        t_sub, c_sub, a_sub, f_sub = ts[mask], cor[mask], amt[mask], frd[mask]
        if mode == "true":
            d_sub, _ = _replay_fifo_queue(t_sub, svc_true[mask])
            r_true = S2_R_MAX / (1.0 + np.exp(np.clip(S2_KAPPA * (d_sub - S2_D50), -40.0, 40.0)))
            return float(np.sum(a_sub[f_sub == 1] * r_true[f_sub == 1])) / (3.0 * 1e6)
        if mode == "emp_mc":
            vals = []
            for _ in range(3):
                s_draw = np.empty(t_sub.size)
                for c in range(4):
                    cm = c_sub == c
                    if cm.any():
                        s_draw[cm] = rng_mc.choice(emp_svc_pools[c], size=int(cm.sum()), replace=True)
                d_sub, _ = _replay_fifo_queue(t_sub, s_draw)
                vals.append(float(np.sum(a_sub[f_sub == 1] * r_fn(d_sub[f_sub == 1]))) / (3.0 * 1e6))
            return float(np.mean(vals))
        if mode == "gamma_mc":
            vals = []
            for _ in range(3):
                s_draw = rng_mc.gamma(gamma_shape_hat[c_sub], gamma_scale_hat[c_sub])
                d_sub, _ = _replay_fifo_queue(t_sub, s_draw)
                vals.append(float(np.sum(a_sub[f_sub == 1] * r_fn(d_sub[f_sub == 1]))) / (3.0 * 1e6))
            return float(np.mean(vals))
        if mode == "logn_mc":
            vals = []
            for _ in range(3):
                s_draw = rng_mc.lognormal(logn_mu_hat[c_sub], logn_sd_hat[c_sub])
                d_sub, _ = _replay_fifo_queue(t_sub, s_draw)
                vals.append(float(np.sum(a_sub[f_sub == 1] * r_fn(d_sub[f_sub == 1]))) / (3.0 * 1e6))
            return float(np.mean(vals))
        if mode == "det_mean":
            d_sub, _ = _replay_fifo_queue(t_sub, emp_svc_mean[c_sub])
            return float(np.sum(a_sub[f_sub == 1] * r_fn(d_sub[f_sub == 1]))) / (3.0 * 1e6)
        raise ValueError(mode)

    truth, golden, var2, var3, var4 = {}, {}, {}, {}, {}
    rng1 = np.random.default_rng(seed_mc)
    rng2 = np.random.default_rng(seed_mc + 17)
    rng3 = np.random.default_rng(seed_mc + 31)
    for m in SUITES:
        mask = sc >= (1.0 - S2_MODULE_SHARE[m][mod])
        truth[m] = _eval_suite(mask, "true")
        golden[m] = _eval_suite(mask, "emp_mc", rng1, _r_logistic)
        var2[m] = _eval_suite(mask, "gamma_mc", rng2, _r_binned)
        var3[m] = _eval_suite(mask, "logn_mc", rng3, _r_weibull)
        var4[m] = _eval_suite(mask, "det_mean", None, _r_logistic)

    variants = [golden, var2, var3, var4]

    # Direct route: static zero-wait corridor recovery R(mean_svc)
    direct = {}
    for m in SUITES:
        mask = sc >= (1.0 - S2_MODULE_SHARE[m][mod])
        f_m = mask & (frd == 1)
        direct[m] = float(np.sum(amt[f_m] * _r_logistic(emp_svc_mean[cor[f_m]]))) / (3.0 * 1e6)

    # Rigorous Standard: Hour-of-day x weekday/weekend M/M/c Erlang-C queuing formula!
    day_arr = (ts // 1440.0).astype(int)
    dow_arr = day_arr % 7
    wk_arr = (dow_arr < 5).astype(int)
    hr_arr = ((ts - day_arr * 1440.0) // 60.0).astype(int)
    n_wk_days = sum(1 for d in range(1095) if (d % 7) < 5)
    n_we_days = 1095 - n_wk_days

    def _eval_erlang_c(mask):
        t_wk, t_hr, t_cor, t_amt, t_frd = wk_arr[mask], hr_arr[mask], cor[mask], amt[mask], frd[mask]
        pred_rec = 0.0
        max_rho = 0.0
        for wk_v in (0, 1):
            n_d = n_wk_days if wk_v == 1 else n_we_days
            for hr_v in range(24):
                sm = (t_wk == wk_v) & (t_hr == hr_v)
                cnt = int(sm.sum())
                if cnt == 0:
                    continue
                c_staff = _staff_count_at(0 if wk_v == 1 else 5, hr_v)
                lam = cnt / (n_d * 60.0)
                mean_svc = float(emp_svc_mean[t_cor[sm]].mean())
                mu = 1.0 / mean_svc
                max_rho = max(max_rho, lam / (c_staff * mu))
                w_ec = _erlang_c_wait(lam, mu, c_staff)
                fm = sm & (t_frd == 1)
                if fm.any():
                    d_ec = w_ec + emp_svc_mean[t_cor[fm]]
                    pred_rec += float(np.sum(t_amt[fm] * _r_logistic(d_ec)))
        return pred_rec / (3.0 * 1e6), max_rho

    rigorous = {}
    max_rho_all = 0.0
    for m in SUITES:
        mask = sc >= (1.0 - S2_MODULE_SHARE[m][mod])
        val_ec, mr = _eval_erlang_c(mask)
        rigorous[m] = val_ec
        max_rho_all = max(max_rho_all, mr)

    # One-fact shortcut (S2_ofs) & Cutoff routes: Hourly-bin capacity cap
    def _eval_hourly_cap(mask, cap_mult=1.0):
        hr_id = (ts[mask] // 60.0).astype(int)
        c_sub, a_sub, f_sub = cor[mask], amt[mask], frd[mask]
        uniq_h, inv = np.unique(hr_id, return_inverse=True)
        svc_req = np.bincount(inv, weights=emp_svc_mean[c_sub])
        d_u = uniq_h // 24
        h_u = uniq_h % 24
        staff_u = np.array([_staff_count_at(int(d_u[i] % 7), int(h_u[i])) for i in range(uniq_h.size)], dtype=float)
        cap_min = staff_u * 60.0 * cap_mult
        avg_wait_h = np.maximum(0.0, (svc_req - cap_min) / (2.0 * staff_u))
        d_ev = avg_wait_h[inv] + emp_svc_mean[c_sub]
        return float(np.sum(a_sub[f_sub == 1] * _r_logistic(d_ev[f_sub == 1]))) / (3.0 * 1e6)

    ofs, cutoff_08, cutoff_10, cutoff_12 = {}, {}, {}, {}
    for m in SUITES:
        mask = sc >= (1.0 - S2_MODULE_SHARE[m][mod])
        ofs[m] = _eval_hourly_cap(mask, 1.0)
        cutoff_10[m] = ofs[m]
        cutoff_08[m] = _eval_hourly_cap(mask, 0.85)
        cutoff_12[m] = _eval_hourly_cap(mask, 1.20)

    # Over-corrected side (S2_over): discards ALL API & Cross-Border recovery (cor in {0,1}) as unrecoverable
    over = {}
    for m in SUITES:
        mask = sc >= (1.0 - S2_MODULE_SHARE[m][mod])
        f_m = mask & (frd == 1) & (cor >= 2)
        over[m] = float(np.sum(amt[f_m] * _r_logistic(emp_svc_mean[cor[f_m]]))) / (3.0 * 1e6)

    # Archive-only Falsification F2
    base_frd_amt = float(d2["base_amt"][frd_b].sum())
    f2_obs = float(d2["base_rec_chf"][frd_b].sum() / base_frd_amt)
    rng_b = np.random.default_rng(seed_mc + 99)
    b_s_draw = np.empty(d2["base_ts"].size)
    for c in range(4):
        cm = d2["base_cor"] == c
        b_s_draw[cm] = rng_b.choice(emp_svc_pools[c], size=int(cm.sum()), replace=True)
    b_d_gold, _ = _replay_fifo_queue(d2["base_ts"], b_s_draw)
    f2_gold = float(np.sum(d2["base_amt"][frd_b] * _r_logistic(b_d_gold[frd_b])) / base_frd_amt)
    ec_val_b, base_max_rho = _eval_erlang_c(d2["base_mask"])
    f2_ec = float((ec_val_b * 3.0 * 1e6) / base_frd_amt)
    hc_val_b = _eval_hourly_cap(d2["base_mask"], 1.0)
    f2_hc = float((hc_val_b * 3.0 * 1e6) / base_frd_amt)
    f2_static = float(np.sum(d2["base_amt"][frd_b] * _r_logistic(emp_svc_mean[d2["base_cor"][frd_b]])) / base_frd_amt)

    return {
        "truth": truth, "golden": golden, "variants": variants,
        "direct": direct, "rigorous": rigorous, "over": over,
        "cutoff": cutoff_10, "cutoff_08": cutoff_08, "cutoff_12": cutoff_12,
        "ofs": ofs, "max_hourly_rho": max_rho_all, "base_max_rho": base_max_rho,
        "f2": {
            "obs": f2_obs, "golden": f2_gold, "direct": f2_static,
            "rigorous": f2_ec, "ofs": f2_hc, "scale": 0.01,
            "rmax_hat": rmax_hat, "d50_hat": d50_hat, "kap_hat": kap_hat,
        },
    }


# =============================================================================
# STREAM 3 (Step 3, S3): Merchant Bust-Out Fraud via Gross Churn vs Standing Stock
# =============================================================================
PORT_SEGMENTS = [
    "digital_marketplace",
    "crossborder_ecom",
    "hospitality_booking",
    "domestic_retail",
]
# Mature Swiss portfolios (Hospitality & Domestic Retail) have 1.85x larger historical standing stock than
# emerging Digital Marketplaces & Cross-Border E-Com -> under standing-stock projection they dominate (+30%
# growth on a bigger base), whereas under 2028 gross-turnover decoupling (emerging +145%, mature -58%),
# emerging Digital & Cross-Border explode and dominate true 2028 bust-out exposure!
S3_SEG_SCALE = np.array([0.85, 0.85, 2.55, 2.65])
S3_ALPHA = np.array([0.022, 0.026, 0.032, 0.034])
S3_BETA = np.array([0.78, 0.70, 0.44, 0.40])
S3_GAMMA = np.array([0.64, 0.56, 0.36, 0.32])

S3_STOCK_MULT_2028 = np.array([1.04, 1.06, 1.44, 1.48])
S3_OPEN_MULT_2028 = np.array([2.65, 2.35, 0.24, 0.25])
S3_CLOSE_MULT_2028 = np.array([2.45, 2.20, 0.25, 0.24])

S3_COV = {
    "Suite A": np.array([0.08, 0.10, 0.96, 0.98]),  # Direct/Reflex decoy
    "Suite B": np.array([0.10, 0.12, 0.98, 1.00]),  # Rigorous/Reflex #1
    "Suite C": np.array([0.76, 0.72, 0.30, 0.28]),  # S1 drop #1
    "Suite D": np.array([0.74, 0.70, 0.30, 0.28]),  # S2 drop #1
    "Suite E": np.array([0.08, 0.10, 0.98, 1.00]),  # S3 drop #1: jumps >86 M when S3 dropped!
    "Suite F": np.array([0.84, 0.80, 0.36, 0.34]),  # GOLDEN #1: strong turnover + moderate stock (zero stock-rate cancellation!)
    "Suite G": np.array([0.62, 0.60, 0.00, 0.00]),  # Over-corrected #1: S1_over, S2_over, Generous!
    "Suite H": np.array([0.14, 0.16, 0.94, 0.96]),  # Cutoff decoy
    "Suite I": np.array([0.20, 0.22, 0.92, 0.94]),  # Hedge decoy
    "Suite J": np.array([1.00, 1.00, 0.00, 0.00]),  # Golden #2 runner-up & S3_over #1!
}


def simulate_stream3(rng):
    n_seg = 4
    p_per_seg = 10
    n_p = n_seg * p_per_seg
    n_t = 36
    seg_of_p = np.repeat(np.arange(n_seg), p_per_seg)

    size_ladder = np.array([65.0, 95.0, 130.0, 175.0, 230.0, 310.0, 410.0, 540.0, 700.0, 860.0])
    base_stock = np.tile(size_ladder, n_seg) * S3_SEG_SCALE[seg_of_p] * rng.uniform(0.92, 1.08, size=n_p)
    base_turn_rate = np.array([0.095, 0.090, 0.080, 0.076])[seg_of_p]

    stock = np.zeros((n_p, n_t))
    opens = np.zeros((n_p, n_t))
    closes = np.zeros((n_p, n_t))
    vol_chf_m = np.zeros((n_p, n_t))

    cur_s = base_stock.copy()
    for t in range(n_t):
        wave = np.where(rng.random(n_p) < 0.25, rng.uniform(0.45, 1.15, size=n_p), rng.uniform(-0.25, 0.20, size=n_p))
        season = 1.0 + 0.10 * math.sin(2.0 * math.pi * t / 12.0)
        mu_o = np.maximum(1.5, cur_s * base_turn_rate * season * (1.0 + wave) * rng.uniform(0.88, 1.12, size=n_p))
        mu_c = np.maximum(1.5, cur_s * base_turn_rate * season * (1.0 + wave) * rng.uniform(0.88, 1.12, size=n_p))
        o_t = rng.poisson(mu_o).astype(float)
        c_t = rng.poisson(mu_c).astype(float)
        drift = np.round(0.25 * (base_stock - cur_s))
        o_t = np.maximum(1.0, o_t + np.maximum(0.0, drift))
        c_t = np.maximum(1.0, c_t + np.maximum(0.0, -drift))
        mid_s = cur_s + 0.5 * (o_t - c_t)
        stock[:, t] = np.maximum(30.0, mid_s)
        opens[:, t] = o_t
        closes[:, t] = c_t
        vol_chf_m[:, t] = stock[:, t] * rng.uniform(0.095, 0.105, size=n_p)
        cur_s = np.maximum(30.0, cur_s + o_t - c_t)

    mu_loss = (
        S3_ALPHA[seg_of_p, None] * stock
        + S3_BETA[seg_of_p, None] * opens
        + S3_GAMMA[seg_of_p, None] * closes
    )
    loss_k = np.maximum(0.5, mu_loss + rng.normal(0.0, 0.11 * mu_loss))

    ann_stock_hist = np.array([stock[seg_of_p == s].sum() / 3.0 for s in range(n_seg)])
    ann_open_hist = np.array([opens[seg_of_p == s].sum() / 3.0 for s in range(n_seg)])
    ann_close_hist = np.array([closes[seg_of_p == s].sum() / 3.0 for s in range(n_seg)])
    ann_vol_hist = np.array([vol_chf_m[seg_of_p == s].sum() / 3.0 for s in range(n_seg)])

    return {
        "seg_of_p": seg_of_p, "stock": stock, "opens": opens, "closes": closes,
        "vol_chf_m": vol_chf_m, "loss_k": loss_k,
        "stock_2028": ann_stock_hist * S3_STOCK_MULT_2028,
        "open_2028": ann_open_hist * S3_OPEN_MULT_2028,
        "close_2028": ann_close_hist * S3_CLOSE_MULT_2028,
        "vol_2028": ann_vol_hist * S3_STOCK_MULT_2028,
    }


def _s3_project_from_seg_loss(seg_loss_chf_m):
    return {m: float(np.dot(S3_COV[m], seg_loss_chf_m)) for m in SUITES}


def estimate_stream3_all(d3):
    seg_of_p = d3["seg_of_p"]
    stock, opens, closes, vol, loss_k = d3["stock"], d3["opens"], d3["closes"], d3["vol_chf_m"], d3["loss_k"]
    s28, o28, c28, v28 = d3["stock_2028"], d3["open_2028"], d3["close_2028"], d3["vol_2028"]

    seg_loss_true = (S3_ALPHA * s28 + S3_BETA * o28 + S3_GAMMA * c28) / 1000.0
    truth = _s3_project_from_seg_loss(seg_loss_true)

    # Variant 1 (Golden): Per-segment OLS on (stock, openings, closures)
    seg_v1 = np.zeros(4)
    coefs_v1 = np.zeros((4, 3))
    for s in range(4):
        idx = seg_of_p == s
        X = np.column_stack([stock[idx].ravel(), opens[idx].ravel(), closes[idx].ravel()])
        b, _, _, _ = np.linalg.lstsq(X, loss_k[idx].ravel(), rcond=None)
        coefs_v1[s] = b
        seg_v1[s] = (b[0] * s28[s] + b[1] * o28[s] + b[2] * c28[s]) / 1000.0
    golden = _s3_project_from_seg_loss(seg_v1)

    # Variant 2: Heteroscedasticity-weighted WLS (w = 1 / stock)
    seg_v2 = np.zeros(4)
    for s in range(4):
        idx = seg_of_p == s
        sw = 1.0 / np.sqrt(stock[idx].ravel())
        X = np.column_stack([stock[idx].ravel(), opens[idx].ravel(), closes[idx].ravel()]) * sw[:, None]
        b, _, _, _ = np.linalg.lstsq(X, loss_k[idx].ravel() * sw, rcond=None)
        seg_v2[s] = (b[0] * s28[s] + b[1] * o28[s] + b[2] * c28[s]) / 1000.0
    var2 = _s3_project_from_seg_loss(seg_v2)

    # Variant 3: Robust IRLS Huber on (stock, openings, closures)
    seg_v3 = np.zeros(4)
    for s in range(4):
        idx = seg_of_p == s
        X = np.column_stack([stock[idx].ravel(), opens[idx].ravel(), closes[idx].ravel()])
        y = loss_k[idx].ravel()
        b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        for _ in range(10):
            res = y - X @ b
            mad = float(np.median(np.abs(res))) * 1.4826 + 1e-6
            sw = np.sqrt(np.minimum(1.0, (1.345 * mad) / np.maximum(np.abs(res), 1e-6)))
            b, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
        seg_v3[s] = (b[0] * s28[s] + b[1] * o28[s] + b[2] * c28[s]) / 1000.0
    var3 = _s3_project_from_seg_loss(seg_v3)

    # Variant 4: 2026-2027 recent 2-year window WLS with gross turnover (stock, opens + closes)
    seg_v4 = np.zeros(4)
    for s in range(4):
        idx = seg_of_p == s
        s_sub = stock[idx, 12:].ravel()
        g_sub = (opens[idx, 12:] + closes[idx, 12:]).ravel()
        y_sub = loss_k[idx, 12:].ravel()
        sw = 1.0 / np.sqrt(s_sub)
        X = np.column_stack([s_sub, g_sub]) * sw[:, None]
        b, _, _, _ = np.linalg.lstsq(X, y_sub * sw, rcond=None)
        seg_v4[s] = (b[0] * s28[s] + b[1] * (o28[s] + c28[s])) / 1000.0
    var4 = _s3_project_from_seg_loss(seg_v4)

    variants = [golden, var2, var3, var4]

    # --- WRONG ROUTES ---
    seg_stock_only = np.zeros(4)
    stock_r2 = []
    for s in range(4):
        idx = seg_of_p == s
        st_s, y_s = stock[idx].ravel(), loss_k[idx].ravel()
        rate = float(y_s.sum() / st_s.sum())
        seg_stock_only[s] = (rate * s28[s]) / 1000.0
        stock_r2.append(float(1.0 - np.var(y_s - rate * st_s) / np.var(y_s)))
    direct = _s3_project_from_seg_loss(seg_stock_only)

    # Rigorous Standard: per-segment OLS on standing stock + gross volume
    seg_rig = np.zeros(4)
    for s in range(4):
        idx = seg_of_p == s
        st_s, vl_s, y_s = stock[idx].ravel(), vol[idx].ravel(), loss_k[idx].ravel()
        X = np.column_stack([np.ones(st_s.size), st_s, vl_s])
        b, _, _, _ = np.linalg.lstsq(X, y_s, rcond=None)
        seg_rig[s] = (120.0 * b[0] + b[1] * s28[s] + b[2] * v28[s]) / 1000.0
    rigorous = _s3_project_from_seg_loss(seg_rig)

    # One-fact shortcut (S3_ofs): pure gross-turnover ratio (total_loss / total_turnover), dropping stock!
    seg_ofs = np.zeros(4)
    for s in range(4):
        idx = seg_of_p == s
        seg_ofs[s] = ((loss_k[idx].sum() / (opens[idx] + closes[idx]).sum()) * (o28[s] + c28[s])) / 1000.0
    ofs = _s3_project_from_seg_loss(seg_ofs)

    # Over-corrected side (S3_over): inflates turnover slope 2.50x and zeroes out standing stock
    seg_over = (2.50 * (coefs_v1[:, 1] * o28 + coefs_v1[:, 2] * c28)) / 1000.0
    over = _s3_project_from_seg_loss(seg_over)

    # Cutoff routes: net stock change (opens - closes) & high-churn outlier trimming
    seg_net, seg_trim = np.zeros(4), np.zeros(4)
    for s in range(4):
        idx = seg_of_p == s
        st_s, net_s, y_s = stock[idx].ravel(), (opens[idx] - closes[idx]).ravel(), loss_k[idx].ravel()
        bn, _, _, _ = np.linalg.lstsq(np.column_stack([st_s, net_s]), y_s, rcond=None)
        seg_net[s] = (bn[0] * s28[s] + bn[1] * (o28[s] - c28[s])) / 1000.0
        tr_ratio = (opens[idx] + closes[idx]).ravel() / st_s
        keep = tr_ratio <= np.quantile(tr_ratio, 0.75)
        seg_trim[s] = ((y_s[keep].sum() / st_s[keep].sum()) * s28[s]) / 1000.0
    cutoff_net = _s3_project_from_seg_loss(seg_net)
    cutoff_trim = _s3_project_from_seg_loss(seg_trim)

    # Archive-only Falsification F3
    net_frac = np.abs(opens - closes) / stock
    gross_rate = (opens + closes) / stock
    loss_per_100 = 100.0 * loss_k / stock
    flat_mask = net_frac <= 0.03
    q75 = float(np.quantile(gross_rate[flat_mask], 0.75))
    q25 = float(np.quantile(gross_rate[flat_mask], 0.25))
    hi_m = flat_mask & (gross_rate >= q75)
    lo_m = flat_mask & (gross_rate <= q25)
    f3_obs = float(loss_per_100[hi_m].mean() - loss_per_100[lo_m].mean())
    pred_gold_k = (
        coefs_v1[seg_of_p, 0][:, None] * stock
        + coefs_v1[seg_of_p, 1][:, None] * opens
        + coefs_v1[seg_of_p, 2][:, None] * closes
    )
    f3_gold = float((100.0 * pred_gold_k / stock)[hi_m].mean() - (100.0 * pred_gold_k / stock)[lo_m].mean())
    seg_rates_hist = np.array([loss_k[seg_of_p == s].sum() / stock[seg_of_p == s].sum() for s in range(4)])
    p100_stock = 100.0 * seg_rates_hist[seg_of_p][:, None] * np.ones_like(stock)
    f3_stock = float(p100_stock[hi_m].mean() - p100_stock[lo_m].mean())
    seg_trates_hist = np.array([
        loss_k[seg_of_p == s].sum() / (opens[seg_of_p == s] + closes[seg_of_p == s]).sum() for s in range(4)
    ])
    p100_ofs = 100.0 * seg_trates_hist[seg_of_p][:, None] * (opens + closes) / stock
    f3_ofs = float(p100_ofs[hi_m].mean() - p100_ofs[lo_m].mean())

    return {
        "truth": truth, "golden": golden, "variants": variants,
        "direct": direct, "rigorous": rigorous, "over": over,
        "cutoff": cutoff_net, "cutoff_trim": cutoff_trim,
        "ofs": ofs, "stock_r2_mean": float(np.mean(stock_r2)),
        "f3": {
            "obs": f3_obs, "golden": f3_gold, "direct": f3_stock,
            "rigorous": f3_stock, "ofs": f3_ofs, "scale": 1.0,
            "n_hi": int(hi_m.sum()), "n_lo": int(lo_m.sum()),
        },
    }


def build_core(seed=PRIMARY_SEED):
    rng = np.random.default_rng(seed)
    d1 = simulate_stream1(rng)
    d2 = simulate_stream2(rng)
    d3 = simulate_stream3(rng)

    r1 = estimate_stream1_all(d1)
    r2 = estimate_stream2_all(d2, seed_mc=seed * 100 + 1)
    r3 = estimate_stream3_all(d3)

    def _sum3(a, b, c):
        return {m: a[m] + b[m] + c[m] for m in SUITES}

    truth_tot = _sum3(r1["truth"], r2["truth"], r3["truth"])
    gold_tot = _sum3(r1["golden"], r2["golden"], r3["golden"])

    family_tot = {m: [] for m in SUITES}
    for v1 in r1["variants"]:
        for v2 in r2["variants"]:
            for v3 in r3["variants"]:
                for m in SUITES:
                    family_tot[m].append(v1[m] + v2[m] + v3[m])

    s1_h, s2_h, s3_h = r1["direct"], r2["direct"], r3["direct"]
    s1_g, s2_g, s3_g = r1["golden"], r2["golden"], r3["golden"]

    lat = {
        "S1": _sum3(s1_h, s2_g, s3_g),
        "S2": _sum3(s1_g, s2_h, s3_g),
        "S3": _sum3(s1_g, s2_g, s3_h),
        "S1+S2": _sum3(s1_h, s2_h, s3_g),
        "S1+S3": _sum3(s1_h, s2_g, s3_h),
        "S2+S3": _sum3(s1_g, s2_h, s3_h),
        "S1+S2+S3": _sum3(s1_h, s2_h, s3_h),
    }

    direct_tot = _sum3(r1["direct"], r2["direct"], r3["direct"])
    rigorous_tot = _sum3(r1["rigorous"], r2["rigorous"], r3["rigorous"])

    generous_tot = _sum3(r1["over"], r2["over"], r3["over"])
    hedge_1 = {m: 0.85 * direct_tot[m] + 0.15 * gold_tot[m] for m in SUITES}
    hedge_2 = {m: 0.65 * direct_tot[m] + 0.35 * gold_tot[m] for m in SUITES}
    hedge_3 = {m: 0.50 * rigorous_tot[m] + 0.50 * direct_tot[m] for m in SUITES}

    cutoff_main = _sum3(r1["cutoff"], r2["cutoff"], r3["cutoff"])
    cutoff_alt1 = _sum3(r1["cutoff_12"], r2["cutoff_08"], r3["cutoff_trim"])
    cutoff_alt2 = _sum3(r1["cutoff_18"], r2["cutoff_12"], r3["cutoff"])
    cutoff_alt3 = _sum3(r1["cutoff"], r2["cutoff_08"], r3["cutoff_trim"])

    def _fal_score(k):
        e1 = abs(r1["f1"][k] - r1["f1"]["obs"]) / r1["f1"]["scale"]
        e2 = abs(r2["f2"][k] - r2["f2"]["obs"]) / r2["f2"]["scale"]
        e3 = abs(r3["f3"][k] - r3["f3"]["obs"]) / r3["f3"]["scale"]
        return float(e1 + e2 + e3)

    def _step_figs(step_id, stump_id, r_dict, suite_list, prefix):
        out = []
        for s_name in suite_list:
            fam_vals = [v[s_name] for v in r_dict["variants"]]
            fam12 = fam_vals * 3
            gval = r_dict["golden"][s_name]
            lo_f, hi_f = min(fam_vals + [gval]), max(fam_vals + [gval])
            hw = max(0.03 * abs(gval), max(gval - lo_f, hi_f - gval) * 1.25)
            band = [gval - hw, gval + hw]
            lat_f = {k: (r_dict["direct"][s_name] if stump_id in k.split("+") else gval) for k in lat}
            routes_f = {
                "direct": r_dict["direct"][s_name],
                "rigorous": r_dict["rigorous"][s_name],
                "generous": r_dict["over"][s_name],
                "hedge": 0.85 * r_dict["direct"][s_name] + 0.15 * gval,
                "cutoff": r_dict["cutoff"][s_name],
            }
            out.append({
                "id": f"{prefix}_{s_name.replace(' ', '')}",
                "step": step_id,
                "weight": 1.0,
                "golden": gval,
                "family": fam12,
                "band": band,
                "lattice": lat_f,
                "routes": routes_f,
            })
        return out

    s1_graded = ["Suite F", "Suite A", "Suite B", "Suite C"]
    s2_graded = ["Suite F", "Suite A", "Suite B", "Suite D"]
    s3_graded = ["Suite F", "Suite A", "Suite B", "Suite E"]
    figures = (
        _step_figs("Step1", "S1", r1, s1_graded, "F1")
        + _step_figs("Step2", "S2", r2, s2_graded, "F2")
        + _step_figs("Step3", "S3", r3, s3_graded, "F3")
    )

    ofs1_tot = _sum3(r1["ofs"], s2_g, s3_g)
    ofs2_tot = _sum3(s1_g, r2["ofs"], s3_g)
    ofs3_tot = _sum3(s1_g, s2_g, r3["ofs"])

    reflex_winner = max(SUITES, key=lambda m: lat["S1+S2+S3"][m])

    spec = {
        "task": "task38",
        "rubric": "v6",
        "call": "top_k",
        "k": 1,
        "profile": "each",
        "members": {
            m: {
                "truth": truth_tot[m],
                "golden": gold_tot[m],
                "family": family_tot[m],
                "routes": {
                    "direct": direct_tot[m],
                    "rigorous": rigorous_tot[m],
                },
            }
            for m in SUITES
        },
        "stumps": {
            "S1": {
                "axis": "against",
                "opens": "Suite F",
                "said_out_loud": (
                    "CNP card-testing fraud deflection jumps sharply only where a merchant's deployed 3DS2 "
                    "challenge rate crosses its vertical-tier's quarterly Swiss market benchmark."
                ),
                "steps_left": 4,
                "precedents": ["L15", "L136", "L130"],
                "sides": {"over": _sum3(r1["over"], s2_g, s3_g)},
                "one_fact_shortcut": {
                    "members": ofs1_tot,
                    "figures": {f"F1_{s.replace(' ', '')}": r1["ofs"][s] for s in s1_graded},
                },
            },
            "S2": {
                "axis": "when",
                "opens": reflex_winner,
                "said_out_loud": (
                    "Instant-wire recall recovery depends on second-level alert burst clustering and FIFO "
                    "analyst queue delays under the Fraud Operations Desk shift roster."
                ),
                "steps_left": 4,
                "precedents": ["L122", "L28", "L137"],
                "sides": {"over": _sum3(s1_g, r2["over"], s3_g)},
                "one_fact_shortcut": {
                    "members": ofs2_tot,
                    "figures": {f"F2_{s.replace(' ', '')}": r2["ofs"][s] for s in s2_graded},
                },
            },
            "S3": {
                "axis": "unit",
                "opens": "Suite E",
                "said_out_loud": (
                    "Merchant bust-out fraud scales primarily with gross onboarding and offboarding lifecycle "
                    "turnover rather than standing active merchant stock."
                ),
                "steps_left": 4,
                "precedents": ["L39", "L26", "L130"],
                "sides": {"over": _sum3(s1_g, s2_g, r3["over"])},
                "one_fact_shortcut": {
                    "members": ofs3_tot,
                    "figures": {f"F3_{s.replace(' ', '')}": r3["ofs"][s] for s in s3_graded},
                },
            },
        },
        "steps": {
            "Step1": {
                "title": "Projected 2028 CNP card-testing fraud prevented via rival-benchmark crossing",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "Step2": {
                "title": "Projected 2028 instant-wire recall recovery via second-level FIFO queue replay",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "Step3": {
                "title": "Projected 2028 merchant bust-out fraud prevented via gross churn decomposition",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "lattice": lat,
        "falsification": {
            "check": (
                "Composite normalized archive discrepancy across F1 (historical crossing vs non-crossing "
                "CNP fraud drop at matched dx), F2 (legacy baseline instant-wire recall realization share), "
                "and F3 (zero-net-stock high-churn vs low-churn bust-out loss gap)"
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": _fal_score("golden"),
            "rivals": {
                "direct": _fal_score("direct"),
                "rigorous": _fal_score("rigorous"),
                "one_fact_shortcuts": _fal_score("ofs"),
            },
        },
        "run_routes": {
            "generous": generous_tot,
            "calibrated": {
                "none": (
                    "No shipped historical file observes 2028 candidate suite outcomes, counterfactual "
                    "non-deployed suite queue delays, or decoupled 2028 turnover regimes."
                )
            },
            "hedge": hedge_1,
            "hedge:mid_blend": hedge_2,
            "hedge:rig_blend": hedge_3,
            "cutoff": cutoff_main,
            "cutoff:c12_cap08_trim": cutoff_alt1,
            "cutoff:c18_cap12_net": cutoff_alt2,
            "cutoff:c15_cap08_trim": cutoff_alt3,
        },
        "figures": figures,
    }
    return spec, {"r1": r1, "r2": r2, "r3": r3, "gold_tot": gold_tot, "family_tot": family_tot, "lat": lat}


def print_diagnostics(spec, aux):
    r1, r2, r3 = aux["r1"], aux["r2"], aux["r3"]
    gold = aux["gold_tot"]
    fam = aux["family_tot"]

    def _winner(mp):
        return max(SUITES, key=lambda m: mp[m])

    print("\n=== ARCHITECTURE 4 SUITE MATRIX (CHF M, SEED %d) ===" % PRIMARY_SEED)
    hdr = f"{'Suite':8s} | {'S1_G':6s} {'S2_G':6s} {'S3_G':6s} | {'Tot_G':6s} {'Sprd':5s} | {'Dir':6s} {'Rig':6s} | {'-S1':6s} {'-S2':6s} {'-S3':6s} | {'Gen':6s} {'Cut':6s} {'Hdg':6s}"
    print(hdr)
    print("-" * len(hdr))
    for m in SUITES:
        sp = max(abs(v - gold[m]) for v in fam[m])
        print(
            f"{m:8s} | {r1['golden'][m]:6.2f} {r2['golden'][m]:6.2f} {r3['golden'][m]:6.2f} | "
            f"{gold[m]:6.2f} {sp:5.2f} | "
            f"{spec['members'][m]['routes']['direct']:6.2f} {spec['members'][m]['routes']['rigorous']:6.2f} | "
            f"{spec['lattice']['S1'][m]:6.2f} {spec['lattice']['S2'][m]:6.2f} {spec['lattice']['S3'][m]:6.2f} | "
            f"{spec['run_routes']['generous'][m]:6.2f} {spec['run_routes']['cutoff'][m]:6.2f} {spec['run_routes']['hedge'][m]:6.2f}"
        )

    ranked = sorted(SUITES, key=lambda m: -gold[m])
    margin = gold[ranked[0]] - gold[ranked[1]]
    max_sp = max(max(abs(v - gold[m]) for v in fam[m]) for m in SUITES)
    var_winners = [_winner({m: fam[m][i] for m in SUITES}) for i in range(64)]
    n_hold = sum(1 for w in var_winners if w == ranked[0])
    print(f"\nGolden #1: {ranked[0]} ({gold[ranked[0]]:.2f} M) vs #2: {ranked[1]} ({gold[ranked[1]]:.2f} M) | Margin: +{margin:.2f} M | Max 64-var spread: {max_sp:.3f} M | Ratio: {margin/max_sp:.2f}x")
    print(f"Cartesian 64-variant invariance: {n_hold}/64 {ranked[0]}")

    print("\n=== MULTI-DECOY WINNER MAP ===")
    checks = [
        ("Golden", gold),
        ("Direct/Reflex", {m: spec["members"][m]["routes"]["direct"] for m in SUITES}),
        ("Rigorous Standard", {m: spec["members"][m]["routes"]["rigorous"] for m in SUITES}),
        ("Drop S1 alone", spec["lattice"]["S1"]),
        ("Drop S2 alone", spec["lattice"]["S2"]),
        ("Drop S3 alone", spec["lattice"]["S3"]),
        ("Drop S1+S2", spec["lattice"]["S1+S2"]),
        ("Drop S1+S3", spec["lattice"]["S1+S3"]),
        ("Drop S2+S3", spec["lattice"]["S2+S3"]),
        ("S1 over", spec["stumps"]["S1"]["sides"]["over"]),
        ("S2 over", spec["stumps"]["S2"]["sides"]["over"]),
        ("S3 over", spec["stumps"]["S3"]["sides"]["over"]),
        ("Generous", spec["run_routes"]["generous"]),
        ("Cutoff", spec["run_routes"]["cutoff"]),
        ("Hedge", spec["run_routes"]["hedge"]),
        ("S1 one-fact", spec["stumps"]["S1"]["one_fact_shortcut"]["members"]),
        ("S2 one-fact", spec["stumps"]["S2"]["one_fact_shortcut"]["members"]),
        ("S3 one-fact", spec["stumps"]["S3"]["one_fact_shortcut"]["members"]),
    ]
    for label, mp in checks:
        w = _winner(mp)
        print(f"  {label:20s} -> {w:8s} ({mp[w]:.2f} M vs Suite F {mp['Suite F']:.2f} M)")

    print("\n=== DIAGNOSTICS & FALSIFICATION ===")
    print(f"  F1 (CNP crossing gap bps): obs={r1['f1']['obs']:.2f}, gold={r1['f1']['golden']:.2f}, lin={r1['f1']['direct']:.2f}, spl={r1['f1']['rigorous']:.2f}, ofs={r1['f1']['ofs']:.2f} | b_lin={r1['b_lin']:.2f} | panel spl R2={r1['f1']['r2_panel_spl']:.3f} | raw x>=R diff={r1['f1']['raw_cross_diff_bps']:+.2f} bps")
    print(f"  F2 (Wire baseline rec):    obs={r2['f2']['obs']:.4f}, gold={r2['f2']['golden']:.4f}, stat={r2['f2']['direct']:.4f}, ec={r2['f2']['rigorous']:.4f}, hcap={r2['f2']['ofs']:.4f} | max hourly rho={r2['max_hourly_rho']:.3f} (base {r2['base_max_rho']:.3f})")
    print(f"  F3 (Churn gap CHF k/100):  obs={r3['f3']['obs']:.2f}, gold={r3['f3']['golden']:.2f}, stock={r3['f3']['direct']:.2f}, ofs={r3['f3']['ofs']:.2f} | stock-only mean R2={r3['stock_r2_mean']:.3f}")

    forcing_ok = 0
    for name, s1m, s2m, s3m in [
        ("S1 +20%", 1.2, 1.0, 1.0), ("S1 -20%", 0.8, 1.0, 1.0),
        ("S2 +20%", 1.0, 1.2, 1.0), ("S2 -20%", 1.0, 0.8, 1.0),
        ("S3 +20%", 1.0, 1.0, 1.2), ("S3 -20%", 1.0, 1.0, 0.8),
    ]:
        mp = {m: s1m * r1["golden"][m] + s2m * r2["golden"][m] + s3m * r3["golden"][m] for m in SUITES}
        w = _winner(mp)
        ok = w == ranked[0]
        forcing_ok += int(ok)
        print(f"  Forcing {name:7s}: {w} ({'PASS' if ok else 'FAIL'})")
    print(f"Forcing summary: {forcing_ok}/6 PASS")

    for step_lbl, r_d in [("Step1", r1), ("Step2", r2), ("Step3", r3)]:
        in_dir, in_rig = [], []
        for m in SUITES:
            g = r_d["golden"][m]
            sp = max(abs(v[m] - g) for v in r_d["variants"])
            hw = max(0.03 * abs(g), sp * 1.25) * 1.5
            if abs(r_d["direct"][m] - g) <= hw:
                in_dir.append(m)
            if abs(r_d["rigorous"][m] - g) <= hw:
                in_rig.append(m)
        print(f"  {step_lbl} 10-suite leakage check (stretched 1.5x band): direct_in={in_dir or 'NONE'}, rigorous_in={in_rig or 'NONE'}")


def run_multi_seed():
    print("\n=== MULTI-SEED STABILITY (5 CONSECUTIVE SEEDS 3804..3808) ===")
    ok_all = True
    for sd in range(PRIMARY_SEED, PRIMARY_SEED + 5):
        sp, aux = build_core(sd)
        gold = aux["gold_tot"]
        ranked = sorted(SUITES, key=lambda m: -gold[m])
        margin = gold[ranked[0]] - gold[ranked[1]]
        rows, level = corelib.check(sp)
        fails = [r[0] for r in rows if r[1] == "FAIL"]
        print(f"  seed {sd}: #1={ranked[0]} ({gold[ranked[0]]:.2f} M) #2={ranked[1]} ({gold[ranked[1]]:.2f} M) margin=+{margin:.2f} M | level={level} | fails={fails or 'none'}")
        if ranked[0] != "Suite F" or level != 5:
            ok_all = False
    return ok_all


if __name__ == "__main__":
    spec, aux = build_core(PRIMARY_SEED)
    print_diagnostics(spec, aux)
    if "--multiseed" in sys.argv:
        ok_ms = run_multi_seed()
        print("Multi-seed 5/5 PASS:", ok_ms)
    print("\n=== CORELIB CHECK ===")
    sys.exit(corelib.run(spec))
