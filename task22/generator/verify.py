#!/usr/bin/env python3
"""
task22/generator/verify.py -- Architecture 12
Completely independent verifier (imports ZERO generator modules: no core.py,
no analysis.py, no world.py). Reads ONLY task22/target/, task22/golden/,
task22/submission.md, and task22/generator/figures.json, recomputes every
graded Step 1, Step 2, Step 3, N=960 depot-panel FE, and monthly utilization
figure from scratch, evaluates the golden workbook via LibreOffice Calc, and
asserts exact parity.
"""
import csv
import json
import os
import shutil
import sqlite3
import subprocess
import tempfile

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
GOLDEN = os.path.join(TASK_DIR, "golden")
CLASSES = ["ALPINE_OVERHEAD", "VALLEY_OVERHEAD", "URBAN_CABLE"]


def _demean_2way(v, g1, g2, n1, n2):
    r = v.astype(float).copy()
    for _ in range(35):
        m1 = np.bincount(g1, weights=r, minlength=n1) / np.maximum(np.bincount(g1, minlength=n1), 1)
        r -= m1[g1]
        m2 = np.bincount(g2, weights=r, minlength=n2) / np.maximum(np.bincount(g2, minlength=n2), 1)
        r -= m2[g2]
    return r


def main():
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))

    # 1. Read 2028 Operating Plan XLSX independently & verify exact stock-flow conservation
    wb_p = openpyxl.load_workbook(os.path.join(TARGET, "stnb_2028_network_and_roster_plan.xlsx"), data_only=True)
    sub_rows = list(wb_p["2028 Substation Circuit Plan"].iter_rows(min_row=2, values_only=True))
    subs = [r[0] for r in sub_rows]
    s_map = {s: i for i, s in enumerate(subs)}
    km28 = np.array([
        sum(float(r[2]) for r in sub_rows) / 100.0,
        sum(float(r[3]) for r in sub_rows) / 100.0,
        sum(float(r[4]) for r in sub_rows) / 100.0,
    ])
    ros_rows = list(wb_p["2028 Monthly Roster Plan"].iter_rows(min_row=2, values_only=True))
    for idx_r in range(1, len(ros_rows)):
        assert ros_rows[idx_r][1] == ros_rows[idx_r - 1][1] + ros_rows[idx_r][2] - ros_rows[idx_r][3], (
            f"Stock-flow error at {ros_rows[idx_r][0]}"
        )
    h_dec27 = float([r[2] for r in ros_rows if str(r[0]) == "2027-12"][0])
    r28 = [r for r in ros_rows if str(r[0]).startswith("2028-")]
    fte28 = np.array([float(r[1]) for r in r28])
    h0_28 = np.array([float(r[2]) for r in r28])
    ex_28 = np.array([float(r[3]) for r in r28])
    h1_28 = np.concatenate([[h_dec27], h0_28[:-1]])

    wav_rows = list(wb_p["Depot Procurement Waves"].iter_rows(min_row=2, values_only=True))
    dep_list = [r[0] for r in wav_rows]
    d_map = {d: i for i, d in enumerate(dep_list)}
    dep_wave_yr = {r[0]: int(str(r[3])[:4]) for r in wav_rows}
    thr = float(list(wb_p["Threshold Schedule"].iter_rows(min_row=2, values_only=True))[0][1])
    wb_p.close()
    print("VERIFY PASS  2028 Monthly Roster Plan exact stock-flow conservation")

    # 2. Step 1 independent recomputation from SQLite
    yms = [f"{y:04d}-{m:02d}" for y in range(2022, 2027) for m in range(1, 13)]
    ym_map = {ym: t for t, ym in enumerate(yms)}
    L = np.zeros((len(subs), 60, 3))
    Y = np.zeros((len(subs), 60))
    conn = sqlite3.connect(os.path.join(TARGET, "stnb_grid_operations.sqlite"))
    for sub, _d, ym, a, v, u, _kv in conn.execute("SELECT * FROM substation_circuit_inventory"):
        L[s_map[sub], ym_map[ym], :] = [a / 100.0, v / 100.0, u / 100.0]
    for sub, ym, _t, _m, sust, _up in conn.execute("SELECT * FROM scada_monthly_trips"):
        Y[s_map[sub], ym_map[ym]] = float(sust)
    conn.close()

    rates = np.zeros((12, 3))
    for m in range(12):
        idx = [t for t in range(60) if t % 12 == m]
        X = L[:, idx, :].reshape(-1, 3)
        y = Y[:, idx].reshape(-1)
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        b = np.maximum(b, 0.05)
        for _ in range(8):
            wt = 1.0 / np.maximum(X @ b, 0.5)
            b = np.linalg.solve((X * wt[:, None]).T @ X, (X * wt[:, None]).T @ y)
            b = np.maximum(b, 0.05)
        rates[m] = b
    lam28 = rates * km28[None, :]

    assert abs(lam28[:, 0].sum() - figs["step1_golden"]["S1_Ann_Alpine"]) < 0.02
    assert abs(lam28[:, 2].sum() - figs["step1_golden"]["S1_Ann_Urban"]) < 0.02
    assert abs(lam28[10, 0] - figs["step1_golden"]["S1_Nov_Alpine"]) < 0.02
    assert abs(lam28[6, 2] - figs["step1_golden"]["S1_Jul_Urban"]) < 0.02
    print("VERIFY PASS  Step 1 independent recomputation exact match")

    # 3. Step 2 independent recomputation from CSV + NDJSON
    wos = []
    with open(os.path.join(TARGET, "work_order_dispatch_archive_2022_2023.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            wos.append((r["dispatch_date"], r["depot_name"], r["feeder_class"], float(r["crew_hours_actual"]), float(r["rfi_kit_used"])))
    latest = {}
    with open(os.path.join(TARGET, "work_order_dispatch_revisions_2024_2026.jsonl"), encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            wid = rec["work_order_id"]
            if wid not in latest or int(rec["revision_seq"]) > int(latest[wid]["revision_seq"]):
                latest[wid] = rec
    for wid, rec in latest.items():
        wos.append((rec["dispatch_date"], rec["depot_name"], rec["feeder_class"], float(rec["crew_hours_actual"]), float(rec["rfi_kit_used"])))
    assert len(wos) == 28000

    d28, sav28 = {}, {}
    for ci, cls in enumerate(CLASSES):
        sub_w = [r for r in wos if r[2] == cls]
        yv = np.array([r[3] for r in sub_w])
        Dv = np.array([r[4] for r in sub_w])
        if ci == 2:
            d28[cls] = float(yv.mean())
            sav28[cls] = 0.0
            continue
        depv = np.array([d_map[r[1]] for r in sub_w])
        ymv = np.array([(int(r[0][:4]) - 2022) * 12 + (int(r[0][5:7]) - 1) for r in sub_w])
        Zv = np.array([1.0 if int(r[0][:4]) >= dep_wave_yr[r[1]] else 0.0 for r in sub_w])
        uniq_t, t_inv = np.unique(ymv, return_inverse=True)
        yt = _demean_2way(yv, depv, t_inv, len(dep_list), len(uniq_t))
        Dt = _demean_2way(Dv, depv, t_inv, len(dep_list), len(uniq_t))
        Zt = _demean_2way(Zv, depv, t_inv, len(dep_list), len(uniq_t))
        delta = float((Zt @ yt) / (Zt @ Dt))
        d0 = float(np.mean(yv - delta * Dv))
        d28[cls] = d0 + delta
        sav28[cls] = -delta

    assert abs(d28["ALPINE_OVERHEAD"] - figs["step2_golden"]["S2_D_Alpine"]) < 0.001
    assert abs(d28["VALLEY_OVERHEAD"] - figs["step2_golden"]["S2_D_Valley"]) < 0.001
    assert abs(sav28["ALPINE_OVERHEAD"] - figs["step2_golden"]["S2_Sav_Alpine"]) < 0.001
    assert abs(sav28["VALLEY_OVERHEAD"] - figs["step2_golden"]["S2_Sav_Valley"]) < 0.001
    print("VERIFY PASS  Step 2 independent recomputation exact match")

    # 4. Step 3 independent recomputation (both N=60 system OLS and N=960 depot-month panel FE)
    dep_fte = np.zeros((16, 60))
    dep_h0 = np.zeros((16, 60))
    dep_ex = np.zeros((16, 60))
    dec21_h = np.zeros(16)
    with open(os.path.join(TARGET, "depot_roster_transfers_2022_2026.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            di = d_map[r["depot_name"]]
            ym = r["year_month"]
            if ym == "2021-12":
                dec21_h[di] = float(r["external_hires"])
            elif ym in ym_map:
                t = ym_map[ym]
                dep_fte[di, t] = float(r["closing_fte"])
                dep_h0[di, t] = float(r["external_hires"])
                dep_ex[di, t] = float(r["external_departures"])
    dep_h1 = np.zeros((16, 60))
    dep_h1[:, 0] = dec21_h
    dep_h1[:, 1:] = dep_h0[:, :-1]

    ts_lat = {}
    with open(os.path.join(TARGET, "field_crew_timesheets_2022_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tid = r["timesheet_id"]
            rev = int(r["entry_revision"])
            if tid not in ts_lat or rev > ts_lat[tid][0]:
                ts_lat[tid] = (rev, d_map[r["depot_name"]], ym_map[r["year_month"]], float(r["emergency_restoration_available_hrs"]))
    dep_cap = np.zeros((16, 60))
    for _rev, di, t, h in ts_lat.values():
        dep_cap[di, t] += h

    fte_h = dep_fte.sum(axis=0)
    h0_h = dep_h0.sum(axis=0)
    h1_h = dep_h1.sum(axis=0)
    ex_h = dep_ex.sum(axis=0)
    cap_h = dep_cap.sum(axis=0)
    M = np.zeros((60, 12))
    for t in range(60):
        M[t, t % 12] = 1.0
    X3 = np.column_stack([fte_h, h0_h, h1_h, ex_h, M])
    b3, *_ = np.linalg.lstsq(X3, cap_h, rcond=None)
    cap28 = np.column_stack([fte28, h0_28, h1_28, ex_28, np.eye(12)]) @ b3
    q4_drag = float(-(b3[1] * h0_28[9:].sum() + b3[2] * h1_28[9:].sum() + b3[3] * ex_28[9:].sum()))

    assert abs(cap28[9] - figs["step3_golden"]["S3_Cap_Oct"]) < 0.05
    assert abs(cap28[10] - figs["step3_golden"]["S3_Cap_Nov"]) < 0.05
    assert abs(cap28[11] - figs["step3_golden"]["S3_Cap_Dec"]) < 0.05
    assert abs(q4_drag - figs["step3_golden"]["S3_Q4_Drag"]) < 0.05

    # Verify N=960 depot-month panel FE independently reproduces exact breach set
    X960, y960 = [], []
    for di in range(16):
        for t in range(60):
            dd = np.zeros(15)
            if di < 15:
                dd[di] = 1.0
            md = np.zeros(12)
            md[t % 12] = 1.0
            X960.append(np.concatenate([[dep_fte[di, t], dep_h0[di, t], dep_h1[di, t], dep_ex[di, t]], dd, md]))
            y960.append(dep_cap[di, t])
    b960, *_ = np.linalg.lstsq(np.array(X960), np.array(y960), rcond=None)
    cap28_960 = b960[0] * fte28 + b960[1] * h0_28 + b960[2] * h1_28 + b960[3] * ex_28 + np.sum(b960[4:19]) + 16.0 * b960[19:31]
    d_vec = np.array([d28[c] for c in CLASSES])
    u28_960 = (lam28 @ d_vec) / cap28_960 * 100.0
    breach_960 = [f"2028-{i + 1:02d}" for i, v in enumerate(u28_960) if v >= thr]
    assert breach_960 == ["2028-07", "2028-11", "2028-12"], f"N=960 panel breach mismatch: {breach_960}"
    print("VERIFY PASS  Step 3 independent recomputation (N=60 + N=960 panel FE) exact match")

    # 5. Combine & verify CSV + Golden XLSX + PDF + Bulletin
    u28 = (lam28 @ d_vec) / cap28 * 100.0
    breach = [f"2028-{i + 1:02d}" for i, v in enumerate(u28) if v >= thr]
    assert breach == ["2028-07", "2028-11", "2028-12"], f"Unexpected breach: {breach}"

    with open(os.path.join(GOLDEN, "stnb_2028_monthly_utilization_timeline.csv"), encoding="utf-8") as f:
        g_rows = list(csv.DictReader(f))
    assert len(g_rows) == 12
    for i, gr in enumerate(g_rows):
        assert abs(float(gr["capacity_load_pct"]) - u28[i]) < 0.02
        exp_call = "MOBILIZE_MUTUAL_AID" if u28[i] >= thr else "BASELINE_CREWS_ONLY"
        assert gr["mobilization_call"] == exp_call
    print("VERIFY PASS  Golden CSV 12-row exact parity")

    work = tempfile.mkdtemp(prefix="verify-calc-")
    try:
        prof = "file://" + os.path.join(work, "profile")
        xlsx_src = os.path.join(GOLDEN, "stnb_2028_mobilization_schedule_model.xlsx")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx", "--outdir", work, xlsx_src],
            check=True, capture_output=True, timeout=120,
        )
        wb_e = openpyxl.load_workbook(os.path.join(work, os.path.basename(xlsx_src)), data_only=True)
        ws_t = wb_e["Mobilization Timeline"]
        for i in range(12):
            assert abs(float(ws_t.cell(8 + i, 3).value) - u28[i]) < 0.03
        wb_e.close()
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print("VERIFY PASS  Golden XLSX formula evaluation exact parity")

    pdf_txt = subprocess.check_output(
        ["pdftotext", "-layout", os.path.join(TARGET, "stnb_2028_mutual_aid_trigger_standard.pdf"), "-"],
        text=True,
    )
    assert "85.0%" in pdf_txt and "MOBILIZE_MUTUAL_AID" in pdf_txt and "30,800" in pdf_txt
    bul_txt = open(os.path.join(TARGET, "it_systems_changeover_bulletin_2025.txt"), encoding="utf-8").read()
    assert "STNB-IT-OPS-2025-07" in bul_txt and "ADMS v4" in bul_txt
    print("VERIFY PASS  Governing PDF and IT bulletin readback verified")

    print("\nINDEPENDENT VERIFY: ALL CHECKS PASSED (0 drift).")


if __name__ == "__main__":
    main()
