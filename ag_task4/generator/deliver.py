"""Build golden deliverable for ag_task4 strictly from figures.json:
1. kmma_capital_allocation_model_2027.xlsx (7-tab live-formula capital allocation workbook with native chart)
"""
import os

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

FILES = {
    "wb": "kmma_capital_allocation_model_2027.xlsx",
}

NAVY = "1E3A5F"
ICE = "EDF2F7"
GREEN_BG = "E6F4EA"
AMBER_BG = "FEF7E0"
ROSE_BG = "FCE8E6"
BORDER_GRAY = "CBD5E1"


def _thin_border():
    s = Side(style="thin", color=BORDER_GRAY)
    return Border(left=s, right=s, top=s, bottom=s)


def _style_table(ws, hdr_row, max_row, max_col, widths):
    hdr_fill = PatternFill("solid", fgColor=NAVY)
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="111827")
    zebra = PatternFill("solid", fgColor="F8FAFC")
    bdr = _thin_border()
    for c in range(1, max_col + 1):
        cell = ws.cell(row=hdr_row, column=c)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = bdr
    ws.row_dimensions[hdr_row].height = 24
    for r in range(hdr_row + 1, max_row + 1):
        for c in range(1, max_col + 1):
            cell = ws.cell(row=r, column=c)
            if cell.font is None or cell.font.name != "Calibri":
                cell.font = body_font
            cell.border = bdr
            if (r - hdr_row) % 2 == 0 and cell.fill.fill_type is None:
                cell.fill = zebra
    for idx, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(idx)].width = w
    ws.views.sheetView[0].showGridLines = True


def build(out_dir, fig):
    os.makedirs(out_dir, exist_ok=True)
    wb = openpyxl.Workbook()
    title_font = Font(name="Calibri", size=14, bold=True, color=NAVY)
    sub_font = Font(name="Calibri", size=10, italic=True, color="475569")
    sec_font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    bold_font = Font(name="Calibri", size=10, bold=True, color="111827")
    tot_fill = PatternFill("solid", fgColor=ICE)

    # Tab 1: Executive_Summary
    ws = wb.active
    ws.title = "Executive_Summary"
    ws["A1"] = "Kattegat Metropolitan Mobility Agency - 2027 Electric Fleet & Depot Capital Allocation"
    ws["A1"].font = title_font
    ws["A2"] = f"Standard KMMA-CAP-2027 Filing | As-Of {fig['as_of']} | Fixed Budget: SEK 420.0 M | Full Conv >= 42.0 M | Upgrade 25.0 to < 42.0 M | Defer < 25.0 M"
    ws["A2"].font = sub_font

    ws["A4"] = "Network Capital & Valuation KPI"
    ws["B4"] = "2027 Value (SEK M)"
    ws["C4"] = "Band Low"
    ws["D4"] = "Band High"
    ws["E4"] = "Standard Basis / Formula Definition"
    kpis = [
        ("Total Network 2027 Electrification Relief Value", "=Corridor_Allocation_2027!F12",
         fig["total_val_band"][0], fig["total_val_band"][1], "Sum of 3-stream relief across all 7 Gothenburg corridors"),
        ("Full-Conversion Cohort Capital Allocation", '=SUMIF(Corridor_Allocation_2027!I5:I11,"Full Depot & E-Bus Conversion",Corridor_Allocation_2027!J5:J11)',
         fig["tier2_capex_band"][0], fig["tier2_capex_band"][1], "Proportional SEK 420.0 M share to corridors >= 42.0 M"),
        ("Full-Conversion Cohort Combined Relief Value", '=SUMIF(Corridor_Allocation_2027!I5:I11,"Full Depot & E-Bus Conversion",Corridor_Allocation_2027!F5:F11)',
         fig["full_val_band"][0], fig["full_val_band"][1], "ANGE-05, HAGA-01, LIND-02 combined relief value"),
        ("Component 1: Winter Battery Deficit Relief (C1)", "=Corridor_Allocation_2027!C12",
         fig["c1_band"][0], fig["c1_band"][1], "S1 End-of-cycle (phi=1.0, T=-6 C) convex battery deficit"),
        ("Component 2: Slippage-Adjusted Depot Savings (C2)", "=Corridor_Allocation_2027!D12",
         fig["c2_band"][0], fig["c2_band"][1], "S2 Right-censored covariate AFT commissioning slippage"),
        ("Component 3: All-Channel Fare Mode-Shift Value (C3)", "=Corridor_Allocation_2027!E12",
         fig["c3_band"][0], fig["c3_band"][1], "S3 SMART_CARD pilot bridged via historical tariff elasticities"),
    ]
    for idx, (lbl, fml, blo, bhi, note) in enumerate(kpis, 5):
        ws.cell(row=idx, column=1, value=lbl).font = bold_font
        cv = ws.cell(row=idx, column=2, value=fml)
        cv.font = bold_font
        cv.number_format = "#,##0.00"
        ws.cell(row=idx, column=3, value=blo).number_format = "#,##0.00"
        ws.cell(row=idx, column=4, value=bhi).number_format = "#,##0.00"
        ws.cell(row=idx, column=5, value=note)
    _style_table(ws, 4, 10, 5, [48, 20, 14, 14, 54])

    ws["A12"] = "2027 Corridor Funding Tiers & SEK 420.0 M Proportional Allocation Summary"
    ws["A12"].font = sec_font
    hdr_t = ["Corridor ID", "Corridor Alignment", "2027 Relief (SEK M)", "Band Low", "Band High", "Funding Tier",
             "2027 Capex (SEK M)", "Budget Share"]
    for c_i, h in enumerate(hdr_t, 1):
        ws.cell(row=13, column=c_i, value=h)
    for i, r in enumerate(fig["corridor_rows"]):
        rr = 14 + i
        src_r = 5 + i
        ws.cell(row=rr, column=1, value=f"=Corridor_Allocation_2027!A{src_r}")
        ws.cell(row=rr, column=2, value=f"=Corridor_Allocation_2027!B{src_r}")
        ws.cell(row=rr, column=3, value=f"=Corridor_Allocation_2027!F{src_r}").number_format = "#,##0.00"
        ws.cell(row=rr, column=4, value=f"=Corridor_Allocation_2027!G{src_r}").number_format = "#,##0.00"
        ws.cell(row=rr, column=5, value=f"=Corridor_Allocation_2027!H{src_r}").number_format = "#,##0.00"
        tcell = ws.cell(row=rr, column=6, value=f"=Corridor_Allocation_2027!I{src_r}")
        ws.cell(row=rr, column=7, value=f"=Corridor_Allocation_2027!J{src_r}").number_format = "#,##0.00"
        ws.cell(row=rr, column=8, value=f"=Corridor_Allocation_2027!K{src_r}").number_format = "0.0%"
        fill_c = GREEN_BG if r["funding_tier"].startswith("Full") else (
            AMBER_BG if r["funding_tier"].startswith("Standard") else ROSE_BG
        )
        tcell.fill = PatternFill("solid", fgColor=fill_c)
        tcell.font = bold_font
    # Total row 21
    ws.cell(row=21, column=1, value="TOTAL").font = bold_font
    ws.cell(row=21, column=2, value="7 Gothenburg Corridors (6 Funded / 1 Deferred)").font = bold_font
    ws.cell(row=21, column=3, value="=SUM(C14:C20)").number_format = "#,##0.00"
    ws.cell(row=21, column=4, value=fig["total_val_band"][0]).number_format = "#,##0.00"
    ws.cell(row=21, column=5, value=fig["total_val_band"][1]).number_format = "#,##0.00"
    ws.cell(row=21, column=6, value="3 Full / 3 Upgrade / 1 Defer")
    ws.cell(row=21, column=7, value="=SUM(G14:G20)").number_format = "#,##0.00"
    ws.cell(row=21, column=8, value="=SUM(H14:H20)").number_format = "0.0%"
    for c_i in range(1, 9):
        ws.cell(row=21, column=c_i).fill = tot_fill
        ws.cell(row=21, column=c_i).font = bold_font
    _style_table(ws, 13, 21, 8, [13, 38, 18, 12, 12, 28, 18, 14])

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "2027 Proportional Capital Allocation by Corridor (SEK M)"
    chart.y_axis.title = "Allocated Capital (SEK M)"
    chart.x_axis.title = "Transit Corridor"
    chart.add_data(Reference(ws, min_col=7, max_col=7, min_row=13, max_row=20), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=14, max_row=20))
    chart.legend = None
    chart.width = 18.5
    chart.height = 10.0
    ws.add_chart(chart, "A23")
    ws.freeze_panes = "A5"

    # Tab 2: Corridor_Allocation_2027 (full live identity + proportional budget allocation formulas)
    ws2 = wb.create_sheet("Corridor_Allocation_2027")
    ws2["A1"] = "2027 Corridor Three-Stream Electrification Valuation & Proportional SEK 420.0 M Allocation"
    ws2["A1"].font = title_font
    ws2["A2"] = "Identity: V_r = G_cycle + E_slip + M_mode | Funded (>= 25.0 M) share SEK 420.0 M proportionally; Deferred (< 25.0 M) receive SEK 0.0 M"
    ws2["A2"].font = sub_font
    h2 = [
        "Corridor ID", "Corridor Alignment", "Battery Relief G (SEK M)", "Substation Savings E (SEK M)",
        "Mode-Shift Value M (SEK M)", "Total Relief Value V (SEK M)", "Band Low", "Band High",
        "Funding Tier", "Allocated Capex (SEK M)", "Budget Share",
    ]
    for c_i, h in enumerate(h2, 1):
        ws2.cell(row=4, column=c_i, value=h)
    for idx, r in enumerate(fig["corridor_rows"], 5):
        ws2.cell(row=idx, column=1, value=r["corridor_id"])
        ws2.cell(row=idx, column=2, value=r["corridor_name"])
        ws2.cell(row=idx, column=3, value=r["battery_relief_sek_m"]).number_format = "#,##0.00"
        ws2.cell(row=idx, column=4, value=r["substation_elec_sek_m"]).number_format = "#,##0.00"
        ws2.cell(row=idx, column=5, value=r["fare_mode_shift_sek_m"]).number_format = "#,##0.00"
        ws2.cell(row=idx, column=6, value=f"=C{idx}+D{idx}+E{idx}").number_format = "#,##0.00"
        ws2.cell(row=idx, column=7, value=r["band_low_sek_m"]).number_format = "#,##0.00"
        ws2.cell(row=idx, column=8, value=r["band_high_sek_m"]).number_format = "#,##0.00"
        ws2.cell(row=idx, column=9, value=f'=IF(F{idx}>=42,"Full Depot & E-Bus Conversion",IF(F{idx}>=25,"Standard E-Bus Fleet Upgrade","Defer to 2028"))')
        ws2.cell(row=idx, column=10, value=f'=IF(F{idx}>=25,420*F{idx}/SUMIF($F$5:$F$11,">=25"),0)').number_format = "#,##0.00"
        ws2.cell(row=idx, column=11, value=f"=J{idx}/420").number_format = "0.0%"
    ws2.cell(row=12, column=1, value="TOTAL")
    ws2.cell(row=12, column=2, value="Kattegat Metropolitan Network (7 Corridors)")
    for col_i, col_l in [(3, "C"), (4, "D"), (5, "E"), (6, "F"), (10, "J")]:
        ws2.cell(row=12, column=col_i, value=f"=SUM({col_l}5:{col_l}11)").number_format = "#,##0.00"
    ws2.cell(row=12, column=7, value=fig["total_val_band"][0]).number_format = "#,##0.00"
    ws2.cell(row=12, column=8, value=fig["total_val_band"][1]).number_format = "#,##0.00"
    ws2.cell(row=12, column=9, value="3 Full / 3 Upgrade / 1 Defer")
    ws2.cell(row=12, column=11, value="=SUM(K5:K11)").number_format = "0.0%"
    for c_i in range(1, 12):
        ws2.cell(row=12, column=c_i).fill = tot_fill
        ws2.cell(row=12, column=c_i).font = bold_font
    _style_table(ws2, 4, 12, 11, [13, 38, 18, 20, 20, 20, 12, 12, 28, 18, 13])
    ws2.freeze_panes = "C5"

    # Tab 3: S1_Battery_Cycle
    ws3 = wb.create_sheet("S1_Battery_Cycle")
    ws3["A1"] = "S1: End-of-Cycle Winter Battery Discharge Trajectory Parameters & Corridor Relief"
    ws3["A1"].font = title_font
    for c_i, h in enumerate(["Parameter", "Estimated Value", "Physical Meaning"], 1):
        ws3.cell(row=3, column=c_i, value=h)
    s1p = fig["s1_params"]
    for idx, (k, v, desc) in enumerate([
        ("Base Discharge Rate (c0)", s1p["c0"], "Base pp/hr draw at mild ambient temperature"),
        ("Cold HVAC Sensitivity (c1)", s1p["c1"], "Additional pp/hr per degree C below 14 C"),
        ("Grade x Payload Sensitivity (c2)", s1p["c2"], "Additional pp/hr per (% grade x payload ton)"),
        ("Cycle-Phase Convexity (beta)", s1p["beta"], "Exponent on route cycle phase phi in [0, 1]"),
    ], 4):
        ws3.cell(row=idx, column=1, value=k)
        ws3.cell(row=idx, column=2, value=v).number_format = "0.0000"
        ws3.cell(row=idx, column=3, value=desc)
    _style_table(ws3, 3, 7, 3, [32, 18, 52])

    for c_i, h in enumerate(["Corridor ID", "Depot Zone", "2027 Battery Deficit Relief (SEK M)"], 1):
        ws3.cell(row=10, column=c_i, value=h)
    for idx, r in enumerate(fig["corridor_rows"], 11):
        ws3.cell(row=idx, column=1, value=r["corridor_id"])
        ws3.cell(row=idx, column=2, value=r["depot_zone"])
        ws3.cell(row=idx, column=3, value=r["battery_relief_sek_m"]).number_format = "#,##0.00"
    _style_table(ws3, 10, 17, 3, [18, 22, 30])

    # Tab 4: S2_Substation_Slippage
    ws4 = wb.create_sheet("S2_Substation_Slippage")
    ws4["A1"] = "S2: Right-Censored Log-Normal AFT Substation Slippage Parameters & Active 2027 Savings"
    ws4["A1"].font = title_font
    for c_i, h in enumerate(["AFT Covariate", "MLE Coefficient", "Scale / Role"], 1):
        ws4.cell(row=3, column=c_i, value=h)
    s2p = fig["s2_params"]
    for idx, (k, v, desc) in enumerate([
        ("Intercept (beta_0)", s2p["beta"][0], "Baseline log-slippage months"),
        ("Trenching Distance (beta_trench)", s2p["beta"][1], "Log-slippage slope per kilometer of civil trenching"),
        ("Heritage Permit Indicator (beta_heritage)", s2p["beta"][2], "Log-slippage shift for heritage-zone excavation permits"),
        ("High-Voltage Tier Indicator (beta_hi_kv)", s2p["beta"][3], "Log-slippage shift for high-voltage transformer upgrades"),
        ("Utility Queue Depth (beta_queue)", s2p["beta"][4], "Log-slippage per concurrent municipal utility project"),
        ("Log-Normal Scale (sigma)", s2p["sig"], "AFT dispersion (expected slip = exp(mu + 0.5*sigma^2))"),
    ], 4):
        ws4.cell(row=idx, column=1, value=k)
        ws4.cell(row=idx, column=2, value=v).number_format = "0.0000"
        ws4.cell(row=idx, column=3, value=desc)
    _style_table(ws4, 3, 9, 3, [36, 18, 54])

    for c_i, h in enumerate(["Corridor ID", "Slippage-Adjusted 2027 Elec Savings (SEK M)"], 1):
        ws4.cell(row=12, column=c_i, value=h)
    for idx, r in enumerate(fig["corridor_rows"], 13):
        ws4.cell(row=idx, column=1, value=r["corridor_id"])
        ws4.cell(row=idx, column=2, value=r["substation_elec_sek_m"]).number_format = "#,##0.00"
    _style_table(ws4, 12, 19, 2, [20, 40])

    # Tab 5: S3_Fare_Channels
    ws5 = wb.create_sheet("S3_Fare_Channels")
    ws5["A1"] = "S3: SMART_CARD Pilot Elasticities & Relative Payment-Channel Multipliers"
    ws5["A1"].font = title_font
    for c_i, h in enumerate(["Payment Channel", "Relative Price Elasticity Multiplier", "Identification Source"], 1):
        ws5.cell(row=3, column=c_i, value=h)
    s3p = fig["s3_params"]
    for idx, (ch, mv, src) in enumerate([
        ("SMART_CARD", s3p["mult_hat"][0], "Reference channel (treated directly in 2026 pilot)"),
        ("MOBILE_APP", s3p["mult_hat"][1], "Bridged from 2024-2025 regional tariff adjustments"),
        ("EMPLOYER_PASS", s3p["mult_hat"][2], "Bridged from 2024-2025 regional tariff adjustments"),
    ], 4):
        ws5.cell(row=idx, column=1, value=ch)
        ws5.cell(row=idx, column=2, value=mv).number_format = "0.0000"
        ws5.cell(row=idx, column=3, value=src)
    _style_table(ws5, 3, 6, 3, [22, 30, 50])

    for c_i, h in enumerate(["Corridor ID", "Estimated SMART_CARD Elasticity", "2027 All-Channel Mode-Shift Value (SEK M)"], 1):
        ws5.cell(row=9, column=c_i, value=h)
    for idx, r in enumerate(fig["corridor_rows"], 10):
        cid = r["corridor_id"]
        ws5.cell(row=idx, column=1, value=cid)
        ws5.cell(row=idx, column=2, value=s3p["e_card_hat"][cid]).number_format = "0.0000"
        ws5.cell(row=idx, column=3, value=r["fare_mode_shift_sek_m"]).number_format = "#,##0.00"
    _style_table(ws5, 9, 16, 3, [18, 28, 36])

    # Tab 6: Validation_Falsification
    ws6 = wb.create_sheet("Validation_Falsification")
    ws6["A1"] = "Native-Unit Historical Falsification Diagnostics (F1-F3) & Rival Appraisal Comparison"
    ws6["A1"].font = title_font
    h6 = ["Appraisal Route", "F1 Late Cold SoC RMSE (pp)", "F2 High-Trench Slip RMSE (mo)", "F3 2025 Non-Card Tariff RMSE",
          "Composite Index (x)", "Network Value (SEK M)", "Full-Conv Capex (SEK M)"]
    for c_i, h in enumerate(h6, 1):
        ws6.cell(row=3, column=c_i, value=h)
    for idx, (rk, lbl) in enumerate([
        ("golden", "Validated Three-Stream Capital Model (Golden)"),
        ("over_all", "Uniform Worst-Case Over-Correction"),
        ("rigorous", "Rigorous Standard (Phase-Avg OLS + Pooled Slip + Total DiD)"),
        ("cutoff", "Cutoff (Raw p95 SoC + p95 Slip + Total DiD)"),
        ("direct", "Direct Face-Value (Raw p95 SoC + Planned Schedule + Total DiD)"),
    ], 4):
        fr = fig["falsification"][rk]
        rr = fig["routes"][rk]
        ws6.cell(row=idx, column=1, value=lbl)
        ws6.cell(row=idx, column=2, value=fr["f1_pp"]).number_format = "0.000"
        ws6.cell(row=idx, column=3, value=fr["f2_mo"]).number_format = "0.000"
        ws6.cell(row=idx, column=4, value=fr["f3_dlogq"]).number_format = "0.00000"
        ws6.cell(row=idx, column=5, value=fr["composite"]).number_format = "0.00"
        ws6.cell(row=idx, column=6, value=rr["total_value"]).number_format = "#,##0.00"
        ws6.cell(row=idx, column=7, value=rr["tier2_capex"]).number_format = "#,##0.00"
    _style_table(ws6, 3, 8, 7, [50, 22, 24, 24, 16, 20, 20])

    # Tab 7: Sensitivity_Variants
    ws7 = wb.create_sheet("Sensitivity_Variants")
    ws7["A1"] = "20 Blind Cross-Specification Estimation Variants & +/-10% Parameter Perturbations"
    ws7["A1"].font = title_font
    h7 = ["Variant Name", "C1 Battery", "C2 Substation", "C3 Mode-Shift", "Total Value", "Tier-2 Capex",
          "LIND-02", "PART-06", "HAGA-01", "Tier Call Matches Golden?"]
    for c_i, h in enumerate(h7, 1):
        ws7.cell(row=3, column=c_i, value=h)
    for idx, v in enumerate(fig["variants"], 4):
        ws7.cell(row=idx, column=1, value=v["name"])
        ws7.cell(row=idx, column=2, value=v["c1"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=3, value=v["c2"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=4, value=v["c3"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=5, value=v["total_value"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=6, value=v["tier2_capex"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=7, value=v["members"]["LIND-02"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=8, value=v["members"]["PART-06"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=9, value=v["members"]["HAGA-01"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=10, value="YES" if v["answer"] == fig["tier_call"] else "NO")
    _style_table(ws7, 3, 3 + len(fig["variants"]), 10, [18, 12, 14, 14, 14, 14, 12, 12, 12, 24])

    wb.save(os.path.join(out_dir, FILES["wb"]))
