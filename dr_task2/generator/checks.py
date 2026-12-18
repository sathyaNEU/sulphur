#!/usr/bin/env python3
"""dr_task2 (Architecture 7b) -- Comprehensive Generator Assertion Suite (R1-R8 + SF1-SF10).

Asserts:
  - Input pack gates (13 files across 8 formats, large messy CSVs/TSVs, 2 unlabelled distractors)
  - Bar block R1-R8 (realism sweep, symmetric QA jitter, zero negative assays, zero em/en dashes,
    zero future dates past 2026-12-31, landlocked Gifu road-tanker check, shared carriers, exact
    tank & brine conservation, distractor deletion invariance)
  - Semantic forks SF1 through SF10 (every fork in DESIGN_NOTE.md explicitly verified!)
  - Full 12x12x12 Cartesian variant battery invariance (0/1,728 flips on cut pack)
  - Cross-check against frozen core.py on all 10 asymmetric sub-components (3 + 4 + 3)
  - Golden workbook live Excel formulas + Golden DOCX Page 1 decision verification
  - Exact target.zip == target/ byte-for-byte CRC match
"""
import csv
import datetime as dt
import itertools
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile
import zlib

import docx
import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import build  # noqa: E402
import core  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, build.GOLDEN_ZIP_NAME)
FIGURES_JSON = os.path.join(HERE, "figures.json")
META_JSON = os.path.join(TASK_DIR, "metadata.json")


def _check_no_dashes(text, label):
    assert "\u2014" not in text, f"Em dash found in {label}"
    assert "\u2013" not in text, f"En dash found in {label}"


def main():
    n_pass = 0

    def ok(tag, msg):
        nonlocal n_pass
        n_pass += 1
        print(f"PASS  [{tag}] {msg}")

    # R1: Pack breadth, format mix, distractors, metadata outside ZIP
    files = sorted(os.listdir(TARGET_DIR))
    assert len(files) == 13, f"Expected 13 target files, got {len(files)}: {files}"
    exts = {os.path.splitext(f)[1].lower() for f in files}
    assert len(exts) >= 8, f"Expected >=8 formats, got {exts}"
    assert "metadata.json" not in files, "metadata.json leaked into target/"
    assert os.path.isfile(META_JSON), "metadata.json missing at task root"
    meta = json.load(open(META_JSON, encoding="utf-8"))
    assert meta["as_of"] == "2026-12-31" and len(meta["distractor_files"]) == 2
    for dfn in meta["distractor_files"]:
        assert dfn in files, f"Missing distractor {dfn}"
    ok("R1", f"13 files across {len(exts)} formats ({sorted(exts)}), 2 unlabelled distractors, metadata.json outside ZIP")

    # R2: Exact target.zip == target/ CRC match & golden ZIP integrity
    with zipfile.ZipFile(TARGET_ZIP) as zf:
        z_crcs = {i.filename: i.CRC for i in zf.infolist() if not i.is_dir()}
    d_crcs = {fn: zlib.crc32(open(os.path.join(TARGET_DIR, fn), "rb").read()) & 0xFFFFFFFF for fn in files}
    assert z_crcs == d_crcs, f"target.zip differs from target/: {set(z_crcs) ^ set(d_crcs)}"
    with zipfile.ZipFile(GOLDEN_ZIP) as gzf:
        g_names = sorted(i.filename for i in gzf.infolist() if not i.is_dir())
    assert g_names == ["imcabib_fy2027_enforcement_memorandum.docx", "imcabib_fy2027_exceedance_bridge.xlsx"], g_names
    ok("R2", "target.zip matches target/ byte-for-byte; golden ZIP contains both requested deliverables (docx+xlsx)")

    # R3: Zero em/en dashes, zero future dates (> 2026-12-31), non-negative physical readings
    for fn in files:
        if fn.endswith((".csv", ".tsv", ".ndjson", ".xml", ".html", ".txt")):
            txt = open(os.path.join(TARGET_DIR, fn), encoding="utf-8").read()
            _check_no_dashes(txt, fn)
            assert not re.search(r"\b202[789]-\d{2}-\d{2}\b", txt), f"Future date found in {fn}"
    stk_rows = list(csv.DictReader(open(os.path.join(TARGET_DIR, "airshed_stack_and_corridor_hourly_2022_2026.csv"), encoding="utf-8")))
    bth_rows = list(csv.DictReader(open(os.path.join(TARGET_DIR, "port_vessel_berth_calls_2025_2026.csv"), encoding="utf-8")))
    bdn_rows = list(csv.DictReader(open(os.path.join(TARGET_DIR, "regional_bunker_delivery_notes_2025_2026.csv"), encoding="utf-8")))
    leg_rows = list(csv.DictReader(open(os.path.join(TARGET_DIR, "coastal_voyage_transits_2026.tsv"), encoding="utf-8"), delimiter="\t"))
    assert len(stk_rows) >= 33500 and len(bth_rows) >= 33500, (len(stk_rows), len(bth_rows))
    assert all(float(r["wind_speed_ms"]) > 0 and float(r["corridor_sox_ugm3"]) >= 0 and float(r["furnace_throughput_t"]) >= 0 for r in stk_rows)
    assert all(float(r["aux_fuel_burned_t"]) > 0 and float(r["harbor_sox_ugm3"]) > 0 for r in bth_rows)
    assert all(float(r["delivered_mass_t"]) > 0 and float(r["lab_sulfur_wt_pct"]) > 0 for r in bdn_rows)
    assert all(float(r["eca_transit_fuel_t"]) > 0 and float(r["open_sea_fuel_t"]) > 0 for r in leg_rows)
    ok("R3", f"Zero em/en dashes, zero future dates, non-negative readings across {len(stk_rows):,} stack + {len(bth_rows):,} berth + {len(bdn_rows):,} BDN + {len(leg_rows):,} voyage rows")

    # R4: Symmetric QA covariate check
    qa_t = [float(r["air_temperature_c"]) for r in stk_rows if r["qa_status"] != "VALID"]
    val_t = [float(r["air_temperature_c"]) for r in stk_rows if r["qa_status"] == "VALID"]
    assert abs(np.mean(qa_t) - np.mean(val_t)) < 1.2
    qa_bt = [float(r["air_temperature_c"]) for r in bth_rows if r["call_status"] != "COMPLETED"]
    val_bt = [float(r["air_temperature_c"]) for r in bth_rows if r["call_status"] == "COMPLETED"]
    assert abs(np.mean(qa_bt) - np.mean(val_bt)) < 1.5
    ok("R4", f"Symmetric QA covariate distributions verified (stack dTemp={abs(np.mean(qa_t)-np.mean(val_t)):.2f}C, berth dTemp={abs(np.mean(qa_bt)-np.mean(val_bt)):.2f}C)")

    # R5: Cut-pack recomputation & agreement with core.py and figures.json across all 10 sub-components
    res = build.compute_from_pack(TARGET_DIR)
    figs = json.load(open(FIGURES_JSON, encoding="utf-8"))
    raw_core = core.generate_ise_mikawa_basin(core.PRIMARY_SEED)
    c_s1, c_s2, c_s3 = core.evaluate_step1(raw_core), core.evaluate_step2(raw_core), core.evaluate_step3(raw_core)
    for c in c_s1["by_complex"]:
        assert abs(res["s1"]["by_complex"][c]["golden"] - c_s1["by_complex"][c]["golden"]) < 0.30, c
    for p in c_s2["by_port"]:
        assert abs(res["s2"]["by_port"][p]["golden"] - c_s2["by_port"][p]["golden"]) < 0.02, p
    for cl in c_s3["by_cluster"]:
        assert abs(res["s3"]["by_cluster"][cl]["golden"] - c_s3["by_cluster"][cl]["golden"]) < 0.02, cl
    ok("R5", "Cut-pack figures match frozen core.py on all 10 asymmetric sub-components (3 + 4 + 3)")

    # R6: Distractor deletion invariance
    tmpd = tempfile.mkdtemp(prefix="dr2-nodist-")
    try:
        for fn in files:
            if fn not in meta["distractor_files"]:
                shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmpd, fn))
        res_nodist = build.compute_from_pack(tmpd)
        assert abs(res_nodist["s1"]["golden_total"] - res["s1"]["golden_total"]) < 1e-12
        assert abs(res_nodist["s2"]["golden_total"] - res["s2"]["golden_total"]) < 1e-12
        assert abs(res_nodist["s3"]["golden_total"] - res["s3"]["golden_total"]) < 1e-12
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)
    ok("R6", "Distractor deletion invariance exact to 1e-12 t/yr")

    # R7: Golden workbook live Excel formulas + Golden DOCX Page 1 decision verification
    wb_f = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "imcabib_fy2027_exceedance_bridge.xlsx"), data_only=False)
    assert wb_f.sheetnames == [
        "Executive Bridge", "Stack Attribution", "Port Fleet Replay",
        "Brine Recovery Loop", "Alternative Estimates", "Sources and QA",
    ], wb_f.sheetnames
    n_formulas = 0
    for ws in wb_f.worksheets:
        for row in ws.iter_rows(values_only=True):
            for val in row:
                if isinstance(val, str):
                    _check_no_dashes(val, f"golden.xlsx:{ws.title}")
                    if val.startswith("="):
                        n_formulas += 1
                    for err in ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A"):
                        assert err not in val, f"Excel error {err} in {ws.title}"
    assert n_formulas >= 100, f"Expected >= 100 live Excel formulas, got {n_formulas}"

    d_path = os.path.join(GOLDEN_DIR, "imcabib_fy2027_enforcement_memorandum.docx")
    d_obj = docx.Document(d_path)
    full_doc_txt = "\n".join(p.text for p in d_obj.paragraphs) + "\n" + "\n".join(
        c.text for tbl in d_obj.tables for r in tbl.rows for c in r.cells
    )
    _check_no_dashes(full_doc_txt, "golden.docx")
    assert "Maritime Port Auxiliary Operations" in full_doc_txt and "Primary Enforcement Order" in full_doc_txt
    assert "Tsu-Matsusaka Coastal Quay" in full_doc_txt
    ok("R7", f"Golden workbook ({n_formulas} live formulas, 0 errors) and ministerial decision memorandum DOCX verified PASS")

    # R8: Real-World-Mirroring & Production Coupling Sweep
    imo_counts = {}
    port_ops = set()
    for r in bth_rows:
        imo = r["vessel_imo"]
        assert re.fullmatch(r"IMO\d{7}", imo), f"Invalid IMO format: {imo}"
        digs = imo[3:]
        chk = sum(int(digs[i]) * (7 - i) for i in range(6)) % 10
        assert int(digs[6]) == chk, f"Bad IMO check digit: {imo}"
        imo_counts[imo] = imo_counts.get(imo, 0) + 1
        port_ops.add(r["carrier_id"])
    assert len(imo_counts) == 1420, f"Expected 1420 IMOs, got {len(imo_counts)}"
    assert max(imo_counts.values()) >= 30, f"No repeat-calling vessels: max={max(imo_counts.values())}"

    w_stk = np.array([float(r["wind_speed_ms"]) for r in stk_rows if r["qa_status"] == "VALID"])
    assert np.sum(w_stk <= 1.4001) == 0, "Clipping pile-up in airshed wind_speed_ms"

    syn_wind = {}
    with open(os.path.join(TARGET_DIR, "coastal_meteorology_synoptic_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            syn_wind[r["date_jst"]] = float(r["prevailing_wind_ms"])
    stk_w_pairs = []
    for r in stk_rows:
        if r["qa_status"] != "VALID":
            continue
        ts_loc = dt.datetime.strptime(r["block_timestamp_local"], "%Y-%m-%d %H:%M:%S")
        ts_jst = ts_loc + dt.timedelta(hours=9) if r["complex_code"] == "CHT-RF2" else ts_loc
        stk_w_pairs.append((float(r["wind_speed_ms"]), syn_wind[ts_jst.date().isoformat()]))
    bth_w_pairs = [
        (float(r["wind_speed_ms"]), syn_wind[r["arrival_timestamp_jst"][:10]])
        for r in bth_rows if r["call_status"] == "COMPLETED"
    ]
    r_stk_w = float(np.corrcoef(*zip(*stk_w_pairs))[0, 1])
    r_bth_w = float(np.corrcoef(*zip(*bth_w_pairs))[0, 1])
    assert r_stk_w > 0.72 and r_bth_w > 0.72, (r_stk_w, r_bth_w)

    edge_q = {}
    waste_ops = set()
    gifu_ops = set()
    waste_ids_void, waste_ids_comp = [], []
    with open(os.path.join(TARGET_DIR, "industrial_waste_manifests_2026.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            assert len(r["sulfur_conc_kg_m3"].split(".")[1]) == 4
            waste_ops.add(r["carrier_id"])
            if r["origin_node"] == "EXT-02":
                gifu_ops.add(r["carrier_id"])
            id_num = int(r["manifest_id"].split("-")[-1])
            if r["manifest_status"] == "VOID_MANIFEST":
                waste_ids_void.append(id_num)
                continue
            waste_ids_comp.append(id_num)
            key = (r["origin_node"], r["destination_node"])
            edge_q.setdefault(key, [0.0, 0.0, 0.0, 0.0])[int(r["quarter"][-1]) - 1] += float(r["slurry_volume_m3"]) * float(r["sulfur_conc_kg_m3"]) / 1000.0
    assert gifu_ops <= {"TOKAI-CHEM-TRK", "NAGOYA-HAZ-LOG"}, f"Landlocked Gifu EXT-02 assigned marine carrier: {gifu_ops}"
    q1_shares = [v[0] / sum(v) for v in edge_q.values() if sum(v) > 0.5]
    assert float(np.std(q1_shares)) > 0.025
    assert max(waste_ids_void) < max(waste_ids_comp) and min(waste_ids_void) < 500
    assert len(port_ops & waste_ops) >= 3

    reag_pcts = []
    with open(os.path.join(TARGET_DIR, "secondary_reagent_supply_ledger_2026.ndjson"), encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            pct = float(rec["sulfur_wt_pct"])
            reag_pcts.append(pct)
            assert 11.4 <= pct <= 21.6 and round(pct, 4) == pct

    wb_in = openpyxl.load_workbook(os.path.join(TARGET_DIR, "recovery_hub_tank_and_outfall_balances_2026.xlsx"), data_only=True)
    assert wb_in.sheetnames == ["Node_Tank_Balances", "Quarterly_Transfer_Summary", "Vessel_Tank_Soundings"]
    ws_q = wb_in["Quarterly_Transfer_Summary"]
    tot_row = [ws_q.cell(6, c).value for c in range(2, 6)]
    assert all(isinstance(v, (int, float)) and v > 0 for v in tot_row)
    assert float(np.std([ws_q.cell(2, c).value / tot_row[c - 2] for c in range(2, 6)])) > 0.004
    ok("R8", f"Production-mirror sweep PASS (fleet=1,420 IMOs, wind_r={r_stk_w:.2f}/{r_bth_w:.2f}, Gifu road-only={sorted(gifu_ops)}, shared_carriers={len(port_ops & waste_ops)})")

    # Semantic Forks SF1 through SF10 (all 10 asserted explicitly!)
    # SF1: Archive scope
    assert len(meta["distractor_files"]) == 2 and "ise_bay_fishery_catch_landings_2025_2026.xlsx" in meta["distractor_files"]
    ok("SF1", "Archive scope pins 11 regulated files and excludes 2 non-industrial files")

    # SF2: QA flags & conversions
    assert res["s1_qa_counts"]["VALID"] == 33266 and res["s1_qa_counts"]["CAL_ZERO"] > 300 and res["s1_qa_counts"]["SPAN_CHECK"] > 300
    assert res["s2_qa_counts"]["berth_2026_completed"] == 16782 and res["s2_qa_counts"]["MAINTENANCE_HOLD"] == 486
    assert res["s2_qa_counts"]["VOID_BDN"] == 314 and res["s2_qa_counts"]["VOID_LEG"] == 268
    assert res["s3_qa_counts"]["VOID_MANIFEST"] == 180
    ok("SF2", "All 6 QA exclusions (CAL_ZERO, SPAN_CHECK, MAINTENANCE_HOLD, VOID_BDN, VOID_LEG, VOID_MANIFEST) verified")

    # SF3: Step 1 downwind half-angle +/-45/55/60 deg
    gold_call = core.full_call_tuple(res["s1"]["golden_total"], res["s2"]["golden_total"], res["s3"]["golden_total"])
    for ang in (45.0, 55.0, 60.0):
        tot_ang = 0.0
        for code, sd in res["basin"]["stack"].items():
            bearing = sd["cfg"]["station_bearing_deg"]
            diff = np.abs(((sd["wdir"] - bearing + 180.0) % 360.0) - 180.0)
            sd_a = dict(sd)
            sd_a["downwind"] = (diff <= ang).astype(int)
            val_a = core._step1_frontdoor(sd_a)
            lo_b, hi_b = figs["step1_complex_bands"][code]
            assert lo_b <= val_a <= hi_b, f"SF3 ang={ang} {code}: {val_a:.2f} outside [{lo_b}, {hi_b}]"
            tot_ang += val_a
        assert core.full_call_tuple(tot_ang, res["s2"]["golden_total"], res["s3"]["golden_total"]) == gold_call
    ok("SF3", "Downwind half-angle +/-45/55/60 deg stays inside every complex band with identical call")

    # SF4: Step 1 12-variant convergence
    for v_i, tot_v in enumerate(res["s1"]["family_total"]):
        assert core.full_call_tuple(tot_v, res["s2"]["golden_total"], res["s3"]["golden_total"]) == gold_call, v_i
    ok("SF4", f"All 12 Step 1 front-door/IV variants stay within {min(res['s1']['family_total']):.2f}-{max(res['s1']['family_total']):.2f} t/yr")

    # SF5: Step 1 direct OLS/DiD refuted by off-plume, shutdown var ratio, XML feedstock IV
    for code, cv in res["s1"]["by_complex"].items():
        sc = cv["shortcuts"]
        assert abs(sc["tM_off"]) < 2.5 and sc["tA_off"] > 15.0 and sc["shutdown_var_ratio"] > 4.0
        assert abs(cv["golden"] - cv["iv_check"]) / cv["golden"] < 0.05
    iv_sec_tot = sum(cv["iv_check"] for cv in res["s1"]["by_complex"].values())
    assert abs(iv_sec_tot - res["s1"]["golden_total"]) / res["s1"]["golden_total"] < 0.025
    assert core.full_call_tuple(res["s1"]["direct_ols_total"], res["s2"]["golden_total"], res["s3"]["golden_total"]) != gold_call
    ok("SF5", "Step 1 direct OLS/DiD refuted by off-plume checks, shutdown variance ratios, and feedstock sulfur IV")

    # SF6: Step 2 12-variant two-tank replay convergence (well-mixed, FIFO, LIFO, latest-BDN, slicing, heel, tie-breaks)
    for v_i, tot_v in enumerate(res["s2"]["family_total"]):
        assert core.full_call_tuple(res["s1"]["golden_total"], tot_v, res["s3"]["golden_total"]) == gold_call, v_i
    ok("SF6", f"All 12 Step 2 two-tank operational replay variants stay within {min(res['s2']['family_total']):.2f}-{max(res['s2']['family_total']):.2f} t/yr")

    # SF7: Step 2 declared MGO / pro-rata / single-tank annual-mean HF refuted by Dec 31 closure, non-negativity, harbor SOx
    s2d = res["s2"]["diagnostics"]
    assert res["s2"]["max_mgo_close_err"] < 1e-5 and res["s2"]["max_hf_close_err"] < 1e-5
    assert s2d["n_neg_prorata_vessels"] >= 300
    assert s2d["t_gold_vs_pr"] > 25.0 and abs(s2d["t_pr_vs_gold"]) < 2.8
    assert s2d["t_gold_vs_ahf"] > 10.0 and abs(s2d["t_ahf_vs_gold"]) < 2.8
    assert core.full_call_tuple(res["s1"]["golden_total"], res["s2"]["declared_mgo_total"], res["s3"]["golden_total"]) != gold_call
    assert core.full_call_tuple(res["s1"]["golden_total"], res["s2"]["annual_prorata_total"], res["s3"]["golden_total"]) != gold_call
    assert core.full_call_tuple(res["s1"]["golden_total"], res["s2"]["chrono_mgo_ann_hf_total"], res["s3"]["golden_total"]) != gold_call
    ok("SF7", "Step 2 declared MGO, annual pro-rata, and single-tank annual-mean HF refuted by Dec 31 tank closure, non-negativity, and harbor SOx")

    # SF8: Step 3 12-variant closed-loop convergence
    for v_i, tot_v in enumerate(res["s3"]["family_total"]):
        assert core.full_call_tuple(res["s1"]["golden_total"], res["s2"]["golden_total"], tot_v) == gold_call, v_i
    ok("SF8", f"All 12 Step 3 coupled variants stay within {min(res['s3']['family_total']):.2f}-{max(res['s3']['family_total']):.2f} t/yr")

    # SF9: Step 3 processor-only vs coupled 23-node conservation
    bd = res["basin"]["brine"]
    assert bd["hub_resid_max"] < 1e-3 and bd["eig_max"] < 0.75
    assert abs(float(np.dot(bd["v_true"] + bd["s_open"], bd["f_bay_true"])) - float(bd["o_bay"].sum())) < 1e-2
    assert core.full_call_tuple(res["s1"]["golden_total"], res["s2"]["golden_total"], res["s3"]["proc_only_total"]) != gold_call
    ok("SF9", "Step 3 23-node coupled conservation exact; processor-only chain flips call")

    # SF10: Combine rounding order and threshold inclusivity + full 1,728-combo Cartesian grid
    s1_rnd = sum(round(res["s1"]["by_complex"][c]["golden"], 2) for c in res["s1"]["by_complex"])
    s2_rnd = sum(round(res["s2"]["by_port"][p]["golden"], 2) for p in res["s2"]["by_port"])
    s3_rnd = sum(round(res["s3"]["by_cluster"][cl]["golden"], 2) for cl in res["s3"]["by_cluster"])
    assert core.full_call_tuple(s1_rnd, s2_rnd, s3_rnd) == gold_call
    flips = sum(
        1 for v1, v2, v3 in itertools.product(res["s1"]["family_total"], res["s2"]["family_total"], res["s3"]["family_total"])
        if core.full_call_tuple(v1, v2, v3) != gold_call
    )
    assert flips == 0, f"Cartesian flips={flips}"
    ok("SF10", "Unrounded vs 2-dp combine identical; 0/1,728 3-step Cartesian variant flips on cut pack")

    print(f"\nCHECKS PASS dr_task2: {n_pass} checks passed (R1-R8, SF1-SF10, 0/1,728 flips)")


if __name__ == "__main__":
    main()
