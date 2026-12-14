#!/usr/bin/env python3
"""
Nordfjord Kraftsamband AS -- Winter 2028/29 Peak-Shaving Certification Rebuild Script
=====================================================================================
Recommended Commitment Band: COMMIT_REDUCED (200 MW, ACR_2029 = 1.0812)

Reproduces every Winter 2028/29 bilateral peak-shaving underwriting figure directly
from the raw operational exports (directory or target.zip) by invoking the station
conformation pipeline (nordfjord_legacy_scada_etl.py) and executing all three
independent estimation stages:
  1. Hydraulic round-trip efficiency eta_rt (3-cable HVDC 2SLS on active pumping days)
  2. Uniform Marginal Clearing capture ratio M_capture (log-KDE GPV cost inversion)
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
ACR_FLOORS = (1.00, 1.15)

EXPECTED_TARGETS = {
    "commitment_band": "COMMIT_REDUCED",
    "s1_eta_rt": 0.73821,
    "s2_m_capture": 2.044659,
    "s3_a_firm": 0.716329,
    "acr_2029": 1.081219,
    "g1_energy_spread_cov": 1.509388,
    "g2_firm_capture_yield": 1.464649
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
    st_rows = sorted(csv.DictReader(open(staged_dir / "conformed_station_daily.csv", encoding="utf-8")), key=lambda r: r["operating_date"])
    daily_sn: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    with open(staged_dir / "conformed_statnett_hourly.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d = r["operating_date"]
            daily_sn[d]["precip"].append(float(r["precip_bergen_mm"]))
            daily_sn[d]["fill"].append(float(r["hydro_reservoir_fill_pct"]))
            daily_sn[d]["nsl"].append(float(r["hvdc_nsl_derate_mw"]))
            daily_sn[d]["skag"].append(float(r["hvdc_skagerrak_derate_mw"]))
            daily_sn[d]["norn"].append(float(r["hvdc_norned_derate_mw"]))

    Y = np.array([float(r["net_output_mwh"]) for r in st_rows])
    D = np.array([float(r["e_pump_mwh"]) for r in st_rows])
    head = np.array([float(r["head_m"]) - HEAD_REF_M for r in st_rows])
    month = np.array([int(r["month"]) - 1 for r in st_rows], dtype=int)
    idle = np.array([int(r["is_idle_day"]) == 1 for r in st_rows], dtype=bool)
    precip = np.array([float(np.mean(daily_sn[r["operating_date"]]["precip"])) for r in st_rows])
    fill = np.array([float(np.mean(daily_sn[r["operating_date"]]["fill"])) for r in st_rows])
    Z = np.column_stack([
        [float(np.mean(daily_sn[r["operating_date"]]["nsl"])) for r in st_rows],
        [float(np.mean(daily_sn[r["operating_date"]]["skag"])) for r in st_rows],
        [float(np.mean(daily_sn[r["operating_date"]]["norn"])) for r in st_rows],
    ])

    act = ~idle
    Ya, Da, Za, ha = Y[act], D[act], Z[act], head[act]
    M_dum = np.eye(12)[month[act]][:, 1:]
    X_ctrl = np.column_stack([np.ones(len(Ya)), ha, precip[act], fill[act], M_dum])

    # 3-cable HVDC 2SLS
    W_iv = np.column_stack([Za, X_ctrl])
    D_hat = W_iv @ np.linalg.lstsq(W_iv, Da, rcond=None)[0]
    b_2sls = np.linalg.lstsq(np.column_stack([D_hat, X_ctrl]), Ya, rcond=None)[0]
    eta_rt = float(b_2sls[0])
    beta_h = float(b_2sls[2])

    # Diagnostics
    res_r = Da - X_ctrl @ np.linalg.lstsq(X_ctrl, Da, rcond=None)[0]
    res_u = Da - D_hat
    n = len(Ya)
    f_stat = float(((np.sum(res_r ** 2) - np.sum(res_u ** 2)) / 3.0) / (np.sum(res_u ** 2) / (n - W_iv.shape[1])))
    e_2sls = Ya - np.column_stack([Da, X_ctrl]) @ b_2sls
    z_t = Za - X_ctrl @ np.linalg.lstsq(X_ctrl, Za, rcond=None)[0]
    Pz_e = z_t @ np.linalg.lstsq(z_t, e_2sls, rcond=None)[0]
    j_p = float(1.0 - stats.chi2.cdf(float(n * np.sum(Pz_e ** 2) / np.sum(e_2sls ** 2)), df=2))
    _, idle_p = stats.pearsonr(Y[idle], Z[idle].sum(axis=1))

    e_nat_mean = float(np.mean(Y - eta_rt * D - beta_h * head))
    pump_req_gwh = TARGET_BLOCK_GWH / eta_rt
    return {
        "eta_rt": eta_rt,
        "e_nat_mwh_day": e_nat_mean,
        "pump_req_gwh": pump_req_gwh,
        "first_stage_f": f_stat,
        "hansen_j_p": j_p,
        "idle_day_p": float(idle_p),
    }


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

    u_g = np.linspace(0.004, 0.96, 1200)
    w15 = float(N_RIVALS_2029) * ((1.0 - u_g) ** (N_RIVALS_2029 - 1))
    w15_norm = float(np.trapezoid(w15, u_g))

    c_q = {}
    for n_bid in (3, 4, 5):
        b_arr = auctions[n_bid].ravel()
        lb = np.log(b_arr)
        b_q = np.quantile(b_arr, u_g)
        kde = stats.gaussian_kde(lb, bw_method=lambda k: 0.75 * k.scotts_factor())
        g_q = kde(np.log(b_q)) / b_q
        c_q[n_bid] = b_q - (1.0 - u_g) / ((n_bid - 1) * np.maximum(g_q, 1e-12))

    c_pool = np.mean([c_q[n] for n in (3, 4, 5)], axis=0)
    e_c15 = float(np.trapezoid(c_pool * w15, u_g) / w15_norm)
    med_c = float(np.interp(0.50, u_g, c_pool))
    return {
        "e_c15_nok_mwh": e_c15,
        "p_pump_offpeak_nok_mwh": p_pump_mean,
        "m_capture": e_c15 / p_pump_mean,
        "med_rival_cost_nok_mwh": med_c,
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
        print(f"  Stage 2: E[C_(1:5)] = {s2['e_c15_nok_mwh']:.2f} NOK/MWh | P_pump = {s2['p_pump_offpeak_nok_mwh']:.2f} NOK/MWh | M_capture = {s2['m_capture']:.4f}")
        print(f"  Stage 3: A_firm = {s3['a_firm']:.4f} | OH_rate = {s3['oh_rate_w29']:.4f} | E[x_W29] = {s3['mean_wear_w29']:.3f}")

        if args.json_out:
            Path(args.json_out).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

        if args.check:
            assert band == EXPECTED_TARGETS["commitment_band"], (band, EXPECTED_TARGETS["commitment_band"])
            for k, val in (
                ("s1_eta_rt", s1["eta_rt"]),
                ("s2_m_capture", s2["m_capture"]),
                ("s3_a_firm", s3["a_firm"]),
                ("acr_2029", acr),
                ("g1_energy_spread_cov", g1),
                ("g2_firm_capture_yield", g2),
            ):
                ref = float(EXPECTED_TARGETS[k])
                assert abs(val - ref) <= 1e-4, f"{k}: got {val}, expected {ref}"
            print("CERTIFICATION REBUILD CHECK: PASS")
        return 0
    finally:
        if cleanup_zip is not None and cleanup_zip.exists():
            shutil.rmtree(cleanup_zip, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
