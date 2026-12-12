#!/usr/bin/env python3
"""goldens.py: Builds the two golden deliverables directly from generator/figures.json
and task38/target/ inputs:
  1. task38/golden/limmat_suite_ranking_2028.csv
  2. task38/golden/limmat_suite_backup_2028.xlsx  (7 authentic domain-native tabs, cross-tab live
     Excel formulas, 2 embedded native BarCharts, normalized via postprocess.normalize_ooxml)
and cuts task38/golden.zip with distinct per-file save timestamps.

    python3 task38/generator/goldens.py
"""
import csv
import json
import os
import shutil
import sys

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(TASK),
    ".claude",
    "skills",
    "reduce-house-fixes",
    "scripts",
    "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import core as C  # noqa: E402
import postprocess  # noqa: E402
import world as WD  # noqa: E402

GOLD_DIR = os.path.join(TASK, "golden")

NAVY = "1B365D"
SLATE = "3B6998"
TEAL = "2A8C82"
AMBER = "C87D28"
LIGHT_BG = "EEF3F8"
WIN_BG = "E3F2E8"
MUTED_BG = "F8FAFC"
BORDER_CLR = "CBD5E1"

F_TITLE = Font(name="Calibri", bold=True, size=13, color=NAVY)
F_SUB = Font(name="Calibri", italic=True, size=9.5, color="4B5563")
F_SEC = Font(name="Calibri", bold=True, size=11, color=NAVY)
F_HDR = Font(name="Calibri", bold=True, size=9.5, color="FFFFFF")
F_BODY = Font(name="Calibri", size=9.5, color="1F2937")
F_BOLD = Font(name="Calibri", bold=True, size=9.5, color="111827")
F_NOTE = Font(name="Calibri", italic=True, size=8.5, color="4B5563")

FILL_HDR = PatternFill("solid", fgColor=NAVY)
FILL_WIN = PatternFill("solid", fgColor=WIN_BG)
FILL_TOT = PatternFill("solid", fgColor=LIGHT_BG)
FILL_ZEBRA = PatternFill("solid", fgColor=MUTED_BG)

THIN = Side(style="thin", color=BORDER_CLR)
MED_NAVY = Side(style="medium", color=NAVY)
DOUBLE_NAVY = Side(style="double", color=NAVY)
B_ROW = Border(bottom=THIN)
B_TOT = Border(top=MED_NAVY, bottom=DOUBLE_NAVY)


def _apply_header(ws, row_idx, headers, align_left_cols=2):
    ws.row_dimensions[row_idx].height = 28
    for j, text in enumerate(headers, 1):
        c = ws.cell(row=row_idx, column=j, value=text)
        c.font = F_HDR
        c.fill = FILL_HDR
        c.alignment = Alignment(
            horizontal="left" if j <= align_left_cols else "right",
            vertical="center",
            wrap_text=True,
        )


def _write_row(ws, row_idx, vals, fmts, bold=False, fill=None, border=B_ROW, left_cols=2):
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=row_idx, column=j, value=v)
        c.font = F_BOLD if bold else F_BODY
        if fill is not None:
            c.fill = fill
        if border is not None:
            c.border = border
        fmt = fmts[j - 1] if (fmts and j - 1 < len(fmts)) else None
        if fmt:
            c.number_format = fmt
            c.alignment = Alignment(horizontal="right", vertical="center")
        else:
            c.alignment = Alignment(
                horizontal="left" if j <= left_cols else "right",
                vertical="center",
                wrap_text=True,
            )


def _set_widths(ws, widths):
    for j, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(j)].width = w


def write_csv(figs):
    ranked = figs["ranked_order"]
    leader = figs["call"]
    leader_tot = figs["suites"][leader]["total_chf_m"]
    path = os.path.join(GOLD_DIR, WD.GOLDEN_CSV)
    header = [
        "rank",
        "suite_id",
        "recommendation",
        "stream1_cnp_chf_m",
        "stream1_band_low_chf_m",
        "stream1_band_high_chf_m",
        "stream2_wire_recall_chf_m",
        "stream2_band_low_chf_m",
        "stream2_band_high_chf_m",
        "stream3_bustout_chf_m",
        "stream3_band_low_chf_m",
        "stream3_band_high_chf_m",
        "total_prevented_chf_m",
        "total_band_low_chf_m",
        "total_band_high_chf_m",
        "margin_vs_leader_chf_m",
    ]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        for m in ranked:
            s = figs["suites"][m]
            w.writerow([
                s["rank"],
                m,
                "Adopt" if m == leader else "Do not adopt",
                f"{s['stream1_cnp_chf_m']:.2f}",
                f"{s['stream1_band'][0]:.2f}",
                f"{s['stream1_band'][1]:.2f}",
                f"{s['stream2_wire_chf_m']:.2f}",
                f"{s['stream2_band'][0]:.2f}",
                f"{s['stream2_band'][1]:.2f}",
                f"{s['stream3_bustout_chf_m']:.2f}",
                f"{s['stream3_band'][0]:.2f}",
                f"{s['stream3_band'][1]:.2f}",
                f"{s['total_chf_m']:.2f}",
                f"{s['total_band'][0]:.2f}",
                f"{s['total_band'][1]:.2f}",
                f"{s['total_chf_m'] - leader_tot:.2f}",
            ])
    return path


def write_xlsx(figs, target_dir):
    with open(os.path.join(target_dir, WD.FILES["suites"]), encoding="utf-8") as fh:
        suites_doc = json.load(fh)
    suite_map = {s["suite_id"]: s for s in suites_doc["suites"]}

    # Read 2028 outlook directly from target workbook so tab 4 uses exact filed outlook inputs
    from openpyxl import load_workbook
    owb = load_workbook(os.path.join(target_dir, WD.FILES["outlook"]), data_only=False)
    ws_bo_in = owb["BustOut_Outlook_2028"]
    bo_outlook = []
    for r_i in range(5, 9):
        bo_outlook.append({
            "segment": str(ws_bo_in.cell(r_i, 1).value),
            "display": str(ws_bo_in.cell(r_i, 2).value),
            "stock_2028": float(ws_bo_in.cell(r_i, 3).value),
            "open_2028": float(ws_bo_in.cell(r_i, 4).value),
            "close_2028": float(ws_bo_in.cell(r_i, 5).value),
        })

    wb = Workbook()
    suites = C.SUITES
    ranked = figs["ranked_order"]
    leader = figs["call"]
    runner_up = figs["runner_up"]
    rejects = [m for m in suites if m != leader]

    # =========================================================================
    # TAB 1: Suite Recommendation (opens directly on the call and ranked suites)
    # =========================================================================
    ws1 = wb.active
    ws1.title = "Suite Recommendation"
    ws1["A1"] = (
        f"Adopt {leader} for Limmat Merchant Clearing AG in 2028; reject "
        + ", ".join(rejects[:-1]) + f", and {rejects[-1]}."
    )
    ws1["A1"].font = F_TITLE
    ws1["A2"] = (
        f"Mandate {WD.MANDATE_ID} (as-of {WD.AS_OF}; all ten suites within CHF 8.5 M operating envelope): "
        "Total 2028 prevented illicit losses = Stream 1 CNP Card-Testing + Stream 2 Instant-Wire Recall + "
        "Stream 3 Merchant Bust-Out (CHF millions)."
    )
    ws1["A2"].font = F_SUB

    _apply_header(
        ws1,
        4,
        [
            "Rank",
            "Suite",
            "Decision",
            "CNP Card-Testing (CHF M)",
            "Instant-Wire Recall (CHF M)",
            "Merchant Bust-Out (CHF M)",
            "Total Prevented (CHF M)",
            "Margin vs Leader (CHF M)",
            "Total Band Low (CHF M)",
            "Total Band High (CHF M)",
        ],
        align_left_cols=3,
    )

    for idx, m in enumerate(ranked):
        r = 5 + idx
        s = figs["suites"][m]
        is_win = (m == leader)
        vals = [
            f"=RANK(G{r},$G$5:$G$14)",
            m,
            f'=IF(A{r}=1,"Adopt","Reject")',
            f"=INDEX('CNP Card-Testing'!$C$21:$C$30,MATCH(B{r},'CNP Card-Testing'!$A$21:$A$30,0))",
            f"=INDEX('Instant-Wire Recall'!$D$13:$D$22,MATCH(B{r},'Instant-Wire Recall'!$A$13:$A$22,0))",
            f"=INDEX('Merchant Bust-Out'!$F$14:$F$23,MATCH(B{r},'Merchant Bust-Out'!$A$14:$A$23,0))",
            f"=SUM(D{r}:F{r})",
            f"=G{r}-$G$5",
            s["total_band"][0],
            s["total_band"][1],
        ]
        _write_row(
            ws1,
            r,
            vals,
            ["0", None, None, "0.00", "0.00", "0.00", "0.00", "+0.00;-0.00;0.00", "0.00", "0.00"],
            bold=is_win,
            fill=FILL_WIN if is_win else (FILL_ZEBRA if idx % 2 == 1 else None),
            left_cols=3,
        )

    # Decision highlights table below main ranking
    ws1["A16"] = "Key Decision Margins and Robustness Checks"
    ws1["A16"].font = F_SEC
    _apply_header(ws1, 17, ["Metric", "Value", "Unit / Basis"], align_left_cols=1)
    summary_rows = [
        ("Recommended Suite Total Prevented (Suite F)", "=G5", "CHF M (2028 annual)"),
        (f"Runner-Up Total Prevented ({runner_up})", "=G6", "CHF M (2028 annual)"),
        (f"Advantage over Runner-Up ({leader} minus {runner_up})", "=G5-G6", "CHF M"),
        ("Maximum 64-Variant Family Spread (All Suites)", "='Model Sensitivity'!B5", "CHF M"),
        ("Margin-to-Spread Clearance Ratio", "=B20/B21", "x (64-variant battery)"),
        ("Cartesian 64-Variant Suites Holding Suite F", "='Model Sensitivity'!B3", "of 64 combinations"),
    ]
    for i, (lbl, val, unit) in enumerate(summary_rows, 18):
        fmt = "0" if i == 23 else ("0.00" if i != 21 else "0.000")
        _write_row(ws1, i, [lbl, val, unit], [None, fmt, None], bold=(i in (18, 20)), left_cols=1)

    _set_widths(ws1, [8, 12, 11, 15, 15, 15, 15, 15, 14, 14])
    ws1.freeze_panes = "D5"

    # Native openpyxl Stacked BarChart comparing the 10 suites across the 3 channels
    ch1 = BarChart()
    ch1.type = "bar"
    ch1.grouping = "stacked"
    ch1.overlap = 100
    ch1.title = "Projected 2028 Prevented Illicit Losses by Suite (CHF M)"
    ch1.y_axis.title = "Candidate Suite"
    ch1.x_axis.title = "Projected 2028 Prevented Losses (CHF M)"
    ch1.style = 2
    ch1.width = 18.5
    ch1.height = 11.5
    data_ref1 = Reference(ws1, min_col=4, max_col=6, min_row=4, max_row=14)
    cats_ref1 = Reference(ws1, min_col=2, min_row=5, max_row=14)
    ch1.add_data(data_ref1, titles_from_data=True)
    ch1.set_categories(cats_ref1)
    palette1 = [NAVY, TEAL, SLATE]
    for idx_s, ser in enumerate(ch1.series):
        ser.graphicalProperties.solidFill = palette1[idx_s]
    ws1.add_chart(ch1, "L4")

    # =========================================================================
    # TAB 2: CNP Card-Testing (Stream 1)
    # =========================================================================
    ws2 = wb.create_sheet("CNP Card-Testing")
    ws2["A1"] = "2028 Card-Not-Present Card-Testing Fraud Prevention by Vertical-Tier and Suite"
    ws2["A1"].font = F_TITLE
    p1 = figs["step1"]["params"]
    ws2["A2"] = (
        f"Merchant-FE + calendar-month TWFE crossing regression on 25,920 active merchant-months (2025-2027) "
        f"joined to quarterly Swiss scheme benchmarks: slope below benchmark = {p1['beta_below_bps']:.2f} bps/pp, "
        f"above benchmark = {p1['beta_above_bps']:.2f} bps/pp; within-merchant linear OLS = {p1['b_lin_bps']:.2f} bps/pp "
        f"(raw cross-sectional x >= R contrast = {p1['raw_cross_diff_bps']:+.2f} bps due to merchant risk selection)."
    )
    ws2["A2"].font = F_SUB

    _apply_header(
        ws2,
        4,
        [
            "Vertical-Tier",
            "Display Label",
            "2028 Volume (CHF M)",
            "Dec-2027 3DS2 (%)",
            "2028 Benchmark R (%)",
            "Gap vs R (pp)",
            "Crossing Jump Delta_v (bps)",
            "Suite F Target 3DS2 (%)",
            "Suite F Crosses R?",
            "Suite F Prevented (CHF M)",
        ],
        align_left_cols=2,
    )
    for vi, vert in enumerate(C.VERTICALS):
        r = 5 + vi
        x_f = float(suite_map[leader]["cnp_target_3ds2_challenge_rate_pct"][vert])
        vals = [
            vert,
            WD.VERTICAL_DISPLAY[vert],
            round(float(C.S1_VOL_2028[vi]), 2),
            round(float(C.X_BASE_2027[vi]), 2),
            round(float(C.R_2028[vi]), 2),
            f"=D{r}-E{r}",
            round(float(p1["delta_v_bps"][vi]), 2),
            round(x_f, 2),
            f'=IF(AND(D{r}<E{r},H{r}>=E{r}),"Yes","No")',
            round(float(figs["step1"]["golden_by_vertical"][leader][vi]), 4),
        ]
        _write_row(
            ws2,
            r,
            vals,
            [None, None, "#,##0.00", "0.00", "0.00", "+0.00;-0.00;0.00", "0.00", "0.00", None, "0.00"],
            fill=FILL_ZEBRA if vi % 2 == 1 else None,
            left_cols=2,
        )
    _write_row(
        ws2,
        17,
        [
            "TOTAL / AVG",
            "All 12 Swiss CNP Vertical-Tiers",
            "=SUM(C5:C16)",
            "=AVERAGE(D5:D16)",
            "=AVERAGE(E5:E16)",
            "=AVERAGE(F5:F16)",
            "=AVERAGE(G5:G16)",
            "=AVERAGE(H5:H16)",
            '=COUNTIF(I5:I16,"Yes")',
            "=SUM(J5:J16)",
        ],
        [None, None, "#,##0.00", "0.00", "0.00", "+0.00;-0.00;0.00", "0.00", "0.00", "0", "0.00"],
        bold=True,
        fill=FILL_TOT,
        border=B_TOT,
        left_cols=2,
    )

    ws2["A19"] = "Suite-Level 2028 CNP Card-Testing Prevention Across Valid and Set-Aside Specifications (CHF M)"
    ws2["A19"].font = F_SEC
    _apply_header(
        ws2,
        20,
        [
            "Suite",
            "New Benchmark Crossings",
            "Golden TWFE (CHF M)",
            "Band Low",
            "Band High",
            "First-Diff Crossing",
            "Local RD (|u|<=2.2)",
            "2-Yr Vol-Wtd TWFE",
            "Linear Raw-x (Set Aside)",
            "5-Knot Spline (Set Aside)",
            "Pooled x>=R (Set Aside)",
        ],
        align_left_cols=1,
    )
    v1_list = figs["step1"]["variants"]
    for idx, m in enumerate(suites):
        r = 21 + idx
        s = figs["suites"][m]
        n_cross = sum(
            1
            for vi, vert in enumerate(C.VERTICALS)
            if C.X_BASE_2027[vi] < C.R_2028[vi]
            and float(suite_map[m]["cnp_target_3ds2_challenge_rate_pct"][vert]) >= C.R_2028[vi]
        )
        vals = [
            m,
            n_cross,
            round(s["stream1_exact"], 4),
            s["stream1_band"][0],
            s["stream1_band"][1],
            v1_list[1]["values"][m],
            v1_list[2]["values"][m],
            v1_list[3]["values"][m],
            figs["step1"]["direct"][m],
            figs["step1"]["rigorous"][m],
            figs["step1"]["ofs"][m],
        ]
        _write_row(
            ws2,
            r,
            vals,
            [None, "0", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"],
            bold=(m == leader),
            fill=FILL_WIN if m == leader else (FILL_ZEBRA if idx % 2 == 1 else None),
            left_cols=1,
        )
    _set_widths(ws2, [27, 30, 15, 13, 14, 13, 15, 14, 15, 15, 15])
    ws2.freeze_panes = "B5"

    # =========================================================================
    # TAB 3: Instant-Wire Recall (Stream 2)
    # =========================================================================
    ws3 = wb.create_sheet("Instant-Wire Recall")
    ws3["A1"] = "2028 Instant-Wire Recall Recovery via Second-Level Shift-Rostered FIFO Queue Replay"
    ws3["A1"].font = F_TITLE
    p2 = figs["step2"]["params"]
    ws3["A2"] = (
        f"Calibrated on {figs['hygiene']['recall_unique']:,} unique legacy recall reviews (0 arrival-order "
        f"FIFO violations): fitted logistic recovery R(D) has R_max = {p2['rmax_hat']:.3f}, "
        f"D50 = {p2['d50_hat_min']:.2f} min, kappa = {p2['kappa_hat']:.3f}; MC replay seed = {p2['mc_seed']} "
        f"(8-seed Suite F range {figs['step2']['mc_suite_f_range'][0]:.2f} to {figs['step2']['mc_suite_f_range'][1]:.2f} CHF M; "
        f"max hourly desk utilization across all suites = {p2['max_hourly_rho']:.3f})."
    )
    ws3["A2"].font = F_SUB

    _apply_header(
        ws3,
        4,
        [
            "Corridor",
            "Display Label",
            "Settlement Rail",
            "Legacy Reviews (2025-2027)",
            "Mean Handle Time (min)",
            "Std Dev Handle Time (min)",
            "Logistic R_max",
            "Logistic D50 (min)",
            "Logistic kappa",
        ],
        align_left_cols=3,
    )
    for ci, cor in enumerate(C.CORRIDORS):
        r = 5 + ci
        vals = [
            cor,
            WD.CORRIDOR_META[cor]["display"],
            WD.CORRIDOR_META[cor]["rail"],
            p2["corridor_counts"][ci],
            round(p2["corridor_mean_min"][ci], 2),
            round(p2["corridor_std_min"][ci], 2),
            round(p2["rmax_hat"], 3),
            round(p2["d50_hat_min"], 2),
            round(p2["kappa_hat"], 3),
        ]
        _write_row(
            ws3,
            r,
            vals,
            [None, None, None, "#,##0", "0.00", "0.00", "0.000", "0.00", "0.000"],
            fill=FILL_ZEBRA if ci % 2 == 1 else None,
            left_cols=3,
        )

    ws3["A11"] = "Suite-Level 2028 Instant-Wire Recall Recovery Across Valid and Set-Aside Specifications (CHF M)"
    ws3["A11"].font = F_SEC
    _apply_header(
        ws3,
        12,
        [
            "Suite",
            "3-Yr Flagged Alerts",
            "Annual Fraud Pool (CHF M)",
            "Golden FIFO Replay (CHF M)",
            "Band Low",
            "Band High",
            "Gamma + Binned",
            "Lognormal + Weibull",
            "Det-Mean + Logistic",
            "Zero-Wait Static (Set Aside)",
            "Hour-of-Day Erlang-C (Set Aside)",
            "Hourly Cap (Set Aside)",
        ],
        align_left_cols=1,
    )
    v2_list = figs["step2"]["variants"]
    for idx, m in enumerate(suites):
        r = 13 + idx
        s = figs["suites"][m]
        vals = [
            m,
            figs["step2"]["suite_alert_counts"][m],
            figs["step2"]["suite_fraud_amt_ann"][m],
            round(s["stream2_exact"], 4),
            s["stream2_band"][0],
            s["stream2_band"][1],
            v2_list[1]["values"][m],
            v2_list[2]["values"][m],
            v2_list[3]["values"][m],
            figs["step2"]["direct"][m],
            figs["step2"]["rigorous"][m],
            figs["step2"]["ofs"][m],
        ]
        _write_row(
            ws3,
            r,
            vals,
            [None, "#,##0", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"],
            bold=(m == leader),
            fill=FILL_WIN if m == leader else (FILL_ZEBRA if idx % 2 == 1 else None),
            left_cols=1,
        )
    _set_widths(ws3, [20, 26, 20, 16, 13, 13, 14, 14, 14, 15, 16, 15])
    ws3.freeze_panes = "B13"

    # Native BarChart comparing Golden FIFO Replay vs Hour-of-Day Erlang-C
    ch2 = BarChart()
    ch2.type = "col"
    ch2.grouping = "clustered"
    ch2.title = "Instant-Wire Recall Recovery: Second-Level FIFO vs Erlang-C (CHF M)"
    ch2.x_axis.title = "Candidate Suite"
    ch2.y_axis.title = "Annual 2028 Recall Recovery (CHF M)"
    ch2.style = 2
    ch2.width = 18.0
    ch2.height = 10.5
    cats2 = Reference(ws3, min_col=1, min_row=13, max_row=22)
    s_fifo = Reference(ws3, min_col=4, min_row=12, max_row=22)
    s_ec = Reference(ws3, min_col=11, min_row=12, max_row=22)
    ch2.add_data(s_fifo, titles_from_data=True)
    ch2.add_data(s_ec, titles_from_data=True)
    ch2.set_categories(cats2)
    ch2.series[0].graphicalProperties.solidFill = TEAL
    ch2.series[1].graphicalProperties.solidFill = AMBER
    ws3.add_chart(ch2, "A25")

    # =========================================================================
    # TAB 4: Merchant Bust-Out (Stream 3)
    # =========================================================================
    ws4 = wb.create_sheet("Merchant Bust-Out")
    ws4["A1"] = "2028 Merchant Bust-Out Fraud Prevention via Onboarding/Offboarding Churn Decomposition"
    ws4["A1"].font = F_TITLE
    p3 = figs["step3"]["params"]
    ws4["A2"] = (
        f"Per-segment OLS fitted across 40 sub-portfolios x 36 months (1,440 observations) after rebuilding "
        f"monthly openings, closures, and active stock from {figs['hygiene']['lifecycle_in_scope']:,} in-scope "
        f"merchant lifecycle records (max stock closure residual = {figs['hygiene']['max_stock_closure_err']:.4f}). "
        f"Historical standing-stock-only mean R^2 = {p3['stock_r2_mean']:.3f}."
    )
    ws4["A2"].font = F_SUB

    _apply_header(
        ws4,
        4,
        [
            "Segment",
            "Display Label",
            "2028 Active Stock-Months",
            "2028 Projected Openings",
            "2028 Projected Closures",
            "alpha_s (CHF k/stock-mo)",
            "beta_s (CHF k/opening)",
            "gamma_s (CHF k/closure)",
            "2028 Baseline Loss (CHF M)",
            "Stock-Only Baseline (CHF M)",
        ],
        align_left_cols=2,
    )
    for si, bo in enumerate(bo_outlook):
        r = 5 + si
        coef = p3["coefs_alpha_beta_gamma"][si]
        vals = [
            bo["segment"],
            bo["display"],
            bo["stock_2028"],
            bo["open_2028"],
            bo["close_2028"],
            round(coef[0], 6),
            round(coef[1], 6),
            round(coef[2], 6),
            f"=(C{r}*F{r}+D{r}*G{r}+E{r}*H{r})/1000",
            round(p3["seg_loss_2028_stock_only_chf_m"][si], 4),
        ]
        _write_row(
            ws4,
            r,
            vals,
            [None, None, "#,##0.0", "#,##0", "#,##0", "0.0000", "0.0000", "0.0000", "0.00", "0.00"],
            fill=FILL_ZEBRA if si % 2 == 1 else None,
            left_cols=2,
        )
    _write_row(
        ws4,
        9,
        [
            "TOTAL",
            "All 4 Commercial Portfolio Segments",
            "=SUM(C5:C8)",
            "=SUM(D5:D8)",
            "=SUM(E5:E8)",
            "",
            "",
            "",
            "=SUM(I5:I8)",
            "=SUM(J5:J8)",
        ],
        [None, None, "#,##0.0", "#,##0", "#,##0", None, None, None, "0.00", "0.00"],
        bold=True,
        fill=FILL_TOT,
        border=B_TOT,
        left_cols=2,
    )

    ws4["A12"] = "Suite-Level 2028 Merchant Bust-Out Prevention Across Valid and Set-Aside Specifications (CHF M)"
    ws4["A12"].font = F_SEC
    _apply_header(
        ws4,
        13,
        [
            "Suite",
            "Eff: Digital Mkt",
            "Eff: Cross-Border",
            "Eff: Hospitality",
            "Eff: Dom. Retail",
            "Golden Stock-Churn OLS (CHF M)",
            "Band Low",
            "Band High",
            "WLS (1/Stock)",
            "Huber IRLS",
            "2-Yr Churn WLS",
            "Stock-Only Rate (Set Aside)",
            "Stock+Vol OLS (Set Aside)",
            "Pure Turnover (Set Aside)",
        ],
        align_left_cols=1,
    )
    v3_list = figs["step3"]["variants"]
    for idx, m in enumerate(suites):
        r = 14 + idx
        s = figs["suites"][m]
        cov = suite_map[m]["bustout_control_effectiveness"]
        vals = [
            m,
            cov["digital_marketplace"],
            cov["crossborder_ecom"],
            cov["hospitality_booking"],
            cov["domestic_retail"],
            f"=B{r}*$I$5+C{r}*$I$6+D{r}*$I$7+E{r}*$I$8",
            s["stream3_band"][0],
            s["stream3_band"][1],
            v3_list[1]["values"][m],
            v3_list[2]["values"][m],
            v3_list[3]["values"][m],
            figs["step3"]["direct"][m],
            figs["step3"]["rigorous"][m],
            figs["step3"]["ofs"][m],
        ]
        _write_row(
            ws4,
            r,
            vals,
            [None, "0.0%", "0.0%", "0.0%", "0.0%", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"],
            bold=(m == leader),
            fill=FILL_WIN if m == leader else (FILL_ZEBRA if idx % 2 == 1 else None),
            left_cols=1,
        )
    _set_widths(ws4, [22, 24, 15, 14, 14, 16, 13, 13, 14, 14, 14, 15, 15, 15])
    ws4.freeze_panes = "B14"

    # =========================================================================
    # TAB 5: Archive Calibration (Observable 2025-2027 Archive Consistency F1-F3)
    # =========================================================================
    ws5 = wb.create_sheet("Archive Calibration")
    ws5["A1"] = "Historical 2025-2027 Archive Consistency Checks (F1, F2, F3)"
    ws5["A1"].font = F_TITLE
    ws5["A2"] = (
        "All three archive checks score strictly observable 2025-2027 historical quantities with zero "
        "reference to 2028 target outcomes (Mandate LMC-BRM-2028-03 Section 4.1)."
    )
    ws5["A2"].font = F_SUB

    fal = figs["falsification"]
    _apply_header(
        ws5,
        4,
        [
            "Diagnostic",
            "Observable 2025-2027 Archive Test",
            "Unit",
            "Observed Archive",
            "Golden Spec",
            "Direct / Reflex",
            "Rigorous Standard",
            "Single-Step Shortcut",
            "Golden |Err|",
            "Rigorous |Err|",
        ],
        align_left_cols=3,
    )
    cal_rows = [
        (
            "F1 (CNP Crossing)",
            f"Matched dx in [0.5, 1.5] pp crossing vs non-crossing fraud drop (n={fal['f1_n_up_cross']:,} vs {fal['f1_n_up_non']:,})",
            "bps",
            fal["f1_obs_bps"],
            fal["f1_golden_bps"],
            fal["f1_direct_bps"],
            fal["f1_rigorous_bps"],
            fal["f1_ofs_bps"],
            "=ABS(E5-D5)",
            "=ABS(G5-D5)",
        ),
        (
            "F2 (Wire Baseline)",
            "Legacy baseline realized instant-wire recall recovery share",
            "%",
            fal["f2_obs_pct"],
            fal["f2_golden_pct"],
            fal["f2_direct_pct"],
            fal["f2_rigorous_pct"],
            fal["f2_ofs_pct"],
            "=ABS(E6-D6)",
            "=ABS(G6-D6)",
        ),
        (
            "F3 (Churn Gap)",
            f"Near-zero-net-stock (<=3%) top vs bottom gross churn bust-out gap (n={fal['f3_n_hi']} vs {fal['f3_n_lo']})",
            "CHF k / 100",
            fal["f3_obs_chf_k_per_100"],
            fal["f3_golden_chf_k_per_100"],
            fal["f3_direct_chf_k_per_100"],
            fal["f3_rigorous_chf_k_per_100"],
            fal["f3_ofs_chf_k_per_100"],
            "=ABS(E7-D7)",
            "=ABS(G7-D7)",
        ),
    ]
    for i, row_vals in enumerate(cal_rows, 5):
        _write_row(
            ws5,
            i,
            list(row_vals),
            [None, None, None, "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"],
            fill=FILL_ZEBRA if i % 2 == 0 else None,
            left_cols=3,
        )
    _write_row(
        ws5,
        8,
        [
            "Composite Error",
            "Sum of normalized discrepancies (1 bps / 1 percentage point / 1 CHF k per 100)",
            "normalized",
            0.0,
            "=SUM(I5:I7)",
            "=ABS(F5-D5)+ABS(F6-D6)+ABS(F7-D7)",
            "=SUM(J5:J7)",
            "=ABS(H5-D5)+ABS(H6-D6)+ABS(H7-D7)",
            "=SUM(I5:I7)",
            "=SUM(J5:J7)",
        ],
        [None, None, None, "0.000", "0.000", "0.0", "0.0", "0.0", "0.000", "0.0"],
        bold=True,
        fill=FILL_TOT,
        border=B_TOT,
        left_cols=3,
    )
    _set_widths(ws5, [20, 56, 13, 15, 14, 14, 15, 16, 13, 14])
    ws5.freeze_panes = "C5"

    # =========================================================================
    # TAB 6: Model Sensitivity (64 Cartesian Combinations + Forcing + Routes)
    # =========================================================================
    ws6 = wb.create_sheet("Model Sensitivity")
    ws6["A1"] = "64-Variant Estimator Matrix, +/-20% Channel Forcing, and Set-Aside Route Comparisons"
    ws6["A1"].font = F_TITLE
    ws6["A2"] = (
        "All 4 x 4 x 4 = 64 valid specification combinations across the three independent channels and "
        "all six +/-20% channel weight perturbations select Suite F with zero flips."
    )
    ws6["A2"].font = F_SUB

    # Top summary KPIs (referenced by Tab 1!)
    _write_row(ws6, 3, ["Cartesian Combinations Electing Suite F", '=COUNTIF(O12:O75,"Suite F")', "of 64"], [None, "0", None], bold=True, left_cols=1)
    _write_row(ws6, 4, ["Minimum Suite F Margin Across 64 Combinations (CHF M)", "=MIN(P12:P75)", "CHF M"], [None, "0.00", None], left_cols=1)
    _write_row(ws6, 5, ["Maximum 64-Variant Spread Around Golden (CHF M)", figs["cartesian"]["max_spread_chf_m"], "CHF M"], [None, "0.000", None], left_cols=1)

    # 6 +/-20% Forcing Perturbations block (cols E..K, rows 3..9)
    ws6["E2"] = "+/-20% Channel Forcing Stress Tests"
    ws6["E2"].font = F_SEC
    for j, hdr_t in enumerate(["Perturbation", "Suite F (CHF M)", "Suite J (CHF M)", "Margin (CHF M)", "Selected Suite"], 5):
        c = ws6.cell(row=3, column=j, value=hdr_t)
        c.font = F_HDR
        c.fill = FILL_HDR
        c.alignment = Alignment(horizontal="left" if j in (5, 9) else "right", vertical="center")
    for idx_f, fp in enumerate(figs["forcing"]):
        rf = 4 + idx_f
        mults = [
            (1.2, 1.0, 1.0), (0.8, 1.0, 1.0),
            (1.0, 1.2, 1.0), (1.0, 0.8, 1.0),
            (1.0, 1.0, 1.2), (1.0, 1.0, 0.8),
        ][idx_f]
        m1, m2, m3 = mults
        ws6.cell(rf, 5, fp["input"]).font = F_BODY
        c_f = ws6.cell(rf, 6, f"={m1}*'Suite Recommendation'!D5+{m2}*'Suite Recommendation'!E5+{m3}*'Suite Recommendation'!F5")
        c_j = ws6.cell(rf, 7, f"={m1}*'Suite Recommendation'!D6+{m2}*'Suite Recommendation'!E6+{m3}*'Suite Recommendation'!F6")
        c_m = ws6.cell(rf, 8, f"=F{rf}-G{rf}")
        c_w = ws6.cell(rf, 9, fp["answer"])
        for cc, nf in ((c_f, "0.00"), (c_j, "0.00"), (c_m, "+0.00;-0.00;0.00")):
            cc.font = F_BODY
            cc.number_format = nf
            cc.alignment = Alignment(horizontal="right", vertical="center")
        c_w.font = F_BOLD
        c_w.fill = FILL_WIN

    # 64 Cartesian Combinations Table (rows 11..75)
    _apply_header(
        ws6,
        11,
        ["ID", "CNP Spec", "Wire Spec", "Bust-Out Spec"] + suites + ["Winner", "Margin (CHF M)"],
        align_left_cols=4,
    )
    for idx_c, row_c in enumerate(figs["cartesian"]["rows"]):
        rc = 12 + idx_c
        vals = (
            [row_c["id"], row_c["s1_spec"][:28], row_c["s2_spec"][:28], row_c["s3_spec"][:28]]
            + [row_c["totals"][m] for m in suites]
            + [
                f"=INDEX($E$11:$N$11,1,MATCH(MAX(E{rc}:N{rc}),E{rc}:N{rc},0))",
                f"=LARGE(E{rc}:N{rc},1)-LARGE(E{rc}:N{rc},2)",
            ]
        )
        _write_row(
            ws6,
            rc,
            vals,
            [None, None, None, None] + ["0.00"] * 10 + [None, "0.00"],
            fill=FILL_ZEBRA if idx_c % 2 == 1 else None,
            left_cols=4,
        )

    # Set-Aside & Alternative Routes Table (rows 78..97)
    ws6["A77"] = "Set-Aside Shortcuts and Counterfactual Route Rankings (Combined 2028 CHF M)"
    ws6["A77"].font = F_SEC
    _apply_header(ws6, 78, ["Route Description"] + suites + ["Selected Suite", "Suite F Rank Gap"], align_left_cols=1)
    route_display = [
        ("Golden (TWFE crossing + FIFO replay + stock-churn OLS)", {m: figs["suites"][m]["total_chf_m"] for m in suites}),
        ("Rigorous Standard (5-knot spline + Erlang-C + stock-volume OLS)", figs["routes"]["rigorous"]["totals"]),
        ("Direct / Reflex (linear raw-x + static wire + stock-only)", figs["routes"]["drop_all"]["totals"]),
        ("Drop Step 1 alone (linear raw-x on CNP)", figs["routes"]["drop_S1"]["totals"]),
        ("Drop Step 2 alone (static wire recovery)", figs["routes"]["drop_S2"]["totals"]),
        ("Drop Step 3 alone (standing stock bust-out)", figs["routes"]["drop_S3"]["totals"]),
        ("Drop Step 1 + Step 2 together", figs["routes"]["drop_S1_S2"]["totals"]),
        ("Drop Step 1 + Step 3 together", figs["routes"]["drop_S1_S3"]["totals"]),
        ("Drop Step 2 + Step 3 together", figs["routes"]["drop_S2_S3"]["totals"]),
        ("Fix Step 1 alone on reflex route", figs["routes"]["fix_S1_alone"]["totals"]),
        ("Fix Step 2 alone on reflex route", figs["routes"]["fix_S2_alone"]["totals"]),
        ("Fix Step 3 alone on reflex route", figs["routes"]["fix_S3_alone"]["totals"]),
        ("Generous over-correction (2.10x S1 jumps, domestic-only S2, 2.50x S3 churn)", figs["routes"]["generous"]["totals"]),
        ("Cutoff route (x>=15% + hourly cap + net stock change)", figs["routes"]["cutoff"]["totals"]),
        ("Hedge blend (85% direct + 15% golden)", figs["routes"]["hedge"]["totals"]),
        ("Step 1 one-fact shortcut (pooled x>=R without merchant FE)", figs["routes"]["ofs_S1"]["totals"]),
        ("Step 2 one-fact shortcut (hourly-bin capacity cap)", figs["routes"]["ofs_S2"]["totals"]),
        ("Step 3 one-fact shortcut (pure turnover ratio, no stock)", figs["routes"]["ofs_S3"]["totals"]),
    ]
    for idx_r, (r_lbl, mp) in enumerate(route_display):
        rr = 79 + idx_r
        vals = (
            [r_lbl]
            + [mp[m] for m in suites]
            + [
                f"=INDEX($B$78:$K$78,1,MATCH(MAX(B{rr}:K{rr}),B{rr}:K{rr},0))",
                f"=G{rr}-MAX(B{rr}:K{rr})",
            ]
        )
        _write_row(
            ws6,
            rr,
            vals,
            [None] + ["0.00"] * 10 + [None, "+0.00;-0.00;0.00"],
            bold=(idx_r == 0),
            fill=FILL_WIN if idx_r == 0 else (FILL_ZEBRA if idx_r % 2 == 1 else None),
            left_cols=1,
        )

    _set_widths(ws6, [12, 28, 28, 28] + [10.5] * 10 + [13, 15])
    ws6.freeze_panes = "E12"

    # =========================================================================
    # TAB 7: Mandate Scope & Notes (honest pack-only governance & hygiene notes)
    # =========================================================================
    ws7 = wb.create_sheet("Mandate Scope & Notes")
    ws7["A1"] = "Limmat Merchant Clearing AG: Governance Scope, Data Perimeter, and Conventions"
    ws7["A1"].font = F_TITLE
    ws7["A2"] = f"Prepared under Board Risk Mandate {WD.MANDATE_ID} using closed operational archives through {WD.AS_OF}."
    ws7["A2"].font = F_SUB

    hyg = figs["hygiene"]
    _apply_header(ws7, 4, ["Item", "Basis / Verified Pack Reconciliation"], align_left_cols=2)
    notes_rows = [
        ("Governance Mandate", f"{WD.MANDATE_ID}, issued 20 December 2027 by Board Risk Committee Chair {WD.PEOPLE['chair']} and CRO {WD.PEOPLE['cro']}."),
        ("Evaluation Window", "Calendar year 2028 (1 January 2028 through 31 December 2028), estimated from closed 2025-2027 archives as of 31 December 2027."),
        ("Ranking Rule & Budget", "Select single highest-yield configuration maximizing TotalPrevented = Stream1_CNP + Stream2_WireRecall + Stream3_BustOut (CHF M); all ten suites sit within the CHF 8.5 M operating envelope."),
        ("CNP Archive Hygiene", f"{hyg['cnp_raw_rows']:,} raw rows -> {hyg['cnp_dups_removed']:,} duplicate primary IDs removed, {hyg['cnp_excluded_rows']:,} pre-2025 inactive/cancelled/sandbox rows excluded -> {hyg['cnp_active_rows']:,} active merchant-months ({hyg['cnp_active_merchants']} merchants x 36 months)."),
        ("Instant-Wire Hygiene", f"{hyg['wire_alerts_raw']:,} raw alerts -> {hyg['wire_alerts_dups']:,} duplicate alert IDs removed -> {hyg['wire_alerts_unique']:,} unique alerts; {hyg['recall_raw']:,} raw legacy reviews -> {hyg['recall_dups']:,} duplicates removed -> {hyg['recall_unique']:,} unique cases ({hyg['fifo_violations']} arrival-order FIFO violations)."),
        ("Merchant Book Hygiene", f"{hyg['bustout_raw']:,} monthly portfolio rows -> {hyg['bustout_dups']:,} duplicates removed -> {hyg['bustout_unique']:,} sub-portfolio-months (40 x 36); {hyg['lifecycle_raw']:,} lifecycle rows -> {hyg['lifecycle_dups']:,} duplicates and {hyg['lifecycle_excluded']:,} pre-2025/cancelled/sandbox rows removed -> {hyg['lifecycle_in_scope']:,} in-scope records closing onto active_merchants to {hyg['max_stock_closure_err']:.4f}."),
        ("Out-of-Scope Ledgers", "Corporate facility leases (zurich_hq_office_leases_2027.csv) and scheme interchange fee rebates (scheme_interchange_rebates_2027.csv) excluded per Mandate Section 1.3."),
        ("Random Seed & Replay", f"Instant-wire empirical service-time replay uses fixed seed {p2['mc_seed']} (3-draw average per suite); verified across 8 consecutive seeds ({p2['mc_seed']}..{p2['mc_seed']+7}), every seed selects {leader} (Suite F wire recovery range {figs['step2']['mc_suite_f_range'][0]:.2f} to {figs['step2']['mc_suite_f_range'][1]:.2f} CHF M)."),
        ("Display & Band Precision", "Unrounded CHF M totals govern ranking; display figures shown to two decimals. Admissible bands span at least +/-3% or 1.25x valid-variant spread, rounded outward (floored low, ceiled high)."),
    ]
    for i, (k, v) in enumerate(notes_rows, 5):
        _write_row(ws7, i, [k, v], [None, None], bold=False, fill=FILL_ZEBRA if i % 2 == 0 else None, left_cols=2)
    _set_widths(ws7, [26, 112])
    ws7.freeze_panes = "A5"

    out_path = os.path.join(GOLD_DIR, WD.GOLDEN_XLSX)
    wb.save(out_path)
    created_iso, modified_iso = WD.GOLDEN_XLSX_STAMPS
    postprocess.normalize_ooxml(
        out_path,
        WD.PEOPLE["analyst"],
        WD.PEOPLE["analyst"],
        created_iso,
        modified_iso,
        title="Limmat Merchant Clearing AG 2028 Fraud-Control Suite Selection Backup",
        excel=True,
        company=WD.ORG,
    )
    return out_path


def build_goldens(target_dir=None):
    if target_dir is None:
        target_dir = os.path.join(TASK, "target")
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as fh:
        figs = json.load(fh)
    if os.path.isdir(GOLD_DIR):
        shutil.rmtree(GOLD_DIR)
    os.makedirs(GOLD_DIR)

    p_csv = write_csv(figs)
    p_xlsx = write_xlsx(figs, target_dir)
    postprocess.own_mtimes(GOLD_DIR, {WD.GOLDEN_CSV: WD.GOLDEN_CSV_STAMP})

    gzip_path = os.path.join(TASK, "golden.zip")
    postprocess.zip_folder(GOLD_DIR, gzip_path, prefix="", zone=WD.ZURICH_TZ)
    return p_csv, p_xlsx, gzip_path


if __name__ == "__main__":
    p_csv, p_xlsx, gzip_path = build_goldens()
    print("Wrote:", p_csv)
    print("Wrote:", p_xlsx)
    print("Wrote:", gzip_path)
    print(open(p_csv, encoding="utf-8").read())
