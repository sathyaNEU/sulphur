#!/usr/bin/env python3
"""
Nordfjord Kraftsamband AS -- Winter 2028/29 Peak-Shaving Certification Rebuild Script
=====================================================================================
Recommended Commitment Band: COMMIT_REDUCED (200 MW, ACR_2029 = 1.1224)

Reproduces every Winter 2028/29 bilateral peak-shaving underwriting figure directly
from the raw operational exports (directory or target.zip) by invoking the station
conformation pipeline (nordfjord_legacy_scada_etl.py) and executing all three
independent estimation stages:
  1. Hydraulic round-trip efficiency eta_rt (Lewbel 2-step heteroskedasticity GMM on 2,160 shifts)
  2. Uniform Marginal Clearing M_capture & cost spread (Krasnokutskaya Pairwise-ECF deconvolution)
  3. Firm turbine availability A_firm (forward-looking Rust Logit NFXP Bellman MLE)

Usage:
    python3 nordfjord_psh_winter2029_etl.py --input-dir <raw_dir_or_zip>
    python3 nordfjord_psh_winter2029_etl.py --input-dir <raw_dir_or_zip> --json-out summary.json --check
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from scipy import optimize, special, stats

HEAD_REF_M = 420.0
SHIFTS_PER_DAY = 2
TARGET_BLOCK_GWH = 250.0
N_RIVALS_2029 = 5
N_STATES = 20
BETA_DISC = 0.96
OH_DOWNTIME = 0.76
FORCED_BASE = 0.004
FORCED_SLOPE = 0.003
LAM_HIST = 1.0
LAM_W29 = 5.4
P_W29_PROBS = (0.10, 0.35, 0.35, 0.20)
ACR_FLOORS = (1.04, 1.19)

EXPECTED_TARGETS = {
    "commitment_band": "COMMIT_REDUCED",
    "s1_eta_rt": 0.748744,
    "s2_m_capture": 2.098561,
    "s2_rival_cost_range_nok_mwh": 291.996,
    "s3_a_firm": 0.714325,
    "acr_2029": 1.122407,
    "g1_energy_spread_cov": 1.571284,
    "g2_firm_capture_yield": 1.499054
}


def _resolve_raw_dir(raw_input: str) -> Tuple[Path, Path | None]:
    p = Path(raw_input).expanduser().resolve()
    if p.is_dir():
        return p, None
    if p.is_file() and p.suffix.lower() == ".zip":
        td = Path(tempfile.mkdtemp(prefix="nk_repro_zip_"))
        with zipfile.ZipFile(p, "r") as zf:
            zf.extractall(td)
        if not (td / "nordfjord_legacy_scada_etl.py").is_file():
            subs = [d for d in td.iterdir() if d.is_dir()]
            if len(subs) == 1 and (subs[0] / "nordfjord_legacy_scada_etl.py").is_file():
                return subs[0], td
        return td, td
    raise FileNotFoundError(f"Cannot resolve raw input path: {raw_input}")


def run_conformation(raw_dir: Path, staged_dir: Path) -> dict:
    etl_path = raw_dir / "nordfjord_legacy_scada_etl.py"
    if not etl_path.is_file():
        raise FileNotFoundError(f"Missing station ETL script: {etl_path}")
    subprocess.run(
        [sys.executable, str(etl_path), "--input-dir", str(raw_dir), "--output-dir", str(staged_dir), "--quiet"],
        check=True,
    )
    return json.loads((staged_dir / "conformation_audit_report.json").read_text(encoding="utf-8"))


def estimate_stage1_hydraulic(staged_dir: Path) -> dict:
    sh_rows = sorted(
        csv.DictReader(open(staged_dir / "conformed_station_shifts.csv", encoding="utf-8")),
        key=lambda r: (r["operating_date"], 0 if r["shift_code"] == "S1_NIGHT" else 1),
    )
    sh_sn: Dict[Tuple[str, str], Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    with open(staged_dir / "conformed_statnett_hourly.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            k = (r["operating_date"], r["shift_code"])
            sh_sn[k]["precip"].append(float(r["precip_bergen_mm"]))
            sh_sn[k]["fill"].append(float(r["hydro_reservoir_fill_pct"]))
            sh_sn[k]["v_wind"].append(float(r["wind_imbalance_mw"]))
            sh_sn[k]["v_ramp"].append(float(r["intertie_flow_ramp_mw"]))
            sh_sn[k]["v_sprd"].append(float(r["no5_continental_spread_delta_nok"]))

    n = len(sh_rows)
    Y = np.array([float(r["net_output_mwh"]) for r in sh_rows])
    D = np.array([float(r["e_pump_mwh"]) for r in sh_rows])
    is_day = np.array([float(r["is_day_shift"]) for r in sh_rows])
    head = np.array([float(r["head_m"]) - HEAD_REF_M for r in sh_rows])
    month = np.array([int(r["month"]) - 1 for r in sh_rows], dtype=int)
    precip = np.array([float(np.mean(sh_sn[(r["operating_date"], r["shift_code"])]["precip"])) for r in sh_rows])
    fill = np.array([float(np.mean(sh_sn[(r["operating_date"], r["shift_code"])]["fill"])) - 60.0 for r in sh_rows])
    Z_sd = np.column_stack([
        [float(np.std(sh_sn[(r["operating_date"], r["shift_code"])]["v_wind"], ddof=1)) for r in sh_rows],
        [float(np.std(sh_sn[(r["operating_date"], r["shift_code"])]["v_ramp"], ddof=1)) for r in sh_rows],
        [float(np.std(sh_sn[(r["operating_date"], r["shift_code"])]["v_sprd"], ddof=1)) for r in sh_rows],
    ])

    M_dum = np.eye(12)[month][:, 1:]
    X_ctrl = np.column_stack([np.ones(n), is_day, head, precip, fill, M_dum])
    QX, _ = np.linalg.qr(X_ctrl)
    e1 = D - QX @ (QX.T @ D)
    e2 = Y - QX @ (QX.T @ Y)

    Z_sq = (Z_sd / np.mean(Z_sd, axis=0, keepdims=True)) ** 2
    Z_sq_t = Z_sq - QX @ (QX.T @ Z_sq)
    W = Z_sq_t * e1[:, None]
    W = W - W.mean(axis=0)

    # First-stage Lewbel 2SLS + 2-step efficient GMM
    e1h = W @ np.linalg.lstsq(W, e1, rcond=None)[0]
    f_lew = float((np.sum(e1h ** 2) / 3.0) / (np.sum((e1 - e1h) ** 2) / (n - X_ctrl.shape[1] - 3)))
    eta_2sls = float((e1h @ e2) / (e1h @ e1))
    r_2sls = e2 - eta_2sls * e1
    g_2sls = W * r_2sls[:, None]
    S_inv = np.linalg.inv((g_2sls.T @ g_2sls) / n)
    Av = (W.T @ e1) / n
    Bv = (W.T @ e2) / n
    eta_rt = float((Av @ S_inv @ Bv) / (Av @ S_inv @ Av))

    r_gmm = e2 - eta_rt * e1
    mg = (W.T @ r_gmm) / n
    gg = W * r_gmm[:, None]
    j_stat = float(n * mg @ np.linalg.inv((gg.T @ gg) / n) @ mg)
    j_p = float(1.0 - stats.chi2.cdf(j_stat, df=2))

    b_nat = np.linalg.lstsq(X_ctrl, Y - eta_rt * D, rcond=None)[0]
    X_ref = X_ctrl.copy()
    X_ref[:, 2] = 0.0
    e_nat_day = float(SHIFTS_PER_DAY * np.mean(X_ref @ b_nat))
    return {
        "eta_rt": eta_rt,
        "e_nat_mwh_day": e_nat_day,
        "pump_req_gwh": TARGET_BLOCK_GWH / eta_rt,
        "lewbel_first_stage_f": f_lew,
        "hansen_j_p": j_p,
    }


def _ipv_bid_map(xg: np.ndarray, Sx: np.ndarray, N: int) -> np.ndarray:
    SN = np.maximum(Sx ** (N - 1), 1e-300)
    dx = np.diff(xg)
    tail = np.zeros_like(xg)
    tail[:-1] = np.cumsum((0.5 * (SN[:-1] + SN[1:]) * dx)[::-1])[::-1]
    return xg + tail / SN


def estimate_stage2_clearing(staged_dir: Path) -> dict:
    by_auc: Dict[Tuple[int, str], List[float]] = defaultdict(list)
    with open(staged_dir / "conformed_reserve_auctions.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            by_auc[(int(r["n_competing"]), r["auction_id"])].append(float(r["bid_nok_mwh"]))

    auctions = {n: np.array([v for (nb, _), v in sorted(by_auc.items()) if nb == n], dtype=float) for n in (3, 4, 5)}
    p_pump = np.array([
        float(r["pump_price_nok_mwh"])
        for r in csv.DictReader(open(staged_dir / "conformed_offpeak_prices.csv", encoding="utf-8"))
        if int(r["is_winter_offpeak"]) == 1
    ])
    p_pump_mean = float(np.mean(p_pump))

    u_ecf = np.linspace(0.5, 8.0, 16)
    emp_ecf: Dict[int, np.ndarray] = {}
    for N in (3, 4, 5):
        lB = np.log(auctions[N])
        diffs = np.concatenate([lB[:, i] - lB[:, j] for i in range(N) for j in range(i + 1, N)])
        emp_ecf[N] = np.mean(np.cos(np.outer(u_ecf, diffs)), axis=1)

    def obj(log_sx: float) -> float:
        sx = math.exp(log_sx)
        xg = np.exp(np.linspace(-4.5 * sx, 4.5 * sx, 1000))
        fx = stats.lognorm.pdf(xg, s=sx)
        Sx = stats.norm.sf(np.log(xg) / sx)
        err = 0.0
        for N in (3, 4, 5):
            lbm = np.log(_ipv_bid_map(xg, Sx, N))
            cu = np.trapezoid(np.cos(np.outer(u_ecf, lbm)) * fx[None, :], xg, axis=1)
            su = np.trapezoid(np.sin(np.outer(u_ecf, lbm)) * fx[None, :], xg, axis=1)
            err += float(np.mean((cu ** 2 + su ** 2 - emp_ecf[N]) ** 2))
        return err

    sx_hat = math.exp(float(optimize.minimize_scalar(obj, bounds=(math.log(0.08), math.log(0.55)), method="bounded").x))
    xg = np.exp(np.linspace(-4.5 * sx_hat, 4.5 * sx_hat, 2000))
    fx = stats.lognorm.pdf(xg, s=sx_hat)
    Sx = stats.norm.sf(np.log(xg) / sx_hat)
    ea_hat = float(np.mean([
        float(np.mean(auctions[N])) / float(np.trapezoid(_ipv_bid_map(xg, Sx, N) * fx, xg))
        for N in (3, 4, 5)
    ]))
    e_c15 = float(ea_hat * np.trapezoid(xg * float(N_RIVALS_2029) * (Sx ** (N_RIVALS_2029 - 1)) * fx, xg))
    e_rng = float(ea_hat * np.trapezoid(xg * float(N_RIVALS_2029) * ((1.0 - Sx) ** (N_RIVALS_2029 - 1) - Sx ** (N_RIVALS_2029 - 1)) * fx, xg))
    return {
        "e_c15_nok_mwh": e_c15,
        "p_pump_offpeak_nok_mwh": p_pump_mean,
        "m_capture": e_c15 / p_pump_mean,
        "rival_cost_range_nok_mwh": e_rng,
    }


def _make_wear_matrix(probs: Tuple[float, ...]) -> np.ndarray:
    P = np.zeros((N_STATES, N_STATES), dtype=float)
    for x in range(N_STATES):
        for dx, pr in enumerate(probs):
            P[x, min(N_STATES - 1, x + dx)] += pr
    return P


def _solve_bellman_logit(theta1: float, rc: float, P: np.ndarray, lam: float) -> np.ndarray:
    xa = np.arange(N_STATES, dtype=float)
    u0 = -lam * theta1 * xa
    u1 = np.full(N_STATES, -rc, dtype=float)
    ev = np.zeros(N_STATES, dtype=float)
    for _ in range(1200):
        v0 = u0 + BETA_DISC * (P @ ev)
        v1 = u1 + BETA_DISC * (P[0] @ ev)
        m = np.maximum(v0, v1)
        ev_new = m + np.log(np.exp(v0 - m) + np.exp(v1 - m))
        if np.max(np.abs(ev_new - ev)) < 1e-12:
            ev = ev_new
            break
        ev = ev_new
    v0 = u0 + BETA_DISC * (P @ ev)
    v1 = u1 + BETA_DISC * (P[0] @ ev)
    return special.expit(v1 - v0)


def estimate_stage3_overhaul(staged_dir: Path) -> dict:
    rows = list(csv.DictReader(open(staged_dir / "conformed_turbine_panel.csv", encoding="utf-8")))
    cls = np.array([int(r["class_idx"]) for r in rows])
    x = np.array([int(r["wear_state_x"]) for r in rows])
    d = np.array([int(r["overhaul_decision_d"]) for r in rows], dtype=float)
    xn = np.array([int(r["next_wear_state_x"]) for r in rows])

    def _est_P(c_i: int) -> np.ndarray:
        m = (cls == c_i) & (d == 0) & (x <= 17)
        dx = np.clip(xn[m] - x[m], 0, 2)
        cnt = np.bincount(dx, minlength=3).astype(float)
        return _make_wear_matrix(tuple(float(v / cnt.sum()) for v in cnt))

    P_slow, P_fast = _est_P(0), _est_P(1)
    P_w29 = _make_wear_matrix(P_W29_PROBS)
    x0, d0 = x[cls == 0], d[cls == 0]
    x1, d1 = x[cls == 1], d[cls == 1]

    def nll(w: np.ndarray) -> float:
        th, rc = math.exp(float(w[0])), math.exp(float(w[1]))
        p0 = np.clip(_solve_bellman_logit(th, rc, P_slow, LAM_HIST)[x0], 1e-12, 1.0 - 1e-12)
        p1 = np.clip(_solve_bellman_logit(th, rc, P_fast, LAM_HIST)[x1], 1e-12, 1.0 - 1e-12)
        return float(-np.sum(d0 * np.log(p0) + (1.0 - d0) * np.log(1.0 - p0))
                     - np.sum(d1 * np.log(p1) + (1.0 - d1) * np.log(1.0 - p1)))

    res = optimize.minimize(nll, [math.log(0.30), math.log(10.0)], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6})
    th_hat, rc_hat = math.exp(float(res.x[0])), math.exp(float(res.x[1]))

    p_w29 = _solve_bellman_logit(th_hat, rc_hat, P_w29, LAM_W29)
    M = (1.0 - p_w29)[:, None] * P_w29 + p_w29[:, None] * P_w29[0][None, :]
    A = M.T - np.eye(N_STATES)
    A[-1, :] = 1.0
    rhs = np.zeros(N_STATES)
    rhs[-1] = 1.0
    pi = np.linalg.solve(A, rhs)
    pi = np.maximum(pi, 0.0)
    pi /= pi.sum()

    xa = np.arange(N_STATES, dtype=float)
    oh_rate = float(np.sum(pi * p_w29))
    forced_u = float(np.sum(pi * (1.0 - p_w29) * (FORCED_BASE + FORCED_SLOPE * xa)))
    a_firm = 1.0 - (oh_rate * OH_DOWNTIME + forced_u)
    return {
        "a_firm": a_firm,
        "oh_rate_w29": oh_rate,
        "mean_wear_w29": float(np.sum(pi * xa)),
        "theta1_nfxp": th_hat,
        "rc_nfxp": rc_hat,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Reproduce Storevatn Winter 2028/29 peak-shaving certification.")
    ap.add_argument("--input-dir", required=True, help="Raw archive directory or target.zip")
    ap.add_argument("--json-out", default=None, help="Optional path to write JSON summary")
    ap.add_argument("--check", action="store_true", help="Assert exact match against certified figures")
    args = ap.parse_args(argv)

    raw_dir, cleanup_zip = _resolve_raw_dir(args.input_dir)
    try:
        with tempfile.TemporaryDirectory(prefix="nk_repro_staged_") as s_tmp:
            s_dir = Path(s_tmp)
            etl_rep = run_conformation(raw_dir, s_dir)
            s1 = estimate_stage1_hydraulic(s_dir)
            s2 = estimate_stage2_clearing(s_dir)
            s3 = estimate_stage3_overhaul(s_dir)

        g1 = s1["eta_rt"] * s2["m_capture"]
        g2 = s2["m_capture"] * s3["a_firm"]
        acr = s1["eta_rt"] * s2["m_capture"] * s3["a_firm"]
        band = "COMMIT_FULL" if acr >= ACR_FLOORS[1] else ("COMMIT_REDUCED" if acr >= ACR_FLOORS[0] else "DECLINE_MERCHANT")
        block_mw = 320 if band == "COMMIT_FULL" else (200 if band == "COMMIT_REDUCED" else 0)

        out = {
            "commitment_band": band,
            "firm_commitment_mw": block_mw,
            "acr_2029": round(acr, 6),
            "g1_energy_spread_cov": round(g1, 6),
            "g2_firm_capture_yield": round(g2, 6),
            "stage1": s1,
            "stage2": s2,
            "stage3": s3,
            "etl_health": etl_rep["health_summary"],
            "control_totals": etl_rep["control_totals"],
        }
        print(f"RECOMMENDATION: Certify {band} ({block_mw} MW) | ACR_2029 = {acr:.4f} (G1={g1:.4f}, G2={g2:.4f})")
        print(f"  Stage 1: eta_rt = {s1['eta_rt']:.4f} | E_nat = {s1['e_nat_mwh_day']:.1f} MWh/day | Pump req = {s1['pump_req_gwh']:.1f} GWh")
        print(f"  Stage 2: E[C_(1:5)] = {s2['e_c15_nok_mwh']:.2f} NOK/MWh | Spread = {s2['rival_cost_range_nok_mwh']:.1f} NOK/MWh | P_pump = {s2['p_pump_offpeak_nok_mwh']:.2f} NOK/MWh | M_capture = {s2['m_capture']:.4f}")
        print(f"  Stage 3: A_firm = {s3['a_firm']:.4f} | OH_rate = {s3['oh_rate_w29']:.4f} | E[x_W29] = {s3['mean_wear_w29']:.3f}")

        if args.json_out:
            Path(args.json_out).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

        if args.check:
            assert band == EXPECTED_TARGETS["commitment_band"], (band, EXPECTED_TARGETS["commitment_band"])
            for k, val, tol in (
                ("s1_eta_rt", s1["eta_rt"], 1e-4),
                ("s2_m_capture", s2["m_capture"], 1e-4),
                ("s2_rival_cost_range_nok_mwh", s2["rival_cost_range_nok_mwh"], 1e-1),
                ("s3_a_firm", s3["a_firm"], 1e-4),
                ("acr_2029", acr, 1e-4),
                ("g1_energy_spread_cov", g1, 1e-4),
                ("g2_firm_capture_yield", g2, 1e-4),
            ):
                ref = float(EXPECTED_TARGETS[k])
                assert abs(val - ref) <= tol, f"{k}: got {val}, expected {ref}"
            print("CERTIFICATION REBUILD CHECK: PASS")
        return 0
    finally:
        if cleanup_zip is not None and cleanup_zip.exists():
            shutil.rmtree(cleanup_zip, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
