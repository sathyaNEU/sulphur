#!/usr/bin/env python3
"""Generate golden deliverables (CSV + 6-tab live-formula XLSX with native charts) and golden.zip for ag_task9."""
import csv
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile

from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
ROOT = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
CET = dt.timezone(dt.timedelta(hours=1))

NAVY = "1B365D"
SLATE = "335C67"
ICE = "EEF3F8"
RED_BG = "FDECEC"
AMBER_BG = "FFF6E0"
GREEN_BG = "EAF6EE"
BORDER_COLOR = "C5CEDB"

THIN_BORDER = Border(
    left=Side(style="thin", color=BORDER_COLOR),
    right=Side(style="thin", color=BORDER_COLOR),
    top=Side(style="thin", color=BORDER_COLOR),
    bottom=Side(style="thin", color=BORDER_COLOR),
)


def _style_title(ws, title, subtitle, max_col):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    c1 = ws.cell(row=1, column=1, value=title)
    c1.font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
    c1.fill = PatternFill("solid", fgColor=NAVY)
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 24
    c2 = ws.cell(row=2, column=1, value=subtitle)
    c2.font = Font(name="Calibri", size=9.5, italic=True, color="2B3A4A")
    c2.fill = PatternFill("solid", fgColor=ICE)
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 18


def _style_table_header(ws, row_idx, n_cols):
    fill = PatternFill("solid", fgColor=SLATE)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for col in range(1, n_cols + 1):
        cell = ws.cell(row=row_idx, column=col)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = THIN_BORDER
    ws.row_dimensions[row_idx].height = 26


def _apply_grid(ws, start_row, end_row, n_cols, num_fmts=None, bold_rows=None):
    num_fmts = num_fmts or {}
    bold_rows = bold_rows or set()
    for r in range(start_row, end_row + 1):
        is_b = r in bold_rows
        for col in range(1, n_cols + 1):
            cell = ws.cell(row=r, column=col)
            cell.border = THIN_BORDER
            cell.font = Font(name="Calibri", size=10, bold=is_b, color="111827")
            if col in num_fmts:
                cell.number_format = num_fmts[col]
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left" if col <= 3 else "center", vertical="center")
            if is_b:
                cell.fill = PatternFill("solid", fgColor=ICE)


def _autofit(ws, min_w=12, max_w=34):
    for col in ws.columns:
        col_l = get_column_letter(col[0].column)
        best = min_w
        for cell in col:
            if cell.row <= 2:
                continue
            val = str(cell.value or "")
            if val.startswith("="):
                best = max(best, 14)
            else:
                best = max(best, len(val) + 3)
        ws.column_dimensions[col_l].width = min(max_w, best)


def _verify_libreoffice_formulas(xlsx_path, expected_schedule):
    """Evaluate every live formula via LibreOffice headless Calc and assert 0 errors & exact values."""
    with tempfile.TemporaryDirectory() as tmpd:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmpd, xlsx_path],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        eval_path = os.path.join(tmpd, os.path.basename(xlsx_path))
        wb = load_workbook(eval_path, data_only=True)
        for ws in wb.worksheets:
            for row in ws.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and val.startswith("#"):
                        raise AssertionError(f"Formula error {val} in sheet {ws.title}")
        ws1 = wb["Executive_Schedule"]
        for i, (comp, exp_fb, exp_def) in enumerate(expected_schedule):
            r = 5 + i
            got_fb = float(ws1.cell(row=r, column=8).value)
            got_def = float(ws1.cell(row=r, column=11).value)
            assert abs(got_fb - exp_fb) < 0.02, f"Calc mismatch {comp} FB: {got_fb} vs {exp_fb}"
            assert abs(got_def - exp_def) < 0.02, f"Calc mismatch {comp} Def: {got_def} vs {exp_def}"


def generate_deliverables():
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    with open(FIGURES_PATH, encoding="utf-8") as f:
        fig = json.load(f)

    cd = fig["compartments"]
    order = fig["priority_order"]
    wm = fig["writeup_metrics"]
    fl = fig["falsification"]
    rt = fig["routes"]
    b = fig["bands"]

    # 1. CSV Deliverable: rijnmaas_freeboard_schedule_2027.csv
    csv_path = os.path.join(GOLDEN_DIR, "rijnmaas_freeboard_schedule_2027.csv")
    csv_headers = [
        "priority_rank", "compartment_code", "compartment_name",
        "static_clearance_cm", "seepage_head_rise_cm", "pump_storage_rise_cm",
        "expected_capex_gain_cm", "net_freeboard_2027_cm",
        "freeboard_band_low_cm", "freeboard_band_high_cm",
        "compliance_shortfall_cm", "statutory_tier",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(csv_headers)
        for c in order:
            d = cd[c]
            w.writerow([
                d["priority_rank"],
                c,
                d["compartment_name"],
                f"{d['static_clearance_cm']:.2f}",
                f"{d['c1_seepage_cm']:.2f}",
                f"{d['c2_pump_storage_cm']:.2f}",
                f"{d['c3_capex_gain_cm']:.2f}",
                f"{d['net_freeboard_cm']:.2f}",
                f"{d['band_low_cm']:.2f}",
                f"{d['band_high_cm']:.2f}",
                f"{d['compliance_shortfall_cm']:.2f}",
                d["statutory_tier"],
            ])

    # 2. XLSX Deliverable: rijnmaas_hydraulic_reconciliation_2027.xlsx (6 live-formula tabs + 2 native charts)
    wb = Workbook()

    # --- Tab 1: Executive_Schedule ---
    ws1 = wb.active
    ws1.title = "Executive_Schedule"
    ws1.views.sheetView[0].showGridLines = True
    _style_title(
        ws1,
        "Rijn-Maas Waterschap | 2027 Winter 1-in-100-Year Polder Freeboard Schedule",
        "Statutory Delta Safety Circular RMW-2027-04 | Emergency < 25.0 cm | Scheduled 25.0 to < 55.0 cm | Compliant >= 55.0 cm | Extract: 2026-10-31",
        12,
    )
    h1 = [
        "Priority Rank", "Compartment", "Compartment Name",
        "Static Clearance (cm)", "S1 Seepage Rise (cm)", "S2 Storm Storage (cm)",
        "S3 Expected Capex (cm)", "Net Freeboard 2027 (cm)",
        "Band Low (cm)", "Band High (cm)", "Compliance Shortfall (cm)", "Statutory Tier",
    ]
    for ci, text in enumerate(h1, start=1):
        ws1.cell(row=4, column=ci, value=text)
    _style_table_header(ws1, 4, 12)

    # Row indices on Tabs 2, 3, 4 match the exact priority_order (rows 5..11)!
    expected_calc = []
    for idx, c in enumerate(order):
        r = 5 + idx
        d = cd[c]
        ws1.cell(row=r, column=1, value=d["priority_rank"])
        ws1.cell(row=r, column=2, value=c)
        ws1.cell(row=r, column=3, value=d["compartment_name"])
        ws1.cell(row=r, column=4, value=round(d["static_clearance_cm"], 2))
        ws1.cell(row=r, column=5, value=f"=S1_Aquifer_Seepage!J{r}")
        ws1.cell(row=r, column=6, value=f"=S2_Storm_Storage!I{r}")
        ws1.cell(row=r, column=7, value=f"=S3_Capex_Slippage!G{r}")
        ws1.cell(row=r, column=8, value=f"=D{r}-E{r}-F{r}+G{r}")
        ws1.cell(row=r, column=9, value=round(d["band_low_cm"], 2))
        ws1.cell(row=r, column=10, value=round(d["band_high_cm"], 2))
        ws1.cell(row=r, column=11, value=f"=MAX(0,55-H{r})")
        ws1.cell(row=r, column=12, value=f'=IF(H{r}<25,"Emergency Reinforcement",IF(H{r}<55,"Scheduled Reinforcement","Compliant"))')
        expected_calc.append((c, d["net_freeboard_cm"], d["compliance_shortfall_cm"]))

    # Summary block rows 13..18
    ws1.cell(row=13, column=2, value="Summary Metric")
    ws1.cell(row=13, column=3, value="Definition / Scope")
    ws1.cell(row=13, column=8, value="Golden Value (cm)")
    ws1.cell(row=13, column=9, value="Band Low (cm)")
    ws1.cell(row=13, column=10, value="Band High (cm)")
    _style_table_header(ws1, 13, 12)

    summaries = [
        ("Emergency Group Mean", "Unweighted mean of KRIM-OOST, ALBL-NOORD, PUTT-MIDD", "=AVERAGE(H5:H7)", b["A_emergency_group_mean_cm"]),
        ("Compliant Group Mean", "Unweighted mean of VOOR-WEST, HOEK-ZUID", "=AVERAGE(H10:H11)", b["A_compliant_group_mean_cm"]),
        ("Network Mean Freeboard", "Unweighted mean across all 7 active compartments", "=AVERAGE(H5:H11)", b["A_network_mean_freeboard_cm"]),
        ("Total Compliance Shortfall", "Cumulative shortfall below 55.0 cm across all 7 compartments", "=SUM(K5:K11)", b["A_total_compliance_deficit_cm"]),
        ("C1: ALBL-NOORD Seepage Rise", "Critical Component 1 (S1 dual-aquifer seepage)", "=E6", b["C1_albl_seepage_head_cm"]),
        ("C2: KRIM-OOST Storm Storage", "Critical Component 2 (S2 hourly H-Q storage replay)", "=F5", b["C2_krim_pump_storage_cm"]),
        ("C3: VOOR - PUTT Capex Spread", "Critical Component 3 (S3 right-censored capex spread)", "=G10-G7", b["C3_voor_minus_putt_capex_spread_cm"]),
    ]
    for s_i, (lbl, desc, fml, bnd) in enumerate(summaries):
        r = 14 + s_i
        ws1.cell(row=r, column=2, value=lbl)
        ws1.cell(row=r, column=3, value=desc)
        ws1.cell(row=r, column=8, value=fml)
        ws1.cell(row=r, column=9, value=round(bnd[0], 2))
        ws1.cell(row=r, column=10, value=round(bnd[1], 2))

    _apply_grid(ws1, 5, 11, 12, num_fmts={1: "0", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00", 8: "0.00", 9: "0.00", 10: "0.00", 11: "0.00"})
    for idx, c in enumerate(order):
        r = 5 + idx
        tier = cd[c]["statutory_tier"]
        fill_hex = RED_BG if "Emergency" in tier else (AMBER_BG if "Scheduled" in tier else GREEN_BG)
        ws1.cell(row=r, column=12).fill = PatternFill("solid", fgColor=fill_hex)
    _apply_grid(ws1, 14, 20, 12, num_fmts={8: "0.00", 9: "0.00", 10: "0.00"}, bold_rows={16, 17})

    # Native BarChart 1 on Executive_Schedule (rows 22..38)
    chart1 = BarChart()
    chart1.type = "col"
    chart1.title = "Projected 2027 1-in-100-Year Net Freeboard by Compartment (cm)"
    chart1.y_axis.title = "Net Freeboard Margin (cm)"
    chart1.x_axis.title = "Polder Compartment (Priority Order)"
    chart1.add_data(Reference(ws1, min_col=8, min_row=4, max_row=11), titles_from_data=True)
    chart1.set_categories(Reference(ws1, min_col=2, min_row=5, max_row=11))
    chart1.legend = None
    chart1.width = 18
    chart1.height = 9.5
    ws1.add_chart(chart1, "B22")

    # --- Tab 2: S1_Aquifer_Seepage ---
    ws2 = wb.create_sheet("S1_Aquifer_Seepage")
    _style_title(
        ws2,
        "S1 Reconciliation | Dual-Aquifer Subsurface Seepage Head Rise (D1 + D2 + D2b + D6)",
        "Length-weighted breached Pleistocene coarse-sand vs intact Holocene peat transmission slopes applied to statutory surge excess",
        12,
    )
    h2 = [
        "Priority Rank", "Compartment", "Perimeter (km)", "Deep Breached Length (%)",
        "Unweighted Seg Count (%)", "Shallow Slope (cm/cm)", "Deep Slope (cm/cm)",
        "Effective Slope (cm/cm)", "Design Surge Excess (cm)", "C1 Golden Seepage (cm)",
        "Reflex Pooled BH (cm)", "Obs Ditch Cl- Spike (mg/L)",
    ]
    for ci, text in enumerate(h2, start=1):
        ws2.cell(row=4, column=ci, value=text)
    _style_table_header(ws2, 4, 12)
    for idx, c in enumerate(order):
        r = 5 + idx
        d = cd[c]
        ws2.cell(row=r, column=1, value=d["priority_rank"])
        ws2.cell(row=r, column=2, value=c)
        ws2.cell(row=r, column=3, value=round(d["total_perimeter_km"], 2))
        ws2.cell(row=r, column=4, value=round(d["w_deep_km_pct"] / 100.0, 4))
        ws2.cell(row=r, column=5, value=round(d["w_deep_cnt_pct"] / 100.0, 4))
        ws2.cell(row=r, column=6, value=round(d["b_shallow"], 5))
        ws2.cell(row=r, column=7, value=round(d["b_deep"], 5))
        ws2.cell(row=r, column=8, value=f"=D{r}*G{r}+(1-D{r})*F{r}")
        ws2.cell(row=r, column=9, value=round(d["design_surge_excess_cm"], 1))
        ws2.cell(row=r, column=10, value=f"=H{r}*I{r}")
        ws2.cell(row=r, column=11, value=round(d["c1_seepage_cm"] - (fig["lattice"]["S1"]["members"][c] - d["net_freeboard_cm"]), 2))
        ws2.cell(row=r, column=12, value=round(d["mean_cl_spike_mgl"], 1))
    _apply_grid(ws2, 5, 11, 12, num_fmts={1: "0", 3: "0.00", 4: "0.0%", 5: "0.0%", 6: "0.0000", 7: "0.0000", 8: "0.0000", 9: "0.0", 10: "0.00", 11: "0.00", 12: "0.0"})

    # --- Tab 3: S2_Storm_Storage ---
    ws3 = wb.create_sheet("S2_Storm_Storage")
    _style_title(
        ws3,
        "S2 Reconciliation | Hourly Tide-Locked Sluice & Head-Derated Pump Storage Replay (D1 + D3 + D5b + D6)",
        "72-hour statutory 1-in-100-year unsteady mass balance against open-water storage area (100 m3/cm per ha)",
        10,
    )
    h3 = [
        "Priority Rank", "Compartment", "Open-Water Area (ha)", "Storage Vol per cm (m3)",
        "72h Sluice Lock-Out (hrs)", "Pump Flow @ 350cm Lift (m3/s)",
        "Nameplate Sluice+Pump Replay (cm)", "Reflex Mean-Tide Balance (cm)",
        "C2 Golden Storage Rise (cm)", "S2 Shortcut Error (cm)",
    ]
    for ci, text in enumerate(h3, start=1):
        ws3.cell(row=4, column=ci, value=text)
    _style_table_header(ws3, 4, 10)
    for idx, c in enumerate(order):
        r = 5 + idx
        d = cd[c]
        c2_ref = round(d["c2_pump_storage_cm"] - (fig["lattice"]["S2"]["members"][c] - d["net_freeboard_cm"]), 2)
        c2_ofs = round(d["c2_pump_storage_cm"] - (rt["ofs_s2"]["members"][c] - d["net_freeboard_cm"]), 2)
        ws3.cell(row=r, column=1, value=d["priority_rank"])
        ws3.cell(row=r, column=2, value=c)
        ws3.cell(row=r, column=3, value=round(d["area_ha"], 1))
        ws3.cell(row=r, column=4, value=f"=C{r}*100")
        ws3.cell(row=r, column=5, value=d["lockout_hours_72h"])
        ws3.cell(row=r, column=6, value=round(d["q_pump_at_350cm"], 2))
        ws3.cell(row=r, column=7, value=c2_ofs)
        ws3.cell(row=r, column=8, value=c2_ref)
        ws3.cell(row=r, column=9, value=round(d["c2_pump_storage_cm"], 2))
        ws3.cell(row=r, column=10, value=f"=I{r}-H{r}")
    _apply_grid(ws3, 5, 11, 10, num_fmts={1: "0", 3: "0.0", 4: "#,##0", 5: "0", 6: "0.00", 7: "0.00", 8: "0.00", 9: "0.00", 10: "0.00"})

    # --- Tab 4: S3_Capex_Slippage ---
    ws4 = wb.create_sheet("S3_Capex_Slippage")
    _style_title(
        ws4,
        "S3 Reconciliation | Right-Censored 2027 Civil-Works Commissioning Schedule (D4 + D5a)",
        f"Weibull AFT interactive survival model fitted to {fig['conformance']['d4_contract_rows']} contracts as of 2026-10-31 applied to 14 ACTIVE 2027 projects before 1 Nov 2027",
        9,
    )
    h4 = [
        "Priority Rank", "Compartment", "Planned 2027 Gain (cm)", "Reflex Pooled KM (cm)",
        "OFS Closed-Only (cm)", "Effective On-Time Share", "C3 Expected Gain (cm)",
        "Over-Credit vs Planned (cm)", "Over-Credit vs Reflex (cm)",
    ]
    for ci, text in enumerate(h4, start=1):
        ws4.cell(row=4, column=ci, value=text)
    _style_table_header(ws4, 4, 9)
    # Project-level detail below rows 15..28 so C3 compartment sums dynamically via SUMIF!
    ws4.cell(row=14, column=1, value="Project ID")
    ws4.cell(row=14, column=2, value="Compartment")
    ws4.cell(row=14, column=3, value="Work Class")
    ws4.cell(row=14, column=4, value="Permit Regime")
    ws4.cell(row=14, column=5, value="Planned Date")
    ws4.cell(row=14, column=6, value="Slack to 1 Nov 2027 (d)")
    ws4.cell(row=14, column=7, value="Certified Gain (cm)")
    ws4.cell(row=14, column=8, value="P(On-Time)")
    ws4.cell(row=14, column=9, value="Expected Gain (cm)")
    _style_table_header(ws4, 14, 9)

    for p_i, p in enumerate(wm["s3_projects"]):
        pr = 15 + p_i
        ws4.cell(row=pr, column=1, value=p["project_id"])
        ws4.cell(row=pr, column=2, value=p["compartment_code"])
        ws4.cell(row=pr, column=3, value=p["work_class"])
        ws4.cell(row=pr, column=4, value=p["permit_regime"])
        ws4.cell(row=pr, column=5, value=p["planned_date"])
        ws4.cell(row=pr, column=6, value=p["slack_days"])
        ws4.cell(row=pr, column=7, value=round(p["gain_cm"], 2))
        ws4.cell(row=pr, column=8, value=round(p["prob_on_time"], 6))
        ws4.cell(row=pr, column=9, value=f"=G{pr}*H{pr}")

    for idx, c in enumerate(order):
        r = 5 + idx
        d = cd[c]
        c3_ref = round(d["c3_capex_gain_cm"] + (fig["lattice"]["S3"]["members"][c] - d["net_freeboard_cm"]), 2)
        c3_ofs = round(d["c3_capex_gain_cm"] + (rt["ofs_s3"]["members"][c] - d["net_freeboard_cm"]), 2)
        ws4.cell(row=r, column=1, value=d["priority_rank"])
        ws4.cell(row=r, column=2, value=c)
        ws4.cell(row=r, column=3, value=f'=SUMIF($B$15:$B$28,B{r},$G$15:$G$28)')
        ws4.cell(row=r, column=4, value=c3_ref)
        ws4.cell(row=r, column=5, value=c3_ofs)
        ws4.cell(row=r, column=6, value=f"=G{r}/C{r}")
        ws4.cell(row=r, column=7, value=f'=SUMIF($B$15:$B$28,B{r},$I$15:$I$28)')
        ws4.cell(row=r, column=8, value=f"=C{r}-G{r}")
        ws4.cell(row=r, column=9, value=f"=D{r}-G{r}")

    _apply_grid(ws4, 5, 11, 9, num_fmts={1: "0", 3: "0.00", 4: "0.00", 5: "0.00", 6: "0.0%", 7: "0.00", 8: "0.00", 9: "0.00"})
    _apply_grid(ws4, 15, 28, 9, num_fmts={6: "0", 7: "0.00", 8: "0.0%", 9: "0.00"})

    # --- Tab 5: Falsification_Diagnostics ---
    ws5 = wb.create_sheet("Falsification_Diagnostics")
    _style_title(
        ws5,
        "Native-Unit 2021-2026 Hydrological & Closeout Falsification (F1-F3)",
        "Out-of-target validation checks: ditch brackish chloride spikes (mg/L), 2025-2026 24h gale canal rises (cm), mature 120d closeouts (pp)",
        6,
    )
    h5 = ["Modeling Route", "F1 Chloride RMSE (mg/L)", "F2 2025-26 Storm RMSE (cm)", "F3 Mature 120d RMSE (pp)", "Composite Error Index (x Golden)", "2027 Tier Call"]
    for ci, text in enumerate(h5, start=1):
        ws5.cell(row=4, column=ci, value=text)
    _style_table_header(ws5, 4, 6)
    fal_rows = [
        ("Golden (Layered S1 + Hourly H-Q S2 + Censored S3)", fl["F1_golden_mgl"], fl["F2_golden_cm"], fl["F3_golden_pp"], fl["composite_golden"], "Right (3 Emergency / 2 Scheduled / 2 Compliant)"),
        ("One-Fact Shortcuts Combined (Count + Lockout-Only + Closed-Only)", fl["F1_ofs_mgl"], fl["F2_ofs_cm"], fl["F3_ofs_pp"], fl["composite_ofs"], "Wrong (misses Emergency calls & C1-C3)"),
        ("Rigorous Standard / Reflex (Pooled BH + Mean Tide + Pooled KM)", fl["F1_reflex_mgl"], fl["F2_reflex_cm"], fl["F3_reflex_pp"], fl["composite_rigorous"], "Wrong (0 Emergency / 5 open compartments missed)"),
        ("Direct Static Face-Value (Zero Seepage + Nameplate + 100% Capex)", fl["F1_direct_mgl"], fl["F2_direct_cm"], fl["F3_direct_pp"], fl["composite_direct"], "Wrong (7 Compliant / 0 Emergency)"),
        ("Over-Correction Cutoff (Deep Upper + Zero Pump + Zero Capex)", fl["F1_over_mgl"], fl["F2_over_cm"], fl["F3_over_pp"], fl["composite_over"], "Wrong (7 Emergency)"),
    ]
    for fi, (nm, f1v, f2v, f3v, cv, call_s) in enumerate(fal_rows):
        r = 5 + fi
        ws5.cell(row=r, column=1, value=nm)
        ws5.cell(row=r, column=2, value=round(f1v, 2))
        ws5.cell(row=r, column=3, value=round(f2v, 2))
        ws5.cell(row=r, column=4, value=round(f3v, 2))
        ws5.cell(row=r, column=5, value=round(cv, 2))
        ws5.cell(row=r, column=6, value=call_s)
    _apply_grid(ws5, 5, 9, 6, num_fmts={2: "0.00", 3: "0.00", 4: "0.00", 5: "0.00"}, bold_rows={5})

    chart2 = BarChart()
    chart2.type = "col"
    chart2.title = "Composite Native-Unit Falsification Error Relative to Golden (Lower is Better)"
    chart2.y_axis.title = "Composite Error Multiple (x Golden)"
    chart2.add_data(Reference(ws5, min_col=5, min_row=4, max_row=9), titles_from_data=True)
    chart2.set_categories(Reference(ws5, min_col=1, min_row=5, max_row=9))
    chart2.legend = None
    chart2.width = 18
    chart2.height = 9.0
    ws5.add_chart(chart2, "A12")

    # --- Tab 6: Sensitivity_Variants ---
    ws6 = wb.create_sheet("Sensitivity_Variants")
    _style_title(
        ws6,
        f"Cross-Specification Sensitivity Battery ({wm['n_variants']} Variants, {wm['n_cart_combos']} Cartesian Combos, {wm['n_cart_flips']} Tier Flips)",
        "Every honest parametric and nonparametric estimator across S1, S2, and S3 files the exact same 7-compartment statutory schedule",
        11,
    )
    h6 = ["Variant ID", "KRIM-OOST", "ALBL-NOORD", "PUTT-MIDD", "SCHI-DOCK", "BIES-RIV", "VOOR-WEST", "HOEK-ZUID", "C1 (cm)", "C2 (cm)", "C3 Spread (cm)"]
    for ci, text in enumerate(h6, start=1):
        ws6.cell(row=4, column=ci, value=text)
    _style_table_header(ws6, 4, 11)
    for vi, (vk, vv) in enumerate(sorted(fig["variants"].items())):
        r = 5 + vi
        ws6.cell(row=r, column=1, value=vk)
        for ci_c, c in enumerate(order, start=2):
            ws6.cell(row=r, column=ci_c, value=round(vv["vals"][c], 2))
        ws6.cell(row=r, column=9, value=round(vv["figs"]["C1_albl_seepage_head_cm"], 2))
        ws6.cell(row=r, column=10, value=round(vv["figs"]["C2_krim_pump_storage_cm"], 2))
        ws6.cell(row=r, column=11, value=round(vv["figs"]["C3_voor_minus_putt_capex_spread_cm"], 2))
    last_v = 4 + len(fig["variants"])
    _apply_grid(ws6, 5, last_v, 11, num_fmts={i: "0.00" for i in range(2, 12)})

    for ws in wb.worksheets:
        _autofit(ws)

    xlsx_path = os.path.join(GOLDEN_DIR, "rijnmaas_hydraulic_reconciliation_2027.xlsx")
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        "Pieter van Dijk",
        "Anouk Vermeer",
        "2026-10-30T11:20:00Z",
        "2026-10-31T10:05:00Z",
        excel=True,
        company="Rijn-Maas Waterschap",
    )

    _verify_libreoffice_formulas(xlsx_path, expected_calc)

    golden_mtimes = {
        "rijnmaas_freeboard_schedule_2027.csv": dt.datetime(2026, 10, 31, 11, 18, 12, tzinfo=CET),
        "rijnmaas_hydraulic_reconciliation_2027.xlsx": dt.datetime(2026, 10, 31, 11, 42, 30, tzinfo=CET),
    }
    postprocess.own_mtimes(GOLDEN_DIR, golden_mtimes)
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Amsterdam")
    print(f"Built {GOLDEN_ZIP} (CSV + 6-tab live-formula XLSX verified via LibreOffice Calc).")


if __name__ == "__main__":
    generate_deliverables()
