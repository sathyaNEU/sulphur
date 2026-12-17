#!/usr/bin/env python3
"""Generate all 9 structured data files for ag_task1 v6 (total 12 files with docs.py across 6 formats):
  1. pinheiros_mandate_backtest_2022_2026.db      (SQLite: daily_active_returns, monthly_portfolio_weights, b3_ticker_migrations)
  2. cvm_peer_fund_disclosures_2022_2026.ndjson  (NDJSON: 4,800 FINAL_AUDITED + 240 PROVISIONAL CVM CDA peer filings)
  3. b3_institutional_fills_2023_2026.csv        (CSV #1, 32,000 rows: PUMA OMS unit cutover + legacy tickers)
  4. b3_intraday_resting_book_2022_2026.csv      (CSV #2, 19,928 rows: 1,243 regular + 5 Ash Wednesday half-sessions, PUMA cutover)
  5. b3_btc_securities_lending_2023_2026.tsv     (TSV, 24,000 rows: unmentioned B3 BTC margin balances across 500 tickers)
  6. b3_macro_di1_ibov_2022_2026.tsv             (TSV, 60 rows: ANBIMA/B3 SELIC, DI1 2Y, curve slope, Ibovespa 20d RV, PTAX)
  7. pinheiros_2027_capacity_plan.xlsx           (XLSX, 5 tabs: policy/forward curve, 7 tiers, 2027 weights/baskets/waves)
  8. b3_trading_calendar_2022_2027.csv           (CSV, 1,497 rows: exact 2022-2026 B3 calendar + 2027 sessions)
  9. b3_fii_dividend_calendar_2026.xlsx          (XLSX, unlabelled domain-native Brazilian FII dividend distractor #2)
"""
import csv
import datetime as dt
import json
import os
import sqlite3
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

ORG = "Pinheiros Asset Management S.A."
PUMA_CUTOVER = "2024-07-01"

# 12 authentic B3 corporate-action ticker migrations (6 inside EQ001..EQ200, 6 inside EQ201..EQ500)
TICKER_MIGRATIONS = [
    ("LGC014", "EQ014", "2024-05-01", "Novo Mercado share-class unification"),
    ("LGC047", "EQ047", "2024-09-01", "Holding corporate restructuring"),
    ("LGC083", "EQ083", "2025-02-01", "Reverse split and ticker re-registration"),
    ("LGC119", "EQ119", "2024-03-01", "Merger and surviving entity code update"),
    ("LGC154", "EQ154", "2025-06-01", "Corporate rebranding ticker update"),
    ("LGC188", "EQ188", "2024-11-01", "Preferred-to-common share conversion"),
    ("LGC221", "EQ221", "2024-04-01", "Holding corporate restructuring"),
    ("LGC276", "EQ276", "2025-01-01", "Novo Mercado share-class unification"),
    ("LGC315", "EQ315", "2024-08-01", "Merger and surviving entity code update"),
    ("LGC362", "EQ362", "2025-04-01", "Corporate rebranding ticker update"),
    ("LGC418", "EQ418", "2024-06-01", "Preferred-to-common share conversion"),
    ("LGC469", "EQ469", "2025-08-01", "Reverse split and ticker re-registration"),
]
MIG_BY_CANON = {canon: (leg, eff) for leg, canon, eff, _ in TICKER_MIGRATIONS}

BAR_WINDOWS = [
    "10:00-10:52", "10:52-11:45", "11:45-12:37", "12:37-13:30",
    "13:30-14:22", "14:22-15:15", "15:15-16:07", "16:07-17:00",
]

_B3_TRADING_DAYS = set()
for _yr in range(2022, 2028):
    _r, _a = core.b3_calendar_dates(_yr)
    _B3_TRADING_DAYS.update(_r)
    _B3_TRADING_DAYS.add(_a)


def _next_b3_bday(d):
    while d not in _B3_TRADING_DAYS:
        d += dt.timedelta(days=1)
    return d


def _ym_list(start_yr, n_months):
    out = []
    for mo in range(n_months):
        yr = start_yr + mo // 12
        mn = (mo % 12) + 1
        out.append(f"{yr:04d}-{mn:02d}")
    return out


def _ticker_for_date(canon_ticker, iso_date):
    info = MIG_BY_CANON.get(canon_ticker)
    if info is not None and iso_date < info[1]:
        return info[0]
    return canon_ticker


def _ticker_for_ym(canon_ticker, ym):
    info = MIG_BY_CANON.get(canon_ticker)
    if info is not None and (ym + "-01") < info[1]:
        return info[0]
    return canon_ticker


def _style_sheet(ws, col_widths, num_fmts=None):
    navy_fill = PatternFill("solid", fgColor="1B365D")
    zebra_fill = PatternFill("solid", fgColor="F4F7FA")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1A202C")
    thin = Side(style="thin", color="CBD5E0")
    border = Border(bottom=thin)

    ws.freeze_panes = "A2"
    for c_idx, cell in enumerate(ws[1], start=1):
        cell.fill = navy_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 22

    num_fmts = num_fmts or {}
    for r_idx in range(2, ws.max_row + 1):
        for c_idx in range(1, ws.max_column + 1):
            cell = ws.cell(row=r_idx, column=c_idx)
            cell.font = body_font
            cell.border = border
            if r_idx % 2 == 1:
                cell.fill = zebra_fill
            if c_idx in num_fmts:
                cell.number_format = num_fmts[c_idx]
    for c_idx, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(c_idx)].width = w


def _build_calendar_csv(target_dir):
    regs_22_26, ashes_22_26 = core.b3_regular_dates_2022_2026()
    regs_27, ash_27 = core.b3_calendar_dates(2027)
    rows = []
    ash_set_hist = set(ashes_22_26)
    all_hist = sorted(regs_22_26 + ashes_22_26)
    for d in all_hist:
        if d in ash_set_hist:
            rows.append((d.isoformat(), f"{d.year:04d}-{d.month:02d}", d.year, "ASH_WEDNESDAY_HALF", 4, "13:00-17:00 BRT"))
        else:
            rows.append((d.isoformat(), f"{d.year:04d}-{d.month:02d}", d.year, "REGULAR", 8, "10:00-17:00 BRT"))
    all_27 = sorted(regs_27 + [ash_27])
    for d in all_27:
        if d == ash_27:
            rows.append((d.isoformat(), f"{d.year:04d}-{d.month:02d}", d.year, "ASH_WEDNESDAY_HALF", 4, "13:00-17:00 BRT"))
        else:
            rows.append((d.isoformat(), f"{d.year:04d}-{d.month:02d}", d.year, "REGULAR", 8, "10:00-17:00 BRT"))

    out = os.path.join(target_dir, "b3_trading_calendar_2022_2027.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["trade_date", "year_month", "calendar_year", "session_type", "n_intraday_bars", "trading_hours_brt"])
        w.writerows(rows)
    return out, regs_22_26, ashes_22_26


def _build_sqlite_db(target_dir, s1, regs_22_26):
    out = os.path.join(target_dir, "pinheiros_mandate_backtest_2022_2026.db")
    if os.path.exists(out):
        os.remove(out)
    conn = sqlite3.connect(out)
    cur = conn.cursor()
    cur.execute("PRAGMA journal_mode=DELETE;")
    cur.execute("PRAGMA synchronous=OFF;")

    cur.execute("""
        CREATE TABLE daily_active_returns (
            trading_date TEXT PRIMARY KEY,
            year_month TEXT NOT NULL,
            active_return_bps REAL NOT NULL,
            ibov_20d_rv_pct REAL NOT NULL,
            session_type TEXT NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE monthly_portfolio_weights (
            year_month TEXT NOT NULL,
            ticker TEXT NOT NULL,
            sleeve TEXT NOT NULL,
            active_weight REAL NOT NULL,
            PRIMARY KEY (year_month, ticker)
        );
    """)
    cur.execute("""
        CREATE TABLE b3_ticker_migrations (
            legacy_ticker TEXT PRIMARY KEY,
            canonical_ticker TEXT NOT NULL,
            effective_date TEXT NOT NULL,
            corporate_action_note TEXT NOT NULL
        );
    """)

    yms = _ym_list(2022, core.N_MONTHS_S1)
    ret_rows = []
    for i, d in enumerate(regs_22_26):
        mo = int(s1["day_mo"][i])
        ret_rows.append((
            d.isoformat(),
            yms[mo],
            round(float(s1["r_daily_bps"][i]), 6),
            round(float(s1["rv_ibov_mo"][mo]), 4),
            "REGULAR",
        ))
    cur.executemany("INSERT INTO daily_active_returns VALUES (?, ?, ?, ?, ?);", ret_rows)

    wt_rows = []
    for mo in range(core.N_MONTHS_S1):
        ym = yms[mo]
        for k in range(core.N_STOCKS_S1):
            canon = f"EQ{k + 1:03d}"
            sleeve = "IBRX_CORE" if k < 100 else "SMLL_EXT"
            wt_rows.append((ym, canon, sleeve, round(float(s1["w_hist"][mo, k]), 6)))
    cur.executemany("INSERT INTO monthly_portfolio_weights VALUES (?, ?, ?, ?);", wt_rows)

    cur.executemany("INSERT INTO b3_ticker_migrations VALUES (?, ?, ?, ?);", TICKER_MIGRATIONS)
    conn.commit()
    conn.close()
    return out


def _build_cvm_ndjson(target_dir, s1, rng_pack):
    yms = _ym_list(2022, core.N_MONTHS_S1)
    # Generate 80 non-sequential Brazilian CVM fund registration IDs (no constant step)
    raw_codes = sorted(rng_pack.choice(np.arange(10411, 89987), size=core.N_FUNDS_TOTAL, replace=False).tolist())
    rng_pack.shuffle(raw_codes)
    fund_ids = [f"CVM-{c:05d}" for c in raw_codes]

    # Pick 240 (fund, month) pairs to also carry an earlier superseded PROVISIONAL filing (revision_seq=1)
    all_pairs = [(f, mo) for f in range(core.N_FUNDS_TOTAL) for mo in range(core.N_MONTHS_S1)]
    prov_idx = set(rng_pack.choice(len(all_pairs), size=240, replace=False).tolist())

    out = os.path.join(target_dir, "cvm_peer_fund_disclosures_2022_2026.ndjson")
    pair_cursor = 0
    lines = []
    for mo in range(core.N_MONTHS_S1):
        ym = yms[mo]
        # Filing dates fall in the month following reporting close (or Dec 30 2026 for Dec 2026)
        yr_m, mn_m = int(ym[:4]), int(ym[5:7])
        if ym == "2026-12":
            prov_date = "2026-12-29"
            fin_date = "2026-12-30"
        else:
            ny, nm = (yr_m + 1, 1) if mn_m == 12 else (yr_m, mn_m + 1)
            prov_date = _next_b3_bday(dt.date(ny, nm, 6)).isoformat()
            fin_date = _next_b3_bday(dt.date(ny, nm, 14)).isoformat()

        for f in range(core.N_FUNDS_TOTAL):
            fid = fund_ids[f]
            fcls = s1["fund_classes"][f]
            aum = round(float(s1["fund_aum"][f, mo]), 4)
            fpct = round(float(s1["flow_pct"][f, mo]), 6)
            fbrl = round(float(s1["fund_flow_brl"][f, mo]), 6)
            th = s1["theta_panel"][f, mo]
            holdings = {}
            for k in range(core.N_STOCKS_S1):
                tk = _ticker_for_ym(f"EQ{k + 1:03d}", ym)
                holdings[tk] = round(float(th[k]), 8)

            if pair_cursor in prov_idx:
                # Earlier provisional CVM CDA filing with pre-audit flow/AUM and minor holdings restatement noise
                noise_fpct = round(fpct * float(rng_pack.uniform(0.76, 1.24)) + float(rng_pack.normal(0.0, 0.35)), 6)
                noise_aum = round(aum * float(rng_pack.uniform(0.985, 1.015)), 4)
                noise_fbrl = round(noise_aum * noise_fpct / 100.0, 6)
                th_p = np.clip(th + rng_pack.normal(0.0, 0.00004, core.N_STOCKS_S1), 0.00005, None)
                th_p = th_p / th_p.sum()
                prov_holdings = {}
                for k in range(core.N_STOCKS_S1):
                    tk = _ticker_for_ym(f"EQ{k + 1:03d}", ym)
                    prov_holdings[tk] = round(float(th_p[k]), 8)
                rec_prov = {
                    "fund_id": fid,
                    "fund_class": fcls,
                    "year_month": ym,
                    "filing_stage": "PROVISIONAL",
                    "revision_seq": 1,
                    "filed_date": prov_date,
                    "aum_brl_m": noise_aum,
                    "net_flow_brl_m": noise_fbrl,
                    "net_flow_pct": noise_fpct,
                    "holdings": prov_holdings,
                }
                lines.append(json.dumps(rec_prov, separators=(",", ":")))

            rec_fin = {
                "fund_id": fid,
                "fund_class": fcls,
                "year_month": ym,
                "filing_stage": "FINAL_AUDITED",
                "revision_seq": 2,
                "filed_date": fin_date,
                "aum_brl_m": aum,
                "net_flow_brl_m": fbrl,
                "net_flow_pct": fpct,
                "holdings": holdings,
            }
            lines.append(json.dumps(rec_fin, separators=(",", ":")))
            pair_cursor += 1

    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return out, fund_ids


def _build_macro_tsv(target_dir, s1, s2, rng_pack):
    yms = _ym_list(2022, core.N_MONTHS_S1)
    # 2022-01..2022-12 slopes (realistic COPOM 2022 tightening cycle), 2023-01..2026-12 exact s2["slope_mo"]
    slope_2022 = rng_pack.normal(85.0, 28.0, 12)
    selic_path = np.concatenate([
        np.linspace(10.75, 13.75, 12),
        np.linspace(13.75, 11.75, 12),
        np.linspace(11.75, 12.25, 12),
        np.linspace(13.25, 14.50, 12),
        np.linspace(14.25, 13.25, 12),
    ])
    usd_brl = np.clip(5.15 + 0.45 * np.sin(np.arange(60) * 0.17) + rng_pack.normal(0.0, 0.14, 60), 4.65, 6.18)

    out = os.path.join(target_dir, "b3_macro_di1_ibov_2022_2026.tsv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["year_month", "selic_target_pct", "di1_2y_yield_pct", "di1_selic_slope_bps", "ibov_20d_rv_pct", "usd_brl_ptax"])
        for mo in range(core.N_MONTHS_S1):
            slp = float(slope_2022[mo]) if mo < 12 else float(s2["slope_mo"][mo - 12])
            sel = float(selic_path[mo])
            di1 = sel + slp / 100.0
            rv = float(s1["rv_ibov_mo"][mo])
            w.writerow([
                yms[mo],
                f"{sel:.2f}",
                f"{di1:.4f}",
                f"{slp:.4f}",
                f"{rv:.4f}",
                f"{usd_brl[mo]:.4f}",
            ])
    return out


def _build_btc_tsv(target_dir, s2, rng_pack):
    yms = _ym_list(2023, core.S2_N_MONTHS)
    out = os.path.join(target_dir, "b3_btc_securities_lending_2023_2026.tsv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["year_month", "ticker", "lender_pool_shares", "margin_long_shares", "margin_short_shares", "avg_borrow_fee_bps"])
        for mo in range(core.S2_N_MONTHS):
            ym = yms[mo]
            for k in range(core.S2_N_STOCKS):
                tk = _ticker_for_ym(f"EQ{k + 1:03d}", ym)
                pool = int(round(float(s2["pool_shares"][k])))
                L_sh = int(round(float(s2["L_shares"][k, mo])))
                S_sh = int(round(float(s2["S_shares"][k, mo])))
                fee = round(float(np.clip(rng_pack.lognormal(np.log(68.0), 0.55), 12.0, 820.0)), 2)
                w.writerow([ym, tk, pool, L_sh, S_sh, f"{fee:.2f}"])
    return out


def _build_fills_csv(target_dir, s2, regs_22_26, rng_pack):
    n_fills = len(s2["f_mo"])
    # Variable-step non-sequential fill IDs (no constant step)
    steps = rng_pack.integers(4, 39, size=n_fills)
    seq_nums = 104200 + np.cumsum(steps)

    rows = []
    for i in range(n_fills):
        tdate = s2["f_date_iso"][i]
        ym = tdate[:7]
        canon = f"EQ{int(s2['f_stk'][i]) + 1:03d}"
        tk = _ticker_for_date(canon, tdate)
        side_str = "BUY" if float(s2["f_side"][i]) > 0.0 else "SELL"
        not_k = round(float(s2["f_notional_k"][i]), 3)
        rv = round(float(s2["f_rv"][i]), 4)
        mk_bps = float(s2["f_markout"][i])
        if tdate < PUMA_CUTOVER:
            unit = "PCT"
            val = round(mk_bps / 100.0, 8)
        else:
            unit = "BPS"
            val = round(mk_bps, 6)
        fid = f"PM{tdate[2:4]}{tdate[5:7]}-{int(seq_nums[i])}"
        rows.append((tdate, fid, ym, tk, side_str, f"{not_k:.3f}", f"{rv:.4f}", f"{val:.8f}" if unit == "PCT" else f"{val:.6f}", unit))

    rows.sort(key=lambda r: (r[0], r[1]))
    out = os.path.join(target_dir, "b3_institutional_fills_2023_2026.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["fill_id", "trade_date", "year_month", "ticker", "order_side", "notional_brl_k", "rv_20d_pct", "markout_5m_value", "markout_unit"])
        for tdate, fid, ym, tk, side_str, not_k, rv, val, unit in rows:
            w.writerow([fid, tdate, ym, tk, side_str, not_k, rv, val, unit])
    return out


def _build_resting_book_csv(target_dir, s3, regs_22_26, ashes_22_26, rng_pack):
    rows = []
    # Regular 8-bar sessions (1,243 days x 8 bars x 2 sides = 19,888 rows)
    for d_idx, d in enumerate(regs_22_26):
        iso = d.isoformat()
        ymd = iso.replace("-", "")
        pre_cut = iso < PUMA_CUTOVER
        for side in core.S3_SIDES:
            V_row = s3[side]["V"][d_idx]
            vol_row = s3[side]["vol"][d_idx]
            Q_row = s3[side]["Q"][d_idx]
            F_row = s3[side]["F"][d_idx]
            dr_row = s3[side]["drift"][d_idx]
            for b in range(core.S3_N_BARS):
                q_val = round(float(Q_row[b]), 6)
                f_val = round(min(float(F_row[b]), q_val), 6)
                u_val = round(max(0.0, q_val - f_val), 6)
                dr_bps = float(dr_row[b])
                if pre_cut:
                    unit = "PCT"
                    dr_str = f"{dr_bps / 100.0:.8f}"
                else:
                    unit = "BPS"
                    dr_str = f"{dr_bps:.6f}"
                rec_id = f"BK{ymd}_B{b + 1}_{side[0]}"
                rows.append((
                    iso, b + 1, side,
                    rec_id, "REGULAR",
                    f"{float(V_row[b]):.6f}", f"{float(vol_row[b]):.4f}",
                    f"{q_val:.6f}", f"{f_val:.6f}", f"{u_val:.6f}",
                    dr_str, unit,
                ))

    # 5 Ash Wednesday afternoon half-sessions (bars 5..8 only, submitted_qty = 0.0 -> 40 rows)
    d0, d1, _ = core.S3_DRIFT_TRUE
    for d in ashes_22_26:
        iso = d.isoformat()
        ymd = iso.replace("-", "")
        pre_cut = iso < PUMA_CUTOVER
        for side in core.S3_SIDES:
            for b in range(4, 8):  # bar_idx 5..8
                V_h = float(rng_pack.lognormal(np.log(11.5), 0.22))
                vol_h = float(rng_pack.lognormal(np.log(23.5), 0.22))
                dr_bps = d0 + d1 * vol_h + float(rng_pack.normal(0.0, core.S3_DRIFT_NOISE))
                if pre_cut:
                    unit = "PCT"
                    dr_str = f"{dr_bps / 100.0:.8f}"
                else:
                    unit = "BPS"
                    dr_str = f"{dr_bps:.6f}"
                rec_id = f"BK{ymd}_B{b + 1}_{side[0]}"
                rows.append((
                    iso, b + 1, side,
                    rec_id, "ASH_WEDNESDAY_HALF",
                    f"{V_h:.6f}", f"{vol_h:.4f}",
                    "0.000000", "0.000000", "0.000000",
                    dr_str, unit,
                ))

    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    out = os.path.join(target_dir, "b3_intraday_resting_book_2022_2026.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "bar_record_id", "trade_date", "session_type", "bar_idx", "order_side",
            "lit_volume_brl_m", "intraday_vol_pct", "submitted_qty_brl_m",
            "executed_fill_brl_m", "unfilled_qty_brl_m", "post_bar_drift_value", "drift_unit",
        ])
        for iso, b_idx, side, rec_id, stype, v_s, vol_s, q_s, f_s, u_s, dr_s, unit in rows:
            w.writerow([rec_id, iso, stype, b_idx, side, v_s, vol_s, q_s, f_s, u_s, dr_s, unit])
    return out


def _build_capacity_plan_xlsx(target_dir, s1, s2):
    wb = openpyxl.Workbook()

    # Tab 1: Policy_and_Forward_Curve
    ws1 = wb.active
    ws1.title = "Policy_and_Forward_Curve"
    ws1.append(["parameter_key", "parameter_value", "unit", "governing_reference"])
    policy_rows = [
        ("mandate_name", "Pinheiros IBrX-Alpha Master FIM", "text", "Mandate_Capacity_Policy_2027.pdf Sec 1"),
        ("as_of_date", "2026-12-31", "ISO date", "Mandate_Capacity_Policy_2027.pdf Sec 1"),
        ("gross_alpha_charter_bps", core.GROSS_ALPHA_CHARTER_BPS, "bps/yr", "Mandate_Capacity_Policy_2027.pdf Sec 3"),
        ("fixed_platform_fee_brl_m", core.FIXED_PLATFORM_FEE_BRL_M, "BRL M/yr", "Mandate_Capacity_Policy_2027.pdf Sec 3"),
        ("annual_turnover_mult", core.TURNOVER_MULT, "x AUM/yr", "Mandate_Capacity_Policy_2027.pdf Sec 3"),
        ("trading_days_2027", core.TRADING_DAYS_2027, "sessions/yr", "Mandate_Capacity_Policy_2027.pdf Sec 3"),
        ("min_net_ir_floor", core.IR_FLOOR, "ratio (inclusive)", "Mandate_Capacity_Policy_2027.pdf Sec 2"),
        ("forward_di1_selic_slope_bps", core.SLOPE_2027_FWD, "bps", "B3 DI1-2Y vs SELIC forward strip (30 Dec 2026 close)"),
        ("forward_ibov_rv_20d_pct", core.RV_2027_PLAN, "% annualized", "B3 Ibovespa 20d implied volatility (30 Dec 2026 close)"),
        ("forward_basket_rv_20d_pct", core.RV_2027_PLAN, "% annualized", "CY 2027 equity basket 20d volatility benchmark (30 Dec 2026 close)"),
    ]
    for r in policy_rows:
        ws1.append(list(r))
    _style_sheet(ws1, [30, 32, 18, 56])

    # Tab 2: Authorized_Tiers
    ws2 = wb.create_sheet("Authorized_Tiers")
    ws2.append([
        "tier_code", "aum_ceiling_brl_m", "fixed_fee_bps_yr",
        "planned_gross_turnover_brl_m", "smll_extension_gross_share",
        "basket_ticker_count", "active_wave_bars_per_side",
    ])
    for i, m in enumerate(core.MEMBERS):
        K_m = core.TIER_OF[m]
        smll_sh = round(float(np.sum(np.abs(s1["w_2027"][i, 100:]))), 4)
        n_bars = int(np.sum(core.WAVES_2027[m] > 0.0))
        r_idx = i + 2
        ws2.append([
            m, K_m, round(core.FIXED_FEE_BPS[m], 4),
            round(K_m * core.TURNOVER_MULT, 1), smll_sh, 160, n_bars,
        ])
    _style_sheet(ws2, [14, 18, 18, 28, 26, 20, 24], {2: "#,##0", 3: "0.00", 4: "#,##0.0", 5: "0.0000", 6: "0", 7: "0"})

    # Tab 3: Target_Portfolio_Weights_2027
    ws3 = wb.create_sheet("Target_Portfolio_Weights_2027")
    ws3.append(["tier_code", "ticker", "sleeve", "active_weight"])
    for i, m in enumerate(core.MEMBERS):
        w27 = s1["w_2027"][i]
        for k in range(core.N_STOCKS_S1):
            sleeve = "IBRX_CORE" if k < 100 else "SMLL_EXT"
            ws3.append([m, f"EQ{k + 1:03d}", sleeve, round(float(w27[k]), 8)])
    _style_sheet(ws3, [14, 12, 14, 16], {4: "0.00000000"})

    # Tab 4: Target_Execution_Baskets_2027
    ws4 = wb.create_sheet("Target_Execution_Baskets_2027")
    ws4.append(["tier_code", "ticker", "planned_side", "basket_weight"])
    for m in core.MEMBERS:
        stks, sides, wts = s2["baskets_2027"][m]
        for k, sd, wt in zip(stks, sides, wts):
            ws4.append([m, f"EQ{int(k) + 1:03d}", "BUY" if float(sd) > 0.0 else "SELL", round(float(wt), 8)])
    _style_sheet(ws4, [14, 12, 14, 16], {4: "0.00000000"})

    # Tab 5: Intraday_Wave_Schedules_2027
    ws5 = wb.create_sheet("Intraday_Wave_Schedules_2027")
    ws5.append(["tier_code", "bar_idx", "bar_window_brt", "buy_wave_brl_m", "sell_wave_brl_m"])
    for m in core.MEMBERS:
        wv = core.WAVES_2027[m]
        for b in range(core.S3_N_BARS):
            ws5.append([m, b + 1, BAR_WINDOWS[b], round(float(wv[b]), 4), round(float(wv[b]), 4)])
    _style_sheet(ws5, [14, 10, 16, 18, 18], {2: "0", 4: "0.00", 5: "0.00"})

    out = os.path.join(target_dir, "pinheiros_2027_capacity_plan.xlsx")
    wb.save(out)
    postprocess.normalize_ooxml(
        out,
        creator="Natalia Silveira",
        last_by="Mateus Vasconcelos",
        created="2026-12-30T21:10:00Z",
        modified="2026-12-30T22:22:00Z",
        title="Pinheiros IBrX-Alpha Master FIM CY 2027 Capacity Deployment Plan",
        excel=True,
        company=ORG,
    )
    return out


def _build_fii_distractor_xlsx(target_dir, rng_pack):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "B3_FII_Dividends_2026"
    ws.append([
        "fii_code", "segment", "reference_month", "ex_dividend_date",
        "payment_date", "distribution_brl_per_quota", "closing_quota_brl", "monthly_dividend_yield_pct",
    ])
    fii_list = [
        ("KLOG11", "Logistics"), ("NLOG11", "Logistics"), ("SLOG11", "Logistics"), ("DLOG11", "Logistics"),
        ("TLOG11", "Logistics"), ("WLOG11", "Logistics"), ("QLOG11", "Logistics"), ("URET11", "Urban Retail"),
        ("MRET11", "Urban Retail"), ("SHPM11", "Shopping Malls"), ("PLZM11", "Shopping Malls"), ("CRTM11", "Shopping Malls"),
        ("GLRM11", "Shopping Malls"), ("OFCN11", "Corporate Office"), ("TORR11", "Corporate Office"), ("PRCA11", "Corporate Office"),
        ("EDFC11", "Corporate Office"), ("CRIA11", "CRI Paper"), ("CRIN11", "CRI Paper"), ("CRIV11", "CRI Paper"),
        ("CRIX11", "CRI Paper"), ("CRIZ11", "CRI Paper"), ("CRIL11", "CRI Paper"), ("CRIM11", "CRI Paper"),
    ]
    for code, seg in fii_list:
        base_px = float(rng_pack.uniform(62.0, 128.0)) if code != "CRIX11" else float(rng_pack.uniform(9.4, 10.6))
        base_yld = float(rng_pack.uniform(0.0072, 0.0108))
        for mn in range(1, 13):
            ym = f"2026-{mn:02d}"
            ex_d = _next_b3_bday(dt.date(2026, mn, 10)).isoformat()
            pay_d = _next_b3_bday(dt.date(2026, mn, 17)).isoformat()
            px = round(base_px * float(rng_pack.uniform(0.95, 1.05)), 2)
            dist = round(px * base_yld * float(rng_pack.uniform(0.94, 1.06)), 4)
            yld_pct = round(100.0 * dist / px, 4)
            ws.append([code, seg, ym, ex_d, pay_d, dist, px, yld_pct])
    _style_sheet(ws, [12, 18, 16, 16, 16, 24, 18, 24], {6: "0.0000", 7: "0.00", 8: "0.0000"})

    out = os.path.join(target_dir, "b3_fii_dividend_calendar_2026.xlsx")
    wb.save(out)
    postprocess.normalize_ooxml(
        out,
        creator="Stephany Moreira",
        last_by="Manuela Sampaio",
        created="2026-12-16T11:14:00Z",
        modified="2026-12-17T15:36:00Z",
        title="B3 Listed FII Monthly Dividend Distribution Calendar 2026",
        excel=True,
        company=ORG,
    )
    return out


def build_data_files(target_dir):
    world = core.simulate_world(core.SEED)
    s1, s2, s3 = world["s1"], world["s2"], world["s3"]
    rng_pack = np.random.default_rng(core.SEED + 77)

    cal_path, regs_22_26, ashes_22_26 = _build_calendar_csv(target_dir)
    db_path = _build_sqlite_db(target_dir, s1, regs_22_26)
    ndj_path, _ = _build_cvm_ndjson(target_dir, s1, rng_pack)
    mac_path = _build_macro_tsv(target_dir, s1, s2, rng_pack)
    btc_path = _build_btc_tsv(target_dir, s2, rng_pack)
    fills_path = _build_fills_csv(target_dir, s2, regs_22_26, rng_pack)
    book_path = _build_resting_book_csv(target_dir, s3, regs_22_26, ashes_22_26, rng_pack)
    plan_path = _build_capacity_plan_xlsx(target_dir, s1, s2)
    fii_path = _build_fii_distractor_xlsx(target_dir, rng_pack)
    return [cal_path, db_path, ndj_path, mac_path, btc_path, fills_path, book_path, plan_path, fii_path]


if __name__ == "__main__":
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        paths = build_data_files(td)
        for p in paths:
            print(os.path.basename(p), os.path.getsize(p))
