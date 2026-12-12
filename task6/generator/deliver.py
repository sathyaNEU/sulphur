#!/usr/bin/env python3
"""task6/generator/deliver.py (Architecture 16): Build the two requested golden deliverables
under task6/golden/ strictly from task6/generator/figures.json:
  1. pohjola_2026_surcharge_dials.json (machine-readable billing feed)
  2. pohjola_2026_distribution_workbook.xlsx (8 plain-named formula-linked sheets + chart,
     via postprocess.normalize_ooxml with excel=True and zero newlines inside cells)
Zero house-template tab prefixes, zero em/en dashes, distinct post-as_of Europe/Helsinki stamps.
"""
import json
import os
import shutil
import sys

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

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

STREAMS = WD.STREAMS

# Pohjola palette: Nordic pine / fjord slate / warm ochre / muted rust
HEX_PINE = "1B3B4B"
HEX_SLATE = "2F5D73"
HEX_PALE = "EAF1F5"
HEX_ZEBRA = "F6F9FB"
HEX_BORDER = "C4D1DC"
HEX_30_BG = "FADBD8"
HEX_24_BG = "FCF3CF"
HEX_18_BG = "E8F6F3"
HEX_12_BG = "EBF5FB"

THIN = Side(border_style="thin", color=HEX_BORDER)
MED_PINE = Side(border_style="medium", color=HEX_PINE)
B_CELL = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
B_HDR = Border(left=THIN, right=THIN, top=MED_PINE, bottom=MED_PINE)

F_TITLE = Font(name="Calibri", size=14, bold=True, color=HEX_PINE)
F_SUB = Font(name="Calibri", size=10, italic=True, color="465A69")
F_CALL = Font(name="Calibri", size=10.5, bold=True, color=HEX_PINE)
F_SEC = Font(name="Calibri", size=11, bold=True, color=HEX_SLATE)
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_BODY = Font(name="Calibri", size=10, color="1F2933")
F_BOLD = Font(name="Calibri", size=10, bold=True, color="1F2933")
F_NOTE = Font(name="Calibri", size=9, italic=True, color="52606D")

FILL_HDR = PatternFill("solid", fgColor=HEX_PINE)
FILL_PALE = PatternFill("solid", fgColor=HEX_PALE)
FILL_ZEBRA = PatternFill("solid", fgColor=HEX_ZEBRA)
FILL_DIAL = {
    "EUR 30/kt": PatternFill("solid", fgColor=HEX_30_BG),
    "EUR 24/kt": PatternFill("solid", fgColor=HEX_24_BG),
    "EUR 18/kt": PatternFill("solid", fgColor=HEX_18_BG),
    "EUR 12/kt": PatternFill("solid", fgColor=HEX_12_BG),
}


def _clean_text(s):
    if not isinstance(s, str):
        return s
    out = s.replace("\n", " ").replace("\r", " ").replace("\u2014", " - ").replace("\u2013", "-")
    return " ".join(out.split())


def _style_header(ws, row_idx, ncols):
    ws.row_dimensions[row_idx].height = 24
    for c in range(1, ncols + 1):
        cell = ws.cell(row_idx, c)
        cell.font = F_HDR
        cell.fill = FILL_HDR
        cell.border = B_HDR
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _style_row(ws, row_idx, ncols, fmts=None, fill=None, bold=False):
    ws.row_dimensions[row_idx].height = 19
    for c in range(1, ncols + 1):
        cell = ws.cell(row_idx, c)
        cell.font = F_BOLD if bold else F_BODY
        cell.border = B_CELL
        if fill is not None:
            cell.fill = fill
        elif row_idx % 2 == 1:
            cell.fill = FILL_ZEBRA
        if fmts and c in fmts:
            cell.number_format = fmts[c]
            cell.alignment = Alignment(horizontal="right", vertical="center")
        elif isinstance(cell.value, (int, float)):
            cell.alignment = Alignment(horizontal="right", vertical="center")
        else:
            cell.alignment = Alignment(horizontal="left", vertical="center")


def _set_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def _setup_sheet(ws, title, subtitle, freeze="A6"):
    ws.views.sheetView[0].showGridLines = True
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws["A1"] = _clean_text(title)
    ws["A1"].font = F_TITLE
    ws.row_dimensions[1].height = 22
    ws["A2"] = _clean_text(subtitle)
    ws["A2"].font = F_SUB
    ws.row_dimensions[2].height = 17
    if freeze:
        ws.freeze_panes = freeze


def _call_sentence(fig):
    g = fig["dial_groups"]
    d30 = " and ".join(g["EUR 30/kt"])
    d24 = ", ".join(g["EUR 24/kt"])
    d18 = ", ".join(g["EUR 18/kt"][:-1]) + ", and " + g["EUR 18/kt"][-1]
    return (
        f"For 2026 under the {WD.SPEC_NAME}, set quality-guarantee surcharge dials to EUR 30/kt "
        f"for {d30}, EUR 24/kt for {d24}, and EUR 18/kt for {d18} (no stream qualifies for EUR 12/kt)."
    )


def write_json_deliverable(fig, out_dir):
    call_text = _call_sentence(fig)
    S = fig["streams"]
    FAL = fig["falsification"]
    CL = fig["cleaning"]

    payload = {
        "organization": WD.ORG,
        "specification": WD.SPEC_NAME,
        "plan_year": WD.PLAN_YEAR,
        "as_of_date": WD.AS_OF,
        "archive_window": f"{WD.ARCHIVE_START} to {WD.ARCHIVE_END}",
        "ratified_schedule_date": WD.RATIFIED_DATE,
        "recommendation": call_text,
        "tariff_rule": {
            "composite_formula": "E_g = 0.042 * R1_g + 0.055 * R2_g + 0.055 * R3_g (unrounded EUR/kt)",
            "weights_eur_kt": {"R1_barge_lot_impurity": WD.W1, "R2_stale_fallback_hours": WD.W2, "R3_chute_offgrade_rate": WD.W3},
            "dial_boundaries_eur_kt": {
                "EUR 12/kt": "E_g < 12.0",
                "EUR 18/kt": "12.0 <= E_g < 18.0",
                "EUR 24/kt": "18.0 <= E_g < 24.0",
                "EUR 30/kt": "E_g >= 24.0",
            },
        },
        "dial_summary": fig["dial_groups"],
        "streams": [
            {
                "stream_name": s,
                "site": S[s]["site"],
                "silo_unit": S[s]["silo"],
                "planned_volume_kt_2026": S[s]["planned_kt_2026"],
                "ratified_cache_ttl_2026_hours": S[s]["ratified_ttl_2026_h"],
                "surcharge_dial_2026": S[s]["dial_2026"],
                "surcharge_dial_eur_per_kt": S[s]["dial_eur_kt"],
                "unrounded_composite_exposure_eur_per_kt": S[s]["composite_E_eur_kt"],
                "nearest_boundary_eur_per_kt": S[s]["nearest_boundary_eur_kt"],
                "boundary_margin_eur_per_kt": S[s]["boundary_margin_eur_kt"],
                "cartesian_worst_margin_eur_per_kt": S[s]["cartesian_worst_margin_eur_kt"],
                "component_rates_2026": {
                    "barge_lot_impurity_rejection_per_1000_lots": S[s]["s1_golden"],
                    "stale_certificate_fallback_hours_per_1000_analyzer_hours": S[s]["s2_golden"],
                    "silo_chute_offgrade_discharge_per_1000_kt": S[s]["s3_golden"],
                },
                "component_exposures_eur_per_kt": {
                    "barge_lot_impurity": S[s]["comp1_eur_kt"],
                    "stale_certificate_fallback": S[s]["comp2_eur_kt"],
                    "silo_chute_offgrade_discharge": S[s]["comp3_eur_kt"],
                },
                "specification_bands": {
                    "barge_lot_impurity_per_1000_lots": S[s]["s1_band"],
                    "stale_certificate_fallback_per_1000_analyzer_hours": S[s]["s2_band"],
                    "silo_chute_offgrade_per_1000_kt": S[s]["s3_band"],
                },
            }
            for s in sorted(STREAMS, key=lambda x: -S[x]["composite_E_eur_kt"])
        ],
        "chronological_2025_checks": {
            "F1_barge_v8_exceedance_rmse_per_1000": FAL["F1_2025_v8_rmse_per_1k"],
            "F2_fallback_L4h_rate_rmse_per_1000h": FAL["F2_2025_L4_rmse_per_1kh"],
            "F3_divergent_layer_chute_rmse_per_1000kt": FAL["F3_2025_divlayer_rmse_per_1k"],
            "composite_error_ratios_vs_golden": FAL["composite_ratios"],
        },
        "specification_sensitivity_summary": {
            "single_step_variants_tested": 36,
            "cartesian_crosses_tested": fig["cartesian_check"]["total_crosses"],
            "dial_flips_across_cartesian_crosses": fig["cartesian_check"]["flips"],
            "worst_cartesian_margin_eur_per_kt": fig["cartesian_check"]["worst_margin_eur_kt"],
            "worst_cartesian_stream": fig["cartesian_check"]["worst_stream"],
        },
        "archive_reconciliation": CL,
        "excluded_auxiliary_files": list(WD.DISTRACTOR_FILES),
    }

    out_path = os.path.join(out_dir, WD.GOLDEN_FILES["json"])
    txt = json.dumps(payload, indent=2) + "\n"
    assert "\u2014" not in txt and "\u2013" not in txt
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(txt)
    return out_path


def write_xlsx_deliverable(fig, out_dir):
    wb = openpyxl.Workbook()
    S = fig["streams"]
    CL = fig["cleaning"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    call_text = _call_sentence(fig)
    ordered = sorted(STREAMS, key=lambda x: -S[x]["composite_E_eur_kt"])

    # ------------------------------------------------------------------
    # TAB 1: Surcharge Dials (Decision summary, live formulas linking to Tabs 3-5)
    # ------------------------------------------------------------------
    ws = wb.active
    ws.title = "Surcharge Dials"
    _setup_sheet(
        ws,
        "Pohjola Massatutkimus Oy - 2026 Quality-Guarantee Surcharge Dials",
        "Unrounded composite exposure E_g = 0.042*R1 + 0.055*R2 + 0.055*R3 evaluated against 12 / 18 / 24 EUR/kt tariff cuts",
        freeze="A7",
    )
    ws.merge_cells("A4:M4")
    ws["A4"] = _clean_text(call_text)
    ws["A4"].font = F_CALL
    ws["A4"].fill = FILL_PALE
    ws["A4"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[4].height = 26

    headers = [
        "Mineral Stream", "Primary Site", "Planned 2026 kt",
        "Barge Impurity R1 (/1k lots)", "Cache Fallback R2 (h/1k h)", "Chute Off-Grade R3 (/1k kt)",
        "R1 Charge (EUR/kt)", "R2 Charge (EUR/kt)", "R3 Charge (EUR/kt)",
        "Composite E_g (EUR/kt)", "2026 Surcharge Dial", "Nearest Cut (EUR/kt)", "Margin (EUR/kt)",
    ]
    for c, h in enumerate(headers, 1):
        ws.cell(6, c, h)
    _style_header(ws, 6, len(headers))

    # Row lookup maps for tabs 3, 4, 5 (rows 7..12 in canonical STREAMS order)
    s_row_map = {s: 7 + idx for idx, s in enumerate(STREAMS)}
    fmts_t1 = {
        3: "#,##0.0", 4: "0.00", 5: "0.00", 6: "0.00",
        7: "0.00", 8: "0.00", 9: "0.00", 10: "0.00", 12: "0.0", 13: "0.00",
    }
    for i, s in enumerate(ordered, 7):
        src_r = s_row_map[s]
        ws.cell(i, 1, s)
        ws.cell(i, 2, S[s]["site"])
        ws.cell(i, 3, S[s]["planned_kt_2026"])
        ws.cell(i, 4, f"='Barge Lot Impurity'!F{src_r}")
        ws.cell(i, 5, f"='Analyzer Cache Fallback'!H{src_r}")
        ws.cell(i, 6, f"='Silo Chute Discharge'!I{src_r}")
        ws.cell(i, 7, f"=0.042*D{i}")
        ws.cell(i, 8, f"=0.055*E{i}")
        ws.cell(i, 9, f"=0.055*F{i}")
        ws.cell(i, 10, f"=SUM(G{i}:I{i})")
        ws.cell(i, 11, f'=IF(J{i}<12,"EUR 12/kt",IF(J{i}<18,"EUR 18/kt",IF(J{i}<24,"EUR 24/kt","EUR 30/kt")))')
        ws.cell(i, 12, f"=IF(ABS(J{i}-12)<=MIN(ABS(J{i}-18),ABS(J{i}-24)),12,IF(ABS(J{i}-18)<=ABS(J{i}-24),18,24))")
        ws.cell(i, 13, f"=ABS(J{i}-L{i})")
        _style_row(ws, i, len(headers), fmts=fmts_t1, fill=FILL_DIAL[S[s]["dial_2026"]])

    # Portfolio summary row
    ws.cell(13, 1, "Six-Stream Total / Volume-Weighted Mean")
    ws.cell(13, 2, "Tampere & Turku")
    ws.cell(13, 3, "=SUM(C7:C12)")
    ws.cell(13, 4, "=SUMPRODUCT(C7:C12,D7:D12)/C13")
    ws.cell(13, 5, "=SUMPRODUCT(C7:C12,E7:E12)/C13")
    ws.cell(13, 6, "=SUMPRODUCT(C7:C12,F7:F12)/C13")
    ws.cell(13, 7, "=SUMPRODUCT(C7:C12,G7:G12)/C13")
    ws.cell(13, 8, "=SUMPRODUCT(C7:C12,H7:H12)/C13")
    ws.cell(13, 9, "=SUMPRODUCT(C7:C12,I7:I12)/C13")
    ws.cell(13, 10, "=SUMPRODUCT(C7:C12,J7:J12)/C13")
    ws.cell(13, 11, "2x30, 1x24, 3x18")
    ws.cell(13, 12, "")
    ws.cell(13, 13, "=MIN(M7:M12)")
    _style_row(ws, 13, len(headers), fmts=fmts_t1, fill=FILL_PALE, bold=True)

    # Stacked bar chart of component EUR/kt exposure by mineral stream
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "stacked"
    chart.overlap = 100
    chart.title = "Dolomite Gravel (EUR 27.23/kt) and Talc Powder (EUR 26.60/kt) clear EUR 24/kt; Quartz Sand lands at EUR 24/kt"
    chart.y_axis.title = "EUR per kilotonne"
    chart.x_axis.title = "Mineral Stream"
    data_ref = Reference(ws, min_col=7, max_col=9, min_row=6, max_row=12)
    cats_ref = Reference(ws, min_col=1, min_row=7, max_row=12)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 22
    chart.height = 10.5
    ws.add_chart(chart, "A15")
    _set_widths(ws, [21, 16, 15, 16, 16, 16, 15, 15, 15, 16, 16, 14, 14])

    # ------------------------------------------------------------------
    # TAB 2: Archive Audit
    # ------------------------------------------------------------------
    ws2 = wb.create_sheet("Archive Audit")
    _setup_sheet(
        ws2,
        "Archive Reconciliation and Conformance Control Table",
        "Jan 2023 through Sep 2025 archive close (1,004 days); single primary-key deduplication and RATIFIED 2026 schedule filtering",
        freeze="A6",
    )
    h2 = ["Source File", "Category", "Raw Rows", "Duplicates / Superseded Removed", "Conformed Rows Used", "Disposition and Notes"]
    for c, h in enumerate(h2, 1):
        ws2.cell(5, c, h)
    _style_header(ws2, 5, len(h2))
    audit_rows = [
        (WD.FILES["lot_assays"], "Quality CSV", CL["assays_raw_rows"], CL["assays_dups_removed"], CL["assays_unique_lots"], "Primary barge-lot impurity assays deduplicated once on lot_id"),
        (WD.FILES["sampling_logs"], "Operations CSV", CL["sampling_raw_rows"], CL["sampling_dups_removed"], CL["sampling_unique_lots"], f"UTF-8 BOM stripped, {CL['sampling_fi_date_rows']} Finnish DD.MM.YYYY dates parsed, whitespace trimmed, joined 1:1 on lot_id"),
        (WD.FILES["fallback"], "Controls CSV", CL["fallback_raw_rows"], CL["fallback_dups_removed"], CL["fallback_unique_spells"], "Stale-certificate fallback spells deduplicated once on spell_id and matched to active UTC config window"),
        (WD.FILES["cache_cfg"], "Controls CSV", CL["cache_cfg_rows"], 0, CL["cache_cfg_rows"], "120 contiguous UTC windows x 6 streams x 4 active analyzers (96,384 analyzer-hours per stream)"),
        (WD.FILES["silo_daily"], "Production CSV", CL["silo_raw_rows"], CL["silo_dups_removed"], CL["silo_unique_days"], "Daily silo discharge quality deduplicated once on discharge_day_id (1,004 days x 6 streams)"),
        (WD.FILES["kiln_batches"], "Production CSV", CL["kiln_raw_rows"], CL["kiln_dups_removed"], CL["kiln_unique_batches"], "Kiln batch records deduplicated once on batch_id; daily bulk averages reconcile to silo_daily"),
        (WD.FILES["quarry_2026"], "Geology CSV", CL["quarry_2026_cores"], 0, CL["quarry_2026_cores"], "1,800 exploration core assays per stream defining 2026 joint (density, contaminant) profile"),
        (WD.FILES["schedule_2026"], "Schedule CSV", CL["schedule_raw_rows"], CL["schedule_prelim_excluded"], CL["schedule_ratified_rows"], "Filtered strictly to RATIFIED (2025-10-14); 6 superseded PRELIMINARY (2025-08-29) rows excluded"),
        (WD.FILES["dist_rail"], "Logistics CSV", 132, 132, 0, "Excluded per tariff specification: rail freight corridors sit outside quality-guarantee exposure"),
        (WD.FILES["dist_energy"], "Finance XLSX", 102, 102, 0, "Excluded per tariff specification: electricity and coastal bunker ledgers sit outside quality exposure"),
    ]
    for idx, r in enumerate(audit_rows, 6):
        for c, val in enumerate(r, 1):
            ws2.cell(idx, c, val)
        _style_row(ws2, idx, len(h2), fmts={3: "#,##0", 4: "#,##0", 5: "#,##0"})
    _set_widths(ws2, [44, 15, 13, 22, 18, 68])

    # ------------------------------------------------------------------
    # TAB 3: Barge Lot Impurity (Step 1)
    # ------------------------------------------------------------------
    ws3 = wb.create_sheet("Barge Lot Impurity")
    _setup_sheet(
        ws3,
        "Commercial 64-Tonne Barge-Lot Impurity Rejection Model (Step 1)",
        "Heteroskedastic variance-component deconvolution Var(Y | v) = tau^2 + sigma^2 / v across v in {1, 2, 4, 8} 2-kg spears to true barge grade (> 14.0)",
        freeze="A7",
    )
    h3 = [
        "Mineral Stream", "Fitted Mean mu", "Lot SD tau", "Spear SD sigma", "Stream ICC",
        "True Barge Rate R1 (/1k)", "Band Low", "Band High",
        "Raw Empirical (/1k)", "Block Bootstrap (/1k)", "v=8 Only (/1k)", "Pooled ICC (/1k)",
        "Mean Slope on Spears (t-stat)",
    ]
    for c, h in enumerate(h3, 1):
        ws3.cell(6, c, h)
    _style_header(ws3, 6, len(h3))
    fmts3 = {2: "0.000", 3: "0.000", 4: "0.000", 5: "0.000", 6: "0.00", 7: "0.00", 8: "0.00", 9: "0.00", 10: "0.00", 11: "0.00", 12: "0.00", 13: "0.00"}
    for idx, s in enumerate(STREAMS, 7):
        r = S[s]
        p = r["s1_params"]
        vals = [
            s, p["mu_hat"], p["tau_hat"], p["sigma_hat"], p["icc"],
            r["s1_golden"], r["s1_band"][0], r["s1_band"][1],
            r["s1_emp"], r["s1_boot"], r["s1_v8"], r["s1_pooled_icc"],
            p["mean_slope_t"],
        ]
        for c, v in enumerate(vals, 1):
            ws3.cell(idx, c, v)
        _style_row(ws3, idx, len(h3), fmts=fmts3)

    # Variant table below
    ws3.cell(15, 1, "Step 1 Defensible Specification Battery (12 Estimators, per 1,000 lots)").font = F_SEC
    for c, h in enumerate(["Estimator Variant"] + STREAMS, 1):
        ws3.cell(16, c, h)
    _style_header(ws3, 16, 7)
    for idx, vrec in enumerate(fig["variants_s1"], 17):
        ws3.cell(idx, 1, vrec["name"])
        for c, s in enumerate(STREAMS, 2):
            ws3.cell(idx, c, vrec["values"][s])
        _style_row(ws3, idx, 7, fmts={c: "0.00" for c in range(2, 8)})
    _set_widths(ws3, [46, 14, 14, 14, 13, 18, 12, 12, 15, 17, 13, 14, 22])

    # ------------------------------------------------------------------
    # TAB 4: Analyzer Cache Fallback (Step 2)
    # ------------------------------------------------------------------
    ws4 = wb.create_sheet("Analyzer Cache Fallback")
    _setup_sheet(
        ws4,
        "2026 Stale-Certificate Fallback Hours Model (Step 2)",
        "Left-truncated renewal MLE over 96,384 analyzer-hours per stream across L in {4, 6, 9, 12} h projected to ratified 2026 TTLs",
        freeze="A7",
    )
    h4 = [
        "Mineral Stream", "Ratified 2026 TTL (h)", "Observed Spells", "Analyzer Hours",
        "Arrival Rate lambda (/1k h)", "Log-Duration mu_D", "Log-Duration sigma_D",
        "2026 Fallback R2 (h/1k h)", "Band Low", "Band High",
        "Raw Pooled", "Linear TTL OLS", "Log-Linear GLM", "Untruncated Fit",
    ]
    for c, h in enumerate(h4, 1):
        ws4.cell(6, c, h)
    _style_header(ws4, 6, len(h4))
    fmts4 = {
        2: "0.0", 3: "#,##0", 4: "#,##0.0", 5: "0.00", 6: "0.000", 7: "0.000",
        8: "0.00", 9: "0.00", 10: "0.00", 11: "0.00", 12: "0.00", 13: "0.00", 14: "0.00",
    }
    for idx, s in enumerate(STREAMS, 7):
        r = S[s]
        p = r["s2_params"]
        vals = [
            s, r["ratified_ttl_2026_h"], p["observed_spells"], p["analyzer_hours"],
            p["lambda_per_1000h"], p["mu_log_D"], p["sigma_log_D"],
            r["s2_golden"], r["s2_band"][0], r["s2_band"][1],
            r["s2_raw"], r["s2_linear"], r["s2_log_linear"], r["s2_untruncated"],
        ]
        for c, v in enumerate(vals, 1):
            ws4.cell(idx, c, v)
        _style_row(ws4, idx, len(h4), fmts=fmts4)

    ws4.cell(15, 1, "Step 2 Defensible Specification Battery (12 Estimators, hours per 1,000 analyzer hours)").font = F_SEC
    for c, h in enumerate(["Estimator Variant"] + STREAMS, 1):
        ws4.cell(16, c, h)
    _style_header(ws4, 16, 7)
    for idx, vrec in enumerate(fig["variants_s2"], 17):
        ws4.cell(idx, 1, vrec["name"])
        for c, s in enumerate(STREAMS, 2):
            ws4.cell(idx, c, vrec["values"][s])
        _style_row(ws4, idx, 7, fmts={c: "0.00" for c in range(2, 8)})
    _set_widths(ws4, [44, 16, 14, 15, 18, 14, 15, 18, 12, 12, 13, 14, 14, 15])

    # ------------------------------------------------------------------
    # TAB 5: Silo Chute Discharge (Step 3)
    # ------------------------------------------------------------------
    ws5 = wb.create_sheet("Silo Chute Discharge")
    _setup_sheet(
        ws5,
        "2026 Silo-Chute Off-Grade Discharge Model (Step 3)",
        "Stratified vertical-silo density-layer receptor mixing projected onto marginal-invariant 2026 quarry bench assays",
        freeze="A7",
    )
    h5 = [
        "Mineral Stream", "Intercept", "Light (<1300) Slope", "Mid (1300-1600) Slope", "Dense (>=1600) Slope",
        "Stratified R2", "Bulk-Only R2", "Hist vs 2026 Corr(rho, ppm)",
        "2026 Chute R3 (/1k kt)", "Band Low", "Band High",
        "Bulk Seasonal OLS", "Bulk + Density OLS", "Pooled Layers",
    ]
    for c, h in enumerate(h5, 1):
        ws5.cell(6, c, h)
    _style_header(ws5, 6, len(h5))
    fmts5 = {
        2: "0.00", 3: "0.000", 4: "0.000", 5: "0.000", 6: "0.000", 7: "0.000",
        9: "0.00", 10: "0.00", 11: "0.00", 12: "0.00", 13: "0.00", 14: "0.00",
    }
    for idx, s in enumerate(STREAMS, 7):
        r = S[s]
        p = r["s3_params"]
        m = r["s3_marginals"]
        corr_str = f"{m['hist_corr_rho_ppm']:+.2f} vs {m['plan26_corr_rho_ppm']:+.2f}"
        vals = [
            s, p["intercept"], p["beta_light"], p["beta_mid"], p["beta_dense"],
            p["r2_stratified"], p["r2_bulk_only"], corr_str,
            r["s3_golden"], r["s3_band"][0], r["s3_band"][1],
            r["s3_bulk_ols"], r["s3_bulk_plus_rho"], r["s3_pooled_layers"],
        ]
        for c, v in enumerate(vals, 1):
            ws5.cell(idx, c, v)
        _style_row(ws5, idx, len(h5), fmts=fmts5)

    ws5.cell(15, 1, "Step 3 Defensible Specification Battery (12 Estimators, per 1,000 kt)").font = F_SEC
    for c, h in enumerate(["Estimator Variant"] + STREAMS, 1):
        ws5.cell(16, c, h)
    _style_header(ws5, 16, 7)
    for idx, vrec in enumerate(fig["variants_s3"], 17):
        ws5.cell(idx, 1, vrec["name"])
        for c, s in enumerate(STREAMS, 2):
            ws5.cell(idx, c, vrec["values"][s])
        _style_row(ws5, idx, 7, fmts={c: "0.00" for c in range(2, 8)})
    _set_widths(ws5, [48, 12, 16, 18, 17, 13, 13, 20, 18, 12, 12, 15, 16, 14])

    # ------------------------------------------------------------------
    # TAB 6: 2025 Holdout Checks
    # ------------------------------------------------------------------
    ws6 = wb.create_sheet("2025 Holdout Checks")
    _setup_sheet(
        ws6,
        "Chronological 2023-2024 Trained, 2025 Held-Out Falsification Checks",
        "Observable 2025 archive slices verifying model specification accuracy without observing 2026 targets",
        freeze="A6",
    )
    h6 = ["Validation Check", "Held-Out Observable Slice", "Selected Model", "Direct / Raw", "Rigorous Shortcut", "One-Fact Shortcut", "Over-Corrected", "Ratio vs Golden (Rigorous)"]
    for c, h in enumerate(h6, 1):
        ws6.cell(5, c, h)
    _style_header(ws6, 5, len(h6))
    f1, f2, f3 = FAL["F1_2025_v8_rmse_per_1k"], FAL["F2_2025_L4_rmse_per_1kh"], FAL["F3_2025_divlayer_rmse_per_1k"]
    chk_rows = [
        ("F1 Barge Impurity Support", "2025 v=8 spear exceedance from 2023-24 v<=4 (RMSE /1k)", f1["golden"], f1["direct"], f1["rigorous"], f1["pooled_icc"], f1["over"], "=E6/C6"),
        ("F2 Cache-TTL Fallback", "2025 L=4h fallback rate from 2023-24 L>=6h (RMSE h/1k h)", f2["golden"], f2["direct"], f2["rigorous"], f2["untruncated"], f2["over"], "=E7/C7"),
        ("F3 Divergent Silo Layers", "2025 top-30% layer-spread days from 2023-24 (RMSE /1k kt)", f3["golden"], f3["direct"], f3["rigorous"], f3["pooled_layers"], f3["over"], "=E8/C8"),
    ]
    for idx, r in enumerate(chk_rows, 6):
        for c, v in enumerate(r, 1):
            ws6.cell(idx, c, v)
        _style_row(ws6, idx, len(h6), fmts={3: "0.00", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00", 8: '0.00"x"'})

    ws6.cell(11, 1, "2023-2025 Historical vs 2026 Quarry Bench 1D Marginal Invariance Audit").font = F_SEC
    hm = ["Mineral Stream", "Hist ppm Mean", "2026 ppm Mean", "Hist ppm SD", "2026 ppm SD", "Hist rho Mean", "2026 rho Mean", "Hist Corr(rho,ppm)", "2026 Corr(rho,ppm)"]
    for c, h in enumerate(hm, 1):
        ws6.cell(12, c, h)
    _style_header(ws6, 12, len(hm))
    for idx, s in enumerate(STREAMS, 13):
        m = S[s]["s3_marginals"]
        vals = [s, m["hist_ppm_mean"], m["plan26_ppm_mean"], m["hist_ppm_sd"], m["plan26_ppm_sd"], m["hist_rho_mean"], m["plan26_rho_mean"], m["hist_corr_rho_ppm"], m["plan26_corr_rho_ppm"]]
        for c, v in enumerate(vals, 1):
            ws6.cell(idx, c, v)
        _style_row(ws6, idx, len(hm), fmts={2: "0.00", 3: "0.00", 4: "0.00", 5: "0.00", 6: "0.0", 7: "0.0", 8: "+0.000;-0.000;0.000", 9: "+0.000;-0.000;0.000"})
    _set_widths(ws6, [26, 48, 15, 14, 16, 16, 15, 20, 18])

    # ------------------------------------------------------------------
    # TAB 7: Specification Sensitivity (Routes & Cartesian summary)
    # ------------------------------------------------------------------
    ws7 = wb.create_sheet("Specification Sensitivity")
    _setup_sheet(
        ws7,
        "Specification Robustness and Alternative Modeling Route Comparison",
        f"All 1,728 Cartesian crosses across the 36 defensible estimators keep 0 dial flips (worst margin {fig['cartesian_check']['worst_margin_eur_kt']:.2f} EUR/kt); shortcut routes misprice 1 to 6 streams",
        freeze="A6",
    )
    h7 = ["Modeling Route / Counterfactual"] + STREAMS + ["Matches Primary Call"]
    for c, h in enumerate(h7, 1):
        ws7.cell(5, c, h)
    _style_header(ws7, 5, len(h7))
    route_labels = [
        ("golden", "Primary Specification (all 3 steps)"),
        ("direct", "Naive Direct Empirical / Pooled Rates"),
        ("rigorous", "Rigorous Standard Shortcut (Block-Boot + Linear TTL + Bulk OLS)"),
        ("calibrated", "Recent-Period Calibrated Shortcut (2025 v=8 + Nearest-L + 2025 Mean)"),
        ("cutoff", "Threshold Cutoff Shortcut (v=8 + Nearest-L + High-ppm Bulk)"),
        ("generous", "Generous Upper-Tail Safety-Factor Route"),
        ("hedge", "Conservative Hybrid Hedge Route"),
        ("drop_S1", "Drop Step 1 Only (Block-Bootstrap on Barge Impurity)"),
        ("drop_S2", "Drop Step 2 Only (Linear TTL Regression on Fallback)"),
        ("drop_S3", "Drop Step 3 Only (Daily Bulk OLS on Silo Discharge)"),
        ("one_fact_S1", "Step 1 Pooled-ICC Only (Ignores Stream-Specific ICC)"),
        ("one_fact_S2", "Step 2 Untruncated Duration Fit (Ignores Left-Truncation)"),
        ("one_fact_S3", "Step 3 Pooled Cross-Stream Density Layers"),
        ("prelim_sched", "Superseded PRELIMINARY 2025-08-29 Schedule (Flat 6.0h TTL)"),
    ]
    for idx, (rk, label) in enumerate(route_labels, 6):
        r = RT[rk]
        ws7.cell(idx, 1, label)
        for c, s in enumerate(STREAMS, 2):
            ev = r["exposure_eur_kt"][s]
            dl = r["dials"][s].replace("EUR ", "").replace("/kt", "")
            ws7.cell(idx, c, f"{ev:.2f} (EUR {dl})")
        ws7.cell(idx, 8, "YES" if r["matches_golden"] else "NO")
        _style_row(ws7, idx, len(h7), fill=FILL_PALE if rk == "golden" else None, bold=(rk == "golden"))
    _set_widths(ws7, [56, 17, 17, 17, 17, 17, 19, 19])

    # ------------------------------------------------------------------
    # TAB 8: Method Notes
    # ------------------------------------------------------------------
    ws8 = wb.create_sheet("Method Notes")
    _setup_sheet(
        ws8,
        "Analytical Methodology, Provenance, and Governance Notes",
        "Pohjola Massatutkimus Oy 2026 Quality-Guarantee Surcharge Dial Review",
        freeze="A5",
    )
    notes = [
        ("Tariff Governance", "Evaluated strictly under Pohjola 2026 Bulk-Mineral Quality Tariff Specification issued 15 October 2025. Each mineral stream's unrounded composite E_g = 0.042*R1 + 0.055*R2 + 0.055*R3 maps to EUR 12 (<12), EUR 18 ([12,18)), EUR 24 ([18,24)), or EUR 30 (>=24) per kt."),
        ("Step 1 (Barge-Lot Impurity)", "Laboratory jars composite v in {1, 2, 4, 8} 2-kg sampling spears logged in field_sampling_logs_2023_2025.csv. While mean impurity shows zero slope on probe_spears (|t| <= 1.8), sample variance scales linearly in 1/v as tau_g^2 + sigma_g^2 / v. Per-stream Normal variance-component MLE separates irreducible between-lot SD tau_g from probe SD sigma_g and evaluates true 64-tonne barge grade exceedance above 14.0 (32,000 spear equivalents, matching infinite-support tau_g to < 0.04/1,000)."),
        ("Step 2 (Cache-TTL Fallback)", "Four parallel inline analyzers operate continuously per stream (96,384 analyzer-hours across 120 windows). Because controllers serve cached certificates up to cache_ttl_hours L_p in {4, 6, 9, 12}, only outages D > L_p appear as fallback spells W = D - L_p. Left-truncated Poisson-LogNormal renewal MLE recovers both true outage arrival rate lambda_g and full outage duration D, then integrates lambda_g * E[(D - L_2026)_+] at each stream's ratified 2026 TTL."),
        ("Step 3 (Silo-Chute Discharge)", "Incoming kiln batches stratify by bulk density inside each vertical storage silo. Daily bulk-mean regressions achieve R2 = 0.56-0.61 but miss vertical receptor selectivity because 2026 quarry bench assays match 2023-2025 1D marginals (mean 24.0 ppm, SD 12.1; rho 1,451 kg/m3, SD 248) while reversing corr(rho, ppm) from +0.80 to -0.80. Per-stream 3-stratum NNLS at (1300, 1600) kg/m3 with annual Fourier harmonics lifts R2 to 0.79-0.87 and aligns with quantile-bin, Gaussian kernel, and smooth RBF estimators."),
        ("Robustness & Determinism", f"All 1,728 Cartesian combinations across the 12x12x12 honest specification families produce zero dial flips with minimum boundary margin {fig['cartesian_check']['worst_margin_eur_kt']:.2f} EUR/kt (Apatite Concentrate). Seed 61601 archive estimation is fully deterministic."),
    ]
    for c, h in enumerate(["Topic", "Summary"], 1):
        ws8.cell(4, c, h)
    _style_header(ws8, 4, 2)
    for idx, (k, txt) in enumerate(notes, 5):
        ws8.cell(idx, 1, k)
        ws8.cell(idx, 2, _clean_text(txt))
        _style_row(ws8, idx, 2)
        ws8.cell(idx, 2).alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        ws8.row_dimensions[idx].height = 48
    _set_widths(ws8, [26, 118])

    # Assert zero newlines and zero em/en dashes across all sheets
    for sh in wb.worksheets:
        for row in sh.iter_rows(values_only=True):
            for v in row:
                if isinstance(v, str):
                    assert "\n" not in v and "\r" not in v, f"Newline in cell on {sh.title}: {v!r}"
                    assert "\u2014" not in v and "\u2013" not in v, f"Dash in cell on {sh.title}: {v!r}"

    out_path = os.path.join(out_dir, WD.GOLDEN_FILES["xlsx"])
    wb.save(out_path)
    _, creator, last_by, created, modified = WD.GOLDEN_XLSX_STAMP
    PP.normalize_ooxml(
        out_path,
        creator=creator,
        last_by=last_by,
        created=created,
        modified=modified,
        title="Pohjola 2026 Bulk-Mineral Quality Distribution Model and Surcharge Dials",
        excel=True,
        company=WD.ORG,
    )
    return out_path


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    p_json = write_json_deliverable(fig, GOLDEN_DIR)
    p_xlsx = write_xlsx_deliverable(fig, GOLDEN_DIR)
    PP.own_mtimes(GOLDEN_DIR, WD.GOLDEN_MTIMES)
    print(f"Wrote {p_json} ({os.path.getsize(p_json):,} bytes)")
    print(f"Wrote {p_xlsx} ({os.path.getsize(p_xlsx):,} bytes)")


if __name__ == "__main__":
    main()
