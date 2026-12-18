#!/usr/bin/env python3
"""task4 v20 core proof: Kansai Molecular Diagnostics & Biobank Consortium (KMDN)
FY2027 Flagship Automated Molecular-Assay Host Selection (JPY 250.0M single-facility cap, rank_n_name_one).

Domain: general-statistics-data-science / regression-classification-model-diagnostics
Objective: forecasting
Combination structure: constrained_allocation_or_schedule
Decision form: rank_n_name_one (call = top_k, k = 1, K_i <= JPY 250.0M)
Step kinds (3 all-distinct, all-hard 25/25/25 + 15 REC + 10 IF = 100, Level 5):
  - Step 1 (reconciliation_or_entity_linkage):
      Multi-hop inter-lab transfer closure + simplex-constrained longitudinal ecological
      origin-destination routing deconvolution -> FY2027 Organic Assay Demand D_{i,2027}.
  - Step 2 (definition_or_measurement_judgment):
      Multilateral transitive GEKS / CCDI price-index measurement (eliminating Szulc
      monthly chain drift while incorporating entering/exiting FY2025-2026 multiplex SKUs)
      -> FY2027 Marginal Outsourcing Cost Spread u_{i,2027}.
  - Step 3 (model_or_estimator_choice -- ONLY ONE):
      Imperfect-assay individual-level group-testing likelihood MLE (Vansteelandt-Xie)
      jointly identifying (beta, Se, Sp) across varying pool sizes k in {1, 3, 5, 8} +
      Hwang/Bilder-Tebbs risk-ordered optimal 2-stage Dorfman capacity -> FY2027 Effective
      Annual In-House Screening Capacity C_{i,2027}.
"""
import math
import os
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, ndtr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED_MASTER = 20270407
BUDGET_CAP_M = 250.0
TOP_K = 1

# 11 real-named Kansai municipal laboratories (irregular realistic scales; single flagship FY2027 installation under JPY 250.0M cap)
# Kyoto-Sakyo is the undisputed Golden #1 winner on BOTH Priority Yield (~416 JPY M avoided / JPY 100M capex) AND gross avoided spend (~JPY 994M)!
LABS = [
    {"name": "Kobe-Chuo",      "pref": "Hyogo",    "capex_m": 238.0, "wells_2027": 110500, "base_demand": 225000, "u26": 6120.0, "rot_amp": 0.28, "new_share": 0.84, "risk_mode": "narrow_hi"},
    {"name": "Osaka-Kita",     "pref": "Osaka",    "capex_m": 241.5, "wells_2027": 175000, "base_demand": 292000, "u26": 5980.0, "rot_amp": 0.24, "new_share": 0.30, "risk_mode": "narrow_hi"},
    {"name": "Kyoto-Sakyo",    "pref": "Kyoto",    "capex_m": 239.0, "wells_2027": 62500,  "base_demand": 176000, "u26": 6180.0, "rot_amp": 0.68, "new_share": 0.28, "risk_mode": "narrow_hi"},
    {"name": "Nara-Kashihara", "pref": "Nara",     "capex_m": 221.5, "wells_2027": 22500,  "base_demand": 146000, "u26": 5840.0, "rot_amp": 0.14, "new_share": 0.08, "risk_mode": "narrow_hi"},
    {"name": "Sakai-Minami",   "pref": "Osaka",    "capex_m": 234.0, "wells_2027": 34500,  "base_demand": 173000, "u26": 6200.0, "rot_amp": 0.08, "new_share": 0.20, "risk_mode": "bimodal_wide"},
    {"name": "Toyonaka",       "pref": "Osaka",    "capex_m": 224.0, "wells_2027": 14800,  "base_demand": 120000, "u26": 5660.0, "rot_amp": 0.06, "new_share": 0.18, "risk_mode": "bimodal_med"},
    {"name": "Wakayama",       "pref": "Wakayama", "capex_m": 216.0, "wells_2027": 16200,  "base_demand":  96000, "u26": 5880.0, "rot_amp": 0.03, "new_share": 0.14, "risk_mode": "narrow_lo"},
    {"name": "Nishinomiya",    "pref": "Hyogo",    "capex_m": 231.5, "wells_2027": 24500,  "base_demand": 106000, "u26": 5410.0, "rot_amp": 0.12, "new_share": 0.22, "risk_mode": "bimodal_med"},
    {"name": "Otsu-Shiga",     "pref": "Shiga",    "capex_m": 219.5, "wells_2027": 11500,  "base_demand":  74000, "u26": 5380.0, "rot_amp": 0.16, "new_share": 0.80, "risk_mode": "moderate"},
    {"name": "Himeji",         "pref": "Hyogo",    "capex_m": 226.0, "wells_2027": 21500,  "base_demand":  79000, "u26": 5190.0, "rot_amp": 0.05, "new_share": 0.16, "risk_mode": "narrow_lo"},
    {"name": "Amagasaki",      "pref": "Hyogo",    "capex_m": 222.5, "wells_2027": 35500,  "base_demand":  99000, "u26": 5340.0, "rot_amp": 0.09, "new_share": 0.48, "risk_mode": "bimodal_med"},
]
LAB_NAMES = [l["name"] for l in LABS]
LAB_IDX = {n: i for i, n in enumerate(LAB_NAMES)}
N_LABS = len(LABS)

# 32 real Japanese calendar months: 2024-04 (FY24 Q1) through 2026-11 (FY26 Q3 mid)
MONTHS = [
    f"{y:04d}-{m:02d}"
    for (y, m) in (
        [(2024, m) for m in range(4, 13)]
        + [(2025, m) for m in range(1, 13)]
        + [(2026, m) for m in range(1, 12)]
    )
]
N_MONTHS = len(MONTHS)  # 32 months (t = 0..31); trailing 12m base window is t = 20..31 (2025-12..2026-11)
BASE_SLICE = slice(20, 32)
FY26_SLICE = slice(24, 32)  # Apr 2026 .. Nov 2026 (midpoint Aug 2026 -> 14 months to mid-FY27 Oct 2027)
HORIZON_YEARS = 14.0 / 12.0  # Exact midpoint distance from Apr-Nov 2026 realized YTD to FY2027 (Apr 2027-Mar 2028)

# Clinical referral tiers and confirmed FY2027 expansion multipliers (from prefectural contract schedule)
TIERS = ["Tertiary_Oncology_Transplant", "Regional_Acute_Inpatient", "Community_Outpatient"]
TIER_FY27_MULT = np.array([1.62, 1.06, 0.91])

# 18 multi-lab municipal health districts across Kansai
DISTRICTS = [
    # North Osaka dense cluster (Osaka-Kita takes Tertiary Oncology; Toyonaka & Amagasaki take Community Outpatient!)
    {"id": "OSK-Kita-Central",    "labs": ["Osaka-Kita", "Toyonaka", "Amagasaki"],
     "pi": [[0.86, 0.48, 0.12], [0.09, 0.32, 0.58], [0.05, 0.20, 0.30]], "scale": 1.48},
    {"id": "OSK-Yodogawa-Suita",  "labs": ["Osaka-Kita", "Toyonaka"],
     "pi": [[0.85, 0.45, 0.13], [0.15, 0.55, 0.87]], "scale": 1.32},
    {"id": "OSK-Fukushima-Nishi", "labs": ["Osaka-Kita", "Amagasaki", "Sakai-Minami"],
     "pi": [[0.80, 0.46, 0.14], [0.11, 0.28, 0.52], [0.09, 0.26, 0.34]], "scale": 1.18},
    {"id": "OSK-Toyonaka-Ikeda",  "labs": ["Toyonaka", "Osaka-Kita"],
     "pi": [[0.12, 0.56, 0.88], [0.88, 0.44, 0.12]], "scale": 1.05},
    # South Osaka cluster
    {"id": "OSK-Sakai-Bay",       "labs": ["Sakai-Minami", "Osaka-Kita"],
     "pi": [[0.62, 0.74, 0.86], [0.38, 0.26, 0.14]], "scale": 1.24},
    {"id": "OSK-Izumi-Kishiwada", "labs": ["Sakai-Minami", "Wakayama"],
     "pi": [[0.72, 0.68, 0.64], [0.28, 0.32, 0.36]], "scale": 0.96},
    # Hanshin / Hyogo cluster (Kobe-Chuo takes Tertiary Oncology; Nishinomiya & Amagasaki take Outpatient!)
    {"id": "HYG-Kobe-Chuo-Nada",  "labs": ["Kobe-Chuo", "Nishinomiya", "Amagasaki"],
     "pi": [[0.85, 0.52, 0.15], [0.10, 0.31, 0.53], [0.05, 0.17, 0.32]], "scale": 1.42},
    {"id": "HYG-Ashiya-Nishinomiya", "labs": ["Kobe-Chuo", "Nishinomiya"],
     "pi": [[0.82, 0.44, 0.16], [0.18, 0.56, 0.84]], "scale": 1.12},
    {"id": "HYG-Akashi-Kakogawa", "labs": ["Kobe-Chuo", "Himeji"],
     "pi": [[0.76, 0.48, 0.24], [0.24, 0.52, 0.76]], "scale": 1.04},
    {"id": "HYG-Himeji-Harima",   "labs": ["Himeji", "Kobe-Chuo"],
     "pi": [[0.40, 0.76, 0.88], [0.60, 0.24, 0.12]], "scale": 0.94},
    {"id": "HYG-Amagasaki-Itami", "labs": ["Amagasaki", "Nishinomiya", "Osaka-Kita"],
     "pi": [[0.13, 0.46, 0.67], [0.17, 0.34, 0.23], [0.70, 0.20, 0.10]], "scale": 1.08},
    # Kyoto / Shiga cluster (Kyoto-Sakyo takes Tertiary Oncology; Otsu-Shiga takes Outpatient!)
    {"id": "KYO-Sakyo-Kamigyo",   "labs": ["Kyoto-Sakyo", "Otsu-Shiga"],
     "pi": [[0.86, 0.62, 0.26], [0.14, 0.38, 0.74]], "scale": 1.36},
    {"id": "KYO-Fushimi-Uji",     "labs": ["Kyoto-Sakyo", "Nara-Kashihara", "Osaka-Kita"],
     "pi": [[0.64, 0.54, 0.48], [0.22, 0.30, 0.36], [0.14, 0.16, 0.16]], "scale": 1.09},
    {"id": "SHG-Otsu-Kusatsu",    "labs": ["Otsu-Shiga", "Kyoto-Sakyo"],
     "pi": [[0.22, 0.62, 0.85], [0.78, 0.38, 0.15]], "scale": 0.98},
    # Nara / Wakayama cluster
    {"id": "NAR-Kashihara-Nara",  "labs": ["Nara-Kashihara", "Sakai-Minami"],
     "pi": [[0.82, 0.74, 0.56], [0.18, 0.26, 0.44]], "scale": 0.95},
    {"id": "NAR-Ikoma-Yamatokoriyama", "labs": ["Nara-Kashihara", "Kyoto-Sakyo"],
     "pi": [[0.76, 0.66, 0.58], [0.24, 0.34, 0.42]], "scale": 0.88},
    {"id": "WKY-Wakayama-North",  "labs": ["Wakayama", "Sakai-Minami"],
     "pi": [[0.68, 0.78, 0.84], [0.32, 0.22, 0.16]], "scale": 0.86},
    {"id": "WKY-Tanabe-Kainan",   "labs": ["Wakayama", "Nara-Kashihara"],
     "pi": [[0.62, 0.74, 0.82], [0.38, 0.26, 0.18]], "scale": 0.74},
]

# Inter-lab overflow transfer routes (Osaka-Kita & Kyoto-Sakyo forward routine overflow to suburban partners;
# Kobe-Chuo receives specialty referrals from Himeji/Nishinomiya!)
TRANSFER_ROUTES = [
    ("Osaka-Kita", "Toyonaka", 0.15),
    ("Osaka-Kita", "Sakai-Minami", 0.11),
    ("Kyoto-Sakyo", "Otsu-Shiga", 0.14),
    ("Nara-Kashihara", "Wakayama", 0.12),
    ("Nishinomiya", "Kobe-Chuo", 0.13),
    ("Himeji", "Kobe-Chuo", 0.10),
    ("Amagasaki", "Toyonaka", 0.10),
]


def _build_sku_catalog():
    skus = []
    # 14 core continuous SKUs (regulated low inflation ~ +1.4% to +2.4%/yr)
    for k in range(14):
        skus.append({
            "sku": f"KMD-CORE-{k+1:02d}",
            "group": "core",
            "t_start": 0,
            "t_end": N_MONTHS - 1,
            "base_price": 4350.0 + 340.0 * (k % 5) + 180.0 * (k // 5),
            "reagent_cost": 1580.0 + 100.0 * (k % 4),
            "annual_infl": 0.015 + 0.0018 * (k % 6),
            "phase": (k % 4) * (math.pi / 2.0),
        })
    # 6 entering high-complexity NGS/multiplex SKUs (launched t=4..12, steep specialty tariff inflation ~ +24% to +29%/yr!)
    starts = [4, 5, 7, 8, 10, 12]
    for j, st in enumerate(starts):
        skus.append({
            "sku": f"KMD-MPX-{j+1:02d}",
            "group": "entering_multiplex",
            "t_start": st,
            "t_end": N_MONTHS - 1,
            "base_price": 10600.0 + 980.0 * j,
            "reagent_cost": 2700.0 + 200.0 * j,
            "annual_infl": 0.240 + 0.011 * j,
            "phase": (j % 4) * (math.pi / 2.0) + 0.4,
        })
    # 4 retiring legacy single-plex SKUs (mild deflation/flat ~ -0.5%/yr, phased out mid-FY25 to FY26)
    ends = [15, 18, 21, 23]
    for j, en in enumerate(ends):
        skus.append({
            "sku": f"KMD-LEG-{j+1:02d}",
            "group": "retiring_legacy",
            "t_start": 0,
            "t_end": en,
            "base_price": 3180.0 + 220.0 * j,
            "reagent_cost": 1290.0 + 75.0 * j,
            "annual_infl": -0.005 + 0.002 * j,
            "phase": j * 1.1,
        })
    return skus


SKUS = _build_sku_catalog()
N_SKUS = len(SKUS)

# True physical PCR assay parameters for Step 3 (imperfect rapid-extraction pooled screening; NOT handed out in XML)
TRUE_SE = 0.892
TRUE_SP = 0.918
TRUE_BETA = np.array([-4.75, 1.46, 1.95, 1.02, 1.24])  # [intercept, age_risk, ward_acuity, regional_ili, triage_flag]


def _jp_calendar_days(month_str):
    y, m = int(month_str[:4]), int(month_str[5:7])
    base = {1: 19, 2: 20, 3: 23, 4: 21, 5: 19, 6: 21, 7: 22, 8: 20, 9: 20, 10: 22, 11: 20, 12: 21}[m]
    if y == 2025 and m in (3, 10):
        base += 1
    if y == 2026 and m in (4, 7):
        base -= 1
    return base


def build_kansai_universe(seed=SEED_MASTER):
    """Build ONE unified, real-world-mirroring Kansai Molecular Diagnostics & Biobank Consortium universe."""
    rng = np.random.default_rng(seed)
    t_arr = np.arange(N_MONTHS, dtype=float)
    m_nums = np.array([int(ms[5:7]) for ms in MONTHS])
    op_days = np.array([_jp_calendar_days(ms) for ms in MONTHS], dtype=float)

    # ------------------------------------------------------------------
    # PART A: Coupled District Referrals -> Lab Intakes -> Transfers
    # ------------------------------------------------------------------
    n_dist = len(DISTRICTS)
    V_dist = np.zeros((n_dist, 3, N_MONTHS), dtype=float)
    N_org = np.zeros((N_LABS, n_dist, N_MONTHS), dtype=float)

    for d_idx, d in enumerate(DISTRICTS):
        sc = d["scale"] * 4400.0
        step1_t = 5 + (d_idx * 5) % 10
        step2_t = 16 + (d_idx * 3) % 9
        onc_wave = 1.0 + 0.44 * (t_arr >= step1_t) + 0.40 * (t_arr >= step2_t) + 0.012 * t_arr
        onc_wave *= (1.0 + 0.08 * np.sin(2.0 * math.pi * (t_arr + d_idx) / 12.0))

        acute_wave = (op_days / 21.0) * (1.0 + 0.16 * np.cos(2.0 * math.pi * (m_nums - 10.0) / 12.0)
                                         + 0.004 * t_arr + 0.12 * ((t_arr >= 11 + d_idx % 7) & (t_arr <= 19 + d_idx % 5)))

        winter = np.where(np.isin(m_nums, [12, 1, 2]), 0.48, np.where(m_nums == 3, 0.36, np.where(np.isin(m_nums, [7, 8]), -0.25, 0.0)))
        out_wave = (1.0 + winter) * (1.0 - 0.003 * t_arr + 0.09 * np.sin(2.0 * math.pi * (t_arr - 2 * d_idx) / 6.0))

        base_t = np.array([
            sc * (0.25 + 0.03 * ((d_idx % 3) - 1)),
            sc * (0.32 + 0.02 * ((d_idx % 4) - 1.5)),
            sc * (0.43 - 0.02 * ((d_idx % 3) - 1)),
        ])
        for g, wave in enumerate([onc_wave, acute_wave, out_wave]):
            noise = rng.lognormal(0.0, 0.042, size=N_MONTHS)
            V_dist[d_idx, g, :] = np.round(np.maximum(65.0, base_t[g] * wave * noise))

        pi_mat = np.array(d["pi"], dtype=float)
        pi_mat /= pi_mat.sum(axis=0, keepdims=True)
        for t in range(N_MONTHS):
            for g in range(3):
                tot = int(V_dist[d_idx, g, t])
                alpha = np.maximum(1.0, pi_mat[:, g] * 480.0)
                probs = rng.dirichlet(alpha)
                alloc = rng.multinomial(tot, probs)
                for loc_j, lab_name in enumerate(d["labs"]):
                    N_org[LAB_IDX[lab_name], d_idx, t] += alloc[loc_j]

    assert np.allclose(N_org.sum(axis=0), V_dist.sum(axis=1))

    # Multi-hop inter-lab courier overflow transfers (exact integer flows)
    transfers = np.zeros((N_LABS, N_LABS, n_dist, N_MONTHS), dtype=float)
    N_raw_intake = N_org.copy()
    for src_name, dst_name, base_rate in TRANSFER_ROUTES:
        s_i, d_i = LAB_IDX[src_name], LAB_IDX[dst_name]
        for d_idx in range(n_dist):
            for t in range(N_MONTHS):
                avail = int(N_raw_intake[s_i, d_idx, t])
                if avail <= 0:
                    continue
                seas = 1.25 if m_nums[t] in (12, 1, 2, 3) else 0.90
                p_tr = min(0.32, max(0.02, base_rate * seas * rng.uniform(0.85, 1.15)))
                qty = rng.binomial(avail, p_tr)
                transfers[s_i, d_i, d_idx, t] = qty
                N_raw_intake[s_i, d_idx, t] -= qty
                N_raw_intake[d_i, d_idx, t] += qty

    true_tier_base = np.zeros((N_LABS, 3), dtype=float)
    for d_idx, d in enumerate(DISTRICTS):
        pi_mat = np.array(d["pi"], dtype=float)
        pi_mat /= pi_mat.sum(axis=0, keepdims=True)
        v_base = V_dist[d_idx, :, BASE_SLICE].sum(axis=1)
        for loc_j, lab_name in enumerate(d["labs"]):
            true_tier_base[LAB_IDX[lab_name]] += pi_mat[loc_j] * v_base
    D_true_2027 = true_tier_base @ TIER_FY27_MULT

    # ------------------------------------------------------------------
    # PART B: Coupled External Reference-Lab Invoices (24 Assay SKUs x 32 Months x 11 Labs)
    # ------------------------------------------------------------------
    P_inv = np.full((N_LABS, N_SKUS, N_MONTHS), np.nan)
    C_reag = np.full((N_LABS, N_SKUS, N_MONTHS), np.nan)
    Q_inv = np.zeros((N_LABS, N_SKUS, N_MONTHS), dtype=float)
    true_infl_lab = np.zeros(N_LABS, dtype=float)
    u26_realized = np.zeros(N_LABS, dtype=float)

    for i, lab in enumerate(LABS):
        rot = lab["rot_amp"]
        new_sh = lab["new_share"]
        lab_p_mult = lab["u26"] / 5200.0
        lab_demand_scale = N_org[i].sum(axis=0) / max(1.0, N_org[i].sum(axis=0).mean())

        for k, sku in enumerate(SKUS):
            ts, te = sku["t_start"], sku["t_end"]
            ph = sku["phase"]
            g_yr = sku["annual_infl"] * (0.95 + 0.12 * (i in (0, 2)))
            g_mo = (1.0 + g_yr) ** (1.0 / 12.0) - 1.0

            for t in range(ts, te + 1):
                trend = (1.0 + g_mo) ** (t - ts)
                cyc_pos = (t + k) % 4
                if rot > 0.06:
                    # Asymmetric 4-month rotating seasonal contract tariff schedule (bulk rebate month followed by low-volume rebound -> classic Szulc chain drift)
                    p_cyc = {0: +0.26 * rot, 1: -0.34 * rot, 2: -0.04 * rot, 3: +0.12 * rot}[cyc_pos]
                    q_cyc = {0: +0.55 * rot, 1: +2.35 * rot, 2: -1.65 * rot, 3: -1.25 * rot}[cyc_pos]
                else:
                    p_cyc = 0.015 * math.sin(2.0 * math.pi * t / 6.0 + ph)
                    q_cyc = -0.02 * math.sin(2.0 * math.pi * t / 6.0 + ph)

                p_val = sku["base_price"] * lab_p_mult * trend * math.exp(p_cyc + rng.normal(0.0, 0.007))
                c_val = sku["reagent_cost"] * (1.022 ** (t / 12.0)) * rng.uniform(0.985, 1.015)

                if sku["group"] == "core":
                    base_q = 40.0 * (1.0 - 0.50 * new_sh) * (0.75 + 0.5 * ((k % 5) / 4.0))
                elif sku["group"] == "entering_multiplex":
                    age = max(0, t - ts)
                    ramp = min(1.0, 0.30 + 0.08 * age)
                    base_q = 95.0 * new_sh * ramp * (0.85 + 0.3 * (k % 3))
                else:
                    rem = max(0, te - t)
                    fade = max(0.15, min(1.0, rem / 10.0))
                    base_q = 26.0 * (1.0 - 0.45 * new_sh) * fade

                q_val = max(4.0, round(base_q * lab_demand_scale[t] * math.exp(q_cyc + rng.normal(0.0, 0.07))))
                P_inv[i, k, t] = round(p_val, 2)
                C_reag[i, k, t] = round(c_val, 2)
                Q_inv[i, k, t] = q_val

        net_spread = P_inv[i, :, FY26_SLICE] - C_reag[i, :, FY26_SLICE]
        q_fy26 = Q_inv[i, :, FY26_SLICE]
        valid = np.isfinite(net_spread) & (q_fy26 > 0)
        u26_realized[i] = float(np.sum(net_spread[valid] * q_fy26[valid]) / np.sum(q_fy26[valid]))

        exp_w = np.nan_to_num(P_inv[i] * Q_inv[i], nan=0.0).sum(axis=1)
        g_vec = np.array([s["annual_infl"] * (0.95 + 0.12 * (i in (0, 2))) for s in SKUS])
        true_infl_lab[i] = float(np.sum(exp_w * g_vec) / np.sum(exp_w))

    u_true_2027 = u26_realized * ((1.0 + true_infl_lab) ** HORIZON_YEARS)

    # ------------------------------------------------------------------
    # PART C: Coupled Historical 2-Stage Dorfman Screening Pools (k in {1, 3, 5, 8})
    # ------------------------------------------------------------------
    pools_data = []
    C_true_2027 = np.zeros(N_LABS, dtype=float)
    lab_cov_samples = {}

    for i, lab in enumerate(LABS):
        rm = lab["risk_mode"]
        n_pools = int(round(2350 + 1150 * (lab["base_demand"] / 292000.0) + rng.integers(-67, 73)))
        k_choices = np.array([1, 3, 5, 8])
        k_probs = np.array([0.21, 0.23, 0.32, 0.24])
        k_vec = rng.choice(k_choices, size=n_pools, p=k_probs)
        tot_spec = int(k_vec.sum())

        if rm == "bimodal_wide":
            # Sakai-Minami: 78% ultra-low-risk blood-donor/pre-op + 10% moderate + 12% high-acuity ER (smooth overlapping clinical age-risk distributions)
            comp = rng.choice([0, 1, 2], size=tot_spec, p=[0.78, 0.10, 0.12])
            age_risk = np.where(comp == 0, rng.normal(-0.70, 0.34, tot_spec),
                       np.where(comp == 1, rng.normal(0.62, 0.36, tot_spec), rng.normal(1.88, 0.42, tot_spec)))
            ward_acuity = np.where(comp == 0, rng.beta(1.1, 9.5, tot_spec),
                          np.where(comp == 1, rng.beta(3.0, 4.0, tot_spec), rng.beta(8.0, 1.4, tot_spec)))
            reg_ili = np.where(comp == 0, rng.gamma(1.4, 0.20, tot_spec),
                      np.where(comp == 1, rng.gamma(2.8, 0.34, tot_spec), rng.gamma(4.5, 0.44, tot_spec)))
            triage = (comp == 2).astype(float) * rng.binomial(1, 0.90, tot_spec) + (comp == 1).astype(float) * rng.binomial(1, 0.20, tot_spec)
        elif rm == "bimodal_med":
            comp = rng.choice([0, 1, 2], size=tot_spec, p=[0.70, 0.18, 0.12])
            age_risk = np.where(comp == 0, rng.normal(-0.58, 0.35, tot_spec),
                       np.where(comp == 1, rng.normal(0.52, 0.36, tot_spec), rng.normal(1.66, 0.40, tot_spec)))
            ward_acuity = np.where(comp == 0, rng.beta(1.3, 8.0, tot_spec),
                          np.where(comp == 1, rng.beta(3.0, 4.2, tot_spec), rng.beta(7.0, 1.8, tot_spec)))
            reg_ili = np.where(comp == 0, rng.gamma(1.6, 0.22, tot_spec),
                      np.where(comp == 1, rng.gamma(2.7, 0.33, tot_spec), rng.gamma(4.0, 0.42, tot_spec)))
            triage = (comp == 2).astype(float) * rng.binomial(1, 0.84, tot_spec) + (comp == 1).astype(float) * rng.binomial(1, 0.18, tot_spec)
        elif rm == "narrow_hi":
            age_risk = rng.normal(0.65, 0.24, tot_spec)
            ward_acuity = rng.beta(4.6, 4.0, tot_spec)
            reg_ili = rng.gamma(3.2, 0.28, tot_spec)
            triage = rng.binomial(1, 0.28, tot_spec).astype(float)
        elif rm == "narrow_lo":
            age_risk = rng.normal(0.12, 0.25, tot_spec)
            ward_acuity = rng.beta(2.8, 5.2, tot_spec)
            reg_ili = rng.gamma(2.3, 0.26, tot_spec)
            triage = rng.binomial(1, 0.16, tot_spec).astype(float)
        elif rm == "moderate_hi":
            comp = rng.choice([0, 1, 2], size=tot_spec, p=[0.46, 0.38, 0.16])
            age_risk = np.where(comp == 0, rng.normal(-0.05, 0.30, tot_spec),
                       np.where(comp == 1, rng.normal(0.60, 0.32, tot_spec), rng.normal(1.40, 0.36, tot_spec)))
            ward_acuity = np.where(comp == 0, rng.beta(2.0, 6.0, tot_spec),
                          np.where(comp == 1, rng.beta(3.8, 3.8, tot_spec), rng.beta(6.0, 2.2, tot_spec)))
            reg_ili = np.where(comp == 0, rng.gamma(2.0, 0.25, tot_spec),
                      np.where(comp == 1, rng.gamma(3.0, 0.32, tot_spec), rng.gamma(3.9, 0.38, tot_spec)))
            triage = (comp == 2).astype(float) * rng.binomial(1, 0.72, tot_spec) + (comp == 1).astype(float) * rng.binomial(1, 0.25, tot_spec)
        else:
            comp = rng.choice([0, 1, 2], size=tot_spec, p=[0.52, 0.34, 0.14])
            age_risk = np.where(comp == 0, rng.normal(-0.15, 0.30, tot_spec),
                       np.where(comp == 1, rng.normal(0.52, 0.32, tot_spec), rng.normal(1.35, 0.36, tot_spec)))
            ward_acuity = np.where(comp == 0, rng.beta(1.8, 6.5, tot_spec),
                          np.where(comp == 1, rng.beta(3.4, 4.0, tot_spec), rng.beta(5.8, 2.3, tot_spec)))
            reg_ili = np.where(comp == 0, rng.gamma(1.9, 0.24, tot_spec),
                      np.where(comp == 1, rng.gamma(2.8, 0.31, tot_spec), rng.gamma(3.7, 0.37, tot_spec)))
            triage = (comp == 2).astype(float) * rng.binomial(1, 0.70, tot_spec) + (comp == 1).astype(float) * rng.binomial(1, 0.22, tot_spec)

        X_spec = np.column_stack([np.ones(tot_spec), age_risk, ward_acuity, reg_ili, triage])
        order = np.arange(tot_spec)
        n_sorted = int(0.42 * tot_spec)
        risk_lin = X_spec @ TRUE_BETA
        order[:n_sorted] = np.argsort(risk_lin[:n_sorted])
        order[n_sorted:] = rng.permutation(np.arange(n_sorted, tot_spec))
        X_ord = X_spec[order]
        p_true = expit(X_ord @ TRUE_BETA)

        ends = np.cumsum(k_vec)
        starts = np.concatenate([[0], ends[:-1]])
        log_1mp = np.log(np.clip(1.0 - p_true, 1e-12, 1.0))
        csum = np.concatenate([[0.0], np.cumsum(log_1mp)])
        pool_prod_neg = np.exp(csum[ends] - csum[starts])
        q_true = TRUE_SE * (1.0 - pool_prod_neg) + (1.0 - TRUE_SP) * pool_prod_neg
        Z_pool = rng.binomial(1, q_true)

        pools_data.append({
            "lab_idx": i,
            "k_vec": k_vec,
            "starts": starts,
            "ends": ends,
            "X_spec": X_ord,
            "Z_pool": Z_pool,
            "p_true": p_true,
        })
        lab_cov_samples[i] = X_spec

        p_lab = expit(X_spec @ TRUE_BETA)
        w_opt = expected_wells_risk_ordered(p_lab, TRUE_SE, TRUE_SP, max_k=12)
        C_true_2027[i] = lab["wells_2027"] / w_opt

    return {
        "V_dist": V_dist,
        "N_org": N_org,
        "N_raw_intake": N_raw_intake,
        "transfers": transfers,
        "D_true_2027": D_true_2027,
        "true_tier_base": true_tier_base,
        "P_inv": P_inv,
        "C_reag": C_reag,
        "Q_inv": Q_inv,
        "u26_realized": u26_realized,
        "true_infl_lab": true_infl_lab,
        "u_true_2027": u_true_2027,
        "pools_data": pools_data,
        "lab_cov_samples": lab_cov_samples,
        "C_true_2027": C_true_2027,
    }


# ==============================================================================
# STEP 1 ESTIMATORS: Longitudinal Ecological Catchment-to-Tier Routing Reconciliation
# ==============================================================================

def _solve_district_simplex_qp(N_sub, V_sub, loss="l2", reg=0.0):
    L, T = N_sub.shape
    G = V_sub.shape[0]
    scale = max(1.0, float(np.mean(V_sub)))
    Ns = N_sub / scale
    Vs = V_sub / scale

    def unpack(theta):
        U = theta.reshape(L - 1, G)
        Z = np.vstack([U, np.zeros((1, G))])
        Z -= Z.max(axis=0, keepdims=True)
        E = np.exp(Z)
        return E / E.sum(axis=0, keepdims=True)

    def obj(theta):
        Pi = unpack(theta)
        R = Ns - Pi @ Vs
        if loss == "l2":
            val = 0.5 * float(np.sum(R * R))
        elif loss == "wls":
            w = 1.0 / np.maximum(0.05, Ns)
            val = 0.5 * float(np.sum(w * R * R))
        elif loss == "huber":
            d = 0.08
            a = np.abs(R)
            val = float(np.sum(np.where(a <= d, 0.5 * a * a, d * (a - 0.5 * d))))
        elif loss == "l1":
            val = float(np.sum(np.sqrt(R * R + 1e-6)))
        elif loss == "poisson":
            pred = np.maximum(1e-6, Pi @ Vs)
            val = float(np.sum(pred - Ns * np.log(pred)))
        else:
            val = 0.5 * float(np.sum(R * R))
        if reg > 0.0:
            val += reg * float(np.sum((Pi - 1.0 / L) ** 2))
        return val

    x0 = np.zeros((L - 1) * G)
    res = minimize(obj, x0, method="BFGS", options={"gtol": 1e-7, "maxiter": 300})
    return unpack(res.x)


def _solve_district_em(N_sub, V_sub, n_iter=250):
    L, T = N_sub.shape
    G = V_sub.shape[0]
    Pi = np.full((L, G), 1.0 / L)
    eps = 1e-9
    for _ in range(n_iter):
        pred = np.maximum(eps, Pi @ V_sub)
        ratio = N_sub / pred
        Pi *= (ratio @ V_sub.T) / np.maximum(eps, V_sub.sum(axis=1)[None, :])
        Pi = np.maximum(1e-7, Pi)
        Pi /= Pi.sum(axis=0, keepdims=True)
    return Pi


def estimate_step1(world, method="golden_qp_l2", time_idx=None, net_transfers=True):
    V_dist = world["V_dist"]
    if net_transfers:
        tr = world["transfers"]
        N_use = world["N_raw_intake"] + tr.sum(axis=1) - tr.sum(axis=0)
    else:
        N_use = world["N_raw_intake"].copy()

    t_fit = np.arange(N_MONTHS) if time_idx is None else np.asarray(time_idx)

    D_hat = np.zeros(N_LABS, dtype=float)
    tier_share_hat = np.zeros((N_LABS, 3), dtype=float)
    abs_err_sum = 0.0
    obs_sum = 0.0

    for d_idx, d in enumerate(DISTRICTS):
        l_ids = [LAB_IDX[n] for n in d["labs"]]
        N_sub_all = N_use[l_ids, d_idx, :]
        V_sub_all = V_dist[d_idx, :, :]
        N_fit = N_sub_all[:, t_fit]
        V_fit = V_sub_all[:, t_fit]

        if method == "golden_qp_l2":
            Pi = _solve_district_simplex_qp(N_fit, V_fit, loss="l2")
        elif method == "qp_wls":
            Pi = _solve_district_simplex_qp(N_fit, V_fit, loss="wls")
        elif method == "qp_huber":
            Pi = _solve_district_simplex_qp(N_fit, V_fit, loss="huber")
        elif method == "qp_l1":
            Pi = _solve_district_simplex_qp(N_fit, V_fit, loss="l1")
        elif method == "qp_poisson":
            Pi = _solve_district_simplex_qp(N_fit, V_fit, loss="poisson")
        elif method == "qp_ridge_small":
            Pi = _solve_district_simplex_qp(N_fit, V_fit, loss="l2", reg=1e-4)
        elif method == "qp_ridge_med":
            Pi = _solve_district_simplex_qp(N_fit, V_fit, loss="l2", reg=5e-4)
        elif method == "em_mult":
            Pi = _solve_district_em(N_fit, V_fit, n_iter=300)
        elif method == "quarterly_qp":
            Nq = np.column_stack([N_sub_all[:, 3*q:3*q+3].sum(axis=1) for q in range(10)])
            Vq = np.column_stack([V_sub_all[:, 3*q:3*q+3].sum(axis=1) for q in range(10)])
            Pi = _solve_district_simplex_qp(Nq, Vq, loss="l2")
        elif method == "district_proportional":
            s_lab = N_sub_all[:, BASE_SLICE].sum(axis=1)
            s_lab = s_lab / max(1.0, s_lab.sum())
            Pi = np.tile(s_lab[:, None], (1, 3))
        elif method == "unconstrained_ols":
            Pi = np.linalg.lstsq(V_fit.T, N_fit.T, rcond=None)[0].T
        elif method == "raw_yoy_extrap":
            g_yoy = N_sub_all[:, 20:32].sum(axis=1) / np.maximum(1.0, N_sub_all[:, 8:20].sum(axis=1))
            for loc_j, li in enumerate(l_ids):
                D_hat[li] += N_sub_all[loc_j, BASE_SLICE].sum() * g_yoy[loc_j]
            continue
        elif method == "over_winner_take_all":
            # Over-corrected: assigns 100% of every district's Tertiary Oncology growth to its top intake lab + skips transfer netting!
            s_lab = N_sub_all[:, BASE_SLICE].sum(axis=1)
            s_lab = s_lab / max(1.0, s_lab.sum())
            Pi = np.tile(s_lab[:, None], (1, 3))
            top_j = int(np.argmax(s_lab))
            Pi[:, 0] = 0.0
            Pi[top_j, 0] = 1.0
        else:
            raise ValueError(method)

        pred_all = Pi @ V_sub_all
        abs_err_sum += float(np.sum(np.abs(N_sub_all - pred_all)))
        obs_sum += float(np.sum(N_sub_all))

        v_base = V_sub_all[:, BASE_SLICE].sum(axis=1)
        for loc_j, li in enumerate(l_ids):
            tier_base_contrib = Pi[loc_j] * v_base
            tier_share_hat[li] += tier_base_contrib
            D_hat[li] += float(tier_base_contrib @ TIER_FY27_MULT)

    mape = 0.25 if method == "raw_yoy_extrap" else (abs_err_sum / max(1.0, obs_sum))
    tier1_frac = tier_share_hat[:, 0] / np.maximum(1.0, tier_share_hat.sum(axis=1))
    return D_hat, tier1_frac, mape


# ==============================================================================
# STEP 2 ESTIMATORS: Multilateral GEKS / CCDI Transitive Index vs. Chained Drift
# ==============================================================================

def _bilateral_index(p0, q0, p1, q1, kind="fisher"):
    mask = np.isfinite(p0) & np.isfinite(p1) & (q0 > 0) & (q1 > 0)
    if not np.any(mask):
        return 1.0
    p0m, q0m, p1m, q1m = p0[mask], q0[mask], p1[mask], q1[mask]
    if kind == "laspeyres":
        return float(np.sum(p1m * q0m) / np.sum(p0m * q0m))
    if kind == "paasche":
        return float(np.sum(p1m * q1m) / np.sum(p0m * q1m))
    if kind == "fisher":
        L = np.sum(p1m * q0m) / np.sum(p0m * q0m)
        P = np.sum(p1m * q1m) / np.sum(p0m * q1m)
        return float(math.sqrt(L * P))
    if kind == "tornqvist":
        s0 = (p0m * q0m) / np.sum(p0m * q0m)
        s1 = (p1m * q1m) / np.sum(p1m * q1m)
        return float(math.exp(np.sum(0.5 * (s0 + s1) * np.log(p1m / p0m))))
    if kind == "walsh":
        wq = np.sqrt(q0m * q1m)
        return float(np.sum(p1m * wq) / np.sum(p0m * wq))
    raise ValueError(kind)


def _geks_series(P_mat, Q_mat, bilateral="fisher", window=None):
    T = P_mat.shape[1]
    if window is None or window >= T:
        logP = np.zeros((T, T), dtype=float)
        for s in range(T):
            for t in range(s + 1, T):
                v = math.log(_bilateral_index(P_mat[:, s], Q_mat[:, s], P_mat[:, t], Q_mat[:, t], bilateral))
                logP[s, t] = v
                logP[t, s] = -v
        log_idx = np.array([np.mean(logP[0, :] + logP[:, t]) for t in range(T)])
        log_idx -= log_idx[0]
        return np.exp(log_idx)
    else:
        idx = np.ones(T, dtype=float)
        sub0 = _geks_series(P_mat[:, :window], Q_mat[:, :window], bilateral=bilateral, window=None)
        idx[:window] = sub0
        for end in range(window + 1, T + 1):
            st = end - window
            sub = _geks_series(P_mat[:, st:end], Q_mat[:, st:end], bilateral=bilateral, window=None)
            idx[end - 1] = idx[end - 2] * (sub[-1] / sub[-2])
        return idx


def _wtpd_series(P_mat, Q_mat, weighted=True):
    K, T = P_mat.shape
    rows_X, rows_y, rows_w = [], [], []
    for t in range(T):
        exp_t = np.nan_to_num(P_mat[:, t] * Q_mat[:, t], nan=0.0)
        tot_t = max(1.0, float(exp_t.sum()))
        for k in range(K):
            if np.isfinite(P_mat[k, t]) and Q_mat[k, t] > 0:
                x = np.zeros((T - 1) + K, dtype=float)
                if t > 0:
                    x[t - 1] = 1.0
                x[(T - 1) + k] = 1.0
                rows_X.append(x)
                rows_y.append(math.log(P_mat[k, t]))
                rows_w.append(exp_t[k] / tot_t if weighted else 1.0)
    X = np.asarray(rows_X)
    y = np.asarray(rows_y)
    w = np.sqrt(np.asarray(rows_w))
    beta = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    return np.exp(np.concatenate([[0.0], beta[:T - 1]]))


def _gk_series(P_mat, Q_mat, n_iter=60):
    K, T = P_mat.shape
    valid = np.isfinite(P_mat) & (Q_mat > 0)
    P0 = np.where(valid, P_mat, 0.0)
    Q0 = np.where(valid, Q_mat, 0.0)
    idx = np.ones(T, dtype=float)
    for _ in range(n_iter):
        pi_k = np.sum((P0 * Q0) / idx[None, :], axis=1) / np.maximum(1e-9, np.sum(Q0, axis=1))
        idx = np.sum(P0 * Q0, axis=0) / np.maximum(1e-9, np.sum(pi_k[:, None] * Q0, axis=0))
        idx /= idx[0]
    return idx


def _annualize_series(idx, mode="log_ols"):
    T = len(idx)
    t = np.arange(T, dtype=float)
    if mode == "log_ols":
        slope = float(np.polyfit(t, np.log(np.maximum(1e-9, idx)), 1)[0])
        return math.exp(12.0 * slope) - 1.0
    elif mode == "endpoints":
        return float((idx[-1] / idx[0]) ** (12.0 / (T - 1)) - 1.0)
    elif mode == "yoy_avg":
        ratios = [idx[m + 12] / idx[m] for m in range(T - 12)]
        return float(np.exp(np.mean(np.log(ratios))) - 1.0)
    raise ValueError(mode)


def estimate_step2(world, method="geks_fisher_ols"):
    P_inv, Q_inv = world["P_inv"], world["Q_inv"]
    u26 = world["u26_realized"]
    r_hat = np.zeros(N_LABS, dtype=float)
    circ_gaps = []

    for i in range(N_LABS):
        Pi, Qi = P_inv[i], Q_inv[i]
        if method == "geks_fisher_ols":
            idx = _geks_series(Pi, Qi, "fisher")
            r_hat[i] = _annualize_series(idx, "log_ols")
        elif method == "geks_fisher_end":
            idx = _geks_series(Pi, Qi, "fisher")
            r_hat[i] = _annualize_series(idx, "endpoints")
        elif method == "geks_fisher_yoy":
            idx = _geks_series(Pi, Qi, "fisher")
            r_hat[i] = _annualize_series(idx, "yoy_avg")
        elif method == "ccdi_tornqvist_ols":
            idx = _geks_series(Pi, Qi, "tornqvist")
            r_hat[i] = _annualize_series(idx, "log_ols")
        elif method == "ccdi_tornqvist_end":
            idx = _geks_series(Pi, Qi, "tornqvist")
            r_hat[i] = _annualize_series(idx, "endpoints")
        elif method == "geks_walsh_ols":
            idx = _geks_series(Pi, Qi, "walsh")
            r_hat[i] = _annualize_series(idx, "log_ols")
        elif method == "wtpd_ols":
            idx = _wtpd_series(Pi, Qi, weighted=True)
            r_hat[i] = _annualize_series(idx, "log_ols")
        elif method == "wtpd_end":
            idx = _wtpd_series(Pi, Qi, weighted=True)
            r_hat[i] = _annualize_series(idx, "endpoints")
        elif method == "gk_ols":
            idx = _gk_series(Pi, Qi)
            r_hat[i] = _annualize_series(idx, "log_ols")
        elif method == "rygeks_19_ols":
            idx = _geks_series(Pi, Qi, "fisher", window=19)
            r_hat[i] = _annualize_series(idx, "log_ols")
        elif method == "rygeks_25_ols":
            idx = _geks_series(Pi, Qi, "fisher", window=25)
            r_hat[i] = _annualize_series(idx, "log_ols")
        elif method == "rygeks_ccdi_25":
            idx = _geks_series(Pi, Qi, "tornqvist", window=25)
            r_hat[i] = _annualize_series(idx, "log_ols")
        elif method in ("chained_fisher", "chained_tornqvist", "chained_laspeyres", "chained_paasche"):
            bkind = method.split("_")[1]
            idx = np.ones(N_MONTHS, dtype=float)
            for t in range(1, N_MONTHS):
                idx[t] = idx[t - 1] * _bilateral_index(Pi[:, t - 1], Qi[:, t - 1], Pi[:, t], Qi[:, t], bkind)
            r_hat[i] = _annualize_series(idx, "endpoints")
        elif method == "direct_core_only_fisher":
            # One-fact shortcut: direct bilateral Fisher on the 14 continuously active core SKUs only (omits entering multiplex SKUs!)
            idx = np.ones(N_MONTHS, dtype=float)
            for t in range(1, N_MONTHS):
                idx[t] = _bilateral_index(Pi[:14, 0], Qi[:14, 0], Pi[:14, t], Qi[:14, t], "fisher")
            r_hat[i] = _annualize_series(idx, "log_ols")
        elif method == "unit_value_raw":
            valid = np.isfinite(Pi) & (Qi > 0)
            uv = np.array([
                float(np.sum(Pi[valid[:, t], t] * Qi[valid[:, t], t]) / np.sum(Qi[valid[:, t], t]))
                for t in range(N_MONTHS)
            ])
            idx = uv / uv[0]
            r_hat[i] = _annualize_series(idx, "endpoints")
        elif method == "over_raw_unit_value":
            # Over-corrected: raw endpoint unit-value shift compounded (confounded by shift into expensive entering multiplex SKUs -> inflates Otsu-Shiga!)
            valid = np.isfinite(Pi) & (Qi > 0)
            uv = np.array([
                float(np.sum(Pi[valid[:, t], t] * Qi[valid[:, t], t]) / np.sum(Qi[valid[:, t], t]))
                for t in range(N_MONTHS)
            ])
            idx = uv / uv[0]
            r_hat[i] = _annualize_series(idx, "endpoints")
        else:
            raise ValueError(method)

        dir_24 = _bilateral_index(Pi[:14, 0], Qi[:14, 0], Pi[:14, 24], Qi[:14, 24], "fisher")
        if method.startswith(("geks", "ccdi", "wtpd", "gk", "rygeks")):
            c_idx = _geks_series(Pi[:14], Qi[:14], "fisher")
            circ_gaps.append(abs(c_idx[24] / dir_24 - 1.0))
        elif method.startswith("chained_"):
            bkind = method.split("_")[1]
            c_idx = np.ones(N_MONTHS, dtype=float)
            for t in range(1, N_MONTHS):
                c_idx[t] = c_idx[t - 1] * _bilateral_index(Pi[:14, t - 1], Qi[:14, t - 1], Pi[:14, t], Qi[:14, t], bkind)
            circ_gaps.append(abs(c_idx[24] / dir_24 - 1.0))
        else:
            circ_gaps.append(abs(idx[24] / dir_24 - 1.0))

    u_hat = u26 * ((1.0 + r_hat) ** HORIZON_YEARS)
    return u_hat, r_hat, float(np.mean(circ_gaps))


# ==============================================================================
# STEP 3 ESTIMATORS: Imperfect-Assay Group-Testing MLE + Risk-Ordered Dorfman Capacity
# ==============================================================================

def expected_wells_risk_ordered(p_vec, se, sp, max_k=12, mode="pointwise"):
    p = np.clip(np.asarray(p_vec, dtype=float), 1e-6, 1.0 - 1e-6)
    ks = np.arange(1, max_k + 1, dtype=float)
    if mode == "pointwise":
        p_col = p[:, None]
        q_k = se * (1.0 - (1.0 - p_col) ** ks[None, :]) + (1.0 - sp) * ((1.0 - p_col) ** ks[None, :])
        w_k = (1.0 / ks[None, :]) + q_k
        w_k[:, 0] = 1.0
        return float(np.mean(np.min(w_k, axis=1)))
    elif mode.startswith("strata_"):
        n_bins = int(mode.split("_")[1])
        ps = np.sort(p)
        chunks = np.array_split(ps, n_bins)
        tot_w, tot_n = 0.0, 0
        for ch in chunks:
            if len(ch) == 0:
                continue
            best_w = 1.0
            for k in range(2, max_k + 1):
                n_full = len(ch) // k
                if n_full == 0:
                    continue
                mat = ch[:n_full * k].reshape(n_full, k)
                prod_neg = np.prod(1.0 - mat, axis=1)
                q_b = se * (1.0 - prod_neg) + (1.0 - sp) * prod_neg
                w_avg = float(np.mean((1.0 + k * q_b) / k))
                if w_avg < best_w:
                    best_w = w_avg
            tot_w += best_w * len(ch)
            tot_n += len(ch)
        return tot_w / max(1, tot_n)
    elif mode == "hwang_dp":
        qs = np.sort(np.quantile(p, np.linspace(0.001, 0.999, 400)))
        n = len(qs)
        dp = np.full(n + 1, np.inf)
        dp[0] = 0.0
        cs = np.concatenate([[0.0], np.cumsum(np.log(1.0 - qs))])
        for end in range(1, n + 1):
            best = dp[end - 1] + 1.0
            for k in range(2, min(max_k, end) + 1):
                pneg = math.exp(cs[end] - cs[end - k])
                val = dp[end - k] + 1.0 + k * (se * (1.0 - pneg) + (1.0 - sp) * pneg)
                if val < best:
                    best = val
            dp[end] = best
        return float(dp[n] / n)
    elif mode == "homogeneous":
        p_bar = float(np.mean(p))
        best = 1.0
        for k in range(2, max_k + 1):
            pneg = (1.0 - p_bar) ** k
            w = (1.0 / k) + se * (1.0 - pneg) + (1.0 - sp) * pneg
            if w < best:
                best = w
        return best
    raise ValueError(mode)


def _concat_pools(pools_data, subset_labs=None):
    Xs, ks, zs, st_all, en_all = [], [], [], [], []
    offset = 0
    for pd_item in pools_data:
        if subset_labs is not None and pd_item["lab_idx"] not in subset_labs:
            continue
        Xs.append(pd_item["X_spec"])
        ks.append(pd_item["k_vec"])
        zs.append(pd_item["Z_pool"])
        st_all.append(pd_item["starts"] + offset)
        en_all.append(pd_item["ends"] + offset)
        offset += len(pd_item["X_spec"])
    return (
        np.vstack(Xs),
        np.concatenate(ks),
        np.concatenate(zs),
        np.concatenate(st_all),
        np.concatenate(en_all),
    )


def fit_group_testing_mle(pools_data, link="logit", imperfect=True, subset_labs=None, pool_mask=None):
    X, k_vec, Z, starts, ends = _concat_pools(pools_data, subset_labs=subset_labs)
    if pool_mask is not None:
        sel_idx = np.where(np.asarray(pool_mask, dtype=bool))[0]
        X = np.vstack([X[starts[idx]:ends[idx]] for idx in sel_idx])
        k_vec = k_vec[sel_idx]
        Z = Z[sel_idx]
        ends = np.cumsum(k_vec)
        starts = np.concatenate([[0], ends[:-1]])

    d = X.shape[1]
    Z_f = Z.astype(float)

    def link_fn(eta):
        if link == "logit":
            return expit(np.clip(eta, -18.0, 18.0))
        elif link == "probit":
            return ndtr(np.clip(eta, -8.0, 8.0))
        elif link == "cloglog":
            return 1.0 - np.exp(-np.exp(np.clip(eta, -14.0, 4.0)))
        raise ValueError(link)

    def nll(theta):
        beta = theta[:d]
        if imperfect:
            se = float(expit(np.clip(theta[d], -6.0, 8.0)))
            sp = float(expit(np.clip(theta[d + 1], -6.0, 8.0)))
        else:
            se, sp = 1.0, 1.0
        p = np.clip(link_fn(X @ beta), 1e-9, 1.0 - 1e-9)
        cs = np.empty(len(p) + 1, dtype=float)
        cs[0] = 0.0
        np.cumsum(np.log(1.0 - p), out=cs[1:])
        pneg = np.exp(cs[ends] - cs[starts])
        q = np.clip(se * (1.0 - pneg) + (1.0 - sp) * pneg, 1e-12, 1.0 - 1e-12)
        return -float(np.sum(Z_f * np.log(q) + (1.0 - Z_f) * np.log(1.0 - q)))

    x0 = np.array([-4.2, 1.1, 1.3, 0.8, 0.9])
    if imperfect:
        x0 = np.concatenate([x0, [2.0, 2.4]])
    res = minimize(nll, x0, method="BFGS", options={"gtol": 1e-5, "maxiter": 200})
    beta_hat = res.x[:d]
    se_hat = float(expit(res.x[d])) if imperfect else 1.0
    sp_hat = float(expit(res.x[d + 1])) if imperfect else 1.0
    return beta_hat, se_hat, sp_hat, link_fn


def fit_pool_average_glm(pools_data, link="cloglog"):
    X, k_vec, Z, starts, ends = _concat_pools(pools_data)
    d = X.shape[1]
    csX = np.vstack([np.zeros((1, d)), np.cumsum(X, axis=0)])
    X_bar = (csX[ends] - csX[starts]) / k_vec[:, None]
    Z_f = Z.astype(float)
    log_k = np.log(k_vec.astype(float))

    def nll(beta):
        eta = X_bar @ beta
        q = (1.0 - np.exp(-np.exp(np.clip(eta + log_k, -14.0, 5.0)))) if link == "cloglog" else expit(np.clip(eta + log_k, -16.0, 16.0))
        q = np.clip(q, 1e-12, 1.0 - 1e-12)
        return -float(np.sum(Z_f * np.log(q) + (1.0 - Z_f) * np.log(1.0 - q)))

    return minimize(nll, np.array([-3.0, 0.5, 0.5, 0.3, 0.3]), method="BFGS", options={"gtol": 1e-5, "maxiter": 150}).x


def estimate_step3(world, method="golden_logit_pointwise", _cache=None):
    pools_data = world["pools_data"]
    if _cache is None:
        _cache = {}

    def get_fit(key, fn):
        if key not in _cache:
            _cache[key] = fn()
        return _cache[key]

    C_hat = np.zeros(N_LABS, dtype=float)
    se_hat, sp_hat = 1.0, 1.0

    X_all, k_all, Z_all, st_all, en_all = _concat_pools(pools_data)
    d = X_all.shape[1]
    csX = np.vstack([np.zeros((1, d)), np.cumsum(X_all, axis=0)])
    X_bar = (csX[en_all] - csX[st_all]) / k_all[:, None]
    # Strict low-risk subset: lowest 15% of pool-mean linear risk (cleanly isolates false-positive floor vs k=8!)
    low_score = X_bar[:, 1] + 1.3 * X_bar[:, 2] + 0.6 * X_bar[:, 3] + X_bar[:, 4]
    q15 = float(np.quantile(low_score, 0.15))
    low_k8_mask = (k_all == 8) & (low_score <= q15)
    emp_low_k8 = float(np.mean(Z_all[low_k8_mask]))

    if method.startswith("golden_") or method.startswith("var_"):
        lk = "probit" if "probit" in method else ("cloglog" if "cloglog" in method else "logit")
        if "odd" in method:
            mask = (np.arange(len(k_all)) % 2) == 1
            beta, se_hat, sp_hat, lfn = get_fit(f"mle_{lk}_odd", lambda: fit_group_testing_mle(pools_data, link=lk, imperfect=True, pool_mask=mask))
        elif "even" in method:
            mask = (np.arange(len(k_all)) % 2) == 0
            beta, se_hat, sp_hat, lfn = get_fit(f"mle_{lk}_even", lambda: fit_group_testing_mle(pools_data, link=lk, imperfect=True, pool_mask=mask))
        elif "regional" in method:
            b_m, se_m, sp_m, lfn = get_fit("mle_reg_m", lambda: fit_group_testing_mle(pools_data, link="logit", imperfect=True, subset_labs={0, 1, 2, 4, 5, 7, 10}))
            b_o, se_o, sp_o, _ = get_fit("mle_reg_o", lambda: fit_group_testing_mle(pools_data, link="logit", imperfect=True, subset_labs={3, 6, 8, 9}))
            se_hat, sp_hat = 0.5 * (se_m + se_o), 0.5 * (sp_m + sp_o)
            for i, lab in enumerate(LABS):
                bm, sem, spm = (b_m, se_m, sp_m) if i in {0, 1, 2, 4, 5, 7, 10} else (b_o, se_o, sp_o)
                p_lab = lfn(world["lab_cov_samples"][i] @ bm)
                C_hat[i] = lab["wells_2027"] / expected_wells_risk_ordered(p_lab, sem, spm, max_k=12, mode="pointwise")
            return C_hat, se_hat, sp_hat, emp_low_k8, emp_low_k8
        else:
            beta, se_hat, sp_hat, lfn = get_fit(f"mle_{lk}", lambda: fit_group_testing_mle(pools_data, link=lk, imperfect=True))

        dmode = "hwang_dp" if "hwang_dp" in method else (
                "strata_10" if "strata_10" in method else (
                "strata_20" if "strata_20" in method else (
                "strata_40" if "strata_40" in method else "pointwise")))

        for i, lab in enumerate(LABS):
            p_lab = lfn(world["lab_cov_samples"][i] @ beta)
            C_hat[i] = lab["wells_2027"] / expected_wells_risk_ordered(p_lab, se_hat, sp_hat, max_k=12, mode=dmode)

        p_all = np.clip(lfn(X_all @ beta), 1e-9, 1.0 - 1e-9)
        cs = np.concatenate([[0.0], np.cumsum(np.log(1.0 - p_all))])
        pneg = np.exp(cs[en_all[low_k8_mask]] - cs[st_all[low_k8_mask]])
        pred_low_k8 = float(np.mean(se_hat * (1.0 - pneg) + (1.0 - sp_hat) * pneg))
        return C_hat, se_hat, sp_hat, pred_low_k8, emp_low_k8

    elif method == "perfect_assay_mle":
        beta, se_hat, sp_hat, lfn = get_fit("mle_perfect", lambda: fit_group_testing_mle(pools_data, link="logit", imperfect=False))
        for i, lab in enumerate(LABS):
            p_lab = lfn(world["lab_cov_samples"][i] @ beta)
            C_hat[i] = lab["wells_2027"] / expected_wells_risk_ordered(p_lab, 1.0, 1.0, max_k=12, mode="pointwise")
        p_all = np.clip(lfn(X_all @ beta), 1e-9, 1.0 - 1e-9)
        cs = np.concatenate([[0.0], np.cumsum(np.log(1.0 - p_all))])
        pneg = np.exp(cs[en_all[low_k8_mask]] - cs[st_all[low_k8_mask]])
        return C_hat, 1.0, 1.0, float(np.mean(1.0 - pneg)), emp_low_k8

    elif method == "pool_avg_cloglog":
        beta = get_fit("glm_cloglog", lambda: fit_pool_average_glm(pools_data, link="cloglog"))
        for i, lab in enumerate(LABS):
            p_lab = 1.0 - np.exp(-np.exp(np.clip(world["lab_cov_samples"][i] @ beta, -14.0, 4.0)))
            C_hat[i] = lab["wells_2027"] / expected_wells_risk_ordered(p_lab, 1.0, 1.0, max_k=12, mode="pointwise")
        q_pred = 1.0 - np.exp(-np.exp(np.clip(X_bar[low_k8_mask] @ beta + math.log(8.0), -14.0, 4.0)))
        return C_hat, 1.0, 1.0, float(np.mean(q_pred)), emp_low_k8

    elif method == "homogeneous_dorfman":
        for pd_item in pools_data:
            i = pd_item["lab_idx"]
            k_v, z_v = pd_item["k_vec"], pd_item["Z_pool"]
            def s_nll(lp):
                p0 = float(expit(lp[0]))
                q0 = np.clip(1.0 - (1.0 - p0) ** k_v, 1e-12, 1.0 - 1e-12)
                return -float(np.sum(z_v * np.log(q0) + (1.0 - z_v) * np.log(1.0 - q0)))
            p_bar = float(expit(minimize(s_nll, [-3.0], method="BFGS").x[0]))
            C_hat[i] = LABS[i]["wells_2027"] / expected_wells_risk_ordered(np.full(10, p_bar), 1.0, 1.0, max_k=12, mode="homogeneous")
        return C_hat, 1.0, 1.0, float(1.0 - (1.0 - 0.058) ** 8), emp_low_k8

    elif method == "historical_fifo_direct":
        for pd_item in pools_data:
            i = pd_item["lab_idx"]
            k_v, z_v = pd_item["k_vec"], pd_item["Z_pool"]
            wells_used = np.where(k_v == 1, 1.0, 1.0 + k_v * z_v)
            C_hat[i] = LABS[i]["wells_2027"] / float(wells_used.sum() / k_v.sum())
        return C_hat, 1.0, 1.0, 0.36, emp_low_k8

    elif method == "over_ignore_fp_retest":
        # Over-corrected: uses true individual p_m from golden MLE but prices Stage-2 confirmation per positive specimen
        # (1/k + p_m, omitting k-wide Stage-2 pool retesting and 1-Sp false-positive pool retests), overstating C_27 on high-fleet labs
        beta, se_m, sp_m, lfn = get_fit("mle_logit", lambda: fit_group_testing_mle(pools_data, link="logit", imperfect=True))
        for i, lab in enumerate(LABS):
            p_lab = np.clip(lfn(world["lab_cov_samples"][i] @ beta), 1e-6, 1.0 - 1e-6)
            # Evaluate at golden optimal k* per specimen without k-wide pool retest multiplier
            ks = np.arange(1, 13, dtype=float)
            pneg = (1.0 - p_lab[:, None]) ** ks[None, :]
            w_gold_mat = (1.0 / ks[None, :]) + se_m * (1.0 - pneg) + (1.0 - sp_m) * pneg
            w_gold_mat[:, 0] = 1.0
            k_star = ks[np.argmin(w_gold_mat, axis=1)]
            w_opt_over = np.where(k_star == 1.0, 1.0, (1.0 / k_star) + p_lab)
            C_hat[i] = lab["wells_2027"] / float(np.mean(w_opt_over))
        return C_hat, se_m, 1.0, 0.03, emp_low_k8

    raise ValueError(method)


def combine_priority_yield(D_vec, u_vec, C_vec):
    out = {}
    for i, lab in enumerate(LABS):
        overflow = max(0.0, float(D_vec[i]) - float(C_vec[i]))
        avoided_jpy_m = (overflow * float(u_vec[i])) / 1e6
        out[lab["name"]] = round(100.0 * avoided_jpy_m / lab["capex_m"], 6)
    return out


def select_knapsack_and_greedy(yields):
    ordered = sorted(LABS, key=lambda l: (-yields[l["name"]], l["name"]))
    greedy, spent = [], 0.0
    for l in ordered:
        if spent + l["capex_m"] <= BUDGET_CAP_M + 1e-9:
            greedy.append(l["name"])
            spent += l["capex_m"]
    best_val, best_set = -1.0, []
    n = len(LABS)
    for mask in range(1, 1 << n):
        c_sum = v_sum = 0.0
        sel = []
        for idx in range(n):
            if (mask >> idx) & 1:
                c_sum += LABS[idx]["capex_m"]
                v_sum += yields[LABS[idx]["name"]] * LABS[idx]["capex_m"] / 100.0
                sel.append(LABS[idx]["name"])
        if c_sum <= BUDGET_CAP_M + 1e-9 and v_sum > best_val:
            best_val, best_set = v_sum, sel
    return sorted(greedy), sorted(best_set), spent


def run_core():
    world = build_kansai_universe(SEED_MASTER)
    cache = {}

    y_truth = combine_priority_yield(world["D_true_2027"], world["u_true_2027"], world["C_true_2027"])
    D_gold, t1_gold, mape_gold = estimate_step1(world, "golden_qp_l2")
    u_gold, r_gold, circ_gold = estimate_step2(world, "geks_fisher_ols")
    C_gold, se_gold, sp_gold, pk8_gold, emp_k8 = estimate_step3(world, "golden_logit_pointwise", cache)
    y_gold = combine_priority_yield(D_gold, u_gold, C_gold)

    g_greedy, g_knap, g_spent = select_knapsack_and_greedy(y_gold)
    assert g_greedy == g_knap and len(g_greedy) == TOP_K, f"Greedy {g_greedy} != Knapsack {g_knap}"

    s1_vars = [
        ("qp_wls", estimate_step1(world, "qp_wls")),
        ("qp_huber", estimate_step1(world, "qp_huber")),
        ("qp_l1", estimate_step1(world, "qp_l1")),
        ("qp_poisson", estimate_step1(world, "qp_poisson")),
        ("qp_ridge_small", estimate_step1(world, "qp_ridge_small")),
        ("qp_ridge_med", estimate_step1(world, "qp_ridge_med")),
        ("em_mult", estimate_step1(world, "em_mult")),
        ("quarterly_qp", estimate_step1(world, "quarterly_qp")),
        ("drop_q1", estimate_step1(world, "golden_qp_l2", time_idx=np.arange(3, N_MONTHS))),
        ("drop_q2", estimate_step1(world, "golden_qp_l2", time_idx=np.concatenate([np.arange(0, 3), np.arange(6, N_MONTHS)]))),
        ("odd_months", estimate_step1(world, "golden_qp_l2", time_idx=np.arange(1, N_MONTHS, 2))),
        ("even_months", estimate_step1(world, "golden_qp_l2", time_idx=np.arange(0, N_MONTHS, 2))),
    ]
    s2_vars = [
        ("geks_fisher_end", estimate_step2(world, "geks_fisher_end")),
        ("geks_fisher_yoy", estimate_step2(world, "geks_fisher_yoy")),
        ("ccdi_tornqvist_ols", estimate_step2(world, "ccdi_tornqvist_ols")),
        ("ccdi_tornqvist_end", estimate_step2(world, "ccdi_tornqvist_end")),
        ("geks_walsh_ols", estimate_step2(world, "geks_walsh_ols")),
        ("wtpd_ols", estimate_step2(world, "wtpd_ols")),
        ("wtpd_end", estimate_step2(world, "wtpd_end")),
        ("gk_ols", estimate_step2(world, "gk_ols")),
        ("rygeks_19_ols", estimate_step2(world, "rygeks_19_ols")),
        ("rygeks_25_ols", estimate_step2(world, "rygeks_25_ols")),
        ("rygeks_ccdi_25", estimate_step2(world, "rygeks_ccdi_25")),
        ("geks_fisher_ols", (u_gold, r_gold, circ_gold)),
    ]
    s3_vars = [
        ("var_logit_hwang_dp", estimate_step3(world, "var_logit_hwang_dp", cache)),
        ("var_logit_strata_10", estimate_step3(world, "var_logit_strata_10", cache)),
        ("var_logit_strata_20", estimate_step3(world, "var_logit_strata_20", cache)),
        ("var_logit_strata_40", estimate_step3(world, "var_logit_strata_40", cache)),
        ("var_probit_pointwise", estimate_step3(world, "var_probit_pointwise", cache)),
        ("var_probit_strata_20", estimate_step3(world, "var_probit_strata_20", cache)),
        ("var_cloglog_pointwise", estimate_step3(world, "var_cloglog_pointwise", cache)),
        ("var_cloglog_strata_20", estimate_step3(world, "var_cloglog_strata_20", cache)),
        ("var_logit_odd", estimate_step3(world, "var_logit_odd", cache)),
        ("var_logit_even", estimate_step3(world, "var_logit_even", cache)),
        ("var_logit_regional", estimate_step3(world, "var_logit_regional", cache)),
        ("golden_logit_pointwise", (C_gold, se_gold, sp_gold, pk8_gold, emp_k8)),
    ]

    family_yields = {n: [] for n in LAB_NAMES}
    for idx in range(12):
        yv = combine_priority_yield(s1_vars[idx][1][0], s2_vars[idx][1][0], s3_vars[idx][1][0])
        vg, vk, _ = select_knapsack_and_greedy(yv)
        assert vg == g_greedy and vk == g_knap, f"Variant {idx} flipped call: {vg} vs {g_greedy}"
        for n in LAB_NAMES:
            family_yields[n].append(yv[n])

    # Rival / Hurried / Frontier / Over-Corrected Routes per Step
    D_s1_bad, t1_s1_bad, mape_prop = estimate_step1(world, "district_proportional", net_transfers=True)
    D_s1_raw, _, mape_raw = estimate_step1(world, "raw_yoy_extrap", net_transfers=False)
    D_s1_over, t1_s1_over, _ = estimate_step1(world, "over_winner_take_all", net_transfers=False)
    D_s1_shortcut, t1_s1_sc, _ = estimate_step1(world, "district_proportional", net_transfers=True)

    u_s2_bad, r_s2_bad, circ_cf = estimate_step2(world, "chained_fisher")
    u_s2_torn, r_s2_torn, circ_ct = estimate_step2(world, "chained_tornqvist")
    u_s2_direct, r_s2_dir, _ = estimate_step2(world, "unit_value_raw")
    u_s2_over, r_s2_over, _ = estimate_step2(world, "over_raw_unit_value")
    u_s2_shortcut, r_s2_sc, _ = estimate_step2(world, "direct_core_only_fisher")

    C_s3_bad, _, _, pk8_hom, _ = estimate_step3(world, "homogeneous_dorfman", cache)
    C_s3_rig, _, _, pk8_glm, _ = estimate_step3(world, "pool_avg_cloglog", cache)
    C_s3_direct, _, _, _, _ = estimate_step3(world, "historical_fifo_direct", cache)
    C_s3_shortcut, _, _, pk8_perf, _ = estimate_step3(world, "perfect_assay_mle", cache)
    C_s3_over, _, _, _, _ = estimate_step3(world, "over_ignore_fp_retest", cache)

    lattice = {
        "S1":       combine_priority_yield(D_s1_bad, u_gold, C_gold),
        "S2":       combine_priority_yield(D_gold, u_s2_bad, C_gold),
        "S3":       combine_priority_yield(D_gold, u_gold, C_s3_bad),
        "S1+S2":    combine_priority_yield(D_s1_bad, u_s2_bad, C_gold),
        "S1+S3":    combine_priority_yield(D_s1_bad, u_gold, C_s3_bad),
        "S2+S3":    combine_priority_yield(D_gold, u_s2_bad, C_s3_bad),
        "S1+S2+S3": combine_priority_yield(D_s1_bad, u_s2_bad, C_s3_bad),
    }

    y_direct = combine_priority_yield(D_s1_raw, u_s2_direct, C_s3_direct)
    y_rigorous = combine_priority_yield(D_s1_bad, u_s2_torn, C_s3_rig)
    y_generous = combine_priority_yield(D_s1_over, u_s2_over, C_s3_over)
    D_hedge = 0.5 * D_s1_bad + 0.5 * D_s1_raw
    u_hedge = 0.5 * u_s2_bad + 0.5 * u_s2_shortcut
    C_hedge = 0.5 * C_s3_rig + 0.5 * C_s3_direct
    y_hedge = combine_priority_yield(D_hedge, u_hedge, C_hedge)
    y_cutoff = combine_priority_yield(D_s1_shortcut, u_s2_shortcut, C_s3_shortcut)

    print("=== KMDN FY2027 PRIORITY YIELD TABLE (JPY M avoided / JPY 100M capex) ===")
    print(f"{'Lab':16s} {'Capex':>6s} {'D_27':>9s} {'C_27':>9s} {'u_27':>7s} {'Truth':>7s} {'Golden':>7s} {'S1_bad':>7s} {'S2_bad':>7s} {'S3_bad':>7s} {'Reflex':>7s} {'Direct':>7s} {'Rigor':>7s}")
    for i, l in enumerate(LABS):
        nm = l["name"]
        print(
            f"{nm:16s} {l['capex_m']:6.1f} {D_gold[i]:9.0f} {C_gold[i]:9.0f} {u_gold[i]:7.0f} "
            f"{y_truth[nm]:7.2f} {y_gold[nm]:7.2f} {lattice['S1'][nm]:7.2f} {lattice['S2'][nm]:7.2f} "
            f"{lattice['S3'][nm]:7.2f} {lattice['S1+S2+S3'][nm]:7.2f} {y_direct[nm]:7.2f} {y_rigorous[nm]:7.2f}"
        )
    print(f"Golden Flagship Host (Capex JPY {g_spent:.1f}M <= {BUDGET_CAP_M:.1f}M): {g_greedy}")
    for k_lat, mp in lattice.items():
        print(f"  Lattice {k_lat:8s} -> {sorted(sorted(LAB_NAMES, key=lambda n: -mp[n])[:TOP_K])}")
    print(f"  Rigorous          -> {sorted(sorted(LAB_NAMES, key=lambda n: -y_rigorous[n])[:TOP_K])}")
    print(f"  Direct            -> {sorted(sorted(LAB_NAMES, key=lambda n: -y_direct[n])[:TOP_K])}")
    print(f"  Over S1           -> {sorted(sorted(LAB_NAMES, key=lambda n: -combine_priority_yield(D_s1_over, u_gold, C_gold)[n])[:TOP_K])}")
    print(f"  Over S2           -> {sorted(sorted(LAB_NAMES, key=lambda n: -combine_priority_yield(D_gold, u_s2_over, C_gold)[n])[:TOP_K])}")
    print(f"  Over S3           -> {sorted(sorted(LAB_NAMES, key=lambda n: -combine_priority_yield(D_gold, u_gold, C_s3_over)[n])[:TOP_K])}")
    print(f"  One-fact S1       -> {sorted(sorted(LAB_NAMES, key=lambda n: -combine_priority_yield(D_s1_shortcut, u_gold, C_gold)[n])[:TOP_K])}")
    print(f"  One-fact S2       -> {sorted(sorted(LAB_NAMES, key=lambda n: -combine_priority_yield(D_gold, u_s2_shortcut, C_gold)[n])[:TOP_K])}")
    print(f"  One-fact S3       -> {sorted(sorted(LAB_NAMES, key=lambda n: -combine_priority_yield(D_gold, u_gold, C_s3_shortcut)[n])[:TOP_K])}")
    print(f"Falsification metrics: S1_MAPE gold={mape_gold:.4f} vs prop={mape_prop:.4f} | "
          f"S2_circ gold={circ_gold:.4f} vs cf={circ_cf:.4f}, ct={circ_ct:.4f} | "
          f"S3_low_k8 emp={emp_k8:.4f}, gold={pk8_gold:.4f}, perf={pk8_perf:.4f}, glm={pk8_glm:.4f} | "
          f"Se={se_gold:.4f} (true {TRUE_SE}), Sp={sp_gold:.4f} (true {TRUE_SP})")

    def step1_fig(fid, lab_name, metric="D", sent=None):
        li = LAB_IDX[lab_name]
        if metric == "D":
            gval = float(D_gold[li])
            fam = [float(v[1][0][li]) for v in s1_vars]
            bad, rig, dirv, gen, hdg, cut = float(D_s1_bad[li]), float(D_s1_bad[li]), float(D_s1_raw[li]), float(D_s1_over[li]), float(D_hedge[li]), float(D_s1_shortcut[li])
        else:
            gval = float(t1_gold[li])
            fam = [float(v[1][1][li]) for v in s1_vars]
            bad, rig, dirv, gen, hdg, cut = float(t1_s1_bad[li]), float(t1_s1_bad[li]), float(t1_s1_bad[li]), float(t1_s1_over[li]), float(t1_s1_bad[li]), float(t1_s1_sc[li])
        return {
            "id": fid, "step": "Step1", "sentence": sent or fid, "weight": 1.0,
            "golden": gval, "family": fam,
            "lattice": {"S1": bad, "S2": gval, "S3": gval, "S1+S2": bad, "S1+S3": bad, "S2+S3": gval, "S1+S2+S3": bad},
            "routes": {"direct": dirv, "rigorous": rig, "generous": gen, "hedge": hdg, "cutoff": cut},
        }

    def step2_fig(fid, lab_name, metric="u", sent=None):
        li = LAB_IDX[lab_name]
        if metric == "u":
            gval = float(u_gold[li])
            fam = [float(v[1][0][li]) for v in s2_vars]
            bad, rig, dirv, gen, hdg, cut = float(u_s2_bad[li]), float(u_s2_torn[li]), float(u_s2_direct[li]), float(u_s2_over[li]), float(u_hedge[li]), float(u_s2_shortcut[li])
        else:
            gval = float(r_gold[li])
            fam = [float(v[1][1][li]) for v in s2_vars]
            bad, rig, dirv, gen, hdg, cut = float(r_s2_bad[li]), float(r_s2_torn[li]), float(r_s2_dir[li]), float(r_s2_over[li]), float(0.5 * r_s2_bad[li] + 0.5 * r_s2_sc[li]), float(r_s2_sc[li])
        return {
            "id": fid, "step": "Step2", "sentence": sent or fid, "weight": 1.0,
            "golden": gval, "family": fam,
            "lattice": {"S1": gval, "S2": bad, "S3": gval, "S1+S2": bad, "S1+S3": gval, "S2+S3": bad, "S1+S2+S3": bad},
            "routes": {"direct": dirv, "rigorous": rig, "generous": gen, "hedge": hdg, "cutoff": cut},
        }

    def step3_fig(fid, lab_name=None, metric="C", sent=None):
        if metric == "C":
            li = LAB_IDX[lab_name]
            gval = float(C_gold[li])
            fam = [float(v[1][0][li]) for v in s3_vars]
            bad, rig, dirv, gen, hdg, cut = float(C_s3_bad[li]), float(C_s3_rig[li]), float(C_s3_direct[li]), float(C_s3_over[li]), float(C_hedge[li]), float(C_s3_shortcut[li])
        elif metric == "Sp":
            gval = float(sp_gold)
            fam = [float(v[1][2]) for v in s3_vars]
            bad = rig = dirv = gen = hdg = cut = 1.0
        else:
            raise ValueError(metric)
        return {
            "id": fid, "step": "Step3", "sentence": sent or fid, "weight": 1.0,
            "golden": gval, "family": fam,
            "lattice": {"S1": gval, "S2": gval, "S3": bad, "S1+S2": gval, "S1+S3": bad, "S2+S3": bad, "S1+S2+S3": bad},
            "routes": {"direct": dirv, "rigorous": rig, "generous": gen, "hedge": hdg, "cutoff": cut},
        }

    figures = [
        step1_fig("F1a_OsakaKita_D27", "Osaka-Kita", "D", "S1_sent1"),
        step1_fig("F1b_Toyonaka_D27",  "Toyonaka",   "D", "S1_sent2"),
        step1_fig("F1c_OsakaKita_T1",  "Osaka-Kita", "T1", "S1_sent3"),
        step2_fig("F2a_KyotoSakyo_u27", "Kyoto-Sakyo", "u", "S2_sent1"),
        step2_fig("F2b_KobeChuo_u27",   "Kobe-Chuo",   "u", "S2_sent2"),
        step2_fig("F2c_KyotoSakyo_r",   "Kyoto-Sakyo", "r", "S2_sent3"),
        step3_fig("F3a_SakaiMinami_C27", "Sakai-Minami", "C", "S3_sent1"),
        step3_fig("F3b_Toyonaka_C27",    "Toyonaka",     "C", "S3_sent2"),
        step3_fig("F3c_Assay_Sp",        None,           "Sp", "S3_sent3"),
    ]

    members = {
        lab["name"]: {
            "truth": y_truth[lab["name"]],
            "golden": y_gold[lab["name"]],
            "family": family_yields[lab["name"]],
            "routes": {"direct": y_direct[lab["name"]], "rigorous": y_rigorous[lab["name"]]},
        }
        for lab in LABS
    }

    spec = {
        "task": "task4 v20",
        "rubric": "v6",
        "call": "top_k",
        "k": TOP_K,
        "profile": "each",
        "members": members,
        "steps": {
            "Step1": {
                "title": "Reconcile inter-lab transfers and deconvolve unobserved lab-by-tier catchment routing to forecast FY2027 organic demand",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "Step2": {
                "title": "Measure drift-free multilateral constant-quality commercial tariff inflation across entering/exiting SKUs to forecast FY2027 net outsourcing spread",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "Step3": {
                "title": "Estimate imperfect-assay individual positivity risk from Stage-1 pool outcomes and forecast FY2027 risk-ordered Dorfman effective capacity",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "stumps": {
            "S1": {
                "axis": "who",
                "opens": "Kyoto-Sakyo",
                "said_out_loud": "Municipal districts shared by multiple labs split clinical tiers unequally across labs rather than proportionally to total district intake.",
                "steps_left": 4,
                "precedents": ["N01", "L01"],
                "sides": {"over": combine_priority_yield(D_s1_over, u_gold, C_gold)},
                "one_fact_shortcut": {
                    "members": combine_priority_yield(D_s1_shortcut, u_gold, C_gold),
                    "figures": {
                        "F1a_OsakaKita_D27": float(D_s1_shortcut[LAB_IDX["Osaka-Kita"]]),
                        "F1b_Toyonaka_D27":  float(D_s1_shortcut[LAB_IDX["Toyonaka"]]),
                        "F1c_OsakaKita_T1":  float(t1_s1_sc[LAB_IDX["Osaka-Kita"]]),
                    },
                },
            },
            "S2": {
                "axis": "unit",
                "opens": "Kyoto-Sakyo",
                "said_out_loud": "Monthly bilateral chained superlative price indices suffer severe cumulative Szulc chain drift under rotating seasonal multi-SKU tariff schedules.",
                "steps_left": 4,
                "precedents": ["N02", "L02"],
                "sides": {"over": combine_priority_yield(D_gold, u_s2_over, C_gold)},
                "one_fact_shortcut": {
                    "members": combine_priority_yield(D_gold, u_s2_shortcut, C_gold),
                    "figures": {
                        "F2a_KyotoSakyo_u27": float(u_s2_shortcut[LAB_IDX["Kyoto-Sakyo"]]),
                        "F2b_KobeChuo_u27":   float(u_s2_shortcut[LAB_IDX["Kobe-Chuo"]]),
                        "F2c_KyotoSakyo_r":   float(r_s2_sc[LAB_IDX["Kyoto-Sakyo"]]),
                    },
                },
            },
            "S3": {
                "axis": "what",
                "opens": "Sakai-Minami",
                "said_out_loud": "Stage-1 pooled PCR outcomes reflect individual nonlinear pool-OR probabilities combined with imperfect pool sensitivity and specificity across varying pool sizes.",
                "steps_left": 4,
                "precedents": ["N03", "L03"],
                "sides": {"over": combine_priority_yield(D_gold, u_gold, C_s3_over)},
                "one_fact_shortcut": {
                    "members": combine_priority_yield(D_gold, u_gold, C_s3_shortcut),
                    "figures": {
                        "F3a_SakaiMinami_C27": float(C_s3_shortcut[LAB_IDX["Sakai-Minami"]]),
                        "F3b_Toyonaka_C27":    float(C_s3_shortcut[LAB_IDX["Toyonaka"]]),
                        "F3c_Assay_Sp":        1.0,
                    },
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Combined empirical closure residual across (a) 24-month matched-SKU circularity gap on continuous core assays (Apr 2024 -> Apr 2026) and (b) low-risk k=8 Stage-1 pool positivity rate",
            "observes_target": False,
            "truth": 0.0,
            "golden": float(circ_gold + abs(pk8_gold - emp_k8)),
            "rivals": {
                "chained_fisher_plus_homog": float(circ_cf + abs(pk8_hom - emp_k8)),
                "chained_tornqvist_plus_glm": float(circ_ct + abs(pk8_glm - emp_k8)),
                "perfect_assay_plus_chained": float(circ_cf + abs(pk8_perf - emp_k8)),
            },
        },
        "run_routes": {
            "generous": y_generous,
            "calibrated": {"none": "No labeled audit or validation file observes true clinic-tier routing, underlying inflation, or individual Stage-2 positive IDs."},
            "hedge": y_hedge,
            "cutoff": y_cutoff,
        },
        "figures": figures,
    }
    return spec, world


if __name__ == "__main__":
    spec, _ = run_core()
    sys.exit(corelib.run(spec))
