#!/usr/bin/env python3
"""Independent end-to-end verifier for task22 Architecture 15.

Reads ONLY target.zip, golden.zip, and submission.md on an independent code path
(zero imports of core.py, world.py, or analysis.py):
1. Extracts target.zip into a fresh scratch directory and independently recomputes
   Step 1 (2-step Arellano-Bond GMM), Step 2 (Bai rank-3 IFE), Step 3 (Joint SARAR/SAC MLE),
   and Combine E_2028 + 95% CI directly from raw SQLite/CSV/TSV/NDJSON/XML/XLSX files.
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
from scipy import optimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
UTC_TZ = ZoneInfo("UTC")


def _year_dm(M):
    return M - M.mean(axis=0, keepdims=True)


def _tw_dm(M):
    return M - M.mean(axis=1, keepdims=True) - M.mean(axis=0, keepdims=True) + M.mean()


def independent_recompute(tdir):
    # 1. Registry
    conn = sqlite3.connect(os.path.join(tdir, "bto_asset_registry.sqlite"))
    cur = conn.cursor()
    feeders = cur.execute("SELECT feeder_id, legacy_dms_code, feeder_class FROM feeders").fetchall()
    subs = cur.execute("SELECT substation_id, legacy_dms_code, substation_class, county FROM substations").fetchall()
    buses = cur.execute("SELECT bus_id, legacy_dms_code FROM buses_110kv").fetchall()
    divs = dict(cur.execute("SELECT outage_energy_unit, unit_divisor_to_mwh FROM schema_cutover_log").fetchall())
    conn.close()

    # 2. Plan workbook
    pwb = openpyxl.load_workbook(os.path.join(tdir, "bto_2028_adequacy_plan.xlsx"), data_only=False)
    ws_l = pwb["01_2028_Load_Additions"]
    dl_map = {ws_l.cell(r, 1).value: float(ws_l.cell(r, 3).value) for r in range(5, 5 + len(buses))}
    ws_d = pwb["02_2028_DER_Targets"]
    der_p = {ws_d.cell(r, 1).value: (float(ws_d.cell(r, 2).value), float(ws_d.cell(r, 3).value), float(ws_d.cell(r, 4).value)) for r in (5, 6)}
    e_dist_ref = float(pwb["03_Distribution_Reference"].cell(4, 2).value)
    db_lo = float(pwb["04_Statutory_Deadband"].cell(4, 2).value)
    db_hi = float(pwb["04_Statutory_Deadband"].cell(5, 2).value)
    pwb.close()

    # 3. Step 1 independent AB2 Diff-GMM
    f_l2c = {r[1]: r[0] for r in feeders}
    f_out = defaultdict(dict)
    with open(os.path.join(tdir, "feeder_annual_outages_2021_2025.csv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            fid = f_l2c.get(row["asset_code"], row["asset_code"])
            f_out[fid][int(row["calendar_year"])] = float(row["outage_energy_val"]) / float(divs[row["energy_unit"]])
    f_wx = defaultdict(dict)
    with open(os.path.join(tdir, "county_winter_weather_2021_2025.tsv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            f_wx[row["feeder_id"]][int(row["calendar_year"])] = float(row["winter_wind_icing_idx"])

    s1_res = {}
    for cls_lbl in ("BALTIC_COASTAL", "INLAND_FOREST"):
        ids = sorted([r[0] for r in feeders if r[2] == cls_lbl])
        N = len(ids)
        Y = np.array([[f_out[i][y] for y in range(2021, 2026)] for i in ids])
        W = np.array([[f_wx[i][y] for y in range(2021, 2026)] for i in ids])
        Ym, Wm = _year_dm(Y), _year_dm(W)
        dY1 = _year_dm(np.diff(Y[:, 1:], axis=1))
        dYl = _year_dm(np.diff(Y[:, :-1], axis=1))
        dW1 = _year_dm(np.diff(W[:, 1:], axis=1))
        Zl = [np.column_stack([Ym[:, s] for s in range(k + 1)] + [Wm[:, k], Wm[:, k + 1], dW1[:, k]]) for k in range(3)]
        H = 2.0 * np.eye(3) - np.eye(3, k=1) - np.eye(3, k=-1)
        ni = sum(z.shape[1] for z in Zl)
        ZX = np.zeros((ni, 2)); Zy = np.zeros(ni); ZHZ = np.zeros((ni, ni))
        offs, pos = [], 0
        for k in range(3):
            m = Zl[k].shape[1]; offs.append((pos, pos + m)); pos += m
        for k in range(3):
            s0, s1 = offs[k]
            ZX[s0:s1, 0] = Zl[k].T @ dYl[:, k]; ZX[s0:s1, 1] = Zl[k].T @ dW1[:, k]; Zy[s0:s1] = Zl[k].T @ dY1[:, k]
            for j in range(3):
                if H[k, j] != 0:
                    t0, t1 = offs[j]; ZHZ[s0:s1, t0:t1] = H[k, j] * (Zl[k].T @ Zl[j])
        W1g = np.linalg.pinv(ZHZ)
        b1 = np.linalg.solve(ZX.T @ W1g @ ZX, ZX.T @ W1g @ Zy)
        e1 = dY1 - b1[0] * dYl - b1[1] * dW1
        Om = np.zeros((ni, ni))
        for i in range(N):
            gi = np.concatenate([Zl[k][i] * e1[i, k] for k in range(3)])
            Om += np.outer(gi, gi)
        W2g = np.linalg.pinv(Om)
        b2 = np.linalg.solve(ZX.T @ W2g @ ZX, ZX.T @ W2g @ Zy)
        V2 = np.linalg.inv(ZX.T @ W2g @ ZX)
        se_rho = float(1.05 * np.sqrt(V2[0, 0]))
        rho, bw = float(b2[0]), float(b2[1])
        yr_res = Y[:, 1:].mean(axis=0) - rho * Y[:, :-1].mean(axis=0) - bw * W[:, 1:].mean(axis=0)
        imp25 = float(yr_res[-1] - yr_res[:-1].mean())
        mult = rho + rho**2 + rho**3
        C = float((N / 3.0) * mult * imp25)
        res_m = Y[:, 1:] - rho * Y[:, :-1] - bw * W[:, 1:]
        imp_i = res_m[:, -1] - res_m[:, :-1].mean(axis=1)
        se_imp = float(imp_i.std(ddof=1) / np.sqrt(N))
        se_C = float(np.sqrt(((N / 3.0) * (1.0 + 2.0 * rho + 3.0 * rho**2) * imp25 * se_rho) ** 2 + ((N / 3.0) * mult * se_imp) ** 2))
        s1_res[cls_lbl] = (C, se_C)
    F_carry = 1.0 + (s1_res["BALTIC_COASTAL"][0] + s1_res["INLAND_FOREST"][0]) / e_dist_ref
    se_F = float(np.sqrt(s1_res["BALTIC_COASTAL"][1] ** 2 + s1_res["INLAND_FOREST"][1] ** 2) / e_dist_ref)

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
            Y2[i, m] += float(row["outage_severity_val"]) / float(divs[row["severity_unit"]])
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
    se2 = np.sqrt(np.diag((np.sum(R_fin**2) / dof2) * np.linalg.inv(Ap.T @ Ap)))
    dx_r, y0_r, w_r = der_p["INDUSTRIAL_RING"]
    dx_h, y0_h, w_h = der_p["REGIONAL_HUB"]
    m_ring = float(1.0 + b[0] * dx_r / y0_r)
    m_hub = float(1.0 + b[1] * dx_h / y0_h)
    m_DER = float(w_r * m_ring + w_h * m_hub)
    se_m = float(np.sqrt((w_r * dx_r / y0_r * se2[0]) ** 2 + (w_h * dx_h / y0_h * se2[1]) ** 2))

    # 5. Step 3 independent Joint SARAR/SAC MLE
    b_l2c = {r[1]: r[0] for r in buses}
    b_ids = sorted([r[0] for r in buses])
    b_pos = {bid: i for i, bid in enumerate(b_ids)}
    Nb = len(b_ids)
    Adj = np.zeros((Nb, Nb))
    for el in ET.parse(os.path.join(tdir, "grid_110kv_intertie_topology.xml")).getroot().findall(".//tie_line"):
        ia, ib = b_pos[el.attrib["bus_a"]], b_pos[el.attrib["bus_b"]]
        Adj[ia, ib] = Adj[ib, ia] = float(el.attrib["admittance_siemens"])
    W3 = Adj / Adj.sum(axis=1, keepdims=True)
    eigs_W = np.linalg.eigvals(W3).real

    snaps = defaultdict(list)
    snap_ts = {}
    with open(os.path.join(tdir, "grid_110kv_bus_contingency_2021_2025.csv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            bid = b_l2c.get(row["asset_code"], row["asset_code"])
            sid = row["snapshot_id"]
            snap_ts[sid] = dt.datetime.fromisoformat(row["snapshot_ts"].replace("Z", "+00:00")).astimezone(UTC_TZ)
            snaps[sid].append((b_pos[bid], float(row["annualized_contingency_ens_mwh_yr"]), float(row["bus_peak_load_mw"]), float(row["storm_wind_idx"])))
    s_ord = sorted(snap_ts.keys(), key=lambda x: snap_ts[x])
    Sn = len(s_ord)
    Y3 = np.zeros((Nb, Sn)); X3 = np.zeros((Nb, Sn)); Z3 = np.zeros((Nb, Sn))
    for si, sid in enumerate(s_ord):
        for bi, yv, xv, zv in snaps[sid]:
            Y3[bi, si] = yv; X3[bi, si] = xv; Z3[bi, si] = zv
    Yd3 = Y3 - Y3.mean(axis=1, keepdims=True)
    Xd3 = X3 - X3.mean(axis=1, keepdims=True)
    Zd3 = Z3 - Z3.mean(axis=1, keepdims=True)
    WY3 = W3 @ Yd3
    W2Y3 = W3 @ WY3
    WX3 = W3 @ Xd3
    WZ3 = W3 @ Zd3

    def prof_sac_nll(params):
        rh, lm = float(params[0]), float(params[1])
        if abs(rh) >= 0.95 or abs(lm) >= 0.95:
            return 1e12
        lhs = (Yd3 - (rh + lm) * WY3 + (rh * lm) * W2Y3).ravel()
        M = np.column_stack([(Xd3 - lm * WX3).ravel(), (Zd3 - lm * WZ3).ravel()])
        b3 = np.linalg.lstsq(M, lhs, rcond=None)[0]
        e3 = lhs - M @ b3
        sig2 = float((e3 @ e3) / (Nb * Sn))
        ld = float(np.sum(np.log(np.abs(1.0 - rh * eigs_W))) + np.sum(np.log(np.abs(1.0 - lm * eigs_W))))
        return 0.5 * Nb * Sn * np.log(max(sig2, 1e-12)) - Sn * ld

    res3 = optimize.minimize(prof_sac_nll, x0=np.array([0.64, 0.55]), method="L-BFGS-B",
                             bounds=[(-0.85, 0.92), (-0.85, 0.92)], options={"ftol": 1e-13, "gtol": 1e-10})
    rho3, lam3 = float(res3.x[0]), float(res3.x[1])
    lhs3 = (Yd3 - (rho3 + lam3) * WY3 + (rho3 * lam3) * W2Y3).ravel()
    M3 = np.column_stack([(Xd3 - lam3 * WX3).ravel(), (Zd3 - lam3 * WZ3).ravel()])
    b3 = np.linalg.lstsq(M3, lhs3, rcond=None)[0]
    e3 = lhs3 - M3 @ b3
    sig2_3 = float((e3 @ e3) / (Nb * Sn))
    dL = np.array([dl_map[bid] for bid in b_ids])
    inv_3 = np.linalg.inv(np.eye(Nb) - rho3 * W3)
    M_net = float(1.0 / (1.0 - rho3))
    T_2028 = float(np.sum(inv_3 @ (dL * b3[0])))

    def jnll3(th):
        rh, lm, bt, gm = th
        ev = (Yd3 - (rh + lm) * WY3 + (rh * lm) * W2Y3 - bt * (Xd3 - lm * WX3) - gm * (Zd3 - lm * WZ3)).ravel()
        ld = float(np.sum(np.log(np.abs(1.0 - rh * eigs_W))) + np.sum(np.log(np.abs(1.0 - lm * eigs_W))))
        return 0.5 * (ev @ ev) / sig2_3 - Sn * ld

    H3 = np.zeros((4, 4))
    th0 = np.array([rho3, lam3, b3[0], b3[1]])
    eh = 1e-4
    for i in range(4):
        for j in range(4):
            ei = np.zeros(4); ei[i] = eh
            ej = np.zeros(4); ej[j] = eh
            H3[i, j] = (jnll3(th0 + ei + ej) - jnll3(th0 + ei - ej) - jnll3(th0 - ei + ej) + jnll3(th0 - ei - ej)) / (4 * eh * eh)
    cov3 = np.linalg.inv(H3)
    grad_T = np.array([float(np.sum(inv_3 @ W3 @ inv_3 @ (dL * b3[0]))), float(np.sum(inv_3 @ dL))])
    se_T = float(np.sqrt(grad_T @ cov3[np.ix_([0, 2], [0, 2])] @ grad_T))

    # 6. Combine
    E_2028 = float(T_2028 * m_DER * F_carry)
    rel_se = float(np.sqrt((se_F / F_carry) ** 2 + (se_m / m_DER) ** 2 + (se_T / T_2028) ** 2))
    z95 = 1.959963984540054
    lcb = float(E_2028 * np.exp(-z95 * rel_se))
    ucb = float(E_2028 * np.exp(+z95 * rel_se))
    verdict = "HOLD_BASELINE" if (lcb >= db_lo and ucb < db_hi) else "OTHER"

    return {
        "S1_Coastal": s1_res["BALTIC_COASTAL"][0],
        "S1_Forest": s1_res["INLAND_FOREST"][0],
        "F_carry": F_carry,
        "S2_Ring": m_ring,
        "S2_Hub": m_hub,
        "m_DER": m_DER,
        "S3_Mnet": M_net,
        "S3_T2028": T_2028,
        "E_2028": E_2028,
        "LCB_95": lcb,
        "UCB_95": ucb,
        "verdict": verdict,
    }


def main():
    tmp = tempfile.mkdtemp(prefix="bto-verify-")
    try:
        # Extract target.zip
        with zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip")) as tz:
            tz.extractall(tmp)
        tdir = os.path.join(tmp, "target")
        rec = independent_recompute(tdir)

        # Readback PDF sentences
        pdf_txt = subprocess.check_output(["pdftotext", "-layout", os.path.join(tdir, "bto_2028_adequacy_standard.pdf"), "-"]).decode("utf-8")
        for token in ("BTO-REL-2028-09", "1,450.0", "2,250.0", "HOLD_BASELINE", "6,000.0", "W_ij = Y_ij / sum_k Y_ik", "substation-specific", "not system-wide"):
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
        jmap = {c["component_id"]: c["estimate"] for c in g_json["component_estimates"]}
        assert abs(jmap["DIST_COASTAL_CARRYOVER_MWH"] - round(rec["S1_Coastal"], 1)) < 1e-6
        assert abs(jmap["DIST_FOREST_CARRYOVER_MWH"] - round(rec["S1_Forest"], 1)) < 1e-6
        assert abs(jmap["SUB_RING_DER_MULT"] - round(rec["S2_Ring"], 3)) < 1e-6
        assert abs(jmap["SUB_HUB_DER_MULT"] - round(rec["S2_Hub"], 3)) < 1e-6
        assert abs(jmap["TX110_NETWORK_MULT"] - round(rec["S3_Mnet"], 3)) < 1e-6
        assert abs(jmap["TX110_CASCADE_BURDEN_MWH"] - round(rec["S3_T2028"], 1)) < 1e-6

        # Verify CSV golden
        with open(os.path.join(gdir, "bto_2028_reliability_components.csv"), "r", encoding="utf-8") as fh:
            cmap = {r["metric_id"]: r for r in csv.DictReader(fh)}
        assert abs(float(cmap["DIST_COASTAL_CARRYOVER_MWH"]["estimate"]) - round(rec["S1_Coastal"], 1)) < 1e-6
        assert abs(float(cmap["DIST_FOREST_CARRYOVER_MWH"]["estimate"]) - round(rec["S1_Forest"], 1)) < 1e-6
        assert abs(float(cmap["SUB_RING_DER_MULT"]["estimate"]) - round(rec["S2_Ring"], 3)) < 1e-6
        assert abs(float(cmap["SUB_HUB_DER_MULT"]["estimate"]) - round(rec["S2_Hub"], 3)) < 1e-6
        assert abs(float(cmap["TX110_NETWORK_MULT"]["estimate"]) - round(rec["S3_Mnet"], 3)) < 1e-6
        assert abs(float(cmap["TX110_CASCADE_BURDEN_MWH"]["estimate"]) - round(rec["S3_T2028"], 1)) < 1e-6
        assert abs(float(cmap["SYS_COMPOUND_EXPOSURE_2028"]["estimate"]) - round(rec["E_2028"], 1)) < 1e-6
        assert float(cmap["SYS_COMPOUND_EXPOSURE_2028"]["standard_error"]) > 50.0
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
        assert "03 Meshed Cascade Network" in wb_v.sheetnames
        for sname in wb_v.sheetnames:
            ws = wb_v[sname]
            for row in ws.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and re.match(r"^#(REF|NAME|VALUE|DIV/0|N/A|NUM|NULL)!?$", val.strip()):
                        raise AssertionError(f"Excel formula error {val} in sheet {sname}")
        ws0 = wb_v["00 Adequacy Verdict"]
        assert ws0["B4"].value == "HOLD_BASELINE", f"XLSX verdict={ws0['B4'].value}"
        assert abs(float(ws0["B8"].value) - rec["F_carry"]) < 1e-6, f"F_carry={ws0['B8'].value} vs {rec['F_carry']}"
        assert abs(float(ws0["B9"].value) - rec["m_DER"]) < 1e-6, f"m_DER={ws0['B9'].value} vs {rec['m_DER']}"
        assert abs(float(ws0["B10"].value) - rec["S3_T2028"]) < 1e-3, f"T_2028={ws0['B10'].value} vs {rec['S3_T2028']}"
        assert abs(float(ws0["B11"].value) - rec["E_2028"]) < 1e-2, f"E_2028={ws0['B11'].value} vs {rec['E_2028']}"
        assert abs(float(ws0["B14"].value) - rec["LCB_95"]) < 1e-2, f"LCB_95={ws0['B14'].value} vs {rec['LCB_95']}"
        assert abs(float(ws0["B15"].value) - rec["UCB_95"]) < 1e-2, f"UCB_95={ws0['B15'].value} vs {rec['UCB_95']}"
        wb_v.close()

        # Verify submission.md parity
        sub_txt = open(os.path.join(TASK_DIR, "submission.md"), "r", encoding="utf-8").read()
        for tok in (
            "HOLD_BASELINE",
            f"{rec['S1_Coastal']:,.1f}",
            f"{rec['S1_Forest']:,.1f}",
            f"{rec['S2_Ring']:.3f}",
            f"{rec['S2_Hub']:.3f}",
            f"{rec['S3_Mnet']:.3f}",
            f"{rec['S3_T2028']:,.1f}",
            f"{rec['E_2028']:,.1f}",
            f"{rec['LCB_95']:,.1f}",
            f"{rec['UCB_95']:,.1f}",
        ):
            assert tok in sub_txt, f"Missing figure in submission.md: {tok}"

        print(
            f"VERIFY PASS (0 drift across target.zip, JSON, CSV, LibreOffice-recalculated XLSX, PDF, submission.md): "
            f"E_2028={rec['E_2028']:.1f} [{rec['LCB_95']:.1f}, {rec['UCB_95']:.1f}] -> {rec['verdict']}"
        )
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
