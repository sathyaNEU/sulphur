#!/usr/bin/env python3
"""task6/generator/verify.py (Architecture 12): Completely standalone independent verifier.
Reads ONLY task6/target/, task6/golden/ (JSON + XLSX), and task6/generator/figures.json.
Imports ZERO generator modules (no core.py, results.py, world.py, pack.py, docs.py).
Recomputes all three independent steps from raw target/ files on independent valid estimators:
  - Step 1: Per-ring LIML with quadratic weather/load controls on daily depot availability
  - Step 2: Per-ring 80-day finite distributed lag (FDL(80)) steady-state gain
  - Step 3: Per-ring Empirical-Bayes Beta-Binomial posterior-mean regression
Verifies Charter PDF literal pins via pdftotext, checks golden JSON rows, and evaluates golden
Excel formulas via LibreOffice Calc headless recalculation (0 formula errors).
"""
import csv
import datetime as dt
import json
import os
import subprocess
import tempfile

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
GOLDEN_JSON = os.path.join(TASK_DIR, "golden", "hgf_2027_backbone_designations.json")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "hgf_2027_ring_reliability_model.xlsx")
FIG_PATH = os.path.join(HERE, "figures.json")

RINGS = ["GEN-01", "LAU-02", "BRN-03", "BAS-04", "ZUR-05", "LUG-06", "STG-07"]
START_DATE = dt.date(2024, 1, 1)


def _day_idx(iso_s):
    return (dt.date(int(iso_s[0:4]), int(iso_s[5:7]), int(iso_s[8:10])) - START_DATE).days


def _ols(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]


def _fwl(M, W):
    return M - W @ np.linalg.lstsq(W, M, rcond=None)[0]


def read_crosswalk():
    legacy = {}
    with open(os.path.join(TARGET, "ring_code_crosswalk.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            legacy[r["legacy_q1_2024_code"]] = r["ring_code"]
    return legacy


def read_approved_schedule():
    wb = openpyxl.load_workbook(os.path.join(TARGET, "backbone_schedule_2027.xlsx"), data_only=True)
    ws = wb["APPROVED_2027"]
    hdr = [c.value for c in ws[1]]
    out = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr, row))
        out[rec["ring_code"]] = {
            "x_2027": float(rec["protection_alloc_2027_tbps"]),
            "p_2027": float(rec["sustained_drive_power_2027_dbm"]),
            "p3_2027": float(rec["target_splice_alert_rate_2027"]),
        }
    wb.close()
    return out


def verify_step1_liml(legacy, sched):
    """Independent Step 1: Per-ring LIML on raw shift logs joined to daily depot readiness."""
    z1_map = {}
    z2_map = {}
    with open(os.path.join(TARGET, "noc_transponder_availability_2024_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            g = legacy.get(row["ring_code"], row["ring_code"])
            k = (g, row["schedule_date"])
            z1_map[k] = float(row["depot_optics_capacity_tbps"])
            z2_map[k] = float(row["scheduled_rack_readiness_pct"])

    seen = set()
    by_ring = {g: [] for g in RINGS}
    with open(os.path.join(TARGET, "ring_traffic_and_sla_penalties_2024_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            sid = row["shift_record_id"]
            if sid in seen:
                continue
            seen.add(sid)
            g = legacy.get(row["ring_code"], row["ring_code"])
            d_s = row["shift_date"]
            di = _day_idx(d_s)
            is_d = 1.0 if row["shift_code"] == "DAY_08" else 0.0
            is_e = 1.0 if row["shift_code"] == "EVENING_16" else 0.0
            by_ring[g].append((
                di, is_d, is_e,
                float(row["protection_capacity_tbps"]),
                float(row["outage_min_per_100km"]),
                float(row["traffic_load_gbps"]),
                float(row["alpine_weather_idx"]),
                z1_map[(g, d_s)],
                z2_map[(g, d_s)],
            ))
    assert len(seen) == 23016

    out = {}
    for g in RINGS:
        arr = np.array(by_ring[g], dtype=float)
        di = arr[:, 0]
        is_d, is_e = arr[:, 1], arr[:, 2]
        x, y = arr[:, 3], arr[:, 4]
        w1 = (arr[:, 5] - np.mean(arr[:, 5])) / np.std(arr[:, 5])
        w2 = arr[:, 6]
        Z = np.column_stack([arr[:, 7], arr[:, 8]])
        W = np.column_stack([
            np.ones(len(y)), w1, w2, is_d, is_e,
            np.sin(2.0 * np.pi * di / 365.25), np.cos(2.0 * np.pi * di / 365.25),
            w1 * w1, w1 * w2, w2 * w2,
        ])
        yr = _fwl(y, W)
        xr = _fwl(x, W)
        Zr = _fwl(Z, W)
        Y_mat = np.column_stack([yr, xr])
        fit = Zr @ np.linalg.lstsq(Zr, Y_mat, rcond=None)[0]
        res = Y_mat - fit
        lam_min = float(np.min(np.real(np.linalg.eigvals(np.linalg.solve(res.T @ res, Y_mat.T @ Y_mat)))))
        num = (1.0 - lam_min) * float(xr @ yr) + lam_min * float(fit[:, 1] @ fit[:, 0])
        den = (1.0 - lam_min) * float(xr @ xr) + lam_min * float(fit[:, 1] @ fit[:, 1])
        beta = num / den
        theta_w = _ols(W, y - beta * x)
        out[g] = 21.0 * (beta * sched[g]["x_2027"] + float(np.mean(W, axis=0) @ theta_w))
    return out


def verify_step2_fdl80(legacy, sched):
    """Independent Step 2: Per-ring 80-day finite distributed lag OLS on daily amplifier telemetry."""
    seen = set()
    by_ring = {g: [] for g in RINGS}
    with open(os.path.join(TARGET, "amplifier_thermal_load_and_ber_2024_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            aid = row["amp_day_id"]
            if aid in seen:
                continue
            seen.add(aid)
            g = legacy.get(row["ring_code"], row["ring_code"])
            by_ring[g].append((
                _day_idx(row["obs_date"]),
                float(row["drive_power_dbm"]),
                float(row["fec_events_wk_per_100km"]),
                float(row["vault_thermal_anom_c"]),
                float(row["dwdm_spectrum_util_pct"]),
            ))
    assert len(seen) == 7672

    L = 80
    out = {}
    for g in RINGS:
        recs = sorted(by_ring[g], key=lambda r: r[0])
        arr = np.array(recs, dtype=float)
        P, Y, w1, w2 = arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4]
        t_idx = np.arange(L, len(Y))
        Pmat = np.column_stack([P[t_idx - k] for k in range(L + 1)])
        W = np.column_stack([np.ones(len(t_idx)), w1[t_idx], w2[t_idx]])
        coef = _ols(np.column_stack([Pmat, W]), Y[t_idx])
        beta_lr = float(np.sum(coef[:L + 1]))
        out[g] = float(beta_lr * sched[g]["p_2027"] + np.mean(W, axis=0) @ coef[L + 1:])
    return out


def verify_step3_eb_beta(legacy, sched):
    """Independent Step 3: Per-ring Empirical-Bayes Beta-Binomial posterior regression."""
    node_n = {}
    node_k = {}
    seen = set()
    with open(os.path.join(TARGET, "access_node_otdr_checks_2024_2026.csv"), encoding="utf-8") as fh:
        _hdr = fh.readline()
        for line in fh:
            p = line.rstrip("\n").split(",")
            oid = p[0]
            if oid in seen:
                continue
            seen.add(oid)
            nid = p[1]
            node_n[nid] = node_n.get(nid, 0) + 1
            if p[7] == "MICROBEND_ALERT":
                node_k[nid] = node_k.get(nid, 0) + 1
    assert len(seen) == 514025

    node_c = {}
    node_age = {}
    node_meta = {}
    with open(os.path.join(TARGET, "node_emergency_repairs_2024_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            nid = row["node_id"]
            g = legacy.get(row["ring_code"], row["ring_code"])
            node_c.setdefault(nid, []).append(float(row["emergency_repair_cost_chf_k"]))
            node_age.setdefault(nid, []).append(float(row["node_age_yr"]))
            node_meta[nid] = (g, 1.0 if row["cabinet_class"] == "BURIED_VAULT" else 0.0)

    by_ring = {g: [] for g in RINGS}
    for nid, cs in node_c.items():
        g, bur = node_meta[nid]
        by_ring[g].append((node_k.get(nid, 0), node_n[nid], float(np.mean(cs)), float(np.mean(node_age[nid])), bur))

    out = {}
    for g in RINGS:
        arr = np.array(by_ring[g], dtype=float)
        k, n, c, age, bur = arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4]
        W = np.column_stack([np.ones(len(c)), age, bur])
        phat = k / n
        m1 = float(np.mean(phat))
        v_obs = float(np.var(phat, ddof=1))
        v_err = float(np.mean(phat * (1.0 - phat) / np.maximum(n - 1.0, 1.0)))
        v_true = max(v_obs - v_err, 1e-6)
        kap = max(m1 * (1.0 - m1) / v_true - 1.0, 1.0)
        p_eb = (k + m1 * kap) / (n + kap)
        coef = _ols(np.column_stack([p_eb, W]), c)
        out[g] = float(coef[0] * sched[g]["p3_2027"] + np.mean(W, axis=0) @ coef[1:])
    return out


def verify_deliverables_and_pdf(fig):
    RG = fig["rings"]

    # 1. Verify Charter PDF literal pins via pdftotext (H25)
    pdf_txt = subprocess.run(
        ["pdftotext", "-layout", os.path.join(TARGET, "HGF_SLA_2027_Charter.pdf"), "-"],
        capture_output=True, text=True, check=True,
    ).stdout
    for needle in ("HGF-SLA-2027", "CHF 240.0k", "0.65", "0.26", "10.0", "APPROVED_2027", "MICROBEND_ALERT"):
        assert needle in pdf_txt, f"Missing PDF literal pin: {needle}"

    # 2. Verify golden JSON matches figures.json cleanly
    with open(GOLDEN_JSON, encoding="utf-8") as fh:
        gj = json.load(fh)
    assert gj["network_summary"]["mandatory_backbone_reinforcement_rings"] == fig["call_answer_list"]
    assert len(gj["rings"]) == 7
    for i, g in enumerate(RINGS):
        r = gj["rings"][i]
        assert r["ring_code"] == g
        assert abs(r["s1_weekly_outage_min_per_100km"] - RG[g]["s1_golden"]) < 0.015
        assert abs(r["s2_weekly_fec_events_per_100km"] - RG[g]["s2_golden"]) < 0.015
        assert abs(r["s3_annual_splice_cost_chf_k_per_node"] - RG[g]["s3_golden"]) < 0.015
        assert abs(r["total_reliability_cost_chf_k_per_100km"] - RG[g]["total_cost_chf_k"]) < 0.02
        assert r["designation"] == RG[g]["designation"]

    # 3. Verify golden Excel formulas via LibreOffice Calc headless recalculation
    with tempfile.TemporaryDirectory() as tmpd:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmpd, GOLDEN_XLSX],
            capture_output=True, text=True, check=True,
        )
        eval_path = os.path.join(tmpd, os.path.basename(GOLDEN_XLSX))
        wb = openpyxl.load_workbook(eval_path, data_only=True)
        ws = wb["Executive_Summary"]
        for i, g in enumerate(RINGS):
            row_i = 9 + i
            assert ws[f"A{row_i}"].value == g
            assert abs(float(ws[f"D{row_i}"].value) - RG[g]["s1_golden"]) <= 0.015
            assert abs(float(ws[f"E{row_i}"].value) - RG[g]["s2_golden"]) <= 0.015
            assert abs(float(ws[f"F{row_i}"].value) - RG[g]["s3_golden"]) <= 0.015
            assert abs(float(ws[f"J{row_i}"].value) - RG[g]["total_cost_chf_k"]) <= 0.025
            assert ws[f"L{row_i}"].value == RG[g]["designation"]

        err_tokens = {"#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "Err:"}
        for sname in wb.sheetnames:
            wsh = wb[sname]
            for row in wsh.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and any(tok in val for tok in err_tokens):
                        raise AssertionError(f"Formula error in {sname}: {val}")
        wb.close()


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    B = fig["bands"]
    RG = fig["rings"]

    legacy = read_crosswalk()
    sched = read_approved_schedule()
    s1 = verify_step1_liml(legacy, sched)
    s2 = verify_step2_fdl80(legacy, sched)
    s3 = verify_step3_eb_beta(legacy, sched)

    mand = []
    for g in RINGS:
        assert B["step1"][g][0] <= s1[g] <= B["step1"][g][1], f"S1 indep {g} {s1[g]:.2f} not in {B['step1'][g]}"
        assert B["step2"][g][0] <= s2[g] <= B["step2"][g][1], f"S2 indep {g} {s2[g]:.2f} not in {B['step2'][g]}"
        assert B["step3"][g][0] <= s3[g] <= B["step3"][g][1], f"S3 indep {g} {s3[g]:.2f} not in {B['step3'][g]}"
        tot = 0.65 * s1[g] + 0.26 * s2[g] + 10.0 * s3[g]
        desig = "Mandatory Backbone Reinforcement" if tot >= 240.0 else "Routine Maintenance"
        assert desig == RG[g]["designation"], f"Indep designation mismatch {g}: {desig} ({tot:.2f})"
        if tot >= 240.0:
            mand.append(g)
    assert mand == fig["call_answer_list"]

    verify_deliverables_and_pdf(fig)
    print(
        f"PASS  verify.py (standalone): all 3 steps inside bands (LIML + FDL80 + EB-Beta), "
        f"exact Mandatory call {mand}, PDF pins, JSON, and LibreOffice Calc Excel formulas verified (0 errors)."
    )


if __name__ == "__main__":
    main()
