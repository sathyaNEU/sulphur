#!/usr/bin/env python3
"""
ag_task2 v2 core mathematical proof (Level 5, 3 zero-build open lessons, 3 distinct axes).

World: Finnish Municipal Statistics and Register Office (FMSRO), Finland (EUR).
Domain: survey-research-official-statistics / census-register-administrative-data-quality / etl.
Statutory rule (FMSRO-REG-2027):
  Each region's conformed 2027 Active Employment Base (k FTE) is the additive sum of three
  strictly mutually exclusive employment registers:
    Total_r = E1_r (Corporate Payroll) + E2_r (Micro/Self-Employed Panel) + E3_r (Public/Non-Profit Core)
  Allocation: Fixed EUR 300.0M 2027 Municipal Register Modernization Fund allocated strictly
  in proportion to conformed Total_r / sum_k Total_k, with statutory Grant Tiers (inclusive):
    TIER_1_EXPANSION   >= 120.0 k FTE
    TIER_2_STANDARD     85.0 to < 120.0 k FTE
    TIER_3_MAINTENANCE  < 85.0 k FTE

Three independent hard steps (zero-build open lessons on 3 distinct axes):
  Step 1 (who -> recorded_at_billing_location):
    Centralized HQ / national payroll-bureau billing distortion (incl. 2025 TILI-KESKUS migration
    to UUSI-HEL) + closed legacy directory sites + nonlinear HQ concentration vs active branches,
    calibrated via stratified workplace-location reconciliation survey.
  Step 2 (when -> survey_design_change):
    Q3 2025 rotating-panel enumeration-area survey redesign (CAPI_4WK -> WEB_FIRST_1WK) with
    heterogeneous urban/rural stratum mode drops + steeper web rotation-group fatigue (W1..W5),
    bridged back to statutory Wave-1 CAPI_4WK standard via 2025Q3-Q4 randomized parallel bridge.
  Step 3 (against -> level_and_mix_from_two_sources):
    100% complete Municipal Treasury headcount frame (region x institution_group) combined with
    partial e-HR detailed sub-register whose asynchronous onboarding coverage correlates in
    opposite directions with core-statutory shares across institution groups (Simpson coverage bias).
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

SEED = 2021
REGIONS = ("UUSI-HEL", "PIRK-TAM", "VARS-TUR", "POHJ-OUL", "KESK-JYV", "LAPL-ROV")
REGION_NAMES = {
    "UUSI-HEL": "Uusimaa Metro",
    "PIRK-TAM": "Pirkanmaa",
    "VARS-TUR": "Southwest Finland",
    "POHJ-OUL": "North Ostrobothnia",
    "KESK-JYV": "Central Finland",
    "LAPL-ROV": "Lapland",
}
FUND_EUR_M = 300.0
LINE_T1 = 120.0
LINE_T2 = 85.0

SECTORS = ("RETAIL_LOG", "FOREST_IND", "SERVICES_TECH")
INST_GROUPS = ("HEALTH_WELFARE", "EDUCATION_RESEARCH", "MUNICIPAL_ADMIN", "PUBLIC_UTILITIES")


def classify_tier(v: float, t1: float = LINE_T1, t2: float = LINE_T2) -> str:
    if v >= t1:
        return "TIER_1_EXPANSION"
    if v >= t2:
        return "TIER_2_STANDARD"
    return "TIER_3_MAINTENANCE"


def classify_tiers(totals: dict[str, float], t1: float = LINE_T1, t2: float = LINE_T2) -> dict[str, str]:
    return {r: classify_tier(float(totals[r]), t1, t2) for r in REGIONS}


def call_sig(totals: dict[str, float]) -> str:
    t = classify_tiers(totals)
    g1 = ",".join(sorted(r for r in REGIONS if t[r] == "TIER_1_EXPANSION"))
    g2 = ",".join(sorted(r for r in REGIONS if t[r] == "TIER_2_STANDARD"))
    g3 = ",".join(sorted(r for r in REGIONS if t[r] == "TIER_3_MAINTENANCE"))
    return f"T1:[{g1}]|T2:[{g2}]|T3:[{g3}]"


def combine_tot(m1: dict[str, float], m2: dict[str, float], m3: dict[str, float]) -> dict[str, float]:
    return {r: float(m1[r]) + float(m2[r]) + float(m3[r]) for r in REGIONS}


def allocate_fund(totals: dict[str, float], fund_m: float = FUND_EUR_M) -> dict[str, float]:
    s = sum(float(totals[r]) for r in REGIONS)
    return {r: fund_m * float(totals[r]) / s for r in REGIONS}


def min_margin(totals: dict[str, float], t1: float = LINE_T1, t2: float = LINE_T2) -> float:
    return min(min(abs(float(totals[r]) - t1), abs(float(totals[r]) - t2)) for r in REGIONS)


# ---------------------------------------------------------------------------
# Data Generators (identical DGP used by pack.py and core.py)
# ---------------------------------------------------------------------------

def generate_step1_data(seed: int = SEED + 101):
    """Corporate Incomes Register + Workplace Directory + Stratified Site Reconciliation."""
    rng = np.random.default_rng(seed)
    n_single = 1550
    n_multi = 1100

    single_reg_probs = np.array([0.07, 0.23, 0.14, 0.19, 0.20, 0.17])
    single_reg_probs /= single_reg_probs.sum()
    single_mean_fte = {
        "UUSI-HEL": 38.0, "PIRK-TAM": 68.0, "VARS-TUR": 42.0,
        "POHJ-OUL": 58.0, "KESK-JYV": 60.0, "LAPL-ROV": 52.0,
    }

    employers = []
    sites = []
    recon = []
    emp_id_counter = 10001
    site_id_counter = 50001

    s_regs = rng.choice(REGIONS, size=n_single, p=single_reg_probs)
    s_secs = rng.choice(SECTORS, size=n_single, p=[0.36, 0.32, 0.32])
    for i in range(n_single):
        eid = f"FI-EMP-{emp_id_counter:05d}"
        emp_id_counter += 1
        r = str(s_regs[i])
        sec = str(s_secs[i])
        fte_2026 = float(np.clip(rng.lognormal(math.log(single_mean_fte[r]) - 0.18, 0.52), 8.0, 240.0))
        fte_2025 = float(fte_2026 * rng.uniform(0.94, 1.05))
        fte_2024 = float(fte_2025 * rng.uniform(0.94, 1.05))
        employers.append({
            "employer_id": eid, "sector": sec, "is_multi": 0,
            "hq_district": r, "filing_district_2024": r, "filing_district_2025": r, "filing_district_2026": r,
            "payroll_channel": "DIRECT_LOCAL", "fte_2024": fte_2024, "fte_2025": fte_2025, "fte_2026": fte_2026,
            "in_recon": 0,
        })
        sid = f"WS-{site_id_counter:06d}"
        site_id_counter += 1
        flr = float(np.clip(fte_2026 * rng.uniform(18.0, 32.0), 120.0, 9500.0))
        sites.append({
            "site_id": sid, "employer_id": eid, "site_district": r,
            "site_role": "SINGLE_SITE", "site_status": "ACTIVE", "floor_sqm": flr,
            "true_fte_2026": fte_2026,
        })
        if rng.random() < 0.24:
            sid_c = f"WS-{site_id_counter:06d}"
            site_id_counter += 1
            r_c = str(rng.choice(REGIONS, p=[0.10, 0.10, 0.45, 0.12, 0.12, 0.11]))
            sites.append({
                "site_id": sid_c, "employer_id": eid, "site_district": r_c,
                "site_role": "BRANCH", "site_status": "CLOSED", "floor_sqm": float(rng.uniform(250.0, 1400.0)),
                "true_fte_2026": 0.0,
            })

    hq_probs = np.array([0.62, 0.20, 0.05, 0.06, 0.04, 0.03])
    branch_probs_by_sec = {
        "RETAIL_LOG":    np.array([0.04, 0.18, 0.09, 0.18, 0.29, 0.22]),
        "FOREST_IND":    np.array([0.02, 0.15, 0.06, 0.18, 0.35, 0.24]),
        "SERVICES_TECH": np.array([0.11, 0.22, 0.13, 0.24, 0.19, 0.11]),
    }
    for k in branch_probs_by_sec:
        branch_probs_by_sec[k] /= branch_probs_by_sec[k].sum()

    B0_HQ, B1_HQ, B2_TECH, B3_FOR = 0.60, -0.75, 0.62, -0.32
    GAMMA_FLR = 0.85

    m_hqs = rng.choice(REGIONS, size=n_multi, p=hq_probs)
    m_secs = rng.choice(SECTORS, size=n_multi, p=[0.38, 0.34, 0.28])
    for i in range(n_multi):
        eid = f"FI-EMP-{emp_id_counter:05d}"
        emp_id_counter += 1
        hq_r = str(m_hqs[i])
        sec = str(m_secs[i])
        n_br = int(rng.integers(2, 9))
        n_closed = int(rng.integers(1, 5))

        fte_2026 = float(np.clip(rng.lognormal(math.log(92.0 + 13.0 * n_br) - 0.15, 0.48), 26.0, 820.0))
        fte_2025 = float(fte_2026 * rng.uniform(0.95, 1.05))
        fte_2024 = float(fte_2025 * rng.uniform(0.95, 1.05))

        u_ch = rng.random()
        if u_ch < 0.56:
            ch = "CONSOLIDATED_HQ"
            fd24 = fd25 = fd26 = hq_r
        elif u_ch < 0.84:
            ch = "TILI_KESKUS_BUREAU"
            fd24 = hq_r
            fd25 = fd26 = "UUSI-HEL"
        else:
            ch = "REGIONAL_HUB"
            fd24 = fd25 = fd26 = hq_r

        eta_hq = (
            B0_HQ
            + B1_HQ * math.log(float(n_br))
            + B2_TECH * (1.0 if sec == "SERVICES_TECH" else 0.0)
            + B3_FOR * (1.0 if sec == "FOREST_IND" else 0.0)
            + float(rng.normal(0.0, 0.14))
        )
        s_hq = 1.0 / (1.0 + math.exp(-eta_hq))
        hq_fte = fte_2026 * s_hq
        rem_fte = fte_2026 - hq_fte

        b_regs = rng.choice(REGIONS, size=n_br, p=branch_probs_by_sec[sec])
        b_flrs = rng.lognormal(math.log(620.0), 0.55, size=n_br)
        w_raw = np.power(b_flrs, GAMMA_FLR) * rng.lognormal(0.0, 0.09, size=n_br)
        w_norm = w_raw / w_raw.sum()
        b_ftes = rem_fte * w_norm

        in_recon = 1 if (fte_2026 >= 175.0 or rng.random() < 0.36) else 0
        employers.append({
            "employer_id": eid, "sector": sec, "is_multi": 1,
            "hq_district": hq_r, "filing_district_2024": fd24, "filing_district_2025": fd25, "filing_district_2026": fd26,
            "payroll_channel": ch, "fte_2024": fte_2024, "fte_2025": fte_2025, "fte_2026": fte_2026,
            "in_recon": in_recon, "n_active_branches": n_br,
        })

        sid_hq = f"WS-{site_id_counter:06d}"
        site_id_counter += 1
        hq_flr = float(np.clip(hq_fte * rng.uniform(16.0, 26.0), 180.0, 14000.0))
        sites.append({
            "site_id": sid_hq, "employer_id": eid, "site_district": hq_r,
            "site_role": "HEAD_OFFICE", "site_status": "ACTIVE", "floor_sqm": hq_flr,
            "true_fte_2026": float(hq_fte),
        })
        if in_recon:
            recon.append({
                "employer_id": eid, "site_id": sid_hq, "site_district": hq_r,
                "site_role": "HEAD_OFFICE", "site_status": "ACTIVE", "floor_sqm": hq_flr,
                "verified_fte_2026": float(hq_fte),
            })

        for b_idx in range(n_br):
            sid_b = f"WS-{site_id_counter:06d}"
            site_id_counter += 1
            sites.append({
                "site_id": sid_b, "employer_id": eid, "site_district": str(b_regs[b_idx]),
                "site_role": "BRANCH", "site_status": "ACTIVE", "floor_sqm": float(b_flrs[b_idx]),
                "true_fte_2026": float(b_ftes[b_idx]),
            })
            if in_recon:
                recon.append({
                    "employer_id": eid, "site_id": sid_b, "site_district": str(b_regs[b_idx]),
                    "site_role": "BRANCH", "site_status": "ACTIVE", "floor_sqm": float(b_flrs[b_idx]),
                    "verified_fte_2026": float(b_ftes[b_idx]),
                })

        closed_probs = np.array([0.10, 0.20, 0.21, 0.13, 0.13, 0.23])
        for _ in range(n_closed):
            sid_c = f"WS-{site_id_counter:06d}"
            site_id_counter += 1
            r_c = str(rng.choice(REGIONS, p=closed_probs))
            c_flr = float(rng.uniform(400.0, 2200.0))
            sites.append({
                "site_id": sid_c, "employer_id": eid, "site_district": r_c,
                "site_role": "BRANCH", "site_status": "CLOSED", "floor_sqm": c_flr,
                "true_fte_2026": 0.0,
            })
            if in_recon:
                recon.append({
                    "employer_id": eid, "site_id": sid_c, "site_district": r_c,
                    "site_role": "BRANCH", "site_status": "CLOSED", "floor_sqm": c_flr,
                    "verified_fte_2026": 0.0,
                })

    return {"employers": employers, "sites": sites, "recon": recon}


def generate_step2_data(seed: int = SEED + 202):
    """Quarterly Micro-Enterprise Rotating-Panel Enumeration-Area Survey (2024Q1-2026Q4, 28,800 EA segments).
    Each row is one sampled enumeration-area (EA) panel segment covering n_hh = 14-22 interviewed households,
    recording observed active micro-enterprise FTE count ~ Poisson(n_hh * mu_obs).
    """
    rng = np.random.default_rng(seed)
    # 2027 working-age household frame (thousands of households) by region & urbanicity stratum
    pop_frame_2027 = {
        "UUSI-HEL": {"METRO_CORE": 215.0, "REGIONAL_RURAL": 15.0},   # 93% METRO
        "PIRK-TAM": {"METRO_CORE": 130.0, "REGIONAL_RURAL": 90.0},   # 59% METRO
        "VARS-TUR": {"METRO_CORE": 100.0, "REGIONAL_RURAL": 55.0},   # 65% METRO
        "POHJ-OUL": {"METRO_CORE": 25.0,  "REGIONAL_RURAL": 225.0},  # 90% RURAL
        "KESK-JYV": {"METRO_CORE": 30.0,  "REGIONAL_RURAL": 180.0},  # 86% RURAL
        "LAPL-ROV": {"METRO_CORE": 12.0,  "REGIONAL_RURAL": 228.0},  # 95% RURAL
    }
    base_rate = {
        "UUSI-HEL": 0.125, "PIRK-TAM": 0.135, "VARS-TUR": 0.125,
        "POHJ-OUL": 0.122, "KESK-JYV": 0.145, "LAPL-ROV": 0.158,
    }
    reg_log_trend = {
        "UUSI-HEL": 0.002, "PIRK-TAM": 0.009, "VARS-TUR": -0.002,
        "POHJ-OUL": 0.048, "KESK-JYV": 0.007, "LAPL-ROV": 0.014,
    }
    strat_mult = {"METRO_CORE": 0.94, "REGIONAL_RURAL": 1.04}
    q_seas = {1: 0.97, 2: 1.03, 3: 1.04, 4: 0.96}

    MODE_MULT = {
        ("CAPI_4WK", "METRO_CORE"): 1.00,
        ("CAPI_4WK", "REGIONAL_RURAL"): 1.00,
        ("WEB_FIRST_1WK", "METRO_CORE"): 0.94,
        ("WEB_FIRST_1WK", "REGIONAL_RURAL"): 0.50,
    }
    WAVE_MULT = {
        "CAPI_4WK":      {1: 1.00, 2: 0.98, 3: 0.96, 4: 0.94, 5: 0.93},
        "WEB_FIRST_1WK": {1: 1.00, 2: 0.91, 3: 0.83, 4: 0.76, 5: 0.70},
    }

    rows = []
    n_ea_per_reg_q = 400  # 400 x 6 x 12 = 28,800 EA segments (~518,000 household interviews!)
    quarters = [(y, q) for y in (2024, 2025, 2026) for q in (1, 2, 3, 4)]

    true_e2 = {}
    for r in REGIONS:
        tot_r = 0.0
        for st, pop_k in pop_frame_2027[r].items():
            q_rates = [base_rate[r] * math.exp(reg_log_trend[r] * q_idx) * strat_mult[st] * q_seas[q]
                       for q_idx, (y, q) in enumerate(quarters) if y == 2026]
            tot_r += pop_k * float(np.mean(q_rates))
        true_e2[r] = tot_r

    seg_id = 200001
    for q_idx, (yr, qtr) in enumerate(quarters):
        for r in REGIONS:
            pop_m = pop_frame_2027[r]["METRO_CORE"]
            pop_r = pop_frame_2027[r]["REGIONAL_RURAL"]
            p_metro = pop_m / (pop_m + pop_r)
            s_metro = float(np.clip(p_metro, 0.25, 0.75))
            n_m = int(round(n_ea_per_reg_q * s_metro))
            n_r = n_ea_per_reg_q - n_m
            for st, n_st in (("METRO_CORE", n_m), ("REGIONAL_RURAL", n_r)):
                waves = rng.integers(1, 6, size=n_st)
                n_hhs = rng.integers(14, 23, size=n_st)  # mean 18 households per EA segment
                is_web = np.zeros(n_st, dtype=int)
                if q_idx in (6, 7):
                    is_web = (rng.random(n_st) >= 0.50).astype(int)
                elif q_idx >= 8:
                    is_web[:] = 1

                true_p = base_rate[r] * math.exp(reg_log_trend[r] * q_idx) * strat_mult[st] * q_seas[qtr]
                w_arr = np.array([
                    MODE_MULT[("WEB_FIRST_1WK" if iw else "CAPI_4WK", st)]
                    * WAVE_MULT["WEB_FIRST_1WK" if iw else "CAPI_4WK"][int(w)]
                    for iw, w in zip(is_web, waves)
                ])
                lam_ea = n_hhs * true_p * w_arr
                y_active = rng.poisson(lam_ea).astype(int)
                for j in range(n_st):
                    rows.append((
                        seg_id, yr, qtr, q_idx, r, st,
                        "WEB_FIRST_1WK" if is_web[j] else "CAPI_4WK",
                        int(waves[j]), int(n_hhs[j]), int(y_active[j]),
                    ))
                    seg_id += 1

    return {"rows": rows, "pop_frame_2027": pop_frame_2027, "true_e2": true_e2}


def generate_step3_data(seed: int = SEED + 303):
    """Complete Municipal Treasury Headcount Frame + Partial e-HR Detailed Sub-Register."""
    rng = np.random.default_rng(seed)

    frame_2026 = {
        "UUSI-HEL": {"HEALTH_WELFARE": 8.0,  "EDUCATION_RESEARCH": 7.0,  "MUNICIPAL_ADMIN": 10.0, "PUBLIC_UTILITIES": 12.0},
        "PIRK-TAM": {"HEALTH_WELFARE": 24.0, "EDUCATION_RESEARCH": 22.0, "MUNICIPAL_ADMIN": 10.0, "PUBLIC_UTILITIES": 10.0},
        "VARS-TUR": {"HEALTH_WELFARE": 5.0,  "EDUCATION_RESEARCH": 4.5,  "MUNICIPAL_ADMIN": 16.0, "PUBLIC_UTILITIES": 20.5},
        "POHJ-OUL": {"HEALTH_WELFARE": 19.5, "EDUCATION_RESEARCH": 17.5, "MUNICIPAL_ADMIN": 9.0,  "PUBLIC_UTILITIES": 10.0},
        "KESK-JYV": {"HEALTH_WELFARE": 23.0, "EDUCATION_RESEARCH": 21.0, "MUNICIPAL_ADMIN": 9.5,  "PUBLIC_UTILITIES": 9.5},
        "LAPL-ROV": {"HEALTH_WELFARE": 9.0,  "EDUCATION_RESEARCH": 8.0,  "MUNICIPAL_ADMIN": 9.0,  "PUBLIC_UTILITIES": 9.0},
    }
    base_core_share = {
        "HEALTH_WELFARE": 0.90,
        "EDUCATION_RESEARCH": 0.87,
        "MUNICIPAL_ADMIN": 0.42,
        "PUBLIC_UTILITIES": 0.25,
    }
    reg_core_shift = {
        "UUSI-HEL": 0.00, "PIRK-TAM": 0.01, "VARS-TUR": -0.02,
        "POHJ-OUL": 0.01, "KESK-JYV": 0.01, "LAPL-ROV": -0.01,
    }
    temp_frac_of_noncore = {
        "HEALTH_WELFARE": 0.72, "EDUCATION_RESEARCH": 0.78,
        "MUNICIPAL_ADMIN": 0.75, "PUBLIC_UTILITIES": 0.22,
    }
    cov_2026 = {
        "UUSI-HEL": {"HEALTH_WELFARE": 0.65, "EDUCATION_RESEARCH": 0.68, "MUNICIPAL_ADMIN": 0.84, "PUBLIC_UTILITIES": 0.86},
        "PIRK-TAM": {"HEALTH_WELFARE": 0.16, "EDUCATION_RESEARCH": 0.18, "MUNICIPAL_ADMIN": 0.94, "PUBLIC_UTILITIES": 0.94},
        "VARS-TUR": {"HEALTH_WELFARE": 0.95, "EDUCATION_RESEARCH": 0.94, "MUNICIPAL_ADMIN": 0.14, "PUBLIC_UTILITIES": 0.13},
        "POHJ-OUL": {"HEALTH_WELFARE": 0.86, "EDUCATION_RESEARCH": 0.88, "MUNICIPAL_ADMIN": 0.88, "PUBLIC_UTILITIES": 0.90},
        "KESK-JYV": {"HEALTH_WELFARE": 0.17, "EDUCATION_RESEARCH": 0.19, "MUNICIPAL_ADMIN": 0.93, "PUBLIC_UTILITIES": 0.94},
        "LAPL-ROV": {"HEALTH_WELFARE": 0.82, "EDUCATION_RESEARCH": 0.80, "MUNICIPAL_ADMIN": 0.34, "PUBLIC_UTILITIES": 0.32},
    }
    cov_year_scale = {
        "UUSI-HEL": {2024: 0.72, 2025: 0.86, 2026: 1.00},
        "PIRK-TAM": {2024: 0.78, 2025: 0.88, 2026: 1.00},
        "VARS-TUR": {2024: 0.70, 2025: 0.85, 2026: 1.00},
        "POHJ-OUL": {2024: 0.30, 2025: 0.58, 2026: 1.00},
        "KESK-JYV": {2024: 0.76, 2025: 0.88, 2026: 1.00},
        "LAPL-ROV": {2024: 0.68, 2025: 0.84, 2026: 1.00},
    }

    agencies = []
    ag_counter = 20001
    for r in REGIONS:
        for g in INST_GROUPS:
            n_ag = 100
            target_tot_fte = frame_2026[r][g] * 1000.0
            raw_sizes = rng.lognormal(0.0, 0.45, size=n_ag)
            sizes_2026 = raw_sizes * (target_tot_fte / raw_sizes.sum())
            p_core = float(np.clip(base_core_share[g] + reg_core_shift[r], 0.15, 0.96))
            u_onb = rng.random(n_ag)
            c24 = cov_2026[r][g] * cov_year_scale[r][2024]
            c25 = cov_2026[r][g] * cov_year_scale[r][2025]
            c26 = cov_2026[r][g]
            for j in range(n_ag):
                aid = f"PUB-{ag_counter:05d}"
                ag_counter += 1
                if u_onb[j] < c24:
                    onb_yr = 2024
                elif u_onb[j] < c25:
                    onb_yr = 2025
                elif u_onb[j] < c26:
                    onb_yr = 2026
                else:
                    onb_yr = 9999
                ag_p = float(np.clip(rng.normal(p_core, 0.032), 0.08, 0.98))
                agencies.append({
                    "agency_id": aid, "region": r, "inst_group": g,
                    "size_2026": float(sizes_2026[j]), "onb_yr": onb_yr, "ag_p_core": ag_p,
                })

    frame_rows = []
    subreg_rows = []
    yr_level_scale = {2024: 0.96, 2025: 0.98, 2026: 1.00}
    q_level_scale = {1: 0.99, 2: 1.01, 3: 1.01, 4: 0.99}

    by_rg: dict[tuple[str, str], list[dict]] = {(r, g): [] for r in REGIONS for g in INST_GROUPS}
    for ag in agencies:
        by_rg[(ag["region"], ag["inst_group"])].append(ag)

    true_e3 = {r: 0.0 for r in REGIONS}
    for yr in (2024, 2025, 2026):
        for qtr in (1, 2, 3, 4):
            for r in REGIONS:
                for g in INST_GROUPS:
                    tot_cell_fte = 0.0
                    core_cell_true = 0.0
                    for ag in by_rg[(r, g)]:
                        sz = ag["size_2026"] * yr_level_scale[yr] * q_level_scale[qtr] * float(rng.uniform(0.98, 1.02))
                        p_c = float(np.clip(ag["ag_p_core"] + rng.normal(0.0, 0.015), 0.05, 0.98))
                        core_fte = sz * p_c
                        noncore = sz - core_fte
                        temp_fte = noncore * temp_frac_of_noncore[g]
                        contr_fte = noncore - temp_fte
                        tot_cell_fte += sz
                        core_cell_true += core_fte
                        if ag["onb_yr"] <= yr:
                            subreg_rows.append((
                                ag["agency_id"], yr, qtr, r, g,
                                round(sz, 2), round(core_fte, 2), round(temp_fte, 2), round(contr_fte, 2),
                            ))
                    frame_rows.append((yr, qtr, r, g, round(tot_cell_fte, 2)))
                    if yr == 2026:
                        true_e3[r] += core_cell_true / 4000.0

    return {"frame_rows": frame_rows, "subreg_rows": subreg_rows, "true_e3": true_e3}


# ---------------------------------------------------------------------------
# Blind Estimators & Variants (Step 1, Step 2, Step 3)
# ---------------------------------------------------------------------------

def solve_step1(d1: dict) -> dict:
    """Step 1: Re-attribute centralized HQ / bureau corporate payroll to physical workplaces."""
    emps = d1["employers"]
    sites = d1["sites"]
    recon = d1["recon"]

    emp_by_id = {e["employer_id"]: e for e in emps}
    sites_by_emp: dict[str, list[dict]] = {}
    for s in sites:
        sites_by_emp.setdefault(s["employer_id"], []).append(s)
    recon_by_emp: dict[str, list[dict]] = {}
    for rc in recon:
        recon_by_emp.setdefault(rc["employer_id"], []).append(rc)

    train_hq_y, train_X, train_w, train_sec, train_nbr = [], [], [], [], []
    branch_flr_x, branch_fte_y = [], []
    for eid, rlist in recon_by_emp.items():
        e = emp_by_id[eid]
        act = [x for x in rlist if x["site_status"] == "ACTIVE"]
        tot_v = sum(x["verified_fte_2026"] for x in act)
        if tot_v <= 0:
            continue
        hq_v = sum(x["verified_fte_2026"] for x in act if x["site_role"] == "HEAD_OFFICE")
        brs = [x for x in act if x["site_role"] == "BRANCH"]
        n_br = len(brs)
        if n_br == 0:
            continue
        sec = e["sector"]
        s_hq = np.clip(hq_v / tot_v, 0.01, 0.99)
        train_hq_y.append(s_hq)
        train_X.append([1.0, math.log(float(n_br)), 1.0 if sec == "SERVICES_TECH" else 0.0, 1.0 if sec == "FOREST_IND" else 0.0])
        train_w.append(tot_v)
        train_sec.append(sec)
        train_nbr.append(n_br)
        rem_v = tot_v - hq_v
        if rem_v > 1.0 and n_br >= 2:
            m_log_f = np.mean([math.log(max(b["floor_sqm"], 1.0)) for b in brs])
            m_log_y = np.mean([math.log(max(b["verified_fte_2026"], 0.1)) for b in brs])
            for b in brs:
                branch_flr_x.append(math.log(max(b["floor_sqm"], 1.0)) - m_log_f)
                branch_fte_y.append(math.log(max(b["verified_fte_2026"], 0.1)) - m_log_y)

    X_tr = np.asarray(train_X, dtype=float)
    y_tr = np.asarray(train_hq_y, dtype=float)
    w_tr = np.asarray(train_w, dtype=float)
    bx = np.asarray(branch_flr_x, dtype=float)
    by = np.asarray(branch_fte_y, dtype=float)
    gamma_hat = float(np.dot(bx, by) / max(np.dot(bx, bx), 1e-9))

    def _frac_logit(X, y, w=None, l2=0.0):
        wt = np.ones(len(y)) if w is None else w / np.mean(w)
        def fg(b):
            eta = np.clip(X @ b, -20.0, 20.0)
            p = 1.0 / (1.0 + np.exp(-eta))
            loss = -float(np.sum(wt * (y * np.log(p + 1e-12) + (1.0 - y) * np.log(1.0 - p + 1e-12))))
            grad = X.T @ (wt * (p - y))
            if l2 > 0:
                loss += 0.5 * l2 * float(np.dot(b[1:], b[1:]))
                grad[1:] += l2 * b[1:]
            return loss, grad
        return minimize(fg, np.zeros(X.shape[1]), jac=True, method="BFGS").x

    b_qmle = _frac_logit(X_tr, y_tr, w=None, l2=0.0)
    b_qmle_w = _frac_logit(X_tr, y_tr, w=w_tr, l2=0.0)
    b_qmle_r = _frac_logit(X_tr, y_tr, w=None, l2=2.0)
    logit_y = np.log(y_tr / (1.0 - y_tr))
    b_ols_logit = np.linalg.lstsq(X_tr, logit_y, rcond=None)[0]
    W_sqrt = np.sqrt(w_tr)[:, None]
    b_wls_logit = np.linalg.lstsq(X_tr * W_sqrt, logit_y * W_sqrt[:, 0], rcond=None)[0]
    b_lin_ols = np.linalg.lstsq(X_tr, y_tr, rcond=None)[0]
    b_lin_wls = np.linalg.lstsq(X_tr * W_sqrt, y_tr * W_sqrt[:, 0], rcond=None)[0]
    cell_hq: dict[tuple[str, int], list[tuple[float, float]]] = {}
    for sec, nb, yv, wv in zip(train_sec, train_nbr, y_tr, w_tr):
        b_bin = 0 if nb <= 3 else (1 if nb <= 5 else 2)
        cell_hq.setdefault((sec, b_bin), []).append((yv, wv))
    cell_hq_mean = {k: float(np.mean([v[0] for v in vs])) for k, vs in cell_hq.items()}
    cell_hq_wmean = {k: float(sum(v[0] * v[1] for v in vs) / sum(v[1] for v in vs)) for k, vs in cell_hq.items()}
    sec_hq_mean = {s: float(np.mean([yv for sc, yv in zip(train_sec, y_tr) if sc == s])) for s in SECTORS}

    hq_mult_num = 0.0
    hq_mult_den = 0.0
    for eid, rlist in recon_by_emp.items():
        act = [x for x in rlist if x["site_status"] == "ACTIVE"]
        hqs = [x for x in act if x["site_role"] == "HEAD_OFFICE"]
        brs = [x for x in act if x["site_role"] == "BRANCH"]
        if not hqs or not brs:
            continue
        hq_r = hqs[0]["verified_fte_2026"] / max(hqs[0]["floor_sqm"] ** gamma_hat, 1e-6)
        br_r = sum(b["verified_fte_2026"] for b in brs) / max(sum(b["floor_sqm"] ** gamma_hat for b in brs), 1e-6)
        hq_mult_num += hq_r
        hq_mult_den += br_r
    hq_flr_mult = hq_mult_num / max(hq_mult_den, 1e-6)

    def _project_step1(mode: str, branch_power: float = gamma_hat, use_direct_recon: bool = True):
        tot = {r: 0.0 for r in REGIONS}
        for e in emps:
            eid = e["employer_id"]
            fte = e["fte_2026"]
            if e["is_multi"] == 0:
                tot[e["hq_district"]] += fte
                continue
            if use_direct_recon and eid in recon_by_emp:
                act = [x for x in recon_by_emp[eid] if x["site_status"] == "ACTIVE"]
                sv = sum(x["verified_fte_2026"] for x in act)
                if sv > 0:
                    for x in act:
                        tot[x["site_district"]] += fte * (x["verified_fte_2026"] / sv)
                    continue
            slist = [x for x in sites_by_emp[eid] if x["site_status"] == "ACTIVE"]
            hqs = [x for x in slist if x["site_role"] == "HEAD_OFFICE"]
            brs = [x for x in slist if x["site_role"] == "BRANCH"]
            n_br = len(brs)
            sec = e["sector"]
            x_vec = np.array([1.0, math.log(float(max(n_br, 1))), 1.0 if sec == "SERVICES_TECH" else 0.0, 1.0 if sec == "FOREST_IND" else 0.0])
            if mode == "qmle":
                s_hq = 1.0 / (1.0 + math.exp(-float(x_vec @ b_qmle)))
            elif mode == "qmle_w":
                s_hq = 1.0 / (1.0 + math.exp(-float(x_vec @ b_qmle_w)))
            elif mode == "qmle_r":
                s_hq = 1.0 / (1.0 + math.exp(-float(x_vec @ b_qmle_r)))
            elif mode == "ols_logit":
                s_hq = 1.0 / (1.0 + math.exp(-float(x_vec @ b_ols_logit)))
            elif mode == "wls_logit":
                s_hq = 1.0 / (1.0 + math.exp(-float(x_vec @ b_wls_logit)))
            elif mode == "lin_ols":
                s_hq = float(np.clip(x_vec @ b_lin_ols, 0.05, 0.90))
            elif mode == "lin_wls":
                s_hq = float(np.clip(x_vec @ b_lin_wls, 0.05, 0.90))
            elif mode == "cell_mean":
                b_bin = 0 if n_br <= 3 else (1 if n_br <= 5 else 2)
                s_hq = cell_hq_mean[(sec, b_bin)]
            elif mode == "cell_wmean":
                b_bin = 0 if n_br <= 3 else (1 if n_br <= 5 else 2)
                s_hq = cell_hq_wmean[(sec, b_bin)]
            elif mode == "sec_mean":
                s_hq = sec_hq_mean[sec]
            elif mode == "flr_mult":
                hq_w = hq_flr_mult * (hqs[0]["floor_sqm"] ** branch_power)
                br_ws = [b["floor_sqm"] ** branch_power for b in brs]
                sw = hq_w + sum(br_ws)
                tot[hqs[0]["site_district"]] += fte * (hq_w / sw)
                for b, bw in zip(brs, br_ws):
                    tot[b["site_district"]] += fte * (bw / sw)
                continue
            else:
                raise ValueError(mode)
            tot[hqs[0]["site_district"]] += fte * s_hq
            br_ws = [max(b["floor_sqm"], 1.0) ** branch_power for b in brs]
            sb = sum(br_ws)
            for b, bw in zip(brs, br_ws):
                tot[b["site_district"]] += fte * (1.0 - s_hq) * (bw / sb)
        return {r: tot[r] / 1000.0 for r in REGIONS}

    variants = {
        "V_S1_qmle_direct_gam":      _project_step1("qmle", gamma_hat, True),
        "V_S1_qmle_w_direct_gam":    _project_step1("qmle_w", gamma_hat, True),
        "V_S1_qmle_ridge_direct":    _project_step1("qmle_r", gamma_hat, True),
        "V_S1_ols_logit_direct":     _project_step1("ols_logit", gamma_hat, True),
        "V_S1_wls_logit_direct":     _project_step1("wls_logit", gamma_hat, True),
        "V_S1_lin_ols_direct":       _project_step1("lin_ols", gamma_hat, True),
        "V_S1_lin_wls_direct":       _project_step1("lin_wls", gamma_hat, True),
        "V_S1_cell_mean_direct":     _project_step1("cell_mean", gamma_hat, True),
        "V_S1_cell_wmean_direct":    _project_step1("cell_wmean", gamma_hat, True),
        "V_S1_qmle_linear_floor":    _project_step1("qmle", 1.0, True),
        "V_S1_qmle_sqrt_floor":      _project_step1("qmle", 0.5, True),
        "V_S1_qmle_model_all":       _project_step1("qmle", gamma_hat, False),
        "V_S1_flr_mult_direct":      _project_step1("flr_mult", gamma_hat, True),
        "V_S1_sec_mean_direct":      _project_step1("sec_mean", gamma_hat, True),
    }
    golden = variants["V_S1_qmle_direct_gam"]

    s1_raw_billing = {r: 0.0 for r in REGIONS}
    for e in emps:
        s1_raw_billing[e["filing_district_2026"]] += e["fte_2026"] / 1000.0

    s1_equal_all_sites = {r: 0.0 for r in REGIONS}
    for e in emps:
        slist = sites_by_emp[e["employer_id"]]
        n_s = len(slist)
        for s in slist:
            s1_equal_all_sites[s["site_district"]] += (e["fte_2026"] / n_s) / 1000.0

    s1_equal_active = {r: 0.0 for r in REGIONS}
    for e in emps:
        slist = [x for x in sites_by_emp[e["employer_id"]] if x["site_status"] == "ACTIVE"]
        n_s = len(slist)
        for s in slist:
            s1_equal_active[s["site_district"]] += (e["fte_2026"] / n_s) / 1000.0

    s1_drop_bureau = {r: 0.0 for r in REGIONS}
    for e in emps:
        if e["payroll_channel"] == "TILI_KESKUS_BUREAU":
            continue
        s1_drop_bureau[e["filing_district_2026"]] += e["fte_2026"] / 1000.0

    s1_true = {r: 0.0 for r in REGIONS}
    for s in sites:
        s1_true[s["site_district"]] += s["true_fte_2026"] / 1000.0

    re_ids = sorted(recon_by_emp.keys())
    hold_ids = set(re_ids[1::2])
    tr_ids = set(re_ids[0::2])
    X_h, y_h = [], []
    for eid in tr_ids:
        e = emp_by_id[eid]
        act = [x for x in recon_by_emp[eid] if x["site_status"] == "ACTIVE"]
        tv = sum(x["verified_fte_2026"] for x in act)
        hqv = sum(x["verified_fte_2026"] for x in act if x["site_role"] == "HEAD_OFFICE")
        nb = sum(1 for x in act if x["site_role"] == "BRANCH")
        if tv > 0 and nb > 0:
            sec = e["sector"]
            X_h.append([1.0, math.log(float(nb)), 1.0 if sec == "SERVICES_TECH" else 0.0, 1.0 if sec == "FOREST_IND" else 0.0])
            y_h.append(np.clip(hqv / tv, 0.01, 0.99))
    b_hold = _frac_logit(np.asarray(X_h), np.asarray(y_h))
    err_g, err_r, err_d, err_ofs, err_ov = [], [], [], [], []
    for eid in hold_ids:
        e = emp_by_id[eid]
        act = [x for x in recon_by_emp[eid] if x["site_status"] == "ACTIVE"]
        all_s = sites_by_emp[eid]
        tv = sum(x["verified_fte_2026"] for x in act)
        actual_by_r = {r: 0.0 for r in REGIONS}
        for x in act:
            actual_by_r[x["site_district"]] += x["verified_fte_2026"]
        hqs = [x for x in act if x["site_role"] == "HEAD_OFFICE"]
        brs = [x for x in act if x["site_role"] == "BRANCH"]
        nb = len(brs)
        sec = e["sector"]
        xv = np.array([1.0, math.log(float(max(nb, 1))), 1.0 if sec == "SERVICES_TECH" else 0.0, 1.0 if sec == "FOREST_IND" else 0.0])
        shq = 1.0 / (1.0 + math.exp(-float(xv @ b_hold)))
        pg = {r: 0.0 for r in REGIONS}
        pg[hqs[0]["site_district"]] += tv * shq
        bws = [b["floor_sqm"] ** gamma_hat for b in brs]
        sb = sum(bws)
        for b, bw in zip(brs, bws):
            pg[b["site_district"]] += tv * (1.0 - shq) * (bw / sb)
        pr = {r: 0.0 for r in REGIONS}
        for s in all_s:
            pr[s["site_district"]] += tv / len(all_s)
        pofs = {r: 0.0 for r in REGIONS}
        for s in act:
            pofs[s["site_district"]] += tv / len(act)
        pd_r = {r: 0.0 for r in REGIONS}
        pd_r[e["filing_district_2026"]] += tv
        pov = {r: 0.0 for r in REGIONS}
        if e["payroll_channel"] != "TILI_KESKUS_BUREAU":
            pov[e["filing_district_2026"]] += tv
        for r in REGIONS:
            err_g.append(pg[r] - actual_by_r[r])
            err_r.append(pr[r] - actual_by_r[r])
            err_d.append(pd_r[r] - actual_by_r[r])
            err_ofs.append(pofs[r] - actual_by_r[r])
            err_ov.append(pov[r] - actual_by_r[r])
    f1 = {
        "golden": float(np.sqrt(np.mean(np.square(err_g)))),
        "rigorous": float(np.sqrt(np.mean(np.square(err_r)))),
        "direct": float(np.sqrt(np.mean(np.square(err_d)))),
        "ofs": float(np.sqrt(np.mean(np.square(err_ofs)))),
        "over": float(np.sqrt(np.mean(np.square(err_ov)))),
    }

    return {
        "golden": golden, "true": s1_true, "variants": variants,
        "direct": s1_raw_billing, "rigorous": s1_equal_all_sites,
        "ofs": s1_equal_active, "over": s1_drop_bureau,
        "params": {
            "b0_hq": float(b_qmle[0]), "b1_log_nbr": float(b_qmle[1]),
            "b2_tech": float(b_qmle[2]), "b3_forest": float(b_qmle[3]),
            "gamma_floor": gamma_hat, "hq_flr_mult": hq_flr_mult,
            "n_recon_firms": len(recon_by_emp),
        },
        "f1": f1,
    }


def solve_step2(d2: dict) -> dict:
    """Step 2: Bridge Q3 2025 survey redesign (mode x stratum + wave x mode) to Wave-1 CAPI_4WK standard."""
    rows = d2["rows"]
    pop = d2["pop_frame_2027"]

    # Sufficient statistics by (q_idx, yr, qtr, region, stratum, mode, wave): (sum_n_hh, sum_y)
    cells: dict[tuple, list[float]] = {}
    for (_, yr, qtr, q_idx, r, st, mode, wave, n_hh, y) in rows:
        k = (q_idx, yr, qtr, r, st, mode, wave)
        if k not in cells:
            cells[k] = [0.0, 0.0]
        cells[k][0] += float(n_hh)
        cells[k][1] += float(y)

    reg_i = {r: i for i, r in enumerate(REGIONS)}

    def _fit_bridge(spec: str = "full_poisson"):
        cell_keys = sorted(cells.keys())
        n_vec = np.array([cells[k][0] for k in cell_keys], dtype=float)
        y_vec = np.array([cells[k][1] for k in cell_keys], dtype=float)
        X_rows = []
        for (q_idx, yr, qtr, r, st, mode, wave) in cell_keys:
            ri = reg_i[r]
            is_rur = 1.0 if st == "REGIONAL_RURAL" else 0.0
            is_web = 1.0 if mode == "WEB_FIRST_1WK" else 0.0
            row = [1.0 if ri == j else 0.0 for j in range(6)]
            if spec == "rs_inter_poisson":
                row += [is_rur if ri == j else 0.0 for j in range(6)]
            else:
                row.append(is_rur)
            t_sc = q_idx / 11.0
            row += [t_sc if ri == j else 0.0 for j in range(6)]
            if spec == "quad_trend_poisson":
                row.append(t_sc * t_sc)
            row += [1.0 if qtr == qq else 0.0 for qq in (2, 3, 4)]
            row.append(is_web * (1.0 - is_rur))
            row.append(is_web * is_rur)
            if spec == "lin_wave_poisson":
                row.append((1.0 - is_web) * (wave - 1.0))
                row.append(is_web * (wave - 1.0))
            else:
                for wv in (2, 3, 4, 5):
                    row.append(1.0 if (not is_web and wave == wv) else 0.0)
                for wv in (2, 3, 4, 5):
                    row.append(1.0 if (is_web and wave == wv) else 0.0)
            X_rows.append(row)
        X = np.asarray(X_rows, dtype=float)
        p_dim = X.shape[1]

        if spec == "wls_log":
            rates = np.clip((y_vec + 0.5) / (n_vec + 1.0), 1e-4, 2.0)
            ly = np.log(rates)
            wt = np.sqrt(n_vec * rates)
            b_hat = np.linalg.lstsq(X * wt[:, None], ly * wt, rcond=None)[0]
            def pred_rate(x_row):
                return math.exp(float(x_row @ b_hat))
        elif spec == "nb_quasi":
            alpha_nb = 0.20
            def fg_nb(b):
                eta = np.clip(X @ b, -15.0, 2.0)
                mu = n_vec * np.exp(eta)
                inv_a = 1.0 / alpha_nb
                loss = float(np.sum((y_vec + inv_a) * np.log(1.0 + alpha_nb * mu) - y_vec * eta))
                d_eta = ((y_vec + inv_a) * alpha_nb * mu / (1.0 + alpha_nb * mu)) - y_vec
                return loss, X.T @ d_eta
            b0 = np.zeros(p_dim); b0[:6] = -2.0
            b_hat = minimize(fg_nb, b0, jac=True, method="BFGS").x
            def pred_rate(x_row):
                return math.exp(float(x_row @ b_hat))
        elif spec == "huber_log":
            rates = np.clip((y_vec + 0.5) / (n_vec + 1.0), 1e-4, 2.0)
            ly = np.log(rates)
            wt = n_vec * rates
            delta = 0.25
            def fg_hub(b):
                r_err = X @ b - ly
                abs_r = np.abs(r_err)
                quad = abs_r <= delta
                loss = float(np.sum(wt * np.where(quad, 0.5 * r_err * r_err, delta * (abs_r - 0.5 * delta))))
                d_r = np.where(quad, r_err, delta * np.sign(r_err))
                return loss, X.T @ (wt * d_r)
            b0 = np.zeros(p_dim); b0[:6] = -2.0
            b_hat = minimize(fg_hub, b0, jac=True, method="BFGS").x
            def pred_rate(x_row):
                return math.exp(float(x_row @ b_hat))
        else:
            l2 = 0.25 if spec == "ridge_poisson" else 0.0
            def fg_p(b):
                eta = np.clip(X @ b, -15.0, 2.0)
                mu = n_vec * np.exp(eta)
                loss = float(np.sum(mu - y_vec * eta))
                grad = X.T @ (mu - y_vec)
                if l2 > 0:
                    loss += 0.5 * l2 * float(np.dot(b[6:], b[6:]))
                    grad[6:] += l2 * b[6:]
                return loss, grad
            b0 = np.zeros(p_dim); b0[:6] = -2.0
            b_hat = minimize(fg_p, b0, jac=True, method="BFGS").x
            def pred_rate(x_row):
                return math.exp(float(x_row @ b_hat))

        out_model = {r: 0.0 for r in REGIONS}
        for r in REGIONS:
            ri = reg_i[r]
            for st, pop_k in pop[r].items():
                is_rur = 1.0 if st == "REGIONAL_RURAL" else 0.0
                q_preds = []
                for q_idx, qtr in ((8, 1), (9, 2), (10, 3), (11, 4)):
                    t_sc = q_idx / 11.0
                    x = [1.0 if ri == j else 0.0 for j in range(6)]
                    if spec == "rs_inter_poisson":
                        x += [is_rur if ri == j else 0.0 for j in range(6)]
                    else:
                        x += [is_rur]
                    x += [t_sc if ri == j else 0.0 for j in range(6)]
                    if spec == "quad_trend_poisson":
                        x += [t_sc * t_sc]
                    x += [1.0 if qtr == qq else 0.0 for qq in (2, 3, 4)]
                    x += [0.0, 0.0]
                    if spec == "lin_wave_poisson":
                        x += [0.0, 0.0]
                    else:
                        x += [0.0] * 8
                    q_preds.append(pred_rate(np.asarray(x)))
                out_model[r] += pop_k * float(np.mean(q_preds))

        if spec == "full_poisson":
            idx_m = 6 + 1 + 6 + 3
            m_met = math.exp(float(b_hat[idx_m]))
            m_rur = math.exp(float(b_hat[idx_m + 1]))
            w_capi = {1: 1.0, 2: math.exp(float(b_hat[idx_m + 2])), 3: math.exp(float(b_hat[idx_m + 3])),
                      4: math.exp(float(b_hat[idx_m + 4])), 5: math.exp(float(b_hat[idx_m + 5]))}
            w_web = {1: 1.0, 2: math.exp(float(b_hat[idx_m + 6])), 3: math.exp(float(b_hat[idx_m + 7])),
                     4: math.exp(float(b_hat[idx_m + 8])), 5: math.exp(float(b_hat[idx_m + 9]))}
            return out_model, {"mode_metro": m_met, "mode_rural": m_rur, "w_web": w_web, "w_capi": w_capi, "b_hat": b_hat}
        return out_model, {}

    e2_full_pois, p_full = _fit_bridge("full_poisson")
    e2_rs_pois, _ = _fit_bridge("rs_inter_poisson")
    e2_quad_pois, _ = _fit_bridge("quad_trend_poisson")
    e2_linw_pois, _ = _fit_bridge("lin_wave_poisson")
    e2_ridge_pois, _ = _fit_bridge("ridge_poisson")
    e2_nb_quasi, _ = _fit_bridge("nb_quasi")
    e2_wls_log, _ = _fit_bridge("wls_log")
    e2_huber_log, _ = _fit_bridge("huber_log")

    ov_sw_n = {(m, st, w): 0.0 for m in ("CAPI_4WK", "WEB_FIRST_1WK") for st in ("METRO_CORE", "REGIONAL_RURAL") for w in range(1, 6)}
    ov_sw_y = {k: 0.0 for k in ov_sw_n}
    w_web_n = {w: 0.0 for w in range(1, 6)}
    w_web_y = {w: 0.0 for w in range(1, 6)}
    for (q_idx, yr, qtr, r, st, mode, wave), (nn, yy) in cells.items():
        if q_idx in (6, 7):
            ov_sw_n[(mode, st, wave)] += nn
            ov_sw_y[(mode, st, wave)] += yy
        if yr == 2026 and mode == "WEB_FIRST_1WK":
            w_web_n[wave] += nn
            w_web_y[wave] += yy

    capi_w_n = {w: sum(v[0] for (qi, yr, qt, r, st, m, ww), v in cells.items() if m == "CAPI_4WK" and ww == w) for w in range(1, 6)}
    capi_w_y = {w: sum(v[1] for (qi, yr, qt, r, st, m, ww), v in cells.items() if m == "CAPI_4WK" and ww == w) for w in range(1, 6)}
    capi_w_rat = {w: (capi_w_y[w] / capi_w_n[w]) / (capi_w_y[1] / capi_w_n[1]) for w in range(1, 6)}
    web_w_rat = {w: (w_web_y[w] / w_web_n[w]) / (w_web_y[1] / w_web_n[1]) for w in range(1, 6)}

    np_mode_allw = {}
    for st in ("METRO_CORE", "REGIONAL_RURAL"):
        web_adj = sum(ov_sw_y[("WEB_FIRST_1WK", st, w)] / web_w_rat[w] for w in range(1, 6)) / sum(ov_sw_n[("WEB_FIRST_1WK", st, w)] for w in range(1, 6))
        capi_adj = sum(ov_sw_y[("CAPI_4WK", st, w)] / capi_w_rat[w] for w in range(1, 6)) / sum(ov_sw_n[("CAPI_4WK", st, w)] for w in range(1, 6))
        np_mode_allw[st] = web_adj / max(capi_adj, 1e-6)

    def _inv_bridge(m_map, w_map):
        out = {r: 0.0 for r in REGIONS}
        for r in REGIONS:
            for st, pop_k in pop[r].items():
                num, den = 0.0, 0.0
                for (q_idx, yr, qtr, rr, sst, mode, wave), (nn, yy) in cells.items():
                    if yr == 2026 and rr == r and sst == st:
                        adj = m_map[st] * w_map[wave]
                        num += yy / adj
                        den += nn
                out[r] += pop_k * (num / max(den, 1.0))
        return out

    sat_fac = {}
    for st in ("METRO_CORE", "REGIONAL_RURAL"):
        for w in range(1, 6):
            r_web_sw = ov_sw_y[("WEB_FIRST_1WK", st, w)] / ov_sw_n[("WEB_FIRST_1WK", st, w)]
            r_capi_sw_to_w1 = (ov_sw_y[("CAPI_4WK", st, w)] / ov_sw_n[("CAPI_4WK", st, w)]) / capi_w_rat[w]
            sat_fac[(st, w)] = r_web_sw / max(r_capi_sw_to_w1, 1e-6)
    e2_sat_np = {r: 0.0 for r in REGIONS}
    for r in REGIONS:
        for st, pop_k in pop[r].items():
            num, den = 0.0, 0.0
            for (q_idx, yr, qtr, rr, sst, mode, wave), (nn, yy) in cells.items():
                if yr == 2026 and rr == r and sst == st:
                    num += yy / sat_fac[(st, wave)]
                    den += nn
            e2_sat_np[r] += pop_k * (num / max(den, 1.0))

    e2_pois_emp26 = _inv_bridge({"METRO_CORE": p_full["mode_metro"], "REGIONAL_RURAL": p_full["mode_rural"]}, p_full["w_web"])
    e2_np_allw = _inv_bridge(np_mode_allw, web_w_rat)
    e2_hybrid_fac = _inv_bridge(np_mode_allw, p_full["w_web"])
    e2_blend_emp = {r: 0.5 * e2_full_pois[r] + 0.5 * e2_pois_emp26[r] for r in REGIONS}
    e2_blend_np = {r: 0.5 * e2_full_pois[r] + 0.5 * e2_np_allw[r] for r in REGIONS}

    variants = {
        "V_S2_full_poisson":       e2_full_pois,
        "V_S2_rs_inter_poisson":   e2_rs_pois,
        "V_S2_quad_trend_poisson": e2_quad_pois,
        "V_S2_lin_wave_poisson":   e2_linw_pois,
        "V_S2_ridge_poisson":      e2_ridge_pois,
        "V_S2_nb_quasi":           e2_nb_quasi,
        "V_S2_wls_log":            e2_wls_log,
        "V_S2_huber_log":          e2_huber_log,
        "V_S2_pois_emp26_all":     e2_pois_emp26,
        "V_S2_np_allw_overlap":    e2_np_allw,
        "V_S2_hybrid_np_pois":     e2_hybrid_fac,
        "V_S2_sat_np_overlap":     e2_sat_np,
        "V_S2_blend_model_emp":    e2_blend_emp,
        "V_S2_blend_model_np":     e2_blend_np,
    }
    golden = variants["V_S2_full_poisson"]

    # Shortcuts:
    e2_raw_2026 = _inv_bridge({"METRO_CORE": 1.0, "REGIONAL_RURAL": 1.0}, {w: 1.0 for w in range(1, 6)})

    ov_web_tot = sum(ov_sw_y[("WEB_FIRST_1WK", st, w)] for st in ("METRO_CORE", "REGIONAL_RURAL") for w in range(1, 6)) / sum(
        ov_sw_n[("WEB_FIRST_1WK", st, w)] for st in ("METRO_CORE", "REGIONAL_RURAL") for w in range(1, 6)
    )
    ov_capi_tot = sum(ov_sw_y[("CAPI_4WK", st, w)] for st in ("METRO_CORE", "REGIONAL_RURAL") for w in range(1, 6)) / sum(
        ov_sw_n[("CAPI_4WK", st, w)] for st in ("METRO_CORE", "REGIONAL_RURAL") for w in range(1, 6)
    )
    pooled_nat_scalar = ov_web_tot / ov_capi_tot
    e2_pooled_bridge = _inv_bridge({"METRO_CORE": pooled_nat_scalar, "REGIONAL_RURAL": pooled_nat_scalar}, {w: 1.0 for w in range(1, 6)})

    e2_pre_2024 = {r: 0.0 for r in REGIONS}
    for r in REGIONS:
        for st, pop_k in pop[r].items():
            nn = sum(v[0] for (qi, yr, qt, rr, sst, m, w), v in cells.items() if yr == 2024 and rr == r and sst == st)
            yy = sum(v[1] for (qi, yr, qt, rr, sst, m, w), v in cells.items() if yr == 2024 and rr == r and sst == st)
            e2_pre_2024[r] += pop_k * (yy / max(nn, 1.0))

    over_fac = np_mode_allw["REGIONAL_RURAL"] * web_w_rat[5]
    e2_over = _inv_bridge({"METRO_CORE": over_fac, "REGIONAL_RURAL": over_fac}, {w: 1.0 for w in range(1, 6)})

    # Falsification F2: 2025Q3-Q4 parallel CAPI_4WK ground-truth rates across 12 (region x stratum) cells!
    f2_g, f2_r, f2_d, f2_ofs, f2_ov = [], [], [], [], []
    for r in REGIONS:
        for st in ("METRO_CORE", "REGIONAL_RURAL"):
            m_st = p_full["mode_metro" if st == "METRO_CORE" else "mode_rural"]
            c_n = sum(v[0] for (qi, yr, qt, rr, sst, m, w), v in cells.items() if qi in (6, 7) and rr == r and sst == st and m == "CAPI_4WK")
            c_y = sum(v[1] for (qi, yr, qt, rr, sst, m, w), v in cells.items() if qi in (6, 7) and rr == r and sst == st and m == "CAPI_4WK")
            w_n = sum(v[0] for (qi, yr, qt, rr, sst, m, w), v in cells.items() if qi in (6, 7) and rr == r and sst == st and m == "WEB_FIRST_1WK")
            w_y = sum(v[1] for (qi, yr, qt, rr, sst, m, w), v in cells.items() if qi in (6, 7) and rr == r and sst == st and m == "WEB_FIRST_1WK")
            obs_capi = c_y / max(c_n, 1.0)
            obs_web = w_y / max(w_n, 1.0)
            num_g = sum(
                v[1] * (p_full["w_capi"][w] / (m_st * p_full["w_web"][w]))
                for (qi, yr, qt, rr, sst, m, w), v in cells.items()
                if qi in (6, 7) and rr == r and sst == st and m == "WEB_FIRST_1WK"
            )
            pred_g = num_g / max(w_n, 1.0)
            pred_r = obs_web / pooled_nat_scalar
            pred_d = obs_web
            n24 = sum(v[0] for (qi, yr, qt, rr, sst, m, w), v in cells.items() if yr == 2024 and rr == r and sst == st)
            y24 = sum(v[1] for (qi, yr, qt, rr, sst, m, w), v in cells.items() if yr == 2024 and rr == r and sst == st)
            pred_ofs = y24 / max(n24, 1.0)
            pred_ov = obs_web / over_fac
            f2_g.append(1000.0 * (pred_g - obs_capi))
            f2_r.append(1000.0 * (pred_r - obs_capi))
            f2_d.append(1000.0 * (pred_d - obs_capi))
            f2_ofs.append(1000.0 * (pred_ofs - obs_capi))
            f2_ov.append(1000.0 * (pred_ov - obs_capi))
    f2 = {
        "golden": float(np.sqrt(np.mean(np.square(f2_g)))),
        "rigorous": float(np.sqrt(np.mean(np.square(f2_r)))),
        "direct": float(np.sqrt(np.mean(np.square(f2_d)))),
        "ofs": float(np.sqrt(np.mean(np.square(f2_ofs)))),
        "over": float(np.sqrt(np.mean(np.square(f2_ov)))),
    }

    return {
        "golden": golden, "true": d2["true_e2"], "variants": variants,
        "direct": e2_raw_2026, "rigorous": e2_pooled_bridge,
        "ofs": e2_pre_2024, "over": e2_over,
        "params": {
            "mode_metro": p_full["mode_metro"], "mode_rural": p_full["mode_rural"],
            "web_w2": p_full["w_web"][2], "web_w3": p_full["w_web"][3],
            "web_w4": p_full["w_web"][4], "web_w5": p_full["w_web"][5],
            "np_mode_metro": np_mode_allw["METRO_CORE"], "np_mode_rural": np_mode_allw["REGIONAL_RURAL"],
            "pooled_nat_scalar": pooled_nat_scalar,
        },
        "f2": f2,
    }


def solve_step3(d3: dict) -> dict:
    """Step 3: Complete Treasury frame level x cell-stratified e-HR core-statutory share."""
    frame_rows = d3["frame_rows"]
    subreg_rows = d3["subreg_rows"]

    L_2026: dict[tuple[str, str], float] = {(r, g): 0.0 for r in REGIONS for g in INST_GROUPS}
    L_all: dict[tuple[int, str, str], float] = {}
    for (yr, qtr, r, g, tot_fte) in frame_rows:
        L_all[(yr, r, g)] = L_all.get((yr, r, g), 0.0) + tot_fte / 4000.0
        if yr == 2026:
            L_2026[(r, g)] += tot_fte / 4000.0

    sb_tot: dict[tuple[int, str, str], float] = {}
    sb_core: dict[tuple[int, str, str], float] = {}
    sb_sh_list: dict[tuple[int, str, str], list[float]] = {}
    sb_q_sh: dict[tuple[int, int, str, str], list[float]] = {}
    for (aid, yr, qtr, r, g, sz, c_fte, t_fte, ct_fte) in subreg_rows:
        k = (yr, r, g)
        sb_tot[k] = sb_tot.get(k, 0.0) + sz
        sb_core[k] = sb_core.get(k, 0.0) + c_fte
        sb_sh_list.setdefault(k, []).append(c_fte / max(sz, 1e-6))
        kq = (yr, qtr, r, g)
        if kq not in sb_q_sh:
            sb_q_sh[kq] = [0.0, 0.0]
        sb_q_sh[kq][0] += sz
        sb_q_sh[kq][1] += c_fte

    def _eval_strat(p_map: dict[tuple[str, str], float]) -> dict[str, float]:
        return {r: sum(L_2026[(r, g)] * p_map[(r, g)] for g in INST_GROUPS) for r in REGIONS}

    p_26_hw = {(r, g): sb_core[(2026, r, g)] / sb_tot[(2026, r, g)] for r in REGIONS for g in INST_GROUPS}
    p_all_hw = {
        (r, g): sum(sb_core[(y, r, g)] for y in (2024, 2025, 2026)) / sum(sb_tot[(y, r, g)] for y in (2024, 2025, 2026))
        for r in REGIONS for g in INST_GROUPS
    }
    p_2526_hw = {
        (r, g): sum(sb_core[(y, r, g)] for y in (2025, 2026)) / sum(sb_tot[(y, r, g)] for y in (2025, 2026))
        for r in REGIONS for g in INST_GROUPS
    }
    p_26_uw = {(r, g): float(np.mean(sb_sh_list[(2026, r, g)])) for r in REGIONS for g in INST_GROUPS}
    p_all_uw = {
        (r, g): float(np.mean(sb_sh_list[(2024, r, g)] + sb_sh_list[(2025, r, g)] + sb_sh_list[(2026, r, g)]))
        for r in REGIONS for g in INST_GROUPS
    }
    p_26_med = {(r, g): float(np.median(sb_sh_list[(2026, r, g)])) for r in REGIONS for g in INST_GROUPS}
    def _tmean(xs):
        arr = np.sort(xs); k = max(1, int(0.10 * len(arr)))
        return float(np.mean(arr[k:-k])) if len(arr) > 2 * k else float(np.mean(arr))
    p_26_trim = {(r, g): _tmean(sb_sh_list[(2026, r, g)]) for r in REGIONS for g in INST_GROUPS}
    e3_q_matched = {r: 0.0 for r in REGIONS}
    for (yr, qtr, r, g, tot_fte) in frame_rows:
        if yr == 2026:
            ss, cc = sb_q_sh[(2026, qtr, r, g)]
            e3_q_matched[r] += (tot_fte / 4000.0) * (cc / ss)
    p_nat_g = {
        g: sum(sb_core[(2026, r, g)] for r in REGIONS) / sum(sb_tot[(2026, r, g)] for r in REGIONS)
        for g in INST_GROUPS
    }
    p_eb = {}
    for r in REGIONS:
        for g in INST_GROUPS:
            n_c = len(sb_sh_list[(2026, r, g)])
            w_c = n_c / (n_c + 25.0)
            p_eb[(r, g)] = w_c * p_26_hw[(r, g)] + (1.0 - w_c) * p_nat_g[g]
    X_g, y_g, n_g = [], [], []
    reg_i = {r: i for i, r in enumerate(REGIONS)}
    grp_i = {g: i for i, g in enumerate(INST_GROUPS)}
    for r in REGIONS:
        for g in INST_GROUPS:
            row = [1.0] + [1.0 if reg_i[r] == j else 0.0 for j in range(1, 6)] + [1.0 if grp_i[g] == j else 0.0 for j in range(1, 4)]
            X_g.append(row); y_g.append(sb_core[(2026, r, g)]); n_g.append(sb_tot[(2026, r, g)])
    X_g = np.asarray(X_g); y_g = np.asarray(y_g); n_g = np.asarray(n_g)
    def _fg_g(b):
        eta = np.clip(X_g @ b, -15.0, 15.0)
        p = 1.0 / (1.0 + np.exp(-eta))
        loss = -float(np.sum(y_g * np.log(p + 1e-12) + (n_g - y_g) * np.log(1.0 - p + 1e-12)))
        grad = X_g.T @ (n_g * p - y_g)
        return loss, grad
    b_glm = minimize(_fg_g, np.zeros(X_g.shape[1]), jac=True, method="BFGS").x
    p_glm_add = {}
    for r in REGIONS:
        for g in INST_GROUPS:
            row = np.array([1.0] + [1.0 if reg_i[r] == j else 0.0 for j in range(1, 6)] + [1.0 if grp_i[g] == j else 0.0 for j in range(1, 4)])
            p_glm_add[(r, g)] = 1.0 / (1.0 + math.exp(-float(row @ b_glm)))
    b_wls = np.linalg.lstsq(X_g * np.sqrt(n_g)[:, None], (y_g / n_g) * np.sqrt(n_g), rcond=None)[0]
    p_wls_add = {}
    for r in REGIONS:
        for g in INST_GROUPS:
            row = np.array([1.0] + [1.0 if reg_i[r] == j else 0.0 for j in range(1, 6)] + [1.0 if grp_i[g] == j else 0.0 for j in range(1, 4)])
            p_wls_add[(r, g)] = float(np.clip(row @ b_wls, 0.05, 0.99))
    p_nat_only = {(r, g): p_nat_g[g] for r in REGIONS for g in INST_GROUPS}
    p_ht = {
        (r, g): (sb_core[(2026, r, g)] / 4000.0) / (((sb_tot[(2026, r, g)] / 4000.0) / L_2026[(r, g)]) * L_2026[(r, g)])
        for r in REGIONS for g in INST_GROUPS
    }
    p_h2_26 = {
        (r, g): (sb_q_sh[(2026, 3, r, g)][1] + sb_q_sh[(2026, 4, r, g)][1])
        / (sb_q_sh[(2026, 3, r, g)][0] + sb_q_sh[(2026, 4, r, g)][0])
        for r in REGIONS for g in INST_GROUPS
    }

    variants = {
        "V_S3_cell_hw_2026":    _eval_strat(p_26_hw),
        "V_S3_cell_hw_all3yr":  _eval_strat(p_all_hw),
        "V_S3_cell_hw_2526":    _eval_strat(p_2526_hw),
        "V_S3_cell_uw_2026":    _eval_strat(p_26_uw),
        "V_S3_cell_uw_all3yr":  _eval_strat(p_all_uw),
        "V_S3_cell_med_2026":   _eval_strat(p_26_med),
        "V_S3_cell_trim_2026":  _eval_strat(p_26_trim),
        "V_S3_qtr_matched_26":  e3_q_matched,
        "V_S3_emp_bayes_26":    _eval_strat(p_eb),
        "V_S3_glm_add_26":      _eval_strat(p_glm_add),
        "V_S3_wls_add_26":      _eval_strat(p_wls_add),
        "V_S3_nat_inst_share":  _eval_strat(p_nat_only),
        "V_S3_ht_inv_cov_26":   _eval_strat(p_ht),
        "V_S3_h2_2026_cell_hw": _eval_strat(p_h2_26),
    }
    golden = variants["V_S3_cell_hw_2026"]

    e3_raw_subreg = {r: sum(sb_core[(2026, r, g)] for g in INST_GROUPS) / 4000.0 for r in REGIONS}
    e3_pooled_share = {
        r: sum(L_2026[(r, g)] for g in INST_GROUPS)
        * (sum(sb_core[(2026, r, g)] for g in INST_GROUPS) / sum(sb_tot[(2026, r, g)] for g in INST_GROUPS))
        for r in REGIONS
    }
    p_nat_pool = sum(sb_core[(2026, r, g)] for r in REGIONS for g in INST_GROUPS) / sum(sb_tot[(2026, r, g)] for r in REGIONS for g in INST_GROUPS)
    e3_nat_pool = {r: sum(L_2026[(r, g)] for g in INST_GROUPS) * p_nat_pool for r in REGIONS}
    e3_onb_extrap = {}
    for r in REGIONS:
        c24 = sum(sb_core[(2024, r, g)] for g in INST_GROUPS) / 4000.0
        c26 = sum(sb_core[(2026, r, g)] for g in INST_GROUPS) / 4000.0
        e3_onb_extrap[r] = c26 * math.sqrt(c26 / max(c24, 0.1))

    obs_25_ag = set(aid for (aid, yr, qtr, r, g, sz, cf, tf, ctf) in subreg_rows if yr == 2025)
    new26_tot = {(r, g): 0.0 for r in REGIONS for g in INST_GROUPS}
    new26_core = {(r, g): 0.0 for r in REGIONS for g in INST_GROUPS}
    for (aid, yr, qtr, r, g, sz, cf, tf, ctf) in subreg_rows:
        if yr == 2026 and aid not in obs_25_ag:
            new26_tot[(r, g)] += sz / 4000.0
            new26_core[(r, g)] += cf / 4000.0
    f3_g, f3_r, f3_d, f3_ofs, f3_ov = [], [], [], [], []
    p_nat_25 = sum(sb_core[(2025, r, g)] for r in REGIONS for g in INST_GROUPS) / sum(sb_tot[(2025, r, g)] for r in REGIONS for g in INST_GROUPS)
    for r in REGIONS:
        p_pool_25_r = sum(sb_core[(2025, r, g)] for g in INST_GROUPS) / sum(sb_tot[(2025, r, g)] for g in INST_GROUPS)
        cov_25_r = (sum(sb_tot[(2025, r, g)] for g in INST_GROUPS) / 4000.0) / sum(L_all[(2025, r, g)] for g in INST_GROUPS)
        for g in INST_GROUPS:
            if new26_tot[(r, g)] < 0.05:
                continue
            actual_p = new26_core[(r, g)] / new26_tot[(r, g)]
            pred_g = sb_core[(2025, r, g)] / sb_tot[(2025, r, g)]
            f3_g.append(100.0 * (pred_g - actual_p))
            f3_r.append(100.0 * (p_pool_25_r - actual_p))
            f3_d.append(100.0 * (p_pool_25_r * cov_25_r - actual_p))
            f3_ofs.append(100.0 * (p_nat_25 - actual_p))
            f3_ov.append(100.0 * (min(0.99, p_pool_25_r * 1.25) - actual_p))
    f3 = {
        "golden": float(np.sqrt(np.mean(np.square(f3_g)))),
        "rigorous": float(np.sqrt(np.mean(np.square(f3_r)))),
        "direct": float(np.sqrt(np.mean(np.square(f3_d)))),
        "ofs": float(np.sqrt(np.mean(np.square(f3_ofs)))),
        "over": float(np.sqrt(np.mean(np.square(f3_ov)))),
    }

    return {
        "golden": golden, "true": d3["true_e3"], "variants": variants,
        "direct": e3_raw_subreg, "rigorous": e3_pooled_share,
        "ofs": e3_nat_pool, "over": e3_onb_extrap,
        "frame_2026": L_2026,
        "params": {
            "p_nat_health": p_nat_g["HEALTH_WELFARE"], "p_nat_edu": p_nat_g["EDUCATION_RESEARCH"],
            "p_nat_admin": p_nat_g["MUNICIPAL_ADMIN"], "p_nat_util": p_nat_g["PUBLIC_UTILITIES"],
            "cov_vars_health": (sb_tot[(2026, "VARS-TUR", "HEALTH_WELFARE")] / 4000.0) / L_2026[("VARS-TUR", "HEALTH_WELFARE")],
            "cov_vars_util": (sb_tot[(2026, "VARS-TUR", "PUBLIC_UTILITIES")] / 4000.0) / L_2026[("VARS-TUR", "PUBLIC_UTILITIES")],
            "cov_pirk_health": (sb_tot[(2026, "PIRK-TAM", "HEALTH_WELFARE")] / 4000.0) / L_2026[("PIRK-TAM", "HEALTH_WELFARE")],
            "cov_pirk_util": (sb_tot[(2026, "PIRK-TAM", "PUBLIC_UTILITIES")] / 4000.0) / L_2026[("PIRK-TAM", "PUBLIC_UTILITIES")],
        },
        "f3": f3,
    }


def run_core():
    d1 = generate_step1_data(SEED + 101)
    d2 = generate_step2_data(SEED + 202)
    d3 = generate_step3_data(SEED + 303)

    r1 = solve_step1(d1)
    r2 = solve_step2(d2)
    r3 = solve_step3(d3)

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    truth_mem = combine_tot(r1["true"], r2["true"], r3["true"])
    gold_mem = combine_tot(g1, g2, g3)
    dir_mem = combine_tot(r1["direct"], r2["direct"], r3["direct"])
    rig_mem = combine_tot(r1["rigorous"], r2["rigorous"], r3["rigorous"])
    gold_sig = call_sig(gold_mem)
    gold_alloc = allocate_fund(gold_mem)

    print("=== AG_TASK2 v2 (FMSRO Finland) CORE DIAGNOSTICS ===")
    print("S1 params:", {k: round(v, 3) for k, v in r1["params"].items()})
    print("S2 params:", {k: round(v, 3) for k, v in r2["params"].items()})
    print("S3 params:", {k: round(v, 3) for k, v in r3["params"].items()})
    print("\nRegion    |  E1_g (rig, dir, ov) |  E2_g (rig, dir, ov) |  E3_g (rig, dir, ov) | Tot_g (Truth) | Alloc   | Tier")
    for r in REGIONS:
        print(
            f"{r:9s} | {g1[r]:5.2f} ({r1['rigorous'][r]:5.1f},{r1['direct'][r]:5.1f},{r1['over'][r]:4.1f}) "
            f"| {g2[r]:5.2f} ({r2['rigorous'][r]:5.1f},{r2['direct'][r]:5.1f},{r2['over'][r]:4.1f}) "
            f"| {g3[r]:5.2f} ({r3['rigorous'][r]:5.1f},{r3['direct'][r]:5.1f},{r3['over'][r]:4.1f}) "
            f"| {gold_mem[r]:6.2f} ({truth_mem[r]:6.2f}) | {gold_alloc[r]:5.2f}M | {classify_tier(gold_mem[r])}"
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
    print(f"\nCartesian ({len(v1n)}x{len(v2n)}x{len(v3n)}={len(v1n)*len(v2n)*len(v3n)}): flips={cart_flips}, min_margin={cart_min_margin:.3f} k FTE")

    f1, f2, f3 = r1["f1"], r2["f2"], r3["f3"]
    def comp_ratio(k):
        return (f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0
    print("\nFalsification:")
    for nm, fd in [("F1 (site FTE RMSE)", f1), ("F2 (per-1k rate RMSE)", f2), ("F3 (core share pp RMSE)", f3)]:
        print(f"  {nm:24s}: " + ", ".join(f"{k}={v:.3f} ({v/fd['golden']:.2f}x)" for k, v in fd.items()))
    print(f"  Composite: direct={comp_ratio('direct'):.2f}x, rigorous={comp_ratio('rigorous'):.2f}x, ofs={comp_ratio('ofs'):.2f}x, over={comp_ratio('over'):.2f}x")

    lattice = {}
    for bits in itertools.product([False, True], repeat=3):
        key = "+".join(s for s, b in zip(["S1", "S2", "S3"], bits) if b) or "none"
        m1 = r1["rigorous"] if bits[0] else g1
        m2 = r2["rigorous"] if bits[1] else g2
        m3 = r3["rigorous"] if bits[2] else g3
        lattice[key] = combine_tot(m1, m2, m3)

    print("\n=== ae23e84 MULTI-UNIT SCALAR SETTING-GRID GUARD ===")
    grid_scales = np.linspace(0.25, 2.50, 451)
    def check_grid(label, base_map, g_map, fam_maps, rs):
        bands = {}
        for r in rs:
            vs = [m[r] for m in fam_maps]
            lo, hi = min(vs + [g_map[r]]), max(vs + [g_map[r]])
            pad = max(0.25 * (hi - lo), 0.50)
            bands[r] = (lo - pad, hi + pad)
        max_in = max(sum(1 for r in rs if bands[r][0] <= sc * base_map[r] <= bands[r][1]) for sc in grid_scales)
        print(f"  {label:28s}: max_in = {max_in} / {len(rs)}  ({'PASS' if max_in <= 1 else 'FAIL'})")
        return max_in

    ae_ok = True
    for lbl, rm, gm, fm, rs in [
        ("S1_direct_billing_scale",  r1["direct"],   g1, v1_maps, ["UUSI-HEL", "VARS-TUR"]),
        ("S1_rigorous_eqall_scale",  r1["rigorous"], g1, v1_maps, ["UUSI-HEL", "VARS-TUR"]),
        ("S1_ofs_eqact_scale",       r1["ofs"],      g1, v1_maps, ["UUSI-HEL", "VARS-TUR"]),
        ("S1_over_dropbur_scale",    r1["over"],     g1, v1_maps, ["UUSI-HEL", "VARS-TUR"]),
        ("S2_direct_raw26_scale",    r2["direct"],   g2, v2_maps, ["UUSI-HEL", "POHJ-OUL"]),
        ("S2_rigorous_poolbr_scale", r2["rigorous"], g2, v2_maps, ["UUSI-HEL", "POHJ-OUL"]),
        ("S2_ofs_pre24_scale",       r2["ofs"],      g2, v2_maps, ["UUSI-HEL", "POHJ-OUL"]),
        ("S2_over_rurw5_scale",      r2["over"],     g2, v2_maps, ["UUSI-HEL", "POHJ-OUL"]),
        ("S3_direct_rawsub_scale",   r3["direct"],   g3, v3_maps, ["PIRK-TAM", "VARS-TUR"]),
        ("S3_rigorous_poolsh_scale", r3["rigorous"], g3, v3_maps, ["PIRK-TAM", "VARS-TUR"]),
        ("S3_ofs_natpool_scale",     r3["ofs"],      g3, v3_maps, ["PIRK-TAM", "VARS-TUR"]),
        ("S3_over_onbext_scale",     r3["over"],     g3, v3_maps, ["PIRK-TAM", "VARS-TUR"]),
    ]:
        ae_ok &= (check_grid(lbl, rm, gm, fm, rs) <= 1)
    print(f"  ae23e84 overall: {'PASS' if ae_ok else 'FAIL'}\n")

    gen_s1 = {r: 0.70 * r1["direct"][r] + 0.30 * g1[r] for r in REGIONS}
    gen_s2 = {r: 0.70 * r2["direct"][r] + 0.30 * g2[r] for r in REGIONS}
    gen_s3 = {r: 0.70 * r3["direct"][r] + 0.30 * g3[r] for r in REGIONS}
    hedge_s1 = {r: 0.50 * r1["rigorous"][r] + 0.50 * g1[r] for r in REGIONS}
    hedge_s2 = {r: 0.50 * r2["rigorous"][r] + 0.50 * g2[r] for r in REGIONS}
    hedge_s3 = {r: 0.50 * r3["rigorous"][r] + 0.50 * g3[r] for r in REGIONS}

    def make_fig(fid, step_name, ext, gm, fms, rigm, dirm, genm, hedgem, cutm, sid, pad_fl=0.50):
        gv = ext(gm); vs = [ext(m) for m in fms]
        lo, hi = min(vs + [gv]), max(vs + [gv])
        pad = max(0.25 * (hi - lo), pad_fl)
        lv = {}
        for bits in itertools.product([False, True], repeat=3):
            dr = [s for s, fl in zip(["S1", "S2", "S3"], bits) if fl]
            lv["+".join(dr) if dr else "none"] = ext(rigm) if (sid in dr) else gv
        return {
            "id": fid, "step": step_name, "golden": gv, "band": [round(lo - pad, 3), round(hi + pad, 3)],
            "family": vs, "lattice": lv,
            "routes": {"direct": ext(dirm), "rigorous": ext(rigm), "generous": ext(genm), "hedge": ext(hedgem), "cutoff": ext(cutm)},
        }

    figures = [
        make_fig("S1_UUSI_e1_k", "Step1", lambda m: m["UUSI-HEL"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["rigorous"], "S1"),
        make_fig("S1_VARS_e1_k", "Step1", lambda m: m["VARS-TUR"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["rigorous"], "S1"),
        make_fig("S2_UUSI_e2_k", "Step2", lambda m: m["UUSI-HEL"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["rigorous"], "S2"),
        make_fig("S2_POHJ_e2_k", "Step2", lambda m: m["POHJ-OUL"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["rigorous"], "S2"),
        make_fig("S3_PIRK_e3_k", "Step3", lambda m: m["PIRK-TAM"], g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["rigorous"], "S3"),
        make_fig("S3_VARS_e3_k", "Step3", lambda m: m["VARS-TUR"], g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["rigorous"], "S3"),
    ]

    spec = {
        "task": "ag_task2",
        "rubric": "v6",
        "call": "lines",
        "members": {
            r: {
                "lines": [LINE_T2, LINE_T1],
                "truth": truth_mem[r],
                "golden": gold_mem[r],
                "family": [fm[r] for fm in fam_list],
                "routes": {"direct": dir_mem[r], "rigorous": rig_mem[r]},
            }
            for r in REGIONS
        },
        "stumps": {
            "S1": {
                "axis": "who",
                "opens": "UUSI-HEL",
                "said_out_loud": "Corporate payroll filings are booked at centralized HQ and national TILI-KESKUS payroll bureau districts rather than active physical workplaces, while directory tables carry closed legacy branches and unequal HQ headcount concentration, so raw billing inflates UUSI-HEL and equal site splitting misallocates VARS-TUR and UUSI-HEL.",
                "steps_left": 4,
                "precedents": ["L13", "L14", "L39"],
                "sides": {"over": combine_tot(r1["over"], g2, g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(r1["ofs"], g2, g3),
                    "figures": {"S1_UUSI_e1_k": r1["ofs"]["UUSI-HEL"], "S1_VARS_e1_k": r1["ofs"]["VARS-TUR"]},
                },
            },
            "S2": {
                "axis": "when",
                "opens": "POHJ-OUL",
                "said_out_loud": "The Q3 2025 rotating-panel micro-enterprise survey redesign from CAPI to WEB_FIRST caused a steep rural mode drop and sharper web rotation-group fatigue across waves W1-W5, so raw 2026 rates erase POHJ-OUL's real expansion while a single pooled national bridge overstates metro UUSI-HEL and understates rural POHJ-OUL and LAPL-ROV.",
                "steps_left": 4,
                "precedents": ["L11", "L82", "L17"],
                "sides": {"over": combine_tot(g1, r2["over"], g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, r2["ofs"], g3),
                    "figures": {"S2_UUSI_e2_k": r2["ofs"]["UUSI-HEL"], "S2_POHJ_e2_k": r2["ofs"]["POHJ-OUL"]},
                },
            },
            "S3": {
                "axis": "against",
                "opens": "KESK-JYV",
                "said_out_loud": "The complete Municipal Treasury headcount frame holds total public-sector levels while the partial e-HR detailed sub-register onboarded institution groups in opposite directions across regions, so raw sub-register counts understate incomplete districts and unstratified regional pooled core shares introduce severe Simpson bias inflating VARS-TUR while depressing PIRK-TAM and KESK-JYV.",
                "steps_left": 4,
                "precedents": ["L23", "L21", "L03"],
                "sides": {"over": combine_tot(g1, g2, r3["over"])},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, g2, r3["ofs"]),
                    "figures": {"S3_PIRK_e3_k": r3["ofs"]["PIRK-TAM"], "S3_VARS_e3_k": r3["ofs"]["VARS-TUR"]},
                },
            },
        },
        "steps": {
            "Step1": {"title": "Conformed 2027 Corporate Payroll Physical-Workplace Employment (k FTE)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Harmonized 2027 Micro-Enterprise Rotating-Panel Employment (k FTE)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Stratified Two-Source 2027 Public Core-Statutory Employment (k FTE)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "lattice": lattice,
        "falsification": {
            "check": "Composite native-unit out-of-sample falsification across held-out 50% workplace-reconciliation firms (F1 site FTE RMSE), 2025Q3-Q4 parallel CAPI bridge cells across stratum x wave (F2 per-1k rate RMSE), and 2026 newly onboarded e-HR public agencies predicted from 2025 cell shares (F3 core share pp RMSE)",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.00,
            "rivals": {
                "direct": comp_ratio("direct"),
                "rigorous": comp_ratio("rigorous"),
                "ofs": comp_ratio("ofs"),
                "over": comp_ratio("over"),
            },
        },
        "run_routes": {
            "generous": combine_tot(gen_s1, gen_s2, gen_s3),
            "calibrated": {"none": "Zero shipped files observe 2027 conformed register counts; all validation uses out-of-sample reconciliation firms, parallel CAPI bridge cells, and newly onboarded 2026 agencies."},
            "hedge": combine_tot(hedge_s1, hedge_s2, hedge_s3),
            "hedge:40_60": {r: 0.40 * rig_mem[r] + 0.60 * gold_mem[r] for r in REGIONS},
            "hedge:60_40": {r: 0.60 * rig_mem[r] + 0.40 * gold_mem[r] for r in REGIONS},
            "cutoff": combine_tot(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
            "cutoff:pool_all": combine_tot(r1["ofs"], r2["ofs"], r3["ofs"]),
        },
    }

    rc = corelib.run(spec)
    mm = min_margin(gold_mem)
    audit_ok = (rc == 0 and cart_flips == 0 and ae_ok and cart_min_margin >= 2.0)
    print(f"AUDIT {'PASS' if audit_ok else 'FAIL'}  rc={rc}, cart_flips={cart_flips}, min_margin={mm:.3f}k, cart_min_margin={cart_min_margin:.3f}k, ae23e84={'PASS' if ae_ok else 'FAIL'}")
    sys.exit(0 if audit_ok else 1)


if __name__ == "__main__":
    run_core()
