#!/usr/bin/env python3
"""dr_task2 (Architecture 7b) -- Stump Core Proof (corelib.py, Level 5).

Ise-Mikawa Coastal Airshed and Bay Integrity Bureau (IMCABIB, Aichi & Mie Prefectures, Japan):
FY2027 Basin Sulfur-Equivalent Exceedance Root-Cause Bridge and Statutory Action Designation.

Unified business-realistic production-mirroring operational engine (2021-2026) with three strictly
independent, genuinely heterogeneous analytical steps across 3 distinct skeleton.step_kinds
(AT MOST ONE estimation/modeling step; ZERO planted model contests; ZERO regression kinks):
  - Step 1 [model_or_estimator_choice -> estimator_recovery]: Thermal Smelter & Refinery Stack Plumes (3 complexes)
      Nonlinear-dispersion Pearl Front-Door causal identification (A -> M -> Y via sealed CEMS stacks
      under unobserved coastal sea-breeze stagnation U), strictly over-identified by off-plume
      wind-sector zero-plume checks, shutdown variance asymmetry, and exogenous feedstock sulfur-grade IV.
  - Step 2 [decision_or_tradeoff_analysis -> operational_tradeoff]: Maritime Port Auxiliary Operations (4 terminals)
      Chronological two-tank (MGO + Heavy-Fuel) fleet bunker reserve adequacy and fuel-switchover shortfall
      dispatch replay across 1,420 repeat-calling regional vessels (100% deterministic operational inventory
      replay, zero regression), strictly over-identified by year-end vessel tank soundings, physical
      non-negativity constraints, and independent harbor-perimeter ambient SOx encompassing diagnostics.
  - Step 3 [reconciliation_or_entity_linkage -> reconciliation_linkage]: Off-Site Spent-Liquor & Brine Recovery
      Network (3 originating industrial clusters across a 23-node coupled facility-processor recycling graph)
      Exact closed-loop facility-processor physical mass-balance origin attribution (I - P_full)^(-1) d_pool
      linking waste manifests, commercial secondary-reagent return ledgers, and tank-inventory closure.

Asymmetric sub-basin architecture (3 complexes + 4 port terminals + 3 brine clusters = 10 graded figures),
ZERO observational equivalence across all 3 steps, ZERO cross-step cancellations across all 7 error subsets,
5/5 cross-seed invariance, and 0 flips across the full 3-step Cartesian grid of defensible variants.
"""
import itertools
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
STUMPING_DIR = os.path.join(REPO, ".claude", "skills", "stumping")
if STUMPING_DIR not in sys.path:
    sys.path.insert(0, STUMPING_DIR)

import corelib  # noqa: E402

PRIMARY_SEED = 20260725
CROSS_SEEDS = [20260725, 20260719, 20260829, 20260941, 20261053]

# Statutory FY2027 Basin Enforcement Action Lines (t S-eq/yr per regulated sector, lower-inclusive >=)
# < 45.0: Routine Monitoring | 45.0 to < 125.0: Mandatory Abatement Plan
# 125.0 to < 195.0: Primary Enforcement Order | >= 195.0: Emergency Operational Cap
STATUTORY_LINES = [45.0, 125.0, 195.0]
CLASS_LABELS = [
    "Routine Monitoring",
    "Mandatory Abatement Plan",
    "Primary Enforcement Order",
    "Emergency Operational Cap",
]

COMPLEXES = [
    {
        "code": "YOK-SM1",
        "name": "Yokkaichi North Smelter",
        "prefecture": "Mie",
        "zone": "ZONE-YOK",
        "receiving_port": "YOK-CB",
        "station_bearing_deg": 115.0,
        "k_deposition": 1.56,
        "mu_A": 106.0,
        "alpha": 1.48,
        "kappa_S": 0.56,
        "S_bar": 1.15,
        "beta0": 0.044,
        "beta1": 0.258,
        "gamma_U": 28.0,
        "delta_down": 13.8,
        "delta_off": 5.4,
        "n_blocks": 11248,
        "shutdown_rate": 0.064,
    },
    {
        "code": "CHT-RF2",
        "name": "Chita Bay Refinery",
        "prefecture": "Aichi",
        "zone": "ZONE-CHT",
        "receiving_port": "NGY-WP",
        "station_bearing_deg": 132.0,
        "k_deposition": 1.46,
        "mu_A": 101.0,
        "alpha": 1.42,
        "kappa_S": 0.54,
        "S_bar": 1.08,
        "beta0": 0.041,
        "beta1": 0.246,
        "gamma_U": 26.5,
        "delta_down": 13.2,
        "delta_off": 5.1,
        "n_blocks": 11087,
        "shutdown_rate": 0.059,
    },
    {
        "code": "KNR-CL3",
        "name": "Kinuura Calcining Works",
        "prefecture": "Aichi",
        "zone": "ZONE-MKW",
        "receiving_port": "MKW-BW",
        "station_bearing_deg": 146.0,
        "k_deposition": 1.38,
        "mu_A": 94.0,
        "alpha": 1.37,
        "kappa_S": 0.55,
        "S_bar": 1.12,
        "beta0": 0.039,
        "beta1": 0.234,
        "gamma_U": 25.0,
        "delta_down": 12.6,
        "delta_off": 4.9,
        "n_blocks": 10931,
        "shutdown_rate": 0.068,
    },
]

# Asymmetric 4-terminal commercial port system across Ise-Mikawa Bay (no RKD, no k_port multiplier)
PORTS = [
    {
        "code": "NGY-WP",
        "name": "Nagoya West Pier",
        "prefecture": "Aichi",
        "zone": "ZONE-CHT",
        "fleet_share": 0.340,
        "berth_fuel_scale": 1.06,
        "congestion_mult": 1.08,
    },
    {
        "code": "YOK-CB",
        "name": "Yokkaichi Container Basin",
        "prefecture": "Mie",
        "zone": "ZONE-YOK",
        "fleet_share": 0.270,
        "berth_fuel_scale": 1.02,
        "congestion_mult": 1.03,
    },
    {
        "code": "MKW-BW",
        "name": "Mikawa Bulk Wharf",
        "prefecture": "Aichi",
        "zone": "ZONE-MKW",
        "fleet_share": 0.220,
        "berth_fuel_scale": 0.98,
        "congestion_mult": 0.97,
    },
    {
        "code": "TSU-MQ",
        "name": "Tsu-Matsusaka Coastal Quay",
        "prefecture": "Mie",
        "zone": "ZONE-TSU",
        "fleet_share": 0.170,
        "berth_fuel_scale": 0.93,
        "congestion_mult": 0.92,
    },
]

EXTERNAL_BUNKER_PORTS = [
    "TOKYO-OHI",
    "YOKOHAMA-HM",
    "OSAKA-NANKO",
    "KOBE-ROKKO",
    "SHIMIZU-OKT",
]

BRINE_CLUSTERS = [
    {"code": "NCS", "name": "Northern Chemical Synthesis Cluster", "facilities": ["NCS-01", "NCS-02", "NCS-03", "NCS-04"]},
    {"code": "CSF", "name": "Central Surface-Finishing Belt", "facilities": ["CSF-01", "CSF-02", "CSF-03", "CSF-04"]},
    {"code": "SMT", "name": "Southern Marine Tank-Cleaning Corridor", "facilities": ["SMT-01", "SMT-02", "SMT-03", "SMT-04"]},
]
EXTERNAL_GENERATORS = ["EXT-01", "EXT-02", "EXT-03", "EXT-04", "EXT-05"]
RECOVERY_HUBS = ["HUB-01", "HUB-02", "HUB-03", "HUB-04", "HUB-05", "HUB-06"]

SHARED_MARINE_OPERATORS = [
    "ISE-BULK-LINE",
    "CHITA-LIQ-TRANS",
    "MIKAWA-ENV-HAUL",
]
PORT_ONLY_OPERATORS = [
    "CHUBU-FEEDER-KISEN",
    "TOKAI-MARINE-CARGO",
    "NAGOYA-BULK-LINES",
    "MEIKO-COASTAL-SHIP",
    "PACIFIC-CONTAINERS-JP",
    "ISEWAN-TRAMP-MARITIME",
]
VESSEL_CLASSES = [
    "Container Feeder",
    "Coastal Chemical Tanker",
    "Bulk Ore Carrier",
    "Ro-Ro General Cargo",
]

# Event type codes for fast vectorized/structured chronological two-tank operational replay
EV_BDN_MGO = 0
EV_BDN_HF = 1
EV_PASSAGE = 2
EV_BERTH = 3


# ---------------------------------------------------------------------------
# Linear Algebra & Realism Helpers
# ---------------------------------------------------------------------------

def _ols(X, y, w=None):
    """Weighted or unweighted OLS via numerically stable lstsq."""
    if w is not None:
        sw = np.sqrt(np.asarray(w, dtype=float))
        Xw = X * sw[:, None]
        yw = y * sw
        coef, _, _, _ = np.linalg.lstsq(Xw, yw, rcond=None)
        resid = y - X @ coef
        return coef, resid
    coef, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    return coef, resid


def _ols_tstat(X, y, idx, w=None):
    """HC1 heteroskedasticity-robust t-statistic for coefficient idx."""
    coef, resid = _ols(X, y, w=w)
    n, k = X.shape
    if w is not None:
        wt = np.asarray(w, dtype=float)
        XtWX = X.T @ (X * wt[:, None])
        meat = X.T @ (X * ((wt * resid) ** 2)[:, None])
    else:
        XtWX = X.T @ X
        meat = X.T @ (X * (resid ** 2)[:, None])
    inv = np.linalg.pinv(XtWX)
    V = (n / max(n - k, 1)) * (inv @ meat @ inv)
    se = math.sqrt(max(float(V[idx, idx]), 1e-18))
    return float(coef[idx]), se, float(coef[idx] / se)


def _tsls(X_exog, Endog, Z_excl, y, w=None):
    """Two-Stage Least Squares with optional weights."""
    Endog = np.asarray(Endog, dtype=float)
    Z_excl = np.asarray(Z_excl, dtype=float)
    if Endog.ndim == 1:
        Endog = Endog[:, None]
    if Z_excl.ndim == 1:
        Z_excl = Z_excl[:, None]
    Z_all = np.column_stack([Z_excl, X_exog])
    k_end = Endog.shape[1]
    Endog_hat = np.zeros_like(Endog)
    for j in range(k_end):
        c1, _ = _ols(Z_all, Endog[:, j], w=w)
        Endog_hat[:, j] = Z_all @ c1
    W_s2 = np.column_stack([Endog_hat, X_exog])
    coef, _ = _ols(W_s2, y, w=w)
    W_actual = np.column_stack([Endog, X_exog])
    resid = y - W_actual @ coef
    return coef, resid


def _soft_floor(x, floor, scale):
    """Smooth C-infinity lower bound approaching `floor` without hard clipping pile-up."""
    z = (np.asarray(x, dtype=float) - floor) / float(scale)
    return floor + scale * np.logaddexp(0.0, z)


def _soft_cap(x, cap, scale):
    """Smooth C-infinity upper bound approaching `cap` without hard clipping pile-up."""
    z = (cap - np.asarray(x, dtype=float)) / float(scale)
    return cap - scale * np.logaddexp(0.0, z)


def _valid_imo(six_digits):
    """Generate a check-digit-valid 7-digit IMO ship number (sum(d_i*(7-i)) % 10)."""
    s = f"{int(six_digits):06d}"
    chk = sum(int(ch) * (7 - idx) for idx, ch in enumerate(s)) % 10
    return f"IMO{s}{chk}"


def _build_commercial_fleet(rng, n_vessels=1420):
    """Build an organic Ise-Mikawa Bay regional commercial fleet (2025-2026) with valid 7-digit IMOs,
    home-port affinity across 4 terminals, shared coastal chemical carriers, certified MGO/HF tank
    capacities, and seasonal charter/bunkering profiles."""
    bases = rng.choice(np.arange(912000, 994000), size=n_vessels, replace=False)
    imos = [_valid_imo(b) for b in bases]
    all_ops = SHARED_MARINE_OPERATORS + PORT_ONLY_OPERATORS
    op_probs = np.array([0.11, 0.10, 0.09, 0.14, 0.13, 0.12, 0.11, 0.11, 0.09])
    operators = list(rng.choice(all_ops, size=n_vessels, p=op_probs))
    is_coastal_chem = np.array([op in SHARED_MARINE_OPERATORS for op in operators], dtype=bool)

    port_probs = np.array([p["fleet_share"] for p in PORTS])
    home_port = rng.choice(len(PORTS), size=n_vessels, p=port_probs)

    vclasses = []
    for chem in is_coastal_chem:
        if chem:
            vclasses.append("Coastal Chemical Tanker")
        else:
            vclasses.append(str(rng.choice(["Container Feeder", "Bulk Ore Carrier", "Ro-Ro General Cargo"], p=[0.44, 0.34, 0.22])))

    # Certified tank capacities (tonnes) by vessel class
    mgo_cap = np.zeros(n_vessels, dtype=float)
    hf_cap = np.zeros(n_vessels, dtype=float)
    for i, vc in enumerate(vclasses):
        if vc == "Container Feeder":
            mgo_cap[i] = float(rng.uniform(72.0, 118.0))
            hf_cap[i] = float(rng.uniform(270.0, 395.0))
        elif vc == "Bulk Ore Carrier":
            mgo_cap[i] = float(rng.uniform(80.0, 128.0))
            hf_cap[i] = float(rng.uniform(300.0, 430.0))
        elif vc == "Coastal Chemical Tanker":
            mgo_cap[i] = float(rng.uniform(58.0, 96.0))
            hf_cap[i] = float(rng.uniform(225.0, 330.0))
        else:
            mgo_cap[i] = float(rng.uniform(62.0, 102.0))
            hf_cap[i] = float(rng.uniform(240.0, 355.0))

    # ~37.5% of vessels operate tight Q2-Q3 summer MGO bunkering schedules during peak berth congestion;
    # ~62.5% maintain conservative high-buffer MGO policies all year (so port-month fleet aggregates mask stockouts!)
    tight_summer = rng.random(n_vessels) < 0.375

    # Organic annual voyage-cycle counts per vessel (skewed right, 5..19 cycles/yr, mean ~12.1)
    n_cycles = np.clip(np.round(rng.gamma(shape=7.2, scale=1.68, size=n_vessels)).astype(int), 5, 19)

    # Vessel-specific open-sea voyage heavy-fuel consumption rate (fixed regional charter corridor, 74..98 t/voyage)
    sea_burn_base = rng.uniform(74.0, 98.0, size=n_vessels)

    return {
        "imos": imos,
        "operators": operators,
        "is_coastal_chem": is_coastal_chem,
        "home_port": home_port,
        "vessel_class": vclasses,
        "mgo_cap": mgo_cap,
        "hf_cap": hf_cap,
        "tight_summer": tight_summer,
        "n_cycles": n_cycles,
        "sea_burn_base": sea_burn_base,
    }


# ---------------------------------------------------------------------------
# Unified Production-Mirroring Basin Process Engine (2021-2026)
# ---------------------------------------------------------------------------

def generate_ise_mikawa_basin(seed=PRIMARY_SEED):
    """Generate ONE unified coupled Ise-Mikawa Bay environmental operational universe (2021-2026)."""
    rng_syn = np.random.default_rng(seed)
    rng_s1 = np.random.default_rng(seed + 101)
    rng_s2 = np.random.default_rng(seed + 202)
    rng_s3 = np.random.default_rng(seed + 303)

    # ------------------------------------------------------------------
    # Shared regional synoptic calendar (2021-01-01 to 2026-12-31 = 2,191 days)
    # ------------------------------------------------------------------
    n_days = 2191  # 2021(365)+2022(365)+2023(365)+2024(366)+2025(365)+2026(365)
    day_idx = np.arange(n_days)
    doy = day_idx % 365.25
    temp_daily = 16.4 + 10.6 * np.sin(2.0 * np.pi * (doy - 112.0) / 365.25) + rng_syn.normal(0.0, 2.7, n_days)
    baro_daily = 1014.2 + 5.8 * np.cos(2.0 * np.pi * (doy - 18.0) / 365.25) + rng_syn.normal(0.0, 4.9, n_days)
    stag_daily = np.zeros(n_days)
    for t in range(1, n_days):
        stag_daily[t] = 0.62 * stag_daily[t - 1] + rng_syn.normal(0.0, 0.78)
    stag_daily = stag_daily + 0.14 * np.cos(2.0 * np.pi * (doy - 22.0) / 365.25)
    raw_wind_daily = (
        5.35
        - 0.92 * stag_daily
        + 0.048 * (baro_daily - 1014.0)
        - 0.025 * (temp_daily - 16.0)
        + rng_syn.gamma(2.2, 0.56, n_days) - 1.23
    )
    wind_daily = _soft_cap(_soft_floor(raw_wind_daily, 1.35, 0.45), 15.8, 0.9)

    # ------------------------------------------------------------------
    # Subsystem 1: Thermal Smelter & Refinery Stack Plumes (2022-2026, 3 complexes)
    # ------------------------------------------------------------------
    stack_data = {}
    for ci, cfg in enumerate(COMPLEXES):
        n = cfg["n_blocks"]
        b_days = np.sort(rng_s1.integers(365, n_days, size=n))
        is_2026 = b_days >= (n_days - 365)
        b_doy = b_days % 365.25

        temp = temp_daily[b_days] + rng_s1.normal(0.0, 1.4, n)
        baro = baro_daily[b_days] + rng_s1.normal(0.0, 1.3, n)
        rain = np.where(rng_s1.random(n) < 0.24, rng_s1.gamma(1.4, 3.8, n), 0.0)
        downwind = (rng_s1.random(n) < (0.48 + 0.03 * np.sin(2.0 * np.pi * (b_doy - 120.0) / 365.25))).astype(int)
        bearing = cfg["station_bearing_deg"]
        wdir = np.where(
            downwind == 1,
            (bearing + rng_s1.normal(0.0, 22.0, n)) % 360.0,
            (bearing + 180.0 + rng_s1.normal(0.0, 38.0, n)) % 360.0,
        )
        u_scale = np.where(downwind == 1, 1.18, 0.76)
        u_local = rng_s1.normal(0.0, 0.88, n)
        U_raw = (0.58 * stag_daily[b_days] + u_local) * u_scale
        U = 3.6 * np.tanh(U_raw / 3.6)
        raw_w = 0.86 * wind_daily[b_days] + 0.50 - 0.56 * u_local * u_scale + rng_s1.normal(0.0, 0.62, n)
        wind_speed = _soft_cap(_soft_floor(raw_w, 1.40, 0.45), 16.5, 1.0)
        inv_u = 1.0 / wind_speed

        week_id = b_days // 7
        uniq_w = np.unique(week_id)
        lot_s_map = {
            int(w): float(_soft_cap(_soft_floor(cfg["S_bar"] + rng_s1.gamma(3.2, 0.16) - 0.512, 0.36, 0.08), 2.28, 0.12))
            for w in uniq_w
        }
        S_grade = np.array([lot_s_map[int(w)] for w in week_id], dtype=float)
        S_c = S_grade - cfg["S_bar"]

        shutdown = (rng_s1.random(n) < cfg["shutdown_rate"]).astype(int)
        A_raw = (
            cfg["mu_A"] + 10.0
            + 0.42 * (temp - 16.0)
            + 0.35 * (baro - 1014.0)
            - 0.28 * rain
            + 48.0 * (inv_u - np.mean(inv_u))
            + cfg["gamma_U"] * U
            + rng_s1.normal(0.0, 14.5, n)
        )
        A = np.where(shutdown == 1, 0.0, _soft_cap(_soft_floor(A_raw, 8.0, 5.0), 285.0, 8.0))

        M_raw = cfg["alpha"] * (1.0 + cfg["kappa_S"] * S_c) * A + rng_s1.normal(0.0, 16.5, n)
        M = np.where(shutdown == 1, 0.0, _soft_cap(_soft_floor(M_raw, 6.0, 3.0), 590.0, 10.0))

        delta_U = np.where(downwind == 1, cfg["delta_down"], cfg["delta_off"]) * U
        plume_conc = downwind * (cfg["beta0"] + cfg["beta1"] * inv_u) * M
        Y_raw = (
            42.5
            + 0.24 * (temp - 16.0)
            + 0.18 * (baro - 1014.0)
            - 0.48 * rain
            + 14.0 * inv_u
            + delta_U
            + plume_conc
            + rng_s1.normal(0.0, 4.6, n)
        )
        Y = _soft_cap(_soft_floor(Y_raw, 2.0, 2.5), 315.0, 8.0)

        mask_26_down = is_2026 & (downwind == 1)
        true_causal_conc_26 = (cfg["beta0"] + cfg["beta1"] * inv_u[mask_26_down]) * (
            cfg["alpha"] * (1.0 + cfg["kappa_S"] * S_c[mask_26_down]) * A[mask_26_down]
        )
        truth_load = float(cfg["k_deposition"] * np.mean(true_causal_conc_26))

        stack_data[cfg["code"]] = {
            "cfg": cfg,
            "days": b_days,
            "is_2026": is_2026,
            "temp": temp,
            "baro": baro,
            "rain": rain,
            "wind_speed": wind_speed,
            "inv_u": inv_u,
            "wdir": wdir,
            "downwind": downwind,
            "shutdown": shutdown,
            "S_grade": S_grade,
            "A": A,
            "M": M,
            "Y": Y,
            "truth_load": truth_load,
        }

    # ------------------------------------------------------------------
    # Subsystem 2: Commercial Maritime Fleet Two-Tank Bunker Reserve &
    # Fuel-Switchover Operations (CY2026, 4 terminals, 1,420 vessels)
    # ------------------------------------------------------------------
    fleet = _build_commercial_fleet(rng_s2, n_vessels=1420)
    n_v = len(fleet["imos"])
    day0_2026 = n_days - 365  # 1826 = 2026-01-01
    mins_per_year = 365 * 1440  # 525,600

    # Opening Jan 1, 2026 vessel tank soundings
    mgo_open_t = np.round(fleet["mgo_cap"] * rng_s2.uniform(0.24, 0.56, n_v), 3)
    mgo_open_s = np.round(rng_s2.uniform(0.083, 0.097, n_v), 4)
    # Q1 opens on VLSFO (0.43%-0.48% S) sized to ~1.22x or ~2.22x sea_burn_base so tank drains to ~18-30 t safety reserve before next refill
    open_mult = np.where(rng_s2.random(n_v) < 0.50, rng_s2.uniform(1.16, 1.32, n_v), rng_s2.uniform(2.16, 2.32, n_v))
    hf_open_t = np.round(np.minimum(fleet["hf_cap"] * 0.82, fleet["sea_burn_base"] * open_mult), 3)
    hf_open_s = np.round(rng_s2.uniform(0.430, 0.485, n_v), 4)

    # Event arrays
    ev_v = []
    ev_t = []
    ev_t_start = []
    ev_kind = []
    ev_port = []
    ev_ext_port = []
    ev_q_mgo = []
    ev_q_hf = []
    ev_s_pct = []
    ev_grade = []
    ev_berth_hrs = []
    ev_aux_mwh = []
    ev_wind = []
    ev_temp = []
    ev_harbor_sox = []

    mgo_close_t = np.zeros(n_v, dtype=float)
    mgo_close_s = np.zeros(n_v, dtype=float)
    hf_close_t = np.zeros(n_v, dtype=float)
    hf_close_s = np.zeros(n_v, dtype=float)
    truth_port_s = np.zeros(len(PORTS), dtype=float)
    truth_berth_stockout_t = 0.0
    truth_passage_stockout_t = 0.0

    for v in range(n_v):
        nc = int(fleet["n_cycles"][v])
        m_cap = float(fleet["mgo_cap"][v])
        h_cap = float(fleet["hf_cap"][v])
        tight = bool(fleet["tight_summer"][v])
        hp = int(fleet["home_port"][v])
        sea_base = float(fleet["sea_burn_base"][v])

        m_t = float(mgo_open_t[v])
        m_s = float(mgo_open_s[v])
        h_t = float(hf_open_t[v])
        h_s = float(hf_open_s[v])

        weights = rng_s2.gamma(shape=4.5, scale=1.0, size=nc)
        cum = np.cumsum(weights) / np.sum(weights)
        cycle_ends = (1800 + cum * (mins_per_year - 4800)).astype(int)
        cycle_starts = np.concatenate([[1200], cycle_ends[:-1] + 720])

        p_w = np.array([p["fleet_share"] for p in PORTS], dtype=float)
        p_w[hp] *= 4.2
        p_w /= p_w.sum()

        for c_idx in range(nc):
            t0 = int(cycle_starts[c_idx])
            t1 = int(cycle_ends[c_idx])
            span = max(t1 - t0, 4320)
            day_of_yr = min(max(t0 // 1440, 0), 364)
            is_q2q3 = (82 <= day_of_yr <= 272)

            port_idx = int(rng_s2.choice(len(PORTS), p=p_w))
            pcfg = PORTS[port_idx]
            ext_p = int(rng_s2.integers(0, len(EXTERNAL_BUNKER_PORTS)))

            # Planned cycle fuel demands
            q_eca_leg = round(float(rng_s2.uniform(4.2, 8.2)), 3)
            # Stable charter corridor open-sea burn (+-5% weather variation)
            q_sea_leg = round(float(sea_base * rng_s2.uniform(0.95, 1.05)), 3)
            berth_hrs = round(float(rng_s2.uniform(18.0, 44.0) * (1.14 if is_q2q3 else 0.90)), 2)
            q_berth = round(float(berth_hrs * rng_s2.uniform(0.080, 0.124) * pcfg["berth_fuel_scale"]), 3)
            sfoc = float(rng_s2.uniform(0.205, 0.228))
            aux_mwh = round(q_berth / sfoc, 3)

            # 1. Heavy-fuel BDN delivery triggered ONLY when tank approaches safety reserve (< q_sea_leg + 12 t)
            #    Refills a clean 2-voyage stem (~2.06 * sea_base) so residual old heel is only ~10-28 t (~8-12% of tank),
            #    reflecting ISO 8217 bunker commingling discipline and making well-mixed / FIFO / LIFO / latest-BDN tightly consistent!
            t_bdn_hf = t0 + int(0.06 * span)
            if h_t < q_sea_leg + q_eca_leg + q_berth + 5.0:
                stem_2v = sea_base * float(rng_s2.uniform(2.02, 2.12))
                q_hf_del = round(min(stem_2v, h_cap - h_t - 2.0), 3)
                if q_hf_del >= 40.0:
                    if is_q2q3:
                        grade_hf = 2  # HSFO_RMK
                        s_hf_del = round(float(rng_s2.uniform(2.50, 2.94)), 4)
                    else:
                        grade_hf = 1  # VLSFO_RMG
                        s_hf_del = round(float(rng_s2.uniform(0.420, 0.485)), 4)
                    h_s = (h_t * h_s + q_hf_del * s_hf_del) / (h_t + q_hf_del)
                    h_t = h_t + q_hf_del
                    ev_v.append(v); ev_t.append(t_bdn_hf); ev_t_start.append(t_bdn_hf)
                    ev_kind.append(EV_BDN_HF); ev_port.append(-1); ev_ext_port.append(ext_p)
                    ev_q_mgo.append(0.0); ev_q_hf.append(q_hf_del); ev_s_pct.append(s_hf_del)
                    ev_grade.append(grade_hf); ev_berth_hrs.append(0.0); ev_aux_mwh.append(0.0)
                    ev_wind.append(0.0); ev_temp.append(0.0); ev_harbor_sox.append(0.0)

            # 2. MGO BDN delivery before coastal passage
            t_bdn_mgo = t0 + int(0.16 * span)
            q_mgo_del = 0.0
            if not is_q2q3 or not tight:
                if m_t < q_eca_leg + q_berth + 14.0:
                    target_m = m_cap * float(rng_s2.uniform(0.66, 0.86))
                    q_mgo_del = round(max(target_m - m_t, 12.0), 3)
            else:
                if m_t < q_eca_leg + 1.8:
                    if rng_s2.random() < 0.28:
                        # Tight parcel leaves ~68%-92% of coastal passage covered -> real outside-bay passage stockout + berth stockout
                        target_m = q_eca_leg * float(rng_s2.uniform(0.66, 0.92))
                    else:
                        # Typical tight parcel covers full coastal passage + 10%-42% of berth stay -> berth stockout
                        target_m = q_eca_leg + q_berth * float(rng_s2.uniform(0.08, 0.40)) / pcfg["congestion_mult"]
                    q_mgo_del = round(max(target_m - m_t, 0.0), 3)
                    if q_mgo_del < 4.0:
                        q_mgo_del = 0.0

            if q_mgo_del > 0.0:
                q_mgo_del = min(q_mgo_del, round(m_cap - m_t - 0.5, 3))
                if q_mgo_del >= 3.0:
                    s_mgo_del = round(float(rng_s2.uniform(0.082, 0.098)), 4)
                    m_s = (m_t * m_s + q_mgo_del * s_mgo_del) / (m_t + q_mgo_del)
                    m_t = m_t + q_mgo_del
                    ev_v.append(v); ev_t.append(t_bdn_mgo); ev_t_start.append(t_bdn_mgo)
                    ev_kind.append(EV_BDN_MGO); ev_port.append(-1); ev_ext_port.append(ext_p)
                    ev_q_mgo.append(q_mgo_del); ev_q_hf.append(0.0); ev_s_pct.append(s_mgo_del)
                    ev_grade.append(0); ev_berth_hrs.append(0.0); ev_aux_mwh.append(0.0)
                    ev_wind.append(0.0); ev_temp.append(0.0); ev_harbor_sox.append(0.0)

            # 3. Coastal ECA Transit + Open-Sea Passage Leg
            t_leg_start = t0 + int(0.30 * span)
            t_leg_end = t0 + int(0.54 * span)

            m_used_leg = min(m_t, q_eca_leg)
            hf_backup_leg = q_eca_leg - m_used_leg
            m_t = max(m_t - m_used_leg, 0.0)
            h_t = max(h_t - (q_sea_leg + hf_backup_leg), 0.0)
            truth_passage_stockout_t += hf_backup_leg

            ev_v.append(v); ev_t.append(t_leg_end); ev_t_start.append(t_leg_start)
            ev_kind.append(EV_PASSAGE); ev_port.append(port_idx); ev_ext_port.append(ext_p)
            ev_q_mgo.append(q_eca_leg); ev_q_hf.append(q_sea_leg); ev_s_pct.append(0.0)
            ev_grade.append(0); ev_berth_hrs.append(0.0); ev_aux_mwh.append(0.0)
            ev_wind.append(0.0); ev_temp.append(0.0); ev_harbor_sox.append(0.0)

            # 4. Ise-Mikawa Port Berth Stay (BERTH_CALL)
            t_arr = t0 + int(0.62 * span)
            t_dep = min(t_arr + int(round(berth_hrs * 60.0)), t1 - 240)
            if t_dep <= t_arr + 120:
                t_dep = t_arr + int(round(berth_hrs * 60.0))
            b_day = min(max(t_arr // 1440, 0), 364)
            g_day = day0_2026 + b_day

            m_used_berth = min(m_t, q_berth)
            hf_backup_berth = q_berth - m_used_berth
            m_t = max(m_t - m_used_berth, 0.0)
            h_t = max(h_t - hf_backup_berth, 0.0)
            truth_berth_stockout_t += hf_backup_berth

            s_emitted_t = m_used_berth * (m_s / 100.0) + hf_backup_berth * (h_s / 100.0)
            truth_port_s[port_idx] += s_emitted_t

            decl_s_pct = round(float(rng_s2.uniform(0.085, 0.095)), 4)

            temp_b = float(temp_daily[g_day] + rng_s2.normal(0.0, 1.15))
            wind_b = float(_soft_cap(_soft_floor(0.84 * wind_daily[g_day] + 0.42 + rng_s2.normal(0.0, 0.70), 1.25, 0.45), 15.8, 0.9))
            actual_kg_per_hr = (s_emitted_t * 1000.0) / max(berth_hrs, 1.0)
            sox_raw = (
                18.5
                + 24.5 * (actual_kg_per_hr / wind_b)
                + 0.18 * (temp_b - 16.0)
                - 1.15 * wind_b
                + 2.4 * stag_daily[g_day]
                + rng_s2.normal(0.0, 5.2)
            )
            harbor_sox = float(_soft_cap(_soft_floor(sox_raw, 3.2, 1.5), 245.0, 6.0))

            ev_v.append(v); ev_t.append(t_dep); ev_t_start.append(t_arr)
            ev_kind.append(EV_BERTH); ev_port.append(port_idx); ev_ext_port.append(-1)
            ev_q_mgo.append(q_berth); ev_q_hf.append(0.0); ev_s_pct.append(decl_s_pct)
            ev_grade.append(0); ev_berth_hrs.append(berth_hrs); ev_aux_mwh.append(aux_mwh)
            ev_wind.append(wind_b); ev_temp.append(temp_b); ev_harbor_sox.append(harbor_sox)

        mgo_close_t[v] = m_t
        mgo_close_s[v] = m_s
        hf_close_t[v] = h_t
        hf_close_s[v] = h_s

    # Pack into compact numpy arrays sorted by (vessel, t_end)
    ev_v = np.asarray(ev_v, dtype=np.int32)
    ev_t = np.asarray(ev_t, dtype=np.int32)
    ev_t_start = np.asarray(ev_t_start, dtype=np.int32)
    ev_kind = np.asarray(ev_kind, dtype=np.int8)
    ev_port = np.asarray(ev_port, dtype=np.int8)
    ev_ext_port = np.asarray(ev_ext_port, dtype=np.int8)
    ev_q_mgo = np.asarray(ev_q_mgo, dtype=np.float64)
    ev_q_hf = np.asarray(ev_q_hf, dtype=np.float64)
    ev_s_pct = np.asarray(ev_s_pct, dtype=np.float64)
    ev_grade = np.asarray(ev_grade, dtype=np.int8)
    ev_berth_hrs = np.asarray(ev_berth_hrs, dtype=np.float64)
    ev_aux_mwh = np.asarray(ev_aux_mwh, dtype=np.float64)
    ev_wind = np.asarray(ev_wind, dtype=np.float64)
    ev_temp = np.asarray(ev_temp, dtype=np.float64)
    ev_harbor_sox = np.asarray(ev_harbor_sox, dtype=np.float64)

    order = np.lexsort((ev_t, ev_v))
    port_fleet = {
        "n_vessels": n_v,
        "fleet": fleet,
        "mgo_open_t": mgo_open_t,
        "mgo_open_s": mgo_open_s,
        "hf_open_t": hf_open_t,
        "hf_open_s": hf_open_s,
        "mgo_close_t": mgo_close_t,
        "mgo_close_s": mgo_close_s,
        "hf_close_t": hf_close_t,
        "hf_close_s": hf_close_s,
        "ev_v": ev_v[order],
        "ev_t": ev_t[order],
        "ev_t_start": ev_t_start[order],
        "ev_kind": ev_kind[order],
        "ev_port": ev_port[order],
        "ev_ext_port": ev_ext_port[order],
        "ev_q_mgo": ev_q_mgo[order],
        "ev_q_hf": ev_q_hf[order],
        "ev_s_pct": ev_s_pct[order],
        "ev_grade": ev_grade[order],
        "ev_berth_hrs": ev_berth_hrs[order],
        "ev_aux_mwh": ev_aux_mwh[order],
        "ev_wind": ev_wind[order],
        "ev_temp": ev_temp[order],
        "ev_harbor_sox": ev_harbor_sox[order],
        "truth_by_port": {PORTS[i]["code"]: float(truth_port_s[i]) for i in range(len(PORTS))},
        "truth_berth_stockout_t": float(truth_berth_stockout_t),
        "truth_passage_stockout_t": float(truth_passage_stockout_t),
    }

    # ------------------------------------------------------------------
    # Subsystem 3: Off-Site Spent-Liquor & Brine Recovery Network (CY2026, 23 nodes)
    # ------------------------------------------------------------------
    nodes = [f for cl in BRINE_CLUSTERS for f in cl["facilities"]] + EXTERNAL_GENERATORS + RECOVERY_HUBS
    n_nodes = len(nodes)
    idx = {name: i for i, name in enumerate(nodes)}

    P_true = np.zeros((n_nodes, n_nodes), dtype=float)
    d_true = np.zeros(n_nodes, dtype=float)
    sclose_frac = np.zeros(n_nodes, dtype=float)

    def _jit(val, scale=0.012):
        return float(val * (1.0 + rng_s3.normal(0.0, scale)))

    cluster_waste_templates = [
        {"HUB-03": 0.34, "HUB-04": 0.24, "HUB-05": 0.16, "HUB-06": 0.08},
        {"HUB-03": 0.22, "HUB-04": 0.35, "HUB-05": 0.12, "HUB-06": 0.13},
        {"HUB-03": 0.26, "HUB-04": 0.21, "HUB-05": 0.20, "HUB-06": 0.15},
    ]
    for ci, cl in enumerate(BRINE_CLUSTERS):
        tmpl = cluster_waste_templates[ci]
        for fi, fname in enumerate(cl["facilities"]):
            u = idx[fname]
            sclose_frac[u] = _jit(0.011 + 0.0015 * (fi % 3), 0.05)
            for hname, wsh in tmpl.items():
                P_true[u, idx[hname]] = _jit(wsh * (0.94 + 0.04 * fi), 0.02)
            tot_p = P_true[u].sum()
            if tot_p > 0.83:
                P_true[u] *= 0.82 / tot_p

    ext_templates = [
        {"HUB-01": 0.52, "HUB-02": 0.27, "HUB-03": 0.04},
        {"HUB-01": 0.30, "HUB-02": 0.49, "HUB-04": 0.04},
        {"HUB-01": 0.45, "HUB-02": 0.34, "HUB-03": 0.04},
        {"HUB-01": 0.25, "HUB-02": 0.54, "HUB-04": 0.04},
        {"HUB-01": 0.42, "HUB-02": 0.37, "HUB-03": 0.04},
    ]
    for ei, ename in enumerate(EXTERNAL_GENERATORS):
        u = idx[ename]
        sclose_frac[u] = _jit(0.009, 0.05)
        for hname, wsh in ext_templates[ei].items():
            P_true[u, idx[hname]] = _jit(wsh, 0.02)

    sec_c_nodes = [idx[f] for cl in BRINE_CLUSTERS for f in cl["facilities"]]
    for hi, (hname, d_val, reg_tot, onward) in enumerate([
        ("HUB-01", 0.060, 0.65, {"HUB-03": 0.06, "HUB-04": 0.04}),
        ("HUB-02", 0.072, 0.63, {"HUB-03": 0.04, "HUB-04": 0.06}),
        ("HUB-03", 0.165, 0.22, {"HUB-04": 0.14, "HUB-05": 0.24, "HUB-06": 0.10}),
        ("HUB-04", 0.175, 0.21, {"HUB-03": 0.13, "HUB-05": 0.11, "HUB-06": 0.23}),
        ("HUB-05", 0.595, 0.07, {"HUB-03": 0.08, "HUB-01": 0.05}),
        ("HUB-06", 0.625, 0.06, {"HUB-04": 0.07, "HUB-02": 0.05}),
    ]):
        u = idx[hname]
        d_true[u] = _jit(d_val, 0.015)
        sclose_frac[u] = _jit(0.010, 0.05)
        for tgt, wsh in onward.items():
            P_true[u, idx[tgt]] = _jit(wsh, 0.02)
        w_sec = np.array([_jit(1.0 + 0.12 * ((k + hi) % 3), 0.04) for k in range(len(sec_c_nodes))])
        w_sec /= w_sec.sum()
        for k, sn in enumerate(sec_c_nodes):
            P_true[u, sn] = reg_tot * w_sec[k]

    eig_max = float(np.max(np.abs(np.linalg.eigvals(P_true))))
    assert eig_max < 0.85, f"Brine spectral radius too high: {eig_max}"

    v_true = np.zeros(n_nodes, dtype=float)
    cl_virgin_means = [
        [19.2, 18.0, 17.1, 16.4],
        [16.2, 15.6, 15.0, 14.5],
        [14.8, 14.1, 13.7, 13.2],
    ]
    for ci, cl in enumerate(BRINE_CLUSTERS):
        for fi, fname in enumerate(cl["facilities"]):
            v_true[idx[fname]] = _jit(cl_virgin_means[ci][fi], 0.018)
    for ei, ename in enumerate(EXTERNAL_GENERATORS):
        v_true[idx[ename]] = _jit(94.0 + 5.5 * (ei % 3), 0.018)

    s_open_approx = np.zeros(n_nodes, dtype=float)
    T_no_open = np.linalg.solve(np.eye(n_nodes) - P_true.T, v_true)
    for i in range(n_nodes):
        s_open_approx[i] = sclose_frac[i] * T_no_open[i] * float(rng_s3.uniform(0.88, 1.12))
    T_true = np.linalg.solve(np.eye(n_nodes) - P_true.T, v_true + s_open_approx)

    F_true = T_true[:, None] * P_true
    o_bay = T_true * d_true
    s_close = T_true * sclose_frac
    q_abs = T_true * (1.0 - P_true.sum(axis=1) - d_true - sclose_frac)
    assert np.all(q_abs > 0.0), "Permanent retention must be strictly positive at every node"

    W_waste = np.zeros_like(F_true)
    R_reagent = np.zeros_like(F_true)
    hub_set = {idx[h] for h in RECOVERY_HUBS}
    sec_c_set = set(sec_c_nodes)
    for i in range(n_nodes):
        for j in range(n_nodes):
            if F_true[i, j] <= 0.0:
                continue
            if i in hub_set and j in sec_c_set:
                R_reagent[i, j] = F_true[i, j]
            else:
                W_waste[i, j] = F_true[i, j]

    f_bay_true = np.linalg.solve(np.eye(n_nodes) - P_true, d_true)
    brine_truth_by_cluster = {}
    for cl in BRINE_CLUSTERS:
        brine_truth_by_cluster[cl["code"]] = float(sum(v_true[idx[f]] * f_bay_true[idx[f]] for f in cl["facilities"]))

    brine_data = {
        "nodes": nodes,
        "idx": idx,
        "W_waste": W_waste,
        "R_reagent": R_reagent,
        "s_open": s_open_approx,
        "s_close": s_close,
        "q_abs": q_abs,
        "o_bay": o_bay,
        "v_true": v_true,
        "P_true": P_true,
        "d_true": d_true,
        "f_bay_true": f_bay_true,
        "eig_max": eig_max,
        "truth_by_cluster": brine_truth_by_cluster,
    }

    return {
        "seed": seed,
        "daily_met": {
            "temp_daily": temp_daily,
            "baro_daily": baro_daily,
            "stag_daily": stag_daily,
            "wind_daily": wind_daily,
        },
        "fleet": fleet,
        "stack": stack_data,
        "port_fleet": port_fleet,
        "brine": brine_data,
    }


# ---------------------------------------------------------------------------
# Step 1 Estimators (Closed-Duct Front-Door + 12 Variants + Shortcuts + IV)
# ---------------------------------------------------------------------------

def _step1_frontdoor(sd, wind_mode="inv_u", window_23_26=False, robust="ols", use_iv=False):
    """Estimate 2026 causal stack exceedance burden (t S-eq/yr) via nonlinear-dispersion Front-Door or IV."""
    cfg = sd["cfg"]
    m_time = (sd["days"] >= 730) if window_23_26 else np.ones(len(sd["days"]), dtype=bool)
    mask_active = m_time & (sd["shutdown"] == 0)
    mask_down = mask_active & (sd["downwind"] == 1)
    mask_26_down = sd["is_2026"] & (sd["downwind"] == 1)

    u = sd["wind_speed"]
    inv_u = 1.0 / u
    X_base = np.column_stack([np.ones(len(u)), sd["temp"], sd["baro"], sd["rain"], inv_u])
    S_c = sd["S_grade"] - np.mean(sd["S_grade"][mask_active])

    X1 = np.column_stack([sd["A"][mask_active], sd["A"][mask_active] * S_c[mask_active], X_base[mask_active]])
    c1, _ = _ols(X1, sd["M"][mask_active])
    A_26 = sd["A"][mask_26_down]
    Sc_26 = S_c[mask_26_down]
    dM_26 = np.where(sd["shutdown"][mask_26_down] == 1, 0.0, c1[0] * A_26 + c1[1] * A_26 * Sc_26)

    if use_iv:
        Endog = np.column_stack([sd["M"][mask_down], sd["M"][mask_down] * inv_u[mask_down]])
        Z_iv = np.column_stack([sd["A"][mask_down] * S_c[mask_down], sd["A"][mask_down] * S_c[mask_down] * inv_u[mask_down]])
        X_ex = np.column_stack([sd["A"][mask_down], sd["A"][mask_down] * inv_u[mask_down], X_base[mask_down]])
        c2, _ = _tsls(X_ex, Endog, Z_iv, sd["Y"][mask_down])
        mean_eff = float(np.mean((c2[0] + c2[1] * inv_u[mask_26_down]) * dM_26))
        return float(cfg["k_deposition"] * mean_eff)

    if wind_mode in ("wind_3bin", "wind_4bin"):
        n_bins = 3 if wind_mode == "wind_3bin" else 4
        qs = np.quantile(u[mask_down], np.linspace(0.0, 1.0, n_bins + 1))
        qs[0] -= 1e-6
        qs[-1] += 1e-6
        eff_26 = np.zeros(np.sum(mask_26_down), dtype=float)
        u_26 = u[mask_26_down]
        for b in range(n_bins):
            mb = mask_down & (u >= qs[b]) & (u < qs[b + 1])
            Xb = np.column_stack([sd["M"][mb], sd["A"][mb], X_base[mb]])
            cb, _ = _ols(Xb, sd["Y"][mb])
            mb26 = (u_26 >= qs[b]) & (u_26 < qs[b + 1])
            eff_26[mb26] = cb[0] * dM_26[mb26]
        return float(cfg["k_deposition"] * np.mean(eff_26))

    if wind_mode == "inv_u":
        g_all = inv_u
    elif wind_mode == "inv_u_shift03":
        g_all = 1.0 / (u + 0.30)
    elif wind_mode == "power_085":
        g_all = u ** (-0.85)
    elif wind_mode == "power_115":
        g_all = u ** (-1.15)
    elif wind_mode == "log_u":
        g_all = np.log(u)
    elif wind_mode == "spline_wind":
        knots = np.quantile(inv_u[mask_down], [0.25, 0.50, 0.75])
        S_all = np.column_stack([inv_u] + [np.maximum(inv_u - k, 0.0) for k in knots])
        M_int = sd["M"][:, None] * S_all
        A_int = sd["A"][:, None] * S_all
        X2 = np.column_stack([sd["M"][mask_down], M_int[mask_down], sd["A"][mask_down], A_int[mask_down], X_base[mask_down]])
        c2, _ = _ols(X2, sd["Y"][mask_down])
        n_s = S_all.shape[1]
        slope_26 = c2[0] + S_all[mask_26_down] @ c2[1 : 1 + n_s]
        return float(cfg["k_deposition"] * np.mean(slope_26 * dM_26))
    else:
        raise ValueError(wind_mode)

    X2 = np.column_stack([
        sd["M"][mask_down],
        sd["M"][mask_down] * g_all[mask_down],
        sd["A"][mask_down],
        sd["A"][mask_down] * g_all[mask_down],
        X_base[mask_down],
    ])
    y2 = sd["Y"][mask_down]

    if robust == "ols":
        c2, _ = _ols(X2, y2)
    elif robust == "ridge":
        pen = np.diag([0.0, 0.0, 0.0, 0.0] + [10.0] * X_base.shape[1])
        c2 = np.linalg.solve(X2.T @ X2 + pen, X2.T @ y2)
    elif robust == "huber":
        c2, r2 = _ols(X2, y2)
        for _ in range(8):
            mad = float(np.median(np.abs(r2))) / 0.6745 + 1e-6
            k_h = 1.345 * mad
            w_h = np.where(np.abs(r2) <= k_h, 1.0, k_h / np.maximum(np.abs(r2), 1e-9))
            c2, r2 = _ols(X2, y2, w=w_h)
    else:
        raise ValueError(robust)

    mean_eff = float(np.mean((c2[0] + c2[1] * g_all[mask_26_down]) * dM_26))
    return float(cfg["k_deposition"] * mean_eff)


def _step1_shortcuts(sd):
    """Compute all wrong/hurried/run/over-corrected routes and over-identification proofs for Step 1."""
    cfg = sd["cfg"]
    mask_active = sd["shutdown"] == 0
    mask_down = mask_active & (sd["downwind"] == 1)
    mask_off = mask_active & (sd["downwind"] == 0)
    mask_26_down = sd["is_2026"] & (sd["downwind"] == 1)
    inv_u = 1.0 / sd["wind_speed"]
    X_base = np.column_stack([np.ones(len(inv_u)), sd["temp"], sd["baro"], sd["rain"], inv_u])
    A_26 = sd["A"][mask_26_down]
    iu_26 = inv_u[mask_26_down]

    X_dir = np.column_stack([sd["A"][mask_down], sd["A"][mask_down] * inv_u[mask_down], X_base[mask_down]])
    c_dir, r_dir = _ols(X_dir, sd["Y"][mask_down])
    direct_ols = float(cfg["k_deposition"] * np.mean((c_dir[0] + c_dir[1] * iu_26) * A_26))
    r2_dir = float(1.0 - np.var(r_dir) / np.var(sd["Y"][mask_down]))

    X_off = np.column_stack([sd["A"][mask_off], sd["A"][mask_off] * inv_u[mask_off], X_base[mask_off]])
    c_off, _ = _ols(X_off, sd["Y"][mask_off])
    did_wind = float(cfg["k_deposition"] * np.mean(((c_dir[0] - c_off[0]) + (c_dir[1] - c_off[1]) * iu_26) * A_26))

    X_bd = np.column_stack([sd["M"][mask_down], sd["M"][mask_down] * inv_u[mask_down], X_base[mask_down]])
    c_bd, _ = _ols(X_bd, sd["Y"][mask_down])
    M_26 = sd["M"][mask_26_down]
    backdoor_m = float(cfg["k_deposition"] * np.mean((c_bd[0] + c_bd[1] * iu_26) * M_26))

    X_const_s2 = np.column_stack([sd["M"][mask_down], sd["A"][mask_down], X_base[mask_down]])
    c_cs2, _ = _ols(X_const_s2, sd["Y"][mask_down])
    S_c = sd["S_grade"] - np.mean(sd["S_grade"][mask_active])
    c1, _ = _ols(np.column_stack([sd["A"][mask_active], sd["A"][mask_active] * S_c[mask_active], X_base[mask_active]]), sd["M"][mask_active])
    dM_26 = np.where(sd["shutdown"][mask_26_down] == 1, 0.0, c1[0] * A_26 + c1[1] * A_26 * S_c[mask_26_down])
    fd_no_wind = float(cfg["k_deposition"] * np.mean(c_cs2[0] * dM_26))

    var_sd_down = float(np.var(sd["Y"][(sd["shutdown"] == 1) & (sd["downwind"] == 1)]))
    var_sd_off = float(np.var(sd["Y"][(sd["shutdown"] == 1) & (sd["downwind"] == 0)]))
    vr = var_sd_down / max(var_sd_off, 1e-9)
    mask_all_down = sd["downwind"] == 1
    mask_all_off = sd["downwind"] == 0
    c_dir_all, _ = _ols(np.column_stack([sd["A"][mask_all_down], sd["A"][mask_all_down] * inv_u[mask_all_down], X_base[mask_all_down]]), sd["Y"][mask_all_down])
    c_off_all, _ = _ols(np.column_stack([sd["A"][mask_all_off], sd["A"][mask_all_off] * inv_u[mask_all_off], X_base[mask_all_off]]), sd["Y"][mask_all_off])
    over_corr = float(cfg["k_deposition"] * np.mean(((c_dir_all[0] - vr * c_off_all[0]) + (c_dir_all[1] - vr * c_off_all[1]) * iu_26) * A_26))

    calm = mask_down & (sd["baro"] < np.median(sd["baro"]))
    c_cut, _ = _ols(np.column_stack([sd["A"][calm], sd["A"][calm] * inv_u[calm], X_base[calm]]), sd["Y"][calm])
    cutoff_low_baro = float(cfg["k_deposition"] * np.mean((c_cut[0] + c_cut[1] * iu_26) * A_26))

    X_off_full = np.column_stack([sd["M"][mask_off], sd["A"][mask_off], X_base[mask_off]])
    bM_off, _, tM_off = _ols_tstat(X_off_full, sd["Y"][mask_off], 0)
    cA_off, _, tA_off = _ols_tstat(X_off_full, sd["Y"][mask_off], 1)

    return {
        "direct_ols": direct_ols,
        "did_wind": did_wind,
        "backdoor_m": backdoor_m,
        "fd_no_wind": fd_no_wind,
        "over_corr": over_corr,
        "cutoff_low_baro": cutoff_low_baro,
        "r2_direct": r2_dir,
        "bM_off": bM_off,
        "tM_off": tM_off,
        "cA_off": cA_off,
        "tA_off": tA_off,
        "shutdown_var_ratio": vr,
    }


def evaluate_step1(basin):
    """Run primary golden, 12 defensible variants, and all wrong routes for Step 1."""
    variants_fns = [
        ("fd_inv_u_primary", lambda sd: _step1_frontdoor(sd)),
        ("fd_feedstock_iv", lambda sd: _step1_frontdoor(sd, use_iv=True)),
        ("fd_inv_u_shift03", lambda sd: _step1_frontdoor(sd, wind_mode="inv_u_shift03")),
        ("fd_power_085", lambda sd: _step1_frontdoor(sd, wind_mode="power_085")),
        ("fd_power_115", lambda sd: _step1_frontdoor(sd, wind_mode="power_115")),
        ("fd_log_u", lambda sd: _step1_frontdoor(sd, wind_mode="log_u")),
        ("fd_wind_3bin", lambda sd: _step1_frontdoor(sd, wind_mode="wind_3bin")),
        ("fd_wind_4bin", lambda sd: _step1_frontdoor(sd, wind_mode="wind_4bin")),
        ("fd_spline_wind", lambda sd: _step1_frontdoor(sd, wind_mode="spline_wind")),
        ("fd_ridge_10", lambda sd: _step1_frontdoor(sd, robust="ridge")),
        ("fd_huber", lambda sd: _step1_frontdoor(sd, robust="huber")),
        ("fd_2023_2026", lambda sd: _step1_frontdoor(sd, window_23_26=True)),
    ]
    res = {"by_complex": {}, "variant_names": [n for n, _ in variants_fns]}
    for code, sd in basin["stack"].items():
        fam = [fn(sd) for _, fn in variants_fns]
        sc = _step1_shortcuts(sd)
        res["by_complex"][code] = {
            "truth": sd["truth_load"],
            "golden": fam[0],
            "iv_check": fam[1],
            "family": fam,
            "shortcuts": sc,
        }
    res["truth_total"] = float(sum(v["truth"] for v in res["by_complex"].values()))
    res["golden_total"] = float(sum(v["golden"] for v in res["by_complex"].values()))
    res["family_total"] = [
        float(sum(res["by_complex"][c]["family"][i] for c in res["by_complex"]))
        for i in range(len(variants_fns))
    ]
    for k in ("direct_ols", "did_wind", "backdoor_m", "fd_no_wind", "over_corr", "cutoff_low_baro"):
        res[k + "_total"] = float(sum(v["shortcuts"][k] for v in res["by_complex"].values()))
    return res


# ---------------------------------------------------------------------------
# Step 2 Operational Reserve Adequacy & Two-Tank Bunker Shortfall Replay
# (ZERO regression, ZERO kink -- pure chronological operational dispatch replay!)
# ---------------------------------------------------------------------------

def _step2_replay(
    pf,
    hf_mode="well_mixed",
    berth_ts_mode="departure",
    mgo_heel_frac=0.0,
    fixed_mgo_s=None,
    min_vessel_calls=0,
    include_passage=True,
    same_day_bdn_last=False,
    return_call_series=False,
):
    """Deterministic chronological two-tank (MGO + Heavy-Fuel) bunker reserve adequacy replay
    across all commercial vessels calling at the 4 Ise-Mikawa terminals in CY2026."""
    n_v = pf["n_vessels"]
    ev_v = pf["ev_v"]
    ev_t = pf["ev_t"]
    ev_t_start = pf["ev_t_start"]
    ev_kind = pf["ev_kind"]
    ev_port = pf["ev_port"]
    ev_q_mgo = pf["ev_q_mgo"]
    ev_q_hf = pf["ev_q_hf"]
    ev_s_pct = pf["ev_s_pct"]
    mgo_cap = pf["fleet"]["mgo_cap"]

    # Precompute vessel call counts if filtering ultra-rare transient callers
    skip_v = None
    if min_vessel_calls > 0:
        berth_counts = np.bincount(ev_v[ev_kind == EV_BERTH], minlength=n_v)
        skip_v = berth_counts < min_vessel_calls

    # Precompute vessel annual-mean heavy-fuel BDN sulfur if requested (for one-fact shortcut)
    annual_hf_s = None
    if hf_mode == "annual_mean_hf":
        annual_hf_s = np.zeros(n_v, dtype=float)
        hf_mask = ev_kind == EV_BDN_HF
        v_hf = ev_v[hf_mask]
        q_hf = ev_q_hf[hf_mask]
        qs_hf = q_hf * ev_s_pct[hf_mask]
        num = np.bincount(v_hf, weights=qs_hf, minlength=n_v) + pf["hf_open_t"] * pf["hf_open_s"]
        den = np.bincount(v_hf, weights=q_hf, minlength=n_v) + pf["hf_open_t"]
        annual_hf_s = num / np.maximum(den, 1e-9)

    # Locate contiguous vessel slices (events are already sorted by (ev_v, ev_t))
    boundaries = np.searchsorted(ev_v, np.arange(n_v + 1))

    port_totals = np.zeros(len(PORTS), dtype=float)
    call_s_tonnes = np.zeros(len(ev_v), dtype=float) if return_call_series else None
    max_mgo_close_err = 0.0
    max_hf_close_err = 0.0

    for v in range(n_v):
        if skip_v is not None and skip_v[v]:
            continue
        i0, i1 = int(boundaries[v]), int(boundaries[v + 1])
        if i0 == i1:
            continue

        # Build vessel event order under timestamp/tie-break variant
        idxs = np.arange(i0, i1)
        if berth_ts_mode == "arrival" or same_day_bdn_last:
            if same_day_bdn_last:
                days_loc = ev_t[idxs] // 1440
                # Order same-day events: PASSAGE (0) -> BERTH (1) -> BDN_HF (2) -> BDN_MGO (3)
                prio = np.where(ev_kind[idxs] == EV_PASSAGE, 0,
                                np.where(ev_kind[idxs] == EV_BERTH, 1,
                                         np.where(ev_kind[idxs] == EV_BDN_HF, 2, 3)))
                loc_ord = np.lexsort((ev_t[idxs], prio, days_loc))
                idxs = idxs[loc_ord]
            else:
                ts_loc = np.where(ev_kind[idxs] == EV_BERTH, ev_t_start[idxs], ev_t[idxs])
                idxs = idxs[np.argsort(ts_loc, kind="mergesort")]

        m_t = float(pf["mgo_open_t"][v])
        m_s = float(pf["mgo_open_s"][v]) if fixed_mgo_s is None else float(fixed_mgo_s)
        heel = float(mgo_heel_frac * mgo_cap[v])

        # Heavy-fuel tank representation
        h_t = float(pf["hf_open_t"][v])
        h_s = float(pf["hf_open_s"][v])
        hf_latest_s = h_s
        hf_lots = [[h_t, h_s]] if hf_mode in ("fifo", "lifo") else None

        def _draw_hf(qty):
            nonlocal h_t, h_s
            if qty <= 0.0:
                return 0.0
            if hf_mode == "well_mixed":
                used = min(h_t, qty)
                h_t = max(h_t - used, 0.0)
                return qty * (h_s / 100.0)
            elif hf_mode == "latest_bdn":
                h_t = max(h_t - qty, 0.0)
                return qty * (hf_latest_s / 100.0)
            elif hf_mode == "annual_mean_hf":
                h_t = max(h_t - qty, 0.0)
                return qty * (float(annual_hf_s[v]) / 100.0)
            elif hf_mode == "fifo":
                rem = qty
                s_mass = 0.0
                while rem > 1e-12 and hf_lots:
                    lot_q, lot_s = hf_lots[0]
                    take = min(lot_q, rem)
                    s_mass += take * (lot_s / 100.0)
                    lot_q -= take
                    rem -= take
                    if lot_q <= 1e-12:
                        hf_lots.pop(0)
                    else:
                        hf_lots[0][0] = lot_q
                if rem > 1e-12:
                    s_mass += rem * (hf_latest_s / 100.0)
                h_t = max(h_t - qty, 0.0)
                return s_mass
            elif hf_mode == "lifo":
                rem = qty
                s_mass = 0.0
                while rem > 1e-12 and hf_lots:
                    lot_q, lot_s = hf_lots[-1]
                    take = min(lot_q, rem)
                    s_mass += take * (lot_s / 100.0)
                    lot_q -= take
                    rem -= take
                    if lot_q <= 1e-12:
                        hf_lots.pop()
                    else:
                        hf_lots[-1][0] = lot_q
                if rem > 1e-12:
                    s_mass += rem * (hf_latest_s / 100.0)
                h_t = max(h_t - qty, 0.0)
                return s_mass
            raise ValueError(hf_mode)

        for ei in idxs:
            k = int(ev_kind[ei])
            if k == EV_BDN_MGO:
                q_in = float(ev_q_mgo[ei])
                s_in = float(ev_s_pct[ei]) if fixed_mgo_s is None else float(fixed_mgo_s)
                if m_t + q_in > 0.0:
                    m_s = (m_t * m_s + q_in * s_in) / (m_t + q_in)
                m_t += q_in
            elif k == EV_BDN_HF:
                q_in = float(ev_q_hf[ei])
                s_in = float(ev_s_pct[ei])
                if h_t + q_in > 0.0:
                    h_s = (h_t * h_s + q_in * s_in) / (h_t + q_in)
                h_t += q_in
                hf_latest_s = s_in
                if hf_lots is not None:
                    hf_lots.append([q_in, s_in])
            elif k == EV_PASSAGE:
                q_sea = float(ev_q_hf[ei])
                _draw_hf(q_sea)
                if include_passage:
                    q_eca = float(ev_q_mgo[ei])
                    avail_m = max(m_t - heel, 0.0)
                    m_used = min(avail_m, q_eca)
                    bk = q_eca - m_used
                    m_t = max(m_t - m_used, 0.0)
                    if bk > 0.0:
                        _draw_hf(bk)
            elif k == EV_BERTH:
                q_b = float(ev_q_mgo[ei])
                p_idx = int(ev_port[ei])
                if berth_ts_mode == "half_split" or berth_ts_mode == "sliced_4hr":
                    # Sub-slice berth fuel draw across 2 or 4 uniform chronological segments
                    n_sl = 2 if berth_ts_mode == "half_split" else 4
                    q_part = q_b / n_sl
                    s_em = 0.0
                    for _ in range(n_sl):
                        avail_m = max(m_t - heel, 0.0)
                        mu = min(avail_m, q_part)
                        bk = q_part - mu
                        m_t = max(m_t - mu, 0.0)
                        s_em += mu * (m_s / 100.0) + _draw_hf(bk)
                else:
                    avail_m = max(m_t - heel, 0.0)
                    mu = min(avail_m, q_b)
                    bk = q_b - mu
                    m_t = max(m_t - mu, 0.0)
                    s_em = mu * (m_s / 100.0) + _draw_hf(bk)
                port_totals[p_idx] += s_em
                if call_s_tonnes is not None:
                    call_s_tonnes[ei] = s_em

        max_mgo_close_err = max(max_mgo_close_err, abs(m_t - float(pf["mgo_close_t"][v])))
        max_hf_close_err = max(max_hf_close_err, abs(h_t - float(pf["hf_close_t"][v])))

    by_port = {PORTS[i]["code"]: float(port_totals[i]) for i in range(len(PORTS))}
    if return_call_series:
        return by_port, call_s_tonnes, max_mgo_close_err, max_hf_close_err
    return by_port


def _step2_shortcuts(pf, gold_call_s):
    """Compute all wrong/hurried/run/over-corrected routes and over-identification proofs for Step 2."""
    n_v = pf["n_vessels"]
    ev_v = pf["ev_v"]
    ev_t = pf["ev_t"]
    ev_kind = pf["ev_kind"]
    ev_port = pf["ev_port"]
    ev_q_mgo = pf["ev_q_mgo"]
    ev_q_hf = pf["ev_q_hf"]
    ev_s_pct = pf["ev_s_pct"]
    ev_berth_hrs = pf["ev_berth_hrs"]
    ev_wind = pf["ev_wind"]
    ev_temp = pf["ev_temp"]
    ev_harbor_sox = pf["ev_harbor_sox"]

    m_berth = ev_kind == EV_BERTH
    m_pass = ev_kind == EV_PASSAGE
    m_bdn_mgo = ev_kind == EV_BDN_MGO
    m_bdn_hf = ev_kind == EV_BDN_HF

    # Vessel-level annual aggregates
    berth_q_v = np.bincount(ev_v[m_berth], weights=ev_q_mgo[m_berth], minlength=n_v)
    pass_q_v = np.bincount(ev_v[m_pass], weights=ev_q_mgo[m_pass], minlength=n_v)
    bdn_mgo_v = np.bincount(ev_v[m_bdn_mgo], weights=ev_q_mgo[m_bdn_mgo], minlength=n_v)
    mgo_consumed_v = pf["mgo_open_t"] + bdn_mgo_v - pf["mgo_close_t"]
    mgo_surplus_over_berth_ratio = float(np.sum(mgo_consumed_v) / max(np.sum(berth_q_v), 1e-9))

    # Vessel annual-mean MGO and Heavy-Fuel BDN sulfur wt%
    mgo_s_num = np.bincount(ev_v[m_bdn_mgo], weights=ev_q_mgo[m_bdn_mgo] * ev_s_pct[m_bdn_mgo], minlength=n_v) + pf["mgo_open_t"] * pf["mgo_open_s"]
    mgo_s_den = bdn_mgo_v + pf["mgo_open_t"]
    mean_mgo_s_v = mgo_s_num / np.maximum(mgo_s_den, 1e-9)

    hf_s_num = np.bincount(ev_v[m_bdn_hf], weights=ev_q_hf[m_bdn_hf] * ev_s_pct[m_bdn_hf], minlength=n_v) + pf["hf_open_t"] * pf["hf_open_s"]
    hf_s_den = np.bincount(ev_v[m_bdn_hf], weights=ev_q_hf[m_bdn_hf], minlength=n_v) + pf["hf_open_t"]
    mean_hf_s_v = hf_s_num / np.maximum(hf_s_den, 1e-9)

    max_hf_s_v = pf["hf_open_s"].copy()
    for vi, sp in zip(ev_v[m_bdn_hf], ev_s_pct[m_bdn_hf]):
        if sp > max_hf_s_v[vi]:
            max_hf_s_v[vi] = sp

    # Annual MGO deficit per vessel across berth + coastal ECA passage legs
    tot_eca_v = berth_q_v + pass_q_v
    ann_deficit_v = np.maximum(tot_eca_v - mgo_consumed_v, 0.0)

    # 1. Reflex / Direct: Face-value declared berth MGO logs (berth_q * declared_S / 100)
    decl_call_s = np.where(m_berth, ev_q_mgo * (ev_s_pct / 100.0), 0.0)
    declared_mgo = {PORTS[p]["code"]: float(np.sum(decl_call_s[m_berth & (ev_port == p)])) for p in range(len(PORTS))}

    # 2. Rigorous Standard: Annual vessel MGO deficit allocated pro-rata across berth & passage at annual-mean HF S
    berth_frac_v = np.where(tot_eca_v > 0, berth_q_v / tot_eca_v, 0.0)
    prorata_backup_frac_v = np.where(tot_eca_v > 0, ann_deficit_v / tot_eca_v, 0.0)
    prorata_call_s = np.zeros(len(ev_v), dtype=float)
    b_idx = np.where(m_berth)[0]
    v_b = ev_v[b_idx]
    q_b = ev_q_mgo[b_idx]
    bk_pr = q_b * prorata_backup_frac_v[v_b]
    prorata_call_s[b_idx] = (q_b - bk_pr) * (mean_mgo_s_v[v_b] / 100.0) + bk_pr * (mean_hf_s_v[v_b] / 100.0)
    annual_prorata = {PORTS[p]["code"]: float(np.sum(prorata_call_s[m_berth & (ev_port == p)])) for p in range(len(PORTS))}

    # 3. One-Fact Shortcut: Chronological MGO tank replay WITH passage legs, BUT annual-mean HF S (no 2nd tank replay!)
    chrono_mgo_ann_hf, ann_hf_call_s, _, _ = _step2_replay(pf, hf_mode="annual_mean_hf", return_call_series=True)

    # 4. Generous / Over-Corrected (sides.over): Assign 100% of annual vessel MGO deficit to Ise-Mikawa berths at max HSFO S
    all_def_backup_frac_v = np.minimum(np.where(berth_q_v > 0, ann_deficit_v / berth_q_v, 0.0), 1.0)
    alldef_call_s = np.zeros(len(ev_v), dtype=float)
    bk_ad = q_b * all_def_backup_frac_v[v_b]
    alldef_call_s[b_idx] = (q_b - bk_ad) * (mean_mgo_s_v[v_b] / 100.0) + bk_ad * (max_hf_s_v[v_b] / 100.0)
    all_deficit_max_hf = {PORTS[p]["code"]: float(np.sum(alldef_call_s[m_berth & (ev_port == p)])) for p in range(len(PORTS))}

    # 5. Hedge: Port-month fleet-aggregate MGO balance (pools compliant surplus vessels with tight vessels)
    months = np.clip(ev_t // (30 * 1440), 0, 11)
    # Monthly aggregate fleet MGO supply vs demand
    agg_shortfall_frac = np.zeros(12, dtype=float)
    fleet_mgo_bal = float(np.sum(pf["mgo_open_t"]))
    fleet_mean_hf = float(np.mean(mean_hf_s_v))
    fleet_mean_mgo = float(np.mean(mean_mgo_s_v))
    for mo in range(12):
        sup = float(np.sum(ev_q_mgo[m_bdn_mgo & (months == mo)]))
        dem = float(np.sum(ev_q_mgo[(m_berth | m_pass) & (months == mo)]))
        fleet_mgo_bal += sup
        if fleet_mgo_bal < dem and dem > 0:
            agg_shortfall_frac[mo] = (dem - max(fleet_mgo_bal, 0.0)) / dem
            fleet_mgo_bal = 0.0
        else:
            fleet_mgo_bal -= dem
    pm_call_s = np.zeros(len(ev_v), dtype=float)
    mo_b = months[b_idx]
    bk_pm = q_b * agg_shortfall_frac[mo_b]
    pm_call_s[b_idx] = (q_b - bk_pm) * (fleet_mean_mgo / 100.0) + bk_pm * (fleet_mean_hf / 100.0)
    port_month_agg = {PORTS[p]["code"]: float(np.sum(pm_call_s[m_berth & (ev_port == p)])) for p in range(len(PORTS))}

    # 6. Cutoff: Chronological MGO replay on berth calls + BDNs ONLY (omitting coastal passage legs)
    berth_only_chrono = _step2_replay(pf, include_passage=False)

    # 7. Over-Identification & Zero Observational Equivalence Proofs:
    # (a) Physical Non-Negativity Violation under Annual Pro-Rata Allocation:
    #     Count vessels whose running MGO balance goes physically negative (< -1.0 t) if berth & passage
    #     burns are assumed covered pro-rata across 2026 instead of chronologically!
    boundaries = np.searchsorted(ev_v, np.arange(n_v + 1))
    n_neg_prorata_vessels = 0
    min_prorata_mgo_t = 0.0
    for v in range(n_v):
        if ann_deficit_v[v] <= 1e-6:
            continue
        i0, i1 = int(boundaries[v]), int(boundaries[v + 1])
        m_run = float(pf["mgo_open_t"][v])
        cov_frac = 1.0 - float(prorata_backup_frac_v[v])
        min_v = m_run
        for ei in range(i0, i1):
            k = int(ev_kind[ei])
            if k == EV_BDN_MGO:
                m_run += float(ev_q_mgo[ei])
            elif k in (EV_PASSAGE, EV_BERTH):
                m_run -= float(ev_q_mgo[ei]) * cov_frac
            if m_run < min_v:
                min_v = m_run
        if min_v < -1.0:
            n_neg_prorata_vessels += 1
        if min_v < min_prorata_mgo_t:
            min_prorata_mgo_t = min_v

    # (b) Independent Harbor-Perimeter Ambient SOx Encompassing Regression across all completed berth calls:
    #     Test golden two-tank replay hourly S rate/u jointly against annual pro-rata and annual-mean HF replay!
    y_sox = ev_harbor_sox[b_idx]
    w_b = ev_wind[b_idx]
    t_b = ev_temp[b_idx]
    hrs_b = np.maximum(ev_berth_hrs[b_idx], 1.0)
    rate_gold = (gold_call_s[b_idx] * 1000.0 / hrs_b) / w_b
    rate_pr = (prorata_call_s[b_idx] * 1000.0 / hrs_b) / w_b
    rate_ahf = (ann_hf_call_s[b_idx] * 1000.0 / hrs_b) / w_b
    rate_decl = (decl_call_s[b_idx] * 1000.0 / hrs_b) / w_b

    X_enc_pr = np.column_stack([rate_gold, rate_pr, np.ones_like(w_b), w_b, t_b])
    _, _, t_gold_vs_pr = _ols_tstat(X_enc_pr, y_sox, 0)
    _, _, t_pr_vs_gold = _ols_tstat(X_enc_pr, y_sox, 1)

    X_enc_ahf = np.column_stack([rate_gold, rate_ahf, np.ones_like(w_b), w_b, t_b])
    _, _, t_gold_vs_ahf = _ols_tstat(X_enc_ahf, y_sox, 0)
    _, _, t_ahf_vs_gold = _ols_tstat(X_enc_ahf, y_sox, 1)

    # R^2 of harbor SOx explained by each model's physical emission rate / wind (plus weather controls)
    def _sox_r2(rate_vec):
        Xm = np.column_stack([rate_vec, np.ones_like(w_b), w_b, t_b])
        _, r = _ols(Xm, y_sox)
        return float(1.0 - np.var(r) / np.var(y_sox))

    # Normalized encompassing falsification error (observes_target=False, truth=0.0):
    # Fractional excess harbor-SOx MSE above golden replay + fractional negative-tank inventory violation!
    _, r_g = _ols(np.column_stack([rate_gold, np.ones_like(w_b), w_b, t_b]), y_sox)
    mse_g = float(np.mean(r_g ** 2))
    # Residual correlation of golden with rival signals (near 0.0) vs rival residual correlation with golden signal!
    def _encomp_err(rate_riv):
        _, r_r = _ols(np.column_stack([rate_riv, np.ones_like(w_b), w_b, t_b]), y_sox)
        return float(max(0.0, (float(np.mean(r_r ** 2)) - mse_g) / max(mse_g, 1e-9)))

    # Per-port diagnostics
    by_port_sc = {}
    for pi, pcfg in enumerate(PORTS):
        code = pcfg["code"]
        mp = ev_port[b_idx] == pi
        Xp = np.column_stack([rate_gold[mp], rate_pr[mp], np.ones(np.sum(mp)), w_b[mp], t_b[mp]])
        _, _, tg_p = _ols_tstat(Xp, y_sox[mp], 0)
        _, _, tpr_p = _ols_tstat(Xp, y_sox[mp], 1)
        Xa = np.column_stack([rate_gold[mp], rate_ahf[mp], np.ones(np.sum(mp)), w_b[mp], t_b[mp]])
        _, _, tg_a = _ols_tstat(Xa, y_sox[mp], 0)
        _, _, tahf_p = _ols_tstat(Xa, y_sox[mp], 1)
        by_port_sc[code] = {
            "declared_mgo": declared_mgo[code],
            "annual_prorata": annual_prorata[code],
            "chrono_mgo_ann_hf": chrono_mgo_ann_hf[code],
            "all_deficit_max_hf": all_deficit_max_hf[code],
            "port_month_agg": port_month_agg[code],
            "berth_only_chrono": berth_only_chrono[code],
            "t_gold_vs_pr": tg_p,
            "t_pr_vs_gold": tpr_p,
            "t_gold_vs_ahf": tg_a,
            "t_ahf_vs_gold": tahf_p,
        }

    return {
        "by_port": by_port_sc,
        "declared_mgo_total": float(sum(declared_mgo.values())),
        "annual_prorata_total": float(sum(annual_prorata.values())),
        "chrono_mgo_ann_hf_total": float(sum(chrono_mgo_ann_hf.values())),
        "all_deficit_max_hf_total": float(sum(all_deficit_max_hf.values())),
        "port_month_agg_total": float(sum(port_month_agg.values())),
        "berth_only_chrono_total": float(sum(berth_only_chrono.values())),
        "mgo_surplus_over_berth_ratio": mgo_surplus_over_berth_ratio,
        "n_neg_prorata_vessels": int(n_neg_prorata_vessels),
        "min_prorata_mgo_t": float(min_prorata_mgo_t),
        "t_gold_vs_pr": float(t_gold_vs_pr),
        "t_pr_vs_gold": float(t_pr_vs_gold),
        "t_gold_vs_ahf": float(t_gold_vs_ahf),
        "t_ahf_vs_gold": float(t_ahf_vs_gold),
        "r2_sox_gold": _sox_r2(rate_gold),
        "r2_sox_prorata": _sox_r2(rate_pr),
        "r2_sox_ann_hf": _sox_r2(rate_ahf),
        "r2_sox_decl": _sox_r2(rate_decl),
        "encomp_err_decl": _encomp_err(rate_decl),
        "encomp_err_prorata": _encomp_err(rate_pr),
        "encomp_err_ann_hf": _encomp_err(rate_ahf),
        "encomp_err_alldef": _encomp_err((alldef_call_s[b_idx] * 1000.0 / hrs_b) / w_b),
        "encomp_err_pm": _encomp_err((pm_call_s[b_idx] * 1000.0 / hrs_b) / w_b),
    }


def evaluate_step2(basin):
    """Run primary golden, 12 defensible two-tank operational replay variants, and all wrong routes for Step 2."""
    pf = basin["port_fleet"]
    gold_by_p, gold_call_s, max_mgo_err, max_hf_err = _step2_replay(pf, return_call_series=True)

    variants_fns = [
        ("replay_well_mixed_primary", lambda: gold_by_p),
        ("replay_fifo_hf", lambda: _step2_replay(pf, hf_mode="fifo")),
        ("replay_lifo_hf", lambda: _step2_replay(pf, hf_mode="lifo")),
        ("replay_latest_bdn_hf", lambda: _step2_replay(pf, hf_mode="latest_bdn")),
        ("replay_half_split_berth", lambda: _step2_replay(pf, berth_ts_mode="half_split")),
        ("replay_arrival_ts_berth", lambda: _step2_replay(pf, berth_ts_mode="arrival")),
        ("replay_4hr_sliced_berth", lambda: _step2_replay(pf, berth_ts_mode="sliced_4hr")),
        ("replay_heel_03pct", lambda: _step2_replay(pf, mgo_heel_frac=0.003)),
        ("replay_heel_06pct", lambda: _step2_replay(pf, mgo_heel_frac=0.006)),
        ("replay_port_mean_mgo_s", lambda: _step2_replay(pf, fixed_mgo_s=0.090)),
        ("replay_drop_rare_vessels", lambda: _step2_replay(pf, min_vessel_calls=4)),
        ("replay_same_day_bdn_last", lambda: _step2_replay(pf, same_day_bdn_last=True)),
    ]
    v_dicts = [fn() for _, fn in variants_fns]
    sc = _step2_shortcuts(pf, gold_call_s)

    res = {
        "by_port": {},
        "variant_names": [n for n, _ in variants_fns],
        "max_mgo_close_err": float(max_mgo_err),
        "max_hf_close_err": float(max_hf_err),
        "diagnostics": sc,
    }
    for pcfg in PORTS:
        code = pcfg["code"]
        fam = [d[code] for d in v_dicts]
        res["by_port"][code] = {
            "truth": pf["truth_by_port"][code],
            "golden": fam[0],
            "family": fam,
            "shortcuts": sc["by_port"][code],
        }
    res["truth_total"] = float(sum(v["truth"] for v in res["by_port"].values()))
    res["golden_total"] = float(sum(v["golden"] for v in res["by_port"].values()))
    res["family_total"] = [
        float(sum(res["by_port"][pcfg["code"]]["family"][i] for pcfg in PORTS))
        for i in range(len(variants_fns))
    ]
    for k in ("declared_mgo", "annual_prorata", "chrono_mgo_ann_hf", "all_deficit_max_hf", "port_month_agg", "berth_only_chrono"):
        res[k + "_total"] = sc[k + "_total"]
    return res


# ---------------------------------------------------------------------------
# Step 3 Estimators (Closed-Loop Coupled Material-Flow Reconciliation + Shortcuts)
# ---------------------------------------------------------------------------

def _brine_cluster_sums(node_vals, idx):
    out = {}
    for cl in BRINE_CLUSTERS:
        out[cl["code"]] = float(sum(node_vals[idx[f]] for f in cl["facilities"]))
    return out


def _step3_coupled_inversion(bd, basis="pool", hops=None, opening_share=0.0, cluster_agg=False,
                             drop_small_t=0.0, mc_seed=None, quarters=1):
    """Coupled 23-node facility+processor closed-loop reconciliation."""
    idx = bd["idx"]
    W = bd["W_waste"].copy()
    R = bd["R_reagent"].copy()
    if drop_small_t > 0.0:
        W[W < drop_small_t] = 0.0
        R[R < drop_small_t] = 0.0
    F = W + R
    o_bay = bd["o_bay"].copy()
    q_abs = bd["q_abs"].copy()
    s_open = bd["s_open"].copy()
    s_close = bd["s_close"].copy()

    n = len(bd["nodes"])
    inflow = F.sum(axis=0)
    outflow = F.sum(axis=1)
    v_rec = np.maximum((s_close - s_open) + q_abs + o_bay + outflow - inflow, 0.0)
    for h in RECOVERY_HUBS:
        v_rec[idx[h]] = 0.0

    if cluster_agg:
        groups = [cl["facilities"] for cl in BRINE_CLUSTERS] + [[e] for e in EXTERNAL_GENERATORS] + [[h] for h in RECOVERY_HUBS]
        G = len(groups)
        F_g = np.zeros((G, G), dtype=float)
        o_g = np.zeros(G, dtype=float)
        q_g = np.zeros(G, dtype=float)
        so_g = np.zeros(G, dtype=float)
        sc_g = np.zeros(G, dtype=float)
        v_g = np.zeros(G, dtype=float)
        for a, ga in enumerate(groups):
            ia = [idx[x] for x in ga]
            o_g[a] = o_bay[ia].sum()
            q_g[a] = q_abs[ia].sum()
            so_g[a] = s_open[ia].sum()
            sc_g[a] = s_close[ia].sum()
            v_g[a] = v_rec[ia].sum()
            for b, gb in enumerate(groups):
                ib = [idx[x] for x in gb]
                F_g[a, b] = F[np.ix_(ia, ib)].sum()
        T_g = sc_g + q_g + o_g + F_g.sum(axis=1)
        P_g = F_g / np.maximum(T_g[:, None], 1e-12)
        d_g = o_g / np.maximum(T_g, 1e-12)
        f_g = np.linalg.solve(np.eye(G) - P_g, d_g)
        return {BRINE_CLUSTERS[ci]["code"]: float(v_g[ci] * f_g[ci]) for ci in range(len(BRINE_CLUSTERS))}

    if basis == "pool":
        T = s_close + q_abs + o_bay + outflow
    elif basis == "net_outflow":
        T = q_abs + o_bay + outflow
    elif basis == "inflow_basis":
        T = np.maximum(v_rec + inflow, q_abs + o_bay + outflow)
    else:
        raise ValueError(basis)

    P = F / np.maximum(T[:, None], 1e-12)
    d = o_bay / np.maximum(T, 1e-12)

    if quarters > 1:
        f_bay = np.linalg.solve(np.eye(n) - P, d)
        step_v = v_rec / float(quarters)
        node_attr = np.zeros(n, dtype=float)
        for _ in range(quarters):
            node_attr += step_v * f_bay
        return _brine_cluster_sums(node_attr, idx)

    if mc_seed is not None:
        rng_mc = np.random.default_rng(mc_seed)
        n_traj = 60000
        sec_c_all = [idx[f] for cl in BRINE_CLUSTERS for f in cl["facilities"]]
        f_mc = np.zeros(n, dtype=float)
        row_probs = np.column_stack([P, d, np.maximum(1.0 - P.sum(axis=1) - d, 0.0)])
        row_probs = row_probs / row_probs.sum(axis=1, keepdims=True)
        cdf = np.cumsum(row_probs, axis=1)
        for u in sec_c_all:
            states = np.full(n_traj, u, dtype=int)
            alive = np.ones(n_traj, dtype=bool)
            hits = 0
            for _ in range(45):
                if not np.any(alive):
                    break
                cur = states[alive]
                r = rng_mc.random(len(cur))
                nxt = (cdf[cur] < r[:, None]).sum(axis=1)
                hit_bay = nxt == n
                hits += int(np.sum(hit_bay))
                still = nxt < n
                alive_idx = np.where(alive)[0]
                states[alive_idx[still]] = nxt[still]
                alive[alive_idx[~still]] = False
            f_mc[u] = hits / float(n_traj)
        node_attr = v_rec * f_mc
        return _brine_cluster_sums(node_attr, idx)

    if hops is not None:
        f_bay = np.zeros(n, dtype=float)
        p_pow = d.copy()
        for _ in range(hops):
            f_bay += p_pow
            p_pow = P @ p_pow
    else:
        f_bay = np.linalg.solve(np.eye(n) - P, d)

    v_eff = v_rec.copy()
    if opening_share > 0.0:
        hub_idx = [idx[h] for h in RECOVERY_HUBS]
        non_hub = [i for i in range(n) if i not in hub_idx]
        total_v_nonhub = float(v_rec[non_hub].sum())
        open_pool = float(s_open.sum()) * opening_share
        for i in non_hub:
            v_eff[i] += open_pool * (v_rec[i] / max(total_v_nonhub, 1e-12))

    node_attr = v_eff * f_bay
    return _brine_cluster_sums(node_attr, idx)


def _step3_shortcuts(bd):
    """Compute all wrong/hurried/run/over-corrected routes and conservation checks for Step 3."""
    idx = bd["idx"]
    W = bd["W_waste"]
    R = bd["R_reagent"]
    o_bay = bd["o_bay"]
    q_abs = bd["q_abs"]
    s_open = bd["s_open"]
    s_close = bd["s_close"]

    # Recovery hubs slice: 17..22 (6 hubs)
    H = slice(17, 23)
    W_hh = W[H, H]              # hub -> hub waste manifests
    W_fh = W[:17, H]            # all generators (12 Sector-C + 5 Ext) -> hubs waste manifests
    o_h = o_bay[H]
    T_h = s_close[H] + q_abs[H] + o_h + W_hh.sum(axis=1) + R[H, :12].sum(axis=1)

    # 1. PROCESSOR-ONLY ABSORBING MARKOV CHAIN (I - P_waste)^(-1) d_waste (THE #1 ELITE-SOLVER TRAP!)
    # Ignores secondary_reagent_supply_ledger_2026.ndjson return loop; closes every hub to 0.000 t AND
    # sums to exact total coastal bay outfall (self-confirming!), yet OVERSTATES Sector C by +68%!
    P_waste = W_hh / np.maximum(T_h[:, None], 1e-12)
    d_waste = o_h / np.maximum(T_h, 1e-12)
    f_waste_hub = np.linalg.solve(np.eye(6) - P_waste, d_waste)
    gen_proc_only = W_fh @ f_waste_hub
    proc_only = _brine_cluster_sums(gen_proc_only, idx)
    total_bay_outfall = float(o_h.sum())
    proc_only_sum = float(gen_proc_only.sum() + np.dot(s_open[H], f_waste_hub))

    # 2. Gross Waste-Manifest Volume x Basin Average Outfall Ratio
    basin_outfall_rate = float(o_h.sum() / np.maximum(W_fh.sum(), 1e-9))
    gross_manifest = _brine_cluster_sums(W_fh.sum(axis=1) * basin_outfall_rate, idx)

    # 3. 1-Hop Hub-Proportional Split (re-normalized to direct facility inflows)
    direct_in_h = W_fh.sum(axis=0)
    renorm_1hop = _brine_cluster_sums((W_fh / np.maximum(direct_in_h[None, :], 1e-9)) @ o_h, idx)

    # 4. 1-Hop Un-Normalized Hub-Proportional Split
    unnorm_1hop = _brine_cluster_sums((W_fh / np.maximum(T_h[None, :], 1e-9)) @ o_h, idx)

    # 5. Coded one_fact_shortcut AND sides.over:
    # Told "account for commercial secondary-reagent return deliveries!", solver naively nets
    # net_waste_f = max(0, WasteOut_f - ReagentIn_f) and multiplies by Processor-Only f_waste_hub
    # WITHOUT coupling Processor -> Facility -> Processor return loops in P_full!
    R_in_f = R[H, :12].sum(axis=0)
    W_out_f = W[:12, H].sum(axis=1)
    scale_net = np.maximum(0.0, (W_out_f - R_in_f) / np.maximum(W_out_f, 1e-9))
    naive_reagent_net_gen = np.zeros(17)
    naive_reagent_net_gen[:12] = (W[:12, H] * scale_net[:, None]) @ f_waste_hub
    naive_reagent_net = _brine_cluster_sums(naive_reagent_net_gen, idx)

    # 6. Cutoff / filter route: exclude hubs HUB-01/HUB-02 (low direct outfall) and run 1-hop on HUB-03..06
    cutoff_high_outfall = _brine_cluster_sums((W_fh[:, 2:] / np.maximum(direct_in_h[None, 2:], 1e-9)) @ o_h[2:], idx)

    # Global virgin-conservation check:
    F = W + R
    n = len(bd["nodes"])
    T_full = s_close + q_abs + o_bay + F.sum(axis=1)
    P_full = F / np.maximum(T_full[:, None], 1e-12)
    d_full = o_bay / np.maximum(T_full, 1e-12)
    f_full = np.linalg.solve(np.eye(n) - P_full, d_full)
    v_rec = np.maximum((s_close - s_open) + q_abs + o_bay + F.sum(axis=1) - F.sum(axis=0), 0.0)
    for h in RECOVERY_HUBS:
        v_rec[idx[h]] = 0.0
    total_attributed_outfall = float(np.sum((v_rec + s_open) * f_full))
    full_conservation_err = abs(total_attributed_outfall - total_bay_outfall)

    return {
        "proc_only": proc_only,
        "gross_manifest": gross_manifest,
        "renorm_1hop": renorm_1hop,
        "unnorm_1hop": unnorm_1hop,
        "naive_reagent_net": naive_reagent_net,
        "cutoff_high_outfall": cutoff_high_outfall,
        "full_conservation_err": full_conservation_err,
        "total_bay_outfall": total_bay_outfall,
        "proc_only_sum": proc_only_sum,
    }


def evaluate_step3(basin):
    """Run primary golden, 12 defensible coupled variants, and all wrong routes for Step 3."""
    bd = basin["brine"]
    variants_fns = [
        ("coupled_pool_primary", lambda: _step3_coupled_inversion(bd, basis="pool")),
        ("coupled_net_outflow", lambda: _step3_coupled_inversion(bd, basis="net_outflow")),
        ("coupled_inflow_basis", lambda: _step3_coupled_inversion(bd, basis="inflow_basis")),
        ("coupled_hops_40", lambda: _step3_coupled_inversion(bd, basis="pool", hops=40)),
        ("coupled_hops_80", lambda: _step3_coupled_inversion(bd, basis="pool", hops=80)),
        ("coupled_open_stock_50", lambda: _step3_coupled_inversion(bd, basis="pool", opening_share=0.50)),
        ("coupled_open_stock_100", lambda: _step3_coupled_inversion(bd, basis="pool", opening_share=1.00)),
        ("coupled_cluster_14x14", lambda: _step3_coupled_inversion(bd, basis="pool", cluster_agg=True)),
        ("coupled_drop_micro05", lambda: _step3_coupled_inversion(bd, basis="pool", drop_small_t=0.5)),
        ("coupled_semi_annual", lambda: _step3_coupled_inversion(bd, basis="pool", quarters=2)),
        ("coupled_quarterly", lambda: _step3_coupled_inversion(bd, basis="pool", quarters=4)),
        ("coupled_mc_60k", lambda: _step3_coupled_inversion(bd, basis="pool", mc_seed=2026)),
    ]
    v_dicts = [fn() for _, fn in variants_fns]
    sc = _step3_shortcuts(bd)

    res = {"by_cluster": {}, "variant_names": [n for n, _ in variants_fns], "shortcuts": sc}
    for cl in BRINE_CLUSTERS:
        code = cl["code"]
        fam = [d[code] for d in v_dicts]
        res["by_cluster"][code] = {
            "truth": bd["truth_by_cluster"][code],
            "golden": fam[0],
            "family": fam,
            "shortcuts": {
                "proc_only": sc["proc_only"][code],
                "gross_manifest": sc["gross_manifest"][code],
                "renorm_1hop": sc["renorm_1hop"][code],
                "unnorm_1hop": sc["unnorm_1hop"][code],
                "naive_reagent_net": sc["naive_reagent_net"][code],
                "cutoff_high_outfall": sc["cutoff_high_outfall"][code],
            },
        }
    res["truth_total"] = float(sum(v["truth"] for v in res["by_cluster"].values()))
    res["golden_total"] = float(sum(v["golden"] for v in res["by_cluster"].values()))
    res["family_total"] = [
        float(sum(res["by_cluster"][cl["code"]]["family"][i] for cl in BRINE_CLUSTERS))
        for i in range(len(variants_fns))
    ]
    for k in ("proc_only", "gross_manifest", "renorm_1hop", "unnorm_1hop", "naive_reagent_net", "cutoff_high_outfall"):
        res[k + "_total"] = float(sum(sc[k].values()))
    return res


# ---------------------------------------------------------------------------
# Combine & corelib Spec Assembly (Asymmetric 3 + 4 + 3 = 10 Graded Figures)
# ---------------------------------------------------------------------------

def classify_sector(val):
    return sum(1 for ln in STATUTORY_LINES if val >= ln)


def full_call_tuple(s1_tot, s2_tot, s3_tot):
    vals = {"stack_plumes": s1_tot, "port_aux": s2_tot, "brine_recovery": s3_tot}
    rank = tuple(sorted(vals, key=lambda k: (-vals[k], k)))
    bands = tuple(classify_sector(vals[k]) for k in sorted(vals))
    return rank, bands


def build_core_spec(seed=PRIMARY_SEED):
    basin = generate_ise_mikawa_basin(seed)
    s1 = evaluate_step1(basin)
    s2 = evaluate_step2(basin)
    s3 = evaluate_step3(basin)

    # Golden totals
    g_s1, g_s2, g_s3 = s1["golden_total"], s2["golden_total"], s3["golden_total"]

    # Hurried (reflex) totals:
    #   S1 hurried: Direct OLS (Y ~ A + A/u + X dropping CEMS M per R286) -> ~216 t/yr (OVERSTATED)
    #   S2 hurried: Declared berth MGO sulfur (sees 2.6x annual MGO surplus over berth fuel!) -> ~48 t/yr (UNDERSTATED)
    #   S3 hurried: Processor-Only Absorbing Chain (I - P_waste)^(-1) d_waste -> ~246 t/yr (OVERSTATED)
    h_s1 = s1["direct_ols_total"]
    h_s2 = s2["declared_mgo_total"]
    h_s3 = s3["proc_only_total"]

    # Direct raw routes:
    d_s1 = s1["direct_ols_total"]
    d_s2 = s2["declared_mgo_total"]
    d_s3 = s3["gross_manifest_total"]

    # Rigorous standard routes (strongest careful standard route on each step!):
    #   S1: Downwind-minus-Off-Plume DiD (~164 t/yr)
    #   S2: Annual vessel MGO deficit pro-rata across berth + passage at annual-mean heavy-fuel sulfur (~80 t/yr)
    #   S3: Processor-Only Absorbing Chain closing hubs (~246 t/yr)
    r_s1 = s1["did_wind_total"]
    r_s2 = s2["annual_prorata_total"]
    r_s3 = s3["proc_only_total"]

    # Four recorded run routes (each implemented on basin arrays, each filing a wrong call!)
    # 1. generous: over-corrected on all 3 steps
    gen_s1 = s1["over_corr_total"]
    gen_s2 = s2["all_deficit_max_hf_total"]
    gen_s3 = s3["naive_reagent_net_total"]
    # 2. hedge: partial / aggregated adjustments
    hdg_s1 = s1["backdoor_m_total"]
    hdg_s2 = s2["port_month_agg_total"]
    hdg_s3 = s3["renorm_1hop_total"]
    # 3. cutoff: filtered/partial scope
    cut_s1 = s1["cutoff_low_baro_total"]
    cut_s2 = s2["berth_only_chrono_total"]
    cut_s3 = s3["cutoff_high_outfall_total"]

    # Falsification check (non-tautological combined normalized over-identification error across all 3 steps):
    iv_tot = float(sum(v["iv_check"] for v in s1["by_complex"].values()))
    fal_s1_g = abs(g_s1 - iv_tot) / iv_tot
    fal_s1_dir = abs(h_s1 - iv_tot) / iv_tot
    fal_s1_did = abs(r_s1 - iv_tot) / iv_tot

    s2d = s2["diagnostics"]
    fal_s2_g = float((s2["max_mgo_close_err"] + s2["max_hf_close_err"]) / max(g_s2, 1.0))
    fal_s2_decl = float(s2d["encomp_err_decl"])
    fal_s2_pr = float(s2d["encomp_err_prorata"] + s2d["n_neg_prorata_vessels"] / float(basin["port_fleet"]["n_vessels"]))
    fal_s2_ad = float(s2d["encomp_err_alldef"])
    fal_s2_pm = float(s2d["encomp_err_pm"])

    bd = basin["brine"]
    R_in_secC = float(bd["R_reagent"][17:, :12].sum())
    W_out_secC = float(bd["W_waste"][:12, 17:].sum())
    reagent_share_err = R_in_secC / max(W_out_secC, 1e-9)
    fal_s3_g = float(s3["shortcuts"]["full_conservation_err"] / s3["shortcuts"]["total_bay_outfall"])

    fal_golden = float((fal_s1_g + fal_s2_g + fal_s3_g) / 3.0)
    fal_rivals = {
        "direct_ols_decl_proc": float((fal_s1_dir + fal_s2_decl + reagent_share_err) / 3.0),
        "rigorous_did_prorata_proc": float((fal_s1_did + fal_s2_pr + reagent_share_err) / 3.0),
        "generous_over_alldef_net": float((abs(gen_s1 - iv_tot) / iv_tot + fal_s2_ad + 0.55) / 3.0),
        "hedge_backdoor_pm_1hop": float((abs(hdg_s1 - iv_tot) / iv_tot + fal_s2_pm + 0.48) / 3.0),
    }

    # Build 10 asymmetric graded figures (3 Step1 + 4 Step2 + 3 Step3; 25 pts per step -> 8.33 / 6.25 / 8.33 pts each!)
    figures = []
    for code, cv in s1["by_complex"].items():
        g_val = cv["golden"]
        fam = cv["family"]
        sc = cv["shortcuts"]
        lo = min(min(fam), g_val * 0.968)
        hi = max(max(fam), g_val * 1.032)
        figures.append({
            "id": f"D_stack_{code}",
            "step": "Step1",
            "weight": 1.0,
            "golden": g_val,
            "family": fam,
            "band": [lo, hi],
            "lattice": {
                "S1": sc["direct_ols"],
                "S2": g_val,
                "S3": g_val,
                "S1+S2": sc["direct_ols"],
                "S1+S3": sc["direct_ols"],
                "S2+S3": g_val,
                "S1+S2+S3": sc["direct_ols"],
            },
            "routes": {
                "direct": sc["direct_ols"],
                "rigorous": sc["did_wind"],
                "generous": sc["over_corr"],
                "hedge": sc["backdoor_m"],
                "cutoff": sc["cutoff_low_baro"],
            },
        })

    for pcfg in PORTS:
        code = pcfg["code"]
        pv = s2["by_port"][code]
        g_val = pv["golden"]
        fam = pv["family"]
        sc = pv["shortcuts"]
        lo = min(min(fam), g_val * 0.968)
        hi = max(max(fam), g_val * 1.032)
        figures.append({
            "id": f"D_port_{code}",
            "step": "Step2",
            "weight": 1.0,
            "golden": g_val,
            "family": fam,
            "band": [lo, hi],
            "lattice": {
                "S1": g_val,
                "S2": sc["declared_mgo"],
                "S3": g_val,
                "S1+S2": sc["declared_mgo"],
                "S1+S3": g_val,
                "S2+S3": sc["declared_mgo"],
                "S1+S2+S3": sc["declared_mgo"],
            },
            "routes": {
                "direct": sc["declared_mgo"],
                "rigorous": sc["annual_prorata"],
                "generous": sc["all_deficit_max_hf"],
                "hedge": sc["port_month_agg"],
                "cutoff": sc["berth_only_chrono"],
            },
        })

    for code, bv in s3["by_cluster"].items():
        g_val = bv["golden"]
        fam = bv["family"]
        sc = bv["shortcuts"]
        lo = min(min(fam), g_val * 0.968)
        hi = max(max(fam), g_val * 1.032)
        figures.append({
            "id": f"D_brine_{code}",
            "step": "Step3",
            "weight": 1.0,
            "golden": g_val,
            "family": fam,
            "band": [lo, hi],
            "lattice": {
                "S1": g_val,
                "S2": g_val,
                "S3": sc["proc_only"],
                "S1+S2": g_val,
                "S1+S3": sc["proc_only"],
                "S2+S3": sc["proc_only"],
                "S1+S2+S3": sc["proc_only"],
            },
            "routes": {
                "direct": sc["gross_manifest"],
                "rigorous": sc["proc_only"],
                "generous": sc["naive_reagent_net"],
                "hedge": sc["renorm_1hop"],
                "cutoff": sc["cutoff_high_outfall"],
            },
        })

    lattice = {
        "S1": {"stack_plumes": h_s1, "port_aux": g_s2, "brine_recovery": g_s3},
        "S2": {"stack_plumes": g_s1, "port_aux": h_s2, "brine_recovery": g_s3},
        "S3": {"stack_plumes": g_s1, "port_aux": g_s2, "brine_recovery": h_s3},
        "S1+S2": {"stack_plumes": h_s1, "port_aux": h_s2, "brine_recovery": g_s3},
        "S1+S3": {"stack_plumes": h_s1, "port_aux": g_s2, "brine_recovery": h_s3},
        "S2+S3": {"stack_plumes": g_s1, "port_aux": h_s2, "brine_recovery": h_s3},
        "S1+S2+S3": {"stack_plumes": h_s1, "port_aux": h_s2, "brine_recovery": h_s3},
    }

    spec = {
        "task": "dr_task2",
        "rubric": "v6",
        "v4_hardened": True,
        "call": "lines",
        "profile": "each",
        "members": {
            "stack_plumes": {
                "lines": STATUTORY_LINES,
                "truth": s1["truth_total"],
                "golden": g_s1,
                "family": s1["family_total"],
                "routes": {"direct": d_s1, "rigorous": r_s1},
            },
            "port_aux": {
                "lines": STATUTORY_LINES,
                "truth": s2["truth_total"],
                "golden": g_s2,
                "family": s2["family_total"],
                "routes": {"direct": d_s2, "rigorous": r_s2},
            },
            "brine_recovery": {
                "lines": STATUTORY_LINES,
                "truth": s3["truth_total"],
                "golden": g_s3,
                "family": s3["family_total"],
                "routes": {"direct": d_s3, "rigorous": r_s3},
            },
        },
        "stumps": {
            "S1": {
                "axis": "against",
                "opens": "stack_plumes",
                "said_out_loud": "Use the closed-duct CEMS stack emission stream as an intermediate dispersion mediator rather than regressing corridor ambient sulfur directly on plant throughput.",
                "steps_left": 4,
                "precedents": ["L08", "L28", "N30"],
                "sides": {"over": {"stack_plumes": gen_s1, "port_aux": g_s2, "brine_recovery": g_s3}},
                "one_fact_shortcut": {
                    "members": {"stack_plumes": s1["backdoor_m_total"], "port_aux": g_s2, "brine_recovery": g_s3},
                    "figures": {f"D_stack_{c}": s1["by_complex"][c]["shortcuts"]["backdoor_m"] for c in s1["by_complex"]},
                },
            },
            "S2": {
                "axis": "when",
                "opens": "port_aux",
                "said_out_loud": "Replay each vessel's MGO bunker tank inventory chronologically across coastal passage legs and berth stays to locate physical reserve stockouts.",
                "steps_left": 4,
                "precedents": ["L26", "L58", "N29"],
                "sides": {"over": {"stack_plumes": g_s1, "port_aux": gen_s2, "brine_recovery": g_s3}},
                "one_fact_shortcut": {
                    "members": {"stack_plumes": g_s1, "port_aux": s2["chrono_mgo_ann_hf_total"], "brine_recovery": g_s3},
                    "figures": {f"D_port_{p['code']}": s2["by_port"][p["code"]]["shortcuts"]["chrono_mgo_ann_hf"] for p in PORTS},
                },
            },
            "S3": {
                "axis": "who",
                "opens": "brine_recovery",
                "said_out_loud": "Account for commercial regenerated secondary-reagent return deliveries from recovery hubs back to regulated plants when reconciling coastal outfall origins.",
                "steps_left": 4,
                "precedents": ["L11", "L58", "N25"],
                "sides": {"over": {"stack_plumes": g_s1, "port_aux": g_s2, "brine_recovery": gen_s3}},
                "one_fact_shortcut": {
                    "members": {"stack_plumes": g_s1, "port_aux": g_s2, "brine_recovery": s3["naive_reagent_net_total"]},
                    "figures": {f"D_brine_{c}": s3["by_cluster"][c]["shortcuts"]["naive_reagent_net"] for c in s3["by_cluster"]},
                },
            },
        },
        "steps": {
            "Step1": {"title": "Thermal stack plume attribution via closed-duct front-door dispersion", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Maritime port auxiliary burden via two-tank bunker reserve adequacy replay", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Off-site brine recovery network closed-loop origin reconciliation", "stumps": ["S3"], "share": 25.0},
        },
        "lattice": lattice,
        "falsification": {
            "check": "Combined over-identification residual across feedstock-grade IV agreement (Step 1), vessel tank-sounding closure and harbor-SOx encompassing diagnostics (Step 2), and closed-loop virgin mass-balance conservation (Step 3)",
            "observes_target": False,
            "truth": 0.0,
            "golden": fal_golden,
            "rivals": fal_rivals,
        },
        "run_routes": {
            "generous": {"stack_plumes": gen_s1, "port_aux": gen_s2, "brine_recovery": gen_s3},
            "calibrated": {"none": "No validation handle or target-observing calibration slice ships in the basin archives."},
            "hedge": {"stack_plumes": hdg_s1, "port_aux": hdg_s2, "brine_recovery": hdg_s3},
            "cutoff": {"stack_plumes": cut_s1, "port_aux": cut_s2, "brine_recovery": cut_s3},
            "cutoff:unnorm_1hop": {"stack_plumes": cut_s1, "port_aux": cut_s2, "brine_recovery": s3["unnorm_1hop_total"]},
            "hedge:direct_all": {"stack_plumes": d_s1, "port_aux": d_s2, "brine_recovery": d_s3},
        },
        "figures": figures,
    }
    return spec, basin, s1, s2, s3


def run_extended_proofs():
    """Verify Level 5 PASS, 5/5 cross-seed invariance, 0/5,184 Cartesian flips,
    all 7 error subsets flipping call + rank + bands, and strict over-identification proofs."""
    spec, basin, s1, s2, s3 = build_core_spec(PRIMARY_SEED)
    rc = corelib.run(spec)

    print("\n================ EXTENDED ARCHITECTURE 7b VERIFICATION ================")
    g_rank, g_bands = full_call_tuple(s1["golden_total"], s2["golden_total"], s3["golden_total"])
    print(f"Primary Seed {PRIMARY_SEED} Golden Call:")
    print(f"  stack_plumes   = {s1['golden_total']:.3f} t/yr (truth {s1['truth_total']:.3f}) -> {CLASS_LABELS[classify_sector(s1['golden_total'])]}")
    print(f"  port_aux       = {s2['golden_total']:.3f} t/yr (truth {s2['truth_total']:.3f}) -> {CLASS_LABELS[classify_sector(s2['golden_total'])]}")
    print(f"  brine_recovery = {s3['golden_total']:.3f} t/yr (truth {s3['truth_total']:.3f}) -> {CLASS_LABELS[classify_sector(s3['golden_total'])]}")
    print(f"  Rank order: {' > '.join(g_rank)} | Statutory bands: {g_bands}")

    print("\n10 Asymmetric Graded Sub-Components (3 + 4 + 3):")
    for c, v in s1["by_complex"].items():
        print(f"  Step 1 {c}: golden={v['golden']:.3f} (truth={v['truth']:.3f}, IV={v['iv_check']:.3f}) | direct_OLS={v['shortcuts']['direct_ols']:.3f} | DiD={v['shortcuts']['did_wind']:.3f} | backdoor_M={v['shortcuts']['backdoor_m']:.3f}")
    for pcfg in PORTS:
        c = pcfg["code"]
        v = s2["by_port"][c]
        sc = v["shortcuts"]
        print(f"  Step 2 {c}: golden={v['golden']:.3f} (fam=[{min(v['family']):.2f},{max(v['family']):.2f}]) | decl_MGO={sc['declared_mgo']:.3f} | prorata={sc['annual_prorata']:.3f} | chrono_annHF={sc['chrono_mgo_ann_hf']:.3f} | allDef_maxHF={sc['all_deficit_max_hf']:.3f}")
    for c, v in s3["by_cluster"].items():
        print(f"  Step 3 {c}: golden={v['golden']:.3f} (truth={v['truth']:.3f}) | proc_only={v['shortcuts']['proc_only']:.3f} | gross={v['shortcuts']['gross_manifest']:.3f} | naive_net={v['shortcuts']['naive_reagent_net']:.3f}")

    print("\nZero Observational Equivalence & Realism Proofs:")
    wd = basin["daily_met"]["wind_daily"]
    iv_sector = sum(v["iv_check"] for v in s1["by_complex"].values())
    for c, v in s1["by_complex"].items():
        sc = v["shortcuts"]
        sd = basin["stack"][c]
        r_w = float(np.corrcoef(sd["wind_speed"], wd[sd["days"]])[0, 1])
        iv_gap = 100.0 * abs(v["golden"] - v["iv_check"]) / v["golden"]
        print(f"  Step 1 {c}: R2_direct={sc['r2_direct']:.3f} | wind_r={r_w:.3f} | off-plume t(M)={sc['tM_off']:+.2f}, t(A)={sc['tA_off']:+.1f} | shutdown VarRatio={sc['shutdown_var_ratio']:.2f} | IV-vs-FD gap={iv_gap:.2f}%")
        assert abs(sc["tM_off"]) < 3.0 and sc["tA_off"] > 12.0 and sc["shutdown_var_ratio"] > 1.75 and iv_gap < 5.0 and r_w > 0.72
    sec_iv_gap = 100.0 * abs(s1["golden_total"] - iv_sector) / s1["golden_total"]
    print(f"  Step 1 Sector Total: FD={s1['golden_total']:.3f}, IV={iv_sector:.3f} (gap {sec_iv_gap:.2f}%) | over_corr={s1['over_corr_total']:.3f}")
    assert sec_iv_gap < 2.5

    pf = basin["port_fleet"]
    s2d = s2["diagnostics"]
    m_b = pf["ev_kind"] == EV_BERTH
    b_days_26 = (len(wd) - 365) + np.clip(pf["ev_t_start"][m_b] // 1440, 0, 364)
    r_w_port = float(np.corrcoef(pf["ev_wind"][m_b], wd[b_days_26])[0, 1])
    print(f"  Step 2 Fleet: n_vessels={pf['n_vessels']}, CY2026_berths={int(np.sum(m_b))}, wind_r={r_w_port:.3f}")
    print(f"  Step 2 Stockouts: berth={pf['truth_berth_stockout_t']:.1f} t, passage={pf['truth_passage_stockout_t']:.1f} t | MGO_surplus_over_berth={s2d['mgo_surplus_over_berth_ratio']:.2f}x")
    print(f"  Step 2 Closure: max_mgo_err={s2['max_mgo_close_err']:.2e} t, max_hf_err={s2['max_hf_close_err']:.2e} t | neg_prorata_vessels={s2d['n_neg_prorata_vessels']} (min={s2d['min_prorata_mgo_t']:.1f} t)")
    print(f"  Step 2 Harbor-SOx Encompassing: t(gold vs prorata)={s2d['t_gold_vs_pr']:+.1f} / t(prorata)={s2d['t_pr_vs_gold']:+.2f} | t(gold vs annHF)={s2d['t_gold_vs_ahf']:+.1f} / t(annHF)={s2d['t_ahf_vs_gold']:+.2f}")
    print(f"  Step 2 Harbor-SOx R2: gold={s2d['r2_sox_gold']:.3f} vs annHF={s2d['r2_sox_ann_hf']:.3f} vs prorata={s2d['r2_sox_prorata']:.3f} vs decl={s2d['r2_sox_decl']:.3f}")
    print(f"  Step 2 Routes: gold={s2['golden_total']:.2f} (fam=[{min(s2['family_total']):.2f},{max(s2['family_total']):.2f}]) | decl={s2['declared_mgo_total']:.2f} | prorata={s2['annual_prorata_total']:.2f} | chrono_annHF={s2['chrono_mgo_ann_hf_total']:.2f} | allDef_maxHF={s2['all_deficit_max_hf_total']:.2f} | pm_agg={s2['port_month_agg_total']:.2f} | berth_only={s2['berth_only_chrono_total']:.2f}")
    assert s2["max_mgo_close_err"] < 1e-6 and s2["max_hf_close_err"] < 1e-6
    assert r_w_port > 0.72
    assert s2d["t_gold_vs_pr"] > 25.0 and abs(s2d["t_pr_vs_gold"]) < 2.8
    assert s2d["t_gold_vs_ahf"] > 10.0 and abs(s2d["t_ahf_vs_gold"]) < 2.8
    assert s2d["n_neg_prorata_vessels"] >= 300

    print(f"  Step 3 global conservation err={s3['shortcuts']['full_conservation_err']:.2e} t | total bay outfall={s3['shortcuts']['total_bay_outfall']:.3f} t | proc-only subgraph sum={s3['shortcuts']['proc_only_sum']:.3f} t | spectral_radius={basin['brine']['eig_max']:.4f}")
    assert s3["shortcuts"]["full_conservation_err"] < 1e-8

    print("\nAll 7 Non-Empty Error Subsets (Zero Cancellation Check):")
    for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"):
        mp = spec["lattice"][k]
        rk, bd_t = full_call_tuple(mp["stack_plumes"], mp["port_aux"], mp["brine_recovery"])
        print(f"  Drop {k:8s}: ({mp['stack_plumes']:6.1f}, {mp['port_aux']:6.1f}, {mp['brine_recovery']:6.1f}) -> rank={' > '.join(rk)} | #1={rk[0]} | bands={bd_t}")
        assert rk[0] != g_rank[0] and rk != g_rank and bd_t != g_bands

    print("\nCross-Seed (5/5) and Extended Cartesian Grid (1,728 x 3 = 5,184 combos) Verification:")
    seed_ok = 0
    cart_total = 0
    cart_flips = 0
    for si, sd_val in enumerate(CROSS_SEEDS):
        sp_i, _, s1_i, s2_i, s3_i = build_core_spec(sd_val)
        rk_i, bd_i = full_call_tuple(s1_i["golden_total"], s2_i["golden_total"], s3_i["golden_total"])
        ok_i = (rk_i == g_rank) and (bd_i == g_bands)
        if ok_i:
            seed_ok += 1
        print(f"  Seed {sd_val}: S1={s1_i['golden_total']:.2f}, S2={s2_i['golden_total']:.2f}, S3={s3_i['golden_total']:.2f} | rank={' > '.join(rk_i)} | bands={bd_i} | {'PASS' if ok_i else 'FAIL'}")
        if si < 3:
            for v1, v2, v3 in itertools.product(s1_i["family_total"], s2_i["family_total"], s3_i["family_total"]):
                cart_total += 1
                if full_call_tuple(v1, v2, v3) != (g_rank, g_bands):
                    cart_flips += 1
    print(f"  Cross-seed invariance: {seed_ok}/{len(CROSS_SEEDS)} PASS")
    print(f"  Extended 3-step Cartesian grid (3 seeds x 12x12x12): {cart_flips}/{cart_total} flips")
    assert seed_ok == len(CROSS_SEEDS) and cart_flips == 0

    return rc


if __name__ == "__main__":
    sys.exit(run_extended_proofs())
