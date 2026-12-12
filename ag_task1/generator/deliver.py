#!/usr/bin/env python3
"""Build golden deliverables for ag_task1 v4:
  1. telok_ayer_2027_overlay_cost_model.xlsx (6 domain-native tabs, 100% live Calc-cached formulas + chart)
  2. telok_ayer_2027_overlay_ic_deck.pptx (6-slide Trustee Investment Committee deck with embedded charts)
Normalized via postprocess.py with distinct post-close Asia/Singapore timestamps.
Zero house-template tab names (no Step1/2/3, no Falsif/Variant/Sensitiv/Rival/Routes).
"""
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from zoneinfo import ZoneInfo

import lxml.etree as ET
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import analysis  # noqa: E402
import postprocess  # noqa: E402

SGT = ZoneInfo("Asia/Singapore")
FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
XLSX_NAME = "telok_ayer_2027_overlay_cost_model.xlsx"
PPTX_NAME = "telok_ayer_2027_overlay_ic_deck.pptx"

NAVY = "1B365D"
TEAL = "1F6F78"
SLATE = "334E68"
ICE = "EBF2F7"
ZEBRA = "F8FAFC"
WIN_BG = "E6F4EA"
WIN_FG = "137333"
WARN_BG = "FEF3C7"
WARN_FG = "92400E"
BORDER_CLR = "CBD5E1"

THIN = Side(style="thin", color=BORDER_CLR)
MED_NAVY = Side(style="medium", color=NAVY)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOT_BORDER = Border(top=THIN, bottom=MED_NAVY, left=THIN, right=THIN)


def _style_banner(ws, max_col, title, subtitle):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    c1 = ws.cell(row=1, column=1, value=title)
    c1.font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    c1.fill = PatternFill("solid", fgColor=NAVY)
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    c2 = ws.cell(row=2, column=1, value=subtitle)
    c2.font = Font(name="Calibri", size=10, italic=True, color=SLATE)
    c2.fill = PatternFill("solid", fgColor=ICE)
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20


def _style_tbl_hdr(ws, row, headers):
    fill = PatternFill("solid", fgColor=SLATE)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for idx, h in enumerate(headers, start=1):
        c = ws.cell(row=row, column=idx, value=h)
        c.fill = fill
        c.font = font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BOX
    ws.row_dimensions[row].height = 26


def _recalc_with_calc(xlsx_path):
    """Recalculate all Excel formulas via headless LibreOffice Calc and inject cached <v> values into openpyxl XML."""
    with tempfile.TemporaryDirectory(prefix="calc_ag1_") as tmp:
        res = subprocess.run(
            ["soffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp, xlsx_path],
            capture_output=True,
            text=True,
            check=True,
        )
        out_fp = os.path.join(tmp, os.path.basename(xlsx_path))
        assert os.path.isfile(out_fp), f"Calc output missing: {res.stdout} {res.stderr}"
        wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
        wb_v = openpyxl.load_workbook(out_fp, data_only=True)
        sheet_vals = {}
        for idx, sn in enumerate(wb_f.sheetnames, start=1):
            ws_f, ws_v = wb_f[sn], wb_v[sn]
            cv = {}
            for row in ws_f.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        val = ws_v[cell.coordinate].value
                        if val is not None:
                            cv[cell.coordinate] = val
            sheet_vals[f"xl/worksheets/sheet{idx}.xml"] = cv

        ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
        tmp_out = os.path.join(tmp, "cached.xlsx")
        with zipfile.ZipFile(xlsx_path, "r") as zin, zipfile.ZipFile(tmp_out, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                raw = zin.read(item.filename)
                if item.filename in sheet_vals and sheet_vals[item.filename]:
                    cv = sheet_vals[item.filename]
                    root = ET.fromstring(raw)
                    for c_el in root.iter(f"{{{ns}}}c"):
                        ref = c_el.attrib.get("r")
                        if ref in cv:
                            val = cv[ref]
                            old_v = c_el.find(f"{{{ns}}}v")
                            if old_v is not None:
                                c_el.remove(old_v)
                            v_el = ET.SubElement(c_el, f"{{{ns}}}v")
                            if isinstance(val, bool):
                                c_el.attrib["t"] = "b"
                                v_el.text = "1" if val else "0"
                            elif isinstance(val, (int, float)):
                                c_el.attrib.pop("t", None)
                                v_el.text = repr(float(val)) if isinstance(val, float) else str(val)
                            else:
                                c_el.attrib["t"] = "str"
                                v_el.text = str(val)
                    raw = ET.tostring(root, encoding="utf-8", xml_declaration=True)
                zout.writestr(item, raw)
        shutil.copyfile(tmp_out, xlsx_path)


def _build_workbook(fig, out_path):
    wb = openpyxl.Workbook()
    mandates = fig["ranking"]  # Ranked #1 (winner) to #5
    mdata = fig["mandates"]
    s1 = fig["step1"]
    s2 = fig["step2"]
    s3 = fig["step3"]
    sleeves = analysis.SLEEVE_ORDER

    # =========================================================================
    # TAB 1: Mandate_Ranking (Executive Summary & Live-Linked Cost Ranking)
    # =========================================================================
    ws0 = wb.active
    ws0.title = "Mandate_Ranking"
    ws0.views.sheetView[0].showGridLines = True
    _style_banner(
        ws0,
        10,
        "Telok Ayer Endowment Foundation - 2027 Volatility-Overlay Mandate Selection",
        "Recommendation: Award Harbour Dispersion Overlay (lowest projected 2027 economic cost on SGD 480.0M equity endowment; archives closed 31 Dec 2026)",
    )

    # Recommendation Callout Box (Row 4-5)
    ws0.merge_cells("A4:J4")
    rec = ws0["A4"]
    rec.value = (
        f"RECOMMENDED 2027 MANDATE: {fig['recommended_mandate']}  |  "
        f"Projected Total Economic Cost: SGD {mdata[fig['recommended_mandate']]['total_cost_2027_sgd_m']:.2f}M "
        f"({mdata[fig['recommended_mandate']]['total_cost_bps']:.1f} bps of NAV)  |  "
        f"Savings vs Runner-Up ({fig['runner_up_mandate']}): SGD {fig['golden_margin_sgd_m']:.2f}M"
    )
    rec.font = Font(name="Calibri", size=11, bold=True, color=WIN_FG)
    rec.fill = PatternFill("solid", fgColor=WIN_BG)
    rec.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws0.row_dimensions[4].height = 24

    # Main Ranking Table (Header Row 6, Data Rows 7-11)
    hdr0 = [
        "Rank",
        "Mandate Proposal",
        "Fixed Structuring Fee (SGD M)",
        "2027 variance-carry cost (SGD M)",
        "2027 forward skew-basis cost (SGD M)",
        "2027 feed-interruption cost (SGD M)",
        "Total 2027 economic cost (SGD M)",
        "Cost (% of SGD 480M NAV, bps)",
        "Spread vs recommended (SGD M)",
        "Award recommendation",
    ]
    _style_tbl_hdr(ws0, 6, hdr0)

    for idx, m in enumerate(mandates):
        r = 7 + idx
        # Map mandate row index in Tabs 2, 3, 4, 6 (all ordered identically by `mandates`!)
        ws0.cell(row=r, column=1, value=f"=RANK(G{r},$G$7:$G$11,1)").number_format = "0"
        ws0.cell(row=r, column=2, value=f"=Terms_And_Inputs!B{5 + idx}")
        ws0.cell(row=r, column=3, value=f"=Terms_And_Inputs!D{5 + idx}").number_format = "#,##0.00"
        ws0.cell(row=r, column=4, value=f"=Variance_Carry_Forecast!G{6 + idx}").number_format = "#,##0.00"
        ws0.cell(row=r, column=5, value=f"=Skew_Basis_Model!F{18 + idx}").number_format = "#,##0.00"
        ws0.cell(row=r, column=6, value=f"=Feed_Outage_Cost!F{13 + idx}").number_format = "#,##0.00"
        ws0.cell(row=r, column=7, value=f"=SUM(C{r}:F{r})").number_format = "#,##0.00"
        ws0.cell(row=r, column=8, value=f"=G{r}/Terms_And_Inputs!$B$2*10000").number_format = "#,##0.0"
        ws0.cell(row=r, column=9, value=f"=G{r}-MIN($G$7:$G$11)").number_format = "+#,##0.00;-#,##0.00;0.00"
        ws0.cell(row=r, column=10, value=f'=IF(A{r}=1,"RECOMMENDED","Do Not Award")')

        is_win = (idx == 0)
        bg = WIN_BG if is_win else (ZEBRA if idx % 2 == 1 else "FFFFFF")
        for c in range(1, 11):
            cell = ws0.cell(row=r, column=c)
            cell.fill = PatternFill("solid", fgColor=bg)
            cell.font = Font(name="Calibri", size=10, bold=(is_win or c in (2, 7)), color=(WIN_FG if is_win and c in (1, 2, 7, 10) else "111827"))
            cell.border = BOX
            cell.alignment = Alignment(horizontal=("left" if c in (2, 10) else "right"), vertical="center")
        ws0.row_dimensions[r].height = 20

    # Summary KPI Check Row (Row 13-16)
    ws0.cell(row=13, column=2, value="Lowest Total 2027 Cost (SGD M)").font = Font(name="Calibri", size=10, bold=True)
    ws0.cell(row=13, column=3, value="=MIN(G7:G11)").number_format = "#,##0.00"
    ws0.cell(row=14, column=2, value="Second-Lowest Cost (SGD M)").font = Font(name="Calibri", size=10, bold=True)
    ws0.cell(row=14, column=3, value="=SMALL(G7:G11,2)").number_format = "#,##0.00"
    ws0.cell(row=15, column=2, value="Clearance Over Runner-Up (SGD M)").font = Font(name="Calibri", size=10, bold=True)
    ws0.cell(row=15, column=3, value="=C14-C13").number_format = "#,##0.00"
    ws0.cell(row=16, column=2, value="Cartesian Stability (2,744 Variants)").font = Font(name="Calibri", size=10, bold=True)
    ws0.cell(row=16, column=3, value="=Backtest_Checks!B15")
    for r in range(13, 17):
        for c in (2, 3):
            ws0.cell(row=r, column=c).border = BOX

    # Stacked Bar Chart on Mandate_Ranking (E13:J28)
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "stacked"
    chart.overlap = 100
    chart.title = "Projected 2027 Economic Cost Breakdown by Mandate (SGD M)"
    chart.y_axis.title = "SGD Millions"
    chart.x_axis.title = "Binding Proposal"
    data_ref = Reference(ws0, min_col=3, min_row=6, max_col=6, max_row=11)
    cats_ref = Reference(ws0, min_col=2, min_row=7, max_col=2, max_row=11)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 18.5
    chart.height = 9.5
    ws0.add_chart(chart, "E13")

    # =========================================================================
    # TAB 2: Variance_Carry_Forecast (Step 1)
    # =========================================================================
    ws1 = wb.create_sheet("Variance_Carry_Forecast")
    _style_banner(
        ws1,
        9,
        "2027 Contracted variance-carry forecast (Event-Date Decomposition)",
        "Daily SGX realized variance decomposed into smooth continuous diffusion plus floating LNY, MAS MPS, and semi-annual index-rebalance jump variance",
    )
    _style_tbl_hdr(ws1, 5, [
        "Mandate Proposal",
        "2027 Covered Trading Days",
        "Variance Notional Multiplier",
        "Projected Continuous Sum (k var-pts)",
        "Projected Active Event Jump Sum (k var-pts)",
        "Total Projected 2027 Sum (k var-pts)",
        "Projected 2027 VarCarry (SGD M)",
        "ISO-Week Grid Estimate (SGD M)",
        "Calendar-Shift Error (SGD M)",
    ])

    # Load exact continuous vs jump breakdown from target/ cleanly for table transparency
    w_tmp_cont_k = {}
    w_tmp_jump_k = {}
    # Recompute exact continuous vs jump components per mandate from s1 parameters
    cont_c = s1["cont_coefs"]
    jump_c = s1["jump_profile_coefs"]
    # Load calendar events & windows from target/ directly via core helpers
    wb_prop = openpyxl.load_workbook(os.path.join(TASK_DIR, "target", "dealer_overlay_proposals.xlsx"), data_only=True)
    ws_w = wb_prop["Coverage_Windows"]
    hdr_w = [c.value for c in ws_w[1]]
    wins_map = {m: [] for m in mandates}
    for row in ws_w.iter_rows(min_row=2):
        rr = dict(zip(hdr_w, [c.value for c in row]))
        if rr["mandate_name"] in wins_map:
            wins_map[rr["mandate_name"]].append((dt.date.fromisoformat(str(rr["start_date"])), dt.date.fromisoformat(str(rr["end_date"]))))
    cal_27 = analysis._read_csv(os.path.join(TASK_DIR, "target", "asean_market_holidays_and_settlements_2021_2027.csv"))
    fut_days = analysis._build_2027_trading_days(wb_prop)
    f2i = {d: i for i, d in enumerate(fut_days)}
    ev_27 = {et: {} for et in s1["screened_events"]}
    for r_cal in cal_27:
        if int(r_cal["calendar_year"]) == 2027 and r_cal["milestone_type"] in ev_27:
            d0 = dt.date.fromisoformat(r_cal["milestone_date"])
            while d0 not in f2i:
                d0 += dt.timedelta(days=1)
            i0 = f2i[d0]
            for tau in (-1, 0, 1):
                if 0 <= i0 + tau < len(fut_days):
                    ev_27[r_cal["milestone_type"]][i0 + tau] = tau

    for m in mandates:
        ds = [d for d in fut_days if any(a <= d <= b for a, b in wins_map[m])]
        c_sum = 0.0
        j_sum = 0.0
        for d in ds:
            ang = 2.0 * np.pi * (d.timetuple().tm_yday - 1) / 365.25
            c_sum += cont_c["intercept"] + cont_c["cos_doy"] * np.cos(ang) + cont_c["sin_doy"] * np.sin(ang)
            idx_d = f2i[d]
            for et in s1["screened_events"]:
                if idx_d in ev_27[et]:
                    tau = ev_27[et][idx_d]
                    j_sum += jump_c[f"{et}_tau{tau:+d}"]
        w_tmp_cont_k[m] = c_sum / 1000.0
        w_tmp_jump_k[m] = j_sum / 1000.0

    for idx, m in enumerate(mandates):
        r = 6 + idx
        ws1.cell(row=r, column=1, value=f"=Terms_And_Inputs!B{5 + idx}")
        ws1.cell(row=r, column=2, value=mdata[m]["scheduled_trading_days_2027"]).number_format = "0"
        ws1.cell(row=r, column=3, value=f"=Terms_And_Inputs!E{5 + idx}").number_format = "0.000"
        ws1.cell(row=r, column=4, value=round(w_tmp_cont_k[m], 6)).number_format = "#,##0.000"
        ws1.cell(row=r, column=5, value=round(w_tmp_jump_k[m], 6)).number_format = "#,##0.000"
        ws1.cell(row=r, column=6, value=f"=D{r}+E{r}").number_format = "#,##0.000"
        ws1.cell(row=r, column=7, value=f"=C{r}*F{r}").number_format = "#,##0.00"
        ws1.cell(row=r, column=8, value=round(mdata[m]["var_carry_iso_shortcut"], 6)).number_format = "#,##0.00"
        ws1.cell(row=r, column=9, value=f"=H{r}-G{r}").number_format = "+#,##0.00;-#,##0.00;0.00"
        for c in range(1, 10):
            ws1.cell(row=r, column=c).border = BOX

    # Milestone screening summary table (Row 13+)
    ws1.cell(row=13, column=1, value="Calendar Milestone Screening (2021-2026 Day-0 Jump t-Statistics)").font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    _style_tbl_hdr(ws1, 14, ["Milestone Type", "Day-0 Jump t-Stat", "Active Jump Event", "tau = -1 (var-pts)", "tau = 0 (var-pts)", "tau = +1 (var-pts)"])
    for idx, (et, tv) in enumerate(sorted(s1["event_tstats"].items(), key=lambda x: -abs(x[1]))):
        r = 15 + idx
        act = et in s1["screened_events"]
        ws1.cell(row=r, column=1, value=et)
        ws1.cell(row=r, column=2, value=round(tv, 2)).number_format = "0.00"
        ws1.cell(row=r, column=3, value="YES (Screened)" if act else "No (Zero Jump)")
        ws1.cell(row=r, column=4, value=round(jump_c.get(f"{et}_tau-1", 0.0), 2)).number_format = "#,##0.0"
        ws1.cell(row=r, column=5, value=round(jump_c.get(f"{et}_tau+0", 0.0), 2)).number_format = "#,##0.0"
        ws1.cell(row=r, column=6, value=round(jump_c.get(f"{et}_tau+1", 0.0), 2)).number_format = "#,##0.0"
        for c in range(1, 7):
            ws1.cell(row=r, column=c).border = BOX

    # =========================================================================
    # TAB 3: Skew_Basis_Model (Step 2)
    # =========================================================================
    ws2 = wb.create_sheet("Skew_Basis_Model")
    _style_banner(
        ws2,
        8,
        "2027 Forward Skew-Basis Forecast (Constituent Dealer-Gamma Signed Model)",
        "Signed g_{c,q}*S_t fitted across 23,040 clean constituent-date observations; valued at Q4 2026 positioning and 31 Dec 2026 forward strip (+128 bps, VIX 18.5)",
    )
    # Fitted Model Parameters (Rows 4-6)
    ws2.cell(row=4, column=1, value="2027 Forward Rate Carry Spread S_fwd (bps)").font = Font(bold=True)
    ws2.cell(row=4, column=2, value="=Terms_And_Inputs!B3").number_format = "0.0"
    ws2.cell(row=4, column=4, value="Signed Gamma Slope (-beta_gamma)").font = Font(bold=True)
    ws2.cell(row=4, column=5, value=round(-s2["beta_gamma_hat"], 6)).number_format = "0.0000"
    ws2.cell(row=5, column=1, value="2027 Forward Asia Equity VIX V_fwd").font = Font(bold=True)
    ws2.cell(row=5, column=2, value="=Terms_And_Inputs!B4").number_format = "0.0"
    ws2.cell(row=5, column=4, value="Common VIX Slope (gamma_V)").font = Font(bold=True)
    ws2.cell(row=5, column=5, value=round(s2["gamma_V_hat"], 6)).number_format = "0.0000"
    ws2.cell(row=6, column=1, value="Pooled S_t Slope t-Stat (Without Gamma)").font = Font(bold=True)
    ws2.cell(row=6, column=2, value=round(s2["pooled_S_tstat"], 3)).number_format = "0.000"
    ws2.cell(row=6, column=4, value="Unsigned |S_t| Convexity Slope (kappa)").font = Font(bold=True)
    ws2.cell(row=6, column=5, value=round(s2["kappa_absS_hat"], 6)).number_format = "0.0000"

    # Sleeve-Level 2027 Projected Skew Basis (Rows 8-16)
    _style_tbl_hdr(ws2, 8, [
        "Equity Sleeve",
        "Fitted Baseline Alpha (bps)",
        "Q4 2026 Mean Dealer Gamma (g)",
        "Common VIX & |S| Term (bps)",
        "Signed Gamma-Carry Term (bps)",
        "Projected 2027 Sleeve Basis (bps)",
    ])
    for idx, sl in enumerate(sleeves):
        r = 9 + idx
        ws2.cell(row=r, column=1, value=sl)
        ws2.cell(row=r, column=2, value=round(s2["alpha_sleeve_hat"][sl], 6)).number_format = "0.00"
        ws2.cell(row=r, column=3, value=round(s2["q4_sleeve_gamma"][sl], 6)).number_format = "+0.000;-0.000;0.000"
        ws2.cell(row=r, column=4, value=f"=$E$5*($B$5-17.5)+$E$6*ABS($B$4)").number_format = "0.00"
        ws2.cell(row=r, column=5, value=f"=$E$4*C{r}*$B$4").number_format = "+0.00;-0.00;0.00"
        ws2.cell(row=r, column=6, value=f"=B{r}+D{r}+E{r}").number_format = "0.00"
        for c in range(1, 7):
            ws2.cell(row=r, column=c).border = BOX

    # Mandate-Level 2027 Skew-Basis Cost Table (Rows 17-22)
    _style_tbl_hdr(ws2, 17, [
        "Mandate Proposal",
        "Endowment Notional (SGD M)",
        "Weighted Q4 Dealer Gamma",
        "Weighted 2027 Skew Basis (bps)",
        "Pooled No-Gamma Estimate (SGD M)",
        "Projected 2027 SkewBasis (SGD M)",
        "Omitted Gamma-Sign Error (SGD M)",
    ])
    for idx, m in enumerate(mandates):
        r = 18 + idx
        # Terms_And_Inputs sleeve weights sit in rows 14..21, cols B..F (one column per mandate in `mandates` order!)
        col_let = get_column_letter(2 + idx)
        ws2.cell(row=r, column=1, value=f"=Terms_And_Inputs!B{5 + idx}")
        ws2.cell(row=r, column=2, value="=Terms_And_Inputs!$B$2").number_format = "#,##0.0"
        ws2.cell(row=r, column=3, value=f"=SUMPRODUCT(Terms_And_Inputs!{col_let}$14:{col_let}$21,$C$9:$C$16)").number_format = "+0.000;-0.000;0.000"
        ws2.cell(row=r, column=4, value=f"=SUMPRODUCT(Terms_And_Inputs!{col_let}$14:{col_let}$21,$F$9:$F$16)").number_format = "0.00"
        ws2.cell(row=r, column=5, value=round(mdata[m]["skew_basis_pooled_shortcut"], 6)).number_format = "#,##0.00"
        ws2.cell(row=r, column=6, value=f"=B{r}*D{r}/10000").number_format = "#,##0.00"
        ws2.cell(row=r, column=7, value=f"=E{r}-F{r}").number_format = "+#,##0.00;-#,##0.00;0.00"
        for c in range(1, 8):
            ws2.cell(row=r, column=c).border = BOX

    # =========================================================================
    # TAB 4: Feed_Outage_Cost (Step 3)
    # =========================================================================
    ws3 = wb.create_sheet("Feed_Outage_Cost")
    _style_banner(
        ws3,
        8,
        "2027 Volatility-Surface Feed-Interruption Cost (Three-Consumer Model)",
        "Combines collar-roll desk (2026 shadow pilot), automated intraday delta-hedging router (session-matched), and T+1 CCP variation-margin optimizer",
    )
    _style_tbl_hdr(ws3, 5, [
        "Downstream Consumer (Feed Reader)",
        "Primary Archive & Alignment Grain",
        "Cost per Degraded Hour (SGD k/hr)",
        "Share of Total Hourly Cost",
        "Cross-Check / Diagnostic",
    ])
    readers = [
        ("Consumer 1: collar-roll execution desk", "2026 randomized shadow pilot (400 windows)", s3["r1_rct_k_hr"], f"Natural session check: SGD {s3['r1_nat_k_hr']:.2f}k/hr"),
        ("Consumer 2: automated delta-hedging router", "24,000 intraday session fills matched on (date, session, tier)", s3["r2_sess_k_hr"], "Vol-notional controlled session OLS"),
        ("Consumer 3: CCP margin collateral optimizer", "2,250 CCP margin calls aligned to T-1 business day incidents", s3["r3_t1_k_hr"], f"Same-day alignment t-stat = {s3['same_day_r3_tstat']:.2f} (zero)"),
    ]
    for idx, (rn, src, val, diag) in enumerate(readers):
        r = 6 + idx
        ws3.cell(row=r, column=1, value=rn)
        ws3.cell(row=r, column=2, value=src)
        ws3.cell(row=r, column=3, value=round(val, 6)).number_format = "#,##0.00"
        ws3.cell(row=r, column=4, value=f"=C{r}/$C$9").number_format = "0.0%"
        ws3.cell(row=r, column=5, value=diag)
        for c in range(1, 6):
            ws3.cell(row=r, column=c).border = BOX
    ws3.cell(row=9, column=1, value="Total Endowment Degradation Cost per Hour").font = Font(bold=True)
    ws3.cell(row=9, column=3, value="=SUM(C6:C8)").number_format = "#,##0.00"
    ws3.cell(row=9, column=3).font = Font(bold=True)
    ws3.cell(row=9, column=4, value="=SUM(D6:D8)").number_format = "0.0%"
    ws3.cell(row=9, column=5, value="4.5x-5.5x larger than single-reader RCT alone")
    for c in range(1, 6):
        ws3.cell(row=9, column=c).border = TOT_BORDER

    # Mandate-level Feed Interruption Cost Table (Rows 12-17)
    _style_tbl_hdr(ws3, 12, [
        "Mandate Proposal",
        "Designated Feed Tier",
        "3-Year Mean Annual Outage Hours",
        "Total 3-Reader Rate (SGD k/hr)",
        "RCT-Only Estimate (SGD M)",
        "Projected 2027 FeedDrag (SGD M)",
        "Omitted Downstream Loss (SGD M)",
    ])
    for idx, m in enumerate(mandates):
        r = 13 + idx
        ft = mdata[m]["designated_feed_tier"]
        ws3.cell(row=r, column=1, value=f"=Terms_And_Inputs!B{5 + idx}")
        ws3.cell(row=r, column=2, value=f"=Terms_And_Inputs!F{5 + idx}")
        ws3.cell(row=r, column=3, value=round(s3["ann_hrs_3y"][ft], 6)).number_format = "0.00"
        ws3.cell(row=r, column=4, value="=$C$9").number_format = "#,##0.00"
        ws3.cell(row=r, column=5, value=f"=C{r}*$C$6/1000").number_format = "#,##0.00"
        ws3.cell(row=r, column=6, value=f"=C{r}*D{r}/1000").number_format = "#,##0.00"
        ws3.cell(row=r, column=7, value=f"=F{r}-E{r}").number_format = "+#,##0.00;-#,##0.00;0.00"
        for c in range(1, 8):
            ws3.cell(row=r, column=c).border = BOX

    # =========================================================================
    # TAB 5: Backtest_Checks (Held-Out 2025-2026 Validation & Stability)
    # =========================================================================
    ws4 = wb.create_sheet("Backtest_Checks")
    _style_banner(
        ws4,
        7,
        "2025-2026 Held-Out Validation & Estimator Stability Checks",
        "Out-of-sample held-out accuracy across all three modelling layers plus 2,744-combination cross-estimator stability summary",
    )
    _style_tbl_hdr(ws4, 5, [
        "Validation Test",
        "Held-Out Metric & Window",
        "Selected Model Error",
        "Benchmark Shortcut Error",
        "Error Reduction Multiple",
        "Diagnostic Conclusion",
    ])
    f_rows = [
        ("F1: Contract-Window Variance", "2025-2026 10-day window summed RV RMSE (k var-pts)", s1["golden_rmse_kpts"], s1["iso_rmse_kpts"], "Event-date model beats ISO-week grid decisively"),
        ("F1b: Harmonic/Fourier Check", "2025-2026 10-day window summed RV RMSE (k var-pts)", s1["golden_rmse_kpts"], s1["fourier_rmse_kpts"], "Event-date model beats K=8 Fourier seasonality"),
        ("F2: High-|S| Constituent Skew", "2025-2026 |S| > 60 bps constituent RMSE (bps)", s2["hi_s_golden_rmse_bps"], s2["hi_s_pooled_rmse_bps"], "Dealer-gamma interaction eliminates pooled cancellation"),
        ("F3: Multi-Consumer Outage Loss", "2026 live outage-day 3-reader total loss RMSE (SGD k)", s3["golden_rmse_k"], s3["rct_only_rmse_k"], "Single-reader RCT misses 82% of outage drag"),
        ("F3b: Partial 2-Reader Check", "2026 live outage-day 3-reader total loss RMSE (SGD k)", s3["golden_rmse_k"], s3["r1_r2_rmse_k"], "Omitting T+1 CCP margin misses 46% of outage drag"),
    ]
    for idx, (nm, met, g_err, b_err, conc) in enumerate(f_rows):
        r = 6 + idx
        ws4.cell(row=r, column=1, value=nm)
        ws4.cell(row=r, column=2, value=met)
        ws4.cell(row=r, column=3, value=round(g_err, 4)).number_format = "0.000"
        ws4.cell(row=r, column=4, value=round(b_err, 4)).number_format = "0.000"
        ws4.cell(row=r, column=5, value=f"=D{r}/C{r}").number_format = '0.00"x"'
        ws4.cell(row=r, column=6, value=conc)
        for c in range(1, 7):
            ws4.cell(row=r, column=c).border = BOX

    ws4.cell(row=13, column=1, value="Cross-Estimator Stability Summary").font = Font(bold=True, size=11, color=NAVY)
    _style_tbl_hdr(ws4, 14, ["Metric", "Result", "Notes"])
    st_rows = [
        ("Cross-Specification Grid Tested (14 x 14 x 14)", f"{fig['cartesian']['flips']} flips / {fig['cartesian']['total_combinations']} combos", "All 2,744 defensible specification combinations select Harbour Dispersion Overlay"),
        ("Minimum Clearance Over Nearest Runner-Up (SGD M)", round(fig["cartesian"]["min_margin_sgd_m"], 4), "Minimum margin across all 2,744 specifications (> 3.5x max spread)"),
        ("Unadjusted Baseline Comparison (All 3 Omissions)", fig["shortcuts"]["reflex_winner"], "Misses Harbour Dispersion Overlay (places Harbour #5 at SGD 14.11M)"),
        ("ISO-Week Variance Alternative Winner", fig["shortcuts"]["drop_s1_winner"], "ISO-week grid misprices 2027 floating event windows"),
        ("Pooled / No-Gamma Skew Alternative Winner", fig["shortcuts"]["drop_s2_winner"], "Pooled/no-gamma model misses Q4 2026 dealer gamma tilt"),
        ("Pilot-Only Outage Alternative Winner", fig["shortcuts"]["drop_s3_winner"], "Single-desk pilot misses Delta-Hedging and T+1 CCP margin"),
    ]
    for idx, (k, v, n) in enumerate(st_rows):
        r = 15 + idx
        ws4.cell(row=r, column=1, value=k)
        c2 = ws4.cell(row=r, column=2, value=v)
        if isinstance(v, float):
            c2.number_format = "+#,##0.000"
        ws4.cell(row=r, column=3, value=n)
        for c in range(1, 4):
            ws4.cell(row=r, column=c).border = BOX

    # =========================================================================
    # TAB 6: Terms_And_Inputs (Filed Constants & Sleeve Weight Matrix)
    # =========================================================================
    ws5 = wb.create_sheet("Terms_And_Inputs")
    ws5.cell(row=1, column=1, value="Telok Ayer Endowment Foundation - Filed Mandate Parameters & Market Strip").font = Font(name="Calibri", size=12, bold=True, color=NAVY)
    ws5.cell(row=2, column=1, value="Endowment Notional Base (SGD M)")
    ws5.cell(row=2, column=2, value=fig["endowment_notional_sgd_m"]).number_format = "#,##0.0"
    ws5.cell(row=3, column=1, value="31 Dec 2026 Closing 2027 Forward Rate Carry Spread (bps)")
    ws5.cell(row=3, column=2, value=s2["S_fwd_2027"]).number_format = "0.0"
    ws5.cell(row=4, column=1, value="31 Dec 2026 Closing 2027 Forward Asia Equity VIX")
    ws5.cell(row=4, column=2, value=s2["V_fwd_2027"]).number_format = "0.0"

    # Binding proposals table in Rows 4? Wait: put header on Row 4 col D? No, keep Rows 5-9 clean for formulas!
    # Above formulas reference Terms_And_Inputs!B5:F9 (mandate name col B, fixed fee col D, var mult col E, feed tier col F)
    # Let's place header on Row 4 starting at col D? Wait: Row 4 col A/B holds V_fwd! Put proposals table cleanly starting Row 4?
    # Better: shift V_fwd to Row 3 col D/E so Row 4 is full table header A4:F4 and Rows 5-9 are exact!
    ws5.cell(row=3, column=4, value="31 Dec 2026 Closing 2027 Forward Asia VIX")
    ws5.cell(row=3, column=5, value=s2["V_fwd_2027"]).number_format = "0.0"
    # Fix ws2 reference to V_fwd: point ws2!B5 to Terms_And_Inputs!E3!
    ws2["B5"].value = "=Terms_And_Inputs!E3"
    ws5.cell(row=4, column=1, value=None)
    ws5.cell(row=4, column=2, value=None)

    _style_tbl_hdr(ws5, 4, ["Rank Order", "Mandate Proposal", "Status", "Fixed Fee (SGD M)", "Variance Notional Mult", "Designated Feed Tier"])
    for idx, m in enumerate(mandates):
        r = 5 + idx
        ws5.cell(row=r, column=1, value=idx + 1)
        ws5.cell(row=r, column=2, value=m)
        ws5.cell(row=r, column=3, value="BINDING_DEC_2026")
        ws5.cell(row=r, column=4, value=mdata[m]["fixed_fee_sgd_m"]).number_format = "#,##0.00"
        ws5.cell(row=r, column=5, value=mdata[m]["var_notional_mult"]).number_format = "0.000"
        ws5.cell(row=r, column=6, value=mdata[m]["designated_feed_tier"])
        for c in range(1, 7):
            ws5.cell(row=r, column=c).border = BOX

    # Sleeve Weights Matrix (Header Row 13, Rows 14-21 matching Skew_Basis_Model SUMPRODUCT!)
    ws5.cell(row=12, column=1, value="Contracted 2027 Equity Sleeve Weights (from dealer_overlay_proposals.xlsx)").font = Font(bold=True, color=NAVY)
    _style_tbl_hdr(ws5, 13, ["Equity Sleeve"] + mandates)
    wb_p = openpyxl.load_workbook(os.path.join(TASK_DIR, "target", "dealer_overlay_proposals.xlsx"), data_only=True)
    ws_sw = wb_p["Sleeve_Weights"]
    h_sw = [c.value for c in ws_sw[1]]
    sw_map = {}
    for row in ws_sw.iter_rows(min_row=2):
        rr = dict(zip(h_sw, [c.value for c in row]))
        sw_map[(rr["mandate_name"], rr["sleeve_name"])] = float(rr["contracted_weight_2027"])
    for idx, sl in enumerate(sleeves):
        r = 14 + idx
        ws5.cell(row=r, column=1, value=sl).border = BOX
        for j, m in enumerate(mandates):
            c = ws5.cell(row=r, column=2 + j, value=sw_map[(m, sl)])
            c.number_format = "0.0%"
            c.border = BOX
    ws5.cell(row=22, column=1, value="Total Sleeve Weight").font = Font(bold=True)
    for j in range(len(mandates)):
        cl = get_column_letter(2 + j)
        c = ws5.cell(row=22, column=2 + j, value=f"=SUM({cl}14:{cl}21)")
        c.number_format = "0.0%"
        c.font = Font(bold=True)
        c.border = TOT_BORDER

    # Auto-fit column widths across all 6 sheets
    for ws in wb.worksheets:
        for col in ws.columns:
            col_let = get_column_letter(col[0].column)
            mx = 0
            for cell in col:
                val = str(cell.value or "")
                if val.startswith("="):
                    mx = max(mx, 14)
                else:
                    mx = max(mx, min(len(val), 46))
            ws.column_dimensions[col_let].width = max(mx + 3, 12)

    wb.save(out_path)
    _recalc_with_calc(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Chandani Garg",
        last_by="Chandani Garg",
        created="2026-12-31T11:05:00Z",
        modified="2026-12-31T12:15:00Z",
        title="Telok Ayer Endowment Foundation 2027 Volatility-Overlay Cost Model",
        excel=True,
        company="Telok Ayer Endowment Foundation",
    )


def _make_charts(fig, tmp_dir):
    mandates = fig["ranking"]
    mdata = fig["mandates"]
    short_names = [m.split()[0] for m in mandates]

    # Chart 1: Stacked cost breakdown across all 5 mandates
    p1 = os.path.join(tmp_dir, "chart_ranking.png")
    fig1, ax = plt.subplots(figsize=(6.8, 3.6), dpi=180)
    x = np.arange(len(mandates))
    f_fee = np.array([mdata[m]["fixed_fee_sgd_m"] for m in mandates])
    v_car = np.array([mdata[m]["var_carry_2027_sgd_m"] for m in mandates])
    s_bas = np.array([mdata[m]["skew_basis_2027_sgd_m"] for m in mandates])
    f_drg = np.array([mdata[m]["feed_drag_2027_sgd_m"] for m in mandates])
    ax.bar(x, f_fee, width=0.56, label="Fixed Fee", color="#1B365D")
    ax.bar(x, v_car, width=0.56, bottom=f_fee, label="Variance-Carry", color="#2B6CB0")
    ax.bar(x, s_bas, width=0.56, bottom=f_fee + v_car, label="Forward Skew-Basis", color="#2C7A7B")
    ax.bar(x, f_drg, width=0.56, bottom=f_fee + v_car + s_bas, label="Feed-Interruption", color="#C05621")
    tots = f_fee + v_car + s_bas + f_drg
    for i, tv in enumerate(tots):
        ax.text(i, tv + 0.25, f"SGD {tv:.2f}M", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#111827")
    ax.set_xticks(x)
    ax.set_xticklabels(short_names, fontsize=9)
    ax.set_ylabel("Projected 2027 Cost (SGD M)", fontsize=9)
    ax.set_ylim(0, max(tots) + 2.2)
    ax.legend(frameon=False, fontsize=8, ncol=2, loc="upper left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    fig1.tight_layout()
    fig1.savefig(p1)
    plt.close(fig1)

    # Chart 2: Event-Date vs ISO-Week Grid
    p2 = os.path.join(tmp_dir, "chart_step1.png")
    fig2, ax = plt.subplots(figsize=(6.4, 3.4), dpi=180)
    w_bar = 0.35
    g1 = [mdata[m]["var_carry_2027_sgd_m"] for m in mandates]
    iso1 = [mdata[m]["var_carry_iso_shortcut"] for m in mandates]
    ax.bar(x - w_bar / 2, g1, width=w_bar, label="Event-Date Anchored Model", color="#1B365D")
    ax.bar(x + w_bar / 2, iso1, width=w_bar, label="ISO-Week Grid (Unadjusted)", color="#CBD5E1", edgecolor="#64748B")
    for i in range(len(mandates)):
        ax.text(i - w_bar / 2, g1[i] + 0.12, f"{g1[i]:.2f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold")
        ax.text(i + w_bar / 2, iso1[i] + 0.12, f"{iso1[i]:.2f}", ha="center", va="bottom", fontsize=7.5, color="#475569")
    ax.set_xticks(x)
    ax.set_xticklabels(short_names, fontsize=9)
    ax.set_ylabel("2027 VarCarry (SGD M)", fontsize=9)
    ax.set_ylim(0, 6.8)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    fig2.tight_layout()
    fig2.savefig(p2)
    plt.close(fig2)

    # Chart 3: Dealer-Gamma Signed vs Pooled No-Gamma
    p3 = os.path.join(tmp_dir, "chart_step2.png")
    fig3, ax = plt.subplots(figsize=(6.4, 3.4), dpi=180)
    g2 = [mdata[m]["skew_basis_2027_sgd_m"] for m in mandates]
    pol2 = [mdata[m]["skew_basis_pooled_shortcut"] for m in mandates]
    ax.bar(x - w_bar / 2, g2, width=w_bar, label="Dealer-Gamma Signed Model", color="#2C7A7B")
    ax.bar(x + w_bar / 2, pol2, width=w_bar, label="Pooled / No-Gamma Panel", color="#CBD5E1", edgecolor="#64748B")
    for i in range(len(mandates)):
        ax.text(i - w_bar / 2, g2[i] + 0.14, f"{g2[i]:.2f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold")
        ax.text(i + w_bar / 2, pol2[i] + 0.14, f"{pol2[i]:.2f}", ha="center", va="bottom", fontsize=7.5, color="#475569")
    ax.set_xticks(x)
    ax.set_xticklabels(short_names, fontsize=9)
    ax.set_ylabel("2027 SkewBasis (SGD M)", fontsize=9)
    ax.set_ylim(0, 8.2)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    fig3.tight_layout()
    fig3.savefig(p3)
    plt.close(fig3)

    # Chart 4: Step 3 Three-Consumer Feed Interruption Cost
    p4 = os.path.join(tmp_dir, "chart_step3.png")
    fig4, ax = plt.subplots(figsize=(6.4, 3.4), dpi=180)
    s3 = fig["step3"]
    hrs = np.array([s3["ann_hrs_3y"][mdata[m]["designated_feed_tier"]] for m in mandates])
    c_r1 = hrs * s3["r1_rct_k_hr"] / 1000.0
    c_r2 = hrs * s3["r2_sess_k_hr"] / 1000.0
    c_r3 = hrs * s3["r3_t1_k_hr"] / 1000.0
    ax.bar(x, c_r1, width=0.52, label="R1: Collar-Roll (RCT)", color="#4A5568")
    ax.bar(x, c_r2, width=0.52, bottom=c_r1, label="R2: Intraday Delta-Hedging", color="#DD6B20")
    ax.bar(x, c_r3, width=0.52, bottom=c_r1 + c_r2, label="R3: T+1 CCP Margin Add-On", color="#9B2C2C")
    for i, tv in enumerate(c_r1 + c_r2 + c_r3):
        ax.text(i, tv + 0.18, f"{tv:.2f}M", ha="center", va="bottom", fontsize=8, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(short_names, fontsize=9)
    ax.set_ylabel("2027 FeedDrag (SGD M)", fontsize=9)
    ax.set_ylim(0, 10.2)
    ax.legend(frameon=False, fontsize=8.2, loc="upper right")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    fig4.tight_layout()
    fig4.savefig(p4)
    plt.close(fig4)

    return p1, p2, p3, p4


def _build_deck(fig, out_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    C_NAVY = RGBColor(0x1B, 0x36, 0x5D)
    C_TEAL = RGBColor(0x1F, 0x6F, 0x78)
    C_DARK = RGBColor(0x1E, 0x29, 0x3B)
    C_MUTED = RGBColor(0x47, 0x55, 0x69)
    C_LIGHT = RGBColor(0xF1, 0xF5, 0xF9)
    C_GREEN = RGBColor(0x13, 0x73, 0x33)
    C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

    def _header(slide, title, subtitle):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.08))
        bar.fill.solid()
        bar.fill.fore_color.rgb = C_NAVY
        bar.line.fill.background()
        bar.shadow.inherit = False
        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(12.25), Inches(0.86))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = "Calibri"
        p.font.size = Pt(19)
        p.font.bold = True
        p.font.color.rgb = C_WHITE
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.name = "Calibri"
        p2.font.size = Pt(10.5)
        p2.space_before = Pt(4)
        p2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    def _bullets(slide, left, top, width, height, heading, items):
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        box.adjustments[0] = 0.03
        box.fill.solid()
        box.fill.fore_color.rgb = C_LIGHT
        box.line.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
        box.shadow.inherit = False
        tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.14), Inches(width - 0.36), Inches(height - 0.28))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = heading
        p0.font.name = "Calibri"
        p0.font.size = Pt(13)
        p0.font.bold = True
        p0.font.color.rgb = C_NAVY
        for txt in items:
            p = tf.add_paragraph()
            p.text = "- " + txt
            p.font.name = "Calibri"
            p.font.size = Pt(10.8)
            p.font.color.rgb = C_DARK
            p.space_before = Pt(6)

    mandates = fig["ranking"]
    mdata = fig["mandates"]
    s1 = fig["step1"]
    s2 = fig["step2"]
    s3 = fig["step3"]
    win = fig["recommended_mandate"]

    with tempfile.TemporaryDirectory(prefix="charts_ag1_") as tmp:
        p1, p2, p3, p4 = _make_charts(fig, tmp)

        # SLIDE 1: Executive Recommendation & Ranking
        sl1 = prs.slides.add_slide(blank)
        _header(
            sl1,
            "Recommendation: Award Harbour Dispersion Overlay for 2027",
            "Telok Ayer Endowment Foundation  |  SGD 480M Equity Volatility-Overlay Renewal  |  Archives Closed 31 Dec 2026",
        )
        # KPI Strip
        kpis = [
            ("Recommended Mandate", "Harbour Dispersion", "Lowest 2027 total economic cost"),
            ("Projected 2027 Cost", f"SGD {mdata[win]['total_cost_2027_sgd_m']:.2f}M", f"{mdata[win]['total_cost_bps']:.1f} bps of SGD 480M NAV"),
            ("Savings vs #2 Proposal", f"SGD {fig['golden_margin_sgd_m']:.2f}M", f"Ahead of {fig['runner_up_mandate']}"),
            ("Robustness Audit", f"0 / {fig['cartesian']['total_combinations']} Flips", f"Min clearance +SGD {fig['cartesian']['min_margin_sgd_m']:.2f}M"),
        ]
        for i, (lbl, val, sub) in enumerate(kpis):
            card = sl1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55 + i * 3.12), Inches(1.25), Inches(2.92), Inches(1.15))
            card.adjustments[0] = 0.05
            card.fill.solid()
            card.fill.fore_color.rgb = RGBColor(0xE6, 0xF4, 0xEA) if i == 0 else C_LIGHT
            card.line.color.rgb = C_GREEN if i == 0 else RGBColor(0xCB, 0xD5, 0xE1)
            card.shadow.inherit = False
            tb = sl1.shapes.add_textbox(Inches(0.68 + i * 3.12), Inches(1.33), Inches(2.68), Inches(1.0))
            tf = tb.text_frame
            tf.word_wrap = True
            t0 = tf.paragraphs[0]
            t0.text = lbl
            t0.font.size = Pt(9.5)
            t0.font.bold = True
            t0.font.color.rgb = C_MUTED
            t1 = tf.add_paragraph()
            t1.text = val
            t1.font.size = Pt(17)
            t1.font.bold = True
            t1.font.color.rgb = C_GREEN if i == 0 else C_NAVY
            t2 = tf.add_paragraph()
            t2.text = sub
            t2.font.size = Pt(9)
            t2.font.color.rgb = C_DARK

        sl1.shapes.add_picture(p1, Inches(0.55), Inches(2.60), width=Inches(7.35))
        _bullets(
            sl1,
            8.10,
            2.60,
            4.68,
            4.35,
            "Full 5-Mandate Cost Summary & Key Drivers",
            [
                f"#1 Harbour Dispersion Overlay (SGD {mdata[win]['total_cost_2027_sgd_m']:.2f}M): Fixed 4.95M + VarCarry {mdata[win]['var_carry_2027_sgd_m']:.2f}M + SkewBasis {mdata[win]['skew_basis_2027_sgd_m']:.2f}M + FeedDrag {mdata[win]['feed_drag_2027_sgd_m']:.2f}M.",
                f"#2 Equatorial Dynamic Corridor (SGD {mdata['Equatorial Dynamic Corridor']['total_cost_2027_sgd_m']:.2f}M): low fixed fee offset by SGD {mdata['Equatorial Dynamic Corridor']['feed_drag_2027_sgd_m']:.2f}M multi-consumer outage drag.",
                f"#3 Shenton Tail Protector (SGD {mdata['Shenton Tail Protector']['total_cost_2027_sgd_m']:.2f}M): balanced profile with lowest outage drag (SGD 0.73M) but higher fixed fee and neutral skew.",
                f"#4 Straits Calendar Collar (SGD {mdata['Straits Calendar Collar']['total_cost_2027_sgd_m']:.2f}M) & #5 Marina Variance Shield (SGD {mdata['Marina Variance Shield']['total_cost_2027_sgd_m']:.2f}M): penalized by floating 2027 jump windows and short-gamma skew.",
                "Withdrawn Oct 2026 RFP bid (Keppel Legacy Collar) and non-derivatives foundation records excluded.",
            ],
        )

        # SLIDE 2: Variance-Carry Forecast
        sl2 = prs.slides.add_slide(blank)
        _header(
            sl2,
            "Contracted Variance-Carry: Event-Date Windows Reverse Calendar-Grid Rankings",
            "Floating Lunar New Year, MAS policy statements, and semi-annual index rebalances cross 2027 contract boundaries after 2026's 53-ISO-week year",
        )
        sl2.shapes.add_picture(p2, Inches(0.55), Inches(1.40), width=Inches(7.2))
        _bullets(
            sl2,
            7.95,
            1.40,
            4.83,
            5.45,
            "2027 Contracted Variance-Carry Findings",
            [
                "Empirical screening of 9 ASEAN calendar milestones cleanly separates 3 active jump events (MAS MPS t=152.9, Index Rebalance t=147.3, Lunar New Year t=112.4) from 6 routine zero-jump dates (|t| <= 0.7).",
                "2026's 53-ISO-week rollover plus floating 2027 event dates place all 5 active jumps inside Straits Calendar Collar's exact 2027 coverage dates (SGD 5.69M vs ISO-week 2.48M).",
                "Harbour Dispersion Overlay covers historical ISO-week hotspots that contain zero active jump events in 2027 (SGD 2.10M vs ISO-week 5.01M).",
                f"2025-2026 held-out 10-day contract-window RMSE: {s1['golden_rmse_kpts']:.3f} vs ISO-week {s1['iso_rmse_kpts']:.3f} ({s1['ratio_iso']:.2f}x) and Fourier K=8 {s1['fourier_rmse_kpts']:.3f} ({s1['ratio_fourier']:.2f}x).",
                "All 14 date-anchored estimators (harmonic, bipower, HAR-RV-CJ, Huber, WLS, trimmed) agree within SGD 0.16M.",
            ],
        )

        # SLIDE 3: Dealer-Gamma Signed Forward Skew-Basis
        sl3 = prs.slides.add_slide(blank)
        _header(
            sl3,
            "Forward Skew Basis: Dealer-Gamma Sign Reversal Drives SGD 6.18M Spread",
            "Rotating 50/50 within-sleeve long/short gamma cancels pooled and sleeve-FE slopes to zero (t = -0.31) until constituent dealer gamma is linked",
        )
        sl3.shapes.add_picture(p3, Inches(0.55), Inches(1.40), width=Inches(7.2))
        _bullets(
            sl3,
            7.95,
            1.40,
            4.83,
            5.45,
            "2027 Forward Equity Skew-Basis Findings",
            [
                f"Conformed 23,040 clean constituent-date rows (240 duplicates dropped, {fig['hygiene']['basis_decimal_pct_converted']} DECIMAL_PCT rows scaled x10,000).",
                f"Without constituent dealer gamma, pooled rate-carry slope is statistically zero (t = {s2['pooled_S_tstat']:.2f}), and per-sleeve or static constituent panels remain attenuated by quarterly regime rotation.",
                f"Linking 3,840 quarterly dealer gamma balances identifies slope -{s2['beta_gamma_hat']:.4f} bps per (g * bps S), cutting 2025-2026 high-|S| RMSE from {s2['hi_s_pooled_rmse_bps']:.1f} to {s2['hi_s_golden_rmse_bps']:.1f} bps ({s2['ratio_pooled']:.2f}x).",
                "At Q4 2026 entering positioning and the 31 Dec 2026 forward strip (+128 bps, VIX 18.5), Harbour's long-gamma tilt nets SGD 0.86M vs Marina's short-gamma tilt at SGD 7.04M.",
                "All 14 gamma-signed specifications (Constituent FE, Huber, WLS, sign-only, quarterly panel) agree within SGD 0.23M.",
            ],
        )

        # SLIDE 4: Multi-Consumer Volatility-Surface Feed Outage Cost
        sl4 = prs.slides.add_slide(blank)
        _header(
            sl4,
            "Feed Interruptions: Full Endowment Cost Is 5.5x the Single-Desk Pilot",
            "The 2026 shadow pilot measured collar-roll execution alone; live outages simultaneously hit intraday delta-hedging and T+1 CCP variation margin",
        )
        sl4.shapes.add_picture(p4, Inches(0.55), Inches(1.40), width=Inches(7.2))
        _bullets(
            sl4,
            7.95,
            1.40,
            4.83,
            5.45,
            "Three-Consumer Market-Data Outage Findings",
            [
                f"Collar-roll desk: 2026 shadow pilot yields SGD {s3['r1_rct_k_hr']:.2f}k/hr, reconciled within 1.8% against natural production sessions ({s3['r1_nat_k_hr']:.2f}k/hr).",
                f"Automated Delta-Hedging: Matching 24,000 fills at exact (date, session, feed_tier) with vol*notional controls uncovers SGD {s3['r2_sess_k_hr']:.2f}k/hr excess slippage.",
                f"CCP Margin Optimizer: Aligning 2,250 T+1 morning margin calls to prior-business-day outages uncovers SGD {s3['r3_t1_k_hr']:.2f}k/hr (same-day alignment yields t = {s3['same_day_r3_tstat']:.2f}).",
                f"Combined endowment loss is SGD {s3['total_3reader_k_hr']:.2f}k/hr (5.5x pilot-only), lifting Equatorial Dynamic Corridor (94.9 h/yr) from SGD 1.55M to SGD 8.57M.",
                f"2026 held-out outage-day RMSE: SGD {s3['golden_rmse_k']:.1f}k vs pilot-only {s3['rct_only_rmse_k']:.1f}k ({s3['ratio_rct']:.2f}x).",
            ],
        )

        # SLIDE 5: Validation & Robustness Audit
        sl5 = prs.slides.add_slide(blank)
        _header(
            sl5,
            "Out-of-Sample Validation & 2,744-Specification Stability Audit",
            "Every defensible model specification affirms Harbour Dispersion Overlay; omitting any single pricing layer shifts the award to a suboptimal bid",
        )
        _bullets(
            sl5,
            0.55,
            1.35,
            5.95,
            5.55,
            "2025-2026 Held-Out Validation & Stress Tests",
            [
                f"Contract-Window Variance: RMSE {s1['golden_rmse_kpts']:.3f} vs ISO-week {s1['iso_rmse_kpts']:.3f} ({s1['ratio_iso']:.2f}x) and Fourier K=8 {s1['fourier_rmse_kpts']:.3f} ({s1['ratio_fourier']:.2f}x).",
                f"High-|S| Constituent Skew: RMSE {s2['hi_s_golden_rmse_bps']:.2f} vs pooled {s2['hi_s_pooled_rmse_bps']:.2f} bps ({s2['ratio_pooled']:.2f}x).",
                f"Endowment Outage-Day Loss: RMSE SGD {s3['golden_rmse_k']:.2f}k vs pilot-only {s3['rct_only_rmse_k']:.2f}k ({s3['ratio_rct']:.2f}x) and 2-consumer {s3['r1_r2_rmse_k']:.2f}k ({s3['ratio_r12']:.2f}x).",
                f"Cross-Specification Grid: 14 x 14 x 14 = {fig['cartesian']['total_combinations']} model combinations, 0 award changes, min clearance +SGD {fig['cartesian']['min_margin_sgd_m']:.3f}M.",
                "All +/-15% single-stream sensitivity stress tests preserve Harbour Dispersion Overlay at Rank #1.",
            ],
        )
        _bullets(
            sl5,
            6.80,
            1.35,
            5.98,
            5.55,
            "Award Impact of Unadjusted Pricing Simplifications",
            [
                f"Unadjusted Baseline (all 3 omissions): selects {fig['shortcuts']['reflex_winner']} (SGD {mdata['Equatorial Dynamic Corridor']['total_reflex_shortcut']:.2f}M) while ranking Harbour #5 (SGD {mdata[win]['total_reflex_shortcut']:.2f}M).",
                f"ISO-Week Variance Grid Only: selects {fig['shortcuts']['drop_s1_winner']} (SGD {fig['shortcuts']['drop_s1_totals']['Straits Calendar Collar']:.2f}M vs Harbour {fig['shortcuts']['drop_s1_totals'][win]:.2f}M).",
                f"Pooled / No-Gamma Skew Only: selects {fig['shortcuts']['drop_s2_winner']} (SGD {fig['shortcuts']['drop_s2_totals']['Marina Variance Shield']:.2f}M vs Harbour {fig['shortcuts']['drop_s2_totals'][win]:.2f}M).",
                f"Pilot-Only Outage Rate Only: selects {fig['shortcuts']['drop_s3_winner']} (SGD {fig['shortcuts']['drop_s3_totals']['Equatorial Dynamic Corridor']:.2f}M vs Harbour {fig['shortcuts']['drop_s3_totals'][win]:.2f}M).",
                f"Two-Consumer Rate Missing T+1 CCP: still selects {fig['shortcuts']['drop_s3_r12_winner']} (SGD {fig['shortcuts']['drop_s3_r12_totals']['Equatorial Dynamic Corridor']:.2f}M vs Harbour {fig['shortcuts']['drop_s3_r12_totals'][win]:.2f}M).",
            ],
        )

        # SLIDE 6: Execution & Governance Next Steps
        sl6 = prs.slides.add_slide(blank)
        _header(
            sl6,
            "2027 Award Execution & Risk Governance: Harbour Dispersion Overlay",
            "Implementation milestones, counterparty onboarding, and quarterly monitoring controls for the SGD 480.0M endowment",
        )
        _bullets(
            sl6,
            0.55,
            1.40,
            12.23,
            5.40,
            "Trustee Investment Committee Action Plan",
            [
                "Execute binding 2027 ISDA schedule with Straits Institutional Markets Pte Ltd for Harbour Dispersion Overlay (Fixed Structuring Fee SGD 4.95M; Variance Notional Multiplier 0.210; Dual-Feed Redundant market-data SLA).",
                "Lock contracted 2027 variance coverage windows explicitly on exact Singapore trading dates (avoiding floating Lunar New Year, MAS Monetary Policy Statement, and semi-annual index-rebalance jump dates).",
                "Monitor quarterly constituent dealer-gamma balances across the 8 equity sleeves at each quarter-end rebalance; flag any sleeve shifting more than 0.35 normalized gamma units toward short-gamma territory.",
                "Maintain automated session-level latency and T+1 CCP fallback margin-addon surveillance on Dual-Feed Redundant (budgeted 23.5 h/yr, SGD 2.12M); enforce vendor SLA escalation if rolling 90-day outages exceed 8 hours.",
                "Archive full linked workbook (telok_ayer_2027_overlay_cost_model.xlsx) with Trustee Secretariat ahead of the 1 January 2027 mandate effective date.",
            ],
        )

    prs.save(out_path)
    postprocess.normalize_pptx(
        out_path,
        creator="Chandani Garg",
        last_by="Chandani Garg",
        created="2026-12-31T12:30:00Z",
        modified="2026-12-31T13:20:00Z",
        title="Telok Ayer 2027 Volatility-Overlay Mandate Selection - Trustee IC Deck",
        company="Telok Ayer Endowment Foundation",
    )


def build_golden():
    fig = json.loads(open(FIGURES_PATH, "r", encoding="utf-8").read())
    if os.path.isdir(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)

    xlsx_path = os.path.join(GOLDEN_DIR, XLSX_NAME)
    pptx_path = os.path.join(GOLDEN_DIR, PPTX_NAME)
    _build_workbook(fig, xlsx_path)
    _build_deck(fig, pptx_path)

    # Distinct pre-renewal Asia/Singapore timestamps matching core.xml modified times
    t_x = dt.datetime(2026, 12, 31, 20, 15, 0, tzinfo=SGT).timestamp()
    t_p = dt.datetime(2026, 12, 31, 21, 20, 0, tzinfo=SGT).timestamp()
    os.utime(xlsx_path, (t_x, t_x))
    os.utime(pptx_path, (t_p, t_p))

    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, prefix="", zone="Asia/Singapore")
    print(f"Built golden deliverables cleanly: {XLSX_NAME}, {PPTX_NAME} -> golden.zip")


if __name__ == "__main__":
    build_golden()
