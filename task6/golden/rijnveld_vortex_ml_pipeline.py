#!/usr/bin/env python3
"""Rijnveld Datatechniek B.V. - Vortex-ML v4.0 Production Release Certification Pipeline (MRGC-2027).

Standalone, reproducible statistical-learning and causal-ML pipeline trained on the 2024 to 2026
Dutch regional hub archives to certify the three Hub-Maasvlakte 2027 Vortex-ML v4.0 modules
(Core-Sorting, Cold-Chain, Peak-Automated) against the EUR 4.50 million/yr annual SLA risk ceiling.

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
from scipy import special, stats

MODULES = ("Core-Sorting", "Cold-Chain", "Peak-Automated")
HUBS = ("Hub-Alkmaar", "Hub-Breda", "Hub-Zwolle", "Hub-Venlo", "Hub-Arnhem")
S1_COLS = (
    "intake_density", "conveyor_load", "parcel_mix_index", "diverter_duty",
    "motor_thermal_index", "belt_harmonic_index", "optical_skew_index",
    "drive_torque_index", "roller_drag_index",
    "lane_recirculation_idx", "buffer_utilization_idx", "routing_telemetry_idx",
)
S2_COLS = tuple(f"f{i:02d}" for i in range(1, 11))
S3_COLS = tuple(f"k{i:02d}" for i in range(1, 7))


def normal_sf(x, mu, sigma):
    z = (np.asarray(x, dtype=float) - np.asarray(mu, dtype=float)) / (float(sigma) * math.sqrt(2.0))
    return 0.5 * special.erfc(z)


def poly2_features(X):
    n, d = X.shape
    cols = [np.ones((n, 1)), X]
    for i in range(d):
        for j in range(i, d):
            cols.append((X[:, i] * X[:, j])[:, None])
    return np.hstack(cols)


def fit_ridge(Phi, y, lam):
    p = Phi.shape[1]
    pen = lam * np.eye(p)
    pen[0, 0] = 0.0
    return np.linalg.solve(Phi.T @ Phi + pen, Phi.T @ y)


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


def fit_front_door_throttle_model(data_dir):
    """Step 2: Nonlinear Pearl Front-Door mediated throttle disruption unit cost model.
    Stage 1 fits mechanical belt_speed_index M | (X, A); Stage 2 fits unit_cost_eur Y | (X, M, A)
    blocking back-door path M <- A <- U -> Y, then integrates over M | (X, a_2027) via 5-point
    Gauss-Hermite quadrature while marginalizing historical A' over P(A' | X)."""
    X_tr, A_tr, M_tr, Y_tr = [], [], [], []
    with open(os.path.join(data_dir, "throttle_dispatch_history_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            X_tr.append([float(row[c]) for c in S2_COLS])
            A_tr.append(float(row["throttle_dial"]))
            M_tr.append(float(row["belt_speed_index"]))
            Y_tr.append(float(row["unit_cost_eur"]))
    X_tr = np.asarray(X_tr, dtype=float)
    A_tr = np.asarray(A_tr, dtype=float)
    M_tr = np.asarray(M_tr, dtype=float)
    Y_tr = np.asarray(Y_tr, dtype=float)

    te_X = {m: [] for m in MODULES}
    te_A = {m: [] for m in MODULES}
    with open(os.path.join(data_dir, "maasvlakte_throttle_schedule_2027.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            m = row["release_module"]
            te_X[m].append([float(row[c]) for c in S2_COLS])
            te_A[m].append(float(row["throttle_dial"]))
    te = {m: (np.asarray(te_X[m], dtype=float), np.asarray(te_A[m], dtype=float)) for m in MODULES}

    lam = 5.0
    Phi1 = poly2_features(np.column_stack([X_tr, A_tr]))
    w_m = fit_ridge(Phi1, M_tr, lam)
    sig_m = float(np.std(M_tr - Phi1 @ w_m, ddof=Phi1.shape[1]))

    PhiX = poly2_features(X_tr)
    w_a = fit_ridge(PhiX, A_tr, lam)
    var_ea = float(np.var(A_tr - PhiX @ w_a))

    def build_stage2(Xm, Mm, Am):
        return np.hstack([
            poly2_features(Xm),
            Mm[:, None], (Mm ** 2)[:, None], Mm[:, None] * Xm,
            Am[:, None], (Am ** 2)[:, None], Am[:, None] * Xm,
        ])

    Phi2 = build_stage2(X_tr, M_tr, A_tr)
    w_y = fit_ridge(Phi2, Y_tr, lam)

    gh_x, gh_w = np.polynomial.hermite.hermgauss(5)
    gh_nodes = math.sqrt(2.0) * gh_x
    gh_wts = gh_w / math.sqrt(math.pi)

    p_x = PhiX.shape[1]
    idx_a2 = p_x + 2 + X_tr.shape[1] + 1

    c_ctrl = {}
    for m in MODULES:
        Xm, Am = te[m]
        m_hat = poly2_features(np.column_stack([Xm, Am])) @ w_m
        a_bar = poly2_features(Xm) @ w_a
        acc = np.zeros(len(Xm))
        for node, wt in zip(gh_nodes, gh_wts):
            Phi_ev = build_stage2(Xm, m_hat + sig_m * node, a_bar)
            Phi_ev[:, idx_a2] += var_ea
            acc += wt * (Phi_ev @ w_y)
        c_ctrl[m] = float(np.mean(acc))

    return {
        "c_ctrl": c_ctrl,
        "sig_m": sig_m,
        "beta_M": float(w_y[p_x]),
        "beta_A_given_M": float(w_y[p_x + 2 + X_tr.shape[1]]),
    }


def fit_proximal_peak_model(data_dir, escape_thresh):
    """Step 3: Miao-Geng-Tchetgen Tchetgen Proximal 2SLS Bridge model for peak escalation risk.
    Stage 1 instruments isolated outcome proxy manual_bay_load_index (W) using upstream exposure
    proxy feeder_queue_index (Z) conditional on (X, A); Stage 2 fits the proximal bridge equation
    to recover exact structural mean g_Y(X) + tau(X)*A and structural residual R = gamma_Y*U + eps_Y."""
    X_tr, Z_tr, W_tr, A_tr, Y_tr = [], [], [], [], []
    with open(os.path.join(data_dir, "peak_escalation_archive_2024_2026.tsv"), encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            X_tr.append([float(row[c]) for c in S3_COLS])
            Z_tr.append(float(row["feeder_queue_index"]))
            W_tr.append(float(row["manual_bay_load_index"]))
            A_tr.append(float(row["bypass_ratio"]))
            Y_tr.append(float(row["escalation_severity_pts"]))
    X_tr = np.asarray(X_tr, dtype=float)
    Z_tr = np.asarray(Z_tr, dtype=float)
    W_tr = np.asarray(W_tr, dtype=float)
    A_tr = np.asarray(A_tr, dtype=float)
    Y_tr = np.asarray(Y_tr, dtype=float)

    with open(os.path.join(data_dir, "maasvlakte_peak_dispatch_2027.json"), encoding="utf-8") as f:
        doc = json.load(f)
    te_X = {m: [] for m in MODULES}
    te_A = {m: [] for m in MODULES}
    for rec in doc["windows"]:
        m = rec["release_module"]
        te_X[m].append([float(rec[c]) for c in S3_COLS])
        te_A[m].append(float(rec["bypass_ratio"]))
    te = {m: (np.asarray(te_X[m], dtype=float), np.asarray(te_A[m], dtype=float)) for m in MODULES}

    lam = 5.0
    PhiX = poly2_features(X_tr)
    Phi1 = np.hstack([PhiX, A_tr[:, None], A_tr[:, None] * X_tr, Z_tr[:, None]])
    W_hat = Phi1 @ fit_ridge(Phi1, W_tr, lam)

    Phi2 = np.hstack([PhiX, A_tr[:, None], A_tr[:, None] * X_tr, W_hat[:, None]])
    w2 = fit_ridge(Phi2, Y_tr, lam)

    w_wx = fit_ridge(PhiX, W_tr, lam)
    ew_tr = PhiX @ w_wx
    Phi2_struct_tr = np.hstack([PhiX, A_tr[:, None], A_tr[:, None] * X_tr, ew_tr[:, None]])
    R_tr = Y_tr - Phi2_struct_tr @ w2
    R_tr = R_tr - float(np.mean(R_tr))
    sig_R = float(np.std(R_tr, ddof=Phi2.shape[1]))

    q_esc, ey = {}, {}
    for m in MODULES:
        Xm, Am = te[m]
        px_m = poly2_features(Xm)
        ew_m = px_m @ w_wx
        mu_m = np.hstack([px_m, Am[:, None], Am[:, None] * Xm, ew_m[:, None]]) @ w2
        ey[m] = float(np.mean(mu_m))
        q_esc[m] = float(np.mean(normal_sf(escape_thresh, mu_m, sig_R)))

    return {
        "q_esc": q_esc,
        "ey": ey,
        "tau0": float(w2[PhiX.shape[1]]),
        "beta_W": float(w2[-1]),
        "sig_R": sig_R,
    }


def main():
    ap = argparse.ArgumentParser(description="Rijnveld Vortex-ML v4.0 2027 Certification Pipeline")
    ap.add_argument("--data-dir", default="target", help="Directory containing MRGC-2027 archive files")
    ap.add_argument("--out-csv", default="rijnveld_maasvlakte_2027_predictions.csv", help="Output predictions CSV")
    args = ap.parse_args()

    params = load_ratified_parameters(args.data_dir)
    gains = load_firmware_gains(args.data_dir)
    surge_thresh = float(params[MODULES[0]]["surge_threshold_pts"])
    escape_thresh = float(params[MODULES[0]]["escape_threshold_pts"])
    alpha_casc = float(params[MODULES[0]]["cascade_multiplier_alpha"])
    ceiling = float(params[MODULES[0]]["annual_risk_ceiling_eur_m"])

    s1 = fit_invariant_surge_model(args.data_dir, gains, surge_thresh)
    s2 = fit_front_door_throttle_model(args.data_dir)
    s3 = fit_proximal_peak_model(args.data_dir, escape_thresh)

    rows = []
    for m in MODULES:
        p_rec = params[m]
        vol = int(p_rec["annual_block_volume_v_m"])
        p_s = s1["p_surge"][m]
        mu_s = s1["mean_score"][m]
        c_c = s2["c_ctrl"][m]
        q_e = s3["q_esc"][m]
        ey_p = s3["ey"][m]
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
            "expected_peak_severity_pts": f"{ey_p:.6f}",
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
    print(f"  Step 2: Front-Door beta_M={s2['beta_M']:.2f} | beta_A|M={s2['beta_A_given_M']:+.2f} | sig_M={s2['sig_m']:.4f}")
    print(f"  Step 3: Proximal tau0={s3['tau0']:+.2f} | beta_W={s3['beta_W']:+.2f} | sig_R={s3['sig_R']:.4f}")
    for r in rows:
        print(
            f"  {r['release_module']:15s} p_surge={float(r['p_surge_m']):.4f} (mean {float(r['expected_overload_score_pts']):.2f}) | "
            f"C_ctrl=EUR {float(r['c_ctrl_m_eur']):.2f} | q_esc={float(r['q_esc_m']):.4f} (E[Y]={float(r['expected_peak_severity_pts']):.2f}) | "
            f"R_m=EUR {float(r['composite_sla_risk_eur_m']):.3f}M -> {r['release_verdict']}"
        )
    print(f"Wrote predictions CSV: {args.out_csv}")


if __name__ == "__main__":
    main()
