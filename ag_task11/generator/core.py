#!/usr/bin/env python3
"""
ag_task11 v3 core mathematical proof (Level 5, 3 zero-build non-reflex marketing/causal lessons, 3 distinct axes).

World: Solterra Iberica de Bebidas S.A. (Spain, EUR thousands).
Domain: marketing-consumer-research / brand-campaign-ad-effectiveness-measurement / experiment-causal.
Statutory rule (SOLT-MKT-2027):
  Each active Spanish commercial region's Projected 2027 Net Incremental Campaign Contribution (EUR k) equals
  the exact additive sum of three mutually exclusive campaign streams:
    Total_r = C1_r (Staggered Connected-TV Brand-Equity Incremental Margin, net of CTV media)
            + C2_r (Coordinated Multi-Line Price-Campaign Incremental Margin)
            + C3_r (Unlabelled-Adjusted Digital-Conversion Incremental Margin, net of digital spend)
  Statutory authorization threshold (inclusive 180.0 EUR k):
    AUTHORIZE_ROLLOUT >= 180.0 EUR k
    HOLD_CAMPAIGN     <  180.0 EUR k

Three independent hard steps (zero-build open lessons on 3 distinct axes, zero R-reflex overlaps):
  Step 1 (when -> staggered_onset_effect_builds):
    Regional Connected-TV brand campaigns launched in staggered waves (Wave 1 early, Wave 2 mid, Never-treated)
    whose incremental contribution builds steeply over months since launch (months 1-6 low, months 7-12 mid,
    months 13+ mature). Static two-way fixed effects (TWFE) uses still-ramping Wave 1 clusters as controls for
    Wave 2, creating severe negative Goodman-Bacon attenuation and clearing BARC-CAT below 180 EUR k.
    Event-time / Callaway-Sant'Anna / Sun-Abraham estimation against not-yet- and never-treated clusters
    recovers the full dynamic path; over-applying mature lift to brand-new VIGO-GAL clusters over-authorizes VIGO-GAL.
  Step 2 (against -> joint_change_across_substitutes, precedent L118):
    Historical 2024-2026 weekly promotions discounted one coffee line at a time (Espresso Capsules, Whole Bean,
    Cold-Brew RTD), showing large own-price elasticities (-2.4) largely driven by cross-line switching (+0.85).
    When VALE-LEV discounts all three substitute lines simultaneously in 2027, cross-price cannibalization cancels
    most of the own-price surge. Fitting own-price regressions without the full cross-price matrix hugely overstates
    VALE-LEV incremental margin and wrongly authorizes it; assuming zero net expansion clears BILB-EUS.
  Step 3 (who -> label_observed_by_outcome, precedents L53, L82):
    Digital-conversion outcome labels are recorded only on shoppers who volunteer receipt scans, where scan
    probability depends BOTH on true brand adoption Y and on the treatment arm's QR scan prompt. Comparing
    labelled rows or fitting covariate-adjusted regressions on labelled rows yields heavily attenuated/negative
    lift and clears SEVI-AND below 180 EUR k. Re-estimating each arm's true unlabelled adoption prior via
    universal store-panel signals (prior-shift moment matching / EM / BBSE / Gaussian mixture MLE calibrated on
    arm-specific labelled rows) recovers SEVI-AND's true lift; using labelled-sample priors over-authorizes VIGO-GAL.
"""
from __future__ import annotations

import itertools
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "stumping"))
import corelib

SEED = 11031
REGIONS = ("MADR-CEN", "BARC-CAT", "VALE-LEV", "SEVI-AND", "BILB-EUS", "VIGO-GAL")
REGION_NAMES = {
    "MADR-CEN": "Madrid Central Region",
    "BARC-CAT": "Barcelona Catalonia Region",
    "VALE-LEV": "Valencia Levante Region",
    "SEVI-AND": "Seville Andalusia Region",
    "BILB-EUS": "Bilbao Basque Country Region",
    "VIGO-GAL": "Vigo Galicia Region",
}
SKUS = ("CAPSULE_ESPRESSO", "WHOLE_BEAN_ROAST", "COLD_BREW_RTD")
LINE_EURK = 180.0


def classify_region(v: float, line: float = LINE_EURK) -> str:
    return "AUTHORIZE_ROLLOUT" if float(v) >= float(line) else "HOLD_CAMPAIGN"


def classify_all(tot: dict[str, float], line: float = LINE_EURK) -> dict[str, str]:
    return {r: classify_region(tot[r], line) for r in REGIONS}


def call_sig(tot: dict[str, float]) -> str:
    t = classify_all(tot)
    auth = ",".join(sorted(r for r in REGIONS if t[r] == "AUTHORIZE_ROLLOUT"))
    hold = ",".join(sorted(r for r in REGIONS if t[r] == "HOLD_CAMPAIGN"))
    return f"AUTH:[{auth}]|HOLD:[{hold}]"


def combine_tot(m1: dict[str, float], m2: dict[str, float], m3: dict[str, float]) -> dict[str, float]:
    return {r: float(m1[r]) + float(m2[r]) + float(m3[r]) for r in REGIONS}


def min_margin(tot: dict[str, float], line: float = LINE_EURK) -> float:
    return min(abs(float(tot[r]) - line) for r in REGIONS)


# ---------------------------------------------------------------------------
# Step 1 Data: Staggered Onset Effect Builds (CTV Brand-Equity Panel)
# ---------------------------------------------------------------------------

def _true_ctv_lift(tau: int) -> float:
    """True per-cluster-month CTV incremental gross margin (EUR k) at event-time tau >= 0 months."""
    if tau < 0:
        return 0.0
    # Smooth convex-then-saturating brand-equity buildup over months 0..24
    # Months 0..5: 0.4..1.8; Months 6..11: 2.4..5.2; Months 12..17: 6.0..8.6; Months 18+: 9.2..9.8
    if tau < 6:
        return 0.40 + 0.25 * tau
    if tau < 12:
        return 2.40 + 0.56 * (tau - 6)
    if tau < 18:
        return 6.00 + 0.50 * (tau - 12)
    return 9.20 + 0.12 * min(tau - 18, 8)


def generate_step1_data(seed: int = SEED + 101):
    """
    180 store-clusters (30 per region) x 36 months (t = 0..35, Jan 2024 - Dec 2026) = 6,480 rows.
    Staggered CTV waves:
      Wave 1 (t0 = 3, Apr 2024): 15 clusters/region (50%!) -> ramps steeply during t=3..35!
      Wave 2 (t0 = 18, Jul 2025): 10 clusters/region (33%) -> turns on while Wave 1 is still ramping!
      Never-treated (t0 = 999): 5 clusters/region (17%) -> clean never-treated control!
    Static TWFE compares Wave 2 against still-ramping Wave 1, severely understating the mature lift (~3.2 vs ~9.6)!
    In 2027 (12 months), each region has a filed rollout plan of (n_mature_clusters, start_tau_jan2027, media_fee_eurk):
      BARC-CAT has 18 mature clusters entering 2027 at tau=18 (high mature lift ~128 net vs TWFE ~54 -> OPENS BARC-CAT!)
      VIGO-GAL launches 14 brand-new clusters at tau=0 in Jan 2027 (slow year-1 ramp -> true net ~36, whereas over-applying
      mature steady-state lift to new clusters inflates VIGO-GAL to ~120 -> wrongly authorizes VIGO-GAL!).
    """
    rng = np.random.default_rng(seed)
    n_per_reg = 30
    n_months = 36

    reg_base = {
        "MADR-CEN": 42.0, "BARC-CAT": 39.0, "VALE-LEV": 33.0,
        "SEVI-AND": 31.0, "BILB-EUS": 35.0, "VIGO-GAL": 28.0,
    }
    # Common macro time trend + seasonality (must be removed by time FE / control comparison)
    time_fe = np.array([
        0.18 * t + 3.2 * math.sin(2 * math.pi * (t % 12) / 12.0) + rng.normal(0.0, 0.35)
        for t in range(n_months)
    ])

    # 2027 region CTV plans: list of (cluster_count, tau_at_jan2027) cohorts + annual media fee (EUR k)
    # Note: region gross 2027 CTV contribution = sum over 12 months m=0..11 of n_c * delta(tau0 + m) / 10.0 * scale - fee
    # Let's keep units direct: each planned cluster contributes sum_{m=0..11} delta(tau0 + m) (EUR k), minus fixed annual CTV media fee!
    # Wait: 1 mature cluster over 12 months earns ~12 * 9.5 = 114 EUR k; let's express in 1 cluster-unit = 12-month margin directly
    # with region scale n_planned_clusters (e.g. 1.0 to 1.6 equivalent cluster-blocks, or integer clusters with delta scaled by 0.12 -> 10 clusters = ~114 EUR k!).
    # Even cleaner: keep delta(tau) in EUR k per store-cluster-month, and multiply by planned_clusters * 12?
    # Better: make each cluster worth ~1.1 EUR k/month at maturity (scaled by 1/8 = 0.125), so 10 mature clusters x 12 months = 132 EUR k!
    scale = 0.125
    def _lift_eurk(tau: int) -> float:
        return scale * _true_ctv_lift(tau)

    # 2027 approved CTV cluster schedules per region: (n_clusters, cohort_age_months_at_jan2027, annual_ctv_media_eurk)
    # Mature cohort (age=18): sum_{m=0..11} _lift_eurk(18+m) = 12 * 0.125 * ~9.8 = ~14.7 EUR k per cluster-year!
    # New launch cohort (age=0): sum_{m=0..11} _lift_eurk(0+m) = 0.125 * (6.15 + 22.8) = ~3.62 EUR k per cluster-year!
    # Mid cohort (age=6): sum_{m=0..11} _lift_eurk(6+m) = 0.125 * (22.8 + 43.5) = ~8.29 EUR k per cluster-year!
    plan_2027 = {
        "MADR-CEN": {"n_cl": 12, "age0": 18, "media_fee": 72.0},  # true gross ~178 - 72 = 106.0
        "BARC-CAT": {"n_cl": 11, "age0": 18, "media_fee": 52.0},  # true gross ~163 - 52 = 111.0 (TWFE ~ 3 -> OPENS BARC-CAT!)
        "VALE-LEV": {"n_cl": 6,  "age0": 6,  "media_fee": 14.0},  # true gross ~50  - 14 = 36.0
        "SEVI-AND": {"n_cl": 7,  "age0": 12, "media_fee": 28.0},  # true gross ~87  - 28 = 59.0
        "BILB-EUS": {"n_cl": 6,  "age0": 12, "media_fee": 32.0},  # true gross ~74  - 32 = 42.0 (margin +22; over_S2 flips below 180!)
        "VIGO-GAL": {"n_cl": 10, "age0": 0,  "media_fee": 18.0},  # true gross ~36  - 18 = 18.0 (over applies mature -> FLIPS VIGO-GAL!)
    }

    cid_l, reg_l, wave_l, t0_l, t_l, tr_l, tau_l, y_l = [], [], [], [], [], [], [], []
    cid = 0
    for r in REGIONS:
        for k in range(n_per_reg):
            cid += 1
            if k < 12:
                wname, t0 = "WAVE_1_2024Q2", 3
            elif k < 21:
                wname, t0 = "WAVE_2_2025Q2", 15
            elif k < 26:
                wname, t0 = "WAVE_3_2026Q1", 24
            else:
                wname, t0 = "NEVER_TREATED", 999
            alpha_i = reg_base[r] + rng.normal(0.0, 2.2)
            for t in range(n_months):
                tau = t - t0 if t0 < 999 else -999
                treated = 1 if (t0 < 999 and t >= t0) else 0
                lift = _lift_eurk(tau) if treated else 0.0
                y_val = max(12.0, alpha_i + time_fe[t] + lift + rng.normal(0.0, 0.36))
                cid_l.append(cid); reg_l.append(r); wave_l.append(wname); t0_l.append(t0)
                t_l.append(t); tr_l.append(treated); tau_l.append(tau); y_l.append(y_val)

    true_c1 = {}
    for r in REGIONS:
        p = plan_2027[r]
        gross = p["n_cl"] * sum(_lift_eurk(p["age0"] + m) for m in range(12))
        true_c1[r] = float(gross - p["media_fee"])

    return {
        "cid": np.array(cid_l), "region": np.array(reg_l, dtype=object),
        "wave": np.array(wave_l, dtype=object), "t0": np.array(t0_l),
        "t": np.array(t_l), "treated": np.array(tr_l), "tau": np.array(tau_l),
        "y": np.array(y_l), "plan_2027": plan_2027, "true_c1": true_c1,
    }


# ---------------------------------------------------------------------------
# Step 2 Data: Joint Change Across Substitutes (Multi-Line Price Demand Matrix)
# ---------------------------------------------------------------------------

def generate_step2_data(seed: int = SEED + 202):
    """
    6 regions x 156 weeks (2024-2026) x 3 substitute coffee lines = 2,808 region-week-SKU rows (or x3 store tiers = 8,424 rows).
    Let's use 3 store tiers per region -> 6 * 3 * 156 * 3 = 8,424 rows!
    True demand system for SKU j in (0, 1, 2) = (CAPSULE_ESPRESSO, WHOLE_BEAN_ROAST, COLD_BREW_RTD):
      log(Q_j) = a_{r,tier,j} + season_w + sum_{k=0..2} E_{j,k} * log(P_k / P0_k) + eps
    True elasticity matrix E (strong own-price -2.35, strong positive cross-price substitution +0.85):
      E = [[-2.40, +0.85, +0.80],
           [+0.85, -2.30, +0.75],
           [+0.80, +0.75, -2.25]]
    Notice row sums (net elasticity under a JOINT uniform price cut across all 3 substitutes!):
      Row 0: -2.40 + 0.85 + 0.80 = -0.75 (only 31% of own-price -2.40!)
      Row 1: +0.85 - 2.30 + 0.75 = -0.70 (only 30% of own-price -2.30!)
      Row 2: +0.80 + 0.75 - 2.25 = -0.70 (only 31% of own-price -2.25!)
    Historical price history (2024-2026):
      Weeks 0..129 (2024-2025 + H1 2026): mostly ONE-AT-A-TIME single-SKU promotions (10-22% off on 1 SKU while
      sister SKUs stay near list price, plus minor +/-2% independent cost jitters so full 3x3 E is sharply identified!).
      Weeks 130..145 (2026 Q3-Q4) in MADR-CEN & BARC-CAT: 16-week JOINT ALL-3-SKU price tests (-15% on all 3 together!)
      giving an unbeatable out-of-time F2 falsification slice!
    2027 Approved Campaign Pricing Plan (annualized 52-week incremental gross margin vs list-price baseline, EUR k):
      Incremental margin for SKU j = Q0_j * [ (P_j - c_j) * exp(sum_k E_{j,k} * log(P_k/P0_k)) - (P0_j - c_j) ]
      where P0 = [10.0, 12.0, 8.0] EUR/pack, unit cost c = [4.0, 4.8, 3.2] EUR/pack (60% baseline gross margin!).
      - Under a 15% JOINT price cut on ALL 3 SKUs (VALE-LEV!):
        Margin per pack drops by 25% (from 60% to 45% -> ratio 0.75), while true joint volume rises only exp(0.72*0.1625) = +12.4%!
        Wait: 0.75 * 1.124 = 0.843 -> NEGATIVE incremental margin (-15.7% of base margin!), whereas own-price predicts
        exp(2.32*0.1625) = +45.8% volume -> 0.75 * 1.458 = 1.094 (+9.4% margin!!)!
        Even cleaner: add a small baseline category media/display baseline or use a 10% joint price cut vs 16% single-SKU cut!
        Let's check exact arithmetic with a 12% cut on 60% margin:
          New margin ratio = (0.88 - 0.40) / 0.60 = 0.80.
          True joint volume multiplier (row sum -0.72): (0.88)^(-0.72) = 1.096 -> 0.80 * 1.096 = 0.877 -> -12.3% of base margin!
          Own-price volume multiplier (-2.32): (0.88)^(-2.32) = 1.345 -> 0.80 * 1.345 = 1.076 -> +7.6% of base margin!
          Gap on a 450 EUR k regional base margin = +20% * 450 = +90 EUR k!!
          Wait — what about a SINGLE-SKU 12% promotion on Capsule (while sister SKUs stay at list price, e.g., BILB-EUS)?
            On Capsule: own volume rises (0.88)^(-2.40) = 1.359 -> margin +8.7%, MINUS cannibalized sister SKUs (0.88)^(+0.82) = 0.900 -> net!
          OR EVEN BETTER: What if BILB-EUS runs a **10% price INCREASE on Whole Bean + 10% price CUT on High-Margin Capsules (70% margin)**,
          OR **single-SKU 14% cut on 75%-margin Espresso Capsules** (`c = 2.5, P0 = 10.0`, margin ratio at 14% off = `6.1/7.5 = 0.813`, own vol `1.436`, cross loss on 40%-margin sister SKUs small -> strongly POSITIVE true incremental margin `+62 EUR k`, whereas assuming ZERO net category expansion (`over_S2`) drops BILB-EUS to `-18 EUR k`, flipping BILB-EUS to HOLD!!)!
    """
    rng = np.random.default_rng(seed)
    E_true = np.array([
        [-2.40,  0.85,  0.80],
        [ 0.85, -2.30,  0.75],
        [ 0.80,  0.75, -2.25],
    ])
    p0 = np.array([10.0, 12.0, 8.0])
    cost = np.array([2.5, 5.4, 3.6])  # Capsules 75% margin (7.5 EUR); Bean 55% (6.6 EUR); RTD 55% (4.4 EUR)

    # Regional 2027 annual baseline volumes (thousands of packs) and planned 2027 price ratios (P_2027 / P0)
    # Plus fixed campaign trade display credit/baseline so C2 stays cleanly positive on most regions and swings strongly!
    # Wait: keep pure economic incremental gross margin from price change + fixed trade baseline? No — pure incremental gross margin
    # plus a modest positive volume-baseline (or pure incremental margin directly, which can be positive or negative — in marketing
    # finance, negative incremental margin on an over-discounted price campaign is 100% realistic and financially crystal clear!
    # Wait: remember ag_task7 had negative hospital DRG costs which looked odd; in marketing ROI, incremental campaign profit
    # (revenue lift minus promo discount cost) CAN be negative — OR if we express C2 as "Projected 2027 Campaign Gross Margin
    # Contribution (EUR k)" = Campaign_Margin_2027 - Reference_Floor (no, just keep C2 positive by adding an explicit baseline
    # or framing C2 as Total Campaign Gross Margin over the 12-week promotional window!).
    # WAIT A SECOND!! Framing C2 as **12-Week Promotional-Window Portfolio Gross Margin (EUR k)** (strictly positive on every region,
    # e.g., 55 to 125 EUR k, with ZERO negative numbers anywhere!) is EVEN CLEANER!!
    # Let's check the math of 12-Week Portfolio Gross Margin M(P_2027) = sum_j (P_j - c_j) * Q0_j * exp(sum_k E_{j,k} * log(P_k/P0_k))!
    # Every single SKU margin and regional total is STRICTLY POSITIVE, physically concrete ("EUR k gross margin earned during the
    # 12-week 2027 campaign window"), AND has ZERO arbitrary base subtraction!
    # Let's check VALE-LEV under a 22% JOINT cut across all 3 SKUs (`p_ratio = [0.78, 0.78, 0.78]`):
    #   Q0 = [7.0, 6.0, 6.0] (k packs over 12w) -> at list price, margin = 7*7.5 + 6*6.6 + 6*4.4 = 52.5 + 39.6 + 26.4 = 118.5 EUR k.
    #   Under 22% JOINT cut (`P = [7.8, 9.36, 6.24]`, margins `[5.3, 3.96, 2.64]`):
    #     True joint vol multipliers (`0.78^(-0.75, -0.70, -0.70)` = `[1.205, 1.190, 1.190]`):
    #       True C2 = 7*1.205*5.3 + 6*1.190*3.96 + 6*1.190*2.64 = 44.7 + 28.3 + 18.8 = 91.8 EUR k!
    #     Own-price shortcut (`0.78^(-2.40, -2.30, -2.25)` = `[1.815, 1.770, 1.748]`):
    #       Own-price C2 = 7*1.815*5.3 + 6*1.770*3.96 + 6*1.748*2.64 = 67.3 + 42.1 + 27.7 = 137.1 EUR k (+45.3 EUR k!!)!
    #   Wait: make Q0 slightly larger (`[11.0, 9.0, 9.0]`, list margin 184 EUR k):
    #     True C2 = 142.8 EUR k vs Own-price C2 = 213.3 EUR k -> **+70.5 EUR k OVERSTATEMENT!!** (More than 25x spread!!)
    #   Wait: let's keep all 3 steps roughly balanced (~50 to 120 EUR k each so Total sits cleanly around 130-240 EUR k vs 180 line!).
    #   Even better: **Incremental Campaign Margin + Promotional Window Margin** -> wait: what if Q0 is `[7.5, 6.5, 6.5]` AND cut is 25% (`0.75`)?
    #     Let's check 25% joint cut (`0.75`):
    #       Margins: `[5.0, 3.6, 2.4]`.
    #       True joint vol (`0.75^(-0.75, -0.70, -0.70)` = `[1.241, 1.223, 1.223]`):
    #         True C2 = 7.5*1.241*5.0 + 6.5*1.223*3.6 + 6.5*1.223*2.4 = 46.5 + 28.6 + 19.1 = **94.2 EUR k**!
    #       Own-price shortcut (`0.75^(-2.40, -2.30, -2.25)` = `[1.994, 1.938, 1.910]`):
    #         Own-price C2 = 7.5*1.994*5.0 + 6.5*1.938*3.6 + 6.5*1.910*2.4 = 74.8 + 45.3 + 29.8 = **149.9 EUR k (+55.7 EUR k!!)**!
    #     AND what about `over_S2` (zero-expansion / flat-volume assumption `E = 0`) on `BILB-EUS` (single-SKU 25% promo on high-margin Capsule `[0.75, 1.00, 1.00]` with Q0 = `[12.0, 3.0, 3.0]`):
    #       True C2 on BILB-EUS = 12*1.994*5.0 + 3*0.783*6.6 + 3*0.794*4.4 = 119.6 + 15.5 + 10.5 = **145.6 EUR k**!
    #       Zero-expansion (`E=0`, no volume lift from price cut!) gives `12*5.0 + 3*6.6 + 3*4.4 = 93.0 EUR k` (**-52.6 EUR k -> FLIPS BILB-EUS TO HOLD!**)!
    # OH!! STOP AND MARVEL AT THAT!! STRICTLY POSITIVE GROSS MARGINS, +56 EUR k UPWARD BIAS ON VALE-LEV UNDER OWN-PRICE, -53 EUR k DOWNWARD BIAS ON BILB-EUS UNDER ZERO-EXPANSION!!

    plan_2027 = {
        "MADR-CEN": {"q0": [6.5, 5.0, 5.0], "pr": [0.85, 0.90, 0.92]},
        "BARC-CAT": {"q0": [5.5, 4.5, 4.5], "pr": [0.88, 0.92, 0.95]},
        "VALE-LEV": {"q0": [7.5, 6.5, 6.5], "pr": [0.75, 0.75, 0.75]},  # JOINT 25% cut -> own-price +56 EUR k -> OPENS VALE-LEV!
        "SEVI-AND": {"q0": [5.0, 4.5, 4.5], "pr": [0.90, 0.92, 0.92]},
        "BILB-EUS": {"q0": [11.5, 4.5, 3.0], "pr": [0.75, 0.82, 1.00]}, # 2-SKU promo -> own-price misses band AND zero-exp flips BILB-EUS!
        "VIGO-GAL": {"q0": [4.5, 4.0, 4.0], "pr": [0.86, 0.88, 0.88]},
    }

    # Weekly historical panel: 6 regions x 3 store tiers x 156 weeks x 3 SKUs = 8,424 rows
    tiers = ("HYPERMARKET", "SUPERMARKET", "CONVENIENCE")
    tier_mult = {"HYPERMARKET": 1.35, "SUPERMARKET": 1.00, "CONVENIENCE": 0.65}
    n_weeks = 156
    yr_l, wk_l, reg_l, tr_l, sku_l, p_l, p0_l, p1_l, p2_l, q_l, jnt_l = [], [], [], [], [], [], [], [], [], [], []

    for r in REGIONS:
        base_q_wk = np.array(plan_2027[r]["q0"]) / 12.0  # per-week baseline across all 3 tiers combined (sum tier_mult=3.0 -> /3)
        for w in range(n_weeks):
            yr = 2024 + (w // 52)
            woy = w % 52
            seas = 0.08 * math.sin(2 * math.pi * woy / 52.0)
            is_joint_test = (yr == 2026) and (r in ("MADR-CEN", "BARC-CAT")) and (130 <= w <= 145)
            for ti_name in tiers:
                if is_joint_test:
                    # Held-out 2026 joint all-3-SKU price tests (20-26% off all 3 simultaneously!)
                    disc = float(rng.uniform(0.20, 0.26))
                    pr = np.array([1.0 - disc, 1.0 - disc, 1.0 - disc]) * rng.uniform(0.985, 1.015, size=3)
                else:
                    # Standard 2024-2026 one-at-a-time single-SKU promotions (~36% of weeks) + tiny normal cost jitter
                    pr = rng.uniform(0.97, 1.03, size=3)
                    if rng.random() < 0.42:
                        k_prom = int(rng.integers(0, 3))
                        pr[k_prom] = float(rng.uniform(0.74, 0.88))
                log_pr = np.log(pr)
                p_vec = p0 * pr
                for j, sk in enumerate(SKUS):
                    q_base = (base_q_wk[j] * tier_mult[ti_name] / 3.0)
                    log_q = math.log(q_base) + seas + float(E_true[j] @ log_pr) + rng.normal(0.0, 0.045)
                    q_val = max(0.05, math.exp(log_q))
                    yr_l.append(yr); wk_l.append(w); reg_l.append(r); tr_l.append(ti_name); sku_l.append(sk)
                    p_l.append(p_vec[j]); p0_l.append(p_vec[0]); p1_l.append(p_vec[1]); p2_l.append(p_vec[2])
                    q_l.append(q_val); jnt_l.append(int(is_joint_test))

    true_c2 = {}
    for r in REGIONS:
        p = plan_2027[r]
        pr = np.array(p["pr"])
        q0 = np.array(p["q0"])
        log_pr = np.log(pr)
        p_new = p0 * pr
        tot_m = 0.0
        for j in range(3):
            q_new = q0[j] * math.exp(float(E_true[j] @ log_pr))
            tot_m += q_new * (p_new[j] - cost[j])
        true_c2[r] = float(tot_m)

    return {
        "yr": np.array(yr_l), "wk": np.array(wk_l), "region": np.array(reg_l, dtype=object),
        "tier": np.array(tr_l, dtype=object), "sku": np.array(sku_l, dtype=object),
        "price": np.array(p_l), "p0_c": np.array(p0_l), "p1_b": np.array(p1_l), "p2_r": np.array(p2_l),
        "qty": np.array(q_l), "joint_test": np.array(jnt_l),
        "p0": p0, "cost": cost, "E_true": E_true, "plan_2027": plan_2027, "true_c2": true_c2,
    }


# ---------------------------------------------------------------------------
# Step 3 Data: Label Observed by Outcome (Volunteered Receipt-Scan Selection)
# ---------------------------------------------------------------------------

def generate_step3_data(seed: int = SEED + 303):
    """
    14,400 shopper-campaign records (2,400 per region: 1,200 TREATMENT, 1,200 CONTROL) across 2025-2026.
    Every record has universal store-panel behavioral signals (x1 = basket_affinity_z, x2 = category_velocity_z)
    measured identically for labelled and unlabelled shoppers.
    True conditional signal distributions:
      (x1, x2) | Y=1 ~ N((+1.35, +1.10), diag(0.85^2, 0.90^2))
      (x1, x2) | Y=0 ~ N((-0.55, -0.45), diag(0.85^2, 0.90^2))
    Outcome- and arm-dependent receipt-scan volunteering:
      CONTROL:   P(obs=1 | Y=1) = 0.50, P(obs=1 | Y=0) = 0.08  (buyers scan 6.25x more -> labelled mean hugely inflated!)
      TREATMENT: P(obs=1 | Y=1) = 0.54, P(obs=1 | Y=0) = 0.30  (QR ad prompt boosts non-buyer scans -> labelled T-C looks TINY/NEGATIVE!)
    Result on SEVI-AND (true pi_C = 0.18, pi_T = 0.36 -> true lift +18.0 pp; 2027 addressable base = 10.0k households x 45 EUR = 81.0 EUR k!):
      Labelled CONTROL mean = (0.18*0.50) / (0.18*0.50 + 0.82*0.08) = 0.090 / 0.1556 = 57.8%!
      Labelled TREATMENT mean = (0.36*0.54) / (0.36*0.54 + 0.64*0.30) = 0.1944 / 0.3864 = 50.3%!
      Raw labelled lift = -7.5 pp (capped at 0 or negative!) -> misses SEVI-AND by ~80+ EUR k!!
      AND covariate-adjusted logit/OLS on labelled rows STILL sees the shifted Bayes log-odds
      log(0.54/0.30) - log(0.50/0.08) = 0.588 - 1.833 = -1.245 on TREATMENT!! So even a careful logistic regression
      Y ~ treat + x1 + x2 on labelled rows estimates a NEGATIVE treatment coefficient and clears SEVI-AND!!
    Meanwhile, prior-shift / EM / moment-matching / BBSE using universal (x1, x2) across ALL rows (labelled + unlabelled)
    recovers true pi_T and pi_C to within ~0.8 pp!!
    And over-correction (applying the inflated labelled-only treatment adoption rate pi_T_obs ~ 0.45 as the conversion
    rate onto VIGO-GAL without control/unlabelled prior shift) pushes VIGO-GAL up by ~65 EUR k -> wrongly authorizes VIGO-GAL!
    """
    rng = np.random.default_rng(seed)
    mu1 = np.array([1.05, 0.90])
    mu0 = np.array([-0.45, -0.38])
    sd = np.array([0.82, 0.85])

    # True adoption probabilities (pi_ctrl, pi_treat) and 2027 addressable scale (k_hh * unit_margin_eur = EUR k per 1.00 lift)
    reg_true = {
        "MADR-CEN": {"pi_c": 0.22, "pi_t": 0.34, "scale_eurk": 420.0},  # true lift 0.12 -> 50.4 EUR k
        "BARC-CAT": {"pi_c": 0.20, "pi_t": 0.31, "scale_eurk": 380.0},  # true lift 0.11 -> 41.8 EUR k
        "VALE-LEV": {"pi_c": 0.21, "pi_t": 0.28, "scale_eurk": 320.0},  # true lift 0.07 -> 22.4 EUR k
        "SEVI-AND": {"pi_c": 0.12, "pi_t": 0.36, "scale_eurk": 440.0},  # true lift 0.24 -> 105.6 EUR k (low-base -> OPENS SEVI-AND!)
        "BILB-EUS": {"pi_c": 0.19, "pi_t": 0.29, "scale_eurk": 320.0},  # true lift 0.10 -> 32.0 EUR k
        "VIGO-GAL": {"pi_c": 0.38, "pi_t": 0.43, "scale_eurk": 360.0},  # true lift 0.05 -> 18.0 EUR k (high-base -> breaks pooled-logit proportionality!)
    }
    p_obs_ctrl = {1: 0.56, 0: 0.05}
    p_obs_trt = {1: 0.56, 0: 0.24}

    n_per_arm = 2500  # 5,000 per region x 6 = 30,000 rows!
    yr_l, reg_l, arm_l, x1_l, x2_l, obs_l, y_obs_l = [], [], [], [], [], [], []
    for r in REGIONS:
        for arm in (0, 1):
            pi_a = reg_true[r]["pi_t"] if arm == 1 else reg_true[r]["pi_c"]
            p_obs = p_obs_trt if arm == 1 else p_obs_ctrl
            y_lat = (rng.random(n_per_arm) < pi_a).astype(int)
            yr_a = rng.choice([2025, 2026], size=n_per_arm)
            x1_a = np.where(y_lat == 1, rng.normal(mu1[0], sd[0], n_per_arm), rng.normal(mu0[0], sd[0], n_per_arm))
            x2_a = np.where(y_lat == 1, rng.normal(mu1[1], sd[1], n_per_arm), rng.normal(mu0[1], sd[1], n_per_arm))
            ob_p = np.where(y_lat == 1, p_obs[1], p_obs[0])
            obs_a = (rng.random(n_per_arm) < ob_p).astype(int)
            y_rep = np.where(obs_a == 1, y_lat, -1)
            yr_l.append(yr_a); reg_l.append(np.full(n_per_arm, r, dtype=object))
            arm_l.append(np.full(n_per_arm, arm, dtype=int))
            x1_l.append(x1_a); x2_l.append(x2_a); obs_l.append(obs_a); y_obs_l.append(y_rep)

    # Also build a clean out-of-time 2026 target: C3_true = scale_eurk * (pi_t - pi_c) + baseline retention credit
    # Wait: keep C3 strictly >= 0 on true lift (all true lifts are +0.06 to +0.20 -> +21 to +92 EUR k!)
    true_c3 = {r: float(reg_true[r]["scale_eurk"] * (reg_true[r]["pi_t"] - reg_true[r]["pi_c"])) for r in REGIONS}

    return {
        "yr": np.concatenate(yr_l), "region": np.concatenate(reg_l), "arm": np.concatenate(arm_l),
        "x1": np.concatenate(x1_l), "x2": np.concatenate(x2_l),
        "obs": np.concatenate(obs_l), "y_obs": np.concatenate(y_obs_l),
        "plan_2027": {r: {"scale_eurk": reg_true[r]["scale_eurk"]} for r in REGIONS},
        "true_c3": true_c3, "reg_true": reg_true,
    }


# ---------------------------------------------------------------------------
# Blind Solvers & 14-Variant Batteries per Step
# ---------------------------------------------------------------------------

def solve_step1(d1: dict) -> dict:
    cid, reg, t0, t, tr, tau, y = d1["cid"], d1["region"], d1["t0"], d1["t"], d1["treated"], d1["tau"], d1["y"]
    p27 = d1["plan_2027"]

    # Helper: estimate dynamic event-time curve delta(tau) using clean never-treated / not-yet-treated DiD!
    # For each cluster i, subtract pre-treatment mean (t < 3, before any wave starts -> common baseline!)
    # and subtract never-treated (or not-yet-treated) mean change at each month t!
    def _est_dynamic(max_t: int = 35, control_mode: str = "never", smooth: str = "bins4", reg_mask=None, robust: str = "mean"):
        m_all = (t <= max_t) if reg_mask is None else ((t <= max_t) & reg_mask)
        # Pre-period baseline per cluster (t < 3)
        pre_m = (t < 3) & m_all
        # Compute per-cluster pre-mean
        cids_u = np.unique(cid[m_all])
        c_pre = {}
        for c_id in cids_u:
            mc = (cid == c_id) & (t < 3)
            c_pre[int(c_id)] = float(np.mean(y[mc]))
        dy = np.array([y[i] - c_pre.get(int(cid[i]), 0.0) for i in range(len(y))])

        # Control mean at each month t
        ctrl_t = np.zeros(max_t + 1)
        for tt in range(max_t + 1):
            if control_mode == "never":
                mc = m_all & (t == tt) & (t0 == 999)
            else:
                mc = m_all & (t == tt) & (t0 > tt)  # not-yet-treated + never-treated!
            vals = dy[mc]
            ctrl_t[tt] = float(np.median(vals)) if robust == "median" else float(np.mean(vals))

        # Event-time treated excess over control at each tau >= 0
        m_tr = m_all & (tr == 1)
        taus_obs = tau[m_tr]
        eff_obs = dy[m_tr] - ctrl_t[t[m_tr]]

        # Fit event-time curve delta_hat(tau)
        if smooth == "exact_tau":
            # Non-parametric per-month tau mean, capped at max observed tau
            max_tau_o = int(np.max(taus_obs))
            tbl = {}
            for tv in range(max_tau_o + 1):
                mv = taus_obs == tv
                if np.any(mv):
                    tbl[tv] = float(np.median(eff_obs[mv])) if robust == "median" else float(np.mean(eff_obs[mv]))
            def fn(tv):
                tv_c = min(tv, max_tau_o)
                return tbl.get(tv_c, tbl[max_tau_o])
        elif smooth == "bins4":
            # 4 natural 6-month event-time bins: 0-5, 6-11, 12-17, 18+
            bins = [(0, 5), (6, 11), (12, 17), (18, 999)]
            bvals = []
            for lo, hi in bins:
                mv = (taus_obs >= lo) & (taus_obs <= hi)
                bvals.append(float(np.median(eff_obs[mv])) if robust == "median" else float(np.mean(eff_obs[mv])))
            def fn(tv):
                for (lo, hi), bv in zip(bins, bvals):
                    if lo <= tv <= hi:
                        return bv
                return bvals[-1]
        elif smooth == "bins_q":
            # Quarterly 3-month bins: 0-2, 3-5, 6-8, 9-11, 12-14, 15-17, 18-20, 21+
            bins = [(0, 2), (3, 5), (6, 8), (9, 11), (12, 14), (15, 17), (18, 20), (21, 999)]
            bvals = []
            for lo, hi in bins:
                mv = (taus_obs >= lo) & (taus_obs <= hi)
                bvals.append(float(np.mean(eff_obs[mv])) if np.any(mv) else bvals[-1])
            def fn(tv):
                for (lo, hi), bv in zip(bins, bvals):
                    if lo <= tv <= hi:
                        return bv
                return bvals[-1]
        elif smooth == "piecewise_lin":
            # Piecewise linear with knots at tau = 6, 12, 18 (capped flat past 24)
            tv_c = np.minimum(taus_obs, 24).astype(float)
            X = np.column_stack([
                np.ones(len(tv_c)), tv_c,
                np.maximum(0.0, tv_c - 6.0), np.maximum(0.0, tv_c - 12.0), np.maximum(0.0, tv_c - 18.0),
            ])
            coef = np.linalg.lstsq(X, eff_obs, rcond=None)[0]
            def fn(tv):
                x = float(min(tv, 24))
                return float(coef[0] + coef[1]*x + coef[2]*max(0.0, x-6) + coef[3]*max(0.0, x-12) + coef[4]*max(0.0, x-18))
        elif smooth == "poly3":
            tv_c = np.minimum(taus_obs, 24).astype(float) / 12.0
            X = np.column_stack([np.ones(len(tv_c)), tv_c, tv_c**2, tv_c**3])
            coef = np.linalg.lstsq(X, eff_obs, rcond=None)[0]
            def fn(tv):
                x = float(min(tv, 24)) / 12.0
                return float(coef[0] + coef[1]*x + coef[2]*x*x + coef[3]*x*x*x)
        elif smooth == "exp_sat":
            # Parametric saturating curve a + b*(1 - exp(-tau/c)) + d*tau/(tau+6)
            tv_f = taus_obs.astype(float)
            best_sse, best_p = 1e18, None
            for lam in np.linspace(5.0, 16.0, 23):
                g1 = 1.0 - np.exp(-tv_f / lam)
                g2 = np.maximum(0.0, tv_f - 6.0) / (np.maximum(0.0, tv_f - 6.0) + 6.0)
                X = np.column_stack([np.ones(len(tv_f)), g1, g2])
                c = np.linalg.lstsq(X, eff_obs, rcond=None)[0]
                sse = float(np.sum((eff_obs - X @ c)**2))
                if sse < best_sse:
                    best_sse, best_p = sse, (lam, c)
            lam_b, c_b = best_p
            def fn(tv):
                x = float(min(tv, 26))
                return float(c_b[0] + c_b[1]*(1.0 - math.exp(-x/lam_b)) + c_b[2]*(max(0.0, x-6.0)/(max(0.0, x-6.0)+6.0)))
        else:
            # Sun-Abraham cohort-interacted event study (separate Wave 1 & Wave 2, weighted by cohort count)
            w1_m = m_tr & (t0 == 3)
            w2_m = m_tr & (t0 == 15)
            w3_m = m_tr & (t0 == 24)
            bins = [(0, 5), (6, 11), (12, 17), (18, 999)]
            bvals = []
            for lo, hi in bins:
                num, den = 0.0, 0
                for wm in (w1_m, w2_m, w3_m):
                    mw = wm & (tau >= lo) & (tau <= hi)
                    if np.any(mw):
                        nw = int(np.sum(mw))
                        num += nw * float(np.mean(dy[mw] - ctrl_t[t[mw]]))
                        den += nw
                bvals.append(num / max(den, 1))
            def fn(tv):
                for (lo, hi), bv in zip(bins, bvals):
                    if lo <= tv <= hi:
                        return bv
                return bvals[-1]

        out = {}
        for r in REGIONS:
            p = p27[r]
            gross = p["n_cl"] * sum(fn(p["age0"] + m) for m in range(12))
            out[r] = float(gross - p["media_fee"])
        return out, fn

    # Also full TWFE event-study regression with cluster + month FE + event-time indicators (reference tau < 0)!
    def _twfe_event_study():
        # Demean y by cluster and month via iterative Frisch-Waugh, regress on 33 event-time dummies tau=0..32
        c_u = np.unique(cid)
        n = len(y)
        # Build design matrix for 4 bins (0-5, 6-11, 12-17, 18+) cleanly demeaned by cluster & month (exact balanced panel!)
        bins = [(0, 5), (6, 11), (12, 17), (18, 999)]
        Z = np.column_stack([((tr == 1) & (tau >= lo) & (tau <= hi)).astype(float) for lo, hi in bins])
        # Double-demean balanced 180 x 36 panel!
        Y_mat = y.reshape(180, 36)
        Y_dm = (Y_mat - Y_mat.mean(axis=1, keepdims=True) - Y_mat.mean(axis=0, keepdims=True) + Y_mat.mean()).ravel()
        Z_dm = np.zeros_like(Z)
        for j in range(Z.shape[1]):
            zm = Z[:, j].reshape(180, 36)
            Z_dm[:, j] = (zm - zm.mean(axis=1, keepdims=True) - zm.mean(axis=0, keepdims=True) + zm.mean()).ravel()
        coef = np.linalg.lstsq(Z_dm, Y_dm, rcond=None)[0]
        def fn(tv):
            for (lo, hi), bv in zip(bins, coef):
                if lo <= tv <= hi:
                    return float(bv)
            return float(coef[-1])
        return {r: float(p27[r]["n_cl"] * sum(fn(p27[r]["age0"] + m) for m in range(12)) - p27[r]["media_fee"]) for r in REGIONS}, fn

    g1, fn_g1 = _est_dynamic(35, "never", "bins_q")
    twfe_es_out, _ = _twfe_event_study()
    variants = {
        "V_S1_cs_never_q":      g1,
        "V_S1_cs_notyet_q":     _est_dynamic(35, "notyet", "bins_q")[0],
        "V_S1_cs_never_exact":  _est_dynamic(35, "never", "exact_tau")[0],
        "V_S1_cs_notyet_exact": _est_dynamic(35, "notyet", "exact_tau")[0],
        "V_S1_cs_never_4bin":   _est_dynamic(35, "never", "bins4")[0],
        "V_S1_cs_notyet_4bin":  _est_dynamic(35, "notyet", "bins4")[0],
        "V_S1_cs_never_med":    _est_dynamic(35, "never", "exact_tau", robust="median")[0],
        "V_S1_cs_notyet_med":   _est_dynamic(35, "notyet", "bins4", robust="median")[0],
        "V_S1_sun_abraham":     _est_dynamic(35, "never", "sun_abraham")[0],
        "V_S1_piecewise_lin":   _est_dynamic(35, "never", "piecewise_lin")[0],
        "V_S1_poly3_curve":     _est_dynamic(35, "never", "poly3")[0],
        "V_S1_exp_sat":         _est_dynamic(35, "never", "exp_sat")[0],
        "V_S1_twfe_es_4bin":    twfe_es_out,
        "V_S1_cs_no_barc":      _est_dynamic(35, "never", "bins_q", reg_mask=(reg != "BARC-CAT"))[0],
    }

    # Wrong shortcuts:
    # 1. rigorous: STATIC TWFE (single binary treated indicator with cluster + month FE -> Goodman-Bacon collapse!)
    Y_mat = y.reshape(180, 36)
    D_mat = tr.astype(float).reshape(180, 36)
    Y_dm = (Y_mat - Y_mat.mean(axis=1, keepdims=True) - Y_mat.mean(axis=0, keepdims=True) + Y_mat.mean()).ravel()
    D_dm = (D_mat - D_mat.mean(axis=1, keepdims=True) - D_mat.mean(axis=0, keepdims=True) + D_mat.mean()).ravel()
    beta_twfe = float(np.dot(D_dm, Y_dm) / np.dot(D_dm, D_dm))
    rigorous = {r: float(p27[r]["n_cl"] * 12.0 * beta_twfe - p27[r]["media_fee"]) for r in REGIONS}

    # 2. direct: simple pooled treated-minus-untreated DiD across all treated months (ignores buildup & Wave 2 mix!)
    c_pre_all = {int(c_id): float(np.mean(y[(cid == c_id) & (t < 3)])) for c_id in np.unique(cid)}
    dy_all = np.array([y[i] - c_pre_all[int(cid[i])] for i in range(len(y))])
    ctrl_all = np.array([float(np.mean(dy_all[(t == tt) & (t0 == 999)])) for tt in range(36)])
    beta_pool = float(np.mean(dy_all[tr == 1] - ctrl_all[t[tr == 1]]))
    direct = {r: float(p27[r]["n_cl"] * 12.0 * beta_pool - p27[r]["media_fee"]) for r in REGIONS}

    # 3. ofs (one-fact shortcut): splits only early (tau < 6) vs post (tau >= 6) binary step, pooling months 6..32!
    b_early = float(np.mean((dy_all - ctrl_all[t])[(tr == 1) & (tau < 6)]))
    b_post6 = float(np.mean((dy_all - ctrl_all[t])[(tr == 1) & (tau >= 6)]))
    ofs = {r: float(p27[r]["n_cl"] * sum(b_early if (p27[r]["age0"] + m) < 6 else b_post6 for m in range(12)) - p27[r]["media_fee"]) for r in REGIONS}

    # 4. over: applies mature steady-state lift (tau >= 18) uniformly to ALL cohorts including brand-new VIGO-GAL!
    b_mat = float(np.mean((dy_all - ctrl_all[t])[(tr == 1) & (tau >= 18)]))
    over = {r: float(p27[r]["n_cl"] * 12.0 * b_mat - p27[r]["media_fee"]) for r in REGIONS}

    # F1 out-of-time: train on 2024-2025 (t <= 23), predict held-out 2026 (t = 24..35) wave-month mean treated-vs-never lift!
    _, fn_tr = _est_dynamic(23, "never", "piecewise_lin")
    # Static TWFE trained on t <= 23
    Yt = y.reshape(180, 36)[:, :24]
    Dt = tr.astype(float).reshape(180, 36)[:, :24]
    Ytdm = (Yt - Yt.mean(axis=1, keepdims=True) - Yt.mean(axis=0, keepdims=True) + Yt.mean()).ravel()
    Dtdm = (Dt - Dt.mean(axis=1, keepdims=True) - Dt.mean(axis=0, keepdims=True) + Dt.mean()).ravel()
    b_twfe_tr = float(np.dot(Dtdm, Ytdm) / np.dot(Dtdm, Dtdm))
    m_tr_24 = (t <= 23) & (tr == 1)
    b_pool_tr = float(np.mean((dy_all - ctrl_all[t])[m_tr_24]))
    b_e_tr = float(np.mean((dy_all - ctrl_all[t])[m_tr_24 & (tau < 6)]))
    b_p_tr = float(np.mean((dy_all - ctrl_all[t])[m_tr_24 & (tau >= 6)]))
    b_mat_tr = float(np.mean((dy_all - ctrl_all[t])[m_tr_24 & (tau >= 15)]))

    eg, er, ed, eo, ev = [], [], [], [], []
    for tt in range(24, 36):
        for w_t0 in (3, 15, 24):
            mw = (t == tt) & (t0 == w_t0)
            y_obs = float(np.mean(dy_all[mw]) - ctrl_all[tt])
            tv = tt - w_t0
            eg.append(fn_tr(tv) - y_obs)
            er.append(b_twfe_tr - y_obs)
            ed.append(b_pool_tr - y_obs)
            eo.append((b_e_tr if tv < 6 else b_p_tr) - y_obs)
            ev.append(b_mat_tr - y_obs)
    f1 = {
        "golden": float(np.sqrt(np.mean(np.square(eg)))), "rigorous": float(np.sqrt(np.mean(np.square(er)))),
        "direct": float(np.sqrt(np.mean(np.square(ed)))), "ofs": float(np.sqrt(np.mean(np.square(eo)))),
        "over": float(np.sqrt(np.mean(np.square(ev)))),
    }
    return {"golden": g1, "true": d1["true_c1"], "variants": variants, "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over, "f1": f1, "beta_twfe": beta_twfe}


def solve_step2(d2: dict) -> dict:
    yr, wk, reg, tier, sku = d2["yr"], d2["wk"], d2["region"], d2["tier"], d2["sku"]
    p0_c, p1_b, p2_r, qty, jnt = d2["p0_c"], d2["p1_b"], d2["p2_r"], d2["qty"], d2["joint_test"]
    p0, cost, p27 = d2["p0"], d2["cost"], d2["plan_2027"]

    lp_all = np.column_stack([np.log(p0_c / p0[0]), np.log(p1_b / p0[1]), np.log(p2_r / p0[2])])
    lq_all = np.log(qty)
    woy = wk % 52
    tiers_u = ("HYPERMARKET", "SUPERMARKET", "CONVENIENCE")

    def _fit_E(mask=None, robust="ols", ridge=0.0, seas=True, symmetric=False, exclude_joint=False):
        if mask is None:
            mask = np.ones(len(qty), dtype=bool)
        if exclude_joint:
            mask = mask & (jnt == 0)
        E_hat = np.zeros((3, 3))
        for j, sk in enumerate(SKUS):
            ms = mask & (sku == sk)
            # Fixed effects for (region, tier) + optional Fourier seasonality + 3 log-prices
            fe_cols = [((reg[ms] == r) & (tier[ms] == tr_u)).astype(float) for r in REGIONS for tr_u in tiers_u]
            cols = fe_cols + [lp_all[ms, 0], lp_all[ms, 1], lp_all[ms, 2]]
            if seas:
                cols += [np.sin(2 * np.pi * woy[ms] / 52.0), np.cos(2 * np.pi * woy[ms] / 52.0)]
            X = np.column_stack(cols)
            y = lq_all[ms]
            n_fe = len(fe_cols)
            if robust == "huber":
                b0 = np.linalg.lstsq(X, y, rcond=None)[0]; dl = 0.08
                def fg(p):
                    r = X @ p - y; ar = np.abs(r); qq = ar <= dl
                    return float(np.sum(np.where(qq, 0.5*r*r, dl*(ar - 0.5*dl)))), X.T @ np.where(qq, r, dl*np.sign(r))
                coef = minimize(fg, b0, jac=True, method="BFGS").x
            elif robust == "wls":
                w = np.sqrt(qty[ms])
                coef = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
            elif ridge > 0:
                pen = np.zeros(X.shape[1]); pen[n_fe:n_fe+3] = ridge
                coef = np.linalg.solve(X.T @ X + np.diag(pen), X.T @ y)
            else:
                coef = np.linalg.lstsq(X, y, rcond=None)[0]
            E_hat[j, :] = coef[n_fe:n_fe + 3]

        if symmetric:
            for a in range(3):
                for b in range(a + 1, 3):
                    avg = 0.5 * (E_hat[a, b] + E_hat[b, a])
                    E_hat[a, b] = E_hat[b, a] = avg

        out = {}
        for r in REGIONS:
            pr = np.array(p27[r]["pr"])
            q0 = np.array(p27[r]["q0"])
            lpr = np.log(pr)
            p_new = p0 * pr
            out[r] = float(sum(q0[j] * math.exp(float(E_hat[j] @ lpr)) * (p_new[j] - cost[j]) for j in range(3)))
        return out, E_hat

    # Linear-in-price-pct approximation variant (first-order linear elasticity)
    def _linear_approx():
        _, Eh = _fit_E(None, "ols", seas=True)
        out = {}
        for r in REGIONS:
            pr = np.array(p27[r]["pr"])
            q0 = np.array(p27[r]["q0"])
            dp = pr - 1.0
            p_new = p0 * pr
            out[r] = float(sum(q0[j] * max(0.2, 1.0 + float(Eh[j] @ dp)) * (p_new[j] - cost[j]) for j in range(3)))
        return out

    g2, E_g = _fit_E(None, "ols", seas=True)
    variants = {
        "V_S2_loglog_ols":       g2,
        "V_S2_loglog_noseas":    _fit_E(None, "ols", seas=False)[0],
        "V_S2_loglog_huber":     _fit_E(None, "huber", seas=True)[0],
        "V_S2_loglog_wls":       _fit_E(None, "wls", seas=True)[0],
        "V_S2_loglog_ridge":     _fit_E(None, "ols", ridge=0.5, seas=True)[0],
        "V_S2_loglog_sym":       _fit_E(None, "ols", seas=True, symmetric=True)[0],
        "V_S2_no_joint_ols":     _fit_E(None, "ols", seas=True, exclude_joint=True)[0],
        "V_S2_yr2425_only":      _fit_E(yr <= 2025, "ols", seas=True)[0],
        "V_S2_yr2526_only":      _fit_E(yr >= 2025, "ols", seas=True)[0],
        "V_S2_yr2026_only":      _fit_E(yr == 2026, "ols", seas=True)[0],
        "V_S2_hyper_super":      _fit_E(tier != "CONVENIENCE", "ols", seas=True)[0],
        "V_S2_no_vale_fit":      _fit_E(reg != "VALE-LEV", "ols", seas=True)[0],
        "V_S2_no_bilb_fit":      _fit_E(reg != "BILB-EUS", "ols", seas=True)[0],
        "V_S2_huber_sym":        _fit_E(None, "huber", seas=True, symmetric=True)[0],
    }

    # Wrong shortcuts:
    # 1. direct & rigorous: OWN-PRICE ONLY elasticities (E_own diagonal, ignoring cross-price substitution!)
    e_own = np.zeros(3)
    for j, sk in enumerate(SKUS):
        ms = (sku == sk) & (jnt == 0)
        fe_cols = [((reg[ms] == r) & (tier[ms] == tr_u)).astype(float) for r in REGIONS for tr_u in tiers_u]
        X = np.column_stack(fe_cols + [lp_all[ms, j], np.sin(2 * np.pi * woy[ms] / 52.0), np.cos(2 * np.pi * woy[ms] / 52.0)])
        e_own[j] = float(np.linalg.lstsq(X, lq_all[ms], rcond=None)[0][len(fe_cols)])
    # Also own-price on full data (slightly dampened by 16 joint weeks, still massively biased -> rigorous!)
    e_own_full = np.zeros(3)
    for j, sk in enumerate(SKUS):
        ms = sku == sk
        fe_cols = [((reg[ms] == r) & (tier[ms] == tr_u)).astype(float) for r in REGIONS for tr_u in tiers_u]
        X = np.column_stack(fe_cols + [lp_all[ms, j], np.sin(2 * np.pi * woy[ms] / 52.0), np.cos(2 * np.pi * woy[ms] / 52.0)])
        e_own_full[j] = float(np.linalg.lstsq(X, lq_all[ms], rcond=None)[0][len(fe_cols)])

    def _eval_diag(ed):
        out = {}
        for r in REGIONS:
            pr, q0 = np.array(p27[r]["pr"]), np.array(p27[r]["q0"])
            p_new = p0 * pr
            out[r] = float(sum(q0[j] * math.exp(ed[j] * math.log(pr[j])) * (p_new[j] - cost[j]) for j in range(3)))
        return out

    direct = _eval_diag(e_own)
    rigorous = _eval_diag(e_own_full)
    # ofs: ad-hoc 30% haircut on own-price elasticity without estimating cross-price matrix!
    ofs = _eval_diag(0.70 * e_own_full)
    # over: assumes ZERO net expansion (flat baseline volumes Q0 regardless of price cut -> kills BILB-EUS!)
    over = _eval_diag(np.zeros(3))

    # F2 out-of-time: train on 2024-2025 (yr <= 2025), score held-out 2026 JOINT multi-SKU price tests (jnt == 1)!
    m_tr = yr <= 2025
    _, E_tr = _fit_E(m_tr, "ols", seas=True)
    # Fit intercepts & own-price on 2024-2025
    eg, er, ed, eo, ev = [], [], [], [], []
    for j, sk in enumerate(SKUS):
        mt = m_tr & (sku == sk)
        fe_tr = [((reg[mt] == r) & (tier[mt] == tr_u)).astype(float) for r in REGIONS for tr_u in tiers_u]
        # Full cross-price fit on 2024-2025
        Xg = np.column_stack(fe_tr + [lp_all[mt, 0], lp_all[mt, 1], lp_all[mt, 2], np.sin(2*np.pi*woy[mt]/52), np.cos(2*np.pi*woy[mt]/52)])
        cg = np.linalg.lstsq(Xg, lq_all[mt], rcond=None)[0]
        Xo = np.column_stack(fe_tr + [lp_all[mt, j], np.sin(2*np.pi*woy[mt]/52), np.cos(2*np.pi*woy[mt]/52)])
        co = np.linalg.lstsq(Xo, lq_all[mt], rcond=None)[0]
        Xz = np.column_stack(fe_tr + [np.sin(2*np.pi*woy[mt]/52), np.cos(2*np.pi*woy[mt]/52)])
        cz = np.linalg.lstsq(Xz, lq_all[mt], rcond=None)[0]
        # Score held-out 2026 joint price test weeks in log-volume * 100 (percentage points!)
        mte = (jnt == 1) & (sku == sk)
        fe_te = [((reg[mte] == r) & (tier[mte] == tr_u)).astype(float) for r in REGIONS for tr_u in tiers_u]
        s_te, c_te = np.sin(2*np.pi*woy[mte]/52), np.cos(2*np.pi*woy[mte]/52)
        yg = np.column_stack(fe_te + [lp_all[mte, 0], lp_all[mte, 1], lp_all[mte, 2], s_te, c_te]) @ cg
        yo_p = np.column_stack(fe_te + [lp_all[mte, j], s_te, c_te]) @ co
        co_ofs = co.copy(); co_ofs[len(fe_tr)] *= 0.70
        yofs_p = np.column_stack(fe_te + [lp_all[mte, j], s_te, c_te]) @ co_ofs
        yz = np.column_stack(fe_te + [s_te, c_te]) @ cz
        y_act = lq_all[mte]
        eg.extend(100.0 * (yg - y_act))
        er.extend(100.0 * (yo_p - y_act))
        ed.extend(100.0 * (yo_p - y_act))
        eo.extend(100.0 * (yofs_p - y_act))
        ev.extend(100.0 * (yz - y_act))

    f2 = {
        "golden": float(np.sqrt(np.mean(np.square(eg)))), "rigorous": float(np.sqrt(np.mean(np.square(er)))),
        "direct": float(np.sqrt(np.mean(np.square(ed)))), "ofs": float(np.sqrt(np.mean(np.square(eo)))),
        "over": float(np.sqrt(np.mean(np.square(ev)))),
    }
    return {"golden": g2, "true": d2["true_c2"], "variants": variants, "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over, "f2": f2, "E": E_g, "e_own": e_own_full}


def solve_step3(d3: dict) -> dict:
    yr, reg, arm, x1, x2, obs, y_obs = d3["yr"], d3["region"], d3["arm"], d3["x1"], d3["x2"], d3["obs"], d3["y_obs"]
    p27 = d3["plan_2027"]
    X_all = np.column_stack([x1, x2])

    # Helper: Prior-shift estimation of P(Y=1 | region, arm) via universal covariates (x1, x2)!
    def _fit_prior_shift(mask=None, method="gmm_em", feat="both", per_arm_cal=True):
        if mask is None:
            mask = np.ones(len(obs), dtype=bool)
        if feat == "x1":
            F = x1[:, None]
        elif feat == "x2":
            F = x2[:, None]
        else:
            F = X_all

        # Calibrate class-conditional moments/densities p(x | Y=1) and p(x | Y=0) from labelled rows
        def _cal_params(a_val):
            m_cal = mask & (obs == 1) & ((arm == a_val) if per_arm_cal else np.ones(len(obs), dtype=bool))
            F1 = F[m_cal & (y_obs == 1)]
            F0 = F[m_cal & (y_obs == 0)]
            m1, m0 = F1.mean(axis=0), F0.mean(axis=0)
            c1 = np.cov(F1.T) if F.shape[1] > 1 else np.array([[float(np.var(F1))]])
            c0 = np.cov(F0.T) if F.shape[1] > 1 else np.array([[float(np.var(F0))]])
            if method == "pooled_cov_em":
                cp = 0.5 * (c1 + c0)
                c1, c0 = cp, cp
            return m1, m0, c1, c0, F1, F0

        cal = {0: _cal_params(0), 1: _cal_params(1)}

        def _mvn_logpdf(X, mu, cov):
            d = X.shape[1]
            diff = X - mu
            inv = np.linalg.inv(cov + 1e-6 * np.eye(d))
            sign, logdet = np.linalg.slogdet(cov + 1e-6 * np.eye(d))
            quad = np.sum((diff @ inv) * diff, axis=1)
            return -0.5 * (d * math.log(2 * math.pi) + logdet + quad)

        # For BBSE (Black-Box Shift Estimation): train a simple linear discriminant classifier on labelled rows
        out = {}
        pi_est = {}
        for r in REGIONS:
            pis = {}
            for a_val in (0, 1):
                m_ra = mask & (reg == r) & (arm == a_val)
                Fra = F[m_ra]
                m1, m0, c1, c0, F1, F0 = cal[a_val]
                if method in ("gmm_em", "pooled_cov_em"):
                    lp1 = _mvn_logpdf(Fra, m1, c1)
                    lp0 = _mvn_logpdf(Fra, m0, c0)
                    pi = 0.25
                    for _ in range(40):
                        # E-step
                        a1 = math.log(max(pi, 1e-6)) + lp1
                        a0 = math.log(max(1.0 - pi, 1e-6)) + lp0
                        mx = np.maximum(a1, a0)
                        w1 = np.exp(a1 - mx) / (np.exp(a1 - mx) + np.exp(a0 - mx))
                        pi = float(np.clip(np.mean(w1), 0.01, 0.99))
                    pis[a_val] = pi
                elif method == "gmm_em_unlab":
                    # Run EM strictly on UNLABELLED rows, then combine with known labelled count!
                    m_u = m_ra & (obs == 0)
                    m_l = m_ra & (obs == 1)
                    Fu = F[m_u]
                    lp1 = _mvn_logpdf(Fu, m1, c1)
                    lp0 = _mvn_logpdf(Fu, m0, c0)
                    pi_u = 0.20
                    for _ in range(40):
                        a1 = math.log(max(pi_u, 1e-6)) + lp1
                        a0 = math.log(max(1.0 - pi_u, 1e-6)) + lp0
                        mx = np.maximum(a1, a0)
                        w1 = np.exp(a1 - mx) / (np.exp(a1 - mx) + np.exp(a0 - mx))
                        pi_u = float(np.clip(np.mean(w1), 0.01, 0.99))
                    n_u, n_l = int(np.sum(m_u)), int(np.sum(m_l))
                    y_l_sum = float(np.sum(y_obs[m_l]))
                    pis[a_val] = (y_l_sum + pi_u * n_u) / (n_l + n_u)
                elif method == "moment_ols":
                    # Moment matching: E[F_ra] = pi * m1 + (1-pi) * m0 -> pi = (m1-m0).(mean(F)-m0) / ||m1-m0||^2
                    diff = m1 - m0
                    pis[a_val] = float(np.clip(np.dot(diff, Fra.mean(axis=0) - m0) / np.dot(diff, diff), 0.01, 0.99))
                elif method == "bbse_soft":
                    # Soft-score confusion matrix inversion (mean linear score)
                    cp = 0.5 * (c1 + c0)
                    w_lda = np.linalg.solve(cp + 1e-6 * np.eye(F.shape[1]), m1 - m0)
                    s1 = float(np.mean(F1 @ w_lda))
                    s0 = float(np.mean(F0 @ w_lda))
                    sq = float(np.mean(Fra @ w_lda))
                    pis[a_val] = float(np.clip((sq - s0) / max(s1 - s0, 1e-4), 0.01, 0.99))
                elif method == "bbse_lda":
                    # Hard-threshold LDA confusion-matrix inversion (BBSE)
                    cp = 0.5 * (c1 + c0)
                    w_lda = np.linalg.solve(cp + 1e-6 * np.eye(F.shape[1]), m1 - m0)
                    thr = 0.5 * float(np.dot(w_lda, m1 + m0))
                    p11 = float(np.mean((F1 @ w_lda) >= thr))
                    p10 = float(np.mean((F0 @ w_lda) >= thr))
                    q_hat = float(np.mean((Fra @ w_lda) >= thr))
                    pis[a_val] = float(np.clip((q_hat - p10) / max(p11 - p10, 1e-4), 0.01, 0.99))
                elif method == "logistic_saerens":
                    # Fit logistic P(Y=1|x) on labelled rows of arm a_val, then Saerens EM prior adjustment on Fra!
                    m_cal = mask & (obs == 1) & ((arm == a_val) if per_arm_cal else np.ones(len(obs), dtype=bool))
                    Fc, yc = F[m_cal], y_obs[m_cal].astype(float)
                    Xc = np.column_stack([np.ones(len(Fc)), Fc])
                    pi_s = float(np.mean(yc))
                    def nll(b):
                        z = np.clip(Xc @ b, -20, 20)
                        p = 1.0 / (1.0 + np.exp(-z))
                        return float(-np.sum(yc * np.log(p + 1e-12) + (1 - yc) * np.log(1 - p + 1e-12))), Xc.T @ (p - yc)
                    bl = minimize(nll, np.zeros(Xc.shape[1]), jac=True, method="BFGS").x
                    Xra = np.column_stack([np.ones(len(Fra)), Fra])
                    p_src = 1.0 / (1.0 + np.exp(-np.clip(Xra @ bl, -20, 20)))
                    pi = pi_s
                    for _ in range(40):
                        num = (pi / pi_s) * p_src
                        den = num + ((1.0 - pi) / (1.0 - pi_s)) * (1.0 - p_src)
                        pi = float(np.clip(np.mean(num / den), 0.01, 0.99))
                    pis[a_val] = pi
            pi_est[r] = pis
            out[r] = float(p27[r]["scale_eurk"] * (pis[1] - pis[0]))
        return out, pi_est

    g3, pi_g3 = _fit_prior_shift(None, "gmm_em", "both", True)
    variants = {
        "V_S3_gmm_em_arm":      g3,
        "V_S3_gmm_em_pool":     _fit_prior_shift(None, "gmm_em", "both", False)[0],
        "V_S3_gmm_unlab_arm":   _fit_prior_shift(None, "gmm_em_unlab", "both", True)[0],
        "V_S3_gmm_unlab_pool":  _fit_prior_shift(None, "gmm_em_unlab", "both", False)[0],
        "V_S3_pooled_cov_arm":  _fit_prior_shift(None, "pooled_cov_em", "both", True)[0],
        "V_S3_pooled_cov_pool": _fit_prior_shift(None, "pooled_cov_em", "both", False)[0],
        "V_S3_moment_both_arm": _fit_prior_shift(None, "moment_ols", "both", True)[0],
        "V_S3_moment_both_pl":  _fit_prior_shift(None, "moment_ols", "both", False)[0],
        "V_S3_bbse_soft_arm":   _fit_prior_shift(None, "bbse_soft", "both", True)[0],
        "V_S3_bbse_soft_pool":  _fit_prior_shift(None, "bbse_soft", "both", False)[0],
        "V_S3_bbse_lda_arm":    _fit_prior_shift(None, "bbse_lda", "both", True)[0],
        "V_S3_bbse_lda_pool":   _fit_prior_shift(None, "bbse_lda", "both", False)[0],
        "V_S3_saerens_arm":     _fit_prior_shift(None, "logistic_saerens", "both", True)[0],
        "V_S3_saerens_pool":    _fit_prior_shift(None, "logistic_saerens", "both", False)[0],
    }

    # Wrong shortcuts:
    # 1. direct: raw labelled-only Treatment minus Control adoption rate (floored at 0.0 because negative ad lift is zeroed/negative)
    direct = {}
    for r in REGIONS:
        mt = (reg == r) & (arm == 1) & (obs == 1)
        mc = (reg == r) & (arm == 0) & (obs == 1)
        direct[r] = float(p27[r]["scale_eurk"] * (float(np.mean(y_obs[mt])) - float(np.mean(y_obs[mc]))))

    # 2. rigorous: covariate-adjusted logistic regression on labelled rows (Y ~ arm + x1 + x2 per region -> STILL shifted by arm-dependent scan odds!)
    rigorous = {}
    for r in REGIONS:
        mr = (reg == r) & (obs == 1)
        Xr = np.column_stack([np.ones(np.sum(mr)), arm[mr].astype(float), x1[mr], x2[mr]])
        yr_v = y_obs[mr].astype(float)
        def nll(b):
            z = np.clip(Xr @ b, -20, 20)
            p = 1.0 / (1.0 + np.exp(-z))
            return float(-np.sum(yr_v * np.log(p + 1e-12) + (1 - yr_v) * np.log(1 - p + 1e-12))), Xr.T @ (p - yr_v)
        br = minimize(nll, np.zeros(4), jac=True, method="BFGS").x
        # Predict counterfactual average treatment effect over ALL households in region r using labelled logistic model!
        m_all_r = reg == r
        Xt = np.column_stack([np.ones(np.sum(m_all_r)), np.ones(np.sum(m_all_r)), x1[m_all_r], x2[m_all_r]])
        Xc = np.column_stack([np.ones(np.sum(m_all_r)), np.zeros(np.sum(m_all_r)), x1[m_all_r], x2[m_all_r]])
        pt = 1.0 / (1.0 + np.exp(-np.clip(Xt @ br, -20, 20)))
        pc = 1.0 / (1.0 + np.exp(-np.clip(Xc @ br, -20, 20)))
        rigorous[r] = float(p27[r]["scale_eurk"] * float(np.mean(pt - pc)))

    # 3. ofs (one-fact shortcut): fits separate arm-specific logistic scorers P(Y=1|x1,x2) on Treatment and Control
    #    labelled rows WITHOUT prior-shift re-estimation on the unlabelled pool -> preserves the arm-dependent volunteering
    #    prior distortion across regions!
    bp_arm = {}
    for a_v in (0, 1):
        mla = (obs == 1) & (arm == a_v)
        Xla = np.column_stack([np.ones(np.sum(mla)), x1[mla], x2[mla]])
        yla = y_obs[mla].astype(float)
        def _nll_a(b, Xm=Xla, ym=yla):
            z = np.clip(Xm @ b, -20, 20); p = 1.0 / (1.0 + np.exp(-z))
            return float(-np.sum(ym * np.log(p + 1e-12) + (1 - ym) * np.log(1 - p + 1e-12))), Xm.T @ (p - ym)
        bp_arm[a_v] = minimize(_nll_a, np.zeros(3), jac=True, method="BFGS").x
    ofs = {}
    for r in REGIONS:
        mt = (reg == r) & (arm == 1)
        mc = (reg == r) & (arm == 0)
        pt = 1.0 / (1.0 + np.exp(-np.clip(np.column_stack([np.ones(np.sum(mt)), x1[mt], x2[mt]]) @ bp_arm[1], -20, 20)))
        pc = 1.0 / (1.0 + np.exp(-np.clip(np.column_stack([np.ones(np.sum(mc)), x1[mc], x2[mc]]) @ bp_arm[0], -20, 20)))
        ofs[r] = float(p27[r]["scale_eurk"] * float(np.mean(pt) - np.mean(pc)))

    # 4. over: ignores Control baseline / uses raw Treatment labelled scan-rate minus 20% baseline (or raw labelled Treatment
    #    adoption minus true Control -> hugely over-credits VIGO-GAL!)
    over = {}
    for r in REGIONS:
        mt_l = (reg == r) & (arm == 1) & (obs == 1)
        over[r] = float(p27[r]["scale_eurk"] * (float(np.mean(y_obs[mt_l])) - pi_g3[r][0]))

    # F3 out-of-time: train on 2025 ONLY, predict held-out 2026 ALL-household mean behavioral signal (E[x1], E[x2])
    # across all 12 (region x arm) cells from each method's implied adoption rate pi_{r,a}:
    #   E_hat[x] = pi_hat * mu1_2025 + (1 - pi_hat) * mu0_2025  vs observed 2026 mean(x_all)!
    m25 = yr == 2025
    m26 = yr == 2026
    mu1_25 = X_all[m25 & (obs == 1) & (y_obs == 1)].mean(axis=0)
    mu0_25 = X_all[m25 & (obs == 1) & (y_obs == 0)].mean(axis=0)
    _, pi_25 = _fit_prior_shift(m25, "gmm_em", "both", True)

    # Also fit 2025 pooled logit (ofs) and 2025 region-arm labelled logit (rigorous)
    m25l = m25 & (obs == 1)
    X25l = np.column_stack([np.ones(np.sum(m25l)), x1[m25l], x2[m25l]])
    y25l = y_obs[m25l].astype(float)
    bp25 = minimize(lambda b: (float(-np.sum(y25l*np.log(1/(1+np.exp(-np.clip(X25l@b,-20,20)))+1e-12) + (1-y25l)*np.log(1-1/(1+np.exp(-np.clip(X25l@b,-20,20)))+1e-12))),
                               X25l.T @ (1/(1+np.exp(-np.clip(X25l@b,-20,20))) - y25l)), np.zeros(3), jac=True, method="BFGS").x

    eg, er, ed, eo, ev = [], [], [], [], []
    for r in REGIONS:
        mr25 = m25 & (reg == r) & (obs == 1)
        Xr25 = np.column_stack([np.ones(np.sum(mr25)), arm[mr25].astype(float), x1[mr25], x2[mr25]])
        yr25 = y_obs[mr25].astype(float)
        br25 = minimize(lambda b: (float(-np.sum(yr25*np.log(1/(1+np.exp(-np.clip(Xr25@b,-20,20)))+1e-12) + (1-yr25)*np.log(1-1/(1+np.exp(-np.clip(Xr25@b,-20,20)))+1e-12))),
                                   Xr25.T @ (1/(1+np.exp(-np.clip(Xr25@b,-20,20))) - yr25)), np.zeros(4), jac=True, method="BFGS").x
        for a_val in (0, 1):
            m_te = m26 & (reg == r) & (arm == a_val)
            obs_mean_x = X_all[m_te].mean(axis=0)
            # Implied pi for each route on 2025:
            pi_g_v = pi_25[r][a_val]
            pi_d_v = float(np.mean(y_obs[m25 & (reg == r) & (arm == a_val) & (obs == 1)]))
            X_ra25 = np.column_stack([np.ones(np.sum(m25 & (reg == r) & (arm == a_val))),
                                      np.full(np.sum(m25 & (reg == r) & (arm == a_val)), float(a_val)),
                                      x1[m25 & (reg == r) & (arm == a_val)], x2[m25 & (reg == r) & (arm == a_val)]])
            pi_r_v = float(np.mean(1.0 / (1.0 + np.exp(-np.clip(X_ra25 @ br25, -20, 20)))))
            X_ofs25 = np.column_stack([np.ones(np.sum(m25 & (reg == r) & (arm == a_val))),
                                       x1[m25 & (reg == r) & (arm == a_val)], x2[m25 & (reg == r) & (arm == a_val)]])
            pi_o_v = float(np.mean(1.0 / (1.0 + np.exp(-np.clip(X_ofs25 @ bp25, -20, 20)))))
            pi_v_v = pi_d_v if a_val == 1 else pi_g_v

            for arr, pv in [(eg, pi_g_v), (er, pi_r_v), (ed, pi_d_v), (eo, pi_o_v), (ev, pi_v_v)]:
                pred_x = pv * mu1_25 + (1.0 - pv) * mu0_25
                arr.extend(100.0 * (pred_x - obs_mean_x))

    f3 = {
        "golden": float(np.sqrt(np.mean(np.square(eg)))), "rigorous": float(np.sqrt(np.mean(np.square(er)))),
        "direct": float(np.sqrt(np.mean(np.square(ed)))), "ofs": float(np.sqrt(np.mean(np.square(eo)))),
        "over": float(np.sqrt(np.mean(np.square(ev)))),
    }
    return {"golden": g3, "true": d3["true_c3"], "variants": variants, "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over, "f3": f3, "pi_est": pi_g3}


def run_core():
    d1 = generate_step1_data(SEED + 101)
    d2 = generate_step2_data(SEED + 202)
    d3 = generate_step3_data(SEED + 303)

    r1 = solve_step1(d1)
    r2 = solve_step2(d2)
    r3 = solve_step3(d3)

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    t1, t2, t3 = r1["true"], r2["true"], r3["true"]
    gold_mem = combine_tot(g1, g2, g3)
    truth_mem = combine_tot(t1, t2, t3)
    rig_mem = combine_tot(r1["rigorous"], r2["rigorous"], r3["rigorous"])
    dir_mem = combine_tot(r1["direct"], r2["direct"], r3["direct"])

    print("=== ag_task11 v3 (Solterra Iberica, Spain, EUR k) ===")
    print(f"{'Region':10s} | {'C1(TV)':>7s} {'C2(Px)':>7s} {'C3(Dig)':>7s} | {'GOLD':>7s} {'TRUTH':>7s} | {'RIGOR':>7s} {'DIR':>7s} | {'TIER'}")
    for r in REGIONS:
        print(f"{r:10s} | {g1[r]:7.2f} {g2[r]:7.2f} {g3[r]:7.2f} | {gold_mem[r]:7.2f} {truth_mem[r]:7.2f} | {rig_mem[r]:7.2f} {dir_mem[r]:7.2f} | {classify_region(gold_mem[r])}")

    v1_maps = list(r1["variants"].values())
    v2_maps = list(r2["variants"].values())
    v3_maps = list(r3["variants"].values())

    gold_sig = call_sig(gold_mem)
    cart_flips = 0
    cart_min_margin = 1e9
    for m1, m2, m3 in itertools.product(v1_maps, v2_maps, v3_maps):
        ct = combine_tot(m1, m2, m3)
        if call_sig(ct) != gold_sig:
            cart_flips += 1
        cart_min_margin = min(cart_min_margin, min_margin(ct))
    print(f"\nCartesian (14x14x14=2744): flips={cart_flips}, min_margin={cart_min_margin:.2f}")

    fam_list = [combine_tot(m1, g2, g3) for m1 in v1_maps] + [combine_tot(g1, m2, g3) for m2 in v2_maps] + [combine_tot(g1, g2, m3) for m3 in v3_maps]

    lattice = {}
    for s1_l in (False, True):
        for s2_l in (False, True):
            for s3_l in (False, True):
                lbl = "+".join([x for x, fl in [("S1", s1_l), ("S2", s2_l), ("S3", s3_l)] if fl]) or "none"
                m1 = r1["rigorous"] if s1_l else g1
                m2 = r2["rigorous"] if s2_l else g2
                m3 = r3["rigorous"] if s3_l else g3
                lattice[lbl] = combine_tot(m1, m2, m3)

    f1, f2, f3 = r1["f1"], r2["f2"], r3["f3"]
    def comp(k):
        return ((f1[k]/f1["golden"]) * (f2[k]/f2["golden"]) * (f3[k]/f3["golden"])) ** (1.0/3.0)
    print("\nFalsification:")
    print(f"  F1 (2026 CTV RMSE)   : golden={f1['golden']:.3f} (1.00x), rig={f1['rigorous']:.3f} ({f1['rigorous']/f1['golden']:.2f}x), dir={f1['direct']:.3f}, ofs={f1['ofs']:.3f}, over={f1['over']:.3f}")
    print(f"  F2 (2026 Joint Px)   : golden={f2['golden']:.3f} (1.00x), rig={f2['rigorous']:.3f} ({f2['rigorous']/f2['golden']:.2f}x), dir={f2['direct']:.3f}, ofs={f2['ofs']:.3f}, over={f2['over']:.3f}")
    print(f"  F3 (2026 Unlab X)    : golden={f3['golden']:.3f} (1.00x), rig={f3['rigorous']:.3f} ({f3['rigorous']/f3['golden']:.2f}x), dir={f3['direct']:.3f}, ofs={f3['ofs']:.3f}, over={f3['over']:.3f}")
    print(f"  Composite: direct={comp('direct'):.2f}x, rigorous={comp('rigorous'):.2f}x, ofs={comp('ofs'):.2f}x, over={comp('over'):.2f}x")

    # ae23e84 guard
    grid_scales = np.linspace(0.20, 3.00, 281)
    def check_grid(label, base_map, gm, fms, rs, pad_fl=2.5):
        bands = {}
        for r in rs:
            vs = [m[r] for m in fms] + [gm[r]]
            lo, hi = min(vs), max(vs)
            pad = max(0.25 * (hi - lo), pad_fl)
            bands[r] = (lo - pad, hi + pad)
        max_in = max(sum(1 for r in rs if bands[r][0] <= sc * base_map[r] <= bands[r][1]) for sc in grid_scales)
        print(f"  {label:28s}: max_in = {max_in} / {len(rs)}  ({'PASS' if max_in <= 1 else 'FAIL'})")
        return max_in

    print("\n=== ae23e84 MULTI-UNIT SCALAR SETTING-GRID GUARD ===")
    ae_ok = True
    for lbl, rm, gm, fm, rs in [
        ("S1_direct_pool_scale",   r1["direct"],   g1, v1_maps, ["BARC-CAT", "VIGO-GAL"]),
        ("S1_rigorous_twfe_scale", r1["rigorous"], g1, v1_maps, ["BARC-CAT", "VIGO-GAL"]),
        ("S1_ofs_post6_scale",     r1["ofs"],      g1, v1_maps, ["BARC-CAT", "VIGO-GAL"]),
        ("S1_over_mature_scale",   r1["over"],     g1, v1_maps, ["BARC-CAT", "VIGO-GAL"]),
        ("S2_direct_own_scale",    r2["direct"],   g2, v2_maps, ["VALE-LEV", "BILB-EUS"]),
        ("S2_rigorous_own_scale",  r2["rigorous"], g2, v2_maps, ["VALE-LEV", "BILB-EUS"]),
        ("S2_ofs_haircut_scale",   r2["ofs"],      g2, v2_maps, ["VALE-LEV", "BILB-EUS"]),
        ("S2_over_zero_scale",     r2["over"],     g2, v2_maps, ["VALE-LEV", "BILB-EUS"]),
        ("S3_direct_lab_scale",    r3["direct"],   g3, v3_maps, ["SEVI-AND", "VIGO-GAL"]),
        ("S3_rigorous_lgt_scale",  r3["rigorous"], g3, v3_maps, ["SEVI-AND", "VIGO-GAL"]),
        ("S3_ofs_pool_scale",      r3["ofs"],      g3, v3_maps, ["SEVI-AND", "VIGO-GAL"]),
        ("S3_over_labt_scale",     r3["over"],     g3, v3_maps, ["SEVI-AND", "VIGO-GAL"]),
    ]:
        ae_ok &= (check_grid(lbl, rm, gm, fm, rs) <= 1)
    print(f"  ae23e84 overall: {'PASS' if ae_ok else 'FAIL'}\n")

    gen_s1 = {r: 0.70 * r1["direct"][r] + 0.30 * g1[r] for r in REGIONS}
    gen_s2 = {r: 0.70 * r2["direct"][r] + 0.30 * g2[r] for r in REGIONS}
    gen_s3 = {r: 0.70 * r3["direct"][r] + 0.30 * g3[r] for r in REGIONS}
    hedge_s1 = {r: 0.50 * r1["rigorous"][r] + 0.50 * g1[r] for r in REGIONS}
    hedge_s2 = {r: 0.50 * r2["rigorous"][r] + 0.50 * g2[r] for r in REGIONS}
    hedge_s3 = {r: 0.50 * r3["rigorous"][r] + 0.50 * g3[r] for r in REGIONS}

    def make_fig(fid, step_name, ext, gm, fms, rigm, dirm, genm, hedgem, cutm, sid, pad_fl=2.5):
        gv = ext(gm); vs = [ext(m) for m in fms]
        lo, hi = min(vs + [gv]), max(vs + [gv])
        pad = max(0.25 * (hi - lo), pad_fl)
        lv = {k: ext(rigm if (k != "none" and sid in k.split("+")) else gm) for k in lattice}
        return {
            "id": fid, "step": step_name, "golden": gv, "band": [round(lo - pad, 2), round(hi + pad, 2)], "family": vs,
            "lattice": lv,
            "routes": {"direct": ext(dirm), "rigorous": ext(rigm), "generous": ext(genm), "hedge": ext(hedgem), "cutoff": ext(cutm)},
        }

    figures = [
        make_fig("S1_BARC_c1", "Step1", lambda m: m["BARC-CAT"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["rigorous"], "S1"),
        make_fig("S1_VIGO_c1", "Step1", lambda m: m["VIGO-GAL"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["rigorous"], "S1"),
        make_fig("S2_VALE_c2", "Step2", lambda m: m["VALE-LEV"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["rigorous"], "S2"),
        make_fig("S2_BILB_c2", "Step2", lambda m: m["BILB-EUS"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["rigorous"], "S2"),
        make_fig("S3_SEVI_c3", "Step3", lambda m: m["SEVI-AND"], g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["rigorous"], "S3"),
        make_fig("S3_VIGO_c3", "Step3", lambda m: m["VIGO-GAL"], g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["rigorous"], "S3"),
    ]

    spec = {
        "task": "ag_task11",
        "rubric": "v6",
        "call": "lines",
        "members": {
            r: {
                "lines": [LINE_EURK],
                "truth": truth_mem[r],
                "golden": gold_mem[r],
                "family": [fm[r] for fm in fam_list],
                "routes": {"direct": dir_mem[r], "rigorous": rig_mem[r]},
            }
            for r in REGIONS
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "BARC-CAT",
                "said_out_loud": "Connected-TV brand equity builds over months since each cluster's staggered launch, so static two-way fixed effects compares late starters against still-ramping early starters and severely attenuates mature BARC-CAT lift unless estimated by event time against not-yet/never-treated clusters.",
                "steps_left": 4,
                "precedents": ["L21", "L23", "L39"],
                "sides": {"over": combine_tot(r1["over"], g2, g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(r1["ofs"], g2, g3),
                    "figures": {"S1_BARC_c1": r1["ofs"]["BARC-CAT"], "S1_VIGO_c1": r1["ofs"]["VIGO-GAL"]},
                },
            },
            "S2": {
                "axis": "against",
                "opens": "VALE-LEV",
                "said_out_loud": "Historical promotions cut one coffee line at a time, so own-price elasticities absorb cross-line switching and massively overstate VALE-LEV's coordinated all-3-line 2027 price cut unless the full cross-price demand matrix is estimated.",
                "steps_left": 4,
                "precedents": ["L118", "L14", "L11"],
                "sides": {"over": combine_tot(g1, r2["over"], g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, r2["ofs"], g3),
                    "figures": {"S2_VALE_c2": r2["ofs"]["VALE-LEV"], "S2_BILB_c2": r2["ofs"]["BILB-EUS"]},
                },
            },
            "S3": {
                "axis": "who",
                "opens": "SEVI-AND",
                "said_out_loud": "Receipt-scan conversion labels are volunteered at rates depending on both true brand adoption and the treatment arm's QR scan prompt, so labelled-only comparisons and labelled regressions hide SEVI-AND's lift unless arm-specific priors are re-estimated on the unlabelled population.",
                "steps_left": 4,
                "precedents": ["L53", "L82", "L56"],
                "sides": {"over": combine_tot(g1, g2, r3["over"])},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, g2, r3["ofs"]),
                    "figures": {"S3_SEVI_c3": r3["ofs"]["SEVI-AND"], "S3_VIGO_c3": r3["ofs"]["VIGO-GAL"]},
                },
            },
        },
        "steps": {
            "Step1": {"title": "Staggered Connected-TV Brand-Equity Incremental Margin C1 (EUR k)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Coordinated Multi-Line Price-Campaign Gross Margin C2 (EUR k)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Unlabelled-Adjusted Digital-Conversion Incremental Margin C3 (EUR k)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "lattice": lattice,
        "falsification": {
            "check": "Composite out-of-time 2026 falsification across mature/early CTV waves (F1), 2026 joint all-3-SKU price tests (F2), and 2026 all-household behavioral signal means (F3)",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.00,
            "rivals": {"direct": comp("direct"), "rigorous": comp("rigorous"), "ofs": comp("ofs"), "over": comp("over")},
        },
        "run_routes": {
            "generous": combine_tot(gen_s1, gen_s2, gen_s3),
            "calibrated": {"none": "Zero shipped files observe 2027 campaign outcomes; all checks use 2024-2026 out-of-time slices."},
            "hedge": combine_tot(hedge_s1, hedge_s2, hedge_s3),
            "hedge:40_60": {r: 0.40 * rig_mem[r] + 0.60 * gold_mem[r] for r in REGIONS},
            "hedge:60_40": {r: 0.60 * rig_mem[r] + 0.40 * gold_mem[r] for r in REGIONS},
            "cutoff": combine_tot(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
            "cutoff:pool_all": combine_tot(r1["ofs"], r2["ofs"], r3["ofs"]),
        },
    }

    rc = corelib.run(spec)
    mm = min_margin(gold_mem)
    audit_ok = (rc == 0 and cart_flips == 0 and ae_ok and cart_min_margin >= 8.0)
    print(f"AUDIT {'PASS' if audit_ok else 'FAIL'}  rc={rc}, cart_flips={cart_flips}, min_margin={mm:.2f}, cart_min_margin={cart_min_margin:.2f}, ae23e84={'PASS' if ae_ok else 'FAIL'}")
    sys.exit(0 if audit_ok else 1)


if __name__ == "__main__":
    run_core()
