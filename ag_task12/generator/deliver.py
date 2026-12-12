#!/usr/bin/env python3
"""ag_task12/generator/deliver.py: Build the single requested golden deliverable
ag_task12/golden/laurentian_buyout_valuation_fy28.xlsx strictly from generator/figures.json
(Architecture v7), with dynamic Excel formulas, native Excel charts, injected cached values,
LibreOffice Calc zero-error verification, and postprocess.normalize_ooxml(..., excel=True).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402

SECTORS = WD.SECTORS
LABELS = WD.SECTOR_LABELS
TERMINAL_AGENTS = ("SYN_QC_NORD", "SYN_ATL_EX", "SYN_WEST_IND")


def _load_figures():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def _inject_cached(xlsx_path, cached_num, cached_str=None):
    """Inject cached <v> values into formula cells so openpyxl(data_only=True) reads every formula."""
    cached_str = cached_str or {}
    with zipfile.ZipFile(xlsx_path, "r") as zin:
        items = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]
    new_items = []
    for nm, data in items:
        if nm in cached_num or nm in cached_str:
            s = data.decode("utf-8")
            for cref, val in cached_num.get(nm, {}).items():
                s = re.sub(
                    rf'(<c r="{cref}"[^>]*><f>[^<]*</f>)(?:<v>[^<]*</v>)?(</c>)',
                    rf"\g<1><v>{val}</v>\g<2>",
                    s,
                )
            for cref, val in cached_str.get(nm, {}).items():
                esc = str(val).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

                def _repl(m):
                    head = m.group(1)
                    if ' t="' not in head:
                        head = head.replace(f'r="{cref}"', f'r="{cref}" t="str"', 1)
                    return f"{head}<v>{esc}</v>{m.group(2)}"

                s = re.sub(
                    rf'(<c r="{cref}"[^>]*><f>[^<]*</f>)(?:<v>[^<]*</v>)?(</c>)',
                    _repl,
                    s,
                )
            data = s.encode("utf-8")
        new_items.append((nm, data))
    with zipfile.ZipFile(xlsx_path, "w") as zout:
        for nm, data in new_items:
            zout.writestr(nm, data)


def verify_calc_recalculation(xlsx_path):
    """Recalculate workbook through LibreOffice Calc headless and assert 0 Excel formula errors."""
    work = tempfile.mkdtemp(prefix="lo-calc-check-")
    try:
        prof = "file://" + os.path.join(work, "profile")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx",
             "--outdir", work, xlsx_path],
            check=True, capture_output=True, timeout=120,
        )
        out_xlsx = os.path.join(work, os.path.basename(xlsx_path))
        wb_v = openpyxl.load_workbook(out_xlsx, data_only=True)
        wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
        bad_tokens = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!", "Err:")
        errors = []
        n_formulas = 0
        for sname in wb_v.sheetnames:
            wsv = wb_v[sname]
            wsf = wb_f[sname]
            for row in wsf.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        n_formulas += 1
                        val = wsv[cell.coordinate].value
                        if val is None or (isinstance(val, str) and any(t in val for t in bad_tokens)):
                            errors.append(f"{sname}!{cell.coordinate} formula={cell.value} -> {val!r}")
        assert not errors, "LibreOffice Calc formula errors:\n" + "\n".join(errors[:20])
        ws1 = wb_v["Buyout Recommendation"]
        return n_formulas, {
            "CORE_DISC": float(ws1["G6"].value),
            "XBDR_EXPT": float(ws1["G7"].value),
            "INDL_CONF": float(ws1["G8"].value),
            "CORE_CALL": str(ws1["I6"].value),
        }
    finally:
        shutil.rmtree(work, ignore_errors=True)


def build_golden_xlsx(fig, golden_dir=WD.GOLDEN_DIR):
    os.makedirs(golden_dir, exist_ok=True)
    return _build_clean_wb(fig, golden_dir)


def _build_clean_wb(fig, golden_dir):
    wb = openpyxl.Workbook()
    navy = PatternFill("solid", fgColor="1E3A5F")
    teal = PatternFill("solid", fgColor="1F5E6B")
    accent_ok = PatternFill("solid", fgColor="E3F2EC")
    call_bg = PatternFill("solid", fgColor="EBF3FA")
    zebra = PatternFill("solid", fgColor="F8FAFC")
    tot_fill = PatternFill("solid", fgColor="DCE6F1")

    f_title = Font(name="Calibri", size=13, bold=True, color="1E3A5F")
    f_sub = Font(name="Calibri", size=9.5, italic=True, color="475569")
    f_call = Font(name="Calibri", size=10.5, bold=True, color="1E3A5F")
    f_sec = Font(name="Calibri", size=11, bold=True, color="1E3A5F")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="111827")
    f_bold = Font(name="Calibri", size=10, bold=True, color="111827")
    f_ok = Font(name="Calibri", size=10, bold=True, color="0F5132")

    thin = Side(style="thin", color="CBD5E1")
    med = Side(style="medium", color="1E3A5F")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    bdr_tot = Border(left=thin, right=thin, top=med, bottom=med)

    def _hdr_row(ws, row_idx, headers, fill=navy, height=28):
        for ci, h in enumerate(headers, 1):
            c = ws.cell(row_idx, ci, h)
            c.font = f_hdr
            c.fill = fill
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = bdr
        ws.row_dimensions[row_idx].height = height

    def _style_data_row(ws, row_idx, vals, fmts=None, is_bold=False, fill=None, border=bdr):
        fmts = fmts or {}
        for ci, val in enumerate(vals, 1):
            c = ws.cell(row_idx, ci, val)
            c.font = f_bold if is_bold else f_body
            if fill:
                c.fill = fill
            c.border = border
            if ci in fmts:
                c.number_format = fmts[ci]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")

    s1_tot_rows = {"CORE_DISC": 24, "XBDR_EXPT": 37, "INDL_CONF": 50}
    s2_rows = {"CORE_DISC": 6, "XBDR_EXPT": 7, "INDL_CONF": 8}
    s3_rows = {"CORE_DISC": 6, "XBDR_EXPT": 7, "INDL_CONF": 8}

    cached_num = {}
    cached_str = {}

    # =========================================================================
    # SHEET 1: Buyout Recommendation
    # =========================================================================
    ws1 = wb.active
    ws1.title = "Buyout Recommendation"
    ws1["A1"] = "Laurentian Commercial Factoring Inc. | FY2027/28 Portfolio Buyout Valuation and Recommendation"
    ws1["A1"].font = f_title
    ws1["A2"] = (
        "Recommendation: Acquire Core Invoice Discounting for Laurentian Commercial Factoring Inc.'s FY2027/28 "
        "portfolio buyout, rejecting Cross-Border Export Factoring, Industrial Supply-Chain Confirming, and Pass."
    )
    ws1["A2"].font = f_call
    ws1["A2"].fill = call_bg
    ws1.merge_cells("A2:I2")
    ws1["A2"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws1.row_dimensions[2].height = 28
    ws1["A3"] = "Operating Year: FY2027/28 (1 July 2027 to 30 June 2028) | Archive Close: 30 April 2027 | Currency: CAD millions (CAD M) | Hurdle: CAD 5.00M"
    ws1["A3"].font = f_sub

    _hdr_row(ws1, 5, [
        "Option Code", "Portfolio Structure", "Deployable Fee Revenue (CAD M)",
        "Funded Carrying Charge (CAD M)", "Retained Stop-Loss ECL (CAD M)",
        "Fixed Acq. Amortization (CAD M)", "Net Economic Contribution (CAD M)",
        "Clearance vs CAD 5.00M Hurdle (CAD M)", "Mandate Call",
    ])

    c1_n, c1_s = {}, {}
    fmts1 = {3: "#,##0.000", 4: "#,##0.000", 5: "#,##0.000", 6: "#,##0.00", 7: "#,##0.000", 8: "+#,##0.000;-#,##0.000;0.000"}
    for idx, s in enumerate(SECTORS):
        ri = 6 + idx
        f_fee = f"='LC Headroom Frontier'!J{s1_tot_rows[s]}"
        f_car = f"='Syndicate Spread Linking'!K{s2_rows[s]}"
        f_ecl = f"='Stop-Loss Tranche ECL'!L{s3_rows[s]}"
        f_nc = f"=C{ri}-D{ri}-E{ri}-F{ri}"
        f_cl = f"=G{ri}-$C$12"
        f_dc = f'=IF(AND(G{ri}=MAX($G$6:$G$8),G{ri}>$C$12),"ACQUIRE","REJECT")'
        vals = [s, LABELS[s], f_fee, f_car, f_ecl, fig["fixed_amort_cad_m"][s], f_nc, f_cl, f_dc]
        is_win = (s == fig["call"])
        _style_data_row(ws1, ri, vals, fmts=fmts1, is_bold=is_win, fill=accent_ok if is_win else (zebra if idx % 2 == 1 else None))
        if is_win:
            ws1.cell(ri, 9).font = f_ok
        ws1.cell(ri, 9).alignment = Alignment(horizontal="center", vertical="center")
        c1_n[f"C{ri}"] = f"{fig['step1_golden'][s]:.6f}"
        c1_n[f"D{ri}"] = f"{fig['step2_golden'][s]:.6f}"
        c1_n[f"E{ri}"] = f"{fig['step3_golden'][s]:.6f}"
        c1_n[f"G{ri}"] = f"{fig['golden_nc'][s]:.6f}"
        c1_n[f"H{ri}"] = f"{fig['golden_nc'][s] - fig['hurdle_cad_m']:.6f}"
        c1_s[f"I{ri}"] = "ACQUIRE" if is_win else "REJECT"

    _style_data_row(
        ws1, 9,
        ["PASS", "Pass (Retain Capital / Hurdle Benchmark)", 0.0, 0.0, 0.0, 0.0, "=C12", "=G9-$C$12", '=IF(MAX($G$6:$G$8)<=$C$12,"PASS","REJECT")'],
        fmts=fmts1, is_bold=False, fill=tot_fill, border=bdr_tot,
    )
    ws1.cell(9, 9).alignment = Alignment(horizontal="center", vertical="center")
    c1_n["G9"] = f"{fig['hurdle_cad_m']:.2f}"
    c1_n["H9"] = "0.00"
    c1_s["I9"] = "REJECT"

    ws1["A11"] = "Decision Threshold & 800-Variant Stability Summary"
    ws1["A11"].font = f_sec
    kpis = [
        ("Minimum Net Economic Contribution Hurdle (CAD M)", fig["hurdle_cad_m"], "#,##0.00", None),
        ("Winning Buyout Clearance Over #2 Option (CAD M)", "=G6-LARGE(G6:G9,2)", "#,##0.000", f"{fig['cartesian']['min_clearance_cad_m']:.6f}"),
        ("Worst-Case 800-Variant Cartesian Half-Spread (CAD M)", fig["cartesian"]["max_spread_cad_m"], "#,##0.000", None),
        ("Clearance-to-Spread Multiple (x)", "=C13/C14", '0.00"x"', f"{fig['cartesian']['clearance_to_spread_ratio']:.4f}"),
        ("800-Variant Cartesian Call Flips", fig["cartesian"]["flips"], "0", None),
    ]
    for offset, (lbl, val, nfmt, cache_v) in enumerate(kpis):
        ri = 12 + offset
        ws1.cell(ri, 1, lbl).font = f_body
        ws1.merge_cells(start_row=ri, start_column=1, end_row=ri, end_column=2)
        c = ws1.cell(ri, 3, val)
        c.font = f_bold
        c.number_format = nfmt
        c.alignment = Alignment(horizontal="right", vertical="center")
        for ci in (1, 2, 3):
            ws1.cell(ri, ci).border = bdr
            if offset % 2 == 1:
                ws1.cell(ri, ci).fill = zebra
        if cache_v is not None:
            c1_n[f"C{ri}"] = cache_v

    ch1 = BarChart()
    ch1.type = "col"
    ch1.style = 10
    ch1.title = "Core Invoice Discounting Alone Clears the CAD 5.00M Hurdle"
    ch1.y_axis.title = "Net Economic Contribution (CAD M)"
    ch1.x_axis.title = "Buyout Option"
    ch1.add_data(Reference(ws1, min_col=7, min_row=5, max_row=9), titles_from_data=True)
    ch1.set_categories(Reference(ws1, min_col=2, min_row=6, max_row=9))
    ch1.legend = None
    ch1.width = 18.0
    ch1.height = 9.5
    ws1.add_chart(ch1, "E11")

    for ci, w in enumerate([16, 36, 22, 22, 22, 20, 22, 22, 14], 1):
        ws1.column_dimensions[get_column_letter(ci)].width = w
    ws1.freeze_panes = "A6"
    cached_num["xl/worksheets/sheet1.xml"] = c1_n
    cached_str["xl/worksheets/sheet1.xml"] = c1_s

    # =========================================================================
    # SHEET 2: LC Headroom Frontier
    # =========================================================================
    ws2 = wb.create_sheet("LC Headroom Frontier")
    ws2["A1"] = "FY2027/28 Deployable Factoring Fee Revenue and Revolving LC Capacity Lock Frontier"
    ws2["A1"].font = f_title
    ws2["A2"] = (
        f"Estimated via exact LP HiGHS tau=0.97 sector linear quantile regression on "
        f"{fig['controls']['daily_unique_rows']:,} facility-days joined to "
        f"{fig['controls']['lc_active_rows']:,} active documentary import LCs (May 2021 to Apr 2027)."
    )
    ws2["A2"].font = f_sub

    _hdr_row(ws2, 4, [
        "Buyout Option", "Portfolio Structure", "Frontier Intercept (alpha)", "LC Capacity Lock Ratio (phi)",
        "Contracted Annual Fee Rate", "FY28 Deployable Fee Revenue (CAD M)", "Band Low (CAD M)",
        "Band High (CAD M)", "Naive Raw Headroom (phi=0)", "1-to-1 LC Subtraction (phi=1.0)",
    ])
    c2_n = {}
    fmts2_top = {3: "0.0000", 4: "0.0000", 5: "0.0%", 6: "#,##0.000", 7: "#,##0.00", 8: "#,##0.00", 9: "#,##0.000", 10: "#,##0.000"}
    p_row_map = {}
    for idx, s in enumerate(SECTORS):
        ri = 5 + idx
        p_row_map[s] = ri
        pr = fig["step1_params"][s]
        b = fig["step1_bands"][s]
        fee_r = [m["fee_rate"] for m in fig["step1_monthly_table"] if m["sector"] == s][0]
        vals = [
            s, LABELS[s], pr["alpha"], pr["phi"], fee_r,
            f"=J{s1_tot_rows[s]}", b[0], b[1],
            fig["routes"]["reflex"]["s1"][s], fig["routes"]["rigorous"]["s1"][s],
        ]
        _style_data_row(ws2, ri, vals, fmts=fmts2_top, is_bold=(s == fig["call"]), fill=accent_ok if s == fig["call"] else (zebra if idx % 2 == 1 else None))
        c2_n[f"F{ri}"] = f"{fig['step1_golden'][s]:.6f}"

    ws2["A10"] = "FY2027/28 Monthly Facility Headroom and Deployable Fee Revenue Schedule"
    ws2["A10"].font = f_sec
    _hdr_row(ws2, 11, [
        "Buyout Option", "Fiscal Month", "Planned Limit (CAD M)", "Scheduled LC Face (CAD M)",
        "Pipeline Demand (CAD M)", "Scheduled LC / Limit Ratio", "Effective Usable Capacity (CAD M)",
        "Deployable Volume (CAD M)", "Annualized Fee Rate", "Monthly Fee Revenue (CAD M)",
    ], fill=teal)

    fmts2_m = {3: "#,##0.0", 4: "#,##0.0", 5: "#,##0.0", 6: "0.0%", 7: "#,##0.00", 8: "#,##0.00", 9: "0.0%", 10: "#,##0.000"}
    cur_r = 12
    for s in SECTORS:
        m_rows = [m for m in fig["step1_monthly_table"] if m["sector"] == s]
        p_r = p_row_map[s]
        start_r = cur_r
        sum_fee = sum_dep = sum_lim = sum_lc = sum_dem = 0.0
        a_h = fig["step1_params"][s]["alpha"]
        p_h = fig["step1_params"][s]["phi"]
        for mi, m in enumerate(m_rows):
            lim, lc, dem, fr = m["limit"], m["lc"], m["demand"], m["fee_rate"]
            lcr = lc / lim
            eff = lim * max(0.0, a_h - p_h * lcr)
            dep = min(dem, eff)
            fee = dep * (fr / 12.0)
            sum_fee += fee; sum_dep += dep; sum_lim += lim; sum_lc += lc; sum_dem += dem
            vals = [
                s, m["month"], lim, lc, dem,
                f"=D{cur_r}/C{cur_r}",
                f"=C{cur_r}*MAX(0,$C${p_r}-$D${p_r}*F{cur_r})",
                f"=MIN(E{cur_r},G{cur_r})",
                f"=$E${p_r}",
                f"=H{cur_r}*(I{cur_r}/12)",
            ]
            _style_data_row(ws2, cur_r, vals, fmts=fmts2_m, fill=zebra if mi % 2 == 1 else None)
            c2_n[f"F{cur_r}"] = f"{lcr:.6f}"
            c2_n[f"G{cur_r}"] = f"{eff:.6f}"
            c2_n[f"H{cur_r}"] = f"{dep:.6f}"
            c2_n[f"I{cur_r}"] = f"{fr:.4f}"
            c2_n[f"J{cur_r}"] = f"{fee:.6f}"
            cur_r += 1
        end_r = cur_r - 1
        assert cur_r == s1_tot_rows[s], (cur_r, s1_tot_rows[s])
        _style_data_row(
            ws2, cur_r,
            [
                f"{s} FY28 Total / Avg", "FY2027/28",
                f"=AVERAGE(C{start_r}:C{end_r})", f"=AVERAGE(D{start_r}:D{end_r})",
                f"=AVERAGE(E{start_r}:E{end_r})", f"=D{cur_r}/C{cur_r}",
                f"=AVERAGE(G{start_r}:G{end_r})", f"=AVERAGE(H{start_r}:H{end_r})",
                f"=$E${p_r}", f"=SUM(J{start_r}:J{end_r})",
            ],
            fmts=fmts2_m, is_bold=True, fill=tot_fill, border=bdr_tot,
        )
        c2_n[f"C{cur_r}"] = f"{sum_lim / 12.0:.4f}"
        c2_n[f"D{cur_r}"] = f"{sum_lc / 12.0:.4f}"
        c2_n[f"E{cur_r}"] = f"{sum_dem / 12.0:.4f}"
        c2_n[f"F{cur_r}"] = f"{(sum_lc / sum_lim):.6f}"
        c2_n[f"G{cur_r}"] = f"{sum([m['eff_cap'] for m in m_rows]) / 12.0:.4f}"
        c2_n[f"H{cur_r}"] = f"{sum_dep / 12.0:.4f}"
        c2_n[f"I{cur_r}"] = f"{m_rows[0]['fee_rate']:.4f}"
        c2_n[f"J{cur_r}"] = f"{sum_fee:.6f}"
        cur_r += 1

    ws2["A53"] = "Historical Archive Check F1: Top-Quartile Active-LC P97 Utilization Ceiling vs Rivals"
    ws2["A53"].font = f_sec
    _hdr_row(ws2, 54, [
        "Sector", "Top-Q4 Median LC Ratio", "Observed P97 Util", "Golden Frontier Pred",
        "Raw Headroom Pred", "1-to-1 LC Pred", "Pooled Frontier Pred", "OLS Mean Util Slope",
    ])
    fmts2_f1 = {2: "0.0000", 3: "0.0000", 4: "0.0000", 5: "0.0000", 6: "0.0000", 7: "0.0000", 8: "+0.000;-0.000;0.000"}
    f1_by = fig["falsification"]["f1"]["by_sector"]
    for idx, s in enumerate(SECTORS):
        ri = 55 + idx
        d = f1_by[s]
        _style_data_row(ws2, ri, [
            s, d["med_lc_q4"], d["obs_p97"], d["golden_pred"],
            d["raw_pred"], d["one_to_one_pred"], d["pooled_pred"],
            fig["falsification"]["f1"]["ols_mean_slopes"][s],
        ], fmts=fmts2_f1, fill=zebra if idx % 2 == 1 else None)
    _style_data_row(ws2, 58, [
        "Cross-Sector MAE vs Observed P97", "", "",
        "=AVERAGE(ABS(D55-C55),ABS(D56-C56),ABS(D57-C57))",
        "=AVERAGE(ABS(E55-C55),ABS(E56-C56),ABS(E57-C57))",
        "=AVERAGE(ABS(F55-C55),ABS(F56-C56),ABS(F57-C57))",
        "=AVERAGE(ABS(G55-C55),ABS(G56-C56),ABS(G57-C57))",
        "",
    ], fmts={4: "0.0000", 5: "0.0000", 6: "0.0000", 7: "0.0000"}, is_bold=True, fill=tot_fill, border=bdr_tot)
    c2_n["D58"] = f"{fig['falsification']['f1']['golden']:.4f}"
    c2_n["E58"] = f"{fig['falsification']['f1']['rivals']['raw_headroom']:.4f}"
    c2_n["F58"] = f"{fig['falsification']['f1']['rivals']['one_to_one_lc']:.4f}"
    c2_n["G58"] = f"{fig['falsification']['f1']['rivals']['pooled_frontier']:.4f}"

    # Per-facility P97 frontier slope table (rows 60-64) refuting pooled frontier
    ws2["A60"] = "Per-Facility P97 Frontier Slopes (phi) Refuting Pooled Cross-Sector Frontier"
    ws2["A60"].font = f_sec
    _hdr_row(ws2, 61, ["Sector", "Fac 01", "Fac 02", "Fac 03", "Fac 04", "Fac 05", "Fac 06", "Min Facility phi", "Max Facility phi"], fill=teal)
    fmts2_fp = {c: "0.000" for c in range(2, 10)}
    for idx, s in enumerate(SECTORS):
        ri = 62 + idx
        fps = fig["falsification"]["f1"]["fac_phis"][s]
        _style_data_row(ws2, ri, [s] + fps + [f"=MIN(B{ri}:G{ri})", f"=MAX(B{ri}:G{ri})"], fmts=fmts2_fp, fill=zebra if idx % 2 == 1 else None)
        c2_n[f"H{ri}"] = f"{min(fps):.4f}"
        c2_n[f"I{ri}"] = f"{max(fps):.4f}"

    ch2 = BarChart()
    ch2.type = "col"
    ch2.style = 10
    ch2.title = "FY2027/28 Deployable Fee Revenue: Frontier vs Naive & 1-to-1 Shortcuts"
    ch2.y_axis.title = "Deployable Fee Revenue (CAD M)"
    ch2.add_data(Reference(ws2, min_col=6, min_row=4, max_row=7), titles_from_data=True)
    ch2.add_data(Reference(ws2, min_col=9, max_col=10, min_row=4, max_row=7), titles_from_data=True)
    ch2.set_categories(Reference(ws2, min_col=1, min_row=5, max_row=7))
    ch2.width = 16.5
    ch2.height = 9.0
    ws2.add_chart(ch2, "L4")

    for ci, w in enumerate([22, 24, 18, 18, 18, 20, 20, 20, 18, 22], 1):
        ws2.column_dimensions[get_column_letter(ci)].width = w
    ws2.freeze_panes = "A5"
    cached_num["xl/worksheets/sheet2.xml"] = c2_n

    # =========================================================================
    # SHEET 3: Syndicate Spread Linking (Step 2 + F2)
    # =========================================================================
    ws3 = wb.create_sheet("Syndicate Spread Linking")
    ws3["A1"] = "FY2027/28 Funded Carrying Charge via Multi-Hop Affine Syndicate Spread Network Linking"
    ws3["A1"].font = f_title
    ws3["A2"] = (
        f"Joint bilinear ALS affine linking (y_ij = a_j + b_j * theta_i, anchored at LAURENTIAN_REF a=0, b=1) across "
        f"{fig['controls']['quote_final_rows']:,} FINAL quotes, {fig['controls']['syndicate_register_rows']:,} syndicated facilities, and 12 agents (Q2 2021 to Q1 2027)."
    )
    ws3["A2"].font = f_sub

    _hdr_row(ws3, 5, [
        "Buyout Option", "Portfolio Structure", "Seller Syndicate Agent", "FY28 Funded EAD (CAD M)",
        "Weighted Seller Spread (bps)", "Agent Offset a_j (bps)", "Agent Slope b_j",
        "Restated LAURENTIAN_REF Spread (bps)", "FY28 CORRA Benchmark", "All-In Annual Funding Rate",
        "FY28 Carrying Charge (CAD M)", "Band Low (CAD M)", "Band High (CAD M)",
    ])
    c3_n = {}
    fmts3 = {
        4: "#,##0.0", 5: "#,##0.00", 6: "+#,##0.00;-#,##0.00;0.00", 7: "0.0000",
        8: "#,##0.00", 9: "0.00%", 10: "0.00%", 11: "#,##0.000", 12: "#,##0.00", 13: "#,##0.00",
    }
    for idx, row_d in enumerate(fig["step2_table"]):
        ri = 6 + idx
        s = row_d["sector"]
        b = fig["step2_bands"][s]
        corra_dec = row_d["corra_pct"] / 100.0
        ref_bps = (row_d["weighted_quoted_bps"] - row_d["a_bps"]) / row_d["b_slope"]
        all_in_dec = corra_dec + ref_bps / 10000.0
        carry_v = row_d["funded_ead_cad_m"] * all_in_dec
        vals = [
            s, row_d["label"], row_d["seller_agent"], row_d["funded_ead_cad_m"],
            row_d["weighted_quoted_bps"], row_d["a_bps"], row_d["b_slope"],
            f"=(E{ri}-F{ri})/G{ri}", corra_dec, f"=I{ri}+H{ri}/10000",
            f"=D{ri}*J{ri}", b[0], b[1],
        ]
        _style_data_row(ws3, ri, vals, fmts=fmts3, is_bold=(s == fig["call"]), fill=accent_ok if s == fig["call"] else (zebra if idx % 2 == 1 else None))
        c3_n[f"H{ri}"] = f"{ref_bps:.6f}"
        c3_n[f"J{ri}"] = f"{all_in_dec:.8f}"
        c3_n[f"K{ri}"] = f"{carry_v:.6f}"

    ws3["A11"] = "Shortcut & Defensible Affine Variant Comparison (FY2027/28 Carrying Charge, CAD M)"
    ws3["A11"].font = f_sec
    _hdr_row(ws3, 12, [
        "Buyout Option", "Golden Affine ALS", "Additive TWFE (R2=0.9928)",
        "Log-TWFE Ratio-Only", "Raw Lender-Mean Shift", "Seller Face Value",
        "Graph Deming/TLS", "Huber Robust ALS",
    ], fill=teal)
    fmts3_s = {c: "#,##0.000" for c in range(2, 9)}
    for idx, s in enumerate(SECTORS):
        ri = 13 + idx
        _style_data_row(ws3, ri, [
            s, f"=K{6 + idx}",
            fig["routes"]["rigorous"]["s2"][s],
            fig["routes"]["log_twfe_S2"]["s2"][s],
            fig["routes"]["reflex"]["s2"][s],
            fig["routes"]["direct"]["s2"][s],
            fig["step2_variants"]["graph_deming_tls"][s],
            fig["step2_variants"]["huber_affine_als"][s],
        ], fmts=fmts3_s, fill=zebra if idx % 2 == 1 else None)
        c3_n[f"B{ri}"] = f"{fig['step2_golden'][s]:.6f}"

    ws3["A18"] = f"Historical Archive Check F2: Held-Out 1-in-4 Terminal-Agent Spread Prediction MAE ({fig['falsification']['f2']['n_hold_pairs']} Pairs, bps)"
    ws3["A18"].font = f_sec
    _hdr_row(ws3, 19, [
        "Terminal Syndicate Agent", "Held-Out Pairs", "Golden Affine ALS MAE (bps)",
        "Additive TWFE MAE (bps)", "Log-TWFE Ratio MAE (bps)", "Raw Lender-Mean MAE (bps)", "Face Value MAE (bps)",
    ])
    fmts3_f2 = {2: "#,##0", 3: "0.00", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00"}
    f2_by = fig["falsification"]["f2"]["by_agent"]
    for idx, tag in enumerate(TERMINAL_AGENTS):
        ri = 20 + idx
        d = f2_by[tag]
        _style_data_row(ws3, ri, [
            tag, d["n_pairs"], d["golden_bps"], d["twfe_bps"], d["log_twfe_bps"], d["raw_mean_bps"], d["face_bps"],
        ], fmts=fmts3_f2, fill=zebra if idx % 2 == 1 else None)
    _style_data_row(ws3, 23, [
        "Overall Pair-Weighted Held-Out MAE (bps)", "=SUM(B20:B22)",
        "=SUMPRODUCT(B20:B22,C20:C22)/B23",
        "=SUMPRODUCT(B20:B22,D20:D22)/B23",
        "=SUMPRODUCT(B20:B22,E20:E22)/B23",
        "=SUMPRODUCT(B20:B22,F20:F22)/B23",
        "=SUMPRODUCT(B20:B22,G20:G22)/B23",
    ], fmts=fmts3_f2, is_bold=True, fill=tot_fill, border=bdr_tot)
    c3_n["B23"] = str(fig["falsification"]["f2"]["n_hold_pairs"])
    c3_n["C23"] = f"{fig['falsification']['f2']['golden_bps']:.2f}"
    c3_n["D23"] = f"{fig['falsification']['f2']['rivals_bps']['additive_twfe']:.2f}"
    c3_n["E23"] = f"{fig['falsification']['f2']['rivals_bps']['log_twfe_ratio']:.2f}"
    c3_n["F23"] = f"{fig['falsification']['f2']['rivals_bps']['raw_lender_mean']:.2f}"
    c3_n["G23"] = f"{fig['falsification']['f2']['rivals_bps']['face_value']:.2f}"

    ws3["A26"] = "12-Agent Co-Lending Network Calibration Parameters (Anchored at LAURENTIAN_REF: a = 0, b = 1)"
    ws3["A26"].font = f_sec
    _hdr_row(ws3, 27, [
        "Syndicate Agent", "Min Hops from REF", "FINAL Quotes", "Raw Mean Spread (bps)",
        "ALS Offset a_j (bps)", "ALS Slope b_j", "Additive TWFE Shift (bps)", "Log-TWFE Multiplier",
    ], fill=teal)
    fmts3_ag = {2: "0", 3: "#,##0", 4: "#,##0.00", 5: "+#,##0.00;-#,##0.00;0.00", 6: "0.0000", 7: "+#,##0.00;-#,##0.00;0.00", 8: "0.0000"}
    for idx, ag_d in enumerate(fig["step2_agent_params"]):
        ri = 28 + idx
        _style_data_row(ws3, ri, [
            ag_d["agent"], ag_d["hop_distance"], ag_d["n_final_quotes"], ag_d["raw_mean_bps"],
            ag_d["als_a_bps"], ag_d["als_b_slope"], ag_d["twfe_alpha_bps"], ag_d["log_twfe_ratio"],
        ], fmts=fmts3_ag, is_bold=(ag_d["agent"] in TERMINAL_AGENTS or ag_d["agent"] == "LAURENTIAN_REF"),
           fill=accent_ok if ag_d["agent"] == "LAURENTIAN_REF" else (zebra if idx % 2 == 1 else None))

    ch3 = BarChart()
    ch3.type = "col"
    ch3.style = 10
    ch3.title = "Affine Linking Separates CORE_DISC Carry From INDL_CONF Carry"
    ch3.y_axis.title = "FY2027/28 Carrying Charge (CAD M)"
    ch3.add_data(Reference(ws3, min_col=2, max_col=6, min_row=12, max_row=15), titles_from_data=True)
    ch3.set_categories(Reference(ws3, min_col=1, min_row=13, max_row=15))
    ch3.width = 18.0
    ch3.height = 9.5
    ws3.add_chart(ch3, "I18")

    for ci, w in enumerate([24, 30, 20, 18, 22, 18, 16, 24, 18, 20, 20, 16, 16], 1):
        ws3.column_dimensions[get_column_letter(ci)].width = w
    ws3.freeze_panes = "A6"
    cached_num["xl/worksheets/sheet3.xml"] = c3_n

    # =========================================================================
    # SHEET 4: Stop-Loss Tranche ECL (Step 3 + F3 + ANOVA/LRT)
    # =========================================================================
    ws4 = wb.create_sheet("Stop-Loss Tranche ECL")
    ws4["A1"] = "FY2027/28 Expected Retained First-Loss Stop-Loss Tranche ECL (Change-of-Support Variance Rescaling)"
    ws4["A1"].font = f_title
    ws4["A2"] = "Unbalanced one-way random-effects ANOVA variance decomposition on 33,120 settled obligor-quarters across 7,200 historical pools (v in {2,3,4,6,8}), rescaled to contractual FY28 tranche support m_s."
    ws4["A2"].font = f_sub

    _hdr_row(ws4, 5, [
        "Buyout Option", "Portfolio Structure", "Annual Insured Exp (CAD M)", "Quarterly Tranche Obligors (m)",
        "Stop-Loss Deductible (D)", "Mean Loss Rate (mu)", "Systematic SD (tau)", "Idiosyncratic SD (se)",
        "Tranche Variance at m", "Tranche SD at m", "Expected Retained Rate E[min(L,D)]",
        "FY28 Retained ECL (CAD M)", "Band Low (CAD M)", "Band High (CAD M)",
    ])
    c4_n = {}
    fmts4 = {
        3: "#,##0.0", 4: "#,##0", 5: "0.00%", 6: "0.000%", 7: "0.000%", 8: "0.000%",
        9: "0.000000", 10: "0.000%", 11: "0.000%", 12: "#,##0.000", 13: "#,##0.00", 14: "#,##0.00",
    }
    for idx, row_d in enumerate(fig["step3_table"]):
        ri = 6 + idx
        s = row_d["sector"]
        b = fig["step3_bands"][s]
        f_var = f"=G{ri}^2+(H{ri}^2)/D{ri}"
        f_sd = f"=SQRT(I{ri})"
        f_emin = f"=F{ri}*GAMMADIST(E{ri},(F{ri}/J{ri})^2+1,(J{ri}^2)/F{ri},TRUE)+E{ri}*(1-GAMMADIST(E{ri},(F{ri}/J{ri})^2,(J{ri}^2)/F{ri},TRUE))"
        f_ecl = f"=C{ri}*K{ri}"
        vals = [
            s, row_d["label"], row_d["E_annual"], row_d["m_fy28"], row_d["D"],
            row_d["mu"], row_d["tau"], row_d["se"],
            f_var, f_sd, f_emin, f_ecl, b[0], b[1],
        ]
        _style_data_row(ws4, ri, vals, fmts=fmts4, is_bold=(s == fig["call"]), fill=accent_ok if s == fig["call"] else (zebra if idx % 2 == 1 else None))
        c4_n[f"I{ri}"] = f"{row_d['block_var_m']:.8f}"
        c4_n[f"J{ri}"] = f"{row_d['block_sd_m']:.6f}"
        c4_n[f"K{ri}"] = f"{row_d['retained_rate']:.6f}"
        c4_n[f"L{ri}"] = f"{row_d['retained_ecl_cad_m']:.6f}"

    ws4["A11"] = "Multi-Support Empirical Block SD Decay (v in {1, 2, 3, 4, 6, 8}) and Shortcut ECL Comparison"
    ws4["A11"].font = f_sec
    _hdr_row(ws4, 12, [
        "Buyout Option", "SD(v=1)", "SD(v=2)", "SD(v=3)", "SD(v=4)", "SD(v=6)", "SD(v=8)",
        "Golden Retained ECL (CAD M)", "i.i.d. CLT ECL (CAD M)", "Obligor-Grain ECL (CAD M)", "Pooled VC ECL (CAD M)",
    ], fill=teal)
    fmts4_v = {2: "0.0000", 3: "0.0000", 4: "0.0000", 5: "0.0000", 6: "0.0000", 7: "0.0000", 8: "#,##0.000", 9: "#,##0.000", 10: "#,##0.000", 11: "#,##0.000"}
    for idx, s in enumerate(SECTORS):
        ri = 13 + idx
        ev = fig["falsification"]["f3"]["emp_sd_by_v"][s]
        _style_data_row(ws4, ri, [
            s, ev["v1"], ev["v2"], ev["v3"], ev["v4"], ev["v6"], ev["v8"],
            f"=L{6 + idx}", fig["routes"]["reflex"]["s3"][s],
            fig["routes"]["direct"]["s3"][s], fig["routes"]["ofs_S3"]["s3"][s],
        ], fmts=fmts4_v, fill=zebra if idx % 2 == 1 else None)
        c4_n[f"H{ri}"] = f"{fig['step3_golden'][s]:.6f}"

    ws4["A18"] = "Historical Archive Check F3: Held-Out v=8 Block-SD MAE and Cross-Sector Dispersion Tests"
    ws4["A18"].font = f_sec
    _hdr_row(ws4, 19, [
        "Sector", "Observed SD(v=8)", "Golden Pred SD(v=8)", "i.i.d. CLT Pred",
        "Unrescaled Pool Pred", "Pooled VC Pred", "Within-Sector ANOVA F (H0: tau=0)",
    ])
    fmts4_f3 = {2: "0.00000", 3: "0.00000", 4: "0.00000", 5: "0.00000", 6: "0.00000", 7: "0.000"}
    f3_by = fig["falsification"]["f3"]["by_sector"]
    for idx, s in enumerate(SECTORS):
        ri = 20 + idx
        d = f3_by[s]
        _style_data_row(ws4, ri, [
            s, d["obs_sd_v8"], d["golden_pred_v8"], d["clt_pred_v8"],
            d["unrescaled_pred_v8"], d["pooled_vc_pred_v8"],
            fig["falsification"]["f3"]["within_sector_anova"][s]["F"],
        ], fmts=fmts4_f3, fill=zebra if idx % 2 == 1 else None)
    _style_data_row(ws4, 23, [
        "Cross-Sector Held-Out v=8 MAE", "",
        "=AVERAGE(ABS(C20-B20),ABS(C21-B21),ABS(C22-B22))",
        "=AVERAGE(ABS(D20-B20),ABS(D21-B21),ABS(D22-B22))",
        "=AVERAGE(ABS(E20-B20),ABS(E21-B21),ABS(E22-B22))",
        "=AVERAGE(ABS(F20-B20),ABS(F21-B21),ABS(F22-B22))",
        "",
    ], fmts={3: "0.00000", 4: "0.00000", 5: "0.00000", 6: "0.00000"}, is_bold=True, fill=tot_fill, border=bdr_tot)
    c4_n["C23"] = f"{fig['falsification']['f3']['golden']:.5f}"
    c4_n["D23"] = f"{fig['falsification']['f3']['rivals']['clt_iid']:.5f}"
    c4_n["E23"] = f"{fig['falsification']['f3']['rivals']['unrescaled_pq']:.5f}"
    c4_n["F23"] = f"{fig['falsification']['f3']['rivals']['pooled_vc']:.5f}"

    f3_info = fig["falsification"]["f3"]
    ws4["A25"] = "Cross-Sector Dispersion Heterogeneity Tests (Rejecting Pooled tau, se Across v in {2,3,4,6,8})"
    ws4["A25"].font = f_sec
    het_rows = [
        ("Full Gaussian Mixed-Effects LRT (sector-specific vs pooled tau, se; df=4)", f3_info["cross_sector_lrt_chi2"], "< 1e-300"),
        ("Within-Pool Residual Levene/Brown-Forsythe ANOVA F(2, 33117)", f3_info["cross_sector_levene_F"], f"{f3_info['cross_sector_levene_p']:.2e}"),
        ("Within-Pool Residual Bartlett chi2(2)", f3_info["cross_sector_bartlett_chi2"], "< 1e-300"),
        ("Nested Pool-Variance Scaling ANOVA F(4, 7194) on (L_bar - mu_s)^2 ~ sector*(1 + 1/v)", f3_info["nested_dispersion_anova_F"], f"{f3_info['nested_dispersion_anova_p']:.2e}"),
    ]
    for offset, (lbl, stat_v, p_str) in enumerate(het_rows):
        ri = 26 + offset
        ws4.cell(ri, 1, lbl).font = f_body
        ws4.merge_cells(start_row=ri, start_column=1, end_row=ri, end_column=4)
        c_s = ws4.cell(ri, 5, stat_v)
        c_s.font = f_bold
        c_s.number_format = "#,##0.00"
        c_s.alignment = Alignment(horizontal="right", vertical="center")
        c_p = ws4.cell(ri, 6, f"p = {p_str}")
        c_p.font = f_bold
        c_p.alignment = Alignment(horizontal="right", vertical="center")
        for ci in range(1, 7):
            ws4.cell(ri, ci).border = bdr
            if offset % 2 == 1:
                ws4.cell(ri, ci).fill = zebra

    ch4 = BarChart()
    ch4.type = "col"
    ch4.style = 10
    ch4.title = "FY2027/28 Retained Stop-Loss ECL: Krige Support vs Shortcuts"
    ch4.y_axis.title = "Expected Retained ECL (CAD M)"
    ch4.add_data(Reference(ws4, min_col=8, max_col=11, min_row=12, max_row=15), titles_from_data=True)
    ch4.set_categories(Reference(ws4, min_col=1, min_row=13, max_row=15))
    ch4.width = 17.5
    ch4.height = 9.0
    ws4.add_chart(ch4, "I18")

    for ci, w in enumerate([18, 28, 18, 18, 16, 15, 15, 16, 16, 15, 20, 20, 15, 15], 1):
        ws4.column_dimensions[get_column_letter(ci)].width = w
    ws4.freeze_panes = "A6"
    cached_num["xl/worksheets/sheet4.xml"] = c4_n

    # =========================================================================
    # SHEET 5: Sensitivity & Rivals
    # =========================================================================
    ws5 = wb.create_sheet("Sensitivity & Rivals")
    ws5["A1"] = "Methodological Sensitivity, Rival Routes, and 800-Variant Cartesian Robustness"
    ws5["A1"].font = f_title
    ws5["A2"] = "Every defensible combination across 10 Step 1 frontier specs x 10 Step 2 affine linking specs x 8 Step 3 support specs selects Core Invoice Discounting (0/800 flips)."
    ws5["A2"].font = f_sub

    _hdr_row(ws5, 4, [
        "Route / Scenario", "CORE_DISC Net Contrib (CAD M)", "XBDR_EXPT Net Contrib (CAD M)",
        "INDL_CONF Net Contrib (CAD M)", "Pass Hurdle (CAD M)", "Selected Option", "Matches Golden?",
    ])
    c5_s = {}
    route_order = [
        ("golden", "Golden (Frontier QR + Affine ALS Linking + Krige ANOVA-Gamma)"),
        ("rigorous", "Rigorous Standard Route (1-to-1 LC + Additive TWFE + i.i.d. CLT)"),
        ("reflex", "Reflex Route (Raw Headroom + Raw Lender Mean + i.i.d. CLT)"),
        ("direct", "Direct Raw Archive Route (Raw Headroom + Face Value + Obligor Grain)"),
        ("cutoff", "Cutoff Route (Drop High-LC Q4 + Trimmed TWFE + Emp v=8)"),
        ("generous", "Generous Buffer Route (phi=1.10 + 12% TWFE Cushion + Pool SD)"),
        ("hedge", "Blended Hedge Route (Raw/1-to-1 + Face/TWFE + CLT/Pool)"),
        ("pooled_S1", "Step 1 Pooled Cross-Sector Frontier Alone (phi=0.324)"),
        ("ofs_S2", "Step 2 Additive TWFE Alone (R^2=0.9928, zero mean resid)"),
        ("log_twfe_S2", "Step 2 Multiplicative Log-TWFE Ratio-Only Alone (a_j=0)"),
        ("S1_dropped", "Single Drop: Step 1 Lost Alone (Raw Headroom)"),
        ("S2_dropped", "Single Drop: Step 2 Lost Alone (Raw Lender Mean)"),
        ("S3_dropped", "Single Drop: Step 3 Lost Alone (i.i.d. CLT)"),
        ("S1_S2_dropped", "Pair Drop: Step 1 & Step 2 Lost"),
        ("S1_S3_dropped", "Pair Drop: Step 1 & Step 3 Lost"),
        ("S2_S3_dropped", "Pair Drop: Step 2 & Step 3 Lost"),
    ]
    fmts5 = {2: "#,##0.000", 3: "#,##0.000", 4: "#,##0.000", 5: "#,##0.00"}
    for idx, (rkey, rlabel) in enumerate(route_order):
        ri = 5 + idx
        rd = fig["routes"][rkey]
        f_match = f'=IF(F{ri}=$F$5,"YES","NO")'
        _style_data_row(ws5, ri, [
            rlabel, rd["nc"]["CORE_DISC"], rd["nc"]["XBDR_EXPT"], rd["nc"]["INDL_CONF"],
            rd["nc"]["PASS"], rd["winner_label"], f_match,
        ], fmts=fmts5, is_bold=(rkey == "golden"), fill=accent_ok if rkey == "golden" else (zebra if idx % 2 == 1 else None))
        ws5.cell(ri, 7).alignment = Alignment(horizontal="center", vertical="center")
        c5_s[f"G{ri}"] = "YES" if rd["winner"] == fig["call"] else "NO"

    ws5["A23"] = "800-Variant Cartesian Net Contribution Range (10 x 10 x 8 Defensible Specifications)"
    ws5["A23"].font = f_sec
    _hdr_row(ws5, 24, ["Option Code", "Portfolio Structure", "Cartesian Min (CAD M)", "Golden (CAD M)", "Cartesian Max (CAD M)", "Max Half-Spread (CAD M)"], fill=teal)
    c5_n = {}
    for idx, s in enumerate(list(SECTORS) + ["PASS"]):
        ri = 25 + idx
        lo, hi = fig["cartesian"]["ranges"][s]
        g = fig["golden_nc"][s]
        sp = max(abs(lo - g), abs(hi - g))
        _style_data_row(ws5, ri, [s, LABELS[s], lo, g, hi, f"=MAX(ABS(C{ri}-D{ri}),ABS(E{ri}-D{ri}))"],
                        fmts={3: "#,##0.000", 4: "#,##0.000", 5: "#,##0.000", 6: "#,##0.000"},
                        is_bold=(s == fig["call"]), fill=accent_ok if s == fig["call"] else (zebra if idx % 2 == 1 else None))
        c5_n[f"F{ri}"] = f"{sp:.6f}"

    ws5["A31"] = "Primary Mechanism Parameter +/-10% Stress Perturbations (phi_s, b_j, tau_s)"
    ws5["A31"].font = f_sec
    _hdr_row(ws5, 32, ["Perturbation", "CORE_DISC Net Contrib (CAD M)", "Runner-Up Option", "Runner-Up Net Contrib (CAD M)", "Winning Call"])
    for idx, p in enumerate(fig["perturbations"]):
        ri = 33 + idx
        _style_data_row(ws5, ri, [
            p["input"], p["core_nc_cad_m"], LABELS[p["runner_up"]], p["runner_up_nc_cad_m"], LABELS[p["answer"]],
        ], fmts={2: "#,##0.000", 4: "#,##0.000"}, fill=zebra if idx % 2 == 1 else None)

    for ci, w in enumerate([58, 24, 24, 24, 20, 32, 16], 1):
        ws5.column_dimensions[get_column_letter(ci)].width = w
    ws5.freeze_panes = "A5"
    cached_num["xl/worksheets/sheet5.xml"] = c5_n
    cached_str["xl/worksheets/sheet5.xml"] = c5_s

    # =========================================================================
    # SHEET 6: Assumptions & Notes
    # =========================================================================
    ws6 = wb.create_sheet("Assumptions & Notes")
    ws6["A1"] = "Valuation Basis, Governance Pins, and Data Conformance Notes"
    ws6["A1"].font = f_title
    _hdr_row(ws6, 3, ["Topic", "Governing Specification / Source"])
    notes = [
        ("Operating Window", "FY2027/28 (1 July 2027 to 30 June 2028; four fiscal quarters Q1 to Q4 FY2027/28) per Laurentian_FY28_Buyout_Term_Sheet.pdf Sec. 1.1."),
        ("Archive Cutoff & Package Date", "Historical operational archives close 30 April 2027 (May 2021 to April 2027 for daily facility/LC books; Q2 2021 to Q1 2027 across 24 quarters for syndicated co-lending quotes; Q1 2021 to Q1 2027 for settled obligor credit-loss books). Mandate issued 14 May 2027 (Sec. 1.2)."),
        ("Decision Rule & Hurdle", "Acquire at most one buyout structure delivering the highest FY2027/28 Net Economic Contribution strictly above CAD 5.00M; select Pass if no candidate clears CAD 5.00M (Sec. 2.1)."),
        ("Net Contribution Identity", "Deployable Fee Revenue minus Funded Carrying Charge minus Expected Retained Stop-Loss ECL minus Fixed Acquisition Amortization (CAD 3.40M CORE_DISC, CAD 3.60M XBDR_EXPT, CAD 3.80M INDL_CONF) (Sec. 2.2)."),
        ("Funding Basis & Benchmark", "Buyout seller spreads quoted on SYN_QC_NORD, SYN_ATL_EX, and SYN_WEST_IND are restated onto Laurentian's Master Cooperative Treasury Standard (LAURENTIAN_REF), added to the locked 3.80% FY2027/28 CORRA benchmark, and applied to contracted funded EADs of CAD 135.0M / 225.0M / 315.0M (Sec. 4.1 and 4.2)."),
        ("Archive Hygiene & Exclusions", f"Deduplicated exact batch retransmissions on natural keys ({fig['controls']['daily_unique_rows']:,} unique facility-days, {fig['controls']['quote_final_rows']:,} FINAL syndicated co-lending quotes across {fig['controls']['syndicate_register_rows']:,} facilities, {fig['controls']['loss_settled_rows']:,} settled obligor-quarters). Excluded CANCELLED_PRE_ISSUE LC drafts (Sec. 3.1), VOID_SUPERSEDED quote drafts (Sec. 4.1), VOID_REVERSED loss reversals (Sec. 5.1), and non-valuation reference series outside the contracted buyout cash-flow identity (Sec. 2.2)."),
        ("Unit & Rounding Conventions", "All outputs in CAD millions (CAD M); CAD thousand fields divided by 1,000; credit spreads in bps divided by 10,000 for decimal rates (Sec. 1.3). Full floating-point precision carried through combination with display rounding only; exact ties favour lower retained ECL (Sec. 2.3)."),
        ("Reproducibility & Seed", "Canonical estimation pipeline is deterministic (exact LP HiGHS QR / joint bilinear ALS / unbalanced ANOVA / closed-form Gamma CDF). Optional MC simulation verification (seed 20270514) verified invariant across 5 independent seeds and all 800 Cartesian estimator variants."),
    ]
    for idx, (k, v) in enumerate(notes):
        ri = 4 + idx
        ws6.cell(ri, 1, k).font = f_bold
        ws6.cell(ri, 2, v).font = f_body
        ws6.cell(ri, 1).alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        ws6.cell(ri, 2).alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        ws6.row_dimensions[ri].height = 30 if len(v) < 170 else 48
        for ci in (1, 2):
            ws6.cell(ri, ci).border = bdr
            if idx % 2 == 1:
                ws6.cell(ri, ci).fill = zebra
    ws6.column_dimensions["A"].width = 28
    ws6.column_dimensions["B"].width = 98
    ws6.freeze_panes = "A4"

    out_path = os.path.join(golden_dir, WD.GOLDEN_FILES["xlsx"])
    wb.save(out_path)
    _inject_cached(out_path, cached_num, cached_str)

    c_dt, m_dt = WD.GOLDEN_STAMPS[WD.GOLDEN_FILES["xlsx"]]
    postprocess.normalize_ooxml(
        out_path,
        creator=WD.PERSONAS["vp_risk"][0],
        last_by=WD.PERSONAS["vp_sourcing"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="Laurentian FY2027/28 Commercial Factoring Portfolio Buyout Valuation Workbook",
        excel=True,
        company=WD.ORG_NAME,
    )
    postprocess.own_mtimes(golden_dir, {WD.GOLDEN_FILES["xlsx"]: m_dt})

    n_f, calc_res = verify_calc_recalculation(out_path)
    for s in SECTORS:
        assert abs(calc_res[s] - fig["golden_nc"][s]) < 0.005, (s, calc_res[s], fig["golden_nc"][s])
    assert calc_res["CORE_CALL"] == "ACQUIRE", calc_res
    print(f"Built {out_path} ({os.path.getsize(out_path):,} bytes); Calc verified {n_f} formulas with 0 errors: {calc_res}")
    return out_path


def main():
    fig = _load_figures()
    build_golden_xlsx(fig, WD.GOLDEN_DIR)


if __name__ == "__main__":
    main()
