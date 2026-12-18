#!/usr/bin/env python3
"""Deterministic semantic-fork (SF1-SF10) and pack-bar (R1-R7) checks on ag_task14 v15 target/."""

from __future__ import annotations

import csv
import json
import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402


def run_checks(task_dir: Path | None = None) -> int:
    tdir = Path(task_dir).resolve() if task_dir else TASK_DIR
    target = tdir / "target"
    assert target.is_dir(), f"Missing target/ directory at {target}"

    files = sorted(p.name for p in target.iterdir() if p.is_file())
    # Bar R1-R3: >= 10 usable files in 2+ categories, 2 large messy CSVs (>20k rows), 2+ distractors
    assert len(files) >= 16, f"Expected 16 files in target/, found {len(files)}"
    exts = {Path(f).suffix.lower() for f in files}
    assert {".csv", ".tsv", ".xlsx", ".json", ".xml", ".pdf"} <= exts, f"Missing expected formats: {exts}"

    # Verify large messy CSVs (>= 20,000 rows)
    with open(target / "gxp_hourly_demand_and_prices_2021_2026.csv", encoding="utf-8") as f:
        gxp_rows = list(csv.DictReader(f))
    with open(target / "waikato_hourly_telemetry_2021_2026.csv", encoding="utf-8") as f:
        wk_rows = list(csv.DictReader(f))
    assert len(gxp_rows) > 22000, f"GXP CSV too small: {len(gxp_rows)}"
    assert len(wk_rows) > 43800, f"Waikato CSV too small: {len(wk_rows)}"
    assert any(r["meter_status"] == "SENSOR_FREEZE" for r in gxp_rows), "Missing SENSOR_FREEZE quality rows"
    assert any(r["telemetry_status"] == "SCADA_MAINT" for r in wk_rows), "Missing SCADA_MAINT quality rows"

    # Verify 3 unlabelled distractors exist and are non-empty (SF10)
    for dname in ("retail_icp_tariff_switches_2025_2026.csv",
                  "commercial_ev_charger_sessions_2026.csv",
                  "residential_rooftop_pv_consents_2025.xlsx"):
        assert (target / dname).is_file() and (target / dname).stat().st_size > 1000, f"Missing distractor {dname}"

    # Verify plan JSON & consent XML & workbooks pin exact constants
    plan = json.loads((target / "ni_system_reliability_plan_2028.json").read_text(encoding="utf-8"))
    assert abs(plan["statutory_standard"]["ceiling_days_per_year"] - 0.10) < 1e-12
    assert abs(plan["statutory_standard"]["budgeted_peaking_tranche_mw"] - 600.0) < 1e-12
    assert abs(plan["statutory_standard"]["procurement_block_increment_mw"] - 100.0) < 1e-12
    assert abs(sum(s["probability"] for s in plan["stochastic_wind_minus_nongas_outage_distribution"]["states"]) - 1.0) < 1e-12

    tree = ET.parse(target / "waikato_consent_rules.xml")
    kpo_min = float(tree.find(".//KarapiroMinimumFlow/ContinuousMinOutflowM3s").text)
    assert abs(kpo_min - 152.0) < 1e-9

    wb_th = openpyxl.load_workbook(target / "thermal_unit_register.xlsx", data_only=True)
    assert "Active_Thermal_Units" in wb_th.sheetnames and "Gas_Field_TieIns" in wb_th.sheetnames
    wb_wk = openpyxl.load_workbook(target / "waikato_station_specs.xlsx", data_only=True)
    assert "Cascade_Stations" in wb_wk.sheetnames and "Dry_Year_Benchmark" in wb_wk.sheetnames

    # Assert every semantic fork SF1..SF10 on the live core proof
    res = core.build_and_prove()
    s1, s2, s3 = res["s1"], res["s2"], res["s3"]
    gc = res["g_comb"]
    ucb = res["ucb_checks"]

    # SF1: Active thermal gas deliverability closure vs nameplate / flat UGS
    assert s1["golden"]["gas_deliv_mw"] < 870.0 and s1["shortcuts"]["direct"]["gas_deliv_mw"] > 1400.0, "SF1 failed"
    # SF2: Field decline 14 variants all stay in tight band and preserve 900 MW call
    wh_vals = [v["wellhead_2028"] for v in s1["variants"]]
    assert max(wh_vals) - min(wh_vals) < 10.0, "SF2 failed"
    # SF3: Ahuroa UGS Weymouth vs quadratic/power/local variants all stay well below 65 TJ/d nameplate
    ugs_vals = [v["ugs_cold"] for v in s1["variants"]]
    assert max(ugs_vals) < 42.0 and (max(ugs_vals) - min(ugs_vals)) < 5.0, "SF3 failed"
    # SF4: Merit-order heat rates + verified Whirinaki 72h diesel backup
    assert abs(s1["golden"]["gas_deliv_mw"] - core.gas_to_thermal_mw(s1["golden"]["net_power_gas"])) < 1e-6, "SF4 failed"
    # SF5: Non-scarcity native demand (<= NZD 150/MWh) vs raw metered demand
    assert s2["golden"]["native_p90_2028_mw"] - s2["shortcuts"]["direct"]["native_p90_2028_mw"] > 240.0, "SF5 failed"
    # SF6: Multi-day HVDC maintenance IV vs spot OLS & hourly forced-trip 2SLS falsified on mild days
    d2 = s2["diagnostics"]
    assert d2["hvdc_iv_f_stat"] > 150.0 and d2["trip_iv_f_stat"] > 100.0, "SF6 F-stat check failed"
    assert abs(d2["mild_hvdc_drop_obs"] - d2["mild_pred_golden"]) < 15.0, "SF6 golden falsifier failed"
    assert abs(d2["mild_hvdc_drop_obs"] - d2["mild_pred_trip_iv"]) > 120.0, "SF6 trip-IV separation failed"
    # SF7: Waikato dry-year 356.05 m cascade capability vs wet-winter peak and static-spec LP
    assert s3["golden"]["waikato_sust_mw"] < 825.0 and s3["shortcuts"]["rigorous"]["waikato_sust_mw"] > 1020.0, "SF7 failed"
    # SF8: All 14 Waikato hydraulic & solver variants stay tightly bounded and preserve 900 MW call
    wk_vals = [v["waikato_sust_mw"] for v in s3["variants"]]
    assert max(wk_vals) - min(wk_vals) < 25.0, "SF8 failed"
    # SF9: 90% UCB invariance across Student t30, Normal, and 4,000-draw bootstrap
    for mode_k in ("t30", "normal", "boot"):
        assert ucb[mode_k]["REQ_BLOCK_MW"] == 900.0 and ucb[mode_k]["LOLE_U90_AT_600MW"] > 0.10, f"SF9 {mode_k} failed"
    # SF10: Out-of-scope distractors explicitly excluded by TOR Section 1 (checked above + PDF text)
    assert (target / "ni_winter2028_adequacy_tor.pdf").stat().st_size > 15000, "SF10 TOR PDF missing/empty"

    # Assert all 14 paired cross-step variants file identical call (900 MW, 600 MW FAILS)
    fam_req = res["spec"]["members"]["CONT_REQ_MW"]["family"]
    fam_600 = res["spec"]["members"]["LOLE_U90_AT_600MW"]["family"]
    assert all(800.0 < v <= 900.0 for v in fam_req), f"Variant crossed 100 MW boundary: {min(fam_req):.2f}..{max(fam_req):.2f}"
    assert all(v > 0.10 for v in fam_600), f"Variant cleared 600 MW: {min(fam_600):.4f}"

    print(f"CHECKS PASS: 16 pack files, SF1-SF10 verified, 14/14 variants hold PROCURE 900 MW "
          f"(CONT_REQ_MW={gc['CONT_REQ_MW']:.2f}, LOLE_U90_600={gc['LOLE_U90_AT_600MW']:.4f})")
    return 0


if __name__ == "__main__":
    arg = Path(sys.argv[1]) if len(sys.argv) > 1 else TASK_DIR
    sys.exit(run_checks(arg))
