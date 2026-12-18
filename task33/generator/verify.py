#!/usr/bin/env python3
"""task33/generator/verify.py: Independent end-to-end verification reading ONLY target.zip, task33_golden.zip, and submission.md.

ZERO imports from generator/core.py, generator/reader.py, or generator/world.py!
Re-implements all three metrology estimations and the 11-quarter renewal cost minimization
from scratch directly on a fresh unzip of target.zip, then verifies every golden deliverable
and submission.md against the independent recomputation.
"""
import csv
import datetime as dt
import json
import math
import os
import sqlite3
import sys
import tempfile
import zipfile
import numpy as np
import openpyxl
from pypdf import PdfReader
from pptx import Presentation
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "task33_golden.zip")
SUBMISSION_MD = os.path.join(TASK_DIR, "submission.md")

OBS_ORDER = [
    "Atacama Crest",
    "Copiapo Mesa",
    "Elqui Ridge",
    "Huasco Bench",
    "Pampa Salar",
    "Taltal Bluff",
]
OBS_MAP = {n: i for i, n in enumerate(OBS_ORDER)}
UP_SET = {"Atacama Crest", "Copiapo Mesa", "Elqui Ridge", "Huasco Bench"}
DOWN_SET = {"Pampa Salar", "Taltal Bluff"}


def _indep_fit_qr(X, y, tau=0.90):
    b0 = np.linalg.lstsq(X, y, rcond=None)[0]
    b0[:6] += float(norm.ppf(tau) * np.std(y - X @ b0))
    eps = 1e-3
    n = float(len(y))
    def fg(b):
        u = y - X @ b
        s = np.sqrt(u * u + eps * eps)
        val = float(np.mean((tau - 0.5) * u + 0.5 * s))
        grad = -(X.T @ ((tau - 0.5) + 0.5 * u / s)) / n
        return val, grad
    return minimize(fg, b0, jac=True, method="BFGS", options={"gtol": 1e-7}).x


def _indep_acf_cavity(K, L, M, Y, k_sched, l_plan, u0=12.2, blocks_q=365.0, l_ref=1.50):
    n_obs, T_len = K.shape
    Phi = np.zeros_like(Y)
    for s in range(n_obs):
        ks = (K[s] - K[s].mean()) / K[s].std()
        ls = (L[s] - L[s].mean()) / L[s].std()
        ms = (M[s] - M[s].mean()) / M[s].std()
        v3 = [ks, ls, ms]
        cols = [np.ones(T_len)]
        for a in range(3):
            cols.append(v3[a])
            for b in range(a, 3):
                cols.append(v3[a] * v3[b])
                for c in range(b, 3):
                    cols.append(v3[a] * v3[b] * v3[c])
        P = np.column_stack(cols)
        Phi[s] = P @ np.linalg.lstsq(P, Y[s], rcond=None)[0]
    eps_hat = Y - Phi

    Kt, Ll, Ml = K[:, 2:], L[:, 1:-1], M[:, 1:-1]
    Kc, L1c, M1c = Kt - Kt.mean(), Ll - Ll.mean(), Ml - Ml.mean()
    z_cols = []
    for C in (Kc, L1c, Kc * L1c, M1c, L1c * M1c, L1c ** 2, M1c ** 2):
        Cd = C - C.mean(axis=1, keepdims=True)
        z_cols.append((Cd / np.maximum(Cd.std(), 1e-9)).ravel())
    Z = np.column_stack(z_cols)

    def get_eta(th):
        bK, bL, bKL, gWL = float(th[0]), float(th[1]), float(th[2]), float(th[3])
        sc = np.maximum(1.0 + gWL * (L - l_ref), 0.15)
        num = Phi - (bK * K + bL * L + bKL * K * L)
        inv_sc = 1.0 / sc
        alpha = np.sum(num * inv_sc, axis=1) / np.sum(inv_sc, axis=1)
        w = (num - alpha[:, None]) * inv_sc
        wt, wl = w[:, 2:], w[:, 1:-1]
        eta = np.zeros_like(wt)
        for s in range(n_obs):
            wls = wl[s] - wl[s].mean()
            wts = wt[s]
            rho = float(np.dot(wls, wts - wts.mean()) / max(np.dot(wls, wls), 1e-9))
            eta[s] = (wts - wts.mean()) - rho * wls
        return eta.ravel(), alpha, w

    def obj(th):
        e, _, _ = get_eta(th)
        m = (Z.T @ e) / float(len(e))
        return float(m @ m)

    res = minimize(obj, [0.0, 0.0, 0.0, 0.0], method="BFGS")
    _, alpha, w = get_eta(res.x)
    bK, bL, bKL, gWL = [float(x) for x in res.x]
    sig_w = np.std(w, axis=1)
    sig_e = np.std(eps_hat, axis=1)

    N_mat = np.zeros((n_obs, 12), dtype=float)
    for s in range(n_obs):
        sc_p = max(1.0 + gWL * (float(l_plan[s]) - l_ref), 0.10)
        sd_tot = math.sqrt((sc_p * float(sig_w[s])) ** 2 + float(sig_e[s]) ** 2)
        for k in range(12):
            kv = float(k_sched[s, k])
            lv = float(l_plan[s])
            mu = float(alpha[s]) + bK * kv + bL * lv + bKL * kv * lv
            p = float((1.0 - norm.cdf((u0 - mu) / sd_tot)) + norm.cdf((-u0 - mu) / sd_tot))
            N_mat[s, k] = blocks_q * p
    return N_mat


def main():
    assert os.path.exists(TARGET_ZIP), f"Missing {TARGET_ZIP}"
    assert os.path.exists(GOLDEN_ZIP), f"Missing {GOLDEN_ZIP}"
    assert os.path.exists(SUBMISSION_MD), f"Missing {SUBMISSION_MD}"

    with tempfile.TemporaryDirectory() as td:
        tdir = os.path.join(td, "target")
        gdir = os.path.join(td, "golden")
        with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
            zf.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP, "r") as zf:
            zf.extractall(gdir)

        # 1. Verify Governance PDF text and SCADA log operational pins
        pdf_path = os.path.join(tdir, "AURC_Recalibration_Governance_FY27.pdf")
        pdf_txt = "\n".join(pg.extract_text() or "" for pg in PdfReader(pdf_path).pages)
        for token in ("1,820.0", "1.32", "2.02", "1.16", "12.2", "365", "2027-Q4", "2030-Q2"):
            assert token in pdf_txt, f"Pinned token {token!r} missing from governance PDF"
        log_txt = open(os.path.join(tdir, "scada_logger_audit_2022_2026.log"), "r", encoding="utf-8").read()
        assert "2021-12-28" in log_txt and "battery reserve" in log_txt, "SF8 pin missing from SCADA log"
        assert "2021-12-29" in log_txt and "2023-06-09" in log_txt and "Suprasil-300" in log_txt, "SF5 pin missing from SCADA log"
        K_mob, c_bb, c_spec, c_disp = 1820.0, 1.32, 2.02, 1.16
        u0, blocks_q = 12.2, 365.0

        # 2. Read operations schedule workbook independently
        wb_ops = openpyxl.load_workbook(os.path.join(tdir, "radiometry_ops_schedule_FY27.xlsx"), data_only=True)
        weights = {r[0]: float(r[4]) for r in wb_ops["Station_Weights"].iter_rows(min_row=2, values_only=True) if r[0]}
        m_up, m_down, q_cal = {}, {}, {}
        for r in wb_ops["Cycle_Miss_Curves"].iter_rows(min_row=2, values_only=True):
            if r[0] is not None:
                k = int(r[0])
                q_cal[k] = str(r[1])
                m_up[k] = float(r[2])
                m_down[k] = float(r[3])
        duty = {r[0]: float(r[2]) for r in wb_ops["Spectral_Duty"].iter_rows(min_row=2, values_only=True) if r[0]}
        d_plan = {r[0]: float(r[2]) for r in wb_ops["Heater_Upgrade_Plan"].iter_rows(min_row=2, values_only=True) if r[0]}
        l_plan_map, k_sched_map = {}, {}
        for r in wb_ops["Cavity_Exposure_Schedule"].iter_rows(min_row=2, values_only=True):
            if r[0]:
                l_plan_map[r[0]] = float(r[1])
                k_sched_map[r[0]] = [float(r[1 + k]) for k in range(1, 13)]
        wb_ops.close()
        l_plan_arr = np.array([l_plan_map[o] for o in OBS_ORDER], dtype=float)
        k_sched_arr = np.array([k_sched_map[o] for o in OBS_ORDER], dtype=float)

        # 3. Independent Step 1: De-synopted own-norm onset attribution
        slots_set = set()
        s1_raw = []
        with open(os.path.join(tdir, "spectral_irradiance_residuals_2022_2026.csv"), "r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                val = float(row["residual_val"]) * (10.0 if row["unit"] == "mW_cm2" else 1.0)
                slots_set.add(row["slot_utc"])
                s1_raw.append((OBS_MAP[row["observatory"]], row["slot_utc"], val))
        s1_slots = sorted(slots_set)
        s1_idx = {ts: idx for idx, ts in enumerate(s1_slots)}
        R = np.zeros((6, len(s1_slots)), dtype=float)
        for oi, ts, val in s1_raw:
            R[oi, s1_idx[ts]] = val

        ep_map = {}
        with open(os.path.join(tdir, "spectral_alerts_2022_2026.ndjson"), "r", encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                eid = rec["episode_id"]
                ep_map.setdefault(eid, {"dur": int(rec["episode_duration_h"]), "rows": []})["rows"].append(
                    (s1_idx[rec["alert_onset_utc"]], OBS_MAP[rec["observatory"]], float(rec["peak_residual_wm2"]))
                )

        R0 = R - np.median(R, axis=1, keepdims=True)
        U = R0 - np.median(R0, axis=0, keepdims=True)
        quiet = np.ones(R.shape[1], dtype=bool)
        for ep in ep_map.values():
            tf = min(r[0] for r in ep["rows"])
            quiet[max(0, tf - 10):min(R.shape[1], tf + 22)] = False
        sig_mad = np.array([1.4826 * float(np.median(np.abs(U[i, quiet] - np.median(U[i, quiet])))) for i in range(6)])
        Z = U / np.maximum(sig_mad[:, None], 0.1)

        h5 = np.zeros(6)
        for ep in ep_map.values():
            tf = min(r[0] for r in ep["rows"])
            lo, hi = max(0, tf - 9), min(R.shape[1], tf + 10)
            best_o, best_t, best_z = None, 10**9, -1.0
            for i in range(6):
                az = np.abs(Z[i, lo:hi])
                for k in range(len(az) - 1):
                    if az[k] >= 3.5 and az[k + 1] >= 3.5:
                        th, pz = lo + k, float(np.max(az))
                        if th < best_t or (th == best_t and pz > best_z):
                            best_o, best_t, best_z = i, th, pz
                        break
            if best_o is None:
                best_o = min(ep["rows"], key=lambda r: (r[0], -r[2]))[1]
            h5[best_o] += ep["dur"]
        s1_ann = {OBS_ORDER[i]: float(h5[i] / 5.0 * duty[OBS_ORDER[i]]) for i in range(6)}
        H_up = sum(s1_ann[o] for o in UP_SET)
        H_down = sum(s1_ann[o] for o in DOWN_SET)

        # 4. Independent Step 2: Chernozhukov-Hansen IVQR on SQLite + UTC-04:00 TSV
        bat = {}
        with open(os.path.join(tdir, "station_battery_reserve.tsv"), "r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                ts_utc = (dt.datetime.strptime(row["local_ts_clt"], "%Y-%m-%d %H:%M:%S") + dt.timedelta(hours=4)).strftime("%Y-%m-%dT%H:%M:%SZ")
                bat[(row["observatory"], ts_utc)] = float(row["battery_reserve_idx"])

        conn = sqlite3.connect(os.path.join(tdir, "pyranometer_dome_calibration.db"))
        rows_db = (
            conn.execute("SELECT observatory, check_utc, sky_cooling_idx, heater_power_kw * 1000.0, broadband_drift_wm2 FROM legacy_dome_checks").fetchall()
            + conn.execute("SELECT observatory, check_utc, sky_cooling_idx, heater_power_w, broadband_drift_wm2 FROM v2_dome_checks").fetchall()
        )
        conn.close()
        rows_db.sort(key=lambda r: (OBS_MAP[r[0]], r[1]))
        assert len(rows_db) == 12000
        obs2 = np.array([OBS_MAP[r[0]] for r in rows_db])
        X_amb = np.array([float(r[2]) for r in rows_db])
        D_arr = np.array([float(r[3]) for r in rows_db])
        Y_arr = np.array([float(r[4]) for r in rows_db])
        Z_bat = np.array([bat[(r[0], r[1])] for r in rows_db])

        X_m = np.column_stack([np.eye(6)[obs2], X_amb])
        XZ = np.column_stack([X_m, Z_bat])
        res_iv = minimize_scalar(lambda bc: abs(_indep_fit_qr(XZ, Y_arr - bc * D_arr, 0.90)[-1]),
                                 bounds=(-0.45, 0.20), method="bounded", options={"xatol": 1e-5})
        b_iv = float(res_iv.x)
        g_iv = _indep_fit_qr(XZ, Y_arr - b_iv * D_arr, 0.90)
        s2_q90 = {OBS_ORDER[i]: float(g_iv[i] + b_iv * d_plan[OBS_ORDER[i]]) for i in range(6)}

        # 5. Independent Step 3: Active cavity cert mV conversion + two-stage non-separable ACF inversion
        with open(os.path.join(tdir, "cavity_calibration_certs.json"), "r", encoding="utf-8") as fh:
            certs = json.load(fh)
        uv_act = {}
        for ent in certs["cavity_instruments"]:
            revs = [r for r in ent["calibration_revisions"] if r["effective_date"] < "2022-01-01"]
            uv_act[ent["observatory"]] = float(max(revs, key=lambda r: r["effective_date"])["uv_per_wm2"])

        s3_slots_set = set()
        s3_raw = []
        with open(os.path.join(tdir, "cavity_thermal_balance_2022_2026.csv"), "r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                obs = row["observatory"]
                yv = float(row["cavity_drift_val"])
                if row["unit"] == "mV":
                    yv = yv / (uv_act[obs] / 1000.0)
                s3_slots_set.add(row["block_utc"])
                s3_raw.append((
                    OBS_MAP[obs], row["block_utc"],
                    float(row["window_exposure_qtr"]),
                    float(row["shutter_open_hr"]),
                    float(row["guard_heater_mw"]),
                    yv,
                ))
        s3_slots = sorted(s3_slots_set)
        s3_idx = {ts: idx for idx, ts in enumerate(s3_slots)}
        n_blk = len(s3_slots)
        assert n_blk == 7300 and len(s3_raw) == 43800
        K3 = np.zeros((6, n_blk), dtype=float)
        L3 = np.zeros((6, n_blk), dtype=float)
        M3 = np.zeros((6, n_blk), dtype=float)
        Y3 = np.zeros((6, n_blk), dtype=float)
        for oi, ts, kv, lv, mv, yv in s3_raw:
            t = s3_idx[ts]
            K3[oi, t] = kv
            L3[oi, t] = lv
            M3[oi, t] = mv
            Y3[oi, t] = yv

        N_mat = _indep_acf_cavity(K3, L3, M3, Y3, k_sched_arr, l_plan_arr, u0=u0, blocks_q=blocks_q)
        s3_q6 = {OBS_ORDER[i]: float(N_mat[i, 5]) for i in range(6)}

        # 6. Independent Combine J(q) across q = 2..12
        w_q90_sq = sum(weights[o] * (s2_q90[o] ** 2) for o in OBS_ORDER)
        camp_fixed = K_mob + c_bb * w_q90_sq
        cost_q = {}
        for q in range(2, 13):
            spec_c = sum(0.25 * c_spec * (H_up * m_up[k] + H_down * m_down[k]) for k in range(1, q + 1))
            disp_c = sum(c_disp * float(np.sum(N_mat[:, k - 1])) for k in range(1, q + 1))
            cost_q[q] = (4.0 / float(q)) * (camp_fixed + spec_c + disp_c)
        opt_q = min(range(2, 13), key=lambda q: (cost_q[q], q))
        opt_label = q_cal[opt_q]

        # 7. Verify golden CSV, golden PPTX, and submission.md against independent computation
        with open(os.path.join(gdir, "aurc_recalibration_schedule.csv"), "r", encoding="utf-8") as fh:
            g_csv = list(csv.DictReader(fh))
        assert len(g_csv) == 11
        for row in g_csv:
            q = int(row["cycle_quarters"])
            got = float(row["total_annualized_qa_cost_clp_m"])
            assert abs(got - cost_q[q]) < 0.05, f"CSV mismatch Q{q}: {got} vs {cost_q[q]:.2f}"
            assert (row["recommended_schedule"] == "YES") == (q == opt_q)

        prs = Presentation(os.path.join(gdir, "aurc_recalibration_brief.pptx"))
        pptx_txt = "\n".join(sh.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame)
        assert opt_label in pptx_txt, f"Call {opt_label} missing in PPTX"
        assert f"{cost_q[opt_q]:,.2f}" in pptx_txt, f"Cost {cost_q[opt_q]:,.2f} missing in PPTX"

        sub_txt = open(SUBMISSION_MD, "r", encoding="utf-8").read()
        for expected in (
            opt_label,
            f"{s1_ann['Huasco Bench']:.2f}",
            f"{s1_ann['Taltal Bluff']:.2f}",
            f"{s2_q90['Atacama Crest']:.2f}",
            f"{s2_q90['Copiapo Mesa']:.2f}",
            f"{s3_q6['Atacama Crest']:.2f}",
            f"{s3_q6['Taltal Bluff']:.2f}",
            f"{cost_q[opt_q]:,.2f}",
        ):
            assert expected in sub_txt, f"Expected independent figure {expected!r} missing in submission.md"

        print(
            f"VERIFY PASS (independent unzip): Call={opt_label} (CLP {cost_q[opt_q]:,.2f} M/yr) | "
            f"S1 HB={s1_ann['Huasco Bench']:.2f} TB={s1_ann['Taltal Bluff']:.2f} | "
            f"S2 AC={s2_q90['Atacama Crest']:.2f} CM={s2_q90['Copiapo Mesa']:.2f} | "
            f"S3 Q6 AC={s3_q6['Atacama Crest']:.2f} TB={s3_q6['Taltal Bluff']:.2f}"
        )


if __name__ == "__main__":
    main()
