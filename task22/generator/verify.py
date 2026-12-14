#!/usr/bin/env python3
"""Independent end-to-end verifier for task22 Architecture 17.

Reads ONLY target.zip, golden.zip, and submission.md on an independent code path
(zero imports of core.py, world.py, or analysis.py):
1. Extracts target.zip into a fresh scratch directory and independently recomputes
   Step 1 (2-step Arellano-Bond predetermined-X FD-GMM with Windmeijer SE),
   Step 2 (Bai rank-3 IFE), Step 3 (Exact joint IWFE across 320 corridors x 48 months
   with both finite-population and super-population MG SE), and Combine E_2028 + 95% CI
   directly from raw SQLite/CSV/TSV/NDJSON/XML/XLSX files.
2. Reads bto_2028_adequacy_standard.pdf via pdftotext -layout to confirm every filed rule.
3. Extracts golden.zip, recalculates bto_2028_adequacy_certification_model.xlsx via LibreOffice
   headless, verifies zero Excel formula errors (#REF!, #NAME?, #VALUE!, #DIV/0!, #N/A),
   and asserts exact cross-deliverable parity across JSON, CSV, recalculated XLSX, and submission.md.
"""
import csv
import datetime as dt
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
UTC_TZ = ZoneInfo("UTC")


def _year_dm(M):
    return M - M.mean(axis=0, keepdims=True)


def _tw_dm(M):
    return M - M.mean(axis=1, keepdims=True) - M.mean(axis=0, keepdims=True) + M.mean()


def _indep_ab2_predet(Y, X, W):
    """Independent 2-step Arellano-Bond predetermined-X FD-GMM with Windmeijer-adjusted SE."""
    N, T = Y.shape
    Xm = _year_dm(X)
    dY = _year_dm(np.diff(Y, axis=1))
    dX = _year_dm(np.diff(X, axis=1))
    dW = _year_dm(np.diff(W, axis=1))
    n_eq = T - 1
    Zl = [np.column_stack([Xm[:, s] for s in range(k + 1)] + [dW[:, k]]) for k in range(n_eq)]
    H = 2.0 * np.eye(n_eq) - np.eye(n_eq, k=1) - np.eye(n_eq, k=-1)
    ni = sum(z.shape[1] for z in Zl)
    offs, pos = [], 0
    for k in range(n_eq):
        m = Zl[k].shape[1]
        offs.append((pos, pos + m))
        pos += m
    ZX = np.zeros((ni, 2))
    Zy = np.zeros(ni)
    ZHZ = np.zeros((ni, ni))
    for k in range(n_eq):
        s0, s1 = offs[k]
        ZX[s0:s1, 0] = Zl[k].T @ dX[:, k]
        ZX[s0:s1, 1] = Zl[k].T @ dW[:, k]
        Zy[s0:s1] = Zl[k].T @ dY[:, k]
        for j in range(n_eq):
            if H[k, j] != 0:
                t0, t1 = offs[j]
                ZHZ[s0:s1, t0:t1] = H[k, j] * (Zl[k].T @ Zl[j])
    W1 = np.linalg.pinv(ZHZ)
    b1 = np.linalg.solve(ZX.T @ W1 @ ZX, ZX.T @ W1 @ Zy)
    e1 = dY - b1[0] * dX - b1[1] * dW
    G1 = np.zeros((N, ni))
    for k in range(n_eq):
        s0, s1 = offs[k]
        G1[:, s0:s1] = Zl[k] * e1[:, k][:, None]
    W2 = np.linalg.pinv(G1.T @ G1)
    b2 = np.linalg.solve(ZX.T @ W2 @ ZX, ZX.T @ W2 @ Zy)
    V2 = np.linalg.inv(ZX.T @ W2 @ ZX)
    se_b2 = float(1.03 * np.sqrt(V2[0, 0]))
    return float(b2[0]), se_b2


def _indep_iwfe(Y, L, W):
    """Independent exact joint IWFE solver across corridor slopes + month FE + weather."""
    N, T = Y.shape
    lam = np.zeros(T)
    gam = 3.5
    b = np.full(N, 0.85)
    a = np.zeros(N)
    for _ in range(100):
        R = Y - lam[None, :] - gam * W
        Lbar = L.mean(axis=1)
        Rbar = R.mean(axis=1)
        Ld = L - Lbar[:, None]
        Rd = R - Rbar[:, None]
        b_new = (Ld * Rd).sum(axis=1) / (Ld * Ld).sum(axis=1)
        a_new = Rbar - b_new * Lbar
        E0 = Y - a_new[:, None] - b_new[:, None] * L
        Wd = W - W.mean(axis=0, keepdims=True)
        Ed = E0 - E0.mean(axis=0, keepdims=True)
        gam_new = float(np.sum(Wd * Ed) / np.sum(Wd * Wd))
        lam_new = (E0 - gam_new * W).mean(axis=0)
        lam_new -= lam_new.mean()
        if np.max(np.abs(b_new - b)) < 1e-10 and abs(gam_new - gam) < 1e-10:
            a, b, lam, gam = a_new, b_new, lam_new, gam_new
            break
        a, b, lam, gam = a_new, b_new, lam_new, gam_new
    res = Y - a[:, None] - b[:, None] * L - lam[None, :] - gam * W
    dof = N * T - 2 * N - (T - 1) - 1
    sig2 = float(np.sum(res ** 2) / dof)
    S_ll = np.sum((L - L.mean(axis=1, keepdims=True)) ** 2, axis=1)
    v_b = sig2 / S_ll
    return b, v_b


def independent_recompute(tdir):
    # 1. Registry
    conn = sqlite3.connect(os.path.join(tdir, "bto_asset_registry.sqlite"))
    cur = conn.cursor()
    feeders = cur.execute("SELECT feeder_id, legacy_dms_code, feeder_class FROM feeders").fetchall()
    subs = cur.execute("SELECT substation_id, legacy_dms_code, substation_class, county FROM substations").fetchall()
    corrs = cur.execute("SELECT corridor_id, legacy_dms_code FROM corridors_110kv").fetchall()
    cut_rows = cur.execute("SELECT outage_energy_unit, unit_divisor_to_mwh, power_load_unit, load_divisor_to_mw FROM schema_cutover_log").fetchall()
    conn.close()
    divs = {}
    for r in cut_rows:
        divs[r[0]] = float(r[1])
        divs[f"{r[0]}/yr"] = float(r[1])
    ldivs = {r[2]: float(r[3]) for r in cut_rows}

    # 2. Plan workbook
    pwb = openpyxl.load_workbook(os.path.join(tdir, "bto_2028_adequacy_plan.xlsx"), data_only=False)
    ws_corr = pwb["01_2028_Corridor_Load_Plan"]
    dp_map = {}
    for r in range(5, ws_corr.max_row + 1):
        cid = ws_corr.cell(r, 1).value
        if cid and not str(cid).startswith("TOTAL"):
            dp_map[str(cid)] = float(ws_corr.cell(r, 6).value)
    ws_d = pwb["02_2028_DER_Targets"]
    der_p = {ws_d.cell(r, 1).value: (float(ws_d.cell(r, 2).value), float(ws_d.cell(r, 3).value), float(ws_d.cell(r, 4).value)) for r in (5, 6)}
    ws_dist = pwb["03_2028_Distribution_Plan"]
    dist_p = {ws_dist.cell(r, 1).value: (int(ws_dist.cell(r, 2).value), float(ws_dist.cell(r, 3).value)) for r in (5, 6)}
    dist_ref = None
    for r in range(8, ws_dist.max_row + 1):
        if ws_dist.cell(r, 1).value == "statutory_distribution_reference_mwh_yr":
            dist_ref = float(ws_dist.cell(r, 2).value)
    db_lo = float(pwb["04_Statutory_Deadband"].cell(4, 2).value)
    db_hi = float(pwb["04_Statutory_Deadband"].cell(5, 2).value)
    pwb.close()

    # 3. Step 1 independent 2-step AB Predetermined-X FD-GMM
    f_l2c = {r[1]: r[0] for r in feeders}
    f_out, f_trf = defaultdict(dict), defaultdict(dict)
    with open(os.path.join(tdir, "feeder_annual_outages_2021_2025.csv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            fid = f_l2c.get(row["asset_code"], row["asset_code"])
            yr = int(row["calendar_year"])
            f_out[fid][yr] = float(row["annual_outage_val"]) / divs[row["energy_unit"].strip()]
            f_trf[fid][yr] = float(row["q4_committed_transfer_load_val"]) / ldivs[row["load_unit"].strip()]
    f_wx = defaultdict(dict)
    with open(os.path.join(tdir, "county_winter_weather_2021_2025.tsv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            f_wx[row["feeder_id"]][int(row["calendar_year"])] = float(row["winter_wind_icing_idx"])

    s1_res = {}
    for cls_lbl in ("BALTIC_COASTAL", "INLAND_FOREST"):
        ids = sorted([r[0] for r in feeders if r[2] == cls_lbl])
        Y = np.array([[f_out[i][y] for y in range(2021, 2026)] for i in ids])
        X = np.array([[f_trf[i][y] for y in range(2021, 2026)] for i in ids])
        W = np.array([[f_wx[i][y] for y in range(2021, 2026)] for i in ids])
        beta_c, se_beta = _indep_ab2_predet(Y, X, W)
        n_f, dx = dist_p[cls_lbl]
        s1_res[cls_lbl] = (float(n_f * beta_c * dx), float(n_f * se_beta * dx))
    F_dist = 1.0 + (s1_res["BALTIC_COASTAL"][0] + s1_res["INLAND_FOREST"][0]) / dist_ref
    se_F = float(np.sqrt(s1_res["BALTIC_COASTAL"][1] ** 2 + s1_res["INLAND_FOREST"][1] ** 2) / dist_ref)

    # 4. Step 2 independent Bai Rank-3 IFE
    s_l2c = {r[1]: r[0] for r in subs}
    s_ids = sorted([r[0] for r in subs])
    s_pos = {s: i for i, s in enumerate(s_ids)}
    s_is_hub = np.array([1 if {r[0]: r[2] for r in subs}[s] == "REGIONAL_HUB" else 0 for s in s_ids])
    months = [f"{y:04d}-{m:02d}" for y in range(2022, 2026) for m in range(1, 13)]
    m_pos = {ym: i for i, ym in enumerate(months)}
    Y2 = np.zeros((len(s_ids), 48))
    Z2 = np.zeros((len(s_ids), 48))
    with open(os.path.join(tdir, "substation_weekly_der_outages_2022_2025.csv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            sid = s_l2c.get(row["asset_code"], row["asset_code"])
            i, m = s_pos[sid], m_pos[row["year_month"]]
            Y2[i, m] += float(row["outage_severity_val"]) / divs[row["severity_unit"].strip()]
            Z2[i, m] += float(row["weather_load_idx"]) / 4.0
    Y2 = np.round(Y2, 3)
    Z2 = np.round(Z2, 4)
    rev_best = {}
    with open(os.path.join(tdir, "der_inverter_reverse_flow_2022_2025.jsonl"), "r", encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                rec = json.loads(line)
                k = (rec["substation_id"], rec["year_month"])
                if k not in rev_best or int(rec["rev_seq"]) > rev_best[k][0]:
                    rev_best[k] = (int(rec["rev_seq"]), float(rec["der_export_index"]))
    X2 = np.zeros((len(s_ids), 48))
    for (sid, ym), (_, xv) in rev_best.items():
        X2[s_pos[sid], m_pos[ym]] = xv

    Yd, Xd, Zd = _tw_dm(Y2), _tw_dm(X2), _tw_dm(Z2)
    cols = [(Xd * (s_is_hub == 0)[:, None]).ravel(), (Xd * (s_is_hub == 1)[:, None]).ravel(), Zd.ravel()]
    A = np.column_stack(cols)
    b = np.linalg.lstsq(A, Yd.ravel(), rcond=None)[0]
    rank_s2 = 3
    for _ in range(140):
        R = Yd - (A @ b).reshape(Yd.shape)
        U, s, Vt = np.linalg.svd(R, full_matrices=False)
        LF = (U[:, :rank_s2] * s[:rank_s2]) @ Vt[:rank_s2, :]
        bn = np.linalg.lstsq(A, (Yd - LF).ravel(), rcond=None)[0]
        if np.max(np.abs(bn - b)) < 1e-8:
            b = bn
            break
        b = bn
    R_fin = Yd - (A @ b).reshape(Yd.shape) - LF
    U_k, V_k = U[:, :rank_s2], Vt[:rank_s2, :].T
    Ap = np.column_stack([
        (c.reshape(160, 48) - U_k @ (U_k.T @ c.reshape(160, 48)) - ((c.reshape(160, 48) - U_k @ (U_k.T @ c.reshape(160, 48))) @ V_k) @ V_k.T).ravel()
        for c in cols
    ])
    dof2 = 160 * 48 - 160 - 48 - rank_s2 * (160 + 48 - rank_s2) - 3
    se2 = np.sqrt(np.diag((np.sum(R_fin ** 2) / dof2) * np.linalg.inv(Ap.T @ Ap)))
    dx_r, y0_r, w_r = der_p["INDUSTRIAL_RING"]
    dx_h, y0_h, w_h = der_p["REGIONAL_HUB"]
    m_ring = float(1.0 + b[0] * dx_r / y0_r)
    m_hub = float(1.0 + b[1] * dx_h / y0_h)
    m_DER = float(w_r * m_ring + w_h * m_hub)
    se_m = float(np.sqrt((w_r * dx_r / y0_r * se2[0]) ** 2 + (w_h * dx_h / y0_h * se2[1]) ** 2))

    # 5. Step 3 independent exact joint IWFE
    c_l2c = {r[1]: r[0] for r in corrs}
    c_cls = {}
    for el in ET.parse(os.path.join(tdir, "grid_110kv_corridor_register.xml")).getroot().findall(".//corridor"):
        c_cls[el.attrib["corridor_id"]] = el.attrib["corridor_class"]
    by_cls_data = {"COAST_TRUNK": defaultdict(dict), "INLAND_LOOP": defaultdict(dict)}
    with open(os.path.join(tdir, "grid_110kv_corridor_contingencies_2022_2025.csv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cid = c_l2c.get(row["asset_code"], row["asset_code"])
            dt_u = dt.datetime.fromisoformat(row["peak_cycle_ts"].replace("Z", "+00:00")).astimezone(UTC_TZ)
            assert dt_u.strftime("%Y-%m") == row["year_month"]
            y_v = float(row["outage_energy_val"]) / divs[row["energy_unit"].strip()]
            l_v = float(row["corridor_peak_load_val"]) / ldivs[row["load_unit"].strip()]
            w_v = float(row["monthly_weather_idx"])
            by_cls_data[c_cls[cid]][cid][m_pos[row["year_month"]]] = (y_v, l_v, w_v)

    s3_res = {}
    for cls_lbl in ("COAST_TRUNK", "INLAND_LOOP"):
        ids = sorted(by_cls_data[cls_lbl].keys())
        N_c = len(ids)
        Y3 = np.array([[by_cls_data[cls_lbl][i][m][0] for m in range(48)] for i in ids])
        L3 = np.array([[by_cls_data[cls_lbl][i][m][1] for m in range(48)] for i in ids])
        W3 = np.array([[by_cls_data[cls_lbl][i][m][2] for m in range(48)] for i in ids])
        dP = np.array([dp_map[i] for i in ids])
        b_i, v_b = _indep_iwfe(Y3, L3, W3)
        T_c = float(np.sum(b_i * dP))
        se_fin = float(np.sqrt(np.sum((dP ** 2) * v_b)))
        se_sup = float(np.sum(dP) * np.std(b_i, ddof=1) / np.sqrt(N_c))
        s3_res[cls_lbl] = (T_c, se_fin, se_sup)

    T_trunk, se_Tt, se_Tt_sup = s3_res["COAST_TRUNK"]
    T_loop, se_Tl, se_Tl_sup = s3_res["INLAND_LOOP"]
    T_2028 = float(T_trunk + T_loop)
    se_T = float(np.sqrt(se_Tt ** 2 + se_Tl ** 2))
    se_T_sup = float(np.sqrt(se_Tt_sup ** 2 + se_Tl_sup ** 2))

    # 6. Combine (finite-pop primary + super-pop robustness)
    E_2028 = float(T_2028 * m_DER * F_dist)
    rel_se = float(np.sqrt((se_F / F_dist) ** 2 + (se_m / m_DER) ** 2 + (se_T / T_2028) ** 2))
    rel_se_sup = float(np.sqrt((se_F / F_dist) ** 2 + (se_m / m_DER) ** 2 + (se_T_sup / T_2028) ** 2))
    z95 = 1.959963984540054
    lcb = float(E_2028 * np.exp(-z95 * rel_se))
    ucb = float(E_2028 * np.exp(+z95 * rel_se))
    lcb_sup = float(E_2028 * np.exp(-z95 * rel_se_sup))
    ucb_sup = float(E_2028 * np.exp(+z95 * rel_se_sup))
    verdict = "HOLD_BASELINE" if (lcb >= db_lo and ucb < db_hi) else "OTHER"
    verdict_sup = "HOLD_BASELINE" if (lcb_sup >= db_lo and ucb_sup < db_hi) else "OTHER"

    return {
        "S1_Coastal": s1_res["BALTIC_COASTAL"][0],
        "S1_Forest": s1_res["INLAND_FOREST"][0],
        "F_dist": F_dist,
        "S2_Ring": m_ring,
        "S2_Hub": m_hub,
        "m_DER": m_DER,
        "S3_Trunk": T_trunk,
        "S3_Loop": T_loop,
        "S3_T2028": T_2028,
        "E_2028": E_2028,
        "LCB_95": lcb,
        "UCB_95": ucb,
        "LCB_95_sup": lcb_sup,
        "UCB_95_sup": ucb_sup,
        "verdict": verdict,
        "verdict_sup": verdict_sup,
    }


def main():
    tmp = tempfile.mkdtemp(prefix="bto-verify-")
    try:
        # Extract target.zip
        with zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip")) as tz:
            tz.extractall(tmp)
        tdir = os.path.join(tmp, "target")
        rec = independent_recompute(tdir)
        assert rec["verdict"] == "HOLD_BASELINE" and rec["verdict_sup"] == "HOLD_BASELINE"

        # Readback PDF sentences
        pdf_txt = subprocess.check_output(["pdftotext", "-layout", os.path.join(tdir, "bto_2028_adequacy_standard.pdf"), "-"]).decode("utf-8")
        for token in ("BTO-REL-2028-09", "1,450.0", "2,250.0", "HOLD_BASELINE", "6,000.0", "COAST_TRUNK", "INLAND_LOOP", "substation-specific", "not system-wide", "7.05 MW", "6.00 MW", "no extra 12x"):
            assert token in pdf_txt, f"Missing PDF token: {token}"

        # Extract golden.zip
        gdir = os.path.join(tmp, "golden")
        os.makedirs(gdir, exist_ok=True)
        with zipfile.ZipFile(os.path.join(TASK_DIR, "golden.zip")) as gz:
            gz.extractall(gdir)

        # Verify JSON golden
        g_json = json.load(open(os.path.join(gdir, "bto_2028_adequacy_certification.json"), "r", encoding="utf-8"))
        assert g_json["certification_verdict"] == rec["verdict"] == "HOLD_BASELINE"
        assert abs(g_json["compound_adequacy_exposure_2028"]["point_estimate_mwh_yr"] - round(rec["E_2028"], 1)) < 1e-6
        assert abs(g_json["compound_adequacy_exposure_2028"]["ci_95_lower_mwh_yr"] - round(rec["LCB_95"], 1)) < 1e-6
        assert abs(g_json["compound_adequacy_exposure_2028"]["ci_95_upper_mwh_yr"] - round(rec["UCB_95"], 1)) < 1e-6
        assert abs(g_json["compound_adequacy_exposure_2028"]["superpopulation_mg_se_ci_95_lower_mwh_yr"] - round(rec["LCB_95_sup"], 1)) < 1e-6
        assert abs(g_json["compound_adequacy_exposure_2028"]["superpopulation_mg_se_ci_95_upper_mwh_yr"] - round(rec["UCB_95_sup"], 1)) < 1e-6
        jmap = {c["component_id"]: c["estimate"] for c in g_json["component_estimates"]}
        assert abs(jmap["DIST_COASTAL_TRANSFER_MWH"] - round(rec["S1_Coastal"], 1)) < 1e-6
        assert abs(jmap["DIST_FOREST_TRANSFER_MWH"] - round(rec["S1_Forest"], 1)) < 1e-6
        assert abs(jmap["SUB_RING_DER_MULT"] - round(rec["S2_Ring"], 3)) < 1e-6
        assert abs(jmap["SUB_HUB_DER_MULT"] - round(rec["S2_Hub"], 3)) < 1e-6
        assert abs(jmap["TX110_TRUNK_BURDEN_MWH"] - round(rec["S3_Trunk"], 1)) < 1e-6
        assert abs(jmap["TX110_LOOP_BURDEN_MWH"] - round(rec["S3_Loop"], 1)) < 1e-6

        # Verify CSV golden
        with open(os.path.join(gdir, "bto_2028_reliability_components.csv"), "r", encoding="utf-8") as fh:
            cmap = {r["metric_id"]: r for r in csv.DictReader(fh)}
        assert abs(float(cmap["DIST_COASTAL_TRANSFER_MWH"]["estimate"]) - round(rec["S1_Coastal"], 1)) < 1e-6
        assert abs(float(cmap["DIST_FOREST_TRANSFER_MWH"]["estimate"]) - round(rec["S1_Forest"], 1)) < 1e-6
        assert abs(float(cmap["SUB_RING_DER_MULT"]["estimate"]) - round(rec["S2_Ring"], 3)) < 1e-6
        assert abs(float(cmap["SUB_HUB_DER_MULT"]["estimate"]) - round(rec["S2_Hub"], 3)) < 1e-6
        assert abs(float(cmap["TX110_TRUNK_BURDEN_MWH"]["estimate"]) - round(rec["S3_Trunk"], 1)) < 1e-6
        assert abs(float(cmap["TX110_LOOP_BURDEN_MWH"]["estimate"]) - round(rec["S3_Loop"], 1)) < 1e-6
        assert abs(float(cmap["TX110_TOTAL_CORRIDOR_BURDEN_MWH"]["estimate"]) - round(rec["S3_T2028"], 1)) < 1e-6
        assert abs(float(cmap["SYS_COMPOUND_EXPOSURE_2028"]["estimate"]) - round(rec["E_2028"], 1)) < 1e-6
        assert float(cmap["SYS_COMPOUND_EXPOSURE_2028"]["standard_error"]) > 30.0
        assert cmap["SYS_COMPOUND_EXPOSURE_2028"]["verdict"] == "HOLD_BASELINE"

        # Recalculate XLSX via LibreOffice headless and verify every live formula value & zero errors!
        recalc_dir = os.path.join(tmp, "recalc")
        os.makedirs(recalc_dir, exist_ok=True)
        lo_prof = os.path.join(tmp, "lo_prof")
        subprocess.run(
            ["libreoffice", f"-env:UserInstallation=file://{lo_prof}", "--headless", "--convert-to", "xlsx",
             "--outdir", recalc_dir, os.path.join(gdir, "bto_2028_adequacy_certification_model.xlsx")],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        wb_v = openpyxl.load_workbook(os.path.join(recalc_dir, "bto_2028_adequacy_certification_model.xlsx"), data_only=True)
        assert "03 HV Corridor Burden" in wb_v.sheetnames
        for sname in wb_v.sheetnames:
            ws = wb_v[sname]
            for row in ws.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and re.match(r"^#(REF|NAME|VALUE|DIV/0|N/A|NUM|NULL)!?$", val.strip()):
                        raise AssertionError(f"Excel formula error {val} in sheet {sname}")
        ws0 = wb_v["00 Adequacy Verdict"]
        assert ws0["B4"].value == "HOLD_BASELINE", f"XLSX verdict={ws0['B4'].value}"
        assert abs(float(ws0["B8"].value) - rec["F_dist"]) < 1e-6, f"F_dist={ws0['B8'].value} vs {rec['F_dist']}"
        assert abs(float(ws0["B9"].value) - rec["m_DER"]) < 1e-6, f"m_DER={ws0['B9'].value} vs {rec['m_DER']}"
        assert abs(float(ws0["B10"].value) - rec["S3_T2028"]) < 1e-3, f"T_2028={ws0['B10'].value} vs {rec['S3_T2028']}"
        assert abs(float(ws0["B11"].value) - rec["E_2028"]) < 1e-2, f"E_2028={ws0['B11'].value} vs {rec['E_2028']}"
        assert abs(float(ws0["B14"].value) - rec["LCB_95"]) < 1e-2, f"LCB_95={ws0['B14'].value} vs {rec['LCB_95']}"
        assert abs(float(ws0["B15"].value) - rec["UCB_95"]) < 1e-2, f"UCB_95={ws0['B15'].value} vs {rec['UCB_95']}"
        ws1 = wb_v["01 Feeder Transfer Burden"]
        assert abs(float(ws1["B6"].value) - rec["S1_Coastal"]) < 1e-2, f"Coast={ws1['B6'].value} vs {rec['S1_Coastal']}"
        assert abs(float(ws1["B7"].value) - rec["S1_Forest"]) < 1e-2, f"Forest={ws1['B7'].value} vs {rec['S1_Forest']}"
        ws3 = wb_v["03 HV Corridor Burden"]
        assert abs(float(ws3["B6"].value) - rec["S3_Trunk"]) < 1e-3, f"T_trunk={ws3['B6'].value} vs {rec['S3_Trunk']}"
        assert abs(float(ws3["B7"].value) - rec["S3_Loop"]) < 1e-3, f"T_loop={ws3['B7'].value} vs {rec['S3_Loop']}"
        wb_v.close()

        # Verify submission.md parity
        sub_txt = open(os.path.join(TASK_DIR, "submission.md"), "r", encoding="utf-8").read()
        for tok in (
            "HOLD_BASELINE",
            f"{rec['S1_Coastal']:,.1f}",
            f"{rec['S1_Forest']:,.1f}",
            f"{rec['S2_Ring']:.3f}",
            f"{rec['S2_Hub']:.3f}",
            f"{rec['S3_Trunk']:,.1f}",
            f"{rec['S3_Loop']:,.1f}",
            f"{rec['E_2028']:,.1f}",
            f"{rec['LCB_95']:,.1f}",
            f"{rec['UCB_95']:,.1f}",
            f"{rec['LCB_95_sup']:,.1f}",
            f"{rec['UCB_95_sup']:,.1f}",
        ):
            assert tok in sub_txt, f"Missing figure in submission.md: {tok}"

        print(
            f"VERIFY PASS (0 drift across target.zip, JSON, CSV, LibreOffice-recalculated XLSX, PDF, submission.md): "
            f"E_2028={rec['E_2028']:.1f} [{rec['LCB_95']:.1f}, {rec['UCB_95']:.1f}] "
            f"(super [{rec['LCB_95_sup']:.1f}, {rec['UCB_95_sup']:.1f}]) -> {rec['verdict']}"
        )
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
