"""Build golden deliverables for ag_task2 strictly from figures.json:
1. steiermark_active_enterprise_register_2027.csv (Central Register Portal upload, STMK-REG-2027 Sec 5.1)
2. steiermark_register_conformation_2027.xlsx (7-tab live-formula workbook with comparison bar chart)
3. steiermark_grant_tier_briefing_2027.pptx (5-slide widescreen executive briefing deck opening on the call)
"""
import csv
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
    "csv": "steiermark_active_enterprise_register_2027.csv",
    "wb": "steiermark_register_conformation_2027.xlsx",
    "pptx": "steiermark_grant_tier_briefing_2027.pptx",
}

NAVY = "1B365D"
SLATE = "2E5266"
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


def _write_csv(out_dir, fig):
    cols = [
        "district_id",
        "surviving_registered_2027",
        "true_duplicates_removed",
        "reactivated_enterprises_2027",
        "official_active_enterprises_2027",
        "count_band_low",
        "count_band_high",
        "grant_tier",
    ]
    path = os.path.join(out_dir, FILES["csv"])
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in fig["district_rows"]:
            w.writerow([
                r["district_id"],
                r["surviving_registered_2027"],
                r["true_duplicates_removed"],
                r["reactivated_enterprises_2027"],
                r["official_active_enterprises_2027"],
                r["count_band_low"],
                r["count_band_high"],
                r["grant_tier"],
            ])


def _write_xlsx(out_dir, fig):
    wb = openpyxl.Workbook()
    title_font = Font(name="Calibri", size=14, bold=True, color=NAVY)
    sub_font = Font(name="Calibri", size=10, italic=True, color="475569")
    sec_font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    bold_font = Font(name="Calibri", size=10, bold=True, color="111827")
    tot_fill = PatternFill("solid", fgColor=ICE)

    # Tab 1: Executive_Summary (live formulas linking to District_Register_2027)
    ws = wb.active
    ws.title = "Executive_Summary"
    ws["A1"] = "Landesamt Steiermark-Nord - 2027 Official Active Enterprise Register & Municipal Grant Tiers"
    ws["A1"].font = title_font
    ws["A2"] = f"Standard STMK-REG-2027 Conformation | Reference Cut-Off: {fig['as_of']} | 7 Statistical Districts"
    ws["A2"].font = sub_font

    ws["A4"] = "Regional Control Metric"
    ws["B4"] = "2027 Official Count"
    ws["C4"] = "Honest Band Low"
    ws["D4"] = "Honest Band High"
    ws["E4"] = "Standard Reference / Formula Basis"
    kpis = [
        ("Total Official Active Enterprises (E_total)", "=District_Register_2027!F12",
         fig["total_band"][0], fig["total_band"][1], "STMK-REG-2027 Sec 2.0 (All 7 districts)"),
        ("Expansion Grant Tier Subtotal (>= 10,000)", '=SUMIF(District_Register_2027!I5:I11,"Expansion Grant Tier",District_Register_2027!F5:F11)',
         fig["expansion_band"][0], fig["expansion_band"][1], "LIEZ-EN, GRAZ-ST, LEOB-MT"),
        ("Net Deduplicated Survivors (C1 - C2)", "=District_Register_2027!C12-District_Register_2027!D12",
         fig["net_dedup_band"][0], fig["net_dedup_band"][1], "Surviving Registered less True Duplicates"),
        ("Component 1: Surviving Registered Enterprises (C1)", "=District_Register_2027!C12",
         fig["c1_band"][0], fig["c1_band"][1], "S1 District visibility + Weibull age survival + 2027 entries"),
        ("Component 2: True Cross-Register Duplicates Removed (C2)", "=District_Register_2027!D12",
         fig["c2_band"][0], fig["c2_band"][1], "S2 Keyed FB_NR + district x park conflict-marker inversion"),
        ("Component 3: Expected 2027 Dormant Reactivations (C3)", "=District_Register_2027!E12",
         fig["c3_band"][0], fig["c3_band"][1], "S3 Longitudinal logistic hazard on 2027 macro outlook"),
    ]
    for idx, row in enumerate(kpis, 5):
        for c_i, val in enumerate(row, 1):
            ws.cell(row=idx, column=c_i, value=val)
        for c_i in (2, 3, 4):
            ws.cell(row=idx, column=c_i).number_format = "#,##0"
        ws.cell(row=idx, column=1).font = bold_font
        ws.cell(row=idx, column=2).font = bold_font
    _style_table(ws, 4, 10, 5, [48, 20, 18, 18, 48])

    ws["A12"] = "2027 Municipal Economic Grant Tier Summary"
    ws["A12"].font = sec_font
    ws.append([])
    headers_t = ["District ID", "District Territory", "Official Active 2027", "Band Low", "Band High", "Grant Tier",
                 "Expansion Threshold", "Maintenance Threshold"]
    for c_i, h in enumerate(headers_t, 1):
        ws.cell(row=13, column=c_i, value=h)
    for i, r in enumerate(fig["district_rows"]):
        rr = 14 + i
        src_r = 5 + i
        ws.cell(row=rr, column=1, value=f"=District_Register_2027!A{src_r}")
        ws.cell(row=rr, column=2, value=f"=District_Register_2027!B{src_r}")
        ws.cell(row=rr, column=3, value=f"=District_Register_2027!F{src_r}")
        ws.cell(row=rr, column=4, value=f"=District_Register_2027!G{src_r}")
        ws.cell(row=rr, column=5, value=f"=District_Register_2027!H{src_r}")
        ws.cell(row=rr, column=6, value=f"=District_Register_2027!I{src_r}")
        ws.cell(row=rr, column=7, value=10000)
        ws.cell(row=rr, column=8, value=7000)
        for c_i in (3, 4, 5, 7, 8):
            ws.cell(row=rr, column=c_i).number_format = "#,##0"
        tier_fill = GREEN_BG if r["grant_tier"].startswith("Expansion") else (
            AMBER_BG if r["grant_tier"].startswith("Maintenance") else ROSE_BG
        )
        ws.cell(row=rr, column=6).fill = PatternFill("solid", fgColor=tier_fill)
        ws.cell(row=rr, column=6).font = bold_font
    _style_table(ws, 13, 20, 8, [14, 30, 20, 14, 14, 24, 20, 22])

    # Comparison BarChart on Executive_Summary
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "2027 Official Active Enterprises by Styrian District"
    chart.y_axis.title = "Active Enterprises"
    chart.x_axis.title = "Statistical District"
    data_ref = Reference(ws, min_col=3, max_col=3, min_row=13, max_row=20)
    cats_ref = Reference(ws, min_col=1, min_row=14, max_row=20)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.legend = None
    chart.width = 18.5
    chart.height = 10.0
    ws.add_chart(chart, "A22")
    ws.freeze_panes = "A5"

    # Tab 2: District_Register_2027 (full reconciled register table with live identity & tier IF formulas)
    ws2 = wb.create_sheet("District_Register_2027")
    ws2["A1"] = "2027 Conformed Active Enterprise Register by Styrian Statistical District"
    ws2["A1"].font = title_font
    ws2["A2"] = "Identity: E_d = N_surv_2027 - Delta_true_dup + R_react_2027 | Tiers: >=10,000 Expansion, 7,000-9,999 Maintenance, <7,000 Consolidation"
    ws2["A2"].font = sub_font
    h2 = [
        "District ID", "District Territory", "Surviving Registered 2027 (N_surv)",
        "True Duplicates Removed (Delta_dup)", "Reactivated Enterprises 2027 (R_react)",
        "Official Active Enterprises 2027 (E_d)", "Honest Band Low", "Honest Band High", "2027 Grant Tier",
        "Raw 2026 Active Court Filings", "2027 New Incorporations",
    ]
    for c_i, h in enumerate(h2, 1):
        ws2.cell(row=4, column=c_i, value=h)
    for idx, r in enumerate(fig["district_rows"], 5):
        ws2.cell(row=idx, column=1, value=r["district_id"])
        ws2.cell(row=idx, column=2, value=r["district_name"])
        ws2.cell(row=idx, column=3, value=r["surviving_registered_2027"])
        ws2.cell(row=idx, column=4, value=r["true_duplicates_removed"])
        ws2.cell(row=idx, column=5, value=r["reactivated_enterprises_2027"])
        ws2.cell(row=idx, column=6, value=f"=C{idx}-D{idx}+E{idx}")
        ws2.cell(row=idx, column=7, value=r["count_band_low"])
        ws2.cell(row=idx, column=8, value=r["count_band_high"])
        ws2.cell(row=idx, column=9, value=f'=IF(F{idx}>=10000,"Expansion Grant Tier",IF(F{idx}>=7000,"Maintenance Grant Tier","Consolidation Grant Tier"))')
        ws2.cell(row=idx, column=10, value=r["raw_court_active_2026"])
        ws2.cell(row=idx, column=11, value=r["new_incorporations_2027"])
        for c_i in (3, 4, 5, 6, 7, 8, 10, 11):
            ws2.cell(row=idx, column=c_i).number_format = "#,##0"
    # Total Row 12
    ws2.cell(row=12, column=1, value="TOTAL")
    ws2.cell(row=12, column=2, value="Landesamt Steiermark-Nord (7 Districts)")
    for c_i, col in [(3, "C"), (4, "D"), (5, "E"), (6, "F"), (10, "J"), (11, "K")]:
        ws2.cell(row=12, column=c_i, value=f"=SUM({col}5:{col}11)")
        ws2.cell(row=12, column=c_i).number_format = "#,##0"
    ws2.cell(row=12, column=7, value=fig["total_band"][0]).number_format = "#,##0"
    ws2.cell(row=12, column=8, value=fig["total_band"][1]).number_format = "#,##0"
    ws2.cell(row=12, column=9, value="3 Expansion / 3 Maintenance / 1 Consolidation")
    for c_i in range(1, 12):
        ws2.cell(row=12, column=c_i).fill = tot_fill
        ws2.cell(row=12, column=c_i).font = bold_font
    _style_table(ws2, 4, 12, 11, [14, 30, 22, 22, 22, 24, 16, 16, 26, 20, 18])
    ws2.freeze_panes = "C5"

    # Tab 3: S1_Visibility_Survival
    ws3 = wb.create_sheet("S1_Visibility_Survival")
    ws3["A1"] = "S1: Area-Frame Field Canvass Visibility Intercept & Weibull Age-Cohort Survival Fits"
    ws3["A1"].font = title_font
    h3 = ["District ID", "Fitted Field Visibility (v_d)", "Weibull Scale Hazard (lambda_d)", "Weibull Shape (gamma_d)",
          "Raw Active Court 2026", "Projected 2027 New Entries", "2027 Surviving Registered (N_surv)"]
    for c_i, h in enumerate(h3, 1):
        ws3.cell(row=3, column=c_i, value=h)
    for idx, r in enumerate(fig["district_rows"], 4):
        d = r["district_id"]
        sp = fig["s1_params"][d]
        ws3.cell(row=idx, column=1, value=d)
        ws3.cell(row=idx, column=2, value=sp["v_vis"]).number_format = "0.0%"
        ws3.cell(row=idx, column=3, value=sp["lam"]).number_format = "0.0000"
        ws3.cell(row=idx, column=4, value=sp["gam"]).number_format = "0.0000"
        ws3.cell(row=idx, column=5, value=r["raw_court_active_2026"]).number_format = "#,##0"
        ws3.cell(row=idx, column=6, value=r["new_incorporations_2027"]).number_format = "#,##0"
        ws3.cell(row=idx, column=7, value=r["surviving_registered_2027"]).number_format = "#,##0"
    ws3.cell(row=11, column=1, value="TOTAL").font = bold_font
    ws3.cell(row=11, column=5, value="=SUM(E4:E10)").number_format = "#,##0"
    ws3.cell(row=11, column=6, value="=SUM(F4:F10)").number_format = "#,##0"
    ws3.cell(row=11, column=7, value="=SUM(G4:G10)").number_format = "#,##0"
    for c_i in range(1, 8):
        ws3.cell(row=11, column=c_i).fill = tot_fill
        ws3.cell(row=11, column=c_i).font = bold_font
    _style_table(ws3, 3, 11, 7, [14, 24, 26, 22, 22, 24, 28])

    # Tab 4: S2_Linkage_Inversion
    ws4 = wb.create_sheet("S2_Linkage_Inversion")
    ws4["A1"] = "S2: Stratified District x Industrial-Park Conflict-Marker Inversion"
    ws4["A1"].font = title_font
    ws4["A2"] = f"Verified FB_NR Clerical Conflict Baseline (eps_hat) = {fig['s2_params']['eps_hat'] * 100.0:.2f}% ({fig['pack_stats']['verified_fbnr_conflicts']} of {fig['pack_stats']['verified_fbnr_rows']} verified pairs)"
    ws4["A2"].font = sub_font
    h4 = ["District ID", "Industrial Park Zone", "Candidate Conflict Rate (c_obs)", "Random Baseline (c_rand)",
          "Inverted True-Dup Share (pi_hat)", "District Total True Duplicates Removed"]
    for c_i, h in enumerate(h4, 1):
        ws4.cell(row=4, column=c_i, value=h)
    r_i = 5
    for r in fig["district_rows"]:
        d = r["district_id"]
        for st in ("PARK", "NON_PARK"):
            sv = fig["s2_params"]["strata"][d][st]
            ws4.cell(row=r_i, column=1, value=d)
            ws4.cell(row=r_i, column=2, value=st)
            ws4.cell(row=r_i, column=3, value=sv["c_obs"]).number_format = "0.0%"
            ws4.cell(row=r_i, column=4, value=sv["c_rand"]).number_format = "0.0%"
            ws4.cell(row=r_i, column=5, value=sv["pi_hat"]).number_format = "0.0%"
            ws4.cell(row=r_i, column=6, value=r["true_duplicates_removed"] if st == "PARK" else None)
            if st == "PARK":
                ws4.cell(row=r_i, column=6).number_format = "#,##0"
            r_i += 1
    ws4.cell(row=r_i, column=1, value="TOTAL")
    ws4.cell(row=r_i, column=6, value=f"=SUM(F5:F{r_i - 1})").number_format = "#,##0"
    for c_i in range(1, 7):
        ws4.cell(row=r_i, column=c_i).fill = tot_fill
        ws4.cell(row=r_i, column=c_i).font = bold_font
    _style_table(ws4, 4, r_i, 6, [14, 22, 26, 24, 26, 30])

    # Tab 5: S3_Dormant_Reactivation
    ws5 = wb.create_sheet("S3_Dormant_Reactivation")
    ws5["A1"] = "S3: Longitudinal Dormant Payroll Reactivation Logistic Model (2022-2025 -> 2027)"
    ws5["A1"].font = title_font
    h5 = ["Model Coefficient", "Fitted Value (Log-Odds)"]
    for c_i, h in enumerate(h5, 1):
        ws5.cell(row=3, column=c_i, value=h)
    coef_rows = [
        ("Intercept (Base: ALPINE_TOURISM)", fig["s3_params"]["intercept"]),
        ("Sector: CONSTRUCTION vs ALPINE_TOURISM", fig["s3_params"]["sec_construction"]),
        ("Sector: MANUFACTURING vs ALPINE_TOURISM", fig["s3_params"]["sec_manufacturing"]),
        ("Sector: RETAIL_SERVICES vs ALPINE_TOURISM", fig["s3_params"]["sec_retail_services"]),
        ("Prior Reactivation Spells (count)", fig["s3_params"]["prior_spells"]),
        ("Log(1 + Dormancy Quarters)", fig["s3_params"]["log1p_dormancy_q"]),
        ("District Macro Demand Growth Index", fig["s3_params"]["macro_demand_idx"]),
    ]
    for idx, (lbl, val) in enumerate(coef_rows, 4):
        ws5.cell(row=idx, column=1, value=lbl)
        ws5.cell(row=idx, column=2, value=val).number_format = "0.0000"
    _style_table(ws5, 3, 10, 2, [42, 24])

    ws5["A12"] = "District 2027 Expected Reactivations"
    ws5["A12"].font = sec_font
    for c_i, h in enumerate(["District ID", "2027 Macro Demand Growth", "2027 Expected Reactivations"], 1):
        ws5.cell(row=13, column=c_i, value=h)
    for idx, r in enumerate(fig["district_rows"], 14):
        ws5.cell(row=idx, column=1, value=r["district_id"])
        ws5.cell(row=idx, column=2, value=r["macro_demand_2027"]).number_format = "0.00"
        ws5.cell(row=idx, column=3, value=r["reactivated_enterprises_2027"]).number_format = "#,##0"
    ws5.cell(row=21, column=1, value="TOTAL")
    ws5.cell(row=21, column=3, value="=SUM(C14:C20)").number_format = "#,##0"
    for c_i in range(1, 4):
        ws5.cell(row=21, column=c_i).fill = tot_fill
        ws5.cell(row=21, column=c_i).font = bold_font
    _style_table(ws5, 13, 21, 3, [42, 24, 28])

    # Tab 6: Falsification_Variants
    ws6 = wb.create_sheet("Falsification_Variants")
    ws6["A1"] = "2026 Native-Unit Falsification Diagnostics (F1-F3) & 15 Honest Estimation Variants"
    ws6["A1"].font = title_font
    hf = ["Route", "F1 Canvass Age RMSE (pp)", "F2 Park Conflict RMSE (pp)", "F3 Spell Calibration RMSE (pp)",
          "Composite Error Ratio"]
    for c_i, h in enumerate(hf, 1):
        ws6.cell(row=3, column=c_i, value=h)
    for idx, rk in enumerate(["golden", "cutoff", "rigorous", "direct", "over_all"], 4):
        fv = fig["falsification"][rk]
        ws6.cell(row=idx, column=1, value=rk)
        ws6.cell(row=idx, column=2, value=fv["f1_pp"]).number_format = "0.00"
        ws6.cell(row=idx, column=3, value=fv["f2_pp"]).number_format = "0.00"
        ws6.cell(row=idx, column=4, value=fv["f3_pp"]).number_format = "0.00"
        ws6.cell(row=idx, column=5, value=fv["composite"]).number_format = "0.00\"x\""
    _style_table(ws6, 3, 8, 5, [28, 24, 24, 26, 20])

    ws6["A10"] = "15 Honest Blind Estimation Variants (100% Preserve Exact 7-District Grant Tier Call)"
    ws6["A10"].font = sec_font
    hv = ["Variant Name", "C1 Surviving", "C2 Duplicates", "C3 Reactivated", "Total Active", "Exact Call Match"]
    for c_i, h in enumerate(hv, 1):
        ws6.cell(row=11, column=c_i, value=h)
    for idx, v in enumerate(fig["variants"], 12):
        ws6.cell(row=idx, column=1, value=v["name"])
        ws6.cell(row=idx, column=2, value=v["c1"]).number_format = "#,##0"
        ws6.cell(row=idx, column=3, value=v["c2"]).number_format = "#,##0"
        ws6.cell(row=idx, column=4, value=v["c3"]).number_format = "#,##0"
        ws6.cell(row=idx, column=5, value=v["total_active"]).number_format = "#,##0"
        ws6.cell(row=idx, column=6, value="YES" if v["answer"] == fig["tier_call"] else "NO")
    _style_table(ws6, 11, 11 + len(fig["variants"]), 6, [28, 16, 16, 16, 16, 18])

    # Tab 7: Route_Comparison
    ws7 = wb.create_sheet("Route_Comparison")
    ws7["A1"] = "Comparison of Conformed Golden Register Against Shortcut & Over-Correction Routes"
    ws7["A1"].font = title_font
    hr = ["District ID", "Golden Official", "Direct Canvass", "Rigorous Standard", "Cutoff Route", "Generous Over-Corr",
          "Hedge Blend", "S1 Lost Only", "S2 Lost Only", "S3 Lost Only"]
    for c_i, h in enumerate(hr, 1):
        ws7.cell(row=3, column=c_i, value=h)
    rt = fig["routes"]
    for idx, r in enumerate(fig["district_rows"], 4):
        d = r["district_id"]
        vals = [
            d, r["official_active_enterprises_2027"], rt["direct"]["members"][d], rt["rigorous"]["members"][d],
            rt["cutoff"]["members"][d], rt["generous"]["members"][d], rt["hedge"]["members"][d],
            rt["S1_lost"]["members"][d], rt["S2_lost"]["members"][d], rt["S3_lost"]["members"][d],
        ]
        for c_i, v in enumerate(vals, 1):
            ws7.cell(row=idx, column=c_i, value=v)
            if c_i > 1:
                ws7.cell(row=idx, column=c_i).number_format = "#,##0"
    ws7.cell(row=11, column=1, value="TOTAL")
    for c_i in range(2, 11):
        col = openpyxl.utils.get_column_letter(c_i)
        ws7.cell(row=11, column=c_i, value=f"=SUM({col}4:{col}10)").number_format = "#,##0"
    for c_i in range(1, 11):
        ws7.cell(row=11, column=c_i).fill = tot_fill
        ws7.cell(row=11, column=c_i).font = bold_font
    _style_table(ws7, 3, 11, 10, [14, 16, 16, 18, 16, 18, 14, 14, 14, 14])

    wb.save(os.path.join(out_dir, FILES["wb"]))


def _render_district_chart_png(fig):
    rows = fig["district_rows"]
    labels = [r["district_id"] for r in rows]
    vals = [r["official_active_enterprises_2027"] for r in rows]
    lo = [r["official_active_enterprises_2027"] - r["count_band_low"] for r in rows]
    hi = [r["count_band_high"] - r["official_active_enterprises_2027"] for r in rows]
    cols = ["#1B5E20" if v >= 10000 else ("#B45309" if v >= 7000 else "#991B1B") for v in vals]

    fig_m, ax = plt.subplots(figsize=(7.6, 4.3), dpi=180)
    x = range(len(labels))
    bars = ax.bar(x, vals, color=cols, width=0.58, edgecolor="#1E293B", linewidth=0.6, zorder=3)
    ax.errorbar(x, vals, yerr=[lo, hi], fmt="none", ecolor="#0F172A", elinewidth=1.4, capsize=4, zorder=4)
    ax.axhline(10000, color="#1B5E20", linestyle="--", linewidth=1.2, label="Expansion Tier (>= 10,000)")
    ax.axhline(7000, color="#B45309", linestyle=":", linewidth=1.2, label="Maintenance Tier (>= 7,000)")
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2.0, v + 420, f"{v:,}", ha="center", va="bottom",
                fontsize=8.5, fontweight="bold", color="#0F172A")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=9, fontweight="bold")
    ax.set_ylabel("2027 Official Active Enterprises", fontsize=9.5, fontweight="bold")
    ax.set_ylim(0, 13600)
    ax.grid(axis="y", linestyle="-", alpha=0.25, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper right", frameon=True, fontsize=8.2)
    plt.tight_layout()
    buf = io.BytesIO()
    fig_m.savefig(buf, format="png", dpi=180)
    plt.close(fig_m)
    buf.seek(0)
    return buf


def _add_header_bar(slide, title_text, sub_text):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = RGBColor(0x1B, 0x36, 0x5D)
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(12.2), Inches(0.5))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    tb2 = slide.shapes.add_textbox(Inches(0.55), Inches(0.64), Inches(12.2), Inches(0.32))
    p2 = tb2.text_frame.paragraphs[0]
    p2.text = sub_text
    p2.font.name = "Calibri"
    p2.font.size = Pt(11)
    p2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)


def _add_kpi_card(slide, left, top, width, height, label, value, sub, accent_rgb):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = RGBColor(0xF8, 0xFA, 0xFC)
    card.line.color.rgb = accent_rgb
    card.line.width = Pt(1.5)

    tb = slide.shapes.add_textbox(left + Inches(0.18), top + Inches(0.12), width - Inches(0.36), height - Inches(0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = label
    p1.font.name = "Calibri"
    p1.font.size = Pt(10.5)
    p1.font.bold = True
    p1.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    p2 = tf.add_paragraph()
    p2.text = value
    p2.font.name = "Calibri"
    p2.font.size = Pt(24)
    p2.font.bold = True
    p2.font.color.rgb = accent_rgb

    p3 = tf.add_paragraph()
    p3.text = sub
    p3.font.name = "Calibri"
    p3.font.size = Pt(9.5)
    p3.font.color.rgb = RGBColor(0x33, 0x41, 0x55)


def _write_pptx(out_dir, fig):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    dmap = {r["district_id"]: r for r in fig["district_rows"]}
    fal = fig["falsification"]
    rt = fig["routes"]

    # Slide 1: Executive Decision Call
    s1 = prs.slides.add_slide(blank)
    _add_header_bar(
        s1,
        "2027 Official Active Enterprise Register & Municipal Grant Tier Call",
        f"Landesamt Steiermark-Nord | Standard STMK-REG-2027 | Cut-Off: {fig['as_of']}",
    )
    _add_kpi_card(
        s1, Inches(0.55), Inches(1.35), Inches(3.85), Inches(1.45),
        "TOTAL ACTIVE ENTERPRISES (2027)",
        f"{fig['total_active_enterprises']:,}",
        f"Honest band: {fig['total_band'][0]:,} to {fig['total_band'][1]:,}",
        RGBColor(0x1B, 0x36, 0x5D),
    )
    _add_kpi_card(
        s1, Inches(4.74), Inches(1.35), Inches(3.85), Inches(1.45),
        "EXPANSION GRANT TIER (>= 10,000)",
        "LIEZ-EN, GRAZ-ST, LEOB-MT",
        f"Subtotal: {fig['expansion_tier_enterprises']:,} active firms",
        RGBColor(0x1B, 0x5E, 0x20),
    )
    _add_kpi_card(
        s1, Inches(8.93), Inches(1.35), Inches(3.85), Inches(1.45),
        "MAINTENANCE & CONSOLIDATION",
        "3 Maint / 1 Consol",
        "Maint: WEIZ-OS, BRUC-MZ, MURT-OB | Consol: HART-FU",
        RGBColor(0xB4, 0x53, 0x09),
    )

    tb = s1.shapes.add_textbox(Inches(0.55), Inches(3.05), Inches(12.2), Inches(3.9))
    tf = tb.text_frame
    tf.word_wrap = True
    bullets = [
        ("Grant Tier Call:",
         f"Assign LIEZ-EN ({dmap['LIEZ-EN']['official_active_enterprises_2027']:,}), "
         f"GRAZ-ST ({dmap['GRAZ-ST']['official_active_enterprises_2027']:,}), and "
         f"LEOB-MT ({dmap['LEOB-MT']['official_active_enterprises_2027']:,}) to Expansion Grant Tier; "
         f"WEIZ-OS ({dmap['WEIZ-OS']['official_active_enterprises_2027']:,}), "
         f"BRUC-MZ ({dmap['BRUC-MZ']['official_active_enterprises_2027']:,}), and "
         f"MURT-OB ({dmap['MURT-OB']['official_active_enterprises_2027']:,}) to Maintenance; "
         f"HART-FU ({dmap['HART-FU']['official_active_enterprises_2027']:,}) to Consolidation."),
        ("Register Component Bridge:",
         f"Surviving Registered C1 = {fig['c1_surviving_registered_2027']:,} minus True Duplicates Removed "
         f"C2 = {fig['c2_true_duplicates_removed']:,} (Net Deduplicated Survivors = {fig['net_dedup_survivors']:,}) "
         f"plus Expected 2027 Dormant Reactivations C3 = {fig['c3_reactivated_enterprises_2027']:,}."),
        ("Why Shortcut Register Joins Fail:",
         f"Standard pooled visibility, independent Fellegi-Sunter linkage, and pooled reactivation drop all three "
         f"Expansion districts below 10,000 (total {rt['rigorous']['total_active']:,}) and fail 2026 native-unit "
         f"falsification diagnostics by {fal['rigorous']['composite']:.1f}x."),
        ("Robustness:",
         "Every district clears its nearest grant boundary by at least 1,193 enterprises; all 15 blind estimation "
         "variants and all six +/-20% component perturbations preserve the identical seven-district tier call."),
    ]
    for i, (lead, body) in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(11)
        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name = "Calibri"
        r1.font.size = Pt(13.5)
        r1.font.bold = True
        r1.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        r2 = p.add_run()
        r2.text = body
        r2.font.name = "Calibri"
        r2.font.size = Pt(13)
        r2.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

    # Slide 2: District Table & Comparison Chart
    s2 = prs.slides.add_slide(blank)
    _add_header_bar(
        s2,
        "2027 Conformed Active Enterprise Counts & Uncertainty Ranges by District",
        "All seven districts sit cleanly clear of the 7,000 and 10,000 Standard STMK-REG-2027 boundaries",
    )
    chart_buf = _render_district_chart_png(fig)
    s2.shapes.add_picture(chart_buf, Inches(0.45), Inches(1.28), width=Inches(6.35))

    rows_n = len(fig["district_rows"]) + 2
    tbl_shape = s2.shapes.add_table(rows_n, 5, Inches(6.95), Inches(1.32), Inches(5.95), Inches(5.15))
    tbl = tbl_shape.table
    headers = ["District", "N_surv", "Dup", "React", "Active (Tier)"]
    col_w = [Inches(1.12), Inches(0.95), Inches(0.85), Inches(0.85), Inches(2.18)]
    for i, w in enumerate(col_w):
        tbl.columns[i].width = w
    for c_i, h in enumerate(headers):
        cell = tbl.cell(0, c_i)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        p = cell.text_frame.paragraphs[0]
        p.font.name = "Calibri"
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        p.alignment = PP_ALIGN.CENTER
    for r_i, r in enumerate(fig["district_rows"], 1):
        tier_short = r["grant_tier"].split()[0]
        vals = [
            r["district_id"],
            f"{r['surviving_registered_2027']:,}",
            f"{r['true_duplicates_removed']:,}",
            f"{r['reactivated_enterprises_2027']:,}",
            f"{r['official_active_enterprises_2027']:,} ({tier_short})",
        ]
        for c_i, v in enumerate(vals):
            cell = tbl.cell(r_i, c_i)
            cell.text = v
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Calibri"
            p.font.size = Pt(10)
            p.alignment = PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.RIGHT
    tot_vals = [
        "TOTAL",
        f"{fig['c1_surviving_registered_2027']:,}",
        f"{fig['c2_true_duplicates_removed']:,}",
        f"{fig['c3_reactivated_enterprises_2027']:,}",
        f"{fig['total_active_enterprises']:,}",
    ]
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

    # Slide 3: Three Independent Register Conformation Adjustments
    s3 = prs.slides.add_slide(blank)
    _add_header_bar(
        s3,
        "Three Independent Observation Mechanisms Driving the 2027 Register Conformation",
        "Each adjustment addresses a separate administrative-register bias and independently opens one Expansion district",
    )
    cards = [
        ("S1: FIELD VISIBILITY vs AGE SURVIVAL",
         f"C1 = {fig['c1_surviving_registered_2027']:,}",
         f"Opens GRAZ-ST ({dmap['GRAZ-ST']['official_active_enterprises_2027']:,} vs "
         f"{rt['S1_lost']['members']['GRAZ-ST']:,} pooled)\n\n"
         f"Jointly fits district canvass visibility intercept (GRAZ-ST v = {fig['s1_params']['GRAZ-ST']['v_vis']*100:.1f}% "
         f"vs rural 76-80%) and Weibull cohort survival across ages 0-24, separating home-office non-visibility "
         "from true silent exits before aging cohorts to 2027.",
         RGBColor(0x1B, 0x36, 0x5D)),
        ("S2: STRATIFIED CONFLICT-MARKER DEDUP",
         f"C2 = {fig['c2_true_duplicates_removed']:,}",
         f"Opens LEOB-MT ({dmap['LEOB-MT']['official_active_enterprises_2027']:,} vs "
         f"{rt['S2_lost']['members']['LEOB-MT']:,} Fellegi-Sunter)\n\n"
         f"Calibrates clerical conflict baseline eps = {fig['s2_params']['eps_hat']*100:.2f}% on verified FB_NR pairs "
         f"and inverts unused BIC/birth-hash conflicts by district x industrial-park zone "
         f"(LEOB-MT PARK true-dup share {fig['s2_params']['strata']['LEOB-MT']['PARK']['pi_hat']*100:.1f}% vs 94% FS).",
         RGBColor(0x0F, 0x76, 0x6E)),
        ("S3: LONGITUDINAL DORMANT REACTIVATION",
         f"C3 = {fig['c3_reactivated_enterprises_2027']:,}",
         f"Opens LIEZ-EN ({dmap['LIEZ-EN']['official_active_enterprises_2027']:,} vs "
         f"{rt['S3_lost']['members']['LIEZ-EN']:,} pooled)\n\n"
         "Fits longitudinal logistic reactivation hazard on 25,200 2022-2025 payroll spell transitions across sector "
         f"seasonality, repeat spells (+{fig['s3_params']['prior_spells']:.2f} log-odds), log dormancy duration "
         f"({fig['s3_params']['log1p_dormancy_q']:.2f}), and 2027 district macro demand.",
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
        p1.font.size = Pt(22)
        p1.font.bold = True
        p1.space_before = Pt(6)
        p1.space_after = Pt(10)
        p1.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
        p2 = tf_c.add_paragraph()
        p2.text = body
        p2.font.name = "Calibri"
        p2.font.size = Pt(11.5)
        p2.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    # Slide 4: 2026 Native-Unit Falsification & Robustness
    s4 = prs.slides.add_slide(blank)
    _add_header_bar(
        s4,
        "2026 Native-Unit Falsification Diagnostics & Estimation Sensitivity",
        "Conformed estimators beat every shortcut and over-correction rival by 14.1x to 42.5x on 2026 checks",
    )
    ftbl = s4.shapes.add_table(6, 5, Inches(0.55), Inches(1.4), Inches(12.2), Inches(2.9)).table
    f_hdrs = ["Estimation Route", "F1 Canvass Age RMSE (pp)", "F2 Park Conflict RMSE (pp)",
              "F3 Spell Calib RMSE (pp)", "Composite Ratio"]
    for c_i, h in enumerate(f_hdrs):
        cell = ftbl.cell(0, c_i)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        p = cell.text_frame.paragraphs[0]
        p.font.name = "Calibri"
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    route_labels = [
        ("Validated Conformed Register (Golden)", "golden"),
        ("Cutoff Route (Canvass + Pooled Conflict + <=2Q)", "cutoff"),
        ("Rigorous Standard (Pooled Vis + FS + Pooled Rate)", "rigorous"),
        ("Direct Raw Register / Deterministic", "direct"),
        ("Over-Correction (Zero Silent Exit / Zero Unkeyed Dup)", "over_all"),
    ]
    for r_i, (lbl, rk) in enumerate(route_labels, 1):
        fv = fal[rk]
        vals = [lbl, f"{fv['f1_pp']:.2f}", f"{fv['f2_pp']:.2f}", f"{fv['f3_pp']:.2f}", f"{fv['composite']:.2f}x"]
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
        "15 Blind Variant Battery: Huber/Cauchy/unweighted/Binomial-MLE Weibull fits, 85% cohort subsamples, Jeffreys Bayesian and 3%-6% empirical-Bayes conflict shrinkage, +/-50 bps typo bounds, L2-regularized logit, sqrt-duration, cloglog link, and joint robust estimation all produce the identical 7-district grant tier assignment.",
        "Parameter Forcing: Independent +/-20% perturbations to fitted survival hazards, unkeyed duplicate shares, and reactivation propensities preserve every single district's tier assignment.",
    ]
    for i, line in enumerate(notes4):
        p = tf4.paragraphs[0] if i == 0 else tf4.add_paragraph()
        p.text = "- " + line
        p.space_after = Pt(10)
        p.font.name = "Calibri"
        p.font.size = Pt(12)
        p.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

    # Slide 5: Rejected Shortcut Routes & Budget Implementation
    s5 = prs.slides.add_slide(blank)
    _add_header_bar(
        s5,
        "Rejected Alternative Routes & 2027 Provincial Budget Filing Actions",
        "Why neither under-counting shortcuts nor unadjusted raw register totals survive audit",
    )
    tb5 = s5.shapes.add_textbox(Inches(0.55), Inches(1.4), Inches(12.2), Inches(5.3))
    tf5 = tb5.text_frame
    tf5.word_wrap = True
    s5_items = [
        ("Rejected - Direct Canvass-Scaled Route:",
         f"Yields {rt['direct']['total_active']:,} total active firms; misclassifies six of seven districts "
         f"(all three Expansion and all three Maintenance districts fall below 7,000 into Consolidation)."),
        ("Rejected - Rigorous Standard Route (Pooled Visibility + Fellegi-Sunter + Pooled Return):",
         f"Yields {rt['rigorous']['total_active']:,} total active firms; misclassifies all three Expansion districts "
         f"(GRAZ-ST {rt['rigorous']['members']['GRAZ-ST']:,}, LEOB-MT {rt['rigorous']['members']['LEOB-MT']:,}, "
         f"LIEZ-EN {rt['rigorous']['members']['LIEZ-EN']:,})."),
        ("Rejected - Generous Over-Correction / Raw-Register Route:",
         f"Yields {rt['generous']['total_active']:,} active firms; over-promotes Maintenance districts "
         f"BRUC-MZ ({rt['generous']['members']['BRUC-MZ']:,}), WEIZ-OS ({rt['generous']['members']['WEIZ-OS']:,}), "
         f"and MURT-OB ({rt['generous']['members']['MURT-OB']:,}) into Expansion and lifts HART-FU above 7,000."),
        ("Immediate Filing Actions (1 February 2027 Deadline):",
         "Transmit steiermark_active_enterprise_register_2027.csv to the Landesamt Central Register Portal, archive "
         "steiermark_register_conformation_2027.xlsx with the Provincial Budget Inspectorate, and lock 2027 Expansion "
         "appropriations for LIEZ-EN, GRAZ-ST, and LEOB-MT."),
    ]
    for i, (lead, txt) in enumerate(s5_items):
        p = tf5.paragraphs[0] if i == 0 else tf5.add_paragraph()
        p.space_after = Pt(14)
        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name = "Calibri"
        r1.font.size = Pt(13)
        r1.font.bold = True
        r1.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        r2 = p.add_run()
        r2.text = txt
        r2.font.name = "Calibri"
        r2.font.size = Pt(12.5)
        r2.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

    prs.save(os.path.join(out_dir, FILES["pptx"]))


def build(out_dir, fig):
    os.makedirs(out_dir, exist_ok=True)
    _write_csv(out_dir, fig)
    _write_xlsx(out_dir, fig)
    _write_pptx(out_dir, fig)
