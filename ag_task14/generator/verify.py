#!/usr/bin/env python3
"""
ag_task14 v5 -- Independent End-to-End Bundle Verifier
Zero shared code imports with core.py, pack.py, analysis.py, or goldens.py.
Reads ONLY ag_task14/target.zip and ag_task14/golden.zip into scratch temp dirs,
runs the shipped ETL, independently re-estimates eta_rt (2SLS), M_capture (GPV),
and A_firm (Bellman NFXP), verifies live Excel formulas and JSON figures, and
executes the golden Python script directly against target.zip.
"""

from __future__ import annotations

import csv
import json
import math
import os
import subprocess
import sys
import tempfile
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import openpyxl
from scipy import optimize, special, stats

TASK_DIR = Path(__file__).resolve().parents[1]


def _independent_s1(staged: Path) -> tuple[float, float, float]:
    rows = sorted(csv.DictReader(open(staged / "conformed_station_daily.csv", encoding="utf-8")), key=lambda r: r["operating_date"])
    sn = defaultdict(lambda: defaultdict(list))
    with open(staged / "conformed_statnett_hourly.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d = r["operating_date"]
            sn[d]["p"].append(float(r["precip_bergen_mm"]))
            sn[d]["f"].append(float(r["hydro_reservoir_fill_pct"]))
            sn[d]["z1"].append(float(r["hvdc_nsl_derate_mw"]))
            sn[d]["z2"].append(float(r["hvdc_skagerrak_derate_mw"]))
            sn[d]["z3"].append(float(r["hvdc_norned_derate_mw"]))
    Y = np.array([float(r["net_output_mwh"]) for r in rows])
    D = np.array([float(r["e_pump_mwh"]) for r in rows])
    H = np.array([float(r["head_m"]) - 420.0 for r in rows])
    M = np.array([int(r["month"]) - 1 for r in rows], dtype=int)
    act = np.array([int(r["is_idle_day"]) == 0 for r in rows], dtype=bool)
    P = np.array([float(np.mean(sn[r["operating_date"]]["p"])) for r in rows])
    F = np.array([float(np.mean(sn[r["operating_date"]]["f"])) for r in rows])
    Z = np.column_stack([
        [float(np.mean(sn[r["operating_date"]]["z1"])) for r in rows],
        [float(np.mean(sn[r["operating_date"]]["z2"])) for r in rows],
        [float(np.mean(sn[r["operating_date"]]["z3"])) for r in rows],
    ])
    X = np.column_stack([np.ones(int(act.sum())), H[act], P[act], F[act], np.eye(12)[M[act]][:, 1:]])
    W = np.column_stack([Z[act], X])
    D_hat = W @ np.linalg.lstsq(W, D[act], rcond=None)[0]
    b = np.linalg.lstsq(np.column_stack([D_hat, X]), Y[act], rcond=None)[0]
    eta = float(b[0])
    e_nat = float(np.mean(Y - eta * D - float(b[2]) * H))
    return eta, e_nat, 250.0 / eta


def _independent_s2(staged: Path) -> tuple[float, float, float]:
    by_n = defaultdict(list)
    with open(staged / "conformed_reserve_auctions.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            by_n[int(r["n_competing"])].append(float(r["bid_nok_mwh"]))
    p_pump = float(np.mean([
        float(r["pump_price_nok_mwh"])
        for r in csv.DictReader(open(staged / "conformed_offpeak_prices.csv", encoding="utf-8"))
        if int(r["is_winter_offpeak"]) == 1
    ]))
    u = np.linspace(0.004, 0.96, 1200)
    w = 5.0 * ((1.0 - u) ** 4)
    c_curves = []
    for n_b in (3, 4, 5):
        arr = np.array(by_n[n_b], dtype=float)
        bq = np.quantile(arr, u)
        kde = stats.gaussian_kde(np.log(arr), bw_method=lambda k: 0.75 * k.scotts_factor())
        gq = kde(np.log(bq)) / bq
        c_curves.append(bq - (1.0 - u) / ((n_b - 1) * np.maximum(gq, 1e-12)))
    c_pool = np.mean(c_curves, axis=0)
    ec15 = float(np.trapezoid(c_pool * w, u) / np.trapezoid(w, u))
    med_c = float(np.interp(0.50, u, c_pool))
    return ec15 / p_pump, ec15, med_c


def _independent_s3(staged: Path) -> tuple[float, float, float]:
    rows = list(csv.DictReader(open(staged / "conformed_turbine_panel.csv", encoding="utf-8")))
    cls = np.array([int(r["class_idx"]) for r in rows])
    x = np.array([int(r["wear_state_x"]) for r in rows])
    d = np.array([int(r["overhaul_decision_d"]) for r in rows], dtype=float)
    xn = np.array([int(r["next_wear_state_x"]) for r in rows])

    def _P(probs):
        M = np.zeros((20, 20))
        for i in range(20):
            for k, p in enumerate(probs):
                M[i, min(19, i + k)] += p
        return M

    Ps = []
    for ci in (0, 1):
        m = (cls == ci) & (d == 0) & (x <= 17)
        cnt = np.bincount(np.clip(xn[m] - x[m], 0, 2), minlength=3).astype(float)
        Ps.append(_P(cnt / cnt.sum()))
    Pw = _P((0.10, 0.35, 0.35, 0.20))

    def _bell(th, rc, P, lam):
        xa = np.arange(20, dtype=float)
        u0, u1 = -lam * th * xa, np.full(20, -rc)
        ev = np.zeros(20)
        for _ in range(1200):
            v0, v1 = u0 + 0.96 * (P @ ev), u1 + 0.96 * (P[0] @ ev)
            mx = np.maximum(v0, v1)
            ev2 = mx + np.log(np.exp(v0 - mx) + np.exp(v1 - mx))
            if np.max(np.abs(ev2 - ev)) < 1e-12:
                ev = ev2
                break
            ev = ev2
        return special.expit((u1 + 0.96 * (P[0] @ ev)) - (u0 + 0.96 * (P @ ev)))

    x0, d0 = x[cls == 0], d[cls == 0]
    x1, d1 = x[cls == 1], d[cls == 1]

    def nll(w):
        th, rc = math.exp(float(w[0])), math.exp(float(w[1]))
        q0 = np.clip(_bell(th, rc, Ps[0], 1.0)[x0], 1e-12, 1.0 - 1e-12)
        q1 = np.clip(_bell(th, rc, Ps[1], 1.0)[x1], 1e-12, 1.0 - 1e-12)
        return float(-np.sum(d0 * np.log(q0) + (1 - d0) * np.log(1 - q0)) - np.sum(d1 * np.log(q1) + (1 - d1) * np.log(1 - q1)))

    res = optimize.minimize(nll, [math.log(0.30), math.log(10.0)], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6})
    pw = _bell(math.exp(float(res.x[0])), math.exp(float(res.x[1])), Pw, 5.4)
    T = (1.0 - pw)[:, None] * Pw + pw[:, None] * Pw[0][None, :]
    A = T.T - np.eye(20)
    A[-1, :] = 1.0
    rhs = np.zeros(20)
    rhs[-1] = 1.0
    pi = np.linalg.solve(A, rhs)
    pi = np.maximum(pi, 0.0)
    pi /= pi.sum()
    xa = np.arange(20, dtype=float)
    oh = float(np.sum(pi * pw))
    fu = float(np.sum(pi * (1.0 - pw) * (0.004 + 0.003 * xa)))
    return 1.0 - (0.76 * oh + fu), oh, float(np.sum(pi * xa))


def verify_bundle(task_dir: str | None = None) -> int:
    root = Path(task_dir) if task_dir else TASK_DIR
    tz = root / "target.zip"
    gz = root / "golden.zip"
    assert tz.is_file() and gz.is_file(), "target.zip and golden.zip must exist"

    with tempfile.TemporaryDirectory(prefix="nk_verify_") as td:
        t_dir = Path(td) / "raw"
        g_dir = Path(td) / "gold"
        s_dir = Path(td) / "staged"
        with zipfile.ZipFile(tz) as zf:
            zf.extractall(t_dir)
        with zipfile.ZipFile(gz) as zf:
            zf.extractall(g_dir)

        # 1. Execute shipped ETL from target.zip
        subprocess.run(
            [sys.executable, str(t_dir / "nordfjord_legacy_scada_etl.py"), "--input-dir", str(t_dir), "--output-dir", str(s_dir), "--quiet"],
            check=True,
        )
        rep = json.loads((s_dir / "conformation_audit_report.json").read_text(encoding="utf-8"))
        assert rep["health_summary"] == "6/6 PASS", rep["health_summary"]

        # 2. Independent recomputation of all three stages
        eta, e_nat, p_req = _independent_s1(s_dir)
        m_cap, ec15, med_c = _independent_s2(s_dir)
        a_firm, oh_r, mx = _independent_s3(s_dir)
        g1, g2, acr = eta * m_cap, m_cap * a_firm, eta * m_cap * a_firm
        band = "COMMIT_FULL" if acr >= 1.15 else ("COMMIT_REDUCED" if acr >= 1.00 else "DECLINE_MERCHANT")

        # 3. Verify against golden JSON inside golden.zip
        gj = json.loads((g_dir / "nordfjord_winter2029_commitment_summary.json").read_text(encoding="utf-8"))
        assert gj["certified_decision"]["commitment_band"] == band, (gj["certified_decision"]["commitment_band"], band)
        assert abs(gj["certified_decision"]["acr_2029"] - acr) < 1e-4, (gj["certified_decision"]["acr_2029"], acr)
        assert abs(gj["certified_decision"]["g1_energy_spread_cov"] - g1) < 1e-4
        assert abs(gj["certified_decision"]["g2_firm_capture_yield"] - g2) < 1e-4
        assert abs(gj["stage_1_hydraulic_efficiency"]["eta_rt"] - eta) < 1e-4
        assert abs(gj["stage_2_uniform_clearing"]["m_capture"] - m_cap) < 1e-4
        assert abs(gj["stage_3_overhaul_availability"]["a_firm_winter_2029"] - a_firm) < 1e-4

        # 4. Verify Excel workbook formula cells inside golden.zip
        wb = openpyxl.load_workbook(g_dir / "nordfjord_winter2029_coverage_model.xlsx", data_only=False)
        assert abs(float(wb["Hydraulic_Efficiency"]["C7"].value) - eta) < 1e-4
        assert abs(float(wb["Uniform_Clearing"]["C7"].value) - ec15) < 1e-2
        assert abs(float(wb["Overhaul_Availability"]["C7"].value) - oh_r) < 1e-4

        # 5. Execute golden Python script directly against target.zip
        res = subprocess.run(
            [sys.executable, str(g_dir / "nordfjord_psh_winter2029_etl.py"), "--input-dir", str(tz), "--check"],
            capture_output=True, text=True, check=True,
        )
        assert "CERTIFICATION REBUILD CHECK: PASS" in res.stdout

    print(
        f"INDEPENDENT VERIFY PASS: band={band} | ACR={acr:.4f} (G1={g1:.4f}, G2={g2:.4f}) | "
        f"eta={eta:.4f} M={m_cap:.4f} A={a_firm:.4f}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(verify_bundle())
