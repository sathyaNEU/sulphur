#!/usr/bin/env python3
"""Independent zero-shared-code verifier for ag_task3 v2 reading strictly from target.zip and golden.zip."""
from __future__ import annotations

import csv
import math
import os
import tempfile
import zipfile
from collections import defaultdict

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
DISTRICTS = ("NORT-POR", "CENT-COI", "LISB-TEJ", "ALEN-EVO", "ALGA-FAR", "BEIR-VIS")


def verify():
    with tempfile.TemporaryDirectory(prefix="ver_ag3_") as td:
        tdir = os.path.join(td, "t")
        gdir = os.path.join(td, "g")
        with zipfile.ZipFile(TARGET_ZIP) as zf:
            zf.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP) as zf:
            zf.extractall(gdir)

        cw = {r["legacy_district_code"].strip(): r["canonical_district_code"].strip()
              for r in csv.DictReader(open(os.path.join(tdir, "district_code_crosswalk.csv"), encoding="utf-8"))}
        norm = lambda c: cw.get(c.strip(), c.strip())

        # Roster & outlook
        wb_r = openpyxl.load_workbook(os.path.join(tdir, "surveillance_district_roster_2027.xlsx"), data_only=True)
        ws_r = wb_r["District_Roster_2027"]
        hr = [c.value for c in ws_r[1]]
        pop = {}
        line = 90.0
        for row in ws_r.iter_rows(min_row=2, values_only=True):
            if row[0] is None: continue
            rec = dict(zip(hr, row))
            if rec["status"] == "ACTIVE_2027":
                pop[str(rec["district_code"]).strip()] = float(rec["enrolled_catchment_pop_100k"])
                line = float(rec["stage2_activation_line"])

        wb_o = openpyxl.load_workbook(os.path.join(tdir, "environmental_outlook_2027.xlsx"), data_only=True)
        ws_o = wb_o["Environmental_Outlook_2027"]
        ho = [c.value for c in ws_o[1]]
        out27 = {}
        for row in ws_o.iter_rows(min_row=2, values_only=True):
            if row[0] is None: continue
            rec = dict(zip(ho, row))
            if rec["status"] == "ACTIVE_2027":
                out27[str(rec["district_code"]).strip()] = float(rec["outlook_sentinel_load_2027"])

        # Step 1: Independent 2-lag spatial-lag panel
        d_i = {d: i for i, d in enumerate(DISTRICTS)}
        W = np.zeros((6, 6))
        for r in csv.DictReader(open(os.path.join(tdir, "interdistrict_referral_flow_matrix_2026.csv"), encoding="utf-8")):
            W[d_i[r["destination_district"].strip()], d_i[r["origin_district"].strip()]] = float(r["referral_flow_weight"])
        seen1, agg1 = set(), defaultdict(list)
        for r in csv.DictReader(open(os.path.join(tdir, "clinic_weekly_syndromic_panel_2024_2026.csv"), encoding="utf-8")):
            if r["syndromic_obs_id"] in seen1: continue
            seen1.add(r["syndromic_obs_id"])
            agg1[(int(r["week_index"]), d_i[norm(r["district_code"])])].append(float(r["excess_rate_per_100k"]))
        nw = max(k[0] for k in agg1) + 1
        Y = np.zeros((nw, 6))
        for (wi, di), vs in agg1.items():
            Y[wi, di] = float(np.mean(vs))
        ts = np.arange(2, nw)
        X1, y1 = [], []
        for idx_t, t in enumerate(ts):
            w1, w2 = W @ Y[t - 1], W @ Y[t - 2]
            for i in range(6):
                X1.append([1.0 if i == j else 0.0 for j in range(6)] + [w1[i], w2[i]] + [1.0 if idx_t == k else 0.0 for k in range(1, len(ts))])
                y1.append(Y[t, i])
        b1 = np.linalg.lstsq(np.asarray(X1), np.asarray(y1), rcond=None)[0]
        ph1, ph2 = float(b1[6]), float(b1[7])
        a1 = {DISTRICTS[i]: float(np.mean([Y[t, i] - ph1 * (W @ Y[t - 1])[i] - ph2 * (W @ Y[t - 2])[i] for t in ts])) for i in range(6)}

        # Step 2: Independent tier-stratified 36m washout equalisation
        cut = {r["district_code"].strip(): int(r["cutover_month_index"])
               for r in csv.DictReader(open(os.path.join(tdir, "ehr_platform_cutover_log_2026.csv"), encoding="utf-8"))}
        seen2, phist = set(), {}
        for r in csv.DictReader(open(os.path.join(tdir, "ehr_patient_encounter_history_2020_2026.csv"), encoding="utf-8")):
            if r["encounter_id"] in seen2: continue
            seen2.add(r["encounter_id"])
            pid = r["patient_id"].strip()
            if pid not in phist:
                phist[pid] = (norm(r["district_code"]), r["clinical_risk_tier"].strip(), [])
            phist[pid][2].append(int(r["month_index"]))
        rec26 = []
        for pid, (dc, tr, ms) in phist.items():
            ms.sort()
            m26s = [m for m in ms if 72 <= m <= 83]
            if not m26s: continue
            m26 = m26s[0]
            pr = [m for m in ms if m < m26]
            rec26.append((dc, tr, m26, m26 - cut[dc], (m26 - pr[-1]) if pr else None))
        refs = [x for x in rec26 if x[3] >= 36]
        rats = {t: {L: sum(1 for x in refs if x[1] == t and (x[4] is None or x[4] > 36))
                       / max(sum(1 for x in refs if x[1] == t and (x[4] is None or x[4] > L)), 1)
                    for L in range(1, 37)} for t in ("CHRONIC_HIGH", "GENERAL")}
        cnt2 = {d: 0.0 for d in DISTRICTS}
        for (dc, tr, m26, lo, gp) in rec26:
            if lo >= 36:
                if gp is None or gp > 36: cnt2[dc] += 1.0
            else:
                if gp is None or gp > lo: cnt2[dc] += rats[tr][lo]
        a2 = {d: cnt2[d] / (12.0 * pop[d]) for d in DISTRICTS}

        # Step 3: Independent split-sample replicate regression calibration
        seen3, m_d, m_wk, m_tr, m_w, m_y = set(), [], [], [], [], []
        for r in csv.DictReader(open(os.path.join(tdir, "sentinel_exposure_surveillance_2024_2026.csv"), encoding="utf-8")):
            if r["sentinel_obs_id"] in seen3: continue
            seen3.add(r["sentinel_obs_id"])
            m_d.append(norm(r["district_code"])); m_wk.append(int(r["epi_week"]))
            m_tr.append(r["assay_platform"].strip()); m_w.append(float(r["sentinel_reading"])); m_y.append(float(r["observed_excess_incidence"]))
        m_d, m_wk, m_tr, m_w, m_y = np.array(m_d), np.array(m_wk), np.array(m_tr), np.array(m_w), np.array(m_y)
        seen4, r_tr, r_w1, r_w2 = set(), [], [], []
        for r in csv.DictReader(open(os.path.join(tdir, "paired_assay_qc_panel_2025_2026.csv"), encoding="utf-8")):
            if r["replicate_pair_id"] in seen4: continue
            seen4.add(r["replicate_pair_id"])
            r_tr.append(r["assay_platform"].strip()); r_w1.append(float(r["reading_split_a"])); r_w2.append(float(r["reading_split_b"]))
        r_tr, r_w1, r_w2 = np.array(r_tr), np.array(r_w1), np.array(r_w2)
        vu = {t: float(0.5 * np.var(r_w1[r_tr == t] - r_w2[r_tr == t], ddof=1)) for t in ("FIELD_PORTABLE", "REGIONAL_LAB")}
        X3 = np.column_stack([np.ones(len(m_y))] + [(m_d == d).astype(float) for d in DISTRICTS[1:]] + [np.cos(2 * np.pi * m_wk / 52.0), np.sin(2 * np.pi * m_wk / 52.0), (m_tr == "REGIONAL_LAB").astype(float)])
        yr = m_y - X3 @ np.linalg.lstsq(X3, m_y, rcond=None)[0]
        wr = m_w - X3 @ np.linalg.lstsq(X3, m_w, rcond=None)[0]
        lam = {t: (float(np.var(wr[m_tr == t], ddof=1)) - vu[t]) / float(np.var(wr[m_tr == t], ddof=1)) for t in ("FIELD_PORTABLE", "REGIONAL_LAB")}
        xh = np.where(m_tr == "FIELD_PORTABLE", lam["FIELD_PORTABLE"] * wr, lam["REGIONAL_LAB"] * wr)
        beta = float(np.dot(xh, yr) / np.dot(xh, xh))
        a3 = {d: float(np.mean(m_y[m_d == d] - beta * m_w[m_d == d]) + beta * out27[d]) for d in DISTRICTS}

        tot = {d: a1[d] + a2[d] + a3[d] for d in DISTRICTS}
        tiers = {d: ("STAGE_2_RESPONSE" if tot[d] >= line else "STAGE_1_MONITORING") for d in DISTRICTS}

        # Compare against golden workbook formulas/values
        wb_g = openpyxl.load_workbook(os.path.join(gdir, "irvep_2027_surveillance_triage_model.xlsx"), data_only=False)
        ws_s1 = wb_g["01_Step1_Spatial_Transmission"]
        ws_s2 = wb_g["02_Step2_EHR_Washout"]
        ws_s3 = wb_g["03_Step3_Sentinel_EIV"]
        g_beta = float(ws_s3["C16"].value)
        assert abs(g_beta - beta) < 1e-3, f"Beta mismatch: {g_beta} vs {beta}"
        for r in range(6, 12):
            dc = ws_s1.cell(r, 2).value
            g_a1 = float(ws_s1.cell(r, 5).value) - float(ws_s1.cell(r, 6).value)
            g_a2 = float(ws_s2.cell(r, 6).value)
            g_a3 = float(ws_s3.cell(r, 4).value) + float(ws_s3.cell(r, 5).value) * g_beta
            assert abs(g_a1 - a1[dc]) < 0.02, f"A1 mismatch {dc}: {g_a1} vs {a1[dc]}"
            assert abs(g_a2 - a2[dc]) < 0.02, f"A2 mismatch {dc}: {g_a2} vs {a2[dc]}"
            assert abs(g_a3 - a3[dc]) < 0.02, f"A3 mismatch {dc}: {g_a3} vs {a3[dc]}"

        print(f"VERIFY PASS (independent zero-shared-code match from target.zip & golden.zip; tiers={tiers}).")


if __name__ == "__main__":
    verify()
