#!/usr/bin/env python3
"""checks.py: Stage 3 mechanical, semantic-fork, blind-read, bar-block, and realism gate for task22 Arch 19."""
from __future__ import annotations

import csv
import datetime as dt
import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np
import openpyxl
from pptx import Presentation

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent
TARGET_DIR = TASK_DIR / "target"
GOLDEN_DIR = TASK_DIR / "golden"

sys.path.insert(0, str(GEN_DIR))
import analysis  # noqa: E402
import core  # noqa: E402

PASSED = 0


def check(cond: bool, label: str, detail: str = "") -> None:
    global PASSED
    if not cond:
        raise AssertionError(f"CHECK FAIL [{label}]: {detail}")
    PASSED += 1


def extract_pdf_text(pdf_path: Path) -> str:
    res = subprocess.run(
        ["pdftotext", str(pdf_path), "-"],
        check=True,
        capture_output=True,
        text=True,
    )
    return res.stdout


def pdf_page_count(pdf_path: Path) -> int:
    res = subprocess.run(
        ["pdfinfo", str(pdf_path)],
        check=True,
        capture_output=True,
        text=True,
    )
    for line in res.stdout.splitlines():
        if line.startswith("Pages:"):
            return int(line.split(":", 1)[1].strip())
    raise RuntimeError(f"Could not parse Pages from pdfinfo on {pdf_path}")


def run_checks() -> int:
    global PASSED
    PASSED = 0

    figs = json.loads((GEN_DIR / "figures.json").read_text(encoding="utf-8"))
    eff = json.loads((GEN_DIR / "effort.json").read_text(encoding="utf-8"))
    prompt_txt = (TASK_DIR / "prompt.txt").read_text(encoding="utf-8")
    sub_txt = (TASK_DIR / "submission.md").read_text(encoding="utf-8")
    note_txt = (TASK_DIR / "DESIGN_NOTE.md").read_text(encoding="utf-8")

    # ------------------------------------------------------------------
    # Input Gates (IG1..IG6)
    # ------------------------------------------------------------------
    expected_files = {
        "wcgl_amp_fy2029_capital_standard.pdf",
        "scada_cutover_notice_fy2024.txt",
        "wcgl_network_assets.sqlite",
        "feeder_monthly_transfer_outages_2021_2026.csv",
        "feeder_control_switching_log_2021_2026.csv",
        "substation_bay_thermal_trips_2019_2026.csv",
        "bay_load_settlement_revisions.jsonl",
        "regional_restoration_tickets_2022_2026.csv",
        "niwa_canterbury_otago_weather_2019_2026.tsv",
        "subtransmission_circuit_register.xml",
        "wcgl_fy2029_workstream_parameters.xlsx",
        "transpower_gxp_spot_prices_2024_2026.json",
        "nz_south_island_hydro_storage_2020_2026.xlsx",
    }
    actual_files = {p.name for p in TARGET_DIR.iterdir() if p.is_file()}
    check(actual_files == expected_files, "IG1_exact_13_files", f"got {sorted(actual_files)}")
    exts = {p.suffix.lower() for p in TARGET_DIR.iterdir() if p.is_file()}
    check(len(exts) >= 8, "IG2_format_breadth", f"extensions={sorted(exts)}")
    for fn in expected_files:
        check((TARGET_DIR / fn).stat().st_size > 500, f"IG3_nonempty_{fn}", "file too small")
        low = fn.lower()
        check(
            not any(bad in low for bad in ("readme", "manifest", "dictionary", "metadata", "helper")),
            f"IG4_no_meta_file_{fn}",
            fn,
        )

    with open(TARGET_DIR / "substation_bay_thermal_trips_2019_2026.csv", encoding="utf-8") as fh:
        n_s2_csv = sum(1 for _ in fh) - 1
    with open(TARGET_DIR / "regional_restoration_tickets_2022_2026.csv", encoding="utf-8") as fh:
        n_s3_csv = sum(1 for _ in fh) - 1
    with open(TARGET_DIR / "feeder_monthly_transfer_outages_2021_2026.csv", encoding="utf-8") as fh:
        n_s1_csv = sum(1 for _ in fh) - 1
    check(n_s2_csv == 42000 and n_s2_csv > 20000, "IG5_large_csv_1", f"rows={n_s2_csv}")
    check(n_s3_csv == 30800 and n_s3_csv > 20000, "IG5_large_csv_2", f"rows={n_s3_csv}")
    check(n_s1_csv == 14400, "IG5_feeder_csv", f"rows={n_s1_csv}")

    tzip = TASK_DIR / "target.zip"
    gzip = TASK_DIR / "golden.zip"
    check(tzip.exists() and tzip.stat().st_size > 100000, "IG6_target_zip", "missing/small target.zip")
    check(gzip.exists() and gzip.stat().st_size > 10000, "IG6_golden_zip", "missing/small golden.zip")
    with zipfile.ZipFile(tzip) as zf:
        z_names = {Path(i.filename).name for i in zf.infolist() if not i.is_dir()}
        check(z_names == expected_files, "IG6_target_zip_members", f"got {sorted(z_names)}")
        z_times = [i.date_time for i in zf.infolist() if not i.is_dir()]
        check(len(set(z_times)) == len(z_times), "IG6_distinct_zip_mtimes", f"unique={len(set(z_times))}")
        for info in zf.infolist():
            if info.is_dir():
                continue
            dt_mod = dt.datetime(*info.date_time)
            check(dt_mod <= dt.datetime(2026, 6, 30, 23, 59, 59), "IG6_mtime_asof", f"{info.filename}: {dt_mod}")

    expected_goldens = {
        "wcgl_fy2029_reliability_allocation.json",
        "wcgl_fy2029_capital_allocation_model.xlsx",
        "wcgl_fy2029_board_capital_briefing.pptx",
    }
    with zipfile.ZipFile(gzip) as zf:
        g_names = {Path(i.filename).name for i in zf.infolist() if not i.is_dir()}
        check(g_names == expected_goldens, "IG6_golden_zip_members", f"got {sorted(g_names)}")

    # ------------------------------------------------------------------
    # PDF and TXT positive controls + Econometrician Blind-Read Gate
    # ------------------------------------------------------------------
    pdf_path = TARGET_DIR / "wcgl_amp_fy2029_capital_standard.pdf"
    txt_path = TARGET_DIR / "scada_cutover_notice_fy2024.txt"
    check(pdf_page_count(pdf_path) == 1, "PDF_single_page", f"pages={pdf_page_count(pdf_path)}")
    pdf_text = extract_pdf_text(pdf_path)
    txt_text = txt_path.read_text(encoding="utf-8")

    for tok in (
        "WCGL-AMP-2028-04",
        "32.0",
        "8.0",
        "1.20",
        "1.25",
        "2.25",
        "24,000",
        "0.172",
        "0.164",
        "29,800",
        "28,400",
        "PLANNED_MAINTENANCE",
        "FY2028/29",
    ):
        check(tok in pdf_text, f"PDF_positive_control_{tok}", f"missing {tok}")

    for tok in ("CanterGrid", "GridCore-NZ", "1 April 2024", "kWh", "MWh", "seconds", "minutes", "revision_no", "CG2-B"):
        check(tok in txt_text, f"TXT_positive_control_{tok}", f"missing {tok}")

    banned_blind_read = [
        "simultaneous",
        "reverse causality",
        "sectionalizer",
        "shed load",
        "leptokurt",
        "kurtosis",
        "cumulant",
        "fastica",
        "student-t",
        "heckman",
        "wooldridge",
        "initial condition",
        "initial-condition",
        "spurious",
        "state dependence",
        "nickell",
        "incidental parameter",
        "honore",
        "kyriazidou",
        "rabe-hesketh",
        "skrondal",
        "mundlak",
        "gauss-hermite",
        "collider",
        "confounder",
        "confounding",
        "post_isolation_backlog_idx",
        "robins",
        "g-formula",
        "g-computation",
        "g-estimation",
        "snmm",
        "iptw",
        "aipw",
        "tmle",
        "iterated conditional",
        "unconditional",
        "conditional",
        "1.818",
        "1.627",
        "1.757",
        "49.37",
        "41.52",
        "41.71",
        "39.65",
        "36.72",
        "35.70",
    ]
    param_wb = openpyxl.load_workbook(TARGET_DIR / "wcgl_fy2029_workstream_parameters.xlsx", data_only=True)
    param_cells = []
    for pws in param_wb.worksheets:
        for prow in pws.iter_rows(values_only=True):
            for pval in prow:
                if isinstance(pval, str):
                    param_cells.append(pval)
    param_text = "\n".join(param_cells)
    combined_gov = (pdf_text + "\n" + txt_text + "\n" + prompt_txt + "\n" + param_text).lower()
    for term in banned_blind_read:
        check(term not in combined_gov, f"BLIND_READ_clean_{term}", f"found banned token '{term}'")

    # ------------------------------------------------------------------
    # Semantic Fork Assertions (SF1..SF10 exact whole-token set)
    # ------------------------------------------------------------------
    # SF1: NZ financial year boundary (1 April to 31 March) in PDF and archives
    check("1 April" in pdf_text and "31 March" in pdf_text, "SF1_nz_fy_boundary_pdf", "missing April-March FY")
    with open(TARGET_DIR / "feeder_monthly_transfer_outages_2021_2026.csv", encoding="utf-8") as fh:
        f_rows = list(csv.DictReader(fh))
    f_months = sorted({r["fy_month"] for r in f_rows})
    check(f_months[0] == "2021-04" and f_months[-1] == "2026-03" and len(f_months) == 60, "SF1_s1_fy_months", f"{f_months[0]}..{f_months[-1]}")

    # SF2: 2024-04-01 SCADA unit cutover (kWh->MWh, kW->MW, seconds->minutes)
    pre_units = {r["energy_unit"] for r in f_rows if r["fy_month"] < "2024-04"}
    post_units = {r["energy_unit"] for r in f_rows if r["fy_month"] >= "2024-04"}
    check(pre_units == {"kWh"} and post_units == {"MWh"}, "SF2_feeder_unit_cutover", f"{pre_units} vs {post_units}")
    with open(TARGET_DIR / "regional_restoration_tickets_2022_2026.csv", encoding="utf-8") as fh:
        t_rows = list(csv.DictReader(fh))
    t_pre_u = {r["duration_unit"] for r in t_rows if r["event_date"] < "2024-04-01"}
    t_post_u = {r["duration_unit"] for r in t_rows if r["event_date"] >= "2024-04-01"}
    check(t_pre_u == {"seconds"} and t_post_u == {"minutes"}, "SF2_ticket_unit_cutover", f"{t_pre_u} vs {t_post_u}")

    # SF3: NDJSON annual peak bay-load revisions deduplicated strictly by max revision_no
    rev_lines = (TARGET_DIR / "bay_load_settlement_revisions.jsonl").read_text(encoding="utf-8").splitlines()
    check(len(rev_lines) > 55000, "SF3_ndjson_has_superseded_revs", f"lines={len(rev_lines)}")
    rev_pairs = {}
    max_load_by_bay = {}
    for line in rev_lines:
        rec = json.loads(line)
        key = (rec["bay_code"], rec["fy_year"])
        rev_pairs.setdefault(key, set()).add(int(rec["revision_no"]))
        lv = float(rec["annual_peak_load"]) / (1000.0 if rec["load_unit"] == "kW" else 1.0)
        max_load_by_bay[rec["bay_code"]] = max(max_load_by_bay.get(rec["bay_code"], 0.0), lv)
    check(len(rev_pairs) == 42000, "SF3_settled_panel_count", f"unique={len(rev_pairs)}")
    n_multi = sum(1 for v in rev_pairs.values() if max(v) >= 2)
    check(n_multi > 15000, "SF3_superseded_count", f"multi={n_multi}")

    # SF4: Planned-maintenance restoration tickets excluded (2,800 excluded, 28,000 active)
    n_unpl = sum(1 for r in t_rows if r["event_category"] == "UNPLANNED_CONTINGENCY")
    n_plan = sum(1 for r in t_rows if r["event_category"] == "PLANNED_MAINTENANCE")
    check(n_unpl == 28000 and n_plan == 2800, "SF4_planned_maintenance_split", f"unpl={n_unpl}, plan={n_plan}")

    # SF5: Step 1 16-variant non-Gaussian simultaneous family agrees on BASE 8.0M
    s1_vars = figs["step_details"]["step1"]["variants"]
    check(len(s1_vars) == 16, "SF5_step1_16_variants", f"len={len(s1_vars)}")
    check(all(1.25 <= v["bcr"] < 2.25 for v in s1_vars), "SF5_step1_all_base", "variant crossed tier")

    # SF6: Step 1 positive causal root beta > 0 vs negative shedding root delta < 0
    check(
        figs["step_details"]["step1"]["beta_plains"] > 0.10
        and figs["step_details"]["step1"]["beta_coastal"] > 0.10
        and figs["step_details"]["step1"]["delta_plains"] < -1.0
        and figs["step_details"]["step1"]["delta_coastal"] < -1.0,
        "SF6_step1_root_signs",
        "sign mismatch",
    )

    # SF7: Step 2 16-variant Heckman/Wooldridge/RHS/Mixture/Heckman-Singer family agrees on BASE 8.0M
    s2_vars = figs["step_details"]["step2"]["variants"]
    check(len(s2_vars) == 16, "SF7_step2_16_variants", f"len={len(s2_vars)}")
    check(all(1.25 <= v["bcr"] < 2.25 for v in s2_vars), "SF7_step2_all_base", "variant crossed tier")

    # SF8: Step 2 1-year direct posterior vs marginal steady-state identity vs FY2025/26 final year parity
    hj_post, hj_marg, hj_last = s2_vars[0], s2_vars[2], s2_vars[3]
    check(
        abs(hj_post["bcr"] - hj_marg["bcr"]) < 0.03 and abs(hj_post["bcr"] - hj_last["bcr"]) < 0.05,
        "SF8_step2_stationary_parity",
        f"post={hj_post['bcr']}, marg={hj_marg['bcr']}, last={hj_last['bcr']}",
    )

    # SF9: Step 3 19-variant Robins longitudinal G-method family agrees on BASE 8.0M
    s3_vars = figs["step_details"]["step3"]["variants"]
    check(len(s3_vars) == 19, "SF9_step3_19_variants", f"len={len(s3_vars)}")
    check(all(1.25 <= v["bcr"] < 2.25 for v in s3_vars), "SF9_step3_all_base", "variant crossed tier")

    # SF10: Descending marginal BCR integer NZD 8.0M tranche cap rule (3 x 8.0M = 24.0M committed, 8.0M reserve)
    alloc = figs["allocation"]
    check(
        alloc["W1_Feeder_NZDM"] == 8.0
        and alloc["W2_Substation_NZDM"] == 8.0
        and alloc["W3_Automation_NZDM"] == 8.0
        and alloc["Contingency_Reserve_NZDM"] == 8.0
        and alloc["Total_Committed_NZDM"] == 24.0
        and alloc["Budget_Cap_NZDM"] == 32.0,
        "SF10_budget_tranche_allocation",
        str(alloc),
    )

    # SF11: Operational 11 kV control-room switching log pins reverse load curtailment & kills backdoors
    with open(TARGET_DIR / "feeder_control_switching_log_2021_2026.csv", encoding="utf-8") as fh:
        sw_rows = list(csv.DictReader(fh))
    check(len(sw_rows) > 10000, "SF11_switching_log_row_count", f"rows={len(sw_rows)}")
    sw_pre_u = {r["load_unit"] for r in sw_rows if r["fy_month"] < "2024-04"}
    sw_post_u = {r["load_unit"] for r in sw_rows if r["fy_month"] >= "2024-04"}
    check(sw_pre_u == {"kW"} and sw_post_u == {"MW"}, "SF11_switching_unit_cutover", f"{sw_pre_u} vs {sw_post_u}")
    for r in sw_rows:
        check(r["event_timestamp_utc"][:7] == r["fy_month"], "SF11_ts_matches_month", r["switch_event_id"])
        check(r["event_timestamp_utc"][:10] <= "2026-06-30", "SF11_ts_le_asof", r["event_timestamp_utc"])
        pre_v = float(r["pre_switch_transfer_load"])
        post_v = float(r["post_switch_transfer_load"])
        check(pre_v > 0.0 and post_v > 0.0, "SF11_positive_loads", r["switch_event_id"])
        if r["switching_action"] == "UNPLANNED_OUTAGE_LOAD_CURTAILMENT":
            check(post_v < pre_v, "SF11_unplanned_strictly_curtailed", r["switch_event_id"])
    sd1_sw = figs["step_details"]["step1"]
    sw_cf = figs["conformation"]["step1_switching_log"]
    check(sw_cf["feeders_covered"] == 240 and sw_cf["months_covered"] == 60, "SF11_full_panel_coverage", str(sw_cf))
    check(
        sd1_sw["sw_mean_drop_plains_mw"] < -2.5
        and sd1_sw["sw_mean_drop_coastal_mw"] < -2.5
        and sd1_sw["sw_t_drop_plains"] < -100.0
        and sd1_sw["sw_t_drop_coastal"] < -100.0
        and sd1_sw["sw_pct_neg_plains"] == 100.0
        and sd1_sw["sw_pct_neg_coastal"] == 100.0,
        "SF11_event_curtailment_signal",
        str(sd1_sw["sw_mean_drop_plains_mw"]),
    )
    check(
        abs(sd1_sw["sw_planned_mean_plains_mw"]) < 0.25 and abs(sd1_sw["sw_planned_mean_coastal_mw"]) < 0.25,
        "SF11_planned_zero_shift",
        f"{sd1_sw['sw_planned_mean_plains_mw']}, {sd1_sw['sw_planned_mean_coastal_mw']}",
    )
    check(
        sd1_sw["sw_corr_y_count_plains"] > 0.25
        and sd1_sw["sw_corr_y_count_coastal"] > 0.25
        and sd1_sw["sw_t_y_count_plains"] > 20.0
        and sd1_sw["sw_t_y_count_coastal"] > 20.0,
        "SF11_monthly_panel_linkage",
        f"{sd1_sw['sw_corr_y_count_plains']}, {sd1_sw['sw_corr_y_count_coastal']}",
    )
    check(sd1_sw["cubic_bcr"] < 1.25, "SF11_cubic_exog_defer", f"cubic_bcr={sd1_sw['cubic_bcr']}")
    # Backdoors must all fail strictly outside W1 valid bands
    b1p = figs["bands"]["W1_Plains_Avoided_MWh"]
    b1c = figs["bands"]["W1_Coastal_Avoided_MWh"]
    for label, vp, vc in [
        ("ctrl", sd1_sw["sw_backdoor_ctrl_plains_mwh"], sd1_sw["sw_backdoor_ctrl_coastal_mwh"]),
        ("iv", sd1_sw["sw_backdoor_iv_plains_mwh"], sd1_sw["sw_backdoor_iv_coastal_mwh"]),
        ("add4h", sd1_sw["sw_backdoor_add4h_plains_mwh"], sd1_sw["sw_backdoor_add4h_coastal_mwh"]),
        ("zero_shed", sd1_sw["sw_backdoor_zero_shed_plains_mwh"], sd1_sw["sw_backdoor_zero_shed_coastal_mwh"]),
    ]:
        check(
            not (b1p[0] <= vp <= b1p[1]) and not (b1c[0] <= vc <= b1c[1]),
            f"SF11_backdoor_blocked_{label}",
            f"vp={vp} vs {b1p}, vc={vc} vs {b1c}",
        )
    check(
        sd1_sw["sw_backdoor_rev_iv_delta_plains"] > 0.0 and sd1_sw["sw_backdoor_rev_iv_delta_coastal"] > 0.0,
        "SF11_rev_iv_wrong_sign",
        f"{sd1_sw['sw_backdoor_rev_iv_delta_plains']}, {sd1_sw['sw_backdoor_rev_iv_delta_coastal']}",
    )

    # ------------------------------------------------------------------
    # Bar Block (R1..R7)
    # ------------------------------------------------------------------
    # R1: Zero drift vs core.py seed 22191
    _, core_diag = core.build_spec(core.DEFAULT_SEED)
    check(abs(figs["graded_exact"]["W1_Plains_Avoided_MWh"] - core_diag["s1"]["plains"]["golden_mwh"]) < 1e-3, "R1_s1_plains_drift", "drift")
    check(abs(figs["graded_exact"]["W1_Coastal_Avoided_MWh"] - core_diag["s1"]["coastal"]["golden_mwh"]) < 1e-3, "R1_s1_coastal_drift", "drift")
    check(abs(figs["graded_exact"]["W2_Industrial_Avoided_MWh"] - core_diag["s2"]["ind"]["golden_mwh"]) < 1e-3, "R1_s2_ind_drift", "drift")
    check(abs(figs["graded_exact"]["W2_Suburban_Avoided_MWh"] - core_diag["s2"]["sub"]["golden_mwh"]) < 1e-3, "R1_s2_sub_drift", "drift")
    check(abs(figs["graded_exact"]["W3_Plains_Saved_Min"] - core_diag["s3"]["plains"]["golden_saved_min"]) < 1e-3, "R1_s3_plains_drift", "drift")
    check(abs(figs["graded_exact"]["W3_Foothills_Saved_Min"] - core_diag["s3"]["foothills"]["golden_saved_min"]) < 1e-3, "R1_s3_foothills_drift", "drift")

    # R2: SQLite + XML referential integrity + physical realism (rated_mva > max peak load, ST66 == 66 kV, chronological timestamps)
    conn = sqlite3.connect(TARGET_DIR / "wcgl_network_assets.sqlite")
    n_fdr = conn.execute("SELECT COUNT(*) FROM feeders").fetchone()[0]
    n_bay = conn.execute("SELECT COUNT(*) FROM transformer_bays").fetchone()[0]
    n_zn = conn.execute("SELECT COUNT(*) FROM zones").fetchone()[0]
    bay_ratings = conn.execute("SELECT bay_id, legacy_bay_id, rated_mva FROM transformer_bays").fetchall()
    conn.close()
    check(n_fdr == 240 and n_bay == 6000 and n_zn == 2, "R2_sqlite_counts", f"fdr={n_fdr}, bay={n_bay}, zn={n_zn}")
    for bid, lid, mva in bay_ratings:
        mx = max(max_load_by_bay.get(bid, 0.0), max_load_by_bay.get(lid, 0.0))
        check(mva > mx, "R2_rated_mva_gt_peak_load", f"{bid}: rated={mva} <= peak={mx}")

    xml_root = ET.parse(TARGET_DIR / "subtransmission_circuit_register.xml").getroot()
    xml_ckts = xml_root.findall(".//Circuit")
    check(len(xml_ckts) == 160, "R2_xml_160_circuits", f"count={len(xml_ckts)}")
    for el in xml_ckts:
        cid = el.findtext("circuit_id")
        vkv = int(el.findtext("voltage_kv"))
        if cid.startswith("ST66."):
            check(vkv == 66, "R2_st66_voltage_66", f"{cid}: {vkv}")

    # Strict chronological order 0 < stage1_isolation_min < backlog_reading_min < stage2_backfeed_min < y_min
    for r in t_rows:
        t1 = float(r["stage1_isolation_min"])
        tl = float(r["backlog_reading_min"])
        t2 = float(r["stage2_backfeed_min"])
        ym = float(r["restoration_duration"]) / (60.0 if r["duration_unit"] == "seconds" else 1.0)
        check(0.0 < t1 < tl < t2 < ym, "R2_chronological_timestamps", f"{r['ticket_id']}: {t1},{tl},{t2},{ym}")

    # R3: 0 / 4,864 Cartesian flips
    check(figs["meta"]["cart_flips"] == 0 and figs["meta"]["n_cartesian"] == 4864, "R3_cartesian_zero_flips", str(figs["meta"]["cart_flips"]))

    # R4: Every textbook shortcut crosses threshold and flips call
    sd1, sd2, sd3 = figs["step_details"]["step1"], figs["step_details"]["step2"], figs["step_details"]["step3"]
    check(sd1["twfe_bcr"] < 1.25 and sd1["het_bcr"] < 1.25 and sd1["fd_bcr"] < 1.25 and sd1["pols_bcr"] < 1.25, "R4_s1_shortcuts_defer", "s1 shortcut failed")
    check(sd2["nre_bcr"] >= 2.25 and sd2["pool_bcr"] >= 2.25 and sd2["ab_bcr"] >= 2.25 and sd2["onefact_bcr"] >= 2.25, "R4_s2_shortcuts_full", "s2 upper shortcut failed")
    check(sd2["twfe_bcr"] < 1.25 and sd2["buc_bcr"] < 1.25, "R4_s2_shortcuts_defer", "s2 lower shortcut failed")
    check(sd3["ols_L2_bcr"] < 1.25 and sd3["ols_qL2_bcr"] < 1.25 and sd3["qr50_L2_bcr"] < 1.25, "R4_s3_shortcuts_defer", "s3 lower shortcut failed")
    check(sd3["ols_noL2_bcr"] >= 2.25 and sd3["ipw_1stage_bcr"] >= 2.25 and sd3["raw_bcr"] >= 2.25 and sd3["onefact_bcr"] >= 2.25, "R4_s3_shortcuts_full", "s3 upper shortcut failed")

    # R5: Composite structural falsification ratio >= 25x
    fal_g = figs["meta"]["fal_gold"]
    fal_r = figs["meta"]["fal_rig"]
    check(fal_g < 0.35 and fal_r > 6.0 and (fal_r / max(fal_g, 1e-6)) >= 25.0, "R5_falsification_separation", f"gold={fal_g}, rig={fal_r}")

    # R6: Strict independence in effort.json factorial
    fac = eff["factorial"]
    stumps = [j for j in fac["judgments"] if j["kind"] == "stump"]
    check(len(stumps) == 3, "R6_three_hard_stumps", f"len={len(stumps)}")
    for j in stumps:
        check(j["dropped"]["answer"] != fac["golden_answer"], f"R6_necessary_{j['id']}", "did not flip")
        check(j["alone"]["answer"] != fac["golden_answer"], f"R6_not_sufficient_{j['id']}", "flipped alone")

    # R7: Distractor deletion invariance
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        for p in TARGET_DIR.iterdir():
            if p.name in ("transpower_gxp_spot_prices_2024_2026.json", "nz_south_island_hydro_storage_2020_2026.xlsx"):
                continue
            shutil.copy2(p, tdir / p.name)
        _, _, _, s1_t, s2_t, s3_t, _ = analysis.conform_pack(tdir)
        check(s1_t["plains"]["Y"].shape == (120, 60) and s1_t["coastal"]["Y"].shape == (120, 60), "R7_s1_no_distractors", "shape")
        check(s2_t["ind"]["Y"].shape == (3000, 7) and s2_t["sub"]["Y"].shape == (3000, 7), "R7_s2_no_distractors", "shape")
        check(len(s3_t["plains"]["Y"]) == 14000 and len(s3_t["foothills"]["Y"]) == 14000, "R7_s3_no_distractors", "shape")
        check(float(np.min(s1_t["plains"]["Y"])) > 0.5 and float(np.min(s2_t["ind"]["X"])) > 5.0 and float(np.min(s3_t["plains"]["Y"])) > 30.0, "R7_positivity", "non-positive value")

    # ------------------------------------------------------------------
    # Realism sweep + Golden parity + Zero em/en dashes
    # ------------------------------------------------------------------
    for name, text in [
        ("prompt.txt", prompt_txt),
        ("submission.md", sub_txt),
        ("DESIGN_NOTE.md", note_txt),
        ("standard.pdf", pdf_text),
        ("cutover.txt", txt_text),
    ]:
        check("\u2014" not in text and "\u2013" not in text, f"NO_DASHES_{name}", f"found em/en dash in {name}")

    g_json_txt = (GOLDEN_DIR / "wcgl_fy2029_reliability_allocation.json").read_text(encoding="utf-8")
    check("\u2014" not in g_json_txt and "\u2013" not in g_json_txt, "NO_DASHES_golden_json", "dash in json")
    g_json = json.loads(g_json_txt)
    check(g_json["recommendation"]["total_committed_nzdm"] == 24.0, "GOLDEN_JSON_committed", "mismatch")
    check(g_json["recommendation"]["contingency_reserve_nzdm"] == 8.0, "GOLDEN_JSON_reserve", "mismatch")
    check(g_json["recommendation"]["total_budget_cap_nzdm"] == 32.0, "GOLDEN_JSON_cap", "mismatch")

    wb = openpyxl.load_workbook(GOLDEN_DIR / "wcgl_fy2029_capital_allocation_model.xlsx", data_only=False)
    check(wb.active.title == "Executive Summary", "GOLDEN_XLSX_active_tab", wb.active.title)
    check(len(wb.sheetnames) == 6, "GOLDEN_XLSX_6_tabs", str(wb.sheetnames))
    formula_count = 0
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            for val in row:
                if isinstance(val, str):
                    check("\u2014" not in val and "\u2013" not in val, f"NO_DASHES_xlsx_{ws.title}", val[:60])
                    if val.startswith("="):
                        formula_count += 1
    check(formula_count >= 50, "GOLDEN_XLSX_live_formulas", f"formulas={formula_count}")

    prs = Presentation(str(GOLDEN_DIR / "wcgl_fy2029_board_capital_briefing.pptx"))
    check(len(prs.slides) == 6, "GOLDEN_PPTX_6_slides", f"slides={len(prs.slides)}")
    s1_text = []
    for idx, sl in enumerate(prs.slides, 1):
        for sh in sl.shapes:
            if sh.has_text_frame:
                t = sh.text_frame.text
                check("\u2014" not in t and "\u2013" not in t, f"NO_DASHES_pptx_s{idx}", t[:60])
                if idx == 1:
                    s1_text.append(t)
            if sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        t = cell.text
                        check("\u2014" not in t and "\u2013" not in t, f"NO_DASHES_pptx_tbl_s{idx}", t[:60])
                        if idx == 1:
                            s1_text.append(t)
    s1_joined = " ".join(s1_text)
    check("24.0" in s1_joined and "8.0" in s1_joined, "GOLDEN_PPTX_slide1_opens_on_split", "missing 24.0/8.0 on Slide 1")

    max_tdate = max(r["event_date"] for r in t_rows)
    check(max_tdate <= "2026-06-30", "REALISM_max_ticket_date", max_tdate)

    print(f"checks.py PASS (Arch 19: {PASSED} assertions passed, 0 failed)")
    return 0


if __name__ == "__main__":
    sys.exit(run_checks())
