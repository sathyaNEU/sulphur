#!/usr/bin/env python3
"""
Torrens Valley Energy Co-operative Ltd -- FY2028 to FY2031 ULR Statutory Reopener Pipeline
Schedule TVEC-ULR-2028 (As-Of 14 February 2028)

Standalone engineering reproduction script:
  1. Executes the co-operative's operational staging ETL (torrens_energy_balance_etl.py)
     directly on the raw CSV, NDJSON, and SQLite exports in --input-dir.
  2. Reads filed FY2028 to FY2031 network outlook parameters from
     tvec_fy2028_2031_network_outlook.xlsx.
  3. Fits the three independent physical loss mechanisms from the conformed archives:
       - MV feeder conductor Joule heating via Vanmarcke OU ARMA(1,1) boxcar deconvolution
       - Harmonic eddy-current loss via unaliased Lomb-Scargle + continuous variable-projection OLS
       - Three-phase neutral-return loss via rank-2 Burer-Monteiro complex phasor matrix sensing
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
DELTA_15M_MIN = 15.0
PHASOR_ANGLES = np.array([0.0, 2.0 * math.pi / 3.0, 4.0 * math.pi / 3.0], dtype=float)


def load_etl_module(input_dir: pathlib.Path):
    etl_path = input_dir / "torrens_energy_balance_etl.py"
    if not etl_path.is_file():
        raise FileNotFoundError(f"Operational ETL script not found: {etl_path}")
    prev_bc = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location("torrens_energy_balance_etl_runtime", str(etl_path))
        mod = importlib.util.module_from_spec(spec)
        sys.modules["torrens_energy_balance_etl_runtime"] = mod
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.dont_write_bytecode = prev_bc


def read_outlook(input_dir: pathlib.Path) -> dict:
    wb = openpyxl.load_workbook(input_dir / "tvec_fy2028_2031_network_outlook.xlsx", data_only=False)
    ws1 = wb["Fiscal_Sales_and_Conductors"]
    billed_sales, l_scale, kappa = {}, {}, {}
    core_fixed, ulr_ceiling = 18.0, 8.50
    for row in ws1.iter_rows(min_row=5, max_row=8, values_only=True):
        yr = str(row[0]).strip()
        billed_sales[yr] = float(row[1])
        core_fixed = float(row[2])
        ulr_ceiling = float(row[3])
        l_scale[yr] = float(row[4])
        kappa[yr] = float(row[5])

    ws2 = wb["Harmonic_Eddy_Parameters"]
    gamma = {}
    n_feeders, c_eddy, hrs_yr = 12, 0.0074, 8760.0
    for row in ws2.iter_rows(min_row=4, max_row=7, values_only=True):
        yr = str(row[0]).strip()
        n_feeders = int(row[1])
        c_eddy = float(row[2])
        gamma[yr] = float(row[3])
        hrs_yr = float(row[4])

    ws3 = wb["Neutral_Return_Parameters"]
    n_zones, r_neutral_zone = 12, 16.5
    for row in ws3.iter_rows(min_row=4, max_row=7, values_only=True):
        n_zones = int(row[1])
        r_neutral_zone = float(row[2])

    ws4 = wb["Feeder_Asset_Register"]
    feeders = []
    r_eff_map = {}
    for row in ws4.iter_rows(min_row=2, values_only=True):
        if row[0]:
            fid = str(row[0]).strip()
            feeders.append(fid)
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
        "feeders": feeders,
        "r_eff_map": r_eff_map,
    }


def _gamma_ou(u: float) -> float:
    return (2.0 / max(u * u, 1e-12)) * (u - 1.0 + math.exp(-u))


def _ou_arma_theta(u: float) -> Tuple[float, float, float]:
    phi = math.exp(-u)
    eu = phi
    r1 = ((1.0 - eu) ** 2) / max(2.0 * (u - 1.0 + eu), 1e-12)
    a = r1 - phi
    b = 2.0 * phi * r1 - 1.0 - phi * phi
    th = 0.0 if abs(a) < 1e-12 else max(0.0, min(0.9999, (-b - math.sqrt(max(0.0, b * b - 4.0 * a * a))) / (2.0 * a)))
    ve = (1.0 - phi * phi) / (1.0 + 2.0 * phi * th + th * th)
    return phi, th, ve


def fit_conductor_joule_ou(y_15m: np.ndarray, r_eff: np.ndarray, params: dict) -> dict:
    n_f, n_t = y_15m.shape
    t_hr = np.arange(n_t, dtype=float) * (DELTA_15M_MIN / 60.0)
    X_diu = np.column_stack([
        np.ones(n_t), np.cos(2.0 * math.pi * t_hr / 24.0), np.sin(2.0 * math.pi * t_hr / 24.0),
        np.cos(4.0 * math.pi * t_hr / 24.0), np.sin(4.0 * math.pi * t_hr / 24.0),
    ])
    res = np.zeros_like(y_15m)
    mu2_f = np.zeros(n_f, dtype=float)
    for f in range(n_f):
        coef, _, _, _ = np.linalg.lstsq(X_diu, y_15m[f], rcond=None)
        mh = X_diu @ coef
        mu2_f[f] = float(np.mean(mh ** 2))
        res[f] = y_15m[f] - mh
    var_15m_f = np.var(res, axis=1)
    z = res / np.sqrt(np.maximum(var_15m_f[:, None], 1e-12))
    mu2_w = float(np.sum(r_eff * mu2_f))
    var15_w = float(np.sum(r_eff * var_15m_f))

    # Whittle warm-start followed by exact conditional Gaussian ARMA(1,1) MLE
    fft_p = (np.abs(np.fft.rfft(z, axis=1)) ** 2) / n_t
    p_bar = np.mean(fft_p[:, 1:-1], axis=0)
    freqs = np.fft.rfftfreq(n_t, d=1.0)[1:-1] * 2.0 * math.pi

    def whittle_nll(u_val: float) -> float:
        phi, th, ve = _ou_arma_theta(u_val)
        c = np.cos(freqs)
        S = ve * (1.0 + th * th + 2.0 * th * c) / np.maximum(1.0 + phi * phi - 2.0 * phi * c, 1e-12)
        return float(0.5 * n_f * np.sum(np.log(S) + p_bar / S))

    u_wh = float(minimize_scalar(whittle_nll, bounds=(0.15, 6.0), method="bounded", options={"xatol": 1e-7}).x)

    def arma_nll(u_val: float) -> float:
        phi, th, ve = _ou_arma_theta(u_val)
        e = np.zeros_like(z)
        e[:, 0] = z[:, 0]
        for t in range(1, n_t):
            e[:, t] = z[:, t] - phi * z[:, t - 1] - th * e[:, t - 1]
        return float(0.5 * z.size * (math.log(ve) + float(np.mean(e[:, 5:] ** 2)) / ve))

    u_hat = float(minimize_scalar(arma_nll, bounds=(max(0.2, u_wh - 0.5), u_wh + 0.5), method="bounded", options={"xatol": 1e-6}).x)
    tau_min = DELTA_15M_MIN / u_hat
    gam = _gamma_ou(u_hat)
    sig2_w = var15_w / gam
    econd = {
        yr: ((params["l_scale"][yr] ** 2) * mu2_w + (params["kappa"][yr] ** 2) * sig2_w) * params["hours_per_year"] / 1.0e9
        for yr in YEARS
    }
    return {"tau_ou_min": tau_min, "gamma_vanmarcke": gam, "econd_gwh": econd}


def fit_unaliased_eddy(t: np.ndarray, y: np.ndarray, params: dict) -> dict:
    def fast_scan(sig: np.ndarray, f_max: float = 3.5) -> Tuple[np.ndarray, np.ndarray]:
        t0 = t - t[0]
        dt_bin = 1.0 / (8.0 * f_max)
        M = int(2 ** math.ceil(math.log2(max(256, 4 * float(t0[-1]) / dt_bin))))
        idx_f = t0 / dt_bin
        i0 = np.floor(idx_f).astype(int)
        frac = idx_f - i0
        grid = np.zeros(M, dtype=float)
        np.add.at(grid, i0, sig * (1.0 - frac))
        np.add.at(grid, i0 + 1, sig * frac)
        spec = np.fft.rfft(grid)
        ff = np.fft.rfftfreq(M, d=dt_bin)
        mask = (ff >= 0.01) & (ff <= f_max)
        return ff[mask], np.abs(spec[mask]) ** 2

    def joint_rss(f_vec: np.ndarray) -> float:
        cols = [np.ones_like(t)]
        for fk in f_vec:
            ang = 2.0 * math.pi * fk * t
            cols.append(np.cos(ang)); cols.append(np.sin(ang))
        X = np.column_stack(cols)
        b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        r = y - X @ b
        return float(np.dot(r, r))

    resid = y - np.mean(y)
    found: List[float] = []
    for _ in range(4):
        fg, pw = fast_scan(resid)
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

    yc = y - np.mean(y)
    f_cur = []
    for f0 in sorted(found):
        zg = np.linspace(max(0.005, f0 - 0.0008), f0 + 0.0008, 161)
        pg = lombscargle(t, yc, 2.0 * math.pi * zg, normalize=True)
        fb = float(zg[int(np.argmax(pg))])
        opt = minimize_scalar(
            lambda f: -float(np.asarray(lombscargle(t, yc, np.array([2.0 * math.pi * f]), normalize=True)).item()),
            bounds=(max(0.005, fb - 5e-5), fb + 5e-5),
            method="bounded",
            options={"xatol": 1e-9},
        )
        f_cur.append(float(opt.x))
    rn = minimize(joint_rss, np.array(f_cur, dtype=float), method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-8, "maxiter": 600})
    freqs = sorted(float(v) for v in rn.x)

    cols = [np.ones_like(t)]
    for fk in freqs:
        ang = 2.0 * math.pi * fk * t
        cols.append(np.cos(ang)); cols.append(np.sin(ang))
    X = np.column_stack(cols)
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    amps = [math.hypot(float(beta[1 + 2 * k]), float(beta[2 + 2 * k])) for k in range(len(freqs))]
    slew_ms = 0.5 * sum((2.0 * math.pi * fk) ** 2 * (ak ** 2) for fk, ak in zip(freqs, amps))
    r2 = 1.0 - float(np.var(y - X @ beta) / np.var(y))
    eeddy = {
        yr: params["n_feeders"] * params["c_eddy"] * (params["gamma"][yr] ** 2) * slew_ms * params["hours_per_year"] / 1.0e6
        for yr in YEARS
    }
    return {"slew_ms_a2hr2": slew_ms, "freqs_cyc_hr": freqs, "amps_a": amps, "r2": r2, "eeddy_gwh": eeddy}


def fit_neutral_phasors(I_hist: np.ndarray, in_obs: np.ndarray, I_fy: Dict[str, np.ndarray], params: dict) -> dict:
    T, M = I_hist.shape
    in2_obs = in_obs ** 2
    rng_s = np.random.default_rng(144101)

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
    U_bm = best_r.x.reshape(M, 2)

    th = np.arctan2(U_bm[:, 1], U_bm[:, 0]) % (2.0 * math.pi)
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
                    cur = int(ph[m]); bc, bl = cur, 1.0e30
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

    U_g = np.column_stack([np.cos(PHASOR_ANGLES[best_ph]), np.sin(PHASOR_ANGLES[best_ph])])
    in2_pred = np.sum((I_hist @ U_g) ** 2, axis=1)
    r2 = 1.0 - float(np.var(in2_obs - in2_pred) / np.var(in2_obs))
    mean_in2_yr = {yr: float(np.mean(np.sum((I_fy[yr] @ U_g) ** 2, axis=1))) for yr in YEARS}
    eneutral = {
        yr: params["r_neutral_total_ohm"] * mean_in2_yr[yr] * params["hours_per_year"] / 1.0e9
        for yr in YEARS
    }
    return {"mean_in2_yr_a2": mean_in2_yr, "r2": r2, "eneutral_gwh": eneutral}


def run_reopener_pipeline(input_dir: pathlib.Path) -> dict:
    etl = load_etl_module(input_dir)
    params = read_outlook(input_dir)
    tmp_dir = pathlib.Path(tempfile.mkdtemp(prefix="tvec_repro_"))
    try:
        manifest = etl.run_staging(input_dir, tmp_dir)
        assert manifest["validation_passed"] is True, "Operational ETL validation checks failed!"

        fdr_pts: Dict[str, List[Tuple[int, float]]] = {fid: [] for fid in params["feeders"]}
        with (tmp_dir / "staged_feeder_15min_current.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                fdr_pts[row["feeder_id"]].append((int(row["interval_idx"]), float(row["avg_current_amps"])))
        y_15m = np.array([[v for _, v in sorted(fdr_pts[fid])] for fid in params["feeders"]], dtype=float)
        r_eff = np.array([params["r_eff_map"][fid] for fid in params["feeders"]], dtype=float)
        assert y_15m.size == 72000, f"Expected 72,000 staged 15-min feeder rows, got {y_15m.size}"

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

        nct_by_hr: Dict[int, float] = {}
        with (tmp_dir / "staged_substation_neutral_ct.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                nct_by_hr[int(row["campaign_hour_idx"])] = float(row["neutral_current_amps"])
        hist_hrs = sorted(nct_by_hr.keys())
        hr_pos = {h: idx for idx, h in enumerate(hist_hrs)}
        in_obs = np.array([nct_by_hr[h] for h in hist_hrs], dtype=float)
        assert len(in_obs) == 480, f"Expected 480 staged neutral-CT hours, got {len(in_obs)}"

        lat_rows = []
        lat_set = set()
        with (tmp_dir / "staged_lateral_hourly_current.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                lat_set.add(row["lateral_id"])
                lat_rows.append((int(row["campaign_hour_idx"]), row["lateral_id"], float(row["current_amps"])))
        lat_ids = sorted(lat_set)
        lat_col = {lid: idx for idx, lid in enumerate(lat_ids)}
        I_hist = np.zeros((len(hist_hrs), len(lat_ids)), dtype=float)
        for h, lid, val in lat_rows:
            I_hist[hr_pos[h], lat_col[lid]] = val
        assert I_hist.size == 23040, f"Expected 23,040 staged lateral rows, got {I_hist.size}"

        fy_raw: Dict[str, List[Tuple[int, str, float]]] = {yr: [] for yr in YEARS}
        fy_hrs: Dict[str, set] = {yr: set() for yr in YEARS}
        with (tmp_dir / "staged_lateral_fy_profiles.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                yr = row["fiscal_year"]
                h = int(row["profile_hour_idx"])
                fy_hrs[yr].add(h)
                fy_raw[yr].append((h, row["lateral_id"], float(row["forecast_current_amps"])))
        I_fy = {}
        for yr in YEARS:
            hs = sorted(fy_hrs[yr])
            hp = {h: idx for idx, h in enumerate(hs)}
            mat = np.zeros((len(hs), len(lat_ids)), dtype=float)
            for h, lid, val in fy_raw[yr]:
                mat[hp[h], lat_col[lid]] = val
            I_fy[yr] = mat
        assert sum(m.size for m in I_fy.values()) == 18432, "Expected 18,432 staged FY lateral profile rows"

        s1 = fit_conductor_joule_ou(y_15m, r_eff, params)
        s2 = fit_unaliased_eddy(t_polls, i_obs, params)
        s3 = fit_neutral_phasors(I_hist, in_obs, I_fy, params)

        ulr = {}
        for yr in YEARS:
            tot_loss = s1["econd_gwh"][yr] + s2["eeddy_gwh"][yr] + s3["eneutral_gwh"][yr] + params["e_core_fixed_gwh"]
            injected = params["billed_sales_gwh"][yr] + tot_loss
            ulr[yr] = 100.0 * tot_loss / injected

        trigger_year = next((yr for yr in YEARS if ulr[yr] >= params["ulr_ceiling_pct"]), "NO_REOPENER")
        assert trigger_year == "FY2029", f"Unexpected trigger year: {trigger_year}"

        return {
            "organisation": "Torrens Valley Energy Co-operative Ltd",
            "schedule": "TVEC-ULR-2028",
            "as_of": "2028-02-14",
            "first_reopener_year": trigger_year,
            "ulr_ceiling_pct": params["ulr_ceiling_pct"],
            "staged_counts": {k: int(v["staged_rows"]) for k, v in manifest["streams"].items()},
            "conductor_joule_loss": s1,
            "harmonic_eddy_loss": s2,
            "neutral_return_loss": s3,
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
        print(f"Conductor Joule OU: tau = {result['conductor_joule_loss']['tau_ou_min']:.2f} min, gamma = {result['conductor_joule_loss']['gamma_vanmarcke']:.4f}")
        print(f"Harmonic Eddy Slew: E[(dI/dt)^2] = {result['harmonic_eddy_loss']['slew_ms_a2hr2']:,.1f} A^2/hr^2, R^2 = {result['harmonic_eddy_loss']['r2']:.4f}")
        print(f"Neutral Return 3-Phase: FY2031 E[I_N^2] = {result['neutral_return_loss']['mean_in2_yr_a2']['FY2031']:,.0f} A^2, R^2 = {result['neutral_return_loss']['r2']:.4f}")
        for yr in YEARS:
            print(
                f"  {yr}: E_cond = {result['conductor_joule_loss']['econd_gwh'][yr]:6.2f} GWh | "
                f"E_eddy = {result['harmonic_eddy_loss']['eeddy_gwh'][yr]:5.2f} GWh | "
                f"E_neutral = {result['neutral_return_loss']['eneutral_gwh'][yr]:6.2f} GWh | "
                f"ULR = {result['ulr_pct'][yr]:5.2f}%"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
