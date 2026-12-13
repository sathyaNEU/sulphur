#!/usr/bin/env python3
"""
ag_task14 v3 -- Cut-Pack Empirical Analysis Engine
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
from scipy.optimize import minimize, minimize_scalar
from scipy.signal import lombscargle

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
FIGURES_PATH = os.path.join(GEN_DIR, "figures.json")
EFFORT_PATH = os.path.join(GEN_DIR, "effort.json")

YEARS = ("FY2028", "FY2029", "FY2030", "FY2031")
T_HIST_HRS = 26280.0
N_INT_PER_DAY = 288
INTS_PER_YEAR = 105120.0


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

    ws1 = wb["Fiscal_Sales_and_Cascades"]
    gross_sales = {}
    core_fixed = None
    ulr_ceiling = None
    l_scale = {}
    phi = {}
    for row in ws1.iter_rows(min_row=5, max_row=8, values_only=True):
        yr = str(row[0]).strip()
        gross_sales[yr] = float(row[1])
        core_fixed = float(row[2])
        ulr_ceiling = float(row[3])
        l_scale[yr] = float(row[4])
        phi[yr] = float(row[5])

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

    ws3 = wb["BESS_Fleet_Parameters"]
    n_racks = {}
    i_rms = {}
    r0_mohm = None
    profile_days = {}
    for row in ws3.iter_rows(min_row=4, max_row=7, values_only=True):
        yr = str(row[0]).strip()
        n_racks[yr] = float(row[1])
        i_rms[yr] = float(row[2])
        r0_mohm = float(row[3])
        profile_days[yr] = float(row[4])

    ws4 = wb["Feeder_Asset_Register"]
    feeders = []
    for row in ws4.iter_rows(min_row=2, values_only=True):
        if row[0]:
            feeders.append(str(row[0]).strip())

    return {
        "gross_sales_gwh": gross_sales,
        "e_core_fixed_gwh": core_fixed,
        "ulr_ceiling_pct": ulr_ceiling,
        "l_scale": l_scale,
        "phi": phi,
        "n_feeders": n_feeders,
        "c_eddy": c_eddy,
        "gamma": gamma,
        "hours_per_year": hrs_yr,
        "n_racks_fy": n_racks,
        "i_rms_fy": i_rms,
        "r0_mohm": r0_mohm,
        "profile_days_fy": profile_days,
        "feeders": feeders,
    }


def load_staged_pack(target_dir: str) -> dict:
    """Run shipped ETL into a clean temp folder and parse all 5 staged CSVs plus outlook workbook."""
    etl = load_shipped_etl(target_dir)
    params = load_outlook_parameters(target_dir)
    tmp_dir = tempfile.mkdtemp(prefix="tvec_stage_")
    try:
        manifest = etl.run_staging(target_dir, tmp_dir)

        # 1. MV fault events grouped by feeder in canonical order
        faults_by_fdr: Dict[str, List[float]] = {fid: [] for fid in params["feeders"]}
        fault_energies: List[float] = []
        with open(os.path.join(tmp_dir, "staged_mv_fault_events.csv"), encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                fid = row["feeder_id"]
                faults_by_fdr.setdefault(fid, []).append(float(row["event_hour_since_2025"]))
                fault_energies.append(float(row["fault_energy_mwh"]))
        feeder_events = [np.sort(np.array(faults_by_fdr[fid], dtype=float)) for fid in params["feeders"]]
        fault_mwh = np.array(fault_energies, dtype=float)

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

        # 3a. Historical 5-minute NEM BESS SoC telemetry (48 racks)
        soc_by_rack: Dict[str, List[Tuple[int, float]]] = {}
        with open(os.path.join(tmp_dir, "staged_bess_soc_telemetry.csv"), encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                soc_by_rack.setdefault(row["rack_id"], []).append((int(row["interval_idx"]), float(row["soc_frac"])))
        rack_ids = sorted(soc_by_rack.keys())
        rack_socs = []
        for rid in rack_ids:
            pts = sorted(soc_by_rack[rid], key=lambda x: x[0])
            rack_socs.append(np.array([v for _, v in pts], dtype=float))

        # 3b. Historical annual EIS tests (48 racks x 3 years)
        eis_by_rack: Dict[str, Dict[int, float]] = {rid: {} for rid in rack_ids}
        with open(os.path.join(tmp_dir, "staged_bess_eis_tests.csv"), encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                eis_by_rack[row["rack_id"]][int(row["test_year"])] = float(row["delta_r_mohm"])
        rack_dr = np.array([[eis_by_rack[rid][2025], eis_by_rack[rid][2026], eis_by_rack[rid][2027]] for rid in rack_ids], dtype=float)

        # 3c. Filed FY2028-FY2031 5-minute NEM fleet dispatch profiles
        fy_by_yr: Dict[str, List[Tuple[int, float]]] = {yr: [] for yr in YEARS}
        with open(os.path.join(tmp_dir, "staged_bess_fy_dispatch.csv"), encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                fy_by_yr[row["fiscal_year"]].append((int(row["interval_idx"]), float(row["fleet_soc_frac"])))
        fy_socs = {}
        for yr in YEARS:
            pts = sorted(fy_by_yr[yr], key=lambda x: x[0])
            fy_socs[yr] = np.array([v for _, v in pts], dtype=float)

        return {
            "params": params,
            "manifest": manifest,
            "s1": {"feeder_events": feeder_events, "fault_mwh": fault_mwh, "feeder_ids": params["feeders"]},
            "s2": {"t_polls": t_polls, "i_obs": i_obs},
            "s3": {"rack_ids": rack_ids, "rack_socs": rack_socs, "rack_dr": rack_dr, "fy_socs": fy_socs},
        }
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


# =============================================================================
# 2. PHYSICAL ESTIMATORS (STEPS 1, 2, 3) + VARIANTS + SHORTCUTS
# =============================================================================

def combine_ulr(s1_yr: Dict[str, float], s2_yr: Dict[str, float], s3_yr: Dict[str, float], params: dict) -> Dict[str, float]:
    out = {}
    for yr in YEARS:
        num = s1_yr[yr] + s2_yr[yr] + s3_yr[yr] + params["e_core_fixed_gwh"]
        den = params["gross_sales_gwh"][yr] - s1_yr[yr]
        out[yr] = 100.0 * num / den
    return out


def first_reopener_year(ulr: Dict[str, float], ceiling: float = 8.50) -> str:
    for yr in YEARS:
        if ulr[yr] >= ceiling:
            return yr
    return "NO_REOPENER"


# --- STEP 1: Hawkes Branching Process ---

def _hawkes_exp_nll(p: np.ndarray, events_list: List[np.ndarray], T: float, l2_om: float = 0.0) -> float:
    mu = math.exp(p[0])
    eta = 1.0 / (1.0 + math.exp(-p[1])) * 0.96
    omega = math.exp(p[2])
    nll = 0.0
    for ev in events_list:
        n = len(ev)
        if n == 0:
            nll += mu * T
            continue
        dt = np.diff(ev)
        dec = np.exp(-omega * dt)
        A = np.zeros(n, dtype=float)
        acc = 0.0
        for i in range(1, n):
            acc = dec[i - 1] * (1.0 + acc)
            A[i] = acc
        lam = mu + eta * omega * A
        ll_ev = float(np.sum(np.log(np.maximum(lam, 1e-15))))
        comp = mu * T + eta * float(np.sum(1.0 - np.exp(-omega * (T - ev))))
        nll += comp - ll_ev
    if l2_om > 0.0:
        nll += l2_om * ((p[2] - math.log(0.45)) ** 2)
    return nll


def run_step1_all(data: dict) -> dict:
    evs = data["s1"]["feeder_events"]
    mwh_fault = float(np.mean(data["s1"]["fault_mwh"]))
    params = data["params"]
    n_fdr = params["n_feeders"]
    hrs_yr = params["hours_per_year"]
    total_n = sum(len(e) for e in evs)
    lam_emp = total_n / (n_fdr * T_HIST_HRS)

    def _score_hawkes(mu0: float, eta: float) -> Dict[str, float]:
        return {
            yr: (n_fdr * mu0 * hrs_yr * params["l_scale"][yr] / max(1.0 - eta * params["phi"][yr], 0.04)) * mwh_fault / 1000.0
            for yr in YEARS
        }

    # Weekly 168-hr Fano factor & Poisson vs Hawkes LRT (internal archive referee)
    n_bins = int(T_HIST_HRS // 168.0)
    bcs = []
    for ev in evs:
        idx = np.floor(ev / 168.0).astype(int)
        idx = idx[(idx >= 0) & (idx < n_bins)]
        bcs.append(np.bincount(idx, minlength=n_bins))
    bc_all = np.concatenate(bcs)
    fano_168 = float(np.var(bc_all, ddof=1) / max(np.mean(bc_all), 1e-9))

    # Poisson null NLL
    nll_pois = n_fdr * lam_emp * T_HIST_HRS - total_n * math.log(max(lam_emp, 1e-15))

    # Golden: Exponential Hawkes MLE
    res_g = minimize(_hawkes_exp_nll, [math.log(0.009), 0.5, math.log(0.45)], args=(evs, T_HIST_HRS, 0.0), method="BFGS")
    mu_g = math.exp(res_g.x[0])
    eta_g = 1.0 / (1.0 + math.exp(-res_g.x[1])) * 0.96
    om_g = math.exp(res_g.x[2])
    lrt_stat = float(2.0 * (nll_pois - res_g.fun))

    variants = {}
    variants["golden"] = {"mu0": mu_g, "eta": eta_g, "omega": om_g, "yr": _score_hawkes(mu_g, eta_g)}

    # v_double_exp (unconstrained global 2-exp Hawkes MLE)
    def nll_2exp(p):
        mu = math.exp(p[0])
        eta_tot = 1.0 / (1.0 + math.exp(-p[1])) * 0.96
        w_split = 1.0 / (1.0 + math.exp(-p[2]))
        e1 = eta_tot * w_split
        e2 = eta_tot * (1.0 - w_split)
        w1, w2 = math.exp(p[3]), math.exp(p[4])
        nll = 0.0
        for ev in evs:
            n = len(ev)
            dt = np.diff(ev)
            d1, d2 = np.exp(-w1 * dt), np.exp(-w2 * dt)
            A1 = np.zeros(n); A2 = np.zeros(n)
            a1 = a2 = 0.0
            for i in range(1, n):
                a1 = d1[i - 1] * (1.0 + a1)
                a2 = d2[i - 1] * (1.0 + a2)
                A1[i] = a1; A2[i] = a2
            lam = mu + e1 * w1 * A1 + e2 * w2 * A2
            nll += mu * T_HIST_HRS + e1 * float(np.sum(1.0 - np.exp(-w1 * (T_HIST_HRS - ev)))) + e2 * float(np.sum(1.0 - np.exp(-w2 * (T_HIST_HRS - ev)))) - float(np.sum(np.log(np.maximum(lam, 1e-15))))
        return nll
    bnds = [
        (-12.0, 2.0),
        (-8.0, 8.0),
        (-8.0, 8.0),
        (math.log(0.05), math.log(20.0)),
        (math.log(0.05), math.log(20.0)),
    ]
    best_r2 = None
    for st in (
        [math.log(mu_g), 0.5, -2.0, math.log(0.08), math.log(0.50)],
        [math.log(mu_g), 0.5, 0.0, math.log(0.25), math.log(0.75)],
    ):
        cand = minimize(nll_2exp, st, method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-12, "gtol": 1e-8})
        if best_r2 is None or cand.fun < best_r2.fun:
            best_r2 = cand
    mu_2 = math.exp(best_r2.x[0])
    eta_2 = 1.0 / (1.0 + math.exp(-best_r2.x[1])) * 0.96
    variants["v_double_exp"] = {"mu0": mu_2, "eta": eta_2, "yr": _score_hawkes(mu_2, eta_2)}

    # v_em_branching (Veen-Schoenberg EM)
    mu_e, eta_e, om_e = 0.010, 0.50, om_g
    for _ in range(35):
        tot_imm = 0.0; tot_off = 0.0
        for ev in evs:
            n = len(ev)
            dt = np.diff(ev)
            dec = np.exp(-om_e * dt)
            A = np.zeros(n)
            acc = 0.0
            for i in range(1, n):
                acc = dec[i - 1] * (1.0 + acc)
                A[i] = acc
            lam = mu_e + eta_e * om_e * A
            p_imm = mu_e / np.maximum(lam, 1e-15)
            tot_imm += float(np.sum(p_imm))
            tot_off += float(np.sum(1.0 - p_imm))
        mu_e = tot_imm / (n_fdr * T_HIST_HRS)
        eta_e = tot_off / max(total_n, 1)
    variants["v_em_branching"] = {"mu0": mu_e, "eta": eta_e, "yr": _score_hawkes(mu_e, eta_e)}

    # v_feeder_fe
    n_f = np.array([len(e) for e in evs], dtype=float)
    def nll_fe(p):
        eta = 1.0 / (1.0 + math.exp(-p[0])) * 0.96
        omega = math.exp(p[1])
        nll = 0.0
        for idx_f, ev in enumerate(evs):
            mu_f = max(1e-6, (n_f[idx_f] / T_HIST_HRS) * (1.0 - eta))
            n = len(ev)
            dt = np.diff(ev)
            dec = np.exp(-omega * dt)
            A = np.zeros(n)
            acc = 0.0
            for i in range(1, n):
                acc = dec[i - 1] * (1.0 + acc)
                A[i] = acc
            lam = mu_f + eta * omega * A
            nll += mu_f * T_HIST_HRS + eta * float(np.sum(1.0 - np.exp(-omega * (T_HIST_HRS - ev)))) - float(np.sum(np.log(np.maximum(lam, 1e-15))))
        return nll
    rfe = minimize(nll_fe, [0.5, math.log(om_g)], method="BFGS")
    eta_fe = 1.0 / (1.0 + math.exp(-rfe.x[0])) * 0.96
    mu_fe = lam_emp * (1.0 - eta_fe)
    variants["v_feeder_fe"] = {"mu0": mu_fe, "eta": eta_fe, "yr": _score_hawkes(mu_fe, eta_fe)}

    # v_map_l2
    rmap = minimize(_hawkes_exp_nll, [math.log(mu_g), 0.5, math.log(om_g)], args=(evs, T_HIST_HRS, 2.0), method="BFGS")
    mu_m = math.exp(rmap.x[0])
    eta_m = 1.0 / (1.0 + math.exp(-rmap.x[1])) * 0.96
    variants["v_map_l2"] = {"mu0": mu_m, "eta": eta_m, "yr": _score_hawkes(mu_m, eta_m)}

    # v_exact_stat_constraint
    def nll_stat(p):
        eta = 1.0 / (1.0 + math.exp(-p[0])) * 0.96
        mu = lam_emp * (1.0 - eta)
        return _hawkes_exp_nll(np.array([math.log(max(mu, 1e-9)), p[0], p[1]]), evs, T_HIST_HRS, 0.0)
    rst = minimize(nll_stat, [0.5, math.log(om_g)], method="BFGS")
    eta_st = 1.0 / (1.0 + math.exp(-rst.x[0])) * 0.96
    mu_st = lam_emp * (1.0 - eta_st)
    variants["v_exact_stat_constraint"] = {"mu0": mu_st, "eta": eta_st, "yr": _score_hawkes(mu_st, eta_st)}

    # Shortcuts
    hurried_yr = {yr: (n_fdr * lam_emp * hrs_yr * params["l_scale"][yr]) * mwh_fault / 1000.0 for yr in YEARS}
    rigorous_yr = {yr: (n_fdr * lam_emp * hrs_yr * params["l_scale"][yr] * params["phi"][yr]) * mwh_fault / 1000.0 for yr in YEARS}
    n_sec = sum(int(np.sum(np.diff(e) <= 3.0)) for e in evs if len(e) > 1)
    sec_share = n_sec / max(total_n, 1)
    one_fact_yr = {
        yr: (n_fdr * lam_emp * hrs_yr * params["l_scale"][yr] * ((1.0 - sec_share) + sec_share * params["phi"][yr])) * mwh_fault / 1000.0
        for yr in YEARS
    }

    # Feeder-level summary for workbook/deck
    feeder_stats = []
    for fid, ev in zip(data["s1"]["feeder_ids"], evs):
        idx = np.floor(ev / 168.0).astype(int)
        idx = idx[(idx >= 0) & (idx < n_bins)]
        bc = np.bincount(idx, minlength=n_bins)
        f_fano = float(np.var(bc, ddof=1) / max(np.mean(bc), 1e-9))
        feeder_stats.append({
            "feeder_id": fid,
            "staged_events": int(len(ev)),
            "rate_per_yr": round(len(ev) / 3.0, 2),
            "fano_168": round(f_fano, 3),
        })

    return {
        "variants": variants,
        "shortcuts": {
            "hurried": {"eta": 0.0, "mu0": lam_emp, "yr": hurried_yr},
            "rigorous": {"eta": 0.0, "mu0": lam_emp, "yr": rigorous_yr},
            "one_fact": {"eta": sec_share, "mu0": lam_emp * (1.0 - sec_share), "yr": one_fact_yr},
        },
        "diagnostics": {
            "hist_horizon_hrs": T_HIST_HRS,
            "fano_window_hrs": 168,
            "total_staged_faults": int(total_n),
            "mean_mwh_per_fault": mwh_fault,
            "empirical_rate_per_fdr_hr": lam_emp,
            "fano_168_empirical": fano_168,
            "fano_asymptotic_hawkes": 1.0 / ((1.0 - eta_g) ** 2),
            "hawkes_vs_poisson_lrt": lrt_stat,
            "sec_3hr_burst_share": sec_share,
            "feeder_stats": feeder_stats,
        },
    }


# --- STEP 2: Sub-Nyquist Irregular SCADA Lomb-Scargle ---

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

    # Low-frequency only (<= 0.50 cyc/hr) R^2 for comparison
    low_f = [f for f in freqs_g if f <= 0.50]
    _, _, slew_low, r2_low = _fit_modes_on_irregular(t, y, low_f, huber=False, pre_refined=True)

    variants = {}
    variants["golden"] = {"slew_ms": slew_g, "freqs": freqs_g, "amps": amps_g, "r2": r2_g, "yr": _score_slew(slew_g)}

    # v_huber_ls
    _, _, slew_h, _ = _fit_modes_on_irregular(t, y, freqs_g, huber=True, pre_refined=True)
    variants["v_huber_ls"] = {"slew_ms": slew_h, "yr": _score_slew(slew_h)}

    # v_clean_seq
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

    # v_nudft_hann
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

    # v_nls_joint (per-mode continuous 1D Lomb-Scargle refinement + simultaneous OLS)
    _, _, slew_nl, _ = _fit_modes_on_irregular(t, y, peaks, huber=False, joint=False)
    variants["v_nls_joint"] = {"slew_ms": slew_nl, "yr": _score_slew(slew_nl)}

    # v_split_first2yr
    m2 = int(len(t) * 0.67)
    _, _, slew_2y, _ = _fit_modes_on_irregular(t[:m2], y[:m2], peaks, huber=False, joint=True)
    variants["v_split_first2yr"] = {"slew_ms": slew_2y, "yr": _score_slew(slew_2y)}

    # Shortcuts
    # hurried: 1-hr uniform resampling + FFT
    t_unif = np.arange(math.ceil(t[0]), math.floor(t[-1]), 1.0)
    y_unif = np.interp(t_unif, t, y)
    yc = y_unif - np.mean(y_unif)
    spec = np.fft.rfft(yc)
    ff = np.fft.rfftfreq(len(yc), d=1.0)
    psd = (2.0 / (len(yc) ** 2)) * (np.abs(spec) ** 2)
    psd[0] = 0.0
    slew_fft = float(np.sum(((2.0 * math.pi * ff) ** 2) * psd))

    # rigorous: 30-min cubic spline + derivative squared
    cs = CubicSpline(t, y)
    t30 = np.arange(t[0] + 1.0, t[-1] - 1.0, 0.5)
    dy_dt = cs(t30, 1)
    slew_spline = float(np.mean(dy_dt ** 2))

    # one_fact: shortest-gap raw finite differences (dt <= 0.50 hr)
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


# --- STEP 3: ASTM E1049 Rainflow Hysteresis BESS Impedance Fatigue ---

def _extract_turning_points(x: np.ndarray) -> np.ndarray:
    if len(x) < 3:
        return x.copy()
    pts = [float(x[0])]
    for i in range(1, len(x) - 1):
        d1 = x[i] - pts[-1]
        d2 = x[i + 1] - x[i]
        if d1 == 0.0:
            continue
        if (d1 > 0.0 and d2 < 0.0) or (d1 < 0.0 and d2 > 0.0):
            pts.append(float(x[i]))
    if x[-1] != pts[-1]:
        pts.append(float(x[-1]))
    return np.array(pts, dtype=float)


def rainflow_4pt(x: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    tp = _extract_turning_points(x)
    stack: List[float] = []
    ranges: List[float] = []
    weights: List[float] = []
    for p in tp:
        stack.append(float(p))
        while len(stack) >= 4:
            r1 = abs(stack[-3] - stack[-2])
            r0 = abs(stack[-4] - stack[-3])
            r2 = abs(stack[-2] - stack[-1])
            if r1 <= r0 and r1 <= r2:
                ranges.append(r1)
                weights.append(1.0)
                stack.pop(-2)
                stack.pop(-2)
            else:
                break
    for i in range(len(stack) - 1):
        ranges.append(abs(stack[i + 1] - stack[i]))
        weights.append(0.5)
    return np.array(ranges, dtype=float), np.array(weights, dtype=float)


def rainflow_3pt_reordered(x: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    tp = _extract_turning_points(x)
    if len(tp) < 3:
        return rainflow_4pt(x)
    idx_max = int(np.argmax(tp))
    reord = _extract_turning_points(np.concatenate([tp[idx_max:], tp[:idx_max + 1]]))
    stack: List[float] = []
    ranges: List[float] = []
    weights: List[float] = []
    for p in reord:
        stack.append(float(p))
        while len(stack) >= 3:
            X = abs(stack[-1] - stack[-2])
            Y = abs(stack[-2] - stack[-3])
            if X < Y:
                break
            if len(stack) == 3:
                ranges.append(Y)
                weights.append(0.5)
                stack.pop(0)
            else:
                ranges.append(Y)
                weights.append(1.0)
                stack.pop(-2)
                stack.pop(-2)
    for i in range(len(stack) - 1):
        ranges.append(abs(stack[i + 1] - stack[i]))
        weights.append(0.5)
    return np.array(ranges, dtype=float), np.array(weights, dtype=float)


def run_step3_all(data: dict) -> dict:
    s3 = data["s3"]
    params = data["params"]
    rack_ids = s3["rack_ids"]
    socs = s3["rack_socs"]
    dr_mat = s3["rack_dr"]
    dr_mean = np.mean(dr_mat, axis=1)
    fy_socs = s3["fy_socs"]
    hrs_yr = params["hours_per_year"]

    t_rack_ints = len(socs[0])
    t_fy_ints = len(fy_socs["FY2028"])
    ann_scale = INTS_PER_YEAR / float(t_rack_ints)
    fy_scale = INTS_PER_YEAR / float(t_fy_ints)

    rf4_list = [rainflow_4pt(s) for s in socs]
    rf3_list = [rainflow_3pt_reordered(s) for s in socs]
    fy_rf4 = {yr: rainflow_4pt(fy_socs[yr]) for yr in YEARS}
    fy_rf3 = {yr: rainflow_3pt_reordered(fy_socs[yr]) for yr in YEARS}

    def _score_rf(alpha: float, beta: float, fy_rf_map) -> Tuple[Dict[str, float], Dict[str, float], Dict[str, float]]:
        r_cum = params["r0_mohm"]
        yr_gwh = {}
        dr_yr = {}
        rcum_yr = {}
        for yr in YEARS:
            r, w = fy_rf_map[yr]
            dr = alpha * fy_scale * float(np.sum(w * (r ** beta)))
            r_cum += dr
            dr_yr[yr] = dr
            rcum_yr[yr] = r_cum
            yr_gwh[yr] = params["n_racks_fy"][yr] * (r_cum * 1e-3) * (params["i_rms_fy"][yr] ** 2) * hrs_yr / 1.0e9
        return yr_gwh, dr_yr, rcum_yr

    def _fit_rf(rf_pairs, y_target, huber: bool = False, loglog: bool = False):
        def stress_vec(beta: float) -> np.ndarray:
            return np.array([ann_scale * float(np.sum(w * (r ** beta))) for r, w in rf_pairs], dtype=float)

        def obj(b_arr):
            b = float(b_arr[0])
            if b < 0.3 or b > 5.0:
                return 1e12
            sv = stress_vec(b)
            if loglog:
                la = float(np.mean(np.log(y_target) - np.log(np.maximum(sv, 1e-12))))
                res = np.log(y_target) - (la + np.log(np.maximum(sv, 1e-12)))
                return float(np.dot(res, res))
            a = float(np.dot(sv, y_target) / max(np.dot(sv, sv), 1e-12))
            res = y_target - a * sv
            if huber:
                d = 1.345 * max(float(np.median(np.abs(res)) / 0.6745), 1e-6)
                return float(np.sum(np.where(np.abs(res) <= d, 0.5 * res * res, d * (np.abs(res) - 0.5 * d))))
            return float(np.dot(res, res))

        res_opt = minimize(obj, [2.5], method="Nelder-Mead", options={"xatol": 1e-5})
        b_hat = float(res_opt.x[0])
        sv = stress_vec(b_hat)
        if loglog:
            lres = np.log(y_target) - np.log(np.maximum(sv, 1e-12))
            la = float(np.mean(lres))
            sig2 = float(np.var(lres, ddof=1))
            a_hat = math.exp(la + 0.5 * sig2)
        else:
            a_hat = float(np.dot(sv, y_target) / max(np.dot(sv, sv), 1e-12))
        pred = a_hat * sv
        r2 = 1.0 - float(np.sum((y_target - pred) ** 2) / np.sum((y_target - np.mean(y_target)) ** 2))
        return a_hat, b_hat, r2, sv, pred

    variants = {}
    # golden: 4-pt ASTM E1049 NLS
    a_g, b_g, r2_g, sv_g, pred_g = _fit_rf(rf4_list, dr_mean)
    yr_g, dr_g, rcum_g = _score_rf(a_g, b_g, fy_rf4)
    variants["golden"] = {"alpha": a_g, "beta": b_g, "r2": r2_g, "dr31": dr_g["FY2031"], "dr_yr": dr_g, "rcum_yr": rcum_g, "yr": yr_g}

    # v_rf_loglog
    a_ll, b_ll, r2_ll, _, _ = _fit_rf(rf4_list, dr_mean, loglog=True)
    yr_ll, dr_ll, _ = _score_rf(a_ll, b_ll, fy_rf4)
    variants["v_rf_loglog"] = {"alpha": a_ll, "beta": b_ll, "r2": r2_ll, "dr31": dr_ll["FY2031"], "yr": yr_ll}

    # v_rf_huber
    a_hu, b_hu, r2_hu, _, _ = _fit_rf(rf4_list, dr_mean, huber=True)
    yr_hu, dr_hu, _ = _score_rf(a_hu, b_hu, fy_rf4)
    variants["v_rf_huber"] = {"alpha": a_hu, "beta": b_hu, "r2": r2_hu, "dr31": dr_hu["FY2031"], "yr": yr_hu}

    # v_rf_3pt
    a_3, b_3, r2_3, _, _ = _fit_rf(rf3_list, dr_mean)
    yr_3, dr_3, _ = _score_rf(a_3, b_3, fy_rf3)
    variants["v_rf_3pt"] = {"alpha": a_3, "beta": b_3, "r2": r2_3, "dr31": dr_3["FY2031"], "yr": yr_3}

    # v_rf_3pt_loglog
    a_3l, b_3l, r2_3l, _, _ = _fit_rf(rf3_list, dr_mean, loglog=True)
    yr_3l, dr_3l, _ = _score_rf(a_3l, b_3l, fy_rf3)
    variants["v_rf_3pt_loglog"] = {"alpha": a_3l, "beta": b_3l, "r2": r2_3l, "dr31": dr_3l["FY2031"], "yr": yr_3l}

    # v_rf_2yr
    dr_2yr = np.mean(dr_mat[:, :2], axis=1)
    a_2y, b_2y, r2_2y, _, _ = _fit_rf(rf4_list, dr_2yr)
    yr_2y, dr_2y, _ = _score_rf(a_2y, b_2y, fy_rf4)
    variants["v_rf_2yr"] = {"alpha": a_2y, "beta": b_2y, "r2": r2_2y, "dr31": dr_2y["FY2031"], "yr": yr_2y}

    # Shortcuts
    # hurried: linear EFC throughput
    efc_r = np.array([ann_scale * 0.5 * float(np.sum(np.abs(np.diff(s)))) for s in socs])
    a_efc = float(np.dot(efc_r, dr_mean) / max(np.dot(efc_r, efc_r), 1e-12))
    r2_efc = 1.0 - float(np.sum((dr_mean - a_efc * efc_r) ** 2) / np.sum((dr_mean - np.mean(dr_mean)) ** 2))
    r_c = params["r0_mohm"]; yr_efc = {}; dr31_efc = 0.0
    for yr in YEARS:
        dr = a_efc * fy_scale * 0.5 * float(np.sum(np.abs(np.diff(fy_socs[yr]))))
        r_c += dr; dr31_efc = dr
        yr_efc[yr] = params["n_racks_fy"][yr] * (r_c * 1e-3) * (params["i_rms_fy"][yr] ** 2) * hrs_yr / 1.0e9

    # rigorous: daily max-min DoD power law
    daily_swings = [np.max(s.reshape(-1, N_INT_PER_DAY), axis=1) - np.min(s.reshape(-1, N_INT_PER_DAY), axis=1) for s in socs]
    def obj_day(b_arr):
        b = float(b_arr[0])
        if b < 0.3 or b > 5.0:
            return 1e12
        sv = np.array([ann_scale * float(np.sum(d ** b)) for d in daily_swings])
        a = float(np.dot(sv, dr_mean) / max(np.dot(sv, sv), 1e-12))
        return float(np.sum((dr_mean - a * sv) ** 2))
    rd = minimize(obj_day, [2.2], method="Nelder-Mead")
    b_day = float(rd.x[0])
    sv_day = np.array([ann_scale * float(np.sum(d ** b_day)) for d in daily_swings])
    a_day = float(np.dot(sv_day, dr_mean) / max(np.dot(sv_day, sv_day), 1e-12))
    r2_day = 1.0 - float(np.sum((dr_mean - a_day * sv_day) ** 2) / np.sum((dr_mean - np.mean(dr_mean)) ** 2))
    r_c = params["r0_mohm"]; yr_day = {}; dr31_day = 0.0
    for yr in YEARS:
        d_fy = np.max(fy_socs[yr].reshape(-1, N_INT_PER_DAY), axis=1) - np.min(fy_socs[yr].reshape(-1, N_INT_PER_DAY), axis=1)
        dr = a_day * fy_scale * float(np.sum(d_fy ** b_day))
        r_c += dr; dr31_day = dr
        yr_day[yr] = params["n_racks_fy"][yr] * (r_c * 1e-3) * (params["i_rms_fy"][yr] ** 2) * hrs_yr / 1.0e9

    # one_fact: local peak-to-valley turning-point power law
    tp_steps = [np.abs(np.diff(_extract_turning_points(s))) for s in socs]
    def obj_tp(b_arr):
        b = float(b_arr[0])
        if b < 0.3 or b > 5.0:
            return 1e12
        sv = np.array([ann_scale * 0.5 * float(np.sum(st ** b)) for st in tp_steps])
        a = float(np.dot(sv, dr_mean) / max(np.dot(sv, sv), 1e-12))
        return float(np.sum((dr_mean - a * sv) ** 2))
    rt = minimize(obj_tp, [2.2], method="Nelder-Mead")
    b_tp = float(rt.x[0])
    sv_tp = np.array([ann_scale * 0.5 * float(np.sum(st ** b_tp)) for st in tp_steps])
    a_tp = float(np.dot(sv_tp, dr_mean) / max(np.dot(sv_tp, sv_tp), 1e-12))
    r2_tp = 1.0 - float(np.sum((dr_mean - a_tp * sv_tp) ** 2) / np.sum((dr_mean - np.mean(dr_mean)) ** 2))
    r_c = params["r0_mohm"]; yr_tp = {}; dr31_tp = 0.0
    for yr in YEARS:
        st_fy = np.abs(np.diff(_extract_turning_points(fy_socs[yr])))
        dr = a_tp * fy_scale * 0.5 * float(np.sum(st_fy ** b_tp))
        r_c += dr; dr31_tp = dr
        yr_tp[yr] = params["n_racks_fy"][yr] * (r_c * 1e-3) * (params["i_rms_fy"][yr] ** 2) * hrs_yr / 1.0e9

    rack_table = []
    for i, rid in enumerate(rack_ids):
        rack_table.append({
            "rack_id": rid,
            "eis_mean_mohm_yr": float(dr_mean[i]),
            "rf_stress_yr": float(sv_g[i]),
            "rf_pred_mohm_yr": float(pred_g[i]),
            "daily_mm_pred_mohm_yr": float(a_day * sv_day[i]),
            "tp_pred_mohm_yr": float(a_tp * sv_tp[i]),
            "efc_ann_cycles": float(efc_r[i]),
            "daily_mean_dod": float(np.mean(daily_swings[i])),
        })

    return {
        "variants": variants,
        "shortcuts": {
            "hurried": {"alpha": a_efc, "beta": 1.0, "r2": r2_efc, "dr31": dr31_efc, "yr": yr_efc},
            "rigorous": {"alpha": a_day, "beta": b_day, "r2": r2_day, "dr31": dr31_day, "yr": yr_day},
            "one_fact": {"alpha": a_tp, "beta": b_tp, "r2": r2_tp, "dr31": dr31_tp, "yr": yr_tp},
        },
        "diagnostics": {
            "n_racks": len(rack_ids),
            "r2_rainflow_4pt": r2_g,
            "r2_daily_maxmin": r2_day,
            "r2_local_tp": r2_tp,
            "r2_efc_linear": r2_efc,
            "fy_rainflow_stress": {yr: float(fy_scale * np.sum(fy_rf4[yr][1] * (fy_rf4[yr][0] ** b_g))) for yr in YEARS},
            "rack_table": rack_table,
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
    s1_names = ("golden", "v_double_exp", "v_em_branching", "v_feeder_fe", "v_map_l2", "v_exact_stat_constraint")
    s2_names = ("golden", "v_huber_ls", "v_clean_seq", "v_nudft_hann", "v_nls_joint", "v_split_first2yr")
    s3_names = ("golden", "v_rf_loglog", "v_rf_huber", "v_rf_3pt", "v_rf_3pt_loglog", "v_rf_2yr")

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
    b_eta = _band(s1_g["eta"], [s1["variants"][k]["eta"] for k in s1_names])
    b_ec29 = _band(s1_g["yr"]["FY2029"], [s1["variants"][k]["yr"]["FY2029"] for k in s1_names])
    b_ec31 = _band(s1_g["yr"]["FY2031"], [s1["variants"][k]["yr"]["FY2031"] for k in s1_names])

    b_slew = _band(s2_g["slew_ms"], [s2["variants"][k]["slew_ms"] for k in s2_names])
    b_ed30 = _band(s2_g["yr"]["FY2030"], [s2["variants"][k]["yr"]["FY2030"] for k in s2_names])
    b_ed31 = _band(s2_g["yr"]["FY2031"], [s2["variants"][k]["yr"]["FY2031"] for k in s2_names])

    b_dr31 = _band(s3_g["dr31"], [s3["variants"][k]["dr31"] for k in s3_names])
    b_eb30 = _band(s3_g["yr"]["FY2030"], [s3["variants"][k]["yr"]["FY2030"] for k in s3_names])
    b_eb31 = _band(s3_g["yr"]["FY2031"], [s3["variants"][k]["yr"]["FY2031"] for k in s3_names])

    # Staged counts dict (R1)
    staged_counts = {k: int(v["staged_rows"]) for k, v in manifest["streams"].items()}
    raw_counts = {k: int(v["raw_rows"]) for k, v in manifest["streams"].items()}

    r2_table = {
        "eta": round(s1_g["eta"], 4),
        "ecascade_fy2029_gwh": round(s1_g["yr"]["FY2029"], 2),
        "ecascade_fy2031_gwh": round(s1_g["yr"]["FY2031"], 2),
    }
    r3_table = {
        "slew_ms_a2hr2": round(s2_g["slew_ms"], 1),
        "eeddy_fy2030_gwh": round(s2_g["yr"]["FY2030"], 2),
        "eeddy_fy2031_gwh": round(s2_g["yr"]["FY2031"], 2),
    }
    r4_table = {
        "delta_r_fy2031_mohm": round(s3_g["dr31"], 2),
        "ebess_fy2030_gwh": round(s3_g["yr"]["FY2030"], 2),
        "ebess_fy2031_gwh": round(s3_g["yr"]["FY2031"], 2),
    }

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
        "net_billed_sales_gwh": {yr: round(params["gross_sales_gwh"][yr] - s1_g["yr"][yr], 2) for yr in YEARS},
        "total_unrecovered_loss_gwh": {
            yr: round(s1_g["yr"][yr] + s2_g["yr"][yr] + s3_g["yr"][yr] + params["e_core_fixed_gwh"], 2)
            for yr in YEARS
        },
        "outlook": {
            "gross_sales_gwh": params["gross_sales_gwh"],
            "l_scale": params["l_scale"],
            "phi": params["phi"],
            "gamma": params["gamma"],
            "n_racks_fy": params["n_racks_fy"],
            "i_rms_fy": params["i_rms_fy"],
            "n_feeders": params["n_feeders"],
            "c_eddy": params["c_eddy"],
            "r0_mohm": params["r0_mohm"],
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
            "eta": s1_g["eta"],
            "mu0_per_fdr_hr": s1_g["mu0"],
            "omega_per_hr": s1_g["omega"],
            "ecascade_gwh": s1_g["yr"],
            "bands": {
                "eta": [round(b_eta[0], 4), round(b_eta[1], 4)],
                "fy2029_gwh": [round(b_ec29[0], 2), round(b_ec29[1], 2)],
                "fy2031_gwh": [round(b_ec31[0], 2), round(b_ec31[1], 2)],
            },
            "variants": {k: {"eta": v["eta"], "mu0": v["mu0"], "yr": v["yr"]} for k, v in s1["variants"].items()},
            "shortcuts": s1["shortcuts"],
            "diagnostics": s1["diagnostics"],
        },
        "step2": {
            "slew_ms_a2hr2": s2_g["slew_ms"],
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
            "alpha": s3_g["alpha"],
            "beta": s3_g["beta"],
            "r2": s3_g["r2"],
            "delta_r_yr_mohm": s3_g["dr_yr"],
            "r_cum_yr_mohm": s3_g["rcum_yr"],
            "ebess_gwh": s3_g["yr"],
            "bands": {
                "delta_r_fy2031_mohm": [round(b_dr31[0], 2), round(b_dr31[1], 2)],
                "fy2030_gwh": [round(b_eb30[0], 2), round(b_eb30[1], 2)],
                "fy2031_gwh": [round(b_eb31[0], 2), round(b_eb31[1], 2)],
            },
            "variants": {k: {"alpha": v["alpha"], "beta": v["beta"], "r2": v["r2"], "dr31": v["dr31"], "yr": v["yr"]} for k, v in s3["variants"].items()},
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

    # Perturbations for forcing check (each fitted parameter moved by its defensible spread across FY2029 ULR)
    eta_lo = min(s1["variants"][k]["eta"] for k in s1_names)
    eta_hi = max(s1["variants"][k]["eta"] for k in s1_names)
    slew_lo = min(s2["variants"][k]["slew_ms"] for k in s2_names)
    slew_hi = max(s2["variants"][k]["slew_ms"] for k in s2_names)
    dr29_lo = min(s3["variants"][k]["yr"]["FY2029"] for k in s3_names)
    dr29_hi = max(s3["variants"][k]["yr"]["FY2029"] for k in s3_names)

    def _s1_perturbed(delta_eta: float) -> Dict[str, float]:
        e_p = s1_g["eta"] + delta_eta
        m_p = s1["diagnostics"]["empirical_rate_per_fdr_hr"] * (1.0 - e_p)
        return {
            yr: (params["n_feeders"] * m_p * params["hours_per_year"] * params["l_scale"][yr] / (1.0 - e_p * params["phi"][yr])) * s1["diagnostics"]["mean_mwh_per_fault"] / 1000.0
            for yr in YEARS
        }

    def _s2_perturbed(scale: float) -> Dict[str, float]:
        return {yr: s2_g["yr"][yr] * scale for yr in YEARS}

    def _s3_perturbed(scale: float) -> Dict[str, float]:
        return {yr: s3_g["yr"][yr] * scale for yr in YEARS}

    p_eta_dn = combine_ulr(_s1_perturbed(-(s1_g["eta"] - eta_lo) * 1.5), s2_g["yr"], s3_g["yr"], params)
    p_eta_up = combine_ulr(_s1_perturbed((eta_hi - s1_g["eta"]) * 1.5), s2_g["yr"], s3_g["yr"], params)
    p_slew_dn = combine_ulr(s1_g["yr"], _s2_perturbed(slew_lo / s2_g["slew_ms"]), s3_g["yr"], params)
    p_slew_up = combine_ulr(s1_g["yr"], _s2_perturbed(slew_hi / s2_g["slew_ms"]), s3_g["yr"], params)
    p_bess_dn = combine_ulr(s1_g["yr"], s2_g["yr"], _s3_perturbed(dr29_lo / s3_g["yr"]["FY2029"]), params)
    p_bess_up = combine_ulr(s1_g["yr"], s2_g["yr"], _s3_perturbed(dr29_hi / s3_g["yr"]["FY2029"]), params)

    effort = {
        "rubric": "v6",
        "steps": {
            "S1": {"title": "MV feeder cascading fault energy loss (FY2028-FY2031)", "hard": True, "share": 25.0},
            "S2": {"title": "Frequency-dependent harmonic eddy-current loss (FY2028-FY2031)", "hard": True, "share": 25.0},
            "S3": {"title": "Community BESS electrochemical ohmic loss (FY2028-FY2031)", "hard": True, "share": 25.0},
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
                "name": "MV fault Hawkes branching cascade",
                "graded_as": "Step 1 result",
                "step": "S1",
                "figure": "R2_step1_table",
                "depends": ["R1"],
                "precedent": ["L129"],
                "golden": r2_table,
                "bands": {
                    "eta": b_eta,
                    "ecascade_fy2029_gwh": b_ec29,
                    "ecascade_fy2031_gwh": b_ec31,
                },
                "passes": {
                    "quick": {"eta": 0.0, "ecascade_fy2029_gwh": round(s1_h["yr"]["FY2029"], 2), "ecascade_fy2031_gwh": round(s1_h["yr"]["FY2031"], 2)},
                    "careful": {"eta": 0.0, "ecascade_fy2029_gwh": round(s1_r["yr"]["FY2029"], 2), "ecascade_fy2031_gwh": round(s1_r["yr"]["FY2031"], 2)},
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
                "precedent": ["L26"],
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
                "name": "Community BESS Rainflow fatigue loss",
                "graded_as": "Step 3 result",
                "step": "S3",
                "figure": "R4_step3_table",
                "depends": ["R1"],
                "precedent": ["L01"],
                "golden": r4_table,
                "bands": {
                    "delta_r_fy2031_mohm": b_dr31,
                    "ebess_fy2030_gwh": b_eb30,
                    "ebess_fy2031_gwh": b_eb31,
                },
                "passes": {
                    "quick": {"delta_r_fy2031_mohm": round(s3_h["dr31"], 2), "ebess_fy2030_gwh": round(s3_h["yr"]["FY2030"], 2), "ebess_fy2031_gwh": round(s3_h["yr"]["FY2031"], 2)},
                    "careful": {"delta_r_fy2031_mohm": round(s3_r["dr31"], 2), "ebess_fy2030_gwh": round(s3_r["yr"]["FY2030"], 2), "ebess_fy2031_gwh": round(s3_r["yr"]["FY2031"], 2)},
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
            {"sentence": "MV feeder faults follow a self-exciting Hawkes branching cascade scaling through 1/(1 - eta * phi_y)", "rescues": ["R2"]},
            {"sentence": "Irregular SCADA current polls contain narrowband oscillations above 0.50 cyc/hr requiring Lomb-Scargle unfolding", "rescues": ["R3"]},
            {"sentence": "Community BESS impedance growth follows a super-linear power law of ASTM E1049 Rainflow closed hysteresis loops", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "Golden (Hawkes MLE + Lomb-Scargle + ASTM E1049 Rainflow)", "answer": call_g, "golden": True},
            {"name": "Drop S1 (Linear MV fault scaling)", "answer": first_reopener_year(ulr_drop_s1, ceiling)},
            {"name": "Drop S2 (Cubic spline eddy derivative)", "answer": first_reopener_year(ulr_drop_s2, ceiling)},
            {"name": "Drop S3 (Daily max-min BESS DoD)", "answer": first_reopener_year(ulr_drop_s3, ceiling)},
            {"name": "Rigorous standard (all three standard shortcuts)", "answer": first_reopener_year(ulr_rigorous, ceiling)},
        ],
        "factorial": {
            "profile": "each",
            "golden_answer": call_g,
            "reflex_route": {"answer": first_reopener_year(ulr_rigorous, ceiling)},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Self-exciting Hawkes branching pole 1/(1 - eta * phi_y)",
                    "kind": "stump",
                    "step": "S1",
                    "precedent": ["L129"],
                    "dropped": {"answer": first_reopener_year(ulr_drop_s1, ceiling), "results_moved": ["R2"]},
                    "alone": {"answer": first_reopener_year(ulr_s1_alone, ceiling), "results_rescued": ["R2"]},
                },
                {
                    "id": "J2",
                    "name": "Sub-Nyquist non-uniform Lomb-Scargle slew-rate unfolding",
                    "kind": "stump",
                    "step": "S2",
                    "precedent": ["L26"],
                    "dropped": {"answer": first_reopener_year(ulr_drop_s2, ceiling), "results_moved": ["R3"]},
                    "alone": {"answer": first_reopener_year(ulr_s2_alone, ceiling), "results_rescued": ["R3"]},
                },
                {
                    "id": "J3",
                    "name": "ASTM E1049 Rainflow closed-loop hysteresis BESS fatigue",
                    "kind": "stump",
                    "step": "S3",
                    "precedent": ["L01"],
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
                {"name": "Golden (Exp Hawkes + LS-OLS + 4-pt RF NLS)", "value": round(ulr_g["FY2029"], 4)},
                {"name": "Double-Exp Hawkes + Huber LS + RF Log-Log", "value": round(combine_ulr(s1["variants"]["v_double_exp"]["yr"], s2["variants"]["v_huber_ls"]["yr"], s3["variants"]["v_rf_loglog"]["yr"], params)["FY2029"], 4)},
                {"name": "EM Branching + CLEAN + RF Huber", "value": round(combine_ulr(s1["variants"]["v_em_branching"]["yr"], s2["variants"]["v_clean_seq"]["yr"], s3["variants"]["v_rf_huber"]["yr"], params)["FY2029"], 4)},
                {"name": "Feeder-FE Hawkes + Hann NUDFT + 3-pt RF", "value": round(combine_ulr(s1["variants"]["v_feeder_fe"]["yr"], s2["variants"]["v_nudft_hann"]["yr"], s3["variants"]["v_rf_3pt"]["yr"], params)["FY2029"], 4)},
                {"name": "MAP Hawkes + Joint NLS + 3-pt RF Log-Log", "value": round(combine_ulr(s1["variants"]["v_map_l2"]["yr"], s2["variants"]["v_nls_joint"]["yr"], s3["variants"]["v_rf_3pt_loglog"]["yr"], params)["FY2029"], 4)},
                {"name": "Stationary Hawkes + 2-yr LS + 2-yr RF", "value": round(combine_ulr(s1["variants"]["v_exact_stat_constraint"]["yr"], s2["variants"]["v_split_first2yr"]["yr"], s3["variants"]["v_rf_2yr"]["yr"], params)["FY2029"], 4)},
            ],
            "shortcuts": [
                {"name": "Drop S1 (Linear fault-infeed scaling)", "value": round(ulr_drop_s1["FY2029"], 4)},
                {"name": "Drop S2 (30-min cubic-spline eddy derivative)", "value": round(ulr_drop_s2["FY2029"], 4)},
                {"name": "Drop S3 (Daily max-min BESS DoD)", "value": round(ulr_drop_s3["FY2029"], 4)},
                {"name": "Rigorous standard (all three shortcuts)", "value": round(ulr_rigorous["FY2029"], 4)},
                {"name": "Hurried quick (constant faults + 1-hr FFT + EFC)", "value": round(ulr_hurried["FY2029"], 4)},
                {"name": "One-fact partial (1-gen burst + short-gap FD + local TP)", "value": round(ulr_one_fact["FY2029"], 4)},
            ],
            "perturbations": [
                {"input": "Step 1 eta lower defensible bound (-1.5x spread)", "value": round(p_eta_dn["FY2029"], 4)},
                {"input": "Step 1 eta upper defensible bound (+1.5x spread)", "value": round(p_eta_up["FY2029"], 4)},
                {"input": "Step 2 slew rate lower variant bound", "value": round(p_slew_dn["FY2029"], 4)},
                {"input": "Step 2 slew rate upper variant bound", "value": round(p_slew_up["FY2029"], 4)},
                {"input": "Step 3 BESS fatigue lower variant bound", "value": round(p_bess_dn["FY2029"], 4)},
                {"input": "Step 3 BESS fatigue upper variant bound", "value": round(p_bess_up["FY2029"], 4)},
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
    print(f"=== ag_task14 v3 CUT-PACK ANALYSIS: Call={figs['decision_call']} | Flips={figs['routes']['cartesian_flips']}/{figs['routes']['cartesian_count']} ===")
    for yr in YEARS:
        print(
            f"  {yr}: ULR={figs['ulr_pct'][yr]:5.2f}% | "
            f"E_cas={figs['step1']['ecascade_gwh'][yr]:6.2f} "
            f"E_eddy={figs['step2']['eeddy_gwh'][yr]:6.2f} "
            f"E_bess={figs['step3']['ebess_gwh'][yr]:6.2f} "
            f"| dropS1={figs['routes']['drop_s1']['ulr'][yr]:5.2f}% "
            f"dropS2={figs['routes']['drop_s2']['ulr'][yr]:5.2f}% "
            f"dropS3={figs['routes']['drop_s3']['ulr'][yr]:5.2f}%"
        )
    print(f"  Step 1: eta={figs['step1']['eta']:.4f} band={figs['step1']['bands']['eta']} fano168={figs['step1']['diagnostics']['fano_168_empirical']:.2f}")
    print(f"  Step 2: slew={figs['step2']['slew_ms_a2hr2']:.1f} band={figs['step2']['bands']['slew_ms_a2hr2']} R2={figs['step2']['diagnostics']['r2_unaliased_4modes']:.4f}")
    print(f"  Step 3: beta={figs['step3']['beta']:.3f} dr31={figs['step3']['delta_r_yr_mohm']['FY2031']:.2f} R2_rf={figs['step3']['r2']:.4f} vs R2_day={figs['step3']['diagnostics']['r2_daily_maxmin']:.4f}")
