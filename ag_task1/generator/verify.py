#!/usr/bin/env python3
"""Completely independent zero-shared-code verification for ag_task1 v4.

Reads ONLY raw files in ag_task1/target/ (never imports core.py or analysis.py),
re-estimates all three independent 2027 cost streams from scratch, and compares
every mandate's Fixed, Step 1, Step 2, Step 3, and Total cost against figures.json.
"""
import csv
import datetime as dt
import json
import os
from collections import defaultdict

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
FIGURES_PATH = os.path.join(HERE, "figures.json")


def parse_d(s):
    s = str(s).strip()
    if len(s) == 10 and s[4] == "-" and s[7] == "-":
        return dt.date.fromisoformat(s)
    return dt.datetime.strptime(s, "%d-%b-%Y").date()


def read_csv_dedup(filename, key_col=None):
    rows = []
    seen = set()
    with open(os.path.join(TARGET_DIR, filename), "r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if key_col is not None:
                k = r[key_col]
                if k in seen:
                    continue
                seen.add(k)
            rows.append(r)
    return rows


def ols_fit(X, y):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return beta


def verify_independent():
    # Load binding proposals, coverage windows, and sleeve weights from XLSX
    wb = openpyxl.load_workbook(os.path.join(TARGET_DIR, "dealer_overlay_proposals.xlsx"), data_only=True)
    ws_t = wb["Mandate_Terms"]
    h_t = [c.value for c in ws_t[1]]
    proposals = {}
    for row in ws_t.iter_rows(min_row=2):
        rec = dict(zip(h_t, [c.value for c in row]))
        if rec["proposal_status"] == "BINDING_DEC_2026":
            proposals[rec["mandate_name"]] = {
                "fixed_fee": float(rec["fixed_structuring_fee_sgd_m"]),
                "var_mult": float(rec["variance_notional_mult"]),
                "feed_tier": str(rec["designated_feed_tier"]),
            }

    ws_w = wb["Coverage_Windows"]
    h_w = [c.value for c in ws_w[1]]
    windows = defaultdict(list)
    for row in ws_w.iter_rows(min_row=2):
        rec = dict(zip(h_w, [c.value for c in row]))
        if rec["mandate_name"] in proposals:
            windows[rec["mandate_name"]].append((parse_d(rec["start_date"]), parse_d(rec["end_date"])))

    ws_sw = wb["Sleeve_Weights"]
    h_sw = [c.value for c in ws_sw[1]]
    sleeve_w = defaultdict(dict)
    for row in ws_sw.iter_rows(min_row=2):
        rec = dict(zip(h_sw, [c.value for c in row]))
        if rec["mandate_name"] in proposals:
            sleeve_w[rec["mandate_name"]][rec["sleeve_name"]] = float(rec["contracted_weight_2027"])

    # ------------------------------------------------------------------
    # STEP 1: Independent Event-Date-Anchored 2027 Variance-Carry
    # ------------------------------------------------------------------
    rv_rows = read_csv_dedup("sgx_daily_realized_variance_2021_2026.csv", "var_obs_id")
    rv_rows.sort(key=lambda r: parse_d(r["trade_date"]))
    h_days = [parse_d(r["trade_date"]) for r in rv_rows]
    h_y = np.array([float(r["total_rv"]) for r in rv_rows])
    h_map = {d: i for i, d in enumerate(h_days)}

    cal_rows = read_csv_dedup("asean_market_holidays_and_settlements_2021_2027.csv")
    hol_2027 = set()
    ev_hist = defaultdict(list)
    ev_2027 = defaultdict(list)
    for r in cal_rows:
        et = r["milestone_type"]
        md = parse_d(r["milestone_date"])
        yr = int(r["calendar_year"])
        if yr <= 2026:
            ev_hist[et].append(md)
        elif yr == 2027:
            ev_2027[et].append(md)

    ws_h = wb["SGX_2027_Closures"]
    h_h = [c.value for c in ws_h[1]]
    closed_2027 = {
        parse_d(dict(zip(h_h, [c.value for c in row]))["closure_date"])
        for row in ws_h.iter_rows(min_row=2)
        if row[0].value is not None
    }
    fut_days = []
    cur = dt.date(2027, 1, 1)
    while cur <= dt.date(2027, 12, 31):
        if cur.weekday() < 5 and cur not in closed_2027:
            fut_days.append(cur)
        cur += dt.timedelta(days=1)
    f_map = {d: i for i, d in enumerate(fut_days)}

    # Screen all 9 milestones on day-0 t-stat controlling for 1st harmonic
    n_h = len(h_days)
    ang_h = np.array([2.0 * np.pi * (d.timetuple().tm_yday - 1) / 365.25 for d in h_days])
    X_base = np.column_stack([np.ones(n_h), np.cos(ang_h), np.sin(ang_h)])
    active_events = []
    for et in sorted(ev_hist.keys()):
        ind = np.zeros(n_h)
        for md in ev_hist[et]:
            d0 = md
            while d0 not in h_map and d0 <= h_days[-1]:
                d0 += dt.timedelta(days=1)
            if d0 in h_map:
                ind[h_map[d0]] = 1.0
        X_s = np.column_stack([X_base, ind])
        b = ols_fit(X_s, h_y)
        resid = h_y - X_s @ b
        s2 = float(resid @ resid) / (n_h - X_s.shape[1])
        se = np.sqrt(s2 * np.linalg.inv(X_s.T @ X_s)[3, 3])
        if abs(b[3] / se) > 4.0:
            active_events.append(et)

    assert set(active_events) == {"LNY_REOPEN", "MAS_MPS_RELEASE", "REGIONAL_INDEX_REBAL"}, f"Unexpected active events: {active_events}"

    # Fit continuous harmonic + tau in {-1, 0, +1} indicators on screened active events
    cols_h = [np.ones(n_h), np.cos(ang_h), np.sin(ang_h)]
    n_f = len(fut_days)
    ang_f = np.array([2.0 * np.pi * (d.timetuple().tm_yday - 1) / 365.25 for d in fut_days])
    cols_f = [np.ones(n_f), np.cos(ang_f), np.sin(ang_f)]

    for et in active_events:
        for tau in (-1, 0, 1):
            ch = np.zeros(n_h)
            for md in ev_hist[et]:
                d0 = md
                while d0 not in h_map and d0 <= h_days[-1]:
                    d0 += dt.timedelta(days=1)
                if d0 in h_map and 0 <= h_map[d0] + tau < n_h:
                    ch[h_map[d0] + tau] = 1.0
            cf = np.zeros(n_f)
            for md in ev_2027[et]:
                d0 = md
                while d0 not in f_map and d0 <= fut_days[-1]:
                    d0 += dt.timedelta(days=1)
                if d0 in f_map and 0 <= f_map[d0] + tau < n_f:
                    cf[f_map[d0] + tau] = 1.0
            cols_h.append(ch)
            cols_f.append(cf)

    b1 = ols_fit(np.column_stack(cols_h), h_y)
    pred_2027_rv = np.column_stack(cols_f) @ b1
    s1_cost = {}
    for m, p in proposals.items():
        mask = np.array([any(a <= d <= b for a, b in windows[m]) for d in fut_days])
        s1_cost[m] = p["var_mult"] * float(pred_2027_rv[mask].sum()) / 1000.0

    # ------------------------------------------------------------------
    # STEP 2: Independent Dealer-Gamma-Signed 2027 Forward Skew-Basis
    # ------------------------------------------------------------------
    macro_rows = read_csv_dedup("macro_market_curves_2021_2026.csv")
    macro_by_d = {}
    fwd_S = fwd_V = None
    for r in macro_rows:
        if r["record_type"] == "FORWARD_STRIP_2027":
            fwd_S = float(r["rate_carry_spread_bps"])
            fwd_V = float(r["asia_equity_vix_idx"])
        else:
            macro_by_d[parse_d(r["quote_date"])] = (
                float(r["rate_carry_spread_bps"]),
                float(r["asia_equity_vix_idx"]),
            )

    gamma_rows = read_csv_dedup("constituent_dealer_gamma_2021_2026.csv")
    gamma_map = {}
    q4_by_sleeve = defaultdict(list)
    for r in gamma_rows:
        g_val = float(r["net_dealer_gamma_sgd_m"]) / float(r["market_cap_sgd_m"])
        gamma_map[(r["constituent_code"], r["quarter"])] = g_val
        if r["quarter"] == "2026Q4":
            q4_by_sleeve[r["sleeve_name"]].append(g_val)

    basis_rows = read_csv_dedup("constituent_option_basis_2021_2026.csv", "obs_id")
    sleeves_sorted = sorted(q4_by_sleeve.keys())
    sl_idx = {s: i for i, s in enumerate(sleeves_sorted)}
    n_b = len(basis_rows)
    X2 = np.zeros((n_b, len(sleeves_sorted) + 3))
    y2 = np.zeros(n_b)
    for i, r in enumerate(basis_rows):
        d = parse_d(r["settlement_date"])
        q = r["quarter"]
        S_t, V_t = macro_by_d[d]
        g_cq = gamma_map[(r["constituent_code"], q)]
        raw_val = float(r["reported_skew_basis"])
        if r["basis_unit"] == "DECIMAL_PCT":
            raw_val *= 10000.0
        y2[i] = raw_val
        X2[i, sl_idx[r["sleeve_name"]]] = 1.0
        X2[i, len(sleeves_sorted)] = V_t - 17.5
        X2[i, len(sleeves_sorted) + 1] = abs(S_t)
        X2[i, len(sleeves_sorted) + 2] = g_cq * S_t

    b2 = ols_fit(X2, y2)
    sl_pred_bps = {}
    for s in sleeves_sorted:
        g_q4 = float(np.mean(q4_by_sleeve[s]))
        sl_pred_bps[s] = (
            b2[sl_idx[s]]
            + b2[len(sleeves_sorted)] * (fwd_V - 17.5)
            + b2[len(sleeves_sorted) + 1] * abs(fwd_S)
            + b2[len(sleeves_sorted) + 2] * (g_q4 * fwd_S)
        )
    s2_cost = {}
    for m in proposals:
        port_bps = sum(sleeve_w[m][s] * sl_pred_bps[s] for s in sleeves_sorted)
        s2_cost[m] = 480.0 * port_bps / 10000.0

    # ------------------------------------------------------------------
    # STEP 3: Independent Three-Consumer Feed-Interruption Cost
    # ------------------------------------------------------------------
    # Reader 1: 2026 randomized shadow pilot
    rct_rows = read_csv_dedup("collar_roll_shadow_pilot_2026.csv")
    X_r1 = np.column_stack([
        np.ones(len(rct_rows)),
        [float(r["roll_notional_sgd_m"]) * float(r["session_rv_pct"]) for r in rct_rows],
        [(float(r["window_hours"]) if r["surface_mode"] == "FALLBACK_HOLD" else 0.0) for r in rct_rows],
    ])
    y_r1 = np.array([float(r["realized_roll_slippage_sgd_k"]) for r in rct_rows])
    r1_rate = float(ols_fit(X_r1, y_r1)[2])

    # Feed incidents (live production bus only)
    inc_rows = read_csv_dedup("market_data_feed_incidents_2024_2026.csv", "incident_id")
    sess_inc = defaultdict(float)
    day_inc = defaultdict(float)
    tier_total_hrs = defaultdict(float)
    for r in inc_rows:
        d = parse_d(r["incident_date"])
        ft = r["feed_tier"]
        hrs = float(r["duration_hours"])
        tier_total_hrs[ft] += hrs
        if r["feed_bus_status"] != "LIVE":
            continue
        sess_inc[(d, r["session_window"], ft)] += hrs
        day_inc[(d, ft)] += hrs

    # Reader 2: 24,000 intraday session delta-hedge fills matched on (date, session, tier)
    dh_rows = read_csv_dedup("delta_hedge_session_fills_2024_2026.csv", "fill_id")
    X_r2 = np.column_stack([
        np.ones(len(dh_rows)),
        [float(r["hedge_notional_sgd_m"]) * float(r["session_rv_pct"]) for r in dh_rows],
        [sess_inc[(parse_d(r["trade_date"]), r["session_window"], r["active_feed_tier"])] for r in dh_rows],
    ])
    y_r2 = np.array([float(r["realized_hedge_slippage_sgd_k"]) for r in dh_rows])
    r2_rate = float(ols_fit(X_r2, y_r2)[2]) * 8.0  # 8 equity sleeves share each session

    # Reader 3: 2,250 CCP T+1 morning variation-margin calls aligned to T-1 business day incidents
    ccp_rows = read_csv_dedup("ccp_variation_margin_ledger_2024_2026.csv")
    trade_days_3y = sorted({parse_d(r["trade_date"]) for r in dh_rows})
    prev_bday = {trade_days_3y[i]: trade_days_3y[i - 1] for i in range(1, len(trade_days_3y))}
    X_r3 = []
    y_r3 = []
    for r in ccp_rows:
        sd = parse_d(r["settlement_date"])
        # T+1 morning settlement aligns to the immediately preceding trading day
        # Find latest trade day strictly before settlement_date
        # If sd is in prev_bday, use prev_bday[sd]; else last trade day < sd
        if sd in prev_bday:
            p_d = prev_bday[sd]
        else:
            p_d = max((td for td in trade_days_3y if td < sd), default=None)
        hrs_prev = day_inc[(p_d, r["active_feed_tier"])] if p_d else 0.0
        X_r3.append([1.0, float(r["portfolio_notional_sgd_m"]) * float(r["prior_day_vol_pct"]), hrs_prev])
        y_r3.append(float(r["variation_margin_addon_sgd_k"]))
    r3_rate = float(ols_fit(np.array(X_r3), np.array(y_r3))[2]) * 3.0  # 3 clearing accounts

    tot_k_hr = r1_rate + r2_rate + r3_rate
    s3_cost = {}
    for m, p in proposals.items():
        ann_hrs = tier_total_hrs[p["feed_tier"]] / 3.0
        s3_cost[m] = ann_hrs * tot_k_hr / 1000.0

    # ------------------------------------------------------------------
    # Compare every single figure against figures.json
    # ------------------------------------------------------------------
    fig = json.loads(open(FIGURES_PATH, "r", encoding="utf-8").read())
    totals = {}
    for m, p in proposals.items():
        tot = p["fixed_fee"] + s1_cost[m] + s2_cost[m] + s3_cost[m]
        totals[m] = tot
        g = fig["mandates"][m]
        assert abs(s1_cost[m] - g["var_carry_2027_sgd_m"]) < 1e-3, f"S1 mismatch {m}: {s1_cost[m]} vs {g['var_carry_2027_sgd_m']}"
        assert abs(s2_cost[m] - g["skew_basis_2027_sgd_m"]) < 1e-3, f"S2 mismatch {m}: {s2_cost[m]} vs {g['skew_basis_2027_sgd_m']}"
        assert abs(s3_cost[m] - g["feed_drag_2027_sgd_m"]) < 1e-3, f"S3 mismatch {m}: {s3_cost[m]} vs {g['feed_drag_2027_sgd_m']}"
        assert abs(tot - g["total_cost_2027_sgd_m"]) < 1e-3, f"Total mismatch {m}: {tot} vs {g['total_cost_2027_sgd_m']}"

    best = min(totals, key=totals.get)
    assert best == "Harbour Dispersion Overlay" == fig["recommended_mandate"], f"Winner mismatch: {best}"
    print(
        f"INDEPENDENT VERIFY PASS: R1={r1_rate:.2f}k/hr, R2={r2_rate:.2f}k/hr, R3={r3_rate:.2f}k/hr "
        f"(total {tot_k_hr:.2f}k/hr); winner={best} at SGD {totals[best]:.2f}M (all 20 mandate numbers match figures.json < 1e-3)."
    )


if __name__ == "__main__":
    verify_independent()
