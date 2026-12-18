#!/usr/bin/env python3
"""deliver.py: Build the 3 golden deliverables in ag_task1/golden/ and cut ag_task1/golden.zip.

Deliverables (all numbers drawn directly from figures.json + pack-only analysis.py):
  1. fy2027_quarterly_net_return_forecast.csv
  2. bennelong_fy2027_backtest_forecast.py  (standalone, executed & verified against target/)
  3. bennelong_fy2027_strategy_forecast.xlsx (8 domain-native sheets, live Excel formulas,
     native Excel charts, LibreOffice Calc formula caching, zero formula errors,
     normalized via postprocess.normalize_ooxml(..., excel=True))
"""
import csv
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import analysis  # noqa: E402
import postprocess  # noqa: E402

SYD_TZ = dt.timezone(dt.timedelta(hours=11))  # AEDT (UTC+11)


def _write_forecast_csv(path, res, figs):
    """1. fy2027_quarterly_net_return_forecast.csv."""
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    cb = figs["combine"]
    cc = figs["contractual_constants"]

    fieldnames = [
        "period",
        "projected_net_return_bps",
        "projected_net_return_pct",
        "uncertainty_low_bps",
        "uncertainty_high_bps",
        "hurdle_bps",
        "margin_vs_hurdle_bps",
        "hurdle_status",
        "reconciled_1x_capital_alpha_bps",
        "mean_deployed_1x_capital_aud_m",
        "net_franking_carry_aud_m",
        "net_franking_carry_1x_bps",
        "target_portfolio_vol_1x_bps",
        "gross_exposure_multiple",
        "fixed_mgmt_fee_bps",
    ]
    rows = []
    for qk in analysis.QUARTERS_2027:
        r_bps = cb["golden_q_bps"][qk]
        lo_bps, hi_bps = cb["fam_q_range_bps"][qk]
        status = "CLEAR" if qk in cb["golden_call"] else "FAIL"
        rows.append({
            "period": qk,
            "projected_net_return_bps": f"{r_bps:.2f}",
            "projected_net_return_pct": f"{r_bps / 100.0:.4f}",
            "uncertainty_low_bps": f"{lo_bps:.2f}",
            "uncertainty_high_bps": f"{hi_bps:.2f}",
            "hurdle_bps": f"{cc['hurdle_qtr_bps']:.2f}",
            "margin_vs_hurdle_bps": f"{r_bps - cc['hurdle_qtr_bps']:.2f}",
            "hurdle_status": status,
            "reconciled_1x_capital_alpha_bps": f"{s1['S1_CapAlpha_Qtr']:.2f}",
            "mean_deployed_1x_capital_aud_m": f"{s1['mean_deployed_cap_aud_m']:.2f}",
            "net_franking_carry_aud_m": f"{s2['carry_aud_m'][qk]:.4f}",
            "net_franking_carry_1x_bps": f"{s2['carry_1x_bps'][qk]:.2f}",
            "target_portfolio_vol_1x_bps": f"{s3['vol_q_bps'][qk]:.2f}",
            "gross_exposure_multiple": f"{cb['lev_q'][qk]:.4f}",
            "fixed_mgmt_fee_bps": f"{cc['fixed_mgmt_fee_qtr_bps']:.2f}",
        })
    c_bps = cb["compounded_fy27_bps"]
    c_lo, c_hi = cb["compounded_range_bps"]
    raw_s2_m = res["step2"]["carry_aud_m"]
    raw_s2_bps = res["step2"]["carry_1x_bps"]
    rows.append({
        "period": "FY2027_COMPOUNDED",
        "projected_net_return_bps": f"{c_bps:.2f}",
        "projected_net_return_pct": f"{c_bps / 100.0:.4f}",
        "uncertainty_low_bps": f"{c_lo:.2f}",
        "uncertainty_high_bps": f"{c_hi:.2f}",
        "hurdle_bps": "",
        "margin_vs_hurdle_bps": "",
        "hurdle_status": "SOLE_CLEAR_Q2_2027",
        "reconciled_1x_capital_alpha_bps": f"{s1['S1_CapAlpha_Qtr']:.2f}",
        "mean_deployed_1x_capital_aud_m": f"{s1['mean_deployed_cap_aud_m']:.2f}",
        "net_franking_carry_aud_m": f"{sum(raw_s2_m[q] for q in analysis.QUARTERS_2027):.4f}",
        "net_franking_carry_1x_bps": f"{sum(raw_s2_bps[q] for q in analysis.QUARTERS_2027):.2f}",
        "target_portfolio_vol_1x_bps": "",
        "gross_exposure_multiple": "",
        "fixed_mgmt_fee_bps": f"{cc['fixed_mgmt_fee_qtr_bps'] * 4.0:.2f}",
    })
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def _write_standalone_py(path):
    """2. bennelong_fy2027_backtest_forecast.py: standalone reproducible production script."""
    script = '''#!/usr/bin/env python3
"""bennelong_fy2027_backtest_forecast.py

Reproducible FY2027 quarterly volatility-targeted net excess return forecast for
Bennelong ASX Market-Neutral Fund (Bennelong Systematic Equities Pty Ltd, Sydney).

Reads strictly from the archived operational pack (default: ./target or current directory),
reconciles all 60 monthly audited Fund Admin NAV statements to the cent, replays statutory
ATO ITAA 1997 s.207-145 / s.160APHO split-aware FIFO tax lots and Macquarie Prime Services
lender-domicile manufactured franking in AUD, prices approved FY2027 target portfolio active
volatility across split-adjusted 5-year ASX equity returns, evaluates full-sample methodology
sensitivity ranges, and emits fy2027_quarterly_net_return_forecast.csv.

Usage:
    python3 bennelong_fy2027_backtest_forecast.py --data-dir ./target --out-csv fy2027_quarterly_net_return_forecast.csv
"""
import argparse
import collections
import csv
import datetime as dt
import itertools
import json
import math
import os

import numpy as np
import pandas as pd
from sklearn.covariance import LedoitWolf

# Contractual mandate parameters (BSE-IMA-2026-04, MQP-BSE-2026-09, LFS-OPS-2026-118)
MANDATE_BASE_CAPITAL_M = 250.0
VOL_TARGET_QTR_BPS = 400.0
MAX_GROSS_EXPOSURE = 1.25
FIXED_MGMT_FEE_QTR_BPS = 37.5
HURDLE_QTR_BPS = 195.0
PERF_FEE_RATE = 0.20
QTR_TRADING_DAYS = 63
ATO_CLEAR_DAYS = 45
AU_CORP_TAX_RATE = 0.30
FRANKING_GROSSUP = AU_CORP_TAX_RATE / (1.0 - AU_CORP_TAX_RATE)
BROKERAGE_EX_GST_BPS = 4.20
GST_RATE = 0.10
RITC_RECOVERY = 0.75
NET_BROKERAGE_BPS = BROKERAGE_EX_GST_BPS * (1.0 + GST_RATE * (1.0 - RITC_RECOVERY))
STOCK_LOAN_FEE_ANN_BPS = 42.0
SHORT_REBATE_SPREAD_PCT = 1.50
AS_OF_EVAL_DATE = dt.date(2026, 12, 30)
QUARTERS_2027 = ["Q1_2027", "Q2_2027", "Q3_2027", "Q4_2027"]


def ato_primary_clear_days(acq_d, ex_d, disp_d, as_of_date, sec_windows):
    """Statutory ITAA 1997 s.207-145 / former s.160APHO primary qualification window clear at-risk days."""
    prim_end = ex_d + dt.timedelta(days=45)
    eval_end = disp_d if disp_d is not None else as_of_date
    eff_end = min(eval_end, prim_end)
    if eff_end <= acq_d:
        return 0
    excl_end = (disp_d is not None and disp_d <= prim_end)
    last_at_risk = eff_end - dt.timedelta(days=1) if excl_end else eff_end
    first_at_risk = acq_d + dt.timedelta(days=1)
    if last_at_risk < first_at_risk:
        return 0
    gross_days = (last_at_risk - first_at_risk).days + 1
    hedged = set()
    for h0, h1 in sec_windows:
        ov0 = max(first_at_risk, h0)
        ov1 = min(last_at_risk, h1)
        if ov1 >= ov0:
            cur = ov0
            while cur <= ov1:
                hedged.add(cur)
                cur += dt.timedelta(days=1)
    return max(0, gross_days - len(hedged))


def load_archive(data_dir):
    """Load the 11 domestic ASX equity operational files (excluding non-equity market files)."""
    fx_df = pd.read_csv(os.path.join(data_dir, "rba_fx_rates_daily_2022_2026.csv"))
    date_strs = fx_df["trade_date"].tolist()
    dates = [dt.date.fromisoformat(s) for s in date_strs]
    date_to_t = {s: idx for idx, s in enumerate(date_strs)}
    T = len(dates)

    fx_to_aud = {
        "AUD": np.ones(T, dtype=float),
        "USD": fx_df["aud_per_usd"].to_numpy(dtype=float),
        "GBP": fx_df["aud_per_gbp"].to_numpy(dtype=float),
        "NZD": fx_df["aud_per_nzd"].to_numpy(dtype=float),
    }
    rba_cash = fx_df["rba_cash_rate_pct"].to_numpy(dtype=float)
    asx200_ret = fx_df["asx200_daily_ret"].to_numpy(dtype=float)

    stocks, splits, takeovers, div_events = [], [], [], []
    with open(os.path.join(data_dir, "asx_security_master_and_actions_2022_2026.jsonl"), encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            rt = rec["record_type"]
            if rt == "SECURITY_MASTER":
                stocks.append(rec)
            elif rt in ("STOCK_SPLIT", "REVERSE_CONSOLIDATION"):
                splits.append(rec)
            elif rt == "CASH_TAKEOVER_EXIT":
                takeovers.append(rec)
            elif rt == "DIVIDEND_EVENT":
                div_events.append(rec)

    code_to_i = {s["asx_code"]: i for i, s in enumerate(stocks)}
    N = len(stocks)
    cdi_ratios = np.array([float(s["cdi_ratio"]) for s in stocks], dtype=float)
    home_ccys = [s["home_ccy"] for s in stocks]
    sec_names = sorted({s["gics_sector"] for s in stocks})
    sec_to_idx = {nm: idx for idx, nm in enumerate(sec_names)}
    stock_sec_idx = np.array([sec_to_idx[s["gics_sector"]] for s in stocks], dtype=int)

    hold_df = pd.read_parquet(os.path.join(data_dir, "asx_daily_holdings_2022_2026.parquet"))
    px_df = pd.read_parquet(os.path.join(data_dir, "asx_daily_prices_2022_2026.parquet"))
    shares = np.zeros((T, N), dtype=np.int64)
    active_mask = np.zeros((T, N), dtype=bool)
    t_h = hold_df["trade_date"].map(date_to_t).to_numpy(dtype=int)
    i_h = hold_df["asx_code"].map(code_to_i).to_numpy(dtype=int)
    shares[t_h, i_h] = hold_df["eod_shares"].to_numpy(dtype=np.int64)
    active_mask[t_h, i_h] = True

    px_home = np.zeros((T, N), dtype=float)
    t_p = px_df["trade_date"].map(date_to_t).to_numpy(dtype=int)
    i_p = px_df["asx_code"].map(code_to_i).to_numpy(dtype=int)
    px_home[t_p, i_p] = px_df["close_price_home"].to_numpy(dtype=float)

    split_mult = np.ones((T, N), dtype=float)
    for sp in splits:
        split_mult[date_to_t[sp["eff_date"]], code_to_i[sp["asx_code"]]] = float(sp["share_ratio"])

    daily_ca_cash_aud = np.zeros(T, dtype=float)
    for tk in takeovers:
        daily_ca_cash_aud[date_to_t[tk["eff_date"]]] += float(tk["total_cash_proceeds_aud"])

    div_ps_mat = np.zeros((T, N), dtype=float)
    div_by_id = {}
    for dv in div_events:
        div_ps_mat[date_to_t[dv["ex_date"]], code_to_i[dv["asx_code"]]] = float(dv["cash_div_ps_aud"])
        div_by_id[dv["div_id"]] = dv

    fills_df = pd.read_csv(os.path.join(data_dir, "asx_broker_fills_2022_2026.csv"))
    nav_df = pd.read_csv(os.path.join(data_dir, "fund_admin_monthly_nav_2022_2026.csv"))
    tw_df = pd.read_csv(os.path.join(data_dir, "bennelong_fy2027_target_weights.csv"))
    fy27_w = {qk: np.zeros(N, dtype=float) for qk in QUARTERS_2027}
    for _, row in tw_df.iterrows():
        fy27_w[row["forecast_quarter"]][code_to_i[row["asx_code"]]] = float(row["target_weight_1x"])

    hw_df = pd.read_csv(os.path.join(data_dir, "asx_sector_hedge_windows_2022_2026.csv"))
    sector_hedge_windows = {nm: [] for nm in sec_names}
    for _, row in hw_df.iterrows():
        sector_hedge_windows[row["gics_sector"]].append((
            dt.date.fromisoformat(row["start_date"]),
            dt.date.fromisoformat(row["end_date"]),
        ))

    lots_df = pd.read_csv(os.path.join(data_dir, "ato_fifo_tax_lots_2022_2026.csv"), keep_default_na=False)
    pb_df = pd.read_csv(os.path.join(data_dir, "prime_broker_stock_loan_2022_2026.csv"), keep_default_na=False)

    day_yr = np.array([d.year for d in dates], dtype=int)
    day_mo = np.array([d.month for d in dates], dtype=int)
    day_qnum = np.array([(d.month - 1) // 3 + 1 for d in dates], dtype=int)
    day_q = (day_yr - 2022) * 4 + (day_qnum - 1)
    day_m = (day_yr - 2022) * 12 + (day_mo - 1)

    return {
        "dates": dates, "date_strs": date_strs, "date_to_t": date_to_t, "T": T, "N": N,
        "stocks": stocks, "code_to_i": code_to_i, "cdi_ratios": cdi_ratios, "home_ccys": home_ccys,
        "sec_names": sec_names, "stock_sec_idx": stock_sec_idx, "fx_to_aud": fx_to_aud,
        "rba_cash": rba_cash, "asx200_ret": asx200_ret, "shares": shares, "active_mask": active_mask,
        "px_home": px_home, "split_mult": split_mult, "splits": splits, "takeovers": takeovers,
        "daily_ca_cash_aud": daily_ca_cash_aud, "div_events": div_events, "div_by_id": div_by_id,
        "div_ps_mat": div_ps_mat, "fills_df": fills_df, "nav_df": nav_df, "tw_df": tw_df,
        "fy27_w": fy27_w, "sector_hedge_windows": sector_hedge_windows, "lots_df": lots_df,
        "pb_df": pb_df, "day_yr": day_yr, "day_mo": day_mo, "day_qnum": day_qnum, "day_q": day_q, "day_m": day_m,
    }


def reconcile_capital_alpha(d, agg="mean", fx_shift=0.0, denom="prev_deployed"):
    """Bottom-up 1.0x AUD capital-trading alpha across CDIs, daily RBA FX, local fills, and takeovers."""
    T, N = d["T"], d["N"]
    px_aud = np.zeros((T, N), dtype=float)
    for i, c in enumerate(d["home_ccys"]):
        fv = d["fx_to_aud"][c] * (1.0 + fx_shift if c != "AUD" else 1.0)
        px_aud[:, i] = d["px_home"][:, i] / d["cdi_ratios"][i] * fv

    mv = np.sum(d["shares"] * px_aud, axis=1)
    fills_df = d["fills_df"]
    t_f = fills_df["trade_date"].map(d["date_to_t"]).to_numpy(dtype=int)
    i_f = fills_df["asx_code"].map(d["code_to_i"]).to_numpy(dtype=int)
    sh_f = fills_df["shares"].to_numpy(dtype=float) * np.where(fills_df["side"] == "BUY", 1.0, -1.0)
    fx_f = np.array([d["fx_to_aud"][c][t] * (1.0 + fx_shift if c != "AUD" else 1.0)
                     for c, t in zip(fills_df["exec_ccy"].tolist(), t_f)], dtype=float)
    exec_aud = fills_df["exec_price_local"].to_numpy(dtype=float) / d["cdi_ratios"][i_f] * fx_f
    fill_cash = np.bincount(t_f, weights=sh_f * exec_aud + np.abs(sh_f) * exec_aud * (NET_BROKERAGE_BPS / 10000.0), minlength=T)

    cap_pnl = np.zeros(T, dtype=float)
    cap_pnl[1:] = (mv[1:] - mv[:-1]) - fill_cash[1:] + d["daily_ca_cash_aud"][1:]

    d0 = np.sum(np.abs(d["shares"][:-1]) * px_aud[:-1], axis=1) / 2.0
    d1 = np.sum(np.abs(d["shares"][1:]) * px_aud[1:], axis=1) / 2.0
    dep = np.maximum(d0 if denom == "prev_deployed" else (0.5 * (d0 + d1) if denom == "avg_deployed" else d1), 1.0)

    r_daily = cap_pnl[1:] / dep
    day_q = d["day_q"][1:]
    q_rets = np.array([
        float(np.sum(r_daily[day_q == qi]) * 10000.0) if agg != "geom_daily"
        else float((np.prod(1.0 + r_daily[day_q == qi]) - 1.0) * 10000.0)
        for qi in range(20)
    ])
    if agg in ("mean", "geom_daily"):
        alpha_q = float(np.mean(q_rets))
    elif agg == "daily_scaled":
        alpha_q = float(np.mean(r_daily) * QTR_TRADING_DAYS * 10000.0)
    elif agg == "cap_weighted":
        qw = np.array([float(np.mean(dep[day_q == qi])) for qi in range(20)])
        alpha_q = float(np.sum(qw * q_rets) / np.sum(qw))
    elif agg == "equal_day_wt":
        qn = np.array([float(np.sum(day_q == qi)) for qi in range(20)])
        alpha_q = float(np.sum(qn * q_rets) / np.sum(qn))
    elif agg == "recency_mild":
        wt = np.linspace(0.94, 1.06, 20)
        alpha_q = float(np.sum(wt * q_rets) / np.sum(wt))
    elif agg == "recency_down":
        wt = np.linspace(1.06, 0.94, 20)
        alpha_q = float(np.sum(wt * q_rets) / np.sum(wt))
    else:
        alpha_q = float(np.mean(q_rets))
    return {
        "alpha_q_bps": alpha_q,
        "pnl_5yr_m": float(alpha_q * 20.0 * MANDATE_BASE_CAPITAL_M / 10000.0),
        "mean_dep_m": float(np.mean(dep) / 1e6),
        "px_aud": px_aud,
        "cap_pnl": cap_pnl,
    }


def compute_franking_carry_aud(d):
    """Pure-AUD statutory s.160APHO FIFO & prime-broker lender-domicile net dividend/franking carry."""
    by_yq = {(yr, qn): 0.0 for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}
    ev_cnt = {(yr, qn): set() for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}
    for _, row in d["lots_df"].iterrows():
        dv = d["div_by_id"][row["div_id"]]
        ex_d = dt.date.fromisoformat(row["ex_date"])
        acq_d = dt.date.fromisoformat(row["acq_date"])
        disp_s = str(row["disp_date"]).strip()
        disp_d = dt.date.fromisoformat(disp_s) if disp_s else None
        clear_d = ato_primary_clear_days(acq_d, ex_d, disp_d, AS_OF_EVAL_DATE, d["sector_hedge_windows"][dv["gics_sector"]])
        cash = float(row["shares"]) * float(dv["cash_div_ps_aud"])
        fk = cash * float(dv["franking_pct"]) * FRANKING_GROSSUP if clear_d >= ATO_CLEAR_DAYS else 0.0
        by_yq[(ex_d.year, (ex_d.month - 1) // 3 + 1)] += (cash + fk) / 1e6
        ev_cnt[(ex_d.year, (ex_d.month - 1) // 3 + 1)].add(row["div_id"])

    exdate_short_mfg = np.zeros(d["T"], dtype=float)
    pb_ex = d["pb_df"][d["pb_df"]["borrow_event_type"] == "EX_DIV_ALLOC"]
    for _, row in pb_ex.iterrows():
        dv = d["div_by_id"][row["div_id"]]
        ex_d = dt.date.fromisoformat(dv["ex_date"])
        sh = int(row["shares_borrowed"])
        cash = -float(sh) * float(dv["cash_div_ps_aud"])
        mfg = cash * float(dv["franking_pct"]) * FRANKING_GROSSUP if row["lender_domicile"] == "AU_RESIDENT_SUPER" else 0.0
        if row["lender_domicile"] == "AU_RESIDENT_SUPER":
            exdate_short_mfg[d["date_to_t"][dv["ex_date"]]] += abs(mfg)
        by_yq[(ex_d.year, (ex_d.month - 1) // 3 + 1)] += (cash + mfg) / 1e6
        ev_cnt[(ex_d.year, (ex_d.month - 1) // 3 + 1)].add(row["div_id"])

    def agg_mode(name):
        out = {}
        for qn, qk in enumerate(QUARTERS_2027, start=1):
            vals = np.array([by_yq[(yr, qn)] for yr in range(2022, 2027)], dtype=float)
            if name == "mean":
                out[qk] = float(np.mean(vals))
            elif name == "median":
                out[qk] = float(np.median(vals))
            elif name == "trim20":
                out[qk] = float(np.mean(np.sort(vals)[1:-1]))
            elif name == "winsor10":
                lo, hi = np.percentile(vals, [10, 90])
                out[qk] = float(np.mean(np.clip(vals, lo, hi)))
            elif name == "recency_up":
                wt = np.linspace(0.90, 1.10, 5)
                out[qk] = float(np.sum(wt * vals) / np.sum(wt))
            elif name == "recency_dn":
                wt = np.linspace(1.10, 0.90, 5)
                out[qk] = float(np.sum(wt * vals) / np.sum(wt))
            elif name == "ewma_85":
                wt = 0.85 ** np.arange(4, -1, -1)
                out[qk] = float(np.sum(wt * vals) / np.sum(wt))
            elif name == "ewma_90":
                wt = 0.90 ** np.arange(4, -1, -1)
                out[qk] = float(np.sum(wt * vals) / np.sum(wt))
            elif name == "event_wt":
                wt = np.array([max(len(ev_cnt[(yr, qn)]), 1) for yr in range(2022, 2027)], dtype=float)
                out[qk] = float(np.sum(wt * vals) / np.sum(wt))
            elif name == "day_wt":
                wt = np.array([max(int(np.sum((d["day_yr"] == yr) & (d["day_qnum"] == qn))), 1) for yr in range(2022, 2027)], dtype=float)
                out[qk] = float(np.sum(wt * vals) / np.sum(wt))
            elif name == "huber":
                med = float(np.median(vals))
                mad = max(float(np.median(np.abs(vals - med))), 1e-4)
                out[qk] = float(np.mean(np.clip(vals, med - 1.35 * mad, med + 1.35 * mad)))
            elif name == "midhinge":
                q25, q75 = np.percentile(vals, [25, 75])
                out[qk] = float(0.5 * (q25 + q75))
            else:
                out[qk] = float(np.mean(vals))
        return out

    return agg_mode, exdate_short_mfg


def compute_target_vol(d, px_aud, price_basis="local_home", method="replay_sd"):
    """FY2027 target-portfolio 63-session active volatility over split-adjusted 5-year ASX stock returns."""
    px = d["px_home"] if price_basis == "local_home" else px_aud
    sp, dv = d["split_mult"], d["div_ps_mat"]
    T, N = d["T"], d["N"]
    R = np.zeros((T - 1, N), dtype=float)
    seasoned = [i for i in range(N) if d["active_mask"][0, i] and d["active_mask"][T - 1, i]]
    for i in seasoned:
        num = px[1:, i] * sp[1:, i]
        if method == "total_ret_sd":
            num = num + (dv[1:, i] if price_basis == "aud" else dv[1:, i] * d["cdi_ratios"][i] / d["fx_to_aud"][d["home_ccys"][i]][1:])
        rat = num / np.maximum(px[:-1, i], 1e-6)
        R[:, i] = np.log(np.maximum(rat, 1e-6)) if method == "log_replay_sd" else (rat - 1.0)

    R_s = R[:, seasoned]
    cov_mat = None
    if method == "sample_cov":
        cov_mat = np.cov(R_s, rowvar=False, ddof=1)
    elif method == "ledoit_wolf":
        cov_mat = LedoitWolf().fit(R_s).covariance_
    elif method == "factor_model":
        X_fac = np.column_stack([d["asx200_ret"][1:]] + [
            np.mean(R[:, [i for i in seasoned if d["stock_sec_idx"][i] == s_i]], axis=1)
            for s_i in range(len(d["sec_names"]))
        ])
        B = np.linalg.lstsq(X_fac, R_s, rcond=None)[0]
        resid = R_s - X_fac @ B
        cov_mat = B.T @ np.cov(X_fac, rowvar=False, ddof=1) @ B + np.diag(np.var(resid, axis=0, ddof=1))

    out = {}
    day_yr = d["day_yr"][1:]
    for qk in QUARTERS_2027:
        w_q = d["fy27_w"][qk]
        r_p = R @ w_q
        if method in ("replay_sd", "log_replay_sd", "total_ret_sd"):
            v = float(np.std(r_p, ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        elif method == "mle_sd":
            v = float(np.std(r_p, ddof=0) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        elif method == "zero_rms":
            v = float(math.sqrt(float(np.mean(r_p ** 2))) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        elif method in ("sample_cov", "ledoit_wolf", "factor_model"):
            w_s = w_q[seasoned]
            v = float(math.sqrt(max(float(w_s @ cov_mat @ w_s), 1e-12) * QTR_TRADING_DAYS) * 10000.0)
        elif method == "yr_mean_sd":
            v = float(np.mean([np.std(r_p[day_yr == yr], ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0 for yr in range(2022, 2027)]))
        else:
            v = float(np.std(r_p, ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        out[qk] = v
    return out


def verify_monthly_nav_closure(d, g1, exdate_short_mfg):
    """Verify exact 60-month Fund Admin NAV comprehensive P&L tie-out (< AUD 0.01)."""
    T = d["T"]
    exdate_div = np.zeros(T, dtype=float)
    for dv in d["div_events"]:
        t_ex = d["date_to_t"][dv["ex_date"]]
        s_i = d["code_to_i"][dv["asx_code"]]
        sh_prev = int(d["shares"][t_ex - 1, s_i])
        if sh_prev != 0:
            exdate_div[t_ex] += float(sh_prev) * float(dv["cash_div_ps_aud"])

    sn = np.sum(np.maximum(-d["shares"], 0) * g1["px_aud"], axis=1)
    reb = np.zeros(T); reb[1:] = np.round(sn[:-1] * np.maximum(d["rba_cash"][1:] - SHORT_REBATE_SPREAD_PCT, 0.0) / 100.0 / 252.0, 2)
    sl = np.zeros(T); sl[1:] = np.round(sn[:-1] * (STOCK_LOAN_FEE_ANN_BPS / 10000.0) / 252.0, 2)
    fee = np.zeros(T); fee[1:] = np.round(MANDATE_BASE_CAPITAL_M * 1e6 * (FIXED_MGMT_FEE_QTR_BPS / QTR_TRADING_DAYS / 10000.0), 2)

    q_pre, q_open, max_err = 0.0, 0.0, 0.0
    for mi, mrow in d["nav_df"].iterrows():
        idxs = np.where(d["day_m"] == mi)[0]
        mo = int(mrow["year_month"][5:7])
        if mo in (1, 4, 7, 10):
            q_pre = 0.0
            q_open = float(mrow["opening_nav_aud"])
        pre = float(np.sum(g1["cap_pnl"][idxs] + exdate_div[idxs] + reb[idxs] - sl[idxs] - exdate_short_mfg[idxs] - fee[idxs]))
        q_pre += pre
        pf = round(PERF_FEE_RATE * max(0.0, q_pre - q_open * (HURDLE_QTR_BPS / 10000.0)), 2) if mo in (3, 6, 9, 12) else 0.0
        calc = round(pre - pf, 2)
        max_err = max(max_err, abs(calc - float(mrow["total_comprehensive_pnl_aud"])))
    return max_err


def quarterly_net_return(alpha_bps, f_aud_m, dep_m, vol_bps):
    f_bps = (f_aud_m / max(dep_m, 1.0)) * 10000.0
    mult = min(MAX_GROSS_EXPOSURE, VOL_TARGET_QTR_BPS / max(vol_bps, 1e-6))
    return float(mult * (alpha_bps + f_bps) - FIXED_MGMT_FEE_QTR_BPS)


def main():
    ap = argparse.ArgumentParser(description="Bennelong ASX Market-Neutral Fund FY2027 Forecast")
    ap.add_argument("--data-dir", default=None, help="Directory holding the archived operational pack")
    ap.add_argument("--out-csv", default="fy2027_quarterly_net_return_forecast.csv", help="Output forecast CSV path")
    args = ap.parse_args()

    data_dir = args.data_dir
    if data_dir is None:
        data_dir = "target" if os.path.isdir("target") else "."

    d = load_archive(data_dir)
    g1 = reconcile_capital_alpha(d, "mean", 0.0, "prev_deployed")
    s2_agg, exdate_short_mfg = compute_franking_carry_aud(d)
    g2 = s2_agg("mean")
    g3 = compute_target_vol(d, g1["px_aud"], "local_home", "replay_sd")
    nav_err = verify_monthly_nav_closure(d, g1, exdate_short_mfg)

    # Sensitivity ranges across standard conventions
    s1_vars = [
        g1,
        reconcile_capital_alpha(d, "geom_daily", 0.0, "prev_deployed"),
        reconcile_capital_alpha(d, "daily_scaled", 0.0, "prev_deployed"),
        reconcile_capital_alpha(d, "cap_weighted", 0.0, "prev_deployed"),
        reconcile_capital_alpha(d, "equal_day_wt", 0.0, "prev_deployed"),
        reconcile_capital_alpha(d, "mean", 0.0, "avg_deployed"),
        reconcile_capital_alpha(d, "mean", 0.0, "end_deployed"),
        reconcile_capital_alpha(d, "mean", +0.001, "prev_deployed"),
        reconcile_capital_alpha(d, "mean", -0.001, "prev_deployed"),
        reconcile_capital_alpha(d, "recency_mild", 0.0, "prev_deployed"),
        reconcile_capital_alpha(d, "recency_down", 0.0, "prev_deployed"),
        reconcile_capital_alpha(d, "daily_scaled", 0.0, "avg_deployed"),
    ]
    s2_vars = [s2_agg(m) for m in (
        "mean", "median", "trim20", "winsor10", "recency_up", "recency_dn",
        "ewma_85", "ewma_90", "event_wt", "day_wt", "huber", "midhinge",
    )]
    s3_vars = [
        g3,
        compute_target_vol(d, g1["px_aud"], "aud", "replay_sd"),
        compute_target_vol(d, g1["px_aud"], "local_home", "sample_cov"),
        compute_target_vol(d, g1["px_aud"], "aud", "sample_cov"),
        compute_target_vol(d, g1["px_aud"], "local_home", "ledoit_wolf"),
        compute_target_vol(d, g1["px_aud"], "aud", "ledoit_wolf"),
        compute_target_vol(d, g1["px_aud"], "local_home", "factor_model"),
        compute_target_vol(d, g1["px_aud"], "local_home", "mle_sd"),
        compute_target_vol(d, g1["px_aud"], "local_home", "zero_rms"),
        compute_target_vol(d, g1["px_aud"], "local_home", "log_replay_sd"),
        compute_target_vol(d, g1["px_aud"], "local_home", "yr_mean_sd"),
        compute_target_vol(d, g1["px_aud"], "aud", "total_ret_sd"),
    ]

    fam = {qk: [] for qk in QUARTERS_2027}
    comp_fam = []
    for v1, v2, v3 in itertools.product(s1_vars, s2_vars, s3_vars):
        p = 1.0
        for qk in QUARTERS_2027:
            rq = quarterly_net_return(v1["alpha_q_bps"], v2[qk], v1["mean_dep_m"], v3[qk])
            fam[qk].append(rq)
            p *= (1.0 + rq / 10000.0)
        comp_fam.append((p - 1.0) * 10000.0)

    fieldnames = [
        "period", "projected_net_return_bps", "projected_net_return_pct",
        "uncertainty_low_bps", "uncertainty_high_bps", "hurdle_bps",
        "margin_vs_hurdle_bps", "hurdle_status", "reconciled_1x_capital_alpha_bps",
        "mean_deployed_1x_capital_aud_m", "net_franking_carry_aud_m",
        "net_franking_carry_1x_bps", "target_portfolio_vol_1x_bps",
        "gross_exposure_multiple", "fixed_mgmt_fee_bps",
    ]
    rows = []
    prod = 1.0
    clearing = []
    for qk in QUARTERS_2027:
        r_bps = round(quarterly_net_return(g1["alpha_q_bps"], g2[qk], g1["mean_dep_m"], g3[qk]), 2)
        prod *= (1.0 + quarterly_net_return(g1["alpha_q_bps"], g2[qk], g1["mean_dep_m"], g3[qk]) / 10000.0)
        f_bps = (g2[qk] / g1["mean_dep_m"]) * 10000.0
        mult = min(MAX_GROSS_EXPOSURE, VOL_TARGET_QTR_BPS / g3[qk])
        st = "CLEAR" if r_bps >= HURDLE_QTR_BPS else "FAIL"
        if st == "CLEAR":
            clearing.append(qk)
        rows.append({
            "period": qk,
            "projected_net_return_bps": f"{r_bps:.2f}",
            "projected_net_return_pct": f"{r_bps / 100.0:.4f}",
            "uncertainty_low_bps": f"{min(fam[qk]):.2f}",
            "uncertainty_high_bps": f"{max(fam[qk]):.2f}",
            "hurdle_bps": f"{HURDLE_QTR_BPS:.2f}",
            "margin_vs_hurdle_bps": f"{r_bps - HURDLE_QTR_BPS:.2f}",
            "hurdle_status": st,
            "reconciled_1x_capital_alpha_bps": f"{g1['alpha_q_bps']:.2f}",
            "mean_deployed_1x_capital_aud_m": f"{g1['mean_dep_m']:.2f}",
            "net_franking_carry_aud_m": f"{g2[qk]:.4f}",
            "net_franking_carry_1x_bps": f"{f_bps:.2f}",
            "target_portfolio_vol_1x_bps": f"{g3[qk]:.2f}",
            "gross_exposure_multiple": f"{mult:.4f}",
            "fixed_mgmt_fee_bps": f"{FIXED_MGMT_FEE_QTR_BPS:.2f}",
        })
    comp_bps = round((prod - 1.0) * 10000.0, 2)
    rows.append({
        "period": "FY2027_COMPOUNDED",
        "projected_net_return_bps": f"{comp_bps:.2f}",
        "projected_net_return_pct": f"{comp_bps / 100.0:.4f}",
        "uncertainty_low_bps": f"{min(comp_fam):.2f}",
        "uncertainty_high_bps": f"{max(comp_fam):.2f}",
        "hurdle_bps": "",
        "margin_vs_hurdle_bps": "",
        "hurdle_status": "SOLE_CLEAR_Q2_2027" if clearing == ["Q2_2027"] else "_".join(clearing),
        "reconciled_1x_capital_alpha_bps": f"{g1['alpha_q_bps']:.2f}",
        "mean_deployed_1x_capital_aud_m": f"{g1['mean_dep_m']:.2f}",
        "net_franking_carry_aud_m": f"{sum(g2[q] for q in QUARTERS_2027):.4f}",
        "net_franking_carry_1x_bps": f"{sum((g2[q] / g1['mean_dep_m']) * 10000.0 for q in QUARTERS_2027):.2f}",
        "target_portfolio_vol_1x_bps": "",
        "gross_exposure_multiple": "",
        "fixed_mgmt_fee_bps": f"{FIXED_MGMT_FEE_QTR_BPS * 4.0:.2f}",
    })

    with open(args.out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)

    print(f"Bennelong ASX Market-Neutral Fund - FY2027 Forecast (60-month NAV closure max err: AUD {nav_err:.6f})")
    print(f"Reconciled 1.0x Capital Alpha: {g1['alpha_q_bps']:.2f} bps/qtr (5-yr 1.0x P&L: AUD {g1['pnl_5yr_m']:.2f}M; Mean Deployed 1.0x Capital: AUD {g1['mean_dep_m']:.2f}M)")
    for r in rows[:4]:
        print(f"  {r['period']}: {r['projected_net_return_bps']} bps [{r['uncertainty_low_bps']}..{r['uncertainty_high_bps']}] | {r['hurdle_status']} | Carry={r['net_franking_carry_aud_m']}M | Vol={r['target_portfolio_vol_1x_bps']} bps | Mult={r['gross_exposure_multiple']}x")
    print(f"  FY2027 Compounded: +{comp_bps:.2f} bps (+{comp_bps / 100.0:.2f}%) | Clearing quarters: {clearing}")


if __name__ == "__main__":
    main()
'''
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(script)
    os.chmod(path, 0o755)


def _build_excel_workbook(path, res, figs):
    """3. bennelong_fy2027_strategy_forecast.xlsx: 8 domain-native formula-driven sheets + native charts."""
    wb = openpyxl.Workbook()
    # Clean styling palette (institutional navy / slate / pale ice)
    navy_fill = PatternFill("solid", fgColor="1B365D")
    sub_fill = PatternFill("solid", fgColor="D9E2EC")
    ice_fill = PatternFill("solid", fgColor="F4F7FA")
    pass_fill = PatternFill("solid", fgColor="E6F4EA")
    fail_fill = PatternFill("solid", fgColor="FCE8E6")
    accent_fill = PatternFill("solid", fgColor="EBF2F7")

    f_title = Font(name="Calibri", size=14, bold=True, color="1B365D")
    f_sub = Font(name="Calibri", size=10, italic=True, color="4A5568")
    f_sec = Font(name="Calibri", size=11, bold=True, color="1B365D")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_bold = Font(name="Calibri", size=10, bold=True, color="1A202C")
    f_body = Font(name="Calibri", size=10, color="1A202C")
    f_pass = Font(name="Calibri", size=10, bold=True, color="137333")
    f_fail = Font(name="Calibri", size=10, bold=True, color="C5221F")

    thin = Side(border_style="thin", color="CBD5E0")
    med_bot = Side(border_style="medium", color="1B365D")
    bdr_cell = Border(left=thin, right=thin, top=thin, bottom=thin)
    bdr_hdr = Border(left=thin, right=thin, top=thin, bottom=med_bot)
    bdr_tot = Border(top=thin, bottom=med_bot, left=thin, right=thin)

    al_l = Alignment(horizontal="left", vertical="center", wrap_text=True)
    al_r = Alignment(horizontal="right", vertical="center")
    al_c = Alignment(horizontal="center", vertical="center", wrap_text=True)

    def setup_sheet(ws, title, subtitle, widths, freeze="A5", fit_h=1):
        ws.views.sheetView[0].showGridLines = True
        ws.freeze_panes = freeze
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = fit_h
        ws["A1"] = title
        ws["A1"].font = f_title
        ws["A2"] = subtitle
        ws["A2"].font = f_sub
        ws.row_dimensions[1].height = 24
        ws.row_dimensions[2].height = 18
        for col_i, w_val in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(col_i)].width = w_val

    def style_header_row(ws, row_idx, headers):
        ws.row_dimensions[row_idx].height = 26
        for c_i, h in enumerate(headers, start=1):
            cell = ws.cell(row=row_idx, column=c_i, value=h)
            cell.font = f_hdr
            cell.fill = navy_fill
            cell.alignment = al_c
            cell.border = bdr_hdr

    s1 = res["step1"]
    s2 = res["step2"]
    s3 = res["step3"]
    cb = res["combine"]
    cc = figs["contractual_constants"]

    # ---------------- SHEET 0: 00_Executive_Summary ----------------
    ws0 = wb.active
    ws0.title = "00_Executive_Summary"
    setup_sheet(
        ws0,
        "Bennelong ASX Market-Neutral Fund - FY2027 Strategy Forecast & Hurdle Assessment",
        "As of 31 December 2026 | Single-Fund Mandate (AUD 250.0M Base Capital) | Prepared in AUD & bps/quarter",
        [24, 24, 16, 18, 22, 16, 16, 22],
        freeze="A6",
        fit_h=1,
    )
    ws0.merge_cells("A4:H4")
    ws0["A4"] = (
        "Recommendation: Project Q2_2027 as the sole FY2027 quarter in which Bennelong ASX Market-Neutral Fund "
        "clears its contractual +195.0 bps/quarter performance-fee hurdle, rather than clearing Q1_2027, Q3_2027, or Q4_2027."
    )
    ws0["A4"].font = Font(name="Calibri", size=11, bold=True, color="1B365D")
    ws0["A4"].fill = accent_fill
    ws0["A4"].alignment = al_l
    ws0.row_dimensions[4].height = 30

    style_header_row(ws0, 6, [
        "FY2027 Quarter", "Reconciled 1.0x Alpha (bps)", "Net Franking Carry (AUD M)",
        "Net Carry (1.0x bps)", "Target Active Vol (bps)", "Exposure Multiple",
        "Projected Net Return (bps)", "Hurdle Status (>=195)",
    ])
    for idx, qk in enumerate(analysis.QUARTERS_2027, start=7):
        r_ref = idx - 1  # matches row 6..9 on 05_FY2027_Forecast_Path!
        ws0.row_dimensions[idx].height = 20
        vals = [
            (qk, "@", al_c, f_bold),
            (f"='05_FY2027_Forecast_Path'!B{r_ref}", "0.00", al_r, f_body),
            (f"='05_FY2027_Forecast_Path'!C{r_ref}", "0.0000", al_r, f_body),
            (f"='05_FY2027_Forecast_Path'!D{r_ref}", "0.00", al_r, f_body),
            (f"='05_FY2027_Forecast_Path'!E{r_ref}", "0.00", al_r, f_body),
            (f"='05_FY2027_Forecast_Path'!F{r_ref}", "0.0000\"x\"", al_r, f_body),
            (f"='05_FY2027_Forecast_Path'!H{r_ref}", "+0.00;-0.00;0.00", al_r, f_bold),
            (f"='05_FY2027_Forecast_Path'!J{r_ref}", "@", al_c, f_pass if qk == "Q2_2027" else f_fail),
        ]
        for ci, (val, nf, al, fn) in enumerate(vals, start=1):
            c = ws0.cell(row=idx, column=ci, value=val)
            c.number_format = nf
            c.alignment = al
            c.font = fn
            c.border = bdr_cell
            if ci == 8:
                c.fill = pass_fill if qk == "Q2_2027" else fail_fill
            elif idx % 2 == 0:
                c.fill = ice_fill

    # Row 11: Compounded FY2027 summary
    ws0.row_dimensions[11].height = 22
    c_row = [
        ("FY2027 Compounded", "@", al_c, f_bold),
        (f"='02_Capital_Reconciliation'!B6", "0.00", al_r, f_bold),
        ("=SUM(C7:C10)", "0.0000", al_r, f_bold),
        ("=SUM(D7:D10)", "0.00", al_r, f_bold),
        ("", "@", al_c, f_body),
        ("", "@", al_c, f_body),
        ("='05_FY2027_Forecast_Path'!H10", "+0.00;-0.00;0.00", al_r, f_bold),
        ("='05_FY2027_Forecast_Path'!J10", "@", al_c, f_pass),
    ]
    for ci, (val, nf, al, fn) in enumerate(c_row, start=1):
        c = ws0.cell(row=11, column=ci, value=val)
        c.number_format = nf
        c.alignment = al
        c.font = fn
        c.fill = sub_fill
        c.border = bdr_tot

    # Key Pillar Metrics summary table (rows 13-20)
    ws0["A13"] = "Key Analytical Pillars & Verification Summary"
    ws0["A13"].font = f_sec
    style_header_row(ws0, 14, ["Analytical Pillar", "Primary Metric", "Golden Value", "Sensitivity Band", "Audit Verification", "", "", "Status"])
    ws0.merge_cells("E14:G14")
    pillars = [
        ("Capital Reconciliation", "1.0x Capital Alpha (bps/qtr)", "='02_Capital_Reconciliation'!B6", f"{figs['step1']['band_alpha_q_bps'][0]:.2f} to {figs['step1']['band_alpha_q_bps'][1]:.2f}", "60-month Fund Admin NAV tie-out <= AUD 0.01 (cent-rounded daily accruals)", "VERIFIED"),
        ("Capital Reconciliation", "5-Yr Mean Deployed 1.0x Cap (AUD M)", "='02_Capital_Reconciliation'!B8", f"{figs['step1']['band_mean_dep_aud_m'][0]:.2f} to {figs['step1']['band_mean_dep_aud_m'][1]:.2f}", "Daily average of sum(|AUD MV|) / 2 across 1,263 sessions", "VERIFIED"),
        ("Franking & Dividend Carry", "Q1 Seasonal Carry (AUD M/qtr)", "='03_Franking_Carry_Audit'!H6", f"{figs['step2']['band_q1_aud_m'][0]:.4f} to {figs['step2']['band_q1_aud_m'][1]:.4f}", "Independent fill FIFO replay diff = AUD 0.000000M", "VERIFIED"),
        ("Franking & Dividend Carry", "Q3 Seasonal Carry (AUD M/qtr)", "='03_Franking_Carry_Audit'!H8", f"{figs['step2']['band_q3_aud_m'][0]:.4f} to {figs['step2']['band_q3_aud_m'][1]:.4f}", "92 sector hedge windows; 7.29% long 45-day pass", "VERIFIED"),
        ("Target Portfolio Risk", "Q1 Active Volatility (bps/qtr)", "='04_Target_Portfolio_Risk'!C6", f"{figs['step3']['band_q1_bps'][0]:.2f} to {figs['step3']['band_q1_bps'][1]:.2f}", "AUD price & total-return replay agree <= 6.30 bps", "VERIFIED"),
        ("Target Portfolio Risk", "Q3 Active Volatility (bps/qtr)", "='04_Target_Portfolio_Risk'!C8", f"{figs['step3']['band_q3_bps'][0]:.2f} to {figs['step3']['band_q3_bps'][1]:.2f}", "23/25 portfolio-risk estimators hold Q2_2027 clear", "VERIFIED"),
    ]
    for r_off, (p0, p1, p2, p3, p4, p5) in enumerate(pillars, start=15):
        ws0.row_dimensions[r_off].height = 24
        ws0.merge_cells(f"E{r_off}:G{r_off}")
        cells_spec = [(1, p0), (2, p1), (3, p2), (4, p3), (5, p4), (8, p5)]
        for ci_b in range(1, 9):
            ws0.cell(row=r_off, column=ci_b).border = bdr_cell
        for ci, val in cells_spec:
            c = ws0.cell(row=r_off, column=ci, value=val)
            c.border = bdr_cell
            c.font = f_pass if ci == 8 else (f_bold if ci == 3 else f_body)
            c.alignment = al_c if ci in (4, 8) else (al_r if ci == 3 else al_l)
            if ci == 3:
                c.number_format = "0.0000" if "AUD M/qtr" in p1 else "0.00"
            if ci == 8:
                c.fill = pass_fill

    # Native BarChart on 00_Executive_Summary (rows 22-37)
    ch0 = BarChart()
    ch0.type = "col"
    ch0.title = "FY2027 Projected Quarterly Net Return (bps/qtr) vs +195.0 bps Hurdle"
    ch0.y_axis.title = "bps / quarter"
    ch0.x_axis.title = "FY2027 Quarter"
    ch0.style = 10
    data_ref = Reference(ws0, min_col=7, min_row=6, max_row=10)
    cats_ref = Reference(ws0, min_col=1, min_row=7, max_row=10)
    ch0.add_data(data_ref, titles_from_data=True)
    ch0.set_categories(cats_ref)
    ch0.legend = None
    ch0.width = 18
    ch0.height = 9.0
    ws0.add_chart(ch0, "A22")

    # ---------------- SHEET 1: 01_Contractual_Inputs ----------------
    ws1 = wb.create_sheet("01_Contractual_Inputs")
    setup_sheet(
        ws1,
        "Contractual Mandate Terms & Statutory Tax / Financing Parameters",
        "Pinned across BSE-IMA-2026-04, MQP-BSE-2026-09, LFS-OPS-2026-118, and IC-MIN-2026-12-31",
        [36, 16, 18, 54],
        freeze="A5",
        fit_h=1,
    )
    style_header_row(ws1, 5, ["Parameter", "Value", "Units", "Governing Document Source"])
    inp_rows = [
        ("Contractual Base Capital", cc["base_capital_aud_m"], "AUD M", "ima_fee_addendum_2026.pdf Sec 1"),
        ("Quarterly Volatility Target", cc["vol_target_qtr_bps"], "bps/qtr", "ima_fee_addendum_2026.pdf Sec 2 (8.00% p.a.)"),
        ("Maximum Gross Exposure Multiple", cc["max_gross_leverage"], "x", "ima_fee_addendum_2026.pdf Sec 2"),
        ("Fixed Management Fee", cc["fixed_mgmt_fee_qtr_bps"], "bps/qtr", "ima_fee_addendum_2026.pdf Sec 2 (1.50% p.a.)"),
        ("Quarterly Performance-Fee Hurdle", cc["hurdle_qtr_bps"], "bps/qtr", "ima_fee_addendum_2026.pdf Sec 2 (inclusive >=)"),
        ("Historical Performance-Fee Rate", cc["perf_fee_rate_pct"] / 100.0, "ratio", "ima_fee_addendum_2026.pdf Sec 2 (20% over hurdle)"),
        ("Trading Sessions per Quarter", cc["qtr_trading_days"], "sessions", "ima_fee_addendum_2026.pdf Sec 1-2"),
        ("ATO 45-Day Clear At-Risk Threshold", cc["ato_clear_days"], "calendar days", "fund_admin_accounting_operations_memo_2026.docx Sec 3"),
        ("Australian Corporate Tax Rate", cc["au_corp_tax_rate_pct"] / 100.0, "ratio", "fund_admin_accounting_operations_memo_2026.docx Sec 3"),
        ("Institutional Brokerage (ex-GST)", cc["brokerage_ex_gst_bps"], "bps", "fund_admin_accounting_operations_memo_2026.docx Sec 2"),
        ("Australian GST Rate", cc["gst_rate_pct"] / 100.0, "ratio", "fund_admin_accounting_operations_memo_2026.docx Sec 2"),
        ("RITC Recovery Rate on GST", cc["ritc_recovery_pct"] / 100.0, "ratio", "fund_admin_accounting_operations_memo_2026.docx Sec 2"),
        ("Effective Net Brokerage (formula)", "=B15*(1+B16*(1-B17))", "bps", "Derived: 4.20 * (1 + 0.10 * 0.25) = 4.305 bps"),
        ("GC Stock-Loan Fee Rate", cc["stock_loan_fee_ann_bps"], "bps/yr", "prime_broker_financing_agreement_2026.pdf Sec 1"),
        ("Short-Proceeds Rebate Spread", cc["short_rebate_spread_pct"], "% p.a.", "prime_broker_financing_agreement_2026.pdf Sec 1 (floored at 0%)"),
        ("Historical Quarters Evaluated", cc["history_quarters"], "quarters", "ima_fee_addendum_2026.pdf Sec 1 (2022-2026)"),
    ]
    for ri, (nm, val, un, src) in enumerate(inp_rows, start=6):
        ws1.row_dimensions[ri].height = 22
        for ci, v in enumerate((nm, val, un, src), start=1):
            c = ws1.cell(row=ri, column=ci, value=v)
            c.border = bdr_cell
            c.font = f_bold if ci == 2 else f_body
            c.alignment = al_r if ci == 2 else (al_c if ci == 3 else al_l)
            if ci == 2:
                c.number_format = "0.000" if nm.startswith("Effective") else ("0.00" if isinstance(v, float) else "0")

    # ---------------- SHEET 2: 02_Capital_Reconciliation ----------------
    ws2 = wb.create_sheet("02_Capital_Reconciliation")
    setup_sheet(
        ws2,
        "Historical 1.0x Capital Alpha Reconciliation & 60-Month Audited NAV Closure",
        "Bottom-up AUD holdings, 31 ASX CDIs + 8 NZX dual-listings, daily RBA FX, 27,775 fills (net 75% RITC GST), & 13 takeovers",
        [28, 16, 16, 15, 15, 15, 15, 15, 15, 16, 16, 14],
        freeze="A13",
        fit_h=0,
    )
    style_header_row(ws2, 5, ["Summary Metric", "Value", "Units", "Notes", "", "", "", "", "", "", "", ""])
    ws2.merge_cells("D5:L5")
    s1_sum = [
        ("Reconciled 1.0x Capital Alpha (20-Qtr Mean)", "=AVERAGE(N14:N33)", "bps/qtr", "5-year arithmetic mean of 20 quarterly 1.0x capital returns"),
        ("5-Year 1.0x-Equivalent Capital P&L", "=B6*'01_Contractual_Inputs'!B21*'01_Contractual_Inputs'!B6/10000", "AUD M", "Normalized to AUD 250.0M contractual Base Capital over 20 quarters"),
        ("5-Year Mean Deployed 1.0x Equity Capital", s1["mean_dep_m"], "AUD M", "Daily average of sum(|shares| * px_aud) / 2 across 1,263 sessions"),
        ("Top-Down Monthly NAV Bridge Dual Alpha", s1["topdown_dual_bps"], "bps/qtr", "Exact accounting dual inverting 20% quarterly perf fee (pf = 0.25*max(0, Q_comp - H))"),
        ("Max 60-Month NAV Tie-Out Error", "=MAX(L14:L73)", "AUD", "Closes all 60 audited monthly statements within AUD 0.01 rounding"),
    ]
    for ri, (m0, m1, m2, m3) in enumerate(s1_sum, start=6):
        ws2.row_dimensions[ri].height = 24
        ws2.merge_cells(f"D{ri}:L{ri}")
        for ci, v in enumerate((m0, m1, m2, m3), start=1):
            c = ws2.cell(row=ri, column=ci, value=v)
            c.border = bdr_cell
            c.font = f_bold if ci == 2 else f_body
            c.alignment = al_r if ci == 2 else (al_c if ci == 3 else al_l)
            if ci == 2:
                c.number_format = "0.000000" if "Error" in m0 else "0.00"

    # Quarterly 1.0x capital alpha schedule in cols M-N (rows 13-33)
    ws2.column_dimensions["M"].width = 14
    ws2.column_dimensions["N"].width = 18
    for ci, h in ((13, "Hist Quarter"), (14, "1.0x Cap Alpha (bps)")):
        c = ws2.cell(row=13, column=ci, value=h)
        c.font = f_hdr; c.fill = navy_fill; c.alignment = al_c; c.border = bdr_hdr
    q_idx_i = 0
    for yr in range(2022, 2027):
        for qn in range(1, 5):
            rr = 14 + q_idx_i
            c1 = ws2.cell(row=rr, column=13, value=f"{yr}-Q{qn}")
            c2 = ws2.cell(row=rr, column=14, value=round(s1["q_rets_bps"][q_idx_i], 4))
            c1.font = f_body; c1.alignment = al_c; c1.border = bdr_cell
            c2.font = f_body; c2.alignment = al_r; c2.border = bdr_cell; c2.number_format = "0.00"
            q_idx_i += 1

    # 60-Month Audited NAV Closure Ledger (rows 13-74)
    style_header_row(ws2, 13, [
        "Year-Month", "Opening NAV", "Capital P&L", "Cash Divs", "Short Rebate",
        "Stock Loan Fee", "Mfg Frank Debit", "Fixed Mgmt Fee", "Perf Fee (20%)",
        "Reconciled Comp P&L", "Shipped Comp P&L", "Tie-Out Diff",
    ])
    for idx, mr in enumerate(s1["monthly_recon"], start=14):
        ws2.row_dimensions[idx].height = 18
        rvals = [
            mr["year_month"], mr["opening_nav_aud"], mr["cap_pnl_aud"], mr["cash_div_aud"],
            mr["short_rebate_aud"], mr["stock_loan_fee_aud"], mr["short_mfg_frank_aud"],
            mr["mgmt_fee_aud"], mr["perf_fee_aud"],
            f"=ROUND(C{idx}+D{idx}+E{idx}-F{idx}-G{idx}-H{idx}-I{idx},2)",
            mr["shipped_comp_pnl_aud"],
            f"=ABS(J{idx}-K{idx})",
        ]
        for ci, v in enumerate(rvals, start=1):
            c = ws2.cell(row=idx, column=ci, value=v)
            c.font = f_body
            c.border = bdr_cell
            c.alignment = al_c if ci == 1 else al_r
            if ci > 1:
                c.number_format = "#,##0.00" if ci < 12 else "0.0000"
            if idx % 2 == 1:
                c.fill = ice_fill

    # ---------------- SHEET 3: 03_Franking_Carry_Audit ----------------
    ws3 = wb.create_sheet("03_Franking_Carry_Audit")
    setup_sheet(
        ws3,
        "Seasonal Net Dividend & Franking Carry Audit (Pure AUD M/Quarter)",
        "Statutory ITAA 1997 s.207-145 / s.160APHO split-aware FIFO 45-clear-day replay (92 hedge windows) & AU_RESIDENT_SUPER domicile",
        [16, 16, 16, 16, 16, 16, 16, 18, 16],
        freeze="A6",
        fit_h=1,
    )
    style_header_row(ws3, 5, [
        "Calendar Quarter", "Long Cash Div (AUD M)", "Long Gross Frank (AUD M)",
        "Long ATO Elig Frank (AUD M)", "Short Cash Div (AUD M)",
        "Short Gross Frank (AUD M)", "Short Mfg Frank (AUD M)",
        "Net Carry (AUD M/qtr)", "Implied 1.0x (bps/qtr)",
    ])
    for idx, qk in enumerate(analysis.QUARTERS_2027, start=6):
        ws3.row_dimensions[idx].height = 20
        cmp = s2["components_q"][qk]
        rvals = [
            qk, cmp["long_cash_m"], cmp["long_gross_frank_m"], cmp["long_elig_frank_m"],
            cmp["short_cash_m"], cmp["short_gross_frank_m"], cmp["short_mfg_frank_m"],
            f"=B{idx}+D{idx}+E{idx}+G{idx}",
            f"=(H{idx}/'02_Capital_Reconciliation'!B8)*10000",
        ]
        for ci, v in enumerate(rvals, start=1):
            c = ws3.cell(row=idx, column=ci, value=v)
            c.border = bdr_cell
            c.font = f_bold if ci in (1, 8) else f_body
            c.alignment = al_c if ci == 1 else al_r
            if ci > 1:
                c.number_format = "0.00" if ci == 9 else "0.0000"
            if idx % 2 == 1:
                c.fill = ice_fill

    ws3.row_dimensions[10].height = 22
    tot3 = ["Full-Year Sum", "=SUM(B6:B9)", "=SUM(C6:C9)", "=SUM(D6:D9)", "=SUM(E6:E9)", "=SUM(F6:F9)", "=SUM(G6:G9)", "=SUM(H6:H9)", "=SUM(I6:I9)"]
    for ci, v in enumerate(tot3, start=1):
        c = ws3.cell(row=10, column=ci, value=v)
        c.font = f_bold; c.fill = sub_fill; c.border = bdr_tot
        c.alignment = al_c if ci == 1 else al_r
        if ci > 1:
            c.number_format = "0.00" if ci == 9 else "0.0000"

    # Year-by-year pure AUD quarterly carry matrix (rows 13-19)
    ws3["A12"] = "5-Year Historical Seasonal Net Carry Breakdown (Pure AUD M)"
    ws3["A12"].font = f_sec
    style_header_row(ws3, 13, ["Year", "Q1 (AUD M)", "Q2 (AUD M)", "Q3 (AUD M)", "Q4 (AUD M)", "Annual Sum (AUD M)"])
    for ri, yr in enumerate(range(2022, 2027), start=14):
        ws3.row_dimensions[ri].height = 20
        yv = [yr, s2["by_yq"][f"{yr}_Q1"], s2["by_yq"][f"{yr}_Q2"], s2["by_yq"][f"{yr}_Q3"], s2["by_yq"][f"{yr}_Q4"], f"=SUM(B{ri}:E{ri})"]
        for ci, v in enumerate(yv, start=1):
            c = ws3.cell(row=ri, column=ci, value=v)
            c.border = bdr_cell; c.font = f_body
            c.alignment = al_c if ci == 1 else al_r
            if ci > 1:
                c.number_format = "0.0000"
    ws3.row_dimensions[19].height = 22
    for ci, v in enumerate(["5-Yr Mean", "=AVERAGE(B14:B18)", "=AVERAGE(C14:C18)", "=AVERAGE(D14:D18)", "=AVERAGE(E14:E18)", "=AVERAGE(F14:F18)"], start=1):
        c = ws3.cell(row=19, column=ci, value=v)
        c.font = f_bold; c.fill = sub_fill; c.border = bdr_tot
        c.alignment = al_c if ci == 1 else al_r
        if ci > 1:
            c.number_format = "0.0000"

    # ---------------- SHEET 4: 04_Target_Portfolio_Risk ----------------
    ws4 = wb.create_sheet("04_Target_Portfolio_Risk")
    setup_sheet(
        ws4,
        "FY2027 Approved Target Portfolio Active Volatility & GICS Sector Tilt Profile",
        "Split-adjusted 5-year ASX equity return matrix (1,263 return sessions) across 374 approved FY2027 positions",
        [24, 15, 18, 18, 18, 18, 18, 18],
        freeze="A6",
        fit_h=1,
    )
    style_header_row(ws4, 5, [
        "FY2027 Quarter", "Active Names", "Local Replay Vol (bps)", "AUD Replay Vol (bps)",
        "AUD Total-Ret Vol (bps)", "Ledoit-Wolf Vol (bps)", "8-Sector Factor Vol (bps)",
        "Hist 22-26 Neutral Vol (bps)",
    ])
    v_map = dict(s3["variants"])
    for idx, qk in enumerate(analysis.QUARTERS_2027, start=6):
        ws4.row_dimensions[idx].height = 20
        rvals = [
            qk, s3["target_counts"][qk],
            s3["vol_q_bps"][qk], s3["vol_q_aud_bps"][qk],
            v_map["S3_v12_aud_total_ret"][qk], v_map["S3_v05_ledoit_wolf"][qk],
            v_map["S3_v07_factor_model"][qk], s3["shortcuts"]["hist_by_q"][qk],
        ]
        for ci, v in enumerate(rvals, start=1):
            c = ws4.cell(row=idx, column=ci, value=v)
            c.border = bdr_cell
            c.font = f_bold if ci in (1, 3) else f_body
            c.alignment = al_c if ci in (1, 2) else al_r
            if ci > 2:
                c.number_format = "0.00"
            if idx % 2 == 1:
                c.fill = ice_fill

    # GICS sector active net-weight tilts table (rows 12-22)
    ws4["A12"] = "Approved FY2027 Quarterly GICS Sector Net Active Weight Tilts (Sum = 0.00, Gross |w| = 2.00)"
    ws4["A12"].font = f_sec
    style_header_row(ws4, 13, ["GICS Sector", "Q1_2027 Net Tilt", "Q2_2027 Net Tilt", "Q3_2027 Net Tilt", "Q4_2027 Net Tilt"])
    sec_list = sorted(s3["target_sector_tilts"]["Q1_2027"].keys())
    for ri, sec_nm in enumerate(sec_list, start=14):
        ws4.row_dimensions[ri].height = 21
        row_t = [sec_nm] + [s3["target_sector_tilts"][qk][sec_nm] for qk in analysis.QUARTERS_2027]
        for ci, v in enumerate(row_t, start=1):
            c = ws4.cell(row=ri, column=ci, value=v)
            c.border = bdr_cell; c.font = f_body
            c.alignment = al_l if ci == 1 else al_r
            if ci > 1:
                c.number_format = "+0.0%;-0.0%;0.0%"
    ws4.row_dimensions[22].height = 22
    for ci, v in enumerate(["Net Portfolio Exposure", "=SUM(B14:B21)", "=SUM(C14:C21)", "=SUM(D14:D21)", "=SUM(E14:E21)"], start=1):
        c = ws4.cell(row=22, column=ci, value=v)
        c.font = f_bold; c.fill = sub_fill; c.border = bdr_tot
        c.alignment = al_l if ci == 1 else al_r
        if ci > 1:
            c.number_format = "0.00%"

    # Native BarChart comparing FY2027 Target Active Vol vs Historical 2022-2026 Neutral Vol
    ch4 = BarChart()
    ch4.type = "col"
    ch4.grouping = "clustered"
    ch4.title = "FY2027 Target Portfolio Active Vol vs Historical Sector-Neutral Vol (bps/qtr)"
    ch4.y_axis.title = "bps / quarter"
    ch4.style = 10
    ch4.add_data(Reference(ws4, min_col=3, min_row=5, max_row=9), titles_from_data=True)
    ch4.add_data(Reference(ws4, min_col=8, min_row=5, max_row=9), titles_from_data=True)
    ch4.set_categories(Reference(ws4, min_col=1, min_row=6, max_row=9))
    ch4.width = 18
    ch4.height = 9.0
    ws4.add_chart(ch4, "A24")

    # ---------------- SHEET 5: 05_FY2027_Forecast_Path ----------------
    ws5 = wb.create_sheet("05_FY2027_Forecast_Path")
    setup_sheet(
        ws5,
        "FY2027 Volatility-Targeted Quarterly Net Return Trajectory & Uncertainty Ranges",
        "Contractual formula: R_net_q = MIN(1.25, 400.0 / sigma_q) * (alpha_cap + F_q_1x) - 37.5 vs +195.0 bps hurdle",
        [20, 15, 16, 15, 15, 15, 14, 16, 15, 22, 15, 15],
        freeze="A6",
        fit_h=1,
    )
    style_header_row(ws5, 5, [
        "Period", "1.0x Alpha (bps)", "Net Carry (AUD M)", "Carry 1.0x (bps)",
        "Active Vol (bps)", "Exposure Mult", "Fixed Fee (bps)",
        "Projected Net (bps)", "Margin vs Hurdle", "Hurdle Status",
        "Range Low (bps)", "Range High (bps)",
    ])
    for idx, qk in enumerate(analysis.QUARTERS_2027, start=6):
        ws5.row_dimensions[idx].height = 20
        lo_b, hi_b = cb["fam_q_range_bps"][qk]
        rvals = [
            qk,
            "='02_Capital_Reconciliation'!B6",
            f"='03_Franking_Carry_Audit'!H{idx}",
            f"=(C{idx}/'02_Capital_Reconciliation'!B8)*10000",
            f"='04_Target_Portfolio_Risk'!C{idx}",
            f"=MIN('01_Contractual_Inputs'!B8,'01_Contractual_Inputs'!B7/E{idx})",
            "='01_Contractual_Inputs'!B9",
            f"=F{idx}*(B{idx}+D{idx})-G{idx}",
            f"=H{idx}-'01_Contractual_Inputs'!B10",
            f"=IF(H{idx}>='01_Contractual_Inputs'!B10,\"CLEAR\",\"FAIL\")",
            round(lo_b, 2),
            round(hi_b, 2),
        ]
        for ci, v in enumerate(rvals, start=1):
            c = ws5.cell(row=idx, column=ci, value=v)
            c.border = bdr_cell
            c.font = f_bold if ci in (1, 8) else (f_pass if (ci == 10 and qk == "Q2_2027") else (f_fail if ci == 10 else f_body))
            c.alignment = al_c if ci in (1, 10) else al_r
            if ci in (2, 4, 5, 7, 11, 12):
                c.number_format = "0.00"
            elif ci == 3:
                c.number_format = "0.0000"
            elif ci == 6:
                c.number_format = "0.0000\"x\""
            elif ci in (8, 9):
                c.number_format = "+0.00;-0.00;0.00"
            if ci == 10:
                c.fill = pass_fill if qk == "Q2_2027" else fail_fill

    # Row 10: Compounded FY2027
    ws5.row_dimensions[10].height = 22
    c_lo, c_hi = cb["compounded_range_bps"]
    comp_row = [
        "FY2027_COMPOUNDED",
        "='02_Capital_Reconciliation'!B6",
        "=SUM(C6:C9)",
        "=SUM(D6:D9)",
        "",
        "",
        "=SUM(G6:G9)",
        "=((1+H6/10000)*(1+H7/10000)*(1+H8/10000)*(1+H9/10000)-1)*10000",
        "",
        "SOLE_CLEAR_Q2_2027",
        round(c_lo, 2),
        round(c_hi, 2),
    ]
    for ci, v in enumerate(comp_row, start=1):
        c = ws5.cell(row=10, column=ci, value=v)
        c.font = f_bold; c.fill = sub_fill; c.border = bdr_tot
        c.alignment = al_c if ci in (1, 10) else al_r
        if ci in (2, 4, 7, 11, 12):
            c.number_format = "0.00"
        elif ci == 3:
            c.number_format = "0.0000"
        elif ci == 8:
            c.number_format = "+0.00;-0.00;0.00"

    # ---------------- SHEET 6: 06_Methodology_Sensitivity ----------------
    ws6 = wb.create_sheet("06_Methodology_Sensitivity")
    setup_sheet(
        ws6,
        "Methodology Sensitivity & Alternative Analytical Paths Comparison",
        "Defensible 5-year estimation conventions vs commonly mis-specified analytical shortcuts",
        [56, 14, 14, 14, 14, 24, 34],
        freeze="A6",
        fit_h=1,
    )
    style_header_row(ws6, 5, [
        "Methodology / Specification", "Q1_2027 (bps)", "Q2_2027 (bps)",
        "Q3_2027 (bps)", "Q4_2027 (bps)", "Clearing Quarters", "Classification",
    ])
    sens_rows = [
        ("Primary Baseline (Bottom-Up 1.0x + Pure-AUD FIFO/Domicile + Target Vol)", cb["golden_q_bps"], "Q2_2027", "Primary Baseline"),
        ("Top-Down Monthly NAV Bridge Dual (pf = 0.25*max(0, Q_comp - H))", analysis.combine_traj({"alpha_q_bps": s1["topdown_dual_bps"], "mean_dep_m": s1["mean_dep_m"]}, s2["carry_aud_m"], s3["vol_q_bps"]), "Q2_2027", "Valid Accounting Dual"),
        ("AUD Total-Return Target Portfolio Volatility Replay", analysis.combine_traj(s1["variants"][0][1], s2["carry_aud_m"], dict(s3["variants"])["S3_v12_aud_total_ret"]), "Q2_2027", "Valid Risk Estimator"),
        ("Ledoit-Wolf Shrinkage Covariance Volatility", analysis.combine_traj(s1["variants"][0][1], s2["carry_aud_m"], dict(s3["variants"])["S3_v05_ledoit_wolf"]), "Q2_2027", "Valid Risk Estimator"),
        ("8-Sector + ASX 200 Factor Risk Model Volatility", analysis.combine_traj(s1["variants"][0][1], s2["carry_aud_m"], dict(s3["variants"])["S3_v07_factor_model"]), "Q2_2027", "Valid Risk Estimator"),
        ("Quarterly Mean Deployed Capital (D_q) Carry Normalization", cb["r_dq_bps"], "Q2_2027", "Valid Scaling Convention"),
        ("Shortcut: Levered Capital P&L over Base Capital (AUD 250M)", cb["lattice"]["S1"], "Q1, Q2, Q3, Q4", "Ruled Out (Breaks NAV Closure)"),
        ("Shortcut: Cash-Only Dividends (Omits ATO 45d & Mfg Franking)", cb["lattice"]["S2"], "Q2, Q3", "Ruled Out (Statutory / PB Contract)"),
        ("Shortcut: Historical 2022-2026 Sector-Neutral Seasonal Volatility", cb["lattice"]["S3"], "Q1, Q2, Q3", "Ruled Out (Ignores FY2027 Tilts)"),
        ("Shortcut: Monthly NAV + Fee + Stock-Avg 45d + GBDT Daily Vol", cb["routes"]["rigorous"], "Q1, Q2, Q3, Q4", "Ruled Out (All 3 Pillars Missed)"),
    ]
    for ri, (lbl, qd, clr, cls) in enumerate(sens_rows, start=6):
        ws6.row_dimensions[ri].height = 24
        rvals = [lbl, qd["Q1_2027"], qd["Q2_2027"], qd["Q3_2027"], qd["Q4_2027"], clr, cls]
        is_valid = not cls.startswith("Ruled Out")
        for ci, v in enumerate(rvals, start=1):
            c = ws6.cell(row=ri, column=ci, value=v)
            c.border = bdr_cell
            c.font = f_bold if ri == 6 else (f_pass if (ci == 6 and is_valid) else (f_fail if ci == 6 else f_body))
            c.alignment = al_l if ci in (1, 7) else (al_c if ci == 6 else al_r)
            if ci in (2, 3, 4, 5):
                c.number_format = "+0.00;-0.00;0.00"
            if ci == 6:
                c.fill = pass_fill if is_valid else fail_fill

    # ---------------- SHEET 7: 07_Audit_Checks ----------------
    ws7 = wb.create_sheet("07_Audit_Checks")
    setup_sheet(
        ws7,
        "Accounting Reconciliation, Tax Replay, and Model Integrity Checks",
        "Automated formula-driven control totals tied across the 60-month ledger and FY2027 forecast",
        [52, 18, 18, 16, 48],
        freeze="A6",
        fit_h=1,
    )
    style_header_row(ws7, 5, ["Audit Control Check", "Measured Value", "Tolerance", "Status", "Verification Basis"])
    chk_rows = [
        ("Max 60-Month Fund Admin NAV Comprehensive P&L Tie-Out Error (AUD)", "='02_Capital_Reconciliation'!B10", 0.10, "=IF(B6<=C6,\"PASS\",\"FAIL\")", "Closes all 60 monthly statements <= AUD 0.01 (cent-rounded daily accruals; <= AUD 0.10 unrounded)"),
        ("Max 60-Month Fund Admin Balance Sheet Roll-Forward Error (AUD)", s1["max_bs_err_aud"], 0.05, "=IF(B7<=C7,\"PASS\",\"FAIL\")", "Opening + Comp P&L + Flows - MIT Dist = Closing NAV"),
        ("Independent Fill-by-Fill FIFO Tax-Lot Replay Discrepancy (AUD M)", s2["max_fifo_diff_aud_m"], 0.0001, "=IF(B8<=C8,\"PASS\",\"FAIL\")", "Replayed from raw broker fills + 7 splits vs tax sub-ledger"),
        ("Target Portfolio Net Dollar Exposure Sum (Q1..Q4 Max Abs)", "=MAX(ABS('04_Target_Portfolio_Risk'!B22),ABS('04_Target_Portfolio_Risk'!C22),ABS('04_Target_Portfolio_Risk'!D22),ABS('04_Target_Portfolio_Risk'!E22))", 0.0001, "=IF(B9<=C9,\"PASS\",\"FAIL\")", "Dollar-neutral net zero active weight across all 4 quarters"),
        ("Local-Home vs AUD Target Portfolio Vol Max Spread (bps/qtr)", s3["max_src_diff_bps"], 10.0, "=IF(B10<=C10,\"PASS\",\"FAIL\")", "CDI ratios cancel cleanly in local home-exchange returns"),
        ("Step 2 5-Yr Annual Table vs Summary Table Tie-Out (AUD M)", "=ABS(SUM('03_Franking_Carry_Audit'!B19:E19)-'03_Franking_Carry_Audit'!H10)", 0.0001, "=IF(B11<=C11,\"PASS\",\"FAIL\")", "Seasonal averages tie to component-level breakdown"),
        ("Executive Summary vs Forecast Path Compounded Return Tie (bps)", "=ABS('00_Executive_Summary'!G11-'05_FY2027_Forecast_Path'!H10)", 0.0001, "=IF(B12<=C12,\"PASS\",\"FAIL\")", "Live cross-sheet link integrity check"),
        ("Hurdle-Clearing Quarter Count (Exactly 1: Q2_2027)", "=COUNTIF('05_FY2027_Forecast_Path'!J6:J9,\"CLEAR\")", 1, "=IF(B13=C13,\"PASS\",\"FAIL\")", "Q2_2027 (+219.47 bps) sole quarter >= +195.00 bps"),
    ]
    for ri, (nm, val, tol, st_f, note) in enumerate(chk_rows, start=6):
        ws7.row_dimensions[ri].height = 26
        for ci, v in enumerate((nm, val, tol, st_f, note), start=1):
            c = ws7.cell(row=ri, column=ci, value=v)
            c.border = bdr_cell
            c.font = f_pass if ci == 4 else (f_bold if ci == 2 else f_body)
            c.alignment = al_c if ci == 4 else (al_r if ci in (2, 3) else al_l)
            if ci in (2, 3):
                c.number_format = "0.000000" if isinstance(tol, float) and tol < 0.01 else ("0.00" if isinstance(tol, float) else "0")
            if ci == 4:
                c.fill = pass_fill

    # Save raw openpyxl workbook -> run LibreOffice Calc headless to evaluate all formulas ->
    # inject Calc-evaluated cached <v> values into raw openpyxl worksheet XML so openpyxl's crisp
    # styles, charts, and inlineStr table stay intact for postprocess.normalize_ooxml(..., excel=True)!
    import re as _re
    from xml.sax.saxutils import escape as _xml_esc

    work = tempfile.mkdtemp(prefix="xlsx-calc-")
    try:
        raw_xlsx = os.path.join(work, "raw.xlsx")
        wb.save(raw_xlsx)
        prof = "file://" + os.path.join(work, "lo_profile")
        out_lo = os.path.join(work, "calc_out")
        os.makedirs(out_lo, exist_ok=True)
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx", "--outdir", out_lo, raw_xlsx],
            check=True, capture_output=True, timeout=180, env=dict(os.environ, TZ="UTC"),
        )
        calc_xlsx = os.path.join(out_lo, "raw.xlsx")

        # Read Calc-evaluated cached values for every formula cell & assert zero errors
        wb_raw_meta = openpyxl.load_workbook(raw_xlsx, data_only=False)
        wb_calc = openpyxl.load_workbook(calc_xlsx, data_only=True)
        err_tokens = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!", "Err:")
        cached_by_sheet = {}
        for idx_s, sn in enumerate(wb_raw_meta.sheetnames, start=1):
            ws_r = wb_raw_meta[sn]
            ws_c = wb_calc[sn]
            scache = {}
            for row in ws_r.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        val = ws_c[cell.coordinate].value
                        if val is None or (isinstance(val, str) and any(tok in val for tok in err_tokens)):
                            raise AssertionError(f"Excel formula error on sheet {sn}!{cell.coordinate}: {val!r}")
                        scache[cell.coordinate] = val
            cached_by_sheet[f"xl/worksheets/sheet{idx_s}.xml"] = scache
        wb_raw_meta.close()
        wb_calc.close()

        # Inject cached <v> tags right after </f> inside raw.xlsx XML
        cell_pat = _re.compile(r'(<c\b[^>]*\br="([A-Z]+\d+)"[^>]*>)(<f\b[^>]*>.*?</f>)(?:<v>.*?</v>)?(</c>)', _re.S)
        with zipfile.ZipFile(raw_xlsx, "r") as zin, zipfile.ZipFile(path, "w") as zout:
            for info in zin.infolist():
                blob = zin.read(info.filename)
                scache = cached_by_sheet.get(info.filename)
                if scache:
                    xml_txt = blob.decode("utf-8")

                    def _inject_v(m):
                        open_tag, coord, f_part, close_tag = m.groups()
                        if coord not in scache:
                            return m.group(0)
                        v = scache[coord]
                        open_clean = _re.sub(r'\s+t="[^"]*"', "", open_tag)
                        if isinstance(v, bool):
                            open_new = open_clean[:-1] + ' t="b">'
                            v_xml = f"<v>{1 if v else 0}</v>"
                        elif isinstance(v, str):
                            open_new = open_clean[:-1] + ' t="str">'
                            v_xml = f"<v>{_xml_esc(v)}</v>"
                        else:
                            open_new = open_clean
                            v_xml = f"<v>{repr(float(v)) if isinstance(v, float) else str(v)}</v>"
                        return open_new + f_part + v_xml + close_tag

                    xml_txt = cell_pat.sub(_inject_v, xml_txt)
                    blob = xml_txt.encode("utf-8")
                zout.writestr(info, blob)
    finally:
        shutil.rmtree(work, ignore_errors=True)

    # Pass through postprocess.normalize_ooxml for clean Excel container hygiene (post-as-of Jan 2027 stamps!)
    postprocess.normalize_ooxml(
        path,
        creator="Kimberly Harrison",
        last_by="Amy Moreno",
        created="2027-01-04T00:18:00Z",
        modified="2027-01-04T04:42:00Z",
        title="Bennelong ASX Market-Neutral Fund - FY2027 Strategy Forecast Model",
        excel=True,
        company="Bennelong Systematic Equities Pty Ltd",
    )

    # Final readback check AFTER postprocess to guarantee valid sharedStrings + populated cached values!
    wb_chk = openpyxl.load_workbook(path, data_only=True)
    for sn in wb_chk.sheetnames:
        ws_c = wb_chk[sn]
        for row in ws_c.iter_rows(values_only=True):
            for val in row:
                if isinstance(val, str) and any(tok in val for tok in err_tokens):
                    raise AssertionError(f"Postprocessed Excel formula error on sheet {sn}: {val}")
    wb_chk.close()


def build_goldens(target_dir=None):
    if target_dir is None:
        target_dir = os.path.join(TASK_DIR, "target")
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    res = analysis.run_analysis(target_dir)

    golden_dir = os.path.join(TASK_DIR, "golden")
    if os.path.isdir(golden_dir):
        shutil.rmtree(golden_dir)
    os.makedirs(golden_dir, exist_ok=True)

    csv_path = os.path.join(golden_dir, "fy2027_quarterly_net_return_forecast.csv")
    py_path = os.path.join(golden_dir, "bennelong_fy2027_backtest_forecast.py")
    xlsx_path = os.path.join(golden_dir, "bennelong_fy2027_strategy_forecast.xlsx")

    _write_forecast_csv(csv_path, res, figs)
    _write_standalone_py(py_path)
    _build_excel_workbook(xlsx_path, res, figs)

    # Stamp distinct post-as-of timestamps (Jan 2027, inside audit_containers golden band) & cut golden.zip
    fallback = {
        "bennelong_fy2027_backtest_forecast.py": dt.datetime(2027, 1, 4, 14, 15, 22, tzinfo=SYD_TZ),
        "fy2027_quarterly_net_return_forecast.csv": dt.datetime(2027, 1, 4, 14, 58, 10, tzinfo=SYD_TZ),
    }
    postprocess.own_mtimes(golden_dir, fallback)
    postprocess.zip_folder(golden_dir, os.path.join(TASK_DIR, "golden.zip"), zone="Australia/Sydney")
    print(f"Built 3 golden deliverables into {golden_dir} and cut ag_task1/golden.zip")


if __name__ == "__main__":
    build_goldens()
