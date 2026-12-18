#!/usr/bin/env python3
"""verify.py: Independent bundle-only verifier for ag_task1 v7.5.

NEVER imports core.py, analysis.py, pack.py, docs.py, results.py, deliver.py, or writeup.py.
Independently reads ONLY shipped files in ag_task1/target/, recomputes Step 1, Step 2, Step 3,
and the FY2027 Combine forecast from scratch using basic numpy/pandas/stdlib logic, and asserts
exact agreement against golden/fy2027_quarterly_net_return_forecast.csv,
golden/bennelong_fy2027_strategy_forecast.xlsx (cached values), and generator/figures.json.
"""
import collections
import datetime as dt
import json
import math
import os
import sys

import numpy as np
import openpyxl
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")

QUARTERS = ["Q1_2027", "Q2_2027", "Q3_2027", "Q4_2027"]
VOL_TGT_BPS = 400.0
MAX_LEV = 1.25
MGMT_FEE_Q_BPS = 37.5
HURDLE_BPS = 195.0
Q_DAYS = 63
NET_BROK_RATE = 4.20 * (1.0 + 0.10 * 0.25) / 10000.0
FRANK_GROSS = 30.0 / 70.0
AS_OF = dt.date(2026, 12, 30)


def ato_clear_days(acq, exd, disp, windows):
    end_lim = exd + dt.timedelta(days=45)
    ev = disp if disp is not None else AS_OF
    eff = min(ev, end_lim)
    if eff <= acq:
        return 0
    last_d = eff - dt.timedelta(days=1) if (disp is not None and disp <= end_lim) else eff
    first_d = acq + dt.timedelta(days=1)
    if last_d < first_d:
        return 0
    gross = (last_d - first_d).days + 1
    hedged = set()
    for a, b in windows:
        lo, hi = max(first_d, a), min(last_d, b)
        cur = lo
        while cur <= hi:
            hedged.add(cur)
            cur += dt.timedelta(days=1)
    return max(0, gross - len(hedged))


def main():
    # 1. Load RBA FX and trading calendar
    fx = pd.read_csv(os.path.join(TARGET_DIR, "rba_fx_rates_daily_2022_2026.csv"))
    dates = fx["trade_date"].tolist()
    d2i = {d: i for i, d in enumerate(dates)}
    T = len(dates)
    fx_map = {
        "AUD": np.ones(T),
        "USD": fx["aud_per_usd"].to_numpy(float),
        "GBP": fx["aud_per_gbp"].to_numpy(float),
        "NZD": fx["aud_per_nzd"].to_numpy(float),
    }

    # 2. Load JSONL master & corporate actions
    secs = {}
    splits = []
    takeovers = []
    divs = {}
    with open(os.path.join(TARGET_DIR, "asx_security_master_and_actions_2022_2026.jsonl"), encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            rt = rec["record_type"]
            if rt == "SECURITY_MASTER":
                secs[rec["asx_code"]] = rec
            elif rt in ("STOCK_SPLIT", "REVERSE_CONSOLIDATION"):
                splits.append(rec)
            elif rt == "CASH_TAKEOVER_EXIT":
                takeovers.append(rec)
            elif rt == "DIVIDEND_EVENT":
                divs[rec["div_id"]] = rec

    codes = list(secs.keys())
    c2i = {c: i for i, c in enumerate(codes)}
    N = len(codes)

    # 3. Load daily prices Parquet & convert to AUD
    px_df = pd.read_parquet(os.path.join(TARGET_DIR, "asx_daily_prices_2022_2026.parquet"))
    px_home = np.full((T, N), np.nan, dtype=float)
    t_idx = px_df["trade_date"].map(d2i).to_numpy(int)
    c_idx = px_df["asx_code"].map(c2i).to_numpy(int)
    px_home[t_idx, c_idx] = px_df["close_price_home"].to_numpy(float)
    px_aud = np.zeros((T, N), dtype=float)
    for code, i in c2i.items():
        s = secs[code]
        col = np.nan_to_num(px_home[:, i], nan=0.0)
        px_aud[:, i] = col * fx_map[s["home_ccy"]] / float(s["cdi_ratio"])

    # 4. Load daily holdings Parquet
    hold = pd.read_parquet(os.path.join(TARGET_DIR, "asx_daily_holdings_2022_2026.parquet"))
    sh_mat = np.zeros((T, N), dtype=float)
    sh_mat[hold["trade_date"].map(d2i).to_numpy(int), hold["asx_code"].map(c2i).to_numpy(int)] = (
        hold["eod_shares"].to_numpy(float)
    )

    # 5. Load broker fills -> daily cash flow and net brokerage in AUD
    fills = pd.read_csv(os.path.join(TARGET_DIR, "asx_broker_fills_2022_2026.csv"))
    fill_cf = np.zeros(T, dtype=float)
    brok_aud = np.zeros(T, dtype=float)
    for r in fills.itertuples(index=False):
        ti = d2i[r.trade_date]
        s = secs[r.asx_code]
        p_aud = float(r.exec_price_local) * fx_map[s["home_ccy"]][ti] / float(s["cdi_ratio"])
        sgn = 1.0 if r.side == "BUY" else -1.0
        notl = float(r.shares) * p_aud
        fill_cf[ti] -= sgn * notl
        brok_aud[ti] += notl * NET_BROK_RATE

    # 6. Takeover cash proceeds & Step 1 capital P&L + deployed capital
    tko_cf = np.zeros(T, dtype=float)
    for tk in takeovers:
        ti = d2i[tk["eff_date"]]
        tko_cf[ti] += float(tk["total_cash_proceeds_aud"])

    mv_t = np.sum(sh_mat * px_aud, axis=1)
    cap_pnl_t = np.zeros(T, dtype=float)
    cap_pnl_t[1:] = (mv_t[1:] - mv_t[:-1]) + fill_cf[1:] + tko_cf[1:] - brok_aud[1:]
    dep_prev = 0.5 * np.sum(np.abs(sh_mat[:-1] * px_aud[:-1]), axis=1)
    r_daily_1x = cap_pnl_t[1:] / dep_prev

    # Group into 20 historical quarters (days 1..T-1)
    q_labels = [f"{d[:4]}Q{(int(d[5:7]) - 1)//3 + 1}" for d in dates[1:]]
    q_ret_sum = collections.defaultdict(float)
    for idx_d, ql in enumerate(q_labels):
        q_ret_sum[ql] += r_daily_1x[idx_d]

    q_alphas = [10000.0 * q_ret_sum[ql] for ql in sorted(q_ret_sum.keys())]
    s1_alpha = float(np.mean(q_alphas))
    s1_pnl_5yr_m = float(s1_alpha * 20.0 * 250.0 / 10000.0)
    mean_dep_m = float(np.mean(dep_prev) / 1e6)

    # 7. Step 2: pure-AUD quarterly net carry (zero FX/CDI/prices)
    hw = pd.read_csv(os.path.join(TARGET_DIR, "asx_sector_hedge_windows_2022_2026.csv"))
    sec_wins = collections.defaultdict(list)
    for r in hw.itertuples(index=False):
        sec_wins[r.gics_sector].append((dt.date.fromisoformat(r.start_date), dt.date.fromisoformat(r.end_date)))

    q_carry_yr = collections.defaultdict(lambda: [0.0] * 5)

    # Long FIFO tax lots
    lots = pd.read_csv(os.path.join(TARGET_DIR, "ato_fifo_tax_lots_2022_2026.csv"))
    for r in lots.itertuples(index=False):
        dv = divs[r.div_id]
        ex_d = dt.date.fromisoformat(str(r.ex_date))
        acq_d = dt.date.fromisoformat(str(r.acq_date))
        disp_d = None if pd.isna(r.disp_date) or str(r.disp_date).strip() == "" else dt.date.fromisoformat(str(r.disp_date))
        ex_q = (ex_d.month - 1) // 3
        yr_i = ex_d.year - 2022
        cash_aud = float(r.cash_div_aud)
        fp = float(dv["franking_pct"])
        sec = secs[r.asx_code]["gics_sector"]
        cd = ato_clear_days(acq_d, ex_d, disp_d, sec_wins[sec])
        q_carry_yr[ex_q][yr_i] += cash_aud
        if cd >= 45:
            q_carry_yr[ex_q][yr_i] += cash_aud * fp * FRANK_GROSS

    # Short prime-broker ex-date stock borrows
    loan = pd.read_csv(os.path.join(TARGET_DIR, "prime_broker_stock_loan_2022_2026.csv"))
    loan_ex = loan[loan["borrow_event_type"] == "EX_DIV_ALLOC"]
    for r in loan_ex.itertuples(index=False):
        dv = divs[r.div_id]
        ex_d = dt.date.fromisoformat(str(r.borrow_date))
        ex_q = (ex_d.month - 1) // 3
        yr_i = ex_d.year - 2022
        cash_aud = float(r.shares_borrowed) * float(dv["cash_div_ps_aud"])
        fp = float(dv["franking_pct"])
        q_carry_yr[ex_q][yr_i] -= cash_aud
        if r.lender_domicile == "AU_RESIDENT_SUPER":
            q_carry_yr[ex_q][yr_i] -= cash_aud * fp * FRANK_GROSS

    s2_carry_m = {QUARTERS[q]: float(np.mean(q_carry_yr[q]) / 1e6) for q in range(4)}

    # 8. Step 3: Split-adjusted 5-year ASX stock returns over FY2027 target weights
    split_mat = np.ones((T, N), dtype=float)
    for sp in splits:
        split_mat[d2i[sp["eff_date"]], c2i[sp["asx_code"]]] *= float(sp["share_ratio"])
    ret_mat = np.zeros((T - 1, N), dtype=float)
    for t in range(1, T):
        p0 = px_home[t - 1, :]
        p1 = px_home[t, :]
        ok = np.isfinite(p0) & np.isfinite(p1) & (p0 > 0)
        r_vec = np.zeros(N, dtype=float)
        r_vec[ok] = (p1[ok] * split_mat[t, ok]) / p0[ok] - 1.0
        ret_mat[t - 1, :] = r_vec

    tgt = pd.read_csv(os.path.join(TARGET_DIR, "bennelong_fy2027_target_weights.csv"))
    s3_vol = {}
    for q in QUARTERS:
        sub = tgt[tgt["forecast_quarter"] == q]
        w = np.zeros(N, dtype=float)
        for r in sub.itertuples(index=False):
            w[c2i[r.asx_code]] = float(r.target_weight_1x)
        p_ret = ret_mat @ w
        s3_vol[q] = float(np.std(p_ret, ddof=1) * math.sqrt(Q_DAYS) * 10000.0)

    # 9. Combine
    net_q = {}
    for q in QUARTERS:
        lev = min(MAX_LEV, VOL_TGT_BPS / s3_vol[q])
        c_1x_bps = 10000.0 * s2_carry_m[q] / mean_dep_m
        net_q[q] = lev * (s1_alpha + c_1x_bps) - MGMT_FEE_Q_BPS

    comp_bps = (math.prod(1.0 + net_q[q] / 10000.0 for q in QUARTERS) - 1.0) * 10000.0
    call = [q for q in QUARTERS if net_q[q] >= HURDLE_BPS]

    # 10. Compare strictly against golden CSV, golden Excel, and figures.json
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as fh:
        figs = json.load(fh)
    g_csv = pd.read_csv(os.path.join(GOLDEN_DIR, "fy2027_quarterly_net_return_forecast.csv"))
    wb = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "bennelong_fy2027_strategy_forecast.xlsx"), data_only=True)

    checks = [
        ("Step 1 alpha_q_bps vs figures.json", abs(s1_alpha - figs["step1"]["S1_CapAlpha_Qtr"]) < 0.015),
        ("Step 1 pnl_5yr_m vs figures.json", abs(s1_pnl_5yr_m - figs["step1"]["S1_CapPnL_5Yr"]) < 0.015),
        ("Step 1 mean_dep_m vs figures.json", abs(mean_dep_m - figs["step1"]["mean_deployed_cap_aud_m"]) < 0.015),
        ("Combine call == ['Q2_2027']", call == ["Q2_2027"] and call == figs["combine"]["golden_call"]),
        ("Combine compounded_fy27_bps vs figures.json", abs(comp_bps - figs["combine"]["compounded_fy27_bps"]) < 0.02),
        ("Combine compounded_fy27_bps vs golden CSV", abs(comp_bps - float(g_csv.iloc[4]["projected_net_return_bps"])) < 0.02),
        ("Combine compounded_fy27_bps vs golden Excel", abs(comp_bps - float(wb["00_Executive_Summary"]["G11"].value)) < 0.02),
    ]
    for idx, q in enumerate(QUARTERS):
        checks.append((f"Step 2 {q} AUD M vs figures.json", abs(s2_carry_m[q] - figs["step2"]["carry_aud_m"][q]) < 0.0005))
        checks.append((f"Step 3 {q} vol bps vs figures.json", abs(s3_vol[q] - figs["step3"]["vol_q_bps"][q]) < 0.02))
        checks.append((f"Combine {q} net bps vs figures.json", abs(net_q[q] - figs["combine"]["golden_q_bps"][q]) < 0.02))
        checks.append((f"Combine {q} net bps vs golden CSV", abs(net_q[q] - float(g_csv.iloc[idx]["projected_net_return_bps"])) < 0.02))
        checks.append((f"Combine {q} net bps vs golden Excel", abs(net_q[q] - float(wb["05_FY2027_Forecast_Path"][f"H{6 + idx}"].value)) < 0.02))

    print("=== Independent Bundle-Only Verifier (ag_task1 v7.5) ===")
    print(f"  Step 1: {s1_alpha:.2f} bps/qtr | 5yr P&L AUD {s1_pnl_5yr_m:.2f}M | mean_dep AUD {mean_dep_m:.2f}M")
    print(f"  Step 2 (AUD M/qtr): " + ", ".join(f"{q}={s2_carry_m[q]:+.4f}" for q in QUARTERS))
    print(f"  Step 3 (bps/qtr):   " + ", ".join(f"{q}={s3_vol[q]:.2f}" for q in QUARTERS))
    print(f"  Combine (bps/qtr):  " + ", ".join(f"{q}={net_q[q]:+.2f}" for q in QUARTERS))
    print(f"  Compounded FY2027:  {comp_bps:+.2f} bps | Call: {call}")
    failed = 0
    for name, ok in checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
        if not ok:
            failed += 1
    if failed:
        print(f"VERIFY FAILED: {failed} mismatches")
        sys.exit(1)
    print(f"VERIFY PASS: {len(checks)}/{len(checks)} independent checks matched.")


if __name__ == "__main__":
    main()
