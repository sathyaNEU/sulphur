#!/usr/bin/env python3
"""Build golden/laurentian_buyout_valuation_fy28.xlsx strictly from figures.json,
scrub via postprocess.py (0 FAIL / 0 WARN on audit_containers.py), verify zero formula errors
via LibreOffice Calc recalculation, and cut golden.zip.
"""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core  # noqa: E402
import world  # noqa: E402

WRITERS_DIR = os.path.join(world.REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS_DIR not in sys.path:
    sys.path.insert(0, WRITERS_DIR)

import postprocess  # noqa: E402

# Display order across main valuation tables: descending by Net Economic Contribution
RANKED_PORTFOLIOS = ("CORE_DISC", "MED_EQUIP", "TRANS_FRT", "INDL_CONF", "FOOD_DIST", "CHEM_PROC")


def _floor2(v):
    return math.floor(v * 100.0 + 1e-9) / 100.0


def _ceil2(v):
    return math.ceil(v * 100.0 - 1e-9) / 100.0


def _add_bar_chart(ws, title, y_title, cat_ref, data_ref, anchor, width=18.5, height=9.5, grouping="clustered"):
    ch = BarChart()
    ch.type = "col"
    ch.style = 2
    ch.grouping = grouping
    ch.title = title
    ch.y_axis.title = y_title
    ch.y_axis.majorGridlines = openpyxl.chart.axis.ChartLines()
    ch.add_data(data_ref, titles_from_data=True)
    ch.set_categories(cat_ref)
    ch.legend.position = "b"
    ch.width = width
    ch.height = height
    # Custom muted banking palette (avoid library stock bright blue/orange defaults)
    palette = ["1B365D", "5B7C99", "A84A32", "6B7280"]
    for idx, s in enumerate(ch.series):
        s.graphicalProperties.solidFill = palette[idx % len(palette)]
    ws.add_chart(ch, anchor)


def build_golden_workbook(figs, out_path):
    wb = openpyxl.Workbook()

    # Cohesive institutional Canadian banking palette (deep slate navy, pale ice, warm highlight)
    fill_navy = PatternFill("solid", fgColor="1B365D")
    fill_subhdr = PatternFill("solid", fgColor="D9E4EC")
    fill_zebra = PatternFill("solid", fgColor="F5F8FA")
    fill_white = PatternFill("solid", fgColor="FFFFFF")
    fill_win = PatternFill("solid", fgColor="E6F4EA")
    fill_pass = PatternFill("solid", fgColor="FEF7E0")

    thin = Side(style="thin", color="CBD5E0")
    med_navy = Side(style="medium", color="1B365D")
    dbl_bottom = Side(style="double", color="1B365D")
    b_cell = Border(left=thin, right=thin, top=thin, bottom=thin)
    b_hdr = Border(left=thin, right=thin, top=med_navy, bottom=med_navy)
    b_tot = Border(left=thin, right=thin, top=thin, bottom=dbl_bottom)

    f_title = Font(name="Calibri", size=13, bold=True, color="1B365D")
    f_call = Font(name="Calibri", size=10.5, bold=True, color="135232")
    f_sub = Font(name="Calibri", size=9.5, italic=True, color="4A5568")
    f_sec = Font(name="Calibri", size=10.5, bold=True, color="1B365D")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_cell = Font(name="Calibri", size=10, color="1A202C")
    f_bold = Font(name="Calibri", size=10, bold=True, color="1A202C")
    f_win = Font(name="Calibri", size=10, bold=True, color="135232")

    def write_header_row(ws, row_idx, headers, center_from=3):
        for j, h in enumerate(headers, start=1):
            c = ws.cell(row=row_idx, column=j, value=h)
            c.font = f_hdr
            c.fill = fill_navy
            c.border = b_hdr
            c.alignment = Alignment(horizontal="center" if j >= center_from else "left", vertical="center", wrap_text=True)
        ws.row_dimensions[row_idx].height = 28

    def set_widths(ws, widths):
        for j, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(j)].width = w

    # =========================================================================
    # TAB 1: Buyout Call
    # =========================================================================
    ws1 = wb.active
    ws1.title = "Buyout Call"
    ws1.views.sheetView[0].showGridLines = True

    ws1["A1"] = "Laurentian Commercial Factoring Inc. - FY2027/28 Portfolio Buyout Valuation"
    ws1["A1"].font = f_title
    ws1["A2"] = (
        "Recommendation: Acquire Core Invoice Discounting and reject Medical & Lab Supply Receivables, "
        "Freight & Fleet Logistics Factoring, Industrial Supply-Chain Confirming, Agri-Food Wholesale Factoring, "
        "Specialty Chemical Trade Factoring, and Pass."
    )
    ws1["A2"].font = f_call
    ws1["A3"] = (
        "Evaluation Window: FY2027/28 (1 July 2027 to 30 June 2028) | Archive Close: 30 April 2027 | "
        "Currency: CAD millions (full floating-point precision, rounded to two decimals at display)."
    )
    ws1["A3"].font = f_sub

    write_header_row(ws1, 5, [
        "Portfolio Code",
        "Candidate Buyout Structure",
        "Net Collectible Fee Yield (CAD M)",
        "Funded Carrying Charge (CAD M)",
        "Expected Retained Stop-Loss ECL (CAD M)",
        "Fixed Acq. Amortization (CAD M)",
        "Net Economic Contribution (CAD M)",
        "Clearance vs CAD 5.00M Hurdle (CAD M)",
        "Mandate Decision",
    ], center_from=3)

    for idx, p in enumerate(RANKED_PORTFOLIOS):
        r = 6 + idx
        is_win = (p == "CORE_DISC")
        fill = fill_win if is_win else (fill_zebra if idx % 2 == 1 else fill_white)
        font_r = f_win if is_win else f_cell
        ws1.cell(row=r, column=1, value=p).font = f_win if is_win else f_bold
        ws1.cell(row=r, column=2, value=world.PORTFOLIO_LABELS[p]).font = font_r
        ws1.cell(row=r, column=3, value=f"='Lockbox Dilution Yield'!I{r}")
        ws1.cell(row=r, column=4, value=f"='Anchor Contagion Carry'!K{r}")
        ws1.cell(row=r, column=5, value=f"='Stop-Loss Tranche ECL'!K{r}")
        ws1.cell(row=r, column=6, value=world.FIXED_ACQ_AMORT[p])
        ws1.cell(row=r, column=7, value=f"=C{r}-D{r}-E{r}-F{r}")
        ws1.cell(row=r, column=8, value=f"=G{r}-$G$12")
        ws1.cell(row=r, column=9, value=f'=IF(AND(G{r}=MAX($G$6:$G$11),G{r}>$G$12),"Acquire","Reject")')
        for j in range(1, 10):
            c = ws1.cell(row=r, column=j)
            c.fill = fill
            c.border = b_cell
            if j >= 3 and j <= 8:
                c.font = f_win if is_win else (f_bold if j == 7 else f_cell)
                c.number_format = "#,##0.00;(#,##0.00);0.00"
                c.alignment = Alignment(horizontal="right", vertical="center")
            elif j == 9:
                c.font = f_win if is_win else f_cell
                c.alignment = Alignment(horizontal="center", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
        ws1.row_dimensions[r].height = 20

    # Row 12: Hurdle / Pass benchmark
    ws1.cell(row=12, column=1, value="PASS")
    ws1.cell(row=12, column=2, value="Pass (Minimum Mandate Hurdle)")
    ws1.cell(row=12, column=3, value=0.0)
    ws1.cell(row=12, column=4, value=0.0)
    ws1.cell(row=12, column=5, value=0.0)
    ws1.cell(row=12, column=6, value=0.0)
    ws1.cell(row=12, column=7, value=world.HURDLE_CAD_M)
    ws1.cell(row=12, column=8, value="=G12-$G$12")
    ws1.cell(row=12, column=9, value='=IF(MAX($G$6:$G$11)>$G$12,"Reject","Pass")')
    for j in range(1, 10):
        c = ws1.cell(row=12, column=j)
        c.fill = fill_pass
        c.border = b_tot
        c.font = f_bold
        if 3 <= j <= 8:
            c.number_format = "#,##0.00;(#,##0.00);0.00"
            c.alignment = Alignment(horizontal="right", vertical="center")
        elif j == 9:
            c.alignment = Alignment(horizontal="center", vertical="center")
    ws1.row_dimensions[12].height = 21

    # Mandate Control Summary (Rows 14-18)
    ws1["A14"] = "Mandate Clearance & Specification Stability Summary"
    ws1["A14"].font = f_sec
    controls = [
        ("Winning Net Economic Contribution (CAD M)", "=G6", "#,##0.00"),
        ("Clearance Above CAD 5.00M Hurdle (CAD M)", "=G6-G12", "#,##0.00"),
        ("Clearance Above Runner-Up Portfolio (CAD M)", "=G6-G7", "#,##0.00"),
        ("Worst-Case 960-Variant Cartesian Half-Spread (CAD M)", "=MAX('Robustness & Rivals'!F6:F11)", "#,##0.00"),
        ("Clearance-to-Spread Multiple (x)", "=C16/C18", "0.00\"x\""),
    ]
    for i, (lbl, fml, fmt) in enumerate(controls):
        rr = 15 + i
        ws1.cell(row=rr, column=1, value=lbl).font = f_bold if i in (0, 1, 4) else f_cell
        ws1.cell(row=rr, column=1).fill = fill_subhdr if i == 0 else fill_white
        ws1.cell(row=rr, column=1).border = b_cell
        c_val = ws1.cell(row=rr, column=3, value=fml)
        c_val.font = f_bold
        c_val.number_format = fmt
        c_val.alignment = Alignment(horizontal="right", vertical="center")
        c_val.fill = fill_subhdr if i == 0 else fill_white
        c_val.border = b_cell

    ws1["A21"] = (
        "Notes: Net Economic Contribution follows Term Sheet Section 2.2 (Fee Yield - Carrying Charge - Retained ECL - Fixed Acq. Amort.). "
        "All 960 Cartesian model variants (10 lockbox x 12 anchor-lag x 8 stop-loss) and all six +/-10% parameter perturbations retain Core Invoice Discounting."
    )
    ws1["A21"].font = f_sub

    _add_bar_chart(
        ws1,
        "FY2027/28 Net Economic Contribution vs CAD 5.00M Hurdle (CAD M)",
        "CAD Millions",
        Reference(ws1, min_col=1, min_row=6, max_row=12),
        Reference(ws1, min_col=7, min_row=5, max_row=12),
        "E14",
        width=18.0,
        height=9.8,
    )
    set_widths(ws1, [18, 36, 18, 18, 20, 18, 20, 20, 15])
    ws1.freeze_panes = "A6"

    # =========================================================================
    # TAB 2: Lockbox Dilution Yield (Step 1 + Desk Reconciliation + F1)
    # =========================================================================
    ws2 = wb.create_sheet("Lockbox Dilution Yield")
    ws2.views.sheetView[0].showGridLines = True

    ws2["A1"] = "Core Invoice Discounting Holds Silent Credit Dilution to 0.13% Against 0.79%-0.87% on High-Dilution Books"
    ws2["A1"].font = f_title
    ws2["A2"] = (
        "Sources: factoring_fee_ledger.csv (2,592 POSTED seller-months), bank_lockbox_clearings.csv (26,242 CLEARED wires across 12 desks), "
        "seller_reserve_settlements.csv (2,592 SETTLED reserve statements), fy28_portfolio_turnover_plan.csv."
    )
    ws2["A2"].font = f_sub

    write_header_row(ws2, 5, [
        "Portfolio Code", "Portfolio Name", "FY28 Turnover (CAD M)", "Gross Fee Rate",
        "Gross Fee Revenue (CAD M)", "Logged ERP Dispute Rate", "Silent Dilution Rate (WLS)",
        "Net Fee Rate", "Net Collectible Fee Yield (CAD M)", "Band Low (CAD M)",
        "Band High (CAD M)", "ERP-Only Shortcut (CAD M)", "Unnetted Lockbox (CAD M)",
    ], center_from=3)

    for idx, p in enumerate(RANKED_PORTFOLIOS):
        r = 6 + idx
        c1 = core.S1_TRUE[p]
        logged_rt = figs["step1_params"]["obs_logged_pct"][p] / 100.0
        delta_rt = figs["step1_params"]["delta_silent_pct"][p] / 100.0
        b_lo, b_hi = figs["step1_bands"][p]
        erp_v = figs["step1_routes"]["erp_only"][p]
        raw_v = figs["step1_routes"]["raw_unnetted_lockbox"][p]
        fill = fill_win if p == "CORE_DISC" else (fill_zebra if idx % 2 == 1 else fill_white)

        vals = [
            p, world.PORTFOLIO_LABELS[p], c1["fy28_turnover_cad_m"], c1["gross_fee_rate"],
            f"=C{r}*D{r}", logged_rt, delta_rt, f"=D{r}-F{r}-G{r}", f"=C{r}*H{r}",
            _floor2(b_lo), _ceil2(b_hi), erp_v, raw_v,
        ]
        fmts = {
            3: "#,##0.00", 4: "0.00%", 5: "#,##0.00", 6: "0.000%", 7: "0.000%",
            8: "0.000%", 9: "#,##0.00", 10: "#,##0.00", 11: "#,##0.00", 12: "#,##0.00", 13: "#,##0.00",
        }
        for j, val in enumerate(vals, start=1):
            c = ws2.cell(row=r, column=j, value=val)
            c.fill = fill
            c.border = b_cell
            c.font = f_bold if j in (1, 9) else f_cell
            if j in fmts:
                c.number_format = fmts[j]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
        ws2.row_dimensions[r].height = 20

    # Desk-level summary table (Rows 14-26)
    ws2["A13"] = "12 Commingled Regional Lockbox Desks: Raw Cash Gap Cancellation vs Net Factor-Borne Dilution (May 2021 to Apr 2027)"
    ws2["A13"].font = f_sec
    write_header_row(ws2, 14, [
        "Lockbox Desk", "Commingled Portfolios", "72m Gross Face (CAD M)",
        "Raw Unlogged Gap (%)", "Seller Trade Rebates (%)", "Net Factor-Borne Dilution (%)",
    ], center_from=3)
    for i, drow in enumerate(figs["desk_summary"]):
        r = 15 + i
        fill = fill_zebra if i % 2 == 1 else fill_white
        vals = [
            drow["desk_id"], drow["portfolios"], drow["gross_face_cad_m"],
            drow["raw_gap_pct"] / 100.0, drow["rebate_pct"] / 100.0, f"=D{r}-E{r}",
        ]
        for j, val in enumerate(vals, start=1):
            c = ws2.cell(row=r, column=j, value=val)
            c.fill = fill
            c.border = b_cell
            c.font = f_bold if j == 1 else f_cell
            if j == 3:
                c.number_format = "#,##0.00"
                c.alignment = Alignment(horizontal="right", vertical="center")
            elif j >= 4:
                c.number_format = "0.000%"
                c.alignment = Alignment(horizontal="right", vertical="center")
        ws2.row_dimensions[r].height = 19

    # Held-out F1 validation table (Rows 29-34)
    ws2["A28"] = "Held-Out 18-Month Desk-Month Net Dilution Validation (Nov 2025 to Apr 2027, 216 Desk-Months)"
    ws2["A28"].font = f_sec
    write_header_row(ws2, 29, ["Specification", "Held-Out MAE (pct pts)", "Error Multiple vs WLS"], center_from=2)
    f1_rows = [
        ("WLS Share Deconvolution (Selected)", figs["falsification"]["f1_golden"]),
        ("Pro-Rata Desk Average Split", figs["falsification"]["f1_rivals"]["prorata_desk"]),
        ("Pooled Aggregate Net Dilution Rate", figs["falsification"]["f1_rivals"]["pooled_net_dilution"]),
        ("Unnetted Raw Lockbox Deconvolution", figs["falsification"]["f1_rivals"]["raw_unnetted_lockbox"]),
        ("ERP-Only Disputes (delta = 0)", figs["falsification"]["f1_rivals"]["erp_only"]),
    ]
    for i, (lbl, mae) in enumerate(f1_rows):
        r = 30 + i
        fill = fill_win if i == 0 else (fill_zebra if i % 2 == 1 else fill_white)
        ws2.cell(row=r, column=1, value=lbl).font = f_win if i == 0 else f_cell
        ws2.cell(row=r, column=2, value=mae).number_format = "0.0000"
        ws2.cell(row=r, column=3, value=f"=B{r}/$B$30").number_format = "0.0\"x\""
        for j in range(1, 4):
            c = ws2.cell(row=r, column=j)
            c.fill = fill
            c.border = b_cell
            if j >= 2:
                c.font = f_win if i == 0 else f_cell
                c.alignment = Alignment(horizontal="right", vertical="center")

    _add_bar_chart(
        ws2,
        "FY2027/28 Net Collectible Fee Yield by Portfolio (CAD M)",
        "CAD Millions",
        Reference(ws2, min_col=1, min_row=6, max_row=11),
        Reference(ws2, min_col=9, min_row=5, max_row=11),
        "H14",
        width=18.0,
        height=9.8,
    )
    set_widths(ws2, [16, 34, 18, 14, 18, 16, 17, 13, 19, 15, 15, 18, 18])
    ws2.freeze_panes = "A6"

    # =========================================================================
    # TAB 3: Anchor Contagion Carry (Step 2 + 18 Anchors + F2)
    # =========================================================================
    ws3 = wb.create_sheet("Anchor Contagion Carry")
    ws3.views.sheetView[0].showGridLines = True

    ws3["A1"] = "Lagged Tier-1 Corporate Refinancing Walls Lift Medical & Lab Supply Carrying Charge to CAD 46.84M"
    ws3["A1"].font = f_title
    ws3["A2"] = (
        "Sources: portfolio_funding_carry_monthly.csv (3,456 FINAL facility-months), canadian_anchor_buyer_credit_monitor.csv "
        "(18 corporates x 110 months), fy28_buyout_funding_schedules.csv (locked 3.80% CORRA)."
    )
    ws3["A2"].font = f_sub

    write_header_row(ws3, 5, [
        "Portfolio Code", "Portfolio Name", "Contracted FY28 EAD (CAD M)", "Locked CORRA (%)",
        "Identified Leaders & Lag", "Fitted Intercept (bps)", "Leader Slopes (bps/idx)",
        "Projected FY28 Spread (bps)", "Projected Spread (%)", "All-In Rate",
        "FY28 Funded Carrying Charge (CAD M)", "Band Low (CAD M)", "Band High (CAD M)",
        "Historical Mean Shortcut (CAD M)", "Lag-0 Ridge Shortcut (CAD M)",
    ], center_from=3)

    for idx, p in enumerate(RANKED_PORTFOLIOS):
        r = 6 + idx
        c2 = core.S2_TRUE[p]
        fd = figs["step2_params"][p]
        l_str = ", ".join(f"{x['anchor_id']} (lag {x['lag_months']}m)" for x in fd["leaders"])
        b_str = ", ".join(f"{x['beta_bps']:.1f}" for x in fd["leaders"])
        b_lo, b_hi = figs["step2_bands"][p]
        fill = fill_win if p == "CORE_DISC" else (fill_zebra if idx % 2 == 1 else fill_white)

        vals = [
            p, world.PORTFOLIO_LABELS[p], c2["funded_ead_cad_m"], world.FY28_CORRA_PCT,
            l_str, fd["intercept_bps"], b_str, fd["projected_spread_bps"],
            f"=H{r}/100", f"=(D{r}+I{r})/100", f"=C{r}*J{r}",
            _floor2(b_lo), _ceil2(b_hi),
            figs["step2_routes"]["hist_mean"][p], figs["step2_routes"]["lag0_ridge"][p],
        ]
        fmts = {
            3: "#,##0.00", 4: "0.00", 6: "0.0", 8: "0.0", 9: "0.00", 10: "0.00%",
            11: "#,##0.00", 12: "#,##0.00", 13: "#,##0.00", 14: "#,##0.00", 15: "#,##0.00",
        }
        for j, val in enumerate(vals, start=1):
            c = ws3.cell(row=r, column=j, value=val)
            c.fill = fill
            c.border = b_cell
            c.font = f_bold if j in (1, 11) else f_cell
            if j in fmts:
                c.number_format = fmts[j]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
        ws3.row_dimensions[r].height = 20

    # 18 Tier-1 Anchor Buyer support table (Rows 14-32)
    ws3["A13"] = "18 Tier-1 Canadian Corporate Anchor Buyers: Historical Range vs Scheduled FY2027/28 Refinancing-Wall Stress"
    ws3["A13"].font = f_sec
    write_header_row(ws3, 14, [
        "Anchor ID", "Corporate Anchor Entity", "Hist Mean (96m)", "Hist Min",
        "Hist Max", "Fwd Mean (14m)", "FY28 Mean (12m)", "Inside Hist Support",
    ], center_from=3)
    for i, arow in enumerate(figs["anchor_summary"]):
        r = 15 + i
        fill = fill_zebra if i % 2 == 1 else fill_white
        vals = [
            arow["anchor_id"], arow["anchor_name"], arow["hist_mean"], arow["hist_min"],
            arow["hist_max"], arow["fwd_mean"], arow["fy28_mean"],
            f'=IF(AND(G{r}>=D{r},G{r}<=E{r}),"Yes","No")',
        ]
        for j, val in enumerate(vals, start=1):
            c = ws3.cell(row=r, column=j, value=val)
            c.fill = fill
            c.border = b_cell
            c.font = f_bold if j == 1 else f_cell
            if 3 <= j <= 7:
                c.number_format = "0.00"
                c.alignment = Alignment(horizontal="right", vertical="center")
            elif j == 8:
                c.alignment = Alignment(horizontal="center", vertical="center")
        ws3.row_dimensions[r].height = 18

    # Held-out F2 validation table (Rows 35-41)
    ws3["A34"] = (
        f"Held-Out 24-Month Funding Spread Validation (May 2025 to Apr 2027; Lag-0 Median |r| = "
        f"{figs['falsification']['f2_lag0_med_abs_r']:.3f}, Max |r| = {figs['falsification']['f2_lag0_max_abs_r']:.3f})"
    )
    ws3["A34"].font = f_sec
    write_header_row(ws3, 35, ["Specification", "Held-Out Spread MAE (pct pts)", "Error Multiple vs Multi-Lag OLS"], center_from=2)
    f2_rows = [
        ("Bonferroni Multi-Lag (1-3m) OLS (Selected)", figs["falsification"]["f2_golden"]),
        ("Top-1 Anchor Buyer Only", figs["falsification"]["f2_rivals"]["top1_buyer"]),
        ("Lag-1-Only Screening", figs["falsification"]["f2_rivals"]["lag1_only"]),
        ("Aggregate 18-Buyer Index (Lags 0-3)", figs["falsification"]["f2_rivals"]["agg_index_lags"]),
        ("Historical Portfolio Mean Spread", figs["falsification"]["f2_rivals"]["hist_mean"]),
        ("Contemporaneous Lag-0 Ridge Regression", figs["falsification"]["f2_rivals"]["lag0_ridge"]),
    ]
    for i, (lbl, mae) in enumerate(f2_rows):
        r = 36 + i
        fill = fill_win if i == 0 else (fill_zebra if i % 2 == 1 else fill_white)
        ws3.cell(row=r, column=1, value=lbl).font = f_win if i == 0 else f_cell
        ws3.cell(row=r, column=2, value=mae).number_format = "0.0000"
        ws3.cell(row=r, column=3, value=f"=B{r}/$B$36").number_format = "0.0\"x\""
        for j in range(1, 4):
            c = ws3.cell(row=r, column=j)
            c.fill = fill
            c.border = b_cell
            if j >= 2:
                c.font = f_win if i == 0 else f_cell
                c.alignment = Alignment(horizontal="right", vertical="center")

    _add_bar_chart(
        ws3,
        "FY2027/28 Funded Carrying Charge by Portfolio (CAD M)",
        "CAD Millions",
        Reference(ws3, min_col=1, min_row=6, max_row=11),
        Reference(ws3, min_col=11, min_row=5, max_row=11),
        "J14",
        width=18.5,
        height=10.0,
    )
    set_widths(ws3, [15, 34, 17, 13, 30, 15, 16, 17, 14, 12, 19, 15, 15, 18, 18])
    ws3.freeze_panes = "A6"

    # =========================================================================
    # TAB 4: Stop-Loss Tranche ECL (Step 3 + Pool Dispersion + F3)
    # =========================================================================
    ws4 = wb.create_sheet("Stop-Loss Tranche ECL")
    ws4.views.sheetView[0].showGridLines = True

    ws4["A1"] = "Systematic Pool Dispersion Cuts Core Invoice Discounting Retained ECL to CAD 20.51M Under Stop-Loss Concavity"
    ws4["A1"].font = f_title
    ws4["A2"] = (
        "Sources: obligor_loss_records.csv (62,850 SETTLED obligor-quarters across 14,400 pool-quarters, Q1 2021 to Q1 2027), "
        "fy28_tranche_treaty_terms.csv (5.90% deductible)."
    )
    ws4["A2"].font = f_sub

    write_header_row(ws4, 5, [
        "Portfolio Code", "Portfolio Name", "Annual Insured Exposure (CAD M)", "Tranche Block Size (m)",
        "Stop-Loss Deductible", "Grand Mean Loss (mu)", "Systematic SD (tau)", "Idiosyncratic SD (se)",
        "Rescaled Tranche SD", "Expected Retained Rate", "FY28 Expected Retained ECL (CAD M)",
        "Band Low (CAD M)", "Band High (CAD M)", "i.i.d. CLT Shortcut (CAD M)", "Pool Stitching Shortcut (CAD M)",
    ], center_from=3)

    for idx, p in enumerate(RANKED_PORTFOLIOS):
        r = 6 + idx
        c3 = core.S3_TRUE[p]
        fp = figs["step3_params"][p]
        b_lo, b_hi = figs["step3_bands"][p]
        fill = fill_win if p == "CORE_DISC" else (fill_zebra if idx % 2 == 1 else fill_white)

        vals = [
            p, world.PORTFOLIO_LABELS[p], c3["E_annual"], int(c3["m_fy28"]), c3["D"],
            fp["mu"], fp["tau"], fp["se"], f"=SQRT(G{r}^2+H{r}^2/D{r})",
            fp["retained_rate"], f"=C{r}*J{r}",
            _floor2(b_lo), _ceil2(b_hi),
            figs["step3_routes"]["clt_iid"][p], figs["step3_routes"]["pool_stitching"][p],
        ]
        fmts = {
            3: "#,##0.00", 4: "#,##0", 5: "0.00%", 6: "0.0000", 7: "0.0000", 8: "0.0000",
            9: "0.0000", 10: "0.0000", 11: "#,##0.00", 12: "#,##0.00", 13: "#,##0.00",
            14: "#,##0.00", 15: "#,##0.00",
        }
        for j, val in enumerate(vals, start=1):
            c = ws4.cell(row=r, column=j, value=val)
            c.fill = fill
            c.border = b_cell
            c.font = f_bold if j in (1, 11) else f_cell
            if j in fmts:
                c.number_format = fmts[j]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
        ws4.row_dimensions[r].height = 20

    # CORE_DISC Pool-Size Variance Decay Table (Rows 14-20)
    ws4["A13"] = "Core Invoice Discounting: Empirical Pool-Mean SD vs ANOVA Dispersion Law sqrt(tau^2 + se^2 / v)"
    ws4["A13"].font = f_sec
    write_header_row(ws4, 14, [
        "Support Size (v Obligors)", "Empirical Pool-Mean SD", "ANOVA Predicted SD", "Absolute Error",
    ], center_from=1)
    for i, srow in enumerate(figs["step3_scaling_table"]["CORE_DISC"]):
        r = 15 + i
        fill = fill_zebra if i % 2 == 1 else fill_white
        ws4.cell(row=r, column=1, value=srow["v"]).number_format = "#,##0"
        ws4.cell(row=r, column=2, value=srow["empirical_sd"]).number_format = "0.00000"
        ws4.cell(row=r, column=3, value=srow["anova_pred_sd"]).number_format = "0.00000"
        ws4.cell(row=r, column=4, value=f"=ABS(C{r}-B{r})").number_format = "0.00000"
        for j in range(1, 5):
            c = ws4.cell(row=r, column=j)
            c.fill = fill
            c.border = b_cell
            c.font = f_cell
            c.alignment = Alignment(horizontal="right", vertical="center")

    # Held-out F3 validation table (Rows 23-28)
    ws4["A22"] = "Held-Out v=8 Single-Pool SD Validation (Trained Strictly on Pool Sizes v <= 6)"
    ws4["A22"].font = f_sec
    write_header_row(ws4, 23, [
        "Specification", "6-Portfolio Mean SD MAE", "Error Multiple vs ANOVA", "CORE_DISC v=8 SD Error",
    ], center_from=2)
    f3_rows = [
        ("Portfolio-Specific ANOVA Variance Components (Selected)", figs["falsification"]["f3_golden"], figs["falsification"]["f3_core_detail"]["golden"]),
        ("Pooled Global Variance Components", figs["falsification"]["f3_rivals"]["pooled_vc"], None),
        ("Quarter-Stratified Independent Pool Stitching", figs["falsification"]["f3_rivals"]["pool_stitching"], figs["falsification"]["f3_core_detail"]["pool_stitching"]),
        ("i.i.d. Central Limit Theorem (Var / m)", figs["falsification"]["f3_rivals"]["clt_iid"], figs["falsification"]["f3_core_detail"]["clt_iid"]),
        ("Unrescaled Small-Pool Dispersion", figs["falsification"]["f3_rivals"]["unrescaled_pq"], None),
    ]
    for i, (lbl, mae, core_err) in enumerate(f3_rows):
        r = 24 + i
        fill = fill_win if i == 0 else (fill_zebra if i % 2 == 1 else fill_white)
        ws4.cell(row=r, column=1, value=lbl).font = f_win if i == 0 else f_cell
        ws4.cell(row=r, column=2, value=mae).number_format = "0.00000"
        ws4.cell(row=r, column=3, value=f"=B{r}/$B$24").number_format = "0.0\"x\""
        ws4.cell(row=r, column=4, value=core_err if core_err is not None else "n/a")
        if core_err is not None:
            ws4.cell(row=r, column=4).number_format = "0.00000"
        for j in range(1, 5):
            c = ws4.cell(row=r, column=j)
            c.fill = fill
            c.border = b_cell
            if j >= 2:
                c.font = f_win if i == 0 else f_cell
                c.alignment = Alignment(horizontal="right", vertical="center")

    _add_bar_chart(
        ws4,
        "FY2027/28 Expected Retained Stop-Loss ECL by Portfolio (CAD M)",
        "CAD Millions",
        Reference(ws4, min_col=1, min_row=6, max_row=11),
        Reference(ws4, min_col=11, min_row=5, max_row=11),
        "G14",
        width=18.5,
        height=10.0,
    )
    set_widths(ws4, [16, 34, 18, 16, 15, 14, 14, 14, 15, 16, 20, 15, 15, 18, 19])
    ws4.freeze_panes = "A6"

    # =========================================================================
    # TAB 5: Robustness & Rivals (960 Cartesian Envelope + Rival Routes + Forcing)
    # =========================================================================
    ws5 = wb.create_sheet("Robustness & Rivals")
    ws5.views.sheetView[0].showGridLines = True

    ws5["A1"] = "All 960 Unbiased Model Combinations and All Six +/-10% Parameter Perturbations Select Core Invoice Discounting"
    ws5["A1"].font = f_title
    ws5["A2"] = (
        "Cartesian battery crosses 10 Step 1 deconvolution specs x 12 Step 2 multi-lag discovery specs x 8 Step 3 variance-component "
        "change-of-support specs (0/960 call flips). Rival routes show how each shortcut flips the buyout call."
    )
    ws5["A2"].font = f_sub

    ws5["A4"] = "Table A. 960-Variant Cartesian Net Economic Contribution Envelope (CAD M)"
    ws5["A4"].font = f_sec
    write_header_row(ws5, 5, [
        "Portfolio Code", "Portfolio Name", "Golden NEC (CAD M)", "960-Variant Min (CAD M)",
        "960-Variant Max (CAD M)", "Max Half-Spread (CAD M)", "Call Flips (out of 960)",
    ], center_from=3)
    for idx, p in enumerate(RANKED_PORTFOLIOS):
        r = 6 + idx
        cs = figs["cartesian_summary"][p]
        fill = fill_win if p == "CORE_DISC" else (fill_zebra if idx % 2 == 1 else fill_white)
        vals = [p, world.PORTFOLIO_LABELS[p], cs["golden"], cs["min"], cs["max"], f"=MAX(ABS(E{r}-C{r}),ABS(D{r}-C{r}))", 0]
        for j, val in enumerate(vals, start=1):
            c = ws5.cell(row=r, column=j, value=val)
            c.fill = fill
            c.border = b_cell
            c.font = f_bold if j in (1, 3) else f_cell
            if 3 <= j <= 6:
                c.number_format = "#,##0.00;(#,##0.00);0.00"
                c.alignment = Alignment(horizontal="right", vertical="center")
            elif j == 7:
                c.number_format = "#,##0"
                c.alignment = Alignment(horizontal="right", vertical="center")

    # Table B: Rival and Drop Route Comparison Matrix (Rows 14-30)
    ws5["A14"] = "Table B. Alternative Analytical Routes, Single/Pair Drops, and Shortcut Comparisons (Net Economic Contribution, CAD M)"
    ws5["A14"].font = f_sec
    write_header_row(ws5, 15, [
        "Route / Scenario", "CORE_DISC", "MED_EQUIP", "TRANS_FRT", "INDL_CONF", "FOOD_DIST", "CHEM_PROC", "PASS", "Selected Call",
    ], center_from=2)
    route_rows = [
        ("Golden (WLS + Multi-Lag OLS + ANOVA-Gamma)", figs["routes_nc"]["golden"]),
        ("Drop Step 1 Alone (ERP-Only Disputes)", figs["lattice_nc"]["S1"]),
        ("Drop Step 2 Alone (Historical Mean Spreads)", figs["lattice_nc"]["S2"]),
        ("Drop Step 3 Alone (i.i.d. CLT Scaling)", figs["lattice_nc"]["S3"]),
        ("Drop Step 1 + Step 2", figs["lattice_nc"]["S1+S2"]),
        ("Drop Step 1 + Step 3", figs["lattice_nc"]["S1+S3"]),
        ("Drop Step 2 + Step 3", figs["lattice_nc"]["S2+S3"]),
        ("Step 1 Unnetted Raw Lockbox Alone", figs["standalone_rivals_nc"]["s1_raw_unnetted"]),
        ("Step 1 Pooled Net Dilution Alone", figs["standalone_rivals_nc"]["s1_pooled_net"]),
        ("Step 2 Lag-0 Ridge Regression Alone", figs["standalone_rivals_nc"]["s2_lag0_ridge"]),
        ("Step 2 Aggregate 18-Buyer Index Alone", figs["standalone_rivals_nc"]["s2_agg_index"]),
        ("Step 3 Quarter-Stratified Pool Stitching Alone", figs["standalone_rivals_nc"]["s3_pool_stitch"]),
        ("Step 3 Obligor-Grain Plug-In Alone", figs["standalone_rivals_nc"]["s3_obligor_plugin"]),
        ("Rigorous Standard Route (Unnetted + Lag-0 + Stitching)", figs["routes_nc"]["rigorous"]),
        ("Reflex Route (ERP-Only + Hist Mean + i.i.d. CLT)", figs["routes_nc"]["reflex"]),
        ("Direct Raw Primary-Ledger Route", figs["routes_nc"]["direct"]),
    ]
    for i, (rname, nc_map) in enumerate(route_rows):
        r = 16 + i
        fill = fill_win if i == 0 else (fill_zebra if i % 2 == 1 else fill_white)
        win_code = max(nc_map, key=lambda k: nc_map[k])
        vals = [rname] + [nc_map[p] for p in RANKED_PORTFOLIOS] + [nc_map["PASS"], world.PORTFOLIO_LABELS[win_code]]
        for j, val in enumerate(vals, start=1):
            c = ws5.cell(row=r, column=j, value=val)
            c.fill = fill
            c.border = b_cell
            c.font = f_win if i == 0 else (f_bold if j == 9 else f_cell)
            if 2 <= j <= 8:
                c.number_format = "#,##0.00;(#,##0.00);0.00"
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
        ws5.row_dimensions[r].height = 19

    # Table C: +/-10% Forcing Perturbations (Rows 34-40)
    ws5["A34"] = "Table C. +/-10% Structural Parameter Perturbation Sensitivity (All 6 Preserve Core Invoice Discounting)"
    ws5["A34"].font = f_sec
    write_header_row(ws5, 35, [
        "Perturbation", "CORE_DISC (CAD M)", "Best Rival Portfolio (CAD M)", "Clearance vs Hurdle (CAD M)", "Selected Call",
    ], center_from=2)
    pert_labels = [
        ("delta_m10", "Step 1 Silent Dilution delta_p -10%"),
        ("delta_p10", "Step 1 Silent Dilution delta_p +10%"),
        ("beta_m10", "Step 2 Contagion Slopes beta_p -10%"),
        ("beta_p10", "Step 2 Contagion Slopes beta_p +10%"),
        ("tau_m10", "Step 3 Systematic SD tau_p -10%"),
        ("tau_p10", "Step 3 Systematic SD tau_p +10%"),
    ]
    for i, (tag, lbl) in enumerate(pert_labels):
        r = 36 + i
        info = figs["forcing_perturbations"][tag]
        nc = info["nc"]
        best_r = max(nc[p] for p in RANKED_PORTFOLIOS if p != "CORE_DISC")
        fill = fill_zebra if i % 2 == 1 else fill_white
        vals = [lbl, nc["CORE_DISC"], best_r, f"=B{r}-5.0", world.PORTFOLIO_LABELS[info["winner"]]]
        for j, val in enumerate(vals, start=1):
            c = ws5.cell(row=r, column=j, value=val)
            c.fill = fill
            c.border = b_cell
            c.font = f_win if j == 5 else f_cell
            if 2 <= j <= 4:
                c.number_format = "#,##0.00;(#,##0.00);0.00"
                c.alignment = Alignment(horizontal="right", vertical="center")

    set_widths(ws5, [48, 15, 15, 15, 15, 15, 15, 12, 34])
    ws5.freeze_panes = "A6"

    # =========================================================================
    # TAB 6: Mandate Scope & Notes
    # =========================================================================
    ws6 = wb.create_sheet("Mandate Scope & Notes")
    ws6.views.sheetView[0].showGridLines = True

    ws6["A1"] = "Laurentian Commercial Factoring Inc. - Mandate Scope, Archive Hygiene Audit, and Reproducibility Notes"
    ws6["A1"].font = f_title
    ws6["A2"] = "Prepared for the FY2027/28 Investment Committee Valuation Review (May 2027)."
    ws6["A2"].font = f_sub

    ws6["A4"] = "1. Mandate Parameters & Governance References"
    ws6["A4"].font = f_sec
    write_header_row(ws6, 5, ["Mandate Parameter", "Pinned Value / Governing Basis"], center_from=3)
    scope_rows = [
        ("Evaluation Window", "Fiscal Year FY2027/28 (1 July 2027 through 30 June 2028; Q1-Q4 FY2027/28) per Term Sheet Section 1.1."),
        ("Archive Close Date", "30 April 2027 (scheduled corporate refinancing calendars run through 30 June 2028) per Term Sheet Section 1.2."),
        ("Reporting Currency & Precision", "CAD millions (CAD M); full floating-point arithmetic throughout, rounded to two decimals at display per Term Sheet Section 2.3."),
        ("Hurdle & Selection Rule", "Single buyout structure with highest Net Economic Contribution strictly above CAD 5.00M, else Pass (tie-break: lower retained ECL) per Term Sheet Section 2.1."),
        ("Net Economic Contribution Identity", "Net Collectible Fee Yield - Funded Carrying Charge - Expected Retained Stop-Loss ECL - Fixed Acquisition Amortization per Term Sheet Section 2.2."),
        ("Locked FY2027/28 CORRA Base", "3.80% annual benchmark confirmed 12 May 2027 per Term Sheet Section 4.1 and fy28_buyout_funding_schedules.csv."),
        ("Stop-Loss Credit Treaty", "Quarterly obligor-pool aggregate stop-loss attaching at 5.90% deductible across contractual block sizes m = 120..180 obligors per Term Sheet Section 5.1."),
        ("Out-of-Mandate Reference Files", "boc_corra_cad_yield_curve_2021_2027.csv (historical BoC yield curve) and montreal_toronto_backoffice_staffing_2024_2027.csv (branch FTE/SLA logs) do not enter valuation."),
        ("Reproducibility Seeds", f"Core archive seed {figs['seed']}; quarter-stratified pool-stitching diagnostic seeds {figs['pool_stitch_seed_base']}..{figs['pool_stitch_seed_base'] + 5} (4,000 draws); held-out v=8 stitching seeds {figs['f3_stitch_seed_base']}..{figs['f3_stitch_seed_base'] + 5} (3,000 draws)."),
        ("Aggregation & Weighting Invariance", "Step 1 direct total-net deconvolution agrees within 0.25%; Step 2 simple vs balance-weighted facility aggregation agrees identically; Step 3 equal vs exposure-weighted pool ANOVA agrees within 1.50% and preserves Core Invoice Discounting."),
    ]
    for i, (k, v) in enumerate(scope_rows):
        r = 6 + i
        fill = fill_zebra if i % 2 == 1 else fill_white
        ws6.cell(row=r, column=1, value=k).font = f_bold
        ws6.cell(row=r, column=2, value=v).font = f_cell
        ws6.cell(row=r, column=2).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        for j in (1, 2):
            ws6.cell(row=r, column=j).fill = fill
            ws6.cell(row=r, column=j).border = b_cell
        ws6.row_dimensions[r].height = 24

    ws6["A18"] = "2. Operational Archive Cleaning Audit (Layer 1 Deduplication and Void Exclusion)"
    ws6["A18"].font = f_sec
    write_header_row(ws6, 19, [
        "Archive File", "Primary Key", "Raw Rows Read", "Exact PK Duplicates Removed", "Voided Rows Excluded", "Clean Active Rows Retained",
    ], center_from=3)
    hyg_rows = [
        ("factoring_fee_ledger.csv", "entry_id", figs["hygiene"]["ledger"]),
        ("bank_lockbox_clearings.csv", "wire_id", figs["hygiene"]["wires"]),
        ("seller_reserve_settlements.csv", "statement_id", figs["hygiene"]["reserves"]),
        ("portfolio_funding_carry_monthly.csv", "record_id", figs["hygiene"]["funding"]),
        ("canadian_anchor_buyer_credit_monitor.csv", "monitor_id", figs["hygiene"]["monitor"]),
        ("obligor_loss_records.csv", "obligor_qtr_id", figs["hygiene"]["obligors"]),
    ]
    for i, (fn, pk, st) in enumerate(hyg_rows):
        r = 20 + i
        fill = fill_zebra if i % 2 == 1 else fill_white
        vals = [fn, pk, st["total"], st["duplicates_removed"], st["voids_excluded"], f"=C{r}-D{r}-E{r}"]
        for j, val in enumerate(vals, start=1):
            c = ws6.cell(row=r, column=j, value=val)
            c.fill = fill
            c.border = b_cell
            c.font = f_bold if j == 1 else f_cell
            if j >= 3:
                c.number_format = "#,##0"
                c.alignment = Alignment(horizontal="right", vertical="center")
        ws6.row_dimensions[r].height = 20

    set_widths(ws6, [38, 86, 16, 24, 20, 24])
    ws6.freeze_panes = "A6"

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    wb.save(out_path)

    created, modified, creator, last_by = world.CONTAINER_STAMPS["laurentian_buyout_valuation_fy28.xlsx"]
    postprocess.normalize_ooxml(
        out_path,
        creator=creator,
        last_by=last_by,
        created=created,
        modified=modified,
        title="Laurentian FY2027/28 Portfolio Buyout Valuation",
        excel=True,
        company=world.ORG_NAME,
    )
    return out_path


def verify_calc_formulas(xlsx_path, figs):
    """Recalculate workbook via LibreOffice Calc and verify zero formula errors and exact Buyout Call parity."""
    tmp = tempfile.mkdtemp(prefix="calc-check-")
    try:
        prof = "file://" + os.path.join(tmp, "profile")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx",
             "--outdir", tmp, xlsx_path],
            check=True, capture_output=True, timeout=180,
        )
        recalc_path = os.path.join(tmp, os.path.basename(xlsx_path))
        wb = openpyxl.load_workbook(recalc_path, data_only=True)
        errs = []
        for ws in wb.worksheets:
            for row in ws.iter_rows():
                for c in row:
                    if isinstance(c.value, str) and (c.value.startswith("#") or "Err:" in c.value):
                        errs.append(f"{ws.title}!{c.coordinate}={c.value!r}")
        assert not errs, f"Calc formula errors found: {errs[:10]}"

        ws_call = wb["Buyout Call"]
        for idx, p in enumerate(RANKED_PORTFOLIOS):
            r = 6 + idx
            s1_v = float(ws_call.cell(row=r, column=3).value)
            s2_v = float(ws_call.cell(row=r, column=4).value)
            s3_v = float(ws_call.cell(row=r, column=5).value)
            nc_v = float(ws_call.cell(row=r, column=7).value)
            dec_v = str(ws_call.cell(row=r, column=9).value)
            assert abs(s1_v - figs["step1_golden_table"][p]) < 0.015, (p, s1_v, figs["step1_golden_table"][p])
            assert abs(s2_v - figs["step2_golden_table"][p]) < 0.015, (p, s2_v, figs["step2_golden_table"][p])
            assert abs(s3_v - figs["step3_golden_table"][p]) < 0.015, (p, s3_v, figs["step3_golden_table"][p])
            assert abs(nc_v - figs["net_contrib_golden"][p]) < 0.02, (p, nc_v, figs["net_contrib_golden"][p])
            want_dec = "Acquire" if p == "CORE_DISC" else "Reject"
            assert dec_v == want_dec, (p, dec_v, want_dec)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    golden_dir = os.path.join(world.TASK_DIR, "golden")
    if os.path.isdir(golden_dir):
        shutil.rmtree(golden_dir)
    os.makedirs(golden_dir, exist_ok=True)

    xlsx_path = os.path.join(golden_dir, "laurentian_buyout_valuation_fy28.xlsx")
    build_golden_workbook(figs, xlsx_path)
    verify_calc_formulas(xlsx_path, figs)

    # Set own mtimes and cut golden.zip
    postprocess.own_mtimes(golden_dir, {})
    golden_zip = os.path.join(world.TASK_DIR, "golden.zip")
    postprocess.zip_folder(golden_dir, golden_zip, prefix="", zone="America/Toronto")
    print(f"Built {xlsx_path} (Calc verified 0 errors), cut golden.zip ({os.path.getsize(golden_zip):,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
