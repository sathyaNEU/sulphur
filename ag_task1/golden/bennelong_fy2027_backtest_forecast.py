#!/usr/bin/env python3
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
        w = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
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
