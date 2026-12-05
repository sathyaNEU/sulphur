"""Build golden deliverables for ag_task6 strictly from figures.json:
1. sipa_district_cooling_evaluation_2027.pptx (5-slide widescreen executive investment review deck with chart)
2. sipa_cooling_valuation_model_2027.xlsx (7-tab live-formula Excel valuation model with native chart)
"""
import io
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

FILES = {
    "pptx": "sipa_district_cooling_evaluation_2027.pptx",
    "wb": "sipa_cooling_valuation_model_2027.xlsx",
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


def _write_workbook(out_dir, fig):
    wb = openpyxl.Workbook()
    title_font = Font(name="Calibri", size=14, bold=True, color=NAVY)
    sub_font = Font(name="Calibri", size=10, italic=True, color="475569")
    sec_font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    bold_font = Font(name="Calibri", size=10, bold=True, color="111827")
    tot_fill = PatternFill("solid", fgColor=ICE)

    row_by_est = {r["estate_id"]: 5 + i for i, r in enumerate(fig["estate_rows"])}

    # Tab 1: Executive_Summary
    ws = wb.active
    ws.title = "Executive_Summary"
    ws["A1"] = "Straits Industrial Park Authority - 2027 Smart Chilled-Water & Pressure Program Valuation"
    ws["A1"].font = title_font
    ws["A2"] = f"Circular SIPA-2027-03 | As-Of {fig['as_of']} | Full Expansion >= SGD 4.50 M | Pilot 2.50 to < 4.50 M | Hold < 2.50 M"
    ws["A2"].font = sub_font

    ws["A4"] = "2027 Portfolio & Causal Program KPI"
    ws["B4"] = "2027 Value (SGD M)"
    ws["C4"] = "Band Low"
    ws["D4"] = "Band High"
    ws["E4"] = "Utility Accounting Basis / Formula Definition"
    r_jw = row_by_est["JURONG-W"]
    r_wl = row_by_est["WOODL-IND"]
    r_cb = row_by_est["CHANG-BIZ"]
    r_ts = row_by_est["TUAS-STH"]
    r_tw = row_by_est["TAMP-WAF"]
    kpis = [
        ("Full 7-Estate Portfolio Net Utility Savings", "=Estate_Valuation_2027!F12",
         fig["portfolio_band"][0], fig["portfolio_band"][1], "Sum of C1 - C2 + C3 across all 7 Singapore estates"),
        ("Full Expansion Group Net Utility Savings", '=SUMIF(Estate_Valuation_2027!I5:I11,"Full Estate Expansion",Estate_Valuation_2027!F5:F11)',
         fig["expansion_band"][0], fig["expansion_band"][1], "TAMP-WAF, TUAS-STH, JURONG-W (>= SGD 4.50 M/yr)"),
        ("Targeted Pilot Group Net Utility Savings", '=SUMIF(Estate_Valuation_2027!I5:I11,"Targeted Sub-Loop Pilot",Estate_Valuation_2027!F5:F11)',
         fig["pilot_band"][0], fig["pilot_band"][1], "PUNG-DIG, CHANG-BIZ, WOODL-IND (SGD 2.50 to < 4.50 M/yr)"),
        ("Component 1: Jurong West Commodity Savings (C1)", f"=Estate_Valuation_2027!C{r_jw}",
         fig["c1_band"][0], fig["c1_band"][1], "S1 Estate-specific 2SLS Wald IV chilled-water bill savings"),
        ("Component 2: High-Press vs Tuas Bypass Spread (C2)", f"=Estate_Valuation_2027!D{r_wl}+Estate_Valuation_2027!D{r_cb}-Estate_Valuation_2027!D{r_ts}",
         fig["c2_band"][0], fig["c2_band"][1], "S2 (WOODL-IND + CHANG-BIZ - TUAS-STH) chiller COP penalty"),
        ("Component 3: Tampines Wafer Peak Savings (C3)", f"=Estate_Valuation_2027!E{r_tw}",
         fig["c3_band"][0], fig["c3_band"][1], "S3 Exact date-aligned EMA coincident-peak demand savings"),
    ]
    for idx, (lbl, fml, blo, bhi, note) in enumerate(kpis, 5):
        ws.cell(row=idx, column=1, value=lbl).font = bold_font
        cv = ws.cell(row=idx, column=2, value=fml)
        cv.font = bold_font
        cv.number_format = "#,##0.00"
        ws.cell(row=idx, column=3, value=blo).number_format = "#,##0.00"
        ws.cell(row=idx, column=4, value=bhi).number_format = "#,##0.00"
        ws.cell(row=idx, column=5, value=note)
    _style_table(ws, 4, 10, 5, [48, 20, 14, 14, 58])

    ws["A12"] = "2027 Industrial Estate Rollout Decisions & Net Utility Savings Summary"
    ws["A12"].font = sec_font
    hdr_t = ["Estate ID", "Industrial Park Estate", "Commodity (C1)", "Bypass (-C2)", "Peak Demand (C3)",
             "Net Savings (SGD M)", "Band Low", "Band High", "Rollout Decision"]
    for c_i, h in enumerate(hdr_t, 1):
        ws.cell(row=13, column=c_i, value=h)
    for i, r in enumerate(fig["estate_rows"]):
        rr = 14 + i
        src_r = 5 + i
        ws.cell(row=rr, column=1, value=f"=Estate_Valuation_2027!A{src_r}")
        ws.cell(row=rr, column=2, value=f"=Estate_Valuation_2027!B{src_r}")
        ws.cell(row=rr, column=3, value=f"=Estate_Valuation_2027!C{src_r}").number_format = "#,##0.00"
        ws.cell(row=rr, column=4, value=f"=-Estate_Valuation_2027!D{src_r}").number_format = "#,##0.00"
        ws.cell(row=rr, column=5, value=f"=Estate_Valuation_2027!E{src_r}").number_format = "#,##0.00"
        ws.cell(row=rr, column=6, value=f"=Estate_Valuation_2027!F{src_r}").number_format = "#,##0.00"
        ws.cell(row=rr, column=7, value=f"=Estate_Valuation_2027!G{src_r}").number_format = "#,##0.00"
        ws.cell(row=rr, column=8, value=f"=Estate_Valuation_2027!H{src_r}").number_format = "#,##0.00"
        tcell = ws.cell(row=rr, column=9, value=f"=Estate_Valuation_2027!I{src_r}")
        fill_c = GREEN_BG if r["rollout_decision"].startswith("Full Estate") else (
            AMBER_BG if r["rollout_decision"].startswith("Targeted") else ROSE_BG
        )
        tcell.fill = PatternFill("solid", fgColor=fill_c)
        tcell.font = bold_font
    ws.cell(row=21, column=1, value="PORTFOLIO")
    ws.cell(row=21, column=2, value="All 7 Straits Industrial Park Estates")
    ws.cell(row=21, column=3, value="=SUM(C14:C20)").number_format = "#,##0.00"
    ws.cell(row=21, column=4, value="=SUM(D14:D20)").number_format = "#,##0.00"
    ws.cell(row=21, column=5, value="=SUM(E14:E20)").number_format = "#,##0.00"
    ws.cell(row=21, column=6, value="=SUM(F14:F20)").number_format = "#,##0.00"
    ws.cell(row=21, column=7, value=fig["portfolio_band"][0]).number_format = "#,##0.00"
    ws.cell(row=21, column=8, value=fig["portfolio_band"][1]).number_format = "#,##0.00"
    ws.cell(row=21, column=9, value="3 Expansion / 3 Pilot / 1 Hold")
    for c_i in range(1, 10):
        ws.cell(row=21, column=c_i).fill = tot_fill
        ws.cell(row=21, column=c_i).font = bold_font
    _style_table(ws, 13, 21, 9, [13, 42, 15, 14, 16, 18, 12, 12, 26])

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "2027 Annual Net Utility Savings by Industrial Estate (SGD M/yr)"
    chart.y_axis.title = "Annual Net Utility Savings (SGD M)"
    chart.x_axis.title = "Industrial Estate"
    chart.add_data(Reference(ws, min_col=6, max_col=6, min_row=13, max_row=20), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=14, max_row=20))
    chart.legend = None
    chart.width = 18.5
    chart.height = 10.0
    ws.add_chart(chart, "A23")
    ws.freeze_panes = "A5"

    # Tab 2: Estate_Valuation_2027 (live identity C1 - C2 + C3 & tier formula)
    ws2 = wb.create_sheet("Estate_Valuation_2027")
    ws2["A1"] = "2027 Three-Stream District Cooling Utility Bill Reconciliation (SGD M/yr)"
    ws2["A1"].font = title_font
    ws2["A2"] = "Utility Accounting Identity: Net_Savings = Commodity_Savings (C1) - Bypass_COP_Penalty (C2) + Coincident_Peak_Savings (C3)"
    ws2["A2"].font = sub_font
    h2 = [
        "Estate ID", "Industrial Park Estate", "Commodity Savings C1 (SGD M)", "Bypass COP Penalty C2 (SGD M)",
        "Peak Demand Savings C3 (SGD M)", "Net Utility Savings (SGD M)", "Band Low", "Band High",
        "Rollout Decision", "2027 Tenants",
    ]
    for c_i, h in enumerate(h2, 1):
        ws2.cell(row=4, column=c_i, value=h)
    for idx, r in enumerate(fig["estate_rows"], 5):
        ws2.cell(row=idx, column=1, value=r["estate_id"])
        ws2.cell(row=idx, column=2, value=r["estate_name"])
        ws2.cell(row=idx, column=3, value=r["commodity_savings_sgd_m"]).number_format = "#,##0.00"
        ws2.cell(row=idx, column=4, value=r["bypass_penalty_sgd_m"]).number_format = "#,##0.00"
        ws2.cell(row=idx, column=5, value=r["peak_demand_savings_sgd_m"]).number_format = "#,##0.00"
        ws2.cell(row=idx, column=6, value=f"=C{idx}-D{idx}+E{idx}").number_format = "#,##0.00"
        ws2.cell(row=idx, column=7, value=r["band_low_sgd_m"]).number_format = "#,##0.00"
        ws2.cell(row=idx, column=8, value=r["band_high_sgd_m"]).number_format = "#,##0.00"
        ws2.cell(row=idx, column=9, value=f'=IF(F{idx}>=4.5,"Full Estate Expansion",IF(F{idx}>=2.5,"Targeted Sub-Loop Pilot","Hold at Current Tariff"))')
        ws2.cell(row=idx, column=10, value=r["tenants_2027"]).number_format = "#,##0"
    ws2.cell(row=12, column=1, value="TOTAL")
    ws2.cell(row=12, column=2, value="Straits Industrial Park Portfolio (7 Estates)")
    for col_i, col_l in [(3, "C"), (4, "D"), (5, "E"), (6, "F")]:
        ws2.cell(row=12, column=col_i, value=f"=SUM({col_l}5:{col_l}11)").number_format = "#,##0.00"
    ws2.cell(row=12, column=7, value=fig["portfolio_band"][0]).number_format = "#,##0.00"
    ws2.cell(row=12, column=8, value=fig["portfolio_band"][1]).number_format = "#,##0.00"
    ws2.cell(row=12, column=9, value="3 Expansion / 3 Pilot / 1 Hold")
    ws2.cell(row=12, column=10, value="=SUM(J5:J11)").number_format = "#,##0"
    for c_i in range(1, 11):
        ws2.cell(row=12, column=c_i).fill = tot_fill
        ws2.cell(row=12, column=c_i).font = bold_font
    _style_table(ws2, 4, 12, 10, [13, 42, 22, 22, 22, 22, 12, 12, 26, 14])
    ws2.freeze_panes = "C5"

    # Tab 3: S1_Lottery_2SLS_IV
    ws3 = wb.create_sheet("S1_Lottery_2SLS_IV")
    ws3["A1"] = "S1: Estate-Specific Two-Sided Noncompliance 2SLS Wald IV Commodity Savings"
    ws3["A1"].font = title_font
    h3 = ["Estate ID", "First-Stage Compliance", "Reduced-Form ITT", "2SLS LATE (log)", "Fractional Reduction", "2027 Commodity Savings (SGD M)"]
    for c_i, h in enumerate(h3, 1):
        ws3.cell(row=3, column=c_i, value=h)
    s1p = fig["s1_params"]
    for idx, r in enumerate(fig["estate_rows"], 4):
        e = r["estate_id"]
        p = s1p[e]
        ws3.cell(row=idx, column=1, value=e)
        ws3.cell(row=idx, column=2, value=p["fs"]).number_format = "0.0%"
        ws3.cell(row=idx, column=3, value=p["itt"]).number_format = "0.0000"
        ws3.cell(row=idx, column=4, value=p["late_log"]).number_format = "0.0000"
        ws3.cell(row=idx, column=5, value=p["frac_red"]).number_format = "0.0%"
        ws3.cell(row=idx, column=6, value=r["commodity_savings_sgd_m"]).number_format = "#,##0.00"
    _style_table(ws3, 3, 10, 6, [14, 22, 18, 16, 20, 26])

    # Tab 4: S2_Bypass_COP_Replay
    ws4 = wb.create_sheet("S2_Bypass_COP_Replay")
    ws4["A1"] = "S2: Nonlinear Bypass-Valve Cracking Pressure & Central Chiller Plant COP Replay"
    ws4["A1"].font = title_font
    s2p = fig["s2_params"]
    bp = s2p["bp"]
    for c_i, h in enumerate(["Physical Hydraulic Parameter", "Estimated Value", "Engineering Role"], 1):
        ws4.cell(row=3, column=c_i, value=h)
    for idx, (k, v, desc) in enumerate([
        ("Valve Cracking Pressure (dp_crack)", bp["crack"], "Differential pressure (bar) where bypass relief opens"),
        ("Bypass Power Coefficient (k_bp)", bp["coef"], "Bypass flow fraction scaling coefficient"),
        ("Bypass Power Exponent (gamma)", bp["exp"], "Convex differential-pressure relief exponent"),
        ("Chiller COP Degradation Slope (alpha_cop)", s2p["alpha_cop"], "Extra plant kWh/RT-hr per unit bypass recirculation"),
        ("Baseline Plant Power (b0)", s2p["b0"], "Baseline central chiller kWh/RT-hr at 25.8 C wet-bulb"),
    ], 4):
        ws4.cell(row=idx, column=1, value=k)
        ws4.cell(row=idx, column=2, value=v).number_format = "0.0000"
        ws4.cell(row=idx, column=3, value=desc)
    _style_table(ws4, 3, 8, 3, [38, 18, 52])

    for c_i, h in enumerate(["Estate ID", "Full-Rollout Loop dp (bar)", "Bypass COP Penalty C2 (SGD M)"], 1):
        ws4.cell(row=11, column=c_i, value=h)
    for idx, r in enumerate(fig["estate_rows"], 12):
        e = r["estate_id"]
        ws4.cell(row=idx, column=1, value=e)
        ws4.cell(row=idx, column=2, value=s2p["dp_full"][e]).number_format = "0.000"
        ws4.cell(row=idx, column=3, value=r["bypass_penalty_sgd_m"]).number_format = "#,##0.00"
    _style_table(ws4, 11, 18, 3, [16, 26, 30])

    # Tab 5: S3_Coincident_Peak
    ws5 = wb.create_sheet("S3_Coincident_Peak")
    ws5["A1"] = "S3: Exact Date-Aligned Chiller Substation Drop & Tenant Backup-DX Rebound (kW/RT)"
    ws5["A1"].font = title_font
    h5 = ["Estate ID", "Gross Chiller Drop (kW/RT)", "Backup-DX Rebound (kW/RT)", "Net Peak Reduction (kW/RT)", "2027 Peak Savings C3 (SGD M)"]
    for c_i, h in enumerate(h5, 1):
        ws5.cell(row=3, column=c_i, value=h)
    s3p = fig["s3_params"]
    for idx, r in enumerate(fig["estate_rows"], 4):
        e = r["estate_id"]
        p = s3p[e]
        ws5.cell(row=idx, column=1, value=e)
        ws5.cell(row=idx, column=2, value=p["gross_kw_per_rt"]).number_format = "0.0000"
        ws5.cell(row=idx, column=3, value=p["dx_rebound_kw_rt"]).number_format = "0.0000"
        ws5.cell(row=idx, column=4, value=f"=B{idx}-C{idx}").number_format = "0.0000"
        ws5.cell(row=idx, column=5, value=r["peak_demand_savings_sgd_m"]).number_format = "#,##0.00"
    _style_table(ws5, 3, 10, 5, [14, 24, 24, 24, 26])

    # Tab 6: Validation_Falsification
    ws6 = wb.create_sheet("Validation_Falsification")
    ws6["A1"] = "Native-Unit 2026 Falsification Diagnostics (F1-F3) & Rival Valuation Comparison"
    ws6["A1"].font = title_font
    h6 = ["Valuation Route", "F1 Split-Half ITT RMSE (pp)", "F2 Hi-dp Plant RMSE (centi-kWh/RT-hr)", "F3 14-Day DX Subbill RMSE (kWh)",
          "Composite Index (x)", "Expansion Total (SGD M)", "Portfolio Net (SGD M)"]
    for c_i, h in enumerate(h6, 1):
        ws6.cell(row=3, column=c_i, value=h)
    for idx, (rk, lbl) in enumerate([
        ("golden", "Validated Six-Table Utility Model (Golden)"),
        ("rigorous", "Rigorous Standard (Unscaled ITT + Flat Loss + Pooled DX Rebound)"),
        ("direct", "Direct Face-Value (As-Treated OLS + Zero Bypass + Gross Plant Peak)"),
        ("cutoff", "Cutoff Route (OLS + Worst Bypass + Worst DX Rebound)"),
        ("over_all", "Uniform Worst-Case Over-Correction"),
    ], 4):
        fr = fig["falsification"][rk]
        rr = fig["routes"][rk]
        ws6.cell(row=idx, column=1, value=lbl)
        ws6.cell(row=idx, column=2, value=fr["f1_pp"]).number_format = "0.000"
        ws6.cell(row=idx, column=3, value=fr["f2_cop"]).number_format = "0.000"
        ws6.cell(row=idx, column=4, value=fr["f3_kwh"]).number_format = "#,##0.0"
        ws6.cell(row=idx, column=5, value=fr["composite"]).number_format = "0.00"
        ws6.cell(row=idx, column=6, value=rr["expansion_total"]).number_format = "#,##0.00"
        ws6.cell(row=idx, column=7, value=rr["portfolio_total"]).number_format = "#,##0.00"
    _style_table(ws6, 3, 8, 7, [56, 24, 30, 28, 18, 22, 22])

    # Tab 7: Sensitivity_Variants
    ws7 = wb.create_sheet("Sensitivity_Variants")
    ws7["A1"] = f"{len(fig['variants'])} Blind Cross-Specification Estimation Variants & Rollout Call Stability"
    ws7["A1"].font = title_font
    h7 = ["Variant Name", "C1 Jurong", "C2 Bypass Spread", "C3 Tampines", "Expansion Total", "Portfolio Net",
          "JURONG-W", "TUAS-STH", "TAMP-WAF", "Rollout Call Matches Golden?"]
    for c_i, h in enumerate(h7, 1):
        ws7.cell(row=3, column=c_i, value=h)
    for idx, v in enumerate(fig["variants"], 4):
        ws7.cell(row=idx, column=1, value=v["name"])
        ws7.cell(row=idx, column=2, value=v["c1"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=3, value=v["c2"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=4, value=v["c3"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=5, value=v["expansion_total"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=6, value=v["portfolio_total"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=7, value=v["members"]["JURONG-W"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=8, value=v["members"]["TUAS-STH"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=9, value=v["members"]["TAMP-WAF"]).number_format = "#,##0.00"
        ws7.cell(row=idx, column=10, value="YES" if v["answer"] == fig["tier_call"] else "NO")
    _style_table(ws7, 3, 3 + len(fig["variants"]), 10, [18, 12, 16, 13, 16, 14, 12, 12, 12, 26])

    wb.save(os.path.join(out_dir, FILES["wb"]))


def _render_estate_chart_png(fig):
    rows = fig["estate_rows"]
    labels = [r["estate_id"] for r in rows]
    vals = [r["net_utility_savings_sgd_m"] for r in rows]
    lo = [r["net_utility_savings_sgd_m"] - r["band_low_sgd_m"] for r in rows]
    hi = [r["band_high_sgd_m"] - r["net_utility_savings_sgd_m"] for r in rows]
    colors_bar = [
        "#1B5E20" if r["rollout_decision"].startswith("Full Estate")
        else ("#B45309" if r["rollout_decision"].startswith("Targeted") else "#991B1B")
        for r in rows
    ]
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig_m, ax = plt.subplots(figsize=(6.4, 4.4), dpi=180)
    y_pos = list(range(len(labels)))[::-1]
    ax.barh(y_pos, vals, color=colors_bar, height=0.62, edgecolor="#1E293B", linewidth=0.5)
    ax.errorbar(vals, y_pos, xerr=[lo, hi], fmt="none", ecolor="#0F172A", elinewidth=1.1, capsize=3)
    ax.axvline(4.50, color="#1B5E20", linestyle="--", linewidth=1.2, label="Full Expansion (SGD 4.50 M)")
    ax.axvline(2.50, color="#B45309", linestyle=":", linewidth=1.2, label="Pilot Hurdle (SGD 2.50 M)")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=9, fontweight="bold")
    ax.set_xlabel("2027 Annual Net Utility Savings (SGD M/yr)", fontsize=9)
    ax.set_title("Estate Net Utility Savings & Honest Bands", fontsize=10.5, fontweight="bold", color="#1E3A5F")
    ax.set_xlim(0, 6.8)
    for y_i, v in zip(y_pos, vals):
        ax.text(v + 0.32, y_i, f"{v:.2f}", va="center", fontsize=8.5, fontweight="bold", color="#0F172A")
    ax.legend(loc="lower right", fontsize=7.8, frameon=True)
    ax.grid(axis="x", linestyle="-", alpha=0.22)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig_m.tight_layout()
    buf = io.BytesIO()
    fig_m.savefig(buf, format="png", metadata={"Software": "SIPA Graphics"})
    plt.close(fig_m)
    buf.seek(0)
    return buf


def _add_header_bar(slide, title, subtitle):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = RGBColor(0x1E, 0x3A, 0x5F)
    bar.line.fill.background()
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(12.2), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = "Calibri"
    p0.font.size = Pt(21)
    p0.font.bold = True
    p0.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    p1 = tf.add_paragraph()
    p1.text = subtitle
    p1.font.name = "Calibri"
    p1.font.size = Pt(11.5)
    p1.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)


def _add_kpi_card(slide, left, top, width, height, label, value, sub, accent):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = RGBColor(0xF8, 0xFA, 0xFC)
    card.line.color.rgb = accent
    card.line.width = Pt(1.5)
    tb = slide.shapes.add_textbox(left + Inches(0.18), top + Inches(0.14), width - Inches(0.36), height - Inches(0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = label
    p0.font.name = "Calibri"
    p0.font.size = Pt(10)
    p0.font.bold = True
    p0.font.color.rgb = accent
    p1 = tf.add_paragraph()
    p1.text = value
    p1.font.name = "Calibri"
    p1.font.size = Pt(24)
    p1.font.bold = True
    p1.space_before = Pt(4)
    p1.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    p2 = tf.add_paragraph()
    p2.text = sub
    p2.font.name = "Calibri"
    p2.font.size = Pt(10)
    p2.space_before = Pt(3)
    p2.font.color.rgb = RGBColor(0x47, 0x55, 0x69)


def _write_pptx(out_dir, fig):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    emap = {r["estate_id"]: r for r in fig["estate_rows"]}
    rt = fig["routes"]
    fal = fig["falsification"]
    wm = fig["writeup_metrics"]

    # Slide 1: Executive Investment Decision & Portfolio KPIs
    s1 = prs.slides.add_slide(blank)
    _add_header_bar(
        s1,
        "2027 Smart Chilled-Water & Pressure Management Program: Investment Review",
        f"Straits Industrial Park Authority | Circular SIPA-2027-03 | As-Of {fig['as_of']} | SGD M/yr under Gazetted Tariffs",
    )
    _add_kpi_card(
        s1, Inches(0.55), Inches(1.35), Inches(3.85), Inches(1.45),
        "PORTFOLIO NET UTILITY SAVINGS",
        f"SGD {fig['portfolio_net_savings_m']:.2f} M/yr",
        f"Band: {fig['portfolio_band'][0]:.2f} to {fig['portfolio_band'][1]:.2f} M across 7 estates",
        RGBColor(0x1E, 0x3A, 0x5F),
    )
    _add_kpi_card(
        s1, Inches(4.74), Inches(1.35), Inches(3.85), Inches(1.45),
        "FULL ESTATE EXPANSION (>= 4.50 M)",
        f"SGD {fig['expansion_cohort_savings_m']:.2f} M/yr",
        "3 Estates: TAMP-WAF, JURONG-W, TUAS-STH",
        RGBColor(0x1B, 0x5E, 0x20),
    )
    _add_kpi_card(
        s1, Inches(8.93), Inches(1.35), Inches(3.85), Inches(1.45),
        "PILOT & HOLD COHORTS",
        f"Pilot SGD {fig['pilot_cohort_savings_m']:.2f} M",
        "Pilot: CHANG-BIZ, PUNG-DIG, WOODL-IND | Hold: SELET-AERO",
        RGBColor(0xB4, 0x53, 0x09),
    )

    tb = s1.shapes.add_textbox(Inches(0.55), Inches(3.05), Inches(12.2), Inches(3.9))
    tf = tb.text_frame
    tf.word_wrap = True
    bullets = [
        ("2027 Rollout Call:",
         f"Approve Full Estate Expansion (>= SGD 4.50 M) for TAMP-WAF (SGD {emap['TAMP-WAF']['net_utility_savings_sgd_m']:.2f} M), "
         f"JURONG-W (SGD {emap['JURONG-W']['net_utility_savings_sgd_m']:.2f} M), and TUAS-STH "
         f"(SGD {emap['TUAS-STH']['net_utility_savings_sgd_m']:.2f} M); fund Targeted Sub-Loop Pilot (2.50 to < 4.50 M) for "
         f"CHANG-BIZ ({emap['CHANG-BIZ']['net_utility_savings_sgd_m']:.2f} M), PUNG-DIG ({emap['PUNG-DIG']['net_utility_savings_sgd_m']:.2f} M), "
         f"and WOODL-IND ({emap['WOODL-IND']['net_utility_savings_sgd_m']:.2f} M); place SELET-AERO ({emap['SELET-AERO']['net_utility_savings_sgd_m']:.2f} M) on Hold."),
        ("Three Decisive Utility Drivers:",
         f"Jurong West 2SLS IV commodity savings C1 = SGD {fig['c1_jurong_commodity_m']:.2f} M; Woodlands plus Changi "
         f"minus Tuas South bypass plant COP penalty spread C2 = SGD {fig['c2_highpress_bypass_m']:.2f} M; Tampines Wafer exact "
         f"date-aligned net coincident-peak savings C3 = SGD {fig['c3_tampines_peak_m']:.2f} M."),
        ("Why Shortcut Appraisals Fail:",
         f"Unscaled ITT, flat distribution losses, and pooled backup-DX rebound collapse Expansion estates to "
         f"JURONG-W {rt['rigorous']['members']['JURONG-W']:.2f} M, TUAS-STH {rt['rigorous']['members']['TUAS-STH']:.2f} M, and "
         f"TAMP-WAF {rt['rigorous']['members']['TAMP-WAF']:.2f} M, failing 2026 validation checks F1-F3 by {fal['rigorous']['composite']:.2f}x."),
        ("Cross-Specification Stability:",
         f"All {wm['variant_count']} blind estimation variants across S1, S2, and S3 and all six +/-5% component perturbations file the exact same 7-estate rollout call with zero straddling bands."),
    ]
    for i, (lead, body) in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(11)
        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name = "Calibri"
        r1.font.size = Pt(13.5)
        r1.font.bold = True
        r1.font.color.rgb = RGBColor(0x1E, 0x3A, 0x5F)
        r2 = p.add_run()
        r2.text = body
        r2.font.name = "Calibri"
        r2.font.size = Pt(13)
        r2.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

    # Slide 2: Estate Valuation Table & Chart
    s2 = prs.slides.add_slide(blank)
    _add_header_bar(
        s2,
        "2027 Estate Net Utility Savings, Stream Decomposition & Uncertainty Bands",
        "Exact utility bill identity: Net Savings = Commodity Savings (C1) - Bypass COP Penalty (C2) + Net Peak Savings (C3)",
    )
    chart_buf = _render_estate_chart_png(fig)
    s2.shapes.add_picture(chart_buf, Inches(0.45), Inches(1.28), width=Inches(6.25))

    rows_n = len(fig["estate_rows"]) + 2
    tbl = s2.shapes.add_table(rows_n, 5, Inches(6.85), Inches(1.32), Inches(6.05), Inches(5.15)).table
    headers = ["Estate", "C1 Comm", "-C2 Byp", "C3 Peak", "Net (Decision)"]
    col_w = [Inches(1.22), Inches(0.92), Inches(0.88), Inches(0.88), Inches(2.15)]
    for i, w in enumerate(col_w):
        tbl.columns[i].width = w
    for c_i, h in enumerate(headers):
        cell = tbl.cell(0, c_i)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(0x1E, 0x3A, 0x5F)
        p = cell.text_frame.paragraphs[0]
        p.font.name = "Calibri"
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        p.alignment = PP_ALIGN.CENTER
    for r_i, r in enumerate(fig["estate_rows"], 1):
        t_sh = "Expansion" if r["rollout_decision"].startswith("Full") else (
            "Pilot" if r["rollout_decision"].startswith("Targeted") else "Hold"
        )
        vals = [
            r["estate_id"],
            f"{r['commodity_savings_sgd_m']:.2f}",
            f"-{r['bypass_penalty_sgd_m']:.2f}",
            f"{r['peak_demand_savings_sgd_m']:.2f}",
            f"{r['net_utility_savings_sgd_m']:.2f} ({t_sh})",
        ]
        for c_i, v in enumerate(vals):
            cell = tbl.cell(r_i, c_i)
            cell.text = v
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Calibri"
            p.font.size = Pt(10)
            p.alignment = PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.RIGHT
    tot_c1 = sum(r["commodity_savings_sgd_m"] for r in fig["estate_rows"])
    tot_c2 = sum(r["bypass_penalty_sgd_m"] for r in fig["estate_rows"])
    tot_c3 = sum(r["peak_demand_savings_sgd_m"] for r in fig["estate_rows"])
    tot_vals = ["PORTFOLIO", f"{tot_c1:.2f}", f"-{tot_c2:.2f}", f"{tot_c3:.2f}", f"{fig['portfolio_net_savings_m']:.2f}"]
    for c_i, v in enumerate(tot_vals):
        cell = tbl.cell(rows_n - 1, c_i)
        cell.text = v
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(0xED, 0xF2, 0xF7)
        p = cell.text_frame.paragraphs[0]
        p.font.name = "Calibri"
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.alignment = PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.RIGHT

    # Slide 3: Three Independent Utility & Econometric Mechanisms
    s3 = prs.slides.add_slide(blank)
    _add_header_bar(
        s3,
        "Three Independent Utility & Hydraulic Mechanisms Driving Estate Decisions",
        "Each mechanism addresses a separate production measurement barrier and independently opens one Expansion estate",
    )
    cards = [
        ("S1: TWO-SIDED NONCOMPLIANCE 2SLS IV",
         f"C1 = SGD {fig['c1_jurong_commodity_m']:.2f} M",
         f"Opens JURONG-W (SGD {emap['JURONG-W']['net_utility_savings_sgd_m']:.2f} M vs "
         f"{rt['S1_lost']['members']['JURONG-W']:.2f} M ITT)\n\n"
         f"JURONG-W exhibits {wm['jurong_fs_pct']:.1f}% priority-queue compliance (F = {wm['jurong_f_first']:.1f}) alongside "
         f"positive self-selection into retrofits. Pre-post wet-bulb adjusted Wald IV recovers {wm['jurong_frac_red_pct']:.1f}% "
         f"true RT-hr savings at SGD {wm['tariff_rt_hr']:.3f}/RT-hr.",
         RGBColor(0x1E, 0x3A, 0x5F)),
        ("S2: BYPASS-VALVE & CHILLER COP REPLAY",
         f"C2 Spread = SGD {fig['c2_highpress_bypass_m']:.2f} M",
         f"Opens TUAS-STH (SGD {emap['TUAS-STH']['net_utility_savings_sgd_m']:.2f} M vs "
         f"{rt['S2_lost']['members']['TUAS-STH']:.2f} M flat loss)\n\n"
         f"Field valve inspections pinpoint bypass cracking at {fig['s2_params']['bp']['crack']:.2f} bar. Full dispatch "
         f"pushes WOODL-IND ({fig['s2_params']['dp_full']['WOODL-IND']:.2f} bar) and CHANG-BIZ ({fig['s2_params']['dp_full']['CHANG-BIZ']:.2f} bar) "
         f"into steep COP penalty while TUAS-STH ({fig['s2_params']['dp_full']['TUAS-STH']:.2f} bar) stays below cracking.",
         RGBColor(0x0F, 0x76, 0x6E)),
        ("S3: ALIGNED CHILLER & DX REBOUND",
         f"C3 = SGD {fig['c3_tampines_peak_m']:.2f} M",
         f"Opens TAMP-WAF (SGD {emap['TAMP-WAF']['net_utility_savings_sgd_m']:.2f} M vs "
         f"{rt['S3_lost']['members']['TAMP-WAF']:.2f} M pooled DX)\n\n"
         f"Aligning staggered 14-day tenant backup-DX subbills over the 4-hr EMA peak window separates TAMP-WAF "
         f"(net {fig['s3_params']['TAMP-WAF']['net_kw_per_rt']:.3f} kW/RT) from high-rebound PUNG-DIG "
         f"({fig['s3_params']['PUNG-DIG']['net_kw_per_rt']:.3f} kW/RT).",
         RGBColor(0x9A, 0x34, 0x12)),
    ]
    for idx, (hdr, val, body, col) in enumerate(cards):
        left = Inches(0.55 + idx * 4.18)
        card = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(1.4), Inches(3.92), Inches(5.35))
        card.fill.solid()
        card.fill.fore_color.rgb = RGBColor(0xF8, 0xFA, 0xFC)
        card.line.color.rgb = col
        card.line.width = Pt(1.5)
        tb_c = s3.shapes.add_textbox(left + Inches(0.2), Inches(1.58), Inches(3.52), Inches(5.0))
        tf_c = tb_c.text_frame
        tf_c.word_wrap = True
        p0 = tf_c.paragraphs[0]
        p0.text = hdr
        p0.font.name = "Calibri"
        p0.font.size = Pt(11)
        p0.font.bold = True
        p0.font.color.rgb = col
        p1 = tf_c.add_paragraph()
        p1.text = val
        p1.font.name = "Calibri"
        p1.font.size = Pt(21)
        p1.font.bold = True
        p1.space_before = Pt(6)
        p1.space_after = Pt(10)
        p1.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
        p2 = tf_c.add_paragraph()
        p2.text = body
        p2.font.name = "Calibri"
        p2.font.size = Pt(11.5)
        p2.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    # Slide 4: 2026 Native-Unit Falsification Diagnostics
    s4 = prs.slides.add_slide(blank)
    _add_header_bar(
        s4,
        "2026 Native-Unit Falsification Diagnostics & Variant Sensitivity",
        f"Validated utility model beats every rival by {fal['rigorous']['composite']:.2f}x to {fal['over_all']['composite']:.2f}x on 2026 checks",
    )
    ftbl = s4.shapes.add_table(6, 5, Inches(0.55), Inches(1.4), Inches(12.2), Inches(2.9)).table
    f_hdrs = ["Valuation Route", "F1 Split-Half ITT (pp)", "F2 Hi-dp Plant (c-kWh/RT-hr)", "F3 14-Day DX Subbill (kWh)", "Composite Ratio"]
    for c_i, h in enumerate(f_hdrs):
        cell = ftbl.cell(0, c_i)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(0x1E, 0x3A, 0x5F)
        p = cell.text_frame.paragraphs[0]
        p.font.name = "Calibri"
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r_i, (lbl, rk) in enumerate([
        ("Validated Six-Table Utility Model (Golden)", "golden"),
        ("Rigorous Standard (Unscaled ITT + Flat Loss + Pooled DX)", "rigorous"),
        ("Direct Face-Value (As-Treated OLS + Zero Bypass + Gross Peak)", "direct"),
        ("Cutoff Route (OLS + Worst Bypass + Worst DX Rebound)", "cutoff"),
        ("Uniform Worst-Case Over-Correction", "over_all"),
    ], 1):
        fv = fal[rk]
        vals = [lbl, f"{fv['f1_pp']:.3f}", f"{fv['f2_cop']:.3f}", f"{fv['f3_kwh']:.1f}", f"{fv['composite']:.2f}x"]
        for c_i, v in enumerate(vals):
            cell = ftbl.cell(r_i, c_i)
            cell.text = v
            if r_i == 1:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xE6, 0xF4, 0xEA)
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Calibri"
            p.font.size = Pt(10.5)
            p.font.bold = (r_i == 1)

    tb4 = s4.shapes.add_textbox(Inches(0.55), Inches(4.55), Inches(12.2), Inches(2.3))
    tf4 = tb4.text_frame
    tf4.word_wrap = True
    notes4 = [
        f"{wm['variant_count']} Blind Variant Battery: 2SLS DiD with/without wet-bulb, 2% trim, ANCOVA level IV, ratio IV, level-DiD IV, power/quadratic Huber/soft_l1/inspection-FE/quadratic-dp bypass fits, and exact date-aligned daily/weekly/biweekly/Fourier2 peak regressions all return the identical 7-estate rollout call.",
        "Parameter Stability: Independent +/-5% perturbations to commodity, bypass COP, and net coincident-peak streams preserve all 7 rollout decisions with zero straddling bands.",
    ]
    for i, line in enumerate(notes4):
        p = tf4.paragraphs[0] if i == 0 else tf4.add_paragraph()
        p.text = "- " + line
        p.space_after = Pt(10)
        p.font.name = "Calibri"
        p.font.size = Pt(12)
        p.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

    # Slide 5: Rejected Alternative Appraisals & 2027 Execution Plan
    s5 = prs.slides.add_slide(blank)
    _add_header_bar(
        s5,
        "Rejected Shortcut Appraisals & 2027 Program Capital Execution",
        "Why neither gross-meter OLS nor pooled plant-loss / DX-rebound averages survive investment audit",
    )
    tb5 = s5.shapes.add_textbox(Inches(0.55), Inches(1.4), Inches(12.2), Inches(5.3))
    tf5 = tb5.text_frame
    tf5.word_wrap = True
    s5_items = [
        ("Rejected - Direct As-Treated OLS, Zero-Bypass & Gross Peak Route:",
         f"Yields SGD {rt['direct']['portfolio_total']:.2f} M portfolio savings; falsely promotes "
         f"WOODL-IND ({rt['direct']['members']['WOODL-IND']:.2f} M), CHANG-BIZ ({rt['direct']['members']['CHANG-BIZ']:.2f} M), "
         f"and PUNG-DIG ({rt['direct']['members']['PUNG-DIG']:.2f} M) into Full Expansion while demoting JURONG-W, TUAS-STH, and TAMP-WAF."),
        ("Rejected - Rigorous Standard (Unscaled ITT + Flat Loss + Pooled DX):",
         f"Collapses portfolio net savings to SGD {rt['rigorous']['portfolio_total']:.2f} M and misclassifies four of seven estates, "
         "dropping JURONG-W, PUNG-DIG, and TAMP-WAF into Hold and TUAS-STH into Pilot."),
        ("Rejected - Generous Over-Correction Route:",
         f"Inflates portfolio savings to SGD {rt['generous']['portfolio_total']:.2f} M by scaling every estate by Jurong West's "
         "minimum compliance while omitting bypass COP losses and backup-DX rebound, pushing Pilot estates above SGD 4.50 M."),
        ("2027 Capital Deployment Mandate:",
         f"Proceed immediately with Full Estate Expansion at TAMP-WAF, JURONG-W, and TUAS-STH (SGD {fig['expansion_cohort_savings_m']:.2f} M/yr combined); "
         f"limit CHANG-BIZ, PUNG-DIG, and WOODL-IND to Targeted Sub-Loop Pilots (SGD {fig['pilot_cohort_savings_m']:.2f} M/yr) pending loop hydraulic upgrades; "
         f"hold SELET-AERO (SGD {emap['SELET-AERO']['net_utility_savings_sgd_m']:.2f} M/yr) at current tariff."),
    ]
    for i, (lead, txt) in enumerate(s5_items):
        p = tf5.paragraphs[0] if i == 0 else tf5.add_paragraph()
        p.space_after = Pt(14)
        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name = "Calibri"
        r1.font.size = Pt(13)
        r1.font.bold = True
        r1.font.color.rgb = RGBColor(0x1E, 0x3A, 0x5F)
        r2 = p.add_run()
        r2.text = txt
        r2.font.name = "Calibri"
        r2.font.size = Pt(12.5)
        r2.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

    prs.save(os.path.join(out_dir, FILES["pptx"]))


def build(out_dir, fig):
    os.makedirs(out_dir, exist_ok=True)
    _write_workbook(out_dir, fig)
    _write_pptx(out_dir, fig)
