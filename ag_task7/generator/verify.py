#!/usr/bin/env python3
"""Independent zip-only verifier for ag_task7 (reads ONLY target.zip and golden.zip; zero imports from core/analysis)."""
import csv
import datetime as dt
import io
import os
import re
import zipfile
import numpy as np
import openpyxl
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
SUBMISSION_MD = os.path.join(TASK_DIR, "submission.md")

HOSPITALS = ["VICT-GEN", "NANA-REG", "KELO-MED", "KAML-RIV", "PG-NORTH", "VERN-VAL", "COUR-BAY"]
MODALITIES = ["MRI_3T", "PET_CT", "MOLECULAR_PATH", "ROUTINE_LAB"]


def _pdate(s: str) -> dt.date:
    s = s.strip()
    return dt.datetime.strptime(s, "%d/%m/%Y").date() if "/" in s else dt.datetime.strptime(s, "%Y-%m-%d").date()


def verify():
    with zipfile.ZipFile(TARGET_ZIP, "r") as zt:
        # 1. Crosswalk
        xwalk = {}
        hosp_hub = {}
        with io.TextIOWrapper(zt.open("hospital_code_crosswalk.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                xwalk[r["legacy_facility_code"]] = r["hospital_id"]
                xwalk[r["hospital_id"]] = r["hospital_id"]
                hosp_hub[r["hospital_id"]] = r["diagnostic_hub_id"]

        # 2. D6 workbook
        wb6 = openpyxl.load_workbook(io.BytesIO(zt.read("pcha_2027_hospital_gl_and_capacity.xlsx")), data_only=True)
        ws_b = wb6["Hospital_Budget_2027"]
        hb = [c.value for c in next(ws_b.iter_rows(min_row=1, max_row=1))]
        bud = {}
        for row in ws_b.iter_rows(min_row=2, values_only=True):
            if row[0] is None:
                continue
            d = dict(zip(hb, row))
            if d["budget_status"] == "APPROVED":
                bud[d["hospital_id"]] = d
        assert len(bud) == 7

        ws_o = wb6["Stepdown_Daily_Occupancy_2026"]
        ho = [c.value for c in next(ws_o.iter_rows(min_row=1, max_row=1))]
        occ_map = {}
        for row in ws_o.iter_rows(min_row=2, values_only=True):
            if row[0] is None:
                continue
            d = dict(zip(ho, row))
            occ_map[(d["stepdown_id"], _pdate(str(d["obs_date"])))] = float(d["daily_bed_occupancy"])

        # 3. D1 inpatient episodes
        cmi_h = {h: [] for h in HOSPITALS}
        dir_h = {h: [] for h in HOSPITALS}
        with io.TextIOWrapper(zt.open("inpatient_episode_abstracts_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                h = xwalk[r["facility_code"]]
                cmi_h[h].append(float(r["coded_cmi"]))
                dir_h[h].append(float(r["direct_inpatient_cost_cad"]))

        base_c = {h: float(np.sum(dir_h[h]) / np.sum(cmi_h[h])) for h in HOSPITALS}
        raw_cmi = {h: float(np.mean(cmi_h[h])) for h in HOSPITALS}
        n_ep = {h: len(cmi_h[h]) for h in HOSPITALS}

        # 4. D4 hub weekly GL + D2 1:1 rollup
        d4 = []
        by_hub = {}
        with io.TextIOWrapper(zt.open("regional_diagnostic_hub_gl_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                mult = 1000.0 if r["currency_unit"] == "CAD_K" else 1.0
                rec = {
                    "hub": r["diagnostic_hub_id"],
                    "ws": _pdate(r["week_start_date"]),
                    "we": _pdate(r["week_end_date"]),
                    "units": int(r["total_test_units"]),
                    "gl": float(r["actual_hub_gl_cost"]) * mult,
                    "q": np.zeros(4, dtype=float),
                }
                d4.append(rec)
                by_hub.setdefault(rec["hub"], []).append(rec)
        for hn in by_hub:
            by_hub[hn].sort(key=lambda x: x["ws"])

        q_h = {h: np.zeros(4, dtype=float) for h in HOSPITALS}
        mi_map = {m: i for i, m in enumerate(MODALITIES)}
        b0 = dt.date(2026, 1, 1)
        with io.TextIOWrapper(zt.open("shared_diagnostic_orders_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                h = xwalk[r["ordering_facility_code"]]
                od = _pdate(r["order_date"])
                wk = (od - b0).days // 7
                mi = mi_map[r["modality_code"]]
                u = int(r["test_units"])
                q_h[h][mi] += u
                by_hub[hosp_hub[h]][wk]["q"][mi] += u

        for rec in d4:
            assert int(round(float(np.sum(rec["q"])))) == rec["units"], "Independent D2->D4 1:1 mismatch"

        Q = np.vstack([r["q"] for r in d4])
        y_gl = np.array([r["gl"] for r in d4])
        sol1 = least_squares(lambda c: Q @ c - y_gl, x0=[500.0, 1000.0, 400.0, 30.0], bounds=([5, 5, 5, 1], [5000, 8000, 4000, 500]))
        c1 = {h: float((q_h[h] / n_ep[h]) @ sol1.x) for h in HOSPITALS}

        # 5. D3 transfers -> D6 occupancy -> S2 curve
        xf_occ, xf_days = [], []
        xf_cnt = {h: 0 for h in HOSPITALS}
        with io.TextIOWrapper(zt.open("interhospital_transfer_chains_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                h = xwalk[r["origin_facility_code"]]
                xf_cnt[h] += 1
                xf_occ.append(occ_map[(r["receiving_stepdown_id"], _pdate(r["transfer_request_date"]))])
                xf_days.append(float(r["alc_wait_days"]))
        xf_occ = np.array(xf_occ)
        xf_days = np.array(xf_days)
        sol2 = least_squares(
            lambda p: (p[1] + p[2] * np.power(np.maximum(0.0, xf_occ - p[0]), p[3])) - xf_days,
            x0=[0.912, 0.85, 5500.0, 2.3], bounds=([0.85, 0.0, 100.0, 1.05], [0.945, 4.0, 25000.0, 3.8]),
        )
        th2, a0, a1, g2 = sol2.x
        c2 = {}
        for h in HOSPITALS:
            occ27 = float(bud[h]["proj_2027_stepdown_occ"])
            d27 = a0 + a1 * (max(0.0, occ27 - th2) ** g2)
            c2[h] = (xf_cnt[h] / n_ep[h]) * (float(bud[h]["interfacility_transport_cad"]) + d27 * float(bud[h]["alc_bed_day_rate_cad"]))

        # 6. D5 bipartite travelling-auditor FE -> S3
        aud_rows = []
        aud_set = set()
        with io.TextIOWrapper(zt.open("travelling_auditor_chart_reviews_2026.tsv"), encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                h = xwalk[r["facility_code"]]
                aid = r["auditor_id"]
                if aid != "PROV-REF-PANEL":
                    aud_set.add(aid)
                aud_rows.append((h, aid, float(r["coded_cmi"]) - float(r["auditor_reviewed_cmi"])))
        aud_list = sorted(aud_set)
        X3 = np.zeros((len(aud_rows), len(HOSPITALS) + len(aud_list)))
        y3 = np.zeros(len(aud_rows))
        for i, (h, aid, gap) in enumerate(aud_rows):
            X3[i, HOSPITALS.index(h)] = 1.0
            if aid != "PROV-REF-PANEL":
                X3[i, len(HOSPITALS) + aud_list.index(aid)] = -1.0
            y3[i] = gap
        b3, *_ = np.linalg.lstsq(X3, y3, rcond=None)
        c3 = {}
        for idx, h in enumerate(HOSPITALS):
            alpha = float(b3[idx])
            c3[h] = base_c[h] * (raw_cmi[h] / (raw_cmi[h] - alpha) - 1.0)

        tot = {h: base_c[h] + c1[h] + c2[h] + c3[h] for h in HOSPITALS}
        sys_w = sum(tot[h] * n_ep[h] for h in HOSPITALS) / sum(n_ep.values())
        sys_m = sum(tot[h] * n_ep[h] for h in HOSPITALS) / 1e6

    # Check golden.zip structure & verify submission.md carries exact independent figures
    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zg:
        names = zg.namelist()
        assert names == ["pcha_hospital_benchmarking_model_2027.xlsx"], f"Unexpected golden.zip contents: {names}"
        wb_g = openpyxl.load_workbook(io.BytesIO(zg.read(names[0])), data_only=False)
        assert len(wb_g.sheetnames) == 7

    with open(SUBMISSION_MD, encoding="utf-8") as f:
        sub = f.read()
    for h in HOSPITALS:
        tok = f"{tot[h]:,.0f}"
        assert tok in sub, f"Independent figure {h}={tok} not found in submission.md"
    assert f"CAD {sys_m:.1f}M" in sub, f"Independent system spend CAD {sys_m:.1f}M not found"
    assert f"CAD {sys_w:,.0f}" in sub, f"Independent system cost CAD {sys_w:,.0f} not found"

    print(
        f"PASS ag_task7 independent verify.py: C1_KAML={c1['KAML-RIV']:.1f}, C2_PG={c2['PG-NORTH']:.1f}, "
        f"C3_VERN={c3['VERN-VAL']:.1f}, Sys={sys_w:.1f} CAD/ep, Spend={sys_m:.2f}M."
    )


if __name__ == "__main__":
    verify()
