#!/usr/bin/env python3
"""goldens.py: Builds both golden deliverables directly from generator/figures.json:
  1. task38/golden/straits_escrow_audit_2028.xlsx (7 Singapore clearing-native tabs, live cross-tab
     formulas recalculated and cached via LibreOffice Calc before postprocess.normalize_ooxml,
     2 native charts, zero Step1/2/3 tab names)
  2. task38/golden/straits_board_remediation_memo_2028.docx (formal MAS supervisory Board Risk
     Remediation Memorandum in Times New Roman, zero numPr list styles, zero em dashes,
     normalized via postprocess.normalize_docx)
and cuts task38/golden.zip with distinct per-file save timestamps.

    python3 task38/generator/goldens.py
"""
import json
import os
import shutil
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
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
import docs as D  # noqa: E402
import postprocess  # noqa: E402
import world as WD  # noqa: E402

GOLD_DIR = os.path.join(TASK, "golden")

NAVY = "1B365D"
SLATE = "3B6998"
TEAL = "1F7A73"
RED_BG = "FDECEC"
RED_TXT = "9B1C1C"
SAFE_BG = "E8F4EC"
SAFE_TXT = "166534"
LIGHT_BG = "EEF3F8"
MUTED_BG = "F8FAFC"
BORDER_CLR = "CBD5E1"

F_TITLE = Font(name="Calibri", bold=True, size=13, color=NAVY)
F_SUB = Font(name="Calibri", italic=True, size=9.5, color="4B5563")
F_SEC = Font(name="Calibri", bold=True, size=11, color=NAVY)
F_HDR = Font(name="Calibri", bold=True, size=9.5, color="FFFFFF")
F_BODY = Font(name="Calibri", size=9.5, color="1F2937")
F_BOLD = Font(name="Calibri", bold=True, size=9.5, color="111827")
F_BREACH = Font(name="Calibri", bold=True, size=9.5, color=RED_TXT)
F_SAFE = Font(name="Calibri", bold=True, size=9.5, color=SAFE_TXT)
F_NOTE = Font(name="Calibri", italic=True, size=8.5, color="4B5563")

FILL_HDR = PatternFill("solid", fgColor=NAVY)
FILL_BREACH = PatternFill("solid", fgColor=RED_BG)
FILL_SAFE = PatternFill("solid", fgColor=SAFE_BG)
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


def _write_row(ws, row_idx, vals, fmts, bold=False, fill=None, border=B_ROW, left_cols=2, font_override=None):
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=row_idx, column=j, value=v)
        c.font = font_override if font_override is not None else (F_BOLD if bold else F_BODY)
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


def _page_setup(ws, landscape=True):
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE if landscape else ws.ORIENTATION_PORTRAIT
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def write_xlsx(figs):
    """Build task38/golden/straits_escrow_audit_2028.xlsx with 7 domain-native tabs,
    live cross-tab formulas, LibreOffice Calc cached values, and 2 native charts.
    """
    wb = Workbook()
    corrs = C.CORRIDORS
    C_OUT = figs["corridors"]
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    p1 = s1["params"]
    p2 = s2["params"]
    p3 = s3["params"]
    fal = figs["falsification"]
    cart = figs["cartesian"]
    hyg = figs["hygiene"]
    rts = figs["routes"]

    # =========================================================================
    # TAB 1: Escrow_Determination (opens directly on the supervisory decision)
    # =========================================================================
    ws1 = wb.active
    ws1.title = "Escrow_Determination"
    ws1["A1"] = "Straits Interbank Clearing Pte. Ltd. - 2028 Mandatory Remediation Escrow Determination"
    ws1["A1"].font = F_TITLE
    ws1["A2"] = (
        "Determination: Designate B2B_API, FAST_CORP, GIG_PAY, and TRADE_REM into 2028 Mandatory Remediation "
        "Escrow, while keeping ECOM_CARD, LUX_ACQ, PAYNOW_RET, SGQR_MERCH, and TREAS_SWEEP on routine surveillance."
    )
    ws1["A2"].font = F_BOLD

    ws1["A4"] = "Binding Escrow Threshold (SGD M):"
    ws1["A4"].font = F_BOLD
    ws1["C4"] = float(C.ESCROW_THRESHOLD)
    ws1["C4"].font = F_BOLD
    ws1["C4"].number_format = "0.00"
    ws1["E4"] = "As-Of Date:"
    ws1["E4"].font = F_BOLD
    ws1["F4"] = WD.AS_OF
    ws1["F4"].font = F_BODY
    ws1["H4"] = "Directive:"
    ws1["H4"].font = F_BOLD
    ws1["I4"] = WD.DIRECTIVE_ID
    ws1["I4"].font = F_BODY

    headers1 = [
        "Corridor Code",
        "Functional Clearing Rail",
        "2028 Vol (SGD B)",
        "2028 Rule k",
        "Dispute & Off-Rail (SGD M)",
        "Velocity & Split (SGD M)",
        "Treasury ATO (SGD M)",
        "Total 2028 Loss (SGD M)",
        "Margin vs SGD 20M",
        "2028 Designation",
        "64-Var Spread (M)",
    ]
    _apply_header(ws1, 6, headers1, align_left_cols=2)

    for idx, cid in enumerate(corrs):
        r = 7 + idx
        co = C_OUT[cid]
        is_br = co["breaches_threshold"]
        vals = [
            cid,
            co["corridor_name"],
            co["vol_2028_sgd_b"],
            co["k_2028"],
            f"=Dispute_and_Nostro_Pools!H{r}",
            f"=Velocity_and_Batch_Splits!I{r}",
            f"=Treasury_FIDO2_Renewal!G{r}",
            f"=SUM(E{r}:G{r})",
            f"=H{r}-$C$4",
            f'=IF(H{r}>=$C$4,"Mandatory Remediation Escrow","Routine Surveillance")',
            co["variant_spread_sgd_m"],
        ]
        fmts = [None, None, "0.0", "0.0", "0.00", "0.00", "0.00", "0.00", "+0.00;-0.00;0.00", None, "0.000"]
        _write_row(
            ws1,
            r,
            vals,
            fmts,
            bold=is_br,
            fill=FILL_BREACH if is_br else (FILL_ZEBRA if idx % 2 == 1 else None),
            left_cols=2,
        )
        ws1.cell(r, 10).font = F_BREACH if is_br else F_SAFE
        ws1.cell(r, 10).alignment = Alignment(horizontal="left", vertical="center")

    r_tot = 7 + len(corrs)
    tot_vals = [
        "TOTAL_9_CORRIDORS",
        "All Nine Active Singapore Corridors",
        f"=SUM(C7:C{r_tot - 1})",
        f"=AVERAGE(D7:D{r_tot - 1})",
        f"=SUM(E7:E{r_tot - 1})",
        f"=SUM(F7:F{r_tot - 1})",
        f"=SUM(G7:G{r_tot - 1})",
        f"=SUM(H7:H{r_tot - 1})",
        f'=COUNTIF(H7:H{r_tot - 1},">="&$C$4)',
        "Corridors Designated (>= SGD 20.00 M)",
        f"=MAX(K7:K{r_tot - 1})",
    ]
    _write_row(
        ws1,
        r_tot,
        tot_vals,
        [None, None, "0.0", "0.00", "0.00", "0.00", "0.00", "0.00", "0", None, "0.000"],
        bold=True,
        fill=FILL_TOT,
        border=B_TOT,
        left_cols=2,
    )
    ws1.cell(r_tot, 10).alignment = Alignment(horizontal="left", vertical="center")

    # Summary KPI block (rows 19..24)
    ws1["A19"] = "Executive Summary Metrics"
    ws1["A19"].font = F_SEC
    _apply_header(ws1, 20, ["Metric", "Value", "Verification Basis"], align_left_cols=3)
    kpi_rows = [
        ("Designated Corridors (>= SGD 20.00 M)", "B2B_API, FAST_CORP, GIG_PAY, TRADE_REM", "4 of 9 corridors; uncapped threshold rule per Directive Section 2.1"),
        ("Designated 4-Corridor Combined Loss (SGD M)", "=SUMIF(H7:H15,\">=\"&$C$4,H7:H15)", "Exact sum of unrounded breaching corridor totals"),
        ("Routine Surveillance 5-Corridor Loss (SGD M)", "=SUMIF(H7:H15,\"<\"&$C$4,H7:H15)", "All five non-breaching corridors sit below SGD 17.80 M"),
        ("Minimum Clearance to SGD 20.00 M Line (SGD M)", "=MIN(ABS(I7:I15))", "Nearest safe TREAS_SWEEP (-2.27 M); nearest breacher FAST_CORP (+2.99 M)"),
        ("64-Variant Estimator Matrix Agreement", f"{cart['n_variants'] - cart['flips']} / {cart['n_variants']} exact match", f"Zero flips; max dev {cart['max_spread_sgd_m']:.3f} M ({cart['min_clearance_to_spread']:.2f}x), full range {cart['max_full_range_sgd_m']:.3f} M ({cart['min_clearance_to_full_range']:.2f}x)"),
    ]
    # Avoid CSE array formula MIN(ABS(...)) which older Excel/Calc evaluates strictly as array;
    # compute min clearance with plain scalar MIN of positive & negative margins!
    kpi_rows[3] = (
        "Minimum Clearance to SGD 20.00 M Line (SGD M)",
        "=MIN(MIN(H7,H9,H10,H14)-$C$4,$C$4-MAX(H8,H11,H12,H13,H15))",
        "Nearest safe TREAS_SWEEP (-2.27 M); nearest breacher FAST_CORP (+2.99 M)",
    )
    for k_i, (k_lbl, k_val, k_note) in enumerate(kpi_rows, 21):
        fmt_v = "0.00" if isinstance(k_val, str) and k_val.startswith("=") else None
        _write_row(ws1, k_i, [k_lbl, k_val, k_note], [None, fmt_v, None], fill=FILL_ZEBRA if k_i % 2 == 0 else None, left_cols=3)

    # Native BarChart comparing 2028 Total Projected Anomaly Losses by Corridor
    ch1 = BarChart()
    ch1.type = "col"
    ch1.style = 10
    ch1.title = "Projected 2028 Total Unauthorized Anomaly Losses by Corridor (SGD M; Line = 20.00 M)"
    ch1.y_axis.title = "Projected 2028 Loss (SGD M)"
    ch1.x_axis.title = "Payment Corridor"
    data_ref = Reference(ws1, min_col=5, max_col=8, min_row=6, max_row=15)
    cats_ref = Reference(ws1, min_col=1, min_row=7, max_row=15)
    ch1.add_data(data_ref, titles_from_data=True)
    ch1.set_categories(cats_ref)
    ch1.width = 23
    ch1.height = 11.5
    ws1.add_chart(ch1, "A27")

    _set_widths(ws1, [16, 33, 15, 12, 16, 16, 15, 16, 16, 28, 16])
    ws1.freeze_panes = "C7"
    _page_setup(ws1, landscape=True)

    # =========================================================================
    # TAB 2: Dispute_and_Nostro_Pools (Stream 1 full backup)
    # =========================================================================
    ws2 = wb.create_sheet("Dispute_and_Nostro_Pools")
    ws2["A1"] = "Stream 1 Backup: Formal Disputes and Deconvolved Off-Rail Nostro Settlement Write-Offs"
    ws2["A1"].font = F_TITLE
    ws2["A2"] = (
        f"Closed 2025-2027 archives: internal disputes vs Consortium r = {p1['consortium_r']:.4f} (ratio {p1['consortium_mean_ratio']:.4f}); "
        f"Nostro T+1..T+3 float = {p1['benign_float_share_pct']:.2f}% of gross suspense (SGD {p1['nostro_float_sgd_m']:,.2f} M of "
        f"SGD {p1['nostro_gross_suspense_sgd_m']:,.2f} M; {p1['benign_float_share_float_plus_net_pct']:.2f}% of float+net write-offs, "
        f"raw r = {p1['raw_suspense_r']:.4f}); unweighted rate-form OLS (dollar WLS 1/V^2) cond = {p1['cond_X_share']:.2f}."
    )
    ws2["A2"].font = F_SUB

    headers2 = [
        "Corridor Code",
        "Functional Clearing Rail",
        "2028 Vol (SGD B)",
        "Formal Rate (bps)",
        "Off-Rail Rate (bps)",
        "Formal Loss (SGD M)",
        "Off-Rail Loss (SGD M)",
        "Total Stream 1 (SGD M)",
        "Band Low (M)",
        "Band High (M)",
        "Direct / Reflex (M)",
        "Rigorous Blend (M)",
        "Pro-Rata OFS (M)",
    ]
    _apply_header(ws2, 6, headers2, align_left_cols=2)
    for idx, cid in enumerate(corrs):
        r = 7 + idx
        co = C_OUT[cid]
        is_gr = cid in s1["graded_corridors"]
        vals = [
            cid,
            co["corridor_name"],
            co["vol_2028_sgd_b"],
            float(p1["d_hat_bps"][cid]),
            float(p1["theta_hat_bps"][cid]),
            f"=C{r}*D{r}*0.1",
            f"=C{r}*E{r}*0.1",
            f"=F{r}+G{r}",
            co["stream1_band"][0],
            co["stream1_band"][1],
            s1["direct"][cid],
            s1["rigorous"][cid],
            s1["ofs"][cid],
        ]
        fmts = [None, None, "0.0", "0.000", "0.000", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        _write_row(ws2, r, vals, fmts, bold=is_gr, fill=FILL_TOT if is_gr else (FILL_ZEBRA if idx % 2 == 1 else None))

    r_tot2 = 16
    _write_row(
        ws2,
        r_tot2,
        [
            "TOTAL",
            "All Nine Corridors (Stream 1)",
            "=SUM(C7:C15)",
            "=SUM(F7:F15)/SUM(C7:C15)*10",
            "=SUM(G7:G15)/SUM(C7:C15)*10",
            "=SUM(F7:F15)",
            "=SUM(G7:G15)",
            "=SUM(H7:H15)",
            None,
            None,
            "=SUM(K7:K15)",
            "=SUM(L7:L15)",
            "=SUM(M7:M15)",
        ],
        [None, None, "0.0", "0.000", "0.000", "0.00", "0.00", "0.00", None, None, "0.00", "0.00", "0.00"],
        bold=True,
        fill=FILL_TOT,
        border=B_TOT,
    )

    ws2["A19"] = "Stream 1 Estimator Family Comparison (All 4 Valid Deconvolution Specifications, SGD M)"
    ws2["A19"].font = F_SEC
    _apply_header(ws2, 20, ["Estimator Specification"] + corrs, align_left_cols=1)
    for k_i, (vname, vmap) in enumerate(s1["variants"].items(), 21):
        _write_row(
            ws2,
            k_i,
            [vname] + [vmap[c] for c in corrs],
            [None] + ["0.00"] * len(corrs),
            bold=(k_i == 21),
            fill=FILL_ZEBRA if k_i % 2 == 0 else None,
            left_cols=1,
        )

    _set_widths(ws2, [16, 31, 14, 14, 15, 15, 16, 16, 12, 12, 15, 15, 14])
    ws2.freeze_panes = "C7"
    _page_setup(ws2, landscape=True)

    # =========================================================================
    # TAB 3: Velocity_and_Batch_Splits (Stream 2 full backup)
    # =========================================================================
    ws3 = wb.create_sheet("Velocity_and_Batch_Splits")
    ws3["A1"] = "Stream 2 Backup: Single-Transfer Velocity Saturation and Post-Plateau Sub-Threshold Batch Splits"
    ws3["A1"].font = F_TITLE
    ws3["A2"] = (
        f"Closed 2025-2027 archives: primary single-transfer 2025-26 -> 2027 OOS R^2 = {p2['prim_oos_r2']:.4f}; "
        f"batch ledger {p2['benign_erp_share_pct']:.2f}% benign commercial ERP splits (raw batch-vs-k r = {p2['raw_batch_k_r']:.4f}); "
        f"profile-MSE plateau hinge k_0 = {p2['k0_hat']:.2f}."
    )
    ws3["A2"].font = F_SUB

    ws3["A4"] = "Estimated Plateau Hinge k_0:"
    ws3["A4"].font = F_BOLD
    ws3["C4"] = float(p2["k0_hat"])
    ws3["C4"].font = F_BOLD
    ws3["C4"].number_format = "0.00"

    headers3 = [
        "Corridor Code",
        "Functional Clearing Rail",
        "2028 Vol (SGD B)",
        "Scheduled k_2028",
        "Excess max(0,k-k0)",
        "Primary Vel Loss (M)",
        "Split Slope beta (bps/k)",
        "Post-Plateau Split (M)",
        "Total Stream 2 (SGD M)",
        "Band Low (M)",
        "Band High (M)",
        "Direct Exp (M)",
        "Rigorous PWL (M)",
        "Linear-k OFS (M)",
    ]
    _apply_header(ws3, 6, headers3, align_left_cols=2)
    for idx, cid in enumerate(corrs):
        r = 7 + idx
        co = C_OUT[cid]
        is_gr = cid in s2["graded_corridors"]
        vals = [
            cid,
            co["corridor_name"],
            co["vol_2028_sgd_b"],
            co["k_2028"],
            f"=MAX(0,D{r}-$C$4)",
            co["stream2_primary_sgd_m"],
            float(p2["beta_hat_bps"][cid]),
            f"=C{r}*G{r}*E{r}*0.1",
            f"=F{r}+H{r}",
            co["stream2_band"][0],
            co["stream2_band"][1],
            s2["direct"][cid],
            s2["rigorous"][cid],
            s2["ofs"][cid],
        ]
        fmts = [None, None, "0.0", "0.0", "0.00", "0.00", "0.000", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        _write_row(ws3, r, vals, fmts, bold=is_gr, fill=FILL_TOT if is_gr else (FILL_ZEBRA if idx % 2 == 1 else None))

    _write_row(
        ws3,
        16,
        [
            "TOTAL",
            "All Nine Corridors (Stream 2)",
            "=SUM(C7:C15)",
            "=AVERAGE(D7:D15)",
            "=AVERAGE(E7:E15)",
            "=SUM(F7:F15)",
            "=AVERAGE(G7:G15)",
            "=SUM(H7:H15)",
            "=SUM(I7:I15)",
            None,
            None,
            "=SUM(L7:L15)",
            "=SUM(M7:M15)",
            "=SUM(N7:N15)",
        ],
        [None, None, "0.0", "0.00", "0.00", "0.00", "0.000", "0.00", "0.00", None, None, "0.00", "0.00", "0.00"],
        bold=True,
        fill=FILL_TOT,
        border=B_TOT,
    )

    ws3["A19"] = "Stream 2 Estimator Family Comparison (All 4 Valid Primary + Post-Plateau Specifications, SGD M)"
    ws3["A19"].font = F_SEC
    _apply_header(ws3, 20, ["Estimator Specification"] + corrs, align_left_cols=1)
    for k_i, (vname, vmap) in enumerate(s2["variants"].items(), 21):
        _write_row(
            ws3,
            k_i,
            [vname] + [vmap[c] for c in corrs],
            [None] + ["0.00"] * len(corrs),
            bold=(k_i == 21),
            fill=FILL_ZEBRA if k_i % 2 == 0 else None,
            left_cols=1,
        )

    _set_widths(ws3, [16, 31, 14, 14, 15, 16, 17, 16, 16, 12, 12, 13, 14, 14])
    ws3.freeze_panes = "C7"
    _page_setup(ws3, landscape=True)

    # =========================================================================
    # TAB 4: Treasury_FIDO2_Renewal (Stream 3 full backup)
    # =========================================================================
    ws4 = wb.create_sheet("Treasury_FIDO2_Renewal")
    ws4["A1"] = "Stream 3 Backup: Corporate Treasury Credential Staggered FIDO2 Renewal Roll-Forward"
    ws4["A1"].font = F_TITLE
    ws4["A2"] = (
        f"Uniform FIDO2 relative risk RR = {p3['rr_hat']:.4f} ({p3['fido2_reduction_pct']:.1f}% reduction); "
        f"2027-H1 -> 2027-H2 linear rollout CV MAE = {p3['s3_rollout_cv_mae_pp']:.2f} pp; "
        f"Enterprise HSM grace = {p3['p_grace_ent_pct']:.1f}% (mean {p3['d_grace_mean_ent_mo']:.1f} mo) vs "
        f"Standard Token {p3['p_grace_std_pct']:.1f}% ({p3['d_grace_mean_std_mo']:.1f} mo), early hazard "
        f"{p3['h_early_std_pct']:.2f}%/mo vs {p3['h_early_ent_pct']:.2f}%/mo."
    )
    ws4["A2"].font = F_SUB

    ws4["A4"] = "Pooled FIDO2 Relative Risk (RR):"
    ws4["A4"].font = F_BOLD
    ws4["C4"] = float(p3["rr_hat"])
    ws4["C4"].font = F_BOLD
    ws4["C4"].number_format = "0.0000"

    headers4 = [
        "Corridor Code",
        "Functional Clearing Rail",
        "Full-Legacy L_max (M)",
        "Dec-27 Legacy Share",
        "2028 Avg Legacy Share",
        "Effective Risk Mult",
        "Total Stream 3 (SGD M)",
        "Band Low (M)",
        "Band High (M)",
        "Linear 2027 (M)",
        "NLS Logistic (M)",
        "Nominal-Exp OFS (M)",
    ]
    _apply_header(ws4, 6, headers4, align_left_cols=2)
    for idx, cid in enumerate(corrs):
        r = 7 + idx
        co = C_OUT[cid]
        is_gr = cid in s3["graded_corridors"]
        vals = [
            cid,
            co["corridor_name"],
            co["stream3_lmax_sgd_m"],
            co["stream3_u_dec27_pct"] / 100.0,
            co["stream3_u_2028_pct"] / 100.0,
            f"=$C$4+(1-$C$4)*E{r}",
            f"=C{r}*F{r}",
            co["stream3_band"][0],
            co["stream3_band"][1],
            s3["direct"][cid],
            s3["rigorous"][cid],
            s3["ofs"][cid],
        ]
        fmts = [None, None, "0.00", "0.0%", "0.0%", "0.000", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        _write_row(ws4, r, vals, fmts, bold=is_gr, fill=FILL_TOT if is_gr else (FILL_ZEBRA if idx % 2 == 1 else None))

    _write_row(
        ws4,
        16,
        [
            "TOTAL",
            "All Nine Corridors (Stream 3)",
            "=SUM(C7:C15)",
            "=AVERAGE(D7:D15)",
            "=AVERAGE(E7:E15)",
            "=SUM(G7:G15)/SUM(C7:C15)",
            "=SUM(G7:G15)",
            None,
            None,
            "=SUM(J7:J15)",
            "=SUM(K7:K15)",
            "=SUM(L7:L15)",
        ],
        [None, None, "0.00", "0.0%", "0.0%", "0.000", "0.00", None, None, "0.00", "0.00", "0.00"],
        bold=True,
        fill=FILL_TOT,
        border=B_TOT,
    )

    ws4["A19"] = "Stream 3 Estimator Family Comparison (All 4 Valid Credential Renewal Specifications, SGD M)"
    ws4["A19"].font = F_SEC
    _apply_header(ws4, 20, ["Estimator Specification"] + corrs, align_left_cols=1)
    for k_i, (vname, vmap) in enumerate(s3["variants"].items(), 21):
        _write_row(
            ws4,
            k_i,
            [vname] + [vmap[c] for c in corrs],
            [None] + ["0.00"] * len(corrs),
            bold=(k_i == 21),
            fill=FILL_ZEBRA if k_i % 2 == 0 else None,
            left_cols=1,
        )

    _set_widths(ws4, [16, 31, 17, 16, 17, 16, 17, 12, 12, 14, 14, 16])
    ws4.freeze_panes = "C7"
    _page_setup(ws4, landscape=True)

    # =========================================================================
    # TAB 5: Archive_Diagnostics (Closed 2025-2027 falsification checks F1-F3)
    # =========================================================================
    ws5 = wb.create_sheet("Archive_Diagnostics")
    ws5["A1"] = "Closed 2025-2027 Historical Archive Diagnostic Verification (F1, F2, F3)"
    ws5["A1"].font = F_TITLE
    ws5["A2"] = (
        "Strictly archive-only checks (zero 2028 observation); Composite = |F1-F1_obs|/max(0.05,|F1_obs|/30) "
        "+ |F2-F2_obs|/max(0.05,|F2_obs|/30) + |F3-F3_obs|/max(1.0,|F3_obs|/30)."
    )
    ws5["A2"].font = F_SUB

    headers5 = [
        "Diagnostic ID",
        "Historical Archive Observable",
        "Unit",
        "Observed Archive",
        "Golden Spec",
        "Direct / Rigorous",
        "One-Fact Shortcut",
        "Scale Norm",
        "Golden Norm Err",
        "Direct Norm Err",
        "OFS Norm Err",
    ]
    _apply_header(ws5, 5, headers5, align_left_cols=3)

    s1_sc = max(0.05, abs(fal["f1_obs_bps"]) / 30.0)
    s2_sc = max(0.05, abs(fal["f2_obs_bps_per_k"]) / 30.0)
    s3_sc = max(1.0, abs(fal["f3_obs_pp"]) / 30.0)

    diag_rows = [
        (
            "F1",
            "Top-vs-bottom quartile (B2B_API + TRADE_REM) routing-share aged Nostro write-off contrast (POOL_XBORDER & POOL_CORP_API)",
            "bps",
            fal["f1_obs_bps"],
            fal["f1_gold_bps"],
            fal["f1_direct_bps"],
            fal["f1_ofs_bps"],
            round(s1_sc, 5),
        ),
        (
            "F2",
            "Mean ERP-stripped post-plateau (k > 5.0) minus pre-plateau (k <= 5.0) sub-threshold batch-split slope kink across 9 corridors",
            "bps / unit k",
            fal["f2_obs_bps_per_k"],
            fal["f2_gold_bps_per_k"],
            fal["f2_direct_bps_per_k"],
            fal["f2_ofs_bps_per_k"],
            round(s2_sc, 5),
        ),
        (
            "F3",
            "Settled 2025-2026 Enterprise HSM minus Standard Token 6-month post-expiry active-legacy retention gap",
            "pp",
            fal["f3_obs_pp"],
            fal["f3_gold_pp"],
            fal["f3_direct_pp"],
            fal["f3_ofs_pp"],
            round(s3_sc, 5),
        ),
    ]
    for idx_d, (did, desc, unit, obs, g_v, d_v, o_v, sc) in enumerate(diag_rows):
        r = 6 + idx_d
        vals = [
            did, desc, unit, obs, g_v, d_v, o_v, sc,
            f"=ABS(E{r}-D{r})/H{r}",
            f"=ABS(F{r}-D{r})/H{r}",
            f"=ABS(G{r}-D{r})/H{r}",
        ]
        fmts = [None, None, None, "0.000", "0.000", "0.000", "0.000", "0.0000", "0.00", "0.00", "0.00"]
        _write_row(ws5, r, vals, fmts, fill=FILL_ZEBRA if idx_d % 2 == 1 else None, left_cols=3)

    _write_row(
        ws5,
        9,
        [
            "COMPOSITE",
            "Sum of Normalized Closed-Archive Diagnostic Discrepancies (F1 + F2 + F3)",
            "index",
            0.0,
            None,
            None,
            None,
            None,
            "=SUM(I6:I8)",
            "=SUM(J6:J8)",
            "=SUM(K6:K8)",
        ],
        [None, None, None, "0.00", None, None, None, None, "0.00", "0.00", "0.00"],
        bold=True,
        fill=FILL_TOT,
        border=B_TOT,
        left_cols=3,
    )

    # Compact chart data table for Composite Archive Discrepancy Comparison (rows 12..16)
    ws5["A12"] = "Composite Discrepancy by Modelling Route (Lower = Closer to Closed 2025-2027 Records)"
    ws5["A12"].font = F_SEC
    _apply_header(ws5, 13, ["Modelling Route", "Composite Archive Error"], align_left_cols=1)
    _write_row(ws5, 14, ["Golden Specification", "=I9"], [None, "0.00"], bold=True, fill=FILL_SAFE, left_cols=1)
    _write_row(ws5, 15, ["One-Fact Shortcuts (Pro-Rata / Linear-k / Nominal Expiry)", "=K9"], [None, "0.00"], fill=FILL_ZEBRA, left_cols=1)
    _write_row(ws5, 16, ["Direct / Rigorous Standard Path (Benchmark / PWL / Logistic)", "=J9"], [None, "0.00"], fill=FILL_BREACH, left_cols=1)

    ch2 = BarChart()
    ch2.type = "bar"
    ch2.style = 11
    ch2.title = "Closed-Archive Diagnostic Error: Golden vs Alternative Routes (2025-2027 Records)"
    ch2.x_axis.title = "Composite Discrepancy Index (0 = Exact Match)"
    ch2.add_data(Reference(ws5, min_col=2, min_row=13, max_row=16), titles_from_data=True)
    ch2.set_categories(Reference(ws5, min_col=1, min_row=14, max_row=16))
    ch2.width = 22
    ch2.height = 9.5
    ws5.add_chart(ch2, "A18")

    _set_widths(ws5, [14, 52, 12, 14, 13, 15, 15, 11, 14, 14, 13])
    ws5.freeze_panes = "A6"
    _page_setup(ws5, landscape=True)

    # =========================================================================
    # TAB 6: Estimator_Sensitivity (64 Cartesian + 6 Forcing + Counterfactual Routes)
    # =========================================================================
    ws6 = wb.create_sheet("Estimator_Sensitivity")
    ws6["A1"] = "Estimator Sensitivity Matrix (64 Valid Specifications), +/-20% Forcing, and Set-Aside Routes"
    ws6["A1"].font = F_TITLE
    ws6["A2"] = (
        f"All {cart['n_variants']}/{cart['n_variants']} valid specification combinations designate the identical "
        "4-corridor escrow set (B2B_API, FAST_CORP, GIG_PAY, TRADE_REM) with 0 flips."
    )
    ws6["A2"].font = F_SUB

    ws6["A4"] = "64-Variant Cartesian Sensitivity (Combined Projected 2028 SGD M)"
    ws6["A4"].font = F_SEC
    _apply_header(
        ws6,
        5,
        ["Var ID", "Stream 1 Spec", "Stream 2 Spec", "Stream 3 Spec"] + corrs + ["Count >= 20M", "Set Parity"],
        align_left_cols=4,
    )
    for idx_c, row_c in enumerate(cart["rows"]):
        rc = 6 + idx_c
        vals = (
            [row_c["id"], row_c["s1_spec"][:34], row_c["s2_spec"][:34], row_c["s3_spec"][:34]]
            + [row_c["totals"][c] for c in corrs]
            + [
                f'=COUNTIF(E{rc}:M{rc},">=20")',
                f'=IF(AND(E{rc}>=20,G{rc}>=20,H{rc}>=20,L{rc}>=20,N{rc}=4),"EXACT_4","DIFF")',
            ]
        )
        _write_row(
            ws6,
            rc,
            vals,
            [None, None, None, None] + ["0.00"] * 9 + ["0", None],
            fill=FILL_ZEBRA if idx_c % 2 == 1 else None,
            left_cols=4,
        )

    # +/-20% Structural Parameter Forcing Perturbations (rows 72..79)
    ws6["A72"] = "Structural Parameter Forcing Perturbations (+/-20% on theta, beta, p_grace; Combined 2028 SGD M)"
    ws6["A72"].font = F_SEC
    _apply_header(ws6, 73, ["Perturbation"] + corrs + ["Count >= 20M", "Set Parity"], align_left_cols=1)
    for idx_p, p_row in enumerate(figs["forcing"]["perturbations"]):
        rp = 74 + idx_p
        vals = (
            [p_row["input"]]
            + [p_row["totals"][c] for c in corrs]
            + [
                f'=COUNTIF(B{rp}:J{rp},">=20")',
                f'=IF(AND(B{rp}>=20,D{rp}>=20,E{rp}>=20,I{rp}>=20,K{rp}=4),"EXACT_4","DIFF")',
            ]
        )
        _write_row(ws6, rp, vals, [None] + ["0.00"] * 9 + ["0", None], fill=FILL_ZEBRA if idx_p % 2 == 1 else None, left_cols=1)

    # Set-Aside & Counterfactual Routes Comparison (rows 82..100)
    ws6["A82"] = "Set-Aside Shortcuts and Counterfactual Route Comparisons (Combined 2028 SGD M)"
    ws6["A82"].font = F_SEC
    _apply_header(ws6, 83, ["Route Description"] + corrs + ["Count >= 20M", "Designated Corridors"], align_left_cols=1)
    route_display = [
        ("Golden (Deconvolution + ERP-stripped hinge + FIDO2 renewal survival)", "golden"),
        ("Rigorous Standard (Consortium blend + 4-knot PWL + NLS logistic FIDO2)", "rigorous"),
        ("Direct / Reflex (Formal disputes + exp primary + linear 2027 FIDO2)", "reflex"),
        ("Drop Stream 1 deconvolution alone (formal disputes only)", "drop_S1"),
        ("Drop Stream 2 batch-split hinge alone (primary velocity only)", "drop_S2"),
        ("Drop Stream 3 renewal roll-forward alone (linear 2027 FIDO2 trend)", "drop_S3"),
        ("Drop Stream 1 + Stream 2 together", "drop_S1_S2"),
        ("Drop Stream 1 + Stream 3 together", "drop_S1_S3"),
        ("Drop Stream 2 + Stream 3 together", "drop_S2_S3"),
        ("Fix Stream 1 alone on reflex route", "fix_S1_alone"),
        ("Fix Stream 2 alone on reflex route", "fix_S2_alone"),
        ("Fix Stream 3 alone on reflex route", "fix_S3_alone"),
        ("Stream 1 one-fact shortcut (pro-rata Nostro pool volume allocation)", "ofs_S1"),
        ("Stream 2 one-fact shortcut (pooled linear k slope, no plateau hinge)", "ofs_S2"),
        ("Stream 3 one-fact shortcut (deterministic nominal-expiry roll-forward)", "ofs_S3"),
        ("Cutoff route (high-rate pool + k>=7.5 step + tier-pooled grace)", "cutoff"),
        ("Generous over-correction (unstripped float + raw batch + frozen Dec-27)", "generous"),
        ("Hedge blend (80% direct + 20% one-fact shortcuts)", "hedge"),
    ]
    for idx_r, (rlbl, rkey) in enumerate(route_display):
        rr = 84 + idx_r
        rmap = rts[rkey]["totals"]
        dstr = ", ".join(rts[rkey]["designated"]) if rts[rkey]["designated"] else "(none)"
        vals = [rlbl] + [rmap[c] for c in corrs] + [f'=COUNTIF(B{rr}:J{rr},">=20")', dstr]
        _write_row(
            ws6,
            rr,
            vals,
            [None] + ["0.00"] * 9 + ["0", None],
            bold=(idx_r == 0),
            fill=FILL_SAFE if idx_r == 0 else (FILL_ZEBRA if idx_r % 2 == 1 else None),
            left_cols=1,
        )
        ws6.cell(rr, 12).alignment = Alignment(horizontal="left", vertical="center")

    _set_widths(ws6, [10, 34, 34, 34] + [11.5] * 9 + [13, 34])
    ws6.freeze_panes = "E6"
    _page_setup(ws6, landscape=True)

    # =========================================================================
    # TAB 7: Directive_Notes (honest pack-only governance & hygiene reconciliation)
    # =========================================================================
    ws7 = wb.create_sheet("Directive_Notes")
    ws7["A1"] = "Straits Interbank Clearing Pte. Ltd. - Governance Scope, Hygiene Reconciliation, and Conventions"
    ws7["A1"].font = F_TITLE
    ws7["A2"] = f"Prepared under Board Risk Escrow Directive {WD.DIRECTIVE_ID} from closed records through {WD.AS_OF}."
    ws7["A2"].font = F_SUB

    _apply_header(ws7, 4, ["Governance / Audit Item", "Verified Reconciliation and Basis"], align_left_cols=2)
    notes_rows = [
        ("Directive Authority", f"Board Risk Escrow Directive {WD.DIRECTIVE_ID}, issued 16 December 2027 by {WD.PEOPLE['chair']} (Chair) and {WD.PEOPLE['cro']} (CRO)."),
        ("Assessment Window", "Calendar year 2028 (1 January 2028 through 31 December 2028), estimated from closed 1 January 2025 through 31 December 2027 records."),
        ("Designation Threshold", "Uncapped additive threshold TotalLoss_2028 = Stream 1 + Stream 2 + Stream 3 >= SGD 20.00 M; unrounded totals govern comparison."),
        ("Dispute & Nostro Hygiene", f"dispute_chargeback_ledger: {hyg['disputes_raw']:,} raw -> {hyg['disputes_dups']:,} duplicate IDs and {hyg['disputes_excluded']:,} inactive/cancelled/sandbox excluded -> {hyg['disputes_active']:,} active rows. nostro_settlement_suspense: {hyg['nostro_raw']:,} raw -> {hyg['nostro_dups']:,} duplicates and {hyg['nostro_excluded']:,} cancelled/sandbox excluded -> {hyg['nostro_float_rows']:,} benign T+1..T+3 float rows (max net err {hyg['nostro_max_float_net_err']:.6f}) and {hyg['nostro_aged_rows']:,} aged write-down rows."),
        ("Velocity & Batch Hygiene", f"velocity_rule_anomaly_panel: {hyg['velocity_raw']:,} raw -> {hyg['velocity_dups']:,} duplicates and {hyg['velocity_excluded']:,} cancelled/sandbox excluded -> {hyg['velocity_active']:,} active rows. batch_subaccount_settlement: {hyg['batch_raw']:,} raw -> {hyg['batch_dups']:,} duplicates and {hyg['batch_excluded']:,} cancelled/sandbox excluded -> {hyg['batch_active']:,} settled batch submissions."),
        ("Credential Registry Hygiene", f"corp_credential_renewal_registry: {hyg['registry_raw']:,} raw -> {hyg['registry_dups']:,} duplicates and {hyg['registry_excluded']:,} pre-2025/cancelled/sandbox excluded -> {hyg['registry_in_scope']:,} in-scope rows ({hyg['registry_active_accounts']:,} standing Dec-2027 accounts closing onto corp_treasury_ato_monthly exposure shares within {hyg['sf8_exposure_closure_max_err']:.6f})."),
        ("Cross-Ledger Volume Closure", f"Dispute ledger vs clearing pool mix max monthly diff = {hyg['vol_pool_closure_max_err']:.6f} SGD B; dispute ledger vs velocity panel max monthly diff = {hyg['vol_dispute_vs_velocity_max_err']:.6f} SGD B."),
        ("Excluded Non-Anomaly Files", "marina_bay_datacentre_leases_2027.csv and mas_liquidity_facility_fees_2027.csv excluded as routine operating overheads per Directive Section 1.4."),
        ("Band & Display Precision", "All SGD M figures displayed to 2 decimals; admissible stream bands span at least +/-3% or 1.25x valid-variant spread, rounded outward (floored low, ceiled high)."),
    ]
    for i, (k, v) in enumerate(notes_rows, 5):
        _write_row(ws7, i, [k, v], [None, None], fill=FILL_ZEBRA if i % 2 == 0 else None, left_cols=2)
    _set_widths(ws7, [28, 114])
    ws7.freeze_panes = "A5"
    _page_setup(ws7, landscape=True)

    out_path = os.path.join(GOLD_DIR, WD.GOLDEN_XLSX)
    wb.save(out_path)
    # Recalculate and inject exact LibreOffice Calc cached values BEFORE Excel OOXML normalization
    n_cached = D.inject_calc_cached_values(out_path)
    created_iso, modified_iso = WD.GOLDEN_XLSX_STAMPS
    postprocess.normalize_ooxml(
        out_path,
        WD.PEOPLE["analyst"],
        WD.PEOPLE["analyst"],
        created_iso,
        modified_iso,
        title="Straits Interbank Clearing 2028 Mandatory Remediation Escrow Audit",
        excel=True,
        company=WD.ORG,
    )
    return out_path, n_cached


# =============================================================================
# GOLDEN WORD MEMO (straits_board_remediation_memo_2028.docx)
# =============================================================================
def _set_cell_shading(cell, hex_color):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcpr.append(shd)


def _set_cell_borders(cell, top=None, bottom="CBD5E1", left=None, right=None):
    tcpr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side, col in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        el = OxmlElement(f"w:{side}")
        if col:
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "6" if side in ("top", "bottom") else "4")
            el.set(qn("w:color"), col)
        else:
            el.set(qn("w:val"), "none")
        tcBorders.append(el)
    tcpr.append(tcBorders)


def _set_cell_width_twips(cell, inches_w):
    twips = int(round(inches_w * 1440))
    tcpr = cell._tc.get_or_add_tcPr()
    for existing in tcpr.findall(qn("w:tcW")):
        tcpr.remove(existing)
    tcw = OxmlElement("w:tcW")
    tcw.set(qn("w:w"), str(twips))
    tcw.set(qn("w:type"), "dxa")
    tcpr.append(tcw)


def _add_page_number_footer(section, footer_text):
    fp = section.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r1 = fp.add_run(footer_text + "   |   Page ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(8.5)
    r1.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    r_fld = fp.add_run()
    for kind, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if kind:
            f = OxmlElement("w:fldChar")
            f.set(qn("w:fldCharType"), kind)
            r_fld._r.append(f)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = txt
            r_fld._r.append(it)
    r_fld.font.name = "Times New Roman"
    r_fld.font.size = Pt(8.5)
    r_fld.font.color.rgb = RGBColor(0x55, 0x55, 0x55)


def write_docx(figs):
    """Build task38/golden/straits_board_remediation_memo_2028.docx cleanly in Times New Roman
    (matching installed LiberationSerif metrics for postprocess.normalize_docx), with zero Word
    numPr styles, zero em dashes, zero AI-isms, and 100% figures.json parity.
    """
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)    # A4 width
    sec.page_height = Inches(11.69)  # A4 height
    sec.left_margin = Inches(0.85)
    sec.right_margin = Inches(0.85)
    sec.top_margin = Inches(0.80)
    sec.bottom_margin = Inches(0.80)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10.0)
    normal.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.15

    _add_page_number_footer(
        sec,
        f"{WD.ORG} | Board Risk Remediation Memorandum ({WD.DIRECTIVE_ID}) | MAS Filing",
    )

    def add_p(text, bold=False, italic=False, size=10.0, color=None, before=0, after=5, align=WD_ALIGN_PARAGRAPH.LEFT):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        if color is not None:
            r.font.color.rgb = color
        return p

    def add_h(text):
        return add_p(text, bold=True, size=11.5, color=RGBColor(0x1B, 0x36, 0x5D), before=10, after=4)

    def add_styled_table(headers, rows_data, col_widths, right_from=2, highlight_rows=None):
        highlight_rows = highlight_rows or {}
        tbl = doc.add_table(rows=1 + len(rows_data), cols=len(headers))
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        tblpr = tbl._tbl.tblPr
        lay = OxmlElement("w:tblLayout")
        lay.set(qn("w:type"), "fixed")
        tblpr.append(lay)
        for j, gc in enumerate(tbl._tbl.tblGrid.findall(qn("w:gridCol"))):
            if j < len(col_widths):
                gc.set(qn("w:w"), str(int(round(col_widths[j] * 1440))))
        # Header row
        trpr0 = tbl.rows[0]._tr.get_or_add_trPr()
        trpr0.append(OxmlElement("w:cantSplit"))
        trpr0.append(OxmlElement("w:tblHeader"))
        for j, h in enumerate(headers):
            cell = tbl.cell(0, j)
            _set_cell_width_twips(cell, col_widths[j])
            _set_cell_shading(cell, NAVY)
            _set_cell_borders(cell, top=NAVY, bottom=NAVY)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j >= right_from else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(h)
            r.font.name = "Times New Roman"
            r.font.size = Pt(8.5)
            r.font.bold = True
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        # Body rows
        for i, rvals in enumerate(rows_data, 1):
            trpri = tbl.rows[i]._tr.get_or_add_trPr()
            trpri.append(OxmlElement("w:cantSplit"))
            bg = highlight_rows.get(i - 1, MUTED_BG if i % 2 == 0 else None)
            is_tot = (i - 1) in highlight_rows and highlight_rows[i - 1] == LIGHT_BG
            for j, v in enumerate(rvals):
                cell = tbl.cell(i, j)
                _set_cell_width_twips(cell, col_widths[j])
                if bg:
                    _set_cell_shading(cell, bg)
                _set_cell_borders(cell, top=NAVY if is_tot else None, bottom=NAVY if is_tot else BORDER_CLR)
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j >= right_from else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                r = p.add_run(str(v))
                r.font.name = "Times New Roman"
                r.font.size = Pt(8.5)
                r.font.bold = is_tot or (bg == RED_BG and j in (0, len(headers) - 1))
                if bg == RED_BG and j == len(headers) - 1:
                    r.font.color.rgb = RGBColor(0x9B, 0x1C, 0x1C)
                else:
                    r.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)
        return tbl

    C_OUT = figs["corridors"]
    s1, s2, s3 = figs["step1"], figs["step2"], figs["step3"]
    p1, p2, p3 = s1["params"], s2["params"], s3["params"]
    fal = figs["falsification"]
    cart = figs["cartesian"]
    hyg = figs["hygiene"]
    rts = figs["routes"]
    tsum = figs["totals_summary"]

    # Masthead & Memo Identifying Block
    add_p("STRAITS INTERBANK CLEARING PTE. LTD. | MARINA BAY, SINGAPORE", bold=True, size=9.0, color=RGBColor(0x1B, 0x36, 0x5D), after=2)
    add_p("BOARD RISK REMEDIATION MEMORANDUM", bold=True, size=14.0, color=RGBColor(0x11, 0x18, 0x27), after=6)

    meta_rows = [
        ["TO:", "Payments Surveillance Department, Monetary Authority of Singapore (MAS); Board Risk Committee"],
        ["FROM:", f"{WD.PEOPLE['cro']} (Chief Risk Officer) and {WD.PEOPLE['analyst']} (Head of Payment Risk Analytics)"],
        ["APPROVED BY:", f"{WD.PEOPLE['chair']} (Chair, Board Risk Committee)"],
        ["DATE:", "5 January 2028 (Archive Cutoff: 31 December 2027)"],
        ["DIRECTIVE REF:", f"{WD.DIRECTIVE_ID} (2028 Mandatory Remediation Escrow Designation)"],
        ["SUBJECT:", "Designation of Four Active Payment Corridors Breaching the SGD 20.00 M 2028 Escrow Threshold"],
    ]
    tbl_meta = doc.add_table(rows=len(meta_rows), cols=2)
    tbl_meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_meta.autofit = False
    for i, (k, v) in enumerate(meta_rows):
        c0, c1 = tbl_meta.cell(i, 0), tbl_meta.cell(i, 1)
        _set_cell_width_twips(c0, 1.35)
        _set_cell_width_twips(c1, 5.22)
        _set_cell_borders(c0, bottom=BORDER_CLR if i < len(meta_rows) - 1 else NAVY)
        _set_cell_borders(c1, bottom=BORDER_CLR if i < len(meta_rows) - 1 else NAVY)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_before = Pt(1.5)
        p0.paragraph_format.space_after = Pt(1.5)
        r0 = p0.add_run(k)
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(9.0)
        r0.font.bold = True
        r0.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        p1_c = c1.paragraphs[0]
        p1_c.paragraph_format.space_before = Pt(1.5)
        p1_c.paragraph_format.space_after = Pt(1.5)
        r1 = p1_c.add_run(v)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(9.0)
        r1.font.bold = (i == len(meta_rows) - 1)

    # Section 1: Supervisory Determination
    add_h("1. Supervisory Determination")
    add_p(
        f"Under Board Risk Escrow Directive {WD.DIRECTIVE_ID}, Straits Interbank Clearing Pte. Ltd. designates "
        "B2B_API, FAST_CORP, GIG_PAY, and TRADE_REM into 2028 Mandatory Remediation Escrow, while keeping "
        "ECOM_CARD, LUX_ACQ, PAYNOW_RET, SGQR_MERCH, and TREAS_SWEEP on routine surveillance. "
        f"Across closed 2025 through 2027 clearing records evaluated against the uncapped SGD {C.ESCROW_THRESHOLD:.2f} M "
        "annual unauthorized anomaly loss threshold, the four designated corridors project combined 2028 losses "
        f"of SGD {tsum['designated_4_combined_sgd_m']:.2f} M (ranging from FAST_CORP at SGD {C_OUT['FAST_CORP']['total_sgd_m']:.2f} M "
        f"to B2B_API at SGD {C_OUT['B2B_API']['total_sgd_m']:.2f} M), whereas the five routine-surveillance corridors "
        f"project SGD {tsum['safe_5_combined_sgd_m']:.2f} M in aggregate (peaking at TREAS_SWEEP at SGD {C_OUT['TREAS_SWEEP']['total_sgd_m']:.2f} M, "
        f"SGD {abs(C_OUT['TREAS_SWEEP']['margin_vs_threshold_sgd_m']):.2f} M below the line). "
        f"All nine corridors sum to SGD {tsum['all_9_combined_sgd_m']:.2f} M across the three disjoint loss streams."
    )

    t1_headers = ["Corridor", "2028 Vol (B)", "Stream 1 (M)", "Stream 2 (M)", "Stream 3 (M)", "Total (M)", "Status"]
    t1_rows = []
    t1_hl = {}
    for idx, cid in enumerate(C.CORRIDORS):
        co = C_OUT[cid]
        t1_rows.append([
            cid,
            f"{co['vol_2028_sgd_b']:.1f}",
            f"{co['stream1_sgd_m']:.2f}",
            f"{co['stream2_sgd_m']:.2f}",
            f"{co['stream3_sgd_m']:.2f}",
            f"{co['total_sgd_m']:.2f}",
            "Escrow" if co["breaches_threshold"] else "Surveillance",
        ])
        if co["breaches_threshold"]:
            t1_hl[idx] = RED_BG
    t1_rows.append([
        "Total (9)",
        f"{float(C.VOL_2028_B.sum()):.1f}",
        f"{tsum['all_9_stream1_sgd_m']:.2f}",
        f"{tsum['all_9_stream2_sgd_m']:.2f}",
        f"{tsum['all_9_stream3_sgd_m']:.2f}",
        f"{tsum['all_9_combined_sgd_m']:.2f}",
        f"{figs['n_designated']} Designated",
    ])
    t1_hl[len(C.CORRIDORS)] = LIGHT_BG
    add_styled_table(t1_headers, t1_rows, [1.15, 0.78, 0.88, 0.88, 0.88, 0.82, 1.18], right_from=1, highlight_rows=t1_hl)
    add_p(
        f"Source: {WD.GOLDEN_XLSX} (Escrow_Determination tab), estimated from closed 2025-2027 Straits Interbank "
        "Clearing operational ledgers under 2028 scheduled volumes and velocity settings. Unrounded SGD M totals "
        "govern threshold comparison against SGD 20.00 M; display values rounded to two decimal places.",
        italic=True,
        size=8.3,
        color=RGBColor(0x4B, 0x55, 0x63),
        before=2,
        after=6,
    )

    # Section 2: Evidence by Disjoint Anomaly Channel
    add_h("2. Evidence Across the Three Unauthorized Anomaly Channels")

    add_p(
        "Stream 1: Formal Disputes and Off-Rail Nostro Settlement Write-Offs. "
        f"Internal participant-bank formal disputes reconcile closely to the external Interbank Fraud Consortium "
        f"Benchmark (r = {p1['consortium_r']:.4f}, mean ratio {p1['consortium_mean_ratio']:.4f}), yet both sources "
        "record formal reporting-rail disputes only and omit bilateral off-rail anomaly write-downs commingled "
        "inside six multi-corridor Nostro settlement suspense pools. Self-clearing T+1 to T+3 clearing-holiday "
        f"float accounts for {p1['benign_float_share_pct']:.2f}% of gross suspense (SGD {p1['nostro_float_sgd_m']:,.2f} M "
        f"of SGD {p1['nostro_gross_suspense_sgd_m']:,.2f} M; {p1['benign_float_share_float_plus_net_pct']:.2f}% of "
        f"float plus net write-offs, zero net write-off), suppressing raw pool suspense rate correlation with pool "
        f"formal dispute rates to r = {p1['raw_suspense_r']:.4f}. Stripping benign float and solving unweighted "
        "rate-form OLS deconvolution (equivalently dollar-level WLS weighted by 1 / pool_vol^2) across dynamic pool "
        f"routing shares (condition number {p1['cond_X_share']:.2f}) recovers corridor off-rail rates from "
        f"{min(p1['theta_hat_bps'].values()):.3f} to {max(p1['theta_hat_bps'].values()):.3f} bps. "
        f"Projected 2028 Stream 1 losses reach SGD {C_OUT['TRADE_REM']['stream1_sgd_m']:.2f} M for TRADE_REM "
        f"(band {C_OUT['TRADE_REM']['stream1_band'][0]:.2f} to {C_OUT['TRADE_REM']['stream1_band'][1]:.2f} M) and "
        f"SGD {C_OUT['B2B_API']['stream1_sgd_m']:.2f} M for B2B_API "
        f"(band {C_OUT['B2B_API']['stream1_band'][0]:.2f} to {C_OUT['B2B_API']['stream1_band'][1]:.2f} M), "
        f"against SGD {C_OUT['PAYNOW_RET']['stream1_sgd_m']:.2f} M for PAYNOW_RET "
        f"(band {C_OUT['PAYNOW_RET']['stream1_band'][0]:.2f} to {C_OUT['PAYNOW_RET']['stream1_band'][1]:.2f} M) and "
        f"SGD {C_OUT['SGQR_MERCH']['stream1_sgd_m']:.2f} M for SGQR_MERCH "
        f"(band {C_OUT['SGQR_MERCH']['stream1_band'][0]:.2f} to {C_OUT['SGQR_MERCH']['stream1_band'][1]:.2f} M). "
        f"Relying on formal disputes alone understates TRADE_REM by SGD {p1['s1_worth_trade_rem']:.2f} M and B2B_API "
        f"by SGD {p1['s1_worth_b2b_api']:.2f} M, while pro-rata pool volume allocation falsely pushes TREAS_SWEEP "
        f"to SGD {rts['ofs_S1']['totals']['TREAS_SWEEP']:.2f} M."
    )

    add_p(
        "Stream 2: Velocity-Rule Evasion and Post-Plateau Sub-Threshold Batch Splits. "
        "Single-transfer velocity losses follow a tight diminishing-returns curve past rule intensity k = 5.0 "
        f"(2025-26 to 2027 held-out R^2 = {p2['prim_oos_r2']:.4f}), while scheduled 2028 rule tightening moves all "
        "nine corridors into k = 7.0 to 8.5. Past saturation, adversaries shift into sub-threshold split payouts "
        f"inside the daily batch settlement ledger, where {p2['benign_erp_share_pct']:.2f}% of gross flow is routine "
        "commercial ERP payroll and supplier batching concentrated on lower-k corporate corridors (keeping raw pooled "
        f"batch-vs-k correlation at r = {p2['raw_batch_k_r']:.4f}). Fitting a joint corridor-specific ERP-controlled "
        f"profile-MSE plateau hinge on monthly batch outflows identifies k_0 = {p2['k0_hat']:.2f} and corridor "
        f"displacement slopes from {min(p2['beta_hat_bps'].values()):.3f} to {max(p2['beta_hat_bps'].values()):.3f} "
        "bps per excess unit of k, excluding the pre-plateau commercial baseline intercept alpha_c (confirmed on "
        f"k <= 5.0 records where mean excess rate scales proportionally with ERP scale at r = {p2['pre_exc_erp_r']:.3f}, "
        f"p = {p2['pre_exc_erp_p']:.4f}, with {p2['daily_neg_diff_pre_pct']:.1f}% negative daily diffs on k <= 5.0 and "
        f"{p2['daily_neg_diff_all_pct']:.1f}% across all settled rows). "
        f"Projected 2028 Stream 2 losses reach SGD {C_OUT['GIG_PAY']['stream2_sgd_m']:.2f} M for GIG_PAY "
        f"(band {C_OUT['GIG_PAY']['stream2_band'][0]:.2f} to {C_OUT['GIG_PAY']['stream2_band'][1]:.2f} M) and "
        f"SGD {C_OUT['B2B_API']['stream2_sgd_m']:.2f} M for B2B_API "
        f"(band {C_OUT['B2B_API']['stream2_band'][0]:.2f} to {C_OUT['B2B_API']['stream2_band'][1]:.2f} M), "
        f"against SGD {C_OUT['TRADE_REM']['stream2_sgd_m']:.2f} M for TRADE_REM "
        f"(band {C_OUT['TRADE_REM']['stream2_band'][0]:.2f} to {C_OUT['TRADE_REM']['stream2_band'][1]:.2f} M) and "
        f"SGD {C_OUT['TREAS_SWEEP']['stream2_sgd_m']:.2f} M for TREAS_SWEEP "
        f"(band {C_OUT['TREAS_SWEEP']['stream2_band'][0]:.2f} to {C_OUT['TREAS_SWEEP']['stream2_band'][1]:.2f} M). "
        f"Fitting primary single-transfer curves alone omits SGD {p2['s2_worth_gig_pay']:.2f} M on GIG_PAY and "
        f"SGD {p2['s2_worth_b2b_api']:.2f} M on B2B_API; a pooled linear k slope without the plateau hinge drops "
        f"GIG_PAY to SGD {rts['ofs_S2']['totals']['GIG_PAY']:.2f} M."
    )

    add_p(
        "Stream 3: Corporate Treasury Account Takeover Under Staggered FIDO2 Renewal. "
        f"Across all nine corridors, FIDO2 hardware tokens reduce corporate ATO loss rates uniformly by "
        f"{p3['fido2_reduction_pct']:.1f}% (pooled volume-weighted relative risk RR = {p3['rr_hat']:.4f}), and 2027 "
        f"corridor adoption trends pass time-split cross-validation tightly (2027-H1 to 2027-H2 MAE = {p3['s3_rollout_cv_mae_pp']:.2f} pp). "
        "However, under the 1 January 2027 renewal-only policy, 2028 conversion diverges sharply from 2027 trend lines "
        "because credential expiry vintages and tier renewal behaviors differ across cohorts. Settled 2025-2026 "
        f"registry records establish that ENTERPRISE_HSM credentials defer renewal in {p3['p_grace_ent_pct']:.1f}% of "
        f"nominal expiries for a mean {p3['d_grace_mean_ent_mo']:.1f} months with {p3['h_early_ent_pct']:.2f}% monthly "
        f"off-cycle replacement, whereas STANDARD_TOKEN credentials defer in only {p3['p_grace_std_pct']:.1f}% of "
        f"expiries (mean {p3['d_grace_mean_std_mo']:.1f} months) and replace early at {p3['h_early_std_pct']:.2f}% per "
        "month. Rolling all 21,600 standing December 2027 accounts forward by exposure weight on the month-end snapshot "
        "basis matching the monthly ATO archive (closure within 5e-7; stationary 2027 FIDO2 rates) lifts FAST_CORP to "
        f"SGD {C_OUT['FAST_CORP']['stream3_sgd_m']:.2f} M "
        f"(band {C_OUT['FAST_CORP']['stream3_band'][0]:.2f} to {C_OUT['FAST_CORP']['stream3_band'][1]:.2f} M) due to "
        "Enterprise HSM grace deferrals while 2028-Q1 Standard Token expiry cliffs lower TREAS_SWEEP to "
        f"SGD {C_OUT['TREAS_SWEEP']['stream3_sgd_m']:.2f} M "
        f"(band {C_OUT['TREAS_SWEEP']['stream3_band'][0]:.2f} to {C_OUT['TREAS_SWEEP']['stream3_band'][1]:.2f} M), "
        f"TRADE_REM to SGD {C_OUT['TRADE_REM']['stream3_sgd_m']:.2f} M "
        f"(band {C_OUT['TRADE_REM']['stream3_band'][0]:.2f} to {C_OUT['TRADE_REM']['stream3_band'][1]:.2f} M), and "
        f"LUX_ACQ to SGD {C_OUT['LUX_ACQ']['stream3_sgd_m']:.2f} M "
        f"(band {C_OUT['LUX_ACQ']['stream3_band'][0]:.2f} to {C_OUT['LUX_ACQ']['stream3_band'][1]:.2f} M). "
        f"Linear or logistic trend extrapolation drops FAST_CORP to SGD {rts['drop_S3']['totals']['FAST_CORP']:.2f} M "
        f"while falsely pushing LUX_ACQ to SGD {rts['drop_S3']['totals']['LUX_ACQ']:.2f} M and TREAS_SWEEP to "
        f"SGD {rts['drop_S3']['totals']['TREAS_SWEEP']:.2f} M; deterministic nominal-expiry roll-forward without "
        f"grace deferrals drops FAST_CORP to SGD {rts['ofs_S3']['totals']['FAST_CORP']:.2f} M."
    )

    # Section 3: Archive Falsification & Estimator Stability
    add_h("3. Closed-Archive Diagnostic Verification and Sensitivity")
    add_p(
        "Three archive-only diagnostic tests evaluated strictly on closed 2025-2027 operational records confirm the "
        "three-channel specification and refute both the standard single-rail baseline and partial shortcuts. "
        "Combining F1, F2, and F3 via normalized error sum |F1-F1_obs|/max(0.05,|F1_obs|/30) + "
        "|F2-F2_obs|/max(0.05,|F2_obs|/30) + |F3-F3_obs|/max(1.0,|F3_obs|/30) "
        f"(scales {fal['f1_scale']:.4f} bps, {fal['f2_scale']:.4f} bps/k, and {fal['f3_scale']:.4f} pp) yields "
        f"{fal['composite_golden']:.2f} under the adopted specification against {fal['composite_direct']:.2f} under "
        f"standard in-rail fits ({fal['separation_vs_direct']:.1f}x higher) and {fal['composite_ofs']:.2f} under "
        f"one-step shortcuts ({fal['separation_vs_ofs']:.1f}x higher). "
        "Under the combined standard in-rail path (benchmark-blended disputes, primary velocity spline, and logistic "
        f"FIDO2 adoption), zero corridors breach SGD 20.00 M (B2B_API SGD {rts['rigorous']['totals']['B2B_API']:.2f} M, "
        f"FAST_CORP SGD {rts['rigorous']['totals']['FAST_CORP']:.2f} M, GIG_PAY SGD {rts['rigorous']['totals']['GIG_PAY']:.2f} M, "
        f"TRADE_REM SGD {rts['rigorous']['totals']['TRADE_REM']:.2f} M)."
    )

    t2_headers = ["Check", "Closed 2025-2027 Archive Diagnostic", "Observed", "Adopted", "In-Rail", "Shortcut"]
    t2_rows = [
        ["F1", "High-share (B2B_API + TRADE_REM) aged Nostro write-off contrast (bps)", f"{fal['f1_obs_bps']:.3f}", f"{fal['f1_gold_bps']:.3f}", f"{fal['f1_direct_bps']:.3f}", f"{fal['f1_ofs_bps']:.3f}"],
        ["F2", "Mean ERP-stripped post-minus-pre plateau batch-split slope kink (bps/k)", f"{fal['f2_obs_bps_per_k']:.3f}", f"{fal['f2_gold_bps_per_k']:.3f}", f"{fal['f2_direct_bps_per_k']:.3f}", f"{fal['f2_ofs_bps_per_k']:.3f}"],
        ["F3", "Settled 2025-26 Enterprise HSM minus Standard 6m retention gap (pp)", f"{fal['f3_obs_pp']:.2f}", f"{fal['f3_gold_pp']:.2f}", f"{fal['f3_direct_pp']:.2f}", f"{fal['f3_ofs_pp']:.2f}"],
        ["Index", "Composite normalized closed-archive discrepancy index", "0.00", f"{fal['composite_golden']:.2f}", f"{fal['composite_direct']:.2f}", f"{fal['composite_ofs']:.2f}"],
    ]
    add_styled_table(t2_headers, t2_rows, [0.65, 3.20, 0.68, 0.68, 0.68, 0.68], right_from=2, highlight_rows={3: LIGHT_BG})
    add_p(
        f"Source: {WD.GOLDEN_XLSX} (Archive_Diagnostics and Estimator_Sensitivity tabs). Across all {cart['n_variants']} "
        f"Cartesian combinations of four valid estimators per stream, 0 corridors flip designation (max deviation from "
        f"primary SGD {cart['max_spread_sgd_m']:.3f} M, min clearance {cart['min_clearance_to_spread']:.2f}x; full "
        f"min-to-max range SGD {cart['max_full_range_sgd_m']:.3f} M, min clearance {cart['min_clearance_to_full_range']:.2f}x). "
        "All six +/-20% structural parameter perturbations (off-rail rates theta, post-plateau split slopes beta, and "
        f"grace deferral probability p_grace) hold the identical four-corridor set (minimum threshold margin "
        f"SGD {figs['forcing']['min_margin_sgd_m']:.2f} M; simultaneous 3-channel +/-20% minimum margin "
        f"SGD {figs['forcing']['simultaneous_3ch_min_margin_sgd_m']:.2f} M).",
        italic=True,
        size=8.3,
        color=RGBColor(0x4B, 0x55, 0x63),
        before=2,
        after=6,
    )

    # Section 4: Data Perimeter, Hygiene Controls, and Sign-Off
    add_h("4. Archive Perimeter, Hygiene Controls, and Sign-Off")
    add_p(
        "All operational files were standardized from mixed DD/MM/YYYY and ISO-8601 dates, parsed for SGD formatting, "
        f"and deduplicated on primary keys prior to estimation: dispute_chargeback_ledger ({hyg['disputes_active']:,} "
        f"active rows after removing {hyg['disputes_dups']:,} duplicate retries and {hyg['disputes_excluded']:,} "
        f"pre-2025/cancelled/sandbox entries), nostro_settlement_suspense ({hyg['nostro_active']:,} valid entries after "
        f"removing {hyg['nostro_dups']:,} retries and {hyg['nostro_excluded']:,} cancelled/sandbox rows), "
        f"velocity_rule_anomaly_panel ({hyg['velocity_active']:,} active rows), batch_subaccount_settlement "
        f"({hyg['batch_active']:,} settled batch submissions), and corp_credential_renewal_registry "
        f"({hyg['registry_active_accounts']:,} standing December 2027 accounts reconciling to monthly ATO exposure "
        f"shares within {hyg['sf8_exposure_closure_max_err']:.6f}). Monthly cleared volumes close identically across "
        "the dispute ledger, clearing pool mix, and velocity panel. Non-anomaly corporate facility schedules "
        "(marina_bay_datacentre_leases_2027.csv and mas_liquidity_facility_fees_2027.csv) were excluded under "
        "Directive Section 1.4."
    )
    add_p(
        f"Submitted for MAS Supervisory Filing: {WD.PEOPLE['chair']} (Chair, Board Risk Committee) and "
        f"{WD.PEOPLE['cro']} (Chief Risk Officer). Operational Attestation: {WD.PEOPLE['ops']} (Head of Clearing "
        f"Operations), {WD.PEOPLE['analyst']} (Head of Payment Risk Analytics), and {WD.PEOPLE['treasury']} "
        "(Corporate Treasury Control Lead).",
        before=6,
        after=2,
    )

    out_path = os.path.join(GOLD_DIR, WD.GOLDEN_DOCX)
    doc.save(out_path)
    created_iso, modified_iso = WD.GOLDEN_DOCX_STAMPS
    stats = postprocess.normalize_docx(
        out_path,
        WD.PEOPLE["cro"],
        WD.PEOPLE["chair"],
        created_iso,
        modified_iso,
        revision=4,
        total_time=78,
        seed="task38-v5-remediation-memo",
        title="Straits Interbank Clearing 2028 Board Risk Remediation Memorandum",
        company=WD.ORG,
    )
    return out_path, stats


def build_goldens():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as fh:
        figs = json.load(fh)
    if os.path.isdir(GOLD_DIR):
        shutil.rmtree(GOLD_DIR)
    os.makedirs(GOLD_DIR)

    p_xlsx, n_cached = write_xlsx(figs)
    p_docx, d_stats = write_docx(figs)
    postprocess.own_mtimes(GOLD_DIR, {})

    gzip_path = os.path.join(TASK, "golden.zip")
    postprocess.zip_folder(GOLD_DIR, gzip_path, prefix="", zone=WD.SINGAPORE_TZ)
    return p_xlsx, n_cached, p_docx, d_stats, gzip_path


if __name__ == "__main__":
    p_xlsx, n_cached, p_docx, d_stats, gzip_path = build_goldens()
    print(f"Wrote: {p_xlsx} ({n_cached} Calc-cached formula cells)")
    print(f"Wrote: {p_docx} (pages={d_stats['pages']}, words={d_stats['words']})")
    print(f"Wrote: {gzip_path}")
