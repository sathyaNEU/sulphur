#!/usr/bin/env python3
"""task6/generator/verify.py (Architecture 11): Completely standalone independent verifier.
Reads ONLY task6/target/, task6/golden/ (CSV + XLSX), and task6/generator/figures.json.
Imports ZERO generator modules (no core.py, results.py, world.py, pack.py, docs.py).
Recomputes all three independent steps from raw target/ files on independent code paths:
  - Step 1: 3-class conditional 3D Multivariate-Gaussian Mixture MLE per (fleet, duty_regime)
  - Step 2: direct sequential post-stratification over (module_class, streak_bin, r5 >= 2)
  - Step 3: per-fleet parametric Weibull cause-specific hazard MLE right-censoring W and OPEN_AT_FREEZE
Verifies Charter PDF literal pins via pdftotext, checks CSV rows, and evaluates golden Excel
formulas via LibreOffice Calc headless recalculation (0 formula errors).
"""
import csv
import datetime as dt
import json
import math
import os
import subprocess
import tempfile

import numpy as np
import openpyxl
from scipy import optimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
GOLDEN_CSV = os.path.join(TASK_DIR, "golden", "vap_2027_reserve_allocation.csv")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "vap_2027_warranty_reserve_model.xlsx")
FIG_PATH = os.path.join(HERE, "figures.json")

FLEETS = ["TOR-01", "MXP-02", "VCE-03", "BLQ-04", "GOA-05", "VRN-06", "TRS-07"]
REGIMES = ["STANDARD_CRUISE", "HIGH_THERMAL_CYCLE"]
REG_IDX = {r: i for i, r in enumerate(REGIMES)}
STATE_IDX = {"INTACT": 0, "COATING_SPALL": 1, "SUBSURFACE_CRACK": 2}


def read_crosswalk():
    legacy = {}
    with open(os.path.join(TARGET, "fleet_code_crosswalk.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            legacy[r["legacy_q1_2024_code"]] = r["fleet_code"]
    return legacy


def read_approved_plan():
    wb = openpyxl.load_workbook(os.path.join(TARGET, "fleet_operating_plan_2027.xlsx"), data_only=True)
    ws = wb["APPROVED_2027"]
    hdr = [c.value for c in ws[1]]
    plan = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr, row))
        plan[rec["fleet_code"]] = {
            "plan_c": [
                float(rec["share_standard_cruise"]),
                float(rec["share_high_thermal_cycle"]),
            ],
            "w_hp": float(rec["share_hp_turbine_hot"]),
            "engines": int(rec["active_insured_engines"]),
        }
    wb.close()
    return plan


def verify_step1(legacy, plan):
    """Independent Step 1: 3-class conditional 3D MVN Mixture MLE per (fleet, duty_regime)."""
    ref_z = {r: {0: [], 1: [], 2: []} for r in range(2)}
    with open(os.path.join(TARGET, "oem_teardown_reference_2024_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            reg = REG_IDX[row["duty_regime"]]
            d = STATE_IDX[row["metallurgy_state"]]
            ref_z[reg][d].append([
                float(row["ultrasonic_atten_z1"]),
                float(row["eddy_phase_z2"]),
                float(row["ir_thermal_lag_z3"]),
            ])

    params = {}
    for reg in range(2):
        ms, invs, lds = [], [], []
        for k in range(3):
            zk = np.array(ref_z[reg][k], dtype=float)
            mk = zk.mean(axis=0)
            ck = np.cov(zk.T) + 1e-4 * np.eye(3)
            ms.append(mk)
            invs.append(np.linalg.inv(ck))
            lds.append(float(np.linalg.slogdet(ck)[1]))
        params[reg] = (ms, invs, lds)

    seen = set()
    comm_z = {g: {0: [], 1: []} for g in FLEETS}
    with open(os.path.join(TARGET, "blade_ndi_telemetry_2024_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            nid = row["ndi_record_id"]
            if nid in seen:
                continue
            seen.add(nid)
            g = legacy.get(row["fleet_code"], row["fleet_code"])
            reg = REG_IDX[row["duty_regime"]]
            comm_z[g][reg].append([
                float(row["ultrasonic_atten_z1"]),
                float(row["eddy_phase_z2"]),
                float(row["ir_thermal_lag_z3"]),
            ])
    assert len(seen) == 147000

    out = {}
    for g in FLEETS:
        pis = np.zeros(2)
        for reg in range(2):
            zt = np.array(comm_z[g][reg], dtype=float)
            ms, invs, lds = params[reg]
            ll = np.zeros((len(zt), 3))
            for k in range(3):
                dk = zt - ms[k]
                ll[:, k] = -0.5 * (np.sum((dk @ invs[k]) * dk, axis=1) + lds[k])
            ll -= ll.max(axis=1, keepdims=True)
            F = np.exp(np.clip(ll, -40.0, 0.0))
            pi = np.array([1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0])
            for _ in range(120):
                Q = F * pi[None, :]
                Q /= np.clip(Q.sum(axis=1, keepdims=True), 1e-15, None)
                pi_new = np.clip(Q.mean(axis=0), 1e-5, 1.0)
                pi_new /= pi_new.sum()
                if np.max(np.abs(pi_new - pi)) < 1e-6:
                    pi = pi_new
                    break
                pi = pi_new
            pis[reg] = float(pi[2])
        out[g] = 100.0 * float(np.dot(plan[g]["plan_c"], pis))
    return out


def verify_step2(legacy, plan):
    """Independent Step 2: direct sequential post-stratification over (module_class, cell_id 0..12)."""
    n_seq = 1096 * 26
    mod_cls = {g: np.zeros(n_seq, dtype=int) for g in FLEETS}
    insp = {g: np.zeros(n_seq, dtype=int) for g in FLEETS}
    rej = {g: np.zeros(n_seq, dtype=int) for g in FLEETS}
    wo_map = {}
    seen_wo = set()
    with open(os.path.join(TARGET, "borescope_work_orders_2024_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            wid = row["work_order_id"]
            if wid in seen_wo:
                continue
            seen_wo.add(wid)
            g = legacy.get(row["fleet_code"], row["fleet_code"])
            t = int(row["lot_seq"]) - 1
            mod_cls[g][t] = 1 if row["module_class"] == "HP_TURBINE_HOT" else 0
            wo_map[wid] = (g, t)
    assert len(seen_wo) == 199472

    seen_a = set()
    with open(os.path.join(TARGET, "borescope_audit_results_2024_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            aid = row["audit_id"]
            if aid in seen_a:
                continue
            seen_a.add(aid)
            g, t = wo_map[row["work_order_id"]]
            insp[g][t] = 1
            rej[g][t] = 1 if row["audit_outcome"] == "REJECT" else 0

    out = {}
    for g in FLEETS:
        cell = np.zeros(n_seq, dtype=int)
        sc = 8
        buf5 = [0, 0, 0, 0, 0]
        r5 = 0
        for t in range(n_seq):
            r5_hi = 1 if r5 >= 2 else 0
            if sc <= 3:
                cell[t] = sc * 2 + r5_hi
            elif sc <= 7:
                cell[t] = 8 + (sc - 4)
            else:
                cell[t] = 12
            if insp[g][t] == 1:
                yt = int(rej[g][t])
                r5 += yt - buf5[0]
                buf5.pop(0)
                buf5.append(yt)
                sc = 0 if yt == 1 else min(sc + 1, 12)
        rates = []
        for mc in (0, 1):
            ms = (mod_cls[g] == mc)
            tot_m = float(np.sum(ms))
            acc = 0.0
            for cid in range(13):
                mk = ms & (cell == cid)
                mki = mk & (insp[g] == 1)
                if np.any(mki):
                    acc += (np.sum(mk) / tot_m) * float(np.mean(rej[g][mki]))
            rates.append(acc)
        w = plan[g]["w_hp"]
        out[g] = 1000.0 * ((1.0 - w) * rates[0] + w * rates[1])
    return out


def verify_step3(legacy):
    """Independent Step 3: per-fleet parametric Weibull cause-specific MLE with W & OPEN_AT_FREEZE censored."""
    ep_t = {g: [] for g in FLEETS}
    ep_e = {g: [] for g in FLEETS}
    with open(os.path.join(TARGET, "aog_fault_resolution_2024_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["record_status"] not in ("TERMINAL_EXIT", "OPEN_AT_FREEZE"):
                continue
            g = legacy.get(row["fleet_code"], row["fleet_code"])
            ep_t[g].append(float(row["duration_days"]))
            eo = row["exit_outcome"]
            ep_e[g].append(0 if eo == "LINE_CLEARED" else (1 if eo == "HEAVY_OVERHAUL" else 2))

    def fit_w(t_arr, ev_mask):
        lt = np.log(np.clip(t_arr, 1e-3, None))
        ev = ev_mask.astype(float)

        def nll(p):
            k = math.exp(np.clip(p[0], -3.0, 3.0))
            lam = math.exp(np.clip(p[1], -2.0, 8.0))
            return -float(np.sum(ev * (math.log(k) - math.log(lam) + (k - 1.0) * (lt - math.log(lam))) - (t_arr / lam) ** k))

        res = optimize.minimize(nll, np.array([0.0, math.log(50.0)]), method="BFGS")
        return math.exp(res.x[0]), math.exp(res.x[1])

    out = {}
    t_grid = np.linspace(1e-5, 550.0, 20000)
    for g in FLEETS:
        ta = np.array(ep_t[g], dtype=float)
        ea = np.array(ep_e[g], dtype=int)
        assert len(ta) == 6000
        kr, lr = fit_w(ta, ea == 0)
        kl, ll = fit_w(ta, ea == 1)
        hl = (kl / ll) * ((t_grid / ll) ** (kl - 1.0))
        S = np.exp(-((t_grid / lr) ** kr + (t_grid / ll) ** kl))
        out[g] = 100.0 * float(np.trapezoid(hl * S, t_grid))
    return out


def verify_deliverables_and_pdf(fig):
    FL = fig["fleets"]

    # 1. Verify Charter PDF literal pins via pdftotext (H25)
    pdf_txt = subprocess.run(
        ["pdftotext", "-layout", os.path.join(TARGET, "VAP_WRP_2027_Charter.pdf"), "-"],
        capture_output=True, text=True, check=True,
    ).stdout
    for needle in ("VAP-WRP-2027", "EUR 80.0k", "EUR 130.0k", "OEM_LEASE_SWAP", "OPEN_AT_FREEZE", "SUBSURFACE_CRACK"):
        assert needle in pdf_txt, f"Missing PDF literal pin: {needle}"

    # 2. Verify golden CSV matches figures.json cleanly
    with open(GOLDEN_CSV, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 8, f"Expected 8 CSV rows (7 fleets + total), got {len(rows)}"
    for i, g in enumerate(FLEETS):
        r = rows[i]
        assert r["fleet_code"] == g
        assert abs(float(r["s1_crack_prevalence_pct"]) - FL[g]["s1_golden"]) < 0.015
        assert abs(float(r["s2_borescope_reject_per_1k"]) - FL[g]["s2_golden"]) < 0.015
        assert abs(float(r["s3_postexpiry_overhaul_pct"]) - FL[g]["s3_golden"]) < 0.015
        assert abs(float(r["total_burden_eur_k_per_engine"]) - FL[g]["total_burden_eur_k"]) < 0.015
        assert r["reserve_tier"] == FL[g]["reserve_tier"]
        assert abs(float(r["reserve_allocation_eur_m"]) - FL[g]["reserve_alloc_eur_m"]) < 1e-6
    assert rows[7]["fleet_code"] == "POOL_TOTAL"
    assert abs(float(rows[7]["reserve_allocation_eur_m"]) - fig["total_alloc_m"]) < 1e-6

    # 3. Verify golden Excel formulas via LibreOffice Calc headless recalculation
    with tempfile.TemporaryDirectory() as tmpd:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmpd, GOLDEN_XLSX],
            capture_output=True, text=True, check=True,
        )
        eval_path = os.path.join(tmpd, os.path.basename(GOLDEN_XLSX))
        wb = openpyxl.load_workbook(eval_path, data_only=True)
        ws = wb["Executive_Summary"]
        for i, g in enumerate(FLEETS):
            row_i = 9 + i
            assert ws[f"A{row_i}"].value == g
            s1_v = float(ws[f"D{row_i}"].value)
            s2_v = float(ws[f"E{row_i}"].value)
            s3_v = float(ws[f"F{row_i}"].value)
            tot_v = float(ws[f"J{row_i}"].value)
            tier_v = ws[f"K{row_i}"].value
            alloc_v = float(ws[f"L{row_i}"].value)
            assert abs(s1_v - FL[g]["s1_golden"]) <= 0.015, f"XLSX S1 {g}: {s1_v} vs {FL[g]['s1_golden']}"
            assert abs(s2_v - FL[g]["s2_golden"]) <= 0.015, f"XLSX S2 {g}: {s2_v} vs {FL[g]['s2_golden']}"
            assert abs(s3_v - FL[g]["s3_golden"]) <= 0.015, f"XLSX S3 {g}: {s3_v} vs {FL[g]['s3_golden']}"
            assert abs(tot_v - FL[g]["total_burden_eur_k"]) <= 0.02, f"XLSX Tot {g}: {tot_v} vs {FL[g]['total_burden_eur_k']}"
            assert tier_v == FL[g]["reserve_tier"], f"XLSX Tier {g}: {tier_v} vs {FL[g]['reserve_tier']}"
            assert abs(alloc_v - FL[g]["reserve_alloc_eur_m"]) < 1e-6
        tot_alloc_v = float(ws["L16"].value)
        assert abs(tot_alloc_v - fig["total_alloc_m"]) < 1e-6, f"XLSX Total Alloc: {tot_alloc_v}"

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
    FL = fig["fleets"]

    legacy = read_crosswalk()
    plan = read_approved_plan()
    s1 = verify_step1(legacy, plan)
    s2 = verify_step2(legacy, plan)
    s3 = verify_step3(legacy)

    tot_alloc = 0.0
    for g in FLEETS:
        assert B["step1"][g][0] <= s1[g] <= B["step1"][g][1], f"S1 indep {g} {s1[g]:.2f} not in {B['step1'][g]}"
        assert B["step2"][g][0] <= s2[g] <= B["step2"][g][1], f"S2 indep {g} {s2[g]:.2f} not in {B['step2'][g]}"
        assert B["step3"][g][0] <= s3[g] <= B["step3"][g][1], f"S3 indep {g} {s3[g]:.2f} not in {B['step3'][g]}"
        bt = 2.2 * s1[g] + 1.0 * s2[g] + 1.3 * s3[g]
        tier = "Intensive" if bt >= 130.0 else ("Enhanced" if bt >= 80.0 else "Standard")
        assert tier == FL[g]["reserve_tier"], f"Independent tier mismatch on {g}: {tier} ({bt:.2f}) vs {FL[g]['reserve_tier']}"
        tot_alloc += 4.5 if tier == "Intensive" else (2.6 if tier == "Enhanced" else 1.2)
    assert abs(tot_alloc - fig["total_alloc_m"]) < 1e-6

    verify_deliverables_and_pdf(fig)
    print(f"PASS  verify.py (standalone): all 3 steps inside bands, exact EUR {tot_alloc:.1f}M 7-fleet tier call, PDF pins, CSV and LibreOffice Calc Excel formulas verified (0 errors).")


if __name__ == "__main__":
    main()
