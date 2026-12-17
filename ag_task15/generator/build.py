#!/usr/bin/env python3
"""ag_task15/generator/build.py -- End-to-end deterministic generator for CairnDesk Inc. FY2027 Retention Tier Selection.

Builds:
  1. All 14 input files under ag_task15/target/ (or --out <dir> for byte-identical rebuild verification) across 7 formats:
     PDF (LibreOffice Writer via officepdf.py), XLSX (Excel dialect + shared strings via postprocess.py),
     SQLite (.db), NDJSON (.ndjson), JSON (.json), TSV (.tsv), and CSV (.csv, including 2 large messy CSVs > 50k rows).
  2. Recomputes every golden, variant (including Fuzzy RDD & local randomization), shortcut, CI, and diagnostic figure
     directly from the cut files on disk.
  3. Writes generator/figures.json, generator/effort.json, metadata.json, golden/ deliverables
     (cairndesk_fy2027_tier_evaluation.csv, cairndesk_fy2027_retention_model.xlsx), target.zip, and
     cairndesk_fy2027_retention_golden.zip.
"""
import argparse
import csv
import datetime as dt
import itertools
import json
import math
import os
import shutil
import sqlite3
import sys
from pathlib import Path

import numpy as np
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent
sys.path.insert(0, str(GEN_DIR))
sys.path.insert(0, str(GEN_DIR / "writers"))

import core
import officepdf
import postprocess

COMPANY = "CairnDesk Inc."
AS_OF = "2026-12-31"
TZ_NAME = "America/Chicago"

TIER_META = {
    "Tier_A": {"name": "Baseline Guard", "pods": "2 dedicated pods", "sla_hours": 48},
    "Tier_B": {"name": "Selective Shield", "pods": "3 dedicated pods", "sla_hours": 36},
    "Tier_C": {"name": "Core Pulse", "pods": "4 dedicated pods", "sla_hours": 24},
    "Tier_D": {"name": "High-Coverage Lean Alert", "pods": "5 dedicated pods", "sla_hours": 12},
    "Tier_E": {"name": "Full-Spectrum Rescue", "pods": "6 dedicated pods", "sla_hours": 8},
}

# Distinct per-file timestamps strictly before/on as_of 2026-12-31 (UTC)
PACK_MTIMES = {
    "cairndesk_fy27_retention_operating_plan.pdf": dt.datetime(2026, 12, 29, 16, 42, 0, tzinfo=dt.timezone.utc),
    "fy2027_package_tiers_and_arr_book.xlsx": dt.datetime(2026, 12, 30, 11, 24, 0, tzinfo=dt.timezone.utc),
    "seat_metering_weekly_2026.csv": dt.datetime(2026, 12, 30, 13, 18, 22, tzinfo=dt.timezone.utc),
    "seat_agent_v3_rollout_dates.json": dt.datetime(2026, 12, 29, 18, 35, 11, tzinfo=dt.timezone.utc),
    "savedesk_queue_attempts_2024_2026.csv": dt.datetime(2026, 12, 28, 17, 14, 45, tzinfo=dt.timezone.utc),
    "billing_renewal_outcomes.db": dt.datetime(2026, 12, 30, 15, 47, 9, tzinfo=dt.timezone.utc),
    "cs_pod_shift_calendar_2024_2026.csv": dt.datetime(2026, 12, 28, 16, 29, 3, tzinfo=dt.timezone.utc),
    "workspace_telemetry_daily_2026.csv": dt.datetime(2026, 12, 26, 23, 41, 18, tzinfo=dt.timezone.utc),
    "alert_engine_audit_2026.ndjson": dt.datetime(2026, 12, 27, 0, 12, 54, tzinfo=dt.timezone.utc),
    "severe_churn_incidents_2026.csv": dt.datetime(2026, 12, 28, 19, 8, 37, tzinfo=dt.timezone.utc),
    "telemetry_post_triage_cleaned.csv": dt.datetime(2026, 12, 27, 14, 53, 29, tzinfo=dt.timezone.utc),
    "marketing_web_funnel_2026.tsv": dt.datetime(2026, 12, 29, 20, 16, 40, tzinfo=dt.timezone.utc),
    "feature_flag_rollouts_2026.json": dt.datetime(2026, 12, 23, 21, 5, 19, tzinfo=dt.timezone.utc),
    "nps_quarterly_verbatims_2026.csv": dt.datetime(2026, 12, 30, 9, 52, 6, tzinfo=dt.timezone.utc),
}

GOLDEN_MTIMES = {
    "cairndesk_fy2027_tier_evaluation.csv": dt.datetime(2027, 1, 2, 14, 15, 0, tzinfo=dt.timezone.utc),
    "cairndesk_fy2027_retention_model.xlsx": dt.datetime(2027, 1, 2, 16, 40, 0, tzinfo=dt.timezone.utc),
}


def _business_days_ending(end_date: dt.date, count: int) -> list[dt.date]:
    days = []
    cur = end_date
    while len(days) < count:
        if cur.weekday() < 5:
            days.append(cur)
        cur -= dt.timedelta(days=1)
    days.reverse()
    return days


def _non_sequential_ids(rng: np.random.Generator, prefix: str, n: int, lo: int, hi: int) -> list[str]:
    vals = rng.choice(np.arange(lo, hi), size=n, replace=False)
    return [f"{prefix}{int(v)}" for v in vals]


def _make_company_names(rng: np.random.Generator, regions: np.ndarray) -> list[str]:
    """Region-coherent, cleanly spaced B2B company names across 4 structural shapes."""
    prefixes = [
        "Alder", "Bramble", "Calder", "Dover", "Elms", "Fenton", "Granite", "Harbor",
        "Ironwood", "Juniper", "Kestrel", "Linden", "Mariner", "Northstar", "Oakhaven",
        "Pebble", "Quarry", "Redwood", "Summit", "Timber", "Upland", "Veridian", "Westgate",
        "Yarrow", "Beacon", "Cedar", "Driftwood", "Fieldstone", "Glenview", "Hawthorn",
        "Keystone", "Meadow", "Orchard", "Parkside", "Ridgeway", "Stonebridge", "Trellis",
        "Valley", "Windermere", "Ashford", "Birchwood", "Clearwater", "Fairway", "Hillcrest",
    ]
    middles = [
        "Freight", "Bio", "Cloud", "Grid", "Forge", "Logic", "Works", "Metric", "Signal",
        "Craft", "Pulse", "Flow", "Stack", "Bridge", "Vector", "Labs", "Health", "Media",
        "Retail", "Energy", "Design", "Build", "Supply", "Rail", "Marine", "Print", "Aero",
        "Foods", "Glass", "Tools", "Optics", "Sensors", "Robotics", "Metals", "Packaging",
    ]
    suffixes_na = ["Inc.", "LLC", "Group", "Corp.", "Systems", "Solutions", "Partners", "Co.", "Technologies", "Holdings"]
    suffixes_emea = ["Ltd.", "GmbH", "BV", "Group", "Systems", "Solutions", "Partners", "Holdings"]
    suffixes_apac = ["Pty Ltd", "Pte Ltd", "Group", "Systems", "Solutions", "Technologies", "Holdings"]

    two_word_a = [
        "Blue", "Bright", "Civic", "Clear", "Copper", "Ever", "First", "Foundry", "Gold",
        "High", "Kindred", "Lake", "Long", "Main", "Metro", "Modern", "New", "Open",
        "Pacific", "Peak", "Plain", "Prime", "River", "Rock", "Salt", "Silver", "Solid",
        "Sound", "South", "Spring", "Steel", "Strong", "True", "Twin", "White", "Wide",
    ]
    two_word_b = [
        "Anchor", "Arch", "Axis", "Bay", "Bell", "Bench", "Brook", "Canyon", "Cove",
        "Crest", "Crown", "Dale", "Dock", "Edge", "Falls", "Field", "Fork", "Gate",
        "Grove", "Hall", "Haven", "Hearth", "Hill", "Lane", "Leaf", "Line", "Lock",
        "Mill", "Pass", "Path", "Pier", "Pine", "Point", "Port", "Post", "Reach",
    ]
    cities_by_region = {
        "NA-East": ["Raleigh", "Richmond", "Albany", "Tampa", "Savannah", "Hartford", "Charlotte", "Newark"],
        "NA-West": ["Portland", "Boise", "Tucson", "Fresno", "Spokane", "Eugene", "Reno", "Tacoma"],
        "NA-Central": ["Denver", "Columbus", "Omaha", "Madison", "Tulsa", "Wichita", "Dayton", "Duluth"],
        "EMEA": ["Bristol", "Leeds", "Utrecht", "Antwerp", "Aarhus", "Bremen", "Lyon", "Bilbao"],
        "APAC": ["Adelaide", "Fukuoka", "Penang", "Christchurch", "Hobart", "Sendai", "Kobe", "Geelong"],
    }
    sectors = [
        "Logistics", "Manufacturing", "Distribution", "Equipment", "Diagnostics", "Communications",
        "Construction", "Analytics", "Engineering", "Publishing", "Financial", "Advisory",
    ]
    seen = set()
    names = []
    for reg in regions:
        reg_s = str(reg)
        sufs = suffixes_emea if reg_s == "EMEA" else (suffixes_apac if reg_s == "APAC" else suffixes_na)
        reg_cities = cities_by_region[reg_s]
        while True:
            shape = int(rng.integers(0, 4))
            if shape == 0:
                cand = f"{rng.choice(prefixes)} {rng.choice(middles)} {rng.choice(sufs)}"
            elif shape == 1:
                cand = f"{rng.choice(two_word_a)} {rng.choice(two_word_b)} {rng.choice(sufs)}"
            elif shape == 2:
                cand = f"{rng.choice(reg_cities)} {rng.choice(sectors)} {rng.choice(sufs)}"
            else:
                letters = "".join(rng.choice(list("ABCDEFGHJKLMNPQRSTUVWXYZ"), size=3))
                cand = f"{letters} {rng.choice(middles)} {rng.choice(sufs)}"
            if cand not in seen:
                seen.add(cand)
                names.append(cand)
                break
    return names


# ---------------------------------------------------------------------------
# 1. Governing PDF (LibreOffice Writer via officepdf.py)
# ---------------------------------------------------------------------------
def build_governing_pdf(out_path: Path):
    title_st = ParagraphStyle("CDTitle", fontName="Helvetica-Bold", fontSize=14.5, spaceBefore=0, spaceAfter=4,
                              textColor=colors.HexColor("#1B365D"), alignment=TA_LEFT)
    sub_st = ParagraphStyle("CDSub", fontName="Helvetica", fontSize=9.0, spaceBefore=0, spaceAfter=10,
                            textColor=colors.HexColor("#4A5568"))
    h1_st = ParagraphStyle("CDH1", fontName="Helvetica-Bold", fontSize=10.8, spaceBefore=10, spaceAfter=4,
                           textColor=colors.HexColor("#1B365D"))
    body_st = ParagraphStyle("CDBody", fontName="Helvetica", fontSize=9.2, spaceBefore=0, spaceAfter=5, leading=13)
    eq_st = ParagraphStyle("CDEq", fontName="Helvetica-Bold", fontSize=9.2, spaceBefore=3, spaceAfter=6,
                           textColor=colors.HexColor("#111827"))
    meta_st = ParagraphStyle("CDMeta", fontName="Helvetica", fontSize=8.5, spaceBefore=0, spaceAfter=3,
                             textColor=colors.HexColor("#374151"))

    story = [
        Paragraph("CAIRNDESK INC.: FY2027 PROACTIVE RETENTION OPERATING PLAN", title_st),
        Paragraph("Policy Reference: CD-OPS-2027-04   |   Effective As Of: 31 December 2026   |   Austin, Texas", sub_st),
        Paragraph(
            "<b>Issuing Owners:</b> Danielle Simmons (VP of Product Operations) and Brian Mendez "
            "(Director of Customer Retention Engineering)<br/>"
            "<b>Planning Horizon:</b> Fiscal Year 2027 (1 January 2027 through 31 December 2027)<br/>"
            "<b>Distribution:</b> Finance, Revenue Operations, Product Analytics, Customer Success Operations",
            meta_st,
        ),
        Spacer(1, 6),
        Paragraph("1. Operating Decision, Valuation Formula, and Selection Standard", h1_st),
        Paragraph(
            "CairnDesk Inc. is selecting a single proactive retention operating tier for FY2027 from the five "
            "candidate packages catalogued in the FY2027 commercial tier schedule (Tier_A through Tier_E). Each "
            "tier pairs a PulseGuard alert threshold dial (tau_K), a dedicated Save-Desk completed-contact coverage "
            "factor (q_K), and an annual fixed operating cost (Cost_K, denominated in USD).",
            body_st,
        ),
        Paragraph(
            "Finance and Product Operations adopt the single tier maximizing expected FY2027 Net Economic Value "
            "(expected incremental retained ARR minus annual operating cost), evaluated under the planning identity:",
            body_st,
        ),
        Paragraph(
            "Net Economic Value(K) = Vulnerable FY2027 ARR x Renewal Lift per Completed Contact x (q_K x Capture(tau_K)) - Cost_K",
            eq_st,
        ),
        Paragraph(
            "In this formula, Vulnerable FY2027 ARR is the expected annual recurring revenue (USD) of active FY2027 "
            "annual-renewal workspaces whose underlying weekly active-seat utilization lies strictly below 55.0%; "
            "Renewal Lift per Completed Contact is the overall incremental 12-month renewal probability (expressed as "
            "a decimal share, e.g., 0.0500 for +5.00 percentage points) delivered by one completed live Save-Desk "
            "rescue session; q_K is the tier's completed-contact coverage factor; Capture(tau_K) is the share of "
            "documented severe churn spirals captured under alert dial tau_K on the live telemetry intake stream; "
            "and Cost_K is the tier's annual fixed operating cost. No secondary discount rates, multi-year "
            "compounding, or ad-hoc multipliers apply. Exact ties are broken in favor of lower annual operating cost.",
            body_st,
        ),
        Paragraph(
            "Finance adopts planning estimates that reconcile directly against CairnDesk's historical operating "
            "records and remain consistent across reasonable estimation choices.",
            body_st,
        ),
        Paragraph("2. Active FY2027 Renewal Book and Seat-Utilization Vulnerability Floor", h1_st),
        Paragraph(
            "The in-scope renewal book consists of every active Mid-Market and Enterprise workspace scheduled for "
            "annual renewal during FY2027 in the commercial renewal book workbook, with zero account exclusions. "
            "A workspace is classified as vulnerable when its underlying weekly active-seat utilization rate lies "
            "strictly below 55.0% of licensed seats.",
            body_st,
        ),
        Paragraph(
            "Because CairnDesk migrated workspaces from the v2 to the v3 seat-metering agent in waves during 2026, "
            "active workspaces carry differing numbers of observed weekly metering records across the 2026 operating "
            "calendar prior to 31 December 2026. Calendar weeks absent from the metering extract represent unmonitored "
            "audit weeks rather than zero-usage weeks. Pre-July v2 metering records express weekly utilization as a "
            "decimal proportion (0.00 to 1.00), whereas July-onward v3 metering records express weekly utilization "
            "in percentage points (0.00 to 100.00).",
            body_st,
        ),
        Paragraph(
            "For budget sign-off, Finance requires three renewal-book exposure quantities on this population: "
            "(a) expected total count of active renewal workspaces whose underlying weekly seat utilization lies "
            "below 55.0%, (b) expected total FY2027 renewal ARR (USD) belonging to those vulnerable workspaces, "
            "and (c) expected count of vulnerable Mid-Market renewal workspaces.",
            body_st,
        ),
        Paragraph("3. Save-Desk Proactive Rescue Intervention Scope", h1_st),
        Paragraph(
            "Customer Success Save-Desk pods deliver live structured rescue sessions to flagged accounts ahead of "
            "renewal. The unit of intervention priced in Section 1 is one completed live Save-Desk rescue session "
            "(disposition CONTACTED_RESCUE_COMPLETE). The target outcome is confirmed 12-month contract renewal "
            "recorded in the corporate billing renewal ledger across the historical operating archive from January "
            "2024 through October 2026.",
            body_st,
        ),
        Paragraph(
            "Save-Desk pods staff fixed daily shift capacities recorded in the shift calendar. Tickets enter the "
            "daily Save-Desk queue in arrival order independent of account health, and pods process queued tickets "
            "strictly in FIFO arrival sequence until daily shift capacity expires. Queued tickets receive operational "
            "dispositions reflecting whether a live rescue session completed, whether the workspace's administrative "
            "contact could not be reached, whether the ticket remained unworked when daily shift capacity expired, "
            "or whether a pod manually deferred a visibly healthy account during slack-day triage. Finance requires "
            "the overall incremental 12-month renewal lift (percentage points) per completed live Save-Desk contact "
            "for the Section 1 valuation formula, alongside separate Mid-Market and Enterprise lifts per completed "
            "live contact.",
            body_st,
        ),
        Paragraph("4. PulseGuard Severe Churn Alerting Standards", h1_st),
        Paragraph(
            "PulseGuard monitors daily workspace workflow engagement across enrolled production accounts after an "
            "initial 20-business-day baseline warm-up period. Throughout 2026 production operations, PulseGuard "
            "operated at an incumbent alert threshold dial of 1.85 standard deviations below baseline, firing an "
            "alert whenever a monitored day's standardized score reached or fell below -1.85.",
            body_st,
        ),
        Paragraph(
            "A documented severe churn spiral from the 2026 incident register is counted as captured under a "
            "candidate dial tau_K if PulseGuard fires at least one alert at threshold -tau_K for that workspace "
            "on any business day within its dated 11-business-day spiral window (from onset date through collapse "
            "date inclusive). Candidate tier capture rates are evaluated on the live production telemetry intake "
            "feed rather than downstream operations triage adjustments.",
            body_st,
        ),
        KeepTogether([
            Paragraph("5. Commercial Tier Summary Reference", h1_st),
            Table(
                [
                    ["Tier Code", "Operating Package", "Alert Dial (tau)", "Coverage Factor (q)", "Annual Cost (USD)", "Target SLA"],
                    ["Tier_A", "Baseline Guard", "2.45", "0.50", "$155,000", "48 hours"],
                    ["Tier_B", "Selective Shield", "2.25", "0.64", "$315,000", "36 hours"],
                    ["Tier_C", "Core Pulse", "1.95", "0.78", "$455,000", "24 hours"],
                    ["Tier_D", "High-Coverage Lean Alert", "2.75", "0.94", "$515,000", "12 hours"],
                    ["Tier_E", "Full-Spectrum Rescue", "1.60", "0.98", "$895,000", "8 hours"],
                ],
                colWidths=[65, 130, 72, 82, 85, 60],
            ),
        ]),
        Paragraph(
            "Approved for FY2027 budget planning by Danielle Simmons (VP of Product Operations) and Brian Mendez "
            "(Director of Customer Retention Engineering), Austin, Texas, 29 December 2026.",
            meta_st,
        ),
    ]

    officepdf.build(
        str(out_path),
        story=story,
        title="CairnDesk FY2027 Proactive Retention Operating Plan",
        author="Danielle Simmons",
        subject="FY2027 Retention Operating Tier Governance Specification",
        footer="CairnDesk Inc. | Policy CD-OPS-2027-04 | Internal Planning Standard",
        created=dt.datetime(2026, 12, 29, 14, 18, 0, tzinfo=dt.timezone.utc),
        modified=PACK_MTIMES["cairndesk_fy27_retention_operating_plan.pdf"],
        producer="LibreOffice 24.2",
        header="CairnDesk Inc. | FY2027 Proactive Retention Operating Plan",
        page_of=True,
    )


# ---------------------------------------------------------------------------
# 2. Pack Builders (14 files under out_dir)
# ---------------------------------------------------------------------------
def build_pack(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    rng_aux = np.random.default_rng(core.SEED + 999)

    s1 = core.simulate_step1()
    s2 = core.simulate_step2()
    s3 = core.simulate_step3()

    # ---- File 1: Governing PDF ----
    build_governing_pdf(out_dir / "cairndesk_fy27_retention_operating_plan.pdf")

    # ---- Step 1 IDs & Names (900 active renewal workspaces, non-sequential, region-coherent) ----
    n_ws = s1["n_ws"]
    ws_ids_s1 = _non_sequential_ids(rng_aux, "CD-", n_ws, 14000, 98500)
    regions_s1 = rng_aux.choice(["NA-East", "NA-West", "NA-Central", "EMEA", "APAC"],
                                size=n_ws, p=[0.31, 0.25, 0.16, 0.19, 0.09])
    ws_names_s1 = _make_company_names(rng_aux, regions_s1)
    seat_price = rng_aux.uniform(410.0, 690.0, size=n_ws)
    licensed_seats = np.maximum(15, np.round(s1["arr_k"] * 1000.0 / seat_price).astype(int))
    ren_months = [f"2027-{int(m):02d}" for m in rng_aux.integers(1, 13, size=n_ws)]
    row_order_s1 = rng_aux.permutation(n_ws)

    # ---- File 2: fy2027_package_tiers_and_arr_book.xlsx ----
    xlsx_path = out_dir / "fy2027_package_tiers_and_arr_book.xlsx"
    wb = openpyxl.Workbook()
    ws_t = wb.active
    ws_t.title = "Package_Tiers"

    hdr_fill = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="111827")
    thin = Side(style="thin", color="D1D5DB")
    border_cell = Border(left=thin, right=thin, top=thin, bottom=thin)

    t_headers = [
        "tier_code", "package_name", "alert_dial_tau", "contact_coverage_q",
        "annual_operating_cost_usd", "save_desk_pod_allocation", "target_sla_hours",
    ]
    ws_t.append(t_headers)
    for col_i in range(1, len(t_headers) + 1):
        c = ws_t.cell(1, col_i)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = border_cell

    for r_i, tk in enumerate(["Tier_A", "Tier_B", "Tier_C", "Tier_D", "Tier_E"], start=2):
        info = core.TIERS[tk]
        meta = TIER_META[tk]
        vals = [tk, meta["name"], info["tau"], info["q"], int(round(info["cost_k"] * 1000)), meta["pods"], meta["sla_hours"]]
        ws_t.append(vals)
        for col_i in range(1, len(vals) + 1):
            c = ws_t.cell(r_i, col_i)
            c.font = body_font
            c.border = border_cell
        ws_t.cell(r_i, 3).number_format = "0.00"
        ws_t.cell(r_i, 4).number_format = "0.00"
        ws_t.cell(r_i, 5).number_format = "$#,##0"
        ws_t.cell(r_i, 7).number_format = "0"
    ws_t.freeze_panes = "A2"
    for col_i, w in enumerate([12, 26, 15, 19, 25, 22, 16], start=1):
        ws_t.column_dimensions[get_column_letter(col_i)].width = w

    ws_b = wb.create_sheet("FY2027_Renewal_Book")
    b_headers = [
        "workspace_id", "account_name", "segment", "region",
        "licensed_seats", "renewal_month_fy27", "fy2027_arr_usd",
    ]
    ws_b.append(b_headers)
    for col_i in range(1, len(b_headers) + 1):
        c = ws_b.cell(1, col_i)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = border_cell

    for r_i, idx in enumerate(row_order_s1, start=2):
        seg_lbl = "Enterprise" if s1["seg"][idx] == 1 else "Mid-Market"
        arr_usd = round(float(s1["arr_k"][idx]) * 1000.0, 2)
        ws_b.append([
            ws_ids_s1[idx], ws_names_s1[idx], seg_lbl, str(regions_s1[idx]),
            int(licensed_seats[idx]), ren_months[idx], arr_usd,
        ])
        ws_b.cell(r_i, 5).number_format = "#,##0"
        ws_b.cell(r_i, 7).number_format = "$#,##0.00"
    ws_b.freeze_panes = "A2"
    for col_i, w in enumerate([15, 36, 14, 13, 15, 18, 18], start=1):
        ws_b.column_dimensions[get_column_letter(col_i)].width = w

    wb.save(str(xlsx_path))
    postprocess.normalize_ooxml(
        str(xlsx_path),
        creator="Patricia Yang",
        last_by="Patricia Yang",
        created="2026-12-28T15:12:00Z",
        modified="2026-12-30T11:24:00Z",
        title="FY2027 Retention Package Tiers and Active Renewal Book",
        excel=True,
        company=COMPANY,
    )

    # ---- File 3: seat_metering_weekly_2026.csv (4,733 rows) ----
    wk0_date = dt.date(2026, 1, 5)
    n_m = len(s1["y_obs"])
    ev_steps = rng_aux.integers(7, 43, size=n_m)
    ev_nums = 310000 + np.cumsum(ev_steps)
    wk_order = np.lexsort((rng_aux.random(n_m), s1["wk_id"]))

    first_wk_by_ws = {}
    v3_wk_by_ws = {}
    with open(out_dir / "seat_metering_weekly_2026.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "metering_event_id", "workspace_id", "fiscal_week", "week_start_date",
            "agent_schema", "util_ratio", "active_seat_pct", "pull_date",
        ])
        for row_k, m_idx in enumerate(wk_order):
            wi = int(s1["ws_id"][m_idx])
            wk = int(s1["wk_id"][m_idx])
            yv = float(s1["y_obs"][m_idx])
            wdate = (wk0_date + dt.timedelta(days=7 * wk)).isoformat()
            wid = ws_ids_s1[wi]
            if wi not in first_wk_by_ws or wk < first_wk_by_ws[wi]:
                first_wk_by_ws[wi] = wk
            if wk >= 26 and (wi not in v3_wk_by_ws or wk < v3_wk_by_ws[wi]):
                v3_wk_by_ws[wi] = wk
            if wk < 26:
                schema = "v2_ratio"
                u_ratio = f"{yv / 100.0:.4f}"
                a_pct = ""
            else:
                schema = "v3_pct"
                u_ratio = ""
                a_pct = f"{yv:.2f}"
            w.writerow([f"MTR-{int(ev_nums[row_k])}", wid, wk + 1, wdate, schema, u_ratio, a_pct, "2026-12-30"])

    # ---- File 4: seat_agent_v3_rollout_dates.json (independent shuffle order) ----
    collectors = {"NA-East": "us-east-collector-02", "NA-West": "us-west-collector-01",
                  "NA-Central": "us-central-collector-01", "EMEA": "eu-west-collector-03",
                  "APAC": "ap-south-collector-01"}
    json_order_s1 = rng_aux.permutation(n_ws)
    rollout_recs = []
    for idx in json_order_s1:
        fw = first_wk_by_ws[int(idx)]
        v3w = v3_wk_by_ws.get(int(idx))
        rollout_recs.append({
            "workspace_id": ws_ids_s1[int(idx)],
            "first_metered_week_2026": (wk0_date + dt.timedelta(days=7 * fw)).isoformat(),
            "v3_migration_date": (wk0_date + dt.timedelta(days=7 * v3w)).isoformat() if v3w is not None else None,
            "observed_weeks_2026": int(s1["n_obs"][int(idx)]),
            "agent_collector_node": collectors[str(regions_s1[int(idx)])],
        })
    with open(out_dir / "seat_agent_v3_rollout_dates.json", "w", encoding="utf-8") as fh:
        json.dump({
            "export_service": "cairndesk-metering-ops",
            "extracted_at_utc": "2026-12-29T18:35:00Z",
            "records": rollout_recs,
        }, fh, indent=2)

    # ---- Step 2 Files (720 business days: 2024-01-02 through 2026-10-05, 58,563 tickets) ----
    days_s2 = _business_days_ending(dt.date(2026, 10, 5), 720)
    assert days_s2[0] == dt.date(2024, 1, 2) and days_s2[-1] == dt.date(2026, 10, 5), (days_s2[0], days_s2[-1])
    n_tix = len(s2["day"])
    tix_ws_nums = rng_aux.choice(np.arange(10500, 99800), size=n_tix, replace=False)
    tix_steps = rng_aux.integers(3, 23, size=n_tix)
    tix_id_nums = 400000 + np.cumsum(tix_steps)
    pod_names = [
        "POD-ATX-01", "POD-ATX-02", "POD-ATX-03", "POD-ATX-04", "POD-ATX-05", "POD-ATX-06",
        "POD-DEN-01", "POD-DEN-02", "POD-DEN-03", "POD-RDU-01", "POD-RDU-02", "POD-RDU-03",
    ]

    with open(out_dir / "savedesk_queue_attempts_2024_2026.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "ticket_id", "queue_date", "crm_workspace_key", "arrival_seq",
            "assigned_pod_id", "attempt_timestamp_utc", "disposition_code", "pull_date",
        ])
        for i in range(n_tix):
            d_idx = int(s2["day"][i])
            qdate = days_s2[d_idx]
            seq_i = int(s2["seq"][i])
            cap_i = int(s2["cap"][i])
            disp_i = str(s2["disp"][i])
            n_pods = max(1, min(len(pod_names), cap_i // 6))
            pod = pod_names[(seq_i - 1) % n_pods]
            if disp_i == "SHIFT_OVERFLOW_UNWORKED":
                ts_str = ""
            else:
                base_min = int((seq_i / max(cap_i, 1)) * 450)
                jitter_sec = int(rng_aux.integers(-180, 360))
                sec_total = max(120, min(505 * 60, base_min * 60 + jitter_sec))
                ts_dt = dt.datetime(qdate.year, qdate.month, qdate.day, 14, 0, 0, tzinfo=dt.timezone.utc) + dt.timedelta(seconds=sec_total)
                ts_str = ts_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            w.writerow([
                f"SD-{qdate.year}-{int(tix_id_nums[i])}",
                qdate.isoformat(),
                f"ws_{int(tix_ws_nums[i])}",
                seq_i,
                pod,
                ts_str,
                disp_i,
                "2026-12-28",
            ])

    # File 6: billing_renewal_outcomes.db
    db_path = out_dir / "billing_renewal_outcomes.db"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()
    cur.execute("PRAGMA page_size = 4096")
    cur.execute("PRAGMA journal_mode = DELETE")
    cur.execute("""
        CREATE TABLE workspace_renewals (
            billing_workspace_id TEXT PRIMARY KEY,
            ticket_ref_date TEXT NOT NULL,
            segment TEXT NOT NULL,
            contract_arr_usd REAL NOT NULL,
            renewed_12m INTEGER NOT NULL,
            renewal_recorded_date TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE account_crm_snapshots (
            billing_workspace_id TEXT PRIMARY KEY,
            snapshot_date TEXT NOT NULL,
            segment TEXT NOT NULL,
            prior_30d_logins REAL NOT NULL,
            support_tickets_90d INTEGER NOT NULL,
            exec_sponsor_score REAL NOT NULL,
            account_tenure_months INTEGER NOT NULL,
            contract_arr_usd REAL NOT NULL
        )
    """)

    ren_rows = []
    crm_rows = []
    rec_lags = rng_aux.integers(62, 86, size=n_tix)
    cap_date = dt.date(2026, 12, 30)
    for i in range(n_tix):
        d_idx = int(s2["day"][i])
        qdate = days_s2[d_idx]
        wid = f"WS-{int(tix_ws_nums[i])}"
        seg_lbl = "Enterprise" if s2["seg"][i] == 1 else "Mid-Market"
        arr_usd = round(float(s2["arr_k"][i]) * 1000.0, 2)
        rdate = min(cap_date, qdate + dt.timedelta(days=int(rec_lags[i])))
        sdate = qdate - dt.timedelta(days=1)
        ren_rows.append((wid, qdate.isoformat(), seg_lbl, arr_usd, int(s2["renew"][i]), rdate.isoformat()))
        crm_rows.append((
            wid, sdate.isoformat(), seg_lbl,
            round(float(s2["logins"][i]), 2),
            int(s2["tickets"][i]),
            round(float(s2["sponsor"][i]), 2),
            int(s2["tenure"][i]),
            arr_usd,
        ))
    ren_rows.sort(key=lambda r: r[0])
    crm_rows.sort(key=lambda r: r[0])
    cur.executemany("INSERT INTO workspace_renewals VALUES (?,?,?,?,?,?)", ren_rows)
    cur.executemany("INSERT INTO account_crm_snapshots VALUES (?,?,?,?,?,?,?,?)", crm_rows)
    conn.commit()
    conn.close()

    # File 7: cs_pod_shift_calendar_2024_2026.csv (720 business days; noisy specialist count so |r| < 0.90)
    cap_by_day = {}
    for d_i, c_i in zip(s2["day"], s2["cap"]):
        cap_by_day[int(d_i)] = int(c_i)
    shift_leads = ["Austin-North Pod Desk", "Austin-Central Pod Desk", "Denver CS Desk", "Raleigh CS Desk"]
    with open(out_dir / "cs_pod_shift_calendar_2024_2026.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "shift_date", "pod_desk_hub", "daily_ticket_capacity",
            "rostered_specialists", "mean_session_minutes", "pull_date",
        ])
        for d_idx, qdate in enumerate(days_s2):
            cap_d = cap_by_day[d_idx]
            base_spec = cap_d // 3
            rostered = max(12, base_spec + int(rng_aux.integers(-4, 6)))
            avg_min = round(float(rng_aux.normal(24.2, 3.1)), 1)
            avg_min = max(15.2, min(36.8, avg_min))
            w.writerow([
                qdate.isoformat(),
                shift_leads[int(rng_aux.integers(0, len(shift_leads)))],
                cap_d,
                rostered,
                f"{avg_min:.1f}",
                "2026-12-28",
            ])

    # ---- Step 3 Files (360 accounts x 180 business days = 64,800 rows) ----
    n_acct, T = s3["x_raw"].shape
    days_s3 = _business_days_ending(dt.date(2026, 12, 24), T)
    pg_nums = rng_aux.choice(np.arange(20100, 98900), size=n_acct, replace=False)
    acct_order_s3 = rng_aux.permutation(n_acct)
    ingest_src = rng_aux.choice(["prod_collector_us", "prod_collector_eu"], size=n_acct, p=[0.74, 0.26])

    # File 8: workspace_telemetry_daily_2026.csv
    api_base = rng_aux.uniform(120.0, 480.0, size=n_acct)
    with open(out_dir / "workspace_telemetry_daily_2026.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "telemetry_date", "account_id", "workflow_engagement_index",
            "active_api_calls", "ingestion_source",
        ])
        for t in range(T):
            d_iso = days_s3[t].isoformat()
            for a in acct_order_s3:
                xv = float(s3["x_raw"][a, t])
                calls = max(5, int(round(api_base[a] * (xv / 100.0) + rng_aux.normal(0.0, 68.0))))
                w.writerow([d_iso, f"PG-{int(pg_nums[a])}", f"{xv:.2f}", calls, str(ingest_src[a])])

    # File 9: alert_engine_audit_2026.ndjson (zero future lookahead during WARMUP days t = 0..19!)
    with open(out_dir / "alert_engine_audit_2026.ndjson", "w", encoding="utf-8") as fh:
        for t in range(T):
            d_obj = days_s3[t]
            ts_ms = int(dt.datetime(d_obj.year, d_obj.month, d_obj.day, 23, 0, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)
            is_warm = t < 20
            state_lbl = "WARMUP" if is_warm else "MONITORING"
            for a in acct_order_s3:
                if is_warm:
                    pref = s3["x_raw"][a, : t + 1]
                    m_val = round(float(np.mean(pref)), 2)
                    s_val = None if t == 0 else round(float(max(2.0, np.std(pref, ddof=1))), 2)
                    z_val = None
                    af_val = False
                else:
                    m_val = round(float(s3["m_audit"][a, t]), 2)
                    s_val = round(float(s3["s_audit"][a, t]), 2)
                    z_val = round(float(s3["z_audit"][a, t]), 3)
                    af_val = bool(s3["alert_hist"][a, t])
                rec = {
                    "account_id": f"pg_{int(pg_nums[a])}",
                    "ts_ms": ts_ms,
                    "engine_state": state_lbl,
                    "dial_active": core.TAU_INCUMBENT,
                    "logged_baseline_mean": m_val,
                    "logged_baseline_sd": s_val,
                    "logged_z_score": z_val,
                    "alert_fired": af_val,
                }
                fh.write(json.dumps(rec, separators=(",", ":")) + "\n")

    # File 10: severe_churn_incidents_2026.csv
    n_sp = len(s3["spiral_accts"])
    inc_steps = rng_aux.integers(5, 37, size=n_sp)
    inc_nums = 5100 + np.cumsum(inc_steps)
    inc_cats = rng_aux.choice(
        ["Workflow Abandonment", "Seat Contraction Spiral", "Integration Teardown", "Executive Sponsor Departure"],
        size=n_sp, p=[0.32, 0.28, 0.22, 0.18],
    )
    inc_arrs = np.round(rng_aux.lognormal(np.log(82000.0), 0.45, size=n_sp), 2)
    inc_order = np.argsort(s3["spiral_t0"])
    with open(out_dir / "severe_churn_incidents_2026.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "incident_id", "account_id", "onset_date", "collapse_date",
            "incident_category", "confirmed_churn_arr_usd",
        ])
        for row_k, i in enumerate(inc_order):
            a = int(s3["spiral_accts"][i])
            t0 = int(s3["spiral_t0"][i])
            t1 = int(s3["spiral_t1"][i])
            w.writerow([
                f"INC-{int(inc_nums[row_k])}",
                f"PG-{int(pg_nums[a])}",
                days_s3[t0].isoformat(),
                days_s3[t1].isoformat(),
                str(inc_cats[i]),
                f"{float(inc_arrs[i]):.2f}",
            ])

    # File 11: telemetry_post_triage_cleaned.csv
    with open(out_dir / "telemetry_post_triage_cleaned.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "telemetry_date", "account_id", "adjusted_engagement_index", "ops_triage_batch",
        ])
        for t in range(T):
            d_obj = days_s3[t]
            d_iso = d_obj.isoformat()
            iso_yr, iso_wk, _ = d_obj.isocalendar()
            batch_lbl = f"TRIAGE-{iso_yr}-W{iso_wk:02d}"
            for a in acct_order_s3:
                w.writerow([d_iso, f"PG-{int(pg_nums[a])}", f"{float(s3['x_post_triage'][a, t]):.2f}", batch_lbl])

    # ---- Files 12-14: Three Realistic Unlabelled Product Analytics Distractors ----
    # File 12: marketing_web_funnel_2026.tsv
    channels = ["organic_search", "paid_search", "partner_referral", "product_webinar", "developer_docs", "social_paid"]
    pages = ["/workflow-templates", "/pricing", "/integrations", "/security-overview", "/enterprise-demo", "/changelog"]
    with open(out_dir / "marketing_web_funnel_2026.tsv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["week_start", "utm_channel", "landing_path", "unique_visitors", "self_serve_trials", "qualified_leads"])
        for wk in range(51):
            wdate = (wk0_date + dt.timedelta(days=7 * wk)).isoformat()
            for ch in channels:
                pg = str(rng_aux.choice(pages))
                vis = int(rng_aux.integers(420, 4800))
                tr = max(2, int(round(vis * float(rng_aux.uniform(0.018, 0.064)))))
                mql = max(0, int(round(tr * float(rng_aux.uniform(0.14, 0.42)))))
                w.writerow([wdate, ch, pg, vis, tr, mql])

    # File 13: feature_flag_rollouts_2026.json (coherent squad/slug/status/rollout_pct/dates)
    flag_catalog = [
        ("canvas_multi_select", "Core Workflow"), ("canvas_conditional_branch", "Core Workflow"),
        ("canvas_stage_timers", "Core Workflow"), ("canvas_inline_comments", "Core Workflow"),
        ("canvas_bulk_reassign", "Core Workflow"), ("canvas_version_diff", "Core Workflow"),
        ("canvas_table_grouping", "Core Workflow"), ("canvas_guest_review", "Core Workflow"),
        ("audit_siem_stream", "Platform Identity"), ("sso_scim_nested_groups", "Platform Identity"),
        ("sso_step_up_mfa", "Platform Identity"), ("rbac_custom_approver", "Platform Identity"),
        ("ip_allowlist_cidrs", "Platform Identity"), ("session_idle_timeout", "Platform Identity"),
        ("org_key_rotation", "Platform Identity"), ("saml_cert_dual_slot", "Platform Identity"),
        ("slack_approval_modals", "Integrations"), ("jira_two_way_sync", "Integrations"),
        ("webhook_dead_letter_ui", "Integrations"), ("teams_digest_cards", "Integrations"),
        ("salesforce_deal_link", "Integrations"), ("github_pr_status_hook", "Integrations"),
        ("zapier_trigger_batch", "Integrations"), ("netsuite_po_bridge", "Integrations"),
        ("self_serve_seat_pack", "Growth Engineering"), ("onboarding_sample_board", "Growth Engineering"),
        ("billing_po_upload", "Growth Engineering"), ("trial_extend_banner", "Growth Engineering"),
        ("usage_cap_warning", "Growth Engineering"), ("workspace_merge_wizard", "Growth Engineering"),
        ("annual_upgrade_calc", "Growth Engineering"), ("referral_invite_link", "Growth Engineering"),
        ("mobile_offline_drafts", "Mobile Experience"), ("mobile_biometric_lock", "Mobile Experience"),
        ("ios_widget_inbox", "Mobile Experience"), ("android_push_grouping", "Mobile Experience"),
        ("mobile_pdf_annotator", "Mobile Experience"), ("mobile_dark_palette", "Mobile Experience"),
        ("search_saved_filters", "Core Workflow"), ("search_date_facets", "Core Workflow"),
        ("export_scheduled_csv", "Growth Engineering"), ("export_parquet_beta", "Integrations"),
    ]
    perm_f = rng_aux.permutation(len(flag_catalog))
    flags = []
    for k_i in perm_f:
        slug, squad = flag_catalog[int(k_i)]
        st = str(rng_aux.choice(["ga_complete", "ramping", "archived"], p=[0.64, 0.22, 0.14]))
        if st == "ga_complete":
            rdate = dt.date(2026, 1, 12) + dt.timedelta(days=int(rng_aux.integers(0, 305)))
            pct = 100
        elif st == "ramping":
            rdate = dt.date(2026, 10, 15) + dt.timedelta(days=int(rng_aux.integers(0, 68)))
            pct = int(rng_aux.choice([10, 25, 50]))
        else:
            rdate = dt.date(2026, 1, 8) + dt.timedelta(days=int(rng_aux.integers(0, 240)))
            pct = int(rng_aux.choice([0, 100]))
        flags.append({
            "release_slug": f"ff_{slug}",
            "owner_squad": squad,
            "rollout_date": rdate.isoformat(),
            "target_pct": pct,
            "environment": str(rng_aux.choice(["production_us", "production_eu", "production_all"])),
            "status": st,
        })
    with open(out_dir / "feature_flag_rollouts_2026.json", "w", encoding="utf-8") as fh:
        json.dump({"catalog_as_of": "2026-12-23", "flags": flags}, fh, indent=2)

    # File 14: nps_quarterly_verbatims_2026.csv (score-coherent, area-coherent, varied phrasing)
    nps_bank = {
        "Workflow Builder": {
            "detractor": [
                "Complex branching rules break when a team renames an upstream stage.",
                "Approver handoffs still require manual edits whenever owners change mid-sprint.",
                "Cloning multi-step workflows drops several custom field defaults.",
                "Conditional form logic feels slow to configure across regional ops teams.",
            ],
            "passive": [
                "Core routing works well, though bulk editing templates takes extra clicks.",
                "Stage approvals are dependable once set up, but onboarding new admins takes time.",
                "Workflow history is readable, though filtering by approver group would help.",
            ],
            "promoter": [
                "Automated approval routing saves our operations team several hours every week.",
                "Template sharing across regional sub-teams runs smoothly for recurring launches.",
                "Custom field validation rules cut down manual spreadsheet cleanup across departments.",
                "Stage SLA timers keep cross-functional sign-offs moving without email follow-ups.",
            ],
        },
        "Permissions & SSO": {
            "detractor": [
                "SCIM group sync occasionally leaves deactivated contractors visible in project lists.",
                "Granular workspace permissions are hard to audit across nested business units.",
                "Initial SAML role mapping required multiple rounds with IT security.",
            ],
            "passive": [
                "Okta login is reliable, though custom read-only guest roles remain somewhat rigid.",
                "Role templates cover standard teams, but external agency access needs finer controls.",
                "Permission changes propagate cleanly, though an approval log view would be welcome.",
            ],
            "promoter": [
                "Centralized SSO and audit log formatting satisfied our internal compliance review.",
                "Department-level permission inheritance simplified quarterly access recertification.",
                "Single sign-on provisioning cut new-hire workspace setup down to minutes.",
            ],
        },
        "Reporting Exports": {
            "detractor": [
                "Scheduled CSV exports time out when pulling full-year history for large workspaces.",
                "Exported timestamps do not always match the local timezone shown in the UI.",
                "Custom summary tables flatten nested sub-tasks in a way that needs manual reformatting.",
            ],
            "passive": [
                "Standard CSV downloads work reliably, though pivot-ready formatting would save prep time.",
                "Quarterly board exports are accurate, but recurring delivery schedules lack day-of-month rules.",
                "Field headers are consistent, though optional currency formatting would help finance reviews.",
            ],
            "promoter": [
                "Bulk CSV exports run reliably even across our largest multi-department project boards.",
                "Consistent schema headers let finance ingest weekly operational extracts with minimal prep.",
                "Saved report views reduced our weekly executive review prep noticeably.",
            ],
        },
        "Mobile App": {
            "detractor": [
                "iOS push notifications occasionally arrive delayed when reviewing urgent approvals.",
                "Editing wide tables on smaller screens requires awkward horizontal scrolling.",
                "Offline drafts sometimes fail to reconcile cleanly after reconnecting on flights.",
            ],
            "passive": [
                "Mobile approvals are convenient on the road, though comment search feels limited.",
                "The Android app is stable for quick checks, while deeper edits still happen on desktop.",
                "Notification grouping improved, though per-project mute rules would be useful.",
            ],
            "promoter": [
                "One-tap mobile approvals keep project sign-offs moving while managers travel.",
                "Fast inbox triage on iOS helps field leads clear routine requests between site visits.",
                "Mobile alert badges make high-priority escalations easy to spot immediately.",
            ],
        },
        "API Latency": {
            "detractor": [
                "Peak-hour webhook bursts occasionally trigger 429 retries on our ERP sync worker.",
                "Paginating large activity endpoints slows down during end-of-month close windows.",
                "Batch upsert error payloads could identify failing row keys more specifically.",
            ],
            "passive": [
                "REST endpoints are well documented, though higher burst limits would help nightly syncs.",
                "Webhook retry visibility in the admin console is helpful during integration debugging.",
                "Response times are steady most days, with occasional spikes during morning batch jobs.",
            ],
            "promoter": [
                "Webhook delivery logs and deterministic retry backoff made ERP integration straightforward.",
                "API latency stayed predictable even as we doubled automated workspace sync volume.",
                "Clean pagination cursors allowed our engineering team to retire fragile polling scripts.",
            ],
        },
        "Billing UI": {
            "detractor": [
                "Mid-term seat true-up invoices are difficult to tie back to individual cost centers.",
                "Downloading historical PDF receipts requires switching accounts for each subsidiary.",
                "Seat utilization counts in the billing screen lag behind recent deactivations.",
            ],
            "passive": [
                "Invoice history is clear, though PO number edits after renewal still need a support ticket.",
                "Plan comparison screens are straightforward, while cost-center tagging could be richer.",
                "Renewal date reminders arrive on time, though automated finance CC lists would help.",
            ],
            "promoter": [
                "Self-serve invoice downloads and clear seat ledgers simplified procurement sign-off.",
                "Transparent annual renewal schedules keep finance and IT aligned ahead of budget cycles.",
                "Consolidated subsidiary billing saved our accounts payable team hours each quarter.",
            ],
        },
    }
    nps_areas = list(nps_bank.keys())
    n_nps = 1140
    resp_ids = _non_sequential_ids(rng_aux, "RESP-", n_nps, 200000, 990000)
    with open(out_dir / "nps_quarterly_verbatims_2026.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["respondent_id", "survey_quarter", "submitted_date", "nps_score", "product_area", "theme_note"])
        q_starts = [("2026-Q1", dt.date(2026, 1, 8)), ("2026-Q2", dt.date(2026, 4, 6)),
                    ("2026-Q3", dt.date(2026, 7, 7)), ("2026-Q4", dt.date(2026, 10, 5))]
        for k in range(n_nps):
            q_lbl, q_st = q_starts[int(rng_aux.integers(0, 4))]
            sdate = min(dt.date(2026, 12, 29), q_st + dt.timedelta(days=int(rng_aux.integers(0, 82))))
            sc = int(rng_aux.choice(np.arange(0, 11), p=[0.02, 0.02, 0.03, 0.04, 0.05, 0.07, 0.09, 0.14, 0.21, 0.19, 0.14]))
            area = nps_areas[int(rng_aux.integers(0, len(nps_areas)))]
            bucket = "detractor" if sc <= 6 else ("passive" if sc <= 8 else "promoter")
            note = str(rng_aux.choice(nps_bank[area][bucket]))
            w.writerow([resp_ids[k], q_lbl, sdate.isoformat(), sc, area, note])

    postprocess.own_mtimes(str(out_dir), PACK_MTIMES)


# ---------------------------------------------------------------------------
# 3. Compute ALL Figures Directly From Disk (target/)
# ---------------------------------------------------------------------------
def compute_from_disk(target_dir: Path):
    # --- Read Package_Tiers and FY2027_Renewal_Book from XLSX ---
    wb = openpyxl.load_workbook(str(target_dir / "fy2027_package_tiers_and_arr_book.xlsx"), data_only=True)
    tiers = {}
    ws_t = wb["Package_Tiers"]
    for row in ws_t.iter_rows(min_row=2, values_only=True):
        if row[0]:
            tiers[str(row[0])] = {
                "name": str(row[1]),
                "tau": float(row[2]),
                "q": float(row[3]),
                "cost_k": float(row[4]) / 1000.0,
                "cost_usd": float(row[4]),
            }

    ws_b = wb["FY2027_Renewal_Book"]
    ws_ids, seg_list, arr_k_list = [], [], []
    ws_idx_map = {}
    for row in ws_b.iter_rows(min_row=2, values_only=True):
        if row[0]:
            wid = str(row[0])
            ws_idx_map[wid] = len(ws_ids)
            ws_ids.append(wid)
            seg_list.append(1 if str(row[2]) == "Enterprise" else 0)
            arr_k_list.append(float(row[6]) / 1000.0)
    n_ws = len(ws_ids)
    seg1 = np.array(seg_list, dtype=int)
    arr_k1 = np.array(arr_k_list, dtype=float)

    # --- Read Step 1 weekly seat metering CSV ---
    ws_id_obs, wk_id_obs, y_obs_list = [], [], []
    with open(target_dir / "seat_metering_weekly_2026.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            idx = ws_idx_map[r["workspace_id"]]
            wk = int(r["fiscal_week"]) - 1
            if r["agent_schema"] == "v2_ratio":
                yv = float(r["util_ratio"]) * 100.0
            else:
                yv = float(r["active_seat_pct"])
            ws_id_obs.append(idx)
            wk_id_obs.append(wk)
            y_obs_list.append(yv)
    ws_id_arr = np.array(ws_id_obs, dtype=int)
    wk_id_arr = np.array(wk_id_obs, dtype=int)
    y_obs_arr = np.array(y_obs_list, dtype=float)
    n_obs1 = np.bincount(ws_id_arr, minlength=n_ws)
    y_bar1 = np.bincount(ws_id_arr, weights=y_obs_arr, minlength=n_ws) / n_obs1
    ss_within1 = float(np.sum((y_obs_arr - y_bar1[ws_id_arr]) ** 2))
    df_within1 = len(y_obs_arr) - n_ws

    s1_disk = {
        "n_ws": n_ws, "seg": seg1, "arr_k": arr_k1, "n_obs": n_obs1,
        "ws_id": ws_id_arr, "wk_id": wk_id_arr, "y_obs": y_obs_arr,
        "y_bar": y_bar1, "ss_within": ss_within1, "df_within": df_within1,
    }
    r1 = core._fit_step1_variants(s1_disk)

    # --- Read Step 2 Save-Desk queue CSV + SQLite billing DB + shift calendar CSV ---
    cap_by_date = {}
    with open(target_dir / "cs_pod_shift_calendar_2024_2026.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            cap_by_date[r["shift_date"]] = int(r["daily_ticket_capacity"])

    conn = sqlite3.connect(str(target_dir / "billing_renewal_outcomes.db"))
    ren_map = {r[0]: (r[1], r[2], float(r[3]), int(r[4]))
               for r in conn.execute("SELECT billing_workspace_id, ticket_ref_date, segment, contract_arr_usd, renewed_12m FROM workspace_renewals")}
    crm_map = {r[0]: (float(r[1]), int(r[2]), float(r[3]), int(r[4]), float(r[5]))
               for r in conn.execute("SELECT billing_workspace_id, prior_30d_logins, support_tickets_90d, exec_sponsor_score, account_tenure_months, contract_arr_usd FROM account_crm_snapshots")}
    conn.close()

    q_dates, seq_l, cap_l, disp_l, seg2_l, arr2_l, log_l, tix_l, sp_l, ten_l, ren_l = (
        [], [], [], [], [], [], [], [], [], [], []
    )
    ovf_dates = set()
    raw_q_rows = []
    with open(target_dir / "savedesk_queue_attempts_2024_2026.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            raw_q_rows.append(r)
            if r["disposition_code"] == "SHIFT_OVERFLOW_UNWORKED":
                ovf_dates.add(r["queue_date"])

    uniq_dates = sorted({r["queue_date"] for r in raw_q_rows})
    date_to_int = {d: i for i, d in enumerate(uniq_dates)}
    for r in raw_q_rows:
        qd = r["queue_date"]
        wid = r["crm_workspace_key"].upper().replace("_", "-")
        _, seg_s, arr_usd, ren_v = ren_map[wid]
        log_v, tix_v, sp_v, ten_v, _ = crm_map[wid]
        q_dates.append(date_to_int[qd])
        seq_l.append(int(r["arrival_seq"]))
        cap_l.append(cap_by_date[qd])
        disp_l.append(r["disposition_code"])
        seg2_l.append(1 if seg_s == "Enterprise" else 0)
        arr2_l.append(arr_usd / 1000.0)
        log_l.append(log_v)
        tix_l.append(tix_v)
        sp_l.append(sp_v)
        ten_l.append(ten_v)
        ren_l.append(ren_v)

    disp_arr = np.array(disp_l)
    day_arr = np.array(q_dates, dtype=int)
    ovf_day_ids = {date_to_int[d] for d in ovf_dates}
    ovf_mask = np.array([d in ovf_day_ids for d in day_arr], dtype=bool)
    reached_arr = (disp_arr != "SHIFT_OVERFLOW_UNWORKED").astype(int)
    contacted_arr = (disp_arr == "CONTACTED_RESCUE_COMPLETE").astype(int)

    s2_disk = {
        "day": day_arr, "seq": np.array(seq_l, dtype=int), "cap": np.array(cap_l, dtype=int),
        "ovf_day": ovf_mask, "seg": np.array(seg2_l, dtype=int), "arr_k": np.array(arr2_l, dtype=float),
        "logins": np.array(log_l, dtype=float), "tickets": np.array(tix_l, dtype=int),
        "sponsor": np.array(sp_l, dtype=float), "tenure": np.array(ten_l, dtype=int),
        "reached": reached_arr, "contacted": contacted_arr, "disp": disp_arr,
        "renew": np.array(ren_l, dtype=int),
    }
    r2 = core._fit_step2_variants(s2_disk)

    # --- Read Step 3 raw telemetry CSV + NDJSON audit log + incidents CSV + post-triage CSV ---
    t_dates_set = set()
    accts_set = set()
    raw_tel = {}
    with open(target_dir / "workspace_telemetry_daily_2026.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            t_dates_set.add(r["telemetry_date"])
            accts_set.add(r["account_id"])
            raw_tel[(r["account_id"], r["telemetry_date"])] = float(r["workflow_engagement_index"])
    t_dates = sorted(t_dates_set)
    accts3 = sorted(accts_set)
    d3_idx = {d: i for i, d in enumerate(t_dates)}
    a3_idx = {a: i for i, a in enumerate(accts3)}
    n_a3, T3 = len(accts3), len(t_dates)

    x_raw3 = np.zeros((n_a3, T3))
    for (a, d), v in raw_tel.items():
        x_raw3[a3_idx[a], d3_idx[d]] = v

    x_post3 = np.zeros((n_a3, T3))
    with open(target_dir / "telemetry_post_triage_cleaned.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            x_post3[a3_idx[r["account_id"]], d3_idx[r["telemetry_date"]]] = float(r["adjusted_engagement_index"])

    m_aud3 = np.zeros((n_a3, T3))
    s_aud3 = np.zeros((n_a3, T3))
    z_aud3 = np.zeros((n_a3, T3))
    al_hist3 = np.zeros((n_a3, T3), dtype=bool)
    with open(target_dir / "alert_engine_audit_2026.ndjson", encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            aid = rec["account_id"].upper().replace("_", "-")
            d_iso = dt.datetime.fromtimestamp(rec["ts_ms"] / 1000.0, tz=dt.timezone.utc).strftime("%Y-%m-%d")
            ai, ti = a3_idx[aid], d3_idx[d_iso]
            m_aud3[ai, ti] = float(rec["logged_baseline_mean"]) if rec["logged_baseline_mean"] is not None else 0.0
            s_aud3[ai, ti] = float(rec["logged_baseline_sd"]) if rec["logged_baseline_sd"] is not None else 0.0
            z_aud3[ai, ti] = float(rec["logged_z_score"]) if rec["logged_z_score"] is not None else 0.0
            al_hist3[ai, ti] = bool(rec["alert_fired"])

    sp_accts, sp_t0, sp_t1 = [], [], []
    with open(target_dir / "severe_churn_incidents_2026.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            sp_accts.append(a3_idx[r["account_id"]])
            sp_t0.append(d3_idx[r["onset_date"]])
            sp_t1.append(d3_idx[r["collapse_date"]])

    s3_disk = {
        "x_raw": x_raw3, "x_post_triage": x_post3,
        "m_audit": m_aud3, "s_audit": s_aud3, "z_audit": z_aud3, "alert_hist": al_hist3,
        "spiral_accts": np.array(sp_accts, dtype=int),
        "spiral_t0": np.array(sp_t0, dtype=int),
        "spiral_t1": np.array(sp_t1, dtype=int),
    }
    r3 = core._fit_step3_variants(s3_disk)

    golden_m = core.eval_tiers(r1["golden"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["golden"])
    rigorous_m = core.eval_tiers(r1["rigorous"]["arr_breach_k"], r2["rigorous"]["late_all_pp"], r3["rigorous"])
    direct_m = core.eval_tiers(r1["direct"]["arr_breach_k"], r2["direct"]["late_all_pp"], r3["direct"])

    return {
        "tiers": tiers,
        "s1": s1_disk, "r1": r1,
        "s2": s2_disk, "r2": r2,
        "s3": s3_disk, "r3": r3,
        "golden_m": golden_m,
        "rigorous_m": rigorous_m,
        "direct_m": direct_m,
        "counts": {
            "n_ws_total": n_ws,
            "n_ws_mm": int(np.sum(seg1 == 0)),
            "n_ws_ent": int(np.sum(seg1 == 1)),
            "total_book_arr_k": float(np.sum(arr_k1)),
            "total_metering_rows": int(len(y_obs_arr)),
            "n_days_s2": len(uniq_dates),
            "n_ovf_days_s2": len(ovf_dates),
            "n_non_ovf_days_s2": len(uniq_dates) - len(ovf_dates),
            "n_tickets_s2": int(len(disp_arr)),
            "n_ovf_tickets_s2": int(np.sum(ovf_mask)),
            "n_non_ovf_tickets_s2": int(np.sum(~ovf_mask)),
            "n_disp_contacted": int(np.sum(disp_arr == "CONTACTED_RESCUE_COMPLETE")),
            "n_disp_unreachable": int(np.sum(disp_arr == "UNREACHABLE_ADMIN")),
            "n_disp_overflow": int(np.sum(disp_arr == "SHIFT_OVERFLOW_UNWORKED")),
            "n_disp_defer": int(np.sum(disp_arr == "MANUAL_DEFER_HEALTHY")),
            "n_acct_s3": n_a3,
            "n_days_s3": T3,
            "n_rows_s3": int(n_a3 * T3),
            "n_spirals_s3": int(len(sp_accts)),
        },
    }


# ---------------------------------------------------------------------------
# 4. Golden Deliverables (CSV + Analyst-Grade Excel Workbook)
# ---------------------------------------------------------------------------
def build_goldens(res, golden_dir: Path):
    golden_dir.mkdir(parents=True, exist_ok=True)
    r1, r2, r3 = res["r1"], res["r2"], res["r3"]
    tiers = res["tiers"]
    counts = res["counts"]
    arr_b = r1["golden"]["arr_breach_k"]
    late_pp = r2["golden"]["late_all_pp"]
    cap_g = r3["golden"]

    tier_rows = []
    for tk in ["Tier_A", "Tier_B", "Tier_C", "Tier_D", "Tier_E"]:
        info = tiers[tk]
        gross_k = arr_b * (late_pp / 100.0) * (info["q"] * cap_g[tk])
        net_k = gross_k - info["cost_k"]
        tier_rows.append({
            "tier_code": tk,
            "package_name": info["name"],
            "alert_dial_tau": info["tau"],
            "contact_coverage_q": info["q"],
            "severe_churn_capture_pct": 100.0 * cap_g[tk],
            "expected_gross_retained_arr_usd": round(gross_k * 1000.0),
            "annual_operating_cost_usd": round(info["cost_k"] * 1000.0),
            "expected_net_surplus_usd": round(net_k * 1000.0),
            "expected_gross_retained_arr_usd_k": gross_k,
            "annual_operating_cost_usd_k": info["cost_k"],
            "expected_net_surplus_usd_k": net_k,
            "recommended_tier": "Yes" if tk == "Tier_C" else "No",
        })

    # ---- Golden 1: cairndesk_fy2027_tier_evaluation.csv ----
    csv_path = golden_dir / "cairndesk_fy2027_tier_evaluation.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "tier_code", "package_name", "alert_dial_tau", "contact_coverage_q",
            "severe_churn_capture_pct", "expected_gross_retained_arr_usd",
            "annual_operating_cost_usd", "expected_net_surplus_usd",
            "expected_gross_retained_arr_usd_k", "annual_operating_cost_usd_k",
            "expected_net_surplus_usd_k", "recommended_tier",
        ])
        for tr in tier_rows:
            w.writerow([
                tr["tier_code"],
                tr["package_name"],
                f"{tr['alert_dial_tau']:.2f}",
                f"{tr['contact_coverage_q']:.2f}",
                f"{tr['severe_churn_capture_pct']:.2f}",
                f"{tr['expected_gross_retained_arr_usd']}",
                f"{tr['annual_operating_cost_usd']}",
                f"{tr['expected_net_surplus_usd']}",
                f"{tr['expected_gross_retained_arr_usd_k']:.1f}",
                f"{tr['annual_operating_cost_usd_k']:.1f}",
                f"{tr['expected_net_surplus_usd_k']:.1f}",
                tr["recommended_tier"],
            ])

    # ---- Golden 2: cairndesk_fy2027_retention_model.xlsx ----
    xlsx_path = golden_dir / "cairndesk_fy2027_retention_model.xlsx"
    wb = openpyxl.Workbook()

    navy = "1B365D"
    tint_hi = "E6F4EA"
    tint_sub = "F1F5F9"
    tint_warn = "FEF2F2"
    border_col = "CBD5E1"

    f_title = Font(name="Calibri", size=14, bold=True, color=navy)
    f_sub = Font(name="Calibri", size=10, italic=True, color="475569")
    f_sec = Font(name="Calibri", size=11, bold=True, color=navy)
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="111827")
    f_bold = Font(name="Calibri", size=10, bold=True, color="111827")
    f_win = Font(name="Calibri", size=10, bold=True, color="14532D")
    f_note = Font(name="Calibri", size=9, italic=True, color="475569")

    fill_hdr = PatternFill("solid", fgColor=navy)
    fill_sub = PatternFill("solid", fgColor=tint_sub)
    fill_win = PatternFill("solid", fgColor=tint_hi)
    fill_warn = PatternFill("solid", fgColor=tint_warn)

    thin = Side(style="thin", color=border_col)
    med_b = Side(style="medium", color=navy)
    b_box = Border(left=thin, right=thin, top=thin, bottom=thin)
    b_tot = Border(left=thin, right=thin, top=thin, bottom=med_b)

    def style_hdr(ws, row_idx, ncols):
        for c in range(1, ncols + 1):
            cell = ws.cell(row_idx, c)
            cell.fill = fill_hdr
            cell.font = f_hdr
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = b_box
        ws.row_dimensions[row_idx].height = 24

    def set_widths(ws, widths):
        for i, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(i)].width = w

    # ==================== TAB 1: Executive Summary ====================
    ws1 = wb.active
    ws1.title = "Executive Summary"
    ws1.views.sheetView[0].showGridLines = True

    ws1["A1"] = "CairnDesk Inc. FY2027 Proactive Retention Operating Tier Recommendation"
    ws1["A1"].font = f_title
    ws1["A2"] = "Prepared for Finance and Revenue Operations | As of 31 December 2026 | Dollar totals in USD thousands unless noted"
    ws1["A2"].font = f_sub

    ws1["A4"] = "RECOMMENDED OPERATING COMMITMENT"
    ws1["A4"].font = f_sec
    ws1["A5"] = "Commit to Tier_C (Core Pulse) for FY2027, rejecting Tier_A, Tier_B, Tier_D, and Tier_E."
    ws1["A5"].font = Font(name="Calibri", size=11, bold=True, color="14532D")
    ws1["A5"].fill = fill_win
    ws1.merge_cells("A5:G5")
    ws1.row_dimensions[5].height = 24
    ws1["A5"].alignment = Alignment(horizontal="left", vertical="center")

    ws1["A7"] = "Key Decision Inputs (Linked to Supporting Tabs)"
    ws1["A7"].font = f_sec
    kpi_hdrs = ["Planning Input", "Recommended Estimate", "Unit", "Defensible Range", "Primary Source Tab"]
    for c_i, h in enumerate(kpi_hdrs, start=1):
        ws1.cell(8, c_i, h)
    style_hdr(ws1, 8, 5)

    kpi_rows = [
        ("Vulnerable FY2027 Renewal Workspaces (<55% utilization)", "='Renewal Book Exposure'!C9", "workspaces", "134.0 to 141.8", "Renewal Book Exposure", "0.00"),
        ("Vulnerable FY2027 Renewal ARR (<55% utilization)", "='Renewal Book Exposure'!D9", "USD thousands", "$12,370k to $13,340k", "Renewal Book Exposure", "$#,##0.0"),
        ("Vulnerable Mid-Market Workspaces (<55% utilization)", "='Renewal Book Exposure'!C7", "workspaces", "77.01 to 87.12", "Renewal Book Exposure", "0.00"),
        ("Causal Save-Desk Lift per Completed Contact (Overall)", "='Save Desk Impact'!C9", "percentage points", "+8.94 to +10.52 pp", "Save Desk Impact", "+0.00;-0.00;0.00"),
        ("Causal Save-Desk Lift per Completed Contact (Mid-Market)", "='Save Desk Impact'!C10", "percentage points", "+8.12 to +11.59 pp", "Save Desk Impact", "+0.00;-0.00;0.00"),
        ("Causal Save-Desk Lift per Completed Contact (Enterprise)", "='Save Desk Impact'!C11", "percentage points", "+6.40 to +13.00 pp", "Save Desk Impact", "+0.00;-0.00;0.00"),
        ("Tier_C Severe Churn Spiral Capture Rate (dial 1.95)", "='Alert Capture Replay'!D9", "percent", "89.00% to 90.20%", "Alert Capture Replay", "0.00%"),
        ("Tier_C Expected FY2027 Net Economic Surplus", "='Tier Economics'!H7", "USD thousands", "Unique top-ranked FY2027 package", "Tier Economics", "$#,##0.0"),
        ("Tier_C Net Margin over Runner-Up (Tier_E)", "='Tier Economics'!H7-'Tier Economics'!H9", "USD thousands", "Min +$99.0k (single-step) / +$92.6k (multi-step)", "Tier Economics", "+$#,##0.0;-$#,##0.0;$0.0"),
    ]
    for offset, (lbl, fml, unit, rng_txt, tab, nfmt) in enumerate(kpi_rows):
        rr = 9 + offset
        ws1.cell(rr, 1, lbl).font = f_bold if offset >= 7 else f_body
        c_val = ws1.cell(rr, 2, fml)
        c_val.font = f_win if offset >= 7 else f_bold
        c_val.number_format = nfmt
        ws1.cell(rr, 3, unit).font = f_body
        ws1.cell(rr, 4, rng_txt).font = f_body
        ws1.cell(rr, 5, tab).font = f_body
        for ci in range(1, 6):
            ws1.cell(rr, ci).border = b_box
            if offset >= 7:
                ws1.cell(rr, ci).fill = fill_win

    ws1["A20"] = "FY2027 Operating Tier Comparison"
    ws1["A20"].font = f_sec
    sum_hdrs = ["Tier", "Package", "Dial (tau)", "Coverage (q)", "Capture Rate", "Gross Retained ARR ($k)", "Net Surplus ($k)"]
    for ci, h in enumerate(sum_hdrs, start=1):
        ws1.cell(21, ci, h)
    style_hdr(ws1, 21, 7)

    for idx, tk in enumerate(["Tier_A", "Tier_B", "Tier_C", "Tier_D", "Tier_E"]):
        rr = 22 + idx
        te_r = 5 + idx
        ws1.cell(rr, 1, f"='Tier Economics'!A{te_r}")
        ws1.cell(rr, 2, f"='Tier Economics'!B{te_r}")
        ws1.cell(rr, 3, f"='Tier Economics'!C{te_r}").number_format = "0.00"
        ws1.cell(rr, 4, f"='Tier Economics'!D{te_r}").number_format = "0.00"
        ws1.cell(rr, 5, f"='Tier Economics'!E{te_r}").number_format = "0.00%"
        ws1.cell(rr, 6, f"='Tier Economics'!F{te_r}").number_format = "$#,##0.0"
        ws1.cell(rr, 7, f"='Tier Economics'!H{te_r}").number_format = "$#,##0.0"
        is_w = tk == "Tier_C"
        for ci in range(1, 8):
            cell = ws1.cell(rr, ci)
            cell.font = f_win if is_w else f_body
            cell.border = b_box
            if is_w:
                cell.fill = fill_win

    ws1["A28"] = "Definitions and Basis Notes:"
    ws1["A28"].font = f_bold
    ws1["A29"] = "1. Valuation basis per Policy CD-OPS-2027-04 Section 1: Net Economic Value = Vulnerable ARR x Causal Contact Lift x (Coverage q x Severe Spiral Capture) - Annual Cost."
    ws1["A29"].font = f_note
    ws1["A30"] = "2. Active renewal book covers all 900 FY2027 annual-renewal workspaces ($82,769.2k total ARR) as of 31 December 2026; zero account exclusions."
    ws1["A30"].font = f_note
    ws1["A31"] = "3. Unrounded source values flow dynamically through linked formulas; displayed values rounded to 1 decimal for USD thousands and 2 decimals for counts and rates."
    ws1["A31"].font = f_note

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "FY2027 Expected Net Economic Surplus by Tier (USD Thousands)"
    chart.y_axis.title = "Net Surplus ($k)"
    chart.x_axis.title = "Operating Tier"
    chart.legend = None
    data_ref = Reference(ws1, min_col=7, min_row=21, max_row=26)
    cats_ref = Reference(ws1, min_col=1, min_row=22, max_row=26)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 16
    chart.height = 9
    ws1.add_chart(chart, "A33")

    ws1.freeze_panes = "A4"
    set_widths(ws1, [48, 22, 16, 36, 22, 22, 18])

    # ==================== TAB 2: Tier Economics ====================
    ws2 = wb.create_sheet("Tier Economics")
    ws2["A1"] = "FY2027 Retention Operating Tier Economics and Valuation"
    ws2["A1"].font = f_title
    ws2["A2"] = "Live formula model tying Policy CD-OPS-2027-04 valuation rule to Renewal Book Exposure, Save Desk Impact, and Alert Capture Replay"
    ws2["A2"].font = f_sub

    te_hdrs = [
        "Tier Code", "Package Name", "Alert Dial (tau)", "Coverage (q)",
        "Severe Churn Capture", "Gross Retained ARR ($k)", "Annual Cost ($k)",
        "Net Economic Value ($k)", "Gap vs Winner ($k)", "Benefit-Cost Ratio", "Recommendation",
    ]
    for ci, h in enumerate(te_hdrs, start=1):
        ws2.cell(4, ci, h)
    style_hdr(ws2, 4, len(te_hdrs))

    for idx, tr in enumerate(tier_rows):
        rr = 5 + idx
        cap_row = 7 + idx
        ws2.cell(rr, 1, tr["tier_code"])
        ws2.cell(rr, 2, tr["package_name"])
        ws2.cell(rr, 3, tr["alert_dial_tau"]).number_format = "0.00"
        ws2.cell(rr, 4, tr["contact_coverage_q"]).number_format = "0.00"
        ws2.cell(rr, 5, f"='Alert Capture Replay'!D{cap_row}").number_format = "0.00%"
        ws2.cell(rr, 6, f"='Renewal Book Exposure'!$D$9*('Save Desk Impact'!$C$9/100)*D{rr}*E{rr}").number_format = "$#,##0.0"
        ws2.cell(rr, 7, tr["annual_operating_cost_usd_k"]).number_format = "$#,##0.0"
        ws2.cell(rr, 8, f"=F{rr}-G{rr}").number_format = "$#,##0.0"
        ws2.cell(rr, 9, f"=H{rr}-MAX($H$5:$H$9)").number_format = "+$#,##0.0;-$#,##0.0;$0.0"
        ws2.cell(rr, 10, f"=F{rr}/G{rr}").number_format = "0.00\"x\""
        ws2.cell(rr, 11, '=IF(H%d=MAX($H$5:$H$9),"Commit","Reject")' % rr)
        is_w = tr["tier_code"] == "Tier_C"
        for ci in range(1, 12):
            c = ws2.cell(rr, ci)
            c.font = f_win if is_w else f_body
            c.border = b_box
            if is_w:
                c.fill = fill_win

    ws2["A12"] = "Impact of Common Analytical Shortcuts on Tier Selection"
    ws2["A12"].font = f_sec
    sc_hdrs = ["Analytical Approach", "Vulnerable ARR ($k)", "Contact Lift (pp)", "Tier_D Capture", "Selected Tier", "Perceived Winner Net ($k)", "Why Ruled Out"]
    for ci, h in enumerate(sc_hdrs, start=1):
        ws2.cell(13, ci, h)
    style_hdr(ws2, 13, 7)

    m_s1_only = core.eval_tiers(r1["hurried"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["golden"])
    m_s2_only = core.eval_tiers(r1["golden"]["arr_breach_k"], r2["hurried"]["late_all_pp"], r3["golden"])
    m_s3_only = core.eval_tiers(r1["golden"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["hurried"])

    comp_rows = [
        ("Recommended Specification (All Three Steps)", r1["golden"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["golden"]["Tier_D"], "Tier_C", res["golden_m"]["Tier_C"], "Closes variance ratio (0.999), pre-cutoff balance (SMD 0.0060), and flagged baseline transitions (RMSE 0.0000)"),
        ("BLUP Point Thresholding Only (Step 1 Shortcut)", r1["hurried"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["golden"]["Tier_D"], "Tier_A", m_s1_only["Tier_A"], "Shrinkage under-dispersion compresses empirical variance to 0.527x tau^2"),
        ("Raw Utilization Thresholding (Step 1 Naive)", r1["direct"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["golden"]["Tier_D"], "Tier_E", core.eval_tiers(r1["direct"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["golden"])["Tier_E"], "Sampling noise inflates cross-workspace dispersion to 2.033x tau^2"),
        ("Overflow Regression Dropping Unreachable Rows", r1["golden"]["arr_breach_k"], r2["hurried"]["late_all_pp"], r3["golden"]["Tier_D"], "Tier_E", m_s2_only["Tier_E"], "Breaks pre-cutoff exec_sponsor_score balance (SMD 0.4428 vs 0.0060)"),
        ("Static Logged Z-Score Re-Thresholding", r1["golden"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["hurried"]["Tier_D"], "Tier_D", m_s3_only["Tier_D"], "Ignores flagged-day baseline freeze observed in alert audit log (dm RMSE 0.0000 vs 2.8433)"),
        ("Combined Standard Shortcut (All Three Missed)", r1["rigorous"]["arr_breach_k"], r2["rigorous"]["late_all_pp"], r3["rigorous"]["Tier_D"], "Tier_D", res["rigorous_m"]["Tier_D"], "Fails all three empirical specification checks simultaneously"),
    ]
    for idx, (nm, va, lf, cd, sel, pval, why) in enumerate(comp_rows):
        rr = 14 + idx
        ws2.cell(rr, 1, nm)
        ws2.cell(rr, 2, va).number_format = "$#,##0.0"
        ws2.cell(rr, 3, lf).number_format = "+0.00"
        ws2.cell(rr, 4, cd).number_format = "0.00%"
        ws2.cell(rr, 5, sel)
        ws2.cell(rr, 6, pval).number_format = "$#,##0.0"
        ws2.cell(rr, 7, why)
        for ci in range(1, 8):
            c = ws2.cell(rr, ci)
            c.font = f_win if idx == 0 else f_body
            c.border = b_box
            if idx == 0:
                c.fill = fill_win
            elif idx == 5:
                c.fill = fill_warn

    ws2.freeze_panes = "A5"
    set_widths(ws2, [34, 24, 15, 13, 18, 22, 56, 20, 17, 17, 15])

    # ==================== TAB 3: Renewal Book Exposure ====================
    ws3 = wb.create_sheet("Renewal Book Exposure")
    ws3["A1"] = "FY2027 Renewal Book Utilization Exposure (<55.0% Active-Seat Floor)"
    ws3["A1"].font = f_title
    ws3["A2"] = "Segment-stratified REML hierarchical model with conditional posterior tail-probability integration across 900 active renewal workspaces"
    ws3["A2"].font = f_sub

    s1 = res["s1"]
    g1 = r1["golden"]
    p_tail = g1["p_tail"]
    mm_m = s1["seg"] == 0
    ent_m = s1["seg"] == 1
    vi_mm = g1["tau2"] + g1["sig2"] / s1["n_obs"][mm_m]
    mu_mm_reml = float(np.sum((1.0 / vi_mm) * s1["y_bar"][mm_m]) / np.sum(1.0 / vi_mm))
    vi_ent = g1["tau2"] + g1["sig2"] / s1["n_obs"][ent_m]
    mu_ent_reml = float(np.sum((1.0 / vi_ent) * s1["y_bar"][ent_m]) / np.sum(1.0 / vi_ent))

    s1_hdrs = ["Segment", "Active Workspaces", "Expected Breaching (<55%)", "Expected Vulnerable ARR ($k)", "Total Book ARR ($k)", "REML Segment Mean (%)", "Share Vulnerable (%)"]
    for ci, h in enumerate(s1_hdrs, start=1):
        ws3.cell(6, ci, h)
    style_hdr(ws3, 6, 7)

    mm_n = float(np.sum(p_tail[mm_m]))
    ent_n = float(np.sum(p_tail[ent_m]))
    mm_arr = float(np.sum(s1["arr_k"][mm_m] * p_tail[mm_m]))
    ent_arr = float(np.sum(s1["arr_k"][ent_m] * p_tail[ent_m]))

    seg_data = [
        ("Mid-Market", counts["n_ws_mm"], mm_n, mm_arr, float(np.sum(s1["arr_k"][mm_m])), mu_mm_reml),
        ("Enterprise", counts["n_ws_ent"], ent_n, ent_arr, float(np.sum(s1["arr_k"][ent_m])), mu_ent_reml),
    ]
    for idx, (sname, nw, nb, va, ta, mug) in enumerate(seg_data):
        rr = 7 + idx
        ws3.cell(rr, 1, sname).font = f_body
        ws3.cell(rr, 2, nw).number_format = "#,##0"
        ws3.cell(rr, 3, nb).number_format = "0.00"
        ws3.cell(rr, 4, va).number_format = "$#,##0.0"
        ws3.cell(rr, 5, ta).number_format = "$#,##0.0"
        ws3.cell(rr, 6, mug).number_format = "0.00"
        ws3.cell(rr, 7, f"=C{rr}/B{rr}").number_format = "0.00%"
        for ci in range(1, 8):
            ws3.cell(rr, ci).border = b_box

    ws3.cell(9, 1, "Total Renewal Book").font = f_bold
    ws3.cell(9, 2, "=SUM(B7:B8)").number_format = "#,##0"
    ws3.cell(9, 3, "=SUM(C7:C8)").number_format = "0.00"
    ws3.cell(9, 4, "=SUM(D7:D8)").number_format = "$#,##0.0"
    ws3.cell(9, 5, "=SUM(E7:E8)").number_format = "$#,##0.0"
    ws3.cell(9, 6, "=(B7*F7+B8*F8)/B9").number_format = "0.00"
    ws3.cell(9, 7, "=C9/B9").number_format = "0.00%"
    for ci in range(1, 8):
        ws3.cell(9, ci).font = f_win if ci in (3, 4) else f_bold
        ws3.cell(9, ci).fill = fill_win if ci in (3, 4) else fill_sub
        ws3.cell(9, ci).border = b_tot

    ws3["A12"] = "Variance Components and Dispersion Diagnostic"
    ws3["A12"].font = f_sec
    d1_hdrs = ["Estimator / Method", "Breaching Workspaces", "Vulnerable ARR ($k)", "Mid-Market Breaching", "Implied Var / tau^2"]
    for ci, h in enumerate(d1_hdrs, start=1):
        ws3.cell(13, ci, h)
    style_hdr(ws3, 13, 5)

    m1_rows = [
        ("REML + Conditional Posterior Tail Integration (Golden)", g1["n_breach"], g1["arr_breach_k"], g1["n_breach_mm"], r1["falsification"]["golden"]),
        ("REML BLUP Point-Estimate Thresholding (Undershoot)", r1["hurried"]["n_breach"], r1["hurried"]["arr_breach_k"], r1["hurried"]["n_breach_mm"], r1["falsification"]["rigorous"]),
        ("Raw Observed Workspace Averages (Overshoot)", r1["direct"]["n_breach"], r1["direct"]["arr_breach_k"], r1["direct"]["n_breach_mm"], r1["falsification"]["direct"]),
        ("Full ML + Posterior Tail Integration (Variant)", r1["variants"]["ml_seg"]["n_breach"], r1["variants"]["ml_seg"]["arr_breach_k"], r1["variants"]["ml_seg"]["n_breach_mm"], None),
        ("ANOVA / DerSimonian-Laird MoM + Posterior Tail (Variant)", r1["variants"]["mom_dl"]["n_breach"], r1["variants"]["mom_dl"]["arr_breach_k"], r1["variants"]["mom_dl"]["n_breach_mm"], None),
        ("Hierarchical Bayes Parameter-Marginalized (Variant)", r1["variants"]["hb_grid"]["n_breach"], r1["variants"]["hb_grid"]["arr_breach_k"], r1["variants"]["hb_grid"]["n_breach_mm"], None),
    ]
    for idx, (nm, nb, va, nmm, vr) in enumerate(m1_rows):
        rr = 14 + idx
        ws3.cell(rr, 1, nm)
        ws3.cell(rr, 2, nb).number_format = "0.00"
        ws3.cell(rr, 3, va).number_format = "$#,##0.0"
        ws3.cell(rr, 4, nmm).number_format = "0.00"
        if vr is not None:
            ws3.cell(rr, 5, vr).number_format = "0.000"
        else:
            ws3.cell(rr, 5, "-")
        for ci in range(1, 6):
            ws3.cell(rr, ci).font = f_win if idx == 0 else f_body
            ws3.cell(rr, ci).border = b_box
            if idx == 0:
                ws3.cell(rr, ci).fill = fill_win

    ws3["A22"] = f"Fitted REML variance components across 4,733 weekly metering records: latent between-workspace SD tau = {math.sqrt(g1['tau2']):.2f} pp (tau^2 = {g1['tau2']:.2f}), within-workspace weekly SD sigma_w = {math.sqrt(g1['sig2']):.2f} pp (sigma_w^2 = {g1['sig2']:.2f})."
    ws3["A22"].font = f_note

    ws3["A24"] = "Exposure Breakdown by Observed Metering Tenure (Weeks)"
    ws3["A24"].font = f_sec
    b_hdrs = ["Observed Weeks Bucket", "Workspaces", "Raw <55% Count", "BLUP <55% Count", "Posterior Expected Count", "Posterior Vulnerable ARR ($k)"]
    for ci, h in enumerate(b_hdrs, start=1):
        ws3.cell(25, ci, h)
    style_hdr(ws3, 25, 6)
    buckets = [("2 to 3 weeks", (2, 3)), ("4 to 5 weeks", (4, 5)), ("6 to 8 weeks", (6, 8)), ("12 to 18 weeks", (12, 18))]
    for idx, (blbl, (lo, hi)) in enumerate(buckets):
        rr = 26 + idx
        m = (s1["n_obs"] >= lo) & (s1["n_obs"] <= hi)
        ws3.cell(rr, 1, blbl)
        ws3.cell(rr, 2, int(np.sum(m))).number_format = "#,##0"
        ws3.cell(rr, 3, int(np.sum(m & (s1["y_bar"] < core.UTIL_FLOOR)))).number_format = "#,##0"
        ws3.cell(rr, 4, int(np.sum(m & (g1["post_mean"] < core.UTIL_FLOOR)))).number_format = "#,##0"
        ws3.cell(rr, 5, float(np.sum(p_tail[m]))).number_format = "0.00"
        ws3.cell(rr, 6, float(np.sum(s1["arr_k"][m] * p_tail[m]))).number_format = "$#,##0.0"
        for ci in range(1, 7):
            ws3.cell(rr, ci).font = f_body
            ws3.cell(rr, ci).border = b_box

    ws3.freeze_panes = "A7"
    set_widths(ws3, [46, 18, 22, 24, 20, 22, 18])

    # ==================== TAB 4: Save Desk Impact ====================
    ws4 = wb.create_sheet("Save Desk Impact")
    ws4["A1"] = "Causal Save-Desk 12-Month Renewal Lift per Completed Contact"
    ws4["A1"].font = f_title
    ws4["A2"] = "Full-queue shift-overflow Day-FE + pre-cutoff covariates 2SLS Wald-Bloom IV across 720 historical business days (420 overflow days, 2024-2026)"
    ws4["A2"].font = f_sub

    g2 = r2["golden"]
    s2 = res["s2"]

    ws4["A5"] = "Primary Causal Renewal Lift Estimates (Full-Queue Overflow 2SLS Wald-Bloom IV)"
    ws4["A5"].font = f_sec
    l2_hdrs = ["Segment Scope", "Reduced-Form ITT (pp)", "Causal Lift per Completed Contact (pp)", "Defensible Range (pp)", "Cleaned-Overflow Bias (pp)", "Pooled All-Days OLS (pp)"]
    for ci, h in enumerate(l2_hdrs, start=1):
        ws4.cell(8, ci, h)
    style_hdr(ws4, 8, 6)

    l2_rows = [
        ("Overall Renewal Portfolio", g2["itt_all_pp"], g2["late_all_pp"], "8.94 to 10.52", r2["hurried"]["late_all_pp"], r2["direct"]["late_all_pp"]),
        ("Mid-Market Segment", g2["itt_mm_pp"], g2["late_mm_pp"], "8.12 to 11.59", r2["hurried"]["late_mm_pp"], r2["direct"]["late_mm_pp"]),
        ("Enterprise Segment", g2["itt_ent_pp"], g2["late_ent_pp"], "6.40 to 13.00", r2["hurried"]["late_ent_pp"], r2["direct"]["late_ent_pp"]),
    ]
    for idx, (slbl, itt_v, late_v, rng_s, cl_v, po_v) in enumerate(l2_rows):
        rr = 9 + idx
        ws4.cell(rr, 1, slbl)
        ws4.cell(rr, 2, itt_v).number_format = "+0.00"
        ws4.cell(rr, 3, late_v).number_format = "+0.00"
        ws4.cell(rr, 4, rng_s)
        ws4.cell(rr, 5, cl_v).number_format = "+0.00"
        ws4.cell(rr, 6, po_v).number_format = "+0.00"
        for ci in range(1, 7):
            ws4.cell(rr, ci).font = f_win if (idx == 0 and ci == 3) else f_body
            ws4.cell(rr, ci).border = b_box
            if idx == 0 and ci == 3:
                ws4.cell(rr, ci).fill = fill_win

    ws4["A13"] = f"Precision check: Day-clustered SE = {g2['se_cl_pp']:.3f} pp (95% CI +{g2['late_all_pp'] - 1.96*g2['se_cl_pp']:.2f} to +{g2['late_all_pp'] + 1.96*g2['se_cl_pp']:.2f} pp); HC0 SE = {g2['se_hc0_pp']:.3f} pp; full-overflow Fuzzy RDD = +{r2['variants']['rdd_full_int_u']['late_all_pp']:.2f} pp (uniform) / +{r2['variants']['rdd_full_int_t']['late_all_pp']:.2f} pp (triangular)."
    ws4["A13"].font = f_note

    ws4["A15"] = "Pre-Cutoff Covariate Balance Diagnostic (Executive Sponsor Score Across Cutoff)"
    ws4["A15"].font = f_sec
    bal_hdrs = ["Sample & Inclusion Rule", "Standardized Mean Difference (SMD)", "First-Stage Contact Rate", "Interpretation"]
    for ci, h in enumerate(bal_hdrs, start=1):
        ws4.cell(16, ci, h)
    style_hdr(ws4, 16, 4)

    b2 = r2["balance_smd"]
    bal_rows = [
        ("Overflow Days Retaining UNREACHABLE_ADMIN in Reached Arm", b2["golden_full_queue"], g2["fs_all"], "Balances pre-cutoff covariates cleanly across daily shift cutoff"),
        ("Overflow Days Dropping UNREACHABLE_ADMIN as Cleaning", b2["cleaned_overflow"], 1.0, "Severe asymmetric selection bias: removes unreachable accounts from reached arm only"),
        ("All 720 Days Pooled OLS (Includes Non-Overflow Manual Deferrals)", b2["pooled_all_days"], None, "Mixes manual deferral of healthy accounts on slack days with shift-capacity cutoffs"),
    ]
    for idx, (nm, smd, fs, interp) in enumerate(bal_rows):
        rr = 17 + idx
        ws4.cell(rr, 1, nm)
        ws4.cell(rr, 2, smd).number_format = "0.0000"
        if fs is not None:
            ws4.cell(rr, 3, fs).number_format = "0.000"
        else:
            ws4.cell(rr, 3, "-")
        ws4.cell(rr, 4, interp)
        for ci in range(1, 5):
            ws4.cell(rr, ci).font = f_win if idx == 0 else f_body
            ws4.cell(rr, ci).border = b_box
            if idx == 0:
                ws4.cell(rr, ci).fill = fill_win
            elif idx == 1:
                ws4.cell(rr, ci).fill = fill_warn

    ws4["A22"] = "Historical Queue Disposition Breakdown (58,563 Tickets, Jan 2024 to Oct 2026)"
    ws4["A22"].font = f_sec
    disp_hdrs = ["Disposition Code", "Overflow Days (420 days)", "Non-Overflow Days (300 days)", "Total Tickets"]
    for ci, h in enumerate(disp_hdrs, start=1):
        ws4.cell(23, ci, h)
    style_hdr(ws4, 23, 4)
    ovf_m = s2["ovf_day"]
    for idx, code in enumerate(["CONTACTED_RESCUE_COMPLETE", "UNREACHABLE_ADMIN", "SHIFT_OVERFLOW_UNWORKED", "MANUAL_DEFER_HEALTHY"]):
        rr = 24 + idx
        c_ovf = int(np.sum(ovf_m & (s2["disp"] == code)))
        c_non = int(np.sum((~ovf_m) & (s2["disp"] == code)))
        ws4.cell(rr, 1, code)
        ws4.cell(rr, 2, c_ovf).number_format = "#,##0"
        ws4.cell(rr, 3, c_non).number_format = "#,##0"
        ws4.cell(rr, 4, f"=B{rr}+C{rr}").number_format = "#,##0"
        for ci in range(1, 5):
            ws4.cell(rr, ci).font = f_body
            ws4.cell(rr, ci).border = b_box

    ws4.freeze_panes = "A9"
    set_widths(ws4, [48, 22, 26, 22, 24, 22])

    # ==================== TAB 5: Alert Capture Replay ====================
    ws5 = wb.create_sheet("Alert Capture Replay")
    ws5["A1"] = "PulseGuard Counterfactual Severe Churn Spiral Capture Replay"
    ws5["A1"].font = f_title
    ws5["A2"] = "Empirically identified recursive EWMA baseline exclusion (alpha_m = 0.2400, alpha_v = 0.2800) replayed across 360 accounts x 180 business days (150 severe spirals)"
    ws5["A2"].font = f_sub

    d3 = r3["diagnostics"]
    ws5["A4"] = f"Audit Log State-Transition Identification (Incumbent Dial 1.85): static reproduction = {100.0*d3['hist_static_match']:.2f}%; flagged-day mean transition RMSE = {d3['flagged_dm_rmse_excl']:.4f} (excluded) vs {d3['flagged_dm_rmse_no_excl']:.4f} (unexcluded)."
    ws5["A4"].font = f_bold

    c3_hdrs = [
        "Tier Code", "Package Name", "Alert Dial (tau)", "Recursive Capture (Golden)",
        "Spirals Captured (of 150)", "Static Re-Thresholding", "Mean-Only Update", "Post-Triage Smoothed Replay",
    ]
    for ci, h in enumerate(c3_hdrs, start=1):
        ws5.cell(6, ci, h)
    style_hdr(ws5, 6, len(c3_hdrs))

    for idx, tk in enumerate(["Tier_A", "Tier_B", "Tier_C", "Tier_D", "Tier_E"]):
        rr = 7 + idx
        g_rate = r3["golden"][tk]
        ws5.cell(rr, 1, tk)
        ws5.cell(rr, 2, tiers[tk]["name"])
        ws5.cell(rr, 3, tiers[tk]["tau"]).number_format = "0.00"
        ws5.cell(rr, 4, g_rate).number_format = "0.00%"
        ws5.cell(rr, 5, int(round(g_rate * counts["n_spirals_s3"]))).number_format = "0"
        ws5.cell(rr, 6, r3["hurried"][tk]).number_format = "0.00%"
        ws5.cell(rr, 7, r3["one_fact"][tk]).number_format = "0.00%"
        ws5.cell(rr, 8, r3["over"][tk]).number_format = "0.00%"
        is_w = tk == "Tier_C"
        for ci in range(1, 9):
            c = ws5.cell(rr, ci)
            c.font = f_win if is_w else f_body
            c.border = b_box
            if is_w:
                c.fill = fill_win

    ws5["A14"] = "Empirical State-Update Parameters Recovered from alert_engine_audit_2026.ndjson"
    ws5["A14"].font = f_sec
    p3_hdrs = ["Parameter / Check", "Recovered Value", "Operational Role"]
    for ci, h in enumerate(p3_hdrs, start=1):
        ws5.cell(15, ci, h)
    style_hdr(ws5, 15, 3)
    p3_rows = [
        ("Unflagged Baseline Mean Smoothing (alpha_m)", f"{d3['alpha_m_ols']:.4f}", "OLS slope of delta_m against (x_t - m_t) on unflagged monitoring days"),
        ("Unflagged Baseline Variance Smoothing (alpha_v)", f"{d3['alpha_v_ols']:.4f}", "OLS slope of delta_v against ((x_t - m_t)^2 - v_t) on unclamped unflagged days"),
        ("Baseline SD Floor (s_min)", "2.00", "Minimum baseline standard deviation floor observed across audit log"),
        ("Flagged-Day Transition Mean RMSE (Freeze)", f"{d3['flagged_dm_rmse_excl']:.4f}", "Confirms flagged timestamps leave rolling baseline state unchanged"),
        ("Flagged-Day Transition Mean RMSE (If Updated)", f"{d3['flagged_dm_rmse_no_excl']:.4f}", "Refutes unexcluded rolling update directly from audit log"),
    ]
    for idx, (pl, pv, pr) in enumerate(p3_rows):
        rr = 16 + idx
        ws5.cell(rr, 1, pl)
        ws5.cell(rr, 2, pv)
        ws5.cell(rr, 3, pr)
        for ci in range(1, 4):
            ws5.cell(rr, ci).font = f_body
            ws5.cell(rr, ci).border = b_box

    ws5.freeze_panes = "A7"
    set_widths(ws5, [38, 24, 16, 22, 22, 20, 18, 24])

    wb.save(str(xlsx_path))
    postprocess.normalize_ooxml(
        str(xlsx_path),
        creator="Patricia Yang",
        last_by="Patricia Yang",
        created="2027-01-02T14:55:00Z",
        modified="2027-01-02T16:40:00Z",
        title="CairnDesk FY2027 Proactive Retention Operating Tier Model",
        excel=True,
        company=COMPANY,
    )

    postprocess.own_mtimes(str(golden_dir), GOLDEN_MTIMES)
    return tier_rows


# ---------------------------------------------------------------------------
# 5. Write figures.json, effort.json, metadata.json
# ---------------------------------------------------------------------------
def write_artifacts(res, tier_rows):
    r1, r2, r3 = res["r1"], res["r2"], res["r3"]
    counts = res["counts"]
    g_m = res["golden_m"]

    # 37 one-at-a-time + cross-step battery matching core.py
    battery_combos = (
        [(k1, "day_fe_cov_2sls", "ols_ewma") for k1 in r1["variants"]]
        + [("reml_seg", k2, "ols_ewma") for k2 in r2["variants"] if k2 != "day_fe_cov_2sls"]
        + [("reml_seg", "day_fe_cov_2sls", k3) for k3 in r3["variants"] if k3 != "ols_ewma"]
        + [
            ("ml_seg", "mh_wald", "med_ewma"),
            ("mom_dl", "rdd_full_int_u", "h2_fit_ewma"),
            ("hb_grid", "rdd_bw20_fe_t", "h1_fit_ewma"),
        ]
    )
    bat_winners = []
    bat_margins = []
    for k1, k2, k3 in battery_combos:
        vm = core.eval_tiers(r1["variants"][k1]["arr_breach_k"], r2["variants"][k2]["late_all_pp"], r3["variants"][k3])
        srt = sorted(vm.items(), key=lambda kv: -kv[1])
        bat_winners.append((f"{k1}+{k2}+{k3}", srt[0][0], srt[0][1], srt[0][1] - srt[1][1]))
        bat_margins.append(srt[0][1] - srt[1][1])

    # Full 1,078 simultaneous combinations (7 Step 1 x 22 Step 2 x 7 Step 3)
    simul_margins = []
    simul_flips = 0
    for k1, k2, k3 in itertools.product(r1["variants"], r2["variants"], r3["variants"]):
        vm = core.eval_tiers(r1["variants"][k1]["arr_breach_k"], r2["variants"][k2]["late_all_pp"], r3["variants"][k3])
        srt = sorted(vm.items(), key=lambda kv: -kv[1])
        if srt[0][0] != "Tier_C":
            simul_flips += 1
        simul_margins.append(srt[0][1] - srt[1][1])

    # Break-even LATE corridor for Tier_C vs Tier_A and Tier_E
    arr_g = r1["golden"]["arr_breach_k"]
    qc = core.TIERS["Tier_C"]["q"] * r3["golden"]["Tier_C"]
    qa = core.TIERS["Tier_A"]["q"] * r3["golden"]["Tier_A"]
    qe = core.TIERS["Tier_E"]["q"] * r3["golden"]["Tier_E"]
    be_vs_a_pp = 100.0 * (core.TIERS["Tier_C"]["cost_k"] - core.TIERS["Tier_A"]["cost_k"]) / (arr_g * (qc - qa))
    be_vs_e_pp = 100.0 * (core.TIERS["Tier_E"]["cost_k"] - core.TIERS["Tier_C"]["cost_k"]) / (arr_g * (qe - qc))

    r1_gold = {
        "n_breach": round(r1["golden"]["n_breach"], 2),
        "arr_breach_k": round(r1["golden"]["arr_breach_k"], 1),
        "n_breach_mm": round(r1["golden"]["n_breach_mm"], 2),
    }
    r2_gold = {
        "late_all_pp": round(r2["golden"]["late_all_pp"], 2),
        "late_mm_pp": round(r2["golden"]["late_mm_pp"], 2),
        "late_ent_pp": round(r2["golden"]["late_ent_pp"], 2),
    }
    r3_gold = {
        "Tier_D_pct": round(100.0 * r3["golden"]["Tier_D"], 2),
        "Tier_A_pct": round(100.0 * r3["golden"]["Tier_A"], 2),
        "Tier_B_pct": round(100.0 * r3["golden"]["Tier_B"], 2),
    }
    r4_gold = {
        "step1_var_ratio": round(r1["falsification"]["golden"], 3),
        "step2_smd": round(r2["balance_smd"]["golden_full_queue"], 4),
        "step3_flagged_dm_rmse": round(r3["diagnostics"]["flagged_dm_rmse_excl"], 4),
    }

    m_s1 = core.eval_tiers(r1["hurried"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["golden"])
    m_s2 = core.eval_tiers(r1["golden"]["arr_breach_k"], r2["hurried"]["late_all_pp"], r3["golden"])
    m_s3 = core.eval_tiers(r1["golden"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["hurried"])
    m_s12 = core.eval_tiers(r1["hurried"]["arr_breach_k"], r2["hurried"]["late_all_pp"], r3["golden"])
    m_s13 = core.eval_tiers(r1["hurried"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["hurried"])
    m_s23 = core.eval_tiers(r1["golden"]["arr_breach_k"], r2["hurried"]["late_all_pp"], r3["hurried"])
    m_s123 = res["rigorous_m"]
    m_over1 = core.eval_tiers(r1["over"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["golden"])
    m_over2 = core.eval_tiers(r1["golden"]["arr_breach_k"], r2["over"]["late_all_pp"], r3["golden"])
    m_over3 = core.eval_tiers(r1["golden"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["over"])

    win_of = lambda d: max(d, key=lambda k: d[k])

    s1 = res["s1"]
    g1 = r1["golden"]
    mm_m = s1["seg"] == 0
    ent_m = s1["seg"] == 1
    vi_mm = g1["tau2"] + g1["sig2"] / s1["n_obs"][mm_m]
    mu_mm_reml = float(np.sum((1.0 / vi_mm) * s1["y_bar"][mm_m]) / np.sum(1.0 / vi_mm))
    vi_ent = g1["tau2"] + g1["sig2"] / s1["n_obs"][ent_m]
    mu_ent_reml = float(np.sum((1.0 / vi_ent) * s1["y_bar"][ent_m]) / np.sum(1.0 / vi_ent))

    g2 = r2["golden"]
    ci_cl = [round(g2["late_all_pp"] - 1.96 * g2["se_cl_pp"], 2), round(g2["late_all_pp"] + 1.96 * g2["se_cl_pp"], 2)]
    ci_hc0 = [round(g2["late_all_pp"] - 1.96 * g2["se_hc0_pp"], 2), round(g2["late_all_pp"] + 1.96 * g2["se_hc0_pp"], 2)]

    figures = {
        "recommendation_tier": "Tier_C",
        "recommendation_package": "Core Pulse",
        "runner_up_tier": "Tier_E",
        "as_of": AS_OF,
        "seed": core.SEED,
        "util_floor_pct": core.UTIL_FLOOR,
        "incumbent_dial": core.TAU_INCUMBENT,
        "renewal_horizon_months": 12,
        "heavy_overflow_threshold_tickets": 34,
        "ci_level_pct": 95,
        "counts": counts,
        "R1_step1_summary": r1_gold,
        "R2_step2_summary": r2_gold,
        "R3_step3_summary": r3_gold,
        "R4_diagnostics": r4_gold,
        "R5_recommendation": "Tier_C",
        "step1": {
            "n_breach": r1_gold["n_breach"],
            "arr_breach_k": r1_gold["arr_breach_k"],
            "arr_breach_usd": round(r1["golden"]["arr_breach_k"] * 1000.0),
            "n_breach_mm": r1_gold["n_breach_mm"],
            "n_breach_ent": round(r1["golden"]["n_breach"] - r1["golden"]["n_breach_mm"], 2),
            "breach_share_pct": round(100.0 * r1["golden"]["n_breach"] / counts["n_ws_total"], 2),
            "mu_mm_reml": round(mu_mm_reml, 2),
            "mu_ent_reml": round(mu_ent_reml, 2),
            "tau_sd": round(math.sqrt(g1["tau2"]), 2),
            "tau2": round(g1["tau2"], 2),
            "sigma_w_sd": round(math.sqrt(g1["sig2"]), 2),
            "sigma_w2": round(g1["sig2"], 2),
            "band_n_breach": [134.0, 141.8],
            "band_arr_breach_k": [12370.0, 13340.0],
            "band_n_breach_mm": [77.01, 87.12],
            "blup_n_breach": round(r1["hurried"]["n_breach"], 1),
            "blup_arr_breach_k": round(r1["hurried"]["arr_breach_k"], 1),
            "blup_n_breach_mm": round(r1["hurried"]["n_breach_mm"], 1),
            "blup_var_ratio": round(r1["falsification"]["rigorous"], 3),
            "raw_n_breach": round(r1["direct"]["n_breach"], 1),
            "raw_arr_breach_k": round(r1["direct"]["arr_breach_k"], 1),
            "raw_n_breach_mm": round(r1["direct"]["n_breach_mm"], 1),
            "raw_var_ratio": round(r1["falsification"]["direct"], 3),
            "golden_var_ratio": round(r1["falsification"]["golden"], 3),
            "variants": {
                k: {
                    "n_breach": round(v["n_breach"], 2),
                    "arr_breach_k": round(v["arr_breach_k"], 1),
                    "n_breach_mm": round(v["n_breach_mm"], 2),
                }
                for k, v in r1["variants"].items()
            },
        },
        "step2": {
            "late_all_pp": r2_gold["late_all_pp"],
            "late_mm_pp": r2_gold["late_mm_pp"],
            "late_ent_pp": r2_gold["late_ent_pp"],
            "itt_all_pp": round(g2["itt_all_pp"], 2),
            "itt_mm_pp": round(g2["itt_mm_pp"], 2),
            "itt_ent_pp": round(g2["itt_ent_pp"], 2),
            "first_stage_contact_rate": round(g2["fs_all"], 3),
            "first_stage_contact_pct": round(100.0 * g2["fs_all"], 1),
            "se_hc0_pp": round(g2["se_hc0_pp"], 3),
            "se_cl_pp": round(g2["se_cl_pp"], 3),
            "ci95_hc0_pp": ci_hc0,
            "ci95_cl_pp": ci_cl,
            "be_vs_tier_a_pp": round(be_vs_a_pp, 2),
            "be_vs_tier_e_pp": round(be_vs_e_pp, 2),
            "band_late_all_pp": [8.94, 10.52],
            "band_late_mm_pp": [8.12, 11.59],
            "band_late_ent_pp": [6.40, 13.00],
            "cleaned_ovf_all_pp": round(r2["hurried"]["late_all_pp"], 2),
            "cleaned_ovf_mm_pp": round(r2["hurried"]["late_mm_pp"], 2),
            "cleaned_ovf_ent_pp": round(r2["hurried"]["late_ent_pp"], 2),
            "pooled_ols_all_pp": round(r2["direct"]["late_all_pp"], 2),
            "pooled_ols_mm_pp": round(r2["direct"]["late_mm_pp"], 2),
            "pooled_ols_ent_pp": round(r2["direct"]["late_ent_pp"], 2),
            "smd_full_queue": round(r2["balance_smd"]["golden_full_queue"], 4),
            "smd_cleaned_overflow": round(r2["balance_smd"]["cleaned_overflow"], 4),
            "smd_pooled": round(r2["balance_smd"]["pooled_all_days"], 4),
            "variants": {
                k: {
                    "late_all_pp": round(v["late_all_pp"], 2),
                    "late_mm_pp": round(v["late_mm_pp"], 2),
                    "late_ent_pp": round(v["late_ent_pp"], 2),
                }
                for k, v in r2["variants"].items()
            },
        },
        "step3": {
            "alpha_m_ols": round(r3["diagnostics"]["alpha_m_ols"], 4),
            "alpha_v_ols": round(r3["diagnostics"]["alpha_v_ols"], 4),
            "s_min": 2.0,
            "warmup_days": 20,
            "spiral_window_days": 11,
            "hist_static_match_pct": round(100.0 * r3["diagnostics"]["hist_static_match"], 2),
            "flagged_dm_rmse_excl": round(r3["diagnostics"]["flagged_dm_rmse_excl"], 4),
            "flagged_dm_rmse_no_excl": round(r3["diagnostics"]["flagged_dm_rmse_no_excl"], 4),
            "capture_pct": {tk: round(100.0 * r3["golden"][tk], 2) for tk in sorted(core.TIERS)},
            "capture_counts": {tk: int(round(r3["golden"][tk] * counts["n_spirals_s3"])) for tk in sorted(core.TIERS)},
            "static_capture_pct": {tk: round(100.0 * r3["hurried"][tk], 2) for tk in sorted(core.TIERS)},
            "mean_only_capture_pct": {tk: round(100.0 * r3["one_fact"][tk], 2) for tk in sorted(core.TIERS)},
            "post_triage_capture_pct": {tk: round(100.0 * r3["over"][tk], 2) for tk in sorted(core.TIERS)},
            "band_Tier_D_pct": [54.3, 57.7],
            "band_Tier_A_pct": [64.7, 68.7],
            "band_Tier_B_pct": [71.1, 75.5],
            "band_Tier_C_pct": [89.0, 90.2],
            "band_Tier_E_pct": [97.0, 98.0],
            "variants": {
                k: {tk: round(100.0 * v[tk], 2) for tk in sorted(core.TIERS)}
                for k, v in r3["variants"].items()
            },
        },
        "tiers": tier_rows,
        "combine": {
            "golden_net_k": {tk: round(g_m[tk], 1) for tk in sorted(g_m)},
            "golden_margin_k": round(g_m["Tier_C"] - g_m["Tier_E"], 1),
            "min_battery_margin_k": round(min(bat_margins), 1),
            "simul_combo_count": len(simul_margins),
            "simul_flips": simul_flips,
            "min_simul_margin_k": round(min(simul_margins), 1),
            "rigorous_net_k": {tk: round(res["rigorous_m"][tk], 1) for tk in sorted(g_m)},
            "direct_net_k": {tk: round(res["direct_m"][tk], 1) for tk in sorted(g_m)},
            "drop_S1_net_k": {tk: round(m_s1[tk], 1) for tk in sorted(g_m)},
            "drop_S2_net_k": {tk: round(m_s2[tk], 1) for tk in sorted(g_m)},
            "drop_S3_net_k": {tk: round(m_s3[tk], 1) for tk in sorted(g_m)},
            "over_S1_net_k": {tk: round(m_over1[tk], 1) for tk in sorted(g_m)},
            "over_S2_net_k": {tk: round(m_over2[tk], 1) for tk in sorted(g_m)},
            "over_S3_net_k": {tk: round(m_over3[tk], 1) for tk in sorted(g_m)},
            "battery_count": len(battery_combos),
        },
    }
    with open(GEN_DIR / "figures.json", "w", encoding="utf-8") as fh:
        json.dump(figures, fh, indent=2)

    # ---- effort.json (v6 rubric schema) ----
    pert_list = []
    for lbl, a_mult, l_mult, c_shift in [
        ("Step 1 vulnerable ARR -5%", 0.95, 1.0, 0.0),
        ("Step 1 vulnerable ARR +5%", 1.05, 1.0, 0.0),
        ("Step 2 causal lift -10%", 1.0, 0.90, 0.0),
        ("Step 2 causal lift +10%", 1.0, 1.10, 0.0),
        ("Step 3 Tier_C capture -1.5 pp", 1.0, 1.0, -0.015),
        ("Step 3 Tier_E capture +1.5 pp", 1.0, 1.0, +0.015),
    ]:
        c_mod = dict(r3["golden"])
        if c_shift < 0:
            c_mod["Tier_C"] = max(0.0, c_mod["Tier_C"] + c_shift)
        elif c_shift > 0:
            c_mod["Tier_E"] = min(1.0, c_mod["Tier_E"] + c_shift)
        pm = core.eval_tiers(r1["golden"]["arr_breach_k"] * a_mult, r2["golden"]["late_all_pp"] * l_mult, c_mod)
        pert_list.append({"input": lbl, "answer": win_of(pm)})

    effort_obj = {
        "rubric": "v6",
        "steps": {
            "Step1": {"title": "Vulnerable FY2027 renewal book below 55% seat utilization", "hard": True, "share": 25.0},
            "Step2": {"title": "Causal Save-Desk renewal lift per completed contact", "hard": True, "share": 25.0},
            "Step3": {"title": "Counterfactual severe-churn-spiral alert capture rates", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Vulnerable FY2027 renewal book",
                "step": "Step1",
                "graded_as": "Ask 1 (Step 1)",
                "figure": "R1_step1_summary",
                "depends": [],
                "golden": r1_gold,
                "bands": {
                    "n_breach": [134.0, 141.8],
                    "arr_breach_k": [12370.0, 13340.0],
                    "n_breach_mm": [77.01, 87.12],
                },
                "precedent": ["L28", "L08"],
                "passes": {
                    "quick": {
                        "n_breach": round(r1["direct"]["n_breach"], 1),
                        "arr_breach_k": round(r1["direct"]["arr_breach_k"], 1),
                        "n_breach_mm": round(r1["direct"]["n_breach_mm"], 1),
                    },
                    "careful": {
                        "n_breach": round(r1["hurried"]["n_breach"], 1),
                        "arr_breach_k": round(r1["hurried"]["arr_breach_k"], 1),
                        "n_breach_mm": round(r1["hurried"]["n_breach_mm"], 1),
                    },
                    "thorough": r1_gold,
                },
            },
            {
                "id": "R2",
                "name": "Causal Save-Desk renewal lift",
                "step": "Step2",
                "graded_as": "Ask 2 (Step 2)",
                "figure": "R2_step2_summary",
                "depends": [],
                "golden": r2_gold,
                "bands": {
                    "late_all_pp": [8.94, 10.52],
                    "late_mm_pp": [8.12, 11.59],
                    "late_ent_pp": [6.40, 13.00],
                },
                "precedent": ["L09", "L01"],
                "passes": {
                    "quick": {
                        "late_all_pp": round(r2["direct"]["late_all_pp"], 2),
                        "late_mm_pp": round(r2["direct"]["late_mm_pp"], 2),
                        "late_ent_pp": round(r2["direct"]["late_ent_pp"], 2),
                    },
                    "careful": {
                        "late_all_pp": round(r2["hurried"]["late_all_pp"], 2),
                        "late_mm_pp": round(r2["hurried"]["late_mm_pp"], 2),
                        "late_ent_pp": round(r2["hurried"]["late_ent_pp"], 2),
                    },
                    "thorough": r2_gold,
                },
            },
            {
                "id": "R3",
                "name": "Counterfactual alert capture rates",
                "step": "Step3",
                "graded_as": "Ask 3 (Step 3)",
                "figure": "R3_step3_summary",
                "depends": [],
                "golden": r3_gold,
                "bands": {
                    "Tier_D_pct": [54.3, 57.7],
                    "Tier_A_pct": [64.7, 68.7],
                    "Tier_B_pct": [71.1, 75.5],
                },
                "precedent": ["L29", "L11"],
                "passes": {
                    "quick": {
                        "Tier_D_pct": round(100.0 * r3["direct"]["Tier_D"], 2),
                        "Tier_A_pct": round(100.0 * r3["direct"]["Tier_A"], 2),
                        "Tier_B_pct": round(100.0 * r3["direct"]["Tier_B"], 2),
                    },
                    "careful": {
                        "Tier_D_pct": round(100.0 * r3["hurried"]["Tier_D"], 2),
                        "Tier_A_pct": round(100.0 * r3["hurried"]["Tier_A"], 2),
                        "Tier_B_pct": round(100.0 * r3["hurried"]["Tier_B"], 2),
                    },
                    "thorough": r3_gold,
                },
            },
            {
                "id": "R4",
                "name": "Orthogonal specification diagnostics",
                "graded_as": "Step-by-Step diagnostic (0 pt)",
                "figure": "R4_diagnostics",
                "depends": [],
                "independent": "raw metering panel, CRM pre-cutoff snapshots, and NDJSON audit log",
                "golden": r4_gold,
                "bands": {
                    "step1_var_ratio": [0.98, 1.02],
                    "step2_smd": [0.0, 0.05],
                    "step3_flagged_dm_rmse": [0.0, 0.05],
                },
                "precedent": ["L28", "L29"],
                "passes": {
                    "quick": {
                        "step1_var_ratio": round(r1["falsification"]["direct"], 3),
                        "step2_smd": round(r2["balance_smd"]["pooled_all_days"], 4),
                        "step3_flagged_dm_rmse": round(r3["diagnostics"]["flagged_dm_rmse_no_excl"], 4),
                    },
                    "careful": {
                        "value": {
                            "step1_var_ratio": round(r1["falsification"]["rigorous"], 3),
                            "step2_smd": round(r2["balance_smd"]["cleaned_overflow"], 4),
                            "step3_flagged_dm_rmse": round(r3["diagnostics"]["flagged_dm_rmse_no_excl"], 4),
                        },
                        "grade": "partly",
                        "why": "Careful pass runs in-sample REML ICC/residuals, overflow t-stats, and incumbent dial match (99.99%), omitting the three orthogonal refutation checks.",
                    },
                    "thorough": r4_gold,
                },
            },
            {
                "id": "R5",
                "name": "Tier_C recommendation and net value",
                "graded_as": "Final Recommendation",
                "figure": "R5_recommendation",
                "depends": ["R1", "R2", "R3"],
                "golden": "Tier_C",
                "precedent": ["L28", "L09"],
                "passes": {
                    "quick": win_of(res["direct_m"]),
                    "careful": win_of(res["rigorous_m"]),
                    "thorough": "Tier_C",
                },
            },
        ],
        "hints": [
            {
                "sentence": "Thresholding REML BLUP point predictions undercounts vulnerable workspaces due to shrinkage under-dispersion.",
                "rescues": ["R1"],
            },
            {
                "sentence": "Dropping UNREACHABLE_ADMIN tickets before overflow regression breaks pre-cutoff covariate balance.",
                "rescues": ["R2"],
            },
            {
                "sentence": "PulseGuard freezes its rolling EWMA mean and variance on historically flagged days.",
                "rescues": ["R3"],
            },
        ],
        "routes": [
            {"name": "Golden (REML posterior tail + full-queue overflow 2SLS + recursive EWMA replay)", "answer": "Tier_C", "golden": True},
            {"name": "Rigorous standard shortcut (BLUP + cleaned overflow + static z-score)", "answer": win_of(m_s123)},
            {"name": "Step 1 BLUP shortcut alone", "answer": win_of(m_s1)},
            {"name": "Step 2 cleaned-overflow shortcut alone", "answer": win_of(m_s2)},
            {"name": "Step 3 static z-score shortcut alone", "answer": win_of(m_s3)},
            {"name": "Step 1 raw averages overshoot alone", "answer": win_of(m_over1)},
        ],
        "factorial": {
            "profile": "each",
            "golden_answer": "Tier_C",
            "reflex_route": {"answer": win_of(m_s123)},
            "pairs": [
                {"steps": ["Step1", "Step2"], "answer": win_of(m_s12)},
                {"steps": ["Step1", "Step3"], "answer": win_of(m_s13)},
                {"steps": ["Step2", "Step3"], "answer": win_of(m_s23)},
            ],
            "judgments": [
                {
                    "id": "S1",
                    "name": "Posterior tail-probability integration vs REML BLUP point thresholding",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L28", "L08"],
                    "dropped": {"answer": win_of(m_s1), "results_moved": ["R1", "R5"]},
                    "alone": {"answer": win_of(m_s23), "results_rescued": ["R1"]},
                },
                {
                    "id": "S2",
                    "name": "Full-queue overflow ITT / Wald-Bloom IV keeping unreachable tickets",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L09", "L01"],
                    "dropped": {"answer": win_of(m_s2), "results_moved": ["R2", "R5"]},
                    "alone": {"answer": win_of(m_s13), "results_rescued": ["R2"]},
                },
                {
                    "id": "S3",
                    "name": "Recursive EWMA flagged-day baseline exclusion replay",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L29", "L11"],
                    "dropped": {"answer": win_of(m_s3), "results_moved": ["R3", "R5"]},
                    "alone": {"answer": win_of(m_s12), "results_rescued": ["R3"]},
                },
                {
                    "id": "M1",
                    "name": "Metering v2/v3 unit normalization, ID alignment, and epoch UTC parsing",
                    "kind": "reflex",
                    "precedent": ["R14"],
                },
            ],
        },
        "forcing": {
            "kind": "set",
            "golden_answer": "Tier_C",
            "golden_family": [
                {"name": name, "answer": win}
                for name, win, _, _ in bat_winners[:18]
            ],
            "shortcuts": [
                {"name": "Rigorous standard shortcut", "answer": win_of(m_s123)},
                {"name": "Direct naive route", "answer": win_of(res["direct_m"])},
                {"name": "Step 1 BLUP alone", "answer": win_of(m_s1)},
                {"name": "Step 2 cleaned overflow alone", "answer": win_of(m_s2)},
                {"name": "Step 3 static replay alone", "answer": win_of(m_s3)},
            ],
            "perturbations": pert_list,
        },
    }
    with open(GEN_DIR / "effort.json", "w", encoding="utf-8") as fh:
        json.dump(effort_obj, fh, indent=2)

    # ---- metadata.json (outside target/, zero graded figures, zero stump/method vocabulary) ----
    meta_obj = {
        "task_id": "ag_task15",
        "domain": "Product Analytics",
        "subdomain": "churn-propensity-uplift-modeling",
        "analysis_type": "Opportunity Sizing & Decision Support",
        "organisation": COMPANY,
        "location": "Austin, Texas, USA",
        "currency": "USD",
        "as_of": AS_OF,
        "decision_horizon": "FY2027 (1 January 2027 to 31 December 2027)",
        "deliverables": [
            "cairndesk_fy2027_retention_model.xlsx",
            "cairndesk_fy2027_tier_evaluation.csv",
        ],
        "distractor_files": [
            "marketing_web_funnel_2026.tsv",
            "feature_flag_rollouts_2026.json",
            "nps_quarterly_verbatims_2026.csv",
        ],
        "stated_inputs": [
            "55.0", "1.85", "2.45", "2.25", "1.95", "2.75", "1.60",
            "0.50", "0.64", "0.78", "0.94", "0.98",
            "155000", "315000", "455000", "515000", "895000",
            "155", "315", "455", "515", "895", "20", "11",
        ],
        "field_terms": [
            "active-seat utilization", "Save-Desk", "PulseGuard", "ARR", "churn spiral",
            "Mid-Market", "Enterprise", "workspace", "disposition", "telemetry",
        ],
        "provenance": {
            "generation_mode": "operational_process_simulation",
            "license": "CC-BY-4.0 (original operational extracts created for CairnDesk Inc. scenario)",
            "pull_date": "2026-12-30",
            "files": [
                {"file": "cairndesk_fy27_retention_operating_plan.pdf", "source": "CairnDesk Product Operations", "pull_date": "2026-12-29", "license": "CC-BY-4.0"},
                {"file": "fy2027_package_tiers_and_arr_book.xlsx", "source": "CairnDesk Finance & RevOps", "pull_date": "2026-12-30", "license": "CC-BY-4.0"},
                {"file": "seat_metering_weekly_2026.csv", "source": "CairnDesk Seat Metering Service", "pull_date": "2026-12-30", "license": "CC-BY-4.0"},
                {"file": "seat_agent_v3_rollout_dates.json", "source": "CairnDesk Metering Ops", "pull_date": "2026-12-29", "license": "CC-BY-4.0"},
                {"file": "savedesk_queue_attempts_2024_2026.csv", "source": "CairnDesk Customer Success CRM", "pull_date": "2026-12-28", "license": "CC-BY-4.0"},
                {"file": "billing_renewal_outcomes.db", "source": "CairnDesk Corporate Billing Ledger", "pull_date": "2026-12-30", "license": "CC-BY-4.0"},
                {"file": "cs_pod_shift_calendar_2024_2026.csv", "source": "CairnDesk CS Workforce Operations", "pull_date": "2026-12-28", "license": "CC-BY-4.0"},
                {"file": "workspace_telemetry_daily_2026.csv", "source": "CairnDesk PulseGuard Ingestion", "pull_date": "2026-12-26", "license": "CC-BY-4.0"},
                {"file": "alert_engine_audit_2026.ndjson", "source": "CairnDesk PulseGuard Engine Audit", "pull_date": "2026-12-27", "license": "CC-BY-4.0"},
                {"file": "severe_churn_incidents_2026.csv", "source": "CairnDesk Retention Engineering Register", "pull_date": "2026-12-28", "license": "CC-BY-4.0"},
                {"file": "telemetry_post_triage_cleaned.csv", "source": "CairnDesk On-Call Triage Pipeline", "pull_date": "2026-12-27", "license": "CC-BY-4.0"},
                {"file": "marketing_web_funnel_2026.tsv", "source": "CairnDesk Web Analytics", "pull_date": "2026-12-29", "license": "CC-BY-4.0"},
                {"file": "feature_flag_rollouts_2026.json", "source": "CairnDesk Release Engineering", "pull_date": "2026-12-23", "license": "CC-BY-4.0"},
                {"file": "nps_quarterly_verbatims_2026.csv", "source": "CairnDesk Customer Insights", "pull_date": "2026-12-30", "license": "CC-BY-4.0"},
            ],
        },
    }
    with open(TASK_DIR / "metadata.json", "w", encoding="utf-8") as fh:
        json.dump(meta_obj, fh, indent=2)

    return figures


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="Write only the target pack to this directory (for byte-identical rebuild checks)")
    args = ap.parse_args(argv)

    if args.out:
        out_dir = Path(args.out)
        if out_dir.exists():
            shutil.rmtree(out_dir)
        build_pack(out_dir)
        return 0

    target_dir = TASK_DIR / "target"
    golden_dir = TASK_DIR / "golden"
    if target_dir.exists():
        shutil.rmtree(target_dir)
    if golden_dir.exists():
        shutil.rmtree(golden_dir)

    build_pack(target_dir)
    res = compute_from_disk(target_dir)
    tier_rows = build_goldens(res, golden_dir)
    figs = write_artifacts(res, tier_rows)

    postprocess.zip_folder(str(target_dir), str(TASK_DIR / "target.zip"), prefix="", zone=TZ_NAME)
    postprocess.zip_folder(str(golden_dir), str(TASK_DIR / "cairndesk_fy2027_retention_golden.zip"), prefix="", zone=TZ_NAME)

    print("BUILD COMPLETE: ag_task15")
    print(f"  Step 1 (disk): N={figs['step1']['n_breach']:.2f}, ARR=${figs['step1']['arr_breach_k']:.1f}k, MM={figs['step1']['n_breach_mm']:.2f}")
    print(f"  Step 2 (disk): LATE_all=+{figs['step2']['late_all_pp']:.2f} pp (Clust 95% CI {figs['step2']['ci95_cl_pp']}), MM=+{figs['step2']['late_mm_pp']:.2f} pp, ENT=+{figs['step2']['late_ent_pp']:.2f} pp")
    print(f"  Step 3 (disk): Tier_D={figs['step3']['capture_pct']['Tier_D']:.2f}%, Tier_A={figs['step3']['capture_pct']['Tier_A']:.2f}%, Tier_B={figs['step3']['capture_pct']['Tier_B']:.2f}%, Tier_C={figs['step3']['capture_pct']['Tier_C']:.2f}%, Tier_E={figs['step3']['capture_pct']['Tier_E']:.2f}%")
    print(f"  Combine: Winner={figs['recommendation_tier']} (+${figs['combine']['golden_net_k']['Tier_C']:.1f}k, margin +${figs['combine']['golden_margin_k']:.1f}k over Tier_E; 37-var min +${figs['combine']['min_battery_margin_k']:.1f}k; 1,078-simul min +${figs['combine']['min_simul_margin_k']:.1f}k)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
