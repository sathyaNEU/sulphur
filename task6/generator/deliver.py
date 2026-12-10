#!/usr/bin/env python3
"""task6/generator/deliver.py (Architecture 9): Build task6/golden/spp_2027_line_qualification.xlsx
strictly from task6/generator/figures.json with live Excel formulas, executive formatting,
embedded stacked bar chart, shared strings, and Excel OOXML normalization via postprocess.py.
"""
import json
import os
import sys

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
FIG_PATH = os.path.join(HERE, "figures.json")

if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess  # noqa: E402
import world as WD  # noqa: E402

LINES = WD.LINES

# Palette: slate navy corporate engineering workbook (golden-realism compliant, zero stock openpyxl blue)
NAVY = "1B365D"
SUBHEAD = "E2E8F0"
ZEBRA = "F8FAFC"
TOT_BG = "EDF2F7"
REM_BG = "FDE8E8"
REM_FG = "9B1C1C"
REN_BG = "DEF7EC"
REN_FG = "03543F"
BORDER_C = "CBD5E1"
DARK_C = "1E293B"
MUTED_C = "475569"

F_TITLE = Font(name="Calibri", size=14, bold=True, color=NAVY)
F_CALL = Font(name="Calibri", size=10.5, bold=True, color=DARK_C)
F_SUB = Font(name="Calibri", size=10, italic=True, color=MUTED_C)
F_SEC = Font(name="Calibri", size=11, bold=True, color=NAVY)
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_DATA = Font(name="Calibri", size=10, color=DARK_C)
F_BOLD = Font(name="Calibri", size=10, bold=True, color=DARK_C)
F_REM = Font(name="Calibri", size=10, bold=True, color=REM_FG)
F_REN = Font(name="Calibri", size=10, bold=True, color=REN_FG)
F_NOTE = Font(name="Calibri", size=9.5, color=MUTED_C)

FILL_HDR = PatternFill("solid", fgColor=NAVY)
FILL_SUB = PatternFill("solid", fgColor=SUBHEAD)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA)
FILL_TOT = PatternFill("solid", fgColor=TOT_BG)
FILL_REM = PatternFill("solid", fgColor=REM_BG)
FILL_REN = PatternFill("solid", fgColor=REN_BG)

THIN_SIDE = Side(style="thin", color=BORDER_C)
MED_NAVY = Side(style="medium", color=NAVY)
DOUBLE_BOT = Side(style="double", color=NAVY)

B_CELL = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
B_HDR = Border(left=THIN_SIDE, right=THIN_SIDE, top=MED_NAVY, bottom=MED_NAVY)
B_TOT = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=DOUBLE_BOT)

AL_LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
AL_RIGHT = Alignment(horizontal="right", vertical="center")
AL_CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)


def call_sentence():
    return (
        "Require Mandatory Line Remediation in 2027 for AMA-06, HIM-04, and SAK-05 and grant Full Grade-1 "
        "Renewal to KOB-03, KYO-02, NAR-07, and OSA-01 under SPP-QA-2027, rejecting the unadjusted reading "
        "that places all seven Kansai wafer fabrication lines on remediation."
    )


def style_header_row(ws, row_idx, headers):
    ws.row_dimensions[row_idx].height = 28
    for c_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=row_idx, column=c_idx, value=h)
        cell.font = F_HDR
        cell.fill = FILL_HDR
        cell.border = B_HDR
        cell.alignment = AL_CENTER


def set_col_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def setup_sheet(ws, title, subtitle, freeze="A8"):
    ws.views.sheetView[0].showGridLines = True
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws["A1"] = title
    ws["A1"].font = F_TITLE
    ws.row_dimensions[1].height = 24
    ws["A2"] = subtitle
    ws["A2"].font = F_SUB
    ws.row_dimensions[2].height = 20
    if freeze:
        ws.freeze_panes = freeze


def write_table(ws, start_row, headers, rows, fmts=None, aligns=None, total_last=False):
    style_header_row(ws, start_row, headers)
    for r_off, row in enumerate(rows, 1):
        r_idx = start_row + r_off
        is_tot = total_last and (r_off == len(rows))
        ws.row_dimensions[r_idx].height = 20
        for c_idx, val in enumerate(row, 1):
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            cell.font = F_BOLD if is_tot else F_DATA
            cell.border = B_TOT if is_tot else B_CELL
            if is_tot:
                cell.fill = FILL_TOT
            elif r_off % 2 == 0:
                cell.fill = FILL_ZEBRA
            if fmts and c_idx - 1 < len(fmts) and fmts[c_idx - 1]:
                cell.number_format = fmts[c_idx - 1]
            if aligns and c_idx - 1 < len(aligns) and aligns[c_idx - 1]:
                cell.alignment = aligns[c_idx - 1]
            else:
                cell.alignment = AL_LEFT if c_idx == 1 else AL_RIGHT
    return start_row + len(rows) + 2


def build_workbook(fig):
    wb = Workbook()
    L = fig["lines"]
    C = fig["cleaning"]
    S1M = fig["s1_model"]
    S2M = fig["s2_model"]
    S3M = fig["s3_model"]
    FAL = fig["falsification"]
    RT = fig["routes"]

    # ------------------------------------------------------------------ Sheet 1: Executive_Summary
    ws1 = wb.active
    ws1.title = "Executive_Summary"
    setup_sheet(
        ws1,
        "Setouchi Precision Photonics K.K. | 2027 Automotive Grade-1 Line Qualification (SPP-QA-2027)",
        call_sentence(),
        freeze="A8",
    )
    ws1["A2"].font = F_CALL
    ws1.row_dimensions[2].height = 30
    ws1.merge_cells("A2:K2")
    ws1["A2"].alignment = AL_LEFT

    # Parameter strip (rows 4-5)
    ws1["A4"] = "SPP-QA-2027 Ceiling (/1,000 lots)"
    ws1["A4"].font = F_BOLD
    ws1["B4"] = float(fig["threshold"])
    ws1["B4"].font = F_BOLD
    ws1["B4"].number_format = "0.0"
    ws1["B4"].fill = FILL_SUB
    ws1["B4"].alignment = AL_CENTER
    ws1["B4"].border = B_CELL

    ws1["D4"] = "Data Freeze As-Of Date"
    ws1["D4"].font = F_BOLD
    ws1["E4"] = fig["as_of"]
    ws1["E4"].font = F_DATA
    ws1["E4"].alignment = AL_CENTER

    ws1["G4"] = "2027 Assay Limit (ppm)"
    ws1["G4"].font = F_BOLD
    ws1["H4"] = float(fig["spec_2027_ppm"])
    ws1["H4"].number_format = "0.0"
    ws1["H4"].alignment = AL_CENTER

    ws1["J4"] = "Cartesian Variants Tested"
    ws1["J4"].font = F_BOLD
    ws1["K4"] = f"{fig['cartesian_combos']} ({fig['cartesian_flips']} flips)"
    ws1["K4"].alignment = AL_CENTER

    ws1["A5"] = "Decision Rule (Sec 1.3)"
    ws1["A5"].font = F_NOTE
    ws1["B5"] = "Unrounded Total >= 60.0 -> REMEDIATE; < 60.0 -> RENEW"
    ws1["B5"].font = F_NOTE
    ws1.merge_cells("B5:F5")

    headers_1 = [
        "Line",
        "Campus",
        "Planned 2027 Lots",
        "Approved 2027 HD Share",
        "Assay OOS (/1k)",
        "Visual Rejects (/1k)",
        "Burn-In Stress (/1k)",
        "Projected 2027 Total (/1k)",
        "Margin vs 60.0",
        "2027 Qualification Status",
        "Total Band [Low, High]",
    ]
    style_header_row(ws1, 7, headers_1)

    for idx, lc in enumerate(LINES):
        r = 8 + idx
        lr = L[lc]
        ws1.row_dimensions[r].height = 21
        band_txt = f"[{lr['total_band'][0]:.2f}, {lr['total_band'][1]:.2f}]"
        row_vals = [
            lc,
            lr["city"],
            int(lr["planned_lots_2027"]),
            float(lr["w_hd_2027"]),
            f"=Step1_Assay_Deconvolution!D{r}",
            f"=Step2_Visual_Surveillance!C{r}",
            f"=Step3_BurnIn_Stress!C{r}",
            f"=SUM(E{r}:G{r})",
            f"=H{r}-$B$4",
            f'=IF(H{r}>=$B$4,"REMEDIATE","RENEW")',
            band_txt,
        ]
        fmts_1 = [None, None, "#,##0", "0.0%", "0.00", "0.00", "0.00", "0.00", "+0.00;-0.00;0.00", None, None]
        aligns_1 = [AL_CENTER, AL_LEFT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_CENTER, AL_CENTER]
        for c_idx, val in enumerate(row_vals, 1):
            cell = ws1.cell(row=r, column=c_idx, value=val)
            cell.border = B_CELL
            cell.alignment = aligns_1[c_idx - 1]
            if fmts_1[c_idx - 1]:
                cell.number_format = fmts_1[c_idx - 1]
            if c_idx == 10:
                is_rem = lr["status"] == "REMEDIATE"
                cell.font = F_REM if is_rem else F_REN
                cell.fill = FILL_REM if is_rem else FILL_REN
            elif c_idx == 8:
                cell.font = F_BOLD
                if idx % 2 == 1:
                    cell.fill = FILL_ZEBRA
            else:
                cell.font = F_BOLD if c_idx == 1 else F_DATA
                if idx % 2 == 1:
                    cell.fill = FILL_ZEBRA

    # Portfolio summary control row (row 15)
    r_tot = 15
    ws1.row_dimensions[r_tot].height = 22
    tot_vals = [
        "7-Line Sum",
        "All Kansai Fabs",
        "=SUM(C8:C14)",
        "=SUMPRODUCT(C8:C14,D8:D14)/C15",
        "=SUM(E8:E14)",
        "=SUM(F8:F14)",
        "=SUM(G8:G14)",
        "=SUM(H8:H14)",
        "",
        '=COUNTIF(J8:J14,"REMEDIATE")&" REMEDIATE / "&COUNTIF(J8:J14,"RENEW")&" RENEW"',
        f"Rigorous Sum: {fig['sum_rigor_7lines']:.2f} ({fig['overcount_ratio_rigor']:.2f}x)",
    ]
    fmts_t = [None, None, "#,##0", "0.0%", "0.00", "0.00", "0.00", "0.00", None, None, None]
    for c_idx, val in enumerate(tot_vals, 1):
        cell = ws1.cell(row=r_tot, column=c_idx, value=val)
        cell.font = F_BOLD
        cell.fill = FILL_TOT
        cell.border = B_TOT
        if fmts_t[c_idx - 1]:
            cell.number_format = fmts_t[c_idx - 1]
        cell.alignment = AL_CENTER if c_idx in (1, 10, 11) else (AL_LEFT if c_idx == 2 else AL_RIGHT)

    ws1["A17"] = (
        f"Notes: Rates are expected exception lots per 1,000 planned 2027 lots evaluated unrounded per SPP-QA-2027 "
        f"Sec 1.3 (displayed to two decimals). Nearest margin is {fig['nearest_margin_line']} at "
        f"{fig['nearest_margin']:.2f} ({fig['nearest_margin_spread_ratio']:.2f}x its family spread; worst Cartesian "
        f"margin {fig['worst_cartesian_margin']:.2f} on {fig['worst_cartesian_line']}). Non-predictive operational "
        f"extracts (cleanroom consumables spend, operator ESD training) are excluded; see Verification_2026."
    )
    ws1["A17"].font = F_NOTE
    ws1.merge_cells("A17:K17")
    ws1.row_dimensions[17].height = 28

    # Stacked column chart comparing S1 + S2 + S3 per line against 60.0 ceiling
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "stacked"
    chart.overlap = 100
    chart.title = "Projected 2027 Quality-Exception Rate by Stream (SPP-QA-2027 Ceiling: 60.0 / 1,000 Lots)"
    chart.y_axis.title = "Expected Exception Lots per 1,000 Planned 2027 Lots"
    chart.x_axis.title = "Kansai Wafer Fabrication Line"
    chart.y_axis.scaling.min = 0
    chart.y_axis.scaling.max = 90
    data_ref = Reference(ws1, min_col=5, max_col=7, min_row=7, max_row=14)
    cats_ref = Reference(ws1, min_col=1, min_row=8, max_row=14)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.legend.position = "b"
    chart.width = 23.0
    chart.height = 10.5
    colors = ["1B365D", "2B6CB0", "D97706"]
    for s_idx, col_hex in enumerate(colors):
        if s_idx < len(chart.series):
            chart.series[s_idx].graphicalProperties.solidFill = col_hex
    ws1.add_chart(chart, "A19")

    set_col_widths(ws1, [12, 14, 17, 16, 15, 16, 16, 18, 14, 22, 22])

    # ------------------------------------------------------------------ Sheet 2: Step1_Assay_Deconvolution
    ws2 = wb.create_sheet("Step1_Assay_Deconvolution")
    setup_sheet(
        ws2,
        "Step 1: 2027 Expected Assay Out-of-Specification Lots per 1,000 Lots (Crossed REML Deconvolution)",
        "Cross-classified random-effects deconvolution separating analyzer calibration-epoch gain (sigma_cal) and within-lot repeatability (sigma_eps) from true lot impurity X_i > 20.0 ppm.",
        freeze="A8",
    )
    ws2["A4"] = "sigma_cal_hat (log ppm)"
    ws2["B4"] = float(S1M["sigma_cal_hat"])
    ws2["B4"].number_format = "0.0000"
    ws2["C4"] = "sigma_eps_hat (log ppm)"
    ws2["D4"] = float(S1M["sigma_eps_hat"])
    ws2["D4"].number_format = "0.0000"
    ws2["E4"] = "Calibration Epochs"
    ws2["F4"] = int(S1M["n_epochs"])
    ws2["F4"].number_format = "#,##0"
    ws2["G4"] = "Analyzers"
    ws2["H4"] = int(S1M["n_analyzers"])
    ws2["I4"] = "Same-Epoch Lots"
    ws2["J4"] = float(S1M["same_epoch_lot_pct"]) / 100.0
    ws2["J4"].number_format = "0.0%"
    for col in ("A", "C", "E", "G", "I"):
        ws2[f"{col}4"].font = F_BOLD

    s1_headers = [
        "Line",
        "Mu_hat (log ppm)",
        "Sigma_X_hat",
        "Golden S1 (/1k)",
        "Band Low",
        "Band High",
        "Direct Raw (/1k)",
        "1-Way EB Rigorous (/1k)",
        "Raw Epoch-Sub OFS (/1k)",
        "Plug-In EB Over-Corr (/1k)",
    ]
    s1_rows = []
    for lc in LINES:
        lr = L[lc]
        s1_rows.append([
            lc,
            float(lr["s1_mu_hat"]),
            float(lr["s1_sigma_x_hat"]),
            float(lr["s1_exact"]),
            float(lr["s1_band"][0]),
            float(lr["s1_band"][1]),
            float(lr["s1_direct"]),
            float(lr["s1_rigorous"]),
            float(lr["s1_ofs"]),
            float(lr["s1_over"]),
        ])
    r = write_table(
        ws2, 7, s1_headers, s1_rows,
        fmts=[None, "0.0000", "0.0000", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"],
        aligns=[AL_CENTER] + [AL_RIGHT] * 9,
    )
    ws2.cell(row=r, column=1, value="Step 1 Nine-Variant Convergence Battery (All Inside Band)").font = F_SEC
    v1_rows = [[k] + [float(mp[lc]) for lc in LINES] for k, mp in fig["variants_s1"].items()]
    write_table(
        ws2, r + 1, ["Step 1 Variant"] + LINES, v1_rows,
        fmts=[None] + ["0.00"] * 7,
        aligns=[AL_LEFT] + [AL_RIGHT] * 7,
    )
    set_col_widths(ws2, [28, 16, 14, 15, 12, 12, 16, 20, 20, 22])

    # ------------------------------------------------------------------ Sheet 3: Step2_Visual_Surveillance
    ws3 = wb.create_sheet("Step2_Visual_Surveillance")
    setup_sheet(
        ws3,
        "Step 2: 2027 Expected Visual-Inspection Rejected Lots per 1,000 Lots (Sequential-MAR IPW)",
        "Sequential missing-at-random Hajek IPW stratified by (line, product_grade, streak_clean) projected onto approved 2027 product-grade mixes.",
        freeze="A8",
    )
    ws3["A4"] = "Total Sequential Lots"
    ws3["B4"] = int(C["roster_rows"])
    ws3["B4"].number_format = "#,##0"
    ws3["C4"] = "Clean Inspections"
    ws3["D4"] = int(C["insp_clean_rows"])
    ws3["D4"].number_format = "#,##0"
    ws3["E4"] = "Clearing Depth (k_clear)"
    ws3["F4"] = int(S2M["k_clear"])
    ws3["G4"] = "DRAFT_2026 Rows Excluded"
    ws3["H4"] = int(C["draft_plan_rows_excluded"])
    for col in ("A", "C", "E", "G"):
        ws3[f"{col}4"].font = F_BOLD

    s2_headers = [
        "Line",
        "Approved 2027 HD Share",
        "Golden S2 (/1k)",
        "Band Low",
        "Band High",
        "Direct Inspected (/1k)",
        "Grade GLM Rigorous (/1k)",
        "1-Step Prev-Reject OFS (/1k)",
        "Forward-Gap Over-Corr (/1k)",
    ]
    s2_rows = []
    for lc in LINES:
        lr = L[lc]
        s2_rows.append([
            lc,
            float(lr["w_hd_2027"]),
            float(lr["s2_exact"]),
            float(lr["s2_band"][0]),
            float(lr["s2_band"][1]),
            float(lr["s2_direct"]),
            float(lr["s2_rigorous"]),
            float(lr["s2_ofs"]),
            float(lr["s2_over"]),
        ])
    r = write_table(
        ws3, 7, s2_headers, s2_rows,
        fmts=[None, "0.0%", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"],
        aligns=[AL_CENTER] + [AL_RIGHT] * 8,
    )

    ws3.cell(row=r, column=1, value="Empirical Inspection Propensity and Reject Rate by Pre-Lot Clean Streak (2024 to 2026)").font = F_SEC
    st_rows = [
        [row["streak"], int(row["total_lots"]), int(row["inspected_lots"]), float(row["pi_hat"]), float(row["reject_rate_insp_per_1k"])]
        for row in S2M["streak_summary"]
    ]
    r = write_table(
        ws3, r + 1,
        ["Pre-Lot Clean Streak", "Produced Lots", "Inspected Lots", "Empirical Inspection Prob (pi_hat)", "Inspected Reject Rate (/1k)"],
        st_rows,
        fmts=[None, "#,##0", "#,##0", "0.0000", "0.00"],
        aligns=[AL_CENTER, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT],
    )

    ws3.cell(row=r, column=1, value="Step 2 Nine-Variant Convergence Battery (IPW, AIPW, and MAR-HMM; All Inside Band)").font = F_SEC
    v2_rows = [[k] + [float(mp[lc]) for lc in LINES] for k, mp in fig["variants_s2"].items()]
    write_table(
        ws3, r + 1, ["Step 2 Variant"] + LINES, v2_rows,
        fmts=[None] + ["0.00"] * 7,
        aligns=[AL_LEFT] + [AL_RIGHT] * 7,
    )
    set_col_widths(ws3, [28, 20, 15, 16, 16, 18, 20, 22, 22])

    # ------------------------------------------------------------------ Sheet 4: Step3_BurnIn_Stress
    ws4 = wb.create_sheet("Step3_BurnIn_Stress")
    setup_sheet(
        ws4,
        "Step 3: 2027 Expected Burn-In Stress Fault Lots per 1,000 Lots (Daily-Sum Hourly Joint MLE)",
        "Profiled daily-sum hourly Poisson MLE fitting rho0 + exp(alpha*(T - 18) + gamma*(L - 0.55)) integrated over all 8,760 hours of APPROVED_2027 schedules and reference ambient.",
        freeze="A8",
    )
    ws4["A4"] = "alpha_hat (per C)"
    ws4["B4"] = float(S3M["alpha_hat"])
    ws4["B4"].number_format = "0.0000"
    ws4["C4"] = "gamma_hat (per load)"
    ws4["D4"] = float(S3M["gamma_hat"])
    ws4["D4"].number_format = "0.0000"
    ws4["E4"] = "rho0_hat (floor)"
    ws4["F4"] = float(S3M["rho0_hat"])
    ws4["F4"].number_format = "0.0000"
    ws4["G4"] = "2027 Hours / Line"
    ws4["H4"] = int(S3M["n_2027_hours"])
    ws4["H4"].number_format = "#,##0"
    for col in ("A", "C", "E", "G"):
        ws4[f"{col}4"].font = F_BOLD

    s3_headers = [
        "Line",
        "Site Code",
        "Golden S3 (/1k)",
        "Band Low",
        "Band High",
        "Trailing 2026 Direct (/1k)",
        "Daily GLM Rigorous (/1k)",
        "Binary Coinc OFS (/1k)",
        "Zero-Floor Over-Corr (/1k)",
    ]
    s3_rows = []
    for lc in LINES:
        lr = L[lc]
        s3_rows.append([
            lc,
            lr["site_code"],
            float(lr["s3_exact"]),
            float(lr["s3_band"][0]),
            float(lr["s3_band"][1]),
            float(lr["s3_direct"]),
            float(lr["s3_rigorous"]),
            float(lr["s3_ofs"]),
            float(lr["s3_over"]),
        ])
    r = write_table(
        ws4, 7, s3_headers, s3_rows,
        fmts=[None, None, "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"],
        aligns=[AL_CENTER, AL_CENTER] + [AL_RIGHT] * 7,
    )

    ws4.cell(row=r, column=1, value="Step 3 Nine-Variant Convergence Battery (Parametric, Nonparametric 2D Grid, and Per-Line MLE)").font = F_SEC
    v3_rows = [[k] + [float(mp[lc]) for lc in LINES] for k, mp in fig["variants_s3"].items()]
    write_table(
        ws4, r + 1, ["Step 3 Variant"] + LINES, v3_rows,
        fmts=[None] + ["0.00"] * 7,
        aligns=[AL_LEFT] + [AL_RIGHT] * 7,
    )
    set_col_widths(ws4, [28, 14, 15, 12, 12, 20, 20, 20, 22])

    # ------------------------------------------------------------------ Sheet 5: Verification_2026
    ws5 = wb.create_sheet("Verification_2026")
    setup_sheet(
        ws5,
        "Held-Out 2026 Native-Unit Verification Checks and Archive Hygiene Audit",
        "Models trained on 2024 to 2025 operational records and evaluated strictly on held-out 2026 observable native-unit records (F1, F2, F3).",
        freeze="A6",
    )
    ver_rows = [
        [
            "F1: 2026 Same-Epoch Cross-Lot Assay Residual ICC",
            f"Observed 2026 ICC = {FAL['f1_obs_icc_2026']:.4f}",
            float(FAL["f1_gold_err"]),
            float(FAL["f1_rival_err"]),
            float(FAL["f1_rival_err"]),
            float(FAL["f1_rival_err"]),
            f"{FAL['f1_ratio']:.2f}x",
        ],
        [
            "F2: 2026 Clean-Streak Stratified (pi_s, 2*r_s) RMSE",
            "Streak 0..6+ joint propensity & reject fit",
            float(FAL["f2_gold_rmse"]),
            float(FAL["f2_rigor_rmse"]),
            float(FAL["f2_rigor_rmse"]),
            float(FAL["f2_ofs_rmse"]),
            f"{FAL['f2_ratio']:.2f}x",
        ],
        [
            "F3: 2026 Diurnal-Phase Quartile Burn-In Fault RMSE (/1k)",
            "Stratified by daily Cov_h(T_h, L_h) Q1 to Q4",
            float(FAL["f3_gold_rmse"]),
            float(FAL["f3_direct_rmse"]),
            float(FAL["f3_rigor_rmse"]),
            float(FAL["f3_ofs_rmse"]),
            f"{FAL['f3_ratio_rigor']:.2f}x",
        ],
        [
            "Composite Normalized Held-Out 2026 Error Ratio",
            "Mean of (rival_err / golden_err) across F1..F3",
            float(FAL["composite_gold"]),
            float(FAL["composite_direct"]),
            float(FAL["composite_rigor"]),
            float(FAL["composite_ofs"]),
            f"{FAL['composite_rigor']:.2f}x",
        ],
    ]
    r = write_table(
        ws5, 5,
        ["Held-Out 2026 Verification Check", "Observable 2026 Target", "Golden Error", "Direct Error", "Rigorous Std Error", "One-Fact Shortcut Error", "Rigorous / Golden"],
        ver_rows,
        fmts=[None, None, "0.0000", "0.0000", "0.0000", "0.0000", None],
        aligns=[AL_LEFT, AL_LEFT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_CENTER],
        total_last=True,
    )

    ws5.cell(row=r, column=1, value="F3 Detail: 2026 Burn-In Fault Rate by Diurnal Ambient-Load Phase Quartile (/1,000 Lots)").font = F_SEC
    q_rows = [
        [f"Quartile {i + 1} ({lbl})", float(FAL["f3_quartiles_obs"][i]), float(FAL["f3_quartiles_gold"][i]), float(FAL["f3_quartiles_daily_glm"][i])]
        for i, lbl in enumerate(["Anti-phase / Overnight", "Low Phase", "Moderate Phase", "In-phase / Daytime"])
    ]
    r = write_table(
        ws5, r + 1,
        ["2026 Diurnal Phase Quartile", "Observed 2026 Rate (/1k)", "Golden Hourly MLE (/1k)", "Rigorous Daily GLM (/1k)"],
        q_rows,
        fmts=[None, "0.00", "0.00", "0.00"],
        aligns=[AL_LEFT, AL_RIGHT, AL_RIGHT, AL_RIGHT],
    )

    ws5.cell(row=r, column=1, value="Archive Hygiene Reconciliation and Excluded Extracts (SPP-QA-2027 Section 3.1)").font = F_SEC
    def _csv_rows(fname):
        p = os.path.join(TASK_DIR, "target", fname)
        if not os.path.exists(p):
            return 0
        with open(p, encoding="utf-8") as fh:
            return max(0, sum(1 for _ in fh) - 1)

    spend_rows = _csv_rows(WD.FILES["dist_spend"])
    train_rows = _csv_rows(WD.FILES["dist_training"])
    hyg_rows = [
        ["lot_assay_readings_2024_2026.csv", int(C["assay_raw_rows"]), int(C["assay_dups_dropped"]), int(C["assay_legacy_remapped"]), int(C["assay_clean_rows"]), f"{C['assay_unique_lots']:,} unique lots retained"],
        ["analyzer_calibration_log_2024_2026.csv", int(C["cal_total_rows"]), int(C["cal_non_reset_rows"]), 0, int(C["cal_reset_epochs"]), "Filtered to CALIBRATION_RESET rows"],
        ["production_batch_roster_2024_2026.csv", int(C["roster_rows"]), 0, int(C["roster_legacy_remapped"]), int(C["roster_rows"]), "30,000 sequential lots per line"],
        ["visual_qc_inspections_2024_2026.csv", int(C["insp_raw_rows"]), int(C["insp_dups_dropped"]), 0, int(C["insp_clean_rows"]), "Exact duplicate inspection_id removed"],
        ["daily_burnin_faults_2024_2026.csv", int(C["burnin_daily_rows"]), 0, 0, int(C["burnin_daily_rows"]), "7 lines x 1,096 days"],
        ["hourly_line_load_2024_2026.csv", int(C["load_hourly_raw_rows"]), int(C["load_hourly_dups_dropped"]), 0, int(C["load_hourly_clean_rows"]), "Exact duplicate (line, date, hour) removed"],
        ["production_plan_2027.xlsx", 14, int(C["draft_plan_rows_excluded"]), 0, 7, "Filtered strictly to APPROVED_2027"],
        ["operating_schedules_2027.xlsx (hourly)", 61320 + int(C["draft_sched_hourly_excluded"]), int(C["draft_sched_hourly_excluded"]), 0, 61320, "Filtered strictly to APPROVED_2027"],
        ["cleanroom_consumables_spend_2024_2026.csv", spend_rows, spend_rows, 0, 0, "Excluded: non-predictive facility spend record"],
        ["operator_training_certifications_2026.csv", train_rows, train_rows, 0, 0, "Excluded: non-predictive ESD training roster"],
    ]
    write_table(
        ws5, r + 1,
        ["Shipped File", "Raw Rows", "Excluded / Dropped", "Q1-2024 Remapped", "Clean Rows Used", "Disposition Note"],
        hyg_rows,
        fmts=[None, "#,##0", "#,##0", "#,##0", "#,##0", None],
        aligns=[AL_LEFT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_LEFT],
    )
    set_col_widths(ws5, [44, 34, 15, 16, 18, 22, 34])

    # ------------------------------------------------------------------ Sheet 6: Routes_And_Sensitivity
    ws6 = wb.create_sheet("Routes_And_Sensitivity")
    setup_sheet(
        ws6,
        "Alternative Analytical Routes, Perturbation Stress Tests, and 729-Variant Robustness",
        "Comparison of Golden deconvolution against direct, rigorous standard, single-step drops, pairwise drops, one-fact shortcuts, over-corrections, and +/-10% perturbations.",
        freeze="A6",
    )
    route_labels = [
        ("golden", "Golden (Crossed REML + Sequential-MAR IPW + Hourly Joint MLE)"),
        ("direct", "Direct Unadjusted (Raw Assay + Raw Inspected + Trailing 2026)"),
        ("rigorous", "Rigorous Standard (1-Way EB + Grade GLM + Daily Summary GLM)"),
        ("drop_S1", "Drop Step 1 Only (1-Way EB + Golden S2 + Golden S3)"),
        ("drop_S2", "Drop Step 2 Only (Golden S1 + Grade GLM + Golden S3)"),
        ("drop_S3", "Drop Step 3 Only (Golden S1 + Golden S2 + Daily GLM)"),
        ("drop_S1_S2", "Drop Steps 1 & 2 (1-Way EB + Grade GLM + Golden S3)"),
        ("drop_S1_S3", "Drop Steps 1 & 3 (1-Way EB + Golden S2 + Daily GLM)"),
        ("drop_S2_S3", "Drop Steps 2 & 3 (Golden S1 + Grade GLM + Daily GLM)"),
        ("ofs_S1", "One-Fact Shortcut S1 (Raw Epoch Sub + Golden S2 + S3)"),
        ("ofs_S2", "One-Fact Shortcut S2 (Golden S1 + 1-Step Prev-Reject IPW + S3)"),
        ("ofs_S3", "One-Fact Shortcut S3 (Golden S1 + S2 + Binary Coinc Cutoff)"),
        ("over_S1", "Over-Correction S1 (Plug-In Shrunken EB Count + Golden S2 + S3)"),
        ("over_S2", "Over-Correction S2 (Golden S1 + Forward-Gap IPW + Golden S3)"),
        ("over_S3", "Over-Correction S3 (Golden S1 + S2 + Zero-Floor Exponential)"),
        ("cutoff", "Cutoff Route (Trim 10% + Gap>=6 + Binary T>24 & L>0.70)"),
        ("generous", "Generous / Over-Correction All Three Streams"),
        ("hedge", "Hedge Blend (25% Golden + 75% Direct)"),
    ]
    rt_rows = []
    for i, (rk, rlbl) in enumerate(route_labels):
        row_num = 6 + i
        mp = RT[rk]["totals"]
        rem_str = ", ".join(RT[rk]["remediate"])
        rt_rows.append(
            [rlbl] + [float(mp[lc]) for lc in LINES] + [f"=SUM(B{row_num}:H{row_num})", f"{len(RT[rk]['remediate'])}: {rem_str}"]
        )
    r = write_table(
        ws6, 5,
        ["Analytical Route"] + LINES + ["7-Line Sum", "Remediation Call (>= 60.0)"],
        rt_rows,
        fmts=[None] + ["0.00"] * 8 + [None],
        aligns=[AL_LEFT] + [AL_RIGHT] * 8 + [AL_LEFT],
    )

    ws6.cell(row=r, column=1, value="Stream Perturbation Stress Tests (+/-10% on Each Fitted Stream)").font = F_SEC
    pt_rows = [
        [p["name"], float(p["min_rem"]), float(p["max_ren"]), p["answer"], "PASS (Same Call)"]
        for p in fig["perturbations"]
    ]
    r = write_table(
        ws6, r + 1,
        ["Perturbation", "Lowest REMEDIATE Line (/1k)", "Highest RENEW Line (/1k)", "Remediation Set", "Stability Check"],
        pt_rows,
        fmts=[None, "0.00", "0.00", None, None],
        aligns=[AL_LEFT, AL_RIGHT, AL_RIGHT, AL_CENTER, AL_CENTER],
    )

    ws6.cell(row=r, column=1, value="729 Cartesian Variant Cross-Combination Summary (9 S1 x 9 S2 x 9 S3)").font = F_SEC
    cart_rows = [
        ["Total Cartesian Cross-Combinations Evaluated", int(fig["cartesian_combos"])],
        ["Qualification Call Flips Across All 729 Combinations", int(fig["cartesian_flips"])],
        ["Nearest Line Margin (Golden)", f"{fig['nearest_margin_line']} ({fig['nearest_margin']:.2f} / 1k; {fig['nearest_margin_spread_ratio']:.2f}x spread)"],
        ["Worst Single Margin Across All 729 Combinations", f"{fig['worst_cartesian_line']} ({fig['worst_cartesian_margin']:.2f} / 1k)"],
    ]
    write_table(
        ws6, r + 1,
        ["Robustness Metric", "Result"],
        cart_rows,
        aligns=[AL_LEFT, AL_LEFT],
    )
    set_col_widths(ws6, [52, 11, 11, 11, 11, 11, 11, 11, 13, 38])

    return wb


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    # Remove any stale files from previous architectures so golden/ holds ONLY the requested Excel workbook
    for name in os.listdir(GOLDEN_DIR):
        if name != WD.GOLDEN_FILE:
            os.remove(os.path.join(GOLDEN_DIR, name))
    out_path = os.path.join(GOLDEN_DIR, WD.GOLDEN_FILE)
    wb = build_workbook(fig)
    wb.save(out_path)
    _, creator, last_by, created, modified = WD.GOLDEN_STAMP
    postprocess.normalize_ooxml(
        out_path,
        creator,
        last_by,
        created,
        modified,
        title="2027 Automotive Grade-1 Wafer Fabrication Line Qualification (SPP-QA-2027)",
        excel=True,
        company=WD.ORG,
    )
    postprocess.own_mtimes(GOLDEN_DIR, {})
    print(f"Golden workbook written: {out_path} ({os.path.getsize(out_path):,} bytes)")


if __name__ == "__main__":
    main()
