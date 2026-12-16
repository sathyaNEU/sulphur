#!/usr/bin/env python3
"""Build golden deliverables for ag_task2 v8 HLE (Statistical Office of Slovenia - CY 2027 Housing Equalization Filing):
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
    with tempfile.TemporaryDirectory(prefix="calc_ag2v8_gold_") as tmp:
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


def _fit_cols(ws, min_w=12, max_w=44, col_a_max=56):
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
    "S1_v05_arm_bbse_hard": "Channel-Stratified Hard BBSE (t = 0.35)",
    "S1_v06_arm_probit_em": "Channel-Stratified Probit EM",
    "S1_v07_arm_shrunk_em": "Channel-Stratified 10%-Shrunk Cov EM",
    "S1_v08_arm_mlls_newton": "Channel-Stratified MLLS Bounded Newton",
    "S1_v09_arm_2025_only_em": "2025-Audit Calibrated Channel EM",
    "S1_v10_arm_2024_only_em": "2024-Audit Calibrated Channel EM",
    "S1_v11_arm_trimmed_em": "1%-Winsorized Channel Gaussian EM",
    "S1_v12_arm_proj_hist_em": "1D LDA-Projected Histogram EM",
    "S2_v01_kss_leaveout_akm": "KSS (2020) Leave-Out Two-Way FE Deconvolution (Filed)",
    "S2_v02_andrews_exact_trace_akm": "Andrews et al. (2008) Exact Trace Bias Correction",
    "S2_v03_kss_stayer_sige2_akm": "KSS Leave-Out with Stayer-Only Error Variance",
    "S2_v04_andrews_hutchinson_mc": "Andrews Trace via Rademacher Hutchinson Probes",
    "S2_v05_kss_jlt_proj_akm": "KSS Leave-Out via Johnson-Lindenstrauss Projections",
    "S2_v06_split_sample_crossfit": "Split-Sample Cross-Fitted Mover AKM",
    "S2_v07_eb_hetero_var_mle": "Worker-Level Heteroskedastic Empirical-Bayes MLE",
    "S2_v08_kss_trimmed_1pct_akm": "1%-Winsorized Mover-Residual KSS Leave-Out",
    "S2_v09_andrews_stayer_mean_akm": "Andrews Exact Trace with Stayer-Anchored Mean",
    "S2_v10_blm_grouped_fe_k14": "Bonhomme-Lamadon-Manresa Grouped FE (K = 14)",
    "S2_v11_kss_stayer_mean_akm": "KSS Leave-Out with Stayer-Anchored Mean",
    "S2_v12_blm_grouped_fe_k20": "Bonhomme-Lamadon-Manresa Grouped FE (K = 20)",
    "S3_v01_fastica_logcosh_gmm": "FastICA (logcosh) + 1D 2-Component GMM (Filed)",
    "S3_v02_fastica_exp_gmm": "FastICA (exp contrast) + 1D 2-Component GMM",
    "S3_v03_fastica_cube_gmm": "FastICA (kurtosis cube) + 1D 2-Component GMM",
    "S3_v04_jade_4th_cumulant_gmm": "JADE 4th-Order Cumulant Unmixing + 1D GMM",
    "S3_v05_fastica_logcosh_kde_valley": "FastICA (logcosh) + 1D KDE Valley Cutoff",
    "S3_v06_jade_kde_valley": "JADE 4th-Order Cumulant + 1D KDE Valley Cutoff",
    "S3_v07_fastica_logcosh_otsu": "FastICA (logcosh) + 1D Otsu Threshold",
    "S3_v08_fastica_deflation_gmm": "FastICA (Deflation Algorithm) + 1D GMM",
    "S3_v09_fastica_trimmed_1pct_gmm": "1%-Winsorized FastICA (logcosh) + 1D GMM",
    "S3_v10_radical_min_mi_gmm": "RADICAL Minimum-Mutual-Information ICA + 1D GMM",
    "S3_v11_fastica_exp_kde_valley": "FastICA (exp contrast) + 1D KDE Valley Cutoff",
    "S3_v12_fastica_cube_otsu": "FastICA (kurtosis cube) + 1D Otsu Threshold",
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
        f"Assign Zahodna Slovenija to {z['tier_code']} ({z['tier_name']}, EUR 110.0 million to <185.0 million; "
        f"projected EUR {z['liability_eur_m']:.2f} million) and Vzhodna Slovenija to {e['tier_code']} "
        f"({e['tier_name']}, EUR 185.0 million to <295.0 million; projected EUR {e['liability_eur_m']:.2f} million). "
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
    ws1.cell(8, 9, '=IF(H8<110,"Tier I",IF(H8<185,"Tier II",IF(H8<295,"Tier III","Tier IV")))')
    ws1.cell(8, 10, '=IF(H8<110,"Standard Reserve",IF(H8<185,"Enhanced Reserve",IF(H8<295,"Expanded Reserve","Emergency Reserve")))')
    ws1.cell(8, 11, "=IF(H8<110,110,IF(H8<185,185,IF(H8<295,295,370)))")

    # Row 9: Vzhodna Slovenija
    ws1.cell(9, 1, "Vzhodna Slovenija")
    ws1.cell(9, 2, "SI03")
    ws1.cell(9, 3, "='Cadastral Frame & Ceilings'!D7")
    ws1.cell(9, 4, "='Primary Residence Model'!C6")
    ws1.cell(9, 5, "='Utility Occupancy Model'!C6")
    ws1.cell(9, 6, "=C9*(D9/100)*(E9/100)")
    ws1.cell(9, 7, "='Household Entitlement Model'!C6")
    ws1.cell(9, 8, "=F9*G9/1000")
    ws1.cell(9, 9, '=IF(H9<110,"Tier I",IF(H9<185,"Tier II",IF(H9<295,"Tier III","Tier IV")))')
    ws1.cell(9, 10, '=IF(H9<110,"Standard Reserve",IF(H9<185,"Enhanced Reserve",IF(H9<295,"Expanded Reserve","Emergency Reserve")))')
    ws1.cell(9, 11, "=IF(H9<110,110,IF(H9<185,185,IF(H9<295,295,370)))")

    # Row 10: Republic of Slovenia (Total)
    ws1.cell(10, 1, "Republic of Slovenia (Total)")
    ws1.cell(10, 2, "SI0")
    ws1.cell(10, 3, "=SUM(C8:C9)")
    ws1.cell(10, 4, "=(C8*D8+C9*D9)/C10")
    ws1.cell(10, 5, "=(C8*E8+C9*E9)/C10")
    ws1.cell(10, 6, "=SUM(F8:F9)")
    ws1.cell(10, 7, "=H10*1000/F10")
    ws1.cell(10, 8, "=SUM(H8:H9)")
    ws1.cell(10, 9, "Tier II + Tier III")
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
    ws1.cell(8, 9).fill = st["tier2_fill"]
    ws1.cell(8, 9).font = st["navy_bold"]
    ws1.cell(9, 9).fill = st["tier3_fill"]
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
    ws1.cell(14, 8, "=IF(ABS(H8-110)<ABS(185-H8),110,185)")
    ws1.cell(14, 9, "=MIN(ABS(H8-110),ABS(185-H8))")
    ws1.cell(14, 10, "Yes - Tier II across entire range")

    ws1.cell(15, 1, "Vzhodna Slovenija")
    ws1.cell(15, 2, e["variant_eligible_min_k"])
    ws1.cell(15, 3, "=F9")
    ws1.cell(15, 4, e["variant_eligible_max_k"])
    ws1.cell(15, 5, e["variant_liability_min_eur_m"])
    ws1.cell(15, 6, "=H9")
    ws1.cell(15, 7, e["variant_liability_max_eur_m"])
    ws1.cell(15, 8, "=IF(ABS(H9-185)<ABS(295-H9),185,295)")
    ws1.cell(15, 9, "=MIN(ABS(H9-185),ABS(295-H9))")
    ws1.cell(15, 10, "Yes - Tier III across entire range")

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
        ("2025 Logit + Plug-In AKM + OLS-W Resid", sc["all_frontier_pipeline"]["Zahodna_eur_m"], sc["all_frontier_pipeline"]["Vzhodna_eur_m"], sc["all_frontier_pipeline"]["Zahodna_tier"], sc["all_frontier_pipeline"]["Vzhodna_tier"]),
        ("Hist Audit + Raw Income + K-Means Log", sc["reflex_naive_pipeline"]["Zahodna_eur_m"], sc["reflex_naive_pipeline"]["Vzhodna_eur_m"], sc["reflex_naive_pipeline"]["Zahodna_tier"], sc["reflex_naive_pipeline"]["Vzhodna_tier"]),
        ("2025 Channel Logit (Primary Share)", sc["drop_s1_v7_2025_logit"]["Zahodna_eur_m"], sc["drop_s1_v7_2025_logit"]["Vzhodna_eur_m"], sc["drop_s1_v7_2025_logit"]["Zahodna_tier"], sc["drop_s1_v7_2025_logit"]["Vzhodna_tier"]),
        ("Plug-In AKM OLS (Entitlement)", sc["drop_s2_akm_plugin_norm"]["Zahodna_eur_m"], sc["drop_s2_akm_plugin_norm"]["Vzhodna_eur_m"], sc["drop_s2_akm_plugin_norm"]["Zahodna_tier"], sc["drop_s2_akm_plugin_norm"]["Vzhodna_tier"]),
        ("All-Active Rule (100% Occupancy)", sc["drop_s3_any_nonzero"]["Zahodna_eur_m"], sc["drop_s3_any_nonzero"]["Vzhodna_eur_m"], sc["drop_s3_any_nonzero"]["Zahodna_tier"], sc["drop_s3_any_nonzero"]["Vzhodna_tier"]),
        ("OLS Log-Water Residual 1D GMM (Occupancy)", sc["drop_s3_ols_water_resid"]["Zahodna_eur_m"], sc["drop_s3_ols_water_resid"]["Vzhodna_eur_m"], sc["drop_s3_ols_water_resid"]["Zahodna_tier"], sc["drop_s3_ols_water_resid"]["Vzhodna_tier"]),
        ("3D Log Full GMM2 (Upper Mode Active)", sc["drop_s3_gmm_log_full"]["Zahodna_eur_m"], sc["drop_s3_gmm_log_full"]["Vzhodna_eur_m"], sc["drop_s3_gmm_log_full"]["Zahodna_tier"], sc["drop_s3_gmm_log_full"]["Vzhodna_tier"]),
        ("3D Log Full GMM2 (Lower Mode Active)", sc["drop_s3_gmm_log_full_lower"]["Zahodna_eur_m"], sc["drop_s3_gmm_log_full_lower"]["Vzhodna_eur_m"], sc["drop_s3_gmm_log_full_lower"]["Zahodna_tier"], sc["drop_s3_gmm_log_full_lower"]["Vzhodna_tier"]),
        ("24-Bin Discrete LCA (Occupancy)", sc["drop_s3_v7_24bin_lca"]["Zahodna_eur_m"], sc["drop_s3_v7_24bin_lca"]["Vzhodna_eur_m"], sc["drop_s3_v7_24bin_lca"]["Zahodna_tier"], sc["drop_s3_v7_24bin_lca"]["Vzhodna_tier"]),
    ]
    for idx, (lbl, zv, ev, zt, et) in enumerate(comp_rows, start=20):
        ws1.cell(idx, 1, lbl)
        ws1.cell(idx, 2, zv)
        ws1.cell(idx, 3, ev)
        ws1.cell(idx, 4, zt)
        ws1.cell(idx, 5, et)
        ws1.cell(idx, 2).number_format = "#,##0.00"
        ws1.cell(idx, 3).number_format = "#,##0.00"
    r_comp_end = 19 + len(comp_rows)
    _style_table(ws1, 19, r_comp_end, 1, 5, st, num_cols={2, 3})

    chart = BarChart()
    chart.type = "col"
    chart.grouping = "clustered"
    chart.title = "CY 2027 Projected Liability by Specification (EUR Millions)"
    chart.y_axis.title = "EUR Millions"
    chart.y_axis.scaling.min = 0
    chart.y_axis.scaling.max = 500
    data_ref = Reference(ws1, min_col=2, max_col=3, min_row=19, max_row=r_comp_end)
    cats_ref = Reference(ws1, min_col=1, min_row=20, max_row=r_comp_end)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 21.5
    chart.height = 12.0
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
        ("linked_household_employer_panel_2025_2026.tsv", d2["panel_raw_rows"], d2["panel_dedup_rows"], "2-year linked household-employer panel"),
        ("municipal_utility_meters_2026.csv", d3["meters_raw_rows"], d3["meters_dedup_rows"], "2026 three-utility meter readings"),
        ("municipal_meter_registry_2026.sqlite", d3["dwellings_db"], d3["dwellings_db"], "Dwelling-to-meter registry join"),
        ("municipal_occupancy_inspections_2026.json", d3["inspection_validation"]["total_inspected_dwellings"], d3["inspection_validation"]["total_inspected_dwellings"], "6 purposive field occupancy verification blocks"),
        ("Vineyard Census / IPPI / Public Libraries", 0, 0, "Excluded (outside housing scope)"),
    ]
    for idx, (src, rw, dd, rl) in enumerate(conf_rows, start=13):
        ws2.cell(idx, 7, src); ws2.cell(idx, 8, rw); ws2.cell(idx, 9, dd); ws2.cell(idx, 10, rl)
        ws2.cell(idx, 8).number_format = "#,##0"; ws2.cell(idx, 9).number_format = "#,##0"
    _style_table(ws2, 12, 19, 7, 10, st2, num_cols={8, 9})
    _fit_cols(ws2, min_w=13, max_w=42, col_a_max=42)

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
    ws3.cell(r_i, 1, "Consistent Estimator Minimum")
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
        ("2025 Treasury-and-Channel Discriminative Logit (%)", round(rv["S1"]["arm_disc_logit_2025"]["Zahodna Slovenija"], 2), round(rv["S1"]["arm_disc_logit_2025"]["Vzhodna Slovenija"], 2), "Locks in 2025 treasury priors under 2026 label shift"),
        ("Treasury-and-Channel Discriminative Year-Trend Logit (%)", round(rv["S1"]["arm_disc_year_extrap"]["Zahodna Slovenija"], 2), round(rv["S1"]["arm_disc_year_extrap"]["Vzhodna Slovenija"], 2), "Extrapolates 2024->2025 audit jump; refuted by 2026 covariates"),
        ("Pooled-Year Channel Discriminative Logit (%)", round(rv["S1"]["arm_disc_logit_pooled"]["Zahodna Slovenija"], 2), round(rv["S1"]["arm_disc_logit_pooled"]["Vzhodna Slovenija"], 2), f"2024->2025 transfer MAE {d1['bt25_mae_arm_disc_pp']:.3f} pp vs {d1['bt25_mae_arm_em_pp']:.3f} pp"),
        ("Pooled Logistic Classifier (%)", round(rv["S1"]["pooled_logit_raw"]["Zahodna Slovenija"], 2), round(rv["S1"]["pooled_logit_raw"]["Vzhodna Slovenija"], 2), f"Ignores {d1['arm_rotation_deg']:.2f} deg eUprava vs desk proxy rotation"),
        ("Pooled Prior-Shift EM without Channel Split (%)", round(rv["S1"]["pooled_saerens_em"]["Zahodna Slovenija"], 2), round(rv["S1"]["pooled_saerens_em"]["Vzhodna Slovenija"], 2), f"2024->2025 transfer MAE {d1['bt25_mae_pooled_em_pp']:.3f} pp"),
        ("2024-2025 Historical Audit Mean (%)", round(rv["S1"]["hist_2425_audit_mean"]["Zahodna Slovenija"], 2), round(rv["S1"]["hist_2425_audit_mean"]["Vzhodna Slovenija"], 2), "Ignores 2026 signs-of-life population completely"),
        ("2026 eUprava Digital Channel Share (%)", round(d1["digital_share_2026"]["Zahodna Slovenija"] * 100.0, 2), round(d1["digital_share_2026"]["Vzhodna Slovenija"] * 100.0, 2), f"Angle between channel mean-shift vectors: {d1['arm_rotation_deg']:.2f} deg"),
    ]
    for idx, (lbl, zv, ev, note) in enumerate(s1_diag_rows, start=23):
        ws3.cell(idx, 1, lbl); ws3.cell(idx, 2, zv); ws3.cell(idx, 3, ev); ws3.cell(idx, 4, note)
        ws3.cell(idx, 2).number_format = "0.00"; ws3.cell(idx, 3).number_format = "0.00"
    _style_table(ws3, 22, 29, 1, 4, st3, num_cols={2, 3})
    _fit_cols(ws3, min_w=14, max_w=56, col_a_max=56)

    # ------------------------------------------------------------------
    # Sheet 4: Household Entitlement Model (KSS / Andrews Bipartite AKM)
    # ------------------------------------------------------------------
    ws4 = wb.create_sheet("Household Entitlement Model")
    st4 = _prep_sheet(
        ws4,
        "Annual Household Housing-Support Entitlement Model (Bipartite Two-Way FE Leave-Out Bias Correction)",
        "Source: linked_household_employer_panel_2025_2026.tsv (64,000 deduplicated household-year rows) | Rule: EUR 1,800 grant if employer-standardized permanent income < EUR 35,000",
    )
    ws4["A4"] = "1. Filed Household Entitlement Estimates and Consistent Bias-Corrected Estimators (EUR/hh)"
    ws4["A4"].font = st4["sec"]
    for ci, h in enumerate(["Estimator", "Zahodna Slovenija (EUR/hh)", "Vzhodna Slovenija (EUR/hh)", "Status"], 1):
        ws4.cell(5, ci, h)
    r_i = 6
    for k, vals in v["S2"].items():
        ws4.cell(r_i, 1, ESTIMATOR_LABELS[k])
        ws4.cell(r_i, 2, round(vals["Zahodna Slovenija"], 4))
        ws4.cell(r_i, 3, round(vals["Vzhodna Slovenija"], 4))
        ws4.cell(r_i, 4, "Filed" if k == "S2_v01_kss_leaveout_akm" else "Consistent check")
        ws4.cell(r_i, 2).number_format = "#,##0.00"
        ws4.cell(r_i, 3).number_format = "#,##0.00"
        r_i += 1
    ws4.cell(r_i, 1, "Consistent Estimator Minimum")
    ws4.cell(r_i, 2, f"=MIN(B6:B{r_i-1})"); ws4.cell(r_i, 3, f"=MIN(C6:C{r_i-1})")
    ws4.cell(r_i, 4, f"Bands: EUR {sb['S2']['Zahodna Slovenija'][0]:.2f}-{sb['S2']['Zahodna Slovenija'][1]:.2f} | EUR {sb['S2']['Vzhodna Slovenija'][0]:.2f}-{sb['S2']['Vzhodna Slovenija'][1]:.2f}")
    ws4.cell(r_i, 2).number_format = "#,##0.00"; ws4.cell(r_i, 3).number_format = "#,##0.00"
    _style_table(ws4, 5, r_i, 1, 4, st4, num_cols={2, 3}, total_row=r_i)

    d2z = d2["treasury_stats"]["Zahodna Slovenija"]
    d2e = d2["treasury_stats"]["Vzhodna Slovenija"]

    ws4["A21"] = "2. Bipartite Mobility Graph Structure and KSS Leave-Out Variance Decomposition"
    ws4["A21"].font = st4["sec"]
    for ci, h in enumerate(["Panel / Variance Decomposition Metric", "Zahodna Slovenija", "Vzhodna Slovenija", "Structural Interpretation"], 1):
        ws4.cell(22, ci, h)
    s2_diag_rows = [
        ("Unique Households Observed in Both 2025 & 2026", d2z["n_workers"], d2e["n_workers"], "Balanced 2-year longitudinal household panel"),
        ("Unique Employers in Bipartite Network", d2z["n_firms"], d2e["n_firms"], "100% single 2-edge-connected component (0 bridges)"),
        ("Cross-Employer Job Movers (2025 -> 2026)", d2z["n_movers"], d2e["n_movers"], f"Max mover leverage h_ii: {d2z['max_leverage_h']:.4f} / {d2e['max_leverage_h']:.4f}"),
        ("Geometric Mean Permanent Income exp(mu_alpha) (EUR)", d2z["mu_alpha_eur"], d2e["mu_alpha_eur"], "Evaluated at regional mean employer differential E[psi] = 0"),
        ("Transitory Log-Income Error SD sigma_eps", d2z["sig_e_hat"], d2e["sig_e_hat"], "Estimated from full 2-year AKM first-difference residuals"),
        ("Plug-In AKM Worker-FE Variance Var(alpha_hat)", d2z["var_a_plug"], d2e["var_a_plug"], f"Inflated {d2z['var_inflation_ratio']:.2f}x / {d2e['var_inflation_ratio']:.2f}x by sparse graph noise"),
        ("KSS Transitory Noise Bias Component (bias_eps)", d2z["bias_eps_kss"], d2e["bias_eps_kss"], "Captured by naive sigma_eps^2 / 2 subtraction alone"),
        ("KSS Bipartite Graph-Leverage Bias (bias_psi)", d2z["bias_psi_kss"], d2e["bias_psi_kss"], "Omitted by naive sigma_eps^2 / 2; drives 45% of total bias"),
        ("KSS Leave-Out Unbiased Variance Var(alpha)", d2z["var_a_kss"], d2e["var_a_kss"], f"Implied permanent SD: {d2z['sd_a_kss']:.4f} / {d2e['sd_a_kss']:.4f}"),
        ("Plug-In Assortative Correlation Corr(alpha_hat, psi_hat)", d2z["corr_ap_plug"], d2e["corr_ap_plug"], "Spurious negative sign flip from limited-mobility bias"),
        ("KSS Leave-Out Assortative Correlation Corr(alpha, psi)", d2z["corr_ap_kss"], d2e["corr_ap_kss"], "Strong positive assortative matching (+0.74 to +0.89)"),
        ("KSS Eligible Resident Share Below EUR 35,000 (%)", d2z["elig_share_kss_pct"], d2e["elig_share_kss_pct"], "Multiplied by EUR 1,800 statutory annual grant"),
    ]
    for idx, (lbl, zv, ev, nt) in enumerate(s2_diag_rows, start=23):
        ws4.cell(idx, 1, lbl); ws4.cell(idx, 2, zv); ws4.cell(idx, 3, ev); ws4.cell(idx, 4, nt)
        if isinstance(zv, int):
            ws4.cell(idx, 2).number_format = "#,##0"; ws4.cell(idx, 3).number_format = "#,##0"
        elif abs(zv) < 2.0:
            ws4.cell(idx, 2).number_format = "0.00000"; ws4.cell(idx, 3).number_format = "0.00000"
        else:
            ws4.cell(idx, 2).number_format = "#,##0.00"; ws4.cell(idx, 3).number_format = "#,##0.00"
    r_t2_end = 22 + len(s2_diag_rows)
    _style_table(ws4, 22, r_t2_end, 1, 4, st4, num_cols={2, 3})

    r_s3 = r_t2_end + 2
    ws4.cell(r_s3, 1, "3. Refuted Unadjusted Income and Two-Way Fixed-Effects Baselines (EUR/hh)")
    ws4.cell(r_s3, 1).font = st4["sec"]
    for ci, h in enumerate(["Unadjusted Baseline", "Zahodna Slovenija (EUR/hh)", "Vzhodna Slovenija (EUR/hh)", "Empirical Refutation"], 1):
        ws4.cell(r_s3 + 1, ci, h)
    s2_rivals = [
        ("Raw Annual Reported Income (< EUR 35,000)", round(rv["S2"]["raw_annual_income_emp"]["Zahodna Slovenija"], 2), round(rv["S2"]["raw_annual_income_emp"]["Vzhodna Slovenija"], 2), "Includes employer differentials, sorting covariance, and transitory shocks"),
        ("2-Year Household Mean Income (< EUR 35,000)", round(rv["S2"]["household_2yr_mean_emp"]["Zahodna Slovenija"], 2), round(rv["S2"]["household_2yr_mean_emp"]["Vzhodna Slovenija"], 2), "Retains employer premium + 2*Cov(alpha, psi) + half transitory variance"),
        ("Stayer 1D Variance Deconvolution Cov(y1, y2)", round(rv["S2"]["stayer_1d_variance_deconv"]["Zahodna Slovenija"], 2), round(rv["S2"]["stayer_1d_variance_deconv"]["Vzhodna Slovenija"], 2), "Removes transitory noise only; retains Var(psi) + 2*Cov(alpha, psi)"),
        ("Plug-In AKM OLS Worker Effects (Empirical)", round(rv["S2"]["akm_plugin_emp"]["Zahodna Slovenija"], 2), round(rv["S2"]["akm_plugin_emp"]["Vzhodna Slovenija"], 2), "Quadratic limited-mobility bias inflates Var(alpha_hat) > 4x"),
        ("Plug-In AKM OLS Worker Effects (Normal CDF)", round(rv["S2"]["akm_plugin_norm"]["Zahodna Slovenija"], 2), round(rv["S2"]["akm_plugin_norm"]["Vzhodna Slovenija"], 2), "Flips Zahodna to Tier III (+EUR 93M) and understates Vzhodna by EUR 52M"),
        ("AKM Minus Naive sigma_eps^2 / 2 Only", round(rv["S2"]["akm_naive_half_sige2"]["Zahodna Slovenija"], 2), round(rv["S2"]["akm_naive_half_sige2"]["Vzhodna Slovenija"], 2), "Omits bipartite firm-FE leverage bias_psi; still flips Zahodna to Tier III"),
        ("Ridge-Penalized AKM (lambda = 2.0) - sigma_eps^2 / 2", round(rv["S2"]["akm_ridge_shrinkage"]["Zahodna Slovenija"], 2), round(rv["S2"]["akm_ridge_shrinkage"]["Vzhodna Slovenija"], 2), "Shrinks true employer differentials psi into alpha_hat"),
        ("Crossed Random Effects REML (imposing Cov = 0)", round(rv["S2"]["crossed_reml_cov0"]["Zahodna Slovenija"], 2), round(rv["S2"]["crossed_reml_cov0"]["Vzhodna Slovenija"], 2), f"Absorbs sorting into Var(psi) ({d2z['var_p_reml']:.4f} / {d2e['var_p_reml']:.4f}), shrinks Var(alpha) to {d2z['var_a_reml']:.4f}; flips Zahodna to Tier I"),
    ]
    for idx, (lbl, zv, ev, nt) in enumerate(s2_rivals, start=r_s3 + 2):
        ws4.cell(idx, 1, lbl); ws4.cell(idx, 2, zv); ws4.cell(idx, 3, ev); ws4.cell(idx, 4, nt)
        ws4.cell(idx, 2).number_format = "#,##0.00"; ws4.cell(idx, 3).number_format = "#,##0.00"
    _style_table(ws4, r_s3 + 1, r_s3 + 1 + len(s2_rivals), 1, 4, st4, num_cols={2, 3})
    _fit_cols(ws4, min_w=14, max_w=60, col_a_max=56)

    # ------------------------------------------------------------------
    # Sheet 5: Utility Occupancy Model (Non-Gaussian ICA / JADE BSS)
    # ------------------------------------------------------------------
    ws5 = wb.create_sheet("Utility Occupancy Model")
    st5 = _prep_sheet(
        ws5,
        "Active Dwelling Occupancy Share Model (Non-Gaussian Independent Component Unmixing)",
        "Sources: municipal_utility_meters_2026.csv (108,000 physical readings: m3/yr, MWh/yr, kWh/yr) joined to municipal_meter_registry_2026.sqlite",
    )
    ws5["A4"] = "1. Filed Active Occupancy Estimates and Consistent ICA / Blind Source Separation Estimators (%)"
    ws5["A4"].font = st5["sec"]
    for ci, h in enumerate(["Estimator", "Zahodna Slovenija (%)", "Vzhodna Slovenija (%)", "Status"], 1):
        ws5.cell(5, ci, h)
    r_i = 6
    for k, vals in v["S3"].items():
        ws5.cell(r_i, 1, ESTIMATOR_LABELS[k])
        ws5.cell(r_i, 2, round(vals["Zahodna Slovenija"], 4))
        ws5.cell(r_i, 3, round(vals["Vzhodna Slovenija"], 4))
        ws5.cell(r_i, 4, "Filed" if k == "S3_v01_fastica_logcosh_gmm" else "Consistent check")
        ws5.cell(r_i, 2).number_format = "0.00"; ws5.cell(r_i, 3).number_format = "0.00"
        r_i += 1
    ws5.cell(r_i, 1, "Consistent Estimator Minimum")
    ws5.cell(r_i, 2, f"=MIN(B6:B{r_i-1})"); ws5.cell(r_i, 3, f"=MIN(C6:C{r_i-1})")
    ws5.cell(r_i, 4, f"Bands: {sb['S3']['Zahodna Slovenija'][0]:.2f}-{sb['S3']['Zahodna Slovenija'][1]:.2f}% | {sb['S3']['Vzhodna Slovenija'][0]:.2f}-{sb['S3']['Vzhodna Slovenija'][1]:.2f}%")
    ws5.cell(r_i, 2).number_format = "0.00"; ws5.cell(r_i, 3).number_format = "0.00"
    _style_table(ws5, 5, r_i, 1, 4, st5, num_cols={2, 3}, total_row=r_i)

    d3z = d3["treasury_stats"]["Zahodna Slovenija"]
    d3e = d3["treasury_stats"]["Vzhodna Slovenija"]
    iv = d3["inspection_validation"]
    ms = iv["method_summary"]

    ws5["A21"] = "2. Municipal Field Occupancy Verification Blocks (municipal_occupancy_inspections_2026.json)"
    ws5["A21"].font = st5["sec"]
    blk_hdrs = [
        "Inspection Block", "Treasury", "Municipality", "Inspected Dwellings",
        "Verified Occupied (%)", "Mean Base/Active Load (W m3 / H MWh / E kWh)",
        "ICA Pred (%)", "All-Active (%)", "GMM2 Upper (%)", "GMM2 Lower (%)", "OLS-W Resid (%)", "24-Bin LCA (%)",
    ]
    for ci, h in enumerate(blk_hdrs, 1):
        ws5.cell(22, ci, h)
    for idx, blk in enumerate(iv["blocks"], start=23):
        ws5.cell(idx, 1, blk["inspection_block_id"])
        ws5.cell(idx, 2, blk["treasury"])
        ws5.cell(idx, 3, blk["municipality"])
        ws5.cell(idx, 4, blk["inspected_dwellings"])
        ws5.cell(idx, 5, blk["verified_occupancy_pct"])
        ws5.cell(idx, 6, f"{blk['mean_water_m3']:.1f} m3 / {blk['mean_heat_mwh']:.2f} MWh / {blk['mean_elec_kwh']:.0f} kWh")
        ws5.cell(idx, 7, blk["ica_pred_pct"])
        ws5.cell(idx, 8, blk["all_active_pred_pct"])
        ws5.cell(idx, 9, blk["gmm2_full_upper_pred_pct"])
        ws5.cell(idx, 10, blk["gmm2_full_lower_pred_pct"])
        ws5.cell(idx, 11, blk["ols_water_resid_pred_pct"])
        ws5.cell(idx, 12, blk["lca24_pred_pct"])
        ws5.cell(idx, 4).number_format = "#,##0"
        for c_i in (5, 7, 8, 9, 10, 11, 12):
            ws5.cell(idx, c_i).number_format = "0.00"
    r_blk_tot = 23 + len(iv["blocks"])
    ws5.cell(r_blk_tot, 1, "6-Block Validation MAE (pp)")
    ws5.cell(r_blk_tot, 2, "All 6 Purposive Blocks")
    ws5.cell(r_blk_tot, 3, f"{iv['total_verified_occupied']} occ / {iv['total_verified_vacant_idle']} vac")
    ws5.cell(r_blk_tot, 4, f"=SUM(D23:D{r_blk_tot-1})")
    ws5.cell(r_blk_tot, 5, "-")
    ws5.cell(r_blk_tot, 6, "All 104 verified vacant premises show positive base load")
    ws5.cell(r_blk_tot, 7, ms["ica_fastica_logcosh"]["mae_pp"])
    ws5.cell(r_blk_tot, 8, ms["all_active"]["mae_pp"])
    ws5.cell(r_blk_tot, 9, ms["gmm_2_log_full_upper"]["mae_pp"])
    ws5.cell(r_blk_tot, 10, ms["gmm_2_log_full_lower"]["mae_pp"])
    ws5.cell(r_blk_tot, 11, ms["ols_water_resid_1dgmm"]["mae_pp"])
    ws5.cell(r_blk_tot, 12, ms["discrete_lca_24bin_v7"]["mae_pp"])
    ws5.cell(r_blk_tot, 4).number_format = "#,##0"
    for c_i in (7, 8, 9, 10, 11, 12):
        ws5.cell(r_blk_tot, c_i).number_format = "0.00"
    _style_table(ws5, 22, r_blk_tot, 1, 12, st5, num_cols={4, 5, 7, 8, 9, 10, 11, 12}, total_row=r_blk_tot)

    r_s3 = r_blk_tot + 2
    ws5.cell(r_s3, 1, "3. Non-Gaussian Unmixing Diagnostics and Refuted Clustering / OLS-Residual / PCA / LCA Baselines")
    ws5.cell(r_s3, 1).font = st5["sec"]
    for ci, h in enumerate(["Baseline / Diagnostic", "Zahodna Slovenija", "Vzhodna Slovenija", "Shipped Evidence Refutation / Verification"], 1):
        ws5.cell(r_s3 + 1, ci, h)
    s3_rows = [
        ("Any Positive Meter Activity Naive Rule (All-Active) (%)", round(rv["S3"]["any_nonzero_naive"]["Zahodna Slovenija"], 2), round(rv["S3"]["any_nonzero_naive"]["Vzhodna Slovenija"], 2), f"Refuted by Resolution Sec 2 & field checks: 104 verified vacant premises carry positive load (6-block MAE {ms['all_active']['mae_pp']:.2f} pp, max {ms['all_active']['max_err_pp']:.2f} pp); flips Vzhodna to Tier IV"),
        ("OLS Log-Water Residual 1D GMM (ln W ~ ln H + ln E) (%)", round(rv["S3"]["ols_water_resid_1dgmm"]["Zahodna Slovenija"], 2), round(rv["S3"]["ols_water_resid_1dgmm"]["Vzhodna Slovenija"], 2), f"Residual mixes building-envelope & thermal confounders; fails 6 blocks (MAE {ms['ols_water_resid_1dgmm']['mae_pp']:.2f} pp, max {ms['ols_water_resid_1dgmm']['max_err_pp']:.2f} pp); flips {sc['drop_s3_ols_water_resid']['Zahodna_tier']} / {sc['drop_s3_ols_water_resid']['Vzhodna_tier']} (EUR {sc['drop_s3_ols_water_resid']['Zahodna_eur_m']:.2f}M / EUR {sc['drop_s3_ols_water_resid']['Vzhodna_eur_m']:.2f}M)"),
        ("OLS Log-Heat Residual 1D GMM (ln H ~ ln W + ln E) (%)", round(rv["S3"]["ols_heat_resid_1dgmm"]["Zahodna Slovenija"], 2), round(rv["S3"]["ols_heat_resid_1dgmm"]["Vzhodna Slovenija"], 2), f"Fails 6 blocks (MAE {ms['ols_heat_resid_1dgmm']['mae_pp']:.2f} pp, max {ms['ols_heat_resid_1dgmm']['max_err_pp']:.2f} pp); flips Vzhodna to {sc['drop_s3_ols_heat_resid']['Vzhodna_tier']} (EUR {sc['drop_s3_ols_heat_resid']['Vzhodna_eur_m']:.2f}M)"),
        ("OLS Log-Electricity Residual 1D GMM (ln E ~ ln W + ln H) (%)", round(rv["S3"]["ols_elec_resid_1dgmm"]["Zahodna Slovenija"], 2), round(rv["S3"]["ols_elec_resid_1dgmm"]["Vzhodna Slovenija"], 2), f"Fails 6 blocks (MAE {ms['ols_elec_resid_1dgmm']['mae_pp']:.2f} pp, max {ms['ols_elec_resid_1dgmm']['max_err_pp']:.2f} pp); flips both treasuries to {sc['drop_s3_ols_elec_resid']['Zahodna_tier']} / {sc['drop_s3_ols_elec_resid']['Vzhodna_tier']}"),
        ("Principal Component 1D GMM (PC2 / PC1 / PC3) (%)", round(rv["S3"]["pc2_1dgmm"]["Zahodna Slovenija"], 2), round(rv["S3"]["pc2_1dgmm"]["Vzhodna Slovenija"], 2), f"Orthogonal PCA cannot unmix non-orthogonal sources (PC2 MAE {ms['pc2_1dgmm']['mae_pp']:.2f} pp, max {ms['pc2_1dgmm']['max_err_pp']:.2f} pp; PC1 max {ms['pc1_1dgmm']['max_err_pp']:.2f} pp; PC3 max {ms['pc3_1dgmm']['max_err_pp']:.2f} pp); flips Zahodna to {sc['drop_s3_pc2_1dgmm']['Zahodna_tier']}"),
        ("2-Component Log-Scale Full-Cov GMM (Upper Mode Active) (%)", round(rv["S3"]["gmm_2_log_full"]["Zahodna Slovenija"], 2), round(rv["S3"]["gmm_2_log_full"]["Vzhodna Slovenija"], 2), f"Splits envelope factor; fails 6 inspection blocks (MAE {ms['gmm_2_log_full_upper']['mae_pp']:.2f} pp, max {ms['gmm_2_log_full_upper']['max_err_pp']:.2f} pp); flips Zahodna to Tier I (EUR {sc['drop_s3_gmm_log_full']['Zahodna_eur_m']:.2f}M)"),
        ("2-Component Log-Scale Full-Cov GMM (Lower Mode Active) (%)", round(rv["S3"]["gmm_2_log_full_lower"]["Zahodna Slovenija"], 2), round(rv["S3"]["gmm_2_log_full_lower"]["Vzhodna Slovenija"], 2), f"Reversed GMM2 polarity fails 6 inspection blocks (MAE {ms['gmm_2_log_full_lower']['mae_pp']:.2f} pp, max {ms['gmm_2_log_full_lower']['max_err_pp']:.2f} pp); flips Zahodna to Tier I (EUR {sc['drop_s3_gmm_log_full_lower']['Zahodna_eur_m']:.2f}M)"),
        ("24-Bin Discrete Latent Class Analysis EM (%)", round(rv["S3"]["discrete_lca_24bin_v7"]["Zahodna Slovenija"], 2), round(rv["S3"]["discrete_lca_24bin_v7"]["Vzhodna Slovenija"], 2), f"Fails 6 inspection blocks (MAE {ms['discrete_lca_24bin_v7']['mae_pp']:.2f} pp, max {ms['discrete_lca_24bin_v7']['max_err_pp']:.2f} pp) & upper-class water-heat corr {d3z['corr_wh_within_lca']:+.3f} / {d3e['corr_wh_within_lca']:+.3f}"),
        (f"1D 4-Component Shifted-Log Water GMM (floors {d3['water_1d_floors_m3'][0]}/{d3['water_1d_floors_m3'][1]} m3) (%)", round(rv["S3"]["water_1d_4gmm_run1"]["Zahodna Slovenija"], 2), round(rv["S3"]["water_1d_4gmm_run1"]["Vzhodna Slovenija"], 2), f"Drops heat & electricity; fails 6 inspection blocks (MAE {ms['water_1d_4gmm_run1']['mae_pp']:.2f} pp, max {ms['water_1d_4gmm_run1']['max_err_pp']:.2f} pp); flips Vzhodna to {sc['drop_s3_water_1d_4gmm_run1']['Vzhodna_tier']}"),
        ("2-Component Log-Scale Diagonal GMM (%)", round(rv["S3"]["gmm_2_log_diag"]["Zahodna Slovenija"], 2), round(rv["S3"]["gmm_2_log_diag"]["Vzhodna Slovenija"], 2), f"Violates independence under non-orthogonal mixing; 6-block MAE {ms['gmm_2_log_diag_upper']['mae_pp']:.2f} pp (max {ms['gmm_2_log_diag_upper']['max_err_pp']:.2f} pp)"),
        ("2-Component Log-Scale Tied-Cov GMM (%)", round(rv["S3"]["gmm_2_log_tied"]["Zahodna Slovenija"], 2), round(rv["S3"]["gmm_2_log_tied"]["Vzhodna Slovenija"], 2), f"Splits heavy-tailed envelope factor; 6-block MAE {ms['gmm_2_log_tied_upper']['mae_pp']:.2f} pp (max {ms['gmm_2_log_tied_upper']['max_err_pp']:.2f} pp)"),
        ("3-Component Log-Scale Full-Cov GMM (%)", round(rv["S3"]["gmm_3_log_full"]["Zahodna Slovenija"], 2), round(rv["S3"]["gmm_3_log_full"]["Vzhodna Slovenija"], 2), "Approximates Gamma skewness; fails inspection blocks across every component subset"),
        ("4-Component Log-Scale Full-Cov GMM (%)", round(rv["S3"]["gmm_4_log_full"]["Zahodna Slovenija"], 2), round(rv["S3"]["gmm_4_log_full"]["Vzhodna Slovenija"], 2), "Splits continuous confounders; fails inspection blocks across every subset"),
        ("Yeo-Johnson Power Transform + Full-Cov GMM (%)", round(rv["S3"]["gmm_2_yeojohnson_full"]["Zahodna Slovenija"], 2), round(rv["S3"]["gmm_2_yeojohnson_full"]["Vzhodna Slovenija"], 2), f"Marginal transform cannot unmix rotated sources; 6-block MAE {ms['gmm_2_yeojohnson_full']['mae_pp']:.2f} pp (max {ms['gmm_2_yeojohnson_full']['max_err_pp']:.2f} pp)"),
        ("Quantile-Normal Transform + Full-Cov GMM (%)", round(rv["S3"]["gmm_2_quantile_normal_full"]["Zahodna Slovenija"], 2), round(rv["S3"]["gmm_2_quantile_normal_full"]["Vzhodna Slovenija"], 2), f"Destroys linear mixing geometry; 6-block MAE {ms['gmm_2_quantile_normal_full']['mae_pp']:.2f} pp (max {ms['gmm_2_quantile_normal_full']['max_err_pp']:.2f} pp)"),
        ("PCA-Whitened 2-Component Diagonal GMM (upper cluster) (%)", round(rv["S3"]["pca_whitened_gmm_diag"]["Zahodna Slovenija"], 2), round(rv["S3"]["pca_whitened_gmm_diag"]["Vzhodna Slovenija"], 2), f"PCA leaves SO(3) rotation unfixed; 6-block MAE {ms['pca_whitened_gmm_diag']['mae_pp']:.2f} pp (max {ms['pca_whitened_gmm_diag']['max_err_pp']:.2f} pp)"),
        ("K-Means (k = 2) on Log Consumption (%)", round(rv["S3"]["kmeans_2_log"]["Zahodna Slovenija"], 2), round(rv["S3"]["kmeans_2_log"]["Vzhodna Slovenija"], 2), f"Cuts along dominant envelope axis; 6-block MAE {ms['kmeans_2_log']['mae_pp']:.2f} pp (max {ms['kmeans_2_log']['max_err_pp']:.2f} pp)"),
        ("2-Component Raw Physical-Scale Diagonal GMM (%)", round(rv["S3"]["gmm_2_raw_diag"]["Zahodna Slovenija"], 2), round(rv["S3"]["gmm_2_raw_diag"]["Vzhodna Slovenija"], 2), "Dominated by extreme physical-unit right tail"),
        ("Purposive Inspection Block Raw Average (%)", round(rv["S3"]["block_mean_naive"]["Zahodna Slovenija"], 2), round(rv["S3"]["block_mean_naive"]["Vzhodna Slovenija"], 2), "Purposive vacancy-review & tenant blocks are not regional probability samples; flips both tiers"),
        ("Pooled 6-Block OLS on Log Utility Means (%)", round(rv["S3"]["block_ols_naive"]["Zahodna Slovenija"], 2), round(rv["S3"]["block_ols_naive"]["Vzhodna Slovenija"], 2), f"6-block OLS collapses under building-envelope confounding (MAE {ms['block_ols_naive']['mae_pp']:.2f} pp); flips Zahodna to {sc['drop_s3_block_ols_naive']['Zahodna_tier']} (EUR {sc['drop_s3_block_ols_naive']['Zahodna_eur_m']:.2f}M)"),
        ("Weakly-Supervised Proportion-Matching Logit (%)", round(rv["S3"]["weakly_sup_logit_naive"]["Zahodna Slovenija"], 2), round(rv["S3"]["weakly_sup_logit_naive"]["Vzhodna Slovenija"], 2), f"Unidentifiable from 6 aggregate blocks alone; flips Vzhodna to Tier IV (EUR {sc['drop_s3_weakly_sup_logit']['Vzhodna_eur_m']:.2f}M)"),
        ("ICA Unmixed Occupancy Component Separation (sigma)", d3z["ica_sep_sigma"], d3e["ica_sep_sigma"], f"Modes {d3z['ica_comp_modes']} vs marginal log modes {d3z['marg_modes_log']}; 6-block MAE {ms['ica_fastica_logcosh']['mae_pp']:.2f} pp (max {ms['ica_fastica_logcosh']['max_err_pp']:.2f} pp)"),
        ("ICA Product-Density vs GMM2(full) Log-Likelihood Gain (nats)", d3z["delta_ll_ica_vs_gmm2"], d3e["delta_ll_ica_vs_gmm2"], "Confirmed against physical field blocks (JADE MAE " + f"{ms['ica_jade']['mae_pp']:.2f} pp, RADICAL MAE {ms['ica_radical']['mae_pp']:.2f} pp)"),
        ("Upper-Class Within-LCA Water-Heating Residual Correlation", d3z["corr_wh_within_lca"], d3e["corr_wh_within_lca"], f"Weighted class average {d3z['corr_wh_within_lca_weighted']:+.3f} / {d3e['corr_wh_within_lca_weighted']:+.3f}; refutes conditional independence"),
    ]
    for idx, (lbl, zv, ev, nt) in enumerate(s3_rows, start=r_s3 + 2):
        ws5.cell(idx, 1, lbl); ws5.cell(idx, 2, zv); ws5.cell(idx, 3, ev); ws5.cell(idx, 4, nt)
        if abs(zv) > 1000.0:
            ws5.cell(idx, 2).number_format = "#,##0.0"; ws5.cell(idx, 3).number_format = "#,##0.0"
        elif abs(zv) < 2.0:
            ws5.cell(idx, 2).number_format = "0.000"; ws5.cell(idx, 3).number_format = "0.000"
        else:
            ws5.cell(idx, 2).number_format = "0.00"; ws5.cell(idx, 3).number_format = "0.00"
    _style_table(ws5, r_s3 + 1, r_s3 + 1 + len(s3_rows), 1, 4, st5, num_cols={2, 3})
    _fit_cols(ws5, min_w=13, max_w=64, col_a_max=56)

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
    rv = fig["rivals"]
    sc = fig["scenarios"]
    d3 = fig["diagnostics"]["S3"]
    d3z = d3["treasury_stats"]["Zahodna Slovenija"]
    d3e = d3["treasury_stats"]["Vzhodna Slovenija"]
    iv = d3["inspection_validation"]
    ms = iv["method_summary"]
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
        "occupancy_field_verification": {
            "source_file": iv["source_file"],
            "statutory_idle_definition": "Uninhabited during CY 2026 even when base building water, frost-protection heating, and standby electrical loads register positive annual consumption (Resolution DZ-RS-2026-418 Sec 2).",
            "total_inspected_dwellings": iv["total_inspected_dwellings"],
            "total_verified_occupied": iv["total_verified_occupied"],
            "total_verified_vacant_idle": iv["total_verified_vacant_idle"],
            "filed_ica_block_concordance": ms["ica_fastica_logcosh"],
            "verified_blocks": [
                {
                    "inspection_block_id": b["inspection_block_id"],
                    "treasury": b["treasury"],
                    "municipality": b["municipality"],
                    "inspected_dwellings": b["inspected_dwellings"],
                    "verified_occupied_dwellings": b["verified_occupied_dwellings"],
                    "verified_vacant_idle_dwellings": b["verified_vacant_idle_dwellings"],
                    "verified_occupancy_pct": b["verified_occupancy_pct"],
                    "mean_water_m3": b["mean_water_m3"],
                    "mean_heat_mwh": b["mean_heat_mwh"],
                    "mean_elec_kwh": b["mean_elec_kwh"],
                    "filed_ica_pred_pct": b["ica_pred_pct"],
                }
                for b in iv["blocks"]
            ],
            "refuted_occupancy_alternatives": [
                {
                    "alternative": "All metered dwellings treated as active (100%)",
                    "zahodna_occ_pct": round(rv["S3"]["any_nonzero_naive"]["Zahodna Slovenija"], 2),
                    "vzhodna_occ_pct": round(rv["S3"]["any_nonzero_naive"]["Vzhodna Slovenija"], 2),
                    "implied_zahodna_eur_m": sc["drop_s3_any_nonzero"]["Zahodna_eur_m"],
                    "implied_zahodna_tier": sc["drop_s3_any_nonzero"]["Zahodna_tier"],
                    "implied_vzhodna_eur_m": sc["drop_s3_any_nonzero"]["Vzhodna_eur_m"],
                    "implied_vzhodna_tier": sc["drop_s3_any_nonzero"]["Vzhodna_tier"],
                    "six_block_mae_pp": ms["all_active"]["mae_pp"],
                    "six_block_max_err_pp": ms["all_active"]["max_err_pp"],
                    "shipped_refutation": "Resolution DZ-RS-2026-418 Sec 2 excludes uninhabited base-load dwellings; 104 verified vacant premises in municipal_occupancy_inspections_2026.json all carry positive water, heat, and electricity readings.",
                },
                {
                    "alternative": "OLS log-water residual 1D 2-component GMM (ln W ~ 1 + ln H + ln E)",
                    "zahodna_occ_pct": round(rv["S3"]["ols_water_resid_1dgmm"]["Zahodna Slovenija"], 2),
                    "vzhodna_occ_pct": round(rv["S3"]["ols_water_resid_1dgmm"]["Vzhodna Slovenija"], 2),
                    "implied_zahodna_eur_m": sc["drop_s3_ols_water_resid"]["Zahodna_eur_m"],
                    "implied_zahodna_tier": sc["drop_s3_ols_water_resid"]["Zahodna_tier"],
                    "implied_vzhodna_eur_m": sc["drop_s3_ols_water_resid"]["Vzhodna_eur_m"],
                    "implied_vzhodna_tier": sc["drop_s3_ols_water_resid"]["Vzhodna_tier"],
                    "six_block_mae_pp": ms["ols_water_resid_1dgmm"]["mae_pp"],
                    "six_block_max_err_pp": ms["ols_water_resid_1dgmm"]["max_err_pp"],
                    "shipped_refutation": "Regressing ln water on ln heat and ln electricity retains substantial non-Gaussian building-envelope and thermal-load variance, failing all 6 field verification blocks and misclassifying both Zahodna Slovenija (Tier I) and Vzhodna Slovenija (Tier IV).",
                },
                {
                    "alternative": "Principal component 1D 2-component GMM (PC2)",
                    "zahodna_occ_pct": round(rv["S3"]["pc2_1dgmm"]["Zahodna Slovenija"], 2),
                    "vzhodna_occ_pct": round(rv["S3"]["pc2_1dgmm"]["Vzhodna Slovenija"], 2),
                    "implied_zahodna_eur_m": sc["drop_s3_pc2_1dgmm"]["Zahodna_eur_m"],
                    "implied_zahodna_tier": sc["drop_s3_pc2_1dgmm"]["Zahodna_tier"],
                    "implied_vzhodna_eur_m": sc["drop_s3_pc2_1dgmm"]["Vzhodna_eur_m"],
                    "implied_vzhodna_tier": sc["drop_s3_pc2_1dgmm"]["Vzhodna_tier"],
                    "six_block_mae_pp": ms["pc2_1dgmm"]["mae_pp"],
                    "six_block_max_err_pp": ms["pc2_1dgmm"]["max_err_pp"],
                    "shipped_refutation": "Orthogonal covariance eigenvectors cannot separate non-orthogonal latent sources (PC1, PC2, and PC3 each fail the 6 field blocks and flip one or both reserve tiers).",
                },
                {
                    "alternative": "3-utility 2-component full-covariance log GMM (upper component active)",
                    "zahodna_occ_pct": round(rv["S3"]["gmm_2_log_full"]["Zahodna Slovenija"], 2),
                    "vzhodna_occ_pct": round(rv["S3"]["gmm_2_log_full"]["Vzhodna Slovenija"], 2),
                    "implied_zahodna_eur_m": sc["drop_s3_gmm_log_full"]["Zahodna_eur_m"],
                    "implied_zahodna_tier": sc["drop_s3_gmm_log_full"]["Zahodna_tier"],
                    "implied_vzhodna_eur_m": sc["drop_s3_gmm_log_full"]["Vzhodna_eur_m"],
                    "implied_vzhodna_tier": sc["drop_s3_gmm_log_full"]["Vzhodna_tier"],
                    "six_block_mae_pp": ms["gmm_2_log_full_upper"]["mae_pp"],
                    "six_block_max_err_pp": ms["gmm_2_log_full_upper"]["max_err_pp"],
                    "shipped_refutation": "Splits building-envelope size rather than occupancy; predicts <10% active on 91-93% verified occupied compact-apartment blocks (BLK-SI04-03 Koper, BLK-SI03-03 Novo mesto).",
                },
                {
                    "alternative": "3-utility 2-component full-covariance log GMM (lower component active)",
                    "zahodna_occ_pct": round(rv["S3"]["gmm_2_log_full_lower"]["Zahodna Slovenija"], 2),
                    "vzhodna_occ_pct": round(rv["S3"]["gmm_2_log_full_lower"]["Vzhodna Slovenija"], 2),
                    "implied_zahodna_eur_m": sc["drop_s3_gmm_log_full_lower"]["Zahodna_eur_m"],
                    "implied_zahodna_tier": sc["drop_s3_gmm_log_full_lower"]["Zahodna_tier"],
                    "implied_vzhodna_eur_m": sc["drop_s3_gmm_log_full_lower"]["Vzhodna_eur_m"],
                    "implied_vzhodna_tier": sc["drop_s3_gmm_log_full_lower"]["Vzhodna_tier"],
                    "six_block_mae_pp": ms["gmm_2_log_full_lower"]["mae_pp"],
                    "six_block_max_err_pp": ms["gmm_2_log_full_lower"]["max_err_pp"],
                    "shipped_refutation": f"Reversed GMM2 polarity calls {iv['blocks'][0]['gmm2_full_lower_pred_pct']:.1f}% / {iv['blocks'][3]['gmm2_full_lower_pred_pct']:.1f}% of vacant Ljubljana/Maribor blocks occupied and {iv['blocks'][1]['gmm2_full_lower_pred_pct']:.1f}% / {iv['blocks'][4]['gmm2_full_lower_pred_pct']:.1f}% of 91-92% verified occupied Kranj/Celje blocks occupied.",
                },
                {
                    "alternative": "24-bin discrete conditional-independence LCA",
                    "zahodna_occ_pct": round(rv["S3"]["discrete_lca_24bin_v7"]["Zahodna Slovenija"], 2),
                    "vzhodna_occ_pct": round(rv["S3"]["discrete_lca_24bin_v7"]["Vzhodna Slovenija"], 2),
                    "implied_zahodna_eur_m": sc["drop_s3_v7_24bin_lca"]["Zahodna_eur_m"],
                    "implied_zahodna_tier": sc["drop_s3_v7_24bin_lca"]["Zahodna_tier"],
                    "implied_vzhodna_eur_m": sc["drop_s3_v7_24bin_lca"]["Vzhodna_eur_m"],
                    "implied_vzhodna_tier": sc["drop_s3_v7_24bin_lca"]["Vzhodna_tier"],
                    "six_block_mae_pp": ms["discrete_lca_24bin_v7"]["mae_pp"],
                    "six_block_max_err_pp": ms["discrete_lca_24bin_v7"]["max_err_pp"],
                    "shipped_refutation": f"Fails conditional independence ({d3z['corr_wh_within_lca']:+.3f} / {d3e['corr_wh_within_lca']:+.3f} upper-class water-heat correlation) and misclassifies verified occupied compact blocks near 0-2%.",
                },
                {
                    "alternative": f"1D 4-component shifted-log water GMM (floors {d3['water_1d_floors_m3'][0]}/{d3['water_1d_floors_m3'][1]} m3/yr)",
                    "zahodna_occ_pct": round(rv["S3"]["water_1d_4gmm_run1"]["Zahodna Slovenija"], 2),
                    "vzhodna_occ_pct": round(rv["S3"]["water_1d_4gmm_run1"]["Vzhodna Slovenija"], 2),
                    "implied_zahodna_eur_m": sc["drop_s3_water_1d_4gmm_run1"]["Zahodna_eur_m"],
                    "implied_zahodna_tier": sc["drop_s3_water_1d_4gmm_run1"]["Zahodna_tier"],
                    "implied_vzhodna_eur_m": sc["drop_s3_water_1d_4gmm_run1"]["Vzhodna_eur_m"],
                    "implied_vzhodna_tier": sc["drop_s3_water_1d_4gmm_run1"]["Vzhodna_tier"],
                    "six_block_mae_pp": ms["water_1d_4gmm_run1"]["mae_pp"],
                    "six_block_max_err_pp": ms["water_1d_4gmm_run1"]["max_err_pp"],
                    "shipped_refutation": "Omits heating and electricity; predicts >55% active on 17-19% verified occupied Ljubljana and Maribor vacancy blocks and flips Vzhodna to Tier IV.",
                },
                {
                    "alternative": "Naive raw average of purposive inspection blocks",
                    "zahodna_occ_pct": round(rv["S3"]["block_mean_naive"]["Zahodna Slovenija"], 2),
                    "vzhodna_occ_pct": round(rv["S3"]["block_mean_naive"]["Vzhodna Slovenija"], 2),
                    "implied_zahodna_eur_m": sc["drop_s3_block_mean_naive"]["Zahodna_eur_m"],
                    "implied_zahodna_tier": sc["drop_s3_block_mean_naive"]["Zahodna_tier"],
                    "implied_vzhodna_eur_m": sc["drop_s3_block_mean_naive"]["Vzhodna_eur_m"],
                    "implied_vzhodna_tier": sc["drop_s3_block_mean_naive"]["Vzhodna_tier"],
                    "six_block_mae_pp": None,
                    "six_block_max_err_pp": None,
                    "shipped_refutation": "Inspection blocks are purposive vacancy-review and active-occupancy estates, not probability samples of NUTS-2 stock.",
                },
            ],
        },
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
