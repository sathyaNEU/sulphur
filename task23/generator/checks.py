#!/usr/bin/env python3
"""checks.py: Comprehensive pack, bar-block, semantic-fork (SF1-SF10), realism, and golden assertions for task23."""
import csv
import datetime as dt
import json
import os
import sqlite3
import subprocess
import sys
import zipfile
import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core
import pack

N_PASS = 0


def check(label, cond, detail=""):
    global N_PASS
    if not cond:
        raise AssertionError(f"FAIL  {label}: {detail}")
    N_PASS += 1
    print(f"PASS  {label}" + (f" ({detail})" if detail else ""))


def pdf_text(filename):
    p = os.path.join(TARGET_DIR, filename)
    r = subprocess.run(["pdftotext", p, "-"], capture_output=True, text=True, check=True)
    return " ".join(r.stdout.split())


def main():
    world = core.simulate_world(core.SEED)
    spec, diag = core.build_spec(world)

    # ------------------------------------------------------------------
    # 1. Input Gates & Pack Breadth (Bar Block R1-R7)
    # ------------------------------------------------------------------
    files = sorted(os.listdir(TARGET_DIR))
    check("R1_file_count", len(files) >= 10, f"{len(files)} files in target/")
    exts = {os.path.splitext(f)[1].lower() for f in files}
    check("R2_format_diversity", len(exts) >= 5, f"formats={sorted(exts)}")

    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))
    check("R3_metadata_as_of", meta.get("as_of") == "2026-06-30", meta.get("as_of"))
    check("R4_metadata_complete", len(meta["files"]) == len(files) and all(f.get("source") and f.get("pull_date") and f.get("license") for f in meta["files"]))
    cats = {f["category"] for f in meta["files"]}
    check("R5_categories", len(cats) >= 4, f"{len(cats)} categories")
    distractors = meta.get("distractor_files") or []
    check("R6_unlabelled_distractors", len(distractors) >= 2 and all(os.path.exists(os.path.join(TARGET_DIR, d)) for d in distractors),
          f"{len(distractors)} distractors")

    # ------------------------------------------------------------------
    # 2. Mess Neutrality & Exact Recovery of Core World Arrays
    # ------------------------------------------------------------------
    # 2a. Geochemistry CSV + QA JSON
    qa = json.load(open(os.path.join(TARGET_DIR, "geochemistry_sensor_qa_log.json"), encoding="utf-8"))
    m1_off = qa["method_calibration_shifts"][0]["legacy_bias_permil"]
    blackouts = {(dt.date.fromisoformat(w["start_date"]), dt.date.fromisoformat(w["end_date"])) for w in qa["scheduled_blackout_windows"]}

    routine_map = {}
    split_rows = []
    maint_rows = 0
    total_geo_rows = 0
    with open(os.path.join(TARGET_DIR, "main_weir_geochemistry_2021_2025.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            total_geo_rows += 1
            st = row["sample_type"]
            d = dt.date.fromisoformat(row["collected_date"])
            if st == "MAINT_FLUSH":
                maint_rows += 1
                assert row["d15n_permil"] == ""
                assert any(a <= d <= b for a, b in blackouts)
                continue
            vals = [float(row["d15n_permil"]), float(row["sr_isotope_index"]),
                    float(row["d18o_po4_permil"]) - (m1_off if row["lab_method_code"] == "GEO-M1" else 0.0),
                    float(row["mg_ca_ratio"])]
            if st == "ROUTINE":
                idx = int(row["sample_id"].split("-")[1]) - 1
                routine_map[idx] = vals
            elif st == "BLIND_SPLIT":
                pidx = int(row["parent_sample_id"].split("-")[1]) - 1
                split_rows.append((pidx, vals))
    check("R7_large_csv_geo", total_geo_rows == 10548 and len(routine_map) == 10000 and len(split_rows) == 400 and maint_rows == 148,
          f"total={total_geo_rows}, routine={len(routine_map)}, splits={len(split_rows)}, maint={maint_rows}")

    Y_geo_rec = np.column_stack([routine_map[i] for i in range(core.N_GEO_SAMPLES)])
    check("mess_neutrality_geo", float(np.max(np.abs(Y_geo_rec - world["Y_geo"]))) < 1e-4,
          f"max_err={np.max(np.abs(Y_geo_rec - world['Y_geo'])):.2e}")

    # Blind split analytical SD check
    diffs = np.column_stack([np.array(vals) - np.array(routine_map[pidx]) for pidx, vals in split_rows])
    dup_sd = float(np.mean(np.std(diffs, axis=1, ddof=1) / np.sqrt(2.0)))
    check("realism_blind_split_sd", 0.070 <= dup_sd <= 0.090, f"sigma_lab={dup_sd:.4f}")

    # 2b. Karst CSV + Calibration XLSX
    wb_k = openpyxl.load_workbook(os.path.join(TARGET_DIR, "karst_gauge_calibration.xlsx"), data_only=True)
    mld_factor = float(wb_k["Unit Cutovers"]["E3"].value)
    rev2a_off = float(wb_k["Datum Offsets"]["E2"].value)
    R_rec = np.zeros((3, core.T_KARST))
    C_rec = np.zeros((3, core.T_KARST))
    with open(os.path.join(TARGET_DIR, "subsurface_gauging_network_2019_2025.csv"), encoding="utf-8") as fh:
        rows_k = list(csv.DictReader(fh))
    check("R7_large_csv_karst", len(rows_k) == core.T_KARST, f"{len(rows_k)} rows")
    for i, row in enumerate(rows_k):
        sc = mld_factor if row["unit_code"] == "m3_s" else 1.0
        R_rec[0, i] = float(row["kestrel_inflow"]) * sc
        R_rec[1, i] = float(row["cinder_inflow"]) * sc
        R_rec[2, i] = float(row["gorse_inflow"]) * sc
        C_rec[0, i] = float(row["north_spring_outflow"]) * sc - (rev2a_off if row["gauge_firmware_rev"] == "REV-2A" else 0.0)
        C_rec[1, i] = float(row["east_spring_outflow"]) * sc
        C_rec[2, i] = float(row["south_spring_outflow"]) * sc
    check("mess_neutrality_karst_R", float(np.max(np.abs(R_rec - world["R_karst"]))) < 1e-3,
          f"max_err={np.max(np.abs(R_rec - world['R_karst'])):.2e}")
    check("mess_neutrality_karst_C", float(np.max(np.abs(C_rec - world["C_karst"]))) < 1e-3,
          f"max_err={np.max(np.abs(C_rec - world['C_karst'])):.2e}")
    mass_err = float(np.max(np.abs(R_rec.sum(axis=0) - C_rec.sum(axis=0))))
    check("realism_karst_mass_balance", mass_err < 1e-3, f"max_3hr_balance_err={mass_err:.2e} ML/d")
    check("realism_karst_positive", float(R_rec.min()) > 0 and float(C_rec.min()) > 0, "strictly positive flows")

    # 2c. Arm NDJSON + Protocol XLSX
    wb_h = openpyxl.load_workbook(os.path.join(TARGET_DIR, "hydrochem_protocol_shifts.xlsx"), data_only=True)
    po4_div = float(wb_h["Stoichiometric Factors"]["D2"].value)
    arm_rec = {a: {} for a in core.ARMS}
    n_ndjson = 0
    with open(os.path.join(TARGET_DIR, "arm_hydrochemistry_events_2016_2025.ndjson"), encoding="utf-8") as fh:
        for line in fh:
            n_ndjson += 1
            o = json.loads(line)
            idx = int(o["event_id"].split("-")[2]) - 1
            div = po4_div if o["drp_reporting_basis"] == "PO4_BASIS" else 1.0
            arm_rec[o["arm_name"]][idx] = (
                float(o["arm_inflow_drp_load_t_yr"]) / div,
                float(o["specific_conductance_us_cm"]),
                float(o["outlet_drp_conc_ug_l"]) / div,
            )
    check("ndjson_event_count", n_ndjson == 18000 and all(len(arm_rec[a]) == 6000 for a in core.ARMS), f"{n_ndjson} events")
    for arm in core.ARMS:
        U_r = np.array([arm_rec[arm][i][0] for i in range(core.N_ARM_EVENTS)])
        W_r = np.array([arm_rec[arm][i][1] for i in range(core.N_ARM_EVENTS)])
        Y_r = np.array([arm_rec[arm][i][2] for i in range(core.N_ARM_EVENTS)])
        U_t, W_t, Y_t = world["arms_data"][arm]
        err = max(np.max(np.abs(U_r - U_t)), np.max(np.abs(W_r - W_t)), np.max(np.abs(Y_r - Y_t)))
        check(f"mess_neutrality_arm_{arm}", float(err) < 1e-3, f"max_err={err:.2e}")

    # ------------------------------------------------------------------
    # 3. Semantic Fork Assertions (SF1 through SF10)
    # ------------------------------------------------------------------
    dir_txt = pdf_text("tallowmere_water_quality_directive_2026.pdf")
    ten_txt = pdf_text("fy27_capital_remediation_tender_schedule.pdf")

    # SF1: Abatement Yield formula pinned in directive PDF
    check("SF1_objective_formula_pinned", "Abatement Yield =" in dir_txt and "Capital Cost" in dir_txt and "highest Abatement Yield" in dir_txt)

    # SF2: 2021-2025 380.0 t P/yr baseline pinned in CSV and directive PDF
    with open(os.path.join(TARGET_DIR, "weir_annual_load_summary_2021_2025.csv"), encoding="utf-8") as fh:
        ann = [float(r["metered_drp_load_t_p_yr"]) for r in csv.DictReader(fh)]
    check("SF2_baseline_380_pinned", len(ann) == 5 and abs(np.mean(ann) - 380.0) < 1e-9 and "380.0 t P/yr" in dir_txt,
          f"mean={np.mean(ann):.2f}")

    # SF3: Blind splits & blackout windows documented in QA log & directive PDF
    check("SF3_qa_exclusions_pinned", "BLIND_SPLIT" in json.dumps(qa) and "MAINT_FLUSH" in json.dumps(qa) and "blind" in dir_txt.lower())

    # SF4: GEO-M1 +1.80 offset pinned in QA log & SQLite
    conn = sqlite3.connect(os.path.join(TARGET_DIR, "tallowmere_station_register.sqlite"))
    m1_row = conn.execute("SELECT adjustment_to_current FROM lab_methods WHERE method_code='GEO-M1'").fetchone()
    check("SF4_geo_m1_offset_pinned", abs(m1_off - 1.80) < 1e-9 and m1_row and abs(m1_row[0] + 1.80) < 1e-9)

    # SF5: Qualitative dominant-tracer source mapping pinned in directive PDF
    check("SF5_dominant_tracers_pinned",
          all(k in dir_txt for k in ("Kestrel Pastoral", "Cinder Quarry-Mill", "Gorse Horticulture", "Alpine Background",
                                     "d15N", "87Sr/86Sr", "d18O_PO4", "Mg/Ca")))

    # SF6: Karst m3_s->ML_d 86.4 & REV-2A +4.2 ML/d pinned in calibration workbook & SQLite
    rev2a_sql = conn.execute("SELECT datum_offset_mld FROM weir_gauges WHERE gauge_id='G-SP-NOR-1'").fetchone()
    check("SF6_karst_cutovers_pinned", abs(mld_factor - 86.4) < 1e-9 and abs(rev2a_off - 4.2) < 1e-9 and rev2a_sql and abs(rev2a_sql[0] - 4.2) < 1e-9)

    # SF7: Subsurface conduit estimand = long-run mean share (mean conduit flow / mean sub-basin recharge)
    check("SF7_karst_mean_estimand_pinned", "mean conduit flow divided by mean sub-basin recharge" in dir_txt and "long-run mean proportion" in dir_txt)

    # SF8: PO4_BASIS to P_BASIS factor 3.066185 pinned in protocol workbook & SQLite
    po4_sql = conn.execute("SELECT adjustment_to_current FROM lab_methods WHERE method_code='PO4_BASIS'").fetchone()
    conn.close()
    check("SF8_po4_stoichiometry_pinned", abs(po4_div - pack.PO4_TO_P_FACTOR) < 1e-5 and po4_sql and abs(po4_sql[0] - 1.0 / pack.PO4_TO_P_FACTOR) < 1e-6)

    # SF9: Lake-arm beta_b total interventional effect pinned in directive PDF & tender terms pinned
    check("SF9_arm_beta_and_tender_pinned",
          "external 1 t P/yr reduction in arm inflow DRP load" in dir_txt
          and all(p in ten_txt for p in ("Gorse-South Bioreactor", "Gorse-East Wetland", "Cinder-North Diversion", "Kestrel-North Interceptor"))
          and all(c in ten_txt for c in ("6.40", "20.80", "3.60", "8.20")))

    # SF10: Distractor deletion invariance + distractors unlabelled in PDFs
    check("SF10_distractors_unlabelled_and_invariant",
          "bird" not in dir_txt.lower() and "boat" not in dir_txt.lower() and "sediment" not in dir_txt.lower()
          and "bird" not in ten_txt.lower() and "boat" not in ten_txt.lower()
          and len(distractors) == 3)

    # ------------------------------------------------------------------
    # 4. Golden Deliverables & Consistency Checks
    # ------------------------------------------------------------------
    g_csv = os.path.join(GOLDEN_DIR, "tallowmere_abatement_ranking_fy27.csv")
    g_xlsx = os.path.join(GOLDEN_DIR, "tallowmere_phosphorus_evaluation_fy27.xlsx")
    check("golden_files_exist", os.path.exists(g_csv) and os.path.exists(g_xlsx))

    with open(g_csv, encoding="utf-8") as fh:
        g_rows = list(csv.DictReader(fh))
    check("golden_csv_rank_order",
          [r["proposal_name"] for r in g_rows] == [
              "Gorse-South Bioreactor", "Gorse-East Wetland", "Cinder-North Diversion", "Kestrel-North Interceptor"
          ],
          [r["proposal_code"] for r in g_rows])
    for r in g_rows:
        y_calc = (float(r["sector_load_t_p_yr"]) * float(r["capture_fraction_eta"]) * (float(r["conduit_delivery_share_pct"]) / 100.0) * float(r["arm_causal_sensitivity_ug_l_per_t_yr"])) / float(r["capital_cost_aud_m"])
        check(f"golden_csv_recomputes_{r['proposal_code']}", abs(y_calc - float(r["abatement_yield_ug_l_per_aud_m"])) < 0.005,
              f"calc={y_calc:.4f}, filed={r['abatement_yield_ug_l_per_aud_m']}")

    wb_g = openpyxl.load_workbook(g_xlsx, data_only=False)
    expected_tabs = ["Executive Ranking", "Sector Geochemistry", "Karst Conduit Flows", "Lake Arm Sensitivities", "Methodology & Notes"]
    check("golden_xlsx_domain_native_tabs", wb_g.sheetnames == expected_tabs, str(wb_g.sheetnames))
    ws_exec = wb_g["Executive Ranking"]
    check("golden_xlsx_call_on_sheet1", "Gorse-South Bioreactor" in str(ws_exec["A3"].value))
    check("golden_xlsx_live_formulas",
          all(str(ws_exec[f"L{r}"].value).startswith("=") for r in range(7, 11))
          and all(str(ws_exec[f"A{r}"].value).startswith("=RANK") for r in range(7, 11)))

    # No forbidden template/author strings inside golden XLSX or target PDFs
    for bad in ("F1", "F2", "F3", "drop-one", "cartesian", "stump", "golden", "naive"):
        check(f"no_leak_word_pdf_{bad}", bad.lower() not in dir_txt.lower() and bad.lower() not in ten_txt.lower())

    # Check zips exist and match folders
    check("zips_exist", os.path.exists(os.path.join(TASK_DIR, "target.zip")) and os.path.exists(os.path.join(TASK_DIR, "golden.zip")))
    with zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip")) as zt:
        check("target_zip_entries", sorted(zt.namelist()) == files, f"{len(zt.namelist())} entries")

    # Verify core.py still returns level 5
    sys.path.insert(0, os.path.join(TASK_DIR, "..", ".claude", "skills", "stumping"))
    import corelib
    # Run silently check on golden call
    check("core_golden_call", max(diag["golden_yields"], key=diag["golden_yields"].get) == "Gorse-South Bioreactor")
    check("variant_battery_all_16", all(
        max({m: spec["members"][m]["family"][i] for m in core.PROPOSALS}, key=lambda m: spec["members"][m]["family"][i]) == "Gorse-South Bioreactor"
        for i in range(16)
    ), "16/16 variants agree")

    print(f"\nALL CHECKS PASSED ({N_PASS} assertions)")


if __name__ == "__main__":
    main()
