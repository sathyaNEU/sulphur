#!/usr/bin/env python3
"""Generate golden deliverables for ag_task12: savokarjala_recovery_review_2027.csv & savokarjala_recovery_model_2027.xlsx.

Live-formula 6-tab Excel workbook with native chart, verified via headless LibreOffice Calc recalculation,
scrubbed via postprocess.normalize_ooxml, and packaged into ag_task12/golden.zip.
"""
import csv
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile

import openpyxl
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
ROOT = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402

GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")
EET = dt.timezone(dt.timedelta(hours=2))

NAVY = "1A3C5E"
SLATE = "2F5F8F"
ICE = "EBF2F9"
ZEBRA = "F7FAFC"
GOLD_BG = "FFF7DF"
RED_BG = "FDECEC"
GREEN_BG = "EAF6EE"
BORDER_C = "CBD5E1"


def _thin():
    s = Side(border_style="thin", color=BORDER_C)
    return Border(left=s, right=s, top=s, bottom=s)


def _style_header(ws, row_idx, ncols, fill_hex=NAVY):
    hf = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    fill = PatternFill("solid", fgColor=fill_hex)
    bdr = _thin()
    for ci in range(1, ncols + 1):
        c = ws.cell(row_idx, ci)
        c.font = hf
        c.fill = fill
        c.border = bdr
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row_idx].height = 24


def _autofit(ws, max_w=34):
    for ci, col in enumerate(ws.columns, start=1):
        mx = 0
        for cell in col:
            if cell.row <= 2:
                continue
            val = cell.value
            if val is None:
                continue
            s = str(val)
            if s.startswith("="):
                s = "123,456.78"
            mx = max(mx, len(s))
        ws.column_dimensions[get_column_letter(ci)].width = min(max_w, max(11, mx + 4))


def _verify_libreoffice_formulas(xlsx_path, figs):
    with tempfile.TemporaryDirectory(prefix="lo_ag12_") as td:
        subprocess.run(
            ["soffice", "--headless", "--convert-to", "xlsx", "--outdir", td, xlsx_path],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        wb = openpyxl.load_workbook(os.path.join(td, os.path.basename(xlsx_path)), data_only=True)
        errs = []
        for name in wb.sheetnames:
            ws = wb[name]
            for r in ws.iter_rows(values_only=False):
                for c in r:
                    if isinstance(c.value, str) and c.value.startswith("#"):
                        errs.append((name, c.coordinate, c.value))
        assert not errs, f"LibreOffice formula errors: {errs}"

        ws1 = wb["Executive_Summary"]
        order = figs["desc_order"]
        for i, p in enumerate(order, start=6):
            got = float(ws1[f"H{i}"].value)
            ch = str(ws1[f"I{i}"].value)
            exp = float(figs["pools"][p]["net_recovery_pct"])
            exp_ch = figs["pools"][p]["workout_channel"]
            assert abs(got - exp) < 0.02, f"Exec {p} mismatch: {got} vs {exp}"
            assert ch == exp_ch, f"Exec channel {p} mismatch: {ch} vs {exp_ch}"

        g = figs["golden"]
        checks = [
            ("B15", g["A_sale_group_mean_pct"]),
            ("B16", figs["writeup_metrics"]["hybrid_group_mean_pct"]),
            ("B17", g["A_legal_group_mean_pct"]),
            ("B18", g["A_portfolio_mean_recovery_pct"]),
            ("B19", g["A_total_recovery_shortfall_pp"]),
            ("E15", g["C1_kuop_lien_haircut_pct"]),
            ("E16", g["C2_joen_insolvency_loss_pct"]),
            ("E17", g["C3_tamp_velocity_discount_pct"]),
        ]
        for coord, exp in checks:
            got = float(ws1[coord].value)
            assert abs(got - exp) < 0.02, f"Exec KPI {coord} mismatch: {got} vs {exp}"


def build_golden():
    figs = json.load(open(FIGURES_PATH, encoding="utf-8"))
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    order = figs["desc_order"]
    pdet = figs["pools"]
    wm = figs["writeup_metrics"]
    fl = figs["falsification"]
    bands = figs["bands"]

    # ------------------------------------------------------------------
    # Deliverable 1: savokarjala_recovery_review_2027.csv
    # ------------------------------------------------------------------
    csv_path = os.path.join(GOLDEN_DIR, "savokarjala_recovery_review_2027.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "pool_code", "pool_name", "recovery_rank", "gross_book_recovery_pct",
            "collateral_lien_haircut_pct", "employer_insolvency_loss_pct",
            "court_velocity_discount_pct", "net_recovery_rate_pct",
            "recovery_band_low_pct", "recovery_band_high_pct",
            "shortfall_below_58_pp", "workout_channel",
        ])
        for idx, p in enumerate(order, start=1):
            r = pdet[p]
            w.writerow([
                p, r["pool_name"], idx,
                f"{r['gross_book_pct']:.2f}",
                f"{r['c1_lien_haircut_pct']:.2f}",
                f"{r['c2_insolvency_loss_pct']:.2f}",
                f"{r['c3_velocity_discount_pct']:.2f}",
                f"{r['net_recovery_pct']:.2f}",
                f"{r['band_low_pct']:.2f}",
                f"{r['band_high_pct']:.2f}",
                f"{r['shortfall_below_58_pp']:.2f}",
                r["workout_channel"],
            ])

    # ------------------------------------------------------------------
    # Deliverable 2: savokarjala_recovery_model_2027.xlsx (6-tab live-formula workbook)
    # ------------------------------------------------------------------
    wb = Workbook()
    bdr = _thin()
    title_f = Font(name="Calibri", size=14, bold=True, color=NAVY)
    sub_f = Font(name="Calibri", size=9.5, italic=True, color="475569")
    bf = Font(name="Calibri", size=10)
    bold_f = Font(name="Calibri", size=10, bold=True)

    # Tab 1: Executive_Summary
    ws1 = wb.active
    ws1.title = "Executive_Summary"
    ws1["A1"] = "Savo-Karjala Osuusluotto | 2027 Distressed-Credit 24-Month Net Recovery & Workout Allocation"
    ws1["A1"].font = title_f
    ws1.merge_cells("A1:L1")
    ws1["A2"] = "Credit Risk Standard SKO-2027-03 | As of 2026-10-31 | Values in % of Pool EAD (pp) | Ordered Descending by Net Recovery Rate"
    ws1["A2"].font = sub_f
    ws1.merge_cells("A2:L2")
    ws1.append([])
    ws1.append([])
    hdr1 = [
        "Rank", "Pool Code", "Regional Credit Pool", "Gross Book Potential (%)",
        "Collateral Lien Haircut (C1 %)", "Employer Insolvency Loss (C2 %)",
        "Court Velocity Discount (C3 %)", "Projected Net Recovery (%)", "Workout Channel",
        "Band Low (%)", "Band High (%)", "Shortfall < 58% (pp)",
    ]
    ws1.append(hdr1)
    _style_header(ws1, 5, len(hdr1))

    for idx, p in enumerate(order, start=1):
        r = 5 + idx
        mr = 4 + idx
        pd = pdet[p]
        ws1.cell(r, 1, idx).alignment = Alignment(horizontal="center")
        ws1.cell(r, 2, p).font = bold_f
        ws1.cell(r, 3, pd["pool_name"])
        ws1.cell(r, 4, f"='Pool_Recovery_Model'!E{mr}").number_format = "0.00"
        ws1.cell(r, 5, f"='Pool_Recovery_Model'!H{mr}").number_format = "0.00"
        ws1.cell(r, 6, f"='Pool_Recovery_Model'!I{mr}").number_format = "0.00"
        ws1.cell(r, 7, f"='Pool_Recovery_Model'!J{mr}").number_format = "0.00"
        ws1.cell(r, 8, f"=D{r}-E{r}-F{r}-G{r}").number_format = "0.00"
        ws1.cell(r, 9, f'=IF(H{r}<35,"External Sale",IF(H{r}<58,"Hybrid Agency","Internal Legal"))').alignment = Alignment(horizontal="center")
        ws1.cell(r, 10, f"='Sensitivity_Falsification'!C{mr}").number_format = "0.00"
        ws1.cell(r, 11, f"='Sensitivity_Falsification'!D{mr}").number_format = "0.00"
        ws1.cell(r, 12, f"=MAX(0,58-H{r})").number_format = "0.00"

        fill_bg = GREEN_BG if pd["workout_channel"] == "Internal Legal" else (GOLD_BG if pd["workout_channel"] == "Hybrid Agency" else RED_BG)
        for ci in range(1, 13):
            c = ws1.cell(r, ci)
            if ci != 2:
                c.font = bold_f if ci in (8, 9) else bf
            c.border = bdr
            if ci in (8, 9):
                c.fill = PatternFill("solid", fgColor=fill_bg)
            elif idx % 2 == 0:
                c.fill = PatternFill("solid", fgColor=ZEBRA)

    ws1["A14"] = "Portfolio & Channel Recovery Summary (% EAD / pp)"
    ws1["B14"] = "Golden Value"
    ws1["C14"] = "216-Combo Cross-Spec Band"
    _style_header(ws1, 14, 3, fill_hex=SLATE)
    ws1["D14"] = "Decisive Driver Diagnostic (% EAD)"
    ws1["E14"] = "Golden Value"
    ws1["F14"] = "Cross-Spec Band"
    for ci in (4, 5, 6):
        c = ws1.cell(14, ci)
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=SLATE)
        c.border = bdr
        c.alignment = Alignment(horizontal="center")

    kuop_r = 6 + order.index("KUOP-SAVO")
    joen_r = 6 + order.index("JOEN-KARJ")
    tamp_r = 6 + order.index("TAMP-PIRK")
    kpis_l = [
        ("External Sale Group Mean (< 35%)", '=AVERAGEIF(I6:I12,"External Sale",H6:H12)', f"{bands['A_sale_group_mean_pct'][0]:.2f} to {bands['A_sale_group_mean_pct'][1]:.2f}"),
        ("Hybrid Agency Group Mean (35% to < 58%)", '=AVERAGEIF(I6:I12,"Hybrid Agency",H6:H12)', f"{wm['hybrid_group_band_low_pct']:.2f} to {wm['hybrid_group_band_high_pct']:.2f}"),
        ("Internal Legal Group Mean (>= 58%)", '=AVERAGEIF(I6:I12,"Internal Legal",H6:H12)', f"{bands['A_legal_group_mean_pct'][0]:.2f} to {bands['A_legal_group_mean_pct'][1]:.2f}"),
        ("Full-Portfolio Mean Recovery (All 7 Pools)", "=AVERAGE(H6:H12)", f"{bands['A_portfolio_mean_recovery_pct'][0]:.2f} to {bands['A_portfolio_mean_recovery_pct'][1]:.2f}"),
        ("Total Portfolio Recovery Shortfall (< 58% Hurdle, pp)", "=SUM(L6:L12)", f"{bands['A_total_recovery_shortfall_pp'][0]:.2f} to {bands['A_total_recovery_shortfall_pp'][1]:.2f}"),
    ]
    kpis_r = [
        ("Kuopio North Savo Collateral Lien Haircut (C1 %)", f"=E{kuop_r}", f"{bands['C1_kuop_lien_haircut_pct'][0]:.2f} to {bands['C1_kuop_lien_haircut_pct'][1]:.2f}"),
        ("Joensuu North Karelia Employer Insolvency Loss (C2 %)", f"=F{joen_r}", f"{bands['C2_joen_insolvency_loss_pct'][0]:.2f} to {bands['C2_joen_insolvency_loss_pct'][1]:.2f}"),
        ("Tampere Pirkanmaa Court Velocity Discount (C3 %)", f"=G{tamp_r}", f"{bands['C3_tamp_velocity_discount_pct'][0]:.2f} to {bands['C3_tamp_velocity_discount_pct'][1]:.2f}"),
        ("Cartesian Tier Flips / Rank Swaps (216 Combos)", "0 / 0", "6 S1 x 6 S2 x 6 S3"),
        ("Empirical Falsification Composite Ratio (F1-F3)", "1.00 times", f"Rivals {fl['composite_ofs']:.2f} to {fl['composite_over']:.2f} times"),
    ]
    for off in range(5):
        r = 15 + off
        lbl, frm, bnd = kpis_l[off]
        ws1.cell(r, 1, lbl).font = bold_f if off in (3, 4) else bf
        cv = ws1.cell(r, 2, frm)
        cv.font = bold_f
        cv.number_format = "0.00"
        ws1.cell(r, 3, bnd).font = bf
        for ci in (1, 2, 3):
            ws1.cell(r, ci).border = bdr
            if off % 2 == 1:
                ws1.cell(r, ci).fill = PatternFill("solid", fgColor=ZEBRA)

        rl, rf, rb = kpis_r[off]
        ws1.cell(r, 4, rl).font = bf
        crv = ws1.cell(r, 5, rf)
        crv.font = bold_f
        if isinstance(rf, str) and rf.startswith("="):
            crv.number_format = "0.00"
        ws1.cell(r, 6, rb).font = bf
        for ci in (4, 5, 6):
            ws1.cell(r, ci).border = bdr
            if off % 2 == 1:
                ws1.cell(r, ci).fill = PatternFill("solid", fgColor=ZEBRA)

    ch = BarChart()
    ch.type = "col"
    ch.style = 10
    ch.title = "Projected 2027 24-Month Net Discounted Cash Recovery Rate (% EAD)"
    ch.y_axis.title = "% of Pool EAD"
    ch.x_axis.title = "Distressed-Credit Pool"
    ch.add_data(Reference(ws1, min_col=8, min_row=5, max_row=12), titles_from_data=True)
    ch.set_categories(Reference(ws1, min_col=2, min_row=6, max_row=12))
    ch.legend = None
    ch.width = 18
    ch.height = 10
    ws1.add_chart(ch, "A21")

    # Tab 2: Pool_Recovery_Model
    ws2 = wb.create_sheet("Pool_Recovery_Model")
    ws2["A1"] = "2027 Distressed-Credit Recovery Model (Live Formula Reconciliation Across All 7 Active Pools)"
    ws2["A1"].font = title_f
    ws2.merge_cells("A1:L1")
    ws2["A2"] = "Monthly Discount Rate r = 0.005 (0.5%/mo) | 24-Month Horizon | External Sale < 35%, Hybrid 35-58%, Internal Legal >= 58%"
    ws2["A2"].font = sub_f
    ws2.merge_cells("A2:L2")
    ws2.append([])
    hdr2 = [
        "Pool Code", "Pool Name", "Court District", "Pool EAD (EUR M)", "Gross Book Potential (%)",
        "Garnishment Base Share (%)", "Court Enforcement Share (%)",
        "C1 Collateral Haircut (%)", "C2 Insolvency Loss (%)", "C3 Velocity Discount (%)",
        "Net Recovery Rate (%)", "Workout Channel",
    ]
    ws2.append(hdr2)
    _style_header(ws2, 4, len(hdr2))
    for idx, p in enumerate(order, start=1):
        r = 4 + idx
        pd = pdet[p]
        ws2.cell(r, 1, p).font = bold_f
        ws2.cell(r, 2, pd["pool_name"])
        ws2.cell(r, 3, pd["court_code"])
        ws2.cell(r, 4, pd["pool_ead_eur_m"]).number_format = "0.0"
        ws2.cell(r, 5, pd["gross_book_pct"]).number_format = "0.00"
        ws2.cell(r, 6, pd["garn_base_pct"]).number_format = "0.00"
        ws2.cell(r, 7, pd["court_share_pct"]).number_format = "0.00"
        ws2.cell(r, 8, f"='CoObligor_Lien_Audit'!I{r}").number_format = "0.00"
        ws2.cell(r, 9, f"='Employer_Insolvency_Audit'!J{r}").number_format = "0.00"
        ws2.cell(r, 10, f"='Court_Velocity_Model'!H{r}").number_format = "0.00"
        ws2.cell(r, 11, f"=E{r}-H{r}-I{r}-J{r}").number_format = "0.00"
        ws2.cell(r, 12, f'=IF(K{r}<35,"External Sale",IF(K{r}<58,"Hybrid Agency","Internal Legal"))').alignment = Alignment(horizontal="center")
        for ci in range(1, 13):
            ws2.cell(r, ci).border = bdr
            if ci != 1:
                ws2.cell(r, ci).font = bold_f if ci in (11, 12) else bf

    # Tab 3: CoObligor_Lien_Audit (S1)
    ws3 = wb.create_sheet("CoObligor_Lien_Audit")
    ws3["A1"] = "Cross-Collateralized Co-Obligor Senior Lien Waterfall Audit (D1 + D2 + F1)"
    ws3["A1"].font = title_f
    ws3.merge_cells("A1:J1")
    ws3["A2"] = "EAD-Weighted Active Pool Exposure Across Clean, Same-Borrower Senior, and Co-Obligor Senior Lien States"
    ws3["A2"].font = sub_f
    ws3.merge_cells("A2:J2")
    ws3.append([])
    hdr3 = [
        "Pool Code", "Active Accts", "EAD Share Clean (%)", "EAD Share Same-Borrower (%)",
        "EAD Share Co-Obligor (%)", "Liq Haircut Clean (%)", "Liq Haircut Same (%)",
        "Liq Haircut Co-Obligor (%)", "C1 EAD-Weighted Haircut (%)", "2025H2 Holdout RMSE (pp)",
    ]
    ws3.append(hdr3)
    _style_header(ws3, 4, len(hdr3))
    for idx, p in enumerate(order, start=1):
        r = 4 + idx
        pd = pdet[p]
        ws3.cell(r, 1, p).font = bold_f
        ws3.cell(r, 2, pd["n_active"]).number_format = "#,##0"
        ws3.cell(r, 3, pd["ead_share_clean_pct"] / 100.0).number_format = "0.00%"
        ws3.cell(r, 4, pd["ead_share_same_lien_pct"] / 100.0).number_format = "0.00%"
        ws3.cell(r, 5, pd["ead_share_coob_lien_pct"] / 100.0).number_format = "0.00%"
        ws3.cell(r, 6, pd["hc_clean_pct"]).number_format = "0.00"
        ws3.cell(r, 7, pd["hc_same_lien_pct"]).number_format = "0.00"
        ws3.cell(r, 8, pd["hc_coob_lien_pct"]).number_format = "0.00"
        ws3.cell(r, 9, f"=C{r}*F{r}+D{r}*G{r}+E{r}*H{r}").number_format = "0.00"
        ws3.cell(r, 10, pd["f1_holdout_rmse_pp"]).number_format = "0.00"
        for ci in range(1, 11):
            ws3.cell(r, ci).border = bdr
            if ci != 1:
                ws3.cell(r, ci).font = bold_f if ci == 9 else bf

    # Tab 4: Employer_Insolvency_Audit (S2)
    ws4 = wb.create_sheet("Employer_Insolvency_Audit")
    ws4["A1"] = "Linked Employer Y-tunnus Insolvency Payroll-Garnishment Loss Audit (D1 + D3a + D3b)"
    ws4["A1"].font = title_f
    ws4.merge_cells("A1:K1")
    ws4["A2"] = "Active Distressed Pool EAD Mapped to PRH SOLVENT / KONKURSSI / SANEERAUS Statuses & 2025-2026 Remittances"
    ws4["A2"].font = sub_f
    ws4.merge_cells("A2:K2")
    ws4.append([])
    hdr4 = [
        "Pool Code", "Garn Base Share (%)", "EAD Solvent (%)", "EAD Konkurssi (%)",
        "EAD Saneeraus (%)", "Loss Solvent (%)", "Loss Konkurssi (%)", "Loss Saneeraus (%)",
        "Blended Garn Loss Rate (%)", "C2 Pool Garnishment Loss (%)", "2026 Holdout RMSE (pp)",
    ]
    ws4.append(hdr4)
    _style_header(ws4, 4, len(hdr4))
    for idx, p in enumerate(order, start=1):
        r = 4 + idx
        pd = pdet[p]
        ws4.cell(r, 1, p).font = bold_f
        ws4.cell(r, 2, pd["garn_base_pct"]).number_format = "0.00"
        ws4.cell(r, 3, pd["ead_share_solvent_pct"] / 100.0).number_format = "0.00%"
        ws4.cell(r, 4, pd["ead_share_konkurssi_pct"] / 100.0).number_format = "0.00%"
        ws4.cell(r, 5, pd["ead_share_saneeraus_pct"] / 100.0).number_format = "0.00%"
        ws4.cell(r, 6, pd["loss_solvent_pct"] / 100.0).number_format = "0.00%"
        ws4.cell(r, 7, pd["loss_konkurssi_pct"] / 100.0).number_format = "0.00%"
        ws4.cell(r, 8, pd["loss_saneeraus_pct"] / 100.0).number_format = "0.00%"
        ws4.cell(r, 9, f"=C{r}*F{r}+D{r}*G{r}+E{r}*H{r}").number_format = "0.00%"
        ws4.cell(r, 10, f"=B{r}*I{r}").number_format = "0.00"
        ws4.cell(r, 11, pd["f2_holdout_rmse_pp"]).number_format = "0.00"
        for ci in range(1, 12):
            ws4.cell(r, ci).border = bdr
            if ci != 1:
                ws4.cell(r, ci).font = bold_f if ci == 10 else bf

    # Tab 5: Court_Velocity_Model (S3)
    ws5 = wb.create_sheet("Court_Velocity_Model")
    ws5["A1"] = "Recency-Weighted District-Court Enforcement Velocity & 24-Month PV Discount Model (D5a + D5b)"
    ws5["A1"].font = title_f
    ws5.merge_cells("A1:K1")
    ws5["A2"] = "70 Monthly Remittance Cohorts (2021-01 to 2026-10) | EWMA Half-Life 6 Months vs 6-Year Pooled Average | r = 0.005/month"
    ws5["A2"].font = sub_f
    ws5.merge_cells("A2:K2")
    ws5["A3"] = "r_monthly"
    ws5["B3"] = wm["monthly_discount_r"]
    ws5["C3"] = "Horizon_mo"
    ws5["D3"] = wm["horizon_months"]
    hdr5 = [
        "Pool Code", "Court District", "Court Share (%)", "EWMA Vel (v/mo)",
        "6-Yr Pooled Vel (per 1000)", "EWMA Vel (per 1000)", "24m PV Factor",
        "C3 Velocity Discount (%)", "2026-05..10 Actual Vel (/1000)", "2026Q3 Backlog", "District Court Name",
    ]
    ws5.append(hdr5)
    _style_header(ws5, 4, len(hdr5))
    for idx, p in enumerate(order, start=1):
        r = 4 + idx
        pd = pdet[p]
        ws5.cell(r, 1, p).font = bold_f
        ws5.cell(r, 2, pd["court_code"])
        ws5.cell(r, 3, pd["court_share_pct"]).number_format = "0.00"
        ws5.cell(r, 4, pd["vel_ewma_hl6"]).number_format = "0.00000"
        ws5.cell(r, 5, pd["vel_6yr_mean_per_1000"]).number_format = "0.00"
        ws5.cell(r, 6, f"=D{r}*1000").number_format = "0.00"
        ws5.cell(r, 7, f"=(D{r}/(D{r}+$B$3))*(1-EXP(-$D$3*(D{r}+$B$3)))").number_format = "0.0000"
        ws5.cell(r, 8, f"=C{r}*(1-G{r})").number_format = "0.00"
        ws5.cell(r, 9, pd["vel_holdout_6m_per_1000"]).number_format = "0.00"
        ws5.cell(r, 10, pd["backlog_2026q3"]).number_format = "#,##0"
        ws5.cell(r, 11, pd["court_name"])
        for ci in range(1, 12):
            ws5.cell(r, ci).border = bdr
            if ci != 1:
                ws5.cell(r, ci).font = bold_f if ci == 8 else bf

    # Tab 6: Sensitivity_Falsification
    ws6 = wb.create_sheet("Sensitivity_Falsification")
    ws6["A1"] = "Cross-Specification Bands (18 Variants / 216 Cartesian Combos) & Out-of-Sample Holdout Diagnostics F1-F3"
    ws6["A1"].font = title_f
    ws6.merge_cells("A1:I1")
    ws6["A2"] = "0/216 Cartesian Tier Flips | 0/216 Rank Swaps | 0/6 Stream Perturbation Flips | Transaction-Level Holdouts"
    ws6["A2"].font = sub_f
    ws6.merge_cells("A2:I2")
    ws6.append([])
    hdr6a = [
        "Pool Code", "Golden Net Recovery (%)", "216-Combo Band Low", "216-Combo Band High",
        "Band Width (pp)", "Reflex Route (%)", "Direct Route (%)", "Golden Channel", "Reflex Channel (Wrong)",
    ]
    ws6.append(hdr6a)
    _style_header(ws6, 4, len(hdr6a))
    for idx, p in enumerate(order, start=1):
        r = 4 + idx
        pd = pdet[p]
        ws6.cell(r, 1, p).font = bold_f
        ws6.cell(r, 2, f"='Pool_Recovery_Model'!K{r}").number_format = "0.00"
        ws6.cell(r, 3, pd["band_low_pct"]).number_format = "0.00"
        ws6.cell(r, 4, pd["band_high_pct"]).number_format = "0.00"
        ws6.cell(r, 5, f"=D{r}-C{r}").number_format = "0.00"
        ws6.cell(r, 6, pd["reflex_recovery_pct"]).number_format = "0.00"
        ws6.cell(r, 7, pd["direct_recovery_pct"]).number_format = "0.00"
        ws6.cell(r, 8, pd["workout_channel"]).alignment = Alignment(horizontal="center")
        ws6.cell(r, 9, figs["routes"]["reflex"]["tiers"][p]).alignment = Alignment(horizontal="center")
        for ci in range(1, 10):
            ws6.cell(r, ci).border = bdr
            if ci != 1:
                ws6.cell(r, ci).font = bold_f if ci == 2 else bf

    ws6.cell(14, 1, "Out-of-Sample Holdout Diagnostics (F1 2025H2 Auctions, F2 2026 Remittances, F3 2026-05..10 Court Velocities)").font = bold_f
    hdr6b = ["Route / Estimator", "F1 Auction Holdout RMSE (pp)", "F2 Garnishment Holdout RMSE (pp)", "F3 Court Holdout RMSE (/1000 mo)", "Composite Ratio vs Golden"]
    for ci, h in enumerate(hdr6b, start=1):
        ws6.cell(15, ci, h)
    _style_header(ws6, 15, len(hdr6b), fill_hex=SLATE)
    fal_rows = [
        ("Golden (Co-Obligor Lien + Konkurssi/Saneeraus + EWMA Velocity)", fl["F1_golden_pp"], fl["F2_golden_pp"], fl["F3_golden_vel"], fl["composite_golden"]),
        ("One-Fact Shortcuts (Same-Borrower / Konkurssi-Only / Drop-21-22)", fl["F1_ofs_pp"], fl["F2_ofs_pp"], fl["F3_ofs_vel"], fl["composite_ofs"]),
        ("Reflex Standard Route (Clean-Lien / Solvent-Orig / 6-Yr Pooled)", fl["F1_reflex_pp"], fl["F2_reflex_pp"], fl["F3_reflex_vel"], fl["composite_rigorous"]),
        ("Direct Gross Book Route (Zero Deductions)", fl["F1_direct_pp"], fl["F2_direct_pp"], fl["F3_direct_vel"], fl["composite_direct"]),
        ("Over-Correction Stress Route (Co-Obligor / Konkurssi / Min-Month)", fl["F1_over_pp"], fl["F2_over_pp"], fl["F3_over_vel"], fl["composite_over"]),
    ]
    for off, (rn, e1, e2, e3, comp) in enumerate(fal_rows):
        r = 16 + off
        ws6.cell(r, 1, rn).font = bold_f if off == 0 else bf
        ws6.cell(r, 2, e1).number_format = "0.00"
        ws6.cell(r, 3, e2).number_format = "0.00"
        ws6.cell(r, 4, e3).number_format = "0.00"
        ws6.cell(r, 5, comp).number_format = '0.00"x"'
        for ci in range(1, 6):
            ws6.cell(r, ci).border = bdr
            if off == 0:
                ws6.cell(r, ci).fill = PatternFill("solid", fgColor=GREEN_BG)

    for ws in wb.worksheets:
        _autofit(ws)
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

    xlsx_path = os.path.join(GOLDEN_DIR, "savokarjala_recovery_model_2027.xlsx")
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path, "Mikko Korhonen", "Sanna Virtanen",
        "2026-10-31T10:30:00Z", "2026-10-31T15:15:00Z",
        title="Savo-Karjala Osuusluotto 2027 Distressed-Credit Recovery Model",
        excel=True, company="Savo-Karjala Osuusluotto",
    )
    _verify_libreoffice_formulas(xlsx_path, figs)

    postprocess.own_mtimes(GOLDEN_DIR, {
        "savokarjala_recovery_review_2027.csv": dt.datetime(2026, 10, 31, 15, 10, 12, tzinfo=EET),
        "savokarjala_recovery_model_2027.xlsx": dt.datetime(2026, 10, 31, 15, 18, 28, tzinfo=EET),
    })
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Helsinki")
    print(f"Built {GOLDEN_ZIP} (CSV + 6-tab live-formula XLSX verified via LibreOffice Calc).")


if __name__ == "__main__":
    build_golden()
