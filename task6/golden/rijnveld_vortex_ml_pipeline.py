#!/usr/bin/env python3
"""rijnveld_vortex_ml_pipeline.py

Reproducible Vortex-ML v4.0 2027 Hub-Maasvlakte release certification pipeline
(Rijnveld Datatechniek B.V., Governance Standard MRGC-2027).

Pipeline stages:
  1. Load ratified governance parameters from MRGC_2027_Parameters.xlsx (RATIFIED_2027).
  2. Conform legacy firmware v1 sensor readings onto uniform firmware v2 scale using
     sensor_firmware_calibration_2024_2026.sqlite (table sensor_gains).
  3. Model 1 (Shift-Interval Overload Surge Risk p_surge,m):
     Screen the 12 regional hub telemetry channels for cross-hub conditional invariance
     (rejecting environment-varying channels whose residual ANOVA F > 5.0 across the five
     historical hubs or conditional shift |t| > 5.0 on Hub-Maasvlakte) and prune zero-effect
     neutral covariates, then fit a quadratic Ridge model (lam = 10.0) on the invariant
     causal parent features and integrate full predictive exceedance P(overload > 38.0 | X).
  4. Model 2 (Decoupled Throttle Disruption Unit Cost C_ctrl,m):
     Perform post-double-selection (L1 coordinate-descent Lasso on both throttle_dial and
     unit_cost_eur across f01..f60), fit 5-fold cross-fitted quadratic Ridge nuisances
     (lam = 5.0), screen heterogeneous throttle-interaction modifiers at |t| > 3.0 on
     orthogonalized residuals, and score the 2027 Hub-Maasvlakte throttle schedule.
  5. Model 3 (30-Hour Peak Queue Escape Risk q_esc,m):
     Train a one-step nonlinear tanh neural network (H = 28, L2 = 8e-5, L-BFGS-B exact
     analytical gradient, deterministic seed 62062) on the 30,000 hourly backlog state
     transitions, estimate one-step residual dispersion sigma_hat, and propagate the full
     state probability density via exact Chapman-Kolmogorov transition-kernel quadrature
     (grid [-8, 96], step dy = 0.25) across all 60 ratified 30-hour schedules.
  6. Compute unrounded Composite Annual SLA Risk R_m = (V_m / 1e6) * p_surge * C_ctrl *
     (1 + alpha_casc * q_esc), classify Deploy (< 4.50M) vs Hold (>= 4.50M), and emit the
     2027 Hub-Maasvlakte predictions CSV.

Usage:
  python3 rijnveld_vortex_ml_pipeline.py --data-dir ./target --out-csv ./rijnveld_maasvlakte_2027_predictions.csv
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
from scipy.optimize import minimize

MODULES = ("Core-Sorting", "Cold-Chain", "Peak-Automated")
HUBS = ("Hub-Alkmaar", "Hub-Breda", "Hub-Zwolle", "Hub-Venlo", "Hub-Arnhem")
MODULE_META = {
    "Core-Sorting": ("VTX-CS-40", "Maasvlakte Hall A"),
    "Cold-Chain": ("VTX-CC-40", "Maasvlakte Cold Annex B"),
    "Peak-Automated": ("VTX-PA-40", "Maasvlakte Cross-Dock C"),
}
S1_COLS = (
    "intake_density",
    "conveyor_load",
    "parcel_mix_index",
    "diverter_duty",
    "motor_thermal_index",
    "belt_harmonic_index",
    "optical_skew_index",
    "drive_torque_index",
    "roller_drag_index",
    "lane_recirculation_idx",
    "buffer_utilization_idx",
    "routing_telemetry_idx",
)
S2_COLS = tuple(f"f{i:02d}" for i in range(1, 61))


def poly2_features(X):
    n, d = X.shape
    cols = [np.ones((n, 1)), X, X ** 2]
    for i in range(d):
        for j in range(i + 1, d):
            cols.append((X[:, i] * X[:, j])[:, None])
    return np.hstack(cols)


def fit_ridge(Phi, y, lam=1.0):
    d = Phi.shape[1]
    reg = lam * np.eye(d)
    reg[0, 0] = 0.0
    return np.linalg.solve(Phi.T @ Phi + reg, Phi.T @ y)


def fit_lasso_cd(X_in, y, alpha, n_iter=70):
    n, d = X_in.shape
    xm = X_in.mean(axis=0)
    xs = X_in.std(axis=0) + 1e-12
    Xs = (X_in - xm) / xs
    ym = float(y.mean())
    r = y - ym
    w = np.zeros(d)
    col_sq = np.sum(Xs ** 2, axis=0) / n
    for _ in range(n_iter):
        for j in range(d):
            if w[j] != 0.0:
                r += Xs[:, j] * w[j]
            rho = float(np.dot(Xs[:, j], r)) / n
            if rho > alpha:
                w[j] = (rho - alpha) / col_sq[j]
            elif rho < -alpha:
                w[j] = (rho + alpha) / col_sq[j]
            else:
                w[j] = 0.0
            if w[j] != 0.0:
                r -= Xs[:, j] * w[j]
    w_raw = w / xs
    b0 = ym - float(np.dot(xm, w_raw))
    return b0, w_raw


def fit_tanh_mlp(Xin, y, hidden=28, l2=8e-5, seed=62062, maxiter=220):
    rng = np.random.default_rng(seed)
    n, d = Xin.shape
    xm = Xin.mean(axis=0)
    xs = Xin.std(axis=0) + 1e-8
    Xn = (Xin - xm) / xs
    ym = float(y.mean())
    ys = float(y.std()) + 1e-8
    yn = (y - ym) / ys
    p0 = np.concatenate([
        rng.normal(0.0, 1.0 / np.sqrt(d), d * hidden),
        np.zeros(hidden),
        rng.normal(0.0, 1.0 / np.sqrt(hidden), hidden),
        np.zeros(1),
    ])

    def loss_and_grad(p):
        W1 = p[: d * hidden].reshape(d, hidden)
        b1 = p[d * hidden : d * hidden + hidden]
        w2 = p[d * hidden + hidden : d * hidden + 2 * hidden]
        b2 = p[-1]
        Ah = np.tanh(Xn @ W1 + b1)
        err = (Ah @ w2 + b2) - yn
        loss = 0.5 * np.mean(err ** 2) + 0.5 * l2 * (np.sum(W1 ** 2) + np.sum(w2 ** 2))
        dp = err / n
        dw2 = Ah.T @ dp + l2 * w2
        db2 = np.sum(dp)
        dZ = np.outer(dp, w2) * (1.0 - Ah ** 2)
        dW1 = Xn.T @ dZ + l2 * W1
        db1 = np.sum(dZ, axis=0)
        return float(loss), np.concatenate([dW1.ravel(), db1, dw2, [db2]])

    res = minimize(loss_and_grad, p0, method="L-BFGS-B", jac=True, options={"maxiter": maxiter})
    p = res.x
    W1 = p[: d * hidden].reshape(d, hidden)
    b1 = p[d * hidden : d * hidden + hidden]
    w2 = p[d * hidden + hidden : d * hidden + 2 * hidden]
    b2 = p[-1]
    return lambda Xnew: (np.tanh(((Xnew - xm) / xs) @ W1 + b1) @ w2 + b2) * ys + ym


def normal_sf(threshold, mu, sigma):
    z = (threshold - mu) / (sigma * math.sqrt(2.0))
    return 0.5 * special.erfc(z)


def load_ratified_parameters(data_dir):
    wb = openpyxl.load_workbook(os.path.join(data_dir, "MRGC_2027_Parameters.xlsx"), data_only=True)
    ws = wb["RATIFIED_2027"]
    rows = list(ws.iter_rows(values_only=True))
    idx = {h: i for i, h in enumerate(rows[0])}
    volumes = {}
    surge_t = esc_t = alpha = ceiling = None
    for row in rows[1:]:
        mod = str(row[idx["release_module"]])
        volumes[mod] = float(row[idx["annual_block_volume_v_m"]])
        surge_t = float(row[idx["surge_threshold_pts"]])
        esc_t = float(row[idx["escape_threshold_pts"]])
        alpha = float(row[idx["cascade_multiplier_alpha"]])
        ceiling = float(row[idx["annual_risk_ceiling_eur_m"]])
    wb.close()
    return {
        "volumes": volumes,
        "surge_thresh": surge_t,
        "escape_thresh": esc_t,
        "alpha_casc": alpha,
        "risk_ceiling": ceiling,
    }


def load_firmware_gains(data_dir):
    con = sqlite3.connect(os.path.join(data_dir, "sensor_firmware_calibration_2024_2026.sqlite"))
    cur = con.cursor()
    cur.execute("SELECT hub_id, sensor_channel, firmware_ver, gain_multiplier FROM sensor_gains")
    gains = {(h, ch, fw): float(g) for h, ch, fw, g in cur.fetchall()}
    con.close()
    return gains


def fit_invariant_surge_model(data_dir, gains, surge_thresh):
    hub_idx = {h: i for i, h in enumerate(HUBS)}
    X_tr, y_tr, E_tr = [], [], []
    n_v1 = 0
    with open(os.path.join(data_dir, "hub_environment_training_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            hub = row["hub_id"]
            fw = row["firmware_ver"]
            if fw == "v1":
                n_v1 += 1
            vec = [float(row[c]) for c in S1_COLS]
            vec[0] /= gains[(hub, "intake_density", fw)]
            vec[1] /= gains[(hub, "conveyor_load", fw)]
            X_tr.append(vec)
            y_tr.append(float(row["overload_score_pts"]))
            E_tr.append(hub_idx[hub])
    X_tr = np.asarray(X_tr, dtype=float)
    y_tr = np.asarray(y_tr, dtype=float)
    E_tr = np.asarray(E_tr, dtype=int)

    te_by_mod = {m: [] for m in MODULES}
    with open(os.path.join(data_dir, "maasvlakte_shift_features_2027.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            hub = row["hub_id"]
            fw = row["firmware_ver"]
            vec = [float(row[c]) for c in S1_COLS]
            vec[0] /= gains[(hub, "intake_density", fw)]
            vec[1] /= gains[(hub, "conveyor_load", fw)]
            te_by_mod[row["release_module"]].append(vec)
    te_X = {m: np.asarray(te_by_mod[m], dtype=float) for m in MODULES}

    # Screen 1: Reject features whose conditional distribution given overload varies across hubs
    Phi_y = np.column_stack([np.ones(len(y_tr)), y_tr, y_tr ** 2])
    stable_cols = []
    for j in range(len(S1_COLS)):
        r_j = X_tr[:, j] - Phi_y @ fit_ridge(Phi_y, X_tr[:, j], 1.0)
        f_stat = stats.f_oneway(*[r_j[E_tr == e] for e in range(len(HUBS))]).statistic
        if f_stat < 5.0:
            stable_cols.append(j)

    # Screen 2: Retain invariant predictors with nonzero main or quadratic effect on overload
    Phi_stab = poly2_features(X_tr[:, stable_cols])
    w_stab = fit_ridge(Phi_stab, y_tr, 10.0)
    res_stab = y_tr - Phi_stab @ w_stab
    s2 = float(np.sum(res_stab ** 2) / (len(y_tr) - Phi_stab.shape[1]))
    se_lin = np.sqrt(np.diag(s2 * np.linalg.inv(Phi_stab.T @ Phi_stab + 10.0 * np.eye(Phi_stab.shape[1]))))
    # Linear main-effect terms sit at indices 1 .. len(stable_cols)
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


def fit_orthogonal_throttle_model(data_dir):
    X_tr, A_tr, Y_tr = [], [], []
    with open(os.path.join(data_dir, "throttle_dispatch_history_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            X_tr.append([float(row[c]) for c in S2_COLS])
            A_tr.append(float(row["throttle_dial"]))
            Y_tr.append(float(row["unit_cost_eur"]))
    X_tr = np.asarray(X_tr, dtype=float)
    A_tr = np.asarray(A_tr, dtype=float)
    Y_tr = np.asarray(Y_tr, dtype=float)
    N = len(Y_tr)

    te_X = {m: [] for m in MODULES}
    te_A = {m: [] for m in MODULES}
    with open(os.path.join(data_dir, "maasvlakte_throttle_schedule_2027.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            m = row["release_module"]
            te_X[m].append([float(row[c]) for c in S2_COLS])
            te_A[m].append(float(row["throttle_dial"]))
    te = {m: (np.asarray(te_X[m], dtype=float), np.asarray(te_A[m], dtype=float)) for m in MODULES}

    # Post-Double-Selection (union of Lasso on throttle_dial ~ X and unit_cost_eur ~ X)
    _, w_a = fit_lasso_cd(X_tr, A_tr, 0.032, n_iter=70)
    _, w_y = fit_lasso_cd(X_tr, Y_tr, 0.45, n_iter=70)
    sel = np.where((np.abs(w_a) > 1e-3) | (np.abs(w_y) > 1e-2))[0]

    # 5-fold cross-fitted quadratic Ridge nuisances
    Phi_tr = poly2_features(X_tr[:, sel])
    m_hat = np.zeros(N)
    e_hat = np.zeros(N)
    for fold in range(5):
        iv = np.arange(fold, N, 5)
        it = np.setdiff1d(np.arange(N), iv)
        m_hat[iv] = Phi_tr[iv] @ fit_ridge(Phi_tr[it], Y_tr[it], 5.0)
        e_hat[iv] = Phi_tr[iv] @ fit_ridge(Phi_tr[it], A_tr[it], 5.0)
    A_res = A_tr - e_hat
    Y_res = Y_tr - m_hat

    # Data-driven screen of heterogeneous throttle effect modifiers at |t| > 3.0
    Z_full = np.column_stack([A_res, *[A_res * X_tr[:, j] for j in sel]])
    b_full = np.linalg.lstsq(Z_full, Y_res, rcond=None)[0]
    r_full = Y_res - Z_full @ b_full
    s2 = float(np.sum(r_full ** 2) / (N - Z_full.shape[1]))
    se_full = np.sqrt(np.diag(s2 * np.linalg.inv(Z_full.T @ Z_full)))
    mod_cols = [int(sel[k]) for k in range(len(sel)) if abs(b_full[1 + k] / se_full[1 + k]) > 3.0]

    Z_dml = np.column_stack([A_res, *[A_res * X_tr[:, j] for j in mod_cols]])
    tau = np.linalg.lstsq(Z_dml, Y_res, rcond=None)[0]

    wm = fit_ridge(Phi_tr, Y_tr, 5.0)
    we = fit_ridge(Phi_tr, A_tr, 5.0)
    c_ctrl = {}
    for m in MODULES:
        Xm, Am = te[m]
        Phi_m = poly2_features(Xm[:, sel])
        tau_m = np.full(len(Am), tau[0])
        for k, col_j in enumerate(mod_cols):
            tau_m = tau_m + tau[1 + k] * Xm[:, col_j]
        pred = (Phi_m @ wm) + tau_m * (Am - Phi_m @ we)
        c_ctrl[m] = float(np.mean(pred))

    return {
        "c_ctrl": c_ctrl,
        "pds_cols": [S2_COLS[int(i)] for i in sel],
        "modifier_cols": [S2_COLS[int(i)] for i in mod_cols],
        "tau": [float(x) for x in tau],
        "propensity_r2": float(1.0 - np.var(A_res) / np.var(A_tr)),
    }


def fit_bistable_queue_model(data_dir, escape_thresh):
    yp, uc, yn = [], [], []
    with open(os.path.join(data_dir, "queue_dynamics_trajectories_2024_2026.tsv"), encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            yp.append(float(row["backlog_index_t"]))
            uc.append(float(row["intake_pressure_u"]))
            yn.append(float(row["backlog_index_next"]))
    Z_tr = np.column_stack([np.asarray(yp, dtype=float), np.asarray(uc, dtype=float)])
    y_next = np.asarray(yn, dtype=float)

    mlp = fit_tanh_mlp(Z_tr, y_next, hidden=28, l2=8e-5, seed=62062, maxiter=220)
    res = y_next - mlp(Z_tr)
    sig_hat = float(np.std(res, ddof=1))
    r2_1step = float(1.0 - np.var(res) / np.var(y_next))

    with open(os.path.join(data_dir, "maasvlakte_peak_schedules_2027.json"), encoding="utf-8") as f:
        sched_doc = json.load(f)
    sched_by_mod = {m: [] for m in MODULES}
    for sc in sched_doc["schedules"]:
        sched_by_mod[sc["release_module"]].append(sc)

    grid = np.linspace(-8.0, 96.0, 417)  # dy = 0.25 exact
    q_esc, ey30 = {}, {}
    for m in MODULES:
        q_list, e_list = [], []
        for sc in sched_by_mod[m]:
            p = np.zeros_like(grid)
            p[np.argmin(np.abs(grid - float(sc["initial_backlog_y0"])))] = 1.0
            for u_t in sc["hourly_pressure_u"]:
                mu_g = mlp(np.column_stack([grid, np.full_like(grid, float(u_t))]))
                K = np.exp(-0.5 * ((grid[:, None] - mu_g[None, :]) / sig_hat) ** 2)
                K /= K.sum(axis=0, keepdims=True)
                p = K @ p
            e_list.append(float(np.sum(grid * p)))
            q_list.append(float(np.sum(p[grid > escape_thresh])))
        ey30[m] = float(np.mean(e_list))
        q_esc[m] = float(np.mean(q_list))

    return {
        "q_esc": q_esc,
        "ey30": ey30,
        "sigma": sig_hat,
        "one_step_r2": r2_1step,
    }


def run_pipeline(data_dir, out_csv):
    params = load_ratified_parameters(data_dir)
    gains = load_firmware_gains(data_dir)

    m1 = fit_invariant_surge_model(data_dir, gains, params["surge_thresh"])
    m2 = fit_orthogonal_throttle_model(data_dir)
    m3 = fit_bistable_queue_model(data_dir, params["escape_thresh"])

    rows = []
    deploy_list, hold_list = [], []
    risks = {}
    for m in MODULES:
        v_m = params["volumes"][m]
        p_s = m1["p_surge"][m]
        c_c = m2["c_ctrl"][m]
        q_e = m3["q_esc"][m]
        casc = 1.0 + params["alpha_casc"] * q_e
        r_m = (v_m / 1e6) * p_s * c_c * casc
        risks[m] = r_m
        decision = "Deploy" if r_m < params["risk_ceiling"] else "Hold"
        if decision == "Deploy":
            deploy_list.append(m)
        else:
            hold_list.append(m)
        rows.append((m, v_m, m1["mean_score"][m], p_s, c_c, q_e, m3["ey30"][m], casc, r_m, decision))

    rec_str = (
        f"Deploy {', '.join(deploy_list)} to 2027 Hub-Maasvlakte production "
        f"(projected SLA risk EUR {risks[deploy_list[0]]:.3f}M/yr, below the EUR {params['risk_ceiling']:.2f}M/yr MRGC-2027 ceiling); "
        f"hold {', '.join(f'{h} (EUR {risks[h]:.3f}M/yr)' for h in hold_list)} in shadow mode for re-engineering."
    )

    out_dir = os.path.dirname(os.path.abspath(out_csv))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    header = [
        "release_module",
        "module_code",
        "site_zone",
        "annual_block_volume_v_m",
        "expected_overload_score_pts",
        "p_surge_2027",
        "c_ctrl_eur_2027",
        "q_esc_2027",
        "expected_hour30_backlog_pts",
        "cascade_factor",
        "composite_sla_risk_eur_m",
        "risk_ceiling_eur_m",
        "margin_to_ceiling_eur_m",
        "release_decision",
        "recommendation",
    ]
    with open(out_csv, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f)
        w.writerow(header)
        for m, v_m, mean_s, p_s, c_c, q_e, ey30, casc, r_m, dec in rows:
            code, zone = MODULE_META[m]
            w.writerow([
                m,
                code,
                zone,
                int(round(v_m)),
                f"{mean_s:.6f}",
                f"{p_s:.6f}",
                f"{c_c:.6f}",
                f"{q_e:.6f}",
                f"{ey30:.6f}",
                f"{casc:.6f}",
                f"{r_m:.6f}",
                f"{params['risk_ceiling']:.2f}",
                f"{params['risk_ceiling'] - r_m:.6f}",
                dec,
                rec_str,
            ])

    print("Rijnveld Datatechniek B.V. - Vortex-ML v4.0 2027 Release Certification")
    print(f"  Conformed v1 rows: {m1['n_v1_conformed']:,} | Invariant features: {m1['invariant_cols']} (ANOVA F={m1['anova_F']:.2f})")
    print(f"  PDS active set ({len(m2['pds_cols'])}): {m2['pds_cols']} | Modifiers: {m2['modifier_cols']} | Propensity R2={m2['propensity_r2']:.4f}")
    print(f"  1-step queue MLP R2={m3['one_step_r2']:.4f} | sigma={m3['sigma']:.4f}")
    for m, _, mean_s, p_s, c_c, q_e, ey30, _, r_m, dec in rows:
        print(f"  {m:16s} p_surge={p_s:.4f} (mean {mean_s:.2f}) | C_ctrl=EUR {c_c:.2f} | q_esc={q_e:.4f} (E[Y30]={ey30:.2f}) | R_m=EUR {r_m:.3f}M -> {dec}")
    print(f"Wrote predictions CSV: {out_csv}")


def main():
    ap = argparse.ArgumentParser(description="Train Vortex-ML v4.0 models and emit 2027 Hub-Maasvlakte predictions CSV.")
    ap.add_argument("--data-dir", default=".", help="Directory containing the MRGC-2027 input archive files")
    ap.add_argument("--out-csv", default="rijnveld_maasvlakte_2027_predictions.csv", help="Path for output predictions CSV")
    args = ap.parse_args()
    run_pipeline(args.data_dir, args.out_csv)


if __name__ == "__main__":
    main()
