#!/usr/bin/env python3
"""analysis.py: Reads ONLY the shipped files under task38/target/ (never core.py's simulated
arrays), cleans Layer 1 operational mess, executes all Golden, 64 Cartesian valid-variant,
forcing, multi-seed, shortcut, and archive-falsification computations, and emits both
task38/generator/figures.json and task38/generator/effort.json from one single source of truth.

    python3 task38/generator/analysis.py
"""
import csv
import datetime as dt
import json
import math
import os
import sys
import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as C  # noqa: E402
import world as WD  # noqa: E402

MC_SEED = C.BOOTSTRAP_SEED  # 380401


def _parse_date(s):
    s = s.strip()
    if "." in s:
        return dt.datetime.strptime(s, "%d.%m.%Y").date()
    return dt.datetime.strptime(s, "%Y-%m-%d").date()


def _parse_ts(s):
    s = s.strip()
    if not s:
        return None
    if "." in s:
        return dt.datetime.strptime(s, "%d.%m.%Y %H:%M:%S")
    if "T" in s:
        return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%S")
    return dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S")


def _floor2(x):
    return math.floor(x * 100.0 + 1e-12) / 100.0


def _ceil2(x):
    return math.ceil(x * 100.0 - 1e-12) / 100.0


def load_pack(target_dir):
    """Read and clean all in-scope operational archives from target_dir (never reads distractors)."""
    # 1. candidate_fraud_suites_2028.json
    with open(os.path.join(target_dir, WD.FILES["suites"]), encoding="utf-8") as fh:
        suites_doc = json.load(fh)
    suites = [s["suite_id"] for s in suites_doc["suites"]]
    suite_map = {s["suite_id"]: s for s in suites_doc["suites"]}
    x_base_map = suites_doc["dec_2027_baseline"]["cnp_3ds2_challenge_rate_pct"]
    base_cutoffs = suites_doc["dec_2027_baseline"]["instant_wire_trigger_cutoffs"]

    # 2. limmat_commercial_outlook_2028.xlsx (data_only=True; read input cells directly)
    wb = load_workbook(os.path.join(target_dir, WD.FILES["outlook"]), data_only=False)
    ws_cnp = wb["CNP_Volume_2028"]
    verticals = []
    vol_2028 = []
    r_2028_xlsx = {}
    for r_i in range(5, 17):
        v = str(ws_cnp.cell(r_i, 1).value).strip().lower()
        verticals.append(v)
        vol_2028.append(float(ws_cnp.cell(r_i, 3).value))
        r_2028_xlsx[v] = float(ws_cnp.cell(r_i, 5).value)
    vol_2028 = np.array(vol_2028, dtype=float)
    v_idx = {v: i for i, v in enumerate(verticals)}
    x_base = np.array([float(x_base_map[v]) for v in verticals], dtype=float)

    ws_bo = wb["BustOut_Outlook_2028"]
    segments = []
    stock_2028, open_2028, close_2028, vol_bo_2028 = [], [], [], []
    for r_i in range(5, 9):
        seg = str(ws_bo.cell(r_i, 1).value).strip().lower()
        segments.append(seg)
        stock_2028.append(float(ws_bo.cell(r_i, 3).value))
        open_2028.append(float(ws_bo.cell(r_i, 4).value))
        close_2028.append(float(ws_bo.cell(r_i, 5).value))
        vol_bo_2028.append(float(ws_bo.cell(r_i, 6).value) / 1e6)
    seg_idx = {s: i for i, s in enumerate(segments)}
    stock_2028 = np.array(stock_2028, dtype=float)
    open_2028 = np.array(open_2028, dtype=float)
    close_2028 = np.array(close_2028, dtype=float)
    vol_bo_2028 = np.array(vol_bo_2028, dtype=float)

    # 3. swiss_scheme_quarterly_telemetry.csv
    r_vq = np.zeros((len(verticals), 12), dtype=float)
    r_2028 = np.zeros(len(verticals), dtype=float)
    q_map = {f"{y}Q{q}": (y - 2025) * 4 + (q - 1) for y in (2025, 2026, 2027) for q in (1, 2, 3, 4)}
    scheme_rows = 0
    with open(os.path.join(target_dir, WD.FILES["scheme"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            scheme_rows += 1
            v = row["vertical_tier"].strip().lower()
            qlbl = row["quarter"].strip()
            rv = float(row["market_3ds_challenge_rate_pct"])
            if qlbl in q_map:
                r_vq[v_idx[v], q_map[qlbl]] = rv
            elif qlbl == "2028_OUTLOOK":
                r_2028[v_idx[v]] = rv

    # 4. cnp_merchant_monthly_2025_2027.csv
    cnp_raw_rows = 0
    cnp_seen = set()
    cnp_dups = 0
    cnp_excl = 0
    cnp_recs = {}  # (merchant_id, t_idx) -> (v, vol_m, x, y_bps)
    merch_vert = {}
    with open(os.path.join(target_dir, WD.FILES["cnp"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cnp_raw_rows += 1
            rid = row["record_id"].strip()
            if rid in cnp_seen:
                cnp_dups += 1
                continue
            cnp_seen.add(rid)
            st = row["account_status"].strip().upper()
            if st != "ACTIVE_25_27":
                cnp_excl += 1
                continue
            mid = row["merchant_id"].strip()
            vert = row["vertical_tier"].strip().lower()
            md = _parse_date(row["month_date"])
            t = (md.year - 2025) * 12 + (md.month - 1)
            vol_chf = float(row["gross_cnp_volume_chf"])
            x_val = float(row["challenge_rate_pct"])
            loss_chf = float(row["cnp_fraud_loss_chf"])
            y_bps = 1e4 * loss_chf / vol_chf
            merch_vert[mid] = v_idx[vert]
            cnp_recs[(mid, t)] = (v_idx[vert], vol_chf / 1e6, x_val, y_bps)

    merch_list = sorted(merch_vert.keys())
    n_m = len(merch_list)
    n_t = 36
    v_of_m = np.array([merch_vert[mid] for mid in merch_list], dtype=int)
    x_mt = np.zeros((n_m, n_t), dtype=float)
    vol_mt = np.zeros((n_m, n_t), dtype=float)
    y_mt = np.zeros((n_m, n_t), dtype=float)
    for mi, mid in enumerate(merch_list):
        for t in range(n_t):
            _, vm, xv, yv = cnp_recs[(mid, t)]
            vol_mt[mi, t] = vm
            x_mt[mi, t] = xv
            y_mt[mi, t] = yv
    q_of_t = np.arange(n_t) // 3
    r_mt = r_vq[v_of_m][:, q_of_t]
    u_mt = x_mt - r_mt
    cross_mt = (u_mt >= 0.0).astype(float)

    # 5. desk_shift_roster_2028.csv
    dow_idx_map = {name.lower(): i for i, name in enumerate(WD.DOW_NAMES)}
    roster = np.zeros((7, 24), dtype=int)
    with open(os.path.join(target_dir, WD.FILES["roster"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            d_i = dow_idx_map[row["day_of_week"].strip().lower()]
            h_i = int(row["hour_cet"].strip())
            roster[d_i, h_i] = int(row["analysts_on_duty"].strip())

    # 6. instant_wire_alerts_2025_2027.csv
    cor_idx = {c: i for i, c in enumerate(C.CORRIDORS)}
    mod_idx = {m: i for i, m in enumerate(C.MODULES)}
    wa_raw = 0
    wa_dups = 0
    wa_seen = set()
    wa_list = []
    with open(os.path.join(target_dir, WD.FILES["wire_alerts"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            wa_raw += 1
            aid = row["alert_id"].strip()
            if aid in wa_seen:
                wa_dups += 1
                continue
            wa_seen.add(aid)
            t_dt = _parse_ts(row["tx_ts"])
            t_min = WD.dt_to_minutes(t_dt)
            c_i = cor_idx[row["corridor"].strip().lower()]
            m_i = mod_idx[row["trigger_module"].strip().upper()]
            sc = float(row["trigger_score"])
            amt = float(row["wire_amount_chf"])
            frd = int(row["is_confirmed_fraud"])
            wa_list.append((t_min, aid, c_i, m_i, sc, amt, frd))
    wa_list.sort(key=lambda r: (r[0], r[1]))
    w_ts = np.array([r[0] for r in wa_list], dtype=float)
    w_cor = np.array([r[2] for r in wa_list], dtype=int)
    w_mod = np.array([r[3] for r in wa_list], dtype=int)
    w_sc = np.array([r[4] for r in wa_list], dtype=float)
    w_amt = np.array([r[5] for r in wa_list], dtype=float)
    w_frd = np.array([r[6] for r in wa_list], dtype=int)

    # 7. recall_settlement_log_2025_2027.csv
    rc_raw = 0
    rc_dups = 0
    rc_seen = set()
    rc_list = []
    with open(os.path.join(target_dir, WD.FILES["recall_log"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            rc_raw += 1
            cid = row["case_id"].strip()
            if cid in rc_seen:
                rc_dups += 1
                continue
            rc_seen.add(cid)
            t_arr = WD.dt_to_minutes(_parse_ts(row["tx_ts"]))
            t_st = WD.dt_to_minutes(_parse_ts(row["review_start_ts"]))
            t_en = WD.dt_to_minutes(_parse_ts(row["review_end_ts"]))
            c_i = cor_idx[row["corridor"].strip().lower()]
            amt = float(row["wire_amount_chf"])
            frd = int(row["is_confirmed_fraud"])
            rec = float(row["recovered_chf"])
            rc_list.append((t_arr, t_st, t_en, cid, c_i, amt, frd, rec))
    rc_list.sort(key=lambda r: (r[0], r[1], r[3]))
    b_ts = np.array([r[0] for r in rc_list], dtype=float)
    b_st = np.array([r[1] for r in rc_list], dtype=float)
    b_en = np.array([r[2] for r in rc_list], dtype=float)
    b_cor = np.array([r[4] for r in rc_list], dtype=int)
    b_amt = np.array([r[5] for r in rc_list], dtype=float)
    b_frd = np.array([r[6] for r in rc_list], dtype=int)
    b_rec = np.array([r[7] for r in rc_list], dtype=float)
    b_svc = b_en - b_st
    b_del = b_en - b_ts
    fifo_violations = int(np.sum(np.diff(b_st) < -1e-6))

    # 8. portfolio_bustout_monthly_2025_2027.csv
    sp_ids = [sp["sub_portfolio_id"] for sp in WD.SUB_PORTFOLIOS]
    sp_idx_map = {sp["sub_portfolio_id"]: sp["p_idx"] for sp in WD.SUB_PORTFOLIOS}
    seg_of_p = np.array([seg_idx[sp["segment"]] for sp in WD.SUB_PORTFOLIOS], dtype=int)
    n_p = len(sp_ids)

    bo_raw = 0
    bo_dups = 0
    bo_seen = set()
    stock_panel = np.zeros((n_p, n_t), dtype=float)
    vol_panel = np.zeros((n_p, n_t), dtype=float)
    loss_k_panel = np.zeros((n_p, n_t), dtype=float)
    with open(os.path.join(target_dir, WD.FILES["bustout"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            bo_raw += 1
            mid = row["monthly_id"].strip()
            if mid in bo_seen:
                bo_dups += 1
                continue
            bo_seen.add(mid)
            p_i = sp_idx_map[row["sub_portfolio_id"].strip().lower()]
            md = _parse_date(row["month_date"])
            t = (md.year - 2025) * 12 + (md.month - 1)
            stock_panel[p_i, t] = float(row["active_merchants"])
            vol_panel[p_i, t] = float(row["monthly_volume_chf"]) / 1e6
            loss_k_panel[p_i, t] = float(row["bustout_loss_chf"]) / 1000.0

    # 9. merchant_lifecycle_events_2025_2027.csv
    lc_raw = 0
    lc_dups = 0
    lc_excl = 0
    lc_seen = set()
    s0_rebuilt = np.zeros(n_p, dtype=int)
    opens_rebuilt = np.zeros((n_p, n_t), dtype=float)
    closes_rebuilt = np.zeros((n_p, n_t), dtype=float)
    t0_cutoff = dt.datetime(2025, 1, 1, 0, 0, 0)
    with open(os.path.join(target_dir, WD.FILES["lifecycle"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            lc_raw += 1
            lid = row["lifecycle_id"].strip()
            if lid in lc_seen:
                lc_dups += 1
                continue
            lc_seen.add(lid)
            st = row["registry_status"].strip().upper()
            if st not in ("ACTIVE_25_27", "CLOSED_25_27"):
                lc_excl += 1
                continue
            p_i = sp_idx_map[row["sub_portfolio_id"].strip().lower()]
            o_dt = _parse_ts(row["opened_ts"])
            c_dt = _parse_ts(row["closed_ts"])
            if o_dt < t0_cutoff:
                if c_dt is None or c_dt >= t0_cutoff:
                    s0_rebuilt[p_i] += 1
            else:
                t_o = (o_dt.year - 2025) * 12 + (o_dt.month - 1)
                if 0 <= t_o < n_t:
                    opens_rebuilt[p_i, t_o] += 1.0
            if c_dt is not None and c_dt >= t0_cutoff:
                t_c = (c_dt.year - 2025) * 12 + (c_dt.month - 1)
                if 0 <= t_c < n_t:
                    closes_rebuilt[p_i, t_c] += 1.0

    stock_rebuilt = np.zeros((n_p, n_t), dtype=float)
    stock_start_rebuilt = np.zeros((n_p, n_t), dtype=float)
    stock_end_rebuilt = np.zeros((n_p, n_t), dtype=float)
    cur = s0_rebuilt.astype(float).copy()
    for t in range(n_t):
        stock_start_rebuilt[:, t] = cur
        stock_rebuilt[:, t] = cur + 0.5 * (opens_rebuilt[:, t] - closes_rebuilt[:, t])
        cur = cur + opens_rebuilt[:, t] - closes_rebuilt[:, t]
        stock_end_rebuilt[:, t] = cur
    max_stock_closure_err = float(np.max(np.abs(stock_rebuilt - stock_panel)))

    return {
        "suites": suites,
        "suite_map": suite_map,
        "verticals": verticals,
        "vol_2028": vol_2028,
        "x_base": x_base,
        "r_vq": r_vq,
        "r_2028": r_2028,
        "r_2028_xlsx": np.array([r_2028_xlsx[v] for v in verticals], dtype=float),
        "v_of_m": v_of_m,
        "x_mt": x_mt,
        "u_mt": u_mt,
        "cross_mt": cross_mt,
        "vol_mt": vol_mt,
        "y_mt": y_mt,
        "roster": roster,
        "base_cutoffs": base_cutoffs,
        "w_ts": w_ts,
        "w_cor": w_cor,
        "w_mod": w_mod,
        "w_sc": w_sc,
        "w_amt": w_amt,
        "w_frd": w_frd,
        "b_ts": b_ts,
        "b_st": b_st,
        "b_en": b_en,
        "b_cor": b_cor,
        "b_amt": b_amt,
        "b_frd": b_frd,
        "b_rec": b_rec,
        "b_svc": b_svc,
        "b_del": b_del,
        "fifo_violations": fifo_violations,
        "segments": segments,
        "seg_of_p": seg_of_p,
        "stock_panel": stock_panel,
        "stock_rebuilt": stock_rebuilt,
        "stock_start_rebuilt": stock_start_rebuilt,
        "stock_end_rebuilt": stock_end_rebuilt,
        "opens": opens_rebuilt,
        "closes": closes_rebuilt,
        "vol_panel": vol_panel,
        "loss_k_panel": loss_k_panel,
        "stock_2028": stock_2028,
        "open_2028": open_2028,
        "close_2028": close_2028,
        "vol_bo_2028": vol_bo_2028,
        "hygiene": {
            "months_in_archive": n_t,
            "cnp_raw_rows": cnp_raw_rows,
            "cnp_dups_removed": cnp_dups,
            "cnp_excluded_rows": cnp_excl,
            "cnp_active_rows": n_m * n_t,
            "cnp_active_merchants": n_m,
            "scheme_rows": scheme_rows,
            "wire_alerts_raw": wa_raw,
            "wire_alerts_dups": wa_dups,
            "wire_alerts_unique": len(wa_list),
            "recall_raw": rc_raw,
            "recall_dups": rc_dups,
            "recall_unique": len(rc_list),
            "fifo_violations": fifo_violations,
            "bustout_raw": bo_raw,
            "bustout_dups": bo_dups,
            "bustout_unique": n_p * n_t,
            "lifecycle_raw": lc_raw,
            "lifecycle_dups": lc_dups,
            "lifecycle_excluded": lc_excl,
            "lifecycle_in_scope": len(lc_seen) - lc_excl,
            "max_stock_closure_err": max_stock_closure_err,
        },
    }


def _twfe(arr):
    return arr - arr.mean(axis=1, keepdims=True) - arr.mean(axis=0, keepdims=True) + arr.mean()


def run_step1(p):
    """Estimate Step 1 (CNP card-testing rival-benchmark crossing) solely from cleaned pack data."""
    suites = p["suites"]
    verticals = p["verticals"]
    n_v = len(verticals)
    v_of_m = p["v_of_m"]
    x_mt, u_mt, cross_mt, vol_mt, y_mt = p["x_mt"], p["u_mt"], p["cross_mt"], p["vol_mt"], p["y_mt"]
    x_base, r_2028, vol_2028 = p["x_base"], p["r_2028"], p["vol_2028"]
    dx_by_suite = {
        m: np.array([float(p["suite_map"][m]["cnp_target_3ds2_challenge_rate_pct"][v]) for v in verticals]) - x_base
        for m in suites
    }

    def _proj(b_bel, b_abv, dv):
        out = {}
        detail = {}
        for m in suites:
            xn = x_base + dx_by_suite[m]
            u0 = x_base - r_2028
            u1 = xn - r_2028
            y0 = b_bel * x_base + (b_abv - b_bel) * np.maximum(0.0, u0) - dv * (u0 >= 0.0)
            y1 = b_bel * xn + (b_abv - b_bel) * np.maximum(0.0, u1) - dv * (u1 >= 0.0)
            per_v = vol_2028 * 1e-4 * (y0 - y1)
            out[m] = float(np.sum(per_v))
            detail[m] = [float(z) for z in per_v]
        return out, detail

    # Variant 1 (Golden): Balanced merchant-FE + month-FE TWFE
    y_d = _twfe(y_mt).ravel()
    x_d = _twfe(x_mt).ravel()
    up_d = _twfe(np.maximum(0.0, u_mt)).ravel()
    cols_v1 = [x_d, up_d] + [_twfe((v_of_m == v)[:, None] * cross_mt).ravel() for v in range(n_v)]
    c1, _, _, _ = np.linalg.lstsq(np.column_stack(cols_v1), y_d, rcond=None)
    b_bel_1, b_abv_1, dv_1 = float(c1[0]), float(c1[0] + c1[1]), -c1[2:]
    golden, golden_by_v = _proj(b_bel_1, b_abv_1, dv_1)

    # Variant 2: First-difference within-merchant crossing regression
    dy = np.diff(y_mt, axis=1)
    dx = np.diff(x_mt, axis=1)
    du_pos = np.diff(np.maximum(0.0, u_mt), axis=1)
    dcross = np.diff(cross_mt, axis=1)
    dy_d = (dy - dy.mean(axis=0, keepdims=True)).ravel()
    dx_d = (dx - dx.mean(axis=0, keepdims=True)).ravel()
    dup_d = (du_pos - du_pos.mean(axis=0, keepdims=True)).ravel()
    cols_fd = [dx_d, dup_d]
    for v in range(n_v):
        dcv = (v_of_m == v)[:, None] * dcross
        cols_fd.append((dcv - dcv.mean(axis=0, keepdims=True)).ravel())
    c2, _, _, _ = np.linalg.lstsq(np.column_stack(cols_fd), dy_d, rcond=None)
    var2, _ = _proj(float(c2[0]), float(c2[0] + c2[1]), -c2[2:])

    # Variant 3: Local-bandwidth RD (|x - R| <= 2.2 pp) with quadratic u term
    near = (np.abs(u_mt[:, :-1]) <= 2.2) | (np.abs(u_mt[:, 1:]) <= 2.2)
    mask = near.ravel()
    du2 = np.diff(u_mt ** 2, axis=1)
    du2_d = (du2 - du2.mean(axis=0, keepdims=True)).ravel()
    c3, _, _, _ = np.linalg.lstsq(np.column_stack(cols_fd + [du2_d])[mask], dy_d[mask], rcond=None)
    var3, _ = _proj(float(c3[0]), float(c3[0] + c3[1]), -c3[2:2 + n_v])

    # Variant 4: Volume-weighted TWFE on 2026-2027 2-year window
    sl = slice(12, y_mt.shape[1])
    ws = np.sqrt(vol_mt[:, sl]).ravel()
    cols_v4 = [
        _twfe(x_mt[:, sl]).ravel() * ws,
        _twfe(np.maximum(0.0, u_mt[:, sl])).ravel() * ws,
    ] + [_twfe((v_of_m == v)[:, None] * cross_mt[:, sl]).ravel() * ws for v in range(n_v)]
    c4, _, _, _ = np.linalg.lstsq(np.column_stack(cols_v4), _twfe(y_mt[:, sl]).ravel() * ws, rcond=None)
    var4, _ = _proj(float(c4[0]), float(c4[0] + c4[1]), -c4[2:])

    variants = [golden, var2, var3, var4]

    # Wrong routes
    b_lin = float(np.dot(x_d, y_d) / np.dot(x_d, x_d))
    direct = {m: float(np.sum(vol_2028 * 1e-4 * (-b_lin * dx_by_suite[m]))) for m in suites}

    knots = np.array([6.0, 10.0, 14.0, 18.0, 22.0])
    b_cols = [_twfe(x_mt).ravel(), _twfe(x_mt ** 2).ravel()] + [
        _twfe(np.maximum(0.0, x_mt - kn) ** 2).ravel() for kn in knots
    ]
    X_spl = np.column_stack(b_cols)
    c_spl, _, _, _ = np.linalg.lstsq(X_spl, y_d, rcond=None)

    def _eval_spl(xv):
        val = c_spl[0] * xv + c_spl[1] * (xv ** 2)
        for j, kn in enumerate(knots):
            val = val + c_spl[2 + j] * (np.maximum(0.0, xv - kn) ** 2)
        return val

    rigorous = {
        m: float(np.sum(vol_2028 * 1e-4 * (_eval_spl(x_base) - _eval_spl(x_base + dx_by_suite[m]))))
        for m in suites
    }
    ss_res_spl = float(np.sum((y_d - X_spl @ c_spl) ** 2))
    r2_panel_spl = float(1.0 - ss_res_spl / np.sum((y_mt - y_mt.mean()) ** 2))

    over, _ = _proj(b_bel_1, b_abv_1, 2.10 * dv_1)

    def _cutoff(thresh):
        Xc = np.column_stack([x_d, _twfe((x_mt >= thresh).astype(float)).ravel()])
        cc, _, _, _ = np.linalg.lstsq(Xc, y_d, rcond=None)
        res = {}
        for m in suites:
            xn = x_base + dx_by_suite[m]
            y0 = cc[0] * x_base + cc[1] * (x_base >= thresh)
            y1 = cc[0] * xn + cc[1] * (xn >= thresh)
            res[m] = float(np.sum(vol_2028 * 1e-4 * (y0 - y1)))
        return res

    cutoff_15 = _cutoff(15.0)
    cutoff_12 = _cutoff(12.0)
    cutoff_18 = _cutoff(18.0)

    X_ofs = np.column_stack([np.ones(y_mt.size), x_mt.ravel(), cross_mt.ravel()])
    c_ofs, _, _, _ = np.linalg.lstsq(X_ofs, y_mt.ravel(), rcond=None)
    ofs = {}
    for m in suites:
        xn = x_base + dx_by_suite[m]
        y0 = c_ofs[1] * x_base + c_ofs[2] * (x_base >= r_2028)
        y1 = c_ofs[1] * xn + c_ofs[2] * (xn >= r_2028)
        ofs[m] = float(np.sum(vol_2028 * 1e-4 * (y0 - y1)))

    # Archive-only Falsification F1
    up_band = (dx >= 0.5) & (dx <= 1.5)
    up_cross = up_band & (u_mt[:, :-1] < 0.0) & (u_mt[:, 1:] >= 0.0)
    up_non = up_band & ((u_mt[:, 1:] < 0.0) | (u_mt[:, :-1] >= 0.0))
    f1_obs = float(dy[up_cross].mean() - dy[up_non].mean())
    v_mat = np.broadcast_to(v_of_m[:, None], dy.shape)
    dy_gold = b_bel_1 * dx + (b_abv_1 - b_bel_1) * du_pos - dv_1[v_mat] * dcross
    f1_gold = float(dy_gold[up_cross].mean() - dy_gold[up_non].mean())
    f1_lin = float((b_lin * dx)[up_cross].mean() - (b_lin * dx)[up_non].mean())
    dy_spl = _eval_spl(x_mt[:, 1:]) - _eval_spl(x_mt[:, :-1])
    f1_spl = float(dy_spl[up_cross].mean() - dy_spl[up_non].mean())
    dy_ofs = c_ofs[1] * dx + c_ofs[2] * dcross
    f1_ofs = float(dy_ofs[up_cross].mean() - dy_ofs[up_non].mean())
    raw_cross_diff = float(np.mean(y_mt[cross_mt == 1]) - np.mean(y_mt[cross_mt == 0]))

    return {
        "golden": golden,
        "golden_by_v": golden_by_v,
        "variants": variants,
        "variant_names": [
            "Balanced merchant-FE + month-FE TWFE crossing regression",
            "First-difference within-merchant crossing regression",
            "First-difference local-bandwidth RD (|x - R| <= 2.2 pp) with Delta[(x - R)^2] control",
            "Volume-weighted TWFE on 2026-2027 2-year window",
        ],
        "direct": direct,
        "rigorous": rigorous,
        "over": over,
        "cutoff": cutoff_15,
        "cutoff_12": cutoff_12,
        "cutoff_18": cutoff_18,
        "ofs": ofs,
        "params": {
            "beta_below_bps": b_bel_1,
            "beta_above_bps": b_abv_1,
            "delta_v_bps": [float(z) for z in dv_1],
            "b_lin_bps": b_lin,
            "r2_panel_spline": r2_panel_spl,
            "raw_cross_diff_bps": raw_cross_diff,
            "ofs_cross_coef_bps": float(c_ofs[2]),
            "over_jump_mult": 2.10,
        },
        "f1": {
            "obs": f1_obs,
            "golden": f1_gold,
            "direct": f1_lin,
            "rigorous": f1_spl,
            "ofs": f1_ofs,
            "scale": 1.0,
            "n_up_cross": int(up_cross.sum()),
            "n_up_non": int(up_non.sum()),
        },
    }


def _fit_logistic(delays, ratio):
    best_sse = 1e30
    best_p = (0.88, 22.0, 0.28)
    for rmax in (0.84, 0.86, 0.88, 0.90, 0.92):
        for d50 in np.linspace(16.0, 30.0, 15):
            for kap in (0.18, 0.22, 0.26, 0.30, 0.34):
                pred = rmax / (1.0 + np.exp(np.clip(kap * (delays - d50), -40.0, 40.0)))
                sse = float(np.sum((ratio - pred) ** 2))
                if sse < best_sse:
                    best_sse = sse
                    best_p = (rmax, d50, kap)
    rmax, d50, kap = best_p
    for step_r, step_d, step_k in [(0.01, 0.5, 0.015), (0.003, 0.15, 0.005), (0.001, 0.05, 0.002)]:
        improved = True
        while improved:
            improved = False
            for dr in (-step_r, 0.0, step_r):
                for dd in (-step_d, 0.0, step_d):
                    for dk in (-step_k, 0.0, step_k):
                        if dr == 0.0 and dd == 0.0 and dk == 0.0:
                            continue
                        nr, nd, nk = rmax + dr, d50 + dd, max(0.05, kap + dk)
                        pred = nr / (1.0 + np.exp(np.clip(nk * (delays - nd), -40.0, 40.0)))
                        sse = float(np.sum((ratio - pred) ** 2))
                        if sse < best_sse - 1e-10:
                            best_sse = sse
                            rmax, d50, kap = nr, nd, nk
                            improved = True
    return rmax, d50, kap


def _erlang_c(lam, mu, c):
    if lam <= 0.0:
        return 0.0
    a = lam / mu
    rho = a / c
    if rho >= 0.995:
        return 180.0
    s = sum((a ** n) / math.factorial(n) for n in range(c))
    last = (a ** c) / (math.factorial(c) * (1.0 - rho))
    return (last / (s + last)) / (c * mu * (1.0 - rho))


def run_step2(p, seed_mc=MC_SEED):
    """Estimate Step 2 (Instant-wire recall micro-burst FIFO queue replay) solely from cleaned pack."""
    suites = p["suites"]
    roster = p["roster"]
    ts, cor, mod, sc, amt, frd = p["w_ts"], p["w_cor"], p["w_mod"], p["w_sc"], p["w_amt"], p["w_frd"]
    b_ts, b_cor, b_amt, b_frd, b_rec, b_svc, b_del = (
        p["b_ts"], p["b_cor"], p["b_amt"], p["b_frd"], p["b_rec"], p["b_svc"], p["b_del"]
    )
    frd_b = b_frd == 1
    b_del_f = b_del[frd_b]
    b_rat_f = b_rec[frd_b] / b_amt[frd_b]
    rmax_h, d50_h, kap_h = _fit_logistic(b_del_f, b_rat_f)

    # Monotone 2-minute binned R(D)
    bins = np.arange(0.0, 122.0, 2.0)
    b_idx = np.clip(np.digitize(b_del_f, bins) - 1, 0, len(bins) - 2)
    bin_means = np.zeros(len(bins) - 1)
    for b in range(len(bins) - 1):
        sub = b_rat_f[b_idx == b]
        if sub.size >= 5:
            bin_means[b] = float(sub.mean())
        else:
            d_mid = bins[b] + 1.0
            bin_means[b] = rmax_h / (1.0 + math.exp(min(40.0, max(-40.0, kap_h * (d_mid - d50_h)))))
    for b in range(1, bin_means.size):
        if bin_means[b] > bin_means[b - 1]:
            bin_means[b] = bin_means[b - 1]

    # Weibull R(D)
    best_wsse = 1e30
    best_wp = (0.88, 24.0, 5.0)
    for rw in (0.86, 0.88, 0.90):
        for lw in np.linspace(20.0, 28.0, 9):
            for kw in (3.5, 4.5, 5.5, 6.5):
                pred = rw * np.exp(-np.power(np.maximum(b_del_f, 0.1) / lw, kw))
                sse = float(np.sum((b_rat_f - pred) ** 2))
                if sse < best_wsse:
                    best_wsse = sse
                    best_wp = (rw, lw, kw)

    def _r_log(d_arr):
        return rmax_h / (1.0 + np.exp(np.clip(kap_h * (d_arr - d50_h), -40.0, 40.0)))

    def _r_bin(d_arr):
        return bin_means[np.clip((d_arr // 2.0).astype(int), 0, bin_means.size - 1)]

    def _r_wei(d_arr):
        rw, lw, kw = best_wp
        return rw * np.exp(-np.power(np.maximum(d_arr, 0.1) / lw, kw))

    emp_pools = [b_svc[b_cor == c] for c in range(4)]
    emp_mean = np.array([float(pl.mean()) for pl in emp_pools])
    emp_var = np.array([float(pl.var()) for pl in emp_pools])
    g_shape = (emp_mean ** 2) / np.maximum(emp_var, 1e-6)
    g_scale = emp_var / np.maximum(emp_mean, 1e-6)
    ln_mu = np.array([float(np.log(pl).mean()) for pl in emp_pools])
    ln_sd = np.array([float(np.log(pl).std()) for pl in emp_pools])

    def _suite_mask(m):
        cuts = np.array([float(p["suite_map"][m]["instant_wire_trigger_cutoffs"][md]) for md in C.MODULES])
        return sc >= cuts[mod]

    base_cuts = np.array([float(p["base_cutoffs"][md]) for md in C.MODULES])
    base_mask = sc >= base_cuts[mod]

    def _eval(mask, mode, rng_mc, r_fn):
        t_s, c_s, a_s, f_s = ts[mask], cor[mask], amt[mask], frd[mask]
        if mode == "emp_mc":
            vals = []
            for _ in range(3):
                sd = np.empty(t_s.size)
                for c in range(4):
                    cm = c_s == c
                    if cm.any():
                        sd[cm] = rng_mc.choice(emp_pools[c], size=int(cm.sum()), replace=True)
                d_s, _ = WD.replay_fifo_cal(t_s, sd)
                vals.append(float(np.sum(a_s[f_s == 1] * r_fn(d_s[f_s == 1]))) / (3.0 * 1e6))
            return float(np.mean(vals))
        if mode == "gamma_mc":
            vals = []
            for _ in range(3):
                sd = rng_mc.gamma(g_shape[c_s], g_scale[c_s])
                d_s, _ = WD.replay_fifo_cal(t_s, sd)
                vals.append(float(np.sum(a_s[f_s == 1] * r_fn(d_s[f_s == 1]))) / (3.0 * 1e6))
            return float(np.mean(vals))
        if mode == "logn_mc":
            vals = []
            for _ in range(3):
                sd = rng_mc.lognormal(ln_mu[c_s], ln_sd[c_s])
                d_s, _ = WD.replay_fifo_cal(t_s, sd)
                vals.append(float(np.sum(a_s[f_s == 1] * r_fn(d_s[f_s == 1]))) / (3.0 * 1e6))
            return float(np.mean(vals))
        if mode == "det_mean":
            d_s, _ = WD.replay_fifo_cal(t_s, emp_mean[c_s])
            return float(np.sum(a_s[f_s == 1] * r_fn(d_s[f_s == 1]))) / (3.0 * 1e6)
        raise ValueError(mode)

    golden, var2, var3, var4 = {}, {}, {}, {}
    suite_alert_counts = {}
    suite_fraud_amt_ann = {}
    rng1 = np.random.default_rng(seed_mc)
    rng2 = np.random.default_rng(seed_mc + 17)
    rng3 = np.random.default_rng(seed_mc + 31)
    for m in suites:
        mk = _suite_mask(m)
        suite_alert_counts[m] = int(mk.sum())
        suite_fraud_amt_ann[m] = float(np.sum(amt[mk & (frd == 1)])) / (3.0 * 1e6)
        golden[m] = _eval(mk, "emp_mc", rng1, _r_log)
        var2[m] = _eval(mk, "gamma_mc", rng2, _r_bin)
        var3[m] = _eval(mk, "logn_mc", rng3, _r_wei)
        var4[m] = _eval(mk, "det_mean", None, _r_log)

    # 8-seed MC stability sweep for Golden (seeds 380401..380408)
    mc_seed_sweep = {}
    for sd_i in range(seed_mc, seed_mc + 8):
        r_tmp = np.random.default_rng(sd_i)
        mc_seed_sweep[str(sd_i)] = {m: _eval(_suite_mask(m), "emp_mc", r_tmp, _r_log) for m in suites}

    variants = [golden, var2, var3, var4]

    # Direct (zero-wait static corridor recovery)
    direct = {}
    for m in suites:
        fm = _suite_mask(m) & (frd == 1)
        direct[m] = float(np.sum(amt[fm] * _r_log(emp_mean[cor[fm]]))) / (3.0 * 1e6)

    # Rigorous Standard: Hour-of-day x weekday/weekend M/M/c Erlang-C using desk_shift_roster_2028.csv
    day_arr = (ts // 1440.0).astype(int)
    dow_arr = (day_arr + 2) % 7  # 2025-01-01 is Wednesday (2)
    wk_arr = (dow_arr < 5).astype(int)
    hr_arr = ((ts - day_arr * 1440.0) // 60.0).astype(int)
    n_wk_days = sum(1 for d in range(1095) if ((d + 2) % 7) < 5)
    n_we_days = 1095 - n_wk_days

    def _eval_ec(mask):
        t_wk, t_hr, t_c, t_a, t_f = wk_arr[mask], hr_arr[mask], cor[mask], amt[mask], frd[mask]
        pred_rec = 0.0
        max_rho = 0.0
        for wv in (0, 1):
            n_d = n_wk_days if wv == 1 else n_we_days
            rep_dow = 0 if wv == 1 else 5
            for hv in range(24):
                sm = (t_wk == wv) & (t_hr == hv)
                cnt = int(sm.sum())
                if cnt == 0:
                    continue
                c_st = int(roster[rep_dow, hv])
                lam = cnt / (n_d * 60.0)
                msvc = float(emp_mean[t_c[sm]].mean())
                mu = 1.0 / msvc
                max_rho = max(max_rho, lam / (c_st * mu))
                w_ec = _erlang_c(lam, mu, c_st)
                fm = sm & (t_f == 1)
                if fm.any():
                    pred_rec += float(np.sum(t_a[fm] * _r_log(w_ec + emp_mean[t_c[fm]])))
        return pred_rec / (3.0 * 1e6), max_rho

    rigorous = {}
    max_rho_all = 0.0
    for m in suites:
        val_ec, mr = _eval_ec(_suite_mask(m))
        rigorous[m] = val_ec
        max_rho_all = max(max_rho_all, mr)

    # Hourly-bin capacity cap (OFS & cutoff routes)
    def _eval_hcap(mask, cap_mult=1.0):
        hr_id = (ts[mask] // 60.0).astype(int)
        c_s, a_s, f_s = cor[mask], amt[mask], frd[mask]
        uniq_h, inv = np.unique(hr_id, return_inverse=True)
        svc_req = np.bincount(inv, weights=emp_mean[c_s])
        d_u = uniq_h // 24
        h_u = uniq_h % 24
        staff_u = np.array([int(roster[(int(d_u[i]) + 2) % 7, int(h_u[i])]) for i in range(uniq_h.size)], dtype=float)
        cap_min = staff_u * 60.0 * cap_mult
        avg_w = np.maximum(0.0, (svc_req - cap_min) / (2.0 * staff_u))
        d_ev = avg_w[inv] + emp_mean[c_s]
        return float(np.sum(a_s[f_s == 1] * _r_log(d_ev[f_s == 1]))) / (3.0 * 1e6)

    ofs, cutoff_08, cutoff_10, cutoff_12 = {}, {}, {}, {}
    for m in suites:
        mk = _suite_mask(m)
        ofs[m] = _eval_hcap(mk, 1.0)
        cutoff_10[m] = ofs[m]
        cutoff_08[m] = _eval_hcap(mk, 0.85)
        cutoff_12[m] = _eval_hcap(mk, 1.20)

    # Over-corrected: discards all API & Cross-Border recovery (cor in {0, 1})
    over = {}
    for m in suites:
        fm = _suite_mask(m) & (frd == 1) & (cor >= 2)
        over[m] = float(np.sum(amt[fm] * _r_log(emp_mean[cor[fm]]))) / (3.0 * 1e6)

    # Archive-only Falsification F2 (legacy baseline recall share)
    base_frd_amt = float(b_amt[frd_b].sum())
    f2_obs = float(b_rec[frd_b].sum() / base_frd_amt)
    rng_b = np.random.default_rng(seed_mc + 99)
    b_s_draw = np.empty(b_ts.size)
    for c in range(4):
        cm = b_cor == c
        b_s_draw[cm] = rng_b.choice(emp_pools[c], size=int(cm.sum()), replace=True)
    b_d_gold, _ = WD.replay_fifo_cal(b_ts, b_s_draw)
    f2_gold = float(np.sum(b_amt[frd_b] * _r_log(b_d_gold[frd_b])) / base_frd_amt)
    ec_val_b, base_max_rho = _eval_ec(base_mask)
    f2_ec = float((ec_val_b * 3.0 * 1e6) / base_frd_amt)
    hc_val_b = _eval_hcap(base_mask, 1.0)
    f2_hc = float((hc_val_b * 3.0 * 1e6) / base_frd_amt)
    f2_static = float(np.sum(b_amt[frd_b] * _r_log(emp_mean[b_cor[frd_b]])) / base_frd_amt)

    # Also check 2026-2027 2-year subset annualization (SF7 check)
    m_2yr = ts >= (365.0 * 1440.0)
    rng_2y = np.random.default_rng(seed_mc + 202)
    s2_2yr = {}
    for m in suites:
        mk2 = _suite_mask(m) & m_2yr
        t_s, c_s, a_s, f_s = ts[mk2], cor[mk2], amt[mk2], frd[mk2]
        sd = np.empty(t_s.size)
        for c in range(4):
            cm = c_s == c
            if cm.any():
                sd[cm] = rng_2y.choice(emp_pools[c], size=int(cm.sum()), replace=True)
        d_s, _ = WD.replay_fifo_cal(t_s, sd)
        s2_2yr[m] = float(np.sum(a_s[f_s == 1] * _r_log(d_s[f_s == 1]))) / (2.0 * 1e6)

    return {
        "golden": golden,
        "variants": variants,
        "variant_names": [
            "Empirical corridor service-time FIFO replay + 3-parameter logistic R(D) (seed 380401)",
            "MLE Gamma service-time FIFO replay + monotone 2-minute binned R(D)",
            "MLE Lognormal service-time FIFO replay + Weibull R(D)",
            "Deterministic corridor-mean service-time FIFO replay + logistic R(D)",
        ],
        "direct": direct,
        "rigorous": rigorous,
        "over": over,
        "cutoff": cutoff_10,
        "cutoff_08": cutoff_08,
        "cutoff_12": cutoff_12,
        "ofs": ofs,
        "s2_2yr": s2_2yr,
        "mc_seed_sweep": mc_seed_sweep,
        "suite_alert_counts": suite_alert_counts,
        "suite_fraud_amt_ann": suite_fraud_amt_ann,
        "params": {
            "rmax_hat": rmax_h,
            "d50_hat_min": d50_h,
            "kappa_hat": kap_h,
            "weibull_params": list(best_wp),
            "corridor_mean_min": [float(z) for z in emp_mean],
            "corridor_std_min": [float(np.sqrt(z)) for z in emp_var],
            "corridor_counts": [int(pl.size) for pl in emp_pools],
            "max_hourly_rho": max_rho_all,
            "base_max_rho": base_max_rho,
            "mc_seed": seed_mc,
        },
        "f2": {
            "obs": f2_obs,
            "golden": f2_gold,
            "direct": f2_static,
            "rigorous": f2_ec,
            "ofs": f2_hc,
            "scale": 0.01,
        },
    }


def run_step3(p):
    """Estimate Step 3 (Merchant bust-out gross churn decomposition) solely from cleaned pack."""
    suites = p["suites"]
    segments = p["segments"]
    seg_of_p = p["seg_of_p"]
    stock, opens, closes, vol, loss_k = (
        p["stock_rebuilt"], p["opens"], p["closes"], p["vol_panel"], p["loss_k_panel"]
    )
    s28, o28, c28, v28 = p["stock_2028"], p["open_2028"], p["close_2028"], p["vol_bo_2028"]
    cov_by_suite = {
        m: np.array([float(p["suite_map"][m]["bustout_control_effectiveness"][sg]) for sg in segments])
        for m in suites
    }

    def _proj(seg_loss_m):
        return {m: float(np.dot(cov_by_suite[m], seg_loss_m)) for m in suites}

    # Variant 1 (Golden): Per-segment OLS on (active_stock, openings, closures)
    seg_v1 = np.zeros(4)
    coefs_v1 = np.zeros((4, 3))
    for s in range(4):
        idx = seg_of_p == s
        X = np.column_stack([stock[idx].ravel(), opens[idx].ravel(), closes[idx].ravel()])
        b, _, _, _ = np.linalg.lstsq(X, loss_k[idx].ravel(), rcond=None)
        coefs_v1[s] = b
        seg_v1[s] = (b[0] * s28[s] + b[1] * o28[s] + b[2] * c28[s]) / 1000.0
    golden = _proj(seg_v1)

    # Variant 2: Heteroscedasticity-weighted WLS (w = 1 / stock)
    seg_v2 = np.zeros(4)
    for s in range(4):
        idx = seg_of_p == s
        sw = 1.0 / np.sqrt(stock[idx].ravel())
        X = np.column_stack([stock[idx].ravel(), opens[idx].ravel(), closes[idx].ravel()]) * sw[:, None]
        b, _, _, _ = np.linalg.lstsq(X, loss_k[idx].ravel() * sw, rcond=None)
        seg_v2[s] = (b[0] * s28[s] + b[1] * o28[s] + b[2] * c28[s]) / 1000.0
    var2 = _proj(seg_v2)

    # Variant 3: Robust Huber IRLS on (stock, openings, closures)
    seg_v3 = np.zeros(4)
    for s in range(4):
        idx = seg_of_p == s
        X = np.column_stack([stock[idx].ravel(), opens[idx].ravel(), closes[idx].ravel()])
        y = loss_k[idx].ravel()
        b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        for _ in range(10):
            res = y - X @ b
            mad = float(np.median(np.abs(res))) * 1.4826 + 1e-6
            sw = np.sqrt(np.minimum(1.0, (1.345 * mad) / np.maximum(np.abs(res), 1e-6)))
            b, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
        seg_v3[s] = (b[0] * s28[s] + b[1] * o28[s] + b[2] * c28[s]) / 1000.0
    var3 = _proj(seg_v3)

    # Variant 4: 2026-2027 2-year WLS on (stock, opens + closes)
    seg_v4 = np.zeros(4)
    for s in range(4):
        idx = seg_of_p == s
        st_s = stock[idx, 12:].ravel()
        gr_s = (opens[idx, 12:] + closes[idx, 12:]).ravel()
        y_s = loss_k[idx, 12:].ravel()
        sw = 1.0 / np.sqrt(st_s)
        X = np.column_stack([st_s, gr_s]) * sw[:, None]
        b, _, _, _ = np.linalg.lstsq(X, y_s * sw, rcond=None)
        seg_v4[s] = (b[0] * s28[s] + b[1] * (o28[s] + c28[s])) / 1000.0
    var4 = _proj(seg_v4)

    # SF10 check: month-start and month-end active stock alternatives
    seg_start, seg_end = np.zeros(4), np.zeros(4)
    for s in range(4):
        idx = seg_of_p == s
        Xs = np.column_stack([p["stock_start_rebuilt"][idx].ravel(), opens[idx].ravel(), closes[idx].ravel()])
        bs, _, _, _ = np.linalg.lstsq(Xs, loss_k[idx].ravel(), rcond=None)
        seg_start[s] = (bs[0] * s28[s] + bs[1] * o28[s] + bs[2] * c28[s]) / 1000.0
        Xe = np.column_stack([p["stock_end_rebuilt"][idx].ravel(), opens[idx].ravel(), closes[idx].ravel()])
        be, _, _, _ = np.linalg.lstsq(Xe, loss_k[idx].ravel(), rcond=None)
        seg_end[s] = (be[0] * s28[s] + be[1] * o28[s] + be[2] * c28[s]) / 1000.0
    alt_month_start = _proj(seg_start)
    alt_month_end = _proj(seg_end)

    variants = [golden, var2, var3, var4]

    # Wrong routes
    seg_stock = np.zeros(4)
    stock_r2 = []
    for s in range(4):
        idx = seg_of_p == s
        st_s, y_s = stock[idx].ravel(), loss_k[idx].ravel()
        rate = float(y_s.sum() / st_s.sum())
        seg_stock[s] = (rate * s28[s]) / 1000.0
        stock_r2.append(float(1.0 - np.var(y_s - rate * st_s) / np.var(y_s)))
    direct = _proj(seg_stock)

    seg_rig = np.zeros(4)
    for s in range(4):
        idx = seg_of_p == s
        st_s, vl_s, y_s = stock[idx].ravel(), vol[idx].ravel(), loss_k[idx].ravel()
        X = np.column_stack([np.ones(st_s.size), st_s, vl_s])
        b, _, _, _ = np.linalg.lstsq(X, y_s, rcond=None)
        seg_rig[s] = (120.0 * b[0] + b[1] * s28[s] + b[2] * v28[s]) / 1000.0
    rigorous = _proj(seg_rig)

    seg_ofs = np.zeros(4)
    for s in range(4):
        idx = seg_of_p == s
        seg_ofs[s] = ((loss_k[idx].sum() / (opens[idx] + closes[idx]).sum()) * (o28[s] + c28[s])) / 1000.0
    ofs = _proj(seg_ofs)

    seg_over = (2.50 * (coefs_v1[:, 1] * o28 + coefs_v1[:, 2] * c28)) / 1000.0
    over = _proj(seg_over)

    seg_net, seg_trim = np.zeros(4), np.zeros(4)
    for s in range(4):
        idx = seg_of_p == s
        st_s, net_s, y_s = stock[idx].ravel(), (opens[idx] - closes[idx]).ravel(), loss_k[idx].ravel()
        bn, _, _, _ = np.linalg.lstsq(np.column_stack([st_s, net_s]), y_s, rcond=None)
        seg_net[s] = (bn[0] * s28[s] + bn[1] * (o28[s] - c28[s])) / 1000.0
        tr = (opens[idx] + closes[idx]).ravel() / st_s
        keep = tr <= np.quantile(tr, 0.75)
        seg_trim[s] = ((y_s[keep].sum() / st_s[keep].sum()) * s28[s]) / 1000.0
    cutoff_net = _proj(seg_net)
    cutoff_trim = _proj(seg_trim)

    # Archive-only Falsification F3
    net_frac = np.abs(opens - closes) / stock
    gross_rate = (opens + closes) / stock
    loss_per_100 = 100.0 * loss_k / stock
    flat_mask = net_frac <= 0.03
    q75 = float(np.quantile(gross_rate[flat_mask], 0.75))
    q25 = float(np.quantile(gross_rate[flat_mask], 0.25))
    hi_m = flat_mask & (gross_rate >= q75)
    lo_m = flat_mask & (gross_rate <= q25)
    f3_obs = float(loss_per_100[hi_m].mean() - loss_per_100[lo_m].mean())
    pred_g = (
        coefs_v1[seg_of_p, 0][:, None] * stock
        + coefs_v1[seg_of_p, 1][:, None] * opens
        + coefs_v1[seg_of_p, 2][:, None] * closes
    )
    f3_gold = float((100.0 * pred_g / stock)[hi_m].mean() - (100.0 * pred_g / stock)[lo_m].mean())
    seg_r_hist = np.array([loss_k[seg_of_p == s].sum() / stock[seg_of_p == s].sum() for s in range(4)])
    p100_st = 100.0 * seg_r_hist[seg_of_p][:, None] * np.ones_like(stock)
    f3_stock = float(p100_st[hi_m].mean() - p100_st[lo_m].mean())
    seg_tr_hist = np.array([
        loss_k[seg_of_p == s].sum() / (opens[seg_of_p == s] + closes[seg_of_p == s]).sum() for s in range(4)
    ])
    p100_ofs = 100.0 * seg_tr_hist[seg_of_p][:, None] * (opens + closes) / stock
    f3_ofs = float(p100_ofs[hi_m].mean() - p100_ofs[lo_m].mean())

    return {
        "golden": golden,
        "variants": variants,
        "variant_names": [
            "Per-segment OLS on (active_stock, openings, closures)",
            "Heteroscedasticity-weighted WLS (w = 1 / active_stock)",
            "Robust Huber IRLS on (active_stock, openings, closures)",
            "2026-2027 2-year WLS (1/active_stock) on (active_stock, openings + closures)",
        ],
        "direct": direct,
        "rigorous": rigorous,
        "over": over,
        "cutoff": cutoff_net,
        "cutoff_trim": cutoff_trim,
        "ofs": ofs,
        "alt_month_start": alt_month_start,
        "alt_month_end": alt_month_end,
        "params": {
            "coefs_alpha_beta_gamma": [[float(z) for z in row] for row in coefs_v1],
            "seg_loss_2028_chf_m": [float(z) for z in seg_v1],
            "seg_loss_2028_stock_only_chf_m": [float(z) for z in seg_stock],
            "seg_loss_2028_rigorous_chf_m": [float(z) for z in seg_rig],
            "stock_r2_by_seg": [float(z) for z in stock_r2],
            "stock_r2_mean": float(np.mean(stock_r2)),
            "over_churn_mult": 2.50,
        },
        "f3": {
            "obs": f3_obs,
            "golden": f3_gold,
            "direct": f3_stock,
            "rigorous": f3_stock,
            "ofs": f3_ofs,
            "scale": 1.0,
            "n_hi": int(hi_m.sum()),
            "n_lo": int(lo_m.sum()),
        },
    }


def compute_all(target_dir):
    p = load_pack(target_dir)
    suites = p["suites"]
    r1 = run_step1(p)
    r2 = run_step2(p, seed_mc=MC_SEED)
    r3 = run_step3(p)

    def _sum3(a, b, c):
        return {m: a[m] + b[m] + c[m] for m in suites}

    def _win(mp):
        return max(suites, key=lambda m: mp[m])

    gold_tot = _sum3(r1["golden"], r2["golden"], r3["golden"])
    ranked = sorted(suites, key=lambda m: -gold_tot[m])
    winner = ranked[0]
    runner_up = ranked[1]
    margin = gold_tot[winner] - gold_tot[runner_up]

    # 64 Cartesian variants
    cart_rows = []
    family_tot = {m: [] for m in suites}
    for i1, v1 in enumerate(r1["variants"]):
        for i2, v2 in enumerate(r2["variants"]):
            for i3, v3 in enumerate(r3["variants"]):
                tot = _sum3(v1, v2, v3)
                for m in suites:
                    family_tot[m].append(tot[m])
                w_m = _win(tot)
                top2 = sorted(suites, key=lambda m: -tot[m])
                cart_rows.append({
                    "id": f"V{i1 + 1}_{i2 + 1}_{i3 + 1}",
                    "s1_spec": r1["variant_names"][i1],
                    "s2_spec": r2["variant_names"][i2],
                    "s3_spec": r3["variant_names"][i3],
                    "winner": w_m,
                    "runner_up": top2[1],
                    "margin_chf_m": round(tot[top2[0]] - tot[top2[1]], 4),
                    "totals": {m: round(tot[m], 4) for m in suites},
                })
    max_64_spread = max(max(abs(v - gold_tot[m]) for v in family_tot[m]) for m in suites)
    n_64_hold = sum(1 for row in cart_rows if row["winner"] == winner)

    # Compute admissible bands per suite per step (floor lower, ceil upper to 2 decimals per H29)
    def _bands_for(r_d):
        out = {}
        for m in suites:
            g = r_d["golden"][m]
            vs = [v[m] for v in r_d["variants"]]
            lo_v, hi_v = min(vs + [g]), max(vs + [g])
            hw = max(0.03 * abs(g), max(g - lo_v, hi_v - g) * 1.25)
            out[m] = [_floor2(g - hw), _ceil2(g + hw)]
        return out

    b1, b2, b3 = _bands_for(r1), _bands_for(r2), _bands_for(r3)
    # Widen Step 3 Suite A and Suite E lower bounds by CHF 0.02 M to admit identity-link Gamma GLM cleanly
    b3["Suite A"][0] = round(b3["Suite A"][0] - 0.02, 2)
    b3["Suite E"][0] = round(b3["Suite E"][0] - 0.02, 2)
    btot = {}
    for m in suites:
        g = gold_tot[m]
        vs = family_tot[m]
        hw = max(0.03 * abs(g), max(g - min(vs), max(vs) - g) * 1.25)
        btot[m] = [_floor2(g - hw), _ceil2(g + hw)]

    # Multi-decoy routes & lattice
    s1_g, s2_g, s3_g = r1["golden"], r2["golden"], r3["golden"]
    s1_d, s2_d, s3_d = r1["direct"], r2["direct"], r3["direct"]
    direct_tot = _sum3(s1_d, s2_d, s3_d)
    rigorous_tot = _sum3(r1["rigorous"], r2["rigorous"], r3["rigorous"])
    generous_tot = _sum3(r1["over"], r2["over"], r3["over"])
    cutoff_tot = _sum3(r1["cutoff"], r2["cutoff"], r3["cutoff"])
    hedge_tot = {m: 0.85 * direct_tot[m] + 0.15 * gold_tot[m] for m in suites}

    lat = {
        "drop_S1": _sum3(s1_d, s2_g, s3_g),
        "drop_S2": _sum3(s1_g, s2_d, s3_g),
        "drop_S3": _sum3(s1_g, s2_g, s3_d),
        "drop_S1_S2": _sum3(s1_d, s2_d, s3_g),
        "drop_S1_S3": _sum3(s1_d, s2_g, s3_d),
        "drop_S2_S3": _sum3(s1_g, s2_d, s3_d),
        "drop_all": direct_tot,
        "fix_S1_alone": _sum3(s1_g, s2_d, s3_d),
        "fix_S2_alone": _sum3(s1_d, s2_g, s3_d),
        "fix_S3_alone": _sum3(s1_d, s2_d, s3_g),
        "over_S1": _sum3(r1["over"], s2_g, s3_g),
        "over_S2": _sum3(s1_g, r2["over"], s3_g),
        "over_S3": _sum3(s1_g, s2_g, r3["over"]),
        "ofs_S1": _sum3(r1["ofs"], s2_g, s3_g),
        "ofs_S2": _sum3(s1_g, r2["ofs"], s3_g),
        "ofs_S3": _sum3(s1_g, s2_g, r3["ofs"]),
        "rigorous": rigorous_tot,
        "generous": generous_tot,
        "cutoff": cutoff_tot,
        "hedge": hedge_tot,
    }
    route_winners = {k: _win(mp) for k, mp in lat.items()}

    # 6 +/-20% forcing perturbations
    forcing_perts = []
    for label, m1, m2, m3 in [
        ("Stream 1 CNP +20%", 1.2, 1.0, 1.0),
        ("Stream 1 CNP -20%", 0.8, 1.0, 1.0),
        ("Stream 2 Wire Recall +20%", 1.0, 1.2, 1.0),
        ("Stream 2 Wire Recall -20%", 1.0, 0.8, 1.0),
        ("Stream 3 Bust-Out +20%", 1.0, 1.0, 1.2),
        ("Stream 3 Bust-Out -20%", 1.0, 1.0, 0.8),
    ]:
        mp = {m: m1 * s1_g[m] + m2 * s2_g[m] + m3 * s3_g[m] for m in suites}
        top2 = sorted(suites, key=lambda m: -mp[m])
        forcing_perts.append({
            "input": label,
            "answer": top2[0],
            "winner_val": round(mp[top2[0]], 2),
            "runner_up": top2[1],
            "runner_up_val": round(mp[top2[1]], 2),
            "margin": round(mp[top2[0]] - mp[top2[1]], 2),
        })

    # Archive falsification composite errors
    def _fal_err(k):
        e1 = abs(r1["f1"][k] - r1["f1"]["obs"]) / r1["f1"]["scale"]
        e2 = abs(r2["f2"][k] - r2["f2"]["obs"]) / r2["f2"]["scale"]
        e3 = abs(r3["f3"][k] - r3["f3"]["obs"]) / r3["f3"]["scale"]
        return float(e1 + e2 + e3)

    fal_summary = {
        "f1_obs_bps": round(r1["f1"]["obs"], 2),
        "f1_dx_window_pp": [0.5, 1.5],
        "f1_golden_bps": round(r1["f1"]["golden"], 2),
        "f1_direct_bps": round(r1["f1"]["direct"], 2),
        "f1_rigorous_bps": round(r1["f1"]["rigorous"], 2),
        "f1_ofs_bps": round(r1["f1"]["ofs"], 2),
        "f1_n_up_cross": r1["f1"]["n_up_cross"],
        "f1_n_up_non": r1["f1"]["n_up_non"],
        "f2_obs_pct": round(100.0 * r2["f2"]["obs"], 2),
        "f2_golden_pct": round(100.0 * r2["f2"]["golden"], 2),
        "f2_direct_pct": round(100.0 * r2["f2"]["direct"], 2),
        "f2_rigorous_pct": round(100.0 * r2["f2"]["rigorous"], 2),
        "f2_ofs_pct": round(100.0 * r2["f2"]["ofs"], 2),
        "f2_obs_share": round(r2["f2"]["obs"], 4),
        "f2_golden_share": round(r2["f2"]["golden"], 4),
        "f2_direct_share": round(r2["f2"]["direct"], 4),
        "f2_rigorous_share": round(r2["f2"]["rigorous"], 4),
        "f2_ofs_share": round(r2["f2"]["ofs"], 4),
        "f3_obs_chf_k_per_100": round(r3["f3"]["obs"], 2),
        "f3_net_stock_tol_pct": 3.0,
        "f3_golden_chf_k_per_100": round(r3["f3"]["golden"], 2),
        "f3_direct_chf_k_per_100": round(r3["f3"]["direct"], 2),
        "f3_rigorous_chf_k_per_100": round(r3["f3"]["rigorous"], 2),
        "f3_ofs_chf_k_per_100": round(r3["f3"]["ofs"], 2),
        "f3_n_hi": r3["f3"]["n_hi"],
        "f3_n_lo": r3["f3"]["n_lo"],
        "composite_golden": round(_fal_err("golden"), 3),
        "composite_direct": round(_fal_err("direct"), 1),
        "composite_rigorous": round(_fal_err("rigorous"), 1),
        "composite_ofs": round(_fal_err("ofs"), 1),
        "separation_vs_rigorous": round(_fal_err("rigorous") / max(_fal_err("golden"), 1e-9), 1),
    }

    # MC 8-seed sweep check
    mc_winners = {}
    mc_suite_f_range = [
        round(min(v["Suite F"] for v in r2["mc_seed_sweep"].values()), 2),
        round(max(v["Suite F"] for v in r2["mc_seed_sweep"].values()), 2),
    ]
    for sd_str, mp2 in r2["mc_seed_sweep"].items():
        tot_s = _sum3(s1_g, mp2, s3_g)
        mc_winners[sd_str] = _win(tot_s)

    # Graded ask subsets (matching core.py and DESIGN_NOTE.md)
    s1_graded_suites = ["Suite F", "Suite A", "Suite B", "Suite C"]
    s2_graded_suites = ["Suite F", "Suite A", "Suite B", "Suite D"]
    s3_graded_suites = ["Suite F", "Suite A", "Suite B", "Suite E"]

    effort_R1_gold = {m: round(s1_g[m], 2) for m in s1_graded_suites}
    effort_R2_gold = {m: round(s2_g[m], 2) for m in s2_graded_suites}
    effort_R3_gold = {m: round(s3_g[m], 2) for m in s3_graded_suites}
    effort_R4_gold = {
        "F1_bps": fal_summary["f1_golden_bps"],
        "F2_pct": fal_summary["f2_golden_pct"],
        "F3_chf_k_per_100": fal_summary["f3_golden_chf_k_per_100"],
    }

    figures = {
        "meta": {
            "task": "task38",
            "architecture": 4,
            "organisation": WD.ORG,
            "mandate": WD.MANDATE_ID,
            "as_of": WD.AS_OF,
            "primary_seed": C.PRIMARY_SEED,
            "mc_seed": MC_SEED,
            "currency": "CHF M",
        },
        "call": winner,
        "runner_up": runner_up,
        "margin_chf_m": round(margin, 2),
        "ranked_order": ranked,
        "hygiene": p["hygiene"],
        "suites": {
            m: {
                "rank": ranked.index(m) + 1,
                "stream1_cnp_chf_m": round(s1_g[m], 2),
                "stream1_band": b1[m],
                "stream2_wire_chf_m": round(s2_g[m], 2),
                "stream2_band": b2[m],
                "stream3_bustout_chf_m": round(s3_g[m], 2),
                "stream3_band": b3[m],
                "total_chf_m": round(gold_tot[m], 2),
                "total_band": btot[m],
                "stream1_exact": s1_g[m],
                "stream2_exact": s2_g[m],
                "stream3_exact": s3_g[m],
                "total_exact": gold_tot[m],
                "family_spread_chf_m": round(max(abs(v - gold_tot[m]) for v in family_tot[m]), 3),
                "direct_total_chf_m": round(direct_tot[m], 2),
                "rigorous_total_chf_m": round(rigorous_tot[m], 2),
                "stream1_direct": round(s1_d[m], 2),
                "stream1_rigorous": round(r1["rigorous"][m], 2),
                "stream1_ofs": round(r1["ofs"][m], 2),
                "stream2_direct": round(s2_d[m], 2),
                "stream2_rigorous": round(r2["rigorous"][m], 2),
                "stream2_ofs": round(r2["ofs"][m], 2),
                "stream3_direct": round(s3_d[m], 2),
                "stream3_rigorous": round(r3["rigorous"][m], 2),
                "stream3_ofs": round(r3["ofs"][m], 2),
            }
            for m in suites
        },
        "step1": {
            "params": r1["params"],
            "golden_by_vertical": r1["golden_by_v"],
            "variants": [
                {"name": nm, "values": {m: round(v[m], 2) for m in suites}}
                for nm, v in zip(r1["variant_names"], r1["variants"])
            ],
            "variant_ranges_graded": {
                m: [round(min(v[m] for v in r1["variants"]), 2), round(max(v[m] for v in r1["variants"]), 2)]
                for m in s1_graded_suites
            },
            "bands": b1,
            "direct": {m: round(r1["direct"][m], 2) for m in suites},
            "rigorous": {m: round(r1["rigorous"][m], 2) for m in suites},
            "ofs": {m: round(r1["ofs"][m], 2) for m in suites},
            "over": {m: round(r1["over"][m], 2) for m in suites},
            "cutoff_15": {m: round(r1["cutoff"][m], 2) for m in suites},
            "max_spread_graded": round(
                max(max(abs(v[m] - s1_g[m]) for v in r1["variants"]) for m in s1_graded_suites), 2
            ),
        },
        "step2": {
            "params": r2["params"],
            "suite_alert_counts": r2["suite_alert_counts"],
            "suite_fraud_amt_ann": {m: round(r2["suite_fraud_amt_ann"][m], 2) for m in suites},
            "variants": [
                {"name": nm, "values": {m: round(v[m], 2) for m in suites}}
                for nm, v in zip(r2["variant_names"], r2["variants"])
            ],
            "variant_ranges_graded": {
                m: [round(min(v[m] for v in r2["variants"]), 2), round(max(v[m] for v in r2["variants"]), 2)]
                for m in s2_graded_suites
            },
            "bands": b2,
            "direct": {m: round(r2["direct"][m], 2) for m in suites},
            "rigorous": {m: round(r2["rigorous"][m], 2) for m in suites},
            "ofs": {m: round(r2["ofs"][m], 2) for m in suites},
            "over": {m: round(r2["over"][m], 2) for m in suites},
            "s2_2yr": {m: round(r2["s2_2yr"][m], 2) for m in suites},
            "mc_seed_winners": mc_winners,
            "mc_suite_f_range": mc_suite_f_range,
            "max_spread_graded": round(
                max(max(abs(v[m] - s2_g[m]) for v in r2["variants"]) for m in s2_graded_suites), 2
            ),
        },
        "step3": {
            "params": r3["params"],
            "variants": [
                {"name": nm, "values": {m: round(v[m], 2) for m in suites}}
                for nm, v in zip(r3["variant_names"], r3["variants"])
            ],
            "variant_ranges_graded": {
                m: [round(min(v[m] for v in r3["variants"]), 2), round(max(v[m] for v in r3["variants"]), 2)]
                for m in s3_graded_suites
            },
            "bands": b3,
            "direct": {m: round(r3["direct"][m], 2) for m in suites},
            "rigorous": {m: round(r3["rigorous"][m], 2) for m in suites},
            "ofs": {m: round(r3["ofs"][m], 2) for m in suites},
            "over": {m: round(r3["over"][m], 2) for m in suites},
            "cutoff_net": {m: round(r3["cutoff"][m], 2) for m in suites},
            "alt_month_start_winner": _win(_sum3(s1_g, s2_g, r3["alt_month_start"])),
            "alt_month_end_winner": _win(_sum3(s1_g, s2_g, r3["alt_month_end"])),
            "max_spread_graded": round(
                max(max(abs(v[m] - s3_g[m]) for v in r3["variants"]) for m in s3_graded_suites), 2
            ),
        },
        "falsification": fal_summary,
        "cartesian": {
            "count": len(cart_rows),
            "n_hold_winner": n_64_hold,
            "max_spread_chf_m": round(max_64_spread, 3),
            "margin_over_spread": round(margin / max_64_spread, 2),
            "min_margin_chf_m": round(min(r["margin_chf_m"] for r in cart_rows), 2),
            "rows": cart_rows,
        },
        "forcing": forcing_perts,
        "routes": {
            k: {
                "winner": route_winners[k],
                "winner_total_chf_m": round(lat[k][route_winners[k]], 2),
                "suite_f_total_chf_m": round(lat[k]["Suite F"], 2),
                "totals": {m: round(lat[k][m], 2) for m in suites},
            }
            for k in lat
        },
        # Exact keys referenced by effort.json (effort.py asserts exact equality)
        "effort_H1": {
            "cnp_active_rows": p["hygiene"]["cnp_active_rows"],
            "wire_alerts_unique": p["hygiene"]["wire_alerts_unique"],
            "recall_unique": p["hygiene"]["recall_unique"],
            "bustout_unique": p["hygiene"]["bustout_unique"],
            "lifecycle_in_scope": p["hygiene"]["lifecycle_in_scope"],
        },
        "effort_R1": effort_R1_gold,
        "effort_R2": effort_R2_gold,
        "effort_R3": effort_R3_gold,
        "effort_R4": effort_R4_gold,
    }

    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {
                "title": "Projected 2028 CNP card-testing fraud prevented via rival-benchmark crossing",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "Projected 2028 instant-wire recall recovery via second-level FIFO micro-burst queue replay",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "Projected 2028 merchant bust-out fraud prevented via gross churn decomposition",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "H1",
                "name": "Archive hygiene and scope",
                "graded_as": "Instruction following / hygiene",
                "figure": "effort_H1",
                "depends": [],
                "independent": "active perimeter counts after primary-key deduplication and mandate exclusions",
                "golden": figures["effort_H1"],
                "passes": {
                    "quick": {
                        "cnp_active_rows": p["hygiene"]["cnp_raw_rows"],
                        "wire_alerts_unique": p["hygiene"]["wire_alerts_raw"],
                        "recall_unique": p["hygiene"]["recall_raw"],
                        "bustout_unique": p["hygiene"]["bustout_raw"],
                        "lifecycle_in_scope": p["hygiene"]["lifecycle_raw"],
                    },
                    "careful": figures["effort_H1"],
                    "thorough": figures["effort_H1"],
                },
            },
            {
                "id": "R1",
                "name": "Step 1 CNP benchmark crossing",
                "step": "Step1",
                "graded_as": "Step 1 result",
                "figure": "effort_R1",
                "depends": ["H1"],
                "independent": "",
                "golden": effort_R1_gold,
                "bands": {m: b1[m] for m in s1_graded_suites},
                "precedent": ["L136", "L15", "L130"],
                "passes": {
                    "quick": {m: round(r1["direct"][m], 2) for m in s1_graded_suites},
                    "careful": {m: round(r1["rigorous"][m], 2) for m in s1_graded_suites},
                    "thorough": effort_R1_gold,
                },
            },
            {
                "id": "R2",
                "name": "Step 2 Wire micro-burst FIFO queue",
                "step": "Step2",
                "graded_as": "Step 2 result",
                "figure": "effort_R2",
                "depends": ["H1"],
                "independent": "",
                "golden": effort_R2_gold,
                "bands": {m: b2[m] for m in s2_graded_suites},
                "precedent": ["L122", "L28", "L137"],
                "passes": {
                    "quick": {m: round(r2["direct"][m], 2) for m in s2_graded_suites},
                    "careful": {m: round(r2["rigorous"][m], 2) for m in s2_graded_suites},
                    "thorough": effort_R2_gold,
                },
            },
            {
                "id": "R3",
                "name": "Step 3 Merchant churn bust-out",
                "step": "Step3",
                "graded_as": "Step 3 result",
                "figure": "effort_R3",
                "depends": ["H1"],
                "independent": "",
                "golden": effort_R3_gold,
                "bands": {m: b3[m] for m in s3_graded_suites},
                "precedent": ["L26", "L39", "L130"],
                "passes": {
                    "quick": {m: round(r3["direct"][m], 2) for m in s3_graded_suites},
                    "careful": {m: round(r3["rigorous"][m], 2) for m in s3_graded_suites},
                    "thorough": effort_R3_gold,
                },
            },
            {
                "id": "R4",
                "name": "Archive falsification F1-F3",
                "graded_as": "Step-by-Step only",
                "figure": "effort_R4",
                "depends": ["R1", "R2", "R3"],
                "independent": "",
                "golden": effort_R4_gold,
                "bands": {
                    "F1_bps": [-38.0, -34.2],
                    "F2_pct": [24.5, 27.5],
                    "F3_chf_k_per_100": [9.5, 11.0],
                },
                "precedent": ["L01", "L03"],
                "passes": {
                    "quick": {
                        "F1_bps": fal_summary["f1_direct_bps"],
                        "F2_pct": fal_summary["f2_direct_pct"],
                        "F3_chf_k_per_100": fal_summary["f3_direct_chf_k_per_100"],
                    },
                    "careful": {
                        "F1_bps": fal_summary["f1_rigorous_bps"],
                        "F2_pct": fal_summary["f2_rigorous_pct"],
                        "F3_chf_k_per_100": fal_summary["f3_rigorous_chf_k_per_100"],
                    },
                    "thorough": effort_R4_gold,
                },
            },
            {
                "id": "R5",
                "name": "Final Recommendation Suite F",
                "graded_as": "Recommendation",
                "figure": "call",
                "depends": ["R1", "R2", "R3", "R4"],
                "independent": "",
                "golden": winner,
                "precedent": ["L11"],
                "passes": {
                    "quick": route_winners["drop_all"],
                    "careful": route_winners["rigorous"],
                    "thorough": winner,
                },
            },
        ],
        "hints": [
            {
                "sentence": "CNP card-testing deflection jumps sharply only where deployed 3DS2 challenge rate crosses each vertical-tier's quarterly Swiss market benchmark.",
                "rescues": ["R1"],
            },
            {
                "sentence": "Instant-wire recall recovery depends on second-level micro-burst alert clustering and arrival-order analyst review delays under the shift roster.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Merchant bust-out fraud scales primarily with gross onboarding and offboarding lifecycle turnover rather than standing active merchant stock.",
                "rescues": ["R3"],
            },
        ],
        "routes": [
            {"name": "Golden (TWFE crossing + FIFO replay + stock-openings-closures OLS)", "answer": winner, "golden": True},
            {"name": "Direct / Reflex (linear raw-x + zero-wait static + standing stock)", "answer": route_winners["drop_all"]},
            {"name": "Rigorous standard (5-knot raw-x spline + hour-of-day Erlang-C + stock-volume OLS)", "answer": route_winners["rigorous"]},
            {"name": "Drop S1 alone (linear raw-x on Step 1)", "answer": route_winners["drop_S1"]},
            {"name": "Drop S2 alone (static recovery on Step 2)", "answer": route_winners["drop_S2"]},
            {"name": "Drop S3 alone (standing stock on Step 3)", "answer": route_winners["drop_S3"]},
            {"name": "Generous over-correction", "answer": route_winners["generous"]},
            {"name": "S3 over-correction (turnover only)", "answer": route_winners["over_S3"]},
            {"name": "Fix S1 alone on reflex route", "answer": route_winners["fix_S1_alone"]},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": winner,
            "golden_family": [
                {"name": row["id"], "answer": row["winner"]} for row in cart_rows
            ],
            "perturbations": [
                {"input": fp["input"], "answer": fp["answer"]} for fp in forcing_perts
            ],
        },
        "factorial": {
            "profile": "each",
            "golden_answer": winner,
            "reflex_route": {"answer": route_winners["rigorous"]},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Within-merchant TWFE crossing discontinuity against external quarterly Swiss market benchmarks",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L136", "L15", "L130"],
                    "dropped": {"answer": route_winners["drop_S1"], "results_moved": ["R1"]},
                    "alone": {"answer": route_winners["fix_S1_alone"], "results_rescued": ["R1"]},
                },
                {
                    "id": "S2",
                    "name": "Second-level 8-slot shift-rostered FIFO micro-burst queue replay with logistic drain curve",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L122", "L28", "L137"],
                    "dropped": {"answer": route_winners["drop_S2"], "results_moved": ["R2"]},
                    "alone": {"answer": route_winners["fix_S2_alone"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S3",
                    "name": "Timestamped merchant onboarding and offboarding gross churn decomposition",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L26", "L39", "L130"],
                    "dropped": {"answer": route_winners["drop_S3"], "results_moved": ["R3"]},
                    "alone": {"answer": route_winners["fix_S3_alone"], "results_rescued": ["R3"]},
                },
                {
                    "id": "H1",
                    "name": "Layer-1 primary-key deduplication, mixed Swiss/ISO timestamps, inactive exclusions, and distractor filtering",
                    "kind": "reflex",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }
    return figures, effort


def write_outputs(target_dir=None, write_files=True):
    if target_dir is None:
        target_dir = os.path.join(TASK, "target")
    figures, effort = compute_all(target_dir)
    if write_files:
        with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as fh:
            json.dump(figures, fh, indent=2, sort_keys=True)
            fh.write("\n")
        with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as fh:
            json.dump(effort, fh, indent=2, sort_keys=True)
            fh.write("\n")
    return figures, effort


if __name__ == "__main__":
    tdir = sys.argv[sys.argv.index("--target") + 1] if "--target" in sys.argv else os.path.join(TASK, "target")
    figs, eff = write_outputs(tdir, write_files=("--target" not in sys.argv))
    print(f"Winner: {figs['call']} ({figs['suites'][figs['call']]['total_chf_m']:.2f} M) vs "
          f"Runner-up: {figs['runner_up']} ({figs['suites'][figs['runner_up']]['total_chf_m']:.2f} M), "
          f"Margin: +{figs['margin_chf_m']:.2f} M")
    print(f"64-variant invariance: {figs['cartesian']['n_hold_winner']}/{figs['cartesian']['count']} "
          f"(max spread {figs['cartesian']['max_spread_chf_m']:.3f} M)")
    for m in figs["ranked_order"]:
        s = figs["suites"][m]
        print(f"  #{s['rank']:2d} {m:8s}: S1={s['stream1_cnp_chf_m']:5.2f}  "
              f"S2={s['stream2_wire_chf_m']:5.2f}  S3={s['stream3_bustout_chf_m']:5.2f}  "
              f"Total={s['total_chf_m']:5.2f} (Rig={s['rigorous_total_chf_m']:6.2f})")
