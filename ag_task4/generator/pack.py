#!/usr/bin/env python3
"""Write the complete 12-file input pack for ag_task4 (architecture v3) into an output directory.

10 usable files across 6 domain-authentic formats (.pdf, .sqlite, .csv, .xlsx, .json, .tsv)
plus 2 unlabelled non-CSV urban-planning distractors (.json, .tsv), all deterministically
byte-identical across rebuilds with distinct pre-as-of file timestamps.
"""
import csv
import datetime as dt
import json
import os
import sqlite3
import sys

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402
from docs import build_capacity_report_pdf, build_framework_pdf  # noqa: E402
from sim import AS_OF_DATE, NACE_SECTORS, ORG_NAME, PERSONAS, STEP2_EVAL  # noqa: E402


def _fmt_eu(val, dec=6):
    """Format a float with European comma decimal separator."""
    return f"{float(val):.{dec}f}".replace(".", ",")


def _write_mobility_sqlite(out_dir, s1):
    db_path = os.path.join(out_dir, "deltalijn_mobility_network.sqlite")
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.executescript(
        """
        PRAGMA page_size = 4096;
        PRAGMA journal_mode = DELETE;
        CREATE TABLE employment_hubs (
            hub_id TEXT PRIMARY KEY,
            hub_name TEXT NOT NULL,
            hub_cluster TEXT NOT NULL,
            rd_x_km REAL NOT NULL,
            rd_y_km REAL NOT NULL,
            commuters_daily_2025 INTEGER NOT NULL
        );
        CREATE TABLE residential_wards (
            ward_id TEXT PRIMARY KEY,
            ward_name TEXT NOT NULL,
            ward_zone TEXT NOT NULL,
            rd_x_km REAL NOT NULL,
            rd_y_km REAL NOT NULL
        );
        CREATE TABLE commuting_od_flows_2025 (
            hub_id TEXT NOT NULL,
            ward_id TEXT NOT NULL,
            daily_commuters_2025 INTEGER NOT NULL,
            PRIMARY KEY (hub_id, ward_id),
            FOREIGN KEY (hub_id) REFERENCES employment_hubs(hub_id),
            FOREIGN KEY (ward_id) REFERENCES residential_wards(ward_id)
        );
        CREATE TABLE peak_travel_times_2025_2030 (
            hub_id TEXT NOT NULL,
            ward_id TEXT NOT NULL,
            tau_peak_min_2025 REAL NOT NULL,
            tau_peak_min_2030 REAL NOT NULL,
            tau_offpeak_road_min_2025 REAL NOT NULL,
            PRIMARY KEY (hub_id, ward_id),
            FOREIGN KEY (hub_id) REFERENCES employment_hubs(hub_id),
            FOREIGN KEY (ward_id) REFERENCES residential_wards(ward_id)
        );
        CREATE TABLE historical_commuting_2022 (
            hub_id TEXT NOT NULL,
            ward_id TEXT NOT NULL,
            daily_commuters_2022 INTEGER NOT NULL,
            tau_peak_min_2022 REAL NOT NULL,
            upgraded_2022_2025 INTEGER NOT NULL,
            PRIMARY KEY (hub_id, ward_id),
            FOREIGN KEY (hub_id) REFERENCES employment_hubs(hub_id),
            FOREIGN KEY (ward_id) REFERENCES residential_wards(ward_id)
        );
        """
    )

    hub_rows = [
        (
            s1["hub_ids"][m],
            s1["hub_names"][m],
            s1["hub_clusters"][m],
            float(s1["hub_rd_x"][m]),
            float(s1["hub_rd_y"][m]),
            int(s1["W_hub"][m]),
        )
        for m in s1["hub_order"]
    ]
    cur.executemany("INSERT INTO employment_hubs VALUES (?, ?, ?, ?, ?, ?)", hub_rows)

    ward_rows = [
        (
            s1["ward_ids"][j],
            s1["ward_names"][j],
            s1["ward_zones"][j],
            float(s1["res_rd_x"][j]),
            float(s1["res_rd_y"][j]),
        )
        for j in s1["ward_order"]
    ]
    cur.executemany("INSERT INTO residential_wards VALUES (?, ?, ?, ?, ?)", ward_rows)

    od_rows = []
    tt_rows = []
    hist_rows = []
    for m in s1["hub_order"]:
        hid = s1["hub_ids"][m]
        for j in s1["ward_order"]:
            wid = s1["ward_ids"][j]
            od_rows.append((hid, wid, int(s1["T_obs"][m, j])))
            tt_rows.append((
                hid,
                wid,
                round(float(s1["tau"][m, j]), 6),
                round(float(s1["tau_2030"][m, j]), 6),
                round(float(s1["tau_offpeak_road"][m, j]), 4),
            ))
            hist_rows.append((
                hid,
                wid,
                int(s1["T_obs_2022"][m, j]),
                round(float(s1["tau_2022"][m, j]), 6),
                int(s1["upgraded_2022_2025"][m, j]),
            ))
    cur.executemany("INSERT INTO commuting_od_flows_2025 VALUES (?, ?, ?)", od_rows)
    cur.executemany("INSERT INTO peak_travel_times_2025_2030 VALUES (?, ?, ?, ?, ?)", tt_rows)
    cur.executemany("INSERT INTO historical_commuting_2022 VALUES (?, ?, ?, ?, ?)", hist_rows)

    conn.commit()
    cur.execute("VACUUM")
    conn.close()


def _write_parcel_sales_csv(out_dir, s2):
    """LARGE messy CSV #1: 20,000 mixed-use parcel sales, semicolon-delimited, European comma decimals, pre-2021 ares."""
    path = os.path.join(out_dir, "zuid_holland_mixed_use_parcel_sales.csv")
    header = [
        "parcel_id", "sale_date", "sale_quarter", "district_name", "winning_sector",
        "unit_code", "parcel_area_reported", "clearing_price_reported",
        "log_access_index", "lot_frontage_std", "fiber_trunk_grade",
        "freight_bay_clearance", "park_school_frontage", "notary_memo",
    ]
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";", lineterminator="\n")
        w.writerow(header)
        for idx in s2["row_order"]:
            i = int(idx)
            w.writerow([
                s2["parcel_ids"][i],
                s2["sale_dates"][i],
                s2["sale_quarters"][i],
                s2["districts"][i],
                str(s2["winning_sector"][i]),
                str(s2["unit_codes"][i]),
                _fmt_eu(s2["area_reported"][i], 2),
                _fmt_eu(s2["price_reported"][i], 4),
                _fmt_eu(s2["A"][i], 6),
                _fmt_eu(s2["X"][i], 6),
                _fmt_eu(s2["Z0"][i], 6),
                _fmt_eu(s2["Z1"][i], 6),
                _fmt_eu(s2["Z2"][i], 6),
                s2["notary_memos"][i],
            ])


def _write_subzone_panel_csv(out_dir, s3):
    """LARGE messy CSV #2: 19,200 DEFINITIVE + ~3,860 superseded PROVISIONAL CBS vintage rows."""
    path = os.path.join(out_dir, "regional_subzone_sector_output_panel.csv")
    header = [
        "record_ref", "subzone_id", "quarter", "nace_code",
        "release_vintage", "revision_seq", "published_date", "output_growth_idx",
    ]
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=",", lineterminator="\n")
        w.writerow(header)
        for row in s3["panel_rows"]:
            w.writerow([
                row[0], row[1], row[2], row[3], row[4], row[5], row[6], f"{row[7]:.6f}",
            ])


def _write_cbs_io_xlsx(out_dir, s3):
    """Multi-sheet agency workbook with Eurostat metadata banner rows and live accounting formulas."""
    path = os.path.join(out_dir, "cbs_national_io_and_accounts.xlsx")
    wb = openpyxl.Workbook()

    navy_fill = PatternFill("solid", fgColor="16324F")
    sub_fill = PatternFill("solid", fgColor="E9EFF5")
    tot_fill = PatternFill("solid", fgColor="F2F4F7")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    title_font = Font(name="Calibri", size=12, bold=True, color="16324F")
    meta_font = Font(name="Calibri", size=9, italic=True, color="44546A")
    bold_font = Font(name="Calibri", size=10, bold=True, color="111111")
    body_font = Font(name="Calibri", size=10, color="111111")
    thin = Side(style="thin", color="C5CFD9")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    codes = [sec[0] for sec in NACE_SECTORS]
    names = [sec[1] for sec in NACE_SECTORS]
    K = s3["K"]

    # Sheet 1: NACE_Tech_Matrix_A
    ws1 = wb.active
    ws1.title = "NACE_Tech_Matrix_A"
    ws1["A1"] = "Statistics Netherlands (CBS) / Eurostat ESA 2010 National Supply-Use Technical Matrix"
    ws1["A1"].font = title_font
    ws1["A2"] = "Series: NL-ESA2010-IO-8S  |  Reference Basis: 2025 Constant Basic Prices  |  Cutoff: 2025-12-31"
    ws1["A2"].font = meta_font
    ws1["A3"] = "Rows indicate supplying NACE industry group (i); columns indicate purchasing NACE industry group (j)."
    ws1["A3"].font = meta_font

    hdr1 = ["NACE_Code", "Industry_Group_Name"] + codes
    for c_i, h in enumerate(hdr1, 1):
        cell = ws1.cell(row=5, column=c_i, value=h)
        cell.font = hdr_font
        cell.fill = navy_fill
        cell.alignment = Alignment(horizontal="center" if c_i > 2 else "left", vertical="center")
        cell.border = bdr

    for r_i in range(K):
        row_num = 6 + r_i
        c1 = ws1.cell(row=row_num, column=1, value=codes[r_i])
        c2 = ws1.cell(row=row_num, column=2, value=names[r_i])
        c1.font = bold_font
        c2.font = body_font
        c1.border = bdr
        c2.border = bdr
        for c_j in range(K):
            cell = ws1.cell(row=row_num, column=3 + c_j, value=round(float(s3["A_nat"][r_i, c_j]), 4))
            cell.font = body_font
            cell.number_format = "0.0000"
            cell.alignment = Alignment(horizontal="right")
            cell.border = bdr

    # Intermediate input sum row & value added share row (exact live Excel formulas)
    row_int = 6 + K
    row_va = 7 + K
    ws1.cell(row=row_int, column=1, value="INT_SUM").font = bold_font
    ws1.cell(row=row_int, column=2, value="Total Intermediate Input Share (Column Sum)").font = bold_font
    ws1.cell(row=row_va, column=1, value="VA_SHARE").font = bold_font
    ws1.cell(row=row_va, column=2, value="Gross Value Added Share (v_nat = 1 - INT_SUM)").font = bold_font
    for r_x in (row_int, row_va):
        for c_k in range(1, 3 + K):
            ws1.cell(row=r_x, column=c_k).fill = tot_fill if r_x == row_int else sub_fill
            ws1.cell(row=r_x, column=c_k).border = bdr
    for c_j in range(K):
        col_let = get_column_letter(3 + c_j)
        ci = ws1.cell(row=row_int, column=3 + c_j, value=f"=SUM({col_let}6:{col_let}{5 + K})")
        ci.font = bold_font
        ci.number_format = "0.0000"
        ci.alignment = Alignment(horizontal="right")
        cv = ws1.cell(row=row_va, column=3 + c_j, value=f"=1-{col_let}{row_int}")
        cv.font = bold_font
        cv.number_format = "0.0000"
        cv.alignment = Alignment(horizontal="right")

    ws1.freeze_panes = "C6"
    ws1.column_dimensions["A"].width = 18
    ws1.column_dimensions["B"].width = 48
    for c_j in range(K):
        ws1.column_dimensions[get_column_letter(3 + c_j)].width = 16

    # Sheet 2: ZuidHolland_Employment_LQ
    ws2 = wb.create_sheet("ZuidHolland_Employment_LQ")
    ws2["A1"] = "Provincie Zuid-Holland vs Netherlands Employment Structure and Location Quotients (2025)"
    ws2["A1"].font = title_font
    ws2["A2"] = "Source: CBS Arbeidsrekeningen Regional Tables  |  As of 2025-12-31  |  Units: Thousand FTE"
    ws2["A2"].font = meta_font

    hdr2 = [
        "NACE_Code", "Industry_Group_Name", "ZuidHolland_FTE_k",
        "Netherlands_FTE_k", "ZH_Employment_Share", "NL_Employment_Share", "Location_Quotient_LQ",
    ]
    for c_i, h in enumerate(hdr2, 1):
        cell = ws2.cell(row=4, column=c_i, value=h)
        cell.font = hdr_font
        cell.fill = navy_fill
        cell.alignment = Alignment(horizontal="center" if c_i > 2 else "left")
        cell.border = bdr

    tot_row2 = 5 + K + 1  # row 14 (rows 5..12 = 8 NACE, row 13 = Other, row 14 = Total)
    for r_i in range(K):
        rn = 5 + r_i
        ws2.cell(row=rn, column=1, value=codes[r_i]).font = bold_font
        ws2.cell(row=rn, column=2, value=names[r_i]).font = body_font
        c_zh = ws2.cell(row=rn, column=3, value=round(float(s3["zh_fte_8"][r_i]), 4))
        c_nl = ws2.cell(row=rn, column=4, value=round(float(s3["nl_fte_8"][r_i]), 4))
        c_zs = ws2.cell(row=rn, column=5, value=f"=C{rn}/$C${tot_row2}")
        c_ns = ws2.cell(row=rn, column=6, value=f"=D{rn}/$D${tot_row2}")
        c_lq = ws2.cell(row=rn, column=7, value=f"=E{rn}/F{rn}")
        for ci, fmt in [(c_zh, "#,##0.00"), (c_nl, "#,##0.00"), (c_zs, "0.0000"), (c_ns, "0.0000"), (c_lq, "0.0000")]:
            ci.font = body_font
            ci.number_format = fmt
            ci.alignment = Alignment(horizontal="right")
        for ck in range(1, 8):
            ws2.cell(row=rn, column=ck).border = bdr

    # Residual other economy row (closes regional share to exact 0.2200)
    r_oth = 5 + K
    ws2.cell(row=r_oth, column=1, value="OTHER_NACE").font = body_font
    ws2.cell(row=r_oth, column=2, value="All Other Economy Sectors (Agriculture, Public, Health, Education)").font = body_font
    ws2.cell(row=r_oth, column=3, value=round(float(s3["zh_fte_other"]), 4)).number_format = "#,##0.00"
    ws2.cell(row=r_oth, column=4, value=round(float(s3["nl_fte_other"]), 4)).number_format = "#,##0.00"
    ws2.cell(row=r_oth, column=5, value=f"=C{r_oth}/$C${tot_row2}").number_format = "0.0000"
    ws2.cell(row=r_oth, column=6, value=f"=D{r_oth}/$D${tot_row2}").number_format = "0.0000"
    ws2.cell(row=r_oth, column=7, value=f"=E{r_oth}/F{r_oth}").number_format = "0.0000"
    for ck in range(1, 8):
        ws2.cell(row=r_oth, column=ck).font = body_font
        ws2.cell(row=r_oth, column=ck).border = bdr
        if ck >= 3:
            ws2.cell(row=r_oth, column=ck).alignment = Alignment(horizontal="right")

    # Total Economy row
    ws2.cell(row=tot_row2, column=1, value="TOTAL_ECON").font = bold_font
    ws2.cell(row=tot_row2, column=2, value="Total Economy (All NACE Sectors)").font = bold_font
    ws2.cell(row=tot_row2, column=3, value=f"=SUM(C5:C{r_oth})").number_format = "#,##0.00"
    ws2.cell(row=tot_row2, column=4, value=f"=SUM(D5:D{r_oth})").number_format = "#,##0.00"
    ws2.cell(row=tot_row2, column=5, value=f"=SUM(E5:E{r_oth})").number_format = "0.0000"
    ws2.cell(row=tot_row2, column=6, value=f"=SUM(F5:F{r_oth})").number_format = "0.0000"
    ws2.cell(row=tot_row2, column=7, value=f"=C{tot_row2}/D{tot_row2}").number_format = "0.0000"
    for ck in range(1, 8):
        ws2.cell(row=tot_row2, column=ck).font = bold_font
        ws2.cell(row=tot_row2, column=ck).fill = sub_fill
        ws2.cell(row=tot_row2, column=ck).border = bdr
        if ck >= 3:
            ws2.cell(row=tot_row2, column=ck).alignment = Alignment(horizontal="right")
    ws2.cell(row=tot_row2 + 2, column=1, value="Note: Cell G14 reports overall Zuid-Holland share of national employment (E_reg / E_nat = 0.2200).").font = meta_font

    ws2.freeze_panes = "C5"
    for ci, w_col in enumerate([18, 50, 18, 18, 18, 18, 20], 1):
        ws2.column_dimensions[get_column_letter(ci)].width = w_col

    # Sheet 3: Deltalijn_Capital_Demand
    ws3 = wb.create_sheet("Deltalijn_Capital_Demand")
    ws3["A1"] = "Deltalijn 2027-2032 Direct Capital Expenditure Allocation by NACE Sector"
    ws3["A1"].font = title_font
    ws3["A2"] = "RSMSA Engineering Programme Baseline  |  EUR Millions (2025 Constant Prices)  |  Cutoff: 2025-12-31"
    ws3["A2"].font = meta_font

    hdr3 = ["NACE_Code", "Industry_Group_Name", "Direct_Capex_EUR_M", "Direct_Demand_Weight"]
    for c_i, h in enumerate(hdr3, 1):
        cell = ws3.cell(row=4, column=c_i, value=h)
        cell.font = hdr_font
        cell.fill = navy_fill
        cell.alignment = Alignment(horizontal="center" if c_i > 2 else "left")
        cell.border = bdr

    tot_row3 = 5 + K
    for r_i in range(K):
        rn = 5 + r_i
        ws3.cell(row=rn, column=1, value=codes[r_i]).font = bold_font
        ws3.cell(row=rn, column=2, value=names[r_i]).font = body_font
        c_cap = ws3.cell(row=rn, column=3, value=round(float(s3["capex_by_sector_m"][r_i]), 2))
        c_cap.font = body_font
        c_cap.number_format = "#,##0.00"
        c_cap.alignment = Alignment(horizontal="right")
        c_wt = ws3.cell(row=rn, column=4, value=f"=C{rn}/$C${tot_row3}")
        c_wt.font = body_font
        c_wt.number_format = "0.0000"
        c_wt.alignment = Alignment(horizontal="right")
        for ck in range(1, 5):
            ws3.cell(row=rn, column=ck).border = bdr

    ws3.cell(row=tot_row3, column=1, value="TOTAL").font = bold_font
    ws3.cell(row=tot_row3, column=2, value="Total Deltalijn Direct Capital Programme (2027-2032)").font = bold_font
    c_tc = ws3.cell(row=tot_row3, column=3, value=f"=SUM(C5:C{tot_row3 - 1})")
    c_tc.font = bold_font
    c_tc.number_format = "#,##0.00"
    c_tc.alignment = Alignment(horizontal="right")
    c_tw = ws3.cell(row=tot_row3, column=4, value=f"=SUM(D5:D{tot_row3 - 1})")
    c_tw.font = bold_font
    c_tw.number_format = "0.0000"
    c_tw.alignment = Alignment(horizontal="right")
    for ck in range(1, 5):
        ws3.cell(row=tot_row3, column=ck).fill = sub_fill
        ws3.cell(row=tot_row3, column=ck).border = bdr

    ws3.freeze_panes = "C5"
    for ci, w_col in enumerate([18, 50, 22, 22], 1):
        ws3.column_dimensions[get_column_letter(ci)].width = w_col

    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator=PERSONAS["io_lead"],
        last_by=PERSONAS["io_lead"],
        created="2025-12-08T09:14:00Z",
        modified="2025-12-15T14:22:00Z",
        excel=True,
        company="Centraal Bureau voor de Statistiek",
    )


def _write_json_and_tsv_files(out_dir, world):
    s3 = world["s3"]
    dist = world["distractors"]

    # 1. deltalijn_station_precinct_zoning_plan.json
    zoning_plan = {
        "document_ref": "RSMSA-TOD-SPEC-2025",
        "authority": ORG_NAME,
        "as_of": AS_OF_DATE,
        "currency": "EUR_2025_CONSTANT",
        "zoning_regime_scope": "exclusionary_single_use_station_precincts",
        "commercial_office_tod_evaluation": {
            "pre_rail_log_access_index": STEP2_EVAL["A_pre"],
            "post_rail_log_access_index": STEP2_EVAL["A_post"],
        },
        "residential_station_hub_evaluation": {
            "hub_log_access_index": STEP2_EVAL["A_hub"],
            "reference_lot_frontage_std": STEP2_EVAL["X_ref"],
            "reference_park_school_frontage": STEP2_EVAL["Z2_ref"],
        },
        "statutory_lvc_parameters": {
            "municipal_capture_rate_pct": 22.0,
            "upzoned_office_land_hectares": 48.5,
            "upzoned_residential_hub_hectares": 64.0,
        },
        "annual_capital_phasing_shares_2027_2032": {
            "2027": 0.09,
            "2028": 0.16,
            "2029": 0.23,
            "2030": 0.24,
            "2031": 0.18,
            "2032": 0.10,
        },
    }
    with open(os.path.join(out_dir, "deltalijn_station_precinct_zoning_plan.json"), "w", encoding="utf-8") as fh:
        json.dump(zoning_plan, fh, indent=2)
        fh.write("\n")

    # 2. deltalijn_engineering_cost_schedule.json
    eng_sched = {
        "document_ref": "RSMSA-ENG-COST-2025",
        "authority": ORG_NAME,
        "prepared_by": PERSONAS["engineer"],
        "as_of": AS_OF_DATE,
        "price_base": "EUR_MILLIONS_2025_CONSTANT",
        "corridor_mode_options": {
            "Band_0_Core_Rail_Spine_Only": {
                "total_capex_eur_m": 1180.0,
                "annual_spend_eur_m": {"2027": 118.0, "2028": 200.6, "2029": 283.2, "2030": 271.4, "2031": 188.8, "2032": 118.0},
                "outer_branch_scope": "Defer Outer Polder Branch; upgrade Rotterdam-Delft-Haaglanden core spine only",
            },
            "Band_1_Core_Rail_Plus_Express_BRT": {
                "total_capex_eur_m": 1450.0,
                "annual_spend_eur_m": {"2027": 130.5, "2028": 232.0, "2029": 333.5, "2030": 348.0, "2031": 261.0, "2032": 145.0},
                "outer_branch_scope": "Core rapid-rail spine plus dedicated grade-separated Outer Polder Express BRT feeder network",
            },
            "Band_2_Full_Dual_Branch_Heavy_Rail": {
                "total_capex_eur_m": 1920.0,
                "annual_spend_eur_m": {"2027": 172.8, "2028": 307.2, "2029": 441.6, "2030": 460.8, "2031": 345.6, "2032": 192.0},
                "outer_branch_scope": "Full heavy-rail double-track extension through all six Outer Polder Branch stations",
            },
        },
        "national_cofinancing_schedules": {
            "Band_0_Extended_8Yr_2027_2034": {"horizon_years": 8, "national_grant_share_pct": 45.0},
            "Band_1_Standard_6Yr_2027_2032": {"horizon_years": 6, "national_grant_share_pct": 55.0},
            "Band_2_Accelerated_4Yr_Bond_2027_2030": {"horizon_years": 4, "national_grant_share_pct": 65.0},
        },
    }
    with open(os.path.join(out_dir, "deltalijn_engineering_cost_schedule.json"), "w", encoding="utf-8") as fh:
        json.dump(eng_sched, fh, indent=2)
        fh.write("\n")

    # 3. nl_macro_business_cycle_index.tsv
    with open(os.path.join(out_dir, "nl_macro_business_cycle_index.tsv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["quarter", "release_date", "nl_macro_cycle_idx"])
        for q, rd, mv in zip(s3["quarters"], s3["macro_pub_dates"], s3["macro_q"]):
            w.writerow([q, rd, f"{float(mv):.6f}"])

    # 4. zuid_holland_subzone_directory.tsv
    with open(os.path.join(out_dir, "zuid_holland_subzone_directory.tsv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["subzone_id", "corop_code", "subzone_name", "province"])
        for sid, corop, sname in zip(s3["subzone_ids"], s3["subzone_corop"], s3["subzone_names"]):
            w.writerow([sid, corop, sname, "Zuid-Holland"])

    # 5. Distractor 1: provincial_cycling_counter_monthly.json
    with open(os.path.join(out_dir, "provincial_cycling_counter_monthly.json"), "w", encoding="utf-8") as fh:
        json.dump(dist["cycling"], fh, indent=2)
        fh.write("\n")

    # 6. Distractor 2: zuid_holland_heritage_monuments.tsv
    with open(os.path.join(out_dir, "zuid_holland_heritage_monuments.tsv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow([
            "monument_id", "municipality", "structure_class", "protection_grade",
            "year_built", "last_inspection_date", "annual_conservation_grant_eur",
        ])
        for row in dist["heritage_rows"]:
            w.writerow(list(row))


def write_pack(out_dir, world):
    """Write all 12 input pack files into out_dir with distinct authentic pre-as-of timestamps."""
    os.makedirs(out_dir, exist_ok=True)
    _write_mobility_sqlite(out_dir, world["s1"])
    _write_parcel_sales_csv(out_dir, world["s2"])
    _write_subzone_panel_csv(out_dir, world["s3"])
    _write_cbs_io_xlsx(out_dir, world["s3"])
    _write_json_and_tsv_files(out_dir, world)
    build_framework_pdf(out_dir)
    build_capacity_report_pdf(out_dir, world)

    # Assign distinct, realistic pre-as-of modification timestamps strictly >= each file's internal max record date
    utc = dt.timezone.utc
    fallback_stamps = {
        "zuid_holland_subzone_directory.tsv": dt.datetime(2025, 12, 4, 13, 19, 48, tzinfo=utc),
        "zuid_holland_heritage_monuments.tsv": dt.datetime(2025, 12, 9, 15, 37, 2, tzinfo=utc),
        "deltalijn_mobility_network.sqlite": dt.datetime(2025, 12, 16, 11, 34, 12, tzinfo=utc),
        "deltalijn_engineering_cost_schedule.json": dt.datetime(2025, 12, 17, 14, 5, 19, tzinfo=utc),
        "deltalijn_station_precinct_zoning_plan.json": dt.datetime(2025, 12, 18, 10, 21, 33, tzinfo=utc),
        "nl_macro_business_cycle_index.tsv": dt.datetime(2025, 12, 22, 9, 44, 27, tzinfo=utc),
        "provincial_cycling_counter_monthly.json": dt.datetime(2025, 12, 23, 8, 52, 11, tzinfo=utc),
        "regional_subzone_sector_output_panel.csv": dt.datetime(2025, 12, 24, 11, 12, 40, tzinfo=utc),
        "zuid_holland_mixed_use_parcel_sales.csv": dt.datetime(2025, 12, 29, 16, 48, 5, tzinfo=utc),
    }
    stamps = postprocess.own_mtimes(out_dir, fallback_stamps)
    return stamps
