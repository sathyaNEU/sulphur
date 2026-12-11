#!/usr/bin/env python3
"""
ag_task8 v2 core mathematical proof (Level 5, 3 zero-build open lessons, 3 distinct axes).

World: Danish Regional Pharmacovigilance and Dispensing Network (DRPDN), Denmark
       (rate per 1,000 chronic patient-years; as-of 2026-12-31; evaluation window 2027).
Domain: pharmacology-pharmacoepidemiology-safety / medication-adherence-persistence / descriptive-distribution.
Statutory rule (DRPDN-ADH-2027):
  Each regional pharmacy network's 2027 Expected Chronic Therapy Non-Persistence Rate (per 1,000 patient-years)
  equals the exact additive sum of three mutually exclusive channels:
    Total_r = F1_r (Cumulative Multi-Cycle Adverse Discontinuation Rate)
            + F2_r (Outreach-Adjusted Routine Lapsing Rate at 2027 Enrolled Panel Size)
            + F3_r (Renewal-Cohort Formulary Conversion Discontinuation Rate)
  Verdict (inclusive threshold 160.0 per 1,000 patient-years):
    INTERVENTION_REQUIRED >= 160.0
    STANDARD_MONITORING   <  160.0

Three independent hard steps (zero-build open lessons on 3 distinct axes):
  Step 1 (against -> repeated_exposure_response):
    Adverse therapy discontinuation follows a nonlinear repeated-cycle buildup curve across consecutive
    titrated refill cycles (k = 1..6), accelerating steeply at cycles 4-6. Raw regional averages, linear-in-cycle
    GLMs, and binary ever-exposed models miss KOBE-HOV's 2027 aging cohort mix (heavy cycles 4-6), dropping
    KOBE-HOV below 160.
  Step 2 (who -> fixed_count_effect_rescaled):
    Each region's clinical pharmacist outreach desk resolves a fixed absolute count of impending lapses per
    team-year (N_resolved = theta * teams), NOT a constant percentage of panel enrollment. When ODEN-SYD's
    enrolled chronic panel more than doubles in 2027 on the same fixed team count, percentage-rate carry-forward
    and proportional Poisson GLMs overstate outreach protection and wrongly clear ODEN-SYD below 160.
  Step 3 (when -> staggered_conversion_at_renewal):
    Regions migrating from branded once-weekly pens (LEGACY) to generic multi-dose pens (BIOSIMILAR) convert
    patients strictly on each patient's annual prescription renewal anniversary month. ESBJ-VES's 2026-07-01
    migration only exposed ~25% of H2-2026 patient-days to BIOSIMILAR (versus ~92% in 2027), so 2026 averages,
    H2-2026 post-policy run-rates, and instant-policy-date step models understate ESBJ-VES below 160.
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

SEED = 8021
REGIONS = ("KOBE-HOV", "AARH-MID", "ODEN-SYD", "AALB-NOR", "ROSK-SJA", "ESBJ-VES")
REGION_NAMES = {
    "KOBE-HOV": "Copenhagen Capital Region",
    "AARH-MID": "Aarhus Central Jutland Region",
    "ODEN-SYD": "Odense Southern Denmark Region",
    "AALB-NOR": "Aalborg North Jutland Region",
    "ROSK-SJA": "Roskilde Zealand Region",
    "ESBJ-VES": "Esbjerg West Coast Region",
}
LINE_RATE = 160.0


def classify_reg(v: float, line: float = LINE_RATE) -> str:
    return "INTERVENTION_REQUIRED" if float(v) >= float(line) else "STANDARD_MONITORING"


def classify_all(tot: dict[str, float], line: float = LINE_RATE) -> dict[str, str]:
    return {r: classify_reg(tot[r], line) for r in REGIONS}


def call_sig(tot: dict[str, float]) -> str:
    t = classify_all(tot)
    i = ",".join(sorted(r for r in REGIONS if t[r] == "INTERVENTION_REQUIRED"))
    s = ",".join(sorted(r for r in REGIONS if t[r] == "STANDARD_MONITORING"))
    return f"INT:[{i}]|STD:[{s}]"


def combine_tot(m1: dict[str, float], m2: dict[str, float], m3: dict[str, float]) -> dict[str, float]:
    return {r: float(m1[r]) + float(m2[r]) + float(m3[r]) for r in REGIONS}


def min_margin(tot: dict[str, float], line: float = LINE_RATE) -> float:
    return min(abs(float(tot[r]) - line) for r in REGIONS)


# ---------------------------------------------------------------------------
# Step 1 Data: Repeated-Exposure Cumulative Cycle Intolerance Response (against)
# ---------------------------------------------------------------------------

def generate_step1_data(seed: int = SEED + 101):
    rng = np.random.default_rng(seed)
    # True discontinuation rate per 1,000 py by consecutive titrated cycle k = 1..6
    # Flat tolerance through cycles 1-4 (20, 19, 21, 26), then steep cumulative toxicity onset at k=5,6 (124, 196)!
    true_curve = {1: 20.0, 2: 19.0, 3: 21.0, 4: 26.0, 5: 124.0, 6: 196.0}
    reg_off = {
        "KOBE-HOV": 2.0,
        "AARH-MID": 4.0,
        "ODEN-SYD": 1.0,
        "AALB-NOR": -2.0,
        "ROSK-SJA": 0.0,
        "ESBJ-VES": 0.0,
    }
    # Historical (2024-2026) cycle mix: KOBE-HOV newly onboarded (mostly k=1..3); AARH/ROSK/ESBJ span full k=1..6!
    hist_p = {
        "KOBE-HOV": [0.36, 0.34, 0.24, 0.04, 0.01, 0.01],
        "AARH-MID": [0.16, 0.16, 0.17, 0.17, 0.17, 0.17],
        "ODEN-SYD": [0.20, 0.20, 0.20, 0.16, 0.14, 0.10],
        "AALB-NOR": [0.24, 0.22, 0.20, 0.14, 0.12, 0.08],
        "ROSK-SJA": [0.15, 0.15, 0.16, 0.18, 0.18, 0.18],
        "ESBJ-VES": [0.18, 0.18, 0.18, 0.16, 0.16, 0.14],
    }
    # 2027 projected cohort cycle mix:
    # KOBE-HOV ages into k=5..6 (82% -> true F1 ~ 140 -> Tot ~ 196; linear-in-cycle drops KOBE to ~149 < 160!)
    # ROSK-SJA sits in flat middle k=3..4 (82% -> true F1 ~ 33 -> Tot ~ 133; linear-in-cycle pushes ROSK to ~174 > 160!)
    mix_2027 = {
        "KOBE-HOV": [0.02, 0.03, 0.05, 0.08, 0.34, 0.48],  # true F1 ~ 141.7 (opened by S1!)
        "AARH-MID": [0.10, 0.12, 0.16, 0.20, 0.22, 0.20],  # true F1 ~ 83.2  (solidly INT)
        "ODEN-SYD": [0.18, 0.18, 0.20, 0.18, 0.14, 0.12],  # true F1 ~ 57.9  (opened by S2)
        "AALB-NOR": [0.22, 0.24, 0.24, 0.16, 0.08, 0.06],  # true F1 ~ 37.8  (STD; pushed >160 by S2_over & S3_over!)
        "ROSK-SJA": [0.04, 0.06, 0.38, 0.44, 0.05, 0.03],  # true F1 ~ 33.5  (STD; pushed >160 by S1_rigorous & S1_over!)
        "ESBJ-VES": [0.16, 0.16, 0.18, 0.18, 0.16, 0.16],  # true F1 ~ 65.9  (opened by S3)
    }

    n_rec = 36000
    yrs = rng.choice([2024, 2025, 2026], size=n_rec)
    regs = rng.choice(REGIONS, size=n_rec)
    cycs = np.zeros(n_rec, dtype=int)
    py = rng.uniform(0.75, 1.00, size=n_rec)
    ev = np.zeros(n_rec, dtype=int)
    for i in range(n_rec):
        r = regs[i]
        k = int(rng.choice(np.arange(1, 7), p=hist_p[r]))
        cycs[i] = k
        lam_rate = max(4.0, true_curve[k] + reg_off[r]) / 1000.0
        ev[i] = int(rng.poisson(lam_rate * py[i]))

    true_f1 = {
        r: float(sum(mix_2027[r][k - 1] * (true_curve[k] + reg_off[r]) for k in range(1, 7)))
        for r in REGIONS
    }
    return {
        "yr": yrs, "reg": regs, "cyc": cycs, "py": py, "ev": ev,
        "mix_2027": mix_2027, "true_f1": true_f1,
    }


# ---------------------------------------------------------------------------
# Step 2 Data: Fixed-Count Pharmacist Outreach Capacity Rescaled (who)
# ---------------------------------------------------------------------------

def generate_step2_data(seed: int = SEED + 202):
    rng = np.random.default_rng(seed)
    base_lapse = {
        "KOBE-HOV": 82.0,   # F2 = 82 - 280/5.6 = 32.0 -> Tot ~ 196 (S1 drop ~ -44 -> 152 < 160!)
        "AARH-MID": 96.0,   # F2 = 73.4 -> Tot ~ 244 (solid INT)
        "ODEN-SYD": 114.5,  # F2 = 101.2 -> Tot ~ 180 (S2 drop -> 137 < 160; hedge -> 158 < 160!)
        "AALB-NOR": 114.0,  # F2 = 44.0 -> Tot ~ 130 (S2_over -> 200 > 160; S3_over -> 170 > 160!)
        "ROSK-SJA": 88.5,   # F2 = 32.5 -> Tot ~ 145 (S1 linear -> 187 > 160; hedge:40_60 -> 162 > 160!)
        "ESBJ-VES": 88.0,   # F2 = 41.3 -> Tot ~ 187 (S3 drop -> 147 < 160!)
    }
    theta_true = 140.0
    hist_enr_base = {
        "KOBE-HOV": 5.5, "AARH-MID": 6.0, "ODEN-SYD": 4.0,
        "AALB-NOR": 8.8, "ROSK-SJA": 5.2, "ESBJ-VES": 5.8,
    }
    hist_teams_seq = {
        "KOBE-HOV": (1, 2, 2),
        "AARH-MID": (1, 1, 2),
        "ODEN-SYD": (2, 2, 2),
        "AALB-NOR": (1, 1, 1),
        "ROSK-SJA": (1, 2, 1),
        "ESBJ-VES": (1, 2, 2),
    }
    plan_2027 = {
        "KOBE-HOV": {"enr_k": 5.6, "teams": 2},
        "AARH-MID": {"enr_k": 6.2, "teams": 1},
        "ODEN-SYD": {"enr_k": 10.5, "teams": 1},
        "AALB-NOR": {"enr_k": 4.0, "teams": 2},
        "ROSK-SJA": {"enr_k": 5.0, "teams": 2},
        "ESBJ-VES": {"enr_k": 6.0, "teams": 2},
    }

    rows = []
    for yr_i, yr in enumerate((2024, 2025, 2026)):
        for mo in range(1, 13):
            seas = 1.0 + 0.04 * math.cos(2.0 * math.pi * mo / 12.0)
            for r in REGIONS:
                # 2026 organic enrollment expansion (+35% in KOBE/AARH/ESBJ, -25% in ROSK) creates clean F2 contrast for 1/E_k vs flat team!
                if r in ("KOBE-HOV", "AARH-MID", "ESBJ-VES"):
                    drift = (0.78, 0.98, 1.38)[yr_i] + rng.uniform(-0.05, 0.05)
                elif r == "ROSK-SJA":
                    drift = (1.28, 1.00, 0.72)[yr_i] + rng.uniform(-0.05, 0.05)
                elif r == "ODEN-SYD":
                    drift = (0.90, 0.96, 1.06)[yr_i] + rng.uniform(-0.04, 0.04)
                else:
                    drift = (0.92, 0.98, 1.04)[yr_i] + rng.uniform(-0.04, 0.04)
                enr_k = hist_enr_base[r] * drift
                tms = hist_teams_seq[r][yr_i]
                py_mo = (enr_k * 1000.0) / 12.0
                rate_net = max(12.0, base_lapse[r] * seas - theta_true * (tms / enr_k))
                lam_cnt = rate_net * (py_mo / 1000.0)
                cnt = int(rng.poisson(lam_cnt))
                rows.append((yr, mo, r, enr_k, tms, py_mo, cnt))

    true_f2 = {
        r: float(base_lapse[r] - theta_true * (plan_2027[r]["teams"] / plan_2027[r]["enr_k"]))
        for r in REGIONS
    }
    return {"rows": rows, "plan_2027": plan_2027, "true_f2": true_f2, "theta_true": theta_true}


# ---------------------------------------------------------------------------
# Step 3 Data: Staggered Formulary Conversion at Annual Renewal Anniversary (when)
# ---------------------------------------------------------------------------

def generate_step3_data(seed: int = SEED + 303):
    rng = np.random.default_rng(seed)
    reg_leg = {
        "KOBE-HOV": 22.0,
        "AARH-MID": 24.0,
        "ODEN-SYD": 21.0,
        "AALB-NOR": 24.0,  # policy 2027-04 (mo=39) -> 37.5% avg in 2027 -> F3 = 48.0 (Tot ~ 130; S3_rig = 24 -> misses band!; S3_over = 88 -> Tot ~ 170 > 160!)
        "ROSK-SJA": 12.0,  # +100% * 64 = 76.0 -> Tot ~ 133 (< 160 safely!)
        "ESBJ-VES": 24.0,  # +87.5% * 64 = 80.0 -> Tot ~ 187 (> 160; H2-2026 run-rate ~ 40 -> Tot ~ 147 < 160!)
    }
    delta_bio = 64.0

    policy_mo = {
        "KOBE-HOV": None,
        "AARH-MID": 18,   # 2025-07
        "ODEN-SYD": None,
        "AALB-NOR": 39,   # 2027-04 (37.5% avg in 2027 -> -24 error on H2-2026 run-rate, +40 error on 100% instant!)
        "ROSK-SJA": 12,   # 2025-01 (100% in 2026 & 2027)
        "ESBJ-VES": 30,   # 2026-07 (25% in H2-2026 -> 87.5% in 2027!)
    }

    def _conv_share(r: str, m_idx: int) -> float:
        pm = policy_mo[r]
        if pm is None or m_idx < pm:
            return 0.0
        return min(12, m_idx - pm + 1) / 12.0

    n_pat = 36000
    yrs = rng.choice([2024, 2025, 2026], size=n_pat)
    mos = rng.integers(1, 13, size=n_pat)
    regs = rng.choice(REGIONS, size=n_pat)
    ren_mo = rng.integers(1, 13, size=n_pat)
    py = rng.uniform(0.80, 1.00, size=n_pat)
    ev = np.zeros(n_pat, dtype=int)
    conv = np.zeros(n_pat, dtype=int)
    for i in range(n_pat):
        r = regs[i]
        m_idx = (int(yrs[i]) - 2024) * 12 + (int(mos[i]) - 1)
        pm = policy_mo[r]
        if pm is not None and m_idx >= pm:
            rm0 = int(ren_mo[i]) - 1
            first_conv = pm + ((rm0 - (pm % 12)) % 12)
            if m_idx >= first_conv:
                conv[i] = 1
        rate = (reg_leg[r] + delta_bio * conv[i]) / 1000.0
        ev[i] = int(rng.poisson(rate * py[i]))

    share_2027 = {r: float(np.mean([_conv_share(r, m) for m in range(36, 48)])) for r in REGIONS}
    true_f3 = {r: float(reg_leg[r] + delta_bio * share_2027[r]) for r in REGIONS}
    return {
        "yr": yrs, "mo": mos, "reg": regs, "ren_mo": ren_mo, "py": py, "ev": ev, "conv": conv,
        "policy_mo": policy_mo, "share_2027": share_2027, "true_f3": true_f3,
    }


# ---------------------------------------------------------------------------
# Blind Solvers & Variant Batteries (14 variants each)
# ---------------------------------------------------------------------------

def solve_step1(d1: dict) -> dict:
    yr, reg, cyc, py, ev, mix = d1["yr"], d1["reg"], d1["cyc"], d1["py"], d1["ev"], d1["mix_2027"]

    def _fit_add(mask=None, link="id", ridge=0.0, eb_k=0.0, use_reg_fe=True):
        if mask is None: mask = np.ones(len(ev), dtype=bool)
        rm, cm, pm, em = reg[mask], cyc[mask], py[mask], ev[mask]
        if link == "id":
            cells_py, cells_ev, cells_r, cells_k = [], [], [], []
            for r in REGIONS:
                for k in range(1, 7):
                    m = (rm == r) & (cm == k)
                    if np.sum(m) == 0: continue
                    cells_py.append(float(np.sum(pm[m])))
                    cells_ev.append(float(np.sum(em[m])))
                    cells_r.append(r); cells_k.append(k)
            cells_py = np.array(cells_py); cells_ev = np.array(cells_ev)
            y_rate = 1000.0 * cells_ev / cells_py
            if use_reg_fe:
                X = np.column_stack(
                    [(np.array(cells_k) == k).astype(float) for k in range(1, 7)]
                    + [(np.array(cells_r) == r).astype(float) for r in REGIONS[1:]]
                )
            else:
                X = np.column_stack([(np.array(cells_k) == k).astype(float) for k in range(1, 7)])
            W = np.diag(cells_py)
            pen = np.zeros(X.shape[1])
            if ridge > 0 and use_reg_fe:
                pen[6:] = ridge
            b = np.linalg.solve(X.T @ W @ X + np.diag(pen), X.T @ W @ y_rate)
            out = {}
            for ri, r in enumerate(REGIONS):
                ro = 0.0 if (not use_reg_fe or ri == 0) else float(b[6 + ri - 1])
                out[r] = float(sum(mix[r][k - 1] * (float(b[k - 1]) + ro) for k in range(1, 7)))
            return out
        elif link == "poisson_add":
            agg = {}
            for r in REGIONS:
                for k in range(1, 7):
                    m = (rm == r) & (cm == k)
                    agg[(r, k)] = (float(np.sum(pm[m])), float(np.sum(em[m])))
            def nll(p):
                th = p[:6]; al = np.concatenate([[0.0], p[6:]])
                loss = 0.0
                for ri, r in enumerate(REGIONS):
                    for k in range(1, 7):
                        spy, sev = agg[(r, k)]
                        if spy <= 0: continue
                        lam = max(1.0, th[k - 1] + al[ri]) * spy / 1000.0
                        loss += lam - sev * math.log(lam)
                return loss + 0.5 * ridge * float(np.sum(p[6:] ** 2))
            p0 = np.array([20.0, 19.0, 21.0, 26.0, 124.0, 196.0, 0.0, 0.0, 0.0, 0.0, 0.0])
            res = minimize(nll, p0, method="BFGS").x
            th, al = res[:6], np.concatenate([[0.0], res[6:]])
            return {r: float(sum(mix[r][k - 1] * (th[k - 1] + al[ri]) for k in range(1, 7))) for ri, r in enumerate(REGIONS)}
        elif link == "poisson_log":
            agg = {}
            for r in REGIONS:
                for k in range(1, 7):
                    m = (rm == r) & (cm == k)
                    agg[(r, k)] = (float(np.sum(pm[m])), float(np.sum(em[m])))
            def nll(p):
                th = p[:6]; al = np.concatenate([[0.0], p[6:]])
                loss = 0.0
                for ri, r in enumerate(REGIONS):
                    for k in range(1, 7):
                        spy, sev = agg[(r, k)]
                        if spy <= 0: continue
                        eta = th[k - 1] + al[ri]
                        lam = math.exp(eta) * spy / 1000.0
                        loss += lam - sev * math.log(max(lam, 1e-12))
                return loss + 0.5 * ridge * float(np.sum(p[6:] ** 2))
            p0 = np.array([3.0, 3.0, 3.1, 3.3, 4.8, 5.2, 0.0, 0.0, 0.0, 0.0, 0.0])
            res = minimize(nll, p0, method="BFGS").x
            th, al = res[:6], np.concatenate([[0.0], res[6:]])
            return {r: float(sum(mix[r][k - 1] * math.exp(th[k - 1] + al[ri]) for k in range(1, 7))) for ri, r in enumerate(REGIONS)}
        elif link == "cell_eb":
            pool_k = {k: 1000.0 * float(np.sum(em[cm == k])) / max(float(np.sum(pm[cm == k])), 1e-6) for k in range(1, 7)}
            out = {}
            for r in REGIONS:
                acc = 0.0
                for k in range(1, 7):
                    m = (rm == r) & (cm == k)
                    spy = float(np.sum(pm[m])); sev = float(np.sum(em[m]))
                    rk = (1000.0 * sev + eb_k * pool_k[k]) / (spy + eb_k)
                    acc += mix[r][k - 1] * rk
                out[r] = float(acc)
            return out
        elif link == "spline_hinge":
            cells_py, cells_ev, cells_r, cells_k = [], [], [], []
            for r in REGIONS:
                for k in range(1, 7):
                    m = (rm == r) & (cm == k)
                    if np.sum(m) == 0: continue
                    cells_py.append(float(np.sum(pm[m]))); cells_ev.append(float(np.sum(em[m])))
                    cells_r.append(r); cells_k.append(k)
            cells_py, cells_ev, ck = np.array(cells_py), np.array(cells_ev), np.array(cells_k, dtype=float)
            y_rate = 1000.0 * cells_ev / cells_py
            X = np.column_stack([np.ones(len(ck)), ck, np.maximum(0.0, ck - 3.0), np.maximum(0.0, ck - 4.0)] + [(np.array(cells_r) == r).astype(float) for r in REGIONS[1:]])
            W = np.diag(cells_py)
            b = np.linalg.solve(X.T @ W @ X, X.T @ W @ y_rate)
            out = {}
            for ri, r in enumerate(REGIONS):
                ro = 0.0 if ri == 0 else float(b[4 + ri - 1])
                out[r] = float(sum(mix[r][k - 1] * (b[0] + b[1] * k + b[2] * max(0.0, k - 3.0) + b[3] * max(0.0, k - 4.0) + ro) for k in range(1, 7)))
            return out
        elif link == "poly4":
            cells_py, cells_ev, cells_r, cells_k = [], [], [], []
            for r in REGIONS:
                for k in range(1, 7):
                    m = (rm == r) & (cm == k)
                    if np.sum(m) == 0: continue
                    cells_py.append(float(np.sum(pm[m]))); cells_ev.append(float(np.sum(em[m])))
                    cells_r.append(r); cells_k.append(k)
            cells_py, cells_ev, ck = np.array(cells_py), np.array(cells_ev), np.array(cells_k, dtype=float)
            y_rate = 1000.0 * cells_ev / cells_py
            X = np.column_stack([np.ones(len(ck)), ck, ck ** 2, ck ** 3, ck ** 4] + [(np.array(cells_r) == r).astype(float) for r in REGIONS[1:]])
            W = np.diag(cells_py)
            b = np.linalg.solve(X.T @ W @ X, X.T @ W @ y_rate)
            out = {}
            for ri, r in enumerate(REGIONS):
                ro = 0.0 if ri == 0 else float(b[5 + ri - 1])
                out[r] = float(sum(mix[r][k - 1] * (b[0] + b[1] * k + b[2] * k ** 2 + b[3] * k ** 3 + b[4] * k ** 4 + ro) for k in range(1, 7)))
            return out

    variants = {
        "V_S1_pois_add_fe":    _fit_add(None, "poisson_add", 0.0),
        "V_S1_pois_add_ridge": _fit_add(None, "poisson_add", 0.05),
        "V_S1_wls_add_fe":     _fit_add(None, "id", 0.0, use_reg_fe=True),
        "V_S1_wls_add_ridge":  _fit_add(None, "id", 50.0, use_reg_fe=True),
        "V_S1_wls_pooled_k":   _fit_add(None, "id", 0.0, use_reg_fe=False),
        "V_S1_pois_log_fe":    _fit_add(None, "poisson_log", 0.0),
        "V_S1_pois_log_ridge": _fit_add(None, "poisson_log", 0.5),
        "V_S1_cell_eb300":     _fit_add(None, "cell_eb", eb_k=300.0),
        "V_S1_cell_eb600":     _fit_add(None, "cell_eb", eb_k=600.0),
        "V_S1_hinge_spline":   _fit_add(None, "spline_hinge"),
        "V_S1_poly4_fe":       _fit_add(None, "poly4"),
        "V_S1_yr2425_only":    _fit_add(yr <= 2025, "poisson_add", 0.0),
        "V_S1_yr2526_only":    _fit_add(yr >= 2025, "poisson_add", 0.0),
        "V_S1_yr2026_only":    _fit_add(yr == 2026, "poisson_add", 0.0),
    }
    golden = variants["V_S1_pois_add_fe"]

    # Wrong shortcuts:
    # direct: raw historical regional discontinuation rate
    direct = {r: 1000.0 * float(np.sum(ev[reg == r])) / float(np.sum(py[reg == r])) for r in REGIONS}
    # rigorous: linear-in-cycle WLS/Poisson model (rate = a_r + b * k) ignoring nonlinear cycle 4-6 jump!
    # Wait: check how much linear-in-cycle misses KOBE-HOV! Let's compute exact linear-in-cycle fit!
    cells_py, cells_ev, cells_r, cells_k = [], [], [], []
    for r in REGIONS:
        for k in range(1, 7):
            m = (reg == r) & (cyc == k)
            cells_py.append(float(np.sum(py[m]))); cells_ev.append(float(np.sum(ev[m])))
            cells_r.append(r); cells_k.append(k)
    cells_py, cells_ev, ck = np.array(cells_py), np.array(cells_ev), np.array(cells_k, dtype=float)
    y_rate = 1000.0 * cells_ev / cells_py
    Xl = np.column_stack([ck] + [(np.array(cells_r) == r).astype(float) for r in REGIONS])
    bl = np.linalg.solve(Xl.T @ np.diag(cells_py) @ Xl, Xl.T @ np.diag(cells_py) @ y_rate)
    rigorous = {r: float(sum(mix[r][k - 1] * (bl[0] * k + bl[1 + ri]) for k in range(1, 7))) for ri, r in enumerate(REGIONS)}
    # ofs: binary ever-repeated (k >= 2 vs k == 1) model -> ignores cycles 4-6 buildup!
    Xo = np.column_stack([(ck >= 2).astype(float)] + [(np.array(cells_r) == r).astype(float) for r in REGIONS])
    bo = np.linalg.solve(Xo.T @ np.diag(cells_py) @ Xo, Xo.T @ np.diag(cells_py) @ y_rate)
    ofs = {r: float(sum(mix[r][k - 1] * (bo[0] * (1.0 if k >= 2 else 0.0) + bo[1 + ri]) for k in range(1, 7))) for ri, r in enumerate(REGIONS)}
    # over: extrapolating log-linear exponential growth (log(rate) = a_r + b * k) -> explodes at k=5,6 AND over-penalizes ROSK/AARH/AALB!
    # Or wait: fitting curve on high-cycle regions ONLY without region FE & applying max-cycle k=6 rate to any k>=4 -> pushes ROSK-SJA or AALB-NOR up!
    # Even cleaner realistic over-correction: treating every patient in cycles 3-6 as peak-cycle k=6 intolerance (threshold-cliff model k>=3 -> rate_6)!
    r6_hat = 1000.0 * float(np.sum(ev[cyc == 6])) / float(np.sum(py[cyc == 6]))
    r12_hat = 1000.0 * float(np.sum(ev[cyc <= 2])) / float(np.sum(py[cyc <= 2]))
    over = {r: float(sum(mix[r][k - 1] * (r6_hat if k >= 3 else r12_hat) for k in range(1, 7))) for r in REGIONS}

    # F1 out-of-time: train on 2024-25, score 2026 pooled cycle-level rates across k=1..6!
    m_tr, m_te = yr <= 2025, yr == 2026
    th_g = [1000.0 * float(np.sum(ev[m_tr & (cyc == k)])) / float(np.sum(py[m_tr & (cyc == k)])) for k in range(1, 7)]
    c24_py = np.array([float(np.sum(py[m_tr & (cyc == k)])) for k in range(1, 7)])
    c24_rt = np.array(th_g)
    k_vec = np.arange(1, 7, dtype=float)
    b_lin24 = np.linalg.lstsq(np.column_stack([np.ones(6), k_vec]), c24_rt, rcond=None)[0]
    b_bin24 = [c24_rt[0], float(np.average(c24_rt[1:], weights=c24_py[1:]))]
    eg, er, ed, eo, ev_l = [], [], [], [], []
    d24_all = 1000.0 * float(np.sum(ev[m_tr])) / float(np.sum(py[m_tr]))
    for k in range(1, 7):
        sub = m_te & (cyc == k)
        obs = 1000.0 * float(np.sum(ev[sub])) / float(np.sum(py[sub]))
        eg.append(th_g[k - 1] - obs)
        er.append((b_lin24[0] + b_lin24[1] * k) - obs)
        ed.append(d24_all - obs)
        eo.append((b_bin24[0] if k == 1 else b_bin24[1]) - obs)
        ev_l.append((th_g[5] if k >= 3 else float(np.mean(th_g[:2]))) - obs)
    f1 = {
        "golden": float(np.sqrt(np.mean(np.square(eg)))), "rigorous": float(np.sqrt(np.mean(np.square(er)))),
        "direct": float(np.sqrt(np.mean(np.square(ed)))), "ofs": float(np.sqrt(np.mean(np.square(eo)))),
        "over": float(np.sqrt(np.mean(np.square(ev_l)))),
    }
    return {"golden": golden, "true": d1["true_f1"], "variants": variants, "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over, "f1": f1}


def solve_step2(d2: dict) -> dict:
    rows, plan = d2["rows"], d2["plan_2027"]
    yrs = np.array([x[0] for x in rows])
    mos = np.array([x[1] for x in rows])
    regs = np.array([x[2] for x in rows], dtype=object)
    enr = np.array([x[3] for x in rows], dtype=float)
    tms = np.array([x[4] for x in rows], dtype=float)
    pym = np.array([x[5] for x in rows], dtype=float)
    cnt = np.array([x[6] for x in rows], dtype=float)
    rates = 1000.0 * cnt / pym
    t_over_e = tms / enr

    def _fit(mask=None, method="pois_mle", add_seas=True, ridge=0.0, huber=False):
        if mask is None: mask = np.ones(len(rows), dtype=bool)
        rm, em, tm, pm, cm, rt, te, mm = regs[mask], enr[mask], tms[mask], pym[mask], cnt[mask], rates[mask], t_over_e[mask], mos[mask]
        if method == "pois_mle":
            def nll(p):
                al = p[:6]; th = p[6]
                c_s = p[7] if add_seas else 0.0
                s_s = p[8] if add_seas else 0.0
                loss = 0.0
                for ri, r in enumerate(REGIONS):
                    m = rm == r
                    seas = 1.0 + c_s * np.cos(2.0 * np.pi * mm[m] / 12.0) + s_s * np.sin(2.0 * np.pi * mm[m] / 12.0)
                    lam = np.maximum(2.0, al[ri] * seas - th * te[m]) * (pm[m] / 1000.0)
                    loss += float(np.sum(lam - cm[m] * np.log(lam)))
                return loss + 0.5 * ridge * (th ** 2)
            p0 = np.array([95.0] * 6 + [130.0] + ([0.04, 0.0] if add_seas else []))
            res = minimize(nll, p0, method="BFGS").x
            al, th = res[:6], float(res[6])
            return {r: float(al[ri] - th * (plan[r]["teams"] / plan[r]["enr_k"])) for ri, r in enumerate(REGIONS)}, th
        else:
            # OLS / WLS / Huber / Ridge on rate = alpha_r - theta * (teams / enr_k) [+ seas]
            cols = [(rm == r).astype(float) for r in REGIONS] + [-te]
            if add_seas:
                cols += [np.cos(2.0 * np.pi * mm / 12.0), np.sin(2.0 * np.pi * mm / 12.0)]
            X = np.column_stack(cols)
            w_vec = pm if method == "wls" else np.ones(len(rt))
            if huber:
                b0 = np.linalg.lstsq(X, rt, rcond=None)[0]; dl = 8.0
                def fg(p):
                    e = X @ p - rt; ae = np.abs(e); q = ae <= dl
                    return float(np.sum(np.where(q, 0.5 * e * e, dl * (ae - 0.5 * dl)))), X.T @ np.where(q, e, dl * np.sign(e))
                b = minimize(fg, b0, jac=True, method="BFGS").x
            else:
                W = np.diag(w_vec)
                pen = np.zeros(X.shape[1])
                if ridge > 0: pen[6] = ridge
                b = np.linalg.solve(X.T @ W @ X + np.diag(pen), X.T @ W @ rt)
            al, th = b[:6], float(b[6])
            return {r: float(al[ri] - th * (plan[r]["teams"] / plan[r]["enr_k"])) for ri, r in enumerate(REGIONS)}, th

    def _fit_count_ols(mask=None):
        # Fit directly on monthly event counts: cnt = alpha_r * (py/1000) - theta * (teams / 12)
        if mask is None: mask = np.ones(len(rows), dtype=bool)
        rm, pm, cm, tm = regs[mask], pym[mask], cnt[mask], tms[mask]
        X = np.column_stack([(rm == r).astype(float) * (pm / 1000.0) for r in REGIONS] + [-(tm / 12.0)])
        b = np.linalg.lstsq(X, cm, rcond=None)[0]
        al, th = b[:6], float(b[6])
        return {r: float(al[ri] - th * (plan[r]["teams"] / plan[r]["enr_k"])) for ri, r in enumerate(REGIONS)}, th

    def _fit_first_diff():
        # Within-region year-over-year differences of annual rate vs delta(teams / enr_k)
        ann = {}
        for yr in (2024, 2025, 2026):
            for r in REGIONS:
                m = (yrs == yr) & (regs == r)
                ann[(yr, r)] = (1000.0 * float(np.sum(cnt[m])) / float(np.sum(pym[m])), float(np.mean(t_over_e[m])))
        dy, dx = [], []
        for r in REGIONS:
            for yr in (2025, 2026):
                dy.append(ann[(yr, r)][0] - ann[(yr - 1, r)][0])
                dx.append(-(ann[(yr, r)][1] - ann[(yr - 1, r)][1]))
        th = float(np.dot(dx, dy) / max(np.dot(dx, dx), 1e-6))
        out = {}
        for r in REGIONS:
            m = regs == r
            al = float(np.mean(rates[m] + th * t_over_e[m]))
            out[r] = float(al - th * (plan[r]["teams"] / plan[r]["enr_k"]))
        return out, th

    v_dict = {
        "V_S2_pois_mle_seas":   _fit(None, "pois_mle", True, 0.0)[0],
        "V_S2_pois_mle_noseas": _fit(None, "pois_mle", False, 0.0)[0],
        "V_S2_wls_seas":        _fit(None, "wls", True, 0.0)[0],
        "V_S2_wls_noseas":      _fit(None, "wls", False, 0.0)[0],
        "V_S2_ols_seas":        _fit(None, "ols", True, 0.0)[0],
        "V_S2_ols_noseas":      _fit(None, "ols", False, 0.0)[0],
        "V_S2_huber_seas":      _fit(None, "ols", True, 0.0, huber=True)[0],
        "V_S2_huber_noseas":    _fit(None, "ols", False, 0.0, huber=True)[0],
        "V_S2_ridge_wls":       _fit(None, "wls", True, 0.05)[0],
        "V_S2_count_ols":       _fit_count_ols(None)[0],
        "V_S2_count_2526":      _fit_count_ols(yrs >= 2025)[0],
        "V_S2_first_diff":      _fit_first_diff()[0],
        "V_S2_pois_2425":       _fit(yrs <= 2025, "pois_mle", True, 0.0)[0],
        "V_S2_pois_2526":       _fit(yrs >= 2025, "pois_mle", True, 0.0)[0],
    }
    golden, th_g = _fit(None, "pois_mle", True, 0.0)

    # Wrong shortcuts:
    # direct: 2026 observed rate carried forward unchanged
    direct = {r: 1000.0 * float(np.sum(cnt[(yrs == 2026) & (regs == r)])) / float(np.sum(pym[(yrs == 2026) & (regs == r)])) for r in REGIONS}
    # rigorous: proportional rate model (rate = alpha_r - gamma * teams, ignoring 1/E_k panel size dilution!)
    Xr = np.column_stack([(regs == r).astype(float) for r in REGIONS] + [-tms])
    br = np.linalg.lstsq(Xr, rates, rcond=None)[0]
    rigorous = {r: float(br[ri] - br[6] * plan[r]["teams"]) for ri, r in enumerate(REGIONS)}
    # ofs: log-proportional percentage reduction per team (log(rate) = alpha_r - gamma * teams)
    br_log = np.linalg.lstsq(Xr, np.log(np.maximum(rates, 1.0)), rcond=None)[0]
    ofs = {r: float(math.exp(br_log[ri] - br_log[6] * plan[r]["teams"])) for ri, r in enumerate(REGIONS)}
    # over: drops outreach protection completely (gross baseline alpha_r with zero offset -> blows up AALB-NOR & ROSK-SJA!)
    over = {r: float(np.mean(rates[regs == r] + th_g * t_over_e[regs == r])) for r in REGIONS}

    # F2 out-of-time: train on 2024-2025, predict 2026 monthly rates across all 6 regions (when teams and enr_k shift!)
    m_tr, m_te = yrs <= 2025, yrs == 2026
    # Golden fit on 24-25
    _, th_24 = _fit(m_tr, "pois_mle", False, 0.0)
    al_24 = {r: float(np.mean(rates[m_tr & (regs == r)] + th_24 * t_over_e[m_tr & (regs == r)])) for r in REGIONS}
    # Rigorous linear-team fit on 24-25
    Xr24 = np.column_stack([(regs[m_tr] == r).astype(float) for r in REGIONS] + [-tms[m_tr]])
    br24 = np.linalg.lstsq(Xr24, rates[m_tr], rcond=None)[0]
    br_log24 = np.linalg.lstsq(Xr24, np.log(np.maximum(rates[m_tr], 1.0)), rcond=None)[0]
    d25 = {r: float(np.mean(rates[(yrs == 2025) & (regs == r)])) for r in REGIONS}
    eg, er, ed, eo, ev_l = [], [], [], [], []
    for ri, r in enumerate(REGIONS):
        sub = m_te & (regs == r)
        obs = 1000.0 * float(np.sum(cnt[sub])) / float(np.sum(pym[sub]))
        te26 = float(np.mean(t_over_e[sub]))
        tm26 = float(np.mean(tms[sub]))
        eg.append((al_24[r] - th_24 * te26) - obs)
        er.append((br24[ri] - br24[6] * tm26) - obs)
        ed.append(d25[r] - obs)
        eo.append(math.exp(br_log24[ri] - br_log24[6] * tm26) - obs)
        ev_l.append(al_24[r] - obs)
    f2 = {
        "golden": float(np.sqrt(np.mean(np.square(eg)))), "rigorous": float(np.sqrt(np.mean(np.square(er)))),
        "direct": float(np.sqrt(np.mean(np.square(ed)))), "ofs": float(np.sqrt(np.mean(np.square(eo)))),
        "over": float(np.sqrt(np.mean(np.square(ev_l)))),
    }
    return {"golden": golden, "true": d2["true_f2"], "variants": v_dict, "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over, "f2": f2, "theta": th_g}


def solve_step3(d3: dict) -> dict:
    yr, mo, reg, ren_mo, py, ev, pol_mo, sh27 = d3["yr"], d3["mo"], d3["reg"], d3["ren_mo"], d3["py"], d3["ev"], d3["policy_mo"], d3["share_2027"]
    # Recompute exact renewal conversion indicator blindly from (yr, mo, reg, ren_mo, policy_mo)
    m_idx = (yr - 2024) * 12 + (mo - 1)
    conv = np.zeros(len(ev), dtype=float)
    post_pol = np.zeros(len(ev), dtype=float)
    for i in range(len(ev)):
        pm = pol_mo[reg[i]]
        if pm is not None and m_idx[i] >= pm:
            post_pol[i] = 1.0
            rm0 = int(ren_mo[i]) - 1
            fc = pm + ((rm0 - (pm % 12)) % 12)
            if m_idx[i] >= fc:
                conv[i] = 1.0

    def _fit(mask=None, method="pois_add", pooled_base=False, ridge=0.0):
        if mask is None: mask = np.ones(len(ev), dtype=bool)
        rm, cm, pm, em = reg[mask], conv[mask], py[mask], ev[mask]
        if method == "pois_add":
            agg = {}
            for r in REGIONS:
                for c in (0, 1):
                    m = (rm == r) & (cm == c)
                    agg[(r, c)] = (float(np.sum(pm[m])), float(np.sum(em[m])))
            def nll(p):
                al = p[:6]; dl = p[6]
                loss = 0.0
                for ri, r in enumerate(REGIONS):
                    for c in (0, 1):
                        spy, sev = agg[(r, c)]
                        if spy <= 0: continue
                        lam = max(1.0, al[ri] + dl * c) * spy / 1000.0
                        loss += lam - sev * math.log(lam)
                return loss + 0.5 * ridge * (dl ** 2)
            p0 = np.array([22.0] * 6 + [60.0])
            res = minimize(nll, p0, method="BFGS").x
            al, dl = res[:6], float(res[6])
            return {r: float(al[ri] + dl * sh27[r]) for ri, r in enumerate(REGIONS)}, dl
        elif method == "wls_cell":
            rows_x, rows_y, rows_w = [], [], []
            for ri, r in enumerate(REGIONS):
                for c in (0, 1):
                    m = (rm == r) & (cm == c)
                    spy = float(np.sum(pm[m]))
                    if spy < 10.0: continue
                    vec = [1.0 if j == ri else 0.0 for j in range(6)] + [float(c)]
                    rows_x.append(vec); rows_y.append(1000.0 * float(np.sum(em[m])) / spy); rows_w.append(spy)
            X, yv, W = np.array(rows_x), np.array(rows_y), np.diag(rows_w)
            pen = np.zeros(7); pen[6] = ridge
            b = np.linalg.solve(X.T @ W @ X + np.diag(pen), X.T @ W @ yv)
            return {r: float(b[ri] + b[6] * sh27[r]) for ri, r in enumerate(REGIONS)}, float(b[6])
        elif method == "pois_log":
            agg = {}
            for r in REGIONS:
                for c in (0, 1):
                    m = (rm == r) & (cm == c)
                    agg[(r, c)] = (float(np.sum(pm[m])), float(np.sum(em[m])))
            def nll(p):
                al = p[:6]; dl = p[6]
                loss = 0.0
                for ri, r in enumerate(REGIONS):
                    for c in (0, 1):
                        spy, sev = agg[(r, c)]
                        if spy <= 0: continue
                        lam = math.exp(al[ri] + dl * c) * spy / 1000.0
                        loss += lam - sev * math.log(max(lam, 1e-12))
                return loss
            res = minimize(nll, np.array([3.1] * 6 + [1.3]), method="BFGS").x
            al, dl = res[:6], float(res[6])
            return {r: float(math.exp(al[ri]) * (1.0 - sh27[r]) + math.exp(al[ri] + dl) * sh27[r]) for ri, r in enumerate(REGIONS)}, dl
        elif method == "did_2way":
            # Exact diff-in-diff of converted vs unconverted rate across converting regions only
            m_c = cm == 1; m_u = cm == 0
            r_leg = {r: 1000.0 * float(np.sum(em[(rm == r) & m_u])) / max(float(np.sum(pm[(rm == r) & m_u])), 1e-6) for r in REGIONS}
            diffs, wts = [], []
            for r in ("ROSK-SJA", "AARH-MID", "ESBJ-VES"):
                mc = (rm == r) & m_c; mu = (rm == r) & m_u
                if np.sum(mc) > 50 and np.sum(mu) > 50:
                    rc = 1000.0 * float(np.sum(em[mc])) / float(np.sum(pm[mc]))
                    ru = 1000.0 * float(np.sum(em[mu])) / float(np.sum(pm[mu]))
                    diffs.append(rc - ru); wts.append(float(np.sum(pm[mc])))
            dl = float(np.average(diffs, weights=wts))
            return {r: float(r_leg[r] + dl * sh27[r]) for r in REGIONS}, dl
        elif method == "rosk_anchor":
            # Estimate delta strictly from ROSK-SJA (earliest full conversion) & apply to all
            r_leg = {r: 1000.0 * float(np.sum(em[(rm == r) & (cm == 0)])) / max(float(np.sum(pm[(rm == r) & (cm == 0)])), 1e-6) for r in REGIONS}
            mc = (rm == "ROSK-SJA") & (cm == 1); mu = (rm == "ROSK-SJA") & (cm == 0)
            dl = 1000.0 * float(np.sum(em[mc])) / float(np.sum(pm[mc])) - 1000.0 * float(np.sum(em[mu])) / float(np.sum(pm[mu]))
            return {r: float(r_leg[r] + dl * sh27[r]) for r in REGIONS}, dl
        elif method == "aarh_anchor":
            r_leg = {r: 1000.0 * float(np.sum(em[(rm == r) & (cm == 0)])) / max(float(np.sum(pm[(rm == r) & (cm == 0)])), 1e-6) for r in REGIONS}
            mc = (rm == "AARH-MID") & (cm == 1); mu = (rm == "AARH-MID") & (cm == 0)
            dl = 1000.0 * float(np.sum(em[mc])) / float(np.sum(pm[mc])) - 1000.0 * float(np.sum(em[mu])) / float(np.sum(pm[mu]))
            return {r: float(r_leg[r] + dl * sh27[r]) for r in REGIONS}, dl
        elif method == "cohort_mo_wls":
            # Regress region-month aggregate rate on region FE + exact theoretical cohort conversion share f(r,m) (WITHOUT even using individual renewal_month!)
            rx, ry, rw = [], [], []
            for m_i in range(36):
                for ri, r in enumerate(REGIONS):
                    sub = mask & (reg == r) & (m_idx == m_i)
                    spy = float(np.sum(py[sub]))
                    if spy < 5.0: continue
                    pm_r = pol_mo[r]
                    f_sh = 0.0 if (pm_r is None or m_i < pm_r) else min(12, m_i - pm_r + 1) / 12.0
                    rx.append([1.0 if j == ri else 0.0 for j in range(6)] + [f_sh])
                    ry.append(1000.0 * float(np.sum(ev[sub])) / spy); rw.append(spy)
            X, yv, W = np.array(rx), np.array(ry), np.diag(rw)
            b = np.linalg.solve(X.T @ W @ X, X.T @ W @ yv)
            return {r: float(b[ri] + b[6] * sh27[r]) for ri, r in enumerate(REGIONS)}, float(b[6])

    variants = {
        "V_S3_pois_add":       _fit(None, "pois_add", ridge=0.0)[0],
        "V_S3_pois_add_r01":   _fit(None, "pois_add", ridge=0.01)[0],
        "V_S3_wls_cell":       _fit(None, "wls_cell", ridge=0.0)[0],
        "V_S3_wls_ridge":      _fit(None, "wls_cell", ridge=10.0)[0],
        "V_S3_pois_log":       _fit(None, "pois_log")[0],
        "V_S3_did_2way":       _fit(None, "did_2way")[0],
        "V_S3_rosk_anchor":    _fit(None, "rosk_anchor")[0],
        "V_S3_aarh_anchor":    _fit(None, "aarh_anchor")[0],
        "V_S3_cohort_mo_wls":  _fit(None, "cohort_mo_wls")[0],
        "V_S3_yr2425_only":    _fit(yr <= 2025, "pois_add")[0],
        "V_S3_yr2526_only":    _fit(yr >= 2025, "pois_add")[0],
        "V_S3_h2_2025_2026":   _fit(m_idx >= 18, "pois_add")[0],
        "V_S3_no_esbj_fit":    _fit(reg != "ESBJ-VES", "pois_add")[0],  #Wait: ESBJ needs alpha -> fit delta without ESBJ
        "V_S3_h1_2026_2425":   _fit(m_idx < 30, "pois_add")[0],
    }
    # Fix V_S3_no_esbj_fit cleanly (train delta without ESBJ-VES, evaluate ESBJ legacy base on pre-cutover!)
    r_leg_all = {r: 1000.0 * float(np.sum(ev[(reg == r) & (conv == 0)])) / float(np.sum(py[(reg == r) & (conv == 0)])) for r in REGIONS}
    _, dl_no_esbj = _fit(reg != "ESBJ-VES", "did_2way")
    variants["V_S3_no_esbj_fit"] = {r: float(r_leg_all[r] + dl_no_esbj * sh27[r]) for r in REGIONS}
    golden, dl_g = _fit(None, "pois_add")

    # Wrong shortcuts:
    # direct: 2026 full-year observed rate carried forward unchanged
    direct = {r: 1000.0 * float(np.sum(ev[(yr == 2026) & (reg == r)])) / float(np.sum(py[(yr == 2026) & (reg == r)])) for r in REGIONS}
    # rigorous: H2-2026 post-policy run-rate carried forward unchanged (misses ESBJ-VES's 25% -> 87.5% staggered renewal ramp!)
    rigorous = {r: 1000.0 * float(np.sum(ev[(m_idx >= 30) & (reg == r)])) / float(np.sum(py[(m_idx >= 30) & (reg == r)])) for r in REGIONS}
    # ofs: instant policy-date step DiD (post_pol dummy ignoring staggered renewal anniversary!) -> severely attenuates delta_bio AND misprojects ESBJ-VES/AALB-NOR!
    # Wait: let's compute exact instant-step DiD on ESBJ/AARH/ROSK!
    rows_x, rows_y, rows_w = [], [], []
    for ri, r in enumerate(REGIONS):
        for pp in (0, 1):
            m = (reg == r) & (post_pol == pp)
            spy = float(np.sum(py[m]))
            if spy < 10.0: continue
            rows_x.append([1.0 if j == ri else 0.0 for j in range(6)] + [float(pp)])
            rows_y.append(1000.0 * float(np.sum(ev[m])) / spy); rows_w.append(spy)
    X_o, y_o, W_o = np.array(rows_x), np.array(rows_y), np.diag(rows_w)
    b_o = np.linalg.solve(X_o.T @ W_o @ X_o, X_o.T @ W_o @ y_o)
    # Apply instant step to 2027 (ESBJ-VES=1.0, ROSK=1.0, AARH=1.0, AALB=0.5 for H2-2027) -> Wait: b_o[6] is attenuated, let's check ESBJ-VES vs AALB-NOR!
    # Even better: ofs fits instant policy-date jump specifically on ESBJ-VES's own H2-2026 post-minus-pre (seeing only 25% of jump = +16 instead of +64 -> ESBJ stays ~39 vs 79!)
    dl_esbj_h2 = 1000.0 * float(np.sum(ev[(reg == "ESBJ-VES") & (m_idx >= 30)])) / float(np.sum(py[(reg == "ESBJ-VES") & (m_idx >= 30)])) - r_leg_all["ESBJ-VES"]
    ofs = {}
    for r in REGIONS:
        if r == "ESBJ-VES":
            ofs[r] = r_leg_all[r] + dl_esbj_h2 * 1.0  # treats H2-2026 jump as full post-policy effect!
        elif r == "AALB-NOR":
            ofs[r] = r_leg_all[r] + dl_esbj_h2 * 0.5
        else:
            ofs[r] = r_leg_all[r] + dl_g * sh27[r]
    # over: applies 100% immediate steady-state BIOSIMILAR hazard to EVERY region with ANY 2027 migration (including AALB-NOR's July-2027 rollout AND KOBE/ODEN? Just AALB-NOR 100% instead of 12.5% -> flips AALB-NOR!)
    over = {r: float(r_leg_all[r] + dl_g * (1.0 if pol_mo[r] is not None else 0.0)) for r in REGIONS}

    # F3 out-of-time: train on 2024-2025, score 2026 half-year x converting-region rates (AARH-MID, ROSK-SJA, ESBJ-VES)!
    m_tr = yr <= 2025
    _, dl_24 = _fit(m_tr, "pois_add")
    al_24 = {r: 1000.0 * float(np.sum(ev[m_tr & (reg == r) & (conv == 0)])) / float(np.sum(py[m_tr & (reg == r) & (conv == 0)])) for r in REGIONS}
    d25 = {r: 1000.0 * float(np.sum(ev[(yr == 2025) & (reg == r)])) / float(np.sum(py[(yr == 2025) & (reg == r)])) for r in REGIONS}
    h2_25 = {r: 1000.0 * float(np.sum(ev[(m_idx >= 18) & (m_idx < 24) & (reg == r)])) / float(np.sum(py[(m_idx >= 18) & (m_idx < 24) & (reg == r)])) for r in REGIONS}
    eg, er, ed, eo, ev_l = [], [], [], [], []
    for r in ("AARH-MID", "ROSK-SJA", "ESBJ-VES"):
        for h_start in (24, 30):
            sub = (reg == r) & (m_idx >= h_start) & (m_idx < h_start + 6)
            obs = 1000.0 * float(np.sum(ev[sub])) / float(np.sum(py[sub]))
            pm_r = pol_mo[r]
            f_sh = float(np.mean([0.0 if (pm_r is None or mi < pm_r) else min(12, mi - pm_r + 1) / 12.0 for mi in range(h_start, h_start + 6)]))
            is_p = float(np.mean([1.0 if (pm_r is not None and mi >= pm_r) else 0.0 for mi in range(h_start, h_start + 6)]))
            eg.append((al_24[r] + dl_24 * f_sh) - obs)
            er.append(h2_25[r] - obs)
            ed.append(d25[r] - obs)
            eo.append((al_24[r] + dl_esbj_h2 * is_p) - obs)
            ev_l.append((al_24[r] + dl_24 * is_p) - obs)
    f3 = {
        "golden": float(np.sqrt(np.mean(np.square(eg)))), "rigorous": float(np.sqrt(np.mean(np.square(er)))),
        "direct": float(np.sqrt(np.mean(np.square(ed)))), "ofs": float(np.sqrt(np.mean(np.square(eo)))),
        "over": float(np.sqrt(np.mean(np.square(ev_l)))),
    }
    return {"golden": golden, "true": d3["true_f3"], "variants": variants, "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over, "f3": f3, "delta": dl_g}


def run_core():
    d1, d2, d3 = generate_step1_data(), generate_step2_data(), generate_step3_data()
    r1, r2, r3 = solve_step1(d1), solve_step2(d2), solve_step3(d3)
    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    truth_mem = combine_tot(r1["true"], r2["true"], r3["true"])
    gold_mem = combine_tot(g1, g2, g3)
    dir_mem = combine_tot(r1["direct"], r2["direct"], r3["direct"])
    rig_mem = combine_tot(r1["rigorous"], r2["rigorous"], r3["rigorous"])
    gold_sig = call_sig(gold_mem)

    print("=== AG_TASK8 v2 (DRPDN Denmark) CORE DIAGNOSTICS ===")
    print(f"S2 theta_hat={r2['theta']:.2f} (true 140.0), S3 delta_hat={r3['delta']:.2f} (true 64.0)")
    print("\nRegion   |  F1_g (rig, dir, ofs, ov) |  F2_g (rig, dir, ofs, ov) |  F3_g (rig, dir, ofs, ov) | Tot_g (Truth) | Verdict")
    for r in REGIONS:
        print(
            f"{r:8s} | {g1[r]:5.1f} ({r1['rigorous'][r]:4.1f},{r1['direct'][r]:4.1f},{r1['ofs'][r]:4.1f},{r1['over'][r]:4.1f}) "
            f"| {g2[r]:5.1f} ({r2['rigorous'][r]:4.1f},{r2['direct'][r]:4.1f},{r2['ofs'][r]:4.1f},{r2['over'][r]:4.1f}) "
            f"| {g3[r]:5.1f} ({r3['rigorous'][r]:4.1f},{r3['direct'][r]:4.1f},{r3['ofs'][r]:4.1f},{r3['over'][r]:4.1f}) "
            f"| {gold_mem[r]:6.1f} ({truth_mem[r]:6.1f}) | {classify_reg(gold_mem[r])}"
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
    for nm, fd in [("F1 (2026 cyc RMSE)", f1), ("F2 (2026 enr RMSE)", f2), ("F3 (2026 ren RMSE)", f3)]:
        print(f"  {nm:20s}: " + ", ".join(f"{k}={v:.2f} ({v/fd['golden']:.2f}x)" for k, v in fd.items()))
    print(f"  Composite: direct={comp('direct'):.2f}x, rigorous={comp('rigorous'):.2f}x, ofs={comp('ofs'):.2f}x, over={comp('over'):.2f}x")

    lattice = {}
    for bits in itertools.product([False, True], repeat=3):
        key = "+".join(s for s, b in zip(["S1", "S2", "S3"], bits) if b) or "none"
        lattice[key] = combine_tot(r1["rigorous"] if bits[0] else g1, r2["rigorous"] if bits[1] else g2, r3["rigorous"] if bits[2] else g3)

    print("\n=== ae23e84 MULTI-UNIT SCALAR SETTING-GRID GUARD ===")
    grid_scales = np.linspace(0.25, 2.50, 451)
    def check_grid(label, base_map, g_map, fam_maps, rs):
        bands = {}
        for r in rs:
            vs = [m[r] for m in fam_maps]
            lo, hi = min(vs + [g_map[r]]), max(vs + [g_map[r]])
            pad = max(0.25 * (hi - lo), 1.5)
            bands[r] = (lo - pad, hi + pad)
        max_in = max(sum(1 for r in rs if bands[r][0] <= sc * base_map[r] <= bands[r][1]) for sc in grid_scales)
        print(f"  {label:28s}: max_in = {max_in} / {len(rs)}  ({'PASS' if max_in <= 1 else 'FAIL'})")
        return max_in

    ae_ok = True
    for lbl, rm, gm, fm, rs in [
        ("S1_direct_raw_scale",     r1["direct"],   g1, v1_maps, ["KOBE-HOV", "ROSK-SJA"]),
        ("S1_rigorous_lin_scale",   r1["rigorous"], g1, v1_maps, ["KOBE-HOV", "ROSK-SJA"]),
        ("S1_ofs_bin_scale",        r1["ofs"],      g1, v1_maps, ["KOBE-HOV", "ROSK-SJA"]),
        ("S1_over_cliff_scale",     r1["over"],     g1, v1_maps, ["KOBE-HOV", "ROSK-SJA"]),
        ("S2_direct_2026_scale",    r2["direct"],   g2, v2_maps, ["ODEN-SYD", "AALB-NOR"]),
        ("S2_rigorous_prop_scale",  r2["rigorous"], g2, v2_maps, ["ODEN-SYD", "AALB-NOR"]),
        ("S2_ofs_logprop_scale",    r2["ofs"],      g2, v2_maps, ["ODEN-SYD", "AALB-NOR"]),
        ("S2_over_noout_scale",     r2["over"],     g2, v2_maps, ["ODEN-SYD", "AALB-NOR"]),
        ("S3_direct_2026_scale",    r3["direct"],   g3, v3_maps, ["ESBJ-VES", "ROSK-SJA"]),
        ("S3_rigorous_h2_scale",    r3["rigorous"], g3, v3_maps, ["ESBJ-VES", "ROSK-SJA"]),
        ("S3_ofs_step_scale",       r3["ofs"],      g3, v3_maps, ["ESBJ-VES", "ROSK-SJA"]),
        ("S3_over_inst100_scale",   r3["over"],     g3, v3_maps, ["AALB-NOR", "ROSK-SJA"]),
    ]:
        ae_ok &= (check_grid(lbl, rm, gm, fm, rs) <= 1)
    print(f"  ae23e84 overall: {'PASS' if ae_ok else 'FAIL'}\n")

    gen_s1 = {r: 0.70 * r1["direct"][r] + 0.30 * g1[r] for r in REGIONS}
    gen_s2 = {r: 0.70 * r2["direct"][r] + 0.30 * g2[r] for r in REGIONS}
    gen_s3 = {r: 0.70 * r3["direct"][r] + 0.30 * g3[r] for r in REGIONS}
    hedge_s1 = {r: 0.50 * r1["rigorous"][r] + 0.50 * g1[r] for r in REGIONS}
    hedge_s2 = {r: 0.50 * r2["rigorous"][r] + 0.50 * g2[r] for r in REGIONS}
    hedge_s3 = {r: 0.50 * r3["rigorous"][r] + 0.50 * g3[r] for r in REGIONS}

    def make_fig(fid, step_name, ext, gm, fms, rigm, dirm, genm, hedgem, cutm, sid, pad_fl=1.5):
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
        make_fig("S1_KOBE_f1", "Step1", lambda m: m["KOBE-HOV"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["rigorous"], "S1"),
        make_fig("S1_ROSK_f1", "Step1", lambda m: m["ROSK-SJA"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["rigorous"], "S1"),
        make_fig("S2_ODEN_f2", "Step2", lambda m: m["ODEN-SYD"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["rigorous"], "S2"),
        make_fig("S2_AALB_f2", "Step2", lambda m: m["AALB-NOR"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["rigorous"], "S2"),
        make_fig("S3_ESBJ_f3", "Step3", lambda m: m["ESBJ-VES"], g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["rigorous"], "S3"),
        make_fig("S3_AALB_f3", "Step3", lambda m: m["AALB-NOR"], g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["rigorous"], "S3"),
    ]

    spec = {
        "task": "ag_task8",
        "rubric": "v6",
        "call": "lines",
        "members": {
            r: {
                "lines": [LINE_RATE],
                "truth": truth_mem[r],
                "golden": gold_mem[r],
                "family": [fm[r] for fm in fam_list],
                "routes": {"direct": dir_mem[r], "rigorous": rig_mem[r]},
            }
            for r in REGIONS
        },
        "stumps": {
            "S1": {
                "axis": "against",
                "opens": "ROSK-SJA",
                "said_out_loud": "Adverse discontinuation accelerates sharply across consecutive titrated refill cycles 4 to 6, so raw regional averages, linear-in-cycle models, and binary repeat indicators understate KOBE-HOV as its cohort ages into high cycles in 2027.",
                "steps_left": 4,
                "precedents": ["L21", "L11", "L03"],
                "sides": {"over": combine_tot(r1["over"], g2, g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(r1["ofs"], g2, g3),
                    "figures": {"S1_KOBE_f1": r1["ofs"]["KOBE-HOV"], "S1_ROSK_f1": r1["ofs"]["ROSK-SJA"]},
                },
            },
            "S2": {
                "axis": "who",
                "opens": "ODEN-SYD",
                "said_out_loud": "Each clinical pharmacist outreach team resolves a fixed absolute count of impending lapses per year rather than a fixed percentage of panel size, so doubling ODEN-SYD enrollment on one team dilutes protection and pushes ODEN-SYD above 160.",
                "steps_left": 4,
                "precedents": ["L14", "L17", "L23"],
                "sides": {"over": combine_tot(g1, r2["over"], g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, r2["ofs"], g3),
                    "figures": {"S2_ODEN_f2": r2["ofs"]["ODEN-SYD"], "S2_AALB_f2": r2["ofs"]["AALB-NOR"]},
                },
            },
            "S3": {
                "axis": "when",
                "opens": "ESBJ-VES",
                "said_out_loud": "Formulary conversion to generic pens happens strictly on each patient's annual renewal anniversary month, so ESBJ-VES's July-2026 rollout only exposed 25% of H2-2026 patient-days versus 87.5% in 2027, hiding ESBJ-VES below 160 under 2026 or H2-2026 run-rates.",
                "steps_left": 4,
                "precedents": ["L07", "L39", "L82"],
                "sides": {"over": combine_tot(g1, g2, r3["over"])},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, g2, r3["ofs"]),
                    "figures": {"S3_ESBJ_f3": r3["ofs"]["ESBJ-VES"], "S3_AALB_f3": r3["ofs"]["AALB-NOR"]},
                },
            },
        },
        "steps": {
            "Step1": {"title": "Cumulative Multi-Cycle Adverse Discontinuation Rate F1 (per 1,000 py)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Outreach-Adjusted Routine Lapsing Rate F2 at 2027 Panel Size (per 1,000 py)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Renewal-Cohort Formulary Conversion Discontinuation Rate F3 (per 1,000 py)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "lattice": lattice,
        "falsification": {
            "check": "Composite native-unit out-of-time 2026 falsification across high-cycle intolerance (F1), panel-size/team outreach shifts (F2), and staggered renewal ramp months (F3)",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.00,
            "rivals": {"direct": comp("direct"), "rigorous": comp("rigorous"), "ofs": comp("ofs"), "over": comp("over")},
        },
        "run_routes": {
            "generous": combine_tot(gen_s1, gen_s2, gen_s3),
            "calibrated": {"none": "Zero shipped files observe 2027 persistence rates; all checks use 2024-2026 out-of-time slices."},
            "hedge": combine_tot(hedge_s1, hedge_s2, hedge_s3),
            "hedge:40_60": {r: 0.40 * rig_mem[r] + 0.60 * gold_mem[r] for r in REGIONS},
            "hedge:60_40": {r: 0.60 * rig_mem[r] + 0.40 * gold_mem[r] for r in REGIONS},
            "cutoff": combine_tot(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
            "cutoff:pool_all": combine_tot(r1["ofs"], r2["ofs"], r3["ofs"]),
        },
    }

    rc = corelib.run(spec)
    mm = min_margin(gold_mem)
    audit_ok = (rc == 0 and cart_flips == 0 and ae_ok and cart_min_margin >= 4.0)
    print(f"AUDIT {'PASS' if audit_ok else 'FAIL'}  rc={rc}, cart_flips={cart_flips}, min_margin={mm:.2f}, cart_min_margin={cart_min_margin:.2f}, ae23e84={'PASS' if ae_ok else 'FAIL'}")
    sys.exit(0 if audit_ok else 1)


if __name__ == "__main__":
    run_core()
