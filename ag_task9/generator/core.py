#!/usr/bin/env python3
"""
ag_task9 v3 core mathematical proof (Level 5, 3 zero-build open lessons, 3 distinct axes).

World: British Columbia River Basin Flood Authority (BCRBFA), Canada (cm projected 2027 Freshet Peak Flood Stage Index).
Domain: physical-environmental-sciences / hydrology-flood-frequency / forecasting.
Statutory rule (BCRBFA-FLD-2027):
  Each active river sub-basin's Projected 2027 Freshet Peak Flood Stage Index (cm) equals the exact additive sum of
  three mutually exclusive hydraulic stage components:
    Total_b = H1_b (Naturalized Design-Storm Runoff Surge Net of Approved 2027 Emergency Bypass Relief)
            + H2_b (Multi-Day Antecedent Catchment Storage Surge at Day-6 Freshet Peak)
            + H3_b (Overbank Floodplain & Secondary Woody-Debris Bridge Backwater Stage)
  Statutory classification (inclusive threshold 320.0 cm):
    LEVEE_REINFORCEMENT_REQUIRED >= 320.0 cm
    ROUTINE_SURVEILLANCE         <  320.0 cm

Three independent hard steps (zero-build open lessons on 3 distinct axes, zero R-reflex overlaps):
  Step 1 (against -> outcome_carries_policy_under_review):
    Historical downstream gauge stages already carry endogenous emergency bypass drawdowns (strongly correlated with
    storm inflow Q). Regressing recorded stage on Q (or fitting a historical rating curve) measures only the attenuated
    post-bypass residual, hiding THOM-KAM below 320 cm when its 2027 habitat rule cuts bypass allowance. Adding back
    historical bypass relief (identified from scheduled off-storm gate tests and joint storm-bypass records) recovers
    true natural storm slope before applying 2027 bypass caps.
  Step 2 (when -> projection_holds_moving_intermediate):
    Catchment storage S_t evolves recursively day-by-day (S_t = rho*S_{t-1} + eta*I_t) and drives detention stage H2_t.
    Historical storms were mostly isolated 1-2 day pulses, whereas SKEE-TER's 2027 design freshet is a sustained 6-day
    atmospheric river. Holding antecedent storage fixed at its historical mean or Day-0 baseline (or applying a 1-day
    lag) misses compounding saturation on SKEE-TER and wrongly clears it.
  Step 3 (who -> second_channel_past_plateau, precedent L42):
    Main-channel hydraulic depth flattens onto the wide floodplain plateau above bankfull flow F_bf = 100 m3/s, so
    marginal curves of stage vs flow appear flat. Past bankfull, mobilized woody debris W drives a secondary bridge-pier
    jam backwater surcharge theta_3 * W * max(0, F - 100) identified in fixed-flow slices above bankfull. Capping at the
    floodplain plateau or fitting additive W wrongly clears COLU-REV when 2027 salvage/wildfire debris surges.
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

SEED = 9031
BASINS = ("FRAS-LOW", "THOM-KAM", "SKEE-TER", "COLU-REV", "PEAC-FSJ", "NECH-PRG")
BASIN_NAMES = {
    "FRAS-LOW": "Fraser Lower Mainland Basin",
    "THOM-KAM": "Thompson Kamloops Interior Basin",
    "SKEE-TER": "Skeena Terrace Coastal Basin",
    "COLU-REV": "Columbia Revelstoke Trench Basin",
    "PEAC-FSJ": "Peace Fort Nelson Foothills Basin",
    "NECH-PRG": "Nechako Prince George Plateau Basin",
}
LINE_CM = 320.0


def classify_basin(v: float, line: float = LINE_CM) -> str:
    return "LEVEE_REINFORCEMENT_REQUIRED" if float(v) >= float(line) else "ROUTINE_SURVEILLANCE"


def classify_all(tot: dict[str, float], line: float = LINE_CM) -> dict[str, str]:
    return {b: classify_basin(tot[b], line) for b in BASINS}


def call_sig(tot: dict[str, float]) -> str:
    t = classify_all(tot)
    req = ",".join(sorted(b for b in BASINS if t[b] == "LEVEE_REINFORCEMENT_REQUIRED"))
    rtn = ",".join(sorted(b for b in BASINS if t[b] == "ROUTINE_SURVEILLANCE"))
    return f"REQ:[{req}]|RTN:[{rtn}]"


def combine_tot(m1: dict[str, float], m2: dict[str, float], m3: dict[str, float]) -> dict[str, float]:
    return {b: float(m1[b]) + float(m2[b]) + float(m3[b]) for b in BASINS}


def min_margin(tot: dict[str, float], line: float = LINE_CM) -> float:
    return min(abs(float(tot[b]) - line) for b in BASINS)


# ---------------------------------------------------------------------------
# Step 1 Data: Outcome Carries Policy Under Review (Endogenous Bypass Drawdown)
# ---------------------------------------------------------------------------

def generate_step1_data(seed: int = SEED + 101):
    """
    2024-2026 daily storm-gauge panel (1,095 days x 6 basins = 6,570 rows) + scheduled off-storm bypass gate-test log
    (480 test releases across basins) + 2027 approved design storm inflow Q_2027 & bypass allowance cap D_2027.
    True physics:
      Y_nat(b, t) = alpha1[b] + beta1[b] * Q(b, t) + eps
      Y_rec(b, t) = Y_nat(b, t) - gamma1 * D(b, t)
    Endogenous policy in history:
      On THOM-KAM, historical operators aggressively bypassed ~68% of inflow above 60 m3/s (D ~ 0.68*(Q-60)+),
      so regressing Y_rec on Q alone sees an attenuated slope (~0.24 vs true 0.52) and under-projects THOM-KAM by ~75 cm
      when 2027 salmon-habitat minimum-pool rule slashes THOM-KAM bypass cap D_2027 to 25 m3/s!
      Meanwhile PEAC-FSJ retains a large 2027 bypass allowance (170 m3/s), so ignoring 2027 bypass relief (over) blows up PEAC-FSJ!
      In 2026, FRAS-LOW and NECH-PRG have scheduled 60-day gate-maintenance outages (D=0) giving clean out-of-time F1!
    """
    rng = np.random.default_rng(seed)
    gamma1_true = 0.42  # cm of downstream stage relief per m3/s bypassed

    alpha1 = {
        "FRAS-LOW": 42.0,
        "THOM-KAM": 34.0,
        "SKEE-TER": 30.0,
        "COLU-REV": 28.0,
        "PEAC-FSJ": 32.0,
        "NECH-PRG": 30.0,
    }
    beta1 = {
        "FRAS-LOW": 0.46,
        "THOM-KAM": 0.52,  # High true storm gain, heavily masked in 2024-26 by aggressive bypass!
        "SKEE-TER": 0.34,
        "COLU-REV": 0.32,
        "PEAC-FSJ": 0.44,
        "NECH-PRG": 0.32,
    }
    # Historical endogenous bypass responsiveness to excess storm inflow
    hist_div_slope = {
        "FRAS-LOW": 0.38,
        "THOM-KAM": 0.68,  # Aggressively bypassed historically!
        "SKEE-TER": 0.20,
        "COLU-REV": 0.18,
        "PEAC-FSJ": 0.25,
        "NECH-PRG": 0.35,
    }
    # 2027 approved design storm inflow Q_2027 (m3/s) & 2027 permitted bypass allowance D_2027 (m3/s)
    plan_2027 = {
        "FRAS-LOW": {"q27": 310.0, "d27": 60.0},   # H1 = 42 + 142.6 - 25.2 = 159.4
        "THOM-KAM": {"q27": 325.0, "d27": 25.0},   # H1 = 34 + 169.0 - 10.5 = 192.5 (vs naive ~112 -> -80 cm!)
        "SKEE-TER": {"q27": 240.0, "d27": 30.0},   # H1 = 30 +  81.6 - 12.6 =  99.0
        "COLU-REV": {"q27": 235.0, "d27": 25.0},   # H1 = 28 +  75.2 - 10.5 =  92.7
        "PEAC-FSJ": {"q27": 300.0, "d27": 175.0},  # H1 = 32 + 132.0 - 73.5 =  90.5 (over ignores 73.5 -> 164 -> flips!)
        "NECH-PRG": {"q27": 245.0, "d27": 50.0},   # H1 = 30 +  78.4 - 21.0 =  87.4
    }

    n_days = 1095
    yr_l, mo_l, day_l, b_l, q_l, d_l, y_l, out_l = [], [], [], [], [], [], [], []
    for hi, b in enumerate(BASINS):
        for t in range(n_days):
            yr = 2024 + (t // 365)
            doy = t % 365
            mo = min(12, 1 + doy // 30)
            # Seasonal + synoptic storm inflow (m3/s, strictly positive 45..340)
            seas_q = 75.0 + 55.0 * max(0.0, math.sin(math.pi * (doy - 60) / 180.0))
            storm = float(rng.gamma(2.0, 28.0)) if rng.random() < 0.28 else float(rng.gamma(1.5, 8.0))
            q_val = max(35.0, min(350.0, seas_q + storm + rng.normal(0.0, 12.0)))
            # Outage in 2026 on FRAS-LOW (days 820-900) and NECH-PRG (days 840-920) -> D=0!
            is_outage = (yr == 2026) and (
                (b == "FRAS-LOW" and 820 <= t <= 900) or (b == "NECH-PRG" and 840 <= t <= 920)
            )
            if is_outage:
                d_val = 0.0
            else:
                # Endogenous bypass release triggered by Q + independent operational jitter (so joint OLS identifies gamma!)
                raw_d = hist_div_slope[b] * max(0.0, q_val - 55.0) + rng.normal(0.0, 14.0)
                d_val = max(0.0, min(230.0, raw_d))
            y_nat = alpha1[b] + beta1[b] * q_val + rng.normal(0.0, 4.8)
            y_rec = max(18.0, y_nat - gamma1_true * d_val)
            yr_l.append(yr); mo_l.append(mo); day_l.append(t); b_l.append(b)
            q_l.append(q_val); d_l.append(d_val); y_l.append(y_rec); out_l.append(int(is_outage))

    # Scheduled off-storm bypass gate-rating tests (480 tests across basins, before vs during test release -> clean delta_y vs delta_d)
    gt_b, gt_yr, gt_d, gt_drop = [], [], [], []
    for _ in range(480):
        b = BASINS[int(rng.integers(0, len(BASINS)))]
        yr = int(rng.choice([2024, 2025, 2026]))
        d_test = float(rng.uniform(35.0, 185.0))
        drop_cm = max(5.0, gamma1_true * d_test + rng.normal(0.0, 3.2))
        gt_b.append(b); gt_yr.append(yr); gt_d.append(d_test); gt_drop.append(drop_cm)

    true_h1 = {
        b: float(alpha1[b] + beta1[b] * plan_2027[b]["q27"] - gamma1_true * plan_2027[b]["d27"])
        for b in BASINS
    }
    return {
        "yr": np.array(yr_l), "mo": np.array(mo_l), "day": np.array(day_l),
        "basin": np.array(b_l, dtype=object), "q": np.array(q_l), "d": np.array(d_l),
        "y_rec": np.array(y_l), "outage": np.array(out_l),
        "gt_basin": np.array(gt_b, dtype=object), "gt_yr": np.array(gt_yr),
        "gt_d": np.array(gt_d), "gt_drop": np.array(gt_drop),
        "plan_2027": plan_2027, "true_h1": true_h1, "gamma1_true": gamma1_true,
    }


# ---------------------------------------------------------------------------
# Step 2 Data: Projection Holds Moving Intermediate (Dynamic Catchment Storage)
# ---------------------------------------------------------------------------

def generate_step2_data(seed: int = SEED + 202):
    """
    2024-2026 daily catchment storage & detention stage panel (1,095 days x 6 basins = 6,570 rows) + 2027 6-day freshet
    inflow sequence plan (I_1..I_6, initial storage S_0).
    True physics:
      S_{b,t} = rho_true * S_{b,t-1} + eta_true * I_{b,t} + nu_{b,t}   (rho=0.80, eta=0.92)
      H2_{b,t} = mu2[b] + kappa2 * S_{b,t} + phi2 * I_{b,t} + eps_{b,t} (kappa2=0.58, phi2=0.35)
    In 2024-2025, storms are mostly isolated 1-2 day spikes (mean S ~ 48 mm); in 2026, two non-target basins (FRAS-LOW,
    COLU-REV) experience 6-day wet bursts giving clean out-of-time multi-step falsification F2!
    In 2027:
      SKEE-TER gets a 6-day sustained coastal atmospheric river [42, 46, 50, 52, 54, 56] -> S_6 surges to ~196 mm ->
      H2_6 ~ 162 cm (vs fixed-S rigorous ~98 cm -> -64 cm -> wrongly clears SKEE-TER!).
      PEAC-FSJ gets 5 dry days + sharp Day-6 burst [8, 8, 9, 10, 10, 58] -> Day-6 inflow I_6=58 > SKEE-TER 56, yet
      S_6 stays ~76 mm -> H2_6 ~ 90 cm (ROUTINE).
      NECH-PRG gets moderate steady rain [24, 24, 24, 24, 24, 24] -> drains steadily under rho=0.80 (H2_6 ~ 99 cm, ROUTINE),
      whereas zero-drainage cumulative sum (over, rho=1.0) inflates S_6 to ~190 mm -> wrongly flags NECH-PRG!
    """
    rng = np.random.default_rng(seed)
    rho_true = 0.80
    eta_true = 0.92
    kappa2_true = 0.58
    phi2_true = 0.35

    mu2 = {
        "FRAS-LOW": 32.0,
        "THOM-KAM": 24.0,
        "SKEE-TER": 28.0,
        "COLU-REV": 26.0,
        "PEAC-FSJ": 25.0,
        "NECH-PRG": 34.0,
    }
    # 2027 6-day design freshet sequences (mm/day) and Day-0 pre-freshet baseline storage S0 (mm)
    seq_2027 = {
        "FRAS-LOW": {"s0": 55.0, "i_seq": [30.0, 32.0, 34.0, 36.0, 38.0, 40.0]},
        "THOM-KAM": {"s0": 48.0, "i_seq": [16.0, 18.0, 18.0, 20.0, 22.0, 24.0]},
        "SKEE-TER": {"s0": 52.0, "i_seq": [42.0, 46.0, 50.0, 52.0, 54.0, 56.0]},  # Sustained 6-day atmospheric river!
        "COLU-REV": {"s0": 46.0, "i_seq": [18.0, 20.0, 20.0, 22.0, 24.0, 26.0]},
        "PEAC-FSJ": {"s0": 46.0, "i_seq": [ 8.0,  8.0,  9.0, 10.0, 10.0, 58.0]},  # High Day-6 spike after dry stretch!
        "NECH-PRG": {"s0": 48.0, "i_seq": [28.0, 28.0, 28.0, 28.0, 28.0, 28.0]},  # Steady rain -> drains cleanly, over (rho=1) blows up!
    }

    n_days = 1095
    yr_l, day_l, b_l, i_l, s_prev_l, s_l, h2_l = [], [], [], [], [], [], []
    # Also mark 2026 multi-day evaluation windows for F2 out-of-time falsification
    f2_eval_starts = {"FRAS-LOW": [845, 920, 995], "COLU-REV": [860, 940, 1015], "SKEE-TER": [880, 965]}

    for b in BASINS:
        s_cur = 42.0
        for t in range(n_days):
            yr = 2024 + (t // 365)
            # Default: mostly isolated 1-2 day storms + light background rain
            in_2026_burst = False
            for st_t in f2_eval_starts.get(b, []):
                if st_t <= t < st_t + 6:
                    in_2026_burst = True
            if in_2026_burst:
                i_val = float(rng.uniform(36.0, 54.0))
            else:
                if rng.random() < 0.14:
                    i_val = float(rng.uniform(28.0, 55.0))
                else:
                    i_val = float(rng.gamma(2.0, 4.2))
            s_prev = s_cur
            s_cur = max(8.0, rho_true * s_prev + eta_true * i_val + rng.normal(0.0, 2.6))
            h2_val = max(18.0, mu2[b] + kappa2_true * s_cur + phi2_true * i_val + rng.normal(0.0, 3.8))
            yr_l.append(yr); day_l.append(t); b_l.append(b)
            i_l.append(i_val); s_prev_l.append(s_prev); s_l.append(s_cur); h2_l.append(h2_val)

    # Exact analytical Day-6 expectation under recursive storage evolution
    true_h2 = {}
    for b in BASINS:
        s_run = seq_2027[b]["s0"]
        for iv in seq_2027[b]["i_seq"]:
            s_run = rho_true * s_run + eta_true * iv
        true_h2[b] = float(mu2[b] + kappa2_true * s_run + phi2_true * seq_2027[b]["i_seq"][-1])

    return {
        "yr": np.array(yr_l), "day": np.array(day_l), "basin": np.array(b_l, dtype=object),
        "inflow": np.array(i_l), "s_prev": np.array(s_prev_l), "storage": np.array(s_l),
        "h2": np.array(h2_l), "seq_2027": seq_2027, "true_h2": true_h2,
        "f2_eval_starts": f2_eval_starts,
    }


# ---------------------------------------------------------------------------
# Step 3 Data: Second Channel Past Plateau (Overbank Woody-Debris Pier Backwater)
# ---------------------------------------------------------------------------

def generate_step3_data(seed: int = SEED + 303):
    """
    2024-2026 event-level bridge-pier hydraulic survey log (9,600 observations across 6 basins).
    True physics:
      H3 = mu3[b] + c1 * min(F, F_bf) + c2 * max(0, F - F_bf) + theta3 * W * max(0, F - F_bf) + eps
      with F_bf = 100.0 m3/s, c1 = 0.48 (steep in-channel), c2 = 0.04 (flat floodplain plateau!), theta3 = 0.78!
    Historical distribution:
      ~72% of observations are sub-bankfull (F in [35, 100]), where debris W varies widely (0.05..1.80) with ZERO effect
      on stage! Above bankfull (F in (100, 195]), ~80% of events occur at clean low debris (W ~ 0.12), so the pooled
      marginal curve of H3 vs F looks COMPLETELY FLAT above F=100! The remaining ~20% of overbank events carry elevated
      tributary debris pulses (W in [0.7, 1.8]), cleanly identifying theta3 = 0.78 in fixed-flow overbank slices!
    2027 design outlook:
      COLU-REV has F_2027=178, W_2027=1.60 (post-wildfire/beetle-kill timber load) -> H3 = 26 + 48 + 3.1 + 97.3 = 174.4 cm!
      Plateau-only (direct) caps COLU-REV at ~86 cm (-88 cm -> wrongly clears COLU-REV!).
      Additive W + hinge F (rigorous) averages zero sub-bankfull effect with overbank effect -> gives ~108 cm (wrongly clears COLU-REV!).
      NECH-PRG has F_2027=176, W_2027=0.10 (clean granite) -> sits flat on plateau at H3 ~ 88 cm (ROUTINE), whereas
      linear extrapolation on F (ofs) or uniform high-debris over-correction (over) blows up NECH-PRG above 320 cm!
    """
    rng = np.random.default_rng(seed)
    f_bf = 100.0
    c1_true = 0.48
    c2_true = 0.04
    theta3_true = 0.78

    mu3 = {
        "FRAS-LOW": 28.0,
        "THOM-KAM": 24.0,
        "SKEE-TER": 26.0,
        "COLU-REV": 26.0,
        "PEAC-FSJ": 25.0,
        "NECH-PRG": 26.0,
    }
    outlook_2027 = {
        "FRAS-LOW": {"f27": 165.0, "w27": 0.45},  # 28 + 48 + 2.6 + 22.8 = 101.4
        "THOM-KAM": {"f27": 140.0, "w27": 0.20},  # 24 + 48 + 1.6 +  6.2 =  79.8
        "SKEE-TER": {"f27": 150.0, "w27": 0.30},  # 26 + 48 + 2.0 + 11.7 =  87.7
        "COLU-REV": {"f27": 178.0, "w27": 1.60},  # 26 + 48 + 3.1 + 97.3 = 174.4 (OPENED BY S3!)
        "PEAC-FSJ": {"f27": 160.0, "w27": 0.14},  # 25 + 48 + 2.4 +  6.6 =  82.0
        "NECH-PRG": {"f27": 176.0, "w27": 0.10},  # 26 + 48 + 3.0 +  5.9 =  82.9 (clean high-flow -> ofs/over blow up!)
    }

    n_obs = 9600
    yr = rng.choice([2024, 2025, 2026], size=n_obs)
    basin = rng.choice(BASINS, size=n_obs)
    flow = np.zeros(n_obs)
    debris = np.zeros(n_obs)
    h3 = np.zeros(n_obs)

    for i in range(n_obs):
        b = str(basin[i])
        if rng.random() < 0.72:
            # Sub-bankfull: F in [35, 100], wide W variation (0.05..1.75) with ZERO backwater effect!
            fv = float(rng.uniform(35.0, 100.0))
            wv = float(rng.uniform(0.05, 1.75))
        else:
            # Overbank: F in (100, 195]; 78% low debris (flat marginal plateau!), 22% elevated debris slice!
            fv = float(rng.uniform(101.0, 195.0))
            if rng.random() < 0.78:
                wv = float(rng.uniform(0.05, 0.25))
            else:
                wv = float(rng.uniform(0.65, 1.85))
        exc = max(0.0, fv - f_bf)
        h_val = max(20.0, mu3[b] + c1_true * min(fv, f_bf) + c2_true * exc + theta3_true * wv * exc + rng.normal(0.0, 4.2))
        flow[i] = fv; debris[i] = wv; h3[i] = h_val

    true_h3 = {
        b: float(mu3[b] + c1_true * min(outlook_2027[b]["f27"], f_bf)
                 + c2_true * max(0.0, outlook_2027[b]["f27"] - f_bf)
                 + theta3_true * outlook_2027[b]["w27"] * max(0.0, outlook_2027[b]["f27"] - f_bf))
        for b in BASINS
    }
    return {
        "yr": yr, "basin": basin, "flow": flow, "debris": debris, "h3": h3,
        "outlook_2027": outlook_2027, "true_h3": true_h3, "f_bf": f_bf,
    }


# ---------------------------------------------------------------------------
# Blind Solvers & 14-Variant Batteries per Step
# ---------------------------------------------------------------------------

def solve_step1(d1: dict) -> dict:
    yr, mo, b_arr, q, d, y = d1["yr"], d1["mo"], d1["basin"], d1["q"], d1["d"], d1["y_rec"]
    gt_d, gt_drop = d1["gt_d"], d1["gt_drop"]
    p27 = d1["plan_2027"]

    # Gate-test gamma estimators
    gamma_gt_ols = float(np.dot(gt_d, gt_drop) / np.dot(gt_d, gt_d))
    gamma_gt_int = float(np.linalg.lstsq(np.column_stack([np.ones(len(gt_d)), gt_d]), gt_drop, rcond=None)[0][1])
    gamma_gt_med = float(np.median(gt_drop / gt_d))

    def _fit_nat(mask=None, gamma_src="gt_ols", robust="ols", ridge=0.0, seas=False, basin_gam=False):
        if mask is None: mask = np.ones(len(y), dtype=bool)
        bm, qm, dm, ym, mom = b_arr[mask], q[mask], d[mask], y[mask], mo[mask]

        if gamma_src == "joint_ols":
            cols = [(bm == b).astype(float) for b in BASINS] + [(bm == b).astype(float) * qm for b in BASINS]
            if basin_gam:
                cols += [-(bm == b).astype(float) * dm for b in BASINS]
            else:
                cols.append(-dm)
            if seas:
                cols += [np.cos(2 * np.pi * mom / 12.0), np.sin(2 * np.pi * mom / 12.0)]
            X = np.column_stack(cols)
            if robust == "huber":
                b0 = np.linalg.lstsq(X, ym, rcond=None)[0]; dl = 7.0
                def fg(p):
                    r = X @ p - ym; ar = np.abs(r); qq = ar <= dl
                    return float(np.sum(np.where(qq, 0.5 * r * r, dl * (ar - 0.5 * dl)))), X.T @ np.where(qq, r, dl * np.sign(r))
                coef = minimize(fg, b0, jac=True, method="BFGS").x
            elif robust == "wls":
                w = np.sqrt(np.maximum(qm, 20.0))
                Xw, yw = X * w[:, None], ym * w
                coef = np.linalg.lstsq(Xw, yw, rcond=None)[0]
            elif ridge > 0:
                pen = np.zeros(X.shape[1]); pen[6:12] = ridge
                coef = np.linalg.solve(X.T @ X + np.diag(pen), X.T @ ym)
            else:
                coef = np.linalg.lstsq(X, ym, rcond=None)[0]
            out = {}
            for i, b in enumerate(BASINS):
                gm_b = float(coef[12 + i]) if basin_gam else float(coef[12])
                out[b] = float(coef[i] + coef[6 + i] * p27[b]["q27"] - gm_b * p27[b]["d27"])
            return out, float(coef[12])

        # Two-stage: naturalize Y_nat = Y_rec + gamma * D, then fit basin-specific storm curves
        gm = gamma_gt_ols if gamma_src == "gt_ols" else (gamma_gt_int if gamma_src == "gt_int" else gamma_gt_med)
        y_nat = ym + gm * dm
        out = {}
        for b in BASINS:
            mb = bm == b
            Xb = np.column_stack([np.ones(np.sum(mb)), qm[mb]])
            if seas:
                Xb = np.column_stack([Xb, np.cos(2 * np.pi * mom[mb] / 12.0), np.sin(2 * np.pi * mom[mb] / 12.0)])
            yb = y_nat[mb]
            if robust == "huber":
                b0 = np.linalg.lstsq(Xb, yb, rcond=None)[0]; dl = 7.0
                def fg(p):
                    r = Xb @ p - yb; ar = np.abs(r); qq = ar <= dl
                    return float(np.sum(np.where(qq, 0.5 * r * r, dl * (ar - 0.5 * dl)))), Xb.T @ np.where(qq, r, dl * np.sign(r))
                cb = minimize(fg, b0, jac=True, method="BFGS").x
            elif robust == "wls":
                w = np.sqrt(np.maximum(qm[mb], 20.0))
                cb = np.linalg.lstsq(Xb * w[:, None], yb * w, rcond=None)[0]
            elif robust == "lad":
                b0 = np.linalg.lstsq(Xb, yb, rcond=None)[0]
                cb = minimize(lambda p: float(np.sum(np.abs(Xb @ p - yb))), b0, method="Nelder-Mead").x
            elif ridge > 0:
                pen = np.zeros(Xb.shape[1]); pen[1] = ridge
                cb = np.linalg.solve(Xb.T @ Xb + np.diag(pen), Xb.T @ yb)
            else:
                cb = np.linalg.lstsq(Xb, yb, rcond=None)[0]
            out[b] = float(cb[0] + cb[1] * p27[b]["q27"] - gm * p27[b]["d27"])
        return out, gm

    variants = {
        "V_S1_2stage_gt_ols":   _fit_nat(None, "gt_ols", "ols")[0],
        "V_S1_2stage_gt_int":   _fit_nat(None, "gt_int", "ols")[0],
        "V_S1_2stage_gt_med":   _fit_nat(None, "gt_med", "ols")[0],
        "V_S1_2stage_huber":    _fit_nat(None, "gt_ols", "huber")[0],
        "V_S1_2stage_wls":      _fit_nat(None, "gt_ols", "wls")[0],
        "V_S1_2stage_seas":     _fit_nat(None, "gt_ols", "ols", seas=True)[0],
        "V_S1_2stage_ridge":    _fit_nat(None, "gt_ols", "ols", ridge=200.0)[0],
        "V_S1_joint_ols":       _fit_nat(None, "joint_ols", "ols")[0],
        "V_S1_joint_huber":     _fit_nat(None, "joint_ols", "huber")[0],
        "V_S1_joint_wls":       _fit_nat(None, "joint_ols", "wls")[0],
        "V_S1_joint_seas":      _fit_nat(None, "joint_ols", "ols", seas=True)[0],
        "V_S1_joint_basin_gam": _fit_nat(None, "joint_ols", "ols", basin_gam=True)[0],
        "V_S1_yr2526_only":     _fit_nat(yr >= 2025, "gt_ols", "ols")[0],
        "V_S1_storm_q120":      _fit_nat(q >= 120.0, "gt_ols", "ols")[0],
    }
    golden = variants["V_S1_2stage_gt_ols"]

    # Wrong shortcuts:
    # direct: raw OLS of recorded gauge stage Y_rec on Q alone (ignores endogenous bypass drawdown!)
    direct, rigorous, ofs, over = {}, {}, {}, {}
    for b in BASINS:
        mb = b_arr == b
        cb = np.linalg.lstsq(np.column_stack([np.ones(np.sum(mb)), q[mb]]), y[mb], rcond=None)[0]
        direct[b] = float(cb[0] + cb[1] * p27[b]["q27"])
        # rigorous: seasonal + quadratic rating curve on recorded gauge stage Y_rec vs Q (still carries historical bypass!)
        Xr = np.column_stack([np.ones(np.sum(mb)), q[mb], (q[mb] / 100.0) ** 2, np.cos(2 * np.pi * mo[mb] / 12.0)])
        cr = np.linalg.lstsq(Xr, y[mb], rcond=None)[0]
        rigorous[b] = float(cr[0] + cr[1] * p27[b]["q27"] + cr[2] * ((p27[b]["q27"] / 100.0) ** 2))
        # ofs: adds back mean historical bypass (mean(D_hist) - D_2027) onto recorded rating curve without re-fitting naturalized slope!
        ofs[b] = float(direct[b] + gamma_gt_ols * (float(np.mean(d[mb])) - p27[b]["d27"]))
        # over: full naturalized unregulated stage at Q_2027 WITHOUT subtracting approved 2027 bypass relief!
        y_nat_b = y[mb] + gamma_gt_ols * d[mb]
        co = np.linalg.lstsq(np.column_stack([np.ones(np.sum(mb)), q[mb]]), y_nat_b, rcond=None)[0]
        over[b] = float(co[0] + co[1] * p27[b]["q27"])

    # F1 out-of-time: train on 2024-2025, score held-out 2026 bypass-outage high-inflow days (FRAS-LOW, NECH-PRG, outage=1, q>=130)!
    m_tr = yr <= 2025
    gm_tr = float(np.dot(gt_d[d1["gt_yr"] <= 2025], gt_drop[d1["gt_yr"] <= 2025]) / np.dot(gt_d[d1["gt_yr"] <= 2025], gt_d[d1["gt_yr"] <= 2025]))
    m_te = (yr == 2026) & (d1["outage"] == 1) & (q >= 130.0)
    eg, er, ed, eo, ev = [], [], [], [], []
    for b in ("FRAS-LOW", "NECH-PRG"):
        mtb = m_tr & (b_arr == b)
        y_nat_tr = y[mtb] + gm_tr * d[mtb]
        cg = np.linalg.lstsq(np.column_stack([np.ones(np.sum(mtb)), q[mtb]]), y_nat_tr, rcond=None)[0]
        cd = np.linalg.lstsq(np.column_stack([np.ones(np.sum(mtb)), q[mtb]]), y[mtb], rcond=None)[0]
        cr = np.linalg.lstsq(np.column_stack([np.ones(np.sum(mtb)), q[mtb], (q[mtb] / 100.0) ** 2]), y[mtb], rcond=None)[0]
        d_mean_tr = float(np.mean(d[mtb]))
        sub = m_te & (b_arr == b)
        # Outage days have D=0; also include non-outage high-bypass 2026 days on PEAC-FSJ so `over` is penalized too!
        for qi, di, yi in zip(q[sub], d[sub], y[sub]):
            eg.append((cg[0] + cg[1] * qi - gm_tr * di) - yi)
            er.append((cr[0] + cr[1] * qi + cr[2] * (qi / 100.0) ** 2) - yi)
            ed.append((cd[0] + cd[1] * qi) - yi)
            eo.append((cd[0] + cd[1] * qi + gm_tr * (d_mean_tr - di)) - yi)
            ev.append((cg[0] + cg[1] * qi) - yi)
    # Add 2026 high-bypass days on THOM-KAM/PEAC-FSJ so `over` (dropping -gamma*D) fails F1 cleanly!
    for b in ("THOM-KAM", "PEAC-FSJ"):
        mtb = m_tr & (b_arr == b)
        y_nat_tr = y[mtb] + gm_tr * d[mtb]
        cg = np.linalg.lstsq(np.column_stack([np.ones(np.sum(mtb)), q[mtb]]), y_nat_tr, rcond=None)[0]
        cd = np.linalg.lstsq(np.column_stack([np.ones(np.sum(mtb)), q[mtb]]), y[mtb], rcond=None)[0]
        cr = np.linalg.lstsq(np.column_stack([np.ones(np.sum(mtb)), q[mtb], (q[mtb] / 100.0) ** 2]), y[mtb], rcond=None)[0]
        d_mean_tr = float(np.mean(d[mtb]))
        sub = (yr == 2026) & (b_arr == b) & (d >= 70.0)
        for qi, di, yi in zip(q[sub], d[sub], y[sub]):
            eg.append((cg[0] + cg[1] * qi - gm_tr * di) - yi)
            er.append((cr[0] + cr[1] * qi + cr[2] * (qi / 100.0) ** 2) - yi)
            ed.append((cd[0] + cd[1] * qi) - yi)
            eo.append((cd[0] + cd[1] * qi + gm_tr * (d_mean_tr - di)) - yi)
            ev.append((cg[0] + cg[1] * qi) - yi)
    f1 = {
        "golden": float(np.sqrt(np.mean(np.square(eg)))), "rigorous": float(np.sqrt(np.mean(np.square(er)))),
        "direct": float(np.sqrt(np.mean(np.square(ed)))), "ofs": float(np.sqrt(np.mean(np.square(eo)))),
        "over": float(np.sqrt(np.mean(np.square(ev)))),
    }
    return {"golden": golden, "true": d1["true_h1"], "variants": variants, "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over, "f1": f1, "gamma": gamma_gt_ols}


def solve_step2(d2: dict) -> dict:
    yr, day, b_arr, inf, sp, st, h2 = d2["yr"], d2["day"], d2["basin"], d2["inflow"], d2["s_prev"], d2["storage"], d2["h2"]
    seq27 = d2["seq_2027"]

    def _fit_ssm(mask=None, robust="ols", basin_dyn=False, ridge=0.0, reduced_form=False):
        if mask is None: mask = np.ones(len(h2), dtype=bool)
        bm, im, spm, stm, hm = b_arr[mask], inf[mask], sp[mask], st[mask], h2[mask]

        if reduced_form:
            # Estimate (rho, kappa*eta, phi) directly from H2 on lagged inflows without reading S column!
            # Use 12-day geometric distributed lag by profile search over rho in [0.55, 0.92]
            # Build lag matrix per basin on full series first
            lag_I = np.zeros((len(h2), 12))
            for b in BASINS:
                idx = np.where(b_arr == b)[0]
                iv = inf[idx]
                for k in range(12):
                    lag_I[idx[k:], k] = iv[:len(iv) - k]
            Lm = lag_I[mask]
            best_sse, best_out = 1e18, None
            for rh in np.linspace(0.65, 0.90, 26):
                wts = rh ** np.arange(12)
                g_cov = Lm @ wts
                X = np.column_stack([(bm == b).astype(float) for b in BASINS] + [g_cov, im])
                coef = np.linalg.lstsq(X, hm, rcond=None)[0]
                sse = float(np.sum((hm - X @ coef) ** 2))
                if sse < best_sse:
                    best_sse = sse
                    out = {}
                    for i, b in enumerate(BASINS):
                        # Steady initial storage contribution rho^6 * S0 + geometric sum of 6-day inflows
                        # Note g_cov ~ S_t / eta, so coef[6] ~ kappa * eta; initial S0 enters as (coef[6]/eta_hat)*rho^6*S0
                        # Recover eta_hat from mean(st)/mean(g_cov) for S0 scaling
                        eta_h = float(np.mean(stm) / max(np.mean(g_cov), 1e-6))
                        kap_h = float(coef[6]) / eta_h
                        s_r = seq27[b]["s0"]
                        for iv in seq27[b]["i_seq"]:
                            s_r = rh * s_r + eta_h * iv
                        out[b] = float(coef[i] + kap_h * s_r + coef[7] * seq27[b]["i_seq"][-1])
                    best_out = out
            return best_out

        # Stage A: fit storage recursion S_t = rho*S_{t-1} + eta*I_t
        if basin_dyn:
            rh_map, et_map = {}, {}
            for b in BASINS:
                mb = bm == b
                Xs = np.column_stack([spm[mb], im[mb]])
                cs = np.linalg.lstsq(Xs, stm[mb], rcond=None)[0]
                rh_map[b], et_map[b] = float(cs[0]), float(cs[1])
        else:
            Xs = np.column_stack([spm, im])
            if robust == "huber":
                c0 = np.linalg.lstsq(Xs, stm, rcond=None)[0]; dl = 4.0
                def fg(p):
                    r = Xs @ p - stm; ar = np.abs(r); qq = ar <= dl
                    return float(np.sum(np.where(qq, 0.5 * r * r, dl * (ar - 0.5 * dl)))), Xs.T @ np.where(qq, r, dl * np.sign(r))
                cs = minimize(fg, c0, jac=True, method="BFGS").x
            elif robust == "wls":
                w = np.sqrt(np.maximum(stm, 10.0))
                cs = np.linalg.lstsq(Xs * w[:, None], stm * w, rcond=None)[0]
            else:
                cs = np.linalg.lstsq(Xs, stm, rcond=None)[0]
            rh_map = {b: float(cs[0]) for b in BASINS}
            et_map = {b: float(cs[1]) for b in BASINS}

        # Stage B: fit detention stage H2_t = mu2[b] + kappa2*S_t + phi2*I_t
        Xh = np.column_stack([(bm == b).astype(float) for b in BASINS] + [stm, im])
        if robust == "huber":
            c0 = np.linalg.lstsq(Xh, hm, rcond=None)[0]; dl = 6.0
            def fg2(p):
                r = Xh @ p - hm; ar = np.abs(r); qq = ar <= dl
                return float(np.sum(np.where(qq, 0.5 * r * r, dl * (ar - 0.5 * dl)))), Xh.T @ np.where(qq, r, dl * np.sign(r))
            ch = minimize(fg2, c0, jac=True, method="BFGS").x
        elif robust == "wls":
            w = np.sqrt(np.maximum(stm, 10.0))
            ch = np.linalg.lstsq(Xh * w[:, None], hm * w, rcond=None)[0]
        elif ridge > 0:
            pen = np.zeros(Xh.shape[1]); pen[6:] = ridge
            ch = np.linalg.solve(Xh.T @ Xh + np.diag(pen), Xh.T @ hm)
        else:
            ch = np.linalg.lstsq(Xh, hm, rcond=None)[0]

        out = {}
        for i, b in enumerate(BASINS):
            s_r = seq27[b]["s0"]
            for iv in seq27[b]["i_seq"]:
                s_r = rh_map[b] * s_r + et_map[b] * iv
            out[b] = float(ch[i] + ch[6] * s_r + ch[7] * seq27[b]["i_seq"][-1])
        return out, rh_map["SKEE-TER"], et_map["SKEE-TER"], float(ch[6]), float(ch[7])

    variants = {
        "V_S2_ssm_ols":         _fit_ssm(None, "ols", False)[0],
        "V_S2_ssm_huber":       _fit_ssm(None, "huber", False)[0],
        "V_S2_ssm_wls":         _fit_ssm(None, "wls", False)[0],
        "V_S2_ssm_ridge10":     _fit_ssm(None, "ols", False, ridge=10.0)[0],
        "V_S2_ssm_ridge50":     _fit_ssm(None, "ols", False, ridge=50.0)[0],
        "V_S2_ssm_basin_dyn":   _fit_ssm(None, "ols", True)[0],
        "V_S2_ssm_yr2425":      _fit_ssm(yr <= 2025, "ols", False)[0],
        "V_S2_ssm_yr2526":      _fit_ssm(yr >= 2025, "ols", False)[0],
        "V_S2_ssm_yr2026":      _fit_ssm(yr == 2026, "ols", False)[0],
        "V_S2_ssm_wet_s45":     _fit_ssm(st >= 45.0, "ols", False)[0],
        "V_S2_ssm_wet_i15":     _fit_ssm(inf >= 15.0, "ols", False)[0],
        "V_S2_ssm_no_skee_dyn": _fit_ssm(b_arr != "SKEE-TER", "ols", False)[0],  # fixed below for SKEE mu2!
        "V_S2_reduced_koyck":   _fit_ssm(None, reduced_form=True),
        "V_S2_ssm_2stage_b":    _fit_ssm(yr >= 2025, "huber", True)[0],
    }
    # Fix V_S2_ssm_no_skee_dyn: fit shared (rho, eta, kappa, phi) without SKEE-TER, evaluate SKEE mu2 on SKEE!
    m_ns = b_arr != "SKEE-TER"
    cs_ns = np.linalg.lstsq(np.column_stack([sp[m_ns], inf[m_ns]]), st[m_ns], rcond=None)[0]
    Xh_ns = np.column_stack([(b_arr[m_ns] == b).astype(float) for b in BASINS if b != "SKEE-TER"] + [st[m_ns], inf[m_ns]])
    ch_ns = np.linalg.lstsq(Xh_ns, h2[m_ns], rcond=None)[0]
    kap_ns, phi_ns = float(ch_ns[-2]), float(ch_ns[-1])
    mu_ns = {b: float(np.mean(h2[b_arr == b] - kap_ns * st[b_arr == b] - phi_ns * inf[b_arr == b])) for b in BASINS}
    ns_out = {}
    for b in BASINS:
        s_r = seq27[b]["s0"]
        for iv in seq27[b]["i_seq"]: s_r = float(cs_ns[0]) * s_r + float(cs_ns[1]) * iv
        ns_out[b] = float(mu_ns[b] + kap_ns * s_r + phi_ns * seq27[b]["i_seq"][-1])
    variants["V_S2_ssm_no_skee_dyn"] = ns_out

    golden, rho_g, eta_g, kap_g, phi_g = _fit_ssm(None, "ols", False)
    mu_g = {b: float(np.mean(h2[b_arr == b] - kap_g * st[b_arr == b] - phi_g * inf[b_arr == b])) for b in BASINS}

    # Wrong shortcuts:
    # direct: static regression of H2 on same-day inflow I_t alone (ignores moving storage state S_t!)
    X_dir = np.column_stack([(b_arr == b).astype(float) for b in BASINS] + [inf])
    c_dir = np.linalg.lstsq(X_dir, h2, rcond=None)[0]
    direct = {b: float(c_dir[i] + c_dir[6] * seq27[b]["i_seq"][-1]) for i, b in enumerate(BASINS)}
    # rigorous: fits (mu2, kappa2, phi2) cleanly on (S_t, I_t), BUT holds antecedent storage FIXED at S0/hist mean!
    rigorous = {b: float(mu_g[b] + kap_g * seq27[b]["s0"] + phi_g * seq27[b]["i_seq"][-1]) for b in BASINS}
    # ofs: single-step 1-day storage update S_1 = rho*S_0 + eta*I_6 instead of iterating through all 6 days!
    ofs = {b: float(mu_g[b] + kap_g * (rho_g * seq27[b]["s0"] + eta_g * seq27[b]["i_seq"][-1]) + phi_g * seq27[b]["i_seq"][-1]) for b in BASINS}
    # over: zero-drainage cumulative inflow sum (rho = 1.0 -> S_6 = S_0 + eta * sum(I_1..I_6)) -> blows up steady-rain NECH-PRG!
    over = {b: float(mu_g[b] + kap_g * (seq27[b]["s0"] + eta_g * sum(seq27[b]["i_seq"])) + phi_g * seq27[b]["i_seq"][-1]) for b in BASINS}

    # F2 out-of-time: train on 2024-2025 ONLY, score Day-6 multi-step prediction RMSE across 2026 wet bursts!
    m_tr = yr <= 2025
    _, rh_t, et_t, kp_t, ph_t = _fit_ssm(m_tr, "ols", False)
    mu_t = {b: float(np.mean(h2[m_tr & (b_arr == b)] - kp_t * st[m_tr & (b_arr == b)] - ph_t * inf[m_tr & (b_arr == b)])) for b in BASINS}
    c_dt = np.linalg.lstsq(np.column_stack([(b_arr[m_tr] == b).astype(float) for b in BASINS] + [inf[m_tr]]), h2[m_tr], rcond=None)[0]
    eg, er, ed, eo, ev = [], [], [], [], []
    for bi, b in enumerate(BASINS):
        idx = np.where(b_arr == b)[0]
        for st_t in d2["f2_eval_starts"].get(b, []):
            # Predict Day-6 (t = st_t + 5) from Day-0 initial storage S(st_t - 1) and inflows I[st_t..st_t+5]
            s0_w = float(st[idx[st_t - 1]])
            i_win = [float(inf[idx[st_t + k]]) for k in range(6)]
            y_obs = float(h2[idx[st_t + 5]])
            s_run = s0_w
            for iv in i_win: s_run = rh_t * s_run + et_t * iv
            eg.append((mu_t[b] + kp_t * s_run + ph_t * i_win[-1]) - y_obs)
            er.append((mu_t[b] + kp_t * s0_w + ph_t * i_win[-1]) - y_obs)
            ed.append((c_dt[bi] + c_dt[6] * i_win[-1]) - y_obs)
            eo.append((mu_t[b] + kp_t * (rh_t * s0_w + et_t * i_win[-1]) + ph_t * i_win[-1]) - y_obs)
            ev.append((mu_t[b] + kp_t * (s0_w + et_t * sum(i_win)) + ph_t * i_win[-1]) - y_obs)
    f2 = {
        "golden": float(np.sqrt(np.mean(np.square(eg)))), "rigorous": float(np.sqrt(np.mean(np.square(er)))),
        "direct": float(np.sqrt(np.mean(np.square(ed)))), "ofs": float(np.sqrt(np.mean(np.square(eo)))),
        "over": float(np.sqrt(np.mean(np.square(ev)))),
    }
    return {"golden": golden, "true": d2["true_h2"], "variants": variants, "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over, "f2": f2, "params": (rho_g, eta_g, kap_g, phi_g)}


def solve_step3(d3: dict) -> dict:
    yr, b_arr, fl, deb, h3 = d3["yr"], d3["basin"], d3["flow"], d3["debris"], d3["h3"]
    o27 = d3["outlook_2027"]

    def _fit_2ch(mask=None, knot=100.0, robust="ols", ridge=0.0, est_knot=False, softplus=False, add_w=False):
        if mask is None: mask = np.ones(len(h3), dtype=bool)
        bm, fm, wm, ym = b_arr[mask], fl[mask], deb[mask], h3[mask]

        def _basis(fv, wv, kn):
            if softplus:
                tau = 4.0
                exc = tau * np.log1p(np.exp(np.clip((fv - kn) / tau, -30, 30)))
                sub = fv - exc
            else:
                exc = np.maximum(0.0, fv - kn)
                sub = np.minimum(fv, kn)
            return sub, exc

        if est_knot:
            best_sse, best_kn = 1e18, 100.0
            for kn_c in np.linspace(90.0, 110.0, 21):
                sub_c, exc_c = _basis(fm, wm, kn_c)
                Xc = np.column_stack([(bm == b).astype(float) for b in BASINS] + [sub_c, exc_c, wm * exc_c])
                bc = np.linalg.lstsq(Xc, ym, rcond=None)[0]
                sse = float(np.sum((ym - Xc @ bc) ** 2))
                if sse < best_sse:
                    best_sse, best_kn = sse, float(kn_c)
            knot = best_kn

        sub_m, exc_m = _basis(fm, wm, knot)
        cols = [(bm == b).astype(float) for b in BASINS] + [sub_m, exc_m, wm * exc_m]
        if add_w:
            cols.append(wm)
        X = np.column_stack(cols)
        if robust == "huber":
            b0 = np.linalg.lstsq(X, ym, rcond=None)[0]; dl = 6.5
            def fg(p):
                r = X @ p - ym; ar = np.abs(r); qq = ar <= dl
                return float(np.sum(np.where(qq, 0.5 * r * r, dl * (ar - 0.5 * dl)))), X.T @ np.where(qq, r, dl * np.sign(r))
            coef = minimize(fg, b0, jac=True, method="BFGS").x
        elif robust == "wls":
            w = np.sqrt(np.maximum(fm, 20.0))
            coef = np.linalg.lstsq(X * w[:, None], ym * w, rcond=None)[0]
        elif ridge > 0:
            pen = np.zeros(X.shape[1]); pen[6:] = ridge
            coef = np.linalg.solve(X.T @ X + np.diag(pen), X.T @ ym)
        else:
            coef = np.linalg.lstsq(X, ym, rcond=None)[0]

        out = {}
        for i, b in enumerate(BASINS):
            f27, w27 = o27[b]["f27"], o27[b]["w27"]
            s27, e27 = _basis(np.array([f27]), np.array([w27]), knot)
            val = float(coef[i] + coef[6] * s27[0] + coef[7] * e27[0] + coef[8] * w27 * e27[0])
            if add_w:
                val += float(coef[9]) * w27
            out[b] = val
        return out, float(coef[8]), knot

    # Also a strictly overbank-only slice regression (F > 105) directly testing H3 vs (F-100, W*(F-100))!
    def _overbank_only():
        m_ov = fl >= 105.0
        bm, fm, wm, ym = b_arr[m_ov], fl[m_ov], deb[m_ov], h3[m_ov]
        exc = fm - 100.0
        X = np.column_stack([(bm == b).astype(float) for b in BASINS] + [exc, wm * exc])
        cb = np.linalg.lstsq(X, ym, rcond=None)[0]
        return {b: float(cb[i] + cb[6] * (o27[b]["f27"] - 100.0) + cb[7] * o27[b]["w27"] * (o27[b]["f27"] - 100.0)) for i, b in enumerate(BASINS)}

    variants = {
        "V_S3_hinge100_ols":    _fit_2ch(None, 100.0, "ols")[0],
        "V_S3_profile_knot":    _fit_2ch(None, 100.0, "ols", est_knot=True)[0],
        "V_S3_hinge98_ols":     _fit_2ch(None, 98.0, "ols")[0],
        "V_S3_hinge102_ols":    _fit_2ch(None, 102.0, "ols")[0],
        "V_S3_hinge100_huber":  _fit_2ch(None, 100.0, "huber")[0],
        "V_S3_hinge100_wls":    _fit_2ch(None, 100.0, "wls")[0],
        "V_S3_hinge100_ridge":  _fit_2ch(None, 100.0, "ols", ridge=25.0)[0],
        "V_S3_softplus_ols":    _fit_2ch(None, 100.0, "ols", softplus=True)[0],
        "V_S3_hinge_add_w":     _fit_2ch(None, 100.0, "ols", add_w=True)[0],
        "V_S3_overbank_slice":  _overbank_only(),
        "V_S3_yr2425_only":     _fit_2ch(yr <= 2025, 100.0, "ols")[0],
        "V_S3_yr2526_only":     _fit_2ch(yr >= 2025, 100.0, "ols")[0],
        "V_S3_yr2026_only":     _fit_2ch(yr == 2026, 100.0, "ols")[0],
        "V_S3_profile_huber":   _fit_2ch(None, 100.0, "huber", est_knot=True)[0],
    }
    golden, theta3_g, _ = _fit_2ch(None, 100.0, "ols")

    # Wrong shortcuts:
    sub_all = np.minimum(fl, 100.0); exc_all = np.maximum(0.0, fl - 100.0)
    # direct: piecewise plateau curve on flow F alone (caps stage at floodplain plateau -> misses COLU-REV debris channel!)
    Xd = np.column_stack([(b_arr == b).astype(float) for b in BASINS] + [sub_all, exc_all])
    cd = np.linalg.lstsq(Xd, h3, rcond=None)[0]
    direct = {b: float(cd[i] + cd[6] * min(o27[b]["f27"], 100.0) + cd[7] * max(0.0, o27[b]["f27"] - 100.0)) for i, b in enumerate(BASINS)}

    # rigorous: piecewise hinge on F PLUS additive main effect on debris W (averages 72% zero sub-bankfull effect -> misses COLU-REV!)
    Xr = np.column_stack([(b_arr == b).astype(float) for b in BASINS] + [sub_all, exc_all, deb])
    cr = np.linalg.lstsq(Xr, h3, rcond=None)[0]
    rigorous = {b: float(cr[i] + cr[6] * min(o27[b]["f27"], 100.0) + cr[7] * max(0.0, o27[b]["f27"] - 100.0) + cr[8] * o27[b]["w27"]) for i, b in enumerate(BASINS)}

    # ofs: drops the plateau and extrapolates a linear F slope across all flows (over-projects clean high-flow NECH-PRG & PEAC-FSJ!)
    Xo = np.column_stack([(b_arr == b).astype(float) for b in BASINS] + [fl])
    co = np.linalg.lstsq(Xo, h3, rcond=None)[0]
    ofs = {b: float(co[i] + co[6] * o27[b]["f27"]) for i, b in enumerate(BASINS)}

    # over: applies worst-case high-debris (W=1.6) overbank surcharge to EVERY basin above bankfull -> blows up clean NECH-PRG & PEAC-FSJ!
    X_g = np.column_stack([(b_arr == b).astype(float) for b in BASINS] + [sub_all, exc_all, deb * exc_all])
    cg = np.linalg.lstsq(X_g, h3, rcond=None)[0]
    over = {b: float(cg[i] + cg[6] * min(o27[b]["f27"], 100.0) + (cg[7] + cg[8] * 1.60) * max(0.0, o27[b]["f27"] - 100.0)) for i, b in enumerate(BASINS)}

    # F3 out-of-time: train on 2024-2025, score held-out 2026 overbank events (F > 110, balanced high-debris + clean)!
    m_tr = yr <= 2025
    sub_tr, exc_tr = sub_all[m_tr], exc_all[m_tr]
    cg_t = np.linalg.lstsq(np.column_stack([(b_arr[m_tr] == b).astype(float) for b in BASINS] + [sub_tr, exc_tr, deb[m_tr] * exc_tr]), h3[m_tr], rcond=None)[0]
    cd_t = np.linalg.lstsq(np.column_stack([(b_arr[m_tr] == b).astype(float) for b in BASINS] + [sub_tr, exc_tr]), h3[m_tr], rcond=None)[0]
    cr_t = np.linalg.lstsq(np.column_stack([(b_arr[m_tr] == b).astype(float) for b in BASINS] + [sub_tr, exc_tr, deb[m_tr]]), h3[m_tr], rcond=None)[0]
    co_t = np.linalg.lstsq(np.column_stack([(b_arr[m_tr] == b).astype(float) for b in BASINS] + [fl[m_tr]]), h3[m_tr], rcond=None)[0]

    m_te = (yr == 2026) & (fl >= 120.0) & ((deb >= 0.80) | (deb <= 0.20))
    eg, er, ed, eo, ev = [], [], [], [], []
    b_map = {b: i for i, b in enumerate(BASINS)}
    for b, fv, wv, yv in zip(b_arr[m_te], fl[m_te], deb[m_te], h3[m_te]):
        bi = b_map[b]; sv = min(fv, 100.0); ex = max(0.0, fv - 100.0)
        eg.append((cg_t[bi] + cg_t[6] * sv + cg_t[7] * ex + cg_t[8] * wv * ex) - yv)
        er.append((cr_t[bi] + cr_t[6] * sv + cr_t[7] * ex + cr_t[8] * wv) - yv)
        ed.append((cd_t[bi] + cd_t[6] * sv + cd_t[7] * ex) - yv)
        eo.append((co_t[bi] + co_t[6] * fv) - yv)
        ev.append((cg_t[bi] + cg_t[6] * sv + (cg_t[7] + cg_t[8] * 1.60) * ex) - yv)
    f3 = {
        "golden": float(np.sqrt(np.mean(np.square(eg)))), "rigorous": float(np.sqrt(np.mean(np.square(er)))),
        "direct": float(np.sqrt(np.mean(np.square(ed)))), "ofs": float(np.sqrt(np.mean(np.square(eo)))),
        "over": float(np.sqrt(np.mean(np.square(ev)))),
    }
    return {"golden": golden, "true": d3["true_h3"], "variants": variants, "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over, "f3": f3, "theta3": theta3_g}


def run_core():
    d1, d2, d3 = generate_step1_data(), generate_step2_data(), generate_step3_data()
    r1, r2, r3 = solve_step1(d1), solve_step2(d2), solve_step3(d3)
    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    truth_mem = combine_tot(r1["true"], r2["true"], r3["true"])
    gold_mem = combine_tot(g1, g2, g3)
    dir_mem = combine_tot(r1["direct"], r2["direct"], r3["direct"])
    rig_mem = combine_tot(r1["rigorous"], r2["rigorous"], r3["rigorous"])
    gold_sig = call_sig(gold_mem)

    print("=== AG_TASK9 v3 (BCRBFA Canada) CORE DIAGNOSTICS ===")
    print(f"S1 gamma_hat={r1['gamma']:.4f} (true 0.42), S2 (rho,eta,kap,phi)={[round(x,3) for x in r2['params']]}, S3 theta3_hat={r3['theta3']:.4f} (true 0.78)")
    print("\nBasin    |  H1_g (rig, dir, ofs, ov) |  H2_g (rig, dir, ofs, ov) |  H3_g (rig, dir, ofs, ov) | Tot_g (Truth) | Verdict")
    for b in BASINS:
        print(
            f"{b:8s} | {g1[b]:5.1f} ({r1['rigorous'][b]:5.1f},{r1['direct'][b]:5.1f},{r1['ofs'][b]:5.1f},{r1['over'][b]:5.1f}) "
            f"| {g2[b]:5.1f} ({r2['rigorous'][b]:5.1f},{r2['direct'][b]:5.1f},{r2['ofs'][b]:5.1f},{r2['over'][b]:5.1f}) "
            f"| {g3[b]:5.1f} ({r3['rigorous'][b]:5.1f},{r3['direct'][b]:5.1f},{r3['ofs'][b]:5.1f},{r3['over'][b]:5.1f}) "
            f"| {gold_mem[b]:6.1f} ({truth_mem[b]:6.1f}) | {classify_basin(gold_mem[b])}"
        )

    v1n, v2n, v3n = list(r1["variants"].keys()), list(r2["variants"].keys()), list(r3["variants"].keys())
    v1_maps, v2_maps, v3_maps = list(r1["variants"].values()), list(r2["variants"].values()), list(r3["variants"].values())
    fam_list = (
        [combine_tot(r1["variants"][v], g2, g3) for v in v1n]
        + [combine_tot(g1, r2["variants"][v], g3) for v in v2n]
        + [combine_tot(g1, g2, r3["variants"][v]) for v in v3n]
    )

    cart_flips, cart_min_margin = 0, 1e9
    for n1, n2, n3 in itertools.product(v1n, v2n, v3n):
        nm = combine_tot(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        if call_sig(nm) != gold_sig:
            cart_flips += 1
        cart_min_margin = min(cart_min_margin, min_margin(nm))
    print(f"\nCartesian ({len(v1n)}x{len(v2n)}x{len(v3n)}={len(v1n)*len(v2n)*len(v3n)}): flips={cart_flips}, min_margin={cart_min_margin:.2f}")

    f1, f2, f3 = r1["f1"], r2["f2"], r3["f3"]
    comp = lambda k: (f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0
    print("\nFalsification:")
    for nm, fd in [("F1 (2026 bypass RMSE)", f1), ("F2 (2026 6d-stor RMSE)", f2), ("F3 (2026 debris RMSE)", f3)]:
        print(f"  {nm:23s}: " + ", ".join(f"{k}={v:.2f} ({v/fd['golden']:.2f}x)" for k, v in fd.items()))
    print(f"  Composite: direct={comp('direct'):.2f}x, rigorous={comp('rigorous'):.2f}x, ofs={comp('ofs'):.2f}x, over={comp('over'):.2f}x")

    lattice = {}
    for bits in itertools.product([False, True], repeat=3):
        key = "+".join(s for s, b in zip(["S1", "S2", "S3"], bits) if b) or "none"
        lattice[key] = combine_tot(r1["rigorous"] if bits[0] else g1, r2["rigorous"] if bits[1] else g2, r3["rigorous"] if bits[2] else g3)

    print("\n=== ae23e84 MULTI-UNIT SCALAR SETTING-GRID GUARD ===")
    grid_scales = np.linspace(0.25, 2.50, 451)
    def check_grid(label, base_map, g_map, fam_maps, bs):
        bands = {}
        for b in bs:
            vs = [m[b] for m in fam_maps]
            lo, hi = min(vs + [g_map[b]]), max(vs + [g_map[b]])
            pad = max(0.25 * (hi - lo), 2.5)
            bands[b] = (lo - pad, hi + pad)
        max_in = max(sum(1 for b in bs if bands[b][0] <= sc * base_map[b] <= bands[b][1]) for sc in grid_scales)
        print(f"  {label:28s}: max_in = {max_in} / {len(bs)}  ({'PASS' if max_in <= 1 else 'FAIL'})")
        return max_in

    ae_ok = True
    for lbl, rm, gm, fm, bs in [
        ("S1_direct_rec_scale",     r1["direct"],   g1, v1_maps, ["THOM-KAM", "PEAC-FSJ"]),
        ("S1_rigorous_rat_scale",   r1["rigorous"], g1, v1_maps, ["THOM-KAM", "PEAC-FSJ"]),
        ("S1_ofs_meand_scale",      r1["ofs"],      g1, v1_maps, ["THOM-KAM", "PEAC-FSJ"]),
        ("S1_over_unreg_scale",     r1["over"],     g1, v1_maps, ["THOM-KAM", "PEAC-FSJ"]),
        ("S2_direct_static_scale",  r2["direct"],   g2, v2_maps, ["SKEE-TER", "PEAC-FSJ"]),
        ("S2_rigorous_fixs_scale",  r2["rigorous"], g2, v2_maps, ["SKEE-TER", "PEAC-FSJ"]),
        ("S2_ofs_1lag_scale",       r2["ofs"],      g2, v2_maps, ["SKEE-TER", "PEAC-FSJ"]),
        ("S2_over_nodrain_scale",   r2["over"],     g2, v2_maps, ["PEAC-FSJ", "NECH-PRG"]),
        ("S3_direct_plat_scale",    r3["direct"],   g3, v3_maps, ["COLU-REV", "NECH-PRG"]),
        ("S3_rigorous_addw_scale",  r3["rigorous"], g3, v3_maps, ["COLU-REV", "NECH-PRG"]),
        ("S3_ofs_linf_scale",       r3["ofs"],      g3, v3_maps, ["COLU-REV", "NECH-PRG"]),
        ("S3_over_maxw_scale",      r3["over"],     g3, v3_maps, ["COLU-REV", "NECH-PRG"]),
    ]:
        ae_ok &= (check_grid(lbl, rm, gm, fm, bs) <= 1)
    print(f"  ae23e84 overall: {'PASS' if ae_ok else 'FAIL'}\n")

    gen_s1 = {b: 0.70 * r1["direct"][b] + 0.30 * g1[b] for b in BASINS}
    gen_s2 = {b: 0.70 * r2["direct"][b] + 0.30 * g2[b] for b in BASINS}
    gen_s3 = {b: 0.70 * r3["direct"][b] + 0.30 * g3[b] for b in BASINS}
    hedge_s1 = {b: 0.50 * r1["rigorous"][b] + 0.50 * g1[b] for b in BASINS}
    hedge_s2 = {b: 0.50 * r2["rigorous"][b] + 0.50 * g2[b] for b in BASINS}
    hedge_s3 = {b: 0.50 * r3["rigorous"][b] + 0.50 * g3[b] for b in BASINS}

    def make_fig(fid, step_name, ext, gm, fms, rigm, dirm, genm, hedgem, cutm, sid, pad_fl=2.5):
        gv = ext(gm); vs = [ext(m) for m in fms]
        lo, hi = min(vs + [gv]), max(vs + [gv])
        pad = max(0.25 * (hi - lo), pad_fl)
        lv = {}
        for k in lattice:
            lost = sid in k.split("+") if k != "none" else False
            lv[k] = ext(rigm if lost else gm)
        return {
            "id": fid, "step": step_name, "golden": gv, "band": [round(lo - pad, 2), round(hi + pad, 2)], "family": vs,
            "lattice": lv,
            "routes": {"direct": ext(dirm), "rigorous": ext(rigm), "generous": ext(genm), "hedge": ext(hedgem), "cutoff": ext(cutm)},
        }

    figures = [
        make_fig("S1_THOM_h1", "Step1", lambda m: m["THOM-KAM"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["rigorous"], "S1"),
        make_fig("S1_PEAC_h1", "Step1", lambda m: m["PEAC-FSJ"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["rigorous"], "S1"),
        make_fig("S2_SKEE_h2", "Step2", lambda m: m["SKEE-TER"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["rigorous"], "S2"),
        make_fig("S2_PEAC_h2", "Step2", lambda m: m["PEAC-FSJ"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["rigorous"], "S2"),
        make_fig("S3_COLU_h3", "Step3", lambda m: m["COLU-REV"], g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["rigorous"], "S3"),
        make_fig("S3_NECH_h3", "Step3", lambda m: m["NECH-PRG"], g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["rigorous"], "S3"),
    ]

    spec = {
        "task": "ag_task9",
        "rubric": "v6",
        "call": "lines",
        "members": {
            b: {
                "lines": [LINE_CM],
                "truth": truth_mem[b],
                "golden": gold_mem[b],
                "family": [fm[b] for fm in fam_list],
                "routes": {"direct": dir_mem[b], "rigorous": rig_mem[b]},
            }
            for b in BASINS
        },
        "stumps": {
            "S1": {
                "axis": "against",
                "opens": "THOM-KAM",
                "said_out_loud": "Recorded downstream gauge stages already carry endogenous emergency bypass drawdowns correlated with storm inflow, so rating curves fitted to recorded stage understate THOM-KAM when 2027 habitat rules cut bypass allowance unless stage is naturalized first.",
                "steps_left": 4,
                "precedents": ["L59", "L32", "L104"],
                "sides": {"over": combine_tot(r1["over"], g2, g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(r1["ofs"], g2, g3),
                    "figures": {"S1_THOM_h1": r1["ofs"]["THOM-KAM"], "S1_PEAC_h1": r1["ofs"]["PEAC-FSJ"]},
                },
            },
            "S2": {
                "axis": "when",
                "opens": "SKEE-TER",
                "said_out_loud": "Catchment storage accumulates day-by-day across multi-day freshet storms, so evaluating SKEE-TER's 6-day 2027 atmospheric river while holding antecedent storage fixed at Day-0 or historical mean (or updating only 1 lag) misses the saturation surge.",
                "steps_left": 4,
                "precedents": ["L68", "L98", "L59"],
                "sides": {"over": combine_tot(g1, r2["over"], g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, r2["ofs"], g3),
                    "figures": {"S2_SKEE_h2": r2["ofs"]["SKEE-TER"], "S2_PEAC_h2": r2["ofs"]["PEAC-FSJ"]},
                },
            },
            "S3": {
                "axis": "who",
                "opens": "COLU-REV",
                "said_out_loud": "Main-channel stage flattens on the floodplain plateau above bankfull flow (100 m3/s), but mobilized woody debris drives a secondary bridge-pier backwater channel identified in overbank fixed-flow slices, pushing high-debris COLU-REV above 320 cm.",
                "steps_left": 4,
                "precedents": ["L42", "L36", "L17"],
                "sides": {"over": combine_tot(g1, g2, r3["over"])},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, g2, r3["ofs"]),
                    "figures": {"S3_COLU_h3": r3["ofs"]["COLU-REV"], "S3_NECH_h3": r3["ofs"]["NECH-PRG"]},
                },
            },
        },
        "steps": {
            "Step1": {"title": "Naturalized Storm Runoff Surge Net of 2027 Bypass Allowance H1 (cm)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Dynamic 6-Day Antecedent Catchment Storage Peak Stage H2 (cm)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Overbank Floodplain & Woody-Debris Bridge Backwater Stage H3 (cm)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "lattice": lattice,
        "falsification": {
            "check": "Composite native-unit out-of-time 2026 falsification across bypass-outage storm days (F1), 6-day wet-freshet storage propagation (F2), and overbank high-debris pier backwater events (F3)",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.00,
            "rivals": {"direct": comp("direct"), "rigorous": comp("rigorous"), "ofs": comp("ofs"), "over": comp("over")},
        },
        "run_routes": {
            "generous": combine_tot(gen_s1, gen_s2, gen_s3),
            "calibrated": {"none": "Zero shipped files observe 2027 freshet stages; all checks use 2024-2026 out-of-time slices."},
            "hedge": combine_tot(hedge_s1, hedge_s2, hedge_s3),
            "hedge:40_60": {b: 0.40 * rig_mem[b] + 0.60 * gold_mem[b] for b in BASINS},
            "hedge:60_40": {b: 0.60 * rig_mem[b] + 0.40 * gold_mem[b] for b in BASINS},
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
