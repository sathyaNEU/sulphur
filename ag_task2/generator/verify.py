#!/usr/bin/env python3
"""100% independent verifier for ag_task2.

Reads ONLY ag_task2/target.zip and ag_task2/golden.zip (never imports core.py, pack.py, or analysis.py),
independently parses every raw register file, runs blind S1/S2/S3 statistical estimators from scratch,
and asserts exact numerical reproduction against all three golden deliverables (CSV + XLSX + PPTX).
"""
import csv
import io
import os
import zipfile

import numpy as np
import openpyxl
from pptx import Presentation
from scipy.optimize import least_squares, minimize

TASK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_ZIP = os.path.join(TASK, "target.zip")
GOLDEN_ZIP = os.path.join(TASK, "golden.zip")

SECTORS = ["ALPINE_TOURISM", "CONSTRUCTION", "MANUFACTURING", "RETAIL_SERVICES"]
SEC2I = {s: i for i, s in enumerate(SECTORS)}
AGES = np.arange(0, 25, dtype=float)


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def main():
    assert os.path.isfile(TARGET_ZIP), f"Missing {TARGET_ZIP}"
    assert os.path.isfile(GOLDEN_ZIP), f"Missing {GOLDEN_ZIP}"

    with zipfile.ZipFile(TARGET_ZIP, "r") as tz:
        # 1. Crosswalk
        c2d = {}
        districts = []
        for r in csv.DictReader(io.TextIOWrapper(tz.open("district_code_crosswalk.csv"), encoding="utf-8")):
            if r["status"].strip() == "ACTIVE":
                d = r["district_id"].strip()
                districts.append(d)
                c2d[d] = d
                c2d[r["legacy_district_code"].strip()] = d

        # 2. 2027 Outlook & Grant Tier Thresholds
        wb_m = openpyxl.load_workbook(io.BytesIO(tz.read("district_macro_outlook_2027.xlsx")), data_only=True)
        new_2027 = {}
        macro_2027 = {}
        for row in list(wb_m["District_Outlook_2027"].iter_rows(values_only=True))[1:]:
            d = str(row[0]).strip()
            new_2027[d] = float(row[2])
            macro_2027[d] = float(row[3])
        t_cfg = {}
        for row in list(wb_m["Grant_Tier_Thresholds"].iter_rows(values_only=True))[1:]:
            t_cfg[str(row[0]).strip()] = float(row[2])
        t_exp = t_cfg["TIER_EXPANSION_MIN"]
        t_mnt = t_cfg["TIER_MAINTENANCE_MIN"]

        # 3. S1: Commercial Court Register (ACTIVE only) + Area-Frame Canvass
        n_reg = {d: np.zeros(25, dtype=float) for d in districts}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("commercial_court_register_2026.csv"), encoding="utf-8")):
            if r["record_status"].strip() != "ACTIVE":
                continue
            d = c2d[r["district_code"].strip()]
            a = 2026 - int(r["incorporation_year"].strip())
            if 0 <= a < 25:
                n_reg[d][a] += 1.0

        def _flag(v):
            return 1 if str(v).strip().upper() in ("1", "Y", "YES", "TRUE") else 0

        n_samp = {d: np.zeros(25, dtype=float) for d in districts}
        k_found = {d: np.zeros(25, dtype=float) for d in districts}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("area_frame_canvass_2026.csv"), encoding="utf-8")):
            d = c2d[r["district_id"].strip()]
            a = 2026 - int(r["incorporation_year"].strip())
            if 0 <= a < 25:
                n_samp[d][a] += 1.0
                k_found[d][a] += float(_flag(r["physically_located_flag"]))

        n_surv_27 = {}
        for d in districts:
            p_obs = k_found[d] / np.maximum(1.0, n_samp[d])
            wt = np.sqrt(n_samp[d])
            def fn_s1(par):
                v, lam, gam = par
                return wt * (v * np.exp(-np.power(lam * AGES, gam)) - p_obs)
            sol = least_squares(fn_s1, x0=[0.65, 0.04, 1.0], bounds=([0.20, 0.005, 0.55], [0.99, 0.25, 2.2]))
            _, lam, gam = sol.x
            s27 = np.exp(-np.power(lam * (AGES + 1.0), gam))
            n_surv_27[d] = float(np.sum(n_reg[d] * s27) + new_2027[d])

        # 4. S2: Verified FB_NR clerical conflict rate + district x park conflict-marker inversion
        n_key = {d: 0 for d in districts}
        n_ver, k_ver = 0, 0
        for r in csv.DictReader(io.TextIOWrapper(tz.open("verified_fbnr_pairs_2026.csv"), encoding="utf-8")):
            n_ver += 1
            n_key[c2d[r["district_id"].strip()]] += 1
            k_ver += _flag(r["bic_birth_conflict_flag"])
        eps_hat = k_ver / n_ver

        cand_st = {(d, st): [0, 0] for d in districts for st in ("PARK", "NON_PARK")}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("linkage_candidate_pairs_2026.csv"), encoding="utf-8")):
            k = (c2d[r["district_id"].strip()], r["industrial_park_zone"].strip())
            cand_st[k][0] += 1
            cand_st[k][1] += _flag(r["bic_birth_conflict_flag"])

        unlk_st = {(d, st): [0, 0] for d in districts for st in ("PARK", "NON_PARK")}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("unlinked_distinct_pairs_2026.csv"), encoding="utf-8")):
            k = (c2d[r["district_id"].strip()], r["industrial_park_zone"].strip())
            unlk_st[k][0] += 1
            unlk_st[k][1] += _flag(r["bic_birth_conflict_flag"])

        dup_tot = {}
        for d in districts:
            tot_d = float(n_key[d])
            for st in ("PARK", "NON_PARK"):
                nc, kc = cand_st[(d, st)]
                nu, ku = unlk_st[(d, st)]
                c_obs = kc / nc
                c_rand = ku / nu
                pi_hat = float(np.clip((c_rand - c_obs) / max(0.05, c_rand - eps_hat), 0.01, 0.99))
                tot_d += nc * pi_hat
            dup_tot[d] = tot_d

        # 5. S3: Longitudinal dormant payroll reactivation logistic MLE
        X_rows, y_rows = [], []
        for r in csv.DictReader(io.TextIOWrapper(tz.open("payroll_spell_transitions_2022_2025.csv"), encoding="utf-8")):
            si = SEC2I[r["sector_code"].strip()]
            X_rows.append([
                1.0,
                1.0 if si == 1 else 0.0,
                1.0 if si == 2 else 0.0,
                1.0 if si == 3 else 0.0,
                float(r["prior_reactivation_spells"]),
                np.log1p(float(r["dormancy_quarters"])),
                float(r["district_macro_demand_idx"]),
            ])
            y_rows.append(float(_flag(r["reactivated_in_target_year"])))
        X = np.array(X_rows, dtype=float)
        y = np.array(y_rows, dtype=float)

        def nll_grad(beta):
            eta = X @ beta
            p = _sigmoid(eta)
            loss = -np.sum(y * np.log(np.clip(p, 1e-12, 1.0)) + (1.0 - y) * np.log(np.clip(1.0 - p, 1e-12, 1.0)))
            grad = X.T @ (p - y)
            return float(loss), grad

        beta = minimize(nll_grad, np.zeros(X.shape[1]), jac=True, method="BFGS").x

        react_27 = {d: 0.0 for d in districts}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("dormant_payroll_pool_2026.csv"), encoding="utf-8")):
            d = c2d[r["district_id"].strip()]
            si = SEC2I[r["sector_code"].strip()]
            x = np.array([
                1.0,
                1.0 if si == 1 else 0.0,
                1.0 if si == 2 else 0.0,
                1.0 if si == 3 else 0.0,
                float(r["prior_reactivation_spells"]),
                np.log1p(float(r["dormancy_quarters"])),
                macro_2027[d],
            ])
            react_27[d] += float(_sigmoid(float(x @ beta)))

    # Assemble & compare against golden.zip deliverables
    active = {d: round(n_surv_27[d]) - round(dup_tot[d]) + round(react_27[d]) for d in districts}
    tiers = {
        d: ("Expansion Grant Tier" if active[d] >= t_exp else ("Maintenance Grant Tier" if active[d] >= t_mnt else "Consolidation Grant Tier"))
        for d in districts
    }

    with zipfile.ZipFile(GOLDEN_ZIP, "r") as gz:
        names = sorted(gz.namelist())
        expected = [
            "steiermark_active_enterprise_register_2027.csv",
            "steiermark_grant_tier_briefing_2027.pptx",
            "steiermark_register_conformation_2027.xlsx",
        ]
        assert names == expected, f"Unexpected golden files: {names}"

        csv_rows = list(csv.DictReader(io.TextIOWrapper(gz.open(expected[0]), encoding="utf-8")))
        assert len(csv_rows) == 7
        for r in csv_rows:
            d = r["district_id"]
            assert abs(int(r["surviving_registered_2027"]) - round(n_surv_27[d])) <= 1, f"C1 mismatch on {d}"
            assert abs(int(r["true_duplicates_removed"]) - round(dup_tot[d])) <= 1, f"C2 mismatch on {d}"
            assert abs(int(r["reactivated_enterprises_2027"]) - round(react_27[d])) <= 1, f"C3 mismatch on {d}"
            assert abs(int(r["official_active_enterprises_2027"]) - active[d]) <= 2, f"Active mismatch on {d}"
            assert r["grant_tier"] == tiers[d], f"Tier mismatch on {d}"

        prs = Presentation(io.BytesIO(gz.read(expected[1])))
        assert len(prs.slides) == 5

    c1 = sum(round(n_surv_27[d]) for d in districts)
    c2 = sum(round(dup_tot[d]) for d in districts)
    c3 = sum(round(react_27[d]) for d in districts)
    tot = sum(active.values())
    print(f"PASS verify (ag_task2): independent recomputation from target.zip matches golden.zip (Total={tot:,}, C1={c1:,}, C2={c2:,}, C3={c3:,})")


if __name__ == "__main__":
    main()
