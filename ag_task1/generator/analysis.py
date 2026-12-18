#!/usr/bin/env python3
"""analysis.py: Pure pack-only production analysis engine for ag_task1 v7.5.

Reads STRICTLY from shipped files in target/ (NEVER imports core.simulate_bennelong_fund!)
and computes:
  - Step 1: Bottom-up AUD equity reconciliation (39 CDIs, daily RBA FX, 27,775 local-ccy fills
    net of 75% RITC GST brokerage, 13 cash takeover exits) closing all 60 monthly audited
    Fund Admin NAV statements to < AUD 0.01, plus top-down NAV bridge dual, 12 variants, & 10 shortcuts.
  - Step 2: Pure-AUD statutory ITAA 1997 s.207-145 / s.160APHO split-aware cum-dividend FIFO
    45-clear-day lot replay (deducting 92 sector-ETF hedge windows) + Macquarie Prime Services
    AU_RESIDENT_SUPER vs OFFSHORE_EXEMPT lender domicile, independently verified against raw
    fill-by-fill replay, plus 12 pure-AUD variants & 6 shortcuts (0.0000% Step 1 dependence).
  - Step 3: Split-adjusted FY2027 target-portfolio active volatility replay (bennelong_fy2027_target_weights.csv)
    across the 5-year ASX daily stock return matrix (12 battery variants incl. aud_total_ret +
    13 extra estimators = 25 total, plus 6 shortcuts).
  - Combine: Volatility-targeted quarterly net excess returns, 1,728-variant uncertainty ranges,
    compounded FY2027 return, lattice, over-corrections, run routes, and one-fact checks.
"""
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
from sklearn.ensemble import HistGradientBoostingRegressor

# Contractual IMA & Prime Brokerage constants (from ima_fee_addendum_2026.pdf,
# prime_broker_financing_agreement_2026.pdf, fund_admin_accounting_operations_memo_2026.docx)
MANDATE_BASE_CAPITAL_M = 250.0
VOL_TARGET_QTR_BPS = 400.0
MAX_GROSS_LEVERAGE = 1.25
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


def _ato_primary_clear_days(acq_d, ex_d, disp_d, as_of_date, sec_windows):
    """Exact statutory ITAA 1997 s.207-145 / s.160APHO primary qualification window clear at-risk days."""
    prim_end = ex_d + dt.timedelta(days=45)
    eval_end = disp_d if disp_d is not None else as_of_date
    eff_end = min(eval_end, prim_end)
    if eff_end <= acq_d:
        return 0, 0, 0
    excl_end = (disp_d is not None and disp_d <= prim_end)
    last_at_risk = eff_end - dt.timedelta(days=1) if excl_end else eff_end
    first_at_risk = acq_d + dt.timedelta(days=1)
    if last_at_risk < first_at_risk:
        return 0, 0, 0
    gross_at_risk = (last_at_risk - first_at_risk).days + 1
    hedged_days = set()
    for h0, h1 in sec_windows:
        ov0 = max(first_at_risk, h0)
        ov1 = min(last_at_risk, h1)
        if ov1 >= ov0:
            cur = ov0
            while cur <= ov1:
                hedged_days.add(cur)
                cur += dt.timedelta(days=1)
    clear_days = max(0, gross_at_risk - len(hedged_days))
    return clear_days, len(hedged_days), gross_at_risk


def load_pack(target_dir):
    """Load strictly the 11 active data files from target_dir (excluding the 3 non-equity distractors)."""
    # 1. RBA FX & trading calendar
    fx_df = pd.read_csv(os.path.join(target_dir, "rba_fx_rates_daily_2022_2026.csv"))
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

    # 2. Security master, corporate actions, & market-wide dividends (JSONL)
    stocks = []
    splits = []
    takeovers = []
    div_events = []
    with open(os.path.join(target_dir, "asx_security_master_and_actions_2022_2026.jsonl"), encoding="utf-8") as fh:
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

    # 3. Daily holdings & daily home-exchange prices (Parquet)
    hold_df = pd.read_parquet(os.path.join(target_dir, "asx_daily_holdings_2022_2026.parquet"))
    px_df = pd.read_parquet(os.path.join(target_dir, "asx_daily_prices_2022_2026.parquet"))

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
        t_ex = date_to_t[dv["ex_date"]]
        s_i = code_to_i[dv["asx_code"]]
        div_ps_mat[t_ex, s_i] = float(dv["cash_div_ps_aud"])
        div_by_id[dv["div_id"]] = dv

    # 4. Broker fills (local-ccy only!)
    fills_df = pd.read_csv(os.path.join(target_dir, "asx_broker_fills_2022_2026.csv"))

    # 5. Monthly Fund Admin NAV
    nav_df = pd.read_csv(os.path.join(target_dir, "fund_admin_monthly_nav_2022_2026.csv"))

    # 6. FY2027 target weights
    tw_df = pd.read_csv(os.path.join(target_dir, "bennelong_fy2027_target_weights.csv"))
    fy27_w = {qk: np.zeros(N, dtype=float) for qk in QUARTERS_2027}
    for _, row in tw_df.iterrows():
        fy27_w[row["forecast_quarter"]][code_to_i[row["asx_code"]]] = float(row["target_weight_1x"])

    # 7. Sector hedge windows
    hw_df = pd.read_csv(os.path.join(target_dir, "asx_sector_hedge_windows_2022_2026.csv"))
    sector_hedge_windows = {nm: [] for nm in sec_names}
    for _, row in hw_df.iterrows():
        sector_hedge_windows[row["gics_sector"]].append((
            dt.date.fromisoformat(row["start_date"]),
            dt.date.fromisoformat(row["end_date"]),
        ))

    # 8. ATO FIFO long tax lots
    lots_df = pd.read_csv(os.path.join(target_dir, "ato_fifo_tax_lots_2022_2026.csv"), keep_default_na=False)

    # 9. Prime broker stock loan (shares-only!)
    pb_df = pd.read_csv(os.path.join(target_dir, "prime_broker_stock_loan_2022_2026.csv"), keep_default_na=False)

    # 10. Pre-cost research signal archive (JSONL)
    sig_ret = np.zeros(T, dtype=float)
    with open(os.path.join(target_dir, "strategy_signal_archive_2022_2026.jsonl"), encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            sig_ret[date_to_t[rec["trade_date"]]] = float(rec["paper_pre_cost_ret_1x"])

    # Day mappings
    day_yr = np.array([d.year for d in dates], dtype=int)
    day_mo = np.array([d.month for d in dates], dtype=int)
    day_qnum = np.array([(d.month - 1) // 3 + 1 for d in dates], dtype=int)
    day_q = (day_yr - 2022) * 4 + (day_qnum - 1)
    day_m = (day_yr - 2022) * 12 + (day_mo - 1)

    return {
        "target_dir": target_dir,
        "dates": dates,
        "date_strs": date_strs,
        "date_to_t": date_to_t,
        "T": T,
        "N": N,
        "stocks": stocks,
        "code_to_i": code_to_i,
        "cdi_ratios": cdi_ratios,
        "home_ccys": home_ccys,
        "sec_names": sec_names,
        "stock_sec_idx": stock_sec_idx,
        "fx_to_aud": fx_to_aud,
        "rba_cash": rba_cash,
        "asx200_ret": asx200_ret,
        "shares": shares,
        "active_mask": active_mask,
        "px_home": px_home,
        "split_mult": split_mult,
        "splits": splits,
        "takeovers": takeovers,
        "daily_ca_cash_aud": daily_ca_cash_aud,
        "div_events": div_events,
        "div_by_id": div_by_id,
        "div_ps_mat": div_ps_mat,
        "fills_df": fills_df,
        "nav_df": nav_df,
        "tw_df": tw_df,
        "fy27_w": fy27_w,
        "hw_df": hw_df,
        "sector_hedge_windows": sector_hedge_windows,
        "lots_df": lots_df,
        "pb_df": pb_df,
        "sig_ret": sig_ret,
        "day_yr": day_yr,
        "day_mo": day_mo,
        "day_qnum": day_qnum,
        "day_q": day_q,
        "day_m": day_m,
    }


def _reconcile_s1(d, agg="mean", ritc_mode="net", fx_shift=0.0, denom="prev_deployed"):
    T, N = d["T"], d["N"]
    shares = d["shares"]
    px_home = d["px_home"]
    cdi = d["cdi_ratios"]
    fx = d["fx_to_aud"]

    px_aud = np.zeros((T, N), dtype=float)
    for i, c in enumerate(d["home_ccys"]):
        fv = fx[c] * (1.0 + fx_shift if c != "AUD" else 1.0)
        px_aud[:, i] = px_home[:, i] / cdi[i] * fv

    mv = np.sum(shares * px_aud, axis=1)
    net_b = NET_BROKERAGE_BPS if ritc_mode == "net" else (
        BROKERAGE_EX_GST_BPS * (1.0 + GST_RATE) if ritc_mode == "gross_gst" else BROKERAGE_EX_GST_BPS
    )

    fills_df = d["fills_df"]
    t_f = fills_df["trade_date"].map(d["date_to_t"]).to_numpy(dtype=int)
    i_f = fills_df["asx_code"].map(d["code_to_i"]).to_numpy(dtype=int)
    sh_f = fills_df["shares"].to_numpy(dtype=float) * np.where(fills_df["side"] == "BUY", 1.0, -1.0)
    ccy_f = fills_df["exec_ccy"].tolist()
    px_loc_f = fills_df["exec_price_local"].to_numpy(dtype=float)

    fx_f = np.array([
        fx[c][t] * (1.0 + fx_shift if c != "AUD" else 1.0)
        for c, t in zip(ccy_f, t_f)
    ], dtype=float)
    exec_aud_f = px_loc_f / cdi[i_f] * fx_f
    cash_f = sh_f * exec_aud_f + np.abs(sh_f) * exec_aud_f * (net_b / 10000.0)
    fill_cash = np.bincount(t_f, weights=cash_f, minlength=T)

    cap_pnl = np.zeros(T, dtype=float)
    cap_pnl[1:] = (mv[1:] - mv[:-1]) - fill_cash[1:] + d["daily_ca_cash_aud"][1:]

    d0 = np.sum(np.abs(shares[:-1]) * px_aud[:-1], axis=1) / 2.0
    d1 = np.sum(np.abs(shares[1:]) * px_aud[1:], axis=1) / 2.0
    if denom == "prev_deployed":
        dep = np.maximum(d0, 1.0)
    elif denom == "avg_deployed":
        dep = np.maximum(0.5 * (d0 + d1), 1.0)
    else:
        dep = np.maximum(d1, 1.0)

    r_daily_1x = cap_pnl[1:] / dep
    day_q = d["day_q"][1:]
    q_rets = np.array([
        float(np.sum(r_daily_1x[day_q == qi]) * 10000.0) if agg != "geom_daily"
        else float((np.prod(1.0 + r_daily_1x[day_q == qi]) - 1.0) * 10000.0)
        for qi in range(20)
    ])

    if agg in ("mean", "geom_daily"):
        alpha_q = float(np.mean(q_rets))
    elif agg == "daily_scaled":
        alpha_q = float(np.mean(r_daily_1x) * QTR_TRADING_DAYS * 10000.0)
    elif agg == "cap_weighted":
        qw = np.array([float(np.mean(dep[day_q == qi])) for qi in range(20)])
        alpha_q = float(np.sum(qw * q_rets) / np.sum(qw))
    elif agg == "recency_mild":
        wt = np.linspace(0.94, 1.06, 20)
        alpha_q = float(np.sum(wt * q_rets) / np.sum(wt))
    elif agg == "recency_down":
        wt = np.linspace(1.06, 0.94, 20)
        alpha_q = float(np.sum(wt * q_rets) / np.sum(wt))
    elif agg == "equal_day_wt":
        qn = np.array([float(np.sum(day_q == qi)) for qi in range(20)])
        alpha_q = float(np.sum(qn * q_rets) / np.sum(qn))
    else:
        alpha_q = float(np.mean(q_rets))

    return {
        "alpha_q_bps": alpha_q,
        "pnl_5yr_m": float(alpha_q * 20.0 * MANDATE_BASE_CAPITAL_M / 10000.0),
        "mean_dep_m": float(np.mean(dep) / 1e6),
        "q_rets_bps": q_rets,
        "cap_pnl": cap_pnl,
        "px_aud": px_aud,
        "dep_prev": d0,
        "r_daily_1x": r_daily_1x,
    }


def _reconcile_s2_pure_aud(d, agg="mean"):
    """Pure-AUD statutory s.160APHO FIFO & PB domicile carry (0.0000% Step 1 dependence!)."""
    by_yq = {(yr, qn): 0.0 for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}
    ev_cnt = {(yr, qn): set() for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}
    long_cash_yq = {(yr, qn): 0.0 for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}
    long_gross_frank_yq = {(yr, qn): 0.0 for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}
    long_elig_frank_yq = {(yr, qn): 0.0 for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}
    short_cash_yq = {(yr, qn): 0.0 for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}
    short_gross_frank_yq = {(yr, qn): 0.0 for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}
    short_mfg_frank_yq = {(yr, qn): 0.0 for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}

    long_sh_tot = 0
    long_sh_elig = 0
    long_lots_eval = []

    for _, row in d["lots_df"].iterrows():
        dv = d["div_by_id"][row["div_id"]]
        ex_d = dt.date.fromisoformat(row["ex_date"])
        acq_d = dt.date.fromisoformat(row["acq_date"])
        disp_s = str(row["disp_date"]).strip()
        disp_d = dt.date.fromisoformat(disp_s) if disp_s else None
        sh = int(row["shares"])
        sec_wins = d["sector_hedge_windows"][dv["gics_sector"]]
        clear_d, hedg_d, gross_d = _ato_primary_clear_days(acq_d, ex_d, disp_d, AS_OF_EVAL_DATE, sec_wins)
        elig = clear_d >= ATO_CLEAR_DAYS

        cash_div = float(sh) * float(dv["cash_div_ps_aud"])
        gross_fk = cash_div * float(dv["franking_pct"]) * FRANKING_GROSSUP
        elig_fk = gross_fk if elig else 0.0

        yr, qn = ex_d.year, (ex_d.month - 1) // 3 + 1
        by_yq[(yr, qn)] += (cash_div + elig_fk) / 1e6
        ev_cnt[(yr, qn)].add(row["div_id"])
        long_cash_yq[(yr, qn)] += cash_div / 1e6
        long_gross_frank_yq[(yr, qn)] += gross_fk / 1e6
        long_elig_frank_yq[(yr, qn)] += elig_fk / 1e6
        long_sh_tot += sh
        if elig:
            long_sh_elig += sh
        long_lots_eval.append({
            "div_id": row["div_id"], "year": yr, "quarter_num": qn,
            "shares": sh, "gross_cal_days": gross_d, "clear_days": clear_d,
            "elig": elig, "cash_div_aud": cash_div, "gross_frank_aud": gross_fk,
            "net_frank_aud": elig_fk,
        })

    # Short ex-date borrows from prime_broker_stock_loan_2022_2026.csv
    pb_ex = d["pb_df"][d["pb_df"]["borrow_event_type"] == "EX_DIV_ALLOC"]
    short_sh_tot = 0
    short_sh_res = 0
    short_lots_eval = []
    exdate_short_mfg_daily = np.zeros(d["T"], dtype=float)
    for _, row in pb_ex.iterrows():
        dv = d["div_by_id"][row["div_id"]]
        ex_d = dt.date.fromisoformat(dv["ex_date"])
        t_ex = d["date_to_t"][dv["ex_date"]]
        sh = int(row["shares_borrowed"])
        dom = row["lender_domicile"]
        cash_div = -float(sh) * float(dv["cash_div_ps_aud"])
        gross_fk = cash_div * float(dv["franking_pct"]) * FRANKING_GROSSUP
        mfg_fk = gross_fk if dom == "AU_RESIDENT_SUPER" else 0.0
        if dom == "AU_RESIDENT_SUPER":
            exdate_short_mfg_daily[t_ex] += abs(mfg_fk)
            short_sh_res += sh
        short_sh_tot += sh

        yr, qn = ex_d.year, (ex_d.month - 1) // 3 + 1
        by_yq[(yr, qn)] += (cash_div + mfg_fk) / 1e6
        ev_cnt[(yr, qn)].add(row["div_id"])
        short_cash_yq[(yr, qn)] += cash_div / 1e6
        short_gross_frank_yq[(yr, qn)] += gross_fk / 1e6
        short_mfg_frank_yq[(yr, qn)] += mfg_fk / 1e6
        short_lots_eval.append({
            "div_id": row["div_id"], "year": yr, "quarter_num": qn,
            "shares": sh, "lender_domicile": dom,
            "cash_div_aud": cash_div, "gross_frank_aud": gross_fk, "net_frank_aud": mfg_fk,
        })

    def _agg(mode_name):
        out = {}
        for qn, qk in enumerate(QUARTERS_2027, start=1):
            vals = np.array([by_yq[(yr, qn)] for yr in range(2022, 2027)], dtype=float)
            if mode_name == "mean":
                out[qk] = float(np.mean(vals))
            elif mode_name == "median":
                out[qk] = float(np.median(vals))
            elif mode_name == "trim20":
                out[qk] = float(np.mean(np.sort(vals)[1:-1]))
            elif mode_name == "winsor10":
                lo, hi = np.percentile(vals, [10, 90])
                out[qk] = float(np.mean(np.clip(vals, lo, hi)))
            elif mode_name == "recency_up":
                wt = np.linspace(0.90, 1.10, 5)
                out[qk] = float(np.sum(wt * vals) / np.sum(wt))
            elif mode_name == "recency_dn":
                wt = np.linspace(1.10, 0.90, 5)
                out[qk] = float(np.sum(wt * vals) / np.sum(wt))
            elif mode_name == "ewma_85":
                wt = 0.85 ** np.arange(4, -1, -1)
                out[qk] = float(np.sum(wt * vals) / np.sum(wt))
            elif mode_name == "ewma_90":
                wt = 0.90 ** np.arange(4, -1, -1)
                out[qk] = float(np.sum(wt * vals) / np.sum(wt))
            elif mode_name == "event_wt":
                wt = np.array([max(len(ev_cnt[(yr, qn)]), 1) for yr in range(2022, 2027)], dtype=float)
                out[qk] = float(np.sum(wt * vals) / np.sum(wt))
            elif mode_name == "day_wt":
                wt = np.array([max(int(np.sum((d["day_yr"] == yr) & (d["day_qnum"] == qn))), 1) for yr in range(2022, 2027)], dtype=float)
                out[qk] = float(np.sum(wt * vals) / np.sum(wt))
            elif mode_name == "huber":
                med = float(np.median(vals))
                mad = max(float(np.median(np.abs(vals - med))), 1e-4)
                out[qk] = float(np.mean(np.clip(vals, med - 1.35 * mad, med + 1.35 * mad)))
            elif mode_name == "midhinge":
                q25, q75 = np.percentile(vals, [25, 75])
                out[qk] = float(0.5 * (q25 + q75))
            else:
                out[qk] = float(np.mean(vals))
        return out

    return {
        "golden": _agg(agg),
        "agg_fn": _agg,
        "by_yq": by_yq,
        "long_cash_yq": long_cash_yq,
        "long_gross_frank_yq": long_gross_frank_yq,
        "long_elig_frank_yq": long_elig_frank_yq,
        "short_cash_yq": short_cash_yq,
        "short_gross_frank_yq": short_gross_frank_yq,
        "short_mfg_frank_yq": short_mfg_frank_yq,
        "long_sh_pass_rate": long_sh_elig / max(long_sh_tot, 1),
        "short_res_super_share": short_sh_res / max(short_sh_tot, 1),
        "exdate_short_mfg_daily": exdate_short_mfg_daily,
        "long_lots_eval": long_lots_eval,
        "short_lots_eval": short_lots_eval,
    }


def _independent_fill_fifo_replay_from_pack(d):
    """Independently replay split-aware FIFO directly from fills CSV + initial day-0 holdings + JSONL splits/divs."""
    T, N = d["T"], d["N"]
    dates = d["dates"]
    fills_by_day = collections.defaultdict(list)
    for _, f in d["fills_df"].iterrows():
        t_f = d["date_to_t"][f["trade_date"]]
        i_f = d["code_to_i"][f["asx_code"]]
        sh = int(f["shares"]) * (1 if f["side"] == "BUY" else -1)
        fills_by_day[(t_f, i_f)].append(sh)

    split_by_day = {(d["date_to_t"][sp["eff_date"]], d["code_to_i"][sp["asx_code"]]): float(sp["share_ratio"])
                    for sp in d["splits"]}
    takeover_by_day = {(d["date_to_t"][tk["eff_date"]], d["code_to_i"][tk["asx_code"]]) for tk in d["takeovers"]}
    divs_by_day = {(d["date_to_t"][dv["ex_date"]], d["code_to_i"][dv["asx_code"]]): dv for dv in d["div_events"]}

    queues = [collections.deque() for _ in range(N)]
    cur_sh = np.zeros(N, dtype=np.int64)
    for i in range(N):
        sh0 = int(d["shares"][0, i])
        cur_sh[i] = sh0
        if sh0 > 0:
            queues[i].append([0, sh0, []])

    replayed = collections.defaultdict(list)
    for t in range(1, T):
        for i in range(N):
            if (t, i) in divs_by_day and cur_sh[i] > 0:
                div_id = divs_by_day[(t, i)]["div_id"]
                for q_ent in queues[i]:
                    q_ent[2].append((div_id, q_ent[1]))
            if (t, i) in takeover_by_day:
                while queues[i]:
                    acq_d, _, tags = queues[i].popleft()
                    for div_id, orig_sh in tags:
                        replayed[div_id].append((acq_d, t, orig_sh))
                cur_sh[i] = 0
                continue
            if (t, i) in split_by_day and cur_sh[i] != 0:
                sm = split_by_day[(t, i)]
                sh_adj = int(round(cur_sh[i] * sm))
                if cur_sh[i] > 0 and queues[i]:
                    for q_ent in queues[i]:
                        q_ent[1] = max(1, int(round(q_ent[1] * sm)))
                    diff_sp = sh_adj - sum(q[1] for q in queues[i])
                    if diff_sp != 0:
                        queues[i][-1][1] = max(1, queues[i][-1][1] + diff_sp)
                cur_sh[i] = sh_adj
            net_fill = sum(fills_by_day.get((t, i), []))
            if net_fill != 0:
                sh_prev = int(cur_sh[i])
                sh_new = sh_prev + net_fill
                if sh_prev > 0 and sh_new > sh_prev:
                    queues[i].append([t, sh_new - sh_prev, []])
                elif sh_prev > 0 and sh_new < sh_prev:
                    to_sell = sh_prev - max(sh_new, 0)
                    while to_sell > 0 and queues[i]:
                        head = queues[i][0]
                        if head[1] <= to_sell:
                            to_sell -= head[1]
                            acq_d, _, tags = queues[i].popleft()
                            for div_id, orig_sh in tags:
                                replayed[div_id].append((acq_d, t, orig_sh))
                        else:
                            frac = to_sell / float(head[1])
                            head[1] -= to_sell
                            new_tags = []
                            for div_id, orig_sh in head[2]:
                                sold_orig = int(round(orig_sh * frac))
                                sold_orig = max(1, min(orig_sh - 1, sold_orig)) if orig_sh > 1 else orig_sh
                                rem_orig = orig_sh - sold_orig
                                if sold_orig > 0:
                                    replayed[div_id].append((head[0], t, sold_orig))
                                if rem_orig > 0:
                                    new_tags.append((div_id, rem_orig))
                            head[2] = new_tags
                            to_sell = 0
                elif sh_prev <= 0 and sh_new > 0:
                    queues[i].clear()
                    queues[i].append([t, sh_new, []])
                elif sh_new <= 0:
                    while queues[i]:
                        acq_d, _, tags = queues[i].popleft()
                        for div_id, orig_sh in tags:
                            replayed[div_id].append((acq_d, t, orig_sh))
                cur_sh[i] = sh_new
    for i in range(N):
        while queues[i]:
            acq_d, _, tags = queues[i].popleft()
            for div_id, orig_sh in tags:
                replayed[div_id].append((acq_d, None, orig_sh))

    by_yq = {(yr, qn): 0.0 for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}
    for div_id, tranches in replayed.items():
        dv = d["div_by_id"][div_id]
        ex_d = dt.date.fromisoformat(dv["ex_date"])
        sec_wins = d["sector_hedge_windows"][dv["gics_sector"]]
        c_ps = float(dv["cash_div_ps_aud"])
        f_ps = c_ps * float(dv["franking_pct"]) * FRANKING_GROSSUP
        yr, qn = ex_d.year, (ex_d.month - 1) // 3 + 1
        for acq_idx, disp_idx, l_sh in tranches:
            acq_d = dates[acq_idx]
            disp_d = dates[disp_idx] if disp_idx is not None else None
            cd, _, _ = _ato_primary_clear_days(acq_d, ex_d, disp_d, AS_OF_EVAL_DATE, sec_wins)
            val = l_sh * (c_ps + (f_ps if cd >= ATO_CLEAR_DAYS else 0.0))
            by_yq[(yr, qn)] += val / 1e6

    pb_ex = d["pb_df"][d["pb_df"]["borrow_event_type"] == "EX_DIV_ALLOC"]
    for _, row in pb_ex.iterrows():
        dv = d["div_by_id"][row["div_id"]]
        ex_d = dt.date.fromisoformat(dv["ex_date"])
        sh = int(row["shares_borrowed"])
        c_ps = float(dv["cash_div_ps_aud"])
        f_ps = c_ps * float(dv["franking_pct"]) * FRANKING_GROSSUP
        val = -sh * (c_ps + (f_ps if row["lender_domicile"] == "AU_RESIDENT_SUPER" else 0.0))
        by_yq[(ex_d.year, (ex_d.month - 1) // 3 + 1)] += val / 1e6

    return {qk: float(np.mean([by_yq[(yr, qn)] for yr in range(2022, 2027)]))
            for qn, qk in enumerate(QUARTERS_2027, start=1)}


def _stock_return_matrix(d, px_aud, price_basis="local_home", log_ret=False, total_ret=False):
    px = d["px_home"] if price_basis == "local_home" else px_aud
    sp = d["split_mult"]
    dv = d["div_ps_mat"]
    T, N = d["T"], d["N"]
    R = np.zeros((T - 1, N), dtype=float)
    for i, st in enumerate(d["stocks"]):
        if d["active_mask"][0, i] and d["active_mask"][T - 1, i]:
            num = px[1:, i] * sp[1:, i]
            if total_ret:
                if price_basis == "aud":
                    num = num + dv[1:, i]
                else:
                    fv = d["fx_to_aud"][st["home_ccy"]][1:]
                    num = num + (dv[1:, i] * float(st["cdi_ratio"]) / fv)
            rat = num / np.maximum(px[:-1, i], 1e-6)
            R[:, i] = np.log(np.maximum(rat, 1e-6)) if log_ret else (rat - 1.0)
    return R


def _compute_s3(d, px_aud, price_basis="local_home", method="replay_sd"):
    R = _stock_return_matrix(d, px_aud, price_basis, log_ret=(method == "log_replay_sd"), total_ret=(method == "total_ret_sd"))
    day_qnum = d["day_qnum"][1:]
    day_yr = d["day_yr"][1:]
    T = d["T"]
    seasoned = [i for i in range(d["N"]) if d["active_mask"][0, i] and d["active_mask"][T - 1, i]]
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
    for qn, qk in enumerate(QUARTERS_2027, start=1):
        w_q = d["fy27_w"][qk]
        w_s = w_q[seasoned]
        r_p = R @ w_q
        if method in ("replay_sd", "log_replay_sd", "total_ret_sd"):
            v = float(np.std(r_p, ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        elif method == "mle_sd":
            v = float(np.std(r_p, ddof=0) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        elif method == "zero_rms":
            v = float(math.sqrt(float(np.mean(r_p ** 2))) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        elif method in ("sample_cov", "ledoit_wolf", "factor_model"):
            v = float(math.sqrt(max(float(w_s @ cov_mat @ w_s), 1e-12) * QTR_TRADING_DAYS) * 10000.0)
        elif method == "yr_mean_sd":
            v = float(np.mean([np.std(r_p[day_yr == yr], ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0 for yr in range(2022, 2027)]))
        elif method == "yr_rms_sd":
            v = float(math.sqrt(np.mean([np.var(r_p[day_yr == yr], ddof=1) * QTR_TRADING_DAYS * 1e8 for yr in range(2022, 2027)])))
        elif method == "yr_median_sd":
            v = float(np.median([np.std(r_p[day_yr == yr], ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0 for yr in range(2022, 2027)]))
        elif method == "seasonal_q_sd":
            v = float(np.std(r_p[day_qnum == qn], ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        elif method in ("ewma_97", "ewma_94"):
            lam = 0.97 if method == "ewma_97" else 0.94
            wt = lam ** np.arange(len(r_p) - 1, -1, -1)
            wt /= np.sum(wt)
            mu = float(np.sum(wt * r_p))
            v = float(math.sqrt(max(float(np.sum(wt * (r_p - mu) ** 2)), 1e-12) * QTR_TRADING_DAYS) * 10000.0)
        elif method in ("trail_1yr", "trail_2yr"):
            yrs = [2026] if method == "trail_1yr" else [2025, 2026]
            v = float(np.std(r_p[np.isin(day_yr, yrs)], ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        elif method in ("block_5d", "block_10d"):
            blk = 5 if method == "block_5d" else 10
            nb = len(r_p) // blk
            rb = r_p[:nb * blk].reshape(nb, blk).sum(axis=1)
            v = float(np.std(rb, ddof=1) * math.sqrt(QTR_TRADING_DAYS / blk) * 10000.0)
        elif method == "nw_L5":
            rc = r_p - float(np.mean(r_p))
            var_nw = float(np.mean(rc ** 2))
            for lag in range(1, 6):
                var_nw += 2.0 * (1.0 - lag / 6.0) * float(np.mean(rc[lag:] * rc[:-lag]))
            v = float(math.sqrt(max(var_nw, 1e-12) * QTR_TRADING_DAYS) * 10000.0)
        else:
            v = float(np.std(r_p, ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        out[qk] = v
    return out


def combine_q(alpha_bps, f_aud_m, dep_m, vol_bps):
    f_bps = (f_aud_m / max(dep_m, 1.0)) * 10000.0
    lev = min(MAX_GROSS_LEVERAGE, VOL_TARGET_QTR_BPS / max(vol_bps, 1e-6))
    return float(lev * (alpha_bps + f_bps) - FIXED_MGMT_FEE_QTR_BPS)


def combine_traj(s1_d, s2_d, s3_d):
    return {qk: combine_q(s1_d["alpha_q_bps"], s2_d[qk], s1_d["mean_dep_m"], s3_d[qk]) for qk in QUARTERS_2027}


def compounded_bps(q_dict):
    p = 1.0
    for qk in QUARTERS_2027:
        p *= (1.0 + q_dict[qk] / 10000.0)
    return float((p - 1.0) * 10000.0)


def run_analysis(target_dir):
    """Run complete pack-only analysis and return structured dictionary for results/deliver/writeup/checks."""
    d = load_pack(target_dir)
    T, N = d["T"], d["N"]

    # --- STEP 1 ---
    g1 = _reconcile_s1(d, "mean", "net", 0.0, "prev_deployed")
    px_aud = g1["px_aud"]

    # Monthly Fund Admin NAV tie-out strictly from shipped files!
    exdate_cash_div = np.zeros(T, dtype=float)
    for dv in d["div_events"]:
        t_ex = d["date_to_t"][dv["ex_date"]]
        s_i = d["code_to_i"][dv["asx_code"]]
        sh_prev = int(d["shares"][t_ex - 1, s_i])
        if sh_prev != 0:
            exdate_cash_div[t_ex] += float(sh_prev) * float(dv["cash_div_ps_aud"])

    s2_full = _reconcile_s2_pure_aud(d, "mean")
    exdate_short_mfg = s2_full["exdate_short_mfg_daily"]

    short_notional = np.sum(np.maximum(-d["shares"], 0) * px_aud, axis=1)
    daily_rebate = np.zeros(T, dtype=float)
    daily_rebate[1:] = np.round(short_notional[:-1] * np.maximum(d["rba_cash"][1:] - SHORT_REBATE_SPREAD_PCT, 0.0) / 100.0 / 252.0, 2)
    daily_sl_fee = np.zeros(T, dtype=float)
    daily_sl_fee[1:] = np.round(short_notional[:-1] * (STOCK_LOAN_FEE_ANN_BPS / 10000.0) / 252.0, 2)
    daily_mgmt = np.zeros(T, dtype=float)
    daily_mgmt[1:] = np.round(MANDATE_BASE_CAPITAL_M * 1e6 * (FIXED_MGMT_FEE_QTR_BPS / QTR_TRADING_DAYS / 10000.0), 2)

    monthly_recon = []
    q_cum_pre = 0.0
    q_open_nav = 0.0
    max_nav_tie_err = 0.0
    max_bs_err = 0.0
    total_perf_fee = 0.0
    for mi, mrow in d["nav_df"].iterrows():
        idxs = np.where(d["day_m"] == mi)[0]
        yr_m, mo_m = int(mrow["year_month"][:4]), int(mrow["year_month"][5:7])
        open_n = float(mrow["opening_nav_aud"])
        if mo_m in (1, 4, 7, 10):
            q_cum_pre = 0.0
            q_open_nav = open_n
        m_cap = float(np.sum(g1["cap_pnl"][idxs]))
        m_div = float(np.sum(exdate_cash_div[idxs]))
        m_reb = float(np.sum(daily_rebate[idxs]))
        m_sl = float(np.sum(daily_sl_fee[idxs]))
        m_mfg = float(np.sum(exdate_short_mfg[idxs]))
        m_fee = float(np.sum(daily_mgmt[idxs]))
        m_pre = m_cap + m_div + m_reb - m_sl - m_mfg - m_fee
        q_cum_pre += m_pre
        m_pf = round(PERF_FEE_RATE * max(0.0, q_cum_pre - q_open_nav * (HURDLE_QTR_BPS / 10000.0)), 2) if mo_m in (3, 6, 9, 12) else 0.0
        total_perf_fee += m_pf
        m_comp_calc = round(m_pre - m_pf, 2)
        m_comp_ship = float(mrow["total_comprehensive_pnl_aud"])
        tie_err = abs(m_comp_calc - m_comp_ship)
        bs_err = abs((open_n + m_comp_ship + float(mrow["net_subscriptions_redemptions_aud"]) - float(mrow["mit_cash_distribution_aud"])) - float(mrow["closing_nav_aud"]))
        max_nav_tie_err = max(max_nav_tie_err, tie_err)
        max_bs_err = max(max_bs_err, bs_err)
        monthly_recon.append({
            "year_month": mrow["year_month"], "opening_nav_aud": open_n,
            "cap_pnl_aud": round(m_cap, 2), "cash_div_aud": round(m_div, 2),
            "short_rebate_aud": round(m_reb, 2), "stock_loan_fee_aud": round(m_sl, 2),
            "short_mfg_frank_aud": round(m_mfg, 2), "mgmt_fee_aud": round(m_fee, 2),
            "perf_fee_aud": m_pf, "calc_comp_pnl_aud": m_comp_calc,
            "shipped_comp_pnl_aud": m_comp_ship, "tie_err_aud": round(tie_err, 6),
            "closing_nav_aud": float(mrow["closing_nav_aud"]),
            "avg_deployed_cap_aud": float(np.mean(g1["dep_prev"][np.maximum(idxs - 1, 0)])),
        })

    # Top-down monthly NAV bridge dual (pf = 0.25 * max(0, Q_comp - 0.0195 * q_open_nav))
    q_cap_dual = []
    pf_dual_tot = 0.0
    for qi in range(20):
        ms = d["nav_df"].iloc[qi * 3: (qi + 1) * 3]
        q_comp = float(ms["total_comprehensive_pnl_aud"].sum())
        q_op = float(ms.iloc[0]["opening_nav_aud"])
        pf_q = 0.25 * max(0.0, q_comp - (HURDLE_QTR_BPS / 10000.0) * q_op)
        pf_dual_tot += pf_q
        idxs = np.where(d["day_q"] == qi)[0]
        cap_q = q_comp + pf_q - float(np.sum(exdate_cash_div[idxs])) - float(np.sum(daily_rebate[idxs])) + float(np.sum(daily_sl_fee[idxs])) + float(np.sum(exdate_short_mfg[idxs])) + float(np.sum(daily_mgmt[idxs]))
        dep_q = float(np.mean(g1["dep_prev"][np.maximum(idxs - 1, 0)]))
        q_cap_dual.append((cap_q / dep_q) * 10000.0)
    s1_topdown_dual_bps = float(np.mean(q_cap_dual))

    # Step 1 12-variant battery
    s1_vars = [
        ("S1_v01_mean_net",        g1),
        ("S1_v02_geom_daily",      _reconcile_s1(d, "geom_daily", "net", 0.0, "prev_deployed")),
        ("S1_v03_daily_scaled",    _reconcile_s1(d, "daily_scaled", "net", 0.0, "prev_deployed")),
        ("S1_v04_cap_weighted",    _reconcile_s1(d, "cap_weighted", "net", 0.0, "prev_deployed")),
        ("S1_v05_equal_day_wt",    _reconcile_s1(d, "equal_day_wt", "net", 0.0, "prev_deployed")),
        ("S1_v06_avg_denom",       _reconcile_s1(d, "mean", "net", 0.0, "avg_deployed")),
        ("S1_v07_end_denom",       _reconcile_s1(d, "mean", "net", 0.0, "end_deployed")),
        ("S1_v08_fx_p10bp",        _reconcile_s1(d, "mean", "net", +0.001, "prev_deployed")),
        ("S1_v09_fx_m10bp",        _reconcile_s1(d, "mean", "net", -0.001, "prev_deployed")),
        ("S1_v10_recmild",         _reconcile_s1(d, "recency_mild", "net", 0.0, "prev_deployed")),
        ("S1_v11_recdown",         _reconcile_s1(d, "recency_down", "net", 0.0, "prev_deployed")),
        ("S1_v12_daily_avgden",    _reconcile_s1(d, "daily_scaled", "net", 0.0, "avg_deployed")),
    ]

    # Step 1 shortcuts & backdoors
    dep_prev = g1["dep_prev"]
    day_q = d["day_q"][1:]
    fills_df = d["fills_df"]
    t_f = fills_df["trade_date"].map(d["date_to_t"]).to_numpy(dtype=int)
    sh_f = fills_df["shares"].to_numpy(dtype=float) * np.where(fills_df["side"] == "BUY", 1.0, -1.0)
    px_loc_f = fills_df["exec_price_local"].to_numpy(dtype=float)
    fx_f_raw = np.array([d["fx_to_aud"][c][t] for c, t in zip(fills_df["exec_ccy"].tolist(), t_f)], dtype=float)
    fc_raw = np.bincount(t_f, weights=sh_f * px_loc_f + np.abs(sh_f) * px_loc_f * (NET_BROKERAGE_BPS / 10000.0), minlength=T)
    fc_fx = np.bincount(t_f, weights=sh_f * px_loc_f * fx_f_raw + np.abs(sh_f) * px_loc_f * fx_f_raw * (NET_BROKERAGE_BPS / 10000.0), minlength=T)
    mv_raw = np.sum(d["shares"] * d["px_home"], axis=1)
    fx_mat = np.column_stack([d["fx_to_aud"][c] for c in d["home_ccys"]])
    mv_fx = np.sum(d["shares"] * d["px_home"] * fx_mat, axis=1)
    pnl_raw = np.zeros(T); pnl_raw[1:] = (mv_raw[1:] - mv_raw[:-1]) - fc_raw[1:]
    pnl_fx = np.zeros(T); pnl_fx[1:] = (mv_fx[1:] - mv_fx[:-1]) - fc_fx[1:]
    pnl_noca = g1["cap_pnl"] - d["daily_ca_cash_aud"]
    dep_raw_m = float(np.mean(np.sum(np.abs(d["shares"][:-1]) * d["px_home"][:-1], axis=1) / 2.0) / 1e6)
    dep_fx_m = float(np.mean(np.sum(np.abs(d["shares"][:-1]) * d["px_home"][:-1] * fx_mat[:-1], axis=1) / 2.0) / 1e6)

    def _s1_from_r(r_d, dep_m):
        qr = np.array([float(np.sum(r_d[day_q == qi]) * 10000.0) for qi in range(20)])
        aq = float(np.mean(qr))
        return {"alpha_q_bps": aq, "pnl_5yr_m": float(aq * 20.0 * MANDATE_BASE_CAPITAL_M / 10000.0), "mean_dep_m": float(dep_m)}

    m_nav_rets = d["nav_df"]["monthly_nav_return"].to_numpy(dtype=float)
    nav_q_bps = float(np.mean(m_nav_rets) * 3.0 * 10000.0 + FIXED_MGMT_FEE_QTR_BPS)
    L_est = float(np.mean(dep_prev / (MANDATE_BASE_CAPITAL_M * 1e6)))
    nav_delev_bps = nav_q_bps / L_est
    tot_comp = float(d["nav_df"]["total_comprehensive_pnl_aud"].sum())
    mean_sn = float(np.mean(short_notional))
    bd1b_no_mfg = (tot_comp - float(np.sum(daily_rebate)) + float(np.sum(daily_sl_fee)) + float(np.sum(daily_mgmt))) / (20.0 * mean_sn) * 10000.0
    bd1b_with_mfg = (tot_comp - float(np.sum(daily_rebate)) + float(np.sum(daily_sl_fee)) + float(np.sum(daily_mgmt)) + float(np.sum(exdate_short_mfg))) / (20.0 * mean_sn) * 10000.0

    sh1 = {
        "signal_backtest": _s1_from_r(d["sig_ret"][1:], MANDATE_BASE_CAPITAL_M),
        "raw_levered_cap": _s1_from_r(g1["cap_pnl"][1:] / (MANDATE_BASE_CAPITAL_M * 1e6), MANDATE_BASE_CAPITAL_M),
        "naive_no_cdi_fx": _s1_from_r(pnl_raw[1:] / dep_prev, dep_raw_m),
        "onefact_fx_no_cdi": _s1_from_r(pnl_fx[1:] / dep_prev, dep_fx_m),
        "no_ca_boot": _s1_from_r(pnl_noca[1:] / dep_prev, g1["mean_dep_m"]),
        "over_s1": _s1_from_r((g1["cap_pnl"][1:] - daily_mgmt[1:] - daily_sl_fee[1:]) / (dep_prev * 1.28), g1["mean_dep_m"] * 1.28),
        "monthly_nav_plus_fee": {"alpha_q_bps": nav_q_bps, "pnl_5yr_m": float(nav_q_bps * 20.0 * MANDATE_BASE_CAPITAL_M / 10000.0), "mean_dep_m": float(d["nav_df"]["opening_nav_aud"].mean() / 1e6)},
        "monthly_nav_delev_oracle": {"alpha_q_bps": nav_delev_bps, "pnl_5yr_m": float(nav_delev_bps * 20.0 * MANDATE_BASE_CAPITAL_M / 10000.0), "mean_dep_m": g1["mean_dep_m"]},
        "backdoor_1b_no_mfg": {"alpha_q_bps": bd1b_no_mfg, "pnl_5yr_m": float(bd1b_no_mfg * 20.0 * MANDATE_BASE_CAPITAL_M / 10000.0), "mean_dep_m": mean_sn / 1e6},
        "backdoor_1b_with_mfg": {"alpha_q_bps": bd1b_with_mfg, "pnl_5yr_m": float(bd1b_with_mfg * 20.0 * MANDATE_BASE_CAPITAL_M / 10000.0), "mean_dep_m": mean_sn / 1e6},
    }

    # --- STEP 2 ---
    g2 = s2_full["golden"]
    g2_fill_replay = _independent_fill_fifo_replay_from_pack(d)
    max_fifo_diff_aud_m = max(abs(g2[q] - g2_fill_replay[q]) for q in QUARTERS_2027)
    s2_vars = [
        ("S2_v01_mean",        g2),
        ("S2_v02_median",      s2_full["agg_fn"]("median")),
        ("S2_v03_trim20",      s2_full["agg_fn"]("trim20")),
        ("S2_v04_winsor10",    s2_full["agg_fn"]("winsor10")),
        ("S2_v05_recency_up",  s2_full["agg_fn"]("recency_up")),
        ("S2_v06_recency_dn",  s2_full["agg_fn"]("recency_dn")),
        ("S2_v07_ewma_85",     s2_full["agg_fn"]("ewma_85")),
        ("S2_v08_ewma_90",     s2_full["agg_fn"]("ewma_90")),
        ("S2_v09_event_wt",    s2_full["agg_fn"]("event_wt")),
        ("S2_v10_day_wt",      s2_full["agg_fn"]("day_wt")),
        ("S2_v11_huber",       s2_full["agg_fn"]("huber")),
        ("S2_v12_midhinge",    s2_full["agg_fn"]("midhinge")),
    ]

    # Step 2 shortcuts (pure AUD M/qtr)
    def _s2_mode(mode):
        by_yq = {(yr, qn): 0.0 for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}
        ev_pass = {}
        if mode == "stock_avg_45d":
            eh, es = {}, {}
            for lr in s2_full["long_lots_eval"]:
                k = lr["div_id"]
                eh[k] = eh.get(k, 0.0) + lr["shares"] * lr["gross_cal_days"]
                es[k] = es.get(k, 0.0) + lr["shares"]
            ev_pass = {k: (eh[k] / max(es[k], 1.0)) >= 45.0 for k in eh}
        for lr in s2_full["long_lots_eval"]:
            if mode == "cash_only":
                v = lr["cash_div_aud"]
            elif mode in ("symmetric_gross_frank", "gross_long_resident_short"):
                v = lr["cash_div_aud"] + lr["gross_frank_aud"]
            elif mode == "stock_avg_45d":
                v = lr["cash_div_aud"] + (lr["gross_frank_aud"] if ev_pass.get(lr["div_id"], False) else 0.0)
            elif mode == "over_s2":
                v = 0.70 * lr["cash_div_aud"]
            else:
                v = lr["cash_div_aud"] + lr["net_frank_aud"]
            by_yq[(lr["year"], lr["quarter_num"])] += v / 1e6
        for lr in s2_full["short_lots_eval"]:
            if mode == "cash_only":
                v = lr["cash_div_aud"]
            elif mode in ("symmetric_gross_frank", "over_s2"):
                v = lr["cash_div_aud"] + lr["gross_frank_aud"]
            else:
                v = lr["cash_div_aud"] + lr["net_frank_aud"]
            by_yq[(lr["year"], lr["quarter_num"])] += v / 1e6
        return {qk: float(np.mean([by_yq[(yr, qn)] for yr in range(2022, 2027)]))
                for qn, qk in enumerate(QUARTERS_2027, start=1)}

    flat_g2 = float(np.mean(list(g2.values())))
    sh2 = {
        "cash_only": _s2_mode("cash_only"),
        "symmetric_gross_frank": _s2_mode("symmetric_gross_frank"),
        "gross_long_resident_short": _s2_mode("gross_long_resident_short"),
        "stock_avg_45d": _s2_mode("stock_avg_45d"),
        "one_fact_flat_qtr": {qk: flat_g2 for qk in QUARTERS_2027},
        "over_s2": _s2_mode("over_s2"),
    }

    # --- STEP 3 ---
    g3 = _compute_s3(d, px_aud, "local_home", "replay_sd")
    g3_aud = _compute_s3(d, px_aud, "aud", "replay_sd")
    s3_vars = [
        ("S3_v01_local_replay",    g3),
        ("S3_v02_aud_replay",      g3_aud),
        ("S3_v03_sample_cov",      _compute_s3(d, px_aud, "local_home", "sample_cov")),
        ("S3_v04_aud_sample_cov",  _compute_s3(d, px_aud, "aud", "sample_cov")),
        ("S3_v05_ledoit_wolf",     _compute_s3(d, px_aud, "local_home", "ledoit_wolf")),
        ("S3_v06_aud_lw",          _compute_s3(d, px_aud, "aud", "ledoit_wolf")),
        ("S3_v07_factor_model",    _compute_s3(d, px_aud, "local_home", "factor_model")),
        ("S3_v08_mle_sd",          _compute_s3(d, px_aud, "local_home", "mle_sd")),
        ("S3_v09_zero_rms",        _compute_s3(d, px_aud, "local_home", "zero_rms")),
        ("S3_v10_log_replay",      _compute_s3(d, px_aud, "local_home", "log_replay_sd")),
        ("S3_v11_yr_mean_sd",      _compute_s3(d, px_aud, "local_home", "yr_mean_sd")),
        ("S3_v12_aud_total_ret",   _compute_s3(d, px_aud, "aud", "total_ret_sd")),
    ]
    s3_extra = [
        ("yr_rms_sd",              _compute_s3(d, px_aud, "local_home", "yr_rms_sd")),
        ("yr_median_sd",           _compute_s3(d, px_aud, "local_home", "yr_median_sd")),
        ("seasonal_q_sd",          _compute_s3(d, px_aud, "local_home", "seasonal_q_sd")),
        ("aud_factor",             _compute_s3(d, px_aud, "aud", "factor_model")),
        ("aud_seasonal_q",         _compute_s3(d, px_aud, "aud", "seasonal_q_sd")),
        ("local_total_ret",        _compute_s3(d, px_aud, "local_home", "total_ret_sd")),
        ("trail_1yr",              _compute_s3(d, px_aud, "local_home", "trail_1yr")),
        ("trail_2yr",              _compute_s3(d, px_aud, "local_home", "trail_2yr")),
        ("block_5d",               _compute_s3(d, px_aud, "local_home", "block_5d")),
        ("block_10d",              _compute_s3(d, px_aud, "local_home", "block_10d")),
        ("nw_L5",                  _compute_s3(d, px_aud, "local_home", "nw_L5")),
        ("ewma_97",                _compute_s3(d, px_aud, "local_home", "ewma_97")),
        ("ewma_94",                _compute_s3(d, px_aud, "local_home", "ewma_94")),
    ]

    r_hist = d["sig_ret"][1:]
    day_qnum = d["day_qnum"][1:]
    day_yr = d["day_yr"][1:]
    hist_by_q = {qk: float(np.std(r_hist[day_qnum == qn], ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
                 for qn, qk in enumerate(QUARTERS_2027, start=1)}
    hist_5yr = float(np.std(r_hist, ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
    hist_2026 = float(np.std(r_hist[day_yr == 2026], ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
    pooled_fy27 = float(np.mean(list(g3.values())))
    r2 = (r_hist * 10000.0) ** 2
    X_gb = np.array([r2[t - 10:t] for t in range(10, len(r2))])
    gb = HistGradientBoostingRegressor(max_iter=100, max_depth=3, random_state=42).fit(X_gb, r2[10:])
    gb_vol = float(math.sqrt(max(float(np.mean(gb.predict(X_gb)[-252:])), 1.0) * QTR_TRADING_DAYS))
    nav_q_vol = float(np.std(m_nav_rets, ddof=1) * math.sqrt(3.0) * 10000.0)
    over_s3_lev = {qk: max(nav_q_vol, g3[qk] * L_est) for qk in QUARTERS_2027}
    sh3 = {
        "hist_by_q": hist_by_q,
        "hist_5yr": {qk: hist_5yr for qk in QUARTERS_2027},
        "hist_2026": {qk: hist_2026 for qk in QUARTERS_2027},
        "one_fact_pooled": {qk: pooled_fy27 for qk in QUARTERS_2027},
        "gbdt_daily": {qk: gb_vol for qk in QUARTERS_2027},
        "over_s3_lev": over_s3_lev,
    }

    # --- COMBINE & 1,728 VARIANT BATTERY ---
    golden_q = combine_traj(g1, g2, g3)
    golden_call = [qk for qk in QUARTERS_2027 if golden_q[qk] >= HURDLE_QTR_BPS]
    comp_fy27 = compounded_bps(golden_q)

    fam_q = {qk: [] for qk in QUARTERS_2027}
    comp_fam = []
    flips = 0
    for (_, v1), (_, v2), (_, v3) in itertools.product(s1_vars, s2_vars, s3_vars):
        rq = combine_traj(v1, v2, v3)
        for qk in QUARTERS_2027:
            fam_q[qk].append(rq[qk])
        comp_fam.append(compounded_bps(rq))
        if [qk for qk in QUARTERS_2027 if rq[qk] >= HURDLE_QTR_BPS] != golden_call:
            flips += 1

    # Lattice, over-corrections, run routes, & one-fact shortcuts
    h1, h2, h3 = sh1["raw_levered_cap"], sh2["cash_only"], sh3["hist_by_q"]
    d1, d2, d3 = sh1["signal_backtest"], sh2["symmetric_gross_frank"], sh3["hist_5yr"]
    r1, r2, r3 = sh1["monthly_nav_plus_fee"], sh2["stock_avg_45d"], sh3["gbdt_daily"]

    lattice = {
        "S1":       combine_traj(h1, g2, g3),
        "S2":       combine_traj(g1, h2, g3),
        "S3":       combine_traj(g1, g2, h3),
        "S1+S2":    combine_traj(h1, h2, g3),
        "S1+S3":    combine_traj(h1, g2, h3),
        "S2+S3":    combine_traj(g1, h2, h3),
        "S1+S2+S3": combine_traj(h1, h2, h3),
    }
    over = {
        "S1": combine_traj(sh1["over_s1"], g2, g3),
        "S2": combine_traj(g1, sh2["over_s2"], g3),
        "S3": combine_traj(g1, g2, sh3["over_s3_lev"]),
    }
    routes = {
        "direct":   combine_traj(d1, d2, d3),
        "rigorous": combine_traj(r1, r2, r3),
        "generous": combine_traj(sh1["signal_backtest"], sh2["gross_long_resident_short"], sh3["hist_by_q"]),
        "hedge":    combine_traj(sh1["over_s1"], sh2["cash_only"], sh3["over_s3_lev"]),
        "cutoff":   combine_traj(sh1["raw_levered_cap"], sh2["stock_avg_45d"], sh3["hist_2026"]),
    }
    one_fact = {
        "S1": combine_traj(sh1["onefact_fx_no_cdi"], g2, g3),
        "S2": combine_traj(g1, sh2["one_fact_flat_qtr"], g3),
        "S3": combine_traj(g1, g2, sh3["one_fact_pooled"]),
    }

    # Combine normalization sensitivity check (D_bar_1x vs quarterly D_q vs day-by-day ex_t-1)
    dq_m = {qk: float(np.mean(dep_prev[d["day_qnum"][1:] == qn]) / 1e6) for qn, qk in enumerate(QUARTERS_2027, 1)}
    r_dq = {qk: combine_q(g1["alpha_q_bps"], g2[qk], dq_m[qk], g3[qk]) for qk in QUARTERS_2027}

    # Estimator consensus across all 25 Step 3 estimators
    est_25 = []
    for nm, v3 in s3_vars + s3_extra:
        rq = combine_traj(g1, g2, v3)
        call_e = [qk for qk in QUARTERS_2027 if rq[qk] >= HURDLE_QTR_BPS]
        est_25.append({"name": nm, "vol": v3, "net_ret": rq, "call": call_e, "matches_golden": call_e == golden_call})

    # Exact corelib 3%-floor bands for the 6 graded figures
    def _band(gval, fvals):
        lo = min(min(fvals), gval - 0.03 * abs(gval))
        hi = max(max(fvals), gval + 0.03 * abs(gval))
        return [round(lo, 4), round(hi, 4)]

    bands = {
        "S1_CapAlpha_Qtr": _band(g1["alpha_q_bps"], [v["alpha_q_bps"] for _, v in s1_vars]),
        "S1_CapPnL_5Yr": _band(g1["pnl_5yr_m"], [v["pnl_5yr_m"] for _, v in s1_vars]),
        "S2_NetCarry_Q1_AUD_M": _band(g2["Q1_2027"], [v["Q1_2027"] for _, v in s2_vars]),
        "S2_NetCarry_Q3_AUD_M": _band(g2["Q3_2027"], [v["Q3_2027"] for _, v in s2_vars]),
        "S3_Vol_Q1": _band(g3["Q1_2027"], [v["Q1_2027"] for _, v in s3_vars]),
        "S3_Vol_Q3": _band(g3["Q3_2027"], [v["Q3_2027"] for _, v in s3_vars]),
    }

    g2_bps = {qk: float((g2[qk] / g1["mean_dep_m"]) * 10000.0) for qk in QUARTERS_2027}
    lev_q = {qk: float(min(MAX_GROSS_LEVERAGE, VOL_TARGET_QTR_BPS / g3[qk])) for qk in QUARTERS_2027}

    return {
        "counts": {
            "trading_days": T,
            "equities": N,
            "cdi_equities": sum(1 for s in d["stocks"] if float(s["cdi_ratio"]) > 1.0),
            "fills": len(d["fills_df"]),
            "holdings_rows": int(np.sum(d["active_mask"])),
            "market_dividends": len(d["div_events"]),
            "splits": len(d["splits"]),
            "takeovers": len(d["takeovers"]),
            "long_fifo_lots": len(d["lots_df"]),
            "short_ex_borrows": int((d["pb_df"]["borrow_event_type"] == "EX_DIV_ALLOC").sum()),
            "pb_stock_loan_rows": len(d["pb_df"]),
            "hedge_windows": len(d["hw_df"]),
            "fy2027_target_rows": len(d["tw_df"]),
            "monthly_nav_rows": len(d["nav_df"]),
            "signal_rows": T,
        },
        "step1": {
            "alpha_q_bps": g1["alpha_q_bps"],
            "pnl_5yr_m": g1["pnl_5yr_m"],
            "mean_dep_m": g1["mean_dep_m"],
            "q_rets_bps": [float(x) for x in g1["q_rets_bps"]],
            "max_nav_tie_err_aud": max_nav_tie_err,
            "max_bs_err_aud": max_bs_err,
            "total_perf_fee_5yr_m": total_perf_fee / 1e6,
            "topdown_dual_bps": s1_topdown_dual_bps,
            "topdown_dual_pnl_5yr_m": s1_topdown_dual_bps * 20.0 * MANDATE_BASE_CAPITAL_M / 10000.0,
            "topdown_pf_5yr_m": pf_dual_tot / 1e6,
            "variants": [(k, {"alpha_q_bps": v["alpha_q_bps"], "pnl_5yr_m": v["pnl_5yr_m"], "mean_dep_m": v["mean_dep_m"]}) for k, v in s1_vars],
            "shortcuts": sh1,
            "monthly_recon": monthly_recon,
        },
        "step2": {
            "carry_aud_m": g2,
            "carry_1x_bps": g2_bps,
            "fill_replay_aud_m": g2_fill_replay,
            "max_fifo_diff_aud_m": max_fifo_diff_aud_m,
            "long_sh_pass_rate": s2_full["long_sh_pass_rate"],
            "short_res_super_share": s2_full["short_res_super_share"],
            "variants": s2_vars,
            "shortcuts": sh2,
            "by_yq": {f"{yr}_Q{qn}": float(val) for (yr, qn), val in sorted(s2_full["by_yq"].items())},
            "components_q": {
                qk: {
                    "long_cash_m": float(np.mean([s2_full["long_cash_yq"][(yr, qn)] for yr in range(2022, 2027)])),
                    "long_gross_frank_m": float(np.mean([s2_full["long_gross_frank_yq"][(yr, qn)] for yr in range(2022, 2027)])),
                    "long_elig_frank_m": float(np.mean([s2_full["long_elig_frank_yq"][(yr, qn)] for yr in range(2022, 2027)])),
                    "short_cash_m": float(np.mean([s2_full["short_cash_yq"][(yr, qn)] for yr in range(2022, 2027)])),
                    "short_gross_frank_m": float(np.mean([s2_full["short_gross_frank_yq"][(yr, qn)] for yr in range(2022, 2027)])),
                    "short_mfg_frank_m": float(np.mean([s2_full["short_mfg_frank_yq"][(yr, qn)] for yr in range(2022, 2027)])),
                }
                for qn, qk in enumerate(QUARTERS_2027, start=1)
            },
        },
        "step3": {
            "vol_q_bps": g3,
            "vol_q_aud_bps": g3_aud,
            "max_src_diff_bps": max(abs(g3[q] - g3_aud[q]) for q in QUARTERS_2027),
            "variants": s3_vars,
            "extra_estimators": s3_extra,
            "est_25": est_25,
            "est_25_agree": sum(1 for e in est_25 if e["matches_golden"]),
            "shortcuts": sh3,
            "target_sector_tilts": {
                qk: {
                    sec: float(d["tw_df"][(d["tw_df"]["forecast_quarter"] == qk) & (d["tw_df"]["gics_sector"] == sec)]["target_weight_1x"].sum())
                    for sec in d["sec_names"]
                }
                for qk in QUARTERS_2027
            },
            "target_counts": {qk: int((d["tw_df"]["forecast_quarter"] == qk).sum()) for qk in QUARTERS_2027},
        },
        "combine": {
            "golden_q_bps": golden_q,
            "golden_call": golden_call,
            "compounded_fy27_bps": comp_fy27,
            "compounded_fy27_pct": comp_fy27 / 100.0,
            "compounded_range_bps": [min(comp_fam), max(comp_fam)],
            "lev_q": lev_q,
            "fam_q_range_bps": {qk: [min(fam_q[qk]), max(fam_q[qk])] for qk in QUARTERS_2027},
            "flips": flips,
            "n_combo": 1728,
            "r_dq_bps": r_dq,
            "dq_max_diff_bps": max(abs(r_dq[q] - golden_q[q]) for q in QUARTERS_2027),
            "lattice": lattice,
            "over": over,
            "routes": routes,
            "one_fact": one_fact,
        },
        "bands": bands,
    }


if __name__ == "__main__":
    tdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "target")
    res = run_analysis(tdir)
    print(f"Pack-only analysis complete: NAV max_tie_err=AUD {res['step1']['max_nav_tie_err_aud']:.6f}, FIFO diff=AUD {res['step2']['max_fifo_diff_aud_m']:.6f}M, flips={res['combine']['flips']}/1728")
    print(f"  S1: alpha={res['step1']['alpha_q_bps']:.2f} bps/qtr, 5yr=AUD {res['step1']['pnl_5yr_m']:.2f}M, dep=AUD {res['step1']['mean_dep_m']:.2f}M, topdown={res['step1']['topdown_dual_bps']:.2f}")
    print(f"  S2: { {k: round(v, 4) for k, v in res['step2']['carry_aud_m'].items()} }")
    print(f"  S3: { {k: round(v, 2) for k, v in res['step3']['vol_q_bps'].items()} } | est_agree={res['step3']['est_25_agree']}/25")
    print(f"  Combine: { {k: round(v, 2) for k, v in res['combine']['golden_q_bps'].items()} } -> {res['combine']['golden_call']} | comp={res['combine']['compounded_fy27_bps']:.2f} bps")
