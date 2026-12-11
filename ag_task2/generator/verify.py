#!/usr/bin/env python3
"""Zero-shared-code independent verifier for ag_task2 v2 from target.zip and golden.zip."""
import csv
import json
import math
import os
import subprocess
import tempfile
import zipfile
from collections import defaultdict

import numpy as np
import openpyxl
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")

REGIONS = ("UUSI-HEL", "PIRK-TAM", "VARS-TUR", "POHJ-OUL", "KESK-JYV", "LAPL-ROV")
INST_GROUPS = ("HEALTH_WELFARE", "EDUCATION_RESEARCH", "MUNICIPAL_ADMIN", "PUBLIC_UTILITIES")


def verify():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="ver_ag2_t_") as td, tempfile.TemporaryDirectory(prefix="ver_ag2_g_") as gd:
        with zipfile.ZipFile(TARGET_ZIP) as zt: zt.extractall(td)
        with zipfile.ZipFile(GOLDEN_ZIP) as zg: zg.extractall(gd)

        xw = {}
        with open(os.path.join(td, "district_code_crosswalk.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f): xw[r["legacy_district_code"].strip()] = r["canonical_district_code"].strip()
        canon = lambda c: xw.get(c.strip(), c.strip())

        wb_p = openpyxl.load_workbook(os.path.join(td, "equalization_district_plan_2027.xlsx"), data_only=True)
        ws_p = wb_p["District_Equalization_Plan"]; hp = [c.value for c in ws_p[1]]
        for row in ws_p.iter_rows(min_row=2, values_only=True):
            if not row[0]: continue
            d = dict(zip(hp, row))
            if d["status"] == "APPROVED_2027":
                fund, t1, t2 = float(d["equalization_fund_eur_m"]), float(d["tier1_expansion_cutoff_k_fte"]), float(d["tier2_standard_cutoff_k_fte"])

        wb_hh = openpyxl.load_workbook(os.path.join(td, "household_frame_2027.xlsx"), data_only=True)
        ws_hh = wb_hh["Household_Frame_2027"]; hhh = [c.value for c in ws_hh[1]]
        pop = {r: {} for r in REGIONS}
        for row in ws_hh.iter_rows(min_row=2, values_only=True):
            if not row[0]: continue
            d = dict(zip(hhh, row))
            if d["status"] == "APPROVED_2027":
                pop[canon(d["district_code"])][d["urbanicity_stratum"].strip()] = float(d["working_age_households_k_2027"])

        # Step 1
        seen_p, emp26, emp_sec = set(), {}, {}
        with open(os.path.join(td, "incomes_register_payroll_2024_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["payroll_obs_id"] in seen_p: continue
                seen_p.add(r["payroll_obs_id"])
                if int(r["tax_year"]) == 2026:
                    emp26[r["employer_id"]] = float(r["annual_active_fte"])
                    emp_sec[r["employer_id"]] = r["industry_sector"].strip()
        seen_s, sites_by_e = set(), defaultdict(list)
        with open(os.path.join(td, "workplace_establishment_directory_2024_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["site_id"] in seen_s: continue
                seen_s.add(r["site_id"])
                sites_by_e[r["employer_id"]].append((canon(r["site_district_code"]), r["site_role"].strip(), r["site_status"].strip(), float(r["floor_area_sqm"])))
        recon_by_e = defaultdict(list)
        with open(os.path.join(td, "site_workforce_reconciliation_2025_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                recon_by_e[r["employer_id"]].append((canon(r["site_district_code"]), r["site_role"].strip(), r["site_status"].strip(), float(r["floor_area_sqm"]), float(r["verified_fte_2026"])))

        X1, y1, bx, by = [], [], [], []
        for eid, rl in recon_by_e.items():
            act = [x for x in rl if x[2] == "ACTIVE"]
            tv = sum(x[4] for x in act); hqv = sum(x[4] for x in act if x[1] == "HEAD_OFFICE"); brs = [x for x in act if x[1] == "BRANCH"]
            if tv <= 0 or not brs: continue
            sec = emp_sec[eid]
            X1.append([1.0, math.log(len(brs)), 1.0 if sec == "SERVICES_TECH" else 0.0, 1.0 if sec == "FOREST_IND" else 0.0])
            y1.append(np.clip(hqv / tv, 0.01, 0.99))
            if (tv - hqv) > 1.0 and len(brs) >= 2:
                mlf = np.mean([math.log(max(b[3], 1.0)) for b in brs]); mly = np.mean([math.log(max(b[4], 0.1)) for b in brs])
                for b in brs:
                    bx.append(math.log(max(b[3], 1.0)) - mlf); by.append(math.log(max(b[4], 0.1)) - mly)
        X1, y1 = np.asarray(X1), np.asarray(y1)
        gam = float(np.dot(bx, by) / np.dot(bx, bx))
        def _fg1(b):
            p = 1.0 / (1.0 + np.exp(-np.clip(X1 @ b, -20.0, 20.0)))
            return -float(np.sum(y1 * np.log(p + 1e-12) + (1.0 - y1) * np.log(1.0 - p + 1e-12))), X1.T @ (p - y1)
        b1 = minimize(_fg1, np.zeros(4), jac=True, method="BFGS").x
        e1_v = {r: 0.0 for r in REGIONS}
        for eid, fte in emp26.items():
            act_s = [x for x in sites_by_e[eid] if x[2] == "ACTIVE"]
            if not any(x[1] == "HEAD_OFFICE" for x in act_s):
                e1_v[act_s[0][0]] += fte / 1000.0; continue
            if eid in recon_by_e:
                ra = [x for x in recon_by_e[eid] if x[2] == "ACTIVE"]; sv = sum(x[4] for x in ra)
                for x in ra: e1_v[x[0]] += (fte * x[4] / sv) / 1000.0
                continue
            hqs = [x for x in act_s if x[1] == "HEAD_OFFICE"]; brs = [x for x in act_s if x[1] == "BRANCH"]
            sec = emp_sec[eid]
            shq = 1.0 / (1.0 + math.exp(-float(np.array([1.0, math.log(len(brs)), 1.0 if sec == "SERVICES_TECH" else 0.0, 1.0 if sec == "FOREST_IND" else 0.0]) @ b1)))
            e1_v[hqs[0][0]] += fte * shq / 1000.0
            bws = [b[3] ** gam for b in brs]; sb = sum(bws)
            for b, bw in zip(brs, bws): e1_v[b[0]] += fte * (1.0 - shq) * (bw / sb) / 1000.0

        # Step 2
        seen2, cells = set(), defaultdict(lambda: [0.0, 0.0])
        with open(os.path.join(td, "micro_labour_panel_survey_2024_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["segment_obs_id"] in seen2: continue
                seen2.add(r["segment_obs_id"])
                yr, qt = int(r["survey_year"]), int(r["survey_quarter"])
                k = ((yr - 2024) * 4 + (qt - 1), yr, qt, canon(r["district_code"]), r["urbanicity_stratum"].strip(), r["collection_mode"].strip(), int(r["rotation_wave"]))
                cells[k][0] += float(r["households_interviewed"]); cells[k][1] += float(r["active_micro_fte_count"])
        ri_m = {r: i for i, r in enumerate(REGIONS)}
        ck = sorted(cells); nv = np.array([cells[k][0] for k in ck]); yv = np.array([cells[k][1] for k in ck])
        X2 = []
        for (qi, yr, qt, r, st, md, wv) in ck:
            ri = ri_m[r]; ir = 1.0 if st == "REGIONAL_RURAL" else 0.0; iw = 1.0 if md == "WEB_FIRST_1WK" else 0.0; ts = qi / 11.0
            X2.append([1.0 if ri == j else 0.0 for j in range(6)] + [ir] + [ts if ri == j else 0.0 for j in range(6)] + [1.0 if qt == q else 0.0 for q in (2, 3, 4)] + [iw * (1 - ir), iw * ir] + [1.0 if (not iw and wv == w) else 0.0 for w in (2, 3, 4, 5)] + [1.0 if (iw and wv == w) else 0.0 for w in (2, 3, 4, 5)])
        X2 = np.asarray(X2)
        b0 = np.zeros(X2.shape[1]); b0[:6] = -2.0
        def _fg2(b):
            eta = np.clip(X2 @ b, -15.0, 2.0); mu = nv * np.exp(eta)
            return float(np.sum(mu - yv * eta)), X2.T @ (mu - yv)
        b2 = minimize(_fg2, b0, jac=True, method="BFGS").x
        e2_v = {r: 0.0 for r in REGIONS}
        for r in REGIONS:
            ri = ri_m[r]
            for st, pk in pop[r].items():
                ir = 1.0 if st == "REGIONAL_RURAL" else 0.0
                qps = [math.exp(float(np.array([1.0 if ri == j else 0.0 for j in range(6)] + [ir] + [(qi / 11.0) if ri == j else 0.0 for j in range(6)] + [1.0 if qt == q else 0.0 for q in (2, 3, 4)] + [0.0] * 10) @ b2)) for qi, qt in ((8, 1), (9, 2), (10, 3), (11, 4))]
                e2_v[r] += pk * float(np.mean(qps))

        # Step 3
        L26 = defaultdict(float)
        with open(os.path.join(td, "municipal_treasury_headcount_totals_2024_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if int(r["fiscal_year"]) == 2026:
                    L26[(canon(r["district_code"]), r["institution_group"].strip())] += float(r["total_public_fte"]) / 4000.0
        seen3, st26, sc26 = set(), defaultdict(float), defaultdict(float)
        with open(os.path.join(td, "public_hr_detailed_subregister_2024_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["ehr_obs_id"] in seen3: continue
                seen3.add(r["ehr_obs_id"])
                if int(r["fiscal_year"]) == 2026:
                    k = (canon(r["district_code"]), r["institution_group"].strip())
                    st26[k] += float(r["agency_total_fte"]); sc26[k] += float(r["core_statutory_fte"])
        e3_v = {r: sum(L26[(r, g)] * (sc26[(r, g)] / st26[(r, g)]) for g in INST_GROUPS) for r in REGIONS}

        tot_v = {r: e1_v[r] + e2_v[r] + e3_v[r] for r in REGIONS}
        s_all = sum(tot_v.values())
        al_v = {r: fund * tot_v[r] / s_all for r in REGIONS}
        tier_v = {r: ("TIER_1_EXPANSION" if tot_v[r] >= t1 else ("TIER_2_STANDARD" if tot_v[r] >= t2 else "TIER_3_MAINTENANCE")) for r in REGIONS}

        # Verify golden CSV & Calc workbook
        with open(os.path.join(gd, "fmsro_2027_municipal_register_conformed.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                r = row["district_code"]
                assert abs(float(row["total_active_employment_k_fte"]) - tot_v[r]) < 0.04, f"CSV tot mismatch {r}"
                assert abs(float(row["equalization_allocation_eur_m"]) - al_v[r]) < 0.04, f"CSV alloc mismatch {r}"
                assert row["statutory_grant_tier"] == tier_v[r] == fig["call_tiers"][r], f"CSV tier mismatch {r}"

        g_xlsx = os.path.join(gd, "fmsro_2027_register_allocation_model.xlsx")
        subprocess.run(["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", td, g_xlsx], check=True, capture_output=True)
        wb_c = openpyxl.load_workbook(os.path.join(td, os.path.basename(g_xlsx)), data_only=True)
        ws = wb_c["Equalization_Summary"]
        for rr in range(7, 13):
            r = ws[f"B{rr}"].value
            assert abs(float(ws[f"D{rr}"].value) - e1_v[r]) < 0.03, f"S1 mismatch {r}"
            assert abs(float(ws[f"E{rr}"].value) - e2_v[r]) < 0.03, f"S2 mismatch {r}"
            assert abs(float(ws[f"F{rr}"].value) - e3_v[r]) < 0.03, f"S3 mismatch {r}"
            assert abs(float(ws[f"G{rr}"].value) - tot_v[r]) < 0.05, f"Tot mismatch {r}"
            assert abs(float(ws[f"I{rr}"].value) - al_v[r]) < 0.05, f"Alloc mismatch {r}"
            assert ws[f"L{rr}"].value == tier_v[r], f"Tier mismatch {r}"
        print(f"VERIFY PASS (independent zero-shared-code match from target.zip & golden.zip; tiers={tier_v}).")


if __name__ == "__main__":
    verify()
