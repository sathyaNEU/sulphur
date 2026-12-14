#!/usr/bin/env python3
"""
ag_task14 v4 -- Cut-Pack Empirical Analysis Engine
Stages raw operational exports in ag_task14/target/ through the shipped torrens_energy_balance_etl.py,
estimates all three independent physical loss mechanisms strictly from conformed archives + network outlook,
runs all defensible rival variants (6 x 6 x 6 = 216 Cartesian combinations) and shortcut/hurried routes,
and writes:
  - ag_task14/generator/figures.json
  - ag_task14/generator/effort.json
"""

from __future__ import annotations

import csv
import importlib.util
import json
import math
import os
import shutil
import sys
import tempfile
from typing import Dict, List, Tuple

import numpy as np
import openpyxl
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.signal import lombscargle

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
FIGURES_PATH = os.path.join(GEN_DIR, "figures.json")
EFFORT_PATH = os.path.join(GEN_DIR, "effort.json")

YEARS = ("FY2028", "FY2029", "FY2030", "FY2031")
DELTA_15M_MIN = 15.0
PHASOR_ANGLES = np.array([0.0, 2.0 * math.pi / 3.0, 4.0 * math.pi / 3.0], dtype=float)


# =============================================================================
# 1. DYNAMICALLY EXECUTE SHIPPED ETL AND LOAD CONFORMED PACK DATA
# =============================================================================

def load_shipped_etl(target_dir: str):
    etl_path = os.path.join(target_dir, "torrens_energy_balance_etl.py")
    prev_bc = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location("torrens_energy_balance_etl_shipped", etl_path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules["torrens_energy_balance_etl_shipped"] = mod
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.dont_write_bytecode = prev_bc


def load_outlook_parameters(target_dir: str) -> dict:
    """Read regulatory constants strictly from tvec_fy2028_2031_network_outlook.xlsx."""
    wb = openpyxl.load_workbook(os.path.join(target_dir, "tvec_fy2028_2031_network_outlook.xlsx"), data_only=False)

    ws1 = wb["Fiscal_Sales_and_Conductors"]
    billed_sales = {}
    core_fixed = None
    ulr_ceiling = None
    l_scale = {}
    kappa = {}
    for row in ws1.iter_rows(min_row=5, max_row=8, values_only=True):
        yr = str(row[0]).strip()
        billed_sales[yr] = float(row[1])
        core_fixed = float(row[2])
        ulr_ceiling = float(row[3])
        l_scale[yr] = float(row[4])
        kappa[yr] = float(row[5])

    ws2 = wb["Harmonic_Eddy_Parameters"]
    n_feeders = None
    c_eddy = None
    gamma = {}
    hrs_yr = None
    for row in ws2.iter_rows(min_row=4, max_row=7, values_only=True):
        yr = str(row[0]).strip()
        n_feeders = int(row[1])
        c_eddy = float(row[2])
        gamma[yr] = float(row[3])
        hrs_yr = float(row[4])

    ws3 = wb["Neutral_Return_Parameters"]
    n_zones = None
    r_neutral_zone = None
    forecast_hrs = None
    for row in ws3.iter_rows(min_row=4, max_row=7, values_only=True):
        n_zones = int(row[1])
        r_neutral_zone = float(row[2])
        forecast_hrs = int(row[4])

    ws4 = wb["Feeder_Asset_Register"]
    feeders = []
    r_eff_map = {}
    substation_map = {}
    zone_map = {}
    for row in ws4.iter_rows(min_row=2, values_only=True):
        if row[0]:
            fid = str(row[0]).strip()
            feeders.append(fid)
            substation_map[fid] = str(row[1]).strip()
            zone_map[fid] = str(row[2]).strip()
            r_eff_map[fid] = float(row[5])

    return {
        "billed_sales_gwh": billed_sales,
        "e_core_fixed_gwh": core_fixed,
        "ulr_ceiling_pct": ulr_ceiling,
        "l_scale": l_scale,
        "kappa": kappa,
        "n_feeders": n_feeders,
        "c_eddy": c_eddy,
        "gamma": gamma,
        "hours_per_year": hrs_yr,
        "n_zones": n_zones,
        "r_neutral_zone_ohm": r_neutral_zone,
        "r_neutral_total_ohm": float(n_zones) * r_neutral_zone,
        "forecast_hours": forecast_hrs,
        "feeders": feeders,
        "r_eff_fdr_map": r_eff_map,
        "feeder_substations": substation_map,
        "feeder_zones": zone_map,
    }


def load_staged_pack(target_dir: str) -> dict:
    """Run shipped ETL into a clean temp folder and parse all 5 staged CSVs plus outlook workbook."""
    etl = load_shipped_etl(target_dir)
    params = load_outlook_parameters(target_dir)
    tmp_dir = tempfile.mkdtemp(prefix="tvec_stage_")
    try:
        manifest = etl.run_staging(target_dir, tmp_dir)

        # 1. 15-minute MV feeder current averages (12 feeders x 6,000 intervals)
        fdr_pts: Dict[str, List[Tuple[int, float]]] = {fid: [] for fid in params["feeders"]}
        with open(os.path.join(tmp_dir, "staged_feeder_15min_current.csv"), encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                fdr_pts[row["feeder_id"]].append((int(row["interval_idx"]), float(row["avg_current_amps"])))
        y_15m_rows = []
        r_eff_arr = []
        for fid in params["feeders"]:
            pts = sorted(fdr_pts[fid], key=lambda x: x[0])
            y_15m_rows.append([v for _, v in pts])
            r_eff_arr.append(params["r_eff_fdr_map"][fid])
        y_15m = np.array(y_15m_rows, dtype=float)
        r_eff_fdr = np.array(r_eff_arr, dtype=float)

        # 2. Irregular SCADA harmonic current polls
        t_list, i_list = [], []
        with open(os.path.join(tmp_dir, "staged_harmonic_polls.csv"), encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                t_list.append(float(row["poll_hour_since_2025"]))
                i_list.append(float(row["current_amps"]))
        t_polls = np.array(t_list, dtype=float)
        i_obs = np.array(i_list, dtype=float)
        ord_p = np.argsort(t_polls)
        t_polls, i_obs = t_polls[ord_p], i_obs[ord_p]

        # 3a. Substation neutral-bond CT readings (480 synchronized hours)
        nct_by_hr: Dict[int, float] = {}
        season_by_hr: Dict[int, str] = {}
        with open(os.path.join(tmp_dir, "staged_substation_neutral_ct.csv"), encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                h = int(row["campaign_hour_idx"])
                nct_by_hr[h] = float(row["neutral_current_amps"])
                season_by_hr[h] = row["season_label"]
        hist_hours = sorted(nct_by_hr.keys())
        hr_to_pos = {h: idx for idx, h in enumerate(hist_hours)}
        in_obs_hist = np.array([nct_by_hr[h] for h in hist_hours], dtype=float)

        # 3b. Historical 48-lateral hourly currents (480 x 48)
        lat_set = set()
        lat_raw_rows = []
        with open(os.path.join(tmp_dir, "staged_lateral_hourly_current.csv"), encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                lid = row["lateral_id"]
                lat_set.add(lid)
                lat_raw_rows.append((int(row["campaign_hour_idx"]), lid, float(row["current_amps"])))
        lateral_ids = sorted(lat_set)
        lat_to_col = {lid: idx for idx, lid in enumerate(lateral_ids)}
        I_lat_hist = np.zeros((len(hist_hours), len(lateral_ids)), dtype=float)
        for h, lid, val in lat_raw_rows:
            I_lat_hist[hr_to_pos[h], lat_to_col[lid]] = val

        # 3c. Filed FY2028-FY2031 48-lateral forecast profiles (4 x 96 x 48)
        fy_hrs: Dict[str, set] = {yr: set() for yr in YEARS}
        fy_raw: Dict[str, List[Tuple[int, str, float]]] = {yr: [] for yr in YEARS}
        with open(os.path.join(tmp_dir, "staged_lateral_fy_profiles.csv"), encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                yr = row["fiscal_year"]
                h = int(row["profile_hour_idx"])
                fy_hrs[yr].add(h)
                fy_raw[yr].append((h, row["lateral_id"], float(row["forecast_current_amps"])))
        I_lat_fy: Dict[str, np.ndarray] = {}
        for yr in YEARS:
            h_sorted = sorted(fy_hrs[yr])
            hp = {h: idx for idx, h in enumerate(h_sorted)}
            mat = np.zeros((len(h_sorted), len(lateral_ids)), dtype=float)
            for h, lid, val in fy_raw[yr]:
                mat[hp[h], lat_to_col[lid]] = val
            I_lat_fy[yr] = mat

        return {
            "params": params,
            "manifest": manifest,
            "s1": {"y_15m": y_15m, "r_eff_fdr": r_eff_fdr, "feeder_ids": params["feeders"]},
            "s2": {"t_polls": t_polls, "i_obs": i_obs},
            "s3": {
                "lateral_ids": lateral_ids,
                "I_lat_hist": I_lat_hist,
                "in_obs_hist": in_obs_hist,
                "I_lat_fy": I_lat_fy,
                "season_by_hr": season_by_hr,
            },
        }
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


# =============================================================================
# 2. PHYSICAL ESTIMATORS (STEPS 1, 2, 3) + VARIANTS + SHORTCUTS
# =============================================================================

def combine_ulr(e_cond: Dict[str, float], e_eddy: Dict[str, float], e_neutral: Dict[str, float], params: dict) -> Dict[str, float]:
    out = {}
    for yr in YEARS:
        tot_loss = e_cond[yr] + e_eddy[yr] + e_neutral[yr] + params["e_core_fixed_gwh"]
        injected = params["billed_sales_gwh"][yr] + tot_loss
        out[yr] = 100.0 * tot_loss / injected
    return out


def first_reopener_year(ulr: Dict[str, float], ceiling: float = 8.50) -> str:
    for yr in YEARS:
        if ulr[yr] >= ceiling:
            return yr
    return "NO_REOPENER"


# --- STEP 1: Continuous-Time Vanmarcke OU Boxcar Deconvolution ---

def gamma_ou(u: float | np.ndarray) -> float | np.ndarray:
    u_arr = np.asarray(u, dtype=float)
    val = (2.0 / np.maximum(u_arr ** 2, 1e-12)) * (u_arr - 1.0 + np.exp(-u_arr))
    return float(val) if np.ndim(u) == 0 else val


def ou_block_rho1(u: float) -> float:
    eu = math.exp(-u)
    return ((1.0 - eu) ** 2) / max(2.0 * (u - 1.0 + eu), 1e-12)


def ou_arma_theta(u: float) -> Tuple[float, float, float]:
    phi = math.exp(-u)
    r1 = ou_block_rho1(u)
    a = r1 - phi
    b = 2.0 * phi * r1 - 1.0 - phi * phi
    if abs(a) < 1e-12:
        th = 0.0
    else:
        disc = max(0.0, b * b - 4.0 * a * a)
        th = (-b - math.sqrt(disc)) / (2.0 * a)
        th = max(0.0, min(0.9999, th))
    ve = (1.0 - phi * phi) / (1.0 + 2.0 * phi * th + th * th)
    return phi, th, ve


def _build_diurnal_design(n_ints: int, delta_min: float = DELTA_15M_MIN) -> np.ndarray:
    t_hr = np.arange(n_ints, dtype=float) * (delta_min / 60.0)
    return np.column_stack([
        np.ones(n_ints, dtype=float),
        np.cos(2.0 * math.pi * t_hr / 24.0),
        np.sin(2.0 * math.pi * t_hr / 24.0),
        np.cos(4.0 * math.pi * t_hr / 24.0),
        np.sin(4.0 * math.pi * t_hr / 24.0),
    ])


def _whittle_ou_nll(u_val: float, freqs: np.ndarray, p_bar: np.ndarray, n_f: int) -> float:
    phi, th, ve = ou_arma_theta(u_val)
    c = np.cos(freqs)
    S = ve * (1.0 + th * th + 2.0 * th * c) / np.maximum(1.0 + phi * phi - 2.0 * phi * c, 1e-12)
    return float(n_f * np.sum(np.log(S) + p_bar / S))


def _whittle_ar1_nll(rho: float, freqs: np.ndarray, p_bar: np.ndarray, n_f: int) -> float:
    c = np.cos(freqs)
    S = (1.0 - rho * rho) / np.maximum(1.0 + rho * rho - 2.0 * rho * c, 1e-12)
    return float(n_f * np.sum(np.log(S) + p_bar / S))


def _whittle_matern32_nll(l_val: float, freqs: np.ndarray, p_bar: np.ndarray, n_f: int) -> float:
    xs = np.linspace(-1.0, 1.0, 401)
    w = 1.0 - np.abs(xs)
    c_vec = np.array([
        np.trapezoid(w * (1.0 + math.sqrt(3.0) * np.abs(k + xs) / l_val) * np.exp(-math.sqrt(3.0) * np.abs(k + xs) / l_val), xs)
        for k in range(9)
    ])
    c_vec /= max(c_vec[0], 1e-12)
    S = np.full_like(freqs, c_vec[0])
    for k in range(1, len(c_vec)):
        S = S + 2.0 * c_vec[k] * np.cos(k * freqs)
    S = np.maximum(S, 1e-12)
    return float(n_f * np.sum(np.log(S) + p_bar / S))


def run_step1_all(data: dict) -> dict:
    y_15m = data["s1"]["y_15m"]
    r_eff = data["s1"]["r_eff_fdr"]
    feeder_ids = data["s1"]["feeder_ids"]
    params = data["params"]
    hrs_yr = params["hours_per_year"]
    n_f, n_t = y_15m.shape

    X_diu = _build_diurnal_design(n_t, DELTA_15M_MIN)
    res = np.zeros_like(y_15m)
    mu2_f = np.zeros(n_f, dtype=float)
    for f in range(n_f):
        coef, _, _, _ = np.linalg.lstsq(X_diu, y_15m[f], rcond=None)
        mh = X_diu @ coef
        mu2_f[f] = float(np.mean(mh ** 2))
        res[f] = y_15m[f] - mh
    var_15m_f = np.var(res, axis=1)
    z = res / np.sqrt(np.maximum(var_15m_f[:, None], 1e-12))
    acfs = [1.0] + [float(np.mean(z[:, :-k] * z[:, k:])) for k in range(1, 7)]
    mu2_w = float(np.sum(r_eff * mu2_f))
    var15_w = float(np.sum(r_eff * var_15m_f))

    # Cross-check SF9: 96 quarter-hour slot means vs 24h+12h harmonic mean
    slot_mu2_f = np.zeros(n_f, dtype=float)
    slot_var15_f = np.zeros(n_f, dtype=float)
    slots = np.arange(n_t) % 96
    for f in range(n_f):
        s_means = np.array([np.mean(y_15m[f, slots == s]) for s in range(96)], dtype=float)
        mh_s = s_means[slots]
        slot_mu2_f[f] = float(np.mean(mh_s ** 2))
        slot_var15_f[f] = float(np.var(y_15m[f] - mh_s))
    sf9_rel_diff_pct = 100.0 * abs(float(np.sum(r_eff * slot_var15_f)) - var15_w) / var15_w

    fft_p = (np.abs(np.fft.rfft(z, axis=1)) ** 2) / n_t
    p_bar = np.mean(fft_p[:, 1:-1], axis=0)
    freqs = np.fft.rfftfreq(n_t, d=1.0)[1:-1] * 2.0 * math.pi

    def _score_var(sig2_w: float) -> Dict[str, float]:
        return {
            yr: ((params["l_scale"][yr] ** 2) * mu2_w + (params["kappa"][yr] ** 2) * sig2_w) * hrs_yr / 1.0e9
            for yr in YEARS
        }

    # Whittle MLE & likelihood separation vs AR(1) and Matern-3/2
    r_wh = minimize_scalar(lambda u: _whittle_ou_nll(u, freqs, p_bar, n_f), bounds=(0.15, 6.0), method="bounded", options={"xatol": 1e-7})
    u_wh = float(r_wh.x)
    ll_ou = float(r_wh.fun)
    r_ar1 = minimize_scalar(lambda p: _whittle_ar1_nll(p, freqs, p_bar, n_f), bounds=(0.01, 0.98), method="bounded")
    r_m32 = minimize_scalar(lambda l: _whittle_matern32_nll(l, freqs, p_bar, n_f), bounds=(0.10, 4.0), method="bounded")
    d_ll_ar1 = float(2.0 * (float(r_ar1.fun) - ll_ou))
    d_ll_m32 = float(2.0 * (float(r_m32.fun) - ll_ou))

    variants = {}

    # 1. golden: Exact conditional Gaussian ARMA(1,1) innovations MLE constrained to block-averaged OU
    def arma_nll(u_val: float) -> float:
        phi, th, ve = ou_arma_theta(u_val)
        e = np.zeros_like(z)
        e[:, 0] = z[:, 0]
        for t in range(1, n_t):
            e[:, t] = z[:, t] - phi * z[:, t - 1] - th * e[:, t - 1]
        return float(0.5 * z.size * (math.log(ve) + float(np.mean(e[:, 5:] ** 2)) / ve))

    rm_g = minimize_scalar(arma_nll, bounds=(max(0.2, u_wh - 0.5), u_wh + 0.5), method="bounded", options={"xatol": 1e-6})
    u_g = float(rm_g.x)
    tau_g = DELTA_15M_MIN / u_g
    gam_g = gamma_ou(u_g)
    phi_g, th_g, _ = ou_arma_theta(u_g)
    sig2_g = var15_w / gam_g
    variants["golden"] = {"tau_min": tau_g, "u": u_g, "gamma": gam_g, "sig2_w": sig2_g, "yr": _score_var(sig2_g)}

    # 2. v_whittle
    tau_wh = DELTA_15M_MIN / u_wh
    gam_wh = gamma_ou(u_wh)
    sig2_wh = var15_w / gam_wh
    variants["v_whittle"] = {"tau_min": tau_wh, "u": u_wh, "gamma": gam_wh, "sig2_w": sig2_wh, "yr": _score_var(sig2_wh)}

    # 3. v_mom_r1
    u_r1 = float(brentq(lambda u: ou_block_rho1(u) - acfs[1], 0.05, 10.0))
    tau_r1 = DELTA_15M_MIN / u_r1
    gam_r1 = gamma_ou(u_r1)
    sig2_r1 = var15_w / gam_r1
    variants["v_mom_r1"] = {"tau_min": tau_r1, "u": u_r1, "gamma": gam_r1, "sig2_w": sig2_r1, "yr": _score_var(sig2_r1)}

    # 4. v_mom_r2r1
    ratio21 = max(1e-4, min(0.95, acfs[2] / max(acfs[1], 1e-6)))
    u_21 = -math.log(ratio21)
    tau_21 = DELTA_15M_MIN / u_21
    gam_21 = gamma_ou(u_21)
    sig2_21 = var15_w / gam_21
    variants["v_mom_r2r1"] = {"tau_min": tau_21, "u": u_21, "gamma": gam_21, "sig2_w": sig2_21, "yr": _score_var(sig2_21)}

    # 5. v_vanmarcke_nls (multi-scale rollup 15m..120m)
    ks = np.array([1, 2, 3, 4, 6, 8], dtype=float)
    rollup_rows = []
    vr = []
    for k in ks.astype(int):
        m = (n_t // k) * k
        blk = z[:, :m].reshape(n_f, -1, k).mean(axis=2)
        v_rel = float(np.mean(np.var(blk, axis=1)))
        vr.append(v_rel)
        blk_raw = res[:, :m].reshape(n_f, -1, k).mean(axis=2)
        v_raw_w = float(np.sum(r_eff * np.var(blk_raw, axis=1)))
        rollup_rows.append({
            "window_min": int(k * DELTA_15M_MIN),
            "k_blocks": int(k),
            "empirical_var_ratio": v_rel,
            "ou_predicted_ratio": float(gamma_ou(k * u_g) / gam_g),
            "weighted_var_ohm_a2": v_raw_w,
        })
    vr_arr = np.array(vr, dtype=float)
    rm_vn = minimize_scalar(lambda u: float(np.sum((vr_arr - gamma_ou(ks * u) / gamma_ou(u)) ** 2)), bounds=(0.15, 6.0), method="bounded")
    u_vn = float(rm_vn.x)
    tau_vn = DELTA_15M_MIN / u_vn
    gam_vn = gamma_ou(u_vn)
    sig2_vn = var15_w / gam_vn
    variants["v_vanmarcke_nls"] = {"tau_min": tau_vn, "u": u_vn, "gamma": gam_vn, "sig2_w": sig2_vn, "yr": _score_var(sig2_vn)}

    # 6. v_per_feeder_ou
    sig2_pf = 0.0
    taus_pf = []
    feeder_rows = []
    for f in range(n_f):
        rf1 = float(np.mean(z[f, :-1] * z[f, 1:]))
        uf = float(brentq(lambda u: ou_block_rho1(u) - rf1, 0.05, 10.0))
        tf = DELTA_15M_MIN / uf
        taus_pf.append(tf)
        sig2_f_ind = float(var_15m_f[f] / gamma_ou(uf))
        sig2_f_pool = float(var_15m_f[f] / gam_g)
        sig2_pf += float(r_eff[f]) * sig2_f_ind
        fid = feeder_ids[f]
        feeder_rows.append({
            "feeder_id": fid,
            "substation": params["feeder_substations"][fid],
            "zone": params["feeder_zones"][fid],
            "r_eff_ohm": float(r_eff[f]),
            "mu2_a2": float(mu2_f[f]),
            "var_15m_a2": float(var_15m_f[f]),
            "sigma2_deconv_a2": sig2_f_pool,
            "rho1_emp": rf1,
            "tau_fdr_min": tf,
            "econd_fy2029_gwh": float(r_eff[f] * ((params["l_scale"]["FY2029"] ** 2) * mu2_f[f] + (params["kappa"]["FY2029"] ** 2) * sig2_f_pool) * hrs_yr / 1.0e9),
            "econd_fy2031_gwh": float(r_eff[f] * ((params["l_scale"]["FY2031"] ** 2) * mu2_f[f] + (params["kappa"]["FY2031"] ** 2) * sig2_f_pool) * hrs_yr / 1.0e9),
        })
    tau_pf = float(np.mean(taus_pf))
    u_pf = DELTA_15M_MIN / tau_pf
    variants["v_per_feeder_ou"] = {"tau_min": tau_pf, "u": u_pf, "gamma": gamma_ou(u_pf), "sig2_w": sig2_pf, "yr": _score_var(sig2_pf)}

    # Shortcuts
    # hurried: 60-min hourly rollup squaring
    m60 = (n_t // 4) * 4
    y_60 = res[:, :m60].reshape(n_f, -1, 4).mean(axis=2)
    sig2_h = float(np.sum(r_eff * np.var(y_60, axis=1)))
    # rigorous: direct 15-min conformed interval squaring
    sig2_r = var15_w
    # one_fact: linear 15m/30m variance extrapolation to Delta=0
    m30 = (n_t // 2) * 2
    y_30 = res[:, :m30].reshape(n_f, -1, 2).mean(axis=2)
    var30_w = float(np.sum(r_eff * np.var(y_30, axis=1)))
    sig2_1 = var15_w + (var15_w - var30_w)

    return {
        "variants": variants,
        "shortcuts": {
            "hurried": {"tau_min": 60.0, "sig2_w": sig2_h, "yr": _score_var(sig2_h)},
            "rigorous": {"tau_min": 15.0, "sig2_w": sig2_r, "yr": _score_var(sig2_r)},
            "one_fact": {"tau_min": 12.0, "sig2_w": sig2_1, "yr": _score_var(sig2_1)},
        },
        "diagnostics": {
            "n_feeders": n_f,
            "n_intervals_per_feeder": n_t,
            "delta_min": DELTA_15M_MIN,
            "mu2_weighted_ohm_a2": mu2_w,
            "var15_weighted_ohm_a2": var15_w,
            "sigma2_deconv_weighted_ohm_a2": sig2_g,
            "arma_phi": phi_g,
            "arma_theta": th_g,
            "acfs_lag0_to_6": acfs,
            "rho2_over_rho1": acfs[2] / max(acfs[1], 1e-12),
            "whittle_2delta_ll_vs_ar1": d_ll_ar1,
            "whittle_2delta_ll_vs_matern32": d_ll_m32,
            "sf9_slot_vs_harmonic_var_diff_pct": sf9_rel_diff_pct,
            "rollup_table": rollup_rows,
            "feeder_table": feeder_rows,
        },
    }


# --- STEP 2: Sub-Nyquist Irregular SCADA Lomb-Scargle (Proven 0/25 Undefeated, L151) ---

def _fast_lomb_scan(t: np.ndarray, y: np.ndarray, f_max: float = 3.5, oversample: int = 4) -> Tuple[np.ndarray, np.ndarray]:
    yc = y - np.mean(y)
    t0 = t - t[0]
    T = float(t0[-1])
    dt_bin = 1.0 / (8.0 * f_max)
    M = int(2 ** math.ceil(math.log2(max(256, oversample * T / dt_bin))))
    idx_f = t0 / dt_bin
    i0 = np.floor(idx_f).astype(int)
    frac = idx_f - i0
    grid = np.zeros(M, dtype=float)
    np.add.at(grid, i0, yc * (1.0 - frac))
    np.add.at(grid, i0 + 1, yc * frac)
    spec = np.fft.rfft(grid)
    freqs = np.fft.rfftfreq(M, d=dt_bin)
    mask = (freqs >= 0.01) & (freqs <= f_max)
    return freqs[mask], np.abs(spec[mask]) ** 2


def _joint_harmonic_rss(f_vec: np.ndarray, t: np.ndarray, y: np.ndarray) -> float:
    cols = [np.ones_like(t)]
    for fk in f_vec:
        ang = 2.0 * math.pi * fk * t
        cols.append(np.cos(ang)); cols.append(np.sin(ang))
    X = np.column_stack(cols)
    b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ b
    return float(np.dot(r, r))


def _refine_freqs_continuous(t: np.ndarray, y: np.ndarray, freqs_init: List[float], joint: bool = True) -> List[float]:
    yc = y - np.mean(y)
    f_cur = []
    for f0 in freqs_init:
        grid = np.linspace(max(0.005, f0 - 0.0008), f0 + 0.0008, 161)
        pgram = lombscargle(t, yc, 2.0 * math.pi * grid, normalize=True)
        f_best = float(grid[int(np.argmax(pgram))])
        opt1 = minimize_scalar(
            lambda f: -float(np.asarray(lombscargle(t, yc, np.array([2.0 * math.pi * f]), normalize=True)).item()),
            bounds=(max(0.005, f_best - 5e-5), f_best + 5e-5),
            method="bounded",
            options={"xatol": 1e-9},
        )
        f_cur.append(float(opt1.x))
    if joint and len(f_cur) > 0:
        rn = minimize(
            _joint_harmonic_rss,
            np.array(f_cur, dtype=float),
            args=(t, y),
            method="Nelder-Mead",
            options={"xatol": 1e-8, "fatol": 1e-8, "maxiter": 600},
        )
        f_cur = sorted(float(v) for v in rn.x)
    else:
        f_cur.sort()
    return f_cur


def _detect_lomb_peaks(t: np.ndarray, y: np.ndarray, f_max: float = 3.5, n_peaks: int = 4) -> List[float]:
    resid = y - np.mean(y)
    found: List[float] = []
    for _ in range(n_peaks):
        fg, pw = _fast_lomb_scan(t, resid, f_max=f_max, oversample=4)
        f_pk = float(fg[int(np.argmax(pw))])
        zgrid = np.linspace(max(0.005, f_pk - 0.0008), f_pk + 0.0008, 81)
        zp = lombscargle(t, resid, 2.0 * math.pi * zgrid, normalize=True)
        if float(np.max(zp)) < 0.02:
            break
        f_best = float(zgrid[int(np.argmax(zp))])
        opt1 = minimize_scalar(
            lambda f: -float(np.asarray(lombscargle(t, resid, np.array([2.0 * math.pi * f]), normalize=True)).item()),
            bounds=(max(0.005, f_best - 5e-5), f_best + 5e-5),
            method="bounded",
            options={"xatol": 1e-9},
        )
        found.append(float(opt1.x))
        cols = [np.ones_like(t)]
        for fk in found:
            ang = 2.0 * math.pi * fk * t
            cols.append(np.cos(ang)); cols.append(np.sin(ang))
        X = np.column_stack(cols)
        b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ b
    found.sort()
    return found


def _fit_modes_on_irregular(
    t: np.ndarray,
    y: np.ndarray,
    freqs_init: List[float],
    huber: bool = False,
    joint: bool = True,
    pre_refined: bool = False,
) -> Tuple[List[float], List[float], float, float]:
    freqs = list(freqs_init) if pre_refined else _refine_freqs_continuous(t, y, freqs_init, joint=joint)
    cols = [np.ones_like(t)]
    for fk in freqs:
        ang = 2.0 * math.pi * fk * t
        cols.append(np.cos(ang)); cols.append(np.sin(ang))
    X = np.column_stack(cols)
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    if huber:
        for _ in range(8):
            res = y - X @ beta
            mad = float(np.median(np.abs(res)) / 0.6745)
            d = 1.345 * max(mad, 1e-6)
            w = np.where(np.abs(res) <= d, 1.0, d / np.maximum(np.abs(res), 1e-9))
            sw = np.sqrt(w)
            beta, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    amps = [math.hypot(float(beta[1 + 2 * k]), float(beta[2 + 2 * k])) for k in range(len(freqs))]
    slew_ms = 0.5 * sum((2.0 * math.pi * fk) ** 2 * (ak ** 2) for fk, ak in zip(freqs, amps))
    r2 = 1.0 - float(np.var(y - X @ beta) / np.var(y))
    return freqs, amps, slew_ms, r2


def run_step2_all(data: dict) -> dict:
    t = data["s2"]["t_polls"]
    y = data["s2"]["i_obs"]
    params = data["params"]
    n_fdr = params["n_feeders"]
    c_eddy = params["c_eddy"]
    hrs_yr = params["hours_per_year"]

    def _score_slew(slew_ms: float) -> Dict[str, float]:
        return {yr: n_fdr * c_eddy * (params["gamma"][yr] ** 2) * slew_ms * hrs_yr / 1.0e6 for yr in YEARS}

    peaks = _detect_lomb_peaks(t, y, f_max=3.5, n_peaks=4)
    freqs_g, amps_g, slew_g, r2_g = _fit_modes_on_irregular(t, y, peaks, huber=False, joint=True)

    low_f = [f for f in freqs_g if f <= 0.50]
    _, _, slew_low, r2_low = _fit_modes_on_irregular(t, y, low_f, huber=False, pre_refined=True)

    variants = {}
    variants["golden"] = {"slew_ms": slew_g, "freqs": freqs_g, "amps": amps_g, "r2": r2_g, "yr": _score_slew(slew_g)}

    _, _, slew_h, _ = _fit_modes_on_irregular(t, y, freqs_g, huber=True, pre_refined=True)
    variants["v_huber_ls"] = {"slew_ms": slew_h, "yr": _score_slew(slew_h)}

    resid = y - np.mean(y)
    slew_cl = 0.0
    for fk in freqs_g:
        ang = 2.0 * math.pi * fk * t
        X1 = np.column_stack([np.ones_like(t), np.cos(ang), np.sin(ang)])
        b1, _, _, _ = np.linalg.lstsq(X1, resid, rcond=None)
        ak = math.hypot(float(b1[1]), float(b1[2]))
        slew_cl += 0.5 * ((2.0 * math.pi * fk) ** 2) * (ak ** 2)
        resid = resid - X1 @ b1
    variants["v_clean_seq"] = {"slew_ms": slew_cl, "yr": _score_slew(slew_cl)}

    hw = 0.5 - 0.5 * np.cos(2.0 * math.pi * (t - t[0]) / max(t[-1] - t[0], 1.0))
    sw = np.sqrt(np.maximum(hw, 1e-6))
    cols = [np.ones_like(t)]
    for fk in freqs_g:
        ang = 2.0 * math.pi * fk * t
        cols.append(np.cos(ang)); cols.append(np.sin(ang))
    X = np.column_stack(cols)
    bw, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    amps_w = [math.hypot(float(bw[1 + 2 * k]), float(bw[2 + 2 * k])) for k in range(len(freqs_g))]
    slew_nu = 0.5 * sum((2.0 * math.pi * fk) ** 2 * (ak ** 2) for fk, ak in zip(freqs_g, amps_w))
    variants["v_nudft_hann"] = {"slew_ms": slew_nu, "yr": _score_slew(slew_nu)}

    _, _, slew_nl, _ = _fit_modes_on_irregular(t, y, peaks, huber=False, joint=False)
    variants["v_nls_joint"] = {"slew_ms": slew_nl, "yr": _score_slew(slew_nl)}

    m2 = int(len(t) * 0.67)
    _, _, slew_2y, _ = _fit_modes_on_irregular(t[:m2], y[:m2], peaks, huber=False, joint=True)
    variants["v_split_first2yr"] = {"slew_ms": slew_2y, "yr": _score_slew(slew_2y)}

    # Shortcuts
    t_unif = np.arange(math.ceil(t[0]), math.floor(t[-1]), 1.0)
    y_unif = np.interp(t_unif, t, y)
    yc = y_unif - np.mean(y_unif)
    spec = np.fft.rfft(yc)
    ff = np.fft.rfftfreq(len(yc), d=1.0)
    psd = (2.0 / (len(yc) ** 2)) * (np.abs(spec) ** 2)
    psd[0] = 0.0
    slew_fft = float(np.sum(((2.0 * math.pi * ff) ** 2) * psd))

    cs = CubicSpline(t, y)
    t30 = np.arange(t[0] + 1.0, t[-1] - 1.0, 0.5)
    dy_dt = cs(t30, 1)
    slew_spline = float(np.mean(dy_dt ** 2))

    dt_raw = np.diff(t)
    di_raw = np.diff(y)
    m_short = dt_raw <= 0.50
    slew_fd = float(np.mean((di_raw[m_short] / dt_raw[m_short]) ** 2))

    mode_rows = []
    for k, (fk, ak) in enumerate(zip(freqs_g, amps_g), start=1):
        contrib = 0.5 * ((2.0 * math.pi * fk) ** 2) * (ak ** 2)
        mode_rows.append({
            "mode_idx": k,
            "freq_cyc_hr": fk,
            "period_min": 60.0 / fk,
            "amp_amps": ak,
            "slew_contrib_a2hr2": contrib,
            "share_of_slew_pct": 100.0 * contrib / slew_g,
            "above_mean_nyquist": fk > 0.50,
        })

    return {
        "variants": variants,
        "shortcuts": {
            "hurried": {"slew_ms": slew_fft, "yr": _score_slew(slew_fft)},
            "rigorous": {"slew_ms": slew_spline, "yr": _score_slew(slew_spline)},
            "one_fact": {"slew_ms": slew_fd, "yr": _score_slew(slew_fd)},
        },
        "diagnostics": {
            "n_polls": int(len(t)),
            "mean_dt_hr": float(np.mean(dt_raw)),
            "min_dt_hr": float(np.min(dt_raw)),
            "max_dt_hr": float(np.max(dt_raw)),
            "mean_nyquist_cyc_hr": 0.5 / float(np.mean(dt_raw)),
            "r2_unaliased_4modes": r2_g,
            "r2_sub_nyquist_only": r2_low,
            "slew_sub_nyquist_only": slew_low,
            "modes": mode_rows,
        },
    }


# --- STEP 3: Blind 3-Phase Phasor Matrix Sensing Neutral-Return Loss ---

def _round_and_polish_3phase(I_hist: np.ndarray, in2_obs: np.ndarray, U_cont: np.ndarray) -> Tuple[np.ndarray, float]:
    M = U_cont.shape[0]
    th = np.arctan2(U_cont[:, 1], U_cont[:, 0]) % (2.0 * math.pi)
    best_l = 1.0e30
    best_ph = np.zeros(M, dtype=int)
    for sign in (1.0, -1.0):
        for ref in (0, 1, 2):
            rel = (sign * (th - th[ref])) % (2.0 * math.pi)
            dists = np.abs(np.angle(np.exp(1j * (rel[:, None] - PHASOR_ANGLES[None, :]))))
            ph = np.argmin(dists, axis=1)
            for _ in range(6):
                changed = False
                for m in range(M):
                    cur = int(ph[m])
                    bc, bl = cur, 1.0e30
                    for c in (0, 1, 2):
                        ph[m] = c
                        Uc = np.column_stack([np.cos(PHASOR_ANGLES[ph]), np.sin(PHASOR_ANGLES[ph])])
                        l = float(np.mean((np.sum((I_hist @ Uc) ** 2, axis=1) - in2_obs) ** 2))
                        if l < bl:
                            bl, bc = l, c
                    ph[m] = bc
                    if bc != cur:
                        changed = True
                if not changed:
                    break
            if bl < best_l:
                best_l = bl
                best_ph = ph.copy()
    # Canonicalize phase equivalence class labels (Phi_1, Phi_2, Phi_3) by lowest lateral index in each class
    remap = {}
    nxt = 0
    for c in best_ph:
        ci = int(c)
        if ci not in remap:
            remap[ci] = nxt
            nxt += 1
    canon_ph = np.array([remap[int(c)] for c in best_ph], dtype=int)
    return canon_ph, best_l


def _fit_burer_monteiro_in2(I_hist: np.ndarray, in2_obs: np.ndarray, seed_init: int = 144101) -> np.ndarray:
    T, M = I_hist.shape
    rng_s = np.random.default_rng(seed_init)
    def lg(u_flat):
        U = u_flat.reshape(M, 2)
        V = I_hist @ U
        err = np.sum(V ** 2, axis=1) - in2_obs
        val = 0.5 * float(np.mean(err ** 2))
        dU = (2.0 / T) * (I_hist.T @ (err[:, None] * V))
        return val, dU.ravel()
    best_r = None
    for _ in range(3):
        r = minimize(lg, rng_s.normal(0.0, 0.5, 2 * M), jac=True, method="L-BFGS-B", options={"maxiter": 600})
        if best_r is None or r.fun < best_r.fun:
            best_r = r
    return best_r.x.reshape(M, 2)


def _fit_wirtinger_amp(I_hist: np.ndarray, in_obs: np.ndarray, huber_delta: float | None = None, seed_init: int = 144202) -> np.ndarray:
    T, M = I_hist.shape
    rng_s = np.random.default_rng(seed_init)
    def lg(u_flat):
        U = u_flat.reshape(M, 2)
        V = I_hist @ U
        mag = np.sqrt(np.sum(V ** 2, axis=1) + 1.0e-8)
        err = mag - in_obs
        if huber_delta is None:
            val = 0.5 * float(np.mean(err ** 2))
            de = err
        else:
            ae = np.abs(err)
            val = float(np.mean(np.where(ae <= huber_delta, 0.5 * err ** 2, huber_delta * (ae - 0.5 * huber_delta))))
            de = np.where(ae <= huber_delta, err, huber_delta * np.sign(err))
        dU = (1.0 / T) * (I_hist.T @ ((de / mag)[:, None] * V))
        return val, dU.ravel()
    best_r = None
    for _ in range(3):
        r = minimize(lg, rng_s.normal(0.0, 0.5, 2 * M), jac=True, method="L-BFGS-B", options={"maxiter": 600})
        if best_r is None or r.fun < best_r.fun:
            best_r = r
    return best_r.x.reshape(M, 2)


def run_step3_all(data: dict) -> dict:
    s3 = data["s3"]
    params = data["params"]
    lateral_ids = s3["lateral_ids"]
    I_hist = s3["I_lat_hist"]
    in_obs = s3["in_obs_hist"]
    in2_obs = in_obs ** 2
    I_fy = s3["I_lat_fy"]
    T, M = I_hist.shape
    r_neut_total = params["r_neutral_total_ohm"]
    hrs_yr = params["hours_per_year"]

    def _score_U(U_mat: np.ndarray) -> Tuple[Dict[str, float], Dict[str, float], float, float]:
        in2_h_pred = np.sum((I_hist @ U_mat) ** 2, axis=1)
        r2_h = 1.0 - float(np.var(in2_obs - in2_h_pred) / np.var(in2_obs))
        rmse_a = float(np.sqrt(np.mean((np.sqrt(np.maximum(in2_h_pred, 0.0)) - in_obs) ** 2)))
        in2_yr = {yr: float(np.mean(np.sum((I_fy[yr] @ U_mat) ** 2, axis=1))) for yr in YEARS}
        gwh_yr = {yr: r_neut_total * in2_yr[yr] * hrs_yr / 1.0e9 for yr in YEARS}
        return gwh_yr, in2_yr, r2_h, rmse_a

    variants = {}

    # 1. golden: Rank-2 Burer-Monteiro IN2 L-BFGS + 120-deg rounding & polish
    U_bm = _fit_burer_monteiro_in2(I_hist, in2_obs, seed_init=144101)
    ph_g, _ = _round_and_polish_3phase(I_hist, in2_obs, U_bm)
    U_g = np.column_stack([np.cos(PHASOR_ANGLES[ph_g]), np.sin(PHASOR_ANGLES[ph_g])])
    yr_g, in2_g, r2_g, rmse_g = _score_U(U_g)
    variants["golden"] = {"in2_fy2031": in2_g["FY2031"], "in2_yr": in2_g, "r2": r2_g, "rmse_amps": rmse_g, "yr": yr_g}

    # 2. v_wirtinger_amp
    U_w = _fit_wirtinger_amp(I_hist, in_obs, huber_delta=None, seed_init=144202)
    ph_w, _ = _round_and_polish_3phase(I_hist, in2_obs, U_w)
    U_ws = np.column_stack([np.cos(PHASOR_ANGLES[ph_w]), np.sin(PHASOR_ANGLES[ph_w])])
    yr_w, in2_w, r2_w, rmse_w = _score_U(U_ws)
    variants["v_wirtinger_amp"] = {"in2_fy2031": in2_w["FY2031"], "in2_yr": in2_w, "r2": r2_w, "rmse_amps": rmse_w, "yr": yr_w}

    # 3. v_huber_amp
    U_h = _fit_wirtinger_amp(I_hist, in_obs, huber_delta=4.5, seed_init=144303)
    ph_h, _ = _round_and_polish_3phase(I_hist, in2_obs, U_h)
    U_hs = np.column_stack([np.cos(PHASOR_ANGLES[ph_h]), np.sin(PHASOR_ANGLES[ph_h])])
    yr_h, in2_h, r2_h, rmse_h = _score_U(U_hs)
    variants["v_huber_amp"] = {"in2_fy2031": in2_h["FY2031"], "in2_yr": in2_h, "r2": r2_h, "rmse_amps": rmse_h, "yr": yr_h}

    # 4. v_unit_reg_bm
    rng_u = np.random.default_rng(144404)
    def lg_reg(u_flat):
        U = u_flat.reshape(M, 2)
        V = I_hist @ U
        err = np.sum(V ** 2, axis=1) - in2_obs
        n2 = np.sum(U ** 2, axis=1) - 1.0
        val = 0.5 * float(np.mean(err ** 2)) + 50.0 * float(np.mean(n2 ** 2))
        dU = (2.0 / T) * (I_hist.T @ (err[:, None] * V)) + (200.0 / M) * (n2[:, None] * U)
        return val, dU.ravel()
    r_reg = minimize(lg_reg, rng_u.normal(0.0, 0.5, 2 * M), jac=True, method="L-BFGS-B", options={"maxiter": 600})
    ph_r, _ = _round_and_polish_3phase(I_hist, in2_obs, r_reg.x.reshape(M, 2))
    U_rs = np.column_stack([np.cos(PHASOR_ANGLES[ph_r]), np.sin(PHASOR_ANGLES[ph_r])])
    yr_r, in2_r, r2_r, rmse_r = _score_U(U_rs)
    variants["v_unit_reg_bm"] = {"in2_fy2031": in2_r["FY2031"], "in2_yr": in2_r, "r2": r2_r, "rmse_amps": rmse_r, "yr": yr_r}

    # 5. v_continuous_bm (unsnapped continuous rank-2 factor U_bm)
    yr_c, in2_c, r2_c, rmse_c = _score_U(U_bm)
    variants["v_continuous_bm"] = {"in2_fy2031": in2_c["FY2031"], "in2_yr": in2_c, "r2": r2_c, "rmse_amps": rmse_c, "yr": yr_c}

    # 6. v_split_360h (3-season split window)
    U_sp = _fit_burer_monteiro_in2(I_hist[:360], in2_obs[:360], seed_init=144505)
    ph_sp, _ = _round_and_polish_3phase(I_hist[:360], in2_obs[:360], U_sp)
    U_sps = np.column_stack([np.cos(PHASOR_ANGLES[ph_sp]), np.sin(PHASOR_ANGLES[ph_sp])])
    yr_sp, in2_sp, r2_sp, rmse_sp = _score_U(U_sps)
    variants["v_split_360h"] = {"in2_fy2031": in2_sp["FY2031"], "in2_yr": in2_sp, "r2": r2_sp, "rmse_amps": rmse_sp, "yr": yr_sp}

    # Shortcuts
    # hurried: proportional sum(I_m^2) scaling
    c_s2 = float(np.mean(in2_obs) / np.mean(np.sum(I_hist ** 2, axis=1)))
    pred_h = c_s2 * np.sum(I_hist ** 2, axis=1)
    r2_hur = 1.0 - float(np.var(in2_obs - pred_h) / np.var(in2_obs))
    in2_hur = {yr: float(c_s2 * np.mean(np.sum(I_fy[yr] ** 2, axis=1))) for yr in YEARS}
    yr_hur = {yr: r_neut_total * in2_hur[yr] * hrs_yr / 1.0e9 for yr in YEARS}

    # rigorous: diagonal + linear OLS (1 + I_m + I_m^2)
    X_d = np.column_stack([np.ones(T), I_hist, I_hist ** 2])
    bd, _, _, _ = np.linalg.lstsq(X_d, in2_obs, rcond=None)
    r2_diag = 1.0 - float(np.var(in2_obs - X_d @ bd) / np.var(in2_obs))
    in2_diag = {yr: float(np.mean(np.maximum(0.0, np.column_stack([np.ones(I_fy[yr].shape[0]), I_fy[yr], I_fy[yr] ** 2]) @ bd))) for yr in YEARS}
    yr_diag = {yr: r_neut_total * in2_diag[yr] * hrs_yr / 1.0e9 for yr in YEARS}

    # one_fact: full 1,176-feature degree-2 CV Ridge (p=1176 > T=480)
    ii, jj = np.triu_indices(M)
    Xq_h = I_hist[:, ii] * I_hist[:, jj]
    Xtr, ytr = Xq_h[:360], in2_obs[:360]
    Xva, yva = Xq_h[360:], in2_obs[360:]
    best_a, best_mse = 1.0e4, 1.0e30
    for a in np.logspace(2, 9, 15):
        K = Xtr @ Xtr.T + a * np.eye(len(Xtr))
        w = Xtr.T @ np.linalg.solve(K, ytr)
        mse = float(np.mean((yva - Xva @ w) ** 2))
        if mse < best_mse:
            best_mse, best_a = mse, float(a)
    r2_ridge = 1.0 - best_mse / float(np.var(yva))
    w_full = Xq_h.T @ np.linalg.solve(Xq_h @ Xq_h.T + best_a * np.eye(T), in2_obs)
    in2_ridge = {}
    for yr in YEARS:
        Xq_f = I_fy[yr][:, ii] * I_fy[yr][:, jj]
        in2_ridge[yr] = float(np.mean(np.maximum(0.0, Xq_f @ w_full)))
    yr_ridge = {yr: r_neut_total * in2_ridge[yr] * hrs_yr / 1.0e9 for yr in YEARS}

    # Random-start greedy discrete coordinate descent failure check
    rng_cd = np.random.default_rng(144909)
    greedy_r2s = []
    for _ in range(5):
        ph_cd = rng_cd.integers(0, 3, size=M)
        for _pass in range(5):
            chg = False
            for m in range(M):
                cur = int(ph_cd[m]); bc, bl = cur, 1.0e30
                for c in (0, 1, 2):
                    ph_cd[m] = c
                    Uc = np.column_stack([np.cos(PHASOR_ANGLES[ph_cd]), np.sin(PHASOR_ANGLES[ph_cd])])
                    l = float(np.mean((np.sum((I_hist @ Uc) ** 2, axis=1) - in2_obs) ** 2))
                    if l < bl:
                        bl, bc = l, c
                ph_cd[m] = bc
                if bc != cur:
                    chg = True
            if not chg:
                break
        U_cd = np.column_stack([np.cos(PHASOR_ANGLES[ph_cd]), np.sin(PHASOR_ANGLES[ph_cd])])
        in2_cd = np.sum((I_hist @ U_cd) ** 2, axis=1)
        greedy_r2s.append(1.0 - float(np.var(in2_obs - in2_cd) / np.var(in2_obs)))

    # Per-lateral summary table for workbook
    phase_labels = ("Phase_Class_1", "Phase_Class_2", "Phase_Class_3")
    phase_counts = {phase_labels[c]: int(np.sum(ph_g == c)) for c in (0, 1, 2)}
    # Align U_bm angles relative to lateral 0
    th_bm = np.arctan2(U_bm[:, 1], U_bm[:, 0])
    th_rel = np.degrees((th_bm - th_bm[0]) % (2.0 * math.pi))
    lateral_table = []
    for m, lid in enumerate(lateral_ids):
        lateral_table.append({
            "lateral_id": lid,
            "phase_class": phase_labels[int(ph_g[m])],
            "phase_idx": int(ph_g[m]),
            "bm_norm": float(np.linalg.norm(U_bm[m])),
            "bm_rel_deg": float(th_rel[m]),
            "hist_mean_amps": float(np.mean(I_hist[:, m])),
            "fy2028_mean_amps": float(np.mean(I_fy["FY2028"][:, m])),
            "fy2031_mean_amps": float(np.mean(I_fy["FY2031"][:, m])),
            "fy31_minus_hist_amps": float(np.mean(I_fy["FY2031"][:, m]) - np.mean(I_hist[:, m])),
        })

    # Also compute historical predicted vs observed neutral current stats
    in2_hist_pred = np.sum((I_hist @ U_g) ** 2, axis=1)

    return {
        "variants": variants,
        "shortcuts": {
            "hurried": {"in2_fy2031": in2_hur["FY2031"], "in2_yr": in2_hur, "r2": r2_hur, "yr": yr_hur},
            "rigorous": {"in2_fy2031": in2_diag["FY2031"], "in2_yr": in2_diag, "r2": r2_diag, "yr": yr_diag},
            "one_fact": {"in2_fy2031": in2_ridge["FY2031"], "in2_yr": in2_ridge, "r2": r2_ridge, "yr": yr_ridge},
        },
        "diagnostics": {
            "n_laterals": M,
            "n_hist_hours": T,
            "n_quad_dof": M * (M + 1) // 2,
            "phase_counts": phase_counts,
            "r2_bm_3phase": r2_g,
            "rmse_bm_amps": rmse_g,
            "r2_continuous_bm": r2_c,
            "r2_diag_ols": r2_diag,
            "r2_deg2_ridge_val": r2_ridge,
            "r2_proportional": r2_hur,
            "greedy_cd_best_r2": float(max(greedy_r2s)),
            "hist_mean_in2_obs": float(np.mean(in2_obs)),
            "hist_mean_in2_pred": float(np.mean(in2_hist_pred)),
            "all_discrete_variants_identical_partition": bool(
                np.array_equal(ph_g, ph_w) and np.array_equal(ph_g, ph_h) and np.array_equal(ph_g, ph_r) and np.array_equal(ph_g, ph_sp)
            ),
            "lateral_table": lateral_table,
        },
    }


# =============================================================================
# 3. ASSEMBLE FIGURES.JSON AND EFFORT.JSON
# =============================================================================

def _band(val: float, fam_vals: List[float], min_frac: float = 0.035) -> List[float]:
    lo, hi = min(fam_vals + [val]), max(fam_vals + [val])
    hw = max(min_frac * abs(val), 1.30 * max(val - lo, hi - val))
    return [round(val - hw, 6), round(val + hw, 6)]


def run_analysis(
    target_dir: str = TARGET_DIR,
    write_files: bool = True,
    figures_path: str = FIGURES_PATH,
    effort_path: str = EFFORT_PATH,
) -> Tuple[dict, dict]:
    data = load_staged_pack(target_dir)
    params = data["params"]
    manifest = data["manifest"]
    ceiling = params["ulr_ceiling_pct"]

    s1 = run_step1_all(data)
    s2 = run_step2_all(data)
    s3 = run_step3_all(data)

    s1_g = s1["variants"]["golden"]
    s2_g = s2["variants"]["golden"]
    s3_g = s3["variants"]["golden"]

    ulr_g = combine_ulr(s1_g["yr"], s2_g["yr"], s3_g["yr"], params)
    call_g = first_reopener_year(ulr_g, ceiling)

    # 216 Cartesian combinations across all 6 x 6 x 6 defensible variants
    s1_names = ("golden", "v_whittle", "v_mom_r1", "v_mom_r2r1", "v_vanmarcke_nls", "v_per_feeder_ou")
    s2_names = ("golden", "v_huber_ls", "v_clean_seq", "v_nudft_hann", "v_nls_joint", "v_split_first2yr")
    s3_names = ("golden", "v_wirtinger_amp", "v_huber_amp", "v_unit_reg_bm", "v_continuous_bm", "v_split_360h")

    cart_ulrs = []
    cart_flips = 0
    for n1 in s1_names:
        for n2 in s2_names:
            for n3 in s3_names:
                u = combine_ulr(s1["variants"][n1]["yr"], s2["variants"][n2]["yr"], s3["variants"][n3]["yr"], params)
                cart_ulrs.append(u)
                if first_reopener_year(u, ceiling) != call_g:
                    cart_flips += 1

    # Lattice & shortcut routes
    s1_r, s1_h, s1_1 = s1["shortcuts"]["rigorous"], s1["shortcuts"]["hurried"], s1["shortcuts"]["one_fact"]
    s2_r, s2_h, s2_1 = s2["shortcuts"]["rigorous"], s2["shortcuts"]["hurried"], s2["shortcuts"]["one_fact"]
    s3_r, s3_h, s3_1 = s3["shortcuts"]["rigorous"], s3["shortcuts"]["hurried"], s3["shortcuts"]["one_fact"]

    ulr_drop_s1 = combine_ulr(s1_r["yr"], s2_g["yr"], s3_g["yr"], params)
    ulr_drop_s2 = combine_ulr(s1_g["yr"], s2_r["yr"], s3_g["yr"], params)
    ulr_drop_s3 = combine_ulr(s1_g["yr"], s2_g["yr"], s3_r["yr"], params)
    ulr_s1_alone = combine_ulr(s1_g["yr"], s2_r["yr"], s3_r["yr"], params)
    ulr_s2_alone = combine_ulr(s1_r["yr"], s2_g["yr"], s3_r["yr"], params)
    ulr_s3_alone = combine_ulr(s1_r["yr"], s2_r["yr"], s3_g["yr"], params)
    ulr_rigorous = combine_ulr(s1_r["yr"], s2_r["yr"], s3_r["yr"], params)
    ulr_hurried = combine_ulr(s1_h["yr"], s2_h["yr"], s3_h["yr"], params)
    ulr_one_fact = combine_ulr(s1_1["yr"], s2_1["yr"], s3_1["yr"], params)

    # Bands for all 9 graded single-step figures
    b_tau = _band(s1_g["tau_min"], [s1["variants"][k]["tau_min"] for k in s1_names])
    b_ec29 = _band(s1_g["yr"]["FY2029"], [s1["variants"][k]["yr"]["FY2029"] for k in s1_names])
    b_ec31 = _band(s1_g["yr"]["FY2031"], [s1["variants"][k]["yr"]["FY2031"] for k in s1_names])

    b_slew = _band(s2_g["slew_ms"], [s2["variants"][k]["slew_ms"] for k in s2_names])
    b_ed30 = _band(s2_g["yr"]["FY2030"], [s2["variants"][k]["yr"]["FY2030"] for k in s2_names])
    b_ed31 = _band(s2_g["yr"]["FY2031"], [s2["variants"][k]["yr"]["FY2031"] for k in s2_names])

    b_in31 = _band(s3_g["in2_fy2031"], [s3["variants"][k]["in2_fy2031"] for k in s3_names])
    b_en29 = _band(s3_g["yr"]["FY2029"], [s3["variants"][k]["yr"]["FY2029"] for k in s3_names])
    b_en31 = _band(s3_g["yr"]["FY2031"], [s3["variants"][k]["yr"]["FY2031"] for k in s3_names])

    staged_counts = {k: int(v["staged_rows"]) for k, v in manifest["streams"].items()}
    raw_counts = {k: int(v["raw_rows"]) for k, v in manifest["streams"].items()}

    r2_table = {
        "tau_ou_min": round(s1_g["tau_min"], 2),
        "econd_fy2029_gwh": round(s1_g["yr"]["FY2029"], 2),
        "econd_fy2031_gwh": round(s1_g["yr"]["FY2031"], 2),
    }
    r3_table = {
        "slew_ms_a2hr2": round(s2_g["slew_ms"], 1),
        "eeddy_fy2030_gwh": round(s2_g["yr"]["FY2030"], 2),
        "eeddy_fy2031_gwh": round(s2_g["yr"]["FY2031"], 2),
    }
    r4_table = {
        "mean_in2_fy2031_a2": round(s3_g["in2_fy2031"], 0),
        "eneutral_fy2029_gwh": round(s3_g["yr"]["FY2029"], 2),
        "eneutral_fy2031_gwh": round(s3_g["yr"]["FY2031"], 2),
    }

    tot_loss_gwh = {
        yr: s1_g["yr"][yr] + s2_g["yr"][yr] + s3_g["yr"][yr] + params["e_core_fixed_gwh"]
        for yr in YEARS
    }
    injected_gwh = {yr: params["billed_sales_gwh"][yr] + tot_loss_gwh[yr] for yr in YEARS}

    figures = {
        "task": "ag_task14",
        "organisation": "Torrens Valley Energy Co-operative Ltd",
        "as_of": "2028-02-14",
        "decision_call": call_g,
        "ulr_ceiling_pct": ceiling,
        "e_core_fixed_gwh": params["e_core_fixed_gwh"],
        "R1_staged_counts": staged_counts,
        "R2_step1_table": r2_table,
        "R3_step2_table": r3_table,
        "R4_step3_table": r4_table,
        "R5_trigger_year": call_g,
        "ulr_pct": {yr: round(ulr_g[yr], 2) for yr in YEARS},
        "ulr_pct_exact": {yr: ulr_g[yr] for yr in YEARS},
        "ulr_margin_fy2028_pp": round(ulr_g["FY2028"] - ceiling, 2),
        "ulr_margin_fy2029_pp": round(ulr_g["FY2029"] - ceiling, 2),
        "injected_energy_gwh": {yr: round(injected_gwh[yr], 2) for yr in YEARS},
        "total_unrecovered_loss_gwh": {yr: round(tot_loss_gwh[yr], 2) for yr in YEARS},
        "outlook": {
            "billed_sales_gwh": params["billed_sales_gwh"],
            "l_scale": params["l_scale"],
            "kappa": params["kappa"],
            "gamma": params["gamma"],
            "n_feeders": params["n_feeders"],
            "c_eddy": params["c_eddy"],
            "n_zones": params["n_zones"],
            "r_neutral_zone_ohm": params["r_neutral_zone_ohm"],
            "r_neutral_total_ohm": params["r_neutral_total_ohm"],
            "forecast_hours": params["forecast_hours"],
            "hours_per_year": params["hours_per_year"],
        },
        "etl": {
            "raw_counts": raw_counts,
            "staged_counts": staged_counts,
            "streams": manifest["streams"],
            "validation_passed": manifest["validation_passed"],
            "clock_realignment_stats": manifest["clock_realignment_stats"],
            "unit_conversions": manifest["unit_conversions"],
            "quarantine_summary": manifest["quarantine_summary"],
        },
        "step1": {
            "tau_ou_min": s1_g["tau_min"],
            "tau_ou_hr": round(s1_g["tau_min"] / 60.0, 4),
            "tau_ou_sec": int(round(s1_g["tau_min"] * 60.0)),
            "u_ratio": s1_g["u"],
            "gamma_vanmarcke": s1_g["gamma"],
            "attenuation_loss_pct": round((1.0 - s1_g["gamma"]) * 100.0, 1),
            "econd_gwh": s1_g["yr"],
            "bands": {
                "tau_ou_min": [round(b_tau[0], 2), round(b_tau[1], 2)],
                "fy2029_gwh": [round(b_ec29[0], 2), round(b_ec29[1], 2)],
                "fy2031_gwh": [round(b_ec31[0], 2), round(b_ec31[1], 2)],
            },
            "variants": {k: {"tau_min": v["tau_min"], "gamma": v["gamma"], "yr": v["yr"]} for k, v in s1["variants"].items()},
            "shortcuts": s1["shortcuts"],
            "diagnostics": s1["diagnostics"],
        },
        "step2": {
            "slew_ms_a2hr2": s2_g["slew_ms"],
            "scan_fmax_cyc_hr": 3.5,
            "freqs_cyc_hr": s2_g["freqs"],
            "amps_a": s2_g["amps"],
            "eeddy_gwh": s2_g["yr"],
            "bands": {
                "slew_ms_a2hr2": [round(b_slew[0], 0), round(b_slew[1], 0)],
                "fy2030_gwh": [round(b_ed30[0], 2), round(b_ed30[1], 2)],
                "fy2031_gwh": [round(b_ed31[0], 2), round(b_ed31[1], 2)],
            },
            "variants": {k: {"slew_ms": v["slew_ms"], "yr": v["yr"]} for k, v in s2["variants"].items()},
            "shortcuts": s2["shortcuts"],
            "diagnostics": s2["diagnostics"],
        },
        "step3": {
            "bm_seed": 144101,
            "mean_in2_yr_a2": s3_g["in2_yr"],
            "mean_in2_fy2031_a2": s3_g["in2_fy2031"],
            "r2": s3_g["r2"],
            "rmse_amps": s3_g["rmse_amps"],
            "eneutral_gwh": s3_g["yr"],
            "bands": {
                "mean_in2_fy2031_a2": [round(b_in31[0], 0), round(b_in31[1], 0)],
                "fy2029_gwh": [round(b_en29[0], 2), round(b_en29[1], 2)],
                "fy2031_gwh": [round(b_en31[0], 2), round(b_en31[1], 2)],
            },
            "variants": {k: {"in2_fy2031": v["in2_fy2031"], "r2": v["r2"], "yr": v["yr"]} for k, v in s3["variants"].items()},
            "shortcuts": s3["shortcuts"],
            "diagnostics": s3["diagnostics"],
        },
        "routes": {
            "cartesian_count": len(cart_ulrs),
            "cartesian_flips": cart_flips,
            "cartesian_ulr_min": {yr: round(min(u[yr] for u in cart_ulrs), 3) for yr in YEARS},
            "cartesian_ulr_max": {yr: round(max(u[yr] for u in cart_ulrs), 3) for yr in YEARS},
            "drop_s1": {"ulr": ulr_drop_s1, "call": first_reopener_year(ulr_drop_s1, ceiling)},
            "drop_s2": {"ulr": ulr_drop_s2, "call": first_reopener_year(ulr_drop_s2, ceiling)},
            "drop_s3": {"ulr": ulr_drop_s3, "call": first_reopener_year(ulr_drop_s3, ceiling)},
            "s1_alone": {"ulr": ulr_s1_alone, "call": first_reopener_year(ulr_s1_alone, ceiling)},
            "s2_alone": {"ulr": ulr_s2_alone, "call": first_reopener_year(ulr_s2_alone, ceiling)},
            "s3_alone": {"ulr": ulr_s3_alone, "call": first_reopener_year(ulr_s3_alone, ceiling)},
            "rigorous_standard": {"ulr": ulr_rigorous, "call": first_reopener_year(ulr_rigorous, ceiling)},
            "hurried_quick": {"ulr": ulr_hurried, "call": first_reopener_year(ulr_hurried, ceiling)},
            "one_fact_partial": {"ulr": ulr_one_fact, "call": first_reopener_year(ulr_one_fact, ceiling)},
        },
    }

    # Perturbations across defensible spreads for forcing check on FY2029 ULR
    ec29_lo = min(s1["variants"][k]["yr"]["FY2029"] for k in s1_names)
    ec29_hi = max(s1["variants"][k]["yr"]["FY2029"] for k in s1_names)
    ed29_lo = min(s2["variants"][k]["yr"]["FY2029"] for k in s2_names)
    ed29_hi = max(s2["variants"][k]["yr"]["FY2029"] for k in s2_names)
    en29_lo = min(s3["variants"][k]["yr"]["FY2029"] for k in s3_names)
    en29_hi = max(s3["variants"][k]["yr"]["FY2029"] for k in s3_names)

    def _scale_yr(d: Dict[str, float], f: float) -> Dict[str, float]:
        return {yr: d[yr] * f for yr in YEARS}

    p_s1_dn = combine_ulr(_scale_yr(s1_g["yr"], ec29_lo / s1_g["yr"]["FY2029"]), s2_g["yr"], s3_g["yr"], params)
    p_s1_up = combine_ulr(_scale_yr(s1_g["yr"], ec29_hi / s1_g["yr"]["FY2029"]), s2_g["yr"], s3_g["yr"], params)
    p_s2_dn = combine_ulr(s1_g["yr"], _scale_yr(s2_g["yr"], ed29_lo / s2_g["yr"]["FY2029"]), s3_g["yr"], params)
    p_s2_up = combine_ulr(s1_g["yr"], _scale_yr(s2_g["yr"], ed29_hi / s2_g["yr"]["FY2029"]), s3_g["yr"], params)
    p_s3_dn = combine_ulr(s1_g["yr"], s2_g["yr"], _scale_yr(s3_g["yr"], en29_lo / s3_g["yr"]["FY2029"]), params)
    p_s3_up = combine_ulr(s1_g["yr"], s2_g["yr"], _scale_yr(s3_g["yr"], en29_hi / s3_g["yr"]["FY2029"]), params)

    effort = {
        "rubric": "v6",
        "steps": {
            "S1": {"title": "MV feeder conductor Joule heating loss (FY2028-FY2031)", "hard": True, "share": 25.0},
            "S2": {"title": "Frequency-dependent harmonic eddy-current loss (FY2028-FY2031)", "hard": True, "share": 25.0},
            "S3": {"title": "Three-phase neutral-return conductor loss (FY2028-FY2031)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed telemetry spine",
                "graded_as": "Instruction following",
                "figure": "R1_staged_counts",
                "depends": [],
                "golden": staged_counts,
                "passes": {
                    "quick": raw_counts,
                    "careful": staged_counts,
                    "thorough": staged_counts,
                },
            },
            {
                "id": "R2",
                "name": "MV feeder Vanmarcke OU conductor loss",
                "graded_as": "Step 1 result",
                "step": "S1",
                "figure": "R2_step1_table",
                "depends": ["R1"],
                "precedent": ["L08"],
                "golden": r2_table,
                "bands": {
                    "tau_ou_min": b_tau,
                    "econd_fy2029_gwh": b_ec29,
                    "econd_fy2031_gwh": b_ec31,
                },
                "passes": {
                    "quick": {"tau_ou_min": 60.0, "econd_fy2029_gwh": round(s1_h["yr"]["FY2029"], 2), "econd_fy2031_gwh": round(s1_h["yr"]["FY2031"], 2)},
                    "careful": {"tau_ou_min": 15.0, "econd_fy2029_gwh": round(s1_r["yr"]["FY2029"], 2), "econd_fy2031_gwh": round(s1_r["yr"]["FY2031"], 2)},
                    "thorough": r2_table,
                },
            },
            {
                "id": "R3",
                "name": "Irregular SCADA sub-Nyquist eddy loss",
                "graded_as": "Step 2 result",
                "step": "S2",
                "figure": "R3_step2_table",
                "depends": ["R1"],
                "precedent": ["L151"],
                "golden": r3_table,
                "bands": {
                    "slew_ms_a2hr2": b_slew,
                    "eeddy_fy2030_gwh": b_ed30,
                    "eeddy_fy2031_gwh": b_ed31,
                },
                "passes": {
                    "quick": {"slew_ms_a2hr2": round(s2_h["slew_ms"], 1), "eeddy_fy2030_gwh": round(s2_h["yr"]["FY2030"], 2), "eeddy_fy2031_gwh": round(s2_h["yr"]["FY2031"], 2)},
                    "careful": {"slew_ms_a2hr2": round(s2_r["slew_ms"], 1), "eeddy_fy2030_gwh": round(s2_r["yr"]["FY2030"], 2), "eeddy_fy2031_gwh": round(s2_r["yr"]["FY2031"], 2)},
                    "thorough": r3_table,
                },
            },
            {
                "id": "R4",
                "name": "Blind 3-phase phasor neutral-return loss",
                "graded_as": "Step 3 result",
                "step": "S3",
                "figure": "R4_step3_table",
                "depends": ["R1"],
                "precedent": ["L28"],
                "golden": r4_table,
                "bands": {
                    "mean_in2_fy2031_a2": b_in31,
                    "eneutral_fy2029_gwh": b_en29,
                    "eneutral_fy2031_gwh": b_en31,
                },
                "passes": {
                    "quick": {"mean_in2_fy2031_a2": round(s3_h["in2_fy2031"], 0), "eneutral_fy2029_gwh": round(s3_h["yr"]["FY2029"], 2), "eneutral_fy2031_gwh": round(s3_h["yr"]["FY2031"], 2)},
                    "careful": {"mean_in2_fy2031_a2": round(s3_r["in2_fy2031"], 0), "eneutral_fy2029_gwh": round(s3_r["yr"]["FY2029"], 2), "eneutral_fy2031_gwh": round(s3_r["yr"]["FY2031"], 2)},
                    "thorough": r4_table,
                },
            },
            {
                "id": "R5",
                "name": "Statutory ULR reopener trigger year",
                "graded_as": "Recommendation",
                "figure": "R5_trigger_year",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L11"],
                "golden": call_g,
                "passes": {
                    "quick": first_reopener_year(ulr_hurried, ceiling),
                    "careful": first_reopener_year(ulr_rigorous, ceiling),
                    "thorough": call_g,
                },
            },
        ],
        "hints": [
            {"sentence": "15-minute SCADA integrating-meter block averages attenuate instantaneous Ornstein-Uhlenbeck current variance by the Vanmarcke factor gamma(Delta/tau)", "rescues": ["R2"]},
            {"sentence": "Irregular SCADA current polls contain narrowband oscillations above 0.50 cyc/hr requiring Lomb-Scargle unfolding", "rescues": ["R3"]},
            {"sentence": "Unlabelled 48-lateral currents combine as 120-degree complex phasors into substation neutral-CT I_N^2 requiring continuous rank-2 matrix sensing", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "Golden (Vanmarcke OU MLE + Lomb-Scargle + Rank-2 3-Phase Sensing)", "answer": call_g, "golden": True},
            {"name": "Drop S1 (Direct 15-min interval squaring)", "answer": first_reopener_year(ulr_drop_s1, ceiling)},
            {"name": "Drop S2 (Cubic spline eddy derivative)", "answer": first_reopener_year(ulr_drop_s2, ceiling)},
            {"name": "Drop S3 (Diagonal I_m + I_m^2 OLS)", "answer": first_reopener_year(ulr_drop_s3, ceiling)},
            {"name": "Rigorous standard (all three standard shortcuts)", "answer": first_reopener_year(ulr_rigorous, ceiling)},
        ],
        "factorial": {
            "profile": "each",
            "golden_answer": call_g,
            "reflex_route": {"answer": first_reopener_year(ulr_rigorous, ceiling)},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Continuous-time Vanmarcke OU boxcar deconvolution of 15-min integrating meters",
                    "kind": "stump",
                    "step": "S1",
                    "precedent": ["L08"],
                    "dropped": {"answer": first_reopener_year(ulr_drop_s1, ceiling), "results_moved": ["R2"]},
                    "alone": {"answer": first_reopener_year(ulr_s1_alone, ceiling), "results_rescued": ["R2"]},
                },
                {
                    "id": "J2",
                    "name": "Sub-Nyquist non-uniform Lomb-Scargle slew-rate unfolding",
                    "kind": "stump",
                    "step": "S2",
                    "precedent": ["L151"],
                    "dropped": {"answer": first_reopener_year(ulr_drop_s2, ceiling), "results_moved": ["R3"]},
                    "alone": {"answer": first_reopener_year(ulr_s2_alone, ceiling), "results_rescued": ["R3"]},
                },
                {
                    "id": "J3",
                    "name": "Blind rank-2 complex 3-phase phasor matrix sensing from scalar neutral CT",
                    "kind": "stump",
                    "step": "S3",
                    "precedent": ["L28"],
                    "dropped": {"answer": first_reopener_year(ulr_drop_s3, ceiling), "results_moved": ["R4"]},
                    "alone": {"answer": first_reopener_year(ulr_s3_alone, ceiling), "results_rescued": ["R4"]},
                },
            ],
        },
        "forcing": {
            "kind": "numeric",
            "line": ceiling,
            "golden_side": "above",
            "golden_family": [
                {"name": "Golden (OU ARMA(1,1) MLE + LS-OLS + BM 3-Phase)", "value": round(ulr_g["FY2029"], 4)},
                {"name": "Whittle OU + Huber LS + Amplitude Wirtinger", "value": round(combine_ulr(s1["variants"]["v_whittle"]["yr"], s2["variants"]["v_huber_ls"]["yr"], s3["variants"]["v_wirtinger_amp"]["yr"], params)["FY2029"], 4)},
                {"name": "Lag-1 MoM OU + CLEAN + Huber Amplitude", "value": round(combine_ulr(s1["variants"]["v_mom_r1"]["yr"], s2["variants"]["v_clean_seq"]["yr"], s3["variants"]["v_huber_amp"]["yr"], params)["FY2029"], 4)},
                {"name": "Lag-2/Lag-1 OU + Hann NUDFT + Unit-Reg BM", "value": round(combine_ulr(s1["variants"]["v_mom_r2r1"]["yr"], s2["variants"]["v_nudft_hann"]["yr"], s3["variants"]["v_unit_reg_bm"]["yr"], params)["FY2029"], 4)},
                {"name": "Multi-Scale Vanmarcke NLS + Joint NLS + Continuous BM", "value": round(combine_ulr(s1["variants"]["v_vanmarcke_nls"]["yr"], s2["variants"]["v_nls_joint"]["yr"], s3["variants"]["v_continuous_bm"]["yr"], params)["FY2029"], 4)},
                {"name": "Per-Feeder OU + 2-yr LS + 360h Split BM", "value": round(combine_ulr(s1["variants"]["v_per_feeder_ou"]["yr"], s2["variants"]["v_split_first2yr"]["yr"], s3["variants"]["v_split_360h"]["yr"], params)["FY2029"], 4)},
            ],
            "shortcuts": [
                {"name": "Drop S1 (Direct 15-min interval squaring)", "value": round(ulr_drop_s1["FY2029"], 4)},
                {"name": "Drop S2 (30-min cubic-spline eddy derivative)", "value": round(ulr_drop_s2["FY2029"], 4)},
                {"name": "Drop S3 (Diagonal I_m + I_m^2 OLS)", "value": round(ulr_drop_s3["FY2029"], 4)},
                {"name": "Rigorous standard (all three shortcuts)", "value": round(ulr_rigorous["FY2029"], 4)},
                {"name": "Hurried quick (60m rollup + 1-hr FFT + proportional sum I^2)", "value": round(ulr_hurried["FY2029"], 4)},
                {"name": "One-fact partial (15m/30m linear + short-gap FD + deg-2 CV Ridge)", "value": round(ulr_one_fact["FY2029"], 4)},
            ],
            "perturbations": [
                {"input": "Step 1 Vanmarcke OU lower variant bound", "value": round(p_s1_dn["FY2029"], 4)},
                {"input": "Step 1 Vanmarcke OU upper variant bound", "value": round(p_s1_up["FY2029"], 4)},
                {"input": "Step 2 slew rate lower variant bound", "value": round(p_s2_dn["FY2029"], 4)},
                {"input": "Step 2 slew rate upper variant bound", "value": round(p_s2_up["FY2029"], 4)},
                {"input": "Step 3 neutral-return lower variant bound", "value": round(p_s3_dn["FY2029"], 4)},
                {"input": "Step 3 neutral-return upper variant bound", "value": round(p_s3_up["FY2029"], 4)},
            ],
        },
    }

    if write_files:
        os.makedirs(os.path.dirname(figures_path), exist_ok=True)
        with open(figures_path, "w", encoding="utf-8") as fh:
            json.dump(figures, fh, indent=2)
            fh.write("\n")
        os.makedirs(os.path.dirname(effort_path), exist_ok=True)
        with open(effort_path, "w", encoding="utf-8") as fh:
            json.dump(effort, fh, indent=2)
            fh.write("\n")

    return figures, effort


if __name__ == "__main__":
    figs, eff = run_analysis(TARGET_DIR, write_files=True)
    print(f"=== ag_task14 v4 CUT-PACK ANALYSIS: Call={figs['decision_call']} | Flips={figs['routes']['cartesian_flips']}/{figs['routes']['cartesian_count']} ===")
    for yr in YEARS:
        print(
            f"  {yr}: ULR={figs['ulr_pct'][yr]:5.2f}% | "
            f"E_cond={figs['step1']['econd_gwh'][yr]:6.2f} "
            f"E_eddy={figs['step2']['eeddy_gwh'][yr]:6.2f} "
            f"E_neut={figs['step3']['eneutral_gwh'][yr]:6.2f} "
            f"| dropS1={figs['routes']['drop_s1']['ulr'][yr]:5.2f}% "
            f"dropS2={figs['routes']['drop_s2']['ulr'][yr]:5.2f}% "
            f"dropS3={figs['routes']['drop_s3']['ulr'][yr]:5.2f}%"
        )
    print(f"  Step 1: tau={figs['step1']['tau_ou_min']:.3f}m gamma={figs['step1']['gamma_vanmarcke']:.4f} 2dLL_AR1={figs['step1']['diagnostics']['whittle_2delta_ll_vs_ar1']:.1f} 2dLL_M32={figs['step1']['diagnostics']['whittle_2delta_ll_vs_matern32']:.1f}")
    print(f"  Step 2: slew={figs['step2']['slew_ms_a2hr2']:.1f} band={figs['step2']['bands']['slew_ms_a2hr2']} R2={figs['step2']['diagnostics']['r2_unaliased_4modes']:.4f}")
    print(f"  Step 3: IN2_31={figs['step3']['mean_in2_fy2031_a2']:.1f} R2_bm={figs['step3']['r2']:.4f} vs R2_diag={figs['step3']['diagnostics']['r2_diag_ols']:.4f} R2_ridge={figs['step3']['diagnostics']['r2_deg2_ridge_val']:.4f}")
