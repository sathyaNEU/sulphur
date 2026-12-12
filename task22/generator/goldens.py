#!/usr/bin/env python3
"""
task22/generator/goldens.py
===========================
Builds the two golden deliverables for Rete Elettrica Padana S.p.A. (task22 Architecture 9):
  1. golden/rete_padana_2028_readiness_tiers.csv
  2. golden/rete_padana_2028_reliability_workbook.xlsx
     Tabs (domain-native, 0/6 house-template tells):
       - 00_Readiness_Schedule
       - 01_Overhead_Linkage
       - 02_RTU_Cache_Telemetry
       - 03_Cable_Reconciliations
       - 04_Archive_Controls
       - 05_Historical_Checks

Every summary figure uses live Excel formulas linked across tabs, verified via LibreOffice Calc
recalculation for 0 formula errors, normalized via postprocess.normalize_ooxml(excel=True),
and packaged with distinct Italian local timestamps into target.zip and golden.zip.
"""
import datetime as dt
import os
import shutil
import subprocess
import sys
import tempfile
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import analysis as AN  # noqa: E402
import postprocess  # noqa: E402
import world as W  # noqa: E402

UTC = dt.timezone.utc

# Distinct post-as-of (2027-03-15) timestamps for golden deliverables
GOLDEN_CSV_STAMP = dt.datetime(2027, 3, 19, 14, 22, 41, tzinfo=UTC)
GOLDEN_XLSX_CREATED = "2027-03-17T09:40:00Z"
GOLDEN_XLSX_MODIFIED = "2027-03-19T15:08:14Z"

# Corporate Italian utility palette (avoiding openpyxl default blue)
NAVY = "1B365D"
SLATE_HDR = "2C4D75"
ICE_FILL = "EBF2F7"
ZEBRA = "F7FAFC"
BORDER_CLR = "CBD5E0"
DARK_TXT = "1A202C"
MUTED_TXT = "4A5568"
ACT_BG, ACT_FG = "FADBD8", "922B21"
HLD_BG, HLD_FG = "FCF3CF", "7D6608"
DEF_BG, DEF_FG = "D4EFDF", "1E8449"

THIN_SIDE = Side(style="thin", color=BORDER_CLR)
MED_NAVY = Side(style="medium", color=NAVY)
B_CELL = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
B_TOT = Border(top=THIN_SIDE, bottom=MED_NAVY, left=THIN_SIDE, right=THIN_SIDE)

F_TITLE = Font(name="Calibri", size=13, bold=True, color=NAVY)
F_SUB = Font(name="Calibri", size=9.5, italic=True, color=MUTED_TXT)
F_CALL = Font(name="Calibri", size=10, bold=True, color=NAVY)
F_SEC = Font(name="Calibri", size=10.5, bold=True, color=NAVY)
F_HDR = Font(name="Calibri", size=9.5, bold=True, color="FFFFFF")
F_BODY = Font(name="Calibri", size=9.5, color=DARK_TXT)
F_BOLD = Font(name="Calibri", size=9.5, bold=True, color=DARK_TXT)
F_NOTE = Font(name="Calibri", size=8.5, italic=True, color=MUTED_TXT)

FILL_HDR = PatternFill("solid", fgColor=NAVY)
FILL_SUBHDR = PatternFill("solid", fgColor=SLATE_HDR)
FILL_ICE = PatternFill("solid", fgColor=ICE_FILL)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA)
FILL_CALL = PatternFill("solid", fgColor="EDF4FA")
FILL_TIER = {
    "Activate": (PatternFill("solid", fgColor=ACT_BG), Font(name="Calibri", size=9.5, bold=True, color=ACT_FG)),
    "Hold": (PatternFill("solid", fgColor=HLD_BG), Font(name="Calibri", size=9.5, bold=True, color=HLD_FG)),
    "Defer": (PatternFill("solid", fgColor=DEF_BG), Font(name="Calibri", size=9.5, bold=True, color=DEF_FG)),
}

AL_L = Alignment(horizontal="left", vertical="center")
AL_R = Alignment(horizontal="right", vertical="center")
AL_C = Alignment(horizontal="center", vertical="center")
AL_W = Alignment(horizontal="left", vertical="center", wrap_text=True)
AL_HDR = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _style_header(ws, row, ncols, fill=FILL_HDR):
    ws.row_dimensions[row].height = 28
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = F_HDR
        cell.fill = fill
        cell.alignment = AL_HDR
        cell.border = B_CELL


def _set_widths(ws, widths):
    for col_idx, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = w


def _write_csv(golden_dir, res):
    fig = res["figures"]
    rows = []
    for area in W.AREAS:
        rows.append({
            "area": area,
            "readiness_tier": fig["combine_tiers"][area],
            "saidi_total_2028_min": f"{fig['combine_totals'][area]:.2f}",
            "e1_overhead_min": f"{fig['step1_golden'][area]:.2f}",
            "e1_band_low": f"{fig['step1_bands'][area][0]:.2f}",
            "e1_band_high": f"{fig['step1_bands'][area][1]:.2f}",
            "e2_flisr_stale_min": f"{fig['step2_golden'][area]:.2f}",
            "e2_band_low": f"{fig['step2_bands'][area][0]:.2f}",
            "e2_band_high": f"{fig['step2_bands'][area][1]:.2f}",
            "e3_underground_min": f"{fig['step3_golden'][area]:.2f}",
            "e3_band_low": f"{fig['step3_bands'][area][0]:.2f}",
            "e3_band_high": f"{fig['step3_bands'][area][1]:.2f}",
            "margin_to_nearest_line_min": f"{fig['combine_margins'][area]:.2f}",
            "served_customers_2028": fig["served_customers_2028"][area],
        })
    csv_path = os.path.join(golden_dir, W.GOLDEN_FILES["csv"])
    pd.DataFrame(rows).to_csv(csv_path, index=False, lineterminator="\n")
    return csv_path


def _build_workbook(golden_dir, res):
    fig = res["figures"]
    r1 = res["r1"]
    r2 = res["r2"]
    r3 = res["r3"]
    plan = res["data"]["plan"]
    controls = res["data"]["controls"]

    wb = openpyxl.Workbook()
    ws0 = wb.active
    ws0.title = "00_Readiness_Schedule"
    ws1 = wb.create_sheet("01_Overhead_Linkage")
    ws2 = wb.create_sheet("02_RTU_Cache_Telemetry")
    ws3 = wb.create_sheet("03_Cable_Reconciliations")
    ws4 = wb.create_sheet("04_Archive_Controls")
    ws5 = wb.create_sheet("05_Historical_Checks")

    # ------------------------------------------------------------------
    # TAB 1: 01_Overhead_Linkage
    # ------------------------------------------------------------------
    ws1["A1"] = "Rete Elettrica Padana S.p.A. - 2028 Overhead Feeder Outage Exposure (Component E1)"
    ws1["A1"].font = F_TITLE
    ws1["A2"] = "Storm-day joint-attribute false-merge deconvolution via substation 3-phase FPI conflict-marker likelihood (closed archive 2023-2026)"
    ws1["A2"].font = F_SUB

    h1 = [
        "Operating Area", "Call Tickets", "Crew Orders", "Linked Pairs", "FPI Pairs",
        "Alpine/Rural FPI Cov", "Urban/Ind FPI Cov", "Pooled FPI Conflict",
        "Base 4-Yr CMI", "Recovered False-Merge CMI", "2028 Scale", "2028 PODs",
        "E1 2028 (min/cust/yr)", "Band Low", "Band High",
    ]
    ws1.append([])
    for col, txt in enumerate(h1, 1):
        ws1.cell(4, col, txt)
    _style_header(ws1, 4, len(h1))

    for i, s in enumerate(r1["area_summary"]):
        row = 5 + i
        area = s["area"]
        ov_sc = float(plan.loc[plan["area"] == area, "overhead_exposure_scale_2028"].iloc[0])
        pods = int(plan.loc[plan["area"] == area, "served_customers_2028"].iloc[0])
        vals = [
            area, s["call_tickets"], s["crew_orders"], s["linked_pairs"], s["fpi_pairs"],
            s["fpi_cov_alpine_rural"], s["fpi_cov_urban_ind"], s["fpi_conflict_pooled"],
            s["base_cmi_4yr"], s["recov_cmi_4yr"], ov_sc, pods,
            f"=((I{row}+J{row})/4)*K{row}/L{row}",
            fig["step1_bands"][area][0], fig["step1_bands"][area][1],
        ]
        fmts = [None, "#,##0", "#,##0", "#,##0", "#,##0", "0.0%", "0.0%", "0.0%", "#,##0", "#,##0", "0.00", "#,##0", "0.00", "0.00", "0.00"]
        for c, (v, fmt) in enumerate(zip(vals, fmts), 1):
            cell = ws1.cell(row, c, v)
            cell.font = F_BOLD if c in (1, 13) else F_BODY
            cell.alignment = AL_L if c == 1 else AL_R
            cell.border = B_CELL
            if i % 2 == 1:
                cell.fill = FILL_ZEBRA
            if fmt:
                cell.number_format = fmt

    # Total row on row 10
    ws1.cell(10, 1, "Network Total / Weighted")
    for c, fml, fmt in [
        (2, "=SUM(B5:B9)", "#,##0"), (3, "=SUM(C5:C9)", "#,##0"),
        (4, "=SUM(D5:D9)", "#,##0"), (5, "=SUM(E5:E9)", "#,##0"),
        (9, "=SUM(I5:I9)", "#,##0"), (10, "=SUM(J5:J9)", "#,##0"),
        (12, "=SUM(L5:L9)", "#,##0"), (13, "=SUMPRODUCT(M5:M9,L5:L9)/L10", "0.00"),
    ]:
        cell = ws1.cell(10, c, fml)
        cell.number_format = fmt
    for c in range(1, len(h1) + 1):
        cell = ws1.cell(10, c)
        cell.font = F_BOLD
        cell.fill = FILL_ICE
        cell.border = B_TOT
        cell.alignment = AL_L if c == 1 else AL_R

    # Calibration diagnostics & shortcut comparison
    ws1.cell(12, 1, "Baseline isolated calm-day FPI phase noise (e0):").font = F_BOLD
    ws1.cell(12, 4, r1["e0_pool"]).number_format = "0.00%"
    ws1.cell(12, 4).font = F_BOLD

    ws1.cell(14, 1, "Overhead Estimator Battery (15 Defensible Specifications vs Shortcuts, min/cust/yr)").font = F_SEC
    vh1 = ["Specification", "Category"] + W.AREAS
    for c, txt in enumerate(vh1, 1):
        ws1.cell(15, c, txt)
    _style_header(ws1, 15, len(vh1), fill=FILL_SUBHDR)

    row_v = 16
    for vname, vec in r1["variants"]:
        ws1.cell(row_v, 1, vname).font = F_BOLD if row_v == 16 else F_BODY
        ws1.cell(row_v, 2, "Defensible variant").font = F_BODY
        ws1.cell(row_v, 1).border = B_CELL
        ws1.cell(row_v, 2).border = B_CELL
        for j in range(len(W.AREAS)):
            cell = ws1.cell(row_v, 3 + j, float(vec[j]))
            cell.number_format = "0.00"
            cell.font = F_BOLD if row_v == 16 else F_BODY
            cell.alignment = AL_R
            cell.border = B_CELL
        row_v += 1

    # Min / Max / Spread rows with live formulas
    for lbl, fn in [("15-Variant Minimum", "MIN"), ("15-Variant Maximum", "MAX")]:
        ws1.cell(row_v, 1, lbl).font = F_BOLD
        ws1.cell(row_v, 2, "Envelope").font = F_BOLD
        for c in range(1, 3):
            ws1.cell(row_v, c).fill = FILL_ICE
            ws1.cell(row_v, c).border = B_CELL
        for j in range(len(W.AREAS)):
            col_l = get_column_letter(3 + j)
            cell = ws1.cell(row_v, 3 + j, f"={fn}({col_l}16:{col_l}30)")
            cell.number_format = "0.00"
            cell.font = F_BOLD
            cell.fill = FILL_ICE
            cell.alignment = AL_R
            cell.border = B_CELL
        row_v += 1

    # Shortcuts
    for sname, svec in [
        ("Shortcut: Direct 4-key dedup (f=0)", r1["direct"]),
        ("Shortcut: Indep. Fellegi-Sunter", r1["rigorous"]),
        ("Shortcut: Unstratified pooled FPI", r1["ofs"]),
        ("Over-corrected: Drop all dedup (f=1)", r1["over"]),
    ]:
        ws1.cell(row_v, 1, sname).font = F_BODY
        ws1.cell(row_v, 2, "Refuted shortcut").font = F_NOTE
        ws1.cell(row_v, 1).border = B_CELL
        ws1.cell(row_v, 2).border = B_CELL
        for j in range(len(W.AREAS)):
            cell = ws1.cell(row_v, 3 + j, float(svec[j]))
            cell.number_format = "0.00"
            cell.font = F_BODY
            cell.alignment = AL_R
            cell.border = B_CELL
        row_v += 1

    # Chart on Tab 1: E1 Golden vs Direct 4-key vs Pooled FPI
    ch1_start = 15
    ws1.cell(15, 10, "Area").font = F_HDR
    ws1.cell(15, 11, "Golden E1").font = F_HDR
    ws1.cell(15, 12, "Direct 4-Key").font = F_HDR
    ws1.cell(15, 13, "Pooled FPI").font = F_HDR
    for c in range(10, 14):
        ws1.cell(15, c).fill = FILL_SUBHDR
        ws1.cell(15, c).alignment = AL_HDR
        ws1.cell(15, c).border = B_CELL
    for i, area in enumerate(W.AREAS):
        rr = 16 + i
        ws1.cell(rr, 10, f"=A{5+i}").border = B_CELL
        ws1.cell(rr, 11, f"=M{5+i}").number_format = "0.00"
        ws1.cell(rr, 12, float(r1["direct"][i])).number_format = "0.00"
        ws1.cell(rr, 13, float(r1["ofs"][i])).number_format = "0.00"
        for c in range(10, 14):
            ws1.cell(rr, c).font = F_BODY
            ws1.cell(rr, c).border = B_CELL

    chart1 = BarChart()
    chart1.type = "col"
    chart1.grouping = "clustered"
    chart1.title = "E1 Overhead SAIDI: Deconvolved Golden vs Shortcuts (min/cust/yr)"
    chart1.y_axis.title = "min/cust/yr"
    chart1.style = 2
    chart1.add_data(Reference(ws1, min_col=11, max_col=13, min_row=15, max_row=20), titles_from_data=True)
    chart1.set_categories(Reference(ws1, min_col=10, min_row=16, max_row=20))
    chart1.series[0].graphicalProperties.solidFill = NAVY
    chart1.series[1].graphicalProperties.solidFill = "A0AEC0"
    chart1.series[2].graphicalProperties.solidFill = "D69E2E"
    chart1.width = 16
    chart1.height = 9.5
    ws1.add_chart(chart1, "J22")

    ws1.freeze_panes = "B5"
    _set_widths(ws1, [26, 13, 13, 13, 12, 16, 15, 15, 16, 18, 12, 13, 17, 11, 11])

    # ------------------------------------------------------------------
    # TAB 2: 02_RTU_Cache_Telemetry
    # ------------------------------------------------------------------
    ws2["A1"] = "Rete Elettrica Padana S.p.A. - 2028 FLISR Stale-RTU Excess Exposure (Component E2)"
    ws2["A1"].font = F_TITLE
    ws2["A2"] = "Per-feeder continuous-time 2-state Markov (CTMC) transition rescaling from 1.5h / 6.0h (2025-2026) to 1.0h / 3.0h-4.0h (2028)"
    ws2["A2"].font = F_SUB

    h2 = [
        "Operating Area", "Automated Feeders", "2025-26 Faults", "2025-26 6h Lockouts",
        "Hist 6h Lockout Rate", "Exp-Wtd Raw Fail Rate", "Exp-Wtd 2028 Stale Prob",
        "Hist 6h Flat (min)", "Indep Bernoulli (min)", "Area-Pooled CTMC (min)", "2028 PODs",
        "E2 2028 (min/cust/yr)", "Band Low", "Band High",
    ]
    for c, txt in enumerate(h2, 1):
        ws2.cell(4, c, txt)
    _style_header(ws2, 4, len(h2))

    # Feeder-level table sits at rows 38..157 (120 rows); area E2 formulas SUMIF over column Q!
    FEEDER_HDR_ROW = 37
    FEEDER_START = 38
    FEEDER_END = FEEDER_START + len(r2["feeder_rows"]) - 1

    for i, s in enumerate(r2["area_summary"]):
        row = 5 + i
        area = s["area"]
        pods = int(plan.loc[plan["area"] == area, "served_customers_2028"].iloc[0])
        vals = [
            area, s["feeders"], s["hist_faults_25_26"], s["hist_lockouts_25_26"],
            s["hist_6h_lockout_rate"], s["exp_weighted_raw_pi"], s["exp_weighted_stale_2028"],
            s["e2_hist_6h"], s["e2_indep_bern"], s["e2_ofs_pool"], pods,
            f"=SUMIF($B${FEEDER_START}:$B${FEEDER_END},A{row},$Q${FEEDER_START}:$Q${FEEDER_END})",
            fig["step2_bands"][area][0], fig["step2_bands"][area][1],
        ]
        fmts = [None, "#,##0", "#,##0", "#,##0", "0.00%", "0.00%", "0.00%", "0.00", "0.00", "0.00", "#,##0", "0.00", "0.00", "0.00"]
        for c, (v, fmt) in enumerate(zip(vals, fmts), 1):
            cell = ws2.cell(row, c, v)
            cell.font = F_BOLD if c in (1, 12) else F_BODY
            cell.alignment = AL_L if c == 1 else AL_R
            cell.border = B_CELL
            if i % 2 == 1:
                cell.fill = FILL_ZEBRA
            if fmt:
                cell.number_format = fmt

    ws2.cell(10, 1, "Network Total / Weighted")
    for c, fml, fmt in [
        (2, "=SUM(B5:B9)", "#,##0"), (3, "=SUM(C5:C9)", "#,##0"),
        (4, "=SUM(D5:D9)", "#,##0"), (11, "=SUM(K5:K9)", "#,##0"),
        (12, "=SUMPRODUCT(L5:L9,K5:K9)/K10", "0.00"),
    ]:
        cell = ws2.cell(10, c, fml)
        cell.number_format = fmt
    for c in range(1, len(h2) + 1):
        cell = ws2.cell(10, c)
        cell.font = F_BOLD
        cell.fill = FILL_ICE
        cell.border = B_TOT
        cell.alignment = AL_L if c == 1 else AL_R

    # 15-variant battery table rows 13..31
    ws2.cell(12, 1, "Telemetry Persistence Estimator Battery (15 Defensible Specifications, min/cust/yr)").font = F_SEC
    vh2 = ["Specification", "Category"] + W.AREAS
    for c, txt in enumerate(vh2, 1):
        ws2.cell(13, c, txt)
    _style_header(ws2, 13, len(vh2), fill=FILL_SUBHDR)

    row_v = 14
    for vname, vec in r2["variants"]:
        ws2.cell(row_v, 1, vname).font = F_BOLD if row_v == 14 else F_BODY
        ws2.cell(row_v, 2, "Defensible variant").font = F_BODY
        ws2.cell(row_v, 1).border = B_CELL
        ws2.cell(row_v, 2).border = B_CELL
        for j in range(len(W.AREAS)):
            cell = ws2.cell(row_v, 3 + j, float(vec[j]))
            cell.number_format = "0.00"
            cell.font = F_BOLD if row_v == 14 else F_BODY
            cell.alignment = AL_R
            cell.border = B_CELL
        row_v += 1
    for lbl, fn in [("15-Variant Minimum", "MIN"), ("15-Variant Maximum", "MAX")]:
        ws2.cell(row_v, 1, lbl).font = F_BOLD
        ws2.cell(row_v, 2, "Envelope").font = F_BOLD
        for c in range(1, 3):
            ws2.cell(row_v, c).fill = FILL_ICE
            ws2.cell(row_v, c).border = B_CELL
        for j in range(len(W.AREAS)):
            col_l = get_column_letter(3 + j)
            cell = ws2.cell(row_v, 3 + j, f"={fn}({col_l}14:{col_l}28)")
            cell.number_format = "0.00"
            cell.font = F_BOLD
            cell.fill = FILL_ICE
            cell.alignment = AL_R
            cell.border = B_CELL
        row_v += 1

    # 120-feeder CTMC calculation ledger
    ws2.cell(36, 1, "Complete 120-Feeder Continuous-Time Markov (CTMC) Transition & 2028 Lockout Schedule").font = F_SEC
    fh2 = [
        "Feeder ID", "Operating Area", "Feeder Tier", "Customers 2028", "Expected Faults 2028",
        "Manual Excess (min)", "2028 TTL (hr)", "N00", "N01", "N10", "N11",
        "Raw Fail Rate", "CTMC pi_D", "CTMC alpha+beta (/hr)", "P(1->1 | 1h)",
        "2028 Stale Prob", "SAIDI Contrib (min)",
    ]
    for c, txt in enumerate(fh2, 1):
        ws2.cell(FEEDER_HDR_ROW, c, txt)
    _style_header(ws2, FEEDER_HDR_ROW, len(fh2), fill=FILL_SUBHDR)

    area_pod_row = {W.AREAS[i]: 5 + i for i in range(len(W.AREAS))}
    for idx_f, fr in enumerate(r2["feeder_rows"]):
        rr = FEEDER_START + idx_f
        pr = area_pod_row[fr["area"]]
        vals = [
            fr["feeder_id"], fr["area"], fr["feeder_tier"], fr["customers_2028"],
            fr["expected_faults_2028"], fr["manual_excess_min"], fr["plan_2028_cache_ttl_hr"],
            fr["n00"], fr["n01"], fr["n10"], fr["n11"],
            fr["raw_fail_rate"], fr["pi_d_ctmc"], fr["lam_sum_hr"],
            f"=M{rr}+(1-M{rr})*EXP(-N{rr}*1)",
            f"=M{rr}*(O{rr}^(G{rr}-1))",
            f"=P{rr}*E{rr}*D{rr}*F{rr}/$K${pr}",
        ]
        fmts = [None, None, None, "#,##0", "0.000", "0.00", "0.0", "#,##0", "#,##0", "#,##0", "#,##0", "0.00%", "0.00%", "0.000", "0.0000", "0.0000", "0.0000"]
        for c, (v, fmt) in enumerate(zip(vals, fmts), 1):
            cell = ws2.cell(rr, c, v)
            cell.font = F_BODY
            cell.alignment = AL_L if c <= 3 else AL_R
            cell.border = B_CELL
            if fmt:
                cell.number_format = fmt

    ws2.freeze_panes = "B5"
    _set_widths(ws2, [18, 16, 16, 15, 16, 16, 15, 13, 14, 15, 13, 17, 11, 11, 13, 14, 16])

    # ------------------------------------------------------------------
    # TAB 3: 03_Cable_Reconciliations
    # ------------------------------------------------------------------
    ws3["A1"] = "Rete Elettrica Padana S.p.A. - 2028 Underground Cable & Switchgear Exposure (Component E3)"
    ws3["A1"].font = F_TITLE
    ws3["A2"] = "Provisional-OMS workstation desk-audit slope (k_a) and log-variance decompression estimated via 2G AMI blind verification overlap (2023-2026)"
    ws3["A2"].font = F_SUB

    h3 = [
        "Operating Area", "Total Outages", "Legacy Non-AMI", "2G Pilot Outages", "AMI+Desk Overlap",
        "2G Pilot Mean Log Gap", "Anchoring Slope k_a", "Anchoring Pull alpha_a", "Desk Noise Var",
        "Legacy Desk Mean Log", "Legacy Desk Var Log", "Legacy Multiplier", "Pilot Multiplier",
        "E3 2028 (min/cust/yr)", "Band Low", "Band High", "Legacy OMS 4-Yr CMI", "Pilot OMS 4-Yr CMI",
        "2028 Scale", "2028 PODs",
    ]
    for c, txt in enumerate(h3, 1):
        ws3.cell(4, c, txt)
    _style_header(ws3, 4, len(h3))

    for i, s in enumerate(r3["area_summary"]):
        row = 5 + i
        area = s["area"]
        cbl_sc = float(plan.loc[plan["area"] == area, "cable_exposure_scale_2028"].iloc[0])
        pods = int(plan.loc[plan["area"] == area, "served_customers_2028"].iloc[0])
        vals = [
            area, s["total_outages"], s["legacy_outages"], s["pilot_outages"], s["ami_overlap"],
            s["pilot_mean_log_gap"], s["k_hat"], f"=1-G{row}", s["sig2_desk"],
            s["leg_mu_desk"], s["leg_var_desk"],
            f"=EXP(J{row}/G{row}+0.5*MAX((K{row}-I{row})/(G{row}^2),0))",
            s["pil_mult"],
            f"=((Q{row}*L{row}+R{row}*M{row})/4)*S{row}/T{row}",
            fig["step3_bands"][area][0], fig["step3_bands"][area][1],
            s["leg_oms_cmi_4yr"], s["pil_oms_cmi_4yr"], cbl_sc, pods,
        ]
        fmts = [
            None, "#,##0", "#,##0", "#,##0", "#,##0", "+0.0000;-0.0000;0.0000",
            "0.0000", "0.0000", "0.0000", "+0.0000;-0.0000;0.0000", "0.0000",
            "0.0000", "0.0000", "0.00", "0.00", "0.00", "#,##0", "#,##0", "0.00", "#,##0",
        ]
        for c, (v, fmt) in enumerate(zip(vals, fmts), 1):
            cell = ws3.cell(row, c, v)
            cell.font = F_BOLD if c in (1, 14) else F_BODY
            cell.alignment = AL_L if c == 1 else AL_R
            cell.border = B_CELL
            if i % 2 == 1:
                cell.fill = FILL_ZEBRA
            if fmt:
                cell.number_format = fmt

    ws3.cell(10, 1, "Network Total / Weighted")
    for c, fml, fmt in [
        (2, "=SUM(B5:B9)", "#,##0"), (3, "=SUM(C5:C9)", "#,##0"),
        (4, "=SUM(D5:D9)", "#,##0"), (5, "=SUM(E5:E9)", "#,##0"),
        (14, "=SUMPRODUCT(N5:N9,T5:T9)/T10", "0.00"),
        (17, "=SUM(Q5:Q9)", "#,##0"), (18, "=SUM(R5:R9)", "#,##0"), (20, "=SUM(T5:T9)", "#,##0"),
    ]:
        cell = ws3.cell(10, c, fml)
        cell.number_format = fmt
    for c in range(1, len(h3) + 1):
        cell = ws3.cell(10, c)
        cell.font = F_BOLD
        cell.fill = FILL_ICE
        cell.border = B_TOT
        cell.alignment = AL_L if c == 1 else AL_R

    # 15-variant battery + shortcuts
    ws3.cell(12, 1, "Underground Decompression Estimator Battery (15 Defensible Specifications vs Shortcuts, min/cust/yr)").font = F_SEC
    vh3 = ["Specification", "Category"] + W.AREAS
    for c, txt in enumerate(vh3, 1):
        ws3.cell(13, c, txt)
    _style_header(ws3, 13, len(vh3), fill=FILL_SUBHDR)

    row_v = 14
    for vname, vec in r3["variants"]:
        ws3.cell(row_v, 1, vname).font = F_BOLD if row_v == 14 else F_BODY
        ws3.cell(row_v, 2, "Defensible variant").font = F_BODY
        ws3.cell(row_v, 1).border = B_CELL
        ws3.cell(row_v, 2).border = B_CELL
        for j in range(len(W.AREAS)):
            cell = ws3.cell(row_v, 3 + j, float(vec[j]))
            cell.number_format = "0.00"
            cell.font = F_BOLD if row_v == 14 else F_BODY
            cell.alignment = AL_R
            cell.border = B_CELL
        row_v += 1
    for lbl, fn in [("15-Variant Minimum", "MIN"), ("15-Variant Maximum", "MAX")]:
        ws3.cell(row_v, 1, lbl).font = F_BOLD
        ws3.cell(row_v, 2, "Envelope").font = F_BOLD
        for c in range(1, 3):
            ws3.cell(row_v, c).fill = FILL_ICE
            ws3.cell(row_v, c).border = B_CELL
        for j in range(len(W.AREAS)):
            col_l = get_column_letter(3 + j)
            cell = ws3.cell(row_v, 3 + j, f"={fn}({col_l}14:{col_l}28)")
            cell.number_format = "0.00"
            cell.font = F_BOLD
            cell.fill = FILL_ICE
            cell.alignment = AL_R
            cell.border = B_CELL
        row_v += 1
    for sname, svec in [
        ("Shortcut: Raw desk-audit ratio", r3["direct"]),
        ("Shortcut: 2G AMI pilot ratio carried flat", r3["calibrated_ami"]),
        ("Shortcut: Pooled national k_pool mean-only", r3["ofs"]),
        ("Over-corrected: Global strongest k_min", r3["over"]),
    ]:
        ws3.cell(row_v, 1, sname).font = F_BODY
        ws3.cell(row_v, 2, "Refuted shortcut").font = F_NOTE
        ws3.cell(row_v, 1).border = B_CELL
        ws3.cell(row_v, 2).border = B_CELL
        for j in range(len(W.AREAS)):
            cell = ws3.cell(row_v, 3 + j, float(svec[j]))
            cell.number_format = "0.00"
            cell.font = F_BODY
            cell.alignment = AL_R
            cell.border = B_CELL
        row_v += 1

    ws3.freeze_panes = "B5"
    _set_widths(ws3, [26, 13, 14, 14, 15, 16, 15, 16, 13, 16, 16, 14, 14, 17, 11, 11, 16, 16, 11, 13])

    # ------------------------------------------------------------------
    # TAB 0: 00_Readiness_Schedule (Controlling Decision Sheet)
    # ------------------------------------------------------------------
    ws0["A1"] = "Rete Elettrica Padana S.p.A. - 2028 ARERA TIQE Standby Restoration Readiness Schedule"
    ws0["A1"].font = F_TITLE
    ws0["A2"] = "Prepared as of 15 March 2027 from closed 2023-2026 operational archives under Circular REP-TIQE-2028-04 | Thresholds: < 36.0 Defer, 36.0 to < 48.0 Hold, >= 48.0 Activate"
    ws0["A2"].font = F_SUB

    ws0.merge_cells("A4:N4")
    ws0["A4"] = (
        "Recommendation: Activate 2028 standby restoration readiness in Bergamo and Verona, Hold in Brescia and Modena, "
        "and Defer in Novara, rejecting the direct/reflex ETL call (Defer Bergamo and Brescia, Hold Modena and Verona, Defer Novara) "
        "and the rigorous textbook call (Hold Modena only, Defer all other four areas)."
    )
    ws0["A4"].font = F_CALL
    ws0["A4"].fill = FILL_CALL
    ws0["A4"].alignment = AL_W
    ws0.row_dimensions[4].height = 34
    for c in range(1, 15):
        ws0.cell(4, c).border = B_CELL

    h0 = [
        "Operating Area", "2028 Served PODs", "Readiness Tier",
        "E1 Overhead (min)", "E1 Band Low", "E1 Band High",
        "E2 FLISR Stale (min)", "E2 Band Low", "E2 Band High",
        "E3 Cable (min)", "E3 Band Low", "E3 Band High",
        "Total 2028 SAIDI (min)", "Margin to Line (min)",
    ]
    for c, txt in enumerate(h0, 1):
        ws0.cell(6, c, txt)
    _style_header(ws0, 6, len(h0))

    for i, area in enumerate(W.AREAS):
        rr = 7 + i
        src_r = 5 + i
        tier = fig["combine_tiers"][area]
        vals = [
            area,
            f"='01_Overhead_Linkage'!L{src_r}",
            f'=IF(M{rr}>=48,"Activate",IF(M{rr}>=36,"Hold","Defer"))',
            f"='01_Overhead_Linkage'!M{src_r}",
            f"='01_Overhead_Linkage'!N{src_r}",
            f"='01_Overhead_Linkage'!O{src_r}",
            f"='02_RTU_Cache_Telemetry'!L{src_r}",
            f"='02_RTU_Cache_Telemetry'!M{src_r}",
            f"='02_RTU_Cache_Telemetry'!N{src_r}",
            f"='03_Cable_Reconciliations'!N{src_r}",
            f"='03_Cable_Reconciliations'!O{src_r}",
            f"='03_Cable_Reconciliations'!P{src_r}",
            f"=SUM(D{rr},G{rr},J{rr})",
            f"=MIN(ABS(M{rr}-36),ABS(M{rr}-48))",
        ]
        fmts = [None, "#,##0", None, "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for c, (v, fmt) in enumerate(zip(vals, fmts), 1):
            cell = ws0.cell(rr, c, v)
            cell.border = B_CELL
            if c == 3:
                cell.fill, cell.font = FILL_TIER[tier]
                cell.alignment = AL_C
            else:
                cell.font = F_BOLD if c in (1, 13) else F_BODY
                cell.alignment = AL_L if c == 1 else AL_R
                if i % 2 == 1:
                    cell.fill = FILL_ZEBRA
            if fmt:
                cell.number_format = fmt

    # Summary row 12
    ws0.cell(12, 1, "Network Total / Customer-Weighted")
    ws0.cell(12, 2, "=SUM(B7:B11)").number_format = "#,##0"
    ws0.cell(12, 3, "2 Act / 2 Hold / 1 Def")
    ws0.cell(12, 4, "=SUMPRODUCT(D7:D11,B7:B11)/B12").number_format = "0.00"
    ws0.cell(12, 7, "=SUMPRODUCT(G7:G11,B7:B11)/B12").number_format = "0.00"
    ws0.cell(12, 10, "=SUMPRODUCT(J7:J11,B7:B11)/B12").number_format = "0.00"
    ws0.cell(12, 13, "=SUM(D12,G12,J12)").number_format = "0.00"
    ws0.cell(12, 14, "=MIN(N7:N11)").number_format = "0.00"
    for c in range(1, 15):
        cell = ws0.cell(12, c)
        cell.font = F_BOLD
        cell.fill = FILL_ICE
        cell.border = B_TOT
        cell.alignment = AL_C if c == 3 else (AL_L if c == 1 else AL_R)

    # Alternative routes / shortcut comparison table on rows 15..24
    ws0.cell(14, 1, "Comparison Across Alternative Analytical Specifications and Single-Stream Omissions (Total 2028 SAIDI, min/cust/yr)").font = F_SEC
    rh0 = ["Analytical Route", "Bergamo", "Brescia", "Modena", "Novara", "Verona", "Assigned Tier Call"]
    for c, txt in enumerate(rh0, 1):
        ws0.cell(15, c, txt)
    _style_header(ws0, 15, len(rh0), fill=FILL_SUBHDR)

    route_rows = [
        ("Conformed Golden (all 3 streams)", "golden"),
        ("Direct / Reflex ETL (4-key + 6h flat + raw desk)", "reflex"),
        ("Rigorous Textbook (Indep FS + Bernoulli + raw desk)", "rigorous"),
        ("2G AMI Pilot Calibration + Rigorous E1/E2", "calibrated"),
        ("Omit Overhead Deconvolution Only (E1 = 4-key)", "drop_S1"),
        ("Omit FLISR CTMC Rescaling Only (E2 = 6h flat)", "drop_S2"),
        ("Omit Cable Anchoring Only (E3 = raw desk)", "drop_S3"),
        ("Over-Correct All Three Streams", "generous"),
    ]
    for idx_r, (rlabel, rkey) in enumerate(route_rows):
        rr = 16 + idx_r
        ws0.cell(rr, 1, rlabel).font = F_BOLD if idx_r == 0 else F_BODY
        ws0.cell(rr, 1).alignment = AL_L
        ws0.cell(rr, 1).border = B_CELL
        tots = fig["routes_totals"][rkey]
        for j, area in enumerate(W.AREAS):
            cell = ws0.cell(rr, 2 + j, f"=M{7+j}" if idx_r == 0 else tots[area])
            cell.number_format = "0.00"
            cell.font = F_BOLD if idx_r == 0 else F_BODY
            cell.alignment = AL_R
            cell.border = B_CELL
        cc = ws0.cell(rr, 7, fig["routes_calls"][rkey])
        cc.font = F_BOLD if idx_r == 0 else F_BODY
        cc.alignment = AL_L
        cc.border = B_CELL
        if idx_r == 0:
            for c in range(1, 8):
                ws0.cell(rr, c).fill = FILL_ICE

    # Stacked bar chart on Tab 0 (E1 + E2 + E3 by Operating Area)
    ws0.cell(15, 9, "Area").font = F_HDR
    ws0.cell(15, 10, "E1 Overhead").font = F_HDR
    ws0.cell(15, 11, "E2 FLISR Stale").font = F_HDR
    ws0.cell(15, 12, "E3 Cable").font = F_HDR
    for c in range(9, 13):
        ws0.cell(15, c).fill = FILL_SUBHDR
        ws0.cell(15, c).alignment = AL_HDR
        ws0.cell(15, c).border = B_CELL
    for i in range(len(W.AREAS)):
        rr = 16 + i
        ws0.cell(rr, 9, f"=A{7+i}").border = B_CELL
        ws0.cell(rr, 10, f"=D{7+i}").number_format = "0.00"
        ws0.cell(rr, 11, f"=G{7+i}").number_format = "0.00"
        ws0.cell(rr, 12, f"=J{7+i}").number_format = "0.00"
        for c in range(9, 13):
            ws0.cell(rr, c).font = F_BODY
            ws0.cell(rr, c).border = B_CELL

    chart0 = BarChart()
    chart0.type = "col"
    chart0.grouping = "stacked"
    chart0.overlap = 100
    chart0.title = "Projected 2028 SAIDI by Area and Component (Activate >= 48.0, Hold >= 36.0)"
    chart0.y_axis.title = "min/cust/yr"
    chart0.style = 2
    chart0.add_data(Reference(ws0, min_col=10, max_col=12, min_row=15, max_row=20), titles_from_data=True)
    chart0.set_categories(Reference(ws0, min_col=9, min_row=16, max_row=20))
    chart0.series[0].graphicalProperties.solidFill = NAVY
    chart0.series[1].graphicalProperties.solidFill = "2B6CB0"
    chart0.series[2].graphicalProperties.solidFill = "4A90A4"
    chart0.width = 18
    chart0.height = 10
    ws0.add_chart(chart0, "I22")

    ws0.cell(25, 1, "Footnote: All figures computed in full double precision from closed 2023-2026 archives per Circular REP-TIQE-2028-04; displayed to two decimals.").font = F_NOTE
    ws0.freeze_panes = "B7"
    _set_widths(ws0, [42, 16, 15, 15, 11, 11, 16, 11, 11, 14, 11, 11, 18, 16])

    # ------------------------------------------------------------------
    # TAB 4: 04_Archive_Controls
    # ------------------------------------------------------------------
    ws4["A1"] = "Rete Elettrica Padana S.p.A. - Operational Archive Conformance & Control Ledger"
    ws4["A1"].font = F_TITLE
    ws4["A2"] = "Reconciliation of raw provincial system exports to conformed records under Circular REP-TIQE-2028-04 Section 5 (as of 15 March 2027)"
    ws4["A2"].font = F_SUB

    h4 = ["Operational Archive", "Source File", "Raw Rows", "Exact Duplicates Removed", "Cancelled / Test Excluded", "Conformed Clean Rows", "Pull Date (UTC)"]
    for c, txt in enumerate(h4, 1):
        ws4.cell(4, c, txt)
    _style_header(ws4, 4, len(h4))

    ctrl_order = [
        ("call_center_tickets", W.FILES["call_tickets"]),
        ("crew_dispatch_tickets", W.FILES["crew_orders"]),
        ("legacy_overhead_linkage", W.FILES["linkage"]),
        ("substation_fpi_phase_log", W.FILES["fpi_log"]),
        ("feeder_automation_register", W.FILES["feeder_reg"]),
        ("rtu_heartbeat_log", W.FILES["rtu_log"]),
        ("flisr_fault_history", W.FILES["flisr_hist"]),
        ("underground_oms_provisional", W.FILES["ug_oms"]),
        ("desk_audit_reconciliations", W.FILES["desk_audit"]),
        ("ami_blind_verification", W.FILES["ami_blind"]),
    ]
    for idx_c, (ckey, fname) in enumerate(ctrl_order):
        rr = 5 + idx_c
        mc = controls[ckey]
        vals = [
            ckey, fname, mc["raw_rows"], mc["duplicates_removed"], mc["status_excluded"],
            f"=C{rr}-D{rr}-E{rr}", W.EXPORTED[fname].strftime("%Y-%m-%d"),
        ]
        fmts = [None, None, "#,##0", "#,##0", "#,##0", "#,##0", None]
        for c, (v, fmt) in enumerate(zip(vals, fmts), 1):
            cell = ws4.cell(rr, c, v)
            cell.font = F_BOLD if c in (1, 6) else F_BODY
            cell.alignment = AL_L if c <= 2 else (AL_C if c == 7 else AL_R)
            cell.border = B_CELL
            if idx_c % 2 == 1:
                cell.fill = FILL_ZEBRA
            if fmt:
                cell.number_format = fmt

    ws4.cell(15, 1, "Total Conformed Operational Records")
    for c in (3, 4, 5, 6):
        col_l = get_column_letter(c)
        cell = ws4.cell(15, c, f"=SUM({col_l}5:{col_l}14)")
        cell.number_format = "#,##0"
    for c in range(1, 8):
        cell = ws4.cell(15, c)
        cell.font = F_BOLD
        cell.fill = FILL_ICE
        cell.border = B_TOT
        cell.alignment = AL_L if c <= 2 else AL_R

    notes = [
        ("Governing Policy", "Circular REP-TIQE-2028-04 (issued 8 March 2027, effective 15 March 2027)."),
        ("Closed Archive Window", "2023-01-01 through 2026-12-31 (overhead and underground); 2025-11-28 through 2026-02-03 contiguous 1.5h RTU polling grid (540 polls in 2025, 540 polls in 2026) and 2025-2026 FLISR fault archive."),
        ("Provincial Export Normalization", "Modena and Novara European DD/MM/YYYY calendar strings standardized to ISO YYYY-MM-DD; leading/trailing whitespace and case drift normalized on provincial area and identifier keys."),
        ("Exclusions", "Exact duplicate export retransmissions removed once by primary key; CANCELLED and TEST records excluded. Non-outage asset logs (SF6 switchgear gas inventory and aerial bucket-truck inspections) excluded from TIQE SAIDI accounting."),
        ("Rounding Convention", "All intermediate CMI, CTMC transition rates, lognormal multipliers, and SAIDI totals retained in float64 precision; displayed rates rounded to two decimals, customer POD counts to whole integers."),
    ]
    ws4.cell(17, 1, "Basis Notes and Governing Conventions").font = F_SEC
    for idx_n, (k, v) in enumerate(notes):
        rr = 18 + idx_n
        ws4.cell(rr, 1, k).font = F_BOLD
        ws4.merge_cells(start_row=rr, start_column=2, end_row=rr, end_column=7)
        ws4.cell(rr, 2, v).font = F_BODY
        ws4.cell(rr, 2).alignment = AL_W
        ws4.row_dimensions[rr].height = 24
        for c in range(1, 8):
            ws4.cell(rr, c).border = B_CELL

    ws4.freeze_panes = "B5"
    _set_widths(ws4, [30, 38, 14, 22, 22, 20, 15])

    # ------------------------------------------------------------------
    # TAB 5: 05_Historical_Checks
    # ------------------------------------------------------------------
    ws5["A1"] = "Rete Elettrica Padana S.p.A. - Out-of-Time 2026 Historical Accuracy & Sensitivity Checks"
    ws5["A1"].font = F_TITLE
    ws5["A2"] = "Closed 2026 out-of-time contrast checks across feeder classes (F1), feeder exposure tiers (F2), and substation groups (F3), plus +/-20% stress and 3,375-combination stability"
    ws5["A2"].font = F_SUB

    h5 = [
        "Held-Out 2026 Contrast Check", "Observed 2026", "Scale Norm",
        "Conformed Golden", "Direct / Reflex", "Rigorous Textbook", "Pooled Shortcuts",
        "Golden Norm Err", "Direct Norm Err", "Rigorous Norm Err", "Pooled Norm Err",
    ]
    for c, txt in enumerate(h5, 1):
        ws5.cell(4, c, txt)
    _style_header(ws5, 4, len(h5))

    fal = fig["falsification"]
    f_rows = [
        ("F1: 2026 alpine/rural storm vs calm FPI phase-conflict jump", fal["F1"]["obs"], 0.25, fal["F1"]["golden"], fal["F1"]["direct"], fal["F1"]["rigorous"], fal["F1"]["ofs"]),
        ("F2: 2026 high vs low exposure feeder FLISR 6h lockout polarity", fal["F2"]["obs"], 0.05, fal["F2"]["golden"], fal["F2"]["direct"], fal["F2"]["indep"], fal["F2"]["pool"]),
        ("F3: 2026 2G AMI+Desk weak vs strong area slope contrast", fal["F3"]["obs"], 0.50, fal["F3"]["golden"], fal["F3"]["direct"], fal["F3"]["direct"], fal["F3"]["pool"]),
    ]
    for i, (lbl, obs, sc, gv, dv, rv, pv) in enumerate(f_rows):
        rr = 5 + i
        vals = [
            lbl, obs, sc, gv, dv, rv, pv,
            f"=ABS(D{rr}-B{rr})/C{rr}", f"=ABS(E{rr}-B{rr})/C{rr}",
            f"=ABS(F{rr}-B{rr})/C{rr}", f"=ABS(G{rr}-B{rr})/C{rr}",
        ]
        fmts = [None, "0.0000", "0.00", "0.0000", "0.0000", "0.0000", "0.0000", "0.000", "0.000", "0.000", "0.000"]
        for c, (v, fmt) in enumerate(zip(vals, fmts), 1):
            cell = ws5.cell(rr, c, v)
            cell.font = F_BOLD if c in (1, 8) else F_BODY
            cell.alignment = AL_L if c == 1 else AL_R
            cell.border = B_CELL
            if fmt:
                cell.number_format = fmt

    ws5.cell(8, 1, "Composite Normalized 2026 Out-of-Time Error (Mean of F1, F2, F3)")
    for c, col_l in [(8, "H"), (9, "I"), (10, "J"), (11, "K")]:
        cell = ws5.cell(8, c, f"=AVERAGE({col_l}5:{col_l}7)")
        cell.number_format = "0.000"
    for c in range(1, 12):
        cell = ws5.cell(8, c)
        cell.font = F_BOLD
        cell.fill = FILL_ICE
        cell.border = B_TOT
        cell.alignment = AL_L if c == 1 else AL_R

    # Forcing +/-20% perturbation table & Cartesian summary
    ws5.cell(10, 1, "Single-Stream +/-20% Perturbation & 3,375-Combination Stability Audit").font = F_SEC
    ph5 = ["Perturbation / Stability Check", "Assigned Readiness Tier Call", "Minimum Margin (min)", "Matches Golden Call?"]
    for c, txt in enumerate(ph5, 1):
        ws5.cell(11, c, txt)
    _style_header(ws5, 11, len(ph5), fill=FILL_SUBHDR)

    for idx_p, pt in enumerate(fig["forcing_perturbations"]):
        rr = 12 + idx_p
        ws5.cell(rr, 1, pt["input"]).font = F_BODY
        ws5.cell(rr, 2, pt["answer"]).font = F_BODY
        ws5.cell(rr, 3, pt["min_margin"]).number_format = "0.00"
        ws5.cell(rr, 4, f'=IF(B{rr}="Bergamo:Activate, Brescia:Hold, Modena:Hold, Novara:Defer, Verona:Activate","HOLD","FLIP")').font = F_BOLD
        for c in range(1, 5):
            ws5.cell(rr, c).border = B_CELL
            ws5.cell(rr, c).alignment = AL_R if c == 3 else (AL_C if c == 4 else AL_L)

    rr_c = 18
    ws5.cell(rr_c, 1, "Full 15 x 15 x 15 = 3,375 Cartesian Estimator Grid").font = F_BOLD
    ws5.cell(rr_c, 2, f"{fig['cartesian_total'] - fig['cartesian_flips']} of {fig['cartesian_total']} combinations match golden call (0 flips)").font = F_BOLD
    ws5.cell(rr_c, 3, fig["min_cartesian_margin"]).number_format = "0.00"
    ws5.cell(rr_c, 4, "HOLD").font = F_BOLD
    for c in range(1, 5):
        ws5.cell(rr_c, c).fill = FILL_ICE
        ws5.cell(rr_c, c).border = B_TOT
        ws5.cell(rr_c, c).alignment = AL_R if c == 3 else (AL_C if c == 4 else AL_L)

    # Chart on Tab 5: Composite 2026 out-of-time error comparison
    ws5.cell(11, 7, "Specification").font = F_HDR
    ws5.cell(11, 8, "Composite Error").font = F_HDR
    for c in (7, 8):
        ws5.cell(11, c).fill = FILL_SUBHDR
        ws5.cell(11, c).alignment = AL_HDR
        ws5.cell(11, c).border = B_CELL
    for idx_m, (mlbl, mref) in enumerate([
        ("Conformed Golden", "=H8"),
        ("Pooled Shortcuts", "=K8"),
        ("Rigorous Textbook", "=J8"),
        ("Direct / Reflex", "=I8"),
    ]):
        rr = 12 + idx_m
        ws5.cell(rr, 7, mlbl).font = F_BODY
        ws5.cell(rr, 7).border = B_CELL
        ws5.cell(rr, 8, mref).number_format = "0.000"
        ws5.cell(rr, 8).font = F_BODY
        ws5.cell(rr, 8).border = B_CELL

    chart5 = BarChart()
    chart5.type = "col"
    chart5.title = "Held-Out 2026 Composite Normalized Error (Lower Is Better)"
    chart5.y_axis.title = "Normalized Error"
    chart5.legend = None
    chart5.style = 2
    chart5.add_data(Reference(ws5, min_col=8, max_col=8, min_row=11, max_row=15), titles_from_data=True)
    chart5.set_categories(Reference(ws5, min_col=7, min_row=12, max_row=15))
    chart5.series[0].graphicalProperties.solidFill = NAVY
    chart5.width = 14
    chart5.height = 8.5
    ws5.add_chart(chart5, "F17")

    ws5.freeze_panes = "B5"
    _set_widths(ws5, [48, 46, 15, 18, 16, 16, 18, 16, 16, 17, 16])

    xlsx_path = os.path.join(golden_dir, W.GOLDEN_FILES["xlsx"])
    wb.save(xlsx_path)

    # Normalize OOXML container (sharedStrings, Excel dialect, 1980 entry timestamps, distinct created/modified stamps)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator=W.PEOPLE["reporting"],
        last_by=W.PEOPLE["planning"],
        created=GOLDEN_XLSX_CREATED,
        modified=GOLDEN_XLSX_MODIFIED,
        title="Rete Elettrica Padana 2028 ARERA TIQE Readiness Review",
        excel=True,
        company=W.ORG,
    )
    return xlsx_path


def verify_calc_formulas(xlsx_path, fig):
    """Recalculate workbook via LibreOffice Calc in scratch dir and assert zero formula errors + exact parity."""
    tmp = tempfile.mkdtemp(prefix="t22-calc-")
    try:
        prof = "file://" + os.path.join(tmp, "profile")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx", "--outdir", tmp, xlsx_path],
            check=True, capture_output=True, timeout=180,
        )
        eval_path = os.path.join(tmp, os.path.basename(xlsx_path))
        wb = openpyxl.load_workbook(eval_path, data_only=True)
        errs = []
        err_tokens = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "Err:")
        for ws in wb.worksheets:
            for row in ws.iter_rows():
                for cell in row:
                    val = cell.value
                    if isinstance(val, str) and any(tok in val for tok in err_tokens):
                        errs.append(f"{ws.title}!{cell.coordinate}={val}")
        assert not errs, f"LibreOffice Calc formula errors: {errs[:10]}"

        ws0 = wb["00_Readiness_Schedule"]
        for i, area in enumerate(W.AREAS):
            rr = 7 + i
            tier_xl = ws0.cell(rr, 3).value
            e1_xl = float(ws0.cell(rr, 4).value)
            e2_xl = float(ws0.cell(rr, 7).value)
            e3_xl = float(ws0.cell(rr, 10).value)
            tot_xl = float(ws0.cell(rr, 13).value)
            assert tier_xl == fig["combine_tiers"][area], f"Calc tier mismatch {area}: {tier_xl} vs {fig['combine_tiers'][area]}"
            assert abs(e1_xl - fig["step1_golden"][area]) < 0.015, f"Calc E1 mismatch {area}: {e1_xl} vs {fig['step1_golden'][area]}"
            assert abs(e2_xl - fig["step2_golden"][area]) < 0.015, f"Calc E2 mismatch {area}: {e2_xl} vs {fig['step2_golden'][area]}"
            assert abs(e3_xl - fig["step3_golden"][area]) < 0.015, f"Calc E3 mismatch {area}: {e3_xl} vs {fig['step3_golden'][area]}"
            assert abs(tot_xl - fig["combine_totals"][area]) < 0.015, f"Calc Tot mismatch {area}: {tot_xl} vs {fig['combine_totals'][area]}"
        return True
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def build_goldens_and_zips(res=None, task_dir=TASK_DIR):
    target_dir = os.path.join(task_dir, "target")
    golden_dir = os.path.join(task_dir, "golden")
    if res is None:
        res = AN.run_full_analysis(target_dir, write_outputs=True)

    if os.path.isdir(golden_dir):
        shutil.rmtree(golden_dir)
    os.makedirs(golden_dir)

    csv_path = _write_csv(golden_dir, res)
    xlsx_path = _build_workbook(golden_dir, res)
    verify_calc_formulas(xlsx_path, res["figures"])

    # Stamp distinct mtimes on golden/ and cut both target.zip and golden.zip in Europe/Rome local time
    postprocess.own_mtimes(golden_dir, {W.GOLDEN_FILES["csv"]: GOLDEN_CSV_STAMP})
    postprocess.own_mtimes(target_dir, W.EXPORTED)

    target_zip = os.path.join(task_dir, "target.zip")
    golden_zip = os.path.join(task_dir, "golden.zip")
    postprocess.zip_folder(target_dir, target_zip, prefix="", zone="Europe/Rome")
    postprocess.zip_folder(golden_dir, golden_zip, prefix="", zone="Europe/Rome")

    return {"csv": csv_path, "xlsx": xlsx_path, "target_zip": target_zip, "golden_zip": golden_zip}


if __name__ == "__main__":
    out = build_goldens_and_zips()
    for k, p in out.items():
        print(f"{k:12s} {os.path.getsize(p):10d}  {p}")
