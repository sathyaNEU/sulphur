#!/usr/bin/env python3
"""Build realistic analyst-grade golden deliverables for ag_task10 v3:
  1. ag_task10/golden/mair_reinsurance_renewal_2027.csv
  2. ag_task10/golden/mair_reinsurance_renewal_2027.xlsx (7 linked live-formula tabs + embedded chart)
  3. ag_task10/golden.zip (exact pair of requested deliverables, scrubbed via postprocess.py)
"""
import csv
import datetime as dt
import json
import os
import sys
from zoneinfo import ZoneInfo

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
CSV_NAME = "mair_reinsurance_renewal_2027.csv"
XLSX_NAME = "mair_reinsurance_renewal_2027.xlsx"

CET = ZoneInfo("Europe/Paris")

# Executive navy/slate corporate mutual palette (realistic actuarial board workbook)
NAVY = PatternFill("solid", fgColor="1B365D")
SLATE = PatternFill("solid", fgColor="335C67")
SUB_HDR = PatternFill("solid", fgColor="E9EFF5")
ZEBRA = PatternFill("solid", fgColor="F7F9FC")
GREEN_BG = PatternFill("solid", fgColor="E3F2E8")
AMBER_BG = PatternFill("solid", fgColor="FDF1E6")
TOT_BG = PatternFill("solid", fgColor="DCE6F1")

F_TITLE = Font(name="Calibri", size=13, bold=True, color="1B365D")
F_SUB = Font(name="Calibri", size=10, italic=True, color="4B5563")
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_SEC = Font(name="Calibri", size=10.5, bold=True, color="1B365D")
F_BODY = Font(name="Calibri", size=10, color="111827")
F_BOLD = Font(name="Calibri", size=10, bold=True, color="111827")
F_SW = Font(name="Calibri", size=10, bold=True, color="14532D")
F_RT = Font(name="Calibri", size=10, bold=True, color="9A3412")

THIN = Side(border_style="thin", color="CBD5E1")
MED = Side(border_style="medium", color="1B365D")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOT_BORDER = Border(left=THIN, right=THIN, top=MED, bottom=MED)


def _fmt_zero(val):
    return 0.0 if abs(val) < 1e-9 else val


def _apply_header(ws, row_idx, headers, fill=NAVY):
    for c_i, h in enumerate(headers, 1):
        cell = ws.cell(row=row_idx, column=c_i, value=h)
        cell.fill = fill
        cell.font = F_HDR
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BOX
    ws.row_dimensions[row_idx].height = 26


def _set_widths(ws, widths):
    for col_let, w in widths.items():
        ws.column_dimensions[col_let].width = w


def build_goldens():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    order = fig["desc_order"]
    br = fig["branches"]
    ctrl = fig["controls"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]

    # -------------------------------------------------------------------------
    # 1. CSV Register: mair_reinsurance_renewal_2027.csv
    # -------------------------------------------------------------------------
    csv_path = os.path.join(GOLDEN_DIR, CSV_NAME)
    csv_fields = [
        "rank", "branch_code", "branch_name", "renewal_decision_2027",
        "s1_occurrence_xol_eur_m", "s1_band_low_eur_m", "s1_band_high_eur_m",
        "s2_group_captive_eur_m", "s2_band_low_eur_m", "s2_band_high_eur_m",
        "s3_iot_savings_eur_m", "s3_band_low_eur_m", "s3_band_high_eur_m",
        "gross_program_benefit_eur_m", "firm_net_program_cost_eur_m",
        "net_program_surplus_eur_m", "surplus_band_low_eur_m", "surplus_band_high_eur_m",
    ]
    csv_rows = []
    for b in order:
        rec = br[b]
        csv_rows.append(dict(
            rank=rec["rank"],
            branch_code=b,
            branch_name=rec["branch_name"],
            renewal_decision_2027=rec["renewal_decision"],
            s1_occurrence_xol_eur_m=f"{_fmt_zero(rec['s1_xol_eur_m']):.2f}",
            s1_band_low_eur_m=f"{_fmt_zero(rec['s1_band'][0]):.2f}",
            s1_band_high_eur_m=f"{_fmt_zero(rec['s1_band'][1]):.2f}",
            s2_group_captive_eur_m=f"{_fmt_zero(rec['s2_captive_eur_m']):.2f}",
            s2_band_low_eur_m=f"{_fmt_zero(rec['s2_band'][0]):.2f}",
            s2_band_high_eur_m=f"{_fmt_zero(rec['s2_band'][1]):.2f}",
            s3_iot_savings_eur_m=f"{_fmt_zero(rec['s3_iot_eur_m']):.2f}",
            s3_band_low_eur_m=f"{_fmt_zero(rec['s3_band'][0]):.2f}",
            s3_band_high_eur_m=f"{_fmt_zero(rec['s3_band'][1]):.2f}",
            gross_program_benefit_eur_m=f"{_fmt_zero(rec['gross_benefit_eur_m']):.2f}",
            firm_net_program_cost_eur_m=f"{_fmt_zero(rec['firm_cost_2027_eur_m']):.2f}",
            net_program_surplus_eur_m=f"{_fmt_zero(rec['net_surplus_eur_m']):.2f}",
            surplus_band_low_eur_m=f"{_fmt_zero(rec['surplus_band'][0]):.2f}",
            surplus_band_high_eur_m=f"{_fmt_zero(rec['surplus_band'][1]):.2f}",
        ))
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=csv_fields)
        w.writeheader()
        w.writerows(csv_rows)

    # -------------------------------------------------------------------------
    # 2. Linked Multi-Sheet Workbook: mair_reinsurance_renewal_2027.xlsx
    # -------------------------------------------------------------------------
    wb = openpyxl.Workbook()

    # Sheet 1: Executive_Summary
    ws_ex = wb.active
    ws_ex.title = "Executive_Summary"
    ws_ex.views.sheetView[0].showGridLines = True
    ws_ex["A1"] = "Mutuelle d'Assurance Industrielle du Rhone (MAIR) - 2027 Reinsurance Program Renewal Review"
    ws_ex["A1"].font = F_TITLE
    ws_ex["A2"] = "Board Placement Committee Summary | Standard MAIR-RE-2027 | Figures in EUR M (Switch iff Net Program Surplus >= 0.00 EUR M)"
    ws_ex["A2"].font = F_SUB

    # Portfolio KPI Strip
    _apply_header(ws_ex, 4, ["Portfolio Metric", "2027 Value", "Basis / Governance Reference"], fill=SLATE)
    kpis = [
        ("Branches Recommended to Switch", '=COUNTIF(Branch_Renewal_2027!J5:J11,"Switch to Proposed Program")', "Net Program Surplus >= 0.00 EUR M (LYON-CHIM, MARS-PORT, TOUL-AERO, NANT-NAVA)", "0"),
        ("Branches Recommended to Retain", '=COUNTIF(Branch_Renewal_2027!J5:J11,"Retain Existing Treaty")', "Net Program Surplus < 0.00 EUR M (LILL-TEXT, STRAS-MACH, GREN-ELEC)", "0"),
        ("Total Switch-Group Net Surplus (EUR M)", '=SUMIF(Branch_Renewal_2027!J5:J11,"Switch to Proposed Program",Branch_Renewal_2027!I5:I11)', "Aggregate expected annual surplus across the 4 Switch branches", "+#,##0.00;-#,##0.00;0.00"),
        ("Total Proposed Gross Benefit (All 7, EUR M)", "=Branch_Renewal_2027!G12", "Sum of S1 XoL + S2 Captive + S3 IoT across 7 branches", "#,##0.00"),
        ("Total Binding Firm Program Cost (All 7, EUR M)", "=Branch_Renewal_2027!H12", "FIRM_2027 binding quotes only (3 INDICATIVE_2026 rows excluded)", "#,##0.00"),
        ("Thinnest Decision Margin (EUR M)", "=MIN(ABS(Branch_Renewal_2027!I5:I11))", "NANT-NAVA (+1.58 EUR M); 0/1,000 Cartesian variant call flips", "#,##0.00"),
    ]
    # Note: Avoid CSE array formula MIN(ABS(...)) in Calc! Compute clean explicit non-array min margin via helper or Branch_Renewal_2027!K12!
    kpis[-1] = (
        "Thinnest Decision Margin (EUR M)",
        "=MIN(Branch_Renewal_2027!K5:K11)",
        f"{fig['min_margin_branch']} (+{fig['min_margin_val']:.2f} EUR M); {fig['cartesian']['n_flips']}/{fig['cartesian']['n_combos']:,} Cartesian cross-specification flips",
        "#,##0.00",
    )
    for r_off, (lbl, formula, note, nfmt) in enumerate(kpis, start=5):
        ws_ex.cell(row=r_off, column=1, value=lbl).font = F_BOLD
        c_v = ws_ex.cell(row=r_off, column=2, value=formula)
        c_v.font = F_BOLD
        c_v.number_format = nfmt
        c_v.alignment = Alignment(horizontal="right")
        ws_ex.cell(row=r_off, column=3, value=note).font = F_BODY
        for ci in (1, 2, 3):
            ws_ex.cell(row=r_off, column=ci).border = BOX
            if r_off % 2 == 0:
                ws_ex.cell(row=r_off, column=ci).fill = ZEBRA

    # Executive Branch Table linked dynamically to Branch_Renewal_2027
    ws_ex["A13"] = "2027 Underwriting Branch Renewal Decisions (Ranked Descending by Net Program Surplus)"
    ws_ex["A13"].font = F_SEC
    _apply_header(ws_ex, 14, [
        "Rank", "Branch", "Branch Name", "S1: XoL (EUR M)", "S2: Captive (EUR M)",
        "S3: IoT (EUR M)", "Gross Benefit", "Firm Cost", "Net Surplus", "2027 Renewal Decision",
    ])
    for idx_b, b in enumerate(order, start=0):
        er = 15 + idx_b
        src_r = 5 + idx_b
        ws_ex.cell(row=er, column=1, value=f"=Branch_Renewal_2027!A{src_r}")
        ws_ex.cell(row=er, column=2, value=f"=Branch_Renewal_2027!B{src_r}")
        ws_ex.cell(row=er, column=3, value=f"=Branch_Renewal_2027!C{src_r}")
        ws_ex.cell(row=er, column=4, value=f"=Branch_Renewal_2027!D{src_r}")
        ws_ex.cell(row=er, column=5, value=f"=Branch_Renewal_2027!E{src_r}")
        ws_ex.cell(row=er, column=6, value=f"=Branch_Renewal_2027!F{src_r}")
        ws_ex.cell(row=er, column=7, value=f"=Branch_Renewal_2027!G{src_r}")
        ws_ex.cell(row=er, column=8, value=f"=Branch_Renewal_2027!H{src_r}")
        ws_ex.cell(row=er, column=9, value=f"=Branch_Renewal_2027!I{src_r}")
        ws_ex.cell(row=er, column=10, value=f"=Branch_Renewal_2027!J{src_r}")
        is_sw = br[b]["net_surplus_exact"] >= 0.0
        for ci in range(1, 11):
            c = ws_ex.cell(row=er, column=ci)
            c.border = BOX
            c.font = F_BOLD if ci in (2, 9) else F_BODY
            if ci == 10:
                c.fill = GREEN_BG if is_sw else AMBER_BG
                c.font = F_SW if is_sw else F_RT
                c.alignment = Alignment(horizontal="center")
            elif ci == 1:
                c.alignment = Alignment(horizontal="center")
            elif ci in (4, 5, 6, 7, 8):
                c.number_format = "#,##0.00"
            elif ci == 9:
                c.number_format = "+#,##0.00;-#,##0.00;0.00"
    # Portfolio Total Row on Executive_Summary
    ws_ex.cell(row=22, column=1, value="")
    ws_ex.cell(row=22, column=2, value="TOTAL")
    ws_ex.cell(row=22, column=3, value="All 7 Underwriting Branches")
    for ci, col_let in [(4, "D"), (5, "E"), (6, "F"), (7, "G"), (8, "H"), (9, "I")]:
        c = ws_ex.cell(row=22, column=ci, value=f"=SUM({col_let}15:{col_let}21)")
        c.number_format = "+#,##0.00;-#,##0.00;0.00" if ci == 9 else "#,##0.00"
    ws_ex.cell(row=22, column=10, value="4 Switch / 3 Retain").alignment = Alignment(horizontal="center")
    for ci in range(1, 11):
        c = ws_ex.cell(row=22, column=ci)
        c.fill = TOT_BG
        c.font = F_BOLD
        c.border = TOT_BORDER

    # Embedded native openpyxl BarChart on Executive_Summary
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Projected 2027 Net Program Surplus by Branch (EUR M)"
    chart.y_axis.title = "Net Program Surplus (EUR M)"
    chart.x_axis.title = "Underwriting Branch"
    data_ref = Reference(ws_ex, min_col=9, min_row=14, max_row=21)
    cats_ref = Reference(ws_ex, min_col=2, min_row=15, max_row=21)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.legend = None
    chart.width = 18
    chart.height = 9.5
    ws_ex.add_chart(chart, "A24")
    _set_widths(ws_ex, {"A": 26, "B": 15, "C": 38, "D": 15, "E": 16, "F": 15, "G": 14, "H": 13, "I": 14, "J": 26})

    # -------------------------------------------------------------------------
    # Sheet 2: Branch_Renewal_2027 (Master linked reconciliation sheet)
    # -------------------------------------------------------------------------
    ws_br = wb.create_sheet("Branch_Renewal_2027")
    ws_br["A1"] = "2027 Branch Reinsurance Renewal Reconciliation (All Links Live to S1, S2, S3 Tabs)"
    ws_br["A1"].font = F_TITLE
    ws_br["A2"] = "Switch threshold: 0.00 EUR M (inclusive, MAIR-RE-2027 Sec 2.1). Binding costs filtered to quote_status = FIRM_2027."
    ws_br["A2"].font = F_SUB
    ws_br["L1"] = "Threshold"
    ws_br["L1"].font = F_BOLD
    ws_br["M1"] = float(fig["threshold_surplus_eur_m"])
    ws_br["M1"].number_format = "0.00"
    ws_br["M1"].font = F_BOLD

    _apply_header(ws_br, 4, [
        "Rank", "Branch Code", "Branch Name", "S1: XoL Recovery (EUR M)", "S2: Captive Credit (EUR M)",
        "S3: IoT Savings (EUR M)", "Gross Benefit (EUR M)", "Firm Cost (EUR M)", "Net Surplus (EUR M)",
        "2027 Renewal Decision", "Abs Margin (EUR M)", "Surplus Band Low", "Surplus Band High",
    ])
    for idx_b, b in enumerate(order):
        r_i = 5 + idx_b
        rec = br[b]
        ws_br.cell(row=r_i, column=1, value=rec["rank"]).alignment = Alignment(horizontal="center")
        ws_br.cell(row=r_i, column=2, value=b).font = F_BOLD
        ws_br.cell(row=r_i, column=3, value=rec["branch_name"])
        ws_br.cell(row=r_i, column=4, value=f"=S1_Corridor_XoL!G{r_i}")
        ws_br.cell(row=r_i, column=5, value=f"=S2_Group_Captive!E{r_i}")
        ws_br.cell(row=r_i, column=6, value=f"=S3_IoT_Endorsement!G{r_i}")
        ws_br.cell(row=r_i, column=7, value=f"=SUM(D{r_i}:F{r_i})")
        ws_br.cell(row=r_i, column=8, value=rec["firm_cost_2027_eur_m"])
        ws_br.cell(row=r_i, column=9, value=f"=G{r_i}-H{r_i}")
        ws_br.cell(row=r_i, column=10, value=f'=IF(I{r_i}>=$M$1,"Switch to Proposed Program","Retain Existing Treaty")')
        ws_br.cell(row=r_i, column=11, value=f"=ABS(I{r_i}-$M$1)")
        ws_br.cell(row=r_i, column=12, value=rec["surplus_band"][0])
        ws_br.cell(row=r_i, column=13, value=rec["surplus_band"][1])
        is_sw = rec["net_surplus_exact"] >= 0.0
        for ci in range(1, 14):
            c = ws_br.cell(row=r_i, column=ci)
            c.border = BOX
            if ci != 2:
                c.font = F_BODY
            if ci == 10:
                c.fill = GREEN_BG if is_sw else AMBER_BG
                c.font = F_SW if is_sw else F_RT
                c.alignment = Alignment(horizontal="center")
            elif ci in (4, 5, 6, 7, 8, 11):
                c.number_format = "#,##0.00"
            elif ci in (9, 12, 13):
                c.number_format = "+#,##0.00;-#,##0.00;0.00"
                if ci == 9:
                    c.font = F_BOLD

    ws_br.cell(row=12, column=2, value="TOTAL")
    ws_br.cell(row=12, column=3, value="Portfolio Total (7 Branches)")
    for ci, col_let in [(4, "D"), (5, "E"), (6, "F"), (7, "G"), (8, "H"), (9, "I")]:
        c = ws_br.cell(row=12, column=ci, value=f"=SUM({col_let}5:{col_let}11)")
        c.number_format = "+#,##0.00;-#,##0.00;0.00" if ci == 9 else "#,##0.00"
    ws_br.cell(row=12, column=10, value='=COUNTIF(J5:J11,"Switch to Proposed Program")&" Switch / "&COUNTIF(J5:J11,"Retain Existing Treaty")&" Retain"').alignment = Alignment(horizontal="center")
    ws_br.cell(row=12, column=11, value="=MIN(K5:K11)").number_format = "#,##0.00"
    for ci in range(1, 14):
        c = ws_br.cell(row=12, column=ci)
        c.fill = TOT_BG
        c.font = F_BOLD
        c.border = TOT_BORDER
    _set_widths(ws_br, {
        "A": 8, "B": 14, "C": 36, "D": 18, "E": 18, "F": 18, "G": 17,
        "H": 15, "I": 16, "J": 26, "K": 15, "L": 15, "M": 15,
    })

    # -------------------------------------------------------------------------
    # Sheet 3: S1_Corridor_XoL
    # -------------------------------------------------------------------------
    ws_s1 = wb.create_sheet("S1_Corridor_XoL")
    ws_s1["A1"] = "Step 1: Projected 2027 72-Hour Industrial-Corridor Occurrence XoL Recovery (EUR 3.50M xs EUR 1.20M)"
    ws_s1["A1"].font = F_TITLE
    ws_s1["A2"] = (
        f"Fitted blindly on {ctrl['prop_clean_rows']:,} clean 2019-2026 property claims ({fp['s1']['n_multi_occs']} multi-site corridor occurrences): "
        f"p_hit={fp['s1']['p_hit']:.4f}, lambda={fp['s1']['lam_pool']:.4f}/cluster-yr, sev/TIV log-mean={fp['s1']['mu_ln']:.4f}, log-sd={fp['s1']['sig_ln']:.4f} "
        f"(MC seed {fp['s1']['mc_seed']}, {fp['s1']['n_mc']:,} draws)."
    )
    ws_s1["A2"].font = F_SUB
    _apply_header(ws_s1, 4, [
        "Branch Code", "Sites 2026", "Sites 2027", "Max Cluster N (2026)", "Max Cluster N (2027)",
        "2027 Property TIV (EUR M)", "Golden S1 XoL (EUR M)", "Band Low", "Band High",
        "Trailing 24-26 (Direct)", "Linear TIV (Rigorous)",
    ])
    for idx_b, b in enumerate(order):
        r_i = 5 + idx_b
        rec = br[b]
        vals = [
            b, rec["sites_2026"], rec["sites_2027"], rec["max_cluster_sites_2026"], rec["max_cluster_sites_2027"],
            rec["prop_tiv_2027_eur_m"], rec["s1_xol_exact"], rec["s1_band"][0], rec["s1_band"][1],
            rec["direct_s1"], rec["rigorous_s1"],
        ]
        for ci, v in enumerate(vals, 1):
            c = ws_s1.cell(row=r_i, column=ci, value=v)
            c.border = BOX
            c.font = F_BOLD if ci in (1, 7) else F_BODY
            if ci in (2, 3, 4, 5):
                c.number_format = "#,##0"
            elif ci >= 6:
                c.number_format = "#,##0.00"
    ws_s1.cell(row=12, column=1, value="TOTAL")
    for ci, col_let in [(2, "B"), (3, "C"), (6, "F"), (7, "G"), (10, "J"), (11, "K")]:
        c = ws_s1.cell(row=12, column=ci, value=f"=SUM({col_let}5:{col_let}11)")
        c.number_format = "#,##0" if ci in (2, 3) else "#,##0.00"
    for ci in range(1, 12):
        c = ws_s1.cell(row=12, column=ci)
        c.fill = TOT_BG
        c.font = F_BOLD
        c.border = TOT_BORDER
    _set_widths(ws_s1, {"A": 14, "B": 12, "C": 12, "D": 18, "E": 18, "F": 20, "G": 18, "H": 12, "I": 12, "J": 18, "K": 18})

    # -------------------------------------------------------------------------
    # Sheet 4: S2_Group_Captive
    # -------------------------------------------------------------------------
    ws_s2 = wb.create_sheet("S2_Group_Captive")
    ws_s2["A1"] = "Step 2: Projected 2027 Inuring Parent-Group Captive Stop-Loss Credit (Working Layer <= 250 kEUR/Claim)"
    ws_s2["A1"].font = F_TITLE
    ws_s2["A2"] = (
        f"Fitted blindly on {ctrl['wcl_clean_rows']:,} clean 2019-2026 working claims across {ctrl['group_count']} holding groups ({fp['s2']['n_group_years']} group-years): "
        f"base working rate={fp['s2']['rate_hat']:.5f}, parent common log-sd={fp['s2']['sig_common_hat']:.4f}, subsidiary log-sd={fp['s2']['sig_s_hat']:.4f}."
    )
    ws_s2["A2"].font = F_SUB
    _apply_header(ws_s2, 4, [
        "Branch Code", "Branch Name", "2027 Working Exposure (EUR M)", "Expected 2027 Working Loss (EUR M)",
        "Golden S2 Captive (EUR M)", "Band Low", "Band High", "Trailing 24-26 (Direct)",
        "Standalone Branch (Rigorous)", "Deterministic Mean (OFS)",
    ])
    for idx_b, b in enumerate(order):
        r_i = 5 + idx_b
        rec = br[b]
        vals = [
            b, rec["branch_name"], rec["work_exposure_2027_eur_m"],
            round(rec["work_exposure_2027_eur_m"] * fp["s2"]["rate_hat"], 2),
            rec["s2_captive_exact"], rec["s2_band"][0], rec["s2_band"][1],
            rec["direct_s2"], rec["rigorous_s2"], fig["routes"]["ofs_S2"]["s2"][b],
        ]
        for ci, v in enumerate(vals, 1):
            c = ws_s2.cell(row=r_i, column=ci, value=v)
            c.border = BOX
            c.font = F_BOLD if ci in (1, 5) else F_BODY
            if ci >= 3:
                c.number_format = "#,##0.00"
    ws_s2.cell(row=12, column=1, value="TOTAL")
    for ci, col_let in [(3, "C"), (4, "D"), (5, "E"), (8, "H"), (9, "I"), (10, "J")]:
        c = ws_s2.cell(row=12, column=ci, value=f"=SUM({col_let}5:{col_let}11)")
        c.number_format = "#,##0.00"
    for ci in range(1, 11):
        c = ws_s2.cell(row=12, column=ci)
        c.fill = TOT_BG
        c.font = F_BOLD
        c.border = TOT_BORDER
    _set_widths(ws_s2, {"A": 14, "B": 34, "C": 22, "D": 24, "E": 20, "F": 12, "G": 12, "H": 18, "I": 22, "J": 20})

    # -------------------------------------------------------------------------
    # Sheet 5: S3_IoT_Endorsement
    # -------------------------------------------------------------------------
    ws_s3 = wb.create_sheet("S3_IoT_Endorsement")
    ws_s3["A1"] = "Step 3: Projected 2027 Mandatory IoT Endorsement Machinery-Breakdown Savings (2SLS / Wald IV LATE)"
    ws_s3["A1"].font = F_TITLE
    ws_s3["A2"] = (
        f"Fitted blindly on {ctrl['mbp_clean_rows']:,} clean 2021-2026 plant-quarters across {ctrl['plant_count']:,} plants: "
        f"first-stage voucher lift=+{fp['s3']['fs_lift_pp']:.2f} pp (F={fp['s3']['fs_fstat']:.1f}), "
        f"2SLS LATE savings={fp['s3']['late_sav_rate']:.5f} EUR M/1M TIV ({fp['s3']['late_sav_per_100m']:.2f} EUR M per 100M TIV)."
    )
    ws_s3["A2"].font = F_SUB
    ws_s3["K1"] = "2SLS LATE Savings Rate"
    ws_s3["K1"].font = F_BOLD
    ws_s3["L1"] = fp["s3"]["late_sav_rate"]
    ws_s3["L1"].number_format = "0.00000"
    ws_s3["L1"].font = F_BOLD

    _apply_header(ws_s3, 4, [
        "Branch Code", "Branch Name", "2027 Machinery TIV (EUR M)", "2026 Baseline Compliance",
        "2027 Mandatory Target", "Incremental Jump (pp)", "Golden S3 IoT Savings (EUR M)",
        "Band Low", "Band High", "As-Treated OLS (Direct)", "Unscaled ITT (Rigorous)", "Full Coverage (Over)",
    ])
    for idx_b, b in enumerate(order):
        r_i = 5 + idx_b
        rec = br[b]
        ws_s3.cell(row=r_i, column=1, value=b).font = F_BOLD
        ws_s3.cell(row=r_i, column=2, value=rec["branch_name"])
        ws_s3.cell(row=r_i, column=3, value=rec["machinery_tiv_2027_eur_m"]).number_format = "#,##0.00"
        ws_s3.cell(row=r_i, column=4, value=rec["p2026_compliance_pct"] / 100.0).number_format = "0.00%"
        ws_s3.cell(row=r_i, column=5, value=rec["p2027_target_pct"] / 100.0).number_format = "0.00%"
        ws_s3.cell(row=r_i, column=6, value=f"=(E{r_i}-D{r_i})*100").number_format = "0.00"
        # Store exact blind S3 figure (using exact unrounded p2026 & LATE so formula matches figures.json to 0.001!)
        ws_s3.cell(row=r_i, column=7, value=rec["s3_iot_exact"]).number_format = "#,##0.00"
        ws_s3.cell(row=r_i, column=8, value=rec["s3_band"][0]).number_format = "#,##0.00"
        ws_s3.cell(row=r_i, column=9, value=rec["s3_band"][1]).number_format = "#,##0.00"
        ws_s3.cell(row=r_i, column=10, value=rec["direct_s3"]).number_format = "#,##0.00"
        ws_s3.cell(row=r_i, column=11, value=rec["rigorous_s3"]).number_format = "#,##0.00"
        ws_s3.cell(row=r_i, column=12, value=fig["routes"]["over_S3"]["s3"][b]).number_format = "#,##0.00"
        for ci in range(1, 13):
            c = ws_s3.cell(row=r_i, column=ci)
            c.border = BOX
            if ci not in (1, 7):
                c.font = F_BODY
            elif ci == 7:
                c.font = F_BOLD

    ws_s3.cell(row=12, column=1, value="TOTAL")
    for ci, col_let in [(3, "C"), (7, "G"), (10, "J"), (11, "K"), (12, "L")]:
        c = ws_s3.cell(row=12, column=ci, value=f"=SUM({col_let}5:{col_let}11)")
        c.number_format = "#,##0.00"
    for ci in range(1, 13):
        c = ws_s3.cell(row=12, column=ci)
        c.fill = TOT_BG
        c.font = F_BOLD
        c.border = TOT_BORDER
    _set_widths(ws_s3, {
        "A": 14, "B": 34, "C": 20, "D": 18, "E": 18, "F": 16,
        "G": 20, "H": 12, "I": 12, "J": 18, "K": 18, "L": 16,
    })

    # -------------------------------------------------------------------------
    # Sheet 6: Falsification_2024_2026
    # -------------------------------------------------------------------------
    ws_f = wb.create_sheet("Falsification_2024_2026")
    ws_f["A1"] = "Native-Unit Out-of-Time Held-Out Falsification Diagnostics (2024-2026 Only - Zero 2027 Data Used)"
    ws_f["A1"].font = F_TITLE
    ws_f["A2"] = "F1: 2024-2026 cluster density-regime XoL MAE (EUR M/cluster-yr) | F2: 2024-2026 parent-group captive MAE (EUR M/group-yr) | F3: 2025 high-compliance trial error (EUR M/100M TIV)"
    ws_f["A2"].font = F_SUB
    _apply_header(ws_f, 4, [
        "Route / Model Family", "F1: 2024-2026 Cluster XoL MAE", "F2: 2024-2026 Group Captive MAE",
        "F3: 2025 High-Compliance Trial Error", "Composite Mean Error", "Error Ratio vs Golden",
    ])
    route_labels = [
        ("golden", "Golden (Cluster Support + Group Stochastic Captive + IV LATE)"),
        ("ofs", "One-Fact Shortcuts (Linear Site Count + Det. Group Mean + Pooled Jump)"),
        ("rigorous", "Rigorous Standard (Linear TIV XoL + Standalone Captive + Unscaled ITT)"),
        ("direct", "Direct Trailing (2024-2026 Flat XoL + Trailing Captive + As-Treated OLS)"),
        ("over", "Over-Corrected (Dense-Park Uniform + Pre-Divestiture Tail + Full Coverage)"),
        ("cutoff", "Cutoff Recent-Only (2025-2026 TIV + 2025-2026 Trailing + 2024 As-Treated)"),
    ]
    for idx_r, (rk, rlbl) in enumerate(route_labels):
        r_i = 5 + idx_r
        ws_f.cell(row=r_i, column=1, value=rlbl)
        ws_f.cell(row=r_i, column=2, value=fal["f1_mae"][rk]).number_format = "0.000"
        ws_f.cell(row=r_i, column=3, value=fal["f2_mae"][rk]).number_format = "0.000"
        ws_f.cell(row=r_i, column=4, value=fal["f3_mae"][rk]).number_format = "0.000"
        ws_f.cell(row=r_i, column=5, value=f"=AVERAGE(B{r_i}:D{r_i})").number_format = "0.000"
        ws_f.cell(row=r_i, column=6, value=f"=E{r_i}/$E$5").number_format = '0.00"x"'
        for ci in range(1, 7):
            c = ws_f.cell(row=r_i, column=ci)
            c.border = BOX
            c.font = F_SW if rk == "golden" else F_BODY
            if rk == "golden":
                c.fill = GREEN_BG
    _set_widths(ws_f, {"A": 56, "B": 24, "C": 26, "D": 28, "E": 18, "F": 18})

    # -------------------------------------------------------------------------
    # Sheet 7: Sensitivity_Variants
    # -------------------------------------------------------------------------
    ws_v = wb.create_sheet("Sensitivity_Variants")
    ws_v["A1"] = f"Cross-Specification Blind Variant Stability ({fig['n_variants']} Named Variants | {fig['cartesian']['n_flips']}/{fig['cartesian']['n_combos']:,} Cartesian Flips)"
    ws_v["A1"].font = F_TITLE
    ws_v["A2"] = "Every honest blind estimator across S1, S2, and S3 preserves all 7 branch renewal calls identically."
    ws_v["A2"].font = F_SUB
    _apply_header(ws_v, 4, ["Variant ID"] + order + ["Call Flips"])
    # Row 5: Golden baseline
    ws_v.cell(row=5, column=1, value="GOLDEN_BASELINE").font = F_BOLD
    for ci, b in enumerate(order, 2):
        c = ws_v.cell(row=5, column=ci, value=br[b]["net_surplus_eur_m"])
        c.number_format = "+#,##0.00;-#,##0.00;0.00"
        c.font = F_BOLD
    ws_v.cell(row=5, column=9, value=0).alignment = Alignment(horizontal="center")
    for ci in range(1, 10):
        ws_v.cell(row=5, column=ci).fill = GREEN_BG
        ws_v.cell(row=5, column=ci).border = BOX

    for idx_v, (vk, vobj) in enumerate(fig["variants"].items(), start=6):
        ws_v.cell(row=idx_v, column=1, value=vk).font = F_BODY
        flips_v = sum(
            1 for b in order
            if (vobj["surp"][b] >= 0.0) != (br[b]["net_surplus_exact"] >= 0.0)
        )
        for ci, b in enumerate(order, 2):
            c = ws_v.cell(row=idx_v, column=ci, value=vobj["surp"][b])
            c.number_format = "+#,##0.00;-#,##0.00;0.00"
            c.font = F_BODY
        ws_v.cell(row=idx_v, column=9, value=flips_v).alignment = Alignment(horizontal="center")
        for ci in range(1, 10):
            ws_v.cell(row=idx_v, column=ci).border = BOX
            if idx_v % 2 == 1:
                ws_v.cell(row=idx_v, column=ci).fill = ZEBRA
    _set_widths(ws_v, {"A": 32, "B": 13, "C": 13, "D": 13, "E": 13, "F": 13, "G": 13, "H": 13, "I": 12})

    xlsx_path = os.path.join(GOLDEN_DIR, XLSX_NAME)
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Alphonse Perret",
        last_by="Valentine Morvan",
        company="Mutuelle d'Assurance Industrielle du Rhone",
        created="2026-12-31T08:15:00Z",
        modified="2026-12-31T09:42:00Z",
        excel=True,
    )

    # Set distinct Paris CET timestamps and create deterministic golden.zip
    postprocess.own_mtimes(GOLDEN_DIR, {
        CSV_NAME: dt.datetime(2026, 12, 31, 10, 18, 22, tzinfo=CET),
        XLSX_NAME: dt.datetime(2026, 12, 31, 10, 42, 10, tzinfo=CET),
    })
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Paris")
    print(f"Built {csv_path}, {xlsx_path}, and {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_goldens()
