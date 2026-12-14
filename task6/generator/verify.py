#!/usr/bin/env python3
"""task6/generator/verify.py -- Zero-shared-code independent verifier for Architecture 21.
Reads ONLY task6/target.zip, task6/golden.zip, and task6/submission.md (never imports
core.py, results.py, or world.py), recomputes all three causal-ML steps from scratch on
its own independent code path, executes the shipped golden Python pipeline via python3 -I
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
from scipy import special, stats

TASK_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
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


def quad_design(X):
    n, d = X.shape
    out = [np.ones((n, 1)), X]
    for i in range(d):
        for j in range(i, d):
            out.append((X[:, i] * X[:, j]).reshape(n, 1))
    return np.concatenate(out, axis=1)


def ridge_solve(A, y, alpha):
    p = A.shape[1]
    eye = np.eye(p) * alpha
    eye[0, 0] = 0.0
    return np.linalg.solve(A.T @ A + eye, A.T @ y)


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

        # Recompute Step 2 independently (Nonlinear Pearl Front-Door Mediation)
        X2, A2, M2, Y2 = [], [], [], []
        with open(os.path.join(tdir, "throttle_dispatch_history_2024_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                X2.append([float(row[c]) for c in S2_COLS])
                A2.append(float(row["throttle_dial"]))
                M2.append(float(row["belt_speed_index"]))
                Y2.append(float(row["unit_cost_eur"]))
        X2, A2, M2, Y2 = np.array(X2), np.array(A2), np.array(M2), np.array(Y2)
        P2_1 = quad_design(np.column_stack([X2, A2]))
        wm2 = ridge_solve(P2_1, M2, 5.0)
        sig_m2 = float(np.std(M2 - P2_1 @ wm2, ddof=P2_1.shape[1]))
        PX2 = quad_design(X2)
        wa2 = ridge_solve(PX2, A2, 5.0)
        var_a2 = float(np.var(A2 - PX2 @ wa2))

        def s2_mat(Xm, Mm, Am):
            return np.concatenate([
                quad_design(Xm),
                Mm[:, None], (Mm ** 2)[:, None], Mm[:, None] * Xm,
                Am[:, None], (Am ** 2)[:, None], Am[:, None] * Xm,
            ], axis=1)

        P2_2 = s2_mat(X2, M2, A2)
        wy2 = ridge_solve(P2_2, Y2, 5.0)
        gh_x, gh_w = np.polynomial.hermite.hermgauss(5)
        gh_n, gh_wt = math.sqrt(2.0) * gh_x, gh_w / math.sqrt(math.pi)
        idx_a2 = PX2.shape[1] + 2 + X2.shape[1] + 1

        te2 = {m: ([], []) for m in MODULES}
        with open(os.path.join(tdir, "maasvlakte_throttle_schedule_2027.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                te2[row["release_module"]][0].append([float(row[c]) for c in S2_COLS])
                te2[row["release_module"]][1].append(float(row["throttle_dial"]))
        c_ctrl = {}
        for m in MODULES:
            Xm, Am = np.array(te2[m][0]), np.array(te2[m][1])
            mh = quad_design(np.column_stack([Xm, Am])) @ wm2
            ab = quad_design(Xm) @ wa2
            acc = np.zeros(len(Xm))
            for nd, wt in zip(gh_n, gh_wt):
                ev = s2_mat(Xm, mh + sig_m2 * nd, ab)
                ev[:, idx_a2] += var_a2
                acc += wt * (ev @ wy2)
            c_ctrl[m] = float(np.mean(acc))

        # Recompute Step 3 independently (Proximal 2SLS Bridge)
        X3, Z3, W3, A3, Y3 = [], [], [], [], []
        with open(os.path.join(tdir, "peak_escalation_archive_2024_2026.tsv"), encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                X3.append([float(row[c]) for c in S3_COLS])
                Z3.append(float(row["feeder_queue_index"]))
                W3.append(float(row["manual_bay_load_index"]))
                A3.append(float(row["bypass_ratio"]))
                Y3.append(float(row["escalation_severity_pts"]))
        X3, Z3, W3, A3, Y3 = np.array(X3), np.array(Z3), np.array(W3), np.array(A3), np.array(Y3)
        PX3 = quad_design(X3)
        P3_1 = np.concatenate([PX3, A3[:, None], A3[:, None] * X3, Z3[:, None]], axis=1)
        W3_hat = P3_1 @ ridge_solve(P3_1, W3, 5.0)
        P3_2 = np.concatenate([PX3, A3[:, None], A3[:, None] * X3, W3_hat[:, None]], axis=1)
        w3_2 = ridge_solve(P3_2, Y3, 5.0)
        w_wx = ridge_solve(PX3, W3, 5.0)
        ew_tr = PX3 @ w_wx
        R_tr = Y3 - np.concatenate([PX3, A3[:, None], A3[:, None] * X3, ew_tr[:, None]], axis=1) @ w3_2
        R_tr = R_tr - float(np.mean(R_tr))
        sig_R = float(np.std(R_tr, ddof=P3_2.shape[1]))

        doc3 = json.load(open(os.path.join(tdir, "maasvlakte_peak_dispatch_2027.json"), encoding="utf-8"))
        te3 = {m: ([], []) for m in MODULES}
        for rec in doc3["windows"]:
            te3[rec["release_module"]][0].append([float(rec[c]) for c in S3_COLS])
            te3[rec["release_module"]][1].append(float(rec["bypass_ratio"]))
        q_esc, ey = {}, {}
        for m in MODULES:
            Xm, Am = np.array(te3[m][0]), np.array(te3[m][1])
            pxm = quad_design(Xm)
            ewm = pxm @ w_wx
            mu = np.concatenate([pxm, Am[:, None], Am[:, None] * Xm, ewm[:, None]], axis=1) @ w3_2
            ey[m] = float(np.mean(mu))
            q_esc[m] = float(np.mean(0.5 * special.erfc((esc_t - mu) / (sig_R * math.sqrt(2.0)))))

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
            "Release Decision", "OOD Surge Model", "Front-Door Throttle Model",
            "Proximal Peak Model", "Model Diagnostics",
        ], f"Unexpected sheets: {wb_g.sheetnames}"
        wb_g.close()

        print("VERIFY PASS (Architecture 21 independent recomputation + isolated standalone pipeline):")
        for m in MODULES:
            print(f"  {m:16s} p={p_surge[m]:.4f} C=EUR {c_ctrl[m]:.2f} q={q_esc[m]:.4f} E[Y]={ey[m]:.2f} R=EUR {R_m[m]:.3f}M -> {'Deploy' if R_m[m] < ceil else 'Hold'}")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
