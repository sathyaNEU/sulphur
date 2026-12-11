#!/usr/bin/env python3
"""Independent zero-shared-code verifier for ag_task9 v3 reading ONLY target.zip and golden.zip."""
from __future__ import annotations

import csv
import datetime as dt
import io
import json
import os
import zipfile

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")


def _parse_dt(s: str) -> dt.date:
    s = s.strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    y, m, d = s.split("-")
    return dt.date(int(y), int(m), int(d))


def _load_xlsx_zip(zf: zipfile.ZipFile, name: str) -> list[dict]:
    wb = openpyxl.load_workbook(io.BytesIO(zf.read(name)), data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    hdr = [str(x) for x in rows[0]]
    return [dict(zip(hdr, r)) for r in rows[1:] if any(v is not None for v in r)]


def _load_csv_zip(zf: zipfile.ZipFile, name: str, id_col: str, date_col: str, xwalk: dict[str, str]) -> list[dict]:
    seen = set()
    out = []
    txt = io.StringIO(zf.read(name).decode("utf-8"))
    for r in csv.DictReader(txt):
        oid = r[id_col].strip()
        if oid in seen:
            continue
        seen.add(oid)
        r["_d"] = _parse_dt(r[date_col])
        bc = r["basin_code"].strip()
        r["_b"] = xwalk.get(bc, bc)
        out.append(r)
    return out


def verify() -> None:
    with zipfile.ZipFile(TARGET_ZIP, "r") as zt:
        xwalk = {}
        for r in csv.DictReader(io.StringIO(zt.read("basin_code_crosswalk.csv").decode("utf-8"))):
            xwalk[r["legacy_basin_code"].strip()] = r["canonical_basin_code"].strip()

        roster = [r for r in _load_xlsx_zip(zt, "basin_levee_roster_2027.xlsx") if r["status"] == "ACTIVE_2027"]
        basins = [r["basin_code"] for r in roster]
        line = float(roster[0]["statutory_threshold_cm"])

        p1 = {r["basin_code"]: (float(r["design_inflow_2027_m3s"]), float(r["approved_bypass_cap_2027_m3s"]))
              for r in _load_xlsx_zip(zt, "design_storm_bypass_plan_2027.xlsx") if r["status"] == "ACTIVE_2027"}
        p2 = {r["basin_code"]: (float(r["day0_antecedent_storage_mm"]), [float(r[f"day{k}_inflow_mm"]) for k in range(1, 7)])
              for r in _load_xlsx_zip(zt, "freshet_inflow_scenario_2027.xlsx") if r["status"] == "ACTIVE_2027"}
        p3 = {r["basin_code"]: (float(r["forecast_peak_flow_2027_m3s"]), float(r["forecast_debris_index_2027"]))
              for r in _load_xlsx_zip(zt, "watershed_debris_outlook_2027.xlsx") if r["status"] == "ACTIVE_2027"}

        s1_raw = _load_csv_zip(zt, "daily_storm_gauge_bypass_2024_2026.csv", "gauge_obs_id", "obs_date", xwalk)
        gt_raw = _load_csv_zip(zt, "bypass_channel_rating_log_2024_2026.csv", "gate_test_id", "test_date", xwalk)
        s2_raw = _load_csv_zip(zt, "daily_catchment_storage_2024_2026.csv", "storage_obs_id", "obs_date", xwalk)
        s3_raw = _load_csv_zip(zt, "bridge_pier_backwater_log_2024_2026.csv", "survey_event_id", "survey_date", xwalk)

    # Independent Step 1
    gd = np.array([float(r["test_bypass_m3s"]) for r in gt_raw])
    gdr = np.array([float(r["measured_stage_drop_cm"]) for r in gt_raw])
    gamma = float(np.dot(gd, gdr) / np.dot(gd, gd))
    h1 = {}
    for b in basins:
        sub = [r for r in s1_raw if r["_b"] == b]
        q = np.array([float(r["storm_inflow_m3s"]) for r in sub])
        y_nat = np.array([float(r["recorded_stage_cm"]) + gamma * float(r["bypass_diversion_m3s"]) for r in sub])
        c = np.linalg.lstsq(np.column_stack([np.ones(len(q)), q]), y_nat, rcond=None)[0]
        h1[b] = float(c[0] + c[1] * p1[b][0] - gamma * p1[b][1])

    # Independent Step 2
    s2_by_b = {b: sorted([r for r in s2_raw if r["_b"] == b], key=lambda x: x["_d"]) for b in basins}
    b_l, sp_l, i_l, st_l, h2_l = [], [], [], [], []
    for b in basins:
        seq = s2_by_b[b]
        for k in range(1, len(seq)):
            if (seq[k]["_d"] - seq[k - 1]["_d"]).days == 1:
                b_l.append(b)
                sp_l.append(float(seq[k - 1]["catchment_storage_mm"]))
                i_l.append(float(seq[k]["daily_inflow_mm"]))
                st_l.append(float(seq[k]["catchment_storage_mm"]))
                h2_l.append(float(seq[k]["detention_stage_cm"]))
    b_arr2 = np.array(b_l, dtype=object)
    sp2, i2, st2, h2a = np.array(sp_l), np.array(i_l), np.array(st_l), np.array(h2_l)
    rho, eta = np.linalg.lstsq(np.column_stack([sp2, i2]), st2, rcond=None)[0]
    Xh2 = np.column_stack([(b_arr2 == b).astype(float) for b in basins] + [st2, i2])
    ch2 = np.linalg.lstsq(Xh2, h2a, rcond=None)[0]
    h2 = {}
    for idx, b in enumerate(basins):
        s_r = p2[b][0]
        for iv in p2[b][1]:
            s_r = float(rho) * s_r + float(eta) * iv
        h2[b] = float(ch2[idx] + ch2[6] * s_r + ch2[7] * p2[b][1][-1])

    # Independent Step 3
    b_arr3 = np.array([r["_b"] for r in s3_raw], dtype=object)
    fl3 = np.array([float(r["channel_flow_m3s"]) for r in s3_raw])
    w3 = np.array([float(r["woody_debris_index"]) for r in s3_raw])
    y3 = np.array([float(r["bridge_stage_cm"]) for r in s3_raw])
    sub3, exc3 = np.minimum(fl3, 100.0), np.maximum(0.0, fl3 - 100.0)
    Xh3 = np.column_stack([(b_arr3 == b).astype(float) for b in basins] + [sub3, exc3, w3 * exc3])
    ch3 = np.linalg.lstsq(Xh3, y3, rcond=None)[0]
    h3 = {}
    for idx, b in enumerate(basins):
        fv, wv = p3[b]
        h3[b] = float(ch3[idx] + ch3[6] * min(fv, 100.0) + ch3[7] * max(0.0, fv - 100.0) + ch3[8] * wv * max(0.0, fv - 100.0))

    tot = {b: h1[b] + h2[b] + h3[b] for b in basins}
    tiers = {b: ("LEVEE_REINFORCEMENT_REQUIRED" if tot[b] >= line else "ROUTINE_SURVEILLANCE") for b in basins}

    # Compare against golden.zip
    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zg:
        jdata = json.loads(zg.read("bcrbfa_2027_levee_mandates.json").decode("utf-8"))
        wb = openpyxl.load_workbook(io.BytesIO(zg.read("bcrbfa_2027_freshet_stage_model.xlsx")), data_only=True)
        ws0 = wb["00_Executive_Decision"]

    for rec in jdata["basins"]:
        b = rec["basin_code"]
        assert abs(rec["h1_storm_bypass_cm"] - round(h1[b], 2)) < 1e-6, f"JSON H1 fail {b}"
        assert abs(rec["h2_storage_routing_cm"] - round(h2[b], 2)) < 1e-6, f"JSON H2 fail {b}"
        assert abs(rec["h3_overbank_debris_cm"] - round(h3[b], 2)) < 1e-6, f"JSON H3 fail {b}"
        assert abs(rec["projected_peak_stage_cm"] - round(tot[b], 2)) < 1e-6, f"JSON total fail {b}"
        assert rec["classification"] == tiers[b], f"JSON tier fail {b}"

    for r in range(8, 14):
        b = ws0.cell(r, 2).value
        assert abs(float(ws0.cell(r, 5).value) - h1[b]) < 1e-3, f"XLSX H1 fail {b}"
        assert abs(float(ws0.cell(r, 6).value) - h2[b]) < 1e-3, f"XLSX H2 fail {b}"
        assert abs(float(ws0.cell(r, 7).value) - h3[b]) < 1e-3, f"XLSX H3 fail {b}"
        assert abs(float(ws0.cell(r, 8).value) - tot[b]) < 1e-3, f"XLSX total fail {b}"
        assert ws0.cell(r, 10).value == tiers[b], f"XLSX tier fail {b}"

    print(f"VERIFY PASS (independent zero-shared-code match from target.zip & golden.zip; tiers={tiers}).")


if __name__ == "__main__":
    verify()
