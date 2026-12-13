#!/usr/bin/env python3
"""Build golden deliverables for ag_task2 v5 (Statistical Office of Slovenia - CY 2027 Housing Equalization Filing):
  1. slovenia_2027_housing_equalization_model.xlsx (6 authentic domain-native tabs, Calc-cached <v> formulas, BarChart)
  2. slovenia_2027_equalization_filing.json (machine-readable parliamentary budget submission manifest)
  3. ag_task2/golden.zip (deterministic archive with distinct Europe/Ljubljana timestamps)

Zero house-template tabs or jargon: NO Step1-4, NO Falsification, NO Variant/Method Grid/Drop-One/Routes tabs!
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
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402

LJU = ZoneInfo("Europe/Ljubljana")
ORG = "Statistical Office of Slovenia"


def _recalc_with_calc(xlsx_path):
    """Recalculate all Excel formulas via headless LibreOffice Calc and inject cached <v> values into openpyxl XML."""
    with tempfile.TemporaryDirectory(prefix="calc_ag2v5_gold_") as tmp:
        prof = os.path.join(tmp, "profile")
        out_dir = os.path.join(tmp, "out")
        os.makedirs(out_dir, exist_ok=True)
        res = subprocess.run(
            [
                "soffice",
                "--headless",
                f"-env:UserInstallation=file://{prof}",
                "--convert-to", "xlsx",
                "--outdir", out_dir,
                xlsx_path,
            ],
            capture_output=True, text=True, check=True,
        )
        out_fp = os.path.join(out_dir, os.path.basename(xlsx_path))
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
        wb_f.close()
        wb_v.close()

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
        "tier2_fill": PatternFill("solid", fgColor="EBF4FF"),
        "tier3_fill": PatternFill("solid", fgColor="FEF3C7"),
        "zebra": PatternFill("solid", fgColor="F7FAFC"),
        "total_fill": PatternFill("solid", fgColor="EDF2F7"),
        "body": Font(name="Calibri", size=10, color="1A202C"),
        "bold": Font(name="Calibri", size=10, bold=True, color="1A202C"),
        "navy_bold": Font(name="Calibri", size=10, bold=True, color="1B365D"),
        "border": Border(left=thin, right=thin, top=thin, bottom=thin),
        "total_border": Border(left=thin, right=thin, top=med, bottom=med),
    }


def _prep_sheet(ws, title, subtitle):
    st = _xl_styles()
    ws.views.sheetView[0].showGridLines = True
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws["A1"] = title
    ws["A1"].font = st["title"]
    ws["A2"] = subtitle
    ws["A2"].font = st["subtitle"]
    return st


def _style_table(ws, row_start, row_end, col_start, col_end, st, num_cols=None, total_row=None):
    for c in range(col_start, col_end + 1):
        cell = ws.cell(row_start, c)
        cell.font = st["hdr_font"]
        cell.fill = st["hdr_fill"]
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = st["border"]
    ws.row_dimensions[row_start].height = 26
    for r in range(row_start + 1, row_end + 1):
        is_tot = (total_row is not None and r == total_row)
        for c in range(col_start, col_end + 1):
            cell = ws.cell(r, c)
            cell.font = st["navy_bold"] if is_tot else st["body"]
            cell.border = st["total_border"] if is_tot else st["border"]
            if is_tot:
                cell.fill = st["total_fill"]
            elif (r - row_start) % 2 == 0:
                cell.fill = st["zebra"]
            if num_cols and c in num_cols:
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")


def _fit_cols(ws, min_w=11, max_w=42, col_a_max=58):
    for col in ws.columns:
        c_idx = col[0].column
        col_letter = get_column_letter(c_idx)
        cap = col_a_max if c_idx == 1 else max_w
        mx = min_w
        for cell in col:
            if cell.row <= 2:
                continue
            v = cell.value
            if v is None:
                continue
            s = str(v)
            if s.startswith("="):
                s = "123,456.78"
            mx = max(mx, min(cap, len(s) + 3))
        ws.column_dimensions[col_letter].width = mx


ESTIMATOR_LABELS = {
    "S1_v01_arm_gauss_em": "Channel-Stratified Gaussian EM (Filed)",
    "S1_v02_arm_lda_em": "Channel-Stratified Shared-Cov LDA EM",
    "S1_v03_arm_saerens_logit_em": "Channel-Stratified Saerens Logistic EM",
    "S1_v04_arm_bbse_soft": "Channel-Stratified Soft BBSE Prior-Shift",
    "S1_v05_arm_bbse_hard": "Channel-Stratified Hard BBSE (t = 0.20)",
    "S1_v06_arm_probit_em": "Channel-Stratified Probit EM",
    "S1_v07_arm_diag_em": "Channel-Stratified Diagonal Gaussian EM",
    "S1_v08_arm_split_em": "Split-Channel Weighted Prior-Shift EM",
    "S1_v09_arm_25cal_em": "2025-Audit Calibrated Channel EM",
    "S1_v10_arm_24cal_em": "2024-Audit Calibrated Channel EM",
    "S1_v11_arm_mlls_newton": "Channel-Stratified L2 MLLS Newton",
    "S1_v12_arm_proj_hist_em": "1D LDA-Projected Histogram EM",
    "S2_v01_mode_struct_inv": "Mode-Specific Structural Inversion (Filed)",
    "S2_v02_mode_pil_cal_inv": "2025 Tax-Audit Exact-Slope Inversion",
    "S2_v03_mode_huber_inv": "Mode-Specific Huber-Slope Inversion",
    "S2_v04_mode_eb_inv": "Mode-Specific Empirical Bayes Inversion",
    "S2_v05_mode_cati_only": "CATI Telephone Stratum Inversion",
    "S2_v06_mode_capi_only": "CAPI Tablet Stratum Inversion",
    "S2_v07_mode_ivw_cati_capi": "Inverse-Variance Weighted CATI + CAPI",
    "S2_v08_mode_arm_split": "High/Low Prompt-Half Slope Inversion",
    "S2_v09_mode_trimmed": "2%-Winsorized Structural Inversion",
    "S2_v10_mode_quartile_inv": "Prompt-Quartile Grouped Inversion",
    "S2_v11_mode_combined_g": "Blended 2026 + 2025 Slope Inversion",
    "S2_v12_mode_joint_mle": "Joint Mode-Specific Gaussian MLE",
    "S3_v01_discrete_cr_mle": "Permit-Class Discrete Competing-Risk MLE (Filed)",
    "S3_v02_cont_exp_mle": "Permit-Class Continuous Exponential MLE",
    "S3_v03_window_2526": "2025-2026 Exposure Window Discrete MLE",
    "S3_v04_window_2026": "2026-Only Exposure Window Discrete MLE",
    "S3_v05_treasury_strat": "Treasury-Stratified Competing-Risk MLE",
    "S3_v06_cont_2526": "2025-2026 Window Continuous Exponential MLE",
    "S3_v07_cont_2026": "2026-Only Window Continuous Exponential MLE",
    "S3_v08_tstrat_cont": "Treasury-Stratified Continuous Exponential MLE",
    "S3_v09_window_mid24": "Mid-2024 Onward Discrete Competing-Risk MLE",
    "S3_v10_cont_mid24": "Mid-2024 Onward Continuous Exponential MLE",
    "S3_v11_window_mid25": "Mid-2025 Onward Discrete Competing-Risk MLE",
    "S3_v12_cont_mid25": "Mid-2025 Onward Continuous Exponential MLE",
    "S4_v01_logit_rebuilt": "Post-Cutoff Accrual Rebuilt Logit (Filed)",
    "S4_v02_logit_ytd_rate": "YTD Daily-Rate Rebuilt Logit",
    "S4_v03_logit_quad": "Quadratic Rebuilt Consumption Logit",
    "S4_v04_logit_cubic": "Cubic Rebuilt Consumption Logit",
    "S4_v05_logit_free_3col": "Unconstrained 3-Term Conservation Logit",
    "S4_v06_logit_t_fe": "Treasury Fixed-Effect Rebuilt Logit",
    "S4_v07_probit_rebuilt": "Post-Cutoff Rebuilt Probit",
    "S4_v08_spline_logit": "Piecewise-Linear Spline Rebuilt Logit",
    "S4_v09_cloglog_rebuilt": "Complementary Log-Log Rebuilt Model",
    "S4_v10_logit_l2": "L2-Regularized Rebuilt Logit",
    "S4_v11_blend_rate_logit": "Blended Last-Period + YTD Rate Logit",
    "S4_v12_trimmed_logit": "1%-Trimmed Rebuilt Consumption Logit",
}


def build_workbook(fig, out_path):
    wb = openpyxl.Workbook()
    tr = fig["treasuries"]
    dg = fig["diagnostics"]
    v = fig["variants"]
    rv = fig["rivals"]
    bands = fig["bands"]
    sb = fig["step_bands"]

    # ------------------------------------------------------------------
    # Sheet 1: Equalization Summary (opens active!)
    # ------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "Equalization Summary"
    st = _prep_sheet(
        ws1,
        "Republic of Slovenia - CY 2027 Municipal Housing Equalization Appropriation Filing",
        "Resolution DZ-RS-2026-418 | Statistical Office of Slovenia (Register Transition Directorate) | Closed Archives as of 31 December 2026",
    )

    ws1["A4"] = "Parliamentary Recommendation:"
    ws1["A4"].font = st["navy_bold"]
    ws1["B4"] = (
        f"Assign Zahodna Slovenija to {tr['Zahodna Slovenija']['tier_code']} ({tr['Zahodna Slovenija']['tier_name']}, "
        f"EUR 205.0 million to <230.0 million; projected EUR {tr['Zahodna Slovenija']['liability_eur_m']:.2f} million) and Vzhodna Slovenija to "
        f"{tr['Vzhodna Slovenija']['tier_code']} ({tr['Vzhodna Slovenija']['tier_name']}, EUR 230.0 million to <255.0 million; "
        f"projected EUR {tr['Vzhodna Slovenija']['liability_eur_m']:.2f} million). National liability: EUR {fig['national_liability_eur_m']:.2f} million."
    )
    ws1["B4"].font = st["bold"]

    ws1["A6"] = "1. Cohesion Treasury CY 2027 Statutory Liability Build & Ceiling Assignment"
    ws1["A6"].font = st["sec"]
    hdr1 = [
        "NUTS2 Code", "Cohesion Treasury", "Certified Dwellings (k)",
        "Primary Residence (%)", "Active Occupancy (%)", "Permit Overcoverage (k)",
        "Eligible Households (k)", "Annual Entitlement (EUR/hh)",
        "Projected Liability (EUR M)", "Assigned Tier", "Reserve Tier Name",
        "Statutory Cap (EUR M)", "Headroom to Nearest Band (EUR M)",
    ]
    for ci, h in enumerate(hdr1, 1):
        ws1.cell(7, ci, h)

    # Row 8 = Zahodna Slovenija, Row 9 = Vzhodna Slovenija, Row 10 = National Total
    ws1.cell(8, 1, "='Cadastral Frame & Ceilings'!A6")
    ws1.cell(8, 2, "='Cadastral Frame & Ceilings'!B6")
    ws1.cell(8, 3, "='Cadastral Frame & Ceilings'!D6")
    ws1.cell(8, 4, "='Primary Residence Model'!C7")
    ws1.cell(8, 5, "='Utility Occupancy Model'!C7")
    ws1.cell(8, 6, "='Permit Duration Ledger'!C7")
    ws1.cell(8, 7, "=C8*(D8/100)*(E8/100)-F8")
    ws1.cell(8, 8, "='Household Entitlement'!C7")
    ws1.cell(8, 9, "=G8*H8/1000")
    ws1.cell(8, 10, '=IF(I8>=255,"Tier IV",IF(I8>=230,"Tier III",IF(I8>=205,"Tier II","Tier I")))')
    ws1.cell(8, 11, '=INDEX(\'Cadastral Frame & Ceilings\'!$B$30:$B$33,MATCH(J8,\'Cadastral Frame & Ceilings\'!$A$30:$A$33,0))')
    ws1.cell(8, 12, '=INDEX(\'Cadastral Frame & Ceilings\'!$E$30:$E$33,MATCH(J8,\'Cadastral Frame & Ceilings\'!$A$30:$A$33,0))')
    ws1.cell(8, 13, "=MIN(ABS(I8-205),ABS(I8-230),ABS(I8-255))")

    ws1.cell(9, 1, "='Cadastral Frame & Ceilings'!A7")
    ws1.cell(9, 2, "='Cadastral Frame & Ceilings'!B7")
    ws1.cell(9, 3, "='Cadastral Frame & Ceilings'!D7")
    ws1.cell(9, 4, "='Primary Residence Model'!C8")
    ws1.cell(9, 5, "='Utility Occupancy Model'!C8")
    ws1.cell(9, 6, "='Permit Duration Ledger'!C8")
    ws1.cell(9, 7, "=C9*(D9/100)*(E9/100)-F9")
    ws1.cell(9, 8, "='Household Entitlement'!C8")
    ws1.cell(9, 9, "=G9*H9/1000")
    ws1.cell(9, 10, '=IF(I9>=255,"Tier IV",IF(I9>=230,"Tier III",IF(I9>=205,"Tier II","Tier I")))')
    ws1.cell(9, 11, '=INDEX(\'Cadastral Frame & Ceilings\'!$B$30:$B$33,MATCH(J9,\'Cadastral Frame & Ceilings\'!$A$30:$A$33,0))')
    ws1.cell(9, 12, '=INDEX(\'Cadastral Frame & Ceilings\'!$E$30:$E$33,MATCH(J9,\'Cadastral Frame & Ceilings\'!$A$30:$A$33,0))')
    ws1.cell(9, 13, "=MIN(ABS(I9-205),ABS(I9-230),ABS(I9-255))")

    ws1.cell(10, 1, "SI0")
    ws1.cell(10, 2, "Republic of Slovenia (Total / Weighted)")
    ws1.cell(10, 3, "=SUM(C8:C9)")
    ws1.cell(10, 4, "=SUMPRODUCT(C8:C9,D8:D9)/C10")
    ws1.cell(10, 5, "=SUMPRODUCT(C8:C9,E8:E9)/C10")
    ws1.cell(10, 6, "=SUM(F8:F9)")
    ws1.cell(10, 7, "=SUM(G8:G9)")
    ws1.cell(10, 8, "=I10*1000/G10")
    ws1.cell(10, 9, "=SUM(I8:I9)")
    ws1.cell(10, 10, "Per Treasury")
    ws1.cell(10, 11, "Tier II + Tier III")
    ws1.cell(10, 12, "=SUM(L8:L9)")
    ws1.cell(10, 13, "=MIN(M8:M9)")

    num_fmts = {
        3: "#,##0.0", 4: "0.00", 5: "0.00", 6: "#,##0.00",
        7: "#,##0.00", 8: "#,##0.00", 9: "#,##0.00", 12: "#,##0.0", 13: "#,##0.00",
    }
    for r in (8, 9, 10):
        for ci, fmt in num_fmts.items():
            ws1.cell(r, ci).number_format = fmt
    _style_table(ws1, 7, 10, 1, 13, st, num_cols=set(num_fmts.keys()), total_row=10)
    ws1.cell(8, 10).fill = st["tier2_fill"]
    ws1.cell(8, 10).font = st["navy_bold"]
    ws1.cell(9, 10).fill = st["tier3_fill"]
    ws1.cell(9, 10).font = st["navy_bold"]

    # Section 2: Specification Sensitivity Summary (clean parliamentary audit range table)
    ws1["A13"] = "2. Sensitivity of Projected Liability Across Valid Estimators vs Alternative Formulations"
    ws1["A13"].font = st["sec"]
    hdr2 = [
        "Specification / Estimation Basis", "Zahodna Liability (EUR M)", "Zahodna Tier",
        "Vzhodna Liability (EUR M)", "Vzhodna Tier", "National Total (EUR M)", "Alignment with Filing",
    ]
    for ci, h in enumerate(hdr2, 1):
        ws1.cell(14, ci, h)

    sc = fig["scenarios"]
    sens_rows = [
        ("Filed Statutory Model (Baseline)", "=I8", "=J8", "=I9", "=J9", "=I10", "Filed Baseline"),
        ("Lower Bound Across Valid Specifications", tr["Zahodna Slovenija"]["variant_liability_min_eur_m"], "Tier II", tr["Vzhodna Slovenija"]["variant_liability_min_eur_m"], "Tier III", tr["Zahodna Slovenija"]["variant_liability_min_eur_m"] + tr["Vzhodna Slovenija"]["variant_liability_min_eur_m"], "Same Tiers"),
        ("Upper Bound Across Valid Specifications", tr["Zahodna Slovenija"]["variant_liability_max_eur_m"], "Tier II", tr["Vzhodna Slovenija"]["variant_liability_max_eur_m"], "Tier III", tr["Zahodna Slovenija"]["variant_liability_max_eur_m"] + tr["Vzhodna Slovenija"]["variant_liability_max_eur_m"], "Same Tiers"),
        ("Unadjusted Historical Archive Readout", sc["reflex_raw"]["Zahodna Slovenija"]["liability_eur_m"], sc["reflex_raw"]["Zahodna Slovenija"]["tier_code"], sc["reflex_raw"]["Vzhodna Slovenija"]["liability_eur_m"], sc["reflex_raw"]["Vzhodna Slovenija"]["tier_code"], sc["reflex_raw"]["Zahodna Slovenija"]["liability_eur_m"] + sc["reflex_raw"]["Vzhodna Slovenija"]["liability_eur_m"], "Distorts Zahodna"),
        ("Standard Pooled ML + Nominal Expiry", sc["rigorous_ml_standard"]["Zahodna Slovenija"]["liability_eur_m"], sc["rigorous_ml_standard"]["Zahodna Slovenija"]["tier_code"], sc["rigorous_ml_standard"]["Vzhodna Slovenija"]["liability_eur_m"], sc["rigorous_ml_standard"]["Vzhodna Slovenija"]["tier_code"], sc["rigorous_ml_standard"]["Zahodna Slovenija"]["liability_eur_m"] + sc["rigorous_ml_standard"]["Vzhodna Slovenija"]["liability_eur_m"], "Distorts Both"),
    ]
    for idx, row_vals in enumerate(sens_rows, start=15):
        for ci, val in enumerate(row_vals, 1):
            ws1.cell(idx, ci, val)
            if ci in (2, 4, 6):
                ws1.cell(idx, ci).number_format = "#,##0.00"
    _style_table(ws1, 14, 19, 1, 7, st, num_cols={2, 4, 6})

    # Native BarChart comparing Projected Liability vs Statutory Cap
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "clustered"
    chart.title = "CY 2027 Projected Equalization Liability vs Assigned Statutory Cap (EUR M)"
    chart.y_axis.title = "EUR Millions"
    chart.x_axis.title = "Cohesion Treasury"
    chart.y_axis.scaling.min = 0
    chart.y_axis.scaling.max = 280
    # Small helper range for chart cleanliness (rows 22-24)
    ws1.cell(22, 1, "Treasury")
    ws1.cell(22, 2, "Projected Liability (EUR M)")
    ws1.cell(22, 3, "Assigned Reserve Cap (EUR M)")
    ws1.cell(23, 1, "=B8")
    ws1.cell(23, 2, "=I8")
    ws1.cell(23, 3, "=L8")
    ws1.cell(24, 1, "=B9")
    ws1.cell(24, 2, "=I9")
    ws1.cell(24, 3, "=L9")
    for r in (23, 24):
        ws1.cell(r, 2).number_format = "#,##0.00"
        ws1.cell(r, 3).number_format = "#,##0.0"
    _style_table(ws1, 22, 24, 1, 3, st, num_cols={2, 3})
    data_ref = Reference(ws1, min_col=2, min_row=22, max_col=3, max_row=24)
    cats_ref = Reference(ws1, min_col=1, min_row=23, max_row=24)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 16.5
    chart.height = 8.8
    ws1.add_chart(chart, "E21")

    # ------------------------------------------------------------------
    # Sheet 2: Cadastral Frame & Ceilings
    # ------------------------------------------------------------------
    ws2 = wb.create_sheet("Cadastral Frame & Ceilings")
    _prep_sheet(
        ws2,
        "Certified 2027 Cadastral Dwelling Stock & Parliamentary Reserve Ceiling Schedule",
        "Reconciled directly to cadastral_dwelling_frame_2027.xlsx and statutory_appropriation_bands_2027.json",
    )
    ws2["A4"] = "1. NUTS-2 Cohesion Treasury Cadastral Rollup"
    ws2["A4"].font = st["sec"]
    for ci, h in enumerate(["NUTS2 Code", "Cohesion Treasury", "Admin Center", "Certified 2027 Dwellings (k)", "National Share"], 1):
        ws2.cell(5, ci, h)
    ws2.cell(6, 1, "SI04")
    ws2.cell(6, 2, "Zahodna Slovenija")
    ws2.cell(6, 3, "Ljubljana")
    ws2.cell(6, 4, "=SUMIF(B11:B26,B6,E11:E26)")
    ws2.cell(6, 5, "=D6/$D$8")
    ws2.cell(7, 1, "SI03")
    ws2.cell(7, 2, "Vzhodna Slovenija")
    ws2.cell(7, 3, "Maribor")
    ws2.cell(7, 4, "=SUMIF(B11:B26,B7,E11:E26)")
    ws2.cell(7, 5, "=D7/$D$8")
    ws2.cell(8, 1, "SI0")
    ws2.cell(8, 2, "Republic of Slovenia (Total)")
    ws2.cell(8, 3, "Ljubljana")
    ws2.cell(8, 4, "=SUM(D6:D7)")
    ws2.cell(8, 5, "=SUM(E6:E7)")
    for r in (6, 7, 8):
        ws2.cell(r, 4).number_format = "#,##0.0"
        ws2.cell(r, 5).number_format = "0.0%"
    _style_table(ws2, 5, 8, 1, 5, st, num_cols={4, 5}, total_row=8)

    ws2["A9"] = "2. Municipal Cadastral Detail (16 Municipalities)"
    ws2["A9"].font = st["sec"]
    for ci, h in enumerate(["NUTS2 Code", "Cohesion Treasury", "NUTS3 Subregion", "Municipality Cluster", "Certified 2027 Dwellings (k)"], 1):
        ws2.cell(10, ci, h)
    for idx, m in enumerate(fig["municipalities"], start=11):
        ws2.cell(idx, 1, m["nuts2_code"])
        ws2.cell(idx, 2, m["treasury"])
        ws2.cell(idx, 3, m["nuts3_subregion"])
        ws2.cell(idx, 4, m["municipality"])
        ws2.cell(idx, 5, float(m["dwellings_k"]))
        ws2.cell(idx, 5).number_format = "#,##0.0"
    _style_table(ws2, 10, 26, 1, 5, st, num_cols={5})

    ws2["A25"] = ws2["A25"].value  # preserve row 25 data; place Tier schedule at row 26+? Wait: row 26 is last municipality!
    ws2["A28"] = "3. Statutory Appropriation Ceiling Tiers (DZ-RS-2026-418, Left-Inclusive EUR M)"
    # Wait: Summary sheet references rows 27-30! Let's put Tier header at row 28 -> wait let's check references in Sheet 1!
    # Sheet 1 referenced $A$27:$A$30 and $B$27:$B$30 and $E$27:$E$30! Let's place municipalities on rows 11-26, and let's put Tier schedule in cols G-K rows 5-9 OR move Tier schedule to rows 30-33 and update Sheet 1!
    # Cleanest: place Tier schedule at rows 30-33 (header row 29) and update Sheet 1 MATCH/INDEX to rows 30:33!

    ws2["A28"] = "3. Statutory Appropriation Ceiling Tiers (DZ-RS-2026-418, Left-Inclusive EUR M)"
    ws2["A28"].font = st["sec"]
    for ci, h in enumerate(["Tier Code", "Reserve Tier Name", "Lower Bound (EUR M)", "Upper Bound Excl. (EUR M)", "Statutory Cap (EUR M)"], 1):
        ws2.cell(29, ci, h)
    for idx, b in enumerate(bands, start=30):
        ws2.cell(idx, 1, b["tier_code"])
        ws2.cell(idx, 2, b["tier_name"])
        ws2.cell(idx, 3, float(b["min_liability_eur_m"]))
        ws2.cell(idx, 4, float(b["max_liability_eur_m_exclusive"]) if b["max_liability_eur_m_exclusive"] is not None else "Open")
        ws2.cell(idx, 5, float(b["statutory_appropriation_cap_eur_m"]))
        ws2.cell(idx, 3).number_format = "#,##0.0"
        if isinstance(ws2.cell(idx, 4).value, float):
            ws2.cell(idx, 4).number_format = "#,##0.0"
        ws2.cell(idx, 5).number_format = "#,##0.0"
    _style_table(ws2, 29, 33, 1, 5, st, num_cols={3, 4, 5})

    # Update Sheet 1 INDEX/MATCH to rows 30:33!
    for r in (8, 9):
        ws1.cell(r, 11, f'=INDEX(\'Cadastral Frame & Ceilings\'!$B$30:$B$33,MATCH(J{r},\'Cadastral Frame & Ceilings\'!$A$30:$A$33,0))')
        ws1.cell(r, 12, f'=INDEX(\'Cadastral Frame & Ceilings\'!$E$30:$E$33,MATCH(J{r},\'Cadastral Frame & Ceilings\'!$A$30:$A$33,0))')

    # Archive conformance table in rows 35-44
    ws2["A35"] = "4. Closed Archive Conformance & Deduplication Audit (as of 31 December 2026)"
    ws2["A35"].font = st["sec"]
    for ci, h in enumerate(["Source Archive", "Format", "Raw Records", "Deduplicated Records", "Duplicate Replays Removed", "Filing Role"], 1):
        ws2.cell(36, ci, h)
    audit_rows = [
        ("field_residency_audits_2024_2025.csv", "CSV", dg["S1"]["aud_raw_rows"], dg["S1"]["aud_dedup_rows"], "=C37-D37", "Primary Residence Calibration"),
        ("e_uprava_signs_of_life_2026.csv", "CSV", dg["S1"]["reg_raw_rows"], dg["S1"]["reg_dedup_rows"], "=C38-D38", "Primary Residence 2026 Target"),
        ("housing_entitlement_interviews_2026.tsv", "TSV", dg["S2"]["int_raw_rows"], dg["S2"]["int_dedup_rows"], "=C39-D39", "Household Entitlement 2026"),
        ("tax_verification_calibration_2025.csv", "CSV", dg["S2"]["cal_raw_rows"], dg["S2"]["cal_dedup_rows"], "=C40-D40", "Entitlement Tax Verification"),
        ("slovenia_permit_registry_2024_2026.sqlite", "SQLITE", dg["S3"]["n_permits"], dg["S3"]["n_permits"], 0, "Permit Survival Ledger"),
        ("utility_occupancy_snapshots_2025_2026.csv", "CSV", dg["S4"]["snap_raw_rows"], dg["S4"]["snap_dedup_rows"], "=C42-D42", "Utility Occupancy Snapshots"),
        ("municipal_utility_postings_2025_2026.csv", "CSV", dg["S4"]["post_raw_rows"], dg["S4"]["post_dedup_rows"], "=C43-D43", "Utility Billing Postings Ledger"),
    ]
    for idx, rv_row in enumerate(audit_rows, start=37):
        for ci, val in enumerate(rv_row, 1):
            ws2.cell(idx, ci, val)
            if ci in (3, 4, 5):
                ws2.cell(idx, ci).number_format = "#,##0"
    _style_table(ws2, 36, 43, 1, 6, st, num_cols={3, 4, 5})

    # ------------------------------------------------------------------
    # Sheet 3: Primary Residence Model
    # ------------------------------------------------------------------
    ws3 = wb.create_sheet("Primary Residence Model")
    _prep_sheet(
        ws3,
        "Habitual Primary-Residence Share Model (CY 2026 Two-Channel Signs-of-Life Deconvolution)",
        "Source: field_residency_audits_2024_2025.csv (48,000 audits) & e_uprava_signs_of_life_2026.csv (100,000 records)",
    )
    ws3["A5"] = "1. Treasury Primary-Residence Share Estimates (%)"
    ws3["A5"].font = st["sec"]
    for ci, h in enumerate([
        "Cohesion Treasury", "2026 eUprava Digital Share", "Filed Primary Share (%)",
        "Non-Resident Share (%)", "Estimator Band Low (%)", "Estimator Band High (%)",
        "Pooled Classifier (%)", "Arm Discriminative ML (%)",
    ], 1):
        ws3.cell(6, ci, h)
    for idx, t in enumerate(["Zahodna Slovenija", "Vzhodna Slovenija"], start=7):
        ws3.cell(idx, 1, t)
        ws3.cell(idx, 2, dg["S1"]["digital_share_2026"][t])
        ws3.cell(idx, 3, round(v["S1"]["S1_v01_arm_gauss_em"][t], 6))
        ws3.cell(idx, 4, f"=100-C{idx}")
        ws3.cell(idx, 5, sb["S1"][t][0])
        ws3.cell(idx, 6, sb["S1"][t][1])
        ws3.cell(idx, 7, round(rv["S1"]["pooled_logit_raw"][t], 4))
        ws3.cell(idx, 8, round(rv["S1"]["arm_disc_logit"][t], 4))
        ws3.cell(idx, 2).number_format = "0.0%"
        for c in range(3, 9):
            ws3.cell(idx, c).number_format = "0.00"
    _style_table(ws3, 6, 8, 1, 8, st, num_cols={2, 3, 4, 5, 6, 7, 8})

    ws3["A11"] = "2. Channel-Specific Audit Means & 2024->2025 Cross-Year Validation"
    ws3["A11"].font = st["sec"]
    for ci, h in enumerate(["Filing Channel & Verified Class", "Postal Receipt Index", "Digital Tax/Health Index", "Municipal Service Index"], 1):
        ws3.cell(12, ci, h)
    am = dg["S1"]["arm_means"]
    for idx, (lbl, vals) in enumerate([
        ("MUNICIPAL_DESK - Verified Primary Resident", am["desk_resident"]),
        ("MUNICIPAL_DESK - Non-Resident", am["desk_nonresident"]),
        ("EUPRAVA_DIGITAL - Verified Primary Resident", am["euprava_resident"]),
        ("EUPRAVA_DIGITAL - Non-Resident", am["euprava_nonresident"]),
    ], start=13):
        ws3.cell(idx, 1, lbl)
        for j, val in enumerate(vals, 2):
            ws3.cell(idx, j, val)
            ws3.cell(idx, j).number_format = "0.000"
    _style_table(ws3, 12, 16, 1, 4, st, num_cols={2, 3, 4})

    ws3["A18"] = "Channel Proxy Vector Rotation (deg)"
    ws3["B18"] = dg["S1"]["arm_rotation_deg"]
    ws3["A19"] = "2024->2025 Transfer MAE - Arm Prior-Shift EM (pp)"
    ws3["B19"] = dg["S1"]["bt25_mae_arm_em_pp"]
    ws3["A20"] = "2024->2025 Transfer MAE - Arm Discriminative Logit (pp)"
    ws3["B20"] = dg["S1"]["bt25_mae_arm_disc_pp"]
    ws3["A21"] = "2024->2025 Transfer MAE - Pooled Prior-Shift EM (pp)"
    ws3["B21"] = dg["S1"]["bt25_mae_pooled_em_pp"]
    for r in range(18, 22):
        ws3.cell(r, 1).font = st["bold"]
        ws3.cell(r, 2).number_format = "0.000"

    ws3["A24"] = "3. Alternative Channel-Stratified Prior-Shift Estimators (%)"
    ws3["A24"].font = st["sec"]
    for ci, h in enumerate(["Estimator Specification", "Zahodna Slovenija (%)", "Vzhodna Slovenija (%)"], 1):
        ws3.cell(25, ci, h)
    for idx, (k, d_map) in enumerate(v["S1"].items(), start=26):
        ws3.cell(idx, 1, ESTIMATOR_LABELS.get(k, k))
        ws3.cell(idx, 2, round(d_map["Zahodna Slovenija"], 4))
        ws3.cell(idx, 3, round(d_map["Vzhodna Slovenija"], 4))
        ws3.cell(idx, 2).number_format = "0.00"
        ws3.cell(idx, 3).number_format = "0.00"
    _style_table(ws3, 25, 25 + len(v["S1"]), 1, 3, st, num_cols={2, 3})

    # ------------------------------------------------------------------
    # Sheet 4: Household Entitlement
    # ------------------------------------------------------------------
    ws4 = wb.create_sheet("Household Entitlement")
    _prep_sheet(
        ws4,
        "Annual Statutory Household Entitlement Model (Mode-Specific Unfolding-Bracket Inversion)",
        "Source: housing_entitlement_interviews_2026.tsv (28,000 interviews) & tax_verification_calibration_2025.csv (5,000 re-verifications)",
    )
    ws4["A5"] = "1. Treasury Unanchored Annual Entitlement Estimates (EUR/household)"
    ws4["A5"].font = st["sec"]
    for ci, h in enumerate([
        "Cohesion Treasury", "2026 CATI Share", "Filed Entitlement (EUR/hh)",
        "Estimator Band Low (EUR)", "Estimator Band High (EUR)",
        "Raw Interview Mean (EUR)", "Pilot-CV OLS (EUR)", "Mode-Pooled Inversion (EUR)",
    ], 1):
        ws4.cell(6, ci, h)
    for idx, t in enumerate(["Zahodna Slovenija", "Vzhodna Slovenija"], start=7):
        ws4.cell(idx, 1, t)
        ws4.cell(idx, 2, dg["S2"]["cati_share_2026"][t])
        ws4.cell(idx, 3, round(v["S2"]["S2_v01_mode_struct_inv"][t], 6))
        ws4.cell(idx, 4, sb["S2"][t][0])
        ws4.cell(idx, 5, sb["S2"][t][1])
        ws4.cell(idx, 6, round(rv["S2"]["raw_interview_mean"][t], 2))
        ws4.cell(idx, 7, round(rv["S2"]["pilot_cv_ols"][t], 2))
        ws4.cell(idx, 8, round(rv["S2"]["one_fact_pooled_mode_g"][t], 2))
        ws4.cell(idx, 2).number_format = "0.0%"
        for c in range(3, 9):
            ws4.cell(idx, c).number_format = "#,##0.00"
    _style_table(ws4, 6, 8, 1, 8, st, num_cols={2, 3, 4, 5, 6, 7, 8})

    ws4["A11"] = "2. Anchoring Slope Identification & 2025 Calibration Diagnostics"
    ws4["A11"].font = st["sec"]
    for ci, h in enumerate(["Diagnostic Metric", "Value"], 1):
        ws4.cell(12, ci, h)
    diag2_rows = [
        ("CATI Telephone Anchoring Pull (2026 prompts)", dg["S2"]["gamma_cati_full"]),
        ("CAPI Tablet Anchoring Pull (2026 prompts)", dg["S2"]["gamma_capi_full"]),
        ("Mode-Pooled Calibration Slope (ignoring mode)", dg["S2"]["gamma_pooled_mode"]),
        ("2025 Tax Calibration Sample Mean (EUR/hh)", dg["S2"]["pilot_mean_eur"]),
        ("5-Fold Pilot CV RMSE - Supervised OLS (EUR)", dg["S2"]["pilot_cv_rmse_ols_eur"]),
        ("5-Fold Pilot CV RMSE - Structural Inversion (EUR)", dg["S2"]["pilot_cv_rmse_inv_eur"]),
        ("Upper-Tail Stratum Bias - Supervised OLS (EUR)", dg["S2"]["outer_hi_bias_ols_eur"]),
        ("Upper-Tail Stratum Bias - Structural Inversion (EUR)", dg["S2"]["outer_hi_bias_inv_eur"]),
    ]
    for idx, (lbl, val) in enumerate(diag2_rows, start=13):
        ws4.cell(idx, 1, lbl)
        ws4.cell(idx, 2, val)
        ws4.cell(idx, 2).number_format = "0.0000" if abs(val) < 2.0 else "#,##0.00"
    _style_table(ws4, 12, 20, 1, 2, st, num_cols={2})

    ws4["A23"] = "3. Alternative Mode-Specific Structural Inversion Estimators (EUR/hh)"
    ws4["A23"].font = st["sec"]
    for ci, h in enumerate(["Estimator Specification", "Zahodna Slovenija (EUR)", "Vzhodna Slovenija (EUR)"], 1):
        ws4.cell(24, ci, h)
    for idx, (k, d_map) in enumerate(v["S2"].items(), start=25):
        ws4.cell(idx, 1, ESTIMATOR_LABELS.get(k, k))
        ws4.cell(idx, 2, round(d_map["Zahodna Slovenija"], 2))
        ws4.cell(idx, 3, round(d_map["Vzhodna Slovenija"], 2))
        ws4.cell(idx, 2).number_format = "#,##0.00"
        ws4.cell(idx, 3).number_format = "#,##0.00"
    _style_table(ws4, 24, 24 + len(v["S2"]), 1, 3, st, num_cols={2, 3})

    # ------------------------------------------------------------------
    # Sheet 5: Permit Duration Ledger
    # ------------------------------------------------------------------
    ws5 = wb.create_sheet("Permit Duration Ledger")
    _prep_sheet(
        ws5,
        "CY 2027 Temporary-Residency Permit Overcoverage Model (Competing-Risk Survival)",
        "Source: slovenia_permit_registry_2024_2026.sqlite (permits & permit_status_events; 15 households per permit record)",
    )
    ws5["A5"] = "1. Treasury CY 2027 Expected Permit Overcoverage (Thousands of Households)"
    ws5["A5"].font = st["sec"]
    for ci, h in enumerate([
        "Cohesion Treasury", "Active Std / Blue Records", "Filed Permit Overcoverage (k)",
        "Estimator Band Low (k)", "Estimator Band High (k)",
        "Nominal 2027 Expiry (k)", "Class-Pooled Survival (k)", "2026 Static Snapshot (k)",
    ], 1):
        ws5.cell(6, ci, h)
    for idx, t in enumerate(["Zahodna Slovenija", "Vzhodna Slovenija"], start=7):
        ac = dg["S3"]["active_counts"][t]
        ws5.cell(idx, 1, t)
        ws5.cell(idx, 2, f"{ac['active_std']:,} / {ac['active_blue']:,}")
        ws5.cell(idx, 3, round(v["S3"]["S3_v01_discrete_cr_mle"][t], 6))
        ws5.cell(idx, 4, sb["S3"][t][0])
        ws5.cell(idx, 5, sb["S3"][t][1])
        ws5.cell(idx, 6, round(rv["S3"]["nominal_expiry_rollout"][t], 4))
        ws5.cell(idx, 7, round(rv["S3"]["one_fact_pooled_class"][t], 4))
        ws5.cell(idx, 8, round(rv["S3"]["static_2026_snapshot"][t], 4))
        for c in range(3, 9):
            ws5.cell(idx, c).number_format = "#,##0.00"
    _style_table(ws5, 6, 8, 1, 8, st, num_cols={3, 4, 5, 6, 7, 8})

    ws5["A11"] = "2. Fitted Permit-Class Competing-Risk Parameters & 2026 Cohort Validation"
    ws5["A11"].font = st["sec"]
    for ci, h in enumerate(["Permit Class", "Monthly Early-Exit Hazard", "Expiry Unrenewed Lapse Prob.", "Expiry Grace-Deferral Prob."], 1):
        ws5.cell(12, ci, h)
    ws5.cell(13, 1, "STANDARD_WORK")
    ws5.cell(13, 2, dg["S3"]["h_early_std_mo"])
    ws5.cell(13, 3, dg["S3"]["p_lapse_std"])
    ws5.cell(13, 4, dg["S3"]["p_grace_by_class"]["STANDARD_WORK"])
    ws5.cell(14, 1, "EU_BLUE_CARD")
    ws5.cell(14, 2, dg["S3"]["h_early_blue_mo"])
    ws5.cell(14, 3, dg["S3"]["p_lapse_blue"])
    ws5.cell(14, 4, dg["S3"]["p_grace_by_class"]["EU_BLUE_CARD"])
    for r in (13, 14):
        ws5.cell(r, 2).number_format = "0.000%"
        ws5.cell(r, 3).number_format = "0.0%"
        ws5.cell(r, 4).number_format = "0.0%"
    _style_table(ws5, 12, 14, 1, 4, st, num_cols={2, 3, 4})

    ws5["A16"] = "Closed 2026 Cohort MAE - Competing-Risk Survival (k)"
    ws5["B16"] = dg["S3"]["bt26_mae_surv_k"]
    ws5["A17"] = "Closed 2026 Cohort MAE - Nominal Expiry Rollout (k)"
    ws5["B17"] = dg["S3"]["bt26_mae_nom_k"]
    for r in (16, 17):
        ws5.cell(r, 1).font = st["bold"]
        ws5.cell(r, 2).number_format = "0.000"

    ws5["A20"] = "3. Alternative Competing-Risk Survival Specifications (Thousands of Households)"
    ws5["A20"].font = st["sec"]
    for ci, h in enumerate(["Estimator Specification", "Zahodna Slovenija (k)", "Vzhodna Slovenija (k)"], 1):
        ws5.cell(21, ci, h)
    for idx, (k, d_map) in enumerate(v["S3"].items(), start=22):
        ws5.cell(idx, 1, ESTIMATOR_LABELS.get(k, k))
        ws5.cell(idx, 2, round(d_map["Zahodna Slovenija"], 4))
        ws5.cell(idx, 3, round(d_map["Vzhodna Slovenija"], 4))
        ws5.cell(idx, 2).number_format = "#,##0.00"
        ws5.cell(idx, 3).number_format = "#,##0.00"
    _style_table(ws5, 21, 21 + len(v["S3"]), 1, 3, st, num_cols={2, 3})

    # ------------------------------------------------------------------
    # Sheet 6: Utility Occupancy Model
    # ------------------------------------------------------------------
    ws6 = wb.create_sheet("Utility Occupancy Model")
    _prep_sheet(
        ws6,
        "Active Dwelling Occupancy Model (Post-Cutoff Utility Billing Accrual Conservation)",
        "Source: utility_occupancy_snapshots_2025_2026.csv (40,000 snapshots) & municipal_utility_postings_2025_2026.csv (160,000 postings)",
    )
    ws6["A5"] = "1. Treasury Active Dwelling Occupancy Share Estimates (%)"
    ws6["A5"].font = st["sec"]
    for ci, h in enumerate([
        "Cohesion Treasury", "Mean 2026 Water / Heat Cutoff Lag (d)", "Filed Active Occupancy (%)",
        "Vacancy Rate (%)", "Estimator Band Low (%)", "Estimator Band High (%)",
        "Raw Snapshot Logit (%)", "Static Aggregate Logit (%)",
    ], 1):
        ws6.cell(6, ci, h)
    for idx, t in enumerate(["Zahodna Slovenija", "Vzhodna Slovenija"], start=7):
        gs = dg["S4"]["gap_summary_2026"][t]
        ws6.cell(idx, 1, t)
        ws6.cell(idx, 2, f"{gs['mean_gap_water_days']:.1f} d / {gs['mean_gap_heat_days']:.1f} d")
        ws6.cell(idx, 3, round(v["S4"]["S4_v01_logit_rebuilt"][t], 6))
        ws6.cell(idx, 4, f"=100-C{idx}")
        ws6.cell(idx, 5, sb["S4"][t][0])
        ws6.cell(idx, 6, sb["S4"][t][1])
        ws6.cell(idx, 7, round(rv["S4"]["raw_usnap_logit"][t], 4))
        ws6.cell(idx, 8, round(rv["S4"]["usnap_plus_static_agg"][t], 4))
        for c in range(3, 9):
            ws6.cell(idx, c).number_format = "0.00"
    _style_table(ws6, 6, 8, 1, 8, st, num_cols={3, 4, 5, 6, 7, 8})

    ws6["A11"] = "2. Billing Conservation Slopes & 2025 5-Fold CV Log-Loss Diagnostics"
    ws6["A11"].font = st["sec"]
    for ci, h in enumerate(["Diagnostic Metric", "Value"], 1):
        ws6.cell(12, ci, h)
    diag4_rows = [
        ("Water Accrual Conservation Slope (expected -1.000)", dg["S4"]["cons_slope_water"]),
        ("Heating Accrual Conservation Slope (expected -1.000)", dg["S4"]["cons_slope_heat"]),
        ("2025 5-Fold CV Log-Loss - Raw Posted Snapshot", dg["S4"]["cv_logloss_snap"]),
        ("2025 5-Fold CV Log-Loss - Static Ledger Totals", dg["S4"]["cv_logloss_agg"]),
        ("2025 5-Fold CV Log-Loss - Rebuilt Consumption", dg["S4"]["cv_logloss_rebuilt"]),
        ("CV Log-Loss Gain - Static Totals vs Snapshot", dg["S4"]["agg_gain"]),
        ("CV Log-Loss Gain - Rebuilt Accruals vs Snapshot", dg["S4"]["rebuilt_gain"]),
    ]
    for idx, (lbl, val) in enumerate(diag4_rows, start=13):
        ws6.cell(idx, 1, lbl)
        ws6.cell(idx, 2, val)
        ws6.cell(idx, 2).number_format = "0.00000"
    _style_table(ws6, 12, 19, 1, 2, st, num_cols={2})

    ws6["A22"] = "3. Alternative Rebuilt-Occupancy Specifications (%)"
    ws6["A22"].font = st["sec"]
    for ci, h in enumerate(["Estimator Specification", "Zahodna Slovenija (%)", "Vzhodna Slovenija (%)"], 1):
        ws6.cell(23, ci, h)
    for idx, (k, d_map) in enumerate(v["S4"].items(), start=24):
        ws6.cell(idx, 1, ESTIMATOR_LABELS.get(k, k))
        ws6.cell(idx, 2, round(d_map["Zahodna Slovenija"], 4))
        ws6.cell(idx, 3, round(d_map["Vzhodna Slovenija"], 4))
        ws6.cell(idx, 2).number_format = "0.00"
        ws6.cell(idx, 3).number_format = "0.00"
    _style_table(ws6, 23, 23 + len(v["S4"]), 1, 3, st, num_cols={2, 3})

    for ws in wb.worksheets:
        _fit_cols(ws)
        ws.freeze_panes = "A8" if ws.title == "Equalization Summary" else "A6"

    wb.save(out_path)
    _recalc_with_calc(out_path)
    stamp = dt.datetime(2026, 12, 31, 13, 40, 0, tzinfo=LJU)
    iso_z = stamp.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    postprocess.normalize_ooxml(
        out_path,
        creator="Mojca Kolar",
        last_by="Borut Zupan",
        created=iso_z,
        modified=iso_z,
        title="Slovenia CY 2027 Municipal Housing Equalization Appropriation Model",
        excel=True,
        company=ORG,
    )


def build_json_manifest(fig, out_path):
    tr = fig["treasuries"]
    sb = fig["step_bands"]
    payload = {
        "resolution_ref": "DZ-RS-2026-418",
        "filing_authority": "Statistical Office of Slovenia - Register Transition Directorate",
        "filing_year": 2027,
        "as_of_date": "2026-12-31",
        "currency": "EUR",
        "recommendation": (
            f"Assign Zahodna Slovenija to {tr['Zahodna Slovenija']['tier_code']} ({tr['Zahodna Slovenija']['tier_name']}, "
            f"EUR 205.0M to <230.0M) at EUR {tr['Zahodna Slovenija']['liability_eur_m']:.2f}M and Vzhodna Slovenija to "
            f"{tr['Vzhodna Slovenija']['tier_code']} ({tr['Vzhodna Slovenija']['tier_name']}, EUR 230.0M to <255.0M) "
            f"at EUR {tr['Vzhodna Slovenija']['liability_eur_m']:.2f}M."
        ),
        "national_summary": {
            "certified_dwellings_k": round(sum(fig["frame_k"].values()), 1),
            "eligible_households_k": round(fig["national_eligible_k"], 2),
            "projected_liability_eur_m": round(fig["national_liability_eur_m"], 2),
            "combined_statutory_cap_eur_m": round(fig["national_appropriation_cap_eur_m"], 1),
        },
        "cohesion_treasuries": [
            {
                "treasury": t,
                "nuts2_code": tr[t]["nuts2_code"],
                "assigned_tier_code": tr[t]["tier_code"],
                "assigned_tier_name": tr[t]["tier_name"],
                "statutory_appropriation_cap_eur_m": tr[t]["appropriation_cap_eur_m"],
                "certified_2027_dwellings_k": tr[t]["dwellings_k"],
                "primary_residence_share_pct": round(tr[t]["primary_share_pct"], 2),
                "primary_residence_band_pct": sb["S1"][t],
                "active_occupancy_share_pct": round(tr[t]["active_occupancy_pct"], 2),
                "active_occupancy_band_pct": sb["S4"][t],
                "permit_overcoverage_k": round(tr[t]["permit_lapse_k"], 2),
                "permit_overcoverage_band_k": sb["S3"][t],
                "eligible_households_k": round(tr[t]["eligible_households_k"], 2),
                "annual_entitlement_eur": round(tr[t]["entitlement_eur"], 2),
                "annual_entitlement_band_eur": sb["S2"][t],
                "projected_liability_eur_m": round(tr[t]["liability_eur_m"], 2),
                "headroom_to_nearest_band_eur_m": round(tr[t]["headroom_to_nearest_band_eur_m"], 2),
                "estimator_liability_range_eur_m": [
                    round(tr[t]["variant_liability_min_eur_m"], 2),
                    round(tr[t]["variant_liability_max_eur_m"], 2),
                ],
            }
            for t in ["Zahodna Slovenija", "Vzhodna Slovenija"]
        ],
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")


def build_golden():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        fig = json.load(f)
    gold_dir = os.path.join(TASK_DIR, "golden")
    if os.path.isdir(gold_dir):
        shutil.rmtree(gold_dir)
    os.makedirs(gold_dir, exist_ok=True)

    xl_path = os.path.join(gold_dir, "slovenia_2027_housing_equalization_model.xlsx")
    js_path = os.path.join(gold_dir, "slovenia_2027_equalization_filing.json")
    build_workbook(fig, xl_path)
    build_json_manifest(fig, js_path)

    stamps = {
        "slovenia_2027_housing_equalization_model.xlsx": dt.datetime(2026, 12, 31, 13, 40, 0, tzinfo=LJU),
        "slovenia_2027_equalization_filing.json": dt.datetime(2026, 12, 31, 14, 5, 0, tzinfo=LJU),
    }
    for fn, stmp in stamps.items():
        ts = stmp.timestamp()
        os.utime(os.path.join(gold_dir, fn), (ts, ts))

    zip_path = os.path.join(TASK_DIR, "golden.zip")
    postprocess.zip_folder(gold_dir, zip_path, prefix="", zone="Europe/Ljubljana")
    print(f"Built golden deliverables -> {zip_path}")


if __name__ == "__main__":
    build_golden()
