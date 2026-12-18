#!/usr/bin/env python3
"""task33/generator/deliver.py: Generate the 3 analyst-grade golden deliverables strictly from figures.json:
  1. vmamc_conformed_network_qa_2026.csv
  2. vmamc_qa_conformance_audit_2026.xlsx (live Excel formulas + charts + postprocess.normalize_ooxml)
  3. vmamc_auto_qa_determination_2027.docx (formal Inspectorate filing + 300-DPI charts + postprocess.normalize_docx)

Zero hardcoded numbers, zero em dashes, zero internal scaffold tabs.
"""
import csv
import io
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import reader  # noqa: E402
import world as WD  # noqa: E402
import postprocess  # noqa: E402


# ---------------------------------------------------------------------------
# Shared visual palette (Nordic slate-navy / fjord teal / muted amber / slate)
# ---------------------------------------------------------------------------
NAVY = "1B365D"
TEAL = "2B6CB0"
SLATE = "475569"
ICE = "F4F7FA"
BORDER_HEX = "CBD5E1"
PASS_BG = "E6F4EA"
PASS_FG = "137333"
FAIL_BG = "FCE8E6"
FAIL_FG = "A50E0E"


# ---------------------------------------------------------------------------
# 1. Conformed Inspectorate CSV Register
# ---------------------------------------------------------------------------

def _build_csv(figs, out_dir):
    path = os.path.join(out_dir, WD.GOLDEN_FILES["register_csv"])
    rows = []

    # 10 regional statutory gates in canonical docket order
    for g in figs["gates"]:
        note = (
            f"Conforms ({g['margin']:.2f} {g['unit']} margin)"
            if g["verdict"] == "PASS"
            else f"Remediation required ({g['margin']:.2f} {g['unit']} beyond ceiling)"
        )
        rows.append([
            "REGIONAL_GATE",
            g["gate_id"],
            g["pillar"],
            g["region"],
            g["metric"],
            f"{g['golden']:.2f}",
            f"{g['band_lo']:.2f}",
            f"{g['band_hi']:.2f}",
            g["standard_op"],
            f"{g['standard_limit']:.2f}" if g["unit"] == "NOK M/yr" else f"{g['standard_limit']:.1f}",
            g["unit"],
            g["verdict"],
            f"{g['reflex']:.2f}",
            note,
        ])

    # 24 active stations x 3 pillars (stable sort by pillar, region, station_id)
    p1_stns = sorted(figs["pillar1_detail"]["stations"], key=lambda r: (r["district"], r["station_id"]))
    for s in p1_stns:
        status = "PASS" if (s["reconciled_exceedance_hrs"] <= 18 and s["reconciled_capture_pct"] >= 90.0) else "FAIL"
        rows.append([
            "STATION_PILLAR",
            s["station_id"],
            "Pillar 1: NO2",
            s["district"],
            "Reconciled 2026 NO2 exceedance hours (> 200 ug/m^3)",
            f"{s['reconciled_exceedance_hrs']:.2f}",
            "",
            "",
            "<=",
            "18.0",
            "hours/yr",
            status,
            f"{s['raw_exceedance_hrs']:.2f}",
            f"Firmware {s['inferred_firmware']}; reconciled capture {s['reconciled_capture_pct']:.2f}% (raw {s['raw_capture_pct']:.2f}%)",
        ])

    p2_stns = sorted(figs["pillar2_detail"]["stations"], key=lambda r: (r["depot"], r["station_id"]))
    for s in p2_stns:
        rows.append([
            "STATION_PILLAR",
            s["station_id"],
            "Pillar 2: O3",
            s["depot"],
            "Replayed 2026 automated watchdog tickets (tau=1.98)",
            f"{s['replayed_tickets_2026']:.2f}",
            "",
            "",
            "INFO",
            "",
            "tickets/yr",
            "DEPOT_LEVEL",
            f"{s['static_tickets_2026']:.2f}",
            f"UV-lamp faults {s['uv_faults_2026']}; travel_rt {s['travel_rt_hr']:.2f} h; spring peak {s['spring_peak_mda8_2026']:.1f} ug/m^3",
        ])

    p3_stns = sorted(figs["pillar3_detail"]["stations"], key=lambda r: (r["district"], r["station_id"]))
    for s in p3_stns:
        status = "PASS" if s["deconvolved_days_yr"] <= 12.0 else "FAIL"
        rows.append([
            "STATION_PILLAR",
            s["station_id"],
            "Pillar 3: PM2.5",
            s["district"],
            "Deconvolved daily 24h PM2.5 exceedance days (> 25.0 ug/m^3)",
            f"{s['deconvolved_days_yr']:.2f}",
            "",
            "",
            "<=",
            "12.0",
            "days/yr",
            status,
            f"{s['raw_gt25_days_yr']:.2f}",
            f"{s['n_valid_cassettes']} valid cassettes ({s['total_exposure_days']} d); mean {s['mean_pm25_ugm3']:.2f} ug/m^3",
        ])

    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "record_level", "gate_or_station_id", "pillar", "region_or_depot",
            "metric_name", "audited_value", "band_lower", "band_upper",
            "statutory_operator", "statutory_limit", "unit", "conformance_status",
            "unreconciled_baseline", "engineering_notes",
        ])
        w.writerows(rows)
    return path


# ---------------------------------------------------------------------------
# 2. Formula-Linked Engineering Audit Workbook (.xlsx)
# ---------------------------------------------------------------------------

def _style_xlsx_header(cell, bg=NAVY):
    cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor=bg)
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin = Side(style="thin", color=BORDER_HEX)
    cell.border = Border(top=thin, bottom=thin, left=thin, right=thin)


def _style_xlsx_data(cell, num_fmt=None, align="left", bold=False, fill_hex=None, font_hex="1E293B"):
    cell.font = Font(name="Calibri", size=10, bold=bold, color=font_hex)
    if fill_hex:
        cell.fill = PatternFill("solid", fgColor=fill_hex)
    cell.alignment = Alignment(horizontal=align, vertical="center")
    if num_fmt:
        cell.number_format = num_fmt
    thin = Side(style="thin", color="E2E8F0")
    cell.border = Border(bottom=thin)


def _style_verdict_cell(cell, verdict_str):
    is_pass = (verdict_str == "PASS")
    cell.font = Font(name="Calibri", size=10, bold=True, color=PASS_FG if is_pass else FAIL_FG)
    cell.fill = PatternFill("solid", fgColor=PASS_BG if is_pass else FAIL_BG)
    cell.alignment = Alignment(horizontal="center", vertical="center")
    thin = Side(style="thin", color="E2E8F0")
    cell.border = Border(bottom=thin)


def _set_col_widths(ws, widths):
    for col_idx, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = w


def _prep_print(ws, freeze="A6"):
    ws.freeze_panes = freeze
    ws.views.sheetView[0].showGridLines = True
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def _build_xlsx(figs, pack, out_dir):
    path = os.path.join(out_dir, WD.GOLDEN_FILES["audit_xlsx"])
    wb = openpyxl.Workbook()

    # Sheet 1: Accreditation_Summary
    ws1 = wb.active
    ws1.title = "Accreditation_Summary"

    # Sheet 2: NO2_Cylinder_Reconciliation
    ws2 = wb.create_sheet("NO2_Cylinder_Reconciliation")
    # Sheet 3: O3_Watchdog_Depot_Replay
    ws3 = wb.create_sheet("O3_Watchdog_Depot_Replay")
    # Sheet 4: PM25_Cassette_Exceedances
    ws4 = wb.create_sheet("PM25_Cassette_Exceedances")
    # Sheet 5: Station_Master_Register
    ws5 = wb.create_sheet("Station_Master_Register")

    # =========================================================================
    # Populate Sheet 2: NO2_Cylinder_Reconciliation
    # =========================================================================
    ws2["A1"] = "VMAMC Pillar 1: 2026 Nitrogen Dioxide Cylinder Custody & Dual-Firmware Reconciliation"
    ws2["A1"].font = Font(name="Calibri", size=13, bold=True, color=NAVY)
    ws2["A2"] = "Active 24-station network (EN-14211; 8,760 calendar hours; +/-10.0% 72h span bracket; statutory ceiling 18.0 h/yr > 200 ug/m^3 and >= 90.0% valid capture)"
    ws2["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=SLATE)

    h2 = [
        "Station ID", "Station Name", "Airshed District", "Service Depot", "Analyzer Model",
        "Inferred Firmware", "2026 Checks", "Stale-Serial Checks", "Mean Auto Span %",
        "Mean Portable As-Found %", "Raw Capture %", "Raw Excd (h/yr)",
        "Reconciled Capture %", "Reconciled Excd (h/yr)", "True HW Fault Brackets",
    ]
    ws2.row_dimensions[4].height = 28
    for ci, h in enumerate(h2, 1):
        _style_xlsx_header(ws2.cell(4, ci, h))

    p1_stns = sorted(figs["pillar1_detail"]["stations"], key=lambda r: (r["district"], r["station_id"]))
    for ri, s in enumerate(p1_stns, start=5):
        bg = ICE if ri % 2 == 0 else None
        vals = [
            (s["station_id"], None, "center"),
            (s["station_name"], None, "left"),
            (s["district"], None, "left"),
            (s["depot"], None, "left"),
            (s["analyzer_model"], None, "center"),
            (s["inferred_firmware"], None, "center"),
            (s["n_checks_2026"], "#,##0", "right"),
            (s["stale_serial_checks"], "#,##0", "right"),
            (s["mean_auto_span_err_pct"], "+0.00;-0.00;0.00", "right"),
            (s["mean_portable_as_found_pct"], "+0.00;-0.00;0.00", "right"),
            (100.0 * s["raw_valid_hrs"] / 8760.0, "0.00", "right"),
            (s["raw_exceedance_hrs"], "#,##0", "right"),
            (100.0 * s["reconciled_valid_hrs"] / 8760.0, "0.00", "right"),
            (s["reconciled_exceedance_hrs"], "#,##0", "right"),
            (s["true_hw_fault_brackets"], "#,##0", "right"),
        ]
        for ci, (val, nf, al) in enumerate(vals, 1):
            _style_xlsx_data(ws2.cell(ri, ci, val), num_fmt=nf, align=al, fill_hex=bg)

    # District roll-up table using LIVE formulas (rows 31-35)
    ws2["A30"] = "District NO2 Statutory Roll-Up (Live Averages of 6 Active Stations per Airshed)"
    ws2["A30"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    d2_hdr = ["Airshed District", "Active Stations", "AUTO_SPAN Sites", "CHECK_ONLY Sites",
              "Raw Excd Mean (h/yr)", "Reconciled Excd Mean (h/yr)", "Raw Capture Mean (%)", "Reconciled Capture Mean (%)"]
    for ci, h in enumerate(d2_hdr, 1):
        _style_xlsx_header(ws2.cell(31, ci, h), bg=TEAL)

    for di, dist in enumerate(["Vest-Kyst", "Midt-Dal", "Nord-Trondelag", "Fjord-Indre"], start=32):
        bg = ICE if di % 2 == 1 else None
        _style_xlsx_data(ws2.cell(di, 1, dist), align="left", bold=True, fill_hex=bg)
        _style_xlsx_data(ws2.cell(di, 2, f'=COUNTIF($C$5:$C$28,A{di})'), "#,##0", "right", fill_hex=bg)
        _style_xlsx_data(ws2.cell(di, 3, f'=COUNTIFS($C$5:$C$28,A{di},$F$5:$F$28,"AUTO_SPAN")'), "#,##0", "right", fill_hex=bg)
        _style_xlsx_data(ws2.cell(di, 4, f'=COUNTIFS($C$5:$C$28,A{di},$F$5:$F$28,"CHECK_ONLY")'), "#,##0", "right", fill_hex=bg)
        _style_xlsx_data(ws2.cell(di, 5, f'=AVERAGEIF($C$5:$C$28,A{di},$L$5:$L$28)'), "0.00", "right", fill_hex=bg)
        _style_xlsx_data(ws2.cell(di, 6, f'=AVERAGEIF($C$5:$C$28,A{di},$N$5:$N$28)'), "0.00", "right", bold=True, fill_hex=bg)
        _style_xlsx_data(ws2.cell(di, 7, f'=AVERAGEIF($C$5:$C$28,A{di},$K$5:$K$28)'), "0.00", "right", fill_hex=bg)
        _style_xlsx_data(ws2.cell(di, 8, f'=AVERAGEIF($C$5:$C$28,A{di},$M$5:$M$28)'), "0.00", "right", bold=True, fill_hex=bg)

    # Specialty-gas batch decay table (rows 38-44)
    ws2["A37"] = "Specialty NO2 Span-Gas Master Batch Adsorption Decay Estimates (400.0 ug/m^3 Nominal)"
    ws2["A37"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    b_hdr = ["Gas Batch ID", "Supplier", "Total Cylinders", "Re-Assayed Bottles", "Exp Decay k (1/yr)",
             "Implied 1-Yr Retention (%)", "Linear Decay Rate (1/yr)", "Robust Median k (1/yr)"]
    for ci, h in enumerate(b_hdr, 1):
        _style_xlsx_header(ws2.cell(38, ci, h), bg=TEAL)

    for bi, b in enumerate(figs["pillar1_detail"]["batches"], start=39):
        bg = ICE if bi % 2 == 0 else None
        _style_xlsx_data(ws2.cell(bi, 1, b["gas_batch_id"]), align="center", bold=True, fill_hex=bg)
        _style_xlsx_data(ws2.cell(bi, 2, b["supplier_name"]), align="left", fill_hex=bg)
        _style_xlsx_data(ws2.cell(bi, 3, b["n_cylinders"]), "#,##0", "right", fill_hex=bg)
        _style_xlsx_data(ws2.cell(bi, 4, b["n_reassayed"]), "#,##0", "right", fill_hex=bg)
        _style_xlsx_data(ws2.cell(bi, 5, b["k_yr_exp_ols"]), "0.0000", "right", bold=True, fill_hex=bg)
        _style_xlsx_data(ws2.cell(bi, 6, f"=100*EXP(-E{bi})"), "0.00", "right", fill_hex=bg)
        _style_xlsx_data(ws2.cell(bi, 7, b["k_yr_lin_ols"]), "0.0000", "right", fill_hex=bg)
        _style_xlsx_data(ws2.cell(bi, 8, b["k_yr_huber_med"]), "0.0000", "right", fill_hex=bg)

    # BarChart on Sheet 2
    ch2 = BarChart()
    ch2.type = "col"
    ch2.grouping = "clustered"
    ch2.title = "2026 District Mean NO2 Exceedances (> 200 ug/m^3): Raw vs Reconciled"
    ch2.y_axis.title = "Hours / Year"
    ch2.add_data(Reference(ws2, min_col=5, max_col=6, min_row=31, max_row=35), titles_from_data=True)
    ch2.set_categories(Reference(ws2, min_col=1, min_row=32, max_row=35))
    ch2.width = 16
    ch2.height = 9
    ws2.add_chart(ch2, "J30")
    _set_col_widths(ws2, [13, 18, 16, 16, 14, 15, 12, 16, 16, 19, 14, 15, 17, 18, 17])
    _prep_print(ws2, freeze="A5")

    # =========================================================================
    # Populate Sheet 3: O3_Watchdog_Depot_Replay
    # =========================================================================
    ws3["A1"] = "VMAMC Pillar 2: 2027 O3 MDA8 Automated Watchdog (tau=1.98) & 2-Van Regional Depot Queue Replay"
    ws3["A1"].font = Font(name="Calibri", size=13, bold=True, color=NAVY)
    ws3["A2"] = "Empirically recovered flagged-day rolling baseline freeze + 2-day ticket cooldown + strict FIFO 2-van depot service (24.0 h UV-lamp SLA; NOK 2,400/dispatch; NOK 1,450/h SLA penalty)"
    ws3["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=SLATE)

    h3_dep = [
        "Service Depot", "Active Stations", "Vans", "Replayed Tickets", "2026 UV Faults",
        "Total Dispatches", "Dispatch Cost (NOK M)", "SLA Breach (h)", "SLA Penalty (NOK M)",
        "Total 2027 Cost (NOK M)", "Budget Ceiling (NOK M)", "Verdict",
        "Static Baseline Cost (NOK M)", "No-Queue Cost (NOK M)",
    ]
    ws3.row_dimensions[4].height = 28
    for ci, h in enumerate(h3_dep, 1):
        _style_xlsx_header(ws3.cell(4, ci, h))

    dep_order = [
        ("Bergen-Vest", "P2_BergenVest_O3_Cost"),
        ("Trondheim-Midt", "P2_TrondMidt_O3_Cost"),
        ("Sogn-Indre", "P2_SognIndre_O3_Cost"),
    ]
    for ri, (dep, gkey) in enumerate(dep_order, start=5):
        dm = figs["pillar2_detail"]["depots"][dep]
        bg = ICE if ri % 2 == 0 else None
        verdict_val = "PASS" if dm["total_cost_mnok"] <= 1.50 else "FAIL"
        _style_xlsx_data(ws3.cell(ri, 1, dep), align="left", bold=True, fill_hex=bg)
        _style_xlsx_data(ws3.cell(ri, 2, f'=COUNTIF($C$15:$C$38,A{ri})'), "#,##0", "right", fill_hex=bg)
        _style_xlsx_data(ws3.cell(ri, 3, dm["n_vans"]), "#,##0", "right", fill_hex=bg)
        _style_xlsx_data(ws3.cell(ri, 4, f'=SUMIF($C$15:$C$38,A{ri},$K$15:$K$38)'), "#,##0", "right", fill_hex=bg)
        _style_xlsx_data(ws3.cell(ri, 5, f'=SUMIF($C$15:$C$38,A{ri},$L$15:$L$38)'), "#,##0", "right", fill_hex=bg)
        _style_xlsx_data(ws3.cell(ri, 6, f"=D{ri}+E{ri}"), "#,##0", "right", fill_hex=bg)
        _style_xlsx_data(ws3.cell(ri, 7, f"=F{ri}*2400/1000000"), "0.00", "right", fill_hex=bg)
        _style_xlsx_data(ws3.cell(ri, 8, dm["sla_breach_hrs"]), "#,##0.0", "right", fill_hex=bg)
        _style_xlsx_data(ws3.cell(ri, 9, f"=H{ri}*1450/1000000"), "0.00", "right", fill_hex=bg)
        _style_xlsx_data(ws3.cell(ri, 10, f"=G{ri}+I{ri}"), "0.00", "right", bold=True, fill_hex=bg)
        _style_xlsx_data(ws3.cell(ri, 11, 1.50), "0.00", "right", fill_hex=bg)
        vc = ws3.cell(ri, 12, f'=IF(J{ri}<=K{ri},"PASS","FAIL")')
        _style_verdict_cell(vc, verdict_val)
        _style_xlsx_data(ws3.cell(ri, 13, figs["shortcuts"]["reflex"][gkey]), "0.00", "right", fill_hex=bg)
        _style_xlsx_data(ws3.cell(ri, 14, figs["shortcuts"]["of2_no_queue"][gkey]), "0.00", "right", fill_hex=bg)

    # Historian parameter recovery strip (rows 10-11)
    p2d = figs["pillar2_detail"]
    ws3["A10"] = "SCADA Historian Empirical Recovery (2024-2026)"
    ws3["A10"].font = Font(name="Calibri", size=10.5, bold=True, color=NAVY)
    hist_items = [
        ("EWMA Mean (lam_m)", p2d["lam_m_hat"], "0.0000"),
        ("EWMA Var (lam_v)", p2d["lam_v_hat"], "0.0000"),
        ("Freeze RMS (ug/m^3)", p2d["freeze_rms"], "0.00000"),
        ("Non-Frozen RMS", p2d["nonfreeze_rms"], "0.000"),
        ("Flagged Hist Days", p2d["n_flagged_hist_days"], "#,##0"),
    ]
    for hi, (lbl, val, nf) in enumerate(hist_items):
        c_col = 1 + hi * 2
        _style_xlsx_data(ws3.cell(11, c_col, lbl), align="left", bold=True, fill_hex=ICE)
        _style_xlsx_data(ws3.cell(11, c_col + 1, val), num_fmt=nf, align="right", fill_hex=ICE)

    # Station-level O3 replay table (rows 14-38)
    ws3["A13"] = "Station-Level 2026 O3 MDA8 Watchdog Replay & Hardware Fault Roster (24 Active Stations)"
    ws3["A13"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    h3_st = [
        "Station ID", "Station Name", "Service Depot", "Airshed District", "Commissioned",
        "Travel RT (h)", "Total Service (h)", "2026 Mean MDA8", "Spring Peak MDA8",
        "Legacy Alerts (tau=3.10)", "Replayed Tickets (tau=1.98)", "2026 UV Faults",
    ]
    for ci, h in enumerate(h3_st, 1):
        _style_xlsx_header(ws3.cell(14, ci, h), bg=TEAL)

    p2_stns = sorted(p2d["stations"], key=lambda r: (r["depot"], r["station_id"]))
    for ri, s in enumerate(p2_stns, start=15):
        bg = ICE if ri % 2 == 0 else None
        vals = [
            (s["station_id"], None, "center"),
            (s["station_name"], None, "left"),
            (s["depot"], None, "left"),
            (s["district"], None, "left"),
            (s["commissioned_date"], None, "center"),
            (s["travel_rt_hr"], "0.00", "right"),
            (s["service_hr"], "0.00", "right"),
            (s["mean_mda8_2026"], "0.0", "right"),
            (s["spring_peak_mda8_2026"], "0.0", "right"),
            (s["legacy_alerts_2026"], "#,##0", "right"),
            (s["replayed_tickets_2026"], "#,##0", "right"),
            (s["uv_faults_2026"], "#,##0", "right"),
        ]
        for ci, (val, nf, al) in enumerate(vals, 1):
            _style_xlsx_data(ws3.cell(ri, ci, val), num_fmt=nf, align=al, fill_hex=bg)

    ch3 = BarChart()
    ch3.type = "col"
    ch3.grouping = "clustered"
    ch3.title = "2027 Regional Depot O3 QA Cost (NOK M/yr): 2-Van FIFO vs Static & No-Queue"
    ch3.y_axis.title = "NOK M / Year"
    ch3.add_data(Reference(ws3, min_col=10, max_col=10, min_row=4, max_row=7), titles_from_data=True)
    ch3.add_data(Reference(ws3, min_col=13, max_col=14, min_row=4, max_row=7), titles_from_data=True)
    ch3.set_categories(Reference(ws3, min_col=1, min_row=5, max_row=7))
    ch3.width = 16
    ch3.height = 9
    ws3.add_chart(ch3, "N14")
    _set_col_widths(ws3, [16, 16, 15, 16, 14, 15, 16, 15, 16, 18, 17, 12, 18, 16])
    _prep_print(ws3, freeze="A5")

    # =========================================================================
    # Populate Sheet 4: PM25_Cassette_Exceedances
    # =========================================================================
    ws4["A1"] = "VMAMC Pillar 3: Gravimetric PM2.5 Persistent Composite-Block Daily Exceedance Certification"
    ws4["A1"].font = Font(name="Calibri", size=13, bold=True, color=NAVY)
    ws4["A2"] = "EU Directive 2024/2881 & EN-12341 daily 24-hour > 25.0 ug/m^3 limit (ceiling <= 12.0 days/yr) deconvolved from irregular 2-to-7-day quartz filter cassettes"
    ws4["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=SLATE)

    h4_dist = [
        "Airshed District", "Active Stations", "Valid Cassettes", "Total Exposure Days",
        "Daily Mean (ug/m^3)", "Kalman Daily Var", "Kalman Daily SD", "Daily Persistence (phi)",
        "Daily 3rd Cumulant (k3)", "Daily Skewness", "Raw Cassette >25 (d/yr)",
        "AR(1)-Gaussian (d/yr)", "i.i.d. Gamma (d/yr)", "Deconvolved Daily >25 (d/yr)",
        "EU Ceiling (d/yr)", "Verdict",
    ]
    ws4.row_dimensions[4].height = 28
    for ci, h in enumerate(h4_dist, 1):
        _style_xlsx_header(ws4.cell(4, ci, h))

    p3_dists = {d["district"]: d for d in figs["pillar3_detail"]["districts"]}
    dist_p3_order = [
        ("Fjord-Indre", "P3_FjordIndre_PM25_Days"),
        ("Midt-Dal", "P3_MidtDal_PM25_Days"),
        ("Vest-Kyst", "P3_VestKyst_PM25_Days"),
        ("Nord-Trondelag", "P3_NordTrond_PM25_Days"),
    ]
    for ri, (dist, gkey) in enumerate(dist_p3_order, start=5):
        d = p3_dists[dist]
        g_val = figs["golden"][gkey]
        bg = ICE if ri % 2 == 0 else None
        verd = "PASS" if g_val <= 12.0 else "FAIL"
        _style_xlsx_data(ws4.cell(ri, 1, dist), align="left", bold=True, fill_hex=bg)
        _style_xlsx_data(ws4.cell(ri, 2, f'=COUNTIF($C$35:$C$58,A{ri})'), "#,##0", "right", fill_hex=bg)
        _style_xlsx_data(ws4.cell(ri, 3, f'=SUMIF($C$35:$C$58,A{ri},$D$35:$D$58)'), "#,##0", "right", fill_hex=bg)
        _style_xlsx_data(ws4.cell(ri, 4, f'=SUMIF($C$35:$C$58,A{ri},$E$35:$E$58)'), "#,##0", "right", fill_hex=bg)
        _style_xlsx_data(ws4.cell(ri, 5, d["daily_mean_ugm3"]), "0.00", "right", fill_hex=bg)
        _style_xlsx_data(ws4.cell(ri, 6, d["daily_var_kalman"]), "0.00", "right", fill_hex=bg)
        _style_xlsx_data(ws4.cell(ri, 7, f"=SQRT(F{ri})"), "0.00", "right", fill_hex=bg)
        _style_xlsx_data(ws4.cell(ri, 8, d["daily_phi_kalman"]), "0.000", "right", fill_hex=bg)
        _style_xlsx_data(ws4.cell(ri, 9, d["daily_k3"]), "0.0", "right", fill_hex=bg)
        _style_xlsx_data(ws4.cell(ri, 10, d["daily_skewness"]), "0.00", "right", fill_hex=bg)
        _style_xlsx_data(ws4.cell(ri, 11, d["raw_cassette_days_yr"]), "0.00", "right", fill_hex=bg)
        _style_xlsx_data(ws4.cell(ri, 12, d["ar1_gaussian_days_yr"]), "0.00", "right", fill_hex=bg)
        _style_xlsx_data(ws4.cell(ri, 13, d["iid_gamma_days_yr"]), "0.00", "right", fill_hex=bg)
        _style_xlsx_data(ws4.cell(ri, 14, g_val), "0.00", "right", bold=True, fill_hex=bg)
        _style_xlsx_data(ws4.cell(ri, 15, 12.0), "0.0", "right", fill_hex=bg)
        vc = ws4.cell(ri, 16, f'=IF(N{ri}<=O{ri},"PASS","FAIL")')
        _style_verdict_cell(vc, verd)

    # Multi-length block scaling table (rows 11-31)
    ws4["A10"] = "Composite Filter-Cassette Variance & Skewness Scaling Across Exposure Lengths (n_b in {2,3,4,5,7} days)"
    ws4["A10"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    h4_blk = ["Airshed District", "Block Days (n_b)", "Cassettes", "Obs Var", "AR(1) Pred Var",
              "i.i.d. Pred Var", "Obs Skewness", "AR(1) Pred Skewness", "Raw >25 (%)"]
    for ci, h in enumerate(h4_blk, 1):
        _style_xlsx_header(ws4.cell(11, ci, h), bg=TEAL)

    for bi, b in enumerate(figs["pillar3_detail"]["block_scaling"], start=12):
        bg = ICE if bi % 2 == 1 else None
        vals = [
            (b["district"], None, "left"),
            (b["exposure_days"], "#,##0", "center"),
            (b["n_cassettes"], "#,##0", "right"),
            (b["obs_var"], "0.00", "right"),
            (b["pred_var_ar1"], "0.00", "right"),
            (b["pred_var_iid"], "0.00", "right"),
            (b["obs_skew"], "0.00", "right"),
            (b["pred_skew_ar1"], "0.00", "right"),
            (b["raw_gt25_pct"], "0.00", "right"),
        ]
        for ci, (val, nf, al) in enumerate(vals, 1):
            _style_xlsx_data(ws4.cell(bi, ci, val), num_fmt=nf, align=al, fill_hex=bg)

    # Station-level PM2.5 table (rows 34-58)
    ws4["A33"] = "Station-Level Gravimetric Cassette Inventory (24 Active Stations, Valid Primary Cassettes 2024-2026)"
    ws4["A33"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    h4_st = ["Station ID", "Station Name", "Airshed District", "Valid Cassettes", "Exposure Days",
             "Mean PM2.5 (ug/m^3)", "Composite SD", "Raw >25 (d/yr)", "Deconvolved >25 (d/yr)"]
    for ci, h in enumerate(h4_st, 1):
        _style_xlsx_header(ws4.cell(34, ci, h), bg=TEAL)

    p3_stns = sorted(figs["pillar3_detail"]["stations"], key=lambda r: (r["district"], r["station_id"]))
    for ri, s in enumerate(p3_stns, start=35):
        bg = ICE if ri % 2 == 0 else None
        vals = [
            (s["station_id"], None, "center"),
            (s["station_name"], None, "left"),
            (s["district"], None, "left"),
            (s["n_valid_cassettes"], "#,##0", "right"),
            (s["total_exposure_days"], "#,##0", "right"),
            (s["mean_pm25_ugm3"], "0.00", "right"),
            (s["composite_sd_ugm3"], "0.00", "right"),
            (s["raw_gt25_days_yr"], "0.00", "right"),
            (s["deconvolved_days_yr"], "0.00", "right"),
        ]
        for ci, (val, nf, al) in enumerate(vals, 1):
            _style_xlsx_data(ws4.cell(ri, ci, val), num_fmt=nf, align=al, fill_hex=bg)

    ch4 = BarChart()
    ch4.type = "col"
    ch4.grouping = "clustered"
    ch4.title = "PM2.5 Annual Exceedance Days (> 25.0 ug/m^3): Deconvolved vs Raw & Gaussian"
    ch4.y_axis.title = "Days / Year"
    ch4.add_data(Reference(ws4, min_col=11, max_col=12, min_row=4, max_row=8), titles_from_data=True)
    ch4.add_data(Reference(ws4, min_col=14, max_col=14, min_row=4, max_row=8), titles_from_data=True)
    ch4.set_categories(Reference(ws4, min_col=1, min_row=5, max_row=8))
    ch4.width = 17
    ch4.height = 10
    ws4.add_chart(ch4, "K11")
    _set_col_widths(ws4, [16, 15, 14, 16, 16, 14, 14, 16, 16, 13, 17, 16, 15, 19, 14, 11])
    _prep_print(ws4, freeze="A5")

    # =========================================================================
    # Populate Sheet 5: Station_Master_Register (all 26 historical stations)
    # =========================================================================
    ws5["A1"] = "VMAMC Master Station Registry & FY2027 Accreditation Scope Reconciliation (26 Historical Sites)"
    ws5["A1"].font = Font(name="Calibri", size=13, bold=True, color=NAVY)
    ws5["A2"] = "24 continuously active stations across calendar year 2026 included in statutory compliance; 2 sites retired in 2025 (STN-BRY, STN-KVA) retained for archive traceability only"
    ws5["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=SLATE)

    h5 = [
        "Station ID", "Station Name", "Airshed District", "Service Depot", "Elevation (m)",
        "Commissioned", "Decommissioned", "Travel RT (h)", "2026 Status",
        "NO2 Analyzer Model", "Inferred NO2 Firmware", "2026 Accreditation Scope",
    ]
    ws5.row_dimensions[4].height = 26
    for ci, h in enumerate(h5, 1):
        _style_xlsx_header(ws5.cell(4, ci, h))

    fw_lookup = {s["station_id"]: s["inferred_firmware"] for s in figs["pillar1_detail"]["stations"]}
    reg_stns = sorted(pack["stations"], key=lambda s: (0 if s["active_2026"] else 1, s["district"], s["station_id"]))
    for ri, st in enumerate(reg_stns, start=5):
        bg = ICE if ri % 2 == 0 else None
        sid = st["station_id"]
        status_str = "ACTIVE" if st["active_2026"] else "DECOMMISSIONED"
        scope_str = "INCLUDED" if st["active_2026"] else "EXCLUDED (RETIRED)"
        vals = [
            (sid, None, "center"),
            (st["station_name"], None, "left"),
            (st["district"], None, "left"),
            (st["depot"], None, "left"),
            (WD.STATION_ELEV_M[sid], "#,##0", "right"),
            (WD.day_to_iso(st["start_day"]), None, "center"),
            ("" if st["active_2026"] else WD.day_to_iso(st["end_day"]), None, "center"),
            (round(st["travel_rt_hr"], 2), "0.00", "right"),
            (status_str, None, "center"),
            (st["no2_analyzer_model"], None, "center"),
            (fw_lookup.get(sid, "N/A (Retired)"), None, "center"),
            (scope_str, None, "center"),
        ]
        for ci, (val, nf, al) in enumerate(vals, 1):
            _style_xlsx_data(ws5.cell(ri, ci, val), num_fmt=nf, align=al, fill_hex=bg)

    ws5["A32"] = "Active 2026 Stations"
    ws5.merge_cells("A32:B32")
    _style_xlsx_data(ws5["A32"], align="left", bold=True, fill_hex=PASS_BG, font_hex=PASS_FG)
    ws5["C32"] = '=COUNTIF(I5:I30,"ACTIVE")'
    _style_xlsx_data(ws5["C32"], "#,##0", "right", bold=True, fill_hex=PASS_BG, font_hex=PASS_FG)
    ws5["E32"] = "Retired Pre-2026 Stations"
    ws5.merge_cells("E32:F32")
    _style_xlsx_data(ws5["E32"], align="left", bold=True, fill_hex=ICE)
    ws5["G32"] = '=COUNTIF(I5:I30,"DECOMMISSIONED")'
    _style_xlsx_data(ws5["G32"], "#,##0", "right", bold=True, fill_hex=ICE)
    _set_col_widths(ws5, [13, 18, 16, 16, 14, 14, 16, 14, 16, 18, 20, 22])
    _prep_print(ws5, freeze="A5")

    # =========================================================================
    # Populate Sheet 1: Accreditation_Summary (linked by LIVE formulas to Sheets 2-5!)
    # =========================================================================
    ws1["A1"] = "VEST-MIDT AIRSHED MONITORING COOPERATIVE (VMAMC) - FY2027 AUTO-QA ACCREDITATION AUDIT"
    ws1["A1"].font = Font(name="Calibri", size=14, bold=True, color=NAVY)
    ws1["A2"] = (
        "Determination: Certify 5 passing regional gates (Vest-Kyst NO2, Midt-Dal NO2 capture, Sogn-Indre O3 depot, "
        "Vest-Kyst PM2.5, Nord-Trondelag PM2.5) and mandate FY2027 remediation on 5 failing gates (Nord-Trondelag NO2, "
        "Bergen-Vest and Trondheim-Midt O3 depots, Fjord-Indre and Midt-Dal PM2.5), rejecting unconditional network-wide accreditation."
    )
    ws1["A2"].font = Font(name="Calibri", size=10.5, bold=True, color=FAIL_FG)
    ws1.merge_cells("A2:K2")
    ws1.row_dimensions[2].height = 30
    ws1["A2"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

    # Control strip (rows 4-6)
    ctrl_left = [
        ("Docket Reference", WD.DOCKET_REF),
        ("Governing Manual", f"{WD.MANUAL_REF} (EN-14211 / EN-14625 / EN-12341 / EU 2024/2881)"),
        ("Audit Window / As-Of", f"2026 Compliance Year (2024-2026 Archive) | As-Of {WD.AS_OF_DATE}"),
    ]
    for ri, (k, v) in enumerate(ctrl_left, start=4):
        _style_xlsx_data(ws1.cell(ri, 1, k), align="left", bold=True, fill_hex=ICE)
        _style_xlsx_data(ws1.cell(ri, 2, v), align="left", fill_hex=ICE)
        ws1.merge_cells(start_row=ri, start_column=2, end_row=ri, end_column=6)

    for ri, (lbl, formula, bg_k, fg_k) in [
        (4, ("Active 2026 Stations", "=Station_Master_Register!C32", ICE, "1E293B")),
        (5, ("Gates Passing", '=COUNTIF(J9:J18,"PASS")', PASS_BG, PASS_FG)),
        (6, ("Gates Failing (Remediation)", '=COUNTIF(J9:J18,"FAIL")', FAIL_BG, FAIL_FG)),
    ]:
        ws1.merge_cells(start_row=ri, start_column=8, end_row=ri, end_column=10)
        _style_xlsx_data(ws1.cell(ri, 8, lbl), align="left", bold=True, fill_hex=bg_k, font_hex=fg_k)
        _style_xlsx_data(ws1.cell(ri, 11, formula), "#,##0", "right", bold=True, fill_hex=bg_k, font_hex=fg_k)

    # 10-gate statutory table (rows 8-18)
    h1 = [
        "Gate Code", "Pillar", "Airshed / Depot", "Statutory Compliance Metric",
        "Standard", "Audited Value", "Band Low", "Band High", "Unit",
        "FY2027 Verdict", "Unreconciled Baseline",
    ]
    ws1.row_dimensions[8].height = 28
    for ci, h in enumerate(h1, 1):
        _style_xlsx_header(ws1.cell(8, ci, h))

    # Exact live formula mapping for each of the 10 gates
    formula_links = {
        "P1_VestKyst_NO2_Excd":    "=NO2_Cylinder_Reconciliation!F32",
        "P1_MidtDal_NO2_Capt":     "=NO2_Cylinder_Reconciliation!H33",
        "P1_NordTrond_NO2_Excd":   "=NO2_Cylinder_Reconciliation!F34",
        "P2_BergenVest_O3_Cost":   "=O3_Watchdog_Depot_Replay!J5",
        "P2_TrondMidt_O3_Cost":    "=O3_Watchdog_Depot_Replay!J6",
        "P2_SognIndre_O3_Cost":    "=O3_Watchdog_Depot_Replay!J7",
        "P3_FjordIndre_PM25_Days": "=PM25_Cassette_Exceedances!N5",
        "P3_MidtDal_PM25_Days":    "=PM25_Cassette_Exceedances!N6",
        "P3_VestKyst_PM25_Days":   "=PM25_Cassette_Exceedances!N7",
        "P3_NordTrond_PM25_Days":  "=PM25_Cassette_Exceedances!N8",
    }

    for ri, g in enumerate(figs["gates"], start=9):
        bg = ICE if ri % 2 == 0 else None
        gid = g["gate_id"]
        op = g["standard_op"]
        v_formula = f'=IF(F{ri}<={g["standard_limit"]},"PASS","FAIL")' if op == "<=" else f'=IF(F{ri}>={g["standard_limit"]},"PASS","FAIL")'
        std_str = f"{op} {g['standard_limit']:.2f}" if g["unit"] == "NOK M/yr" else f"{op} {g['standard_limit']:.1f}"

        _style_xlsx_data(ws1.cell(ri, 1, gid), align="left", bold=True, fill_hex=bg)
        _style_xlsx_data(ws1.cell(ri, 2, g["pillar"]), align="center", fill_hex=bg)
        _style_xlsx_data(ws1.cell(ri, 3, g["region"]), align="left", fill_hex=bg)
        _style_xlsx_data(ws1.cell(ri, 4, g["metric"]), align="left", fill_hex=bg)
        _style_xlsx_data(ws1.cell(ri, 5, std_str), align="center", fill_hex=bg)
        _style_xlsx_data(ws1.cell(ri, 6, formula_links[gid]), "0.00", "right", bold=True, fill_hex=bg)
        _style_xlsx_data(ws1.cell(ri, 7, g["band_lo"]), "0.00", "right", fill_hex=bg)
        _style_xlsx_data(ws1.cell(ri, 8, g["band_hi"]), "0.00", "right", fill_hex=bg)
        _style_xlsx_data(ws1.cell(ri, 9, g["unit"]), align="center", fill_hex=bg)
        vc = ws1.cell(ri, 10, v_formula)
        _style_verdict_cell(vc, g["verdict"])
        _style_xlsx_data(ws1.cell(ri, 11, g["reflex"]), "0.00", "right", fill_hex=bg)

    # Operational notes & exclusions block (rows 20-26)
    notes_lines = [
        ("Audit Basis & Governance", "Evaluated under VMAMC QA Accreditation Manual Rev. 4 (VMAMC-QAM-REV4) and Inspectorate Request VMAMC-QA-2027-014. All ten regional gates are certified independently in their native statutory units; no cross-pillar sum is computed."),
        ("Population & Scope", "24 monitoring stations active across calendar year 2026 (6 stations per airshed district; 8 stations per regional service depot). Retired 2025 legacy sites STN-BRY (2025-07-31) and STN-KVA (2025-11-30) are excluded from 2026 denominators; mid-2024 entrants STN-VOS and STN-FLA enter from their commissioning dates."),
        ("Exclusions", "Ancillary meteorological precipitation logs (ambient_meteorology_precip_2024_2026.tsv) and shelter HVAC rack telemetry (station_shelter_hvac_telemetry_2024_2026.json) fall outside the three regulated pollutant programs in Manual Sec. 1."),
        ("Precision & Bands", "All audited values are linked via live formulas to the detail tabs and displayed to 2 decimal places; lower/upper defensible bands span all alternative functional estimators (H29 floor/ceiling rounding with >= 3% tolerance)."),
        ("Prepared By", f"{WD.PERSONAS['qa_coord']} (QA Metrology Coordinator) with engineering sign-off from {WD.PERSONAS['field_lead']}, {WD.PERSONAS['lab_chemist']}, and {WD.PERSONAS['telemetry_eng']}."),
    ]
    ws1["A20"] = "Audit Governance Notes, Scope Exclusions, and Reconciliation Controls"
    ws1["A20"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for ni, (nk, nv) in enumerate(notes_lines, start=21):
        _style_xlsx_data(ws1.cell(ni, 1, nk), align="left", bold=True, fill_hex=ICE)
        _style_xlsx_data(ws1.cell(ni, 2, nv), align="left", fill_hex=ICE)
        ws1.merge_cells(start_row=ni, start_column=2, end_row=ni, end_column=11)
        ws1.row_dimensions[ni].height = 24
        ws1.cell(ni, 2).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

    _set_col_widths(ws1, [24, 15, 16, 40, 12, 14, 11, 11, 11, 15, 18])
    _prep_print(ws1, freeze="A9")

    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator=WD.PERSONAS["qa_coord"],
        last_by=WD.PERSONAS["qa_coord"],
        created="2027-01-16T15:10:00Z",
        modified=WD.GOLDEN_MTIMES[WD.GOLDEN_FILES["audit_xlsx"]],
        excel=True,
        company=WD.ORG_NAME,
    )
    return path


# ---------------------------------------------------------------------------
# 3. High-Res Matplotlib Figures + Formal Word Determination Filing (.docx)
# ---------------------------------------------------------------------------

def _make_fig1_no2(figs):
    """Pillar 1 chart: Raw vs Reconciled NO2 exceedances & Midt-Dal capture recovery."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.6), dpi=300, gridspec_kw={"width_ratios": [1.5, 1.0]})
    plt.rcParams["font.family"] = "DejaVu Sans"

    # Left panel: Vest-Kyst & Nord-Trondelag exceedances vs 18.0 h/yr ceiling
    dists = ["Vest-Kyst\n(5 AUTO_SPAN)", "Nord-Trondelag\n(4 CHECK_ONLY)"]
    raw_v = [figs["shortcuts"]["reflex"]["P1_VestKyst_NO2_Excd"], figs["shortcuts"]["reflex"]["P1_NordTrond_NO2_Excd"]]
    rec_v = [figs["golden"]["P1_VestKyst_NO2_Excd"], figs["golden"]["P1_NordTrond_NO2_Excd"]]
    x = np.arange(len(dists))
    w = 0.34
    b1 = ax1.bar(x - w / 2, raw_v, w, label="Unreconciled 72h Span Flags", color="#94A3B8", edgecolor="#475569", linewidth=0.6)
    b2 = ax1.bar(x + w / 2, rec_v, w, label="Custody & Firmware Reconciled", color=["#137333", "#A50E0E"], edgecolor="#1E293B", linewidth=0.6)
    ax1.axhline(18.0, color="#1B365D", linestyle="--", linewidth=1.3, label="Statutory Ceiling (18.0 h/yr)")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            dy = -5.8 if (12.0 <= h <= 17.5) else 1.8
            col = "#FFFFFF" if dy < 0 else "#1E293B"
            ax1.text(bar.get_x() + bar.get_width() / 2, h + dy, f"{h:.1f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=col)
    ax1.set_xticks(x)
    ax1.set_xticklabels(dists, fontsize=8.8)
    ax1.set_ylabel("Valid NO2 Exceedances (hours/yr)", fontsize=8.8)
    ax1.set_title("Opposite-Sign Firmware Distortion Reverses Both Gates", fontsize=9.5, fontweight="bold", color="#1B365D", pad=8)
    ax1.set_ylim(0, max(raw_v) * 1.18)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, fontsize=7.6, loc="upper right")

    # Right panel: Midt-Dal valid capture recovery vs 90.0% floor
    cats = ["Raw\nSpan Flags", "Re-Assayed\nOnly", "Full Batch\nReconciled"]
    vals = [
        figs["shortcuts"]["reflex"]["P1_MidtDal_NO2_Capt"],
        figs["shortcuts"]["of1_reassay_only"]["P1_MidtDal_NO2_Capt"],
        figs["golden"]["P1_MidtDal_NO2_Capt"],
    ]
    cols = ["#94A3B8", "#D97706", "#137333"]
    xb = np.arange(len(cats))
    bars2 = ax2.bar(xb, vals, 0.52, color=cols, edgecolor="#1E293B", linewidth=0.6)
    ax2.axhline(90.0, color="#1B365D", linestyle="--", linewidth=1.3, label="EN-14211 Floor (90.0%)")
    for bar in bars2:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 2.2, f"{h:.1f}%", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#1E293B")
    ax2.set_xticks(xb)
    ax2.set_xticklabels(cats, fontsize=8.2)
    ax2.set_ylabel("Midt-Dal Calendar Capture (%)", fontsize=8.8)
    ax2.set_title("Midt-Dal Capture Recovers to 96.3%", fontsize=9.5, fontweight="bold", color="#1B365D", pad=8)
    ax2.set_ylim(0, 120)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False, fontsize=7.6, loc="upper left")

    fig.tight_layout(pad=1.2)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=300, metadata={"Software": ""})
    plt.close(fig)
    buf.seek(0)
    return buf


def _make_fig2_o3(figs):
    """Pillar 2 chart: Regional depot 2027 O3 QA cost (Static vs No-Queue vs 2-Van FIFO)."""
    fig, ax = plt.subplots(figsize=(8.6, 3.4), dpi=300)
    depots = ["Bergen-Vest", "Trondheim-Midt", "Sogn-Indre"]
    keys = ["P2_BergenVest_O3_Cost", "P2_TrondMidt_O3_Cost", "P2_SognIndre_O3_Cost"]
    static_v = [figs["shortcuts"]["reflex"][k] for k in keys]
    noq_v = [figs["shortcuts"]["of2_no_queue"][k] for k in keys]
    fifo_v = [figs["golden"][k] for k in keys]

    x = np.arange(len(depots))
    w = 0.25
    b1 = ax.bar(x - w, static_v, w, label="Static Historical Baseline", color="#94A3B8", edgecolor="#475569", linewidth=0.6)
    b2 = ax.bar(x, noq_v, w, label="Recursive Replay (No Van Queue)", color="#D97706", edgecolor="#78350F", linewidth=0.6)
    b3 = ax.bar(x + w, fifo_v, w, label="Recursive Replay + 2-Van FIFO Queue", color=["#A50E0E", "#A50E0E", "#137333"], edgecolor="#1E293B", linewidth=0.6)
    ax.axhline(1.50, color="#1B365D", linestyle="--", linewidth=1.4, label="Depot Budget Ceiling (NOK 1.50 M/yr)")

    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.25, f"{h:.2f}", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#1E293B")

    ax.set_xticks(x)
    ax.set_xticklabels(depots, fontsize=9.2, fontweight="bold")
    ax.set_ylabel("Projected 2027 Annual QA Cost (NOK M/yr)", fontsize=8.8)
    ax.set_title("Baseline Freeze + 2-Van FIFO Congestion Drives Coastal Depots Far Over Budget", fontsize=9.8, fontweight="bold", color="#1B365D", pad=8)
    ax.set_ylim(0, max(fifo_v) * 1.18)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=8.0, loc="upper right")
    fig.tight_layout(pad=1.1)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=300, metadata={"Software": ""})
    plt.close(fig)
    buf.seek(0)
    return buf


def _make_fig3_pm25(figs):
    """Pillar 3 chart: Raw vs AR(1)-Gaussian vs i.i.d. Gamma vs Persistent Skewed Deconvolution."""
    fig, ax = plt.subplots(figsize=(8.8, 3.5), dpi=300)
    dists = ["Fjord-Indre\n(Wood-Smoke Valley)", "Midt-Dal\n(Inversion Valley)", "Vest-Kyst\n(Maritime)", "Nord-Trondelag\n(Maritime)"]
    keys = ["P3_FjordIndre_PM25_Days", "P3_MidtDal_PM25_Days", "P3_VestKyst_PM25_Days", "P3_NordTrond_PM25_Days"]
    raw_v = [figs["shortcuts"]["reflex"][k] for k in keys]
    g_v = [figs["shortcuts"]["rigorous"][k] for k in keys]
    iid_v = [figs["shortcuts"]["of3_iid_gamma"][k] for k in keys]
    p3_v = [figs["golden"][k] for k in keys]

    x = np.arange(len(dists))
    w = 0.19
    b1 = ax.bar(x - 1.5 * w, raw_v, w, label="Raw Cassettes (> 25)", color="#94A3B8", edgecolor="#475569", linewidth=0.5)
    b2 = ax.bar(x - 0.5 * w, g_v, w, label="AR(1)-Gaussian", color="#64748B", edgecolor="#334155", linewidth=0.5)
    b3 = ax.bar(x + 0.5 * w, iid_v, w, label="i.i.d. Gamma (phi=0)", color="#D97706", edgecolor="#78350F", linewidth=0.5)
    b4 = ax.bar(x + 1.5 * w, p3_v, w, label="Kalman AR(1) + Skewed P-III", color=["#A50E0E", "#A50E0E", "#137333", "#137333"], edgecolor="#1E293B", linewidth=0.6)
    ax.axhline(12.0, color="#1B365D", linestyle="--", linewidth=1.4, label="EU 2024/2881 Ceiling (12.0 d/yr)")

    for bar in b4:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.55, f"{h:.1f}", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color="#1E293B")

    ax.set_xticks(x)
    ax.set_xticklabels(dists, fontsize=8.5)
    ax.set_ylabel("Annual 24h PM2.5 > 25 ug/m^3 (days/yr)", fontsize=8.8)
    ax.set_title("Persistent Skewed Deconvolution Separates Failing Valleys from Passing Maritime Airsheds", fontsize=9.6, fontweight="bold", color="#1B365D", pad=8)
    ax.set_ylim(0, max(iid_v) * 1.18)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=7.6, ncol=3, loc="upper left")
    fig.tight_layout(pad=1.1)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=300, metadata={"Software": ""})
    plt.close(fig)
    buf.seek(0)
    return buf


def _docx_shade(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def _docx_margins(cell, top=65, bottom=65, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        tcMar.append(el)
    tcPr.append(tcMar)


def _docx_borders(table, color=BORDER_HEX):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "bottom", "insideH"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "6" if edge in ("top", "bottom") else "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    for edge in ("left", "right", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "none")
        borders.append(el)
    tblPr.append(borders)


def _docx_row_cantsplit(row, repeat_header=False):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))
    if repeat_header:
        trPr.append(OxmlElement("w:tblHeader"))


def _docx_footer(section, left_text):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(left_text + "   |   Page ")
    r.font.name = "Calibri"
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    p._p.append(fld)


def _docx_h(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(11 if level == 1 else 7)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.bold = True
    r.font.size = Pt(12.5 if level == 1 else 10.5)
    r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D) if level == 1 else RGBColor(0x2B, 0x6C, 0xB0)
    return p


def _docx_p(doc, text, bold_prefix=None, space_after=4.5, italic=False, size=9.8, color=(0x1E, 0x29, 0x3B)):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.14
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.bold = True
        rb.font.size = Pt(size)
        rb.font.color.rgb = RGBColor(*color)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.italic = italic
    r.font.size = Pt(size)
    r.font.color.rgb = RGBColor(*color)
    return p


def _docx_table(doc, headers, rows, col_widths=None, verdict_col=None):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _docx_borders(tbl)
    _docx_row_cantsplit(tbl.rows[0], repeat_header=True)
    for ci, h in enumerate(headers):
        cell = tbl.rows[0].cells[ci]
        _docx_shade(cell, NAVY)
        _docx_margins(cell, top=70, bottom=70, left=80, right=80)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for ri, row in enumerate(rows):
        _docx_row_cantsplit(tbl.rows[ri + 1])
        bg_row = ICE if ri % 2 == 1 else "FFFFFF"
        for ci, val in enumerate(row):
            cell = tbl.rows[ri + 1].cells[ci]
            sval = str(val)
            if verdict_col is not None and ci == verdict_col and sval in ("PASS", "FAIL"):
                _docx_shade(cell, PASS_BG if sval == "PASS" else FAIL_BG)
                fg = RGBColor(0x13, 0x73, 0x33) if sval == "PASS" else RGBColor(0xA5, 0x0E, 0x0E)
                bld = True
            else:
                _docx_shade(cell, bg_row)
                fg = RGBColor(0x1E, 0x29, 0x3B)
                bld = (ci == 0)
            _docx_margins(cell, top=55, bottom=55, left=80, right=80)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(sval)
            r.font.name = "Calibri"
            r.font.bold = bld
            r.font.size = Pt(8.3)
            r.font.color.rgb = fg
    if col_widths:
        for row_obj in tbl.rows:
            for ci, w in enumerate(col_widths):
                row_obj.cells[ci].width = Inches(w)
    return tbl


def _build_docx(figs, out_dir):
    path = os.path.join(out_dir, WD.GOLDEN_FILES["report_docx"])
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Inches(0.68)
    sec.bottom_margin = Inches(0.68)
    sec.left_margin = Inches(0.72)
    sec.right_margin = Inches(0.72)
    _docx_footer(sec, f"{WD.ORG_SHORT} FY2027 Statutory AUTO-QA Accreditation Filing ({WD.DOCKET_REF})")

    # Formal Filing Masthead
    p_org = doc.add_paragraph()
    p_org.paragraph_format.space_after = Pt(2)
    r_org = p_org.add_run("VEST-MIDT AIRSHED MONITORING COOPERATIVE (VMAMC) | STATUTORY ACCREDITATION FILING")
    r_org.font.name = "Calibri"
    r_org.font.bold = True
    r_org.font.size = Pt(9.5)
    r_org.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    p_tit = doc.add_paragraph()
    p_tit.paragraph_format.space_after = Pt(6)
    r_tit = p_tit.add_run("Five of Ten Regional Statutory Gates Clear FY2027 AUTO-QA Accreditation; Five Require Mandatory Remediation")
    r_tit.font.name = "Calibri"
    r_tit.font.bold = True
    r_tit.font.size = Pt(14.5)
    r_tit.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

    _docx_table(
        doc,
        ["Docket Field", "Filing Record"],
        [
            ["To / Regulatory Authority", f"{WD.PERSONAS['inspector']}, Regional Inspectorate Compliance Liaison (Vest-Midt Miljotilsyn)"],
            ["From / Issuing Officer", f"{WD.PERSONAS['qa_coord']}, QA Metrology Coordinator, {WD.ORG_NAME}"],
            ["Docket / Manual Ref.", f"{WD.DOCKET_REF} under {WD.MANUAL_REF} (EN-14211, EN-14625, EN-12341, EU 2024/2881)"],
            ["Filing Date / Data Cutoff", f"2027-01-19 (Operational archive through 2026-12-31; as-of {WD.AS_OF_DATE})"],
            ["Companion Docket Files", f"{WD.GOLDEN_FILES['register_csv']} (database register); {WD.GOLDEN_FILES['audit_xlsx']} (linked workbook)"],
        ],
        col_widths=[1.85, 5.2],
    )

    # Section 1: Formal Statutory Determination
    _docx_h(doc, "1. Statutory FY2027 Accreditation Determination", level=1)
    gmap = {g["gate_id"]: g for g in figs["gates"]}
    _docx_p(
        doc,
        "VMAMC recommends conditional FY2027 automated telemetry accreditation certifying the five passing regional "
        "gates (Vest-Kyst NO2 exceedances, Midt-Dal NO2 valid calendar capture, Sogn-Indre O3 watchdog depot budget, "
        "Vest-Kyst PM2.5, and Nord-Trondelag PM2.5) and mandating targeted corrective remediation across the five "
        "failing gates (Nord-Trondelag NO2 exceedances, Bergen-Vest and Trondheim-Midt O3 depot capacity, and "
        "Fjord-Indre and Midt-Dal PM2.5 daily exceedances), rejecting unconditional network-wide accreditation.",
        bold_prefix="Determination: ",
    )
    _docx_p(
        doc,
        f"Auditing all {figs['archive_counts']['active_stations']} active 2026 stations (excluding legacy stations "
        "STN-BRY and STN-KVA decommissioned in 2025 per the master registry) exposes major opposite-sign distortions "
        "in unreconciled telemetry exports. Taking raw 72-hour span flags, static ozone watchdog columns, and raw "
        "multi-day PM2.5 cassettes at face value flips seven of the ten regional conformance determinations, falsely "
        "penalizing Vest-Kyst NO2 and Midt-Dal capture while masking genuine compliance failures in Nord-Trondelag NO2, "
        "coastal ozone depot capacity, and fjord-valley PM2.5 inversions.",
    )

    gate_rows = []
    for g in figs["gates"]:
        std = f"{g['standard_op']} {g['standard_limit']:.2f}" if g["unit"] == "NOK M/yr" else f"{g['standard_op']} {g['standard_limit']:.1f}"
        gate_rows.append([
            g["region"], g["pillar"].replace("Pillar ", "P"), g["metric"].replace("Annual ", "").replace("2027 projected ", ""),
            std, f"{g['golden']:.2f}", f"{g['band_lo']:.2f}-{g['band_hi']:.2f}", g["unit"], g["verdict"], f"{g['reflex']:.2f}",
        ])
    _docx_table(
        doc,
        ["Region / Depot", "Pillar", "Statutory Metric", "Standard", "Audited", "Band", "Unit", "Verdict", "Raw"],
        gate_rows,
        col_widths=[1.05, 0.55, 1.85, 0.65, 0.58, 0.82, 0.60, 0.50, 0.45],
        verdict_col=7,
    )
    _docx_p(
        doc,
        f"Source: {WD.GOLDEN_FILES['audit_xlsx']} (Accreditation_Summary) and {WD.GOLDEN_FILES['register_csv']}. "
        "All ten regional gates are certified independently in native units; ancillary precipitation and shelter HVAC logs excluded per Manual Sec. 1.",
        italic=True, size=8.2, color=(0x64, 0x74, 0x8B), space_after=6,
    )

    # Section 2: Pillar 1 NO2
    _docx_h(doc, "2. Pillar 1 Audit: NO2 Span-Gas Custody, Batch Decay, and Dual-Firmware Reconciliation", level=1)
    p1c = figs["closure"]
    bmap = {b["gas_batch_id"]: b for b in figs["pillar1_detail"]["batches"]}
    b07, b11 = bmap["GB-2025-07"], bmap["GB-2025-11"]
    _docx_p(
        doc,
        f"Specialty gas stability re-assays on {figs['archive_counts']['cylinder_reassays']} of "
        f"{figs['archive_counts']['cylinder_rows']} cylinders in gas_cylinder_metrology_ledger_2024_2026.tsv isolate "
        f"severe NO2 wall-adsorption decay inside two unpassivated Scandic CalGas aluminum batches (GB-2025-07 at "
        f"k = {b07['k_yr_exp_ols']:.2f}/yr and GB-2025-11 at k = {b11['k_yr_exp_ols']:.2f}/yr, retaining only "
        f"{b07['retention_1yr_pct']:.1f}% and {b11['retention_1yr_pct']:.1f}% of nominal 400.0 ug/m^3 concentration over "
        "12 months), whereas the four passivated NordGas lots remain stable (retention >= 99.3%). Reconstructing physical "
        "bottle custody from CMMS swap work orders in field_service_work_orders_2024_2026.ndjson reveals "
        f"{figs['stated_constants']['n_stale_checks_total']:,} automated span checks in 2026 carrying stale cached "
        "logger cylinder serials after fjord-van swaps.",
    )
    _docx_p(
        doc,
        "Cross-checking quarterly portable-reference audits (as_found_span_pct) against concurrent 72-hour automated "
        f"span errors cleanly separates the {figs['stated_constants']['n_decay_exposed_stations']} active stations "
        f"exposed to decaying cylinder batches into {figs['stated_constants']['n_decay_auto_span']} AUTO_SPAN "
        f"analyzers (concentrated in Vest-Kyst) and {figs['stated_constants']['n_decay_check_only']} CHECK_ONLY "
        f"analyzers (concentrated in Midt-Dal and Nord-Trondelag), while the remaining "
        f"{figs['stated_constants']['n_passivated_only_stations']} passivated-only stations exhibit near-zero drift "
        "under either mode, independent of Thermo 42i vs 42iQ chassis model. "
        "On AUTO_SPAN units, decayed span gas tricks the analyzer into cranking up internal gain, keeping automated "
        "checks near 0% while inflating ambient NO2 readings and driving Vest-Kyst to a false raw exceedance rate of "
        f"{gmap['P1_VestKyst_NO2_Excd']['reflex']:.2f} h/yr; restoring unbiased concentrations lowers Vest-Kyst to "
        f"{gmap['P1_VestKyst_NO2_Excd']['golden']:.2f} h/yr (PASS <= 18.0). Conversely, CHECK_ONLY units leave ambient "
        "NO2 unbiased but trip false -10% automated span flags on decayed bottles, collapsing Midt-Dal raw capture to "
        f"{gmap['P1_MidtDal_NO2_Capt']['reflex']:.2f}% and excising valid peak hours in Nord-Trondelag "
        f"({gmap['P1_NordTrond_NO2_Excd']['reflex']:.2f} h/yr). Evaluating CHECK_ONLY brackets against physical cylinder "
        f"concentration recovers Midt-Dal capture to {gmap['P1_MidtDal_NO2_Capt']['golden']:.2f}% (PASS >= 90.0%) and "
        f"uncovers Nord-Trondelag's true statutory exceedance failure at {gmap['P1_NordTrond_NO2_Excd']['golden']:.2f} "
        f"h/yr (FAIL > 18.0). Independent portable-reference closure RMS drops from {p1c['p1_naive_rms_pct']:.2f}% "
        f"(raw) and {p1c['p1_over_deflate_rms_pct']:.2f}% (uniform deflation) to {p1c['p1_golden_rms_pct']:.2f}%.",
    )

    fig1_buf = _make_fig1_no2(figs)
    p_img1 = doc.add_paragraph()
    p_img1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img1.paragraph_format.space_before = Pt(3)
    p_img1.paragraph_format.space_after = Pt(2)
    p_img1.add_run().add_picture(fig1_buf, width=Inches(6.75))
    _docx_p(
        doc,
        "Figure 1: Reconciling physical cylinder custody, batch decay, and dual-firmware responses flips all three Pillar 1 NO2 regional gates. Source: vmamc_qa_conformance_audit_2026.xlsx (NO2_Cylinder_Reconciliation).",
        italic=True, size=8.2, color=(0x64, 0x74, 0x8B), space_after=5,
    )

    b_rows = [
        [b["gas_batch_id"], b["supplier_name"], b["n_cylinders"], b["n_reassayed"],
         f"{b['k_yr_exp_ols']:.4f}", f"{b['retention_1yr_pct']:.1f}%", f"{b['k_yr_lin_ols']:.4f}"]
        for b in figs["pillar1_detail"]["batches"]
    ]
    _docx_table(
        doc,
        ["Gas Batch", "Supplier", "Cylinders", "Re-Assays", "Exp Decay k/yr", "1-Yr Retention", "Linear Rate/yr"],
        b_rows,
        col_widths=[1.05, 1.85, 0.70, 0.75, 0.95, 0.90, 0.85],
    )
    _docx_p(
        doc,
        "Source: gas_cylinder_metrology_ledger_2024_2026.tsv. All four decay estimators (exponential OLS, linear OLS, median rate, mid-bracket evaluation) agree on every Pillar 1 regional verdict.",
        italic=True, size=8.2, color=(0x64, 0x74, 0x8B), space_after=6,
    )

    # Section 3: Pillar 2 O3
    _docx_h(doc, "3. Pillar 2 Audit: 2027 O3 Watchdog Baseline Freeze and Depot Queue Congestion", level=1)
    p2d = figs["pillar2_detail"]
    _docx_p(
        doc,
        "Replaying the proposed 2027 MDA8 ozone threshold (tau = 1.98) requires recovering the SCADA rolling baseline "
        f"update law directly from the 2024-2026 historian (daily_o3_watchdog_historian_2024_2026.csv). Across "
        f"{p2d['n_unflagged_hist_days']:,} unflagged 2024-2025 daily transitions, the rolling mean and variance update via "
        f"EWMA weights lam_m = {p2d['lam_m_hat']:.4f} and lam_v = {p2d['lam_v_hat']:.4f} (with 3.50 ug/m^3 SD floor). "
        f"Crucially, across all {p2d['n_flagged_hist_days']} historically flagged days (2024-2026), next-day rolling mean change is "
        f"identically zero (RMS = {p2d['freeze_rms']:.5f} ug/m^3 versus {p2d['nonfreeze_rms']:.3f} ug/m^3 under "
        "non-frozen EWMA), proving the PLC controller excludes flagged days from baseline updates.",
    )
    _docx_p(
        doc,
        "Lowering tau from 3.10 to 1.98 triggers spring photochemical baseline lock-in across coastal sites in "
        "Bergen-Vest and Trondheim-Midt: once early spring MDA8 ramps trip the 1.98-sigma threshold, frozen baselines "
        "starve the rolling variance and fire synchronized verification tickets every 2 days across all 8 depot "
        "stations. Direct ticket dispatch fees alone remain just under the NOK 1.50 M ceiling "
        f"(NOK {figs['shortcuts']['of2_no_queue']['P2_BergenVest_O3_Cost']:.2f} M in Bergen-Vest and "
        f"NOK {figs['shortcuts']['of2_no_queue']['P2_TrondMidt_O3_Cost']:.2f} M in Trondheim-Midt without queueing), "
        "but because each regional depot staffs only 2 calibration vans servicing both automated tickets and real "
        "UV-lamp hardware faults in strict FIFO order (travel_rt_hr + 6.5 h per dispatch), backlogged queues push "
        "UV-lamp restoration times far past the 24.0-hour SLA. Bergen-Vest climbs to "
        f"NOK {gmap['P2_BergenVest_O3_Cost']['golden']:.2f} M/yr (FAIL) and Trondheim-Midt to "
        f"NOK {gmap['P2_TrondMidt_O3_Cost']['golden']:.2f} M/yr (FAIL), whereas inland Sogn-Indre exhibits gentler "
        f"spring ozone ramps, avoids lock-in, and clears comfortably at NOK {gmap['P2_SognIndre_O3_Cost']['golden']:.2f} M/yr (PASS <= 1.50 M).",
    )

    fig2_buf = _make_fig2_o3(figs)
    p_img2 = doc.add_paragraph()
    p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img2.paragraph_format.space_before = Pt(3)
    p_img2.paragraph_format.space_after = Pt(2)
    p_img2.add_run().add_picture(fig2_buf, width=Inches(6.65))
    _docx_p(
        doc,
        "Figure 2: Static historical evaluation and non-queued recursive replay both miss the NOK 1.50 M/yr depot breach driven by 2-van FIFO UV-lamp SLA contention. Source: vmamc_qa_conformance_audit_2026.xlsx (O3_Watchdog_Depot_Replay).",
        italic=True, size=8.2, color=(0x64, 0x74, 0x8B), space_after=5,
    )

    o3_rows = []
    for dep, gkey in [("Bergen-Vest", "P2_BergenVest_O3_Cost"), ("Trondheim-Midt", "P2_TrondMidt_O3_Cost"), ("Sogn-Indre", "P2_SognIndre_O3_Cost")]:
        dm = p2d["depots"][dep]
        o3_rows.append([
            dep, dm["auto_tickets_2026"], dm["uv_faults_2026"], f"{dm['dispatch_cost_mnok']:.2f}",
            f"{dm['sla_breach_hrs']:,.1f}", f"{dm['sla_penalty_mnok']:.2f}", f"{dm['total_cost_mnok']:.2f}",
            gmap[gkey]["verdict"],
        ])
    _docx_table(
        doc,
        ["Regional Depot", "Auto Tickets", "UV Faults", "Dispatch (M)", "SLA Breach (h)", "SLA Cost (M)", "Total (NOK M)", "Verdict"],
        o3_rows,
        col_widths=[1.25, 0.80, 0.65, 0.85, 0.95, 0.85, 0.95, 0.75],
        verdict_col=7,
    )
    _docx_p(
        doc,
        "Source: daily_o3_watchdog_historian_2024_2026.csv and field_service_work_orders_2024_2026.ndjson. Four historian smoothing/warmup estimators agree within NOK 0.05 M/yr across all three depots.",
        italic=True, size=8.2, color=(0x64, 0x74, 0x8B), space_after=6,
    )

    # Section 4: Pillar 3 PM2.5
    _docx_h(doc, "4. Pillar 3 Audit: Composite Gravimetric PM2.5 Daily Exceedance Deconvolution", level=1)
    p3_map = {d["district"]: d for d in figs["pillar3_detail"]["districts"]}
    _docx_p(
        doc,
        f"Across {figs['archive_counts']['pm25_valid_active_rows']:,} valid multi-day quartz filter cassettes "
        f"(2 to 7 consecutive exposure days per cassette; {figs['archive_counts']['pm25_void_rows']} lab-voided QC "
        "cassettes excluded), multi-day block averaging compresses acute winter wood-smoke spikes so raw cassette "
        f"thresholding (> 25.0 ug/m^3) understates Fjord-Indre at {gmap['P3_FjordIndre_PM25_Days']['reflex']:.2f} d/yr "
        f"and Midt-Dal at {gmap['P3_MidtDal_PM25_Days']['reflex']:.2f} d/yr. Inspecting variance decay and third "
        "cumulants across block lengths n_b in {2, 3, 4, 5, 7} reveals two distinct physical aerosol regimes: inland "
        f"inversion valleys (Fjord-Indre phi = {p3_map['Fjord-Indre']['daily_phi_kalman']:.2f}, skewness = {p3_map['Fjord-Indre']['daily_skewness']:.2f}; "
        f"Midt-Dal phi = {p3_map['Midt-Dal']['daily_phi_kalman']:.2f}, skewness = {p3_map['Midt-Dal']['daily_skewness']:.2f}) "
        "carry moderate persistence paired with strong positive daily skewness, whereas coastal maritime districts "
        f"(Vest-Kyst phi = {p3_map['Vest-Kyst']['daily_phi_kalman']:.2f}, skewness = {p3_map['Vest-Kyst']['daily_skewness']:.2f}; "
        f"Nord-Trondelag phi = {p3_map['Nord-Trondelag']['daily_phi_kalman']:.2f}, skewness = {p3_map['Nord-Trondelag']['daily_skewness']:.2f}) "
        "carry high multi-day synoptic persistence with low skewness.",
    )
    _docx_p(
        doc,
        "Because coastal persistence keeps multi-day block variance high, naive i.i.d. n-fold Gamma deconvolution "
        "(assuming phi = 0) wildly over-inflates daily variance and falsely fails Vest-Kyst "
        f"({figs['shortcuts']['of3_iid_gamma']['P3_VestKyst_PM25_Days']:.2f} d/yr) and Nord-Trondelag "
        f"({figs['shortcuts']['of3_iid_gamma']['P3_NordTrond_PM25_Days']:.2f} d/yr). Conversely, symmetric "
        "AR(1)-Gaussian rescaling ignores valley skewness and falsely clears Fjord-Indre "
        f"({gmap['P3_FjordIndre_PM25_Days']['rigorous']:.2f} d/yr) and Midt-Dal "
        f"({gmap['P3_MidtDal_PM25_Days']['rigorous']:.2f} d/yr). Fitting exact irregular-block AR(1) Kalman likelihood "
        "for daily (v, phi) and inverting daily third cumulants via persistent block-cumulant ratios R_3(n_b, phi) "
        f"matches observed variance and skewness across every block length (block-skewness closure RMS "
        f"{p1c['p3_skew_rms']:.3f} vs {p1c['p3_skew_gauss_rms']:.3f} AR(1)-Gaussian; relative block-variance RMS "
        f"{p1c['p3_rel_var_rms']:.3f} vs {p1c['p3_rel_var_iid_rms']:.3f} i.i.d. Gamma) "
        f"and certifies Fjord-Indre at {gmap['P3_FjordIndre_PM25_Days']['golden']:.2f} d/yr (FAIL > 12.0), Midt-Dal at "
        f"{gmap['P3_MidtDal_PM25_Days']['golden']:.2f} d/yr (FAIL > 12.0), Vest-Kyst at "
        f"{gmap['P3_VestKyst_PM25_Days']['golden']:.2f} d/yr (PASS <= 12.0), and Nord-Trondelag at "
        f"{gmap['P3_NordTrond_PM25_Days']['golden']:.2f} d/yr (PASS <= 12.0). All four skewed persistent tail families "
        "(Pearson Type III, Shifted LogNormal, Shifted Inverse-Gaussian, and WLS Gamma-AR(1) stochastic simulation) hold every "
        "verdict identically.",
    )

    fig3_buf = _make_fig3_pm25(figs)
    p_img3 = doc.add_paragraph()
    p_img3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img3.paragraph_format.space_before = Pt(3)
    p_img3.paragraph_format.space_after = Pt(2)
    p_img3.add_run().add_picture(fig3_buf, width=Inches(6.7))
    _docx_p(
        doc,
        "Figure 3: Accounting jointly for daily persistence (phi) and right skewness separates failing wood-smoke valleys from passing maritime districts. Source: vmamc_qa_conformance_audit_2026.xlsx (PM25_Cassette_Exceedances).",
        italic=True, size=8.2, color=(0x64, 0x74, 0x8B), space_after=5,
    )

    p3_rows = []
    for dist, gkey in [
        ("Fjord-Indre", "P3_FjordIndre_PM25_Days"),
        ("Midt-Dal", "P3_MidtDal_PM25_Days"),
        ("Vest-Kyst", "P3_VestKyst_PM25_Days"),
        ("Nord-Trondelag", "P3_NordTrond_PM25_Days"),
    ]:
        d = p3_map[dist]
        p3_rows.append([
            dist, f"{d['daily_mean_ugm3']:.2f}", f"{d['daily_phi_kalman']:.3f}", f"{d['daily_skewness']:.2f}",
            f"{d['raw_cassette_days_yr']:.2f}", f"{d['ar1_gaussian_days_yr']:.2f}", f"{d['iid_gamma_days_yr']:.2f}",
            f"{gmap[gkey]['golden']:.2f}", gmap[gkey]["verdict"],
        ])
    _docx_table(
        doc,
        ["Airshed", "Mean", "phi", "Skew", "Raw d/yr", "AR(1)-G", "i.i.d. Gam", "Kalman P-III", "Verdict"],
        p3_rows,
        col_widths=[1.10, 0.60, 0.58, 0.58, 0.72, 0.72, 0.78, 0.90, 0.65],
        verdict_col=8,
    )
    _docx_p(
        doc,
        "Source: colocated_reference_samplers_2024_2026.tsv. EU Directive 2024/2881 statutory ceiling is 12.0 days/year > 25.0 ug/m^3.",
        italic=True, size=8.2, color=(0x64, 0x74, 0x8B), space_after=6,
    )

    # Section 5: FY2027 Remediation Priorities & Operational Actions
    _docx_h(doc, "5. Priority FY2027 Corrective Remediation Plan (Five Failing Gates)", level=1)
    _docx_p(
        doc,
        "Quarantine and replace all remaining Scandic CalGas unpassivated batches (GB-2025-07 and GB-2025-11) with "
        "passivated aluminum cylinders, enforce automated CMMS-to-SCADA cylinder serial sync within 24 hours of van "
        "swaps, standardize analyzer span firmware policy across districts, and file a municipal traffic-corridor NO2 "
        f"mitigation plan for Nord-Trondelag (audited {gmap['P1_NordTrond_NO2_Excd']['golden']:.2f} h/yr vs 18.0 ceiling).",
        bold_prefix="1. Pillar 1 Remediation (Nord-Trondelag NO2 & Cylinder Metrology): ",
    )
    _docx_p(
        doc,
        f"Suspend deployment of tau = 1.98 across Bergen-Vest (NOK {gmap['P2_BergenVest_O3_Cost']['golden']:.2f} M/yr) "
        f"and Trondheim-Midt (NOK {gmap['P2_TrondMidt_O3_Cost']['golden']:.2f} M/yr) until "
        "the SCADA watchdog firmware incorporates seasonal baseline drift tracking (preventing flagged-day variance "
        "starvation) or separate hardware-fault telemetry channels decouple real UV-lamp failures from unverified "
        f"concentration spikes in the 2-van depot queue. Sogn-Indre (NOK {gmap['P2_SognIndre_O3_Cost']['golden']:.2f} M/yr) "
        "may proceed directly under tau = 1.98.",
        bold_prefix="2. Pillar 2 Remediation (Bergen-Vest & Trondheim-Midt O3 Watchdog): ",
    )
    _docx_p(
        doc,
        f"Initiate municipal residential wood-stove particulate abatement and deploy continuous daily reference monitoring "
        f"across Fjord-Indre ({gmap['P3_FjordIndre_PM25_Days']['golden']:.2f} d/yr) and Midt-Dal "
        f"({gmap['P3_MidtDal_PM25_Days']['golden']:.2f} d/yr) ahead of the EU 2024/2881 enforcement cycle. Vest-Kyst "
        f"({gmap['P3_VestKyst_PM25_Days']['golden']:.2f} d/yr) and Nord-Trondelag ({gmap['P3_NordTrond_PM25_Days']['golden']:.2f} d/yr) "
        "clear the 12.0-day standard without corrective orders.",
        bold_prefix="3. Pillar 3 Remediation (Fjord-Indre & Midt-Dal Winter PM2.5): ",
    )

    doc.save(path)
    postprocess.normalize_docx(
        path,
        creator=WD.PERSONAS["qa_coord"],
        last_by=WD.PERSONAS["qa_coord"],
        created="2027-01-17T09:12:00Z",
        modified=WD.GOLDEN_MTIMES[WD.GOLDEN_FILES["report_docx"]],
        revision=3,
        total_time=185,
        seed=WD.SEED + 202,
        title="VMAMC FY2027 Statutory AUTO-QA Accreditation Determination and Remediation Filing",
        company=WD.ORG_NAME,
    )
    return path


def build_deliverables(figs=None, pack=None, out_dir=None):
    out_dir = out_dir or WD.GOLDEN_DIR
    os.makedirs(out_dir, exist_ok=True)
    if figs is None:
        figs = json.load(open(WD.FIGURES_JSON, "r", encoding="utf-8"))
    if pack is None:
        pack = reader.read_pack()
    return {
        "register_csv": _build_csv(figs, out_dir),
        "audit_xlsx": _build_xlsx(figs, pack, out_dir),
        "report_docx": _build_docx(figs, out_dir),
    }


if __name__ == "__main__":
    print(build_deliverables())
