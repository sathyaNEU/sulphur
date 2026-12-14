#!/usr/bin/env python3
"""task6/generator/verify.py -- Zero-shared-code independent verifier for Architecture 20.
Reads ONLY task6/target.zip, task6/golden.zip, and task6/submission.md (never imports
core.py, results.py, or world.py), recomputes all three statistical-learning steps from
scratch on its own independent code path, executes the shipped golden Python pipeline on
the unzipped archive, and asserts agreement across CSV, XLSX, and submission.md.
"""
import csv
import json
import math
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
from scipy import special, stats
from scipy.optimize import minimize

TASK_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
MODULES = ("Core-Sorting", "Cold-Chain", "Peak-Automated")
HUBS = ("Hub-Alkmaar", "Hub-Breda", "Hub-Zwolle", "Hub-Venlo", "Hub-Arnhem")
S1_COLS = (
    "intake_density", "conveyor_load", "parcel_mix_index", "diverter_duty",
    "motor_thermal_index", "belt_harmonic_index", "optical_skew_index",
    "drive_torque_index", "roller_drag_index",
    "lane_recirculation_idx", "buffer_utilization_idx", "routing_telemetry_idx",
)
S2_COLS = tuple(f"f{i:02d}" for i in range(1, 61))


def quad_design(X):
    n, d = X.shape
    out = [np.ones((n, 1)), X, X * X]
    for i in range(d):
        for j in range(i + 1, d):
            out.append((X[:, i] * X[:, j]).reshape(n, 1))
    return np.concatenate(out, axis=1)


def ridge_solve(A, y, alpha):
    p = A.shape[1]
    eye = np.eye(p) * alpha
    eye[0, 0] = 0.0
    return np.linalg.solve(A.T @ A + eye, A.T @ y)


def lasso_solve(X, y, lam, steps=70):
    n, d = X.shape
    mu = X.mean(axis=0)
    sd = X.std(axis=0) + 1e-12
    Z = (X - mu) / sd
    yc = y - y.mean()
    beta = np.zeros(d)
    resid = yc.copy()
    denom = np.sum(Z * Z, axis=0) / n
    for _ in range(steps):
        for j in range(d):
            if beta[j] != 0.0:
                resid += Z[:, j] * beta[j]
            c = float(Z[:, j] @ resid) / n
            if c > lam:
                beta[j] = (c - lam) / denom[j]
            elif c < -lam:
                beta[j] = (c + lam) / denom[j]
            else:
                beta[j] = 0.0
            if beta[j] != 0.0:
                resid -= Z[:, j] * beta[j]
    return beta / sd


def mlp_fit(X, y, h=28, reg=8e-5, seed=62062, iters=220):
    rng = np.random.default_rng(seed)
    n, d = X.shape
    xm, xs = X.mean(0), X.std(0) + 1e-8
    ym, ys = float(y.mean()), float(y.std()) + 1e-8
    Xn = (X - xm) / xs
    yn = (y - ym) / ys
    theta0 = np.concatenate([
        rng.normal(0.0, 1.0 / math.sqrt(d), d * h),
        np.zeros(h),
        rng.normal(0.0, 1.0 / math.sqrt(h), h),
        np.zeros(1),
    ])

    def obj(th):
        W1 = th[: d * h].reshape(d, h)
        b1 = th[d * h : d * h + h]
        w2 = th[d * h + h : d * h + 2 * h]
        b2 = th[-1]
        H = np.tanh(Xn @ W1 + b1)
        e = H @ w2 + b2 - yn
        val = 0.5 * float(np.mean(e * e)) + 0.5 * reg * (float(np.sum(W1 * W1)) + float(np.sum(w2 * w2)))
        de = e / n
        gw2 = H.T @ de + reg * w2
        gb2 = float(np.sum(de))
        gH = np.outer(de, w2) * (1.0 - H * H)
        gW1 = Xn.T @ gH + reg * W1
        gb1 = np.sum(gH, axis=0)
        return val, np.concatenate([gW1.ravel(), gb1, gw2, [gb2]])

    sol = minimize(obj, theta0, method="L-BFGS-B", jac=True, options={"maxiter": iters}).x
    W1 = sol[: d * h].reshape(d, h)
    b1 = sol[d * h : d * h + h]
    w2 = sol[d * h + h : d * h + 2 * h]
    b2 = sol[-1]
    return lambda Q: (np.tanh(((Q - xm) / xs) @ W1 + b1) @ w2 + b2) * ys + ym


def main():
    tzip = os.path.join(TASK_DIR, "target.zip")
    gzip = os.path.join(TASK_DIR, "golden.zip")
    assert os.path.exists(tzip), f"Missing {tzip}"
    assert os.path.exists(gzip), f"Missing {gzip}"

    work = tempfile.mkdtemp(prefix="task6-verify-")
    try:
        tdir = os.path.join(work, "target")
        gdir = os.path.join(work, "golden")
        os.makedirs(tdir)
        os.makedirs(gdir)
        with zipfile.ZipFile(tzip) as z:
            z.extractall(tdir)
        with zipfile.ZipFile(gzip) as z:
            z.extractall(gdir)

        # Load ratified params
        wb_p = openpyxl.load_workbook(os.path.join(tdir, "MRGC_2027_Parameters.xlsx"), data_only=True)
        rows_p = list(wb_p["RATIFIED_2027"].iter_rows(values_only=True))
        hdr = {h: i for i, h in enumerate(rows_p[0])}
        vols = {str(r[hdr["release_module"]]): float(r[hdr["annual_block_volume_v_m"]]) for r in rows_p[1:]}
        surge_t = float(rows_p[1][hdr["surge_threshold_pts"]])
        esc_t = float(rows_p[1][hdr["escape_threshold_pts"]])
        alpha_c = float(rows_p[1][hdr["cascade_multiplier_alpha"]])
        ceil = float(rows_p[1][hdr["annual_risk_ceiling_eur_m"]])
        wb_p.close()

        # Load calibration gains
        con = sqlite3.connect(os.path.join(tdir, "sensor_firmware_calibration_2024_2026.sqlite"))
        gains = {(h, c, fw): float(g) for h, c, fw, g in con.execute("SELECT hub_id, sensor_channel, firmware_ver, gain_multiplier FROM sensor_gains")}
        con.close()

        # Recompute Step 1 independently
        hmap = {h: i for i, h in enumerate(HUBS)}
        X1, y1, E1 = [], [], []
        with open(os.path.join(tdir, "hub_environment_training_2024_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                v = [float(row[c]) for c in S1_COLS]
                v[0] /= gains[(row["hub_id"], "intake_density", row["firmware_ver"])]
                v[1] /= gains[(row["hub_id"], "conveyor_load", row["firmware_ver"])]
                X1.append(v)
                y1.append(float(row["overload_score_pts"]))
                E1.append(hmap[row["hub_id"]])
        X1, y1, E1 = np.array(X1), np.array(y1), np.array(E1)
        P1 = quad_design(X1[:, :4])
        w1 = ridge_solve(P1, y1, 10.0)
        r1 = y1 - P1 @ w1
        s1_sig = float(np.std(r1, ddof=P1.shape[1]))
        f_inv = float(stats.f_oneway(*[r1[E1 == e] for e in range(5)]).statistic)
        assert f_inv < 2.5, f"Step 1 invariant ANOVA too high: {f_inv}"

        te1 = {m: [] for m in MODULES}
        with open(os.path.join(tdir, "maasvlakte_shift_features_2027.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                te1[row["release_module"]].append([float(row[c]) for c in S1_COLS[:4]])
        p_surge, mean_s = {}, {}
        for m in MODULES:
            mu = quad_design(np.array(te1[m])) @ w1
            mean_s[m] = float(np.mean(mu))
            p_surge[m] = float(np.mean(0.5 * special.erfc((surge_t - mu) / (s1_sig * math.sqrt(2.0)))))

        # Recompute Step 2 independently
        X2, A2, Y2 = [], [], []
        with open(os.path.join(tdir, "throttle_dispatch_history_2024_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                X2.append([float(row[c]) for c in S2_COLS])
                A2.append(float(row["throttle_dial"]))
                Y2.append(float(row["unit_cost_eur"]))
        X2, A2, Y2 = np.array(X2), np.array(A2), np.array(Y2)
        wa = lasso_solve(X2, A2, 0.032)
        wy = lasso_solve(X2, Y2, 0.45)
        sel = np.where((np.abs(wa) > 1e-3) | (np.abs(wy) > 1e-2))[0]
        assert list(sel) == list(range(10)), f"PDS selection mismatch: {sel}"
        P2 = quad_design(X2[:, sel])
        mh, eh = np.zeros(len(Y2)), np.zeros(len(Y2))
        for fold in range(5):
            iv = np.arange(fold, len(Y2), 5)
            it = np.setdiff1d(np.arange(len(Y2)), iv)
            mh[iv] = P2[iv] @ ridge_solve(P2[it], Y2[it], 5.0)
            eh[iv] = P2[iv] @ ridge_solve(P2[it], A2[it], 5.0)
        ar, yr = A2 - eh, Y2 - mh
        tau = np.linalg.lstsq(np.column_stack([ar, ar * X2[:, 0], ar * X2[:, 1]]), yr, rcond=None)[0]
        wm, we = ridge_solve(P2, Y2, 5.0), ridge_solve(P2, A2, 5.0)
        te2 = {m: ([], []) for m in MODULES}
        with open(os.path.join(tdir, "maasvlakte_throttle_schedule_2027.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                te2[row["release_module"]][0].append([float(row[c]) for c in S2_COLS])
                te2[row["release_module"]][1].append(float(row["throttle_dial"]))
        c_ctrl = {}
        for m in MODULES:
            Xm, Am = np.array(te2[m][0]), np.array(te2[m][1])
            Pm = quad_design(Xm[:, sel])
            pred = Pm @ wm + (tau[0] + tau[1] * Xm[:, 0] + tau[2] * Xm[:, 1]) * (Am - Pm @ we)
            c_ctrl[m] = float(np.mean(pred))

        # Recompute Step 3 independently
        yp, uc, yn = [], [], []
        with open(os.path.join(tdir, "queue_dynamics_trajectories_2024_2026.tsv"), encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                yp.append(float(row["backlog_index_t"]))
                uc.append(float(row["intake_pressure_u"]))
                yn.append(float(row["backlog_index_next"]))
        Z3 = np.column_stack([yp, uc])
        yn = np.array(yn)
        fn3 = mlp_fit(Z3, yn, h=28, reg=8e-5, seed=62062, iters=220)
        sig3 = float(np.std(yn - fn3(Z3), ddof=1))
        scheds = json.load(open(os.path.join(tdir, "maasvlakte_peak_schedules_2027.json"), encoding="utf-8"))["schedules"]
        grid = np.linspace(-8.0, 96.0, 417)
        q_esc, ey30 = {}, {}
        for m in MODULES:
            qs, es = [], []
            for sc in [s for s in scheds if s["release_module"] == m]:
                p = np.zeros_like(grid)
                p[np.argmin(np.abs(grid - float(sc["initial_backlog_y0"])))] = 1.0
                for u_t in sc["hourly_pressure_u"]:
                    mu_g = fn3(np.column_stack([grid, np.full_like(grid, float(u_t))]))
                    K = np.exp(-0.5 * ((grid[:, None] - mu_g[None, :]) / sig3) ** 2)
                    K /= K.sum(axis=0, keepdims=True)
                    p = K @ p
                es.append(float(np.sum(grid * p)))
                qs.append(float(np.sum(p[grid > esc_t])))
            ey30[m] = float(np.mean(es))
            q_esc[m] = float(np.mean(qs))

        R_m = {m: (vols[m] / 1e6) * p_surge[m] * c_ctrl[m] * (1.0 + alpha_c * q_esc[m]) for m in MODULES}
        deploy = [m for m in MODULES if R_m[m] < ceil]
        assert deploy == ["Cold-Chain"], f"Unexpected deploy call: {deploy} ({R_m})"

        # Execute shipped golden Python pipeline on unzipped target/
        run_csv = os.path.join(work, "verify_out.csv")
        env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        r = subprocess.run(
            [sys.executable, os.path.join(gdir, "rijnveld_vortex_ml_pipeline.py"), "--data-dir", tdir, "--out-csv", run_csv],
            capture_output=True, text=True, check=True, env=env,
        )
        assert open(run_csv, "rb").read() == open(os.path.join(gdir, "rijnveld_maasvlakte_2027_predictions.csv"), "rb").read(), \
            "Executed pipeline CSV differs from shipped golden CSV!"

        # Compare CSV & submission.md against independent recomputation
        csv_rows = {row["release_module"]: row for row in csv.DictReader(open(run_csv, encoding="utf-8"))}
        sub = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
        for m in MODULES:
            assert abs(float(csv_rows[m]["p_surge_2027"]) - p_surge[m]) < 1e-5, m
            assert abs(float(csv_rows[m]["c_ctrl_eur_2027"]) - c_ctrl[m]) < 1e-4, m
            assert abs(float(csv_rows[m]["q_esc_2027"]) - q_esc[m]) < 1e-5, m
            assert abs(float(csv_rows[m]["composite_sla_risk_eur_m"]) - R_m[m]) < 1e-5, m
            assert f"{R_m[m]:.3f}" in sub, f"R_m for {m} ({R_m[m]:.3f}) missing from submission.md"
            assert f"{c_ctrl[m]:.2f}" in sub, f"C_ctrl for {m} ({c_ctrl[m]:.2f}) missing from submission.md"

        # Check golden XLSX has 5 domain-native sheets
        wb_g = openpyxl.load_workbook(os.path.join(gdir, "rijnveld_vortex_v4_release_audit.xlsx"), data_only=False)
        assert wb_g.sheetnames == ["Release Decision", "OOD Surge Model", "Throttle Cost Model", "Queue Rollout Model", "Model Diagnostics"], \
            f"Unexpected sheets: {wb_g.sheetnames}"
        wb_g.close()

        print("VERIFY PASS (Architecture 20 independent recomputation + standalone pipeline execution):")
        for m in MODULES:
            print(f"  {m:16s} p={p_surge[m]:.4f} C=EUR {c_ctrl[m]:.2f} q={q_esc[m]:.4f} E[Y30]={ey30[m]:.2f} R=EUR {R_m[m]:.3f}M -> {'Deploy' if R_m[m] < ceil else 'Hold'}")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
