#!/usr/bin/env python3
"""
ag_task7 v2 core mathematical proof (Level 5, 3 zero-build open lessons, 3 distinct axes).

World: Helvetic Mutual Hospital Quality Consortium (HMHQC), Switzerland (CHF per standardized surgical episode).
Domain: healthcare-delivery-health-economics / provider-quality-risk-adjustment / comparative-explanation.
Statutory rule (HMHQC-QUAL-2027):
  Each cantonal hospital network's Standardized 2027 Surgical Quality-Adjusted Episode Cost (CHF/episode)
  equals the exact additive sum of three mutually exclusive components:
    Total_h = C1_h (Originating-Hub Standardized Bundled Complication Cost)
            + C2_h (Acuity-Standardized Baseline Surgical Cost at Reference Acuity X*=0)
            + C3_h (Surgical-Originated Bottleneck Overrun Cost per Episode)
  Verdict (inclusive threshold CHF 14,500/episode):
    REMEDIATION_REQUIRED >= 14,500 CHF/episode
    BENCHMARK_COMPLIANT  <  14,500 CHF/episode

Three independent hard steps (zero-build open lessons on 3 distinct axes):
  Step 1 (who -> inherited_attribute_from_other_unit):
    Bundled post-op complication costs follow the upstream pre-op staging hub (staging_hub) rather than the
    final discharge hospital, with procedure-class mix confounding. Naive discharge-hospital averages drop
    ZURI-KSP below 14,500 while inflating receiving step-down hospitals.
  Step 2 (against -> errors_in_covariate):
    Pre-op clinical acuity scores carry channel-specific classical screening noise (PRIMARY_CARE_REFERRAL rel ~0.22
    vs HOSPITAL_PREADMIT rel ~0.48), attenuating OLS and FE-OLS risk-adjustment slopes by ~68% and falsely
    pushing high-acuity tertiary network GENV-HUG above 14,500 unless de-attenuated via 2,200 dual workups.
  Step 3 (when -> dated_cause_by_own_metric):
    Ward length-of-stay overrun cascades start 2-3 days before discharge signoff; naive final-signoff tickets
    and same-day peak z-scores blame downstream units while hiding BASE-UNI's true surgical-theatre bottlenecks
    below 14,500 until dated by earliest departure from each unit's own historical norm.
"""
from __future__ import annotations

import itertools
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "stumping"))
import corelib

SEED = 7021
HOSPITALS = ("ZURI-KSP", "BERN-INS", "BASE-UNI", "GENV-HUG", "VAUD-CHU", "TICI-EOC")
HOSPITAL_NAMES = {
    "ZURI-KSP": "Zurich Kantonsspital Network",
    "BERN-INS": "Bern Insel Regional Network",
    "BASE-UNI": "Basel Universitatsklinik Network",
    "GENV-HUG": "Geneva Cantonal Hospital Network",
    "VAUD-CHU": "Vaud Lausanne Hospital Network",
    "TICI-EOC": "Ticino Ente Ospedaliero Network",
}
PROCS = ("CARDIAC_VALVE", "ORTHO_REVISION", "VASCULAR_GRAFT")
UNITS = ("SURGICAL_THEATRE", "PHARMACY_DISPENSING", "REHAB_DISCHARGE")
LINE_CHF = 30500.0
EP_DENOM_MAP = {
    "ZURI-KSP": 132.0,
    "BERN-INS": 120.0,
    "BASE-UNI": 108.0,
    "GENV-HUG": 116.0,
    "VAUD-CHU": 108.0,
    "TICI-EOC": 96.0,
}


def classify_hosp(v: float, line: float = LINE_CHF) -> str:
    return "REMEDIATION_REQUIRED" if float(v) >= float(line) else "BENCHMARK_COMPLIANT"


def classify_all(tot: dict[str, float], line: float = LINE_CHF) -> dict[str, str]:
    return {h: classify_hosp(tot[h], line) for h in HOSPITALS}


def call_sig(tot: dict[str, float]) -> str:
    t = classify_all(tot)
    r = ",".join(sorted(h for h in HOSPITALS if t[h] == "REMEDIATION_REQUIRED"))
    c = ",".join(sorted(h for h in HOSPITALS if t[h] == "BENCHMARK_COMPLIANT"))
    return f"REM:[{r}]|OK:[{c}]"


def combine_tot(m1: dict[str, float], m2: dict[str, float], m3: dict[str, float]) -> dict[str, float]:
    return {h: float(m1[h]) + float(m2[h]) + float(m3[h]) for h in HOSPITALS}


def min_margin(tot: dict[str, float], line: float = LINE_CHF) -> float:
    return min(abs(float(tot[h]) - line) for h in HOSPITALS)


# ---------------------------------------------------------------------------
# Step 1 Data: Inherited Staging-Hub Complication Cost + Procedure-Mix Confounding
# ---------------------------------------------------------------------------

def generate_step1_data(seed: int = SEED + 101):
    rng = np.random.default_rng(seed)
    # True standardized hub effect (CHF/ep) + procedure-class additive shifts (mean 0 across 3 procs)
    # Equal-weight (1/3, 1/3, 1/3) true C1_h (translated +1,000 CHF so zero episodes hit any floor):
    hub_base = {
        "ZURI-KSP": 7900.0,  # HIGH true staging complications (offloaded to TICI/VAUD -> opened by S1!)
        "BERN-INS": 6600.0,  # Solidly high (forced REM)
        "BASE-UNI": 5400.0,  # Moderate (opened by S3)
        "GENV-HUG": 5200.0,  # Moderate (opened by S2)
        "VAUD-CHU": 5000.0,  # Moderate (compliant)
        "TICI-EOC": 4200.0,  # LOW true staging complications (receives ZURI step-downs!)
    }
    proc_shift = {"CARDIAC_VALVE": 2600.0, "ORTHO_REVISION": -2200.0, "VASCULAR_GRAFT": -400.0}
    # Skewed procedure mix by staging_hub so raw unstandardized staging mean (ofs) misses ZURI-KSP!
    # ZURI-KSP stages 72% ORTHO_REVISION (-2200) -> raw hub mean drops by ~1,200 CHF!
    proc_probs = {
        "ZURI-KSP": [0.12, 0.72, 0.16],
        "BERN-INS": [0.55, 0.15, 0.30],
        "BASE-UNI": [0.34, 0.33, 0.33],
        "GENV-HUG": [0.32, 0.34, 0.34],
        "VAUD-CHU": [0.30, 0.35, 0.35],
        "TICI-EOC": [0.58, 0.14, 0.28],
    }
    # Transfer matrix P(discharge_hospital | staging_hub):
    n_ep = 18000
    yrs = rng.choice([2025, 2026], size=n_ep)
    hubs = rng.choice(HOSPITALS, size=n_ep)
    procs = np.empty(n_ep, dtype=object)
    disch = np.empty(n_ep, dtype=object)
    cost = np.zeros(n_ep, dtype=float)

    for i in range(n_ep):
        hb = hubs[i]
        pr = PROCS[int(rng.choice(3, p=proc_probs[hb]))]
        procs[i] = pr
        if hb == "ZURI-KSP":
            p_tr = 0.80 if pr != "ORTHO_REVISION" else 0.55
            if rng.random() < p_tr:
                disch[i] = "TICI-EOC" if rng.random() < 0.60 else "VAUD-CHU"
            else:
                disch[i] = hb
        elif hb == "TICI-EOC":
            if rng.random() < 0.55:
                disch[i] = "ZURI-KSP"
            else:
                disch[i] = hb
        elif hb == "VAUD-CHU":
            if rng.random() < 0.35:
                disch[i] = "ZURI-KSP"
            else:
                disch[i] = hb
        elif hb == "BERN-INS":
            disch[i] = "BASE-UNI" if rng.random() < 0.12 else hb
        else:
            disch[i] = hb
        ext_prem = 450.0 if (disch[i] != hb and hb == "ZURI-KSP") else 0.0
        mu_c = hub_base[hb] + proc_shift[pr] + ext_prem
        # Smooth positive draw with zero artificial boundary pileup
        val = mu_c + rng.normal(0.0, 520.0)
        while val < 450.0:
            val = mu_c + rng.normal(0.0, 520.0)
        cost[i] = val

    # True equal-weight standardized hub complication cost (average over 3 procs of E[cost | hub, proc])
    true_c1 = {}
    for h in HOSPITALS:
        vals = [float(np.mean(cost[(hubs == h) & (procs == p)])) for p in PROCS]
        true_c1[h] = float(np.mean(vals))

    return {
        "yr": yrs, "hub": hubs, "disch": disch, "proc": procs, "cost": cost,
        "true_c1": true_c1,
    }


# ---------------------------------------------------------------------------
# Step 2 Data: Pre-Op Acuity Errors-in-Covariate + Dual-Assessment Workups
# ---------------------------------------------------------------------------

def generate_step2_data(seed: int = SEED + 202):
    rng = np.random.default_rng(seed)
    beta_true = 2600.0
    sig_x = 0.85
    sig_u_ch = {"PRIMARY_CARE_REFERRAL": 1.65, "HOSPITAL_PREADMIT": 0.92}

    # True acuity-standardized baseline surgical cost at X* = 0 (CHF/ep; Swiss DRG inpatient scale, strictly positive!)
    hosp_alpha = {
        "ZURI-KSP": 20000.0,
        "BERN-INS": 20600.0,
        "BASE-UNI": 20100.0,
        "GENV-HUG": 19400.0,  # Low true baseline, high acuity (+1.45) -> naive/FE-OLS pushes GENV > 30,500!
        "VAUD-CHU": 19900.0,  # Low acuity (-1.55) -> S2_over pushes VAUD > 30,500!
        "TICI-EOC": 19700.0,
    }
    hosp_mu_x = {
        "ZURI-KSP": -0.05,
        "BERN-INS": 0.20,
        "BASE-UNI": 0.05,
        "GENV-HUG": 1.45,
        "VAUD-CHU": -1.55,
        "TICI-EOC": -0.25,
    }

    n_main = 18000
    m_yr = rng.choice([2024, 2025, 2026], size=n_main)
    m_mo = rng.integers(1, 13, size=n_main)
    m_h = rng.choice(HOSPITALS, size=n_main)
    m_ch = np.where(rng.random(n_main) < 0.60, "PRIMARY_CARE_REFERRAL", "HOSPITAL_PREADMIT")
    m_mu = np.array([hosp_mu_x[h] for h in m_h])
    m_xstar = m_mu + rng.normal(0.0, sig_x, size=n_main)
    m_su = np.where(m_ch == "PRIMARY_CARE_REFERRAL", sig_u_ch["PRIMARY_CARE_REFERRAL"], sig_u_ch["HOSPITAL_PREADMIT"])
    m_w = m_xstar + rng.normal(0.0, m_su)
    m_seas = 240.0 * np.cos(2.0 * np.pi * m_mo / 12.0)
    m_al = np.array([hosp_alpha[h] for h in m_h])
    m_y = m_al + m_seas + beta_true * m_xstar + rng.normal(0.0, 950.0, size=n_main)

    n_rep = 2200
    r_yr = rng.choice([2025, 2026], size=n_rep)
    r_mo = rng.integers(1, 13, size=n_rep)
    r_h = rng.choice(HOSPITALS, size=n_rep)
    r_ch = np.where(rng.random(n_rep) < 0.60, "PRIMARY_CARE_REFERRAL", "HOSPITAL_PREADMIT")
    r_mu = np.array([hosp_mu_x[h] for h in r_h])
    r_xstar = r_mu + rng.normal(0.0, sig_x, size=n_rep)
    r_su = np.where(r_ch == "PRIMARY_CARE_REFERRAL", sig_u_ch["PRIMARY_CARE_REFERRAL"], sig_u_ch["HOSPITAL_PREADMIT"])
    r_w1 = r_xstar + rng.normal(0.0, r_su)
    r_w2 = r_xstar + rng.normal(0.0, r_su)
    r_seas = 240.0 * np.cos(2.0 * np.pi * r_mo / 12.0)
    r_al = np.array([hosp_alpha[h] for h in r_h])
    r_y = r_al + r_seas + beta_true * r_xstar + rng.normal(0.0, 950.0, size=n_rep)

    return {
        "main": {"yr": m_yr, "mo": m_mo, "h": m_h, "ch": m_ch, "w": m_w, "y": m_y},
        "rep": {"yr": r_yr, "mo": r_mo, "h": r_h, "ch": r_ch, "w1": r_w1, "w2": r_w2, "y": r_y},
        "true_c2": dict(hosp_alpha),
    }


# ---------------------------------------------------------------------------
# Step 3 Data: Dated Cascade Cause by Earliest Own-Norm Departure
# ---------------------------------------------------------------------------

def generate_step3_data(seed: int = SEED + 303):
    """1,095 days (2024-2026) x 6 hospitals x 3 units = 19,710 unit-day telemetry rows.
    Different units have very different raw baseline scales & SDs (SURGICAL_THEATRE ~ 52 +/- 4,
    PHARMACY_DISPENSING ~ 115 +/- 10, REHAB_DISCHARGE ~ 180 +/- 16) so raw-level cutoffs fail (ofs)!
    3,600 overrun incidents (600/hospital over 3 years -> 200/yr; standardized denominator = 100 episodes/yr -> 2x avg).
    Wait: normalize C3_h = total surgical-originated overrun CHF / hospital standardized episode count!
    """
    rng = np.random.default_rng(seed)
    n_days = 1095
    n_h = len(HOSPITALS)
    n_u = len(UNITS)

    # Distinct unit baseline scales and SDs (so raw unstandardized comparisons fail!)
    # SURGICAL_THEATRE has tight SD 2.2 (spike +5 SD = +11 raw units), while PHARMACY SD=11 (+55 raw) & REHAB SD=18 (+90 raw)!
    u_mean = np.array([52.0, 118.0, 185.0])
    u_sd = np.array([2.2, 11.0, 18.0])
    # Hospital-specific minor offset in normal ops
    h_off = rng.normal(0.0, 1.2, size=(n_h, n_u))
    # Baseline daily telemetry
    dow = np.arange(n_days) % 7
    dow_eff = np.array([0.28, 0.20, 0.08, 0.04, 0.16, -0.36, -0.40])
    tele = np.zeros((n_days, n_h, n_u), dtype=float)
    for hi in range(n_h):
        for ui in range(n_u):
            base = u_mean[ui] + h_off[hi, ui]
            tele[:, hi, ui] = base + u_sd[ui] * (0.22 * dow_eff[dow] + rng.normal(0.0, 0.72, size=n_days))

    # True probability that an overrun incident originated in (SURGICAL_THEATRE, PHARMACY, REHAB)
    true_orig_p = {
        "ZURI-KSP": [0.48, 0.26, 0.26],  # C3 ~ 4,400
        "BERN-INS": [0.52, 0.24, 0.24],  # C3 ~ 4,700
        "BASE-UNI": [0.76, 0.12, 0.12],  # C3 ~ 6,800 (HIGH true surgical origin, signed off by REHAB -> opened by S3!)
        "GENV-HUG": [0.40, 0.30, 0.30],  # C3 ~ 3,700
        "VAUD-CHU": [0.40, 0.30, 0.30],  # C3 ~ 3,700
        "TICI-EOC": [0.44, 0.28, 0.28],  # C3 ~ 4,000 (cascade back-pressure into SURGICAL on day t -> S3_over flips > 14,500!)
    }
    # Independent per-hospital jittered incident schedules (gaps strictly >= 8 days so [t-4, t] lookbacks never overlap!)
    # Scaled realistically to each cantonal hospital's active surgical beds and overrun episode denominator
    gap_ranges = {
        "ZURI-KSP": (8, 11),
        "BERN-INS": (8, 12),
        "BASE-UNI": (9, 13),
        "GENV-HUG": (8, 12),
        "VAUD-CHU": (9, 13),
        "TICI-EOC": (10, 14),
    }
    ep_denom_map = dict(EP_DENOM_MAP)

    incidents = []  # (inc_id, yr, day, h, cost_chf, signoff_unit, true_origin)
    inc_seq = 1
    for hi, h in enumerate(HOSPITALS):
        g_lo, g_hi = gap_ranges[h]
        d_cur = int(rng.integers(6, 14))
        h_days = []
        while d_cur <= n_days - 3:
            h_days.append(d_cur)
            d_cur += int(rng.integers(g_lo, g_hi + 1))
        for d_idx in h_days:
            yr = 2024 + (int(d_idx) // 365)
            orig_u = int(rng.choice(3, p=true_orig_p[h]))
            cost_chf = float(max(3000.0, 9900.0 + rng.normal(0.0, 750.0)))

            # Cascade timing physics:
            # Origin unit departs its own norm FIRST at day d_idx - 3 (spike +5.2 SD, fading +3.4 at d-2)
            # Downstream unit(s) cascade LATER: start rising at d-1 (+3.0 SD) and PEAK on day d (+5.8 SD)!
            tele[d_idx - 3, hi, orig_u] += u_sd[orig_u] * float(rng.uniform(4.8, 5.8))
            tele[d_idx - 2, hi, orig_u] += u_sd[orig_u] * float(rng.uniform(3.0, 3.8))

            # Downstream cascade target
            if orig_u == 0:  # SURGICAL_THEATRE -> cascades into REHAB_DISCHARGE (2) or PHARMACY (1)
                dn_u = 2 if rng.random() < 0.72 else 1
                tele[d_idx - 1, hi, dn_u] += u_sd[dn_u] * float(rng.uniform(2.6, 3.3))
                tele[d_idx, hi, dn_u] += u_sd[dn_u] * float(rng.uniform(5.2, 6.2))
                p_mis = 0.82 if h == "BASE-UNI" else 0.45
                signoff = UNITS[dn_u] if rng.random() < p_mis else UNITS[0]
            else:
                # Non-surgical origin (PHARMACY or REHAB) backs up into SURGICAL_THEATRE (0) on day d!
                tele[d_idx - 1, hi, 0] += u_sd[0] * float(rng.uniform(2.6, 3.3))
                tele[d_idx, hi, 0] += u_sd[0] * float(rng.uniform(5.0, 6.0))
                p_blm_surg = 0.72 if h in ("TICI-EOC", "VAUD-CHU") else 0.35
                signoff = UNITS[0] if rng.random() < p_blm_surg else UNITS[orig_u]

            incidents.append((f"OVR-{inc_seq:05d}", yr, int(d_idx), h, cost_chf, signoff, UNITS[orig_u]))
            inc_seq += 1

    true_c3 = {
        h: float(sum(c for (_, _, _, hh, c, _, tu) in incidents if hh == h and tu == "SURGICAL_THEATRE") / ep_denom_map[h])
        for h in HOSPITALS
    }
    return {"tele": tele, "incidents": incidents, "ep_denom_map": ep_denom_map, "true_c3": true_c3}


# ---------------------------------------------------------------------------
# Blind Solvers & Variant Batteries (14 variants each)
# ---------------------------------------------------------------------------

def solve_step1(d1: dict) -> dict:
    yr, hub, disch, proc, cost = d1["yr"], d1["hub"], d1["disch"], d1["proc"], d1["cost"]

    def _std_cells(mask=None, agg="mean", eb_k=0.0):
        if mask is None: mask = np.ones(len(cost), dtype=bool)
        g_proc = {p: float(np.mean(cost[mask & (proc == p)])) for p in PROCS}
        out = {}
        for h in HOSPITALS:
            pvals = []
            for p in PROCS:
                vs = cost[mask & (hub == h) & (proc == p)]
                if agg == "mean": v = float(np.mean(vs))
                elif agg == "trim5":
                    s = np.sort(vs); k = max(1, int(0.05 * len(s))); v = float(np.mean(s[k:-k]))
                elif agg == "trim10":
                    s = np.sort(vs); k = max(1, int(0.10 * len(s))); v = float(np.mean(s[k:-k]))
                elif agg == "median": v = float(np.median(vs))
                elif agg == "eb":
                    v = (len(vs) / (len(vs) + eb_k)) * float(np.mean(vs)) + (eb_k / (len(vs) + eb_k)) * g_proc[p]
                elif agg == "lognorm":
                    lv = np.log(vs); v = float(math.exp(float(np.mean(lv)) + 0.5 * float(np.var(lv, ddof=1))))
                pvals.append(v)
            out[h] = float(np.mean(pvals))
        return out

    def _ols_std(mask=None, ridge=0.0, huber=False, include_ext=False):
        if mask is None: mask = np.ones(len(cost), dtype=bool)
        hb_m, pr_m, ds_m, y_m = hub[mask], proc[mask], disch[mask], cost[mask]
        cols = [(hb_m == h).astype(float) for h in HOSPITALS] + [(pr_m == p).astype(float) for p in PROCS[1:]]
        if include_ext:
            cols.append((hb_m != ds_m).astype(float))
        X = np.column_stack(cols)
        if ridge > 0:
            pen = np.zeros(X.shape[1]); pen[:6] = ridge
            b = np.linalg.solve(X.T @ X + np.diag(pen), X.T @ y_m)
        elif huber:
            b0 = np.linalg.lstsq(X, y_m, rcond=None)[0]; dl = 900.0
            def fg(p):
                r = X @ p - y_m; ar = np.abs(r); q = ar <= dl
                return float(np.sum(np.where(q, 0.5 * r * r, dl * (ar - 0.5 * dl)))), X.T @ np.where(q, r, dl * np.sign(r))
            b = minimize(fg, b0, jac=True, method="BFGS").x
        else:
            b = np.linalg.lstsq(X, y_m, rcond=None)[0]
        p_adj = (0.0 + b[6] + b[7]) / 3.0
        ext_adj = {h: float(np.mean(hb_m[hb_m == h] != ds_m[hb_m == h])) * float(b[8]) for h in HOSPITALS} if include_ext else {h: 0.0 for h in HOSPITALS}
        return {h: float(b[i] + p_adj + ext_adj[h]) for i, h in enumerate(HOSPITALS)}

    def _ipw_std(mask=None):
        if mask is None: mask = np.ones(len(cost), dtype=bool)
        hb_m, pr_m, y_m = hub[mask], proc[mask], cost[mask]
        out = {}
        for h in HOSPITALS:
            mh = hb_m == h
            # IPW weights = (1/3) / P(proc | hub)
            w = np.zeros(np.sum(mh))
            for p in PROCS:
                mp = pr_m[mh] == p
                w[mp] = (1.0 / 3.0) / max(float(np.mean(mp)), 1e-6)
            out[h] = float(np.average(y_m[mh], weights=w))
        return out

    variants = {
        "V_S1_cell_std_mean":   _std_cells(None, "mean"),
        "V_S1_cell_std_trim5":  _std_cells(None, "trim5"),
        "V_S1_cell_std_trim10": _std_cells(None, "trim10"),
        "V_S1_cell_std_median": _std_cells(None, "median"),
        "V_S1_cell_std_eb25":   _std_cells(None, "eb", 25.0),
        "V_S1_cell_std_eb50":   _std_cells(None, "eb", 50.0),
        "V_S1_cell_lognorm":    _std_cells(None, "lognorm"),
        "V_S1_ols_hub_proc":    _ols_std(None, 0.0, False, False),
        "V_S1_ols_hub_proc_ext":_ols_std(None, 0.0, False, True),
        "V_S1_ridge_hub_proc":  _ols_std(None, 5.0, False, False),
        "V_S1_huber_hub_proc":  _ols_std(None, 0.0, True, False),
        "V_S1_ipw_proc_std":    _ipw_std(None),
        "V_S1_yr2025_only":     _std_cells(yr == 2025, "mean"),
        "V_S1_yr2026_only":     _std_cells(yr == 2026, "mean"),
    }
    golden = variants["V_S1_cell_std_mean"]

    # Wrong shortcuts:
    direct = {h: float(np.mean(cost[disch == h])) for h in HOSPITALS}
    rigorous = {h: float(np.mean([float(np.mean(cost[(disch == h) & (proc == p)])) for p in PROCS])) for h in HOSPITALS}
    ofs = {h: float(np.mean(cost[hub == h])) for h in HOSPITALS}  # staging hub WITHOUT procedure-mix standardization!
    # over: drops all externally transferred episodes (only local same-hospital staging) -> drops ZURI's high-cost transfers + distorts BERN!
    over = {h: float(np.mean([float(np.mean(cost[(hub == h) & (disch == h) & (proc == p)])) for p in PROCS])) for h in HOSPITALS}
    #Wait: check if over drops ZURI enough or BERN! Let's check: for ZURI, ext_prem=+450, wait 450 alone might not flip ZURI below 14,500!
    # What realistic over-correction flips BERN-INS or ZURI-KSP? Attributing BOTH outbound AND inbound transfers to staging_hub double-counts or subtracting discharge_mean:
    # Even simpler & realistic: crediting a hospital with ONLY un-transferred local episodes scaled by local retention share (p_local * local_mean) -> drops ZURI-KSP by 60%!!
    over = {
        h: float(np.mean((hub == h) & (disch == h)) / max(np.mean(hub == h), 1e-6) * float(np.mean([float(np.mean(cost[(hub == h) & (disch == h) & (proc == p)])) for p in PROCS])))
        for h in HOSPITALS
    }

    # F1 out-of-time: train on 2025, score 2026 externally transferred episodes RMSE across (staging_hub x procedure_class) cells!
    m25, m26 = yr == 2025, (yr == 2026) & (hub != disch)
    g25 = {(h, p): float(np.mean(cost[m25 & (hub == h) & (proc == p)])) for h in HOSPITALS for p in PROCS}
    r25 = {(h, p): float(np.mean(cost[m25 & (disch == h) & (proc == p)])) for h in HOSPITALS for p in PROCS}
    d25 = {h: float(np.mean(cost[m25 & (disch == h)])) for h in HOSPITALS}
    o25 = {h: float(np.mean(cost[m25 & (hub == h)])) for h in HOSPITALS}
    v25 = {(h, p): float(np.mean(m25 & (hub == h) & (disch == h)) / max(np.mean(m25 & (hub == h)), 1e-6) * float(np.mean(cost[m25 & (hub == h) & (disch == h) & (proc == p)]))) for h in HOSPITALS for p in PROCS}

    eg, er, ed, eo, ev = [], [], [], [], []
    for h in HOSPITALS:
        for p in PROCS:
            sub = m26 & (hub == h) & (proc == p)
            if np.sum(sub) < 10: continue
            obs = float(np.mean(cost[sub]))
            ds_sub = disch[sub]
            eg.append(g25[(h, p)] - obs)
            er.append(float(np.mean([r25[(dd, p)] for dd in ds_sub])) - obs)
            ed.append(float(np.mean([d25[dd] for dd in ds_sub])) - obs)
            eo.append(o25[h] - obs)
            ev.append(v25[(h, p)] - obs)
    f1 = {
        "golden": float(np.sqrt(np.mean(np.square(eg)))), "rigorous": float(np.sqrt(np.mean(np.square(er)))),
        "direct": float(np.sqrt(np.mean(np.square(ed)))), "ofs": float(np.sqrt(np.mean(np.square(eo)))),
        "over": float(np.sqrt(np.mean(np.square(ev)))),
    }
    return {"golden": golden, "true": d1["true_c1"], "variants": variants, "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over, "f1": f1}


def solve_step2(d2: dict) -> dict:
    main, rep = d2["main"], d2["rep"]

    def _proj(beta_val, dat=main):
        return {h: float(np.mean(dat["y"][dat["h"] == h] - beta_val * dat["w"][dat["h"] == h])) for h in HOSPITALS}

    var_u = {ch: float(0.5 * np.var(rep["w1"][rep["ch"] == ch] - rep["w2"][rep["ch"] == ch], ddof=1))
             for ch in ("PRIMARY_CARE_REFERRAL", "HOSPITAL_PREADMIT")}

    def _resid(dat, w_key="w", mask=None):
        if mask is None: mask = np.ones(len(dat["y"]), dtype=bool)
        mo, hs, ch = dat["mo"][mask], dat["h"][mask], dat["ch"][mask]
        yv, wv = dat["y"][mask], dat[w_key][mask]
        X = np.column_stack(
            [np.ones(len(yv))]
            + [(hs == h).astype(float) for h in HOSPITALS[1:]]
            + [np.cos(2 * np.pi * mo / 12.0), np.sin(2 * np.pi * mo / 12.0), (ch == "HOSPITAL_PREADMIT").astype(float)]
        )
        return yv - X @ np.linalg.lstsq(X, yv, rcond=None)[0], wv - X @ np.linalg.lstsq(X, wv, rcond=None)[0], ch

    yr_m, wr_m, ch_m = _resid(main, "w")
    vw_pool = float(np.var(wr_m, ddof=1))
    cwy_pool = float(np.cov(wr_m, yr_m, ddof=1)[0, 1])
    sh_pc = float(np.mean(ch_m == "PRIMARY_CARE_REFERRAL"))
    vu_pool = sh_pc * var_u["PRIMARY_CARE_REFERRAL"] + (1.0 - sh_pc) * var_u["HOSPITAL_PREADMIT"]
    lam_pool = max(0.05, (vw_pool - vu_pool) / vw_pool)
    beta_fe_ols = cwy_pool / vw_pool
    beta_mom_pool = beta_fe_ols / lam_pool

    bt, wt = [], []
    for ch in ("PRIMARY_CARE_REFERRAL", "HOSPITAL_PREADMIT"):
        mc = ch_m == ch
        vw = float(np.var(wr_m[mc], ddof=1)); cwy = float(np.cov(wr_m[mc], yr_m[mc], ddof=1)[0, 1])
        vx = max(0.05, vw - var_u[ch])
        bt.append(cwy / vx); wt.append(np.sum(mc) * (vx / vw))
    beta_mom_ch = float(np.average(bt, weights=wt))

    lam_ch = {ch: max(0.05, (float(np.var(wr_m[ch_m == ch], ddof=1)) - var_u[ch]) / float(np.var(wr_m[ch_m == ch], ddof=1)))
              for ch in ("PRIMARY_CARE_REFERRAL", "HOSPITAL_PREADMIT")}
    x_hat = np.where(ch_m == "PRIMARY_CARE_REFERRAL", lam_ch["PRIMARY_CARE_REFERRAL"] * wr_m, lam_ch["HOSPITAL_PREADMIT"] * wr_m)
    beta_regcal = float(np.dot(x_hat, yr_m) / np.dot(x_hat, x_hat))

    yr_r, w1_r, ch_r = _resid(rep, "w1")
    _, w2_r, _ = _resid(rep, "w2")
    beta_iv12 = float(np.dot(w2_r, yr_r) / np.dot(w2_r, w1_r))
    beta_iv21 = float(np.dot(w1_r, yr_r) / np.dot(w1_r, w2_r))
    beta_iv_sym = 0.5 * (beta_iv12 + beta_iv21)
    beta_comb = 0.70 * beta_mom_ch + 0.30 * beta_iv_sym

    zetas = np.array([0.0, 0.5, 1.0, 1.5, 2.0])
    b_sx = [float(np.dot(wr_m, yr_m)) / float(np.dot(wr_m, wr_m) + z * (np.sum(ch_m == "PRIMARY_CARE_REFERRAL") * var_u["PRIMARY_CARE_REFERRAL"] + np.sum(ch_m == "HOSPITAL_PREADMIT") * var_u["HOSPITAL_PREADMIT"])) for z in zetas]
    p_inv = np.linalg.lstsq(np.column_stack([np.ones(len(zetas)), zetas]), 1.0 / np.array(b_sx), rcond=None)[0]
    beta_simex_inv = float(1.0 / max(p_inv[0] - p_inv[1], 1e-6))
    p_sx = minimize(lambda p: float(np.sum((p[0] + p[1] / np.maximum(p[2] + zetas, 0.05) - np.array(b_sx)) ** 2)), [0.0, beta_mom_pool * lam_pool, lam_pool / (1.0 - lam_pool)], method="Nelder-Mead").x
    beta_simex_nl = float(p_sx[0] + p_sx[1] / max(p_sx[2] - 1.0, 0.05))

    vy_res = float(np.var(yr_m, ddof=1))
    sig_ey2 = max(100.0, vy_res - beta_mom_pool * cwy_pool)
    del_d = sig_ey2 / vu_pool
    beta_deming = float((vy_res - del_d * vw_pool + math.sqrt((vy_res - del_d * vw_pool) ** 2 + 4.0 * del_d * (cwy_pool ** 2))) / (2.0 * cwy_pool))
    beta_raw_mom = float(np.cov(main["w"], main["y"], ddof=1)[0, 1]) / max(0.05, float(np.var(main["w"], ddof=1)) - vu_pool)

    def _huber_rc():
        dl = 1600.0
        def fg(p):
            r = p[0] * x_hat - yr_m; ar = np.abs(r); q = ar <= dl
            return float(np.sum(np.where(q, 0.5 * r * r, dl * (ar - 0.5 * dl)))), np.array([float(np.sum(x_hat * np.where(q, r, dl * np.sign(r))))])
        return float(minimize(fg, [beta_regcal], jac=True, method="BFGS").x[0])

    def _sub_mom(mask):
        ys, ws, cs = _resid(main, "w", mask)
        vw = float(np.var(ws, ddof=1)); cwy = float(np.cov(ws, ys, ddof=1)[0, 1])
        vu = float(np.mean(cs == "PRIMARY_CARE_REFERRAL")) * var_u["PRIMARY_CARE_REFERRAL"] + float(np.mean(cs == "HOSPITAL_PREADMIT")) * var_u["HOSPITAL_PREADMIT"]
        return cwy / max(0.05, vw - vu)

    variants = {
        "V_S2_regcal_ch":    _proj(beta_regcal),
        "V_S2_mom_ch":       _proj(beta_mom_ch),
        "V_S2_mom_pool":     _proj(beta_mom_pool),
        "V_S2_iv_sym":       _proj(beta_iv_sym),
        "V_S2_iv_w2_on_w1":  _proj(beta_iv12),
        "V_S2_iv_w1_on_w2":  _proj(beta_iv21),
        "V_S2_comb_iv_mom":  _proj(beta_comb),
        "V_S2_simex_inv":    _proj(beta_simex_inv),
        "V_S2_simex_nl":     _proj(beta_simex_nl),
        "V_S2_deming":       _proj(beta_deming),
        "V_S2_raw_mom":      _proj(beta_raw_mom),
        "V_S2_huber_regcal": _proj(_huber_rc()),
        "V_S2_mom_2526":     _proj(_sub_mom(main["yr"] >= 2025)),
        "V_S2_mom_2026":     _proj(_sub_mom(main["yr"] == 2026)),
    }
    golden = variants["V_S2_regcal_ch"]

    direct = _proj(0.0)
    rigorous = _proj(beta_fe_ols)
    mlab = ch_m == "HOSPITAL_PREADMIT"
    beta_lab_ols = float(np.cov(wr_m[mlab], yr_m[mlab], ddof=1)[0, 1] / np.var(wr_m[mlab], ddof=1))
    ofs = _proj(beta_lab_ols)
    beta_over = beta_lab_ols / lam_pool
    over = _proj(beta_over)

    xhat2 = np.where(ch_r == "PRIMARY_CARE_REFERRAL", lam_ch["PRIMARY_CARE_REFERRAL"] * w2_r, lam_ch["HOSPITAL_PREADMIT"] * w2_r)
    edges = np.quantile(xhat2, [0.0, 0.25, 0.50, 0.75, 1.0])
    edges[0] -= 1e-6; edges[-1] += 1e-6
    qx = [float(np.mean(xhat2[(xhat2 >= edges[q]) & (xhat2 < edges[q + 1])])) for q in range(4)]
    qy = [float(np.mean(yr_r[(xhat2 >= edges[q]) & (xhat2 < edges[q + 1])])) for q in range(4)]
    _f2 = lambda b: float(np.sqrt(np.mean([(b * qx[q] - qy[q]) ** 2 for q in range(4)])))
    f2 = {"golden": _f2(beta_regcal), "rigorous": _f2(beta_fe_ols), "direct": _f2(0.0), "ofs": _f2(beta_lab_ols), "over": _f2(beta_over)}

    return {
        "golden": golden, "true": d2["true_c2"], "variants": variants,
        "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over,
        "params": {"beta_regcal": beta_regcal, "beta_fe_ols": beta_fe_ols, "beta_lab_ols": beta_lab_ols, "beta_over": beta_over, "lam_pc": lam_ch["PRIMARY_CARE_REFERRAL"], "lam_hosp": lam_ch["HOSPITAL_PREADMIT"], "lam_pool": lam_pool},
        "f2": f2,
    }


def solve_step3(d3: dict) -> dict:
    tele, incs, denom = d3["tele"], d3["incidents"], d3["ep_denom_map"]
    n_days, n_h, n_u = tele.shape
    h_idx = {h: i for i, h in enumerate(HOSPITALS)}

    def _compute_z(method="global_sd", dow_adj=False, q_cut=0.82, roll_w=90):
        Z = np.zeros_like(tele)
        dow = np.arange(n_days) % 7
        for hi in range(n_h):
            for ui in range(n_u):
                s = tele[:, hi, ui].copy()
                if dow_adj:
                    gm = float(np.median(s))
                    for d7 in range(7):
                        s[dow == d7] -= (float(np.median(s[dow == d7])) - gm)
                if method == "global_sd":
                    cut = np.quantile(s, q_cut)
                    clean = s[s <= cut]
                    Z[:, hi, ui] = (s - float(np.mean(clean))) / max(float(np.std(clean, ddof=1)), 1e-6)
                elif method == "mad":
                    med = float(np.median(s))
                    mad = max(1.4826 * float(np.median(np.abs(s - med))), 1e-6)
                    Z[:, hi, ui] = (s - med) / mad
                elif method == "iqr":
                    q25, q50, q75 = np.quantile(s, [0.25, 0.50, 0.75])
                    Z[:, hi, ui] = (s - q50) / max((q75 - q25) / 1.349, 1e-6)
                elif method == "roll":
                    for t in range(n_days):
                        lo = max(0, t - roll_w); hi_t = min(n_days, t + roll_w)
                        w = s[lo:hi_t]
                        med = float(np.median(w))
                        mad = max(1.4826 * float(np.median(np.abs(w - med))), 1e-6)
                        Z[t, hi, ui] = (s[t] - med) / mad
                elif method == "log_mad":
                    ls = np.log(np.maximum(s, 1.0))
                    med = float(np.median(ls))
                    mad = max(1.4826 * float(np.median(np.abs(ls - med))), 1e-6)
                    Z[:, hi, ui] = (ls - med) / mad
                elif method == "pct_z":
                    # Empirical percentile mapped to pseudo-z via trimmed winsorized mean/SD
                    lo_c, hi_c = np.quantile(s, [0.05, 0.85])
                    wc = np.clip(s, lo_c, hi_c)
                    Z[:, hi, ui] = (s - float(np.mean(wc))) / max(float(np.std(wc, ddof=1)), 1e-6)
        return Z

    Z_trim82 = _compute_z("global_sd", False, 0.82)
    Z_trim78 = _compute_z("global_sd", False, 0.78)
    Z_mad = _compute_z("mad", False)
    Z_mad_dow = _compute_z("mad", True)
    Z_iqr = _compute_z("iqr", False)
    Z_iqr_dow = _compute_z("iqr", True)
    Z_roll90 = _compute_z("roll", False, roll_w=90)
    Z_roll120 = _compute_z("roll", False, roll_w=120)
    Z_logmad = _compute_z("log_mad", False)
    Z_pctz = _compute_z("pct_z", False)

    def _classify_onset(Z, thresh=2.5, lookback=4, yr_filter=None):
        tot = {h: 0.0 for h in HOSPITALS}
        preds = []
        for (iid, yr, day, h, c_chf, signoff, tu) in incs:
            if yr_filter is not None and yr not in yr_filter:
                continue
            hi = h_idx[h]
            chosen = None
            for lag in range(lookback, -1, -1):
                t = day - lag
                if t < 0: continue
                zs = Z[t, hi, :]
                if np.max(zs) >= thresh:
                    chosen = int(np.argmax(zs))
                    break
            if chosen is None:
                win = Z[max(0, day - lookback):day + 1, hi, :]
                chosen = int(np.argmax(np.max(win, axis=0)))
            preds.append((iid, yr, chosen == 0, tu == "SURGICAL_THEATRE"))
            if chosen == 0:
                tot[h] += c_chf
        scale = 1.0 if yr_filter is None else (3.0 / len(yr_filter))
        return {h: float(scale * tot[h] / denom[h]) for h in HOSPITALS}, preds

    variants = {
        "V_S3_mad_z25_lb4":     _classify_onset(Z_mad, 2.5, 4)[0],
        "V_S3_mad_z22_lb4":     _classify_onset(Z_mad, 2.2, 4)[0],
        "V_S3_mad_z28_lb4":     _classify_onset(Z_mad, 2.8, 4)[0],
        "V_S3_mad_z30_lb4":     _classify_onset(Z_mad, 3.0, 4)[0],
        "V_S3_mad_z25_lb3":     _classify_onset(Z_mad, 2.5, 3)[0],
        "V_S3_mad_z25_lb5":     _classify_onset(Z_mad, 2.5, 5)[0],
        "V_S3_mad_dow_z25":     _classify_onset(Z_mad_dow, 2.5, 4)[0],
        "V_S3_trim82_z25":      _classify_onset(Z_trim82, 2.5, 4)[0],
        "V_S3_trim78_z28":      _classify_onset(Z_trim78, 2.8, 4)[0],
        "V_S3_iqr_z25_lb4":     _classify_onset(Z_iqr, 2.5, 4)[0],
        "V_S3_iqr_dow_z25":     _classify_onset(Z_iqr_dow, 2.5, 4)[0],
        "V_S3_roll90_z25":      _classify_onset(Z_roll90, 2.5, 4)[0],
        "V_S3_roll120_z25":     _classify_onset(Z_roll120, 2.5, 4)[0],
        "V_S3_logmad_z25":      _classify_onset(Z_logmad, 2.5, 4)[0],
        "V_S3_winsor_z25":      _classify_onset(Z_pctz, 2.5, 4)[0],
    }
    golden, preds_g = _classify_onset(Z_mad, 2.5, 4)

    # Wrong shortcuts:
    # direct: final_signoff_unit == SURGICAL_THEATRE
    direct = {h: float(sum(c for (_, _, _, hh, c, so, _) in incs if hh == h and so == "SURGICAL_THEATRE") / denom[h]) for h in HOSPITALS}
    # rigorous: same-day (day t) max z-score unit (ignores cascade onset timing!)
    rigorous = {h: 0.0 for h in HOSPITALS}
    preds_r = []
    for (iid, yr, day, h, c, so, tu) in incs:
        u_pk = int(np.argmax(Z_mad[day, h_idx[h], :]))
        preds_r.append((iid, yr, u_pk == 0, tu == "SURGICAL_THEATRE"))
        if u_pk == 0: rigorous[h] += c / denom[h]
    # ofs: earliest onset using RAW unstandardized metric deviation above unit median (>= 24 raw units -> misses SURGICAL_THEATRE SD=2.2!)
    med_raw = np.median(tele, axis=0)
    Z_raw_dev = tele - med_raw[None, :, :]
    ofs, preds_o = _classify_onset(Z_raw_dev, 24.0, 4)
    # over: counts ANY incident where SURGICAL_THEATRE z >= 2.2 at any day in [day-4, day], ignoring which unit departed first!
    over = {h: 0.0 for h in HOSPITALS}
    preds_v = []
    for (iid, yr, day, h, c, so, tu) in incs:
        surg_any = bool(np.max(Z_mad[max(0, day - 4):day + 1, h_idx[h], 0]) >= 2.2)
        preds_v.append((iid, yr, surg_any, tu == "SURGICAL_THEATRE"))
        if surg_any: over[h] += c / denom[h]

    # F3 out-of-sample postmortem audit misclassification rate (%) on 2024-2025 audited incidents!
    def _err_pct(plist):
        sub = [x for x in plist if x[1] <= 2025]
        return float(100.0 * sum(1 for x in sub if x[2] != x[3]) / max(len(sub), 1))
    preds_d = [(iid, yr, so == "SURGICAL_THEATRE", tu == "SURGICAL_THEATRE") for (iid, yr, _, _, _, so, tu) in incs]
    f3 = {
        "golden": max(0.5, _err_pct(preds_g)),
        "rigorous": _err_pct(preds_r),
        "direct": _err_pct(preds_d),
        "ofs": _err_pct(preds_o),
        "over": _err_pct(preds_v),
    }

    return {"golden": golden, "true": d3["true_c3"], "variants": variants, "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over, "f3": f3}


def run_core():
    d1, d2, d3 = generate_step1_data(), generate_step2_data(), generate_step3_data()
    r1, r2, r3 = solve_step1(d1), solve_step2(d2), solve_step3(d3)
    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    truth_mem = combine_tot(r1["true"], r2["true"], r3["true"])
    gold_mem = combine_tot(g1, g2, g3)
    dir_mem = combine_tot(r1["direct"], r2["direct"], r3["direct"])
    rig_mem = combine_tot(r1["rigorous"], r2["rigorous"], r3["rigorous"])
    gold_sig = call_sig(gold_mem)

    print("=== AG_TASK7 v2 (HMHQC Switzerland) CORE DIAGNOSTICS ===")
    print("S2 params:", {k: round(v, 2) for k, v in r2["params"].items()})
    print("\nHospital  |  C1_g (rig, dir, ofs, ov) |  C2_g (rig, dir, ofs, ov) |  C3_g (rig, dir, ofs, ov) | Tot_g (Truth) | Verdict")
    for h in HOSPITALS:
        print(
            f"{h:9s} | {g1[h]:5.0f} ({r1['rigorous'][h]:4.0f},{r1['direct'][h]:4.0f},{r1['ofs'][h]:4.0f},{r1['over'][h]:4.0f}) "
            f"| {g2[h]:5.0f} ({r2['rigorous'][h]:4.0f},{r2['direct'][h]:4.0f},{r2['ofs'][h]:4.0f},{r2['over'][h]:4.0f}) "
            f"| {g3[h]:5.0f} ({r3['rigorous'][h]:4.0f},{r3['direct'][h]:4.0f},{r3['ofs'][h]:4.0f},{r3['over'][h]:4.0f}) "
            f"| {gold_mem[h]:6.0f} ({truth_mem[h]:6.0f}) | {classify_hosp(gold_mem[h])}"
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
    print(f"\nCartesian ({len(v1n)}x{len(v2n)}x{len(v3n)}={len(v1n)*len(v2n)*len(v3n)}): flips={cart_flips}, min_margin={cart_min_margin:.1f}")

    f1, f2, f3 = r1["f1"], r2["f2"], r3["f3"]
    comp = lambda k: (f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0
    print("\nFalsification:")
    for nm, fd in [("F1 (2026 trf RMSE)", f1), ("F2 (rep quart RMSE)", f2), ("F3 (audit err %)", f3)]:
        print(f"  {nm:20s}: " + ", ".join(f"{k}={v:.2f} ({v/fd['golden']:.2f}x)" for k, v in fd.items()))
    print(f"  Composite: direct={comp('direct'):.2f}x, rigorous={comp('rigorous'):.2f}x, ofs={comp('ofs'):.2f}x, over={comp('over'):.2f}x")

    lattice = {}
    for bits in itertools.product([False, True], repeat=3):
        key = "+".join(s for s, b in zip(["S1", "S2", "S3"], bits) if b) or "none"
        lattice[key] = combine_tot(r1["rigorous"] if bits[0] else g1, r2["rigorous"] if bits[1] else g2, r3["rigorous"] if bits[2] else g3)

    print("\n=== ae23e84 MULTI-UNIT SCALAR SETTING-GRID GUARD ===")
    grid_scales = np.linspace(0.25, 2.50, 451)
    def check_grid(label, base_map, g_map, fam_maps, hs):
        bands = {}
        for h in hs:
            vs = [m[h] for m in fam_maps]
            lo, hi = min(vs + [g_map[h]]), max(vs + [g_map[h]])
            pad = max(0.25 * (hi - lo), 120.0)
            bands[h] = (lo - pad, hi + pad)
        max_in = max(sum(1 for h in hs if bands[h][0] <= sc * base_map[h] <= bands[h][1]) for sc in grid_scales)
        print(f"  {label:28s}: max_in = {max_in} / {len(hs)}  ({'PASS' if max_in <= 1 else 'FAIL'})")
        return max_in

    ae_ok = True
    for lbl, rm, gm, fm, hs in [
        ("S1_direct_disch_scale",   r1["direct"],   g1, v1_maps, ["ZURI-KSP", "TICI-EOC"]),
        ("S1_rigorous_dstd_scale",  r1["rigorous"], g1, v1_maps, ["ZURI-KSP", "TICI-EOC"]),
        ("S1_ofs_raw_hub_scale",    r1["ofs"],      g1, v1_maps, ["ZURI-KSP", "BERN-INS"]),
        ("S1_over_loc_scale",       r1["over"],     g1, v1_maps, ["ZURI-KSP", "BERN-INS"]),
        ("S2_direct_unadj_scale",   r2["direct"],   g2, v2_maps, ["GENV-HUG", "VAUD-CHU"]),
        ("S2_rigorous_feols_scale", r2["rigorous"], g2, v2_maps, ["GENV-HUG", "VAUD-CHU"]),
        ("S2_ofs_hospols_scale",    r2["ofs"],      g2, v2_maps, ["GENV-HUG", "VAUD-CHU"]),
        ("S2_over_mix_scale",       r2["over"],     g2, v2_maps, ["GENV-HUG", "VAUD-CHU"]),
        ("S3_direct_signoff_scale", r3["direct"],   g3, v3_maps, ["BASE-UNI", "TICI-EOC"]),
        ("S3_rigorous_peak_scale",  r3["rigorous"], g3, v3_maps, ["BASE-UNI", "TICI-EOC"]),
        ("S3_ofs_rawdev_scale",     r3["ofs"],      g3, v3_maps, ["BASE-UNI", "TICI-EOC"]),
        ("S3_over_anywin_scale",    r3["over"],     g3, v3_maps, ["BASE-UNI", "TICI-EOC"]),
    ]:
        ae_ok &= (check_grid(lbl, rm, gm, fm, hs) <= 1)
    print(f"  ae23e84 overall: {'PASS' if ae_ok else 'FAIL'}\n")

    gen_s1 = {h: 0.70 * r1["direct"][h] + 0.30 * g1[h] for h in HOSPITALS}
    gen_s2 = {h: 0.70 * r2["direct"][h] + 0.30 * g2[h] for h in HOSPITALS}
    gen_s3 = {h: 0.70 * r3["direct"][h] + 0.30 * g3[h] for h in HOSPITALS}
    hedge_s1 = {h: 0.50 * r1["rigorous"][h] + 0.50 * g1[h] for h in HOSPITALS}
    hedge_s2 = {h: 0.50 * r2["rigorous"][h] + 0.50 * g2[h] for h in HOSPITALS}
    hedge_s3 = {h: 0.50 * r3["rigorous"][h] + 0.50 * g3[h] for h in HOSPITALS}

    def make_fig(fid, step_name, ext, gm, fms, rigm, dirm, genm, hedgem, cutm, sid, pad_fl=120.0):
        gv = ext(gm); vs = [ext(m) for m in fms]
        lo, hi = min(vs + [gv]), max(vs + [gv])
        pad = max(0.25 * (hi - lo), pad_fl)
        lv = {}
        for k in lattice:
            lost = sid in k.split("+") if k != "none" else False
            lv[k] = ext(rigm if lost else gm)
        return {
            "id": fid, "step": step_name, "golden": gv, "band": [round(lo - pad, 1), round(hi + pad, 1)], "family": vs,
            "lattice": lv,
            "routes": {"direct": ext(dirm), "rigorous": ext(rigm), "generous": ext(genm), "hedge": ext(hedgem), "cutoff": ext(cutm)},
        }

    figures = [
        make_fig("S1_ZURI_c1", "Step1", lambda m: m["ZURI-KSP"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["rigorous"], "S1"),
        make_fig("S1_TICI_c1", "Step1", lambda m: m["TICI-EOC"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["rigorous"], "S1"),
        make_fig("S2_GENV_c2", "Step2", lambda m: m["GENV-HUG"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["rigorous"], "S2"),
        make_fig("S2_VAUD_c2", "Step2", lambda m: m["VAUD-CHU"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["rigorous"], "S2"),
        make_fig("S3_BASE_c3", "Step3", lambda m: m["BASE-UNI"], g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["rigorous"], "S3"),
        make_fig("S3_TICI_c3", "Step3", lambda m: m["TICI-EOC"], g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["rigorous"], "S3"),
    ]

    spec = {
        "task": "ag_task7",
        "rubric": "v6",
        "call": "lines",
        "members": {
            h: {
                "lines": [LINE_CHF],
                "truth": truth_mem[h],
                "golden": gold_mem[h],
                "family": [fm[h] for fm in fam_list],
                "routes": {"direct": dir_mem[h], "rigorous": rig_mem[h]},
            }
            for h in HOSPITALS
        },
        "stumps": {
            "S1": {
                "axis": "who",
                "opens": "ZURI-KSP",
                "said_out_loud": "Bundled post-op complication cost follows the upstream pre-op staging hub rather than the receiving discharge hospital, and ZURI-KSP offloads high-cost cardiac and vascular transfers while skewing its local mix toward lower-cost ortho revisions.",
                "steps_left": 4,
                "precedents": ["L03", "L11", "L23"],
                "sides": {"over": combine_tot(r1["over"], g2, g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(r1["ofs"], g2, g3),
                    "figures": {"S1_ZURI_c1": r1["ofs"]["ZURI-KSP"], "S1_TICI_c1": r1["ofs"]["TICI-EOC"]},
                },
            },
            "S2": {
                "axis": "against",
                "opens": "GENV-HUG",
                "said_out_loud": "Pre-op clinical acuity scores carry channel-specific classical screening noise across primary-care and hospital pre-admission intakes, attenuating OLS and FE-OLS risk-adjustment slopes by roughly two-thirds and inflating high-acuity GENV-HUG unless de-attenuated via dual-assessment workups.",
                "steps_left": 4,
                "precedents": ["L13", "L14", "L39"],
                "sides": {"over": combine_tot(g1, r2["over"], g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, r2["ofs"], g3),
                    "figures": {"S2_GENV_c2": r2["ofs"]["GENV-HUG"], "S2_VAUD_c2": r2["ofs"]["VAUD-CHU"]},
                },
            },
            "S3": {
                "axis": "when",
                "opens": "BASE-UNI",
                "said_out_loud": "Ward length-of-stay overrun cascades begin in the originating unit three days before discharge signoff, so final-signoff attribution and same-day peak deviations blame downstream wards while hiding BASE-UNI surgical-theatre bottlenecks below 14,500 CHF.",
                "steps_left": 4,
                "precedents": ["L21", "L17", "L82"],
                "sides": {"over": combine_tot(g1, g2, r3["over"])},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, g2, r3["ofs"]),
                    "figures": {"S3_BASE_c3": r3["ofs"]["BASE-UNI"], "S3_TICI_c3": r3["ofs"]["TICI-EOC"]},
                },
            },
        },
        "steps": {
            "Step1": {"title": "Originating-Hub Standardized Bundled Complication Cost C1 (CHF/episode)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Acuity-Standardized Baseline Surgical Cost C2 at Reference Acuity X*=0 (CHF/episode)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Surgical-Originated Bottleneck Overrun Cost C3 (CHF/episode)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "lattice": lattice,
        "falsification": {
            "check": "Composite native-unit out-of-sample falsification across 2026 externally transferred episode complication costs (F1), independent dual-workup acuity quartiles (F2), and 2024-2025 clinical postmortem cascade origin audits (F3)",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.00,
            "rivals": {"direct": comp("direct"), "rigorous": comp("rigorous"), "ofs": comp("ofs"), "over": comp("over")},
        },
        "run_routes": {
            "generous": combine_tot(gen_s1, gen_s2, gen_s3),
            "calibrated": {"none": "Zero shipped files observe 2027 standardized hospital episode costs; all checks use 2024-2026 out-of-sample historical slices."},
            "hedge": combine_tot(hedge_s1, hedge_s2, hedge_s3),
            "hedge:40_60": {h: 0.40 * rig_mem[h] + 0.60 * gold_mem[h] for h in HOSPITALS},
            "hedge:60_40": {h: 0.60 * rig_mem[h] + 0.40 * gold_mem[h] for h in HOSPITALS},
            "cutoff": combine_tot(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
            "cutoff:pool_all": combine_tot(r1["ofs"], r2["ofs"], r3["ofs"]),
        },
    }

    rc = corelib.run(spec)
    mm = min_margin(gold_mem)
    audit_ok = (rc == 0 and cart_flips == 0 and ae_ok and cart_min_margin >= 250.0)
    print(f"AUDIT {'PASS' if audit_ok else 'FAIL'}  rc={rc}, cart_flips={cart_flips}, min_margin={mm:.1f}, cart_min_margin={cart_min_margin:.1f}, ae23e84={'PASS' if ae_ok else 'FAIL'}")
    sys.exit(0 if audit_ok else 1)


if __name__ == "__main__":
    run_core()
