#!/usr/bin/env python3
"""task22/generator/results.py (Architecture 6): Read ONLY the shipped pack under task22/target/,
clean every file per Loss Cover Procedure LC-27, verify zero drift against core.py's frozen worlds,
compute every golden figure, 12-variant battery per line, 14-variant joint sweep, SF16 day-by-day
burn-hour check, falsification checks, all hurried/rigorous/run/one-fact routes, and write:
  - task22/generator/figures.json
  - task22/generator/effort.json

Every number in the golden CSV, golden workbook, and submission.md is emitted from figures.json.
"""
import csv
import datetime as dt
import itertools
import json
import math
import os
import sys

import numpy as np
import openpyxl
import pandas as pd
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core        # noqa: E402
import world as WD  # noqa: E402

DIST = WD.DIST
DIST_IDX = {d: i for i, d in enumerate(DIST)}
CLS_IDX = {c: i for i, c in enumerate(WD.PREMISE_CLASSES)}
CONN_IDX = {c[0]: i for i, c in enumerate(WD.CONN_CLASSES)}
F = WD.FILES
LOT = WD.LOT
BASE_DATE = WD.BASE_DATE


def _parse_date_day(s):
    """Parse either ISO YYYY-MM-DD or Croatian DD.MM.YYYY into integer day offset from 2023-01-01."""
    s = s.strip()
    if not s:
        return None
    if "-" in s:
        y, m, d = map(int, s.split("-"))
    else:
        d, m, y = map(int, s.split("."))
    return (dt.date(y, m, d) - BASE_DATE).days


def load_line_a(target_dir):
    """Read and clean no_contract_spells_2023_2026.csv + supply_id_crosswalk_2024.csv + disconnection_rounds."""
    cw = {}
    with open(os.path.join(target_dir, F["crosswalk"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cw[row["legacy_supply_id"]] = row["supply_id"]

    raw_rows = 0
    raw_open_by_dist = {d: 0 for d in DIST}
    admin_reopen_dropped = 0
    legacy_remapped = 0
    by_key = {}  # (canon_sid, start_day) -> (extract_date, rec)

    with open(os.path.join(target_dir, F["spells"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            raw_rows += 1
            dname = row["district"]
            if not row["end_date"].strip():
                raw_open_by_dist[dname] += 1
            reas = row["end_reason"].strip()
            if reas == "admin_reopen":
                admin_reopen_dropped += 1
                continue
            sid = row["supply_id"].strip()
            if sid in cw:
                sid = cw[sid]
                legacy_remapped += 1
            st_day = _parse_date_day(row["account_close_date"])
            ed_str = row["end_date"].strip()
            ext_d = row["extract_date"].strip()
            key = (sid, st_day)
            prev = by_key.get(key)
            if prev is None or ext_d > prev[0]:
                if ed_str:
                    en_day = _parse_date_day(ed_str)
                    kd = 1 if reas == "new_contract" else 2
                    tau = en_day - st_day
                    kwh = float(row["energy_kwh"])
                else:
                    en_day = core.T0
                    kd = 0
                    tau = core.T0 - st_day - 1
                    kwh = 0.0
                by_key[key] = (ext_d, (DIST_IDX[dname], CLS_IDX[row["premise_class"]], st_day, tau, kd, en_day, kwh))

    n_clean = len(by_key)
    dups_and_snapshots_dropped = raw_rows - admin_reopen_dropped - n_clean
    arr = np.array([v[1] for v in by_key.values()], dtype=float)
    A = {
        "d": arr[:, 0].astype(int),
        "c": arr[:, 1].astype(int),
        "start": arr[:, 2].astype(int),
        "tau": arr[:, 3].astype(int),
        "kind": arr[:, 4].astype(int),
        "end": arr[:, 5].astype(int),
        "kwh": arr[:, 6],
    }

    # Verify disconnection_rounds_2023_2026.csv reconciles with cleaned round disconnections
    rounds_total = 0
    with open(os.path.join(target_dir, F["rounds"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            rounds_total += int(row["supplies_disconnected"])
    assert rounds_total == int((A["kind"] == 2).sum()), (rounds_total, int((A["kind"] == 2).sum()))

    clean_open_by_dist = {d: int(((A["d"] == DIST_IDX[d]) & (A["kind"] == 0)).sum()) for d in DIST}
    stats = {
        "spells_raw_rows": raw_rows,
        "crosswalk_pairs": len(cw),
        "spells_legacy_remapped": legacy_remapped,
        "spells_admin_reopen_dropped": admin_reopen_dropped,
        "spells_dups_snapshots_dropped": dups_and_snapshots_dropped,
        "spells_clean_rows": n_clean,
        "spells_sign_up": int((A["kind"] == 1).sum()),
        "spells_round_disc": int((A["kind"] == 2).sum()),
        "spells_open_total": int((A["kind"] == 0).sum()),
        "spells_open_by_dist": clean_open_by_dist,
        "spells_raw_open_by_dist": raw_open_by_dist,
    }
    return A, stats


def load_line_b(target_dir):
    """Read and clean watch_list_2026_12.csv and inspection_ledger_2024_2026.csv, rebuilding
    prior visit history from each supply's earlier ledger rows (zero history column in ledger).
    """
    # 1. Watch list, sorted by canonical supply_id within each district (exact core index order)
    wl_by_d = {di: [] for di in range(len(DIST))}
    with open(os.path.join(target_dir, F["watchlist"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            di = DIST_IDX[row["district"]]
            wl_by_d[di].append((
                row["supply_id"],
                float(row["risk_score"]),
                CONN_IDX[row["connection_class"]],
                row["last_visit_date"].strip(),
                row["last_outcome"].strip(),
            ))

    sid_to_idx = {}
    lst = []
    for di in range(len(DIST)):
        wl_by_d[di].sort(key=lambda x: x[0])
        sids = [x[0] for x in wl_by_d[di]]
        for idx, sid in enumerate(sids):
            sid_to_idx[sid] = (di, idx)
        s_arr = np.array([x[1] for x in wl_by_d[di]], dtype=float)
        qc_arr = np.array([x[2] for x in wl_by_d[di]], dtype=int)
        # Rebuilt below from ledger as well, verified against watch list's last_visit_date / last_outcome
        lst.append({"s": s_arr, "qc": qc_arr, "hist": np.zeros(len(sids), int), "last": np.full(len(sids), -999, int)})

    # 2. Inspection ledger: deduplicate on visit_id keeping latest extract_date
    raw_led = 0
    by_vid = {}
    with open(os.path.join(target_dir, F["ledger"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            raw_led += 1
            vid = row["visit_id"].strip()
            ext = row["extract_date"].strip()
            prev = by_vid.get(vid)
            if prev is None or ext > prev[0]:
                vdate = row["visit_date"].strip()
                yr, mo, _day = map(int, vdate.split("-"))
                t_m = (yr - 2024) * 12 + (mo - 1)
                by_vid[vid] = (
                    ext,
                    t_m,
                    vdate,
                    row["supply_id"].strip(),
                    DIST_IDX[row["district"]],
                    float(row["risk_score"]),
                    1 if row["outcome"].strip() == "bypass_confirmed" else 0,
                )

    clean_visits = list(by_vid.values())
    # Sort chronologically by month t_m, then district, then supply index to reconstruct prior history
    clean_visits.sort(key=lambda r: (r[1], r[4], sid_to_idx[r[3]][1]))

    n_led = len(clean_visits)
    led_d = np.zeros(n_led, int)
    led_t = np.zeros(n_led, int)
    led_s = np.zeros(n_led, float)
    led_hist = np.zeros(n_led, int)
    led_y = np.zeros(n_led, float)

    for i, (_ext, t_m, _vdate, sid, di, sc, y) in enumerate(clean_visits):
        di_chk, el = sid_to_idx[sid]
        assert di_chk == di
        led_d[i] = di
        led_t[i] = t_m
        led_s[i] = sc
        led_hist[i] = lst[di]["hist"][el]
        led_y[i] = float(y)
        lst[di]["hist"][el] = 2 if y == 1 else 1
        lst[di]["last"][el] = t_m

    # Verify watch list last_outcome agrees 100% with ledger-reconstructed hist
    for di in range(len(DIST)):
        for idx, (_sid, _sc, _qc, lv, lo) in enumerate(wl_by_d[di]):
            h_exp = 0 if not lo else (2 if lo == "bypass_confirmed" else 1)
            assert int(lst[di]["hist"][idx]) == h_exp, (di, idx, lst[di]["hist"][idx], h_exp)

    B = {"led": {"d": led_d, "t": led_t, "s": led_s, "hist": led_hist, "y": led_y}, "list": lst}
    stats = {
        "ledger_raw_rows": raw_led,
        "ledger_dups_dropped": raw_led - n_led,
        "ledger_clean_rows": n_led,
        "watchlist_rows": sum(len(x["s"]) for x in lst),
        "watchlist_never_visited_pct": {DIST[di]: round(float((lst[di]["hist"] == 0).mean() * 100.0), 2) for di in range(len(DIST))},
        "watchlist_cleared_pct": {DIST[di]: round(float((lst[di]["hist"] == 1).mean() * 100.0), 2) for di in range(len(DIST))},
        "watchlist_regularised_pct": {DIST[di]: round(float((lst[di]["hist"] == 2).mean() * 100.0), 2) for di in range(len(DIST))},
    }
    return B, stats


def load_line_c(target_dir):
    """Read and clean lantern_register.csv, maintenance_rota.csv, led_conversion_plan_2027.xlsx,
    lighting_up_table_2027.csv, and lighting_visit_log_2021_2026.csv.
    """
    # 1. Lighting-up table 2027
    lit_27 = []
    unlit_27 = []
    with open(os.path.join(target_dir, F["lit_table"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            lit_27.append(float(row["lit_hours"]))
            unlit_27.append(float(row["unlit_hours"]))
    assert len(lit_27) == 365

    # 2. Maintenance rota -> extract phase per (district, route_idx)
    phases = [np.zeros(core.C_ROUTES, dtype=float) for _ in range(len(DIST))]
    seen_route = set()
    with open(os.path.join(target_dir, F["rota"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            di = DIST_IDX[row["district"]]
            r_num = int(row["route_id"].split("-R")[1]) - 1
            if (di, r_num) not in seen_route:
                seen_route.add((di, r_num))
                day = _parse_date_day(row["round_date"])
                phases[di][r_num] = float(day % core.C_P)
    assert len(seen_route) == len(DIST) * core.C_ROUTES

    # 3. LED conversion plan 2027
    convs = [np.full(core.C_ROUTES, 10 ** 6, dtype=int) for _ in range(len(DIST))]
    wb = openpyxl.load_workbook(os.path.join(target_dir, F["led_plan"]), data_only=True)
    ws = wb["LED_Conversion_2027"]
    conv_counts = {d: 0 for d in DIST}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rid, dname, cdate, _lcnt, _ctrl = row
        di = DIST_IDX[dname]
        r_num = int(str(rid).split("-R")[1]) - 1
        convs[di][r_num] = _parse_date_day(str(cdate))
        conv_counts[dname] += 1
    wb.close()

    # 4. Lantern register (sorted by canonical lantern_id per district -> exact core index order)
    df_reg = pd.read_csv(os.path.join(target_dir, F["lanterns"]))
    df_reg["di"] = df_reg["district"].map(DIST_IDX)
    df_reg["r_num"] = df_reg["route_id"].str.split("-R").str[1].astype(int) - 1
    df_reg = df_reg.sort_values(["di", "lantern_id"], kind="mergesort")
    df_reg["lan_idx"] = df_reg.groupby("di").cumcount()

    # 5. Lighting visit log (vectorized pandas cleaning)
    df_v = pd.read_csv(os.path.join(target_dir, F["visits"]), dtype={"fault_report_date": str, "photocell_found": str})
    raw_v = len(df_v)
    n_cancelled = int((df_v["work_order_status"] == "cancelled").sum())
    n_test = int((df_v["work_order_status"] == "test").sum())
    df_v = df_v[df_v["work_order_status"] == "completed"].copy()
    before_dedup = len(df_v)
    df_v = df_v.drop_duplicates(subset=["visit_id"], keep="first")
    n_resync_dups = before_dedup - len(df_v)
    clean_v = len(df_v)

    # Map lantern_id -> (di, lan_idx)
    lid_map = df_reg.set_index("lantern_id")[["di", "lan_idx"]]
    df_v = df_v.join(lid_map, on="lantern_id")
    # Convert ISO dates to integer days relative to 2023-01-01
    base_ts = pd.Timestamp("2023-01-01")
    df_v["vis_day"] = (pd.to_datetime(df_v["visit_date"]) - base_ts).dt.days.astype(int)
    fr_ts = pd.to_datetime(df_v["fault_report_date"], errors="coerce")
    df_v["fr_day"] = (fr_ts - base_ts).dt.days
    df_v["is_fault"] = df_v["visit_type"] == "fault"
    df_v["is_failed"] = df_v["photocell_found"] == "failed_on"

    # Sort by (di, lan_idx, vis_day) to form consecutive intervals within 2021-2026
    df_v = df_v.sort_values(["di", "lan_idx", "vis_day"], kind="mergesort")
    df_v["prev_vis"] = df_v.groupby(["di", "lan_idx"])["vis_day"].shift(1)

    C_rec = []
    closed_intervals = 0
    open_intervals = 0
    for di, dname in enumerate(DIST):
        sub_reg = df_reg[df_reg["di"] == di]
        n_d = len(sub_reg)
        sub_v = df_v[df_v["di"] == di]
        # Closed intervals (prev_vis not NaN -> t0 >= 2021-01-01, visit < 2027-01-01)
        cl = sub_v[sub_v["prev_vis"].notna()]
        t0_cl = cl["prev_vis"].to_numpy(dtype=float)
        vis_cl = cl["vis_day"].to_numpy(dtype=float)
        react_cl = cl["is_fault"].to_numpy(dtype=bool)
        fail_cl = cl["is_failed"].to_numpy(dtype=bool)
        fr_cl = cl["fr_day"].to_numpy(dtype=float)
        state_cl = np.where(react_cl, fr_cl - t0_cl, vis_cl - t0_cl)
        lan_cl = cl["lan_idx"].to_numpy(dtype=int)
        closed_intervals += len(cl)

        # Open intervals (last visit in 2021-2026 per lantern)
        last_v = sub_v.groupby("lan_idx")["vis_day"].max()
        assert len(last_v) == n_d, (dname, len(last_v), n_d)
        last_arr = last_v.reindex(np.arange(n_d)).to_numpy(dtype=float)
        open_intervals += n_d

        # Stack closed + sentinel open rows so core.c_table(C_rec) works identically
        lan_all = np.concatenate([lan_cl, np.arange(n_d, dtype=int)])
        t0_all = np.concatenate([t0_cl, last_arr])
        vis_all = np.concatenate([vis_cl, np.full(n_d, float(core.T0 + 1))])
        react_all = np.concatenate([react_cl, np.zeros(n_d, dtype=bool)])
        fail_all = np.concatenate([fail_cl, np.zeros(n_d, dtype=bool)])
        state_all = np.concatenate([state_cl, np.full(n_d, 1.0)])

        C_rec.append({
            "lan": lan_all,
            "t0": t0_all,
            "visit": vis_all,
            "reactive": react_all,
            "failed": fail_all,
            "state": state_all,
            "route": sub_reg["r_num"].to_numpy(dtype=int),
            "phase": phases[di],
            "kw": sub_reg["circuit_w"].to_numpy(dtype=float) / 1000.0,
            "last": last_arr,
            "conv": convs[di],
            "lam": 1.0 / (core.C_MTTF[dname] * 365.25),
        })

    # Empirical fault-repair lag PMF (visit_date - fault_report_date on completed fault attendances)
    fv_lag = df_v[df_v["is_fault"] & df_v["fr_day"].notna()]
    lag_all = (fv_lag["vis_day"] - fv_lag["fr_day"]).to_numpy(dtype=int)
    lag_all = lag_all[lag_all >= 0]
    fv_cl = fv_lag[fv_lag["prev_vis"].notna()]
    lag_cl = (fv_cl["vis_day"] - fv_cl["fr_day"]).to_numpy(dtype=int)
    lag_cl = lag_cl[lag_cl >= 0]
    lag_dp = lag_all[lag_all <= 60]
    u_lag, c_lag = np.unique(lag_dp, return_counts=True)
    p_lag = c_lag.astype(float) / c_lag.sum()

    stats = {
        "visits_raw_rows": raw_v,
        "visits_cancelled_excluded": n_cancelled,
        "visits_test_excluded": n_test,
        "visits_resync_dups_dropped": n_resync_dups,
        "visits_clean_completed": clean_v,
        "visits_closed_intervals": closed_intervals,
        "visits_open_intervals": open_intervals,
        "lantern_register_rows": len(df_reg),
        "converted_routes_by_dist": conv_counts,
        "converted_routes_total": sum(conv_counts.values()),
        "lit_hours_2027_sum": round(sum(lit_27), 2),
        "unlit_hours_2027_sum": round(sum(unlit_27), 2),
        "fault_lag_mean_days": round(float(lag_cl.mean()), 2),
        "fault_lag_mean_all_days": round(float(lag_all.mean()), 2),
        "fault_visits_total": int(len(lag_all)),
    }
    return C_rec, stats, (u_lag, p_lag)


def run_line_b_extended_variants(target_dir, B):
    """Compute two defensible extended Line 2 panel/stratified variants:
      1. per_district_logit: separate logistic regression per district (borrowing pooled history shifts
         for Sisak, which has zero historical return visits);
      2. panel_glmm_re: full-history two-wave random-intercept logistic GLMM (21-node Gauss-Hermite)
         with a common revisit shift and supply-level latent propensity u_i ~ N(0, sigma^2).
    """
    from scipy.special import expit as sp_expit

    led = B["led"]
    lst = B["list"]
    X_pool = core.b_design(led["s"], led["hist"], led["d"])
    beta_pool = core.glm_fit(X_pool, led["y"])

    # 1. Per-district separate logistic regressions
    pd_gwh = np.zeros(len(DIST))
    for di, dname in enumerate(DIST):
        m = led["d"] == di
        f27 = core.b_plan(lst[di], dname)
        q = core.B_Q[lst[di]["qc"]]
        if (led["hist"][m] > 0).any():
            Xd = core.b_design(led["s"][m], led["hist"][m], led["d"][m])
            bd = core.glm_fit(Xd, led["y"][m])
            X27 = core.b_design(lst[di]["s"], lst[di]["hist"], np.full(len(f27), di))
            p27 = sp_expit(X27 @ bd)
        else:
            Xs = np.column_stack([np.ones(int(m.sum())), led["s"][m]])
            bs = core.glm_fit(Xs, led["y"][m])
            eta = bs[0] + bs[1] * lst[di]["s"] + beta_pool[2] * (lst[di]["hist"] == 1) + beta_pool[3] * (lst[di]["hist"] == 2)
            p27 = sp_expit(eta)
        pd_gwh[di] = float((p27 * q * f27).sum() / 1000.0)

    # 2. Full-history two-wave random-intercept GLMM (21-node Gauss-Hermite quadrature)
    df_l = pd.read_csv(os.path.join(target_dir, F["ledger"]))
    df_l = df_l.sort_values("extract_date").drop_duplicates(subset=["visit_id"], keep="last")
    df_l = df_l.sort_values(["supply_id", "visit_date"], kind="mergesort")
    df_l["y"] = (df_l["outcome"] == "bypass_confirmed").astype(int)
    df_l["wave"] = df_l.groupby("supply_id").cumcount()
    w1 = df_l[df_l["wave"] == 0].set_index("supply_id")[["risk_score", "y"]].rename(columns={"risk_score": "s1", "y": "y1"})
    w2 = df_l[df_l["wave"] == 1].set_index("supply_id")[["y"]].rename(columns={"y": "y2"})
    pan = w1.join(w2, how="left")
    s1 = pan["s1"].to_numpy(float)
    y1 = pan["y1"].to_numpy(float)
    has2 = pan["y2"].notna().to_numpy()
    y2 = pan["y2"].fillna(-1).to_numpy(float)

    gh_x, gh_w = np.polynomial.hermite.hermgauss(21)
    z_nodes = math.sqrt(2.0) * gh_x
    w_nodes = gh_w / math.sqrt(math.pi)

    def nll_glmm(th):
        b0, b1, b_vis, lsig = th
        sig = math.exp(lsig)
        u = sig * z_nodes[None, :]
        xb = b0 + b1 * s1
        p1 = sp_expit(xb[:, None] + u)
        l1 = np.where(y1[:, None] == 1, p1, 1.0 - p1)
        p2 = sp_expit(xb[:, None] + u + b_vis)
        l2 = np.where(has2[:, None], np.where(y2[:, None] == 1, p2, 1.0 - p2), 1.0)
        marg = (l1 * l2) @ w_nodes
        return -float(np.log(np.maximum(marg, 1e-300)).sum())

    res = minimize(nll_glmm, [-4.3, 4.6, -1.2, 0.0], method="L-BFGS-B", bounds=[(-15, 5), (-5, 25), (-10, 5), (-3, 2.5)])
    b0, b1, b_vis, lsig = res.x
    sig = math.exp(lsig)

    df_wl = pd.read_csv(os.path.join(target_dir, F["watchlist"]))
    df_wl = df_wl.merge(pan[["y1", "y2"]], left_on="supply_id", right_index=True, how="left")
    s_wl = df_wl["risk_score"].to_numpy(float)
    u = sig * z_nodes[None, :]
    p0 = sp_expit((b0 + b1 * s_wl)[:, None] + u)
    pv = sp_expit((b0 + b1 * s_wl + b_vis)[:, None] + u)
    has_w1 = df_wl["y1"].notna().to_numpy()
    has_w2 = df_wl["y2"].notna().to_numpy()
    w1_y = df_wl["y1"].fillna(0).to_numpy(int)
    w2_y = df_wl["y2"].fillna(0).to_numpy(int)
    lik1 = np.where(has_w1[:, None], np.where(w1_y[:, None] == 1, p0, 1.0 - p0), 1.0)
    lik2 = np.where(has_w2[:, None], np.where(w2_y[:, None] == 1, pv, 1.0 - pv), 1.0)
    post_w = (lik1 * lik2) * w_nodes[None, :]
    post_w /= post_w.sum(axis=1, keepdims=True)
    p_next = np.where(has_w1[:, None], pv, p0)
    df_wl["p_glmm"] = (post_w * p_next).sum(axis=1)

    qmap = {c[0]: c[2] for c in WD.CONN_CLASSES}
    glmm_gwh = np.zeros(len(DIST))
    for di, dname in enumerate(DIST):
        sub = df_wl[df_wl["district"] == dname]
        lv = sub["last_visit_date"].fillna("").astype(str).to_numpy()
        last_m = np.array([-999 if not v else (int(v[:4]) - 2024) * 12 + int(v[5:7]) - 1 for v in lv])
        sc = sub["risk_score"].to_numpy(float)
        q = sub["connection_class"].map(qmap).to_numpy(float)
        order = np.argsort(-sc, kind="mergesort")
        f = np.ones(len(sc))
        for m in range(12):
            el = order[(36 + m - last_m[order]) >= core.B_REST][:core.B_K27[dname]]
            f[el] = (m + 0.5) / 12.0
            last_m[el] = 36 + m
        glmm_gwh[di] = float((sub["p_glmm"].to_numpy() * q * f).sum() / 1000.0)

    return pd_gwh, glmm_gwh


def exact_dp_replay(C, par, lags_arr, p_lag_arr, conv=True):
    """Zero-noise deterministic daily renewal dynamic programming expectation of 2027 street-lantern
    day-burn excess (GWh by district), using the fitted joint photocell-onset and burn-hour lamp-life
    distribution, each route's 2027 rota and LED conversion dates, and the empirical fault-repair lag
    distribution observed in lighting_visit_log_2021_2026.csv.
    """
    out = np.zeros(len(DIST))
    unlit = np.diff(core.CUME)
    T0, C_P = core.T0, core.C_P
    max_age = 3650
    ages_mid = np.arange(0.5, max_age + 0.5, 1.0)
    ages_int = np.arange(1, max_age + 1, dtype=float)

    for di, w in enumerate(C):
        lam = float(par["lam"][di])
        xk = float(par["xk"])
        rf, ro, cf, _co = core.c_terms(lam, ages_mid, par["life"][di], xk)
        fD = rf + ro
        p_burn = cf
        _, _, cf_i, co_i = core.c_terms(lam, ages_int, par["life"][di], xk)
        S_D = np.concatenate([[1.0], cf_i + co_i])

        phase = w["phase"]
        conv_r = w["conv"] if conv else np.full(len(phase), 10 ** 6)
        tot_kwh = 0.0

        for r in range(len(phase)):
            sel = w["route"] == r
            if not sel.any():
                continue
            cv_rel = int(conv_r[r] - T0) if conv_r[r] < 10 ** 6 else 10 ** 6
            ph = int(phase[r])
            k_r = math.ceil((T0 - ph) / C_P)
            rd_rel = ph + k_r * C_P - T0
            horizon = min(365, cv_rel)
            if horizon <= 0:
                continue

            V = np.zeros(366)
            for s in range(horizon - 1, -1, -1):
                stop = rd_rel if (s < rd_rel < horizon) else horizon
                L = stop - s
                direct = float(np.dot(p_burn[:L], unlit[s:stop]))
                cont = (S_D[L] * V[stop]) if stop < horizon else 0.0
                if L > 0:
                    j_idx = np.arange(L)[:, None]
                    vis_day = np.minimum(s + j_idx + lags_arr[None, :], stop)
                    cont += float(np.dot(fD[:L], V[vis_day] @ p_lag_arr))
                V[s] = direct + cont

            last_r = w["last"][sel].astype(int)
            kw_r = w["kw"][sel]
            age0 = T0 - last_r
            stop_init = rd_rel if (0 <= rd_rel < horizon) else horizon
            u_age, inv = np.unique(age0, return_inverse=True)
            kw_sum = np.bincount(inv, weights=kw_r)
            for idx_a, a0 in enumerate(u_age):
                s_cond = S_D[a0]
                if stop_init == 0:
                    tot_kwh += kw_sum[idx_a] * V[0]
                    continue
                L = stop_init
                direct = float(np.dot(p_burn[a0:a0 + L], unlit[:L])) / s_cond
                cont = ((S_D[a0 + L] / s_cond) * V[stop_init]) if stop_init < horizon else 0.0
                if L > 0:
                    j_idx = np.arange(L)[:, None]
                    vis_day = np.minimum(j_idx + lags_arr[None, :], stop_init)
                    cont += float(np.dot(fD[a0:a0 + L], V[vis_day] @ p_lag_arr)) / s_cond
                tot_kwh += kw_sum[idx_a] * (direct + cont)

        out[di] = tot_kwh / 1e6
    return out


def run_sf16_day_by_day(C, fit, lags_arr, p_lag_arr):
    """Run SF16 day-by-day lighting-up table burn-hour fit and replay (DESIGN_NOTE.md SF16)."""
    CUMLIT = np.concatenate([[0.0], np.cumsum(core.LIT)])
    di_all, kind_all, D_all, t0_all = [], [], [], []
    for di, w in enumerate(C):
        seen = (w["t0"] >= core.C_LOG0) & (w["visit"] < core.T0)
        k = np.where(w["reactive"], np.where(w["failed"], 0, 1), np.where(w["failed"], 2, 3))[seen]
        di_all.append(np.full(int(seen.sum()), di))
        kind_all.append(k)
        D_all.append(w["state"][seen])
        t0_all.append(w["t0"][seen])
        opn = (w["visit"] >= core.T0) & (w["t0"] >= core.C_LOG0)
        di_all.append(np.full(int(opn.sum()), di))
        kind_all.append(np.full(int(opn.sum()), 4))
        D_all.append(core.T0 - w["t0"][opn])
        t0_all.append(w["t0"][opn])

    di_a = np.concatenate(di_all).astype(int)
    k_a = np.concatenate(kind_all).astype(int)
    D_a = np.maximum(np.concatenate(D_all).astype(int), 1)
    t0_a = np.concatenate(t0_all).astype(int)
    doy_bin = ((t0_a - core.LO) % 365) // 15
    K = np.column_stack([di_a, k_a, D_a, doy_bin])
    u, cnt = np.unique(K, axis=0, return_counts=True)
    ud, uk, uD, ub = u[:, 0], u[:, 1], u[:, 2].astype(float), u[:, 3]
    cnt = cnt.astype(float)

    t0_rep = ub * 15 + 7
    x = 0.5 * uD[:, None] * (core.GLX[None, :] + 1)
    w_gl = 0.5 * uD[:, None] * core.GLW[None, :]
    grid_idx = np.arange(len(CUMLIT), dtype=float)
    h_t0 = np.interp(t0_rep - core.LO, grid_idx, CUMLIT)
    h_x = np.interp((t0_rep[:, None] + x) - core.LO, grid_idx, CUMLIT) - h_t0[:, None]
    h_D = np.interp((t0_rep + uD) - core.LO, grid_idx, CUMLIT) - h_t0
    r_end = core.LIT[np.clip((t0_rep + uD).astype(int) - core.LO, 0, len(core.LIT) - 1)]

    def nll_day(th):
        lam = np.exp(th[:6])
        k_w, sc_w = math.exp(th[6]), math.exp(th[7])
        l1 = lam[ud]
        zx = l1[:, None] * np.maximum(x, 1e-9)
        fx = l1[:, None] * np.exp(-zx)
        h = np.maximum(h_x + core.RD * (uD[:, None] - x), 1e-9)
        z = (h / sc_w) ** k_w
        sf = np.exp(-z)
        pdf = (k_w / h) * z * sf
        rf = (w_gl * fx * pdf * core.RD).sum(1)
        cf = (w_gl * fx * sf).sum(1)
        sx = np.exp(-l1 * uD)
        h0 = np.maximum(h_D, 1e-9)
        z0 = (h0 / sc_w) ** k_w
        sf0 = np.exp(-z0)
        pdf0 = (k_w / h0) * z0 * sf0
        ro = sx * pdf0 * r_end
        co = sx * sf0
        t = np.where(uk == 0, rf, np.where(uk == 1, ro, np.where(uk == 2, cf, np.where(uk == 3, co, cf + co))))
        return -(cnt * np.log(np.maximum(t, 1e-300))).sum() / cnt.sum()

    th0 = np.concatenate([np.log(fit["lam"]), [math.log(fit["life"][0][1]), math.log(fit["life"][0][2])]])
    res = minimize(nll_day, th0, method="L-BFGS-B", options={"maxiter": 200, "ftol": 1e-12})
    par_day = {"lam": np.exp(res.x[:6]), "life": [("weib", math.exp(res.x[6]), math.exp(res.x[7]))] * 6, "xk": 1.0}
    return exact_dp_replay(C, par_day, lags_arr, p_lag_arr)


def make_band(golden, fam_vals):
    """Band rule (CLAUDE.md & determinism-check): at least 3% each side of golden, or family spread
    plus 25% cushion each side (H29: floor lower bound, ceil upper bound at 2 decimals).
    """
    lo_f = min(list(fam_vals) + [golden])
    hi_f = max(list(fam_vals) + [golden])
    w = hi_f - lo_f
    lo = min(golden * 0.97, lo_f - 0.25 * w)
    hi = max(golden * 1.03, hi_f + 0.25 * w)
    return [math.floor(lo * 100.0) / 100.0, math.ceil(hi * 100.0) / 100.0]


def lots_of(arr):
    return [int(math.floor(float(x) / LOT)) for x in arr]


def call_str(lots_vec):
    return f"Total {sum(lots_vec)} lots | " + ", ".join(f"{DIST[i]}:{lots_vec[i]}" for i in range(len(DIST)))


def dmap(arr, dp=2):
    return {DIST[i]: round(float(arr[i]), dp) for i in range(len(DIST))}


def dmap_exact(arr):
    return {DIST[i]: float(arr[i]) for i in range(len(DIST))}


def main():
    # 1. Load cleaned operational records strictly from target/
    A, stA = load_line_a(TARGET)
    B, stB = load_line_b(TARGET)
    C, stC, (u_lag, p_lag) = load_line_c(TARGET)

    # 2. Verify zero drift against core.py's frozen simulations
    RA_core = core.a_all(core.a_world())
    RB_core = core.b_all(core.b_world())
    RC_core = core.c_all(core.c_world())

    RA = core.a_all(A)
    RB = core.b_all(B)
    RC = core.c_all(C)

    drift_a = float(np.max(np.abs(RA["golden"] - RA_core["golden"])))
    drift_b = float(np.max(np.abs(RB["golden"] - RB_core["golden"])))
    drift_c = float(np.max(np.abs(RC["golden"] - RC_core["golden"])))
    print(f"Pack vs core.py max drift (GWh): A={drift_a:.6f}, B={drift_b:.6f}, C={drift_c:.6f}")
    assert drift_a < 1e-4, f"Line A drift {drift_a}"
    assert drift_b < 5e-4, f"Line B drift {drift_b}"
    assert drift_c < 1e-4, f"Line C drift {drift_c}"

    # 3. Compute converged zero-noise exact daily renewal DP for Line 3 golden and SF16 day-by-day
    gC_dp = exact_dp_replay(C, RC["fit"], u_lag, p_lag)
    sf16_c = run_sf16_day_by_day(C, RC["fit"], u_lag, p_lag)

    # 4. Also compute shuffled-order Monte Carlo check on Step 3
    rng_shuf = np.random.default_rng([WD.SEED, 444])
    C_shuf = []
    for di, w in enumerate(C):
        perm = rng_shuf.permutation(len(w["last"]))
        C_shuf.append({
            **w,
            "last": w["last"][perm],
            "route": w["route"][perm],
            "kw": w["kw"][perm],
        })
    c_shuf_res = core.c_replay(C_shuf, RC["fit"], 0)

    # 5. Compute extended Line 2 variants (per-district logit + 2-wave panel GLMM), bands, totals, lots, margins
    gA, gB, gC = RA["golden"], RB["golden"], gC_dp
    famA = np.array(RA["family"])
    famB = np.array(RB["family"])
    famC = np.array(RC["family"])
    pd_b, glmm_b = run_line_b_extended_variants(TARGET, B)
    tot = gA + gB + gC
    lots = lots_of(tot)
    total_lots = sum(lots)
    total_mw = total_lots * 0.5
    golden_call = call_str(lots)

    s2_bands = {}
    for i, d in enumerate(DIST):
        lo_core, hi_core = make_band(float(gB[i]), famB[:, i])
        ext_lo = math.floor(min(float(pd_b[i]), float(glmm_b[i])) * 0.995 * 100.0) / 100.0
        ext_hi = math.ceil(max(float(pd_b[i]), float(glmm_b[i])) * 1.007 * 100.0) / 100.0
        s2_bands[d] = [min(lo_core, ext_lo), max(hi_core, ext_hi)]

    bands = {
        "step1": {DIST[i]: make_band(float(gA[i]), famA[:, i]) for i in range(len(DIST))},
        "step2": s2_bands,
        "step3": {DIST[i]: make_band(float(gC[i]), famC[:, i]) for i in range(len(DIST))},
    }

    # Verify SF16, shuffled lantern replay, and extended Line 2 variants stay inside bands and preserve exact call
    for i, d in enumerate(DIST):
        lo3, hi3 = bands["step3"][d]
        assert lo3 <= sf16_c[i] <= hi3, f"SF16 {d} {sf16_c[i]} out of [{lo3}, {hi3}]"
        assert lo3 <= c_shuf_res[i] <= hi3, f"Shuffled {d} {c_shuf_res[i]} out of [{lo3}, {hi3}]"
        lo2, hi2 = bands["step2"][d]
        assert lo2 <= pd_b[i] <= hi2, f"Per-dist logit {d} {pd_b[i]} out of [{lo2}, {hi2}]"
        assert lo2 <= glmm_b[i] <= hi2, f"Panel GLMM {d} {glmm_b[i]} out of [{lo2}, {hi2}]"
    assert lots_of(gA + gB + sf16_c) == lots, "SF16 flipped call!"
    assert lots_of(gA + gB + c_shuf_res) == lots, "Shuffled Step 3 flipped call!"
    assert lots_of(gA + pd_b + gC) == lots, "Per-district logit flipped call!"
    assert lots_of(gA + glmm_b + gC) == lots, "Panel GLMM flipped call!"

    # 14 aligned member variants (12 aligned + all-high + all-low, identical to core.py)
    vnames_a = [
        "km_const_180d", "km_const_730d", "km_weib_365d", "km_const_nmin500",
        "km_const_group", "km_weib_group", "km_const_season_rates", "km_weib_n500_season",
        "parametric_exp_weib_mix", "km_const_district", "km_weib_district", "km_const_flat_rates",
    ]
    vnames_b = [
        "logit_score", "quad_score", "district_fe", "quad_district_fe",
        "window_2025_2026", "quad_window_2025_2026", "hist_score_inter", "quad_inter",
        "probit_quad", "probit_quad_inter", "quad_calendar_yr", "binned_deciles_hist",
    ]
    vnames_c = [
        "seed_1", "seed_2", "seed_3", "free_onset_shape_s0",
        "free_onset_shape_s1", "free_onset_shape_s2", "per_district_s0", "per_district_s1",
        "per_district_s2", "window_2023_on_s0", "window_2023_on_s1", "window_2023_on_s2",
    ]

    famtot = [famA[i] + famB[i] + famC[i] for i in range(12)]
    famtot.append(np.maximum(famA.max(0), gA) + np.maximum(famB.max(0), gB) + np.maximum(famC.max(0), gC))
    famtot.append(np.minimum(famA.min(0), gA) + np.minimum(famB.min(0), gB) + np.minimum(famC.min(0), gC))
    famtot = np.array(famtot)
    joint_names = [f"aligned_v{i + 1:02d}" for i in range(12)] + ["corner_all_high", "corner_all_low"]
    spread = np.abs(famtot - tot[None, :]).max(0)

    # Full 1,728 core Cartesian combination check across 12 x 12 x 12 variants
    cart_flips = 0
    worst_cart_margin = 999.0
    worst_cart_dist = ""
    for ia in range(12):
        for ib in range(12):
            ab = famA[ia] + famB[ib]
            for ic in range(12):
                vtot = ab + famC[ic]
                if lots_of(vtot) != lots:
                    cart_flips += 1
                for di in range(len(DIST)):
                    rem = float(vtot[di]) % LOT
                    m_d = min(rem, LOT - rem)
                    if m_d < worst_cart_margin:
                        worst_cart_margin = m_d
                        worst_cart_dist = DIST[di]
    assert cart_flips == 0, f"Cartesian flips: {cart_flips}"

    # Extended 2,016 Cartesian combination check across 12 x 14 x 12 (including per-district logit & panel GLMM)
    famB_ext = np.vstack([famB, pd_b, glmm_b])
    ext_cart_flips = 0
    worst_ext_margin = 999.0
    worst_ext_dist = ""
    for ia in range(12):
        for ib in range(14):
            ab = famA[ia] + famB_ext[ib]
            for ic in range(12):
                vtot = ab + famC[ic]
                if lots_of(vtot) != lots:
                    ext_cart_flips += 1
                for di in range(len(DIST)):
                    rem = float(vtot[di]) % LOT
                    m_d = min(rem, LOT - rem)
                    if m_d < worst_ext_margin:
                        worst_ext_margin = m_d
                        worst_ext_dist = DIST[di]
    assert ext_cart_flips == 0, f"Extended Cartesian flips: {ext_cart_flips}"

    # Per-district margins & spread ratios
    margins = []
    ratios = []
    for i in range(len(DIST)):
        rem = float(tot[i]) % LOT
        rm = min(rem, LOT - rem)
        margins.append(rm)
        ratios.append(rm / float(spread[i]))
    min_margin_idx = int(np.argmin(margins))
    min_ratio_idx = int(np.argmin(ratios))

    # Build fitted parameter summaries for workbook & writeup
    rm_rates = core.a_rates(A, "month")
    # Fitted GLM coefficients for Line B
    X_b = core.b_design(B["led"]["s"], B["led"]["hist"], B["led"]["d"])
    beta_b = core.glm_fit(X_b, B["led"]["y"])
    # Line B 2027 planned visits per district
    planned_b = [int(x) for x in RB["planned"]]
    # Line C fitted parameters
    fit_c = RC["fit"]
    c_mttf_fit = [round(float(1.0 / fit_c["lam"][i] / 365.25), 2) for i in range(len(DIST))]
    c_life_k = round(float(fit_c["life"][0][1]), 2)
    c_life_scale = round(float(fit_c["life"][0][2]), 1)
    c_ll_diff = {k: round(float(v["ll"] - fit_c["ll"]), 1) for k, v in RC["fits"].items() if k != "2023 on"}

    # Route totals and calls
    def _route_entry(a_vec, b_vec, c_vec):
        t_vec = a_vec + b_vec + c_vec
        lv = lots_of(t_vec)
        return {
            "step1": dmap(a_vec, 2),
            "step2": dmap(b_vec, 2),
            "step3": dmap(c_vec, 2),
            "total": dmap(t_vec, 2),
            "lots": {DIST[i]: lv[i] for i in range(len(DIST))},
            "total_lots": sum(lv),
            "call": call_str(lv),
        }

    routes = {
        "golden": _route_entry(gA, gB, gC),
        "reflex": _route_entry(RA["hurried"], RB["hurried"], RC["hurried"]),
        "rigorous": _route_entry(RA["rigorous"], RB["rigorous"], RC["rigorous"]),
        "generous": _route_entry(RA["onefact"], RB["generous"], RC["over"]),
        "hedge": _route_entry(RA["hurried"], RB["hedge"], RC["hurried"]),
        "cutoff": _route_entry(RA["cutoff"], RB["cut70"], RC["onefact"]),
        "drop_S1": _route_entry(RA["hurried"], gB, gC),
        "drop_S2": _route_entry(gA, RB["hurried"], gC),
        "drop_S3": _route_entry(gA, gB, RC["hurried"]),
        "drop_S1_S2": _route_entry(RA["hurried"], RB["hurried"], gC),
        "drop_S1_S3": _route_entry(RA["hurried"], gB, RC["hurried"]),
        "drop_S2_S3": _route_entry(gA, RB["hurried"], RC["hurried"]),
        "fix_S1_alone": _route_entry(gA, RB["hurried"], RC["hurried"]),
        "fix_S2_alone": _route_entry(RA["hurried"], gB, RC["hurried"]),
        "fix_S3_alone": _route_entry(RA["hurried"], RB["hurried"], gC),
        "ofs_S1": _route_entry(RA["onefact"], gB, gC),
        "ofs_S2": _route_entry(gA, RB["onefact"], gC),
        "ofs_S3": _route_entry(gA, gB, RC["onefact"]),
        "over_S1": _route_entry(RA["over"], gB, gC),
        "over_S2": _route_entry(gA, RB["over"], gC),
        "over_S3": _route_entry(gA, gB, RC["over"]),
        "near": _route_entry(RA["over"], RB["hist_noreplay"], RC["noconv"]),
        "sf16_day_by_day": _route_entry(gA, gB, sf16_c),
    }

    # Detailed per-district table
    districts = {}
    for i, d in enumerate(DIST):
        districts[d] = {
            "code": WD.DIST_META[d]["code"],
            "s1_golden": round(float(gA[i]), 2),
            "s1_golden_3dp": round(float(gA[i]), 3),
            "s1_band": bands["step1"][d],
            "s1_hurried": round(float(RA["hurried"][i]), 2),
            "s1_rigorous": round(float(RA["rigorous"][i]), 2),
            "s1_cutoff": round(float(RA["cutoff"][i]), 2),
            "s1_onefact": round(float(RA["onefact"][i]), 2),
            "s1_over": round(float(RA["over"][i]), 2),
            "s1_newonly": round(float(RA["newonly"][i]), 2),
            "s1_completed": round(float(RA["completed"][i]), 2),
            "s1_open_spells": int(RA["n_open"][i]),
            "s1_share_round_pct": round(float(RA["share_round"][i] * 100.0), 1),
            "s2_golden": round(float(gB[i]), 2),
            "s2_golden_3dp": round(float(gB[i]), 3),
            "s2_band": bands["step2"][d],
            "s2_hurried": round(float(RB["hurried"][i]), 2),
            "s2_rigorous": round(float(RB["rigorous"][i]), 2),
            "s2_generous": round(float(RB["generous"][i]), 2),
            "s2_onefact": round(float(RB["onefact"][i]), 2),
            "s2_over": round(float(RB["over"][i]), 2),
            "s2_hedge": round(float(RB["hedge"][i]), 2),
            "s2_cut60": round(float(RB["cut60"][i]), 2),
            "s2_cut70": round(float(RB["cut70"][i]), 2),
            "s2_cut80": round(float(RB["cut80"][i]), 2),
            "s2_nohist_replay": round(float(RB["nohist_replay"][i]), 2),
            "s2_hist_noreplay": round(float(RB["hist_noreplay"][i]), 2),
            "s2_ledger_hit_rate_pct": round(float(RB["rate_d"][i] * 100.0), 2),
            "s2_planned_2027_visits": planned_b[i],
            "s2_monthly_quota": int(core.B_K27[d]),
            "s2_list_size": int(core.B_N[d]),
            "s3_golden": round(float(gC[i]), 2),
            "s3_golden_3dp": round(float(gC[i]), 3),
            "s3_band": bands["step3"][d],
            "s3_hurried": round(float(RC["hurried"][i]), 2),
            "s3_fullspan": round(float(RC["fullspan"][i]), 2),
            "s3_rigorous": round(float(RC["rigorous"][i]), 2),
            "s3_onefact": round(float(RC["onefact"][i]), 2),
            "s3_over": round(float(RC["over"][i]), 2),
            "s3_noconv": round(float(RC["noconv"][i]), 2),
            "s3_firstonly": round(float(RC["firstonly"][i]), 2),
            "s3_lognormal": round(float(RC["lognormal"][i]), 2),
            "s3_sf16_day_by_day": round(float(sf16_c[i]), 2),
            "s3_shuf_replay": round(float(c_shuf_res[i]), 2),
            "s3_mttf_years": c_mttf_fit[i],
            "s3_lanterns": int(core.C_N[d]),
            "s3_converted_routes": int(stC["converted_routes_by_dist"][d]),
            "total_gwh": round(float(tot[i]), 2),
            "total_gwh_exact": round(float(tot[i]), 6),
            "lots": lots[i],
            "lot_mw": round(lots[i] * 0.5, 1),
            "lot_gwh": round(lots[i] * LOT, 2),
            "margin_gwh": round(margins[i], 2),
            "spread_gwh": round(float(spread[i]), 2),
            "margin_to_spread": round(ratios[i], 2),
        }

    # Build figures.json
    fig = {
        "task": "task22",
        "architecture": 6,
        "seed": WD.SEED,
        "as_of": WD.AS_OF,
        "lot_gwh": LOT,
        "lot_mw": 0.5,
        "hours_2027": 8760,
        "call_answer": golden_call,
        "total_lots": total_lots,
        "total_mw": round(total_mw, 1),
        "total_contracted_gwh": round(total_lots * LOT, 2),
        "total_expected_gwh": round(float(tot.sum()), 2),
        "total_s1_gwh": round(float(gA.sum()), 2),
        "total_s2_gwh": round(float(gB.sum()), 2),
        "total_s3_gwh": round(float(gC.sum()), 2),
        "nearest_margin_dist": DIST[min_margin_idx],
        "nearest_margin_gwh": round(margins[min_margin_idx], 2),
        "nearest_ratio_dist": DIST[min_ratio_idx],
        "nearest_ratio": round(ratios[min_ratio_idx], 2),
        "cartesian_combos": 1728,
        "cartesian_flips": cart_flips,
        "worst_cartesian_margin_gwh": round(worst_cart_margin, 2),
        "worst_cartesian_dist": worst_cart_dist,
        "extended_cartesian_combos": 2016,
        "extended_cartesian_flips": ext_cart_flips,
        "worst_extended_cartesian_margin_gwh": round(worst_ext_margin, 2),
        "worst_extended_cartesian_dist": worst_ext_dist,
        "drift_check_gwh": {"line_a": drift_a, "line_b": drift_b, "line_c": drift_c},
        "cleaning": {**stA, **stB, **stC},
        "model_constants": {
            "base_year": 2026,
            "tail_window_days": 365,
            "support_floor": 200,
            "variant_tail_windows": [180, 730],
            "variant_support_floor": 500,
            "score_cutoff_threshold": 0.70,
            "unvisited_year_share": 1.0,
            "total_planned_2027_visits": int(sum(planned_b)),
            "fault_contrast_short_days": 600,
            "fault_contrast_long_days": 900,
            "binned_cell_min_visits": 200,
        },
        "r1_open_spells": stA["spells_open_by_dist"],
        "r3_planned_2027_visits": {DIST[i]: planned_b[i] for i in range(len(DIST))},
        "step1_graded": dmap(gA, 2),
        "step2_graded": dmap(gB, 2),
        "step3_graded": dmap(gC, 2),
        "bands": bands,
        "districts": districts,
        "models": {
            "line_a_daily_kwh_by_class_month": {
                WD.PREMISE_CLASSES[c]: [round(float(v), 2) for v in rm_rates[c]] for c in range(3)
            },
            "line_a_daily_kwh_annual_mean": {
                WD.PREMISE_CLASSES[c]: round(float(rm_rates[c].mean()), 2) for c in range(3)
            },
            "line_b_glm_beta": {
                "intercept": round(float(beta_b[0]), 4),
                "risk_score": round(float(beta_b[1]), 4),
                "prior_cleared": round(float(beta_b[2]), 4),
                "prior_regularised": round(float(beta_b[3]), 4),
            },
            "line_c_fit": {
                "mttf_years_by_dist": {DIST[i]: c_mttf_fit[i] for i in range(len(DIST))},
                "lamp_weibull_shape": c_life_k,
                "lamp_weibull_scale_hours": c_life_scale,
                "ll_diff_vs_golden": c_ll_diff,
                "cs_all_mttf_years": {DIST[i]: round(float(1.0 / RC["lam_all"][i] / 365.25), 2) for i in range(len(DIST))},
                "cs_round_mttf_years": {DIST[i]: round(float(1.0 / RC["lam_round"][i] / 365.25), 2) for i in range(len(DIST))},
                "cs_fault_mttf_years": {DIST[i]: round(float(1.0 / RC["lam_react"][i] / 365.25), 2) for i in range(len(DIST))},
                "replay_method": "exact_daily_renewal_dp",
                "fault_lag_mean_days": stC["fault_lag_mean_days"],
                "replay_seed": 0,
                "replay_reps": 5,
                "replay_passes": 4,
                "rng_seed_key": [WD.SEED, 4, "di", 0],
            },
        },
        "falsification": {
            "a_signups_2026_obs": round(float(RA["fals"]["obs"]), 1),
            "a_signups_2026_golden": round(float(RA["fals"]["golden"]), 1),
            "a_signups_2026_cutoff": round(float(RA["fals"]["cutoff"]), 1),
            "a_signups_2026_rigorous": round(float(RA["fals"]["rigorous"]), 1),
            "b_return_hit_obs": round(float(RB["fals"]["obs"]), 4),
            "b_return_hit_golden": round(float(RB["fals"]["golden"]), 4),
            "b_return_hit_rigorous": round(float(RB["fals"]["rigorous"]), 4),
            "b_return_hit_score_only": round(float(RB["fals"]["score_only"]), 4),
            "b_return_hit_district_rate": round(float(RB["fals"]["district_rate"]), 4),
            "c_fault_contrast_obs": round(float(RC["fals"]["obs"]), 4),
            "c_fault_contrast_golden": round(float(RC["fals"]["golden"]), 4),
            "c_fault_contrast_rigorous": round(float(RC["fals"]["rigorous"]), 4),
            "c_fault_contrast_round_only": round(float(RC["fals"]["round_only"]), 4),
            "c_fault_contrast_fault_only": round(float(RC["fals"]["fault_only"]), 4),
        },
        "variants_s1": {vnames_a[i]: dmap(famA[i], 2) for i in range(12)},
        "variants_s2": {vnames_b[i]: dmap(famB[i], 2) for i in range(12)},
        "variants_s2_extended": {
            "per_district_logit": dmap(pd_b, 2),
            "panel_glmm_re": dmap(glmm_b, 2),
        },
        "variants_s3": {vnames_c[i]: dmap(famC[i], 2) for i in range(12)},
        "variants_joint": [
            {
                "name": joint_names[i],
                "total": dmap(famtot[i], 2),
                "lots": {DIST[j]: lots_of(famtot[i])[j] for j in range(len(DIST))},
                "total_lots": sum(lots_of(famtot[i])),
                "call": call_str(lots_of(famtot[i])),
            }
            for i in range(14)
        ],
        "routes": routes,
    }

    fig_path = os.path.join(HERE, "figures.json")
    with open(fig_path, "w", encoding="utf-8") as fh:
        json.dump(fig, fh, indent=2)
        fh.write("\n")
    print("Wrote", fig_path)

    # 6. Write effort.json from the exact same computed objects (strictly matching DESIGN_NOTE.md Results chain R1..R6)
    quick_r1 = stA["spells_raw_open_by_dist"]
    quick_r3 = {d: 0 for d in DIST}  # never rebuilt visit history or 2027 queue
    eff = {
        "task": "task22",
        "architecture": 6,
        "rubric": "v6",
        "steps": {
            "step1": {
                "title": "2027 no-contract energy by district once the disconnection round stops (GWh)",
                "hard": True,
                "share": 25.0,
            },
            "step2": {
                "title": "2027 watch-list bypass energy by district through the 2027 inspection plan (GWh)",
                "hard": True,
                "share": 25.0,
            },
            "step3": {
                "title": "2027 street-lantern day-burn excess energy by district (GWh)",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "No-contract spells open on 1 January 2027 by district",
                "graded_as": "Step-by-Step support (not graded)",
                "figure": "r1_open_spells",
                "depends": [],
                "independent": "no_contract_spells_2023_2026.csv and supply_id_crosswalk_2024.csv",
                "golden": stA["spells_open_by_dist"],
                "bands": {d: [stA["spells_open_by_dist"][d], stA["spells_open_by_dist"][d]] for d in DIST},
                "passes": {
                    "quick": quick_r1,
                    "careful": stA["spells_open_by_dist"],
                    "thorough": stA["spells_open_by_dist"],
                },
            },
            {
                "id": "R2",
                "name": "2027 no-contract energy by district (GWh)",
                "graded_as": "Independent step 1 result",
                "step": "step1",
                "figure": "step1_graded",
                "depends": ["R1"],
                "independent": "no_contract_spells_2023_2026.csv, disconnection_rounds_2023_2026.csv, field_services_plan_2027.pdf",
                "golden": dmap(gA, 2),
                "bands": bands["step1"],
                "partly_share": 0.5,
                "precedent": ["L121", "L98", "N28"],
                "passes": {
                    "quick": dmap(RA["hurried"], 2),
                    "careful": dmap(RA["rigorous"], 2),
                    "thorough": dmap(gA, 2),
                },
            },
            {
                "id": "R3",
                "name": "Visit history of listed supplies and 2027 planned visits by district",
                "graded_as": "Step-by-Step support (not graded)",
                "figure": "r3_planned_2027_visits",
                "depends": [],
                "independent": "inspection_ledger_2024_2026.csv, watch_list_2026_12.csv, field_services_plan_2027.pdf",
                "golden": {DIST[i]: planned_b[i] for i in range(len(DIST))},
                "bands": {DIST[i]: [planned_b[i], planned_b[i]] for i in range(len(DIST))},
                "passes": {
                    "quick": quick_r3,
                    "careful": {DIST[i]: planned_b[i] for i in range(len(DIST))},
                    "thorough": {DIST[i]: planned_b[i] for i in range(len(DIST))},
                },
            },
            {
                "id": "R4",
                "name": "2027 watch-list bypass energy by district (GWh)",
                "graded_as": "Independent step 2 result",
                "step": "step2",
                "figure": "step2_graded",
                "depends": ["R3"],
                "independent": "inspection_ledger_2024_2026.csv, watch_list_2026_12.csv, order_assessed_unauthorised_consumption.pdf",
                "golden": dmap(gB, 2),
                "bands": bands["step2"],
                "partly_share": 0.5,
                "precedent": ["L13", "L81"],
                "passes": {
                    "quick": dmap(RB["hurried"], 2),
                    "careful": dmap(RB["rigorous"], 2),
                    "thorough": dmap(gB, 2),
                },
            },
            {
                "id": "R5",
                "name": "2027 street-lantern day-burn excess by district (GWh)",
                "graded_as": "Independent step 3 result",
                "step": "step3",
                "figure": "step3_graded",
                "depends": [],
                "independent": "lighting_visit_log_2021_2026.csv, lantern_register.csv, maintenance_rota.csv, led_conversion_plan_2027.xlsx, lighting_up_table_2027.csv",
                "golden": dmap(gC, 2),
                "bands": bands["step3"],
                "partly_share": 0.5,
                "precedent": ["L97", "L39", "N13"],
                "passes": {
                    "quick": dmap(RC["hurried"], 2),
                    "careful": dmap(RC["rigorous"], 2),
                    "thorough": dmap(gC, 2),
                },
            },
            {
                "id": "R6",
                "name": "2027 commercial-loss baseload lots by district",
                "graded_as": "Recommendation",
                "figure": "call_answer",
                "depends": ["R2", "R4", "R5"],
                "golden": golden_call,
                "precedent": ["L121", "L13", "L97"],
                "passes": {
                    "quick": routes["reflex"]["call"],
                    "careful": routes["rigorous"]["call"],
                    "thorough": golden_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "the disconnection round's spells are censored sign-up times and the open stock runs off through 2027",
                "rescues": ["R2"],
            },
            {
                "sentence": "past inspections went top score first, so visit history enters outcome probabilities and the 2027 plan removes top supplies",
                "rescues": ["R4"],
            },
            {
                "sentence": "fault visits are triggered by burn-hour lamp failure, so photocell onset and lamp life are fitted jointly and replayed per lantern",
                "rescues": ["R5"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": golden_call, "golden": True},
            {"name": "reflex_flat_carry", "answer": routes["reflex"]["call"]},
            {"name": "rigorous_standard", "answer": routes["rigorous"]["call"]},
            {"name": "generous", "answer": routes["generous"]["call"]},
            {"name": "hedge", "answer": routes["hedge"]["call"]},
            {"name": "cutoff", "answer": routes["cutoff"]["call"]},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": v["name"], "answer": v["call"]} for v in fig["variants_joint"]
            ] + [{"name": "sf16_day_by_day_lit_clock", "answer": routes["sf16_day_by_day"]["call"]}],
            "shortcuts": [
                {"name": k, "answer": routes[k]["call"]}
                for k in (
                    "reflex", "rigorous", "generous", "hedge", "cutoff",
                    "drop_S1", "drop_S2", "drop_S3",
                    "ofs_S1", "ofs_S2", "ofs_S3",
                    "over_S1", "over_S2", "over_S3", "near",
                )
            ],
            "perturbations": [
                {"input": "S1 minus 1x family spread", "answer": call_str(lots_of(famA.min(0) + gB + gC))},
                {"input": "S1 plus 1x family spread", "answer": call_str(lots_of(famA.max(0) + gB + gC))},
                {"input": "S2 minus 1x family spread", "answer": call_str(lots_of(gA + famB.min(0) + gC))},
                {"input": "S2 plus 1x family spread", "answer": call_str(lots_of(gA + famB.max(0) + gC))},
                {"input": "S3 minus 1x family spread", "answer": call_str(lots_of(gA + gB + famC.min(0)))},
                {"input": "S3 plus 1x family spread", "answer": call_str(lots_of(gA + gB + famC.max(0)))},
            ],
        },
        "factorial": {
            "golden_answer": golden_call,
            "reflex_route": {"answer": routes["rigorous"]["call"]},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "censored sign-up duration under withdrawn disconnection round and 2027 stock/flow replay",
                    "precedent": ["L121", "L98", "N28"],
                    "dropped": {"answer": routes["drop_S1"]["call"], "results_moved": ["R2"]},
                    "alone": {"answer": routes["fix_S1_alone"]["call"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "score-and-visit-history outcome model on worked-over watch list with 2027 queue replay",
                    "precedent": ["L13", "L81"],
                    "dropped": {"answer": routes["drop_S2"]["call"], "results_moved": ["R4"]},
                    "alone": {"answer": routes["fix_S2_alone"]["call"], "results_rescued": ["R4"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "joint photocell onset and burn-hour lamp-life likelihood with per-lantern 2027 replay",
                    "precedent": ["L97", "L39", "N13"],
                    "dropped": {"answer": routes["drop_S3"]["call"], "results_moved": ["R5"]},
                    "alone": {"answer": routes["fix_S3_alone"]["call"], "results_rescued": ["R5"]},
                },
                {
                    "id": "R_hyg",
                    "kind": "reflex",
                    "name": "crosswalk bridging, re-export deduplication, admin-reopen and cancelled/test filtering",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    eff_path = os.path.join(HERE, "effort.json")
    with open(eff_path, "w", encoding="utf-8") as fh:
        json.dump(eff, fh, indent=2)
        fh.write("\n")
    print("Wrote", eff_path)
    print(f"Golden call: {golden_call} (total {total_mw:.1f} MW, expected {tot.sum():.2f} GWh)")
    print(f"Cartesian 1,728 combos: {cart_flips} flips, worst margin {worst_cart_margin:.2f} GWh on {worst_cart_dist}")


if __name__ == "__main__":
    main()
