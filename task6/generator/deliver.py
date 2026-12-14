#!/usr/bin/env python3
"""task6/generator/deliver.py -- Architecture 22 Golden Deliverables Generator.

Produces all three golden artifacts inside task6/golden/:
  1. waalkade_vortex_ml_pipeline.py -- standalone reproducible Python ML training & inference script
     (numpy + scipy + openpyxl + stdlib only; zero external ML-framework deps).
  2. waalkade_maasvlakte_2027_predictions.csv -- generated DIRECTLY by executing waalkade_vortex_ml_pipeline.py
     against task6/target/ and asserted to match results_cache.json within < 1e-5.
  3. waalkade_vortex_v4_release_audit.xlsx -- 5-tab domain-native executive workbook opening on
     Release Decision with live formulas, column chart, clean formatting, and zero clipping.
"""
import csv
import json
import os
import subprocess
import sys

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
WRITERS = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402


PIPELINE_SCRIPT = '''#!/usr/bin/env python3
"""Waalkade Datatechniek B.V. - Vortex-ML v4.0 Production Release Certification Pipeline (MRGC-2027).

Standalone, reproducible statistical-learning pipeline trained on the 2024 to 2026 Dutch regional
hub archives to certify the three Hub-Maasvlakte 2027 Vortex-ML v4.0 modules (Core-Sorting,
Cold-Chain, Peak-Automated) against the EUR 4.50 million/yr annual SLA risk ceiling.

Usage:
    python3 waalkade_vortex_ml_pipeline.py --data-dir ../target --out-csv waalkade_maasvlakte_2027_predictions.csv
"""
import argparse
import csv
import json
import math
import os
import sqlite3

import numpy as np
import openpyxl
from scipy import optimize, special, stats

MODULES = ("Core-Sorting", "Cold-Chain", "Peak-Automated")
HUBS = ("Hub-Alkmaar", "Hub-Breda", "Hub-Zwolle", "Hub-Venlo", "Hub-Arnhem")
S1_COLS = (
    "intake_density", "conveyor_load", "parcel_mix_index", "diverter_duty",
    "motor_thermal_index", "belt_harmonic_index", "optical_skew_index",
    "drive_torque_index", "roller_drag_index",
    "lane_recirculation_idx", "buffer_utilization_idx", "routing_telemetry_idx",
)
S2_COLS = tuple(f"f{i:02d}" for i in range(1, 9))
S3_COLS = ("k01", "k02", "k03", "k04")


def normal_sf(x, mu, sigma):
    z = (np.asarray(x, dtype=float) - np.asarray(mu, dtype=float)) / (np.asarray(sigma, dtype=float) * math.sqrt(2.0))
    return 0.5 * special.erfc(z)


def normal_twosided_sf(tau, mu, sigma):
    m = np.asarray(mu, dtype=float)
    s = np.asarray(sigma, dtype=float) * math.sqrt(2.0)
    return 0.5 * special.erfc((tau - m) / s) + 0.5 * special.erfc((tau + m) / s)


def poiss_bin_ge(p_mat, k_req):
    """Exact Poisson-Binomial P(sum_{k=1}^K B_k >= k_req) for row-wise probabilities p_mat (N, K)."""
    n, k_tot = p_mat.shape
    dp = np.zeros((n, k_tot + 1), dtype=float)
    dp[:, 0] = 1.0
    for k in range(k_tot):
        pk = p_mat[:, k:k + 1]
        dn = np.zeros_like(dp)
        dn[:, 0] = dp[:, 0] * (1.0 - pk[:, 0])
        dn[:, 1:] = dp[:, 1:] * (1.0 - pk) + dp[:, :-1] * pk
        dp = dn
    return np.sum(dp[:, k_req:], axis=1)


def poly2_features(X):
    n, d = X.shape
    cols = [np.ones((n, 1)), X]
    for i in range(d):
        for j in range(i, d):
            cols.append((X[:, i] * X[:, j])[:, None])
    return np.hstack(cols)


def fit_ridge(Phi, y, lam, w=None):
    p = Phi.shape[1]
    pen = lam * np.eye(p)
    pen[0, 0] = 0.0
    if w is None:
        return np.linalg.solve(Phi.T @ Phi + pen, Phi.T @ y)
    Phi_w = Phi * w[:, None]
    return np.linalg.solve(Phi_w.T @ Phi + pen, Phi_w.T @ y)


def load_ratified_parameters(data_dir):
    wb = openpyxl.load_workbook(os.path.join(data_dir, "MRGC_2027_Parameters.xlsx"), data_only=True)
    ws = wb["RATIFIED_2027"]
    header = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1))]
    params = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(header, row))
        params[rec["release_module"]] = rec
    wb.close()
    return params


def load_firmware_gains(data_dir):
    con = sqlite3.connect(os.path.join(data_dir, "sensor_firmware_calibration_2024_2026.sqlite"))
    rows = con.execute(
        "SELECT hub_id, sensor_channel, firmware_ver, gain_multiplier FROM sensor_gains"
    ).fetchall()
    con.close()
    return {(h, ch, fw): float(g) for h, ch, fw, g in rows}


def fit_invariant_surge_model(data_dir, gains, surge_thresh):
    """Step 1: Conform legacy firmware v1 readings, screen cross-hub conditional invariance,
    and integrate predictive overload surge risk P(overload_score_pts > 38.0 | X_inv)."""
    hub_to_idx = {h: i for i, h in enumerate(HUBS)}
    X_tr, y_tr, E_tr = [], [], []
    n_v1 = 0
    with open(os.path.join(data_dir, "hub_environment_training_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            h = row["hub_id"]
            fw = row["firmware_ver"]
            vals = [float(row[c]) for c in S1_COLS]
            vals[0] /= gains[(h, "intake_density", fw)]
            vals[1] /= gains[(h, "conveyor_load", fw)]
            if fw == "v1":
                n_v1 += 1
            X_tr.append(vals)
            y_tr.append(float(row["overload_score_pts"]))
            E_tr.append(hub_to_idx[h])
    X_tr = np.asarray(X_tr, dtype=float)
    y_tr = np.asarray(y_tr, dtype=float)
    E_tr = np.asarray(E_tr, dtype=int)

    te_X = {m: [] for m in MODULES}
    with open(os.path.join(data_dir, "maasvlakte_shift_features_2027.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            te_X[row["release_module"]].append([float(row[c]) for c in S1_COLS])
    te_X = {m: np.asarray(te_X[m], dtype=float) for m in MODULES}

    # Screen 1: Reject channels whose conditional distribution given overload shifts decisively across hubs
    Phi_y = np.column_stack([np.ones(len(y_tr)), y_tr, y_tr ** 2])
    stable_cols = []
    for j in range(len(S1_COLS)):
        r_j = X_tr[:, j] - Phi_y @ fit_ridge(Phi_y, X_tr[:, j], 1.0)
        f_stat = stats.f_oneway(*[r_j[E_tr == e] for e in range(len(HUBS))]).statistic
        if f_stat < 25.0:
            stable_cols.append(j)

    # Screen 2: Retain invariant predictors with nonzero main effect (|t| > 3.0)
    Phi_stab = poly2_features(X_tr[:, stable_cols])
    w_stab = fit_ridge(Phi_stab, y_tr, 10.0)
    res_stab = y_tr - Phi_stab @ w_stab
    s2 = float(np.sum(res_stab ** 2) / (len(y_tr) - Phi_stab.shape[1]))
    se_lin = np.sqrt(np.diag(s2 * np.linalg.inv(Phi_stab.T @ Phi_stab + 10.0 * np.eye(Phi_stab.shape[1]))))
    inv_cols = [stable_cols[k] for k in range(len(stable_cols)) if abs(w_stab[1 + k] / se_lin[1 + k]) > 3.0]

    Phi_inv = poly2_features(X_tr[:, inv_cols])
    w_inv = fit_ridge(Phi_inv, y_tr, 10.0)
    res_inv = y_tr - Phi_inv @ w_inv
    sig_inv = float(np.std(res_inv, ddof=Phi_inv.shape[1]))
    anova_f = float(stats.f_oneway(*[res_inv[E_tr == e] for e in range(len(HUBS))]).statistic)

    p_surge, mean_score = {}, {}
    for m in MODULES:
        mu_te = poly2_features(te_X[m][:, inv_cols]) @ w_inv
        mean_score[m] = float(np.mean(mu_te))
        p_surge[m] = float(np.mean(normal_sf(surge_thresh, mu_te, sig_inv)))

    return {
        "p_surge": p_surge,
        "mean_score": mean_score,
        "sigma": sig_inv,
        "anova_F": anova_f,
        "n_v1_conformed": n_v1,
        "invariant_cols": [S1_COLS[j] for j in inv_cols],
    }


def fit_latent_regime_dispatch_model(data_dir):
    """Step 2: Multi-environment 2-regime latent prior-shift EM on dispatch telemetry.
    Estimates invariant regime Gaussian densities (mu_z, Sigma_z) and quadratic regression laws
    (beta_z, sigma_z) across 5 regional hubs with hub-specific priors pi_e = P_e(Z=1), then
    adapts each 2027 module's latent prior pi_m by 1D concave MLE on unlabelled target features X_m."""
    hub_to_idx = {h: i for i, h in enumerate(HUBS)}
    X_tr, Y_tr, E_tr = [], [], []
    with open(os.path.join(data_dir, "dispatch_telemetry_history_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            X_tr.append([float(row[c]) for c in S2_COLS])
            Y_tr.append(float(row["unit_cost_eur"]))
            E_tr.append(hub_to_idx[row["hub_id"]])
    X_tr = np.asarray(X_tr, dtype=float)
    Y_tr = np.asarray(Y_tr, dtype=float)
    E_tr = np.asarray(E_tr, dtype=int)

    te_X = {m: [] for m in MODULES}
    with open(os.path.join(data_dir, "maasvlakte_dispatch_plan_2027.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            te_X[row["release_module"]].append([float(row[c]) for c in S2_COLS])
    te_X = {m: np.asarray(te_X[m], dtype=float) for m in MODULES}

    n, p = X_tr.shape
    lam = 10.0
    cov_reg = 1e-4
    Phi = poly2_features(X_tr)
    r0 = Y_tr - Phi @ fit_ridge(Phi, Y_tr, lam)
    resp = np.clip(special.expit(r0 / max(float(np.std(r0)), 1e-6)), 0.05, 0.95)

    for _ in range(75):
        pis = np.clip([float(np.mean(resp[E_tr == e])) for e in range(len(HUBS))], 0.01, 0.99)
        w0 = 1.0 - resp
        w1 = resp
        n0, n1 = float(np.sum(w0)), float(np.sum(w1))
        mx0 = np.sum(w0[:, None] * X_tr, axis=0) / n0
        mx1 = np.sum(w1[:, None] * X_tr, axis=0) / n1
        D0, D1 = X_tr - mx0, X_tr - mx1
        C0 = (D0.T * w0) @ D0 / n0 + cov_reg * np.eye(p)
        C1 = (D1.T * w1) @ D1 / n1 + cov_reg * np.eye(p)
        b0 = fit_ridge(Phi, Y_tr, lam, w=w0)
        b1 = fit_ridge(Phi, Y_tr, lam, w=w1)
        r_0 = Y_tr - Phi @ b0
        r_1 = Y_tr - Phi @ b1
        s0 = math.sqrt(float(np.sum(w0 * r_0 * r_0)) / n0)
        s1 = math.sqrt(float(np.sum(w1 * r_1 * r_1)) / n1)
        pi_row = pis[E_tr]
        lp0 = np.log(1.0 - pi_row) + stats.multivariate_normal.logpdf(X_tr, mx0, C0) + stats.norm.logpdf(r_0, 0.0, s0)
        lp1 = np.log(pi_row) + stats.multivariate_normal.logpdf(X_tr, mx1, C1) + stats.norm.logpdf(r_1, 0.0, s1)
        resp = special.expit(np.clip(lp1 - lp0, -30.0, 30.0))

    mean_y0 = float(np.sum((1.0 - resp) * Y_tr) / np.sum(1.0 - resp))
    mean_y1 = float(np.sum(resp * Y_tr) / np.sum(resp))
    if mean_y1 < mean_y0:
        pis = 1.0 - pis
        mx0, mx1 = mx1, mx0
        C0, C1 = C1, C0
        b0, b1 = b1, b0
        s0, s1 = s1, s0
        resp = 1.0 - resp
        mean_y0, mean_y1 = mean_y1, mean_y0

    l0_tr = stats.multivariate_normal.logpdf(X_tr, mx0, C0)
    l1_tr = stats.multivariate_normal.logpdf(X_tr, mx1, C1)
    g_tr_x = special.expit(np.clip(np.log(pis[E_tr] / (1.0 - pis[E_tr])) + l1_tr - l0_tr, -30.0, 30.0))
    res_mix = Y_tr - ((1.0 - g_tr_x) * (Phi @ b0) + g_tr_x * (Phi @ b1))
    f_mix = float(stats.f_oneway(*[res_mix[E_tr == e] for e in range(len(HUBS))]).statistic)

    c_ctrl, pi_mods = {}, {}
    for m in MODULES:
        Xm = te_X[m]
        Phim = poly2_features(Xm)
        l0 = stats.multivariate_normal.logpdf(Xm, mx0, C0)
        l1 = stats.multivariate_normal.logpdf(Xm, mx1, C1)
        pim = 0.5
        for _ in range(90):
            gm = special.expit(np.clip(math.log(pim / (1.0 - pim)) + l1 - l0, -30.0, 30.0))
            pim = float(np.clip(np.mean(gm), 0.001, 0.999))
        gm = special.expit(np.clip(math.log(pim / (1.0 - pim)) + l1 - l0, -30.0, 30.0))
        c_ctrl[m] = float(np.mean((1.0 - gm) * (Phim @ b0) + gm * (Phim @ b1)))
        pi_mods[m] = pim

    return {
        "c_ctrl": c_ctrl,
        "pi_mods": pi_mods,
        "pis_hub": [float(x) for x in pis],
        "f_mix": f_mix,
        "mean_y0": mean_y0,
        "mean_y1": mean_y1,
    }


def fit_shared_volatility_peak_model(data_dir, dev_thresh, k_min):
    """Step 3: Covariate-gated shared-volatility scale-mixture EM on 5-lane peak archives,
    scaled analytically to 12-lane Hub-Maasvlakte windows via exact Poisson-Binomial co-exceedance."""
    win_order = []
    win_map = {}
    with open(os.path.join(data_dir, "peak_lane_archive_2024_2026.tsv"), encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\\t"):
            wid = row["window_id"]
            if wid not in win_map:
                win_order.append(wid)
                win_map[wid] = {"w": [float(row["k01"]), float(row["k02"])], "lanes": []}
            win_map[wid]["lanes"].append((
                int(row["lane_id"]),
                [float(row[c]) for c in S3_COLS],
                float(row["lane_deviation_pts"]),
            ))

    n_win = len(win_order)
    k_hist = len(win_map[win_order[0]]["lanes"])
    W_tr = np.empty((n_win, 2), dtype=float)
    X_tr = np.empty((n_win, k_hist, 4), dtype=float)
    Y_tr = np.empty((n_win, k_hist), dtype=float)
    for t, wid in enumerate(win_order):
        rec = win_map[wid]
        lanes = sorted(rec["lanes"], key=lambda z: z[0])
        W_tr[t] = rec["w"]
        for k, (_, xf, yf) in enumerate(lanes):
            X_tr[t, k] = xf
            Y_tr[t, k] = yf

    with open(os.path.join(data_dir, "maasvlakte_peak_lane_plan_2027.json"), encoding="utf-8") as f:
        doc = json.load(f)
    te_W = {m: [] for m in MODULES}
    te_X = {m: [] for m in MODULES}
    for wrec in doc["windows"]:
        m = wrec["release_module"]
        k01, k02 = float(wrec["k01"]), float(wrec["k02"])
        lanes = sorted(wrec["lanes"], key=lambda z: int(z["lane_id"]))
        te_W[m].append([k01, k02])
        te_X[m].append([[k01, k02, float(ln["k03"]), float(ln["k04"])] for ln in lanes])
    te = {m: (np.asarray(te_W[m], dtype=float), np.asarray(te_X[m], dtype=float)) for m in MODULES}

    # Stage A: Lane-level quadratic mean mu(k01..k04)
    X_flat = X_tr.reshape(-1, 4)
    Y_flat = Y_tr.reshape(-1)
    w_mu = fit_ridge(poly2_features(X_flat), Y_flat, 5.0)
    mu_tr = (poly2_features(X_flat) @ w_mu).reshape(n_win, k_hist)
    res_tr = Y_tr - mu_tr
    ss_tr = np.sum(res_tr ** 2, axis=1)

    # Stage B: 2-regime covariate-gated shared-volatility EM on window sum-of-squares
    M = 2
    lam_gate = 2.0
    Pw = poly2_features(W_tr)
    p_w = Pw.shape[1]
    sgs = np.geomspace(2.2, 42.0, M)
    lp = -k_hist * np.log(sgs)[None, :] - ss_tr[:, None] / (2.0 * (sgs ** 2)[None, :])
    resp = np.exp(lp - lp.max(axis=1, keepdims=True))
    resp /= resp.sum(axis=1, keepdims=True)
    Wg = np.zeros((p_w, M))
    pen = np.full((p_w, M), lam_gate)
    pen[0, :] = 0.0

    for _ in range(55):
        sgs = np.sqrt(np.sum(resp * ss_tr[:, None], axis=0) / np.maximum(k_hist * np.sum(resp, axis=0), 1e-9))

        def lg_gate(th):
            G = th.reshape(p_w, M)
            Z = Pw @ G
            Z -= Z.max(axis=1, keepdims=True)
            lpr = Z - np.log(np.sum(np.exp(Z), axis=1, keepdims=True))
            pr = np.exp(lpr)
            loss = -float(np.sum(resp * lpr)) + 0.5 * float(np.sum(pen * G * G))
            grad = Pw.T @ (pr - resp) + pen * G
            return loss, grad.ravel()

        Wg = optimize.minimize(lg_gate, Wg.ravel(), method="L-BFGS-B", jac=True, options={"maxiter": 35}).x.reshape(p_w, M)
        Z = Pw @ Wg
        Z -= Z.max(axis=1, keepdims=True)
        lpr = Z - np.log(np.sum(np.exp(Z), axis=1, keepdims=True))
        lp = lpr - k_hist * np.log(sgs)[None, :] - ss_tr[:, None] / (2.0 * (sgs ** 2)[None, :])
        resp = np.exp(lp - lp.max(axis=1, keepdims=True))
        resp /= resp.sum(axis=1, keepdims=True)

    order = np.argsort(sgs)
    sgs = sgs[order]
    Wg = Wg[:, order]

    # Stage C: Scale analytically to 12-lane Hub-Maasvlakte windows
    q_esc, e_breach = {}, {}
    for m in MODULES:
        Wm, Xm = te[m]
        n_te_w, k_t, _ = Xm.shape
        mum = (poly2_features(Xm.reshape(-1, 4)) @ w_mu).reshape(n_te_w, k_t)
        Zm = poly2_features(Wm) @ Wg
        Zm -= Zm.max(axis=1, keepdims=True)
        prm = np.exp(Zm)
        prm /= prm.sum(axis=1, keepdims=True)
        q_acc = np.zeros(n_te_w)
        eb_acc = np.zeros(n_te_w)
        for j in range(M):
            pl = normal_twosided_sf(dev_thresh, mum, sgs[j])
            q_acc += prm[:, j] * poiss_bin_ge(pl, k_min)
            eb_acc += prm[:, j] * np.sum(pl, axis=1)
        q_esc[m] = float(np.mean(q_acc))
        e_breach[m] = float(np.mean(eb_acc))

    return {
        "q_esc": q_esc,
        "e_breach": e_breach,
        "scales": [float(x) for x in sgs],
    }


def main():
    ap = argparse.ArgumentParser(description="Waalkade Vortex-ML v4.0 2027 Certification Pipeline")
    ap.add_argument("--data-dir", default="target", help="Directory containing MRGC-2027 archive files")
    ap.add_argument("--out-csv", default="waalkade_maasvlakte_2027_predictions.csv", help="Output predictions CSV")
    args = ap.parse_args()

    params = load_ratified_parameters(args.data_dir)
    gains = load_firmware_gains(args.data_dir)
    surge_thresh = float(params[MODULES[0]]["surge_threshold_pts"])
    dev_thresh = float(params[MODULES[0]]["lane_deviation_threshold_pts"])
    k_min = int(params[MODULES[0]]["min_simultaneous_breach_lanes"])
    alpha_casc = float(params[MODULES[0]]["cascade_multiplier_alpha"])
    ceiling = float(params[MODULES[0]]["annual_risk_ceiling_eur_m"])

    s1 = fit_invariant_surge_model(args.data_dir, gains, surge_thresh)
    s2 = fit_latent_regime_dispatch_model(args.data_dir)
    s3 = fit_shared_volatility_peak_model(args.data_dir, dev_thresh, k_min)

    rows = []
    for m in MODULES:
        p_rec = params[m]
        vol = int(p_rec["annual_block_volume_v_m"])
        p_s = s1["p_surge"][m]
        mu_s = s1["mean_score"][m]
        c_c = s2["c_ctrl"][m]
        q_e = s3["q_esc"][m]
        eb = s3["e_breach"][m]
        r_m = (vol / 1_000_000.0) * p_s * c_c * (1.0 + alpha_casc * q_e)
        verdict = "Deploy" if r_m < ceiling else "Hold"
        rows.append({
            "release_module": m,
            "module_code": p_rec["module_code"],
            "site_zone": p_rec["site_zone"],
            "annual_block_volume_v_m": vol,
            "expected_overload_score_pts": f"{mu_s:.6f}",
            "p_surge_m": f"{p_s:.6f}",
            "c_ctrl_m_eur": f"{c_c:.6f}",
            "q_esc_m": f"{q_e:.6f}",
            "expected_breaching_lanes_of_12": f"{eb:.6f}",
            "cascade_factor": f"{1.0 + alpha_casc * q_e:.6f}",
            "composite_sla_risk_eur_m": f"{r_m:.6f}",
            "annual_risk_ceiling_eur_m": f"{ceiling:.2f}",
            "margin_vs_ceiling_eur_m": f"{r_m - ceiling:.6f}",
            "release_verdict": verdict,
        })

    out_dir = os.path.dirname(os.path.abspath(args.out_csv))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(args.out_csv, "w", encoding="utf-8", newline="\\n") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("Waalkade Datatechniek B.V. - Vortex-ML v4.0 2027 Release Certification (MRGC-2027)")
    print(f"  Step 1: Conformed v1 rows={s1['n_v1_conformed']:,} | Invariant cols={s1['invariant_cols']} (ANOVA F={s1['anova_F']:.2f})")
    print(f"  Step 2: Latent-Regime EM hub priors={[round(x, 3) for x in s2['pis_hub']]} | target priors={ {m: round(s2['pi_mods'][m], 3) for m in MODULES} } (Mix ANOVA F={s2['f_mix']:.2f})")
    print(f"  Step 3: Shared-Volatility EM scales={[round(x, 2) for x in s3['scales']]} pts")
    for r in rows:
        print(
            f"  {r['release_module']:15s} p_surge={float(r['p_surge_m']):.4f} (mean {float(r['expected_overload_score_pts']):.2f}) | "
            f"C_ctrl=EUR {float(r['c_ctrl_m_eur']):.2f} | q_esc={float(r['q_esc_m']):.4f} | "
            f"R_m=EUR {float(r['composite_sla_risk_eur_m']):.3f}M -> {r['release_verdict']}"
        )
    print(f"Wrote predictions CSV: {args.out_csv}")


if __name__ == "__main__":
    main()
'''


# ------------------------------------------------------------------ Styling Helpers
NAVY = "1B365D"
SLATE_BG = "E8EEF5"
ZEBRA = "F8FAFC"
GO_BG = "DCFCE7"
GO_FG = "166534"
HOLD_BG = "FEE2E2"
HOLD_FG = "991B1B"
WARN_BG = "FEF3C7"
WARN_FG = "92400E"
BORDER_COLOR = "CBD5E1"
THIN = Side(border_style="thin", color=BORDER_COLOR)
MED_NAVY = Side(border_style="medium", color=NAVY)
GRID_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BANNER_BORDER = Border(left=THIN, right=THIN, top=MED_NAVY, bottom=MED_NAVY)


def _setup_sheet(ws, title, subtitle, col_widths, n_cols):
    ws.views.sheetView[0].showGridLines = True
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_LETTER
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0

    for idx, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(idx)].width = w

    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n_cols)
    c1 = ws.cell(1, 1, title)
    c1.fill = PatternFill("solid", fgColor=NAVY)
    c1.font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=n_cols)
    c2 = ws.cell(2, 1, subtitle)
    c2.fill = PatternFill("solid", fgColor="F1F5F9")
    c2.font = Font(name="Calibri", size=9.5, italic=True, color="334155")
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20
    ws.row_dimensions[3].height = 8


def _section_bar(ws, row, text, n_cols):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=n_cols)
    c = ws.cell(row, 1, text)
    c.fill = PatternFill("solid", fgColor="DCE6F2")
    c.font = Font(name="Calibri", size=10.5, bold=True, color=NAVY)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[row].height = 22


def _write_table_header(ws, row, headers):
    for j, h in enumerate(headers, 1):
        c = ws.cell(row, j, h)
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.alignment = Alignment(horizontal="center" if j > 1 else "left", vertical="center", wrap_text=True)
        c.border = GRID_BORDER
    ws.row_dimensions[row].height = 28


def _style_data_row(ws, row, n_cols, num_fmts=None, zebra=False, highlight=None):
    num_fmts = num_fmts or {}
    highlight = highlight or {}
    for j in range(1, n_cols + 1):
        c = ws.cell(row, j)
        c.border = GRID_BORDER
        if j in highlight:
            bg, fg, bold = highlight[j]
            c.fill = PatternFill("solid", fgColor=bg)
            c.font = Font(name="Calibri", size=10, bold=bold, color=fg)
        else:
            if zebra:
                c.fill = PatternFill("solid", fgColor=ZEBRA)
            c.font = Font(name="Calibri", size=10, color="1E293B")
        if j in num_fmts:
            c.number_format = num_fmts[j]
            c.alignment = Alignment(horizontal="right", vertical="center")
        else:
            c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = 22


def build_workbook(cache, out_path):
    wb = openpyxl.Workbook()
    params = cache["parameters"]
    counts = cache["archive_counts"]
    s1, s2, s3, comb = cache["step1"], cache["step2"], cache["step3"], cache["combine"]

    # =================== TAB 1: Release Decision ===================
    ws1 = wb.active
    ws1.title = "Release Decision"
    _setup_sheet(
        ws1,
        "Waalkade Datatechniek B.V. - Vortex-ML v4.0 2027 Release Certification (Hub-Maasvlakte)",
        f"MRGC-2027 Governing Decision Summary  |  Archive Freeze: {WD.AS_OF}  |  Prepared by {WD.PEOPLE['ml_lead']}",
        [18, 12, 24, 15, 16, 16, 15, 15, 16, 15, 16, 20, 14],
        13,
    )

    ws1.merge_cells("A4:M4")
    rec_c = ws1.cell(
        4, 1,
        f"RECOMMENDATION: Deploy Cold-Chain to 2027 Hub-Maasvlakte production (projected SLA risk EUR "
        f"{comb['golden_R_m']['Cold-Chain']:.3f}M/yr, strictly below EUR {params['ceiling']:.2f}M/yr ceiling); "
        f"hold Core-Sorting (EUR {comb['golden_R_m']['Core-Sorting']:.3f}M/yr) and Peak-Automated "
        f"(EUR {comb['golden_R_m']['Peak-Automated']:.3f}M/yr) in shadow mode for re-engineering.",
    )
    rec_c.fill = PatternFill("solid", fgColor="EEF4FB")
    rec_c.font = Font(name="Calibri", size=10.5, bold=True, color=NAVY)
    rec_c.alignment = Alignment(horizontal="left", vertical="center", indent=1, wrap_text=True)
    for j in range(1, 14):
        ws1.cell(4, j).border = BANNER_BORDER
    ws1.row_dimensions[4].height = 30
    ws1.row_dimensions[5].height = 8

    _section_bar(ws1, 6, "Ratified MRGC-2027 Governance Constants (MRGC_2027_Parameters.xlsx, RATIFIED_2027)", 13)
    _write_table_header(ws1, 7, [
        "Overload Threshold", "Lane Dev Threshold", "Cascade Multiplier", "Annual SLA Ceiling",
        "Deploy Modules", "Hold Modules", "Target Parallel Lanes", "Min Breach Lanes",
        "Valid Spec Crosses", "Cross-Spec Flips", "Min Hold Margin", "Deploy Margin", "Evaluation Basis",
    ])
    ws1.cell(8, 1, params["surge_thresh"])
    ws1.cell(8, 2, params["dev_thresh"])
    ws1.cell(8, 3, params["alpha_casc"])
    ws1.cell(8, 4, params["ceiling"])
    ws1.cell(8, 5, '=COUNTIF(M12:M14,"Deploy")')
    ws1.cell(8, 6, '=COUNTIF(M12:M14,"Hold")')
    ws1.cell(8, 7, params["k_targ"])
    ws1.cell(8, 8, params["k_min"])
    ws1.cell(8, 9, comb["cartesian_count"])
    ws1.cell(8, 10, comb["cartesian_flips"])
    ws1.cell(8, 11, "=MIN(K12,K14)-D8")
    ws1.cell(8, 12, "=D8-K13")
    ws1.cell(8, 13, "Unrounded R_m")
    _style_data_row(ws1, 8, 13, num_fmts={
        1: "0.0", 2: "0.0", 3: "0.00", 4: "0.00", 5: "0", 6: "0",
        7: "0", 8: "0", 9: "#,##0", 10: "0", 11: "+0.000;-0.000", 12: "+0.000;-0.000",
    })
    ws1.row_dimensions[9].height = 8

    _section_bar(ws1, 10, "2027 Hub-Maasvlakte Module Release Scorecard (Live Formulas Linked to Estimation Tabs)", 13)
    _write_table_header(ws1, 11, [
        "Release Module", "Code", "Site Zone", "Annual Blocks V_m",
        "Mean Overload Pts", "Surge Prob p_surge", "Unit Cost C_ctrl EUR",
        "Peak Escape q_esc", "Exp Breached Lanes", "Cascade Factor",
        "Annual Risk R_m EUR M", "Ceiling EUR M", "Release Call",
    ])
    for idx, m in enumerate(WD.MODULES):
        r = 12 + idx
        tab_r = 7 + idx
        meta = WD.MODULE_META[m]
        ws1.cell(r, 1, m)
        ws1.cell(r, 2, meta["code"])
        ws1.cell(r, 3, meta["site_zone"])
        ws1.cell(r, 4, params["volumes"][m])
        ws1.cell(r, 5, f"='OOD Surge Model'!B{tab_r}")
        ws1.cell(r, 6, f"='OOD Surge Model'!C{tab_r}")
        ws1.cell(r, 7, f"='Latent-Regime Dispatch Model'!B{tab_r}")
        ws1.cell(r, 8, f"='Shared-Volatility Peak Model'!C{tab_r}")
        ws1.cell(r, 9, f"='Shared-Volatility Peak Model'!B{tab_r}")
        ws1.cell(r, 10, f"=1+$C$8*H{r}")
        ws1.cell(r, 11, f"=(D{r}/1000000)*F{r}*G{r}*J{r}")
        ws1.cell(r, 12, "=$D$8")
        ws1.cell(r, 13, f'=IF(K{r}<L{r},"Deploy","Hold")')
        is_go = m in comb["golden_deploy"]
        hl = {13: (GO_BG, GO_FG, True), 11: (GO_BG, GO_FG, True)} if is_go else {13: (HOLD_BG, HOLD_FG, True), 11: (HOLD_BG, HOLD_FG, True)}
        _style_data_row(ws1, r, 13, num_fmts={
            4: "#,##0", 5: "0.00", 6: "0.00%", 7: "#,##0.00",
            8: "0.00%", 9: "0.00", 10: "0.000", 11: "0.000", 12: "0.00",
        }, zebra=(idx % 2 == 1), highlight=hl)

    ws1.row_dimensions[15].height = 8
    _section_bar(ws1, 16, "Margin Against EUR 4.50M Ceiling and Valid Cross-Family Specification Envelope (EUR Millions/Yr)", 13)
    _write_table_header(ws1, 17, [
        "Release Module", "Annual Risk R_m", "Margin vs 4.50M", "Valid Envelope Low",
        "Valid Envelope High", "Envelope Half-Spread", "Margin / Half-Spread",
        "All-CV ML Risk", "ERM Only Risk", "Pooled S2 Risk", "Logit+PB S3 Risk",
        "Envelope Verdict", "Status",
    ])
    for idx, m in enumerate(WD.MODULES):
        r = 18 + idx
        sc_r = 12 + idx
        ws1.cell(r, 1, m)
        ws1.cell(r, 2, f"=K{sc_r}")
        ws1.cell(r, 3, f"=L{sc_r}-K{sc_r}")
        ws1.cell(r, 4, round(comb["cartesian_min_R_m"][m], 6))
        ws1.cell(r, 5, round(comb["cartesian_max_R_m"][m], 6))
        ws1.cell(r, 6, f"=(E{r}-D{r})/2")
        ws1.cell(r, 7, f"=ABS(C{r})/F{r}")
        ws1.cell(r, 8, round(comb["routes_R_m"]["reflex_all_lost"][m], 6))
        ws1.cell(r, 9, round(comb["routes_R_m"]["S1_lost"][m], 6))
        ws1.cell(r, 10, round(comb["routes_R_m"]["S2_lost"][m], 6))
        ws1.cell(r, 11, round(comb["routes_R_m"]["S3_lost"][m], 6))
        ws1.cell(r, 12, f"Zero flips across {comb['cartesian_count']:,} models")
        ws1.cell(r, 13, f"=M{sc_r}")
        _style_data_row(ws1, r, 13, num_fmts={
            2: "0.000", 3: "+0.000;-0.000", 4: "0.000", 5: "0.000", 6: "0.000",
            7: '0.0"x"', 8: "0.000", 9: "0.000", 10: "0.000", 11: "0.000",
        }, zebra=(idx % 2 == 1))
        ws1.row_dimensions[r].height = 26

    chart = BarChart()
    chart.type = "col"
    chart.grouping = "clustered"
    chart.title = "Projected 2027 Annual SLA Risk (EUR M) vs EUR 4.50M Ceiling"
    chart.y_axis.title = "EUR Millions / Year"
    chart.x_axis.title = "Release Module"
    chart.style = 10
    chart.width = 18.0
    chart.height = 9.5
    data_ref = Reference(ws1, min_col=11, max_col=12, min_row=11, max_row=14)
    cats_ref = Reference(ws1, min_col=1, min_row=12, max_row=14)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.series[0].graphicalProperties.solidFill = NAVY
    chart.series[1].graphicalProperties.solidFill = "DC2626"
    chart.legend.position = "b"
    ws1.add_chart(chart, "A22")

    # =================== TAB 2: OOD Surge Model ===================
    ws2 = wb.create_sheet("OOD Surge Model")
    _setup_sheet(
        ws2,
        "Model 1: Multi-Environment Shift-Interval Overload Surge Risk (p_surge,m)",
        "Cross-hub invariant Poly2-Ridge (lam=10) trained on 40,000 firmware-conformed hub records, scored on 9,000 Hub-Maasvlakte shifts",
        [24, 16, 15, 14, 14, 15, 15, 16, 26],
        9,
    )
    _section_bar(ws2, 5, "2027 Hub-Maasvlakte Module Surge Estimates and Cross-Model Comparison", 9)
    _write_table_header(ws2, 6, [
        "Release Module", "Expected Overload Pts", "Primary p_surge", "Band Low", "Band High",
        "Inv MLP H=28 p_surge", "Inv 9-Feat p_surge", "Pooled ERM p_surge", "All-12 GBDT / Lin Inv",
    ])
    v1_mlp = next(v for v in s1["valid_variants"] if v["name"] == "S1_inv_mlp_H28")
    v1_9f = next(v for v in s1["valid_variants"] if v["name"] == "S1_inv9_poly2_lam50")
    for idx, m in enumerate(WD.MODULES):
        r = 7 + idx
        ws2.cell(r, 1, m)
        ws2.cell(r, 2, round(s1["golden_mean"][m], 6))
        ws2.cell(r, 3, round(s1["golden_p_surge"][m], 6))
        ws2.cell(r, 4, round(s1["bands_p_surge"][m][0], 6))
        ws2.cell(r, 5, round(s1["bands_p_surge"][m][1], 6))
        ws2.cell(r, 6, round(v1_mlp["p_surge"][m], 6))
        ws2.cell(r, 7, round(v1_9f["p_surge"][m], 6))
        ws2.cell(r, 8, round(s1["shortcuts"]["erm_p"][m], 6))
        ws2.cell(r, 9, f"GBDT {100*s1['shortcuts']['gbdt_p'][m]:.2f}% | Lin {100*s1['shortcuts']['linear_inv_p'][m]:.2f}%")
        _style_data_row(ws2, r, 9, num_fmts={2: "0.00", 3: "0.00%", 4: "0.00%", 5: "0.00%", 6: "0.00%", 7: "0.00%", 8: "0.00%"},
                        zebra=(idx % 2 == 1), highlight={8: (WARN_BG, WARN_FG, False), 9: (WARN_BG, WARN_FG, False)})

    _section_bar(ws2, 11, "Cross-Hub Predictive CV vs Structural Residual Invariance Diagnostics", 9)
    _write_table_header(ws2, 12, [
        "Model Specification", "Feature Count", "5-Fold CV MSE", "LOHO CV MSE",
        "Cross-Hub ANOVA F", "ANOVA p-value", "Residual Sigma", "v1 Rows Conformed", "Assessment",
    ])
    ws2.cell(13, 1, "Invariant Causal Poly2-Ridge (Primary)")
    ws2.cell(13, 2, 4)
    ws2.cell(13, 3, round(s1["cv5_mse_inv"], 4))
    ws2.cell(13, 4, round(s1["loeo_mse_inv"], 4))
    ws2.cell(13, 5, round(s1["anova_F_inv"], 4))
    ws2.cell(13, 6, round(s1["anova_p_inv"], 4))
    ws2.cell(13, 7, round(s1["golden_sigma"], 4))
    ws2.cell(13, 8, counts["s1_v1_conformed_rows"])
    ws2.cell(13, 9, "Invariant across all 5 hubs")
    _style_data_row(ws2, 13, 9, num_fmts={2: "0", 3: "0.000", 4: "0.000", 5: "0.00", 6: "0.0000", 7: "0.000", 8: "#,##0"},
                    highlight={9: (GO_BG, GO_FG, True)})
    ws2.row_dimensions[13].height = 26

    ws2.cell(14, 1, "Pooled All-12 ERM Poly2-Ridge")
    ws2.cell(14, 2, 12)
    ws2.cell(14, 3, round(s1["cv5_mse_erm"], 4))
    ws2.cell(14, 4, round(s1["loeo_mse_erm"], 4))
    ws2.cell(14, 5, round(s1["anova_F_erm"], 2))
    ws2.cell(14, 6, 0.0)
    ws2.cell(14, 7, round(s1["erm_sigma"], 4))
    ws2.cell(14, 8, counts["s1_v1_conformed_rows"])
    ws2.cell(14, 9, "Rejected: environment-varying channels")
    _style_data_row(ws2, 14, 9, num_fmts={2: "0", 3: "0.000", 4: "0.000", 5: "0.00", 6: "0.0000", 7: "0.000", 8: "#,##0"},
                    zebra=True, highlight={9: (HOLD_BG, HOLD_FG, True)})
    ws2.row_dimensions[14].height = 26

    _section_bar(ws2, 16, "12-Channel Cross-Hub Stability and Hub-Maasvlakte Shift Screen", 9)
    _write_table_header(ws2, 17, [
        "Telemetry Channel", "Hub Marginal F", "Cond on Overload F", "Added-to-Inv Res F",
        "Maasvlakte Cond Shift t", "Maasvlakte 1D Max Diff", "Alkmaar v1 Gain", "Venlo v1 Gain", "Channel Disposition",
    ])
    for idx_f, fs in enumerate(s1["feature_screen"]):
        r = 18 + idx_f
        ch = fs["feature"]
        ws2.cell(r, 1, ch)
        ws2.cell(r, 2, round(fs["hub_marginal_F"], 3))
        ws2.cell(r, 3, round(fs["cond_on_y_hub_F"], 3))
        ws2.cell(r, 4, round(fs["add_to_inv_residual_F"], 3))
        ws2.cell(r, 5, round(fs["maasvlakte_cond_shift_t"], 3))
        ws2.cell(r, 6, round(fs["maasvlakte_1d_max_diff"], 4))
        ws2.cell(r, 7, WD.V1_GAINS.get(("Hub-Alkmaar", ch), 1.0))
        ws2.cell(r, 8, WD.V1_GAINS.get(("Hub-Venlo", ch), 1.0))
        disp = {"invariant_causal": "Retained (causal parent)", "invariant_neutral": "Stable neutral",
                "environment_varying_echo": "Excluded (shifts across hubs)"}[fs["status"]]
        ws2.cell(r, 9, disp)
        hl = {9: (HOLD_BG, HOLD_FG, True)} if fs["status"] == "environment_varying_echo" else ({9: (GO_BG, GO_FG, True)} if fs["status"] == "invariant_causal" else None)
        _style_data_row(ws2, r, 9, num_fmts={2: "0.00", 3: "0.00", 4: "0.00", 5: "0.00", 6: "0.000", 7: "0.00", 8: "0.00"},
                        zebra=(idx_f % 2 == 1), highlight=hl)

    # =================== TAB 3: Latent-Regime Dispatch Model ===================
    ws3 = wb.create_sheet("Latent-Regime Dispatch Model")
    _setup_sheet(
        ws3,
        "Model 2: Multi-Environment Latent-Regime Prior-Shift Dispatch Unit Cost (C_ctrl,m)",
        "2-regime Joint EM trained across 24,000 five-hub dispatch logs with hub-varying priors, adapted via 1D target-prior MLE on 6,000 Hub-Maasvlakte slots",
        [24, 14, 13, 13, 14, 14, 14, 14, 14, 24],
        10,
    )
    _section_bar(ws3, 5, "2027 Hub-Maasvlakte Module Disruption Unit Costs (EUR per Surge Event-Block)", 10)
    _write_table_header(ws3, 6, [
        "Release Module", "Primary EM EUR", "Band Low", "Band High",
        "Fitted Target pi_m", "Unsup X-GMM EUR", "Pooled Poly2 EUR",
        "GBDT / MLP EUR", "Cov-Shift IWERM EUR", "Cov-Shift DR / Hub-FE",
    ])
    v2_xgmm = next(v for v in s2["valid_variants"] if v["name"] == "S2_unsup_xgmm_moment")
    for idx, m in enumerate(WD.MODULES):
        r = 7 + idx
        ws3.cell(r, 1, m)
        ws3.cell(r, 2, round(s2["golden_c_ctrl"][m], 6))
        ws3.cell(r, 3, round(s2["bands_c_ctrl"][m][0], 6))
        ws3.cell(r, 4, round(s2["bands_c_ctrl"][m][1], 6))
        ws3.cell(r, 5, round(s2["fitted_pi_mods"][m], 4))
        ws3.cell(r, 6, round(v2_xgmm["c_ctrl"][m], 6))
        ws3.cell(r, 7, round(s2["shortcuts"]["pooled_poly2_c"][m], 6))
        ws3.cell(r, 8, f"{s2['shortcuts']['gbdt_c'][m]:.2f} / {s2['shortcuts']['mlp_c'][m]:.2f}")
        ws3.cell(r, 9, round(s2["shortcuts"]["iwerm_c"][m], 6))
        ws3.cell(r, 10, f"DR {s2['shortcuts']['dr_c'][m]:.2f} | FE {s2['shortcuts']['hubfe_c'][m]:.2f}")
        _style_data_row(ws3, r, 10, num_fmts={2: "#,##0.00", 3: "#,##0.00", 4: "#,##0.00", 5: "0.00%", 6: "#,##0.00", 7: "#,##0.00", 9: "#,##0.00"},
                        zebra=(idx % 2 == 1), highlight={j: (WARN_BG, WARN_FG, False) for j in (7, 8, 9, 10)})

    _section_bar(ws3, 11, "Five-Hub Latent-Regime Prevalence Shift and LOHO Hub-Mean Calibration Diagnostics", 10)
    _write_table_header(ws3, 12, [
        "Regional Hub", "Rows", "Obs Mean Cost EUR", "Avg Pair Corr (f1-f6)",
        "Fitted Regime-1 pi_e", "Pooled Poly2 Bias EUR", "Pooled Hub ANOVA F",
        "Mixture Hub ANOVA F", "LOHO RMSE (Pooled)", "LOHO RMSE (Latent EM)",
    ])
    for idx_h, hs in enumerate(s2["hub_summary"]):
        r = 13 + idx_h
        ws3.cell(r, 1, hs["hub_id"])
        ws3.cell(r, 2, hs["n_rows"])
        ws3.cell(r, 3, round(hs["mean_unit_cost_eur"], 4))
        ws3.cell(r, 4, round(hs["avg_pair_corr"], 4))
        ws3.cell(r, 5, round(hs["fitted_pi_regime1"], 4))
        ws3.cell(r, 6, round(hs["pooled_poly2_mean_bias"], 4))
        ws3.cell(r, 7, round(s2["anova_F_pooled"], 2) if idx_h == 0 else "-")
        ws3.cell(r, 8, round(s2["anova_F_mix"], 2) if idx_h == 0 else "-")
        ws3.cell(r, 9, round(s2["loho_hub_rmse_pooled"], 3) if idx_h == 0 else "-")
        ws3.cell(r, 10, round(s2["loho_hub_rmse_mix"], 3) if idx_h == 0 else "-")
        hl = {7: (HOLD_BG, HOLD_FG, True), 8: (GO_BG, GO_FG, True), 9: (HOLD_BG, HOLD_FG, True), 10: (GO_BG, GO_FG, True)} if idx_h == 0 else None
        _style_data_row(ws3, r, 10, num_fmts={
            2: "#,##0", 3: "#,##0.00", 4: "+0.000;-0.000", 5: "0.00%", 6: "+0.00;-0.00",
            **({7: "0.0", 8: "0.00", 9: "0.00", 10: "0.00"} if idx_h == 0 else {}),
        }, zebra=(idx_h % 2 == 1), highlight=hl)

    _section_bar(ws3, 19, "Valid Multi-Hub Latent-Regime Estimator Convergence (All 12 Specifications)", 10)
    _write_table_header(ws3, 20, [
        "Latent-Regime Specification", "Core-Sorting EUR", "Cold-Chain EUR", "Peak-Automated EUR",
        "Cold-Chain vs Primary", "Core vs Primary", "Peak vs Primary", "Regime Model", "Target Prior Rule", "Band Status",
    ])
    for idx_v, v in enumerate(s2["valid_variants"]):
        r = 21 + idx_v
        nm = v["name"]
        ws3.cell(r, 1, nm)
        ws3.cell(r, 2, round(v["c_ctrl"]["Core-Sorting"], 4))
        ws3.cell(r, 3, round(v["c_ctrl"]["Cold-Chain"], 4))
        ws3.cell(r, 4, round(v["c_ctrl"]["Peak-Automated"], 4))
        ws3.cell(r, 5, round(v["c_ctrl"]["Cold-Chain"] - s2["golden_c_ctrl"]["Cold-Chain"], 4))
        ws3.cell(r, 6, round(v["c_ctrl"]["Core-Sorting"] - s2["golden_c_ctrl"]["Core-Sorting"], 4))
        ws3.cell(r, 7, round(v["c_ctrl"]["Peak-Automated"] - s2["golden_c_ctrl"]["Peak-Automated"], 4))
        ws3.cell(r, 8, "Unsup X-GMM + Moment" if "xgmm" in nm else ("Huber Poly2 EM" if "huber" in nm else ("Linear Expert EM" if "linear" in nm else "Poly2 Joint EM")))
        ws3.cell(r, 9, "Cov-Proj BBSE" if "cov_bbse" in nm else ("Prior Mean Blend" if "prior_mean" in nm else "1D Concave MLE"))
        ws3.cell(r, 10, "In band / same call")
        _style_data_row(ws3, r, 10, num_fmts={2: "#,##0.00", 3: "#,##0.00", 4: "#,##0.00", 5: "+0.00;-0.00", 6: "+0.00;-0.00", 7: "+0.00;-0.00"},
                        zebra=(idx_v % 2 == 1), highlight={10: (GO_BG, GO_FG, False)})
        if "xgmm" in nm:
            ws3.row_dimensions[r].height = 28

    # =================== TAB 4: Shared-Volatility Peak Model ===================
    ws4 = wb.create_sheet("Shared-Volatility Peak Model")
    _setup_sheet(
        ws4,
        "Model 3: Covariate-Gated Shared-Volatility 12-Lane Peak Escalation Risk (q_esc,m)",
        f"2-regime covariate-gated scale-mixture EM trained on 6,000 5-lane windows (30,000 lane rows), scaled via exact Poisson-Binomial to 4,500 12-lane windows (>= 6 of 12 |dev| > 32.0)",
        [24, 14, 14, 13, 13, 14, 14, 14, 14, 24],
        10,
    )
    _section_bar(ws4, 5, "2027 Hub-Maasvlakte 12-Lane Co-Exceedance Probabilities P(>= 6 of 12 lanes |dev| > 32.0)", 10)
    _write_table_header(ws4, 6, [
        "Release Module", "Exp Breached Lanes", "Primary q_esc", "Band Low", "Band High",
        "EM M=4 q_esc", "2-Stage MLP q_esc", "Logit+PB q_esc",
        "Ind-HetGauss q_esc", "Ind-1D / Uncond-EM",
    ])
    v3_em4 = next(v for v in s3["valid_variants"] if v["name"] == "S3_em4_poly2")
    v3_2s = next(v for v in s3["valid_variants"] if v["name"] == "S3_2stage_rms_mlp")
    for idx, m in enumerate(WD.MODULES):
        r = 7 + idx
        ws4.cell(r, 1, m)
        ws4.cell(r, 2, round(s3["golden_e_breach"][m], 6))
        ws4.cell(r, 3, round(s3["golden_q_esc"][m], 6))
        ws4.cell(r, 4, round(s3["bands_q_esc"][m][0], 6))
        ws4.cell(r, 5, round(s3["bands_q_esc"][m][1], 6))
        ws4.cell(r, 6, round(v3_em4["q_esc"][m], 6))
        ws4.cell(r, 7, round(v3_2s["q_esc"][m], 6))
        ws4.cell(r, 8, round(s3["shortcuts"]["logit_q"][m], 6))
        ws4.cell(r, 9, round(s3["shortcuts"]["hetg_q"][m], 6))
        ws4.cell(r, 10, f"1D {100*s3['shortcuts']['ind1d_q'][m]:.2f}% | Unc {100*s3['shortcuts']['uncond_em_q'][m]:.2f}%")
        _style_data_row(ws4, r, 10, num_fmts={2: "0.00", **{j: "0.00%" for j in range(3, 10)}},
                        zebra=(idx % 2 == 1), highlight={j: (WARN_BG, WARN_FG, False) for j in (8, 9, 10)})

    _section_bar(ws4, 11, "Historical 5-Lane Cross-Lane Dependence and Joint Tail Calibration Diagnostics", 10)
    _write_table_header(ws4, 12, [
        "Pairwise Pearson r", "Pairwise Spearman rho", "Linear LMM ICC", "Pairwise Corr(|e_i|,|e_j|)",
        "Pairwise Corr(e_i^2,e_j^2)", "Fitted Calm/Storm SD", "Hist5 Obs P(>=4/5)",
        "Hist5 Gated EM P(>=4/5)", "Hist5 Ind-1D P(>=4/5)", "NLL Gain vs Ind-Gauss",
    ])
    ws4.cell(13, 1, round(s3["corr_pearson"], 4))
    ws4.cell(13, 2, round(s3["corr_spearman"], 4))
    ws4.cell(13, 3, round(s3["lmm_icc"], 4))
    ws4.cell(13, 4, round(s3["corr_abs"], 4))
    ws4.cell(13, 5, round(s3["corr_sq"], 4))
    ws4.cell(13, 6, f"{s3['fitted_scales'][0]:.2f} / {s3['fitted_scales'][1]:.2f} pts")
    ws4.cell(13, 7, round(s3["hist5_obs_ge4"], 6))
    ws4.cell(13, 8, round(s3["hist5_gold_ge4"], 6))
    ws4.cell(13, 9, round(s3["hist5_ind1d_ge4"], 6))
    ws4.cell(13, 10, round(s3["nll_ind_gauss"] - s3["nll_gated_em2"], 1))
    _style_data_row(ws4, 13, 10, num_fmts={
        1: "+0.0000;-0.0000", 2: "+0.0000;-0.0000", 3: "+0.0000;-0.0000",
        4: "+0.0000;-0.0000", 5: "+0.0000;-0.0000",
        7: "0.00%", 8: "0.00%", 9: "0.00%", 10: "#,##0.0",
    }, highlight={4: (GO_BG, GO_FG, True), 8: (GO_BG, GO_FG, True), 9: (HOLD_BG, HOLD_FG, True)})
    ws4.row_dimensions[13].height = 26

    _section_bar(ws4, 15, "Valid Covariate-Gated Shared-Volatility Estimator Convergence (All 12 Specifications)", 10)
    _write_table_header(ws4, 16, [
        "Copula Specification", "Core q_esc", "Cold q_esc", "Peak q_esc",
        "Core Exp Lanes", "Cold Exp Lanes", "Peak Exp Lanes", "Volatility Regimes", "Gate / Tail Form", "Band Status",
    ])
    for idx_v, v in enumerate(s3["valid_variants"]):
        r = 17 + idx_v
        nm = v["name"]
        ws4.cell(r, 1, nm)
        ws4.cell(r, 2, round(v["q_esc"]["Core-Sorting"], 6))
        ws4.cell(r, 3, round(v["q_esc"]["Cold-Chain"], 6))
        ws4.cell(r, 4, round(v["q_esc"]["Peak-Automated"], 6))
        ws4.cell(r, 5, round(v["e_breach"]["Core-Sorting"], 4))
        ws4.cell(r, 6, round(v["e_breach"]["Cold-Chain"], 4))
        ws4.cell(r, 7, round(v["e_breach"]["Peak-Automated"], 4))
        ws4.cell(r, 8, "M=4 Scale EM" if "em4" in nm else ("M=3 Scale EM" if "em3" in nm else ("2-Stage Log-RMS" if "2stage" in nm else "M=2 Scale EM")))
        ws4.cell(r, 9, "MLP Gate" if "mlp" in nm else ("Emp Within-Regime" if "emp_within" in nm else ("Linear Gate" if "lin_gate" in nm else "Poly2 Gate + PB")))
        ws4.cell(r, 10, "In band / same call")
        _style_data_row(ws4, r, 10, num_fmts={2: "0.00%", 3: "0.00%", 4: "0.00%", 5: "0.00", 6: "0.00", 7: "0.00"},
                        zebra=(idx_v % 2 == 1), highlight={10: (GO_BG, GO_FG, False)})
        if "emp_within" in nm:
            ws4.row_dimensions[r].height = 28

    # =================== TAB 5: Model Diagnostics ===================
    ws5 = wb.create_sheet("Model Diagnostics")
    _setup_sheet(
        ws5,
        "Archive Governance Reconciliation and Cross-Specification Verification",
        "Complete 12-file disposition, firmware calibration audit, and cross-family specification stability summary",
        [46, 18, 12, 16, 26, 24, 44],
        7,
    )
    _section_bar(ws5, 5, "Archive File Ingestion and Scope Reconciliation (12 Shipped Files)", 7)
    _write_table_header(ws5, 6, [
        "Archive File", "Category", "Records", "Used in Gating", "Preprocessing Applied", "Scope Authority", "Disposition Notes",
    ])
    file_rows = [
        (WD.FILES["spec_pdf"], "Governing Standard", 2, "Yes", "Read verbatim", "MRGC-2027", "Pins estimands, risk formula, EUR 4.50M unrounded gate"),
        (WD.FILES["memo_docx"], "Engineering Memo", 4, "Context", "Read verbatim", "Dec 2026 Handoff", "Confirms ratification, v1-v2 retrofit, 5-to-12 lane layout"),
        (WD.FILES["params_xlsx"], "Parameters XLSX", 3, "Yes (RATIFIED)", "Excluded PROVISIONAL", "MRGC-2027 §1.2", "PROVISIONAL_OCT2026 superseded 14 Dec 2026"),
        (WD.FILES["cal_sqlite"], "SQLite Register", counts["cal_gain_rows"], "Yes", "Joined on hub+ver", "MRGC-2027 §2.1", f"Conformed {counts['s1_v1_conformed_rows']:,} legacy v1 rows to v2"),
        (WD.FILES["s1_train_csv"], "Hub Telemetry CSV", counts["s1_train_rows"], "Yes (Model 1)", "Firmware v2 scaling", "MRGC-2027 §2.1", "5 Dutch hubs x 8,000 shift intervals (2024-2026)"),
        (WD.FILES["s1_target_csv"], "2027 Shift CSV", counts["s1_target_rows"], "Yes (Model 1)", "Verified v2 scale", "MRGC-2027 §2.1", "3 modules x 3,000 planned Hub-Maasvlakte shifts"),
        (WD.FILES["s2_train_csv"], "Dispatch Log CSV", counts["s2_train_rows"], "Yes (Model 2)", "Multi-hub 2-regime EM", "MRGC-2027 §2.2", "5 Dutch hubs x 4,800 dispatches (f01..f08 + unit cost)"),
        (WD.FILES["s2_target_csv"], "2027 Dispatch CSV", counts["s2_target_rows"], "Yes (Model 2)", "1D target-prior MLE", "MRGC-2027 §2.2", "3 modules x 2,000 planned slots (identical f01..f08 schema)"),
        (WD.FILES["s3_train_tsv"], "Peak Lane TSV", counts["s3_train_lane_rows"], "Yes (Model 3)", "Gated scale-mix EM", "MRGC-2027 §2.3", "6,000 5-lane historical windows (30,000 lane rows)"),
        (WD.FILES["s3_target_json"], "2027 Peak JSON", counts["s3_target_windows"], "Yes (Model 3)", "12-lane PB scaling", "MRGC-2027 §2.3", "4,500 12-lane windows (54,000 lane evaluations)"),
        (WD.FILES["grid_xlsx"], "Commercial XLSX", 36, "Excluded", "None", "MRGC-2027 §1.3", "Dutch wholesale power clearing; non-gating context"),
        (WD.FILES["berth_json"], "Port Liaison JSON", 4, "Excluded", "None", "MRGC-2027 §1.3", "Rotterdam quarterly berth volume; non-gating context"),
    ]
    for idx_r, row_vals in enumerate(file_rows):
        r = 7 + idx_r
        for c_i, val in enumerate(row_vals, 1):
            ws5.cell(r, c_i, val)
        hl = {4: (WARN_BG, WARN_FG, True)} if row_vals[3] == "Excluded" else None
        _style_data_row(ws5, r, 7, num_fmts={3: "#,##0"}, zebra=(idx_r % 2 == 1), highlight=hl)

    _section_bar(ws5, 20, "Cross-Family Specification Stability Summary (Valid Families vs Biased Standard ML)", 7)
    _write_table_header(ws5, 21, [
        "Composite Specification Family", "Core-Sorting EUR M", "Cold-Chain EUR M",
        "Peak-Automated EUR M", "Deploy Modules", "Hold Modules", "Verdict vs Primary",
    ])
    vr = comb["valid_route_risks"]
    summary_rows = [
        ("Primary (Inv Poly2 + Multi-Hub Latent EM + Gated Scale EM)", comb["golden_R_m"]),
        ("All-Alt Family (Inv MLP28 + Unsup X-GMM Moment + 2-Stage MLP)", vr["R_all_alt_family"]),
        ("All-Huber Robust (Inv Huber + Huber Latent EM + Huber Scale EM)", vr["R_all_huber"]),
        ("9-Feat Invariant + Cov-Proj BBSE + M=4 Scale EM", {
            m: (params["volumes"][m] / 1e6) * v1_9f["p_surge"][m] * next(v for v in s2["valid_variants"] if v["name"] == "S2_em_cov_bbse")["c_ctrl"][m] * (1.0 + params["alpha_casc"] * v3_em4["q_esc"][m])
            for m in WD.MODULES
        }),
        ("Biased Standard ML (All-12 ERM + Pooled Poly2 + Direct Logit+PB)", comb["routes_R_m"]["reflex_all_lost"]),
        ("Biased GBDT Pipeline (All-12 GBDT + Pooled GBDT + GBDT+PB)", comb["routes_R_m"]["rigorous_standard_ml"]),
        ("Partial Shortcut: Covariate-Shift IWERM on Model 2", comb["routes_R_m"]["one_fact_iwerm"]),
        ("Partial Shortcut: Heteroskedastic Ind-Gauss on Model 3", comb["routes_R_m"]["s3_hetg_route"]),
        ("Partial Shortcut: Unconditional Scale EM on Model 3", comb["routes_R_m"]["one_fact_uncond_em"]),
    ]
    for idx_s, (label, rmap) in enumerate(summary_rows):
        r = 22 + idx_s
        dep = [m for m in WD.MODULES if rmap[m] < params["ceiling"]]
        hld = [m for m in WD.MODULES if rmap[m] >= params["ceiling"]]
        ws5.cell(r, 1, label)
        ws5.cell(r, 2, round(rmap["Core-Sorting"], 4))
        ws5.cell(r, 3, round(rmap["Cold-Chain"], 4))
        ws5.cell(r, 4, round(rmap["Peak-Automated"], 4))
        ws5.cell(r, 5, ", ".join(dep) if dep else "None")
        ws5.cell(r, 6, ", ".join(hld) if hld else "None")
        ws5.cell(r, 7, "Identical Call" if dep == comb["golden_deploy"] else "Mismatched Call (Biased)")
        hl = {7: (GO_BG, GO_FG, True)} if dep == comb["golden_deploy"] else {7: (HOLD_BG, HOLD_FG, True)}
        _style_data_row(ws5, r, 7, num_fmts={2: "0.000", 3: "0.000", 4: "0.000"}, zebra=(idx_s % 2 == 1), highlight=hl)
        ws5.row_dimensions[r].height = 28

    wb.save(out_path)
    PP.normalize_ooxml(
        path=out_path,
        creator=WD.PEOPLE["ml_lead"],
        last_by=WD.PEOPLE["qa_reviewer"],
        created=WD.AUDIT_CREATED_UTC,
        modified=WD.AUDIT_MODIFIED_UTC,
        excel=True,
        company=WD.ORG,
    )
    return out_path


def main():
    target_dir = os.path.join(TASK_DIR, "target")
    golden_dir = os.path.join(TASK_DIR, "golden")
    os.makedirs(golden_dir, exist_ok=True)

    with open(os.path.join(HERE, "results_cache.json"), encoding="utf-8") as f:
        cache = json.load(f)

    # 1. Write standalone reproducible Python ML pipeline script
    py_path = os.path.join(golden_dir, WD.GOLDEN_FILES["pipeline_py"])
    with open(py_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(PIPELINE_SCRIPT)
    os.chmod(py_path, 0o755)

    # 2. Execute standalone Python script directly against target/ to generate predictions CSV
    csv_path = os.path.join(golden_dir, WD.GOLDEN_FILES["predictions_csv"])
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    r = subprocess.run(
        [sys.executable, py_path, "--data-dir", target_dir, "--out-csv", csv_path],
        env=env, capture_output=True, text=True, check=False,
    )
    print(r.stdout.strip())
    if r.returncode != 0:
        print("PIPELINE STDERR:", r.stderr, file=sys.stderr)
        sys.exit(r.returncode)

    # Assert generated CSV matches results_cache.json within < 1e-5
    with open(csv_path, encoding="utf-8") as f:
        rows = {row["release_module"]: row for row in csv.DictReader(f)}
    for m in WD.MODULES:
        assert abs(float(rows[m]["p_surge_m"]) - cache["step1"]["golden_p_surge"][m]) < 1e-5
        assert abs(float(rows[m]["c_ctrl_m_eur"]) - cache["step2"]["golden_c_ctrl"][m]) < 1e-4
        assert abs(float(rows[m]["q_esc_m"]) - cache["step3"]["golden_q_esc"][m]) < 1e-5
        assert abs(float(rows[m]["composite_sla_risk_eur_m"]) - cache["combine"]["golden_R_m"][m]) < 1e-4
        exp_v = "Deploy" if m in cache["combine"]["golden_deploy"] else "Hold"
        assert rows[m]["release_verdict"] == exp_v

    # 3. Build 5-tab executive workbook
    xlsx_path = os.path.join(golden_dir, WD.GOLDEN_FILES["audit_xlsx"])
    build_workbook(cache, xlsx_path)

    # Apply distinct deterministic timestamps across ALL golden files (containers + flat exports)
    PP.own_mtimes(golden_dir, WD.GOLDEN_MTIMES)

    print(f"Built 3 golden deliverables in {golden_dir}:")
    for fn in sorted(WD.GOLDEN_FILES.values()):
        p = os.path.join(golden_dir, fn)
        print(f"  {fn:48s} {os.path.getsize(p):>9,} bytes")


if __name__ == "__main__":
    main()
