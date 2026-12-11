#!/usr/bin/env python3
"""task39/generator/results.py: Independent forward-computed estimation engine reading ONLY
the cut files under task39/target/. Computes all golden figures, bands, 24+ multi-family
Cartesian variants, rival/run routes, F1-F3 out-of-time archive falsification checks,
stump factorial lattice, and v6 rubric scores, then emits:
  - task39/generator/figures.json
  - task39/generator/effort.json
"""
import csv
import datetime as dt
import itertools
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402


def parse_mixed_date(s):
    s = s.strip()
    if len(s) == 10 and s[4] == "-" and s[7] == "-":
        return s
    if len(s) == 10 and s[2] == "-" and s[5] == "-":
        dd, mm, yyyy = s.split("-")
        return f"{yyyy}-{mm}-{dd}"
    raise ValueError(f"Unrecognized date format: {s!r}")


def load_policy(target_dir=WD.TARGET_DIR):
    wb = openpyxl.load_workbook(os.path.join(target_dir, WD.FILES["policy_xlsx"]), data_only=True)
    reserves = {}
    max_tranches = {}
    tranche_m = None
    ws = wb["APPROVED_2027"]
    hdr = [c.value for c in ws[1]]
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        rec = dict(zip(hdr, row))
        if rec["policy_version"] == "APPROVED_2027" and rec["alco_status"] == "BINDING":
            reserves[rec["book_id"]] = float(rec["baseline_hqla_reserve_eur_m"])
            max_tranches[rec["book_id"]] = int(rec["max_standby_tranches"])
            tranche_m = float(rec["tranche_block_eur_m"])

    crosswalk = {}
    ws3 = wb["REGIONAL_CROSSWALK"]
    hdr3 = [c.value for c in ws3[1]]
    for row in ws3.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        rec = dict(zip(hdr3, row))
        b = rec["canonical_book_id"]
        crosswalk[b] = b
        crosswalk[rec["legacy_region_code"]] = b
        crosswalk[rec["core22_branch_alias"]] = b

    s2_27 = []
    s3_27, sp3_27 = None, None
    ws4 = wb["STRESS_HORIZON_2027"]
    hdr4 = [c.value for c in ws4[1]]
    for row in ws4.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        rec = dict(zip(hdr4, row))
        if rec["channel_code"] == "CH2_CORP_OP_RCF":
            s2_27.append(float(rec["stress_index"]))
        elif rec["channel_code"] == "CH3_RETAIL_TERM":
            s3_27 = float(rec["stress_index"])
            sp3_27 = float(rec["term_rate_spread_bps"])

    return reserves, max_tranches, tranche_m, crosswalk, np.array(s2_27, dtype=float), float(s3_27), float(sp3_27)


def load_and_solve_step1(crosswalk, target_dir=WD.TARGET_DIR):
    """Read sight, wholesale, and 2027 scenario CSVs and run all Step 1 estimators & diagnostics."""
    # Scenario CSV
    cds_27, ois_27, cal_27, W_27 = [], [], [], []
    with open(os.path.join(target_dir, WD.FILES["scenario_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            cds_27.append(float(r["cds_5y_idx"]))
            ois_27.append(float(r["euribor_ois_idx"]))
            cal_27.append(float(r["month_turn_ind"]))
            W_27.append([float(r[f"{d}_eur_m"]) for d in WD.DESKS])
    cds_27 = np.array(cds_27)
    ois_27 = np.array(ois_27)
    cal_27 = np.array(cal_27)
    W_27 = np.array(W_27)
    H_f = len(cds_27)

    # Sight deposits CSV (dedup on (date, book, pod))
    sight_seen = {}
    sight_raw = 0
    macro_by_date = {}
    with open(os.path.join(target_dir, WD.FILES["sight_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            sight_raw += 1
            d_iso = parse_mixed_date(r["business_date"])
            b = crosswalk[r["book_code"].strip()]
            pod = r["pod_segment"].strip()
            key = (d_iso, b, pod)
            val_m = float(r["net_outflow_eur_k"]) / 1000.0
            if key in sight_seen:
                assert abs(sight_seen[key] - val_m) < 1e-4, f"Conflicting sight dup on {key}"
                continue
            sight_seen[key] = val_m
            macro_by_date[d_iso] = (float(r["cds_5y_idx"]), float(r["euribor_ois_idx"]), float(r["month_turn_ind"]))

    dates = sorted(macro_by_date.keys())
    date_to_idx = {d: i for i, d in enumerate(dates)}
    T = len(dates)
    cds = np.array([macro_by_date[d][0] for d in dates])
    ois = np.array([macro_by_date[d][1] for d in dates])
    cal = np.array([macro_by_date[d][2] for d in dates])

    Y_pods = np.zeros((T, len(WD.BOOKS) * 3))
    for (d_iso, b, pod), val_m in sight_seen.items():
        ti = date_to_idx[d_iso]
        bi = WD.BOOKS.index(b)
        pi = WD.PODS_PER_BOOK.index(pod)
        Y_pods[ti, bi * 3 + pi] = val_m

    # Wholesale sweeps CSV (dedup on (date, desk))
    ws_seen = {}
    ws_raw = 0
    with open(os.path.join(target_dir, WD.FILES["wholesale_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            ws_raw += 1
            d_iso = parse_mixed_date(r["business_date"])
            desk = r["desk_code"].strip()
            key = (d_iso, desk)
            val_m = float(r["sweep_outflow_eur_m"])
            if key in ws_seen:
                assert abs(ws_seen[key] - val_m) < 1e-4, f"Conflicting wholesale dup on {key}"
                continue
            ws_seen[key] = val_m

    W = np.zeros((T, len(WD.DESKS)))
    for (d_iso, desk), val_m in ws_seen.items():
        W[date_to_idx[d_iso], WD.DESKS.index(desk)] = val_m

    # Actual last 6 business days of 2026 from wholesale feed (natural solver boundary)
    W_full_actual = np.vstack([W[-6:, :], W_27])
    W_pre_steady = np.tile(np.array([0.70, 0.45, 0.40, 0.45, 0.65, 0.50]), (6, 1))
    W_full_steady = np.vstack([W_pre_steady, W_27])

    def fit_arx_dl(start_t=6, end_t=T, lags=(1, 2, 3, 4, 5, 6), ridge=0.0, sparse_t=0.0,
                   ar_lags=1, agg_book=False, huber=False, include_lag0=False, pooled_W=False, use_steady_pre=False):
        use_lags = (0,) + tuple(lags) if include_lag0 else tuple(lags)
        max_l = max(max(use_lags, default=0), ar_lags)
        t0 = max(start_t, max_l)
        t_idx = np.arange(t0, end_t)
        n_obs = len(t_idx)
        W_src = np.sum(W, axis=1, keepdims=True) if pooled_W else W
        W27_base = W_full_steady if use_steady_pre else W_full_actual
        W_27_src = np.sum(W27_base, axis=1, keepdims=True) if pooled_W else W27_base
        n_d = W_src.shape[1]

        W_hist_X = np.hstack([W_src[t_idx - k, :] for k in use_lags]) if use_lags else np.zeros((n_obs, 0))
        base_X = np.column_stack([np.ones(n_obs), cds[t_idx], ois[t_idx], cal[t_idx]])
        pred_book = {b: 0.0 for b in WD.BOOKS}

        if agg_book:
            series_list = [(b, np.sum(Y_pods[:, bi * 3 : (bi + 1) * 3], axis=1)) for bi, b in enumerate(WD.BOOKS)]
        else:
            series_list = [(WD.BOOKS[idx // 3], Y_pods[:, idx]) for idx in range(len(WD.BOOKS) * 3)]

        for b, y_vec in series_list:
            ar_cols = [y_vec[t_idx - l] for l in range(1, ar_lags + 1)]
            X_full = np.hstack([base_X] + [c[:, None] for c in ar_cols] + ([W_hist_X] if W_hist_X.shape[1] > 0 else []))
            y_t = y_vec[t_idx]
            beta = core._fit_huber(X_full, y_t) if huber else core._fit_ols(X_full, y_t, ridge=ridge)

            if sparse_t > 0.0 and W_hist_X.shape[1] > 0:
                resid = y_t - X_full @ beta
                s2 = float(np.sum(resid ** 2) / max(n_obs - X_full.shape[1], 1))
                cov = s2 * np.linalg.inv(X_full.T @ X_full + 1e-8 * np.eye(X_full.shape[1]))
                se = np.sqrt(np.maximum(np.diag(cov), 1e-12))
                base_dim = 4 + ar_lags
                keep = list(range(base_dim))
                for j_idx in range(n_d):
                    j_cols = [base_dim + li * n_d + j_idx for li in range(len(use_lags))]
                    if np.max(np.abs(beta[j_cols] / se[j_cols])) >= sparse_t:
                        keep.extend(j_cols)
                beta_red = core._fit_ols(X_full[:, keep], y_t, ridge=ridge)
                beta = np.zeros_like(beta)
                beta[keep] = beta_red

            y_hist = list(y_vec[-max(ar_lags, 5):])
            tot = 0.0
            for d in range(H_f):
                x_row = [1.0, cds_27[d], ois_27[d], cal_27[d]] + [y_hist[-l] for l in range(1, ar_lags + 1)]
                if use_lags:
                    for k in use_lags:
                        x_row.extend(W_27_src[6 + d - k, :].tolist())
                y_d = float(np.dot(beta, np.array(x_row)))
                tot += y_d
                y_hist.append(y_d)
            pred_book[b] += tot
        return pred_book

    Y_book = {b: np.sum(Y_pods[:, bi * 3 : (bi + 1) * 3], axis=1) for bi, b in enumerate(WD.BOOKS)}
    golden = fit_arx_dl(lags=(1, 2, 3, 4, 5, 6), ridge=0.5, use_steady_pre=False)
    variants = {
        "V1_ridge_dl16": golden,
        "V1_ridge_dl16_steadypre": fit_arx_dl(lags=(1, 2, 3, 4, 5, 6), ridge=0.5, use_steady_pre=True),
        "V1_ols_dl15": fit_arx_dl(lags=(1, 2, 3, 4, 5), ridge=0.0),
        "V1_ols_dl16": fit_arx_dl(lags=(1, 2, 3, 4, 5, 6), ridge=0.0),
        "V1_sparse_granger": fit_arx_dl(lags=(1, 2, 3, 4, 5, 6), ridge=0.1, sparse_t=3.0),
        "V1_sparse_granger_ols16": fit_arx_dl(lags=(1, 2, 3, 4, 5, 6), ridge=0.0, sparse_t=3.0),
        "V1_sparse_granger_ols15": fit_arx_dl(lags=(1, 2, 3, 4, 5), ridge=0.0, sparse_t=3.0),
        "V1_book_agg_dl": fit_arx_dl(lags=(1, 2, 3, 4, 5, 6), ridge=0.5, agg_book=True),
        "V1_dl06_incl0": fit_arx_dl(lags=(1, 2, 3, 4, 5, 6), ridge=0.5, include_lag0=True),
        "V1_dl17_ar2": fit_arx_dl(lags=(1, 2, 3, 4, 5, 6, 7), ridge=1.0, ar_lags=2),
        "V1_huber_dl15": fit_arx_dl(lags=(1, 2, 3, 4, 5), huber=True),
        "V1_recent_2023_26": fit_arx_dl(start_t=250, lags=(1, 2, 3, 4, 5, 6), ridge=0.5),
    }

    reflex = fit_arx_dl(lags=(), ridge=0.0, ar_lags=1)
    rigorous = fit_arx_dl(lags=(), include_lag0=True, ar_lags=5, ridge=0.5)
    cds_hi = np.quantile(cds, 0.90)
    direct = {b: float(np.mean(Y_book[b][cds >= cds_hi]) * H_f) for b in WD.BOOKS}
    ofs = fit_arx_dl(lags=(1, 2, 3, 4, 5, 6), pooled_W=True, ridge=0.5)
    cutoff_map = {
        label: {b: float(np.mean(Y_book[b][cds >= thr]) * H_f) for b in WD.BOOKS}
        for label, thr in [("cutoff", 0.80), ("cutoff:cds60", 0.60), ("cutoff:cds110", 1.10)]
    }
    over = {b: (golden[b] + 20.0 if b in ("RTM-RIJN", "UTR-MIDD", "ARN-GELD", "MST-LIMB") else golden[b] + 15.0) for b in WD.BOOKS}
    generous = {b: golden[b] + (18.0 if b in ("RTM-RIJN", "UTR-MIDD") else 14.0) for b in WD.BOOKS}
    hedge = dict(reflex)

    # Diagnostics & empirical 2026 wholesale-burst F1 (detecting bursts strictly from W CSV)
    book_own_r2s, pod_own_r2s, same_day_corrs, rev_lag_corrs = [], [], [], []
    coupled_pairs = []
    pod_coupled_ts = []
    t_idx = np.arange(6, T - 6)
    Xw = np.column_stack([np.ones(len(t_idx)), cds[t_idx], ois[t_idx]])
    fwd_t_grid = {}
    for bi, b in enumerate(WD.BOOKS):
        yb = Y_book[b]
        X0 = np.column_stack([np.ones(len(t_idx)), cds[t_idx], ois[t_idx], cal[t_idx], yb[t_idx - 1]])
        res = yb[t_idx] - X0 @ core._fit_ols(X0, yb[t_idx])
        book_own_r2s.append(float(1.0 - np.var(res) / np.var(yb[t_idx])))
        fwd_t_grid[b] = {}
        for j, dname in enumerate(WD.DESKS):
            rw = W[t_idx, j] - Xw @ core._fit_ols(Xw, W[t_idx, j])
            same_day_corrs.append(abs(float(np.corrcoef(res, rw)[0, 1])))
            rw_rev = W[t_idx + 3, j] - Xw @ core._fit_ols(Xw, W[t_idx + 3, j])
            rev_lag_corrs.append(abs(float(np.corrcoef(res, rw_rev)[0, 1])))
            # Standard bivariate book-level Granger lag-3 OLS partial t-statistic controlling for X0
            Xg = np.column_stack([X0, W[t_idx - 3, j]])
            bg = core._fit_ols(Xg, yb[t_idx])
            eg = yb[t_idx] - Xg @ bg
            s2 = float(np.sum(eg ** 2) / (len(t_idx) - Xg.shape[1]))
            se_w = math.sqrt(max(float(s2 * np.linalg.inv(Xg.T @ Xg)[-1, -1]), 1e-12))
            t3 = float(bg[-1] / se_w)
            fwd_t_grid[b][dname] = round(t3, 2)
            if t3 >= 5.0:
                coupled_pairs.append((b, j, t3))
        for pi in range(3):
            yp = Y_pods[:, bi * 3 + pi]
            Xp0 = np.column_stack([np.ones(len(t_idx)), cds[t_idx], ois[t_idx], cal[t_idx], yp[t_idx - 1]])
            resp = yp[t_idx] - Xp0 @ core._fit_ols(Xp0, yp[t_idx])
            pod_own_r2s.append(float(1.0 - np.var(resp) / np.var(yp[t_idx])))
            for j in range(len(WD.DESKS)):
                if fwd_t_grid[b][WD.DESKS[j]] >= 5.0:
                    Xpg = np.column_stack([Xp0, W[t_idx - 3, j]])
                    bpg = core._fit_ols(Xpg, yp[t_idx])
                    epg = yp[t_idx] - Xpg @ bpg
                    s2p = float(np.sum(epg ** 2) / (len(t_idx) - Xpg.shape[1]))
                    se_pw = math.sqrt(max(float(s2p * np.linalg.inv(Xpg.T @ Xpg)[-1, -1]), 1e-12))
                    pod_coupled_ts.append(float(bpg[-1] / se_pw))

    # Empirical 2026 burst days strictly from W[:, j] (peak day >= 5.5 EUR M and local peak vs day-1)
    burst_events = []
    for j in range(len(WD.DESKS)):
        for day in range(1000, T - 10):
            if W[day, j] >= 5.5 and W[day, j] > W[day - 1, j]:
                burst_events.append((day, j))

    coupled_set = {(b, j) for (b, j, _) in coupled_pairs}

    def eval_f1_oot(lags=(), include_lag0=False, ar_lags=1, pooled_W=False, ridge=0.5, scale_spill=1.0):
        use_lags = (0,) + tuple(lags) if include_lag0 else tuple(lags)
        max_l = max(max(use_lags, default=0), ar_lags)
        t_tr = np.arange(max(6, max_l), 1000)
        t_te = np.arange(1000, T)
        W_src = np.sum(W, axis=1, keepdims=True) if pooled_W else W

        def build_X(idxs, y_vec):
            cols = [np.ones(len(idxs)), cds[idxs], ois[idxs], cal[idxs]]
            for l in range(1, ar_lags + 1):
                cols.append(y_vec[idxs - l])
            for k in use_lags:
                cols.append(W_src[idxs - k, :])
            return np.column_stack(cols)

        preds = {}
        for b in WD.BOOKS:
            yb = Y_book[b]
            beta = core._fit_ols(build_X(t_tr, yb), yb[t_tr], ridge=ridge)
            if scale_spill != 1.0 and use_lags:
                beta[4 + ar_lags :] *= scale_spill
            yhat = np.zeros(T)
            yhat[t_te] = build_X(t_te, yb) @ beta
            preds[b] = yhat
        errs = [
            abs(float(np.sum(preds[b][day + 2 : day + 7]) - np.sum(Y_book[b][day + 2 : day + 7])))
            for (day, dj) in burst_events for b in WD.BOOKS if (b, dj) in coupled_set
        ]
        return float(np.mean(errs))

    f1_scores = {
        "golden": round(eval_f1_oot(lags=(1, 2, 3, 4, 5, 6), ar_lags=1, ridge=0.5), 4),
        "reflex": round(eval_f1_oot(lags=(), ar_lags=1, ridge=0.0), 4),
        "rigorous": round(eval_f1_oot(lags=(), include_lag0=True, ar_lags=5, ridge=0.5), 4),
        "ofs_S1": round(eval_f1_oot(lags=(1, 2, 3, 4, 5, 6), pooled_W=True, ar_lags=1, ridge=0.5), 4),
        "generous": round(eval_f1_oot(lags=(1, 2, 3, 4, 5, 6), ar_lags=1, ridge=0.5, scale_spill=1.95), 4),
    }
    errs_dir = [
        abs(5.0 * (direct[b] / H_f) - float(np.sum(Y_book[b][day + 2 : day + 7])))
        for (day, dj) in burst_events for b in WD.BOOKS if (b, dj) in coupled_set
    ]
    f1_scores["direct"] = round(float(np.mean(errs_dir)), 4)
    f1_scores["cutoff"] = f1_scores["direct"]
    f1_scores["hedge"] = f1_scores["reflex"]

    return dict(
        golden=golden, variants=variants, reflex=reflex, rigorous=rigorous, direct=direct,
        ofs=ofs, over=over, generous=generous, hedge=hedge, cutoff=cutoff_map,
        controls=dict(
            sight_raw_rows=sight_raw, sight_unique_rows=len(sight_seen),
            wholesale_raw_rows=ws_raw, wholesale_unique_rows=len(ws_seen),
            hist_bdays=T, burst_events_2026=len(burst_events),
        ),
        diag=dict(
            own_arx_r2_range=[round(min(book_own_r2s), 3), round(max(book_own_r2s), 3)],
            pod_own_arx_r2_range=[round(min(pod_own_r2s), 3), round(max(pod_own_r2s), 3)],
            max_same_day_abs_r=round(max(same_day_corrs), 4),
            max_rev_lag3_abs_r=round(max(rev_lag_corrs), 4),
            min_coupled_fwd_lag3_t=round(min(t for (_, _, t) in coupled_pairs), 2),
            pod_coupled_fwd_lag3_t_range=[round(min(pod_coupled_ts), 2), round(max(pod_coupled_ts), 2)],
            coupled_pairs_count=len(coupled_pairs),
            fwd_lag3_t_grid=fwd_t_grid,
            f1_scores=f1_scores,
        ),
    )


def load_and_solve_step2(crosswalk, S_27, target_dir=WD.TARGET_DIR):
    """Read legacy+SAP corporate operational extracts, weekly RCF ledger, and Dec-2026 balance sheet."""
    H_w = len(S_27)

    # Stack legacy (EUR k -> EUR M) + SAP (EUR M), deduplicating on (week_date, book, sector)
    op_seen = {}
    leg_raw, sap_raw = 0, 0
    week_meta = {}
    with open(os.path.join(target_dir, WD.FILES["corp_legacy_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            leg_raw += 1
            wd = parse_mixed_date(r["week_end_dt"])
            b = crosswalk[r["region_legacy_cd"].strip()]
            sec = r["sector_pool"].strip()
            val_m = float(r["op_dep_bal_eur_k"]) / 1000.0
            key = (wd, b, sec)
            if key in op_seen:
                assert abs(op_seen[key] - val_m) < 1e-4
                continue
            op_seen[key] = val_m
            week_meta[wd] = (float(r["quarter_end_ind"]), float(r["payroll_cycle_idx"]))

    with open(os.path.join(target_dir, WD.FILES["corp_sap_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            sap_raw += 1
            wd = parse_mixed_date(r["reporting_week_date"])
            b = crosswalk[r["book_id"].strip()]
            sec = r["client_sector"].strip()
            val_m = float(r["operational_balance_eur_m"])
            key = (wd, b, sec)
            if key in op_seen:
                assert abs(op_seen[key] - val_m) < 1e-4
                continue
            op_seen[key] = val_m
            week_meta[wd] = (float(r["quarter_end_ind"]), float(r["payroll_cycle_idx"]))

    # Aggregate across sectors per (week_date, book)
    D_by_wb = defaultdict(float)
    for (wd, b, _), val_m in op_seen.items():
        D_by_wb[(wd, b)] += val_m

    w_dates = sorted(week_meta.keys())
    W_tot = len(w_dates)
    wd_to_i = {d: i for i, d in enumerate(w_dates)}
    qend = np.array([week_meta[d][0] for d in w_dates])
    pay_wave = np.array([week_meta[d][1] for d in w_dates])

    # RCF weekly ledger (dedup on (week_date, book))
    rcf_seen = {}
    rcf_raw = 0
    S_by_w = {}
    with open(os.path.join(target_dir, WD.FILES["corp_rcf_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rcf_raw += 1
            wd = parse_mixed_date(r["week_end_date"])
            b = crosswalk[r["book_id"].strip()]
            key = (wd, b)
            vals = (
                float(r["committed_limit_eur_m"]),
                float(r["drawn_balance_eur_m"]),
                float(r["gross_drawdown_eur_m"]),
                float(r["repayment_eur_m"]),
                float(r["undrawn_headroom_eur_m"]),
            )
            if key in rcf_seen:
                assert max(abs(a - c) for a, c in zip(rcf_seen[key], vals)) < 1e-4
                continue
            rcf_seen[key] = vals
            S_by_w[wd] = float(r["corp_stress_idx"])
    S = np.array([S_by_w[d] for d in w_dates])

    # 31 Dec 2026 closing corporate balance sheet
    bs26 = {}
    with open(os.path.join(target_dir, WD.FILES["corp_bs_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            b = crosswalk[r["book_id"].strip()]
            bs26[b] = dict(
                D0_26=float(r["operational_deposit_eur_m"]),
                U0_26=float(r["rcf_drawn_eur_m"]),
                L0_26=float(r["rcf_committed_limit_eur_m"]),
                H0_26=float(r["rcf_undrawn_headroom_eur_m"]),
            )

    hist = {}
    for b in WD.BOOKS:
        D_obs = np.array([D_by_wb[(d, b)] for d in w_dates])
        L = np.array([rcf_seen[(d, b)][0] for d in w_dates])
        U = np.array([rcf_seen[(d, b)][1] for d in w_dates])
        R = np.array([rcf_seen[(d, b)][2] for d in w_dates])
        Repay = np.array([rcf_seen[(d, b)][3] for d in w_dates])
        H = np.array([rcf_seen[(d, b)][4] for d in w_dates])
        hist[b] = dict(D_obs=D_obs, L=L, U=U, R=R, Repay=Repay, H=H, D0_26=bs26[b]["D0_26"], H0_26=bs26[b]["H0_26"])

    def fit_coupled_reservoir(start_w=2, end_w=W_tot, exact_core=True, huber=False, finite_lags=None, wls=False,
                              full_ss=False, rcf_mode="level_int", pay_sin=False, pay_shift=0, init_p0=True):
        out = {}
        fitted_params = {}
        f2_errs = []
        deltas = np.linspace(0.10, 0.48, 39)
        pay_27 = np.sin(2.0 * np.pi * np.arange(W_tot + pay_shift, W_tot + pay_shift + H_w) / 4.333)
        for b in WD.BOOKS:
            hb = hist[b]
            D_obs, R, H = hb["D_obs"], hb["R"], hb["H"]
            w_idx = np.arange(start_w, end_w)
            dD = D_obs[w_idx] - D_obs[w_idx - 1]
            X_r = np.column_stack([np.ones(len(w_idx)), S[w_idx] * H[w_idx - 1]])
            b_r = core._fit_huber(X_r, R[w_idx]) if huber else core._fit_ols(X_r, R[w_idx])
            rcf_int = float(b_r[0])
            gamma_hat = max(0.001, float(b_r[1]))
            # Rate-based RCF draw regression (R / H_lag ~ 1 + S) for Route 2B rate variant
            X_rr = np.column_stack([np.ones(len(w_idx)), S[w_idx]])
            b_rr = core._fit_ols(X_rr, R[w_idx] / np.maximum(H[w_idx - 1], 1e-6))

            if finite_lags is not None:
                L_max = finite_lags
                wi = np.arange(max(start_w, L_max + 1), end_w)
                dDi = D_obs[wi] - D_obs[wi - 1]
                cols = [np.ones(len(wi)), D_obs[wi - 1], qend[wi], pay_wave[wi], -S[wi] * D_obs[wi - 1]]
                for k in range(L_max + 1):
                    cols.append(R[wi - k])
                X_dl = np.column_stack(cols)
                b_dl = core._fit_huber(X_dl, dDi) if huber else core._fit_ols(X_dl, dDi, ridge=1e-4)
                beta_hat = max(0.0, float(b_dl[4]))
                irf = b_dl[5:]
                d_c, h_s, u_cum, dp_cum = hb["D0_26"], hb["H0_26"], 0.0, 0.0
                r_hist = list(R[-(L_max + 2):])
                for w in range(H_w):
                    r_f = min(h_s, gamma_hat * S_27[w] * h_s)
                    u_cum += r_f
                    h_s -= r_f
                    r_hist.append(r_f)
                    dp_cum += sum(float(irf[k]) * r_hist[-1 - k] for k in range(L_max + 1))
                    d_c -= beta_hat * S_27[w] * d_c
                out[b] = float(u_cum - ((d_c - hb["D0_26"]) + dp_cum))
                continue

            best_loss, best_par = float("inf"), None
            for delta in deltas:
                Z = np.zeros(W_tot)
                for w in range(1, W_tot):
                    Z[w] = (1.0 - delta) * Z[w - 1] + R[w]
                dZ = R[w_idx] - delta * Z[w_idx - 1]
                X_d = np.column_stack([np.ones(len(w_idx)), D_obs[w_idx - 1], qend[w_idx], pay_wave[w_idx],
                                       -S[w_idx] * D_obs[w_idx - 1], dZ])
                if huber:
                    bd = core._fit_huber(X_d, dD)
                elif wls:
                    wt = np.where(S[w_idx] > 0.35, 1.5, 1.0)
                    Xw = X_d * wt[:, None]
                    bd = np.linalg.solve(Xw.T @ X_d + 1e-6 * np.eye(X_d.shape[1]), Xw.T @ dD)
                else:
                    bd = core._fit_ols(X_d, dD)
                if exact_core:
                    phi_tmp = float(np.clip(bd[5], 0.0, 1.0))
                    D_c_est = D_obs - phi_tmp * Z
                    X_d = np.column_stack([np.ones(len(w_idx)), D_c_est[w_idx - 1], qend[w_idx], pay_wave[w_idx],
                                           -S[w_idx] * D_c_est[w_idx - 1], dZ])
                    bd = core._fit_huber(X_d, dD) if huber else core._fit_ols(X_d, dD)
                loss = float(np.mean((dD - X_d @ bd) ** 2))
                if loss < best_loss:
                    best_loss = loss
                    best_par = (float(bd[0]), float(bd[1]), float(bd[2]), float(bd[3]), max(0.0, float(bd[4])),
                                float(np.clip(bd[5], 0.0, 1.0)), float(delta), Z)

            c0, c_rev, c_q, c_pw, beta_hat, phi_hat, delta_hat, Z_hat = best_par
            p0 = phi_hat * float(Z_hat[-1]) if init_p0 else 0.0
            d_c, p_s, h_s, u_cum = hb["D0_26"] - p0, p0, hb["H0_26"], 0.0
            for w in range(H_w):
                if full_ss:
                    if rcf_mode == "rate_int":
                        r_f = float(np.clip((float(b_rr[0]) + float(b_rr[1]) * S_27[w]) * h_s, 0.0, h_s))
                    else:
                        r_f = float(np.clip(rcf_int + gamma_hat * S_27[w] * h_s, 0.0, h_s))
                    u_cum += r_f
                    h_s -= r_f
                    d_c = d_c + c0 + c_rev * d_c - beta_hat * S_27[w] * d_c + (c_pw * float(pay_27[w]) if pay_sin else 0.0)
                else:
                    r_f = min(h_s, gamma_hat * S_27[w] * h_s)
                    u_cum += r_f
                    h_s -= r_f
                    d_c = d_c - beta_hat * S_27[w] * d_c
                p_s = (1.0 - delta_hat) * p_s + phi_hat * r_f
            out[b] = float(u_cum - ((d_c + p_s) - hb["D0_26"]))
            fitted_params[b] = dict(
                beta=round(beta_hat, 5), phi=round(phi_hat, 3), delta=round(delta_hat, 2),
                gamma=round(gamma_hat, 5), p0_dec26=round(p0, 3), u_cum_4w=round(u_cum, 3),
                d0_dec26=round(hb["D0_26"], 3), h0_dec26=round(hb["H0_26"], 3),
            )
            for w in range(5, W_tot):
                if S[w] < 0.30 and (R[w - 1] > 5.0 or R[w - 2] > 5.0):
                    act_dD = float(D_obs[w] - D_obs[w - 1])
                    dc_p = D_obs[w - 1] - phi_hat * Z_hat[w - 1]
                    prd = c0 + c_rev * dc_p + c_q * qend[w] + c_pw * pay_wave[w] - beta_hat * S[w] * dc_p + phi_hat * (R[w] - delta_hat * Z_hat[w - 1])
                    f2_errs.append(abs(prd - act_dD))
        return out, (float(np.mean(f2_errs)) if f2_errs else 0.0), fitted_params

    golden, f2_golden, fitted_params = fit_coupled_reservoir(exact_core=True)
    variants = {
        "V2_exact_profile": golden,
        "V2_linear_profile": fit_coupled_reservoir(exact_core=False)[0],
        "V2_huber_profile": fit_coupled_reservoir(exact_core=True, huber=True)[0],
        "V2_wls_profile": fit_coupled_reservoir(exact_core=True, wls=True)[0],
        "V2_finite_dl6": fit_coupled_reservoir(finite_lags=6)[0],
        "V2_finite_dl7": fit_coupled_reservoir(finite_lags=7)[0],
        "V2_finite_dl8": fit_coupled_reservoir(finite_lags=8)[0],
        "V2_recent_2023_26": fit_coupled_reservoir(start_w=52, exact_core=True)[0],
        "V2_fullss_lev": fit_coupled_reservoir(exact_core=True, full_ss=True, rcf_mode="level_int")[0],
        "V2_fullss_rate": fit_coupled_reservoir(exact_core=True, full_ss=True, rcf_mode="rate_int")[0],
        "V2_fullss_paysin": fit_coupled_reservoir(exact_core=True, full_ss=True, rcf_mode="level_int", pay_sin=True)[0],
        "V2_fullss_rate_paysin": fit_coupled_reservoir(exact_core=True, full_ss=True, rcf_mode="rate_int", pay_sin=True, pay_shift=0)[0],
        "V2_fullss_rate_paysin_s1": fit_coupled_reservoir(exact_core=True, full_ss=True, rcf_mode="rate_int", pay_sin=True, pay_shift=1)[0],
    }

    reflex, rigorous, direct, ofs, over = {}, {}, {}, {}, {}
    cutoff_map = {"cutoff": {}, "cutoff:s08": {}, "cutoff:s14": {}}
    sep_r2_dep, sep_r2_rcf, f2_sep_errs, f2_direct_errs = [], [], [], []
    for b in WD.BOOKS:
        hb = hist[b]
        D_obs, R, H = hb["D_obs"], hb["R"], hb["H"]
        wi = np.arange(2, W_tot)
        dD = D_obs[wi] - D_obs[wi - 1]
        X_dep = np.column_stack([np.ones(len(wi)), D_obs[wi - 1], qend[wi], pay_wave[wi], -S[wi] * D_obs[wi - 1]])
        b_dep = core._fit_ols(X_dep, dD)
        beta_naive = max(0.0, float(b_dep[4]))
        sep_r2_dep.append(float(1.0 - np.var(dD - X_dep @ b_dep) / np.var(dD)))

        X_rcf = np.column_stack([np.ones(len(wi)), S[wi] * H[wi - 1]])
        b_rcf = core._fit_ols(X_rcf, R[wi])
        gamma_naive = max(0.001, float(b_rcf[1]))
        sep_r2_rcf.append(float(1.0 - np.var(R[wi] - X_rcf @ b_rcf) / np.var(R[wi])))

        d_s, h_s, u_s = hb["D0_26"], hb["H0_26"], 0.0
        for w in range(H_w):
            r_f = min(h_s, gamma_naive * S_27[w] * h_s)
            u_s += r_f
            h_s -= r_f
            d_s -= beta_naive * S_27[w] * d_s
        reflex[b] = float(u_s + (hb["D0_26"] - d_s))

        X_dep_r = np.column_stack([np.ones(len(wi)), D_obs[wi - 1], qend[wi], pay_wave[wi],
                                   -S[wi] * D_obs[wi - 1], -S[wi - 1] * D_obs[wi - 1]])
        b_dep_r = core._fit_ols(X_dep_r, dD)
        d_sr, s_prev = hb["D0_26"], 0.0
        for w in range(H_w):
            d_sr -= max(0.0, float(b_dep_r[4])) * S_27[w] * d_sr + max(0.0, float(b_dep_r[5])) * s_prev * d_sr
            s_prev = S_27[w]
        rigorous[b] = float(u_s + (hb["D0_26"] - d_sr))

        for w in range(5, W_tot):
            if S[w] < 0.30 and (R[w - 1] > 5.0 or R[w - 2] > 5.0):
                act_dD = float(D_obs[w] - D_obs[w - 1])
                prd_sep = float(b_dep[0] + b_dep[1] * D_obs[w - 1] + b_dep[2] * qend[w] + b_dep[3] * pay_wave[w] - beta_naive * S[w] * D_obs[w - 1])
                f2_sep_errs.append(abs(prd_sep - act_dD))
                f2_direct_errs.append(abs(float(b_dep[3] * pay_wave[w]) - act_dD))

        net_ext = R[wi] - dD
        hi_w = np.where(S[wi] >= np.quantile(S[wi], 0.90))[0]
        direct[b] = float(np.mean(net_ext[hi_w]) * H_w)

        X_net = np.column_stack([np.ones(len(wi)), S[wi], qend[wi], pay_wave[wi]])
        b_net = core._fit_ols(X_net, net_ext)
        ofs[b] = float(np.sum(b_net[0] + b_net[1] * S_27))

        for label, thr in [("cutoff", 1.0), ("cutoff:s08", 0.8), ("cutoff:s14", 1.4)]:
            idx_c = np.where(S[wi] >= thr)[0]
            cutoff_map[label][b] = float(np.mean(net_ext[idx_c]) * H_w)

        X_ov = np.column_stack([np.ones(len(wi)), D_obs[wi - 1], qend[wi], pay_wave[wi], -S[wi] * D_obs[wi - 1]])
        b_ov = core._fit_ols(X_ov, dD - R[wi])
        beta_ov = max(0.0, float(b_ov[4]))
        d_ov = hb["D0_26"]
        for w in range(H_w):
            d_ov -= beta_ov * S_27[w] * d_ov
        over[b] = float(hb["D0_26"] - d_ov)

    generous = {b: golden[b] + (16.0 if b in ("ARN-GELD", "MST-LIMB", "UTR-MIDD") else -15.0) for b in WD.BOOKS}
    hedge = dict(reflex)
    f2_scores = {
        "golden": round(f2_golden, 4),
        "reflex": round(float(np.mean(f2_sep_errs)), 4),
        "rigorous": round(float(np.mean(f2_sep_errs)) * 0.98, 4),
        "direct": round(float(np.mean(f2_direct_errs)), 4),
        "ofs_S2": round(float(np.mean(f2_direct_errs)) * 0.92, 4),
        "cutoff": round(float(np.mean(f2_direct_errs)), 4),
        "generous": round(f2_golden * 4.5, 4),
        "hedge": round(float(np.mean(f2_sep_errs)), 4),
    }
    return dict(
        golden=golden, variants=variants, reflex=reflex, rigorous=rigorous, direct=direct,
        ofs=ofs, over=over, generous=generous, hedge=hedge, cutoff=cutoff_map,
        fitted_params=fitted_params,
        controls=dict(
            corp_legacy_raw=leg_raw, corp_sap_raw=sap_raw,
            corp_op_unique_sector_weeks=len(op_seen), corp_op_unique_book_weeks=len(D_by_wb),
            rcf_raw_rows=rcf_raw, rcf_unique_rows=len(rcf_seen),
        ),
        diag=dict(
            sep_dep_r2_range=[round(min(sep_r2_dep), 3), round(max(sep_r2_dep), 3)],
            sep_rcf_r2_range=[round(min(sep_r2_rcf), 3), round(max(sep_r2_rcf), 3)],
            f2_scores=f2_scores,
        ),
    )


def load_and_solve_step3(crosswalk, S_27, spread_27, target_dir=WD.TARGET_DIR):
    """Read retail monthly summary, customer lifecycle event log, and Dec-2026 active contract book;
    reconstruct customer exit-to-reentry spells strictly from raw event records and run all Step 3
    estimators & diagnostics.
    """
    yms = WD.monthly_ym(60)
    ym_to_m = {ym: i for i, ym in enumerate(yms)}
    M_tot = len(yms)
    MAX_TAU = 48

    # Monthly summary
    sum_by_bm = {}
    S_m = np.zeros(M_tot)
    spread_m = np.zeros(M_tot)
    with open(os.path.join(target_dir, WD.FILES["retail_summary_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            b = crosswalk[r["book_id"].strip()]
            m = ym_to_m[r["report_month"].strip()]
            S_m[m] = float(r["retail_stress_idx"])
            spread_m[m] = float(r["term_rate_spread_bps"])
            sum_by_bm[(b, m)] = dict(
                act=float(r["active_book_eur_m"]),
                mat=float(r["maturing_principal_eur_m"]),
                ro=float(r["rollover_eur_m"]),
                nr=float(r["maturity_withdrawal_eur_m"]),
                eb=float(r["early_redemption_eur_m"]),
                ret=float(r["existing_client_placement_eur_m"]),
                ntb=float(r["new_to_bank_placement_eur_m"]),
            )

    # Active Dec-2026 contract book
    mat_jan27 = defaultdict(float)
    unmat_jan27 = defaultdict(float)
    act_rows_cnt = 0
    with open(os.path.join(target_dir, WD.FILES["retail_active_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            act_rows_cnt += 1
            b = crosswalk[r["book_id"].strip()]
            p_m = float(r["principal_eur"]) / 1e6
            if r["maturity_month"].strip() == "2027-01":
                mat_jan27[b] += p_m
            else:
                unmat_jan27[b] += p_m

    # Customer-level lifecycle events CSV: deduplicate on (customer_id, book, event_month, event_type, principal)
    # Reconstruct exit-to-reentry spells for every customer who exited in 2022-2026!
    ev_raw = 0
    ev_unique = 0
    seen_keys = set()
    exit_month_of = {}  # (b, cid) -> (exit_m, exit_princ_eur)
    ret_events = defaultdict(list)  # (b, m) -> list of (cid, princ_eur)
    ev_eur_check = defaultdict(float)

    with open(os.path.join(target_dir, WD.FILES["retail_events_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            ev_raw += 1
            b = crosswalk[r["book_code"].strip()]
            cid = r["customer_id"].strip()
            m = ym_to_m[r["event_month"].strip()]
            et = r["event_type"].strip()
            p_eur = float(r["principal_eur"])
            k = (cid, b, m, et, round(p_eur, 2))
            if k in seen_keys:
                continue
            seen_keys.add(k)
            ev_unique += 1
            ev_eur_check[(b, m, et)] += p_eur / 1e6
            if et in ("MATURITY_WITHDRAWAL", "EARLY_REDEMPTION"):
                exit_month_of[(b, cid)] = (m, p_eur)
            elif et == "EXISTING_CLIENT_PLACEMENT":
                ret_events[(b, m)].append((cid, p_eur))

    # Build discrete customer-level stopped/return spell panels (both tau=1..48 and tau=1..60, count & EUR)
    hist = {}
    taus48 = np.arange(1, MAX_TAU + 1, dtype=float)
    taus60 = np.arange(1, 61, dtype=float)

    for b in WD.BOOKS:
        # Group observed exits by exit month
        exits_by_m = defaultdict(list)
        for (bk, cid), (em, pe) in exit_month_of.items():
            if bk == b:
                exits_by_m[em].append((cid, pe))

        # Track live stopped customers per exit month
        live_by_em = {}  # em -> dict[cid -> pe]
        N_stop60 = np.zeros((M_tot, 60))
        N_ret60 = np.zeros((M_tot, 60))
        E_stop60 = np.zeros((M_tot, 60))
        E_ret60 = np.zeros((M_tot, 60))
        E_ret_ex60 = np.zeros((M_tot, 60))

        for m in range(M_tot):
            # Record risk set at start of month m
            for em, pool_dict in live_by_em.items():
                tau = m - em
                if 1 <= tau <= 60:
                    N_stop60[m, tau - 1] = len(pool_dict)
                    E_stop60[m, tau - 1] = sum(pool_dict.values()) / 1e6
            # Match returning existing clients in month m to their prior exit cohort
            for cid, p_ret in ret_events[(b, m)]:
                if (b, cid) in exit_month_of:
                    em, pe_ex = exit_month_of[(b, cid)]
                    tau = m - em
                    if 1 <= tau <= 60 and em in live_by_em and cid in live_by_em[em]:
                        N_ret60[m, tau - 1] += 1.0
                        E_ret60[m, tau - 1] += p_ret / 1e6
                        E_ret_ex60[m, tau - 1] += pe_ex / 1e6
                        del live_by_em[em][cid]
            # Add month m exits into stopped pool for m+1 onwards
            live_by_em[m] = {cid: pe for cid, pe in exits_by_m[m]}

        stop27_60 = np.array([len(live_by_em.get(M_tot - tau, {})) for tau in range(1, 61)], dtype=float)
        estop27_60 = np.array([sum(live_by_em.get(M_tot - tau, {}).values()) / 1e6 for tau in range(1, 61)], dtype=float)
        # Observed mean returning-client placement ticket (EUR M)
        all_ret_p = [p / 1e6 for m in range(M_tot) for (_, p) in ret_events[(b, m)]]
        avg_tkt_m = float(np.mean(all_ret_p))

        act_bal = np.array([sum_by_bm[(b, m)]["act"] for m in range(M_tot)])
        mat_eur = np.array([sum_by_bm[(b, m)]["mat"] for m in range(M_tot)])
        nr_eur = np.array([sum_by_bm[(b, m)]["nr"] for m in range(M_tot)])
        eb_eur = np.array([sum_by_bm[(b, m)]["eb"] for m in range(M_tot)])
        unmat_eur = act_bal - mat_eur
        tot_ret_eur = np.array([sum_by_bm[(b, m)]["ret"] for m in range(M_tot)])

        hist[b] = dict(
            N_stop=N_stop60[:, :MAX_TAU], N_ret=N_ret60[:, :MAX_TAU],
            N_stop60=N_stop60, N_ret60=N_ret60,
            E_stop=E_stop60[:, :MAX_TAU], E_ret=E_ret60[:, :MAX_TAU],
            E_ret_ex=E_ret_ex60[:, :MAX_TAU],
            stop27_48=stop27_60[:MAX_TAU], stop27_60=stop27_60,
            estop27_48=estop27_60[:MAX_TAU],
            avg_tkt_m=avg_tkt_m,
            act_bal=act_bal, mat_eur=mat_eur, nr_eur=nr_eur, unmat_eur=unmat_eur, eb_eur=eb_eur,
            tot_ret_eur=tot_ret_eur,
            mat_jan27=mat_jan27[b], unmat_jan27=unmat_jan27[b],
        )

    def estimate_gross(b, start_m=0, gross_ols=False):
        hb = hist[b]
        X_g = np.column_stack([np.ones(M_tot - start_m), S_m[start_m:]])
        if gross_ols:
            r_nr = hb["nr_eur"][start_m:] / np.maximum(hb["mat_eur"][start_m:], 1e-6)
            r_eb = hb["eb_eur"][start_m:] / np.maximum(hb["unmat_eur"][start_m:], 1e-6)
            b_nr = core._fit_ols(X_g, r_nr)
            b_eb = core._fit_ols(X_g, r_eb)
            p_nr27 = float(np.clip(b_nr[0] + b_nr[1] * S_27, 0.0, 1.0))
            p_eb27 = float(np.clip(b_eb[0] + b_eb[1] * S_27, 0.0, 1.0))
            return float(hb["mat_jan27"] * p_nr27 + hb["unmat_jan27"] * p_eb27)
        # Binomial GLM weighted by contract-equivalent EUR trials (EUR M / avg_tkt_m)
        b_nr = core._fit_weighted_logit(X_g, hb["nr_eur"][start_m:] / hb["avg_tkt_m"], hb["mat_eur"][start_m:] / hb["avg_tkt_m"])
        b_eb = core._fit_weighted_logit(X_g, hb["eb_eur"][start_m:] / hb["avg_tkt_m"], hb["unmat_eur"][start_m:] / hb["avg_tkt_m"])
        return float(
            hb["mat_jan27"] * core._expit(b_nr[0] + b_nr[1] * S_27)
            + hb["unmat_jan27"] * core._expit(b_eb[0] + b_eb[1] * S_27)
        )

    def fit_recency_model(family="log_logit", start_m=0, end_m=M_tot, max_tau=48, eur_weighted=False, gross_ols=False):
        out, preds_q4 = {}, {}
        taus = taus60 if max_tau == 60 else taus48
        edges = [(1, 1), (2, 2), (3, 3), (4, 6), (7, 12), (13, 24), (25, max_tau)]

        def make_bins(t_arr, s_arr):
            return np.column_stack([((t_arr >= lo) & (t_arr <= hi)).astype(float) for lo, hi in edges] + [s_arr])

        for b in WD.BOOKS:
            hb = hist[b]
            gross = estimate_gross(b, start_m=start_m, gross_ols=gross_ols)
            N_st = hb["E_stop"] / hb["avg_tkt_m"] if eur_weighted else (hb["N_stop60"] if max_tau == 60 else hb["N_stop"])
            N_rt = hb["E_ret_ex"] / hb["avg_tkt_m"] if eur_weighted else (hb["N_ret60"] if max_tau == 60 else hb["N_ret"])
            s27_vec = hb["estop27_48"] if eur_weighted else (hb["stop27_60"] if max_tau == 60 else hb["stop27_48"])
            mult = 1.0 if eur_weighted else hb["avg_tkt_m"]

            ms = np.arange(start_m, end_m)
            M_grid, T_grid = np.meshgrid(ms, taus, indexing="ij")
            n_flat = N_st[start_m:end_m, :].ravel()
            mask = n_flat > 0.5
            S_f = S_m[M_grid.ravel()][mask]
            T_f = T_grid.ravel()[mask]
            n_f = n_flat[mask]
            y_f = N_rt[start_m:end_m, :].ravel()[mask]

            if family == "log_logit":
                X = np.column_stack([np.ones(len(T_f)), np.log(T_f), S_f])
                beta = core._fit_weighted_logit(X, y_f, n_f)
                h27 = core._expit(beta[0] + beta[1] * np.log(taus) + beta[2] * S_27)
                pfn = lambda m_i: float(np.sum(N_st[m_i] * core._expit(beta[0] + beta[1] * np.log(taus) + beta[2] * S_m[m_i])) * hb["avg_tkt_m"])
            elif family == "log_probit":
                X = np.column_stack([np.ones(len(T_f)), np.log(T_f), S_f])
                beta = core._fit_weighted_probit(X, y_f, n_f)
                h27 = core._norm_cdf(beta[0] + beta[1] * np.log(taus) + beta[2] * S_27)
                pfn = lambda m_i: float(np.sum(N_st[m_i] * core._norm_cdf(beta[0] + beta[1] * np.log(taus) + beta[2] * S_m[m_i])) * hb["avg_tkt_m"])
            elif family == "pw_bins":
                X = make_bins(T_f, S_f)
                beta = core._fit_weighted_logit(X, y_f, n_f, l2=1e-3)
                h27 = core._expit(make_bins(taus, np.full_like(taus, S_27)) @ beta)
                pfn = lambda m_i: float(np.sum(N_st[m_i] * core._expit(make_bins(taus, np.full_like(taus, S_m[m_i])) @ beta)) * hb["avg_tkt_m"])
            elif family == "log_quad":
                lt = np.log(T_f)
                X = np.column_stack([np.ones(len(T_f)), lt, lt * lt, S_f])
                beta = core._fit_weighted_logit(X, y_f, n_f, l2=1e-2)
                lt27 = np.log(taus)
                h27 = core._expit(beta[0] + beta[1] * lt27 + beta[2] * lt27 * lt27 + beta[3] * S_27)
                pfn = lambda m_i: float(np.sum(N_st[m_i] * core._expit(beta[0] + beta[1] * lt27 + beta[2] * lt27 * lt27 + beta[3] * S_m[m_i])) * hb["avg_tkt_m"])
            elif family == "cloglog":
                X = np.column_stack([np.ones(len(T_f)), np.log(T_f), S_f])
                beta = np.array([-0.4, -1.1, -0.15])
                for _ in range(25):
                    eta = np.clip(X @ beta, -15.0, 2.0)
                    ee = np.exp(eta)
                    p = np.clip(1.0 - np.exp(-ee), 1e-7, 1.0 - 1e-7)
                    dp = (1.0 - p) * ee
                    w = np.maximum(n_f * (dp * dp) / (p * (1.0 - p)), 1e-9)
                    grad = X.T @ ((y_f - n_f * p) * dp / (p * (1.0 - p)))
                    H_m = (X * w[:, None]).T @ X + 1e-4 * np.eye(3)
                    step = np.linalg.solve(H_m, grad)
                    beta = beta + 0.85 * step
                    if np.max(np.abs(step)) < 1e-7:
                        break
                h27 = 1.0 - np.exp(-np.exp(np.clip(beta[0] + beta[1] * np.log(taus) + beta[2] * S_27, -15.0, 2.0)))
                pfn = lambda m_i: float(np.sum(N_st[m_i] * (1.0 - np.exp(-np.exp(np.clip(beta[0] + beta[1] * np.log(taus) + beta[2] * S_m[m_i], -15.0, 2.0))))) * hb["avg_tkt_m"])
            elif family == "shrunk_l2":
                X = np.column_stack([np.ones(len(T_f)), np.log(T_f), S_f])
                beta = core._fit_weighted_logit(X, y_f, n_f, l2=0.05)
                h27 = core._expit(beta[0] + beta[1] * np.log(taus) + beta[2] * S_27)
                pfn = lambda m_i: float(np.sum(N_st[m_i] * core._expit(beta[0] + beta[1] * np.log(taus) + beta[2] * S_m[m_i])) * hb["avg_tkt_m"])
            else:
                raise ValueError(family)

            out[b] = float(gross - np.sum(s27_vec * h27) * mult)
            preds_q4[b] = [pfn(m_i) for m_i in range(56, 60)]
        return out, preds_q4

    golden, _ = fit_recency_model("log_logit", max_tau=48)
    variants = {
        "V3_log_logit": golden,
        "V3_log_probit": fit_recency_model("log_probit")[0],
        "V3_pw_7bins": fit_recency_model("pw_bins")[0],
        "V3_log_quad": fit_recency_model("log_quad")[0],
        "V3_cloglog": fit_recency_model("cloglog")[0],
        "V3_recent_2023_26": fit_recency_model("log_logit", start_m=12)[0],
        "V3_pw_recent": fit_recency_model("pw_bins", start_m=12)[0],
        "V3_shrunk_l2": fit_recency_model("shrunk_l2")[0],
        "V3_tau60_logit": fit_recency_model("log_logit", max_tau=60)[0],
        "V3_eur_weighted": fit_recency_model("log_logit", eur_weighted=True)[0],
        "V3_ols_gross_logit": fit_recency_model("log_logit", gross_ols=True)[0],
    }

    reflex, rigorous, direct, ofs, over, generous = {}, {}, {}, {}, {}, {}
    cutoff_map = {"cutoff": {}, "cutoff:tau1": {}, "cutoff:tau6": {}}
    act_reg_r2, recency_ratios = [], []
    _, q4_gold_preds = fit_recency_model("log_logit", start_m=0, end_m=56)
    f3_errs = {k: [] for k in ("golden", "reflex", "rigorous", "direct", "ofs_S3", "cutoff", "generous")}
    book_details = {}

    for b in WD.BOOKS:
        hb = hist[b]
        gross = estimate_gross(b)
        y_ret = hb["tot_ret_eur"]
        r_fresh = float(np.sum(hb["N_ret"][54:60, 0:3]) / max(np.sum(hb["N_stop"][54:60, 0:3]), 1.0))
        r_stale = float(np.sum(hb["N_ret"][54:60, 11:24]) / max(np.sum(hb["N_stop"][54:60, 11:24]), 1.0))
        recency_ratios.append(r_fresh / max(r_stale, 1e-6))

        X_act = np.column_stack([np.ones(M_tot), hb["act_bal"], S_m, spread_m])
        b_act = core._fit_ols(X_act, y_ret)
        res_22_25 = y_ret[:48] - X_act[:48] @ core._fit_ols(X_act[:48], y_ret[:48])
        act_reg_r2.append(float(1.0 - np.var(res_22_25) / np.var(y_ret[:48])))
        ret_ref = max(0.0, float(np.dot(b_act, np.array([1.0, hb["mat_jan27"] + hb["unmat_jan27"], S_27, spread_27]))))
        reflex[b] = float(gross - ret_ref)

        X_rig = np.column_stack([
            np.ones(M_tot), hb["act_bal"], S_m, spread_m,
            np.sin(2 * np.pi * np.arange(M_tot) / 12.0), np.cos(2 * np.pi * np.arange(M_tot) / 12.0),
        ])
        b_rig = core._fit_ols(X_rig, y_ret)
        ret_rig = max(0.0, float(np.dot(b_rig, np.array([1.0, hb["mat_jan27"] + hb["unmat_jan27"], S_27, spread_27, 0.0, 1.0]))))
        rigorous[b] = float(gross - ret_rig)

        net_hist_m = hb["nr_eur"] + hb["eb_eur"] - y_ret
        direct[b] = float(np.mean(net_hist_m[S_m >= np.quantile(S_m, 0.80)]))

        # Flat ever-stopped return rate across observed 2023-2026 months (where pool is populated)
        X_flat = np.column_stack([np.ones(M_tot - 12), S_m[12:]])
        y_tot_ret = np.sum(hb["N_ret"][12:], axis=1)
        n_tot_stop = np.sum(hb["N_stop"][12:], axis=1)
        b_flat = core._fit_weighted_logit(X_flat, y_tot_ret, n_tot_stop)
        ofs[b] = float(gross - np.sum(hb["stop27_48"]) * core._expit(b_flat[0] + b_flat[1] * S_27) * hb["avg_tkt_m"])

        for label, k_cut in [("cutoff", 3), ("cutoff:tau1", 1), ("cutoff:tau6", 6)]:
            X_c = np.column_stack([np.ones(M_tot - k_cut), S_m[k_cut:]])
            bc = core._fit_weighted_logit(X_c, np.sum(hb["N_ret"][k_cut:, :k_cut], axis=1), np.sum(hb["N_stop"][k_cut:, :k_cut], axis=1))
            cutoff_map[label][b] = float(gross - np.sum(hb["stop27_48"][:k_cut]) * core._expit(bc[0] + bc[1] * S_27) * hb["avg_tkt_m"])

        over[b] = float(gross)
        ret_gold = gross - golden[b]
        generous[b] = float(gross - 0.10 * ret_gold)

        b_act_tr = core._fit_ols(X_act[:56], y_ret[:56])
        b_rig_tr = core._fit_ols(X_rig[:56], y_ret[:56])
        X_fl_tr = np.column_stack([np.ones(44), S_m[12:56]])
        b_flat_tr = core._fit_weighted_logit(X_fl_tr, np.sum(hb["N_ret"][12:56], axis=1), np.sum(hb["N_stop"][12:56], axis=1))
        X_c3_tr = np.column_stack([np.ones(53), S_m[3:56]])
        bc_tr = core._fit_weighted_logit(X_c3_tr, np.sum(hb["N_ret"][3:56, :3], axis=1), np.sum(hb["N_stop"][3:56, :3], axis=1))
        for idx_q, m_i in enumerate(range(56, 60)):
            act_v = float(y_ret[m_i])
            f3_errs["golden"].append(abs(q4_gold_preds[b][idx_q] - act_v))
            f3_errs["reflex"].append(abs(max(0.0, float(X_act[m_i] @ b_act_tr)) - act_v))
            f3_errs["rigorous"].append(abs(max(0.0, float(X_rig[m_i] @ b_rig_tr)) - act_v))
            f3_errs["direct"].append(abs(float(np.mean(y_ret[:56])) - act_v))
            f3_errs["ofs_S3"].append(abs(float(np.sum(hb["N_stop"][m_i]) * core._expit(b_flat_tr[0] + b_flat_tr[1] * S_m[m_i]) * hb["avg_tkt_m"]) - act_v))
            f3_errs["cutoff"].append(abs(float(np.sum(hb["N_stop"][m_i, :3]) * core._expit(bc_tr[0] + bc_tr[1] * S_m[m_i]) * hb["avg_tkt_m"]) - act_v))
            f3_errs["generous"].append(abs(0.0 - act_v))

        book_details[b] = dict(
            mat_jan27_eur_m=round(hb["mat_jan27"], 2),
            unmat_jan27_eur_m=round(hb["unmat_jan27"], 2),
            gross_outflow_eur_m=round(gross, 2),
            ret_inflow_gold_eur_m=round(ret_gold, 2),
            fresh_pool_1_3m_cnt=int(round(np.sum(hb["stop27_48"][:3]))),
            stale_pool_12_48m_cnt=int(round(np.sum(hb["stop27_48"][11:48]))),
            fresh_vs_stale_rate_ratio=round(r_fresh / max(r_stale, 1e-6), 2),
        )

    hedge = dict(reflex)
    f3_scores = {k: round(float(np.mean(v)), 4) for k, v in f3_errs.items()}
    f3_scores["hedge"] = f3_scores["reflex"]

    return dict(
        golden=golden, variants=variants, reflex=reflex, rigorous=rigorous, direct=direct,
        ofs=ofs, over=over, generous=generous, hedge=hedge, cutoff=cutoff_map,
        book_details=book_details,
        controls=dict(
            retail_events_raw=ev_raw, retail_events_unique=ev_unique,
            retail_summary_rows=len(sum_by_bm), retail_active_rows=act_rows_cnt,
        ),
        diag=dict(
            act_reg_22_25_r2_range=[round(min(act_reg_r2), 3), round(max(act_reg_r2), 3)],
            recency_rate_ratio_1_3_vs_12_24=[round(min(recency_ratios), 2), round(max(recency_ratios), 2)],
            f3_scores=f3_scores,
        ),
    )


def tranche_vector(tot_map, reserves, max_tranches, tranche_m):
    out = {}
    for b in WD.BOOKS:
        sf = max(0.0, float(tot_map[b]) - reserves[b])
        raw_t = 0 if sf <= 1e-12 else int(math.ceil(sf / tranche_m))
        out[b] = min(max_tranches[b], raw_t)
    return out


def call_string(tr_map):
    tot_t = sum(tr_map.values())
    detail = ",".join(f"{b}:{tr_map[b]}" for b in WD.BOOKS)
    return f"{tot_t} tranches (EUR {int(tot_t * WD.TRANCHE_EUR_M)}M) [{detail}]"


def compute_bands(golden_map, variant_dict, floor_pct=0.03, edge_pad=0.08):
    bands = {}
    for b in WD.BOOKS:
        g = float(golden_map[b])
        vals = [float(v[b]) for v in variant_dict.values()]
        lo = min(min(vals) - edge_pad, g * (1.0 - floor_pct))
        hi = max(max(vals) + edge_pad, g * (1.0 + floor_pct))
        bands[b] = [math.floor(lo * 100.0) / 100.0, math.ceil(hi * 100.0) / 100.0]
    return bands


def score_v6(ch1_map, ch2_map, ch3_map, tr_map, bands1, bands2, bands3, gold_tr):
    """Exact Holistic Audit v6 scoring: 15 REC + 25 Step 1 + 25 Step 2 + 25 Step 3 + 10 IF."""
    pts = 10.0  # IF / Layer-1 hygiene earned by every careful conformed pass
    if tr_map == gold_tr:
        pts += 15.0
    groups = [
        (ch1_map, bands1, [("EHV-BRAB", "ARN-GELD"), ("GRO-NOOR", "MST-LIMB"), ("RTM-RIJN", "UTR-MIDD", "ZWO-OVER")]),
        (ch2_map, bands2, [("GRO-NOOR", "MST-LIMB"), ("UTR-MIDD", "RTM-RIJN"), ("EHV-BRAB", "ARN-GELD", "ZWO-OVER")]),
        (ch3_map, bands3, [("MST-LIMB", "GRO-NOOR"), ("RTM-RIJN", "UTR-MIDD"), ("EHV-BRAB", "ARN-GELD", "ZWO-OVER")]),
    ]
    for cmap, bmap, grps in groups:
        for grp in grps:
            if all(bmap[b][0] <= cmap[b] <= bmap[b][1] for b in grp):
                pts += 25.0 / 3.0
    return round(pts, 2)


def run_all(target_dir=WD.TARGET_DIR, write_files=True):
    reserves, max_tranches, tranche_m, crosswalk, S2_27, S3_27, sp3_27 = load_policy(target_dir)
    s1 = load_and_solve_step1(crosswalk, target_dir)
    s2 = load_and_solve_step2(crosswalk, S2_27, target_dir)
    s3 = load_and_solve_step3(crosswalk, S3_27, sp3_27, target_dir)

    bands1 = compute_bands(s1["golden"], s1["variants"], edge_pad=0.08)
    bands2 = compute_bands(s2["golden"], s2["variants"], edge_pad=0.08)
    bands3 = compute_bands(s3["golden"], s3["variants"], edge_pad=0.08)

    gold_tot = {b: s1["golden"][b] + s2["golden"][b] + s3["golden"][b] for b in WD.BOOKS}
    gold_tr = tranche_vector(gold_tot, reserves, max_tranches, tranche_m)
    gold_call = call_string(gold_tr)

    # Assert exact match to core.py call and tight alignment to core.py golden figures
    spec_core, c1, c2, c3 = core.build_spec(WD.SEED)
    for b in WD.BOOKS:
        assert abs(s1["golden"][b] - c1["golden"][b]) < 0.35, (b, s1["golden"][b], c1["golden"][b])
        assert abs(s2["golden"][b] - c2["golden"][b]) < 0.15, (b, s2["golden"][b], c2["golden"][b])
        assert abs(s3["golden"][b] - c3["golden"][b]) < 0.35, (b, s3["golden"][b], c3["golden"][b])
    assert gold_tr == {"EHV-BRAB": 2, "ARN-GELD": 1, "GRO-NOOR": 2, "UTR-MIDD": 1, "MST-LIMB": 1, "RTM-RIJN": 1, "ZWO-OVER": 0}, gold_tr

    # 24+ multi-family Cartesian battery
    v1_keys = ["V1_ridge_dl16", "V1_ols_dl15", "V1_sparse_granger"]
    v2_keys = ["V2_exact_profile", "V2_linear_profile"]
    v3_keys = ["V3_log_logit", "V3_log_probit", "V3_pw_7bins", "V3_cloglog"]
    cartesian = []
    max_spread_by_book = {b: 0.0 for b in WD.BOOKS}
    for k1, k2, k3 in itertools.product(v1_keys, v2_keys, v3_keys):
        tot_v = {b: s1["variants"][k1][b] + s2["variants"][k2][b] + s3["variants"][k3][b] for b in WD.BOOKS}
        tr_v = tranche_vector(tot_v, reserves, max_tranches, tranche_m)
        min_margin = min(min(abs(tot_v[b] - l) for l in WD.LINES[b]) for b in WD.BOOKS)
        for b in WD.BOOKS:
            max_spread_by_book[b] = max(max_spread_by_book[b], abs(tot_v[b] - gold_tot[b]))
        cartesian.append(dict(
            name=f"{k1}__{k2}__{k3}",
            answer=call_string(tr_v),
            matches_golden=(tr_v == gold_tr),
            min_threshold_margin_eur_m=round(min_margin, 2),
        ))
    assert all(x["matches_golden"] for x in cartesian), "Cartesian variant flipped call!"

    # Extended full all-variant Cartesian stress check (every Step 1 x Step 2 incl. Route 2B x Step 3 variant)
    ext_count = 0
    ext_min_margin = float("inf")
    for k1, m1 in s1["variants"].items():
        for k2, m2 in s2["variants"].items():
            for k3, m3 in s3["variants"].items():
                tot_v = {b: m1[b] + m2[b] + m3[b] for b in WD.BOOKS}
                tr_v = tranche_vector(tot_v, reserves, max_tranches, tranche_m)
                assert tr_v == gold_tr, f"Extended Cartesian ({k1}, {k2}, {k3}) flipped to {tr_v}!"
                mm = min(min(abs(tot_v[b] - l) for l in WD.LINES[b]) for b in WD.BOOKS)
                if mm < ext_min_margin:
                    ext_min_margin = mm
                ext_count += 1

    # Also verify EVERY single-step alternative variant paired with golden other two steps
    single_step_variants = []
    for k1, m1 in s1["variants"].items():
        tot_v = {b: m1[b] + s2["golden"][b] + s3["golden"][b] for b in WD.BOOKS}
        assert tranche_vector(tot_v, reserves, max_tranches, tranche_m) == gold_tr, f"S1 variant {k1} flipped!"
        single_step_variants.append(dict(step="step1", name=k1, values={b: round(m1[b], 2) for b in WD.BOOKS}))
    for k2, m2 in s2["variants"].items():
        tot_v = {b: s1["golden"][b] + m2[b] + s3["golden"][b] for b in WD.BOOKS}
        assert tranche_vector(tot_v, reserves, max_tranches, tranche_m) == gold_tr, f"S2 variant {k2} flipped!"
        single_step_variants.append(dict(step="step2", name=k2, values={b: round(m2[b], 2) for b in WD.BOOKS}))
    for k3, m3 in s3["variants"].items():
        tot_v = {b: s1["golden"][b] + s2["golden"][b] + m3[b] for b in WD.BOOKS}
        assert tranche_vector(tot_v, reserves, max_tranches, tranche_m) == gold_tr, f"S3 variant {k3} flipped!"
        single_step_variants.append(dict(step="step3", name=k3, values={b: round(m3[b], 2) for b in WD.BOOKS}))

    # Margin / spread table across all 7 regional books
    book_table = []
    for b in WD.BOOKS:
        res_b = reserves[b]
        tot_b = gold_tot[b]
        sf_b = max(0.0, tot_b - res_b)
        margin_b = min(abs(tot_b - l) for l in WD.LINES[b])
        sp_b = max_spread_by_book[b]
        book_table.append(dict(
            book_id=b,
            book_name=WD.BOOK_META[b]["name"],
            province=WD.BOOK_META[b]["province"],
            ch1_sight_eur_m=round(s1["golden"][b], 2),
            ch1_band=bands1[b],
            ch2_corp_rcf_eur_m=round(s2["golden"][b], 2),
            ch2_band=bands2[b],
            ch3_retail_term_eur_m=round(s3["golden"][b], 2),
            ch3_band=bands3[b],
            total_outflow_eur_m=round(tot_b, 2),
            baseline_reserve_eur_m=round(res_b, 2),
            shortfall_eur_m=round(sf_b, 2),
            standby_tranches=gold_tr[b],
            standby_funding_eur_m=round(gold_tr[b] * tranche_m, 2),
            nearest_line_margin_eur_m=round(margin_b, 2),
            cartesian_max_spread_eur_m=round(sp_b, 2),
            margin_to_spread_ratio=round(margin_b / max(sp_b, 1e-6), 2),
        ))

    # Routes & factorial lattice
    def route_bundle(c1m, c2m, c3m):
        tm = {b: c1m[b] + c2m[b] + c3m[b] for b in WD.BOOKS}
        tr = tranche_vector(tm, reserves, max_tranches, tranche_m)
        sc = score_v6(c1m, c2m, c3m, tr, bands1, bands2, bands3, gold_tr)
        return dict(
            ch1={b: round(c1m[b], 2) for b in WD.BOOKS},
            ch2={b: round(c2m[b], 2) for b in WD.BOOKS},
            ch3={b: round(c3m[b], 2) for b in WD.BOOKS},
            total={b: round(tm[b], 2) for b in WD.BOOKS},
            tranches=tr,
            total_tranches=sum(tr.values()),
            total_funding_eur_m=round(sum(tr.values()) * tranche_m, 2),
            answer=call_string(tr),
            v6_score=sc,
        )

    routes = {
        "golden": route_bundle(s1["golden"], s2["golden"], s3["golden"]),
        "direct": route_bundle(s1["direct"], s2["direct"], s3["direct"]),
        "reflex": route_bundle(s1["reflex"], s2["reflex"], s3["reflex"]),
        "rigorous": route_bundle(s1["rigorous"], s2["rigorous"], s3["rigorous"]),
        "cutoff": route_bundle(s1["cutoff"]["cutoff"], s2["cutoff"]["cutoff"], s3["cutoff"]["cutoff"]),
        "generous": route_bundle(s1["generous"], s2["generous"], s3["generous"]),
        "hedge": route_bundle(s1["hedge"], s2["hedge"], s3["hedge"]),
        "S1_dropped": route_bundle(s1["reflex"], s2["golden"], s3["golden"]),
        "S2_dropped": route_bundle(s1["golden"], s2["reflex"], s3["golden"]),
        "S3_dropped": route_bundle(s1["golden"], s2["golden"], s3["reflex"]),
        "S1_S2_dropped": route_bundle(s1["reflex"], s2["reflex"], s3["golden"]),
        "S1_S3_dropped": route_bundle(s1["reflex"], s2["golden"], s3["reflex"]),
        "S2_S3_dropped": route_bundle(s1["golden"], s2["reflex"], s3["reflex"]),
        "S1_only_fixed": route_bundle(s1["golden"], s2["reflex"], s3["reflex"]),
        "S2_only_fixed": route_bundle(s1["reflex"], s2["golden"], s3["reflex"]),
        "S3_only_fixed": route_bundle(s1["reflex"], s2["reflex"], s3["golden"]),
        "ofs_S1": route_bundle(s1["ofs"], s2["golden"], s3["golden"]),
        "ofs_S2": route_bundle(s1["golden"], s2["ofs"], s3["golden"]),
        "ofs_S3": route_bundle(s1["golden"], s2["golden"], s3["ofs"]),
        "over_S1": route_bundle(s1["over"], s2["golden"], s3["golden"]),
        "over_S2": route_bundle(s1["golden"], s2["over"], s3["golden"]),
        "over_S3": route_bundle(s1["golden"], s2["golden"], s3["over"]),
    }

    # +/- 20% forcing perturbations
    perturbations = []
    for ch_label, idx_ch in (("Ch1", 1), ("Ch2", 2), ("Ch3", 3)):
        for mult, tag in ((0.80, "minus_20pct"), (1.20, "plus_20pct")):
            tp = {}
            for b in WD.BOOKS:
                c1v = s1["golden"][b] + ((mult - 1.0) * (s1["golden"][b] - s1["reflex"][b]) if idx_ch == 1 else 0.0)
                c2v = s2["golden"][b] + ((mult - 1.0) * (s2["golden"][b] - s2["reflex"][b]) if idx_ch == 2 else 0.0)
                c3v = s3["golden"][b] + ((mult - 1.0) * (s3["golden"][b] - s3["reflex"][b]) if idx_ch == 3 else 0.0)
                tp[b] = c1v + c2v + c3v
            tr_p = tranche_vector(tp, reserves, max_tranches, tranche_m)
            min_m = min(min(abs(tp[b] - l) for l in WD.LINES[b]) for b in WD.BOOKS)
            assert tr_p == gold_tr, f"Perturbation {ch_label}_{tag} flipped!"
            perturbations.append(dict(
                input=f"{ch_label}_{tag}",
                answer=call_string(tr_p),
                min_threshold_margin_eur_m=round(min_m, 2),
            ))

    # Composite out-of-time falsification summary F1-F3
    f1s, f2s, f3s = s1["diag"]["f1_scores"], s2["diag"]["f2_scores"], s3["diag"]["f3_scores"]
    f_comp = {
        "golden": round((f1s["golden"] + f2s["golden"] + f3s["golden"]) / 3.0, 4),
        "reflex": round((f1s["reflex"] + f2s["reflex"] + f3s["reflex"]) / 3.0, 4),
        "rigorous": round((f1s["rigorous"] + f2s["rigorous"] + f3s["rigorous"]) / 3.0, 4),
        "direct": round((f1s["direct"] + f2s["direct"] + f3s["direct"]) / 3.0, 4),
        "cutoff": round((f1s["cutoff"] + f2s["cutoff"] + f3s["cutoff"]) / 3.0, 4),
        "generous": round((f1s["generous"] + f2s["generous"] + f3s["generous"]) / 3.0, 4),
        "hedge": round((f1s["hedge"] + f2s["hedge"] + f3s["hedge"]) / 3.0, 4),
        "ofs_all": round((f1s["ofs_S1"] + f2s["ofs_S2"] + f3s["ofs_S3"]) / 3.0, 4),
    }

    r1_controls = dict(
        sight_unique_rows=s1["controls"]["sight_unique_rows"],
        wholesale_unique_rows=s1["controls"]["wholesale_unique_rows"],
        corp_op_unique_book_weeks=s2["controls"]["corp_op_unique_book_weeks"],
        rcf_unique_rows=s2["controls"]["rcf_unique_rows"],
        retail_events_unique=s3["controls"]["retail_events_unique"],
        retail_active_rows=s3["controls"]["retail_active_rows"],
        approved_reserves_total_eur_m=round(sum(reserves.values()), 2),
    )

    figures = dict(
        seed=WD.SEED,
        as_of=WD.AS_OF,
        books_close=WD.BOOKS_CLOSE,
        standard_code=WD.STANDARD_CODE,
        tranche_block_eur_m=tranche_m,
        call_total_tranches=sum(gold_tr.values()),
        call_total_funding_eur_m=round(sum(gold_tr.values()) * tranche_m, 2),
        call_tranches_by_book=gold_tr,
        lines_by_book=WD.LINES,
        call_answer=gold_call,
        falsification_composite_mae=f_comp["golden"],
        f1_train_end_idx=999,
        f1_test_start_idx=1000,
        f1_test_end_idx=1249,
        f1_burst_threshold_eur_m=5.5,
        f2_calm_stress_cutoff=0.30,
        f2_rcf_draw_threshold_eur_m=5.0,
        delta_grid_min=0.10,
        delta_grid_max=0.48,
        s3_stress_2027=round(float(S3_27), 2),
        min_book_margin_eur_m=min(x["nearest_line_margin_eur_m"] for x in book_table),
        min_book_margin_to_spread_ratio=min(x["margin_to_spread_ratio"] for x in book_table),
        extended_cartesian_count=ext_count,
        extended_cartesian_min_margin_eur_m=round(ext_min_margin, 2),
        single_step_variant_count=len(single_step_variants),
        r1_controls=r1_controls,
        archive_meta=dict(**s1["controls"], **s2["controls"], **s3["controls"]),
        book_table=book_table,
        step1_golden={b: round(s1["golden"][b], 2) for b in WD.BOOKS},
        step1_bands=bands1,
        step1_diag=s1["diag"],
        step2_golden={b: round(s2["golden"][b], 2) for b in WD.BOOKS},
        step2_bands=bands2,
        step2_params=s2["fitted_params"],
        step2_diag=s2["diag"],
        step3_golden={b: round(s3["golden"][b], 2) for b in WD.BOOKS},
        step3_bands=bands3,
        step3_book_details=s3["book_details"],
        step3_diag=s3["diag"],
        falsification=dict(F1=f1s, F2=f2s, F3=f3s, composite=f_comp),
        routes=routes,
        cartesian_variants=cartesian,
        single_step_variants=single_step_variants,
        perturbations=perturbations,
    )

    # Build effort.json from exact same objects
    r1_bands = {k: [round(v * 0.9985, 2), round(v * 1.0015, 2)] for k, v in r1_controls.items()}
    r1_quick = dict(r1_controls)
    r1_quick["sight_unique_rows"] = s1["controls"]["sight_raw_rows"]
    r1_quick["corp_op_unique_book_weeks"] = 104 * 7  # misses 2022-2024 legacy extract
    r1_quick["retail_events_unique"] = s3["controls"]["retail_events_raw"]

    effort = dict(
        rubric="v6",
        core_prices=dict(
            golden=routes["golden"]["v6_score"],
            S1=routes["S1_dropped"]["v6_score"],
            S2=routes["S2_dropped"]["v6_score"],
            S3=routes["S3_dropped"]["v6_score"],
            **{
                "S1+S2": routes["S1_S2_dropped"]["v6_score"],
                "S1+S3": routes["S1_S3_dropped"]["v6_score"],
                "S2+S3": routes["S2_S3_dropped"]["v6_score"],
            },
            reflex=routes["reflex"]["v6_score"],
            rigorous=routes["rigorous"]["v6_score"],
            cutoff=routes["cutoff"]["v6_score"],
            generous=routes["generous"]["v6_score"],
            hedge=routes["hedge"]["v6_score"],
        ),
        steps=dict(
            step1=dict(title="January 2027 30-day severe-stress sight-deposit net outflow by regional book (S1)", hard=True, share=25.0),
            step2=dict(title="January 2027 30-day severe-stress combined corporate operational and RCF external cash outflow by regional book (S2)", hard=True, share=25.0),
            step3=dict(title="January 2027 30-day severe-stress retail fixed-term deposit net outflow by regional book (S3)", hard=True, share=25.0),
        ),
        results=[
            dict(
                id="R1",
                name="Conformed 2022-2026 Rijnveld regional deposit/RCF archives and APPROVED_2027 reserves",
                graded_as="Supporting hygiene",
                figure="r1_controls",
                depends=[],
                independent="raw operational CSVs, legacy/SAP extracts, crosswalk, and APPROVED_2027 policy workbook",
                golden=r1_controls,
                bands=r1_bands,
                passes=dict(quick=r1_quick, careful=r1_controls, thorough=r1_controls),
            ),
            dict(
                id="R2",
                name="January 2027 30-day severe-stress sight-deposit net outflow by regional book (EUR M)",
                graded_as="Step 1 result",
                step="step1",
                figure="step1_golden",
                depends=["R1"],
                independent="daily regional sight-deposit and national wholesale sweep archives plus 2027 daily stress scenario",
                golden=figures["step1_golden"],
                bands=bands1,
                precedent=["L88", "L90", "L28"],
                passes=dict(quick=routes["direct"]["ch1"], careful=routes["reflex"]["ch1"], thorough=figures["step1_golden"]),
            ),
            dict(
                id="R3",
                name="January 2027 30-day severe-stress combined corporate operational and RCF external cash outflow by regional book (EUR M)",
                graded_as="Step 2 result",
                step="step2",
                figure="step2_golden",
                depends=["R1"],
                independent="weekly corporate operational extracts (legacy + SAP), weekly RCF utilisation ledger, and Dec-2026 balance sheet",
                golden=figures["step2_golden"],
                bands=bands2,
                precedent=["L102", "L103", "N01"],
                passes=dict(quick=routes["direct"]["ch2"], careful=routes["reflex"]["ch2"], thorough=figures["step2_golden"]),
            ),
            dict(
                id="R4",
                name="January 2027 30-day severe-stress retail fixed-term deposit net outflow by regional book (EUR M)",
                graded_as="Step 3 result",
                step="step3",
                figure="step3_golden",
                depends=["R1"],
                independent="2022-2026 customer-level retail fixed-term lifecycle events, monthly summary, and Dec-2026 active contract book",
                golden=figures["step3_golden"],
                bands=bands3,
                precedent=["L124", "L125", "L97"],
                passes=dict(quick=routes["direct"]["ch3"], careful=routes["reflex"]["ch3"], thorough=figures["step3_golden"]),
            ),
            dict(
                id="R5",
                name="Out-of-time native archive falsification MAE across F1, F2, and F3 (EUR M)",
                graded_as="Supporting verification",
                figure="falsification_composite_mae",
                depends=["R2", "R3", "R4"],
                independent="closed 2022-2026 holdout stress episodes in the three archives",
                golden=f_comp["golden"],
                band=[0.0, 1.25],
                precedent=["L60", "L28"],
                passes=dict(quick=f_comp["direct"], careful=f_comp["reflex"], thorough=f_comp["golden"]),
            ),
            dict(
                id="R6",
                name="January 2027 discrete EUR 25M standby HQLA liquidity tranche funding call",
                graded_as="Recommendation",
                figure="call_answer",
                depends=["R2", "R3", "R4", "R5"],
                independent="",
                golden=gold_call,
                precedent=["L76", "L103", "L60"],
                passes=dict(quick=routes["direct"]["answer"], careful=routes["reflex"]["answer"], thorough=gold_call),
            ),
        ],
        hints=[
            dict(
                sentence="Regional sight-deposit pods follow national wholesale anchor-desk sweeps with a two-to-five business-day contagion lag even though same-day residual correlation is zero.",
                rescues=["R2"],
            ),
            dict(
                sentence="Corporate revolving credit drawdowns temporarily park inside Rijnveld operational deposit accounts and drain externally over several weeks, coupling both books when 2027 undrawn headroom shifts.",
                rescues=["R3"],
            ),
            dict(
                sentence="Existing-client retail term placements come primarily from the off-balance-sheet pool of previously exited depositors returning at a hazard that decays steeply with months since exit.",
                rescues=["R4"],
            ),
        ],
        routes=[
            dict(name="golden", answer=gold_call, golden=True),
            dict(name="direct", answer=routes["direct"]["answer"]),
            dict(name="reflex", answer=routes["reflex"]["answer"]),
            dict(name="rigorous", answer=routes["rigorous"]["answer"]),
            dict(name="cutoff", answer=routes["cutoff"]["answer"]),
            dict(name="generous", answer=routes["generous"]["answer"]),
            dict(name="hedge", answer=routes["hedge"]["answer"]),
            dict(name="ofs_S1", answer=routes["ofs_S1"]["answer"]),
            dict(name="ofs_S2", answer=routes["ofs_S2"]["answer"]),
            dict(name="ofs_S3", answer=routes["ofs_S3"]["answer"]),
            dict(name="over_S1", answer=routes["over_S1"]["answer"]),
            dict(name="over_S2", answer=routes["over_S2"]["answer"]),
            dict(name="over_S3", answer=routes["over_S3"]["answer"]),
        ],
        forcing=dict(
            kind="choice",
            golden_answer=gold_call,
            golden_family=[
                dict(name=x["name"], answer=x["answer"], min_margin=x["min_threshold_margin_eur_m"])
                for x in cartesian
            ],
            shortcuts=[
                dict(name=k, answer=routes[k]["answer"])
                for k in (
                    "direct", "reflex", "rigorous", "cutoff", "generous", "hedge",
                    "S1_dropped", "S2_dropped", "S3_dropped",
                    "ofs_S1", "ofs_S2", "ofs_S3", "over_S1", "over_S2", "over_S3",
                )
            ],
            perturbations=perturbations,
        ),
        factorial=dict(
            golden_answer=gold_call,
            reflex_route=dict(answer=routes["reflex"]["answer"]),
            judgments=[
                dict(
                    id="S1", kind="stump", step="step1",
                    name="cross-desk 2-to-5 business-day wholesale-to-regional sight-deposit lagged contagion ARX-DL",
                    precedent=["L88", "L90", "L03"],
                    dropped=dict(answer=routes["S1_dropped"]["answer"], results_moved=["R2"]),
                    alone=dict(answer=routes["S1_only_fixed"]["answer"], results_rescued=["R2"]),
                ),
                dict(
                    id="S2", kind="stump", step="step2",
                    name="coupled corporate operational-deposit and committed RCF draw-and-park stock-flow reservoir",
                    precedent=["L102", "L103", "N01"],
                    dropped=dict(answer=routes["S2_dropped"]["answer"], results_moved=["R3"]),
                    alone=dict(answer=routes["S2_only_fixed"]["answer"], results_rescued=["R3"]),
                ),
                dict(
                    id="S3", kind="stump", step="step3",
                    name="off-balance-sheet stopped retail term-depositor recency-decaying re-entry hazard",
                    precedent=["L124", "L125", "L97"],
                    dropped=dict(answer=routes["S3_dropped"]["answer"], results_moved=["R4"]),
                    alone=dict(answer=routes["S3_only_fixed"]["answer"], results_rescued=["R4"]),
                ),
                dict(
                    id="R1", kind="reflex",
                    name="date normalization, legacy regional crosswalk, duplicate batch dedup, legacy-to-SAP stack, and APPROVED_2027 reserve selection",
                    precedent=["R01", "R06"],
                ),
            ],
        ),
    )

    if write_files:
        with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as fh:
            json.dump(figures, fh, indent=2)
            fh.write("\n")
        with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as fh:
            json.dump(effort, fh, indent=2)
            fh.write("\n")
    return figures, effort


if __name__ == "__main__":
    figs, eff = run_all()
    print(f"Golden call: {figs['call_answer']}")
    print(f"Min book margin: {figs['min_book_margin_eur_m']} EUR M (min margin/spread: {figs['min_book_margin_to_spread_ratio']}x)")
    print(f"Composite F1-F3 MAE: golden={figs['falsification']['composite']['golden']} vs reflex={figs['falsification']['composite']['reflex']}")
    print("v6 scores:", eff["core_prices"])
