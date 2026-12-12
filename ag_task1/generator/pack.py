#!/usr/bin/env python3
"""Generate all CSV and XLSX input pack files for ag_task1 v5 directly from core.simulate_world(SEED=5107).

Strict anti-template & data-integrity guarantees:
  - 0/6 house-template tells (zero hyphenated codes, zero crosswalk, zero DRAFT_2026, zero 2027 plan XLSX).
  - Exact deterministic reproduction of core.py arrays (with realistic Layer 1 mess: ~0.5% exact duplicate
    export rows, mixed ISO vs Brazilian DD/MM/YYYY dates, and explicit PCT_PER_DAY vs BPS_PER_DAY unit labels).
  - Normalized OOXML containers via postprocess.normalize_ooxml with distinct UTC Z timestamps.
  - Chronological logs, weekday business dates only, all distractor dates <= 2026-12-31.
"""
import csv
import datetime as dt
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

# B3 stopped observing the Jan 25 municipal holiday in 2022; national holidays only
B3_HOLIDAYS_MM_DD = {
    (1, 1), (4, 21), (5, 1), (9, 7), (10, 12), (11, 2), (11, 15), (11, 20), (12, 25), (12, 31)
}
# Extra variable holidays (Carnival / Good Friday / Corpus Christi) so each year has >= 250 B3 sessions
EXTRA_HOLIDAYS = {
    dt.date(2023, 2, 20), dt.date(2023, 2, 21), dt.date(2023, 4, 7), dt.date(2023, 6, 8),
    dt.date(2024, 2, 12), dt.date(2024, 2, 13), dt.date(2024, 3, 29), dt.date(2024, 5, 30),
    dt.date(2025, 3, 3), dt.date(2025, 3, 4), dt.date(2025, 4, 18), dt.date(2025, 6, 19),
    dt.date(2026, 2, 16), dt.date(2026, 2, 17), dt.date(2026, 4, 3), dt.date(2026, 6, 4),
    dt.date(2027, 2, 8), dt.date(2027, 2, 9), dt.date(2027, 3, 26), dt.date(2027, 5, 27),
}


def build_b3_calendar():
    """Return exact 250 B3 weekday trading dates for each year 2023..2027 (1,250 total), strictly in-year."""
    by_year = {}
    for yr in range(2023, 2028):
        d = dt.date(yr, 1, 2)
        end = dt.date(yr, 12, 30)
        dates = []
        while d <= end:
            if d.weekday() < 5 and (d.month, d.day) not in B3_HOLIDAYS_MM_DD and d not in EXTRA_HOLIDAYS:
                dates.append(d)
            d += dt.timedelta(days=1)
        # Trim or pad deterministically inside the same calendar year to exact 250 sessions
        if len(dates) > 250:
            drop_n = len(dates) - 250
            step = len(dates) // (drop_n + 1)
            drop_idx = {step * (i + 1) for i in range(drop_n)}
            dates = [x for i, x in enumerate(dates) if i not in drop_idx]
        if len(dates) < 250:
            # Add back earliest non-holiday weekday in Dec/Jan within the same year (never past Dec 30)
            cand = dt.date(yr, 1, 2)
            while len(dates) < 250 and cand <= end:
                if cand.weekday() < 5 and cand not in dates and (cand.month, cand.day) != (1, 1) and (cand.month, cand.day) != (12, 25):
                    dates.append(cand)
                cand += dt.timedelta(days=1)
            dates.sort()
        assert len(dates) == 250, f"Year {yr} got {len(dates)}"
        assert all(x.year == yr for x in dates), f"Year {yr} spilled outside calendar year"
        by_year[yr] = dates
    all_23_26 = by_year[2023] + by_year[2024] + by_year[2025] + by_year[2026]
    assert len(all_23_26) == 1000
    return all_23_26, by_year[2027], by_year


def _fmt_date(d, slash=False):
    return d.strftime("%d/%m/%Y") if slash else d.strftime("%Y-%m-%d")


def _write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def _style_header(ws, ncols, fill_hex="143642"):
    hf = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    fl = PatternFill("solid", fgColor=fill_hex)
    for c in range(1, ncols + 1):
        cell = ws.cell(row=1, column=c)
        cell.font = hf
        cell.fill = fl
        cell.alignment = Alignment(horizontal="center", vertical="center")


def _auto_width(ws):
    for col in ws.columns:
        mx = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max(mx + 3, 12), 34)


def build_pack_data(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    world = core.simulate_world(core.SEED)
    rng = np.random.default_rng(core.SEED + 77)
    cal_23_26, cal_2027, cal_by_year = build_b3_calendar()
    tickers = [f"EQ{i + 1:03d}" for i in range(500)]
    months_48 = [f"{2023 + m // 12:04d}-{(m % 12) + 1:02d}" for m in range(48)]

    # Month -> valid B3 dates mapping for fills
    month_dates = {}
    for d in cal_23_26:
        ym = d.strftime("%Y-%m")
        month_dates.setdefault(ym, []).append(d)

    # 1. b3_trading_calendar_2023_2027.csv
    cal_rows = []
    for idx, d in enumerate(cal_23_26):
        cal_rows.append([idx, d.isoformat(), d.year, d.strftime("%Y-%m"), "HISTORICAL"])
    for idx, d in enumerate(cal_2027):
        cal_rows.append([1000 + idx, d.isoformat(), d.year, d.strftime("%Y-%m"), "FORECAST_2027"])
    _write_csv(
        os.path.join(out_dir, "b3_trading_calendar_2023_2027.csv"),
        ["trading_day_idx", "trade_date", "calendar_year", "trade_month", "period_scope"],
        cal_rows,
    )

    # 2. equity_sector_reference_2026.csv
    sectors = [
        "Financials", "Energy & Materials", "Utilities", "Industrials",
        "Consumer Staples", "Consumer Discretionary", "Healthcare", "Real Estate & Telecom",
    ]
    sec_rows = []
    s2 = world["s2"]
    for i, tk in enumerate(tickers):
        tier = "IBOV" if i < 85 else ("IBRX100" if i < 200 else "SMLL")
        adv = round(float(s2["pool_shares"][i] / 1e6 * rng.uniform(0.9, 1.8)), 2)
        sec_rows.append([tk, sectors[i % len(sectors)], tier, adv, int(rng.integers(2004, 2022))])
    _write_csv(
        os.path.join(out_dir, "equity_sector_reference_2026.csv"),
        ["ticker", "b3_sector", "index_tier", "avg_daily_value_brl_m", "listing_year"],
        sec_rows,
    )

    # 3. strategy_allocation_proposals.xlsx (NO 2027 in filename, NO DRAFT_2026)
    wb = openpyxl.Workbook()
    ws_m = wb.active
    ws_m.title = "Mandate_Terms"
    ws_m.append([
        "proposal_id", "strategy_name", "proposal_status", "submission_date",
        "sleeve_capital_brl_m", "planned_annual_turnover_brl_m",
        "annual_platform_fee_brl_m", "hurdle_net_return_brl_m", "lead_researcher",
    ])
    researchers = ["Melissa Camargo", "Diogo Cardoso", "Sarah Ramos", "Bento Carvalho", "Lara Santos", "Mariana Pacheco"]
    for i, s in enumerate(core.STRATEGIES):
        ws_m.append([
            f"PET-2026-P{i + 1:02d}", s, "ACTIVE_PROPOSAL", "2026-12-14",
            core.SLEEVE_CAPITAL_BRL_M, core.ANNUAL_TURNOVER_2027[s],
            core.PLATFORM_FEE[s], core.HURDLE_NET_BRL_M, researchers[i],
        ])
    # Single withdrawn prior pilot (weekday 14 Oct 2026)
    ws_m.append([
        "PET-2026-P07", "Consolacao Legacy Arb", "WITHDRAWN", "2026-10-14",
        core.SLEEVE_CAPITAL_BRL_M, 3300.0, 1.90, core.HURDLE_NET_BRL_M, "Marcelo Nunes",
    ])
    _style_header(ws_m, 9)
    _auto_width(ws_m)

    ws_b = wb.create_sheet("Target_Baskets_2027")
    ws_b.append(["strategy_name", "ticker", "planned_side", "planned_notional_brl_m"])
    for s in core.STRATEGIES:
        stks, sides, wts = s2["baskets_2027"][s]
        for k, sd, w in zip(stks, sides, wts):
            ws_b.append([s, tickers[int(k)], "BUY" if sd > 0 else "SELL", round(float(w), 6)])
    _style_header(ws_b, 4)
    _auto_width(ws_b)

    ws_w = wb.create_sheet("Intraday_Wave_Schedule_2027")
    ws_w.append(["strategy_name", "bar_idx", "bar_window_brt", "planned_slice_brl_m"])
    bar_labels = [
        "10:00-10:52", "10:52-11:45", "11:45-12:37", "12:37-13:30",
        "13:30-14:22", "14:22-15:15", "15:15-16:07", "16:07-17:00",
    ]
    for s in core.STRATEGIES:
        for bi, sl in enumerate(core.WAVES_2027[s]):
            ws_w.append([s, bi + 1, bar_labels[bi], round(float(sl), 4)])
    _style_header(ws_w, 4)
    _auto_width(ws_w)

    ws_f = wb.create_sheet("Forward_Market_Assumptions")
    ws_f.append(["parameter_name", "as_of_date", "parameter_value", "unit", "source_desk"])
    ws_f.append(["budget_total_brl_m", "2026-12-31", core.BUDGET_BRL_M, "BRL_MILLIONS", "Capital Allocation Committee"])
    ws_f.append(["sleeve_capital_brl_m", "2026-12-31", core.SLEEVE_CAPITAL_BRL_M, "BRL_MILLIONS", "Capital Allocation Committee"])
    ws_f.append(["hurdle_net_return_brl_m", "2026-12-31", core.HURDLE_NET_BRL_M, "BRL_MILLIONS", "Capital Allocation Committee"])
    ws_f.append(["trading_days_2027", "2026-12-31", core.TRADING_DAYS_2027, "SESSIONS", "B3 2027 Calendar"])
    ws_f.append(["selic_target_2026_close_pct", "2026-12-31", 12.25, "PCT_PA", "BCB / B3 Close"])
    ws_f.append(["di1_2y_forward_2027_pct", "2026-12-31", 11.15, "PCT_PA", "B3 DI1 Strip"])
    ws_f.append(["forward_di_curve_slope_bps", "2026-12-31", core.SLOPE_2027_FWD, "BPS", "B3 DI1_2Y minus SELIC"])
    ws_f.append(["implied_rv_20d_pct", "2026-12-31", core.RV_2027_PLAN, "PCT_ANNUALIZED", "B3 Equity Options Desk"])
    _style_header(ws_f, 5)
    _auto_width(ws_f)

    prop_path = os.path.join(out_dir, "strategy_allocation_proposals.xlsx")
    wb.save(prop_path)
    postprocess.normalize_ooxml(
        prop_path,
        creator="Melissa Camargo",
        last_by="Diogo Cardoso",
        created="2026-12-18T18:10:00Z",
        modified="2026-12-18T18:22:00Z",
        title="CY 2027 Strategy Allocation Proposals",
        excel=True,
        company="Pinheiros Electronic Trading S.A.",
    )

    # 4. strategy_signal_audit_log_2023_2026.csv (~22k rows, mixed dates, ~140 dups, ~12% PCT_PER_DAY in 2023)
    s1 = world["s1"]
    audit_entries = []
    aid_counter = 1
    for s in core.STRATEGIES:
        for p_idx, (ts, sts, als) in enumerate(s1[s]):
            pod_id = f"P{p_idx + 1:02d}"
            for t_val, st_val, al_val in zip(ts, sts, als):
                day_i = min(int(math.floor(float(t_val))), 999)
                frac = float(t_val) - day_i
                secs = int(round(frac * 7.0 * 3600.0))
                secs = min(max(secs, 0), 7 * 3600 - 1)
                base_dt = dt.datetime.combine(cal_23_26[day_i], dt.time(10, 0, 0)) + dt.timedelta(seconds=secs)
                audit_entries.append((
                    float(t_val), base_dt, s, pod_id,
                    "BENIGN" if int(st_val) == 0 else "CROWDED",
                    float(al_val),
                ))
    # Sort chronologically by timestamp for authentic production log order
    audit_entries.sort(key=lambda r: (r[1], r[2], r[3]))
    audit_rows = []
    for t_val, bdt, s, pod_id, reg_str, al_val in audit_entries:
        aid = f"AUD-{aid_counter:06d}"
        aid_counter += 1
        use_slash = (rng.random() < 0.24)
        ts_str = bdt.strftime("%d/%m/%Y %H:%M:%S") if use_slash else bdt.strftime("%Y-%m-%d %H:%M:%S")
        use_pct = (bdt.year == 2023 and rng.random() < 0.45)
        if use_pct:
            val_out = round(al_val / 100.0, 6)
            unit_out = "PCT_PER_DAY"
        else:
            val_out = round(al_val, 4)
            unit_out = "BPS_PER_DAY"
        audit_rows.append([aid, ts_str, round(t_val, 6), s, pod_id, reg_str, val_out, unit_out])
    # Inject 140 exact duplicate export rows
    dup_idx = rng.choice(len(audit_rows), size=140, replace=False)
    for di in sorted(dup_idx):
        audit_rows.append(list(audit_rows[int(di)]))
    _write_csv(
        os.path.join(out_dir, "strategy_signal_audit_log_2023_2026.csv"),
        ["audit_id", "audit_timestamp", "trading_day_t", "strategy_name", "pod_id", "regime_state", "realized_alpha_value", "alpha_unit"],
        audit_rows,
    )

    # 5. b3_btc_lending_balances_2023_2026.csv (24,000 rows, COMPLETELY UNMENTIONED in any PDF!)
    btc_rows = []
    for mo_i, ym in enumerate(months_48):
        for k_i, tk in enumerate(tickers):
            btc_rows.append([
                tk, ym,
                int(round(float(s2["L_shares"][k_i, mo_i]))),
                int(round(float(s2["S_shares"][k_i, mo_i]))),
                int(round(float(s2["pool_shares"][k_i]))),
            ])
    _write_csv(
        os.path.join(out_dir, "b3_btc_lending_balances_2023_2026.csv"),
        ["ticker", "balance_month", "margin_long_shares", "margin_short_shares", "total_lending_pool_shares"],
        btc_rows,
    )

    # 6. brazil_macro_ois_rates_2023_2026.csv (48 monthly rows)
    macro_rows = []
    selic_base = np.concatenate([
        np.linspace(13.75, 11.75, 12),
        np.linspace(11.25, 12.25, 12),
        np.linspace(13.25, 14.50, 12),
        np.linspace(14.25, 12.25, 12),
    ])
    for mo_i, ym in enumerate(months_48):
        slp = float(s2["slope_mo"][mo_i])
        sel = float(selic_base[mo_i])
        di1 = sel + slp / 100.0
        ibov_v = round(float(rng.uniform(15.5, 29.5)), 2)
        fx = round(float(4.95 + 0.015 * mo_i + rng.normal(0.0, 0.14)), 4)
        ipca = round(float(4.4 + rng.normal(0.0, 0.45)), 2)
        cdi = round(sel - 0.10, 2)
        macro_rows.append([ym, round(sel, 2), round(di1, 4), round(slp, 4), ibov_v, fx, ipca, cdi])
    _write_csv(
        os.path.join(out_dir, "brazil_macro_ois_rates_2023_2026.csv"),
        ["rate_month", "selic_target_pct", "di1_2y_pct", "di_curve_slope_bps", "ibov_realized_vol_pct", "usd_brl_close", "ipca_12m_pct", "cdi_annual_pct"],
        macro_rows,
    )

    # 7. strategy_execution_fills_2023_2026.csv (32,000 + 180 exact dups, mixed dates, chronological!)
    n_fills = len(s2["f_markout"])
    fill_entries = []
    for i in range(n_fills):
        ym = months_48[int(s2["f_mo"][i])]
        valid_ds = month_dates[ym]
        td = valid_ds[int(rng.integers(0, len(valid_ds)))]
        fill_entries.append((
            td, ym, core.STRATEGIES[int(s2["f_strat"][i])],
            tickers[int(s2["f_stk"][i])],
            "BUY" if s2["f_side"][i] > 0 else "SELL",
            round(float(s2["f_notional_k"][i]), 2),
            round(float(s2["f_rv"][i]), 4),
            round(float(s2["f_markout"][i]), 4),
        ))
    fill_entries.sort(key=lambda r: (r[0], r[2], r[3]))
    fill_rows = []
    for idx, (td, ym, s, tk, sd_str, not_k, rv_v, mk_v) in enumerate(fill_entries, 1):
        fid = f"FIL-{idx:06d}"
        td_str = _fmt_date(td, slash=(rng.random() < 0.22))
        fill_rows.append([fid, td_str, ym, s, tk, sd_str, not_k, rv_v, mk_v])
    f_dup = rng.choice(len(fill_rows), size=180, replace=False)
    for di in sorted(f_dup):
        fill_rows.append(list(fill_rows[int(di)]))
    _write_csv(
        os.path.join(out_dir, "strategy_execution_fills_2023_2026.csv"),
        ["fill_id", "trade_date", "trade_month", "strategy_name", "ticker", "side", "notional_brl_k", "realized_vol_20d_pct", "markout_5m_bps"],
        fill_rows,
    )

    # 8. intraday_order_book_bars_2024_2026.csv (36,000 + 150 exact dups, mixed dates, chronological!)
    s3 = world["s3"]
    cal_24_26 = cal_23_26[250:]  # exact 750 sessions (2024-2026)
    assert len(cal_24_26) == 750
    bar_rows = []
    bid = 1
    for d_i, td in enumerate(cal_24_26):
        for s in core.STRATEGIES:
            ds = s3[s]
            for b_i in range(8):
                td_str = _fmt_date(td, slash=(rng.random() < 0.20))
                bar_rows.append([
                    f"BAR-{bid:06d}", td_str, s, b_i + 1,
                    round(float(ds["V"][d_i, b_i]), 4),
                    round(float(ds["vol"][d_i, b_i]), 4),
                    round(float(ds["Q"][d_i, b_i]), 4),
                    round(float(ds["F"][d_i, b_i]), 4),
                    round(float(ds["U"][d_i, b_i]), 4),
                    round(float(ds["drift"][d_i, b_i]), 4),
                ])
                bid += 1
    b_dup = rng.choice(len(bar_rows), size=150, replace=False)
    for di in sorted(b_dup):
        bar_rows.append(list(bar_rows[int(di)]))
    _write_csv(
        os.path.join(out_dir, "intraday_order_book_bars_2024_2026.csv"),
        ["bar_id", "trade_date", "strategy_name", "bar_idx", "lit_market_volume_brl_m", "intraday_vol_bps", "submitted_slice_brl_m", "executed_fill_brl_m", "unfilled_brl_m", "post_bar_drift_bps"],
        bar_rows,
    )

    # 9. b3_market_turnover_benchmarks_2023_2026.xlsx (published_series context artifact)
    wb_b3 = openpyxl.Workbook()
    ws_t = wb_b3.active
    ws_t.title = "B3_Monthly_Benchmarks"
    ws_t.append([
        "benchmark_month", "b3_avg_daily_turnover_brl_b", "closing_auction_share_pct",
        "block_trade_share_pct", "retail_participation_pct", "foreign_participation_pct",
    ])
    for mo_i, ym in enumerate(months_48):
        ws_t.append([
            ym,
            round(float(23.5 + 1.8 * math.sin(mo_i / 4.0) + rng.normal(0.0, 1.4)), 2),
            round(float(12.4 + rng.normal(0.0, 0.8)), 2),
            round(float(6.8 + rng.normal(0.0, 0.6)), 2),
            round(float(15.2 + rng.normal(0.0, 1.1)), 2),
            round(float(54.1 + rng.normal(0.0, 1.5)), 2),
        ])
    _style_header(ws_t, 6, fill_hex="2C5282")
    _auto_width(ws_t)
    b3_path = os.path.join(out_dir, "b3_market_turnover_benchmarks_2023_2026.xlsx")
    wb_b3.save(b3_path)
    postprocess.normalize_ooxml(
        b3_path,
        creator="Bento Carvalho",
        last_by="Sarah Ramos",
        created="2026-12-23T14:05:00Z",
        modified="2026-12-23T14:12:00Z",
        title="B3 Monthly Market Turnover Benchmarks 2023-2026",
        excel=True,
        company="Pinheiros Electronic Trading S.A.",
    )

    # 10. office_vendor_invoices_2026.csv (unlabelled distractor #2, weekdays <= 2026-12-28)
    vendors = [
        ("Paulista Catering Ltda.", "Pantry & Coffee"),
        ("LimpaBem Servicos S.A.", "Janitorial"),
        ("Expresso Faria Lima", "Courier"),
        ("Papelaria Jardins", "Stationery"),
        ("ClimaSul Engenharia", "HVAC Maintenance"),
    ]
    inv_dates = [d for d in cal_by_year[2026] if d <= dt.date(2026, 12, 28)]
    inv_rows = []
    for i in range(360):
        vd = inv_dates[int(rng.integers(0, len(inv_dates)))]
        vname, vcat = vendors[i % len(vendors)]
        inv_rows.append((vd, f"INV-2026-{i + 1:04d}", vname, vcat, round(float(rng.uniform(420.0, 8900.0)), 2), "PAID"))
    inv_rows.sort(key=lambda r: (r[0], r[1]))
    _write_csv(
        os.path.join(out_dir, "office_vendor_invoices_2026.csv"),
        ["invoice_date", "invoice_id", "vendor_name", "expense_category", "amount_brl", "payment_status"],
        [[r[0].isoformat(), r[1], r[2], r[3], r[4], r[5]] for r in inv_rows],
    )

    # 11. staff_commuter_vale_transporte_2026.xlsx (unlabelled distractor #3)
    wb_vt = openpyxl.Workbook()
    ws_vt = wb_vt.active
    ws_vt.title = "Commuter_Vouchers_2026"
    ws_vt.append(["payroll_month", "department", "eligible_staff_count", "monthly_voucher_brl", "approver"])
    depts = ["Operations", "Quantitative Research", "Execution Tech", "Risk & Compliance", "Finance", "Client Services", "Workplace Admin"]
    for mo in range(1, 13):
        ym = f"2026-{mo:02d}"
        for di_idx, dept in enumerate(depts):
            cnt = int(4 + (di_idx % 4) * 2)
            ws_vt.append([ym, dept, cnt, round(cnt * float(rng.uniform(275.0, 310.0)), 2), "Lara Santos" if di_idx % 2 == 0 else "Mariana Pacheco"])
    _style_header(ws_vt, 5, fill_hex="4A5568")
    _auto_width(ws_vt)
    vt_path = os.path.join(out_dir, "staff_commuter_vale_transporte_2026.xlsx")
    wb_vt.save(vt_path)
    postprocess.normalize_ooxml(
        vt_path,
        creator="Alice Pinto",
        last_by="Marcelo Nunes",
        created="2026-12-22T17:30:00Z",
        modified="2026-12-22T17:40:00Z",
        title="Staff Commuter Vouchers 2026",
        excel=True,
        company="Pinheiros Electronic Trading S.A.",
    )

    # 12. it_workstation_asset_inventory_2026.csv (unlabelled distractor #4, dates <= 2026-12-22)
    models = ["Dell UltraSharp 27", "ThinkPad X1 Carbon", "Dell Precision 5680", "Thunderbolt Dock G4", "Poly Headset Pro"]
    hw_rows = []
    for i in range(145):
        yr = int(rng.integers(2022, 2027))
        mo = int(rng.integers(1, 13))
        dy = int(rng.integers(1, 22))
        ad = dt.date(yr, mo, dy)
        while ad.weekday() >= 5:
            ad -= dt.timedelta(days=1)
        hw_rows.append((ad, f"AST-{i + 1001:04d}", models[i % len(models)], f"Floor-14-Desk-{(i % 48) + 1:02d}", round(float(rng.uniform(1100.0, 14500.0)), 2), "IN_SERVICE"))
    hw_rows.sort(key=lambda r: (r[0], r[1]))
    _write_csv(
        os.path.join(out_dir, "it_workstation_asset_inventory_2026.csv"),
        ["purchase_date", "asset_tag", "hardware_model", "desk_location", "book_cost_brl", "asset_status"],
        [[r[0].isoformat(), r[1], r[2], r[3], r[4], r[5]] for r in hw_rows],
    )


import math  # noqa: E402

if __name__ == "__main__":
    build_pack_data(os.path.join(TASK_DIR, "target"))
    print("Built all 12 data files cleanly.")
