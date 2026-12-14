#!/usr/bin/env python3
"""Rijnveld Datatechniek B.V. - Vortex-ML v4.0 Production Release Certification Pipeline (MRGC-2027).

Standalone, reproducible statistical-learning pipeline trained on the 2024 to 2026 Dutch regional
hub archives to certify the three Hub-Maasvlakte 2027 Vortex-ML v4.0 modules (Core-Sorting,
Cold-Chain, Peak-Automated) against the EUR 4.50 million/yr annual SLA risk ceiling.

Usage:
    python3 rijnveld_vortex_ml_pipeline.py --data-dir ../target --out-csv rijnveld_maasvlakte_2027_predictions.csv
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
        for row in csv.DictReader(f, delimiter="\t"):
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
    ap = argparse.ArgumentParser(description="Rijnveld Vortex-ML v4.0 2027 Certification Pipeline")
    ap.add_argument("--data-dir", default="target", help="Directory containing MRGC-2027 archive files")
    ap.add_argument("--out-csv", default="rijnveld_maasvlakte_2027_predictions.csv", help="Output predictions CSV")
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
    with open(args.out_csv, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("Rijnveld Datatechniek B.V. - Vortex-ML v4.0 2027 Release Certification (MRGC-2027)")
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
