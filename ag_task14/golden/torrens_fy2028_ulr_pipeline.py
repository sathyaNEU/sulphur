#!/usr/bin/env python3
"""
Torrens Valley Energy Co-operative Ltd -- FY2028 to FY2031 ULR Statutory Reopener Pipeline
Schedule TVEC-ULR-2028 (As-Of 14 February 2028)

Standalone engineering reproduction script:
  1. Executes the co-operative's operational staging ETL (torrens_energy_balance_etl.py)
     directly on the raw SQLite, NDJSON, and CSV exports in --input-dir.
  2. Reads filed FY2028 to FY2031 network outlook parameters from
     tvec_fy2028_2031_network_outlook.xlsx.
  3. Fits the three independent physical loss mechanisms from the conformed archives:
       - MV feeder cascading fault loss via stationary exponential Hawkes MLE
       - Harmonic eddy-current loss via unaliased Lomb-Scargle + simultaneous harmonic OLS
       - Community BESS electrochemical ohmic loss via ASTM E1049 4-point Rainflow NLS
  4. Assembles annual ULR(y) under Schedule Section 3.1, asserts control totals, prints
     the FY2028 to FY2031 schedule and FY2029 trigger determination, and optionally writes JSON.

Usage:
    python3 torrens_fy2028_ulr_pipeline.py --input-dir ./target [--output-json out.json] [--quiet]
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
import os
import pathlib
import shutil
import sys
import tempfile
from typing import Dict, List, Tuple

import numpy as np
import openpyxl
from scipy.optimize import minimize, minimize_scalar
from scipy.signal import lombscargle

YEARS = ("FY2028", "FY2029", "FY2030", "FY2031")
T_HIST_HRS = 26280.0
INTS_PER_YEAR = 105120.0


def load_operational_etl(input_dir: pathlib.Path):
    etl_path = input_dir / "torrens_energy_balance_etl.py"
    if not etl_path.is_file():
        raise FileNotFoundError(f"Operational ETL not found at {etl_path}")
    prev_bc = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location("tvec_operational_etl", str(etl_path))
        mod = importlib.util.module_from_spec(spec)
        sys.modules["tvec_operational_etl"] = mod
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.dont_write_bytecode = prev_bc


def read_outlook(input_dir: pathlib.Path) -> dict:
    wb = openpyxl.load_workbook(input_dir / "tvec_fy2028_2031_network_outlook.xlsx", data_only=False)
    ws1 = wb["Fiscal_Sales_and_Cascades"]
    gross_sales, l_scale, phi = {}, {}, {}
    e_core, ceiling = 0.0, 0.0
    for row in ws1.iter_rows(min_row=5, max_row=8, values_only=True):
        yr = str(row[0]).strip()
        gross_sales[yr] = float(row[1])
        e_core = float(row[2])
        ceiling = float(row[3])
        l_scale[yr] = float(row[4])
        phi[yr] = float(row[5])

    ws2 = wb["Harmonic_Eddy_Parameters"]
    gamma = {}
    n_feeders, c_eddy, hrs_yr = 0, 0.0, 0.0
    for row in ws2.iter_rows(min_row=4, max_row=7, values_only=True):
        yr = str(row[0]).strip()
        n_feeders = int(row[1])
        c_eddy = float(row[2])
        gamma[yr] = float(row[3])
        hrs_yr = float(row[4])

    ws3 = wb["BESS_Fleet_Parameters"]
    n_racks, i_rms = {}, {}
    r0_mohm = 0.0
    for row in ws3.iter_rows(min_row=4, max_row=7, values_only=True):
        yr = str(row[0]).strip()
        n_racks[yr] = float(row[1])
        i_rms[yr] = float(row[2])
        r0_mohm = float(row[3])

    feeders = [str(r[0]).strip() for r in wb["Feeder_Asset_Register"].iter_rows(min_row=2, values_only=True) if r[0]]
    return {
        "gross_sales_gwh": gross_sales,
        "e_core_fixed_gwh": e_core,
        "ulr_ceiling_pct": ceiling,
        "l_scale": l_scale,
        "phi": phi,
        "n_feeders": n_feeders,
        "c_eddy": c_eddy,
        "gamma": gamma,
        "hours_per_year": hrs_yr,
        "n_racks_fy": n_racks,
        "i_rms_fy": i_rms,
        "r0_mohm": r0_mohm,
        "feeders": feeders,
    }


def fit_hawkes_cascades(feeder_events: List[np.ndarray], fault_mwh: np.ndarray, params: dict) -> dict:
    mwh_mean = float(np.mean(fault_mwh))

    def nll(p):
        mu = math.exp(p[0])
        eta = 1.0 / (1.0 + math.exp(-p[1])) * 0.96
        omega = math.exp(p[2])
        val = 0.0
        for ev in feeder_events:
            n = len(ev)
            if n == 0:
                val += mu * T_HIST_HRS
                continue
            dt_v = np.diff(ev)
            dec = np.exp(-omega * dt_v)
            A = np.zeros(n, dtype=float)
            acc = 0.0
            for i in range(1, n):
                acc = dec[i - 1] * (1.0 + acc)
                A[i] = acc
            lam = mu + eta * omega * A
            val += mu * T_HIST_HRS + eta * float(np.sum(1.0 - np.exp(-omega * (T_HIST_HRS - ev)))) - float(np.sum(np.log(np.maximum(lam, 1e-15))))
        return val

    res = minimize(nll, [math.log(0.009), 0.5, math.log(0.45)], method="BFGS")
    mu0 = math.exp(res.x[0])
    eta = 1.0 / (1.0 + math.exp(-res.x[1])) * 0.96
    omega = math.exp(res.x[2])

    n_bins = int(T_HIST_HRS // 168.0)
    bcs = []
    for ev in feeder_events:
        idx = np.floor(ev / 168.0).astype(int)
        idx = idx[(idx >= 0) & (idx < n_bins)]
        bcs.append(np.bincount(idx, minlength=n_bins))
    bc_all = np.concatenate(bcs)
    fano_168 = float(np.var(bc_all, ddof=1) / max(np.mean(bc_all), 1e-9))

    e_cas = {
        yr: (params["n_feeders"] * mu0 * params["hours_per_year"] * params["l_scale"][yr] / (1.0 - eta * params["phi"][yr])) * mwh_mean / 1000.0
        for yr in YEARS
    }
    return {"mu0": mu0, "eta": eta, "omega": omega, "mwh_per_fault": mwh_mean, "fano_168": fano_168, "ecascade_gwh": e_cas}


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


def fit_unaliased_eddy(t_polls: np.ndarray, i_obs: np.ndarray, params: dict) -> dict:
    resid = i_obs - np.mean(i_obs)
    found: List[float] = []
    for _ in range(4):
        fg, pw = _fast_lomb_scan(t_polls, resid, f_max=3.5, oversample=4)
        f_pk = float(fg[int(np.argmax(pw))])
        zgrid = np.linspace(max(0.005, f_pk - 0.0008), f_pk + 0.0008, 81)
        zp = lombscargle(t_polls, resid, 2.0 * math.pi * zgrid, normalize=True)
        if float(np.max(zp)) < 0.02:
            break
        f_best = float(zgrid[int(np.argmax(zp))])
        opt1 = minimize_scalar(
            lambda f: -float(np.asarray(lombscargle(t_polls, resid, np.array([2.0 * math.pi * f]), normalize=True)).item()),
            bounds=(max(0.005, f_best - 5e-5), f_best + 5e-5),
            method="bounded",
            options={"xatol": 1e-9},
        )
        found.append(float(opt1.x))
        cols = [np.ones_like(t_polls)]
        for fk in found:
            ang = 2.0 * math.pi * fk * t_polls
            cols.append(np.cos(ang)); cols.append(np.sin(ang))
        X = np.column_stack(cols)
        b, _, _, _ = np.linalg.lstsq(X, i_obs, rcond=None)
        resid = i_obs - X @ b
    found.sort()

    yc = i_obs - np.mean(i_obs)
    f_init = []
    for f0 in found:
        grid = np.linspace(max(0.005, f0 - 0.0008), f0 + 0.0008, 161)
        pgram = lombscargle(t_polls, yc, 2.0 * math.pi * grid, normalize=True)
        f_best = float(grid[int(np.argmax(pgram))])
        opt1 = minimize_scalar(
            lambda f: -float(np.asarray(lombscargle(t_polls, yc, np.array([2.0 * math.pi * f]), normalize=True)).item()),
            bounds=(max(0.005, f_best - 5e-5), f_best + 5e-5),
            method="bounded",
            options={"xatol": 1e-9},
        )
        f_init.append(float(opt1.x))

    def joint_rss(f_vec):
        cols_j = [np.ones_like(t_polls)]
        for fk in f_vec:
            ang = 2.0 * math.pi * fk * t_polls
            cols_j.append(np.cos(ang)); cols_j.append(np.sin(ang))
        Xj = np.column_stack(cols_j)
        bj, _, _, _ = np.linalg.lstsq(Xj, i_obs, rcond=None)
        rj = i_obs - Xj @ bj
        return float(np.dot(rj, rj))

    rn = minimize(joint_rss, np.array(f_init, dtype=float), method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-8, "maxiter": 600})
    freqs = sorted(float(v) for v in rn.x)

    cols = [np.ones_like(t_polls)]
    for fk in freqs:
        ang = 2.0 * math.pi * fk * t_polls
        cols.append(np.cos(ang)); cols.append(np.sin(ang))
    X = np.column_stack(cols)
    beta, _, _, _ = np.linalg.lstsq(X, i_obs, rcond=None)
    amps = [math.hypot(float(beta[1 + 2 * k]), float(beta[2 + 2 * k])) for k in range(len(freqs))]
    slew_ms = 0.5 * sum((2.0 * math.pi * fk) ** 2 * (ak ** 2) for fk, ak in zip(freqs, amps))
    r2 = 1.0 - float(np.var(i_obs - X @ beta) / np.var(i_obs))

    e_eddy = {
        yr: params["n_feeders"] * params["c_eddy"] * (params["gamma"][yr] ** 2) * slew_ms * params["hours_per_year"] / 1.0e6
        for yr in YEARS
    }
    return {"freqs_cyc_hr": freqs, "amps_a": amps, "slew_ms_a2hr2": slew_ms, "r2": r2, "eeddy_gwh": e_eddy}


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
                ranges.append(r1); weights.append(1.0)
                stack.pop(-2); stack.pop(-2)
            else:
                break
    for i in range(len(stack) - 1):
        ranges.append(abs(stack[i + 1] - stack[i])); weights.append(0.5)
    return np.array(ranges, dtype=float), np.array(weights, dtype=float)


def fit_bess_rainflow(rack_socs: List[np.ndarray], rack_dr: np.ndarray, fy_socs: Dict[str, np.ndarray], params: dict) -> dict:
    dr_mean = np.mean(rack_dr, axis=1)
    ann_scale = INTS_PER_YEAR / float(len(rack_socs[0]))
    fy_scale = INTS_PER_YEAR / float(len(fy_socs["FY2028"]))
    rf_racks = [rainflow_4pt(s) for s in rack_socs]

    def stress_vec(beta: float) -> np.ndarray:
        return np.array([ann_scale * float(np.sum(w * (r ** beta))) for r, w in rf_racks], dtype=float)

    def obj(b_arr):
        b = float(b_arr[0])
        if b < 0.3 or b > 5.0:
            return 1e12
        sv = stress_vec(b)
        a = float(np.dot(sv, dr_mean) / max(np.dot(sv, sv), 1e-12))
        res = dr_mean - a * sv
        return float(np.dot(res, res))

    opt = minimize(obj, [2.5], method="Nelder-Mead", options={"xatol": 1e-5})
    beta = float(opt.x[0])
    sv = stress_vec(beta)
    alpha = float(np.dot(sv, dr_mean) / max(np.dot(sv, sv), 1e-12))
    r2 = 1.0 - float(np.sum((dr_mean - alpha * sv) ** 2) / np.sum((dr_mean - np.mean(dr_mean)) ** 2))

    r_cum = params["r0_mohm"]
    dr_yr, rcum_yr, e_bess = {}, {}, {}
    for yr in YEARS:
        r, w = rainflow_4pt(fy_socs[yr])
        dr = alpha * fy_scale * float(np.sum(w * (r ** beta)))
        r_cum += dr
        dr_yr[yr] = dr
        rcum_yr[yr] = r_cum
        e_bess[yr] = params["n_racks_fy"][yr] * (r_cum * 1e-3) * (params["i_rms_fy"][yr] ** 2) * params["hours_per_year"] / 1.0e9

    return {"alpha": alpha, "beta": beta, "r2": r2, "delta_r_yr_mohm": dr_yr, "r_cum_yr_mohm": rcum_yr, "ebess_gwh": e_bess}


def run_reopener_pipeline(input_dir: pathlib.Path) -> dict:
    etl = load_operational_etl(input_dir)
    params = read_outlook(input_dir)
    tmp_dir = pathlib.Path(tempfile.mkdtemp(prefix="tvec_repro_"))
    try:
        manifest = etl.run_staging(input_dir, tmp_dir)
        assert manifest["validation_passed"], "Operational ETL validation checks failed"

        faults_by_fdr: Dict[str, List[float]] = {fid: [] for fid in params["feeders"]}
        fault_mwh_list: List[float] = []
        with (tmp_dir / "staged_mv_fault_events.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                faults_by_fdr[row["feeder_id"]].append(float(row["event_hour_since_2025"]))
                fault_mwh_list.append(float(row["fault_energy_mwh"]))
        feeder_events = [np.sort(np.array(faults_by_fdr[fid], dtype=float)) for fid in params["feeders"]]
        fault_mwh = np.array(fault_mwh_list, dtype=float)
        assert len(fault_mwh) == 7695, f"Expected 7,695 staged faults, got {len(fault_mwh)}"

        t_p, i_p = [], []
        with (tmp_dir / "staged_harmonic_polls.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                t_p.append(float(row["poll_hour_since_2025"]))
                i_p.append(float(row["current_amps"]))
        t_polls = np.array(t_p, dtype=float)
        i_obs = np.array(i_p, dtype=float)
        ord_p = np.argsort(t_polls)
        t_polls, i_obs = t_polls[ord_p], i_obs[ord_p]
        assert len(t_polls) == 8400, f"Expected 8,400 staged harmonic polls, got {len(t_polls)}"

        soc_map: Dict[str, List[Tuple[int, float]]] = {}
        with (tmp_dir / "staged_bess_soc_telemetry.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                soc_map.setdefault(row["rack_id"], []).append((int(row["interval_idx"]), float(row["soc_frac"])))
        rack_ids = sorted(soc_map.keys())
        rack_socs = [np.array([v for _, v in sorted(soc_map[r])], dtype=float) for r in rack_ids]
        assert sum(len(a) for a in rack_socs) == 27648, "Expected 27,648 staged BESS SoC rows"

        eis_map: Dict[str, Dict[int, float]] = {r: {} for r in rack_ids}
        with (tmp_dir / "staged_bess_eis_tests.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                eis_map[row["rack_id"]][int(row["test_year"])] = float(row["delta_r_mohm"])
        rack_dr = np.array([[eis_map[r][2025], eis_map[r][2026], eis_map[r][2027]] for r in rack_ids], dtype=float)
        assert rack_dr.shape == (48, 3), f"Expected 48x3 EIS matrix, got {rack_dr.shape}"

        fy_map: Dict[str, List[Tuple[int, float]]] = {yr: [] for yr in YEARS}
        with (tmp_dir / "staged_bess_fy_dispatch.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                fy_map[row["fiscal_year"]].append((int(row["interval_idx"]), float(row["fleet_soc_frac"])))
        fy_socs = {yr: np.array([v for _, v in sorted(fy_map[yr])], dtype=float) for yr in YEARS}
        assert sum(len(a) for a in fy_socs.values()) == 23040, "Expected 23,040 staged FY dispatch rows"

        s1 = fit_hawkes_cascades(feeder_events, fault_mwh, params)
        s2 = fit_unaliased_eddy(t_polls, i_obs, params)
        s3 = fit_bess_rainflow(rack_socs, rack_dr, fy_socs, params)

        ulr = {}
        for yr in YEARS:
            num = s1["ecascade_gwh"][yr] + s2["eeddy_gwh"][yr] + s3["ebess_gwh"][yr] + params["e_core_fixed_gwh"]
            den = params["gross_sales_gwh"][yr] - s1["ecascade_gwh"][yr]
            ulr[yr] = 100.0 * num / den

        trigger_year = next((yr for yr in YEARS if ulr[yr] >= params["ulr_ceiling_pct"]), "NO_REOPENER")
        assert trigger_year == "FY2029", f"Unexpected trigger year: {trigger_year}"

        return {
            "organisation": "Torrens Valley Energy Co-operative Ltd",
            "schedule": "TVEC-ULR-2028",
            "as_of": "2028-02-14",
            "first_reopener_year": trigger_year,
            "ulr_ceiling_pct": params["ulr_ceiling_pct"],
            "staged_counts": {k: int(v["staged_rows"]) for k, v in manifest["streams"].items()},
            "mv_fault_cascades": s1,
            "harmonic_eddy_loss": s2,
            "bess_impedance_fatigue": s3,
            "ulr_pct": ulr,
        }
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Reproduce Torrens Valley FY2028-FY2031 ULR reopener figures from raw exports.")
    ap.add_argument("--input-dir", type=pathlib.Path, default=pathlib.Path("."), help="Directory holding raw operational exports")
    ap.add_argument("--output-json", type=pathlib.Path, default=None, help="Optional JSON summary output path")
    ap.add_argument("--quiet", action="store_true", help="Suppress console summary")
    args = ap.parse_args(argv)

    result = run_reopener_pipeline(args.input_dir)
    if args.output_json:
        args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    if not args.quiet:
        print("=== Torrens Valley Energy Co-operative Ltd -- Schedule TVEC-ULR-2028 ===")
        print(f"Determination: First statutory reopener trigger year = {result['first_reopener_year']} (ceiling {result['ulr_ceiling_pct']:.2f}%)")
        print(f"MV Fault Cascades: eta = {result['mv_fault_cascades']['eta']:.4f}, Fano_168 = {result['mv_fault_cascades']['fano_168']:.2f}")
        print(f"Harmonic Eddy Slew: E[(dI/dt)^2] = {result['harmonic_eddy_loss']['slew_ms_a2hr2']:,.1f} A^2/hr^2, R^2 = {result['harmonic_eddy_loss']['r2']:.4f}")
        print(f"BESS Rainflow Fatigue: beta = {result['bess_impedance_fatigue']['beta']:.3f}, R^2 = {result['bess_impedance_fatigue']['r2']:.4f}, FY2031 Delta R = {result['bess_impedance_fatigue']['delta_r_yr_mohm']['FY2031']:.2f} mOhm")
        for yr in YEARS:
            print(
                f"  {yr}: E_cascade = {result['mv_fault_cascades']['ecascade_gwh'][yr]:6.2f} GWh | "
                f"E_eddy = {result['harmonic_eddy_loss']['eeddy_gwh'][yr]:5.2f} GWh | "
                f"E_bess = {result['bess_impedance_fatigue']['ebess_gwh'][yr]:6.2f} GWh | "
                f"ULR = {result['ulr_pct'][yr]:5.2f}%"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
