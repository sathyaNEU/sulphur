#!/usr/bin/env python3
"""ag_task14 (v15) core proof: New Zealand North Island Winter 2028/29 Bulk-System
Reliability (LOLE <= 0.10 days/year) and Incremental Firm Capacity Sizing.

Unified real-world-mirroring operational system anchored on 6 real NOAA GHCN-Daily
New Zealand North Island weather stations (1996-2026, 31 May-Sep winters) coupled with:
  Step 1 (reconciliation_or_entity_linkage, 25 pts): Taranaki gas-to-power winter fuel
      deliverability closure (field-by-field decline + approved tie-in + cold-snap
      Priority-1 citygate heating + cushion-pressure Ahuroa UGS withdrawal + unit heat
      rates & verified on-site distillate backup).
  Step 2 (attribution_or_causal_analysis, 25 pts): Sustained-scarcity industrial load
      curtailment reconstitution & 31-year NOAA weather-normalized native Winter 2028/29
      peak demand (overcoming spot-price simultaneity and short-horizon forced-trip 2SLS
      failure via exogenous multi-day scheduled Cook Strait HVDC maintenance outages).
  Step 3 (decision_or_tradeoff_analysis, 25 pts): Dry-winter 5-day sustained Waikato
      River 8-station cascade evening-peak dispatch calibrated from 5-year hourly river
      telemetry (Lake Taupo gravity-sluice rating curve at 356.15 m, integer reach
      transit lags, finite intermediate headponds, tailwater backwater head loss, and
      continuous Karapiro consent minimum outflow).
  Combine (15 pts REC): Exact 31-weather-year analytical LOLP convolution & 90% upper
      confidence bound LOLE_U90 against 0.10 days/year at the budgeted 600 MW tranche
      (Member 1: LOLE_U90_AT_600MW) and minimum 100 MW firm peaking block bringing
      LOLE_U90 <= 0.10 days/year (Member 2: CONT_REQ_MW).
"""

from __future__ import annotations

import csv
import datetime as dt
import glob
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np
from scipy.optimize import brentq, curve_fit, linprog
from scipy.stats import t as student_t

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

PUBLIC_DIR = os.path.join(HERE, "public_sources_v15")

# Real NOAA GHCN-Daily NZ North Island station weights (population/load-weighted)
STATION_WEIGHTS = {
    "NZM00093110": 0.45,  # Auckland Aero AWS
    "NZM00093439": 0.20,  # Wellington Aero AWS
    "NZ000933090": 0.12,  # New Plymouth AWS (Taranaki)
    "NZ000093417": 0.10,  # Paraparaumu AWS
    "NZ000093292": 0.08,  # Gisborne Aerodrome
    "NZ000093012": 0.05,  # Kaitaia
}

STATION_META = {
    "NZM00093110": ("Auckland Aero AWS", -37.000, 174.800),
    "NZM00093439": ("Wellington Aero AWS", -41.333, 174.800),
    "NZ000933090": ("New Plymouth AWS", -39.017, 174.183),
    "NZ000093417": ("Paraparaumu AWS", -40.900, 174.983),
    "NZ000093292": ("Gisborne Aerodrome", -38.650, 177.983),
    "NZ000093012": ("Kaitaia", -35.100, 173.267),
}

# Authentic Waikato River 8-station cascade physical specifications
# Ordered strictly upstream -> downstream from Lake Taupo
WAIKATO_STATIONS = [
    # id, name, rated_mw, max_q_m3s, gross_head_m, eff, live_mm3, lag_h, c_tail, p10_lat_m3s
    ("ARA", "Aratiatia",  78.0, 285.0, 34.0, 0.88, 0.55, 1, 7.2e-5, 3.2),
    ("OHK", "Ohakuri",   112.0, 360.0, 35.5, 0.89, 3.80, 2, 5.1e-5, 6.8),
    ("ATI", "Atiamuri",   84.0, 395.0, 25.0, 0.88, 1.10, 2, 3.9e-5, 2.8),
    ("WKM", "Whakamaru", 100.0, 365.0, 33.0, 0.89, 3.50, 2, 4.8e-5, 4.0),
    ("MTI", "Maraetai",  360.0, 640.0, 61.5, 0.90, 2.80, 1, 3.1e-5, 3.2),
    ("WPA", "Waipapa",    51.0, 360.0, 16.5, 0.87, 0.95, 1, 2.9e-5, 2.0),
    ("ARI", "Arapuni",   196.0, 420.0, 53.5, 0.90, 3.10, 2, 5.8e-5, 3.6),
    ("KPO", "Karapiro",   96.0, 375.0, 30.5, 0.89, 2.60, 2, 5.2e-5, 1.6),
]

# Active Winter 2028/29 North Island thermal fleet (total 1,480 MW nameplate)
THERMAL_UNITS = [
    # unit_id, station, tech, fuel_type, mw, hr_gj_mwh, eford, diesel_backup_hours
    ("HLY-U5", "Huntly Unit 5",       "CCGT",    "GAS_ONLY",    400.0,  7.15, 0.042,  0.0),
    ("SPL-CC", "Stratford TCC",       "CCGT",    "GAS_ONLY",    360.0,  7.35, 0.048,  0.0),
    ("JRD-P1", "Junction Road 1",     "OCGT",    "GAS_ONLY",    100.0, 10.10, 0.035,  0.0),
    ("MKE-P1", "McKee Peaker",        "OCGT",    "GAS_ONLY",    100.0, 10.30, 0.038,  0.0),
    ("SPL-P1", "Stratford Peaker 1",  "OCGT",    "GAS_ONLY",    100.0, 10.40, 0.040,  0.0),
    ("SPL-P2", "Stratford Peaker 2",  "OCGT",    "GAS_ONLY",    100.0, 10.45, 0.040,  0.0),
    ("HLY-U4", "Huntly Rankine 4",    "STEAM",   "GAS_ONLY",    165.0, 10.60, 0.062,  0.0),
    ("WHI-D1", "Whirinaki Unit 1",    "OCGT_DF", "DIESEL_TANK",  52.0, 10.80, 0.030, 72.0),
    ("WHI-D2", "Whirinaki Unit 2",    "OCGT_DF", "DIESEL_TANK",  52.0, 10.80, 0.030, 72.0),
    ("WHI-D3", "Whirinaki Unit 3",    "OCGT_DF", "DIESEL_TANK",  51.0, 10.80, 0.030, 72.0),
]

# Taranaki producing gas fields (Jan 2019 - Nov 2026 monthly production/deliverability)
GAS_FIELDS = [
    ("POH", "Pohokura",  208.0, 0.135),
    ("MAU", "Maui",      136.0, 0.110),
    ("KUP", "Kupe",       86.0, 0.095),
    ("MGH", "Mangahewa", 104.0, 0.068),
    ("TUR", "Turangi",    46.0, 0.082),
    ("KAP", "Kapuni",     40.0, 0.055),
]
APPROVED_TIEIN_TJ_D = 16.0  # Kupe South-9 infill well approved for Oct 2027 commissioning

# Statutory Winter 2028/29 reliability benchmarks filed in ni_system_reliability_plan_2028.json
STATUTORY_COLD_SNAP_HDD16 = 9.50       # P90 cold-snap day North Island HDD16 (degC-days)
STATUTORY_UGS_START_PJ = 7.40          # P25 mid-winter Ahuroa working gas starting level (PJ)
STATUTORY_TAUPO_DRY_ELEV_M = 356.05    # P10 dry-winter Lake Taupo starting elevation (m)
STATUTORY_KARAPIRO_MIN_M3S = 152.0     # Continuous 24/7 Waikato Regional Council consent floor
STATUTORY_MORNING_FRAC = 0.85          # Morning peak (07:00-11:00) minimum fraction of evening peak
STATUTORY_LOLE_STD_DAYS = 0.10         # Statutory bulk-system LOLE standard (days/year)
BUDGETED_TRANCHE_MW = 600.0            # Currently budgeted Winter 2028/29 firm peaking tranche
BLOCK_INCREMENT_MW = 100.0             # Standard aero-derivative peaking increment (MW)

# Non-gas deterministic firm baseload & dry-winter HVDC allocation (filed in reliability plan)
BASE_GEO_BIOMASS_FIRM_MW = 1705.0      # North Island geothermal + non-gas baseload net of planned maint
BASE_HVDC_DRY_ALLOC_MW = 760.0         # Statutory dry-winter South-to-North HVDC firm energy allocation

# Filed discrete stochastic net-margin distribution (NI Wind generation minus non-gas forced outages)
# Exact discrete probability table (MW, prob) summing to 1.0 (mean = +440 MW, realistic left-skewed wind-drought tail)
WIND_OUTAGE_DIST = [
    (-280.0, 0.015),
    (-140.0, 0.035),
    ( -20.0, 0.065),
    (  90.0, 0.095),
    ( 200.0, 0.125),
    ( 320.0, 0.145),
    ( 440.0, 0.150),
    ( 570.0, 0.130),
    ( 710.0, 0.105),
    ( 860.0, 0.075),
    (1020.0, 0.040),
    (1180.0, 0.020),
]
assert abs(sum(p for _, p in WIND_OUTAGE_DIST) - 1.0) < 1e-12


# ---------------------------------------------------------------------------
# 0. Real NOAA GHCN-Daily New Zealand North Island 31-Winter Weather Spine
# ---------------------------------------------------------------------------
def load_noaa_nz_weather():
    """Load real 1996-2026 May-Sep NOAA GHCN-Daily temperatures across all 6 North Island stations."""
    by_day = defaultdict(dict)
    raw_station_rows = []
    for path in sorted(glob.glob(os.path.join(PUBLIC_DIR, "*.csv"))):
        with open(path, encoding="utf-8") as f:
            rd = csv.DictReader(f)
            for row in rd:
                d = row["DATE"]
                y = int(d[:4])
                m = int(d[5:7])
                if 1996 <= y <= 2026 and m in (5, 6, 7, 8, 9):
                    st = row["STATION"]
                    if st not in STATION_WEIGHTS:
                        continue
                    tavg_s = (row.get("TAVG") or "").strip()
                    tmax_s = (row.get("TMAX") or "").strip()
                    tmin_s = (row.get("TMIN") or "").strip()
                    prcp_s = (row.get("PRCP") or "").strip()
                    raw_station_rows.append({
                        "STATION": st,
                        "NAME": STATION_META[st][0],
                        "DATE": d,
                        "TAVG": tavg_s,
                        "TMAX": tmax_s,
                        "TMIN": tmin_s,
                        "PRCP": prcp_s,
                    })
                    if tavg_s:
                        val = float(tavg_s) / 10.0
                    elif tmax_s and tmin_s:
                        val = (float(tmax_s) + float(tmin_s)) / 20.0
                    else:
                        continue
                    by_day[d][st] = val

    # Build complete 31 years x 153 days (May 1 .. Sep 30) calendar grid
    years = list(range(1996, 2027))
    dates_grid = []
    t_ni = np.zeros((len(years), 153), dtype=float)
    st_temps = {st: np.full((len(years), 153), np.nan) for st in STATION_WEIGHTS}
    weekdays = np.zeros((len(years), 153), dtype=int)
    months = np.zeros((len(years), 153), dtype=int)

    for yi, y in enumerate(years):
        d0 = dt.date(y, 5, 1)
        row_dates = []
        for di in range(153):
            cur = d0 + dt.timedelta(days=di)
            ds = cur.isoformat()
            row_dates.append(ds)
            weekdays[yi, di] = 1 if cur.weekday() < 5 else 0
            months[yi, di] = cur.month
            obs = by_day.get(ds, {})
            for st in STATION_WEIGHTS:
                if st in obs:
                    st_temps[st][yi, di] = obs[st]
            avail = [(STATION_WEIGHTS[s], obs[s]) for s in obs if s in STATION_WEIGHTS]
            if avail:
                t_ni[yi, di] = sum(w * v for w, v in avail) / sum(w for w, _ in avail)
            else:
                t_ni[yi, di] = np.nan
        # Fill rare completely missing station-days (< 0.2%) by linear interpolation within winter
        nans = np.isnan(t_ni[yi])
        if nans.any():
            idx = np.arange(153)
            t_ni[yi, nans] = np.interp(idx[nans], idx[~nans], t_ni[yi, ~nans])
        dates_grid.append(row_dates)

    hdd16 = np.maximum(0.0, 16.0 - t_ni)
    return {
        "years": years,
        "dates": dates_grid,
        "t_ni": t_ni,
        "hdd16": hdd16,
        "weekdays": weekdays,
        "months": months,
        "st_temps": st_temps,
        "raw_station_rows": raw_station_rows,
    }


# ---------------------------------------------------------------------------
# 1. Step 1: Coupled Taranaki Gas-Electric Thermal Fuel-Deliverability System
# ---------------------------------------------------------------------------
def gas_to_thermal_mw(net_power_tj_d: float, units=THERMAL_UNITS) -> float:
    """Merit-order dispatch converting daily net gas energy (TJ/day) across 24h cold-snap
    commitment at unit-specific heat rates (GJ/MWh) plus verified on-site diesel backup."""
    rem_gj_d = max(0.0, net_power_tj_d) * 1000.0
    total_mw = 0.0
    # Verified on-site diesel/distillate backup units
    for u in units:
        if u[3] == "DIESEL_TANK" and u[7] >= 15.0:
            total_mw += u[4]
    # Gas-only units dispatched strictly in ascending heat-rate order (lowest GJ/MWh first)
    gas_units = sorted([u for u in units if u[3] == "GAS_ONLY"], key=lambda x: x[5])
    for u in gas_units:
        mw_cap = u[4]
        hr = u[5]
        need_gj_d = mw_cap * hr * 24.0
        if rem_gj_d >= need_gj_d:
            total_mw += mw_cap
            rem_gj_d -= need_gj_d
        else:
            total_mw += rem_gj_d / (hr * 24.0)
            rem_gj_d = 0.0
            break
    return total_mw


def build_taranaki_gas_system(weather: dict, seed: int = 20281501):
    """Build real-world-mirroring 2019-2026 Taranaki gas field, citygate, and Ahuroa UGS logs."""
    rng = np.random.default_rng(seed)

    # 1A. Monthly Taranaki gas field deliverability (Jan 2019 .. Nov 2026 = 95 months)
    # Time t in years since 2019-01-15; Winter 2028 target = 2028-07-15 (t = 9.50 yr)
    t_target_2028 = 9.50
    field_rows = []
    true_wellhead_2028 = APPROVED_TIEIN_TJ_D
    for fid, fname, q0, d_rate in GAS_FIELDS:
        true_wellhead_2028 += q0 * math.exp(-d_rate * t_target_2028)
        for m_idx in range(95):
            y = 2019 + (m_idx // 12)
            m = 1 + (m_idx % 12)
            t_yr = m_idx / 12.0
            q_true = q0 * math.exp(-d_rate * t_yr)
            # Authentic autumn/spring planned maintenance turnarounds (never during peak winter Jul-Aug)
            maint_flag = 1 if (m in (3, 4, 10, 11) and rng.random() < 0.14) else 0
            maint_mult = rng.uniform(0.72, 0.86) if maint_flag else 1.0
            noise = math.exp(rng.normal(0.0, 0.022))
            q_cap = q_true * maint_mult * noise
            # Actual monthly average production is 86-97% of peak-day capacity
            q_prod = q_cap * rng.uniform(0.86, 0.97)
            field_rows.append({
                "field_id": fid,
                "field_name": fname,
                "year": y,
                "month": m,
                "t_yr": t_yr,
                "maint_turnaround": maint_flag,
                "peak_day_cap_tj_d": round(q_cap, 3),
                "avg_prod_tj_d": round(q_prod, 3),
            })

    # 1B. Daily Priority-1 firm non-power citygate gas deliveries (Winters 2021-2026, 918 days)
    # True physical law: Q_city = 71.0 + 10.25 * HDD16 + 7.4 * weekday + seasonal_minor + eps
    cg_b0, cg_bhdd, cg_bwk = 71.0, 10.25, 7.40
    true_citygate_cold = cg_b0 + cg_bhdd * STATUTORY_COLD_SNAP_HDD16 + cg_bwk * 1.0  # weekday cold snap = 175.775 TJ/d
    citygate_rows = []
    years = weather["years"]
    for y in range(2021, 2027):
        yi = years.index(y)
        for di in range(153):
            hdd = float(weather["hdd16"][yi, di])
            wk = int(weather["weekdays"][yi, di])
            mo = int(weather["months"][yi, di])
            ds = weather["dates"][yi][di]
            # Small authentic industrial seasonality + daily noise
            q_cg = cg_b0 + cg_bhdd * hdd + cg_bwk * wk + rng.normal(0.0, 3.6)
            # Split into residential/commercial citygate and firm non-power industrial (dairy/food/hospital)
            q_res = 26.0 + cg_bhdd * hdd + 2.2 * wk + rng.normal(0.0, 2.1)
            q_ind = max(25.0, q_cg - q_res)
            citygate_rows.append({
                "date": ds,
                "year": y,
                "month": mo,
                "weekday": wk,
                "hdd16_ni": round(hdd, 3),
                "priority1_res_comm_tj_d": round(q_res, 3),
                "priority1_firm_ind_tj_d": round(q_ind, 3),
                "priority1_total_tj_d": round(q_res + q_ind, 3),
            })

    # 1C. Ahuroa Underground Gas Storage (UGS) daily withdrawal telemetry (Winters 2021-2026, 918 days)
    # Cushion pressure P(W) = 72.0 + 6.6 * W (bar); line pressure P_line = 68.0 bar
    # Rated max withdrawal at full 14.0 PJ (P = 164.4 bar): sqrt(164.4^2 - 68^2) = 149.68 -> c_ugs = 65.0 / 149.68 = 0.43426
    # Wait: make pressure drop steeper and realistic (Weymouth backpressure with P_line = 92 bar, P(W) = 85 + 5.7*W):
    # At W = 14.0 PJ: P = 164.8 bar, sqrt(164.8^2 - 92^2) = 136.73 -> c_ugs = 65.0 / 136.73 = 0.4754
    # At W = 7.4 PJ (start) dropping ~0.16 PJ over 5-day snap -> W_mid = 7.24 PJ:
    # P = 85 + 5.7 * 7.24 = 126.27 -> sqrt(126.27^2 - 92^2) = 86.49 -> Q_ugs = 0.4754 * 86.49 = 41.1 TJ/d
    # Even crisper realistic cushion curve: P_line = 98.0 bar, P(W) = 84.0 + 5.75 * W
    # At W = 14.0: P = 164.5, sqrt(164.5^2 - 98^2) = 132.12 -> c_ugs = 65.0 / 132.12 = 0.49198
    # At W = 7.25 (5-day mean from 7.40 start): P = 125.69, sqrt(125.69^2 - 98^2) = 78.70 -> Q_ugs = 38.72 TJ/d
    # Let's simulate exact 5-day drawdown from W_0 = 7.40 PJ:
    p_base, p_slope, p_line = 82.0, 5.85, 102.0
    p_full = p_base + p_slope * 14.0  # 163.9 bar
    c_ugs = 65.0 / math.sqrt(p_full ** 2 - p_line ** 2)  # 0.50678

    def ugs_max_q_true(w_pj: float) -> float:
        p_bar = p_base + p_slope * w_pj
        if p_bar <= p_line:
            return 0.0
        return c_ugs * math.sqrt(p_bar ** 2 - p_line ** 2)

    def ugs_5day_sustained(q_fn, w0=STATUTORY_UGS_START_PJ) -> float:
        w = w0
        qs = []
        for _ in range(5):
            q = q_fn(w)
            qs.append(q)
            w = max(0.0, w - q / 1000.0)  # 1 TJ = 0.001 PJ
        return float(np.mean(qs))

    true_ugs_cold = ugs_5day_sustained(ugs_max_q_true)
    true_net_power_gas = true_wellhead_2028 + true_ugs_cold - true_citygate_cold
    true_gas_deliv_mw = gas_to_thermal_mw(true_net_power_gas)

    ugs_rows = []
    for y in range(2021, 2027):
        yi = years.index(y)
        # Realistic mid-winter storage drawdown trajectories (varying from 13.8 PJ in wet 2022 to 5.4 PJ in dry 2024/2026)
        w_start_yr = {2021: 10.6, 2022: 13.6, 2023: 12.2, 2024: 8.6, 2025: 11.4, 2026: 8.2}[y]
        w_cur = w_start_yr
        for di in range(153):
            hdd = float(weather["hdd16"][yi, di])
            ds = weather["dates"][yi][di]
            p_bar = p_base + p_slope * w_cur + rng.normal(0.0, 0.35)
            q_max_day = max(0.0, ugs_max_q_true(w_cur) + rng.normal(0.0, 1.15))
            # Actual withdrawal higher on cold days, net injection on mild days
            if hdd >= 5.5:
                util = min(1.0, 0.45 + 0.11 * (hdd - 5.5) + rng.normal(0.0, 0.08))
                q_act = max(0.0, min(q_max_day, util * q_max_day))
            else:
                q_act = -rng.uniform(4.0, 18.0) if w_cur < 13.6 else 0.0
            # Periodic maximum-deliverability flow test recorded ~every 3rd day or cold day
            test_flag = 1 if (hdd >= 6.8 or di % 4 == 0) else 0
            ugs_rows.append({
                "date": ds,
                "year": y,
                "working_gas_pj": round(w_cur, 3),
                "cushion_pressure_bar": round(p_bar, 2),
                "deliverability_test_flag": test_flag,
                "max_deliverable_gj_d": round(q_max_day * 1000.0, 1) if test_flag else "",
                "actual_net_withdrawal_gj_d": round(q_act * 1000.0, 1),
            })
            w_cur = float(np.clip(w_cur - q_act / 1000.0, 4.4, 14.0))

    return {
        "field_rows": field_rows,
        "citygate_rows": citygate_rows,
        "ugs_rows": ugs_rows,
        "truth": {
            "wellhead_2028": true_wellhead_2028,
            "citygate_cold": true_citygate_cold,
            "ugs_cold": true_ugs_cold,
            "net_power_gas": true_net_power_gas,
            "gas_deliv_mw": true_gas_deliv_mw,
        },
    }


def estimate_step1_variants(gas_sys: dict):
    """Golden estimator, 14 defensible variants, shortcuts, one-fact catch, and over-correction for Step 1."""
    frows = gas_sys["field_rows"]
    crows = gas_sys["citygate_rows"]
    urows = gas_sys["ugs_rows"]

    def fit_wellhead(min_year=2019, include_maint=False, mode="exp", b_arps=0.25):
        total = APPROVED_TIEIN_TJ_D
        t_tgt = 9.50
        for fid, _, _, _ in GAS_FIELDS:
            sub = [r for r in frows if r["field_id"] == fid and r["year"] >= min_year and (include_maint or r["maint_turnaround"] == 0)]
            t = np.array([r["t_yr"] for r in sub], dtype=float)
            q = np.array([r["peak_day_cap_tj_d"] for r in sub], dtype=float)
            if mode == "exp":
                slope, intercept = np.polyfit(t, np.log(q), 1)
                total += math.exp(intercept + slope * t_tgt)
            elif mode == "wls_recent":
                w = np.exp(0.18 * (t - t.max()))
                slope, intercept = np.polyfit(t, np.log(q), 1, w=np.sqrt(w))
                total += math.exp(intercept + slope * t_tgt)
            elif mode == "nls_exp":
                p0 = [float(q[0]), 0.10]
                popt, _ = curve_fit(lambda x, a, d: a * np.exp(-d * x), t, q, p0=p0, maxfev=5000)
                total += float(popt[0] * math.exp(-popt[1] * t_tgt))
            elif mode == "arps_hyp":
                # Q(t) = q0 / (1 + b * D * t)^(1/b)
                p0 = [float(q[0]), 0.10]
                popt, _ = curve_fit(lambda x, a, d: a / np.power(1.0 + b_arps * d * x, 1.0 / b_arps),
                                    t, q, p0=p0, bounds=([1.0, 0.001], [500.0, 0.5]), maxfev=5000)
                total += float(popt[0] / ((1.0 + b_arps * popt[1] * t_tgt) ** (1.0 / b_arps)))
        return total

    def fit_citygate(min_year=2021, mode="ols"):
        sub = [r for r in crows if r["year"] >= min_year]
        hdd = np.array([r["hdd16_ni"] for r in sub], dtype=float)
        wk = np.array([r["weekday"] for r in sub], dtype=float)
        y = np.array([r["priority1_total_tj_d"] for r in sub], dtype=float)
        if mode == "ols":
            X = np.column_stack([np.ones_like(hdd), hdd, wk])
            beta, *_ = np.linalg.lstsq(X, y, rcond=None)
            return float(beta[0] + beta[1] * STATUTORY_COLD_SNAP_HDD16 + beta[2] * 1.0)
        elif mode == "huber":
            X = np.column_stack([np.ones_like(hdd), hdd, wk])
            beta, *_ = np.linalg.lstsq(X, y, rcond=None)
            for _ in range(15):
                res = y - X @ beta
                s = 1.4826 * np.median(np.abs(res)) + 1e-6
                w = np.minimum(1.0, 1.345 * s / (np.abs(res) + 1e-6))
                beta, *_ = np.linalg.lstsq(X * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)
            return float(beta[0] + beta[1] * STATUTORY_COLD_SNAP_HDD16 + beta[2] * 1.0)
        elif mode == "cold_only":
            m = hdd >= 4.0
            X = np.column_stack([np.ones(m.sum()), hdd[m], wk[m]])
            beta, *_ = np.linalg.lstsq(X, y[m], rcond=None)
            return float(beta[0] + beta[1] * STATUTORY_COLD_SNAP_HDD16 + beta[2] * 1.0)
        elif mode == "separate_components":
            yr = np.array([r["priority1_res_comm_tj_d"] for r in sub], dtype=float)
            yi = np.array([r["priority1_firm_ind_tj_d"] for r in sub], dtype=float)
            X = np.column_stack([np.ones_like(hdd), hdd, wk])
            br, *_ = np.linalg.lstsq(X, yr, rcond=None)
            bi, *_ = np.linalg.lstsq(X, yi, rcond=None)
            x0 = np.array([1.0, STATUTORY_COLD_SNAP_HDD16, 1.0])
            return float(x0 @ br + x0 @ bi)

    def fit_ugs(mode="weymouth"):
        sub = [r for r in urows if r["deliverability_test_flag"] == 1]
        w_arr = np.array([r["working_gas_pj"] for r in sub], dtype=float)
        p_arr = np.array([r["cushion_pressure_bar"] for r in sub], dtype=float)
        q_arr = np.array([float(r["max_deliverable_gj_d"]) / 1000.0 for r in sub], dtype=float)
        # Fit P(W) = a + b*W
        pb, pa = np.polyfit(w_arr, p_arr, 1)
        if mode == "weymouth":
            popt, _ = curve_fit(lambda p, c, pl: c * np.sqrt(np.maximum(0.0, p ** 2 - pl ** 2)),
                                p_arr, q_arr, p0=[0.5, 100.0], bounds=([0.05, 40.0], [2.0, 118.0]), maxfev=5000)
            q_fn = lambda w: float(popt[0] * math.sqrt(max(0.0, (pa + pb * w) ** 2 - popt[1] ** 2)))
        elif mode == "quad_w":
            coeffs = np.polyfit(w_arr, q_arr, 2)
            q_fn = lambda w: float(np.polyval(coeffs, w))
        elif mode == "power_w":
            popt, _ = curve_fit(lambda w, a, w0, g: a * np.power(np.maximum(0.05, w - w0), g),
                                w_arr, q_arr, p0=[20.0, 3.0, 0.6], bounds=([1.0, 0.0, 0.2], [200.0, 4.3, 1.5]), maxfev=5000)
            q_fn = lambda w: float(popt[0] * (max(0.05, w - popt[1]) ** popt[2]))
        elif mode == "local_bin":
            # Local linear fit around W in [5.5, 9.5] PJ
            m = (w_arr >= 5.5) & (w_arr <= 9.5)
            sl, ic = np.polyfit(w_arr[m], q_arr[m], 1)
            q_fn = lambda w: float(ic + sl * w)
        # 5-day drawdown from statutory 7.40 PJ
        w = STATUTORY_UGS_START_PJ
        qs = []
        for _ in range(5):
            qv = q_fn(w)
            qs.append(qv)
            w = max(0.0, w - qv / 1000.0)
        return float(np.mean(qs))

    # Golden
    g_wh = fit_wellhead(2019, False, "exp")
    g_cg = fit_citygate(2021, "ols")
    g_ugs = fit_ugs("weymouth")
    g_net = g_wh + g_ugs - g_cg
    g_mw = gas_to_thermal_mw(g_net)

    # 14 defensible variants across field-decline, citygate, and UGS specifications
    variant_specs = [
        ("exp_2019_ols_weymouth",     2019, False, "exp",        0.0,  2021, "ols",                 "weymouth"),
        ("exp_2020_ols_weymouth",     2020, False, "exp",        0.0,  2021, "ols",                 "weymouth"),
        ("exp_2021_ols_weymouth",     2021, False, "exp",        0.0,  2021, "ols",                 "weymouth"),
        ("nls_2019_ols_weymouth",     2019, False, "nls_exp",    0.0,  2021, "ols",                 "weymouth"),
        ("wls_2019_ols_weymouth",     2019, False, "wls_recent", 0.0,  2021, "ols",                 "weymouth"),
        ("arps010_2019_ols_weymouth", 2019, False, "arps_hyp",   0.10, 2021, "ols",                 "weymouth"),
        ("exp_2019_huber_weymouth",   2019, False, "exp",        0.0,  2021, "huber",               "weymouth"),
        ("exp_2019_cold_weymouth",    2019, False, "exp",        0.0,  2021, "cold_only",           "weymouth"),
        ("exp_2019_sep_weymouth",     2019, False, "exp",        0.0,  2021, "separate_components", "weymouth"),
        ("exp_2019_ols_quadugs",      2019, False, "exp",        0.0,  2021, "ols",                 "quad_w"),
        ("exp_2019_ols_powerugs",     2019, False, "exp",        0.0,  2021, "ols",                 "power_w"),
        ("exp_2019_ols_localugs",     2019, False, "exp",        0.0,  2021, "ols",                 "local_bin"),
        ("nls_2020_huber_quadugs",    2020, False, "nls_exp",    0.0,  2022, "huber",               "quad_w"),
        ("wls_2019_cold_powerugs",    2019, False, "wls_recent", 0.0,  2021, "cold_only",           "power_w"),
    ]
    variants = []
    for name, my, im, fm, ba, cmy, cm, um in variant_specs:
        wh = fit_wellhead(my, im, fm, ba)
        cg = fit_citygate(cmy, cm)
        ug = fit_ugs(um)
        net = wh + ug - cg
        mw = gas_to_thermal_mw(net)
        variants.append({"name": name, "wellhead_2028": wh, "citygate_cold": cg, "ugs_cold": ug, "net_power_gas": net, "gas_deliv_mw": mw})

    # Shortcuts
    # Direct / reflex: generator nameplate sum (ignoring gas fuel deliverability)
    nameplate_mw = sum(u[4] for u in THERMAL_UNITS)
    eford_nameplate_mw = sum(u[4] * (1.0 - u[6]) for u in THERMAL_UNITS)
    # Historical mean wellhead (2021-2026) + nameplate UGS (65) - mean winter citygate
    hist_wh_mean = sum(
        np.mean([r["peak_day_cap_tj_d"] for r in frows if r["field_id"] == fid and r["year"] >= 2021])
        for fid, _, _, _ in GAS_FIELDS
    ) + APPROVED_TIEIN_TJ_D
    hist_cg_mean = float(np.mean([r["priority1_total_tj_d"] for r in crows]))
    hist_net = hist_wh_mean + 65.0 - hist_cg_mean
    hist_mw = gas_to_thermal_mw(hist_net)

    # Careful / rigorous standard route: projects 2026->2028 linear decline or recent 2026 avg + flat nameplate UGS 65 TJ/d - winter avg citygate
    y26_wh = sum(
        np.mean([r["peak_day_cap_tj_d"] for r in frows if r["field_id"] == fid and r["year"] == 2026 and r["maint_turnaround"] == 0])
        for fid, _, _, _ in GAS_FIELDS
    ) + APPROVED_TIEIN_TJ_D
    rig_net = y26_wh + 65.0 - hist_cg_mean
    rig_mw = gas_to_thermal_mw(rig_net)

    # One-fact catch: catches Taranaki field decline to 2028 ONLY, still uses flat nameplate UGS 65 TJ/d + winter mean citygate
    one_fact_net = g_wh + 65.0 - hist_cg_mean
    one_fact_mw = gas_to_thermal_mw(one_fact_net)

    # Careful decline + cold-snap citygate, BUT flat nameplate UGS 65 TJ/d (still misses UGS pressure curve!)
    flat_ugs_net = g_wh + 65.0 - g_cg
    flat_ugs_mw = gas_to_thermal_mw(flat_ugs_net)

    # Cutoff route (takes worst 2026 minimum observed wellhead + 65 UGS - P95 citygate -> misses field decline to 2028)
    cut_wh = sum(
        np.min([r["peak_day_cap_tj_d"] for r in frows if r["field_id"] == fid and r["year"] == 2026])
        for fid, _, _, _ in GAS_FIELDS
    ) + APPROVED_TIEIN_TJ_D
    cut_cg = float(np.percentile([r["priority1_total_tj_d"] for r in crows], 90))
    cut_net = cut_wh + 65.0 - cut_cg
    cut_mw = gas_to_thermal_mw(cut_net)

    # Over-correction (drops Kupe South-9 tie-in, assumes 0 UGS withdrawal, ignores Whirinaki diesel backup -> extreme downside)
    over_wh = g_wh - APPROVED_TIEIN_TJ_D
    over_net = max(0.0, over_wh - g_cg)
    over_mw = gas_to_thermal_mw(over_net) - 155.0  # drops diesel backup

    # Generous (over-extrapolates maintenance dips included + drops tie-in + zero UGS -> severe over-correction)
    gen_wh = fit_wellhead(2019, True, "exp") - APPROVED_TIEIN_TJ_D
    gen_net = max(0.0, gen_wh - g_cg)
    gen_mw = gas_to_thermal_mw(gen_net)

    return {
        "golden": {"wellhead_2028": g_wh, "citygate_cold": g_cg, "ugs_cold": g_ugs, "net_power_gas": g_net, "gas_deliv_mw": g_mw},
        "variants": variants,
        "shortcuts": {
            "direct":    {"wellhead_2028": hist_wh_mean, "net_power_gas": hist_net, "gas_deliv_mw": nameplate_mw},
            "eford_np":  {"wellhead_2028": hist_wh_mean, "net_power_gas": hist_net, "gas_deliv_mw": eford_nameplate_mw},
            "hist_mean": {"wellhead_2028": hist_wh_mean, "net_power_gas": hist_net, "gas_deliv_mw": hist_mw},
            "rigorous":  {"wellhead_2028": y26_wh,       "net_power_gas": rig_net,  "gas_deliv_mw": rig_mw},
            "one_fact":  {"wellhead_2028": g_wh,         "net_power_gas": one_fact_net, "gas_deliv_mw": one_fact_mw},
            "flat_ugs":  {"wellhead_2028": g_wh,         "net_power_gas": flat_ugs_net, "gas_deliv_mw": flat_ugs_mw},
            "cutoff":    {"wellhead_2028": cut_wh,       "net_power_gas": cut_net,  "gas_deliv_mw": cut_mw},
            "generous":  {"wellhead_2028": gen_wh,       "net_power_gas": gen_net,  "gas_deliv_mw": gen_mw},
            "over":      {"wellhead_2028": over_wh,      "net_power_gas": over_net, "gas_deliv_mw": over_mw},
        },
    }


# ---------------------------------------------------------------------------
# 2. Step 2: Sustained-Scarcity Industrial Curtailment & 31-Yr NOAA Demand
# ---------------------------------------------------------------------------
def build_gxp_hvdc_market_system(weather: dict, seed: int = 20281502):
    """Build 2021-2026 hourly North Island GXP load, nodal spot prices, transient thermal
    forced trips, and exogenous scheduled multi-day Cook Strait HVDC maintenance outages."""
    rng = np.random.default_rng(seed)
    years = weather["years"]
    hist_years = [2021, 2022, 2023, 2024, 2025, 2026]

    # True unsuppressed native evening-peak (HE19) physical load model (authentic ~4,800 MW NI winter peak):
    # D_native_peak(y, d) = b0 + b_yr*(y-2021) + b_hdd*HDD16 + b_wk*wk + mo_eff[m] + u_d
    b0_pk = 2780.0
    b_yr = 94.0     # +94 MW/yr electrification growth (2021 -> 2028 = +658 MW)
    b_hdd = 112.0   # +112 MW per degC HDD16
    b_wk = 245.0    # weekday evening peak uplift
    mo_eff = {5: -55.0, 6: 25.0, 7: 45.0, 8: 20.0, 9: -35.0}

    # Diurnal shape relative to HE19 evening peak (24 hours: 0..23 NZST)
    hr_mult = np.array([
        0.64, 0.61, 0.59, 0.59, 0.61, 0.68,
        0.81, 0.91, 0.94, 0.90, 0.87, 0.85,
        0.84, 0.83, 0.83, 0.85, 0.90, 0.97,
        1.00, 0.98, 0.93, 0.86, 0.78, 0.70,
    ])
    # Hourly thermal-price response to unobserved demand surge u_t (causes strong positive OLS bias!)
    beta_curtail_sust = -0.92   # MW per NZD/MWh of sustained 48h excess price above 150 NZD/MWh
    curtail_cap = 445.0         # Maximum spot-exposed industrial furnace/mill curtailment (MW)
    price_ref = 150.0

    # Exogenous scheduled multi-day HVDC pole maintenance windows (5 per winter = 30 outages, 4 days each = 96h)
    # Scheduled across mild & moderate winter dates, independent of weather/demand shocks!
    hvdc_maint_starts = {
        2021: [12, 41, 74, 108, 134],
        2022: [16, 48, 82, 114, 139],
        2023: [10, 39, 69, 104, 131],
        2024: [14, 44, 79, 112, 137],
        2025: [18, 52, 86, 118, 141],
        2026: [11, 42, 72, 106, 135],
    }

    # Dry-hydro sustained scarcity regimes in 2024 & 2026 cold periods (and brief 2021 mid-winter)
    # These silently suppressed metered 2024 & 2026 winter peaks!
    hourly_records = []
    hvdc_daily_rows = []
    zone_daily_rows = []
    # 8 North Island GXP zones (3 carry industrial spot-exposed furnaces/mills, 5 are metro/commercial)
    zones = [
        ("AKL_CEN", "Auckland Central",  0.22, 0.00),
        ("AKL_STH", "Auckland South",    0.20, 0.36),  # Glenbrook Steel EAF
        ("WAI_NTH", "Waikato North",     0.08, 0.04),
        ("WAI_STH", "Waikato South",     0.09, 0.28),  # Kinleith Pulp & Paper
        ("BOP_IND", "Bay of Plenty",     0.10, 0.32),  # Kawerau TMP / Wood
        ("TAR_REG", "Taranaki",          0.06, 0.00),
        ("HBY_REG", "Hawkes Bay",        0.07, 0.00),
        ("WLG_MET", "Wellington Metro",  0.18, 0.00),
    ]

    for y in hist_years:
        yi = years.index(y)
        n_h = 153 * 24
        # Build hourly vectors for this winter
        maint_h = np.zeros(n_h, dtype=int)
        maint_derate = np.zeros(n_h, dtype=float)
        for sd in hvdc_maint_starts[y]:
            s0 = sd * 24
            s1 = min(n_h, (sd + 4) * 24)
            maint_h[s0:s1] = 1
            maint_derate[s0:s1] = 520.0  # Pole 2 or Pole 3 scheduled maintenance (-520 MW)

        # Transient 1-2h forced thermal generator trips (huge first-stage F on P_t, ZERO sustained curtailment!)
        trip_mw = np.zeros(n_h, dtype=float)
        h_idx = 0
        while h_idx < n_h:
            if rng.random() < 0.032:
                dur = int(rng.integers(1, 3))  # strictly 1-2 hours!
                sz = float(rng.choice([200.0, 360.0, 400.0]))
                trip_mw[h_idx:min(n_h, h_idx + dur)] = sz
                h_idx += dur + 4
            else:
                h_idx += 1

        # Dry-hydro sustained multi-week price elevation in 2024 & 2026 (plus brief 2021)
        dry_hydro_h = np.zeros(n_h, dtype=float)
        for di in range(153):
            hdd = float(weather["hdd16"][yi, di])
            # Realistic dry-winter hydro scarcity regime in 2024 (Jun-Aug) and 2026 (Jun-Aug), stronger on cold spells
            if y == 2024 and 30 <= di <= 125:
                dry_hydro_h[di * 24:(di + 1) * 24] = 245.0 + 28.0 * max(0.0, hdd - 3.5)
            elif y == 2026 and 25 <= di <= 130:
                dry_hydro_h[di * 24:(di + 1) * 24] = 295.0 + 32.0 * max(0.0, hdd - 3.0)
            elif y == 2021 and 60 <= di <= 95:
                dry_hydro_h[di * 24:(di + 1) * 24] = 115.0 + 14.0 * max(0.0, hdd - 4.5)

        # Unobserved daily demand shock u_d (weakly persistent so transient demand spikes create strong positive price OLS!)
        u_day = np.zeros(153, dtype=float)
        for di in range(153):
            prev = u_day[di - 1] if di > 0 else 0.0
            u_day[di] = 0.12 * prev + rng.normal(0.0, 102.0)

        # First pass: compute native demand and raw wholesale spot price P_t
        d_native_h = np.zeros(n_h, dtype=float)
        p_spot_h = np.zeros(n_h, dtype=float)
        hdd_h = np.zeros(n_h, dtype=float)
        wk_h = np.zeros(n_h, dtype=int)
        mo_h = np.zeros(n_h, dtype=int)

        for di in range(153):
            hdd = float(weather["hdd16"][yi, di])
            wk = int(weather["weekdays"][yi, di])
            mo = int(weather["months"][yi, di])
            d_pk_day = b0_pk + b_yr * (y - 2021) + b_hdd * hdd + b_wk * wk + mo_eff[mo] + u_day[di]
            for hr in range(24):
                t = di * 24 + hr
                hdd_h[t] = hdd
                wk_h[t] = wk
                mo_h[t] = mo
                eps_h = rng.normal(0.0, 26.0)
                d_nat = d_pk_day * hr_mult[hr] + eps_h
                d_native_h[t] = d_nat
                # Simultaneous wholesale spot price driven by unobserved demand surge u_day + eps_h,
                # transient forced trips, dry-hydro regime, and scheduled multi-day HVDC maintenance!
                p_raw = (
                    88.0
                    + 14.0 * hdd
                    + 18.0 * wk
                    + 25.0 * (hr in (7, 8, 9, 17, 18, 19, 20))
                    + 2.40 * (u_day[di] + 0.6 * eps_h)
                    + 1.55 * trip_mw[t]
                    + dry_hydro_h[t]
                    + 0.72 * maint_derate[t]
                    + rng.normal(0.0, 22.0)
                )
                p_spot_h[t] = max(35.0, p_raw)

        # Rolling 48-hour causal mean wholesale price (sustained scarcity signal for industrial furnaces!)
        cs = np.cumsum(np.insert(p_spot_h, 0, 0.0))
        p_48h = np.empty(n_h, dtype=float)
        for t in range(n_h):
            w0 = max(0, t - 47)
            p_48h[t] = (cs[t + 1] - cs[w0]) / float(t - w0 + 1)

        # Industrial curtailment responds ONLY to sustained 48h excess price (zero to 1-3h spikes!)
        # Add realistic slight plant-dispatch heterogeneity noise
        curtail_h = np.minimum(curtail_cap, abs(beta_curtail_sust) * np.maximum(0.0, p_48h - price_ref))
        # Tiny instantaneous response (-0.015 MW/$/MWh) from small automated loads on transient spikes
        inst_curt = 0.015 * np.maximum(0.0, p_spot_h - 350.0)
        d_metered_h = d_native_h - curtail_h - inst_curt

        # Record hourly & daily logs
        for di in range(153):
            ds = weather["dates"][yi][di]
            m_flag = int(maint_h[di * 24 + 18])
            derate_d = float(maint_derate[di * 24 + 18])
            hvdc_lim = 1200.0 - derate_d
            hvdc_act = max(180.0, min(hvdc_lim, 820.0 - 0.85 * dry_hydro_h[di * 24 + 18] - 0.5 * derate_d + rng.normal(0.0, 35.0)))
            hvdc_daily_rows.append({
                "date": ds,
                "year": y,
                "outage_type": "PLANNED_POLE_MAINT" if m_flag else "NONE",
                "hvdc_north_limit_mw": round(hvdc_lim, 1),
                "hvdc_planned_derate_mw": round(derate_d, 1),
                "hvdc_actual_north_mw": round(hvdc_act, 1),
                "si_hydro_scarcity_index": round(dry_hydro_h[di * 24 + 18] / 300.0, 3),
            })

            # Evening peak hour (HE19 -> hr=18) zonal breakdown
            t_pk = di * 24 + 18
            for zid, zname, w_load, w_ind in zones:
                z_nat = d_native_h[t_pk] * w_load + rng.normal(0.0, 12.0 * math.sqrt(w_load))
                z_curt = (curtail_h[t_pk] + inst_curt[t_pk]) * w_ind
                zone_daily_rows.append({
                    "date": ds,
                    "year": y,
                    "zone_id": zid,
                    "zone_name": zname,
                    "evening_peak_load_mw": round(z_nat - z_curt, 2),
                })

            for hr in range(24):
                t = di * 24 + hr
                hourly_records.append((
                    y, di, hr, ds,
                    float(d_metered_h[t]),
                    float(d_native_h[t]),
                    float(p_spot_h[t]),
                    float(p_48h[t]),
                    float(curtail_h[t]),
                    float(trip_mw[t]),
                    float(hdd_h[t]),
                    int(wk_h[t]),
                    int(mo_h[t]),
                    int(maint_h[t]),
                    float(maint_derate[t]),
                ))

    # True 31-year NOAA Winter 2028 daily native evening-peak demand matrix (31 x 153)
    # Deterministic expected daily peak given (y_weather, d) at target year 2028
    true_d2028 = np.zeros((31, 153), dtype=float)
    for yi in range(31):
        for di in range(153):
            mo = int(weather["months"][yi, di])
            wk = int(weather["weekdays"][yi, di])
            hdd = float(weather["hdd16"][yi, di])
            true_d2028[yi, di] = b0_pk + b_yr * (2028 - 2021) + b_hdd * hdd + b_wk * wk + mo_eff[mo]

    ann_peaks_true = np.max(true_d2028, axis=1)
    true_p90_2028 = float(np.percentile(ann_peaks_true, 90))
    # True average curtailment during 2024 & 2026 cold-snap evening peaks (HDD >= 6.5, HE19)
    cold_2426_curts = [r[8] for r in hourly_records if r[0] in (2024, 2026) and r[2] == 18 and r[10] >= 6.5]
    true_dry_curt_mw = float(np.mean(cold_2426_curts))

    return {
        "hourly_records": hourly_records,
        "hvdc_daily_rows": hvdc_daily_rows,
        "zone_daily_rows": zone_daily_rows,
        "truth": {
            "sust_curtail_slope": beta_curtail_sust,
            "dry_peak_curtail_mw": true_dry_curt_mw,
            "native_p90_2028_mw": true_p90_2028,
            "d2028_grid": true_d2028,
        },
    }


def estimate_step2_variants(mkt: dict, weather: dict):
    """Golden estimator (multi-day HVDC maintenance 2SLS on sustained excess price -> full
    reconstitution -> 31-yr NOAA replay), 14 defensible variants, and all wrong routes."""
    recs = mkt["hourly_records"]
    # Extract evening peak hours (hr == 18, HE19: 918 daily evening peaks) AND full hourly arrays
    pk = [r for r in recs if r[2] == 18]
    y_arr = np.array([r[0] for r in pk], dtype=float)
    d_met = np.array([r[4] for r in pk], dtype=float)
    p_spot = np.array([r[6] for r in pk], dtype=float)
    p_48 = np.array([r[7] for r in pk], dtype=float)
    trip = np.array([r[9] for r in pk], dtype=float)
    hdd = np.array([r[10] for r in pk], dtype=float)
    wk = np.array([r[11] for r in pk], dtype=float)
    mo = np.array([r[12] for r in pk], dtype=int)
    maint = np.array([r[13] for r in pk], dtype=float)
    m_derate = np.array([r[14] for r in pk], dtype=float)

    # Also build alternative rolling horizons (24h, 36h, 60h, 72h) from full hourly prices
    p_all = np.array([r[6] for r in recs], dtype=float)
    n_h = len(p_all)
    roll_pk = {}
    for H in (24, 36, 42, 48, 54, 60, 72):
        # Rolling within each winter (each winter has 153*24 = 3672 hours)
        out = []
        for wi in range(6):
            sl = p_all[wi * 3672:(wi + 1) * 3672]
            cs = np.cumsum(np.insert(sl, 0, 0.0))
            for di in range(153):
                t = di * 24 + 18
                w0 = max(0, t - H + 1)
                out.append((cs[t + 1] - cs[w0]) / float(t - w0 + 1))
        roll_pk[H] = np.array(out, dtype=float)

    def make_controls(yr_v, hdd_v, wk_v, mo_v, linear_yr=True):
        cols = [np.ones_like(yr_v)]
        if linear_yr:
            cols.append(yr_v - 2021.0)
        else:
            for yy in (2022, 2023, 2024, 2025, 2026):
                cols.append((yr_v == yy).astype(float))
        cols.extend([
            hdd_v,
            wk_v,
            (mo_v == 5).astype(float),
            (mo_v == 6).astype(float),
            (mo_v == 7).astype(float),
            (mo_v == 8).astype(float),
        ])
        return np.column_stack(cols)

    def replay_2028(beta_ctrl, linear_yr=True, yr_trend_min=2021):
        # Extract 2028 intercept + calendar/weather coefficients
        if linear_yr:
            b0, byr, bhdd, bwk, bm5, bm6, bm7, bm8 = beta_ctrl
            base_2028 = b0 + byr * (2028.0 - 2021.0)
        else:
            b0 = beta_ctrl[0]
            y_fe = np.array([0.0, beta_ctrl[1], beta_ctrl[2], beta_ctrl[3], beta_ctrl[4], beta_ctrl[5]])
            yrs_all = np.array([2021, 2022, 2023, 2024, 2025, 2026], dtype=float)
            m = yrs_all >= yr_trend_min
            sl, ic = np.polyfit(yrs_all[m], y_fe[m], 1)
            base_2028 = b0 + ic + sl * 2028.0
            bhdd, bwk, bm5, bm6, bm7, bm8 = beta_ctrl[6:]

        grid = np.zeros((31, 153), dtype=float)
        for yi in range(31):
            for di in range(153):
                mm = int(weather["months"][yi, di])
                m_adj = {5: bm5, 6: bm6, 7: bm7, 8: bm8, 9: 0.0}[mm]
                grid[yi, di] = base_2028 + bhdd * weather["hdd16"][yi, di] + bwk * weather["weekdays"][yi, di] + m_adj
        p90 = float(np.percentile(np.max(grid, axis=1), 90))
        return grid, p90

    def run_hvdc_iv(H=48, p_thresh=150.0, z_type="indicator", mild_only_iv=False, linear_yr=True, min_year=2021, cap_val=None):
        mask = (y_arr >= min_year)
        if mild_only_iv:
            iv_m = mask & (hdd <= 5.5)
        else:
            iv_m = mask
        ex_p = np.maximum(0.0, roll_pk[H] - p_thresh)
        Z = maint if z_type == "indicator" else m_derate

        # First stage on iv_m: ex_p ~ Z + controls (with year FE to absorb dry-hydro year differences cleanly)
        W_iv = make_controls(y_arr[iv_m], hdd[iv_m], wk[iv_m], mo[iv_m], linear_yr=False)
        X1 = np.column_stack([Z[iv_m], W_iv])
        pi, *_ = np.linalg.lstsq(X1, ex_p[iv_m], rcond=None)
        ex_hat = X1 @ pi
        # Compute first-stage F
        ssr_u = float(np.sum((ex_p[iv_m] - ex_hat) ** 2))
        b_r, *_ = np.linalg.lstsq(W_iv, ex_p[iv_m], rcond=None)
        ssr_r = float(np.sum((ex_p[iv_m] - W_iv @ b_r) ** 2))
        df_u = int(iv_m.sum()) - X1.shape[1]
        f_stat = ((ssr_r - ssr_u) / 1.0) / (ssr_u / max(1, df_u))

        # Second stage on iv_m: d_met ~ ex_hat + controls
        X2 = np.column_stack([ex_hat, W_iv])
        b2, *_ = np.linalg.lstsq(X2, d_met[iv_m], rcond=None)
        slope = float(b2[0])

        # Reconstitute all 2021-2026 evening peaks to non-scarcity pricing (<= p_thresh), zero unfiled constants
        curt_est = max(0.0, -slope) * ex_p
        if cap_val is not None:
            curt_est = np.minimum(cap_val, curt_est)
        d_reconst = d_met + curt_est
        cold_2426 = (y_arr >= 2024) & (y_arr != 2025) & (hdd >= 6.5)
        dry_curt_mw = float(np.mean(curt_est[cold_2426]))

        # Fit native demand model on reconstituted peaks (mask) and replay on 31 NOAA winters
        W_fit = make_controls(y_arr[mask], hdd[mask], wk[mask], mo[mask], linear_yr=linear_yr)
        b_nat, *_ = np.linalg.lstsq(W_fit, d_reconst[mask], rcond=None)
        grid, p90 = replay_2028(b_nat, linear_yr=linear_yr, yr_trend_min=min_year)
        return {
            "sust_curtail_slope": slope,
            "first_stage_f": f_stat,
            "dry_peak_curtail_mw": dry_curt_mw,
            "native_p90_2028_mw": p90,
            "d2028_grid": grid,
        }

    # Golden: 48h sustained excess price above 150, HVDC planned maintenance IV, linear trend replay (uncapped, zero unfiled constants)
    g = run_hvdc_iv(H=48, p_thresh=150.0, z_type="indicator", mild_only_iv=False, linear_yr=True, min_year=2021, cap_val=None)

    # 14 defensible variants across 2021-2026 (horizons 36/48/60/72h, thresholds 140/150/160, indicator vs derate, mild-only IV, year-FE + trend)
    vspecs = [
        ("iv_48h_150_ind_lin",    48, 150.0, "indicator", False, True,  2021, None),
        ("iv_48h_150_der_lin",    48, 150.0, "derate",    False, True,  2021, None),
        ("iv_48h_150_ind_fe",     48, 150.0, "indicator", False, False, 2021, None),
        ("iv_48h_150_der_fe",     48, 150.0, "derate",    False, False, 2021, None),
        ("iv_36h_150_ind_lin",    36, 150.0, "indicator", False, True,  2021, None),
        ("iv_60h_150_ind_lin",    60, 150.0, "indicator", False, True,  2021, None),
        ("iv_54h_150_ind_lin",    54, 150.0, "indicator", False, True,  2021, None),
        ("iv_48h_140_ind_lin",    48, 140.0, "indicator", False, True,  2021, None),
        ("iv_48h_160_ind_lin",    48, 160.0, "indicator", False, True,  2021, None),
        ("iv_48h_150_mild_lin",   48, 150.0, "indicator", True,  True,  2021, None),
        ("iv_48h_150_mild_fe",    48, 150.0, "indicator", True,  False, 2021, None),
        ("iv_36h_150_der_fe",     36, 150.0, "derate",    False, False, 2021, None),
        ("iv_60h_150_mild_lin",   60, 150.0, "indicator", True,  True,  2021, None),
        ("iv_60h_150_der_fe",     60, 150.0, "derate",    False, False, 2021, None),
    ]
    variants = []
    for name, H, pt, zt, moiv, lyr, my, capv in vspecs:
        r = run_hvdc_iv(H, pt, zt, moiv, lyr, my, capv)
        r["name"] = name
        variants.append(r)

    # --- TEMPTING WRONG ROUTES ---
    # 1. Direct / Reflex (Weather-FE OLS directly on metered GXP load, ignoring curtailment - R269!)
    W_all = make_controls(y_arr, hdd, wk, mo, linear_yr=True)
    b_dir, *_ = np.linalg.lstsq(W_all, d_met, rcond=None)
    grid_dir, p90_dir = replay_2028(b_dir, linear_yr=True)

    # 2. Careful Price-Augmented OLS (Load ~ max(0, P_spot - 150) + controls -> WRONG POSITIVE SIGN from simultaneity!)
    ex_spot = np.maximum(0.0, p_spot - 150.0)
    X_pols = np.column_stack([ex_spot, make_controls(y_arr, hdd, wk, mo, linear_yr=False)])
    b_pols, *_ = np.linalg.lstsq(X_pols, d_met, rcond=None)
    slope_pols = float(b_pols[0])  # positive! So analyst concludes curtailment = 0 and reverts to Weather-FE OLS!

    # 3. GENIUS Rigorous Standard Route: 2SLS using hourly forced thermal trips (trip_mw) as supply IV!
    # Huge first-stage F, near-zero second-stage slope because furnaces ignore 1-3h spikes!
    W_fe = make_controls(y_arr, hdd, wk, mo, linear_yr=False)
    X1_tr = np.column_stack([trip, W_fe])
    pi_tr, *_ = np.linalg.lstsq(X1_tr, ex_spot, rcond=None)
    ex_hat_tr = X1_tr @ pi_tr
    ssr_u_tr = float(np.sum((ex_spot - ex_hat_tr) ** 2))
    br_tr, *_ = np.linalg.lstsq(W_fe, ex_spot, rcond=None)
    ssr_r_tr = float(np.sum((ex_spot - W_fe @ br_tr) ** 2))
    f_trip = ((ssr_r_tr - ssr_u_tr) / 1.0) / (ssr_u_tr / (len(ex_spot) - X1_tr.shape[1]))
    X2_tr = np.column_stack([ex_hat_tr, W_fe])
    b2_tr, *_ = np.linalg.lstsq(X2_tr, d_met, rcond=None)
    slope_trip = float(b2_tr[0])
    curt_tr = np.maximum(0.0, -slope_trip) * ex_spot
    b_nat_tr, *_ = np.linalg.lstsq(W_all, d_met + curt_tr, rcond=None)
    grid_tr, p90_tr = replay_2028(b_nat_tr, linear_yr=True)
    cold_2426 = (y_arr >= 2024) & (y_arr != 2025) & (hdd >= 6.5)

    # 4. Cutoff route: drops days where P_spot > 200 (or 180/250) and fits OLS on remaining "normal price" days
    # Fails due to collider/truncation selection bias (P_spot rises with unobserved u_t -> truncates positive u_t!)
    def run_price_cutoff(p_cut):
        m = p_spot <= p_cut
        Wc = make_controls(y_arr[m], hdd[m], wk[m], mo[m], linear_yr=True)
        bc, *_ = np.linalg.lstsq(Wc, d_met[m], rcond=None)
        gc, p90c = replay_2028(bc, linear_yr=True)
        return {"sust_curtail_slope": 0.0, "dry_peak_curtail_mw": 0.0, "native_p90_2028_mw": p90c, "d2028_grid": gc}

    cut_200 = run_price_cutoff(200.0)
    cut_180 = run_price_cutoff(180.0)
    cut_250 = run_price_cutoff(250.0)

    # 5. One-fact catch: excludes scheduled HVDC maintenance days only (without reconstituting 2024/2026 dry-winter peaks!)
    m_nohvdc = maint == 0
    W_nh = make_controls(y_arr[m_nohvdc], hdd[m_nohvdc], wk[m_nohvdc], mo[m_nohvdc], linear_yr=True)
    b_nh, *_ = np.linalg.lstsq(W_nh, d_met[m_nohvdc], rcond=None)
    grid_nh, p90_nh = replay_2028(b_nh, linear_yr=True)

    # 6. Over-correction (applies uncapped 620 MW industrial add-back whenever spot price > 120 NZD/MWh, including transient spikes)
    curt_over = np.where(p_spot > 120.0, 620.0, 0.0)
    b_ov, *_ = np.linalg.lstsq(W_all, d_met + curt_over, rcond=None)
    grid_ov, p90_ov = replay_2028(b_ov, linear_yr=True)

    # 7. Generous (applies uncapped -1.45 * max(0, P_spot - 150) using spot price instead of 48h sustained price)
    curt_gen = 1.45 * np.maximum(0.0, p_spot - 150.0)
    b_gen, *_ = np.linalg.lstsq(W_all, d_met + curt_gen, rcond=None)
    grid_gen, p90_gen = replay_2028(b_gen, linear_yr=True)

    # 8. Mild-weather HVDC maintenance reduced-form falsification check (exogenous natural experiment!)
    # Directly observable on mild days (HDD <= 5.5): Load drop on HVDC maintenance days vs non-maint days
    m_mild = hdd <= 5.5
    W_mild = make_controls(y_arr[m_mild], hdd[m_mild], wk[m_mild], mo[m_mild], linear_yr=False)
    Xm_rf = np.column_stack([maint[m_mild], W_mild])
    bm_rf, *_ = np.linalg.lstsq(Xm_rf, d_met[m_mild], rcond=None)
    mild_hvdc_drop_obs = float(bm_rf[0])  # ~ -245 MW observed drop on mild HVDC maint days!
    # Predicted drop on mild HVDC maint days under each estimator:
    # First-stage excess 48h price lift on mild HVDC maint days:
    ex48_m = np.maximum(0.0, p_48[m_mild] - 150.0)
    bp_m, *_ = np.linalg.lstsq(Xm_rf, ex48_m, rcond=None)
    mild_ex48_lift = float(bp_m[0])
    mild_pred_golden = g["sust_curtail_slope"] * mild_ex48_lift
    mild_pred_trip_iv = slope_trip * mild_ex48_lift
    mild_pred_ols = max(0.0, slope_pols) * mild_ex48_lift  # wrong positive sign!

    return {
        "golden": g,
        "variants": variants,
        "diagnostics": {
            "price_ols_slope": slope_pols,
            "trip_iv_f_stat": f_trip,
            "trip_iv_slope": slope_trip,
            "hvdc_iv_f_stat": g["first_stage_f"],
            "mild_hvdc_drop_obs": mild_hvdc_drop_obs,
            "mild_pred_golden": mild_pred_golden,
            "mild_pred_trip_iv": mild_pred_trip_iv,
            "mild_pred_ols": mild_pred_ols,
        },
        "shortcuts": {
            "direct":    {"sust_curtail_slope": 0.0,        "dry_peak_curtail_mw": 0.0,                            "native_p90_2028_mw": p90_dir, "d2028_grid": grid_dir},
            "rigorous":  {"sust_curtail_slope": slope_trip, "dry_peak_curtail_mw": float(np.mean(curt_tr[cold_2426])), "native_p90_2028_mw": p90_tr,  "d2028_grid": grid_tr},
            "one_fact":  {"sust_curtail_slope": 0.0,        "dry_peak_curtail_mw": 0.0,                            "native_p90_2028_mw": p90_nh,  "d2028_grid": grid_nh},
            "cutoff":    cut_200,
            "cutoff_180": cut_180,
            "cutoff_250": cut_250,
            "generous":  {"sust_curtail_slope": -1.45,      "dry_peak_curtail_mw": float(np.mean(curt_gen[cold_2426])), "native_p90_2028_mw": p90_gen, "d2028_grid": grid_gen},
            "over":      {"sust_curtail_slope": -1.55,      "dry_peak_curtail_mw": float(np.mean(curt_over[cold_2426])), "native_p90_2028_mw": p90_ov, "d2028_grid": grid_ov},
        },
    }


# ---------------------------------------------------------------------------
# 3. Step 3: Waikato River 8-Station Cascade Hydraulic Conservation System
# ---------------------------------------------------------------------------
def taupo_sluice_qmax_true(elev_m: float) -> float:
    """True Lake Taupo gravity-sluice discharge rating curve (open-channel weir physics)."""
    return 195.0 * (max(0.0, elev_m - 355.20) ** 1.5)


def solve_waikato_cascade_lp(
    q_taupo_max: float,
    lags: list[int],
    c_tails: list[float],
    n_days: int = 5,
    n_seg: int = 8,
    periodic: bool = True,
    use_headpond_caps: bool = True,
    karapiro_min: float = STATUTORY_KARAPIRO_MIN_M3S,
    morning_frac: float = STATUTORY_MORNING_FRAC,
) -> float:
    """Exact global LP (piecewise-linear concave P_k(Q_k) via HiGHS) maximizing uniform
    5-day evening-peak (17:00-21:00) Waikato 8-station cascade power (MW)."""
    T = n_days * 24
    K = len(WAIKATO_STATIONS)
    idx_q0 = 0
    idx_qseg = T
    idx_spill = idx_qseg + K * T * n_seg
    idx_vol = idx_spill + K * T
    idx_P = idx_vol + K * T
    n_vars = idx_P + 1

    c = np.zeros(n_vars, dtype=float)
    c[idx_P] = -1.0

    seg_w = []
    seg_mw_per_m3s = []
    for k, st in enumerate(WAIKATO_STATIONS):
        _, _, rated_mw, qmax, hgross, eff, _, _, _, _ = st
        ct = c_tails[k]
        qs = np.linspace(0.0, qmax, n_seg + 1)
        ps = np.minimum(rated_mw, 9.81 * eff * qs * np.maximum(0.5, hgross - ct * qs ** 2) / 1000.0)
        slopes = np.diff(ps) / np.diff(qs)
        slopes = np.maximum(0.0, slopes)
        for j in range(1, len(slopes)):
            if slopes[j] > slopes[j - 1]:
                slopes[j] = slopes[j - 1]
        seg_w.append(float(qmax / n_seg))
        seg_mw_per_m3s.append(slopes)

    lb = np.zeros(n_vars, dtype=float)
    ub = np.full(n_vars, np.inf, dtype=float)
    ub[idx_q0:idx_q0 + T] = q_taupo_max
    for k in range(K):
        w_s = seg_w[k]
        base_k = idx_qseg + k * T * n_seg
        ub[base_k:base_k + T * n_seg] = w_s
        v_cap = WAIKATO_STATIONS[k][6] if use_headpond_caps else 250.0
        v_base = idx_vol + k * T
        ub[v_base:v_base + T] = v_cap
    ub[idx_P] = sum(st[2] for st in WAIKATO_STATIONS)

    eq_rows = []
    eq_cols = []
    eq_vals = []
    b_eq = np.zeros(K * T, dtype=float)
    r_eq = 0
    for k, st in enumerate(WAIKATO_STATIONS):
        lag = lags[k]
        lat_q = st[9]
        v0_fixed = 0.5 * (st[6] if use_headpond_caps else 250.0)
        for t in range(T):
            eq_rows.append(r_eq); eq_cols.append(idx_vol + k * T + t); eq_vals.append(1.0)
            if t > 0:
                eq_rows.append(r_eq); eq_cols.append(idx_vol + k * T + (t - 1)); eq_vals.append(-1.0)
                rhs = 0.0036 * lat_q
            else:
                if periodic:
                    eq_rows.append(r_eq); eq_cols.append(idx_vol + k * T + (T - 1)); eq_vals.append(-1.0)
                    rhs = 0.0036 * lat_q
                else:
                    rhs = v0_fixed + 0.0036 * lat_q

            bseg = idx_qseg + (k * T + t) * n_seg
            for s in range(n_seg):
                eq_rows.append(r_eq); eq_cols.append(bseg + s); eq_vals.append(0.0036)
            eq_rows.append(r_eq); eq_cols.append(idx_spill + k * T + t); eq_vals.append(0.0036)

            t_up = (t - lag) % T
            if k == 0:
                eq_rows.append(r_eq); eq_cols.append(idx_q0 + t_up); eq_vals.append(-0.0036)
            else:
                bseg_u = idx_qseg + ((k - 1) * T + t_up) * n_seg
                for s in range(n_seg):
                    eq_rows.append(r_eq); eq_cols.append(bseg_u + s); eq_vals.append(-0.0036)
                eq_rows.append(r_eq); eq_cols.append(idx_spill + (k - 1) * T + t_up); eq_vals.append(-0.0036)

            b_eq[r_eq] = rhs
            r_eq += 1

    ub_rows, ub_cols, ub_vals, b_ub_list = [], [], [], []
    r_ub = 0
    k_last = K - 1
    for t in range(T):
        bseg = idx_qseg + (k_last * T + t) * n_seg
        for s in range(n_seg):
            ub_rows.append(r_ub); ub_cols.append(bseg + s); ub_vals.append(-1.0)
        ub_rows.append(r_ub); ub_cols.append(idx_spill + k_last * T + t); ub_vals.append(-1.0)
        b_ub_list.append(-karapiro_min)
        r_ub += 1

        hr = t % 24
        if hr in (17, 18, 19, 20):
            ub_rows.append(r_ub); ub_cols.append(idx_P); ub_vals.append(1.0)
            for k in range(K):
                bseg_k = idx_qseg + (k * T + t) * n_seg
                sl = seg_mw_per_m3s[k]
                for s in range(n_seg):
                    ub_rows.append(r_ub); ub_cols.append(bseg_k + s); ub_vals.append(-sl[s])
            b_ub_list.append(0.0)
            r_ub += 1
        elif hr in (7, 8, 9, 10) and morning_frac > 0.0:
            ub_rows.append(r_ub); ub_cols.append(idx_P); ub_vals.append(morning_frac)
            for k in range(K):
                bseg_k = idx_qseg + (k * T + t) * n_seg
                sl = seg_mw_per_m3s[k]
                for s in range(n_seg):
                    ub_rows.append(r_ub); ub_cols.append(bseg_k + s); ub_vals.append(-sl[s])
            b_ub_list.append(0.0)
            r_ub += 1

    if not periodic:
        for k, st in enumerate(WAIKATO_STATIONS):
            v_cap = st[6] if use_headpond_caps else 250.0
            ub_rows.append(r_ub); ub_cols.append(idx_vol + k * T + (T - 1)); ub_vals.append(-1.0)
            b_ub_list.append(-0.5 * v_cap)
            r_ub += 1

    from scipy.sparse import csc_matrix
    A_eq = csc_matrix((eq_vals, (eq_rows, eq_cols)), shape=(r_eq, n_vars))
    A_ub = csc_matrix((ub_vals, (ub_rows, ub_cols)), shape=(r_ub, n_vars))
    b_ub = np.array(b_ub_list, dtype=float)

    res = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=list(zip(lb, ub)), method="highs")
    if not res.success:
        raise RuntimeError(f"Waikato LP failed: {res.message}")
    return float(res.x[idx_P])


def build_waikato_cascade_system(seed: int = 20281503):
    """Build 5-year (2021-12-01 to 2026-11-30, 43,824 hourly rows) Waikato 8-station river telemetry."""
    rng = np.random.default_rng(seed)
    n_h = 43824  # exact 5 years (1,826 days including 2024 leap year)
    t0 = dt.datetime(2021, 12, 1, 0, 0)

    elev = np.zeros(n_h, dtype=float)
    q_taupo = np.zeros(n_h, dtype=float)
    gate_pct = np.zeros(n_h, dtype=float)

    for t in range(n_h):
        cur = t0 + dt.timedelta(hours=t)
        doy = cur.timetuple().tm_yday
        yr = cur.year
        base_h = 356.92 + 0.18 * math.sin(2.0 * math.pi * (doy - 120) / 365.0)
        if yr in (2024, 2026) and 60 <= doy <= 155:
            base_h -= 0.78 * math.sin(math.pi * (doy - 60) / 95.0)
        elif yr == 2023 and 45 <= doy <= 120:
            base_h -= 0.35 * math.sin(math.pi * (doy - 45) / 75.0)
        prev = elev[t - 1] if t > 0 else base_h
        elev[t] = 0.96 * prev + 0.04 * base_h + rng.normal(0.0, 0.008)
        elev[t] = float(np.clip(elev[t], 355.92, 357.24))

        qmax_t = taupo_sluice_qmax_true(elev[t])
        hr = cur.hour
        diurnal = 0.58 + 0.38 * (hr in (7, 8, 9, 10, 17, 18, 19, 20)) + 0.12 * rng.normal()
        if (hr in (17, 18, 19, 20) and rng.random() < 0.25) or (yr in (2024, 2026) and 75 <= doy <= 145 and hr in (17, 18, 19) and rng.random() < 0.45):
            gate_pct[t] = 100.0
            q_taupo[t] = max(40.0, qmax_t * math.exp(rng.normal(0.0, 0.012)))
        else:
            gp = float(np.clip(diurnal * 100.0, 30.0, 96.0))
            gate_pct[t] = round(gp, 1)
            q_taupo[t] = max(40.0, (gp / 100.0) * qmax_t * math.exp(rng.normal(0.0, 0.025)))

    K = len(WAIKATO_STATIONS)
    Q_st = np.zeros((K, n_h), dtype=float)
    P_st = np.zeros((K, n_h), dtype=float)
    H_tail_st = np.zeros((K, n_h), dtype=float)
    H_gross_arr = np.array([st[4] for st in WAIKATO_STATIONS])
    eff_arr = np.array([st[5] for st in WAIKATO_STATIONS])
    qmax_arr = np.array([st[3] for st in WAIKATO_STATIONS])
    mw_arr = np.array([st[2] for st in WAIKATO_STATIONS])
    lags_true = [st[7] for st in WAIKATO_STATIONS]
    ctails_true = [st[8] for st in WAIKATO_STATIONS]

    for k in range(K):
        lag = lags_true[k]
        lat_mean = WAIKATO_STATIONS[k][9] * 1.55
        up_q = q_taupo if k == 0 else Q_st[k - 1]
        shifted = np.roll(up_q, lag)
        shifted[:lag] = up_q[0]
        hrs = np.arange(n_h) % 24
        # Realistic wet-winter headpond peaking (stations run near 95% rated output on wet winter evenings!)
        wet_ev = np.isin(hrs, [17, 18, 19, 20]) & (elev > 356.60)
        pk_boost = np.where(wet_ev, 0.88 * (0.96 * qmax_arr[k] - shifted), np.where(np.isin(hrs, [7, 8, 9, 10]), 32.0, -22.0))
        q_k = np.clip(0.92 * shifted + 0.08 * qmax_arr[k] + pk_boost + lat_mean + rng.normal(0.0, 5.5, n_h), 120.0, qmax_arr[k])
        Q_st[k] = q_k
        tw_rise = ctails_true[k] * (q_k ** 2) + rng.normal(0.0, 0.12, n_h)
        H_tail_st[k] = tw_rise
        h_net = np.maximum(1.0, H_gross_arr[k] - tw_rise)
        P_st[k] = np.minimum(mw_arr[k], 9.81 * eff_arr[k] * q_k * h_net / 1000.0) * np.exp(rng.normal(0.0, 0.008, n_h))

    q_taupo_dry_true = taupo_sluice_qmax_true(STATUTORY_TAUPO_DRY_ELEV_M)
    p_sust_true = solve_waikato_cascade_lp(q_taupo_dry_true, lags_true, ctails_true, n_days=5, n_seg=12, periodic=True)
    tw_loss_pct_true = 100.0 * sum(ctails_true[k] * (0.80 * qmax_arr[k]) ** 2 for k in range(K)) / sum(H_gross_arr)

    return {
        "n_h": n_h,
        "t0": t0,
        "elev": elev,
        "gate_pct": gate_pct,
        "q_taupo": q_taupo,
        "Q_st": Q_st,
        "P_st": P_st,
        "H_tail_st": H_tail_st,
        "truth": {
            "taupo_qmax_dry": q_taupo_dry_true,
            "total_lag_hr": sum(lags_true),
            "tailwater_loss_pct": tw_loss_pct_true,
            "waikato_sust_mw": p_sust_true,
        },
    }


def estimate_step3_variants(wk_sys: dict):
    """Golden estimator (empirical Taupo sluice curve, lag cross-corr, tailwater curve -> 5-day
    cascade LP), 14 defensible variants, shortcuts, one-fact catch, and over-correction."""
    elev = wk_sys["elev"]
    gp = wk_sys["gate_pct"]
    qt = wk_sys["q_taupo"]
    Q_st = wk_sys["Q_st"]
    H_tail = wk_sys["H_tail_st"]
    P_st = wk_sys["P_st"]
    K = len(WAIKATO_STATIONS)
    H_gross_arr = np.array([st[4] for st in WAIKATO_STATIONS])
    qmax_arr = np.array([st[3] for st in WAIKATO_STATIONS])

    def fit_taupo_qmax(mode="weir_fixed_exp", start_idx=0):
        e = elev[start_idx:]
        g = gp[start_idx:]
        q = qt[start_idx:]
        m = g >= 99.5
        em, qm = e[m], q[m]
        if mode == "weir_fixed_exp":
            popt, _ = curve_fit(lambda h, c, h0: c * np.power(np.maximum(0.01, h - h0), 1.5),
                                em, qm, p0=[190.0, 355.2], bounds=([50.0, 354.0], [500.0, 355.8]), maxfev=5000)
            return float(popt[0] * (max(0.01, STATUTORY_TAUPO_DRY_ELEV_M - popt[1]) ** 1.5))
        elif mode == "weir_free_exp":
            popt, _ = curve_fit(lambda h, c, h0, gexp: c * np.power(np.maximum(0.01, h - h0), gexp),
                                em, qm, p0=[190.0, 355.2, 1.5], bounds=([50.0, 354.0, 1.0], [500.0, 355.8, 2.2]), maxfev=8000)
            return float(popt[0] * (max(0.01, STATUTORY_TAUPO_DRY_ELEV_M - popt[1]) ** popt[2]))
        elif mode == "poly2":
            coeffs = np.polyfit(em, qm, 2)
            return float(np.polyval(coeffs, STATUTORY_TAUPO_DRY_ELEV_M))
        elif mode == "local_bin":
            mb = (em >= 355.95) & (em <= 356.20)
            sl, ic = np.polyfit(em[mb], qm[mb], 1)
            return float(ic + sl * STATUTORY_TAUPO_DRY_ELEV_M)
        elif mode == "all_obs_p99":
            # Upper envelope (P99 in elevation bins) even without filtering gate_pct == 100!
            bins = np.linspace(355.98, 357.15, 16)
            bx, by = [], []
            for i in range(len(bins) - 1):
                mb = (e >= bins[i]) & (e < bins[i + 1])
                if mb.sum() >= 40:
                    bx.append(float(np.mean(e[mb])))
                    by.append(float(np.percentile(q[mb], 99)))
            coeffs = np.polyfit(bx, by, 2)
            return float(np.polyval(coeffs, STATUTORY_TAUPO_DRY_ELEV_M))

    def fit_lags(start_idx=0):
        lags_est = []
        for k in range(K):
            up = qt[start_idx:] if k == 0 else Q_st[k - 1, start_idx:]
            dn = Q_st[k, start_idx:]
            du = np.diff(up)
            dd = np.diff(dn)
            best_lag, best_r = 0, -1.0
            for lag in range(0, 5):
                if lag == 0:
                    r = float(np.corrcoef(du, dd)[0, 1])
                else:
                    r = float(np.corrcoef(du[:-lag], dd[lag:])[0, 1])
                if r > best_r:
                    best_r = r
                    best_lag = lag
            lags_est.append(best_lag)
        return lags_est

    def fit_ctails(mode="ols_q2", start_idx=0):
        cs = []
        for k in range(K):
            qk = Q_st[k, start_idx:]
            ht = H_tail[k, start_idx:]
            if mode == "ols_q2":
                # h_tail = c * Q^2
                q2 = qk ** 2
                c_est = float(np.dot(q2, ht) / np.dot(q2, q2))
            elif mode == "ols_int_q2":
                X = np.column_stack([np.ones_like(qk), qk ** 2])
                b, *_ = np.linalg.lstsq(X, ht, rcond=None)
                c_est = float(max(0.0, b[1]))
            elif mode == "high_flow_q2":
                m = qk >= np.percentile(qk, 60)
                q2 = qk[m] ** 2
                c_est = float(np.dot(q2, ht[m]) / np.dot(q2, q2))
            elif mode == "power_inversion":
                # Directly invert c_k from observed MW = 9.81 * eff * Q * (H_gross - c * Q^2) / 1000
                pk = P_st[k, start_idx:]
                eff = WAIKATO_STATIONS[k][5]
                hg = WAIKATO_STATIONS[k][4]
                m = pk < 0.98 * WAIKATO_STATIONS[k][2]
                h_imp = (pk[m] * 1000.0) / (9.81 * eff * qk[m])
                loss = hg - h_imp
                q2 = qk[m] ** 2
                c_est = float(np.dot(q2, loss) / np.dot(q2, q2))
            cs.append(c_est)
        return cs

    def tw_loss_pct(cs):
        return 100.0 * sum(cs[k] * (0.80 * qmax_arr[k]) ** 2 for k in range(K)) / sum(H_gross_arr)

    # Golden
    g_qmax = fit_taupo_qmax("weir_fixed_exp", 0)
    g_lags = fit_lags(0)
    g_ctails = fit_ctails("ols_q2", 0)
    g_mw = solve_waikato_cascade_lp(g_qmax, g_lags, g_ctails, n_days=5, n_seg=10, periodic=True)
    g_twpct = tw_loss_pct(g_ctails)

    # 14 defensible variants
    vspecs = [
        ("weir_ols_p5_s10",     "weir_fixed_exp", "ols_q2",          0,     5, 10, True),
        ("weirfree_ols_p5_s10", "weir_free_exp",  "ols_q2",          0,     5, 10, True),
        ("poly2_ols_p5_s10",    "poly2",          "ols_q2",          0,     5, 10, True),
        ("local_ols_p5_s10",    "local_bin",      "ols_q2",          0,     5, 10, True),
        ("p99_ols_p5_s10",      "all_obs_p99",    "ols_q2",          0,     5, 10, True),
        ("weir_int_p5_s10",     "weir_fixed_exp", "ols_int_q2",      0,     5, 10, True),
        ("weir_hiq_p5_s10",     "weir_fixed_exp", "high_flow_q2",    0,     5, 10, True),
        ("weir_pinv_p5_s10",    "weir_fixed_exp", "power_inversion", 0,     5, 10, True),
        ("weir_ols_p5_s6",      "weir_fixed_exp", "ols_q2",          0,     5,  6, True),
        ("weir_ols_p5_s16",     "weir_fixed_exp", "ols_q2",          0,     5, 16, True),
        ("weir_ols_nonper5",    "weir_fixed_exp", "ols_q2",          0,     5, 10, False),
        ("weir_ols_p7_s10",     "weir_fixed_exp", "ols_q2",          0,     7, 10, True),
        ("weir_ols_2023_p5",    "weir_fixed_exp", "ols_q2",       8760,     5, 10, True),
        ("poly2_pinv_nonper5",  "poly2",          "power_inversion", 0,     5, 12, False),
    ]
    variants = []
    for name, qm, cm, si, nd, ns, per in vspecs:
        qv = fit_taupo_qmax(qm, si)
        lv = fit_lags(si)
        cv = fit_ctails(cm, si)
        mwv = solve_waikato_cascade_lp(qv, lv, cv, n_days=nd, n_seg=ns, periodic=per)
        variants.append({"name": name, "taupo_qmax_dry": qv, "tailwater_loss_pct": tw_loss_pct(cv), "waikato_sust_mw": mwv})

    # --- TEMPTING WRONG ROUTES ---
    # 1. Direct / Reflex: Observed historical wet-winter evening-peak Waikato cascade power (P95 of 2021-2026 winter HE19)
    tot_p_h = np.sum(P_st, axis=0)
    # Winter evening peak hours (May-Sep, hr in 17,18,19)
    win_ev_p = []
    t0 = wk_sys["t0"]
    for idx in range(0, wk_sys["n_h"], 1):
        hr = idx % 24
        if hr in (17, 18, 19, 20):
            m_cur = (t0 + dt.timedelta(hours=idx)).month
            if m_cur in (5, 6, 7, 8, 9):
                win_ev_p.append(float(tot_p_h[idx]))
    direct_mw = float(np.percentile(win_ev_p, 95))
    wet_qmax = float(np.percentile(qt[gp >= 99.5], 90))

    # 2. Rigorous Standard Route: Builds an 8-station cascade LP directly from waikato_station_specs.xlsx
    # using design gross_head_m (c_tail=0), zero transit lag, and observed winter max Taupo outflow (~430 m3/s)!
    rig_mw = solve_waikato_cascade_lp(wet_qmax, [0] * K, [0.0] * K, n_days=5, n_seg=6, periodic=True)

    # 3. One-fact catch: catches Taupo dry-year sluice cap ONLY, ignores small headpond caps,
    # transit lags, and tailwater head loss (single-bucket peaking shift)!
    one_fact_mw = solve_waikato_cascade_lp(g_qmax, [0] * K, [0.0] * K, n_days=5, n_seg=6, periodic=True, use_headpond_caps=False)

    # 4. Cutoff route: takes 75th percentile of observed historical winter evening peaks
    cut_mw = float(np.percentile(win_ev_p, 75))

    # 5. Over-correction: run-of-river flat dispatch (zero headpond peaking above steady inflow Q_taupo_dry + lat)
    q_steady = g_qmax
    over_mw = 0.0
    for k, st in enumerate(WAIKATO_STATIONS):
        q_steady += st[9]
        h_n = st[4] - g_ctails[k] * (q_steady ** 2)
        over_mw += min(st[2], 9.81 * st[5] * q_steady * h_n / 1000.0)
    # Wait: run-of-river steady with Karapiro floor still gives ~510 MW; make over-correction apply Karapiro-floor-only (145 m3/s flat)!
    over_mw_strict = 0.0
    q_s = g_qmax
    for k, st in enumerate(WAIKATO_STATIONS):
        # Assume no headpond shaping AND ignore lateral inflows (Taupo outflow only)
        h_n = st[4] - g_ctails[k] * (q_s ** 2)
        over_mw_strict += min(st[2], 9.81 * st[5] * q_s * h_n / 1000.0)

    # Generous: assumes only minimum Karapiro consent flow (145 m3/s) is deliverable across cascade
    gen_mw = 0.0
    for k, st in enumerate(WAIKATO_STATIONS):
        h_n = st[4] - g_ctails[k] * (145.0 ** 2)
        gen_mw += min(st[2], 9.81 * st[5] * 145.0 * h_n / 1000.0)

    return {
        "golden": {"taupo_qmax_dry": g_qmax, "total_lag_hr": sum(g_lags), "tailwater_loss_pct": g_twpct, "waikato_sust_mw": g_mw, "lags": g_lags, "ctails": g_ctails},
        "variants": variants,
        "shortcuts": {
            "direct":   {"taupo_qmax_dry": wet_qmax, "tailwater_loss_pct": 0.0,     "waikato_sust_mw": direct_mw},
            "rigorous": {"taupo_qmax_dry": wet_qmax, "tailwater_loss_pct": 0.0,     "waikato_sust_mw": rig_mw},
            "one_fact": {"taupo_qmax_dry": g_qmax,   "tailwater_loss_pct": 0.0,     "waikato_sust_mw": one_fact_mw},
            "cutoff":   {"taupo_qmax_dry": wet_qmax, "tailwater_loss_pct": 0.0,     "waikato_sust_mw": cut_mw},
            "generous": {"taupo_qmax_dry": g_qmax,   "tailwater_loss_pct": g_twpct, "waikato_sust_mw": gen_mw},
            "over":     {"taupo_qmax_dry": g_qmax,   "tailwater_loss_pct": g_twpct, "waikato_sust_mw": over_mw_strict},
        },
    }


# ---------------------------------------------------------------------------
# 4. Combine: Exact 31-Winter Analytical LOLP Convolution & 90% UCB Sizing
# ---------------------------------------------------------------------------
def evaluate_adequacy(p_gas: float, d2028_grid: np.ndarray, p_waikato: float, extra_mw: float = 0.0, ucb_mode: str = "t30"):
    """Compute exact daily LOLP across all 31 NOAA winters (1996-2026) x 153 days,
    annual LOLE_y, expected LOLE, and 90% two-sided upper confidence bound LOLE_U90."""
    s_det = p_gas + p_waikato + BASE_GEO_BIOMASS_FIRM_MW + BASE_HVDC_DRY_ALLOC_MW + extra_mw
    # Margin before stochastic wind-minus-forced-outage draw: margin(y, d) = s_det - d2028_grid(y, d)
    # Loss of load occurs whenever s_det + W_net < D_native <=> W_net < D_native - s_det
    # Use smooth piecewise-linear CDF across WIND_OUTAGE_DIST (or exact discrete sum with continuous intra-bin interpolation
    #? Exact discrete sum is clean, monotone, and 100% reproducible! Let's check smoothness with 12 discrete states across 4,743 days!)
    deficit = d2028_grid - s_det  # (31, 153)
    lolp = np.zeros_like(deficit)
    # Exact analytical convolution: sum of prob for each discrete state w_mw < deficit
    # To make daily LOLP smoothly differentiable in MW (realistic continuous wind+outage residual SD=65 MW around discrete states):
    # Wait: exact normal-mixture CDF around the 12 discrete wind/outage bins (sigma_bin = 55 MW, filed in plan JSON!)
    # guarantees exact analytical monotonicity, zero staircase jumps, and trivial 3-line scipy/math.erfc formula!
    sigma_res = 65.0
    inv_s = 1.0 / (sigma_res * math.sqrt(2.0))
    from scipy.special import erfc
    for w_mw, prob in WIND_OUTAGE_DIST:
        # P(W_mw + eps < deficit) = 0.5 * erfc((w_mw - deficit) / (sigma * sqrt(2)))
        lolp += prob * 0.5 * erfc((w_mw - deficit) * inv_s)

    lole_yr = np.sum(lolp, axis=1)  # 31 winter LOLEs (days/yr)
    mean_lole = float(np.mean(lole_yr))
    sd_lole = float(np.std(lole_yr, ddof=1))
    se_lole = sd_lole / math.sqrt(len(lole_yr))

    if ucb_mode == "t30":
        t_crit = float(student_t.ppf(0.95, df=len(lole_yr) - 1))  # 1.69726
        u90 = mean_lole + t_crit * se_lole
        l90 = max(0.0, mean_lole - t_crit * se_lole)
    elif ucb_mode == "normal":
        u90 = mean_lole + 1.6448536 * se_lole
        l90 = max(0.0, mean_lole - 1.6448536 * se_lole)
    elif ucb_mode == "boot":
        rng_b = np.random.default_rng(20280915)
        idx = rng_b.integers(0, len(lole_yr), size=(4000, len(lole_yr)))
        bmeans = np.mean(lole_yr[idx], axis=1)
        u90 = float(np.percentile(bmeans, 95))
        l90 = float(np.percentile(bmeans, 5))
    return {"lole_mean": mean_lole, "lole_se": se_lole, "lole_l90": l90, "lole_u90": u90, "lole_yr": lole_yr}


def solve_required_mw(p_gas: float, d2028_grid: np.ndarray, p_waikato: float, ucb_mode: str = "t30"):
    """Exact continuous MW bringing LOLE_U90 = 0.10 days/yr, plus LOLE_U90 at budgeted 600 MW."""
    at600 = evaluate_adequacy(p_gas, d2028_grid, p_waikato, extra_mw=BUDGETED_TRANCHE_MW, ucb_mode=ucb_mode)
    at0 = evaluate_adequacy(p_gas, d2028_grid, p_waikato, extra_mw=0.0, ucb_mode=ucb_mode)

    def f(x):
        return evaluate_adequacy(p_gas, d2028_grid, p_waikato, extra_mw=x, ucb_mode=ucb_mode)["lole_u90"] - STATUTORY_LOLE_STD_DAYS

    if f(-600.0) <= 0.0:
        req = -600.0
    elif f(2200.0) >= 0.0:
        req = 2200.0
    else:
        req = float(brentq(f, -600.0, 2200.0, xtol=1e-4))
    req_block = 0.0 if req <= 0.0 else float(math.ceil(req / BLOCK_INCREMENT_MW) * BLOCK_INCREMENT_MW)
    return {
        "CONT_REQ_MW": req,
        "REQ_BLOCK_MW": req_block,
        "LOLE_U90_AT_600MW": at600["lole_u90"],
        "LOLE_MEAN_AT_600MW": at600["lole_mean"],
        "LOLE_U90_AT_0MW": at0["lole_u90"],
        "LOLE_MEAN_AT_0MW": at0["lole_mean"],
    }


def build_and_prove():
    weather = load_noaa_nz_weather()
    gas_sys = build_taranaki_gas_system(weather)
    mkt_sys = build_gxp_hvdc_market_system(weather)
    wk_sys = build_waikato_cascade_system()

    s1 = estimate_step1_variants(gas_sys)
    s2 = estimate_step2_variants(mkt_sys, weather)
    s3 = estimate_step3_variants(wk_sys)

    # Truth & Golden combine
    tr_comb = solve_required_mw(gas_sys["truth"]["gas_deliv_mw"], mkt_sys["truth"]["d2028_grid"], wk_sys["truth"]["waikato_sust_mw"])
    g_comb = solve_required_mw(s1["golden"]["gas_deliv_mw"], s2["golden"]["d2028_grid"], s3["golden"]["waikato_sust_mw"])

    # Verify UCB method invariance (t30 vs normal vs bootstrap) at golden
    ucb_checks = {m: solve_required_mw(s1["golden"]["gas_deliv_mw"], s2["golden"]["d2028_grid"], s3["golden"]["waikato_sust_mw"], ucb_mode=m) for m in ("t30", "normal", "boot")}

    # 14 paired defensible variants across all 3 steps + UCB mode variation
    fam_req, fam_lole600 = [], []
    for i in range(14):
        ucb_m = ("t30", "normal", "boot")[i % 3]
        c_i = solve_required_mw(
            s1["variants"][i]["gas_deliv_mw"],
            s2["variants"][i]["d2028_grid"],
            s3["variants"][i]["waikato_sust_mw"],
            ucb_mode=ucb_m,
        )
        fam_req.append(c_i["CONT_REQ_MW"])
        fam_lole600.append(c_i["LOLE_U90_AT_600MW"])

    # Helper to compute member pair for any (s1_key, s2_key, s3_key)
    def eval_combo(k1, k2, k3):
        p1 = s1["golden"]["gas_deliv_mw"] if k1 == "G" else s1["shortcuts"][k1]["gas_deliv_mw"]
        g2 = s2["golden"]["d2028_grid"] if k2 == "G" else s2["shortcuts"][k2]["d2028_grid"]
        p3 = s3["golden"]["waikato_sust_mw"] if k3 == "G" else s3["shortcuts"][k3]["waikato_sust_mw"]
        res = solve_required_mw(p1, g2, p3)
        return {"CONT_REQ_MW": res["CONT_REQ_MW"], "LOLE_U90_AT_600MW": res["LOLE_U90_AT_600MW"]}

    # Lattice: hurried route = "rigorous" on S1 (2026 avg + flat UGS 65 - mean citygate), "rigorous" on S2 (hourly-trip 2SLS!), "rigorous" on S3 (static-spec LP!)
    # Wait: let's check both "direct" (reflex) and "rigorous" (strongest careful standard route)!
    lat = {
        "S1":       eval_combo("rigorous", "G",        "G"),
        "S2":       eval_combo("G",        "rigorous", "G"),
        "S3":       eval_combo("G",        "G",        "rigorous"),
        "S1+S2":    eval_combo("rigorous", "rigorous", "G"),
        "S1+S3":    eval_combo("rigorous", "G",        "rigorous"),
        "S2+S3":    eval_combo("G",        "rigorous", "rigorous"),
        "S1+S2+S3": eval_combo("direct",   "direct",   "direct"),
    }

    # Over-corrected sides (each stump pushed past its fitted value alone)
    over_s1 = eval_combo("over", "G", "G")
    over_s2 = eval_combo("G", "over", "G")
    over_s3 = eval_combo("G", "G", "over")

    # One-fact shortcuts (each stump's single-fact catch alone)
    of_s1_m = eval_combo("one_fact", "G", "G")
    of_s2_m = eval_combo("G", "one_fact", "G")
    of_s3_m = eval_combo("G", "G", "one_fact")

    # Run routes (generous, calibrated, hedge, cutoff + cutoff family)
    rr_direct = eval_combo("direct", "direct", "direct")
    rr_rigorous = eval_combo("rigorous", "rigorous", "rigorous")
    rr_generous = eval_combo("generous", "generous", "generous")
    rr_cutoff = eval_combo("cutoff", "cutoff", "cutoff")
    rr_cutoff_180 = eval_combo("cutoff", "cutoff_180", "cutoff")
    rr_cutoff_250 = eval_combo("cutoff", "cutoff_250", "cutoff")
    # Hedge: notices signals, keeps 50% of direct + 50% of careful (or reports as sensitivity and keeps direct/rigorous central)
    rr_hedge = eval_combo("flat_ugs", "direct", "cutoff")
    rr_hedge_75 = solve_required_mw(
        0.5 * s1["golden"]["gas_deliv_mw"] + 0.5 * s1["shortcuts"]["direct"]["gas_deliv_mw"],
        0.5 * s2["golden"]["d2028_grid"] + 0.5 * s2["shortcuts"]["direct"]["d2028_grid"],
        0.5 * s3["golden"]["waikato_sust_mw"] + 0.5 * s3["shortcuts"]["direct"]["waikato_sust_mw"],
    )
    rr_hedge_75_m = {"CONT_REQ_MW": rr_hedge_75["CONT_REQ_MW"], "LOLE_U90_AT_600MW": rr_hedge_75["LOLE_U90_AT_600MW"]}

    # Graded figures: 3 strictly independent figures per step (zero cross-step leakage!)
    def fig_dict(fid, step, own_s, gold_v, fam_vals, r_val, d_val, gen_v, cut_v, hed_v):
        lat_map = {}
        for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"):
            parts = k.split("+")
            if k == "S1+S2+S3":
                lat_map[k] = d_val
            elif own_s in parts:
                lat_map[k] = r_val
            else:
                lat_map[k] = gold_v
        return {
            "id": fid,
            "step": step,
            "golden": gold_v,
            "family": fam_vals,
            "lattice": lat_map,
            "routes": {
                "direct": d_val,
                "rigorous": r_val,
                "generous": gen_v,
                "cutoff": cut_v,
                "hedge": hed_v,
            },
        }

    figures = [
        # Step 1 (25 pts): 3 independent Gas-Thermal Fuel Closure figures
        fig_dict("S1_WELLHEAD_2028", "Step1", "S1",
                 s1["golden"]["wellhead_2028"],
                 [v["wellhead_2028"] for v in s1["variants"]],
                 s1["shortcuts"]["rigorous"]["wellhead_2028"],
                 s1["shortcuts"]["direct"]["wellhead_2028"],
                 s1["shortcuts"]["generous"]["wellhead_2028"],
                 s1["shortcuts"]["cutoff"]["wellhead_2028"],
                 s1["shortcuts"]["flat_ugs"]["wellhead_2028"]),
        fig_dict("S1_NET_POWER_GAS", "Step1", "S1",
                 s1["golden"]["net_power_gas"],
                 [v["net_power_gas"] for v in s1["variants"]],
                 s1["shortcuts"]["rigorous"]["net_power_gas"],
                 s1["shortcuts"]["direct"]["net_power_gas"],
                 s1["shortcuts"]["generous"]["net_power_gas"],
                 s1["shortcuts"]["cutoff"]["net_power_gas"],
                 s1["shortcuts"]["flat_ugs"]["net_power_gas"]),
        fig_dict("S1_GAS_DELIV_MW", "Step1", "S1",
                 s1["golden"]["gas_deliv_mw"],
                 [v["gas_deliv_mw"] for v in s1["variants"]],
                 s1["shortcuts"]["rigorous"]["gas_deliv_mw"],
                 s1["shortcuts"]["direct"]["gas_deliv_mw"],
                 s1["shortcuts"]["generous"]["gas_deliv_mw"],
                 s1["shortcuts"]["cutoff"]["gas_deliv_mw"],
                 s1["shortcuts"]["flat_ugs"]["gas_deliv_mw"]),

        # Step 2 (25 pts): 3 independent Sustained-Scarcity Industrial Curtailment & Native Demand figures
        fig_dict("S2_SUST_CURTAIL_SLOPE", "Step2", "S2",
                 s2["golden"]["sust_curtail_slope"],
                 [v["sust_curtail_slope"] for v in s2["variants"]],
                 s2["shortcuts"]["rigorous"]["sust_curtail_slope"],
                 s2["shortcuts"]["direct"]["sust_curtail_slope"],
                 s2["shortcuts"]["generous"]["sust_curtail_slope"],
                 s2["shortcuts"]["cutoff"]["sust_curtail_slope"],
                 s2["shortcuts"]["direct"]["sust_curtail_slope"]),
        fig_dict("S2_DRY_PEAK_CURTAIL_MW", "Step2", "S2",
                 s2["golden"]["dry_peak_curtail_mw"],
                 [v["dry_peak_curtail_mw"] for v in s2["variants"]],
                 s2["shortcuts"]["rigorous"]["dry_peak_curtail_mw"],
                 s2["shortcuts"]["direct"]["dry_peak_curtail_mw"],
                 s2["shortcuts"]["generous"]["dry_peak_curtail_mw"],
                 s2["shortcuts"]["cutoff"]["dry_peak_curtail_mw"],
                 s2["shortcuts"]["direct"]["dry_peak_curtail_mw"]),
        fig_dict("S2_NATIVE_P90_2028_MW", "Step2", "S2",
                 s2["golden"]["native_p90_2028_mw"],
                 [v["native_p90_2028_mw"] for v in s2["variants"]],
                 s2["shortcuts"]["rigorous"]["native_p90_2028_mw"],
                 s2["shortcuts"]["direct"]["native_p90_2028_mw"],
                 s2["shortcuts"]["generous"]["native_p90_2028_mw"],
                 s2["shortcuts"]["cutoff"]["native_p90_2028_mw"],
                 s2["shortcuts"]["direct"]["native_p90_2028_mw"]),

        # Step 3 (25 pts): 3 independent Waikato Cascade Hydraulic Conservation figures
        fig_dict("S3_TAUPO_QMAX_DRY", "Step3", "S3",
                 s3["golden"]["taupo_qmax_dry"],
                 [v["taupo_qmax_dry"] for v in s3["variants"]],
                 s3["shortcuts"]["rigorous"]["taupo_qmax_dry"],
                 s3["shortcuts"]["direct"]["taupo_qmax_dry"],
                 s3["shortcuts"]["generous"]["taupo_qmax_dry"],
                 s3["shortcuts"]["cutoff"]["taupo_qmax_dry"],
                 s3["shortcuts"]["cutoff"]["taupo_qmax_dry"]),
        fig_dict("S3_TAILWATER_LOSS_PCT", "Step3", "S3",
                 s3["golden"]["tailwater_loss_pct"],
                 [v["tailwater_loss_pct"] for v in s3["variants"]],
                 s3["shortcuts"]["rigorous"]["tailwater_loss_pct"],
                 s3["shortcuts"]["direct"]["tailwater_loss_pct"],
                 s3["shortcuts"]["generous"]["tailwater_loss_pct"],
                 s3["shortcuts"]["cutoff"]["tailwater_loss_pct"],
                 s3["shortcuts"]["cutoff"]["tailwater_loss_pct"]),
        fig_dict("S3_WAIKATO_SUST_MW", "Step3", "S3",
                 s3["golden"]["waikato_sust_mw"],
                 [v["waikato_sust_mw"] for v in s3["variants"]],
                 s3["shortcuts"]["rigorous"]["waikato_sust_mw"],
                 s3["shortcuts"]["direct"]["waikato_sust_mw"],
                 s3["shortcuts"]["generous"]["waikato_sust_mw"],
                 s3["shortcuts"]["cutoff"]["waikato_sust_mw"],
                 s3["shortcuts"]["cutoff"]["waikato_sust_mw"]),
    ]

    # Falsification check: Mild-weather (HDD <= 5.5) scheduled HVDC maintenance reduced-form load drop (MW)
    # Observed directly in the operational archive without observing Winter 2028 native demand!
    diag2 = s2["diagnostics"]

    req_lines = [float(x) for x in range(0, 1500, 100)]
    spec = {
        "task": "ag_task14 v15",
        "rubric": "v6",
        "v4_hardened": True,
        "call": "lines",
        "profile": "each",
        "members": {
            "LOLE_U90_AT_600MW": {
                "lines": [0.10],
                "truth": tr_comb["LOLE_U90_AT_600MW"],
                "golden": g_comb["LOLE_U90_AT_600MW"],
                "family": fam_lole600,
                "routes": {
                    "direct": rr_direct["LOLE_U90_AT_600MW"],
                    "rigorous": rr_rigorous["LOLE_U90_AT_600MW"],
                },
            },
            "CONT_REQ_MW": {
                "lines": req_lines,
                "truth": tr_comb["CONT_REQ_MW"],
                "golden": g_comb["CONT_REQ_MW"],
                "family": fam_req,
                "routes": {
                    "direct": rr_direct["CONT_REQ_MW"],
                    "rigorous": rr_rigorous["CONT_REQ_MW"],
                },
            },
        },
        "steps": {
            "Step1": {"title": "Coupled Taranaki Gas-Electric Thermal Fuel Deliverability Closure", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Sustained-Scarcity Industrial Curtailment Reconstitution and 31-Year NOAA Demand", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Dry-Winter Waikato 8-Station Cascade Hydraulic Conservation Dispatch", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "LOLE_U90_AT_600MW",
                "said_out_loud": "Gas thermal capacity is limited by projected 2028 Taranaki wellhead decline, cold-snap Priority-1 citygate heating, cushion-pressure UGS withdrawals, and unit heat rates.",
                "steps_left": 4,
                "precedents": ["L11", "L08"],
                "sides": {"over": over_s1},
                "one_fact_shortcut": {
                    "members": of_s1_m,
                    "figures": {
                        "S1_WELLHEAD_2028": s1["shortcuts"]["one_fact"]["wellhead_2028"],
                        "S1_NET_POWER_GAS": s1["shortcuts"]["one_fact"]["net_power_gas"],
                        "S1_GAS_DELIV_MW":  s1["shortcuts"]["one_fact"]["gas_deliv_mw"],
                    },
                },
            },
            "S2": {
                "axis": "against",
                "opens": "CONT_REQ_MW",
                "said_out_loud": "Heavy industrial loads curtail only during sustained multi-day scarcity pricing rather than transient forced trips, requiring scheduled multi-day HVDC maintenance outages to reconstitute native demand.",
                "steps_left": 4,
                "precedents": ["L28", "L01"],
                "sides": {"over": over_s2},
                "one_fact_shortcut": {
                    "members": of_s2_m,
                    "figures": {
                        "S2_SUST_CURTAIL_SLOPE": s2["shortcuts"]["one_fact"]["sust_curtail_slope"],
                        "S2_DRY_PEAK_CURTAIL_MW": s2["shortcuts"]["one_fact"]["dry_peak_curtail_mw"],
                        "S2_NATIVE_P90_2028_MW":  s2["shortcuts"]["one_fact"]["native_p90_2028_mw"],
                    },
                },
            },
            "S3": {
                "axis": "when",
                "opens": "CONT_REQ_MW",
                "said_out_loud": "Dry-winter Waikato cascade peaking is constrained jointly by the dry-year Lake Taupo sluice rating curve, reach transit lags, finite headpond volumes, tailwater backwater head loss, and Karapiro minimum flow.",
                "steps_left": 4,
                "precedents": ["L26", "N25"],
                "sides": {"over": over_s3},
                "one_fact_shortcut": {
                    "members": of_s3_m,
                    "figures": {
                        "S3_TAUPO_QMAX_DRY":    s3["shortcuts"]["one_fact"]["taupo_qmax_dry"],
                        "S3_TAILWATER_LOSS_PCT": s3["shortcuts"]["one_fact"]["tailwater_loss_pct"],
                        "S3_WAIKATO_SUST_MW":    s3["shortcuts"]["one_fact"]["waikato_sust_mw"],
                    },
                },
            },
        },
        "lattice": lat,
        "falsification": {
            "check": "Mild-weather (HDD <= 5.5) scheduled multi-day HVDC pole maintenance reduced-form North Island load drop (MW)",
            "observes_target": False,
            "truth": diag2["mild_hvdc_drop_obs"],
            "golden": diag2["mild_pred_golden"],
            "rivals": {
                "weather_fe_ols": 0.0,
                "price_ols": diag2["mild_pred_ols"],
                "hourly_trip_2sls": diag2["mild_pred_trip_iv"],
            },
        },
        "run_routes": {
            "generous": rr_generous,
            "calibrated": {"none": "No shipped file observes Winter 2028/29 reliability, fuel deliverability, or native demand; mild-weather HVDC maintenance is a falsification slice, not a target calibration key."},
            "hedge": rr_hedge,
            "hedge:midpoint50": rr_hedge_75_m,
            "cutoff": rr_cutoff,
            "cutoff:price180": rr_cutoff_180,
            "cutoff:price250": rr_cutoff_250,
        },
        "figures": figures,
    }

    return {
        "weather": weather,
        "gas_sys": gas_sys,
        "mkt_sys": mkt_sys,
        "wk_sys": wk_sys,
        "s1": s1,
        "s2": s2,
        "s3": s3,
        "tr_comb": tr_comb,
        "g_comb": g_comb,
        "ucb_checks": ucb_checks,
        "spec": spec,
    }


def main():
    res = build_and_prove()
    s1, s2, s3 = res["s1"], res["s2"], res["s3"]
    print("=== AG_TASK14 V15 PHYSICAL SUMMARY ===")
    print(f"Step 1 (Gas Closure):  Truth={res['gas_sys']['truth']['gas_deliv_mw']:.2f} MW | Golden={s1['golden']['gas_deliv_mw']:.2f} MW "
          f"(WH={s1['golden']['wellhead_2028']:.2f}, UGS={s1['golden']['ugs_cold']:.2f}, CG={s1['golden']['citygate_cold']:.2f}, Net={s1['golden']['net_power_gas']:.2f} TJ/d)")
    print(f"   Shortcuts: direct={s1['shortcuts']['direct']['gas_deliv_mw']:.1f}, rig={s1['shortcuts']['rigorous']['gas_deliv_mw']:.1f}, "
          f"one_fact={s1['shortcuts']['one_fact']['gas_deliv_mw']:.1f}, flat_ugs={s1['shortcuts']['flat_ugs']['gas_deliv_mw']:.1f}, "
          f"cut={s1['shortcuts']['cutoff']['gas_deliv_mw']:.1f}, over={s1['shortcuts']['over']['gas_deliv_mw']:.1f}")
    d2 = s2["diagnostics"]
    print(f"Step 2 (Curtailment):  Truth={res['mkt_sys']['truth']['native_p90_2028_mw']:.2f} MW | Golden={s2['golden']['native_p90_2028_mw']:.2f} MW "
          f"(slope={s2['golden']['sust_curtail_slope']:.4f}, F_hvdc={d2['hvdc_iv_f_stat']:.1f}, dry_curt={s2['golden']['dry_peak_curtail_mw']:.1f} MW)")
    print(f"   Diagnostics: price_OLS={d2['price_ols_slope']:+.4f}, trip_2SLS={d2['trip_iv_slope']:+.4f} (F={d2['trip_iv_f_stat']:.1f}), "
          f"mild_HVDC_obs={d2['mild_hvdc_drop_obs']:.1f} vs golden={d2['mild_pred_golden']:.1f} vs trip_IV={d2['mild_pred_trip_iv']:.1f}")
    print(f"   Shortcuts: direct={s2['shortcuts']['direct']['native_p90_2028_mw']:.1f}, rig={s2['shortcuts']['rigorous']['native_p90_2028_mw']:.1f}, "
          f"one_fact={s2['shortcuts']['one_fact']['native_p90_2028_mw']:.1f}, cut200={s2['shortcuts']['cutoff']['native_p90_2028_mw']:.1f}, over={s2['shortcuts']['over']['native_p90_2028_mw']:.1f}")
    print(f"Step 3 (Waikato):      Truth={res['wk_sys']['truth']['waikato_sust_mw']:.2f} MW | Golden={s3['golden']['waikato_sust_mw']:.2f} MW "
          f"(Qmax_dry={s3['golden']['taupo_qmax_dry']:.2f} m3/s, lags={s3['golden']['lags']}, tw_loss={s3['golden']['tailwater_loss_pct']:.2f}%)")
    print(f"   Shortcuts: direct={s3['shortcuts']['direct']['waikato_sust_mw']:.1f}, rig={s3['shortcuts']['rigorous']['waikato_sust_mw']:.1f}, "
          f"one_fact={s3['shortcuts']['one_fact']['waikato_sust_mw']:.1f}, cut={s3['shortcuts']['cutoff']['waikato_sust_mw']:.1f}, over={s3['shortcuts']['over']['waikato_sust_mw']:.1f}")
    gc = res["g_comb"]
    print(f"Combine Golden:        LOLE_U90(0MW)={gc['LOLE_U90_AT_0MW']:.4f}, LOLE_U90(600MW)={gc['LOLE_U90_AT_600MW']:.4f} (mean={gc['LOLE_MEAN_AT_600MW']:.4f}), "
          f"CONT_REQ_MW={gc['CONT_REQ_MW']:.2f} -> PROCURE {gc['REQ_BLOCK_MW']:.0f} MW")
    for m, uc in res["ucb_checks"].items():
        print(f"   UCB({m}): LOLE_U90(600MW)={uc['LOLE_U90_AT_600MW']:.4f}, CONT_REQ_MW={uc['CONT_REQ_MW']:.2f} -> {uc['REQ_BLOCK_MW']:.0f} MW")
    print("=== CORELIB ===")
    return corelib.run(res["spec"])


if __name__ == "__main__":
    sys.exit(main())
