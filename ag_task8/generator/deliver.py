#!/usr/bin/env python3
"""Build ag_task8 Pass 2 golden deliverables (CSV + 5-slide PPTX + 7-tab live Excel workbook) and golden.zip."""
import csv
import datetime as dt
import json
import os
import sys
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
ROOT = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import pack  # noqa: E402
import postprocess  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")

CSV_NAME = "chesapeake_persistence_funnel_2027.csv"
PPTX_NAME = "chesapeake_adherence_briefing_2027.pptx"
XLSX_NAME = "chesapeake_adherence_reconciliation_2027.xlsx"

NAVY = "1E3A5F"
SLATE = "2F5597"
ICE = "EDF2F8"
SUBTOTAL = "D9E2F3"
STAR_FILL = "E2EFDA"
STD_FILL = "FFF2CC"
REM_FILL = "FCE4D6"
THIN = Side(style="thin", color="C5CDD6")
MED_BOT = Side(style="medium", color=NAVY)
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOT_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=MED_BOT)


def _hdr_style(ws, row_idx, n_cols, fill_hex=NAVY):
    fill = PatternFill("solid", fgColor=fill_hex)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[row_idx].height = 26


def _title_banner(ws, title, subtitle, n_cols):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n_cols)
    ws.cell(1, 1, title).font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    ws.cell(1, 1).fill = PatternFill("solid", fgColor=NAVY)
    ws.cell(1, 1).alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=n_cols)
    ws.cell(2, 1, subtitle).font = Font(name="Calibri", size=10, italic=True, color=NAVY)
    ws.cell(2, 1).fill = PatternFill("solid", fgColor=ICE)
    ws.cell(2, 1).alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20


def _tier_fill(t: str):
    if "Star" in t:
        return PatternFill("solid", fgColor=STAR_FILL)
    if "Standard" in t:
        return PatternFill("solid", fgColor=STD_FILL)
    return PatternFill("solid", fgColor=REM_FILL)


def _write_csv(fig, hub_order):
    path = os.path.join(GOLDEN_DIR, CSV_NAME)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "hub_id", "hub_name", "initiated_patients", "copay_tier",
            "c1_stockflow_pct", "c2_reinit_recovery_pct", "c3_phantom_autorefill_pct",
            "true_12mo_persistence_pct", "band_low_pct", "band_high_pct",
            "persistent_patients", "star_rating_tier",
        ])
        for h in hub_order:
            hd = fig["hubs"][h]
            w.writerow([
                h, pack.HUB_META[h][0], hd["n_patients"], hd["copay_tier"],
                f"{hd['c1_stockflow_pct']:.2f}", f"{hd['c2_reinit_pct']:.2f}", f"{hd['c3_phantom_pct']:.2f}",
                f"{hd['true_persist_pct']:.2f}", f"{hd['band'][0]:.2f}", f"{hd['band'][1]:.2f}",
                f"{hd['persistent_patients']:.1f}", hd["tier"],
            ])
        g = fig["golden"]
        w.writerow([
            "NETWORK", "Chesapeake Full Network (7 Hubs)", fig["conformance"]["total_patients_4200"], "",
            "", "", "",
            f"{g['A_network_persistence_pct']:.2f}",
            f"{fig['bands']['A_network_persistence_pct'][0]:.2f}",
            f"{fig['bands']['A_network_persistence_pct'][1]:.2f}",
            f"{g['A_network_persistent_patients']:.0f}",
            "3 Star Bonus | 3 Standard | 1 Remediation",
        ])
    return path


def _write_xlsx(fig, hub_order):
    row_by_h = {h: 5 + i for i, h in enumerate(hub_order)}
    t6_col_by_h = {h: get_column_letter(5 + idx) for idx, h in enumerate(core.HUBS)}
    t3_row_by_h = {h: 5 + idx for idx, h in enumerate(core.HUBS)}
    t4_row_by_h = {h: 10 + idx for idx, h in enumerate(core.HUBS)}
    t5_row_by_h = {h: 10 + idx for idx, h in enumerate(core.HUBS)}

    n_var = len(fig["variants"])
    r_v_end = 4 + n_var      # 28 for 24 variants
    r_blo = r_v_end + 1      # 29
    r_bhi = r_v_end + 2      # 30
    r_vmin = r_v_end + 3     # 31
    r_vmax = r_v_end + 4     # 32

    wb = openpyxl.Workbook()

    # TAB 1: 1_Executive_Summary
    ws1 = wb.active
    ws1.title = "1_Executive_Summary"
    ws1.views.sheetView[0].showGridLines = True
    _title_banner(
        ws1,
        "Chesapeake Specialty Pharmacy Network - 2027 Chronic Therapy Persistence Audit",
        "True 12-Month Biologically Confirmed Persistence (%) | Clinical Funnel C1 + C2 - C3 | Circular CSPN-2027-02 (As of 2027-01-21)",
        12,
    )
    hdr1 = [
        "Hub ID", "Hub Name", "Patients",
        "Raw Claims PDC (%)", "C1 Stock-Flow (%)", "C2 Recovery (%)", "C3 Auto-Refill Deduct (%)",
        "True 12-Mo Persist (%)", "Band Low (%)", "Band High (%)",
        "Persistent Patients", "2027 Star-Rating Tier",
    ]
    for ci, htxt in enumerate(hdr1, start=1):
        ws1.cell(4, ci, htxt)
    _hdr_style(ws1, 4, len(hdr1))

    for i, h in enumerate(hub_order):
        r = 5 + i
        hd = fig["hubs"][h]
        ws1.cell(r, 1, h).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(r, 2, pack.HUB_META[h][0])
        ws1.cell(r, 3, f"='2_Persistence_Funnel'!C{r}").number_format = "#,##0"
        ws1.cell(r, 4, f"='2_Persistence_Funnel'!D{r}").number_format = "0.00"
        ws1.cell(r, 5, f"='2_Persistence_Funnel'!E{r}").number_format = "0.00"
        ws1.cell(r, 6, f"='2_Persistence_Funnel'!F{r}").number_format = "0.00"
        ws1.cell(r, 7, f"='2_Persistence_Funnel'!G{r}").number_format = "0.00"
        ws1.cell(r, 8, f"='2_Persistence_Funnel'!H{r}").number_format = "0.00"
        ws1.cell(r, 8).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(r, 9, f"='2_Persistence_Funnel'!I{r}").number_format = "0.00"
        ws1.cell(r, 10, f"='2_Persistence_Funnel'!J{r}").number_format = "0.00"
        ws1.cell(r, 11, f"=C{r}*H{r}/100").number_format = "#,##0"
        ws1.cell(r, 12, f'=IF(H{r}>=76,"Star Bonus Eligible",IF(H{r}>=62,"Standard Network Tier","Remediation Required"))')
        ws1.cell(r, 12).fill = _tier_fill(hd["tier"])
        ws1.cell(r, 12).font = Font(name="Calibri", size=10, bold=True)
        for ci in range(1, 13):
            ws1.cell(r, ci).border = BORDER

    tot_r = 13
    ws1.cell(tot_r, 1, "NETWORK")
    ws1.cell(tot_r, 2, "Chesapeake Full Network (7 Hubs, 4,200 Patients)")
    ws1.cell(tot_r, 3, "=SUM(C5:C11)").number_format = "#,##0"
    ws1.cell(tot_r, 4, "=SUMPRODUCT(C5:C11,D5:D11)/C13").number_format = "0.00"
    ws1.cell(tot_r, 5, "=SUMPRODUCT(C5:C11,E5:E11)/C13").number_format = "0.00"
    ws1.cell(tot_r, 6, "=SUMPRODUCT(C5:C11,F5:F11)/C13").number_format = "0.00"
    ws1.cell(tot_r, 7, "=SUMPRODUCT(C5:C11,G5:G11)/C13").number_format = "0.00"
    ws1.cell(tot_r, 8, "=SUMPRODUCT(C5:C11,H5:H11)/C13").number_format = "0.00"
    ws1.cell(tot_r, 9, f"='6_Variant_Sensitivity'!N{r_blo}").number_format = "0.00"
    ws1.cell(tot_r, 10, f"='6_Variant_Sensitivity'!N{r_bhi}").number_format = "0.00"
    ws1.cell(tot_r, 11, "=SUM(K5:K11)").number_format = "#,##0"
    ws1.cell(tot_r, 12, "3 Star | 3 Std | 1 Rem")
    for ci in range(1, 13):
        ws1.cell(tot_r, ci).fill = PatternFill("solid", fgColor=SUBTOTAL)
        ws1.cell(tot_r, ci).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(tot_r, ci).border = TOT_BORDER

    ws1.cell(15, 1, "Key Audit Breakouts & Critical Components").font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for ci, htxt in enumerate(["Metric ID", "Audit Metric", "Golden Value", "Band Low", "Band High", "Units"], start=1):
        ws1.cell(16, ci, htxt)
    _hdr_style(ws1, 16, 6, SLATE)

    r_anna = row_by_h["ANNA-BAY"]
    r_fred = row_by_h["FRED-VAL"]
    r_rock = row_by_h["ROCK-MET"]
    r_balt = row_by_h["BALT-CEN"]
    r_sali = row_by_h["SALI-SHR"]
    sum_rows = [
        ("C1_ANNA", "Annapolis Bay Continuous Stock-Flow Supply Rate (C1)", f"=E{r_anna}", f"='6_Variant_Sensitivity'!B{r_blo}", f"='6_Variant_Sensitivity'!B{r_bhi}", "% of cohort", "0.00"),
        ("C2_FRED", "Frederick Valley 180-Day Post-Gap Recovery Rate (C2)", f"=F{r_fred}", f"='6_Variant_Sensitivity'!C{r_blo}", f"='6_Variant_Sensitivity'!C{r_bhi}", "% of cohort", "0.00"),
        ("C3_SPREAD", "Mail-Order (ROCK/BALT Mean) Minus Salisbury Shore Non-Consumption Spread", f"=AVERAGE(G{r_rock},G{r_balt})-G{r_sali}", f"='6_Variant_Sensitivity'!D{r_blo}", f"='6_Variant_Sensitivity'!D{r_bhi}", "pp", "0.00"),
        ("GRP_STAR", "Star Bonus Group Unweighted Mean (ANNA-BAY, FRED-VAL, SALI-SHR)", "=AVERAGE(H5:H7)", f"='6_Variant_Sensitivity'!L{r_blo}", f"='6_Variant_Sensitivity'!L{r_bhi}", "% of cohort", "0.00"),
        ("GRP_STD", "Standard Network Group Unweighted Mean (COLU-COR, ROCK-MET, BALT-CEN)", "=AVERAGE(H8:H10)", f"='6_Variant_Sensitivity'!M{r_blo}", f"='6_Variant_Sensitivity'!M{r_bhi}", "% of cohort", "0.00"),
        ("NET_PCT", "Full-Network Patient-Weighted Persistence Rate", "=H13", f"='6_Variant_Sensitivity'!N{r_blo}", f"='6_Variant_Sensitivity'!N{r_bhi}", "% of cohort", "0.00"),
        ("NET_PTS", "Full-Network Persistent Chronic Patients (of 4,200)", "=K13", f"='6_Variant_Sensitivity'!O{r_blo}", f"='6_Variant_Sensitivity'!O{r_bhi}", "patients", "#,##0"),
    ]
    for idx, (mid, lbl, fval, flo, fhi, unit, nfmt) in enumerate(sum_rows):
        rr = 17 + idx
        ws1.cell(rr, 1, mid).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(rr, 2, lbl)
        ws1.cell(rr, 3, fval).number_format = nfmt
        ws1.cell(rr, 3).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(rr, 4, flo).number_format = nfmt
        ws1.cell(rr, 5, fhi).number_format = nfmt
        ws1.cell(rr, 6, unit)
        for ci in range(1, 7):
            ws1.cell(rr, ci).border = BORDER

    chart = BarChart()
    chart.type = "col"
    chart.grouping = "clustered"
    chart.title = "Raw Claims PDC vs True 12-Month Biologically Confirmed Persistence (%)"
    chart.y_axis.title = "Persistence (%)"
    chart.x_axis.title = "Pharmacy Hub"
    chart.add_data(Reference(ws1, min_col=4, min_row=4, max_row=11), titles_from_data=True)
    chart.add_data(Reference(ws1, min_col=8, min_row=4, max_row=11), titles_from_data=True)
    chart.set_categories(Reference(ws1, min_col=1, min_row=5, max_row=11))
    chart.width = 16
    chart.height = 9.5
    ws1.add_chart(chart, "H15")

    for ci, wv in enumerate([13, 30, 12, 18, 17, 15, 22, 20, 14, 14, 18, 22], start=1):
        ws1.column_dimensions[get_column_letter(ci)].width = wv

    # TAB 2: 2_Persistence_Funnel
    ws2 = wb.create_sheet("2_Persistence_Funnel")
    _title_banner(ws2, "Seven-Hub Clinical Persistence Funnel (TruePersist = C1 + C2 - C3)", "Links S1 stock-flow supply, S2 right-censored recovery, and S3 Fill-12 excess automated-refill non-consumption", 12)
    hdr2 = [
        "Hub ID", "Hub Name", "Initiated Patients", "Raw Claims PDC (%)",
        "C1 Stock-Flow (%)", "C2 Post-Gap Recovery (%)", "C3 Auto-Refill Deduct (%)",
        "True Persistence (%)", "Band Low (%)", "Band High (%)", "Min Hurdle Margin (pp)", "2027 Tier Call",
    ]
    for ci, htxt in enumerate(hdr2, start=1):
        ws2.cell(4, ci, htxt)
    _hdr_style(ws2, 4, len(hdr2))
    for i, h in enumerate(hub_order):
        r = 5 + i
        hd = fig["hubs"][h]
        ws2.cell(r, 1, h).font = Font(name="Calibri", size=10, bold=True)
        ws2.cell(r, 2, pack.HUB_META[h][0])
        ws2.cell(r, 3, hd["n_patients"]).number_format = "#,##0"
        ws2.cell(r, 4, f"='3_StockFlow_Balance'!C{t3_row_by_h[h]}").number_format = "0.00"
        ws2.cell(r, 5, f"='3_StockFlow_Balance'!E{t3_row_by_h[h]}").number_format = "0.00"
        ws2.cell(r, 6, f"='4_PostGap_Recovery'!G{t4_row_by_h[h]}").number_format = "0.00"
        ws2.cell(r, 7, f"='5_Phantom_AutoRefill'!G{t5_row_by_h[h]}").number_format = "0.00"
        ws2.cell(r, 8, f"=E{r}+F{r}-G{r}").number_format = "0.00"
        ws2.cell(r, 8).font = Font(name="Calibri", size=10, bold=True)
        c6 = t6_col_by_h[h]
        ws2.cell(r, 9, f"='6_Variant_Sensitivity'!{c6}{r_blo}").number_format = "0.00"
        ws2.cell(r, 10, f"='6_Variant_Sensitivity'!{c6}{r_bhi}").number_format = "0.00"
        ws2.cell(r, 11, f"=MIN(ABS(H{r}-62),ABS(H{r}-76))").number_format = "0.00"
        ws2.cell(r, 12, f'=IF(H{r}>=76,"Star Bonus Eligible",IF(H{r}>=62,"Standard Network Tier","Remediation Required"))')
        ws2.cell(r, 12).fill = _tier_fill(hd["tier"])
        for ci in range(1, 13):
            ws2.cell(r, ci).border = BORDER
    for ci, wv in enumerate([13, 28, 16, 18, 17, 22, 22, 18, 14, 14, 20, 22], start=1):
        ws2.column_dimensions[get_column_letter(ci)].width = wv

    # TAB 3: 3_StockFlow_Balance (S1)
    ws3 = wb.create_sheet("3_StockFlow_Balance")
    _title_banner(ws3, "S1: Daily Patient Pill Stock-Flow Replay (D1 + D2 + D3 + D6)", "Reconciles 60-tab & 120-tab dispense claims against chronological EHR doses and INPATIENT_WARD stays (excluding 0-day ED observation)", 7)
    hdr3 = ["Hub ID", "Patients", "Raw Claims 60d PDC (%)", "Verified Gap Patients", "True C1 Stock-Flow (%)", "Stock-Flow Lift (pp)", "F1 Validation Note"]
    for ci, htxt in enumerate(hdr3, start=1):
        ws3.cell(4, ci, htxt)
    _hdr_style(ws3, 4, len(hdr3))
    for idx, h in enumerate(core.HUBS):
        rr = 5 + idx
        hd = fig["hubs"][h]
        ws3.cell(rr, 1, h).font = Font(name="Calibri", size=10, bold=True)
        ws3.cell(rr, 2, hd["n_patients"]).number_format = "#,##0"
        ws3.cell(rr, 3, round(hd["raw_claims_c1_pct"], 4)).number_format = "0.00"
        ws3.cell(rr, 4, hd["gap_patient_count"]).number_format = "#,##0"
        ws3.cell(rr, 5, f"=100*(B{rr}-D{rr})/B{rr}").number_format = "0.00"
        ws3.cell(rr, 5).font = Font(name="Calibri", size=10, bold=True)
        ws3.cell(rr, 6, f"=E{rr}-C{rr}").number_format = "+0.00;-0.00;0.00"
        ws3.cell(rr, 7, "High EHR down-titration & inpatient ward pauses" if h == "ANNA-BAY" else "Reconciled D1+D2+D3+D6")
        for ci in range(1, 8):
            ws3.cell(rr, ci).border = BORDER
    fl = fig["falsification"]
    ws3.cell(14, 1, "F1 Falsification (Nominal-Claims-Gap Retail Workup Trough Positivity RMSE, pp)").font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    for idx, (lbl, val) in enumerate([
        ("Daily Stock-Flow Replay (Golden)", fl["F1_golden_pp"]),
        ("Hospital-Pause-Only Adjustment (OFS S1)", fl["F1_ofs_pp"]),
        ("Fill-Overlap Shifted Claims (Rigorous Shortcut)", fl["F1_overlap_pp"]),
        ("Raw Claims 60d Gap (Direct)", fl["F1_direct_pp"]),
    ]):
        rr = 15 + idx
        ws3.cell(rr, 1, lbl)
        ws3.cell(rr, 2, round(val, 2)).number_format = "0.00"
        ws3.cell(rr, 1).border = BORDER
        ws3.cell(rr, 2).border = BORDER
    for ci, wv in enumerate([26, 14, 22, 20, 20, 18, 42], start=1):
        ws3.column_dimensions[get_column_letter(ci)].width = wv

    # TAB 4: 4_PostGap_Recovery (S2)
    ws4 = wb.create_sheet("4_PostGap_Recovery")
    _title_banner(ws4, "S2: Right-Censored 180-Day Post-Gap Re-Initiation Recovery (D1 + D4a + D6)", "Weibull survival model S(t) = exp(-(exp(b0 + b_out*outreach + b_cop*(tier-1))*t)^k) on verified 60-day physical gaps", 8)
    p2 = fig["parameters"]["s2_weibull"]
    for ci, htxt in enumerate(["Weibull Log-Rate Parameter", "Fitted Value", "Clinical Interpretation (PH = k * beta)"], start=1):
        ws4.cell(4, ci, htxt)
    _hdr_style(ws4, 4, 3, SLATE)
    for idx, (k, v, n) in enumerate([
        ("Log Baseline Rate (beta_0)", p2["beta"][0], f"Baseline daily log-rate (Tier 1, no outreach; PH log-hazard {p2['shape']*p2['beta'][0]:.3f})"),
        ("Nurse-Navigator Outreach (beta_out)", p2["beta"][1], f"Log-rate lift from navigator outreach (PH log-HR +{p2['shape']*p2['beta'][1]:.3f})"),
        ("Copay Tier Penalty (beta_copay)", p2["beta"][2], f"Log-rate penalty per copay tier above Tier 1 (PH log-HR {p2['shape']*p2['beta'][2]:.3f})"),
        ("Weibull Shape (k)", p2["shape"], "Accelerating hazard over 180-day recovery window"),
    ]):
        rr = 5 + idx
        ws4.cell(rr, 1, k).font = Font(name="Calibri", size=10, bold=True)
        ws4.cell(rr, 2, round(float(v), 5)).number_format = "0.0000"
        ws4.cell(rr, 3, n)
        for ci in range(1, 4):
            ws4.cell(rr, ci).border = BORDER
    hdr4 = ["Hub ID", "Verified Gap Pts", "Copay Tier", "Outreach Share (%)", "Observed Raw Return (%)", "180d Cond Recovery (%)", "True C2 Cohort Recovery (%)", "F2 Note"]
    for ci, htxt in enumerate(hdr4, start=1):
        ws4.cell(9, ci, htxt)
    _hdr_style(ws4, 9, len(hdr4))
    for idx, h in enumerate(core.HUBS):
        rr = 10 + idx
        hd = fig["hubs"][h]
        cond_rec = (hd["c2_reinit_pct"] / (100.0 * hd["gap_patient_count"] / hd["n_patients"])) * 100.0 if hd["gap_patient_count"] > 0 else 0.0
        ws4.cell(rr, 1, h).font = Font(name="Calibri", size=10, bold=True)
        ws4.cell(rr, 2, hd["gap_patient_count"]).number_format = "#,##0"
        ws4.cell(rr, 3, hd["copay_tier"]).number_format = "0"
        ws4.cell(rr, 4, round(hd["outreach_pct"], 2)).number_format = "0.0"
        ws4.cell(rr, 5, round(hd["obs_uncensored_ret_pct"], 2)).number_format = "0.00"
        ws4.cell(rr, 6, round(cond_rec, 4)).number_format = "0.00"
        ws4.cell(rr, 7, f"=(B{rr}/'3_StockFlow_Balance'!B{t3_row_by_h[h]})*F{rr}").number_format = "0.00"
        ws4.cell(rr, 7).font = Font(name="Calibri", size=10, bold=True)
        ws4.cell(rr, 8, "High outreach + Tier 1 copay" if h == "FRED-VAL" else "Right-censored survival adjusted")
        for ci in range(1, 9):
            ws4.cell(rr, ci).border = BORDER
    ws4.cell(19, 1, "F2 Falsification (Uncensored Full-180-Day Follow-Up Spell Recovery RMSE, pp)").font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    for idx, (lbl, val) in enumerate([
        ("Right-Censored Weibull Survival (Golden)", fl["F2_golden_pp"]),
        ("Uncensored Hub Raw Return (OFS S2)", fl["F2_ofs_pp"]),
        ("Pooled Network Return Rate (Rigorous Shortcut)", fl["F2_pooled_pp"]),
        ("Zero Return / Permanent Stop (Direct)", fl["F2_direct_pp"]),
    ]):
        rr = 20 + idx
        ws4.cell(rr, 1, lbl)
        ws4.cell(rr, 2, round(val, 2)).number_format = "0.00"
        ws4.cell(rr, 1).border = BORDER
        ws4.cell(rr, 2).border = BORDER
    for ci, wv in enumerate([28, 16, 12, 18, 22, 20, 24, 30], start=1):
        ws4.column_dimensions[get_column_letter(ci)].width = wv

    # TAB 5: 5_Phantom_AutoRefill (S3)
    ws5 = wb.create_sheet("5_Phantom_AutoRefill")
    _title_banner(ws5, "S3: Fill-12 Excess Automated-Refill Non-Consumption Relative to Network Manual Benchmark (D4b + D5)", "Logistic GLM streak decay on ROUTINE_MONITORING labs: max(0, 1 - P(therapeutic | auto, fill 12) / P(therapeutic | manual))", 8)
    ws5.cell(4, 1, "Manual Baseline Trough Positivity (p_man)").font = Font(name="Calibri", size=10, bold=True)
    ws5.cell(4, 2, round(fig["parameters"]["s3_p_manual"], 6)).number_format = "0.00%"
    ws5.cell(5, 1, "Twelve-Month Consecutive Auto-Fill Support (Fill k)").font = Font(name="Calibri", size=10, bold=True)
    ws5.cell(5, 2, core.TARGET_STREAK_K).number_format = "0"
    hdr5 = ["Hub ID", "Auto-Ship Enrolled (%)", "Auto-Ship Cont. Supplied (%)", "Logit Intercept (b0_h)", "Logit Slope (b1_h)", "Fill-12 Excess Non-Consump (%)", "True C3 Deduction (%)", "Channel Mix"]
    for ci, htxt in enumerate(hdr5, start=1):
        ws5.cell(9, ci, htxt)
    _hdr_style(ws5, 9, len(hdr5))
    for idx, h in enumerate(core.HUBS):
        rr = 10 + idx
        hd = fig["hubs"][h]
        ws5.cell(rr, 1, h).font = Font(name="Calibri", size=10, bold=True)
        ws5.cell(rr, 2, round(hd["autoship_share_pct"], 2)).number_format = "0.00"
        ws5.cell(rr, 3, round(hd["auto_cont_share_pct"], 4)).number_format = "0.00"
        ws5.cell(rr, 4, round(hd["phantom_b0"], 6)).number_format = "0.0000"
        ws5.cell(rr, 5, round(hd["phantom_b1"], 6)).number_format = "0.0000"
        ws5.cell(rr, 6, f"=100*MAX(0,1-(1/(1+EXP(-(D{rr}+E{rr}*$B$5))))/$B$4)").number_format = "0.00"
        ws5.cell(rr, 7, f"=C{rr}*F{rr}/100").number_format = "0.00"
        ws5.cell(rr, 7).font = Font(name="Calibri", size=10, bold=True)
        ws5.cell(rr, 8, pack.HUB_META[h][2])
        for ci in range(1, 9):
            ws5.cell(rr, ci).border = BORDER
    ws5.cell(19, 1, "F3 Falsification (Late-Streak k >= 8 Auto-Ship Trough Positivity RMSE, pp)").font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    for idx, (lbl, val) in enumerate([
        ("Streak-Decay Logistic GLM at Fill 12 (Golden)", fl["F3_golden_pp"]),
        ("Early-Fill Hub Lab Mean (OFS S3)", fl["F3_ofs_pp"]),
        ("Flat System Lab Deduction (Rigorous Shortcut)", fl["F3_flat_pp"]),
        ("Zero Auto-Refill Deduction (Direct)", fl["F3_direct_pp"]),
    ]):
        rr = 20 + idx
        ws5.cell(rr, 1, lbl)
        ws5.cell(rr, 2, round(val, 2)).number_format = "0.00"
        ws5.cell(rr, 1).border = BORDER
        ws5.cell(rr, 2).border = BORDER
    for ci, wv in enumerate([28, 18, 22, 18, 16, 24, 18, 22], start=1):
        ws5.column_dimensions[get_column_letter(ci)].width = wv

    # TAB 6: 6_Variant_Sensitivity (31 Variants + 520-Combo Cartesian Bands)
    ws6 = wb.create_sheet("6_Variant_Sensitivity")
    _title_banner(ws6, f"{n_var}-Variant Cross-Specification Sensitivity Battery & {fig['writeup_metrics']['n_cart_combos']}-Combination Cartesian Envelopes", f"Tests gap/carryover, 8 survival models (incl. Cox+Breslow), and 13 parametric + nonparametric S3 models (incl. Direct k=12, Isotonic, C1-only, k=1 anchored); {n_var}/{n_var} agree with 0 straddling bands", 16)
    hdr6 = [
        "Variant ID", "C1 ANNA", "C2 FRED", "C3 Spread",
        "BALT-CEN", "ANNA-BAY", "FRED-VAL", "COLU-COR", "SALI-SHR", "HAGE-WST", "ROCK-MET",
        "Star Mean", "Std Mean", "Net Pct", "Net Pts", "Call Matches Golden",
    ]
    for ci, htxt in enumerate(hdr6, start=1):
        ws6.cell(4, ci, htxt)
    _hdr_style(ws6, 4, len(hdr6))
    for idx, (vname, vobj) in enumerate(fig["variants"].items()):
        rr = 5 + idx
        vf = vobj["figs"]
        ws6.cell(rr, 1, vname).font = Font(name="Calibri", size=9, bold=(idx == 0))
        vals = [
            vf["C1_annapolis_stockflow_pct"], vf["C2_frederick_reinit_pct"], vf["C3_mailorder_phantom_spread_pct"],
            vf["A_BALT_CEN"], vf["A_ANNA_BAY"], vf["A_FRED_VAL"], vf["A_COLU_COR"],
            vf["A_SALI_SHR"], vf["A_HAGE_WST"], vf["A_ROCK_MET"],
            vf["A_star_bonus_cohort_mean"], vf["A_standard_cohort_mean"],
            vf["A_network_persistence_pct"], vf["A_network_persistent_patients"],
        ]
        for ci, val in enumerate(vals, start=2):
            ws6.cell(rr, ci, round(val, 0 if ci == 15 else 2)).number_format = "#,##0" if ci == 15 else "0.00"
        ws6.cell(rr, 16, "YES" if vobj["tiers"] == fig["tiers"] else "NO").alignment = Alignment(horizontal="center")
        for ci in range(1, 17):
            ws6.cell(rr, ci).border = BORDER

    fkeys = [
        "C1_annapolis_stockflow_pct", "C2_frederick_reinit_pct", "C3_mailorder_phantom_spread_pct",
        "A_BALT_CEN", "A_ANNA_BAY", "A_FRED_VAL", "A_COLU_COR", "A_SALI_SHR", "A_HAGE_WST", "A_ROCK_MET",
        "A_star_bonus_cohort_mean", "A_standard_cohort_mean", "A_network_persistence_pct", "A_network_persistent_patients",
    ]
    ws6.cell(r_blo, 1, "Cartesian Band Low").font = Font(name="Calibri", size=10, bold=True)
    ws6.cell(r_bhi, 1, "Cartesian Band High").font = Font(name="Calibri", size=10, bold=True)
    ws6.cell(r_vmin, 1, f"{n_var}-Variant Min (Formula)").font = Font(name="Calibri", size=10, bold=True)
    ws6.cell(r_vmax, 1, f"{n_var}-Variant Max (Formula)").font = Font(name="Calibri", size=10, bold=True)
    for ci, fid in enumerate(fkeys, start=2):
        cl = get_column_letter(ci)
        nfmt = "#,##0" if ci == 15 else "0.00"
        ws6.cell(r_blo, ci, round(fig["bands"][fid][0], 0 if ci == 15 else 2)).number_format = nfmt
        ws6.cell(r_bhi, ci, round(fig["bands"][fid][1], 0 if ci == 15 else 2)).number_format = nfmt
        ws6.cell(r_vmin, ci, f"=MIN({cl}5:{cl}{r_v_end})").number_format = nfmt
        ws6.cell(r_vmax, ci, f"=MAX({cl}5:{cl}{r_v_end})").number_format = nfmt
    ws6.cell(r_blo, 16, f'=COUNTIF(P5:P{r_v_end},"YES")&"/{n_var}"')
    ws6.cell(r_bhi, 16, "0 straddling")
    for rr in (r_blo, r_bhi, r_vmin, r_vmax):
        for ci in range(1, 17):
            ws6.cell(rr, ci).fill = PatternFill("solid", fgColor=SUBTOTAL if rr in (r_blo, r_bhi) else ICE)
            ws6.cell(rr, ci).border = BORDER
    for ci in range(1, 17):
        ws6.column_dimensions[get_column_letter(ci)].width = 20 if ci == 1 else 12

    # TAB 7: 7_Conformed_Audit
    ws7 = wb.create_sheet("7_Conformed_Audit")
    _title_banner(ws7, "Six-Table Conformance Audit Trail & Stream Perturbation Stress Tests", "Verifies Layer 1 cleansing counts across 4,200 initiated patients (cohorts 520-720/hub) and 0 tier flips across 6 stream perturbations", 6)
    for ci, htxt in enumerate(["Audit Control Check", "Observed Count", "Notes"], start=1):
        ws7.cell(4, ci, htxt)
    _hdr_style(ws7, 4, 3, SLATE)
    cf = fig["conformance"]
    for idx, (lbl, cnt, note) in enumerate([
        ("D1 Specialty Dispense Claims (2025-2026)", cf["d1_claims"], f"{cf['d1_legacy_q1']:,} legacy MD- branch codes resolved via crosswalk; 60-tab & 120-tab NDC packs"),
        ("D2 EHR Prescribing & Titration Encounters", cf["d2_ehr_encounters"], "Chronologically consistent initiation, dose-change, and MAINTAIN encounters"),
        ("D3 Inpatient Ward Stay Pauses", cf["d3_inpatient_stays"], f"INPATIENT_WARD stays (3-33 days) pausing home pill supply ({cf['d3_ed_visits']:,} 0-day ED observation visits excluded)"),
        ("D4a Post-Gap Outreach Register", cf["d4a_outreach_alerts"], f"{cf['d4a_verified_gap_spells']:,} verified 60-day physical gaps retained after filtering {cf['d4a_false_claims_alerts']:,} false claims alerts"),
        ("D4b Auto-Refill Enrollment JSON Roster", cf["d4b_autorefill_patients"], "Exact 1:1 match across all 4,200 initiated specialty patients"),
        ("D5 Clinical Drug-Trough Lab Panels", cf["d5_total_labs"], f"{cf['d5_routine_labs']:,} ROUTINE_MONITORING + {cf['d5_gap_workup_labs']:,} GAP_WORKUP draws (cutoff 10.0 ng/mL)"),
        ("D6 Active 2027 Hub Payer Schedule", cf["d6_active_hubs"], f"{cf['d6_drafts_excluded']} superseded DRAFT_2026 rows excluded"),
    ]):
        rr = 5 + idx
        ws7.cell(rr, 1, lbl).font = Font(name="Calibri", size=10, bold=True)
        ws7.cell(rr, 2, cnt).number_format = "#,##0"
        ws7.cell(rr, 3, note)
        for ci in range(1, 4):
            ws7.cell(rr, ci).border = BORDER

    ws7.cell(14, 1, "Independent Stream Perturbation Stress Tests").font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for ci, htxt in enumerate(["Perturbation", "Network Persistence (%)", "Persistent Patients", "Hub Tier Flips", "Status"], start=1):
        ws7.cell(15, ci, htxt)
    _hdr_style(ws7, 15, 5)
    for idx, (pn, po) in enumerate(fig["perturbations"].items()):
        rr = 16 + idx
        ws7.cell(rr, 1, pn).font = Font(name="Calibri", size=10, bold=True)
        ws7.cell(rr, 2, round(po["net_pct"], 2)).number_format = "0.00"
        ws7.cell(rr, 3, round(po["net_pts"], 0)).number_format = "#,##0"
        ws7.cell(rr, 4, po["n_flips"]).number_format = "0"
        ws7.cell(rr, 5, "HOLD" if po["n_flips"] == 0 else "FLIP")
        for ci in range(1, 6):
            ws7.cell(rr, ci).border = BORDER
    for ci, wv in enumerate([38, 22, 66, 16, 14, 14], start=1):
        ws7.column_dimensions[get_column_letter(ci)].width = wv

    out_xlsx = os.path.join(GOLDEN_DIR, XLSX_NAME)
    wb.save(out_xlsx)
    return out_xlsx


def _write_pptx(fig, hub_order):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    c_navy = RGBColor(0x1E, 0x3A, 0x5F)
    c_slate = RGBColor(0x2F, 0x55, 0x97)
    c_dark = RGBColor(0x1F, 0x29, 0x37)
    c_muted = RGBColor(0x4B, 0x55, 0x63)

    def _add_header(slide, title, subtitle):
        tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12.1), Inches(0.6))
        p = tb.text_frame.paragraphs[0]
        p.text = title
        p.font.name = "Calibri"
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = c_navy
        sb = slide.shapes.add_textbox(Inches(0.6), Inches(0.95), Inches(12.1), Inches(0.38))
        sp = sb.text_frame.paragraphs[0]
        sp.text = subtitle
        sp.font.name = "Calibri"
        sp.font.size = Pt(12)
        sp.font.italic = True
        sp.font.color.rgb = c_muted

    g = fig["golden"]
    b = fig["bands"]
    hd = fig["hubs"]
    fl = fig["falsification"]
    wm = fig["writeup_metrics"]
    n_var = wm["n_variants"]

    # Slide 1: Executive Recommendation & Headline Audit Call
    s1 = prs.slides.add_slide(blank)
    _add_header(
        s1,
        "2027 Specialty Chronic Therapy Persistence Audit: Executive Call",
        "Chesapeake Specialty Pharmacy Network | Circular CSPN-2027-02 | 4,200 Initiated Patients across 7 Maryland Hubs",
    )
    b1 = s1.shapes.add_textbox(Inches(0.6), Inches(1.55), Inches(12.1), Inches(5.3))
    tf1 = b1.text_frame
    tf1.word_wrap = True
    s1_bullets = [
        ("Star Bonus Eligible (>= 76.0%):",
         f"ANNA-BAY ({hd['ANNA-BAY']['true_persist_pct']:.2f}%), FRED-VAL ({hd['FRED-VAL']['true_persist_pct']:.2f}%), "
         f"and SALI-SHR ({hd['SALI-SHR']['true_persist_pct']:.2f}%) | Unweighted Group Mean: {g['A_star_bonus_cohort_mean']:.2f}% "
         f"(band {b['A_star_bonus_cohort_mean'][0]:.2f}% to {b['A_star_bonus_cohort_mean'][1]:.2f}%)."),
        ("Standard Network Tier (62.0% to < 76.0%):",
         f"COLU-COR ({hd['COLU-COR']['true_persist_pct']:.2f}%), ROCK-MET ({hd['ROCK-MET']['true_persist_pct']:.2f}%), "
         f"and BALT-CEN ({hd['BALT-CEN']['true_persist_pct']:.2f}%) | Unweighted Group Mean: {g['A_standard_cohort_mean']:.2f}% "
         f"(band {b['A_standard_cohort_mean'][0]:.2f}% to {b['A_standard_cohort_mean'][1]:.2f}%)."),
        ("Remediation Required (< 62.0%):",
         f"HAGE-WST ({hd['HAGE-WST']['true_persist_pct']:.2f}%, band {b['A_HAGE_WST'][0]:.2f}% to {b['A_HAGE_WST'][1]:.2f}%)."),
        ("Full-Network Biologically Confirmed Persistence:",
         f"{g['A_network_persistence_pct']:.2f}% patient-weighted ({g['A_network_persistent_patients']:,.0f} of 4,200 patients; band "
         f"{b['A_network_persistence_pct'][0]:.2f}% to {b['A_network_persistence_pct'][1]:.2f}%; {n_var}/{n_var} variants agree, 0 straddling bands)."),
        ("Why Raw Claims & Standard Audits Fail:",
         f"Raw claims PDC awards Star Bonus to mail-order ROCK-MET ({fig['routes']['direct']['members']['ROCK-MET']:.2f}%) and "
         f"BALT-CEN ({fig['routes']['direct']['members']['BALT-CEN']:.2f}%) while penalizing ANNA-BAY ({fig['routes']['direct']['members']['ANNA-BAY']:.2f}%) "
         f"and FRED-VAL ({fig['routes']['direct']['members']['FRED-VAL']:.2f}%); composite falsification error {fl['composite_direct']:.2f}x vs 1.00x."),
    ]
    for i, (lead, txt) in enumerate(s1_bullets):
        p = tf1.paragraphs[0] if i == 0 else tf1.add_paragraph()
        p.space_after = Pt(14)
        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(14), True, c_navy
        r2 = p.add_run()
        r2.text = txt
        r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(13.5), c_dark

    # Slide 2: Seven-Hub Clinical Persistence Funnel Table
    s2 = prs.slides.add_slide(blank)
    _add_header(s2, "Seven-Hub Persistence Funnel Reconciliation (C1 + C2 - C3)", f"All figures in % of initiated cohort (520-720 patients/hub, 4,200 total) with {n_var}-variant Cartesian uncertainty ranges")
    tbl = s2.shapes.add_table(9, 8, Inches(0.5), Inches(1.5), Inches(12.3), Inches(5.1)).table
    cols = ["Hub ID (n)", "Raw PDC", "C1 Stock-Flow", "C2 Recovery", "C3 Auto-Refill", "True 12-Mo", "Uncertainty Range", "2027 Tier"]
    for ci, ch in enumerate(cols):
        cell = tbl.cell(0, ci)
        cell.text = ch
        cell.fill.solid()
        cell.fill.fore_color.rgb = c_navy
        p = cell.text_frame.paragraphs[0]
        p.font.name, p.font.size, p.font.bold, p.font.color.rgb = "Calibri", Pt(11), True, RGBColor(0xFF, 0xFF, 0xFF)
    for ri, h in enumerate(hub_order, start=1):
        r = hd[h]
        fid = f"A_{h.replace('-', '_')}"
        vals = [
            f"{h} ({r['n_patients']})", f"{r['raw_claims_c1_pct']:.2f}%", f"{r['c1_stockflow_pct']:.2f}%", f"+{r['c2_reinit_pct']:.2f}%",
            f"-{r['c3_phantom_pct']:.2f}%", f"{r['true_persist_pct']:.2f}%",
            f"{b[fid][0]:.2f}%-{b[fid][1]:.2f}%", r["tier"].replace(" Eligible", "").replace(" Tier", "").replace(" Required", ""),
        ]
        for ci, v in enumerate(vals):
            cell = tbl.cell(ri, ci)
            cell.text = v
            p = cell.text_frame.paragraphs[0]
            p.font.name, p.font.size, p.font.bold = "Calibri", Pt(10.5), (ci in (0, 5))
            p.font.color.rgb = c_dark
    net_vals = ["NETWORK (4,200)", "-", "-", "-", "-", f"{g['A_network_persistence_pct']:.2f}%",
                f"{b['A_network_persistence_pct'][0]:.2f}%-{b['A_network_persistence_pct'][1]:.2f}%", f"{g['A_network_persistent_patients']:,.0f} pts"]
    for ci, v in enumerate(net_vals):
        cell = tbl.cell(8, ci)
        cell.text = v
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(0xD9, 0xE2, 0xF3)
        p = cell.text_frame.paragraphs[0]
        p.font.name, p.font.size, p.font.bold, p.font.color.rgb = "Calibri", Pt(10.5), True, c_navy

    # Slide 3: Three Decisive Clinical Components (C1, C2, C3)
    s3 = prs.slides.add_slide(blank)
    _add_header(s3, "Three Independent Clinical Drivers Separating True Persistence from Claims", "Each component independently decides one Star Bonus hub and passes native-unit 2026 clinical falsification")
    tb3 = s3.shapes.add_textbox(Inches(0.6), Inches(1.55), Inches(12.1), Inches(5.3))
    tf3 = tb3.text_frame
    tf3.word_wrap = True
    c_items = [
        (f"1. Annapolis Bay Stock-Flow Supply (C1 = {g['C1_annapolis_stockflow_pct']:.2f}%, band {b['C1_annapolis_stockflow_pct'][0]:.2f}% to {b['C1_annapolis_stockflow_pct'][1]:.2f}%):",
         f"Replaying daily pill balances across 60/120-tab NDC packs, chronological EHR doses, and inpatient ward stays (excluding 0-day ED observation) lifts ANNA-BAY from {hd['ANNA-BAY']['raw_claims_c1_pct']:.2f}% raw claims to {g['C1_annapolis_stockflow_pct']:.2f}%. Validated by GAP_WORKUP retail trough labs (F1 RMSE {fl['F1_golden_pp']:.2f} pp vs {fl['F1_overlap_pp']:.2f} pp fill-overlap shift)."),
        (f"2. Frederick Valley 180-Day Post-Gap Recovery (C2 = {g['C2_frederick_reinit_pct']:.2f}%, band {b['C2_frederick_reinit_pct'][0]:.2f}% to {b['C2_frederick_reinit_pct'][1]:.2f}%):",
         f"Right-censored Weibull PH survival modeling on verified 60-day physical gaps across nurse-navigator outreach and Tier 1 copay adjusts late-year truncation, recovering {g['C2_frederick_reinit_pct']:.2f}% for FRED-VAL (F2 uncensored 180-day follow-up RMSE {fl['F2_golden_pp']:.2f} pp vs {fl['F2_pooled_pp']:.2f} pp pooled return)."),
        (f"3. Mail-Order vs Salisbury Shore Non-Consumption Spread (C3 Spread = {g['C3_mailorder_phantom_spread_pct']:.2f} pp, band {b['C3_mailorder_phantom_spread_pct'][0]:.2f} to {b['C3_mailorder_phantom_spread_pct'][1]:.2f} pp):",
         f"Network manual trough positivity holds steady at {wm['p_manual_pct']:.2f}%, whereas auto-ship streaks decay sharply by consecutive fill 12, deducting {hd['BALT-CEN']['c3_phantom_pct']:.2f}% at BALT-CEN and {hd['ROCK-MET']['c3_phantom_pct']:.2f}% at ROCK-MET vs {hd['SALI-SHR']['c3_phantom_pct']:.2f}% at SALI-SHR (F3 late-streak RMSE {fl['F3_golden_pp']:.2f} pp vs {fl['F3_flat_pp']:.2f} pp flat lab deduction)."),
    ]
    for i, (lead, txt) in enumerate(c_items):
        p = tf3.paragraphs[0] if i == 0 else tf3.add_paragraph()
        p.space_after = Pt(18)
        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(13.5), True, c_slate
        r2 = p.add_run()
        r2.text = txt
        r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(13), c_dark

    # Slide 4: Native-Unit 2026 Falsification & Variant Robustness
    s4 = prs.slides.add_slide(blank)
    _add_header(
        s4,
        f"Clinical Validation (F1-F3) & {n_var}-Variant Uncertainty Verification",
        f"Composite error index 1.00x vs {fl['composite_rigorous']:.2f}x-{fl['composite_over']:.2f}x on shortcut routes; {n_var}/{n_var} variants & 6/6 perturbations hold exact call",
    )
    tb4 = s4.shapes.add_textbox(Inches(0.6), Inches(1.55), Inches(12.1), Inches(5.3))
    tf4 = tb4.text_frame
    tf4.word_wrap = True
    s4_items = [
        ("F1 Nominal-Gap Retail Trough Lab Positivity:", f"Golden stock-flow replay achieves {fl['F1_golden_pp']:.2f} pp RMSE vs {fl['F1_overlap_pp']:.2f} pp overlap-shifted claims, {fl['F1_ofs_pp']:.2f} pp hospital-only, and {fl['F1_direct_pp']:.2f} pp raw claims."),
        ("F2 Uncensored Full-180-Day Follow-Up Recovery:", f"Right-censored Weibull PH achieves {fl['F2_golden_pp']:.2f} pp RMSE vs {fl['F2_pooled_pp']:.2f} pp pooled return, {fl['F2_ofs_pp']:.2f} pp uncensored hub means, and {fl['F2_direct_pp']:.2f} pp permanent-stop."),
        ("F3 Late-Streak (k >= 8) Auto-Ship Trough Labs:", f"Streak-decay Logistic GLM achieves {fl['F3_golden_pp']:.2f} pp RMSE vs {fl['F3_flat_pp']:.2f} pp flat lab deduction, {fl['F3_ofs_pp']:.2f} pp early-fill lab means, and {fl['F3_direct_pp']:.2f} pp face-value auto-refill."),
        ("Specification & Perturbation Stability:", f"All {n_var} variants (58-62d cutoffs, 0.95-1.00 carryover, 8 survival models including Weibull/Exp/LogLogistic/LogNormal/Cox+Breslow/KM/HubKM/EarlyLogit, and 10 parametric & nonparametric S3 models including Direct fill-12 & Isotonic Regression) and all 6 independent stream perturbations produce 0 hub tier flips (min margin {fig['min_margin_pp']:.2f} pp on {fig['min_margin_hub']})."),
    ]
    for i, (lead, txt) in enumerate(s4_items):
        p = tf4.paragraphs[0] if i == 0 else tf4.add_paragraph()
        p.space_after = Pt(16)
        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(13.5), True, c_navy
        r2 = p.add_run()
        r2.text = txt
        r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(13), c_dark

    # Slide 5: 2027 Payer Star-Rating Governance & Operational Actions
    s5 = prs.slides.add_slide(blank)
    _add_header(s5, "2027 Operational & Quality Action Plan by Hub Tier", "Targeted interventions calibrated to each hub's verified clinical bottleneck")
    tb5 = s5.shapes.add_textbox(Inches(0.6), Inches(1.55), Inches(12.1), Inches(5.3))
    tf5 = tb5.text_frame
    tf5.word_wrap = True
    c3_std_lo = min(hd["COLU-COR"]["c3_phantom_pct"], hd["ROCK-MET"]["c3_phantom_pct"], hd["BALT-CEN"]["c3_phantom_pct"])
    c3_std_hi = max(hd["COLU-COR"]["c3_phantom_pct"], hd["ROCK-MET"]["c3_phantom_pct"], hd["BALT-CEN"]["c3_phantom_pct"])
    s5_items = [
        ("Certify Star Bonus Eligible Hubs:",
         f"Submit ANNA-BAY ({hd['ANNA-BAY']['true_persist_pct']:.2f}%), FRED-VAL ({hd['FRED-VAL']['true_persist_pct']:.2f}%), and SALI-SHR ({hd['SALI-SHR']['true_persist_pct']:.2f}%) with EHR/inpatient stock-flow and trough-lab audit trail for 2027 Payer Star Bonus payouts."),
        ("Audit Mail-Order Auto-Refill Confirmation (COLU-COR, ROCK-MET, BALT-CEN):",
         f"Deploy active patient consumption check-ins and periodic trough confirmation beyond fill #4 to curb silent auto-ship non-consumption (currently {c3_std_lo:.2f}% to {c3_std_hi:.2f}% at consecutive fill 12)."),
        (f"Remediate Hagerstown West (HAGE-WST, {hd['HAGE-WST']['true_persist_pct']:.2f}%):",
         f"Expand nurse-navigator outreach (currently {hd['HAGE-WST']['outreach_pct']:.1f}% of verified gap spells) and introduce Tier 3 copay assistance to lift continuous supply and post-gap recovery above the 62.0% floor."),
    ]
    for i, (lead, txt) in enumerate(s5_items):
        p = tf5.paragraphs[0] if i == 0 else tf5.add_paragraph()
        p.space_after = Pt(18)
        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(14), True, c_navy
        r2 = p.add_run()
        r2.text = txt
        r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(13.5), c_dark

    out_pptx = os.path.join(GOLDEN_DIR, PPTX_NAME)
    prs.save(out_pptx)
    return out_pptx


def build_golden():
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    with open(FIGURES_PATH, encoding="utf-8") as f:
        fig = json.load(f)
    hub_order = sorted(core.HUBS, key=lambda h: fig["hubs"][h]["true_persist_pct"], reverse=True)

    _write_csv(fig, hub_order)
    out_xlsx = _write_xlsx(fig, hub_order)
    out_pptx = _write_pptx(fig, hub_order)

    postprocess.normalize_ooxml(
        out_xlsx, "Michael Santos", "Stacey Clark",
        "2027-01-20T15:10:00Z", "2027-01-21T15:18:24Z",
        excel=True, company=pack.ORG,
    )
    postprocess.normalize_pptx(
        out_pptx, "Michael Santos", "Stacey Clark",
        "2027-01-20T17:30:00Z", "2027-01-21T16:05:42Z",
        title="Chesapeake 2027 Specialty Chronic Therapy Persistence Audit Briefing",
        company=pack.ORG, revision=4, total_time=64,
    )
    est = dt.timezone(dt.timedelta(hours=-5))
    postprocess.own_mtimes(GOLDEN_DIR, {
        CSV_NAME: dt.datetime(2027, 1, 21, 9, 45, 10, tzinfo=est),
        XLSX_NAME: dt.datetime(2027, 1, 21, 10, 18, 24, tzinfo=est),
        PPTX_NAME: dt.datetime(2027, 1, 21, 11, 5, 42, tzinfo=est),
    })
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="America/New_York")
    print(f"Built CSV, PPTX, XLSX in {GOLDEN_DIR} and zipped {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_golden()
