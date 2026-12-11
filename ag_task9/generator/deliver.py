#!/usr/bin/env python3
"""Build golden deliverables for ag_task9 v3: linked Calc-cached Excel workbook + JSON levee mandate register."""
from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

import lxml.etree as ET
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
XLSX_NAME = "bcrbfa_2027_freshet_stage_model.xlsx"
JSON_NAME = "bcrbfa_2027_levee_mandates.json"
ORG = "British Columbia River Basin Flood Authority"

NAVY = "1B365D"
SLATE = "475569"
ICE = "EDF2F8"
ZEBRA = "F8FAFC"
RED_BG = "FEE2E2"
RED_FG = "991B1B"
GREEN_BG = "DCFCE7"
GREEN_FG = "166534"
BORDER_C = "CBD5E1"
THIN = Side(style="thin", color=BORDER_C)
MED = Side(style="medium", color=NAVY)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOT_BORDER = Border(left=THIN, right=THIN, top=MED, bottom=MED)


def _font(sz=10.0, bold=False, italic=False, color="111827"):
    return Font(name="Calibri", size=sz, bold=bold, italic=italic, color=color)


def _setup_sheet(ws, title: str, subtitle: str):
    ws.views.sheetView[0].showGridLines = True
    ws.cell(row=1, column=1, value=ORG.upper()).font = _font(9.0, bold=True, color=SLATE)
    ws.cell(row=2, column=1, value=title).font = _font(14.0, bold=True, color=NAVY)
    ws.cell(row=3, column=1, value=subtitle).font = _font(9.5, italic=True, color=SLATE)
    ws.row_dimensions[1].height = 16
    ws.row_dimensions[2].height = 24
    ws.row_dimensions[3].height = 18


def _write_header(ws, row: int, headers: list[str], start_col: int = 1):
    fill = PatternFill("solid", fgColor=NAVY)
    for i, h in enumerate(headers):
        c = ws.cell(row=row, column=start_col + i, value=h)
        c.fill = fill
        c.font = _font(9.5, bold=True, color="FFFFFF")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BOX
    ws.row_dimensions[row].height = 28


def _set_widths(ws, widths: list[int]):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def _inject_calc_cached_values(xlsx_path: str) -> None:
    """Recalculate via LibreOffice headless and inject cached <v> values without altering styles/charts."""
    with tempfile.TemporaryDirectory(prefix="calc_cache_") as tmp:
        res = subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp, xlsx_path],
            capture_output=True, text=True, check=True,
        )
        _ = res
        conv = os.path.join(tmp, os.path.basename(xlsx_path))
        wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
        wb_v = openpyxl.load_workbook(conv, data_only=True)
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

        NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
        tmp_out = os.path.join(tmp, "cached.xlsx")
        with zipfile.ZipFile(xlsx_path, "r") as zin, zipfile.ZipFile(tmp_out, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                raw = zin.read(item.filename)
                if item.filename in sheet_vals and sheet_vals[item.filename]:
                    cv = sheet_vals[item.filename]
                    root = ET.fromstring(raw)
                    for c_el in root.iter(f"{{{NS}}}c"):
                        ref = c_el.attrib.get("r")
                        if ref in cv:
                            val = cv[ref]
                            old_v = c_el.find(f"{{{NS}}}v")
                            if old_v is not None:
                                c_el.remove(old_v)
                            v_el = ET.SubElement(c_el, f"{{{NS}}}v")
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


def _write_json_mandates(fig: dict) -> str:
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    json_path = os.path.join(GOLDEN_DIR, JSON_NAME)
    order = fig["req_basins"] + fig["rtn_basins"]
    bs = fig["basins"]
    records = []
    for rk, code in enumerate(order, start=1):
        b = bs[code]
        action = (
            "Authorize pre-freshet levee crest reinforcement works"
            if b["tier"] == "LEVEE_REINFORCEMENT_REQUIRED"
            else "Continue standard spring freshet gauge surveillance"
        )
        records.append({
            "rank": rk,
            "basin_code": code,
            "basin_name": b["basin_name"],
            "primary_gauge_id": b["primary_gauge_id"],
            "h1_storm_bypass_cm": round(b["s1_h1"], 2),
            "h2_storage_routing_cm": round(b["s2_h2"], 2),
            "h3_overbank_debris_cm": round(b["s3_h3"], 2),
            "projected_peak_stage_cm": round(b["total_cm"], 2),
            "statutory_threshold_cm": round(fig["line_cm"], 1),
            "margin_vs_threshold_cm": round(b["margin_cm"], 2),
            "classification": b["tier"],
            "dispatch_action": action,
            "component_bands_cm": {
                "h1": b["s1_band"],
                "h2": b["s2_band"],
                "h3": b["s3_band"],
            },
        })
    payload = {
        "authority": ORG,
        "standard_ref": "BCRBFA-FLD-2027",
        "as_of_date": "2026-12-31",
        "evaluation_window": "2027_SPRING_FRESHET",
        "statutory_threshold_cm": round(fig["line_cm"], 1),
        "threshold_rule": "inclusive (>= 320.0 cm -> LEVEE_REINFORCEMENT_REQUIRED)",
        "summary": {
            "active_basin_count": len(order),
            "required_count": len(fig["req_basins"]),
            "routine_count": len(fig["rtn_basins"]),
            "required_basins": fig["req_basins"],
            "routine_basins": fig["rtn_basins"],
            "network_mean_stage_cm": round(fig["network_mean_cm"], 2),
            "required_mean_stage_cm": round(fig["req_mean_cm"], 2),
            "routine_mean_stage_cm": round(fig["rtn_mean_cm"], 2),
            "min_clearance_cm": round(fig["min_clearance_cm"], 2),
            "min_clearance_basin": fig["min_clearance_basin"],
            "cartesian_variants_tested": fig["cartesian"]["n_combos"],
            "cartesian_flips": fig["cartesian"]["n_flips"],
        },
        "basins": records,
    }
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    return json_path


def _write_xlsx(fig: dict) -> str:
    wb = openpyxl.Workbook()
    order = fig["req_basins"] + fig["rtn_basins"]
    bs = fig["basins"]
    p1 = fig["params"]["s1"]
    p2 = fig["params"]["s2"]
    p3 = fig["params"]["s3"]
    fal = fig["falsification"]
    ctrl = fig["controls"]
    cart = fig["cartesian"]

    ice_fill = PatternFill("solid", fgColor=ICE)
    zebra_fill = PatternFill("solid", fgColor=ZEBRA)
    red_fill = PatternFill("solid", fgColor=RED_BG)
    green_fill = PatternFill("solid", fgColor=GREEN_BG)

    # ---------------- TAB 0: 00_Executive_Decision ----------------
    ws0 = wb.active
    ws0.title = "00_Executive_Decision"
    _setup_sheet(
        ws0,
        "2027 Freshet Peak Flood Stage Index & Mandatory Levee Reinforcement Schedule",
        "Standard BCRBFA-FLD-2027 | As of 31 December 2026 | Inclusive Threshold: >= 320.0 cm",
    )
    ws0.cell(row=5, column=1, value="Statutory Threshold (cm):").font = _font(10, bold=True, color=NAVY)
    c_thr = ws0.cell(row=5, column=2, value=fig["line_cm"])
    c_thr.font = _font(10, bold=True, color=NAVY)
    c_thr.number_format = "0.0"
    c_thr.fill = ice_fill
    c_thr.border = BOX

    ws0.cell(row=5, column=4, value="Basins Flagged Required:").font = _font(10, bold=True, color=NAVY)
    c_cnt = ws0.cell(row=5, column=5, value='=COUNTIF(J8:J13,"LEVEE_REINFORCEMENT_REQUIRED")')
    c_cnt.font = _font(10, bold=True, color=RED_FG)
    c_cnt.fill = red_fill
    c_cnt.border = BOX

    ws0.cell(row=5, column=7, value="Minimum Clearance (cm):").font = _font(10, bold=True, color=NAVY)
    c_clr = ws0.cell(row=5, column=8, value="=MIN(ABS(I8),ABS(I9),ABS(I10),ABS(I11),ABS(I12),ABS(I13))")
    c_clr.font = _font(10, bold=True, color=NAVY)
    c_clr.number_format = "0.00"
    c_clr.fill = ice_fill
    c_clr.border = BOX

    _write_header(ws0, 7, [
        "Rank", "Basin Code", "Provincial Sub-Basin", "Primary Gauge",
        "H1: Storm-Bypass (cm)", "H2: 6-Day Storage (cm)", "H3: Overbank Debris (cm)",
        "Projected 2027 Peak (cm)", "Margin vs 320.0 (cm)", "2027 Statutory Classification",
    ])
    for idx, code in enumerate(order):
        r = 8 + idx
        b = bs[code]
        s_row = 7 + idx  # matching row index on Step 1/2/3 sheets
        vals = [
            idx + 1,
            code,
            b["basin_name"],
            b["primary_gauge_id"],
            f"='01_Step1_Bypass_Naturalize'!H{s_row}",
            f"='02_Step2_Storage_Routing'!Q{s_row}",
            f"='03_Step3_Overbank_Debris'!J{s_row}",
            f"=E{r}+F{r}+G{r}",
            f"=H{r}-$B$5",
            f'=IF(H{r}>=$B$5,"LEVEE_REINFORCEMENT_REQUIRED","ROUTINE_SURVEILLANCE")',
        ]
        for ci, v in enumerate(vals, start=1):
            c = ws0.cell(row=r, column=ci, value=v)
            c.border = BOX
            if idx % 2 == 1:
                c.fill = zebra_fill
            if ci in (5, 6, 7, 8, 9):
                c.number_format = "+0.00;-0.00;0.00" if ci == 9 else "0.00"
                c.alignment = Alignment(horizontal="right", vertical="center")
                c.font = _font(10, bold=(ci == 8))
            elif ci == 10:
                is_req = b["tier"] == "LEVEE_REINFORCEMENT_REQUIRED"
                c.fill = red_fill if is_req else green_fill
                c.font = _font(9.5, bold=True, color=(RED_FG if is_req else GREEN_FG))
                c.alignment = Alignment(horizontal="center", vertical="center")
            else:
                c.font = _font(10, bold=(ci == 2))
                c.alignment = Alignment(horizontal=("center" if ci in (1, 2, 4) else "left"), vertical="center")
        ws0.row_dimensions[r].height = 21

    # Summary row (Row 14)
    ws0.cell(row=14, column=2, value="ALL-BASIN MEAN").font = _font(10, bold=True, color=NAVY)
    for ci, col_l in [(5, "E"), (6, "F"), (7, "G"), (8, "H"), (9, "I")]:
        c = ws0.cell(row=14, column=ci, value=f"=AVERAGE({col_l}8:{col_l}13)")
        c.font = _font(10, bold=True, color=NAVY)
        c.number_format = "+0.00;-0.00;0.00" if ci == 9 else "0.00"
        c.alignment = Alignment(horizontal="right", vertical="center")
    for ci in range(1, 11):
        ws0.cell(row=14, column=ci).fill = ice_fill
        ws0.cell(row=14, column=ci).border = TOT_BORDER
    ws0.row_dimensions[14].height = 22

    # Stacked bar chart comparing H1, H2, H3 across basins
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "stacked"
    chart.overlap = 100
    chart.title = "Projected 2027 Freshet Peak Stage Index by Hydraulic Component (cm)"
    chart.y_axis.title = "Stage Index (cm)"
    chart.x_axis.title = "Active Sub-Basin"
    data_ref = Reference(ws0, min_col=5, max_col=7, min_row=7, max_row=13)
    cats_ref = Reference(ws0, min_col=2, min_row=8, max_row=13)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 21
    chart.height = 11
    ws0.add_chart(chart, "A16")
    _set_widths(ws0, [7, 13, 33, 15, 20, 20, 22, 22, 18, 30])

    # ---------------- TAB 1: 01_Step1_Bypass_Naturalize ----------------
    ws1 = wb.create_sheet("01_Step1_Bypass_Naturalize")
    _setup_sheet(
        ws1,
        "Independent Step 1: Naturalized Design-Storm Runoff Surge Net of 2027 Bypass Allowance (H1)",
        "Two-stage off-storm gate calibration + naturalized storm rating curve vs naive recorded-stage slope",
    )
    ws1.cell(row=5, column=1, value="Calibrated Gate Relief Slope gamma (cm per m3/s):").font = _font(10, bold=True, color=NAVY)
    c_gam = ws1.cell(row=5, column=3, value=round(p1["gamma_gt_ols"], 6))
    c_gam.number_format = "0.0000"
    c_gam.font = _font(10, bold=True, color=NAVY)
    c_gam.fill = ice_fill
    c_gam.border = BOX

    ws1.cell(row=5, column=5, value="Joint Panel gamma Check:").font = _font(10, bold=True, color=SLATE)
    c_gj = ws1.cell(row=5, column=6, value=round(p1["gamma_joint"], 6))
    c_gj.number_format = "0.0000"
    c_gj.border = BOX

    _write_header(ws1, 6, [
        "Basin Code", "Naturalized Intercept (cm)", "Naturalized Slope (cm/m3s)",
        "2027 Design Inflow Q (m3/s)", "Approved 2027 Bypass Cap D (m3/s)",
        "Unregulated Surge (cm)", "2027 Bypass Relief (cm)", "Projected H1 (cm)",
        "H1 Band Low", "H1 Band High", "Naive Recorded Slope", "Rigorous Recorded-Stage H1",
    ])
    for idx, code in enumerate(order):
        r = 7 + idx
        bp = p1["basin_params"][code]
        b = bs[code]
        vals = [
            code,
            round(bp["alpha"], 6),
            round(bp["beta"], 6),
            b["q27"],
            b["d27"],
            f"=B{r}+C{r}*D{r}",
            f"=$C$5*E{r}",
            f"=F{r}-G{r}",
            b["s1_band"][0],
            b["s1_band"][1],
            round(p1["naive_slopes"][code], 6),
            round(fig["routes"]["rigorous"]["s1"][code], 2),
        ]
        for ci, v in enumerate(vals, start=1):
            c = ws1.cell(row=r, column=ci, value=v)
            c.border = BOX
            if idx % 2 == 1:
                c.fill = zebra_fill
            if ci in (3, 11):
                c.number_format = "0.0000"
            elif ci >= 2:
                c.number_format = "0.00"
            c.font = _font(10, bold=(ci in (1, 8)))
            c.alignment = Alignment(horizontal=("center" if ci == 1 else "right"), vertical="center")
        ws1.row_dimensions[r].height = 20
    _set_widths(ws1, [13, 20, 21, 22, 24, 19, 19, 16, 13, 13, 18, 22])

    # ---------------- TAB 2: 02_Step2_Storage_Routing ----------------
    ws2 = wb.create_sheet("02_Step2_Storage_Routing")
    _setup_sheet(
        ws2,
        "Independent Step 2: Dynamic 6-Day Antecedent Catchment Storage Routing (H2)",
        "Coupled AR(1) storage recursion S_t = rho*S_{t-1} + eta*I_t propagated day-by-day through 2027 freshet sequence",
    )
    params2 = [("Recession rho:", p2["rho"], 1), ("Infiltration eta:", p2["eta"], 4),
               ("Storage Gain kappa:", p2["kappa"], 7), ("Direct Inflow phi:", p2["phi"], 10)]
    for lbl, val, col_i in params2:
        ws2.cell(row=5, column=col_i, value=lbl).font = _font(9.5, bold=True, color=NAVY)
        cp = ws2.cell(row=5, column=col_i + 1, value=round(val, 6))
        cp.number_format = "0.0000"
        cp.font = _font(9.5, bold=True, color=NAVY)
        cp.fill = ice_fill
        cp.border = BOX

    _write_header(ws2, 6, [
        "Basin Code", "Basin Base mu2 (cm)", "Day-0 S0 (mm)",
        "I1", "I2", "I3", "I4", "I5", "I6",
        "S1 (mm)", "S2 (mm)", "S3 (mm)", "S4 (mm)", "S5 (mm)", "S6 (mm)",
        "Static Day-0 H2 (cm)", "Projected Day-6 H2 (cm)", "H2 Band Low", "H2 Band High",
    ])
    for idx, code in enumerate(order):
        r = 7 + idx
        b = bs[code]
        iseq = b["i_seq_27"]
        vals = [
            code,
            round(p2["mu2"][code], 6),
            b["s0_27"],
            iseq[0], iseq[1], iseq[2], iseq[3], iseq[4], iseq[5],
            f"=$B$5*C{r}+$E$5*D{r}",
            f"=$B$5*J{r}+$E$5*E{r}",
            f"=$B$5*K{r}+$E$5*F{r}",
            f"=$B$5*L{r}+$E$5*G{r}",
            f"=$B$5*M{r}+$E$5*H{r}",
            f"=$B$5*N{r}+$E$5*I{r}",
            f"=B{r}+$H$5*C{r}+$K$5*I{r}",
            f"=B{r}+$H$5*O{r}+$K$5*I{r}",
            b["s2_band"][0],
            b["s2_band"][1],
        ]
        for ci, v in enumerate(vals, start=1):
            c = ws2.cell(row=r, column=ci, value=v)
            c.border = BOX
            if idx % 2 == 1:
                c.fill = zebra_fill
            if ci >= 2:
                c.number_format = "0.00"
            c.font = _font(9.5, bold=(ci in (1, 15, 17)))
            c.alignment = Alignment(horizontal=("center" if ci == 1 else "right"), vertical="center")
        ws2.row_dimensions[r].height = 20
    _set_widths(ws2, [13, 17, 13, 8, 8, 8, 8, 8, 8, 11, 11, 11, 11, 11, 12, 18, 20, 13, 13])

    # ---------------- TAB 3: 03_Step3_Overbank_Debris ----------------
    ws3 = wb.create_sheet("03_Step3_Overbank_Debris")
    _setup_sheet(
        ws3,
        "Independent Step 3: Overbank Floodplain & Woody-Debris Bridge-Pier Backwater Stage (H3)",
        "Compound bankfull hinge (F_bf = 100 m3/s) plus post-bankfull mobilized woody-debris interaction",
    )
    params3 = [("Bankfull F_bf (m3/s):", p3["knot"], 1), ("Sub-bankfull c1:", p3["c1"], 4),
               ("Floodplain c2:", p3["c2"], 7), ("Debris-Overbank theta3:", p3["theta3"], 10)]
    for lbl, val, col_i in params3:
        ws3.cell(row=5, column=col_i, value=lbl).font = _font(9.5, bold=True, color=NAVY)
        cp = ws3.cell(row=5, column=col_i + 1, value=round(val, 6))
        cp.number_format = "0.0000" if col_i > 1 else "0.0"
        cp.font = _font(9.5, bold=True, color=NAVY)
        cp.fill = ice_fill
        cp.border = BOX

    _write_header(ws3, 6, [
        "Basin Code", "Basin Base mu3 (cm)", "2027 Flow F (m3/s)", "2027 Debris Index W",
        "Sub-Bankfull Flow", "Overbank Excess Flow", "Main-Channel Stage (cm)",
        "Floodplain Plateau (cm)", "Debris Pier Backwater (cm)", "Projected H3 (cm)",
        "H3 Band Low", "H3 Band High", "Additive-Debris Shortcut H3",
    ])
    for idx, code in enumerate(order):
        r = 7 + idx
        b = bs[code]
        vals = [
            code,
            round(p3["mu3"][code], 6),
            b["f27"],
            b["w27"],
            f"=MIN(C{r},$B$5)",
            f"=MAX(0,C{r}-$B$5)",
            f"=$E$5*E{r}",
            f"=$H$5*F{r}",
            f"=$K$5*D{r}*F{r}",
            f"=B{r}+G{r}+H{r}+I{r}",
            b["s3_band"][0],
            b["s3_band"][1],
            round(fig["routes"]["rigorous"]["s3"][code], 2),
        ]
        for ci, v in enumerate(vals, start=1):
            c = ws3.cell(row=r, column=ci, value=v)
            c.border = BOX
            if idx % 2 == 1:
                c.fill = zebra_fill
            if ci >= 2:
                c.number_format = "0.00"
            c.font = _font(9.5, bold=(ci in (1, 9, 10)))
            c.alignment = Alignment(horizontal=("center" if ci == 1 else "right"), vertical="center")
        ws3.row_dimensions[r].height = 20
    _set_widths(ws3, [13, 17, 16, 17, 16, 18, 19, 19, 21, 16, 13, 13, 22])

    # ---------------- TAB 4: 04_Sensitivity_42_Variants ----------------
    ws4 = wb.create_sheet("04_Sensitivity_42_Variants")
    _setup_sheet(
        ws4,
        f"Cross-Specification Robustness Audit ({fig['n_step_variants']} Blind Variants; {cart['n_combos']:,} Cartesian Combinations)",
        f"Zero classification flips across all {cart['n_combos']:,} Cartesian combinations (min Cartesian margin {cart['min_margin']:.2f} cm)",
    )
    _write_header(ws4, 5, [
        "Variant ID", "Step", "FRAS-LOW", "COLU-REV", "THOM-KAM", "SKEE-TER", "NECH-PRG", "PEAC-FSJ",
        "Min Margin (cm)", "Classification Match",
    ])
    v_rows = []
    for k, vd in fig["variants"].items():
        if "s1" in vd:
            m1, m2, m3 = vd["s1"], {b: bs[b]["s2_h2"] for b in order}, {b: bs[b]["s3_h3"] for b in order}
            st_lbl = "Step 1 (H1)"
        elif "s2" in vd:
            m1, m2, m3 = {b: bs[b]["s1_h1"] for b in order}, vd["s2"], {b: bs[b]["s3_h3"] for b in order}
            st_lbl = "Step 2 (H2)"
        else:
            m1, m2, m3 = {b: bs[b]["s1_h1"] for b in order}, {b: bs[b]["s2_h2"] for b in order}, vd["s3"]
            st_lbl = "Step 3 (H3)"
        v_rows.append((k, st_lbl, {b: m1[b] + m2[b] + m3[b] for b in order}))

    for idx, (vid, st_lbl, tot_map) in enumerate(v_rows):
        r = 6 + idx
        vals = [
            vid, st_lbl,
            round(tot_map["FRAS-LOW"], 2), round(tot_map["COLU-REV"], 2),
            round(tot_map["THOM-KAM"], 2), round(tot_map["SKEE-TER"], 2),
            round(tot_map["NECH-PRG"], 2), round(tot_map["PEAC-FSJ"], 2),
            f"=MIN(ABS(C{r}-320),ABS(D{r}-320),ABS(E{r}-320),ABS(F{r}-320),ABS(G{r}-320),ABS(H{r}-320))",
            f'=IF(AND(C{r}>=320,D{r}>=320,E{r}>=320,F{r}>=320,G{r}<320,H{r}<320),"MATCH","FLIP")',
        ]
        for ci, v in enumerate(vals, start=1):
            c = ws4.cell(row=r, column=ci, value=v)
            c.border = BOX
            if idx % 2 == 1:
                c.fill = zebra_fill
            if 3 <= ci <= 9:
                c.number_format = "0.00"
                c.alignment = Alignment(horizontal="right", vertical="center")
            elif ci == 10:
                c.fill = green_fill
                c.font = _font(9.5, bold=True, color=GREEN_FG)
                c.alignment = Alignment(horizontal="center", vertical="center")
                continue
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
            c.font = _font(9.5, bold=(ci == 1))
        ws4.row_dimensions[r].height = 19
    _set_widths(ws4, [24, 14, 12, 12, 12, 12, 12, 12, 16, 19])

    # ---------------- TAB 5: 05_Falsification_2026 ----------------
    ws5 = wb.create_sheet("05_Falsification_2026")
    _setup_sheet(
        ws5,
        "Out-of-Time 2026 Historical Falsification Diagnostics (Train 2024-2025, Score Held-Out 2026)",
        "Native-unit RMSE (cm) across 2026 gate-outage/high-bypass days (F1), 6-day wet freshets (F2), and overbank debris events (F3)",
    )
    _write_header(ws5, 5, [
        "Specification Route", "F1 Storm-Bypass RMSE (cm)", "F2 6-Day Storage RMSE (cm)",
        "F3 Overbank Debris RMSE (cm)", "Composite Ratio vs Golden", "THOM-KAM Total", "SKEE-TER Total", "COLU-REV Total", "Statutory Call",
    ])
    f_specs = [
        ("Golden (Naturalized + 6d Routing + Post-Bankfull Debris)", "golden", "MATCH (4 Required / 2 Routine)"),
        ("Standard Rigorous (Recorded Rating + Fixed S0 + Additive Debris)", "rigorous", "WRONG (Clears THOM, SKEE, COLU)"),
        ("Direct Historical (Raw Rating + Static Inflow + Plateau Only)", "direct", "WRONG (Clears THOM, SKEE, COLU; Flags PEAC)"),
        ("One-Fact Shortcuts (Mean Bypass / 1-Day Lag / Linear Flow)", "ofs", "WRONG (Misses Key Basins & Steps)"),
        ("Over-Corrections (No 2027 Bypass / Zero Drainage / Max Debris)", "over", "WRONG (Over-Flags PEAC & NECH)"),
    ]
    for idx, (lbl, rk, call_txt) in enumerate(f_specs):
        r = 6 + idx
        if rk in ("golden", "rigorous", "direct"):
            t_th = fig["routes"][rk]["tot"]["THOM-KAM"]
            t_sk = fig["routes"][rk]["tot"]["SKEE-TER"]
            t_co = fig["routes"][rk]["tot"]["COLU-REV"]
        else:
            t_th = fig["routes"][f"{rk}_S1"]["tot"]["THOM-KAM"]
            t_sk = fig["routes"][f"{rk}_S2"]["tot"]["SKEE-TER"]
            t_co = fig["routes"][f"{rk}_S3"]["tot"]["COLU-REV"]
        vals = [
            lbl,
            round(fal["f1"][rk], 3),
            round(fal["f2"][rk], 3),
            round(fal["f3"][rk], 3),
            f"=((B{r}/$B$6)*(C{r}/$C$6)*(D{r}/$D$6))^(1/3)",
            round(t_th, 2),
            round(t_sk, 2),
            round(t_co, 2),
            call_txt,
        ]
        for ci, v in enumerate(vals, start=1):
            c = ws5.cell(row=r, column=ci, value=v)
            c.border = BOX
            if idx == 0:
                c.fill = green_fill
                c.font = _font(9.5, bold=True, color=GREEN_FG)
            else:
                if idx % 2 == 1:
                    c.fill = zebra_fill
                c.font = _font(9.5)
            if 2 <= ci <= 8:
                c.number_format = "0.00"
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
        ws5.row_dimensions[r].height = 21
    _set_widths(ws5, [48, 22, 22, 24, 22, 15, 15, 15, 36])

    # ---------------- TAB 6: 06_Audit_Controls ----------------
    ws6 = wb.create_sheet("06_Audit_Controls")
    _setup_sheet(
        ws6,
        "Data Conformance, Deduplication, Scope Filtering, and Exclusion Controls",
        "Control totals reconciled against target.zip archives (cutoff 31 December 2026)",
    )
    _write_header(ws6, 5, ["Control Check", "Scope / Archive", "Count", "Statutory Basis & Disposition"])
    ctrl_rows = [
        ("Active 2027 sub-basins retained", "basin_levee_roster_2027.xlsx", ctrl["active_basins"], "ACTIVE_2027 filter per BCRBFA-FLD-2027 Sec 1.1"),
        ("Superseded DRAFT_2026 rows excluded (roster + 3 plans)", "All 4 planning workbooks", ctrl["drafts_dropped_roster"] + ctrl["drafts_dropped_s1"] + ctrl["drafts_dropped_s2"] + ctrl["drafts_dropped_s3"], "Excluded per BCRBFA-FLD-2027 Sec 1.1"),
        ("Storm-bypass log unique records retained", "daily_storm_gauge_bypass_2024_2026.csv", ctrl["s1_clean_rows"], f"{ctrl['s1_dups_dropped']} exact ID duplicates dropped; {ctrl['s1_legacy_mapped']} legacy codes mapped"),
        ("Off-storm gate-test unique records retained", "bypass_channel_rating_log_2024_2026.csv", ctrl["gt_clean_rows"], f"{ctrl['gt_dups_dropped']} exact ID duplicates dropped; {ctrl['gt_legacy_mapped']} legacy codes mapped"),
        ("Daily catchment storage unique records retained", "daily_catchment_storage_2024_2026.csv", ctrl["s2_clean_rows"], f"{ctrl['s2_dups_dropped']} exact ID duplicates dropped; {ctrl['s2_lag_pairs']} consecutive daily pairs"),
        ("Bridge-pier hydraulic survey unique records retained", "bridge_pier_backwater_log_2024_2026.csv", ctrl["s3_clean_rows"], f"{ctrl['s3_dups_dropped']} exact ID duplicates dropped; {ctrl['s3_legacy_mapped']} legacy codes mapped"),
        ("Non-hydrometric administrative files excluded", "Vehicle fleet PDF, fuel CSV, utilities XLSX", 3, "Excluded outside flood-stage accounting per BCRBFA-FLD-2027 Sec 1.2"),
        ("Cartesian blind estimator grid verified", "14 S1 x 14 S2 x 14 S3 combinations", cart["n_combos"], f"{cart['n_flips']} flips; minimum Cartesian margin {cart['min_margin']:.2f} cm"),
    ]
    for idx, row_t in enumerate(ctrl_rows):
        r = 6 + idx
        for ci, v in enumerate(row_t, start=1):
            c = ws6.cell(row=r, column=ci, value=v)
            c.border = BOX
            c.font = _font(9.5, bold=(ci == 3))
            if idx % 2 == 1:
                c.fill = zebra_fill
            if ci == 3:
                c.number_format = "#,##0"
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
        ws6.row_dimensions[r].height = 20
    _set_widths(ws6, [44, 38, 12, 60])

    os.makedirs(GOLDEN_DIR, exist_ok=True)
    xlsx_path = os.path.join(GOLDEN_DIR, XLSX_NAME)
    wb.save(xlsx_path)
    _inject_calc_cached_values(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Kathryn Roberts",
        last_by="Nicholas Riddle",
        created="2026-12-31T17:15:00Z",
        modified="2026-12-31T19:40:00Z",
        title="BCRBFA 2027 Freshet Peak Flood Stage Index Model",
        excel=True,
        company=ORG,
    )
    return xlsx_path


def build_golden() -> None:
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    _write_json_mandates(fig)
    _write_xlsx(fig)
    postprocess.own_mtimes(GOLDEN_DIR, {JSON_NAME: dt.datetime(2026, 12, 31, 19, 45, 20, tzinfo=dt.timezone.utc)})
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="America/Vancouver")
    print(f"Built golden deliverables (xlsx with Calc cache + json) in {GOLDEN_DIR} and {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_golden()
