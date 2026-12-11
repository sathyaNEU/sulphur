#!/usr/bin/env python3
"""Independent zero-shared-code verifier for ag_task8 v2 reading strictly from target.zip and golden.zip."""
from __future__ import annotations

import csv
import datetime as dt
import math
import os
import tempfile
import zipfile

import numpy as np
import openpyxl
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
REGIONS = ("KOBE-HOV", "AARH-MID", "ODEN-SYD", "AALB-NOR", "ROSK-SJA", "ESBJ-VES")


def verify():
    with tempfile.TemporaryDirectory(prefix="ver_ag8_") as td:
        tdir = os.path.join(td, "t")
        gdir = os.path.join(td, "g")
        with zipfile.ZipFile(TARGET_ZIP) as zf:
            zf.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP) as zf:
            zf.extractall(gdir)

        cw = {r["legacy_region_code"].strip(): r["canonical_region_code"].strip()
              for r in csv.DictReader(open(os.path.join(tdir, "region_code_crosswalk.csv"), encoding="utf-8"))}
        norm = lambda c: cw.get(c.strip(), c.strip())

        def _load_active(fname, sname):
            wb = openpyxl.load_workbook(os.path.join(tdir, fname), data_only=True)
            ws = wb[sname]
            hdr = [c.value for c in ws[1]]
            out = {}
            for row in ws.iter_rows(min_row=2, values_only=True):
                if row[0] is None:
                    continue
                rec = dict(zip(hdr, row))
                if rec["status"] == "ACTIVE_2027":
                    out[str(rec["region_code"]).strip()] = rec
            return out

        roster = _load_active("regional_pharmacy_roster_2027.xlsx", "Regional_Roster_2027")
        mix_raw = _load_active("cohort_cycle_mix_plan_2027.xlsx", "Cohort_Cycle_Mix_2027")
        staff_raw = _load_active("outreach_staffing_plan_2027.xlsx", "Outreach_Staffing_2027")
        form_raw = _load_active("formulary_transition_schedule_2027.xlsx", "Formulary_Transition_2027")
        line = float(next(iter(roster.values()))["intervention_threshold_rate"])

        # Step 1: Independent additive Poisson cycle-factor MLE
        seen1, agg1 = set(), {(r, k): [0.0, 0.0] for r in REGIONS for k in range(1, 7)}
        for row in csv.DictReader(open(os.path.join(tdir, "titration_cycle_adverse_events_2024_2026.csv"), encoding="utf-8")):
            if row["cycle_obs_id"] in seen1:
                continue
            seen1.add(row["cycle_obs_id"])
            key = (norm(row["region_code"]), int(row["refill_cycle_num"]))
            agg1[key][0] += float(row["patient_years_exposure"])
            agg1[key][1] += int(row["adverse_discontinuations"])

        def nll1(p):
            th, al = p[:6], np.concatenate([[0.0], p[6:]])
            loss = 0.0
            for ri, r in enumerate(REGIONS):
                for k in range(1, 7):
                    spy, sev = agg1[(r, k)]
                    lam = max(1.0, th[k - 1] + al[ri]) * spy / 1000.0
                    loss += lam - sev * math.log(lam)
            return loss

        p1 = minimize(nll1, np.array([20.0, 19.0, 21.0, 26.0, 124.0, 196.0, 0.0, 0.0, 0.0, 0.0, 0.0]), method="BFGS").x
        th1, al1 = p1[:6], np.concatenate([[0.0], p1[6:]])
        f1 = {r: float(sum(float(mix_raw[r][f"share_cycle_{k}"]) * (th1[k - 1] + al1[ri]) for k in range(1, 7))) for ri, r in enumerate(REGIONS)}

        # Step 2: Independent seasonal Poisson MLE on teams / enrolled_k
        seen2, rows2 = set(), []
        for row in csv.DictReader(open(os.path.join(tdir, "monthly_outreach_lapsing_panel_2024_2026.csv"), encoding="utf-8")):
            if row["panel_row_id"] in seen2:
                continue
            seen2.add(row["panel_row_id"])
            rows2.append((
                norm(row["region_code"]), int(row["calendar_month"]),
                float(row["enrolled_patients_k"]), int(row["active_outreach_teams"]),
                float(row["patient_years_exposure"]), int(row["routine_lapses"]),
            ))

        def nll2(p):
            al, th, cs, ss = p[:6], p[6], p[7], p[8]
            loss = 0.0
            for rc, mo, ek, tm, pym, cnt in rows2:
                ri = REGIONS.index(rc)
                seas = 1.0 + cs * math.cos(2.0 * math.pi * mo / 12.0) + ss * math.sin(2.0 * math.pi * mo / 12.0)
                lam = max(2.0, al[ri] * seas - th * (tm / ek)) * (pym / 1000.0)
                loss += lam - cnt * math.log(lam)
            return loss

        p2 = minimize(nll2, np.array([95.0] * 6 + [130.0, 0.04, 0.0]), method="BFGS").x
        f2 = {
            r: float(p2[ri] - p2[6] * (int(staff_raw[r]["planned_outreach_teams"]) / float(staff_raw[r]["planned_enrolled_patients_k"])))
            for ri, r in enumerate(REGIONS)
        }

        # Step 3: Independent renewal-anniversary Poisson MLE
        pol_mo = {}
        for r in REGIONS:
            pds = str(form_raw[r]["transition_effective_date"]).strip()
            if pds == "NONE_SCHEDULED":
                pol_mo[r] = None
            else:
                pd = dt.date.fromisoformat(pds)
                pol_mo[r] = (pd.year - 2024) * 12 + (pd.month - 1)
        seen3, agg3 = set(), {(r, c): [0.0, 0.0] for r in REGIONS for c in (0, 1)}
        for row in csv.DictReader(open(os.path.join(tdir, "formulary_renewal_discontinuations_2024_2026.csv"), encoding="utf-8")):
            if row["formulary_obs_id"] in seen3:
                continue
            seen3.add(row["formulary_obs_id"])
            rc = norm(row["region_code"])
            mi = (int(row["obs_year"]) - 2024) * 12 + (int(row["obs_month"]) - 1)
            pm = pol_mo[rc]
            cv = 0
            if pm is not None and mi >= pm:
                fc = pm + (((int(row["renewal_anniversary_month"]) - 1) - (pm % 12)) % 12)
                if mi >= fc:
                    cv = 1
            agg3[(rc, cv)][0] += float(row["patient_years_exposure"])
            agg3[(rc, cv)][1] += int(row["formulary_discontinuations"])

        def nll3(p):
            al, dl = p[:6], p[6]
            loss = 0.0
            for ri, r in enumerate(REGIONS):
                for c in (0, 1):
                    spy, sev = agg3[(r, c)]
                    if spy <= 0:
                        continue
                    lam = max(1.0, al[ri] + dl * c) * spy / 1000.0
                    loss += lam - sev * math.log(lam)
            return loss

        p3 = minimize(nll3, np.array([22.0] * 6 + [60.0]), method="BFGS").x
        sh27 = {
            r: float(np.mean([0.0 if (pol_mo[r] is None or m < pol_mo[r]) else min(12, m - pol_mo[r] + 1) / 12.0 for m in range(36, 48)]))
            for r in REGIONS
        }
        f3 = {r: float(p3[ri] + p3[6] * sh27[r]) for ri, r in enumerate(REGIONS)}

        tot = {r: f1[r] + f2[r] + f3[r] for r in REGIONS}
        tiers = {r: ("INTERVENTION_REQUIRED" if tot[r] >= line else "STANDARD_MONITORING") for r in REGIONS}

        # Verify golden CSV & workbook
        g_csv = {r["region_code"]: r for r in csv.DictReader(open(os.path.join(gdir, "drpdn_2027_regional_interventions.csv"), encoding="utf-8"))}
        for r in REGIONS:
            assert abs(float(g_csv[r]["f1_multi_cycle_adverse_rate"]) - f1[r]) < 0.03, f"F1 mismatch {r}"
            assert abs(float(g_csv[r]["f2_outreach_routine_lapsing_rate"]) - f2[r]) < 0.03, f"F2 mismatch {r}"
            assert abs(float(g_csv[r]["f3_formulary_conversion_rate"]) - f3[r]) < 0.03, f"F3 mismatch {r}"
            assert g_csv[r]["classification_2027"] == tiers[r], f"Tier mismatch {r}"

        print(f"VERIFY PASS (independent zero-shared-code match from target.zip & golden.zip; tiers={tiers}).")


if __name__ == "__main__":
    verify()
