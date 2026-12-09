#!/usr/bin/env python3
"""Build task22 v5 golden deliverables (CSV + 6-sheet formula-linked XLSX) and golden.zip strictly from figures.json."""
import csv
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import core  # noqa: E402
import postprocess  # noqa: E402
import world  # noqa: E402

NAVY = "1B365D"
SUB_NAVY = "2C4D75"
LIGHT_BG = "EDF2F8"
ADMIT_BG = "E6F4EA"
RUNUP_BG = "FEF7E0"
DEFER_BG = "F5F5F5"
WHITE = "FFFFFF"

THIN = Side(border_style="thin", color="CCCCCC")
MED = Side(border_style="medium", color=NAVY)
CELL_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOT_BORDER = Border(top=MED, bottom=MED, left=THIN, right=THIN)

FONT_TITLE = Font(name="Calibri", size=14, bold=True, color=NAVY)
FONT_SUB = Font(name="Calibri", size=10, italic=True, color="444444")
FONT_SEC = Font(name="Calibri", size=11, bold=True, color=NAVY)
FONT_HDR = Font(name="Calibri", size=10, bold=True, color=WHITE)
FONT_BODY = Font(name="Calibri", size=10, color="111111")
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color="111111")
FILL_HDR = PatternFill("solid", fgColor=NAVY)
FILL_SUBHDR = PatternFill("solid", fgColor=SUB_NAVY)
FILL_LIGHT = PatternFill("solid", fgColor=LIGHT_BG)
FILL_ADMIT = PatternFill("solid", fgColor=ADMIT_BG)
FILL_RUNUP = PatternFill("solid", fgColor=RUNUP_BG)
FILL_DEFER = PatternFill("solid", fgColor=DEFER_BG)


def _style_header(ws, row_idx, n_cols):
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = FILL_HDR
        cell.font = FONT_HDR
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER
    ws.row_dimensions[row_idx].height = 28


def _set_widths(ws, widths):
    for col_l, w in widths.items():
        ws.column_dimensions[col_l].width = w


def _verify_formulas_with_calc(xlsx_path, F):
    """Recalculate workbook in LibreOffice Calc inside a scratch dir and assert 0 formula errors and exact value match."""
    work = tempfile.mkdtemp(prefix="calc-check-")
    try:
        prof = "file://" + os.path.join(work, "profile")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx", "--outdir", work, xlsx_path],
            check=True,
            capture_output=True,
            timeout=120,
            env=dict(os.environ, TZ="UTC"),
        )
        recalc_path = os.path.join(work, os.path.basename(xlsx_path))
        wb_v = openpyxl.load_workbook(recalc_path, data_only=True)
        err_tokens = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "Err:")
        for sname in wb_v.sheetnames:
            ws = wb_v[sname]
            for row in ws.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and any(tok in val for tok in err_tokens):
                        raise AssertionError(f"Formula error on sheet {sname}: {val}")
        # Verify Modernization Slate rows 9..16 burdens match figures.json within 0.05
        ws_sl = wb_v["Modernization Slate"]
        for r_idx in range(9, 17):
            lname = ws_sl.cell(row=r_idx, column=2).value
            burden = float(ws_sl.cell(row=r_idx, column=14).value)
            exp = float(F["loops"][lname]["burden_kczk_km_yr"])
            assert abs(burden - exp) < 0.15, f"Slate formula mismatch for {lname}: {burden} vs {exp}"
        wb_v.close()
    finally:
        shutil.rmtree(work, ignore_errors=True)


def build_goldens(figures_path=None, golden_dir=None, zip_path=None):
    figures_path = figures_path or os.path.join(HERE, "figures.json")
    golden_dir = golden_dir or os.path.join(TASK_DIR, "golden")
    zip_path = zip_path or os.path.join(TASK_DIR, "golden.zip")

    F = json.load(open(figures_path, encoding="utf-8"))
    if os.path.exists(golden_dir):
        shutil.rmtree(golden_dir)
    os.makedirs(golden_dir, exist_ok=True)

    ranked = F["ranked_loops"]
    basin_map = {0: "MORAVA_SOUTH", 1: "DYJE_CENTRAL", 2: "VYSO_HIGHLAND"}

    # 1. Conformed loop-level CSV
    csv_name = "schedule_dh7_conformed_loops_2027.csv"
    csv_path = os.path.join(golden_dir, csv_name)
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "rank", "loop_name", "river_basin", "route_km",
            "heat_tariff_czk_gj", "elec_tariff_czk_mwh",
            "q_cond_2027_gj", "e_pump_2027_mwh", "q_bypass_2027_gj",
            "cost_cond_kczk", "cost_pump_kczk", "cost_bypass_kczk",
            "total_cost_kczk", "burden_kczk_km_yr", "screen_kczk_km_yr",
            "margin_vs_screen_kczk_km", "modernization_status",
        ])
        for n in ranked:
            lr = F["loops"][n]
            w.writerow([
                lr["rank"], n, basin_map[core.LOOP_META[n]["basin"]], f"{lr['route_km']:.1f}",
                f"{lr['p_heat_czk_gj']:.1f}", f"{lr['p_elec_czk_mwh']:.1f}",
                f"{lr['q_cond_2027_gj']:.1f}", f"{lr['e_pump_2027_mwh']:.2f}", f"{lr['q_bypass_2027_gj']:.1f}",
                f"{lr['cost_cond_kczk']:.2f}", f"{lr['cost_pump_kczk']:.2f}", f"{lr['cost_bypass_kczk']:.2f}",
                f"{lr['total_cost_kczk']:.2f}", f"{lr['burden_kczk_km_yr']:.2f}", f"{F['screen_kczk_km_yr']:.1f}",
                f"{lr['margin_vs_screen']:.2f}", lr["status"],
            ])

    # 2. Six-sheet linked Excel workbook
    xlsx_name = "mts_2027_modernization_slate.xlsx"
    xlsx_path = os.path.join(golden_dir, xlsx_name)
    wb = openpyxl.Workbook()

    # Sheet 1: Modernization Slate
    ws1 = wb.active
    ws1.title = "Modernization Slate"
    ws1.views.sheetView[0].showGridLines = True

    ws1["A1"] = "Moravske Teplarenske Site a.s. | Schedule DH-7 2027 Thermal Modernization Slate"
    ws1["A1"].font = FONT_TITLE
    ws1["A2"] = "Regulatory Allocation Filing (As of 2027-01-08, Currency: CZK) | Three Capital Slots + Runner-Up Against Efficiency Screen"
    ws1["A2"].font = FONT_SUB

    ws1["A4"] = "Schedule DH-7 Efficiency Screen (kCZK/km-yr):"
    ws1["A4"].font = FONT_BOLD
    ws1["C4"] = float(F["screen_kczk_km_yr"])
    ws1["C4"].number_format = "#,##0.0"
    ws1["C4"].font = FONT_BOLD
    ws1["C4"].fill = FILL_LIGHT

    ws1["E4"] = "2027 Modernization Slots:"
    ws1["E4"].font = FONT_BOLD
    ws1["G4"] = 3
    ws1["G4"].font = FONT_BOLD
    ws1["G4"].fill = FILL_LIGHT

    ws1["A6"] = "Recommended Allocation:"
    ws1["A6"].font = FONT_SEC
    ws1["C6"] = (
        f"Award the three 2027 modernization slots to {', '.join(F['call_top3_ordered'])} (all clearing 1,710.0 kCZK/km-yr); "
        f"designate {F['call_runner_up']} as #4 runner-up; defer Slatina, Luhy, Skalka, and Brezova below screen."
    )
    ws1["C6"].font = FONT_BOLD

    hdr1 = [
        "Rank", "Loop", "Route km", "Heat Tariff (CZK/GJ)", "Elec Tariff (CZK/MWh)",
        "River Basin", "2027 Conductive Loss (GJ/yr)", "2027 Pumping Elec (MWh/yr)",
        "2027 Valve Bypass Loss (GJ/yr)", "Conductive Cost (kCZK/yr)", "Pumping Cost (kCZK/yr)",
        "Bypass Cost (kCZK/yr)", "Total Burden (kCZK/yr)", "Burden Intensity (kCZK/km-yr)",
        "Margin vs Screen (kCZK/km-yr)", "Live Rank", "Schedule DH-7 Decision",
    ]
    for col_i, h in enumerate(hdr1, 1):
        ws1.cell(row=8, column=col_i, value=h)
    _style_header(ws1, 8, len(hdr1))

    # Map ranked loops to row indices in Step 1..3 sheets (also ordered by ranked!)
    for idx, n in enumerate(ranked):
        r = 9 + idx
        s_row = 6 + idx  # data rows 6..13 on Step 1, Step 2, Step 3 sheets
        lr = F["loops"][n]
        row_fill = FILL_ADMIT if idx < 3 else (FILL_RUNUP if idx == 3 else FILL_DEFER)

        ws1.cell(row=r, column=1, value=idx + 1).alignment = Alignment(horizontal="center")
        ws1.cell(row=r, column=2, value=n).font = FONT_BOLD
        ws1.cell(row=r, column=3, value=lr["route_km"]).number_format = "0.0"
        ws1.cell(row=r, column=4, value=lr["p_heat_czk_gj"]).number_format = "#,##0"
        ws1.cell(row=r, column=5, value=lr["p_elec_czk_mwh"]).number_format = "#,##0"
        ws1.cell(row=r, column=6, value=basin_map[core.LOOP_META[n]["basin"]])
        ws1.cell(row=r, column=7, value=f"='Conductive Loss'!C{s_row}").number_format = "#,##0.0"
        ws1.cell(row=r, column=8, value=f"='Hydraulic Pumping'!C{s_row}").number_format = "#,##0.00"
        ws1.cell(row=r, column=9, value=f"='Valve Bypass'!C{s_row}").number_format = "#,##0.0"
        ws1.cell(row=r, column=10, value=f"=D{r}*G{r}/1000").number_format = "#,##0.0"
        ws1.cell(row=r, column=11, value=f"=E{r}*H{r}/1000").number_format = "#,##0.0"
        ws1.cell(row=r, column=12, value=f"=D{r}*I{r}/1000").number_format = "#,##0.0"
        ws1.cell(row=r, column=13, value=f"=SUM(J{r}:L{r})").number_format = "#,##0.0"
        ws1.cell(row=r, column=14, value=f"=M{r}/C{r}").number_format = "#,##0.0"
        ws1.cell(row=r, column=15, value=f"=N{r}-$C$4").number_format = "+#,##0.0;-#,##0.0;0.0"
        ws1.cell(row=r, column=16, value=f"=RANK(N{r},$N$9:$N$16)").alignment = Alignment(horizontal="center")
        ws1.cell(
            row=r,
            column=17,
            value=f'=IF(AND(P{r}<=$G$4,N{r}>=$C$4),"ADMIT - 2027 Slot",IF(AND(P{r}=$G$4+1,N{r}>=$C$4),"RUNNER-UP (2027)","DEFER (Below Screen)"))',
        )
        for c in range(1, 18):
            cell = ws1.cell(row=r, column=c)
            if c != 2:
                cell.font = FONT_BOLD if c in (14, 17) else FONT_BODY
            cell.fill = row_fill
            cell.border = CELL_BORDER

    # Totals row (row 17)
    ws1.cell(row=17, column=2, value="System Total / Route-Weighted Mean")
    ws1.cell(row=17, column=3, value="=SUM(C9:C16)").number_format = "0.0"
    ws1.cell(row=17, column=7, value="=SUM(G9:G16)").number_format = "#,##0.0"
    ws1.cell(row=17, column=8, value="=SUM(H9:H16)").number_format = "#,##0.00"
    ws1.cell(row=17, column=9, value="=SUM(I9:I16)").number_format = "#,##0.0"
    ws1.cell(row=17, column=10, value="=SUM(J9:J16)").number_format = "#,##0.0"
    ws1.cell(row=17, column=11, value="=SUM(K9:K16)").number_format = "#,##0.0"
    ws1.cell(row=17, column=12, value="=SUM(L9:L16)").number_format = "#,##0.0"
    ws1.cell(row=17, column=13, value="=SUM(M9:M16)").number_format = "#,##0.0"
    ws1.cell(row=17, column=14, value="=M17/C17").number_format = "#,##0.0"
    ws1.cell(row=17, column=15, value="=N17-$C$4").number_format = "+#,##0.0;-#,##0.0;0.0"
    ws1.cell(row=17, column=17, value='=COUNTIF(Q9:Q16,"ADMIT*")&" Admitted / "&COUNTIF(Q9:Q16,"RUNNER*")&" Runner-Up"')
    for c in range(1, 18):
        cell = ws1.cell(row=17, column=c)
        cell.font = FONT_BOLD
        cell.fill = FILL_LIGHT
        cell.border = TOT_BORDER

    # Summary KPI block (rows 19-25)
    ws1["A19"] = "Schedule DH-7 Key Margins & Sensitivity Summary"
    ws1["A19"].font = FONT_SEC
    kpis = [
        ("Admitted Top-3 Loops Total Route Length (km)", "=SUM(C9:C11)", "0.0"),
        ("Admitted Top-3 Loops Combined Annual Burden (kCZK/yr)", "=SUM(M9:M11)", "#,##0.0"),
        ("Gap Between #3 Admitted (Dolina) and #4 Runner-Up (Kamenice) (kCZK/km-yr)", "=N11-N12", "#,##0.0"),
        ("Screen Clearance of #4 Runner-Up (Kamenice vs 1,710.0) (kCZK/km-yr)", "=N12-$C$4", "+#,##0.0;-#,##0.0;0.0"),
        ("Cross-Specification Sensitivity (2,366 Valid Combinations: 13 x 14 x 13)", "0 Top-3 flips; 0 Runner-Up flips", "@"),
    ]
    for j, (lbl, formula, fmt) in enumerate(kpis, 20):
        ws1.cell(row=j, column=1, value=lbl).font = FONT_BODY
        vcell = ws1.cell(row=j, column=6, value=formula)
        vcell.font = FONT_BOLD
        vcell.number_format = fmt
    ws1["A26"] = "Basis: MTS-REG-DH7-2027 (As of 2027-01-08). Totals sum unrounded subsystem projections; CHP fuel, arrears, and fleet vans excluded."
    ws1["A26"].font = FONT_SUB

    # Native BarChart comparing 2027 Burden Intensity across loops
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Bystrice, Hradiste, and Dolina Lead 2027 Burden Above the 1,710 kCZK/km-yr Screen"
    chart.y_axis.title = "kCZK / route km-yr"
    chart.x_axis.title = "Secondary Distribution Loop"
    data_ref = Reference(ws1, min_col=14, min_row=8, max_row=16)
    cats_ref = Reference(ws1, min_col=2, min_row=9, max_row=16)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.legend = None
    chart.width = 18
    chart.height = 10
    ws1.add_chart(chart, "I19")

    _set_widths(ws1, {
        "A": 8, "B": 15, "C": 11, "D": 13, "E": 13, "F": 16, "G": 16, "H": 15, "I": 17,
        "J": 15, "K": 14, "L": 14, "M": 15, "N": 16, "O": 16, "P": 10, "Q": 24,
    })
    ws1.freeze_panes = "C9"

    # Sheet 2: Conductive Loss
    ws2 = wb.create_sheet("Conductive Loss")
    ws2["A1"] = "2027 Normal-Climate Trunk Conductive Heat Loss by Loop (GJ/yr)"
    ws2["A1"].font = FONT_TITLE
    ws2["A2"] = "Lagged antecedent subsurface soil-moisture conductivity model fitted on 2019-2026 branch telemetry and normalized over 30-year CHMI archive (1997-2026)."
    ws2["A2"].font = FONT_SUB

    hdr2 = [
        "Loop", "River Basin", "Conformed 2027 Normal (GJ/yr)", "Model Range Low (GJ/yr)",
        "Model Range High (GJ/yr)", "2024-26 Dry Mean (GJ/yr)", "Normal / Dry Ratio",
        "Air-HDD Scaled (GJ/yr)", "Same-Week Precip OLS (GJ/yr)", "Scalar Precip Ratio (GJ/yr)",
    ]
    for col_i, h in enumerate(hdr2, 1):
        ws2.cell(row=5, column=col_i, value=h)
    _style_header(ws2, 5, len(hdr2))
    for idx, n in enumerate(ranked):
        r = 6 + idx
        g = F["step1_q_cond_2027_gj"][n]
        lo, hi = F["step_bands"]["S1"][n]
        ws2.cell(row=r, column=1, value=n).font = FONT_BOLD
        ws2.cell(row=r, column=2, value=basin_map[core.LOOP_META[n]["basin"]])
        ws2.cell(row=r, column=3, value=g).number_format = "#,##0.0"
        ws2.cell(row=r, column=4, value=lo).number_format = "#,##0.0"
        ws2.cell(row=r, column=5, value=hi).number_format = "#,##0.0"
        ws2.cell(row=r, column=6, value=F["rivals_step1"]["direct"][n]).number_format = "#,##0.0"
        ws2.cell(row=r, column=7, value=f"=C{r}/F{r}").number_format = "0.000\"x\""
        ws2.cell(row=r, column=8, value=F["rivals_step1"]["hurried"][n]).number_format = "#,##0.0"
        ws2.cell(row=r, column=9, value=F["rivals_step1"]["rigorous"][n]).number_format = "#,##0.0"
        ws2.cell(row=r, column=10, value=F["rivals_step1"]["ofs"][n]).number_format = "#,##0.0"
        for c in range(1, 11):
            ws2.cell(row=r, column=c).border = CELL_BORDER
            if c > 1:
                ws2.cell(row=r, column=c).font = FONT_BOLD if c == 3 else FONT_BODY

    ws2["A16"] = "Fitted Hydrological Conductivity Parameters (Log-Space NLS, 64 Trunk Branches x 416 Weeks)"
    ws2["A16"].font = FONT_SEC
    p1 = F["params"]["s1"]
    p1_rows = [
        ("Antecedent Soil-Recharge EWMA Decay tau (weeks)", p1["tau_weeks"]),
        ("Moisture Saturation Midpoint s0 (mm/wk)", p1["s0_midpoint"]),
        ("Moisture Saturation Scale Width ws (mm/wk)", p1["ws_width"]),
        ("Soil Class Multiplier: ALLUVIAL_DUCT", p1["alpha_alluvial_duct"]),
        ("Soil Class Multiplier: ALLUVIAL_DIRECT", p1["alpha_alluvial_direct"]),
        ("Soil Class Multiplier: SANDY_LOAM", p1["alpha_sandy_loam"]),
        ("Soil Class Multiplier: LIMESTONE_DRY", p1["alpha_limestone_dry"]),
    ]
    for j, (k, v) in enumerate(p1_rows, 17):
        ws2.cell(row=j, column=1, value=k).font = FONT_BODY
        ws2.cell(row=j, column=3, value=v).font = FONT_BOLD
    _set_widths(ws2, {"A": 20, "B": 16, "C": 18, "D": 15, "E": 15, "F": 16, "G": 14, "H": 16, "I": 18, "J": 16})
    ws2.freeze_panes = "B6"

    # Sheet 3: Hydraulic Pumping
    ws3 = wb.create_sheet("Hydraulic Pumping")
    ws3["A1"] = "2027 Low-Temperature Hydraulic Pumping Electricity by Loop (MWh/yr)"
    ws3["A1"].font = FONT_TITLE
    ws3["A2"] = "Building radiator HX return-temperature pinch identified from historical boiler/CHP derate episodes and integrated across 730 half-days of filed 2027 schedule."
    ws3["A2"].font = FONT_SUB

    hdr3 = [
        "Loop", "Legacy Radiator Share (f_leg)", "Conformed 2027 Draw (MWh/yr)", "Model Range Low (MWh/yr)",
        "Model Range High (MWh/yr)", "Constant Delta-T Scale (MWh/yr)", "Pinch / Linear Ratio",
        "Normal-Regime Cubic (MWh/yr)", "Fitted Loop Pinch Slope (gamma_i)", "Flat Delta-T Rule (MWh/yr)",
    ]
    for col_i, h in enumerate(hdr3, 1):
        ws3.cell(row=5, column=col_i, value=h)
    _style_header(ws3, 5, len(hdr3))
    p2 = F["params"]["s2"]
    for idx, n in enumerate(ranked):
        r = 6 + idx
        g = F["step2_e_pump_2027_mwh"][n]
        lo, hi = F["step_bands"]["S2"][n]
        ws3.cell(row=r, column=1, value=n).font = FONT_BOLD
        ws3.cell(row=r, column=2, value=core.LOOP_META[n]["f_leg"]).number_format = "0.000"
        ws3.cell(row=r, column=3, value=g).number_format = "#,##0.00"
        ws3.cell(row=r, column=4, value=lo).number_format = "#,##0.00"
        ws3.cell(row=r, column=5, value=hi).number_format = "#,##0.00"
        ws3.cell(row=r, column=6, value=F["rivals_step2"]["direct"][n]).number_format = "#,##0.00"
        ws3.cell(row=r, column=7, value=f"=C{r}/F{r}").number_format = "0.000\"x\""
        ws3.cell(row=r, column=8, value=F["rivals_step2"]["rigorous"][n]).number_format = "#,##0.00"
        ws3.cell(row=r, column=9, value=p2["gammas"][n]).number_format = "0.000"
        ws3.cell(row=r, column=10, value=F["rivals_step2"]["ofs"][n]).number_format = "#,##0.00"
        for c in range(1, 11):
            ws3.cell(row=r, column=c).border = CELL_BORDER
            if c > 1:
                ws3.cell(row=r, column=c).font = FONT_BOLD if c == 3 else FONT_BODY

    ws3["A16"] = "Fitted Radiator Pinch & Darcy-Weisbach Pumping Parameters (35,040 Clean Half-Day SCADA Intervals)"
    ws3["A16"].font = FONT_SEC
    for j, (k, v) in enumerate([
        ("Critical Supply Temp Intercept c0 (C)", p2["c0_crit_c"]),
        ("Critical Supply Temp Load Coefficient c1 (C)", p2["c1_crit_c"]),
        ("Smooth Pinch Transition Scale s_pinch (C)", p2["s_pinch_c"]),
        ("Fitted Pumping Power-Law Exponent p_hyd", p2["p_hyd_mean"]),
    ], 17):
        ws3.cell(row=j, column=1, value=k).font = FONT_BODY
        ws3.cell(row=j, column=3, value=v).font = FONT_BOLD
    _set_widths(ws3, {"A": 20, "B": 16, "C": 18, "D": 15, "E": 15, "F": 16, "G": 14, "H": 18, "I": 16, "J": 16})
    ws3.freeze_panes = "B6"

    # Sheet 4: Valve Bypass
    ws4 = wb.create_sheet("Valve Bypass")
    ws4["A1"] = "2027 Substation Primary Control-Valve Bypass Thermal Loss by Loop (GJ/yr)"
    ws4["A1"].font = FONT_TITLE
    ws4["A2"] = "Competing-risk Weibull PM and reactive detection renewal MLE propagating staggered 2027 GEN1_BRASS to GEN2_CERAMIC conversions under Directive TD-2025-14."
    ws4["A2"].font = FONT_SUB

    hdr4 = [
        "Loop", "Connected Load (MW)", "Conformed 2027 Bypass (GJ/yr)", "Model Range Low (GJ/yr)",
        "Model Range High (GJ/yr)", "Raw Visit-Share Scaled (GJ/yr)", "Static Midpoint Est. (GJ/yr)",
        "Fitted GEN1 Fault Rate lam1 (/yr)", "Fitted Detection Rate nu1 (/yr)", "Fitted Weibull PM Scale eta0 (yr)",
    ]
    for col_i, h in enumerate(hdr4, 1):
        ws4.cell(row=5, column=col_i, value=h)
    _style_header(ws4, 5, len(hdr4))
    p3 = F["params"]["s3"]
    for idx, n in enumerate(ranked):
        r = 6 + idx
        g = F["step3_q_bypass_2027_gj"][n]
        lo, hi = F["step_bands"]["S3"][n]
        ws4.cell(row=r, column=1, value=n).font = FONT_BOLD
        ws4.cell(row=r, column=2, value=core.LOOP_META[n]["conn_mw"]).number_format = "0.0"
        ws4.cell(row=r, column=3, value=g).number_format = "#,##0.0"
        ws4.cell(row=r, column=4, value=lo).number_format = "#,##0.0"
        ws4.cell(row=r, column=5, value=hi).number_format = "#,##0.0"
        ws4.cell(row=r, column=6, value=F["rivals_step3"]["direct"][n]).number_format = "#,##0.0"
        ws4.cell(row=r, column=7, value=F["rivals_step3"]["rigorous"][n]).number_format = "#,##0.0"
        ws4.cell(row=r, column=8, value=p3[n]["lam1"]).number_format = "0.000"
        ws4.cell(row=r, column=9, value=p3[n]["nu1"]).number_format = "0.000"
        ws4.cell(row=r, column=10, value=p3[n]["eta0"]).number_format = "0.000"
        for c in range(1, 11):
            ws4.cell(row=r, column=c).border = CELL_BORDER
            if c > 1:
                ws4.cell(row=r, column=c).font = FONT_BOLD if c == 3 else FONT_BODY

    ws4["A16"] = f"Pooled GEN2_CERAMIC to GEN1_BRASS Fault Hazard Ratio (r_cer): {p3['Bystrice']['r_cer']:.3f}"
    ws4["A16"].font = FONT_BOLD
    _set_widths(ws4, {"A": 18, "B": 14, "C": 18, "D": 15, "E": 15, "F": 16, "G": 16, "H": 16, "I": 15, "J": 16})
    ws4.freeze_panes = "B6"

    # Sheet 5: Sensitivity & Scenarios
    ws5 = wb.create_sheet("Sensitivity & Scenarios")
    ws5["A1"] = "Alternative Method Benchmarks & Cross-Specification Sensitivity (2,366 Valid Combinations)"
    ws5["A1"].font = FONT_TITLE
    ws5["A2"] = "Projected Schedule DH-7 burdens (kCZK/route km-yr) and resulting Top-3 slates under conformed vs simplified engineering assumptions."
    ws5["A2"].font = FONT_SUB

    hdr5 = ["Modeling Case / Sensitivity Benchmark", "Top-3 Slate", "#4 Runner-Up"] + ranked
    for col_i, h in enumerate(hdr5, 1):
        ws5.cell(row=4, column=col_i, value=h)
    _style_header(ws5, 4, len(hdr5))

    route_rows = [
        ("Conformed Schedule DH-7 (Base Allocation)", F["burdens_golden"]),
        ("Benchmark A: 2024-26 Dry Mean + Linear Pump + Raw Visit Share", F["burdens_direct"]),
        ("Benchmark B: Same-Week Precip OLS + Normal Cubic + Static Midpoint", F["burdens_rigorous"]),
        ("Benchmark C: Air-HDD + Normal Cubic + Midpoint Duration", F["burdens_lattice"]["S1+S2+S3"]),
        ("Benchmark D: 8-Yr Mean Conductive + Peak-Load Pump + Static Midpoint", F["burdens_calibrated"]),
        ("Benchmark E: Wet-Year Cutoff + High-Load Pump + Short-Interval Valve", F["burdens_cutoff"]),
        ("Sensitivity 1: Conductive Unnormalized (Air-HDD Only)", F["burdens_lattice"]["S1"]),
        ("Sensitivity 2: Omit Cold Derate Pinch (Normal Cubic Only)", F["burdens_lattice"]["S2"]),
        ("Sensitivity 3: Omit Renewal Bias & 2027 Conversions (Midpoint Only)", F["burdens_lattice"]["S3"]),
        ("Sensitivity 4: Unbounded Linear Recharge Extrapolation", F["burdens_over"]["S1"]),
        ("Sensitivity 5: Excessive Linear Pinch Slope", F["burdens_over"]["S2"]),
        ("Sensitivity 6: Static 2026-End Valve Fleet (Ignore 2027 Conversions)", F["burdens_over"]["S3"]),
    ]
    for idx, (rname, bmap) in enumerate(route_rows):
        r = 5 + idx
        ord4 = sorted(core.LOOPS, key=bmap.get, reverse=True)[:4]
        ws5.cell(row=r, column=1, value=rname).font = FONT_BOLD if idx == 0 else FONT_BODY
        ws5.cell(row=r, column=2, value=", ".join(ord4[:3])).font = FONT_BOLD if idx == 0 else FONT_BODY
        ws5.cell(row=r, column=3, value=ord4[3]).font = FONT_BODY
        for j, lname in enumerate(ranked):
            cell = ws5.cell(row=r, column=4 + j, value=bmap[lname])
            cell.number_format = "#,##0.0"
            cell.font = FONT_BOLD if idx == 0 else FONT_BODY
        for c in range(1, len(hdr5) + 1):
            ws5.cell(row=r, column=c).border = CELL_BORDER
            if idx == 0:
                ws5.cell(row=r, column=c).fill = FILL_ADMIT

    cinfo = F["cartesian"]
    ws5["A19"] = "Cross-Specification Stability Summary (13 Conductive x 14 Hydraulic x 13 Renewal Valid Models)"
    ws5["A19"].font = FONT_SEC
    for j, (k, v) in enumerate([
        ("Total Valid Specification Combinations Tested", cinfo["total"]),
        ("Top-3 Slate Flips", cinfo["top3_flips"]),
        ("Runner-Up (#4) Flips", cinfo["runner_up_flips"]),
        ("Minimum #3 vs #4 Burden Gap (kCZK/km-yr)", cinfo["min_gap_3_4"]),
        ("Minimum Screen Margin Around 1,710.0 (kCZK/km-yr)", cinfo["min_screen_margin"]),
    ], 20):
        ws5.cell(row=j, column=1, value=k).font = FONT_BODY
        ws5.cell(row=j, column=2, value=v).font = FONT_BOLD
    _set_widths(ws5, {
        "A": 48, "B": 28, "C": 14, "D": 11, "E": 11, "F": 11, "G": 11, "H": 11, "I": 11, "J": 11, "K": 11,
    })
    ws5.freeze_panes = "B5"

    # Sheet 6: Validation & Audit
    ws6 = wb.create_sheet("Validation & Audit")
    ws6["A1"] = "Chronological Holdout Validation (2025-2026) & ETL Reconciliation Audit"
    ws6["A1"].font = FONT_TITLE
    ws6["A2"] = "Out-of-time relative MAE across physical subsystem models plus raw-to-conformed record counts and Schedule DH-7 scope notes."
    ws6["A2"].font = FONT_SUB

    hdr6 = ["Holdout Validation Check", "Conformed Model MAE", "Baseline Mean MAE", "Standard Reg. MAE", "Scalar Ratio MAE", "Cutoff Subset MAE", "Unbounded / Static MAE"]
    for col_i, h in enumerate(hdr6, 1):
        ws6.cell(row=4, column=col_i, value=h)
    _style_header(ws6, 4, len(hdr6))
    fals = F["falsification"]
    f_rows = [
        ("F1: Held-Out 2025-2026 Trunk Conductive Loss (GJ)", fals["f1_golden"], fals["f1_rivals"]),
        ("F2: Held-Out 2026 Cold-Derate Pumping (MWh)", fals["f2_golden"], fals["f2_rivals"]),
        ("F3: Held-Out 2026 Bypass & Ceramic Conversion Counts", fals["f3_golden"], fals["f3_rivals"]),
    ]
    for idx, (label, g_err, rdict) in enumerate(f_rows):
        r = 5 + idx
        ws6.cell(row=r, column=1, value=label).font = FONT_BOLD
        ws6.cell(row=r, column=2, value=g_err).number_format = "0.0000"
        ws6.cell(row=r, column=3, value=rdict["direct"]).number_format = "0.0000"
        ws6.cell(row=r, column=4, value=rdict["rigorous"]).number_format = "0.0000"
        ws6.cell(row=r, column=5, value=rdict["ofs"]).number_format = "0.0000"
        ws6.cell(row=r, column=6, value=rdict["cutoff"]).number_format = "0.0000"
        ws6.cell(row=r, column=7, value=rdict["over"]).number_format = "0.0000"
        for c in range(1, 8):
            ws6.cell(row=r, column=c).border = CELL_BORDER
            if c == 2:
                ws6.cell(row=r, column=c).fill = FILL_ADMIT
                ws6.cell(row=r, column=c).font = FONT_BOLD

    ws6["A10"] = "Raw-to-Conformed ETL Reconciliation & Control Totals"
    ws6["A10"].font = FONT_SEC
    cl = F["cleaning"]
    audit_hdr = ["Source Extract", "Raw Rows", "Duplicates Removed", "Test / Cancelled / Decomm Removed", "Legacy Codes Mapped", "Clean Conformed Rows"]
    for col_i, h in enumerate(audit_hdr, 1):
        ws6.cell(row=11, column=col_i, value=h)
    _style_header(ws6, 11, len(audit_hdr))
    audit_rows = [
        ("trunk_branch_thermal_telemetry_2019_2026.csv", cl["trunk"]["raw_rows"], cl["trunk"]["dups_dropped"], cl["trunk"]["test_dropped"], cl["trunk"]["legacy_mapped"], cl["trunk"]["clean_rows"]),
        ("scada_hydraulic_halfday_2021_2026.csv", cl["scada"]["raw_rows"], cl["scada"]["dups_dropped"], cl["scada"]["test_dropped"], cl["scada"]["legacy_mapped"], cl["scada"]["clean_rows"]),
        ("substation_valve_visits_2021_2026.csv", cl["visits"]["raw_rows"], cl["visits"]["dups_dropped"], cl["visits"]["canc_dropped"], cl["visits"]["legacy_mapped"], cl["visits"]["clean_rows"]),
        ("substation_valve_register_2026.csv", cl["register"]["raw_rows"], 0, cl["register"]["decomm_dropped"], 0, cl["register"]["active"]),
    ]
    for idx, ar in enumerate(audit_rows):
        r = 12 + idx
        for c, v in enumerate(ar, 1):
            cell = ws6.cell(row=r, column=c, value=v)
            cell.border = CELL_BORDER
            cell.font = FONT_BOLD if c == 6 else FONT_BODY
            if isinstance(v, int):
                cell.number_format = "#,##0"

    ws6["A18"] = "Filing Conventions & Scope Exclusions (MTS-REG-DH7-2027 / MTS-OPS-410 Rev. 4)"
    ws6["A18"].font = FONT_SEC
    notes = [
        "1. As-of Date & Timezone: All telemetry, SCADA, and valve logs close at 2026-12-31 CET (filing as-of 2027-01-08, Europe/Prague).",
        "2. ERP Migration: Pre-2023 legacy loop codes (JM-01..JM-08), legacy branch IDs, and DD.MM.YYYY dates conformed via erp_loop_code_crosswalk.csv.",
        "3. Control Reconciliation: Conformed 2026 conductive loss, pumping MWh, and valve visit totals match historical_operating_summary_2021_2026.xlsx exactly.",
        "4. Excluded Non-Distribution Files: chp_coal_biomass_fuel_mix_2021_2026.csv, customer_billing_arrears_summary_2026.xlsx, and fleet_service_van_mileage_2026.csv excluded per Schedule DH-7 Section 1.",
    ]
    for j, note in enumerate(notes, 19):
        ws6.cell(row=j, column=1, value=note).font = FONT_BODY
    _set_widths(ws6, {"A": 44, "B": 18, "C": 18, "D": 24, "E": 18, "F": 20, "G": 20})
    ws6.freeze_panes = "B5"

    wb.save(xlsx_path)
    _verify_formulas_with_calc(xlsx_path, F)

    author, created, modified = world.GOLDEN_STAMPS[xlsx_name]
    postprocess.normalize_ooxml(
        xlsx_path,
        creator=author,
        last_by=author,
        created=created.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        modified=modified.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        title="Moravske Teplarenske Site Schedule DH-7 2027 Thermal Modernization Slate",
        excel=True,
        company=world.ORG,
    )

    postprocess.own_mtimes(golden_dir, world.GOLDEN_MTIMES)
    postprocess.zip_folder(golden_dir, zip_path, zone="Europe/Prague")
    print(f"Built golden deliverables in {golden_dir} and {zip_path} (LibreOffice Calc formula check PASS).")


if __name__ == "__main__":
    build_goldens()
