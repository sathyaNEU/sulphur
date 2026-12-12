#!/usr/bin/env python3
"""Pure file-based analysis engine for ag_task1 v4.

Reads ONLY from target/ files (never imports core.py RNG or hidden ground truth),
cleans Layer 1 mess (duplicates, mixed dates, DECIMAL_PCT units, withdrawn bid),
fits all three golden estimators, all 14x14x14 = 2,744 Cartesian defensible variants,
all 21 shortcut/adversarial routes, and all three 2025-2026 held-out falsification checks.
"""
import csv
import datetime as dt
import itertools
import math
import os

import numpy as np
import openpyxl

MANDATE_ORDER = [
    "Harbour Dispersion Overlay",
    "Shenton Tail Protector",
    "Equatorial Dynamic Corridor",
    "Marina Variance Shield",
    "Straits Calendar Collar",
]

SLEEVE_ORDER = [
    "Singapore Banking",
    "Singapore Industrial REITs",
    "Japan Export Industrials",
    "Taiwan Semiconductors",
    "Australia Resources",
    "ASEAN Telecoms",
    "Asia Healthcare",
    "Regional Maritime",
]

FEED_TIER_ORDER = [
    "Direct SGX Multicast",
    "Dual-Feed Redundant",
    "Consolidated Vendor A",
    "Dealer-Polled Composite",
]

SESSIONS = ["AM_OPEN", "MIDDAY", "PM_EARLY", "PM_CLOSE"]


def _parse_date(s):
    s = str(s).strip()
    if len(s) == 10 and s[4] == "-" and s[7] == "-":
        return dt.date.fromisoformat(s)
    return dt.datetime.strptime(s, "%d-%b-%Y").date()


def _read_csv(path):
    with open(path, "r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _huber_ols(X, y, delta=25.0, n_iter=20):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    for _ in range(n_iter):
        r = y - X @ beta
        w = np.where(np.abs(r) <= delta, 1.0, delta / np.maximum(np.abs(r), 1e-9))
        beta, *_ = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)
    return beta


def _build_2027_trading_days(wb_proposals):
    """Build exact 2027 Singapore trading calendar from Mon-Fri excluding SGX_2027_Closures."""
    ws_h = wb_proposals["SGX_2027_Closures"]
    hdr_h = [c.value for c in ws_h[1]]
    hols_2027 = {
        _parse_date(dict(zip(hdr_h, [c.value for c in row]))["closure_date"])
        for row in ws_h.iter_rows(min_row=2)
        if row[0].value is not None
    }
    days = []
    cur = dt.date(2027, 1, 1)
    end = dt.date(2027, 12, 31)
    while cur <= end:
        if cur.weekday() < 5 and cur not in hols_2027:
            days.append(cur)
        cur += dt.timedelta(days=1)
    return days


def run_analysis(target_dir):
    # =========================================================================
    # 0. LOAD PROPOSALS & TERMS (Exclude WITHDRAWN!)
    # =========================================================================
    wb = openpyxl.load_workbook(os.path.join(target_dir, "dealer_overlay_proposals.xlsx"), data_only=True)
    ws_terms = wb["Mandate_Terms"]
    hdr_t = [c.value for c in ws_terms[1]]
    terms_all = [dict(zip(hdr_t, [c.value for c in row])) for row in ws_terms.iter_rows(min_row=2)]
    binding_terms = [r for r in terms_all if str(r["proposal_status"]).strip() == "BINDING_DEC_2026"]
    withdrawn_terms = [r for r in terms_all if str(r["proposal_status"]).strip() != "BINDING_DEC_2026"]
    assert len(binding_terms) == 5, f"Expected 5 binding bids, got {len(binding_terms)}"
    assert len(withdrawn_terms) == 1

    fixed_fees = {r["mandate_name"]: float(r["fixed_structuring_fee_sgd_m"]) for r in binding_terms}
    var_notional = {r["mandate_name"]: float(r["variance_notional_mult"]) for r in binding_terms}
    mandate_feed = {r["mandate_name"]: str(r["designated_feed_tier"]) for r in binding_terms}
    notional_m = float(binding_terms[0]["endowment_notional_sgd_m"])

    ws_win = wb["Coverage_Windows"]
    hdr_w = [c.value for c in ws_win[1]]
    windows_2027 = {m: [] for m in MANDATE_ORDER}
    scheduled_days_check = {m: 0 for m in MANDATE_ORDER}
    for row in ws_win.iter_rows(min_row=2):
        r = dict(zip(hdr_w, [c.value for c in row]))
        m = r["mandate_name"]
        if m in windows_2027:
            windows_2027[m].append((_parse_date(r["start_date"]), _parse_date(r["end_date"])))
            scheduled_days_check[m] += int(r["scheduled_trading_days"])

    ws_sw = wb["Sleeve_Weights"]
    hdr_s = [c.value for c in ws_sw[1]]
    sleeve_weights = {m: {} for m in MANDATE_ORDER}
    for row in ws_sw.iter_rows(min_row=2):
        r = dict(zip(hdr_s, [c.value for c in row]))
        m = r["mandate_name"]
        if m in sleeve_weights:
            sleeve_weights[m][r["sleeve_name"]] = float(r["contracted_weight_2027"])

    # =========================================================================
    # 1. STEP 1: DAILY REALIZED VARIANCE & FLOATING CALENDAR MILESTONES
    # =========================================================================
    rv_raw = _read_csv(os.path.join(target_dir, "sgx_daily_realized_variance_2021_2026.csv"))
    seen_rv = set()
    rv_clean = []
    for r in rv_raw:
        oid = r["var_obs_id"]
        if oid in seen_rv:
            continue
        seen_rv.add(oid)
        d = _parse_date(r["trade_date"])
        rv_clean.append((d, float(r["total_rv"]), float(r["bipower_rv"]), float(r["open_to_close_rv"]), float(r["overnight_gap_rv"])))
    rv_clean.sort(key=lambda x: x[0])

    hist_days = [x[0] for x in rv_clean]
    y_rv = np.array([x[1] for x in rv_clean])
    bp_rv = np.array([x[2] for x in rv_clean])
    n_h = len(hist_days)

    cal_rows = _read_csv(os.path.join(target_dir, "asean_market_holidays_and_settlements_2021_2027.csv"))
    fut_days = _build_2027_trading_days(wb)
    all_days = hist_days + fut_days
    d2i = {d: i for i, d in enumerate(all_days)}

    # Verify scheduled trading days match exact calendar
    mandate_2027_days = {}
    for m in MANDATE_ORDER:
        ds = [d for d in fut_days if any(a <= d <= b for a, b in windows_2027[m])]
        assert len(ds) == scheduled_days_check[m], f"Day count mismatch for {m}: {len(ds)} vs {scheduled_days_check[m]}"
        mandate_2027_days[m] = ds

    event_types_all = sorted({r["milestone_type"] for r in cal_rows})
    event_occ = {et: {} for et in event_types_all}
    for r in cal_rows:
        et = r["milestone_type"]
        d = _parse_date(r["milestone_date"])
        while d not in d2i:
            d += dt.timedelta(days=1)
        idx0 = d2i[d]
        for tau in (-1, 0, 1):
            if 0 <= idx0 + tau < len(all_days):
                event_occ[et][idx0 + tau] = tau

    def _ev_mat(days_list, etypes):
        cols = []
        names = []
        for et in etypes:
            occ = event_occ[et]
            for tau in (-1, 0, 1):
                cols.append(np.array([1.0 if occ.get(d2i[d]) == tau else 0.0 for d in days_list]))
                names.append((et, tau))
        return np.column_stack(cols), names

    doy_h = np.array([2.0 * math.pi * (d.timetuple().tm_yday - 1) / 365.25 for d in hist_days])
    doy_f = np.array([2.0 * math.pi * (d.timetuple().tm_yday - 1) / 365.25 for d in fut_days])

    X_ev_all_h, ev_all_names = _ev_mat(hist_days, event_types_all)
    X_ev_all_f, _ = _ev_mat(fut_days, event_types_all)

    # Empirical screening of all 9 calendar milestones (no hardcoded labels!)
    X_scr = np.column_stack([np.ones(n_h), np.cos(doy_h), np.sin(doy_h), X_ev_all_h])
    b_scr, *_ = np.linalg.lstsq(X_scr, y_rv, rcond=None)
    s2_scr = float(np.sum((y_rv - X_scr @ b_scr) ** 2) / (n_h - X_scr.shape[1]))
    se_scr = np.sqrt(np.maximum(np.diag(s2_scr * np.linalg.pinv(X_scr.T @ X_scr)), 1e-12))
    screened_types = []
    event_tstats = {}
    for j, (et, tau) in enumerate(ev_all_names):
        if tau == 0:
            tv = float(b_scr[3 + j] / se_scr[3 + j])
            event_tstats[et] = round(tv, 3)
            if tv > 4.0:
                screened_types.append(et)

    X_ev_scr_h, scr_names = _ev_mat(hist_days, screened_types)
    X_ev_scr_f, _ = _ev_mat(fut_days, screened_types)

    def _agg_s1(pred_f):
        fmap = {d: float(pred_f[i]) for i, d in enumerate(fut_days)}
        return {m: var_notional[m] * sum(fmap[d] for d in mandate_2027_days[m]) / 1000.0 for m in MANDATE_ORDER}

    # Golden Step 1
    X_g1_h = np.column_stack([np.ones(n_h), np.cos(doy_h), np.sin(doy_h), X_ev_scr_h])
    X_g1_f = np.column_stack([np.ones(len(fut_days)), np.cos(doy_f), np.sin(doy_f), X_ev_scr_f])
    b_g1, *_ = np.linalg.lstsq(X_g1_h, y_rv, rcond=None)
    s1_golden = _agg_s1(X_g1_f @ b_g1)

    # 14 Defensible Step 1 Variants
    s1_fam = {"date_harm1_ols": s1_golden}
    X_all9_f = np.column_stack([np.ones(len(fut_days)), np.cos(doy_f), np.sin(doy_f), X_ev_all_f])
    s1_fam["date_all9_ols"] = _agg_s1(X_all9_f @ b_scr)

    X_h2_h = np.column_stack([np.ones(n_h), np.cos(doy_h), np.sin(doy_h), np.cos(2 * doy_h), np.sin(2 * doy_h), X_ev_scr_h])
    X_h2_f = np.column_stack([np.ones(len(fut_days)), np.cos(doy_f), np.sin(doy_f), np.cos(2 * doy_f), np.sin(2 * doy_f), X_ev_scr_f])
    s1_fam["date_harm2_ols"] = _agg_s1(X_h2_f @ np.linalg.lstsq(X_h2_h, y_rv, rcond=None)[0])

    X_fl_h = np.column_stack([np.ones(n_h), X_ev_scr_h])
    X_fl_f = np.column_stack([np.ones(len(fut_days)), X_ev_scr_f])
    s1_fam["date_flat_ols"] = _agg_s1(X_fl_f @ np.linalg.lstsq(X_fl_h, y_rv, rcond=None)[0])

    s1_fam["date_harm1_huber"] = _agg_s1(X_g1_f @ _huber_ols(X_g1_h, y_rv, delta=35.0))

    X_c_h = np.column_stack([np.ones(n_h), np.cos(doy_h), np.sin(doy_h)])
    X_c_f = np.column_stack([np.ones(len(fut_days)), np.cos(doy_f), np.sin(doy_f)])
    b_bp_c = np.linalg.lstsq(X_c_h, bp_rv, rcond=None)[0]
    b_bp_j = np.linalg.lstsq(X_ev_scr_h, np.maximum(0.0, y_rv - bp_rv), rcond=None)[0]
    s1_fam["bipower_plus_jump"] = _agg_s1(X_c_f @ b_bp_c + X_ev_scr_f @ b_bp_j)

    cont_hat = y_rv - X_ev_scr_h @ b_g1[3:]
    X_har = np.array([[1.0, cont_hat[i - 1], np.mean(cont_hat[i - 5:i]), np.mean(cont_hat[i - 22:i]), math.cos(doy_h[i]), math.sin(doy_h[i])] for i in range(22, n_h)])
    b_har = np.linalg.lstsq(X_har, cont_hat[22:], rcond=None)[0]
    c_buf = list(cont_hat[-22:])
    pred_har_f = np.zeros(len(fut_days))
    for i in range(len(fut_days)):
        cn = b_har[0] + b_har[1] * c_buf[-1] + b_har[2] * np.mean(c_buf[-5:]) + b_har[3] * np.mean(c_buf[-22:]) + b_har[4] * math.cos(doy_f[i]) + b_har[5] * math.sin(doy_f[i])
        c_buf.append(cn)
        pred_har_f[i] = cn
    s1_fam["har_cj_iterated"] = _agg_s1(pred_har_f + X_ev_scr_f @ b_g1[3:])

    m_h = np.zeros((n_h, 12))
    m_f = np.zeros((len(fut_days), 12))
    for i, d in enumerate(hist_days):
        m_h[i, d.month - 1] = 1.0
    for i, d in enumerate(fut_days):
        m_f[i, d.month - 1] = 1.0
    b_mo = np.linalg.lstsq(np.column_stack([m_h, X_ev_scr_h]), y_rv, rcond=None)[0]
    s1_fam["month_plus_event"] = _agg_s1(np.column_stack([m_f, X_ev_scr_f]) @ b_mo)

    mask_23 = np.array([d.year >= 2023 for d in hist_days])
    s1_fam["recent_4y_date_ols"] = _agg_s1(X_g1_f @ np.linalg.lstsq(X_g1_h[mask_23], y_rv[mask_23], rcond=None)[0])
    mask_22 = np.array([d.year >= 2022 for d in hist_days])
    s1_fam["recent_5y_date_ols"] = _agg_s1(X_g1_f @ np.linalg.lstsq(X_g1_h[mask_22], y_rv[mask_22], rcond=None)[0])

    reg1 = np.eye(X_g1_h.shape[1]) * 0.15
    reg1[0, 0] = 0.0
    s1_fam["date_harm1_ridge"] = _agg_s1(X_g1_f @ np.linalg.solve(X_g1_h.T @ X_g1_h + reg1, X_g1_h.T @ y_rv))

    is_ev = (np.sum(X_ev_scr_h, axis=1) > 0).astype(float)
    w_wls1 = np.where(is_ev > 0, 0.25, 1.0)
    s1_fam["date_harm1_wls"] = _agg_s1(X_g1_f @ np.linalg.lstsq(X_g1_h * np.sqrt(w_wls1)[:, None], y_rv * np.sqrt(w_wls1), rcond=None)[0])

    non_ev_med = float(np.median(y_rv[is_ev == 0]))
    j_med = np.array([float(np.median(y_rv[X_ev_scr_h[:, j] > 0]) - non_ev_med) for j in range(X_ev_scr_h.shape[1])])
    s1_fam["nonparam_median_jump"] = _agg_s1(non_ev_med + X_ev_scr_f @ j_med)

    j_trim = np.array([float(np.mean(np.sort(y_rv[X_ev_scr_h[:, j] > 0] - bp_rv[X_ev_scr_h[:, j] > 0])[1:-1])) for j in range(X_ev_scr_h.shape[1])])
    s1_fam["bipower_trimmed_jump"] = _agg_s1(X_c_f @ b_bp_c + X_ev_scr_f @ j_trim)

    # Step 1 Shortcuts & F1 Falsification
    iso_h = np.array([d.isocalendar()[1] for d in hist_days])
    iso_f = np.array([d.isocalendar()[1] for d in fut_days])
    iso_means = {wk: float(np.mean(y_rv[iso_h == wk])) for wk in range(1, 54) if np.any(iso_h == wk)}
    s1_iso = _agg_s1(np.array([iso_means.get(wk, float(np.mean(y_rv))) for wk in iso_f]))

    X_har_iso = []
    for i in range(22, n_h):
        wv = np.zeros(52)
        wv[min(iso_h[i], 52) - 1] = 1.0
        X_har_iso.append(np.concatenate([[y_rv[i - 1], np.mean(y_rv[i - 5:i]), np.mean(y_rv[i - 22:i])], wv]))
    X_har_iso = np.array(X_har_iso)
    b_hi = np.linalg.solve(X_har_iso.T @ X_har_iso + 2.0 * np.eye(X_har_iso.shape[1]), X_har_iso.T @ y_rv[22:])
    buf = list(y_rv[-22:])
    pred_hi = np.zeros(len(fut_days))
    for i in range(len(fut_days)):
        wv = np.zeros(52)
        wv[min(iso_f[i], 52) - 1] = 1.0
        v = float(np.concatenate([[buf[-1], np.mean(buf[-5:]), np.mean(buf[-22:])], wv]) @ b_hi)
        buf.append(v)
        pred_hi[i] = v
    s1_har_iso = _agg_s1(pred_hi)

    mo_means = {mo: float(np.mean(y_rv[[d.month == mo for d in hist_days]])) for mo in range(1, 13)}
    s1_month = _agg_s1(np.array([mo_means[d.month] for d in fut_days]))

    F_h = np.column_stack([np.ones(n_h)] + [fn(k * doy_h) for k in range(1, 9) for fn in (np.cos, np.sin)])
    F_f = np.column_stack([np.ones(len(fut_days))] + [fn(k * doy_f) for k in range(1, 9) for fn in (np.cos, np.sin)])
    s1_fourier = _agg_s1(F_f @ np.linalg.lstsq(F_h, y_rv, rcond=None)[0])

    # F1 2025-2026 held-out 10-day window RMSE
    tr1 = np.array([d.year <= 2024 for d in hist_days])
    te1 = np.array([d.year >= 2025 for d in hist_days])
    pred_te_g1 = X_g1_h[te1] @ np.linalg.lstsq(X_g1_h[tr1], y_rv[tr1], rcond=None)[0]
    iso_m_tr = {wk: float(np.mean(y_rv[tr1][iso_h[tr1] == wk])) for wk in range(1, 54) if np.any(iso_h[tr1] == wk)}
    pred_te_iso = np.array([iso_m_tr.get(wk, float(np.mean(y_rv[tr1]))) for wk in iso_h[te1]])
    pred_te_fou = F_h[te1] @ np.linalg.lstsq(F_h[tr1], y_rv[tr1], rcond=None)[0]
    y_te1 = y_rv[te1]
    n_win = len(y_te1) // 10
    def _wrmse(p):
        obs_w = np.array([np.sum(y_te1[k * 10:(k + 1) * 10]) for k in range(n_win)]) / 1000.0
        pr_w = np.array([np.sum(p[k * 10:(k + 1) * 10]) for k in range(n_win)]) / 1000.0
        return float(np.sqrt(np.mean((obs_w - pr_w) ** 2)))
    f1_diag = {
        "golden_rmse_kpts": _wrmse(pred_te_g1),
        "iso_rmse_kpts": _wrmse(pred_te_iso),
        "fourier_rmse_kpts": _wrmse(pred_te_fou),
        "ratio_iso": _wrmse(pred_te_iso) / _wrmse(pred_te_g1),
        "ratio_fourier": _wrmse(pred_te_fou) / _wrmse(pred_te_g1),
        "event_tstats": event_tstats,
        "screened_events": screened_types,
        "jump_profile_coefs": {f"{et}_tau{tau:+d}": float(b_g1[3 + j]) for j, (et, tau) in enumerate(scr_names)},
        "cont_coefs": {"intercept": float(b_g1[0]), "cos_doy": float(b_g1[1]), "sin_doy": float(b_g1[2])},
    }

    # =========================================================================
    # 2. STEP 2: CONSTITUENT OPTION SKEW BASIS & DEALER GAMMA INVENTORY
    # =========================================================================
    mac_rows = _read_csv(os.path.join(target_dir, "macro_market_curves_2021_2026.csv"))
    mac_hist = {}
    fwd_row = None
    for r in mac_rows:
        if r["record_type"] == "FORWARD_STRIP_2027":
            fwd_row = r
        else:
            d = _parse_date(r["quote_date"])
            mac_hist[d] = (
                float(r["rate_carry_spread_bps"]),
                float(r["asia_equity_vix_idx"]),
                [float(r["sora_overnight_pct"]), float(r["sofr_overnight_pct"]),
                 float(r["sgs_10y_yield_pct"]), float(r["usd_sgd_spot"]),
                 float(r["asean_ig_credit_oas_bps"]), float(r["brent_crude_usd"])],
            )
    assert fwd_row is not None
    S_fwd = float(fwd_row["rate_carry_spread_bps"])
    V_fwd = float(fwd_row["asia_equity_vix_idx"])

    gam_rows = _read_csv(os.path.join(target_dir, "constituent_dealer_gamma_2021_2026.csv"))
    gam_map = {}
    mcap_map = {}
    q4_g_by_sleeve = {s: [] for s in SLEEVE_ORDER}
    q4_g_by_const = {}
    const_to_sleeve = {}
    for r in gam_rows:
        q = r["quarter"]
        cc = r["constituent_code"]
        sl = r["sleeve_name"]
        mcap = float(r["market_cap_sgd_m"])
        g_val = float(r["net_dealer_gamma_sgd_m"]) / mcap
        gam_map[(cc, q)] = g_val
        mcap_map[cc] = mcap
        const_to_sleeve[cc] = sl
        if q == "2026Q4":
            q4_g_by_sleeve[sl].append(g_val)
            q4_g_by_const[cc] = g_val

    bas_raw = _read_csv(os.path.join(target_dir, "constituent_option_basis_2021_2026.csv"))
    seen_bas = set()
    bas_clean = []
    n_dec_converted = 0
    for r in bas_raw:
        oid = r["obs_id"]
        if oid in seen_bas:
            continue
        seen_bas.add(oid)
        d = _parse_date(r["settlement_date"])
        val = float(r["reported_skew_basis"])
        if r["basis_unit"] == "DECIMAL_PCT":
            val *= 10000.0
            n_dec_converted += 1
        bas_clean.append((d, r["quarter"], r["sleeve_name"], r["constituent_code"], val))

    # Build numeric arrays
    sl_to_i = {s: i for i, s in enumerate(SLEEVE_ORDER)}
    const_list = sorted(const_to_sleeve.keys())
    c_to_i = {c: i for i, c in enumerate(const_list)}
    q_list = sorted({r["quarter"] for r in gam_rows})
    q_to_i = {q: i for i, q in enumerate(q_list)}

    n_b = len(bas_clean)
    s_idx = np.array([sl_to_i[x[2]] for x in bas_clean])
    c_idx = np.array([c_to_i[x[3]] for x in bas_clean])
    q_idx = np.array([q_to_i[x[1]] for x in bas_clean])
    y2 = np.array([x[4] for x in bas_clean])
    S_arr = np.array([mac_hist[x[0]][0] for x in bas_clean])
    V_arr = np.array([mac_hist[x[0]][1] - 17.5 for x in bas_clean])
    absS_arr = np.abs(S_arr)
    g_arr = np.array([gam_map[(x[3], x[1])] for x in bas_clean])
    gS_arr = g_arr * S_arr
    mcap_arr = np.array([mcap_map[x[3]] for x in bas_clean])
    M_arr = np.array([mac_hist[x[0]][2] for x in bas_clean])
    M_mean = np.mean(M_arr, axis=0)

    D_sl = np.zeros((n_b, 8))
    D_sl[np.arange(n_b), s_idx] = 1.0
    g_q4_sl = np.array([float(np.mean(q4_g_by_sleeve[s])) for s in SLEEVE_ORDER])
    g_q4_c = np.array([q4_g_by_const[c] for c in const_list])
    const_sl_idx = np.array([sl_to_i[const_to_sleeve[c]] for c in const_list])

    def _agg_s2(sl_bps):
        return {
            m: notional_m * float(np.dot([sleeve_weights[m][s] for s in SLEEVE_ORDER], sl_bps)) / 10000.0
            for m in MANDATE_ORDER
        }

    # Golden Step 2
    X_g2 = np.column_stack([D_sl, V_arr, absS_arr, gS_arr])
    b_g2, *_ = np.linalg.lstsq(X_g2, y2, rcond=None)
    sl_bps_g2 = b_g2[:8] + b_g2[8] * (V_fwd - 17.5) + b_g2[9] * abs(S_fwd) + b_g2[10] * g_q4_sl * S_fwd
    s2_golden = _agg_s2(sl_bps_g2)

    # Pooled check
    X_p2 = np.column_stack([D_sl, V_arr, absS_arr, S_arr])
    b_p2 = np.linalg.lstsq(X_p2, y2, rcond=None)[0]
    res_p2 = y2 - X_p2 @ b_p2
    se_p2 = np.sqrt(np.diag((np.sum(res_p2 ** 2) / (n_b - X_p2.shape[1])) * np.linalg.pinv(X_p2.T @ X_p2)))
    pooled_S_tstat = float(b_p2[-1] / se_p2[-1])
    s2_pooled = _agg_s2(b_p2[:8] + b_p2[8] * (V_fwd - 17.5) + b_p2[9] * abs(S_fwd) + b_p2[10] * S_fwd)

    # 14 Defensible Step 2 Variants
    s2_fam = {"gamma_sleeve_fe_ols": s2_golden}

    X_s2q = np.column_stack([D_sl, V_arr, (S_arr / 100.0) ** 2, gS_arr])
    b_s2q = np.linalg.lstsq(X_s2q, y2, rcond=None)[0]
    s2_fam["gamma_quad_S2_ols"] = _agg_s2(b_s2q[:8] + b_s2q[8] * (V_fwd - 17.5) + b_s2q[9] * ((S_fwd / 100.0) ** 2) + b_s2q[10] * g_q4_sl * S_fwd)

    # Constituent FE
    y2_cm = np.array([float(np.mean(y2[c_idx == ci])) for ci in range(len(const_list))])
    gS_cm = np.array([float(np.mean(gS_arr[c_idx == ci])) for ci in range(len(const_list))])
    X_cfe = np.column_stack([V_arr - np.mean(V_arr), absS_arr - np.mean(absS_arr), gS_arr - gS_cm[c_idx]])
    b_cfe = np.linalg.lstsq(X_cfe, y2 - y2_cm[c_idx], rcond=None)[0]
    a_c = y2_cm - (b_cfe[0] * np.mean(V_arr) + b_cfe[1] * np.mean(absS_arr) + b_cfe[2] * gS_cm)
    pred_c = a_c + b_cfe[0] * (V_fwd - 17.5) + b_cfe[1] * abs(S_fwd) + b_cfe[2] * g_q4_c * S_fwd
    s2_fam["gamma_const_fe_ols"] = _agg_s2(np.array([float(np.mean(pred_c[const_sl_idx == s])) for s in range(8)]))

    sl_per = np.zeros(8)
    for s in range(8):
        ms = (s_idx == s)
        bs = np.linalg.lstsq(np.column_stack([np.ones(np.sum(ms)), V_arr[ms], absS_arr[ms], gS_arr[ms]]), y2[ms], rcond=None)[0]
        sl_per[s] = bs[0] + bs[1] * (V_fwd - 17.5) + bs[2] * abs(S_fwd) + bs[3] * g_q4_sl[s] * S_fwd
    s2_fam["gamma_per_sleeve_ols"] = _agg_s2(sl_per)

    b_hub2 = _huber_ols(X_g2, y2, delta=20.0, n_iter=15)
    s2_fam["gamma_sleeve_fe_huber"] = _agg_s2(b_hub2[:8] + b_hub2[8] * (V_fwd - 17.5) + b_hub2[9] * abs(S_fwd) + b_hub2[10] * g_q4_sl * S_fwd)

    X_sat = np.column_stack([D_sl, V_arr, absS_arr, S_arr, g_arr, gS_arr])
    b_sat = np.linalg.lstsq(X_sat, y2, rcond=None)[0]
    s2_fam["gamma_saturated_ols"] = _agg_s2(b_sat[:8] + b_sat[8] * (V_fwd - 17.5) + b_sat[9] * abs(S_fwd) + b_sat[10] * S_fwd + b_sat[11] * g_q4_sl + b_sat[12] * g_q4_sl * S_fwd)

    X_sgn = np.column_stack([D_sl, V_arr, absS_arr, np.sign(g_arr) * S_arr])
    b_sgn = np.linalg.lstsq(X_sgn, y2, rcond=None)[0]
    sgn_q4_sl = np.array([float(np.mean(np.sign(g_q4_c[const_sl_idx == s]))) for s in range(8)])
    s2_fam["gamma_sign_interaction"] = _agg_s2(b_sgn[:8] + b_sgn[8] * (V_fwd - 17.5) + b_sgn[9] * abs(S_fwd) + b_sgn[10] * sgn_q4_sl * S_fwd)

    X_as = np.column_stack([D_sl, V_arr, absS_arr, np.maximum(g_arr, 0.0) * S_arr, np.minimum(g_arr, 0.0) * S_arr])
    b_as = np.linalg.lstsq(X_as, y2, rcond=None)[0]
    gp_q4 = np.array([float(np.mean(np.maximum(g_q4_c[const_sl_idx == s], 0.0))) for s in range(8)])
    gn_q4 = np.array([float(np.mean(np.minimum(g_q4_c[const_sl_idx == s], 0.0))) for s in range(8)])
    s2_fam["gamma_asymmetric_pos_neg"] = _agg_s2(b_as[:8] + b_as[8] * (V_fwd - 17.5) + b_as[9] * abs(S_fwd) + b_as[10] * gp_q4 * S_fwd + b_as[11] * gn_q4 * S_fwd)

    m24 = (q_idx >= 12)
    b_24 = np.linalg.lstsq(X_g2[m24], y2[m24], rcond=None)[0]
    s2_fam["gamma_recent_3y"] = _agg_s2(b_24[:8] + b_24[8] * (V_fwd - 17.5) + b_24[9] * abs(S_fwd) + b_24[10] * g_q4_sl * S_fwd)

    m23 = (q_idx >= 8)
    b_23 = np.linalg.lstsq(X_g2[m23], y2[m23], rcond=None)[0]
    s2_fam["gamma_recent_4y"] = _agg_s2(b_23[:8] + b_23[8] * (V_fwd - 17.5) + b_23[9] * abs(S_fwd) + b_23[10] * g_q4_sl * S_fwd)

    wt_mc = mcap_arr / np.mean(mcap_arr)
    b_wls2 = np.linalg.lstsq(X_g2 * np.sqrt(wt_mc)[:, None], y2 * np.sqrt(wt_mc), rcond=None)[0]
    s2_fam["gamma_mcap_wls"] = _agg_s2(b_wls2[:8] + b_wls2[8] * (V_fwd - 17.5) + b_wls2[9] * abs(S_fwd) + b_wls2[10] * g_q4_sl * S_fwd)

    reg2 = np.eye(X_g2.shape[1]) * 10.0
    reg2[:8, :8] = 0.0
    b_rid2 = np.linalg.solve(X_g2.T @ X_g2 + reg2, X_g2.T @ y2)
    s2_fam["gamma_ridge"] = _agg_s2(b_rid2[:8] + b_rid2[8] * (V_fwd - 17.5) + b_rid2[9] * abs(S_fwd) + b_rid2[10] * g_q4_sl * S_fwd)

    X_allm = np.column_stack([D_sl, V_arr, absS_arr, gS_arr, M_arr - M_mean])
    b_allm = np.linalg.lstsq(X_allm, y2, rcond=None)[0]
    s2_fam["gamma_all_macro_controls"] = _agg_s2(b_allm[:8] + b_allm[8] * (V_fwd - 17.5) + b_allm[9] * abs(S_fwd) + b_allm[10] * g_q4_sl * S_fwd)

    # Quarterly panel aggregation
    cq_y = {}
    cq_V = {}
    cq_absS = {}
    cq_S = {}
    for x in bas_clean:
        key = (x[3], x[1], x[2])
        sv, vv, _ = mac_hist[x[0]]
        cq_y.setdefault(key, []).append(x[4])
        cq_V.setdefault(key, []).append(vv - 17.5)
        cq_absS.setdefault(key, []).append(abs(sv))
        cq_S.setdefault(key, []).append(sv)
    keys_cq = sorted(cq_y.keys())
    D_cq = np.zeros((len(keys_cq), 8))
    for i, (_, _, sl) in enumerate(keys_cq):
        D_cq[i, sl_to_i[sl]] = 1.0
    X_cq = np.column_stack([
        D_cq,
        [np.mean(cq_V[k]) for k in keys_cq],
        [np.mean(cq_absS[k]) for k in keys_cq],
        [gam_map[(k[0], k[1])] * np.mean(cq_S[k]) for k in keys_cq],
    ])
    b_cq = np.linalg.lstsq(X_cq, [np.mean(cq_y[k]) for k in keys_cq], rcond=None)[0]
    s2_fam["gamma_quarterly_panel"] = _agg_s2(b_cq[:8] + b_cq[8] * (V_fwd - 17.5) + b_cq[9] * abs(S_fwd) + b_cq[10] * g_q4_sl * S_fwd)

    # Step 2 Shortcuts & F2 Falsification
    sl_ps_nog = np.zeros(8)
    for s in range(8):
        ms = (s_idx == s)
        bs = np.linalg.lstsq(np.column_stack([np.ones(np.sum(ms)), V_arr[ms], absS_arr[ms], S_arr[ms]]), y2[ms], rcond=None)[0]
        sl_ps_nog[s] = bs[0] + bs[1] * (V_fwd - 17.5) + bs[2] * abs(S_fwd) + bs[3] * S_fwd
    s2_per_sleeve_nog = _agg_s2(sl_ps_nog)
    s2_hist_mean = _agg_s2(np.array([float(np.mean(y2[s_idx == s])) for s in range(8)]))

    tr2 = (q_idx < 16)
    te2 = (q_idx >= 16) & (np.abs(S_arr) > 60.0)
    b_tr2_g = np.linalg.lstsq(X_g2[tr2], y2[tr2], rcond=None)[0]
    b_tr2_p = np.linalg.lstsq(X_p2[tr2], y2[tr2], rcond=None)[0]
    rmse2_g = float(np.sqrt(np.mean((y2[te2] - X_g2[te2] @ b_tr2_g) ** 2)))
    rmse2_p = float(np.sqrt(np.mean((y2[te2] - X_p2[te2] @ b_tr2_p) ** 2)))
    f2_diag = {
        "hi_s_golden_rmse_bps": rmse2_g,
        "hi_s_pooled_rmse_bps": rmse2_p,
        "ratio_pooled": rmse2_p / rmse2_g,
        "pooled_S_tstat": pooled_S_tstat,
        "beta_gamma_hat": float(-b_g2[10]),
        "gamma_V_hat": float(b_g2[8]),
        "kappa_absS_hat": float(b_g2[9]),
        "alpha_sleeve_hat": {SLEEVE_ORDER[i]: float(b_g2[i]) for i in range(8)},
        "q4_sleeve_gamma": {SLEEVE_ORDER[i]: float(g_q4_sl[i]) for i in range(8)},
        "sleeve_2027_bps": {SLEEVE_ORDER[i]: float(sl_bps_g2[i]) for i in range(8)},
        "S_fwd_2027": S_fwd,
        "V_fwd_2027": V_fwd,
    }

    # =========================================================================
    # 3. STEP 3: THREE-CONSUMER VOLATILITY-SURFACE FEED INTERRUPTIONS
    # =========================================================================
    inc_raw = _read_csv(os.path.join(target_dir, "market_data_feed_incidents_2024_2026.csv"))
    seen_inc = set()
    inc_clean = []
    for r in inc_raw:
        iid = r["incident_id"]
        if iid in seen_inc:
            continue
        seen_inc.add(iid)
        inc_clean.append((_parse_date(r["incident_date"]), r["session_window"], r["feed_tier"], float(r["duration_hours"]), r["feed_bus_status"] == "LIVE"))

    # Annual stationary outage hours per feed tier (3-year and 2-year)
    ann_hrs_3y = {t: sum(x[3] for x in inc_clean if x[2] == t) / 3.0 for t in FEED_TIER_ORDER}
    ann_hrs_2y = {t: sum(x[3] for x in inc_clean if x[2] == t and x[0].year >= 2025) / 2.0 for t in FEED_TIER_ORDER}

    # Live incident maps
    live_by_ds_tier = {}
    live_by_day_tier = {}
    for d, sw, ft, dur, is_live in inc_clean:
        if is_live:
            live_by_ds_tier[(d, sw, ft)] = live_by_ds_tier.get((d, sw, ft), 0.0) + dur
            live_by_day_tier[(d, ft)] = live_by_day_tier.get((d, ft), 0.0) + dur

    # Reader 1A: 2026 Randomized Shadow Pilot
    rct_rows = _read_csv(os.path.join(target_dir, "collar_roll_shadow_pilot_2026.csv"))
    rct_tr = np.array([1.0 if r["surface_mode"] == "FALLBACK_HOLD" else 0.0 for r in rct_rows])
    rct_dur = np.array([float(r["window_hours"]) for r in rct_rows])
    rct_nv = np.array([float(r["roll_notional_sgd_m"]) * float(r["session_rv_pct"]) for r in rct_rows])
    rct_y = np.array([float(r["realized_roll_slippage_sgd_k"]) for r in rct_rows])
    X_rct = np.column_stack([np.ones(len(rct_y)), rct_nv, rct_tr * rct_dur])
    r1_rct = float(np.linalg.lstsq(X_rct, rct_y, rcond=None)[0][2])
    r1_rct_diff = float((np.mean(rct_y[rct_tr == 1]) - np.mean(rct_y[rct_tr == 0])) / np.mean(rct_dur[rct_tr == 1]))
    r1_huber = float(_huber_ols(X_rct, rct_y, delta=6.0)[2])

    # Reader 1B: Natural production collar-roll sessions
    r1n_rows = _read_csv(os.path.join(target_dir, "collar_roll_session_executions_2024_2026.csv"))
    r1n_y = np.array([float(r["realized_roll_slippage_sgd_k"]) for r in r1n_rows])
    r1n_nv = np.array([float(r["roll_notional_sgd_m"]) * float(r["session_rv_pct"]) for r in r1n_rows])
    r1n_dur = np.array([live_by_ds_tier.get((_parse_date(r["trade_date"]), r["session_window"], r["active_feed_tier"]), 0.0) for r in r1n_rows])
    r1n_yr = np.array([_parse_date(r["trade_date"]).year for r in r1n_rows])
    r1n_dates = [_parse_date(r["trade_date"]) for r in r1n_rows]
    X_r1n = np.column_stack([np.ones(len(r1n_y)), r1n_nv, r1n_dur])
    r1_nat = float(np.linalg.lstsq(X_r1n, r1n_y, rcond=None)[0][2])

    # Reader 2: Intraday Delta-Hedge Fills (24,000 clean + 220 dups)
    r2_raw = _read_csv(os.path.join(target_dir, "delta_hedge_session_fills_2024_2026.csv"))
    seen_r2 = set()
    r2_clean = []
    for r in r2_raw:
        fid = r["fill_id"]
        if fid in seen_r2:
            continue
        seen_r2.add(fid)
        d = _parse_date(r["trade_date"])
        r2_clean.append((d, r["session_window"], r["active_feed_tier"], float(r["hedge_notional_sgd_m"]) * float(r["session_rv_pct"]), float(r["realized_hedge_slippage_sgd_k"])))

    r2_y_24k = np.array([x[4] for x in r2_clean])
    r2_nv_24k = np.array([x[3] for x in r2_clean])
    r2_dur_24k = np.array([live_by_ds_tier.get((x[0], x[1], x[2]), 0.0) for x in r2_clean])
    X_r2_24k = np.column_stack([np.ones(len(r2_y_24k)), r2_nv_24k, r2_dur_24k])
    r2_ols = float(np.linalg.lstsq(X_r2_24k, r2_y_24k, rcond=None)[0][2] * 8.0)

    # Session-summed Reader 2 (3,000 sessions)
    sess_acc = {}
    for d, sw, ft, nv, slip in r2_clean:
        key = (d, sw, ft)
        if key not in sess_acc:
            sess_acc[key] = [0.0, 0.0]
        sess_acc[key][0] += nv
        sess_acc[key][1] += slip
    sess_keys = sorted(sess_acc.keys())
    r2_sy = np.array([sess_acc[k][1] for k in sess_keys])
    r2_snv = np.array([sess_acc[k][0] for k in sess_keys])
    r2_sdur = np.array([live_by_ds_tier.get(k, 0.0) for k in sess_keys])
    r2_syr = np.array([k[0].year for k in sess_keys])
    X_r2_s = np.column_stack([np.ones(len(r2_sy)), r2_snv, r2_sdur])
    b_r2_s = np.linalg.lstsq(X_r2_s, r2_sy, rcond=None)[0]
    r2_sess_ols = float(b_r2_s[2])
    r2_huber = float(_huber_ols(X_r2_s, r2_sy, delta=6.0)[2])
    r2_2y = float(np.linalg.lstsq(X_r2_s[r2_syr >= 2025], r2_sy[r2_syr >= 2025], rcond=None)[0][2])

    # Within-day matched Reader 2
    res_r2 = r2_sy - (b_r2_s[0] + b_r2_s[1] * r2_snv)
    by_day_r2 = {}
    for i, k in enumerate(sess_keys):
        by_day_r2.setdefault(k[0], []).append((r2_sdur[i], res_r2[i]))
    diffs_r2, durs_r2 = [], []
    for d, items in by_day_r2.items():
        non_o = [v for dur, v in items if dur == 0.0]
        o_it = [(dur, v) for dur, v in items if dur > 0.0]
        if non_o and o_it:
            base = float(np.mean(non_o))
            for dur, v in o_it:
                diffs_r2.append(v - base)
                durs_r2.append(dur)
    r2_matched = float(np.sum(diffs_r2) / np.sum(durs_r2))

    # Reader 3: CCP Variation Margin Ledger (2,250 rows, T+1 morning settlement!)
    r3_rows = _read_csv(os.path.join(target_dir, "ccp_variation_margin_ledger_2024_2026.csv"))
    days_sorted_3 = sorted({_parse_date(r["settlement_date"]) for r in r3_rows})
    prev_bday = {days_sorted_3[i]: days_sorted_3[i - 1] for i in range(1, len(days_sorted_3))}

    day_acc3 = {}
    for r in r3_rows:
        d = _parse_date(r["settlement_date"])
        ft = r["active_feed_tier"]
        nv = float(r["portfolio_notional_sgd_m"]) * float(r["prior_day_vol_pct"])
        ad = float(r["variation_margin_addon_sgd_k"])
        if d not in day_acc3:
            day_acc3[d] = [ft, 0.0, 0.0]
        day_acc3[d][1] += nv
        day_acc3[d][2] += ad

    d3_valid = days_sorted_3[1:]
    r3_dy = np.array([day_acc3[d][2] for d in d3_valid])
    r3_dnv = np.array([day_acc3[d][1] for d in d3_valid])
    r3_lag_dur = np.array([live_by_day_tier.get((prev_bday[d], day_acc3[d][0]), 0.0) for d in d3_valid])
    r3_same_dur = np.array([sum(dur for (dd, _ft), dur in live_by_day_tier.items() if dd == d) for d in d3_valid])
    r3_dyr = np.array([d.year for d in d3_valid])

    X_r3 = np.column_stack([np.ones(len(r3_dy)), r3_dnv, r3_lag_dur])
    b_r3 = np.linalg.lstsq(X_r3, r3_dy, rcond=None)[0]
    r3_ols = float(b_r3[2])
    r3_huber = float(_huber_ols(X_r3, r3_dy, delta=8.0)[2])
    r3_2y = float(np.linalg.lstsq(X_r3[r3_dyr >= 2025], r3_dy[r3_dyr >= 2025], rcond=None)[0][2])

    # Account-level Reader 3 OLS
    r3_acc_rows = [r for r in r3_rows if _parse_date(r["settlement_date"]) in prev_bday]
    r3_ay = np.array([float(r["variation_margin_addon_sgd_k"]) for r in r3_acc_rows])
    r3_anv = np.array([float(r["portfolio_notional_sgd_m"]) * float(r["prior_day_vol_pct"]) for r in r3_acc_rows])
    r3_adur = np.array([live_by_day_tier.get((prev_bday[_parse_date(r["settlement_date"])], r["active_feed_tier"]), 0.0) for r in r3_acc_rows])
    r3_acc_ols = float(np.linalg.lstsq(np.column_stack([np.ones(len(r3_ay)), r3_anv, r3_adur]), r3_ay, rcond=None)[0][2] * 3.0)

    res_r3 = r3_dy - (b_r3[0] + b_r3[1] * r3_dnv)
    o3 = r3_lag_dur > 0
    r3_matched = float((np.mean(res_r3[o3]) - np.mean(res_r3[~o3])) / np.mean(r3_lag_dur[o3]))

    # Same-day check on Reader 3 (naive shortcut verification)
    X_r3_same = np.column_stack([np.ones(len(r3_dy)), r3_dnv, r3_same_dur])
    b_r3_s = np.linalg.lstsq(X_r3_same, r3_dy, rcond=None)[0]
    se_r3_s = np.sqrt(np.diag((np.sum((r3_dy - X_r3_same @ b_r3_s) ** 2) / (len(r3_dy) - 3)) * np.linalg.pinv(X_r3_same.T @ X_r3_same)))
    same_day_r3_tstat = float(b_r3_s[2] / se_r3_s[2])

    def _agg_s3(rate, hmap):
        return {m: hmap[mandate_feed[m]] * rate / 1000.0 for m in MANDATE_ORDER}

    golden_rate_s3 = r1_rct + r2_ols + r3_ols
    s3_golden = _agg_s3(golden_rate_s3, ann_hrs_3y)
    s3_rct_only = _agg_s3(r1_rct, ann_hrs_3y)
    s3_r1_r2 = _agg_s3(r1_rct + r2_ols, ann_hrs_3y)

    s3_fam = {
        "rct_sess_t1_ols_3y": s3_golden,
        "nat_r1_sess_t1_ols": _agg_s3(r1_nat + r2_ols + r3_ols, ann_hrs_3y),
        "rct_diff_sess_t1_ols": _agg_s3(r1_rct_diff + r2_ols + r3_ols, ann_hrs_3y),
        "all_huber_3y": _agg_s3(r1_huber + r2_huber + r3_huber, ann_hrs_3y),
        "sess_sum_acc_t1": _agg_s3(r1_rct + r2_sess_ols + r3_acc_ols, ann_hrs_3y),
        "matched_r2_r3": _agg_s3(r1_rct + r2_matched + r3_matched, ann_hrs_3y),
        "nat_r1_matched_r2_r3": _agg_s3(r1_nat + r2_matched + r3_matched, ann_hrs_3y),
        "pooled_r1_nat_rct": _agg_s3(0.5 * (r1_rct + r1_nat) + r2_ols + r3_ols, ann_hrs_3y),
        "recent_2y_rates_3y_hrs": _agg_s3(r1_rct + r2_2y + r3_2y, ann_hrs_3y),
        "recent_2y_hrs": _agg_s3(golden_rate_s3, ann_hrs_2y),
        "huber_r2_ols_r3": _agg_s3(r1_rct + r2_huber + r3_ols, ann_hrs_3y),
        "ols_r2_huber_r3": _agg_s3(r1_rct + r2_ols + r3_huber, ann_hrs_3y),
        "matched_r2_huber_r3": _agg_s3(r1_rct + r2_matched + r3_huber, ann_hrs_3y),
        "nat_r1_huber_r2_r3": _agg_s3(r1_nat + r2_huber + r3_huber, ann_hrs_3y),
    }

    # F3 2026 held-out 3-reader outage-day RMSE
    tr_r1 = (r1n_yr < 2026)
    b1_tr = np.linalg.lstsq(X_r1n[tr_r1], r1n_y[tr_r1], rcond=None)[0]
    b2_tr = np.linalg.lstsq(X_r2_s[r2_syr < 2026], r2_sy[r2_syr < 2026], rcond=None)[0]
    b3_tr = np.linalg.lstsq(X_r3[r3_dyr < 2026], r3_dy[r3_dyr < 2026], rcond=None)[0]

    r1_ex_by_d = {}
    for i, d in enumerate(r1n_dates):
        r1_ex_by_d[d] = r1_ex_by_d.get(d, 0.0) + (r1n_y[i] - (b1_tr[0] + b1_tr[1] * r1n_nv[i]))
    r2_ex_by_d = {}
    for i, k in enumerate(sess_keys):
        r2_ex_by_d[k[0]] = r2_ex_by_d.get(k[0], 0.0) + (r2_sy[i] - (b2_tr[0] + b2_tr[1] * r2_snv[i]))
    r3_ex_by_prevd = {}
    for i, d in enumerate(d3_valid):
        r3_ex_by_prevd[prev_bday[d]] = r3_dy[i] - (b3_tr[0] + b3_tr[1] * r3_dnv[i])

    live_day_tot = {}
    for (d, _ft), dur in live_by_day_tier.items():
        live_day_tot[d] = live_day_tot.get(d, 0.0) + dur

    obs_3r_26, hrs_26 = [], []
    for d in sorted(live_day_tot.keys()):
        if d.year == 2026 and d in r3_ex_by_prevd:
            obs_3r_26.append(r1_ex_by_d[d] + r2_ex_by_d[d] + r3_ex_by_prevd[d])
            hrs_26.append(live_day_tot[d])
    obs_3r_26 = np.array(obs_3r_26)
    hrs_26 = np.array(hrs_26)
    rate_3r_tr = r1_rct + float(b2_tr[2]) + float(b3_tr[2])
    rate_2r_tr = r1_rct + float(b2_tr[2])
    rmse3_g = float(np.sqrt(np.mean((obs_3r_26 - rate_3r_tr * hrs_26) ** 2)))
    rmse3_rct = float(np.sqrt(np.mean((obs_3r_26 - r1_rct * hrs_26) ** 2)))
    rmse3_r12 = float(np.sqrt(np.mean((obs_3r_26 - rate_2r_tr * hrs_26) ** 2)))

    f3_diag = {
        "golden_rmse_k": rmse3_g,
        "rct_only_rmse_k": rmse3_rct,
        "r1_r2_rmse_k": rmse3_r12,
        "ratio_rct": rmse3_rct / rmse3_g,
        "ratio_r12": rmse3_r12 / rmse3_g,
        "r1_rct_k_hr": r1_rct,
        "r1_nat_k_hr": r1_nat,
        "r2_sess_k_hr": r2_ols,
        "r3_t1_k_hr": r3_ols,
        "total_3reader_k_hr": golden_rate_s3,
        "same_day_r3_tstat": same_day_r3_tstat,
        "ann_hrs_3y": ann_hrs_3y,
        "ann_hrs_2y": ann_hrs_2y,
    }

    # =========================================================================
    # 4. COMBINE, BANDS, & FULL 2,744-COMBINATION CARTESIAN ROBUSTNESS
    # =========================================================================
    def _tot(c1, c2, c3):
        return {m: fixed_fees[m] + c1[m] + c2[m] + c3[m] for m in MANDATE_ORDER}

    gold_tot = _tot(s1_golden, s2_golden, s3_golden)
    ranking = sorted(MANDATE_ORDER, key=lambda m: gold_tot[m])
    winner = ranking[0]
    runner_up = ranking[1]
    golden_margin = gold_tot[runner_up] - gold_tot[winner]

    flips = 0
    min_cart_margin = 1e9
    for c1, c2, c3 in itertools.product(s1_fam.values(), s2_fam.values(), s3_fam.values()):
        t = _tot(c1, c2, c3)
        ord_m = sorted(MANDATE_ORDER, key=lambda m: t[m])
        if ord_m[0] != winner:
            flips += 1
        mg = t[ord_m[1]] - t[winner]
        if mg < min_cart_margin:
            min_cart_margin = mg

    def _band(g, vals):
        lo_f, hi_f = min(vals), max(vals)
        pad = 0.25 * (hi_f - lo_f)
        lo = min(lo_f - pad, g * 0.97)
        hi = max(hi_f + pad, g * 1.03)
        return [round(lo, 4), round(hi, 4)]

    bands = {
        "S1": {m: _band(s1_golden[m], [d[m] for d in s1_fam.values()]) for m in MANDATE_ORDER},
        "S2": {m: _band(s2_golden[m], [d[m] for d in s2_fam.values()]) for m in MANDATE_ORDER},
        "S3": {m: _band(s3_golden[m], [d[m] for d in s3_fam.values()]) for m in MANDATE_ORDER},
    }

    # Shortcut totals for comparison tables
    reflex_tot = _tot(s1_iso, s2_pooled, s3_rct_only)
    rigorous_tot = _tot(s1_har_iso, s2_per_sleeve_nog, s3_rct_only)
    direct_tot = _tot(s1_month, s2_hist_mean, s3_rct_only)
    drop_s1_tot = _tot(s1_iso, s2_golden, s3_golden)
    drop_s2_tot = _tot(s1_golden, s2_pooled, s3_golden)
    drop_s3_tot = _tot(s1_golden, s2_golden, s3_rct_only)
    drop_s3_r12_tot = _tot(s1_golden, s2_golden, s3_r1_r2)

    return {
        "task": "ag_task1",
        "architecture": "v4",
        "organization": "Telok Ayer Endowment Foundation",
        "endowment_notional_sgd_m": notional_m,
        "recommended_mandate": winner,
        "runner_up_mandate": runner_up,
        "golden_margin_sgd_m": round(golden_margin, 6),
        "ranking": ranking,
        "hygiene": {
            "binding_proposals": len(binding_terms),
            "withdrawn_proposals_excluded": len(withdrawn_terms),
            "rv_raw_rows": len(rv_raw),
            "rv_clean_rows": len(rv_clean),
            "basis_raw_rows": len(bas_raw),
            "basis_clean_rows": len(bas_clean),
            "basis_decimal_pct_converted": n_dec_converted,
            "gamma_rows": len(gam_rows),
            "incidents_raw_rows": len(inc_raw),
            "incidents_clean_rows": len(inc_clean),
            "delta_fills_raw_rows": len(r2_raw),
            "delta_fills_clean_rows": len(r2_clean),
            "ccp_margin_rows": len(r3_rows),
        },
        "mandates": {
            m: {
                "rank": ranking.index(m) + 1,
                "fixed_fee_sgd_m": round(fixed_fees[m], 6),
                "var_notional_mult": var_notional[m],
                "scheduled_trading_days_2027": len(mandate_2027_days[m]),
                "designated_feed_tier": mandate_feed[m],
                "var_carry_2027_sgd_m": round(s1_golden[m], 6),
                "skew_basis_2027_sgd_m": round(s2_golden[m], 6),
                "feed_drag_2027_sgd_m": round(s3_golden[m], 6),
                "total_cost_2027_sgd_m": round(gold_tot[m], 6),
                "total_cost_bps": round(gold_tot[m] / notional_m * 10000.0, 2),
                "margin_vs_winner_sgd_m": round(gold_tot[m] - gold_tot[winner], 6),
                "var_carry_band": bands["S1"][m],
                "skew_basis_band": bands["S2"][m],
                "feed_drag_band": bands["S3"][m],
                "var_carry_iso_shortcut": round(s1_iso[m], 6),
                "skew_basis_pooled_shortcut": round(s2_pooled[m], 6),
                "feed_drag_rct_shortcut": round(s3_rct_only[m], 6),
                "total_reflex_shortcut": round(reflex_tot[m], 6),
                "total_rigorous_shortcut": round(rigorous_tot[m], 6),
            }
            for m in MANDATE_ORDER
        },
        "step1": f1_diag,
        "step2": f2_diag,
        "step3": f3_diag,
        "cartesian": {
            "total_combinations": len(s1_fam) * len(s2_fam) * len(s3_fam),
            "flips": flips,
            "min_margin_sgd_m": round(min_cart_margin, 6),
            "s1_variants": {k: {m: round(v[m], 6) for m in MANDATE_ORDER} for k, v in s1_fam.items()},
            "s2_variants": {k: {m: round(v[m], 6) for m in MANDATE_ORDER} for k, v in s2_fam.items()},
            "s3_variants": {k: {m: round(v[m], 6) for m in MANDATE_ORDER} for k, v in s3_fam.items()},
        },
        "shortcuts": {
            "reflex_winner": min(MANDATE_ORDER, key=lambda m: reflex_tot[m]),
            "rigorous_winner": min(MANDATE_ORDER, key=lambda m: rigorous_tot[m]),
            "direct_winner": min(MANDATE_ORDER, key=lambda m: direct_tot[m]),
            "drop_s1_winner": min(MANDATE_ORDER, key=lambda m: drop_s1_tot[m]),
            "drop_s2_winner": min(MANDATE_ORDER, key=lambda m: drop_s2_tot[m]),
            "drop_s3_winner": min(MANDATE_ORDER, key=lambda m: drop_s3_tot[m]),
            "drop_s3_r12_winner": min(MANDATE_ORDER, key=lambda m: drop_s3_r12_tot[m]),
            "drop_s1_totals": {m: round(drop_s1_tot[m], 6) for m in MANDATE_ORDER},
            "drop_s2_totals": {m: round(drop_s2_tot[m], 6) for m in MANDATE_ORDER},
            "drop_s3_totals": {m: round(drop_s3_tot[m], 6) for m in MANDATE_ORDER},
            "drop_s3_r12_totals": {m: round(drop_s3_r12_tot[m], 6) for m in MANDATE_ORDER},
            "s1_har_iso": {m: round(s1_har_iso[m], 6) for m in MANDATE_ORDER},
            "s1_fourier": {m: round(s1_fourier[m], 6) for m in MANDATE_ORDER},
            "s1_month": {m: round(s1_month[m], 6) for m in MANDATE_ORDER},
            "s2_per_sleeve_nog": {m: round(s2_per_sleeve_nog[m], 6) for m in MANDATE_ORDER},
            "s2_hist_mean": {m: round(s2_hist_mean[m], 6) for m in MANDATE_ORDER},
            "s3_r1_r2": {m: round(s3_r1_r2[m], 6) for m in MANDATE_ORDER},
        },
        "graded_figures": {
            "S1_Straits": round(s1_golden["Straits Calendar Collar"], 6),
            "S1_Harbour": round(s1_golden["Harbour Dispersion Overlay"], 6),
            "S2_Marina": round(s2_golden["Marina Variance Shield"], 6),
            "S2_Harbour": round(s2_golden["Harbour Dispersion Overlay"], 6),
            "S3_Equatorial": round(s3_golden["Equatorial Dynamic Corridor"], 6),
            "S3_Harbour": round(s3_golden["Harbour Dispersion Overlay"], 6),
        },
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    res = run_analysis(os.path.join(os.path.dirname(here), "target"))
    print(res["recommended_mandate"], res["golden_margin_sgd_m"], res["cartesian"]["flips"])
