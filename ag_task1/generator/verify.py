#!/usr/bin/env python3
"""Completely independent zero-shared-code verifier for ag_task1 v6.
Imports NOTHING from core.py, pack.py, analysis.py, or results.py.
Reads ONLY raw files inside ag_task1/target/ (SQLite, NDJSON, CSV, TSV, XLSX, PDF)
and verifies every graded figure and the BRL 250M ceiling against figures.json.
"""
import csv
import json
import math
import os
import sqlite3
import sys

import pymupdf as fitz
import numpy as np
import openpyxl
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)


def verify_independent():
    tdir = os.path.join(TASK_DIR, "target")
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        fig = json.load(f)

    # 1. Verify governing PDFs read back cleanly
    p_doc = fitz.open(os.path.join(tdir, "Mandate_Capacity_Policy_2027.pdf"))
    p_txt = "\n".join(pg.get_text() for pg in p_doc)
    p_doc.close()
    assert "Pinheiros IBrX-Alpha Master FIM" in p_txt
    assert "1,600.0 bps/yr" in p_txt and "BRL 2.00M/yr" in p_txt and "1.00" in p_txt

    o_doc = fitz.open(os.path.join(tdir, "B3_PUMA_OMS_Release_Note_2024.pdf"))
    o_txt = "\n".join(pg.get_text() for pg in o_doc)
    o_doc.close()
    assert "1 July 2024" in o_txt and "1 PCT = 100 BPS" in o_txt and "Ash Wednesday" in o_txt

    # 2. Load policy and 2027 capacity plan directly from XLSX
    wb = openpyxl.load_workbook(os.path.join(tdir, "pinheiros_2027_capacity_plan.xlsx"), data_only=True)
    pol = {str(r[0]): r[1] for r in wb["Policy_and_Forward_Curve"].iter_rows(min_row=2, values_only=True) if r[0]}
    gross_alpha = float(pol["gross_alpha_charter_bps"])
    fixed_fee_m = float(pol["fixed_platform_fee_brl_m"])
    turn = float(pol["annual_turnover_mult"])
    tdays_27 = int(pol["trading_days_2027"])
    ir_floor = float(pol["min_net_ir_floor"])
    fwd_slope = float(pol["forward_di1_selic_slope_bps"])
    fwd_rv = float(pol["forward_ibov_rv_20d_pct"])
    fwd_basket_rv = float(pol["forward_basket_rv_20d_pct"])
    assert fwd_basket_rv == fwd_rv == 22.0, f"Forward RV benchmark mismatch: {fwd_basket_rv} vs {fwd_rv}"

    tiers = []
    tier_aum = {}
    for r in wb["Authorized_Tiers"].iter_rows(min_row=2, values_only=True):
        if r[0]:
            tiers.append(str(r[0]))
            tier_aum[str(r[0])] = float(r[1])

    w27 = {m: np.zeros(200) for m in tiers}
    for r in wb["Target_Portfolio_Weights_2027"].iter_rows(min_row=2, values_only=True):
        if r[0]:
            w27[str(r[0])][int(str(r[1])[2:]) - 1] = float(r[3])

    baskets = {m: [] for m in tiers}
    for r in wb["Target_Execution_Baskets_2027"].iter_rows(min_row=2, values_only=True):
        if r[0]:
            baskets[str(r[0])].append((int(str(r[1])[2:]) - 1, 1.0 if str(r[2]) == "BUY" else -1.0, float(r[3])))

    waves = {m: {"BUY": np.zeros(8), "SELL": np.zeros(8)} for m in tiers}
    for r in wb["Intraday_Wave_Schedules_2027"].iter_rows(min_row=2, values_only=True):
        if r[0]:
            waves[str(r[0])]["BUY"][int(r[1]) - 1] = float(r[3])
            waves[str(r[0])]["SELL"][int(r[1]) - 1] = float(r[4])
    wb.close()

    # 3. Load SQLite warehouse (returns, monthly weights, ticker migrations)
    conn = sqlite3.connect(os.path.join(tdir, "pinheiros_mandate_backtest_2022_2026.db"))
    mig = dict(conn.execute("SELECT legacy_ticker, canonical_ticker FROM b3_ticker_migrations").fetchall())
    ret_rows = conn.execute("SELECT trading_date, year_month, active_return_bps FROM daily_active_returns ORDER BY trading_date").fetchall()
    wt_rows = conn.execute("SELECT year_month, ticker, active_weight FROM monthly_portfolio_weights").fetchall()
    conn.close()

    yms = sorted({r[1] for r in ret_rows})
    ym_idx = {ym: i for i, ym in enumerate(yms)}
    d_mo = np.array([ym_idx[r[1]] for r in ret_rows], dtype=int)
    r_d = np.array([float(r[2]) for r in ret_rows], dtype=float)
    w_hist = np.zeros((60, 200))
    for ym, tk, wt in wt_rows:
        c = mig.get(tk, tk)
        w_hist[ym_idx[ym], int(c[2:]) - 1] = float(wt)

    # 4. Macro TSV
    rv_mo = np.zeros(60)
    slope_by_ym = {}
    with open(os.path.join(tdir, "b3_macro_di1_ibov_2022_2026.tsv"), encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            rv_mo[ym_idx[row["year_month"]]] = float(row["ibov_20d_rv_pct"])
            slope_by_ym[row["year_month"]] = float(row["di1_selic_slope_bps"])

    # 5. Independent Step 1: CVM CDA FINAL_AUDITED -> Omega_f -> Phi_m -> Daily Gaussian QMLE
    by_fund = {}
    with open(os.path.join(tdir, "cvm_peer_fund_disclosures_2022_2026.ndjson"), encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            if obj["filing_stage"] != "FINAL_AUDITED":
                continue
            by_fund.setdefault(obj["fund_id"], []).append(obj)
    fids = sorted(by_fund.keys())
    n_f = len(fids)
    flows = np.zeros((n_f, 60))
    theta = np.zeros((n_f, 60, 200))
    for fi, fid in enumerate(fids):
        for obj in by_fund[fid]:
            mo = ym_idx[obj["year_month"]]
            flows[fi, mo] = float(obj["net_flow_pct"])
            for tk, v in obj["holdings"].items():
                c = mig.get(tk, tk)
                theta[fi, mo, int(c[2:]) - 1] = float(v)

    omega = np.var(flows, axis=1, ddof=1)
    phi_h = np.sum(omega[:, None] * ((100.0 * np.einsum("ms,fms->fm", w_hist, theta)) ** 2), axis=0) / 10.0
    th26 = np.mean(theta[:, 48:60, :], axis=1)
    w27_mat = np.vstack([w27[m] for m in tiers])
    phi_27 = np.sum(omega[:, None] * ((100.0 * np.einsum("ms,fs->fm", w27_mat, th26)) ** 2), axis=0) / 10.0

    rc = r_d - np.mean(r_d)
    y_d2 = ((rc / 100.0) ** 2) * 250.0
    x_rv = (rv_mo ** 2)[d_mo]
    x_ph = phi_h[d_mo]
    res1 = minimize(
        lambda th: float(0.5 * np.sum(np.log(np.exp(th[0]) + np.exp(th[1]) * x_rv + np.exp(th[2]) * x_ph)
                                      + y_d2 / (np.exp(th[0]) + np.exp(th[1]) * x_rv + np.exp(th[2]) * x_ph))),
        np.log([30.0, 0.03, 12.0]), method="BFGS",
    )
    b0, b1, b2 = np.exp(res1.x)
    s1_vol = {m: float(100.0 * math.sqrt(b0 + b1 * (fwd_rv ** 2) + b2 * phi_27[i])) for i, m in enumerate(tiers)}

    # 6. Independent Step 2: B3 BTC Lending + Institutional Fills -> Three-Way Parity OLS
    btc = {}
    btc_26 = {}
    with open(os.path.join(tdir, "b3_btc_securities_lending_2023_2026.tsv"), encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            ym = row["year_month"]
            c = mig.get(row["ticker"], row["ticker"])
            k = int(c[2:]) - 1
            L = float(row["margin_long_shares"])
            S = float(row["margin_short_shares"])
            m_val = (L - S) / (L + S)
            btc[(k, ym)] = m_val
            if ym >= "2026-01":
                btc_26.setdefault(k, []).append(m_val)
    m26 = {k: float(np.mean(vs)) for k, vs in btc_26.items()}

    X2, y2 = [], []
    with open(os.path.join(tdir, "b3_institutional_fills_2023_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            c = mig.get(row["ticker"], row["ticker"])
            k = int(c[2:]) - 1
            ym = row["year_month"]
            sd = 1.0 if row["order_side"] == "BUY" else -1.0
            rv = float(row["rv_20d_pct"])
            slp = slope_by_ym[ym]
            mv = btc[(k, ym)]
            mk = float(row["markout_5m_value"]) * (100.0 if row["markout_unit"] == "PCT" else 1.0)
            X2.append((1.0, rv, abs(slp), mv * sd * slp))
            y2.append(mk)
    beta2 = np.linalg.lstsq(np.array(X2), np.array(y2), rcond=None)[0]
    s2_adv = {}
    for m in tiers:
        drag_fill = sum(
            wt * (beta2[0] + beta2[1] * fwd_basket_rv + beta2[2] * abs(fwd_slope) + beta2[3] * (m26[k] * sd * fwd_slope))
            for k, sd, wt in baskets[m]
        )
        s2_adv[m] = float(turn * drag_fill)

    # 7. Independent Step 3: Intraday Resting-Book Reservoir Replay + Convex Excess-Demand Drift
    reg_by_side = {"BUY": {}, "SELL": {}}
    reg_dates = set()
    with open(os.path.join(tdir, "b3_intraday_resting_book_2022_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["session_type"] != "REGULAR":
                continue
            td = row["trade_date"]
            b = int(row["bar_idx"]) - 1
            sd = row["order_side"]
            dr = float(row["post_bar_drift_value"]) * (100.0 if row["drift_unit"] == "PCT" else 1.0)
            reg_dates.add(td)
            reg_by_side[sd][(td, b)] = (
                float(row["lit_volume_brl_m"]), float(row["intraday_vol_pct"]),
                float(row["submitted_qty_brl_m"]), float(row["executed_fill_brl_m"]),
                float(row["unfilled_qty_brl_m"]), dr,
            )
    s_dates = sorted(reg_dates)
    nd = len(s_dates)

    def _sim_res(Q, V, rm, kp, rh):
        F = np.zeros_like(Q)
        U = np.zeros_like(Q)
        R = np.minimum(rm, kp * V[:, 0])
        for b in range(8):
            if b > 0:
                R = np.minimum(rm, np.maximum(0.0, R - F[:, b - 1]) + rh * V[:, b])
            F[:, b] = np.minimum(Q[:, b], R)
            U[:, b] = Q[:, b] - F[:, b]
        return F, U

    mats = {}
    res_p = {}
    dr_X, dr_y = [], []
    for sd in ("BUY", "SELL"):
        V = np.zeros((nd, 8)); vol = np.zeros((nd, 8)); Q = np.zeros((nd, 8))
        F = np.zeros((nd, 8)); U = np.zeros((nd, 8)); dr = np.zeros((nd, 8))
        for i, td in enumerate(s_dates):
            for b in range(8):
                V[i, b], vol[i, b], Q[i, b], F[i, b], U[i, b], dr[i, b] = reg_by_side[sd][(td, b)]
        mats[sd] = (V, vol)
        mk = Q > 0.0
        best_r = None
        for init_p in ([2.5, 0.45, 0.050], [3.3, 0.42, 0.052], [4.2, 0.40, 0.055]):
            cand = minimize(
                lambda th: float(np.mean((_sim_res(Q, V, *np.exp(th))[0][mk] - F[mk]) ** 2)),
                np.log(init_p), method="Nelder-Mead", options={"maxiter": 1000},
            )
            if best_r is None or cand.fun < best_r.fun:
                best_r = cand
        res_p[sd] = tuple(np.exp(best_r.x))
        dr_X.append(np.column_stack([np.ones(V.size), vol.ravel(), (U / V).ravel()]))
        dr_y.append(dr.ravel())
    bd = np.linalg.lstsq(np.vstack(dr_X), np.concatenate(dr_y), rcond=None)[0]

    s3_unf = {}
    for m in tiers:
        # Exact accounting identity: 250 sessions * (BUY + SELL waves) === planned annual gross turnover
        assert abs(tdays_27 * (float(np.sum(waves[m]["BUY"])) + float(np.sum(waves[m]["SELL"]))) - turn * tier_aum[m]) < 1e-6, f"Wave-turnover mismatch on {m}"
        cost_m = 0.0
        num_bps = 0.0
        den_q = 0.0
        for sd in ("BUY", "SELL"):
            V, vol = mats[sd]
            Q27 = np.tile(waves[m][sd], (nd, 1))
            _, U27 = _sim_res(Q27, V, *res_p[sd])
            dr27 = bd[0] + bd[1] * vol + bd[2] * (U27 / V)
            cost_m += float(np.sum(U27 * dr27 / 1e4) * (tdays_27 / nd))
            num_bps += float(np.sum(U27 * dr27))
            den_q += float(np.sum(Q27))
        s3_unf[m] = 10000.0 * cost_m / tier_aum[m]
        c_turn_norm = turn * (num_bps / den_q)
        assert abs(s3_unf[m] - c_turn_norm) < 1e-6, f"250d vs turnover-scaled mismatch on {m}: {s3_unf[m]} vs {c_turn_norm}"

    # 8. Combine & compare every single figure against figures.json
    max_diff_bps = 0.0
    max_diff_ir = 0.0
    ver_dial = "BRL_0M"
    broken = False
    for row in fig["tier_table"]:
        m = row["tier"]
        fee = 10000.0 * fixed_fee_m / tier_aum[m]
        ir = (gross_alpha - s2_adv[m] - s3_unf[m] - fee) / s1_vol[m]
        if not broken and ir >= ir_floor:
            ver_dial = m
        else:
            broken = True
        max_diff_bps = max(
            max_diff_bps,
            abs(s1_vol[m] - row["s1_active_vol_bps"]),
            abs(s2_adv[m] - row["s2_adv_sel_bps"]),
            abs(s3_unf[m] - row["s3_unfill_bps"]),
        )
        max_diff_ir = max(max_diff_ir, abs(ir - row["net_ir"]))

    assert ver_dial == fig["golden_dial"] == "BRL_250M", f"Dial mismatch: {ver_dial} vs {fig['golden_dial']}"
    assert max_diff_bps < 0.01, f"Component diff too large: {max_diff_bps}"
    assert max_diff_ir < 1e-5, f"Net IR diff too large: {max_diff_ir}"
    print(f"INDEPENDENT VERIFY PASS: ceiling={ver_dial}, max_diff_bps={max_diff_bps:.6f}, max_diff_ir={max_diff_ir:.8f}")


if __name__ == "__main__":
    verify_independent()
