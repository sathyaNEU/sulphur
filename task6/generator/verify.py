#!/usr/bin/env python3
"""task6/generator/verify.py -- Zero-shared-code independent verifier for Architecture 22.
Reads ONLY task6/target.zip, task6/golden.zip, and task6/submission.md (never imports
core.py, results.py, or world.py), recomputes all three statistical-learning steps from scratch
on its own independent code path, executes the shipped golden Python pipeline via python3 -I
on the unzipped archive, and asserts agreement across CSV, XLSX, and submission.md.
"""
import csv
import json
import math
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
from scipy import optimize, special, stats

TASK_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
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


def quad_design(X):
    n, d = X.shape
    out = [np.ones((n, 1)), X]
    for i in range(d):
        for j in range(i, d):
            out.append((X[:, i] * X[:, j]).reshape(n, 1))
    return np.concatenate(out, axis=1)


def ridge_solve(A, y, alpha, w=None):
    p = A.shape[1]
    eye = np.eye(p) * alpha
    eye[0, 0] = 0.0
    if w is None:
        return np.linalg.solve(A.T @ A + eye, A.T @ y)
    Aw = A * w[:, None]
    return np.linalg.solve(Aw.T @ A + eye, Aw.T @ y)


def pb_ge(p_mat, k_req):
    n, kt = p_mat.shape
    dp = np.zeros((n, kt + 1))
    dp[:, 0] = 1.0
    for k in range(kt):
        pk = p_mat[:, k:k + 1]
        nxt = np.zeros_like(dp)
        nxt[:, 0] = dp[:, 0] * (1.0 - pk[:, 0])
        nxt[:, 1:] = dp[:, 1:] * (1.0 - pk) + dp[:, :-1] * pk
        dp = nxt
    return np.sum(dp[:, k_req:], axis=1)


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
        dev_t = float(rows_p[1][hdr["lane_deviation_threshold_pts"]])
        k_min = int(rows_p[1][hdr["min_simultaneous_breach_lanes"]])
        alpha_c = float(rows_p[1][hdr["cascade_multiplier_alpha"]])
        ceil = float(rows_p[1][hdr["annual_risk_ceiling_eur_m"]])
        wb_p.close()

        # Load calibration gains
        con = sqlite3.connect(os.path.join(tdir, "sensor_firmware_calibration_2024_2026.sqlite"))
        gains = {
            (h, c, fw): float(g)
            for h, c, fw, g in con.execute("SELECT hub_id, sensor_channel, firmware_ver, gain_multiplier FROM sensor_gains")
        }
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

        # Recompute Step 2 independently (Multi-Hub Latent-Regime Prior-Shift EM)
        X2, Y2, E2 = [], [], []
        with open(os.path.join(tdir, "dispatch_telemetry_history_2024_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                X2.append([float(row[c]) for c in S2_COLS])
                Y2.append(float(row["unit_cost_eur"]))
                E2.append(hmap[row["hub_id"]])
        X2, Y2, E2 = np.array(X2), np.array(Y2), np.array(E2)
        P2 = quad_design(X2)
        res0 = Y2 - P2 @ ridge_solve(P2, Y2, 10.0)
        resp2 = np.clip(special.expit(res0 / max(float(np.std(res0)), 1e-6)), 0.05, 0.95)
        for _ in range(75):
            pis = np.clip([float(np.mean(resp2[E2 == e])) for e in range(5)], 0.01, 0.99)
            w0, w1_r = 1.0 - resp2, resp2
            n0, n1 = float(np.sum(w0)), float(np.sum(w1_r))
            m0 = np.sum(w0[:, None] * X2, 0) / n0
            m1 = np.sum(w1_r[:, None] * X2, 0) / n1
            C0 = ((X2 - m0).T * w0) @ (X2 - m0) / n0 + 1e-4 * np.eye(X2.shape[1])
            C1 = ((X2 - m1).T * w1_r) @ (X2 - m1) / n1 + 1e-4 * np.eye(X2.shape[1])
            b0 = ridge_solve(P2, Y2, 10.0, w=w0)
            b1 = ridge_solve(P2, Y2, 10.0, w=w1_r)
            rr0, rr1 = Y2 - P2 @ b0, Y2 - P2 @ b1
            s0 = math.sqrt(float(np.sum(w0 * rr0 * rr0)) / n0)
            s1 = math.sqrt(float(np.sum(w1_r * rr1 * rr1)) / n1)
            pr_row = pis[E2]
            lp0 = np.log(1.0 - pr_row) + stats.multivariate_normal.logpdf(X2, m0, C0) + stats.norm.logpdf(rr0, 0.0, s0)
            lp1 = np.log(pr_row) + stats.multivariate_normal.logpdf(X2, m1, C1) + stats.norm.logpdf(rr1, 0.0, s1)
            resp2 = special.expit(np.clip(lp1 - lp0, -30.0, 30.0))
        if np.sum(resp2 * Y2) / np.sum(resp2) < np.sum((1.0 - resp2) * Y2) / np.sum(1.0 - resp2):
            m0, m1 = m1, m0
            C0, C1 = C1, C0
            b0, b1 = b1, b0

        te2 = {m: [] for m in MODULES}
        with open(os.path.join(tdir, "maasvlakte_dispatch_plan_2027.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                te2[row["release_module"]].append([float(row[c]) for c in S2_COLS])
        c_ctrl = {}
        for m in MODULES:
            Xm = np.array(te2[m])
            Pm = quad_design(Xm)
            l0 = stats.multivariate_normal.logpdf(Xm, m0, C0)
            l1 = stats.multivariate_normal.logpdf(Xm, m1, C1)
            pim = 0.5
            for _ in range(90):
                gm = special.expit(np.clip(math.log(pim / (1.0 - pim)) + l1 - l0, -30.0, 30.0))
                pim = float(np.clip(np.mean(gm), 0.001, 0.999))
            gm = special.expit(np.clip(math.log(pim / (1.0 - pim)) + l1 - l0, -30.0, 30.0))
            c_ctrl[m] = float(np.mean((1.0 - gm) * (Pm @ b0) + gm * (Pm @ b1)))

        # Recompute Step 3 independently (Covariate-Gated Shared-Volatility 5-to-12-Lane Copula)
        worder, wmap = [], {}
        with open(os.path.join(tdir, "peak_lane_archive_2024_2026.tsv"), encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                wid = row["window_id"]
                if wid not in wmap:
                    worder.append(wid)
                    wmap[wid] = ([float(row["k01"]), float(row["k02"])], [])
                wmap[wid][1].append((int(row["lane_id"]), [float(row[c]) for c in S3_COLS], float(row["lane_deviation_pts"])))
        nw = len(worder)
        kh = len(wmap[worder[0]][1])
        W3 = np.empty((nw, 2))
        X3 = np.empty((nw, kh, 4))
        Y3 = np.empty((nw, kh))
        for t, wid in enumerate(worder):
            W3[t] = wmap[wid][0]
            for k, (_, xf, yf) in enumerate(sorted(wmap[wid][1], key=lambda z: z[0])):
                X3[t, k] = xf
                Y3[t, k] = yf
        w3_mu = ridge_solve(quad_design(X3.reshape(-1, 4)), Y3.reshape(-1), 5.0)
        res3 = Y3 - (quad_design(X3.reshape(-1, 4)) @ w3_mu).reshape(nw, kh)
        ss3 = np.sum(res3 ** 2, axis=1)
        Pw3 = quad_design(W3)
        pw3 = Pw3.shape[1]
        sgs = np.geomspace(2.2, 42.0, 2)
        lp = -kh * np.log(sgs)[None, :] - ss3[:, None] / (2.0 * (sgs ** 2)[None, :])
        r3 = np.exp(lp - lp.max(axis=1, keepdims=True))
        r3 /= r3.sum(axis=1, keepdims=True)
        Wg = np.zeros((pw3, 2))
        pen3 = np.full((pw3, 2), 2.0)
        pen3[0, :] = 0.0
        for _ in range(55):
            sgs = np.sqrt(np.sum(r3 * ss3[:, None], 0) / np.maximum(kh * np.sum(r3, 0), 1e-9))

            def lg(th):
                G = th.reshape(pw3, 2)
                Z = Pw3 @ G
                Z -= Z.max(axis=1, keepdims=True)
                lpr = Z - np.log(np.sum(np.exp(Z), axis=1, keepdims=True))
                pr = np.exp(lpr)
                return -float(np.sum(r3 * lpr)) + 0.5 * float(np.sum(pen3 * G * G)), (Pw3.T @ (pr - r3) + pen3 * G).ravel()

            Wg = optimize.minimize(lg, Wg.ravel(), method="L-BFGS-B", jac=True, options={"maxiter": 35}).x.reshape(pw3, 2)
            Z = Pw3 @ Wg
            Z -= Z.max(axis=1, keepdims=True)
            lpr = Z - np.log(np.sum(np.exp(Z), axis=1, keepdims=True))
            lp = lpr - kh * np.log(sgs)[None, :] - ss3[:, None] / (2.0 * (sgs ** 2)[None, :])
            r3 = np.exp(lp - lp.max(axis=1, keepdims=True))
            r3 /= r3.sum(axis=1, keepdims=True)
        ord3 = np.argsort(sgs)
        sgs, Wg = sgs[ord3], Wg[:, ord3]

        doc3 = json.load(open(os.path.join(tdir, "maasvlakte_peak_lane_plan_2027.json"), encoding="utf-8"))
        te3_w = {m: [] for m in MODULES}
        te3_x = {m: [] for m in MODULES}
        for rec in doc3["windows"]:
            m = rec["release_module"]
            k01, k02 = float(rec["k01"]), float(rec["k02"])
            te3_w[m].append([k01, k02])
            te3_x[m].append([[k01, k02, float(ln["k03"]), float(ln["k04"])] for ln in sorted(rec["lanes"], key=lambda z: int(z["lane_id"]))])
        q_esc = {}
        for m in MODULES:
            Wm, Xm = np.array(te3_w[m]), np.array(te3_x[m])
            ntw, kt, _ = Xm.shape
            mum = (quad_design(Xm.reshape(-1, 4)) @ w3_mu).reshape(ntw, kt)
            Zm = quad_design(Wm) @ Wg
            Zm -= Zm.max(axis=1, keepdims=True)
            prm = np.exp(Zm)
            prm /= prm.sum(axis=1, keepdims=True)
            acc = np.zeros(ntw)
            for j in range(2):
                s = sgs[j] * math.sqrt(2.0)
                pl = 0.5 * special.erfc((dev_t - mum) / s) + 0.5 * special.erfc((dev_t + mum) / s)
                acc += prm[:, j] * pb_ge(pl, k_min)
            q_esc[m] = float(np.mean(acc))

        R_m = {m: (vols[m] / 1e6) * p_surge[m] * c_ctrl[m] * (1.0 + alpha_c * q_esc[m]) for m in MODULES}
        deploy = [m for m in MODULES if R_m[m] < ceil]
        assert deploy == ["Cold-Chain"], f"Unexpected deploy call: {deploy} ({R_m})"

        # Execute shipped golden Python pipeline on unzipped target/ using isolated python3 -I
        run_csv = os.path.join(work, "verify_out.csv")
        env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        subprocess.run(
            [sys.executable, "-I", os.path.join(gdir, "rijnveld_vortex_ml_pipeline.py"),
             "--data-dir", tdir, "--out-csv", run_csv],
            capture_output=True, text=True, check=True, env=env,
        )
        assert open(run_csv, "rb").read() == open(os.path.join(gdir, "rijnveld_maasvlakte_2027_predictions.csv"), "rb").read(), \
            "Executed pipeline CSV differs from shipped golden CSV!"

        # Compare CSV & submission.md against independent recomputation
        csv_rows = {row["release_module"]: row for row in csv.DictReader(open(run_csv, encoding="utf-8"))}
        sub = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
        for m in MODULES:
            assert abs(float(csv_rows[m]["p_surge_m"]) - p_surge[m]) < 1e-5, m
            assert abs(float(csv_rows[m]["c_ctrl_m_eur"]) - c_ctrl[m]) < 1e-4, m
            assert abs(float(csv_rows[m]["q_esc_m"]) - q_esc[m]) < 1e-5, m
            assert abs(float(csv_rows[m]["composite_sla_risk_eur_m"]) - R_m[m]) < 1e-5, m
            assert f"{R_m[m]:.3f}" in sub, f"R_m for {m} ({R_m[m]:.3f}) missing from submission.md"
            assert f"{c_ctrl[m]:.2f}" in sub, f"C_ctrl for {m} ({c_ctrl[m]:.2f}) missing from submission.md"

        # Check golden XLSX has exact 5 domain-native sheets
        wb_g = openpyxl.load_workbook(os.path.join(gdir, "rijnveld_vortex_v4_release_audit.xlsx"), data_only=False)
        assert wb_g.sheetnames == [
            "Release Decision", "OOD Surge Model", "Latent-Regime Dispatch Model",
            "Shared-Volatility Peak Model", "Model Diagnostics",
        ], f"Unexpected sheets: {wb_g.sheetnames}"
        wb_g.close()

        print("VERIFY PASS (Architecture 22 independent recomputation + isolated standalone pipeline):")
        for m in MODULES:
            print(f"  {m:16s} p={p_surge[m]:.4f} C=EUR {c_ctrl[m]:.2f} q={q_esc[m]:.4f} R=EUR {R_m[m]:.3f}M -> {'Deploy' if R_m[m] < ceil else 'Hold'}")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
