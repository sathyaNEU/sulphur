#!/usr/bin/env python3
"""ag_task1/generator/core.py: Limmat Clearing & Treasury AG (Zurich, Switzerland, CHF).
Level 5 v4-Hardened Forecasting Core (Quantitative Finance / volatility-derivatives-pricing).

Forecasts 2027 5-Day 95% Expected-Shortfall (ES95) Stress Liquidity Reserves (CHF millions)
across 6 client clearing books (NORD-EQ, ALPEN-IR, RHEIN-FX, SUD-CR, JURA-CM, AARE-HY)
against Policy LCT-LR-2027 liquidity facility renewal tiers:
  Expand Credit Line : R_b >= 45.0 CHF M
  Maintain / Renew   : 30.0 <= R_b < 45.0 CHF M
  Step Down          : R_b < 30.0 CHF M

Policy LCT-LR-2027 Reserve Equation:
  R_b = D_{b,gross,2027} * (1 - theta_{b,eff,2027}) + H_{b,stress,2027}

Three genuinely independent, open-ground, non-closed observation-process stumps:
  S1 (when  / stock_flow_accounting):
      Intraday uncollected variation-margin funding stock U_{b,d,h} evolves hour-by-hour
      across 8 intraday clearing slots (09:00-16:00 CET) with volatility-congested client
      wire clearance alpha_{b,d} = alpha_{b,0} / (1 + kappa_b * (V_d / V_med)^p) and
      partial intraday CCP release gamma_b. Only 11:00 and 15:00 treasury snapshots and
      17:00 EOD net settlements are observed; midday peaks and high-volatility clearance
      congestion must be recovered by nonlinear state-space fitting and projected to the
      2027 clearing schedule & volatility regime.
      Opens NORD-EQ (Expand >= 45.0M; EOD & constant-rate stock-flow drop it < 45.0M).

  S2 (who   / inherited_attribute_from_other_unit):
      Pledged collateral bonds suffer convex wrong-way haircut expansion under tail stress
      (V_{99,2027} = 44.0) governed by the ultimate parent guarantor's consolidated leverage
      (resolved across 1-4 corporate guarantee hops) interacted with the book-parent macro
      risk-factor alignment rho_{b,ult} and nonlinear volatility convexity ((V - V_base)/10)^q.
      Standalone-issuer models and linear parent-leverage models miss ALPEN-IR's covered-bond
      and funding-SPV wrong-way exposure.
      Opens ALPEN-IR (Expand >= 45.0M; standalone & linear parent models drop it < 45.0M).

  S3 (against / capacity_held_for_planned_use):
      Omnibus cross-margin pool capacity (K_pool = 240.0 CHF M) is partly held encumbered
      for planned exchange physical deliveries, sovereign auctions, and quarterly IMM rolls.
      Realized daily cross-margin offset obeys contention saturation
        theta_{b,d} = theta_max_b * H_avail_d / (H_avail_d + psi_b * L_{b,d})
      where H_avail_d = K_pool - E_planned_d. In 2027, overlapping quarterly delivery
      windows raise planned encumbrance to E_{2027,peak} = 178.0 CHF M (H_avail = 62.0 CHF M)
      simultaneously with stress VM demand L_{b,stress,2027}. Full-year means, linear
      delivery dummies, and 2026 delivery-day averages severely overstate 2027 relief.
      Opens JURA-CM (Expand >= 45.0M; mean & 2026 delivery-day shortcuts drop it < 45.0M).
"""
import math
import os
import sys

import numpy as np
from scipy.optimize import least_squares

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 1011
BOOKS = ["NORD-EQ", "ALPEN-IR", "RHEIN-FX", "SUD-CR", "JURA-CM", "AARE-HY"]
DAYS_2026 = 252
HOURS_DAY = 8          # 09:00 .. 16:00 CET (indices 0..7)
SNAP_H1 = 2            # 11:00 CET snapshot
SNAP_H2 = 6            # 15:00 CET snapshot
ES_WINDOW = 5          # rolling 5-trading-day cumulative peak window
ES_TOP_K = 13          # worst 5% of 248 rolling 5-day windows (ceil(0.05 * 248) = 13)

# Policy LCT-LR-2027 filed parameters
TIER_LINES = [35.0, 60.0]   # <35 Step Down, 35..<60 Maintain/Renew, >=60 Expand Credit Line
V_STRESS_2027 = 44.0        # Policy Section 2.2: 2027 99% tail stress volatility index
V_VOL_SCALE_2027 = 1.18     # Policy / 2027 Schedule: 2027 projected market volatility multiplier
K_POOL_CHF_M = 240.0        # Policy Section 2.3: Omnibus cross-margin pool gross capacity
E_PLANNED_2027_PEAK = 178.0 # 2027 Peak-overlap delivery/IMM scheduled encumbrance (H_avail = 62.0)
H_AVAIL_2027 = K_POOL_CHF_M - E_PLANNED_2027_PEAK  # 62.0 CHF M
N_WEEKS_2026 = 52
N_BONDS_PER_BOOK = 48
N_PARENTS = 24
N_FACTORS = 6               # Macro risk factors matching the 6 asset classes

# True physical / market generating parameters (unseen by the golden estimator!)
TRUE_P_VOL = 2.75           # S1 nonlinear congestion exponent on (V_d / V_med)^p
TRUE_Q_HC = 2.35            # S2 convex wrong-way haircut exponent on ((V - 10)/10)^q
TRUE_V_FLOOR_HC = 10.0      # Reference low-vol floor for haircut convexity (V_w > 12 always)

# Per-book world parameters:
#   Expand (>=60M): NORD-EQ (~74M, opened by S1), ALPEN-IR (~76M, opened by S2), JURA-CM (~73M, opened by S3)
#   Renew  [35,60): RHEIN-FX (~46M), SUD-CR (~48M) -- both rock-solid inside [35,60) and flip >60M on over-corrections
#   StepDown (<35M): AARE-HY (~25M) -- rock-solid <35M and flips >35M on over-corrections
BOOK_PARAMS = {
    "NORD-EQ": {
        # S1 heavy volatility congestion (opens NORD-EQ: golden ~73M Expand, drop-S1 ~54M Renew)
        "call_scale": 4.95, "rev_ratio": 0.80, "alpha0": 0.86, "kappa": 1.85, "gamma": 0.18,
        "sched_notional_2027": 1.14, "sched_weight": 0.21,
        # S2 moderate wrong-way collateral (moves ~7M when S2 dropped, keeping NORD-EQ > 64M)
        "mv_2027": 100.0, "base_hc": 4.2, "dur_mean": 4.8, "parent_lev_hi": 0.45, "ww_align": 0.50,
        # S3 moderate omnibus contention (moves ~7M when S3 dropped, keeping NORD-EQ > 64M)
        "theta_max": 0.42, "psi": 3.0, "l_daily_mean": 9.4, "l_stress_2027": 24.0,
    },
    "ALPEN-IR": {
        # S1 moderate congestion (moves ~6M when S1 dropped, keeping ALPEN-IR > 66M)
        "call_scale": 3.60, "rev_ratio": 0.68, "alpha0": 0.48, "kappa": 0.24, "gamma": 0.30,
        "sched_notional_2027": 1.10, "sched_weight": 0.19,
        # S2 heavy parent-guarantor wrong-way collateral (opens ALPEN-IR: golden ~79M, drop-S2 ~44M Renew)
        "mv_2027": 225.0, "base_hc": 3.4, "dur_mean": 6.2, "parent_lev_hi": 0.92, "ww_align": 0.88,
        # S3 moderate omnibus contention (moves ~6M when S3 dropped, keeping ALPEN-IR > 66M)
        "theta_max": 0.44, "psi": 3.2, "l_daily_mean": 8.4, "l_stress_2027": 22.0,
    },
    "RHEIN-FX": {
        # Renew (~46M): moves cleanly under S1, S2, S3; flips >60M on OVER_S1/S2/S3 & generous
        "call_scale": 4.65, "rev_ratio": 0.66, "alpha0": 0.56, "kappa": 0.22, "gamma": 0.34,
        "sched_notional_2027": 1.08, "sched_weight": 0.16,
        "mv_2027": 165.0, "base_hc": 3.6, "dur_mean": 4.2, "parent_lev_hi": 0.34, "ww_align": 0.38,
        "theta_max": 0.50, "psi": 2.6, "l_daily_mean": 8.6, "l_stress_2027": 21.0,
    },
    "SUD-CR": {
        # Renew (~49.5M): moves cleanly under S1, S2, S3; flips >60M on OVER_S1/S2/S3 & generous
        "call_scale": 4.55, "rev_ratio": 0.65, "alpha0": 0.54, "kappa": 0.24, "gamma": 0.34,
        "sched_notional_2027": 1.09, "sched_weight": 0.17,
        "mv_2027": 168.0, "base_hc": 4.6, "dur_mean": 5.0, "parent_lev_hi": 0.36, "ww_align": 0.40,
        "theta_max": 0.52, "psi": 2.8, "l_daily_mean": 9.0, "l_stress_2027": 22.0,
    },
    "JURA-CM": {
        # S1 moderate congestion (moves ~7M when S1 dropped, keeping JURA-CM > 64M)
        "call_scale": 5.95, "rev_ratio": 0.64, "alpha0": 0.46, "kappa": 0.24, "gamma": 0.28,
        "sched_notional_2027": 1.12, "sched_weight": 0.16,
        # S2 moderate wrong-way collateral (moves ~7M when S2 dropped, keeping JURA-CM > 64M)
        "mv_2027": 118.0, "base_hc": 4.8, "dur_mean": 4.5, "parent_lev_hi": 0.42, "ww_align": 0.48,
        # S3 severe delivery-window contention (opens JURA-CM: golden ~74M, drop-S3 ~53M Renew)
        "theta_max": 0.66, "psi": 12.0, "l_daily_mean": 10.6, "l_stress_2027": 34.0,
    },
    "AARE-HY": {
        # Step Down (~25M): moves cleanly under S1, S2, S3; flips >35M on OVER_S1/S2/S3 & generous
        "call_scale": 2.65, "rev_ratio": 0.64, "alpha0": 0.58, "kappa": 0.22, "gamma": 0.38,
        "sched_notional_2027": 1.06, "sched_weight": 0.11,
        "mv_2027": 90.0, "base_hc": 5.8, "dur_mean": 4.0, "parent_lev_hi": 0.32, "ww_align": 0.34,
        "theta_max": 0.50, "psi": 2.8, "l_daily_mean": 6.0, "l_stress_2027": 16.5,
    },
}

# True haircut stress coefficients (in percentage points)
HC_B_DUR = 0.24
HC_B_LEV = 0.042
HC_B_WW = 0.125


def _es95_rolling5(daily_peaks):
    """Exact deterministic ES95 of rolling 5-day cumulative peak draws (mean of top ES_TOP_K)."""
    c = np.convolve(daily_peaks, np.ones(ES_WINDOW), mode="valid")  # 248 windows
    top = np.sort(c)[-ES_TOP_K:]
    return float(np.mean(top))


def _sim_stock_path(c_pos, c_neg, alpha_d, gamma, eps=None):
    """Simulate hourly uncollected VM funding stock U_{d,h} across (D, H)."""
    D, H = c_pos.shape
    U = np.zeros((D, H), dtype=float)
    keep = 1.0 - alpha_d[:, None]
    for h in range(H):
        prev = U[:, h - 1] if h > 0 else 0.0
        step = keep[:, 0] * prev + c_pos[:, h] - gamma * c_neg[:, h]
        if eps is not None:
            step = step + eps[:, h]
        U[:, h] = np.maximum(0.0, step)
    return U


def trading_dates_2026():
    """Exact 252 Swiss/Eurex trading days strictly within calendar-year 2026 (2026-01-02 to 2026-12-30)."""
    import datetime as dt
    holidays = {
        dt.date(2026, 1, 1), dt.date(2026, 4, 3), dt.date(2026, 4, 6),
        dt.date(2026, 5, 1), dt.date(2026, 5, 14), dt.date(2026, 5, 25),
        dt.date(2026, 8, 1), dt.date(2026, 12, 24), dt.date(2026, 12, 25), dt.date(2026, 12, 31),
    }
    days = []
    cur = dt.date(2026, 1, 2)
    while cur <= dt.date(2026, 12, 31):
        if cur.weekday() < 5 and cur not in holidays:
            days.append(cur)
        cur += dt.timedelta(days=1)
    assert len(days) == DAYS_2026, f"Expected {DAYS_2026} trading days, got {len(days)}"
    return days


def _soft_floor(x, lo, s=0.5):
    z = (x - lo) / s
    return lo + s * (math.log1p(math.exp(z)) if z < 20.0 else z)


def _soft_box(x, lo, hi, s=0.45):
    v = _soft_floor(x, lo, s)
    z = (hi - v) / s
    return hi - s * (math.log1p(math.exp(z)) if z < 20.0 else z)


def simulate_world(seed=SEED):
    """Generate the complete 2026 market, clearing, collateral, and omnibus world."""
    rng = np.random.default_rng(seed)

    # 1. Daily market volatility index V_d (252 trading days): AR(1) + 4 organic volatility episodes
    V = np.empty(DAYS_2026, dtype=float)
    v_cur = 15.8
    # Four organic 2026 volatility episodes (Feb, May, Aug, Oct) peaking ~29-34 (never 44)
    burst_centers = [32, 98, 162, 214]
    burst_heights = [12.5, 10.0, 14.5, 13.0]
    burst_widths = [6.0, 5.5, 7.0, 6.5]
    for d in range(DAYS_2026):
        burst = sum(h * math.exp(-0.5 * ((d - c) / w) ** 2)
                    for c, h, w in zip(burst_centers, burst_heights, burst_widths))
        v_cur = 15.6 + 0.72 * (v_cur - 15.6) + rng.normal(0.0, 1.35)
        V[d] = _soft_floor(v_cur + burst, 12.2, s=0.55)
    v_med = float(np.median(V))

    # Weekly Friday / week-end haircut valuation dates (52 full ISO weeks 2026-W02..2026-W53)
    dates_2026 = trading_dates_2026()
    wk_last = {}
    for d_i, d_dt in enumerate(dates_2026):
        wk_last[d_dt.isocalendar()[:2]] = d_i
    week_days = np.array([v for _, v in sorted(wk_last.items())][1:], dtype=int)
    assert len(week_days) == N_WEEKS_2026
    V_w = V[week_days].copy()

    # 2. S1: Intraday hourly CCP calls (positive calls & negative reversals) + stock-flow snapshots
    # Intraday profile peaks at 12:00-13:00 (h=3,4) and reverses heavily at 14:00-16:00 (h=5,6,7)
    pos_prof = np.array([0.85, 1.05, 1.15, 1.65, 1.55, 0.90, 0.65, 0.50])
    neg_prof = np.array([0.35, 0.45, 0.60, 0.70, 0.95, 1.45, 1.60, 1.75])
    pos_prof /= pos_prof.mean()
    neg_prof /= neg_prof.mean()

    s1_data = {}
    for b in BOOKS:
        bp = BOOK_PARAMS[b]
        vol_mult = (V / v_med) ** 0.75
        # Daily correlated shock so calls cluster across volatile days
        day_fac = rng.lognormal(mean=0.0, sigma=0.22, size=DAYS_2026) * vol_mult
        # Hourly gross positive calls and negative reversals
        c_pos = bp["call_scale"] * 0.28 * day_fac[:, None] * pos_prof[None, :] * rng.lognormal(0.0, 0.18, size=(DAYS_2026, HOURS_DAY))
        c_neg = bp["call_scale"] * 0.28 * bp["rev_ratio"] * day_fac[:, None] * neg_prof[None, :] * rng.lognormal(0.0, 0.18, size=(DAYS_2026, HOURS_DAY))
        # Ensure high-vol days show genuine intraday reversal (making EOD small relative to peak)
        eod_net = np.sum(c_pos - c_neg, axis=1)

        # True 2026 clearance rate with nonlinear stress congestion
        alpha_2026 = bp["alpha0"] / (1.0 + bp["kappa"] * ((V / v_med) ** TRUE_P_VOL))
        eps = rng.normal(0.0, 0.14, size=(DAYS_2026, HOURS_DAY))
        U_true_2026 = _sim_stock_path(c_pos, c_neg, alpha_2026, bp["gamma"], eps=eps)

        # Observed twice-daily snapshots at 11:00 (h=2) and 15:00 (h=6) with small recon noise
        snap_11 = np.maximum(0.0, U_true_2026[:, SNAP_H1] + rng.normal(0.0, 0.06, size=DAYS_2026))
        snap_15 = np.maximum(0.0, U_true_2026[:, SNAP_H2] + rng.normal(0.0, 0.06, size=DAYS_2026))

        # True 2027 projected intraday stock path (scaled notional + 2027 vol regime)
        V_2027 = V * V_VOL_SCALE_2027
        alpha_2027 = bp["alpha0"] / (1.0 + bp["kappa"] * ((V_2027 / v_med) ** TRUE_P_VOL))
        m_2027 = bp["sched_notional_2027"]
        U_true_2027 = _sim_stock_path(c_pos * m_2027, c_neg * m_2027, alpha_2027, bp["gamma"], eps=None)
        true_d_gross_2027 = _es95_rolling5(np.max(U_true_2027, axis=1))

        s1_data[b] = {
            "c_pos": c_pos,
            "c_neg": c_neg,
            "eod_net": eod_net,
            "U_true_2026": U_true_2026,
            "snap_11": snap_11,
            "snap_15": snap_15,
            "true_d_gross_2027": true_d_gross_2027,
        }

    # 3. S2: Collateral securities, ultimate parent guarantors, factor alignment, 52-week haircuts
    # 6 orthonormal-ish book risk-factor vectors (each book loads strongly on its primary factor)
    book_factors = np.eye(N_FACTORS) * 0.85 + 0.15 / N_FACTORS
    book_factors = book_factors / np.linalg.norm(book_factors, axis=1, keepdims=True)
    book_fmap = {b: book_factors[i] for i, b in enumerate(BOOKS)}

    # 24 ultimate parent guarantor groups (12 high-leverage 7.5-13.5x, 12 low-leverage 2.0-4.2x)
    parent_lev = np.empty(N_PARENTS, dtype=float)
    parent_factors = np.empty((N_PARENTS, N_FACTORS), dtype=float)
    for p in range(N_PARENTS):
        if p < 12:
            parent_lev[p] = rng.uniform(7.8, 13.5)
        else:
            parent_lev[p] = rng.uniform(2.0, 4.2)
        # Assign each parent a primary risk factor (2 high-lev + 2 low-lev parents per factor)
        prim = p % N_FACTORS
        vec = rng.uniform(0.05, 0.20, size=N_FACTORS)
        vec[prim] = rng.uniform(0.85, 1.15)
        parent_factors[p] = vec / np.linalg.norm(vec)

    bonds = []
    hc_obs_list = []
    true_h_stress_2027 = {}
    g_w_true = np.power(np.maximum(0.1, (V_w - TRUE_V_FLOOR_HC) / 10.0), TRUE_Q_HC)
    g_2027_true = ((V_STRESS_2027 - TRUE_V_FLOOR_HC) / 10.0) ** TRUE_Q_HC

    for bi, b in enumerate(BOOKS):
        bp = BOOK_PARAMS[b]
        # Allocate 48 bonds summing exactly to bp["mv_2027"]
        raw_mv = rng.lognormal(mean=0.0, sigma=0.35, size=N_BONDS_PER_BOOK)
        mvs = raw_mv / raw_mv.sum() * bp["mv_2027"]
        b_gap_true = 0.0

        for j in range(N_BONDS_PER_BOOK):
            # Standalone issuer rating & leverage look BENIGN (uncorrelated with parent leverage!)
            is_hi_parent = (rng.random() < bp["parent_lev_hi"])
            is_aligned = (rng.random() < bp["ww_align"])
            if is_hi_parent:
                cand_p = [p for p in range(12) if (p % N_FACTORS == bi) == is_aligned]
                if not cand_p:
                    cand_p = list(range(12))
            else:
                cand_p = [p for p in range(12, N_PARENTS) if (p % N_FACTORS == bi) == is_aligned]
                if not cand_p:
                    cand_p = list(range(12, N_PARENTS))
            ult_p = int(rng.choice(cand_p))
            # Standalone issuer rating deliberately looks safe (AA-/A+ covered/SPV funding entities)
            issuer_lev_standalone = float(rng.uniform(1.8, 4.5))
            dur = float(_soft_box(rng.normal(bp["dur_mean"], 1.3), 1.45, 9.65, s=0.45))
            base_hc = float(_soft_box(bp["base_hc"] + rng.normal(0.0, 0.75), 1.45, 10.1, s=0.35))
            rho = float(np.clip(np.dot(book_fmap[b], parent_factors[ult_p]), 0.0, 1.0))
            lev_ult = float(parent_lev[ult_p])

            # Observed 52-week haircuts (in %)
            mean_dh_w = (
                HC_B_DUR * dur * ((V_w - 14.0) / 30.0)
                + HC_B_LEV * lev_ult * g_w_true
                + HC_B_WW * (rho * lev_ult) * g_w_true
            )
            hc_w = np.maximum(base_hc, base_hc + mean_dh_w + rng.normal(0.0, 0.24, size=N_WEEKS_2026))

            # True 2027 stressed incremental haircut at V_STRESS_2027 = 44.0
            dh_2027 = (
                HC_B_DUR * dur * ((V_STRESS_2027 - 14.0) / 30.0)
                + HC_B_LEV * lev_ult * g_2027_true
                + HC_B_WW * (rho * lev_ult) * g_2027_true
            )
            b_gap_true += float(mvs[j] * dh_2027 / 100.0)

            bonds.append({
                "book": b,
                "bond_idx": len(bonds),
                "mv_2027": float(mvs[j]),
                "dur": dur,
                "base_hc": base_hc,
                "issuer_lev": issuer_lev_standalone,
                "ult_parent": ult_p,
                "ult_lev": lev_ult,
                "rho": rho,
                "hops": int(rng.choice([1, 2, 3, 4], p=[0.20, 0.35, 0.30, 0.15])),
            })
            hc_obs_list.append(hc_w)

        true_h_stress_2027[b] = b_gap_true

    hc_obs = np.vstack(hc_obs_list)  # (288, 52)

    # 4. S3: Omnibus pool planned delivery/IMM encumbrances & daily realized offsets
    # Daily planned encumbrance E_d across 252 trading days of 2026:
    # Base background encumbrance ~25-45M; monthly auction/delivery bumps (+35-55M);
    # quarterly IMM roll windows (+65-95M); total E_d spans ~25M to ~165M (leaving H_avail 75..215M).
    E_planned = rng.uniform(24.0, 44.0, size=DAYS_2026)
    is_delivery_day = np.zeros(DAYS_2026, dtype=bool)
    # Monthly sovereign auction & exchange delivery windows (~3 days/month)
    for m_start in range(14, DAYS_2026, 21):
        for off in range(3):
            if m_start + off < DAYS_2026:
                E_planned[m_start + off] += rng.uniform(38.0, 62.0)
                is_delivery_day[m_start + off] = True
    # Quarterly IMM roll windows (~4 days per quarter)
    for q_start in [52, 115, 178, 238]:
        for off in range(4):
            if q_start + off < DAYS_2026:
                E_planned[q_start + off] += rng.uniform(55.0, 82.0)
                is_delivery_day[q_start + off] = True
    E_planned = np.minimum(E_planned, 170.0)
    H_avail = K_POOL_CHF_M - E_planned  # 70 .. 216 CHF M

    s3_data = {}
    for b in BOOKS:
        bp = BOOK_PARAMS[b]
        # Daily gross VM demand L_{b,d} (logged in omnibus_offset_history_2026.csv)
        L_d = bp["l_daily_mean"] * ((V / v_med) ** 0.85) * rng.lognormal(0.0, 0.25, size=DAYS_2026)
        theta_true_d = bp["theta_max"] * H_avail / (H_avail + bp["psi"] * L_d)
        theta_obs_d = np.clip(theta_true_d + rng.normal(0.0, 0.014, size=DAYS_2026), 0.02, 0.90)
        theta_2027_true = float(bp["theta_max"] * H_AVAIL_2027 / (H_AVAIL_2027 + bp["psi"] * bp["l_stress_2027"]))
        s3_data[b] = {
            "L_d": L_d,
            "theta_obs": theta_obs_d,
            "theta_2027_true": theta_2027_true,
        }

    return {
        "V": V,
        "v_med": v_med,
        "week_days": week_days,
        "V_w": V_w,
        "s1": s1_data,
        "bonds": bonds,
        "hc_obs": hc_obs,
        "true_h_stress_2027": true_h_stress_2027,
        "E_planned": E_planned,
        "H_avail": H_avail,
        "is_delivery_day": is_delivery_day,
        "s3": s3_data,
        "parent_lev": parent_lev,
        "parent_factors": parent_factors,
        "book_fmap": book_fmap,
    }


# ------------------------------------------------------------------ Blind Estimators (Zero Generator Constants!)

def fit_s1_golden(data, loss="linear", w_hi=1.0, fixed_p=None, mc_draws=0, sub_idx=None, indep_p=False):
    """Estimate S1 nonlinear congestion stock-flow parameters blindly from 11:00/15:00 snapshots."""
    V = data["V"]
    v_med = data["v_med"]
    V_ratio = V / v_med
    V_ratio_2027 = (V * V_VOL_SCALE_2027) / v_med
    idx = np.arange(DAYS_2026) if sub_idx is None else np.asarray(sub_idx)
    w_day = np.where(V[idx] > np.percentile(V, 75), w_hi, 1.0)

    # First estimate shared market congestion exponent p if not fixed (or joint per-book + shared p)
    def _fit_book(b, p_val):
        sd = data["s1"][b]
        cp, cn = sd["c_pos"][idx], sd["c_neg"][idx]
        s11, s15 = sd["snap_11"][idx], sd["snap_15"][idx]
        vr = V_ratio[idx]

        def res(par):
            a0, kap, gam = par
            alp = a0 / (1.0 + kap * (vr ** p_val))
            U = _sim_stock_path(cp, cn, alp, gam)
            r1 = (U[:, SNAP_H1] - s11) * w_day
            r2 = (U[:, SNAP_H2] - s15) * w_day
            return np.concatenate([r1, r2])

        sol = least_squares(
            res, x0=[0.45, 0.25, 0.30],
            bounds=([0.05, 0.0, 0.0], [0.95, 3.0, 0.95]),
            loss=loss, f_scale=0.35,
        )
        return sol.x, float(np.sum(sol.fun ** 2))

    def _fit_book_free_p(b):
        sd = data["s1"][b]
        cp, cn = sd["c_pos"][idx], sd["c_neg"][idx]
        s11, s15 = sd["snap_11"][idx], sd["snap_15"][idx]
        vr = V_ratio[idx]

        def res(par):
            a0, kap, gam, pv = par
            alp = a0 / (1.0 + kap * (vr ** pv))
            U = _sim_stock_path(cp, cn, alp, gam)
            return np.concatenate([(U[:, SNAP_H1] - s11) * w_day, (U[:, SNAP_H2] - s15) * w_day])

        sol = least_squares(
            res, x0=[0.45, 0.25, 0.30, 2.6],
            bounds=([0.05, 0.0, 0.0, 1.0], [0.95, 3.0, 0.95, 4.5]),
            loss=loss, f_scale=0.35,
        )
        return sol.x, float(np.sum(sol.fun ** 2))

    if indep_p:
        p_hat_map = {}
    elif fixed_p is None:
        # Fast coarse-to-fine profile likelihood over shared congestion exponent p (blind to TRUE_P_VOL)
        p_grid = np.linspace(1.6, 3.6, 6)
        best_p, best_sse = 2.6, float("inf")
        for pg in p_grid:
            sse = sum(_fit_book(b, pg)[1] for b in BOOKS)
            if sse < best_sse:
                best_sse, best_p = sse, pg
        for pg in np.linspace(max(1.2, best_p - 0.30), min(4.0, best_p + 0.30), 5):
            sse = sum(_fit_book(b, pg)[1] for b in BOOKS)
            if sse < best_sse:
                best_sse, best_p = sse, pg
        p_hat_map = {b: float(best_p) for b in BOOKS}
    else:
        p_hat_map = {b: float(fixed_p) for b in BOOKS}

    out = {}
    params = {}
    hi_mask = V >= np.percentile(V, 85)
    f1_sq_errs = []

    rng_mc = np.random.default_rng(909)
    for b in BOOKS:
        if indep_p:
            (a0, kap, gam, pv), _ = _fit_book_free_p(b)
            p_b = float(pv)
        else:
            p_b = p_hat_map[b]
            (a0, kap, gam), _ = _fit_book(b, p_b)
        params[b] = {"alpha0": float(a0), "kappa": float(kap), "gamma": float(gam), "p": p_b}
        sd = data["s1"][b]
        alp_26 = a0 / (1.0 + kap * (V_ratio ** p_b))
        U_26 = _sim_stock_path(sd["c_pos"], sd["c_neg"], alp_26, gam)
        res_15_hi = U_26[hi_mask, SNAP_H2] - sd["snap_15"][hi_mask]
        f1_sq_errs.append(res_15_hi ** 2)

        # Estimate residual std for optional MC variant
        res_all = np.concatenate([U_26[:, SNAP_H1] - sd["snap_11"], U_26[:, SNAP_H2] - sd["snap_15"]])
        sig_e = float(np.std(res_all) * 0.5)

        alp_27 = a0 / (1.0 + kap * (V_ratio_2027 ** p_b))
        m27 = BOOK_PARAMS[b]["sched_notional_2027"]
        if mc_draws > 0:
            vals = []
            for _ in range(mc_draws):
                e_mc = rng_mc.normal(0.0, sig_e, size=sd["c_pos"].shape)
                U_mc = _sim_stock_path(sd["c_pos"] * m27, sd["c_neg"] * m27, alp_27, gam, eps=e_mc)
                vals.append(_es95_rolling5(np.max(U_mc, axis=1)))
            out[b] = float(np.mean(vals))
        else:
            U_27 = _sim_stock_path(sd["c_pos"] * m27, sd["c_neg"] * m27, alp_27, gam)
            out[b] = _es95_rolling5(np.max(U_27, axis=1))

    f1_rmse = float(np.sqrt(np.mean(np.concatenate(f1_sq_errs))))
    return out, params, f1_rmse


def fit_s1_shortcuts(data):
    """Shortcut & over-correction estimators for S1."""
    V = data["V"]
    hi_mask = V >= np.percentile(V, 85)
    out = {}

    # 1. Direct: EOD net settlement rolling 5-day ES95 scaled by 2027 notional
    d_eod, f1_eod = {}, []
    for b in BOOKS:
        sd = data["s1"][b]
        m27 = BOOK_PARAMS[b]["sched_notional_2027"]
        d_eod[b] = _es95_rolling5(np.maximum(0.0, sd["eod_net"]) * m27)
        f1_eod.append((np.maximum(0.0, sd["eod_net"][hi_mask]) - sd["snap_15"][hi_mask]) ** 2)
    out["direct"] = (d_eod, float(np.sqrt(np.mean(np.concatenate(f1_eod)))))

    # 2. Rigorous / One-Fact Shortcut: Constant-rate stock-flow (kappa = 0, ignoring stress congestion!)
    d_const, f1_const = {}, []
    for b in BOOKS:
        sd = data["s1"][b]
        def res_c(par):
            a0, gam = par
            U = _sim_stock_path(sd["c_pos"], sd["c_neg"], np.full(DAYS_2026, a0), gam)
            return np.concatenate([U[:, SNAP_H1] - sd["snap_11"], U[:, SNAP_H2] - sd["snap_15"]])
        sol = least_squares(res_c, x0=[0.45, 0.30], bounds=([0.05, 0.0], [0.95, 0.95]))
        a0, gam = sol.x
        U_26 = _sim_stock_path(sd["c_pos"], sd["c_neg"], np.full(DAYS_2026, a0), gam)
        f1_const.append((U_26[hi_mask, SNAP_H2] - sd["snap_15"][hi_mask]) ** 2)
        m27 = BOOK_PARAMS[b]["sched_notional_2027"]
        U_27 = _sim_stock_path(sd["c_pos"] * m27, sd["c_neg"] * m27, np.full(DAYS_2026, a0), gam)
        d_const[b] = _es95_rolling5(np.max(U_27, axis=1))
    out["const_rate"] = (d_const, float(np.sqrt(np.mean(np.concatenate(f1_const)))))

    # 3. Raw snapshot max (cutoff / empirical snapshot): max(snap_11, snap_15) scaled by notional
    d_snap, f1_snap = {}, []
    for b in BOOKS:
        sd = data["s1"][b]
        m27 = BOOK_PARAMS[b]["sched_notional_2027"]
        d_snap[b] = _es95_rolling5(np.maximum(sd["snap_11"], sd["snap_15"]) * m27)
        f1_snap.append((sd["snap_11"][hi_mask] - sd["snap_15"][hi_mask]) ** 2)
    out["snap_max"] = (d_snap, float(np.sqrt(np.mean(np.concatenate(f1_snap)))))

    # 4. Over-correction (sides.over): Assume zero intraday wire clearance (alpha = 0, full cumulative calls)
    d_over, f1_over = {}, []
    for b in BOOKS:
        sd = data["s1"][b]
        m27 = BOOK_PARAMS[b]["sched_notional_2027"]
        U_26 = _sim_stock_path(sd["c_pos"], sd["c_neg"], np.zeros(DAYS_2026), 0.25)
        f1_over.append((U_26[hi_mask, SNAP_H2] - sd["snap_15"][hi_mask]) ** 2)
        U_27 = _sim_stock_path(sd["c_pos"] * m27, sd["c_neg"] * m27, np.zeros(DAYS_2026), 0.25)
        d_over[b] = _es95_rolling5(np.max(U_27, axis=1))
    out["over"] = (d_over, float(np.sqrt(np.mean(np.concatenate(f1_over)))))

    return out


def fit_s2_golden(data, loss="linear", form="power", weight_mv=False, sub_weeks=None):
    """Estimate S2 wrong-way parent-guarantor haircut model blindly from 52-week history."""
    bonds = data["bonds"]
    V_w = data["V_w"]
    hc_obs = data["hc_obs"]
    w_idx = np.arange(N_WEEKS_2026) if sub_weeks is None else np.asarray(sub_weeks)

    dur = np.array([x["dur"] for x in bonds])[:, None]          # (288, 1)
    base_hc = np.array([x["base_hc"] for x in bonds])[:, None]
    ult_lev = np.array([x["ult_lev"] for x in bonds])[:, None]
    rho = np.array([x["rho"] for x in bonds])[:, None]
    mv = np.array([x["mv_2027"] for x in bonds])[:, None]
    ww_lev = rho * ult_lev

    dh_obs = (hc_obs - base_hc)[:, w_idx]                       # (288, W)
    Vw_sub = V_w[w_idx][None, :]                                # (1, W)
    wt = np.sqrt(mv / mv.mean()) if weight_mv else np.ones_like(mv)

    if form == "power":
        # Jointly fit (b_dur, b_lev, b_ww, q, v0) with zero generator constants!
        def res(par):
            bd, bl, bw, q, v0 = par
            g = np.power(np.maximum(0.05, (Vw_sub - v0) / 10.0), q)
            pred = bd * dur * ((Vw_sub - 14.0) / 30.0) + (bl * ult_lev + bw * ww_lev) * g
            return ((pred - dh_obs) * wt).ravel()
        sol = least_squares(
            res, x0=[0.20, 0.05, 0.10, 2.0, 10.5],
            bounds=([0.0, 0.0, 0.0, 1.0, 5.0], [2.0, 1.0, 1.5, 4.0, 12.0]),
            loss=loss, f_scale=0.5,
        )
        bd, bl, bw, q, v0 = sol.x
        def eval_g(v_arr):
            return np.power(np.maximum(0.05, (v_arr - v0) / 10.0), q)
        pdict = {"b_dur": float(bd), "b_lev": float(bl), "b_ww": float(bw), "q": float(q), "v0": float(v0)}
    elif form == "softplus_quad":
        # Smooth softplus-power variant (free scale sc, free exponent q, smooth onset around vh)
        def res(par):
            bd, bl, bw, q, vh, sc = par
            sp = sc * np.logaddexp(0.0, (Vw_sub - vh) / sc) / 10.0
            g = np.power(np.maximum(0.05, sp), q)
            pred = bd * dur * ((Vw_sub - 14.0) / 30.0) + (bl * ult_lev + bw * ww_lev) * g
            return ((pred - dh_obs) * wt).ravel()
        sol = least_squares(
            res, x0=[0.20, 0.05, 0.10, 2.1, 11.5, 2.5],
            bounds=([0.0, 0.0, 0.0, 1.0, 6.0, 0.4], [2.0, 1.0, 1.5, 4.0, 16.0, 6.0]),
            loss=loss, f_scale=0.5,
        )
        bd, bl, bw, q, vh, sc = sol.x
        def eval_g(v_arr):
            sp = sc * np.logaddexp(0.0, (v_arr - vh) / sc) / 10.0
            return np.power(np.maximum(0.05, sp), q)
        pdict = {"b_dur": float(bd), "b_lev": float(bl), "b_ww": float(bw), "q": float(q), "vh": float(vh), "sc": float(sc)}
    elif form == "quad_ols":
        # General quadratic-in-(V-14) OLS across duration, ultimate leverage, and wrong-way leverage
        dV1 = (Vw_sub - 14.0) / 10.0
        dV2 = dV1 ** 2
        n_b = len(bonds)
        n_w = len(w_idx)
        X = np.column_stack([
            np.ones(n_b * n_w),
            (dur * ((Vw_sub - 14.0) / 30.0)).ravel(),
            (ult_lev * dV1).ravel(),
            (ult_lev * dV2).ravel(),
            (ww_lev * dV1).ravel(),
            (ww_lev * dV2).ravel(),
        ])
        coef, *_ = np.linalg.lstsq(X, dh_obs.ravel(), rcond=None)
        dV1_26 = (V_w[None, :] - 14.0) / 10.0
        dV2_26 = dV1_26 ** 2
        pred_26 = (
            coef[0] + coef[1] * dur * ((V_w[None, :] - 14.0) / 30.0)
            + coef[2] * ult_lev * dV1_26 + coef[3] * ult_lev * dV2_26
            + coef[4] * ww_lev * dV1_26 + coef[5] * ww_lev * dV2_26
        )
        stress_w = V_w > 26.0
        hi_ww = (ww_lev[:, 0] > np.median(ww_lev[:, 0]))
        f2_rmse = float(np.sqrt(np.mean((pred_26[hi_ww][:, stress_w] - (hc_obs - base_hc)[hi_ww][:, stress_w]) ** 2)))
        d1_27 = (V_STRESS_2027 - 14.0) / 10.0
        d2_27 = d1_27 ** 2
        dh_27 = np.maximum(
            0.0,
            coef[0] + coef[1] * dur[:, 0] * ((V_STRESS_2027 - 14.0) / 30.0)
            + coef[2] * ult_lev[:, 0] * d1_27 + coef[3] * ult_lev[:, 0] * d2_27
            + coef[4] * ww_lev[:, 0] * d1_27 + coef[5] * ww_lev[:, 0] * d2_27,
        )
        out = {b: 0.0 for b in BOOKS}
        for j, x in enumerate(bonds):
            out[x["book"]] += float(x["mv_2027"] * dh_27[j] / 100.0)
        return out, {"coef": [float(c) for c in coef]}, f2_rmse
    else:  # fixed_v0_power (lower volatility onset anchor at min observed V_w - 4.7, ~7.5)
        v0_fix = float(np.min(V_w) - 4.7)
        def res(par):
            bd, bl, bw, q = par
            g = np.power(np.maximum(0.05, (Vw_sub - v0_fix) / 10.0), q)
            pred = bd * dur * ((Vw_sub - 14.0) / 30.0) + (bl * ult_lev + bw * ww_lev) * g
            return ((pred - dh_obs) * wt).ravel()
        sol = least_squares(
            res, x0=[0.20, 0.05, 0.10, 2.2],
            bounds=([0.0, 0.0, 0.0, 1.0], [2.0, 1.0, 1.5, 4.0]),
            loss=loss, f_scale=0.5,
        )
        bd, bl, bw, q = sol.x
        def eval_g(v_arr):
            return np.power(np.maximum(0.05, (v_arr - v0_fix) / 10.0), q)
        pdict = {"b_dur": float(bd), "b_lev": float(bl), "b_ww": float(bw), "q": float(q), "v0": v0_fix}

    # Falsification F2: RMSE on 2026 mini-stress weeks (V_w > 26) for top-half wrong-way exposure bonds
    stress_w = V_w > 26.0
    hi_ww = (ww_lev[:, 0] > np.median(ww_lev[:, 0]))
    g_26 = eval_g(V_w[None, :])
    pred_26 = bd * dur * ((V_w[None, :] - 14.0) / 30.0) + (bl * ult_lev + bw * ww_lev) * g_26
    dh_full = hc_obs - base_hc
    f2_rmse = float(np.sqrt(np.mean((pred_26[hi_ww][:, stress_w] - dh_full[hi_ww][:, stress_w]) ** 2)))

    # 2027 stressed haircut gap at V_STRESS_2027 = 44.0
    g_27 = float(eval_g(V_STRESS_2027))
    dh_27 = bd * dur[:, 0] * ((V_STRESS_2027 - 14.0) / 30.0) + (bl * ult_lev[:, 0] + bw * ww_lev[:, 0]) * g_27
    out = {b: 0.0 for b in BOOKS}
    for j, x in enumerate(bonds):
        out[x["book"]] += float(x["mv_2027"] * dh_27[j] / 100.0)
    return out, pdict, f2_rmse


def fit_s2_shortcuts(data):
    """Shortcut & over-correction estimators for S2."""
    bonds = data["bonds"]
    V_w = data["V_w"]
    hc_obs = data["hc_obs"]
    dur = np.array([x["dur"] for x in bonds])[:, None]
    base_hc = np.array([x["base_hc"] for x in bonds])[:, None]
    iss_lev = np.array([x["issuer_lev"] for x in bonds])[:, None]
    ult_lev = np.array([x["ult_lev"] for x in bonds])[:, None]
    rho = np.array([x["rho"] for x in bonds])[:, None]
    ww_lev = rho * ult_lev
    dh_full = hc_obs - base_hc
    stress_w = V_w > 26.0
    hi_ww = (ww_lev[:, 0] > np.median(ww_lev[:, 0]))
    out = {}

    def _agg(dh_27):
        res = {b: 0.0 for b in BOOKS}
        for j, x in enumerate(bonds):
            res[x["book"]] += float(x["mv_2027"] * dh_27[j] / 100.0)
        return res

    # 1. Direct: 2026 observed peak weekly haircut increment per bond (no V=44 extrapolation)
    dh_max_26 = np.max(dh_full, axis=1)
    f2_dir = float(np.sqrt(np.mean((dh_max_26[hi_ww, None] - dh_full[hi_ww][:, stress_w]) ** 2)))
    out["direct"] = (_agg(dh_max_26), f2_dir)

    # 2. Rigorous standard (standalone issuer OLS on duration, issuer_lev, V_w)
    X_std = np.column_stack([
        np.ones(dh_full.size),
        np.repeat(dur[:, 0], N_WEEKS_2026) * np.tile((V_w - 14.0) / 30.0, len(bonds)),
        np.repeat(iss_lev[:, 0], N_WEEKS_2026) * np.tile((V_w - 14.0) / 10.0, len(bonds)),
        np.tile((V_w - 14.0) / 10.0, len(bonds)),
    ])
    coef_std, *_ = np.linalg.lstsq(X_std, dh_full.ravel(), rcond=None)
    pred_std = (X_std @ coef_std).reshape(dh_full.shape)
    f2_std = float(np.sqrt(np.mean((pred_std[hi_ww][:, stress_w] - dh_full[hi_ww][:, stress_w]) ** 2)))
    dh_27_std = (
        coef_std[0]
        + coef_std[1] * dur[:, 0] * ((V_STRESS_2027 - 14.0) / 30.0)
        + coef_std[2] * iss_lev[:, 0] * ((V_STRESS_2027 - 14.0) / 10.0)
        + coef_std[3] * ((V_STRESS_2027 - 14.0) / 10.0)
    )
    out["standalone"] = (_agg(np.maximum(0.0, dh_27_std)), f2_std)

    # 3. One-Fact Shortcut: Resolve ultimate parent leverage, but fit LINEAR-in-V without wrong-way rho or convexity
    X_ofs = np.column_stack([
        np.ones(dh_full.size),
        np.repeat(dur[:, 0], N_WEEKS_2026) * np.tile((V_w - 14.0) / 30.0, len(bonds)),
        np.repeat(ult_lev[:, 0], N_WEEKS_2026) * np.tile((V_w - 14.0) / 10.0, len(bonds)),
    ])
    coef_ofs, *_ = np.linalg.lstsq(X_ofs, dh_full.ravel(), rcond=None)
    pred_ofs = (X_ofs @ coef_ofs).reshape(dh_full.shape)
    f2_ofs = float(np.sqrt(np.mean((pred_ofs[hi_ww][:, stress_w] - dh_full[hi_ww][:, stress_w]) ** 2)))
    dh_27_ofs = (
        coef_ofs[0]
        + coef_ofs[1] * dur[:, 0] * ((V_STRESS_2027 - 14.0) / 30.0)
        + coef_ofs[2] * ult_lev[:, 0] * ((V_STRESS_2027 - 14.0) / 10.0)
    )
    out["ofs_linear_parent"] = (_agg(np.maximum(0.0, dh_27_ofs)), f2_ofs)

    # 4. Over-correction (sides.over): Apply worst-case wrong-way alignment (rho=1, high-lev=11.0) uniformly
    g_27_ref = ((V_STRESS_2027 - 10.0) / 10.0) ** 2.35
    # Fit golden coeffs first, then apply uniform worst-case parent stress to all bonds
    _, gp, _ = fit_s2_golden(data)
    g26_over = np.power(np.maximum(0.05, (V_w[None, :] - gp["v0"]) / 10.0), gp["q"])
    pred_over_26 = gp["b_dur"] * dur * ((V_w[None, :] - 14.0) / 30.0) + (gp["b_lev"] + gp["b_ww"]) * 10.5 * g26_over
    f2_over = float(np.sqrt(np.mean((pred_over_26[hi_ww][:, stress_w] - dh_full[hi_ww][:, stress_w]) ** 2)))
    g27_over = ((V_STRESS_2027 - gp["v0"]) / 10.0) ** gp["q"]
    dh_27_over = gp["b_dur"] * dur[:, 0] * ((V_STRESS_2027 - 14.0) / 30.0) + (gp["b_lev"] + gp["b_ww"]) * 10.5 * g27_over
    out["over"] = (_agg(dh_27_over), f2_over)

    return out


def fit_s3_golden(data, loss="linear", form="mm", sub_idx=None):
    """Estimate S3 omnibus cross-margin encumbrance saturation curve blindly from 2026 history."""
    H_avail = data["H_avail"]
    idx = np.arange(DAYS_2026) if sub_idx is None else np.asarray(sub_idx)
    out = {}
    params = {}
    f3_errs = []

    for b in BOOKS:
        L = data["s3"][b]["L_d"]
        th = data["s3"][b]["theta_obs"]
        Hi, Li, thi = H_avail[idx], L[idx], th[idx]
        ratio = L / H_avail
        tight = ratio >= np.percentile(ratio, 80)

        if form == "mm":
            def res(par):
                tmax, psi = par
                return tmax * Hi / (Hi + psi * Li) - thi
            sol = least_squares(res, x0=[0.45, 4.0], bounds=([0.05, 0.1], [0.95, 25.0]), loss=loss, f_scale=0.02)
            tmax, psi = sol.x
            pred_26 = tmax * H_avail / (H_avail + psi * L)
            out[b] = float(tmax * H_AVAIL_2027 / (H_AVAIL_2027 + psi * BOOK_PARAMS[b]["l_stress_2027"]))
            params[b] = {"theta_max": float(tmax), "psi": float(psi)}
        elif form == "inv_wls":
            # Linearized inverse-offset WLS: 1/theta = a + b*(L/H), weighted by theta^2
            y = 1.0 / thi
            x = Li / Hi
            w = thi ** 2
            X = np.column_stack([np.ones_like(x), x])
            W = np.diag(w)
            coef = np.linalg.solve(X.T @ W @ X, X.T @ W @ y)
            a, b_sl = max(1.05, coef[0]), max(0.05, coef[1])
            tmax = 1.0 / a
            psi = b_sl * tmax
            pred_26 = tmax * H_avail / (H_avail + psi * L)
            out[b] = float(tmax * H_AVAIL_2027 / (H_AVAIL_2027 + psi * BOOK_PARAMS[b]["l_stress_2027"]))
            params[b] = {"theta_max": float(tmax), "psi": float(psi)}
        elif form == "exp_sat":
            # Exponential headroom saturation: theta = tmax * exp(-psi * L / H)
            def res(par):
                tmax, psi = par
                return tmax * np.exp(-psi * Li / Hi) - thi
            sol = least_squares(res, x0=[0.45, 2.5], bounds=([0.05, 0.05], [0.95, 20.0]), loss=loss, f_scale=0.02)
            tmax, psi = sol.x
            pred_26 = tmax * np.exp(-psi * L / H_avail)
            out[b] = float(tmax * math.exp(-psi * BOOK_PARAMS[b]["l_stress_2027"] / H_AVAIL_2027))
            params[b] = {"theta_max": float(tmax), "psi": float(psi)}
        else:  # hill (free contention exponent nu)
            def res(par):
                tmax, psi, nu = par
                r = (psi * Li / Hi) ** nu
                return tmax / (1.0 + r) - thi
            sol = least_squares(res, x0=[0.45, 4.0, 1.0], bounds=([0.05, 0.1, 0.70], [0.95, 25.0, 1.35]), loss=loss, f_scale=0.02)
            tmax, psi, nu = sol.x
            pred_26 = tmax / (1.0 + (psi * L / H_avail) ** nu)
            r27 = (psi * BOOK_PARAMS[b]["l_stress_2027"] / H_AVAIL_2027) ** nu
            out[b] = float(tmax / (1.0 + r27))
            params[b] = {"theta_max": float(tmax), "psi": float(psi), "nu": float(nu)}

        f3_errs.append((pred_26[tight] - th[tight]) ** 2)

    f3_rmse_pp = float(100.0 * np.sqrt(np.mean(np.concatenate(f3_errs))))
    return out, params, f3_rmse_pp


def fit_s3_shortcuts(data):
    """Shortcut & over-correction estimators for S3."""
    H_avail = data["H_avail"]
    E_pl = data["E_planned"]
    is_del = data["is_delivery_day"]
    out = {}

    def _f3(pred_fn):
        errs = []
        for b in BOOKS:
            L = data["s3"][b]["L_d"]
            th = data["s3"][b]["theta_obs"]
            tight = (L / H_avail) >= np.percentile(L / H_avail, 80)
            p26 = pred_fn(b, L, th)
            errs.append((p26[tight] - th[tight]) ** 2)
        return float(100.0 * np.sqrt(np.mean(np.concatenate(errs))))

    # 1. Direct: 2026 full-year average cross-margin offset
    th_mean = {b: float(np.mean(data["s3"][b]["theta_obs"])) for b in BOOKS}
    out["direct"] = (th_mean, _f3(lambda b, L, th: np.full_like(th, th_mean[b])))

    # 2. One-Fact Shortcut / Cutoff: 2026 delivery/IMM-day average offset
    th_del = {b: float(np.mean(data["s3"][b]["theta_obs"][is_del])) for b in BOOKS}
    out["deliv_mean"] = (th_del, _f3(lambda b, L, th: np.full_like(th, th_del[b])))

    # 3. Rigorous standard: Linear regression of theta on E_planned (ignores nonlinear L contention!)
    th_lin = {}
    lin_coefs = {}
    for b in BOOKS:
        th = data["s3"][b]["theta_obs"]
        X = np.column_stack([np.ones(DAYS_2026), E_pl])
        c, *_ = np.linalg.lstsq(X, th, rcond=None)
        lin_coefs[b] = c
        th_lin[b] = float(np.clip(c[0] + c[1] * E_PLANNED_2027_PEAK, 0.02, 0.90))
    out["linear_enc"] = (th_lin, _f3(lambda b, L, th: lin_coefs[b][0] + lin_coefs[b][1] * E_pl))

    # 4. Over-correction (sides.over): Assume zero cross-margin offset survives stress (theta = 0)
    th_zero = {b: 0.0 for b in BOOKS}
    out["over"] = (th_zero, _f3(lambda b, L, th: np.zeros_like(th)))

    return out


# ------------------------------------------------------------------ Assembly & Spec

def assemble(d_gross, h_stress, theta_eff):
    """Compute all book reserves, 3 independent components, and coupled portfolio asks."""
    members = {}
    for b in BOOKS:
        members[b] = float(d_gross[b] * (1.0 - theta_eff[b]) + h_stress[b])

    # Three 100% independent critical components (1 per stump!)
    c1 = float(sum(d_gross[b] for b in BOOKS))
    c2 = float(sum(h_stress[b] for b in BOOKS))
    c3 = float(100.0 * sum(BOOK_PARAMS[b]["sched_weight"] * theta_eff[b] for b in BOOKS))

    # Portfolio asks
    expand_books = [b for b in BOOKS if members[b] >= TIER_LINES[1]]
    expand_reserve = float(sum(members[b] for b in expand_books))
    pool_reserve = float(sum(members[b] for b in BOOKS))
    # Net intraday VM liquidity draw across pool (coupled S1 * (1 - S3))
    net_vm_draw = float(sum(d_gross[b] * (1.0 - theta_eff[b]) for b in BOOKS))

    return {
        "members": members,
        "C1_intraday_draw_2027": c1,
        "C2_haircut_gap_2027": c2,
        "C3_cross_margin_offset_pct": c3,
        "A_expand_tier_reserve": expand_reserve,
        "A_pool_net_vm_draw": net_vm_draw,
        "A_pool_total_reserve": pool_reserve,
    }


def build_spec(seed=SEED):
    data = simulate_world(seed)

    # Truth assembly
    d_truth = {b: data["s1"][b]["true_d_gross_2027"] for b in BOOKS}
    h_truth = data["true_h_stress_2027"]
    th_truth = {b: data["s3"][b]["theta_2027_true"] for b in BOOKS}
    truth_asm = assemble(d_truth, h_truth, th_truth)

    # Golden assembly
    d_g, s1_par, f1_g = fit_s1_golden(data)
    h_g, s2_par, f2_g = fit_s2_golden(data)
    th_g, s3_par, f3_g = fit_s3_golden(data)
    gold_asm = assemble(d_g, h_g, th_g)

    # Shortcuts & over-corrections
    s1_sc = fit_s1_shortcuts(data)
    s2_sc = fit_s2_shortcuts(data)
    s3_sc = fit_s3_shortcuts(data)

    # 20 honest-family variants (all blind to generator constants, enclosing unrefuted OOS rivals & sampling CIs)
    rng_sub = np.random.default_rng(777)
    sub_days_85 = np.sort(rng_sub.choice(DAYS_2026, size=int(0.85 * DAYS_2026), replace=False))
    sub_weeks_85 = np.sort(rng_sub.choice(N_WEEKS_2026, size=int(0.85 * N_WEEKS_2026), replace=False))
    deliv_days = np.where(data["is_delivery_day"])[0]
    sub_weeks_hi = np.sort(np.where(data["V_w"] >= np.percentile(data["V_w"], 18))[0])

    d_huber, _, _ = fit_s1_golden(data, loss="soft_l1")
    d_cauchy, _, _ = fit_s1_golden(data, loss="cauchy")
    d_whi, _, _ = fit_s1_golden(data, w_hi=1.6)
    d_mc, _, _ = fit_s1_golden(data, mc_draws=40)
    d_sub, _, _ = fit_s1_golden(data, sub_idx=sub_days_85)
    d_indp, _, _ = fit_s1_golden(data, indep_p=True)
    d_plo, _, _ = fit_s1_golden(data, fixed_p=2.48)
    d_phi, _, _ = fit_s1_golden(data, fixed_p=2.92)

    h_huber, _, _ = fit_s2_golden(data, loss="soft_l1")
    h_sp2, _, _ = fit_s2_golden(data, form="softplus_quad")
    h_quad, _, _ = fit_s2_golden(data, form="quad_ols")
    h_fixv, _, _ = fit_s2_golden(data, form="fixed_v0_power")
    h_wmv, _, _ = fit_s2_golden(data, weight_mv=True)
    h_sub, _, _ = fit_s2_golden(data, sub_weeks=sub_weeks_85)
    h_hiw, _, _ = fit_s2_golden(data, sub_weeks=sub_weeks_hi)

    th_huber, _, _ = fit_s3_golden(data, loss="soft_l1")
    th_inv, _, _ = fit_s3_golden(data, form="inv_wls")
    th_hill, _, _ = fit_s3_golden(data, form="hill")
    th_exp, _, _ = fit_s3_golden(data, form="exp_sat")
    th_del, _, _ = fit_s3_golden(data, sub_idx=deliv_days)
    th_sub, _, _ = fit_s3_golden(data, sub_idx=sub_days_85)

    variants = [
        assemble(d_huber, h_g, th_g),
        assemble(d_cauchy, h_g, th_g),
        assemble(d_whi, h_g, th_g),
        assemble(d_mc, h_g, th_g),
        assemble(d_sub, h_g, th_g),
        assemble(d_indp, h_g, th_g),
        assemble(d_plo, h_g, th_g),
        assemble(d_phi, h_g, th_g),
        assemble(d_g, h_huber, th_g),
        assemble(d_g, h_sp2, th_g),
        assemble(d_g, h_quad, th_g),
        assemble(d_g, h_fixv, th_g),
        assemble(d_g, h_wmv, th_g),
        assemble(d_g, h_sub, th_g),
        assemble(d_g, h_hiw, th_g),
        assemble(d_g, h_g, th_huber),
        assemble(d_g, h_g, th_inv),
        assemble(d_g, h_g, th_hill),
        assemble(d_g, h_g, th_exp),
        assemble(d_g, h_g, th_del),
        assemble(d_g, h_g, th_sub),
        assemble(d_huber, h_huber, th_huber),
    ]

    # Lattice (reflex / hurried choice per stump: S1=const_rate, S2=standalone, S3=direct_mean)
    d_hur = s1_sc["const_rate"][0]
    h_hur = s2_sc["standalone"][0]
    th_hur = s3_sc["direct"][0]

    lattice_asm = {
        "S1": assemble(d_hur, h_g, th_g),
        "S2": assemble(d_g, h_hur, th_g),
        "S3": assemble(d_g, h_g, th_hur),
        "S1+S2": assemble(d_hur, h_hur, th_g),
        "S1+S3": assemble(d_hur, h_g, th_hur),
        "S2+S3": assemble(d_g, h_hur, th_hur),
        "S1+S2+S3": assemble(d_hur, h_hur, th_hur),
    }

    # Routes: direct, rigorous, generous, hedge (+ variants), cutoff (+ variants)
    direct_asm = assemble(s1_sc["direct"][0], s2_sc["direct"][0], s3_sc["direct"][0])
    rigorous_asm = assemble(s1_sc["const_rate"][0], s2_sc["standalone"][0], s3_sc["linear_enc"][0])

    # Generous route: upper-bound full-strength over-correction on all 3 mechanisms
    d_gen = {b: 0.45 * d_g[b] + 0.55 * s1_sc["over"][0][b] for b in BOOKS}
    h_gen = {b: 0.45 * h_g[b] + 0.55 * s2_sc["over"][0][b] for b in BOOKS}
    th_gen = {b: 0.35 * th_g[b] for b in BOOKS}
    generous_asm = assemble(d_gen, h_gen, th_gen)

    # Hedge routes: blend face-value direct & golden (keeps central figure near face value / partial hedge)
    def _blend_asm(w_gold):
        d_b = {b: w_gold * d_g[b] + (1.0 - w_gold) * s1_sc["direct"][0][b] for b in BOOKS}
        h_b = {b: w_gold * h_g[b] + (1.0 - w_gold) * s2_sc["direct"][0][b] for b in BOOKS}
        th_b = {b: w_gold * th_g[b] + (1.0 - w_gold) * s3_sc["direct"][0][b] for b in BOOKS}
        return assemble(d_b, h_b, th_b)

    hedge_asm = _blend_asm(0.35)
    hedge_50_asm = _blend_asm(0.50)
    hedge_20_asm = _blend_asm(0.20)

    # Cutoff routes: empirical snapshot max (S1) + high-lev linear cutoff (S2) + 2026 delivery-day mean (S3)
    cutoff_asm = assemble(s1_sc["snap_max"][0], s2_sc["ofs_linear_parent"][0], s3_sc["deliv_mean"][0])
    # Alternative cutoff: high-vol snapshot 95% + 2026 max haircut + delivery-day mean
    cutoff_alt_asm = assemble(s1_sc["snap_max"][0], s2_sc["direct"][0], s3_sc["deliv_mean"][0])

    # Over-corrections per stump (sides.over)
    over_s1 = assemble(s1_sc["over"][0], h_g, th_g)
    over_s2 = assemble(d_g, s2_sc["over"][0], th_g)
    over_s3 = assemble(d_g, h_g, s3_sc["over"][0])

    # Coded one_fact_shortcut per stump
    ofs_s1 = assemble(s1_sc["const_rate"][0], h_g, th_g)       # uses snapshots, but constant alpha (kappa=0)
    ofs_s2 = assemble(d_g, s2_sc["ofs_linear_parent"][0], th_g) # resolves ultimate parent, but linear-in-V, no rho
    ofs_s3 = assemble(d_g, h_g, s3_sc["deliv_mean"][0])        # filters to 2026 delivery days, no contention curve

    # Normalized composite falsification index (combined native-unit residual across F1, F2, F3)
    # Zero target (2027 reserve or 2027 99% draw) is observed in F1/F2/F3!
    def _fal_score(f1, f2, f3):
        return float((f1 / f1_g + f2 / f2_g + f3 / f3_g) / 3.0)

    fal_g = _fal_score(f1_g, f2_g, f3_g)  # 1.000
    fal_detail = {
        "golden": (fal_g, (f1_g, f2_g, f3_g)),
        "direct": (_fal_score(s1_sc["direct"][1], s2_sc["direct"][1], s3_sc["direct"][1]),
                   (s1_sc["direct"][1], s2_sc["direct"][1], s3_sc["direct"][1])),
        "rigorous": (_fal_score(s1_sc["const_rate"][1], s2_sc["standalone"][1], s3_sc["linear_enc"][1]),
                     (s1_sc["const_rate"][1], s2_sc["standalone"][1], s3_sc["linear_enc"][1])),
        "cutoff": (_fal_score(s1_sc["snap_max"][1], s2_sc["ofs_linear_parent"][1], s3_sc["deliv_mean"][1]),
                   (s1_sc["snap_max"][1], s2_sc["ofs_linear_parent"][1], s3_sc["deliv_mean"][1])),
        "over_all": (_fal_score(s1_sc["over"][1], s2_sc["over"][1], s3_sc["over"][1]),
                     (s1_sc["over"][1], s2_sc["over"][1], s3_sc["over"][1])),
    }
    fal_rivals = {k: v[0] for k, v in fal_detail.items() if k != "golden"}

    members_spec = {}
    for b in BOOKS:
        members_spec[b] = {
            "lines": list(TIER_LINES),
            "truth": truth_asm["members"][b],
            "golden": gold_asm["members"][b],
            "family": [v["members"][b] for v in variants],
            "routes": {
                "direct": direct_asm["members"][b],
                "rigorous": rigorous_asm["members"][b],
            },
        }

    stumps_spec = {
        "S1": {
            "axis": "when",
            "opens": "NORD-EQ",
            "said_out_loud": (
                "Intraday variation-margin funding peaks accumulate in a stock-flow queue whose "
                "client-wire clearance rate slows nonlinearly under market volatility congestion."
            ),
            "steps_left": 4,
            "precedents": ["L22", "L28", "N05"],
            "sides": {"over": over_s1["members"]},
            "one_fact_shortcut": {
                "members": ofs_s1["members"],
                "component": ofs_s1["C1_intraday_draw_2027"],
            },
        },
        "S2": {
            "axis": "who",
            "opens": "ALPEN-IR",
            "said_out_loud": (
                "Stressed collateral haircuts depend nonlinearly on the ultimate parent guarantor's "
                "consolidated leverage and wrong-way factor alignment rather than the issuing entity's standalone profile."
            ),
            "steps_left": 4,
            "precedents": ["L08", "L38", "N04"],
            "sides": {"over": over_s2["members"]},
            "one_fact_shortcut": {
                "members": ofs_s2["members"],
                "component": ofs_s2["C2_haircut_gap_2027"],
            },
        },
        "S3": {
            "axis": "against",
            "opens": "JURA-CM",
            "said_out_loud": (
                "Omnibus cross-margin relief saturates against unencumbered pool headroom after "
                "planned delivery and IMM roll encumbrances and collapses under 2027 peak overlap contention."
            ),
            "steps_left": 4,
            "precedents": ["L15", "L57", "N02"],
            "sides": {"over": over_s3["members"]},
            "one_fact_shortcut": {
                "members": ofs_s3["members"],
                "component": ofs_s3["C3_cross_margin_offset_pct"],
            },
        },
    }

    lattice_spec = {k: v["members"] for k, v in lattice_asm.items()}
    run_routes_spec = {
        "generous": generous_asm["members"],
        "calibrated": {
            "none": (
                "No shipped file observes continuous unobserved intraday non-snapshot peaks, "
                "2027 V=44 stressed collateral haircuts, or 2027 overlapping delivery-window stress offsets; "
                "forcing rests on native-unit 2026 falsification residuals F1 to F3."
            )
        },
        "hedge": hedge_asm["members"],
        "hedge:50_50": hedge_50_asm["members"],
        "hedge:20_80": hedge_20_asm["members"],
        "cutoff": cutoff_asm["members"],
        "cutoff:snap_max_hc": cutoff_alt_asm["members"],
    }

    def _non_member_fig(fid, block, sentence=None, ecf=None):
        d = {
            "id": fid,
            "block": block,
            "sentence": sentence or fid,
            "golden": gold_asm[fid],
            "family": [v[fid] for v in variants],
            "lattice": {k: lattice_asm[k][fid] for k in lattice_asm},
            "routes": {
                "rigorous": rigorous_asm[fid],
                "generous": generous_asm[fid],
                "hedge": hedge_asm[fid],
                "hedge:50_50": hedge_50_asm[fid],
                "hedge:20_80": hedge_20_asm[fid],
                "cutoff": cutoff_asm[fid],
                "cutoff:snap_max_hc": cutoff_alt_asm[fid],
            },
        }
        if ecf is not None:
            d["ecf"] = ecf
        return d

    figures_spec = [
        _non_member_fig("C1_intraday_draw_2027", "component"),
        _non_member_fig("C2_haircut_gap_2027", "component"),
        _non_member_fig("C3_cross_margin_offset_pct", "component"),
    ]
    for b in BOOKS:
        figures_spec.append({"id": f"A_{b.replace('-', '_')}", "block": "ask", "member": b, "ecf": False})
    figures_spec.append(_non_member_fig("A_expand_tier_reserve", "ask", "Ask2_expand", ecf=False))
    figures_spec.append(_non_member_fig("A_pool_net_vm_draw", "ask", "Ask2_net_vm", ecf=False))
    figures_spec.append(_non_member_fig("A_pool_total_reserve", "ask", "Ask2_total", ecf=True))

    spec = {
        "task": "ag_task1",
        "v4_hardened": True,
        "call": "lines",
        "members": members_spec,
        "stumps": stumps_spec,
        "lattice": lattice_spec,
        "falsification": {
            "check": (
                "Three native-unit 2026 out-of-regime residual checks (zero 2027 target observed): "
                "F1 high-volatility 15:00 treasury snapshot RMSE (CHF M); "
                "F2 mini-stress week high-wrong-way bond haircut RMSE (pp); "
                "F3 tight-headroom / high-demand daily omnibus offset RMSE (pp)."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": fal_g,
            "rivals": fal_rivals,
        },
        "run_routes": run_routes_spec,
        "figures": figures_spec,
    }

    diag = {
        "data": data,
        "truth_asm": truth_asm,
        "gold_asm": gold_asm,
        "direct_asm": direct_asm,
        "rigorous_asm": rigorous_asm,
        "generous_asm": generous_asm,
        "hedge_asm": hedge_asm,
        "cutoff_asm": cutoff_asm,
        "lattice_asm": lattice_asm,
        "over": {"S1": over_s1, "S2": over_s2, "S3": over_s3},
        "ofs": {"S1": ofs_s1, "S2": ofs_s2, "S3": ofs_s3},
        "s1_par": s1_par, "s2_par": s2_par, "s3_par": s3_par,
        "d_g": d_g, "h_g": h_g, "th_g": th_g,
        "fal_detail": fal_detail,
        "variants": variants,
    }
    return spec, diag


def run_forcing_perturbations(diag):
    """Test +/-20% perturbations on each of the 3 fitted mechanisms; confirm call holds."""
    d_g, h_g, th_g = diag["d_g"], diag["h_g"], diag["th_g"]
    def _tiers(m):
        return {b: (2 if m[b] >= TIER_LINES[1] else (1 if m[b] >= TIER_LINES[0] else 0)) for b in BOOKS}
    g_tiers = _tiers(diag["gold_asm"]["members"])
    out = []
    # Perturb each mechanism's fitted stress premium (+/-20%)
    for name, idx in [("S1_intraday_draw", 1), ("S2_haircut_gap", 2), ("S3_cross_margin_offset", 3)]:
        for delta in (-0.20, 0.20):
            mult = 1.0 + delta
            d_p = {b: d_g[b] * mult for b in BOOKS} if idx == 1 else d_g
            h_p = {b: h_g[b] * mult for b in BOOKS} if idx == 2 else h_g
            th_p = {b: min(0.85, max(0.01, th_g[b] * mult)) for b in BOOKS} if idx == 3 else th_g
            asm = assemble(d_p, h_p, th_p)
            t = _tiers(asm["members"])
            out.append({
                "input": f"{name}_{int(round(delta * 100)):+d}pct",
                "holds": t == g_tiers,
                "tiers": t,
            })
    return out


if __name__ == "__main__":
    spec, diag = build_spec(SEED)
    print(f"=== ag_task1 Core Diagnostic (Seed {SEED}) ===")
    g, t, d, r = diag["gold_asm"], diag["truth_asm"], diag["direct_asm"], diag["rigorous_asm"]
    print(f"{'Book':10s} {'Truth':>7s} {'Golden':>7s} {'D_gross':>7s} {'Theta%':>7s} {'H_gap':>7s} | {'Direct':>7s} {'Rigor':>7s} {'Gen':>7s} {'Cut':>7s}")
    for b in BOOKS:
        print(
            f"{b:10s} {t['members'][b]:7.2f} {g['members'][b]:7.2f} "
            f"{diag['d_g'][b]:7.2f} {diag['th_g'][b]*100:6.2f}% {diag['h_g'][b]:7.2f} | "
            f"{d['members'][b]:7.2f} {r['members'][b]:7.2f} "
            f"{diag['generous_asm']['members'][b]:7.2f} {diag['cutoff_asm']['members'][b]:7.2f}"
        )
    print(
        f"Components: C1={g['C1_intraday_draw_2027']:.2f}M  "
        f"C2={g['C2_haircut_gap_2027']:.2f}M  "
        f"C3={g['C3_cross_margin_offset_pct']:.2f}%  "
        f"Total={g['A_pool_total_reserve']:.2f}M  Expand={g['A_expand_tier_reserve']:.2f}M"
    )
    print("Falsification (composite, F1 CHF M, F2 pp, F3 pp):")
    for k, (sc, parts) in diag["fal_detail"].items():
        print(f"  {k:12s}: {sc:6.2f}x  (F1={parts[0]:.3f}, F2={parts[1]:.3f}, F3={parts[2]:.3f})")
    print("Over-corrections:")
    for s in ("S1", "S2", "S3"):
        print(f"  OVER_{s}: " + " ".join(f"{b}={diag['over'][s]['members'][b]:.1f}" for b in BOOKS))
    print("One-fact shortcuts:")
    for s in ("S1", "S2", "S3"):
        print(f"  OFS_{s}:  " + " ".join(f"{b}={diag['ofs'][s]['members'][b]:.1f}" for b in BOOKS))
    print("Perturbations (+/-20%):")
    for pt in run_forcing_perturbations(diag):
        print(f"  {pt['input']:28s}: holds={pt['holds']}")
    sys.exit(corelib.run(spec))
