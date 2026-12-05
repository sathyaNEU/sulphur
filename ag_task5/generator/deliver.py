"""Build golden deliverables for ag_task5 strictly from figures.json:
1. tasman_control_fatigue_summary_2027.csv (2027 desk summary table)
2. tasman_control_fatigue_reconciliation_2027.xlsx (7-tab live-formula workbook with native column chart)
"""
import csv
import os

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

FILES = {
    "csv": "tasman_control_fatigue_summary_2027.csv",
    "wb": "tasman_control_fatigue_reconciliation_2027.xlsx",
}

NAVY = "1E3A5F"
ICE = "EDF2F7"
ROSE_BG = "FCE8E6"
AMBER_BG = "FEF7E0"
GREEN_BG = "E6F4EA"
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
    with open(os.path.join(out_dir, FILES["csv"]), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "desk_id", "corridor_name", "steady_single_desk_rate", "night_amalgamation_rate",
            "handover_rotation_rate", "total_overrun_rate_2027", "band_low", "band_high",
            "annual_overruns_2027", "intervention_tier",
        ])
        for r in fig["desk_rows"]:
            w.writerow([
                r["desk_id"],
                r["corridor_name"],
                f"{r['steady_single_desk_rate']:.2f}",
                f"{r['night_amalgamation_rate']:.2f}",
                f"{r['handover_rotation_rate']:.2f}",
                f"{r['total_overrun_rate_2027']:.2f}",
                f"{r['band_low']:.2f}",
                f"{r['band_high']:.2f}",
                f"{r['annual_overruns_2027']:.1f}",
                r["intervention_tier"],
            ])


def _write_workbook(out_dir, fig):
    wb = openpyxl.Workbook()
    title_font = Font(name="Calibri", size=14, bold=True, color=NAVY)
    sub_font = Font(name="Calibri", size=10, italic=True, color="475569")
    sec_font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    bold_font = Font(name="Calibri", size=10, bold=True, color="111827")
    tot_fill = PatternFill("solid", fgColor=ICE)

    # Map desk row index in Desk_Attribution_2027 (rows 5..11) for live cross-sheet component KPI links
    row_by_desk = {r["desk_id"]: 5 + i for i, r in enumerate(fig["desk_rows"])}

    # Tab 1: Executive_Summary
    ws = wb.active
    ws.title = "Executive_Summary"
    ws["A1"] = "Tasman Rail Operations Control - 2027 Signalling Alarm Overrun & Fatigue Reconciliation"
    ws["A1"].font = title_font
    ws["A2"] = f"Victorian Rail Safety Notice VRSN-14 | Circular OC-2027-04 | As-Of {fig['as_of']} | Split >= 18.0 | Stagger 11.0 to < 18.0 | Routine < 11.0"
    ws["A2"].font = sub_font

    ws["A4"] = "2027 Control-Room Safety & Attribution KPI"
    ws["B4"] = "2027 Value"
    ws["C4"] = "Band Low"
    ws["D4"] = "Band High"
    ws["E4"] = "Units & Physical Formula Definition"
    kpis = [
        ("Full-Network Hours-Weighted Overrun Rate", "=Desk_Attribution_2027!G12",
         fig["net_rate_band"][0], fig["net_rate_band"][1], "Overruns / 1,000 active hrs (Total Overruns / Total Active Hrs)", "0.00"),
        ("Total Network 2027 Annual Human Overruns", "=Desk_Attribution_2027!J12",
         fig["tot_ov_band"][0], fig["tot_ov_band"][1], "Annual > 15.0 s human signalling overruns across 7 desks", "#,##0.0"),
        ("Console Split Group Mean Overrun Rate", '=AVERAGEIF(Desk_Attribution_2027!K5:K11,"Console Split & Roster Redesign",Desk_Attribution_2027!G5:G11)',
         fig["split_mean_band"][0], fig["split_mean_band"][1], "Unweighted mean rate across Split desks (BEND-LIN, BALL-COR, GIPP-REG)", "0.00"),
        ("Console Split Group Annual Overruns", '=SUMIF(Desk_Attribution_2027!K5:K11,"Console Split & Roster Redesign",Desk_Attribution_2027!J5:J11)',
         fig["split_ov_band"][0], fig["split_ov_band"][1], "Combined annual overruns on Console Split desks", "#,##0.0"),
        ("Component 1: Bendigo Steady Single-Desk Rate (C1)", f"=Desk_Attribution_2027!D{row_by_desk['BEND-LIN']}",
         fig["c1_band"][0], fig["c1_band"][1], "Overruns / 1,000 active hrs (S1 queue-deconvolved & 12.0 s tail MLE)", "0.00"),
        ("Component 2: Ballarat Night-Amalgamation Rate (C2)", f"=Desk_Attribution_2027!E{row_by_desk['BALL-COR']}",
         fig["c2_band"][0], fig["c2_band"][1], "Overruns / 1,000 active hrs (S2 varying-pairing joint load inversion)", "0.00"),
        ("Component 3: Gippsland Handover-Rotation Rate (C3)", f"=Desk_Attribution_2027!F{row_by_desk['GIPP-REG']}",
         fig["c3_band"][0], fig["c3_band"][1], "Overruns / 1,000 active hrs (S3 backward-rotation x swap hazard)", "0.00"),
    ]
    for idx, (lbl, fml, blo, bhi, note, nfmt) in enumerate(kpis, 5):
        ws.cell(row=idx, column=1, value=lbl).font = bold_font
        cv = ws.cell(row=idx, column=2, value=fml)
        cv.font = bold_font
        cv.number_format = nfmt
        ws.cell(row=idx, column=3, value=blo).number_format = nfmt
        ws.cell(row=idx, column=4, value=bhi).number_format = nfmt
        ws.cell(row=idx, column=5, value=note)
    _style_table(ws, 4, 11, 5, [48, 16, 14, 14, 60])

    ws["A13"] = "2027 Train-Control Desk Overrun Attribution & Intervention Tier Summary"
    ws["A13"].font = sec_font
    hdr_t = ["Desk ID", "Corridor Control Desk", "Active Hrs (k)", "2027 Rate (/1k hrs)", "Band Low", "Band High",
             "Annual Overruns", "Intervention Tier"]
    for c_i, h in enumerate(hdr_t, 1):
        ws.cell(row=14, column=c_i, value=h)
    for i, r in enumerate(fig["desk_rows"]):
        rr = 15 + i
        src_r = 5 + i
        ws.cell(row=rr, column=1, value=f"=Desk_Attribution_2027!A{src_r}")
        ws.cell(row=rr, column=2, value=f"=Desk_Attribution_2027!B{src_r}")
        ws.cell(row=rr, column=3, value=f"=Desk_Attribution_2027!C{src_r}").number_format = "0.00"
        ws.cell(row=rr, column=4, value=f"=Desk_Attribution_2027!G{src_r}").number_format = "0.00"
        ws.cell(row=rr, column=5, value=f"=Desk_Attribution_2027!H{src_r}").number_format = "0.00"
        ws.cell(row=rr, column=6, value=f"=Desk_Attribution_2027!I{src_r}").number_format = "0.00"
        ws.cell(row=rr, column=7, value=f"=Desk_Attribution_2027!J{src_r}").number_format = "#,##0.0"
        tcell = ws.cell(row=rr, column=8, value=f"=Desk_Attribution_2027!K{src_r}")
        fill_c = ROSE_BG if r["intervention_tier"].startswith("Console Split") else (
            AMBER_BG if r["intervention_tier"].startswith("Targeted Roster") else GREEN_BG
        )
        tcell.fill = PatternFill("solid", fgColor=fill_c)
        tcell.font = bold_font
    # Total row 22
    ws.cell(row=22, column=1, value="NETWORK").font = bold_font
    ws.cell(row=22, column=2, value="All 7 Victorian Control Desks (Hours-Weighted Rate)").font = bold_font
    ws.cell(row=22, column=3, value="=SUM(C15:C21)").number_format = "0.00"
    ws.cell(row=22, column=4, value="=G22/C22").number_format = "0.00"
    ws.cell(row=22, column=5, value=fig["net_rate_band"][0]).number_format = "0.00"
    ws.cell(row=22, column=6, value=fig["net_rate_band"][1]).number_format = "0.00"
    ws.cell(row=22, column=7, value="=SUM(G15:G21)").number_format = "#,##0.0"
    ws.cell(row=22, column=8, value="3 Split / 3 Stagger / 1 Routine")
    for c_i in range(1, 9):
        ws.cell(row=22, column=c_i).fill = tot_fill
        ws.cell(row=22, column=c_i).font = bold_font
    _style_table(ws, 14, 22, 8, [12, 42, 14, 18, 12, 12, 16, 30])

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "2027 True Human Alarm Overrun Rate by Control Desk (/1,000 Active Hrs)"
    chart.y_axis.title = "Overruns per 1,000 Active Hours"
    chart.x_axis.title = "Control Desk"
    chart.add_data(Reference(ws, min_col=4, max_col=4, min_row=14, max_row=21), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=15, max_row=21))
    chart.legend = None
    chart.width = 18.5
    chart.height = 10.0
    ws.add_chart(chart, "A24")
    ws.freeze_panes = "A5"

    # Tab 2: Desk_Attribution_2027 (full live physical identity C1+C2+C3, annual overruns, tier classification)
    ws2 = wb.create_sheet("Desk_Attribution_2027")
    ws2["A1"] = "2027 Control-Desk Exhaustive Three-Window Overrun Reconciliation"
    ws2["A1"].font = title_font
    ws2["A2"] = "Physical Conservation Identity: Total Rate = Steady Single-Desk (C1) + Night Amalgamation (C2) + Handover Rotation (C3)"
    ws2["A2"].font = sub_font
    h2 = [
        "Desk ID", "Corridor Control Desk", "Active Hours (k)", "Steady Single-Desk (C1)",
        "Night Amalgamation (C2)", "Handover Rotation (C3)", "Total Rate (/1k hrs)",
        "Band Low", "Band High", "Annual Overruns 2027", "Intervention Tier",
    ]
    for c_i, h in enumerate(h2, 1):
        ws2.cell(row=4, column=c_i, value=h)
    for idx, r in enumerate(fig["desk_rows"], 5):
        ws2.cell(row=idx, column=1, value=r["desk_id"])
        ws2.cell(row=idx, column=2, value=r["corridor_name"])
        ws2.cell(row=idx, column=3, value=r["active_dispatch_hours_k"]).number_format = "0.00"
        ws2.cell(row=idx, column=4, value=r["steady_single_desk_rate"]).number_format = "0.00"
        ws2.cell(row=idx, column=5, value=r["night_amalgamation_rate"]).number_format = "0.00"
        ws2.cell(row=idx, column=6, value=r["handover_rotation_rate"]).number_format = "0.00"
        ws2.cell(row=idx, column=7, value=f"=D{idx}+E{idx}+F{idx}").number_format = "0.00"
        ws2.cell(row=idx, column=8, value=r["band_low"]).number_format = "0.00"
        ws2.cell(row=idx, column=9, value=r["band_high"]).number_format = "0.00"
        ws2.cell(row=idx, column=10, value=f"=G{idx}*C{idx}").number_format = "#,##0.0"
        ws2.cell(row=idx, column=11, value=f'=IF(G{idx}>=18,"Console Split & Roster Redesign",IF(G{idx}>=11,"Targeted Roster Stagger","Routine Monitoring"))')
    ws2.cell(row=12, column=1, value="NETWORK")
    ws2.cell(row=12, column=2, value="Tasman Rail Victorian Control Network (7 Desks)")
    ws2.cell(row=12, column=3, value="=SUM(C5:C11)").number_format = "0.00"
    ws2.cell(row=12, column=4, value="=SUMPRODUCT(C5:C11,D5:D11)/C12").number_format = "0.00"
    ws2.cell(row=12, column=5, value="=SUMPRODUCT(C5:C11,E5:E11)/C12").number_format = "0.00"
    ws2.cell(row=12, column=6, value="=SUMPRODUCT(C5:C11,F5:F11)/C12").number_format = "0.00"
    ws2.cell(row=12, column=7, value="=J12/C12").number_format = "0.00"
    ws2.cell(row=12, column=8, value=fig["net_rate_band"][0]).number_format = "0.00"
    ws2.cell(row=12, column=9, value=fig["net_rate_band"][1]).number_format = "0.00"
    ws2.cell(row=12, column=10, value="=SUM(J5:J11)").number_format = "#,##0.0"
    ws2.cell(row=12, column=11, value="3 Split / 3 Stagger / 1 Routine")
    for c_i in range(1, 12):
        ws2.cell(row=12, column=c_i).fill = tot_fill
        ws2.cell(row=12, column=c_i).font = bold_font
    _style_table(ws2, 4, 12, 11, [12, 42, 15, 19, 19, 19, 17, 11, 11, 18, 30])
    ws2.freeze_panes = "C5"

    # Tab 3: S1_SCADA_Deconvolution
    ws3 = wb.create_sheet("S1_SCADA_Deconvolution")
    ws3["A1"] = "S1: SCADA Gateway M/M/1 Queue Parameters & Right-Censored Human Response Tail"
    ws3["A1"].font = title_font
    for c_i, h in enumerate(["Gateway ID", "Base Latency a (s)", "Queue Slope b (s)", "Saturation Factor c"], 1):
        ws3.cell(row=3, column=c_i, value=h)
    gw_names = {0: "GW-METRO-1", 1: "GW-REG-WEST", 2: "GW-REG-EAST"}
    s1p = fig["s1_params"]
    for idx, g in enumerate([0, 1, 2], 4):
        p = s1p["gw"][str(g)] if str(g) in s1p["gw"] else s1p["gw"][g]
        ws3.cell(row=idx, column=1, value=gw_names[g])
        ws3.cell(row=idx, column=2, value=p[0]).number_format = "0.0000"
        ws3.cell(row=idx, column=3, value=p[1]).number_format = "0.0000"
        ws3.cell(row=idx, column=4, value=p[2]).number_format = "0.0000"
    _style_table(ws3, 3, 6, 4, [18, 20, 20, 20])

    for c_i, h in enumerate(["Desk ID", "Log-Normal Mu", "Log-Normal Sigma", "P(Human > 15.0 s)", "Steady Rate C1 (/1k hrs)"], 1):
        ws3.cell(row=9, column=c_i, value=h)
    for idx, r in enumerate(fig["desk_rows"], 10):
        d = r["desk_id"]
        dp = s1p["desks"][d]
        ws3.cell(row=idx, column=1, value=d)
        ws3.cell(row=idx, column=2, value=dp.get("mu", 0.0)).number_format = "0.0000"
        ws3.cell(row=idx, column=3, value=dp.get("sig", 0.0)).number_format = "0.0000"
        ws3.cell(row=idx, column=4, value=dp["p15"]).number_format = "0.00%"
        ws3.cell(row=idx, column=5, value=r["steady_single_desk_rate"]).number_format = "0.00"
    _style_table(ws3, 9, 16, 5, [14, 16, 18, 20, 22])

    # Tab 4: S2_Night_Amalgamation
    ws4 = wb.create_sheet("S2_Night_Amalgamation")
    ws4["A1"] = "S2: Varying-Pairing Night Amalgamation Joint Cognitive-Load Inversion"
    ws4["A1"].font = title_font
    s2p = fig["s2_params"]
    ws4["A3"] = "Estimated Super-Additive Joint Load Parameter (kappa)"
    ws4["B3"] = s2p["kappa_hat"]
    ws4["B3"].number_format = "0.00000"
    ws4["A3"].font = bold_font
    ws4["B3"].font = bold_font
    for c_i, h in enumerate(["Desk ID", "Marginal Night Intensity (lambda)", "2027 Night Amalgamation Rate C2 (/1k hrs)"], 1):
        ws4.cell(row=5, column=c_i, value=h)
    lam_by_desk = dict(zip(fig["desks"], s2p["lam_hat"]))
    for idx, r in enumerate(fig["desk_rows"], 6):
        d = r["desk_id"]
        ws4.cell(row=idx, column=1, value=d)
        ws4.cell(row=idx, column=2, value=lam_by_desk[d]).number_format = "0.0000"
        ws4.cell(row=idx, column=3, value=r["night_amalgamation_rate"]).number_format = "0.00"
    _style_table(ws4, 5, 12, 3, [16, 32, 36])

    # Tab 5: S3_Handover_Rotation
    ws5 = wb.create_sheet("S3_Handover_Rotation")
    ws5["A1"] = "S3: Desk-Specific Asymmetric Backward Circadian Rotation & Swap Handover Logit"
    ws5["A1"].font = title_font
    h5 = ["Desk ID", "Intercept", "Backward Rotation", "Cross-Desk Swap", "Backward x Swap", "Shift Len (>8h)", "2027 Handover Rate C3"]
    for c_i, h in enumerate(h5, 1):
        ws5.cell(row=3, column=c_i, value=h)
    s3p = fig["s3_params"]
    for idx, r in enumerate(fig["desk_rows"], 4):
        d = r["desk_id"]
        b = s3p[d]
        ws5.cell(row=idx, column=1, value=d)
        for j in range(5):
            ws5.cell(row=idx, column=2 + j, value=b[j]).number_format = "0.0000"
        ws5.cell(row=idx, column=7, value=r["handover_rotation_rate"]).number_format = "0.00"
    _style_table(ws5, 3, 10, 7, [14, 14, 18, 18, 18, 16, 22])

    # Tab 6: Validation_Falsification
    ws6 = wb.create_sheet("Validation_Falsification")
    ws6["A1"] = "Native-Unit 2026 Falsification Diagnostics (F1-F3) & Rival Attribution Comparison"
    ws6["A1"].font = title_font
    h6 = ["Attribution Route", "F1 ATP Latency RMSE (s)", "F2 Night Pool RMSE (ov/blk)", "F3 4-Cell Handover RMSE (pp)",
          "Composite Index (x)", "Network Rate (/1k hrs)", "Total Annual Overruns"]
    for c_i, h in enumerate(h6, 1):
        ws6.cell(row=3, column=c_i, value=h)
    for idx, (rk, lbl) in enumerate([
        ("golden", "Validated Six-Table Human-Factors Model (Golden)"),
        ("rigorous", "Rigorous Standard (Flat Ping + Equal Split + Shift-Length OLS)"),
        ("direct", "Direct Face-Value (Raw SCADA + Home Desk + 2026 Static Mean)"),
        ("cutoff", "Cutoff Route (Unadjusted Thresholds)"),
        ("over_all", "Uniform Worst-Case Over-Correction"),
    ], 4):
        fr = fig["falsification"][rk]
        rr = fig["routes"][rk]
        ws6.cell(row=idx, column=1, value=lbl)
        ws6.cell(row=idx, column=2, value=fr["f1_s"]).number_format = "0.000"
        ws6.cell(row=idx, column=3, value=fr["f2_pool"]).number_format = "0.000"
        ws6.cell(row=idx, column=4, value=fr["f3_pp"]).number_format = "0.000"
        ws6.cell(row=idx, column=5, value=fr["composite"]).number_format = "0.00"
        ws6.cell(row=idx, column=6, value=rr["network_rate"]).number_format = "0.00"
        ws6.cell(row=idx, column=7, value=rr["total_overruns"]).number_format = "#,##0.0"
    _style_table(ws6, 3, 8, 7, [54, 22, 24, 24, 18, 20, 20])

    # Tab 7: Sensitivity_Variants
    ws7 = wb.create_sheet("Sensitivity_Variants")
    ws7["A1"] = "22 Blind Cross-Specification Estimation Variants & Tier Call Stability"
    ws7["A1"].font = title_font
    h7 = ["Variant Name", "C1 Bendigo", "C2 Ballarat", "C3 Gippsland", "Split Mean", "Total Overruns",
          "BEND-LIN", "BALL-COR", "GIPP-REG", "Tier Call Matches Golden?"]
    for c_i, h in enumerate(h7, 1):
        ws7.cell(row=3, column=c_i, value=h)
    for idx, v in enumerate(fig["variants"], 4):
        ws7.cell(row=idx, column=1, value=v["name"])
        ws7.cell(row=idx, column=2, value=v["c1"]).number_format = "0.00"
        ws7.cell(row=idx, column=3, value=v["c2"]).number_format = "0.00"
        ws7.cell(row=idx, column=4, value=v["c3"]).number_format = "0.00"
        ws7.cell(row=idx, column=5, value=v["split_mean"]).number_format = "0.00"
        ws7.cell(row=idx, column=6, value=v["total_overruns"]).number_format = "#,##0.0"
        ws7.cell(row=idx, column=7, value=v["members"]["BEND-LIN"]).number_format = "0.00"
        ws7.cell(row=idx, column=8, value=v["members"]["BALL-COR"]).number_format = "0.00"
        ws7.cell(row=idx, column=9, value=v["members"]["GIPP-REG"]).number_format = "0.00"
        ws7.cell(row=idx, column=10, value="YES" if v["answer"] == fig["tier_call"] else "NO")
    _style_table(ws7, 3, 3 + len(fig["variants"]), 10, [18, 12, 12, 13, 12, 15, 12, 12, 12, 24])

    wb.save(os.path.join(out_dir, FILES["wb"]))


def build(out_dir, fig):
    os.makedirs(out_dir, exist_ok=True)
    _write_csv(out_dir, fig)
    _write_workbook(out_dir, fig)
