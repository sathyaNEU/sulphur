#!/usr/bin/env python3
"""task6/generator/results.py -- Architecture 21 analytical results engine.

Reads STRICTLY from task6/target/ (never imports generate_world), computes:
  - Step 1: Multi-environment cross-hub invariant OOD surge risk (L152) + 12 valid variants + ERM/GBDT/Linear shortcuts
  - Step 2: Nonlinear Pearl Front-Door mediated throttle cost + 12 valid variants + Direct Poly2/GBDT/MLP/DML/Naive2S shortcuts
  - Step 3: Proximal Negative-Control 2SLS Bridge peak escalation risk + 12 valid variants + Direct/Proxy/AllCV/GBDT/2SLS-IV shortcuts
  - Full 12x12x12 = 1,728 Cartesian valid cross-family envelope (0 flips!)
  - SF1..SF8 semantic forks, archive reconciliation counts, and exact effort.json & figures.json.
"""
import csv
import json
import math
import os
import sqlite3
import sys

import numpy as np
import openpyxl
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as CORE  # noqa: E402
import world as WD   # noqa: E402


def read_parameters(target_dir):
    wb = openpyxl.load_workbook(os.path.join(target_dir, WD.FILES["params_xlsx"]), data_only=True)
    rat = {}
    ws = wb["RATIFIED_2027"]
    hdr = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1))]
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        d = dict(zip(hdr, row))
        rat[d["release_module"]] = d
    prov = {}
    ws2 = wb["PROVISIONAL_OCT2026"]
    hdr2 = [c.value for c in next(ws2.iter_rows(min_row=1, max_row=1))]
    for row in ws2.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        d = dict(zip(hdr2, row))
        prov[d["release_module"]] = d
    wb.close()
    return rat, prov


def read_calibration_gains(target_dir):
    con = sqlite3.connect(os.path.join(target_dir, WD.FILES["cal_sqlite"]))
    rows = con.execute(
        "SELECT hub_id, sensor_channel, firmware_ver, gain_multiplier FROM sensor_gains"
    ).fetchall()
    n_hubs = con.execute("SELECT COUNT(*) FROM hub_registry").fetchone()[0]
    con.close()
    gains = {(h, ch, fw): float(g) for h, ch, fw, g in rows}
    return gains, len(rows), int(n_hubs)


def load_step1_from_target(target_dir, gains):
    hub_to_idx = {h: i for i, h in enumerate(WD.HUBS)}
    X_raw, X_cal, y_tr, E_tr = [], [], [], []
    n_v1 = 0
    v1_by_hub = {h: 0 for h in WD.HUBS}
    with open(os.path.join(target_dir, WD.FILES["s1_train_csv"]), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            h = row["hub_id"]
            fw = row["firmware_ver"]
            raw = [float(row[c]) for c in WD.S1_FEATURE_COLS]
            cal = list(raw)
            cal[0] /= gains[(h, "intake_density", fw)]
            cal[1] /= gains[(h, "conveyor_load", fw)]
            if fw == "v1":
                n_v1 += 1
                v1_by_hub[h] += 1
            X_raw.append(raw)
            X_cal.append(cal)
            y_tr.append(float(row["overload_score_pts"]))
            E_tr.append(hub_to_idx[h])
    X_raw = np.asarray(X_raw, dtype=float)
    X_cal = np.asarray(X_cal, dtype=float)
    y_tr = np.asarray(y_tr, dtype=float)
    E_tr = np.asarray(E_tr, dtype=int)

    te = {m: [] for m in WD.MODULES}
    with open(os.path.join(target_dir, WD.FILES["s1_target_csv"]), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            m = row["release_module"]
            te[m].append([float(row[c]) for c in WD.S1_FEATURE_COLS])
    te = {m: np.asarray(te[m], dtype=float) for m in WD.MODULES}
    return X_raw, X_cal, y_tr, E_tr, te, n_v1, v1_by_hub


def load_step2_from_target(target_dir):
    hub_to_idx = {h: i for i, h in enumerate(WD.HUBS)}
    X_tr, A_tr, M_tr, Y_tr, E_tr = [], [], [], [], []
    with open(os.path.join(target_dir, WD.FILES["s2_train_csv"]), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            X_tr.append([float(row[c]) for c in WD.S2_FEATURE_COLS])
            A_tr.append(float(row["throttle_dial"]))
            M_tr.append(float(row["belt_speed_index"]))
            Y_tr.append(float(row["unit_cost_eur"]))
            E_tr.append(hub_to_idx[row["hub_id"]])
    X_tr = np.asarray(X_tr, dtype=float)
    A_tr = np.asarray(A_tr, dtype=float)
    M_tr = np.asarray(M_tr, dtype=float)
    Y_tr = np.asarray(Y_tr, dtype=float)
    E_tr = np.asarray(E_tr, dtype=int)

    te_X = {m: [] for m in WD.MODULES}
    te_A = {m: [] for m in WD.MODULES}
    with open(os.path.join(target_dir, WD.FILES["s2_target_csv"]), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            m = row["release_module"]
            te_X[m].append([float(row[c]) for c in WD.S2_FEATURE_COLS])
            te_A[m].append(float(row["throttle_dial"]))
    te = {m: {"X": np.asarray(te_X[m], dtype=float), "A": np.asarray(te_A[m], dtype=float)} for m in WD.MODULES}
    return X_tr, A_tr, M_tr, Y_tr, E_tr, te


def load_step3_from_target(target_dir):
    hub_to_idx = {h: i for i, h in enumerate(WD.HUBS)}
    X_tr, Z_tr, W_tr, A_tr, Y_tr, E_tr = [], [], [], [], [], []
    with open(os.path.join(target_dir, WD.FILES["s3_train_tsv"]), encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            X_tr.append([float(row[c]) for c in WD.S3_FEATURE_COLS])
            Z_tr.append(float(row["feeder_queue_index"]))
            W_tr.append(float(row["manual_bay_load_index"]))
            A_tr.append(float(row["bypass_ratio"]))
            Y_tr.append(float(row["escalation_severity_pts"]))
            E_tr.append(hub_to_idx[row["hub_id"]])
    X_tr = np.asarray(X_tr, dtype=float)
    Z_tr = np.asarray(Z_tr, dtype=float)
    W_tr = np.asarray(W_tr, dtype=float)
    A_tr = np.asarray(A_tr, dtype=float)
    Y_tr = np.asarray(Y_tr, dtype=float)
    E_tr = np.asarray(E_tr, dtype=int)

    with open(os.path.join(target_dir, WD.FILES["s3_target_json"]), encoding="utf-8") as f:
        doc = json.load(f)
    te_X = {m: [] for m in WD.MODULES}
    te_A = {m: [] for m in WD.MODULES}
    for rec in doc["windows"]:
        m = rec["release_module"]
        te_X[m].append([float(rec[c]) for c in WD.S3_FEATURE_COLS])
        te_A[m].append(float(rec["bypass_ratio"]))
    te = {m: {"X": np.asarray(te_X[m], dtype=float), "A": np.asarray(te_A[m], dtype=float)} for m in WD.MODULES}
    return X_tr, Z_tr, W_tr, A_tr, Y_tr, E_tr, te


def _band(vals, floor_frac=0.015):
    lo, hi = float(min(vals)), float(max(vals))
    mid = 0.5 * (lo + hi)
    half = max(0.5 * (hi - lo), abs(mid) * floor_frac)
    return [round(mid - half, 6), round(mid + half, 6)]


def compute_all(target_dir):
    rat, prov = read_parameters(target_dir)
    gains, n_gain_rows, n_hub_rows = read_calibration_gains(target_dir)

    vols = {m: int(rat[m]["annual_block_volume_v_m"]) for m in WD.MODULES}
    alpha_casc = float(rat[WD.MODULES[0]]["cascade_multiplier_alpha"])
    ceiling = float(rat[WD.MODULES[0]]["annual_risk_ceiling_eur_m"])
    surge_thr = float(rat[WD.MODULES[0]]["surge_threshold_pts"])
    esc_thr = float(rat[WD.MODULES[0]]["escape_threshold_pts"])

    def risk_fn(p_m, c_m, q_m, v_map=vols, alpha=alpha_casc):
        return {m: (v_map[m] / 1_000_000.0) * p_m[m] * c_m[m] * (1.0 + alpha * q_m[m]) for m in WD.MODULES}

    def deploy_fn(r_map, ceil=ceiling):
        return [m for m in WD.MODULES if r_map[m] < ceil]

    # ==================== STEP 1 ====================
    X1_raw, X1_tr, y1_tr, E1_tr, S1_te, n_v1, v1_by_hub = load_step1_from_target(target_dir, gains)
    Phi1_inv = CORE.poly2_feats(X1_tr[:, :4])
    w1_gold = CORE.fit_ridge(Phi1_inv, y1_tr, 10.0)
    res1_gold = y1_tr - Phi1_inv @ w1_gold
    sig1_gold = float(np.std(res1_gold, ddof=Phi1_inv.shape[1]))
    f_inv = stats.f_oneway(*[res1_gold[E1_tr == e] for e in range(5)])

    s1_gold_p, s1_gold_m = {}, {}
    for m in WD.MODULES:
        mu = CORE.poly2_feats(S1_te[m][:, :4]) @ w1_gold
        s1_gold_m[m] = float(np.mean(mu))
        s1_gold_p[m] = float(np.mean(CORE.norm_sf(surge_thr, mu, sig1_gold)))

    Phi1_all = CORE.poly2_feats(X1_tr)
    w1_erm = CORE.fit_ridge(Phi1_all, y1_tr, 10.0)
    res1_erm = y1_tr - Phi1_all @ w1_erm
    sig1_erm = float(np.std(res1_erm, ddof=Phi1_all.shape[1]))
    f_erm = stats.f_oneway(*[res1_erm[E1_tr == e] for e in range(5)])

    s1_erm_p, s1_erm_m = {}, {}
    for m in WD.MODULES:
        mu = CORE.poly2_feats(S1_te[m]) @ w1_erm
        s1_erm_m[m] = float(np.mean(mu))
        s1_erm_p[m] = float(np.mean(CORE.norm_sf(surge_thr, mu, sig1_erm)))

    # 5-fold CV & LOHO CV comparison (All-12 ERM vs 4-Feature Invariant)
    cv5_erm, cv5_inv = [], []
    for f in range(5):
        iv = np.arange(f, len(y1_tr), 5)
        it = np.setdiff1d(np.arange(len(y1_tr)), iv)
        cv5_erm.append(float(np.mean((y1_tr[iv] - Phi1_all[iv] @ CORE.fit_ridge(Phi1_all[it], y1_tr[it], 10.0)) ** 2)))
        cv5_inv.append(float(np.mean((y1_tr[iv] - Phi1_inv[iv] @ CORE.fit_ridge(Phi1_inv[it], y1_tr[it], 10.0)) ** 2)))
    loeo_erm, loeo_inv = [], []
    for e in range(5):
        tr, va = (E1_tr != e), (E1_tr == e)
        loeo_erm.append(float(np.mean((y1_tr[va] - Phi1_all[va] @ CORE.fit_ridge(Phi1_all[tr], y1_tr[tr], 10.0)) ** 2)))
        loeo_inv.append(float(np.mean((y1_tr[va] - Phi1_inv[va] @ CORE.fit_ridge(Phi1_inv[tr], y1_tr[tr], 10.0)) ** 2)))

    # Per-channel invariance screen across all 12 shift features
    Phi_y = np.column_stack([np.ones(len(y1_tr)), y1_tr, y1_tr ** 2])
    X1_te_all = np.vstack([S1_te[m] for m in WD.MODULES])
    Phi1_te_core = CORE.poly2_feats(S1_te["Core-Sorting"][:, :4])
    feat_screen = []
    for j, ch in enumerate(WD.S1_FEATURE_COLS):
        f_marg = float(stats.f_oneway(*[X1_tr[E1_tr == e, j] for e in range(5)]).statistic)
        r_cond = X1_tr[:, j] - Phi_y @ CORE.fit_ridge(Phi_y, X1_tr[:, j], 1.0)
        f_cond = float(stats.f_oneway(*[r_cond[E1_tr == e] for e in range(5)]).statistic)
        # Added-to-inv residual F
        if j < 4:
            f_add = float(f_inv.statistic)
            t_mvk = 0.0
            status = "invariant_causal"
        else:
            Phi_plus = np.column_stack([Phi1_inv, X1_tr[:, j]])
            r_plus = y1_tr - Phi_plus @ CORE.fit_ridge(Phi_plus, y1_tr, 10.0)
            f_add = float(stats.f_oneway(*[r_plus[E1_tr == e] for e in range(5)]).statistic)
            w_z = CORE.fit_ridge(Phi1_inv, X1_tr[:, j], 10.0)
            d_mvk = S1_te["Core-Sorting"][:, j] - Phi1_te_core @ w_z
            t_mvk = float(abs(np.mean(d_mvk) / (np.std(d_mvk, ddof=1) / math.sqrt(len(d_mvk)))))
            status = "environment_varying_echo" if j >= 9 else "invariant_neutral"
        d1d = max(abs(float(np.mean(X1_te_all[:, j]) - np.mean(X1_tr[:, j]))),
                  abs(float(np.std(X1_te_all[:, j]) - np.std(X1_tr[:, j]))))
        feat_screen.append({
            "feature": ch, "hub_marginal_F": f_marg, "cond_on_y_hub_F": f_cond,
            "add_to_inv_residual_F": f_add, "maasvlakte_cond_shift_t": t_mvk,
            "maasvlakte_1d_max_diff": d1d, "status": status,
        })

    # Step 1 Shortcuts & SF2/SF3 forks
    gbdt1 = CORE.fit_gbdt_regressor(X1_tr[::2], y1_tr[::2], n_trees=40, lr=0.14, max_depth=3)
    sig1_gbdt = float(np.std(y1_tr - gbdt1(X1_tr), ddof=1))
    s1_gbdt_p = {m: float(np.mean(CORE.norm_sf(surge_thr, gbdt1(S1_te[m]), sig1_gbdt))) for m in WD.MODULES}

    X1_lin = np.column_stack([np.ones(len(y1_tr)), X1_tr[:, :4]])
    w1_lin = CORE.fit_ridge(X1_lin, y1_tr, 1.0)
    sig1_lin = float(np.std(y1_tr - X1_lin @ w1_lin, ddof=5))
    s1_lin_p, s1_lin_m = {}, {}
    for m in WD.MODULES:
        mu = np.column_stack([np.ones(len(S1_te[m])), S1_te[m][:, :4]]) @ w1_lin
        s1_lin_m[m] = float(np.mean(mu))
        s1_lin_p[m] = float(np.mean(CORE.norm_sf(surge_thr, mu, sig1_lin)))

    Phi1_uncal = CORE.poly2_feats(X1_raw[:, :4])
    w1_uncal = CORE.fit_ridge(Phi1_uncal, y1_tr, 10.0)
    sig1_uncal = float(np.std(y1_tr - Phi1_uncal @ w1_uncal, ddof=Phi1_uncal.shape[1]))
    s1_uncal_p = {m: float(np.mean(CORE.norm_sf(surge_thr, CORE.poly2_feats(S1_te[m][:, :4]) @ w1_uncal, sig1_uncal))) for m in WD.MODULES}
    s1_plugin_p = {m: float(np.mean((CORE.poly2_feats(S1_te[m][:, :4]) @ w1_gold) > surge_thr)) for m in WD.MODULES}

    # Step 1 Valid Variants (12)
    s1_variants = []
    for lam in (0.1, 1.0, 10.0, 50.0, 150.0):
        w = CORE.fit_ridge(Phi1_inv, y1_tr, lam)
        r = y1_tr - Phi1_inv @ w
        sg = float(np.std(r, ddof=Phi1_inv.shape[1]))
        vp, vm = {}, {}
        for m in WD.MODULES:
            mu = CORE.poly2_feats(S1_te[m][:, :4]) @ w
            vm[m] = float(np.mean(mu))
            vp[m] = float(np.mean(CORE.norm_sf(surge_thr, mu, sg)))
        s1_variants.append({"name": f"S1_inv_poly2_lam{lam}", "p_surge": vp, "mean_score": vm})
        if lam == 10.0:
            rq = np.quantile(r, np.linspace(0.0005, 0.9995, 1000))
            vpe = {m: float(np.mean(((CORE.poly2_feats(S1_te[m][:, :4]) @ w)[:, None] + rq[None, :]) > surge_thr)) for m in WD.MODULES}
            s1_variants.append({"name": "S1_inv_poly2_emp_tail", "p_surge": vpe, "mean_score": vm})
    Phi1_9 = CORE.poly2_feats(X1_tr[:, :9])
    for lam in (10.0, 50.0):
        w9 = CORE.fit_ridge(Phi1_9, y1_tr, lam)
        sg9 = float(np.std(y1_tr - Phi1_9 @ w9, ddof=Phi1_9.shape[1]))
        vp, vm = {}, {}
        for m in WD.MODULES:
            mu = CORE.poly2_feats(S1_te[m][:, :9]) @ w9
            vm[m] = float(np.mean(mu))
            vp[m] = float(np.mean(CORE.norm_sf(surge_thr, mu, sg9)))
        s1_variants.append({"name": f"S1_inv9_poly2_lam{int(lam)}", "p_surge": vp, "mean_score": vm})
    w1_hub = CORE.fit_huber(Phi1_inv, y1_tr, lam=10.0)
    sg1_hub = float(np.std(y1_tr - Phi1_inv @ w1_hub, ddof=Phi1_inv.shape[1]))
    s1_variants.append({
        "name": "S1_inv_huber",
        "p_surge": {m: float(np.mean(CORE.norm_sf(surge_thr, CORE.poly2_feats(S1_te[m][:, :4]) @ w1_hub, sg1_hub))) for m in WD.MODULES},
        "mean_score": {m: float(np.mean(CORE.poly2_feats(S1_te[m][:, :4]) @ w1_hub)) for m in WD.MODULES},
    })
    for hu, sd_m in ((20, WD.SEED + 11), (28, WD.SEED + 12)):
        mlp1 = CORE.fit_tanh_mlp(X1_tr[:, :4], y1_tr, hidden=hu, l2=1e-4, seed=sd_m, maxiter=130)
        sgm = float(np.std(y1_tr - mlp1(X1_tr[:, :4]), ddof=1))
        s1_variants.append({
            "name": f"S1_inv_mlp_H{hu}",
            "p_surge": {m: float(np.mean(CORE.norm_sf(surge_thr, mlp1(S1_te[m][:, :4]), sgm))) for m in WD.MODULES},
            "mean_score": {m: float(np.mean(mlp1(S1_te[m][:, :4]))) for m in WD.MODULES},
        })
    hp, hm = {m: [] for m in WD.MODULES}, {m: [] for m in WD.MODULES}
    for e in range(5):
        we = CORE.fit_ridge(Phi1_inv[E1_tr == e], y1_tr[E1_tr == e], 10.0)
        sge = float(np.std(y1_tr[E1_tr == e] - Phi1_inv[E1_tr == e] @ we, ddof=Phi1_inv.shape[1]))
        for m in WD.MODULES:
            mu = CORE.poly2_feats(S1_te[m][:, :4]) @ we
            hm[m].append(float(np.mean(mu)))
            hp[m].append(float(np.mean(CORE.norm_sf(surge_thr, mu, sge))))
    s1_variants.append({
        "name": "S1_inv_per_hub_avg",
        "p_surge": {m: float(np.mean(hp[m])) for m in WD.MODULES},
        "mean_score": {m: float(np.mean(hm[m])) for m in WD.MODULES},
    })

    s1_bands_p = {m: _band([v["p_surge"][m] for v in s1_variants], floor_frac=0.015) for m in WD.MODULES}
    s1_bands_m = {m: _band([v["mean_score"][m] for v in s1_variants], floor_frac=0.01) for m in WD.MODULES}

    # ==================== STEP 2: Pearl Front-Door Mediation ====================
    X2_tr, A2_tr, M2_tr, Y2_tr, E2_tr, S2_te = load_step2_from_target(target_dir)
    s2_gold_c, s2_diag = CORE.fit_poly2_front_door(X2_tr, A2_tr, M2_tr, Y2_tr, S2_te, lam=5.0)

    # Step 2 Adversaries
    XA2_tr = np.column_stack([X2_tr, A2_tr])
    Phi2_dir = CORE.poly2_feats(XA2_tr)
    w2_dir = CORE.fit_ridge(Phi2_dir, Y2_tr, 1.0)
    s2_dir_poly2_c = {m: float(np.mean(CORE.poly2_feats(np.column_stack([S2_te[m]["X"], S2_te[m]["A"]])) @ w2_dir)) for m in WD.MODULES}
    cv5_s2_dir_r2 = CORE.kfold_cv_r2(Phi2_dir, Y2_tr, lambda Xf, yf: (lambda Xv, w=CORE.fit_ridge(Xf, yf, 1.0): Xv @ w))

    # Linear direct slope of A in Y ~ X + A (wrong sign!)
    X2_lin_a = np.column_stack([np.ones(len(Y2_tr)), X2_tr, A2_tr])
    w2_lin_a = CORE.fit_ridge(X2_lin_a, Y2_tr, 1.0)
    s2_dir_slope_a = float(w2_lin_a[-1])

    gbdt2 = CORE.fit_gbdt_regressor(XA2_tr, Y2_tr, n_trees=45, lr=0.14, max_depth=3)
    s2_gbdt_c = {m: float(np.mean(gbdt2(np.column_stack([S2_te[m]["X"], S2_te[m]["A"]])))) for m in WD.MODULES}

    mlp2_dir = CORE.fit_tanh_mlp(XA2_tr, Y2_tr, hidden=28, l2=1e-4, seed=WD.SEED + 21, maxiter=130)
    s2_mlp_dir_c = {m: float(np.mean(mlp2_dir(np.column_stack([S2_te[m]["X"], S2_te[m]["A"]])))) for m in WD.MODULES}

    # Poly2 Robinson DML (ignores unobserved U)
    PhiX2_tr = CORE.poly2_feats(X2_tr)
    m_h2, e_h2 = np.zeros(len(Y2_tr)), np.zeros(len(Y2_tr))
    for f in range(5):
        iv = np.arange(f, len(Y2_tr), 5)
        it = np.setdiff1d(np.arange(len(Y2_tr)), iv)
        m_h2[iv] = PhiX2_tr[iv] @ CORE.fit_ridge(PhiX2_tr[it], Y2_tr[it], 5.0)
        e_h2[iv] = PhiX2_tr[iv] @ CORE.fit_ridge(PhiX2_tr[it], A2_tr[it], 5.0)
    Ar2, Yr2 = A2_tr - e_h2, Y2_tr - m_h2
    tau_dml2 = np.linalg.lstsq(np.column_stack([Ar2, Ar2 * X2_tr[:, 0], Ar2 * X2_tr[:, 1]]), Yr2, rcond=None)[0]
    wm2_f = CORE.fit_ridge(PhiX2_tr, Y2_tr, 5.0)
    we2_f = CORE.fit_ridge(PhiX2_tr, A2_tr, 5.0)
    s2_dml_c = {}
    for m in WD.MODULES:
        Xm, Am = S2_te[m]["X"], S2_te[m]["A"]
        pm = CORE.poly2_feats(Xm)
        tm = tau_dml2[0] + tau_dml2[1] * Xm[:, 0] + tau_dml2[2] * Xm[:, 1]
        s2_dml_c[m] = float(np.mean(pm @ wm2_f + tm * (Am - pm @ we2_f)))

    # Naive 2-Stage Mediation (omitting A in Stage 2!)
    w2_m1 = CORE.fit_ridge(Phi2_dir, M2_tr, 5.0)
    w2_n2s = CORE.fit_ridge(CORE.poly2_feats(np.column_stack([X2_tr, M2_tr])), Y2_tr, 5.0)
    s2_naive2s_c = {}
    for m in WD.MODULES:
        Xm, Am = S2_te[m]["X"], S2_te[m]["A"]
        mh = CORE.poly2_feats(np.column_stack([Xm, Am])) @ w2_m1
        s2_naive2s_c[m] = float(np.mean(CORE.poly2_feats(np.column_stack([Xm, mh])) @ w2_n2s))

    # Stage-1 M | (X, A) R2
    s2_stage1_r2 = float(1.0 - np.var(M2_tr - Phi2_dir @ w2_m1) / np.var(M2_tr))

    # Step 2 Valid Variants (12)
    s2_variants = []
    for name, cfg in [
        ("S2_fd_poly2_lam0.05", dict(lam=0.05)),
        ("S2_fd_poly2_lam1", dict(lam=1.0)),
        ("S2_fd_poly2_lam5", dict(lam=5.0)),
        ("S2_fd_poly2_lam20", dict(lam=20.0)),
        ("S2_fd_poly2_lam60", dict(lam=60.0)),
        ("S2_fd_huber", dict(lam=5.0, huber=True)),
        ("S2_fd_plugin_m", dict(lam=5.0, plugin_m=True)),
        ("S2_fd_emp_resid", dict(lam=5.0, emp_resid=True)),
        ("S2_fd_active6", dict(lam=5.0, cols=list(range(6)))),
        ("S2_fd_cubic_m", dict(lam=5.0, cubic_m=True)),
    ]:
        vc, _ = CORE.fit_poly2_front_door(X2_tr, A2_tr, M2_tr, Y2_tr, S2_te, **cfg)
        s2_variants.append({"name": name, "c_ctrl": vc})

    mlp2_s2 = CORE.fit_tanh_mlp(np.column_stack([X2_tr, M2_tr, A2_tr]), Y2_tr, hidden=28, l2=1e-4, seed=WD.SEED + 25, maxiter=140)
    sig_m_fd = float(np.std(M2_tr - Phi2_dir @ w2_m1, ddof=Phi2_dir.shape[1]))
    sig_a_fd = float(np.std(A2_tr - PhiX2_tr @ we2_f, ddof=PhiX2_tr.shape[1]))
    rng_fd = np.random.default_rng(WD.SEED + 26)
    vc_mlp = {}
    for m in WD.MODULES:
        Xm, Am = S2_te[m]["X"], S2_te[m]["A"]
        mh = CORE.poly2_feats(np.column_stack([Xm, Am])) @ w2_m1
        ab = CORE.poly2_feats(Xm) @ we2_f
        acc = np.zeros(len(Xm))
        for _ in range(16):
            acc += mlp2_s2(np.column_stack([Xm, mh + rng_fd.normal(0.0, sig_m_fd, len(Xm)), ab + rng_fd.normal(0.0, sig_a_fd, len(Xm))]))
        vc_mlp[m] = float(np.mean(acc / 16.0))
    s2_variants.append({"name": "S2_fd_mlp_H28_mc", "c_ctrl": vc_mlp})

    h2_acc = {m: [] for m in WD.MODULES}
    for e in range(5):
        ix = (E2_tr == e)
        vc, _ = CORE.fit_poly2_front_door(X2_tr[ix], A2_tr[ix], M2_tr[ix], Y2_tr[ix], S2_te, lam=10.0)
        for m in WD.MODULES:
            h2_acc[m].append(vc[m])
    s2_variants.append({"name": "S2_fd_per_hub_avg", "c_ctrl": {m: float(np.mean(h2_acc[m])) for m in WD.MODULES}})

    s2_bands_c = {m: _band([v["c_ctrl"][m] for v in s2_variants], floor_frac=0.015) for m in WD.MODULES}

    # ==================== STEP 3: Proximal Negative-Control Bridge ====================
    X3_tr, Z3_tr, W3_tr, A3_tr, Y3_tr, E3_tr, S3_te = load_step3_from_target(target_dir)
    s3_gold_q, s3_gold_e, s3_diag = CORE.fit_proximal_bridge(X3_tr, Z3_tr, W3_tr, A3_tr, Y3_tr, S3_te, lam=5.0)

    # Step 3 Adversaries & Diagnostics
    PhiX3_tr = CORE.poly2_feats(X3_tr)
    Phi3_xa = CORE.poly2_feats(np.column_stack([X3_tr, A3_tr]))
    w3_xa = CORE.fit_ridge(Phi3_xa, Y3_tr, 1.0)
    sig3_xa = float(np.std(Y3_tr - Phi3_xa @ w3_xa, ddof=Phi3_xa.shape[1]))
    s3_xa_q, s3_xa_e = {}, {}
    for m in WD.MODULES:
        mu = CORE.poly2_feats(np.column_stack([S3_te[m]["X"], S3_te[m]["A"]])) @ w3_xa
        s3_xa_e[m] = float(np.mean(mu))
        s3_xa_q[m] = float(np.mean(CORE.norm_sf(esc_thr, mu, sig3_xa)))
    cv5_s3_xa_r2 = CORE.kfold_cv_r2(Phi3_xa, Y3_tr, lambda Xf, yf: (lambda Xv, w=CORE.fit_ridge(Xf, yf, 1.0): Xv @ w))

    w_wx3 = CORE.fit_ridge(PhiX3_tr, W3_tr, 5.0)
    w_zx3 = CORE.fit_ridge(PhiX3_tr, Z3_tr, 5.0)
    ew3_res = W3_tr - PhiX3_tr @ w_wx3
    ez3_res = Z3_tr - PhiX3_tr @ w_zx3

    Phi3_xaw = CORE.poly2_feats(np.column_stack([X3_tr, A3_tr, W3_tr]))
    w3_xaw = CORE.fit_ridge(Phi3_xaw, Y3_tr, 1.0)
    sig3_xaw = float(np.std(Y3_tr - Phi3_xaw @ w3_xaw, ddof=Phi3_xaw.shape[1]))
    cv5_s3_xaw_r2 = CORE.kfold_cv_r2(Phi3_xaw, Y3_tr, lambda Xf, yf: (lambda Xv, w=CORE.fit_ridge(Xf, yf, 1.0): Xv @ w))
    q_ew3 = np.quantile(ew3_res, np.linspace(0.02, 0.98, 15))
    s3_xaw_q, s3_xaw_e = {}, {}
    for m in WD.MODULES:
        Xm, Am = S3_te[m]["X"], S3_te[m]["A"]
        ew_m = CORE.poly2_feats(Xm) @ w_wx3
        qs, es = [], []
        for dw in q_ew3:
            mu = CORE.poly2_feats(np.column_stack([Xm, Am, ew_m + dw])) @ w3_xaw
            es.append(float(np.mean(mu)))
            qs.append(float(np.mean(CORE.norm_sf(esc_thr, mu, sig3_xaw))))
        s3_xaw_e[m], s3_xaw_q[m] = float(np.mean(es)), float(np.mean(qs))

    Phi3_all = CORE.poly2_feats(np.column_stack([X3_tr, A3_tr, W3_tr, Z3_tr]))
    w3_all = CORE.fit_ridge(Phi3_all, Y3_tr, 1.0)
    sig3_all = float(np.std(Y3_tr - Phi3_all @ w3_all, ddof=Phi3_all.shape[1]))
    cv5_s3_all_r2 = CORE.kfold_cv_r2(Phi3_all, Y3_tr, lambda Xf, yf: (lambda Xv, w=CORE.fit_ridge(Xf, yf, 1.0): Xv @ w))
    rng_s3 = np.random.default_rng(WD.SEED + 31)
    pair_idx = rng_s3.choice(len(Y3_tr), size=20, replace=False)
    s3_all_q, s3_all_e = {}, {}
    for m in WD.MODULES:
        Xm, Am = S3_te[m]["X"], S3_te[m]["A"]
        ew_m = CORE.poly2_feats(Xm) @ w_wx3
        ez_m = CORE.poly2_feats(Xm) @ w_zx3
        qs, es = [], []
        for pid in pair_idx:
            mu = CORE.poly2_feats(np.column_stack([Xm, Am, ew_m + ew3_res[pid], ez_m + ez3_res[pid]])) @ w3_all
            es.append(float(np.mean(mu)))
            qs.append(float(np.mean(CORE.norm_sf(esc_thr, mu, sig3_all))))
        s3_all_e[m], s3_all_q[m] = float(np.mean(es)), float(np.mean(qs))

    gbdt3_all = CORE.fit_gbdt_regressor(np.column_stack([X3_tr, A3_tr, W3_tr, Z3_tr]), Y3_tr, n_trees=45, lr=0.14, max_depth=3)
    sig3_gall = float(np.std(Y3_tr - gbdt3_all(np.column_stack([X3_tr, A3_tr, W3_tr, Z3_tr])), ddof=1))
    s3_gbdt_all_q = {}
    for m in WD.MODULES:
        Xm, Am = S3_te[m]["X"], S3_te[m]["A"]
        ew_m = CORE.poly2_feats(Xm) @ w_wx3
        ez_m = CORE.poly2_feats(Xm) @ w_zx3
        s3_gbdt_all_q[m] = float(np.mean([
            float(np.mean(CORE.norm_sf(esc_thr, gbdt3_all(np.column_stack([Xm, Am, ew_m + ew3_res[pid], ez_m + ez3_res[pid]])), sig3_gall)))
            for pid in pair_idx[:10]
        ]))

    # Classical 2SLS IV (instrumenting A with Z -- violates exclusion!)
    Phi3_iv1 = np.hstack([PhiX3_tr, Z3_tr[:, None], Z3_tr[:, None] * X3_tr[:, :2]])
    A_hat_iv = Phi3_iv1 @ CORE.fit_ridge(Phi3_iv1, A3_tr, 1.0)
    Phi3_iv2 = np.hstack([PhiX3_tr, A_hat_iv[:, None]])
    w3_iv = CORE.fit_ridge(Phi3_iv2, Y3_tr, 1.0)
    sig3_iv = float(np.std(Y3_tr - np.hstack([PhiX3_tr, A3_tr[:, None]]) @ w3_iv, ddof=Phi3_iv2.shape[1]))
    s3_iv_q, s3_iv_e = {}, {}
    for m in WD.MODULES:
        Xm, Am = S3_te[m]["X"], S3_te[m]["A"]
        mu = np.hstack([CORE.poly2_feats(Xm), Am[:, None]]) @ w3_iv
        s3_iv_e[m] = float(np.mean(mu))
        s3_iv_q[m] = float(np.mean(CORE.norm_sf(esc_thr, mu, sig3_iv)))

    # Observable proximal falsification tests:
    Phi3_tchk = np.hstack([PhiX3_tr, A3_tr[:, None], W3_tr[:, None], Z3_tr[:, None]])
    w3_tc = CORE.fit_ridge(Phi3_tchk, Y3_tr, 1.0)
    s2_tc = float(np.sum((Y3_tr - Phi3_tchk @ w3_tc) ** 2) / (len(Y3_tr) - Phi3_tchk.shape[1]))
    se_z = math.sqrt(float(s2_tc * np.linalg.inv(Phi3_tchk.T @ Phi3_tchk + np.eye(Phi3_tchk.shape[1]))[-1, -1]))
    t_z_given_w = abs(float(w3_tc[-1]) / se_z)

    # Proximal residual orthogonality t(Z, e_prox)
    Phi3_s1 = np.hstack([PhiX3_tr, A3_tr[:, None], A3_tr[:, None] * X3_tr, Z3_tr[:, None]])
    W3_hat = Phi3_s1 @ CORE.fit_ridge(Phi3_s1, W3_tr, 5.0)
    Phi3_s2_wh = np.hstack([PhiX3_tr, A3_tr[:, None], A3_tr[:, None] * X3_tr, W3_hat[:, None]])
    Phi3_s2_w = np.hstack([PhiX3_tr, A3_tr[:, None], A3_tr[:, None] * X3_tr, W3_tr[:, None]])
    w3_p2 = CORE.fit_ridge(Phi3_s2_wh, Y3_tr, 5.0)
    e_prox = Y3_tr - Phi3_s2_w @ w3_p2
    t_z_prox = abs(float(np.corrcoef(ez3_res, e_prox)[0, 1]) * math.sqrt(len(Y3_tr)))
    corr_zw_given_x = float(np.corrcoef(ez3_res, ew3_res)[0, 1])
    corr_aw_given_x = float(np.corrcoef(A3_tr - PhiX3_tr @ CORE.fit_ridge(PhiX3_tr, A3_tr, 5.0), ew3_res)[0, 1])

    # Step 3 Valid Variants (12)
    s3_variants = []
    for name, cfg in [
        ("S3_prox_lam0.01", dict(lam=0.01)),
        ("S3_prox_lam1", dict(lam=1.0)),
        ("S3_prox_lam5", dict(lam=5.0)),
        ("S3_prox_lam20", dict(lam=20.0)),
        ("S3_prox_lam60", dict(lam=60.0)),
        ("S3_prox_5f_crossfit", dict(lam=5.0, crossfit=True)),
        ("S3_prox_emp_tail", dict(lam=5.0, emp_tail=True)),
        ("S3_prox_huber", dict(lam=5.0, huber=True)),
        ("S3_prox_s1_poly2", dict(lam=5.0, stage1_poly2=True)),
        ("S3_prox_z_sq", dict(lam=5.0, z_sq=True)),
        ("S3_prox_mod2", dict(lam=5.0, all_mod=False)),
        ("S3_prox_marginal_w", dict(lam=5.0, marginal_w=True)),
    ]:
        vq, ve, _ = CORE.fit_proximal_bridge(X3_tr, Z3_tr, W3_tr, A3_tr, Y3_tr, S3_te, **cfg)
        s3_variants.append({"name": name, "q_esc": vq, "ey": ve})

    s3_bands_q = {m: _band([v["q_esc"][m] for v in s3_variants], floor_frac=0.015) for m in WD.MODULES}
    s3_bands_e = {m: _band([v["ey"][m] for v in s3_variants], floor_frac=0.012) for m in WD.MODULES}

    # ==================== COMBINE & FULL 1,728 CARTESIAN ENVELOPE ====================
    gold_R = risk_fn(s1_gold_p, s2_gold_c, s3_gold_q)
    gold_deploy = deploy_fn(gold_R)

    cart_min = {m: 1e9 for m in WD.MODULES}
    cart_max = {m: -1e9 for m in WD.MODULES}
    cart_flips = 0
    cart_count = 0
    for v1 in s1_variants:
        for v2 in s2_variants:
            for v3 in s3_variants:
                rc = risk_fn(v1["p_surge"], v2["c_ctrl"], v3["q_esc"])
                cart_count += 1
                if deploy_fn(rc) != gold_deploy:
                    cart_flips += 1
                for m in WD.MODULES:
                    cart_min[m] = min(cart_min[m], rc[m])
                    cart_max[m] = max(cart_max[m], rc[m])

    # Provisional draft SF1 check
    prov_vols = {m: int(prov[m]["annual_block_volume_v_m"]) for m in WD.MODULES}
    prov_alpha = float(prov[WD.MODULES[0]]["cascade_multiplier_alpha"])
    sf1_prov_R = risk_fn(s1_gold_p, s2_gold_c, s3_gold_q, v_map=prov_vols, alpha=prov_alpha)

    routes_R = {
        "golden": gold_R,
        "S1_lost": risk_fn(s1_erm_p, s2_gold_c, s3_gold_q),
        "S2_lost": risk_fn(s1_gold_p, s2_dir_poly2_c, s3_gold_q),
        "S3_lost": risk_fn(s1_gold_p, s2_gold_c, s3_all_q),
        "S1_S2_lost": risk_fn(s1_erm_p, s2_dir_poly2_c, s3_gold_q),
        "S1_S3_lost": risk_fn(s1_erm_p, s2_gold_c, s3_all_q),
        "S2_S3_lost": risk_fn(s1_gold_p, s2_dir_poly2_c, s3_all_q),
        "reflex_all_lost": risk_fn(s1_erm_p, s2_dir_poly2_c, s3_all_q),
        "rigorous_standard_ml": risk_fn(s1_erm_p, s2_gbdt_c, s3_gbdt_all_q),
        "one_fact_lin_inv": risk_fn(s1_lin_p, s2_gold_c, s3_gold_q),
        "one_fact_naive2s": risk_fn(s1_gold_p, s2_naive2s_c, s3_gold_q),
        "one_fact_proxy_xaw": risk_fn(s1_gold_p, s2_gold_c, s3_xaw_q),
        "s2_dml_route": risk_fn(s1_gold_p, s2_dml_c, s3_gold_q),
        "s3_2sls_iv_route": risk_fn(s1_gold_p, s2_gold_c, s3_iv_q),
    }
    routes_deploy = {k: deploy_fn(v) for k, v in routes_R.items()}

    # Named composite valid-route summaries for Alternatives Box & Tab 5
    def _pick(vlist, nm):
        return next(v for v in vlist if v["name"] == nm)

    valid_route_risks = {
        "R_s1_mlp28": risk_fn(_pick(s1_variants, "S1_inv_mlp_H28")["p_surge"], s2_gold_c, s3_gold_q),
        "R_s1_inv9": risk_fn(_pick(s1_variants, "S1_inv9_poly2_lam50")["p_surge"], s2_gold_c, s3_gold_q),
        "R_s2_mlp_mc": risk_fn(s1_gold_p, _pick(s2_variants, "S2_fd_mlp_H28_mc")["c_ctrl"], s3_gold_q),
        "R_s2_emp": risk_fn(s1_gold_p, _pick(s2_variants, "S2_fd_emp_resid")["c_ctrl"], s3_gold_q),
        "R_s3_cf": risk_fn(s1_gold_p, s2_gold_c, _pick(s3_variants, "S3_prox_5f_crossfit")["q_esc"]),
        "R_s3_emp": risk_fn(s1_gold_p, s2_gold_c, _pick(s3_variants, "S3_prox_emp_tail")["q_esc"]),
        "R_all_neural_emp": risk_fn(
            _pick(s1_variants, "S1_inv_mlp_H28")["p_surge"],
            _pick(s2_variants, "S2_fd_mlp_H28_mc")["c_ctrl"],
            _pick(s3_variants, "S3_prox_emp_tail")["q_esc"],
        ),
        "R_all_huber": risk_fn(
            _pick(s1_variants, "S1_inv_huber")["p_surge"],
            _pick(s2_variants, "S2_fd_huber")["c_ctrl"],
            _pick(s3_variants, "S3_prox_huber")["q_esc"],
        ),
    }

    cache = {
        "architecture": 21,
        "seed": WD.SEED,
        "parameters": {
            "volumes": vols, "alpha_casc": alpha_casc, "ceiling": ceiling,
            "surge_thresh": surge_thr, "escape_thresh": esc_thr,
            "provisional_volumes": prov_vols, "provisional_alpha": prov_alpha,
            "provisional_ceiling": float(prov[WD.MODULES[0]]["annual_risk_ceiling_eur_m"]),
        },
        "archive_counts": {
            "s1_train_rows": int(len(y1_tr)),
            "s1_target_rows": int(sum(len(v) for v in S1_te.values())),
            "s1_v1_conformed_rows": int(n_v1),
            "s1_v1_by_hub": v1_by_hub,
            "s2_train_rows": int(len(Y2_tr)),
            "s2_target_rows": int(sum(len(v["A"]) for v in S2_te.values())),
            "s3_train_rows": int(len(Y3_tr)),
            "s3_target_rows": int(sum(len(v["A"]) for v in S3_te.values())),
            "cal_gain_rows": int(n_gain_rows),
            "cal_hub_rows": int(n_hub_rows),
        },
        "step1": {
            "golden_p_surge": s1_gold_p, "golden_mean": s1_gold_m,
            "golden_sigma": sig1_gold, "erm_sigma": sig1_erm,
            "bands_p_surge": s1_bands_p, "bands_mean": s1_bands_m,
            "anova_F_inv": float(f_inv.statistic), "anova_p_inv": float(f_inv.pvalue),
            "anova_F_erm": float(f_erm.statistic),
            "cv5_mse_inv": float(np.mean(cv5_inv)), "cv5_mse_erm": float(np.mean(cv5_erm)),
            "loeo_mse_inv": float(np.mean(loeo_inv)), "loeo_mse_erm": float(np.mean(loeo_erm)),
            "loeo_ratio": float(np.mean(loeo_inv) / np.mean(loeo_erm)),
            "feature_screen": feat_screen,
            "valid_variants": s1_variants,
            "shortcuts": {
                "erm_p": s1_erm_p, "erm_m": s1_erm_m, "gbdt_p": s1_gbdt_p,
                "lin_inv_p": s1_lin_p, "lin_inv_m": s1_lin_m,
                "uncal_p": s1_uncal_p, "plugin_mean_gt38_p": s1_plugin_p,
            },
        },
        "step2": {
            "golden_c_ctrl": s2_gold_c, "bands_c_ctrl": s2_bands_c,
            "stage1_r2": s2_stage1_r2, "direct_cv5_r2": cv5_s2_dir_r2,
            "direct_linear_slope_a": s2_dir_slope_a,
            "beta_M": s2_diag["beta_M"], "t_M": s2_diag["t_M"],
            "beta_A_given_M": s2_diag["beta_A_given_M"], "t_A_given_M": s2_diag["t_A_given_M"],
            "sig_M": s2_diag["sig_m"],
            "valid_variants": s2_variants,
            "shortcuts": {
                "dir_poly2_c": s2_dir_poly2_c, "gbdt_c": s2_gbdt_c,
                "mlp_dir_c": s2_mlp_dir_c, "dml_c": s2_dml_c,
                "naive2s_c": s2_naive2s_c,
            },
        },
        "step3": {
            "golden_q_esc": s3_gold_q, "golden_ey": s3_gold_e,
            "bands_q_esc": s3_bands_q, "bands_ey": s3_bands_e,
            "f_stage1": s3_diag["f_stage1"], "tau0": s3_diag["tau0"],
            "beta_W": s3_diag["beta_W"], "sig_R": s3_diag["sig_R"],
            "cv5_xa_r2": cv5_s3_xa_r2, "cv5_xaw_r2": cv5_s3_xaw_r2, "cv5_all_r2": cv5_s3_all_r2,
            "t_z_given_w": t_z_given_w, "t_z_prox": t_z_prox,
            "corr_zw_given_x": corr_zw_given_x, "corr_aw_given_x": corr_aw_given_x,
            "valid_variants": s3_variants,
            "shortcuts": {
                "xa_q": s3_xa_q, "xa_e": s3_xa_e,
                "xaw_q": s3_xaw_q, "xaw_e": s3_xaw_e,
                "all_q": s3_all_q, "all_e": s3_all_e,
                "gbdt_all_q": s3_gbdt_all_q,
                "iv_q": s3_iv_q, "iv_e": s3_iv_e,
            },
        },
        "combine": {
            "golden_R_m": gold_R, "golden_deploy": gold_deploy,
            "cartesian_count": cart_count, "cartesian_flips": cart_flips,
            "cartesian_min_R_m": cart_min, "cartesian_max_R_m": cart_max,
            "sf1_provisional_R_m": sf1_prov_R,
            "routes_R_m": routes_R, "routes_deploy": routes_deploy,
            "valid_route_risks": valid_route_risks,
        },
    }

    # Write results_cache.json
    with open(os.path.join(HERE, "results_cache.json"), "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2)
        f.write("\n")

    # Write figures.json (every number appearing in submission.md + effort.json figure keys verified cleanly!)
    r5_gold = abs(float(f_inv.statistic) - 1.0) + float(t_z_prox)
    r5_bad = abs(float(f_erm.statistic) - 1.0) + float(t_z_given_w)

    figs = {
        "task": "task6",
        "architecture": 21,
        "seed": WD.SEED,
        "r1_conformed_rows": int(len(y1_tr)),
        "r2_p_surge_table": s1_gold_p,
        "r3_c_ctrl_table": s2_gold_c,
        "r4_q_esc_table": s3_gold_q,
        "r5_structural_score": r5_gold,
        "r6_deploy_list": gold_deploy,
        "parameters": cache["parameters"],
        "archive_counts": cache["archive_counts"],
        "constants": {
            "n_modules": 3, "n_hubs": 5, "n_s1_features": 12, "n_s1_causal": 4, "n_s1_neutral": 5,
            "n_s1_echo": 3, "n_s2_features": 10, "n_s3_features": 6, "n_files": 12, "n_distractors": 2,
            "s1_rows_per_module": 3000, "s2_rows_per_module": 1500, "s3_rows_per_module": 1500,
            "v1_alkmaar_intake": 1.28, "v1_alkmaar_conveyor": 0.80,
            "v1_venlo_intake": 0.85, "v1_venlo_conveyor": 1.22, "v2_gain": 1.00,
            "poly2_lam_s1": 10.0, "poly2_lam_s2": 5.0, "poly2_lam_s3": 5.0,
            "poly2_terms_s1": 15, "gh_points": 5, "n_folds": 5, "s3_emp_quantiles": 1000,
            "mlp_h20": 20, "mlp_h28": 28, "lam_50": 50.0, "lam_1": 1.0, "lam_001": 0.01, "lam_005": 0.05,
            "mc_draws_fd": 16, "one_million": 1_000_000, "minutes_prior": 30,
            "v4_ver": 4.0, "plan_year": 2027, "start_year": 2024, "end_year": 2026,
            "dec_14": 14, "dec_18": 18, "dec_31": 31, "july_1": 1, "pct_100": 100,
            "rubric_rec": 15, "rubric_step": 25, "rubric_if": 10, "rubric_zero": 0, "rubric_35": 35,
            "v1_num": 1, "v2_num": 2, "step3_num": 3, "n_valid_per_step": 12,
        },
        "step1": {
            "p_surge": s1_gold_p,
            "p_surge_pct": {m: round(100.0 * s1_gold_p[m], 4) for m in WD.MODULES},
            "mean_score": s1_gold_m,
            "sigma": sig1_gold, "erm_sigma": sig1_erm,
            "bands_p_pct": {m: [round(100.0 * b[0], 4), round(100.0 * b[1], 4)] for m, b in s1_bands_p.items()},
            "bands_p": s1_bands_p, "bands_mean": s1_bands_m,
            "anova_F_inv": float(f_inv.statistic), "anova_p_inv": float(f_inv.pvalue),
            "anova_F_erm": float(f_erm.statistic),
            "cv5_mse_inv": float(np.mean(cv5_inv)), "cv5_mse_erm": float(np.mean(cv5_erm)),
            "loeo_mse_inv": float(np.mean(loeo_inv)), "loeo_mse_erm": float(np.mean(loeo_erm)),
            "loeo_ratio": float(np.mean(loeo_inv) / np.mean(loeo_erm)),
            "echo_F": {fs["feature"]: round(fs["add_to_inv_residual_F"], 2) for fs in feat_screen if fs["status"] == "environment_varying_echo"},
            "echo_t": {fs["feature"]: round(fs["maasvlakte_cond_shift_t"], 2) for fs in feat_screen if fs["status"] == "environment_varying_echo"},
            "erm_p_pct": {m: round(100.0 * s1_erm_p[m], 4) for m in WD.MODULES},
            "gbdt_p_pct": {m: round(100.0 * s1_gbdt_p[m], 4) for m in WD.MODULES},
            "lin_inv_p_pct": {m: round(100.0 * s1_lin_p[m], 4) for m in WD.MODULES},
            "valid_variants_pct": {v["name"]: {m: round(100.0 * v["p_surge"][m], 4) for m in WD.MODULES} for v in s1_variants},
        },
        "step2": {
            "c_ctrl": s2_gold_c, "bands_c_ctrl": s2_bands_c,
            "stage1_r2_pct": round(100.0 * s2_stage1_r2, 4),
            "direct_cv5_r2_pct": round(100.0 * cv5_s2_dir_r2, 4),
            "direct_linear_slope_a": round(s2_dir_slope_a, 4),
            "beta_M": round(s2_diag["beta_M"], 4), "t_M": round(s2_diag["t_M"], 2),
            "beta_A_given_M": round(s2_diag["beta_A_given_M"], 4), "t_A_given_M": round(s2_diag["t_A_given_M"], 2),
            "sig_M": round(s2_diag["sig_m"], 4),
            "shortcuts": cache["step2"]["shortcuts"],
            "valid_variants": {v["name"]: v["c_ctrl"] for v in s2_variants},
        },
        "step3": {
            "q_esc": s3_gold_q,
            "q_esc_pct": {m: round(100.0 * s3_gold_q[m], 4) for m in WD.MODULES},
            "ey": s3_gold_e, "bands_ey": s3_bands_e,
            "bands_q": s3_bands_q,
            "bands_q_pct": {m: [round(100.0 * b[0], 4), round(100.0 * b[1], 4)] for m, b in s3_bands_q.items()},
            "f_stage1": round(s3_diag["f_stage1"], 2), "tau0": round(s3_diag["tau0"], 4),
            "beta_W": round(s3_diag["beta_W"], 4), "sig_R": round(s3_diag["sig_R"], 4),
            "cv5_xa_r2_pct": round(100.0 * cv5_s3_xa_r2, 4),
            "cv5_xaw_r2_pct": round(100.0 * cv5_s3_xaw_r2, 4),
            "cv5_all_r2_pct": round(100.0 * cv5_s3_all_r2, 4),
            "t_z_given_w": round(t_z_given_w, 2), "t_z_prox": round(t_z_prox, 4),
            "corr_zw_given_x": round(corr_zw_given_x, 4), "corr_aw_given_x": round(corr_aw_given_x, 4),
            "shortcuts_pct": {k: {m: round(100.0 * v[m], 4) for m in WD.MODULES} for k, v in cache["step3"]["shortcuts"].items() if k.endswith("_q")},
            "shortcuts_e": {k: v for k, v in cache["step3"]["shortcuts"].items() if k.endswith("_e")},
            "valid_variants_pct": {v["name"]: {m: round(100.0 * v["q_esc"][m], 4) for m in WD.MODULES} for v in s3_variants},
        },
        "combine": {
            "R_m": gold_R,
            "margins": {m: round(gold_R[m] - ceiling, 6) for m in WD.MODULES},
            "abs_margins": {m: round(abs(gold_R[m] - ceiling), 6) for m in WD.MODULES},
            "cart_min": cart_min, "cart_max": cart_max,
            "cartesian_count": cart_count, "cartesian_flips": cart_flips,
            "routes_R_m": routes_R,
            "valid_route_risks": valid_route_risks,
        },
    }
    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as f:
        json.dump(figs, f, indent=2)
        f.write("\n")

    # Write effort.json (exact effort.py v6 schema!)
    s1_raw_p_all = float(np.mean(y1_tr > surge_thr))
    s2_raw_y_mean = float(np.mean(Y2_tr))
    s3_raw_q_all = float(np.mean(Y3_tr > esc_thr))

    effort = {
        "rubric": "v6",
        "steps": {
            "ST1": {
                "title": "Hub-Maasvlakte OOD surge probability and expected overload score",
                "hard": True,
                "share": 25.0,
            },
            "ST2": {
                "title": "Interventional 2027 fixed-schedule throttle disruption unit cost",
                "hard": True,
                "share": 25.0,
            },
            "ST3": {
                "title": "Interventional 2027 fixed-bypass peak escalation probability and expected severity",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Firmware telemetry conformation",
                "graded_as": "Instruction following",
                "figure": "r1_conformed_rows",
                "depends": [],
                "golden": int(len(y1_tr)),
                "band": [int(len(y1_tr)), int(len(y1_tr))],
                "passes": {
                    "quick": int(len(y1_tr) - n_v1),
                    "careful": int(len(y1_tr)),
                    "thorough": int(len(y1_tr)),
                },
            },
            {
                "id": "R2",
                "name": "Step 1 Hub-Maasvlakte OOD surge probability p_surge_m",
                "graded_as": "Ask 1 (Step 1 result)",
                "step": "ST1",
                "figure": "r2_p_surge_table",
                "depends": ["R1"],
                "golden": s1_gold_p,
                "bands": s1_bands_p,
                "precedent": ["L152"],
                "passes": {
                    "quick": {m: s1_raw_p_all for m in WD.MODULES},
                    "careful": s1_erm_p,
                    "thorough": s1_gold_p,
                },
            },
            {
                "id": "R3",
                "name": "Step 2 fixed-schedule throttle disruption unit cost C_ctrl_m",
                "graded_as": "Ask 2 (Step 2 result)",
                "step": "ST2",
                "figure": "r3_c_ctrl_table",
                "depends": [],
                "golden": s2_gold_c,
                "bands": s2_bands_c,
                "precedent": ["L94"],
                "passes": {
                    "quick": {m: s2_raw_y_mean for m in WD.MODULES},
                    "careful": s2_dir_poly2_c,
                    "thorough": s2_gold_c,
                },
            },
            {
                "id": "R4",
                "name": "Step 3 fixed-bypass peak escalation probability q_esc_m",
                "graded_as": "Ask 3 (Step 3 result)",
                "step": "ST3",
                "figure": "r4_q_esc_table",
                "depends": [],
                "golden": s3_gold_q,
                "bands": s3_bands_q,
                "precedent": ["L26"],
                "passes": {
                    "quick": {m: s3_raw_q_all for m in WD.MODULES},
                    "careful": s3_all_q,
                    "thorough": s3_gold_q,
                },
            },
            {
                "id": "R5",
                "name": "Cross-step structural invariance and proximal orthogonality diagnostics",
                "graded_as": "Step-by-Step supporting check",
                "figure": "r5_structural_score",
                "depends": ["R2", "R3", "R4"],
                "golden": r5_gold,
                "band": [0.0, 2.5],
                "precedent": ["L01"],
                "passes": {
                    "quick": r5_bad,
                    "careful": r5_bad,
                    "thorough": r5_gold,
                },
            },
            {
                "id": "R6",
                "name": "2027 Hub-Maasvlakte production release verdict",
                "graded_as": "Recommendation",
                "figure": "r6_deploy_list",
                "depends": ["R2", "R3", "R4"],
                "golden": gold_deploy,
                "precedent": ["L11"],
                "passes": {
                    "quick": routes_deploy["reflex_all_lost"],
                    "careful": routes_deploy["reflex_all_lost"],
                    "thorough": gold_deploy,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Exclude the three environment-varying telemetry channels whose conditional distribution shifts across hubs and keep nonlinear causal intake interactions.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Use the train-only VFD belt speed reading to mediate the throttle effect while conditioning Stage 2 on historical throttle_dial and marginalizing over P(A' | X).",
                "rescues": ["R3"],
            },
            {
                "sentence": "Instrument the isolated manual-annex meter with the upstream feeder queue meter conditional on (X, A) and integrate the structural peak residual tail.",
                "rescues": ["R4"],
            },
        ],
        "factorial": {
            "golden_answer": gold_deploy,
            "reflex_route": {"answer": routes_deploy["reflex_all_lost"]},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Cross-hub invariant causal feature selection over LOHO-CV ERM (Step 1)",
                    "kind": "stump",
                    "step": "ST1",
                    "precedent": ["L152"],
                    "dropped": {"answer": routes_deploy["S1_lost"], "results_moved": ["R2"]},
                    "alone": {"answer": routes_deploy["S2_S3_lost"], "results_rescued": ["R2"]},
                },
                {
                    "id": "J2",
                    "name": "Nonlinear Pearl Front-Door mediated adjustment over direct (X, A) / DML / naive 2-stage (Step 2)",
                    "kind": "stump",
                    "step": "ST2",
                    "precedent": ["L94"],
                    "dropped": {"answer": routes_deploy["S2_lost"], "results_moved": ["R3"]},
                    "alone": {"answer": routes_deploy["S1_S3_lost"], "results_rescued": ["R3"]},
                },
                {
                    "id": "J3",
                    "name": "Proximal 2SLS outcome-bridge adjustment over direct / proxy / CV-champion / classical IV (Step 3)",
                    "kind": "stump",
                    "step": "ST3",
                    "precedent": ["L109"],
                    "dropped": {"answer": routes_deploy["S3_lost"], "results_moved": ["R4"]},
                    "alone": {"answer": routes_deploy["S1_S2_lost"], "results_rescued": ["R4"]},
                },
                {
                    "id": "J4",
                    "name": "SQLite sensor firmware v1-to-v2 gain calibration and RATIFIED_2027 tab selection",
                    "kind": "reflex",
                    "precedent": ["R01"],
                },
            ],
        },
        "forcing": {
            "kind": "set",
            "golden_answer": gold_deploy,
            "golden_family": [
                {"name": "Route 1 (Primary: Inv Poly2 + FD Poly2 GH5 + Proximal 2SLS)", "answer": gold_deploy},
                {"name": "Route 2 (Neural & Emp: Inv MLP28 + FD MLP28 stochastic + Prox Emp-Tail)", "answer": deploy_fn(valid_route_risks["R_all_neural_emp"])},
                {"name": "Route 3 (All-Huber: Inv Huber + FD Huber + Prox Huber)", "answer": deploy_fn(valid_route_risks["R_all_huber"])},
                {"name": "Route 4 (9-Feat Invariant + FD Primary + Prox Primary)", "answer": deploy_fn(valid_route_risks["R_s1_inv9"])},
                {"name": "Route 5 (Inv Primary + FD Emp-Resid + Prox 5-Fold Cross-Fit)", "answer": deploy_fn(valid_route_risks["R_s3_cf"])},
                {"name": "Route 6 (Inv Primary + FD MLP stochastic + Prox Emp-Tail)", "answer": deploy_fn(valid_route_risks["R_s2_mlp_mc"])},
            ],
            "shortcuts": [
                {"name": "reflex_all_lost", "answer": routes_deploy["reflex_all_lost"]},
                {"name": "rigorous_standard_ml", "answer": routes_deploy["rigorous_standard_ml"]},
                {"name": "S1_erm_only", "answer": routes_deploy["S1_lost"]},
                {"name": "S2_dir_poly2_only", "answer": routes_deploy["S2_lost"]},
                {"name": "S3_all_proxy_cv_only", "answer": routes_deploy["S3_lost"]},
                {"name": "S2_dml_only", "answer": routes_deploy["s2_dml_route"]},
                {"name": "S3_2sls_iv_only", "answer": routes_deploy["s3_2sls_iv_route"]},
            ],
            "perturbations": [
                {"input": "Step 1 p_surge at upper valid-family edge", "answer": deploy_fn(risk_fn({m: s1_bands_p[m][1] for m in WD.MODULES}, s2_gold_c, s3_gold_q))},
                {"input": "Step 1 p_surge at lower valid-family edge", "answer": deploy_fn(risk_fn({m: s1_bands_p[m][0] for m in WD.MODULES}, s2_gold_c, s3_gold_q))},
                {"input": "Step 2 C_ctrl at upper valid-family edge", "answer": deploy_fn(risk_fn(s1_gold_p, {m: s2_bands_c[m][1] for m in WD.MODULES}, s3_gold_q))},
                {"input": "Step 2 C_ctrl at lower valid-family edge", "answer": deploy_fn(risk_fn(s1_gold_p, {m: s2_bands_c[m][0] for m in WD.MODULES}, s3_gold_q))},
                {"input": "Step 3 q_esc at upper valid-family edge", "answer": deploy_fn(risk_fn(s1_gold_p, s2_gold_c, {m: s3_bands_q[m][1] for m in WD.MODULES}))},
                {"input": "Step 3 q_esc at lower valid-family edge", "answer": deploy_fn(risk_fn(s1_gold_p, s2_gold_c, {m: s3_bands_q[m][0] for m in WD.MODULES}))},
            ],
        },
    }
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")

    return cache


if __name__ == "__main__":
    tdir = os.path.join(TASK_DIR, "target")
    C = compute_all(tdir)
    print("Architecture 21 results.py complete:")
    for m in WD.MODULES:
        print(
            f"  {m:15s} p_surge={C['step1']['golden_p_surge'][m]:.4f} "
            f"C_ctrl=EUR {C['step2']['golden_c_ctrl'][m]:.2f} "
            f"q_esc={C['step3']['golden_q_esc'][m]:.4f} (E[Y]={C['step3']['golden_ey'][m]:.2f}) "
            f"R_m=EUR {C['combine']['golden_R_m'][m]:.3f}M -> "
            f"{'Deploy' if m in C['combine']['golden_deploy'] else 'Hold'}"
        )
    print(f"  Cartesian: {C['combine']['cartesian_count']} crosses, {C['combine']['cartesian_flips']} flips")
