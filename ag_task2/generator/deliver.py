#!/usr/bin/env python3
"""Build golden deliverables for ag_task2 v4 (Estonia EMPDRO CY 2026):
  1. empdro_2026_dwelling_register_audit.xlsx (6 domain-native tabs, Calc-cached <v> formulas, BarChart)
  2. empdro_2026_census_certification_briefing.pptx (6-slide widescreen executive briefing deck, native tables & charts)
  3. ag_task2/golden.zip (deterministic archive with distinct Europe/Tallinn timestamps)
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
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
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

TLL = ZoneInfo("Europe/Tallinn")
ORG = "Estonian Municipal Population and Dwelling Register Office"


def _recalc_with_calc(xlsx_path):
    """Recalculate all Excel formulas via headless LibreOffice Calc and inject cached <v> values into openpyxl XML."""
    with tempfile.TemporaryDirectory(prefix="calc_ag2v4_") as tmp:
        res = subprocess.run(
            ["soffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp, xlsx_path],
            capture_output=True, text=True, check=True,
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


def _xl_styles():
    thin = Side(border_style="thin", color="CBD5E0")
    med = Side(border_style="medium", color="1B365D")
    return {
        "title": Font(name="Calibri", size=14, bold=True, color="1B365D"),
        "subtitle": Font(name="Calibri", size=10, italic=True, color="4A5568"),
        "sec": Font(name="Calibri", size=11, bold=True, color="1B365D"),
        "hdr_font": Font(name="Calibri", size=10, bold=True, color="FFFFFF"),
        "hdr_fill": PatternFill("solid", fgColor="1B365D"),
        "alert_fill": PatternFill("solid", fgColor="FCE8E6"),
        "ok_fill": PatternFill("solid", fgColor="E6F4EA"),
        "tot_fill": PatternFill("solid", fgColor="EDF2F7"),
        "body": Font(name="Calibri", size=10, color="1A202C"),
        "bold": Font(name="Calibri", size=10, bold=True, color="1A202C"),
        "border": Border(left=thin, right=thin, top=thin, bottom=thin),
        "tot_border": Border(top=med, bottom=med, left=thin, right=thin),
    }


def _style_table(ws, r1, r2, c1, c2, st, num_fmts=None):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            cell = ws.cell(r, c)
            if r == r1:
                cell.font = st["hdr_font"]
                cell.fill = st["hdr_fill"]
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            else:
                cell.font = st["body"]
                cell.border = st["border"]
                if num_fmts and c in num_fmts:
                    cell.number_format = num_fmts[c]
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    cell.alignment = Alignment(horizontal="left", vertical="center")


def _fit_cols(ws, min_w=13, max_w=34):
    for col in ws.columns:
        mx = 0
        for c in col:
            v = c.value
            if v is None:
                continue
            s = str(v)
            mx = max(mx, 14 if s.startswith("=") else len(s))
        ws.column_dimensions[col[0].column_letter].width = min(max(mx + 3, min_w), max_w)
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def _build_workbook(fig, out_path):
    wb = openpyxl.Workbook()
    st = _xl_styles()
    ctys = analysis.COUNTIES
    gc = fig["golden"]["counties"]
    dg = fig["diagnostics"]
    rv = fig["rivals"]
    cl = fig["cleaning"]
    cart = fig["cartesian"]
    rs = fig["route_summaries"]

    # ==================== TAB 1: Certification Summary ====================
    ws1 = wb.active
    ws1.title = "Certification Summary"
    ws1.views.sheetView[0].showGridLines = True
    ws1["A1"] = "Estonian Municipal Population and Dwelling Register Office (EMPDRO) | CY 2026 Dwelling Register Certification"
    ws1["A1"].font = st["title"]
    ws1["A2"] = (
        "Recommendation: Designate Harju Urban, Harju Rural, Tartu, and Saare for Mandatory Field Re-Enumeration "
        "(>= 10.00% inclusive); certify Ida-Viru, Parnu, Laane-Viru, and Viljandi for Direct Register Publication (< 10.00%)."
    )
    ws1["A2"].font = st["bold"]
    ws1["A3"] = (
        f"Ref: EMPDRO-CERT-2026-14 | Active Frame: {cl['active_dwellings_total_k']:.1f}k dwellings | "
        f"1,728-variant stability: {cart['flips']}/{cart['total_combos']} flips, min margin {cart['min_margin_pp']:.3f} pp"
    )
    ws1["A3"].font = st["subtitle"]

    hdr1 = [
        "County", "Occupied Dwellings (k)", "C1 Address Drift (%)", "C2 Tax Crossing (%)",
        "C3 Duplicate Cascades (%)", "Total Error Rate (%)", "Statutory Ceiling (%)",
        "Margin vs Ceiling (pp)", "CY 2026 Certification Call", "Primary Error Driver",
        "1,728-Variant Low (%)", "1,728-Variant High (%)",
    ]
    ws1.append([])
    ws1.append(hdr1)  # row 5
    for idx, c in enumerate(ctys):
        r = 6 + idx
        ws1.cell(r, 1, c)
        ws1.cell(r, 2, f"='Inputs & Scope'!B{r+6}")
        ws1.cell(r, 3, f"='Canvass Drift (C1)'!C{r}")
        ws1.cell(r, 4, f"='Tax Crossing (C2)'!C{r}")
        ws1.cell(r, 5, f"='Duplicate Cascades (C3)'!C{r}")
        ws1.cell(r, 6, f"=C{r}+D{r}+E{r}")
        ws1.cell(r, 7, "='Inputs & Scope'!$B$4")
        ws1.cell(r, 8, f"=F{r}-G{r}")
        ws1.cell(r, 9, f'=IF(F{r}>=G{r},"Mandatory Field Re-Enumeration","Direct Register Publication")')
        ws1.cell(r, 10, gc[c]["primary_driver"])
        ws1.cell(r, 11, gc[c]["total_band"][0])
        ws1.cell(r, 12, gc[c]["total_band"][1])

    _style_table(ws1, 5, 13, 1, 12, st, num_fmts={
        2: "#,##0.0", 3: "0.00", 4: "0.00", 5: "0.00", 6: "0.00",
        7: "0.00", 8: "+0.00;-0.00;0.00", 11: "0.00", 12: "0.00",
    })
    for idx, c in enumerate(ctys):
        r = 6 + idx
        is_re = gc[c]["designation"] == "Mandatory Field Re-Enumeration"
        ws1.cell(r, 9).fill = st["alert_fill"] if is_re else st["ok_fill"]
        ws1.cell(r, 9).font = st["bold"]

    # Row 14: Dwelling-weighted national summary
    ws1.cell(14, 1, "Estonia Dwelling-Weighted Summary")
    ws1.cell(14, 2, "=SUM(B6:B13)")
    ws1.cell(14, 3, "=SUMPRODUCT(B6:B13,C6:C13)/B14")
    ws1.cell(14, 4, "=SUMPRODUCT(B6:B13,D6:D13)/B14")
    ws1.cell(14, 5, "=SUMPRODUCT(B6:B13,E6:E13)/B14")
    ws1.cell(14, 6, "=C14+D14+E14")
    ws1.cell(14, 7, "='Inputs & Scope'!$B$4")
    ws1.cell(14, 8, "=F14-G14")
    ws1.cell(14, 9, '=COUNTIF(I6:I13,"Mandatory Field Re-Enumeration")&" Re-Enum / "&COUNTIF(I6:I13,"Direct Register Publication")&" Direct Pub"')
    ws1.cell(14, 10, "County-level threshold governs")
    ws1.cell(14, 11, "=MIN(K6:K13)")
    ws1.cell(14, 12, "=MAX(L6:L13)")
    for ci in range(1, 13):
        cell = ws1.cell(14, ci)
        cell.font = st["bold"]
        cell.fill = st["tot_fill"]
        cell.border = st["tot_border"]
        if ci == 2:
            cell.number_format = "#,##0.0"
        elif ci in (3, 4, 5, 6, 7, 11, 12):
            cell.number_format = "0.00"
        elif ci == 8:
            cell.number_format = "+0.00;-0.00;0.00"

    # Chart: County Total Error Rate vs Statutory 10.00% Ceiling
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "clustered"
    chart.title = "CY 2026 Total Register Error Rate (%) vs 10.00% Re-Enumeration Ceiling"
    chart.y_axis.title = "Error Rate (% of Dwellings)"
    chart.x_axis.title = "Statistical County"
    data_ref = Reference(ws1, min_col=6, max_col=7, min_row=5, max_row=13)
    cats_ref = Reference(ws1, min_col=1, min_row=6, max_row=13)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 21
    chart.height = 10.5
    ws1.add_chart(chart, "A16")
    _fit_cols(ws1)

    # ==================== TAB 2: Inputs & Scope ====================
    ws2 = wb.create_sheet("Inputs & Scope")
    ws2.views.sheetView[0].showGridLines = True
    ws2["A1"] = "Statutory Certification Parameters, Active Frame, and ETL Cleaning Ledger"
    ws2["A1"].font = st["title"]
    ws2["A3"] = "Parameter"
    ws2["B3"] = "Value"
    ws2["C3"] = "Governing Source"
    params = [
        ("Statutory Re-Enumeration Ceiling (%, inclusive)", 10.00, "Dwelling_Register_Certification_Notice_2026.pdf Sec 2.2"),
        ("Active 2026 Occupied Dwellings (thousands)", cl["active_dwellings_total_k"], "county_dwelling_frame_2026.xlsx (Active_2026_Frame)"),
        ("Superseded 2025 Preliminary Frame Rows Excluded", cl["prelim_frame_rows_excluded"], "county_dwelling_frame_2026.xlsx (Preliminary_2025_Frame)"),
        ("Canvass Audit Rows (Raw / Dedup / Replay Dups Removed)", f"{cl['s1_raw_rows']} / {cl['s1_dedup_rows']} / {cl['s1_dups_removed']}", "municipal_canvass_audit_history_2020_2026.csv"),
        ("Canvass Register Events (FULL_CANVASS / SPOT_CHECK)", f"{cl['s1_full_canvass_events']} / {cl['s1_spot_check_events']}", "municipal_field_canvass_register_2016_2026.csv"),
        ("Exemption Audit Rows (Raw / Dedup / Replay Dups Removed)", f"{cl['s2_raw_rows']} / {cl['s2_dedup_rows']} / {cl['s2_dups_removed']}", "dwelling_exemption_audits_2022_2026.csv"),
        ("Daily District Telemetry (Raw / Dedup / Dups Removed)", f"{cl['s3_raw_rows']} / {cl['s3_dedup_rows']} / {cl['s3_dups_removed']}", "daily_district_duplicate_telemetry_2022_2026.csv"),
        ("Certified Duplication Bulletins (2022-2026, 5-year horizon)", cl["s3_bulletin_count"], "duplication_incident_bulletins_2022_2026.csv"),
    ]
    for i, row in enumerate(params, start=4):
        for ci, val in enumerate(row, start=1):
            ws2.cell(i, ci, val)
    _style_table(ws2, 3, 11, 1, 3, st, num_fmts={2: "#,##0.00"})

    # Active 2026 county frame rows 12-19 (linked by Certification Summary row 6..13 -> row r+6!)
    ws2["A11"] = "County"  # Wait! Row 11 is last param above; put county frame at rows 12..19 with header on row 11?
    # Let's avoid overwriting row 11! Shift county frame header to row 11 -> wait params has 8 items (rows 4..11)!
    # Let's check: in Tab 1 row r=6..13 links to 'Inputs & Scope'!B{r+6} -> B12..B19!
    # Wait: params occupied rows 4..11, so if header is row 13, rows are 14..21! Let's fix Tab 1 link cleanly or trim params to 7 rows (4..10) so header is row 11 and counties are rows 12..19!
    # Trimming params to 7 rows (4..10) keeps rows 12..19 exact! Let's rewrite rows 3..19 cleanly:
    for r in range(3, 22):
        for c in range(1, 5):
            ws2.cell(r, c, None)
    ws2["A3"], ws2["B3"], ws2["C3"] = "Parameter", "Value", "Governing Source"
    params7 = [
        ("Statutory Re-Enumeration Ceiling (%, inclusive)", 10.00, "Dwelling_Register_Certification_Notice_2026.pdf Sec 2"),
        ("Superseded 2025 Preliminary Frame Rows Excluded", cl["prelim_frame_rows_excluded"], "county_dwelling_frame_2026.xlsx (Preliminary_2025_Frame)"),
        ("Canvass Audits Dedup / Dups Removed (ISO / Estonian dates)", f"{cl['s1_dedup_rows']} / {cl['s1_dups_removed']} ({cl['s1_iso_dates']} / {cl['s1_estonian_dates']})", "municipal_canvass_audit_history_2020_2026.csv"),
        ("Canvass Register Events (FULL_CANVASS resets / SPOT_CHECK desk)", f"{cl['s1_full_canvass_events']} / {cl['s1_spot_check_events']}", "municipal_field_canvass_register_2016_2026.csv"),
        ("Exemption Audits Dedup / Dups Removed (2026 roll parcels)", f"{cl['s2_dedup_rows']} / {cl['s2_dups_removed']} ({cl['s2_roll_rows']} roll)", "dwelling_exemption_audits_2022_2026.csv"),
        ("Daily Telemetry Dedup / Dups Removed (40 districts x 1,825 d)", f"{cl['s3_dedup_rows']} / {cl['s3_dups_removed']}", "daily_district_duplicate_telemetry_2022_2026.csv"),
        ("Certified Duplication Bulletins (5-year archive 2022-2026)", cl["s3_bulletin_count"], "duplication_incident_bulletins_2022_2026.csv"),
    ]
    for i, row in enumerate(params7, start=4):
        for ci, val in enumerate(row, start=1):
            ws2.cell(i, ci, val)
    _style_table(ws2, 3, 10, 1, 3, st, num_fmts={2: "#,##0.00"})
    ws2.cell(4, 2).number_format = "0.00"
    ws2.cell(5, 2).number_format = "0"
    ws2.cell(10, 2).number_format = "0"

    ws2["A11"], ws2["B11"], ws2["C11"], ws2["D11"] = "County", "Active 2026 Dwellings (k)", "Municipalities", "Tax / Registry Districts"
    for idx, c in enumerate(ctys):
        rr = 12 + idx
        ws2.cell(rr, 1, c)
        ws2.cell(rr, 2, fig["dwellings_k"][c])
        ws2.cell(rr, 3, 12)
        ws2.cell(rr, 4, "15 tax / 5 registry")
    _style_table(ws2, 11, 19, 1, 4, st, num_fmts={2: "#,##0.0", 3: "0"})
    ws2.cell(20, 1, "Estonia Total")
    ws2.cell(20, 2, "=SUM(B12:B19)")
    ws2.cell(20, 3, "=SUM(C12:C19)")
    ws2.cell(20, 4, "120 tax / 40 registry")
    for ci in range(1, 5):
        ws2.cell(20, ci).font = st["bold"]
        ws2.cell(20, ci).fill = st["tot_fill"]
        ws2.cell(20, ci).border = st["tot_border"]
    ws2.cell(20, 2).number_format = "#,##0.0"
    ws2.cell(20, 3).number_format = "0"
    _fit_cols(ws2, max_w=46)

    # ==================== TAB 3: Canvass Drift (C1) ====================
    ws3 = wb.create_sheet("Canvass Drift (C1)")
    ws3.views.sheetView[0].showGridLines = True
    ws3["A1"] = "Step 1: Nonlinear Canvass-Cycle Address-Frame Drift (C1, % at 31 December 2026)"
    ws3["A1"].font = st["title"]
    ws3["A2"] = (
        f"Collapsed linear OLS intercepts B_ols pooled = {dg['s1']['b0_pool']:.3f}% (homogeneity chi2/df = {dg['s1']['chi2_per_df']:.3f}), "
        f"refuted by quadratic t(q^2) min |t| = {dg['s1']['q2_min_abs_t']:.1f} and 2026 held-out RMSE {dg['s1']['rmse_2026_nl']:.3f} vs {dg['s1']['rmse_2026_lin']:.3f} pp."
    )
    ws3["A2"].font = st["subtitle"]
    hdr3 = [
        "County", "Year-End Phase q(2026-12-31)", "Golden Nonlinear C1 (%)", "12-Variant Low (%)",
        "12-Variant High (%)", "Linear OLS Intercept B_ols (%)", "Quadratic t(q^2)",
        "Rival: Linear Pooled (%)", "Rival: County Mean (%)", "Nonlinear Minus Linear (pp)",
    ]
    for ci, h in enumerate(hdr3, 1):
        ws3.cell(5, ci, h)
    for idx, c in enumerate(ctys):
        r = 6 + idx
        ws3.cell(r, 1, c)
        ws3.cell(r, 2, dg["s1"]["q26_county"][c])
        ws3.cell(r, 3, gc[c]["c1_pct"])
        ws3.cell(r, 4, gc[c]["c1_band"][0])
        ws3.cell(r, 5, gc[c]["c1_band"][1])
        ws3.cell(r, 6, dg["s1"]["lin_b0"][c])
        ws3.cell(r, 7, dg["s1"]["q2_tstats"][c])
        ws3.cell(r, 8, rv["s1"]["linear_ols_pooled_floor"][c])
        ws3.cell(r, 9, rv["s1"]["mean_only"][c])
        ws3.cell(r, 10, f"=C{r}-H{r}")
    _style_table(ws3, 5, 13, 1, 10, st, num_fmts={
        2: "0.000", 3: "0.00", 4: "0.00", 5: "0.00", 6: "0.000",
        7: "+0.0;-0.0;0.0", 8: "0.00", 9: "0.00", 10: "+0.00;-0.00;0.00",
    })
    _fit_cols(ws3)

    # ==================== TAB 4: Tax Crossing (C2) ====================
    ws4 = wb.create_sheet("Tax Crossing (C2)")
    ws4.views.sheetView[0].showGridLines = True
    ws4["A1"] = "Step 2: Additive Municipal Tax-Exemption Crossing Misclassification (C2, % on 2026 Roll)"
    ws4["A1"].font = st["title"]
    ws4["A2"] = (
        f"Fitted additive step delta_0 = {dg['s2']['delta0_pp']:.3f} pp + {dg['s2']['delta1_pp_per_10k']:.3f} pp/10k excess; "
        f"2026 RMSE linear {dg['s2']['rmse_26_add_pp']:.3f} vs Poisson {dg['s2']['rmse_26_pois_pp']:.3f} / Log-OLS {dg['s2']['rmse_26_lols_pp']:.3f} pp "
        f"and log-space {dg['s2']['rmse_26_add_log']:.4f} vs {dg['s2']['rmse_26_lols_log']:.4f}; additive jump {dg['s2']['add_jump_min']:.2f}-{dg['s2']['add_jump_max']:.2f} pp vs {dg['s2']['log_ratio_collapse_x']:.2f}x log-ratio collapse."
    )
    ws4["A2"].font = st["subtitle"]
    hdr4 = [
        "County", "2026 Roll Above Cap (%)", "Golden Additive C2 (%)", "12-Variant Low (%)",
        "12-Variant High (%)", "Local Additive Jump (pp)", "Local Log-Ratio Jump",
        "Rival: Poisson Log-Link (%)", "Rival: Log-OLS (%)", "Rival: Smooth V No Cap (%)",
        "Additive Minus Poisson (pp)",
    ]
    for ci, h in enumerate(hdr4, 1):
        ws4.cell(5, ci, h)
    for idx, c in enumerate(ctys):
        r = 6 + idx
        cj = dg["s2"]["county_jumps"][c]
        ws4.cell(r, 1, c)
        ws4.cell(r, 2, dg["s2"]["roll_cross_share_pct"][c] / 100.0)
        ws4.cell(r, 3, gc[c]["c2_pct"])
        ws4.cell(r, 4, gc[c]["c2_band"][0])
        ws4.cell(r, 5, gc[c]["c2_band"][1])
        ws4.cell(r, 6, cj["add_jump_pp"])
        ws4.cell(r, 7, cj["log_ratio"])
        ws4.cell(r, 8, rv["s2"]["poisson_loglink_crossing"][c])
        ws4.cell(r, 9, rv["s2"]["log_ols_crossing"][c])
        ws4.cell(r, 10, rv["s2"]["smooth_v_no_cap"][c])
        ws4.cell(r, 11, f"=C{r}-H{r}")
    _style_table(ws4, 5, 13, 1, 11, st, num_fmts={
        2: "0.0%", 3: "0.00", 4: "0.00", 5: "0.00", 6: "0.00",
        7: "0.00", 8: "0.00", 9: "0.00", 10: "0.00", 11: "+0.00;-0.00;0.00",
    })
    _fit_cols(ws4)

    # ==================== TAB 5: Duplicate Cascades (C3) ====================
    ws5 = wb.create_sheet("Duplicate Cascades (C3)")
    ws5.views.sheetView[0].showGridLines = True
    ws5["A1"] = "Step 3: Synoptic-Stripped Inter-County Duplicate-Registration Cascade Attribution (C3, % annual)"
    ws5["A1"].font = st["title"]
    ws5["A2"] = (
        f"Shared synoptic wave SD = {dg['s3']['synoptic_wave_sd_10k']:.2f}/10k; lag-3 CCF Saare->Ida-Viru = +{dg['s3']['ccf_saare_to_idaviru_lag3']:.3f} "
        f"vs reverse +{dg['s3']['ccf_idaviru_to_saare_lag3']:.3f} (asym +{dg['s3']['ccf_asym']:.3f}); "
        f"{dg['s3']['cascades_saare_to_idaviru']} Saare->Ida-Viru and {dg['s3']['cascades_laaneviru_to_harjuurban']} Laane-Viru->Harju Urban cascades re-attributed."
    )
    ws5["A2"].font = st["subtitle"]
    hdr5 = [
        "County", "Quiet-Day MAD Floor (/10k)", "Golden Origin C3 (%)", "12-Variant Low (%)",
        "12-Variant High (%)", "Rival: Formal Bulletins (%)", "Rival: Raw 15/10k Cutoff (%)",
        "Rival: Peak Residual Unstd (%)", "Origin Minus Bulletins (pp)",
    ]
    for ci, h in enumerate(hdr5, 1):
        ws5.cell(5, ci, h)
    for idx, c in enumerate(ctys):
        r = 6 + idx
        ws5.cell(r, 1, c)
        ws5.cell(r, 2, dg["s3"]["quiet_mad_est"][c])
        ws5.cell(r, 3, gc[c]["c3_pct"])
        ws5.cell(r, 4, gc[c]["c3_band"][0])
        ws5.cell(r, 5, gc[c]["c3_band"][1])
        ws5.cell(r, 6, rv["s3"]["alert_log_primary"][c])
        ws5.cell(r, 7, rv["s3"]["raw_threshold_15_no_z"][c])
        ws5.cell(r, 8, rv["s3"]["peak_residual_unstd"][c])
        ws5.cell(r, 9, f"=C{r}-F{r}")
    _style_table(ws5, 5, 13, 1, 9, st, num_fmts={
        2: "0.00", 3: "0.00", 4: "0.00", 5: "0.00", 6: "0.00",
        7: "0.00", 8: "0.00", 9: "+0.00;-0.00;0.00",
    })
    _fit_cols(ws5)

    # ==================== TAB 6: Robustness & Routes ====================
    ws6 = wb.create_sheet("Robustness & Routes")
    ws6.views.sheetView[0].showGridLines = True
    ws6["A1"] = "1,728-Variant Cartesian Stability & Analytical Route Comparison"
    ws6["A1"].font = st["title"]
    ws6["A2"] = (
        f"Full 12x12x12 = {cart['total_combos']} combinations yield {cart['flips']} flips (min margin {cart['min_margin_pp']:.3f} pp); "
        f"{cart['attacks_stumped']}/{cart['attacks_total']} shortcut and standard-ML routes produce wrong county calls."
    )
    ws6["A2"].font = st["subtitle"]
    hdr6 = ["Analytical Route"] + ctys + ["Re-Enum Count", "Matches Golden Call?"]
    for ci, h in enumerate(hdr6, 1):
        ws6.cell(5, ci, h)
    route_order = [
        "golden", "reflex", "rigorous_ml",
        "drop_s1_mean", "drop_s1_lin_pool", "drop_s1_lin_unpool",
        "drop_s2_smooth", "drop_s2_gbdt", "drop_s2_poisson", "drop_s2_log_ols",
        "drop_s3_bulletins", "drop_s3_peak_unstd", "drop_s3_raw15",
    ]
    gold_call_str = rs["golden"]["call"]
    for idx, rk in enumerate(route_order):
        r = 6 + idx
        rd = rs[rk]
        ws6.cell(r, 1, rd["name"])
        for ci_i, c in enumerate(ctys, start=2):
            ws6.cell(r, ci_i, rd["counties"][c]["total_pct"])
        ws6.cell(r, 10, f'=COUNTIF(B{r}:I{r},">=10")')
        ws6.cell(r, 11, "YES (Golden)" if rd["call"] == gold_call_str else "NO (Flips Call)")
    _style_table(ws6, 5, 5 + len(route_order), 1, 11, st, num_fmts={
        2: "0.00", 3: "0.00", 4: "0.00", 5: "0.00", 6: "0.00",
        7: "0.00", 8: "0.00", 9: "0.00", 10: "0",
    })
    ws6.cell(6, 11).fill = st["ok_fill"]
    ws6.cell(6, 11).font = st["bold"]
    for r in range(7, 6 + len(route_order)):
        ws6.cell(r, 11).fill = st["alert_fill"]
    _fit_cols(ws6, max_w=44)

    wb.save(out_path)
    _recalc_with_calc(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Ene Kiil",
        last_by="Margus Lepik",
        created="2026-12-31T11:10:00Z",
        modified="2026-12-31T11:42:00Z",
        title="EMPDRO CY 2026 Occupied Dwelling Register Certification Audit Workbook",
        excel=True,
        company=ORG,
    )


def _build_pptx(fig, out_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    NAVY = RGBColor(0x1B, 0x36, 0x5D)
    TEAL = RGBColor(0x0F, 0x76, 0x6E)
    RED = RGBColor(0xB9, 0x1C, 0x1C)
    GREEN = RGBColor(0x15, 0x80, 0x3D)
    SLATE = RGBColor(0x4A, 0x55, 0x68)
    DARK = RGBColor(0x1A, 0x20, 0x2C)
    LIGHT_BG = RGBColor(0xF7, 0xFA, 0xFC)
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)
    BORDER_C = RGBColor(0xCB, 0xD5, 0xE0)

    ctys = analysis.COUNTIES
    gc = fig["golden"]["counties"]
    dg = fig["diagnostics"]
    rv = fig["rivals"]
    cart = fig["cartesian"]

    def _chrome(slide, title, subtitle, page_no):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.08))
        bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(12.23), Inches(0.42))
        tf = tb.text_frame; tf.word_wrap = True
        p = tf.paragraphs[0]; p.text = title
        p.font.name = "Calibri"; p.font.size = Pt(19); p.font.bold = True; p.font.color.rgb = WHITE
        tb2 = slide.shapes.add_textbox(Inches(0.55), Inches(0.62), Inches(12.23), Inches(0.36))
        tf2 = tb2.text_frame; tf2.word_wrap = True
        p2 = tf2.paragraphs[0]; p2.text = subtitle
        p2.font.name = "Calibri"; p2.font.size = Pt(11); p2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE0)
        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.10), Inches(12.2), Inches(0.30))
        pf = ft.text_frame.paragraphs[0]
        pf.text = f"Estonian Municipal Population and Dwelling Register Office (EMPDRO) | CY 2026 Certification | Slide {page_no} of 6"
        pf.font.name = "Calibri"; pf.font.size = Pt(9.5); pf.font.color.rgb = SLATE

    def _card(slide, x, y, w, h, big, label, sub, accent):
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        box.fill.solid(); box.fill.fore_color.rgb = LIGHT_BG
        box.line.color.rgb = BORDER_C; box.line.width = Pt(1)
        stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.08), Inches(h))
        stripe.fill.solid(); stripe.fill.fore_color.rgb = accent; stripe.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(x + 0.18), Inches(y + 0.10), Inches(w - 0.28), Inches(h - 0.18))
        tf = tb.text_frame; tf.word_wrap = True
        p1 = tf.paragraphs[0]; p1.text = big
        p1.font.name = "Calibri"; p1.font.size = Pt(22); p1.font.bold = True; p1.font.color.rgb = accent
        p2 = tf.add_paragraph(); p2.text = label; p2.space_before = Pt(2)
        p2.font.name = "Calibri"; p2.font.size = Pt(11.5); p2.font.bold = True; p2.font.color.rgb = DARK
        p3 = tf.add_paragraph(); p3.text = sub; p3.space_before = Pt(2)
        p3.font.name = "Calibri"; p3.font.size = Pt(9.5); p3.font.color.rgb = SLATE

    def _add_table(slide, x, y, w, h, headers, rows_data, col_widths=None, font_sz=10.5, numeric_last=False):
        tbl_sh = slide.shapes.add_table(len(rows_data) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
        tbl = tbl_sh.table
        if col_widths:
            for i, cw in enumerate(col_widths):
                tbl.columns[i].width = Inches(cw)
        for ci, htxt in enumerate(headers):
            cell = tbl.cell(0, ci)
            cell.fill.solid(); cell.fill.fore_color.rgb = NAVY
            p = cell.text_frame.paragraphs[0]; p.text = htxt
            p.font.name = "Calibri"; p.font.size = Pt(font_sz); p.font.bold = True; p.font.color.rgb = WHITE
            p.alignment = PP_ALIGN.CENTER if ci > 0 else PP_ALIGN.LEFT
        for ri, rvals in enumerate(rows_data, start=1):
            bg = WHITE if ri % 2 == 1 else LIGHT_BG
            for ci, val in enumerate(rvals):
                cell = tbl.cell(ri, ci)
                cell.fill.solid(); cell.fill.fore_color.rgb = bg
                p = cell.text_frame.paragraphs[0]; p.text = str(val)
                p.font.name = "Calibri"; p.font.size = Pt(font_sz); p.font.color.rgb = DARK
                if ci == len(rvals) - 1 and not numeric_last and ("Re-Enum" in str(val)):
                    p.font.bold = True; p.font.color.rgb = RED
                elif ci == len(rvals) - 1 and not numeric_last and ("Direct" in str(val)):
                    p.font.bold = True; p.font.color.rgb = GREEN
                elif ci == len(rvals) - 1 and numeric_last:
                    p.font.bold = True; p.font.color.rgb = NAVY
                if ci == 0:
                    p.alignment = PP_ALIGN.LEFT
                elif ci < len(rvals) - 1 or numeric_last:
                    p.alignment = PP_ALIGN.RIGHT
                else:
                    p.alignment = PP_ALIGN.LEFT
        return tbl

    # --- Slide 1: Opening Call & County Certification Scorecard ---
    s1 = prs.slides.add_slide(blank)
    _chrome(
        s1,
        "CY 2026 Certification: 4 Counties Require Field Re-Enumeration",
        (
            f"Harju Urban ({gc['Harju Urban']['total_error_pct']:.2f}%), Tartu ({gc['Tartu']['total_error_pct']:.2f}%), "
            f"Saare ({gc['Saare']['total_error_pct']:.2f}%), and Harju Rural ({gc['Harju Rural']['total_error_pct']:.2f}%) "
            f"breach the 10.00% ceiling; 4 clear directly"
        ),
        1,
    )
    _card(s1, 0.55, 1.25, 3.85, 1.28, "4 of 8 Counties", "Mandatory Field Re-Enumeration", "Harju Urban, Tartu, Saare, Harju Rural (>= 10.00%)", RED)
    _card(s1, 4.74, 1.25, 3.85, 1.28, "4 of 8 Counties", "Direct Register Publication", "Laane-Viru, Parnu, Ida-Viru, Viljandi (< 10.00%)", GREEN)
    _card(s1, 8.93, 1.25, 3.85, 1.28, f"0 / {cart['total_combos']}", "Cartesian Estimator Flips", f"Worst-case margin {cart['min_margin_pp']:.3f} pp across all 36 variants", NAVY)

    rows1 = []
    for c in ctys:
        d = gc[c]
        short_call = "Re-Enumeration" if d["designation"] == "Mandatory Field Re-Enumeration" else "Direct Publication"
        rows1.append([
            c, f"{d['c1_pct']:.2f}%", f"{d['c2_pct']:.2f}%", f"{d['c3_pct']:.2f}%",
            f"{d['total_error_pct']:.2f}%", short_call,
        ])
    _add_table(
        s1, 0.55, 2.75, 6.75, 4.10,
        ["County", "C1 Drift", "C2 Tax", "C3 Dup", "Total", "2026 Call"],
        rows1, col_widths=[1.45, 0.88, 0.88, 0.88, 0.92, 1.74], font_sz=10.5, numeric_last=False,
    )

    ch1_data = CategoryChartData()
    ch1_data.categories = ctys
    ch1_data.add_series("Total Error (%)", [gc[c]["total_error_pct"] for c in ctys])
    ch1_data.add_series("10.00% Ceiling", [10.00] * len(ctys))
    ch1 = s1.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(7.50), Inches(2.75), Inches(5.28), Inches(4.10), ch1_data).chart
    ch1.has_legend = True; ch1.legend.position = XL_LEGEND_POSITION.BOTTOM; ch1.legend.font.size = Pt(9.5)
    ch1.has_title = True; ch1.chart_title.text_frame.text = "Total Error Rate (%) vs 10.00% Statutory Ceiling"
    ch1.chart_title.text_frame.paragraphs[0].font.size = Pt(11.5)

    # --- Slide 2: Error-Rate Decomposition & Primary Drivers ---
    s2 = prs.slides.add_slide(blank)
    _chrome(
        s2,
        "Three Distinct Register-Error Drivers Decide Separate Counties",
        "Each additive component (C1, C2, C3) independently opens different counties across the 10.00% re-enumeration bar",
        2,
    )
    ch2_data = CategoryChartData()
    ch2_data.categories = ctys
    ch2_data.add_series("C1 Address Drift", [gc[c]["c1_pct"] for c in ctys])
    ch2_data.add_series("C2 Tax Crossing", [gc[c]["c2_pct"] for c in ctys])
    ch2_data.add_series("C3 Duplicate Cascades", [gc[c]["c3_pct"] for c in ctys])
    ch2 = s2.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED, Inches(0.55), Inches(1.30), Inches(7.60), Inches(5.45), ch2_data).chart
    ch2.has_legend = True; ch2.legend.position = XL_LEGEND_POSITION.BOTTOM; ch2.legend.font.size = Pt(10)
    ch2.has_title = True; ch2.chart_title.text_frame.text = "Stacked CY 2026 Register Error Decomposition by County (%)"
    ch2.chart_title.text_frame.paragraphs[0].font.size = Pt(12)

    _card(s2, 8.40, 1.30, 4.38, 1.65, f"Tartu: {gc['Tartu']['c1_pct']:.2f}% C1", "Driven by Convex Canvass Drift", f"Late-cycle phase q={dg['s1']['q26_county']['Tartu']:.3f} accelerates drift; recently canvassed Laane-Viru drops to {gc['Laane-Viru']['c1_pct']:.2f}%.", NAVY)
    _card(s2, 8.40, 3.15, 4.38, 1.65, f"Harju Rural: {gc['Harju Rural']['c2_pct']:.2f}% C2", "Driven by Additive Tax Crossing", f"{dg['s2']['roll_cross_share_pct']['Harju Rural']:.1f}% of 2026 roll parcels cross lowered EUR 90k cap (+{dg['s2']['delta0_pp']:.2f} pp additive jump); Parnu holds at {gc['Parnu']['c2_pct']:.2f}%.", TEAL)
    _card(s2, 8.40, 5.00, 4.38, 1.65, f"Saare: {gc['Saare']['c3_pct']:.2f}% C3", "Driven by Upstream Cascades", f"{dg['s3']['cascades_saare_to_idaviru']} sub-threshold spikes propagate 3 days later to Ida-Viru, cutting Ida-Viru C3 to {gc['Ida-Viru']['c3_pct']:.2f}%.", RED)

    # --- Slide 3: Step 1 (C1) Canvass Curvature ---
    s3 = prs.slides.add_slide(blank)
    _chrome(
        s3,
        "Component C1: Nonlinear Canvass Curvature vs Linear Intercepts",
        f"Linear OLS intercepts collapse near {dg['s1']['b0_pool']:.2f}% (chi2/df={dg['s1']['chi2_per_df']:.2f}), masking opposite-signed concave vs convex decay",
        3,
    )
    rows3 = []
    for c in ["Tartu", "Laane-Viru", "Harju Urban", "Harju Rural", "Ida-Viru", "Parnu", "Viljandi", "Saare"]:
        rows3.append([
            c, f"{dg['s1']['q26_county'][c]:.3f}", f"{dg['s1']['lin_b0'][c]:.2f}%",
            f"{dg['s1']['q2_tstats'][c]:+.1f}", f"{rv['s1']['linear_ols_pooled_floor'][c]:.2f}%",
            f"{gc[c]['c1_pct']:.2f}%",
        ])
    _add_table(
        s3, 0.55, 1.35, 7.10, 4.20,
        ["County", "q(Dec31)", "Linear B0", "t(q^2)", "Linear OLS", "Nonlinear C1"],
        rows3, col_widths=[1.45, 0.95, 1.05, 0.95, 1.25, 1.45], font_sz=10.5, numeric_last=True,
    )
    diff_tartu = rv["s1"]["linear_ols_pooled_floor"]["Tartu"] - gc["Tartu"]["c1_pct"]
    diff_lv = rv["s1"]["linear_ols_pooled_floor"]["Laane-Viru"] - gc["Laane-Viru"]["c1_pct"]
    tb3 = s3.shapes.add_textbox(Inches(7.90), Inches(1.35), Inches(4.88), Inches(5.30))
    tf3 = tb3.text_frame; tf3.word_wrap = True
    pts3 = [
        ("Full canvass vs desk spot check: ", f"Reconstructed elapsed cycle fraction q(t) strictly from {fig['cleaning']['s1_full_canvass_events']} FULL_CANVASS completions, excluding {fig['cleaning']['s1_spot_check_events']} interim desk SPOT_CHECK events."),
        ("Why linear sawtooth fails: ", f"Because early-saturating concave and late-accelerating convex curves project to nearly identical linear intercepts ({dg['s1']['lin_b0']['Laane-Viru']:.2f}% to {dg['s1']['lin_b0']['Tartu']:.2f}%, chi2/df={dg['s1']['chi2_per_df']:.3f}), linear OLS misses Tartu by {diff_tartu:+.2f} pp (flipping Tartu below 10%) and misses Laane-Viru by {diff_lv:+.2f} pp (flipping Laane-Viru above 10%)."),
        ("Out-of-sample proof (F1): ", f"Quadratic curvature t-statistics reject linearity in every county (min |t|={dg['s1']['q2_min_abs_t']:.1f}, Tartu {dg['s1']['q2_tstats']['Tartu']:+.1f}, Laane-Viru {dg['s1']['q2_tstats']['Laane-Viru']:+.1f}), and 2026 held-out RMSE favors nonlinear ({dg['s1']['rmse_2026_nl']:.3f} vs {dg['s1']['rmse_2026_lin']:.3f} pp)."),
    ]
    for i, (lead, rest) in enumerate(pts3):
        p = tf3.paragraphs[0] if i == 0 else tf3.add_paragraph()
        p.space_after = Pt(14)
        r1 = p.add_run(); r1.text = lead; r1.font.name = "Calibri"; r1.font.size = Pt(12); r1.font.bold = True; r1.font.color.rgb = NAVY
        r2 = p.add_run(); r2.text = rest; r2.font.name = "Calibri"; r2.font.size = Pt(11.5); r2.font.color.rgb = DARK

    # --- Slide 4: Step 2 (C2) Additive Tax Crossing ---
    s4 = prs.slides.add_slide(blank)
    _chrome(
        s4,
        "Component C2: Additive Tax Crossing vs Multiplicative GLMs",
        f"Crossing jump is flat additive ({dg['s2']['add_jump_min']:.2f}-{dg['s2']['add_jump_max']:.2f} pp) across a 6x baseline range as log-ratios collapse {dg['s2']['log_ratio_collapse_x']:.2f}x",
        4,
    )
    rows4 = []
    for c in ["Harju Rural", "Parnu", "Harju Urban", "Laane-Viru", "Saare", "Ida-Viru", "Viljandi", "Tartu"]:
        cj = dg["s2"]["county_jumps"][c]
        rows4.append([
            c, f"{dg['s2']['roll_cross_share_pct'][c]:.1f}%", f"{cj['add_jump_pp']:.2f} pp",
            f"{cj['log_ratio']:.2f}", f"{rv['s2']['poisson_loglink_crossing'][c]:.2f}%",
            f"{gc[c]['c2_pct']:.2f}%",
        ])
    _add_table(
        s4, 0.55, 1.35, 7.35, 4.20,
        ["County", "Above Cap", "Add Jump", "Log Ratio", "Poisson C2", "Additive C2"],
        rows4, col_widths=[1.42, 1.15, 1.05, 1.03, 1.30, 1.40], font_sz=10.5, numeric_last=True,
    )
    tb4 = s4.shapes.add_textbox(Inches(8.15), Inches(1.35), Inches(4.63), Inches(5.30))
    tf4 = tb4.text_frame; tf4.word_wrap = True
    pts4 = [
        ("Threshold joining: ", f"Joining municipal_tax_parameters_2022_2026.csv onto {fig['cleaning']['s2_dedup_rows']:,} deduplicated exemption audits and {fig['cleaning']['s2_roll_rows']:,} valuation-roll parcels uncovers a sharp threshold jump (+{dg['s2']['delta0_pp']:.3f} pp + {dg['s2']['delta1_pp_per_10k']:.3f} pp per EUR 10k excess)."),
        ("Why multiplicative GLMs fail: ", f"Poisson log-link and Log-OLS force proportional scaling, under-predicting low-base Harju Rural (Poisson {rv['s2']['poisson_loglink_crossing']['Harju Rural']:.2f}% vs {gc['Harju Rural']['c2_pct']:.2f}%, flipping it below 10%) and over-predicting high-base Parnu (Poisson {rv['s2']['poisson_loglink_crossing']['Parnu']:.2f}% vs {gc['Parnu']['c2_pct']:.2f}%, flipping it above 10%)."),
        ("Out-of-sample proof (F2): ", f"Additive wins 2026 held-out RMSE in both linear pp ({dg['s2']['rmse_26_add_pp']:.3f} vs Poisson {dg['s2']['rmse_26_pois_pp']:.3f} / Log-OLS {dg['s2']['rmse_26_lols_pp']:.3f}) and log-space ({dg['s2']['rmse_26_add_log']:.4f} vs {dg['s2']['rmse_26_lols_log']:.4f})."),
    ]
    for i, (lead, rest) in enumerate(pts4):
        p = tf4.paragraphs[0] if i == 0 else tf4.add_paragraph()
        p.space_after = Pt(14)
        r1 = p.add_run(); r1.text = lead; r1.font.name = "Calibri"; r1.font.size = Pt(12); r1.font.bold = True; r1.font.color.rgb = TEAL
        r2 = p.add_run(); r2.text = rest; r2.font.name = "Calibri"; r2.font.size = Pt(11.5); r2.font.color.rgb = DARK

    # --- Slide 5: Step 3 (C3) Synoptic-Stripped Cascade Attribution ---
    qm = dg["s3"]["quiet_mad_est"]
    disp_ratio = qm["Ida-Viru"] / qm["Saare"]
    s5 = prs.slides.add_slide(blank)
    _chrome(
        s5,
        "Component C3: Synoptic Stripping Exposes Upstream Cascades",
        f"Shared synoptic wave SD={dg['s3']['synoptic_wave_sd_10k']:.2f}/10k and {disp_ratio:.1f}x baseline dispersion gap hide {dg['s3']['cascades_saare_to_idaviru']} Saare->Ida-Viru lag-3 cascades",
        5,
    )
    rows5 = []
    for c in ["Saare", "Ida-Viru", "Laane-Viru", "Harju Urban", "Harju Rural", "Viljandi", "Parnu", "Tartu"]:
        rows5.append([
            c, f"{qm[c]:.2f}", f"{rv['s3']['alert_log_primary'][c]:.2f}%",
            f"{rv['s3']['raw_threshold_15_no_z'][c]:.2f}%", f"{gc[c]['c3_pct']:.2f}%",
        ])
    _add_table(
        s5, 0.55, 1.35, 7.10, 4.20,
        ["County", "Quiet MAD", "Bulletins C3", "Raw 15/10k", "Origin C3"],
        rows5, col_widths=[1.55, 1.15, 1.45, 1.45, 1.50], font_sz=10.5, numeric_last=True,
    )
    tb5 = s5.shapes.add_textbox(Inches(7.90), Inches(1.35), Inches(4.88), Inches(5.30))
    tf5 = tb5.text_frame; tf5.word_wrap = True
    pts5 = [
        ("Why bulletins and raw cutoffs fail: ", f"Formal bulletins match peak alert-day excess on {dg['s3']['alert_peak_match_pct']:.1f}% of episodes, crediting Ida-Viru ({rv['s3']['alert_log_primary']['Ida-Viru']:.2f}%) and missing quiet Saare ({rv['s3']['alert_log_primary']['Saare']:.2f}%). Even after stripping the synoptic wave, Saare's +10.4/10k (+12 sigma) origin spikes sit below the 15.0/10k raw alert cutoff."),
        ("Baseline dispersion scaling: ", f"Quiet-day MAD noise scales separate quiet counties (Saare {qm['Saare']:.2f}, Laane-Viru {qm['Laane-Viru']:.2f}, Viljandi {qm['Viljandi']:.2f}, Parnu {qm['Parnu']:.2f}) from noisy counties (Ida-Viru {qm['Ida-Viru']:.2f}, Harju Urban {qm['Harju Urban']:.2f}) by {disp_ratio:.1f}x."),
        ("Directed lag-3 proof (F3): ", f"Standardized lag-3 CCF is +{dg['s3']['ccf_saare_to_idaviru_lag3']:.3f} from Saare to Ida-Viru vs {dg['s3']['ccf_idaviru_to_saare_lag3']:+.3f} reverse (asymmetry +{dg['s3']['ccf_asym']:.3f}), re-attributing {dg['s3']['cascades_saare_to_idaviru']} Saare->Ida-Viru and {dg['s3']['cascades_laaneviru_to_harjuurban']} Laane-Viru->Harju Urban cascades."),
    ]
    for i, (lead, rest) in enumerate(pts5):
        p = tf5.paragraphs[0] if i == 0 else tf5.add_paragraph()
        p.space_after = Pt(14)
        r1 = p.add_run(); r1.text = lead; r1.font.name = "Calibri"; r1.font.size = Pt(12); r1.font.bold = True; r1.font.color.rgb = RED
        r2 = p.add_run(); r2.text = rest; r2.font.name = "Calibri"; r2.font.size = Pt(11.5); r2.font.color.rgb = DARK

    # --- Slide 6: Robustness & Certification Sign-Off ---
    s6 = prs.slides.add_slide(blank)
    _chrome(
        s6,
        "Full 1,728-Variant Stability Audit and CY 2026 Sign-Off",
        "Zero classification flips across every consistent estimator combination; linked audit workbook and briefing reconciled",
        6,
    )
    _card(s6, 0.55, 1.35, 3.85, 1.55, f"0 / {cart['total_combos']}", "Certification Call Flips", "12 C1 x 12 C2 x 12 C3 consistent estimators tested blindly", GREEN)
    _card(s6, 4.74, 1.35, 3.85, 1.55, f"{cart['min_margin_pp']:.3f} pp", "Worst-Case Ceiling Margin", "Across all 8 counties and all 1,728 combinations", NAVY)
    _card(s6, 8.93, 1.35, 3.85, 1.55, f"{cart['attacks_stumped']} / {cart['attacks_total']}", "Shortcut Routes Refuted", "Every single-step drop and standard-ML shortcut flips calls", RED)

    tb6 = s6.shapes.add_textbox(Inches(0.55), Inches(3.20), Inches(12.23), Inches(3.60))
    tf6 = tb6.text_frame; tf6.word_wrap = True
    items6 = [
        ("C1 consistent estimators (12+ variants): ", "Weighted and unweighted power/exponential NLS, 3-knot and 5-knot cubic splines, degree-3/4/5 polynomials, Huber degree-4, local quadratic kernel (bw 0.12 and 0.18), 2022-2026 and 2021-2025 subwindows, fractional polynomial, and Binomial logit deg-4."),
        ("C2 consistent estimators (12 variants): ", "Additive identity-scale WLS, OLS, Huber IRLS, ridge, per-county WLS/OLS slopes, 2022-2025 / 2024-2026 / 2026-only windows, identity-link binomial IRLS, quadratic-excess additive, and 120-district fixed-effect additive."),
        ("C3 consistent estimators (12 variants): ", "Median, 25%-trimmed, Huber, and PCA1 synoptic stripping paired with quiet MAD/SD/IQR and full MAD scales, z cutoffs 4.0 to 5.5, and 3-to-5-day upstream lookbacks."),
        ("Certification deliverables: ", "empdro_2026_dwelling_register_audit.xlsx (6 linked Calc-verified tabs + chart) and empdro_2026_census_certification_briefing.pptx (this 6-slide briefing)."),
    ]
    for i, (lead, rest) in enumerate(items6):
        p = tf6.paragraphs[0] if i == 0 else tf6.add_paragraph()
        p.space_after = Pt(11)
        r1 = p.add_run(); r1.text = lead; r1.font.name = "Calibri"; r1.font.size = Pt(12); r1.font.bold = True; r1.font.color.rgb = NAVY
        r2 = p.add_run(); r2.text = rest; r2.font.name = "Calibri"; r2.font.size = Pt(11.5); r2.font.color.rgb = DARK

    prs.save(out_path)
    postprocess.normalize_pptx(
        out_path,
        creator="Ene Kiil",
        last_by="Margus Lepik",
        created="2026-12-31T12:05:00Z",
        modified="2026-12-31T12:32:00Z",
        title="EMPDRO CY 2026 Occupied Dwelling Census Certification Briefing",
        company=ORG,
    )


def build_golden():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    gdir = os.path.join(TASK_DIR, "golden")
    if os.path.isdir(gdir):
        shutil.rmtree(gdir)
    os.makedirs(gdir, exist_ok=True)

    xlsx_path = os.path.join(gdir, "empdro_2026_dwelling_register_audit.xlsx")
    pptx_path = os.path.join(gdir, "empdro_2026_census_certification_briefing.pptx")

    _build_workbook(fig, xlsx_path)
    _build_pptx(fig, pptx_path)

    stamps = {
        xlsx_path: dt.datetime(2026, 12, 31, 13, 42, 0, tzinfo=TLL),
        pptx_path: dt.datetime(2026, 12, 31, 14, 32, 0, tzinfo=TLL),
    }
    for fp, tm in stamps.items():
        ts = tm.timestamp()
        os.utime(fp, (ts, ts))

    gzip_path = os.path.join(TASK_DIR, "golden.zip")
    postprocess.zip_folder(gdir, gzip_path, prefix="", zone="Europe/Tallinn")
    print(f"Built 2 golden deliverables -> {gzip_path}")


if __name__ == "__main__":
    build_golden()
