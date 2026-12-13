#!/usr/bin/env python3
"""
ag_task14 v3 -- Golden Deliverables & Submission Generator
Reads ag_task14/generator/figures.json (emitted by analysis.py from the cut pack) and produces:
  1. golden/torrens_fy2028_ulr_reopener_model.xlsx  (formula-linked, normalized via postprocess.normalize_ooxml)
  2. golden/torrens_fy2028_ulr_regulatory_brief.pptx (6-slide deck, normalized via postprocess.normalize_pptx)
  3. golden/torrens_fy2028_ulr_pipeline.py           (standalone raw-export reproduction script)
  4. golden.zip                                      (deterministic zip via postprocess.zip_folder)
  5. submission.md                                   (answer blocks strictly emitted from figures.json)
"""

from __future__ import annotations

import datetime as dt
import io
import json
import math
import os
import shutil
import sys
import tempfile
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
FIGURES_PATH = os.path.join(GEN_DIR, "figures.json")

sys.path.insert(0, GEN_DIR)
import analysis  # noqa: E402
import postprocess  # noqa: E402

ORG_NAME = "Torrens Valley Energy Co-operative Ltd"
UTC_TZ = dt.timezone.utc
YEARS = ("FY2028", "FY2029", "FY2030", "FY2031")

# Palette: South Australian utility slate/teal/crimson executive theme
NAVY = "102A43"
SLATE = "243B53"
TEAL = "0F766E"
AMBER_BG = "FEF3C7"
AMBER_FG = "92400E"
ZEBRA = "F8FAFC"
BORDER_HEX = "CBD5E1"
MUTED = "475569"
CRIMSON = "B91C1C"
GREEN_BG = "DCFCE7"
GREEN_FG = "166534"


def _strip_png_text_chunks(png_bytes: bytes) -> bytes:
    """Remove all tEXt/iTXt/zTXt chunks from a PNG so matplotlib metadata never leaks (audit_containers H1)."""
    assert png_bytes[:8] == b"\x89PNG\r\n\x1a\n"
    out = bytearray(png_bytes[:8])
    i = 8
    while i + 8 <= len(png_bytes):
        n = int.from_bytes(png_bytes[i:i + 4], "big")
        kind = png_bytes[i + 4:i + 8]
        chunk = png_bytes[i:i + 12 + n]
        if kind not in (b"tEXt", b"iTXt", b"zTXt", b"tIME"):
            out.extend(chunk)
        i += 12 + n
    return bytes(out)


def _fig_to_clean_png(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor(), metadata={"Software": None})
    plt.close(fig)
    return _strip_png_text_chunks(buf.getvalue())


# =============================================================================
# 1. WORKBOOK: torrens_fy2028_ulr_reopener_model.xlsx
# =============================================================================

def _thin_border() -> Border:
    s = Side(style="thin", color=BORDER_HEX)
    return Border(left=s, right=s, top=s, bottom=s)


def _style_hdr(ws, row_idx: int, c1: int, c2: int, fill_hex: str = NAVY) -> None:
    fill = PatternFill("solid", fgColor=fill_hex)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    bdr = _thin_border()
    for c in range(c1, c2 + 1):
        cell = ws.cell(row_idx, c)
        cell.fill = fill
        cell.font = font
        cell.border = bdr
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row_idx].height = 24


def _style_data_row(ws, row_idx: int, c1: int, c2: int, zebra: bool = False, bold: bool = False) -> None:
    fill = PatternFill("solid", fgColor=ZEBRA) if zebra else PatternFill(fill_type=None)
    font = Font(name="Calibri", size=10, bold=bold, color="0F172A")
    bdr = _thin_border()
    for c in range(c1, c2 + 1):
        cell = ws.cell(row_idx, c)
        if zebra:
            cell.fill = fill
        cell.font = font
        cell.border = bdr


def _autosize_sheet(ws, min_w: int = 12, max_w: int = 44) -> None:
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        best = min_w
        for cell in col:
            if cell.row <= 3 and cell.column == 1:
                continue  # ignore long banner title in column A
            val = str(cell.value or "")
            if val.startswith("="):
                val = "123,456.78"
            best = max(best, min(max_w, len(val) + 4))
        ws.column_dimensions[col_letter].width = best


def build_workbook(figs: dict, out_path: str) -> None:
    wb = openpyxl.Workbook()

    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    ol = figs["outlook"]
    etl = figs["etl"]
    rt = figs["routes"]

    # -------------------------------------------------------------------------
    # TAB 1: Reopener_Determination (Active landing sheet)
    # -------------------------------------------------------------------------
    ws0 = wb.active
    ws0.title = "Reopener_Determination"
    ws0.views.sheetView[0].showGridLines = True

    ws0["A1"] = "TORRENS VALLEY ENERGY CO-OPERATIVE LTD -- FY2028 TO FY2031 ULR STATUTORY REOPENER MODEL"
    ws0["A1"].font = Font(name="Calibri", size=13, bold=True, color=NAVY)
    ws0["A2"] = "Schedule TVEC-ULR-2028 | As-Of 14 February 2028 | Prepared by Travis Chavez (Head of Network Regulatory Affairs and Energy Balance)"
    ws0["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=MUTED)

    # Single-sentence determination call
    ws0["A4"] = "STATUTORY DETERMINATION:"
    ws0["A4"].font = Font(name="Calibri", size=10.5, bold=True, color=NAVY)
    ws0["B4"] = (
        "File the statutory tariff reopener for Torrens Valley Energy Co-operative Ltd effective FY2029, "
        "rejecting deferral to FY2030, FY2031, or no reopener."
    )
    ws0["B4"].font = Font(name="Calibri", size=10.5, bold=True, color=AMBER_FG)
    for col_i in range(1, 7):
        ws0.cell(4, col_i).fill = PatternFill("solid", fgColor=AMBER_BG)
        ws0.cell(4, col_i).border = _thin_border()
    ws0.merge_cells("B4:F4")
    ws0.row_dimensions[4].height = 24

    # Executive Determination KPI Block (live formulas linked to downstream tabs)
    ws0["A6"] = "Key Regulatory Determination Metrics"
    ws0["A6"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    headers_kpi = ["Metric", "Value", "Unit", "Defensible Band / Threshold", "Source Tab"]
    for c, h in enumerate(headers_kpi, start=1):
        ws0.cell(7, c, h)
    _style_hdr(ws0, 7, 1, 5)

    m29 = figs["ulr_pct_exact"]["FY2029"] - figs["ulr_ceiling_pct"]
    m30 = figs["ulr_pct_exact"]["FY2030"] - figs["ulr_ceiling_pct"]
    m31 = figs["ulr_pct_exact"]["FY2031"] - figs["ulr_ceiling_pct"]
    kpi_rows = [
        ("First Statutory Reopener Trigger Year", "=ULR_Trajectory_FY28_31!B16", "Fiscal Year", "Earliest year >= 8.50% ceiling", "ULR_Trajectory_FY28_31", "@"),
        ("FY2028 Projected ULR", "=ULR_Trajectory_FY28_31!B11", "percent", "Below 8.50% statutory ceiling", "ULR_Trajectory_FY28_31", "0.00"),
        ("FY2029 Projected ULR (First Breach)", "=ULR_Trajectory_FY28_31!C11", "percent", f"Exceeds 8.50% ceiling ({m29:+.2f} pp)", "ULR_Trajectory_FY28_31", "0.00"),
        ("FY2030 Projected ULR", "=ULR_Trajectory_FY28_31!D11", "percent", f"Exceeds 8.50% ceiling ({m30:+.2f} pp)", "ULR_Trajectory_FY28_31", "0.00"),
        ("FY2031 Projected ULR", "=ULR_Trajectory_FY28_31!E11", "percent", f"Exceeds 8.50% ceiling ({m31:+.2f} pp)", "ULR_Trajectory_FY28_31", "0.00"),
        ("MV Fault Endogenous Branching Ratio (eta)", "=MV_Fault_Cascades!B6", "ratio", f"{s1['bands']['eta'][0]:.4f} to {s1['bands']['eta'][1]:.4f}", "MV_Fault_Cascades", "0.0000"),
        ("MV Feeder Cascading Fault Loss (FY2029)", "=MV_Fault_Cascades!C14", "GWh/yr", f"{s1['bands']['fy2029_gwh'][0]:.2f} to {s1['bands']['fy2029_gwh'][1]:.2f} GWh", "MV_Fault_Cascades", "0.00"),
        ("MV Feeder Cascading Fault Loss (FY2031)", "=MV_Fault_Cascades!E14", "GWh/yr", f"{s1['bands']['fy2031_gwh'][0]:.2f} to {s1['bands']['fy2031_gwh'][1]:.2f} GWh", "MV_Fault_Cascades", "0.00"),
        ("Continuous-Time Current Slew Power E[(dI/dt)^2]", "=Harmonic_Eddy_Loss!E11", "A^2/hr^2", f"{s2['bands']['slew_ms_a2hr2'][0]:,.0f} to {s2['bands']['slew_ms_a2hr2'][1]:,.0f} A^2/hr^2", "Harmonic_Eddy_Loss", "#,##0.0"),
        ("Harmonic Eddy-Current Loss (FY2030)", "=Harmonic_Eddy_Loss!D18", "GWh/yr", f"{s2['bands']['fy2030_gwh'][0]:.2f} to {s2['bands']['fy2030_gwh'][1]:.2f} GWh", "Harmonic_Eddy_Loss", "0.00"),
        ("Harmonic Eddy-Current Loss (FY2031)", "=Harmonic_Eddy_Loss!E18", "GWh/yr", f"{s2['bands']['fy2031_gwh'][0]:.2f} to {s2['bands']['fy2031_gwh'][1]:.2f} GWh", "Harmonic_Eddy_Loss", "0.00"),
        ("Community BESS FY2031 Annual Delta R", "=BESS_Impedance_Fatigue!E13", "mOhm/yr", f"{s3['bands']['delta_r_fy2031_mohm'][0]:.2f} to {s3['bands']['delta_r_fy2031_mohm'][1]:.2f} mOhm", "BESS_Impedance_Fatigue", "0.00"),
        ("Community BESS Ohmic Loss (FY2030)", "=BESS_Impedance_Fatigue!D15", "GWh/yr", f"{s3['bands']['fy2030_gwh'][0]:.2f} to {s3['bands']['fy2030_gwh'][1]:.2f} GWh", "BESS_Impedance_Fatigue", "0.00"),
        ("Community BESS Ohmic Loss (FY2031)", "=BESS_Impedance_Fatigue!E15", "GWh/yr", f"{s3['bands']['fy2031_gwh'][0]:.2f} to {s3['bands']['fy2031_gwh'][1]:.2f} GWh", "BESS_Impedance_Fatigue", "0.00"),
    ]
    for idx, (m, fml, u, bnd, src, nfmt) in enumerate(kpi_rows, start=8):
        ws0.cell(idx, 1, m)
        ws0.cell(idx, 2, fml).number_format = nfmt
        ws0.cell(idx, 3, u)
        ws0.cell(idx, 4, bnd)
        ws0.cell(idx, 5, src)
        _style_data_row(ws0, idx, 1, 5, zebra=(idx % 2 == 1), bold=(idx in (8, 10)))
        if idx == 8:
            ws0.cell(idx, 2).fill = PatternFill("solid", fgColor=AMBER_BG)
            ws0.cell(idx, 2).font = Font(name="Calibri", size=10.5, bold=True, color=AMBER_FG)
        ws0.cell(idx, 2).alignment = Alignment(horizontal="right")

    # Summary Trajectory Mirror Table on Tab 1
    ws0["A24"] = "FY2028 to FY2031 Annual Loss Profile and Statutory ULR Summary"
    ws0["A24"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    sum_hdr = ["Component", "FY2028", "FY2029", "FY2030", "FY2031", "Unit"]
    for c, h in enumerate(sum_hdr, start=1):
        ws0.cell(25, c, h)
    _style_hdr(ws0, 25, 1, 6)
    mirror = [
        ("MV Feeder Cascading Fault Loss (E_cascade)", 5, "0.00", "GWh/yr"),
        ("Harmonic Eddy-Current Loss (E_eddy)", 6, "0.00", "GWh/yr"),
        ("Community BESS Ohmic Loss (E_bess)", 7, "0.00", "GWh/yr"),
        ("Fixed Iron-Core and Station Aux Loss", 8, "0.00", "GWh/yr"),
        ("Total Unrecovered Distribution Loss", 9, "0.00", "GWh/yr"),
        ("Net Billed Metered Sales (Gross - E_cascade)", 10, "#,##0.00", "GWh/yr"),
        ("Projected Statutory ULR (%)", 11, "0.00", "percent"),
        ("Variance vs 8.50% Reopener Ceiling (pp)", 13, "+0.00;-0.00;0.00", "pp"),
        ("Statutory Reopener Status", 14, "@", "Determination"),
    ]
    for off, (lbl, src_row, nfmt, unit) in enumerate(mirror, start=26):
        ws0.cell(off, 1, lbl)
        for ci, col_l in enumerate(("B", "C", "D", "E"), start=2):
            cell = ws0.cell(off, ci, f"=ULR_Trajectory_FY28_31!{col_l}{src_row}")
            cell.number_format = nfmt
            cell.alignment = Alignment(horizontal="right" if nfmt != "@" else "center")
        ws0.cell(off, 6, unit)
        _style_data_row(ws0, off, 1, 6, zebra=(off % 2 == 1), bold=(lbl.startswith("Projected") or lbl.startswith("Total") or lbl.startswith("Statutory")))
        if lbl.startswith("Statutory"):
            ws0.cell(off, 2).fill = PatternFill("solid", fgColor=GREEN_BG)
            ws0.cell(off, 2).font = Font(name="Calibri", size=10, bold=True, color=GREEN_FG)
            for ci in (3, 4, 5):
                ws0.cell(off, ci).fill = PatternFill("solid", fgColor=AMBER_BG)
                ws0.cell(off, ci).font = Font(name="Calibri", size=10, bold=True, color=AMBER_FG)
    ws0.freeze_panes = "A8"
    _autosize_sheet(ws0)
    ws0.column_dimensions["A"].width = 46

    # -------------------------------------------------------------------------
    # TAB 2: Regulatory_Parameters
    # -------------------------------------------------------------------------
    ws1 = wb.create_sheet("Regulatory_Parameters")
    ws1["A1"] = "Schedule TVEC-ULR-2028 Filed Regulatory and Network Outlook Parameters"
    ws1["A1"].font = Font(name="Calibri", size=12, bold=True, color=NAVY)
    ws1["A2"] = "Source: schedule_tvec_ulr_2028.pdf and tvec_fy2028_2031_network_outlook.xlsx"
    ws1["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=MUTED)

    p_hdr = ["Parameter", "FY2028", "FY2029", "FY2030", "FY2031", "Unit"]
    for c, h in enumerate(p_hdr, start=1):
        ws1.cell(4, c, h)
    _style_hdr(ws1, 4, 1, 6)

    param_rows = [
        ("Gross Metered Sales Baseline (E_gross_sales)", [ol["gross_sales_gwh"][y] for y in YEARS], "#,##0.0", "GWh/yr"),
        ("Fixed Iron-Core and Station Aux Loss (E_core_fixed)", [figs["e_core_fixed_gwh"]] * 4, "0.00", "GWh/yr"),
        ("Statutory ULR Reopener Ceiling", [figs["ulr_ceiling_pct"]] * 4, "0.00", "percent"),
        ("MV Feeder Circuit-Length Scale (L_y)", [ol["l_scale"][y] for y in YEARS], "0.00", "ratio"),
        ("MV Distributed-Inverter Fault-Infeed Ratio (phi_y)", [ol["phi"][y] for y in YEARS], "0.00", "ratio"),
        ("Inverter Harmonic Current Growth Factor (gamma_y)", [ol["gamma"][y] for y in YEARS], "0.00", "ratio"),
        ("Active Community BESS Fleet Racks (N_racks)", [ol["n_racks_fy"][y] for y in YEARS], "#,##0", "racks"),
        ("Community BESS Fleet RMS Current (I_rms)", [ol["i_rms_fy"][y] for y in YEARS], "#,##0", "A"),
    ]
    for r_i, (lbl, vals, nfmt, unit) in enumerate(param_rows, start=5):
        ws1.cell(r_i, 1, lbl)
        for ci, v in enumerate(vals, start=2):
            c_obj = ws1.cell(r_i, ci, v)
            c_obj.number_format = nfmt
            c_obj.alignment = Alignment(horizontal="right")
        ws1.cell(r_i, 6, unit)
        _style_data_row(ws1, r_i, 1, 6, zebra=(r_i % 2 == 1))

    ws1["A15"] = "Fixed Physical and Contract Constants"
    ws1["A15"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for c, h in enumerate(("Constant", "Value", "Unit", "Reference"), start=1):
        ws1.cell(16, c, h)
    _style_hdr(ws1, 16, 1, 4)
    consts = [
        ("Active MV Distribution Feeders (N_feeders)", ol["n_feeders"], "feeders", "Schedule Sec 2.1", "0"),
        ("Operating Hours per Fiscal Year", ol["hours_per_year"], "hours/yr", "Schedule Sec 2.1-2.3", "#,##0"),
        ("IEEE C57.110 Eddy Loss Coefficient (c_eddy)", ol["c_eddy"], "W / (A^2/hr^2)", "Schedule Sec 2.2", "0.0000"),
        ("Fresh Commissioned BESS Resistance (R_0)", ol["r0_mohm"], "mOhm", "Schedule Sec 2.3", "0.00"),
        ("Historical Archive Horizon (2025 to 2027)", 26280.0, "hours/feeder", "Schedule Sec 2.1", "#,##0"),
        ("5-Minute NEM Intervals per Year", 105120, "intervals/yr", "Schedule Sec 2.3", "#,##0"),
    ]
    for r_i, (lbl, v, u, ref, nfmt) in enumerate(consts, start=17):
        ws1.cell(r_i, 1, lbl)
        c_obj = ws1.cell(r_i, 2, v)
        c_obj.number_format = nfmt
        c_obj.alignment = Alignment(horizontal="right")
        ws1.cell(r_i, 3, u)
        ws1.cell(r_i, 4, ref)
        _style_data_row(ws1, r_i, 1, 4, zebra=(r_i % 2 == 1))
    ws1.freeze_panes = "A5"
    _autosize_sheet(ws1)
    ws1.column_dimensions["A"].width = 48

    # -------------------------------------------------------------------------
    # TAB 3: MV_Fault_Cascades
    # -------------------------------------------------------------------------
    ws2 = wb.create_sheet("MV_Fault_Cascades")
    ws2["A1"] = "Medium-Voltage Feeder Cascading Fault Loss Model (Schedule Section 2.1)"
    ws2["A1"].font = Font(name="Calibri", size=12, bold=True, color=NAVY)
    ws2["A2"] = "Source: conformed mv_fault_events_2025_2027.sqlite via torrens_energy_balance_etl.py"
    ws2["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=MUTED)

    for c, h in enumerate(("Parameter / Diagnostic", "Estimate", "Unit", "Interpretation"), start=1):
        ws2.cell(4, c, h)
    _style_hdr(ws2, 4, 1, 4)

    d1 = s1["diagnostics"]
    s1_meta = [
        ("Exogenous Primary Arrival Rate (mu_0)", s1["mu0_per_fdr_hr"], "faults / feeder-hr", "Stationary exogenous primary trigger rate (Hawkes MLE)", "0.000000"),
        ("Endogenous Cascade Branching Ratio (eta)", s1["eta"], "secondary / fault", "Expected secondary faults per confirmed fault (geometric pole)", "0.0000"),
        ("Exponential Cascade Decay Rate (omega)", s1["omega_per_hr"], "1 / hour", "Mean inter-cascade propagation delay 2.16 hours", "0.0000"),
        ("Mean Fault Energy Loss (MWh_per_fault)", d1["mean_mwh_per_fault"], "MWh / fault", "Arithmetic mean across 7,695 conformed archive events", "0.0000"),
        ("Empirical 168-hr Weekly Fano Factor", d1["fano_168_empirical"], "Var / Mean", "Severe overdispersion vs Poisson 1.00; matches Hawkes 1/(1-eta)^2", "0.00"),
        ("Hawkes Asymptotic Fano Factor 1/(1-eta)^2", "=1/((1-B6)^2)", "Var / Mean", "Theoretical long-window clustering index from fitted eta", "0.00"),
        ("Hawkes vs Homogeneous Poisson LRT Statistic", d1["hawkes_vs_poisson_lrt"], "2 * delta LL", "Overwhelming rejection of memoryless Poisson arrival assumption", "#,##0.0"),
    ]
    for r_i, (lbl, v, u, note, nfmt) in enumerate(s1_meta, start=5):
        ws2.cell(r_i, 1, lbl)
        c_obj = ws2.cell(r_i, 2, v)
        c_obj.number_format = nfmt
        c_obj.alignment = Alignment(horizontal="right")
        ws2.cell(r_i, 3, u)
        ws2.cell(r_i, 4, note)
        _style_data_row(ws2, r_i, 1, 4, zebra=(r_i % 2 == 1), bold=(r_i == 6))

    # FY2028-FY2031 Live Projection Block
    ws2["A13"] = "Projected Annual MV Cascading Fault Energy Loss (GWh/yr)"
    ws2["A13"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for c, h in enumerate(("Specification", "FY2028", "FY2029", "FY2030", "FY2031", "Notes"), start=1):
        ws2.cell(13, c, h)
    _style_hdr(ws2, 13, 1, 6)

    # Row 14: Primary Hawkes Geometric Branching Pole (LIVE FORMULA!)
    ws2.cell(14, 1, "Self-Exciting Hawkes Branching Cascade (Primary)")
    for ci, col_l in enumerate(("B", "C", "D", "E"), start=2):
        # E_cascade = 12 * 8760 * (mu0 * L_y / (1 - eta * phi_y)) * MWh_per_fault / 1000
        fml = f"=Regulatory_Parameters!$B$17*Regulatory_Parameters!$B$18*($B$5*Regulatory_Parameters!{col_l}$8/(1-$B$6*Regulatory_Parameters!{col_l}$9))*$B$8/1000"
        c_obj = ws2.cell(14, ci, fml)
        c_obj.number_format = "0.00"
        c_obj.alignment = Alignment(horizontal="right")
    ws2.cell(14, 6, "Schedule Sec 2.1 exact equilibrium mu_0 * L_y / (1 - eta * phi_y)")
    _style_data_row(ws2, 14, 1, 6, bold=True)

    # Comparison rows (shortcuts for audit comparison)
    comp_s1 = [
        ("Linear Fault-Infeed Scaling (Shortcut: Lambda * L_y * phi_y)", s1["shortcuts"]["rigorous"]["yr"], "Ignores branching pole; refuted by Fano 8.17"),
        ("First-Generation 3-hr Burst Split (Partial Shortcut)", s1["shortcuts"]["one_fact"]["yr"], "Misses higher-order cascade generations"),
        ("Constant Historical Rate (Circuit-Length Scale Only)", s1["shortcuts"]["hurried"]["yr"], "Omits inverter fault-infeed scaling entirely"),
    ]
    for r_i, (lbl, ydict, note) in enumerate(comp_s1, start=15):
        ws2.cell(r_i, 1, lbl)
        for ci, yr in enumerate(YEARS, start=2):
            c_obj = ws2.cell(r_i, ci, round(ydict[yr], 4))
            c_obj.number_format = "0.00"
            c_obj.alignment = Alignment(horizontal="right")
        ws2.cell(r_i, 6, note)
        _style_data_row(ws2, r_i, 1, 6, zebra=(r_i % 2 == 1))

    # 12-Feeder Historical Archive Diagnostics
    ws2["A20"] = "2025 to 2027 Conformed Feeder-Level Clustering Summary"
    ws2["A20"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for c, h in enumerate(("Feeder ID", "Staged Faults (3-yr)", "Mean Rate (faults/yr)", "Empirical 168-hr Fano"), start=1):
        ws2.cell(21, c, h)
    _style_hdr(ws2, 21, 1, 4)
    for off, fs in enumerate(d1["feeder_stats"], start=22):
        ws2.cell(off, 1, fs["feeder_id"])
        ws2.cell(off, 2, fs["staged_events"]).number_format = "#,##0"
        ws2.cell(off, 3, f"=B{off}/3").number_format = "0.0"
        ws2.cell(off, 4, fs["fano_168"]).number_format = "0.00"
        _style_data_row(ws2, off, 1, 4, zebra=(off % 2 == 1))
    tot_r = 22 + len(d1["feeder_stats"])
    ws2.cell(tot_r, 1, "Fleet Total / Mean")
    ws2.cell(tot_r, 2, f"=SUM(B22:B{tot_r-1})").number_format = "#,##0"
    ws2.cell(tot_r, 3, f"=SUM(C22:C{tot_r-1})").number_format = "0.0"
    ws2.cell(tot_r, 4, f"=AVERAGE(D22:D{tot_r-1})").number_format = "0.00"
    _style_data_row(ws2, tot_r, 1, 4, bold=True)
    ws2.freeze_panes = "A5"
    _autosize_sheet(ws2)
    ws2.column_dimensions["A"].width = 48

    # -------------------------------------------------------------------------
    # TAB 4: Harmonic_Eddy_Loss
    # -------------------------------------------------------------------------
    ws3 = wb.create_sheet("Harmonic_Eddy_Loss")
    ws3["A1"] = "Frequency-Dependent Harmonic Eddy-Current Loss Model (Schedule Section 2.2)"
    ws3["A1"].font = Font(name="Calibri", size=12, bold=True, color=NAVY)
    ws3["A2"] = "Source: conformed inverter_harmonic_current_polls_2025_2027.ndjson (8,400 irregular SCADA polls, mean dt = 1.00 hr)"
    ws3["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=MUTED)

    for c, h in enumerate(("Mode #", "Recovered Freq (cyc/hr)", "Period (min)", "Fitted Amplitude (A)", "Slew Power 0.5*(2*pi*f*A)^2 (A^2/hr^2)", "Share of Slew (%)", "Regime vs 0.50 cyc/hr Mean Nyquist"), start=1):
        ws3.cell(4, c, h)
    _style_hdr(ws3, 4, 1, 7)

    d2 = s2["diagnostics"]
    for idx, m in enumerate(d2["modes"], start=5):
        ws3.cell(idx, 1, f"Mode {m['mode_idx']}")
        ws3.cell(idx, 2, m["freq_cyc_hr"]).number_format = "0.0000"
        ws3.cell(idx, 3, f"=60/B{idx}").number_format = "0.0"
        ws3.cell(idx, 4, m["amp_amps"]).number_format = "0.000"
        ws3.cell(idx, 5, f"=0.5*((2*PI()*B{idx})^2)*(D{idx}^2)").number_format = "#,##0.0"
        ws3.cell(idx, 6, f"=E{idx}/$E$11").number_format = "0.0%"
        ws3.cell(idx, 7, "Above Mean Nyquist (Unaliased)" if m["above_mean_nyquist"] else "Below Mean Nyquist")
        _style_data_row(ws3, idx, 1, 7, zebra=(idx % 2 == 1), bold=m["above_mean_nyquist"])

    # Row 11: Total continuous-time mean-square slew rate
    ws3.cell(11, 1, "Total Continuous-Time Mean-Square Slew Rate E[(dI/dt)^2]")
    ws3.cell(11, 5, "=SUM(E5:E8)").number_format = "#,##0.0"
    ws3.cell(11, 6, "=SUM(F5:F8)").number_format = "0.0%"
    ws3.cell(11, 7, f"4-mode R^2 = {d2['r2_unaliased_4modes']:.4f} vs sub-Nyquist R^2 = {d2['r2_sub_nyquist_only']:.4f}")
    _style_data_row(ws3, 11, 1, 7, bold=True)

    # Row 17: FY2028-FY2031 Eddy Loss Projection Table
    ws3["A16"] = "Projected Annual Harmonic Eddy-Current Loss (GWh/yr)"
    ws3["A16"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for c, h in enumerate(("Estimator", "FY2028", "FY2029", "FY2030", "FY2031", "Slew Power (A^2/hr^2)", "Assessment"), start=1):
        ws3.cell(17, c, h)
    _style_hdr(ws3, 17, 1, 7)

    # Row 18: Primary Lomb-Scargle + Simultaneous OLS (LIVE FORMULA!)
    ws3.cell(18, 1, "Unaliased Non-Uniform Spectral Estimation (Primary)")
    for ci, col_l in enumerate(("B", "C", "D", "E"), start=2):
        # E_eddy = 12 * c_eddy * (gamma_y^2) * E[(dI/dt)^2] * 8760 / 1e6
        fml = f"=Regulatory_Parameters!$B$17*Regulatory_Parameters!$B$19*(Regulatory_Parameters!{col_l}$10^2)*$E$11*Regulatory_Parameters!$B$18/1000000"
        c_obj = ws3.cell(18, ci, fml)
        c_obj.number_format = "0.00"
        c_obj.alignment = Alignment(horizontal="right")
    ws3.cell(18, 6, "=$E$11").number_format = "#,##0.0"
    ws3.cell(18, 7, "Captures 1.415 and 2.685 cyc/hr modes cleanly")
    _style_data_row(ws3, 18, 1, 7, bold=True)

    comp_s2 = [
        ("30-min Cubic Spline Interpolation + Gradient (Shortcut)", s2["shortcuts"]["rigorous"], "Low-pass filters out sub-Nyquist modes (-97.6%)"),
        ("Shortest-Gap Finite Differences dt <= 0.50 hr (Partial Shortcut)", s2["shortcuts"]["one_fact"], "Sinc-attenuated over finite gaps (-90.3%)"),
        ("1-Hour Uniform Grid Resampling + FFT (Quick Shortcut)", s2["shortcuts"]["hurried"], "Hard Nyquist cutoff at 0.50 cyc/hr (-98.4%)"),
    ]
    for r_i, (lbl, obj, note) in enumerate(comp_s2, start=19):
        ws3.cell(r_i, 1, lbl)
        for ci, yr in enumerate(YEARS, start=2):
            c_obj = ws3.cell(r_i, ci, round(obj["yr"][yr], 4))
            c_obj.number_format = "0.00"
            c_obj.alignment = Alignment(horizontal="right")
        ws3.cell(r_i, 6, round(obj["slew_ms"], 1)).number_format = "#,##0.0"
        ws3.cell(r_i, 7, note)
        _style_data_row(ws3, r_i, 1, 7, zebra=(r_i % 2 == 1))
    ws3.freeze_panes = "A5"
    _autosize_sheet(ws3)
    ws3.column_dimensions["A"].width = 48

    # -------------------------------------------------------------------------
    # TAB 5: BESS_Impedance_Fatigue
    # -------------------------------------------------------------------------
    ws4 = wb.create_sheet("BESS_Impedance_Fatigue")
    ws4["A1"] = "Community BESS Cycle-Fatigue Resistance Growth and Ohmic Loss (Schedule Section 2.3)"
    ws4["A1"].font = Font(name="Calibri", size=12, bold=True, color=NAVY)
    ws4["A2"] = "Source: 48 racks (27,648 5-min NEM SoC rows + 144 EIS tests) and 23,040 FY2028-FY2031 dispatch profile rows"
    ws4["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=MUTED)

    for c, h in enumerate(("Cycle-Fatigue Model", "Fitted alpha", "Fitted Exponent beta", "48-Rack EIS R^2", "FY2031 Delta R (mOhm)", "FY2031 E_bess (GWh)"), start=1):
        ws4.cell(4, c, h)
    _style_hdr(ws4, 4, 1, 6)

    d3 = s3["diagnostics"]
    s3_models = [
        ("ASTM E1049 4-pt Rainflow Closed-Loop Hysteresis (Primary)", s3["alpha"], s3["beta"], s3["r2"], s3["delta_r_yr_mohm"]["FY2031"], s3["ebess_gwh"]["FY2031"]),
        ("Local Peak-to-Valley Turning-Point Power Law (Partial Shortcut)", s3["shortcuts"]["one_fact"]["alpha"], s3["shortcuts"]["one_fact"]["beta"], d3["r2_local_tp"], s3["shortcuts"]["one_fact"]["dr31"], s3["shortcuts"]["one_fact"]["yr"]["FY2031"]),
        ("Daily Max-Minus-Min DoD Power Law (Shortcut)", s3["shortcuts"]["rigorous"]["alpha"], s3["shortcuts"]["rigorous"]["beta"], d3["r2_daily_maxmin"], s3["shortcuts"]["rigorous"]["dr31"], s3["shortcuts"]["rigorous"]["yr"]["FY2031"]),
        ("Linear Equivalent Full Cycles (EFC) Throughput (Quick Shortcut)", s3["shortcuts"]["hurried"]["alpha"], 1.0, d3["r2_efc_linear"], s3["shortcuts"]["hurried"]["dr31"], s3["shortcuts"]["hurried"]["yr"]["FY2031"]),
    ]
    for r_i, (lbl, a_v, b_v, r2_v, dr31_v, eb31_v) in enumerate(s3_models, start=5):
        ws4.cell(r_i, 1, lbl)
        ws4.cell(r_i, 2, a_v).number_format = "0.00000"
        ws4.cell(r_i, 3, b_v).number_format = "0.000"
        ws4.cell(r_i, 4, r2_v).number_format = "0.0000"
        ws4.cell(r_i, 5, dr31_v).number_format = "0.00"
        ws4.cell(r_i, 6, eb31_v).number_format = "0.00"
        _style_data_row(ws4, r_i, 1, 6, zebra=(r_i % 2 == 1), bold=(r_i == 5))

    # Row 11: FY2028-FY2031 Live Cumulative Resistance & Ohmic Loss Calculation
    ws4["A10"] = "FY2028 to FY2031 Fleet Resistance Accumulation and Ohmic Loss Schedule (Live Formulas)"
    ws4["A10"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for c, h in enumerate(("Metric", "FY2028", "FY2029", "FY2030", "FY2031", "Unit"), start=1):
        ws4.cell(11, c, h)
    _style_hdr(ws4, 11, 1, 6)

    # Row 12: Annualized Rainflow Stress Integral sum(w * DoD^beta) * (105120 / 5760)
    ws4.cell(12, 1, "Annualized Rainflow Stress Integral S_RF(y)")
    for ci, yr in enumerate(YEARS, start=2):
        ws4.cell(12, ci, d3["fy_rainflow_stress"][yr]).number_format = "#,##0.00"
    ws4.cell(12, 6, "stress units/yr")
    _style_data_row(ws4, 12, 1, 6)

    # Row 13: Annual Resistance Growth Delta R(y) = alpha * S_RF(y)
    ws4.cell(13, 1, "Annual Internal Resistance Growth Delta R(y)")
    for ci, col_l in enumerate(("B", "C", "D", "E"), start=2):
        ws4.cell(13, ci, f"=$B$5*{col_l}12").number_format = "0.00"
    ws4.cell(13, 6, "mOhm/yr")
    _style_data_row(ws4, 13, 1, 6, zebra=True, bold=True)

    # Row 14: Cumulative End-of-Year Resistance R_int(y) = R_0 + sum Delta R
    ws4.cell(14, 1, "Cumulative Fleet Internal Resistance R_int(y)")
    ws4.cell(14, 2, "=Regulatory_Parameters!$B$20+B13").number_format = "0.00"
    ws4.cell(14, 3, "=B14+C13").number_format = "0.00"
    ws4.cell(14, 4, "=C14+D13").number_format = "0.00"
    ws4.cell(14, 5, "=D14+E13").number_format = "0.00"
    ws4.cell(14, 6, "mOhm")
    _style_data_row(ws4, 14, 1, 6)

    # Row 15: Annual Community BESS Ohmic Loss E_bess(y) = N_racks * (R_int * 1e-3) * I_rms^2 * 8760 / 1e9
    ws4.cell(15, 1, "Annual Community BESS Ohmic Loss E_bess(y)")
    for ci, col_l in enumerate(("B", "C", "D", "E"), start=2):
        fml = f"=Regulatory_Parameters!{col_l}$11*({col_l}14*0.001)*(Regulatory_Parameters!{col_l}$12^2)*Regulatory_Parameters!$B$18/1000000000"
        ws4.cell(15, ci, fml).number_format = "0.00"
    ws4.cell(15, 6, "GWh/yr")
    _style_data_row(ws4, 15, 1, 6, zebra=True, bold=True)

    # 48-Rack Historical EIS Diagnostic Ledger
    ws4["A18"] = "48-Rack Historical EIS Resistance Growth Diagnostic Ledger (2025 to 2027 Mean)"
    ws4["A18"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for c, h in enumerate(("Rack ID", "Observed EIS Delta R (mOhm/yr)", "Rainflow Stress S_RF", "Rainflow Pred (mOhm/yr)", "Daily Max-Min Pred (mOhm/yr)", "Annual EFC Cycles"), start=1):
        ws4.cell(19, c, h)
    _style_hdr(ws4, 19, 1, 6)
    for idx, rk in enumerate(d3["rack_table"], start=20):
        ws4.cell(idx, 1, rk["rack_id"])
        ws4.cell(idx, 2, rk["eis_mean_mohm_yr"]).number_format = "0.000"
        ws4.cell(idx, 3, rk["rf_stress_yr"]).number_format = "#,##0.0"
        ws4.cell(idx, 4, f"=$B$5*C{idx}").number_format = "0.000"
        ws4.cell(idx, 5, rk["daily_mm_pred_mohm_yr"]).number_format = "0.000"
        ws4.cell(idx, 6, rk["efc_ann_cycles"]).number_format = "#,##0.0"
        _style_data_row(ws4, idx, 1, 6, zebra=(idx % 2 == 1))
    ws4.freeze_panes = "A5"
    _autosize_sheet(ws4)
    ws4.column_dimensions["A"].width = 48

    # -------------------------------------------------------------------------
    # TAB 6: ULR_Trajectory_FY28_31
    # -------------------------------------------------------------------------
    ws5 = wb.create_sheet("ULR_Trajectory_FY28_31")
    ws5["A1"] = "Statutory Unrecovered Distribution Loss Ratio (ULR) Trajectory (FY2028 to FY2031)"
    ws5["A1"].font = Font(name="Calibri", size=12, bold=True, color=NAVY)
    ws5["A2"] = "Formula (Schedule Sec 3.1): ULR(y) = [E_cascade + E_eddy + E_bess + 18.00] / [E_gross_sales - E_cascade] * 100%"
    ws5["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=MUTED)

    for c, h in enumerate(("Line Item", "FY2028", "FY2029", "FY2030", "FY2031", "Unit"), start=1):
        ws5.cell(4, c, h)
    _style_hdr(ws5, 4, 1, 6)

    traj_rows = [
        (5, "MV Feeder Cascading Fault Loss (E_cascade)", lambda cl: f"=MV_Fault_Cascades!{cl}14", "0.00", "GWh/yr", False),
        (6, "Frequency-Dependent Harmonic Eddy Loss (E_eddy)", lambda cl: f"=Harmonic_Eddy_Loss!{cl}18", "0.00", "GWh/yr", False),
        (7, "Community BESS Electrochemical Ohmic Loss (E_bess)", lambda cl: f"=BESS_Impedance_Fatigue!{cl}15", "0.00", "GWh/yr", False),
        (8, "Fixed Iron-Core and Station Auxiliary Loss (E_core_fixed)", lambda cl: f"=Regulatory_Parameters!{cl}6", "0.00", "GWh/yr", False),
        (9, "Total Unrecovered Distribution Energy Loss (Numerator)", lambda cl: f"=SUM({cl}5:{cl}8)", "0.00", "GWh/yr", True),
        (10, "Net Billed Metered Sales (E_gross_sales - E_cascade)", lambda cl: f"=Regulatory_Parameters!{cl}5-{cl}5", "#,##0.00", "GWh/yr", False),
        (11, "Projected Statutory ULR (%)", lambda cl: f"=100*{cl}9/{cl}10", "0.00", "percent", True),
        (12, "Statutory Reopener Ceiling (%)", lambda cl: f"=Regulatory_Parameters!{cl}7", "0.00", "percent", False),
        (13, "Variance vs 8.50% Reopener Ceiling (pp)", lambda cl: f"={cl}11-{cl}12", "+0.00;-0.00;0.00", "pp", False),
        (14, "Reopener Threshold Status", lambda cl: f'=IF({cl}11>={cl}12,"BREACH","BELOW")', "@", "Flag", True),
    ]
    for r_i, lbl, fn, nfmt, u, is_b in traj_rows:
        ws5.cell(r_i, 1, lbl)
        for ci, cl in enumerate(("B", "C", "D", "E"), start=2):
            c_obj = ws5.cell(r_i, ci, fn(cl))
            c_obj.number_format = nfmt
            c_obj.alignment = Alignment(horizontal="right" if nfmt != "@" else "center")
        ws5.cell(r_i, 6, u)
        _style_data_row(ws5, r_i, 1, 6, zebra=(r_i % 2 == 1), bold=is_b)

    # Row 16: Live First Trigger Year Formula
    ws5.cell(16, 1, "Earliest Statutory Reopener Trigger Year")
    ws5.cell(16, 2, '=IF(B11>=B12,"FY2028",IF(C11>=C12,"FY2029",IF(D11>=D12,"FY2030",IF(E11>=E12,"FY2031","NO_REOPENER"))))')
    ws5.cell(16, 2).fill = PatternFill("solid", fgColor=AMBER_BG)
    ws5.cell(16, 2).font = Font(name="Calibri", size=11, bold=True, color=AMBER_FG)
    ws5.cell(16, 2).alignment = Alignment(horizontal="center")
    _style_data_row(ws5, 16, 1, 6, bold=True)
    ws5.cell(16, 2).fill = PatternFill("solid", fgColor=AMBER_BG)
    ws5.cell(16, 2).font = Font(name="Calibri", size=11, bold=True, color=AMBER_FG)

    # Sensitivity Comparison Table (Regulatory Decision Sensitivity)
    ws5["A19"] = "Alternative Estimation Comparison (Projected ULR % and Filing Trigger)"
    ws5["A19"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for c, h in enumerate(("Estimation Basis", "FY2028 (%)", "FY2029 (%)", "FY2030 (%)", "FY2031 (%)", "Resulting Filing Call"), start=1):
        ws5.cell(20, c, h)
    _style_hdr(ws5, 20, 1, 6)

    scen_rows = [
        ("Primary Filing Model (Hawkes MLE + Lomb-Scargle + Rainflow)", figs["ulr_pct_exact"], figs["decision_call"]),
        ("Linear MV Fault Scaling Only (Other Components Primary)", rt["drop_s1"]["ulr"], rt["drop_s1"]["call"]),
        ("Cubic-Spline Harmonic Eddy Only (Other Components Primary)", rt["drop_s2"]["ulr"], rt["drop_s2"]["call"]),
        ("Daily Max-Min BESS DoD Only (Other Components Primary)", rt["drop_s3"]["ulr"], rt["drop_s3"]["call"]),
        ("All Standard Shortcuts Combined (Linear + Spline + Daily DoD)", rt["rigorous_standard"]["ulr"], rt["rigorous_standard"]["call"]),
        ("Quick Baseline Combined (Constant Faults + 1-hr FFT + Linear EFC)", rt["hurried_quick"]["ulr"], rt["hurried_quick"]["call"]),
    ]
    for r_i, (lbl, udict, cll) in enumerate(scen_rows, start=21):
        ws5.cell(r_i, 1, lbl)
        for ci, yr in enumerate(YEARS, start=2):
            c_obj = ws5.cell(r_i, ci, round(udict[yr], 2))
            c_obj.number_format = "0.00"
            c_obj.alignment = Alignment(horizontal="right")
        ws5.cell(r_i, 6, cll).alignment = Alignment(horizontal="center")
        _style_data_row(ws5, r_i, 1, 6, zebra=(r_i % 2 == 1), bold=(r_i == 21))
    ws5.freeze_panes = "A5"
    _autosize_sheet(ws5)
    ws5.column_dimensions["A"].width = 54

    # -------------------------------------------------------------------------
    # TAB 7: ETL_Staging_Control
    # -------------------------------------------------------------------------
    ws6 = wb.create_sheet("ETL_Staging_Control")
    ws6["A1"] = "Operational Telemetry Conformation and Staging Control Ledger"
    ws6["A1"].font = Font(name="Calibri", size=12, bold=True, color=NAVY)
    ws6["A2"] = "Executed via torrens_energy_balance_etl.py v3.8.1 (Australia/Adelaide ACST/ACDT alignment, 6/6 validation PASS)"
    ws6["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=MUTED)

    etl_hdr = [
        "Telemetry Stream", "Source Export File", "Raw Rows", "Diag Quarantined",
        "Superseded Dups", "Stale Backfills Rej", "Unit Conversions", "16-bit Wraps",
        "Staged Rows", "UTC Window Start", "UTC Window End",
    ]
    for c, h in enumerate(etl_hdr, start=1):
        ws6.cell(4, c, h)
    _style_hdr(ws6, 4, 1, len(etl_hdr))

    stream_order = ("mv_fault_events", "harmonic_polls", "bess_soc_telemetry", "bess_eis_tests", "bess_fy_dispatch")
    for idx, sname in enumerate(stream_order, start=5):
        sm = etl["streams"][sname]
        vals = [
            sname, sm["source_file"], sm["raw_rows"], sm["quarantined_diagnostic"],
            sm["superseded_duplicates"], sm["stale_backfills_rejected"], sm["unit_conversions"],
            sm["sequence_rollovers_unwrapped"], sm["staged_rows"], sm["min_ts_utc"], sm["max_ts_utc"],
        ]
        for ci, v in enumerate(vals, start=1):
            cell = ws6.cell(idx, ci, v)
            if isinstance(v, int):
                cell.number_format = "#,##0"
                cell.alignment = Alignment(horizontal="right")
        _style_data_row(ws6, idx, 1, len(etl_hdr), zebra=(idx % 2 == 1))

    tot_e = 5 + len(stream_order)
    ws6.cell(tot_e, 1, "Total Conformed Telemetry")
    ws6.cell(tot_e, 2, "5 operational streams (3 non-ULR files excluded)")
    for ci in range(3, 10):
        cl = get_column_letter(ci)
        ws6.cell(tot_e, ci, f"=SUM({cl}5:{cl}{tot_e-1})").number_format = "#,##0"
    _style_data_row(ws6, tot_e, 1, len(etl_hdr), bold=True)
    ws6.freeze_panes = "A5"
    _autosize_sheet(ws6)

    # -------------------------------------------------------------------------
    # TAB 8: Method_Notes
    # -------------------------------------------------------------------------
    ws7 = wb.create_sheet("Method_Notes")
    ws7["A1"] = "Regulatory Methodology, Scope Exclusions, and Rounding Conventions"
    ws7["A1"].font = Font(name="Calibri", size=12, bold=True, color=NAVY)
    notes_items = [
        ("Governing Basis", "Schedule TVEC-ULR-2028 (Issued 10 February 2028; As-Of Cutoff 14 February 2028; approved by Travis Chavez)."),
        ("Telemetry Conformation", "All five operational streams were staged directly through torrens_energy_balance_etl.py (v3.8.1): diagnostic frames quarantined, ACST/ACDT timestamps including April autumn DST fold aligned to UTC, 16-bit sequence rollovers unwrapped, mixed engineering units converted, and superseded revisions/stale backfills screened."),
        ("Excluded Non-ULR Files", "Three utility files sit outside Schedule TVEC-ULR-2028 Sections 2 and 3 and were excluded: sa_relay_protection_calibration_2027.csv (substation protection relay bench tests), co_op_battery_inverter_warranty_2027.csv (vendor warranty tickets), and sa_streetlighting_luminaire_schedule_2028.xlsx (public unmetered streetlighting tariffs)."),
        ("MV Cascading Fault Model", f"Stationary exponential-kernel self-exciting Hawkes MLE across all 12 SA distribution feeders over 26,280 hours (2025-2027), projecting equilibrium rate mu_0 * L_y / (1 - eta * phi_y) per Schedule Section 2.1. Confirmed by empirical 168-hr Fano factor {d1['fano_168_empirical']:.2f} vs Poisson 1.00."),
        ("Harmonic Eddy Loss Model", f"Non-uniform Lomb-Scargle spectral scan plus continuous sub-grid variable-projection refinement and simultaneous harmonic OLS on raw irregular SCADA timestamps (mean dt = {d2['mean_dt_hr']:.2f} hr), resolving narrowband modes at {s2['freqs_cyc_hr'][0]:.4f}, {s2['freqs_cyc_hr'][1]:.4f}, {s2['freqs_cyc_hr'][2]:.4f}, and {s2['freqs_cyc_hr'][3]:.4f} cyc/hr (R^2 = {d2['r2_unaliased_4modes']:.4f}) without uniform-grid Nyquist aliasing."),
        ("Community BESS Fatigue Model", f"ASTM E1049-85 4-point Rainflow closed-loop hysteresis cycle extraction on 5-minute NEM SoC telemetry matched to 48-rack annual EIS impedance growth tests (R^2 = {s3['r2']:.4f}, beta = {s3['beta']:.3f}), accumulated from fresh R_0 = 3.5 mOhm across FY2028-FY2031 profiles."),
        ("Precision Convention", "All intermediate values carry full IEEE-754 double precision through final ULR percentage calculation per Schedule Section 3.2; displayed tables round energy to 2 decimals, ratios to 4 decimals, and ULR to 2 decimals."),
    ]
    for c, h in enumerate(("Topic", "Filing Convention and Audit Basis"), start=1):
        ws7.cell(3, c, h)
    _style_hdr(ws7, 3, 1, 2)
    for idx, (k, v) in enumerate(notes_items, start=4):
        ws7.cell(idx, 1, k).alignment = Alignment(vertical="top")
        ws7.cell(idx, 2, v).alignment = Alignment(wrap_text=True, vertical="top")
        _style_data_row(ws7, idx, 1, 2, zebra=(idx % 2 == 1))
        ws7.row_dimensions[idx].height = 38
    ws7.column_dimensions["A"].width = 28
    ws7.column_dimensions["B"].width = 96

    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Travis Chavez",
        last_by="Travis Chavez",
        created="2028-02-15T01:14:20Z",
        modified="2028-02-15T04:28:46Z",
        title="Torrens Valley FY2028-FY2031 ULR Reopener Determination Model",
        excel=True,
        company=ORG_NAME,
    )


# =============================================================================
# 2. DECK CHARTS + SLIDE DECK: torrens_fy2028_ulr_regulatory_brief.pptx
# =============================================================================

def _make_chart_ulr_trajectory(figs: dict) -> bytes:
    yrs = list(YEARS)
    x = np.arange(len(yrs))
    s1 = [figs["step1"]["ecascade_gwh"][y] for y in yrs]
    s2 = [figs["step2"]["eeddy_gwh"][y] for y in yrs]
    s3 = [figs["step3"]["ebess_gwh"][y] for y in yrs]
    core_f = [figs["e_core_fixed_gwh"]] * 4
    ulr_g = [figs["ulr_pct_exact"][y] for y in yrs]
    ulr_r = [figs["routes"]["rigorous_standard"]["ulr"][y] for y in yrs]

    fig, ax1 = plt.subplots(figsize=(8.6, 4.4), facecolor="white")
    w = 0.50
    ax1.bar(x, core_f, w, label="Fixed Core and Aux (18 GWh)", color="#94A3B8")
    ax1.bar(x, s1, w, bottom=core_f, label="MV Cascading Faults (E_cascade)", color="#1D4ED8")
    b2 = [core_f[i] + s1[i] for i in range(4)]
    ax1.bar(x, s2, w, bottom=b2, label="Harmonic Eddy Loss (E_eddy)", color="#0F766E")
    b3 = [b2[i] + s2[i] for i in range(4)]
    ax1.bar(x, s3, w, bottom=b3, label="Community BESS Ohmic (E_bess)", color="#D97706")

    ax1.set_xticks(x)
    ax1.set_xticklabels(yrs, fontsize=10, fontweight="bold", color="#102A43")
    ax1.set_ylabel("Unrecovered Energy Loss (GWh/yr)", fontsize=10, fontweight="bold", color="#102A43")
    ax1.set_ylim(0, 420)
    ax1.grid(axis="y", linestyle=":", alpha=0.45, color="#94A3B8")
    ax1.spines["top"].set_visible(False)

    ax2 = ax1.twinx()
    ax2.plot(x, ulr_g, color="#102A43", marker="o", linewidth=2.6, markersize=7.5, label="Filing ULR (%)")
    ax2.plot(x, ulr_r, color="#64748B", marker="s", linestyle="--", linewidth=1.8, markersize=5.5, label="Standard Shortcut ULR (%)")
    ax2.axhline(8.50, color="#B91C1C", linestyle="-.", linewidth=2.0, label="8.50% Statutory Ceiling")
    for i, v in enumerate(ulr_g):
        col_txt = "#B91C1C" if v >= 8.50 else "#102A43"
        lbl_v = f"{v:.2f}%\n(First Breach)" if i == 1 else f"{v:.2f}%"
        ax2.annotate(lbl_v, (x[i], v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9.0, fontweight="bold", color=col_txt)
    ax2.set_ylabel("Statutory ULR (%)", fontsize=10, fontweight="bold", color="#102A43")
    ax2.set_ylim(0, 13.5)
    ax2.spines["top"].set_visible(False)

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.8, frameon=True, facecolor="white", framealpha=0.92, ncol=2)
    ax1.set_title("Annual Unrecovered Loss Composition (GWh) and Statutory ULR Trajectory (%)", fontsize=11, fontweight="bold", color="#102A43", pad=10)
    fig.tight_layout()
    return _fig_to_clean_png(fig)


def _make_chart_step1_hawkes(figs: dict) -> bytes:
    d1 = figs["step1"]["diagnostics"]
    fstats = d1["feeder_stats"]
    yrs = list(YEARS)
    x = np.arange(len(yrs))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.1), facecolor="white")

    # Left: 12 feeders weekly Fano factor vs Poisson 1.00
    fids = [f["feeder_id"].replace("FDR_", "") for f in fstats]
    fanos = [f["fano_168"] for f in fstats]
    ax1.barh(np.arange(len(fids)), fanos, color="#1D4ED8", alpha=0.86)
    ax1.axvline(1.0, color="#B91C1C", linestyle="--", linewidth=1.8, label="Poisson Null (Fano = 1.0)")
    ax1.axvline(d1["fano_168_empirical"], color="#0F766E", linestyle="-.", linewidth=1.8, label=f"Fleet Empirical ({d1['fano_168_empirical']:.2f})")
    ax1.set_yticks(np.arange(len(fids)))
    ax1.set_yticklabels(fids, fontsize=8.2)
    ax1.set_xlabel("Weekly 168-hr Count Fano Factor (Var / Mean)", fontsize=9.2, fontweight="bold", color="#102A43")
    ax1.set_title("Every SA Feeder Exhibits Strong Self-Exciting Clustering", fontsize=10, fontweight="bold", color="#102A43")
    ax1.legend(loc="lower right", fontsize=8)
    ax1.grid(axis="x", linestyle=":", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Right: FY2028-FY2031 E_cascade Hawkes vs Linear vs 1-Gen
    g_y = [figs["step1"]["ecascade_gwh"][y] for y in yrs]
    lin_y = [figs["step1"]["shortcuts"]["rigorous"]["yr"][y] for y in yrs]
    g1_y = [figs["step1"]["shortcuts"]["one_fact"]["yr"][y] for y in yrs]
    ax2.plot(x, g_y, marker="o", linewidth=2.6, color="#1D4ED8", label=f"Hawkes Branching Pole (eta={figs['step1']['eta']:.4f})")
    ax2.plot(x, lin_y, marker="s", linestyle="--", linewidth=2.0, color="#64748B", label="Linear Infeed Scaling (Shortcut)")
    ax2.plot(x, g1_y, marker="^", linestyle=":", linewidth=2.0, color="#B91C1C", label="1-Gen 3-hr Burst Split (Partial)")
    for i in (1, 3):
        ax2.annotate(f"{g_y[i]:.2f}", (x[i], g_y[i]), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.8, fontweight="bold", color="#1D4ED8")
        ax2.annotate(f"{lin_y[i]:.2f}", (x[i], lin_y[i]), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8.4, fontweight="bold", color="#475569")
    ax2.set_xticks(x)
    ax2.set_xticklabels(yrs, fontsize=9.5, fontweight="bold")
    ax2.set_ylabel("Annual MV Cascading Fault Loss (GWh/yr)", fontsize=9.2, fontweight="bold", color="#102A43")
    ax2.set_ylim(25, 118)
    ax2.set_title("Geometric Pole 1/(1 - eta*phi_y) Diverges Above FY2029", fontsize=10, fontweight="bold", color="#102A43")
    ax2.legend(loc="upper left", fontsize=8)
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(w_pad=2.5)
    return _fig_to_clean_png(fig)


def _make_chart_step2_lomb(figs: dict) -> bytes:
    d2 = figs["step2"]["diagnostics"]
    modes = d2["modes"]
    yrs = list(YEARS)
    x = np.arange(len(yrs))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.1), facecolor="white")

    # Left: Unaliased spectral lines across 0..3.1 cyc/hr with 0.50 cyc/hr mean Nyquist boundary
    f_vals = [m["freq_cyc_hr"] for m in modes]
    a_vals = [m["amp_amps"] for m in modes]
    s_pct = [m["share_of_slew_pct"] for m in modes]
    bar_cols = ["#0F766E" if f > 0.50 else "#64748B" for f in f_vals]
    ax1.vlines(f_vals, 0, a_vals, colors=bar_cols, linewidth=4.2)
    ax1.scatter(f_vals, a_vals, color=bar_cols, s=55, zorder=5)
    ax1.axvline(0.50, color="#B91C1C", linestyle="--", linewidth=2.0, label="Mean Hourly Nyquist (0.50 cyc/hr)")
    ax1.axvspan(0.50, 3.15, color="#FEF2F2", alpha=0.45, label="Aliased Under Uniform 1-hr Resampling")
    label_pos = [
        (0.56, 37.5),
        (0.56, 29.5),
        (1.48, 22.5),
        (2.22, 18.2),
    ]
    for idx_m, (f, a, sp) in enumerate(zip(f_vals, a_vals, s_pct)):
        lbl = f"{f:.3f} cyc/hr ({sp:.1f}% slew)"
        tx, ty = label_pos[idx_m]
        if f < 0.50:
            ax1.annotate(lbl, (f, a), xytext=(tx, ty), fontsize=7.6, fontweight="bold", color="#475569",
                         arrowprops=dict(arrowstyle="->", color="#64748B", lw=0.9))
        else:
            ax1.annotate(f"{f:.3f} cyc/hr\n({sp:.1f}% slew)", (f, a), xytext=(tx, ty), fontsize=8.0, fontweight="bold", color="#0F766E")
    ax1.set_xlim(0.0, 3.15)
    ax1.set_ylim(0, 46)
    ax1.set_xlabel("Frequency (cycles / hour)", fontsize=9.2, fontweight="bold", color="#102A43")
    ax1.set_ylabel("Recovered Sinusoidal Amplitude (A)", fontsize=9.2, fontweight="bold", color="#102A43")
    ax1.set_title("Sub-Nyquist Modes Drive >99% of Continuous Slew Power", fontsize=10, fontweight="bold", color="#102A43")
    ax1.legend(loc="upper right", fontsize=7.8)
    ax1.grid(axis="y", linestyle=":", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Right: E_eddy FY2028-FY2031 bars (Lomb-Scargle vs Short-Gap FD vs Cubic Spline vs 1-hr FFT)
    g_y = [figs["step2"]["eeddy_gwh"][y] for y in yrs]
    fd_y = [figs["step2"]["shortcuts"]["one_fact"]["yr"][y] for y in yrs]
    sp_y = [figs["step2"]["shortcuts"]["rigorous"]["yr"][y] for y in yrs]
    w = 0.25
    ax2.bar(x - w, g_y, w, color="#0F766E", label="Unaliased Lomb-Scargle + OLS")
    ax2.bar(x, fd_y, w, color="#F59E0B", label="Short-Gap Finite Diff (dt<=0.5h)")
    ax2.bar(x + w, sp_y, w, color="#94A3B8", label="30-min Cubic Spline (Shortcut)")
    for i in (2, 3):
        ax2.annotate(f"{g_y[i]:.2f}", (x[i] - w, g_y[i]), textcoords="offset points", xytext=(0, 4), ha="center", fontsize=8.5, fontweight="bold", color="#0F766E")
    ax2.set_xticks(x)
    ax2.set_xticklabels(yrs, fontsize=9.5, fontweight="bold")
    ax2.set_ylabel("Annual Harmonic Eddy Loss (GWh/yr)", fontsize=9.2, fontweight="bold", color="#102A43")
    ax2.set_ylim(0, 78)
    ax2.set_title("Grid Resampling and Splines Understate E_eddy by 90% to 98%", fontsize=10, fontweight="bold", color="#102A43")
    ax2.legend(loc="upper left", fontsize=8)
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(w_pad=2.5)
    return _fig_to_clean_png(fig)


def _make_chart_step3_rainflow(figs: dict) -> bytes:
    d3 = figs["step3"]["diagnostics"]
    racks = d3["rack_table"]
    yrs = list(YEARS)
    x = np.arange(len(yrs))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.1), facecolor="white")

    # Left: 48-rack observed EIS vs predicted (Rainflow vs Daily Max-Min)
    obs = [r["eis_mean_mohm_yr"] for r in racks]
    p_rf = [r["rf_pred_mohm_yr"] for r in racks]
    p_dy = [r["daily_mm_pred_mohm_yr"] for r in racks]
    mx = max(max(obs), max(p_rf), max(p_dy)) * 1.08
    ax1.plot([0, mx], [0, mx], color="#102A43", linestyle="--", linewidth=1.2, alpha=0.7, label="Perfect Fit (45 deg)")
    ax1.scatter(obs, p_dy, color="#94A3B8", marker="x", s=44, alpha=0.85, label=f"Daily Max-Min DoD (R^2 = {d3['r2_daily_maxmin']:.3f})")
    ax1.scatter(obs, p_rf, color="#D97706", edgecolor="#78350F", marker="o", s=38, alpha=0.92, label=f"ASTM E1049 Rainflow (R^2 = {d3['r2_rainflow_4pt']:.4f})")
    ax1.set_xlabel("Observed 2025-2027 EIS Delta R (mOhm/yr)", fontsize=9.2, fontweight="bold", color="#102A43")
    ax1.set_ylabel("Predicted Annual Delta R (mOhm/yr)", fontsize=9.2, fontweight="bold", color="#102A43")
    ax1.set_title("48-Rack EIS Archive Uniquely Separates Closed-Loop Fatigue", fontsize=10, fontweight="bold", color="#102A43")
    ax1.legend(loc="upper left", fontsize=8)
    ax1.grid(linestyle=":", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Right: FY2028-FY2031 E_bess Rainflow vs Local TP vs Daily Max-Min
    g_y = [figs["step3"]["ebess_gwh"][y] for y in yrs]
    tp_y = [figs["step3"]["shortcuts"]["one_fact"]["yr"][y] for y in yrs]
    dy_y = [figs["step3"]["shortcuts"]["rigorous"]["yr"][y] for y in yrs]
    w = 0.25
    ax2.bar(x - w, g_y, w, color="#D97706", label=f"ASTM E1049 Rainflow (beta={figs['step3']['beta']:.2f})")
    ax2.bar(x, tp_y, w, color="#3B82F6", label="Local Turning Points (R^2=0.652)")
    ax2.bar(x + w, dy_y, w, color="#94A3B8", label="Daily Max-Min DoD (R^2=0.400)")
    for i in (2, 3):
        ax2.annotate(f"{g_y[i]:.1f}", (x[i] - w, g_y[i]), textcoords="offset points", xytext=(0, 4), ha="center", fontsize=8.5, fontweight="bold", color="#92400E")
    ax2.set_xticks(x)
    ax2.set_xticklabels(yrs, fontsize=9.5, fontweight="bold")
    ax2.set_ylabel("Annual Community BESS Ohmic Loss (GWh/yr)", fontsize=9.2, fontweight="bold", color="#102A43")
    ax2.set_ylim(0, 190)
    ax2.set_title("Multi-Cycle Cloud-Staircase Dispatch Amplifies FY2030-FY2031 Loss", fontsize=10, fontweight="bold", color="#102A43")
    ax2.legend(loc="upper left", fontsize=8)
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(w_pad=2.5)
    return _fig_to_clean_png(fig)


def _add_slide_chrome(slide, title_text: str, slide_num: int, source_text: str) -> None:
    # Top navy header bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.14))
    bar.fill.solid()
    bar.fill.fore_color.rgb = RGBColor(0x10, 0x2A, 0x43)
    bar.line.fill.background()

    # Finding title
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.26), Inches(12.2), Inches(0.82))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(21)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)

    # Subtle rule below title
    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.10), Inches(12.23), Inches(0.02))
    rule.fill.solid()
    rule.fill.fore_color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    rule.line.fill.background()

    # Source strip & slide number at bottom
    fb = slide.shapes.add_textbox(Inches(0.55), Inches(7.06), Inches(10.8), Inches(0.30))
    fp = fb.text_frame.paragraphs[0]
    fp.text = source_text
    fp.font.name = "Calibri"
    fp.font.size = Pt(8.5)
    fp.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

    nb = slide.shapes.add_textbox(Inches(11.6), Inches(7.06), Inches(1.18), Inches(0.30))
    np_ = nb.text_frame.paragraphs[0]
    np_.text = f"Slide {slide_num} of 6"
    np_.alignment = PP_ALIGN.RIGHT
    np_.font.name = "Calibri"
    np_.font.size = Pt(8.5)
    np_.font.bold = True
    np_.font.color.rgb = RGBColor(0x47, 0x55, 0x69)


def build_deck(figs: dict, out_path: str) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    etl = figs["etl"]
    ulr = figs["ulr_pct"]

    # -------------------------------------------------------------------------
    # SLIDE 1: Cover & Statutory Reopener Determination
    # -------------------------------------------------------------------------
    sl1 = prs.slides.add_slide(blank)
    # Full left navy accent band
    band = sl1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.45), Inches(7.5))
    band.fill.solid()
    band.fill.fore_color.rgb = RGBColor(0x10, 0x2A, 0x43)
    band.line.fill.background()

    org_tb = sl1.shapes.add_textbox(Inches(0.85), Inches(0.55), Inches(11.5), Inches(0.42))
    op = org_tb.text_frame.paragraphs[0]
    op.text = "TORRENS VALLEY ENERGY CO-OPERATIVE LTD  |  STATUTORY TARIFF REOPENER BRIEFING"
    op.font.name = "Calibri"
    op.font.size = Pt(11.5)
    op.font.bold = True
    op.font.color.rgb = RGBColor(0x0F, 0x76, 0x6E)

    h_tb = sl1.shapes.add_textbox(Inches(0.85), Inches(1.05), Inches(11.8), Inches(1.35))
    h_tf = h_tb.text_frame
    h_tf.word_wrap = True
    hp = h_tf.paragraphs[0]
    hp.text = "Torrens Valley crosses its 8.50% Unrecovered Distribution Loss Ratio ceiling in FY2029, triggering a statutory tariff reopener"
    hp.font.name = "Calibri"
    hp.font.size = Pt(28)
    hp.font.bold = True
    hp.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)

    # Highlighted call box
    cbox = sl1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.85), Inches(2.58), Inches(11.8), Inches(0.95))
    cbox.fill.solid()
    cbox.fill.fore_color.rgb = RGBColor(0xFE, 0xF3, 0xC7)
    cbox.line.color.rgb = RGBColor(0xD9, 0x77, 0x06)
    ctf = cbox.text_frame
    ctf.word_wrap = True
    ctf.margin_left = Inches(0.22)
    ctf.margin_right = Inches(0.22)
    cp = ctf.paragraphs[0]
    cp.text = (
        "Recommendation: File the statutory tariff reopener for Torrens Valley Energy Co-operative Ltd effective FY2029, "
        "rejecting deferral to FY2030, FY2031, or no reopener."
    )
    cp.font.name = "Calibri"
    cp.font.size = Pt(15)
    cp.font.bold = True
    cp.font.color.rgb = RGBColor(0x92, 0x40, 0x0E)

    # Four KPI Cards (FY2028..FY2031)
    m28_s = figs["ulr_pct_exact"]["FY2028"] - figs["ulr_ceiling_pct"]
    m29_s = figs["ulr_pct_exact"]["FY2029"] - figs["ulr_ceiling_pct"]
    cards = [
        ("FY2028 ULR", f"{ulr['FY2028']:.2f}%", f"Below 8.50% ceiling ({m28_s:+.2f} pp)", (0xDC, 0xFC, 0xE7), (0x16, 0x65, 0x34)),
        ("FY2029 FIRST TRIGGER", f"{ulr['FY2029']:.2f}%", f"Breaches 8.50% ceiling ({m29_s:+.2f} pp)", (0xFE, 0xE2, 0xE2), (0x99, 0x1B, 0x1B)),
        ("FY2030 ULR", f"{ulr['FY2030']:.2f}%", "Driven by harmonic eddy and BESS", (0xF1, 0xF5, 0xF9), (0x10, 0x2A, 0x43)),
        ("FY2031 ULR", f"{ulr['FY2031']:.2f}%", f"Peak BESS ohmic loss ({s3['ebess_gwh']['FY2031']:.2f} GWh)", (0xF1, 0xF5, 0xF9), (0x10, 0x2A, 0x43)),
    ]
    for i, (k_lbl, k_val, k_sub, bg_rgb, fg_rgb) in enumerate(cards):
        left = Inches(0.85 + i * 3.02)
        card = sl1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(3.85), Inches(2.78), Inches(2.05))
        card.fill.solid()
        card.fill.fore_color.rgb = RGBColor(*bg_rgb)
        card.line.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.18)
        tf.margin_top = Inches(0.18)
        p1 = tf.paragraphs[0]
        p1.text = k_lbl
        p1.font.name = "Calibri"; p1.font.size = Pt(10.5); p1.font.bold = True; p1.font.color.rgb = RGBColor(*fg_rgb)
        p2 = tf.add_paragraph()
        p2.text = k_val
        p2.font.name = "Calibri"; p2.font.size = Pt(30); p2.font.bold = True; p2.font.color.rgb = RGBColor(*fg_rgb)
        p2.space_before = Pt(6)
        p3 = tf.add_paragraph()
        p3.text = k_sub
        p3.font.name = "Calibri"; p3.font.size = Pt(10); p3.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
        p3.space_before = Pt(8)

    meta_tb = sl1.shapes.add_textbox(Inches(0.85), Inches(6.45), Inches(11.8), Inches(0.45))
    mp = meta_tb.text_frame.paragraphs[0]
    mp.text = "Governing Basis: Schedule TVEC-ULR-2028  |  As-Of 14 February 2028  |  Prepared by Travis Chavez, Adelaide, South Australia  |  Slide 1 of 6"
    mp.font.name = "Calibri"; mp.font.size = Pt(9.5); mp.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

    # -------------------------------------------------------------------------
    # SLIDE 2: ULR Trajectory & Annual Loss Profile
    # -------------------------------------------------------------------------
    sl2 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        sl2,
        f"Projected ULR climbs from {ulr['FY2028']:.2f}% in FY2028 to {ulr['FY2031']:.2f}% in FY2031, breaching 8.50% first in FY2029",
        2,
        "Source: Schedule TVEC-ULR-2028 Section 3.1; conformed 2025-2027 operational archives and FY2028-FY2031 network outlook.",
    )
    img2 = _make_chart_ulr_trajectory(figs)
    sl2.shapes.add_picture(io.BytesIO(img2), Inches(0.50), Inches(1.25), width=Inches(8.55))

    rig_u = figs["routes"]["rigorous_standard"]["ulr"]
    rig_lo, rig_hi = min(rig_u.values()), max(rig_u.values())
    rail2 = sl2.shapes.add_textbox(Inches(9.25), Inches(1.32), Inches(3.55), Inches(5.35))
    tf2 = rail2.text_frame
    tf2.word_wrap = True
    bullets2 = [
        ("Trigger Mechanism", f"ULR = (E_cascade + E_eddy + E_bess + 18.00) / (E_gross_sales - E_cascade). FY2029 reaches {ulr['FY2029']:.2f}% ({m29_s:+.2f} pp above 8.50%)."),
        ("FY2029 Opening Driver", f"MV cascading fault loss jumps from {s1['ecascade_gwh']['FY2028']:.2f} to {s1['ecascade_gwh']['FY2029']:.2f} GWh as inverter fault-infeed pushes the branching pole higher."),
        ("FY2030 Expansion", f"Sub-Nyquist harmonic eddy loss surges to {s2['eeddy_gwh']['FY2030']:.2f} GWh alongside {s3['ebess_gwh']['FY2030']:.2f} GWh of BESS ohmic loss."),
        ("FY2031 Cumulative Peak", f"Cumulative BESS impedance growth lifts E_bess to {s3['ebess_gwh']['FY2031']:.2f} GWh, holding ULR at {ulr['FY2031']:.2f}%."),
        ("Why Standard Shortcuts Fail", f"Linear fault scaling, cubic splines, and daily max-min BESS swings project {rig_lo:.2f}% to {rig_hi:.2f}% ULR, falsely indicating no reopener."),
    ]
    for i, (hd, bd) in enumerate(bullets2):
        p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
        p.text = hd
        p.font.name = "Calibri"; p.font.size = Pt(11); p.font.bold = True; p.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)
        p.space_before = Pt(0 if i == 0 else 10)
        p2 = tf2.add_paragraph()
        p2.text = bd
        p2.font.name = "Calibri"; p2.font.size = Pt(9.8); p2.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
        p2.space_before = Pt(2)

    # -------------------------------------------------------------------------
    # SLIDE 3: Step 1 -- MV Feeder Cascading Fault Loss
    # -------------------------------------------------------------------------
    sl3 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        sl3,
        f"Self-exciting MV fault cascades (branching ratio {s1['eta']:.4f}) drive {s1['ecascade_gwh']['FY2029']:.2f} GWh in FY2029 and {s1['ecascade_gwh']['FY2031']:.2f} GWh in FY2031",
        3,
        f"Source: conformed mv_fault_events_2025_2027.sqlite ({s1['diagnostics']['total_staged_faults']:,} faults across 12 SA feeders; mean {s1['diagnostics']['mean_mwh_per_fault']:.2f} MWh/fault).",
    )
    img3 = _make_chart_step1_hawkes(figs)
    sl3.shapes.add_picture(io.BytesIO(img3), Inches(0.55), Inches(1.22), width=Inches(12.2))

    strip3 = sl3.shapes.add_textbox(Inches(0.55), Inches(5.75), Inches(12.2), Inches(1.15))
    tf3 = strip3.text_frame
    tf3.word_wrap = True
    p3a = tf3.paragraphs[0]
    p3a.text = (
        f"Archive Evidence: Empirical weekly 168-hr Fano factor averages {s1['diagnostics']['fano_168_empirical']:.2f} across all 12 feeders "
        f"(vs Poisson null 1.00; LRT = {s1['diagnostics']['hawkes_vs_poisson_lrt']:,.0f}), closely matching the Hawkes asymptotic prediction "
        f"1/(1 - eta)^2 = {s1['diagnostics']['fano_asymptotic_hawkes']:.2f}."
    )
    p3a.font.name = "Calibri"; p3a.font.size = Pt(10.5); p3a.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    p3b = tf3.add_paragraph()
    s1_gap_pct = 100.0 * (s1["shortcuts"]["rigorous"]["yr"]["FY2029"] / s1["ecascade_gwh"]["FY2029"] - 1.0)
    drop_s1_u29 = figs["routes"]["drop_s1"]["ulr"]["FY2029"]
    p3b.text = (
        f"Decision Impact: Linear fault-infeed scaling omits the geometric pole 1/(1 - eta*phi_y), understating FY2029 E_cascade at "
        f"{s1['shortcuts']['rigorous']['yr']['FY2029']:.2f} GWh ({s1_gap_pct:.1f}%) and masking the FY2029 breach (ULR {drop_s1_u29:.2f}% < 8.50%). "
        f"Defensible Hawkes band: eta {s1['bands']['eta'][0]:.4f} to {s1['bands']['eta'][1]:.4f}."
    )
    p3b.font.name = "Calibri"; p3b.font.size = Pt(10.5); p3b.font.bold = True; p3b.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)
    p3b.space_before = Pt(5)

    # -------------------------------------------------------------------------
    # SLIDE 4: Step 2 -- Sub-Nyquist Harmonic Eddy-Current Loss
    # -------------------------------------------------------------------------
    sl4 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        sl4,
        f"Sub-Nyquist inverter modes (1.415 and 2.685 cyc/hr) lift slew power to {s2['slew_ms_a2hr2']:,.1f} A^2/hr^2 and FY2030 eddy loss to {s2['eeddy_gwh']['FY2030']:.2f} GWh",
        4,
        "Source: conformed inverter_harmonic_current_polls_2025_2027.ndjson (8,400 irregular SCADA polls, dt in [0.38, 1.62] hr).",
    )
    img4 = _make_chart_step2_lomb(figs)
    sl4.shapes.add_picture(io.BytesIO(img4), Inches(0.55), Inches(1.22), width=Inches(12.2))

    strip4 = sl4.shapes.add_textbox(Inches(0.55), Inches(5.75), Inches(12.2), Inches(1.15))
    tf4 = strip4.text_frame
    tf4.word_wrap = True
    hi_share = sum(m["share_of_slew_pct"] for m in s2["diagnostics"]["modes"] if m["above_mean_nyquist"])
    p4a = tf4.paragraphs[0]
    p4a.text = (
        f"Archive Evidence: Non-uniform Lomb-Scargle peak detection with continuous sub-grid refinement on raw irregular timestamps recovers four modes at "
        f"{s2['freqs_cyc_hr'][0]:.4f}, {s2['freqs_cyc_hr'][1]:.4f}, {s2['freqs_cyc_hr'][2]:.4f}, and {s2['freqs_cyc_hr'][3]:.4f} cyc/hr "
        f"(R^2 = {s2['diagnostics']['r2_unaliased_4modes']:.4f} vs sub-Nyquist R^2 = {s2['diagnostics']['r2_sub_nyquist_only']:.4f}). "
        f"Because IEEE C57.110 eddy heating weights power by frequency squared, the two modes above 0.50 cyc/hr carry {hi_share:.1f}% of total slew power."
    )
    p4a.font.name = "Calibri"; p4a.font.size = Pt(10.5); p4a.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    p4b = tf4.add_paragraph()
    p4b.text = (
        f"Decision Impact: Uniform 1-hr FFT ({s2['shortcuts']['hurried']['yr']['FY2030']:.2f} GWh), 30-min cubic splines ({s2['shortcuts']['rigorous']['yr']['FY2030']:.2f} GWh), "
        f"and short-gap finite differences ({s2['shortcuts']['one_fact']['yr']['FY2030']:.2f} GWh) alias away >90% of FY2030 eddy loss ({s2['eeddy_gwh']['FY2030']:.2f} GWh, "
        f"band {s2['bands']['fy2030_gwh'][0]:.2f} to {s2['bands']['fy2030_gwh'][1]:.2f} GWh)."
    )
    p4b.font.name = "Calibri"; p4b.font.size = Pt(10.5); p4b.font.bold = True; p4b.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)
    p4b.space_before = Pt(5)

    # -------------------------------------------------------------------------
    # SLIDE 5: Step 3 -- Community BESS Impedance Fatigue Ohmic Loss
    # -------------------------------------------------------------------------
    sl5 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        sl5,
        f"Closed-loop hysteresis fatigue (exponent {s3['beta']:.3f}, R^2 = {s3['r2']:.4f}) drives {s3['ebess_gwh']['FY2031']:.2f} GWh of BESS ohmic loss by FY2031",
        5,
        "Source: conformed bess_5min_soc_telemetry_2025_2027.csv (27,648 rows), bess_rack_impedance_tests_2025_2027.csv (144 tests), and FY2028-FY2031 dispatch.",
    )
    img5 = _make_chart_step3_rainflow(figs)
    sl5.shapes.add_picture(io.BytesIO(img5), Inches(0.55), Inches(1.22), width=Inches(12.2))

    strip5 = sl5.shapes.add_textbox(Inches(0.55), Inches(5.75), Inches(12.2), Inches(1.15))
    tf5 = strip5.text_frame
    tf5.word_wrap = True
    p5a = tf5.paragraphs[0]
    p5a.text = (
        f"Archive Evidence: Across 48 community BESS racks monitored at Australia's 5-minute NEM grain, ASTM E1049 4-point Rainflow "
        f"closed-loop cycle counting explains {100.0 * s3['r2']:.2f}% of annual EIS resistance growth variance, whereas daily max-min DoD (R^2 = {s3['diagnostics']['r2_daily_maxmin']:.3f}), "
        f"linear EFC throughput (R^2 = {s3['diagnostics']['r2_efc_linear']:.3f}), and local turning points (R^2 = {s3['diagnostics']['r2_local_tp']:.3f}) fail across cloud-staircase profiles."
    )
    p5a.font.name = "Calibri"; p5a.font.size = Pt(10.5); p5a.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    p5b = tf5.add_paragraph()
    s3_gap_pct = 100.0 * (s3["shortcuts"]["rigorous"]["yr"]["FY2031"] / s3["ebess_gwh"]["FY2031"] - 1.0)
    drop_s3_u29 = figs["routes"]["drop_s3"]["ulr"]["FY2029"]
    p5b.text = (
        f"Decision Impact: Cumulative rack resistance grows from R_0 = 3.50 mOhm to {s3['r_cum_yr_mohm']['FY2031']:.2f} mOhm by FY2031 "
        f"(FY2031 annual Delta R = {s3['delta_r_yr_mohm']['FY2031']:.2f} mOhm, band {s3['bands']['delta_r_fy2031_mohm'][0]:.2f} to {s3['bands']['delta_r_fy2031_mohm'][1]:.2f}). "
        f"Daily max-min understates FY2031 E_bess at {s3['shortcuts']['rigorous']['yr']['FY2031']:.2f} GWh ({s3_gap_pct:.1f}%), pulling FY2029 ULR to {drop_s3_u29:.2f}% (< 8.50%)."
    )
    p5b.font.name = "Calibri"; p5b.font.size = Pt(10.5); p5b.font.bold = True; p5b.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)
    p5b.space_before = Pt(5)

    # -------------------------------------------------------------------------
    # SLIDE 6: Telemetry Conformation & Filing Governance
    # -------------------------------------------------------------------------
    s_order = ("mv_fault_events", "harmonic_polls", "bess_soc_telemetry", "bess_eis_tests", "bess_fy_dispatch")
    tot_stg_all = sum(etl["streams"][sn]["staged_rows"] for sn in s_order)
    tot_diag_all = sum(etl["streams"][sn]["quarantined_diagnostic"] for sn in s_order)
    fold_all = int(etl["clock_realignment_stats"].get("sa_autumn_fold_windows", 0))

    sl6 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        sl6,
        f"Operational staging ETL conformed {tot_stg_all:,} records across five streams and quarantined {tot_diag_all:,} diagnostic frames",
        6,
        "Source: torrens_energy_balance_etl.py v3.8.1 staging reconciliation manifest; Schedule TVEC-ULR-2028 Section 1.2.",
    )

    # Native PowerPoint table for ETL reconciliation
    rows_n = 7
    cols_n = 7
    tbl_shape = sl6.shapes.add_table(rows_n, cols_n, Inches(0.55), Inches(1.32), Inches(12.23), Inches(3.25))
    tbl = tbl_shape.table
    col_widths = [Inches(2.05), Inches(4.15), Inches(1.05), Inches(1.10), Inches(1.40), Inches(1.23), Inches(1.25)]
    for ci, w in enumerate(col_widths):
        tbl.columns[ci].width = w

    t_hdrs = ["Stream", "Operational Export", "Raw Rows", "Diag Excl.", "Dups / Stale Rej.", "Unit Conv.", "Staged Rows"]
    for ci, h in enumerate(t_hdrs):
        cell = tbl.cell(0, ci)
        cell.text = h
        cell.fill.solid(); cell.fill.fore_color.rgb = RGBColor(0x10, 0x2A, 0x43)
        p = cell.text_frame.paragraphs[0]
        p.font.name = "Calibri"; p.font.size = Pt(10); p.font.bold = True; p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        p.alignment = PP_ALIGN.CENTER if ci >= 2 else PP_ALIGN.LEFT

    tot_raw = tot_diag = tot_rej = tot_conv = tot_stg = 0
    for ri, sname in enumerate(s_order, start=1):
        sm = etl["streams"][sname]
        rej = sm["superseded_duplicates"] + sm["stale_backfills_rejected"]
        tot_raw += sm["raw_rows"]; tot_diag += sm["quarantined_diagnostic"]; tot_rej += rej
        tot_conv += sm["unit_conversions"]; tot_stg += sm["staged_rows"]
        vals = [sname, sm["source_file"], f"{sm['raw_rows']:,}", f"{sm['quarantined_diagnostic']:,}", f"{rej:,}", f"{sm['unit_conversions']:,}", f"{sm['staged_rows']:,}"]
        for ci, v in enumerate(vals):
            cell = tbl.cell(ri, ci)
            cell.text = v
            if ri % 2 == 0:
                cell.fill.solid(); cell.fill.fore_color.rgb = RGBColor(0xF8, 0xFA, 0xFC)
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Calibri"; p.font.size = Pt(9.5); p.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
            p.alignment = PP_ALIGN.RIGHT if ci >= 2 else PP_ALIGN.LEFT

    tot_vals = ["Total Conformed Spine", "5 streams (6/6 ETL validation PASS)", f"{tot_raw:,}", f"{tot_diag:,}", f"{tot_rej:,}", f"{tot_conv:,}", f"{tot_stg:,}"]
    for ci, v in enumerate(tot_vals):
        cell = tbl.cell(6, ci)
        cell.text = v
        cell.fill.solid(); cell.fill.fore_color.rgb = RGBColor(0xE2, 0xE8, 0xF0)
        p = cell.text_frame.paragraphs[0]
        p.font.name = "Calibri"; p.font.size = Pt(10); p.font.bold = True; p.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)
        p.alignment = PP_ALIGN.RIGHT if ci >= 2 else PP_ALIGN.LEFT

    # Governance & Scope Controls box below table
    gov = sl6.shapes.add_textbox(Inches(0.55), Inches(4.82), Inches(12.23), Inches(1.95))
    gtf = gov.text_frame
    gtf.word_wrap = True
    g_lines = [
        ("Clock and Sequence Integrity:", f"South Australian ACST (+09:30) and ACDT (+10:30) timestamps including the April autumn DST fold window ({fold_all:,} fold records) were realigned to UTC, and 16-bit Modbus sequence rollovers in BESS telemetry and FY2028-FY2031 dispatch exports were unwrapped without dropping post-wrap frames."),
        ("Excluded Non-ULR Registers:", "Zone-substation relay calibration logs, battery inverter warranty tickets, and SA public streetlighting luminaire tariffs sit outside Schedule TVEC-ULR-2028 Sections 2 and 3 and are excluded from the statutory filing."),
        ("Reproducibility Assurance:", "All filing figures regenerate identically from raw operational exports through torrens_fy2028_ulr_pipeline.py and tie directly into the linked workbook torrens_fy2028_ulr_reopener_model.xlsx."),
    ]
    for i, (lead, body) in enumerate(g_lines):
        p = gtf.paragraphs[0] if i == 0 else gtf.add_paragraph()
        p.space_before = Pt(0 if i == 0 else 8)
        r1 = p.add_run(); r1.text = lead + " "
        r1.font.name = "Calibri"; r1.font.size = Pt(10.2); r1.font.bold = True; r1.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)
        r2 = p.add_run(); r2.text = body
        r2.font.name = "Calibri"; r2.font.size = Pt(10.0); r2.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    prs.save(out_path)
    postprocess.normalize_pptx(
        out_path,
        creator="Travis Chavez",
        last_by="Travis Chavez",
        created="2028-02-15T05:12:30Z",
        modified="2028-02-15T08:44:10Z",
        title="Torrens Valley FY2028-FY2031 ULR Statutory Reopener Brief",
        company=ORG_NAME,
    )


# =============================================================================
# 3. STANDALONE PYTHON REPRODUCTION SCRIPT: torrens_fy2028_ulr_pipeline.py
# =============================================================================

PIPELINE_SCRIPT_BODY = '''#!/usr/bin/env python3
"""
Torrens Valley Energy Co-operative Ltd -- FY2028 to FY2031 ULR Statutory Reopener Pipeline
Schedule TVEC-ULR-2028 (As-Of 14 February 2028)

Standalone engineering reproduction script:
  1. Executes the co-operative's operational staging ETL (torrens_energy_balance_etl.py)
     directly on the raw SQLite, NDJSON, and CSV exports in --input-dir.
  2. Reads filed FY2028 to FY2031 network outlook parameters from
     tvec_fy2028_2031_network_outlook.xlsx.
  3. Fits the three independent physical loss mechanisms from the conformed archives:
       - MV feeder cascading fault loss via stationary exponential Hawkes MLE
       - Harmonic eddy-current loss via unaliased Lomb-Scargle + simultaneous harmonic OLS
       - Community BESS electrochemical ohmic loss via ASTM E1049 4-point Rainflow NLS
  4. Assembles annual ULR(y) under Schedule Section 3.1, asserts control totals, prints
     the FY2028 to FY2031 schedule and FY2029 trigger determination, and optionally writes JSON.

Usage:
    python3 torrens_fy2028_ulr_pipeline.py --input-dir ./target [--output-json out.json] [--quiet]
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
import os
import pathlib
import shutil
import sys
import tempfile
from typing import Dict, List, Tuple

import numpy as np
import openpyxl
from scipy.optimize import minimize, minimize_scalar
from scipy.signal import lombscargle

YEARS = ("FY2028", "FY2029", "FY2030", "FY2031")
T_HIST_HRS = 26280.0
INTS_PER_YEAR = 105120.0


def load_operational_etl(input_dir: pathlib.Path):
    etl_path = input_dir / "torrens_energy_balance_etl.py"
    if not etl_path.is_file():
        raise FileNotFoundError(f"Operational ETL not found at {etl_path}")
    prev_bc = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location("tvec_operational_etl", str(etl_path))
        mod = importlib.util.module_from_spec(spec)
        sys.modules["tvec_operational_etl"] = mod
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.dont_write_bytecode = prev_bc


def read_outlook(input_dir: pathlib.Path) -> dict:
    wb = openpyxl.load_workbook(input_dir / "tvec_fy2028_2031_network_outlook.xlsx", data_only=False)
    ws1 = wb["Fiscal_Sales_and_Cascades"]
    gross_sales, l_scale, phi = {}, {}, {}
    e_core, ceiling = 0.0, 0.0
    for row in ws1.iter_rows(min_row=5, max_row=8, values_only=True):
        yr = str(row[0]).strip()
        gross_sales[yr] = float(row[1])
        e_core = float(row[2])
        ceiling = float(row[3])
        l_scale[yr] = float(row[4])
        phi[yr] = float(row[5])

    ws2 = wb["Harmonic_Eddy_Parameters"]
    gamma = {}
    n_feeders, c_eddy, hrs_yr = 0, 0.0, 0.0
    for row in ws2.iter_rows(min_row=4, max_row=7, values_only=True):
        yr = str(row[0]).strip()
        n_feeders = int(row[1])
        c_eddy = float(row[2])
        gamma[yr] = float(row[3])
        hrs_yr = float(row[4])

    ws3 = wb["BESS_Fleet_Parameters"]
    n_racks, i_rms = {}, {}
    r0_mohm = 0.0
    for row in ws3.iter_rows(min_row=4, max_row=7, values_only=True):
        yr = str(row[0]).strip()
        n_racks[yr] = float(row[1])
        i_rms[yr] = float(row[2])
        r0_mohm = float(row[3])

    feeders = [str(r[0]).strip() for r in wb["Feeder_Asset_Register"].iter_rows(min_row=2, values_only=True) if r[0]]
    return {
        "gross_sales_gwh": gross_sales,
        "e_core_fixed_gwh": e_core,
        "ulr_ceiling_pct": ceiling,
        "l_scale": l_scale,
        "phi": phi,
        "n_feeders": n_feeders,
        "c_eddy": c_eddy,
        "gamma": gamma,
        "hours_per_year": hrs_yr,
        "n_racks_fy": n_racks,
        "i_rms_fy": i_rms,
        "r0_mohm": r0_mohm,
        "feeders": feeders,
    }


def fit_hawkes_cascades(feeder_events: List[np.ndarray], fault_mwh: np.ndarray, params: dict) -> dict:
    mwh_mean = float(np.mean(fault_mwh))

    def nll(p):
        mu = math.exp(p[0])
        eta = 1.0 / (1.0 + math.exp(-p[1])) * 0.96
        omega = math.exp(p[2])
        val = 0.0
        for ev in feeder_events:
            n = len(ev)
            if n == 0:
                val += mu * T_HIST_HRS
                continue
            dt_v = np.diff(ev)
            dec = np.exp(-omega * dt_v)
            A = np.zeros(n, dtype=float)
            acc = 0.0
            for i in range(1, n):
                acc = dec[i - 1] * (1.0 + acc)
                A[i] = acc
            lam = mu + eta * omega * A
            val += mu * T_HIST_HRS + eta * float(np.sum(1.0 - np.exp(-omega * (T_HIST_HRS - ev)))) - float(np.sum(np.log(np.maximum(lam, 1e-15))))
        return val

    res = minimize(nll, [math.log(0.009), 0.5, math.log(0.45)], method="BFGS")
    mu0 = math.exp(res.x[0])
    eta = 1.0 / (1.0 + math.exp(-res.x[1])) * 0.96
    omega = math.exp(res.x[2])

    n_bins = int(T_HIST_HRS // 168.0)
    bcs = []
    for ev in feeder_events:
        idx = np.floor(ev / 168.0).astype(int)
        idx = idx[(idx >= 0) & (idx < n_bins)]
        bcs.append(np.bincount(idx, minlength=n_bins))
    bc_all = np.concatenate(bcs)
    fano_168 = float(np.var(bc_all, ddof=1) / max(np.mean(bc_all), 1e-9))

    e_cas = {
        yr: (params["n_feeders"] * mu0 * params["hours_per_year"] * params["l_scale"][yr] / (1.0 - eta * params["phi"][yr])) * mwh_mean / 1000.0
        for yr in YEARS
    }
    return {"mu0": mu0, "eta": eta, "omega": omega, "mwh_per_fault": mwh_mean, "fano_168": fano_168, "ecascade_gwh": e_cas}


def _fast_lomb_scan(t: np.ndarray, y: np.ndarray, f_max: float = 3.5, oversample: int = 4) -> Tuple[np.ndarray, np.ndarray]:
    yc = y - np.mean(y)
    t0 = t - t[0]
    T = float(t0[-1])
    dt_bin = 1.0 / (8.0 * f_max)
    M = int(2 ** math.ceil(math.log2(max(256, oversample * T / dt_bin))))
    idx_f = t0 / dt_bin
    i0 = np.floor(idx_f).astype(int)
    frac = idx_f - i0
    grid = np.zeros(M, dtype=float)
    np.add.at(grid, i0, yc * (1.0 - frac))
    np.add.at(grid, i0 + 1, yc * frac)
    spec = np.fft.rfft(grid)
    freqs = np.fft.rfftfreq(M, d=dt_bin)
    mask = (freqs >= 0.01) & (freqs <= f_max)
    return freqs[mask], np.abs(spec[mask]) ** 2


def fit_unaliased_eddy(t_polls: np.ndarray, i_obs: np.ndarray, params: dict) -> dict:
    resid = i_obs - np.mean(i_obs)
    found: List[float] = []
    for _ in range(4):
        fg, pw = _fast_lomb_scan(t_polls, resid, f_max=3.5, oversample=4)
        f_pk = float(fg[int(np.argmax(pw))])
        zgrid = np.linspace(max(0.005, f_pk - 0.0008), f_pk + 0.0008, 81)
        zp = lombscargle(t_polls, resid, 2.0 * math.pi * zgrid, normalize=True)
        if float(np.max(zp)) < 0.02:
            break
        f_best = float(zgrid[int(np.argmax(zp))])
        opt1 = minimize_scalar(
            lambda f: -float(np.asarray(lombscargle(t_polls, resid, np.array([2.0 * math.pi * f]), normalize=True)).item()),
            bounds=(max(0.005, f_best - 5e-5), f_best + 5e-5),
            method="bounded",
            options={"xatol": 1e-9},
        )
        found.append(float(opt1.x))
        cols = [np.ones_like(t_polls)]
        for fk in found:
            ang = 2.0 * math.pi * fk * t_polls
            cols.append(np.cos(ang)); cols.append(np.sin(ang))
        X = np.column_stack(cols)
        b, _, _, _ = np.linalg.lstsq(X, i_obs, rcond=None)
        resid = i_obs - X @ b
    found.sort()

    yc = i_obs - np.mean(i_obs)
    f_init = []
    for f0 in found:
        grid = np.linspace(max(0.005, f0 - 0.0008), f0 + 0.0008, 161)
        pgram = lombscargle(t_polls, yc, 2.0 * math.pi * grid, normalize=True)
        f_best = float(grid[int(np.argmax(pgram))])
        opt1 = minimize_scalar(
            lambda f: -float(np.asarray(lombscargle(t_polls, yc, np.array([2.0 * math.pi * f]), normalize=True)).item()),
            bounds=(max(0.005, f_best - 5e-5), f_best + 5e-5),
            method="bounded",
            options={"xatol": 1e-9},
        )
        f_init.append(float(opt1.x))

    def joint_rss(f_vec):
        cols_j = [np.ones_like(t_polls)]
        for fk in f_vec:
            ang = 2.0 * math.pi * fk * t_polls
            cols_j.append(np.cos(ang)); cols_j.append(np.sin(ang))
        Xj = np.column_stack(cols_j)
        bj, _, _, _ = np.linalg.lstsq(Xj, i_obs, rcond=None)
        rj = i_obs - Xj @ bj
        return float(np.dot(rj, rj))

    rn = minimize(joint_rss, np.array(f_init, dtype=float), method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-8, "maxiter": 600})
    freqs = sorted(float(v) for v in rn.x)

    cols = [np.ones_like(t_polls)]
    for fk in freqs:
        ang = 2.0 * math.pi * fk * t_polls
        cols.append(np.cos(ang)); cols.append(np.sin(ang))
    X = np.column_stack(cols)
    beta, _, _, _ = np.linalg.lstsq(X, i_obs, rcond=None)
    amps = [math.hypot(float(beta[1 + 2 * k]), float(beta[2 + 2 * k])) for k in range(len(freqs))]
    slew_ms = 0.5 * sum((2.0 * math.pi * fk) ** 2 * (ak ** 2) for fk, ak in zip(freqs, amps))
    r2 = 1.0 - float(np.var(i_obs - X @ beta) / np.var(i_obs))

    e_eddy = {
        yr: params["n_feeders"] * params["c_eddy"] * (params["gamma"][yr] ** 2) * slew_ms * params["hours_per_year"] / 1.0e6
        for yr in YEARS
    }
    return {"freqs_cyc_hr": freqs, "amps_a": amps, "slew_ms_a2hr2": slew_ms, "r2": r2, "eeddy_gwh": e_eddy}


def _extract_turning_points(x: np.ndarray) -> np.ndarray:
    if len(x) < 3:
        return x.copy()
    pts = [float(x[0])]
    for i in range(1, len(x) - 1):
        d1 = x[i] - pts[-1]
        d2 = x[i + 1] - x[i]
        if d1 == 0.0:
            continue
        if (d1 > 0.0 and d2 < 0.0) or (d1 < 0.0 and d2 > 0.0):
            pts.append(float(x[i]))
    if x[-1] != pts[-1]:
        pts.append(float(x[-1]))
    return np.array(pts, dtype=float)


def rainflow_4pt(x: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    tp = _extract_turning_points(x)
    stack: List[float] = []
    ranges: List[float] = []
    weights: List[float] = []
    for p in tp:
        stack.append(float(p))
        while len(stack) >= 4:
            r1 = abs(stack[-3] - stack[-2])
            r0 = abs(stack[-4] - stack[-3])
            r2 = abs(stack[-2] - stack[-1])
            if r1 <= r0 and r1 <= r2:
                ranges.append(r1); weights.append(1.0)
                stack.pop(-2); stack.pop(-2)
            else:
                break
    for i in range(len(stack) - 1):
        ranges.append(abs(stack[i + 1] - stack[i])); weights.append(0.5)
    return np.array(ranges, dtype=float), np.array(weights, dtype=float)


def fit_bess_rainflow(rack_socs: List[np.ndarray], rack_dr: np.ndarray, fy_socs: Dict[str, np.ndarray], params: dict) -> dict:
    dr_mean = np.mean(rack_dr, axis=1)
    ann_scale = INTS_PER_YEAR / float(len(rack_socs[0]))
    fy_scale = INTS_PER_YEAR / float(len(fy_socs["FY2028"]))
    rf_racks = [rainflow_4pt(s) for s in rack_socs]

    def stress_vec(beta: float) -> np.ndarray:
        return np.array([ann_scale * float(np.sum(w * (r ** beta))) for r, w in rf_racks], dtype=float)

    def obj(b_arr):
        b = float(b_arr[0])
        if b < 0.3 or b > 5.0:
            return 1e12
        sv = stress_vec(b)
        a = float(np.dot(sv, dr_mean) / max(np.dot(sv, sv), 1e-12))
        res = dr_mean - a * sv
        return float(np.dot(res, res))

    opt = minimize(obj, [2.5], method="Nelder-Mead", options={"xatol": 1e-5})
    beta = float(opt.x[0])
    sv = stress_vec(beta)
    alpha = float(np.dot(sv, dr_mean) / max(np.dot(sv, sv), 1e-12))
    r2 = 1.0 - float(np.sum((dr_mean - alpha * sv) ** 2) / np.sum((dr_mean - np.mean(dr_mean)) ** 2))

    r_cum = params["r0_mohm"]
    dr_yr, rcum_yr, e_bess = {}, {}, {}
    for yr in YEARS:
        r, w = rainflow_4pt(fy_socs[yr])
        dr = alpha * fy_scale * float(np.sum(w * (r ** beta)))
        r_cum += dr
        dr_yr[yr] = dr
        rcum_yr[yr] = r_cum
        e_bess[yr] = params["n_racks_fy"][yr] * (r_cum * 1e-3) * (params["i_rms_fy"][yr] ** 2) * params["hours_per_year"] / 1.0e9

    return {"alpha": alpha, "beta": beta, "r2": r2, "delta_r_yr_mohm": dr_yr, "r_cum_yr_mohm": rcum_yr, "ebess_gwh": e_bess}


def run_reopener_pipeline(input_dir: pathlib.Path) -> dict:
    etl = load_operational_etl(input_dir)
    params = read_outlook(input_dir)
    tmp_dir = pathlib.Path(tempfile.mkdtemp(prefix="tvec_repro_"))
    try:
        manifest = etl.run_staging(input_dir, tmp_dir)
        assert manifest["validation_passed"], "Operational ETL validation checks failed"

        faults_by_fdr: Dict[str, List[float]] = {fid: [] for fid in params["feeders"]}
        fault_mwh_list: List[float] = []
        with (tmp_dir / "staged_mv_fault_events.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                faults_by_fdr[row["feeder_id"]].append(float(row["event_hour_since_2025"]))
                fault_mwh_list.append(float(row["fault_energy_mwh"]))
        feeder_events = [np.sort(np.array(faults_by_fdr[fid], dtype=float)) for fid in params["feeders"]]
        fault_mwh = np.array(fault_mwh_list, dtype=float)
        assert len(fault_mwh) == 7695, f"Expected 7,695 staged faults, got {len(fault_mwh)}"

        t_p, i_p = [], []
        with (tmp_dir / "staged_harmonic_polls.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                t_p.append(float(row["poll_hour_since_2025"]))
                i_p.append(float(row["current_amps"]))
        t_polls = np.array(t_p, dtype=float)
        i_obs = np.array(i_p, dtype=float)
        ord_p = np.argsort(t_polls)
        t_polls, i_obs = t_polls[ord_p], i_obs[ord_p]
        assert len(t_polls) == 8400, f"Expected 8,400 staged harmonic polls, got {len(t_polls)}"

        soc_map: Dict[str, List[Tuple[int, float]]] = {}
        with (tmp_dir / "staged_bess_soc_telemetry.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                soc_map.setdefault(row["rack_id"], []).append((int(row["interval_idx"]), float(row["soc_frac"])))
        rack_ids = sorted(soc_map.keys())
        rack_socs = [np.array([v for _, v in sorted(soc_map[r])], dtype=float) for r in rack_ids]
        assert sum(len(a) for a in rack_socs) == 27648, "Expected 27,648 staged BESS SoC rows"

        eis_map: Dict[str, Dict[int, float]] = {r: {} for r in rack_ids}
        with (tmp_dir / "staged_bess_eis_tests.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                eis_map[row["rack_id"]][int(row["test_year"])] = float(row["delta_r_mohm"])
        rack_dr = np.array([[eis_map[r][2025], eis_map[r][2026], eis_map[r][2027]] for r in rack_ids], dtype=float)
        assert rack_dr.shape == (48, 3), f"Expected 48x3 EIS matrix, got {rack_dr.shape}"

        fy_map: Dict[str, List[Tuple[int, float]]] = {yr: [] for yr in YEARS}
        with (tmp_dir / "staged_bess_fy_dispatch.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                fy_map[row["fiscal_year"]].append((int(row["interval_idx"]), float(row["fleet_soc_frac"])))
        fy_socs = {yr: np.array([v for _, v in sorted(fy_map[yr])], dtype=float) for yr in YEARS}
        assert sum(len(a) for a in fy_socs.values()) == 23040, "Expected 23,040 staged FY dispatch rows"

        s1 = fit_hawkes_cascades(feeder_events, fault_mwh, params)
        s2 = fit_unaliased_eddy(t_polls, i_obs, params)
        s3 = fit_bess_rainflow(rack_socs, rack_dr, fy_socs, params)

        ulr = {}
        for yr in YEARS:
            num = s1["ecascade_gwh"][yr] + s2["eeddy_gwh"][yr] + s3["ebess_gwh"][yr] + params["e_core_fixed_gwh"]
            den = params["gross_sales_gwh"][yr] - s1["ecascade_gwh"][yr]
            ulr[yr] = 100.0 * num / den

        trigger_year = next((yr for yr in YEARS if ulr[yr] >= params["ulr_ceiling_pct"]), "NO_REOPENER")
        assert trigger_year == "FY2029", f"Unexpected trigger year: {trigger_year}"

        return {
            "organisation": "Torrens Valley Energy Co-operative Ltd",
            "schedule": "TVEC-ULR-2028",
            "as_of": "2028-02-14",
            "first_reopener_year": trigger_year,
            "ulr_ceiling_pct": params["ulr_ceiling_pct"],
            "staged_counts": {k: int(v["staged_rows"]) for k, v in manifest["streams"].items()},
            "mv_fault_cascades": s1,
            "harmonic_eddy_loss": s2,
            "bess_impedance_fatigue": s3,
            "ulr_pct": ulr,
        }
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Reproduce Torrens Valley FY2028-FY2031 ULR reopener figures from raw exports.")
    ap.add_argument("--input-dir", type=pathlib.Path, default=pathlib.Path("."), help="Directory holding raw operational exports")
    ap.add_argument("--output-json", type=pathlib.Path, default=None, help="Optional JSON summary output path")
    ap.add_argument("--quiet", action="store_true", help="Suppress console summary")
    args = ap.parse_args(argv)

    result = run_reopener_pipeline(args.input_dir)
    if args.output_json:
        args.output_json.write_text(json.dumps(result, indent=2) + "\\n", encoding="utf-8")

    if not args.quiet:
        print("=== Torrens Valley Energy Co-operative Ltd -- Schedule TVEC-ULR-2028 ===")
        print(f"Determination: First statutory reopener trigger year = {result['first_reopener_year']} (ceiling {result['ulr_ceiling_pct']:.2f}%)")
        print(f"MV Fault Cascades: eta = {result['mv_fault_cascades']['eta']:.4f}, Fano_168 = {result['mv_fault_cascades']['fano_168']:.2f}")
        print(f"Harmonic Eddy Slew: E[(dI/dt)^2] = {result['harmonic_eddy_loss']['slew_ms_a2hr2']:,.1f} A^2/hr^2, R^2 = {result['harmonic_eddy_loss']['r2']:.4f}")
        print(f"BESS Rainflow Fatigue: beta = {result['bess_impedance_fatigue']['beta']:.3f}, R^2 = {result['bess_impedance_fatigue']['r2']:.4f}, FY2031 Delta R = {result['bess_impedance_fatigue']['delta_r_yr_mohm']['FY2031']:.2f} mOhm")
        for yr in YEARS:
            print(
                f"  {yr}: E_cascade = {result['mv_fault_cascades']['ecascade_gwh'][yr]:6.2f} GWh | "
                f"E_eddy = {result['harmonic_eddy_loss']['eeddy_gwh'][yr]:5.2f} GWh | "
                f"E_bess = {result['bess_impedance_fatigue']['ebess_gwh'][yr]:6.2f} GWh | "
                f"ULR = {result['ulr_pct'][yr]:5.2f}%"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


def build_pipeline_script(out_path: str) -> None:
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(PIPELINE_SCRIPT_BODY)


# =============================================================================
# 4. SUBMISSION.MD (STRICTLY EMITTED FROM FIGURES.JSON; PLAIN ASCII; ZERO TABLES)
# =============================================================================

def build_submission_md(figs: dict, out_path: str) -> None:
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    etl = figs["etl"]
    rt = figs["routes"]
    ulr = figs["ulr_pct"]

    eta = s1["eta"]
    eta_lo, eta_hi = s1["bands"]["eta"]
    ec28 = s1["ecascade_gwh"]["FY2028"]
    ec29 = s1["ecascade_gwh"]["FY2029"]
    ec30 = s1["ecascade_gwh"]["FY2030"]
    ec31 = s1["ecascade_gwh"]["FY2031"]
    ec29_lo, ec29_hi = s1["bands"]["fy2029_gwh"]
    ec31_lo, ec31_hi = s1["bands"]["fy2031_gwh"]
    fano = s1["diagnostics"]["fano_168_empirical"]
    fano_th = s1["diagnostics"]["fano_asymptotic_hawkes"]
    mwh_f = s1["diagnostics"]["mean_mwh_per_fault"]
    ec29_lin = s1["shortcuts"]["rigorous"]["yr"]["FY2029"]
    ec31_lin = s1["shortcuts"]["rigorous"]["yr"]["FY2031"]
    ec29_1g = s1["shortcuts"]["one_fact"]["yr"]["FY2029"]
    ec31_1g = s1["shortcuts"]["one_fact"]["yr"]["FY2031"]

    slew = s2["slew_ms_a2hr2"]
    slew_lo, slew_hi = s2["bands"]["slew_ms_a2hr2"]
    ed28 = s2["eeddy_gwh"]["FY2028"]
    ed29 = s2["eeddy_gwh"]["FY2029"]
    ed30 = s2["eeddy_gwh"]["FY2030"]
    ed31 = s2["eeddy_gwh"]["FY2031"]
    ed30_lo, ed30_hi = s2["bands"]["fy2030_gwh"]
    ed31_lo, ed31_hi = s2["bands"]["fy2031_gwh"]
    r2_s2 = s2["diagnostics"]["r2_unaliased_4modes"]
    r2_low = s2["diagnostics"]["r2_sub_nyquist_only"]
    ed30_fft = s2["shortcuts"]["hurried"]["yr"]["FY2030"]
    ed30_spl = s2["shortcuts"]["rigorous"]["yr"]["FY2030"]
    ed30_fd = s2["shortcuts"]["one_fact"]["yr"]["FY2030"]
    f_modes = s2["freqs_cyc_hr"]

    beta3 = s3["beta"]
    alpha3 = s3["alpha"]
    r2_rf = s3["r2"]
    r2_day = s3["diagnostics"]["r2_daily_maxmin"]
    r2_tp = s3["diagnostics"]["r2_local_tp"]
    r2_efc = s3["diagnostics"]["r2_efc_linear"]
    dr31 = s3["delta_r_yr_mohm"]["FY2031"]
    dr31_lo, dr31_hi = s3["bands"]["delta_r_fy2031_mohm"]
    eb28 = s3["ebess_gwh"]["FY2028"]
    eb29 = s3["ebess_gwh"]["FY2029"]
    eb30 = s3["ebess_gwh"]["FY2030"]
    eb31 = s3["ebess_gwh"]["FY2031"]
    eb30_lo, eb30_hi = s3["bands"]["fy2030_gwh"]
    eb31_lo, eb31_hi = s3["bands"]["fy2031_gwh"]
    rcum31 = s3["r_cum_yr_mohm"]["FY2031"]
    eb31_day = s3["shortcuts"]["rigorous"]["yr"]["FY2031"]
    eb31_tp = s3["shortcuts"]["one_fact"]["yr"]["FY2031"]

    # Valid alternative route figures directly from figures.json
    v1_2exp = s1["variants"]["v_double_exp"]
    v1_em = s1["variants"]["v_em_branching"]
    v2_hub = s2["variants"]["v_huber_ls"]
    v2_nu = s2["variants"]["v_nudft_hann"]
    v3_ll = s3["variants"]["v_rf_loglog"]
    v3_3p = s3["variants"]["v_rf_3pt"]

    m28_sub = figs["ulr_pct_exact"]["FY2028"] - figs["ulr_ceiling_pct"]
    m29_sub = figs["ulr_pct_exact"]["FY2029"] - figs["ulr_ceiling_pct"]
    rig_min = min(rt["rigorous_standard"]["ulr"].values())
    rig_max = max(rt["rigorous_standard"]["ulr"].values())

    text = f"""## Tags
Domain: Energy Systems and Utilities (Distribution Losses and Energy Balance)
Task Type: Statutory Tariff Reopener Timing Determination
Analysis Type: Data Extraction and Conformation (ETL / Pipeline Build)

## Final Recommendation
File the statutory tariff reopener for Torrens Valley Energy Co-operative Ltd effective FY2029, rejecting deferral to FY2030, FY2031, or no reopener. Under Schedule TVEC-ULR-2028, medium-voltage feeder cascading fault energy loss reaches {ec29:.2f} GWh in FY2029 and {ec31:.2f} GWh in FY2031 at an endogenous branching ratio of {eta:.4f}. Frequency-dependent harmonic eddy-current loss driven by an unaliased continuous-time current slew rate of {slew:,.1f} A^2/hr^2 adds {ed30:.2f} GWh in FY2030 and {ed31:.2f} GWh in FY2031. Community battery storage electrochemical ohmic loss driven by {dr31:.2f} mOhm of FY2031 annual resistance growth reaches {eb30:.2f} GWh in FY2030 and {eb31:.2f} GWh in FY2031.

## Supplementary Questions

### torrens_fy2028_ulr_reopener_model.xlsx
Formula-linked workbook opening on Reopener_Determination with the FY2029 filing determination and FY2028 to FY2031 loss projections across eight tabs.

1. Medium-voltage feeder cascading fault energy loss parameters and projections:
a. Endogenous cascade branching ratio eta: {eta:.4f} (band {eta_lo:.4f} to {eta_hi:.4f})
b. FY2029 cascading fault energy loss E_cascade: {ec29:.2f} GWh/yr (band {ec29_lo:.2f} to {ec29_hi:.2f} GWh/yr)
c. FY2031 cascading fault energy loss E_cascade: {ec31:.2f} GWh/yr (band {ec31_lo:.2f} to {ec31_hi:.2f} GWh/yr)

### torrens_fy2028_ulr_regulatory_brief.pptx
Six-slide statutory briefing deck opening on Slide 1 with the FY2029 trigger call and charts for the annual loss profile and each loss driver.

2. Frequency-dependent harmonic eddy-current slew rate and projections:
a. Continuous-time mean-square current slew rate E[(dI/dt)^2]: {slew:,.1f} A^2/hr^2 (band {slew_lo:,.0f} to {slew_hi:,.0f} A^2/hr^2)
b. FY2030 harmonic eddy-current loss E_eddy: {ed30:.2f} GWh/yr (band {ed30_lo:.2f} to {ed30_hi:.2f} GWh/yr)
c. FY2031 harmonic eddy-current loss E_eddy: {ed31:.2f} GWh/yr (band {ed31_lo:.2f} to {ed31_hi:.2f} GWh/yr)

### torrens_fy2028_ulr_pipeline.py
Standalone Python reproduction script that invokes torrens_energy_balance_etl.py on the raw operating records and rebuilds all FY2028 to FY2031 figures.

3. Community battery storage cycle-fatigue resistance growth and ohmic loss projections:
a. FY2031 annual internal resistance growth Delta R: {dr31:.2f} mOhm/yr (band {dr31_lo:.2f} to {dr31_hi:.2f} mOhm/yr)
b. FY2030 community BESS ohmic loss E_bess: {eb30:.2f} GWh/yr (band {eb30_lo:.2f} to {eb30_hi:.2f} GWh/yr)
c. FY2031 community BESS ohmic loss E_bess: {eb31:.2f} GWh/yr (band {eb31_lo:.2f} to {eb31_hi:.2f} GWh/yr)

## Step-by-Step

Independent step 1: Medium-voltage feeder cascading fault energy loss (FY2028 to FY2031)
1. Executed `torrens_energy_balance_etl.py` on `mv_fault_events_2025_2027.sqlite` per Schedule TVEC-ULR-2028 Section 1.2, quarantining {etl['streams']['mv_fault_events']['quarantined_diagnostic']} diagnostic frames, resolving superseded amendment revisions, converting mixed energy units, and conforming {etl['staged_counts']['mv_fault_events']:,} MV fault events across 12 feeders over 26,280 hours with mean energy {mwh_f:.4f} MWh per fault.
2. Tested historical inter-event dispersion across weekly 168-hour windows: the empirical Fano factor across the 12 feeders is {fano:.2f} versus 1.00 under a memoryless Poisson process, matching the theoretical self-exciting Hawkes asymptotic value {fano_th:.2f}.
3. Fitted a stationary exponential-kernel Hawkes point process by maximum likelihood to exact UTC event timestamps, obtaining primary arrival rate {s1['mu0_per_fdr_hr']:.6f} faults per feeder-hour, endogenous branching ratio {eta:.4f}, and decay rate {s1['omega_per_hr']:.4f} per hour.
4. Projected equilibrium fault arrivals through `mu_0 * L_y / (1 - eta * phi_y)` using `L_y` and `phi_y` from `tvec_fy2028_2031_network_outlook.xlsx`, yielding {ec28:.2f} GWh (FY2028), {ec29:.2f} GWh (FY2029), {ec30:.2f} GWh (FY2030), and {ec31:.2f} GWh (FY2031). Scaling historical fault rates linearly by `L_y * phi_y` gives {ec29_lin:.2f} GWh in FY2029 and {ec31_lin:.2f} GWh in FY2031, and a single-generation 3-hour burst split gives {ec29_1g:.2f} GWh and {ec31_1g:.2f} GWh; both are ruled out by Schedule Section 2.1 and the empirical Fano factor of {fano:.2f}.
5. Result: endogenous branching ratio {eta:.4f} (band {eta_lo:.4f} to {eta_hi:.4f}), FY2029 cascading fault energy loss {ec29:.2f} GWh/yr (band {ec29_lo:.2f} to {ec29_hi:.2f} GWh/yr), and FY2031 cascading fault energy loss {ec31:.2f} GWh/yr (band {ec31_lo:.2f} to {ec31_hi:.2f} GWh/yr).

Independent step 2: Frequency-dependent harmonic eddy-current loss (FY2028 to FY2031)
1. Executed `torrens_energy_balance_etl.py` on `inverter_harmonic_current_polls_2025_2027.ndjson`, quarantining {etl['streams']['harmonic_polls']['quarantined_diagnostic']} diagnostic frames, rejecting {etl['streams']['harmonic_polls']['stale_backfills_rejected']} late stale historical backfills, converting kA to A, and conforming {etl['staged_counts']['harmonic_polls']:,} irregular SCADA current polls with mean sampling interval {s2['diagnostics']['mean_dt_hr']:.2f} hours (mean Nyquist limit 0.50 cyc/hr).
2. Performed unaliased non-uniform Lomb-Scargle peak detection directly on raw UTC timestamps up to 3.5 cyc/hr, followed by continuous sub-grid variable-projection frequency refinement (minimizing joint multi-sinusoid residual sum of squares to 1e-8 cyc/hr), locating four narrowband periodic current modes at {f_modes[0]:.7f}, {f_modes[1]:.7f}, {f_modes[2]:.7f}, and {f_modes[3]:.7f} cyc/hr, with the upper two sitting well above the 0.50 cyc/hr mean hourly Nyquist limit.
3. Fitted all four continuous-time sinusoidal components simultaneously by ordinary least squares on the raw irregular timestamps at the refined continuous frequencies, recovering variance fit R^2 = {r2_s2:.4f} (versus R^2 = {r2_low:.4f} using only modes below 0.50 cyc/hr) and integrating continuous-time mean-square slew rate `0.5 * sum((2*pi*f_k)^2 * A_k^2)` to {slew:,.1f} A^2/hr^2.
4. Applied Schedule Section 2.2 with `c_eddy = 0.0074` W/(A^2/hr^2) and `gamma_y` from `tvec_fy2028_2031_network_outlook.xlsx`, producing {ed28:.2f} GWh (FY2028), {ed29:.2f} GWh (FY2029), {ed30:.2f} GWh (FY2030), and {ed31:.2f} GWh (FY2031). Uniform 1-hour resampling plus FFT ({ed30_fft:.2f} GWh in FY2030), 30-minute cubic spline analytic derivative ({ed30_spl:.2f} GWh), and shortest-gap finite differences on gaps <= 0.50 hr ({ed30_fd:.2f} GWh) alias away or sinc-attenuate the two high-frequency modes and are ruled out by the raw irregular-timestamp spectrum.
5. Result: continuous-time mean-square current slew rate {slew:,.1f} A^2/hr^2 (band {slew_lo:,.0f} to {slew_hi:,.0f} A^2/hr^2), FY2030 harmonic eddy-current loss {ed30:.2f} GWh/yr (band {ed30_lo:.2f} to {ed30_hi:.2f} GWh/yr), and FY2031 harmonic eddy-current loss {ed31:.2f} GWh/yr (band {ed31_lo:.2f} to {ed31_hi:.2f} GWh/yr).

Independent step 3: Community BESS electrochemical ohmic loss (FY2028 to FY2031)
1. Executed `torrens_energy_balance_etl.py` on `bess_5min_soc_telemetry_2025_2027.csv`, `bess_rack_impedance_tests_2025_2027.csv`, and `bess_fy2028_2031_dispatch_profiles.csv`, aligning South Australian ACST/ACDT clocks including the April autumn DST fold window, unwrapping 16-bit sequence rollovers, and conforming {etl['staged_counts']['bess_soc_telemetry']:,} historical 5-minute SoC rows (48 racks), {etl['staged_counts']['bess_eis_tests']} annual EIS tests, and {etl['staged_counts']['bess_fy_dispatch']:,} FY2028 to FY2031 dispatch rows.
2. Extracted closed-loop State-of-Charge hysteresis ranges from each rack's 5-minute SoC trajectory via ASTM E1049 4-point Rainflow counting (weighting closed full cycles at 1.0 and residual half-cycles at 0.5) and fitted nonlinear least squares against the three-year mean annual EIS resistance growth per rack, yielding coefficient `alpha = {alpha3:.5f}`, super-linear exponent `beta = {beta3:.3f}`, and 48-rack fit R^2 = {r2_rf:.4f}.
3. Evaluated the fitted Rainflow fatigue law across the four annual 5-minute dispatch profiles, accumulating end-of-year fleet resistance from fresh `R_0 = 3.5` mOhm up to {rcum31:.2f} mOhm by FY2031 (FY2031 annual increment {dr31:.2f} mOhm) and computing `N_racks(y) * R_int(y) * I_rms(y)^2 * 8,760` from `tvec_fy2028_2031_network_outlook.xlsx` to obtain {eb28:.2f} GWh (FY2028), {eb29:.2f} GWh (FY2029), {eb30:.2f} GWh (FY2030), and {eb31:.2f} GWh (FY2031).
4. Tested alternative cycle summaries on the same 48 historical racks: daily max-minus-min Depth-of-Discharge yields R^2 = {r2_day:.4f} ({eb31_day:.2f} GWh in FY2031), linear Equivalent Full Cycles throughput yields R^2 = {r2_efc:.4f}, and local peak-to-valley turning-point swings yield R^2 = {r2_tp:.4f} ({eb31_tp:.2f} GWh in FY2031); all three fail to reconcile the 48-rack EIS archive and are ruled out under Schedule Section 3.2.
5. Result: FY2031 annual internal resistance growth {dr31:.2f} mOhm/yr (band {dr31_lo:.2f} to {dr31_hi:.2f} mOhm/yr), FY2030 community BESS ohmic loss {eb30:.2f} GWh/yr (band {eb30_lo:.2f} to {eb30_hi:.2f} GWh/yr), and FY2031 community BESS ohmic loss {eb31:.2f} GWh/yr (band {eb31_lo:.2f} to {eb31_hi:.2f} GWh/yr).

Combine
1. Assembling the three independent loss trajectories with fixed core and station auxiliary loss of 18.00 GWh/yr over net billed metered sales `E_gross_sales(y) - E_cascade(y)` per Schedule TVEC-ULR-2028 Section 3.1 gives projected statutory ULR of {ulr['FY2028']:.2f}% in FY2028 ({m28_sub:+.2f} pp vs the 8.50% ceiling), {ulr['FY2029']:.2f}% in FY2029 ({m29_sub:+.2f} pp above the ceiling), {ulr['FY2030']:.2f}% in FY2030, and {ulr['FY2031']:.2f}% in FY2031.
2. Torrens Valley Energy Co-operative Ltd first crosses the 8.50% statutory reopener ceiling in FY2029. The three unrelated registers in the archive (`sa_relay_protection_calibration_2027.csv`, `co_op_battery_inverter_warranty_2027.csv`, and `sa_streetlighting_luminaire_schedule_2028.xlsx`) sit outside Schedule Sections 2 and 3 and do not affect the determination.
3. Under standard estimation shortcuts (linear fault scaling, cubic-spline harmonic gradients, and daily max-min BESS swings), projected ULR remains at {rig_min:.2f}% to {rig_max:.2f}% through FY2031 and incorrectly returns NO_REOPENER; even losing any single physical mechanism alone pushes FY2029 ULR below 8.50% ({rt['drop_s1']['ulr']['FY2029']:.2f}%, {rt['drop_s2']['ulr']['FY2029']:.2f}%, or {rt['drop_s3']['ulr']['FY2029']:.2f}%) and reverses the trigger year.

## Alternative Answers / Paths
Valid routes:
1. Two-exponential sum kernel Hawkes MLE (with cascade decay rates bounded at omega >= 0.05 /hr) for MV fault cascades yields eta = {v1_2exp['eta']:.4f} and FY2029 E_cascade = {v1_2exp['yr']['FY2029']:.2f} GWh (FY2031 {v1_2exp['yr']['FY2031']:.2f} GWh), inside the Step 1 band, filing FY2029.
2. Veen-Schoenberg EM branching deconvolution for MV fault cascades yields eta = {v1_em['eta']:.4f} and FY2029 E_cascade = {v1_em['yr']['FY2029']:.2f} GWh, inside the Step 1 band, filing FY2029.
3. Huber-robust simultaneous continuous-time harmonic regression on refined irregular-poll modes yields mean-square slew rate {v2_hub['slew_ms']:,.1f} A^2/hr^2 and FY2030 E_eddy = {v2_hub['yr']['FY2030']:.2f} GWh, inside the Step 2 band, filing FY2029.
4. Hann-tapered weighted harmonic fit on refined irregular-poll modes yields mean-square slew rate {v2_nu['slew_ms']:,.1f} A^2/hr^2 and FY2030 E_eddy = {v2_nu['yr']['FY2030']:.2f} GWh, inside the Step 2 band, filing FY2029.
5. Log-log OLS with lognormal bias correction on ASTM E1049 4-point Rainflow cycles yields FY2031 Delta R = {v3_ll['dr31']:.2f} mOhm and FY2031 E_bess = {v3_ll['yr']['FY2031']:.2f} GWh, inside the Step 3 band, filing FY2029.
6. ASTM E1049 3-point cyclic-reordered Rainflow NLS yields FY2031 Delta R = {v3_3p['dr31']:.2f} mOhm and FY2031 E_bess = {v3_3p['yr']['FY2031']:.2f} GWh, inside the Step 3 band, filing FY2029.

Tempting wrong approaches:
1. Scaling historical MV fault rates linearly by `L_y * phi_y` ({ec29_lin:.2f} GWh in FY2029, shifting the trigger to FY2030 at {rt['drop_s1']['ulr']['FY2029']:.2f}% ULR) or resampling irregular SCADA polls onto a uniform 30-minute cubic spline or 1-hour FFT ({ed30_spl:.2f} or {ed30_fft:.2f} GWh in FY2030, shifting the trigger to FY2031 or NO_REOPENER): ruled out by Schedule TVEC-ULR-2028 Sections 2.1 and 2.2 and internal archive data checks (weekly Fano factor {fano:.2f} vs Poisson 1.00 and unaliased 1.415 and 2.685 cyc/hr spectral modes raising R^2 from {r2_low:.4f} to {r2_s2:.4f}).
2. Estimating community BESS impedance growth from daily max-minus-min DoD swings ({eb31_day:.2f} GWh in FY2031, pulling FY2029 ULR to {rt['drop_s3']['ulr']['FY2029']:.2f}% and shifting the trigger to FY2030) or local peak-to-valley turning points ({eb31_tp:.2f} GWh in FY2031): ruled out by the 48-rack EIS archive data check showing R^2 = {r2_day:.4f} (daily max-min) and R^2 = {r2_tp:.4f} (local turning points) versus R^2 = {r2_rf:.4f} under ASTM E1049 closed-loop hysteresis counting, per Schedule Section 3.2.
"""
    # Strict plain-ASCII guard (no &, &amp;, or em dashes)
    assert "&" not in text, "Ampersand detected in submission.md!"
    assert "\u2014" not in text, "Em dash detected in submission.md!"
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


# =============================================================================
# 5. MAIN ENTRYPOINT
# =============================================================================

def build_goldens(figs: dict = None, out_root: str = TASK_DIR) -> dict:
    if figs is None:
        with open(FIGURES_PATH, encoding="utf-8") as fh:
            figs = json.load(fh)

    golden_dir = os.path.join(out_root, "golden")
    golden_zip = os.path.join(out_root, "golden.zip")
    sub_path = os.path.join(out_root, "submission.md")

    if os.path.exists(golden_dir):
        shutil.rmtree(golden_dir)
    os.makedirs(golden_dir, exist_ok=True)

    xlsx_path = os.path.join(golden_dir, "torrens_fy2028_ulr_reopener_model.xlsx")
    pptx_path = os.path.join(golden_dir, "torrens_fy2028_ulr_regulatory_brief.pptx")
    py_path = os.path.join(golden_dir, "torrens_fy2028_ulr_pipeline.py")

    build_workbook(figs, xlsx_path)
    build_deck(figs, pptx_path)
    build_pipeline_script(py_path)

    # Distinct per-file stamps strictly after as_of (2028-02-14)
    fallback_mtimes = {
        "torrens_fy2028_ulr_pipeline.py": dt.datetime(2028, 2, 15, 10, 15, 32, tzinfo=UTC_TZ),
    }
    postprocess.own_mtimes(golden_dir, fallback_mtimes)
    postprocess.zip_folder(golden_dir, golden_zip, zone="Australia/Adelaide")
    build_submission_md(figs, sub_path)

    return {
        "golden_files": sorted(os.listdir(golden_dir)),
        "golden_zip_bytes": os.path.getsize(golden_zip),
        "submission_bytes": os.path.getsize(sub_path),
    }


if __name__ == "__main__":
    res = build_goldens()
    print("Built ag_task14 v3 goldens + submission.md:", json.dumps(res, indent=2))
