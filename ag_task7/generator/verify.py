#!/usr/bin/env python3
"""Zero-shared-code independent verifier for ag_task7 v2 reading strictly from target.zip and golden.zip."""
from __future__ import annotations

import csv
import datetime as dt
import os
import tempfile
import zipfile
from collections import defaultdict

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
HOSPITALS = ("ZURI-KSP", "BERN-INS", "BASE-UNI", "GENV-HUG", "VAUD-CHU", "TICI-EOC")
PROCS = ("CARDIAC_VALVE", "ORTHO_REVISION", "VASCULAR_GRAFT")
UNITS = ("SURGICAL_THEATRE", "PHARMACY_DISPENSING", "REHAB_DISCHARGE")
BASE_DATE = dt.date(2024, 1, 1)


def _pd(s: str) -> dt.date:
    s = s.strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    y, m, d = s.split("-")
    return dt.date(int(y), int(m), int(d))


def verify() -> None:
    with tempfile.TemporaryDirectory(prefix="ver_ag7_") as tmp:
        tdir = os.path.join(tmp, "target")
        gdir = os.path.join(tmp, "golden")
        with zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip")) as zf:
            zf.extractall(tdir)
        with zipfile.ZipFile(os.path.join(TASK_DIR, "golden.zip")) as zf:
            zf.extractall(gdir)

        cw = {r["legacy_code"].strip(): r["canonical_hospital_code"].strip()
              for r in csv.DictReader(open(os.path.join(tdir, "hospital_code_crosswalk.csv"), encoding="utf-8"))}
        nm = lambda c: cw.get(c.strip(), c.strip())

        # Step 1
        seen, cells = set(), defaultdict(list)
        for r in csv.DictReader(open(os.path.join(tdir, "bundled_complication_ledger_2025_2026.csv"), encoding="utf-8")):
            if r["episode_id"] in seen: continue
            seen.add(r["episode_id"])
            cells[(nm(r["staging_hub"]), r["procedure_class"].strip())].append(float(r["complication_cost_chf"]))
        c1 = {h: float(np.mean([float(np.mean(cells[(h, p)])) for p in PROCS])) for h in HOSPITALS}

        # Step 2
        seen2, m_mo, m_h, m_ch, m_w, m_y = set(), [], [], [], [], []
        for r in csv.DictReader(open(os.path.join(tdir, "surgical_acuity_cost_panel_2024_2026.csv"), encoding="utf-8")):
            if r["case_id"] in seen2: continue
            seen2.add(r["case_id"])
            m_mo.append(_pd(r["surgery_date"]).month); m_h.append(nm(r["hospital_code"]))
            m_ch.append(r["intake_channel"].strip()); m_w.append(float(r["preop_acuity_score"])); m_y.append(float(r["surgical_episode_cost_chf"]))
        m_mo, m_h, m_ch, m_w, m_y = np.array(m_mo), np.array(m_h, dtype=object), np.array(m_ch, dtype=object), np.array(m_w), np.array(m_y)

        seenr, r_ch, r_d = set(), [], []
        for r in csv.DictReader(open(os.path.join(tdir, "paired_acuity_workups_2025_2026.csv"), encoding="utf-8")):
            if r["workup_pair_id"] in seenr: continue
            seenr.add(r["workup_pair_id"])
            r_ch.append(r["intake_channel"].strip()); r_d.append(float(r["acuity_score_a"]) - float(r["acuity_score_b"]))
        r_ch, r_d = np.array(r_ch, dtype=object), np.array(r_d)
        vu = {ch: float(0.5 * np.var(r_d[r_ch == ch], ddof=1)) for ch in ("PRIMARY_CARE_REFERRAL", "HOSPITAL_PREADMIT")}

        X = np.column_stack([np.ones(len(m_y))] + [(m_h == h).astype(float) for h in HOSPITALS[1:]] + [np.cos(2 * np.pi * m_mo / 12.0), np.sin(2 * np.pi * m_mo / 12.0), (m_ch == "HOSPITAL_PREADMIT").astype(float)])
        yr = m_y - X @ np.linalg.lstsq(X, m_y, rcond=None)[0]
        wr = m_w - X @ np.linalg.lstsq(X, m_w, rcond=None)[0]
        lam = {ch: (float(np.var(wr[m_ch == ch], ddof=1)) - vu[ch]) / float(np.var(wr[m_ch == ch], ddof=1)) for ch in ("PRIMARY_CARE_REFERRAL", "HOSPITAL_PREADMIT")}
        xh = np.where(m_ch == "PRIMARY_CARE_REFERRAL", lam["PRIMARY_CARE_REFERRAL"] * wr, lam["HOSPITAL_PREADMIT"] * wr)
        beta = float(np.dot(xh, yr) / np.dot(xh, xh))
        c2 = {h: float(np.mean(m_y[m_h == h] - beta * m_w[m_h == h])) for h in HOSPITALS}

        # Step 3
        h_idx, u_idx = {h: i for i, h in enumerate(HOSPITALS)}, {u: i for i, u in enumerate(UNITS)}
        seent, tv, md = set(), {}, 0
        for r in csv.DictReader(open(os.path.join(tdir, "daily_ward_telemetry_2024_2026.csv"), encoding="utf-8")):
            if r["telemetry_id"] in seent: continue
            seent.add(r["telemetry_id"])
            do = (_pd(r["obs_date"]) - BASE_DATE).days
            md = max(md, do)
            tv[(do, h_idx[nm(r["hospital_code"])], u_idx[r["ward_unit"].strip()])] = float(r["ward_load_index"])
        tele = np.zeros((md + 1, 6, 3))
        for k, v in tv.items(): tele[k] = v
        Z = np.zeros_like(tele)
        for hi in range(6):
            for ui in range(3):
                s = tele[:, hi, ui]; med = float(np.median(s)); mad = 1.4826 * float(np.median(np.abs(s - med)))
                Z[:, hi, ui] = (s - med) / mad
        seeni, c3_sum = set(), {h: 0.0 for h in HOSPITALS}
        for r in csv.DictReader(open(os.path.join(tdir, "ward_overrun_incidents_2024_2026.csv"), encoding="utf-8")):
            if r["incident_id"] in seeni: continue
            seeni.add(r["incident_id"])
            h = nm(r["hospital_code"]); hi = h_idx[h]; day = (_pd(r["discharge_date"]) - BASE_DATE).days
            chosen = None
            for lag in range(4, -1, -1):
                if day - lag >= 0 and np.max(Z[day - lag, hi, :]) >= 2.5:
                    chosen = int(np.argmax(Z[day - lag, hi, :])); break
            if chosen == 0:
                c3_sum[h] += float(r["overrun_cost_chf"])
        # Read active per-network denominators from roster
        wb_ros = openpyxl.load_workbook(os.path.join(tdir, "hospital_network_roster_2027.xlsx"), data_only=True)
        ep_den = {}
        for row in wb_ros["Network_Roster_2027"].iter_rows(min_row=2, values_only=True):
            if row[0] is not None and str(row[7]).strip() == "ACTIVE_2027":
                ep_den[str(row[1]).strip()] = float(row[5])
        c3 = {h: c3_sum[h] / ep_den[h] for h in HOSPITALS}

        # Compare against golden workbook
        wb = openpyxl.load_workbook(os.path.join(gdir, "hmhqc_2027_surgical_cost_benchmark.xlsx"), data_only=False)
        ws1, ws2, ws3 = wb["01_Step1_Hub_Complications"], wb["02_Step2_Acuity_EIV"], wb["03_Step3_Ward_Overruns"]
        tiers = {}
        for idx in range(6):
            h = ws1.cell(6 + idx, 2).value
            c1_xl = np.mean([ws1.cell(6 + idx, col).value for col in (3, 4, 5)])
            c2_xl = ws2.cell(6 + idx, 4).value - ws2["C16"].value * ws2.cell(6 + idx, 5).value
            c3_xl = ws3.cell(6 + idx, 5).value / ws3.cell(6 + idx, 6).value
            assert abs(c1_xl - c1[h]) < 0.15, f"C1 mismatch {h}: {c1_xl} vs {c1[h]}"
            assert abs(c2_xl - c2[h]) < 0.25, f"C2 mismatch {h}: {c2_xl} vs {c2[h]}"
            assert abs(c3_xl - c3[h]) < 0.15, f"C3 mismatch {h}: {c3_xl} vs {c3[h]}"
            tot = c1[h] + c2[h] + c3[h]
            tiers[h] = "REMEDIATION_REQUIRED" if tot >= 30500.0 else "BENCHMARK_COMPLIANT"
        print(f"VERIFY PASS (independent zero-shared-code match from target.zip & golden.zip; verdicts={tiers}).")


if __name__ == "__main__":
    verify()
