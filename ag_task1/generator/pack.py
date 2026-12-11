#!/usr/bin/env python3
"""Generate Nordhavn Systematic Capital A/S (ag_task1 v2) input pack files in target/.

Reads exact structural simulations from core.py (SEED = 2711) and emits 13 data/spreadsheet files
(docs.py emits the 3 PDFs for 16 total files: 13 usable + 3 unlabelled fund-operations distractors).
All Excel workbooks are normalized via postprocess.normalize_ooxml with distinct Europe/Copenhagen
timestamps <= 2026-12-31.
"""
import csv
import datetime as dt
import math
import os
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

ORG = "Nordhavn Systematic Capital A/S"
NAVY = "1A365D"
SLATE = "334E68"
ZEBRA = "F7FAFC"
BORDER_CLR = "CBD5E1"
THIN = Side(style="thin", color=BORDER_CLR)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

NORDIC_TICKER_ROOTS = [
    "NOVO", "MAERSK", "DSV", "ORSTED", "VWS", "CARLB", "COLOB", "NZYMB", "DEMANT", "GN",
    "PNDORA", "TRYG", "DANSKE", "JYSK", "SYDB", "ROCKB", "RBREW", "AMBU", "BAVA", "ISS",
    "VOLVB", "ATCOA", "INVEB", "ASSAB", "SAND", "SEBA", "SHBA", "SWEDA", "HM", "ERICB",
    "HEXA", "ALFA", "EPI", "NIBE", "EQT", "SKFB", "SSABA", "BOL", "SCA", "TELIA",
    "EQNR", "DNB", "NHY", "TEL", "ORK", "YAR", "MOWI", "SALM", "AKERBP", "KOG",
    "SUBC", "GJF", "STB", "TOM", "BAKKA", "NOD", "KAHOT", "VAR", "FRO", "HAFNI",
    "NDAFI", "NOKIA", "SAMPO", "KNEBV", "UPM", "NESTE", "FORTUM", "STERV", "WRT1V", "METSO",
    "ELISA", "KESKOB", "ORNBV", "VALMT", "KOJAMO", "HUH1V", "TIETO", "OUT1V", "CGCBV", "KCR",
    "SAP", "SIE", "ALV", "DTE", "MBG", "BMW", "BAS", "ADS", "IFX", "MUV2",
    "DB1", "DHL", "RWE", "EOAN", "HEN3", "BEI", "VNA", "FRE", "MTX", "SY1",
    "ASML", "INGA", "PHIA", "HEIA", "AD", "WKL", "DSM", "KPN", "NN", "ABN",
    "AKZA", "ASM", "BESI", "IMCD", "RAND", "UMG", "EXO", "PRX", "AALB", "VPK",
    "MC", "OR", "TTE", "SAN", "AIR", "SU", "AI", "BNP", "ACA", "CS",
    "DG", "SGO", "BN", "RI", "KER", "EL", "SAF", "CAP", "DSY", "STMPA",
    "NESN", "ROG", "NOVN", "UBSG", "ABBN", "ZURN", "CFR", "SIKA", "LONN", "ALCN",
    "GIVN", "HOLN", "SCMN", "SREN", "PGHN", "GEBN", "SOON", "SLHN", "KNIN", "LOGN",
    "AZN", "SHEL", "HSBA", "ULVR", "BP", "RIO", "GSK", "DGE", "REL", "LSEG",
    "NG", "BA", "CRH", "EXPN", "CPG", "AHT", "FERG", "RKT", "SSE", "TSCO",
]


def _month_end_dates(start_year, n_months):
    dates = []
    y, m = start_year, 1
    for _ in range(n_months):
        if m == 12:
            ny, nm = y + 1, 1
        else:
            ny, nm = y, m + 1
        d = dt.date(ny, nm, 1) - dt.timedelta(days=1)
        dates.append(d)
        y, m = ny, nm
    return dates


def _trading_days_2024_2026():
    """Return exactly 756 trading dates (252 per year for 2024, 2025, 2026)."""
    out = []
    for yr in (2024, 2025, 2026):
        d = dt.date(yr, 1, 2)
        yr_days = []
        while d.year == yr and len(yr_days) < 252:
            if d.weekday() < 5:
                yr_days.append(d)
            d += dt.timedelta(days=1)
        assert len(yr_days) == 252
        out.extend(yr_days)
    return out


def _fmt_date(d, use_slash=False):
    if use_slash:
        return d.strftime("%d/%m/%Y")
    return d.strftime("%Y-%m-%d")


def _style_sheet(ws, headers, rows, num_fmts=None, widths=None):
    fill_h = PatternFill("solid", fgColor=NAVY)
    for ci, h in enumerate(headers, start=1):
        c = ws.cell(row=1, column=ci, value=h)
        c.fill = fill_h
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BOX
    ws.row_dimensions[1].height = 24
    for ri, row in enumerate(rows, start=2):
        bg = PatternFill("solid", fgColor=ZEBRA if ri % 2 == 1 else "FFFFFF")
        for ci, val in enumerate(row, start=1):
            c = ws.cell(row=ri, column=ci, value=val)
            c.fill = bg
            c.font = Font(name="Calibri", size=10, color="111827")
            c.border = BOX
            if num_fmts and ci - 1 < len(num_fmts) and num_fmts[ci - 1]:
                c.number_format = num_fmts[ci - 1]
            c.alignment = Alignment(horizontal="right" if isinstance(val, (int, float)) else "left", vertical="center")
        ws.row_dimensions[ri].height = 19
    if widths:
        for ci, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(ci)].width = w
    ws.freeze_panes = "A2"


def generate_pack(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    rng_mess = np.random.default_rng(core.SEED + 909)

    panel, _ = core.sim_step1(core.SEED)
    s2_data, _ = core.sim_step2(core.SEED)
    s3_hist, baskets_2027, _ = core.sim_step3(core.SEED)

    # 1. sleeve_code_crosswalk.csv
    with open(os.path.join(out_dir, "sleeve_code_crosswalk.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["legacy_sleeve_code", "canonical_sleeve_id", "sleeve_name", "strategy_style", "cutover_date"])
        styles = {
            "OREN-VAL": "Nordic & European Relative Value",
            "KATT-VOL": "Cross-Sectional Volatility Dispersion",
            "JYLL-QUAL": "Quality Compounder Neutral",
            "NORD-MOM": "Cross-Sectional Equity Momentum",
            "SKAG-REV": "Short-Horizon Liquidity Reversal",
            "BALT-CAR": "Dividend & Event Carry Neutral",
        }
        for sl in core.SLEEVES:
            m = core.SLEEVE_META[sl]
            w.writerow([m["legacy_code"], sl, m["name"], styles[sl], "2024-01-01"])

    # 2. sleeve_deployment_plan_2027.xlsx (6 PROPOSED_2027 + 2 DRAFT_2026 rows)
    wb_plan = openpyxl.Workbook()
    ws_p = wb_plan.active
    ws_p.title = "Production_Deployment_2027"
    plan_headers = [
        "proposal_id", "sleeve_id", "sleeve_name", "status", "effective_date",
        "pilot_aum_eur_m", "target_aum_eur_m", "planned_annual_turnover_2027",
        "target_short_gross_eur_m", "hurdle_net_active_return_pct",
    ]
    plan_rows = []
    for idx, sl in enumerate(core.SLEEVES, start=1):
        m = core.SLEEVE_META[sl]
        plan_rows.append([
            f"NSC-2027-P0{idx}", sl, m["name"], "PROPOSED_2027", "2027-01-01",
            float(m["pilot_aum_eur_m"]), float(core.TARGET_AUM_EUR_M),
            float(m["turnover_2027"]), float(core.TARGET_AUM_EUR_M), float(core.HURDLE_NET_PCT),
        ])
    # Two superseded preliminary 2026 draft rows (excluded by policy Sec 1.1)
    plan_rows.append([
        "NSC-2026-D07", "SKAG-REV", "Skagerrak Short-Term Reversal", "DRAFT_2026", "2026-09-15",
        55.0, 150.0, 9.2, 150.0, 4.50,
    ])
    plan_rows.append([
        "NSC-2026-D08", "BALT-CAR", "Baltic Dividend & Carry Neutral", "DRAFT_2026", "2026-09-15",
        70.0, 120.0, 3.2, 120.0, 4.50,
    ])
    _style_sheet(
        ws_p, plan_headers, plan_rows,
        num_fmts=["@", "@", "@", "@", "@", "0.0", "0.0", "0.0", "0.0", "0.00"],
        widths=[16, 13, 32, 16, 14, 16, 16, 24, 22, 24],
    )
    plan_path = os.path.join(out_dir, "sleeve_deployment_plan_2027.xlsx")
    wb_plan.save(plan_path)
    postprocess.normalize_ooxml(
        plan_path,
        creator="Tine Bech",
        last_by="Gert Schultz",
        created="2026-12-15T09:12:00Z",
        modified="2026-12-18T14:22:00Z",
        excel=True,
        company=ORG,
    )

    # 3. research_backtest_trials_2017_2026.csv (55,920 rows) + 4. sleeve_champion_registry_2026.csv
    me_dates = _month_end_dates(2017, 120)
    champ_rows = []
    trial_rows = []
    tm_counter = 1
    for sl in core.SLEEVES:
        m = core.SLEEVE_META[sl]
        R = panel[sl]["r_monthly"]  # (120, M)
        ann = panel[sl]["ann_means"]
        cidx = panel[sl]["champ_idx"]
        T, M = R.shape
        champ_model_id = f"{sl}-M{cidx + 1:03d}"
        champ_rows.append([
            sl, m["name"], champ_model_id, M, "2017-01-31", "2026-12-31",
            f"{float(ann[cidx]):.4f}",
            f"{float(np.std(R[:, cidx], ddof=1) * math.sqrt(12.0)):.4f}",
            "ACTIVE_CHAMPION_2026",
        ])
        for mi in range(M):
            mid = f"{sl}-M{mi + 1:03d}"
            for ti in range(T):
                d = me_dates[ti]
                # Pre-2024 legacy code on 30% of early rows
                scode = m["legacy_code"] if (d.year < 2024 and rng_mess.random() < 0.30) else sl
                trial_rows.append([
                    f"TRM-{tm_counter:06d}",
                    scode,
                    mid,
                    _fmt_date(d, use_slash=False),
                    f"{float(R[ti, mi]):.6f}",
                ])
                tm_counter += 1

    with open(os.path.join(out_dir, "sleeve_champion_registry_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "sleeve_id", "sleeve_name", "champion_model_id", "candidate_models_evaluated",
            "backtest_start_date", "backtest_end_date", "champion_ann_gross_return_pct",
            "champion_ann_vol_pct", "registry_status",
        ])
        w.writerows(champ_rows)

    with open(os.path.join(out_dir, "research_backtest_trials_2017_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["trial_month_id", "sleeve_code", "model_id", "month_end_date", "monthly_gross_active_return_pct"])
        w.writerows(trial_rows)

    # 5. fund_capital_flows_2024_2026.csv (756 daily commingled fund LP flow rows)
    # Reconstruct exact day-level LP flow series from Step 2 seed
    rng_fl = np.random.default_rng(core.SEED + 202)
    n_days = 756
    tdays = _trading_days_2024_2026()
    nav = 1200.0 + np.cumsum(rng_fl.normal(0.15, 2.0, size=n_days))
    reg = rng_fl.choice([0, 1, 2], size=n_days, p=[0.60, 0.25, 0.15])
    abs_flow_pct = np.where(
        reg == 0, rng_fl.uniform(0.0005, 0.006, size=n_days),
        np.where(reg == 1, rng_fl.uniform(0.005, 0.028, size=n_days), rng_fl.uniform(0.025, 0.075, size=n_days))
    )
    flow_sign = rng_fl.choice([-1.0, 1.0], size=n_days)
    net_flow_m = flow_sign * abs_flow_pct * nav
    sub_m = np.maximum(0.0, net_flow_m) + rng_fl.uniform(0.5, 2.5, size=n_days)
    red_m = np.maximum(0.0, -net_flow_m) + rng_fl.uniform(0.5, 2.5, size=n_days)
    net_flow_m = sub_m - red_m

    with open(os.path.join(out_dir, "fund_capital_flows_2024_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["flow_date", "fund_nav_eur_m", "subscriptions_eur_m", "redemptions_eur_m", "net_flow_eur_m"])
        for di in range(n_days):
            w.writerow([
                _fmt_date(tdays[di], use_slash=False),
                f"{float(nav[di]):.4f}",
                f"{float(sub_m[di]):.4f}",
                f"{float(red_m[di]):.4f}",
                f"{float(net_flow_m[di]):.4f}",
            ])

    # 6. execution_parent_orders_2024_2026.csv (37,200 clean + 220 duplicate export rows)
    n_ord_total = len(s2_data["sleeve"])
    order_rows = []
    for i in range(n_ord_total):
        si = int(s2_data["sleeve"][i])
        sl = core.SLEEVES[si]
        m = core.SLEEVE_META[sl]
        d = tdays[int(s2_data["day"][i])]
        # Mix DD/MM/YYYY on 22% of order rows and legacy codes on early Q1-2024 rows
        use_slash = bool(rng_mess.random() < 0.22)
        scode = m["legacy_code"] if (d < dt.date(2024, 4, 1) and rng_mess.random() < 0.50) else sl
        tk = NORDIC_TICKER_ROOTS[(si * 30 + (i % 30)) % len(NORDIC_TICKER_ROOTS)]
        side = "BUY" if (i % 2 == 0) else "SELL"
        order_rows.append([
            f"ORD-{i + 1:06d}",
            _fmt_date(d, use_slash=use_slash),
            scode,
            tk,
            side,
            f"{float(s2_data['q_m'][i] * 1e6):.2f}",
            f"{float(s2_data['adv_m'][i] * 1e6):.2f}",
            f"{float(s2_data['vol'][i]):.3f}",
            f"{float(s2_data['spr'][i]):.3f}",
            f"{float(s2_data['is_bps'][i]):.4f}",
        ])
    # Append 220 exact duplicate export replay rows
    dup_ord_idx = rng_mess.choice(n_ord_total, size=220, replace=False)
    for di in dup_ord_idx:
        order_rows.append(list(order_rows[int(di)]))
    # Deterministic shuffle preserving all records
    perm_o = rng_mess.permutation(len(order_rows))
    order_rows = [order_rows[int(k)] for k in perm_o]

    with open(os.path.join(out_dir, "execution_parent_orders_2024_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "order_id", "trade_date", "sleeve_code", "ticker", "side",
            "order_notional_eur", "adv_eur", "daily_vol_bps", "quoted_half_spread_bps", "realized_is_bps",
        ])
        w.writerows(order_rows)

    # 7. stock_loan_availability_2026.csv & 8. target_short_baskets_2027.csv (180 stocks: 30 per sleeve)
    avail_rows = []
    basket_rows = []
    for si, sl in enumerate(core.SLEEVES):
        b = baskets_2027[sl]
        for j in range(30):
            tk = NORDIC_TICKER_ROOTS[si * 30 + j]
            avail_rows.append([
                tk, sl, "2026-12-31",
                f"{float(b['lendable_m'][j]):.4f}",
                f"{float(b['mkt_borrowed_ex'][j]):.4f}",
                f"{float(b['nsc_pilot_short'][j]):.4f}",
            ])
            basket_rows.append([
                sl, tk, "2027-01-01",
                f"{float(b['w'][j]):.6f}",
                f"{float(b['nsc_short_2027'][j]):.4f}",
            ])

    with open(os.path.join(out_dir, "stock_loan_availability_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "ticker", "primary_sleeve_id", "as_of_date",
            "lendable_supply_eur_m", "market_borrowed_ex_nsc_eur_m", "nsc_pilot_short_eur_m",
        ])
        w.writerows(avail_rows)

    with open(os.path.join(out_dir, "target_short_baskets_2027.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sleeve_id", "ticker", "effective_date", "short_weight", "target_short_notional_eur_m"])
        w.writerows(basket_rows)

    # 9. prime_broker_borrow_invoices_2024_2026.csv (21,600 clean + 140 duplicate rows)
    # 10. prime_broker_recall_notices_2024_2026.csv (linked mandatory recall & buy-in notices)
    pb_months = _month_end_dates(2024, 36)
    inv_rows = []
    rec_rows = []
    rec_counter = 1
    n_pb_total = len(s3_hist["u"])
    # Each sleeve has 36 months x 100 positions = 3,600 rows
    for i in range(n_pb_total):
        si = int(s3_hist["sleeve"][i])
        sl = core.SLEEVES[si]
        m = core.SLEEVE_META[sl]
        local_i = i - si * 3600
        mo_i = local_i // 100
        pos_i = local_i % 100
        bm_date = pb_months[mo_i]
        bm_str = bm_date.strftime("%Y-%m")
        scode = m["legacy_code"] if (bm_date < dt.date(2024, 4, 1) and rng_mess.random() < 0.45) else sl
        if pos_i < 30:
            tk = NORDIC_TICKER_ROOTS[si * 30 + pos_i]
        else:
            tk = f"EU{(si * 100 + pos_i):03d}"
        not_eur = float(s3_hist["notional"][i] * 1e6)
        u_pct = float(s3_hist["u"][i] * 100.0)
        inv_rate_pct = float(s3_hist["inv_rate"][i])
        recalled = int(s3_hist["recalled"][i])
        buy_pct = float(s3_hist["buyin_pct"][i])
        # Monthly invoiced borrow fee in EUR = short_notional * (inv_rate_pct / 100) / 12
        inv_fee_eur = not_eur * (inv_rate_pct / 100.0) / 12.0
        days_billed = int(rng_mess.integers(10, 23)) if recalled == 1 else 30
        status_str = "RECALLED_MID_MONTH" if recalled == 1 else "HELD_FULL_MONTH"
        inv_id = f"PBV-{i + 1:06d}"
        inv_rows.append([
            inv_id, bm_str, scode, tk,
            f"{not_eur:.2f}", f"{u_pct:.3f}", f"{inv_fee_eur:.2f}", days_billed, status_str,
        ])
        if recalled == 1:
            buy_cost_eur = not_eur * (buy_pct / 100.0)
            rec_rows.append([
                f"RCL-{rec_counter:05d}", inv_id, bm_str, scode, tk,
                f"{not_eur:.2f}", f"{u_pct:.3f}", f"{buy_pct * 100.0:.2f}", f"{buy_cost_eur:.2f}",
            ])
            rec_counter += 1

    dup_pb_idx = rng_mess.choice(n_pb_total, size=140, replace=False)
    for di in dup_pb_idx:
        inv_rows.append(list(inv_rows[int(di)]))
    perm_pb = rng_mess.permutation(len(inv_rows))
    inv_rows = [inv_rows[int(k)] for k in perm_pb]

    with open(os.path.join(out_dir, "prime_broker_borrow_invoices_2024_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "invoice_id", "billing_month", "sleeve_code", "ticker",
            "short_notional_eur", "market_utilization_pct", "invoiced_borrow_fee_eur",
            "days_billed", "position_status",
        ])
        w.writerows(inv_rows)

    with open(os.path.join(out_dir, "prime_broker_recall_notices_2024_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "recall_notice_id", "invoice_id", "billing_month", "sleeve_code", "ticker",
            "recalled_notional_eur", "market_utilization_pct", "buyin_penalty_bps", "buyin_cost_eur",
        ])
        w.writerows(rec_rows)

    # 11. historical_sleeve_cost_summary_2024_2026.xlsx (arithmetically exact historical pilot summary)
    wb_hist = openpyxl.Workbook()
    ws_h = wb_hist.active
    ws_h.title = "Historical_Pilot_Summary"
    h_headers = [
        "sleeve_id", "sleeve_name", "champion_ann_gross_return_pct_2017_2026",
        "pilot_notional_weighted_is_bps_2024_2026", "pilot_exec_drag_pct_2024_2026",
        "pilot_borrow_fee_pct_2024_2026", "pilot_recall_buyin_pct_2024_2026",
    ]
    h_rows = []
    for si, sl in enumerate(core.SLEEVES):
        m = core.SLEEVE_META[sl]
        ann_ch = float(panel[sl]["ann_means"][panel[sl]["champ_idx"]])
        ms2 = s2_data["sleeve"] == si
        wmean_is = float(np.sum(s2_data["q_m"][ms2] * s2_data["is_bps"][ms2]) / np.sum(s2_data["q_m"][ms2]))
        pil_exec = m["turnover_2027"] * wmean_is / 100.0
        # Core 30 pilot positions in s3_hist (pos_i < 30 across 36 months)
        ms3 = np.zeros(n_pb_total, dtype=bool)
        for mo_i in range(36):
            st = si * 3600 + mo_i * 100
            ms3[st:st + 30] = True
        pil_inv = float(np.sum(s3_hist["notional"][ms3] * s3_hist["inv_rate"][ms3]) / np.sum(s3_hist["notional"][ms3]))
        pil_rec = float(np.sum(s3_hist["notional"][ms3] * 12.0 * s3_hist["buyin_pct"][ms3]) / np.sum(s3_hist["notional"][ms3]))
        h_rows.append([sl, m["name"], round(ann_ch, 3), round(wmean_is, 3), round(pil_exec, 3), round(pil_inv, 3), round(pil_rec, 3)])
    _style_sheet(
        ws_h, h_headers, h_rows,
        num_fmts=["@", "@", "0.000", "0.000", "0.000", "0.000", "0.000"],
        widths=[13, 32, 34, 34, 26, 26, 28],
    )
    hist_path = os.path.join(out_dir, "historical_sleeve_cost_summary_2024_2026.xlsx")
    wb_hist.save(hist_path)
    postprocess.normalize_ooxml(
        hist_path,
        creator="Jonna Nilsson",
        last_by="Sofie Lauritsen",
        created="2026-12-27T11:08:00Z",
        modified="2026-12-30T16:14:00Z",
        excel=True,
        company=ORG,
    )

    # 12. Distractor #1: copenhagen_vendor_market_data_invoices_2026.csv
    vendors = [
        ("Nordic Exchange Level-2 Feed", "TICK_FEED", 14200.0),
        ("Copenhagen Corporate Actions Wire", "REF_DATA", 6800.0),
        ("Pan-European Tick Archive Cloud", "HIST_STORAGE", 9400.0),
        ("ESG Governance Ratings License", "ALT_DATA", 5100.0),
        ("OMS Compliance Surveillance Seat", "COMPLIANCE", 7600.0),
        ("FX Fixing Benchmark Subscription", "BENCHMARK", 3200.0),
    ]
    with open(os.path.join(out_dir, "copenhagen_vendor_market_data_invoices_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["vendor_invoice_id", "billing_month", "vendor_name", "service_category", "invoice_eur", "cost_center"])
        vc = 1
        for mo in range(1, 13):
            for vname, vcat, base_eur in vendors:
                amt = base_eur * (1.0 + rng_mess.normal(0.0, 0.03))
                w.writerow([f"MDV-2026-{vc:04d}", f"2026-{mo:02d}", vname, vcat, f"{amt:.2f}", "CPH-TECH-OPS"])
                vc += 1

    # 13. Distractor #2: research_compute_cluster_usage_2026.xlsx
    wb_comp = openpyxl.Workbook()
    ws_c = wb_comp.active
    ws_c.title = "Cluster_Utilization_2026"
    c_headers = ["billing_month", "cluster_node_pool", "cpu_core_hours", "gpu_hours", "storage_tb_month", "hosting_cost_eur"]
    c_rows = []
    pools = [("CPH-CPU-BATCH", 48000, 0, 112.0, 18400.0), ("CPH-GPU-TRAIN", 6200, 3800, 48.0, 24100.0), ("CPH-ARCHIVE-S3", 1400, 0, 340.0, 6200.0)]
    for mo in range(1, 13):
        for pname, cpu, gpu, tb, cost in pools:
            c_rows.append([
                f"2026-{mo:02d}", pname,
                int(cpu * (1.0 + rng_mess.normal(0.0, 0.06))),
                int(gpu * (1.0 + rng_mess.normal(0.0, 0.08))) if gpu else 0,
                round(tb * (1.0 + 0.015 * mo), 1),
                round(cost * (1.0 + rng_mess.normal(0.0, 0.04)), 2),
            ])
    _style_sheet(ws_c, c_headers, c_rows, num_fmts=["@", "@", "#,##0", "#,##0", "0.0", "#,##0.00"], widths=[14, 18, 16, 14, 18, 18])
    comp_path = os.path.join(out_dir, "research_compute_cluster_usage_2026.xlsx")
    wb_comp.save(comp_path)
    postprocess.normalize_ooxml(
        comp_path,
        creator="Helge Norgaard",
        last_by="Laust Ravn",
        created="2026-12-21T08:45:00Z",
        modified="2026-12-28T13:30:00Z",
        excel=True,
        company=ORG,
    )


if __name__ == "__main__":
    generate_pack(os.path.join(TASK_DIR, "target"))
    print("PACK OK: 13 data/spreadsheet files written to target/")
