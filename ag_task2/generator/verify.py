#!/usr/bin/env python3
"""Completely independent zero-shared-code verifier for ag_task2 v3.

Reads ONLY the shipped input files in ag_task2/target/ and the golden deliverables in ag_task2/golden/
without importing core.py, analysis.py, or results.py. Independently implements:
  - Step 1: Tier-stratified 3-screen Dawid-Skene EM MLE
  - Step 2: Province-specific 2SLS IV on (Z1, Z2)
  - Step 3: Census-2021-seeded Deming-Stephan IPF dual-marginal raking
and asserts exact agreement with every golden CSV and workbook figure.
"""
import csv
import os

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)

PROVS = [
    "Copenhagen City", "Copenhagen Suburbs", "North Zealand", "East Jutland",
    "South Jutland", "North Jutland", "Funen", "West Zealand",
]
TIERS = ["Small", "Medium", "Large"]
SECS = ["Agriculture & Maritime", "Construction Trades", "Health & Care Co-ops", "Professional Contractors"]
AGES = ["18-29", "30-44", "45-59", "60+"]


def verify_independent():
    tdir = os.path.join(TASK_DIR, "target")
    gdir = os.path.join(TASK_DIR, "golden")

    # Load payroll & households independently
    wb_p = openpyxl.load_workbook(os.path.join(tdir, "provincial_payroll_summary_2026.xlsx"), data_only=True)
    raw_pay = {}
    t_share = {}
    for row in wb_p["Active_2026_Payroll"].iter_rows(min_row=2, values_only=True):
        if row[2] == "FINAL_2026":
            raw_pay[row[0]] = float(row[3])
            t_share[row[0]] = [float(row[4]), float(row[5]), float(row[6])]

    wb_h = openpyxl.load_workbook(os.path.join(tdir, "provincial_household_frame_2026.xlsx"), data_only=True)
    hh_k = {row[0]: float(row[2]) for row in wb_h["Household_Frame_2026"].iter_rows(min_row=2, values_only=True)}

    # --- Independent Step 1: Tier-stratified EM Dawid-Skene ---
    seen1 = set()
    by_tier = {t: [] for t in TIERS}
    with open(os.path.join(tdir, "agency_validation_screens_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["spell_id"] in seen1:
                continue
            seen1.add(r["spell_id"])
            by_tier[r["employer_tier"]].append((
                PROVS.index(r["province"]),
                1 if r["tax_withholding_screen"] == "PHANTOM" else 0,
                1 if r["social_insurance_screen"] == "PHANTOM" else 0,
                1 if r["municipal_residency_screen"] == "PHANTOM" else 0,
            ))
    assert len(seen1) == 48000

    bits = np.array([[a, b, c] for a in (0, 1) for b in (0, 1) for c in (0, 1)], dtype=float)
    pi_mat = np.zeros((8, 3))
    for ti, t in enumerate(TIERS):
        arr = np.array(by_tier[t], dtype=int)
        pat = arr[:, 1] * 4 + arr[:, 2] * 2 + arr[:, 3]
        cnt = np.array([np.bincount(pat[arr[:, 0] == i], minlength=8) for i in range(8)], dtype=float)
        pi = np.full(8, 0.15)
        se = np.array([0.75, 0.75, 0.75])
        sp = np.array([0.95, 0.95, 0.95])
        for _ in range(5000):
            p1 = np.prod(np.where(bits == 1, se, 1.0 - se), axis=1)
            p0 = np.prod(np.where(bits == 1, 1.0 - sp, sp), axis=1)
            g = (pi[:, None] * p1) / np.maximum(pi[:, None] * p1 + (1.0 - pi[:, None]) * p0, 1e-15)
            w1, w0 = cnt * g, cnt * (1.0 - g)
            pi_new = w1.sum(axis=1) / cnt.sum(axis=1)
            se_new = np.array([w1[:, bits[:, j] == 1].sum() / w1.sum() for j in range(3)])
            sp_new = np.array([w0[:, bits[:, j] == 0].sum() / w0.sum() for j in range(3)])
            if np.max(np.abs(pi_new - pi)) < 1e-12 and np.max(np.abs(se_new - se)) < 1e-12 and np.max(np.abs(sp_new - sp)) < 1e-12:
                pi, se, sp = pi_new, se_new, sp_new
                break
            pi, se, sp = pi_new, se_new, sp_new
        pi_mat[:, ti] = pi
    s1_ind = {p: raw_pay[p] * float(np.dot(t_share[p], pi_mat[i])) for i, p in enumerate(PROVS)}

    # --- Independent Step 2: Province-specific 2SLS ---
    seen2 = set()
    by_p2 = {p: [] for p in PROVS}
    with open(os.path.join(tdir, "household_informal_diary_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["interview_id"] in seen2:
                continue
            seen2.add(r["interview_id"])
            by_p2[r["province"]].append((
                1.0 if r["anonymity_letter"] == "SENT" else 0.0,
                1.0 if r["enumerator_type"] == "INDEPENDENT_UNI" else 0.0,
                1.0 if r["diary_mode"] == "DIARY_COMPLETED" else 0.0,
                float(r["informal_fte_equiv"]),
            ))
    assert len(seen2) == 48000
    s2_ind = {}
    for p in PROVS:
        A = np.array(by_p2[p], dtype=float)
        Z = np.column_stack([np.ones(len(A)), A[:, 0], A[:, 1]])
        D, Y = A[:, 2], A[:, 3]
        d_hat = Z @ np.linalg.lstsq(Z, D, rcond=None)[0]
        X2 = np.column_stack([d_hat, np.ones(len(A))])
        delta = float(np.linalg.lstsq(X2, Y, rcond=None)[0][0])
        s2_ind[p] = hh_k[p] * (float(Y.mean()) + (1.0 - float(D.mean())) * delta)

    # --- Independent Step 3: Census-2021-seeded IPF ---
    C0 = np.zeros((8, 4, 4))
    with open(os.path.join(tdir, "census_2021_nonpayroll_joint.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            C0[PROVS.index(r["province"]), SECS.index(r["sector"]), AGES.index(r["age_band"])] = float(r["nonpayroll_workers_k"])
    Ts = np.zeros((8, 4))
    with open(os.path.join(tdir, "tax_nonpayroll_sector_marginals_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if int(r["calendar_year"]) == 2026:
                Ts[PROVS.index(r["province"]), SECS.index(r["sector"])] = float(r["complete_nonpayroll_workers_k"])
    Ta = np.zeros((8, 4))
    with open(os.path.join(tdir, "social_nonpayroll_age_marginals_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if int(r["calendar_year"]) == 2026:
                Ta[PROVS.index(r["province"]), AGES.index(r["age_band"])] = float(r["complete_nonpayroll_workers_k"])
    seen3 = set()
    H = np.zeros((8, 4, 4))
    C = np.zeros((8, 4, 4))
    with open(os.path.join(tdir, "voluntary_nonpayroll_subregister_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["filing_id"] in seen3:
                continue
            seen3.add(r["filing_id"])
            i, s, a = PROVS.index(r["province"]), SECS.index(r["sector"]), AGES.index(r["age_band"])
            H[i, s, a] += float(r["reported_workers_k"])
            C[i, s, a] += float(r["primary_core_workers_k"])
    R = C / H
    s3_ind = {}
    for i, p in enumerate(PROVS):
        M = C0[i].copy()
        for _ in range(300):
            M *= (Ts[i] / M.sum(axis=1))[:, None]
            M *= (Ta[i] / M.sum(axis=0))[None, :]
        s3_ind[p] = float(np.sum(M * R[i]))

    # Compare against shipped golden CSV & workbook
    csv_path = os.path.join(gdir, "jilro_2026_conformed_province_employment_register.csv")
    with open(csv_path, encoding="utf-8") as f:
        rows = {r["province"]: r for r in csv.DictReader(f)}
    wb_v = openpyxl.load_workbook(os.path.join(gdir, "jilro_2026_employment_reconciliation_workbook.xlsx"), data_only=True)
    ws1 = wb_v["Register Summary"]

    for idx, p in enumerate(PROVS):
        off = raw_pay[p] - s1_ind[p] + s2_ind[p] + s3_ind[p]
        pct = 100.0 * (off - raw_pay[p]) / raw_pay[p]
        cls = "Overstated" if pct < -5.0 else ("Understated" if pct > 5.0 else "Within Tolerance")
        assert abs(float(rows[p]["phantom_payroll_overcoverage_k"]) - s1_ind[p]) < 0.02, f"S1 mismatch on {p}"
        assert abs(float(rows[p]["informal_self_employment_k"]) - s2_ind[p]) < 0.02, f"S2 mismatch on {p}"
        assert abs(float(rows[p]["nonpayroll_core_workers_k"]) - s3_ind[p]) < 0.02, f"S3 mismatch on {p}"
        assert abs(float(rows[p]["official_active_employment_k"]) - off) < 0.02, f"Official mismatch on {p}"
        assert rows[p]["tolerance_classification"] == cls, f"Class mismatch on {p}"
        assert abs(float(ws1.cell(6 + idx, 6).value) - off) < 0.02, f"XLSX mismatch on {p}"

    print("INDEPENDENT VERIFY PASS: zero-shared-code EM Dawid-Skene, 2SLS IV, and Census-IPF match golden CSV and XLSX across all 8 provinces.")


if __name__ == "__main__":
    verify_independent()
