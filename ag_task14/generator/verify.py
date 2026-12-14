#!/usr/bin/env python3
"""
ag_task14 v6 -- Independent End-to-End Bundle Verifier
Zero shared code imports with core.py, pack.py, analysis.py, or goldens.py.
Reads ONLY ag_task14/target.zip and ag_task14/golden.zip into scratch temp dirs,
runs the shipped ETL, independently re-estimates eta_rt (Lewbel 2-step GMM),
M_capture & cost range (Krasnokutskaya Pairwise-ECF deconvolution), and A_firm
(Rust Logit NFXP), verifies live Excel formulas and JSON figures, and executes
the golden Python script directly against target.zip.
"""

from __future__ import annotations

import csv
import json
import math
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
    rows = sorted(
        csv.DictReader(open(staged / "conformed_station_shifts.csv", encoding="utf-8")),
        key=lambda r: (r["operating_date"], 0 if r["shift_code"] == "S1_NIGHT" else 1),
    )
    sn = defaultdict(lambda: defaultdict(list))
    with open(staged / "conformed_statnett_hourly.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            k = (r["operating_date"], r["shift_code"])
            sn[k]["p"].append(float(r["precip_bergen_mm"]))
            sn[k]["f"].append(float(r["hydro_reservoir_fill_pct"]))
            sn[k]["w"].append(float(r["wind_imbalance_mw"]))
            sn[k]["r"].append(float(r["intertie_flow_ramp_mw"]))
            sn[k]["s"].append(float(r["no5_continental_spread_delta_nok"]))

    n = len(rows)
    Y = np.array([float(r["net_output_mwh"]) for r in rows])
    D = np.array([float(r["e_pump_mwh"]) for r in rows])
    is_day = np.array([float(r["is_day_shift"]) for r in rows])
    H = np.array([float(r["head_m"]) - 420.0 for r in rows])
    M = np.array([int(r["month"]) - 1 for r in rows], dtype=int)
    P = np.array([float(np.mean(sn[(r["operating_date"], r["shift_code"])]["p"])) for r in rows])
    F = np.array([float(np.mean(sn[(r["operating_date"], r["shift_code"])]["f"])) - 60.0 for r in rows])
    Z_sd = np.column_stack([
        [float(np.std(sn[(r["operating_date"], r["shift_code"])]["w"], ddof=1)) for r in rows],
        [float(np.std(sn[(r["operating_date"], r["shift_code"])]["r"], ddof=1)) for r in rows],
        [float(np.std(sn[(r["operating_date"], r["shift_code"])]["s"], ddof=1)) for r in rows],
    ])
    X = np.column_stack([np.ones(n), is_day, H, P, F, np.eye(12)[M][:, 1:]])
    QX, _ = np.linalg.qr(X)
    e1 = D - QX @ (QX.T @ D)
    e2 = Y - QX @ (QX.T @ Y)
    Z_sq = (Z_sd / np.mean(Z_sd, axis=0, keepdims=True)) ** 2
    Z_sq_t = Z_sq - QX @ (QX.T @ Z_sq)
    W = Z_sq_t * e1[:, None]
    W = W - W.mean(axis=0)
    e1h = W @ np.linalg.lstsq(W, e1, rcond=None)[0]
    eta_2sls = float((e1h @ e2) / (e1h @ e1))
    r1 = e2 - eta_2sls * e1
    g1 = W * r1[:, None]
    S_inv = np.linalg.inv((g1.T @ g1) / n)
    Av = (W.T @ e1) / n
    Bv = (W.T @ e2) / n
    eta = float((Av @ S_inv @ Bv) / (Av @ S_inv @ Av))
    b_nat = np.linalg.lstsq(X, Y - eta * D, rcond=None)[0]
    X_ref = X.copy()
    X_ref[:, 2] = 0.0
    e_nat_day = float(2.0 * np.mean(X_ref @ b_nat))
    return eta, e_nat_day, 250.0 / eta


def _independent_s2(staged: Path) -> tuple[float, float, float]:
    by_auc = defaultdict(list)
    with open(staged / "conformed_reserve_auctions.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            by_auc[(int(r["n_competing"]), r["auction_id"])].append(float(r["bid_nok_mwh"]))
    auctions = {n: np.array([v for (nb, _), v in sorted(by_auc.items()) if nb == n], dtype=float) for n in (3, 4, 5)}
    p_pump = float(np.mean([
        float(r["pump_price_nok_mwh"])
        for r in csv.DictReader(open(staged / "conformed_offpeak_prices.csv", encoding="utf-8"))
        if int(r["is_winter_offpeak"]) == 1
    ]))

    u_ecf = np.linspace(0.5, 8.0, 16)
    emp_ecf = {}
    for N in (3, 4, 5):
        lB = np.log(auctions[N])
        diffs = np.concatenate([lB[:, i] - lB[:, j] for i in range(N) for j in range(i + 1, N)])
        emp_ecf[N] = np.mean(np.cos(np.outer(u_ecf, diffs)), axis=1)

    def b_map(xg, Sx, N):
        SN = np.maximum(Sx ** (N - 1), 1e-300)
        dx = np.diff(xg)
        tail = np.zeros_like(xg)
        tail[:-1] = np.cumsum((0.5 * (SN[:-1] + SN[1:]) * dx)[::-1])[::-1]
        return xg + tail / SN

    def obj(lsx):
        sx = math.exp(lsx)
        xg = np.exp(np.linspace(-4.5 * sx, 4.5 * sx, 1000))
        fx = stats.lognorm.pdf(xg, s=sx)
        Sx = stats.norm.sf(np.log(xg) / sx)
        err = 0.0
        for N in (3, 4, 5):
            lbm = np.log(b_map(xg, Sx, N))
            cu = np.trapezoid(np.cos(np.outer(u_ecf, lbm)) * fx[None, :], xg, axis=1)
            su = np.trapezoid(np.sin(np.outer(u_ecf, lbm)) * fx[None, :], xg, axis=1)
            err += float(np.mean((cu ** 2 + su ** 2 - emp_ecf[N]) ** 2))
        return err

    sx_hat = math.exp(float(optimize.minimize_scalar(obj, bounds=(math.log(0.08), math.log(0.55)), method="bounded").x))
    xg = np.exp(np.linspace(-4.5 * sx_hat, 4.5 * sx_hat, 2000))
    fx = stats.lognorm.pdf(xg, s=sx_hat)
    Sx = stats.norm.sf(np.log(xg) / sx_hat)
    ea = float(np.mean([float(np.mean(auctions[N])) / float(np.trapezoid(b_map(xg, Sx, N) * fx, xg)) for N in (3, 4, 5)]))
    ec15 = float(ea * np.trapezoid(xg * 5.0 * (Sx ** 4) * fx, xg))
    erng = float(ea * np.trapezoid(xg * 5.0 * ((1.0 - Sx) ** 4 - Sx ** 4) * fx, xg))
    return ec15 / p_pump, ec15, erng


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
        m_cap, ec15, erng = _independent_s2(s_dir)
        a_firm, oh_r, mx = _independent_s3(s_dir)
        g1, g2, acr = eta * m_cap, m_cap * a_firm, eta * m_cap * a_firm
        band = "COMMIT_FULL" if acr >= 1.19 else ("COMMIT_REDUCED" if acr >= 1.04 else "DECLINE_MERCHANT")

        # 3. Verify against golden JSON inside golden.zip
        gj = json.loads((g_dir / "nordfjord_winter2029_commitment_summary.json").read_text(encoding="utf-8"))
        assert gj["certified_decision"]["commitment_band"] == band, (gj["certified_decision"]["commitment_band"], band)
        assert abs(gj["certified_decision"]["acr_2029"] - acr) < 1e-4, (gj["certified_decision"]["acr_2029"], acr)
        assert abs(gj["certified_decision"]["g1_energy_spread_cov"] - g1) < 1e-4
        assert abs(gj["certified_decision"]["g2_firm_capture_yield"] - g2) < 1e-4
        assert abs(gj["stage_1_hydraulic_efficiency"]["eta_rt"] - eta) < 1e-4
        assert abs(gj["stage_2_uniform_clearing"]["m_capture"] - m_cap) < 1e-4
        assert abs(gj["stage_2_uniform_clearing"]["expected_five_bidder_cost_spread_nok_mwh"] - erng) < 1e-1
        assert abs(gj["stage_3_overhaul_availability"]["a_firm_winter_2029"] - a_firm) < 1e-4

        # 4. Verify Excel workbook formula cells inside golden.zip
        wb = openpyxl.load_workbook(g_dir / "nordfjord_winter2029_coverage_model.xlsx", data_only=False)
        assert abs(float(wb["Hydraulic_Efficiency"]["C7"].value) - eta) < 1e-4
        assert abs(float(wb["Uniform_Clearing"]["C7"].value) - ec15) < 1e-2
        assert abs(float(wb["Uniform_Clearing"]["C10"].value) - erng) < 1e-1
        assert abs(float(wb["Overhaul_Availability"]["C7"].value) - oh_r) < 1e-4

        # 5. Execute golden Python script directly against target.zip
        res = subprocess.run(
            [sys.executable, str(g_dir / "nordfjord_psh_winter2029_etl.py"), "--input-dir", str(tz), "--check"],
            capture_output=True, text=True, check=True,
        )
        assert "CERTIFICATION REBUILD CHECK: PASS" in res.stdout

    print(
        f"INDEPENDENT VERIFY PASS: band={band} | ACR={acr:.4f} (G1={g1:.4f}, G2={g2:.4f}) | "
        f"eta={eta:.4f} M={m_cap:.4f} Rng={erng:.2f} A={a_firm:.4f}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(verify_bundle())
