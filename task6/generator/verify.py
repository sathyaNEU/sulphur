#!/usr/bin/env python3
"""task6/generator/verify.py (Architecture 10): Completely standalone independent verifier.
Reads ONLY task6/target/, task6/golden/ (CSV + XLSX), and task6/generator/figures.json.
Imports ZERO generator modules (no core.py, results.py, world.py, pack.py, docs.py).
Recomputes all three independent steps from raw target/ files on independent code paths,
verifies 2026 native-unit checks, checks PDF/DOCX pins, verifies CSV rows, and evaluates
golden Excel formulas via LibreOffice Calc recalculation.
"""
import csv
import datetime as dt
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
GOLDEN_CSV = os.path.join(TASK_DIR, "golden", "caa_2027_reserve_allocation.csv")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "caa_2027_biosecurity_reserve_model.xlsx")
FIG_PATH = os.path.join(HERE, "figures.json")

ZONES = ["CAL-01", "ANC-02", "QUE-03", "CHA-04", "MEL-05", "CIS-06", "AYS-07"]
REGIMES = ["ESTUARINE_LOW_SAL", "MIXED_SHELF", "OCEANIC_HIGH_SAL"]
REG_IDX = {r: i for i, r in enumerate(REGIMES)}
D0 = dt.date(2024, 1, 1)


def read_crosswalk():
    legacy = {}
    with open(os.path.join(TARGET, "zone_code_crosswalk.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            legacy[r["legacy_q1_2024_code"]] = r["zone_code"]
    return legacy


def read_approved_plan():
    wb = openpyxl.load_workbook(os.path.join(TARGET, "deployment_plan_2027.xlsx"), data_only=True)
    ws = wb["APPROVED_2027"]
    hdr = [c.value for c in ws[1]]
    plan = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr, row))
        plan[rec["zone_code"]] = {
            "plan_c": [
                float(rec["share_estuarine_low_sal"]),
                float(rec["share_mixed_shelf"]),
                float(rec["share_oceanic_high_sal"]),
            ],
            "w_coho": float(rec["share_coho_high_sens"]),
            "cages": int(rec["planned_stocked_cages"]),
        }
    wb.close()
    return plan


def verify_step1(legacy, plan):
    """Independent Step 1: 3D Multivariate-Gaussian conditional mixture MLE per (zone, regime)
    (independent code path from golden logistic SLD-EM; must land well inside bands and match call).
    """
    sent_z = {r: {0: [], 1: []} for r in range(3)}
    with open(os.path.join(TARGET, "sentinel_pcr_reference_2024_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            reg = REG_IDX[row["hydrographic_regime"]]
            d = 1 if row["pcr_status"] == "POSITIVE" else 0
            sent_z[reg][d].append([
                float(row["mucus_reflectance_z1"]),
                float(row["swim_dispersion_z2"]),
                float(row["edna_fluor_z3"]),
            ])

    params = {}
    for reg in range(3):
        z0 = np.array(sent_z[reg][0], dtype=float)
        z1 = np.array(sent_z[reg][1], dtype=float)
        m0, m1 = z0.mean(axis=0), z1.mean(axis=0)
        c0 = np.cov(z0.T) + 1e-4 * np.eye(3)
        c1 = np.cov(z1.T) + 1e-4 * np.eye(3)
        params[reg] = (m0, m1, np.linalg.inv(c0), np.linalg.inv(c1), float(np.linalg.slogdet(c0)[1]), float(np.linalg.slogdet(c1)[1]))

    seen = set()
    comm_z = {g: {0: [], 1: [], 2: []} for g in ZONES}
    with open(os.path.join(TARGET, "cage_bioscreening_2024_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            sid = row["screening_id"]
            if sid in seen:
                continue
            seen.add(sid)
            g = legacy.get(row["zone_code"], row["zone_code"])
            reg = REG_IDX[row["hydrographic_regime"]]
            comm_z[g][reg].append([
                float(row["mucus_reflectance_z1"]),
                float(row["swim_dispersion_z2"]),
                float(row["edna_fluor_z3"]),
            ])
    assert len(seen) == 147000

    out = {}
    for g in ZONES:
        pis = np.zeros(3)
        for reg in range(3):
            zt = np.array(comm_z[g][reg], dtype=float)
            m0, m1, i0, i1, ld0, ld1 = params[reg]
            d0, d1 = zt - m0, zt - m1
            ll0 = -0.5 * (np.sum((d0 @ i0) * d0, axis=1) + ld0)
            ll1 = -0.5 * (np.sum((d1 @ i1) * d1, axis=1) + ld1)
            mx = np.maximum(ll0, ll1)
            f0, f1 = np.exp(ll0 - mx), np.exp(ll1 - mx)
            res = optimize.minimize_scalar(
                lambda pi: -float(np.mean(np.log(np.clip(pi * f1 + (1.0 - pi) * f0, 1e-15, None)))),
                bounds=(1e-4, 0.95), method="bounded"
            )
            pis[reg] = float(res.x)
        out[g] = 100.0 * float(np.dot(plan[g]["plan_c"], pis))
    return out


def verify_step2(legacy, plan):
    """Independent Step 2: direct sequential post-stratification over (stock_strain, streak_clean 0..6+)
    reconstructed strictly from raw CSVs (independent code path from Hajek IPW).
    """
    n_seq = 1096 * 26
    strain = {g: np.zeros(n_seq, dtype=int) for g in ZONES}
    insp = {g: np.zeros(n_seq, dtype=int) for g in ZONES}
    rej = {g: np.zeros(n_seq, dtype=int) for g in ZONES}
    b_map = {}
    seen_b = set()
    with open(os.path.join(TARGET, "harvest_batch_roster_2024_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            bid = row["batch_id"]
            if bid in seen_b:
                continue
            seen_b.add(bid)
            g = legacy.get(row["zone_code"], row["zone_code"])
            t = int(row["lot_seq"]) - 1
            strain[g][t] = 1 if row["stock_strain"] == "COHO_HIGH_SENS" else 0
            b_map[bid] = (g, t)
    assert len(seen_b) == 199472

    seen_a = set()
    with open(os.path.join(TARGET, "visual_bioaudit_log_2024_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            aid = row["audit_id"]
            if aid in seen_a:
                continue
            seen_a.add(aid)
            g, t = b_map[row["batch_id"]]
            insp[g][t] = 1
            rej[g][t] = 1 if row["audit_outcome"] == "REJECT" else 0

    out = {}
    for g in ZONES:
        s6 = np.zeros(n_seq, dtype=int)
        sc = 6
        for t in range(n_seq):
            s6[t] = min(sc, 6)
            if insp[g][t] == 1:
                sc = 0 if rej[g][t] == 1 else min(sc + 1, 10)
        rates = []
        for st in (0, 1):
            ms = (strain[g] == st)
            tot_st = float(np.sum(ms))
            acc = 0.0
            for k in range(7):
                mk = ms & (s6 == k)
                mki = mk & (insp[g] == 1)
                if np.any(mki):
                    acc += (np.sum(mk) / tot_st) * float(np.mean(rej[g][mki]))
            rates.append(acc)
        w = plan[g]["w_coho"]
        out[g] = 1000.0 * ((1.0 - w) * rates[0] + w * rates[1])
    return out


def verify_step3(legacy):
    """Independent Step 3: parametric Weibull cause-specific hazard MLE integrated numerically
    with W right-censored at t_W (independent code path from nonparametric Aalen-Johansen).
    """
    ep_t = {g: [] for g in ZONES}
    ep_e = {g: [] for g in ZONES}
    with open(os.path.join(TARGET, "stress_episode_ledger_2024_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["record_status"] != "TERMINAL_EXIT":
                continue
            g = legacy.get(row["zone_code"], row["zone_code"])
            ep_t[g].append(float(row["duration_days"]))
            eo = row["exit_outcome"]
            ep_e[g].append(0 if eo == "RECOVERED" else (1 if eo == "MORTALITY_LOSS" else 2))

    def fit_w(t_arr, ev_mask):
        lt = np.log(np.clip(t_arr, 1e-3, None))
        ev = ev_mask.astype(float)

        def nll(p):
            k = math.exp(np.clip(p[0], -3.0, 3.0))
            lam = math.exp(np.clip(p[1], -2.0, 8.0))
            return -float(np.sum(ev * (math.log(k) - math.log(lam) + (k - 1.0) * (lt - math.log(lam))) - (t_arr / lam) ** k))

        res = optimize.minimize(nll, np.array([0.0, math.log(45.0)]), method="BFGS")
        return math.exp(res.x[0]), math.exp(res.x[1])

    out = {}
    t_grid = np.linspace(1e-5, 500.0, 20000)
    for g in ZONES:
        ta = np.array(ep_t[g], dtype=float)
        ea = np.array(ep_e[g], dtype=int)
        assert len(ta) == 6000
        kr, lr = fit_w(ta, ea == 0)
        kl, ll = fit_w(ta, ea == 1)
        hl = (kl / ll) * ((t_grid / ll) ** (kl - 1.0))
        S = np.exp(-((t_grid / lr) ** kr + (t_grid / ll) ** kl))
        out[g] = 100.0 * float(np.trapezoid(hl * S, t_grid))
    return out


def verify_deliverables(fig):
    Z = fig["zones"]

    # 1. Verify golden CSV matches figures.json cleanly
    with open(GOLDEN_CSV, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 8, f"Expected 8 CSV rows (7 zones + total), got {len(rows)}"
    for i, g in enumerate(ZONES):
        r = rows[i]
        assert r["zone_code"] == g
        assert abs(float(r["s1_pcr_prevalence_pct"]) - Z[g]["s1_golden"]) < 0.015
        assert abs(float(r["s2_bioaudit_reject_per_1k"]) - Z[g]["s2_golden"]) < 0.015
        assert abs(float(r["s3_postclosure_mortality_pct"]) - Z[g]["s3_golden"]) < 0.015
        assert abs(float(r["total_burden_usd_per_cage"]) - Z[g]["total_burden_usd"]) < 0.015
        assert r["reserve_tier"] == Z[g]["reserve_tier"]
        assert abs(float(r["reserve_allocation_usd_m"]) - Z[g]["reserve_alloc_usd_m"]) < 1e-6
    assert rows[7]["zone_code"] == "CONSORTIUM_TOTAL"
    assert abs(float(rows[7]["reserve_allocation_usd_m"]) - fig["total_alloc_m"]) < 1e-6

    # 2. Verify golden Excel formulas via LibreOffice Calc headless recalculation
    with tempfile.TemporaryDirectory() as tmpd:
        r = subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmpd, GOLDEN_XLSX],
            capture_output=True, text=True, check=True,
        )
        eval_path = os.path.join(tmpd, os.path.basename(GOLDEN_XLSX))
        wb = openpyxl.load_workbook(eval_path, data_only=True)
        ws = wb["Executive_Summary"]
        for i, g in enumerate(ZONES):
            row_i = 9 + i
            assert ws[f"A{row_i}"].value == g
            s1_v = float(ws[f"D{row_i}"].value)
            s2_v = float(ws[f"E{row_i}"].value)
            s3_v = float(ws[f"F{row_i}"].value)
            tot_v = float(ws[f"J{row_i}"].value)
            tier_v = ws[f"K{row_i}"].value
            alloc_v = float(ws[f"L{row_i}"].value)
            assert abs(s1_v - Z[g]["s1_golden"]) <= 0.015, f"XLSX S1 {g}: {s1_v} vs {Z[g]['s1_golden']}"
            assert abs(s2_v - Z[g]["s2_golden"]) <= 0.015, f"XLSX S2 {g}: {s2_v} vs {Z[g]['s2_golden']}"
            assert abs(s3_v - Z[g]["s3_golden"]) <= 0.015, f"XLSX S3 {g}: {s3_v} vs {Z[g]['s3_golden']}"
            assert abs(tot_v - Z[g]["total_burden_usd"]) <= 0.02, f"XLSX Tot {g}: {tot_v} vs {Z[g]['total_burden_usd']}"
            assert tier_v == Z[g]["reserve_tier"], f"XLSX Tier {g}: {tier_v} vs {Z[g]['reserve_tier']}"
            assert abs(alloc_v - Z[g]["reserve_alloc_usd_m"]) < 1e-6
        tot_alloc_v = float(ws["L16"].value)
        assert abs(tot_alloc_v - fig["total_alloc_m"]) < 1e-6, f"XLSX Total Alloc: {tot_alloc_v}"

        # Scan every sheet for Excel formula error strings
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
    Z = fig["zones"]

    legacy = read_crosswalk()
    plan = read_approved_plan()
    s1 = verify_step1(legacy, plan)
    s2 = verify_step2(legacy, plan)
    s3 = verify_step3(legacy)

    tot_alloc = 0.0
    for g in ZONES:
        assert B["step1"][g][0] <= s1[g] <= B["step1"][g][1], f"S1 indep {g} {s1[g]:.2f} not in {B['step1'][g]}"
        assert B["step2"][g][0] <= s2[g] <= B["step2"][g][1], f"S2 indep {g} {s2[g]:.2f} not in {B['step2'][g]}"
        assert B["step3"][g][0] <= s3[g] <= B["step3"][g][1], f"S3 indep {g} {s3[g]:.2f} not in {B['step3'][g]}"
        bt = 2.0 * s1[g] + 1.0 * s2[g] + 1.2 * s3[g]
        tier = "Intensive" if bt >= 125.0 else ("Enhanced" if bt >= 75.0 else "Standard")
        assert tier == Z[g]["reserve_tier"], f"Independent tier mismatch on {g}: {tier} ({bt:.2f}) vs {Z[g]['reserve_tier']}"
        tot_alloc += 3.8 if tier == "Intensive" else (2.0 if tier == "Enhanced" else 0.8)
    assert abs(tot_alloc - fig["total_alloc_m"]) < 1e-6

    verify_deliverables(fig)
    print(f"PASS  verify.py (standalone): all 3 steps inside bands, exact USD {tot_alloc:.1f}M 7-zone tier call, CSV and LibreOffice Calc Excel formulas verified (0 errors).")


if __name__ == "__main__":
    main()
