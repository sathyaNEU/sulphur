#!/usr/bin/env python3
"""Read all shipped target/ files from disk and run the complete ag_task1 v6 analysis:
- Reconciles SQLite warehouse, CVM CDA NDJSON final audited vintages, 12 B3 ticker migrations,
  PUMA OMS July-2024 PCT->BPS cutover, Ash Wednesday half-sessions, TSV macro & BTC lending,
  and 2027 Excel capacity plan.
- Estimates Step 1 (CVM flow-weighted co-ownership fragility QMLE), Step 2 (B3 BTC three-way
  lending parity OLS), Step 3 (BUY/SELL daily-reset intraday resting-book reservoir replay),
  plus all 12x12x12 model-family variants, shortcuts, rigorous ML baselines, diagnostics,
  and SF1..SF12 sensitivity checks.
"""
import csv
import itertools
import json
import math
import os
import sqlite3
import sys

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import core  # noqa: E402


def load_pack_inputs(target_dir):
    # 1. SQLite mandate warehouse (daily_active_returns, monthly_portfolio_weights, b3_ticker_migrations)
    db_path = os.path.join(target_dir, "pinheiros_mandate_backtest_2022_2026.db")
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    mig_rows = cur.execute("SELECT legacy_ticker, canonical_ticker, effective_date, corporate_action_note FROM b3_ticker_migrations ORDER BY legacy_ticker").fetchall()
    mig_map = {r[0]: r[1] for r in mig_rows}

    ret_rows = cur.execute("SELECT trading_date, year_month, active_return_bps, ibov_20d_rv_pct, session_type FROM daily_active_returns ORDER BY trading_date").fetchall()
    wt_rows = cur.execute("SELECT year_month, ticker, sleeve, active_weight FROM monthly_portfolio_weights ORDER BY year_month, ticker").fetchall()
    conn.close()

    yms_60 = sorted({r[1] for r in ret_rows})
    ym_to_mo60 = {ym: i for i, ym in enumerate(yms_60)}
    day_dates = [r[0] for r in ret_rows]
    day_mo = np.array([ym_to_mo60[r[1]] for r in ret_rows], dtype=int)
    r_daily_bps = np.array([float(r[2]) for r in ret_rows], dtype=float)

    w_hist = np.zeros((len(yms_60), core.N_STOCKS_S1), dtype=float)
    for ym, tk, sleeve, wt in wt_rows:
        canon = mig_map.get(tk, tk)
        k = int(canon[2:]) - 1
        w_hist[ym_to_mo60[ym], k] = float(wt)
    smll_share_hist = np.sum(np.abs(w_hist[:, 100:]), axis=1)

    # 2. Macro TSV (60 months)
    mac_path = os.path.join(target_dir, "b3_macro_di1_ibov_2022_2026.tsv")
    rv_ibov_mo = np.zeros(len(yms_60), dtype=float)
    slope_all = {}
    with open(mac_path, encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            mo = ym_to_mo60[row["year_month"]]
            rv_ibov_mo[mo] = float(row["ibov_20d_rv_pct"])
            slope_all[row["year_month"]] = float(row["di1_selic_slope_bps"])

    # 3. CVM CDA NDJSON peer fund disclosures (keep FINAL_AUDITED only; also count PROVISIONAL for audit)
    ndj_path = os.path.join(target_dir, "cvm_peer_fund_disclosures_2022_2026.ndjson")
    final_recs = []
    prov_recs = []
    with open(ndj_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            if obj["filing_stage"] == "FINAL_AUDITED":
                final_recs.append(obj)
            else:
                prov_recs.append(obj)

    # Preserve canonical fund ordering by (fund_class_rank, fund_id)
    cls_rank = {"PENSION_EFPC": 0, "FIA_INST": 1, "MULTIMERCADO_D1": 2}
    fund_meta = {}
    for rec in final_recs:
        fund_meta[rec["fund_id"]] = rec["fund_class"]
    fund_ids = sorted(fund_meta.keys(), key=lambda fid: (cls_rank[fund_meta[fid]], fid))
    fid_to_idx = {fid: i for i, fid in enumerate(fund_ids)}
    fund_classes = [fund_meta[fid] for fid in fund_ids]
    n_funds = len(fund_ids)

    flow_pct = np.zeros((n_funds, len(yms_60)), dtype=float)
    fund_aum = np.zeros((n_funds, len(yms_60)), dtype=float)
    fund_flow_brl = np.zeros((n_funds, len(yms_60)), dtype=float)
    theta_panel = np.zeros((n_funds, len(yms_60), core.N_STOCKS_S1), dtype=float)

    for rec in final_recs:
        fi = fid_to_idx[rec["fund_id"]]
        mo = ym_to_mo60[rec["year_month"]]
        flow_pct[fi, mo] = float(rec["net_flow_pct"])
        fund_aum[fi, mo] = float(rec["aum_brl_m"])
        fund_flow_brl[fi, mo] = float(rec["net_flow_brl_m"])
        for raw_tk, val in rec["holdings"].items():
            canon = mig_map.get(raw_tk, raw_tk)
            k = int(canon[2:]) - 1
            theta_panel[fi, mo, k] = float(val)

    # 4. Capacity plan XLSX (Policy, Authorized Tiers, 2027 Weights, 2027 Baskets, 2027 Waves)
    plan_path = os.path.join(target_dir, "pinheiros_2027_capacity_plan.xlsx")
    wb = openpyxl.load_workbook(plan_path, data_only=True)
    policy = {}
    ws_p = wb["Policy_and_Forward_Curve"]
    for row in ws_p.iter_rows(min_row=2, values_only=True):
        if row[0] is not None:
            policy[str(row[0])] = row[1]

    tiers = []
    tier_aum = {}
    ws_t = wb["Authorized_Tiers"]
    for row in ws_t.iter_rows(min_row=2, values_only=True):
        if row[0] is not None:
            m = str(row[0])
            tiers.append(m)
            tier_aum[m] = float(row[1])
    mem_idx = {m: i for i, m in enumerate(tiers)}

    w_2027 = np.zeros((len(tiers), core.N_STOCKS_S1), dtype=float)
    ws_w = wb["Target_Portfolio_Weights_2027"]
    for row in ws_w.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        i = mem_idx[str(row[0])]
        k = int(str(row[1])[2:]) - 1
        w_2027[i, k] = float(row[3])

    baskets_raw = {m: ([], [], []) for m in tiers}
    ws_b = wb["Target_Execution_Baskets_2027"]
    for row in ws_b.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        m = str(row[0])
        k = int(str(row[1])[2:]) - 1
        sd = 1.0 if str(row[2]) == "BUY" else -1.0
        wt = float(row[3])
        baskets_raw[m][0].append(k)
        baskets_raw[m][1].append(sd)
        baskets_raw[m][2].append(wt)
    baskets_2027 = {
        m: (np.array(v[0], dtype=int), np.array(v[1], dtype=float), np.array(v[2], dtype=float))
        for m, v in baskets_raw.items()
    }

    waves_2027 = {m: {"BUY": np.zeros(8), "SELL": np.zeros(8)} for m in tiers}
    ws_wv = wb["Intraday_Wave_Schedules_2027"]
    for row in ws_wv.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        m = str(row[0])
        b = int(row[1]) - 1
        waves_2027[m]["BUY"][b] = float(row[3])
        waves_2027[m]["SELL"][b] = float(row[4])
    wb.close()

    # 5. B3 BTC Securities Lending TSV (2023-2026: 48 months x 500 stocks)
    yms_48 = [ym for ym in yms_60 if ym >= "2023-01"]
    ym_to_mo48 = {ym: i for i, ym in enumerate(yms_48)}
    slope_mo48 = np.array([slope_all[ym] for ym in yms_48], dtype=float)
    L_shares = np.zeros((core.S2_N_STOCKS, len(yms_48)), dtype=float)
    S_shares = np.zeros((core.S2_N_STOCKS, len(yms_48)), dtype=float)
    pool_shares = np.zeros(core.S2_N_STOCKS, dtype=float)

    btc_path = os.path.join(target_dir, "b3_btc_securities_lending_2023_2026.tsv")
    n_btc_rows = 0
    n_btc_migrated = 0
    with open(btc_path, encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            n_btc_rows += 1
            raw_tk = row["ticker"]
            if raw_tk in mig_map:
                n_btc_migrated += 1
            canon = mig_map.get(raw_tk, raw_tk)
            k = int(canon[2:]) - 1
            mo = ym_to_mo48[row["year_month"]]
            L_shares[k, mo] = float(row["margin_long_shares"])
            S_shares[k, mo] = float(row["margin_short_shares"])
            pool_shares[k] = float(row["lender_pool_shares"])

    # 6. Institutional Equity Fills CSV (32,000 rows, PCT -> BPS pre-2024-07-01, legacy tickers)
    fills_path = os.path.join(target_dir, "b3_institutional_fills_2023_2026.csv")
    f_mo, f_stk, f_side, f_rv, f_notk, f_mk = [], [], [], [], [], []
    n_fills_pct = 0
    n_fills_migrated = 0
    with open(fills_path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            raw_tk = row["ticker"]
            if raw_tk in mig_map:
                n_fills_migrated += 1
            canon = mig_map.get(raw_tk, raw_tk)
            f_mo.append(ym_to_mo48[row["year_month"]])
            f_stk.append(int(canon[2:]) - 1)
            f_side.append(1.0 if row["order_side"] == "BUY" else -1.0)
            f_rv.append(float(row["rv_20d_pct"]))
            f_notk.append(float(row["notional_brl_k"]))
            val = float(row["markout_5m_value"])
            if row["markout_unit"] == "PCT":
                n_fills_pct += 1
                val *= 100.0
            f_mk.append(val)

    # 7. Intraday Resting-Book CSV (19,936 regular rows + 40 Ash Wednesday half-session rows)
    book_path = os.path.join(target_dir, "b3_intraday_resting_book_2022_2026.csv")
    reg_dates_set = set()
    reg_store = {sd: {} for sd in core.S3_SIDES}
    ash_rows = []
    n_book_pct = 0
    with open(book_path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            dr = float(row["post_bar_drift_value"])
            if row["drift_unit"] == "PCT":
                n_book_pct += 1
                dr *= 100.0
            if row["session_type"] == "ASH_WEDNESDAY_HALF":
                ash_rows.append((
                    row["order_side"], float(row["lit_volume_brl_m"]),
                    float(row["intraday_vol_pct"]), float(row["unfilled_qty_brl_m"]), dr,
                ))
                continue
            td = row["trade_date"]
            b = int(row["bar_idx"]) - 1
            sd = row["order_side"]
            reg_dates_set.add(td)
            reg_store[sd][(td, b)] = (
                float(row["lit_volume_brl_m"]),
                float(row["intraday_vol_pct"]),
                float(row["submitted_qty_brl_m"]),
                float(row["executed_fill_brl_m"]),
                float(row["unfilled_qty_brl_m"]),
                dr,
            )

    reg_dates = sorted(reg_dates_set)
    nd = len(reg_dates)
    s3 = {}
    for sd in core.S3_SIDES:
        V = np.zeros((nd, 8), dtype=float)
        vol = np.zeros((nd, 8), dtype=float)
        Q = np.zeros((nd, 8), dtype=float)
        F = np.zeros((nd, 8), dtype=float)
        U = np.zeros((nd, 8), dtype=float)
        drift = np.zeros((nd, 8), dtype=float)
        for d_i, td in enumerate(reg_dates):
            for b in range(8):
                V[d_i, b], vol[d_i, b], Q[d_i, b], F[d_i, b], U[d_i, b], drift[d_i, b] = reg_store[sd][(td, b)]
        s3[sd] = {"V": V, "vol": vol, "Q": Q, "F": F, "U": U, "drift": drift}

    s1 = {
        "fund_ids": fund_ids,
        "fund_classes": fund_classes,
        "flow_pct": flow_pct,
        "fund_aum": fund_aum,
        "fund_flow_brl": fund_flow_brl,
        "theta_panel": theta_panel,
        "w_hist": w_hist,
        "w_2027": w_2027,
        "rv_ibov_mo": rv_ibov_mo,
        "slope_mo": np.array([slope_all[ym] for ym in yms_60], dtype=float),
        "day_mo": day_mo,
        "r_daily_bps": r_daily_bps,
        "smll_share_hist": smll_share_hist,
    }
    s2 = {
        "n_stocks": core.S2_N_STOCKS,
        "n_months": len(yms_48),
        "L_shares": L_shares,
        "S_shares": S_shares,
        "pool_shares": pool_shares,
        "slope_mo": slope_mo48,
        "f_mo": np.array(f_mo, dtype=int),
        "f_stk": np.array(f_stk, dtype=int),
        "f_side": np.array(f_side, dtype=float),
        "f_rv": np.array(f_rv, dtype=float),
        "f_notional_k": np.array(f_notk, dtype=float),
        "f_markout": np.array(f_mk, dtype=float),
        "baskets_2027": baskets_2027,
    }
    counts = {
        "n_regular_days": nd,
        "n_daily_returns": len(ret_rows),
        "n_monthly_weights": len(wt_rows),
        "n_ticker_migrations": len(mig_rows),
        "n_cvm_final": len(final_recs),
        "n_cvm_provisional": len(prov_recs),
        "n_cvm_total_lines": len(final_recs) + len(prov_recs),
        "n_fills": len(f_mo),
        "n_fills_pct_scaled": n_fills_pct,
        "n_fills_ticker_migrated": n_fills_migrated,
        "n_btc_rows": n_btc_rows,
        "n_btc_ticker_migrated": n_btc_migrated,
        "n_book_regular_rows": nd * 8 * 2,
        "n_book_ash_rows": len(ash_rows),
        "n_book_total_rows": nd * 8 * 2 + len(ash_rows),
        "n_book_pct_scaled": n_book_pct,
        "n_macro_months": len(yms_60),
    }
    return {
        "policy": policy,
        "tiers": tiers,
        "tier_aum": tier_aum,
        "waves_2027": waves_2027,
        "s1": s1,
        "s2": s2,
        "s3": s3,
        "reg_dates": reg_dates,
        "ash_rows": ash_rows,
        "mig_rows": mig_rows,
        "counts": counts,
    }


def run_analysis(target_dir):
    data = load_pack_inputs(target_dir)
    s1, s2, s3 = data["s1"], data["s2"], data["s3"]
    tiers = data["tiers"]
    reg_dates = data["reg_dates"]
    assert float(data["policy"]["forward_basket_rv_20d_pct"]) == core.RV_2027_PLAN, "forward_basket_rv_20d_pct mismatch"

    # Golden estimators (reading strictly from target/ arrays)
    g1 = core.fit_s1_fragility(s1, fit_mode="qmle", omega_mode="sample", pos_window="fy26", mo_start=0)
    g2 = core.fit_s2_three_way(s2, proxy="ratio", fit_start_mo=0, eval_window="fy26", robust="ols")
    g3 = core.fit_s3_reservoir(s3, day_start=0, loss="l2", pooled_res=False, drift_mode="pooled_ols")

    sh1 = core.s1_shortcuts(s1)
    sh2 = core.s2_shortcuts(s2)
    sh3 = core.s3_shortcuts(s3)

    # 12x12x12 model-family variant sweep
    s1_variants = [
        ("S1_v01_qmle_fy26",          g1["vols"]),
        ("S1_v02_ols_mo",             core.fit_s1_fragility(s1, "ols_mo",    "sample",   "fy26", 0)["vols"]),
        ("S1_v03_wls_mo",             core.fit_s1_fragility(s1, "wls_mo",    "sample",   "fy26", 0)["vols"]),
        ("S1_v04_gamma_glm",          core.fit_s1_fragility(s1, "gamma_glm", "sample",   "fy26", 0)["vols"]),
        ("S1_v05_huber_mo",           core.fit_s1_fragility(s1, "huber_mo",  "sample",   "fy26", 0)["vols"]),
        ("S1_v06_qmle_2023_26",       core.fit_s1_fragility(s1, "qmle",      "sample",   "fy26", 12)["vols"]),
        ("S1_v07_qmle_mad_omega",     core.fit_s1_fragility(s1, "qmle",      "mad",      "fy26", 0)["vols"]),
        ("S1_v08_qmle_winsor_omega",  core.fit_s1_fragility(s1, "qmle",      "winsor5",  "fy26", 0)["vols"]),
        ("S1_v09_qmle_brl_norm",      core.fit_s1_fragility(s1, "qmle",      "brl_norm", "fy26", 0)["vols"]),
        ("S1_v10_qmle_h2_26",         core.fit_s1_fragility(s1, "qmle",      "sample",   "h2_26", 0)["vols"]),
        ("S1_v11_qmle_q4_26",         core.fit_s1_fragility(s1, "qmle",      "sample",   "q4_26", 0)["vols"]),
        ("S1_v12_qmle_dec26",         core.fit_s1_fragility(s1, "qmle",      "sample",   "dec26", 0)["vols"]),
    ]
    s2_variants = [
        ("S2_v01_ols_ratio_fy26",     g2["drag"]),
        ("S2_v02_huber_ratio_fy26",   core.fit_s2_three_way(s2, "ratio",     0,  "fy26",  "huber")["drag"]),
        ("S2_v03_wls_ratio_fy26",     core.fit_s2_three_way(s2, "ratio",     0,  "fy26",  "wls_notional")["drag"]),
        ("S2_v04_ols_log_fy26",       core.fit_s2_three_way(s2, "log_ratio", 0,  "fy26",  "ols")["drag"]),
        ("S2_v05_ols_pool_fy26",      core.fit_s2_three_way(s2, "pool_norm", 0,  "fy26",  "ols")["drag"]),
        ("S2_v06_ols_sign_fy26",      core.fit_s2_three_way(s2, "sign",      0,  "fy26",  "ols")["drag"]),
        ("S2_v07_ols_2024_26",        core.fit_s2_three_way(s2, "ratio",     12, "fy26",  "ols")["drag"]),
        ("S2_v08_ols_2025_26",        core.fit_s2_three_way(s2, "ratio",     24, "fy26",  "ols")["drag"]),
        ("S2_v09_ols_h2_26",          core.fit_s2_three_way(s2, "ratio",     0,  "h2_26", "ols")["drag"]),
        ("S2_v10_ols_q4_26",          core.fit_s2_three_way(s2, "ratio",     0,  "q4_26", "ols")["drag"]),
        ("S2_v11_ols_dec26",          core.fit_s2_three_way(s2, "ratio",     0,  "dec26", "ols")["drag"]),
        ("S2_v12_huber_log_h2",       core.fit_s2_three_way(s2, "log_ratio", 12, "h2_26", "huber")["drag"]),
    ]
    d23 = sum(1 for d in reg_dates if d < "2023-01-01")
    d24 = sum(1 for d in reg_dates if d < "2024-01-01")
    d25 = sum(1 for d in reg_dates if d < "2025-01-01")
    s3_variants = [
        ("S3_v01_l2_side_ols",        g3["drag"]),
        ("S3_v02_l1_side_ols",        core.fit_s3_reservoir(s3, 0,   "l1",    False, "pooled_ols")["drag"]),
        ("S3_v03_huber_side_ols",     core.fit_s3_reservoir(s3, 0,   "huber", False, "pooled_ols")["drag"]),
        ("S3_v04_l2_pool_ols",        core.fit_s3_reservoir(s3, 0,   "l2",    True,  "pooled_ols")["drag"]),
        ("S3_v05_l1_pool_ols",        core.fit_s3_reservoir(s3, 0,   "l1",    True,  "pooled_ols")["drag"]),
        ("S3_v06_huber_pool_ols",     core.fit_s3_reservoir(s3, 0,   "huber", True,  "pooled_ols")["drag"]),
        ("S3_v07_l2_side_huber_dr",   core.fit_s3_reservoir(s3, 0,   "l2",    False, "huber")["drag"]),
        ("S3_v08_l2_side_clip_dr",    core.fit_s3_reservoir(s3, 0,   "l2",    False, "clipped_ols")["drag"]),
        ("S3_v09_l2_side_perside_dr", core.fit_s3_reservoir(s3, 0,   "l2",    False, "per_side_ols")["drag"]),
        ("S3_v10_l2_2023_26",         core.fit_s3_reservoir(s3, d23, "l2",    False, "pooled_ols")["drag"]),
        ("S3_v11_l2_2024_26",         core.fit_s3_reservoir(s3, d24, "l2",    False, "pooled_ols")["drag"]),
        ("S3_v12_l2_2025_26",         core.fit_s3_reservoir(s3, d25, "l2",    False, "pooled_ols")["drag"]),
    ]

    def combine(d1, d2, d3):
        return {m: core.net_ir_formula(d1[m], d2[m], d3[m], m) for m in tiers}

    golden_ir = combine(g1["vols"], g2["drag"], g3["drag"])
    golden_dial = core.dial_from_irs(golden_ir)

    # Full-factorial sweep
    flips = 0
    min_250 = 999.0
    max_300 = -999.0
    for (_, v1), (_, v2), (_, v3) in itertools.product(s1_variants, s2_variants, s3_variants):
        ir_c = combine(v1, v2, v3)
        if core.dial_from_irs(ir_c) != golden_dial:
            flips += 1
        min_250 = min(min_250, ir_c["BRL_250M"])
        max_300 = max(max_300, ir_c["BRL_300M"])

    # Compute 5-quintile Step 1 placebo table for deliverables & narrative
    omega_est = core._est_fund_omega(s1, "sample")
    phi_all = core._compute_phi_est(s1["w_hist"], s1["theta_panel"], omega_est)
    om_pen = np.array([omega_est[i] if c == "PENSION_EFPC" else 0.0 for i, c in enumerate(s1["fund_classes"])])
    om_fia = np.array([omega_est[i] if c == "FIA_INST" else 0.0 for i, c in enumerate(s1["fund_classes"])])
    om_fim = np.array([omega_est[i] if c == "MULTIMERCADO_D1" else 0.0 for i, c in enumerate(s1["fund_classes"])])
    phi_pen = core._compute_phi_est(s1["w_hist"], s1["theta_panel"], om_pen)
    phi_fim = core._compute_phi_est(s1["w_hist"], s1["theta_panel"], om_fim)
    u_all = core._compute_phi_est(s1["w_hist"], s1["theta_panel"], np.ones(len(omega_est)))

    r_c = s1["r_daily_bps"] - np.mean(s1["r_daily_bps"])
    rv_ann_mo = np.array([float(np.mean((r_c[s1["day_mo"] == mo] / 100.0) ** 2) * 250.0) for mo in range(core.N_MONTHS_S1)])
    rv_sq = s1["rv_ibov_mo"] ** 2
    q_order = np.argsort(phi_all)
    q_bins = [q_order[12 * b:12 * (b + 1)] for b in range(5)]
    quintiles = []
    X_full = np.column_stack([np.ones(60), rv_sq, phi_all])
    b_full = np.linalg.lstsq(X_full, rv_ann_mo, rcond=None)[0]
    pred_full = X_full @ b_full
    X_mac = np.column_stack([np.ones(60), rv_sq])
    pred_mac = X_mac @ np.linalg.lstsq(X_mac, rv_ann_mo, rcond=None)[0]
    X_unw = np.column_stack([np.ones(60), rv_sq, u_all])
    pred_unw = X_unw @ np.linalg.lstsq(X_unw, rv_ann_mo, rcond=None)[0]
    for b_idx, idx in enumerate(q_bins, start=1):
        quintiles.append({
            "quintile": f"Q{b_idx}",
            "n_months": int(len(idx)),
            "mean_phi": float(np.mean(phi_all[idx])),
            "mean_unweighted_u": float(np.mean(u_all[idx])),
            "realized_var_pct2": float(np.mean(rv_ann_mo[idx])),
            "realized_vol_bps": float(100.0 * math.sqrt(np.mean(rv_ann_mo[idx]))),
            "pred_fragility_vol_bps": float(100.0 * math.sqrt(max(np.mean(pred_full[idx]), 1.0))),
            "pred_macro_vol_bps": float(100.0 * math.sqrt(max(np.mean(pred_mac[idx]), 1.0))),
            "pred_unweighted_vol_bps": float(100.0 * math.sqrt(max(np.mean(pred_unw[idx]), 1.0))),
        })

    # Fund class summary statistics (flow SD & variance ratio)
    fund_class_summary = {}
    for cls in ("PENSION_EFPC", "FIA_INST", "MULTIMERCADO_D1"):
        idx = [i for i, c in enumerate(s1["fund_classes"]) if c == cls]
        om_c = omega_est[idx]
        fund_class_summary[cls] = {
            "n_funds": len(idx),
            "mean_flow_sd_pct": float(np.mean(np.sqrt(om_c))),
            "mean_flow_var_pct2": float(np.mean(om_c)),
            "mean_aum_brl_m": float(np.mean(s1["fund_aum"][idx, :])),
        }

    # SF4 check: keeping vs excluding Ash Wednesday half-sessions in Step 3 drift OLS
    V_all = np.concatenate([s3[sd]["V"].ravel() for sd in core.S3_SIDES] + [[r[1] for r in data["ash_rows"]]])
    vol_all = np.concatenate([s3[sd]["vol"].ravel() for sd in core.S3_SIDES] + [[r[2] for r in data["ash_rows"]]])
    U_all = np.concatenate([s3[sd]["U"].ravel() for sd in core.S3_SIDES] + [[r[3] for r in data["ash_rows"]]])
    dr_all = np.concatenate([s3[sd]["drift"].ravel() for sd in core.S3_SIDES] + [[r[4] for r in data["ash_rows"]]])
    b_ash_incl = np.linalg.lstsq(np.column_stack([np.ones(len(dr_all)), vol_all, U_all / V_all]), dr_all, rcond=None)[0]
    s3_ash_incl = {}
    for m in tiers:
        K_m = core.TIER_OF[m]
        cb = 0.0
        for sd in core.S3_SIDES:
            rm, kp, rh = g3["res_params"][sd]
            V = s3[sd]["V"]
            vol = s3[sd]["vol"]
            Q27 = np.tile(core.WAVES_2027[m], (V.shape[0], 1))
            _, U27 = core.replay_reservoir(Q27, V, rm, kp, rh, noise_sig=0.0)
            dr27 = b_ash_incl[0] + b_ash_incl[1] * vol + b_ash_incl[2] * (U27 / V)
            cb += float(np.sum(U27 * dr27 / 1e4) * (core.TRADING_DAYS_2027 / V.shape[0]))
        s3_ash_incl[m] = 10000.0 * cb / K_m
    sf4_max_diff_bps = max(abs(s3_ash_incl[m] - g3["drag"][m]) for m in tiers)

    # SF13 exact accounting check: 250-session direct replay vs 12.0x turnover-normalized wave scaling
    sf13_max_diff_bps = 0.0
    for m in tiers:
        K_m = core.TIER_OF[m]
        cb_250 = 0.0
        num_cost_bps = 0.0
        den_q = 0.0
        for sd in core.S3_SIDES:
            rm, kp, rh = g3["res_params"][sd]
            b0, b1, b2 = g3["drift_params"][sd]
            V = s3[sd]["V"]
            vol = s3[sd]["vol"]
            Q27 = np.tile(core.WAVES_2027[m], (V.shape[0], 1))
            _, U27 = core.replay_reservoir(Q27, V, rm, kp, rh, noise_sig=0.0)
            dr27 = b0 + b1 * vol + b2 * (U27 / V)
            cb_250 += float(np.sum(U27 * dr27 / 1e4) * (core.TRADING_DAYS_2027 / V.shape[0]))
            num_cost_bps += float(np.sum(U27 * dr27))
            den_q += float(np.sum(Q27))
        c_250 = 10000.0 * cb_250 / K_m
        c_turn = core.TURNOVER_MULT * (num_cost_bps / den_q)
        sf13_max_diff_bps = max(sf13_max_diff_bps, abs(c_250 - c_turn))

    # Deterministic mean-depth E[V] reservoir replay (Jensen's inequality diagnostic)
    s3_det_mean_v = {}
    for m in tiers:
        K_m = core.TIER_OF[m]
        cb_det = 0.0
        for sd in core.S3_SIDES:
            rm, kp, rh = g3["res_params"][sd]
            b0, b1, b2 = g3["drift_params"][sd]
            V_mean = np.mean(s3[sd]["V"], axis=0, keepdims=True)
            vol_mean = np.mean(s3[sd]["vol"], axis=0, keepdims=True)
            Q27 = core.WAVES_2027[m][None, :]
            _, U27 = core.replay_reservoir(Q27, V_mean, rm, kp, rh, noise_sig=0.0)
            dr27 = b0 + b1 * vol_mean + b2 * (U27 / V_mean)
            cb_det += float(np.sum(U27 * dr27 / 1e4) * core.TRADING_DAYS_2027)
        s3_det_mean_v[m] = 10000.0 * cb_det / K_m
    s3_det_ir = combine(g1["vols"], g2["drag"], s3_det_mean_v)
    s3_det_dial = core.dial_from_irs(s3_det_ir)

    # Hardening diagnostics: Step 1 unweighted pen/FIM ratio, full W rank, N_eff correlation, 5-yr avg CVM;
    # Step 2 BTC 2023-vs-2026 corr, fill-count continuity, and 250M/400M contrarian/crowded basket shares
    pen_idx = [i for i, c in enumerate(s1["fund_classes"]) if c == "PENSION_EFPC"]
    fim_idx = [i for i, c in enumerate(s1["fund_classes"]) if c == "MULTIMERCADO_D1"]
    ov_pen_abs = float(np.mean(np.sum(np.abs(np.einsum("ms,fms->fm", s1["w_hist"], s1["theta_panel"][pen_idx])), axis=0)))
    ov_fim_abs = float(np.mean(np.sum(np.abs(np.einsum("ms,fms->fm", s1["w_hist"], s1["theta_panel"][fim_idx])), axis=0)))
    s1_unwt_pen_fim_ratio = ov_pen_abs / max(ov_fim_abs, 1e-12)
    W_comb = np.vstack([s1["w_hist"], s1["w_2027"]])
    s1_rank_w_combined = int(np.linalg.matrix_rank(W_comb, tol=1e-6))
    w_smll_hist = s1["w_hist"][:, 100:]
    neff_smll_hist = (np.sum(np.abs(w_smll_hist), axis=1) ** 2) / np.sum(w_smll_hist ** 2, axis=1)
    s1_corr_neff_phi = float(np.corrcoef(neff_smll_hist, phi_all)[0, 1])
    th_5yr = np.mean(s1["theta_panel"], axis=1)
    phi_27_5yr = core._compute_phi_est(s1["w_2027"], th_5yr, omega_est)
    s1_5yr_cvm_vols = {
        m: float(100.0 * math.sqrt(g1["b0"] + g1["b1"] * (core.S1_RV_IBOV_2027 ** 2) + g1["b2"] * phi_27_5yr[i]))
        for i, m in enumerate(tiers)
    }

    M_s2 = core._proxy_m(s2, "ratio")
    s2_btc_corr_23_26 = float(np.corrcoef(np.mean(M_s2[:, :12], axis=1), np.mean(M_s2[:, 36:48], axis=1))[0, 1])
    fill_counts = np.bincount(s2["f_stk"], minlength=core.S2_N_STOCKS)
    s_fc = np.sort(fill_counts)
    low_fc = s_fc[s_fc <= 150]
    s2_max_fill_gap_le_150 = int(np.max(np.diff(low_fc))) if len(low_fc) > 1 else 0
    m26_s2 = core._m_2027_est(M_s2, "fy26")
    st250, sd250, _ = s2["baskets_2027"]["BRL_250M"]
    st400, sd400, _ = s2["baskets_2027"]["BRL_400M"]
    s2_250m_contrarian_pct = float(100.0 * np.mean((m26_s2[st250] * sd250 * core.SLOPE_2027_FWD) < 0.0))
    s2_400m_crowded_pct = float(100.0 * np.mean((m26_s2[st400] * sd400 * core.SLOPE_2027_FWD) > 0.0))

    # Tier-level summary table
    tier_table = []
    for m in tiers:
        K_m = core.TIER_OF[m]
        s1v = g1["vols"][m]
        s2v = g2["drag"][m]
        s3v = g3["drag"][m]
        fee = core.FIXED_FEE_BPS[m]
        net_a = core.GROSS_ALPHA_CHARTER_BPS - s2v - s3v - fee
        ir = golden_ir[m]
        tier_table.append({
            "tier": m,
            "aum_brl_m": K_m,
            "gross_alpha_bps": core.GROSS_ALPHA_CHARTER_BPS,
            "s1_active_vol_bps": s1v,
            "s2_adv_sel_bps": s2v,
            "s3_unfill_bps": s3v,
            "fixed_fee_bps": fee,
            "net_alpha_bps": net_a,
            "net_ir": ir,
            "clears_floor": bool(ir >= core.IR_FLOOR),
            "compliant_ceiling_prefix": bool(K_m <= core.TIER_OF[golden_dial]),
            "s1_phi_2027": float(g1["phi_27"][tiers.index(m)]),
        })

    # Routes & lattice
    h1, h2, h3 = sh1["rolling_2026"], sh2["main_ols"], sh3["marginal"]
    rig1, rig2, rig3 = sh1["gbdt"], sh2["gbdt"], sh3["gbdt_1lag"]
    routes = {
        "golden": {"dial": golden_dial, "ir": golden_ir, "s1": g1["vols"], "s2": g2["drag"], "s3": g3["drag"]},
        "reflex": {"dial": core.dial_from_irs(combine(h1, h2, h3)), "ir": combine(h1, h2, h3), "s1": h1, "s2": h2, "s3": h3},
        "direct": {"dial": core.dial_from_irs(combine(sh1["sample"], sh2["main_ols"], sh3["static"])),
                   "ir": combine(sh1["sample"], sh2["main_ols"], sh3["static"]),
                   "s1": sh1["sample"], "s2": sh2["main_ols"], "s3": sh3["static"]},
        "rigorous_ml": {"dial": core.dial_from_irs(combine(rig1, rig2, rig3)), "ir": combine(rig1, rig2, rig3),
                        "s1": rig1, "s2": rig2, "s3": rig3},
        "drop_S1": {"dial": core.dial_from_irs(combine(h1, g2["drag"], g3["drag"])), "ir": combine(h1, g2["drag"], g3["drag"])},
        "drop_S2": {"dial": core.dial_from_irs(combine(g1["vols"], h2, g3["drag"])), "ir": combine(g1["vols"], h2, g3["drag"])},
        "drop_S3": {"dial": core.dial_from_irs(combine(g1["vols"], g2["drag"], h3)), "ir": combine(g1["vols"], g2["drag"], h3)},
        "drop_S1_S2": {"dial": core.dial_from_irs(combine(h1, h2, g3["drag"])), "ir": combine(h1, h2, g3["drag"])},
        "drop_S1_S3": {"dial": core.dial_from_irs(combine(h1, g2["drag"], h3)), "ir": combine(h1, g2["drag"], h3)},
        "drop_S2_S3": {"dial": core.dial_from_irs(combine(g1["vols"], h2, h3)), "ir": combine(g1["vols"], h2, h3)},
        "one_fact_S1_unwt": {"dial": core.dial_from_irs(combine(sh1["unweighted"], g2["drag"], g3["drag"])),
                             "ir": combine(sh1["unweighted"], g2["drag"], g3["drag"]), "s1": sh1["unweighted"]},
        "one_fact_S2_4yr": {"dial": core.dial_from_irs(combine(g1["vols"], sh2["one_fact_4yr_m"], g3["drag"])),
                            "ir": combine(g1["vols"], sh2["one_fact_4yr_m"], g3["drag"]), "s2": sh2["one_fact_4yr_m"]},
        "one_fact_S3_mdr": {"dial": core.dial_from_irs(combine(g1["vols"], g2["drag"], sh3["one_fact_mean_drift"])),
                            "ir": combine(g1["vols"], g2["drag"], sh3["one_fact_mean_drift"]), "s3": sh3["one_fact_mean_drift"]},
    }

    # Six clean domain-native valid routes (matching DESIGN_NOTE.md & submission.md)
    s1_v = dict(s1_variants)
    s2_v = dict(s2_variants)
    s3_v = dict(s3_variants)
    valid_routes = []
    for label, k1, k2, k3 in [
        ("Daily Gaussian QMLE (sample flow variance, FY26 holdings) + BTC ratio OLS + per-side L2 reservoir replay", "S1_v01_qmle_fy26", "S2_v01_ols_ratio_fy26", "S3_v01_l2_side_ols"),
        ("Monthly Gamma GLM active variance + Huber-robust BTC ratio regression + pooled L1 reservoir replay", "S1_v04_gamma_glm", "S2_v02_huber_ratio_fy26", "S3_v05_l1_pool_ols"),
        ("Monthly iterative WLS active variance + notional-weighted WLS BTC regression + Huber excess-demand drift", "S1_v03_wls_mo", "S2_v03_wls_ratio_fy26", "S3_v07_l2_side_huber_dr"),
        ("MAD-robust peer flow variance + log-ratio BTC imbalance log(L/S) + per-side excess-demand drift OLS", "S1_v07_qmle_mad_omega", "S2_v04_ols_log_fy26", "S3_v09_l2_side_perside_dr"),
        ("Winsorized (5%/95%) peer flow variance + pool-normalized BTC imbalance (L-S)/pool + 2023-2026 replay", "S1_v08_qmle_winsor_omega", "S2_v05_ols_pool_fy26", "S3_v10_l2_2023_26"),
        ("H2-2026 CVM holdings snapshot + Q4-2026 BTC positioning snapshot + clipped-bar excess-demand drift OLS", "S1_v10_qmle_h2_26", "S2_v10_ols_q4_26", "S3_v08_l2_side_clip_dr"),
    ]:
        ir_r = combine(s1_v[k1], s2_v[k2], s3_v[k3])
        valid_routes.append({
            "label": label,
            "dial": core.dial_from_irs(ir_r),
            "ir_250M": ir_r["BRL_250M"],
            "ir_300M": ir_r["BRL_300M"],
            "S1_Vol_350M": s1_v[k1]["BRL_350M"],
            "S1_Vol_400M": s1_v[k1]["BRL_400M"],
            "S2_AdvSel_250M": s2_v[k2]["BRL_250M"],
            "S2_AdvSel_400M": s2_v[k2]["BRL_400M"],
            "S3_Unfill_300M": s3_v[k3]["BRL_300M"],
            "S3_Unfill_400M": s3_v[k3]["BRL_400M"],
        })

    # Graded figure bands (outer envelope of 12-variant range with 0.17 bps rounding cushion and +-3% floor)
    def _band(golden_val, vals, extra_lo=None):
        lo = min(math.floor((min(vals) - 0.17) * 10.0) / 10.0, round(golden_val * 0.97, 1))
        if extra_lo is not None:
            lo = min(lo, float(extra_lo))
        hi = max(math.ceil((max(vals) + 0.17) * 10.0) / 10.0, round(golden_val * 1.03, 1))
        return {"golden": float(golden_val), "variant_min": float(min(vals)), "variant_max": float(max(vals)),
                "band_lo": float(lo), "band_hi": float(hi), "spread": float(max(vals) - min(vals))}

    # Linear-variance neighbor with macro slope and SMLL controls alongside Phi_m (BRL 400M ~ 1146.6 bps/yr)
    smll_2027 = np.sum(np.abs(s1["w_2027"][:, 100:]), axis=1) / np.sum(np.abs(s1["w_2027"]), axis=1)
    X_s1_ctrl = np.column_stack([np.ones(60), rv_sq, s1["slope_mo"], s1["smll_share_hist"], phi_all])
    b_s1_ctrl = np.linalg.lstsq(X_s1_ctrl, rv_ann_mo, rcond=None)[0]
    th26_s1 = core._theta_2027_est(s1, "fy26")
    phi27_s1 = core._compute_phi_est(s1["w_2027"], th26_s1, omega_est)
    s1_ctrl_400M = float(100.0 * math.sqrt(
        b_s1_ctrl[0] + b_s1_ctrl[1] * (core.S1_RV_IBOV_2027 ** 2)
        + b_s1_ctrl[2] * core.SLOPE_2027_FWD + b_s1_ctrl[3] * smll_2027[-1] + b_s1_ctrl[4] * phi27_s1[-1]
    ))

    d26 = sum(1 for d in reg_dates if d < "2026-01-01")
    s3_n_burst_2026_side_sessions = int(sum(
        int(np.sum(np.sum(s3[sd]["Q"][d26:] > 0.0, axis=1) >= 4))
        for sd in core.S3_SIDES
    ))

    graded_bands = {
        "S1_Vol_350M": _band(g1["vols"]["BRL_350M"], [v["BRL_350M"] for _, v in s1_variants]),
        "S1_Vol_400M": _band(g1["vols"]["BRL_400M"], [v["BRL_400M"] for _, v in s1_variants],
                             extra_lo=math.floor(s1_ctrl_400M - 0.5)),
        "S2_AdvSel_250M": _band(g2["drag"]["BRL_250M"], [v["BRL_250M"] for _, v in s2_variants]),
        "S2_AdvSel_400M": _band(g2["drag"]["BRL_400M"], [v["BRL_400M"] for _, v in s2_variants]),
        "S3_Unfill_300M": _band(g3["drag"]["BRL_300M"], [v["BRL_300M"] for _, v in s3_variants]),
        "S3_Unfill_400M": _band(g3["drag"]["BRL_400M"], [v["BRL_400M"] for _, v in s3_variants]),
    }

    return {
        "counts": data["counts"],
        "policy": data["policy"],
        "mig_rows": data["mig_rows"],
        "golden_dial": golden_dial,
        "golden_aum_brl_m": core.TIER_OF[golden_dial],
        "tier_table": tier_table,
        "graded_bands": graded_bands,
        "params": {
            "s1_qmle": {"b0": g1["b0"], "b1": g1["b1"], "b2": g1["b2"]},
            "s2_ols": {"alpha0": float(g2["beta"][0]), "gamma_rv": float(g2["beta"][1]),
                       "gamma_absslp": float(g2["beta"][2]), "beta_3way": float(g2["beta"][3])},
            "s3_reservoir": {sd: {"R_max": float(v[0]), "kappa": float(v[1]), "rho": float(v[2])}
                             for sd, v in g3["res_params"].items()},
            "s3_drift": {"d0": float(g3["drift_params"]["BUY"][0]),
                         "d1": float(g3["drift_params"]["BUY"][1]),
                         "d2": float(g3["drift_params"]["BUY"][2])},
        },
        "diagnostics": {
            "s1_placebo": sh1["placebo"],
            "s1_quintiles": quintiles,
            "s1_fund_classes": fund_class_summary,
            "s2_rmse_main_bps": sh2["diag_rmse_main"],
            "s2_rmse_3way_bps": sh2["diag_rmse_3way"],
            "s2_rmse_ratio": sh2["diag_ratio"],
            "s3_burst_rmse_gbdt_brl_m": sh3["burst_rmse_gbdt"],
            "s3_burst_rmse_res_brl_m": sh3["burst_rmse_res"],
            "s3_burst_rmse_ratio": sh3["burst_ratio"],
            "s3_n_burst_2026_side_sessions": s3_n_burst_2026_side_sessions,
            "sf4_ash_max_diff_bps": float(sf4_max_diff_bps),
            "sf13_turnover_wave_max_diff_bps": float(sf13_max_diff_bps),
            "s3_det_mean_v": {k: float(v) for k, v in s3_det_mean_v.items()},
            "s3_det_ir": {k: float(v) for k, v in s3_det_ir.items()},
            "s3_det_dial": s3_det_dial,
            "s1_unwt_pen_fim_ratio": float(s1_unwt_pen_fim_ratio),
            "s1_rank_w_combined": int(s1_rank_w_combined),
            "s1_corr_neff_phi": float(s1_corr_neff_phi),
            "s1_5yr_cvm_vols": s1_5yr_cvm_vols,
            "s2_btc_corr_23_26": float(s2_btc_corr_23_26),
            "s2_max_fill_gap_le_150": int(s2_max_fill_gap_le_150),
            "s2_250m_contrarian_pct": float(s2_250m_contrarian_pct),
            "s2_400m_crowded_pct": float(s2_400m_crowded_pct),
        },
        "shortcuts": {"s1": sh1, "s2": sh2, "s3": sh3},
        "routes": routes,
        "valid_routes": valid_routes,
        "sweep": {
            "n_combinations": 1728,
            "flips": flips,
            "min_ir_250M": float(min_250),
            "max_ir_300M": float(max_300),
            "min_clearance_250M": float(min_250 - core.IR_FLOOR),
            "max_clearance_300M": float(max_300 - core.IR_FLOOR),
        },
    }


if __name__ == "__main__":
    tdir = os.path.join(TASK_DIR, "target")
    res = run_analysis(tdir)
    print("Golden Ceiling:", res["golden_dial"], "| Flips:", f"{res['sweep']['flips']}/1728")
    for row in res["tier_table"]:
        print(f"  {row['tier']}: S1={row['s1_active_vol_bps']:7.2f} S2={row['s2_adv_sel_bps']:6.2f} "
              f"S3={row['s3_unfill_bps']:6.2f} Fee={row['fixed_fee_bps']:6.2f} "
              f"NetA={row['net_alpha_bps']:7.2f} IR={row['net_ir']:.4f} ({'PASS' if row['clears_floor'] else 'FAIL'})")
    print("SF4 Ash Wed max diff bps:", round(res["diagnostics"]["sf4_ash_max_diff_bps"], 5))
