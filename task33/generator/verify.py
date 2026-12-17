#!/usr/bin/env python3
"""task33/generator/verify.py: Completely independent end-to-end verifier reading ONLY target.zip, task33_golden.zip, and submission.md.

Shares ZERO code or imports with core.py, world.py, pack.py, reader.py, or results.py.
Recomputes every independent step and the optimal threshold directly from the shipped zip archives
and verifies exact agreement against the golden workbook, PowerPoint brief, and submission.md.
"""
import csv
import datetime as dt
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
from pptx import Presentation

TASK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "task33_golden.zip")
SUBMISSION_MD = os.path.join(TASK_DIR, "submission.md")

OBS = ["Atacama Crest", "Copiapo Mesa", "Elqui Ridge", "Huasco Bench", "Pampa Salar", "Taltal Bluff"]
O_IDX = {o: i for i, o in enumerate(OBS)}


def _erfc_vec(x):
    return np.vectorize(math.erfc)(x)


def _norm_abs_tail(mu, sd, tau):
    s = np.maximum(sd, 1e-6)
    return 0.5 * _erfc_vec((tau - mu) / (s * math.sqrt(2.0))) + 0.5 * _erfc_vec((tau + mu) / (s * math.sqrt(2.0)))


def _gamma_irls(X, y):
    y_s = np.maximum(y, 1e-5)
    b = np.linalg.lstsq(X, np.log(y_s), rcond=None)[0]
    for _ in range(30):
        eta = np.clip(X @ b, -10.0, 10.0)
        mu = np.exp(eta)
        b_new = np.linalg.lstsq(X, eta + (y_s - mu) / mu, rcond=None)[0]
        if np.max(np.abs(b_new - b)) < 1e-10:
            return b_new
        b = b_new
    return b


def verify_step1(tdir):
    conn = sqlite3.connect(os.path.join(tdir, "enclosure_qc_archive.db"))
    cur = conn.cursor()
    # Recover per-enclosure gauge-pressure polarity by unifying legacy + v2 tables
    dp_sum = {}
    dp_cnt = {}
    for eid, sup, amb, u in cur.execute("SELECT enclosure_id, manifold_abs_p, ambient_p, p_unit FROM scada_barometry_legacy"):
        sc = 0.1 if u == "hPa" else 1.0
        dp_sum[eid] = dp_sum.get(eid, 0.0) + (sup - amb) * sc
        dp_cnt[eid] = dp_cnt.get(eid, 0) + 1
    for eid, sup, amb, u in cur.execute("SELECT enclosure_id, supply_pressure_val, station_baro_val, unit_code FROM scada_barometry_v2"):
        sc = 0.1 if u == "hPa" else 1.0
        dp_sum[eid] = dp_sum.get(eid, 0.0) + (sup - amb) * sc
        dp_cnt[eid] = dp_cnt.get(eid, 0) + 1
    sgn_map = {eid: (1.0 if dp_sum[eid] / dp_cnt[eid] >= 0 else -1.0) for eid in dp_sum}

    rows = cur.execute(
        "SELECT quarter_label, enclosure_id, observatory, ambient_temp_c, dust_soiling_index, enclosure_age_yr, purge_shift_pct, thermal_drift_h FROM enclosure_drift_quarterly"
    ).fetchall()
    conn.close()

    n = len(rows)
    X = np.zeros((n, 11))
    y = np.zeros(n)
    clim_T = {(o, q4): [] for o in OBS for q4 in range(4)}
    clim_D = {(o, q4): [] for o in OBS for q4 in range(4)}
    for k, (ql, eid, obs, tc, da, ag, du, dr) in enumerate(rows):
        oi = O_IDX[obs]
        q4 = int(ql.split("-Q")[1]) - 1
        clim_T[(obs, q4)].append(tc)
        clim_D[(obs, q4)].append(da)
        X[k, 0] = 1.0
        if oi > 0:
            X[k, oi] = 1.0
        X[k, 6] = tc - 8.5
        X[k, 7] = da - 1.6
        X[k, 8] = ag - 6.0
        X[k, 9] = abs(du)
        X[k, 10] = sgn_map[eid] * du
        y[k] = dr

    beta = _gamma_irls(X, y)

    wb = openpyxl.load_workbook(os.path.join(tdir, "radiometry_ops_schedule_FY27.xlsx"), data_only=True)
    ws = wb["Enclosure_Roster"]
    out = {o: 0.0 for o in OBS}
    for eid, obs, age27, du27, _ in ws.iter_rows(min_row=2, values_only=True):
        if eid is None:
            continue
        oi = O_IDX[obs]
        sg = sgn_map[eid]
        for q4 in range(4):
            vec = np.zeros(11)
            vec[0] = 1.0
            if oi > 0:
                vec[oi] = 1.0
            vec[6] = float(np.mean(clim_T[(obs, q4)])) - 8.5
            vec[7] = float(np.mean(clim_D[(obs, q4)])) - 1.6
            vec[8] = float(age27) + 0.25 * q4 - 6.0
            vec[9] = abs(float(du27))
            vec[10] = sg * float(du27)
            out[obs] += math.exp(float(vec @ beta))
    wb.close()
    return out


def verify_step2(tdir):
    ts_idx = {}
    raw_by_obs = [[] for _ in OBS]
    with open(os.path.join(tdir, "spectral_irradiance_residuals_2022_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ts = row["timestamp_utc"]
            if ts not in ts_idx:
                ts_idx[ts] = len(ts_idx)
            v = float(row["residual_val"]) * (10.0 if row["unit"] == "mW_cm2" else 1.0)
            raw_by_obs[O_IDX[row["observatory"]]].append((ts_idx[ts], v))

    T = len(ts_idx)
    R = np.zeros((len(OBS), T))
    for i in range(len(OBS)):
        for t, v in raw_by_obs[i]:
            R[i, t] = v

    R0 = R - np.median(R, axis=1, keepdims=True)
    U = R0 - np.median(R0, axis=0, keepdims=True)

    eps = {}
    with open(os.path.join(tdir, "spectral_alerts_2022_2026.ndjson"), encoding="utf-8") as fh:
        for ln in fh:
            rec = json.loads(ln)
            eid = rec["episode_id"]
            eps.setdefault(eid, {"dur": int(rec["episode_duration_h"]), "rows": []})
            eps[eid]["rows"].append((O_IDX[rec["observatory"]], ts_idx[rec["alert_onset_utc"]], float(rec["peak_residual_wm2"])))

    quiet = np.ones(T, dtype=bool)
    for ep in eps.values():
        t0 = min(r[1] for r in ep["rows"])
        quiet[max(0, t0 - 10):min(T, t0 + 22)] = False

    sig = np.array([1.4826 * float(np.median(np.abs(U[i, quiet] - np.median(U[i, quiet])))) for i in range(len(OBS))])
    Z = U / np.maximum(sig[:, None], 0.1)

    h5 = np.zeros(len(OBS))
    for ep in eps.values():
        t_ref = min(r[1] for r in ep["rows"])
        lo, hi = max(0, t_ref - 9), min(T, t_ref + 10)
        best_o, best_t, best_z = None, 10**9, -1.0
        for i in range(len(OBS)):
            az = np.abs(Z[i, lo:hi])
            for k in range(len(az) - 1):
                if az[k] >= 3.5 and az[k + 1] >= 3.5:
                    th = lo + k
                    pz = float(np.max(az))
                    if th < best_t or (th == best_t and pz > best_z):
                        best_t, best_o, best_z = th, i, pz
                    break
        if best_o is None:
            best_o = min(ep["rows"], key=lambda r: (r[1], -r[2]))[0]
        h5[best_o] += ep["dur"]

    wb = openpyxl.load_workbook(os.path.join(tdir, "radiometry_ops_schedule_FY27.xlsx"), data_only=True)
    ws = wb["Spectral_Duty"]
    out = {}
    tiers = {}
    for obs, tier, duty, _ in ws.iter_rows(min_row=2, values_only=True):
        if obs is None:
            continue
        tiers[obs] = tier
        out[obs] = float(h5[O_IDX[obs]] / 5.0 * float(duty))
    wb.close()
    return out, tiers


def verify_step3(tdir):
    certs = json.load(open(os.path.join(tdir, "pyranometer_acceptance_certs.json"), encoding="utf-8"))
    vhold = {}
    pyr_obs = {}
    for inst in certs["instruments"]:
        ser = inst["pyranometer_serial"]
        pyr_obs[ser] = inst["observatory"]
        latest = max(inst["cert_revisions"], key=lambda r: r["effective_date"])
        vhold[ser] = float(latest["fan_hold_v"])

    bus = {}
    bus_by_obs = {o: [] for o in OBS}
    with open(os.path.join(tdir, "station_dc_power_bus.tsv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            utc_k = dt.datetime.fromisoformat(row["local_clt_time"]).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            vb = float(row["bus_voltage_v"])
            bus[(row["observatory"], utc_k)] = vb
            bus_by_obs[row["observatory"]].append((utc_k, vb))

    dv_list, ghi_list, res_list = [], [], []
    ghi_by_obs_slot = {o: {} for o in OBS}
    with open(os.path.join(tdir, "pyranometer_watchdog_hourly_2022_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            o = row["observatory"]
            ser = row["pyranometer_serial"]
            sl = row["slot_utc"]
            g = float(row["ghi_wm2"])
            r = float(row["qc_residual_wm2"])
            vb = bus[(o, sl)]
            dv_list.append(vb - vhold[ser])
            ghi_list.append(g)
            res_list.append(r)
            ghi_by_obs_slot[o][sl] = g

    dv = np.array(dv_list)
    ghi = np.array(ghi_list)
    res = np.array(res_list)

    mn = dv >= 0.0
    ms = dv < 0.0
    Xn = np.column_stack([np.ones(int(mn.sum())), ghi[mn]])
    s0, s1 = np.linalg.lstsq(Xn, np.abs(res[mn]) * math.sqrt(math.pi / 2.0), rcond=None)[0]
    Xs = np.column_stack([np.ones(int(ms.sum())), ghi[ms] / 1000.0])
    g0, g1 = np.linalg.lstsq(Xs, res[ms], rcond=None)[0]
    st_sd = float(np.std(res[ms] - Xs @ np.array([g0, g1]), ddof=2))

    wb = openpyxl.load_workbook(os.path.join(tdir, "radiometry_ops_schedule_FY27.xlsx"), data_only=True)
    shifts = {}
    checks_yr = 220
    for obs, _, _, sh, chk, _ in wb["Power_Bus_Plan"].iter_rows(min_row=2, values_only=True):
        if obs is not None:
            shifts[obs] = float(sh)
            checks_yr = int(chk)
    wb.close()

    fa_by_tau = {}
    fa_obs_8 = {o: 0.0 for o in OBS}
    for tau in range(6, 17):
        tot = 0.0
        for ser, o in pyr_obs.items():
            pairs = sorted(bus_by_obs[o])
            vbs = np.array([v for _, v in pairs]) + shifts[o]
            gs = np.array([ghi_by_obs_slot[o][sl] for sl, _ in pairs])
            st = (vbs < vhold[ser]).astype(float)
            pn = _norm_abs_tail(0.0, s0 + s1 * gs, tau)
            ps = _norm_abs_tail(g0 + g1 * (gs / 1000.0), st_sd, tau)
            ex = float(np.sum((1.0 - st) * pn + st * ps)) * (checks_yr / float(len(pairs)))
            tot += ex
            if tau == 8:
                fa_obs_8[o] += ex
        fa_by_tau[tau] = tot
    return fa_by_tau, fa_obs_8


def main():
    tmp = tempfile.mkdtemp(prefix="verify-task33-")
    try:
        tdir = os.path.join(tmp, "target")
        gdir = os.path.join(tmp, "golden")
        with zipfile.ZipFile(TARGET_ZIP) as z:
            z.extractall(tdir)
        if os.path.isdir(os.path.join(tdir, "target")):
            tdir = os.path.join(tdir, "target")
        with zipfile.ZipFile(GOLDEN_ZIP) as z:
            z.extractall(gdir)

        s1 = verify_step1(tdir)
        s2, tiers = verify_step2(tdir)
        fa_tau, fa_obs_8 = verify_step3(tdir)

        # Read miss curves from schedule workbook
        wb_ops = openpyxl.load_workbook(os.path.join(tdir, "radiometry_ops_schedule_FY27.xlsx"), data_only=True)
        m_encl, m_up, m_down = {}, {}, {}
        for tau, me, mu, md in wb_ops["Detector_Miss_Curves"].iter_rows(min_row=2, values_only=True):
            if tau is not None:
                m_encl[int(tau)] = float(me)
                m_up[int(tau)] = float(mu)
                m_down[int(tau)] = float(md)
        wb_ops.close()

        # Verify unit cost rates from governance PDF text
        pdf_txt = subprocess.run(
            ["pdftotext", "-layout", os.path.join(tdir, "AURC_Watchdog_Governance_FY26_27.pdf"), "-"],
            capture_output=True, text=True, check=True,
        ).stdout
        assert "985,000" in pdf_txt and "760,000" in pdf_txt and "1,060,000" in pdf_txt

        d_encl = sum(s1.values())
        h_up = sum(s2[o] for o in OBS if tiers[o] == "Upstream")
        h_down = sum(s2[o] for o in OBS if tiers[o] == "Downstream")

        costs = {}
        for tau in range(6, 17):
            costs[tau] = 0.985 * fa_tau[tau] + 0.760 * d_encl * m_encl[tau] + 1.060 * (h_up * m_up[tau] + h_down * m_down[tau])
        best_tau = min(costs, key=lambda t: (costs[t], t))
        assert best_tau == 10, f"Independent verifier got tau={best_tau}, expected 10"

        # Compare against golden XLSX values & submission.md
        wb_g = openpyxl.load_workbook(os.path.join(gdir, "aurc_watchdog_calibration_workbook.xlsx"), data_only=True)
        ws2 = wb_g["Enclosure_Thermal_Drift"]
        g_s1 = {ws2.cell(row=5 + i, column=1).value: float(ws2.cell(row=5 + i, column=5).value) for i in range(6)}
        ws3 = wb_g["Spectral_Cascade_Ledger"]
        g_s2 = {ws3.cell(row=5 + i, column=1).value: float(ws3.cell(row=5 + i, column=5).value) for i in range(6)}
        ws4 = wb_g["Pyranometer_False_Alarms"]
        g_s3_8 = {ws4.cell(row=5 + i, column=1).value: float(ws4.cell(row=5 + i, column=7).value) for i in range(6)}
        wb_g.close()

        for o in OBS:
            assert abs(s1[o] - g_s1[o]) < 0.05, f"Step 1 mismatch {o}: {s1[o]:.2f} vs {g_s1[o]:.2f}"
            assert abs(s2[o] - g_s2[o]) < 0.05, f"Step 2 mismatch {o}: {s2[o]:.2f} vs {g_s2[o]:.2f}"
            assert abs(fa_obs_8[o] - g_s3_8[o]) < 0.05, f"Step 3@8 mismatch {o}: {fa_obs_8[o]:.2f} vs {g_s3_8[o]:.2f}"

        sub = open(SUBMISSION_MD, encoding="utf-8").read()
        for tok in (
            "10 W/m^2",
            f"{s1['Elqui Ridge']:.2f}",
            f"{s1['Copiapo Mesa']:.2f}",
            f"{s2['Huasco Bench']:.2f}",
            f"{s2['Taltal Bluff']:.2f}",
            f"{fa_obs_8['Atacama Crest']:.2f}",
            f"{fa_obs_8['Huasco Bench']:.2f}",
            f"{costs[10]:,.2f}",
        ):
            assert tok in sub, f"Missing verified figure {tok!r} in submission.md"

        prs = Presentation(os.path.join(gdir, "aurc_watchdog_policy_brief.pptx"))
        ptxt = "\n".join(sh.text_frame.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame)
        assert "10 W/m^2" in ptxt and f"{costs[10]:,.2f}" in ptxt

        print(
            f"PASS  verify.py (independent): call={best_tau} W/m^2 (CLP {costs[10]:,.2f} M), "
            f"S1(Elqui={s1['Elqui Ridge']:.2f}, Copiapo={s1['Copiapo Mesa']:.2f}), "
            f"S2(Huasco={s2['Huasco Bench']:.2f}, Taltal={s2['Taltal Bluff']:.2f}), "
            f"S3@8(Atacama={fa_obs_8['Atacama Crest']:.2f}, Huasco={fa_obs_8['Huasco Bench']:.2f}); 18/18 station checks + goldens + submission.md exact match"
        )
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
