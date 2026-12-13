#!/usr/bin/env python3
"""Build golden deliverables for ag_task2 v6 (Statistical Office of Slovenia - CY 2027 Housing Equalization Filing):
  1. slovenia_2027_housing_equalization_model.xlsx (5 authentic domain-native tabs, Calc-cached <v> formulas, BarChart)
  2. slovenia_2027_equalization_filing.json (machine-readable parliamentary budget submission manifest)
  3. ag_task2/golden.zip (deterministic archive with distinct Europe/Ljubljana timestamps)

Zero house-template tabs or jargon: NO Step1-3, NO Falsification, NO Variant/Method Grid/Drop-One/Routes tabs!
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
    with tempfile.TemporaryDirectory(prefix="calc_ag2v6_gold_") as tmp:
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


def _fit_cols(ws, min_w=12, max_w=42, col_a_max=56):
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
    "S1_v07_arm_shrink_em": "Channel-Stratified 10%-Shrunk Cov EM",
    "S1_v08_arm_split_em": "Split-Channel Weighted Prior-Shift EM",
    "S1_v09_arm_25cal_em": "2025-Audit Calibrated Channel EM",
    "S1_v10_arm_24cal_em": "2024-Audit Calibrated Channel EM",
    "S1_v11_arm_mlls_newton": "Channel-Stratified L2 MLLS Newton",
    "S1_v12_arm_proj_hist_em": "1D LDA-Projected Histogram EM",
    "S2_v01_cos_het_mle": "Heteroscedastic Block-Size Gaussian MLE (Filed)",
    "S2_v02_cos_reml": "Restricted Maximum Likelihood (REML)",
    "S2_v03_cos_wls_sqres": "IRWLS Squared-Residual Scaling on 1/n",
    "S2_v04_cos_ols_binvar": "Binned Sample Variance OLS on 1/n",
    "S2_v05_cos_wls_binvar": "Binned Sample Variance Inverse-Var WLS",
    "S2_v06_cos_huber_binvar": "Huber-Robust Binned Variance Scaling",
    "S2_v07_cos_mad_scale": "MAD-Implied Robust Variance Scaling",
    "S2_v08_cos_iqr_scale": "IQR-Implied Robust Variance Scaling",
    "S2_v09_cos_eb_block_post": "Empirical Bayes Conditional Block Posterior",
    "S2_v10_cos_split_size_mle": "Split-Size Subset MLE (n in {4, 6, 16, 48})",
    "S2_v11_cos_student_t30": "Student-t (df = 30) Change-of-Support",
    "S2_v12_cos_gram_charlier": "Data-Driven 3rd-Cumulant Gram-Charlier",
    "S3_v01_np3v_bin8_em": "Nonparametric 8-Bin Three-View EM (Filed)",
    "S3_v02_np3v_bin5_em": "Nonparametric 5-Bin Three-View EM",
    "S3_v03_np3v_bin6_em": "Nonparametric 6-Bin Three-View EM",
    "S3_v04_np3v_bin10_em": "Nonparametric 10-Bin Three-View EM",
    "S3_v05_np3v_bin12_em": "Nonparametric 12-Bin Three-View EM",
    "S3_v06_np3v_bin16_em": "Nonparametric 16-Bin Three-View EM",
    "S3_v07_spectral_svd_b8": "Rank-2 Three-View Spectral Tensor SVD (B = 8)",
    "S3_v08_spectral_svd_b6": "Rank-2 Three-View Spectral Tensor SVD (B = 6)",
    "S3_v09_benaglia_kde_npem": "Reflected-Kernel Smooth KDE Three-View EM",
    "S3_v10_mom3_rank_exact": "Exact 3rd-Order Cross-Moment Ratio (Ranks)",
    "S3_v11_mom3_tanh_exact": "Exact 3rd-Order Cross-Moment Ratio (Tanh)",
    "S3_v12_lazarsfeld_q50": "Lazarsfeld Binary 3-View Inversion (Median)",
}


def build_workbook(fig, out_path):
    wb = openpyxl.Workbook()
    tr = fig["treasuries"]
    dg = fig["diagnostics"]
    v = fig["variants"]
    rv = fig["rivals"]
    bands = fig["bands"]
    sb = fig["step_bands"]

    z = tr["Zahodna Slovenija"]
    e = tr["Vzhodna Slovenija"]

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
        f"Assign Zahodna Slovenija to {z['tier_code']} ({z['tier_name']}, EUR 235.0 million to <265.0 million; "
        f"projected EUR {z['liability_eur_m']:.2f} million) and Vzhodna Slovenija to {e['tier_code']} "
        f"({e['tier_name']}, EUR 205.0 million to <235.0 million; projected EUR {e['liability_eur_m']:.2f} million). "
        f"National liability: EUR {fig['national_liability_eur_m']:.2f} million."
    )
    ws1["B4"].font = st["bold"]

    ws1["A6"] = "1. CY 2027 Statutory Equalization Liability Build and Reserve Ceiling Tier Assignment"
    ws1["A6"].font = st["sec"]
    hdr1 = [
        "Cohesion Treasury", "NUTS2", "Certified Dwellings (k)", "Primary Residence (%)",
        "Active Occupancy (%)", "Eligible Households (k)", "Annual Entitlement (EUR/hh)",
        "Projected Liability (EUR M)", "Assigned Tier", "Statutory Tier Name", "Statutory Cap (EUR M)",
    ]
    for ci, h in enumerate(hdr1, 1):
        ws1.cell(7, ci, h)

    # Row 8: Zahodna Slovenija (live cross-sheet formulas!)
    ws1.cell(8, 1, "Zahodna Slovenija")
    ws1.cell(8, 2, "SI04")
    ws1.cell(8, 3, "='Cadastral Frame & Ceilings'!D6")
    ws1.cell(8, 4, "='Primary Residence Model'!B6")
    ws1.cell(8, 5, "='Utility Occupancy Model'!B6")
    ws1.cell(8, 6, "=C8*(D8/100)*(E8/100)")
    ws1.cell(8, 7, "='Household Entitlement Model'!B6")
    ws1.cell(8, 8, "=F8*G8/1000")
    ws1.cell(8, 9, '=IF(H8<205,"Tier I",IF(H8<235,"Tier II",IF(H8<265,"Tier III","Tier IV")))')
    ws1.cell(8, 10, '=IF(H8<205,"Standard Reserve",IF(H8<235,"Enhanced Reserve",IF(H8<265,"Expanded Reserve","Emergency Reserve")))')
    ws1.cell(8, 11, "=IF(H8<205,205,IF(H8<235,235,IF(H8<265,265,305)))")

    # Row 9: Vzhodna Slovenija
    ws1.cell(9, 1, "Vzhodna Slovenija")
    ws1.cell(9, 2, "SI03")
    ws1.cell(9, 3, "='Cadastral Frame & Ceilings'!D7")
    ws1.cell(9, 4, "='Primary Residence Model'!C6")
    ws1.cell(9, 5, "='Utility Occupancy Model'!C6")
    ws1.cell(9, 6, "=C9*(D9/100)*(E9/100)")
    ws1.cell(9, 7, "='Household Entitlement Model'!C6")
    ws1.cell(9, 8, "=F9*G9/1000")
    ws1.cell(9, 9, '=IF(H9<205,"Tier I",IF(H9<235,"Tier II",IF(H9<265,"Tier III","Tier IV")))')
    ws1.cell(9, 10, '=IF(H9<205,"Standard Reserve",IF(H9<235,"Enhanced Reserve",IF(H9<265,"Expanded Reserve","Emergency Reserve")))')
    ws1.cell(9, 11, "=IF(H9<205,205,IF(H9<235,235,IF(H9<265,265,305)))")

    # Row 10: Republic of Slovenia (Total)
    ws1.cell(10, 1, "Republic of Slovenia (Total)")
    ws1.cell(10, 2, "SI0")
    ws1.cell(10, 3, "=SUM(C8:C9)")
    ws1.cell(10, 4, "=(C8*D8+C9*D9)/C10")
    ws1.cell(10, 5, "=(C8*E8+C9*E9)/C10")
    ws1.cell(10, 6, "=SUM(F8:F9)")
    ws1.cell(10, 7, "=H10*1000/F10")
    ws1.cell(10, 8, "=SUM(H8:H9)")
    ws1.cell(10, 9, "Tier III + Tier II")
    ws1.cell(10, 10, "Combined National Reserve")
    ws1.cell(10, 11, "=SUM(K8:K9)")

    for r in (8, 9, 10):
        ws1.cell(r, 3).number_format = "#,##0.0"
        ws1.cell(r, 4).number_format = "0.00"
        ws1.cell(r, 5).number_format = "0.00"
        ws1.cell(r, 6).number_format = "#,##0.00"
        ws1.cell(r, 7).number_format = "#,##0.00"
        ws1.cell(r, 8).number_format = "#,##0.00"
        ws1.cell(r, 11).number_format = "#,##0.0"
    _style_table(ws1, 7, 10, 1, 11, st, num_cols={3, 4, 5, 6, 7, 8, 11}, total_row=10)
    ws1.cell(8, 9).fill = st["tier3_fill"]
    ws1.cell(8, 9).font = st["navy_bold"]
    ws1.cell(9, 9).fill = st["tier2_fill"]
    ws1.cell(9, 9).font = st["navy_bold"]

    # Section 2: Sensitivity Ranges & Boundary Headroom
    ws1["A12"] = "2. Estimator Sensitivity Ranges and Statutory Boundary Headroom"
    ws1["A12"].font = st["sec"]
    hdr2 = [
        "Cohesion Treasury", "Eligible Low (k)", "Eligible Filed (k)", "Eligible High (k)",
        "Liability Low (EUR M)", "Liability Filed (EUR M)", "Liability High (EUR M)",
        "Nearest Statutory Line (EUR M)", "Headroom to Line (EUR M)", "Tier Stable Across All Estimators",
    ]
    for ci, h in enumerate(hdr2, 1):
        ws1.cell(13, ci, h)
    ws1.cell(14, 1, "Zahodna Slovenija")
    ws1.cell(14, 2, z["variant_eligible_min_k"])
    ws1.cell(14, 3, "=F8")
    ws1.cell(14, 4, z["variant_eligible_max_k"])
    ws1.cell(14, 5, z["variant_liability_min_eur_m"])
    ws1.cell(14, 6, "=H8")
    ws1.cell(14, 7, z["variant_liability_max_eur_m"])
    ws1.cell(14, 8, 265.0)
    ws1.cell(14, 9, "=MIN(ABS(H8-235),ABS(265-H8))")
    ws1.cell(14, 10, "Yes - Tier III across entire range")

    ws1.cell(15, 1, "Vzhodna Slovenija")
    ws1.cell(15, 2, e["variant_eligible_min_k"])
    ws1.cell(15, 3, "=F9")
    ws1.cell(15, 4, e["variant_eligible_max_k"])
    ws1.cell(15, 5, e["variant_liability_min_eur_m"])
    ws1.cell(15, 6, "=H9")
    ws1.cell(15, 7, e["variant_liability_max_eur_m"])
    ws1.cell(15, 8, 235.0)
    ws1.cell(15, 9, "=MIN(ABS(H9-205),ABS(235-H9))")
    ws1.cell(15, 10, "Yes - Tier II across entire range")

    for r in (14, 15):
        for c in (2, 3, 4, 5, 6, 7, 9):
            ws1.cell(r, c).number_format = "#,##0.00"
        ws1.cell(r, 8).number_format = "#,##0.0"
    _style_table(ws1, 13, 15, 1, 10, st, num_cols={2, 3, 4, 5, 6, 7, 8, 9})

    # Section 3: Comparison against Unadjusted Specifications (Chart Source)
    ws1["A18"] = "3. Filed Estimate vs Unadjusted Alternative Specifications (EUR Millions)"
    ws1["A18"].font = st["sec"]
    hdr3 = ["Specification", "Zahodna Slovenija (EUR M)", "Vzhodna Slovenija (EUR M)", "Zahodna Tier", "Vzhodna Tier"]
    for ci, h in enumerate(hdr3, 1):
        ws1.cell(19, ci, h)
    sc = fig["scenarios"]
    comp_rows = [
        ("Filed Register (Golden)", "=H8", "=H9", z["tier_code"], e["tier_code"]),
        ("Year-Trend + n=4 + QT-GMM", sc["rigorous_standard_ml"]["Zahodna_eur_m"], sc["rigorous_standard_ml"]["Vzhodna_eur_m"], sc["rigorous_standard_ml"]["Zahodna_tier"], sc["rigorous_standard_ml"]["Vzhodna_tier"]),
        ("Hist Audit + Block + GMM", sc["reflex_naive_pipeline"]["Zahodna_eur_m"], sc["reflex_naive_pipeline"]["Vzhodna_eur_m"], sc["reflex_naive_pipeline"]["Zahodna_tier"], sc["reflex_naive_pipeline"]["Vzhodna_tier"]),
        ("Year-Trend Logit (S1)", sc["drop_s1_year_extrap"]["Zahodna_eur_m"], sc["drop_s1_year_extrap"]["Vzhodna_eur_m"], sc["drop_s1_year_extrap"]["Zahodna_tier"], sc["drop_s1_year_extrap"]["Vzhodna_tier"]),
        ("Block Plug-In (S2)", sc["drop_s2_naive_plugin"]["Zahodna_eur_m"], sc["drop_s2_naive_plugin"]["Vzhodna_eur_m"], sc["drop_s2_naive_plugin"]["Zahodna_tier"], sc["drop_s2_naive_plugin"]["Vzhodna_tier"]),
        ("QT-Normal GMM (S3)", sc["drop_s3_gmm_qt_diag"]["Zahodna_eur_m"], sc["drop_s3_gmm_qt_diag"]["Vzhodna_eur_m"], sc["drop_s3_gmm_qt_diag"]["Zahodna_tier"], sc["drop_s3_gmm_qt_diag"]["Vzhodna_tier"]),
    ]
    for idx, (lbl, zv, ev, zt, et) in enumerate(comp_rows, start=20):
        ws1.cell(idx, 1, lbl)
        ws1.cell(idx, 2, zv)
        ws1.cell(idx, 3, ev)
        ws1.cell(idx, 4, zt)
        ws1.cell(idx, 5, et)
        ws1.cell(idx, 2).number_format = "#,##0.00"
        ws1.cell(idx, 3).number_format = "#,##0.00"
    _style_table(ws1, 19, 25, 1, 5, st, num_cols={2, 3})

    chart = BarChart()
    chart.type = "col"
    chart.grouping = "clustered"
    chart.title = "CY 2027 Projected Liability by Specification (EUR Millions)"
    chart.y_axis.title = "EUR Millions"
    chart.y_axis.scaling.min = 0
    chart.y_axis.scaling.max = 320
    data_ref = Reference(ws1, min_col=2, max_col=3, min_row=19, max_row=25)
    cats_ref = Reference(ws1, min_col=1, min_row=20, max_row=25)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 21.5
    chart.height = 11.5
    chart.legend.position = "t"
    ws1.add_chart(chart, "G18")
    _fit_cols(ws1, min_w=13, max_w=42, col_a_max=54)

    # ------------------------------------------------------------------
    # Sheet 2: Cadastral Frame & Ceilings
    # ------------------------------------------------------------------
    ws2 = wb.create_sheet("Cadastral Frame & Ceilings")
    st2 = _prep_sheet(
        ws2,
        "Certified 2027 Cadastral Dwelling Frame & Statutory Appropriation Tiers",
        "Sources: cadastral_dwelling_frame_2027.xlsx & statutory_appropriation_bands_2027.json (Resolution DZ-RS-2026-418)",
    )
    ws2["A4"] = "1. Certified NUTS-2 Cohesion Treasury Dwelling Stock"
    ws2["A4"].font = st2["sec"]
    for ci, h in enumerate(["NUTS2 Code", "Cohesion Treasury", "Administrative Center", "Certified 2027 Dwellings (k)", "Share of National Stock"], 1):
        ws2.cell(5, ci, h)
    ws2.cell(6, 1, "SI04"); ws2.cell(6, 2, "Zahodna Slovenija"); ws2.cell(6, 3, "Ljubljana"); ws2.cell(6, 4, "=SUMIF(B12:B27,B6,E12:E27)"); ws2.cell(6, 5, "=D6/$D$8")
    ws2.cell(7, 1, "SI03"); ws2.cell(7, 2, "Vzhodna Slovenija"); ws2.cell(7, 3, "Maribor"); ws2.cell(7, 4, "=SUMIF(B12:B27,B7,E12:E27)"); ws2.cell(7, 5, "=D7/$D$8")
    ws2.cell(8, 1, "SI0"); ws2.cell(8, 2, "Republic of Slovenia (Total)"); ws2.cell(8, 3, "Ljubljana"); ws2.cell(8, 4, "=SUM(D6:D7)"); ws2.cell(8, 5, "=SUM(E6:E7)")
    for r in (6, 7, 8):
        ws2.cell(r, 4).number_format = "#,##0.0"
        ws2.cell(r, 5).number_format = "0.0%"
    _style_table(ws2, 5, 8, 1, 5, st2, num_cols={4, 5}, total_row=8)

    ws2["A10"] = "2. Municipal Cadastral Dwelling Stock Rollup (16 Municipality Clusters)"
    ws2["A10"].font = st2["sec"]
    for ci, h in enumerate(["NUTS2", "Cohesion Treasury", "NUTS3", "Municipality Cluster", "Certified 2027 Dwellings (k)"], 1):
        ws2.cell(11, ci, h)
    for idx, m in enumerate(fig["municipalities"], start=12):
        ws2.cell(idx, 1, m["nuts2"])
        ws2.cell(idx, 2, m["treasury"])
        ws2.cell(idx, 3, m["nuts3"])
        ws2.cell(idx, 4, m["municipality"])
        ws2.cell(idx, 5, m["dwellings_k"])
        ws2.cell(idx, 5).number_format = "#,##0.0"
    ws2.cell(28, 4, "Total National Frame")
    ws2.cell(28, 5, "=SUM(E12:E27)")
    ws2.cell(28, 5).number_format = "#,##0.0"
    _style_table(ws2, 11, 28, 1, 5, st2, num_cols={5}, total_row=28)

    ws2["G4"] = "3. Binding CY 2027 Parliamentary Appropriation Ceiling Tiers"
    ws2["G4"].font = st2["sec"]
    for ci, h in enumerate(["Tier Code", "Statutory Name", "Lower Bound (EUR M, incl.)", "Upper Bound (EUR M, excl.)", "Statutory Cap (EUR M)"], 7):
        ws2.cell(5, ci, h)
    for idx, b in enumerate(bands, start=6):
        ws2.cell(idx, 7, b["tier_code"])
        ws2.cell(idx, 8, b["tier_name"])
        ws2.cell(idx, 9, float(b["min_liability_eur_m"]))
        ws2.cell(idx, 10, float(b["max_liability_eur_m_exclusive"]) if b["max_liability_eur_m_exclusive"] is not None else "No upper bound")
        ws2.cell(idx, 11, float(b["statutory_appropriation_cap_eur_m"]))
        ws2.cell(idx, 9).number_format = "#,##0.0"
        if isinstance(ws2.cell(idx, 10).value, float):
            ws2.cell(idx, 10).number_format = "#,##0.0"
        ws2.cell(idx, 11).number_format = "#,##0.0"
    _style_table(ws2, 5, 9, 7, 11, st2, num_cols={9, 10, 11})

    ws2["G11"] = "4. Archive Deduplication & Scope Conformance Summary"
    ws2["G11"].font = st2["sec"]
    d1, d2, d3 = dg["S1"], dg["S2"], dg["S3"]
    for ci, h in enumerate(["Archive Source", "Raw Rows", "Deduplicated Rows", "Role in Filing"], 7):
        ws2.cell(12, ci, h)
    conf_rows = [
        ("field_residency_audits_2024.csv + 2025.csv", d1["aud_raw_rows"], d1["aud_dedup_rows"], "Primary residence calibration"),
        ("e_uprava_signs_of_life_2026.csv", d1["reg_raw_rows"], d1["reg_dedup_rows"], "2026 signs-of-life population"),
        ("household_income_survey_blocks_2026.tsv", d2["blocks_raw_rows"], d2["blocks_dedup_rows"], "GDPR building-block income survey"),
        ("municipal_utility_meters_2026.csv", d3["meters_raw_rows"], d3["meters_dedup_rows"], "2026 three-utility meter readings"),
        ("municipal_meter_registry_2026.sqlite", d3["dwellings_db"], d3["dwellings_db"], "Dwelling-to-meter registry join"),
        ("Vineyard Census / IPPI / Public Libraries", 0, 0, "Excluded (outside housing scope)"),
    ]
    for idx, (src, rw, dd, rl) in enumerate(conf_rows, start=13):
        ws2.cell(idx, 7, src); ws2.cell(idx, 8, rw); ws2.cell(idx, 9, dd); ws2.cell(idx, 10, rl)
        ws2.cell(idx, 8).number_format = "#,##0"; ws2.cell(idx, 9).number_format = "#,##0"
    _style_table(ws2, 12, 18, 7, 10, st2, num_cols={8, 9})
    _fit_cols(ws2, min_w=13, max_w=40, col_a_max=40)

    # ------------------------------------------------------------------
    # Sheet 3: Primary Residence Model
    # ------------------------------------------------------------------
    ws3 = wb.create_sheet("Primary Residence Model")
    st3 = _prep_sheet(
        ws3,
        "Habitual Primary-Residence Share Model (CY 2026 Signs-of-Life Prior-Shift Deconvolution)",
        "Sources: field_residency_audits_2024.csv, field_residency_audits_2025.csv (48,000 audits) & e_uprava_signs_of_life_2026.csv (100,000 records)",
    )
    ws3["A4"] = "1. Filed Primary-Residence Share Estimates and Consistent Estimator Comparison"
    ws3["A4"].font = st3["sec"]
    for ci, h in enumerate(["Estimator", "Zahodna Slovenija (%)", "Vzhodna Slovenija (%)", "Status"], 1):
        ws3.cell(5, ci, h)
    r_i = 6
    for k, vals in v["S1"].items():
        ws3.cell(r_i, 1, ESTIMATOR_LABELS[k])
        ws3.cell(r_i, 2, round(vals["Zahodna Slovenija"], 4))
        ws3.cell(r_i, 3, round(vals["Vzhodna Slovenija"], 4))
        ws3.cell(r_i, 4, "Filed" if k == "S1_v01_arm_gauss_em" else "Consistent check")
        ws3.cell(r_i, 2).number_format = "0.00"
        ws3.cell(r_i, 3).number_format = "0.00"
        r_i += 1
    ws3.cell(r_i, 1, "Consistent Estimator Range (Min / Max)")
    ws3.cell(r_i, 2, f"=MIN(B6:B{r_i-1})")
    ws3.cell(r_i, 3, f"=MIN(C6:C{r_i-1})")
    ws3.cell(r_i, 4, f"Bands: {sb['S1']['Zahodna Slovenija'][0]:.2f}-{sb['S1']['Zahodna Slovenija'][1]:.2f}% | {sb['S1']['Vzhodna Slovenija'][0]:.2f}-{sb['S1']['Vzhodna Slovenija'][1]:.2f}%")
    ws3.cell(r_i, 2).number_format = "0.00"; ws3.cell(r_i, 3).number_format = "0.00"
    _style_table(ws3, 5, r_i, 1, 4, st3, num_cols={2, 3}, total_row=r_i)

    ws3["A21"] = "2. Refuted Unadjusted Baselines and Empirical Diagnostics"
    ws3["A21"].font = st3["sec"]
    for ci, h in enumerate(["Unadjusted Baseline / Diagnostic", "Zahodna Slovenija", "Vzhodna Slovenija", "Empirical Refutation"], 1):
        ws3.cell(22, ci, h)
    s1_diag_rows = [
        ("Channel-Stratified Discriminative Year-Trend Logit (%)", round(rv["S1"]["arm_disc_year_extrap"]["Zahodna Slovenija"], 2), round(rv["S1"]["arm_disc_year_extrap"]["Vzhodna Slovenija"], 2), "Extrapolates 2024->2025 audit jump; refuted by 2026 covariates"),
        ("Channel-Stratified Discriminative Logit (%)", round(rv["S1"]["arm_disc_logit"]["Zahodna Slovenija"], 2), round(rv["S1"]["arm_disc_logit"]["Vzhodna Slovenija"], 2), f"2024->2025 transfer MAE {d1['bt25_mae_arm_disc_pp']:.3f} pp vs {d1['bt25_mae_arm_em_pp']:.3f} pp"),
        ("Pooled Logistic Classifier (%)", round(rv["S1"]["pooled_logit_raw"]["Zahodna Slovenija"], 2), round(rv["S1"]["pooled_logit_raw"]["Vzhodna Slovenija"], 2), f"Ignores {d1['arm_rotation_deg']:.2f} deg eUprava vs desk proxy rotation"),
        ("Pooled Prior-Shift EM without Channel Split (%)", round(rv["S1"]["pooled_saerens_em"]["Zahodna Slovenija"], 2), round(rv["S1"]["pooled_saerens_em"]["Vzhodna Slovenija"], 2), f"2024->2025 transfer MAE {d1['bt25_mae_pooled_em_pp']:.3f} pp"),
        ("2024-2025 Historical Audit Mean (%)", round(rv["S1"]["hist_2425_audit_mean"]["Zahodna Slovenija"], 2), round(rv["S1"]["hist_2425_audit_mean"]["Vzhodna Slovenija"], 2), "Ignores 2026 signs-of-life population completely"),
        ("2026 eUprava Digital Channel Share (%)", round(d1["digital_share_2026"]["Zahodna Slovenija"] * 100.0, 2), round(d1["digital_share_2026"]["Vzhodna Slovenija"] * 100.0, 2), f"Angle between channel mean-shift vectors: {d1['arm_rotation_deg']:.2f} deg"),
    ]
    for idx, (lbl, zv, ev, note) in enumerate(s1_diag_rows, start=23):
        ws3.cell(idx, 1, lbl); ws3.cell(idx, 2, zv); ws3.cell(idx, 3, ev); ws3.cell(idx, 4, note)
        ws3.cell(idx, 2).number_format = "0.00"; ws3.cell(idx, 3).number_format = "0.00"
    _style_table(ws3, 22, 28, 1, 4, st3, num_cols={2, 3})
    _fit_cols(ws3, min_w=14, max_w=54, col_a_max=56)

    # ------------------------------------------------------------------
    # Sheet 4: Household Entitlement Model
    # ------------------------------------------------------------------
    ws4 = wb.create_sheet("Household Entitlement Model")
    st4 = _prep_sheet(
        ws4,
        "Annual Household Housing-Support Entitlement Model (GDPR Building-Block Change-of-Support)",
        "Source: household_income_survey_blocks_2026.tsv (24,000 deduplicated blocks) | Rule: EUR 1,650 grant if individual household income < EUR 35,000",
    )
    ws4["A4"] = "1. Filed Household Entitlement Estimates and Consistent Change-of-Support Estimators (EUR/hh)"
    ws4["A4"].font = st4["sec"]
    for ci, h in enumerate(["Estimator", "Zahodna Slovenija (EUR/hh)", "Vzhodna Slovenija (EUR/hh)", "Status"], 1):
        ws4.cell(5, ci, h)
    r_i = 6
    for k, vals in v["S2"].items():
        ws4.cell(r_i, 1, ESTIMATOR_LABELS[k])
        ws4.cell(r_i, 2, round(vals["Zahodna Slovenija"], 4))
        ws4.cell(r_i, 3, round(vals["Vzhodna Slovenija"], 4))
        ws4.cell(r_i, 4, "Filed" if k == "S2_v01_cos_het_mle" else "Consistent check")
        ws4.cell(r_i, 2).number_format = "#,##0.00"
        ws4.cell(r_i, 3).number_format = "#,##0.00"
        r_i += 1
    ws4.cell(r_i, 1, "Consistent Estimator Minimum")
    ws4.cell(r_i, 2, f"=MIN(B6:B{r_i-1})"); ws4.cell(r_i, 3, f"=MIN(C6:C{r_i-1})")
    ws4.cell(r_i, 4, f"Bands: EUR {sb['S2']['Zahodna Slovenija'][0]:.2f}-{sb['S2']['Zahodna Slovenija'][1]:.2f} | EUR {sb['S2']['Vzhodna Slovenija'][0]:.2f}-{sb['S2']['Vzhodna Slovenija'][1]:.2f}")
    ws4.cell(r_i, 2).number_format = "#,##0.00"; ws4.cell(r_i, 3).number_format = "#,##0.00"
    _style_table(ws4, 5, r_i, 1, 4, st4, num_cols={2, 3}, total_row=r_i)

    # Side table: Multi-scale variance-vs-1/n_b empirical schedule (Zahodna & Vzhodna)
    ws4["A21"] = "2. Multi-Scale Block Variance Scaling Verification: Var(Xbar_b | n_b) = sigma_B^2 + sigma_W^2 / n_b"
    ws4["A21"].font = st4["sec"]
    for ci, h in enumerate(["Block Size (n_b)", "1 / n_b", "Zahodna SD (EUR)", "Zahodna Blocks < 35k (%)", "Vzhodna SD (EUR)", "Vzhodna Blocks < 35k (%)"], 1):
        ws4.cell(22, ci, h)
    bt_z, bt_e = d2["bin_tables"]["Zahodna Slovenija"], d2["bin_tables"]["Vzhodna Slovenija"]
    for idx, (rz, re_) in enumerate(zip(bt_z, bt_e), start=23):
        ws4.cell(idx, 1, rz["n_b"]); ws4.cell(idx, 2, rz["inv_n"])
        ws4.cell(idx, 3, rz["sd_eur"]); ws4.cell(idx, 4, rz["block_below_cut_pct"])
        ws4.cell(idx, 5, re_["sd_eur"]); ws4.cell(idx, 6, re_["block_below_cut_pct"])
        ws4.cell(idx, 2).number_format = "0.0000"; ws4.cell(idx, 3).number_format = "#,##0.0"
        ws4.cell(idx, 4).number_format = "0.00"; ws4.cell(idx, 5).number_format = "#,##0.0"; ws4.cell(idx, 6).number_format = "0.00"
    _style_table(ws4, 22, 30, 1, 6, st4, num_cols={1, 2, 3, 4, 5, 6})

    ws4["A32"] = "3. Fitted Individual-Household Parameters & Refuted Block-Level Shortcuts"
    ws4["A32"].font = st4["sec"]
    for ci, h in enumerate(["Parameter / Unadjusted Baseline", "Zahodna Slovenija", "Vzhodna Slovenija", "Diagnostic Note"], 1):
        ws4.cell(33, ci, h)
    fp_z, fp_e = d2["fitted_params"]["Zahodna Slovenija"], d2["fitted_params"]["Vzhodna Slovenija"]
    s2_rows = [
        ("Fitted Mean Income mu_r (EUR)", fp_z["mu_eur"], fp_e["mu_eur"], f"Var vs 1/n R^2: {d2['var_vs_inv_n_r2']['Zahodna Slovenija']:.5f} / {d2['var_vs_inv_n_r2']['Vzhodna Slovenija']:.5f}"),
        ("Between-Block SD sigma_B (EUR)", fp_z["sigma_B_eur"], fp_e["sigma_B_eur"], "Intercept of variance scaling as 1/n -> 0"),
        ("Within-Block Household SD sigma_W (EUR)", fp_z["sigma_W_eur"], fp_e["sigma_W_eur"], "Slope of variance scaling against 1/n"),
        ("Total Individual Household SD (EUR)", fp_z["sigma_tot_eur"], fp_e["sigma_tot_eur"], f"n=4 skewness: {d2['skew_n4']['Zahodna Slovenija']:+.4f} / {d2['skew_n4']['Vzhodna Slovenija']:+.4f} (symmetric normal)"),
        ("Naive Block Plug-In I(Xbar_b < 35,000) (EUR/hh)", round(rv["S2"]["naive_block_plugin"]["Zahodna Slovenija"], 2), round(rv["S2"]["naive_block_plugin"]["Vzhodna Slovenija"], 2), "Opposite-sign error: understates Zahodna, overstates Vzhodna"),
        ("Smallest Blocks Only n_b = 4 (EUR/hh)", round(rv["S2"]["small_blocks_n4"]["Zahodna Slovenija"], 2), round(rv["S2"]["small_blocks_n4"]["Vzhodna Slovenija"], 2), "Still omits 75% of within-block household variance"),
        ("Linear Extrapolation of Block Share on 1/n_b (EUR/hh)", round(rv["S2"]["lin_extrap_inv_n"]["Zahodna Slovenija"], 2), round(rv["S2"]["lin_extrap_inv_n"]["Vzhodna Slovenija"], 2), "Overshoots Zahodna and undershoots Vzhodna due to CDF curvature"),
    ]
    for idx, (lbl, zv, ev, nt) in enumerate(s2_rows, start=34):
        ws4.cell(idx, 1, lbl); ws4.cell(idx, 2, zv); ws4.cell(idx, 3, ev); ws4.cell(idx, 4, nt)
        ws4.cell(idx, 2).number_format = "#,##0.00"; ws4.cell(idx, 3).number_format = "#,##0.00"
    _style_table(ws4, 33, 40, 1, 4, st4, num_cols={2, 3})
    _fit_cols(ws4, min_w=14, max_w=54, col_a_max=56)

    # ------------------------------------------------------------------
    # Sheet 5: Utility Occupancy Model
    # ------------------------------------------------------------------
    ws5 = wb.create_sheet("Utility Occupancy Model")
    st5 = _prep_sheet(
        ws5,
        "Active Dwelling Occupancy Share Model (Distribution-Free Three-View Spectral Deconvolution)",
        "Sources: municipal_utility_meters_2026.csv (108,000 readings) joined to municipal_meter_registry_2026.sqlite (36,000 dwellings x 3 utilities)",
    )
    ws5["A4"] = "1. Filed Active Occupancy Estimates and Consistent Distribution-Free Estimators (%)"
    ws5["A4"].font = st5["sec"]
    for ci, h in enumerate(["Estimator", "Zahodna Slovenija (%)", "Vzhodna Slovenija (%)", "Status"], 1):
        ws5.cell(5, ci, h)
    r_i = 6
    for k, vals in v["S3"].items():
        ws5.cell(r_i, 1, ESTIMATOR_LABELS[k])
        ws5.cell(r_i, 2, round(vals["Zahodna Slovenija"], 4))
        ws5.cell(r_i, 3, round(vals["Vzhodna Slovenija"], 4))
        ws5.cell(r_i, 4, "Filed" if k == "S3_v01_np3v_bin8_em" else "Consistent check")
        ws5.cell(r_i, 2).number_format = "0.00"; ws5.cell(r_i, 3).number_format = "0.00"
        r_i += 1
    ws5.cell(r_i, 1, "Consistent Estimator Minimum")
    ws5.cell(r_i, 2, f"=MIN(B6:B{r_i-1})"); ws5.cell(r_i, 3, f"=MIN(C6:C{r_i-1})")
    ws5.cell(r_i, 4, f"Bands: {sb['S3']['Zahodna Slovenija'][0]:.2f}-{sb['S3']['Zahodna Slovenija'][1]:.2f}% | {sb['S3']['Vzhodna Slovenija'][0]:.2f}-{sb['S3']['Vzhodna Slovenija'][1]:.2f}%")
    ws5.cell(r_i, 2).number_format = "0.00"; ws5.cell(r_i, 3).number_format = "0.00"
    _style_table(ws5, 5, r_i, 1, 4, st5, num_cols={2, 3}, total_row=r_i)

    ws5["A21"] = "2. Rank-2 Structural Diagnostics and Refuted Parametric Clustering Baselines"
    ws5["A21"].font = st5["sec"]
    for ci, h in enumerate(["Baseline / Diagnostic", "Zahodna Slovenija", "Vzhodna Slovenija", "Empirical Refutation"], 1):
        ws5.cell(22, ci, h)
    s3_rows = [
        ("K-Means (k = 2) on Standardized Readings (%)", round(rv["S3"]["kmeans_2"]["Zahodna Slovenija"], 2), round(rv["S3"]["kmeans_2"]["Vzhodna Slovenija"], 2), "Splits skewed right tail of occupied cluster"),
        ("2-Component Diagonal Gaussian Mixture (%)", round(rv["S3"]["gmm_2_diag"]["Zahodna Slovenija"], 2), round(rv["S3"]["gmm_2_diag"]["Vzhodna Slovenija"], 2), "Violates non-Gaussian within-state skewness"),
        ("2-Component Full-Covariance Gaussian Mixture (%)", round(rv["S3"]["gmm_2_full"]["Zahodna Slovenija"], 2), round(rv["S3"]["gmm_2_full"]["Vzhodna Slovenija"], 2), "Splits skewed bulk; misses observed 3rd cross-moment"),
        ("Yeo-Johnson Power Transform + Full GMM (%)", round(rv["S3"]["gmm_2_yeojohnson"]["Zahodna Slovenija"], 2), round(rv["S3"]["gmm_2_yeojohnson"]["Vzhodna Slovenija"], 2), "Marginal transform leaves within-class asymmetry"),
        ("Quantile-Normal Transform + Diagonal GMM (%)", round(rv["S3"]["gmm_2_quantile_normal_diag"]["Zahodna Slovenija"], 2), round(rv["S3"]["gmm_2_quantile_normal_diag"]["Vzhodna Slovenija"], 2), "Gaussianizes marginal but distorts conditional densities"),
        ("Any Non-Zero Meter Activity Naive Rule (%)", round(rv["S3"]["any_nonzero_naive"]["Zahodna Slovenija"], 2), round(rv["S3"]["any_nonzero_naive"]["Vzhodna Slovenija"], 2), "Counts standby/base-load vacant dwellings as occupied"),
        ("Bivariate Joint-Matrix SVD Ratio s2 / s3", d3["svd_s2_over_s3"]["Zahodna Slovenija"], d3["svd_s2_over_s3"]["Vzhodna Slovenija"], "Confirms exact rank-2 binary conditional-independence structure"),
        ("Observed 3rd-Order Cross-Moment Ratio kappa", d3["rank_kappa_m123"]["Zahodna Slovenija"], d3["rank_kappa_m123"]["Vzhodna Slovenija"], "Maps directly to pi = 0.5*(1 - kappa / sqrt(kappa^2 + 4))"),
    ]
    for idx, (lbl, zv, ev, nt) in enumerate(s3_rows, start=23):
        ws5.cell(idx, 1, lbl); ws5.cell(idx, 2, zv); ws5.cell(idx, 3, ev); ws5.cell(idx, 4, nt)
        ws5.cell(idx, 2).number_format = "0.00"; ws5.cell(idx, 3).number_format = "0.00"
    _style_table(ws5, 22, 30, 1, 4, st5, num_cols={2, 3})
    _fit_cols(ws5, min_w=14, max_w=54, col_a_max=56)

    wb.save(out_path)
    _recalc_with_calc(out_path)
    stamp = dt.datetime(2026, 12, 31, 16, 15, 0, tzinfo=LJU)
    iso_z = stamp.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    postprocess.normalize_ooxml(
        out_path,
        creator="Mojca Kolar",
        last_by="Mojca Kolar",
        created=iso_z,
        modified=iso_z,
        title="Slovenia CY 2027 Municipal Housing Equalization Reserve-Tier Filing Workbook",
        excel=True,
        company=ORG,
    )


def build_json_manifest(fig, out_path):
    tr = fig["treasuries"]
    sb = fig["step_bands"]
    z = tr["Zahodna Slovenija"]
    e = tr["Vzhodna Slovenija"]
    payload = {
        "resolution_ref": fig["resolution_ref"],
        "filing_year": 2027,
        "as_of_date": fig["as_of_date"],
        "authority": "Statistical Office of Slovenia (Register Transition Directorate)",
        "currency": "EUR",
        "recommendation": (
            f"Assign Zahodna Slovenija (SI04) to {z['tier_code']} ({z['tier_name']}, projected liability "
            f"EUR {z['liability_eur_m']:.2f} million, cap EUR {z['appropriation_cap_eur_m']:.1f} million) "
            f"and Vzhodna Slovenija (SI03) to {e['tier_code']} ({e['tier_name']}, projected liability "
            f"EUR {e['liability_eur_m']:.2f} million, cap EUR {e['appropriation_cap_eur_m']:.1f} million)."
        ),
        "national_summary": {
            "certified_dwellings_k": 860.0,
            "eligible_households_k": fig["national_eligible_k"],
            "projected_liability_eur_m": fig["national_liability_eur_m"],
            "combined_statutory_cap_eur_m": fig["national_appropriation_cap_eur_m"],
        },
        "cohesion_treasuries": [
            {
                "treasury": t,
                "nuts2_code": "SI04" if t == "Zahodna Slovenija" else "SI03",
                "certified_dwellings_k": tr[t]["dwellings_k"],
                "primary_residence_share_pct": tr[t]["primary_share_pct"],
                "primary_residence_sensitivity_pct": sb["S1"][t],
                "active_occupancy_share_pct": tr[t]["active_occupancy_pct"],
                "active_occupancy_sensitivity_pct": sb["S3"][t],
                "eligible_households_k": tr[t]["eligible_households_k"],
                "eligible_households_sensitivity_k": [tr[t]["variant_eligible_min_k"], tr[t]["variant_eligible_max_k"]],
                "annual_entitlement_eur_per_household": tr[t]["entitlement_eur"],
                "annual_entitlement_sensitivity_eur": sb["S2"][t],
                "projected_liability_eur_m": tr[t]["liability_eur_m"],
                "projected_liability_sensitivity_eur_m": [tr[t]["variant_liability_min_eur_m"], tr[t]["variant_liability_max_eur_m"]],
                "assigned_tier_code": tr[t]["tier_code"],
                "assigned_tier_name": tr[t]["tier_name"],
                "statutory_appropriation_cap_eur_m": tr[t]["appropriation_cap_eur_m"],
                "headroom_to_nearest_boundary_eur_m": tr[t]["headroom_to_nearest_band_eur_m"],
            }
            for t in ("Zahodna Slovenija", "Vzhodna Slovenija")
        ],
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")


def build_golden():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        fig = json.load(f)
    gdir = os.path.join(TASK_DIR, "golden")
    if os.path.isdir(gdir):
        shutil.rmtree(gdir)
    os.makedirs(gdir, exist_ok=True)

    xl_path = os.path.join(gdir, "slovenia_2027_housing_equalization_model.xlsx")
    js_path = os.path.join(gdir, "slovenia_2027_equalization_filing.json")
    build_workbook(fig, xl_path)
    build_json_manifest(fig, js_path)

    # Distinct pre-as-of Europe/Ljubljana stamps
    ts_xl = dt.datetime(2026, 12, 31, 16, 15, 0, tzinfo=LJU).timestamp()
    ts_js = dt.datetime(2026, 12, 31, 16, 42, 0, tzinfo=LJU).timestamp()
    os.utime(xl_path, (ts_xl, ts_xl))
    os.utime(js_path, (ts_js, ts_js))

    zip_path = os.path.join(TASK_DIR, "golden.zip")
    postprocess.zip_folder(gdir, zip_path, prefix="", zone="Europe/Ljubljana")
    print(f"Built golden deliverables -> {zip_path}")


if __name__ == "__main__":
    build_golden()
