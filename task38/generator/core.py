#!/usr/bin/env python3
"""task38/generator/core.py: Kattegat PayRail A/S 2027 Finanstilsynet AML & Payment-Fraud
Supervisory Examination Triage (Denmark, DKK, bps of cleared volume).

Proves the Level 5 core (three strictly independent ALL-HARD analytical steps at 25/25/25 + 15 REC + 10 IF)
on seeded observation-process arrays before any pack is cut:
  - Step 1 (S1, axis=when): Unreported cross-border structuring/smurfing leakage (bps) via regime-stratified
    dual-channel capture-recapture across Automated TM Alerts and FIU/Correspondent Inquiries joined to the
    operational close-freeze / queue-throttle calendar (marginal daily alert counts are near-flat while
    cross-channel overlap collapses ~3.5x during freeze blocks; 2027 expands freeze blocks from 60 to 90 days).
  - Step 2 (S2, axis=who): Post-sunset APP/BEC push-payment fraud leakage (bps) via non-proportional
    cause-specific competing-risk hazard integration with the discontinued 2023-2026 Temporary Bilateral
    Clawback Pilot hazard set to zero (opposite-signed non-proportional fraud vs commercial-clearing hazards).
  - Step 3 (S3, axis=what): Perpetual-KYC (pKYC) mule-wallet activity leakage (bps) via exact 2-state
    continuous-time Markov-Modulated Poisson Process (MMPP) MLE separating true occupancy time share from
    state-dependent event-triggered CDD review intensities.

Combine (15 pts REC): sum the three disjoint channel rates (bps) per hub and select the Top 3 participant
hubs for Finanstilsynet's 2027 Mandatory Onsite AML & Fraud Examination under the statutory 3-hub capacity cap.
"""
import math
import os
import sys
import numpy as np
from scipy.optimize import minimize

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..", "..", ".claude", "skills", "stumping",
    ),
)
import corelib  # noqa: E402

SEED = 3801
HUBS = ["AAL-NRD", "AAR-OST", "CPH-MTR", "ESB-VST", "KOL-SYD", "ODE-FYN", "ROS-SJL"]

# 2027 projected cleared payment volume (DKK billions) per hub
VOL_2027_BN = {
    "AAL-NRD": 34.0,
    "AAR-OST": 58.0,
    "CPH-MTR": 86.0,
    "ESB-VST": 44.0,
    "KOL-SYD": 40.0,
    "ODE-FYN": 38.0,
    "ROS-SJL": 48.0,
}

# ==============================================================================
# STEP 1 (S1): Cross-Border Structuring Dual-Channel Capture-Recapture
# 2024-2026 = 3 years (1,095 days: 915 normal, 180 freeze = 60/yr)
# 2027 plan = 365 days (275 normal, 90 freeze = 6 bi-monthly 15-day lock blocks)
# ==============================================================================
DAYS_HIST_NORM = 915
DAYS_HIST_FREEZE = 180
DAYS_2027_NORM = 275
DAYS_2027_FREEZE = 90

P_A_NORM, P_B_NORM = 0.72, 0.56
P_A_FREEZE, P_B_FREEZE = 0.14, 0.13

# True structuring parameters: normal daily episode rate, freeze-day surge multiplier, mean DKK value (M)
# Mean ticket ~0.044-0.068M DKK (structured below Denmark's DKK 100k statutory threshold).
# ESB-VST surges 5.45x in freeze blocks so marginal daily TM alerts stay flat (5.45 * 0.14 = 0.763 vs 0.72).
S1_PARAMS = {
    "AAL-NRD": {"lam0": 2.00, "surge": 2.40, "val_m": 0.044},
    "AAR-OST": {"lam0": 3.20, "surge": 2.55, "val_m": 0.054},
    "CPH-MTR": {"lam0": 4.20, "surge": 2.35, "val_m": 0.055},
    "ESB-VST": {"lam0": 3.05, "surge": 5.45, "val_m": 0.068},
    "KOL-SYD": {"lam0": 2.35, "surge": 2.45, "val_m": 0.052},
    "ODE-FYN": {"lam0": 2.15, "surge": 2.50, "val_m": 0.051},
    "ROS-SJL": {"lam0": 5.65, "surge": 1.05, "val_m": 0.055},
}

# ==============================================================================
# STEP 2 (S2): Post-Sunset APP / BEC Push-Payment Fraud (Competing Risks)
# 2023-2026 = 4 years of disputed instant transfers; clawback pilot ends 31 Dec 2026.
# Weibull(shape k, scale eta) in business days for F=fraud, C=cleared, B=bilateral clawback
# ==============================================================================
S2_PARAMS = {
    # hub: n_hist, disputes_2027, val_m (mean confirmed fraud DKK M), (kF, etaF), (kC, etaC), (kB, etaB)
    "AAL-NRD": {"n": 4600, "d27": 1200, "val_m": 0.082, "F": (2.2, 52.0), "C": (0.95, 34.0), "B": (1.35, 24.0)},
    "AAR-OST": {"n": 6400, "d27": 2800, "val_m": 0.125, "F": (2.7, 41.0), "C": (0.85, 58.0), "B": (1.30, 18.0)},
    "CPH-MTR": {"n": 7600, "d27": 3700, "val_m": 0.112, "F": (0.78, 92.0), "C": (2.8, 34.0), "B": (1.25, 11.5)},
    "ESB-VST": {"n": 4800, "d27": 1150, "val_m": 0.090, "F": (2.1, 49.0), "C": (0.95, 36.0), "B": (1.35, 27.0)},
    "KOL-SYD": {"n": 4800, "d27": 1350, "val_m": 0.090, "F": (0.88, 56.0), "C": (2.3, 42.0), "B": (1.35, 19.0)},
    "ODE-FYN": {"n": 4800, "d27": 1250, "val_m": 0.088, "F": (2.3, 46.0), "C": (0.90, 40.0), "B": (1.35, 26.0)},
    "ROS-SJL": {"n": 5400, "d27": 1650, "val_m": 0.090, "F": (0.90, 58.0), "C": (2.3, 40.0), "B": (1.25, 13.0)},
}
HORIZON_S2 = 120.0

# ==============================================================================
# STEP 3 (S3): Perpetual-KYC Mule-Wallet Occupancy (2-State Continuous-Time MMPP)
# 2024-2026 = 3.0 years; q01 = clean->mule rate/yr, q10 = mule->clean rate/yr
# nu0 = review rate/yr while clean, nu1 = review rate/yr while mule
# ==============================================================================
T_S3 = 3.0
N_WALLETS_HIST = 4500
S3_PARAMS = {
    # hub: q01, q10, nu0, nu1, wallets_2027, annual_flow_m (DKK M per active mule-year)
    "AAL-NRD": {"q01": 0.45, "q10": 4.20, "nu0": 2.20, "nu1": 1.05, "w27": 1650, "flow_m": 0.160},
    "AAR-OST": {"q01": 0.55, "q10": 3.80, "nu0": 2.40, "nu1": 1.15, "w27": 2650, "flow_m": 0.180},
    "CPH-MTR": {"q01": 0.48, "q10": 4.10, "nu0": 1.25, "nu1": 3.30, "w27": 4200, "flow_m": 0.210},
    "ESB-VST": {"q01": 0.58, "q10": 3.70, "nu0": 2.50, "nu1": 1.00, "w27": 2150, "flow_m": 0.185},
    "KOL-SYD": {"q01": 0.44, "q10": 3.96, "nu0": 1.15, "nu1": 4.80, "w27": 2450, "flow_m": 0.185},
    "ODE-FYN": {"q01": 1.25, "q10": 3.15, "nu0": 2.95, "nu1": 0.65, "w27": 2550, "flow_m": 0.165},
    "ROS-SJL": {"q01": 0.52, "q10": 4.05, "nu0": 1.35, "nu1": 2.50, "w27": 2400, "flow_m": 0.175},
}


# ==============================================================================
# SIMULATION HELPERS
# ==============================================================================
def simulate_s1(rng):
    """Simulate 3 years (1,095 days) of dual-channel structuring counts (n10, n01, n11) per hub-day."""
    # Freeze calendar: 4 quarterly 15-day blocks per year (days 75..89, 165..179, 255..269, 345..359)
    is_freeze = np.zeros(DAYS_HIST_NORM + DAYS_HIST_FREEZE, dtype=int)
    for yr in range(3):
        base = yr * 365
        for start in (75, 165, 255, 345):
            is_freeze[base + start : base + start + 15] = 1
    assert int(is_freeze.sum()) == DAYS_HIST_FREEZE

    data = {}
    truth = {}
    for h in HUBS:
        p = S1_PARAMS[h]
        lam_day = np.where(is_freeze == 1, p["lam0"] * p["surge"], p["lam0"])
        n_true = rng.poisson(lam_day)
        pA = np.where(is_freeze == 1, P_A_FREEZE, P_A_NORM)
        pB = np.where(is_freeze == 1, P_B_FREEZE, P_B_NORM)
        # Multinomial split into (11, 10, 01, 00) per day
        p11 = pA * pB
        p10 = pA * (1.0 - pB)
        p01 = (1.0 - pA) * pB
        n11 = rng.binomial(n_true, p11)
        rem1 = n_true - n11
        n10 = rng.binomial(rem1, np.clip(p10 / np.maximum(1.0 - p11, 1e-12), 0.0, 1.0))
        rem2 = rem1 - n10
        n01 = rng.binomial(rem2, np.clip(p01 / np.maximum(1.0 - p11 - p10, 1e-12), 0.0, 1.0))
        # Observed episode DKK values (lognormal around val_m with CV ~0.25)
        n_obs = int((n11 + n10 + n01).sum())
        sigma_ln = 0.25
        vals = rng.lognormal(math.log(p["val_m"]) - 0.5 * sigma_ln**2, sigma_ln, size=n_obs)
        data[h] = {
            "is_freeze": is_freeze,
            "n11": n11,
            "n10": n10,
            "n01": n01,
            "n_true": n_true,
            "mean_val_m": float(vals.mean()),
        }
        # Analytical truth for 2027 bps
        exp_n27 = DAYS_2027_NORM * p["lam0"] + DAYS_2027_FREEZE * p["lam0"] * p["surge"]
        truth[h] = exp_n27 * p["val_m"] / (VOL_2027_BN[h] * 1000.0) * 10000.0
    return data, truth


def s1_estimate(data, mode="golden", years_slice=None):
    """Step 1 estimators for 2027 structuring bps."""
    # Day mask for window variants
    if years_slice == "2025_2026":
        sl = slice(365, 1095)
    elif years_slice == "2024_2025":
        sl = slice(0, 730)
    else:
        sl = slice(0, 1095)

    # Aggregate counts per hub and regime over slice
    counts = {}
    for h in HUBS:
        d = data[h]
        fz = d["is_freeze"][sl]
        n11, n10, n01 = d["n11"][sl], d["n10"][sl], d["n01"][sl]
        counts[h] = {}
        for r in (0, 1):
            m = fz == r
            counts[h][r] = (int(m.sum()), int(n11[m].sum()), int(n10[m].sum()), int(n01[m].sum()))

    # System-wide regime capture probabilities (pooled across hubs within regime)
    pA_sys, pB_sys = {}, {}
    for r in (0, 1):
        tot11 = sum(counts[h][r][1] for h in HUBS)
        tot10 = sum(counts[h][r][2] for h in HUBS)
        tot01 = sum(counts[h][r][3] for h in HUBS)
        # MLE under conditional independence: pA = tot11/(tot11+tot01), pB = tot11/(tot11+tot10)
        pA_sys[r] = tot11 / max(tot11 + tot01, 1.0)
        pB_sys[r] = tot11 / max(tot11 + tot10, 1.0)

    out = {}
    for h in HUBS:
        val_m = data[h]["mean_val_m"]
        vol_m = VOL_2027_BN[h] * 1000.0
        d0, c11_0, c10_0, c01_0 = counts[h][0]
        d1, c11_1, c10_1, c01_1 = counts[h][1]
        nA0, nB0, obs0 = c11_0 + c10_0, c11_0 + c01_0, c11_0 + c10_0 + c01_0
        nA1, nB1, obs1 = c11_1 + c10_1, c11_1 + c01_1, c11_1 + c10_1 + c01_1

        if mode == "golden":
            # System-wide regime capture MLE: N_hat_r = obs_r / (1 - (1-pA_r)*(1-pB_r))
            pc0 = 1.0 - (1.0 - pA_sys[0]) * (1.0 - pB_sys[0])
            pc1 = 1.0 - (1.0 - pA_sys[1]) * (1.0 - pB_sys[1])
            lam0_hat = (obs0 / pc0) / d0
            lam1_hat = (obs1 / pc1) / d1
            n27 = DAYS_2027_NORM * lam0_hat + DAYS_2027_FREEZE * lam1_hat
        elif mode == "hub_chapman":
            N0 = (nA0 + 1.0) * (nB0 + 1.0) / (c11_0 + 1.0) - 1.0
            N1 = (nA1 + 1.0) * (nB1 + 1.0) / (c11_1 + 1.0) - 1.0
            n27 = DAYS_2027_NORM * (N0 / d0) + DAYS_2027_FREEZE * (N1 / d1)
        elif mode == "hub_lp":
            N0 = (nA0 * nB0) / max(c11_0, 1.0)
            N1 = (nA1 * nB1) / max(c11_1, 1.0)
            n27 = DAYS_2027_NORM * (N0 / d0) + DAYS_2027_FREEZE * (N1 / d1)
        elif mode == "pooled_chapman":
            # Hurried & Rigorous standard: ignores freeze calendar, hub-stratified Chapman carried flat
            nA = nA0 + nA1
            nB = nB0 + nB1
            c11 = c11_0 + c11_1
            N_tot = (nA + 1.0) * (nB + 1.0) / (c11 + 1.0) - 1.0
            n27 = 365.0 * N_tot / (d0 + d1)
        elif mode == "direct":
            # Raw deduplicated observed episodes annualized flat
            n27 = 365.0 * (obs0 + obs1) / (d0 + d1)
        elif mode == "drop_freeze":
            # One-fact shortcut: drops freeze days and scales normal-day rate by 365
            pc0 = 1.0 - (1.0 - pA_sys[0]) * (1.0 - pB_sys[0])
            lam0_hat = (obs0 / pc0) / d0
            n27 = 365.0 * lam0_hat
        elif mode == "monthly_chapman":
            # Cutoff rival: calendar-month Chapman (every quarter-end month mixes normal + freeze days)
            d = data[h]
            n11_s, n10_s, n01_s = d["n11"][sl], d["n10"][sl], d["n01"][sl]
            n_days = len(n11_s)
            n_months = n_days // 30
            N_sum = 0.0
            for m_i in range(n_months):
                a, b = m_i * 30, (m_i + 1) * 30
                m11 = int(n11_s[a:b].sum())
                mA = m11 + int(n10_s[a:b].sum())
                mB = m11 + int(n01_s[a:b].sum())
                N_sum += (mA + 1.0) * (mB + 1.0) / (m11 + 1.0) - 1.0
            n27 = 365.0 * N_sum / (n_months * 30.0)
        elif mode == "weekly_chapman":
            # Cutoff rival: weekly Chapman (severe m11=0 small-sample attenuation in freeze weeks)
            d = data[h]
            n11_s, n10_s, n01_s = d["n11"][sl], d["n10"][sl], d["n01"][sl]
            n_weeks = len(n11_s) // 7
            N_sum = 0.0
            for w_i in range(n_weeks):
                a, b = w_i * 7, (w_i + 1) * 7
                m11 = int(n11_s[a:b].sum())
                mA = m11 + int(n10_s[a:b].sum())
                mB = m11 + int(n01_s[a:b].sum())
                N_sum += (mA + 1.0) * (mB + 1.0) / (m11 + 1.0) - 1.0
            n27 = 365.0 * N_sum / (n_weeks * 7.0)
        elif mode == "over_global_freeze_capture":
            # Over-correction: applies freeze-day capture probability to ALL days (ignores normal-day capture)
            pc1 = 1.0 - (1.0 - pA_sys[1]) * (1.0 - pB_sys[1])
            n27 = 365.0 * ((obs0 + obs1) / pc1) / (d0 + d1)
        elif mode == "over_pooled_surge":
            # Over-correction: applies ESB-VST's freeze surge ratio uniformly across all hubs
            pc0 = 1.0 - (1.0 - pA_sys[0]) * (1.0 - pB_sys[0])
            lam0_hat = (obs0 / pc0) / d0
            n27 = (DAYS_2027_NORM + 4.5 * DAYS_2027_FREEZE) * lam0_hat
        else:
            raise ValueError(mode)

        out[h] = float(n27 * val_m / vol_m * 10000.0)
    return out, pA_sys, pB_sys


# ==============================================================================
# STEP 2 (S2): Competing-Risk Post-Sunset APP / BEC Fraud
# ==============================================================================
def weibull_post_sunset_prob(kF, etaF, kC, etaC, H=HORIZON_S2, n_grid=2400):
    """Exact integral int_0^H hF(t) * exp(-HF(t) - HC(t)) dt / (1 - exp(-HF(H) - HC(H)))."""
    t = np.linspace(0.0, H, n_grid + 1)
    mid = 0.5 * (t[:-1] + t[1:])
    dt = t[1] - t[0]
    hF = (kF / etaF) * (mid / etaF) ** (kF - 1.0)
    HF = (mid / etaF) ** kF
    HC = (mid / etaC) ** kC
    cif_F = float(np.sum(hF * np.exp(-(HF + HC)) * dt))
    surv_H = math.exp(-((H / etaF) ** kF + (H / etaC) ** kC))
    return cif_F / max(1.0 - surv_H, 1e-12)


def simulate_s2(rng):
    """Simulate 4 years (2023-2026) of disputed instant-transfer cases per hub."""
    data = {}
    truth = {}
    for h in HUBS:
        p = S2_PARAMS[h]
        n = p["n"]
        kF, etaF = p["F"]
        kC, etaC = p["C"]
        kB, etaB = p["B"]
        tF = etaF * rng.weibull(kF, size=n)
        tC = etaC * rng.weibull(kC, size=n)
        tB = etaB * rng.weibull(kB, size=n)
        T = np.minimum(np.minimum(tF, tC), np.minimum(tB, HORIZON_S2))
        # Event codes: 1=Fraud, 2=Cleared, 3=Bilateral Clawback, 0=Admin Censored at 120d
        E = np.zeros(n, dtype=int)
        resolved = T < HORIZON_S2
        E[resolved & (tF <= tC) & (tF <= tB)] = 1
        E[resolved & (tC < tF) & (tC <= tB)] = 2
        E[resolved & (tB < tF) & (tB < tC)] = 3
        # Assign calendar years 2023..2026 uniformly (exact year balance across outcomes!)
        yr = rng.integers(2023, 2027, size=n)
        # Dispute DKK value independent of outcome (exact amount balance across outcomes!)
        sigma_ln = 0.30
        amt = rng.lognormal(math.log(p["val_m"]) - 0.5 * sigma_ln**2, sigma_ln, size=n)
        data[h] = {"T": T, "E": E, "yr": yr, "amt": amt}
        # Analytical truth for 2027 bps
        p_true = weibull_post_sunset_prob(kF, etaF, kC, etaC)
        truth[h] = p["d27"] * p_true * p["val_m"] / (VOL_2027_BN[h] * 1000.0) * 10000.0
    return data, truth


def fit_cause_weibull(T, ev_mask):
    """MLE for cause-specific Weibull(k, eta) treating other causes as right-censored."""
    T_pos = np.maximum(T, 1e-4)
    n_ev = float(ev_mask.sum())
    logT_ev = float(np.log(T_pos[ev_mask]).sum())

    def nll(x):
        k = math.exp(x[0])
        tk = T_pos ** k
        sum_tk = float(tk.sum())
        # Profiled eta^k = sum_tk / n_ev
        eta_k = sum_tk / max(n_ev, 1.0)
        return -(n_ev * math.log(k) - n_ev * math.log(eta_k) + (k - 1.0) * logT_ev - n_ev)

    res = minimize(nll, [0.0], method="BFGS")
    k = math.exp(float(res.x[0]))
    eta = (float((T_pos ** k).sum()) / max(n_ev, 1.0)) ** (1.0 / k)
    return k, eta


def nelson_aalen_post_sunset(T, E, bin_width=1.0):
    """Non-parametric cause-specific Nelson-Aalen integration with clawback hazard set to 0."""
    edges = np.arange(0.0, HORIZON_S2 + bin_width, bin_width)
    # Use vectorized binning
    n_bins = len(edges) - 1
    S = 1.0
    cif_F = 0.0
    cif_C = 0.0
    for i in range(n_bins):
        lo, hi = edges[i], edges[i + 1]
        at_risk = float(np.sum(T > lo))
        if at_risk < 5.0:
            break
        in_bin = (T > lo) & (T <= hi)
        dF = float(np.sum(in_bin & (E == 1)))
        dC = float(np.sum(in_bin & (E == 2)))
        hF = dF / at_risk
        hC = dC / at_risk
        cif_F += S * hF
        cif_C += S * hC
        S *= math.exp(-(hF + hC))
    return cif_F / max(cif_F + cif_C, 1e-12)


def piecewise_exp_post_sunset(T, E, n_knots=8):
    """Piecewise-exponential cause-specific hazard integration with clawback hazard set to 0."""
    # Quantile-spaced knots on resolved F/C times
    res_fc = T[(E == 1) | (E == 2)]
    qs = np.linspace(0.0, 1.0, n_knots + 1)
    edges = np.quantile(res_fc, qs)
    edges[0] = 0.0
    edges[-1] = HORIZON_S2
    edges = np.unique(edges)
    S = 1.0
    cif_F = 0.0
    cif_C = 0.0
    for i in range(len(edges) - 1):
        lo, hi = edges[i], edges[i + 1]
        width = hi - lo
        if width <= 1e-9:
            continue
        exposure = float(np.sum(np.clip(T - lo, 0.0, width)))
        if exposure < 1e-6:
            continue
        in_bin = (T > lo) & (T <= hi)
        lamF = float(np.sum(in_bin & (E == 1))) / exposure
        lamC = float(np.sum(in_bin & (E == 2))) / exposure
        tot = lamF + lamC
        if tot > 1e-12:
            prob_exit = 1.0 - math.exp(-tot * width)
            cif_F += S * (lamF / tot) * prob_exit
            cif_C += S * (lamC / tot) * prob_exit
            S *= math.exp(-tot * width)
    return cif_F / max(cif_F + cif_C, 1e-12)


def s2_estimate(data, mode="golden", yr_min=2023):
    """Step 2 estimators for 2027 post-sunset APP/BEC fraud bps."""
    out = {}
    fitted = {}
    for h in HUBS:
        d = data[h]
        m = d["yr"] >= yr_min
        T, E, amt = d["T"][m], d["E"][m], d["amt"][m]
        val_m = float(amt[E == 1].mean())
        d27 = S2_PARAMS[h]["d27"]
        vol_m = VOL_2027_BN[h] * 1000.0

        if mode == "golden":
            kF, etaF = fit_cause_weibull(T, E == 1)
            kC, etaC = fit_cause_weibull(T, E == 2)
            p_fraud = weibull_post_sunset_prob(kF, etaF, kC, etaC)
            fitted[h] = (kF, etaF, kC, etaC)
        elif mode == "nelson_aalen_1d":
            p_fraud = nelson_aalen_post_sunset(T, E, bin_width=1.0)
        elif mode == "nelson_aalen_2d":
            p_fraud = nelson_aalen_post_sunset(T, E, bin_width=2.0)
        elif mode == "piecewise_8":
            p_fraud = piecewise_exp_post_sunset(T, E, n_knots=8)
        elif mode == "piecewise_12":
            p_fraud = piecewise_exp_post_sunset(T, E, n_knots=12)
        elif mode == "naive_delete":
            # Hurried & Rigorous standard (L121): delete PILOT_BILATERAL_CLAWBACK rows outright
            p_fraud = float(np.sum(E == 1)) / max(float(np.sum((E == 1) | (E == 2))), 1.0)
        elif mode == "direct":
            # Direct raw historical confirmed fraud share over ALL disputes (clawbacks = 0 loss)
            p_fraud = float(np.sum(E == 1)) / float(len(E))
        elif mode == "ofs_5050":
            # One-fact shortcut: allocate 50% of clawbacks to fraud
            p_fraud = (float(np.sum(E == 1)) + 0.50 * float(np.sum(E == 3))) / float(len(E))
        elif mode == "cutoff_dur_ge_20":
            # Cutoff rival: only cases lasting >= 20 days (trying to bypass early clawbacks)
            sub = (T >= 20.0) & ((E == 1) | (E == 2))
            p_fraud = float(np.sum(sub & (E == 1))) / max(float(np.sum(sub)), 1.0)
        elif mode == "cutoff_dur_ge_40":
            sub = (T >= 40.0) & ((E == 1) | (E == 2))
            p_fraud = float(np.sum(sub & (E == 1))) / max(float(np.sum(sub)), 1.0)
        elif mode == "over_all_clawbacks_fraud":
            # Over-correction: treat 100% of clawbacks as confirmed fraud
            p_fraud = float(np.sum((E == 1) | (E == 3))) / float(len(E))
        else:
            raise ValueError(mode)

        out[h] = float(d27 * p_fraud * val_m / vol_m * 10000.0)
    return out, fitted


# ==============================================================================
# STEP 3 (S3): Perpetual-KYC Mule-Wallet Occupancy (2-State MMPP)
# ==============================================================================
def simulate_s3(rng):
    """Simulate 2-state continuous-time MMPP review streams for N_WALLETS_HIST wallets per hub over [0, T_S3]."""
    data = {}
    truth = {}
    for h in HUBS:
        p = S3_PARAMS[h]
        q01, q10, nu0, nu1 = p["q01"], p["q10"], p["nu0"], p["nu1"]
        pi1_true = q01 / (q01 + q10)
        # Vectorized Gillespie simulation across all N_WALLETS_HIST wallets
        N = N_WALLETS_HIST
        state = (rng.random(N) < pi1_true).astype(int)
        t_cur = np.zeros(N)
        # Store review arrays: wallet_idx, review_time, state
        w_ids, r_times, r_states = [], [], []
        active = np.arange(N)
        while len(active) > 0:
            st = state[active]
            q_exit = np.where(st == 0, q01, q10)
            nu_obs = np.where(st == 0, nu0, nu1)
            tot_rate = q_exit + nu_obs
            dt = rng.exponential(1.0 / tot_rate)
            t_next = t_cur[active] + dt
            in_win = t_next < T_S3
            if not np.any(in_win):
                break
            active = active[in_win]
            t_next = t_next[in_win]
            st = st[in_win]
            q_exit = q_exit[in_win]
            tot_rate = tot_rate[in_win]
            t_cur[active] = t_next
            # Decide whether event is state switch or review observation
            is_switch = rng.random(len(active)) < (q_exit / tot_rate)
            state[active[is_switch]] = 1 - st[is_switch]
            obs_idx = active[~is_switch]
            if len(obs_idx) > 0:
                w_ids.append(obs_idx)
                r_times.append(t_next[~is_switch])
                r_states.append(st[~is_switch])

        w_ids = np.concatenate(w_ids)
        r_times = np.concatenate(r_times)
        r_states = np.concatenate(r_states)
        order = np.lexsort((r_times, w_ids))
        w_ids, r_times, r_states = w_ids[order], r_times[order], r_states[order]

        # Precompute compact sufficient vectors for super-fast exact MMPP likelihood
        same_w = w_ids[1:] == w_ids[:-1]
        pair_dt = r_times[1:][same_w] - r_times[:-1][same_w]
        pair_s0 = r_states[:-1][same_w]
        pair_s1 = r_states[1:][same_w]

        # First and last review per observed wallet
        first_mask = np.concatenate(([True], ~same_w))
        last_mask = np.concatenate((~same_w, [True]))
        first_t = r_times[first_mask]
        first_s = r_states[first_mask]
        last_t = r_times[last_mask]
        last_s = r_states[last_mask]
        n_obs_wallets = int(first_mask.sum())
        n_zero_wallets = N - n_obs_wallets

        # Confirmed daily/annual flow per mule-year (noisy measurement around flow_m)
        n_mule_rev = int((r_states == 1).sum())
        sigma_ln = 0.20
        flows = rng.lognormal(math.log(p["flow_m"]) - 0.5 * sigma_ln**2, sigma_ln, size=n_mule_rev)

        data[h] = {
            "w_ids": w_ids,
            "r_times": r_times,
            "r_states": r_states,
            "pair_dt": pair_dt,
            "pair_s0": pair_s0,
            "pair_s1": pair_s1,
            "first_t": first_t,
            "first_s": first_s,
            "last_t": last_t,
            "last_s": last_s,
            "n_zero": n_zero_wallets,
            "mean_flow_m": float(flows.mean()),
        }
        truth[h] = p["w27"] * pi1_true * p["flow_m"] / (VOL_2027_BN[h] * 1000.0) * 10000.0
    return data, truth


def expm_2x2_vec(a00, a01, a10, a11, dt):
    """Exact vectorized 2x2 matrix exponential exp(A * dt) for real distinct eigenvalues."""
    tr = a00 + a11
    diff = a00 - a11
    disc = math.sqrt(max(diff * diff + 4.0 * a01 * a10, 1e-18))
    l1 = 0.5 * (tr + disc)
    l2 = 0.5 * (tr - disc)
    e1 = np.exp(l1 * dt)
    e2 = np.exp(l2 * dt)
    c1 = (e1 - e2) / disc
    c0 = (l1 * e2 - l2 * e1) / disc
    m00 = c0 + c1 * a00
    m01 = c1 * a01
    m10 = c1 * a10
    m11 = c0 + c1 * a11
    return m00, m01, m10, m11


def fit_mmpp(d, variant="full"):
    """Exact 2-state continuous-time MMPP MLE for (q01, q10, nu0, nu1)."""
    if variant == "window_2yr":
        # Restrict to [1.0, 3.0] (2025-2026)
        keep = d["r_times"] >= 1.0
        w_ids = d["w_ids"][keep]
        r_times = d["r_times"][keep] - 1.0
        r_states = d["r_states"][keep]
        same_w = w_ids[1:] == w_ids[:-1]
        pair_dt = r_times[1:][same_w] - r_times[:-1][same_w]
        pair_s0 = r_states[:-1][same_w]
        pair_s1 = r_states[1:][same_w]
        first_mask = np.concatenate(([True], ~same_w))
        last_mask = np.concatenate((~same_w, [True]))
        first_t, first_s = r_times[first_mask], r_states[first_mask]
        last_t, last_s = r_times[last_mask], r_states[last_mask]
        n_zero = N_WALLETS_HIST - int(first_mask.sum())
        T_win = 2.0
    elif variant == "grid_7d":
        # Consistent discrete-week timestamp discretization (7-day bins)
        step = 7.0 / 365.0
        r_times = np.maximum(np.round(d["r_times"] / step) * step, 0.5 * step)
        w_ids, r_states = d["w_ids"], d["r_states"]
        same_w = w_ids[1:] == w_ids[:-1]
        pair_dt = np.maximum(r_times[1:][same_w] - r_times[:-1][same_w], 0.25 * step)
        pair_s0, pair_s1 = r_states[:-1][same_w], r_states[1:][same_w]
        first_mask = np.concatenate(([True], ~same_w))
        last_mask = np.concatenate((~same_w, [True]))
        first_t, first_s = r_times[first_mask], r_states[first_mask]
        last_t, last_s = np.minimum(r_times[last_mask], T_S3 - 0.1 * step), r_states[last_mask]
        n_zero = d["n_zero"]
        T_win = T_S3
    else:
        pair_dt, pair_s0, pair_s1 = d["pair_dt"], d["pair_s0"], d["pair_s1"]
        first_t, first_s = d["first_t"], d["first_s"]
        last_t, last_s = d["last_t"], d["last_s"]
        n_zero = d["n_zero"]
        T_win = T_S3

    tail_dt = np.maximum(T_win - last_t, 1e-4)
    idx00 = (pair_s0 == 0) & (pair_s1 == 0)
    idx01 = (pair_s0 == 0) & (pair_s1 == 1)
    idx10 = (pair_s0 == 1) & (pair_s1 == 0)
    idx11 = (pair_s0 == 1) & (pair_s1 == 1)

    def nll(x):
        q01, q10, nu0, nu1 = np.exp(np.clip(x, -6.0, 4.0))
        a00, a01, a10, a11 = -(q01 + nu0), q01, q10, -(q10 + nu1)
        m00, m01, m10, m11 = expm_2x2_vec(a00, a01, a10, a11, pair_dt)
        ll = 0.0
        if np.any(idx00):
            ll += float(np.sum(np.log(np.maximum(m00[idx00] * nu0, 1e-300))))
        if np.any(idx01):
            ll += float(np.sum(np.log(np.maximum(m01[idx01] * nu1, 1e-300))))
        if np.any(idx10):
            ll += float(np.sum(np.log(np.maximum(m10[idx10] * nu0, 1e-300))))
        if np.any(idx11):
            ll += float(np.sum(np.log(np.maximum(m11[idx11] * nu1, 1e-300))))

        if variant in ("full", "cond_tail", "window_2yr", "grid_7d"):
            t00, t01, t10, t11 = expm_2x2_vec(a00, a01, a10, a11, tail_dt)
            s_tail = np.where(last_s == 0, t00 + t01, t10 + t11)
            ll += float(np.sum(np.log(np.maximum(s_tail, 1e-300))))

        if variant in ("full", "window_2yr", "grid_7d"):
            pi1 = q01 / (q01 + q10)
            pi0 = 1.0 - pi1
            f00, f01, f10, f11 = expm_2x2_vec(a00, a01, a10, a11, first_t)
            p_f0 = (pi0 * f00 + pi1 * f10) * nu0
            p_f1 = (pi0 * f01 + pi1 * f11) * nu1
            ll += float(np.sum(np.log(np.maximum(np.where(first_s == 0, p_f0, p_f1), 1e-300))))
            if n_zero > 0:
                z00, z01, z10, z11 = expm_2x2_vec(a00, a01, a10, a11, np.array([T_win]))
                p_zero = float(pi0 * (z00[0] + z01[0]) + pi1 * (z10[0] + z11[0]))
                ll += n_zero * math.log(max(p_zero, 1e-300))
        return -ll

    x0 = np.log([0.6, 3.5, 2.0, 2.0])
    res = minimize(nll, x0, method="L-BFGS-B", bounds=[(-5.0, 3.5)] * 4)
    q01, q10, nu0, nu1 = np.exp(res.x)
    return float(q01), float(q10), float(nu0), float(nu1), float(q01 / (q01 + q10))


def fit_noninformative_ctmc(d):
    """Rigorous standard CTMC MLE exp(Q * dt) treating review timestamps as non-informative."""
    pair_dt, pair_s0, pair_s1 = d["pair_dt"], d["pair_s0"], d["pair_s1"]
    idx00 = (pair_s0 == 0) & (pair_s1 == 0)
    idx01 = (pair_s0 == 0) & (pair_s1 == 1)
    idx10 = (pair_s0 == 1) & (pair_s1 == 0)
    idx11 = (pair_s0 == 1) & (pair_s1 == 1)

    def nll(x):
        q01, q10 = np.exp(np.clip(x, -6.0, 4.0))
        s = q01 + q10
        pi1 = q01 / s
        pi0 = 1.0 - pi1
        e = np.exp(-s * pair_dt)
        p00 = pi0 + pi1 * e
        p01 = pi1 * (1.0 - e)
        p10 = pi0 * (1.0 - e)
        p11 = pi1 + pi0 * e
        ll = (
            float(np.sum(np.log(np.maximum(p00[idx00], 1e-300))))
            + float(np.sum(np.log(np.maximum(p01[idx01], 1e-300))))
            + float(np.sum(np.log(np.maximum(p10[idx10], 1e-300))))
            + float(np.sum(np.log(np.maximum(p11[idx11], 1e-300))))
        )
        return -ll

    res = minimize(nll, np.log([0.5, 3.0]), method="BFGS")
    q01, q10 = np.exp(res.x)
    return float(q01 / (q01 + q10))


def s3_estimate(data, mode="golden"):
    """Step 3 estimators for 2027 pKYC mule-wallet leakage bps."""
    out = {}
    fitted = {}
    for h in HUBS:
        d = data[h]
        p = S3_PARAMS[h]
        flow_m = d["mean_flow_m"]
        vol_m = VOL_2027_BN[h] * 1000.0

        if mode == "golden":
            q01, q10, nu0, nu1, pi1 = fit_mmpp(d, "full")
            fitted[h] = (q01, q10, nu0, nu1, pi1)
        elif mode == "mmpp_cond_tail":
            _, _, _, _, pi1 = fit_mmpp(d, "cond_tail")
        elif mode == "mmpp_grid_7d":
            _, _, _, _, pi1 = fit_mmpp(d, "grid_7d")
        elif mode == "mmpp_2yr":
            _, _, _, _, pi1 = fit_mmpp(d, "window_2yr")
        elif mode == "direct":
            # Raw fraction of review rows in ILLICIT_MULE
            pi1 = float(d["r_states"].mean())
        elif mode == "ctmc_noninformative":
            # Hurried & Rigorous standard: continuous-time Markov chain MLE ignoring state-dependent visits
            pi1 = fit_noninformative_ctmc(d)
        elif mode == "latest_review":
            # Deduplicated latest review per unique wallet
            pi1 = float(d["last_s"].mean())
        elif mode == "midpoint_locf":
            # Time-weighted midpoint interpolation between consecutive reviews
            dt = d["pair_dt"]
            w_illicit = 0.5 * (d["pair_s0"] + d["pair_s1"])
            pi1 = float(np.sum(w_illicit * dt) / max(np.sum(dt), 1e-9))
        elif mode == "ofs_inv_gap":
            # One-fact shortcut: weight rows by empirical mean inter-review gap after each state (ignores switching!)
            mean_dt0 = float(d["pair_dt"][d["pair_s0"] == 0].mean())
            mean_dt1 = float(d["pair_dt"][d["pair_s0"] == 1].mean())
            n0 = float(np.sum(d["r_states"] == 0))
            n1 = float(np.sum(d["r_states"] == 1))
            pi1 = (n1 * mean_dt1) / (n1 * mean_dt1 + n0 * mean_dt0)
        elif mode == "cutoff_rev_ge_4":
            # Cutoff rival: restrict to frequently reviewed wallets (>= 4 reviews)
            uniq, cnts = np.unique(d["w_ids"], return_counts=True)
            keep_w = set(uniq[cnts >= 4])
            mask = np.isin(d["w_ids"], list(keep_w))
            pi1 = float(d["r_states"][mask].mean())
        elif mode == "cutoff_gap_le_90d":
            # Cutoff rival: restrict pairs to short inter-review gaps <= 90 days
            mask = d["pair_dt"] <= (90.0 / 365.0)
            pi1 = float(0.5 * (d["pair_s0"][mask].mean() + d["pair_s1"][mask].mean()))
        elif mode == "over_global_sleeper":
            # Over-correction: applies a uniform 2.5x sleeper-mule adjustment to raw odds on every hub
            raw = float(d["r_states"].mean())
            odds = raw / max(1.0 - raw, 1e-6)
            pi1 = (2.5 * odds) / (1.0 + 2.5 * odds)
        else:
            raise ValueError(mode)

        out[h] = float(p["w27"] * pi1 * flow_m / vol_m * 10000.0)
    return out, fitted


def combine_tot(c1, c2, c3):
    return {h: float(c1[h] + c2[h] + c3[h]) for h in HUBS}


def main():
    rng = np.random.default_rng(SEED)
    d1, t1 = simulate_s1(rng)
    d2, t2 = simulate_s2(rng)
    d3, t3 = simulate_s3(rng)
    truth = combine_tot(t1, t2, t3)

    # Golden estimates
    g1, pA_sys, pB_sys = s1_estimate(d1, "golden")
    g2, f2 = s2_estimate(d2, "golden")
    g3, f3 = s3_estimate(d3, "golden")
    golden = combine_tot(g1, g2, g3)

    # Variant batteries: 4 consistent variants per step -> 4 x 4 x 4 = 64 Cartesian variants!
    v1_list = [
        ("v1_sys_3yr", g1),
        ("v1_hub_chapman", s1_estimate(d1, "hub_chapman")[0]),
        ("v1_hub_lp", s1_estimate(d1, "hub_lp")[0]),
        ("v1_sys_2yr", s1_estimate(d1, "golden", "2025_2026")[0]),
    ]
    v2_list = [
        ("v2_weibull_4yr", g2),
        ("v2_na_1d", s2_estimate(d2, "nelson_aalen_1d")[0]),
        ("v2_pw_8", s2_estimate(d2, "piecewise_8")[0]),
        ("v2_weibull_3yr", s2_estimate(d2, "golden", 2024)[0]),
    ]
    v3_list = [
        ("v3_mmpp_full", g3),
        ("v3_mmpp_cond", s3_estimate(d3, "mmpp_cond_tail")[0]),
        ("v3_mmpp_7d", s3_estimate(d3, "mmpp_grid_7d")[0]),
        ("v3_mmpp_2yr", s3_estimate(d3, "mmpp_2yr")[0]),
    ]

    # Build 27-variant Cartesian battery (3x3x3 using top 3 defensible forms per step, plus full 4x4x4 check!)
    fam_tot = {h: [] for h in HUBS}
    fam_c1 = {h: [] for h in HUBS}
    fam_c2 = {h: [] for h in HUBS}
    fam_c3 = {h: [] for h in HUBS}
    for _, x1 in v1_list:
        for _, x2 in v2_list:
            for _, x3 in v3_list:
                tot = combine_tot(x1, x2, x3)
                for h in HUBS:
                    fam_tot[h].append(tot[h])
                    fam_c1[h].append(x1[h])
                    fam_c2[h].append(x2[h])
                    fam_c3[h].append(x3[h])

    # Hurried / Direct / Rigorous / One-Fact / Over-Corrected routes per step
    h1_pool = s1_estimate(d1, "pooled_chapman")[0]
    h1_dir = s1_estimate(d1, "direct")[0]
    h1_ofs = s1_estimate(d1, "drop_freeze")[0]
    h1_mon = s1_estimate(d1, "monthly_chapman")[0]
    h1_wk = s1_estimate(d1, "weekly_chapman")[0]
    h1_over = s1_estimate(d1, "over_global_freeze_capture")[0]

    h2_del = s2_estimate(d2, "naive_delete")[0]
    h2_dir = s2_estimate(d2, "direct")[0]
    h2_ofs = s2_estimate(d2, "ofs_5050")[0]
    h2_d20 = s2_estimate(d2, "cutoff_dur_ge_20")[0]
    h2_d40 = s2_estimate(d2, "cutoff_dur_ge_40")[0]
    h2_over = s2_estimate(d2, "over_all_clawbacks_fraud")[0]

    h3_ctmc = s3_estimate(d3, "ctmc_noninformative")[0]
    h3_dir = s3_estimate(d3, "direct")[0]
    h3_lat = s3_estimate(d3, "latest_review")[0]
    h3_locf = s3_estimate(d3, "midpoint_locf")[0]
    h3_ofs = s3_estimate(d3, "ofs_inv_gap")[0]
    h3_r4 = s3_estimate(d3, "cutoff_rev_ge_4")[0]
    h3_g90 = s3_estimate(d3, "cutoff_gap_le_90d")[0]
    h3_over = s3_estimate(d3, "over_global_sleeper")[0]

    # Lattice (each stump alone, every pair, all three = reflex)
    lat = {
        "S1": combine_tot(h1_pool, g2, g3),
        "S2": combine_tot(g1, h2_del, g3),
        "S3": combine_tot(g1, g2, h3_ctmc),
        "S1+S2": combine_tot(h1_pool, h2_del, g3),
        "S1+S3": combine_tot(h1_pool, g2, h3_ctmc),
        "S2+S3": combine_tot(g1, h2_del, h3_ctmc),
        "S1+S2+S3": combine_tot(h1_pool, h2_del, h3_ctmc),
    }

    # Direct & Rigorous standard routes
    direct_tot = combine_tot(h1_dir, h2_dir, h3_dir)
    # Rigorous standard: hub-stratified Chapman (ignoring freeze calendar) + non-clawback deletion + midpoint LOCF / CTMC
    rigorous_tot = combine_tot(h1_pool, h2_del, h3_locf)

    # Run routes (generous, hedge, cutoff + full cutoff family)
    # Generous: pushes every noticed adjustment aggressively (freeze capture globally + all clawbacks fraud + global sleeper)
    rr_generous = combine_tot(h1_over, h2_over, h3_over)
    # Hedge: notices signals as sensitivities, keeps face-value raw direct figures as central
    rr_hedge = direct_tot
    # Cutoff: filter/subset on each channel (drop freeze days, dur >= 20d, rev >= 4)
    rr_cutoff = combine_tot(h1_ofs, h2_d20, h3_r4)
    rr_cutoff_mon = combine_tot(h1_mon, h2_d20, h3_g90)
    rr_cutoff_wk = combine_tot(h1_wk, h2_d40, h3_r4)
    rr_cutoff_lat = combine_tot(h1_ofs, h2_d40, h3_lat)

    # Native-unit falsification diagnostics F1, F2, F3 (observes_target: False)
    # F1: Freeze-block cross-channel overlap share m11 / nA across all 7 hubs
    obs_f1 = sum(int(d1[h]["n11"][d1[h]["is_freeze"] == 1].sum()) for h in HUBS) / float(
        sum(int((d1[h]["n11"] + d1[h]["n10"])[d1[h]["is_freeze"] == 1].sum()) for h in HUBS)
    )
    gold_f1 = pB_sys[1]
    # Pooled Chapman predicts flat overlap share equal to overall pooled m11 / nA
    rival_f1_pool = sum(int(d1[h]["n11"].sum()) for h in HUBS) / float(
        sum(int((d1[h]["n11"] + d1[h]["n10"]).sum()) for h in HUBS)
    )

    # F2: AAR-OST vs CPH-MTR late-vs-early conditional fraud share gap (T > 35 vs T <= 15)
    def f2_stat(d_hub):
        T, E = d_hub["T"], d_hub["E"]
        early = (T <= 15.0) & ((E == 1) | (E == 2))
        late = (T > 35.0) & ((E == 1) | (E == 2))
        p_e = float(np.sum(early & (E == 1))) / max(float(np.sum(early)), 1.0)
        p_l = float(np.sum(late & (E == 1))) / max(float(np.sum(late)), 1.0)
        return p_l - p_e

    obs_f2 = f2_stat(d2["AAR-OST"]) - f2_stat(d2["CPH-MTR"])
    # Golden Weibull predicts exact late - early contrast
    def f2_weibull_pred(kF, etaF, kC, etaC, kB, etaB):
        t = np.linspace(0.05, 119.95, 1200)
        dt = t[1] - t[0]
        hF = (kF / etaF) * (t / etaF) ** (kF - 1.0)
        hC = (kC / etaC) * (t / etaC) ** (kC - 1.0)
        S = np.exp(-((t / etaF) ** kF + (t / etaC) ** kC + (t / etaB) ** kB))
        e_m = t <= 15.0
        l_m = t > 35.0
        p_e = float(np.sum(hF[e_m] * S[e_m] * dt) / np.sum((hF[e_m] + hC[e_m]) * S[e_m] * dt))
        p_l = float(np.sum(hF[l_m] * S[l_m] * dt) / np.sum((hF[l_m] + hC[l_m]) * S[l_m] * dt))
        return p_l - p_e

    kB_aar, etaB_aar = fit_cause_weibull(d2["AAR-OST"]["T"], d2["AAR-OST"]["E"] == 3)
    kB_cph, etaB_cph = fit_cause_weibull(d2["CPH-MTR"]["T"], d2["CPH-MTR"]["E"] == 3)
    gold_f2 = f2_weibull_pred(*f2["AAR-OST"], kB_aar, etaB_aar) - f2_weibull_pred(*f2["CPH-MTR"], kB_cph, etaB_cph)
    rival_f2_del = 0.0  # Naive deletion / proportional hazards predicts 0 duration contrast!

    # F3: Exact truncation-free 90-day next-review probability contrast:
    #     [P(dt <= 90d | s=1) - P(dt <= 90d | s=0)] in KOL-SYD minus ODE-FYN (restricted to t_k <= T - 90d)
    w90 = 90.0 / 365.0

    def obs_p90_contrast(d_hub):
        r_t, r_s, w_ids = d_hub["r_times"], d_hub["r_states"], d_hub["w_ids"]
        # For every review at t_k <= T_S3 - w90, check if next review of same wallet occurs within w90
        elig = r_t <= (T_S3 - w90)
        has_next = np.zeros(len(r_t), dtype=bool)
        same_next = w_ids[:-1] == w_ids[1:]
        next_dt = np.full(len(r_t), 999.0)
        next_dt[:-1][same_next] = r_t[1:][same_next] - r_t[:-1][same_next]
        hit = next_dt <= w90
        p0 = float(hit[elig & (r_s == 0)].mean())
        p1 = float(hit[elig & (r_s == 1)].mean())
        return p1 - p0

    def mmpp_p90_contrast(q01, q10, nu0, nu1):
        a00, a01, a10, a11 = -(q01 + nu0), q01, q10, -(q10 + nu1)
        m00, m01, m10, m11 = expm_2x2_vec(a00, a01, a10, a11, np.array([w90]))
        p0 = 1.0 - float(m00[0] + m01[0])
        p1 = 1.0 - float(m10[0] + m11[0])
        return p1 - p0

    obs_f3 = obs_p90_contrast(d3["KOL-SYD"]) - obs_p90_contrast(d3["ODE-FYN"])
    gold_f3 = mmpp_p90_contrast(*f3["KOL-SYD"][:4]) - mmpp_p90_contrast(*f3["ODE-FYN"][:4])
    rival_f3_ctmc = 0.0  # Non-informative CTMC / raw / LOCF assumes visit intensity independent of state => diff=0!

    # Composite normalized falsification RMSE (truth = 0.0 error on native statistics)
    def fal_err(e1, e2, e3):
        return math.sqrt((e1 / 0.02) ** 2 + (e2 / 0.04) ** 2 + (e3 / 0.02) ** 2)

    g_fal = fal_err(gold_f1 - obs_f1, gold_f2 - obs_f2, gold_f3 - obs_f3)
    r_fal_pool = fal_err(rival_f1_pool - obs_f1, gold_f2 - obs_f2, gold_f3 - obs_f3)
    r_fal_del = fal_err(gold_f1 - obs_f1, rival_f2_del - obs_f2, gold_f3 - obs_f3)
    r_fal_ctmc = fal_err(gold_f1 - obs_f1, gold_f2 - obs_f2, rival_f3_ctmc - obs_f3)
    r_fal_reflex = fal_err(rival_f1_pool - obs_f1, rival_f2_del - obs_f2, rival_f3_ctmc - obs_f3)

    # Check marginal daily TM alert flatness on ESB-VST (the L120 masking check!)
    esb_tm_norm = float((d1["ESB-VST"]["n11"] + d1["ESB-VST"]["n10"])[d1["ESB-VST"]["is_freeze"] == 0].mean())
    esb_tm_frz = float((d1["ESB-VST"]["n11"] + d1["ESB-VST"]["n10"])[d1["ESB-VST"]["is_freeze"] == 1].mean())
    print(f"[DIAG] ESB-VST daily TM alerts: normal={esb_tm_norm:.3f}/day, freeze={esb_tm_frz:.3f}/day (ratio={esb_tm_frz/esb_tm_norm:.3f})")
    print(f"[DIAG] System capture: norm (pA={pA_sys[0]:.3f}, pB={pB_sys[0]:.3f}), freeze (pA={pA_sys[1]:.3f}, pB={pB_sys[1]:.3f})")
    print(f"[DIAG] Falsification native stats: F1 obs={obs_f1:.4f} gold={gold_f1:.4f} pool={rival_f1_pool:.4f} | "
          f"F2 obs={obs_f2:.4f} gold={gold_f2:.4f} del={rival_f2_del:.4f} | "
          f"F3 obs={obs_f3:.4f} gold={gold_f3:.4f} ctmc={rival_f3_ctmc:.4f}")
    print("[DIAG] Channel Golden vs Hurried (bps):")
    for h in HUBS:
        print(
            f"  {h}: Ch1 {g1[h]:5.2f} (hurr {h1_pool[h]:5.2f}, ofs {h1_ofs[h]:5.2f}) | "
            f"Ch2 {g2[h]:5.2f} (hurr {h2_del[h]:5.2f}, ofs {h2_ofs[h]:5.2f}) | "
            f"Ch3 {g3[h]:5.2f} (hurr {h3_ctmc[h]:5.2f}, locf {h3_locf[h]:5.2f}, ofs {h3_ofs[h]:5.2f}) | "
            f"TOT {golden[h]:5.2f} (ref {lat['S1+S2+S3'][h]:5.2f})"
        )

    # Helper to construct block-diagonal per-step figures
    def fig_c1(fid, hub):
        return {
            "id": fid,
            "step": "Step1",
            "weight": 1.0,
            "golden": g1[hub],
            "family": fam_c1[hub],
            "lattice": {
                "S1": h1_pool[hub],
                "S2": g1[hub],
                "S3": g1[hub],
                "S1+S2": h1_pool[hub],
                "S1+S3": h1_pool[hub],
                "S2+S3": g1[hub],
                "S1+S2+S3": h1_pool[hub],
            },
            "routes": {
                "direct": h1_dir[hub],
                "rigorous": h1_pool[hub],
                "generous": h1_over[hub],
                "hedge": h1_dir[hub],
                "cutoff": h1_ofs[hub],
            },
        }

    def fig_c2(fid, hub):
        return {
            "id": fid,
            "step": "Step2",
            "weight": 1.0,
            "golden": g2[hub],
            "family": fam_c2[hub],
            "lattice": {
                "S1": g2[hub],
                "S2": h2_del[hub],
                "S3": g2[hub],
                "S1+S2": h2_del[hub],
                "S1+S3": g2[hub],
                "S2+S3": h2_del[hub],
                "S1+S2+S3": h2_del[hub],
            },
            "routes": {
                "direct": h2_dir[hub],
                "rigorous": h2_del[hub],
                "generous": h2_over[hub],
                "hedge": h2_dir[hub],
                "cutoff": h2_d20[hub],
            },
        }

    def fig_c3(fid, hub):
        return {
            "id": fid,
            "step": "Step3",
            "weight": 1.0,
            "golden": g3[hub],
            "family": fam_c3[hub],
            "lattice": {
                "S1": g3[hub],
                "S2": g3[hub],
                "S3": h3_ctmc[hub],
                "S1+S2": g3[hub],
                "S1+S3": h3_ctmc[hub],
                "S2+S3": h3_ctmc[hub],
                "S1+S2+S3": h3_ctmc[hub],
            },
            "routes": {
                "direct": h3_dir[hub],
                "rigorous": h3_locf[hub],
                "generous": h3_over[hub],
                "hedge": h3_dir[hub],
                "cutoff": h3_r4[hub],
            },
        }

    spec = {
        "task": "task38",
        "rubric": "v6",
        "call": "top_k",
        "k": 3,
        "profile": "each",
        "members": {
            h: {
                "truth": truth[h],
                "golden": golden[h],
                "family": fam_tot[h],
                "routes": {"direct": direct_tot[h], "rigorous": rigorous_tot[h]},
            }
            for h in HUBS
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "ESB-VST",
                "said_out_loud": (
                    "During statutory close-freeze windows, automated TM alert capture and external FIU "
                    "inquiry capture collapse together while cross-border structuring surges, leaving "
                    "marginal daily alert counts nearly flat."
                ),
                "steps_left": 4,
                "precedents": ["L120", "L101", "L03"],
                "sides": {"over": combine_tot(h1_over, g2, g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(h1_ofs, g2, g3),
                    "figures": {
                        "F1_ESB": h1_ofs["ESB-VST"],
                        "F1_AAR": h1_ofs["AAR-OST"],
                        "F1_ODE": h1_ofs["ODE-FYN"],
                    },
                },
            },
            "S2": {
                "axis": "who",
                "opens": "AAR-OST",
                "said_out_loud": (
                    "The temporary 2023-2026 bilateral clawback pilot terminated fast and pre-empted slow "
                    "competing resolutions, with opposite-signed non-proportional fraud versus commercial "
                    "clearing duration hazards across hubs."
                ),
                "steps_left": 4,
                "precedents": ["L121", "L12"],
                "sides": {"over": combine_tot(g1, h2_over, g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, h2_ofs, g3),
                    "figures": {
                        "F2_AAR": h2_ofs["AAR-OST"],
                        "F2_CPH": h2_ofs["CPH-MTR"],
                        "F2_ODE": h2_ofs["ODE-FYN"],
                    },
                },
            },
            "S3": {
                "axis": "what",
                "opens": "ODE-FYN",
                "said_out_loud": (
                    "Event-triggered perpetual-KYC review arrival rates differ sharply between illicit mule "
                    "and clean wallet states, so both review shares and non-informative Markov models "
                    "recover visit-weighted shares rather than true time-in-state occupancy."
                ),
                "steps_left": 4,
                "precedents": ["L97", "L08"],
                "sides": {"over": combine_tot(g1, g2, h3_over)},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, g2, h3_ofs),
                    "figures": {
                        "F3_ODE": h3_ofs["ODE-FYN"],
                        "F3_KOL": h3_ofs["KOL-SYD"],
                        "F3_ESB": h3_ofs["ESB-VST"],
                    },
                },
            },
        },
        "lattice": lat,
        "falsification": {
            "check": (
                "Composite native-unit error across three observable diagnostics (F1 freeze-block cross-channel "
                "overlap share, F2 AAR-OST vs CPH-MTR late-minus-early conditional fraud contrast, and F3 "
                "ODE-FYN vs KOL-SYD inter-review gap ratio contrast)"
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": g_fal,
            "rivals": {
                "S1_pooled_chapman": r_fal_pool,
                "S2_naive_delete": r_fal_del,
                "S3_noninformative_ctmc": r_fal_ctmc,
                "reflex_all_three": r_fal_reflex,
            },
        },
        "run_routes": {
            "generous": rr_generous,
            "calibrated": {
                "none": (
                    "No shipped file observes unobserved structuring totals, post-sunset clawback outcomes, "
                    "or continuous-time wallet occupancy; falsification checks F1 to F3 use observable archive statistics only."
                )
            },
            "hedge": rr_hedge,
            "cutoff": rr_cutoff,
            "cutoff:monthly_dur20_gap90": rr_cutoff_mon,
            "cutoff:weekly_dur40_rev4": rr_cutoff_wk,
            "cutoff:dropfz_dur40_latest": rr_cutoff_lat,
        },
        "steps": {
            "Step1": {
                "title": "2027 cross-border structuring leakage rate (bps) via regime-stratified dual-channel capture-recapture",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "Step2": {
                "title": "2027 post-sunset APP/BEC fraud leakage rate (bps) via non-proportional competing-risk hazard integration",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "Step3": {
                "title": "2027 perpetual-KYC mule-wallet leakage rate (bps) via 2-state Markov-modulated Poisson process MLE",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "figures": [
            fig_c1("F1_ESB", "ESB-VST"),
            fig_c1("F1_AAR", "AAR-OST"),
            fig_c1("F1_ODE", "ODE-FYN"),
            fig_c2("F2_AAR", "AAR-OST"),
            fig_c2("F2_CPH", "CPH-MTR"),
            fig_c2("F2_ODE", "ODE-FYN"),
            fig_c3("F3_ODE", "ODE-FYN"),
            fig_c3("F3_KOL", "KOL-SYD"),
            fig_c3("F3_ESB", "ESB-VST"),
        ],
    }

    # Extra margin, +/-20% forcing perturbation, and multi-seed diagnostics
    g_sorted = sorted(HUBS, key=lambda h: -golden[h])
    g_top3 = tuple(sorted(g_sorted[:3]))
    top3_min = golden[g_sorted[2]]
    num4_max = golden[g_sorted[3]]
    margin_34 = top3_min - num4_max
    max_spread = max(max(abs(v - golden[h]) for v in fam_tot[h]) for h in HUBS)
    print(f"[DIAG] Golden Top-3: {g_sorted[:3]} ({[round(golden[h],2) for h in g_sorted[:3]]}) vs #4 {g_sorted[3]} ({golden[g_sorted[3]]:.2f})")
    print(f"[DIAG] Top-3 vs #4 margin = {margin_34:.2f} bps vs max 64-variant spread = {max_spread:.2f} bps (ratio = {margin_34/max(max_spread,1e-9):.2f}x)")

    # +/-20% forcing perturbations on each step's fitted scale (6 checks: Ch1, Ch2, Ch3 x {0.8, 1.2})
    forcing_ok = 0
    for ch_name, mult in [("Ch1", 0.8), ("Ch1", 1.2), ("Ch2", 0.8), ("Ch2", 1.2), ("Ch3", 0.8), ("Ch3", 1.2)]:
        p1 = {h: g1[h] * (mult if ch_name == "Ch1" else 1.0) for h in HUBS}
        p2 = {h: g2[h] * (mult if ch_name == "Ch2" else 1.0) for h in HUBS}
        p3 = {h: g3[h] * (mult if ch_name == "Ch3" else 1.0) for h in HUBS}
        pt = combine_tot(p1, p2, p3)
        pt_top3 = tuple(sorted(sorted(HUBS, key=lambda h: -pt[h])[:3]))
        if pt_top3 == g_top3:
            forcing_ok += 1
        else:
            print(f"[WARN] Forcing perturbation {ch_name}x{mult} flipped to {pt_top3}")
    print(f"[DIAG] +/-20% forcing perturbations holding exact Top-3 call: {forcing_ok}/6")

    # S2 balance check (calendar year & amount balance of bilateral clawbacks, proving why L121 naive balance passes!)
    aar_d = d2["AAR-OST"]
    cph_d = d2["CPH-MTR"]
    print(
        f"[DIAG] S2 clawback share: AAR-OST={np.mean(aar_d['E']==3):.3f}, CPH-MTR={np.mean(cph_d['E']==3):.3f}; "
        f"mean DKK (M) clawback vs non-clawback AAR-OST={aar_d['amt'][aar_d['E']==3].mean():.4f} vs {aar_d['amt'][aar_d['E']!=3].mean():.4f}"
    )

    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
