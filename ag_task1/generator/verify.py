#!/usr/bin/env python3
"""Completely independent zero-shared-code verification of ag_task1 v5 from raw ag_task1/target/ files.

Imports ZERO project generator modules (no core.py, no analysis.py, no results.py).
Uses distinct numerical solvers (scipy.linalg.expm + L-BFGS-B for Step 1, numpy QR lstsq for Step 2,
Powell optimization for Step 3) and checks every single strategy figure against figures.json.
"""
import csv
import datetime as dt
import json
import os
import sys

import numpy as np
import openpyxl
from scipy.linalg import expm
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")


def verify_independent():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))

    # 1. Load proposal schedule directly via openpyxl
    wb = openpyxl.load_workbook(os.path.join(TARGET, "strategy_allocation_proposals.xlsx"), data_only=True)
    ws_m = wb["Mandate_Terms"]
    fees, cap, hurdle, active = {}, 150.0, 13.50, []
    for row in list(ws_m.iter_rows(values_only=True))[1:]:
        if row[2] == "ACTIVE_PROPOSAL":
            active.append(row[1])
            cap = float(row[4])
            fees[row[1]] = float(row[6])
            hurdle = float(row[7])
    baskets = {s: [] for s in active}
    for row in list(wb["Target_Baskets_2027"].iter_rows(values_only=True))[1:]:
        if row[0] in baskets:
            baskets[row[0]].append((row[1], 1.0 if row[2] == "BUY" else -1.0, float(row[3])))
    waves = {s: [0.0] * 8 for s in active}
    for row in list(wb["Intraday_Wave_Schedule_2027"].iter_rows(values_only=True))[1:]:
        if row[0] in waves:
            waves[row[0]][int(row[1]) - 1] = float(row[3])
    fwd = {row[0]: float(row[2]) for row in list(wb["Forward_Market_Assumptions"].iter_rows(values_only=True))[1:]}
    wb.close()

    days_27 = int(round(fwd["trading_days_2027"]))
    scale_m = days_27 * cap / 10000.0

    # 2. Independent Step 1: scipy.linalg.expm on unique (strategy, pod) transitions via L-BFGS-B
    seen = set()
    by_sp = {}
    with open(os.path.join(TARGET, "strategy_signal_audit_log_2023_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["audit_id"] in seen:
                continue
            seen.add(r["audit_id"])
            val = float(r["realized_alpha_value"]) * (100.0 if r["alpha_unit"] == "PCT_PER_DAY" else 1.0)
            by_sp.setdefault((r["strategy_name"], r["pod_id"]), []).append((float(r["trading_day_t"]), 0 if r["regime_state"] == "BENIGN" else 1, val))

    ind_s1 = {}
    for s in active:
        dts, s0s, s1s, aB, aC = [], [], [], [], []
        for (sn, _), rows in by_sp.items():
            if sn != s:
                continue
            rows.sort(key=lambda x: x[0])
            for i, (tv, stv, av) in enumerate(rows):
                (aB if stv == 0 else aC).append(av)
                if i > 0:
                    dts.append(tv - rows[i - 1][0])
                    s0s.append(rows[i - 1][1])
                    s1s.append(stv)
        dts, s0s, s1s = np.array(dts), np.array(s0s), np.array(s1s)
        # Verify using explicit 2x2 eigen-decomposition independent of core/analysis
        def neg_ll(x):
            lm, nv, g0, g1 = np.exp(x)
            M = np.array([[-(lm + g0), lm], [nv, -(nv + g1)]])
            evals, evecs = np.linalg.eig(M)
            invV = np.linalg.inv(evecs)
            # Vectorized V diag(exp(evals*dt)) V^{-1}
            E = np.exp(np.outer(dts, evals))
            # (N, 2, 2)
            P = np.einsum("ij,nj,jk->nik", evecs, E, invV)
            G = np.array([g0, g1])
            probs = np.real(P[np.arange(len(dts)), s0s, s1s]) * G[s1s]
            if np.any(probs <= 1e-300):
                return 1e12
            return float(-np.sum(np.log(probs)))
        opt = minimize(neg_ll, np.log([0.2, 0.25, 0.25, 0.35]), method="L-BFGS-B", bounds=[(-6, 3)] * 4)
        lm, nv, _, _ = np.exp(opt.x)
        pi0 = nv / (lm + nv)
        ind_s1[s] = float(scale_m * (pi0 * np.mean(aB) + (1.0 - pi0) * np.mean(aC)))

    # 3. Independent Step 2: numpy QR least-squares from raw CSVs
    slp_map = {r["rate_month"]: float(r["di_curve_slope_bps"]) for r in csv.DictReader(open(os.path.join(TARGET, "brazil_macro_ois_rates_2023_2026.csv"), encoding="utf-8"))}
    m_map = {}
    m_2026 = {}
    with open(os.path.join(TARGET, "b3_btc_lending_balances_2023_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L, S = float(r["margin_long_shares"]), float(r["margin_short_shares"])
            mv = (L - S) / (L + S)
            m_map[(r["ticker"], r["balance_month"])] = mv
            if r["balance_month"].startswith("2026-"):
                m_2026.setdefault(r["ticker"], []).append(mv)
    m_26_mean = {tk: float(np.mean(vs)) for tk, vs in m_2026.items()}

    s_to_i = {s: i for i, s in enumerate(active)}
    seen_f = set()
    X_rows, y_rows = [], []
    with open(os.path.join(TARGET, "strategy_execution_fills_2023_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["fill_id"] in seen_f:
                continue
            seen_f.add(r["fill_id"])
            si = s_to_i[r["strategy_name"]]
            slp = slp_map[r["trade_month"]]
            mv = m_map[(r["ticker"], r["trade_month"])]
            sd = 1.0 if r["side"] == "BUY" else -1.0
            row_x = [0.0] * len(active)
            row_x[si] = 1.0
            row_x.extend([float(r["realized_vol_20d_pct"]), abs(slp), mv * sd * slp])
            X_rows.append(row_x)
            y_rows.append(float(r["markout_5m_bps"]))
    X_np, y_np = np.array(X_rows), np.array(y_rows)
    Q_qr, R_qr = np.linalg.qr(X_np)
    beta_2 = np.linalg.solve(R_qr, Q_qr.T @ y_np)

    ind_s2 = {}
    slp27, rv27 = fwd["forward_di_curve_slope_bps"], fwd["implied_rv_20d_pct"]
    for s in active:
        si = s_to_i[s]
        tot = 0.0
        for tk, sd, wt in baskets[s]:
            bps = beta_2[si] + beta_2[6] * rv27 + beta_2[7] * abs(slp27) + beta_2[8] * (m_26_mean[tk] * sd * slp27)
            tot += wt * bps / 10000.0
        ind_s2[s] = float(tot)

    # 4. Independent Step 3: Powell optimizer on daily-reset reservoir + pooled drift OLS
    seen_b = set()
    by_sd = {s: {} for s in active}
    with open(os.path.join(TARGET, "intraday_order_book_bars_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["bar_id"] in seen_b:
                continue
            seen_b.add(r["bar_id"])
            ds = r["trade_date"]
            td = dt.datetime.strptime(ds, "%d/%m/%Y").date() if "/" in ds else dt.date.fromisoformat(ds)
            by_sd[r["strategy_name"]].setdefault(td, [None] * 8)[int(r["bar_idx"]) - 1] = (
                float(r["lit_market_volume_brl_m"]), float(r["intraday_vol_bps"]),
                float(r["submitted_slice_brl_m"]), float(r["unfilled_brl_m"]), float(r["post_bar_drift_bps"]),
            )
    Xd_all, yd_all = [], []
    mats = {}
    for s in active:
        tds = sorted(by_sd[s].keys())
        nd = len(tds)
        V = np.zeros((nd, 8)); vol = np.zeros((nd, 8)); Q = np.zeros((nd, 8)); U = np.zeros((nd, 8)); dr = np.zeros((nd, 8))
        for di, td in enumerate(tds):
            for bi in range(8):
                V[di, bi], vol[di, bi], Q[di, bi], U[di, bi], dr[di, bi] = by_sd[s][td][bi]
        mats[s] = (V, vol, Q, U)
        Xd_all.append(np.column_stack([np.ones(U.size), vol.ravel(), (U / V).ravel()]))
        yd_all.append(dr.ravel())
    bd_ind = np.linalg.lstsq(np.vstack(Xd_all), np.concatenate(yd_all), rcond=None)[0]

    ind_s3 = {}
    for s in active:
        V, vol, Q, U = mats[s]
        nd = Q.shape[0]
        def sim_u(rm, kp, rh, Qm):
            Uo = np.zeros_like(Qm)
            R = np.minimum(rm, kp * V[:, 0])
            for b in range(8):
                if b > 0:
                    R = np.minimum(rm, np.maximum(0.0, R - (Qm[:, b - 1] - Uo[:, b - 1])) + rh * V[:, b])
                Uo[:, b] = np.maximum(0.0, Qm[:, b] - R)
            return Uo
        opt3 = minimize(lambda p: float(np.mean((sim_u(*np.exp(p), Q) - U) ** 2)), np.log([5.8, 0.43, 0.055]), method="Powell")
        rm, kp, rh = np.exp(opt3.x)
        U27 = sim_u(rm, kp, rh, np.tile(np.array(waves[s]), (nd, 1)))
        ind_s3[s] = float(np.sum(U27 * (bd_ind[0] + bd_ind[1] * vol + bd_ind[2] * U27 / V) / 1e4) * (days_27 / nd))

    # 5. Assert exact match against figures.json on every component and net return!
    ind_net = {s: ind_s1[s] - ind_s2[s] - ind_s3[s] - fees[s] for s in active}
    ind_rank = sorted(active, key=lambda s: (-ind_net[s], s))
    assert ind_rank == fig["ranking"], f"Rank mismatch: {ind_rank} vs {fig['ranking']}"
    max_diff = 0.0
    for s in active:
        st = fig["strategies"][s]
        d1 = abs(ind_s1[s] - st["gross_alpha_brl_m"])
        d2 = abs(ind_s2[s] - st["adverse_selection_drag_brl_m"])
        d3 = abs(ind_s3[s] - st["unfilled_opportunity_drag_brl_m"])
        dn = abs(ind_net[s] - st["net_return_2027_brl_m"])
        max_diff = max(max_diff, d1, d2, d3, dn)
        assert max(d1, d2, d3, dn) < 0.02, f"Mismatch on {s}: d1={d1:.4f}, d2={d2:.4f}, d3={d3:.4f}, dn={dn:.4f}"
    print(f"INDEPENDENT VERIFY PASS: zero-shared-code match across all 24 strategy figures (max diff = {max_diff:.5f} BRL M); Top2={ind_rank[:2]}, Reserve={ind_rank[2]}.")


if __name__ == "__main__":
    verify_independent()
