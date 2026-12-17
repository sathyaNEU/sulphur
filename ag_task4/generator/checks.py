#!/usr/bin/env python3
"""ag_task4 (Architecture v5) generator/checks.py -- Exhaustive pack, bar-block (R1-R7), semantic-fork (SF1-SF12),
realism, mess-neutrality, distractor-invariance, and golden deliverable assertions.
"""
import csv
import datetime as dt
import json
import os
import re
import shutil
import sqlite3
import sys
import tempfile
import zipfile
import numpy as np
import openpyxl
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.abspath(os.path.join(HERE, ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import analysis
import core

PASSED = 0


def check(name, cond, detail=""):
    global PASSED
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")
    PASSED += 1


def main():
    target_dir = os.path.join(TASK, "target")
    golden_dir = os.path.join(TASK, "golden")
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK, "metadata.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))

    # =========================================================================
    # 1. Input Gates & Breadth (12 usable files across 6 formats, >=2 large CSVs, >=2 unlabelled distractors)
    # =========================================================================
    files = sorted(os.listdir(target_dir))
    check("input_file_count", len(files) == 12, f"expected 12, got {len(files)}")
    exts = {os.path.splitext(f)[1].lower() for f in files}
    check("format_diversity", exts == {".pdf", ".csv", ".json", ".tsv", ".sqlite", ".xlsx"}, f"got {exts}")
    check("large_csv_1", os.path.getsize(os.path.join(target_dir, "vltava_service_block_billing_panel.csv")) > 1_000_000)
    check("large_csv_2", os.path.getsize(os.path.join(target_dir, "parcel_stormwater_retrofits.csv")) > 1_000_000)
    check("distractors_present", len(meta["distractor_files"]) == 2 and all(f in files for f in meta["distractor_files"]))
    check("distractors_non_csv", all(not f.endswith(".csv") for f in meta["distractor_files"]))
    check("meta_as_of", meta["as_of"] == "2026-01-12")
    check("meta_files_complete", len(meta["files"]) == 12 and all(m.get("source") and m.get("pull_date") and m.get("license") for m in meta["files"]))

    # =========================================================================
    # 2. Exact Correspondence with core.py (zero drift between design core and cut pack)
    # =========================================================================
    c1 = core.build_step1()
    c2 = core.build_step2()
    c3 = core.build_step3()
    check("core_match_F1a", abs(figs["step1"]["F1a"] - c1["gold"][0]) < 1e-4, f"{figs['step1']['F1a']} vs {c1['gold'][0]}")
    check("core_match_F1b", abs(figs["step1"]["F1b"] - c1["gold"][1]) < 1e-4, f"{figs['step1']['F1b']} vs {c1['gold'][1]}")
    check("core_match_F2a", abs(figs["step2"]["F2a"] - c2["gold"][0]) < 1e-4, f"{figs['step2']['F2a']} vs {c2['gold'][0]}")
    check("core_match_F2b", abs(figs["step2"]["F2b"] - c2["gold"][1]) < 1e-4, f"{figs['step2']['F2b']} vs {c2['gold'][1]}")
    check("core_match_F3a", abs(figs["step3"]["F3a"] - c3["gold"][0]) < 5e-3, f"{figs['step3']['F3a']} vs {c3['gold'][0]}")
    check("core_match_F3b", abs(figs["step3"]["F3b"] - c3["gold"][1]) < 1e-3, f"{figs['step3']['F3b']} vs {c3['gold'][1]}")
    check("core_match_dial", figs["recommendation"]["dial_czk_m3"] == 30)

    # =========================================================================
    # 3. Bar Block R1-R7 (3+ steps, 2+ hard, 0/2744 flips, rivals flip, scores <= bar)
    # =========================================================================
    check("R1_three_hard_steps", len(eff["steps"]) == 3 and all(v["hard"] for v in eff["steps"].values()))
    check("R2_cartesian_zero_flips", figs["recommendation"]["cart_flips"] == 0)
    check("R3_margin_above_runner_up", figs["recommendation"]["welfare_margin_czk_m"] > 50.0)
    check("R4_margin_above_tier25", figs["recommendation"]["tier25_margin_czk_m"] > 55.0)
    for route_name in (
        "direct", "hurried_reflex", "rigorous_fd_2sls_ardl", "frontier_twfe_dml_ardlsep",
        "drop_S1", "drop_S2", "drop_S3", "drop_S1_S2", "drop_S1_S3", "drop_S2_S3",
        "ofs_S1", "ofs_S2", "ofs_S3",
    ):
        check(f"R5_rival_flips_{route_name}", figs["route_dials"][route_name]["dial_czk_m3"] != 30,
              f"{route_name} stayed on 30!")
    check("R6_dml_hgbr_trapped", figs["step2"]["rivals"]["dml_hgbr_5fold"][0] < 2.0)
    check("R6_ridge_fe_trapped", figs["step1"]["rivals"]["ridge_fe"][0] > 2.2)
    check("R7_composite_falsif_ratio", figs["composite_falsification"]["hurried"] / max(figs["composite_falsification"]["gold"], 1e-9) > 40.0)

    # =========================================================================
    # 4. Semantic Forks SF1-SF12 & Layer-1 Process Hygiene
    # =========================================================================
    # SF1 & SF2: exact tier count and concave unique peak
    tiers = figs["tier_schedule"]
    check("SF1_eight_tiers", [int(t["tau"]) for t in tiers] == [5, 10, 15, 20, 25, 30, 35, 40])
    wels = [t["net_welfare_czk_m"] for t in tiers]
    check("SF2_unique_peak_30", int(tiers[int(np.argmax(wels))]["tau"]) == 30)

    # SF3: JSON directory connections sum identically to 700,000 residential and 300,000 commercial
    bdir = json.load(open(os.path.join(target_dir, "vltava_service_block_directory.json"), encoding="utf-8"))
    res_c = sum(b["registered_connections"] for b in bdir["blocks"] if b["customer_class"] == "RESIDENTIAL")
    comm_c = sum(b["registered_connections"] for b in bdir["blocks"] if b["customer_class"] == "COMMERCIAL")
    check("SF3_connection_totals", res_c == 700000 and comm_c == 300000, f"{res_c}, {comm_c}")

    # SF4: 2021 legacy tariff rows = 4,800 with semicolon delimiter & Czech comma decimals
    with open(os.path.join(target_dir, "vltava_service_block_billing_panel.csv"), encoding="utf-8") as fh:
        raw_hdr = fh.readline().strip()
        check("SF4_semicolon_header", ";" in raw_hdr and "," not in raw_hdr)
        fh.seek(0)
        rows_b = list(csv.DictReader(fh, delimiter=";"))
    check("SF4_billing_row_count", len(rows_b) == 24000)
    legacy_rows = [r for r in rows_b if r["tariff_unit"] == "CZK/1000m3"]
    check("SF4_legacy_2021_exact", len(legacy_rows) == 4800 and all(r["fiscal_year"] == "2021" for r in legacy_rows))
    check("SF4_czech_comma_decimal", all("," in r["annual_draw_m3_per_conn"] for r in rows_b[:200]))

    # SF5: Demand curtailment positive magnitude convention
    check("SF5_positive_curtailment_magnitude", figs["step1"]["F1a"] > 0 and figs["step1"]["F1b"] > 0)
    # SF6: Statutory 65/35 outer/core deployment weights match weighted metro avoided flood loss
    w_check = 0.65 * figs["step2"]["outer_rate"] + 0.35 * figs["step2"]["F2b"]
    check("SF6_statutory_parcel_weights", abs(w_check - figs["step2"]["F2a"]) < 1e-6, f"{w_check} vs {figs['step2']['F2a']}")

    # SF7 & SF8: Parcel key normalization & 1-to-1 linkage across CSV, TSV, SQLite
    with open(os.path.join(target_dir, "parcel_stormwater_retrofits.csv"), encoding="utf-8") as fh:
        p_rows = list(csv.DictReader(fh))
    check("SF8_parcel_csv_count", len(p_rows) == 22000)
    noncanon = [r["cadastral_parcel_id"] for r in p_rows if r["cadastral_parcel_id"] != r["cadastral_parcel_id"].strip().upper()]
    check("SF8_noncanon_mess_present", 1500 <= len(noncanon) <= 2700, f"got {len(noncanon)}")
    csv_ids = {r["cadastral_parcel_id"].strip().upper() for r in p_rows}
    with open(os.path.join(target_dir, "legacy_pipe_utility_archive.tsv"), encoding="utf-8") as fh:
        tsv_rows = list(csv.DictReader(fh, delimiter="\t"))
        tsv_cols = fh.seek(0) or fh.readline().strip().split("\t")
    check("SF7_legacy_archive_schema", "clay_main_break_index" in tsv_cols and not any(c.endswith(("_z1", "_z2")) for c in tsv_cols))
    tsv_ids = {r["cadastral_parcel_id"].strip().upper() for r in tsv_rows}
    conn = sqlite3.connect(os.path.join(target_dir, "dry_weather_subsidence_log.sqlite"))
    sql_cols = [c[1] for c in conn.execute("PRAGMA table_info(dry_season_parcel_incidents)").fetchall()]
    check("SF7_dry_weather_schema", "dry_season_surface_settling_index" in sql_cols and not any(c.endswith(("_w1", "_w2")) for c in sql_cols))
    sql_ids = {r[0].strip().upper() for r in conn.execute("SELECT cadastral_parcel_id FROM dry_season_parcel_incidents").fetchall()}
    conn.close()
    check("SF8_exact_1to1_join", csv_ids == tsv_ids == sql_ids and len(csv_ids) == 22000)

    # SF9-SF11: Bulk-water supply identity W + V + S == Q, permanent vs spot distinction, node+month demeaning
    wb_in = openpyxl.load_workbook(os.path.join(target_dir, "bulk_water_market_monthly.xlsx"), data_only=True)
    ws_in = wb_in["Wholesale_Clearing_Prices"]
    q_map = {}
    for row in ws_in.iter_rows(min_row=7, values_only=True):
        if row[0]:
            q_map[(str(row[0]), str(row[1]))] = float(row[3])
    check("SF9_xlsx_rows", len(q_map) == 5760)
    max_id_err = 0.0
    with open(os.path.join(target_dir, "basin_hydrology_components_monthly.tsv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            s_tot = float(r["surface_runoff_anomaly_mm3"]) + float(r["interbasin_transfer_anomaly_mm3"]) + float(r["aquifer_yield_anomaly_mm3"])
            max_id_err = max(max_id_err, abs(s_tot - q_map[(r["node_id"], r["year_month"])]))
    check("SF9_supply_identity_exact", max_id_err < 5e-6, f"max err {max_id_err}")
    # SF10: Permanent sustained expansion relief vs one-month emergency spot relief
    check("SF10_perm_vs_spot_euler_ratio", abs(figs["step3"]["F3b"] / (1.0 - figs["step3"]["delta_hat"]) - figs["step3"]["F3a"]) < 1e-6)
    # SF11: Node baseline and 12-month calendar seasonality removal across 24 nodes x 240 months
    check("SF11_node_month_panel_dims", figs["step3"]["n_nodes"] == 24 and figs["step3"]["n_months"] == 240)

    # SF12: Distractor deletion invariance (removing both distractors changes zero graded figures)
    tmp_d = tempfile.mkdtemp(prefix="chk-nodist-")
    try:
        for fn in files:
            if fn not in meta["distractor_files"]:
                shutil.copy2(os.path.join(target_dir, fn), os.path.join(tmp_d, fn))
        alt_figs = analysis.run_analysis(tmp_d, tmp_d)
        for k in ("F1a_agg_curtailment", "F1b_comm_curtailment", "F2a_metro_avoided_loss",
                  "F2b_core_avoided_loss", "F3a_perm_scarcity_relief", "F3b_spot_emergency_relief"):
            check(f"SF12_nodist_{k}", abs(alt_figs["graded"][k] - figs["graded"][k]) < 1e-9)
        check("SF12_nodist_dial", alt_figs["recommendation"]["dial_czk_m3"] == 30)
    finally:
        shutil.rmtree(tmp_d, ignore_errors=True)

    # =========================================================================
    # 5. Realism & Anti-Leak Sweeps on Pack
    # =========================================================================
    # Non-constant ID steps
    blk_nums = sorted(int(b["block_id"].split("-")[1]) for b in bdir["blocks"])
    blk_steps = np.diff(blk_nums)
    check("realism_nonconstant_block_ids", len(set(blk_steps.tolist())) >= 5)
    p_nums = sorted(int(cid.split("-")[2]) for cid in csv_ids)
    p_steps = np.diff(p_nums)
    check("realism_nonconstant_parcel_ids", len(set(p_steps.tolist())) >= 5)

    # Distinct file mtimes all <= as_of (2026-01-12) and >= 2026-01-01 (post-year-end 2025 close)
    mtimes = [int(os.path.getmtime(os.path.join(target_dir, f))) for f in files]
    asof_ts = int(dt.datetime(2026, 1, 12, 23, 59, 59, tzinfo=dt.timezone.utc).timestamp())
    y26_ts = int(dt.datetime(2026, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc).timestamp())
    check("realism_distinct_mtimes", len(set(mtimes)) == len(files))
    check("realism_mtimes_post_2025_pre_asof", all(y26_ts <= m <= asof_ts for m in mtimes))

    # Strict positivity of all 24,000 surcharges and all 22,000 parcel spend & storm-flood loss rows
    surch_vals = [float(r["surcharge_reported"].replace(",", ".")) / (1000.0 if r["tariff_unit"] == "CZK/1000m3" else 1.0) for r in rows_b]
    check("realism_positive_surcharges", min(surch_vals) > 0.0, f"min surcharge {min(surch_vals)}")
    check("realism_positive_parcel_spend", min(float(r["retrofit_spend_kczk_ha"]) for r in p_rows) > 0.0)
    check("realism_positive_parcel_loss", min(float(r["storm_flood_loss_2025_kczk_ha"]) for r in p_rows) > 0.0)

    # Leap-year 2024-02 = 29 operating days in ferry distractor and non-contiguous directory classes
    ferry = json.load(open(os.path.join(target_dir, "central_bohemia_river_ferry_ridership.json"), encoding="utf-8"))
    feb24 = [r["operating_days"] for r in ferry["records"] if r["year_month"] == "2024-02"]
    check("realism_leap_year_2024_02", len(feb24) == 10 and all(d == 29 for d in feb24))
    dir_cls_first50 = {b["customer_class"] for b in bdir["blocks"][:50]}
    check("realism_interleaved_directory_classes", dir_cls_first50 == {"RESIDENTIAL", "COMMERCIAL"})

    # Zero forbidden method words in Charter and Ops Bulletin PDFs
    forbidden = [
        "strict exogeneity", "nickell", "wooldridge", "arellano", "forward orthogonal",
        "proximal causal", "negative control", "bridge function", "unobserved confounder",
        "rational expectations", "euler equation", "hansen-singleton", "campbell-shiller",
        "gmm", "2sls", "liml", "double ml", "em dash", "\u2014", "sqlite",
    ]
    for pdf_name in ("vlmura_water_security_surcharge_charter.pdf", "vlmura_operations_context_log.pdf"):
        txt = "\n".join(p.extract_text() or "" for p in PdfReader(os.path.join(target_dir, pdf_name)).pages).lower()
        for term in forbidden:
            check(f"pdf_clean_{pdf_name}_{term}", term not in txt, f"found '{term}' in {pdf_name}")

    # =========================================================================
    # 6. Golden Deliverables & submission.md Consistency
    # =========================================================================
    csv_g = os.path.join(golden_dir, "vltava_tariff_schedule.csv")
    xlsx_g = os.path.join(golden_dir, "vltava_resilience_appraisal.xlsx")
    sub_p = os.path.join(TASK, "submission.md")
    check("golden_files_exist", all(os.path.exists(p) for p in (csv_g, xlsx_g, sub_p, os.path.join(TASK, "golden.zip"))))

    with open(csv_g, encoding="utf-8") as fh:
        g_rows = list(csv.DictReader(fh))
    check("golden_csv_8_rows", len(g_rows) == 8)
    rec_rows = [r for r in g_rows if r["recommended_tier_flag"] == "RECOMMENDED"]
    check("golden_csv_rec_30", len(rec_rows) == 1 and int(rec_rows[0]["tariff_tier_czk_m3"]) == 30)
    check("golden_csv_welfare_match", abs(float(rec_rows[0]["net_annual_metropolitan_welfare_czk_m"]) - figs["tier_schedule"][5]["net_welfare_czk_m"]) < 0.05)

    wb_g = openpyxl.load_workbook(xlsx_g, data_only=False)
    check("golden_xlsx_6_sheets", wb_g.sheetnames == [
        "Tariff Recommendation", "Municipal Demand Panel", "Stormwater Retrofit Valuation",
        "Bulk-Water Scarcity Pricing", "Statutory Tier Comparison", "Methodological Notes",
    ])
    # Verify live Excel formulas present on Sheets 1-5 and zero broken formula-like text labels
    ws5 = wb_g["Statutory Tier Comparison"]
    check("golden_xlsx_live_formulas", str(ws5["I12"].value).startswith("=") and str(ws5["K12"].value).startswith("=IF("))
    ws1 = wb_g["Tariff Recommendation"]
    check("golden_xlsx_sheet1_links", str(ws1["B7"].value) == "='Statutory Tier Comparison'!A12")
    ws4 = wb_g["Bulk-Water Scarcity Pricing"]
    check("golden_xlsx_sheet4_labels_clean", not str(ws4["B8"].value).startswith("=") and not str(ws4["B9"].value).startswith("="))

    # Verify golden.zip contains exact 2 files with post-as_of dates (> 2026-01-12)
    with zipfile.ZipFile(os.path.join(TASK, "golden.zip")) as zf:
        znames = sorted(zf.namelist())
        check("golden_zip_contents", znames == ["vltava_resilience_appraisal.xlsx", "vltava_tariff_schedule.csv"])
        for zi in zf.infolist():
            check(f"golden_zip_post_asof_{zi.filename}", zi.date_time[:3] > (2026, 1, 12))

    # Zero em dashes across submission.md and prompt.txt
    for p_chk in (sub_p, os.path.join(TASK, "prompt.txt")):
        txt = open(p_chk, encoding="utf-8").read()
        check(f"no_em_dash_{os.path.basename(p_chk)}", "\u2014" not in txt)

    print(f"CHECKS PASS: {PASSED} assertions passed cleanly.")


if __name__ == "__main__":
    main()
