#!/usr/bin/env python3
"""Completely independent zero-shared-code verifier for ag_task2 v4 (Estonia EMPDRO).

Reads ONLY raw files in ag_task2/target/ with fresh independent algorithms (degree-4 polynomial WLS for C1,
OLS with county dummies + crossing indicator + excess for C2, median-stripped quiet-MAD z >= 4.5 onset for C3)
and asserts exact certification call agreement and close numerical parity with ag_task2/generator/figures.json.
"""
import bisect
import csv
import datetime as dt
import json
import os

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")


def _parse_d(s):
    s = s.strip()
    if "." in s:
        dd, mm, yy = s.split(".")
        return dt.date(int(yy), int(mm), int(dd))
    yy, mm, dd = s.split("-")
    return dt.date(int(yy), int(mm), int(dd))


def verify_independent():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    counties = list(fig["golden"]["counties"].keys())
    cidx = {c: i for i, c in enumerate(counties)}

    # --- 1. Independent Step 1 (degree-4 weighted polynomial on reconstructed FULL_CANVASS elapsed phase) ---
    wb_sc = openpyxl.load_workbook(os.path.join(TARGET_DIR, "county_canvass_schedule_2026.xlsx"), data_only=True)
    ws_sc = wb_sc["Canvass_Schedule_2026"]
    cyc_d = {}
    q26_by_c = {c: [] for c in counties}
    for row in list(ws_sc.iter_rows(values_only=True))[1:]:
        if not row[0]:
            continue
        mc, _, cty, cd, lfc, _, _ = row
        cyc_d[mc] = float(cd)
        q26_by_c[cty].append((dt.date(2026, 12, 31) - _parse_d(str(lfc))).days / float(cd))

    fc_map = {}
    with open(os.path.join(TARGET_DIR, "municipal_field_canvass_register_2016_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["event_type"] == "FULL_CANVASS":
                fc_map.setdefault(r["municipality_id"], []).append(_parse_d(r["event_date"]))
    for mc in fc_map:
        fc_map[mc].sort()

    seen1 = set()
    s1_by_c = {c: ([], [], []) for c in counties}
    with open(os.path.join(TARGET_DIR, "municipal_canvass_audit_history_2020_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["audit_id"] in seen1:
                continue
            seen1.add(r["audit_id"])
            ad = _parse_d(r["audit_date"])
            fds = fc_map[r["municipality_id"]]
            pos = bisect.bisect_right(fds, ad) - 1
            qv = (ad - fds[pos]).days / cyc_d[r["municipality_id"]]
            nd = float(r["sampled_dwellings"])
            rt = 100.0 * float(r["frame_error_count"]) / nd
            s1_by_c[r["county"]][0].append(qv)
            s1_by_c[r["county"]][1].append(rt)
            s1_by_c[r["county"]][2].append(nd)

    ind_c1 = {}
    for c in counties:
        qa = np.array(s1_by_c[c][0])
        ya = np.array(s1_by_c[c][1])
        wa = np.sqrt(np.array(s1_by_c[c][2]))
        X = np.column_stack([qa ** k for k in range(5)])
        beta = np.linalg.lstsq(X * wa[:, None], ya * wa, rcond=None)[0]
        ind_c1[c] = float(np.mean([sum(beta[k] * (qm ** k) for k in range(5)) for qm in q26_by_c[c]]))

    # --- 2. Independent Step 2 (unweighted additive crossing OLS) ---
    cap_map = {}
    with open(os.path.join(TARGET_DIR, "municipal_tax_parameters_2022_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cap_map[(r["tax_district_id"], int(r["tax_year"]))] = float(r["primary_exemption_cap_eur"]) / 1000.0

    seen2 = set()
    x_rows, y_rows = [], []
    with open(os.path.join(TARGET_DIR, "dwelling_exemption_audits_2022_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["batch_id"] in seen2:
                continue
            seen2.add(r["batch_id"])
            ci = cidx[r["county"]]
            vk = float(r["mean_assessed_value_eur"]) / 1000.0
            ck = cap_map[(r["tax_district_id"], int(r["tax_year"]))]
            vec = [0.0] * (len(counties) + 2)
            vec[ci] = 1.0
            vec[len(counties)] = 1.0 if vk > ck else 0.0
            vec[len(counties) + 1] = max(vk - ck, 0.0) / 10.0
            x_rows.append(vec)
            y_rows.append(100.0 * float(r["misclassified_dwellings"]) / float(r["audited_dwellings"]))
    X2 = np.array(x_rows)
    y2 = np.array(y_rows)
    b2 = np.linalg.lstsq(X2, y2, rcond=None)[0]

    roll_preds = {c: [] for c in counties}
    with open(os.path.join(TARGET_DIR, "parcel_valuation_roll_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            c = r["county"]
            ci = cidx[c]
            vk = float(r["assessed_value_eur"]) / 1000.0
            ck = cap_map[(r["tax_district_id"], 2026)]
            pred = b2[ci] + b2[len(counties)] * (1.0 if vk > ck else 0.0) + b2[len(counties) + 1] * max(vk - ck, 0.0) / 10.0
            roll_preds[c].append(pred)
    ind_c2 = {c: float(np.mean(roll_preds[c])) for c in counties}

    # --- 3. Independent Step 3 (trimmed-mean synoptic strip + quiet IQR floor + z >= 4.5 onset) ---
    d0 = dt.date(2022, 1, 1)
    tsum = np.zeros((len(counties), 1825))
    tcnt = np.zeros((len(counties), 1825), dtype=int)
    seen3 = set()
    with open(os.path.join(TARGET_DIR, "daily_district_duplicate_telemetry_2022_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["telemetry_id"] in seen3:
                continue
            seen3.add(r["telemetry_id"])
            di = (_parse_d(r["record_date"]) - d0).days
            ci = cidx[r["county"]]
            tsum[ci, di] += float(r["duplicate_rate_per_10k"])
            tcnt[ci, di] += 1
    tel = tsum / tcnt

    buls = []
    with open(os.path.join(TARGET_DIR, "duplication_incident_bulletins_2022_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            buls.append(((_parse_d(r["alert_date"]) - d0).days, cidx[r["primary_alert_county"]], float(r["cumulative_error_impact_5yr_pp"])))

    cent = tel - np.median(tel, axis=1, keepdims=True)
    syn = np.mean(np.sort(cent, axis=0)[2:6], axis=0)
    res = cent - syn[None, :]
    quiet = np.ones(1825, dtype=bool)
    for bday, _, _ in buls:
        quiet[max(0, bday - 4):min(1825, bday + 2)] = False
    iqr_sc = np.array([(np.percentile(res[ci, quiet], 75) - np.percentile(res[ci, quiet], 25)) / 1.349 for ci in range(len(counties))])
    zmat = res / iqr_sc[:, None]

    c3_sum = {c: 0.0 for c in counties}
    for bday, alrt, imp in buls:
        origin = alrt
        for back in range(5, 0, -1):
            td = bday - back
            if td >= 0:
                hits = np.where(zmat[:, td] >= 4.5)[0]
                if len(hits) > 0:
                    origin = int(hits[np.argmax(zmat[hits, td])])
                    break
        c3_sum[counties[origin]] += imp
    ind_c3 = {c: c3_sum[c] / 5.0 for c in counties}

    # --- Reconcile against golden ---
    for c in counties:
        gd = fig["golden"]["counties"][c]
        tot_ind = ind_c1[c] + ind_c2[c] + ind_c3[c]
        call_ind = "Mandatory Field Re-Enumeration" if tot_ind >= 10.0 else "Direct Register Publication"
        assert call_ind == gd["designation"], f"Call mismatch on {c}: ind={call_ind} ({tot_ind:.2f}) vs gold={gd['designation']}"
        assert abs(ind_c1[c] - gd["c1_pct"]) < 0.35, f"C1 drift on {c}: {ind_c1[c]:.2f} vs {gd['c1_pct']:.2f}"
        assert abs(ind_c2[c] - gd["c2_pct"]) < 0.20, f"C2 drift on {c}: {ind_c2[c]:.2f} vs {gd['c2_pct']:.2f}"
        assert abs(ind_c3[c] - gd["c3_pct"]) < 0.30, f"C3 drift on {c}: {ind_c3[c]:.2f} vs {gd['c3_pct']:.2f}"

    print("INDEPENDENT VERIFY PASS: zero-shared-code poly4 C1, additive OLS C2, trimmed-IQR C3 match all 8 calls and rates.")


if __name__ == "__main__":
    verify_independent()
