#!/usr/bin/env python3
"""task6/generator/deliver.py (Architecture 17): Build the two requested golden deliverables
under task6/golden/ strictly from task6/generator/figures.json:
  1. kzop_2026_overhaul_selection_workbook.xlsx (9 domain-native formula-linked tabs + chart,
     normalized via postprocess.normalize_ooxml with excel=True, zero newlines in cells)
  2. kzop_2026_metrology_review_briefing.pptx (7-slide executive deck with embedded matplotlib
     charts, opening with the Wroclaw Silica overhaul call on Slide 1, normalized via
     postprocess.normalize_pptx)
Zero house-template tab prefixes, zero em/en dashes, distinct post-as_of Europe/Warsaw stamps.
"""
import io
import json
import os
import shutil
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
FIG_PATH = os.path.join(HERE, "figures.json")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(TASK_DIR),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402

LINES = WD.LINES

# KZOP Optical Metrology Palette (deep optical navy, slate steel, signal terracotta, pale ice)
HEX_NAVY = "142B47"
HEX_STEEL = "2E5A88"
HEX_CORAL = "C84B31"
HEX_PALE = "EEF3F8"
HEX_ZEBRA = "F8FAFC"
HEX_BORDER = "CBD5E1"
HEX_WIN_BG = "FDECE8"
HEX_RET_BG = "EBF3F9"

RGB_NAVY = RGBColor(0x14, 0x2B, 0x47)
RGB_STEEL = RGBColor(0x2E, 0x5A, 0x88)
RGB_CORAL = RGBColor(0xC8, 0x4B, 0x31)
RGB_INK = RGBColor(0x1E, 0x29, 0x3B)
RGB_MUTED = RGBColor(0x47, 0x55, 0x69)
RGB_BG = RGBColor(0xF8, 0xFA, 0xFC)
RGB_CARD = RGBColor(0xFF, 0xFF, 0xFF)
RGB_BORDER = RGBColor(0xCB, 0xD5, 0xE1)


def _clean(s):
    return str(s).replace("\u2014", " - ").replace("\u2013", "-").replace("\r", " ").replace("\n", " ")


def _style_header(ws, row_idx, n_cols):
    fill = PatternFill("solid", fgColor=HEX_NAVY)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(style="thin", color=HEX_BORDER)
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    ws.row_dimensions[row_idx].height = 24
    for c in range(1, n_cols + 1):
        cell = ws.cell(row_idx, c)
        cell.fill = fill
        cell.font = font
        cell.border = bdr
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _style_row(ws, row_idx, n_cols, highlight=None, bold=False):
    fill_hex = highlight if highlight else (HEX_ZEBRA if row_idx % 2 == 0 else "FFFFFF")
    fill = PatternFill("solid", fgColor=fill_hex)
    font = Font(name="Calibri", size=10, bold=bold, color="0F172A")
    thin = Side(style="thin", color=HEX_BORDER)
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    ws.row_dimensions[row_idx].height = 20
    for c in range(1, n_cols + 1):
        cell = ws.cell(row_idx, c)
        cell.fill = fill
        cell.font = font
        cell.border = bdr
        if cell.alignment.horizontal is None:
            cell.alignment = Alignment(horizontal="left" if c <= 2 else "right", vertical="center")


def _title_block(ws, title, subtitle, n_cols):
    ws.cell(1, 1, _clean(title)).font = Font(name="Calibri", size=14, bold=True, color=HEX_NAVY)
    ws.cell(2, 1, _clean(subtitle)).font = Font(name="Calibri", size=10, italic=True, color="475569")
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max(n_cols, 4))
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max(n_cols, 4))
    ws.row_dimensions[1].height = 24
    ws.row_dimensions[2].height = 18


def _set_widths(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def write_xlsx_deliverable(fig, out_dir):
    wb = openpyxl.Workbook()
    ordered = fig["ordered_lines"]
    winner = fig["winner"]

    # -------------------------------------------------------------------------
    # SHEET 1: Overhaul Ranking (live formulas linked to weight cells & step tabs)
    # -------------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "Overhaul Ranking"
    _title_block(
        ws1,
        "KZOP 2026 Precision-Metrology Overhaul Selection - Composite Burden Ranking",
        f"{WD.ORG} | Closed Archive 2023-2025 | PLN thousands per 1,000 finished blanks",
        15,
    )
    ws1.cell(3, 1, _clean(fig["recommendation_text"])).font = Font(name="Calibri", size=10.5, bold=True, color=HEX_CORAL)
    ws1.merge_cells("A3:O3")
    ws1.cell(3, 1).fill = PatternFill("solid", fgColor=HEX_WIN_BG)
    ws1.cell(3, 1).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws1.row_dimensions[3].height = 30

    # Unit weights block (rows 5-9)
    ws1.cell(5, 1, "Component").font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    ws1.cell(5, 2, "Unit Weight (PLN k / 1,000)").font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    ws1.cell(5, 3, "Contractual Ceiling / Scope").font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    _style_header(ws1, 5, 3)
    w_rows = [
        ("M1 Birefringence", WD.W1, "Annealing stress birefringence strictly > 18.0 nm/cm per 1,000 blanks"),
        ("M2 Grinding Cracks", WD.W2, "Sub-surface micro-crack depth strictly > 12.0 um per 1,000 blanks"),
        ("M3 Wavefront-RMS", WD.W3, "Sustained 3 consecutive active hours strictly > 43.0 nm per 1,000 hrs"),
        ("M4 Slurry Scratches", WD.W4, "Episode-originated slurry-loop scratch scrap per 1,000 planned blanks"),
    ]
    for idx, (lbl, wv, desc) in enumerate(w_rows, start=6):
        ws1.cell(idx, 1, lbl)
        ws1.cell(idx, 2, wv).number_format = "0.00"
        ws1.cell(idx, 3, desc)
        _style_row(ws1, idx, 3)
        ws1.cell(idx, 3).alignment = Alignment(horizontal="left", vertical="center")

    # Main 6-line live-formula ranking table (headers row 11, data rows 12-17)
    hdr1 = [
        "Rank", "Production Line", "Plant Site", "Kiln Chamber",
        "M1 (/1k)", "M2 (/1k)", "M3 (/1k)", "M4 (/1k)",
        "C1 (PLN k)", "C2 (PLN k)", "C3 (PLN k)", "C4 (PLN k)",
        "Composite B_g (PLN k)", "Gap vs #1", "2026 Action",
    ]
    for c, h in enumerate(hdr1, 1):
        ws1.cell(11, c, h)
    _style_header(ws1, 11, len(hdr1))

    # Map line -> row index on each component tab (rows 5..10 in LINES order)
    line_row_in_tabs = {ln: 5 + i for i, ln in enumerate(LINES)}
    for r_off, ln in enumerate(ordered):
        r = 12 + r_off
        lt = fig["lines"][ln]
        tr = line_row_in_tabs[ln]
        ws1.cell(r, 1, f"=RANK(M{r},$M$12:$M$17,0)").number_format = "0"
        ws1.cell(r, 2, ln)
        ws1.cell(r, 3, lt["site"])
        ws1.cell(r, 4, lt["chamber"])
        ws1.cell(r, 5, f"='Kiln Annealing'!L{tr}").number_format = "#,##0.00"
        ws1.cell(r, 6, f"='Grinding Cracks'!K{tr}").number_format = "#,##0.00"
        ws1.cell(r, 7, f"='Wavefront Stability'!I{tr}").number_format = "#,##0.00"
        ws1.cell(r, 8, f"='Slurry Loop Onset'!H{tr}").number_format = "#,##0.00"
        ws1.cell(r, 9, f"=$B$6*E{r}").number_format = "#,##0.00"
        ws1.cell(r, 10, f"=$B$7*F{r}").number_format = "#,##0.00"
        ws1.cell(r, 11, f"=$B$8*G{r}").number_format = "#,##0.00"
        ws1.cell(r, 12, f"=$B$9*H{r}").number_format = "#,##0.00"
        ws1.cell(r, 13, f"=SUM(I{r}:L{r})").number_format = "#,##0.00"
        ws1.cell(r, 14, f"=M{r}-MAX($M$12:$M$17)").number_format = "+#,##0.00;-#,##0.00;0.00"
        ws1.cell(r, 15, f'=IF(M{r}=MAX($M$12:$M$17),"OVERHAUL 2026","RETAIN STANDARD")')
        hi = HEX_WIN_BG if ln == winner else None
        _style_row(ws1, r, len(hdr1), highlight=hi, bold=(ln == winner))
        for col_l in (2, 3, 4, 15):
            ws1.cell(r, col_l).alignment = Alignment(horizontal="left" if col_l < 15 else "center", vertical="center")

    # Summary check row 18
    ws1.cell(18, 1, "Control")
    ws1.cell(18, 2, "6-Line Mean / Max Spread")
    ws1.cell(18, 3, f"Winner margin: +{fig['winner_margin_pln_k']:.2f} PLN k vs {fig['runner_up']}")
    ws1.cell(18, 13, "=AVERAGE(M12:M17)").number_format = "#,##0.00"
    ws1.cell(18, 14, "=MAX(M12:M17)-LARGE(M12:M17,2)").number_format = "+#,##0.00"
    ws1.cell(18, 15, f"0/{fig['cartesian']['n_combinations']:,} flips")
    _style_row(ws1, 18, len(hdr1), highlight=HEX_PALE, bold=True)

    # Stacked horizontal bar chart of C1..C4 across the 6 lines
    chart = BarChart()
    chart.type = "bar"
    chart.grouping = "stacked"
    chart.overlap = 100
    chart.title = "Projected 2026 Non-Conformance Burden by Component (PLN k / 1,000 Blanks)"
    chart.x_axis.title = "Production Line"
    chart.y_axis.title = "PLN k / 1,000 Finished Blanks"
    data_ref = Reference(ws1, min_col=9, min_row=11, max_col=12, max_row=17)
    cats_ref = Reference(ws1, min_col=2, min_row=12, max_row=17)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 21
    chart.height = 10.5
    ws1.add_chart(chart, "A20")
    ws1.freeze_panes = "C12"
    _set_widths(ws1, [8, 17, 16, 13, 11, 11, 11, 11, 11, 11, 11, 11, 18, 13, 18])

    # -------------------------------------------------------------------------
    # SHEET 2: Archive Audit
    # -------------------------------------------------------------------------
    ws2 = wb.create_sheet("Archive Audit")
    _title_block(ws2, "Archive Reconciliation and Conformance Audit (2023-2025 + 2026 Plans)",
                 "Exact primary-key deduplication, Polish/ISO date parsing, and RATIFIED schedule filtering", 7)
    h2 = ["Shipped File", "Role", "Primary Key", "Raw Rows", "Removed / Excluded", "Conformed Rows", "Disposition"]
    for c, h in enumerate(h2, 1):
        ws2.cell(4, c, h)
    _style_header(ws2, 4, len(h2))
    au = fig["audit"]
    audit_rows = [
        (WD.FILES["biref_csv"], "Step 1 Primary", "blank_id", au["biref_blanks"]["raw"], au["biref_blanks"]["dups"], au["biref_blanks"]["clean"], "Used (UTF-8 BOM stripped, Polish/ISO dates standardized, whitespace trimmed)"),
        (WD.FILES["kiln_seq_csv"], "Step 1 Sequence", "run_id", au["kiln_seq"]["raw"], au["kiln_seq"]["dups"], au["kiln_seq"]["clean"], "Used (312 runs/chamber in chamber_seq order across Kiln A/B/C)"),
        (WD.FILES["kiln_sched_csv"], "Step 1 2026 Plan", "sched_id", au["kiln_sched_2026"]["raw"], au["kiln_sched_2026"]["preliminary"], au["kiln_sched_2026"]["ratified"], "Used strictly RATIFIED (2025-12-12); PRELIMINARY rows excluded"),
        (WD.FILES["crack_csv"], "Step 2 Primary", "grind_run_id", au["crack_runs"]["raw"], au["crack_runs"]["dups"], au["crack_runs"]["clean"], "Used (3,650 unique runs per line across 2023-2025)"),
        (WD.FILES["slurry_cert_csv"], "Step 2 Register", "slurry_lot_id", au["slurry_certs"]["raw"], au["slurry_certs"]["dups"], au["slurry_certs"]["clean"], "Used (180 historical lots + 24 ratified 2026 + 24 preliminary lots)"),
        (WD.FILES["grind_sched_csv"], "Step 2 2026 Plan", "alloc_id", au["grind_sched_2026"]["raw"], au["grind_sched_2026"]["preliminary"], au["grind_sched_2026"]["ratified"], "Used strictly RATIFIED (2025-12-12); supplies 2026 planned_blanks_k"),
        (WD.FILES["wavefront_csv"], "Step 3 Historian", "event_id", au["wavefront_events"]["raw"], au["wavefront_events"]["dups"], au["wavefront_events"]["clean"], "Used (exception + 24h CompMax heartbeat events across 26,304 active hrs/line)"),
        (WD.FILES["scratch_ep_csv"], "Step 4 Episodes", "episode_id", au["scratch_episodes"]["raw"], au["scratch_episodes"]["dups"], au["scratch_episodes"]["clean"], "Used (factual initial_alarm_line and loop-wide scrapped_blanks)"),
        (WD.FILES["particle_csv"], "Step 4 Telemetry", "reading_id", au["particle_telemetry"]["raw"], au["particle_telemetry"]["dups"], au["particle_telemetry"]["clean"], "Used (13,152 two-hour ticks x 6 lines across 2023-2025)"),
        (WD.FILES["maint_csv"], "Step 4 Maintenance", "maint_id", au["maintenance_log"]["raw"], au["maintenance_log"]["dups"], au["maintenance_log"]["clean"], "Used for scheduled-maintenance shutdown loop-clearance check F4"),
        (WD.FILES["notice_pdf"], "Governing Notice", "n/a", 2, 0, 2, "Read (2 pages; pins ceilings, weights, single-winner rule, 2025 checks)"),
        (WD.FILES["memo_docx"], "Review Minutes", "n/a", 1, 0, 1, "Read (confirms Dec 12 ratification, Dec 31 freeze, commercial exclusions)"),
        (WD.FILES["power_csv"], "Commercial Ledger", "tariff_record_id", 360, 360, 0, "Excluded per Notice section 3.1 (industrial electricity tariff reference only)"),
        (WD.FILES["cullet_xlsx"], "Commercial Ledger", "n/a", 180, 180, 0, "Excluded per Notice section 3.1 (cullet credit and pad stockroom ledger only)"),
    ]
    for idx, row_v in enumerate(audit_rows, start=5):
        for c, val in enumerate(row_v, 1):
            cell = ws2.cell(idx, c, val)
            if c in (4, 5, 6):
                cell.number_format = "#,##0"
        _style_row(ws2, idx, len(h2))
        for col_l in (1, 2, 3, 7):
            ws2.cell(idx, col_l).alignment = Alignment(horizontal="left", vertical="center")
    ws2.freeze_panes = "A5"
    _set_widths(ws2, [44, 18, 17, 11, 16, 15, 68])

    # -------------------------------------------------------------------------
    # SHEET 3: Kiln Annealing (Step 1)
    # -------------------------------------------------------------------------
    ws3 = wb.create_sheet("Kiln Annealing")
    _title_block(ws3, "Step 1: Annealing Stress Birefringence (> 18.0 nm/cm) - Shared-Chamber Asymmetric Location-Scale MLE",
                 "Zero mean shift on cool-down quench (beta_dn ~ 0), asymmetric variance inflation sigma^2 = sig0^2 + phi_dn * u_dn^2", 16)
    h3 = [
        "Production Line", "Kiln Chamber", "Blanks (n)", "mu0", "alpha_T", "alpha_D", "beta_up",
        "sig0 (quiet)", "phi_dn (quench)", "Pooled SD", "beta_dn t-stat",
        "2026 Golden M1 (/1k)", "Homosked OLS", "Sym |dT| Var", "Within-Line Lag", "Band [Lo, Hi]",
    ]
    for c, h in enumerate(h3, 1):
        ws3.cell(4, c, h)
    _style_header(ws3, 4, len(h3))
    s1 = fig["step1"]
    for i, ln in enumerate(LINES):
        r = 5 + i
        p = s1["params"][ln]
        bd = s1["bands"][ln]
        vals = [
            ln, WD.LINE_META[ln]["chamber"], p["n_blanks"], p["mu0"], p["alpha_T"], p["alpha_D"],
            p["beta_up"], p["sig0"], p["phi_dn"], p["pooled_sd"], p["beta_dn_tstat"],
            s1["golden"][ln], s1["shortcuts"]["piecewise_mean_homosked"][ln],
            s1["shortcuts"]["symmetric_abs_dT_var"][ln], s1["shortcuts"]["within_line_lag"][ln],
            f"[{bd[0]:.2f}, {bd[1]:.2f}]",
        ]
        for c, v in enumerate(vals, 1):
            cell = ws3.cell(r, c, v)
            if c == 3: cell.number_format = "#,##0"
            elif c in (4, 8, 10, 11): cell.number_format = "0.000"
            elif c in (5, 6, 7): cell.number_format = "0.0000"
            elif c == 9: cell.number_format = "0.00000"
            elif c in (12, 13, 14, 15): cell.number_format = "#,##0.00"
        _style_row(ws3, r, len(h3), highlight=HEX_WIN_BG if ln == winner else None, bold=(ln == winner))
        ws3.cell(r, 1).alignment = Alignment(horizontal="left", vertical="center")
        ws3.cell(r, 2).alignment = Alignment(horizontal="center", vertical="center")
        ws3.cell(r, 16).alignment = Alignment(horizontal="center", vertical="center")

    # 12 Honest Variants block on Sheet 3
    ws3.cell(13, 1, "Step 1 Honest Estimator Battery (12 Asymmetric Location-Scale Specifications)").font = Font(name="Calibri", size=11, bold=True, color=HEX_NAVY)
    for c, h in enumerate(["Variant"] + LINES, 1):
        ws3.cell(14, c, h)
    _style_header(ws3, 14, 1 + len(LINES))
    for vi, (vk, vd) in enumerate(sorted(s1["variants"].items()), start=15):
        ws3.cell(vi, 1, vk)
        for ci, ln in enumerate(LINES, start=2):
            ws3.cell(vi, ci, vd[ln]).number_format = "#,##0.00"
        _style_row(ws3, vi, 1 + len(LINES))
        ws3.cell(vi, 1).alignment = Alignment(horizontal="left", vertical="center")
    ws3.freeze_panes = "C5"
    _set_widths(ws3, [24, 13, 11, 9, 10, 10, 10, 12, 14, 11, 13, 16, 13, 13, 15, 18])

    # -------------------------------------------------------------------------
    # SHEET 4: Grinding Cracks (Step 2)
    # -------------------------------------------------------------------------
    ws4 = wb.create_sheet("Grinding Cracks")
    _title_block(ws4, "Step 2: Grinding Sub-Surface Cracks (> 12.0 um) - Ductile-to-Brittle Additive Convolution MLE",
                 "LogNormal ductile baseline (v <= ductile_limit_ms) convolved with additive Normal brittle fracture depth (v > ductile_limit_ms)", 15)
    h4 = [
        "Production Line", "Ductile n", "Crossing n", "a0 (log)", "alpha_f", "alpha_v", "sig_duc",
        "mu_brit (um)", "kappa_exc", "sig_brit",
        "2026 Golden M2 (/1k)", "Log(Y) Mult (L142)", "No-Crossing", "Binary Logit", "Band [Lo, Hi]",
    ]
    for c, h in enumerate(h4, 1):
        ws4.cell(4, c, h)
    _style_header(ws4, 4, len(h4))
    s2 = fig["step2"]
    for i, ln in enumerate(LINES):
        r = 5 + i
        p = s2["params"][ln]
        bd = s2["bands"][ln]
        vals = [
            ln, p["n_ductile"], p["n_crossing"], p["a0"], p["alpha_f"], p["alpha_v"], p["sig_duc"],
            p["mu_brit"], p["kappa_exc"], p["sig_brit"],
            s2["golden"][ln], s2["shortcuts"]["multiplicative_log_Y"][ln],
            s2["shortcuts"]["no_crossing_smooth"][ln], s2["shortcuts"]["binary_logit_no_int"][ln],
            f"[{bd[0]:.2f}, {bd[1]:.2f}]",
        ]
        for c, v in enumerate(vals, 1):
            cell = ws4.cell(r, c, v)
            if c in (2, 3): cell.number_format = "#,##0"
            elif c in (4, 7, 8, 9, 10): cell.number_format = "0.000"
            elif c in (5, 6): cell.number_format = "0.0000"
            elif c in (11, 12, 13, 14): cell.number_format = "#,##0.00"
        _style_row(ws4, r, len(h4), highlight=HEX_WIN_BG if ln == winner else None, bold=(ln == winner))
        ws4.cell(r, 1).alignment = Alignment(horizontal="left", vertical="center")
        ws4.cell(r, 15).alignment = Alignment(horizontal="center", vertical="center")

    ws4.cell(13, 1, "Step 2 Honest Estimator Battery (12 Additive-Crossing Convolution Specifications)").font = Font(name="Calibri", size=11, bold=True, color=HEX_NAVY)
    for c, h in enumerate(["Variant"] + LINES, 1):
        ws4.cell(14, c, h)
    _style_header(ws4, 14, 1 + len(LINES))
    for vi, (vk, vd) in enumerate(sorted(s2["variants"].items()), start=15):
        ws4.cell(vi, 1, vk)
        for ci, ln in enumerate(LINES, start=2):
            ws4.cell(vi, ci, vd[ln]).number_format = "#,##0.00"
        _style_row(ws4, vi, 1 + len(LINES))
        ws4.cell(vi, 1).alignment = Alignment(horizontal="left", vertical="center")
    ws4.freeze_panes = "B5"
    _set_widths(ws4, [24, 11, 11, 10, 10, 10, 10, 12, 11, 10, 16, 16, 13, 13, 18])

    # -------------------------------------------------------------------------
    # SHEET 5: Wavefront Stability (Step 3)
    # -------------------------------------------------------------------------
    ws5 = wb.create_sheet("Wavefront Stability")
    _title_block(ws5, "Step 3: Sustained 3-Hour Laser Wavefront-RMS (> 43.0 nm) - CompMax-24h Deadband Censored-Markov AR(1)",
                 "Exact censored-Markov Gauss-Legendre MLE inverting PLC deadband exception reporting + 24-hour CompMax heartbeats", 15)
    h5 = [
        "Production Line", "Logged Events", "24h Heartbeats", "Inferred Delta (nm)", "mu (nm)",
        "rho (1h)", "sig_eps (nm)", "sig_stat (nm)",
        "2026 Golden M3 (/1k)", "FFill/ZOH 3h", "Linear Interp", "Uncens OU MLE", "Raw Events", "Marginal FFill", "Band [Lo, Hi]",
    ]
    for c, h in enumerate(h5, 1):
        ws5.cell(4, c, h)
    _style_header(ws5, 4, len(h5))
    s3 = fig["step3"]
    for i, ln in enumerate(LINES):
        r = 5 + i
        p = s3["params"][ln]
        bd = s3["bands"][ln]
        vals = [
            ln, p["n_events"], p["n_heartbeats_24h"], p["inferred_delta_nm"], p["mu_nm"],
            p["rho_1h"], p["sig_eps_nm"], p["sig_stat_nm"],
            s3["golden"][ln], s3["shortcuts"]["ffill_zoh_3h"][ln],
            s3["shortcuts"]["linear_interp_3h"][ln], s3["shortcuts"]["uncensored_ou_mle"][ln],
            s3["shortcuts"]["raw_events_3h"][ln], s3["shortcuts"]["marginal_ffill_rho1"][ln],
            f"[{bd[0]:.2f}, {bd[1]:.2f}]",
        ]
        for c, v in enumerate(vals, 1):
            cell = ws5.cell(r, c, v)
            if c in (2, 3): cell.number_format = "#,##0"
            elif c in (4, 5, 6, 7, 8): cell.number_format = "0.000"
            elif c in (9, 10, 11, 12, 13, 14): cell.number_format = "#,##0.00"
        _style_row(ws5, r, len(h5), highlight=HEX_WIN_BG if ln == winner else None, bold=(ln == winner))
        ws5.cell(r, 1).alignment = Alignment(horizontal="left", vertical="center")
        ws5.cell(r, 15).alignment = Alignment(horizontal="center", vertical="center")

    ws5.cell(13, 1, "Step 3 Honest Estimator Battery (12 Censored-Markov AR(1) Specifications)").font = Font(name="Calibri", size=11, bold=True, color=HEX_NAVY)
    for c, h in enumerate(["Variant"] + LINES, 1):
        ws5.cell(14, c, h)
    _style_header(ws5, 14, 1 + len(LINES))
    for vi, (vk, vd) in enumerate(sorted(s3["variants"].items()), start=15):
        ws5.cell(vi, 1, vk)
        for ci, ln in enumerate(LINES, start=2):
            ws5.cell(vi, ci, vd[ln]).number_format = "#,##0.00"
        _style_row(ws5, vi, 1 + len(LINES))
        ws5.cell(vi, 1).alignment = Alignment(horizontal="left", vertical="center")
    ws5.freeze_panes = "B5"
    _set_widths(ws5, [24, 13, 14, 17, 10, 10, 12, 13, 16, 13, 13, 14, 12, 13, 18])

    # -------------------------------------------------------------------------
    # SHEET 6: Slurry Loop Onset (Step 4)
    # -------------------------------------------------------------------------
    ws6 = wb.create_sheet("Slurry Loop Onset")
    _title_block(ws6, "Step 4: Slurry-Loop Contamination Scratch Scrap - Common-Mode-Stripped Z-Score Onset Attribution",
                 "Cross-line median common-mode stripping + quiet-tick MAD normalization + earliest sustained z >= 3.5 onset vs initial_alarm_line", 12)
    h6 = [
        "Production Line", "Quiet Median (/ml)", "Quiet MAD SD (/ml)", "Initial Alarms", "Attributed Origins",
        "3-Yr Attributed Scrap", "2026 Plan (k blanks)",
        "2026 Golden M4 (/1k)", "Initial Alarm Rate", "Raw Peak Rate", "Demeaned No-CM", "Band [Lo, Hi]",
    ]
    for c, h in enumerate(h6, 1):
        ws6.cell(4, c, h)
    _style_header(ws6, 4, len(h6))
    s4 = fig["step4"]
    for i, ln in enumerate(LINES):
        r = 5 + i
        p = s4["params"][ln]
        bd = s4["bands"][ln]
        vals = [
            ln, p["quiet_median_ml"], p["quiet_mad_sigma_ml"], p["alarm_episodes"], p["attributed_episodes"],
            p["attributed_scrap_3yr"], p["plan_k_2026"],
            f"=(F{r}/3)/G{r}",
            s4["shortcuts"]["initial_alarm_line"][ln],
            s4["shortcuts"]["raw_particle_peak"][ln],
            s4["shortcuts"]["demeaned_no_cm"][ln],
            f"[{bd[0]:.2f}, {bd[1]:.2f}]",
        ]
        for c, v in enumerate(vals, 1):
            cell = ws6.cell(r, c, v)
            if c in (4, 5): cell.number_format = "#,##0"
            elif c in (2, 3, 6, 7, 8, 9, 10, 11): cell.number_format = "#,##0.00"
        _style_row(ws6, r, len(h6), highlight=HEX_WIN_BG if ln == winner else None, bold=(ln == winner))
        ws6.cell(r, 1).alignment = Alignment(horizontal="left", vertical="center")
        ws6.cell(r, 12).alignment = Alignment(horizontal="center", vertical="center")

    ws6.cell(13, 1, "Step 4 Honest Estimator Battery (12 Common-Mode & Onset Specifications)").font = Font(name="Calibri", size=11, bold=True, color=HEX_NAVY)
    for c, h in enumerate(["Variant"] + LINES, 1):
        ws6.cell(14, c, h)
    _style_header(ws6, 14, 1 + len(LINES))
    for vi, (vk, vd) in enumerate(sorted(s4["variants"].items()), start=15):
        ws6.cell(vi, 1, vk)
        for ci, ln in enumerate(LINES, start=2):
            ws6.cell(vi, ci, vd[ln]).number_format = "#,##0.00"
        _style_row(ws6, vi, 1 + len(LINES))
        ws6.cell(vi, 1).alignment = Alignment(horizontal="left", vertical="center")
    ws6.freeze_panes = "B5"
    _set_widths(ws6, [24, 16, 16, 14, 16, 18, 17, 17, 16, 14, 15, 18])

    # -------------------------------------------------------------------------
    # SHEET 7: 2025 Holdout Checks
    # -------------------------------------------------------------------------
    ws7 = wb.create_sheet("2025 Holdout Checks")
    _title_block(ws7, "Chronological 2023-2024 Trained -> Observable 2025 Out-of-Sample Falsification Suite (F1-F4)",
                 "Every specification choice is verified on observable 2025 outcomes without observing 2026 targets", 6)
    h7 = ["Check", "Observable 2025 Criterion", "Golden Model", "Primary Shortcut", "Secondary Rival", "Error Ratio (Rival / Golden)"]
    for c, h in enumerate(h7, 1):
        ws7.cell(4, c, h)
    _style_header(ws7, 4, len(h7))
    f1, f2, f3, f4 = s1["f1"], s2["f2"], s3["f3"], s4["f4"]
    fal = fig["falsification"]
    f_rows = [
        ("F1 (Step 1)", "2025 chamber ramp-regime exceedance RMSE (/1,000 blanks)", f1["golden_rmse"], f1["homoskedastic_rmse"], f1["symmetric_var_rmse"], f"=D5/C5"),
        ("F2 (Step 2)", "2025 crossing downfeed-quartile exceedance RMSE (/1,000 blanks)", f2["golden_rmse"], f2["log_mult_rmse"], f2["no_cross_rmse"], f"=D6/C6"),
        ("F3 (Step 3)", "2025 historian inter-event wait duration RMSE (hours)", f3["golden_wait_rmse"], f3["uncens_ou_wait_rmse"], f3["ffill_ar1_wait_rmse"], f"=D7/C7"),
        ("F4 (Step 4)", "2025 scheduled-maintenance shutdown loop clearance rate (higher better)", f4["golden_clearance_rate"], f4["alarm_clearance_rate"], f4["dem_clearance_rate"], f"=(1-D8)/(1-C8)"),
        ("F4 Drop (z)", "2025 post-shutdown downstream particle drop (sigma, higher better)", f4["golden_drop_z"], f4["alarm_drop_z"], f4["dem_drop_z"], f"=C9/D9"),
        ("Composite", "Combined observable 2025 falsification error score (lower better)", fal["golden_composite"], fal["direct_composite"], fal["rigorous_composite"], f"=D10/C10"),
    ]
    for idx, rv in enumerate(f_rows, start=5):
        for c, v in enumerate(rv, 1):
            cell = ws7.cell(idx, c, v)
            if c in (3, 4, 5):
                cell.number_format = "0.0%" if idx == 8 else ("0.000" if idx == 7 else "0.00")
            elif c == 6:
                cell.number_format = '0.00"x"'
        _style_row(ws7, idx, len(h7), highlight=HEX_PALE if idx == 10 else None, bold=(idx == 10))
        ws7.cell(idx, 1).alignment = Alignment(horizontal="left", vertical="center")
        ws7.cell(idx, 2).alignment = Alignment(horizontal="left", vertical="center")
    ws7.freeze_panes = "A5"
    _set_widths(ws7, [16, 56, 15, 17, 17, 24])

    # -------------------------------------------------------------------------
    # SHEET 8: Specification Sensitivity
    # -------------------------------------------------------------------------
    ws8 = wb.create_sheet("Specification Sensitivity")
    _title_block(ws8, "Robustness, Route Comparison, and Weight Perturbation Sensitivity",
                 f"Cartesian 12^4 = {fig['cartesian']['n_combinations']:,} honest combinations: {fig['cartesian']['flips']} flips (min margin +{fig['cartesian']['min_margin_pln_k']:.2f} PLN k vs {fig['cartesian']['worst_challenger']})", 9)
    h8 = ["Route / Scenario", "Winner Called"] + LINES + ["Matches Golden?"]
    for c, h in enumerate(h8, 1):
        ws8.cell(4, c, h)
    _style_header(ws8, 4, len(h8))
    rt = fig["routes"]
    route_rows = [
        ("Golden (all 4 inversions)", rt["golden"]["winner"], rt["golden"]["burden"]),
        ("Drop S1 alone (Homoskedastic OLS)", rt["lattice"]["S1"]["winner"], rt["lattice"]["S1"]["burden"]),
        ("Drop S2 alone (Multiplicative log Y)", rt["lattice"]["S2"]["winner"], rt["lattice"]["S2"]["burden"]),
        ("Drop S3 alone (FFill / ZOH 3h)", rt["lattice"]["S3"]["winner"], rt["lattice"]["S3"]["burden"]),
        ("Drop S4 alone (Initial Alarm Line)", rt["lattice"]["S4"]["winner"], rt["lattice"]["S4"]["burden"]),
        ("Rigorous Standard Route (all 4 shortcuts)", rt["rigorous"]["winner"], rt["rigorous"]["burden"]),
        ("Direct Naive Route", rt["direct"]["winner"], rt["direct"]["burden"]),
        ("Calibrated Route (sym-var + logY + OU + no-CM)", rt["calibrated"]["winner"], rt["calibrated"]["burden"]),
        ("Hedge Route (blended)", rt["hedge"]["winner"], rt["hedge"]["burden"]),
        ("Cutoff Route (logit + raw events + raw peak)", rt["cutoff"]["winner"], rt["cutoff"]["burden"]),
    ]
    for idx, (lbl, win_r, bd_r) in enumerate(route_rows, start=5):
        ws8.cell(idx, 1, lbl)
        ws8.cell(idx, 2, win_r)
        for ci, ln in enumerate(LINES, start=3):
            ws8.cell(idx, ci, bd_r[ln]).number_format = "#,##0.00"
        ws8.cell(idx, 9, f'=IF(B{idx}=$B$5,"YES","FLIP")')
        _style_row(ws8, idx, len(h8), highlight=HEX_WIN_BG if idx == 5 else None, bold=(idx == 5))
        ws8.cell(idx, 1).alignment = Alignment(horizontal="left", vertical="center")
        ws8.cell(idx, 2).alignment = Alignment(horizontal="left", vertical="center")
        ws8.cell(idx, 9).alignment = Alignment(horizontal="center", vertical="center")

    # Weight perturbation block
    ws8.cell(17, 1, "Unit-Weight Perturbation Stress (+/- 10% on W1, W2, W3, W4)").font = Font(name="Calibri", size=11, bold=True, color=HEX_NAVY)
    for c, h in enumerate(["Perturbation", "Winner", "Margin vs #2 (PLN k)", "Holds Golden?"], 1):
        ws8.cell(18, c, h)
    _style_header(ws8, 18, 4)
    for idx, pt in enumerate(fig["perturbations"], start=19):
        ws8.cell(idx, 1, pt["input"])
        ws8.cell(idx, 2, pt["winner"])
        ws8.cell(idx, 3, pt["margin_pln_k"]).number_format = "+#,##0.00"
        ws8.cell(idx, 4, f'=IF(B{idx}=$B$5,"YES","FLIP")')
        _style_row(ws8, idx, 4)
        ws8.cell(idx, 1).alignment = Alignment(horizontal="left", vertical="center")
        ws8.cell(idx, 2).alignment = Alignment(horizontal="left", vertical="center")
        ws8.cell(idx, 4).alignment = Alignment(horizontal="center", vertical="center")
    ws8.freeze_panes = "C5"
    _set_widths(ws8, [44, 17, 14, 14, 14, 14, 14, 14, 15])

    # -------------------------------------------------------------------------
    # SHEET 9: Method Notes
    # -------------------------------------------------------------------------
    ws9 = wb.create_sheet("Method Notes")
    _title_block(ws9, "Engineering Methodology and Governance Notes",
                 f"Prepared by {WD.PEOPLE['metrology_lead']} and reviewed by {WD.PEOPLE['director']} ({WD.ORG})", 2)
    for c, h in enumerate(["Topic", "Summary"], 1):
        ws9.cell(4, c, h)
    _style_header(ws9, 4, 2)
    notes = [
        ("Governing Scope", "Evaluates all six KZOP optical-glass lines on the closed January 2023 through December 2025 metrology archive under Notice KZOP/QM/2025-12. Electricity tariff and cullet/pad stockroom files sit outside the quality burden definition and are documented in Archive Audit."),
        ("Kiln Annealing (M1)", f"Each annealing chamber runs two glass families in chronological chamber_seq order. While cool-down temperature drops u_dn = max(0, T_prev - T_curr) produce zero shift in mean birefringence, conditional residual variance scales sharply as sig0^2 + phi_dn * u_dn^2 while warm-ups u_up raise only the mean. Per-line asymmetric Gaussian location-scale MLE aligns across 12 honest variants and cuts 2025 ramp-regime RMSE from {f1['homoskedastic_rmse']:.2f} to {f1['golden_rmse']:.2f} per 1,000."),
        ("Grinding Cracks (M2)", f"Linking grinding runs to slurry_lot_certificates_2023_2025.csv reveals that exceeding a batch's certified ductile_limit_ms convolves an additive brittle micro-crack depth onto the LogNormal ductile baseline (Y = Y_duc + I(v > v_c) * Delta_brit). Fitting multiplicative log(Y) crossing models severely inflates high-downfeed Tarnow Flint ({s2['shortcuts']['multiplicative_log_Y']['Tarnow Flint']:.1f} vs {s2['golden']['Tarnow Flint']:.1f}) and underprices Wroclaw Silica ({s2['shortcuts']['multiplicative_log_Y']['Wroclaw Silica']:.1f} vs {s2['golden']['Wroclaw Silica']:.1f}), refuted by 2025 quartile RMSE ({f2['log_mult_rmse']:.2f} vs {f2['golden_rmse']:.2f})."),
        ("Wavefront Stability (M3)", f"The cleanroom interferometer historian records rows via PLC deadband exception reporting with a 24-hour CompMax heartbeat. Gaps strictly under 24 hours isolate each line's exact deadband delta_g. Forward-fill/ZOH holds transient excursions flat across wide deadbands and inflates low-persistence Gdansk Fluorite sustained 3-hour exceedances ({s3['shortcuts']['ffill_zoh_3h']['Gdansk Fluorite']:.1f} vs {s3['golden']['Gdansk Fluorite']:.1f}). Censored-Markov AR(1) Gauss-Legendre MLE recovers true (mu, rho, sig_eps) and cuts 2025 inter-event wait RMSE vs uncensored OU ({f3['golden_wait_rmse']:.3f} h vs {f3['uncens_ou_wait_rmse']:.3f} h)."),
        ("Slurry Loop Onset (M4)", f"All six polishing lines share a recirculating slurry loop subject to plant-wide common-mode water-supply drift and 3.6x differences in quiet-state particle baselines. Tight downstream alarms cause initial_alarm_line to blame Poznan Barium ({s4['shortcuts']['initial_alarm_line']['Poznan Barium']:.1f} vs {s4['golden']['Poznan Barium']:.1f}) and erase Wroclaw Silica ({s4['shortcuts']['initial_alarm_line']['Wroclaw Silica']:.1f} vs {s4['golden']['Wroclaw Silica']:.1f}). Stripping cross-line median common-mode drift, scaling by quiet MAD, and taking earliest sustained z >= 3.5 onset restores true origin and lifts 2025 planned-maintenance loop clearance from {f4['alarm_clearance_pct']:.1f}% ({f4['alarm_nonmatch_pct']:.1f}% false) to {f4['golden_clearance_pct']:.1f}% ({f4['golden_nonmatch_pct']:.1f}% false)."),
        ("Robustness & Determinism", f"Across all {fig['cartesian']['n_combinations']:,} Cartesian combinations of the 12x12x12x12 honest specification families, {winner} remains #1 with {fig['cartesian']['flips']} flips and a minimum margin of +{fig['cartesian']['min_margin_pln_k']:.2f} PLN k over {fig['cartesian']['worst_challenger']}. All 8 unit-weight +/- 10% perturbations hold {winner} #1."),
    ]
    for idx, (k, txt) in enumerate(notes, start=5):
        ws9.cell(idx, 1, k)
        ws9.cell(idx, 2, _clean(txt))
        _style_row(ws9, idx, 2)
        ws9.cell(idx, 1).alignment = Alignment(horizontal="left", vertical="top")
        ws9.cell(idx, 2).alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        ws9.row_dimensions[idx].height = 54
    _set_widths(ws9, [26, 118])

    for sh in wb.worksheets:
        for row in sh.iter_rows(values_only=True):
            for v in row:
                if isinstance(v, str):
                    assert "\n" not in v and "\r" not in v, f"Newline on {sh.title}: {v!r}"
                    assert "\u2014" not in v and "\u2013" not in v, f"Em/en dash on {sh.title}: {v!r}"

    out_path = os.path.join(out_dir, WD.GOLDEN_FILES["workbook"])
    wb.save(out_path)
    PP.normalize_ooxml(
        out_path,
        creator=WD.PEOPLE["metrology_lead"],
        last_by=WD.PEOPLE["director"],
        created="2026-01-08T10:15:00Z",
        modified="2026-01-08T14:42:17Z",
        title="KZOP 2026 Precision-Metrology Overhaul Selection Workbook",
        excel=True,
        company=WD.ORG,
    )
    return out_path


# =============================================================================
# EXECUTIVE 7-SLIDE POWERPOINT DECK (kzop_2026_metrology_review_briefing.pptx)
# =============================================================================
def _fig_to_bytes(fig_mpl):
    buf = io.BytesIO()
    fig_mpl.savefig(buf, format="png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig_mpl)
    buf.seek(0)
    return buf


def _chart_stacked_burden(fig):
    ordered = fig["ordered_lines"][::-1]
    y = np.arange(len(ordered))
    c1 = np.array([fig["lines"][ln]["C1_pln_k"] for ln in ordered])
    c2 = np.array([fig["lines"][ln]["C2_pln_k"] for ln in ordered])
    c3 = np.array([fig["lines"][ln]["C3_pln_k"] for ln in ordered])
    c4 = np.array([fig["lines"][ln]["C4_pln_k"] for ln in ordered])
    tot = c1 + c2 + c3 + c4

    f, ax = plt.subplots(figsize=(6.8, 3.8))
    ax.barh(y, c1, label="M1 Annealing", color="#142B47", height=0.58)
    ax.barh(y, c2, left=c1, label="M2 Grinding", color="#2E5A88", height=0.58)
    ax.barh(y, c3, left=c1 + c2, label="M3 Wavefront", color="#5B8FB9", height=0.58)
    ax.barh(y, c4, left=c1 + c2 + c3, label="M4 Slurry Loop", color="#C84B31", height=0.58)
    for i, t in enumerate(tot):
        fw = "bold" if ordered[i] == fig["winner"] else "normal"
        col = "#C84B31" if ordered[i] == fig["winner"] else "#1E293B"
        ax.text(t + 8, i, f"{t:.1f}", va="center", ha="left", fontsize=9.5, fontweight=fw, color=col)
    ax.set_yticks(y)
    ax.set_yticklabels(ordered, fontsize=9.5)
    ax.set_xlim(0, max(tot) * 1.18)
    ax.set_xlabel("Projected 2026 Non-Conformance Burden (PLN k / 1,000 Blanks)", fontsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.legend(loc="lower right", frameon=True, fontsize=8.5, ncol=2)
    f.tight_layout()
    return _fig_to_bytes(f)


def _chart_step_compare(lines, golden, rival1, rival2, lbl_g, lbl_r1, lbl_r2, ylabel):
    x = np.arange(len(lines))
    w = 0.26
    vals_all = [golden[ln] for ln in lines] + [rival1[ln] for ln in lines] + [rival2[ln] for ln in lines]
    ymax = max(vals_all) * 1.14
    f, ax = plt.subplots(figsize=(6.8, 3.85))
    ax.bar(x - w, [golden[ln] for ln in lines], width=w, label=lbl_g, color="#142B47")
    ax.bar(x, [rival1[ln] for ln in lines], width=w, label=lbl_r1, color="#C84B31", alpha=0.88)
    ax.bar(x + w, [rival2[ln] for ln in lines], width=w, label=lbl_r2, color="#94A3B8")
    ax.set_xticks(x)
    ax.set_xticklabels([ln.replace(" ", "\n") for ln in lines], fontsize=8.5)
    ax.set_ylim(0, ymax)
    ax.set_ylabel(ylabel, fontsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), frameon=False, fontsize=8.5, ncol=3)
    f.tight_layout()
    return _fig_to_bytes(f)


def _add_slide_chrome(slide, title, subtitle, page_num):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = RGB_BG

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = RGB_NAVY
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(12.2), Inches(0.45))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = _clean(title)
    p.font.name = "Calibri"
    p.font.size = Pt(21)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    sb = slide.shapes.add_textbox(Inches(0.55), Inches(0.60), Inches(12.2), Inches(0.35))
    sf = sb.text_frame
    sf.word_wrap = True
    sp = sf.paragraphs[0]
    sp.text = _clean(subtitle)
    sp.font.name = "Calibri"
    sp.font.size = Pt(11.5)
    sp.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(12.2), Inches(0.28))
    ff = ft.text_frame
    fp = ff.paragraphs[0]
    fp.text = f"{WD.ORG}  |  2026 Precision-Metrology Overhaul Review  |  Slide {page_num} of 7"
    fp.font.name = "Calibri"
    fp.font.size = Pt(9)
    fp.font.color.rgb = RGB_MUTED


def _add_card(slide, left, top, width, height, heading, bullets, accent=RGB_NAVY):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = RGB_CARD
    card.line.color.rgb = RGB_BORDER
    card.line.width = Pt(1)
    card.shadow.inherit = False

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.14), Inches(width - 0.36), Inches(height - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = _clean(heading)
    p0.font.name = "Calibri"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = accent
    p0.space_after = Pt(6)

    for b in bullets:
        p = tf.add_paragraph()
        cb = _clean(b)
        p.text = cb if (len(cb) > 2 and cb[0].isdigit() and cb[1] == ".") else ("- " + cb)
        p.font.name = "Calibri"
        p.font.size = Pt(10.5)
        p.font.color.rgb = RGB_INK
        p.space_after = Pt(5)


def write_pptx_deliverable(fig, out_dir):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    winner = fig["winner"]
    ru = fig["runner_up"]
    wl = fig["lines"][winner]
    rl = fig["lines"][ru]

    # SLIDE 1: Executive Overhaul Call Upfront
    s1 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s1,
        f"2026 Overhaul Decision: Assign Sole Slot to {winner}",
        f"Unrounded composite burden {wl['B_pln_k']:.2f} PLN k / 1,000 blanks (+{fig['winner_margin_pln_k']:.2f} PLN k over {ru}) | Closed 2023-2025 Archive",
        1,
    )
    # KPI strip
    kpis = [
        ("OVERHAUL SLOT", winner, f"{wl['B_pln_k']:.2f} PLN k / 1,000 blanks", RGB_CORAL),
        ("MARGIN VS #2", f"+{fig['winner_margin_pln_k']:.2f} PLN k", f"Runner-up: {ru} ({rl['B_pln_k']:.2f})", RGB_NAVY),
        ("ROBUSTNESS", f"0 / {fig['cartesian']['n_combinations']:,} Flips", f"Min Cartesian gap +{fig['cartesian']['min_margin_pln_k']:.2f} PLN k", RGB_STEEL),
        ("2025 HOLDOUT", f"{fig['falsification']['direct_ratio']:.1f}x Tighter", f"Composite error {fig['falsification']['golden_composite']:.1f} vs {fig['falsification']['direct_composite']:.1f}", RGB_NAVY),
    ]
    for idx, (k_lbl, k_val, k_sub, col) in enumerate(kpis):
        lx = 0.55 + idx * 3.12
        box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(lx), Inches(1.22), Inches(2.92), Inches(1.05))
        box.adjustments[0] = 0.08
        box.fill.solid(); box.fill.fore_color.rgb = RGB_CARD
        box.line.color.rgb = col; box.line.width = Pt(1.5)
        box.shadow.inherit = False
        tb = s1.shapes.add_textbox(Inches(lx + 0.14), Inches(1.28), Inches(2.65), Inches(0.92))
        tf = tb.text_frame; tf.word_wrap = True
        p0 = tf.paragraphs[0]; p0.text = k_lbl; p0.font.size = Pt(8.5); p0.font.bold = True; p0.font.color.rgb = RGB_MUTED
        p1 = tf.add_paragraph(); p1.text = k_val; p1.font.size = Pt(18); p1.font.bold = True; p1.font.color.rgb = col
        p2 = tf.add_paragraph(); p2.text = k_sub; p2.font.size = Pt(9); p2.font.color.rgb = RGB_INK

    s1.shapes.add_picture(_chart_stacked_burden(fig), Inches(0.55), Inches(2.45), width=Inches(7.35))
    _add_card(
        s1, 8.10, 2.45, 4.68, 4.45,
        "Why Standard Summaries Reverse the Call",
        [
            f"Recommendation: Overhaul {winner} ({wl['B_pln_k']:.2f} PLN k); retain {', '.join(fig['ordered_lines'][1:])} on standard 2026 calibration.",
            f"All-shortcut ranking picks {fig['routes']['rigorous']['winner']} ({fig['routes']['rigorous']['burden'][fig['routes']['rigorous']['winner']]:.1f}) and buries {winner} at #5 ({fig['routes']['rigorous']['burden'][winner]:.1f}).",
            "Missing any single defect-distribution inversion elevates a distinct wrong candidate to #1: Krakow Crown (S1), Tarnow Flint (S2), Gdansk Fluorite (S3), or Poznan Barium (S4).",
            "Every model choice is verified chronologically on observable 2025 outcomes (F1-F4) and holds across all 20,736 honest specification crosses.",
        ],
        accent=RGB_CORAL,
    )

    # SLIDE 2: Step 1 Kiln Annealing
    s2 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s2,
        "Step 1 (M1): Kiln Annealing Stress Birefringence (> 18.0 nm/cm)",
        "Shared-chamber cool-down quenches expand conditional variance asymmetrically while leaving mean birefringence unchanged",
        2,
    )
    st1 = fig["step1"]
    s2.shapes.add_picture(
        _chart_step_compare(LINES, st1["golden"], st1["shortcuts"]["piecewise_mean_homosked"],
                            st1["shortcuts"]["symmetric_abs_dT_var"],
                            "Asymmetric Location-Scale MLE", "Homoskedastic OLS", "Symmetric |dT| Var",
                            "2026 Exceedance (/1,000 Blanks)"),
        Inches(0.55), Inches(1.30), width=Inches(7.45),
    )
    _add_card(
        s2, 8.20, 1.30, 4.58, 5.50,
        "Key Distribution Findings & 2025 Check (F1)",
        [
            "In Kiln A, ratified 2026 campaigns alternate hot Krakow Crown runs (592 C) directly into cool Wroclaw Silica runs (534 C).",
            "Cool-down steps (u_dn > 0) show zero mean shift (beta_dn ~ 0) but inflate residual variance as sig0^2 + phi_dn * u_dn^2; warm-ups raise only mean.",
            f"Wroclaw Silica jumps to {st1['golden']['Wroclaw Silica']:.1f}/1k (vs homoskedastic {st1['shortcuts']['piecewise_mean_homosked']['Wroclaw Silica']:.1f}); Krakow Crown drops to {st1['golden']['Krakow Crown']:.1f}/1k (vs homoskedastic {st1['shortcuts']['piecewise_mean_homosked']['Krakow Crown']:.1f} and symmetric {st1['shortcuts']['symmetric_abs_dT_var']['Krakow Crown']:.1f}).",
            f"2025 Holdout F1: Ramp-regime RMSE drops 4.6x from {st1['f1']['homoskedastic_rmse']:.2f} (homoskedastic) and {st1['f1']['symmetric_var_rmse']:.2f} (sym |dT|) to {st1['f1']['golden_rmse']:.2f}/1k.",
            "All 12 asymmetric location-scale variants (MLE, WLS, Gamma-GLM, GAMLSS, Student-t, empirical residuals) hold Wroclaw Silica #1.",
        ],
    )

    # SLIDE 3: Step 2 Grinding Cracks
    s3 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s3,
        "Step 2 (M2): Grinding Sub-Surface Micro-Cracks (> 12.0 um)",
        "Crossing a slurry batch's certified ductile limit adds brittle fracture depth in levels rather than scaling multiplicatively in log space",
        3,
    )
    st2 = fig["step2"]
    s3.shapes.add_picture(
        _chart_step_compare(LINES, st2["golden"], st2["shortcuts"]["multiplicative_log_Y"],
                            st2["shortcuts"]["no_crossing_smooth"],
                            "Additive Convolution MLE", "Multiplicative log(Y)", "No-Crossing Smooth",
                            "2026 Exceedance (/1,000 Blanks)"),
        Inches(0.55), Inches(1.30), width=Inches(7.45),
    )
    _add_card(
        s3, 8.20, 1.30, 4.58, 5.50,
        "Key Distribution Findings & 2025 Check (F2)",
        [
            "Joining slurry_lot_certificates_2023_2025.csv separates ductile runs (v <= ductile_limit_ms) from brittle-crossing runs (v > ductile_limit_ms).",
            "Physical brittle fracture adds Delta_brit in microns (Y = Y_duc + Delta_brit), not a constant proportional multiplier on Y_duc.",
            f"Multiplicative log(Y) blows high-downfeed Tarnow Flint to {st2['shortcuts']['multiplicative_log_Y']['Tarnow Flint']:.1f}/1k (vs true {st2['golden']['Tarnow Flint']:.1f}) and understates Wroclaw Silica at {st2['shortcuts']['multiplicative_log_Y']['Wroclaw Silica']:.1f} (vs {st2['golden']['Wroclaw Silica']:.1f}), flipping #1 to Tarnow Flint.",
            f"2025 Holdout F2: Crossing downfeed-quartile RMSE improves 4.2x vs log(Y) ({st2['f2']['log_mult_rmse']:.2f} -> {st2['f2']['golden_rmse']:.2f}) and 8.4x vs smooth ({st2['f2']['no_cross_rmse']:.2f}).",
            "All 12 additive convolution specs (Normal, Gamma, LogNormal, empirical, MC, Huber, pooled ductile) agree tightly.",
        ],
    )

    # SLIDE 4: Step 3 Wavefront Stability
    s4 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s4,
        "Step 3 (M3): Sustained 3-Hour Wavefront-RMS Excursions (> 43.0 nm)",
        "Inverting the PLC CompMax-24h deadband historian separates true persistence from forward-fill plateau artifacts",
        4,
    )
    st3 = fig["step3"]
    s4.shapes.add_picture(
        _chart_step_compare(LINES, st3["golden"], st3["shortcuts"]["ffill_zoh_3h"],
                            st3["shortcuts"]["uncensored_ou_mle"],
                            "Censored-Markov AR(1)", "FFill / ZOH 3h", "Uncensored OU MLE",
                            "2026 Sustained 3h Rate (/1,000 hrs)"),
        Inches(0.55), Inches(1.30), width=Inches(7.45),
    )
    _add_card(
        s4, 8.20, 1.30, 4.58, 5.50,
        "Key Distribution Findings & 2025 Check (F3)",
        [
            "Interferometer events are exception-reported when |X_t - anchor| >= delta_g with a 24-hour CompMax heartbeat (delta_g = 5.4 to 13.5 nm across lines).",
            f"Forward-fill/ZOH holds transient single-hour spikes flat across Gdansk Fluorite's 13.5 nm deadband, inflating sustained 3h rate 4.2x ({st3['golden']['Gdansk Fluorite']:.1f} -> {st3['shortcuts']['ffill_zoh_3h']['Gdansk Fluorite']:.1f}) and flipping #1 to Gdansk Fluorite.",
            f"Uncensored irregular-time OU MLE omits deadband survival conditioning and distorts persistence across all six lines (Krakow Crown {st3['shortcuts']['uncensored_ou_mle']['Krakow Crown']:.1f} vs {st3['golden']['Krakow Crown']:.1f}).",
            f"2025 Holdout F3: Inter-event wait duration RMSE drops 20.1x vs uncensored OU ({st3['f3']['uncens_ou_wait_rmse']:.3f}h -> {st3['f3']['golden_wait_rmse']:.3f}h) and 5.9x vs ffill AR(1) ({st3['f3']['ffill_ar1_wait_rmse']:.3f}h).",
        ],
    )

    # SLIDE 5: Step 4 Slurry Loop Onset
    s5 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s5,
        "Step 4 (M4): Slurry-Loop Contamination Origin & Scratch Scrap",
        "Common-mode stripping and quiet-floor z-score onset separate upstream sources from sensitive downstream alarms",
        5,
    )
    st4 = fig["step4"]
    s5.shapes.add_picture(
        _chart_step_compare(LINES, st4["golden"], st4["shortcuts"]["initial_alarm_line"],
                            st4["shortcuts"]["demeaned_no_cm"],
                            "CM-Stripped Z-Onset", "Initial Alarm Line", "Demeaned No-CM",
                            "2026 Scratch Scrap (/1,000 Blanks)"),
        Inches(0.55), Inches(1.30), width=Inches(7.45),
    )
    _add_card(
        s5, 8.20, 1.30, 4.58, 5.50,
        "Key Distribution Findings & 2025 Check (F4)",
        [
            "Quiet-state slurry baselines vary 3.6x across lines (Wroclaw Silica 115 /ml vs Poznan Barium 415 /ml) beneath shared common-mode loop drift (SD ~ 34 /ml).",
            f"Upstream Wroclaw Silica plumes propagate 6-10h downstream and trip Poznan Barium's tighter QC alarm first, inflating Poznan Barium to {st4['shortcuts']['initial_alarm_line']['Poznan Barium']:.1f}/1k (vs {st4['golden']['Poznan Barium']:.1f}) and erasing Wroclaw Silica ({st4['shortcuts']['initial_alarm_line']['Wroclaw Silica']:.1f} vs {st4['golden']['Wroclaw Silica']:.1f}).",
            f"2025 Holdout F4: When the onset-attributed origin line shuts down for scheduled maintenance, downstream particle plumes clear {100*st4['f4']['golden_clearance_rate']:.1f}% of the time (0.0% false clearance, +{st4['f4']['golden_drop_z']:.2f} sigma drop) vs {100*st4['f4']['alarm_clearance_rate']:.1f}% ({100*st4['f4']['alarm_nonmatch_rate']:.1f}% false) for initial_alarm_line.",
        ],
    )

    # SLIDE 6: 2025 Validation & Sensitivity Summary
    s6 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s6,
        "2025 Out-of-Sample Verification & Specification Sensitivity",
        f"Every single shortcut fails 2025 validation and flips the overhaul winner; all {fig['cartesian']['n_combinations']:,} honest combinations confirm {winner}",
        6,
    )
    # Table of routes on left
    rows_rt = [
        ["Scenario / Specification", "Winner Called", "Wroclaw", "Tarnow", "Gdansk", "Krakow", "Poznan"],
        ["Golden (All 4 Inversions)", winner,
         f"{fig['routes']['golden']['burden']['Wroclaw Silica']:.1f}",
         f"{fig['routes']['golden']['burden']['Tarnow Flint']:.1f}",
         f"{fig['routes']['golden']['burden']['Gdansk Fluorite']:.1f}",
         f"{fig['routes']['golden']['burden']['Krakow Crown']:.1f}",
         f"{fig['routes']['golden']['burden']['Poznan Barium']:.1f}"],
        ["Drop S1 (Homoskedastic OLS)", fig["routes"]["lattice"]["S1"]["winner"],
         f"{fig['routes']['lattice']['S1']['burden']['Wroclaw Silica']:.1f}",
         f"{fig['routes']['lattice']['S1']['burden']['Tarnow Flint']:.1f}",
         f"{fig['routes']['lattice']['S1']['burden']['Gdansk Fluorite']:.1f}",
         f"{fig['routes']['lattice']['S1']['burden']['Krakow Crown']:.1f}",
         f"{fig['routes']['lattice']['S1']['burden']['Poznan Barium']:.1f}"],
        ["Drop S2 (Log-Scale Mult.)", fig["routes"]["lattice"]["S2"]["winner"],
         f"{fig['routes']['lattice']['S2']['burden']['Wroclaw Silica']:.1f}",
         f"{fig['routes']['lattice']['S2']['burden']['Tarnow Flint']:.1f}",
         f"{fig['routes']['lattice']['S2']['burden']['Gdansk Fluorite']:.1f}",
         f"{fig['routes']['lattice']['S2']['burden']['Krakow Crown']:.1f}",
         f"{fig['routes']['lattice']['S2']['burden']['Poznan Barium']:.1f}"],
        ["Drop S3 (FFill / ZOH 3h)", fig["routes"]["lattice"]["S3"]["winner"],
         f"{fig['routes']['lattice']['S3']['burden']['Wroclaw Silica']:.1f}",
         f"{fig['routes']['lattice']['S3']['burden']['Tarnow Flint']:.1f}",
         f"{fig['routes']['lattice']['S3']['burden']['Gdansk Fluorite']:.1f}",
         f"{fig['routes']['lattice']['S3']['burden']['Krakow Crown']:.1f}",
         f"{fig['routes']['lattice']['S3']['burden']['Poznan Barium']:.1f}"],
        ["Drop S4 (Initial Alarm Line)", fig["routes"]["lattice"]["S4"]["winner"],
         f"{fig['routes']['lattice']['S4']['burden']['Wroclaw Silica']:.1f}",
         f"{fig['routes']['lattice']['S4']['burden']['Tarnow Flint']:.1f}",
         f"{fig['routes']['lattice']['S4']['burden']['Gdansk Fluorite']:.1f}",
         f"{fig['routes']['lattice']['S4']['burden']['Krakow Crown']:.1f}",
         f"{fig['routes']['lattice']['S4']['burden']['Poznan Barium']:.1f}"],
        ["All-Shortcut Rigorous Route", fig["routes"]["rigorous"]["winner"],
         f"{fig['routes']['rigorous']['burden']['Wroclaw Silica']:.1f}",
         f"{fig['routes']['rigorous']['burden']['Tarnow Flint']:.1f}",
         f"{fig['routes']['rigorous']['burden']['Gdansk Fluorite']:.1f}",
         f"{fig['routes']['rigorous']['burden']['Krakow Crown']:.1f}",
         f"{fig['routes']['rigorous']['burden']['Poznan Barium']:.1f}"],
    ]
    tbl_s = s6.shapes.add_table(len(rows_rt), 7, Inches(0.55), Inches(1.32), Inches(12.23), Inches(3.25)).table
    cw = [3.43, 1.80, 1.40, 1.40, 1.40, 1.40, 1.40]
    for ci, w_in in enumerate(cw):
        tbl_s.columns[ci].width = Inches(w_in)
    for ri, rdata in enumerate(rows_rt):
        for ci, val in enumerate(rdata):
            cell = tbl_s.cell(ri, ci)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Calibri"
            p.font.size = Pt(10 if ri > 0 else 10.5)
            p.font.bold = (ri in (0, 1))
            p.alignment = PP_ALIGN.LEFT if ci <= 1 else PP_ALIGN.RIGHT
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = RGB_NAVY
                p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            elif ri == 1:
                cell.fill.fore_color.rgb = RGBColor(0xFD, 0xEC, 0xE8)
                p.font.color.rgb = RGB_CORAL if ci <= 2 else RGB_INK
            else:
                cell.fill.fore_color.rgb = RGB_CARD if ri % 2 == 0 else RGBColor(0xF1, 0xF5, 0xF9)
                p.font.color.rgb = RGB_INK

    _add_card(
        s6, 0.55, 4.78, 6.00, 2.15,
        "2025 Observable Falsification Summary (F1-F4)",
        [
            f"F1 Ramp-regime RMSE: {st1['f1']['golden_rmse']:.2f} vs {st1['f1']['homoskedastic_rmse']:.2f} ({fig['falsification']['f1_homosked_ratio']:.1f}x better)",
            f"F2 Quartile crossing RMSE: {st2['f2']['golden_rmse']:.2f} vs {st2['f2']['log_mult_rmse']:.2f} ({fig['falsification']['f2_logmult_ratio']:.1f}x better)",
            f"F3 Historian wait RMSE: {st3['f3']['golden_wait_rmse']:.3f}h vs {st3['f3']['uncens_ou_wait_rmse']:.3f}h ({fig['falsification']['f3_ou_ratio']:.1f}x better)",
            f"F4 Shutdown clearance: {st4['f4']['golden_clearance_pct']:.1f}% ({st4['f4']['golden_nonmatch_pct']:.1f}% false) vs {st4['f4']['alarm_clearance_pct']:.1f}% ({st4['f4']['alarm_nonmatch_pct']:.1f}% false)",
        ],
    )
    pt_margins = [p["margin_pln_k"] for p in fig["perturbations"]]
    _add_card(
        s6, 6.78, 4.78, 6.00, 2.15,
        "Determinism & Perturbation Invariance",
        [
            f"Full 12x12x12x12 = {fig['cartesian']['n_combinations']:,} Cartesian honest crosses: {fig['cartesian']['flips']} flips.",
            f"Worst-case Cartesian margin: +{fig['cartesian']['min_margin_pln_k']:.2f} PLN k ({winner} vs {fig['cartesian']['worst_challenger']}).",
            f"All 8 unit-weight +/- 10% perturbations (W1-W4) retain {winner} #1 (margins +{min(pt_margins):.1f} to +{max(pt_margins):.1f} PLN k).",
            "Commercial electricity tariff and cullet/pad stockroom files properly excluded per Notice section 3.1.",
        ],
        accent=RGB_STEEL,
    )

    # SLIDE 7: Final Decision Table & 2026 Overhaul Action Plan
    s7 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s7,
        f"Final 2026 Overhaul Schedule & Action Plan: Prioritize {winner}",
        "Executive vote table aligned exactly with kzop_2026_overhaul_selection_workbook.xlsx",
        7,
    )
    rows_f = [["Rank", "Line", "M1 (/1k)", "M2 (/1k)", "M3 (/1k)", "M4 (/1k)", "B_g (PLN k)", "Gap vs #1", "2026 Action"]]
    for ln in fig["ordered_lines"]:
        lt = fig["lines"][ln]
        rows_f.append([
            str(lt["rank"]), ln, f"{lt['M1']:.2f}", f"{lt['M2']:.2f}", f"{lt['M3']:.2f}", f"{lt['M4']:.2f}",
            f"{lt['B_pln_k']:.2f}", f"{lt['gap_vs_winner_pln_k']:+.2f}" if lt["rank"] > 1 else "0.00",
            "OVERHAUL 2026" if ln == winner else "RETAIN STANDARD",
        ])
    tbl_f = s7.shapes.add_table(len(rows_f), 9, Inches(0.55), Inches(1.30), Inches(12.23), Inches(3.20)).table
    cwf = [0.75, 1.95, 1.15, 1.15, 1.15, 1.15, 1.48, 1.35, 2.10]
    for ci, w_in in enumerate(cwf):
        tbl_f.columns[ci].width = Inches(w_in)
    for ri, rdata in enumerate(rows_f):
        for ci, val in enumerate(rdata):
            cell = tbl_f.cell(ri, ci)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Calibri"
            p.font.size = Pt(10.5)
            p.font.bold = (ri in (0, 1))
            p.alignment = PP_ALIGN.CENTER if ci in (0, 8) else (PP_ALIGN.LEFT if ci == 1 else PP_ALIGN.RIGHT)
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = RGB_NAVY
                p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            elif ri == 1:
                cell.fill.fore_color.rgb = RGBColor(0xFD, 0xEC, 0xE8)
                p.font.color.rgb = RGB_CORAL if ci in (1, 6, 8) else RGB_INK
            else:
                cell.fill.fore_color.rgb = RGB_CARD if ri % 2 == 0 else RGBColor(0xF1, 0xF5, 0xF9)
                p.font.color.rgb = RGB_INK

    _add_card(
        s7, 0.55, 4.72, 12.23, 2.20,
        f"Engineering Execution Priorities for {winner} Overhaul Slot",
        [
            f"1. Annealing thermal stabilization (Kiln A): add controlled soak-ramp buffer between 592 C Krakow Crown and 534 C Wroclaw Silica runs to eliminate quench-driven birefringence variance ({wl['C1_pln_k']:.1f} PLN k burden).",
            f"2. Grinding brittle-regime mitigation: recalibrate wheel speed vs certified slurry ductile limits on Wroclaw Silica's 2026 Fused Silica campaigns ({wl['C2_pln_k']:.1f} PLN k burden).",
            f"3. Interferometer drift & upstream slurry filtration: upgrade Wroclaw Silica's continuous wavefront feedback loop ({wl['C3_pln_k']:.1f} PLN k) and upstream recirculating manifold micro-filtration ({wl['C4_pln_k']:.1f} PLN k) to prevent loop-wide downstream scratch propagation.",
        ],
        accent=RGB_CORAL,
    )

    out_path = os.path.join(out_dir, WD.GOLDEN_FILES["deck"])
    prs.save(out_path)
    PP.normalize_pptx(
        out_path,
        creator=WD.PEOPLE["director"],
        last_by=WD.PEOPLE["director"],
        created="2026-01-09T09:10:00Z",
        modified="2026-01-09T10:19:44Z",
        title="KZOP 2026 Precision-Metrology Overhaul Executive Briefing",
        company=WD.ORG,
        revision=5,
        total_time=78,
    )
    return out_path


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    p_xlsx = write_xlsx_deliverable(fig, GOLDEN_DIR)
    p_pptx = write_pptx_deliverable(fig, GOLDEN_DIR)
    PP.own_mtimes(GOLDEN_DIR, WD.GOLDEN_MTIMES)
    print(f"Wrote {p_xlsx} ({os.path.getsize(p_xlsx):,} bytes)")
    print(f"Wrote {p_pptx} ({os.path.getsize(p_pptx):,} bytes)")


if __name__ == "__main__":
    main()
