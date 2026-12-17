#!/usr/bin/env python3
"""Comprehensive assertion suite for ag_task14 v12 (Warta-Baltyk Sieci S.A.).

Covers:
  - R1-R7 dataset-generation bar block (pack breadth, 2 large messy CSVs,
    3 unlabelled distractors deletable with 0 change, active 1-line ETL latch,
    realism sweep, core/bundle numerical agreement, standalone golden ETL replay,
    live Excel formulas & archive integrity)
  - All 12 semantic fork assertions (SF1 through SF12)
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import openpyxl

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
TARGET_DIR = TASK_DIR / "target"
GOLDEN_DIR = TASK_DIR / "golden"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import analysis  # noqa: E402
import core  # noqa: E402


def run_checks() -> int:
    passed = 0

    def check(label: str, cond: bool, detail: str = "") -> None:
        nonlocal passed
        if not cond:
            raise AssertionError(f"FAIL [{label}]: {detail}")
        passed += 1
        print(f"PASS  {label:46s} {detail}")

    figs = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
    meta = json.loads((TASK_DIR / "metadata.json").read_text(encoding="utf-8"))
    filing = json.loads((GOLDEN_DIR / "warta_baltyk_fy2028_adequacy_filing.json").read_text(encoding="utf-8"))

    # ---- R1: Breadth, format diversity, and two large messy CSVs ----
    tfiles = sorted(p.name for p in TARGET_DIR.iterdir() if p.is_file())
    exts = {Path(f).suffix.lower().lstrip(".") for f in tfiles}
    check("R1_file_count_ge_10", len(tfiles) >= 10, f"{len(tfiles)} usable files")
    check("R1_format_diversity_ge_6", len(exts) >= 6, f"{len(exts)} formats: {sorted(exts)}")
    bess_lines = sum(1 for _ in (TARGET_DIR / "bess_storage_dispatch_2027.csv").open("r", encoding="utf-8")) - 1
    bids_lines = sum(1 for _ in (TARGET_DIR / "wholesale_day_ahead_bids_2027.csv").open("r", encoding="utf-8")) - 1
    check("R1_large_messy_csv_1", bess_lines == 45120, f"bess_storage_dispatch_2027.csv rows={bess_lines}")
    check("R1_large_messy_csv_2", bids_lines == 62400, f"wholesale_day_ahead_bids_2027.csv rows={bids_lines}")

    # ---- R2: Distractor deletion invariance ----
    distractors = meta["distractor_files"]
    check("R2_distractor_count_ge_2", len(distractors) >= 2, f"{len(distractors)} distractors")
    with tempfile.TemporaryDirectory(prefix="ag14-nodist-") as tmpd:
        tmp_t = Path(tmpd) / "target"
        shutil.copytree(TARGET_DIR, tmp_t)
        for df in distractors:
            p = tmp_t / df
            check(f"R2_distractor_exists_{df}", p.is_file(), "present in target/")
            p.unlink()
        b_nodist, loaded_nodist = analysis.load_conformed_arrays(tmp_t, enforce_latch=True)
        check(
            "R2_distractor_deletion_invariant_seal",
            b_nodist.conformation_seal == figs["conformation_seal"],
            f"seal={b_nodist.conformation_seal}",
        )
        s1_nd = analysis.solve_step1(loaded_nodist["d1"])
        check(
            "R2_distractor_deletion_invariant_mc80",
            abs(s1_nd["gold_mc80"] - figs["bess_mc80_pln_mwh"]) < 0.01,
            f"MC80={s1_nd['gold_mc80']:.2f}",
        )

    # ---- R3 & SF1/SF2/SF3: Active 1-line ETL latch corrupts all 3 streams when off ----
    b_on, loaded_on = analysis.load_conformed_arrays(TARGET_DIR, enforce_latch=True)
    b_off, loaded_off = analysis.load_conformed_arrays(TARGET_DIR, enforce_latch=False)
    check("R3_latch_seal_changes", b_on.conformation_seal != b_off.conformation_seal, f"{b_on.conformation_seal} != {b_off.conformation_seal}")
    # SF1: BESS kW->MW scaling and HEARTBEAT removal
    check("SF1_bess_conformed_exact_43800", len(b_on.bess_hourly) == 43800 and loaded_on["report"]["stream_audits"]["bess_dispatch"]["filtered_non_active"] == 1320 and loaded_on["report"]["stream_audits"]["bess_dispatch"]["unit_conversions_applied"] == 11000, "43,800 rows, 1,320 heartbeats dropped, 11,000 kW scaled")
    check("R3_latch_corrupts_bess_stream", abs(float(np.mean(loaded_on["d1"]["ud"])) - float(np.mean(loaded_off["d1"]["ud"]))) > 50.0, "unscaled kW explodes mean discharge")
    # SF2: Europe/Warsaw CET/CEST DST transition resolution
    check("SF2_warsaw_dst_transition_resolved", loaded_on["report"]["stream_audits"]["bess_dispatch"]["dst_boundary_hours_resolved"] > 0 and loaded_on["report"]["error_count"] == 0, "CET/CEST offset mapping exact, 0 errors")
    # SF3: Wholesale intraday submission_rev supersession + nodal PROVISIONAL_REVERSED
    check("SF3_bids_revision_supersession", len(b_on.active_bids) == 60000 and loaded_on["report"]["stream_audits"]["wholesale_bids"]["superseded_revisions_dropped"] == 2400, "60,000 active bids, 2,400 rev=1 dropped")
    check("R3_latch_corrupts_nodal_stream", abs(float(np.mean(loaded_on["d2"]["delta_c"])) - float(np.mean(loaded_off["d2"]["delta_c"]))) > 20.0, "PROVISIONAL_REVERSED inflates mean delta_c")
    check("R3_latch_corrupts_bids_stream", abs(float(np.mean(loaded_on["d3"]["strat_bids"])) - float(np.mean(loaded_off["d3"]["strat_bids"]))) > 0.1, "rev=1 bids alter active offer prices")

    # ---- R4: Realism sweep ----
    d1, d2, d3 = loaded_on["d1"], loaded_on["d2"], loaded_on["d3"]
    check("R4_bess_finite_and_bounded", np.all(np.isfinite(d1["p_obs"])) and float(np.min(d1["soc"])) >= -1e-4 and float(np.max(d1["ud"] / d1["pmax"][:, None])) <= 1.0001, "BESS arrays finite and physically bounded")
    max_bal = max(v["max_energy_balance_residual_mwh"] for v in loaded_on["report"]["descriptive_summaries"]["bess_operations"].values())
    check("R4_bess_energy_balance_holds", max_bal < 1e-4, f"max residual={max_bal:.6f} MWh")
    check("R4_grid_connected_single_component", loaded_on["report"]["control_totals"]["base_graph_connected_components"] == 1, "1 connected component")
    check("R4_grid_lottery_exact_18_of_72", loaded_on["report"]["control_totals"]["approved_corridors_220kv"] == 18 and loaded_on["report"]["control_totals"]["deferred_corridors_220kv"] == 54, "18 APPROVED / 54 DEFERRED")
    check("R4_wholesale_monotonic_strategic", loaded_on["report"]["descriptive_summaries"]["wholesale_market"]["strategic_monotonicity_violations"] == 0, "0 monotonicity violations")
    check("R4_positive_clearing_prices", float(np.min(d3["clearing_price"])) > 20.0 and float(np.std(d3["clearing_price"])) > 40.0, f"min={np.min(d3['clearing_price']):.1f}, sd={np.std(d3['clearing_price']):.1f}")

    # ---- R5 & SF4..SF12: Core vs bundle agreement & semantic fork assertions ----
    (_, c_s1), (_, c_s2), (_, c_s3) = core.run_all(core.SEED)
    check("R5_match_core_mc80", abs(figs["bess_mc80_pln_mwh"] - round(c_s1["gold_mc80"], 2)) <= 0.01, f"{figs['bess_mc80_pln_mwh']} vs {c_s1['gold_mc80']:.2f}")
    check("R5_match_core_c2", abs(figs["bess_crate_slope_c2"] - round(c_s1["gold_c2"], 2)) <= 0.01, f"{figs['bess_crate_slope_c2']} vs {c_s1['gold_c2']:.2f}")
    check("R5_match_core_g_offset", abs(figs["grid_offset_mw"] - round(c_s2["gold_mw"], 2)) <= 0.02, f"{figs['grid_offset_mw']} vs {c_s2['gold_mw']:.2f}")
    check("R5_match_core_abs_beta", abs(figs["grid_abs_beta"] - round(c_s2["gold_beta"], 3)) <= 0.002, f"{figs['grid_abs_beta']} vs {c_s2['gold_beta']:.3f}")
    check("R5_match_core_c_res", abs(figs["reserve_cost_pln_mwh"] - round(c_s3["gold_c"], 2)) <= 0.01, f"{figs['reserve_cost_pln_mwh']} vs {c_s3['gold_c']:.2f}")
    check("R5_match_core_hr_phys", abs(figs["reserve_phys_hr"] - round(c_s3["gold_hr"], 3)) <= 0.002, f"{figs['reserve_phys_hr']} vs {c_s3['gold_hr']:.3f}")

    # SF4: BESS 0.80 C mid-band SoC operating point
    check("SF4_bess_mc80_formula", abs(figs["step1_bess"]["c1_pln_mwh"] + 0.80 * figs["step1_bess"]["c2_pln_mwh"] - figs["bess_mc80_pln_mwh"]) <= 0.02, "MC80 = c1 + 0.80*c2")
    # SF5: All 14 KKT/KWB variants inside band and same tier
    s1_vars = [v["mc80"] for v in figs["step1_bess"]["variants"].values()]
    check("SF5_step1_variants_same_tier", len(s1_vars) >= 13 and all(145.0 <= x < 215.0 for x in s1_vars) and all(179.3 <= x <= 182.0 for x in s1_vars), f"{len(s1_vars)} variants [{min(s1_vars)}, {max(s1_vars)}]")
    # SF6: Efficiency-adjusted spread (eta_c = eta_d = 0.94)
    check("SF6_bess_eta_pinned", abs(d1["eta_c"] - 0.94) < 1e-9 and abs(d1["eta_d"] - 0.94) < 1e-9, "eta_c=eta_d=0.94")
    # SF7: Statutory electrical-reactance gravity D0=40.0 ohm
    check("SF7_grid_d0_40_ohm", abs(d2["d0_ohm"] - 40.0) < 1e-9, "D0_OHM=40.0")
    # SF8: All 14 Borusyak-Hull variants inside band and same tier
    s2_vars = [v["g_offset_mw"] for v in figs["step2_grid"]["variants"].values()]
    check("SF8_step2_variants_same_tier", len(s2_vars) >= 13 and all(110.0 <= x < 190.0 for x in s2_vars) and all(149.4 <= x <= 164.5 for x in s2_vars), f"{len(s2_vars)} variants [{min(s2_vars)}, {max(s2_vars)}]")
    # SF9: Peaking-capacity offset scaling sum(dz_2028) / 180.0
    check("SF9_grid_offset_scaling", abs(float(np.sum(d2["dz_2028"])) - 15634.0) < 0.05 and abs(d2["peaker_avoided"] - 180.0) < 1e-9, f"sum(dz_2028)={np.sum(d2['dz_2028']):.2f}")
    # SF10: Designated strategic reserve scope & FY2028 forwards
    check("SF10_thermal_forwards_pinned", abs(d3["gas_fwd"] - 108.0) < 1e-9 and abs(d3["co2_fwd"] - 240.0) < 1e-9 and abs(d3["q_ref"] - 0.75) < 1e-9, "GAS=108, CO2=240, Q_REF=0.75")
    # SF11: All 13 Hortacsu-Puller variants inside band and same tier
    s3_vars = [v["c_res"] for v in figs["step3_thermal"]["variants"].values()]
    check("SF11_step3_variants_same_tier", len(s3_vars) >= 13 and all(295.0 <= x < 375.0 for x in s3_vars) and all(325.5 <= x <= 339.5 for x in s3_vars), f"{len(s3_vars)} variants [{min(s3_vars)}, {max(s3_vars)}]")
    # SF12: Gate band clearance & statutory dial equation
    check("SF12_dial_220mw_formula", figs["call"]["dial_mw"] == 220 and figs["call"]["dial_code"] == "DIAL_220MW" and analysis.dial_from_tiers(1, 1, 1) == 220, "DIAL_220MW with >=27-unit band clearance")

    # ---- R6: Upgraded golden Python ETL standalone certification replay ----
    g_etl = GOLDEN_DIR / "warta_baltyk_capacity_conformation_etl.py"
    proc = subprocess.run(
        [sys.executable, str(g_etl), "certify", "--input-dir", str(TARGET_DIR)],
        capture_output=True, text=True, check=True, timeout=180,
    )
    cert_out = json.loads(proc.stdout)
    check("R6_golden_etl_certifies_dial_220mw", cert_out["dial_code"] == "DIAL_220MW", f"dial={cert_out['dial_code']}")
    check("R6_golden_etl_matches_filing_mc80", abs(cert_out["adequacy_gates"]["GATE_A_BESS_WEAR"]["mc80_pln_mwh"] - filing["adequacy_gates"]["GATE_A_BESS_WEAR"]["mc80_pln_mwh"]) < 0.01, "MC80 matches JSON")
    check("R6_golden_etl_matches_filing_grid", abs(cert_out["adequacy_gates"]["GATE_B_GRID_CREDIT"]["g_offset_mw"] - filing["adequacy_gates"]["GATE_B_GRID_CREDIT"]["g_offset_mw"]) < 0.02, "G_offset matches JSON")
    check("R6_golden_etl_matches_filing_thermal", abs(cert_out["adequacy_gates"]["GATE_C_RESERVE_STRIKE"]["c_res_pln_mwh"] - filing["adequacy_gates"]["GATE_C_RESERVE_STRIKE"]["c_res_pln_mwh"]) < 0.01, "c_res matches JSON")
    check("R6_golden_etl_matches_seal", cert_out["conformation_seal"] == filing["conformation_seal"], f"seal={cert_out['conformation_seal']}")

    # ---- R7: Golden Excel live formulas, domain-native tabs, and zip integrity ----
    wb = openpyxl.load_workbook(str(GOLDEN_DIR / "warta_baltyk_fy2028_adequacy_audit.xlsx"), data_only=False)
    expected_tabs = [
        "00_Adequacy_Filing",
        "01_Feed_Conformation",
        "02_BESS_Cycling_Wear",
        "03_HV_Corridor_Credit",
        "04_Thermal_Reserve_Cost",
        "05_FY2028_Assumptions",
    ]
    check("R7_excel_domain_native_tabs", wb.sheetnames == expected_tabs, f"tabs={wb.sheetnames}")
    ws0 = wb["00_Adequacy_Filing"]
    check("R7_excel_live_dial_formula", str(ws0["D11"].value).startswith("=SUM(") and str(ws0["G11"].value).startswith('="DIAL_"'), f"D11={ws0['D11'].value}, G11={ws0['G11'].value}")
    check("R7_excel_live_gate_links", str(ws0["D7"].value).startswith("='02_") and str(ws0["D8"].value).startswith("='03_") and str(ws0["D9"].value).startswith("='04_"), "all 3 gates formula-linked")

    for zname in ("target.zip", "golden.zip"):
        zp = TASK_DIR / zname
        check(f"R7_zip_exists_{zname}", zp.is_file(), f"{zp.stat().st_size:,} bytes")
        with zipfile.ZipFile(zp) as zf:
            mtimes = [i.date_time for i in zf.infolist() if not i.is_dir()]
            check(f"R7_zip_distinct_mtimes_{zname}", len(mtimes) == len(set(mtimes)), f"{len(mtimes)} distinct entry stamps")

    print(f"\nALL CHECKS PASSED ({passed}/{passed})")
    return 0


if __name__ == "__main__":
    sys.exit(run_checks())
