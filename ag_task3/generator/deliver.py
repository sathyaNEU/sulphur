"""Build golden deliverables for ag_task3 strictly from figures.json:
1. osph_winter_surveillance_model_2027.xlsx (7-tab live-formula workbook with native comparison chart)
2. osph_winter_preparedness_briefing_2027.pptx (5-slide widescreen executive preparedness deck opening on the call)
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
    "wb": "osph_winter_surveillance_model_2027.xlsx",
    "pptx": "osph_winter_preparedness_briefing_2027.pptx",
}

TEAL = "1B4332"
SLATE = "2D6A4F"
ICE = "EDF6F2"
RED_BG = "FCE8E6"
AMBER_BG = "FEF7E0"
GREEN_BG = "E6F4EA"
BORDER_GRAY = "CBD5E1"


def _thin_border():
    s = Side(style="thin", color=BORDER_GRAY)
    return Border(left=s, right=s, top=s, bottom=s)


def _style_table(ws, hdr_row, max_row, max_col, widths):
    hdr_fill = PatternFill("solid", fgColor=TEAL)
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


def _write_xlsx(out_dir, fig):
    wb = openpyxl.Workbook()
    title_font = Font(name="Calibri", size=14, bold=True, color=TEAL)
    sub_font = Font(name="Calibri", size=10, italic=True, color="475569")
    sec_font = Font(name="Calibri", size=11, bold=True, color=TEAL)
    bold_font = Font(name="Calibri", size=10, bold=True, color="111827")
    tot_fill = PatternFill("solid", fgColor=ICE)

    # Tab 1: Executive_Summary
    ws = wb.active
    ws.title = "Executive_Summary"
    ws["A1"] = "Otago & Southland Public Health Directorate - Winter 2027 Respiratory Surveillance & Intervention Tiers"
    ws["A1"].font = title_font
    ws["A2"] = f"Standard OSPH-SURV-2027 Filing | As-Of {fig['as_of']} | Outbreak Alert >= 95.0 | Elevated Watch 60.0 to < 95.0 | Baseline < 60.0"
    ws["A2"].font = sub_font

    ws["A4"] = "Regional Surveillance KPI"
    ws["B4"] = "Winter 2027 Value"
    ws["C4"] = "Band Low"
    ws["D4"] = "Band High"
    ws["E4"] = "Standard Basis / Formula Definition"
    kpis = [
        ("Population-Weighted Regional Mean Incidence (per 100k)", "=Catchment_Incidence_2027!H12",
         fig["regional_band"][0], fig["regional_band"][1], "Population-weighted sum across 7 catchments", "0.00"),
        ("Outbreak Alert Cohort Mean Incidence (per 100k)", '=AVERAGEIF(Catchment_Incidence_2027!L5:L11,"Outbreak Alert",Catchment_Incidence_2027!H5:H11)',
         fig["alert_band"][0], fig["alert_band"][1], "Unweighted mean of Alert catchments (CLUT-05, FIOR-07, QUEE-03)", "0.00"),
        ("Outbreak Alert Cohort Weekly Community Cases", '=SUMIF(Catchment_Incidence_2027!L5:L11,"Outbreak Alert",Catchment_Incidence_2027!I5:I11)',
         fig["alert_cases_band"][0], fig["alert_cases_band"][1], "Weekly case total across Alert catchments (CLUT-05, FIOR-07, QUEE-03)", "0.0"),
        ("Total Regional Weekly Community Cases", "=Catchment_Incidence_2027!I12",
         fig["cases_band"][0], fig["cases_band"][1], "Sum of Catchment Rate x (Pop_k / 100)", "0.0"),
        ("Component 1: Regional Clinical Incidence (C1, per 100k)", "=Catchment_Incidence_2027!E12",
         fig["c1_band"][0], fig["c1_band"][1], "S1 Tripartite latent-class EM + platform-aware inversion", "0.00"),
        ("Component 2: Regional Wastewater Incidence (C2, per 100k)", "=Catchment_Incidence_2027!F12",
         fig["c2_band"][0], fig["c2_band"][1], "S2 Nonlinear storm dilution + 11-day shedding deconvolution", "0.00"),
        ("Component 3: Regional Serology Incidence (C3, per 100k)", "=Catchment_Incidence_2027!G12",
         fig["c3_band"][0], fig["c3_band"][1], "S3 Per-lab affine transfer-aliquot calibration (>= 1.65 IU/mL)", "0.00"),
    ]
    for idx, (lbl, fml, blo, bhi, note, nfmt) in enumerate(kpis, 5):
        ws.cell(row=idx, column=1, value=lbl).font = bold_font
        c_v = ws.cell(row=idx, column=2, value=fml)
        c_v.font = bold_font
        c_v.number_format = nfmt
        ws.cell(row=idx, column=3, value=blo).number_format = nfmt
        ws.cell(row=idx, column=4, value=bhi).number_format = nfmt
        ws.cell(row=idx, column=5, value=note)
    _style_table(ws, 4, 11, 5, [48, 18, 14, 14, 54])

    ws["A13"] = "Winter 2027 Catchment Intervention Tier Assignments"
    ws["A13"].font = sec_font
    hdr_t = ["Catchment ID", "Territory", "Pop (k)", "Peak Rate (per 100k)", "Band Low", "Band High", "Weekly Cases", "Intervention Tier"]
    for c_i, h in enumerate(hdr_t, 1):
        ws.cell(row=14, column=c_i, value=h)
    for i, r in enumerate(fig["catchment_rows"]):
        rr = 15 + i
        src_r = 5 + i
        ws.cell(row=rr, column=1, value=f"=Catchment_Incidence_2027!A{src_r}")
        ws.cell(row=rr, column=2, value=f"=Catchment_Incidence_2027!B{src_r}")
        ws.cell(row=rr, column=3, value=f"=Catchment_Incidence_2027!C{src_r}").number_format = "0.0"
        ws.cell(row=rr, column=4, value=f"=Catchment_Incidence_2027!H{src_r}").number_format = "0.00"
        ws.cell(row=rr, column=5, value=f"=Catchment_Incidence_2027!J{src_r}").number_format = "0.00"
        ws.cell(row=rr, column=6, value=f"=Catchment_Incidence_2027!K{src_r}").number_format = "0.00"
        ws.cell(row=rr, column=7, value=f"=Catchment_Incidence_2027!I{src_r}").number_format = "0.0"
        tcell = ws.cell(row=rr, column=8, value=f"=Catchment_Incidence_2027!L{src_r}")
        fill_c = RED_BG if r["intervention_tier"] == "Outbreak Alert" else (
            AMBER_BG if r["intervention_tier"] == "Elevated Watch" else GREEN_BG
        )
        tcell.fill = PatternFill("solid", fgColor=fill_c)
        tcell.font = bold_font
    _style_table(ws, 14, 21, 8, [14, 34, 10, 18, 12, 12, 14, 18])

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Winter 2027 Peak Incident Respiratory Rate by Catchment (per 100k)"
    chart.y_axis.title = "Cases per 100,000"
    chart.x_axis.title = "Catchment"
    chart.add_data(Reference(ws, min_col=4, max_col=4, min_row=14, max_row=21), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=15, max_row=21))
    chart.legend = None
    chart.width = 18.5
    chart.height = 10.0
    ws.add_chart(chart, "A23")
    ws.freeze_panes = "A5"

    # Tab 2: Catchment_Incidence_2027
    ws2 = wb.create_sheet("Catchment_Incidence_2027")
    ws2["A1"] = "Catchment Peak Winter 2027 Three-Stream Incidence Decomposition"
    ws2["A1"].font = title_font
    ws2["A2"] = "Standard OSPH-SURV-2027 Identity: Peak Rate = Clinical + Wastewater + Serology | Alert >= 95.0 | Watch 60.0 to < 95.0 | Baseline < 60.0"
    ws2["A2"].font = sub_font
    h2 = [
        "Catchment ID", "Territory", "Pop (k)", "Pop Weight", "Clinical (per 100k)", "Wastewater (per 100k)",
        "Serology (per 100k)", "Total Peak Rate (per 100k)", "Weekly Cases", "Band Low", "Band High", "Intervention Tier",
    ]
    for c_i, h in enumerate(h2, 1):
        ws2.cell(row=4, column=c_i, value=h)
    for idx, r in enumerate(fig["catchment_rows"], 5):
        ws2.cell(row=idx, column=1, value=r["catchment_id"])
        ws2.cell(row=idx, column=2, value=r["catchment_name"])
        ws2.cell(row=idx, column=3, value=r["pop_k"]).number_format = "0.0"
        ws2.cell(row=idx, column=4, value=f"=C{idx}/$C$12").number_format = "0.00%"
        ws2.cell(row=idx, column=5, value=r["clinical_incidence_2027"]).number_format = "0.00"
        ws2.cell(row=idx, column=6, value=r["wastewater_incidence_2027"]).number_format = "0.00"
        ws2.cell(row=idx, column=7, value=r["serology_incidence_2027"]).number_format = "0.00"
        ws2.cell(row=idx, column=8, value=f"=E{idx}+F{idx}+G{idx}").number_format = "0.00"
        ws2.cell(row=idx, column=9, value=f"=H{idx}*C{idx}/100").number_format = "0.0"
        ws2.cell(row=idx, column=10, value=r["band_low"]).number_format = "0.00"
        ws2.cell(row=idx, column=11, value=r["band_high"]).number_format = "0.00"
        ws2.cell(row=idx, column=12, value=f'=IF(H{idx}>=95,"Outbreak Alert",IF(H{idx}>=60,"Elevated Watch","Baseline"))')
    # Row 12: Regional Weighted Summary
    ws2.cell(row=12, column=1, value="REGIONAL")
    ws2.cell(row=12, column=2, value="Population-Weighted Mean / Total Cases")
    ws2.cell(row=12, column=3, value="=SUM(C5:C11)").number_format = "0.0"
    ws2.cell(row=12, column=4, value="=SUM(D5:D11)").number_format = "0.00%"
    for col_i, col_l in [(5, "E"), (6, "F"), (7, "G"), (8, "H")]:
        ws2.cell(row=12, column=col_i, value=f"=SUMPRODUCT($D$5:$D$11,{col_l}5:{col_l}11)").number_format = "0.00"
    ws2.cell(row=12, column=9, value="=SUM(I5:I11)").number_format = "0.0"
    ws2.cell(row=12, column=10, value=fig["regional_band"][0]).number_format = "0.00"
    ws2.cell(row=12, column=11, value=fig["regional_band"][1]).number_format = "0.00"
    ws2.cell(row=12, column=12, value="3 Alert / 3 Watch / 1 Baseline")
    for c_i in range(1, 13):
        ws2.cell(row=12, column=c_i).fill = tot_fill
        ws2.cell(row=12, column=c_i).font = bold_font
    _style_table(ws2, 4, 12, 12, [14, 34, 10, 12, 16, 18, 16, 20, 14, 12, 12, 22])
    ws2.freeze_panes = "C5"

    # Tab 3: S1_Clinical_LatentClass
    ws3 = wb.create_sheet("S1_Clinical_LatentClass")
    ws3["A1"] = "S1: Blind Hui-Walter Tripartite Diagnostic Parameters & Catchment Clinical Rates"
    ws3["A1"].font = title_font
    ws3.append([])
    for c_i, h in enumerate(["Diagnostic Platform", "Estimated Sensitivity (Se)", "Estimated Specificity (Sp)"], 1):
        ws3.cell(row=3, column=c_i, value=h)
    plats = ["LAB_FAST_AG", "LAB_MULTIPLEX", "LAB_SENTINEL"]
    for i, pname in enumerate(plats, 4):
        ws3.cell(row=i, column=1, value=pname)
        ws3.cell(row=i, column=2, value=fig["s1_params"]["se"][i - 4]).number_format = "0.000"
        ws3.cell(row=i, column=3, value=fig["s1_params"]["sp"][i - 4]).number_format = "0.000"
    _style_table(ws3, 3, 6, 3, [22, 24, 24])

    for c_i, h in enumerate(["Catchment ID", "Estimated True Clinical Prevalence", "2027 Clinical Incidence (per 100k)"], 1):
        ws3.cell(row=9, column=c_i, value=h)
    for idx, r in enumerate(fig["catchment_rows"], 10):
        c = r["catchment_id"]
        ws3.cell(row=idx, column=1, value=c)
        ws3.cell(row=idx, column=2, value=fig["s1_params"]["p_hat"][c]).number_format = "0.00%"
        ws3.cell(row=idx, column=3, value=r["clinical_incidence_2027"]).number_format = "0.00"
    _style_table(ws3, 9, 16, 3, [22, 32, 30])

    # Tab 4: S2_Wastewater_Deconv
    ws4 = wb.create_sheet("S2_Wastewater_Deconv")
    ws4["A1"] = "S2: Storm-Water Dilution Exponent, Shedding Kernel Parameters & Subclinical Rates"
    ws4["A1"].font = title_font
    for c_i, h in enumerate(["Parameter", "Estimated Value", "Interpretation"], 1):
        ws4.cell(row=3, column=c_i, value=h)
    ws4.cell(row=4, column=1, value="Inflow Dilution Exponent (gamma_dil)")
    ws4.cell(row=4, column=2, value=fig["s2_params"]["gamma_dil"]).number_format = "0.000"
    ws4.cell(row=4, column=3, value="Nonlinear storm-water infiltration scaling on Q_obs / Q_dry")
    ws4.cell(row=5, column=1, value="Shedding Peak Lag (mu_k, days)")
    ws4.cell(row=5, column=2, value=fig["s2_params"]["mu_k"]).number_format = "0.000"
    ws4.cell(row=5, column=3, value="Peak fecal viral shedding lag post symptom onset")
    ws4.cell(row=6, column=1, value="Shedding Tail Decay (dec_k, per day)")
    ws4.cell(row=6, column=2, value=fig["s2_params"]["dec_k"]).number_format = "0.000"
    ws4.cell(row=6, column=3, value="Exponential biological tail decay across 11-day support")
    _style_table(ws4, 3, 6, 3, [34, 18, 52])

    for c_i, h in enumerate(["Catchment ID", "Wastewater Plant", "2027 Wastewater Incidence (per 100k)"], 1):
        ws4.cell(row=9, column=c_i, value=h)
    for idx, r in enumerate(fig["catchment_rows"], 10):
        ws4.cell(row=idx, column=1, value=r["catchment_id"])
        ws4.cell(row=idx, column=2, value=r["wastewater_plant"])
        ws4.cell(row=idx, column=3, value=r["wastewater_incidence_2027"]).number_format = "0.00"
    _style_table(ws4, 9, 16, 3, [22, 24, 34])

    # Tab 5: S3_Serology_Aliquots
    ws5 = wb.create_sheet("S3_Serology_Aliquots")
    ws5["A1"] = "S3: Per-Laboratory Affine Transfer-Aliquot Calibration & Community Serology Rates"
    ws5["A1"].font = title_font
    for c_i, h in enumerate(["Regional Laboratory", "Intercept Offset (a_L)", "Multiplicative Slope (b_L)"], 1):
        ws5.cell(row=3, column=c_i, value=h)
    labs = ["LAB_NORTH", "LAB_SOUTH", "LAB_ALPINE"]
    for i, lname in enumerate(labs, 4):
        ws5.cell(row=i, column=1, value=lname)
        ws5.cell(row=i, column=2, value=fig["s3_params"]["a_hat"][i - 4]).number_format = "0.0000"
        ws5.cell(row=i, column=3, value=fig["s3_params"]["b_hat"][i - 4]).number_format = "0.0000"
    _style_table(ws5, 3, 6, 3, [22, 24, 24])

    for c_i, h in enumerate(["Catchment ID", "Assigned Lab", "2027 Serology Incidence (per 100k)"], 1):
        ws5.cell(row=9, column=c_i, value=h)
    for idx, r in enumerate(fig["catchment_rows"], 10):
        ws5.cell(row=idx, column=1, value=r["catchment_id"])
        ws5.cell(row=idx, column=2, value=r["serology_lab"])
        ws5.cell(row=idx, column=3, value=r["serology_incidence_2027"]).number_format = "0.00"
    _style_table(ws5, 9, 16, 3, [22, 22, 32])

    # Tab 6: Validation_Falsification
    ws6 = wb.create_sheet("Validation_Falsification")
    ws6["A1"] = "2026 Native-Unit Surveillance Falsification Checks (F1-F3) & Rival Route Comparison"
    ws6["A1"].font = title_font
    h6 = ["Estimation Route", "F1 Tripartite 8-Cell RMSE (pp)", "F2 Wet-Weather WW RMSE (%)", "F3 High-Titer Aliquot RMSE (IUx100)",
          "Composite Index (x)", "Regional Mean (per 100k)", "Weekly Cases"]
    for c_i, h in enumerate(h6, 1):
        ws6.cell(row=3, column=c_i, value=h)
    route_labels = [
        ("golden", "Validated Three-Stream Model (Golden)"),
        ("rigorous", "Rigorous Standard (Pooled RG + Linear Flow + Additive Offset)"),
        ("cutoff", "Cutoff (Nominal Se + Dry-Day WW + Pooled Lab Slope)"),
        ("direct", "Direct Face-Value (Raw Positivity + Raw RNA + Raw IgG)"),
        ("over_all", "Uniform Worst-Case Over-Correction"),
    ]
    for idx, (rk, rlbl) in enumerate(route_labels, 4):
        f_r = fig["falsification"][rk]
        r_r = fig["routes"][rk]
        ws6.cell(row=idx, column=1, value=rlbl)
        ws6.cell(row=idx, column=2, value=f_r["f1_pp"]).number_format = "0.000"
        ws6.cell(row=idx, column=3, value=f_r["f2_pct"]).number_format = "0.000"
        ws6.cell(row=idx, column=4, value=f_r["f3_iu100"]).number_format = "0.000"
        ws6.cell(row=idx, column=5, value=f_r["composite"]).number_format = "0.00"
        ws6.cell(row=idx, column=6, value=r_r["regional_mean"]).number_format = "0.00"
        ws6.cell(row=idx, column=7, value=r_r["weekly_cases"]).number_format = "0.0"
    _style_table(ws6, 3, 8, 7, [48, 22, 22, 24, 16, 20, 14])

    # Tab 7: Sensitivity_Variants
    ws7 = wb.create_sheet("Sensitivity_Variants")
    ws7["A1"] = "20 Estimand-Faithful Blind Estimation Variants & +/-15% Parameter Forcing Perturbations"
    ws7["A1"].font = title_font
    h7 = ["Variant Name", "C1 Clinical", "C2 Wastewater", "C3 Serology", "Regional Mean", "Weekly Cases",
          "CLUT-05", "FIOR-07", "QUEE-03", "Tier Call Matches Golden?"]
    for c_i, h in enumerate(h7, 1):
        ws7.cell(row=3, column=c_i, value=h)
    for idx, v in enumerate(fig["variants"], 4):
        ws7.cell(row=idx, column=1, value=v["name"])
        ws7.cell(row=idx, column=2, value=v["c1"]).number_format = "0.00"
        ws7.cell(row=idx, column=3, value=v["c2"]).number_format = "0.00"
        ws7.cell(row=idx, column=4, value=v["c3"]).number_format = "0.00"
        ws7.cell(row=idx, column=5, value=v["regional_mean"]).number_format = "0.00"
        ws7.cell(row=idx, column=6, value=v["weekly_cases"]).number_format = "0.0"
        ws7.cell(row=idx, column=7, value=v["members"]["CLUT-05"]).number_format = "0.00"
        ws7.cell(row=idx, column=8, value=v["members"]["FIOR-07"]).number_format = "0.00"
        ws7.cell(row=idx, column=9, value=v["members"]["QUEE-03"]).number_format = "0.00"
        ws7.cell(row=idx, column=10, value="YES" if v["answer"] == fig["tier_call"] else "NO")
    _style_table(ws7, 3, 3 + len(fig["variants"]), 10, [24, 12, 14, 12, 14, 14, 12, 12, 12, 24])

    wb.save(os.path.join(out_dir, FILES["wb"]))


def _chart_png(fig):
    rows = fig["catchment_rows"]
    labels = [r["catchment_id"] for r in rows]
    c1 = [r["clinical_incidence_2027"] for r in rows]
    c2 = [r["wastewater_incidence_2027"] for r in rows]
    c3 = [r["serology_incidence_2027"] for r in rows]
    rig = [r["rigorous_incidence"] for r in rows]
    x = range(len(labels))

    fig_m, ax = plt.subplots(figsize=(8.4, 4.1), dpi=180)
    ax.bar(x, c1, width=0.52, label="Clinical (S1)", color="#1B4332")
    ax.bar(x, c2, width=0.52, bottom=c1, label="Wastewater (S2)", color="#40916C")
    b3 = [a + b for a, b in zip(c1, c2)]
    ax.bar(x, c3, width=0.52, bottom=b3, label="Serology (S3)", color="#95D5B2")
    ax.scatter(x, rig, color="#D62828", marker="D", s=54, zorder=5, label="Rigorous Shortcut")
    ax.axhline(95.0, color="#B91C1C", linestyle="--", linewidth=1.2, label="Outbreak Alert (95.0)")
    ax.axhline(60.0, color="#D97706", linestyle=":", linewidth=1.2, label="Elevated Watch (60.0)")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=9, fontweight="bold")
    ax.set_ylabel("Peak Winter 2027 Rate (cases / 100k)", fontsize=9)
    ax.set_title("Three-Stream Reconstructed Incidence vs Rigorous Shortcut", fontsize=11, fontweight="bold", color="#1B4332")
    ax.set_ylim(0, 125)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(ncol=3, fontsize=7.8, loc="upper right", frameon=True)
    plt.tight_layout()
    buf = io.BytesIO()
    fig_m.savefig(buf, format="png", dpi=180)
    plt.close(fig_m)
    buf.seek(0)
    return buf


def _write_pptx(out_dir, fig):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    C_TEAL = RGBColor(0x1B, 0x43, 0x32)
    C_DARK = RGBColor(0x11, 0x18, 0x27)
    C_MUTED = RGBColor(0x47, 0x55, 0x69)
    C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
    C_ICE = RGBColor(0xED, 0xF6, 0xF2)
    C_RED = RGBColor(0xB9, 0x1C, 0x1C)

    def _header(sl, title, sub):
        band = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.08))
        band.fill.solid()
        band.fill.fore_color.rgb = C_TEAL
        band.line.fill.background()
        tb = sl.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(12.2), Inches(0.85))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = "Calibri"
        p1.font.size = Pt(22)
        p1.font.bold = True
        p1.font.color.rgb = C_WHITE
        p2 = tf.add_paragraph()
        p2.text = sub
        p2.font.name = "Calibri"
        p2.font.size = Pt(11.5)
        p2.font.color.rgb = RGBColor(0xD8, 0xF3, 0xDC)

    def _add_bullets(sl, x, y, w, h, items, size=13):
        tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        for i, txt in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = f"- {txt}"
            p.font.name = "Calibri"
            p.font.size = Pt(size)
            p.font.color.rgb = C_DARK
            p.space_after = Pt(8)

    cmap = {r["catchment_id"]: r for r in fig["catchment_rows"]}
    fal = fig["falsification"]
    rt = fig["routes"]

    # Slide 1: Decision & KPI Strip
    s1 = prs.slides.add_slide(blank)
    _header(
        s1,
        "Winter 2027 Respiratory Surveillance Call: 3 Outbreak Alert Catchments",
        f"Otago & Southland Public Health Directorate | Standard OSPH-SURV-2027 | As-Of {fig['as_of']}",
    )
    cards = [
        ("Regional Mean Incidence", f"{fig['regional_mean_incidence']:.2f} / 100k",
         f"Band: {fig['regional_band'][0]:.2f} to {fig['regional_band'][1]:.2f}"),
        ("Total Weekly Cases", f"{fig['weekly_community_cases']:.1f}",
         f"Band: {fig['cases_band'][0]:.1f} to {fig['cases_band'][1]:.1f}"),
        ("Outbreak Alert Cohort", "3 Catchments",
         f"Mean: {fig['alert_mean_incidence']:.2f} / 100k | {fig['alert_weekly_cases']:.1f} cases/wk"),
        ("3-Stream Components", f"C1 {fig['c1_clinical_incidence']:.2f} | C2 {fig['c2_wastewater_incidence']:.2f}",
         f"C3 Serology: {fig['c3_serology_incidence']:.2f} / 100k"),
    ]
    for i, (k, v, d) in enumerate(cards):
        bx = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55 + i * 3.12), Inches(1.35), Inches(2.92), Inches(1.32))
        bx.fill.solid()
        bx.fill.fore_color.rgb = C_ICE
        bx.line.color.rgb = C_TEAL
        tf = bx.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = k
        p.font.name = "Calibri"
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = C_MUTED
        p.alignment = PP_ALIGN.CENTER
        p2 = tf.add_paragraph()
        p2.text = v
        p2.font.name = "Calibri"
        p2.font.size = Pt(19)
        p2.font.bold = True
        p2.font.color.rgb = C_TEAL
        p2.alignment = PP_ALIGN.CENTER
        p3 = tf.add_paragraph()
        p3.text = d
        p3.font.name = "Calibri"
        p3.font.size = Pt(10)
        p3.font.color.rgb = C_DARK
        p3.alignment = PP_ALIGN.CENTER

    _add_bullets(s1, 0.6, 2.95, 12.1, 4.1, [
        f"Outbreak Alert (>= 95.0 per 100k): CLUT-05 ({cmap['CLUT-05']['total_incidence_2027']:.2f}), FIOR-07 ({cmap['FIOR-07']['total_incidence_2027']:.2f}), and QUEE-03 ({cmap['QUEE-03']['total_incidence_2027']:.2f}). Activate regional surge clinics, antiviral pre-positioning, and daily reporting.",
        f"Elevated Watch (60.0 to < 95.0 per 100k): INVE-02 ({cmap['INVE-02']['total_incidence_2027']:.2f}), DUNE-01 ({cmap['DUNE-01']['total_incidence_2027']:.2f}), and OAMA-04 ({cmap['OAMA-04']['total_incidence_2027']:.2f}). Expand sentinel lab hours.",
        f"Baseline (< 60.0 per 100k): GORE-06 ({cmap['GORE-06']['total_incidence_2027']:.2f}). Maintain routine surveillance monitoring.",
        f"Shortcut analyses miss every Outbreak Alert catchment: direct raw surveillance projects {rt['direct']['regional_mean']:.2f} per 100k ({rt['direct']['weekly_cases']:.1f} cases) and pooled/linear adjustments project {rt['rigorous']['regional_mean']:.2f} per 100k ({rt['rigorous']['weekly_cases']:.1f} cases), failing 2026 validation by {fal['rigorous']['composite']:.2f}x to {fal['direct']['composite']:.2f}x.",
    ], size=14)

    # Slide 2: Catchment Table
    s2 = prs.slides.add_slide(blank)
    _header(s2, "Catchment-Level Peak Winter 2027 Incidence Decomposition", "Three-stream reconstructed incidence (cases per 100k), honest bands, and intervention tiers")
    rows_c = fig["catchment_rows"]
    tbl_shape = s2.shapes.add_table(len(rows_c) + 2, 8, Inches(0.5), Inches(1.35), Inches(12.33), Inches(5.3))
    tbl = tbl_shape.table
    headers = ["Catchment", "Pop (k)", "Clinical", "Wastewater", "Serology", "Total Rate", "Honest Band", "Intervention Tier"]
    for c_i, h in enumerate(headers):
        cell = tbl.cell(0, c_i)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_TEAL
        for p in cell.text_frame.paragraphs:
            p.font.name = "Calibri"
            p.font.size = Pt(11)
            p.font.bold = True
            p.font.color.rgb = C_WHITE
    for r_i, r in enumerate(rows_c, 1):
        vals = [
            r["catchment_id"], f"{r['pop_k']:.1f}", f"{r['clinical_incidence_2027']:.2f}",
            f"{r['wastewater_incidence_2027']:.2f}", f"{r['serology_incidence_2027']:.2f}",
            f"{r['total_incidence_2027']:.2f}", f"{r['band_low']:.2f} to {r['band_high']:.2f}", r["intervention_tier"],
        ]
        for c_i, v in enumerate(vals):
            cell = tbl.cell(r_i, c_i)
            cell.text = v
            for p in cell.text_frame.paragraphs:
                p.font.name = "Calibri"
                p.font.size = Pt(11)
                p.font.bold = (c_i in (0, 5, 7))
                p.font.color.rgb = C_RED if (c_i == 7 and v == "Outbreak Alert") else C_DARK
    tot_vals = [
        "REGIONAL", f"{fig['pack_stats']['total_pop_k']:.1f}", f"{fig['c1_clinical_incidence']:.2f}",
        f"{fig['c2_wastewater_incidence']:.2f}", f"{fig['c3_serology_incidence']:.2f}",
        f"{fig['regional_mean_incidence']:.2f}", f"{fig['regional_band'][0]:.2f} to {fig['regional_band'][1]:.2f}",
        f"{fig['weekly_community_cases']:.1f} cases/wk",
    ]
    for c_i, v in enumerate(tot_vals):
        cell = tbl.cell(len(rows_c) + 1, c_i)
        cell.text = v
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_ICE
        for p in cell.text_frame.paragraphs:
            p.font.name = "Calibri"
            p.font.size = Pt(11)
            p.font.bold = True
            p.font.color.rgb = C_TEAL

    # Slide 3: Visual Chart Comparison
    s3 = prs.slides.add_slide(blank)
    _header(s3, "Why Three Independent Surveillance Reconstructions Drive the Alert Call", "Each Outbreak Alert catchment is revealed by its own observation-process reconstruction")
    s3.shapes.add_picture(_chart_png(fig), Inches(0.55), Inches(1.35), width=Inches(8.3))
    _add_bullets(s3, 9.05, 1.45, 3.85, 5.4, [
        f"S1 Clinical (C1 = {fig['c1_clinical_incidence']:.2f}): Tripartite Hui-Walter EM recovers LAB_FAST_AG Se={fig['s1_params']['se'][0]:.2f} vs LAB_SENTINEL Se={fig['s1_params']['se'][2]:.2f}, lifting QUEE-03 from {rt['S1_lost']['members']['QUEE-03']:.2f} to {cmap['QUEE-03']['total_incidence_2027']:.2f}.",
        f"S2 Wastewater (C2 = {fig['c2_wastewater_incidence']:.2f}): Nonlinear dilution (gamma={fig['s2_params']['gamma_dil']:.2f}) and 11-day shedding deconvolution lift alpine FIOR-07 from {rt['S2_lost']['members']['FIOR-07']:.2f} to {cmap['FIOR-07']['total_incidence_2027']:.2f}.",
        f"S3 Serology (C3 = {fig['c3_serology_incidence']:.2f}): Per-lab affine transfer-aliquot calibration corrects LAB_ALPINE slope ({fig['s3_params']['b_hat'][2]:.2f}), lifting CLUT-05 from {rt['S3_lost']['members']['CLUT-05']:.2f} to {cmap['CLUT-05']['total_incidence_2027']:.2f}.",
    ], size=12)

    # Slide 4: 2026 Native-Unit Falsification Checks
    s4 = prs.slides.add_slide(blank)
    _header(s4, "2026 Native-Unit Surveillance Validation (F1-F3)", "Validated models outperform every shortcut route by 6.2x to 16.1x on observed 2026 diagnostics")
    t4_s = s4.shapes.add_table(6, 5, Inches(0.6), Inches(1.45), Inches(12.1), Inches(3.3))
    t4 = t4_s.table
    for c_i, h in enumerate(["Route", "F1 Tripartite RMSE (pp)", "F2 Wet-Day WW RMSE (%)", "F3 Aliquot RMSE (IUx100)", "Composite Index"], 1):
        cell = t4.cell(0, c_i - 1)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_TEAL
        for p in cell.text_frame.paragraphs:
            p.font.name = "Calibri"
            p.font.size = Pt(11)
            p.font.bold = True
            p.font.color.rgb = C_WHITE
    for r_i, (rk, lbl) in enumerate([
        ("golden", "Validated Three-Stream Model"),
        ("rigorous", "Rigorous Standard (Pooled RG / Linear Flow / Additive Offset)"),
        ("cutoff", "Cutoff (Nominal Se / Dry-Day WW / Pooled Slope)"),
        ("direct", "Direct Face-Value (Raw Unadjusted Surveillance)"),
        ("over_all", "Uniform Worst-Case Over-Correction"),
    ], 1):
        fr = fal[rk]
        for c_i, val in enumerate([lbl, f"{fr['f1_pp']:.3f}", f"{fr['f2_pct']:.3f}", f"{fr['f3_iu100']:.3f}", f"{fr['composite']:.2f}x"]):
            cell = t4.cell(r_i, c_i)
            cell.text = val
            if r_i == 1:
                cell.fill.solid()
                cell.fill.fore_color.rgb = C_ICE
            for p in cell.text_frame.paragraphs:
                p.font.name = "Calibri"
                p.font.size = Pt(11)
                p.font.bold = (r_i == 1)
    _add_bullets(s4, 0.65, 5.0, 12.0, 2.0, [
        f"All {fig['writeup_metrics']['variant_count']} blind cross-specification estimation variants (Dirichlet MAP EM, Rogan-Gladen, first-diff dilution, Gamma kernel, Deming & inverse OLS serology) file the identical 7-catchment tier classification.",
        f"All {fig['writeup_metrics']['perturbation_count']} independent +/-15% parameter perturbations preserve every tier assignment (nearest boundary margin: {fig['writeup_metrics']['min_boundary_margin']:.2f} cases per 100k).",
    ], size=13)

    # Slide 5: Preparedness Action Plan
    s5 = prs.slides.add_slide(blank)
    _header(s5, "Winter 2027 Operational Preparedness Roadmap", "Resource deployment prioritized by validated OSPH-SURV-2027 intervention tiers")
    _add_bullets(s5, 0.65, 1.45, 12.0, 5.4, [
        f"Tier 1 Outbreak Alert Deployment (CLUT-05, FIOR-07, QUEE-03 | Alert Mean {fig['alert_mean_incidence']:.2f} per 100k): Pre-position winter antiviral stockpiles and mobile respiratory clinic teams prior to 1 May 2027; upgrade rapid-antigen clinics in QUEE-03 with multiplex reflex testing.",
        "Wastewater Early-Warning Upgrade (FIOR-07 & High-Rainfall Plants): Pair daily flow-ratio storm-infiltration gauges with twice-weekly deconvolved load reporting and standardize copies/mL feeds at WWTP-OAMARU and WWTP-MATAURA.",
        "Serology EQA Standardization (LAB_ALPINE & LAB_SOUTH): Run quarterly multi-point affine transfer-aliquot calibration panels across [0.15, 1.85] IU/mL before issuing winter community seropositivity bulletins.",
        f"Tier 2 Elevated Watch & Tier 3 Baseline Monitoring (INVE-02, DUNE-01, OAMA-04; GORE-06): Maintain expanded sentinel clinic hours across Watch districts and routine weekly surveillance in Baseline GORE-06 ({cmap['GORE-06']['total_incidence_2027']:.2f} per 100k).",
    ], size=14)

    prs.save(os.path.join(out_dir, FILES["pptx"]))


def build(out_dir, fig):
    os.makedirs(out_dir, exist_ok=True)
    _write_xlsx(out_dir, fig)
    _write_pptx(out_dir, fig)
