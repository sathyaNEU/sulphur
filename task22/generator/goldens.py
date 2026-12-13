#!/usr/bin/env python3
"""
task22/generator/goldens.py
===========================
Generates the two golden deliverables for task22 from generator/figures.json
(and target/ operating_plan_2028.csv):
  1. task22/golden/retn_2028_priority_grant_ranking.csv
  2. task22/golden/retn_2028_district_reliability_model.xlsx
     (styled live-formula workbook opening on Grant Decision, normalized via
      postprocess.normalize_ooxml with Excel shared strings and clean metadata)
and packages task22/golden.zip via postprocess.zip_folder.
"""
import csv
import datetime as dt
import json
import os
import shutil
import sys

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess  # noqa: E402

DISTRICTS = ["Aveiro", "Braga", "Coimbra", "Evora", "Leiria", "Setubal"]
YEARS_5 = ["2022", "2023", "2024", "2025", "2026"]
ORG = "Redes Eletricas do Tejo e Norte, S.A."

# Styling palette (executive utility planning theme, Calibri)
NAVY = "1B365D"
SLATE = "334E68"
SUB_BG = "E8EEF5"
ZEBRA = "F7FAFC"
WIN_BG = "E6F4EA"
WIN_FG = "137333"
BORDER_HEX = "CBD5E0"

FONT_TITLE = Font(name="Calibri", size=14, bold=True, color=NAVY)
FONT_SUB = Font(name="Calibri", size=10, italic=True, color="4A5568")
FONT_SEC = Font(name="Calibri", size=11, bold=True, color=NAVY)
FONT_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
FONT_BODY = Font(name="Calibri", size=10, color="1A202C")
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color="1A202C")
FONT_WIN = Font(name="Calibri", size=10, bold=True, color=WIN_FG)

FILL_HDR = PatternFill("solid", fgColor=NAVY)
FILL_SUB = PatternFill("solid", fgColor=SUB_BG)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA)
FILL_WIN = PatternFill("solid", fgColor=WIN_BG)

THIN = Side(style="thin", color=BORDER_HEX)
MED_NAVY = Side(style="medium", color=NAVY)
BORDER_CELL = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BORDER_TOTAL = Border(top=THIN, bottom=MED_NAVY, left=THIN, right=THIN)

ALIGN_L = Alignment(horizontal="left", vertical="center", wrap_text=True)
ALIGN_R = Alignment(horizontal="right", vertical="center")
ALIGN_C = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _style_header(ws, row, ncols):
    ws.row_dimensions[row].height = 24
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = FONT_HDR
        cell.fill = FILL_HDR
        cell.alignment = ALIGN_C
        cell.border = BORDER_CELL


def _style_row(ws, row, ncols, zebra=False, bold=False, winner=False, total=False):
    ws.row_dimensions[row].height = 20
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = FONT_WIN if winner else (FONT_BOLD if (bold or total) else FONT_BODY)
        if winner:
            cell.fill = FILL_WIN
        elif total:
            cell.fill = FILL_SUB
        elif zebra:
            cell.fill = FILL_ZEBRA
        cell.border = BORDER_TOTAL if total else BORDER_CELL


def _set_widths(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def _title_block(ws, title, subtitle):
    ws["A1"] = title
    ws["A1"].font = FONT_TITLE
    ws["A2"] = subtitle
    ws["A2"].font = FONT_SUB
    ws.row_dimensions[1].height = 24
    ws.row_dimensions[2].height = 18
    ws.views.sheetView[0].showGridLines = True


def build_goldens():
    fig_path = os.path.join(HERE, "figures.json")
    figs = json.load(open(fig_path, encoding="utf-8"))

    golden_dir = os.path.join(TASK_DIR, "golden")
    if os.path.exists(golden_dir):
        shutil.rmtree(golden_dir)
    os.makedirs(golden_dir, exist_ok=True)

    ranked = figs["ranked_districts"]
    winner = figs["grant_winner"]
    win_tot = figs["e_tot_by_district"][winner]
    run_tot = figs["e_tot_by_district"][figs["runner_up"]]

    # ------------------------------------------------------------------
    # 1. Golden CSV: retn_2028_priority_grant_ranking.csv
    # ------------------------------------------------------------------
    csv_path = os.path.join(golden_dir, "retn_2028_priority_grant_ranking.csv")
    csv_fields = [
        "rank",
        "district",
        "grant_award",
        "projected_eue_2028_mwh",
        "e1_tie_overload_mwh",
        "e2_subtrans_cascade_mwh",
        "e3_mv_gross_feeder_mwh",
        "e4_dist_residual_mwh",
        "lead_vs_runner_up_mwh",
        "recommended_action",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=csv_fields)
        wr.writeheader()
        for rk, d in enumerate(ranked, start=1):
            tot = figs["e_tot_by_district"][d]
            margin = (tot - run_tot) if rk == 1 else (tot - win_tot)
            wr.writerow({
                "rank": rk,
                "district": d,
                "grant_award": "AWARD" if rk == 1 else "DECLINE",
                "projected_eue_2028_mwh": f"{tot:.4f}",
                "e1_tie_overload_mwh": f"{figs['e1_by_district'][d]:.4f}",
                "e2_subtrans_cascade_mwh": f"{figs['e2_by_district'][d]:.4f}",
                "e3_mv_gross_feeder_mwh": f"{figs['e3_by_district'][d]:.4f}",
                "e4_dist_residual_mwh": f"{figs['e4_by_district'][d]:.4f}",
                "lead_vs_runner_up_mwh": f"{margin:.4f}",
                "recommended_action": (
                    f"Direct single 2028 Priority Grid Hardening Grant to {winner}"
                    if rk == 1 else
                    "Retain baseline 2028 regional capital plan; no priority grant allocation"
                ),
            })

    # ------------------------------------------------------------------
    # 2. Golden XLSX: retn_2028_district_reliability_model.xlsx
    #    Organic utility-planning tab names (zero Step1/2/3 or house template names)
    # ------------------------------------------------------------------
    wb = openpyxl.Workbook()

    # Tab 1: Grant Decision (active tab, index 0)
    ws_dec = wb.active
    ws_dec.title = "Grant Decision"
    _title_block(
        ws_dec,
        "RETN 2028 Priority Grid Hardening Grant Allocation Schedule",
        "Redes Eletricas do Tejo e Norte, S.A. | Directive RETN-GRP-2028-09 | Evaluated as of 14 May 2027 (closed archives through 31 Dec 2026)",
    )

    ws_dec["A4"] = "Recommended Allocation:"
    ws_dec["A4"].font = FONT_BOLD
    ws_dec["B4"] = (
        f"Award the single 2028 Priority Grid Hardening Grant to {winner} "
        f"(projected {win_tot:,.2f} MWh/yr; +{win_tot - run_tot:.2f} MWh/yr above runner-up {figs['runner_up']})."
    )
    ws_dec["B4"].font = FONT_WIN
    ws_dec.merge_cells("B4:J4")
    ws_dec.row_dimensions[4].height = 22

    hdrs_dec = [
        "Rank", "District", "Grant Award", "Projected 2028 EUE (MWh/yr)",
        "E1 Tie Overload (MWh/yr)", "E2 60 kV Cascade (MWh/yr)",
        "E3 15 kV MV Gross (MWh/yr)", "E4 Dist Residual (MWh/yr)",
        "Margin vs Grant Bar (MWh/yr)", "Recommended Action",
    ]
    for ci, h in enumerate(hdrs_dec, start=1):
        ws_dec.cell(row=6, column=ci, value=h)
    _style_header(ws_dec, 6, len(hdrs_dec))

    # Row map in component tabs (rows 6..11 hold Aveiro..Setubal in alphabetical order!)
    # Grant Decision displays districts in descending rank order, pulling via INDEX/MATCH!
    for i, d in enumerate(ranked):
        r = 7 + i
        ws_dec.cell(row=r, column=1, value=f'=RANK(D{r},$D$7:$D$12)')
        ws_dec.cell(row=r, column=2, value=d)
        ws_dec.cell(row=r, column=3, value=f'=IF(D{r}=MAX($D$7:$D$12),"AWARD","DECLINE")')
        ws_dec.cell(row=r, column=4, value=f'=SUM(E{r}:H{r})')
        ws_dec.cell(row=r, column=5, value=f"=INDEX('Tie Bay Overload'!$G$6:$G$11,MATCH(B{r},'Tie Bay Overload'!$A$6:$A$11,0))")
        ws_dec.cell(row=r, column=6, value=f"=INDEX('60kV Cascade Origin'!$G$6:$G$11,MATCH(B{r},'60kV Cascade Origin'!$A$6:$A$11,0))")
        ws_dec.cell(row=r, column=7, value=f"=INDEX('MV Feeder Gross Load'!$I$6:$I$11,MATCH(B{r},'MV Feeder Gross Load'!$A$6:$A$11,0))")
        ws_dec.cell(row=r, column=8, value=f"=INDEX('Distribution Rollout'!$H$6:$H$11,MATCH(B{r},'Distribution Rollout'!$A$6:$A$11,0))")
        if i == 0:
            ws_dec.cell(row=r, column=9, value=f'=D{r}-LARGE($D$7:$D$12,2)')
        else:
            ws_dec.cell(row=r, column=9, value=f'=D{r}-MAX($D$7:$D$12)')
        ws_dec.cell(
            row=r, column=10,
            value=f'=IF(C{r}="AWARD","Direct single 2028 Priority Grid Hardening Grant to "&B{r},"Retain baseline 2028 regional capital plan; no priority grant allocation")',
        )
        _style_row(ws_dec, r, len(hdrs_dec), zebra=(i % 2 == 1), winner=(i == 0))
        ws_dec.cell(row=r, column=1).alignment = ALIGN_C
        ws_dec.cell(row=r, column=2).alignment = ALIGN_L
        ws_dec.cell(row=r, column=3).alignment = ALIGN_C
        for c_num in range(4, 10):
            ws_dec.cell(row=r, column=c_num).alignment = ALIGN_R
            ws_dec.cell(row=r, column=c_num).number_format = "#,##0.00"
        ws_dec.cell(row=r, column=9).number_format = "+#,##0.00;-#,##0.00;0.00"
        ws_dec.cell(row=r, column=10).alignment = ALIGN_L

    # Regional total row (Row 13)
    ws_dec.cell(row=13, column=1, value="")
    ws_dec.cell(row=13, column=2, value="RETN Network Total")
    ws_dec.cell(row=13, column=3, value='=COUNTIF(C7:C12,"AWARD")&" Grant"')
    for ci, col_l in [(4, "D"), (5, "E"), (6, "F"), (7, "G"), (8, "H")]:
        ws_dec.cell(row=13, column=ci, value=f"=SUM({col_l}7:{col_l}12)")
        ws_dec.cell(row=13, column=ci).number_format = "#,##0.00"
        ws_dec.cell(row=13, column=ci).alignment = ALIGN_R
    ws_dec.cell(row=13, column=9, value="=I7")
    ws_dec.cell(row=13, column=9).number_format = "+#,##0.00;-#,##0.00;0.00"
    ws_dec.cell(row=13, column=9).alignment = ALIGN_R
    ws_dec.cell(row=13, column=10, value="Winner lead above runner-up")
    _style_row(ws_dec, 13, len(hdrs_dec), total=True)
    ws_dec.cell(row=13, column=3).alignment = ALIGN_C

    # Executive Sensitivity Summary block (Rows 15..20)
    ws_dec["A15"] = "Robustness and Decision Margin Summary"
    ws_dec["A15"].font = FONT_SEC
    sum_rows = [
        ("Grant Winner", '=INDEX(B7:B12,MATCH(MAX(D7:D12),D7:D12,0))', "Single district with highest projected 2028 E_tot"),
        ("Winner Lead Over Runner-Up (MWh/yr)", "=I7", "Unrounded difference vs rank 2 district"),
        ("Full Defensible Estimator Grid (2,401 combinations)", f"{figs['cartesian']['flips']} flips", f"Minimum Coimbra lead {figs['cartesian']['min_coimbra_lead_mwh']:.2f} MWh/yr"),
        ("Adjustment Sensitivity (+/-20% across 4 streams)", "0 flips across 8 tests", f"Minimum perturbed lead {min(p['coimbra_lead_mwh'] for p in figs['forcing_perturbations']):.2f} MWh/yr"),
        ("Closed-Archive Validation Composite Error", figs["falsification"]["composite"]["golden"], f"vs {figs['falsification']['composite']['rigorous']:.4f} standard and {figs['falsification']['composite']['raw']:.4f} raw"),
    ]
    for idx_s, (lbl, val, note) in enumerate(sum_rows, start=16):
        ws_dec.cell(row=idx_s, column=1, value=lbl)
        ws_dec.merge_cells(start_row=idx_s, start_column=1, end_row=idx_s, end_column=3)
        ws_dec.cell(row=idx_s, column=4, value=val)
        ws_dec.cell(row=idx_s, column=5, value=note)
        ws_dec.merge_cells(start_row=idx_s, start_column=5, end_row=idx_s, end_column=10)
        _style_row(ws_dec, idx_s, 10, zebra=(idx_s % 2 == 1))
        ws_dec.cell(row=idx_s, column=1).font = FONT_BOLD
        ws_dec.cell(row=idx_s, column=4).alignment = ALIGN_R
        if isinstance(val, float):
            ws_dec.cell(row=idx_s, column=4).number_format = "0.0000"
        elif isinstance(val, str) and val.startswith("=I"):
            ws_dec.cell(row=idx_s, column=4).number_format = "+#,##0.00;-#,##0.00;0.00"
    _set_widths(ws_dec, [8, 13, 13, 22, 19, 19, 19, 19, 22, 42])

    # ------------------------------------------------------------------
    # Tab 2: Tie Bay Overload (E1)
    # ------------------------------------------------------------------
    ws_e1 = wb.create_sheet("Tie Bay Overload")
    _title_block(
        ws_e1,
        "E1: 60/15 kV Tie-Transformer Emergency Transfer Overload Exposure (2028)",
        "Substation fixed-effects deconvolution of occupant energized fractions (phi_p) applied to 1,728 bay-months in 2028",
    )
    h_e1 = [
        "District", "Mean Bay Rating (MW)", "2028 Booked Mean (MW)", "2028 Booked Util (%)",
        "2028 Live Mean (MW)", "Effective Live Share (%)", "Projected 2028 E1 (MWh/yr)",
        "Band Low (MWh/yr)", "Band High (MWh/yr)", "Booked-Basis Shortcut E1 (MWh/yr)",
    ]
    for ci, h in enumerate(h_e1, start=1):
        ws_e1.cell(row=5, column=ci, value=h)
    _style_header(ws_e1, 5, len(h_e1))

    e1_diag = figs["diagnostics"]["e1_district_util"]
    for i, d in enumerate(DISTRICTS):
        r = 6 + i
        du = e1_diag[d]
        ws_e1.cell(row=r, column=1, value=d)
        ws_e1.cell(row=r, column=2, value=round(du["mean_rating_mw"], 3))
        ws_e1.cell(row=r, column=3, value=round(du["mean_2028_booked_mw"], 3))
        ws_e1.cell(row=r, column=4, value=f"=C{r}/B{r}")
        ws_e1.cell(row=r, column=5, value=round(du["mean_2028_live_mw"], 3))
        ws_e1.cell(row=r, column=6, value=f"=E{r}/C{r}")
        ws_e1.cell(row=r, column=7, value=figs["e1_by_district"][d])
        ws_e1.cell(row=r, column=8, value=figs["e1_bands"][d][0])
        ws_e1.cell(row=r, column=9, value=figs["e1_bands"][d][1])
        ws_e1.cell(row=r, column=10, value=figs["wrong_routes"]["raw"]["e1"][d])
        _style_row(ws_e1, r, len(h_e1), zebra=(i % 2 == 1))
        for c in (2, 3, 5, 7, 8, 9, 10):
            ws_e1.cell(row=r, column=c).number_format = "#,##0.00"
            ws_e1.cell(row=r, column=c).alignment = ALIGN_R
        for c in (4, 6):
            ws_e1.cell(row=r, column=c).number_format = "0.0%"
            ws_e1.cell(row=r, column=c).alignment = ALIGN_R

    ws_e1.cell(row=12, column=1, value="Network Total / Avg")
    ws_e1.cell(row=12, column=2, value="=AVERAGE(B6:B11)")
    ws_e1.cell(row=12, column=3, value="=AVERAGE(C6:C11)")
    ws_e1.cell(row=12, column=4, value="=C12/B12")
    ws_e1.cell(row=12, column=5, value="=AVERAGE(E6:E11)")
    ws_e1.cell(row=12, column=6, value="=E12/C12")
    ws_e1.cell(row=12, column=7, value="=SUM(G6:G11)")
    ws_e1.cell(row=12, column=8, value="=SUM(H6:H11)")
    ws_e1.cell(row=12, column=9, value="=SUM(I6:I11)")
    ws_e1.cell(row=12, column=10, value="=SUM(J6:J11)")
    _style_row(ws_e1, 12, len(h_e1), total=True)
    for c in (2, 3, 5, 7, 8, 9, 10):
        ws_e1.cell(row=12, column=c).number_format = "#,##0.00"
        ws_e1.cell(row=12, column=c).alignment = ALIGN_R
    for c in (4, 6):
        ws_e1.cell(row=12, column=c).number_format = "0.0%"
        ws_e1.cell(row=12, column=c).alignment = ALIGN_R

    # Estimated occupant energized fractions phi_p (Rows 15..22)
    ws_e1["A14"] = "Estimated Occupant Portfolio Live Energized Fractions (FE-OLS phi_p, 10 Portfolios per District)"
    ws_e1["A14"].font = FONT_SEC
    ws_e1.cell(row=15, column=1, value="District")
    for p_i in range(1, 11):
        ws_e1.cell(row=15, column=1 + p_i, value=f"PRT_{p_i:02d}")
    _style_header(ws_e1, 15, 11)
    for i, d in enumerate(DISTRICTS):
        r = 16 + i
        ws_e1.cell(row=r, column=1, value=d)
        for p_i, pv in enumerate(figs["diagnostics"]["e1_phi_ols"][d], start=2):
            ws_e1.cell(row=r, column=p_i, value=pv)
            ws_e1.cell(row=r, column=p_i).number_format = "0.0%"
            ws_e1.cell(row=r, column=p_i).alignment = ALIGN_R
        _style_row(ws_e1, r, 11, zebra=(i % 2 == 1))
    _set_widths(ws_e1, [16, 16, 17, 15, 17, 16, 20, 16, 16, 22, 11])

    # ------------------------------------------------------------------
    # Tab 3: 60kV Cascade Origin (E2)
    # ------------------------------------------------------------------
    ws_e2 = wb.create_sheet("60kV Cascade Origin")
    _title_block(
        ws_e2,
        "E2: 60 kV Sub-Transmission Originated Cascade Disturbance Exposure (2028)",
        "Common-mode voltage drift stripped (median) and full-series robust MAD standardized across 157,824 active hourly telemetry readings (2024-2026)",
    )
    h_e2 = [
        "District", "Quiet Voltage Sigma (%)", "3-Yr Recorded MWh (Raw)", "3-Yr Originated MWh",
        "Annual Avg Originated (MWh/yr)", "2028 60 kV Scale", "Projected 2028 E2 (MWh/yr)",
        "Band Low (MWh/yr)", "Band High (MWh/yr)", "Recorded-Victim Shortcut E2 (MWh/yr)",
    ]
    for ci, h in enumerate(h_e2, start=1):
        ws_e2.cell(row=5, column=ci, value=h)
    _style_header(ws_e2, 5, len(h_e2))

    for i, d in enumerate(DISTRICTS):
        r = 6 + i
        sc = figs["operating_plan"][d]["scale_60kv"]
        e2_g = figs["e2_by_district"][d]
        e2_raw = figs["wrong_routes"]["raw"]["e2"][d]
        ws_e2.cell(row=r, column=1, value=d)
        ws_e2.cell(row=r, column=2, value=figs["diagnostics"]["e2_quiet_sigma_pct"][d] / 100.0)
        ws_e2.cell(row=r, column=3, value=round((e2_raw / sc) * 3.0, 4))
        ws_e2.cell(row=r, column=4, value=round((e2_g / sc) * 3.0, 4))
        ws_e2.cell(row=r, column=5, value=f"=D{r}/3")
        ws_e2.cell(row=r, column=6, value=sc)
        ws_e2.cell(row=r, column=7, value=f"=E{r}*F{r}")
        ws_e2.cell(row=r, column=8, value=figs["e2_bands"][d][0])
        ws_e2.cell(row=r, column=9, value=figs["e2_bands"][d][1])
        ws_e2.cell(row=r, column=10, value=f"=(C{r}/3)*F{r}")
        _style_row(ws_e2, r, len(h_e2), zebra=(i % 2 == 1))
        ws_e2.cell(row=r, column=2).number_format = "0.00%"
        ws_e2.cell(row=r, column=2).alignment = ALIGN_R
        ws_e2.cell(row=r, column=6).number_format = "0.00"
        ws_e2.cell(row=r, column=6).alignment = ALIGN_R
        for c in (3, 4, 5, 7, 8, 9, 10):
            ws_e2.cell(row=r, column=c).number_format = "#,##0.00"
            ws_e2.cell(row=r, column=c).alignment = ALIGN_R

    ws_e2.cell(row=12, column=1, value="Network Total")
    ws_e2.cell(row=12, column=2, value="=AVERAGE(B6:B11)")
    ws_e2.cell(row=12, column=2).number_format = "0.00%"
    ws_e2.cell(row=12, column=2).alignment = ALIGN_R
    for ci, col_l in [(3, "C"), (4, "D"), (5, "E"), (7, "G"), (8, "H"), (9, "I"), (10, "J")]:
        ws_e2.cell(row=12, column=ci, value=f"=SUM({col_l}6:{col_l}11)")
        ws_e2.cell(row=12, column=ci).number_format = "#,##0.00"
        ws_e2.cell(row=12, column=ci).alignment = ALIGN_R
    ws_e2.cell(row=12, column=6, value="")
    _style_row(ws_e2, 12, len(h_e2), total=True)

    ws_e2["A14"] = "Directed Corridor Precursor Re-Attributions (Lag 2 to 4 Hours, z < -3.6)"
    ws_e2["A14"].font = FONT_SEC
    ws_e2.cell(row=15, column=1, value="Corridor (Origin -> Recorded Victim)")
    ws_e2.cell(row=15, column=2, value="Attributed Cascades (2024-2026)")
    _style_header(ws_e2, 15, 2)
    row_c = 16
    for idx_c, (edge_k, cnt) in enumerate(figs["diagnostics"]["e2_cascade_attr_counts"].items()):
        ws_e2.cell(row=row_c, column=1, value=edge_k)
        ws_e2.cell(row=row_c, column=2, value=cnt)
        _style_row(ws_e2, row_c, 2, zebra=(idx_c % 2 == 1))
        ws_e2.cell(row=row_c, column=2).alignment = ALIGN_R
        ws_e2.cell(row=row_c, column=2).number_format = "#,##0"
        row_c += 1
    ws_e2.cell(row=row_c, column=1, value="Total Re-Attributed Cascade Events")
    ws_e2.cell(row=row_c, column=2, value=f"=SUM(B16:B{row_c - 1})")
    _style_row(ws_e2, row_c, 2, total=True)
    ws_e2.cell(row=row_c, column=2).alignment = ALIGN_R
    ws_e2.cell(row=row_c, column=2).number_format = "#,##0"
    _set_widths(ws_e2, [34, 22, 19, 19, 22, 14, 20, 16, 16, 24])

    # ------------------------------------------------------------------
    # Tab 4: MV Feeder Gross Load (E3)
    # ------------------------------------------------------------------
    ws_e3 = wb.create_sheet("MV Feeder Gross Load")
    _title_block(
        ws_e3,
        "E3: 15 kV Medium-Voltage Feeder Gross Interrupted Demand Exposure (2028)",
        "Joint nighttime CLPU inrush estimation (GHI=0) and daytime zero-export + export BTM deconvolution across 18,000 feeder outages (2022-2026)",
    )
    h_e3 = [
        "District", "Mean CLPU Factor", "2022 BTM Slope (MW/kW/m2)", "2026 BTM Slope (MW/kW/m2)",
        "5-Yr SCADA Net Annual (MWh/yr)", "5-Yr BTM Uplift Annual (MWh/yr)",
        "5-Yr Gross Annual (MWh/yr)", "2028 MV Scale", "Projected 2028 E3 (MWh/yr)",
        "Band Low (MWh/yr)", "Band High (MWh/yr)",
    ]
    for ci, h in enumerate(h_e3, start=1):
        ws_e3.cell(row=5, column=ci, value=h)
    _style_header(ws_e3, 5, len(h_e3))

    th_map = figs["diagnostics"]["e3_theta_by_district_year"]
    for i, d in enumerate(DISTRICTS):
        r = 6 + i
        sc = figs["operating_plan"][d]["scale_mv"]
        e3_g = figs["e3_by_district"][d]
        e3_raw = figs["wrong_routes"]["raw"]["e3"][d]
        net_ann = e3_raw / sc
        gross_ann = e3_g / sc
        ws_e3.cell(row=r, column=1, value=d)
        ws_e3.cell(row=r, column=2, value=figs["diagnostics"]["e3_mean_clpu_multiplier"][d])
        ws_e3.cell(row=r, column=3, value=th_map[d]["2022"])
        ws_e3.cell(row=r, column=4, value=th_map[d]["2026"])
        ws_e3.cell(row=r, column=5, value=round(net_ann, 4))
        ws_e3.cell(row=r, column=6, value=round(gross_ann - net_ann, 4))
        ws_e3.cell(row=r, column=7, value=f"=E{r}+F{r}")
        ws_e3.cell(row=r, column=8, value=sc)
        ws_e3.cell(row=r, column=9, value=f"=G{r}*H{r}")
        ws_e3.cell(row=r, column=10, value=figs["e3_bands"][d][0])
        ws_e3.cell(row=r, column=11, value=figs["e3_bands"][d][1])
        _style_row(ws_e3, r, len(h_e3), zebra=(i % 2 == 1))
        ws_e3.cell(row=r, column=2).number_format = "0.000"
        ws_e3.cell(row=r, column=3).number_format = "0.000"
        ws_e3.cell(row=r, column=4).number_format = "0.000"
        ws_e3.cell(row=r, column=8).number_format = "0.00"
        for c in (5, 6, 7, 9, 10, 11):
            ws_e3.cell(row=r, column=c).number_format = "#,##0.00"
        for c in range(2, 12):
            ws_e3.cell(row=r, column=c).alignment = ALIGN_R

    ws_e3.cell(row=12, column=1, value="Network Total / Avg")
    ws_e3.cell(row=12, column=2, value="=AVERAGE(B6:B11)")
    ws_e3.cell(row=12, column=3, value="=AVERAGE(C6:C11)")
    ws_e3.cell(row=12, column=4, value="=AVERAGE(D6:D11)")
    for ci, col_l in [(5, "E"), (6, "F"), (7, "G"), (9, "I"), (10, "J"), (11, "K")]:
        ws_e3.cell(row=12, column=ci, value=f"=SUM({col_l}6:{col_l}11)")
        ws_e3.cell(row=12, column=ci).number_format = "#,##0.00"
    ws_e3.cell(row=12, column=8, value="")
    for c in (2, 3, 4):
        ws_e3.cell(row=12, column=c).number_format = "0.000"
    _style_row(ws_e3, 12, len(h_e3), total=True)
    for c in range(2, 12):
        ws_e3.cell(row=12, column=c).alignment = ALIGN_R

    # Fitted CLPU parameters & year trajectory (Rows 14..21)
    f3 = figs["falsification"]["F3"]
    ws_e3["A14"] = f"Nighttime CLPU NLS Parameters (N={figs['diagnostics']['e3_night_outages_count']:,}): c0={f3['clpu_c0']:.4f}, tau={f3['clpu_tau']:.4f} hr, ct={f3['clpu_ct']:.4f}/degC (2026 OOT RMSE {f3['oot_night_clpu_rmse']:.4f})"
    ws_e3["A14"].font = FONT_SEC
    ws_e3.cell(row=15, column=1, value="District")
    for ci, yr in enumerate(YEARS_5, start=2):
        ws_e3.cell(row=15, column=ci, value=f"BTM Slope {yr}")
    _style_header(ws_e3, 15, 6)
    for i, d in enumerate(DISTRICTS):
        r = 16 + i
        ws_e3.cell(row=r, column=1, value=d)
        for ci, yr in enumerate(YEARS_5, start=2):
            ws_e3.cell(row=r, column=ci, value=th_map[d][yr])
            ws_e3.cell(row=r, column=ci).number_format = "0.0000"
            ws_e3.cell(row=r, column=ci).alignment = ALIGN_R
        _style_row(ws_e3, r, 6, zebra=(i % 2 == 1))
    _set_widths(ws_e3, [15, 16, 18, 18, 20, 20, 19, 13, 20, 16, 16])

    # ------------------------------------------------------------------
    # Tab 5: Distribution Rollout (E4)
    # ------------------------------------------------------------------
    ws_e4 = wb.create_sheet("Distribution Rollout")
    f4 = figs["falsification"]["F4"]
    _title_block(
        ws_e4,
        "E4: 15 kV Post-Automation Distribution Residual Exposure (2028)",
        f"Segment-level bounded-headroom hinge fit on 1,920 pilot segments (h_floor={f4['h_floor_hat']:.3f} hr, alpha={f4['alpha_hat']:.3f}) scored over 7,680 rollout segments",
    )
    h_e4 = [
        "District", "Pilot Circuits", "Rollout Circuits", "2028 Dist Scale",
        "Circuit DiD Shortcut E4 (MWh/yr)", "Circuit Floor Shortcut E4 (MWh/yr)",
        "Segment Baseline Pre-Scale (MWh/yr)", "Projected 2028 E4 (MWh/yr)",
        "Band Low (MWh/yr)", "Band High (MWh/yr)",
    ]
    for ci, h in enumerate(h_e4, start=1):
        ws_e4.cell(row=5, column=ci, value=h)
    _style_header(ws_e4, 5, len(h_e4))

    for i, d in enumerate(DISTRICTS):
        r = 6 + i
        sc = figs["operating_plan"][d]["scale_dist"]
        e4_g = figs["e4_by_district"][d]
        ws_e4.cell(row=r, column=1, value=d)
        ws_e4.cell(row=r, column=2, value=40)
        ws_e4.cell(row=r, column=3, value=160)
        ws_e4.cell(row=r, column=4, value=sc)
        ws_e4.cell(row=r, column=5, value=figs["wrong_routes"]["raw"]["e4"][d])
        ws_e4.cell(row=r, column=6, value=figs["wrong_routes"]["rigorous"]["e4"][d])
        ws_e4.cell(row=r, column=7, value=round(e4_g / sc, 4))
        ws_e4.cell(row=r, column=8, value=f"=G{r}*D{r}")
        ws_e4.cell(row=r, column=9, value=figs["e4_bands"][d][0])
        ws_e4.cell(row=r, column=10, value=figs["e4_bands"][d][1])
        _style_row(ws_e4, r, len(h_e4), zebra=(i % 2 == 1))
        ws_e4.cell(row=r, column=2).alignment = ALIGN_C
        ws_e4.cell(row=r, column=3).alignment = ALIGN_C
        ws_e4.cell(row=r, column=4).number_format = "0.00"
        ws_e4.cell(row=r, column=4).alignment = ALIGN_R
        for c in (5, 6, 7, 8, 9, 10):
            ws_e4.cell(row=r, column=c).number_format = "#,##0.00"
            ws_e4.cell(row=r, column=c).alignment = ALIGN_R

    ws_e4.cell(row=12, column=1, value="Network Total")
    ws_e4.cell(row=12, column=2, value="=SUM(B6:B11)")
    ws_e4.cell(row=12, column=3, value="=SUM(C6:C11)")
    ws_e4.cell(row=12, column=4, value="")
    for ci, col_l in [(5, "E"), (6, "F"), (7, "G"), (8, "H"), (9, "I"), (10, "J")]:
        ws_e4.cell(row=12, column=ci, value=f"=SUM({col_l}6:{col_l}11)")
        ws_e4.cell(row=12, column=ci).number_format = "#,##0.00"
        ws_e4.cell(row=12, column=ci).alignment = ALIGN_R
    _style_row(ws_e4, 12, len(h_e4), total=True)
    ws_e4.cell(row=12, column=2).alignment = ALIGN_C
    ws_e4.cell(row=12, column=3).alignment = ALIGN_C

    ws_e4["A14"] = "Segment vs Circuit Diagnostic Parameters (PILOT_2024 and ROLLOUT_2028)"
    ws_e4["A14"].font = FONT_SEC
    diag_e4 = [
        ("Segment Hinge Floor h_floor (hr/yr)", f4["h_floor_hat"]),
        ("Segment Headroom Cut Share alpha", f4["alpha_hat"]),
        ("Segment Hinge Pilot Fit R-Squared", f4["seg_hinge_r2"]),
        ("Segment Hinge Pilot RMSE (hr/yr)", f4["seg_hinge_rmse"]),
        ("Segment Flat-Percentage Pilot RMSE (hr/yr)", f4["seg_flat_rmse"]),
        ("Coimbra Mean Circuit Pre-Rollout Hours (hr/yr)", f4["coimbra_circ_hr"]),
        ("Setubal Mean Circuit Pre-Rollout Hours (hr/yr)", f4["setubal_circ_hr"]),
    ]
    for idx_d, (k_lbl, v_num) in enumerate(diag_e4, start=15):
        ws_e4.cell(row=idx_d, column=1, value=k_lbl)
        ws_e4.merge_cells(start_row=idx_d, start_column=1, end_row=idx_d, end_column=4)
        ws_e4.cell(row=idx_d, column=5, value=v_num)
        ws_e4.cell(row=idx_d, column=5).number_format = "0.0000"
        ws_e4.cell(row=idx_d, column=5).alignment = ALIGN_R
        _style_row(ws_e4, idx_d, 5, zebra=(idx_d % 2 == 1))
    _set_widths(ws_e4, [15, 14, 15, 14, 22, 22, 24, 20, 16, 16])

    # ------------------------------------------------------------------
    # Tab 6: Archive Validation (Cross-grain closed-archive checks F1-F4)
    # ------------------------------------------------------------------
    ws_val = wb.create_sheet("Archive Validation")
    _title_block(
        ws_val,
        "Closed-Archive Cross-Grain Validation Diagnostics (2022-2026)",
        "Out-of-time and cross-table quantitative checks distinguishing empirical specifications across all four streams",
    )
    h_val = ["Diagnostic", "Observed Archive", "Selected Model", "Standard Pipeline", "Raw Archive", "One-Fact Shortcut", "Selected Abs Error"]
    for ci, h in enumerate(h_val, start=1):
        ws_val.cell(row=5, column=ci, value=h)
    _style_header(ws_val, 5, len(h_val))

    f_rows = [
        ("Tie-Bay 2026 Live-Load Quartile EUE Gap at 72-95% Booked (MWh/event)", figs["falsification"]["F1"]),
        ("Braga Recorded Outage Lag-3 Coimbra Standardized Voltage Asymmetry", figs["falsification"]["F2"]),
        ("2026 Coimbra Minus Evora CLPU-Adjusted Daytime BTM Slope (kW/(kW/m2))", figs["falsification"]["F3"]),
        ("PILOT_2024 >8 hr vs 2-4 hr Segment Outage Reduction Gap (pp)", figs["falsification"]["F4"]),
    ]
    for i, (lbl, fd) in enumerate(f_rows):
        r = 6 + i
        ws_val.cell(row=r, column=1, value=lbl)
        ws_val.cell(row=r, column=2, value=fd["obs"])
        ws_val.cell(row=r, column=3, value=fd["golden"])
        ws_val.cell(row=r, column=4, value=fd["rigorous"])
        ws_val.cell(row=r, column=5, value=fd["raw"])
        ws_val.cell(row=r, column=6, value=fd["one_fact"])
        ws_val.cell(row=r, column=7, value=f"=ABS(C{r}-B{r})")
        _style_row(ws_val, r, len(h_val), zebra=(i % 2 == 1))
        for c in range(2, 8):
            ws_val.cell(row=r, column=c).number_format = "0.000"
            ws_val.cell(row=r, column=c).alignment = ALIGN_R

    # Composite normalized error row
    ws_val.cell(row=10, column=1, value="Composite Normalized Cross-Archive Error (lower is better)")
    ws_val.cell(row=10, column=2, value=0.0)
    ws_val.cell(row=10, column=3, value=figs["falsification"]["composite"]["golden"])
    ws_val.cell(row=10, column=4, value=figs["falsification"]["composite"]["rigorous"])
    ws_val.cell(row=10, column=5, value=figs["falsification"]["composite"]["raw"])
    ws_val.cell(row=10, column=6, value=figs["falsification"]["composite"]["one_fact"])
    ws_val.cell(row=10, column=7, value="=C10")
    _style_row(ws_val, 10, len(h_val), total=True)
    for c in range(2, 8):
        ws_val.cell(row=10, column=c).number_format = "0.0000"
        ws_val.cell(row=10, column=c).alignment = ALIGN_R
    _set_widths(ws_val, [56, 17, 17, 17, 15, 17, 17])

    # ------------------------------------------------------------------
    # Tab 7: Route Comparisons (Defensible specs + alternative routes)
    # ------------------------------------------------------------------
    ws_rt = wb.create_sheet("Route Comparisons")
    _title_block(
        ws_rt,
        "Alternative Methodological Specifications and Decision Sensitivity",
        "Comparison across defensible estimation variants and unadjusted/partial pipelines (projected 2028 E_tot, MWh/yr)",
    )
    h_rt = ["Specification / Pipeline", "Grant Winner"] + DISTRICTS + ["Coimbra Margin (MWh/yr)"]
    for ci, h in enumerate(h_rt, start=1):
        ws_rt.cell(row=5, column=ci, value=h)
    _style_header(ws_rt, 5, len(h_rt))

    routes_tbl = [
        ("Selected Model (FE-OLS / Median-MAD / NLS-OLS / Segment Hinge)", figs["e_tot_by_district"]),
        ("S1 Alternative: FE-Ridge (lambda=15)", {d: figs["e1_variants"]["FE-Ridge (lambda=15)"][d] + figs["e2_by_district"][d] + figs["e3_by_district"][d] + figs["e4_by_district"][d] for d in DISTRICTS}),
        ("S2 Alternative: Mean Strip + Quiet-SD", {d: figs["e1_by_district"][d] + figs["e2_variants"]["Mean strip + quiet-SD + lag [2,4] z<-3.5"][d] + figs["e3_by_district"][d] + figs["e4_by_district"][d] for d in DISTRICTS}),
        ("S3 Alternative: Log-Poly CLPU + Direct Deconv", {d: figs["e1_by_district"][d] + figs["e2_by_district"][d] + figs["e3_variants"]["Log-poly CLPU + direct row rec/CLPU deconvolution"][d] + figs["e4_by_district"][d] for d in DISTRICTS}),
        ("S4 Alternative: Piecewise-Linear Reg Spline", {d: figs["e1_by_district"][d] + figs["e2_by_district"][d] + figs["e3_by_district"][d] + figs["e4_variants"]["Piecewise-linear regression spline (knots 3.8/4.4/7.0)"][d] for d in DISTRICTS}),
        ("Standard Pipeline (Booked Reg / Alarm Cluster / Export DG / Circuit Floor)", figs["wrong_routes"]["rigorous"]["tot"]),
        ("Unadjusted Raw Archive Pipeline", figs["wrong_routes"]["raw"]["tot"]),
        ("Single-Stream Omission: E1 Standard Only", figs["wrong_routes"]["drop_s1"]["tot"]),
        ("Single-Stream Omission: E2 Standard Only", figs["wrong_routes"]["drop_s2"]["tot"]),
        ("Single-Stream Omission: E3 Standard Only", figs["wrong_routes"]["drop_s3"]["tot"]),
        ("Single-Stream Omission: E4 Standard Only", figs["wrong_routes"]["drop_s4"]["tot"]),
    ]
    for i, (rname, rmap) in enumerate(routes_tbl):
        r = 6 + i
        ws_rt.cell(row=r, column=1, value=rname)
        ws_rt.cell(row=r, column=2, value=f"=INDEX($C$5:$H$5,1,MATCH(MAX(C{r}:H{r}),C{r}:H{r},0))")
        for ci, d in enumerate(DISTRICTS, start=3):
            ws_rt.cell(row=r, column=ci, value=round(rmap[d], 4))
            ws_rt.cell(row=r, column=ci).number_format = "#,##0.00"
            ws_rt.cell(row=r, column=ci).alignment = ALIGN_R
        # Coimbra is column E! Margin = E{r} - MAX(non-Coimbra)
        ws_rt.cell(row=r, column=9, value=f"=E{r}-MAX(C{r}:D{r},F{r}:H{r})")
        ws_rt.cell(row=r, column=9).number_format = "+#,##0.00;-#,##0.00;0.00"
        ws_rt.cell(row=r, column=9).alignment = ALIGN_R
        _style_row(ws_rt, r, len(h_rt), zebra=(i % 2 == 1), winner=(i == 0))
        ws_rt.cell(row=r, column=2).alignment = ALIGN_C
    _set_widths(ws_rt, [54, 13, 12, 12, 12, 12, 12, 12, 22])

    # ------------------------------------------------------------------
    # Tab 8: Notes & Hygiene (Archive conformance counts & non-outage exclusions)
    # ------------------------------------------------------------------
    ws_hy = wb.create_sheet("Notes & Hygiene")
    _title_block(
        ws_hy,
        "Archive Conformance Log and Governance Notes",
        "Record-ID deduplication, ACTIVE-only filtering, Portuguese/ISO date harmonization, and kW-to-MW conversion audit",
    )
    h_hy = ["Archive Extract", "Raw Rows", "Exact Duplicates Dropped", "Diagnostic Rows Dropped", "Active Rows Used", "Role in Evaluation"]
    for ci, h in enumerate(h_hy, start=1):
        ws_hy.cell(row=5, column=ci, value=h)
    _style_header(ws_hy, 5, len(h_hy))

    role_map = {
        "operating_plan_2028.csv": "2028 district exposure factors and network metadata",
        "bay_thermal_register.csv": "E1 bay thermal ratings and 2028 N-1 event rates",
        "bay_occupant_bookings_2022_2026.csv": "E1 historical multi-occupant bay bookings (DD/MM/YYYY + ISO)",
        "substation_busbar_metering_2022_2026.csv": f"E1 substation busbar telemetry ({figs['conformance_detail']['substation_busbar_metering_2022_2026.csv']['kw_converted']} kW rows converted to MW)",
        "tie_contingency_events_2022_2026.csv": "E1 historical N-1 surge, duration, and unserved MWh archive",
        "planned_bay_bookings_2028.csv": "E1 2028 monthly bay-occupant booking schedule (1,728 bay-months)",
        "subtransmission_corridors.csv": "E2 directed 60 kV interconnected corridor topology",
        "subtransmission_outage_log_2024_2026.csv": "E2 60 kV customer outages and non-interrupting backup alarms",
        "grid_bus_voltage_hourly_2024_2026.csv": "E2 hourly 60 kV bus voltage deviation telemetry (2024-2026)",
        "mv_feeder_outage_reclose_2022_2026.csv": "E3 15 kV MV feeder outages, irradiance, pre-trip net and 2-min reclose MW",
        "grid_export_dg_registry_2022_2026.csv": "E3 official export-permitted DG registry (benchmark only; omits zero-export BTM)",
        "circuit_automation_panel_2022_2026.csv": "E4 circuit-level 2022-2026 automation cohort panel",
        "segment_outage_panel_2022_2026.csv": "E4 segment-level 2022-2026 outage hours and load panel",
        "substation_vegetation_contracts_2026.csv": "Excluded: non-outage vegetation trimming contract log",
        "regional_fleet_fuel_log_2026.csv": "Excluded: non-outage service-fleet diesel log",
    }
    conf = figs["conformance_detail"]
    for i, fname in enumerate(role_map.keys()):
        r = 6 + i
        c = conf[fname]
        is_excl = fname in ("substation_vegetation_contracts_2026.csv", "regional_fleet_fuel_log_2026.csv")
        ws_hy.cell(row=r, column=1, value=fname)
        ws_hy.cell(row=r, column=2, value=c["raw"])
        ws_hy.cell(row=r, column=3, value=c["dups"])
        ws_hy.cell(row=r, column=4, value=c["diag"])
        ws_hy.cell(row=r, column=5, value=0 if is_excl else c["active"])
        ws_hy.cell(row=r, column=6, value=role_map[fname])
        _style_row(ws_hy, r, len(h_hy), zebra=(i % 2 == 1))
        for col_i in (2, 3, 4, 5):
            ws_hy.cell(row=r, column=col_i).number_format = "#,##0"
            ws_hy.cell(row=r, column=col_i).alignment = ALIGN_R
    _set_widths(ws_hy, [42, 13, 22, 22, 17, 56])

    # Ensure workbook opens on Grant Decision (index 0)
    wb.active = 0
    xlsx_path = os.path.join(golden_dir, "retn_2028_district_reliability_model.xlsx")
    wb.save(xlsx_path)

    # Normalize OOXML to authentic Microsoft Excel container with sharedStrings.xml and distinct post-as-of stamps
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Alice Vicente",
        last_by="Alice Vicente",
        created="2027-05-18T09:15:00Z",
        modified="2027-05-19T14:42:00Z",
        excel=True,
        company=ORG,
    )

    golden_stamps = {
        "retn_2028_district_reliability_model.xlsx": dt.datetime(2027, 5, 19, 14, 42, 0, tzinfo=dt.timezone.utc),
        "retn_2028_priority_grant_ranking.csv":      dt.datetime(2027, 5, 19, 15, 8, 0, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(golden_dir, fallback=golden_stamps)

    gz_path = os.path.join(TASK_DIR, "golden.zip")
    if os.path.exists(gz_path):
        os.remove(gz_path)
    postprocess.zip_folder(golden_dir, gz_path, zone="Europe/Lisbon")
    return csv_path, xlsx_path, gz_path


if __name__ == "__main__":
    cp, xp, gz = build_goldens()
    print(f"Built goldens:\n  {cp}\n  {xp}\n  {gz} ({os.path.getsize(gz):,} bytes)")
