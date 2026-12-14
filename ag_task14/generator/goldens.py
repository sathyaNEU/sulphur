#!/usr/bin/env python3
"""
ag_task14 v4 -- Golden Deliverables & Submission Generator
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
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
FIGURES_PATH = os.path.join(GEN_DIR, "figures.json")

sys.path.insert(0, GEN_DIR)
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
    """Remove all tEXt/iTXt/zTXt/tIME chunks from a PNG so matplotlib metadata never leaks (audit_containers H1)."""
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
                continue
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
        ("Continuous-Time Current Correlation Time (tau)", "=Conductor_Joule_Loss!B5", "minutes", f"{s1['bands']['tau_ou_min'][0]:.2f} to {s1['bands']['tau_ou_min'][1]:.2f} min", "Conductor_Joule_Loss", "0.00"),
        ("MV Feeder Conductor Joule Loss (FY2029)", "=Conductor_Joule_Loss!C16", "GWh/yr", f"{s1['bands']['fy2029_gwh'][0]:.2f} to {s1['bands']['fy2029_gwh'][1]:.2f} GWh", "Conductor_Joule_Loss", "0.00"),
        ("MV Feeder Conductor Joule Loss (FY2031)", "=Conductor_Joule_Loss!E16", "GWh/yr", f"{s1['bands']['fy2031_gwh'][0]:.2f} to {s1['bands']['fy2031_gwh'][1]:.2f} GWh", "Conductor_Joule_Loss", "0.00"),
        ("Continuous-Time Current Slew Power E[(dI/dt)^2]", "=Harmonic_Eddy_Loss!E11", "A^2/hr^2", f"{s2['bands']['slew_ms_a2hr2'][0]:,.0f} to {s2['bands']['slew_ms_a2hr2'][1]:,.0f} A^2/hr^2", "Harmonic_Eddy_Loss", "#,##0.0"),
        ("Harmonic Eddy-Current Loss (FY2030)", "=Harmonic_Eddy_Loss!D18", "GWh/yr", f"{s2['bands']['fy2030_gwh'][0]:.2f} to {s2['bands']['fy2030_gwh'][1]:.2f} GWh", "Harmonic_Eddy_Loss", "0.00"),
        ("Harmonic Eddy-Current Loss (FY2031)", "=Harmonic_Eddy_Loss!E18", "GWh/yr", f"{s2['bands']['fy2031_gwh'][0]:.2f} to {s2['bands']['fy2031_gwh'][1]:.2f} GWh", "Harmonic_Eddy_Loss", "0.00"),
        ("FY2031 Mean-Square Neutral Current E[I_N^2]", "=Neutral_Return_Loss!E12", "A^2", f"{s3['bands']['mean_in2_fy2031_a2'][0]:,.0f} to {s3['bands']['mean_in2_fy2031_a2'][1]:,.0f} A^2", "Neutral_Return_Loss", "#,##0"),
        ("Three-Phase Neutral-Return Loss (FY2029)", "=Neutral_Return_Loss!C13", "GWh/yr", f"{s3['bands']['fy2029_gwh'][0]:.2f} to {s3['bands']['fy2029_gwh'][1]:.2f} GWh", "Neutral_Return_Loss", "0.00"),
        ("Three-Phase Neutral-Return Loss (FY2031)", "=Neutral_Return_Loss!E13", "GWh/yr", f"{s3['bands']['fy2031_gwh'][0]:.2f} to {s3['bands']['fy2031_gwh'][1]:.2f} GWh", "Neutral_Return_Loss", "0.00"),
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

    ws0["A24"] = "FY2028 to FY2031 Annual Loss Profile and Statutory ULR Summary"
    ws0["A24"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    sum_hdr = ["Component", "FY2028", "FY2029", "FY2030", "FY2031", "Unit"]
    for c, h in enumerate(sum_hdr, start=1):
        ws0.cell(25, c, h)
    _style_hdr(ws0, 25, 1, 6)
    mirror = [
        ("MV Feeder Conductor Joule Loss (E_cond)", 5, "0.00", "GWh/yr"),
        ("Harmonic Eddy-Current Loss (E_eddy)", 6, "0.00", "GWh/yr"),
        ("Three-Phase Neutral-Return Loss (E_neutral)", 7, "0.00", "GWh/yr"),
        ("Fixed Iron-Core and Station Aux Loss", 8, "0.00", "GWh/yr"),
        ("Total Unrecovered Distribution Loss (E_loss)", 9, "0.00", "GWh/yr"),
        ("Total Network Energy Injected (Sales + E_loss)", 10, "#,##0.00", "GWh/yr"),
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
        _style_data_row(ws0, off, 1, 6, zebra=(off % 2 == 1), bold=(lbl.startswith("Projected") or lbl.startswith("Total Unrecovered") or lbl.startswith("Statutory")))
        if lbl.startswith("Statutory"):
            ws0.cell(off, 2).fill = PatternFill("solid", fgColor=GREEN_BG)
            ws0.cell(off, 2).font = Font(name="Calibri", size=10, bold=True, color=GREEN_FG)
            for ci in (3, 4, 5):
                ws0.cell(off, ci).fill = PatternFill("solid", fgColor=AMBER_BG)
                ws0.cell(off, ci).font = Font(name="Calibri", size=10, bold=True, color=AMBER_FG)
    ws0.freeze_panes = "A8"
    _autosize_sheet(ws0)
    ws0.column_dimensions["A"].width = 48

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

    # Row indices:
    # 5: Net Billed Metered Sales
    # 6: Fixed Iron-Core and Station Aux Loss
    # 7: Statutory ULR Reopener Ceiling
    # 8: Diurnal Mean Load Scale (L_y)
    # 9: Sub-Hourly DER Volatility Scale (kappa_y)
    # 10: Inverter Harmonic Current Growth Factor (gamma_y)
    # 11: Zone Neutral-Return Resistance (R_neutral_zone)
    param_rows = [
        ("Net Annual Billed Metered Sales (E_billed_sales)", [ol["billed_sales_gwh"][y] for y in YEARS], "#,##0.0", "GWh/yr"),
        ("Fixed Iron-Core and Station Aux Loss (E_core_fixed)", [figs["e_core_fixed_gwh"]] * 4, "0.00", "GWh/yr"),
        ("Statutory ULR Reopener Ceiling", [figs["ulr_ceiling_pct"]] * 4, "0.00", "percent"),
        ("Diurnal Mean Load Scale Factor (L_y)", [ol["l_scale"][y] for y in YEARS], "0.00", "ratio"),
        ("Sub-Hourly DER Volatility Scale Factor (kappa_y)", [ol["kappa"][y] for y in YEARS], "0.00", "ratio"),
        ("Inverter Harmonic Current Growth Factor (gamma_y)", [ol["gamma"][y] for y in YEARS], "0.00", "ratio"),
        ("Zone Neutral-Return Resistance (R_neutral_zone)", [ol["r_neutral_zone_ohm"]] * 4, "0.0", "Ohm"),
    ]
    for r_i, (lbl, vals, nfmt, unit) in enumerate(param_rows, start=5):
        ws1.cell(r_i, 1, lbl)
        for ci, v in enumerate(vals, start=2):
            c_obj = ws1.cell(r_i, ci, v)
            c_obj.number_format = nfmt
            c_obj.alignment = Alignment(horizontal="right")
        ws1.cell(r_i, 6, unit)
        _style_data_row(ws1, r_i, 1, 6, zebra=(r_i % 2 == 1))

    ws1["A14"] = "Fixed Physical and Contract Constants"
    ws1["A14"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for c, h in enumerate(("Constant", "Value", "Unit", "Reference"), start=1):
        ws1.cell(15, c, h)
    _style_hdr(ws1, 15, 1, 4)
    # Row indices:
    # 16: Active MV Distribution Feeders (N_feeders) = 12
    # 17: Operating Hours per Fiscal Year = 8760
    # 18: IEEE C57.110 Eddy Loss Coefficient (c_eddy) = 0.0074
    # 19: Active Feeder Zones (N_zones) = 12
    # 20: SCADA Integrating-Meter Window (Delta) = 15.0 min
    # 21: Unlabelled Single-Phase Laterals = 48
    consts = [
        ("Active MV Distribution Feeders (N_feeders)", ol["n_feeders"], "feeders", "Schedule Sec 2.1", "0"),
        ("Operating Hours per Fiscal Year", ol["hours_per_year"], "hours/yr", "Schedule Sec 2.1-2.3", "#,##0"),
        ("IEEE C57.110 Eddy Loss Coefficient (c_eddy)", ol["c_eddy"], "kW / (A^2/hr^2)", "Schedule Sec 2.2", "0.0000"),
        ("Active Feeder Zones (N_zones)", ol["n_zones"], "zones", "Schedule Sec 2.3", "0"),
        ("SCADA Integrating-Meter Window (Delta)", 15.0, "minutes", "Schedule Sec 2.1", "0.0"),
        ("Single-Phase Distribution Laterals (M)", 48, "laterals", "Schedule Sec 2.3", "0"),
    ]
    for r_i, (lbl, v, u, ref, nfmt) in enumerate(consts, start=16):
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
    # TAB 3: Conductor_Joule_Loss
    # -------------------------------------------------------------------------
    ws2 = wb.create_sheet("Conductor_Joule_Loss")
    ws2["A1"] = "Medium-Voltage Feeder Conductor Joule Heating Loss Model (Schedule Section 2.1)"
    ws2["A1"].font = Font(name="Calibri", size=12, bold=True, color=NAVY)
    ws2["A2"] = "Source: conformed mv_feeder_15min_current_2025_2027.csv (72,000 15-min intervals across 12 rural SA feeders)"
    ws2["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=MUTED)

    for c, h in enumerate(("Parameter / Diagnostic", "Estimate", "Unit", "Interpretation"), start=1):
        ws2.cell(4, c, h)
    _style_hdr(ws2, 4, 1, 4)

    d1 = s1["diagnostics"]
    # Row 5: tau_ou_min
    # Row 6: u = Delta / tau (LIVE)
    # Row 7: Vanmarcke gamma(u) = (2/u^2)*(u - 1 + EXP(-u)) (LIVE)
    # Row 8: Weighted diurnal mean-square sum(R_f * E[mu_f^2]) (LIVE SUMPRODUCT from ledger below)
    # Row 9: Weighted 15-min residual variance sum(R_f * Var(X_bar_f)) (LIVE SUMPRODUCT from ledger below)
    # Row 10: Deconvolved instantaneous variance sum(R_f * sigma_f^2) = B9 / B7 (LIVE)
    # Row 11: Empirical lag-1 block ACF rho_1
    # Row 12: Whittle 2*DeltaLL vs discrete AR(1)
    # Row 13: Whittle 2*DeltaLL vs Matern-3/2
    s1_meta = [
        ("Continuous-Time Fluctuation Correlation Time (tau)", s1["tau_ou_min"], "minutes", "Block-averaged Ornstein-Uhlenbeck ARMA(1,1) MLE across 12 feeders", "0.00"),
        ("Dimensionless Averaging Ratio u = Delta / tau", "=Regulatory_Parameters!$B$20/B5", "ratio", "15.0-minute SCADA integrating-meter window divided by tau", "0.0000"),
        ("Vanmarcke Variance-Attenuation Factor gamma(u)", "=(2/(B6^2))*(B6-1+EXP(-B6))", "fraction", "Share of instantaneous fluctuating Joule variance preserved by 15-min averaging", "0.0000"),
        ("Resistance-Weighted Diurnal Mean-Square Sum(R*E[mu^2])", "=SUMPRODUCT(D31:D42,E31:E42)", "Ohm * A^2", "Periodic 24h+12h diurnal load heating base across 12 trunks", "#,##0.0"),
        ("Resistance-Weighted 15-min Residual Variance Sum(R*Var15m)", "=SUMPRODUCT(D31:D42,F31:F42)", "Ohm * A^2", "Observed 15-min block-averaged fluctuating variance (attenuated by gamma)", "#,##0.0"),
        ("Deconvolved Instantaneous Fluctuation Variance Sum(R*sig^2)", "=B9/B7", "Ohm * A^2", "True continuous-time sub-hourly Joule variance after Vanmarcke inversion", "#,##0.0"),
        ("Empirical Lag-1 Block Autocorrelation (rho_1)", d1["acfs_lag0_to_6"][1], "ratio", f"Positive-MA signature: rho_2/rho_1 = {d1['rho2_over_rho1']:.3f} < rho_1", "0.0000"),
        ("Whittle Likelihood Ratio vs Discrete AR(1)", d1["whittle_2delta_ll_vs_ar1"], "2 * delta LL", "Decisive rejection of discrete AR(1) (which lacks positive MA boxcar root)", "#,##0.0"),
        ("Whittle Likelihood Ratio vs Smooth Matern-3/2", d1["whittle_2delta_ll_vs_matern32"], "2 * delta LL", "Decisive rejection of twice-differentiable Matern-3/2 kernel", "#,##0.0"),
    ]
    for r_i, (lbl, v, u, note, nfmt) in enumerate(s1_meta, start=5):
        ws2.cell(r_i, 1, lbl)
        c_obj = ws2.cell(r_i, 2, v)
        c_obj.number_format = nfmt
        c_obj.alignment = Alignment(horizontal="right")
        ws2.cell(r_i, 3, u)
        ws2.cell(r_i, 4, note)
        _style_data_row(ws2, r_i, 1, 4, zebra=(r_i % 2 == 1), bold=(r_i in (5, 7, 10)))

    # FY2028-FY2031 Live Projection Block (Row 15 headers, Row 16 primary live formula)
    for c, h in enumerate(("Conductor Joule Estimation Specification", "FY2028", "FY2029", "FY2030", "FY2031", "Notes"), start=1):
        ws2.cell(15, c, h)
    _style_hdr(ws2, 15, 1, 6)

    ws2.cell(16, 1, "Continuous-Time Vanmarcke OU Deconvolution (Primary)")
    for ci, col_l in enumerate(("B", "C", "D", "E"), start=2):
        # E_cond = ((L_y^2)*Sum(R*mu^2) + (kappa_y^2)*Sum(R*sig^2)) * 8760 / 1e9
        fml = f"=((Regulatory_Parameters!{col_l}$8^2)*$B$8+(Regulatory_Parameters!{col_l}$9^2)*$B$10)*Regulatory_Parameters!$B$17/1000000000"
        c_obj = ws2.cell(16, ci, fml)
        c_obj.number_format = "0.00"
        c_obj.alignment = Alignment(horizontal="right")
    ws2.cell(16, 6, "Schedule Sec 2.1 instantaneous Joule heating with Vanmarcke inversion")
    _style_data_row(ws2, 16, 1, 6, bold=True)

    comp_s1 = [
        ("Direct 15-Minute Interval Squaring (Standard Shortcut)", s1["shortcuts"]["rigorous"]["yr"], "Ignores 35.8% boxcar attenuation; understates FY2029 by -31.6%"),
        ("Linear 15m/30m Variance Extrapolation (Partial Shortcut)", s1["shortcuts"]["one_fact"]["yr"], "Linear slope misses convex OU zero-lag cusp (-15.1%)"),
        ("60-Minute Hourly Rollup Squaring (Quick Shortcut)", s1["shortcuts"]["hurried"]["yr"], "Severe hourly aggregation bias (-54.9% in FY2029)"),
    ]
    for r_i, (lbl, ydict, note) in enumerate(comp_s1, start=17):
        ws2.cell(r_i, 1, lbl)
        for ci, yr in enumerate(YEARS, start=2):
            c_obj = ws2.cell(r_i, ci, round(ydict[yr], 4))
            c_obj.number_format = "0.00"
            c_obj.alignment = Alignment(horizontal="right")
        ws2.cell(r_i, 6, note)
        _style_data_row(ws2, r_i, 1, 6, zebra=(r_i % 2 == 1))

    # Multi-Scale Block-Averaging Variance Scaling Table (Rows 22-28)
    ws2["A21"] = "Multi-Scale Block-Averaging Variance Scaling Verification (15m to 120m Rollups)"
    ws2["A21"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for c, h in enumerate(("Block Window (min)", "Blocks k", "Empirical Var(k*15m)/Var(15m)", "Vanmarcke OU Ratio gamma(k*u)/gamma(u)", "Abs Deviation", "Weighted Variance (Ohm*A^2)"), start=1):
        ws2.cell(22, c, h)
    _style_hdr(ws2, 22, 1, 6)
    for off, rr in enumerate(d1["rollup_table"], start=23):
        ws2.cell(off, 1, rr["window_min"]).number_format = "0"
        ws2.cell(off, 2, rr["k_blocks"]).number_format = "0"
        ws2.cell(off, 3, rr["empirical_var_ratio"]).number_format = "0.0000"
        ws2.cell(off, 4, f"=((2/((B{off}*$B$6)^2))*(B{off}*$B$6-1+EXP(-B{off}*$B$6)))/$B$7").number_format = "0.0000"
        ws2.cell(off, 5, f"=ABS(C{off}-D{off})").number_format = "0.0000"
        ws2.cell(off, 6, rr["weighted_var_ohm_a2"]).number_format = "#,##0"
        _style_data_row(ws2, off, 1, 6, zebra=(off % 2 == 1))

    # 12-Feeder Trunk Ledger (Rows 30-43)
    ws2["A29"] = "12-Feeder Rural MV Trunk Conductor Diagnostic Ledger (6,000 Intervals per Feeder)"
    ws2["A29"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for c, h in enumerate(("Feeder ID", "Substation", "SA Zone", "R_eff (Ohm)", "Diurnal E[mu^2] (A^2)", "15m Var(X_bar) (A^2)", "Deconv sig^2 (A^2)", "Feeder rho_1", "Feeder tau (min)"), start=1):
        ws2.cell(30, c, h)
    _style_hdr(ws2, 30, 1, 9)
    for off, fr in enumerate(d1["feeder_table"], start=31):
        ws2.cell(off, 1, fr["feeder_id"])
        ws2.cell(off, 2, fr["substation"])
        ws2.cell(off, 3, fr["zone"])
        ws2.cell(off, 4, fr["r_eff_ohm"]).number_format = "0.000"
        ws2.cell(off, 5, fr["mu2_a2"]).number_format = "#,##0.0"
        ws2.cell(off, 6, fr["var_15m_a2"]).number_format = "#,##0.0"
        ws2.cell(off, 7, f"=F{off}/$B$7").number_format = "#,##0.0"
        ws2.cell(off, 8, fr["rho1_emp"]).number_format = "0.0000"
        ws2.cell(off, 9, fr["tau_fdr_min"]).number_format = "0.00"
        _style_data_row(ws2, off, 1, 9, zebra=(off % 2 == 1))
    tot_r = 43
    ws2.cell(tot_r, 1, "Fleet Mean / Sum")
    ws2.cell(tot_r, 4, "=SUM(D31:D42)").number_format = "0.000"
    ws2.cell(tot_r, 5, "=AVERAGE(E31:E42)").number_format = "#,##0.0"
    ws2.cell(tot_r, 6, "=AVERAGE(F31:F42)").number_format = "#,##0.0"
    ws2.cell(tot_r, 7, "=AVERAGE(G31:G42)").number_format = "#,##0.0"
    ws2.cell(tot_r, 8, "=AVERAGE(H31:H42)").number_format = "0.0000"
    ws2.cell(tot_r, 9, "=AVERAGE(I31:I42)").number_format = "0.00"
    _style_data_row(ws2, tot_r, 1, 9, bold=True)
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

    ws3.cell(11, 1, "Total Continuous-Time Mean-Square Slew Rate E[(dI/dt)^2]")
    ws3.cell(11, 5, "=SUM(E5:E8)").number_format = "#,##0.0"
    ws3.cell(11, 6, "=SUM(F5:F8)").number_format = "0.0%"
    ws3.cell(11, 7, f"4-mode R^2 = {d2['r2_unaliased_4modes']:.4f} vs sub-Nyquist R^2 = {d2['r2_sub_nyquist_only']:.4f}")
    _style_data_row(ws3, 11, 1, 7, bold=True)

    ws3["A16"] = "Projected Annual Harmonic Eddy-Current Loss (GWh/yr)"
    ws3["A16"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for c, h in enumerate(("Estimator", "FY2028", "FY2029", "FY2030", "FY2031", "Slew Power (A^2/hr^2)", "Assessment"), start=1):
        ws3.cell(17, c, h)
    _style_hdr(ws3, 17, 1, 7)

    ws3.cell(18, 1, "Unaliased Non-Uniform Spectral Estimation (Primary)")
    for ci, col_l in enumerate(("B", "C", "D", "E"), start=2):
        # E_eddy = 12 * c_eddy * (gamma_y^2) * E[(dI/dt)^2] * 8760 / 1e6
        fml = f"=Regulatory_Parameters!$B$16*Regulatory_Parameters!$B$18*(Regulatory_Parameters!{col_l}$10^2)*$E$11*Regulatory_Parameters!$B$17/1000000"
        c_obj = ws3.cell(18, ci, fml)
        c_obj.number_format = "0.00"
        c_obj.alignment = Alignment(horizontal="right")
    ws3.cell(18, 6, "=$E$11").number_format = "#,##0.0"
    ws3.cell(18, 7, "Captures 1.415 and 2.685 cyc/hr modes cleanly")
    _style_data_row(ws3, 18, 1, 7, bold=True)

    comp_s2 = [
        ("30-min Cubic Spline Interpolation + Gradient (Shortcut)", s2["shortcuts"]["rigorous"], "Low-pass filters out super-Nyquist modes (-97.7%)"),
        ("Shortest-Gap Finite Differences dt <= 0.50 hr (Partial Shortcut)", s2["shortcuts"]["one_fact"], "Sinc-attenuated over finite gaps (-91.0%)"),
        ("1-Hour Uniform Grid Resampling + FFT (Quick Shortcut)", s2["shortcuts"]["hurried"], "Hard Nyquist cutoff at 0.50 cyc/hr (-98.9%)"),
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
    # TAB 5: Neutral_Return_Loss
    # -------------------------------------------------------------------------
    ws4 = wb.create_sheet("Neutral_Return_Loss")
    ws4["A1"] = "Three-Phase Neutral-Return Conductor Loss Model (Schedule Section 2.3)"
    ws4["A1"].font = Font(name="Calibri", size=12, bold=True, color=NAVY)
    ws4["A2"] = "Source: conformed lateral_hourly_current_2025_2027.csv (23,040 rows), substation_neutral_ct_2025_2027.sqlite (480 hr), and FY2028-FY2031 profiles"
    ws4["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=MUTED)

    for c, h in enumerate(("Three-Phase Neutral Estimation Model", "Historical I_N^2 R^2", "FY2031 E[I_N^2] (A^2)", "FY2029 E_neutral (GWh)", "FY2031 E_neutral (GWh)", "Diagnostic Basis"), start=1):
        ws4.cell(4, c, h)
    _style_hdr(ws4, 4, 1, 6)

    d3 = s3["diagnostics"]
    s3_models = [
        ("Rank-2 Burer-Monteiro 3-Phase Phasor Sensing (Primary)", s3["r2"], s3["mean_in2_fy2031_a2"], s3["eneutral_gwh"]["FY2029"], s3["eneutral_gwh"]["FY2031"], f"Exact 16/16/16 phase partition; RMSE = {s3['rmse_amps']:.2f} A"),
        ("Full 1,176-Feature Degree-2 CV Ridge (Partial Shortcut)", d3["r2_deg2_ridge_val"], s3["shortcuts"]["one_fact"]["in2_fy2031"], s3["shortcuts"]["one_fact"]["yr"]["FY2029"], s3["shortcuts"]["one_fact"]["yr"]["FY2031"], "Underdetermined p=1,176 > T=480; shrinks cross-phase covariances"),
        ("Diagonal + Linear OLS I_m + I_m^2 (Standard Shortcut)", d3["r2_diag_ols"], s3["shortcuts"]["rigorous"]["in2_fy2031"], s3["shortcuts"]["rigorous"]["yr"]["FY2029"], s3["shortcuts"]["rigorous"]["yr"]["FY2031"], "Omits 120-deg pairwise phasor cancellation terms"),
        ("Proportional Sum(I_m^2) Scaling (Quick Shortcut)", d3["r2_proportional"], s3["shortcuts"]["hurried"]["in2_fy2031"], s3["shortcuts"]["hurried"]["yr"]["FY2029"], s3["shortcuts"]["hurried"]["yr"]["FY2031"], "Treats neutral return as phase-agnostic scalar load"),
    ]
    for r_i, (lbl, r2_v, in31_v, en29_v, en31_v, note) in enumerate(s3_models, start=5):
        ws4.cell(r_i, 1, lbl)
        ws4.cell(r_i, 2, r2_v).number_format = "0.0000"
        ws4.cell(r_i, 3, in31_v).number_format = "#,##0"
        ws4.cell(r_i, 4, en29_v).number_format = "0.00"
        ws4.cell(r_i, 5, en31_v).number_format = "0.00"
        ws4.cell(r_i, 6, note)
        _style_data_row(ws4, r_i, 1, 6, zebra=(r_i % 2 == 1), bold=(r_i == 5))

    ws4["A10"] = "FY2028 to FY2031 Three-Phase Neutral-Return Current and Loss Schedule (Live Formulas)"
    ws4["A10"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for c, h in enumerate(("Metric", "FY2028", "FY2029", "FY2030", "FY2031", "Unit"), start=1):
        ws4.cell(11, c, h)
    _style_hdr(ws4, 11, 1, 6)

    # Row 12: Recovered E[I_N(y)^2]
    ws4.cell(12, 1, "Recovered Mean-Square Neutral Current E[I_N(y)^2]")
    for ci, yr in enumerate(YEARS, start=2):
        ws4.cell(12, ci, s3["mean_in2_yr_a2"][yr]).number_format = "#,##0.0"
    ws4.cell(12, 6, "A^2")
    _style_data_row(ws4, 12, 1, 6)

    # Row 13: Annual Neutral-Return Loss E_neutral(y) = 12 * R_neutral_zone * E[I_N^2] * 8760 / 1e9 (LIVE FORMULA!)
    ws4.cell(13, 1, "Annual Three-Phase Neutral-Return Loss E_neutral(y)")
    for ci, col_l in enumerate(("B", "C", "D", "E"), start=2):
        fml = f"=Regulatory_Parameters!$B$19*Regulatory_Parameters!{col_l}$11*{col_l}12*Regulatory_Parameters!$B$17/1000000000"
        ws4.cell(13, ci, fml).number_format = "0.00"
    ws4.cell(13, 6, "GWh/yr")
    _style_data_row(ws4, 13, 1, 6, zebra=True, bold=True)

    # Row 14: Equivalent RMS Neutral Current sqrt(E[I_N^2])
    ws4.cell(14, 1, "Equivalent Fleet RMS Neutral Current")
    for ci, col_l in enumerate(("B", "C", "D", "E"), start=2):
        ws4.cell(14, ci, f"=SQRT({col_l}12)").number_format = "#,##0.0"
    ws4.cell(14, 6, "A RMS")
    _style_data_row(ws4, 14, 1, 6)

    # 48-Lateral Recovered Phase Equivalence Ledger
    ws4["A17"] = "48-Lateral Recovered Three-Phase Equivalence Ledger (Exact 16 / 16 / 16 Partition)"
    ws4["A17"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for c, h in enumerate(("Lateral ID", "Recovered Phase Class", "Continuous BM Norm", "BM Rel Angle (deg)", "Hist Mean (A)", "FY2028 Mean (A)", "FY2031 Mean (A)", "FY31 vs Hist Shift (A)"), start=1):
        ws4.cell(18, c, h)
    _style_hdr(ws4, 18, 1, 8)
    for idx, lt in enumerate(d3["lateral_table"], start=19):
        ws4.cell(idx, 1, lt["lateral_id"])
        ws4.cell(idx, 2, lt["phase_class"])
        ws4.cell(idx, 3, lt["bm_norm"]).number_format = "0.000"
        ws4.cell(idx, 4, lt["bm_rel_deg"]).number_format = "0.0"
        ws4.cell(idx, 5, lt["hist_mean_amps"]).number_format = "0.00"
        ws4.cell(idx, 6, lt["fy2028_mean_amps"]).number_format = "0.00"
        ws4.cell(idx, 7, lt["fy2031_mean_amps"]).number_format = "0.00"
        ws4.cell(idx, 8, f"=G{idx}-E{idx}").number_format = "+0.00;-0.00;0.00"
        _style_data_row(ws4, idx, 1, 8, zebra=(idx % 2 == 1))
    ws4.freeze_panes = "A5"
    _autosize_sheet(ws4)
    ws4.column_dimensions["A"].width = 48

    # -------------------------------------------------------------------------
    # TAB 6: ULR_Trajectory_FY28_31
    # -------------------------------------------------------------------------
    ws5 = wb.create_sheet("ULR_Trajectory_FY28_31")
    ws5["A1"] = "Statutory Unrecovered Distribution Loss Ratio (ULR) Trajectory (FY2028 to FY2031)"
    ws5["A1"].font = Font(name="Calibri", size=12, bold=True, color=NAVY)
    ws5["A2"] = "Formula (Schedule Sec 3.1): ULR(y) = E_loss(y) / [E_billed_sales(y) + E_loss(y)] * 100%, where E_loss = E_cond + E_eddy + E_neutral + 18.00"
    ws5["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=MUTED)

    for c, h in enumerate(("Line Item", "FY2028", "FY2029", "FY2030", "FY2031", "Unit"), start=1):
        ws5.cell(4, c, h)
    _style_hdr(ws5, 4, 1, 6)

    traj_rows = [
        (5, "MV Feeder Conductor Joule Heating Loss (E_cond)", lambda cl: f"=Conductor_Joule_Loss!{cl}16", "0.00", "GWh/yr", False),
        (6, "Frequency-Dependent Harmonic Eddy Loss (E_eddy)", lambda cl: f"=Harmonic_Eddy_Loss!{cl}18", "0.00", "GWh/yr", False),
        (7, "Three-Phase Neutral-Return Conductor Loss (E_neutral)", lambda cl: f"=Neutral_Return_Loss!{cl}13", "0.00", "GWh/yr", False),
        (8, "Fixed Iron-Core and Station Auxiliary Loss (E_core_fixed)", lambda cl: f"=Regulatory_Parameters!{cl}6", "0.00", "GWh/yr", False),
        (9, "Total Unrecovered Distribution Energy Loss (E_loss)", lambda cl: f"=SUM({cl}5:{cl}8)", "0.00", "GWh/yr", True),
        (10, "Total Network Energy Injected (E_billed_sales + E_loss)", lambda cl: f"=Regulatory_Parameters!{cl}5+{cl}9", "#,##0.00", "GWh/yr", False),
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

    ws5.cell(16, 1, "Earliest Statutory Reopener Trigger Year")
    ws5.cell(16, 2, '=IF(B11>=B12,"FY2028",IF(C11>=C12,"FY2029",IF(D11>=D12,"FY2030",IF(E11>=E12,"FY2031","NO_REOPENER"))))')
    ws5.cell(16, 2).alignment = Alignment(horizontal="center")
    _style_data_row(ws5, 16, 1, 6, bold=True)
    ws5.cell(16, 2).fill = PatternFill("solid", fgColor=AMBER_BG)
    ws5.cell(16, 2).font = Font(name="Calibri", size=11, bold=True, color=AMBER_FG)

    ws5["A19"] = "Alternative Estimation Comparison (Projected ULR % and Filing Trigger)"
    ws5["A19"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for c, h in enumerate(("Estimation Basis", "FY2028 (%)", "FY2029 (%)", "FY2030 (%)", "FY2031 (%)", "Resulting Filing Call"), start=1):
        ws5.cell(20, c, h)
    _style_hdr(ws5, 20, 1, 6)

    scen_rows = [
        ("Primary Filing Model (Vanmarcke OU + Lomb-Scargle + Rank-2 3-Phase)", figs["ulr_pct_exact"], figs["decision_call"]),
        ("Direct 15-min Squaring Only (Other Components Primary)", rt["drop_s1"]["ulr"], rt["drop_s1"]["call"]),
        ("Cubic-Spline Harmonic Eddy Only (Other Components Primary)", rt["drop_s2"]["ulr"], rt["drop_s2"]["call"]),
        ("Diagonal OLS Neutral Return Only (Other Components Primary)", rt["drop_s3"]["ulr"], rt["drop_s3"]["call"]),
        ("All Standard Shortcuts Combined (15m + Spline + Diagonal OLS)", rt["rigorous_standard"]["ulr"], rt["rigorous_standard"]["call"]),
        ("Quick Baseline Combined (60m Rollup + 1-hr FFT + Proportional)", rt["hurried_quick"]["ulr"], rt["hurried_quick"]["call"]),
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
    ws5.column_dimensions["A"].width = 56

    # -------------------------------------------------------------------------
    # TAB 7: ETL_Staging_Control
    # -------------------------------------------------------------------------
    ws6 = wb.create_sheet("ETL_Staging_Control")
    ws6["A1"] = "Operational Telemetry Conformation and Staging Control Ledger"
    ws6["A1"].font = Font(name="Calibri", size=12, bold=True, color=NAVY)
    ws6["A2"] = "Executed via torrens_energy_balance_etl.py v4.0.0 (Australia/Adelaide ACST/ACDT alignment, 6/6 validation PASS)"
    ws6["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=MUTED)

    etl_hdr = [
        "Telemetry Stream", "Source Export File", "Raw Rows", "Diag Quarantined",
        "Superseded Dups", "Stale Backfills Rej", "Unit Conversions", "16-bit Wraps",
        "Staged Rows", "UTC Window Start", "UTC Window End",
    ]
    for c, h in enumerate(etl_hdr, start=1):
        ws6.cell(4, c, h)
    _style_hdr(ws6, 4, 1, len(etl_hdr))

    stream_order = ("feeder_15min_current", "harmonic_polls", "lateral_hourly_current", "substation_neutral_ct", "lateral_fy_profiles")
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
        ("Telemetry Conformation", "All five operational streams were staged directly through torrens_energy_balance_etl.py (v4.0.0): diagnostic frames quarantined, ACST/ACDT timestamps including April autumn DST fold aligned to UTC, 16-bit sequence rollovers unwrapped, mixed A/kA/mA units converted, and superseded revisions/stale backfills screened."),
        ("Excluded Non-ULR Files", "Three utility files sit outside Schedule TVEC-ULR-2028 Sections 2 and 3 and were excluded: sa_relay_protection_calibration_2027.csv (substation protection relay bench tests), co_op_battery_inverter_warranty_2027.csv (vendor warranty tickets), and sa_streetlighting_luminaire_schedule_2028.xlsx (public unmetered streetlighting tariffs)."),
        ("Conductor Joule Model", f"Exact conditional Gaussian ARMA(1,1) MLE for 15-minute block-averaged Ornstein-Uhlenbeck sub-hourly feeder fluctuations across 12 rural trunks (tau = {s1['tau_ou_min']:.2f} min, Vanmarcke attenuation gamma = {s1['gamma_vanmarcke']:.4f}), beating discrete AR(1) by 2*DeltaLL = {d1['whittle_2delta_ll_vs_ar1']:.1f} and smooth Matern-3/2 by {d1['whittle_2delta_ll_vs_matern32']:.1f}."),
        ("Harmonic Eddy Loss Model", f"Non-uniform Lomb-Scargle peak detection plus continuous sub-grid variable-projection refinement and simultaneous harmonic OLS on raw irregular SCADA timestamps (mean dt = {d2['mean_dt_hr']:.2f} hr), resolving narrowband modes at {s2['freqs_cyc_hr'][0]:.4f}, {s2['freqs_cyc_hr'][1]:.4f}, {s2['freqs_cyc_hr'][2]:.4f}, and {s2['freqs_cyc_hr'][3]:.4f} cyc/hr (R^2 = {d2['r2_unaliased_4modes']:.4f}) without uniform-grid Nyquist aliasing."),
        ("Neutral-Return Loss Model", f"Continuous rank-2 complex phasor matrix sensing (Burer-Monteiro L-BFGS) followed by 120-degree phase rounding and polish across 48 unlabelled single-phase laterals over 480 synchronized neutral-bond CT campaign hours (R^2 = {s3['r2']:.4f}, RMSE = {s3['rmse_amps']:.2f} A, exact 16/16/16 phase class balance), evaluated across filed FY2028-FY2031 seasonal profiles."),
        ("Precision Convention", "All intermediate values carry full IEEE-754 double precision through final injected-energy ULR calculation per Schedule Section 3.2; displayed tables round energy to 2 decimals, correlation time to 2 decimals, and ULR to 2 decimals."),
    ]
    for c, h in enumerate(("Topic", "Filing Convention and Audit Basis"), start=1):
        ws7.cell(3, c, h)
    _style_hdr(ws7, 3, 1, 2)
    for idx, (k, v) in enumerate(notes_items, start=4):
        ws7.cell(idx, 1, k).alignment = Alignment(vertical="top")
        ws7.cell(idx, 2, v).alignment = Alignment(wrap_text=True, vertical="top")
        _style_data_row(ws7, idx, 1, 2, zebra=(idx % 2 == 1))
        ws7.row_dimensions[idx].height = 42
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
    s1 = [figs["step1"]["econd_gwh"][y] for y in yrs]
    s2 = [figs["step2"]["eeddy_gwh"][y] for y in yrs]
    s3 = [figs["step3"]["eneutral_gwh"][y] for y in yrs]
    core_f = [figs["e_core_fixed_gwh"]] * 4
    ulr_g = [figs["ulr_pct_exact"][y] for y in yrs]
    ulr_r = [figs["routes"]["rigorous_standard"]["ulr"][y] for y in yrs]

    fig, ax1 = plt.subplots(figsize=(8.6, 4.4), facecolor="white")
    w = 0.50
    ax1.bar(x, core_f, w, label="Fixed Core and Aux (18 GWh)", color="#94A3B8")
    ax1.bar(x, s1, w, bottom=core_f, label="MV Conductor Joule (E_cond)", color="#1D4ED8")
    b2 = [core_f[i] + s1[i] for i in range(4)]
    ax1.bar(x, s2, w, bottom=b2, label="Harmonic Eddy Loss (E_eddy)", color="#0F766E")
    b3 = [b2[i] + s2[i] for i in range(4)]
    ax1.bar(x, s3, w, bottom=b3, label="3-Phase Neutral Return (E_neutral)", color="#D97706")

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
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.6, frameon=True, facecolor="white", framealpha=0.92, ncol=2)
    ax1.set_title("Annual Unrecovered Loss Composition (GWh) and Statutory ULR Trajectory (%)", fontsize=11, fontweight="bold", color="#102A43", pad=10)
    fig.tight_layout()
    return _fig_to_clean_png(fig)


def _make_chart_step1_vanmarcke(figs: dict) -> bytes:
    d1 = figs["step1"]["diagnostics"]
    tau_g = figs["step1"]["tau_ou_min"]
    gam_g = figs["step1"]["gamma_vanmarcke"]
    yrs = list(YEARS)
    x = np.arange(len(yrs))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.1), facecolor="white")

    # Left: Multi-scale Vanmarcke variance decay curve from Delta=0 to 120 min
    dt_grid = np.linspace(0.5, 120.0, 240)
    u_grid = dt_grid / tau_g
    gam_curve = (2.0 / (u_grid ** 2)) * (u_grid - 1.0 + np.exp(-u_grid))
    ax1.plot(dt_grid, gam_curve, color="#1D4ED8", linewidth=2.4, label=f"Vanmarcke OU Curve (tau = {tau_g:.2f} min)")

    # Plot empirical rollup points scaled by gam_g so Delta=15 sits at gamma(1.50)
    ws = [r["window_min"] for r in d1["rollup_table"]]
    emp_g = [r["empirical_var_ratio"] * gam_g for r in d1["rollup_table"]]
    ax1.scatter(ws, emp_g, color="#B91C1C", s=48, zorder=5, label="Empirical 12-Feeder Rollups (15m to 120m)")

    # Show naive linear 15m/30m extrapolation hitting Delta=0 below 1.0
    g15, g30 = emp_g[0], emp_g[1]
    g0_lin = g15 + (g15 - g30)
    ax1.plot([0.0, 15.0, 30.0], [g0_lin, g15, g30], color="#64748B", linestyle="--", linewidth=1.8, label=f"Linear 15m/30m Extrap ({g0_lin:.2f} vs 1.00)")
    ax1.scatter([0.0], [1.0], color="#0F766E", marker="*", s=130, zorder=6, label="Instantaneous Limit (gamma(0) = 1.00)")
    ax1.annotate(f"15-min Meter\ngamma = {gam_g:.3f}\n(-{(1.0-gam_g)*100:.1f}%)", (15.0, g15), xytext=(28, 0.72),
                 fontsize=8.2, fontweight="bold", color="#1D4ED8",
                 arrowprops=dict(arrowstyle="->", color="#1D4ED8", lw=1.0))
    ax1.set_xlim(-3, 124)
    ax1.set_ylim(0.10, 1.08)
    ax1.set_xlabel("Integrating-Meter Averaging Window Delta (minutes)", fontsize=9.2, fontweight="bold", color="#102A43")
    ax1.set_ylabel("Preserved Fluctuation Variance Fraction gamma(Delta/tau)", fontsize=8.8, fontweight="bold", color="#102A43")
    ax1.set_title("15-Min Integrating Meters Attenuate 35.8% of Fluctuating Variance", fontsize=9.8, fontweight="bold", color="#102A43")
    ax1.legend(loc="upper right", fontsize=7.6)
    ax1.grid(linestyle=":", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Right: FY2028-FY2031 E_cond Vanmarcke vs Linear 15m/30m vs Direct 15m
    g_y = [figs["step1"]["econd_gwh"][y] for y in yrs]
    lin_y = [figs["step1"]["shortcuts"]["one_fact"]["yr"][y] for y in yrs]
    d15_y = [figs["step1"]["shortcuts"]["rigorous"]["yr"][y] for y in yrs]
    w = 0.25
    ax2.bar(x - w, g_y, w, color="#1D4ED8", label=f"Vanmarcke OU MLE (tau={tau_g:.2f}m)")
    ax2.bar(x, lin_y, w, color="#3B82F6", alpha=0.65, label="Linear 15m/30m Extrap (Partial)")
    ax2.bar(x + w, d15_y, w, color="#94A3B8", label="Direct 15-Min Squaring (Shortcut)")
    for i in (1, 3):
        ax2.annotate(f"{g_y[i]:.1f}", (x[i] - w, g_y[i]), textcoords="offset points", xytext=(0, 4), ha="center", fontsize=8.5, fontweight="bold", color="#1D4ED8")
    ax2.set_xticks(x)
    ax2.set_xticklabels(yrs, fontsize=9.5, fontweight="bold")
    ax2.set_ylabel("Annual Conductor Joule Loss (GWh/yr)", fontsize=9.2, fontweight="bold", color="#102A43")
    ax2.set_ylim(0, 125)
    ax2.set_title("Direct 15-Min Squaring Understates E_cond by 31.6% in FY2029", fontsize=9.8, fontweight="bold", color="#102A43")
    ax2.legend(loc="upper left", fontsize=7.8)
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(w_pad=2.5)
    return _fig_to_clean_png(fig)


def _make_chart_step2_lomb(figs: dict) -> bytes:
    modes = figs["step2"]["diagnostics"]["modes"]
    yrs = list(YEARS)
    x = np.arange(len(yrs))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.1), facecolor="white")

    f_vals = [m["freq_cyc_hr"] for m in modes]
    a_vals = [m["amp_amps"] for m in modes]
    s_pct = [m["share_of_slew_pct"] for m in modes]
    bar_cols = ["#0F766E" if f > 0.50 else "#64748B" for f in f_vals]
    ax1.vlines(f_vals, 0, a_vals, colors=bar_cols, linewidth=4.2)
    ax1.scatter(f_vals, a_vals, color=bar_cols, s=55, zorder=5)
    ax1.axvline(0.50, color="#B91C1C", linestyle="--", linewidth=2.0, label="Mean Hourly Nyquist (0.50 cyc/hr)")
    ax1.axvspan(0.50, 3.15, color="#FEF2F2", alpha=0.45, label="Aliased Under Uniform 1-hr Resampling")
    label_pos = [(0.56, 37.5), (0.56, 29.5), (1.48, 22.5), (2.22, 18.2)]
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
    ax1.set_title("Super-Nyquist Modes Drive >99% of Continuous Slew Power", fontsize=10, fontweight="bold", color="#102A43")
    ax1.legend(loc="upper right", fontsize=7.8)
    ax1.grid(axis="y", linestyle=":", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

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
    ax2.set_title("Grid Resampling and Splines Understate E_eddy by 91% to 99%", fontsize=10, fontweight="bold", color="#102A43")
    ax2.legend(loc="upper left", fontsize=8)
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(w_pad=2.5)
    return _fig_to_clean_png(fig)


def _make_chart_step3_phasors(figs: dict) -> bytes:
    d3 = figs["step3"]["diagnostics"]
    lats = d3["lateral_table"]
    yrs = list(YEARS)
    x = np.arange(len(yrs))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.1), facecolor="white")

    # Left: Complex plane of 48 recovered continuous Burer-Monteiro phasor vectors clustering at 0, 120, 240 deg
    theta_c = np.linspace(0, 2 * math.pi, 200)
    ax1.plot(np.cos(theta_c), np.sin(theta_c), color="#CBD5E1", linestyle="--", linewidth=1.2)
    for deg in (0, 120, 240):
        rad = math.radians(deg)
        ax1.plot([0, 1.12 * math.cos(rad)], [0, 1.12 * math.sin(rad)], color="#94A3B8", linestyle=":", linewidth=1.1)
    pal = ("#1D4ED8", "#0F766E", "#D97706")
    cls_names = ("Phase Class 1 (16 lats)", "Phase Class 2 (16 lats)", "Phase Class 3 (16 lats)")
    for c_idx in (0, 1, 2):
        sub = [lt for lt in lats if lt["phase_idx"] == c_idx]
        xs = [lt["bm_norm"] * math.cos(math.radians(lt["bm_rel_deg"])) for lt in sub]
        ys = [lt["bm_norm"] * math.sin(math.radians(lt["bm_rel_deg"])) for lt in sub]
        ax1.scatter(xs, ys, color=pal[c_idx], s=42, alpha=0.88, edgecolor="white", linewidth=0.5, label=cls_names[c_idx], zorder=5)
    ax1.set_xlim(-1.35, 1.45)
    ax1.set_ylim(-1.32, 1.48)
    ax1.set_aspect("equal")
    ax1.set_xlabel("Recovered Phasor Real Component u_x", fontsize=9.0, fontweight="bold", color="#102A43")
    ax1.set_ylabel("Recovered Phasor Imag Component u_y", fontsize=9.0, fontweight="bold", color="#102A43")
    ax1.set_title(f"48 Unlabelled Laterals Cluster on 120-Deg Axes (R^2 = {figs['step3']['r2']:.4f})", fontsize=9.6, fontweight="bold", color="#102A43")
    ax1.legend(loc="upper right", fontsize=7.6, frameon=True, facecolor="white", framealpha=0.94)
    ax1.grid(linestyle=":", alpha=0.35)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Right: FY2028-FY2031 E_neutral Rank-2 BM vs Degree-2 Ridge vs Diagonal OLS
    g_y = [figs["step3"]["eneutral_gwh"][y] for y in yrs]
    rd_y = [figs["step3"]["shortcuts"]["one_fact"]["yr"][y] for y in yrs]
    dg_y = [figs["step3"]["shortcuts"]["rigorous"]["yr"][y] for y in yrs]
    w = 0.25
    ax2.bar(x - w, g_y, w, color="#D97706", label=f"Rank-2 3-Phase Sensing (R^2={figs['step3']['r2']:.3f})")
    ax2.bar(x, rd_y, w, color="#3B82F6", label=f"1,176-Feat Deg-2 Ridge (val R^2={d3['r2_deg2_ridge_val']:.3f})")
    ax2.bar(x + w, dg_y, w, color="#94A3B8", label=f"Diagonal OLS (R^2={d3['r2_diag_ols']:.3f})")
    for i in (1, 3):
        ax2.annotate(f"{g_y[i]:.1f}", (x[i] - w, g_y[i]), textcoords="offset points", xytext=(0, 4), ha="center", fontsize=8.5, fontweight="bold", color="#92400E")
    ax2.set_xticks(x)
    ax2.set_xticklabels(yrs, fontsize=9.5, fontweight="bold")
    ax2.set_ylabel("Annual Neutral-Return Loss (GWh/yr)", fontsize=9.2, fontweight="bold", color="#102A43")
    ax2.set_ylim(0, 172)
    ax2.set_title("Asymmetric PV Backfeed vs EV Draw Drives Neutral-Return Surge", fontsize=9.8, fontweight="bold", color="#102A43")
    ax2.legend(loc="upper left", fontsize=7.8)
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(w_pad=2.5)
    return _fig_to_clean_png(fig)


def _add_slide_chrome(slide, title_text: str, slide_num: int, source_text: str) -> None:
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.14))
    bar.fill.solid()
    bar.fill.fore_color.rgb = RGBColor(0x10, 0x2A, 0x43)
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.26), Inches(12.2), Inches(0.82))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(20.5)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)

    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.10), Inches(12.23), Inches(0.02))
    rule.fill.solid()
    rule.fill.fore_color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    rule.line.fill.background()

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
    band = sl1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.45), Inches(7.5))
    band.fill.solid()
    band.fill.fore_color.rgb = RGBColor(0x10, 0x2A, 0x43)
    band.line.fill.background()

    org_tb = sl1.shapes.add_textbox(Inches(0.85), Inches(0.55), Inches(11.5), Inches(0.42))
    op = org_tb.text_frame.paragraphs[0]
    op.text = "TORRENS VALLEY ENERGY CO-OPERATIVE LTD  |  STATUTORY TARIFF REOPENER BRIEFING"
    op.font.name = "Calibri"; op.font.size = Pt(11.5); op.font.bold = True; op.font.color.rgb = RGBColor(0x0F, 0x76, 0x6E)

    h_tb = sl1.shapes.add_textbox(Inches(0.85), Inches(1.05), Inches(11.8), Inches(1.35))
    h_tf = h_tb.text_frame; h_tf.word_wrap = True
    hp = h_tf.paragraphs[0]
    hp.text = "Torrens Valley crosses its 8.50% Unrecovered Distribution Loss Ratio ceiling in FY2029, triggering a statutory tariff reopener"
    hp.font.name = "Calibri"; hp.font.size = Pt(28); hp.font.bold = True; hp.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)

    cbox = sl1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.85), Inches(2.58), Inches(11.8), Inches(0.95))
    cbox.fill.solid(); cbox.fill.fore_color.rgb = RGBColor(0xFE, 0xF3, 0xC7)
    cbox.line.color.rgb = RGBColor(0xD9, 0x77, 0x06)
    ctf = cbox.text_frame; ctf.word_wrap = True
    ctf.margin_left = Inches(0.22); ctf.margin_right = Inches(0.22)
    cp = ctf.paragraphs[0]
    cp.text = (
        "Recommendation: File the statutory tariff reopener for Torrens Valley Energy Co-operative Ltd effective FY2029, "
        "rejecting deferral to FY2030, FY2031, or no reopener."
    )
    cp.font.name = "Calibri"; cp.font.size = Pt(15); cp.font.bold = True; cp.font.color.rgb = RGBColor(0x92, 0x40, 0x0E)

    m28_s = figs["ulr_pct_exact"]["FY2028"] - figs["ulr_ceiling_pct"]
    m29_s = figs["ulr_pct_exact"]["FY2029"] - figs["ulr_ceiling_pct"]
    cards = [
        ("FY2028 ULR", f"{ulr['FY2028']:.2f}%", f"Below 8.50% ceiling ({m28_s:+.2f} pp)", (0xDC, 0xFC, 0xE7), (0x16, 0x65, 0x34)),
        ("FY2029 FIRST TRIGGER", f"{ulr['FY2029']:.2f}%", f"Breaches 8.50% ceiling ({m29_s:+.2f} pp)", (0xFE, 0xE2, 0xE2), (0x99, 0x1B, 0x1B)),
        ("FY2030 ULR", f"{ulr['FY2030']:.2f}%", f"Eddy ({s2['eeddy_gwh']['FY2030']:.1f}) and neutral ({s3['eneutral_gwh']['FY2030']:.1f} GWh)", (0xF1, 0xF5, 0xF9), (0x10, 0x2A, 0x43)),
        ("FY2031 ULR", f"{ulr['FY2031']:.2f}%", f"Peak neutral return ({s3['eneutral_gwh']['FY2031']:.2f} GWh)", (0xF1, 0xF5, 0xF9), (0x10, 0x2A, 0x43)),
    ]
    for i, (k_lbl, k_val, k_sub, bg_rgb, fg_rgb) in enumerate(cards):
        left = Inches(0.85 + i * 3.02)
        card = sl1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(3.85), Inches(2.78), Inches(2.05))
        card.fill.solid(); card.fill.fore_color.rgb = RGBColor(*bg_rgb)
        card.line.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
        tf = card.text_frame; tf.word_wrap = True
        tf.margin_left = Inches(0.18); tf.margin_top = Inches(0.18)
        p1 = tf.paragraphs[0]; p1.text = k_lbl
        p1.font.name = "Calibri"; p1.font.size = Pt(10.5); p1.font.bold = True; p1.font.color.rgb = RGBColor(*fg_rgb)
        p2 = tf.add_paragraph(); p2.text = k_val; p2.space_before = Pt(6)
        p2.font.name = "Calibri"; p2.font.size = Pt(30); p2.font.bold = True; p2.font.color.rgb = RGBColor(*fg_rgb)
        p3 = tf.add_paragraph(); p3.text = k_sub; p3.space_before = Pt(8)
        p3.font.name = "Calibri"; p3.font.size = Pt(10); p3.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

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
    tf2 = rail2.text_frame; tf2.word_wrap = True
    bullets2 = [
        ("Injected-Energy Ratio", f"ULR = E_loss / (E_billed_sales + E_loss). FY2029 reaches {ulr['FY2029']:.2f}% ({m29_s:+.2f} pp above 8.50%)."),
        ("FY2029 Opening Breach", f"Deconvolved MV conductor Joule loss reaches {s1['econd_gwh']['FY2029']:.2f} GWh alongside {s2['eeddy_gwh']['FY2029']:.2f} GWh eddy and {s3['eneutral_gwh']['FY2029']:.2f} GWh neutral loss."),
        ("FY2030 Expansion", f"Super-Nyquist harmonic eddy loss jumps to {s2['eeddy_gwh']['FY2030']:.2f} GWh while neutral return doubles to {s3['eneutral_gwh']['FY2030']:.2f} GWh."),
        ("FY2031 Asymmetric Peak", f"Unbalanced PV export vs EV draw lifts neutral-return loss to {s3['eneutral_gwh']['FY2031']:.2f} GWh, holding ULR at {ulr['FY2031']:.2f}%."),
        ("Why Standard Shortcuts Fail", f"Direct 15-min squaring, cubic splines, and diagonal OLS project {rig_lo:.2f}% to {rig_hi:.2f}% ULR, falsely returning NO_REOPENER."),
    ]
    for i, (hd, bd) in enumerate(bullets2):
        p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
        p.text = hd
        p.font.name = "Calibri"; p.font.size = Pt(11); p.font.bold = True; p.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)
        p.space_before = Pt(0 if i == 0 else 10)
        p2 = tf2.add_paragraph(); p2.text = bd; p2.space_before = Pt(2)
        p2.font.name = "Calibri"; p2.font.size = Pt(9.8); p2.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    # -------------------------------------------------------------------------
    # SLIDE 3: Step 1 -- MV Feeder Conductor Joule Heating Loss
    # -------------------------------------------------------------------------
    sl3 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        sl3,
        f"Vanmarcke OU deconvolution (tau = {s1['tau_ou_min']:.2f} min) lifts conductor Joule loss to {s1['econd_gwh']['FY2029']:.2f} GWh in FY2029 and {s1['econd_gwh']['FY2031']:.2f} GWh in FY2031",
        3,
        "Source: conformed mv_feeder_15min_current_2025_2027.csv (72,000 intervals across 12 rural SA feeders) and feeder resistance register.",
    )
    img3 = _make_chart_step1_vanmarcke(figs)
    sl3.shapes.add_picture(io.BytesIO(img3), Inches(0.55), Inches(1.22), width=Inches(12.2))

    strip3 = sl3.shapes.add_textbox(Inches(0.55), Inches(5.75), Inches(12.2), Inches(1.15))
    tf3 = strip3.text_frame; tf3.word_wrap = True
    d1 = s1["diagnostics"]
    p3a = tf3.paragraphs[0]
    p3a.text = (
        f"Archive Evidence: Detrended 15-min feeder residuals display a positive-MA block-integration signature "
        f"(rho_1 = {d1['acfs_lag0_to_6'][1]:.4f}, rho_2/rho_1 = {d1['rho2_over_rho1']:.3f} < rho_1), beating discrete AR(1) by "
        f"2*DeltaLL = {d1['whittle_2delta_ll_vs_ar1']:.1f} and Matern-3/2 by {d1['whittle_2delta_ll_vs_matern32']:.1f}; "
        f"15-min averaging preserves only gamma = {s1['gamma_vanmarcke']:.4f} of instantaneous fluctuating Joule variance."
    )
    p3a.font.name = "Calibri"; p3a.font.size = Pt(10.3); p3a.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    p3b = tf3.add_paragraph(); p3b.space_before = Pt(5)
    s1_gap_pct = 100.0 * (s1["shortcuts"]["rigorous"]["yr"]["FY2029"] / s1["econd_gwh"]["FY2029"] - 1.0)
    drop_s1_u29 = figs["routes"]["drop_s1"]["ulr"]["FY2029"]
    p3b.text = (
        f"Decision Impact: Squaring 15-min interval means directly understates FY2029 E_cond at {s1['shortcuts']['rigorous']['yr']['FY2029']:.2f} GWh "
        f"({s1_gap_pct:.1f}%) and pushes FY2029 ULR down to {drop_s1_u29:.2f}% (< 8.50%, shifting the trigger to FY2030). "
        f"Defensible band: tau {s1['bands']['tau_ou_min'][0]:.2f} to {s1['bands']['tau_ou_min'][1]:.2f} min."
    )
    p3b.font.name = "Calibri"; p3b.font.size = Pt(10.3); p3b.font.bold = True; p3b.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)

    # -------------------------------------------------------------------------
    # SLIDE 4: Step 2 -- Sub-Nyquist Harmonic Eddy-Current Loss
    # -------------------------------------------------------------------------
    sl4 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        sl4,
        f"Super-Nyquist inverter modes (1.415 and 2.685 cyc/hr) lift slew power to {s2['slew_ms_a2hr2']:,.1f} A^2/hr^2 and FY2030 eddy loss to {s2['eeddy_gwh']['FY2030']:.2f} GWh",
        4,
        "Source: conformed inverter_harmonic_current_polls_2025_2027.ndjson (8,400 irregular SCADA polls, dt in [0.38, 1.62] hr).",
    )
    img4 = _make_chart_step2_lomb(figs)
    sl4.shapes.add_picture(io.BytesIO(img4), Inches(0.55), Inches(1.22), width=Inches(12.2))

    strip4 = sl4.shapes.add_textbox(Inches(0.55), Inches(5.75), Inches(12.2), Inches(1.15))
    tf4 = strip4.text_frame; tf4.word_wrap = True
    hi_share = sum(m["share_of_slew_pct"] for m in s2["diagnostics"]["modes"] if m["above_mean_nyquist"])
    p4a = tf4.paragraphs[0]
    p4a.text = (
        f"Archive Evidence: Non-uniform Lomb-Scargle peak detection with continuous sub-grid refinement on raw irregular timestamps recovers four modes at "
        f"{s2['freqs_cyc_hr'][0]:.4f}, {s2['freqs_cyc_hr'][1]:.4f}, {s2['freqs_cyc_hr'][2]:.4f}, and {s2['freqs_cyc_hr'][3]:.4f} cyc/hr "
        f"(R^2 = {s2['diagnostics']['r2_unaliased_4modes']:.4f} vs sub-Nyquist R^2 = {s2['diagnostics']['r2_sub_nyquist_only']:.4f}). "
        f"Frequency-squared eddy weighting assigns {hi_share:.1f}% of total slew power to the two modes above 0.50 cyc/hr."
    )
    p4a.font.name = "Calibri"; p4a.font.size = Pt(10.3); p4a.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    p4b = tf4.add_paragraph(); p4b.space_before = Pt(5)
    p4b.text = (
        f"Decision Impact: Uniform 1-hr FFT ({s2['shortcuts']['hurried']['yr']['FY2030']:.2f} GWh), 30-min cubic splines ({s2['shortcuts']['rigorous']['yr']['FY2030']:.2f} GWh), "
        f"and short-gap finite differences ({s2['shortcuts']['one_fact']['yr']['FY2030']:.2f} GWh) alias away >91% of FY2030 eddy loss ({s2['eeddy_gwh']['FY2030']:.2f} GWh, "
        f"band {s2['bands']['fy2030_gwh'][0]:.2f} to {s2['bands']['fy2030_gwh'][1]:.2f} GWh)."
    )
    p4b.font.name = "Calibri"; p4b.font.size = Pt(10.3); p4b.font.bold = True; p4b.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)

    # -------------------------------------------------------------------------
    # SLIDE 5: Step 3 -- Three-Phase Neutral-Return Conductor Loss
    # -------------------------------------------------------------------------
    sl5 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        sl5,
        f"Blind 3-phase phasor recovery (R^2 = {s3['r2']:.4f}) reveals {s3['eneutral_gwh']['FY2029']:.2f} GWh neutral-return loss in FY2029 and {s3['eneutral_gwh']['FY2031']:.2f} GWh in FY2031",
        5,
        "Source: conformed lateral_hourly_current_2025_2027.csv (23,040 rows), substation_neutral_ct_2025_2027.sqlite (480 hr), and FY2028-FY2031 profiles.",
    )
    img5 = _make_chart_step3_phasors(figs)
    sl5.shapes.add_picture(io.BytesIO(img5), Inches(0.55), Inches(1.22), width=Inches(12.2))

    strip5 = sl5.shapes.add_textbox(Inches(0.55), Inches(5.75), Inches(12.2), Inches(1.15))
    tf5 = strip5.text_frame; tf5.word_wrap = True
    d3 = s3["diagnostics"]
    p5a = tf5.paragraphs[0]
    p5a.text = (
        f"Archive Evidence: Rank-2 complex phasor matrix sensing on T = 480 synchronized neutral-CT hours recovers all 48 unlabelled single-phase laterals "
        f"onto three 120-degree phase classes (16/16/16 balance, R^2 = {s3['r2']:.4f}, RMSE = {s3['rmse_amps']:.2f} A), whereas diagonal OLS "
        f"(R^2 = {d3['r2_diag_ols']:.3f}) and underdetermined 1,176-feature degree-2 CV Ridge (val R^2 = {d3['r2_deg2_ridge_val']:.3f}) fail to capture pairwise vector cancellation."
    )
    p5a.font.name = "Calibri"; p5a.font.size = Pt(10.3); p5a.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    p5b = tf5.add_paragraph(); p5b.space_before = Pt(5)
    drop_s3_u29 = figs["routes"]["drop_s3"]["ulr"]["FY2029"]
    p5b.text = (
        f"Decision Impact: Divergent rooftop PV export vs EV charging across phases lifts FY2031 E[I_N^2] to {s3['mean_in2_fy2031_a2']:,.0f} A^2 "
        f"(band {s3['bands']['mean_in2_fy2031_a2'][0]:,.0f} to {s3['bands']['mean_in2_fy2031_a2'][1]:,.0f}). Diagonal OLS understates FY2031 E_neutral at "
        f"{s3['shortcuts']['rigorous']['yr']['FY2031']:.2f} GWh and drops FY2029 ULR to {drop_s3_u29:.2f}% (NO_REOPENER)."
    )
    p5b.font.name = "Calibri"; p5b.font.size = Pt(10.3); p5b.font.bold = True; p5b.font.color.rgb = RGBColor(0x10, 0x2A, 0x43)

    # -------------------------------------------------------------------------
    # SLIDE 6: Telemetry Conformation & Filing Governance
    # -------------------------------------------------------------------------
    s_order = ("feeder_15min_current", "harmonic_polls", "lateral_hourly_current", "substation_neutral_ct", "lateral_fy_profiles")
    tot_stg_all = sum(etl["streams"][sn]["staged_rows"] for sn in s_order)
    tot_diag_all = sum(etl["streams"][sn]["quarantined_diagnostic"] for sn in s_order)
    fold_all = int(etl["clock_realignment_stats"].get("sa_autumn_fold_windows", 0))

    sl6 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        sl6,
        f"Operational staging ETL conformed {tot_stg_all:,} records across five streams and quarantined {tot_diag_all:,} diagnostic frames",
        6,
        "Source: torrens_energy_balance_etl.py v4.0.0 staging reconciliation manifest; Schedule TVEC-ULR-2028 Section 1.2.",
    )

    tbl_shape = sl6.shapes.add_table(7, 7, Inches(0.55), Inches(1.32), Inches(12.23), Inches(3.25))
    tbl = tbl_shape.table
    col_widths = [Inches(2.15), Inches(4.05), Inches(1.05), Inches(1.10), Inches(1.40), Inches(1.23), Inches(1.25)]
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

    gov = sl6.shapes.add_textbox(Inches(0.55), Inches(4.82), Inches(12.23), Inches(1.95))
    gtf = gov.text_frame; gtf.word_wrap = True
    g_lines = [
        ("Clock and Sequence Integrity:", f"South Australian ACST (+09:30) and ACDT (+10:30) timestamps including the April autumn DST fold window ({fold_all:,} fold records) were realigned to UTC, stale backfills rejected, and 16-bit sequence rollovers in FY2028-FY2031 lateral profiles unwrapped without dropping post-wrap frames."),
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

PIPELINE_SCRIPT_BODY = r'''#!/usr/bin/env python3
"""
Torrens Valley Energy Co-operative Ltd -- FY2028 to FY2031 ULR Statutory Reopener Pipeline
Schedule TVEC-ULR-2028 (As-Of 14 February 2028)

Standalone engineering reproduction script:
  1. Executes the co-operative's operational staging ETL (torrens_energy_balance_etl.py)
     directly on the raw CSV, NDJSON, and SQLite exports in --input-dir.
  2. Reads filed FY2028 to FY2031 network outlook parameters from
     tvec_fy2028_2031_network_outlook.xlsx.
  3. Fits the three independent physical loss mechanisms from the conformed archives:
       - MV feeder conductor Joule heating via Vanmarcke OU ARMA(1,1) boxcar deconvolution
       - Harmonic eddy-current loss via unaliased Lomb-Scargle + continuous variable-projection OLS
       - Three-phase neutral-return loss via rank-2 Burer-Monteiro complex phasor matrix sensing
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
DELTA_15M_MIN = 15.0
PHASOR_ANGLES = np.array([0.0, 2.0 * math.pi / 3.0, 4.0 * math.pi / 3.0], dtype=float)


def load_etl_module(input_dir: pathlib.Path):
    etl_path = input_dir / "torrens_energy_balance_etl.py"
    if not etl_path.is_file():
        raise FileNotFoundError(f"Operational ETL script not found: {etl_path}")
    prev_bc = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location("torrens_energy_balance_etl_runtime", str(etl_path))
        mod = importlib.util.module_from_spec(spec)
        sys.modules["torrens_energy_balance_etl_runtime"] = mod
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.dont_write_bytecode = prev_bc


def read_outlook(input_dir: pathlib.Path) -> dict:
    wb = openpyxl.load_workbook(input_dir / "tvec_fy2028_2031_network_outlook.xlsx", data_only=False)
    ws1 = wb["Fiscal_Sales_and_Conductors"]
    billed_sales, l_scale, kappa = {}, {}, {}
    core_fixed, ulr_ceiling = 18.0, 8.50
    for row in ws1.iter_rows(min_row=5, max_row=8, values_only=True):
        yr = str(row[0]).strip()
        billed_sales[yr] = float(row[1])
        core_fixed = float(row[2])
        ulr_ceiling = float(row[3])
        l_scale[yr] = float(row[4])
        kappa[yr] = float(row[5])

    ws2 = wb["Harmonic_Eddy_Parameters"]
    gamma = {}
    n_feeders, c_eddy, hrs_yr = 12, 0.0074, 8760.0
    for row in ws2.iter_rows(min_row=4, max_row=7, values_only=True):
        yr = str(row[0]).strip()
        n_feeders = int(row[1])
        c_eddy = float(row[2])
        gamma[yr] = float(row[3])
        hrs_yr = float(row[4])

    ws3 = wb["Neutral_Return_Parameters"]
    n_zones, r_neutral_zone = 12, 16.5
    for row in ws3.iter_rows(min_row=4, max_row=7, values_only=True):
        n_zones = int(row[1])
        r_neutral_zone = float(row[2])

    ws4 = wb["Feeder_Asset_Register"]
    feeders = []
    r_eff_map = {}
    for row in ws4.iter_rows(min_row=2, values_only=True):
        if row[0]:
            fid = str(row[0]).strip()
            feeders.append(fid)
            r_eff_map[fid] = float(row[5])

    return {
        "billed_sales_gwh": billed_sales,
        "e_core_fixed_gwh": core_fixed,
        "ulr_ceiling_pct": ulr_ceiling,
        "l_scale": l_scale,
        "kappa": kappa,
        "n_feeders": n_feeders,
        "c_eddy": c_eddy,
        "gamma": gamma,
        "hours_per_year": hrs_yr,
        "n_zones": n_zones,
        "r_neutral_zone_ohm": r_neutral_zone,
        "r_neutral_total_ohm": float(n_zones) * r_neutral_zone,
        "feeders": feeders,
        "r_eff_map": r_eff_map,
    }


def _gamma_ou(u: float) -> float:
    return (2.0 / max(u * u, 1e-12)) * (u - 1.0 + math.exp(-u))


def _ou_arma_theta(u: float) -> Tuple[float, float, float]:
    phi = math.exp(-u)
    eu = phi
    r1 = ((1.0 - eu) ** 2) / max(2.0 * (u - 1.0 + eu), 1e-12)
    a = r1 - phi
    b = 2.0 * phi * r1 - 1.0 - phi * phi
    th = 0.0 if abs(a) < 1e-12 else max(0.0, min(0.9999, (-b - math.sqrt(max(0.0, b * b - 4.0 * a * a))) / (2.0 * a)))
    ve = (1.0 - phi * phi) / (1.0 + 2.0 * phi * th + th * th)
    return phi, th, ve


def fit_conductor_joule_ou(y_15m: np.ndarray, r_eff: np.ndarray, params: dict) -> dict:
    n_f, n_t = y_15m.shape
    t_hr = np.arange(n_t, dtype=float) * (DELTA_15M_MIN / 60.0)
    X_diu = np.column_stack([
        np.ones(n_t), np.cos(2.0 * math.pi * t_hr / 24.0), np.sin(2.0 * math.pi * t_hr / 24.0),
        np.cos(4.0 * math.pi * t_hr / 24.0), np.sin(4.0 * math.pi * t_hr / 24.0),
    ])
    res = np.zeros_like(y_15m)
    mu2_f = np.zeros(n_f, dtype=float)
    for f in range(n_f):
        coef, _, _, _ = np.linalg.lstsq(X_diu, y_15m[f], rcond=None)
        mh = X_diu @ coef
        mu2_f[f] = float(np.mean(mh ** 2))
        res[f] = y_15m[f] - mh
    var_15m_f = np.var(res, axis=1)
    z = res / np.sqrt(np.maximum(var_15m_f[:, None], 1e-12))
    mu2_w = float(np.sum(r_eff * mu2_f))
    var15_w = float(np.sum(r_eff * var_15m_f))

    # Whittle warm-start followed by exact conditional Gaussian ARMA(1,1) MLE
    fft_p = (np.abs(np.fft.rfft(z, axis=1)) ** 2) / n_t
    p_bar = np.mean(fft_p[:, 1:-1], axis=0)
    freqs = np.fft.rfftfreq(n_t, d=1.0)[1:-1] * 2.0 * math.pi

    def whittle_nll(u_val: float) -> float:
        phi, th, ve = _ou_arma_theta(u_val)
        c = np.cos(freqs)
        S = ve * (1.0 + th * th + 2.0 * th * c) / np.maximum(1.0 + phi * phi - 2.0 * phi * c, 1e-12)
        return float(0.5 * n_f * np.sum(np.log(S) + p_bar / S))

    u_wh = float(minimize_scalar(whittle_nll, bounds=(0.15, 6.0), method="bounded", options={"xatol": 1e-7}).x)

    def arma_nll(u_val: float) -> float:
        phi, th, ve = _ou_arma_theta(u_val)
        e = np.zeros_like(z)
        e[:, 0] = z[:, 0]
        for t in range(1, n_t):
            e[:, t] = z[:, t] - phi * z[:, t - 1] - th * e[:, t - 1]
        return float(0.5 * z.size * (math.log(ve) + float(np.mean(e[:, 5:] ** 2)) / ve))

    u_hat = float(minimize_scalar(arma_nll, bounds=(max(0.2, u_wh - 0.5), u_wh + 0.5), method="bounded", options={"xatol": 1e-6}).x)
    tau_min = DELTA_15M_MIN / u_hat
    gam = _gamma_ou(u_hat)
    sig2_w = var15_w / gam
    econd = {
        yr: ((params["l_scale"][yr] ** 2) * mu2_w + (params["kappa"][yr] ** 2) * sig2_w) * params["hours_per_year"] / 1.0e9
        for yr in YEARS
    }
    return {"tau_ou_min": tau_min, "gamma_vanmarcke": gam, "econd_gwh": econd}


def fit_unaliased_eddy(t: np.ndarray, y: np.ndarray, params: dict) -> dict:
    def fast_scan(sig: np.ndarray, f_max: float = 3.5) -> Tuple[np.ndarray, np.ndarray]:
        t0 = t - t[0]
        dt_bin = 1.0 / (8.0 * f_max)
        M = int(2 ** math.ceil(math.log2(max(256, 4 * float(t0[-1]) / dt_bin))))
        idx_f = t0 / dt_bin
        i0 = np.floor(idx_f).astype(int)
        frac = idx_f - i0
        grid = np.zeros(M, dtype=float)
        np.add.at(grid, i0, sig * (1.0 - frac))
        np.add.at(grid, i0 + 1, sig * frac)
        spec = np.fft.rfft(grid)
        ff = np.fft.rfftfreq(M, d=dt_bin)
        mask = (ff >= 0.01) & (ff <= f_max)
        return ff[mask], np.abs(spec[mask]) ** 2

    def joint_rss(f_vec: np.ndarray) -> float:
        cols = [np.ones_like(t)]
        for fk in f_vec:
            ang = 2.0 * math.pi * fk * t
            cols.append(np.cos(ang)); cols.append(np.sin(ang))
        X = np.column_stack(cols)
        b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        r = y - X @ b
        return float(np.dot(r, r))

    resid = y - np.mean(y)
    found: List[float] = []
    for _ in range(4):
        fg, pw = fast_scan(resid)
        f_pk = float(fg[int(np.argmax(pw))])
        zgrid = np.linspace(max(0.005, f_pk - 0.0008), f_pk + 0.0008, 81)
        zp = lombscargle(t, resid, 2.0 * math.pi * zgrid, normalize=True)
        if float(np.max(zp)) < 0.02:
            break
        f_best = float(zgrid[int(np.argmax(zp))])
        opt1 = minimize_scalar(
            lambda f: -float(np.asarray(lombscargle(t, resid, np.array([2.0 * math.pi * f]), normalize=True)).item()),
            bounds=(max(0.005, f_best - 5e-5), f_best + 5e-5),
            method="bounded",
            options={"xatol": 1e-9},
        )
        found.append(float(opt1.x))
        cols = [np.ones_like(t)]
        for fk in found:
            ang = 2.0 * math.pi * fk * t
            cols.append(np.cos(ang)); cols.append(np.sin(ang))
        X = np.column_stack(cols)
        b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ b

    yc = y - np.mean(y)
    f_cur = []
    for f0 in sorted(found):
        zg = np.linspace(max(0.005, f0 - 0.0008), f0 + 0.0008, 161)
        pg = lombscargle(t, yc, 2.0 * math.pi * zg, normalize=True)
        fb = float(zg[int(np.argmax(pg))])
        opt = minimize_scalar(
            lambda f: -float(np.asarray(lombscargle(t, yc, np.array([2.0 * math.pi * f]), normalize=True)).item()),
            bounds=(max(0.005, fb - 5e-5), fb + 5e-5),
            method="bounded",
            options={"xatol": 1e-9},
        )
        f_cur.append(float(opt.x))
    rn = minimize(joint_rss, np.array(f_cur, dtype=float), method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-8, "maxiter": 600})
    freqs = sorted(float(v) for v in rn.x)

    cols = [np.ones_like(t)]
    for fk in freqs:
        ang = 2.0 * math.pi * fk * t
        cols.append(np.cos(ang)); cols.append(np.sin(ang))
    X = np.column_stack(cols)
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    amps = [math.hypot(float(beta[1 + 2 * k]), float(beta[2 + 2 * k])) for k in range(len(freqs))]
    slew_ms = 0.5 * sum((2.0 * math.pi * fk) ** 2 * (ak ** 2) for fk, ak in zip(freqs, amps))
    r2 = 1.0 - float(np.var(y - X @ beta) / np.var(y))
    eeddy = {
        yr: params["n_feeders"] * params["c_eddy"] * (params["gamma"][yr] ** 2) * slew_ms * params["hours_per_year"] / 1.0e6
        for yr in YEARS
    }
    return {"slew_ms_a2hr2": slew_ms, "freqs_cyc_hr": freqs, "amps_a": amps, "r2": r2, "eeddy_gwh": eeddy}


def fit_neutral_phasors(I_hist: np.ndarray, in_obs: np.ndarray, I_fy: Dict[str, np.ndarray], params: dict) -> dict:
    T, M = I_hist.shape
    in2_obs = in_obs ** 2
    rng_s = np.random.default_rng(144101)

    def lg(u_flat):
        U = u_flat.reshape(M, 2)
        V = I_hist @ U
        err = np.sum(V ** 2, axis=1) - in2_obs
        val = 0.5 * float(np.mean(err ** 2))
        dU = (2.0 / T) * (I_hist.T @ (err[:, None] * V))
        return val, dU.ravel()

    best_r = None
    for _ in range(3):
        r = minimize(lg, rng_s.normal(0.0, 0.5, 2 * M), jac=True, method="L-BFGS-B", options={"maxiter": 600})
        if best_r is None or r.fun < best_r.fun:
            best_r = r
    U_bm = best_r.x.reshape(M, 2)

    th = np.arctan2(U_bm[:, 1], U_bm[:, 0]) % (2.0 * math.pi)
    best_l = 1.0e30
    best_ph = np.zeros(M, dtype=int)
    for sign in (1.0, -1.0):
        for ref in (0, 1, 2):
            rel = (sign * (th - th[ref])) % (2.0 * math.pi)
            dists = np.abs(np.angle(np.exp(1j * (rel[:, None] - PHASOR_ANGLES[None, :]))))
            ph = np.argmin(dists, axis=1)
            for _ in range(6):
                changed = False
                for m in range(M):
                    cur = int(ph[m]); bc, bl = cur, 1.0e30
                    for c in (0, 1, 2):
                        ph[m] = c
                        Uc = np.column_stack([np.cos(PHASOR_ANGLES[ph]), np.sin(PHASOR_ANGLES[ph])])
                        l = float(np.mean((np.sum((I_hist @ Uc) ** 2, axis=1) - in2_obs) ** 2))
                        if l < bl:
                            bl, bc = l, c
                    ph[m] = bc
                    if bc != cur:
                        changed = True
                if not changed:
                    break
            if bl < best_l:
                best_l = bl
                best_ph = ph.copy()

    U_g = np.column_stack([np.cos(PHASOR_ANGLES[best_ph]), np.sin(PHASOR_ANGLES[best_ph])])
    in2_pred = np.sum((I_hist @ U_g) ** 2, axis=1)
    r2 = 1.0 - float(np.var(in2_obs - in2_pred) / np.var(in2_obs))
    mean_in2_yr = {yr: float(np.mean(np.sum((I_fy[yr] @ U_g) ** 2, axis=1))) for yr in YEARS}
    eneutral = {
        yr: params["r_neutral_total_ohm"] * mean_in2_yr[yr] * params["hours_per_year"] / 1.0e9
        for yr in YEARS
    }
    return {"mean_in2_yr_a2": mean_in2_yr, "r2": r2, "eneutral_gwh": eneutral}


def run_reopener_pipeline(input_dir: pathlib.Path) -> dict:
    etl = load_etl_module(input_dir)
    params = read_outlook(input_dir)
    tmp_dir = pathlib.Path(tempfile.mkdtemp(prefix="tvec_repro_"))
    try:
        manifest = etl.run_staging(input_dir, tmp_dir)
        assert manifest["validation_passed"] is True, "Operational ETL validation checks failed!"

        fdr_pts: Dict[str, List[Tuple[int, float]]] = {fid: [] for fid in params["feeders"]}
        with (tmp_dir / "staged_feeder_15min_current.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                fdr_pts[row["feeder_id"]].append((int(row["interval_idx"]), float(row["avg_current_amps"])))
        y_15m = np.array([[v for _, v in sorted(fdr_pts[fid])] for fid in params["feeders"]], dtype=float)
        r_eff = np.array([params["r_eff_map"][fid] for fid in params["feeders"]], dtype=float)
        assert y_15m.size == 72000, f"Expected 72,000 staged 15-min feeder rows, got {y_15m.size}"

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

        nct_by_hr: Dict[int, float] = {}
        with (tmp_dir / "staged_substation_neutral_ct.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                nct_by_hr[int(row["campaign_hour_idx"])] = float(row["neutral_current_amps"])
        hist_hrs = sorted(nct_by_hr.keys())
        hr_pos = {h: idx for idx, h in enumerate(hist_hrs)}
        in_obs = np.array([nct_by_hr[h] for h in hist_hrs], dtype=float)
        assert len(in_obs) == 480, f"Expected 480 staged neutral-CT hours, got {len(in_obs)}"

        lat_rows = []
        lat_set = set()
        with (tmp_dir / "staged_lateral_hourly_current.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                lat_set.add(row["lateral_id"])
                lat_rows.append((int(row["campaign_hour_idx"]), row["lateral_id"], float(row["current_amps"])))
        lat_ids = sorted(lat_set)
        lat_col = {lid: idx for idx, lid in enumerate(lat_ids)}
        I_hist = np.zeros((len(hist_hrs), len(lat_ids)), dtype=float)
        for h, lid, val in lat_rows:
            I_hist[hr_pos[h], lat_col[lid]] = val
        assert I_hist.size == 23040, f"Expected 23,040 staged lateral rows, got {I_hist.size}"

        fy_raw: Dict[str, List[Tuple[int, str, float]]] = {yr: [] for yr in YEARS}
        fy_hrs: Dict[str, set] = {yr: set() for yr in YEARS}
        with (tmp_dir / "staged_lateral_fy_profiles.csv").open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                yr = row["fiscal_year"]
                h = int(row["profile_hour_idx"])
                fy_hrs[yr].add(h)
                fy_raw[yr].append((h, row["lateral_id"], float(row["forecast_current_amps"])))
        I_fy = {}
        for yr in YEARS:
            hs = sorted(fy_hrs[yr])
            hp = {h: idx for idx, h in enumerate(hs)}
            mat = np.zeros((len(hs), len(lat_ids)), dtype=float)
            for h, lid, val in fy_raw[yr]:
                mat[hp[h], lat_col[lid]] = val
            I_fy[yr] = mat
        assert sum(m.size for m in I_fy.values()) == 18432, "Expected 18,432 staged FY lateral profile rows"

        s1 = fit_conductor_joule_ou(y_15m, r_eff, params)
        s2 = fit_unaliased_eddy(t_polls, i_obs, params)
        s3 = fit_neutral_phasors(I_hist, in_obs, I_fy, params)

        ulr = {}
        for yr in YEARS:
            tot_loss = s1["econd_gwh"][yr] + s2["eeddy_gwh"][yr] + s3["eneutral_gwh"][yr] + params["e_core_fixed_gwh"]
            injected = params["billed_sales_gwh"][yr] + tot_loss
            ulr[yr] = 100.0 * tot_loss / injected

        trigger_year = next((yr for yr in YEARS if ulr[yr] >= params["ulr_ceiling_pct"]), "NO_REOPENER")
        assert trigger_year == "FY2029", f"Unexpected trigger year: {trigger_year}"

        return {
            "organisation": "Torrens Valley Energy Co-operative Ltd",
            "schedule": "TVEC-ULR-2028",
            "as_of": "2028-02-14",
            "first_reopener_year": trigger_year,
            "ulr_ceiling_pct": params["ulr_ceiling_pct"],
            "staged_counts": {k: int(v["staged_rows"]) for k, v in manifest["streams"].items()},
            "conductor_joule_loss": s1,
            "harmonic_eddy_loss": s2,
            "neutral_return_loss": s3,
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
        args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    if not args.quiet:
        print("=== Torrens Valley Energy Co-operative Ltd -- Schedule TVEC-ULR-2028 ===")
        print(f"Determination: First statutory reopener trigger year = {result['first_reopener_year']} (ceiling {result['ulr_ceiling_pct']:.2f}%)")
        print(f"Conductor Joule OU: tau = {result['conductor_joule_loss']['tau_ou_min']:.2f} min, gamma = {result['conductor_joule_loss']['gamma_vanmarcke']:.4f}")
        print(f"Harmonic Eddy Slew: E[(dI/dt)^2] = {result['harmonic_eddy_loss']['slew_ms_a2hr2']:,.1f} A^2/hr^2, R^2 = {result['harmonic_eddy_loss']['r2']:.4f}")
        print(f"Neutral Return 3-Phase: FY2031 E[I_N^2] = {result['neutral_return_loss']['mean_in2_yr_a2']['FY2031']:,.0f} A^2, R^2 = {result['neutral_return_loss']['r2']:.4f}")
        for yr in YEARS:
            print(
                f"  {yr}: E_cond = {result['conductor_joule_loss']['econd_gwh'][yr]:6.2f} GWh | "
                f"E_eddy = {result['harmonic_eddy_loss']['eeddy_gwh'][yr]:5.2f} GWh | "
                f"E_neutral = {result['neutral_return_loss']['eneutral_gwh'][yr]:6.2f} GWh | "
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

    tau1 = s1["tau_ou_min"]
    gam1 = s1["gamma_vanmarcke"]
    tau_lo, tau_hi = s1["bands"]["tau_ou_min"]
    ec28 = s1["econd_gwh"]["FY2028"]
    ec29 = s1["econd_gwh"]["FY2029"]
    ec30 = s1["econd_gwh"]["FY2030"]
    ec31 = s1["econd_gwh"]["FY2031"]
    ec29_lo, ec29_hi = s1["bands"]["fy2029_gwh"]
    ec31_lo, ec31_hi = s1["bands"]["fy2031_gwh"]
    d1 = s1["diagnostics"]
    ec29_d15 = s1["shortcuts"]["rigorous"]["yr"]["FY2029"]
    ec31_d15 = s1["shortcuts"]["rigorous"]["yr"]["FY2031"]
    ec29_lin = s1["shortcuts"]["one_fact"]["yr"]["FY2029"]
    ec31_lin = s1["shortcuts"]["one_fact"]["yr"]["FY2031"]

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

    in31 = s3["mean_in2_fy2031_a2"]
    in31_lo, in31_hi = s3["bands"]["mean_in2_fy2031_a2"]
    r2_s3 = s3["r2"]
    rmse_s3 = s3["rmse_amps"]
    d3 = s3["diagnostics"]
    en28 = s3["eneutral_gwh"]["FY2028"]
    en29 = s3["eneutral_gwh"]["FY2029"]
    en30 = s3["eneutral_gwh"]["FY2030"]
    en31 = s3["eneutral_gwh"]["FY2031"]
    en29_lo, en29_hi = s3["bands"]["fy2029_gwh"]
    en31_lo, en31_hi = s3["bands"]["fy2031_gwh"]
    en29_dg = s3["shortcuts"]["rigorous"]["yr"]["FY2029"]
    en31_dg = s3["shortcuts"]["rigorous"]["yr"]["FY2031"]
    en29_rd = s3["shortcuts"]["one_fact"]["yr"]["FY2029"]
    en31_rd = s3["shortcuts"]["one_fact"]["yr"]["FY2031"]

    v1_wh = s1["variants"]["v_whittle"]
    v1_vn = s1["variants"]["v_vanmarcke_nls"]
    v2_hub = s2["variants"]["v_huber_ls"]
    v2_nu = s2["variants"]["v_nudft_hann"]
    v3_wf = s3["variants"]["v_wirtinger_amp"]
    v3_cb = s3["variants"]["v_continuous_bm"]

    m28_sub = figs["ulr_pct_exact"]["FY2028"] - figs["ulr_ceiling_pct"]
    m29_sub = figs["ulr_pct_exact"]["FY2029"] - figs["ulr_ceiling_pct"]
    rig_min = min(rt["rigorous_standard"]["ulr"].values())
    rig_max = max(rt["rigorous_standard"]["ulr"].values())

    text = f"""## Tags
Domain: Energy Systems and Utilities (Distribution Losses and Energy Balance)
Task Type: Statutory Tariff Reopener Timing Determination
Analysis Type: Data Extraction and Conformation (ETL / Pipeline Build)

## Final Recommendation
File the statutory tariff reopener for Torrens Valley Energy Co-operative Ltd effective FY2029, rejecting deferral to FY2030, FY2031, or no reopener. Under Schedule TVEC-ULR-2028, deconvolved medium-voltage feeder conductor Joule heating reaches {ec29:.2f} GWh in FY2029 and {ec31:.2f} GWh in FY2031 at continuous-time fluctuation correlation time {tau1:.2f} minutes. Frequency-dependent harmonic eddy-current loss driven by an unaliased continuous-time current slew rate of {slew:,.1f} A^2/hr^2 adds {ed30:.2f} GWh in FY2030 and {ed31:.2f} GWh in FY2031. Three-phase neutral-return conductor loss from recovered 48-lateral phase connectivity reaches {en29:.2f} GWh in FY2029 and {en31:.2f} GWh in FY2031 at FY2031 mean-square neutral current {in31:,.0f} A^2.

## Supplementary Questions

### torrens_fy2028_ulr_reopener_model.xlsx
Formula-linked workbook opening on Reopener_Determination with the FY2029 filing determination and FY2028 to FY2031 loss projections across eight tabs.

1. Medium-voltage feeder conductor Joule heating parameters and projections:
a. Continuous-time fluctuation correlation time tau: {tau1:.2f} min ({s1['tau_ou_hr']:.4f} hr or {s1['tau_ou_sec']} s; band {tau_lo:.2f} to {tau_hi:.2f} min)
b. FY2029 conductor Joule heating loss E_cond: {ec29:.2f} GWh/yr (band {ec29_lo:.2f} to {ec29_hi:.2f} GWh/yr)
c. FY2031 conductor Joule heating loss E_cond: {ec31:.2f} GWh/yr (band {ec31_lo:.2f} to {ec31_hi:.2f} GWh/yr)

### torrens_fy2028_ulr_regulatory_brief.pptx
Six-slide statutory briefing deck opening on Slide 1 with the FY2029 trigger call and charts for the annual loss profile and each loss driver.

2. Frequency-dependent harmonic eddy-current slew rate and projections:
a. Continuous-time mean-square current slew rate E[(dI/dt)^2]: {slew:,.1f} A^2/hr^2 (band {slew_lo:,.0f} to {slew_hi:,.0f} A^2/hr^2)
b. FY2030 harmonic eddy-current loss E_eddy: {ed30:.2f} GWh/yr (band {ed30_lo:.2f} to {ed30_hi:.2f} GWh/yr)
c. FY2031 harmonic eddy-current loss E_eddy: {ed31:.2f} GWh/yr (band {ed31_lo:.2f} to {ed31_hi:.2f} GWh/yr)

### torrens_fy2028_ulr_pipeline.py
Standalone Python reproduction script that invokes torrens_energy_balance_etl.py on the raw operating records and rebuilds all FY2028 to FY2031 figures.

3. Three-phase neutral-return current and conductor loss projections:
a. FY2031 mean-square neutral-return current E[I_N^2]: {in31:,.0f} A^2 (band {in31_lo:,.0f} to {in31_hi:,.0f} A^2)
b. FY2029 three-phase neutral-return loss E_neutral: {en29:.2f} GWh/yr (band {en29_lo:.2f} to {en29_hi:.2f} GWh/yr)
c. FY2031 three-phase neutral-return loss E_neutral: {en31:.2f} GWh/yr (band {en31_lo:.2f} to {en31_hi:.2f} GWh/yr)

## Step-by-Step

Independent step 1: Medium-voltage feeder conductor Joule heating loss (FY2028 to FY2031)
1. Executed `torrens_energy_balance_etl.py` on `mv_feeder_15min_current_2025_2027.csv` per Schedule TVEC-ULR-2028 Section 1.2, quarantining {etl['streams']['feeder_15min_current']['quarantined_diagnostic']:,} diagnostic frames, aligning South Australian ACST/ACDT timestamps including the April autumn DST fold window, converting kA to A, collapsing alternate-format gateway replays, and conforming {etl['staged_counts']['feeder_15min_current']:,} uniform 15-minute feeder current intervals across 12 rural MV trunks (6,000 intervals per feeder).
2. Removed each feeder's 24-hour and 12-hour periodic diurnal load cycle to separate mean load `E[mu_f^2]` from zero-mean sub-hourly residuals, and checked empirical residual autocorrelation across lags 1 to 6: the detrended 15-minute residuals exhibit lag-1 correlation {d1['acfs_lag0_to_6'][1]:.4f} with lag-2 to lag-1 ratio {d1['rho2_over_rho1']:.4f} strictly below lag-1, matching the positive moving-average root of a block-averaged continuous-time Ornstein-Uhlenbeck process and rejecting discrete AR(1) by 2*DeltaLL = {d1['whittle_2delta_ll_vs_ar1']:.1f} and Matern-3/2 by {d1['whittle_2delta_ll_vs_matern32']:.1f}.
3. Fitted the exact block-averaged Ornstein-Uhlenbeck conditional Gaussian ARMA(1,1) maximum likelihood estimator on pooled unit-variance-standardized residuals across the 12 feeders, obtaining continuous-time correlation time `tau = {tau1:.2f}` minutes (`u = 15 / tau = {s1['u_ratio']:.4f}`) and Vanmarcke variance-attenuation factor `gamma(u) = {gam1:.4f}` (confirming 15-minute integrating meters remove {(1.0 - gam1)*100.0:.1f}% of instantaneous fluctuating Joule variance).
4. Deconvolved instantaneous fluctuating variance `Var_15m / gamma(u)` weighted by each trunk's filed three-phase resistance `r_eff_3ph_ohm` and projected FY2028 to FY2031 conductor Joule loss using `L_y` and `kappa_y` from `tvec_fy2028_2031_network_outlook.xlsx`, yielding {ec28:.2f} GWh (FY2028), {ec29:.2f} GWh (FY2029), {ec30:.2f} GWh (FY2030), and {ec31:.2f} GWh (FY2031). Direct 15-minute interval squaring ({ec29_d15:.2f} GWh in FY2029, {ec31_d15:.2f} GWh in FY2031) and linear 15m/30m rollup extrapolation ({ec29_lin:.2f} GWh in FY2029, {ec31_lin:.2f} GWh in FY2031) understate continuous-time heating and are ruled out by Schedule Section 2.1 and the positive-MA block-integration likelihood test.
5. Result: continuous-time correlation time {tau1:.2f} min (band {tau_lo:.2f} to {tau_hi:.2f} min), FY2029 conductor Joule loss {ec29:.2f} GWh/yr (band {ec29_lo:.2f} to {ec29_hi:.2f} GWh/yr), and FY2031 conductor Joule loss {ec31:.2f} GWh/yr (band {ec31_lo:.2f} to {ec31_hi:.2f} GWh/yr).

Independent step 2: Frequency-dependent harmonic eddy-current loss (FY2028 to FY2031)
1. Executed `torrens_energy_balance_etl.py` on `inverter_harmonic_current_polls_2025_2027.ndjson`, quarantining {etl['streams']['harmonic_polls']['quarantined_diagnostic']} diagnostic frames, rejecting {etl['streams']['harmonic_polls']['stale_backfills_rejected']} late stale historical backfills, converting kA to A, and conforming {etl['staged_counts']['harmonic_polls']:,} irregular SCADA current polls with mean sampling interval {s2['diagnostics']['mean_dt_hr']:.2f} hours (mean Nyquist limit 0.50 cyc/hr).
2. Performed unaliased non-uniform Lomb-Scargle peak detection directly on raw UTC timestamps up to 3.5 cyc/hr, followed by continuous sub-grid variable-projection frequency refinement (minimizing joint multi-sinusoid residual sum of squares to 1e-8 cyc/hr), locating four narrowband periodic current modes at {f_modes[0]:.7f}, {f_modes[1]:.7f}, {f_modes[2]:.7f}, and {f_modes[3]:.7f} cyc/hr, with the upper two sitting well above the 0.50 cyc/hr mean hourly Nyquist limit.
3. Fitted all four continuous-time sinusoidal components simultaneously by ordinary least squares on the raw irregular timestamps at the refined continuous frequencies, recovering variance fit R^2 = {r2_s2:.4f} (versus R^2 = {r2_low:.4f} using only modes below 0.50 cyc/hr) and integrating continuous-time mean-square slew rate `0.5 * sum((2*pi*f_k)^2 * A_k^2)` to {slew:,.1f} A^2/hr^2.
4. Applied Schedule Section 2.2 with `c_eddy = 0.0074` kW/(A^2/hr^2) and `gamma_y` from `tvec_fy2028_2031_network_outlook.xlsx`, producing {ed28:.2f} GWh (FY2028), {ed29:.2f} GWh (FY2029), {ed30:.2f} GWh (FY2030), and {ed31:.2f} GWh (FY2031). Uniform 1-hour resampling plus FFT ({ed30_fft:.2f} GWh in FY2030), 30-minute cubic spline analytic derivative ({ed30_spl:.2f} GWh), and shortest-gap finite differences on gaps <= 0.50 hr ({ed30_fd:.2f} GWh) alias away or sinc-attenuate the two high-frequency modes and are ruled out by the raw irregular-timestamp spectrum.
5. Result: continuous-time mean-square current slew rate {slew:,.1f} A^2/hr^2 (band {slew_lo:,.0f} to {slew_hi:,.0f} A^2/hr^2), FY2030 harmonic eddy-current loss {ed30:.2f} GWh/yr (band {ed30_lo:.2f} to {ed30_hi:.2f} GWh/yr), and FY2031 harmonic eddy-current loss {ed31:.2f} GWh/yr (band {ed31_lo:.2f} to {ed31_hi:.2f} GWh/yr).

Independent step 3: Three-phase neutral-return conductor loss (FY2028 to FY2031)
1. Executed `torrens_energy_balance_etl.py` on `lateral_hourly_current_2025_2027.csv`, `substation_neutral_ct_2025_2027.sqlite`, and `lateral_fy2028_2031_profiles.csv`, quarantining diagnostic frames, collapsing superseded SQLite `-REV2` revisions, unwrapping 16-bit sequence rollovers across FY2031 profiles, converting mA/kA to A, and conforming {etl['staged_counts']['lateral_hourly_current']:,} historical 48-lateral hourly readings, {etl['staged_counts']['substation_neutral_ct']} synchronized substation neutral-bond CT readings across four seasonal 5-day campaigns, and {etl['staged_counts']['lateral_fy_profiles']:,} FY2028 to FY2031 forecast rows.
2. Formulated three-phase 120-degree AC current conservation as rank-2 complex phasor matrix sensing `I_N(t)^2 = ||I(t) U||^2` with `U in R^(48x2)` (bypassing the underdetermined 1,176-parameter unstructured quadratic system on `T = 480` hours), solved continuous Burer-Monteiro L-BFGS factorization using fixed NumPy random seed {s3['bm_seed']} across three random restarts (verified seed-invariant across independent initializations), and rounded and polished the 48 unit vectors onto three 120-degree phase equivalence classes (exact 16 / 16 / 16 partition), achieving historical neutral-CT fit R^2 = {r2_s3:.4f} (RMSE = {rmse_s3:.2f} A).
3. Evaluated the recovered 48-lateral three-phase matrix across the 96 filed representative seasonal hours of each fiscal year in `lateral_fy2028_2031_profiles.csv` and scaled by `12 * 16.5 Ohm * 8,760 / 1e9` per Schedule Section 2.3, yielding FY2028 to FY2031 mean-square neutral currents of {s3['mean_in2_yr_a2']['FY2028']:,.0f}, {s3['mean_in2_yr_a2']['FY2029']:,.0f}, {s3['mean_in2_yr_a2']['FY2030']:,.0f}, and {in31:,.0f} A^2 and annual neutral-return losses of {en28:.2f} GWh (FY2028), {en29:.2f} GWh (FY2029), {en30:.2f} GWh (FY2030), and {en31:.2f} GWh (FY2031).
4. Tested standard regression and heuristic baselines on the same 480 synchronized hours: diagonal `1 + I_m + I_m^2` OLS yields R^2 = {d3['r2_diag_ols']:.4f} ({en29_dg:.2f} GWh in FY2029, {en31_dg:.2f} GWh in FY2031), full 1,176-feature degree-2 CV Ridge yields validation R^2 = {d3['r2_deg2_ridge_val']:.4f} ({en29_rd:.2f} GWh in FY2029, {en31_rd:.2f} GWh in FY2031), and random-start discrete coordinate descent traps at R^2 <= {d3['greedy_cd_best_r2']:.2f}; all fail to reconcile the neutral-CT archive under Schedule Section 3.2.
5. Result: FY2031 mean-square neutral current {in31:,.0f} A^2 (band {in31_lo:,.0f} to {in31_hi:,.0f} A^2), FY2029 three-phase neutral-return loss {en29:.2f} GWh/yr (band {en29_lo:.2f} to {en29_hi:.2f} GWh/yr), and FY2031 three-phase neutral-return loss {en31:.2f} GWh/yr (band {en31_lo:.2f} to {en31_hi:.2f} GWh/yr).

Combine
1. Assembling total annual unrecovered loss `E_loss(y) = E_cond(y) + E_eddy(y) + E_neutral(y) + 18.00` over total network energy injected `E_billed_sales(y) + E_loss(y)` per Schedule TVEC-ULR-2028 Section 3.1 yields projected statutory ULR of {ulr['FY2028']:.2f}% in FY2028 ({m28_sub:+.2f} pp vs the 8.50% ceiling), {ulr['FY2029']:.2f}% in FY2029 ({m29_sub:+.2f} pp above the ceiling), {ulr['FY2030']:.2f}% in FY2030, and {ulr['FY2031']:.2f}% in FY2031.
2. Torrens Valley Energy Co-operative Ltd first breaches the 8.50% statutory reopener ceiling in FY2029. The three unrelated registers in the archive (`sa_relay_protection_calibration_2027.csv`, `co_op_battery_inverter_warranty_2027.csv`, and `sa_streetlighting_luminaire_schedule_2028.xlsx`) sit outside Schedule Sections 2 and 3 and do not affect the determination.
3. Under standard estimation shortcuts (direct 15-minute squaring, cubic-spline harmonic gradients, and diagonal neutral OLS), projected ULR remains at {rig_min:.2f}% to {rig_max:.2f}% through FY2031 and incorrectly returns NO_REOPENER; even omitting any single physical mechanism alone pushes FY2029 ULR below 8.50% ({rt['drop_s1']['ulr']['FY2029']:.2f}%, {rt['drop_s2']['ulr']['FY2029']:.2f}%, or {rt['drop_s3']['ulr']['FY2029']:.2f}%) and reverses the trigger year.

## Alternative Answers / Paths
Valid routes:
1. Whittle frequency-domain spectral MLE for block-averaged continuous-time Ornstein-Uhlenbeck fluctuations yields tau = {v1_wh['tau_min']:.2f} min and FY2029 E_cond = {v1_wh['yr']['FY2029']:.2f} GWh (FY2031 {v1_wh['yr']['FY2031']:.2f} GWh), inside the Step 1 band, filing FY2029.
2. Multi-scale Vanmarcke block-averaging variance-scaling NLS (15m through 120m rollups) yields tau = {v1_vn['tau_min']:.2f} min and FY2029 E_cond = {v1_vn['yr']['FY2029']:.2f} GWh, inside the Step 1 band, filing FY2029.
3. Huber-robust simultaneous continuous-time harmonic regression on refined irregular-poll modes yields mean-square slew rate {v2_hub['slew_ms']:,.1f} A^2/hr^2 and FY2030 E_eddy = {v2_hub['yr']['FY2030']:.2f} GWh, inside the Step 2 band, filing FY2029.
4. Hann-tapered weighted harmonic fit on refined irregular-poll modes yields mean-square slew rate {v2_nu['slew_ms']:,.1f} A^2/hr^2 and FY2030 E_eddy = {v2_nu['yr']['FY2030']:.2f} GWh, inside the Step 2 band, filing FY2029.
5. Amplitude-based Wirtinger Flow L-BFGS with 120-degree phase rounding recovers the identical 48-lateral phase partition, yielding FY2031 E[I_N^2] = {v3_wf['in2_fy2031']:,.0f} A^2 and FY2031 E_neutral = {v3_wf['yr']['FY2031']:.2f} GWh, inside the Step 3 band, filing FY2029.
6. Continuous unsnapped rank-2 Burer-Monteiro factorization directly (without discrete 120-degree rounding) yields FY2031 E[I_N^2] = {v3_cb['in2_fy2031']:,.0f} A^2 and FY2031 E_neutral = {v3_cb['yr']['FY2031']:.2f} GWh, inside the Step 3 band, filing FY2029.

Tempting wrong approaches:
1. Squaring 15-minute feeder interval averages directly ({ec29_d15:.2f} GWh in FY2029, shifting the trigger to FY2030 at {rt['drop_s1']['ulr']['FY2029']:.2f}% ULR) or linearly extrapolating 15m/30m variance ({ec29_lin:.2f} GWh), or resampling irregular SCADA polls onto a uniform 1-hour FFT ({ed30_fft:.2f} GWh in FY2030) or 30-minute cubic spline ({ed30_spl:.2f} GWh, shifting the trigger to FY2031): ruled out by Schedule TVEC-ULR-2028 Sections 2.1 and 2.2 and internal archive diagnostics (positive-MA block-integration 2*DeltaLL = {d1['whittle_2delta_ll_vs_ar1']:.1f} vs discrete AR(1) and {d1['whittle_2delta_ll_vs_matern32']:.1f} vs Matern-3/2; unaliased 1.415 and 2.685 cyc/hr spectral modes raising R^2 from {r2_low:.4f} to {r2_s2:.4f}).
2. Estimating neutral-return losses via balanced 1/3 phase splits, diagonal `I_m + I_m^2` OLS ({en29_dg:.2f} / {en31_dg:.2f} GWh, pulling FY2029 ULR to {rt['drop_s3']['ulr']['FY2029']:.2f}% and returning NO_REOPENER), or underdetermined 1,176-feature degree-2 CV Ridge ({en29_rd:.2f} / {en31_rd:.2f} GWh): ruled out by historical neutral-CT reconciliation showing R^2 = {d3['r2_diag_ols']:.4f} (diagonal OLS) and validation R^2 = {d3['r2_deg2_ridge_val']:.4f} (degree-2 Ridge) versus R^2 = {r2_s3:.4f} under rank-2 three-phase phasor sensing, per Schedule Section 3.2.
"""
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
    print("Built ag_task14 v4 goldens + submission.md:", json.dumps(res, indent=2))
