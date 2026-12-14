#!/usr/bin/env python3
"""task6/generator/results.py -- Architecture 22 analytical results engine.

Reads STRICTLY from task6/target/ (never imports generate_world), computes:
  - Step 1: Multi-environment cross-hub invariant OOD surge risk (L152/L154) + 12 valid variants + ERM/GBDT/Linear shortcuts
  - Step 2: Multi-environment latent-regime prior-shift dispatch cost + 12 valid variants + Pooled Poly2/GBDT/MLP/HubFE/IWERM/DR shortcuts
  - Step 3: Zero-correlation covariate-gated shared-volatility 5-to-12-lane tail copula + 12 valid variants + IndGauss/Ind1D/Logit/GBDT/MLP/HetGauss/UncondEM shortcuts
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
from scipy import special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as CORE  # noqa: E402
import world as WD   # noqa: E402


def read_parameters(target_dir):
    wb = openpyxl.load_workbook(os.path.join(target_dir, WD.FILES["params_xlsx"]), data_only=True)
    rat, prov = {}, {}
    for sheet, dst in (("RATIFIED_2027", rat), ("PROVISIONAL_OCT2026", prov)):
        ws = wb[sheet]
        hdr = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1))]
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is None:
                continue
            d = dict(zip(hdr, row))
            dst[d["release_module"]] = d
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
            te[row["release_module"]].append([float(row[c]) for c in WD.S1_FEATURE_COLS])
    te = {m: np.asarray(te[m], dtype=float) for m in WD.MODULES}
    return X_raw, X_cal, y_tr, E_tr, te, n_v1, v1_by_hub


def load_step2_from_target(target_dir):
    hub_to_idx = {h: i for i, h in enumerate(WD.HUBS)}
    X_tr, Y_tr, E_tr = [], [], []
    with open(os.path.join(target_dir, WD.FILES["s2_train_csv"]), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            X_tr.append([float(row[c]) for c in WD.S2_FEATURE_COLS])
            Y_tr.append(float(row["unit_cost_eur"]))
            E_tr.append(hub_to_idx[row["hub_id"]])
    X_tr = np.asarray(X_tr, dtype=float)
    Y_tr = np.asarray(Y_tr, dtype=float)
    E_tr = np.asarray(E_tr, dtype=int)

    te_X = {m: [] for m in WD.MODULES}
    with open(os.path.join(target_dir, WD.FILES["s2_target_csv"]), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            te_X[row["release_module"]].append([float(row[c]) for c in WD.S2_FEATURE_COLS])
    te = {m: {"X": np.asarray(te_X[m], dtype=float)} for m in WD.MODULES}
    return X_tr, Y_tr, E_tr, te


def load_step3_from_target(target_dir):
    hub_to_idx = {h: i for i, h in enumerate(WD.HUBS)}
    win_order = []
    win_map = {}
    with open(os.path.join(target_dir, WD.FILES["s3_train_tsv"]), encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            wid = row["window_id"]
            if wid not in win_map:
                win_order.append(wid)
                win_map[wid] = {
                    "hub": hub_to_idx[row["hub_id"]],
                    "w": [float(row["k01"]), float(row["k02"])],
                    "lanes": [],
                }
            win_map[wid]["lanes"].append((
                int(row["lane_id"]),
                [float(row[c]) for c in WD.S3_FEATURE_COLS],
                float(row["lane_deviation_pts"]),
            ))
    n_win = len(win_order)
    W_tr = np.empty((n_win, 2), dtype=float)
    X_tr = np.empty((n_win, WD.K_HIST, 4), dtype=float)
    Y_tr = np.empty((n_win, WD.K_HIST), dtype=float)
    E_tr = np.empty(n_win, dtype=int)
    for t, wid in enumerate(win_order):
        rec = win_map[wid]
        lanes = sorted(rec["lanes"], key=lambda z: z[0])
        W_tr[t] = rec["w"]
        E_tr[t] = rec["hub"]
        for k, (_, xf, yf) in enumerate(lanes):
            X_tr[t, k] = xf
            Y_tr[t, k] = yf

    with open(os.path.join(target_dir, WD.FILES["s3_target_json"]), encoding="utf-8") as f:
        doc = json.load(f)
    te_W = {m: [] for m in WD.MODULES}
    te_X = {m: [] for m in WD.MODULES}
    for wrec in doc["windows"]:
        m = wrec["release_module"]
        k01, k02 = float(wrec["k01"]), float(wrec["k02"])
        lanes = sorted(wrec["lanes"], key=lambda z: int(z["lane_id"]))
        te_W[m].append([k01, k02])
        te_X[m].append([[k01, k02, float(ln["k03"]), float(ln["k04"])] for ln in lanes])
    te = {
        m: {"W": np.asarray(te_W[m], dtype=float), "X": np.asarray(te_X[m], dtype=float)}
        for m in WD.MODULES
    }
    return W_tr, X_tr, Y_tr, E_tr, te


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
    dev_thr = float(rat[WD.MODULES[0]]["lane_deviation_threshold_pts"])
    k_targ = int(rat[WD.MODULES[0]]["parallel_lanes_target"])
    k_min = int(rat[WD.MODULES[0]]["min_simultaneous_breach_lanes"])

    def risk_fn(p_m, c_m, q_m, v_map=vols, alpha=alpha_casc):
        return {m: (v_map[m] / 1_000_000.0) * p_m[m] * c_m[m] * (1.0 + alpha * q_m[m]) for m in WD.MODULES}

    def deploy_fn(r_map, ceil=ceiling):
        return [m for m in WD.MODULES if r_map[m] < ceil]

    # ==================== STEP 1: Multi-Environment Invariant OOD Shift ====================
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

    Phi_y = np.column_stack([np.ones(len(y1_tr)), y1_tr, y1_tr ** 2])
    X1_te_all = np.vstack([S1_te[m] for m in WD.MODULES])
    Phi1_te_core = CORE.poly2_feats(S1_te["Core-Sorting"][:, :4])
    feat_screen = []
    for j, ch in enumerate(WD.S1_FEATURE_COLS):
        f_marg = float(stats.f_oneway(*[X1_tr[E1_tr == e, j] for e in range(5)]).statistic)
        r_cond = X1_tr[:, j] - Phi_y @ CORE.fit_ridge(Phi_y, X1_tr[:, j], 1.0)
        f_cond = float(stats.f_oneway(*[r_cond[E1_tr == e] for e in range(5)]).statistic)
        if j < 4:
            f_add, t_mvk, status = float(f_inv.statistic), 0.0, "invariant_causal"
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

    # ==================== STEP 2: Multi-Hub Latent-Regime Prior Shift ====================
    X2_tr, Y2_tr, E2_tr, S2_te = load_step2_from_target(target_dir)
    s2_gold_c, s2_diag = CORE.fit_latent_regime_em(X2_tr, Y2_tr, E2_tr, S2_te, lam=10.0)

    # Step 2 Adversaries & Diagnostics (purely from target/ archives!)
    Phi2_tr = CORE.poly2_feats(X2_tr)
    w2_p2 = CORE.fit_ridge(Phi2_tr, Y2_tr, 10.0)
    res2_p2 = Y2_tr - Phi2_tr @ w2_p2
    f2_pooled = float(stats.f_oneway(*[res2_p2[E2_tr == e] for e in range(5)]).statistic)
    s2_poly2_c = {m: float(np.mean(CORE.poly2_feats(S2_te[m]["X"]) @ w2_p2)) for m in WD.MODULES}
    cv5_s2_r2 = CORE.kfold_cv_r2(Phi2_tr, Y2_tr, lambda Xf, yf: (lambda Xv, w=CORE.fit_ridge(Xf, yf, 10.0): Xv @ w))

    # 1D marginal check Cold-Chain vs Train + Y skew/kurtosis
    Xc2 = S2_te["Cold-Chain"]["X"]
    s2_1d_max_mean_diff = float(np.max(np.abs(Xc2.mean(axis=0) - X2_tr.mean(axis=0))))
    s2_1d_max_std_diff = float(np.max(np.abs(Xc2.std(axis=0) - X2_tr.std(axis=0))))
    s2_y_skew = float(stats.skew(Y2_tr))
    s2_y_kurt = float(stats.kurtosis(Y2_tr))

    # Hub-level summary table (mean Y, fitted pi_e, avg pair corr, pooled bias)
    s2_hub_summary = []
    for e, hub in enumerate(WD.HUBS):
        ix = (E2_tr == e)
        Xe = X2_tr[ix]
        c_pair = float(np.mean([np.corrcoef(Xe[:, 2 * k], Xe[:, 2 * k + 1])[0, 1] for k in range(3)]))
        s2_hub_summary.append({
            "hub_id": hub,
            "n_rows": int(np.sum(ix)),
            "mean_unit_cost_eur": float(np.mean(Y2_tr[ix])),
            "avg_pair_corr": c_pair,
            "fitted_pi_regime1": float(s2_diag["pis_hub"][e]),
            "pooled_poly2_mean_bias": float(np.mean((Phi2_tr[ix] @ w2_p2) - Y2_tr[ix])),
        })

    # LOHO Hub-Mean RMSE: Pooled Poly2 vs Multi-Hub Latent-Regime EM (observable historical back-test!)
    loho_p2_errs, loho_em_errs = [], []
    for e in range(5):
        tr, va = (E2_tr != e), (E2_tr == e)
        pr_p2 = Phi2_tr[va] @ CORE.fit_ridge(Phi2_tr[tr], Y2_tr[tr], 10.0)
        loho_p2_errs.append(float(np.mean(pr_p2) - np.mean(Y2_tr[va])))
        # Map remaining 4 hubs cleanly to 0..3 for EM
        rem_map = {old_e: idx_e for idx_e, old_e in enumerate([k for k in range(5) if k != e])}
        E_sub = np.array([rem_map[int(x)] for x in E2_tr[tr]], dtype=int)
        # Fit 4-hub EM cleanly
        n_s, p_s = X2_tr[tr].shape
        Phi_s = Phi2_tr[tr]
        r0_s = Y2_tr[tr] - Phi_s @ CORE.fit_ridge(Phi_s, Y2_tr[tr], 10.0)
        resp_s = np.clip(special.expit(r0_s / max(float(np.std(r0_s)), 1e-6)), 0.05, 0.95)
        for _ in range(50):
            pis_s = np.clip([float(np.mean(resp_s[E_sub == ee])) for ee in range(4)], 0.01, 0.99)
            w0s, w1s = 1.0 - resp_s, resp_s
            n0s, n1s = float(np.sum(w0s)), float(np.sum(w1s))
            m0s = np.sum(w0s[:, None] * X2_tr[tr], 0) / n0s
            m1s = np.sum(w1s[:, None] * X2_tr[tr], 0) / n1s
            C0s = ((X2_tr[tr] - m0s).T * w0s) @ (X2_tr[tr] - m0s) / n0s + 1e-4 * np.eye(p_s)
            C1s = ((X2_tr[tr] - m1s).T * w1s) @ (X2_tr[tr] - m1s) / n1s + 1e-4 * np.eye(p_s)
            b0s = CORE.fit_ridge(Phi_s, Y2_tr[tr], 10.0, w=w0s)
            b1s = CORE.fit_ridge(Phi_s, Y2_tr[tr], 10.0, w=w1s)
            r0s, r1s = Y2_tr[tr] - Phi_s @ b0s, Y2_tr[tr] - Phi_s @ b1s
            s0s = math.sqrt(float(np.sum(w0s * r0s ** 2)) / n0s)
            s1s = math.sqrt(float(np.sum(w1s * r1s ** 2)) / n1s)
            pi_r = pis_s[E_sub]
            l0s = np.log(1.0 - pi_r) + stats.multivariate_normal.logpdf(X2_tr[tr], m0s, C0s) + stats.norm.logpdf(r0s, 0.0, s0s)
            l1s = np.log(pi_r) + stats.multivariate_normal.logpdf(X2_tr[tr], m1s, C1s) + stats.norm.logpdf(r1s, 0.0, s1s)
            resp_s = special.expit(np.clip(l1s - l0s, -30.0, 30.0))
        l0v = stats.multivariate_normal.logpdf(X2_tr[va], m0s, C0s)
        l1v = stats.multivariate_normal.logpdf(X2_tr[va], m1s, C1s)
        piv = 0.5
        for _ in range(70):
            gv = special.expit(np.clip(math.log(piv / (1.0 - piv)) + l1v - l0v, -30.0, 30.0))
            piv = float(np.clip(np.mean(gv), 0.001, 0.999))
        gv = special.expit(np.clip(math.log(piv / (1.0 - piv)) + l1v - l0v, -30.0, 30.0))
        pr_em = (1.0 - gv) * (Phi2_tr[va] @ b0s) + gv * (Phi2_tr[va] @ b1s)
        loho_em_errs.append(float(np.mean(pr_em) - np.mean(Y2_tr[va])))
    s2_loho_p2_rmse = float(math.sqrt(np.mean(np.square(loho_p2_errs))))
    s2_loho_em_rmse = float(math.sqrt(np.mean(np.square(loho_em_errs))))

    # Remaining Step 2 Adversaries (GBDT, MLP, Hub-FE Avg, Empirical Covariate-Shift IWERM & DR-AIPW)
    gbdt2 = CORE.fit_gbdt_regressor(X2_tr, Y2_tr, n_trees=45, lr=0.14, max_depth=3)
    s2_gbdt_c = {m: float(np.mean(gbdt2(S2_te[m]["X"]))) for m in WD.MODULES}
    mlp2 = CORE.fit_tanh_mlp(X2_tr, Y2_tr, hidden=32, l2=1e-4, seed=WD.SEED + 21, maxiter=140)
    s2_mlp_c = {m: float(np.mean(mlp2(S2_te[m]["X"]))) for m in WD.MODULES}
    s2_hubfe_c = {m: 0.0 for m in WD.MODULES}
    for e in range(5):
        we2 = CORE.fit_ridge(Phi2_tr[E2_tr == e], Y2_tr[E2_tr == e], 10.0)
        for m in WD.MODULES:
            s2_hubfe_c[m] += 0.2 * float(np.mean(CORE.poly2_feats(S2_te[m]["X"]) @ we2))

    # Empirical Covariate-Shift IWERM & DR-AIPW using fitted X-mixture density ratio (target/train)
    pi2_bar = float(np.mean(s2_diag["pis_hub"]))
    lp0_tr = stats.multivariate_normal.logpdf(X2_tr, s2_diag["mx0"], s2_diag["C0"])
    lp1_tr = stats.multivariate_normal.logpdf(X2_tr, s2_diag["mx1"], s2_diag["C1"])
    log_ptr = np.logaddexp(lp0_tr + math.log(1.0 - pi2_bar), lp1_tr + math.log(pi2_bar))
    pred_tr_p2 = Phi2_tr @ w2_p2
    s2_iwerm_c, s2_dr_c = {}, {}
    for m in WD.MODULES:
        pm = s2_diag["pi_mods"][m]
        log_pte = np.logaddexp(lp0_tr + math.log(1.0 - pm), lp1_tr + math.log(pm))
        w_cs = np.exp(np.clip(log_pte - log_ptr, -20.0, 10.0))
        w_cs /= np.mean(w_cs)
        w_iw = CORE.fit_ridge(Phi2_tr, Y2_tr, 10.0, w=w_cs)
        s2_iwerm_c[m] = float(np.mean(CORE.poly2_feats(S2_te[m]["X"]) @ w_iw))
        s2_dr_c[m] = s2_poly2_c[m] + float(np.mean(w_cs * (Y2_tr - pred_tr_p2)))

    # Step 2 Valid Variants (12)
    s2_variants = []
    for name, cfg in [
        ("S2_em_poly2_lam1", dict(lam=1.0)),
        ("S2_em_poly2_lam5", dict(lam=5.0)),
        ("S2_em_poly2_lam10", dict(lam=10.0)),
        ("S2_em_poly2_lam30", dict(lam=30.0)),
        ("S2_em_tied_sig", dict(lam=10.0, tie_sig=True)),
        ("S2_em_linear_exp", dict(lam=10.0, poly_expert=False)),
        ("S2_em_huber_exp", dict(lam=10.0, huber=True)),
        ("S2_em_cov_bbse", dict(lam=10.0, target_mode="cov_bbse")),
        ("S2_em_prior_mean", dict(lam=10.0, target_mode="prior_mean")),
        ("S2_em_lam2_tied", dict(lam=2.0, tie_sig=True)),
        ("S2_em_covreg_1e3", dict(lam=10.0, cov_reg=1e-3)),
    ]:
        vc, _ = CORE.fit_latent_regime_em(X2_tr, Y2_tr, E2_tr, S2_te, **cfg)
        s2_variants.append({"name": name, "c_ctrl": vc})
    vc_xgmm = CORE.fit_unsupervised_xgmm_moment(X2_tr, Y2_tr, E2_tr, S2_te)
    s2_variants.append({"name": "S2_unsup_xgmm_moment", "c_ctrl": vc_xgmm})
    s2_bands_c = {m: _band([v["c_ctrl"][m] for v in s2_variants], floor_frac=0.015) for m in WD.MODULES}

    # ==================== STEP 3: Zero-Correlation Shared-Volatility Tail Copula ====================
    W3_tr, X3_tr, Y3_tr, E3_tr, S3_te = load_step3_from_target(target_dir)
    s3_gold_q, s3_gold_eb, s3_diag = CORE.fit_gated_scale_em(
        W3_tr, X3_tr, Y3_tr, S3_te, M=2, gate_poly2=True, lam_mu=5.0, lam_gate=2.0, seed=WD.SEED
    )

    res3_tr = s3_diag["res_tr"]
    mu3_tr_h = s3_diag["mu_tr"]
    ss3_tr = np.sum(res3_tr ** 2, axis=1)
    sig3_marg = float(np.std(res3_tr))
    res3_sorted = np.sort(res3_tr.ravel())

    # Cross-lane diagnostics across all C(5,2)=10 lane pairs
    p_corrs, s_corrs, abs_corrs, sq_corrs = [], [], [], []
    for i in range(WD.K_HIST):
        for j in range(i + 1, WD.K_HIST):
            p_corrs.append(float(np.corrcoef(res3_tr[:, i], res3_tr[:, j])[0, 1]))
            s_corrs.append(float(stats.spearmanr(res3_tr[:, i], res3_tr[:, j]).statistic))
            abs_corrs.append(float(np.corrcoef(np.abs(res3_tr[:, i]), np.abs(res3_tr[:, j]))[0, 1]))
            sq_corrs.append(float(np.corrcoef(res3_tr[:, i] ** 2, res3_tr[:, j] ** 2)[0, 1]))
    r3_pearson = float(np.mean(p_corrs))
    r3_spearman = float(np.mean(s_corrs))
    r3_abs = float(np.mean(abs_corrs))
    r3_sq = float(np.mean(sq_corrs))
    win_means = res3_tr.mean(axis=1)
    msb = WD.K_HIST * float(np.var(win_means, ddof=1))
    msw = float(np.mean(np.var(res3_tr, axis=1, ddof=1)))
    r3_icc = (msb - msw) / (msb + (WD.K_HIST - 1) * msw)

    # Historical 5-lane joint exceedance & NLL comparisons
    const_5 = 0.5 * WD.K_HIST * math.log(2.0 * math.pi)
    nll3_indg = float(np.sum(const_5 + WD.K_HIST * math.log(sig3_marg) + ss3_tr / (2.0 * sig3_marg ** 2)))
    obs3_ge3 = float(np.mean(np.sum(np.abs(Y3_tr) > dev_thr, axis=1) >= 3))
    obs3_ge4 = float(np.mean(np.sum(np.abs(Y3_tr) > dev_thr, axis=1) >= 4))
    ig3_ge4 = float(np.mean(CORE.poiss_bin_ge(CORE.norm_twosided_sf(dev_thr, mu3_tr_h, sig3_marg), 4)))
    p1d_tr = (1.0 - np.searchsorted(res3_sorted, dev_thr - mu3_tr_h) / len(res3_sorted)) + (
        np.searchsorted(res3_sorted, -dev_thr - mu3_tr_h) / len(res3_sorted)
    )
    i1d3_ge4 = float(np.mean(CORE.poiss_bin_ge(p1d_tr, 4)))

    # Step 3 Adversaries
    X3_flat = X3_tr.reshape(-1, 4)
    Y3_flat = Y3_tr.reshape(-1)
    Phi3_flat = CORE.poly2_feats(X3_flat)
    w3_mu = CORE.fit_ridge(Phi3_flat, Y3_flat, 5.0)
    y3_bin = (np.abs(Y3_flat) > dev_thr).astype(float)
    w3_bin = CORE.fit_logit(Phi3_flat, y3_bin, lam=2.0)
    p_bin_tr = special.expit(np.clip(Phi3_flat @ w3_bin, -25.0, 25.0)).reshape(len(W3_tr), WD.K_HIST)
    bin3_ge4 = float(np.mean(CORE.poiss_bin_ge(p_bin_tr, 4)))
    gbdt3_bin = CORE.fit_gbdt_regressor(X3_flat[::2], y3_bin[::2], n_trees=40, lr=0.14, max_depth=3)
    mlp3_bin = CORE.fit_tanh_mlp_cls(X3_flat[::2], y3_bin[::2], hidden=20, l2=1e-3, seed=WD.SEED + 33, maxiter=120)
    w3_var = CORE.fit_ridge(CORE.poly2_feats(W3_tr), np.mean(res3_tr ** 2, axis=1), lam=5.0)
    sgh_tr = np.sqrt(np.maximum(CORE.poly2_feats(W3_tr) @ w3_var, 4.0))[:, None]
    het3_ge4 = float(np.mean(CORE.poiss_bin_ge(CORE.norm_twosided_sf(dev_thr, mu3_tr_h, sgh_tr), 4)))

    # Unconditional 2-Regime Scale EM (ignores W)
    sgs_u = np.array([2.5, 42.0])
    pis_u = np.array([0.75, 0.25])
    for _ in range(80):
        lpu = -WD.K_HIST * np.log(sgs_u)[None, :] - ss3_tr[:, None] / (2.0 * (sgs_u ** 2)[None, :]) + np.log(pis_u)[None, :]
        ru = np.exp(lpu - lpu.max(axis=1, keepdims=True))
        ru /= ru.sum(axis=1, keepdims=True)
        pis_u = np.clip(ru.mean(axis=0), 0.01, 0.99)
        sgs_u = np.sqrt(np.sum(ru * ss3_tr[:, None], axis=0) / np.maximum(WD.K_HIST * ru.sum(axis=0), 1e-9))

    s3_indg_q, s3_ind1d_q, s3_logit_q, s3_gbdt_q, s3_mlp_q, s3_hetg_q, s3_uncond_q = {}, {}, {}, {}, {}, {}, {}
    for m in WD.MODULES:
        Wm, Xm = S3_te[m]["W"], S3_te[m]["X"]
        n_tw, kt, _ = Xm.shape
        Xm_f = Xm.reshape(-1, 4)
        muh = (CORE.poly2_feats(Xm_f) @ w3_mu).reshape(n_tw, kt)
        s3_indg_q[m] = float(np.mean(CORE.poiss_bin_ge(CORE.norm_twosided_sf(dev_thr, muh, sig3_marg), k_min)))
        p1 = (1.0 - np.searchsorted(res3_sorted, dev_thr - muh) / len(res3_sorted)) + (
            np.searchsorted(res3_sorted, -dev_thr - muh) / len(res3_sorted)
        )
        s3_ind1d_q[m] = float(np.mean(CORE.poiss_bin_ge(p1, k_min)))
        plg = special.expit(np.clip(CORE.poly2_feats(Xm_f) @ w3_bin, -25.0, 25.0)).reshape(n_tw, kt)
        s3_logit_q[m] = float(np.mean(CORE.poiss_bin_ge(plg, k_min)))
        pgb = np.clip(gbdt3_bin(Xm_f), 1e-5, 1.0 - 1e-5).reshape(n_tw, kt)
        s3_gbdt_q[m] = float(np.mean(CORE.poiss_bin_ge(pgb, k_min)))
        pml = np.clip(mlp3_bin(Xm_f), 1e-5, 1.0 - 1e-5).reshape(n_tw, kt)
        s3_mlp_q[m] = float(np.mean(CORE.poiss_bin_ge(pml, k_min)))
        sgh = np.sqrt(np.maximum(CORE.poly2_feats(Wm) @ w3_var, 4.0))[:, None]
        s3_hetg_q[m] = float(np.mean(CORE.poiss_bin_ge(CORE.norm_twosided_sf(dev_thr, muh, sgh), k_min)))
        s3_uncond_q[m] = float(np.mean(sum(pis_u[j] * CORE.poiss_bin_ge(CORE.norm_twosided_sf(dev_thr, muh, sgs_u[j]), k_min) for j in range(2))))

    # Step 3 Valid Variants (12)
    s3_variants = []
    for name, cfg in [
        ("S3_em2_poly2_lam0.5", dict(M=2, gate_poly2=True, lam_gate=0.5)),
        ("S3_em2_poly2_lam2", dict(M=2, gate_poly2=True, lam_gate=2.0)),
        ("S3_em2_poly2_lam10", dict(M=2, gate_poly2=True, lam_gate=10.0)),
        ("S3_em2_poly2_lam30", dict(M=2, gate_poly2=True, lam_gate=30.0)),
        ("S3_em2_lin_gate", dict(M=2, gate_poly2=False, lam_gate=2.0)),
        ("S3_em3_poly2", dict(M=3, gate_poly2=True, lam_gate=2.0)),
        ("S3_em4_poly2", dict(M=4, gate_poly2=True, lam_gate=2.0)),
        ("S3_em2_lin_mean", dict(M=2, gate_poly2=True, mean_mode="linear")),
        ("S3_em2_huber_mean", dict(M=2, gate_poly2=True, mean_mode="huber")),
        ("S3_em2_emp_within", dict(M=2, gate_poly2=True, emp_within=True)),
    ]:
        vq, veb, _ = CORE.fit_gated_scale_em(W3_tr, X3_tr, Y3_tr, S3_te, seed=WD.SEED, **cfg)
        s3_variants.append({"name": name, "q_esc": vq, "e_breach": veb})
    for name, cmode in (("S3_2stage_rms_logit", "logit"), ("S3_2stage_rms_mlp", "mlp")):
        vq, veb = CORE.fit_twostage_rms_copula(W3_tr, X3_tr, Y3_tr, S3_te, cls_mode=cmode, seed=WD.SEED)
        s3_variants.append({"name": name, "q_esc": vq, "e_breach": veb})
    s3_bands_q = {m: _band([v["q_esc"][m] for v in s3_variants], floor_frac=0.015) for m in WD.MODULES}

    # ==================== COMPOSITE RISK & CARTESIAN VALID ENVELOPE ====================
    gold_R = risk_fn(s1_gold_p, s2_gold_c, s3_gold_q)
    gold_deploy = deploy_fn(gold_R)

    cart_min = {m: float("inf") for m in WD.MODULES}
    cart_max = {m: float("-inf") for m in WD.MODULES}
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

    # Named valid route composites for Alternative Answers / Paths
    v1_map = {v["name"]: v for v in s1_variants}
    v2_map = {v["name"]: v for v in s2_variants}
    v3_map = {v["name"]: v for v in s3_variants}
    valid_route_risks = {
        "R_s1_mlp28": risk_fn(v1_map["S1_inv_mlp_H28"]["p_surge"], s2_gold_c, s3_gold_q),
        "R_s1_inv9": risk_fn(v1_map["S1_inv9_poly2_lam50"]["p_surge"], s2_gold_c, s3_gold_q),
        "R_s2_cov_bbse": risk_fn(s1_gold_p, v2_map["S2_em_cov_bbse"]["c_ctrl"], s3_gold_q),
        "R_s2_xgmm": risk_fn(s1_gold_p, v2_map["S2_unsup_xgmm_moment"]["c_ctrl"], s3_gold_q),
        "R_s3_em4": risk_fn(s1_gold_p, s2_gold_c, v3_map["S3_em4_poly2"]["q_esc"]),
        "R_s3_2stage_mlp": risk_fn(s1_gold_p, s2_gold_c, v3_map["S3_2stage_rms_mlp"]["q_esc"]),
        "R_all_huber": risk_fn(v1_map["S1_inv_huber"]["p_surge"], v2_map["S2_em_huber_exp"]["c_ctrl"], v3_map["S3_em2_huber_mean"]["q_esc"]),
        "R_all_alt_family": risk_fn(v1_map["S1_inv_mlp_H28"]["p_surge"], v2_map["S2_unsup_xgmm_moment"]["c_ctrl"], v3_map["S3_2stage_rms_mlp"]["q_esc"]),
    }

    # Named shortcut & lattice routes
    routes_R = {
        "S1_lost": risk_fn(s1_erm_p, s2_gold_c, s3_gold_q),
        "S2_lost": risk_fn(s1_gold_p, s2_poly2_c, s3_gold_q),
        "S3_lost": risk_fn(s1_gold_p, s2_gold_c, s3_logit_q),
        "S1_S2_lost": risk_fn(s1_erm_p, s2_poly2_c, s3_gold_q),
        "S1_S3_lost": risk_fn(s1_erm_p, s2_gold_c, s3_logit_q),
        "S2_S3_lost": risk_fn(s1_gold_p, s2_poly2_c, s3_logit_q),
        "reflex_all_lost": risk_fn(s1_erm_p, s2_poly2_c, s3_logit_q),
        "rigorous_standard_ml": risk_fn(s1_gbdt_p, s2_gbdt_c, s3_gbdt_q),
        "one_fact_lin_inv": risk_fn(s1_lin_p, s2_gold_c, s3_gold_q),
        "one_fact_iwerm": risk_fn(s1_gold_p, s2_iwerm_c, s3_gold_q),
        "one_fact_uncond_em": risk_fn(s1_gold_p, s2_gold_c, s3_uncond_q),
        "s2_dr_route": risk_fn(s1_gold_p, s2_dr_c, s3_gold_q),
        "s2_hubfe_route": risk_fn(s1_gold_p, s2_hubfe_c, s3_gold_q),
        "s3_indg_route": risk_fn(s1_gold_p, s2_gold_c, s3_indg_q),
        "s3_ind1d_route": risk_fn(s1_gold_p, s2_gold_c, s3_ind1d_q),
        "s3_hetg_route": risk_fn(s1_gold_p, s2_gold_c, s3_hetg_q),
    }
    routes_deploy = {k: deploy_fn(v) for k, v in routes_R.items()}

    # SF1 provisional parameters check
    prov_vols = {m: int(prov[m]["annual_block_volume_v_m"]) for m in WD.MODULES}
    prov_alpha = float(prov[WD.MODULES[0]]["cascade_multiplier_alpha"])
    sf1_prov_R = risk_fn(s1_gold_p, s2_gold_c, s3_gold_q, v_map=prov_vols, alpha=prov_alpha)

    cache = {
        "architecture": 22,
        "seed": WD.SEED,
        "parameters": {
            "volumes": vols,
            "alpha_casc": alpha_casc,
            "ceiling": ceiling,
            "surge_thresh": surge_thr,
            "dev_thresh": dev_thr,
            "k_hist": WD.K_HIST,
            "k_targ": k_targ,
            "k_min": k_min,
            "provisional_volumes": prov_vols,
            "provisional_alpha_casc": prov_alpha,
            "provisional_ceiling": float(prov[WD.MODULES[0]]["annual_risk_ceiling_eur_m"]),
        },
        "archive_counts": {
            "s1_train_rows": int(len(y1_tr)),
            "s1_target_rows": int(sum(len(S1_te[m]) for m in WD.MODULES)),
            "s1_v1_conformed_rows": int(n_v1),
            "s1_v1_by_hub": v1_by_hub,
            "cal_gain_rows": int(n_gain_rows),
            "cal_hub_rows": int(n_hub_rows),
            "s2_train_rows": int(len(Y2_tr)),
            "s2_target_rows": int(sum(len(S2_te[m]["X"]) for m in WD.MODULES)),
            "s3_train_windows": int(len(W3_tr)),
            "s3_train_lane_rows": int(len(W3_tr) * WD.K_HIST),
            "s3_target_windows": int(sum(len(S3_te[m]["W"]) for m in WD.MODULES)),
            "s3_target_lane_evals": int(sum(len(S3_te[m]["W"]) * k_targ for m in WD.MODULES)),
        },
        "step1": {
            "golden_p_surge": s1_gold_p,
            "golden_mean": s1_gold_m,
            "golden_sigma": sig1_gold,
            "erm_sigma": sig1_erm,
            "bands_p_surge": s1_bands_p,
            "bands_mean": s1_bands_m,
            "anova_F_inv": float(f_inv.statistic),
            "anova_p_inv": float(f_inv.pvalue),
            "anova_F_erm": float(f_erm.statistic),
            "cv5_mse_erm": float(np.mean(cv5_erm)),
            "cv5_mse_inv": float(np.mean(cv5_inv)),
            "loeo_mse_erm": float(np.mean(loeo_erm)),
            "loeo_mse_inv": float(np.mean(loeo_inv)),
            "loeo_ratio": float(np.mean(loeo_inv) / np.mean(loeo_erm)),
            "feature_screen": feat_screen,
            "shortcuts": {
                "erm_p": s1_erm_p, "erm_mean": s1_erm_m,
                "gbdt_p": s1_gbdt_p, "linear_inv_p": s1_lin_p, "linear_inv_mean": s1_lin_m,
                "uncal_p": s1_uncal_p, "plugin_mean_gt38_p": s1_plugin_p,
            },
            "valid_variants": s1_variants,
        },
        "step2": {
            "golden_c_ctrl": s2_gold_c,
            "bands_c_ctrl": s2_bands_c,
            "pooled_cv5_r2": cv5_s2_r2,
            "anova_F_pooled": f2_pooled,
            "anova_F_mix": s2_diag["f_mix"],
            "anova_p_mix": s2_diag["p_mix"],
            "loho_hub_rmse_pooled": s2_loho_p2_rmse,
            "loho_hub_rmse_mix": s2_loho_em_rmse,
            "fitted_pis_hub": s2_diag["pis_hub"],
            "fitted_pi_mods": s2_diag["pi_mods"],
            "regime0_mean_eur": s2_diag["mean_y0"],
            "regime1_mean_eur": s2_diag["mean_y1"],
            "regime0_sigma": s2_diag["sig0"],
            "regime1_sigma": s2_diag["sig1"],
            "max_1d_mean_diff_cold": s2_1d_max_mean_diff,
            "max_1d_std_diff_cold": s2_1d_max_std_diff,
            "y_skew": s2_y_skew,
            "y_kurt": s2_y_kurt,
            "hub_summary": s2_hub_summary,
            "shortcuts": {
                "pooled_poly2_c": s2_poly2_c,
                "gbdt_c": s2_gbdt_c,
                "mlp_c": s2_mlp_c,
                "hubfe_c": s2_hubfe_c,
                "iwerm_c": s2_iwerm_c,
                "dr_c": s2_dr_c,
            },
            "valid_variants": s2_variants,
        },
        "step3": {
            "golden_q_esc": s3_gold_q,
            "golden_e_breach": s3_gold_eb,
            "bands_q_esc": s3_bands_q,
            "fitted_scales": s3_diag["sgs"],
            "nll_gated_em2": s3_diag["nll"],
            "nll_ind_gauss": nll3_indg,
            "corr_pearson": r3_pearson,
            "corr_spearman": r3_spearman,
            "lmm_icc": r3_icc,
            "corr_abs": r3_abs,
            "corr_sq": r3_sq,
            "hist5_obs_ge3": obs3_ge3,
            "hist5_obs_ge4": obs3_ge4,
            "hist5_gold_ge4": s3_diag["hist_ge4"],
            "hist5_indg_ge4": ig3_ge4,
            "hist5_ind1d_ge4": i1d3_ge4,
            "hist5_logit_ge4": bin3_ge4,
            "hist5_hetg_ge4": het3_ge4,
            "shortcuts": {
                "indg_q": s3_indg_q,
                "ind1d_q": s3_ind1d_q,
                "logit_q": s3_logit_q,
                "gbdt_q": s3_gbdt_q,
                "mlp_q": s3_mlp_q,
                "hetg_q": s3_hetg_q,
                "uncond_em_q": s3_uncond_q,
            },
            "valid_variants": s3_variants,
        },
        "combine": {
            "golden_R_m": gold_R,
            "golden_deploy": gold_deploy,
            "cartesian_count": cart_count,
            "cartesian_flips": cart_flips,
            "cartesian_min_R_m": cart_min,
            "cartesian_max_R_m": cart_max,
            "valid_route_risks": valid_route_risks,
            "routes_R_m": routes_R,
            "routes_deploy": routes_deploy,
            "sf1_provisional_R_m": sf1_prov_R,
        },
    }
    return cache


def write_effort_and_figures(cache):
    s1, s2, s3, comb = cache["step1"], cache["step2"], cache["step3"], cache["combine"]
    params = cache["parameters"]
    counts = cache["archive_counts"]
    vols = params["volumes"]
    alpha_casc = params["alpha_casc"]
    ceiling = params["ceiling"]

    def risk_fn(p_m, c_m, q_m):
        return {m: (vols[m] / 1_000_000.0) * p_m[m] * c_m[m] * (1.0 + alpha_casc * q_m[m]) for m in WD.MODULES}

    def deploy_fn(r_map):
        return [m for m in WD.MODULES if r_map[m] < ceiling]

    gold_deploy = comb["golden_deploy"]
    routes_deploy = comb["routes_deploy"]
    valid_route_risks = comb["valid_route_risks"]

    r5_gold = round(
        abs(s1["anova_F_inv"] - 1.0)
        + abs(s2["anova_F_mix"] - 1.0)
        + 100.0 * abs(s3["hist5_obs_ge4"] - s3["hist5_gold_ge4"]),
        4,
    )
    r5_bad = round(
        abs(s1["anova_F_erm"] - 1.0)
        + abs(s2["anova_F_pooled"] - 1.0)
        + 100.0 * abs(s3["hist5_obs_ge4"] - s3["hist5_ind1d_ge4"]),
        4,
    )

    s1_raw_p = 0.25
    s2_raw_c = float(np.mean([h["mean_unit_cost_eur"] for h in s2["hub_summary"]]))
    s3_raw_q = float(s3["hist5_obs_ge4"])

    effort = {
        "rubric": "v6",
        "steps": {
            "ST1": {
                "title": "Hub-Maasvlakte OOD surge probability and expected overload score",
                "hard": True,
                "share": 25.0,
            },
            "ST2": {
                "title": "Multi-environment latent-regime prior-shift dispatch unit cost",
                "hard": True,
                "share": 25.0,
            },
            "ST3": {
                "title": "Covariate-gated shared-volatility 12-lane peak escalation probability",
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
                "golden": int(counts["s1_train_rows"]),
                "band": [int(counts["s1_train_rows"]), int(counts["s1_train_rows"])],
                "passes": {
                    "quick": int(counts["s1_train_rows"] - counts["s1_v1_conformed_rows"]),
                    "careful": int(counts["s1_train_rows"]),
                    "thorough": int(counts["s1_train_rows"]),
                },
            },
            {
                "id": "R2",
                "name": "Step 1 Hub-Maasvlakte OOD surge probability p_surge_m",
                "graded_as": "Ask 1 (Step 1 result)",
                "step": "ST1",
                "figure": "r2_p_surge_table",
                "depends": ["R1"],
                "golden": s1["golden_p_surge"],
                "bands": s1["bands_p_surge"],
                "precedent": ["L152"],
                "passes": {
                    "quick": {m: s1_raw_p for m in WD.MODULES},
                    "careful": s1["shortcuts"]["erm_p"],
                    "thorough": s1["golden_p_surge"],
                },
            },
            {
                "id": "R3",
                "name": "Step 2 multi-hub latent-regime prior-shift dispatch unit cost C_ctrl_m",
                "graded_as": "Ask 2 (Step 2 result)",
                "step": "ST2",
                "figure": "r3_c_ctrl_table",
                "depends": [],
                "golden": s2["golden_c_ctrl"],
                "bands": s2["bands_c_ctrl"],
                "precedent": ["L94"],
                "passes": {
                    "quick": {m: s2_raw_c for m in WD.MODULES},
                    "careful": s2["shortcuts"]["pooled_poly2_c"],
                    "thorough": s2["golden_c_ctrl"],
                },
            },
            {
                "id": "R4",
                "name": "Step 3 covariate-gated shared-volatility 12-lane peak escalation q_esc_m",
                "graded_as": "Ask 3 (Step 3 result)",
                "step": "ST3",
                "figure": "r4_q_esc_table",
                "depends": [],
                "golden": s3["golden_q_esc"],
                "bands": s3["bands_q_esc"],
                "precedent": ["L26"],
                "passes": {
                    "quick": {m: s3_raw_q for m in WD.MODULES},
                    "careful": s3["shortcuts"]["logit_q"],
                    "thorough": s3["golden_q_esc"],
                },
            },
            {
                "id": "R5",
                "name": "Cross-step historical archive invariance, hub-mixture ANOVA, and 5-lane joint calibration diagnostics",
                "graded_as": "Step-by-Step supporting check",
                "figure": "r5_structural_score",
                "depends": ["R2", "R3", "R4"],
                "golden": r5_gold,
                "band": [0.0, 3.0],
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
                "sentence": "Fit a multi-hub two-regime latent mixture model with invariant regime covariances and regression surfaces, then adapt each target module's latent prior via 1D concave MLE.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Fit a covariate-gated window-level shared-volatility scale mixture on historical 5-lane residual sums of squares and scale to 12 parallel lanes via exact Poisson-Binomial co-exceedance.",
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
                    "name": "Multi-hub latent-regime prior-shift adaptation over pooled ML / IWERM / DR (Step 2)",
                    "kind": "stump",
                    "step": "ST2",
                    "precedent": ["L94"],
                    "dropped": {"answer": routes_deploy["S2_lost"], "results_moved": ["R3"]},
                    "alone": {"answer": routes_deploy["S1_S3_lost"], "results_rescued": ["R3"]},
                },
                {
                    "id": "J3",
                    "name": "Covariate-gated shared-volatility 5-to-12-lane tail copula over independent / unconditional models (Step 3)",
                    "kind": "stump",
                    "step": "ST3",
                    "precedent": ["L26"],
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
                {"name": "Route 1 (Primary: Inv Poly2 + Multi-Hub Latent EM + Gated Scale EM)", "answer": gold_deploy},
                {"name": "Route 2 (All-Alt Family: Inv MLP28 + Unsup X-GMM Moment + 2-Stage MLP)", "answer": deploy_fn(valid_route_risks["R_all_alt_family"])},
                {"name": "Route 3 (All-Huber: Inv Huber + Huber Latent EM + Huber Scale EM)", "answer": deploy_fn(valid_route_risks["R_all_huber"])},
                {"name": "Route 4 (9-Feat Invariant + Latent EM + Gated Scale EM)", "answer": deploy_fn(valid_route_risks["R_s1_inv9"])},
                {"name": "Route 5 (Inv Primary + Cov-Proj BBSE + M=4 Scale EM)", "answer": deploy_fn(valid_route_risks["R_s2_cov_bbse"])},
                {"name": "Route 6 (Inv Primary + Unsup X-GMM + 2-Stage RMS MLP)", "answer": deploy_fn(valid_route_risks["R_s3_2stage_mlp"])},
            ],
            "shortcuts": [
                {"name": "reflex_all_lost", "answer": routes_deploy["reflex_all_lost"]},
                {"name": "rigorous_standard_ml", "answer": routes_deploy["rigorous_standard_ml"]},
                {"name": "S1_erm_only", "answer": routes_deploy["S1_lost"]},
                {"name": "S2_pooled_only", "answer": routes_deploy["S2_lost"]},
                {"name": "S3_logit_pb_only", "answer": routes_deploy["S3_lost"]},
                {"name": "S2_iwerm_only", "answer": routes_deploy["one_fact_iwerm"]},
                {"name": "S3_hetg_only", "answer": routes_deploy["s3_hetg_route"]},
                {"name": "S3_uncond_em_only", "answer": routes_deploy["one_fact_uncond_em"]},
            ],
            "perturbations": [
                {"input": "Step 1 p_surge at upper valid-family edge", "answer": deploy_fn(risk_fn({m: s1["bands_p_surge"][m][1] for m in WD.MODULES}, s2["golden_c_ctrl"], s3["golden_q_esc"]))},
                {"input": "Step 1 p_surge at lower valid-family edge", "answer": deploy_fn(risk_fn({m: s1["bands_p_surge"][m][0] for m in WD.MODULES}, s2["golden_c_ctrl"], s3["golden_q_esc"]))},
                {"input": "Step 2 C_ctrl at upper valid-family edge", "answer": deploy_fn(risk_fn(s1["golden_p_surge"], {m: s2["bands_c_ctrl"][m][1] for m in WD.MODULES}, s3["golden_q_esc"]))},
                {"input": "Step 2 C_ctrl at lower valid-family edge", "answer": deploy_fn(risk_fn(s1["golden_p_surge"], {m: s2["bands_c_ctrl"][m][0] for m in WD.MODULES}, s3["golden_q_esc"]))},
                {"input": "Step 3 q_esc at upper valid-family edge", "answer": deploy_fn(risk_fn(s1["golden_p_surge"], s2["golden_c_ctrl"], {m: s3["bands_q_esc"][m][1] for m in WD.MODULES}))},
                {"input": "Step 3 q_esc at lower valid-family edge", "answer": deploy_fn(risk_fn(s1["golden_p_surge"], s2["golden_c_ctrl"], {m: s3["bands_q_esc"][m][0] for m in WD.MODULES}))},
            ],
        },
    }
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")

    # figures.json -- EVERY key figure, percentage, band, variant, and constant cited in submission.md!
    figs = {
        "task": "task6",
        "architecture": 22,
        "seed": WD.SEED,
        "r1_conformed_rows": int(counts["s1_train_rows"]),
        "r2_p_surge_table": s1["golden_p_surge"],
        "r3_c_ctrl_table": s2["golden_c_ctrl"],
        "r4_q_esc_table": s3["golden_q_esc"],
        "r5_structural_score": r5_gold,
        "r6_deploy_list": gold_deploy,
        "parameters": params,
        "archive_counts": counts,
        "constants": {
            "n_modules": 3, "n_hubs": 5, "n_s1_features": 12, "n_s1_causal": 4, "n_s1_neutral": 5,
            "n_s1_echo": 3, "n_s2_features": 8, "n_s3_features": 4, "n_files": 12, "n_distractors": 2,
            "s1_rows_per_module": 3000, "s2_rows_per_module": 2000, "s3_windows_per_module": 1500,
            "v1_alkmaar_intake": 1.28, "v1_alkmaar_conveyor": 0.80,
            "v1_venlo_intake": 0.85, "v1_venlo_conveyor": 1.22, "v2_gain": 1.00,
            "lam_10": 10.0, "lam_5": 5.0, "lam_2": 2.0, "lam_50": 50.0, "lam_1": 1.0,
            "cov_reg": 1e-4, "em_iters_s2": 75, "em_iters_s3": 55, "poly2_terms_s1": 15,
            "n_folds": 5, "mlp_h28": 28, "m4_regimes": 4, "one_million": 1_000_000,
            "v4_ver": 4.0, "plan_year": 2027, "start_year": 2024, "end_year": 2026,
            "dec_14": 14, "dec_18": 18, "dec_31": 31, "pct_100": 100, "n_pairs_5lane": 10,
            "k_hist": 5, "k_targ": 12, "k_min": 6, "k_hist_check": 4,
            "v1_num": 1, "v2_num": 2, "step3_num": 3, "n_valid_per_step": 12,
        },
        "step1": {
            "p_surge": s1["golden_p_surge"],
            "p_surge_pct": {m: round(100.0 * s1["golden_p_surge"][m], 4) for m in WD.MODULES},
            "mean_score": s1["golden_mean"],
            "sigma": s1["golden_sigma"],
            "erm_sigma": s1["erm_sigma"],
            "bands_p": s1["bands_p_surge"],
            "bands_p_pct": {m: [round(100.0 * b[0], 4), round(100.0 * b[1], 4)] for m, b in s1["bands_p_surge"].items()},
            "bands_mean": s1["bands_mean"],
            "anova_F_inv": s1["anova_F_inv"], "anova_p_inv": s1["anova_p_inv"],
            "anova_F_erm": s1["anova_F_erm"],
            "cv5_mse_inv": s1["cv5_mse_inv"], "cv5_mse_erm": s1["cv5_mse_erm"],
            "loeo_mse_inv": s1["loeo_mse_inv"], "loeo_mse_erm": s1["loeo_mse_erm"],
            "loeo_ratio": s1["loeo_ratio"],
            "echo_F": {fs["feature"]: round(fs["add_to_inv_residual_F"], 2) for fs in s1["feature_screen"] if fs["status"] == "environment_varying_echo"},
            "echo_t": {fs["feature"]: round(fs["maasvlakte_cond_shift_t"], 2) for fs in s1["feature_screen"] if fs["status"] == "environment_varying_echo"},
            "erm_p_pct": {m: round(100.0 * s1["shortcuts"]["erm_p"][m], 4) for m in WD.MODULES},
            "valid_variants_pct": {v["name"]: {m: round(100.0 * v["p_surge"][m], 4) for m in WD.MODULES} for v in s1["valid_variants"]},
        },
        "step2": {
            "c_ctrl": s2["golden_c_ctrl"],
            "bands_c_ctrl": s2["bands_c_ctrl"],
            "pooled_cv5_r2_pct": round(100.0 * s2["pooled_cv5_r2"], 4),
            "anova_F_pooled": s2["anova_F_pooled"],
            "anova_F_mix": s2["anova_F_mix"], "anova_p_mix": s2["anova_p_mix"],
            "loho_hub_rmse_pooled": s2["loho_hub_rmse_pooled"],
            "loho_hub_rmse_mix": s2["loho_hub_rmse_mix"],
            "fitted_pis_hub_pct": [round(100.0 * x, 4) for x in s2["fitted_pis_hub"]],
            "fitted_pi_mods_pct": {m: round(100.0 * v, 4) for m, v in s2["fitted_pi_mods"].items()},
            "regime0_mean_eur": s2["regime0_mean_eur"], "regime1_mean_eur": s2["regime1_mean_eur"],
            "max_1d_mean_diff_cold": s2["max_1d_mean_diff_cold"],
            "max_1d_std_diff_cold": s2["max_1d_std_diff_cold"],
            "y_skew": s2["y_skew"], "y_kurt": s2["y_kurt"],
            "shortcuts": s2["shortcuts"],
            "valid_variants": {v["name"]: v["c_ctrl"] for v in s2["valid_variants"]},
        },
        "step3": {
            "q_esc": s3["golden_q_esc"],
            "q_esc_pct": {m: round(100.0 * s3["golden_q_esc"][m], 4) for m in WD.MODULES},
            "e_breach": s3["golden_e_breach"],
            "bands_q": s3["bands_q_esc"],
            "bands_q_pct": {m: [round(100.0 * b[0], 4), round(100.0 * b[1], 4)] for m, b in s3["bands_q_esc"].items()},
            "fitted_scales": s3["fitted_scales"],
            "nll_gain": round(s3["nll_ind_gauss"] - s3["nll_gated_em2"], 2),
            "corr_pearson": s3["corr_pearson"], "corr_spearman": s3["corr_spearman"],
            "lmm_icc": s3["lmm_icc"], "corr_abs": s3["corr_abs"], "corr_sq": s3["corr_sq"],
            "hist5_obs_ge4_pct": round(100.0 * s3["hist5_obs_ge4"], 4),
            "hist5_gold_ge4_pct": round(100.0 * s3["hist5_gold_ge4"], 4),
            "hist5_ind1d_ge4_pct": round(100.0 * s3["hist5_ind1d_ge4"], 4),
            "hist5_hetg_ge4_pct": round(100.0 * s3["hist5_hetg_ge4"], 4),
            "shortcuts_pct": {k: {m: round(100.0 * v, 4) for m, v in d.items()} for k, d in s3["shortcuts"].items()},
            "valid_variants_pct": {v["name"]: {m: round(100.0 * v["q_esc"][m], 4) for m in WD.MODULES} for v in s3["valid_variants"]},
        },
        "combine": {
            "R_m": comb["golden_R_m"],
            "margins": {m: round(comb["golden_R_m"][m] - ceiling, 6) for m in WD.MODULES},
            "abs_margins": {m: round(abs(comb["golden_R_m"][m] - ceiling), 6) for m in WD.MODULES},
            "cart_min": comb["cartesian_min_R_m"], "cart_max": comb["cartesian_max_R_m"],
            "cartesian_count": comb["cartesian_count"], "cartesian_flips": comb["cartesian_flips"],
            "routes_R_m": comb["routes_R_m"],
            "valid_route_risks": valid_route_risks,
        },
    }
    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(figs, f, indent=2)
        f.write("\n")


def main():
    target_dir = os.path.join(TASK_DIR, "target")
    cache = compute_all(target_dir)
    with open(os.path.join(HERE, "results_cache.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(cache, f, indent=2)
        f.write("\n")
    write_effort_and_figures(cache)

    c = cache["combine"]
    print("results.py (Arch 22) COMPLETE:")
    for m in WD.MODULES:
        p = cache["step1"]["golden_p_surge"][m]
        cc = cache["step2"]["golden_c_ctrl"][m]
        q = cache["step3"]["golden_q_esc"][m]
        r = c["golden_R_m"][m]
        call = "Deploy" if m in c["golden_deploy"] else "Hold"
        print(f"  {m:16s} p={p:.4f} C=EUR {cc:.2f} q={q:.4f} R=EUR {r:.3f}M -> {call}")
    print(f"  Cartesian envelope: {c['cartesian_count']} crosses, {c['cartesian_flips']} flips")


if __name__ == "__main__":
    main()
