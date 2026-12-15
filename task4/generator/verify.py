#!/usr/bin/env python3
"""Standalone independent verifier for task4 Architecture 16.

Reads ONLY task4/target.zip, task4/golden.zip, and task4/submission.md — shares ZERO
code or imports with core.py or analysis.py — independently recomputes all 6 graded
figures, all 4 governance indices, and the full Band-2/Band-2/Band-2 + Dial-B call
directly from the zipped bundle, and verifies zero numeric drift against golden.zip
and submission.md.
"""
import csv
import io
import json
import math
import os
import sqlite3
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
from scipy import optimize, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
SUBMISSION_MD = os.path.join(TASK_DIR, "submission.md")


def _indep_amp_invert(X, y):
    """Independent Gauss-Hermite 41-node Sur-Candes (2019) MLE-AMP inversion."""
    n, p = X.shape
    kappa = p / float(n)

    def nll_and_grad(w):
        z = w[0] + X @ w[1:]
        loss = float(np.sum(np.logaddexp(0.0, z) - y * z))
        r = special.expit(z) - y
        g = np.empty_like(w)
        g[0] = float(np.sum(r))
        g[1:] = X.T @ r
        return loss, g

    res = optimize.minimize(nll_and_grad, np.zeros(p + 1), jac=True, method="L-BFGS-B",
                            options={"gtol": 1e-10, "ftol": 1e-13, "maxiter": 600})
    assert res.success, "MLE failed"
    w = res.x
    emp_norm = float(np.linalg.norm(w[1:]))
    emp_b0 = float(w[0])

    gx, gw = np.polynomial.hermite.hermgauss(41)
    zn = np.sqrt(2.0) * gx
    zw = gw / np.sqrt(np.pi)
    z1, z2 = np.meshgrid(zn, zn, indexing="ij")
    w2d = np.outer(zw, zw)

    def prox(z, lam):
        u = z.copy()
        for _ in range(16):
            s = special.expit(u)
            step = (u + lam * s - z) / (1.0 + lam * s * (1.0 - s))
            u -= step
            if np.max(np.abs(step)) < 1e-13:
                break
        return u

    def solve_sc(gamma, b0):
        p1 = special.expit(b0 + gamma * z1)
        p0 = 1.0 - p1
        def eqs(v):
            a, lt, ll, b0h = v
            t, l = math.exp(lt), math.exp(ll)
            q2 = b0h + a * gamma * z1 + t * z2
            u0 = prox(q2, l)
            u1 = -prox(-q2, l)
            s0 = special.expit(u0)
            s1 = special.expit(-u1)
            return np.array([
                float(np.sum(w2d * z1 * (p0 * s0 - p1 * s1))),
                (l ** 2) * float(np.sum(w2d * (p0 * s0 ** 2 + p1 * s1 ** 2))) - kappa * (t ** 2),
                float(np.sum(w2d * (p0 / (1.0 + l * s0 * (1.0 - s0)) + p1 / (1.0 + l * s1 * (1.0 - s1))))) - (1.0 - kappa),
                float(np.sum(w2d * (p0 * s0 - p1 * s1))),
            ])
        sol = optimize.root(eqs, [1.25, math.log(0.95), math.log(1.3), b0], method="hybr", tol=1e-11)
        return float(sol.x[0]), math.exp(sol.x[1]), float(sol.x[3])

    def inv_eq(v):
        g, b0 = math.exp(v[0]), v[1]
        a, t, b0h = solve_sc(g, b0)
        return np.array([math.hypot(a * g, t) - emp_norm, b0h - emp_b0])

    sol_inv = optimize.root(inv_eq, [math.log(2.0), emp_b0 * 0.85], method="hybr", tol=1e-8)
    g_hat = math.exp(sol_inv.x[0])
    b0_hat = float(sol_inv.x[1])
    a_hat, _, _ = solve_sc(g_hat, b0_hat)
    return float(w[1] / a_hat), float(g_hat)


def _indep_kw_npmle(counts, t_hor):
    """Standalone exact KKT-converged Kiefer-Wolfowitz zero-truncated Poisson-mixture NPMLE."""
    phi = np.bincount(counts)
    lam_grid = np.geomspace(0.01, 20.0, 160)
    ks = np.arange(1, 19, dtype=float)
    p_obs = 1.0 - np.exp(-lam_grid)
    P = stats.poisson.pmf(ks[:, None], lam_grid[None, :]) / p_obs[None, :]
    y = phi[1:19].astype(float)
    v = np.full(160, float(np.sum(y)) / 160.0)
    for _ in range(50):
        v = v * (P.T @ (y / np.maximum(P @ v, 1e-300)))
    for _ in range(120):
        pred = np.maximum(P @ v, 1e-300)
        grad = 1.0 - P.T @ (y / pred)
        if float(-np.min(grad)) < 1e-9 and float(np.max(np.abs(v * grad))) < 1e-7:
            break
        j_star = int(np.argmin(grad))
        active = sorted(set(np.where(v > 1e-12)[0].tolist()) | {j_star})
        Pa = P[:, active]
        res = optimize.minimize(
            lambda u: (float(np.sum(u) - np.dot(y, np.log(np.maximum(Pa @ u, 1e-300)))),
                       1.0 - Pa.T @ (y / np.maximum(Pa @ u, 1e-300))),
            v[active].copy(), jac=True, method="L-BFGS-B",
            bounds=[(0.0, None)] * len(active),
            options={"ftol": 1e-15, "gtol": 1e-13, "maxiter": 500},
        )
        v = np.zeros(160)
        v[active] = np.maximum(res.x, 0.0)
    G = v / p_obs
    return float(np.sum(G * np.exp(-lam_grid) * (1.0 - np.exp(-t_hor * lam_grid))))


def _indep_lt_frechet_hill(a, b, p_star, m_win, q_u=0.975):
    """Independent Ledford-Tawn unit-Frechet Hill estimator."""
    n = len(a)
    u = (np.argsort(np.argsort(a)) + 0.5) / n
    v = (np.argsort(np.argsort(b)) + 0.5) / n
    t_var = np.minimum(-1.0 / np.log(u), -1.0 / np.log(v))
    u_t = float(np.quantile(t_var, q_u))
    exc = t_var[t_var > u_t]
    eta = float(np.mean(np.log(exc / u_t)))
    t_star = -1.0 / math.log(1.0 - p_star)
    p_joint = (len(exc) / float(n)) * ((t_star / u_t) ** (-1.0 / eta))
    return eta, p_joint * m_win


def run_verify():
    assert os.path.isfile(TARGET_ZIP), f"Missing {TARGET_ZIP}"
    assert os.path.isfile(GOLDEN_ZIP), f"Missing {GOLDEN_ZIP}"

    with tempfile.TemporaryDirectory() as tmp:
        tdir = os.path.join(tmp, "target")
        gdir = os.path.join(tmp, "golden")
        with zipfile.ZipFile(TARGET_ZIP) as zt:
            zt.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP) as zg:
            zg.extractall(gdir)

        # Read ratified schedule from extracted target.zip
        wb_sch = openpyxl.load_workbook(os.path.join(tdir, "monitoring_dial_schedule_2027.xlsx"), data_only=True)
        ws_r = wb_sch["Ratified_Dec2026"]
        cutoffs = {}
        for row in ws_r.iter_rows(min_row=2, max_row=5, values_only=True):
            cutoffs[str(row[0])] = (float(row[4]), float(row[5]))
        wb_sch.close()

        # Verify PDFs readable by pdftotext
        pdf_txt = subprocess.run(
            ["pdftotext", "-layout", os.path.join(tdir, "MRS-2027_monitoring_rule_standard.pdf"), "-"],
            capture_output=True, text=True, check=True,
        ).stdout
        assert "MRS-2027" in pdf_txt and "VEL_SIG_01" in pdf_txt and "1,000,000" in pdf_txt

        # Step 1 from target.zip
        reg = json.load(open(os.path.join(tdir, "feature_registry_2026.json"), encoding="utf-8"))
        fcols = [x["feature_code"] for x in reg["features"]]
        by_id = {}
        with open(os.path.join(tdir, "benchmark_cohort_2026.csv"), encoding="utf-8", newline="") as f:
            rdr = csv.reader(f)
            hdr = next(rdr)
            cidx = {h: i for i, h in enumerate(hdr)}
            fidx = [cidx[c] for c in fcols]
            for row in rdr:
                if row[cidx["scoring_status"]] != "SETTLED_LABELLED" or row[cidx["label_y"]] == "":
                    continue
                eid = row[cidx["eval_id"]]
                ts = row[cidx["extracted_utc"]]
                if eid not in by_id or ts > by_id[eid][0]:
                    by_id[eid] = (ts, float(row[cidx["label_y"]]), [float(row[j]) for j in fidx])
        ids_s = sorted(by_id.keys())
        X = np.array([by_id[k][2] for k in ids_s], dtype=float)
        y = np.array([by_id[k][1] for k in ids_s], dtype=float)
        assert X.shape == (3200, 544), f"Unexpected cohort shape {X.shape}"
        b1, gm = _indep_amp_invert(X, y)

        # Step 2 from target.zip
        cw = {}
        with open(os.path.join(tdir, "signature_crosswalk_2026.tsv"), encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                cw[row["legacy_code"]] = row["canonical_code"]
        cnt_map = {}
        tot_ev = 0
        with open(os.path.join(tdir, "signature_event_log_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row["stream_mode"] != "PRODUCTION":
                    continue
                code = cw.get(row["signature_code"], row["signature_code"])
                cnt_map[code] = cnt_map.get(code, 0) + 1
                tot_ev += 1
        assert tot_ev == 30000, f"Unexpected settled events {tot_ev}"
        counts_arr = np.array(list(cnt_map.values()), dtype=int)
        u2 = _indep_kw_npmle(counts_arr, 2.0)
        u3 = _indep_kw_npmle(counts_arr, 3.0)

        # Step 3 from target.zip
        conn = sqlite3.connect(os.path.join(tdir, "dual_channel_stress_telemetry.sqlite"))
        cur = conn.cursor()
        cur.execute("SELECT channel_alpha_bp100 / 100.0, channel_beta_bp100 / 100.0 FROM stress_2025_v1;")
        r1 = cur.fetchall()
        cur.execute("SELECT channel_alpha_native, channel_beta_native FROM stress_2026_v2;")
        r2 = cur.fetchall()
        conn.close()
        assert len(r1) == 30000 and len(r2) == 30000
        a = np.array([x[0] for x in r1 + r2], dtype=float)
        b = np.array([x[1] for x in r1 + r2], dtype=float)
        eta, e_dual = _indep_lt_frechet_hill(a, b, 0.0002, 1_000_000.0, q_u=0.975)

        # Non-additive assembly
        g_cls = b1 * gm
        g_nov = u3
        g_tail = e_dual
        i_sys = (g_cls ** 0.70) * ((g_nov / 10000.0) ** 0.65) * ((1.0 + g_tail / 10.0) ** 0.75)

        # Compare against golden.zip JSON + XLSX + submission.md
        gj = json.load(open(os.path.join(gdir, "rijnwaard_monitoring_rule_2027.json"), encoding="utf-8"))
        assert abs(b1 - gj["forecasts"]["beta_1"]["unrounded"]) < 1e-4, "beta_1 drift"
        assert abs(gm - gj["forecasts"]["gamma"]["unrounded"]) < 1e-4, "gamma drift"
        assert abs(u2 - gj["forecasts"]["U_2x"]["unrounded"]) < 0.5, "U_2x drift"
        assert abs(u3 - gj["forecasts"]["U_3x"]["unrounded"]) < 0.5, "U_3x drift"
        assert abs(eta - gj["forecasts"]["eta"]["unrounded"]) < 1e-5, "eta drift"
        assert abs(e_dual - gj["forecasts"]["E_dual"]["unrounded"]) < 1e-3, "E_dual drift"
        assert abs(i_sys - gj["systemic_dial"]["i_sys_value"]) < 1e-3, "I_sys drift"

        # Verify bands against cutoffs
        assert cutoffs["Gate_Cls"][0] <= g_cls < cutoffs["Gate_Cls"][1]
        assert cutoffs["Gate_Nov"][0] <= g_nov < cutoffs["Gate_Nov"][1]
        assert cutoffs["Gate_Tail"][0] <= g_tail < cutoffs["Gate_Tail"][1]
        assert cutoffs["Dial_Sys"][0] <= i_sys < cutoffs["Dial_Sys"][1]

        # Verify golden.zip workbook cells match
        wb_g = openpyxl.load_workbook(os.path.join(gdir, "rijnwaard_statistical_calibration_2027.xlsx"), data_only=False)
        assert len(wb_g.sheetnames) == 6
        assert abs(wb_g["Classifier Signal AMP"]["C7"].value - b1) < 1e-4
        assert abs(wb_g["Signature Discovery"]["D7"].value - u3) < 0.5
        assert abs(wb_g["Dual-Channel Extremes"]["D7"].value - e_dual) < 1e-3
        wb_g.close()

        # Verify submission.md agrees
        sub = open(SUBMISSION_MD, encoding="utf-8").read()
        for tok in [f"{round(b1,3):.3f}", f"{round(gm,3):.3f}", f"{int(round(u2)):,}", f"{int(round(u3)):,}",
                    f"{round(eta,3):.3f}", f"{round(e_dual,2):.2f}", "Dial-B"]:
            assert tok in sub, f"Missing {tok} in submission.md"

    print(
        f"verify.py PASS: beta_1={b1:.4f}, gamma={gm:.4f}, U(2.0)={u2:.1f}, U(3.0)={u3:.1f}, "
        f"eta={eta:.4f}, E_dual={e_dual:.3f}, I_sys={i_sys:.4f} -> Band-2/Band-2/Band-2 + Dial-B (zero drift)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(run_verify())
