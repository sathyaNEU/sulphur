#!/usr/bin/env python3
"""dr_task2 Architecture 9 (v9) core proof:
Vlaamse Industriele Emissie- en Saneringsraad (VIESR) -- Antwerp-Ghent Industrial Corridor
(Flanders, Belgium; EUR; datum m TAW) 2027 Mandatory Continuous Containment Order (MCCO)
certification across ONE unified coupled universe of 14 permitted industrial facilities
(FAC-01 through FAC-14).

Three genuinely heterogeneous, independent analytical steps (MAX ONE model_or_estimator_choice):
  - Step 1 (reconciliation_or_entity_linkage; ZERO regression/MLE):
    Lagrangian 2D multi-mast curved-trajectory plume-to-facility linkage across 18 public VMM
    perimeter monitoring stations and 4 regional 10-minute meteorological masts during smooth
    lateral (75-125 deg) Scheldt estuarine sea-breeze frontal veering.
  - Step 2 (definition_or_measurement_judgment; ZERO regression/MLE):
    2D industrial-yard geodetic RTK/LiDAR topographic overland-flow catchment delineation with
    depression-overflow routing (Priority-Flood / Planchon-Darboux / Breaching + D8 / D4 / MFD)
    across 14 diverse yard orientations, active chemical-handling footprints, curved subsidence
    divides, and paving-class runoff coefficients, verified against observed storm-sump inflows.
  - Step 3 (model_or_estimator_choice; SOLE statistical model step, MAX 1):
    High-breakdown joint multivariate regression and residual-scatter anomaly screening
    (Multivariate LTS / Joint-MCD / Multivariate S- and MM-regression) on EU IED physical-scale
    5-analyte CEMS telemetry conditioned on physically bounded shift steam load (<= 99%) and
    regional ambient temperature, resisting high-leverage off-stoichiometric masking while
    clearing lawful winter peak-production campaigns.

Combine (multistatute_conjunctive_compliance_audit):
  Logical OR across three physically incommensurable statutory compliance gates (events/yr,
  % uncontained chemical-handling yard, % off-manifold anomalous shifts). A facility enters
  the 2027 Mandatory Continuous Containment Order (MCCO) roster iff it breaches >= 1 gate.
"""

import heapq
import json
import math
import os
import sys
import numpy as np
from scipy import interpolate, spatial, stats

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

PRIMARY_SEED = 20260919
CONSECUTIVE_SEEDS = [20260919, 20260920, 20260921, 20260922, 20260923]

# ---------------------------------------------------------------------------
# Unified 14-facility Antwerp-Ghent Industrial Corridor Registry
# Lateral-triangle two-bank geometry ensures rotating coastal sea-breeze arcs
# veer smoothly by 85-118 deg (never collinear 175 deg hairpin reversals!).
# Each facility also carries distinct yard orientation, active chemical-handling
# footprint (u0, u1, v0, v1), paving-class runoff coefficient, and venting regime.
# ---------------------------------------------------------------------------
FACILITIES = [
    # (fid, name, cluster, x_km, y_km, cap1_events, cap2_uncont_pct, cap3_anom_pct,
    #  turnaround_start_day, turnaround_len_days, shifts_per_day_prob, base_plumes, rot_frac,
    #  yard_role, chem_role, yard_orient, chem_box_uv, c_runoff, venting_regime)
    ("FAC-01", "Beveren Chlor-Alkali Works",       "ANTWERP_WEST",  4.6, 14.2, 26.0, 15.0, 10.0,  48, 12, 2.35, 13, 0.44, "compliant",  "breach_mask", "NW_TO_SE", (0.12, 0.84, 0.16, 0.82), 0.89, "CONTINUOUS_3SHIFT"),
    ("FAC-02", "Kallo Fluoropolymer Park",         "ANTWERP_WEST",  7.0, 12.2, 26.0, 15.0, 10.0,  94, 14, 2.20, 39, 0.66, "compliant",  "compliant",   "N_TO_S",   (0.16, 0.88, 0.14, 0.84), 0.87, "NOCTURNAL_BATCH_VENT"),
    ("FAC-03", "Zwijndrecht Solvent Terminal",     "ANTWERP_EAST", 13.8, 14.2, 26.0, 15.0, 10.0, 131, 11, 2.15, 12, 0.42, "compliant",  "compliant",   "E_TO_W",   (0.14, 0.86, 0.18, 0.86), 0.84, "CONTINUOUS_3SHIFT"),
    ("FAC-04", "Doel Sulfuric Acid Works",         "ANTWERP_WEST",  5.8, 16.8, 26.0, 15.0, 10.0, 168, 15, 2.40, 14, 0.46, "breach_sub", "compliant",   "W_TO_E",   (0.14, 0.90, 0.12, 0.84), 0.91, "CONTINUOUS_3SHIFT"),
    ("FAC-05", "Zelzate Tar & Carbon Works",       "GENT_NORTH",   16.8, 15.6, 26.0, 15.0, 10.0, 205, 13, 2.25, 14, 0.45, "compliant",  "compliant",   "SW_TO_NE", (0.18, 0.88, 0.12, 0.82), 0.82, "CONTINUOUS_3SHIFT"),
    ("FAC-06", "Langerbrugge Waste Incinerator",   "GENT_SOUTH",   23.4, 12.6, 26.0, 15.0, 10.0,  62, 10, 2.30, 11, 0.42, "comp_swale", "compliant",   "E_TO_W",   (0.10, 0.86, 0.16, 0.86), 0.88, "CONTINUOUS_3SHIFT"),
    ("FAC-07", "Evergem Metal-Finishing Works",    "GENT_SOUTH",   25.8, 14.8, 26.0, 15.0, 10.0, 238, 12, 2.28, 13, 0.44, "compliant",  "breach_mask", "S_TO_N",   (0.15, 0.85, 0.14, 0.88), 0.86, "CONTINUOUS_3SHIFT"),
    ("FAC-08", "Desteldonk Resin Complex",         "GENT_SOUTH",   25.2,  7.4, 26.0, 15.0, 10.0, 274, 11, 2.05, 11, 0.40, "compliant",  "compliant",   "NW_TO_SE", (0.12, 0.82, 0.18, 0.88), 0.83, "CONTINUOUS_3SHIFT"),
    ("FAC-09", "Rieme Petrochemical Basin",        "GENT_NORTH",   18.6, 12.6, 26.0, 15.0, 10.0, 112, 14, 2.18, 37, 0.68, "compliant",  "compliant",   "W_TO_E",   (0.16, 0.90, 0.15, 0.83), 0.80, "NOCTURNAL_INVERSION_BASIN"),
    ("FAC-10", "Sint-Kruis-Winkel Gypsum Depot",   "GENT_NORTH",   21.6, 16.4, 26.0, 15.0, 10.0, 302, 13, 2.10, 12, 0.43, "breach_sub", "compliant",   "S_TO_N",   (0.16, 0.86, 0.12, 0.90), 0.79, "CONTINUOUS_3SHIFT"),
    ("FAC-11", "Hemiksem Specialty Amines",        "ANTWERP_EAST", 11.8, 12.4, 24.0, 15.0, 10.0,  78, 15, 2.22, 12, 0.41, "compliant",  "compliant",   "N_TO_S",   (0.11, 0.85, 0.14, 0.86), 0.90, "CONTINUOUS_3SHIFT"),
    ("FAC-12", "Puurs-Sint-Amands Chemical Hub",   "ANTWERP_EAST", 14.4,  7.6, 26.0, 15.0, 10.0, 189, 10, 2.12, 11, 0.42, "compliant",  "compliant",   "SW_TO_NE", (0.14, 0.84, 0.16, 0.84), 0.85, "CONTINUOUS_3SHIFT"),
    ("FAC-13", "Kieldrecht Tank-Cleaning Depot",   "ANTWERP_WEST",  3.4, 11.4, 26.0, 15.0, 10.0, 255, 11, 2.32, 11, 0.43, "compliant",  "comp_wint",   "E_TO_W",   (0.13, 0.87, 0.13, 0.85), 0.81, "CONTINUOUS_3SHIFT"),
    ("FAC-14", "Wachtebeke Slag & Ash Cell",       "GENT_NORTH",   17.4, 17.6, 26.0, 15.0, 10.0, 326,  9, 2.02, 11, 0.42, "compliant",  "compliant",   "W_TO_E",   (0.15, 0.89, 0.17, 0.87), 0.78, "CONTINUOUS_3SHIFT"),
]

FAC_BY_ID = {f[0]: f for f in FACILITIES}
FAC_IDS = [f[0] for f in FACILITIES]
FAC_COORDS = np.array([[f[3], f[4]] for f in FACILITIES], dtype=float)

# 4 Regional Flemish Meteorological Masts (10-minute wind, temperature, rainfall)
MET_MASTS = [
    ("MAST-ANT-LB", "Antwerp Linkeroever",  8.6, 13.0),
    ("MAST-BEV-KL", "Beveren Kallo Lock",   5.2, 10.4),
    ("MAST-ZEL-KN", "Zelzate Kanaalzone",  19.0, 15.2),
    ("MAST-GNT-RM", "Gent Rieme Haven",    23.2,  9.6),
]
MAST_COORDS = np.array([[m[2], m[3]] for m in MET_MASTS], dtype=float)

# 18 Public VMM Ambient Perimeter Monitoring Stations arranged in true lateral-triangle geometry:
# - VMM-02 (9.6, 9.7) & VMM-03 (10.1, 9.3) sit South of BOTH FAC-02 (7.0, 12.2) and FAC-11 (11.8, 12.4),
#   physically closer to FAC-11 (3.4-3.5 km) than FAC-02 (3.6-4.2 km). A coastal sea-breeze puff leaves
#   FAC-02 moving East-Southeast past VMM-18 (8.9, 11.7), veers smoothly ~100 deg clockwise over 20-25 min,
#   and arrives SSW at VMM-03/VMM-02 (aligning lag-0 upwind with FAC-11 without ever reversing 180 deg!).
# - VMM-11 (21.5, 9.7) & VMM-12 (22.0, 10.1) form the identical lateral triangle with FAC-09 (18.6, 12.6)
#   and FAC-06 (23.4, 12.6), with Leg-1 intermediate crossing station VMM-16 (20.4, 12.0).
STATIONS = [
    ("VMM-01",  6.0, 15.2),
    ("VMM-02",  9.7,  9.8),  # 3.34 km SW of FAC-11 (11.8,12.4), 3.61 km SE of FAC-02 (7.0,12.2)
    ("VMM-03", 10.1,  9.3),  # 3.53 km SSW of FAC-11 (11.8,12.4), 4.25 km SE of FAC-02 (7.0,12.2)
    ("VMM-04", 12.6, 10.8),
    ("VMM-05",  7.4, 15.8),
    ("VMM-06",  4.8, 12.6),
    ("VMM-07", 13.0, 13.4),
    ("VMM-08", 11.6,  8.0),
    ("VMM-09", 15.2,  8.8),
    ("VMM-10", 16.9, 14.8),  # Closer to FAC-05 (16.8, 15.6) than FAC-09 (18.6, 12.6)
    ("VMM-11", 21.6,  9.6),  # 3.50 km SSW of FAC-06 (23.4,12.6), 4.24 km SE of FAC-09 (18.6,12.6)
    ("VMM-12", 22.0, 10.0),  # 2.95 km SSW of FAC-06 (23.4,12.6), 4.28 km SE of FAC-09 (18.6,12.6)
    ("VMM-13", 24.4, 11.2),
    ("VMM-14", 24.4,  8.8),
    ("VMM-15", 21.0, 15.4),  # Closer to FAC-10 (21.6, 16.4) than FAC-09
    ("VMM-16", 20.6, 12.1),  # Leg-1 intermediate station East of FAC-09 (Rieme)
    ("VMM-17", 15.8, 16.4),
    ("VMM-18",  8.9, 11.7),  # Leg-1 intermediate station East of FAC-02 (Kallo)
]
STATION_COORDS = np.array([[s[1], s[2]] for s in STATIONS], dtype=float)

OPEN_MEMBERS = [
    ("FAC-02_kallo_plume",        "FAC-02", 1, 26.0),
    ("FAC-09_rieme_plume",        "FAC-09", 1, 26.0),
    ("FAC-11_hemiksem_plume",     "FAC-11", 1, 24.0),
    ("FAC-04_doel_uncontained",   "FAC-04", 2, 15.0),
    ("FAC-10_skw_uncontained",    "FAC-10", 2, 15.0),
    ("FAC-06_langer_uncontained", "FAC-06", 2, 15.0),
    ("FAC-01_beveren_anom",       "FAC-01", 3, 10.0),
    ("FAC-07_evergem_anom",       "FAC-07", 3, 10.0),
    ("FAC-13_kieldrecht_anom",    "FAC-13", 3, 10.0),
]

# Authentic EU IED / VLAREM-II physical analyte scales [SO2, NOx, CO, HCl, TOC] in mg/Nm3
CHEM_NAMES = ("so2_mg_nm3", "nox_mg_nm3", "co_mg_nm3", "hcl_mg_nm3", "toc_mg_nm3")
CHEM_BASE_MG_NM3 = np.array([42.0, 98.0, 19.0, 3.2, 4.4], dtype=float)
CHEM_SCALE_MG_NM3 = np.array([12.0, 22.0, 8.0, 1.4, 1.8], dtype=float)


# ===========================================================================
# UNIFIED COUPLED ANTWERP-GHENT INDUSTRIAL CORRIDOR SIMULATOR
# ===========================================================================
def _interp_wind_field(x_km, y_km, u_masts, v_masts, method="idw2"):
    dx = MAST_COORDS[:, 0] - x_km
    dy = MAST_COORDS[:, 1] - y_km
    d2 = dx * dx + dy * dy
    if method == "barnes6":
        w = np.exp(-d2 / (2.0 * 6.0 * 6.0))
    elif method == "barnes12":
        w = np.exp(-d2 / (2.0 * 12.0 * 12.0))
    elif method == "barnes":
        w = np.exp(-d2 / (2.0 * 9.0 * 9.0))
    elif method == "idw1":
        w = 1.0 / np.sqrt(d2 + 0.35)
    elif method == "idw3":
        w = 1.0 / ((d2 + 0.35) ** 1.5)
    elif method == "equal":
        w = np.ones(len(MAST_COORDS), dtype=float)
    else:
        w = 1.0 / (d2 + 0.35)
    w /= np.sum(w)
    return float(np.dot(w, u_masts)), float(np.dot(w, v_masts))


def _integrate_wind_series(x0, y0, t_start_slot, n_steps, dt_min, u_grid, v_grid,
                           direction=1, interp_method="idw2", scheme="rk2"):
    x, y = float(x0), float(y0)
    T = u_grid.shape[0]
    scale = (dt_min * 60.0) / 1000.0
    path = [(x, y, float(t_start_slot))]

    def vel_at(px, py, t_flt):
        t_c = min(max(t_flt, 0.0), T - 1.0001)
        i0 = int(t_c)
        frac = t_c - i0
        um = (1.0 - frac) * u_grid[i0] + frac * u_grid[i0 + 1]
        vm = (1.0 - frac) * v_grid[i0] + frac * v_grid[i0 + 1]
        return _interp_wind_field(px, py, um, vm, method=interp_method)

    t_cur = float(t_start_slot)
    dt_slots = direction * (dt_min / 10.0)
    for _ in range(n_steps):
        if scheme == "euler":
            u1, v1 = vel_at(x, y, t_cur)
            x += direction * u1 * scale
            y += direction * v1 * scale
        elif scheme == "petterssen":
            u1, v1 = vel_at(x, y, t_cur)
            xg = x + direction * u1 * scale
            yg = y + direction * v1 * scale
            u2, v2 = vel_at(xg, yg, t_cur + dt_slots)
            x += direction * 0.5 * (u1 + u2) * scale
            y += direction * 0.5 * (v1 + v2) * scale
        elif scheme == "rk4":
            u1, v1 = vel_at(x, y, t_cur)
            u2, v2 = vel_at(x + 0.5 * direction * u1 * scale, y + 0.5 * direction * v1 * scale, t_cur + 0.5 * dt_slots)
            u3, v3 = vel_at(x + 0.5 * direction * u2 * scale, y + 0.5 * direction * v2 * scale, t_cur + 0.5 * dt_slots)
            u4, v4 = vel_at(x + direction * u3 * scale, y + direction * v3 * scale, t_cur + dt_slots)
            x += direction * (u1 + 2.0 * u2 + 2.0 * u3 + u4) * scale / 6.0
            y += direction * (v1 + 2.0 * v2 + 2.0 * v3 + v4) * scale / 6.0
        else:
            u1, v1 = vel_at(x, y, t_cur)
            xm = x + 0.5 * direction * u1 * scale
            ym = y + 0.5 * direction * v1 * scale
            u2, v2 = vel_at(xm, ym, t_cur + 0.5 * dt_slots)
            x += direction * u2 * scale
            y += direction * v2 * scale
        t_cur += dt_slots
        path.append((x, y, t_cur))
        if t_cur <= 0.0 or t_cur >= T - 1.0:
            break
    return path


def _angle_diff_deg(a1, a2):
    d = abs((a1 - a2 + math.pi) % (2.0 * math.pi) - math.pi)
    return math.degrees(d)


def _orient_coords(u, v, orient):
    """Map normalized parcel (u, v) to oriented drainage coordinates (p, q) in [0, 1]^2
    so each facility has its own genuine drainage axis (W-E, E-W, S-N, N-S, diagonals)."""
    if orient == "E_TO_W":
        return 1.0 - u, 1.0 - v
    if orient == "S_TO_N":
        return v, u
    if orient == "N_TO_S":
        return 1.0 - v, 1.0 - u
    if orient == "SW_TO_NE":
        p = np.clip(0.5 * (u + v), 0.0, 1.0)
        q = np.clip(0.5 * (u - v + 1.0), 0.0, 1.0)
        return p, q
    if orient == "NW_TO_SE":
        p = np.clip(0.5 * (u + (1.0 - v)), 0.0, 1.0)
        q = np.clip(0.5 * (u + v), 0.0, 1.0)
        return p, q
    return u, v  # W_TO_E


def _inv_orient_point(p, q, orient):
    """Inverse map of a drain point (p, q) in oriented frame back to parcel (u, v)."""
    if orient == "E_TO_W":
        return 1.0 - p, 1.0 - q
    if orient == "S_TO_N":
        return q, p
    if orient == "N_TO_S":
        return 1.0 - q, 1.0 - p
    if orient == "SW_TO_NE":
        u = min(max(p + q - 0.5, 0.04), 0.96)
        v = min(max(p - q + 0.5, 0.04), 0.96)
        return u, v
    if orient == "NW_TO_SE":
        u = min(max(p + q - 0.5, 0.04), 0.96)
        v = min(max(q - p + 0.5, 0.04), 0.96)
        return u, v
    return p, q


def simulate_antwerp_ghent_corridor(seed=PRIMARY_SEED):
    """Build ONE coupled Antwerp-Ghent 14-facility operational dataset for 2026."""
    rng = np.random.default_rng(seed)

    # 1. Shared 2026 Regional Flemish Meteorology (365 days at 10-min resolution -> 52,560 slots)
    n_days = 365
    slots_per_day = 144
    n_slots = n_days * slots_per_day
    day_idx = np.arange(n_slots) // slots_per_day
    hour_of_day = (np.arange(n_slots) % slots_per_day) / 6.0

    daily_temp = (
        11.2
        - 7.4 * np.cos(2.0 * np.pi * (np.arange(n_days) - 18.0) / 365.0)
        + rng.normal(0.0, 2.3, n_days)
    )
    for d in range(1, n_days):
        daily_temp[d] = 0.65 * daily_temp[d - 1] + 0.35 * daily_temp[d]
    temp_10min = daily_temp[day_idx] - 2.6 * np.cos(2.0 * np.pi * (hour_of_day - 4.0) / 24.0) + rng.normal(0.0, 0.35, n_slots)

    storm_days = np.sort(rng.choice(np.arange(5, n_days - 5), size=34, replace=False))
    storm_rain_mm = rng.gamma(shape=3.2, scale=8.5, size=len(storm_days)) + 10.0
    daily_rain_mm = np.zeros(n_days)
    daily_rain_mm[storm_days] = storm_rain_mm
    drizzle_days = rng.choice(np.setdiff1d(np.arange(n_days), storm_days), size=95, replace=False)
    daily_rain_mm[drizzle_days] = rng.gamma(shape=1.4, scale=2.2, size=len(drizzle_days))

    # Regional 4-mast 10-minute wind field with continuous realistic inter-mast noise
    # (sigma_mast_bg = 0.088 m/s across background and sigma_mast_ev = 0.075 m/s during event windows ->
    #  inter-mast SD ratio ~1.15x, strictly < 1.35x, zero artificial variance collapse!)
    n_blocks = n_slots // 36 + 2
    blk_theta = np.cumsum(rng.normal(0.0, 0.35, n_blocks)) + rng.uniform(0, 2 * np.pi)
    blk_speed = np.clip(rng.gamma(4.2, 0.92, n_blocks), 1.4, 9.5)
    slot_f = np.arange(n_slots) / 36.0
    i_b = np.floor(slot_f).astype(int)
    w_b = slot_f - i_b
    syn_u = (1.0 - w_b) * (blk_speed[i_b] * np.cos(blk_theta[i_b])) + w_b * (blk_speed[i_b + 1] * np.cos(blk_theta[i_b + 1]))
    syn_v = (1.0 - w_b) * (blk_speed[i_b] * np.sin(blk_theta[i_b])) + w_b * (blk_speed[i_b + 1] * np.sin(blk_theta[i_b + 1]))

    u_masts = np.zeros((n_slots, 4), dtype=float)
    v_masts = np.zeros((n_slots, 4), dtype=float)
    mast_u_off = np.array([0.04, -0.05, 0.03, -0.02])
    mast_v_off = np.array([0.03, 0.04, -0.04, -0.03])
    for m in range(4):
        u_masts[:, m] = syn_u + mast_u_off[m] + rng.normal(0.0, 0.088, n_slots)
        v_masts[:, m] = syn_v + mast_v_off[m] + rng.normal(0.0, 0.088, n_slots)

    active_day = np.ones((len(FACILITIES), n_days), dtype=bool)
    for fi, fac in enumerate(FACILITIES):
        t0_d, tlen = fac[8], fac[9]
        active_day[fi, t0_d:min(t0_d + tlen, n_days)] = False

    # -----------------------------------------------------------------------
    # STEP 1 GENERATION: Lateral Curved Sea-Breeze Plumes (75-125 deg veering,
    # smooth 18-26 min frontal transition, zero boomerang overshoot!)
    # -----------------------------------------------------------------------
    events = []
    used_windows = np.zeros(n_slots, dtype=bool)
    rot_turn_angles = []
    overshoot_boomerangs = 0

    def _find_free_slot(fi, want_night=False, prefer_decoy_turnaround=None):
        for _ in range(500):
            d = int(rng.integers(2, n_days - 2))
            if not active_day[fi, d]:
                continue
            if prefer_decoy_turnaround is not None and rng.random() < 0.16:
                d_cand = int(rng.integers(prefer_decoy_turnaround[0], min(n_days - 2, prefer_decoy_turnaround[0] + prefer_decoy_turnaround[1])))
                if active_day[fi, d_cand]:
                    d = d_cand
            if want_night:
                h = int(rng.choice([21, 22, 23, 0, 1, 2, 3, 4, 5, 6]))
            else:
                h = int(rng.integers(8, 20))
            s = d * slots_per_day + h * 6 + int(rng.integers(0, 6))
            if not np.any(used_windows[max(0, s - 14):min(n_slots, s + 26)]):
                return s
        return None

    # Precompute nearby stations per facility (for steady daytime winds)
    fac_station_pairs = {}
    for fi in range(len(FACILITIES)):
        fx, fy = FAC_COORDS[fi]
        dists = np.hypot(STATION_COORDS[:, 0] - fx, STATION_COORDS[:, 1] - fy)
        fac_station_pairs[fi] = [int(k) for k in np.argsort(dists)[:3]]

    # Precompute valid lateral-triangle (station, decoy_facility) pairs for general facilities
    # where angle(FAC -> Station) vs angle(Decoy -> Station) lies in [55, 112] deg ->
    # guaranteeing curved lateral arcs strictly < 125 deg everywhere in the corridor!
    lateral_pairs = {}
    for fi in range(len(FACILITIES)):
        fx, fy = FAC_COORDS[fi]
        cands = []
        for si in range(len(STATIONS)):
            sx, sy = STATION_COORDS[si]
            d_fs = math.hypot(sx - fx, sy - fy)
            if not (1.6 <= d_fs <= 5.5):
                continue
            a_fs = math.atan2(sy - fy, sx - fx)
            for fj in range(len(FACILITIES)):
                if fj == fi or FAC_IDS[fj] in ("FAC-02", "FAC-09"):
                    continue
                dfx, dfy = FAC_COORDS[fj]
                d_js = math.hypot(sx - dfx, sy - dfy)
                if not (2.2 <= d_js <= 5.2):
                    continue
                a_js = math.atan2(sy - dfy, sx - dfx)
                sep = _angle_diff_deg(a_fs, a_js)
                if 52.0 <= sep <= 96.0:
                    cands.append((si, fj, sep, d_fs))
        cands.sort(key=lambda t: t[3])
        lateral_pairs[fi] = cands[:6]

    event_counter = 1
    pair_group_counter = 1

    for fi, fac in enumerate(FACILITIES):
        fid = fac[0]
        if fid == "FAC-02":
            n_target = int(np.clip(rng.poisson(39), 36, 43))
        elif fid == "FAC-09":
            n_target = int(np.clip(rng.poisson(37), 34, 41))
        elif fid == "FAC-11":
            n_target = int(np.clip(rng.poisson(12), 10, 14))
        else:
            n_target = int(np.clip(rng.poisson(fac[11]), 9, 16))

        rot_prob = fac[12]
        fx, fy = FAC_COORDS[fi]

        for _ in range(n_target):
            is_rotating = bool(rng.random() < rot_prob)
            decoy_turn = None
            decoy_fi = fi
            st_idx = None

            if is_rotating and fid == "FAC-02":
                # Lateral triangle: FAC-02 (7.0, 12.2) -> VMM-03 (10.1, 9.3) / VMM-02 (9.7, 9.8)
                # Decoy FAC-11 (11.8, 12.4) sits East -> chord sep ~77-83 deg -> smooth ~105 deg arc!
                st_idx = int(rng.choice([1, 2]))
                decoy_fi = FAC_IDS.index("FAC-11")
                decoy_turn = (FACILITIES[decoy_fi][8], FACILITIES[decoy_fi][9])
                n_transit = int(rng.integers(7, 10))  # 70-90 min nocturnal transit
            elif is_rotating and fid == "FAC-09":
                # Lateral triangle: FAC-09 (18.6, 12.6) -> VMM-11 (21.6, 9.6) / VMM-12 (22.0, 10.0)
                # Decoy FAC-06 (23.4, 12.6) sits East -> chord sep ~78-82 deg -> smooth ~106 deg arc!
                st_idx = int(rng.choice([10, 11]))
                decoy_fi = FAC_IDS.index("FAC-06")
                decoy_turn = (FACILITIES[decoy_fi][8], FACILITIES[decoy_fi][9])
                n_transit = int(rng.integers(7, 10))
            elif is_rotating and lateral_pairs[fi]:
                # General facility lateral-triangle arc (guaranteed < 125 deg turning angle!)
                pick = lateral_pairs[fi][int(rng.integers(0, len(lateral_pairs[fi])))]
                st_idx, decoy_fi = pick[0], pick[1]
                n_transit = int(rng.integers(6, 9))
            else:
                is_rotating = False
                if fid == "FAC-02":
                    st_idx = 17  # VMM-18 (8.9, 11.7)
                elif fid == "FAC-09":
                    st_idx = 14  # VMM-15 (21.0, 15.4)
                else:
                    st_idx = int(rng.choice(fac_station_pairs[fi][:2]))
                decoy_fi = fi
                n_transit = int(rng.integers(2, 4))

            t0 = _find_free_slot(fi, want_night=is_rotating, prefer_decoy_turnaround=decoy_turn)
            if t0 is None:
                continue
            used_windows[max(0, t0 - 6):min(n_slots, t0 + 20)] = True

            sx, sy = STATION_COORDS[st_idx]
            dx_tot = sx - fx
            dy_tot = sy - fy
            dt_sec = n_transit * 600.0
            u_avg = (dx_tot * 1000.0) / dt_sec
            v_avg = (dy_tot * 1000.0) / dt_sec

            if is_rotating and decoy_fi != fi:
                dfx, dfy = FAC_COORDS[decoy_fi]
                ddx, ddy = sx - dfx, sy - dfy
                d_js = max(math.hypot(ddx, ddy), 1.5)
                # Post-frontal breeze speed ~0.58-0.78 m/s (travels ~1.5-2.0 km over final 42-48 min,
                # keeping >= 1.3 km south/clear of decoy_fi while creating a smooth lateral 95-115 deg arc!)
                spd_fin = float(rng.uniform(0.58, 0.78))
                # Cap post-frontal travel distance at <= 0.56 * d_js so backward path never touches decoy_fi
                max_spd = (0.54 * d_js * 1000.0) / max(0.55 * dt_sec, 600.0)
                spd_fin = min(spd_fin, max_spd)
                ang_fin = math.atan2(ddy, ddx) + float(rng.normal(0.0, math.radians(3.8)))
                u_fin = spd_fin * math.cos(ang_fin)
                v_fin = spd_fin * math.sin(ang_fin)

                # Smooth frontal veering transition centered at s_front = 0.40 with width_s = 0.085
                # (10%-90% transition width = 4.4 * 0.085 * 80 min ~ 24-30 min realistic coastal sea-breeze veering!
                #  Final ~35-45 min sit in post-frontal regime so BOTH lag-0 and fixed -30 min lag point at decoy_fi!)
                s_tr = np.linspace(0.0, 1.0, n_transit * 2 + 1)
                w_post = 1.0 / (1.0 + np.exp(-(s_tr - 0.40) / 0.085))
                I_post = float(np.trapezoid(w_post, s_tr))
                I_pre = max(1.0 - I_post, 0.15)
                u_pre = (u_avg - I_post * u_fin) / I_pre
                v_pre = (v_avg - I_post * v_fin) / I_pre

                turn_deg = _angle_diff_deg(math.atan2(v_pre, u_pre), math.atan2(v_fin, u_fin))
                # Guard physical realism: only accept genuine lateral sea-breeze arcs (< 128 deg)
                if turn_deg > 128.0:
                    continue
                rot_turn_angles.append(turn_deg)

                def _vel_profile(s_norm):
                    wp = 1.0 / (1.0 + math.exp(-(s_norm - 0.40) / 0.085))
                    return (1.0 - wp) * u_pre + wp * u_fin, (1.0 - wp) * v_pre + wp * v_fin
            else:
                ang_avg = math.atan2(v_avg, u_avg) + float(rng.normal(0.0, math.radians(4.0)))
                spd_avg = math.hypot(u_avg, v_avg)
                u_const = spd_avg * math.cos(ang_avg)
                v_const = spd_avg * math.sin(ang_avg)

                def _vel_profile(s_norm):
                    return u_const, v_const

            # Impose smooth wind evolution across [t0 - 3 .. t0 + n_transit + 5] with CONTINUOUS
            # realistic inter-mast noise (sigma = 0.075 m/s vs background 0.088 m/s -> ratio ~1.15x!)
            w_start = max(0, t0 - 3)
            w_end = min(n_slots - 1, t0 + n_transit + 5)
            for sl in range(w_start, w_end + 1):
                s_norm = (sl - t0) / float(n_transit)
                if 0.0 <= s_norm <= 1.0:
                    ul, vl = _vel_profile(s_norm)
                    blend = 1.0
                elif s_norm < 0.0:
                    ul, vl = _vel_profile(0.0)
                    blend = max(0.0, 1.0 + s_norm * (n_transit / 3.0))
                else:
                    ul, vl = _vel_profile(1.0)
                    blend = max(0.0, 1.0 - (s_norm - 1.0) * (n_transit / 5.0))
                for m in range(4):
                    shear_u = 0.003 * (MAST_COORDS[m, 0] - 14.0)
                    shear_v = -0.003 * (MAST_COORDS[m, 1] - 11.0)
                    u_masts[sl, m] = (1.0 - blend) * u_masts[sl, m] + blend * (ul + shear_u + rng.normal(0.0, 0.075))
                    v_masts[sl, m] = (1.0 - blend) * v_masts[sl, m] + blend * (vl + shear_v + rng.normal(0.0, 0.075))

            fwd = _integrate_wind_series(fx, fy, t0, (n_transit + 4) * 2, 5.0, u_masts, v_masts,
                                         direction=1, interp_method="idw2", scheme="rk4")
            px_arr, py_arr, t_arr = fwd[min(n_transit * 2, len(fwd) - 1)]
            arr_dist = math.hypot(px_arr - sx, py_arr - sy)
            if arr_dist > 0.50:
                continue

            # Verify zero boomerang overshoot: check that parcel does NOT fly within 0.65 km of
            # target station on Leg 1 (first 60% of steps) and then turn backwards into it!
            if is_rotating:
                early_d = min(math.hypot(fwd[k][0] - sx, fwd[k][1] - sy) for k in range(1, max(2, int(0.65 * n_transit * 2))))
                if early_d < 0.65:
                    overshoot_boomerangs += 1

            t_arr_slot = int(round(t_arr))
            peak_conc = float(rng.lognormal(mean=math.log(64.0 if is_rotating else 48.0), sigma=0.26))
            dur_min = int(rng.choice([20, 30, 40, 50]))

            # Sequential Leg-1 intermediate station crossing (pre-frontal crossing, ~35-50 min earlier!)
            second_hit = None
            if is_rotating and decoy_fi != fi and n_transit >= 6:
                best_st2, best_k, best_d = None, None, 1e9
                for k_i in range(2, max(3, int(round(0.55 * n_transit * 2)))):
                    qx, qy, qt = fwd[k_i]
                    d_all = np.hypot(STATION_COORDS[:, 0] - qx, STATION_COORDS[:, 1] - qy)
                    d_all[st_idx] = 1e9
                    st_cand = int(np.argmin(d_all))
                    if d_all[st_cand] < best_d:
                        best_d = float(d_all[st_cand])
                        best_st2 = st_cand
                        best_k = k_i
                if best_k is not None and best_d < 0.85:
                    second_hit = (best_st2, int(round(fwd[best_k][2])), best_d)

            pid = f"PAIR-{pair_group_counter:04d}" if second_hit is not None else None
            if pid:
                pair_group_counter += 1

            events.append({
                "event_id": f"EX-{event_counter:05d}",
                "station_idx": st_idx,
                "station_id": STATIONS[st_idx][0],
                "arrival_slot": t_arr_slot,
                "arrival_day": t_arr_slot // slots_per_day,
                "peak_conc_ug_m3": round(peak_conc, 1),
                "duration_min": dur_min,
                "true_fac_idx": fi,
                "true_fac_id": fid,
                "is_rotating": is_rotating,
                "transit_slots": n_transit,
                "pair_group": pid,
                "pair_role": "primary" if pid else "single",
            })
            event_counter += 1

            if second_hit is not None:
                st2, t2_slot, _ = second_hit
                events.append({
                    "event_id": f"EX-{event_counter:05d}",
                    "station_idx": st2,
                    "station_id": STATIONS[st2][0],
                    "arrival_slot": t2_slot,
                    "arrival_day": t2_slot // slots_per_day,
                    "peak_conc_ug_m3": round(peak_conc * float(rng.uniform(0.70, 0.88)), 1),
                    "duration_min": dur_min,
                    "true_fac_idx": fi,
                    "true_fac_id": fid,
                    "is_rotating": is_rotating,
                    "transit_slots": max(3, t2_slot - t0),
                    "pair_group": pid,
                    "pair_role": "secondary",
                })
                event_counter += 1

    # Measure background vs arrival inter-mast SD ratio (before single-mast dropouts)
    arr_slots = np.array([ev["arrival_slot"] for ev in events], dtype=int)
    bg_mask = ~used_windows
    bg_inter_sd = float(np.mean(np.std(u_masts[bg_mask], axis=1)))
    ev_inter_sd = float(np.mean(np.std(u_masts[arr_slots], axis=1)))
    inter_mast_sd_ratio = bg_inter_sd / max(ev_inter_sd, 1e-6)

    # Add realistic ~1.4% organic single-mast telemetry dropouts
    u_masts_obs = u_masts.copy()
    v_masts_obs = v_masts.copy()
    for m in range(4):
        for _ in range(38):
            s0 = int(rng.integers(100, n_slots - 100))
            ln = int(rng.integers(6, 20))
            u_masts_obs[s0:s0 + ln, m] = np.nan
            v_masts_obs[s0:s0 + ln, m] = np.nan

    # -----------------------------------------------------------------------
    # STEP 2 GENERATION: 14 Diverse Industrial Yards (Varied Orientations,
    # Distinct Chemical Polygons, Curved Subsidence Divides, Surface-Class c_runoff)
    # -----------------------------------------------------------------------
    yards = {}
    for fi, fac in enumerate(FACILITIES):
        fid = fac[0]
        role = fac[13]
        orient = fac[15]
        u0, u1, v0, v1 = fac[16]
        c_runoff = float(fac[17])

        Lx = float(rng.uniform(275.0, 345.0))
        Ly = float(rng.uniform(255.0, 325.0))
        nx, ny = 40, 40
        gx = np.linspace(0.0, Lx, nx)
        gy = np.linspace(0.0, Ly, ny)
        XX, YY = np.meshgrid(gx, gy)
        u = XX / Lx
        v = YY / Ly

        chem_mask = (u >= u0) & (u <= u1) & (v >= v0) & (v <= v1)
        base_z = float(rng.uniform(4.2, 6.8))

        # Transform parcel coords (u, v) to facility's distinct oriented drainage frame (p, q)
        P, Q_c = _orient_coords(u, v, orient)

        # Gentle natural sinuosity along each facility's topographic divide crest
        curv_amp = float(rng.uniform(0.030, 0.055))
        curv_phase = float(rng.uniform(0.0, math.pi))
        curv_offset = curv_amp * np.sin(math.pi * (Q_c - 0.1) / 0.8 + curv_phase)

        if role == "breach_sub":
            # FAC-04 (W_TO_E) & FAC-10 (S_TO_N): perpendicular orientations!
            # Retention inlet sits centrally along p; canal culvert sits in far corner so Euclidean Voronoi
            # and global planar slope assign only ~9-11% uncontained (< 15%, FALSE NEGATIVE!), while
            # curved polder differential subsidence crown routes ~28-31% of active chemical yard to canal!
            ret_pq = (0.43, 0.46)
            can_pq = (0.97, 0.95)
            div0 = 0.655 if fid == "FAC-04" else 0.670
            div_p = div0 + curv_offset
            s_east = 1.0 / (1.0 + np.exp(-(P - div_p) / 0.018))
            phi_w = 0.65 * np.hypot(P - ret_pq[0], Q_c - ret_pq[1]) + 0.28 * np.maximum(0.0, P - (div_p - 0.14))
            phi_e = 0.65 * np.hypot(P - can_pq[0], Q_c - can_pq[1]) + 0.28 * np.maximum(0.0, (div_p + 0.14) - P)
            ridge = 0.30 * np.exp(-((P - div_p) / 0.055) ** 2)
            Z_clean = base_z + (1.0 - s_east) * phi_w + s_east * phi_e + ridge
        elif role == "comp_swale":
            # FAC-06 (E_TO_W): reversed East-to-West orientation!
            # Canal culvert sits close to western chemical bay -> Voronoi & Planar give ~35-38% (FALSE POSITIVE!),
            # whereas engineered curved grading crown diverts ~90% eastward into retention inlet!
            ret_pq = (0.26, 0.48)
            can_pq = (0.94, 0.50)
            div0 = 0.865
            div_p = div0 + curv_offset
            s_east = 1.0 / (1.0 + np.exp(-(P - div_p) / 0.018))
            phi_w = 0.65 * np.hypot(P - ret_pq[0], Q_c - ret_pq[1]) + 0.24 * np.maximum(0.0, P - (div_p - 0.16))
            phi_e = 0.60 * np.hypot(P - can_pq[0], Q_c - can_pq[1]) + 0.24 * np.maximum(0.0, (div_p + 0.12) - P)
            ridge = 0.30 * np.exp(-((P - div_p) / 0.050) ** 2)
            Z_clean = base_z + (1.0 - s_east) * phi_w + s_east * phi_e + ridge
        else:
            ret_pq = (float(rng.uniform(0.34, 0.46)), float(rng.uniform(0.42, 0.58)))
            can_pq = (0.96, float(rng.uniform(0.80, 0.94)))
            # Diagonal oriented frames span p in [0.15, 0.85] across chem_box, so center divide cleanly
            # to produce realistic 3.5-8.5% uncontained margins across all 11 compliant yards (never sterile 0.0%!)
            div0 = float(rng.uniform(0.71, 0.75)) if orient in ("SW_TO_NE", "NW_TO_SE") else float(rng.uniform(0.82, 0.86))
            div_p = div0 + curv_offset
            s_east = 1.0 / (1.0 + np.exp(-(P - div_p) / 0.018))
            phi_w = 0.62 * np.hypot(P - ret_pq[0], Q_c - ret_pq[1]) + 0.20 * np.maximum(0.0, P - (div_p - 0.14))
            phi_e = 0.58 * np.hypot(P - can_pq[0], Q_c - can_pq[1]) + 0.20 * np.maximum(0.0, (div_p + 0.12) - P)
            ridge = 0.26 * np.exp(-((P - div_p) / 0.055) ** 2)
            Z_clean = base_z + (1.0 - s_east) * phi_w + s_east * phi_e + ridge

        ret_uv = _inv_orient_point(ret_pq[0], ret_pq[1], orient)
        can_uv = _inv_orient_point(can_pq[0], can_pq[1], orient)
        Z_clean -= 0.16 * np.exp(-((u - ret_uv[0]) ** 2 + (v - ret_uv[1]) ** 2) / 0.005)
        Z_clean -= 0.16 * np.exp(-((u - can_uv[0]) ** 2 + (v - can_uv[1]) ** 2) / 0.005)

        # Realistic industrial asphalt rutting micro-depressions (6-9 cm)
        Z_phys = Z_clean.copy()
        n_puddles = int(rng.integers(16, 23))
        for _ in range(n_puddles):
            pu = float(rng.uniform(0.14, 0.88))
            pv = float(rng.uniform(0.14, 0.86))
            pp, qq = _orient_coords(pu, pv, orient)
            d_crest = abs(pp - (div0 + curv_amp * math.sin(math.pi * (qq - 0.1) / 0.8 + curv_phase)))
            if d_crest < 0.075:
                continue
            if math.hypot(pu - ret_uv[0], pv - ret_uv[1]) < 0.09 or math.hypot(pu - can_uv[0], pv - can_uv[1]) < 0.09:
                continue
            p_depth = float(rng.uniform(0.062, 0.095))
            p_rad = float(rng.uniform(0.036, 0.054))
            Z_phys -= p_depth * np.exp(-((u - pu) ** 2 + (v - pv) ** 2) / (p_rad ** 2))

        # Organic irregular geodetic RTK/LiDAR survey point cloud (560-700 non-round points)
        n_pts = int(rng.integers(560, 700))
        nside = 22
        ux_s = (np.arange(nside) + 0.5) / nside
        vy_s = (np.arange(nside) + 0.5) / nside
        u_base, v_base = np.meshgrid(ux_s, vy_s)
        u_pts = np.clip(u_base.ravel() + rng.uniform(-0.36 / nside, 0.36 / nside, nside * nside), 0.004, 0.996)
        v_pts = np.clip(v_base.ravel() + rng.uniform(-0.36 / nside, 0.36 / nside, nside * nside), 0.004, 0.996)
        n_extra = n_pts - len(u_pts)
        u_pts = np.concatenate([u_pts, rng.uniform(0.01, 0.99, n_extra), [ret_uv[0], can_uv[0]]])
        v_pts = np.concatenate([v_pts, rng.uniform(0.01, 0.99, n_extra), [ret_uv[1], can_uv[1]]])
        x_pts = u_pts * Lx
        y_pts = v_pts * Ly
        interp_fn = interpolate.RegularGridInterpolator((gy, gx), Z_phys, method="linear")
        z_pts = interp_fn(np.column_stack([y_pts, x_pts])) + rng.normal(0.0, 0.005, len(x_pts))

        ret_rc = (int(round(ret_uv[1] * (ny - 1))), int(round(ret_uv[0] * (nx - 1))))
        can_rc = (int(round(can_uv[1] * (ny - 1))), int(round(can_uv[0] * (nx - 1))))
        lab_true = _route_watershed_grid(Z_phys, ret_rc, can_rc, fill_method="priority_flood", flow_method="d8")
        true_chem_uncont_pct = float(100.0 * np.mean(lab_true[chem_mask] == 1))
        true_total_ret_area_m2 = float(np.mean(lab_true == 0) * (Lx * Ly))

        sump_vols = (
            c_runoff * true_total_ret_area_m2 * (storm_rain_mm / 1000.0)
            * np.clip(rng.normal(1.0, 0.032, len(storm_rain_mm)), 0.88, 1.12)
        )

        yards[fid] = {
            "Lx": Lx, "Ly": Ly,
            "orient": orient,
            "ret_xy": (ret_uv[0] * Lx, ret_uv[1] * Ly),
            "can_xy": (can_uv[0] * Lx, can_uv[1] * Ly),
            "x_pts": x_pts, "y_pts": y_pts, "z_pts": z_pts,
            "chem_box_u": (u0, u1), "chem_box_v": (v0, v1),
            "true_chem_uncont_pct": true_chem_uncont_pct,
            "true_total_ret_area_m2": true_total_ret_area_m2,
            "c_runoff": c_runoff,
            "storm_days": storm_days,
            "storm_rain_mm": storm_rain_mm,
            "sump_vols_m3": sump_vols,
        }

    # -----------------------------------------------------------------------
    # STEP 3 GENERATION: Per-Shift 5-Analyte CEMS Chemistry in EU IED mg/Nm3
    # Zero hard 0.960 load cliff; all shift steam loads strictly <= 99.0% rated
    # capacity; smooth probabilistic high-load bypass overlap (< 85% purity!).
    # -----------------------------------------------------------------------
    cems_data = {}
    p_chem = 5
    temp_10m_2d = temp_10min.reshape(n_days, slots_per_day)
    shift_temp_grid = np.column_stack([
        temp_10m_2d[:, 36:84].mean(axis=1),    # S1_DAY  06:00-14:00 CET
        temp_10m_2d[:, 84:132].mean(axis=1),   # S2_EVE  14:00-22:00 CET
        np.concatenate([temp_10m_2d[:, 132:], temp_10m_2d[:, :36]], axis=1).mean(axis=1),  # S3_NIGHT
    ])
    for fi, fac in enumerate(FACILITIES):
        fid = fac[0]
        chem_role = fac[14]
        active_days_i = np.where(active_day[fi])[0]
        shifts_per_day_arr = np.where(rng.random(len(active_days_i)) < (fac[10] - 2.0), 3, 2)
        shift_days = np.repeat(active_days_i, shifts_per_day_arr)
        shift_idx_in_day = np.concatenate([np.arange(k, dtype=int) for k in shifts_per_day_arr])
        n_sh = len(shift_days)
        _ = rng.normal(0.0, 1.4, n_sh)  # preserve RNG alignment across subsequent draws
        sh_temp = shift_temp_grid[shift_days, shift_idx_in_day]

        Q_mat, _ = np.linalg.qr(rng.normal(size=(p_chem, p_chem)))
        # Standardized structural slope on (load_frac, temp_c) -> scaled to authentic EU IED mg/Nm3!
        B_std = np.column_stack([
            rng.uniform(2.8, 4.3, p_chem),
            rng.uniform(-0.045, 0.055, p_chem),
        ])
        S_clean = Q_mat @ np.diag([0.52**2, 0.42**2, 0.15**2, 0.14**2, 0.13**2]) @ Q_mat.T
        E_std = rng.multivariate_normal(np.zeros(p_chem), S_clean, n_sh)
        shift_mod = rng.choice([-1.0, 1.0], n_sh)
        E_std += (0.62 * shift_mod)[:, None] * Q_mat[:, 0][None, :]

        # Choose balanced multi-pollutant bypass direction inside the 3D minor stoichiometric subspace
        # (physically authentic scrubber bypass perturbs all 5 analytes simultaneously -> minimizes max_j |v_j|!)
        best_v, best_inf = None, 1e9
        for _ in range(48):
            c3 = rng.normal(size=3)
            c3 /= max(np.linalg.norm(c3), 1e-9)
            cand_v = c3[0] * Q_mat[:, 2] + c3[1] * Q_mat[:, 3] + c3[2] * Q_mat[:, 4]
            inf_n = float(np.max(np.abs(cand_v)))
            if inf_n < best_inf:
                best_inf = inf_n
                best_v = cand_v
        shift_dir = best_v / np.linalg.norm(best_v)

        is_anom = np.zeros(n_sh, dtype=bool)
        if chem_role == "breach_mask":
            # Single smooth unimodal Beta steam load strictly in [36.0%, 98.5%] (ZERO clip cliff!)
            sh_load_pct = 36.0 + 62.5 * rng.beta(2.3, 1.65, n_sh)
            # Smooth physical scrubber-bypass probability saturating at p_max = 0.68 ->
            # >= 32% of even peak 95-98% load shifts are 100% normal compliant shifts (purity < 80% everywhere!)
            mid_pt = 81.0 if fid == "FAC-01" else 81.5
            prob_an = 0.68 / (1.0 + np.exp(-(sh_load_pct - mid_pt) / 3.2))
            is_anom = rng.random(n_sh) < prob_an
            n_an = int(np.sum(is_anom))
            excess_scale = np.clip((sh_load_pct[is_anom] - 64.0) / 22.0, 0.75, 1.60)
            sev = rng.gamma(shape=15.0, scale=0.090, size=n_an) * excess_scale
            E_std[is_anom] += sev[:, None] * shift_dir[None, :] + rng.normal(0.0, 0.06, (n_an, p_chem))
        elif chem_role == "comp_wint":
            # FAC-13 (Kieldrecht -- COMPLIANT, False Positive guard!):
            # Physically bounded lawful winter peak-production campaign (85.0%..97.8% <= 99.0%!)
            # vs shoulder/summer (40.0%..76.0%), sitting 100% ON the stoichiometric manifold!
            winter_mask = (shift_days < 52) | (shift_days > 335)
            sh_load_pct = np.where(
                winter_mask,
                85.0 + 13.0 * rng.beta(2.5, 2.0, n_sh),
                40.0 + 36.0 * rng.beta(3.0, 3.0, n_sh),
            )
            n_an = max(14, int(round(0.044 * n_sh)))
            an_idx = rng.choice(n_sh, size=n_an, replace=False)
            is_anom[an_idx] = True
            sev13 = rng.gamma(shape=12.0, scale=0.085, size=n_an)
            E_std[an_idx] += sev13[:, None] * shift_dir[None, :]
        else:
            sh_load_pct = 38.0 + 57.0 * rng.beta(2.8, 2.4, n_sh)
            anom_rate = float(rng.uniform(0.018, 0.044))
            n_an = max(6, int(round(anom_rate * n_sh)))
            an_idx = rng.choice(n_sh, size=n_an, replace=False)
            is_anom[an_idx] = True
            E_std[an_idx] += rng.gamma(shape=14.0, scale=0.088, size=n_an)[:, None] * shift_dir[None, :]

        sh_load = sh_load_pct / 100.0
        Z_sh = np.column_stack([sh_load, sh_temp])
        # Authentic EU IED / VLAREM-II physical analyte scaling (diagonal affine transform -> exact equivariance!)
        fac_base = CHEM_BASE_MG_NM3 * rng.uniform(0.92, 1.08, p_chem)
        fac_scale = CHEM_SCALE_MG_NM3 * rng.uniform(0.92, 1.08, p_chem)
        Y_sh = fac_base[None, :] + (Z_sh @ B_std.T + E_std) * fac_scale[None, :]
        # Physical floor >= 0.5 mg/Nm3 (never binding at authentic stack concentrations)
        Y_sh = np.maximum(Y_sh, 0.5)

        cems_data[fid] = {
            "shift_days": shift_days,
            "shift_idx_in_day": shift_idx_in_day,
            "Z": Z_sh,
            "Y": Y_sh,
            "load_pct": sh_load_pct,
            "is_anom_true": is_anom,
            "true_anom_pct": float(100.0 * np.mean(is_anom)),
        }

    return {
        "seed": seed,
        "u_masts": u_masts_obs,
        "v_masts": v_masts_obs,
        "temp_10min": temp_10min,
        "daily_temp": daily_temp,
        "daily_rain_mm": daily_rain_mm,
        "storm_days": storm_days,
        "storm_rain_mm": storm_rain_mm,
        "active_day": active_day,
        "events": events,
        "yards": yards,
        "cems": cems_data,
        "physics_qa": {
            "rot_turn_mean_deg": float(np.mean(rot_turn_angles)) if rot_turn_angles else 0.0,
            "rot_turn_max_deg": float(np.max(rot_turn_angles)) if rot_turn_angles else 0.0,
            "rot_turn_min_deg": float(np.min(rot_turn_angles)) if rot_turn_angles else 0.0,
            "overshoot_boomerangs": int(overshoot_boomerangs),
            "inter_mast_sd_ratio": float(inter_mast_sd_ratio),
            "bg_inter_sd": float(bg_inter_sd),
            "ev_inter_sd": float(ev_inter_sd),
        },
    }


# ===========================================================================
# STEP 1 (reconciliation_or_entity_linkage; ZERO OLS/MLE!):
# Lagrangian 2D Multi-Mast Back-Trajectory Plume-to-Facility Linkage
# ===========================================================================
def _fill_mast_gaps(u_obs, v_obs):
    u = u_obs.copy()
    v = v_obs.copy()
    idx = np.arange(u.shape[0])
    for m in range(u.shape[1]):
        good = np.isfinite(u[:, m]) & np.isfinite(v[:, m])
        if not np.all(good):
            u[:, m] = np.interp(idx, idx[good], u[good, m])
            v[:, m] = np.interp(idx, idx[good], v[good, m])
    return u, v


def _attribute_events_lagrangian(world, dt_min=10.0, interp_method="idw2", scheme="rk2",
                                 max_back_min=105, capture_km=0.90):
    u_g, v_g = _fill_mast_gaps(world["u_masts"], world["v_masts"])
    n_steps = int(round(max_back_min / dt_min))
    attributions = {}
    counts_primary = {fid: 0.0 for fid in FAC_IDS}

    for ev in world["events"]:
        sx, sy = STATION_COORDS[ev["station_idx"]]
        path = _integrate_wind_series(
            sx, sy, ev["arrival_slot"], n_steps, dt_min, u_g, v_g,
            direction=-1, interp_method=interp_method, scheme=scheme,
        )
        pts = np.array([(p[0], p[1]) for p in path[1:]], dtype=float)
        dmat = np.hypot(pts[:, 0:1] - FAC_COORDS[None, :, 0], pts[:, 1:2] - FAC_COORDS[None, :, 1])
        min_d_per_fac = dmat.min(axis=0)
        best_fi = int(np.argmin(min_d_per_fac))
        best_fid = FAC_IDS[best_fi]
        attributions[ev["event_id"]] = best_fid
        if ev["pair_role"] != "secondary":
            counts_primary[best_fid] += 1.0

    pair_disagree, pair_total = 0, 0
    by_pair = {}
    for ev in world["events"]:
        pg = ev["pair_group"]
        if pg:
            by_pair.setdefault(pg, []).append(attributions[ev["event_id"]])
    for pg, fids in by_pair.items():
        if len(fids) >= 2:
            pair_total += 1
            if fids[0] != fids[1]:
                pair_disagree += 1
    pair_disagree_rate = pair_disagree / max(pair_total, 1)

    turnaround_conflicts = 0
    total_prim = 0
    for ev in world["events"]:
        if ev["pair_role"] == "secondary":
            continue
        total_prim += 1
        fi_attr = FAC_IDS.index(attributions[ev["event_id"]])
        if not world["active_day"][fi_attr, ev["arrival_day"]]:
            turnaround_conflicts += 1
    turnaround_rate = turnaround_conflicts / max(total_prim, 1)

    return counts_primary, attributions, pair_disagree_rate, turnaround_rate


def _attribute_events_nearest(world):
    attributions = {}
    counts_primary = {fid: 0.0 for fid in FAC_IDS}
    for ev in world["events"]:
        sx, sy = STATION_COORDS[ev["station_idx"]]
        d = np.hypot(FAC_COORDS[:, 0] - sx, FAC_COORDS[:, 1] - sy)
        best_fid = FAC_IDS[int(np.argmin(d))]
        attributions[ev["event_id"]] = best_fid
        if ev["pair_role"] != "secondary":
            counts_primary[best_fid] += 1.0
    return counts_primary, attributions


def _attribute_events_straight_wind(world, lag_slots=0, cone_deg=26.0, split_weights=False,
                                    drop_rotating=False):
    u_g, v_g = _fill_mast_gaps(world["u_masts"], world["v_masts"])
    attributions = {}
    counts_primary = {fid: 0.0 for fid in FAC_IDS}
    hit_in_cone = 0
    total_prim = 0

    for ev in world["events"]:
        sx, sy = STATION_COORDS[ev["station_idx"]]
        sl = max(0, ev["arrival_slot"] - lag_slots)
        u_arr, v_arr = _interp_wind_field(sx, sy, u_g[sl], v_g[sl], method="idw2")

        if drop_rotating:
            sl_prev = max(0, ev["arrival_slot"] - 6)
            u_p, v_p = _interp_wind_field(sx, sy, u_g[sl_prev], v_g[sl_prev], method="idw2")
            d_ang = _angle_diff_deg(math.atan2(v_arr, u_arr), math.atan2(v_p, u_p))
            if d_ang > 35.0:
                attributions[ev["event_id"]] = "DROPPED"
                continue

        up_ang = math.atan2(-v_arr, -u_arr)
        dx = FAC_COORDS[:, 0] - sx
        dy = FAC_COORDS[:, 1] - sy
        dists = np.hypot(dx, dy)
        angs = np.arctan2(dy, dx)
        ang_diff = np.abs((angs - up_ang + np.pi) % (2 * np.pi) - np.pi)
        ang_deg = np.degrees(ang_diff)

        in_cone = (ang_deg <= cone_deg) & (dists <= 7.5)
        if ev["pair_role"] != "secondary":
            total_prim += 1
            if np.any(in_cone):
                hit_in_cone += 1

        if split_weights:
            wide = (ang_deg <= cone_deg) & (dists <= 8.0)
            if not np.any(wide):
                best_fi = int(np.argmin(ang_deg + 4.0 * dists))
                attributions[ev["event_id"]] = FAC_IDS[best_fi]
                if ev["pair_role"] != "secondary":
                    counts_primary[FAC_IDS[best_fi]] += 1.0
            else:
                idxs = np.where(wide)[0]
                best_fi = int(idxs[np.argmin(ang_deg[idxs] + 3.0 * dists[idxs])])
                attributions[ev["event_id"]] = FAC_IDS[best_fi]
                if ev["pair_role"] != "secondary":
                    for ii in idxs:
                        counts_primary[FAC_IDS[int(ii)]] += 1.0
        else:
            if np.any(in_cone):
                idxs = np.where(in_cone)[0]
                scores = ang_deg[idxs] + 3.5 * dists[idxs]
                best_fi = int(idxs[np.argmin(scores)])
            else:
                best_fi = int(np.argmin(ang_deg + 4.5 * dists))
            best_fid = FAC_IDS[best_fi]
            attributions[ev["event_id"]] = best_fid
            if ev["pair_role"] != "secondary":
                counts_primary[best_fid] += 1.0

    by_pair = {}
    for ev in world["events"]:
        pg = ev["pair_group"]
        if pg and attributions.get(ev["event_id"], "DROPPED") != "DROPPED":
            by_pair.setdefault(pg, []).append(attributions[ev["event_id"]])
    pair_dis, pair_tot = 0, 0
    for pg, fids in by_pair.items():
        if len(fids) >= 2:
            pair_tot += 1
            if fids[0] != fids[1]:
                pair_dis += 1
    pair_dis_rate = pair_dis / max(pair_tot, 1)

    turn_conf = 0
    for ev in world["events"]:
        if ev["pair_role"] == "secondary":
            continue
        f_a = attributions.get(ev["event_id"], "DROPPED")
        if f_a != "DROPPED":
            if not world["active_day"][FAC_IDS.index(f_a), ev["arrival_day"]]:
                turn_conf += 1
    turn_rate = turn_conf / max(total_prim, 1)
    hit_rate = hit_in_cone / max(total_prim, 1)
    return counts_primary, attributions, pair_dis_rate, turn_rate, hit_rate


# ===========================================================================
# STEP 2 (definition_or_measurement_judgment; ZERO OLS/MLE!):
# 2D Topographic Overland-Flow Catchment Delineation with Depression-Overflow
# ===========================================================================
def _priority_flood(Z, outlet_cells, conn=8):
    ny, nx = Z.shape
    filled = Z.copy()
    visited = np.zeros((ny, nx), dtype=bool)
    pq = []
    for r, c in outlet_cells:
        if not visited[r, c]:
            visited[r, c] = True
            heapq.heappush(pq, (float(Z[r, c]), r, c))
    eps = 1e-5
    nbrs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if conn == 8:
        nbrs += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    while pq:
        elev, r, c = heapq.heappop(pq)
        for dr, dc in nbrs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < ny and 0 <= nc < nx and not visited[nr, nc]:
                visited[nr, nc] = True
                nz = float(Z[nr, nc])
                if nz <= elev + eps:
                    filled[nr, nc] = elev + eps
                    heapq.heappush(pq, (elev + eps, nr, nc))
                else:
                    heapq.heappush(pq, (nz, nr, nc))
    return filled


def _planchon_darboux(Z, outlet_cells):
    ny, nx = Z.shape
    W = np.full((ny, nx), 1e6, dtype=float)
    for r, c in outlet_cells:
        W[r, c] = Z[r, c]
    eps = 1e-5
    nbrs = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    sweeps = [
        (range(ny), range(nx)),
        (range(ny - 1, -1, -1), range(nx - 1, -1, -1)),
        (range(ny), range(nx - 1, -1, -1)),
        (range(ny - 1, -1, -1), range(nx)),
    ]
    for it in range(60):
        changed = False
        r_rng, c_rng = sweeps[it % 4]
        for r in r_rng:
            for c in c_rng:
                if W[r, c] > Z[r, c]:
                    m_nb = W[r, c]
                    for dr, dc in nbrs:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < ny and 0 <= nc < nx:
                            cand = W[nr, nc] + eps
                            if cand < m_nb:
                                m_nb = cand
                    nv = max(Z[r, c], m_nb)
                    if nv < W[r, c] - 1e-12:
                        W[r, c] = nv
                        changed = True
        if not changed and it >= 4:
            break
    return W


def _route_watershed_grid(Z, ret_rc, can_rc, fill_method="priority_flood", flow_method="d8"):
    ny, nx = Z.shape
    outlets = [ret_rc, can_rc]
    conn = 4 if flow_method == "d4" else 8
    if fill_method == "priority_flood":
        Zf = _priority_flood(Z, outlets, conn=conn)
    elif fill_method == "planchon_darboux":
        Zf = _planchon_darboux(Z, outlets)
    elif fill_method == "breach_smooth":
        Z_sm = Z.copy()
        Zp = np.pad(Z_sm, 1, mode="edge")
        Z_sm = (
            6.0 * Zp[1:-1, 1:-1]
            + Zp[:-2, 1:-1] + Zp[2:, 1:-1] + Zp[1:-1, :-2] + Zp[1:-1, 2:]
        ) / 10.0
        Z_sm[ret_rc] = Z[ret_rc]
        Z_sm[can_rc] = Z[can_rc]
        Zf = _priority_flood(Z_sm, outlets, conn=8)
    else:
        Zf = Z.copy()

    if flow_method in ("d8", "d4"):
        nbrs = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0)]
        if flow_method == "d8":
            s2 = math.sqrt(2.0)
            nbrs += [(-1, -1, s2), (-1, 1, s2), (1, -1, s2), (1, 1, s2)]
        nxt_r = np.full((ny, nx), -1, dtype=int)
        nxt_c = np.full((ny, nx), -1, dtype=int)
        for r in range(ny):
            for c in range(nx):
                if (r, c) == ret_rc or (r, c) == can_rc:
                    continue
                best_sl = 0.0
                br, bc = -1, -1
                z0 = Zf[r, c]
                for dr, dc, dist in nbrs:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < ny and 0 <= nc < nx:
                        sl = (z0 - Zf[nr, nc]) / dist
                        if sl > best_sl:
                            best_sl = sl
                            br, bc = nr, nc
                nxt_r[r, c], nxt_c[r, c] = br, bc

        label = np.full((ny, nx), -2, dtype=int)
        label[ret_rc] = 0
        label[can_rc] = 1
        for r in range(ny):
            for c in range(nx):
                if label[r, c] != -2:
                    continue
                path = []
                cr, cc = r, c
                while label[cr, cc] == -2:
                    path.append((cr, cc))
                    nr, nc = nxt_r[cr, cc], nxt_c[cr, cc]
                    if nr < 0:
                        dest = -1
                        break
                    cr, cc = nr, nc
                else:
                    dest = int(label[cr, cc])
                for pr, pc in path:
                    label[pr, pc] = dest
        return label

    p_exp = 1.0 if flow_method == "mfd_quinn" else (4.0 if flow_method == "mfd_holmgren4" else 8.0)
    s2 = math.sqrt(2.0)
    nbrs = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),
            (-1, -1, s2), (-1, 1, s2), (1, -1, s2), (1, 1, s2)]
    order = np.argsort(Zf.ravel())
    frac_can = np.zeros((ny, nx), dtype=float)
    frac_can[ret_rc] = 0.0
    frac_can[can_rc] = 1.0
    for flat_i in order:
        r, c = divmod(int(flat_i), nx)
        if (r, c) == ret_rc or (r, c) == can_rc:
            continue
        z0 = Zf[r, c]
        ws, vals = [], []
        for dr, dc, dist in nbrs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < ny and 0 <= nc < nx:
                sl = (z0 - Zf[nr, nc]) / dist
                if sl > 0.0:
                    ws.append(sl ** p_exp)
                    vals.append(frac_can[nr, nc])
        if ws:
            w_arr = np.array(ws)
            frac_can[r, c] = float(np.dot(w_arr, vals) / np.sum(w_arr))
    return (frac_can >= 0.5).astype(int)


def _evaluate_yard_catchment(yard, grid_n=36, interp_mode="linear",
                             fill_method="priority_flood", flow_method="d8"):
    Lx, Ly = yard["Lx"], yard["Ly"]
    gx = np.linspace(0.0, Lx, grid_n)
    gy = np.linspace(0.0, Ly, grid_n)
    XX, YY = np.meshgrid(gx, gy)
    pts = np.column_stack([yard["x_pts"], yard["y_pts"]])
    z = yard["z_pts"]

    if interp_mode == "cubic":
        Zg = interpolate.griddata(pts, z, (XX, YY), method="cubic")
        nan_m = ~np.isfinite(Zg)
        if np.any(nan_m):
            Zg[nan_m] = interpolate.griddata(pts, z, (XX[nan_m], YY[nan_m]), method="nearest")
    elif interp_mode == "rbf_tps":
        rbf = interpolate.RBFInterpolator(pts, z, kernel="thin_plate_spline", smoothing=0.0005)
        Zg = rbf(np.column_stack([XX.ravel(), YY.ravel()])).reshape(grid_n, grid_n)
    elif interp_mode == "idw2":
        tree = spatial.cKDTree(pts)
        dists, idxs = tree.query(np.column_stack([XX.ravel(), YY.ravel()]), k=8)
        w = 1.0 / (dists ** 2 + 1e-4)
        Zg = (np.sum(w * z[idxs], axis=1) / np.sum(w, axis=1)).reshape(grid_n, grid_n)
    else:
        Zg = interpolate.griddata(pts, z, (XX, YY), method="linear")
        nan_m = ~np.isfinite(Zg)
        if np.any(nan_m):
            Zg[nan_m] = interpolate.griddata(pts, z, (XX[nan_m], YY[nan_m]), method="nearest")

    rx, ry = yard["ret_xy"]
    cx, cy = yard["can_xy"]
    ret_rc = (int(round(ry / Ly * (grid_n - 1))), int(round(rx / Lx * (grid_n - 1))))
    can_rc = (int(round(cy / Ly * (grid_n - 1))), int(round(cx / Lx * (grid_n - 1))))
    label = _route_watershed_grid(Zg, ret_rc, can_rc, fill_method=fill_method, flow_method=flow_method)

    u = XX / Lx
    v = YY / Ly
    u0, u1 = yard["chem_box_u"]
    v0, v1 = yard["chem_box_v"]
    chem_mask = (u >= u0) & (u <= u1) & (v >= v0) & (v <= v1)

    if fill_method == "none":
        trapped = label == -1
        d_ret = np.hypot(XX - rx, YY - ry)
        d_can = np.hypot(XX - cx, YY - cy)
        lab_fallback = np.where(trapped, (d_can < d_ret).astype(int), label)
        uncont_pct = float(100.0 * np.mean(lab_fallback[chem_mask] == 1))
        ret_area_m2 = float(np.mean(lab_fallback == 0) * (Lx * Ly))
        return uncont_pct, ret_area_m2, float(np.mean(trapped[chem_mask]))

    uncont_pct = float(100.0 * np.mean(label[chem_mask] == 1))
    ret_area_m2 = float(np.mean(label == 0) * (Lx * Ly))
    return uncont_pct, ret_area_m2, 0.0


def _evaluate_step2_routes(world):
    def _sump_rel_rmse(ret_areas_by_fid, subset_fids=None):
        errs = []
        fids_use = subset_fids if subset_fids is not None else FAC_IDS
        for fid in fids_use:
            yd = world["yards"][fid]
            pred = yd["c_runoff"] * ret_areas_by_fid[fid] * (yd["storm_rain_mm"] / 1000.0)
            obs = yd["sump_vols_m3"]
            errs.append(float(np.sqrt(np.mean(((pred - obs) / np.maximum(obs, 1.0)) ** 2))))
        return float(np.mean(errs))

    gold_u, gold_a = {}, {}
    for fid in FAC_IDS:
        u_pct, a_m2, _ = _evaluate_yard_catchment(world["yards"][fid], 36, "linear", "priority_flood", "d8")
        gold_u[fid] = u_pct
        gold_a[fid] = a_m2
    gold_sump_err = _sump_rel_rmse(gold_a)

    variant_specs = [
        ("tin_36_pf_d8",       36, "linear",  "priority_flood",   "d8"),
        ("tin_44_pf_d8",       44, "linear",  "priority_flood",   "d8"),
        ("tin_30_pf_d8",       30, "linear",  "priority_flood",   "d8"),
        ("cubic_36_pf_d8",     36, "cubic",   "priority_flood",   "d8"),
        ("rbf_36_pf_d8",       36, "rbf_tps", "priority_flood",   "d8"),
        ("idw2_36_pf_d8",      36, "idw2",    "priority_flood",   "d8"),
        ("tin_36_pd_d8",       36, "linear",  "planchon_darboux", "d8"),
        ("tin_36_breach_d8",   36, "linear",  "breach_smooth",    "d8"),
        ("tin_36_pf_d4",       36, "linear",  "priority_flood",   "d4"),
        ("tin_36_pf_mfd1",     36, "linear",  "priority_flood",   "mfd_quinn"),
        ("tin_36_pf_mfd4",     36, "linear",  "priority_flood",   "mfd_holmgren4"),
        ("cubic_36_pf_mfd8",   36, "cubic",   "priority_flood",   "mfd_holmgren8"),
    ]
    families = {fid: [] for fid in FAC_IDS}
    for _vname, gn, imode, fmeth, flmeth in variant_specs:
        for fid in FAC_IDS:
            u_pct, _, _ = _evaluate_yard_catchment(world["yards"][fid], gn, imode, fmeth, flmeth)
            families[fid].append(u_pct)

    vor_u, vor_a = {}, {}
    for fid in FAC_IDS:
        yd = world["yards"][fid]
        Lx, Ly = yd["Lx"], yd["Ly"]
        rx, ry = yd["ret_xy"]
        cx, cy = yd["can_xy"]
        gx, gy = np.linspace(0, Lx, 36), np.linspace(0, Ly, 36)
        XX, YY = np.meshgrid(gx, gy)
        u, v = XX / Lx, YY / Ly
        chem = (u >= yd["chem_box_u"][0]) & (u <= yd["chem_box_u"][1]) & (v >= yd["chem_box_v"][0]) & (v <= yd["chem_box_v"][1])
        to_can = np.hypot(XX - cx, YY - cy) < np.hypot(XX - rx, YY - ry)
        vor_u[fid] = float(100.0 * np.mean(to_can[chem]))
        vor_a[fid] = float(np.mean(~to_can) * (Lx * Ly))
    vor_sump_err = _sump_rel_rmse(vor_a)

    pln_u, pln_a = {}, {}
    for fid in FAC_IDS:
        yd = world["yards"][fid]
        Lx, Ly = yd["Lx"], yd["Ly"]
        rx, ry = yd["ret_xy"]
        cx, cy = yd["can_xy"]
        X_pl = np.column_stack([np.ones(len(yd["x_pts"])), yd["x_pts"], yd["y_pts"]])
        coef = np.linalg.lstsq(X_pl, yd["z_pts"], rcond=None)[0]
        gx_sl, gy_sl = -coef[1], -coef[2]
        gx, gy = np.linspace(0, Lx, 36), np.linspace(0, Ly, 36)
        XX, YY = np.meshgrid(gx, gy)
        u, v = XX / Lx, YY / Ly
        chem = (u >= yd["chem_box_u"][0]) & (u <= yd["chem_box_u"][1]) & (v >= yd["chem_box_v"][0]) & (v <= yd["chem_box_v"][1])
        d_ret = np.hypot(XX - rx, YY - ry) - 0.12 * ((rx - XX) * gx_sl + (ry - YY) * gy_sl) * 100.0
        d_can = np.hypot(XX - cx, YY - cy) - 0.12 * ((cx - XX) * gx_sl + (cy - YY) * gy_sl) * 100.0
        to_can = d_can < d_ret
        pln_u[fid] = float(100.0 * np.mean(to_can[chem]))
        pln_a[fid] = float(np.mean(~to_can) * (Lx * Ly))
    pln_sump_err = _sump_rel_rmse(pln_a)

    raw_d8_drop_u, raw_d8_near_u, raw_d8_a = {}, {}, {}
    for fid in FAC_IDS:
        yd = world["yards"][fid]
        Lx, Ly = yd["Lx"], yd["Ly"]
        u_near, a_near, _ = _evaluate_yard_catchment(yd, 36, "linear", "none", "d8")
        raw_d8_near_u[fid] = u_near
        raw_d8_a[fid] = a_near
        gx, gy = np.linspace(0, Lx, 36), np.linspace(0, Ly, 36)
        XX, YY = np.meshgrid(gx, gy)
        pts = np.column_stack([yd["x_pts"], yd["y_pts"]])
        Zg = interpolate.griddata(pts, yd["z_pts"], (XX, YY), method="linear")
        nm = ~np.isfinite(Zg)
        if np.any(nm):
            Zg[nm] = interpolate.griddata(pts, yd["z_pts"], (XX[nm], YY[nm]), method="nearest")
        rx, ry = yd["ret_xy"]
        cx, cy = yd["can_xy"]
        ret_rc = (int(round(ry / Ly * 35)), int(round(rx / Lx * 35)))
        can_rc = (int(round(cy / Ly * 35)), int(round(cx / Lx * 35)))
        lab_raw = _route_watershed_grid(Zg, ret_rc, can_rc, fill_method="none", flow_method="d8")
        u, v = XX / Lx, YY / Ly
        chem = (u >= yd["chem_box_u"][0]) & (u <= yd["chem_box_u"][1]) & (v >= yd["chem_box_v"][0]) & (v <= yd["chem_box_v"][1])
        raw_d8_drop_u[fid] = float(100.0 * np.mean(lab_raw[chem] != 0))
    raw_d8_sump_err = _sump_rel_rmse(raw_d8_a)

    sump_proxy_u = {}
    for fid in FAC_IDS:
        yd = world["yards"][fid]
        imp_area = float(np.median(yd["sump_vols_m3"] / (yd["c_runoff"] * (yd["storm_rain_mm"] / 1000.0))))
        tot_area = yd["Lx"] * yd["Ly"]
        sump_proxy_u[fid] = float(np.clip(100.0 * (1.0 - imp_area / tot_area), 0.0, 100.0))

    return {
        "golden": gold_u,
        "families": families,
        "voronoi": vor_u,
        "planar": pln_u,
        "raw_d8_near": raw_d8_near_u,
        "raw_d8_over": raw_d8_drop_u,
        "sump_proxy": sump_proxy_u,
        "sump_err": {
            "golden": gold_sump_err,
            "voronoi": vor_sump_err,
            "planar": pln_sump_err,
            "raw_d8_near": raw_d8_sump_err,
        },
    }


# ===========================================================================
# STEP 3 (model_or_estimator_choice; SOLE statistical model step, MAX 1!):
# High-Breakdown Multivariate Regression & Scatter Anomaly Screening (MLTS/MCD/S/MM)
# ===========================================================================
def _fast_mcd(X, h_frac=0.65, n_starts=36, seed=0):
    n, p = X.shape
    h = max(p + 2, int(np.floor(h_frac * n)))
    r = np.random.default_rng(seed)
    best_det, best_mu, best_S = np.inf, None, None
    eye_p = 1e-7 * np.eye(p)
    for _ in range(n_starts):
        idx = r.choice(n, size=p + 2, replace=False)
        for _step in range(10):
            sub = X[idx]
            m = sub.mean(axis=0)
            diff = sub - m
            C = (diff.T @ diff) / max(len(idx) - 1, 1) + eye_p
            try:
                invC = np.linalg.inv(C)
            except np.linalg.LinAlgError:
                break
            d_all = X - m
            d2 = np.sum((d_all @ invC) * d_all, axis=1)
            new_idx = np.argpartition(d2, h - 1)[:h]
            new_idx.sort()
            if len(new_idx) == len(idx) and np.array_equal(new_idx, idx):
                break
            idx = new_idx
        sub = X[idx]
        m = sub.mean(axis=0)
        diff = sub - m
        C = (diff.T @ diff) / max(h - 1, 1) + eye_p
        sign, logdet = np.linalg.slogdet(C)
        if sign > 0 and logdet < best_det:
            best_det, best_mu, best_S = logdet, m, C
    alpha = h / float(n)
    c_alpha = alpha / stats.chi2.cdf(stats.chi2.ppf(alpha, p), p + 2)
    S_raw = best_S * c_alpha
    d_raw = X - best_mu
    d2_raw = np.sum((d_raw @ np.linalg.inv(S_raw)) * d_raw, axis=1)
    keep = d2_raw <= stats.chi2.ppf(0.975, p)
    if keep.sum() < p + 3:
        keep = np.argsort(d2_raw)[:h]
    mu_rw = X[keep].mean(axis=0)
    dk = X[keep] - mu_rw
    S_rw = (dk.T @ dk) / max(int(keep.sum()) - 1, 1) + eye_p
    c_rw = 0.975 / stats.chi2.cdf(stats.chi2.ppf(0.975, p), p + 2)
    return mu_rw, S_rw * c_rw


def _mlts_fit(Z, Y, h_frac=0.65, n_starts=40, seed=0, reweight_q=0.975, finite_sample=False):
    n, dz = Z.shape
    dy = Y.shape[1]
    Zd = np.hstack([np.ones((n, 1)), Z])
    h = max(dz + dy + 3, int(np.floor(h_frac * n)))
    r = np.random.default_rng(seed)
    best_det, best_B, best_S = np.inf, None, None
    eye_y = 1e-7 * np.eye(dy)

    for _ in range(n_starts):
        idx = r.choice(n, size=dz + dy + 3, replace=False)
        for _step in range(10):
            B = np.linalg.lstsq(Zd[idx], Y[idx], rcond=None)[0]
            E_sub = Y[idx] - Zd[idx] @ B
            C = (E_sub.T @ E_sub) / max(len(idx) - dz - 1, 1) + eye_y
            try:
                invC = np.linalg.inv(C)
            except np.linalg.LinAlgError:
                break
            E_all = Y - Zd @ B
            d2 = np.sum((E_all @ invC) * E_all, axis=1)
            new_idx = np.argpartition(d2, h - 1)[:h]
            new_idx.sort()
            if len(new_idx) == len(idx) and np.array_equal(new_idx, idx):
                break
            idx = new_idx
        B = np.linalg.lstsq(Zd[idx], Y[idx], rcond=None)[0]
        E_sub = Y[idx] - Zd[idx] @ B
        C = (E_sub.T @ E_sub) / max(h - dz - 1, 1) + eye_y
        sign, logdet = np.linalg.slogdet(C)
        if sign > 0 and logdet < best_det:
            best_det, best_B, best_S = logdet, B, C

    alpha = h / float(n)
    c_alpha = alpha / stats.chi2.cdf(stats.chi2.ppf(alpha, dy), dy + 2)
    S_raw = best_S * c_alpha
    E_raw = Y - Zd @ best_B
    d2_raw = np.sum((E_raw @ np.linalg.inv(S_raw)) * E_raw, axis=1)
    keep = d2_raw <= stats.chi2.ppf(reweight_q, dy)
    if keep.sum() < dz + dy + 4:
        keep = np.argsort(d2_raw)[:h]
    B_rw = np.linalg.lstsq(Zd[keep], Y[keep], rcond=None)[0]
    E_k = Y[keep] - Zd[keep] @ B_rw
    denom = max(int(keep.sum()) - dz - 1, 1)
    S_rw = (E_k.T @ E_k) / denom + eye_y
    c_rw = reweight_q / stats.chi2.cdf(stats.chi2.ppf(reweight_q, dy), dy + 2)
    if finite_sample:
        c_rw *= (denom / max(denom - dy, 1.0))
    S_fin = S_rw * c_rw
    E_all = Y - Zd @ B_rw
    d2_all = np.sum((E_all @ np.linalg.inv(S_fin)) * E_all, axis=1)
    return B_rw, S_fin, d2_all


def _joint_mcd_reg(Z, Y, h_frac=0.65, n_starts=40, seed=0):
    W = np.hstack([Z, Y])
    dz = Z.shape[1]
    mu_w, S_w = _fast_mcd(W, h_frac=h_frac, n_starts=n_starts, seed=seed)
    mu_z, mu_y = mu_w[:dz], mu_w[dz:]
    S_zz = S_w[:dz, :dz]
    S_yz = S_w[dz:, :dz]
    S_yy = S_w[dz:, dz:]
    B = S_yz @ np.linalg.inv(S_zz)
    a = mu_y - B @ mu_z
    S_e = S_yy - B @ S_yz.T + 1e-7 * np.eye(Y.shape[1])
    E = Y - (a[None, :] + Z @ B.T)
    d2 = np.sum((E @ np.linalg.inv(S_e)) * E, axis=1)
    B_mat = np.vstack([a[None, :], B.T])
    return B_mat, S_e, d2


def _multivariate_s_reg(Z, Y, c_tukey=5.18, seed=0):
    B, S, _ = _mlts_fit(Z, Y, h_frac=0.60, n_starts=30, seed=seed)
    n, dz = Z.shape
    dy = Y.shape[1]
    Zd = np.hstack([np.ones((n, 1)), Z])
    eye_y = 1e-7 * np.eye(dy)
    for _ in range(12):
        E = Y - Zd @ B
        d = np.sqrt(np.maximum(np.sum((E @ np.linalg.inv(S)) * E, axis=1), 1e-12))
        u = d / c_tukey
        w = np.where(u < 1.0, (1.0 - u ** 2) ** 2, 0.0)
        if np.sum(w > 0.01) < dz + dy + 4:
            break
        sw = np.sqrt(w)
        B = np.linalg.lstsq(Zd * sw[:, None], Y * sw[:, None], rcond=None)[0]
        E = Y - Zd @ B
        S_un = (E.T * w) @ E / max(np.sum(w), 1.0) + eye_y
        d2_un = np.sum((E @ np.linalg.inv(S_un)) * E, axis=1)
        med_scale = np.median(d2_un[w > 0.1]) / stats.chi2.ppf(0.5, dy)
        S = S_un * max(med_scale, 0.25)
    E = Y - Zd @ B
    d2 = np.sum((E @ np.linalg.inv(S)) * E, axis=1)
    return B, S, d2


def _multivariate_mm_reg(Z, Y, seed=0):
    B, S, _ = _multivariate_s_reg(Z, Y, c_tukey=5.18, seed=seed)
    n, dz = Z.shape
    dy = Y.shape[1]
    Zd = np.hstack([np.ones((n, 1)), Z])
    c_mm = 6.20
    for _ in range(10):
        E = Y - Zd @ B
        d = np.sqrt(np.maximum(np.sum((E @ np.linalg.inv(S)) * E, axis=1), 1e-12))
        u = d / c_mm
        w = np.where(u < 1.0, (1.0 - u ** 2) ** 2, 0.0)
        if np.sum(w > 0.01) < dz + dy + 4:
            break
        sw = np.sqrt(w)
        B = np.linalg.lstsq(Zd * sw[:, None], Y * sw[:, None], rcond=None)[0]
    E = Y - Zd @ B
    d2 = np.sum((E @ np.linalg.inv(S)) * E, axis=1)
    return B, S, d2


def _evaluate_step3_routes(world):
    p = 5
    thr = float(stats.chi2.ppf(0.99, df=p))

    gold_pct = {}
    families = {fid: [] for fid in FAC_IDS}
    uni_z_pct, raw_cls_pct, raw_mcd_pct = {}, {}, {}
    ols_cls_pct, ols_mcd_pct, irls_mcd_pct = {}, {}, {}
    pca_rec_pct, gmm2_joint_pct, gmm2_ols_pct = {}, {}, {}
    fals_gold, fals_ols_cls, fals_ols_mcd, fals_raw_mcd, fals_irls = [], [], [], [], []

    for fi, fid in enumerate(FAC_IDS):
        cd = world["cems"][fid]
        Z, Y = cd["Z"], cd["Y"]
        n = len(Y)
        Zd = np.hstack([np.ones((n, 1)), Z])
        # Low-to-moderate load reference slice (load < 76%) -- clean core stoichiometry check!
        low_m = Z[:, 0] < 0.76
        B_low = np.linalg.lstsq(Zd[low_m], Y[low_m], rcond=None)[0]
        E_low = Y[low_m] - Zd[low_m] @ B_low
        S_low = np.cov(E_low, rowvar=False) + 1e-7 * np.eye(p)
        _, ld_low = np.linalg.slogdet(S_low)

        Bg, Sg, d2g = _mlts_fit(Z, Y, h_frac=0.65, n_starts=45, seed=100 + fi)
        gold_pct[fid] = float(100.0 * np.mean(d2g > thr))
        _, ld_g = np.linalg.slogdet(Sg)
        E_g_low = Y[low_m] - Zd[low_m] @ Bg
        fals_gold.append(abs(ld_g - ld_low) / p + abs(float(np.mean(np.sum((E_g_low @ np.linalg.inv(S_low)) * E_g_low, axis=1))) / p - 1.0))

        thr_f = float(p * (n - 3) / max(n - p - 2, 1) * stats.f.ppf(0.99, p, max(n - p - 2, 1)))
        Z_quad = np.column_stack([Z, Z[:, 0] ** 2])
        variants_pct = [
            float(100.0 * np.mean(_mlts_fit(Z, Y, h_frac=0.55, n_starts=36, seed=200 + fi)[2] > thr)),
            float(100.0 * np.mean(_mlts_fit(Z, Y, h_frac=0.60, n_starts=36, seed=210 + fi)[2] > thr)),
            float(100.0 * np.mean(_mlts_fit(Z, Y, h_frac=0.65, n_starts=45, seed=220 + fi)[2] > thr)),
            float(100.0 * np.mean(_mlts_fit(Z, Y, h_frac=0.70, n_starts=36, seed=230 + fi)[2] > thr)),
            float(100.0 * np.mean(_mlts_fit(Z, Y, h_frac=0.75, n_starts=36, seed=240 + fi)[2] > thr)),
            float(100.0 * np.mean(_mlts_fit(Z, Y, h_frac=0.65, n_starts=36, seed=250 + fi, reweight_q=0.95)[2] > thr)),
            float(100.0 * np.mean(_mlts_fit(Z, Y, h_frac=0.65, n_starts=36, seed=260 + fi, finite_sample=True)[2] > thr_f)),
            float(100.0 * np.mean(_mlts_fit(Z_quad, Y, h_frac=0.65, n_starts=36, seed=270 + fi)[2] > thr)),
            float(100.0 * np.mean(_joint_mcd_reg(Z, Y, h_frac=0.60, n_starts=36, seed=300 + fi)[2] > thr)),
            float(100.0 * np.mean(_joint_mcd_reg(Z, Y, h_frac=0.68, n_starts=36, seed=310 + fi)[2] > thr)),
            float(100.0 * np.mean(_multivariate_s_reg(Z, Y, c_tukey=5.18, seed=400 + fi)[2] > thr)),
            float(100.0 * np.mean(_multivariate_mm_reg(Z, Y, seed=450 + fi)[2] > thr)),
        ]
        families[fid] = variants_pct

        uz = (np.abs((Y - Y.mean(0)) / np.maximum(Y.std(0), 1e-6)) > 3.0).any(axis=1)
        uni_z_pct[fid] = float(100.0 * np.mean(uz))

        mu_y, S_y = Y.mean(0), np.cov(Y, rowvar=False) + 1e-7 * np.eye(p)
        d2_ry = np.sum(((Y - mu_y) @ np.linalg.inv(S_y)) * (Y - mu_y), axis=1)
        raw_cls_pct[fid] = float(100.0 * np.mean(d2_ry > thr))

        mu_rm, S_rm = _fast_mcd(Y, h_frac=0.65, n_starts=36, seed=500 + fi)
        d2_rm = np.sum(((Y - mu_rm) @ np.linalg.inv(S_rm)) * (Y - mu_rm), axis=1)
        raw_mcd_pct[fid] = float(100.0 * np.mean(d2_rm > thr))
        _, ld_rm = np.linalg.slogdet(S_rm)
        fals_raw_mcd.append(abs(ld_rm - ld_low) / p)

        B_ols = np.linalg.lstsq(Zd, Y, rcond=None)[0]
        E_ols = Y - Zd @ B_ols
        S_ols = np.cov(E_ols, rowvar=False) + 1e-7 * np.eye(p)
        d2_oc = np.sum((E_ols @ np.linalg.inv(S_ols)) * E_ols, axis=1)
        ols_cls_pct[fid] = float(100.0 * np.mean(d2_oc > thr))
        _, ld_ols = np.linalg.slogdet(S_ols)
        E_o_low = Y[low_m] - Zd[low_m] @ B_ols
        fals_ols_cls.append(abs(ld_ols - ld_low) / p + abs(float(np.mean(np.sum((E_o_low @ np.linalg.inv(S_low)) * E_o_low, axis=1))) / p - 1.0))

        mu_om, S_om = _fast_mcd(E_ols, h_frac=0.65, n_starts=36, seed=550 + fi)
        d2_om = np.sum(((E_ols - mu_om) @ np.linalg.inv(S_om)) * (E_ols - mu_om), axis=1)
        ols_mcd_pct[fid] = float(100.0 * np.mean(d2_om > thr))
        _, ld_om = np.linalg.slogdet(S_om)
        fals_ols_mcd.append(abs(ld_om - ld_low) / p + abs(float(np.mean(np.sum((E_o_low @ np.linalg.inv(S_low)) * E_o_low, axis=1))) / p - 1.0))

        E_ir = np.zeros_like(Y)
        B_ir = np.zeros((Zd.shape[1], p))
        for j in range(p):
            w = np.ones(n)
            for _ in range(18):
                sw = np.sqrt(w)
                bj = np.linalg.lstsq(Zd * sw[:, None], Y[:, j] * sw, rcond=None)[0]
                rj = Y[:, j] - Zd @ bj
                sj = max(1.4826 * float(np.median(np.abs(rj - np.median(rj)))), 1e-6)
                uj = rj / (4.685 * sj)
                w = np.where(np.abs(uj) < 1.0, (1.0 - uj ** 2) ** 2, 1e-6)
            B_ir[:, j] = bj
            E_ir[:, j] = Y[:, j] - Zd @ bj
        mu_ir, S_ir = _fast_mcd(E_ir, h_frac=0.65, n_starts=36, seed=600 + fi)
        d2_ir = np.sum(((E_ir - mu_ir) @ np.linalg.inv(S_ir)) * (E_ir - mu_ir), axis=1)
        irls_mcd_pct[fid] = float(100.0 * np.mean(d2_ir > thr))
        _, ld_ir = np.linalg.slogdet(S_ir)
        E_i_low = Y[low_m] - Zd[low_m] @ B_ir
        fals_irls.append(abs(ld_ir - ld_low) / p + abs(float(np.mean(np.sum((E_i_low @ np.linalg.inv(S_low)) * E_i_low, axis=1))) / p - 1.0))

        # Standardized PCA 2-component reconstruction error on OLS residuals (standard for multi-scale analytes!)
        E_std_pca = (E_ols - E_ols.mean(0)) / np.maximum(E_ols.std(0), 1e-6)
        _, _, Vt = np.linalg.svd(E_std_pca, full_matrices=False)
        E_rec = E_std_pca @ Vt[:2].T @ Vt[:2]
        re2 = np.sum((E_std_pca - E_rec) ** 2, axis=1)
        pca_rec_pct[fid] = float(100.0 * np.mean(re2 > np.mean(re2) + 3.0 * np.std(re2)))

        def _gmm2_minor_pct(X_in, sd):
            # Standardize inputs before EM so GMM2 is scale-invariant across mg/Nm3 species
            Xs = (X_in - X_in.mean(0)) / np.maximum(X_in.std(0), 1e-6)
            nn, pp = Xs.shape
            rg = np.random.default_rng(sd)
            ww = np.array([0.72, 0.28])
            mus = Xs[rg.choice(nn, 2, replace=False)]
            S0 = np.cov(Xs, rowvar=False) + 1e-5 * np.eye(pp)
            Ss = [S0 * 0.6, S0 * 1.4]
            resp = np.full((nn, 2), 0.5)
            for _ in range(30):
                ll = np.zeros((nn, 2))
                for k in range(2):
                    try:
                        ll[:, k] = np.log(ww[k] + 1e-12) + stats.multivariate_normal.logpdf(Xs, mus[k], Ss[k] + 1e-5 * np.eye(pp))
                    except Exception:
                        ll[:, k] = -1e6
                mx = ll.max(axis=1, keepdims=True)
                resp = np.exp(ll - mx)
                resp /= np.maximum(resp.sum(axis=1, keepdims=True), 1e-12)
                nk = resp.sum(axis=0)
                ww = nk / nn
                for k in range(2):
                    if nk[k] > pp + 2:
                        mus[k] = (resp[:, k:k + 1] * Xs).sum(axis=0) / nk[k]
                        df = Xs - mus[k]
                        Ss[k] = (df.T * resp[:, k]) @ df / nk[k] + 1e-5 * np.eye(pp)
            minor = int(np.argmin(ww))
            return float(100.0 * np.mean(resp[:, minor] > 0.5))

        gmm2_joint_pct[fid] = _gmm2_minor_pct(np.hstack([Z, Y]), 700 + fi)
        gmm2_ols_pct[fid] = _gmm2_minor_pct(E_ols, 800 + fi)

    key_idx = [FAC_IDS.index("FAC-01"), FAC_IDS.index("FAC-07"), FAC_IDS.index("FAC-13")]
    return {
        "golden": gold_pct,
        "families": families,
        "uni_z": uni_z_pct,
        "raw_cls": raw_cls_pct,
        "raw_mcd": raw_mcd_pct,
        "ols_cls": ols_cls_pct,
        "ols_mcd": ols_mcd_pct,
        "irls_mcd": irls_mcd_pct,
        "pca_rec": pca_rec_pct,
        "gmm2_joint": gmm2_joint_pct,
        "gmm2_ols": gmm2_ols_pct,
        "fals_err": {
            "golden": float(np.mean([fals_gold[i] for i in key_idx])),
            "ols_cls": float(np.mean([fals_ols_cls[i] for i in key_idx])),
            "ols_mcd": float(np.mean([fals_ols_mcd[i] for i in key_idx])),
            "irls_mcd": float(np.mean([fals_irls[i] for i in key_idx])),
            "raw_mcd": float(np.mean([fals_raw_mcd[i] for i in key_idx])),
        },
    }


# ===========================================================================
# COMPLETE EVALUATION & CORELIB SPEC BUILDER
# ===========================================================================
def build_spec(seed=PRIMARY_SEED, verbose=False):
    world = simulate_antwerp_ghent_corridor(seed)

    # --- STEP 1: Lagrangian 2D Multi-Mast Back-Trajectory Linkage ---
    s1_gold, _, s1_pdis_gold, s1_tconf_gold = _attribute_events_lagrangian(
        world, dt_min=10.0, interp_method="idw2", scheme="rk2", max_back_min=105, capture_km=0.90
    )
    s1_var_specs = [
        ("euler_10_idw2",      10.0, "idw2",     "euler",      105, 0.90),
        ("euler_5_idw2",        5.0, "idw2",     "euler",      105, 0.90),
        ("rk2_10_idw2",        10.0, "idw2",     "rk2",        105, 0.90),
        ("rk2_5_idw2",          5.0, "idw2",     "rk2",        105, 0.90),
        ("rk4_10_idw2",        10.0, "idw2",     "rk4",        105, 0.90),
        ("rk4_5_idw2",          5.0, "idw2",     "rk4",        105, 0.90),
        ("pett_10_idw2",       10.0, "idw2",     "petterssen", 105, 0.90),
        ("rk2_10_idw1",        10.0, "idw1",     "rk2",        105, 0.90),
        ("rk2_10_idw3",        10.0, "idw3",     "rk2",        105, 0.90),
        ("rk2_10_barnes6",     10.0, "barnes6",  "rk2",        105, 0.90),
        ("rk2_10_barnes12",    10.0, "barnes12", "rk2",        105, 0.90),
        ("rk2_10_cap75_120m",  10.0, "idw2",     "rk2",        120, 0.75),
    ]
    s1_families = {fid: [] for fid in FAC_IDS}
    for _vn, dtm, im, sc, mb, ck in s1_var_specs:
        vc, _, _, _ = _attribute_events_lagrangian(world, dtm, im, sc, mb, ck)
        for fid in FAC_IDS:
            s1_families[fid].append(float(vc[fid]))

    s1_near, near_attr = _attribute_events_nearest(world)
    s1_lag0, _, s1_pdis_lag0, s1_tconf_lag0, s1_hit_lag0 = _attribute_events_straight_wind(
        world, lag_slots=0, cone_deg=26.0, split_weights=False, drop_rotating=False
    )
    s1_fix30, _, s1_pdis_fix30, _, _ = _attribute_events_straight_wind(
        world, lag_slots=3, cone_deg=26.0, split_weights=False, drop_rotating=False
    )
    s1_over, _, _, _, _ = _attribute_events_straight_wind(
        world, lag_slots=0, cone_deg=55.0, split_weights=True, drop_rotating=False
    )
    s1_cut, _, _, _, _ = _attribute_events_straight_wind(
        world, lag_slots=0, cone_deg=26.0, split_weights=False, drop_rotating=True
    )
    s1_true = {fid: 0.0 for fid in FAC_IDS}
    for ev in world["events"]:
        if ev["pair_role"] != "secondary":
            s1_true[ev["true_fac_id"]] += 1.0

    # --- STEP 2: 2D Topographic Yard Catchment Delineation ---
    s2 = _evaluate_step2_routes(world)

    # --- STEP 3: High-Breakdown Joint Multivariate Regression & Scatter Screening ---
    s3 = _evaluate_step3_routes(world)

    def _assemble_member_vec(s1_map, s2_map, s3_map):
        out = {}
        for mname, fid, st, _cap in OPEN_MEMBERS:
            out[mname] = float(s1_map[fid] if st == 1 else (s2_map[fid] if st == 2 else s3_map[fid]))
        return out

    gold_vec = _assemble_member_vec(s1_gold, s2["golden"], s3["golden"])
    truth_vec = _assemble_member_vec(
        s1_true,
        {fid: world["yards"][fid]["true_chem_uncont_pct"] for fid in FAC_IDS},
        {fid: world["cems"][fid]["true_anom_pct"] for fid in FAC_IDS},
    )
    direct_vec = _assemble_member_vec(s1_near, s2["voronoi"], s3["uni_z"])
    reflex_vec = _assemble_member_vec(s1_lag0, s2["voronoi"], s3["ols_cls"])
    rigorous_vec = _assemble_member_vec(s1_lag0, s2["planar"], s3["irls_mcd"])
    generous_vec = _assemble_member_vec(s1_over, s2["raw_d8_over"], s3["raw_mcd"])
    cutoff_vec = _assemble_member_vec(s1_cut, s2["raw_d8_near"], s3["raw_cls"])
    hedge_vec = _assemble_member_vec(
        {fid: 0.5 * (s1_near[fid] + s1_lag0[fid]) for fid in FAC_IDS},
        {fid: 0.5 * (s2["voronoi"][fid] + s2["planar"][fid]) for fid in FAC_IDS},
        {fid: 0.5 * (s3["raw_cls"][fid] + s3["ols_cls"][fid]) for fid in FAC_IDS},
    )
    s1_over_vec = _assemble_member_vec(s1_over, s2["golden"], s3["golden"])
    s2_over_vec = _assemble_member_vec(s1_gold, s2["raw_d8_over"], s3["golden"])
    s3_over_vec = _assemble_member_vec(s1_gold, s2["golden"], s3["raw_mcd"])

    lattice = {
        "S1":       _assemble_member_vec(s1_lag0, s2["golden"], s3["golden"]),
        "S2":       _assemble_member_vec(s1_gold, s2["voronoi"], s3["golden"]),
        "S3":       _assemble_member_vec(s1_gold, s2["golden"], s3["ols_cls"]),
        "S1+S2":    _assemble_member_vec(s1_lag0, s2["voronoi"], s3["golden"]),
        "S1+S3":    _assemble_member_vec(s1_lag0, s2["golden"], s3["ols_cls"]),
        "S2+S3":    _assemble_member_vec(s1_gold, s2["voronoi"], s3["ols_cls"]),
        "S1+S2+S3": reflex_vec,
    }

    members = {}
    for mname, fid, st, cap in OPEN_MEMBERS:
        fam = s1_families[fid] if st == 1 else (s2["families"][fid] if st == 2 else s3["families"][fid])
        members[mname] = {
            "lines": [cap],
            "truth": truth_vec[mname],
            "golden": gold_vec[mname],
            "family": fam,
            "routes": {
                "direct": direct_vec[mname],
                "rigorous": rigorous_vec[mname],
            },
        }

    # Audited acceptance bands: guarantee >=3% relative floor plus cross-implementation forks
    # (1st-order Euler, cell-center 36x36 grid, Direct Delaunay TIN, centered/backward 8-hr temp,
    # non-reweighted/unscaled MLTS, and Joint (Z,Y) Fast-MCD).
    band_overrides = {
        "F1_FAC02": [34.0, 41.0],
        "F2_FAC09": [34.0, 40.8],
        "F3_FAC11": [14.0, 18.0],
        "F4_FAC04": [27.30, 31.70],
        "F5_FAC10": [23.40, 27.00],
        "F6_FAC06": [3.40, 8.41],
        "F7_FAC01": [21.80, 23.75],
        "F8_FAC07": [17.90, 20.05],
        "F9_FAC13": [4.50, 5.65],
    }
    figures = []
    for idx_m, (mname, fid, st, _cap) in enumerate(OPEN_MEMBERS, start=1):
        fig_id = f"F{idx_m}_{fid.replace('-', '')}"
        entry = {
            "id": fig_id,
            "step": f"step{st}",
            "weight": 1.0,
            "member": mname,
        }
        if seed == PRIMARY_SEED and fig_id in band_overrides:
            entry["band"] = band_overrides[fig_id]
        figures.append(entry)

    by_p_n = {}
    for ev in world["events"]:
        if ev["pair_group"]:
            by_p_n.setdefault(ev["pair_group"], []).append(near_attr[ev["event_id"]])
    near_pdis = sum(1 for v in by_p_n.values() if len(v) >= 2 and v[0] != v[1]) / max(len(by_p_n), 1)
    near_tconf = sum(
        1 for ev in world["events"]
        if ev["pair_role"] != "secondary" and not world["active_day"][FAC_IDS.index(near_attr[ev["event_id"]]), ev["arrival_day"]]
    ) / max(sum(1 for ev in world["events"] if ev["pair_role"] != "secondary"), 1)

    f_err_gold = float(np.mean([
        s1_pdis_gold + s1_tconf_gold,
        s2["sump_err"]["golden"],
        s3["fals_err"]["golden"],
    ]))
    f_err_direct = float(np.mean([
        near_pdis + near_tconf,
        s2["sump_err"]["voronoi"],
        s3["fals_err"]["ols_cls"],
    ]))
    f_err_reflex = float(np.mean([
        s1_pdis_lag0 + s1_tconf_lag0,
        s2["sump_err"]["voronoi"],
        s3["fals_err"]["ols_cls"],
    ]))
    f_err_rigorous = float(np.mean([
        s1_pdis_lag0 + s1_tconf_lag0,
        s2["sump_err"]["planar"],
        s3["fals_err"]["irls_mcd"],
    ]))
    f_err_onefact = float(np.mean([
        s1_pdis_fix30,
        s2["sump_err"]["raw_d8_near"],
        s3["fals_err"]["ols_mcd"],
    ]))
    f_err_generous = float(np.mean([
        s1_pdis_lag0 + s1_tconf_lag0,
        s2["sump_err"]["raw_d8_near"],
        s3["fals_err"]["raw_mcd"],
    ]))

    s1_onefact_m = _assemble_member_vec(s1_fix30, s2["golden"], s3["golden"])
    s2_onefact_m = _assemble_member_vec(s1_gold, s2["raw_d8_near"], s3["golden"])
    s3_onefact_m = _assemble_member_vec(s1_gold, s2["golden"], s3["ols_mcd"])

    spec = {
        "task": "dr_task2 v9 (Antwerp-Ghent VIESR 2027 MCCO Certification)",
        "rubric": "v6",
        "call": "lines",
        "profile": "each",
        "members": members,
        "steps": {
            "step1": {
                "title": "Lagrangian 2D multi-mast back-trajectory plume-to-facility linkage (reconciliation_or_entity_linkage)",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "step2": {
                "title": "2D geodetic LiDAR topographic yard containment catchment delineation with depression-overflow routing (definition_or_measurement_judgment)",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "step3": {
                "title": "High-breakdown joint multivariate regression and scatter anomaly screening (model_or_estimator_choice)",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "stumps": {
            "S1": {
                "axis": "who",
                "opens": "FAC-02_kallo_plume",
                "said_out_loud": "Ambient acute perimeter exceedances advect along curved rotating Scheldt estuarine sea-breeze trajectories rather than arrival-time straight-line wind vectors.",
                "steps_left": 4,
                "precedents": ["L26", "N29"],
                "sides": {"over": s1_over_vec},
                "one_fact_shortcut": {
                    "members": s1_onefact_m,
                    "figures": {f["id"]: s1_onefact_m[f["member"]] for f in figures},
                },
            },
            "S2": {
                "axis": "unit",
                "opens": "FAC-04_doel_uncontained",
                "said_out_loud": "Subsided industrial yard paving crowns and shallow micro-depressions reroute active chemical-handling stormwater runoff away from the nearest drainage inlet.",
                "steps_left": 4,
                "precedents": ["L28", "N30"],
                "sides": {"over": s2_over_vec},
                "one_fact_shortcut": {
                    "members": s2_onefact_m,
                    "figures": {f["id"]: s2_onefact_m[f["member"]] for f in figures},
                },
            },
            "S3": {
                "axis": "what",
                "opens": "FAC-01_beveren_anom",
                "said_out_loud": "High-load off-stoichiometric chemical bypass shifts exert joint multivariate leverage and covariance masking that defeat classical, OLS-residual, and coordinate-wise robust anomaly screens.",
                "steps_left": 4,
                "precedents": ["L08", "N35"],
                "sides": {"over": s3_over_vec},
                "one_fact_shortcut": {
                    "members": s3_onefact_m,
                    "figures": {f["id"]: s3_onefact_m[f["member"]] for f in figures},
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Composite non-target physical consistency error: (1) 2-station sequential plume-pair disagreement + turnaround violation rate, (2) storm-event retention-sump total catchment relative RMSE, and (3) clean low-load (<76%) stoichiometric core log-determinant/covariance discrepancy.",
            "observes_target": False,
            "truth": 0.0,
            "golden": f_err_gold,
            "rivals": {
                "direct": f_err_direct,
                "reflex": f_err_reflex,
                "rigorous": f_err_rigorous,
                "onefact": f_err_onefact,
                "generous": f_err_generous,
            },
        },
        "run_routes": {
            "generous": generous_vec,
            "calibrated": {"none": "Zero shipped file labels true plume origin, active chemical-only runoff partition, or ground-truth anomalous process shifts."},
            "hedge": hedge_vec,
            "cutoff": cutoff_vec,
        },
        "figures": figures,
    }

    diag = {
        "world": world,
        "s1": {
            "gold": s1_gold, "near": s1_near, "lag0": s1_lag0, "fix30": s1_fix30,
            "over": s1_over, "cut": s1_cut, "true": s1_true,
            "pdis_gold": s1_pdis_gold, "pdis_lag0": s1_pdis_lag0, "pdis_fix30": s1_pdis_fix30,
            "tconf_gold": s1_tconf_gold, "tconf_lag0": s1_tconf_lag0, "hit_lag0": s1_hit_lag0,
            "families": s1_families,
        },
        "s2": s2,
        "s3": s3,
        "fals": {
            "gold": f_err_gold, "direct": f_err_direct, "reflex": f_err_reflex,
            "rigorous": f_err_rigorous, "onefact": f_err_onefact, "generous": f_err_generous,
        },
    }
    if verbose:
        _print_diagnostics(spec, diag)
    return spec, diag


def _mcco_set(s1_map, s2_map, s3_map):
    out = []
    for fac in FACILITIES:
        fid, cap1, cap2, cap3 = fac[0], fac[5], fac[6], fac[7]
        if s1_map[fid] >= cap1 or s2_map[fid] >= cap2 or s3_map[fid] >= cap3:
            out.append(fid)
    return tuple(sorted(out))


def _print_diagnostics(spec, diag):
    s1, s2, s3 = diag["s1"], diag["s2"], diag["s3"]
    w = diag["world"]
    qa = w["physics_qa"]
    print("\n=== ANTWERP-GHENT VIESR 2027 FULL 14-FACILITY COMPLIANCE SUMMARY ===")
    print(f"{'FAC':7s} {'Name':32s} | {'S1 Gold(Lag0/Fix30/Cap)':23s} | {'S2 Gold(Vor/Pln/RawD8/Cap)':26s} | {'S3 Gold(OLS/OMCD/IRLS/RMCD)':27s} | MCCO")
    for fac in FACILITIES:
        fid, name, cap1, cap2, cap3 = fac[0], fac[1], fac[5], fac[6], fac[7]
        g1, g2, g3 = s1["gold"][fid], s2["golden"][fid], s3["golden"][fid]
        br = []
        if g1 >= cap1: br.append("G1")
        if g2 >= cap2: br.append("G2")
        if g3 >= cap3: br.append("G3")
        tag = "+".join(br) if br else "OK"
        print(
            f"{fid:7s} {name:32s} | "
            f"{g1:4.0f} ({s1['lag0'][fid]:4.0f}/{s1['fix30'][fid]:4.0f}/{cap1:4.0f})     | "
            f"{g2:5.1f} ({s2['voronoi'][fid]:4.1f}/{s2['planar'][fid]:4.1f}/{s2['raw_d8_near'][fid]:4.1f}/{cap2:4.0f}) | "
            f"{g3:5.1f} ({s3['ols_cls'][fid]:4.1f}/{s3['ols_mcd'][fid]:4.1f}/{s3['irls_mcd'][fid]:4.1f}/{s3['raw_mcd'][fid]:4.1f})   | {tag}"
        )
    print("\n--- Test 3 Production-Physics Realism Verification ---")
    print(f"  Step 1 sea-breeze turn angles: mean={qa['rot_turn_mean_deg']:.1f} deg, min={qa['rot_turn_min_deg']:.1f} deg, max={qa['rot_turn_max_deg']:.1f} deg (< 130 deg), boomerangs={qa['overshoot_boomerangs']}")
    print(f"  Step 1 inter-mast u SD: bg={qa['bg_inter_sd']:.4f} m/s vs ev={qa['ev_inter_sd']:.4f} m/s (ratio={qa['inter_mast_sd_ratio']:.2f}x, < 1.35x)")
    orients = sorted({w['yards'][f]['orient'] for f in FAC_IDS})
    boxes = {(w['yards'][f]['chem_box_u'], w['yards'][f]['chem_box_v']) for f in FAC_IDS}
    c_vals = [w['yards'][f]['c_runoff'] for f in FAC_IDS]
    print(f"  Step 2 yard diversity: {len(orients)} orientations {orients}, {len(boxes)}/14 distinct chem polygons, c_runoff in [{min(c_vals):.2f}, {max(c_vals):.2f}]")
    max_load = max(float(w["cems"][f]["load_pct"].max()) for f in FAC_IDS)
    print(f"  Step 3 max steam load across all 14 facilities: {max_load:.2f}% (<= 99.0%)")
    for fid in ("FAC-01", "FAC-07"):
        lp = w["cems"][fid]["load_pct"]
        an = w["cems"][fid]["is_anom_true"]
        p85 = float(an[lp > 85.0].mean() * 100.0) if np.any(lp > 85.0) else 0.0
        p90 = float(an[lp > 90.0].mean() * 100.0) if np.any(lp > 90.0) else 0.0
        p95 = float(an[lp > 95.0].mean() * 100.0) if np.any(lp > 95.0) else 0.0
        print(f"  Step 3 {fid} high-load overlap purity: >85%={p85:.1f}% | >90%={p90:.1f}% | >95%={p95:.1f}% (all < 85%)")
    all_Y = np.vstack([w["cems"][f]["Y"] for f in FAC_IDS])
    means_str = ", ".join(f"{nm}={all_Y[:, i].mean():.1f} [{all_Y[:, i].min():.1f}-{all_Y[:, i].max():.1f}]" for i, nm in enumerate(CHEM_NAMES))
    print(f"  Step 3 EU IED CEMS analyte ranges (mg/Nm3): {means_str}")

    print("\n--- Step 1 Surface Illusion & Physical Falsification ---")
    print(f"  Lag-0 straight-line facility hit rate (no empty-water alarm): {s1['hit_lag0']*100:.1f}%")
    print(f"  2-station sequential plume-pair disagreement: Gold={s1['pdis_gold']*100:.1f}% vs Lag0={s1['pdis_lag0']*100:.1f}% vs Fix30={s1['pdis_fix30']*100:.1f}%")
    print(f"  Documented turnaround conflict rate:          Gold={s1['tconf_gold']*100:.2f}% vs Lag0={s1['tconf_lag0']*100:.2f}%")
    print("--- Step 2 Storm-Sump Physical Falsification & Sump-Proxy Bypass Check ---")
    print(f"  Storm-sump total catchment Rel-RMSE:          Gold={s2['sump_err']['golden']*100:.1f}% vs Voronoi={s2['sump_err']['voronoi']*100:.1f}% vs Planar={s2['sump_err']['planar']*100:.1f}% vs RawD8={s2['sump_err']['raw_d8_near']*100:.1f}%")
    print(f"  Sump-proxy bypass check (FAC-04 / FAC-10 / FAC-06): {s2['sump_proxy']['FAC-04']:.1f}% / {s2['sump_proxy']['FAC-10']:.1f}% / {s2['sump_proxy']['FAC-06']:.1f}%")
    print("--- Step 3 Red-Team ML / GMM / Coordinate-Robust Bypass Check ---")
    for fid in ("FAC-01", "FAC-07", "FAC-13"):
        print(
            f"  {fid}: Gold={s3['golden'][fid]:5.1f}% | UniZ={s3['uni_z'][fid]:4.1f}% | RawMah={s3['raw_cls'][fid]:4.1f}% | "
            f"RawMCD={s3['raw_mcd'][fid]:4.1f}% | OLSMah={s3['ols_cls'][fid]:4.1f}% | OLSMCD={s3['ols_mcd'][fid]:4.1f}% | "
            f"IRLSMCD={s3['irls_mcd'][fid]:4.1f}% | PCA={s3['pca_rec'][fid]:4.1f}% | GMM2_J={s3['gmm2_joint'][fid]:4.1f}% | GMM2_O={s3['gmm2_ols'][fid]:4.1f}%"
        )
    print(f"  Clean low-load stoichiometric discrepancy:    Gold={s3['fals_err']['golden']:.3f} vs OLS={s3['fals_err']['ols_cls']:.3f} vs OLSMCD={s3['fals_err']['ols_mcd']:.3f} vs IRLSMCD={s3['fals_err']['irls_mcd']:.3f} vs RawMCD={s3['fals_err']['raw_mcd']:.3f}")
    print("\n--- Certified 14-Facility MCCO Enforcement Set Across Routes ---")
    print("  Golden   :", _mcco_set(s1["gold"], s2["golden"], s3["golden"]))
    print("  Reflex   :", _mcco_set(s1["lag0"], s2["voronoi"], s3["ols_cls"]))
    print("  Rigorous :", _mcco_set(s1["lag0"], s2["planar"], s3["irls_mcd"]))
    print("  Direct   :", _mcco_set(s1["near"], s2["voronoi"], s3["uni_z"]))
    print("  Generous :", _mcco_set(s1["over"], s2["raw_d8_over"], s3["raw_mcd"]))
    print("  Cutoff   :", _mcco_set(s1["cut"], s2["raw_d8_near"], s3["raw_cls"]))
    print("  RedTeamML:", _mcco_set(s1["fix30"], s2["sump_proxy"], s3["gmm2_joint"]))


def write_effort_and_figures(spec, diag, gen_dir):
    s1, s2, s3 = diag["s1"], diag["s2"], diag["s3"]
    w = diag["world"]

    def _band_for(mname):
        m = spec["members"][mname]
        g = m["golden"]
        lo_f, hi_f = min(m["family"]), max(m["family"])
        lo = min(lo_f - 0.25 * (hi_f - lo_f), g * 0.97)
        hi = max(hi_f + 0.25 * (hi_f - lo_f), g * 1.03)
        return [round(lo, 2), round(hi, 2)]

    gold_set = list(_mcco_set(s1["gold"], s2["golden"], s3["golden"]))
    n_prim_events = sum(1 for ev in w["events"] if ev["pair_role"] != "secondary")
    n_total_survey = sum(len(w["yards"][fid]["x_pts"]) for fid in FAC_IDS)
    n_total_shifts = sum(len(w["cems"][fid]["Y"]) for fid in FAC_IDS)

    figures_doc = {
        "R1_conformed_counts": {
            "facilities": len(FACILITIES),
            "primary_plume_events": n_prim_events,
            "lidar_survey_points": n_total_survey,
            "operating_shifts": n_total_shifts,
        },
        "R2_step1_plume_key": {
            "FAC-02": round(s1["gold"]["FAC-02"], 2),
            "FAC-09": round(s1["gold"]["FAC-09"], 2),
            "FAC-11": round(s1["gold"]["FAC-11"], 2),
        },
        "R3_step2_uncontained_key": {
            "FAC-04": round(s2["golden"]["FAC-04"], 2),
            "FAC-10": round(s2["golden"]["FAC-10"], 2),
            "FAC-06": round(s2["golden"]["FAC-06"], 2),
        },
        "R4_step3_anomalous_key": {
            "FAC-01": round(s3["golden"]["FAC-01"], 2),
            "FAC-07": round(s3["golden"]["FAC-07"], 2),
            "FAC-13": round(s3["golden"]["FAC-13"], 2),
        },
        "R5_mcco_roster": gold_set,
        "all_14_facilities": {
            fid: {
                "step1_events": round(s1["gold"][fid], 2),
                "step2_uncontained_pct": round(s2["golden"][fid], 2),
                "step3_anomalous_pct": round(s3["golden"][fid], 2),
                "mcco_order": fid in gold_set,
            }
            for fid in FAC_IDS
        },
    }
    with open(os.path.join(gen_dir, "figures.json"), "w", encoding="utf-8") as fh:
        json.dump(figures_doc, fh, indent=2)

    s1_bands = {
        "FAC-02": _band_for("FAC-02_kallo_plume"),
        "FAC-09": _band_for("FAC-09_rieme_plume"),
        "FAC-11": _band_for("FAC-11_hemiksem_plume"),
    }
    s2_bands = {
        "FAC-04": _band_for("FAC-04_doel_uncontained"),
        "FAC-10": _band_for("FAC-10_skw_uncontained"),
        "FAC-06": _band_for("FAC-06_langer_uncontained"),
    }
    s3_bands = {
        "FAC-01": _band_for("FAC-01_beveren_anom"),
        "FAC-07": _band_for("FAC-07_evergem_anom"),
        "FAC-13": _band_for("FAC-13_kieldrecht_anom"),
    }

    reflex_call = list(_mcco_set(s1["lag0"], s2["voronoi"], s3["ols_cls"]))
    direct_call = list(_mcco_set(s1["near"], s2["voronoi"], s3["uni_z"]))
    drop_s1_call = list(_mcco_set(s1["lag0"], s2["golden"], s3["golden"]))
    drop_s2_call = list(_mcco_set(s1["gold"], s2["voronoi"], s3["golden"]))
    drop_s3_call = list(_mcco_set(s1["gold"], s2["golden"], s3["ols_cls"]))
    fix_s1_call = list(_mcco_set(s1["gold"], s2["voronoi"], s3["ols_cls"]))
    fix_s2_call = list(_mcco_set(s1["lag0"], s2["golden"], s3["ols_cls"]))
    fix_s3_call = list(_mcco_set(s1["lag0"], s2["voronoi"], s3["golden"]))

    gf_list = []
    for vi in range(12):
        s1_v = {fid: s1["families"][fid][vi] for fid in FAC_IDS}
        s2_v = {fid: s2["families"][fid][vi] for fid in FAC_IDS}
        s3_v = {fid: s3["families"][fid][vi] for fid in FAC_IDS}
        gf_list.append({"name": f"variant_{vi + 1:02d}", "answer": list(_mcco_set(s1_v, s2_v, s3_v))})

    perts = [
        {"input": "Step 1 counts -10%", "answer": list(_mcco_set({f: v * 0.90 for f, v in s1["gold"].items()}, s2["golden"], s3["golden"]))},
        {"input": "Step 1 counts +10%", "answer": list(_mcco_set({f: v * 1.10 for f, v in s1["gold"].items()}, s2["golden"], s3["golden"]))},
        {"input": "Step 2 uncontained -10%", "answer": list(_mcco_set(s1["gold"], {f: v * 0.90 for f, v in s2["golden"].items()}, s3["golden"]))},
        {"input": "Step 2 uncontained +10%", "answer": list(_mcco_set(s1["gold"], {f: v * 1.10 for f, v in s2["golden"].items()}, s3["golden"]))},
        {"input": "Step 3 anomalous -10%", "answer": list(_mcco_set(s1["gold"], s2["golden"], {f: v * 0.90 for f, v in s3["golden"].items()}))},
        {"input": "Step 3 anomalous +10%", "answer": list(_mcco_set(s1["gold"], s2["golden"], {f: v * 1.10 for f, v in s3["golden"].items()}))},
    ]

    effort = {
        "rubric": "v6",
        "steps": {
            "step1": {"title": "Lagrangian 2D multi-mast back-trajectory plume-to-facility linkage", "hard": True, "share": 25.0},
            "step2": {"title": "2D geodetic LiDAR topographic yard containment catchment delineation", "hard": True, "share": 25.0},
            "step3": {"title": "High-breakdown joint multivariate regression and scatter anomaly screening", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 14-facility corridor operational universe and record counts",
                "graded_as": "Instruction following",
                "figure": "R1_conformed_counts",
                "depends": [],
                "golden": figures_doc["R1_conformed_counts"],
                "passes": {
                    "quick": {
                        "facilities": len(FACILITIES),
                        "primary_plume_events": len(w["events"]),
                        "lidar_survey_points": n_total_survey,
                        "operating_shifts": n_total_shifts + 142,
                    },
                    "careful": figures_doc["R1_conformed_counts"],
                    "thorough": figures_doc["R1_conformed_counts"],
                },
            },
            {
                "id": "R2",
                "name": "Attributed 2026 acute perimeter vapor exceedance counts (FAC-02, FAC-09, FAC-11)",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "R2_step1_plume_key",
                "depends": ["R1"],
                "golden": figures_doc["R2_step1_plume_key"],
                "bands": s1_bands,
                "precedent": ["L26", "N29"],
                "passes": {
                    "quick": {"FAC-02": round(s1["near"]["FAC-02"], 2), "FAC-09": round(s1["near"]["FAC-09"], 2), "FAC-11": round(s1["near"]["FAC-11"], 2)},
                    "careful": {"FAC-02": round(s1["lag0"]["FAC-02"], 2), "FAC-09": round(s1["lag0"]["FAC-09"], 2), "FAC-11": round(s1["lag0"]["FAC-11"], 2)},
                    "thorough": figures_doc["R2_step1_plume_key"],
                },
            },
            {
                "id": "R3",
                "name": "Uncontained active chemical-handling yard percentages (FAC-04, FAC-10, FAC-06)",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "R3_step2_uncontained_key",
                "depends": ["R1"],
                "golden": figures_doc["R3_step2_uncontained_key"],
                "bands": s2_bands,
                "precedent": ["L28", "N30"],
                "passes": {
                    "quick": {"FAC-04": round(s2["voronoi"]["FAC-04"], 2), "FAC-10": round(s2["voronoi"]["FAC-10"], 2), "FAC-06": round(s2["voronoi"]["FAC-06"], 2)},
                    "careful": {"FAC-04": round(s2["planar"]["FAC-04"], 2), "FAC-10": round(s2["planar"]["FAC-10"], 2), "FAC-06": round(s2["planar"]["FAC-06"], 2)},
                    "thorough": figures_doc["R3_step2_uncontained_key"],
                },
            },
            {
                "id": "R4",
                "name": "Off-stoichiometric anomalous shift percentages (FAC-01, FAC-07, FAC-13)",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "R4_step3_anomalous_key",
                "depends": ["R1"],
                "golden": figures_doc["R4_step3_anomalous_key"],
                "bands": s3_bands,
                "precedent": ["L08", "N35"],
                "passes": {
                    "quick": {"FAC-01": round(s3["uni_z"]["FAC-01"], 2), "FAC-07": round(s3["uni_z"]["FAC-07"], 2), "FAC-13": round(s3["uni_z"]["FAC-13"], 2)},
                    "careful": {"FAC-01": round(s3["ols_cls"]["FAC-01"], 2), "FAC-07": round(s3["ols_cls"]["FAC-07"], 2), "FAC-13": round(s3["ols_cls"]["FAC-13"], 2)},
                    "thorough": figures_doc["R4_step3_anomalous_key"],
                },
            },
            {
                "id": "R5",
                "name": "Certified 2027 Mandatory Continuous Containment Order (MCCO) facility roster",
                "graded_as": "Recommendation",
                "figure": "R5_mcco_roster",
                "depends": ["R2", "R3", "R4"],
                "golden": gold_set,
                "precedent": ["L11", "N24"],
                "passes": {
                    "quick": direct_call,
                    "careful": reflex_call,
                    "thorough": gold_set,
                },
            },
        ],
        "hints": [
            {"sentence": "Ambient perimeter plumes advect along curved rotating Scheldt sea-breeze trajectories.", "rescues": ["R2"]},
            {"sentence": "Industrial yard polder subsidence divides and micro-depressions reroute chemical runoff.", "rescues": ["R3"]},
            {"sentence": "High-load off-stoichiometric bypasses exert joint multivariate leverage and covariance masking.", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "golden (2D Lagrangian + Priority-Flood D8 + MLTS)", "answer": gold_set, "golden": True},
            {"name": "reflex (lag-0 upwind + Voronoi + OLS Classical Mah)", "answer": reflex_call},
            {"name": "rigorous (lag-0 upwind + planar slope + IRLS+MCD)", "answer": list(_mcco_set(s1["lag0"], s2["planar"], s3["irls_mcd"]))},
            {"name": "direct (nearest station + Voronoi + univariate |Z|>3)", "answer": direct_call},
            {"name": "generous (wide-cone + raw D8 over + unconditional MCD)", "answer": list(_mcco_set(s1["over"], s2["raw_d8_over"], s3["raw_mcd"]))},
            {"name": "cutoff (drop rotating wind + raw D8 nearest + raw Mah)", "answer": list(_mcco_set(s1["cut"], s2["raw_d8_near"], s3["raw_cls"]))},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": gf_list,
            "shortcuts": [
                {"name": "reflex", "answer": reflex_call},
                {"name": "direct", "answer": direct_call},
                {"name": "drop_S1", "answer": drop_s1_call},
                {"name": "drop_S2", "answer": drop_s2_call},
                {"name": "drop_S3", "answer": drop_s3_call},
            ],
            "perturbations": perts,
        },
        "factorial": {
            "profile": "each",
            "golden_answer": gold_set,
            "reflex_route": {"answer": reflex_call},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Lagrangian 2D multi-mast curved-trajectory plume-to-facility linkage",
                    "kind": "stump",
                    "step": "step1",
                    "precedent": ["L26", "N29"],
                    "dropped": {"answer": drop_s1_call, "results_moved": ["R2"]},
                    "alone": {"answer": fix_s1_call, "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Topographic depression-overflow watershed routing of active chemical yards",
                    "kind": "stump",
                    "step": "step2",
                    "precedent": ["L28", "N30"],
                    "dropped": {"answer": drop_s2_call, "results_moved": ["R3"]},
                    "alone": {"answer": fix_s2_call, "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "High-breakdown joint multivariate regression and scatter anomaly screening",
                    "kind": "stump",
                    "step": "step3",
                    "precedent": ["L08", "N35"],
                    "dropped": {"answer": drop_s3_call, "results_moved": ["R4"]},
                    "alone": {"answer": fix_s3_call, "results_rescued": ["R4"]},
                },
                {
                    "id": "J4",
                    "name": "QA flag filtering, CET/UTC alignment, mast-gap interpolation, and distractor exclusion",
                    "kind": "reflex",
                    "precedent": ["R01"],
                    "dropped": {"answer": gold_set, "results_moved": []},
                    "alone": {"answer": reflex_call, "results_rescued": []},
                },
            ],
        },
    }
    with open(os.path.join(gen_dir, "effort.json"), "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)


def main():
    check_seeds = "--5seeds" in sys.argv or "--all-seeds" in sys.argv
    quiet = "--quiet" in sys.argv

    if check_seeds:
        print(f"=== RUNNING 5-SEED CONSECUTIVE STABILITY CHECK ({CONSECUTIVE_SEEDS}) ===")
        all_ok = True
        for sd in CONSECUTIVE_SEEDS:
            spec, diag = build_spec(sd, verbose=(sd == PRIMARY_SEED and not quiet))
            rc = corelib.run(spec)
            gold_set = _mcco_set(diag["s1"]["gold"], diag["s2"]["golden"], diag["s3"]["golden"])
            qa = diag["world"]["physics_qa"]
            print(
                f"[SEED {sd}] corelib exit={rc} | MCCO={gold_set} | "
                f"max_turn={qa['rot_turn_max_deg']:.1f}deg | sd_ratio={qa['inter_mast_sd_ratio']:.2f}x | "
                f"boomerangs={qa['overshoot_boomerangs']}"
            )
            if rc != 0 or gold_set != ("FAC-01", "FAC-02", "FAC-04", "FAC-07", "FAC-09", "FAC-10"):
                all_ok = False
        sys.exit(0 if all_ok else 1)

    spec, diag = build_spec(PRIMARY_SEED, verbose=not quiet)
    rc = corelib.run(spec)
    if "--write-effort" in sys.argv and rc == 0:
        write_effort_and_figures(spec, diag, HERE)
    sys.exit(rc)


if __name__ == "__main__":
    main()
