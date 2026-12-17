#!/usr/bin/env python3
"""ag_task15/generator/build.py -- End-to-end deterministic builder (arch v2) for Hearthline Market Inc.
FY2027 'Hearthline Plus' Integrated Commerce and Membership Relaunch Authorization Verdict.

Generates:
  1. All 13 input files under ag_task15/target/ (or --out <dir> for byte-identical rebuild verification)
     across 7 formats: PDF (LibreOffice Writer via officepdf.py), XLSX (Excel dialect + shared strings
     via postprocess.py), CSV (including 2 large messy CSVs: 64,000 and 120,000 rows), SQLite (.db),
     NDJSON (.ndjson), TSV (.tsv), and JSON (.json).
  2. Recomputes every golden, variant (27 one-at-a-time + 720 simultaneous combinations), shortcut,
     run-route, and structural diagnostic directly from the cut files on disk.
  3. Writes generator/figures.json, generator/effort.json, metadata.json, golden deliverables
     (hearthline_fy2027_relaunch_model.xlsx, hearthline_fy2027_metro_equilibrium.csv), target.zip,
     and hearthline_fy2027_relaunch_golden.zip.
"""
import argparse
import csv
import datetime as dt
import hashlib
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

COMPANY = "Hearthline Market Inc."
AS_OF = "2026-12-31"
TZ_NAME = "America/Toronto"

PLAN_LABELS = ["Basic", "Plus_Monthly", "Plus_Annual", "Household_Pro"]
BUYER_TIERS = ["Design_Enthusiast", "Everyday_Home", "Value_Shopper"]
MERCHANT_TIERS = ["Verified_Artisan", "Curated_Boutique", "Standard_Catalog"]

# 48 realistic North American metros: first 12 are the designated Canadian FY2027 launch metros
# (listed in non-alphabetical operational order to avoid alphabetical-order tells)
METROS_48 = [
    # 12 Canadian FY2027 target launch metros (aligned to real-world CMA scale ranking)
    ("Ottawa", "CA", "ON", "ca-ottawa-on", True),
    ("Montreal", "CA", "QC", "ca-montreal-qc", True),
    ("Edmonton", "CA", "AB", "ca-edmonton-ab", True),
    ("Hamilton", "CA", "ON", "ca-hamilton-on", True),
    ("Calgary", "CA", "AB", "ca-calgary-ab", True),
    ("Kitchener", "CA", "ON", "ca-kitchener-on", True),
    ("Halifax", "CA", "NS", "ca-halifax-ns", True),
    ("Winnipeg", "CA", "MB", "ca-winnipeg-mb", True),
    ("Vancouver", "CA", "BC", "ca-vancouver-bc", True),
    ("Toronto", "CA", "ON", "ca-toronto-on", True),
    ("Quebec City", "CA", "QC", "ca-quebec-city-qc", True),
    ("Victoria", "CA", "BC", "ca-victoria-bc", True),
    # 36 non-target US operating metros (aligned to real-world MSA scale ranking; no shared first-word city pairs)
    ("Philadelphia", "US", "PA", "us-philadelphia-pa", False),
    ("Minneapolis", "US", "MN", "us-minneapolis-mn", False),
    ("Chicago", "US", "IL", "us-chicago-il", False),
    ("Kansas City", "US", "MO", "us-kansas-city-mo", False),
    ("Sacramento", "US", "CA", "us-sacramento-ca", False),
    ("Houston", "US", "TX", "us-houston-tx", False),
    ("Raleigh", "US", "NC", "us-raleigh-nc", False),
    ("Columbus", "US", "OH", "us-columbus-oh", False),
    ("Seattle", "US", "WA", "us-seattle-wa", False),
    ("Pittsburgh", "US", "PA", "us-pittsburgh-pa", False),
    ("Phoenix", "US", "AZ", "us-phoenix-az", False),
    ("Detroit", "US", "MI", "us-detroit-mi", False),
    ("Oakland", "US", "CA", "us-oakland-ca", False),
    ("Austin", "US", "TX", "us-austin-tx", False),
    ("Los Angeles", "US", "CA", "us-los-angeles-ca", False),
    ("Nashville", "US", "TN", "us-nashville-tn", False),
    ("Rochester", "US", "NY", "us-rochester-ny", False),
    ("Denver", "US", "CO", "us-denver-co", False),
    ("New York", "US", "NY", "us-new-york-ny", False),
    ("Baltimore", "US", "MD", "us-baltimore-md", False),
    ("Atlanta", "US", "GA", "us-atlanta-ga", False),
    ("Charlotte", "US", "NC", "us-charlotte-nc", False),
    ("Cincinnati", "US", "OH", "us-cincinnati-oh", False),
    ("Portland", "US", "OR", "us-portland-or", False),
    ("Boston", "US", "MA", "us-boston-ma", False),
    ("Providence", "US", "RI", "us-providence-ri", False),
    ("Buffalo", "US", "NY", "us-buffalo-ny", False),
    ("Cleveland", "US", "OH", "us-cleveland-oh", False),
    ("Dallas", "US", "TX", "us-dallas-tx", False),
    ("Omaha", "US", "NE", "us-omaha-ne", False),
    ("Indianapolis", "US", "IN", "us-indianapolis-in", False),
    ("Milwaukee", "US", "WI", "us-milwaukee-wi", False),
    ("Salt Lake City", "US", "UT", "us-salt-lake-city-ut", False),
    ("Washington", "US", "DC", "us-washington-dc", False),
    ("Hartford", "US", "CT", "us-hartford-ct", False),
    ("Tampa", "US", "FL", "us-tampa-fl", False),
]

PROVINCE_TAX = {
    "ON": 0.13,
    "BC": 0.12,
    "QC": 0.14975,
    "AB": 0.05,
    "MB": 0.12,
    "NS": 0.14,
    "SK": 0.11,
    "NB": 0.15,
    "NL": 0.15,
}
PROVINCE_LIST = ["ON", "BC", "QC", "AB", "MB", "NS", "SK", "NB", "NL"]
PROVINCE_WEIGHTS = [0.38, 0.17, 0.18, 0.12, 0.04, 0.04, 0.03, 0.02, 0.02]

CATEGORIES = [
    ("Ceramics & Tableware", 0.59),
    ("Linens & Textiles", 0.57),
    ("Kitchen & Pantry", 0.51),
    ("Lighting & Decor", 0.61),
    ("Small-Batch Pantry Goods", 0.49),
    ("Storage & Organization", 0.55),
]

# Distinct per-file timestamps (strictly <= 2026-12-30 for target/, > 2026-12-31 for golden/)
TARGET_STAMPS = {
    "hearthline_fy2027_relaunch_charter.pdf": ("2026-12-18T10:14:22Z", "2026-12-21T16:41:09Z"),
    "fy2027_relaunch_parameters.xlsx": ("2026-12-19T09:27:44Z", "2026-12-22T14:18:33Z"),
    "checkout_plan_menu_experiments_2025_2026.csv": ("2026-12-29T07:12:05Z", "2026-12-29T07:12:05Z"),
    "nonmember_checkout_baskets_2026.csv": ("2026-12-30T06:43:19Z", "2026-12-30T06:43:19Z"),
    "fulfillment_cost_schedule.db": ("2026-12-23T11:51:04Z", "2026-12-23T11:51:04Z"),
    "regional_marketplace_matches_2026.csv": ("2026-12-30T08:19:47Z", "2026-12-30T08:19:47Z"),
    "metro_active_participants_2026.ndjson": ("2026-12-30T08:52:11Z", "2026-12-30T08:52:11Z"),
    "metro_directory_2026.tsv": ("2026-12-17T15:08:36Z", "2026-12-17T15:08:36Z"),
    "checkout_experiment_waves_2025_2026.json": ("2026-12-28T17:24:53Z", "2026-12-28T17:24:53Z"),
    "warehouse_packaging_costs_2026.csv": ("2026-12-26T13:37:28Z", "2026-12-26T13:37:28Z"),
    "customer_care_ticket_summary_2026.tsv": ("2026-12-27T10:05:42Z", "2026-12-27T10:05:42Z"),
    "email_newsletter_campaigns_2026.json": ("2026-12-24T16:11:17Z", "2026-12-24T16:11:17Z"),
    "mobile_app_crash_metrics_2026.csv": ("2026-12-29T18:39:02Z", "2026-12-29T18:39:02Z"),
}

GOLDEN_STAMPS = {
    "hearthline_fy2027_relaunch_model.xlsx": ("2027-01-04T11:14:22Z", "2027-01-05T15:42:18Z"),
    "hearthline_fy2027_metro_equilibrium.csv": ("2027-01-05T16:09:44Z", "2027-01-05T16:09:44Z"),
}


def _iso_to_epoch(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc).timestamp()


def _parse_cad(val):
    s = str(val).strip()
    if s.upper().startswith("CAD"):
        s = s[3:].strip()
    if s.startswith("$"):
        s = s[1:].strip()
    return float(s.replace(",", ""))


def _nonuniform_ids(rng, prefix, n):
    """Realistic non-constant-step operational IDs (zero monotonic step-size tell)."""
    steps = rng.integers(3, 19, size=n)
    vals = np.cumsum(steps) + int(rng.integers(10400, 14900))
    return [f"{prefix}-{int(v):07d}" for v in vals]


# ===========================================================================
# 1. GENERATE ALL 13 INPUT FILES UNDER out_dir
# ===========================================================================
def write_charter_pdf(out_dir, s3):
    """Sole governing PDF built strictly via LibreOffice Writer (officepdf.py). Pure WHAT, zero method hints."""
    pdf_path = out_dir / "hearthline_fy2027_relaunch_charter.pdf"
    st_h1 = ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=13.5, spaceBefore=0, spaceAfter=6, textColor=colors.HexColor("#1B365D"))
    st_h2 = ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=10.5, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#1B365D"))
    st_meta = ParagraphStyle("Meta", fontName="Helvetica", fontSize=8.5, spaceBefore=0, spaceAfter=8, textColor=colors.HexColor("#4A5568"))
    st_body = ParagraphStyle("Body", fontName="Helvetica", fontSize=9.2, spaceBefore=0, spaceAfter=5, alignment=TA_LEFT)
    st_tbl_h = ParagraphStyle("TblH", fontName="Helvetica-Bold", fontSize=8.4, spaceBefore=0, spaceAfter=0, textColor=colors.HexColor("#1B365D"))
    st_tbl = ParagraphStyle("Tbl", fontName="Helvetica", fontSize=8.4, spaceBefore=0, spaceAfter=0)

    story = []
    story.append(Paragraph("HEARTHLINE MARKET INC. BOARD CAPITAL AUTHORIZATION CHARTER", st_h1))
    story.append(Paragraph(
        "Document Reference: HL-FIN-2027-02 | Effective As-Of Date: 31 December 2026 | "
        "Target Operating Period: FY2027 (1 January 2027 to 31 December 2027) | Currency: Canadian Dollars (CAD) | "
        "Owner: Marcus Dorsey, VP of Finance and Commercial Strategy",
        st_meta,
    ))

    story.append(Paragraph("1. Scope and Board Authorization Decision Rule", st_h2))
    story.append(Paragraph(
        "This charter governs the Board of Directors capital authorization vote for the FY2027 Hearthline Plus "
        "integrated membership and curated artisan relaunch across Hearthline Market's twelve designated Canadian "
        "launch metros (120,000 unique registered annual active buyers). The relaunch combines three coordinated "
        "commercial initiatives: (i) replacing legacy pre-selected Basic checkout auto-enrollment with an active "
        "four-tier membership selector, (ii) introducing an everyday 15.0% Plus-Member merchandise discount across "
        "all member orders, and (iii) expanding Verified Artisan merchant capacity to 2.75 times FY2026 levels "
        "(+175.0%) across the twelve Canadian launch metros.",
        st_body,
    ))
    story.append(Paragraph(
        "Commercial Finance evaluates the integrated relaunch against three binding Board authorization gates "
        "computed on unrounded intermediate estimates with no multi-year discounting or compounding:",
        st_body,
    ))

    t_gates = Table(
        [
            [Paragraph("<b>Charter Gate</b>", st_tbl_h), Paragraph("<b>Accounting Definition</b>", st_tbl_h), Paragraph("<b>Authorization Band / Rule</b>", st_tbl_h)],
            [Paragraph("Gate 1: Membership Net Contribution", st_tbl),
             Paragraph("Annual active-choice subscription fee revenue across the 120,000 target launch buyers, plus net member-discount margin impact across projected FY2027 member matched orders, less CAD 2.00 million annual membership platform fixed cost.", st_tbl),
             Paragraph("PASS if at least CAD 2.80 million (>= CAD 2.80M); FAIL if strictly below CAD 2.80M.", st_tbl)],
            [Paragraph("Gate 2: Member-Discount Basket Offset Ratio", st_tbl),
             Paragraph("Percentage of the gross 15.0% member merchandise discount outlay self-funded by incremental basket volume margin under the constant-elasticity discount identity in Section 3.", st_tbl),
             Paragraph("PASS if at least 14.0% and strictly below 40.0% ([14.0%, 40.0%)); FAIL outside that range.", st_tbl)],
            [Paragraph("Gate 3: Integrated Program Net Contribution", st_tbl),
             Paragraph("Annual active-choice subscription fee revenue, plus gross merchandise margin on incremental FY2027 matched orders across the twelve launch metros, plus net member-discount margin impact on projected FY2027 member matched orders, less CAD 3.80 million total annual relaunch fixed cost.", st_tbl),
             Paragraph("Full Launch band if >= CAD 8.20M; Pilot corridor if >= CAD 4.50M and < CAD 8.20M; Cancel band if < CAD 4.50M.", st_tbl)],
        ],
        colWidths=[115, 215, 160],
    )
    story.append(KeepTogether([t_gates, Spacer(1, 6)]))
    story.append(Paragraph(
        "<b>Binding Verdict Rule:</b> Issue <b>GO (Full National Launch)</b> if and only if Gate 1 passes, Gate 2 "
        "passes, and Gate 3 reaches at least CAD 8.20 million. Issue <b>HOLD (Staged Regional Pilot)</b> if Gate 1 "
        "passes, Gate 2 passes, and Gate 3 falls at least at CAD 4.50 million and strictly below CAD 8.20 million. "
        "Issue <b>STOP (Cancel Relaunch)</b> if Gate 1 fails, Gate 2 fails, or Gate 3 falls strictly below CAD 4.50 million.",
        st_body,
    ))

    story.append(Paragraph("2. FY2027 Active-Choice Membership Onboarding Gate", st_h2))
    story.append(Paragraph(
        "During FY2025 and FY2026 checkout operations, returning shoppers were pre-selected onto the Basic tier "
        "unless they navigated into the four-tier plan comparison selector. Under the FY2027 Hearthline Plus "
        "Active-Choice Onboarding Gate, no tier is pre-selected at checkout and 100% of returning active accounts "
        "make an active selection among all four tiers at the FY2027 monthly-equivalent menu schedule: "
        "Basic at CAD 8.00 per month-equivalent (per-period convenience fee, non-subscription), Plus Monthly at "
        "CAD 12.00 per month, Plus Annual at CAD 14.00 per month-equivalent (billed CAD 168.00 annually), and "
        "Household Pro at CAD 20.00 per month-equivalent (billed CAD 240.00 annually).",
        st_body,
    ))
    story.append(Paragraph(
        "Annual subscription fee revenue per active buyer counts the three paid membership tiers (Plus Monthly, "
        "Plus Annual, and Household Pro) multiplied by twelve months, excluding Basic per-period checkout fees. "
        "Total FY2027 subscription fee revenue scales per-buyer annual fee revenue across the 120,000 registered "
        "annual active buyers in the twelve target Canadian launch metros. Historical checkout waves randomized "
        "the four tier prices independently across returning customer sessions.",
        st_body,
    ))

    story.append(Paragraph("3. Everyday Member Merchandise Discount and Basket Economics", st_h2))
    story.append(Paragraph(
        "During FY2026, non-member checkouts incurred a flat CAD 12.00 shipping charge on every order whose "
        "tax-exclusive pre-shipping merchandise subtotal fell strictly below CAD 100.00, and CAD 0.00 shipping on "
        "subtotals of CAD 100.00 or higher. Provincial sales taxes (GST, HST, PST, or QST) are assessed separately "
        "and do not count toward the CAD 100.00 shipping threshold or merchandise margin.",
        st_body,
    ))
    story.append(Paragraph(
        "For FY2027 financial planning, Finance fixes the baseline pre-discount organic order value at CAD 104.00 per "
        "matched order and the pre-discount merchandise gross margin rate at 56.0%. Active Plus Members receive a "
        "transparent 15.0% everyday merchandise discount off catalog prices (retaining a 41.0% gross margin per "
        "catalog dollar). Catalog basket volume per member order responds under constant-elasticity demand "
        "(1 - 0.15)^(-eps), where eps denotes Hearthline shoppers' underlying basket price elasticity. Net margin "
        "change per member order therefore equals CAD 104.00 * [(1 - 0.15)^(-eps) * (0.56 - 0.15) - 0.56], and "
        "the Gate 2 basket-expansion offset ratio equals 100% * [((1 - 0.15)^(-eps) - 1) * (0.56 - 0.15) / 0.15]. "
        "Applied to projected FY2027 total matched orders across the twelve target metros multiplied by the "
        "active-choice paid membership share, this yields total FY2027 member-discount margin impact.",
        st_body,
    ))

    story.append(Paragraph("4. Verified Artisan Supply Expansion and Matched Order Volume", st_h2))
    story.append(Paragraph(
        "Hearthline's North American marketplace operates monthly bilateral clearing cycles matching registered "
        "buyers across three segments (Design Enthusiast, Everyday Home, Value Shopper) against active merchant "
        "fulfillment capacity across three merchant tiers (Verified Artisan, Curated Boutique, Standard Catalog). "
        "Not every active buyer or merchant capacity slot clears in a given monthly cycle; unmatched buyers and "
        "unmatched merchant slots represent the residual difference between active participant rosters and "
        "realized monthly matches.",
        st_body,
    ))
    story.append(Paragraph(
        "Under the FY2027 relaunch, Merchant Operations will expand Verified Artisan merchant capacity to 2.75 "
        "times FY2026 baseline capacity (+175.0%) in each of the twelve designated Canadian launch metros while "
        "holding Curated Boutique capacity, Standard Catalog capacity, and registered buyer pools at FY2026 "
        "baseline levels. Incremental FY2027 matched orders across the twelve target metros (net of any "
        "displacement across Curated Boutique or Standard Catalog merchants) earn baseline merchandise gross "
        "margin of CAD 104.00 * 56.0% = CAD 58.24 per incremental matched order in Gate 3. Base corporate overhead "
        "outside these defined relaunch revenue, merchandise margin, and fixed-cost lines is excluded from the "
        "authorization gates.",
        st_body,
    ))

    story.append(Paragraph("5. Required Reporting Standards", st_h2))
    story.append(Paragraph(
        "Commercial Finance requires an executive workbook opening on the Board authorization verdict and gate "
        "summary alongside supporting analyses for active-choice membership enrollment, checkout basket elasticity "
        "and discount offset, and twelve-metro matched order projections. Marketplace Operations requires a "
        "twelve-row CSV export comparing baseline FY2026 matched orders, projected FY2027 matched orders, net "
        "incremental matched orders, Verified Artisan incremental orders, and Standard Catalog net displacement "
        "for each target Canadian launch metro. All reported estimates must reflect Hearthline's historical "
        "records through 31 December 2026 and satisfy internal empirical consistency with observed pricing, "
        "checkout, and clearing records.",
        st_body,
    ))

    c_ts, m_ts = TARGET_STAMPS["hearthline_fy2027_relaunch_charter.pdf"]
    c_dt = dt.datetime.strptime(c_ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    m_dt = dt.datetime.strptime(m_ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    officepdf.build(
        path=str(pdf_path),
        story=story,
        title="Hearthline Market Inc. FY2027 Hearthline Plus Board Capital Authorization Charter",
        author="Marcus Dorsey",
        subject="HL-FIN-2027-02 FY2027 Relaunch Authorization Standards",
        footer="Hearthline Market Inc. | HL-FIN-2027-02 | Confidential Finance Charter",
        created=c_dt,
        modified=m_dt,
        producer="LibreOffice 24.2",
        page_of=True,
    )


def write_parameters_xlsx(out_dir, s3):
    """Lookup workbook: FY27 plan menu, 12 target Canadian metros with buyer counts, Charter hurdles."""
    xlsx_path = out_dir / "fy2027_relaunch_parameters.xlsx"
    wb = openpyxl.Workbook()

    hdr_fill = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    bold_font = Font(name="Calibri", size=10, bold=True)
    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # Sheet 1: Plan_Pricing_FY27
    ws1 = wb.active
    ws1.title = "Plan_Pricing_FY27"
    ws1.append(["plan_code", "plan_name", "billing_cadence", "fy2027_monthly_equiv_cad", "annual_subscription_fee_cad", "included_in_paid_sub_revenue"])
    rows_p = [
        ("Basic", "Basic Pay-Per-Period", "Per-Period Fee", 8.00, 0.00, "No"),
        ("Plus_Monthly", "Hearthline Plus Monthly", "Monthly Subscription", 12.00, 144.00, "Yes"),
        ("Plus_Annual", "Hearthline Plus Annual", "Annual Subscription", 14.00, 168.00, "Yes"),
        ("Household_Pro", "Hearthline Household Pro", "Annual Subscription", 20.00, 240.00, "Yes"),
    ]
    for r in rows_p:
        ws1.append(list(r))
    for c in range(1, 7):
        cell = ws1.cell(1, c)
        cell.fill, cell.font, cell.border = hdr_fill, hdr_font, border
        cell.alignment = Alignment(horizontal="center")
    for r_idx in range(2, 6):
        for c in range(1, 7):
            cell = ws1.cell(r_idx, c)
            cell.font, cell.border = body_font, border
            if c in (4, 5):
                cell.number_format = "#,##0.00"
    ws1.freeze_panes = "A2"

    # Sheet 2: Target_Launch_Metros (12 designated Canadian launch metros summing to 120,000 unique annual buyers)
    ws2 = wb.create_sheet("Target_Launch_Metros")
    ws2.append(["metro_name", "province", "metro_slug", "registered_annual_buyers", "verified_artisan_expansion_mult"])
    # Allocate 120,000 unique registered annual buyers proportionally to M_metro_base[:12] summing to exactly 120,000
    m_base_12 = s3["M_metro_base"][:12].sum(axis=1)
    ann_buyers = np.round(m_base_12 / core.MONTHLY_BUYER_PARTICIPATION).astype(int)
    ann_buyers[9] += int(core.N_BUYERS_TARGET) - int(ann_buyers.sum())
    assert int(ann_buyers.sum()) == int(core.N_BUYERS_TARGET)
    for k in sorted(range(12), key=lambda idx: -ann_buyers[idx]):
        name, country, prov, slug, _ = METROS_48[k]
        ws2.append([name, prov, slug, int(ann_buyers[k]), core.ARTISAN_EXP_MULT])
    for c in range(1, 6):
        cell = ws2.cell(1, c)
        cell.fill, cell.font, cell.border = hdr_fill, hdr_font, border
        cell.alignment = Alignment(horizontal="center")
    for r_idx in range(2, 14):
        for c in range(1, 6):
            cell = ws2.cell(r_idx, c)
            cell.font, cell.border = body_font, border
            if c == 4:
                cell.number_format = "#,##0"
            elif c == 5:
                cell.number_format = "0.00"
    ws2.freeze_panes = "A2"

    # Sheet 3: Charter_Hurdles
    ws3 = wb.create_sheet("Charter_Hurdles")
    ws3.append(["parameter_key", "parameter_description", "value", "unit"])
    hurdles = [
        ("as_of_date", "Charter evaluation as-of date", "2026-12-31", "ISO Date"),
        ("baseline_order_value_cad", "FY2027 planning average pre-discount organic order value", core.Z0_PLAN, "CAD"),
        ("pre_discount_gross_margin_rate", "FY2027 baseline merchandise gross margin rate", core.M0_GROSS, "Proportion"),
        ("member_merchandise_discount_rate", "FY2027 Plus-Member everyday merchandise discount", core.DISC_MEMBER, "Proportion"),
        ("membership_fixed_cost_cad_m", "Annual membership platform fixed cost (Gate 1)", core.C_MEM_FIX_M, "CAD Millions"),
        ("total_program_fixed_cost_cad_m", "Total annual integrated relaunch fixed cost (Gate 3)", core.C_PROG_FIX_M, "CAD Millions"),
        ("gate1_pass_floor_cad_m", "Gate 1 minimum Membership Net Contribution for PASS", core.GATE1_LINES[0], "CAD Millions"),
        ("gate2_pass_floor_pct", "Gate 2 minimum Member-Discount Offset Ratio for PASS", core.GATE2_LINES[0], "Percent"),
        ("gate2_upper_cap_pct", "Gate 2 upper corridor ceiling for Member-Discount Offset Ratio", core.GATE2_LINES[1], "Percent"),
        ("gate3_pilot_floor_cad_m", "Gate 3 minimum Integrated Net Contribution for HOLD (Pilot)", core.GATE3_LINES[0], "CAD Millions"),
        ("gate3_go_floor_cad_m", "Gate 3 minimum Integrated Net Contribution for GO (Full Launch)", core.GATE3_LINES[1], "CAD Millions"),
        ("target_metro_registered_buyers", "Total registered annual active buyers across 12 target launch metros", int(core.N_BUYERS_TARGET), "Buyers"),
    ]
    for r in hurdles:
        ws3.append(list(r))
    for c in range(1, 5):
        cell = ws3.cell(1, c)
        cell.fill, cell.font, cell.border = hdr_fill, hdr_font, border
    for r_idx in range(2, len(hurdles) + 2):
        for c in range(1, 5):
            cell = ws3.cell(r_idx, c)
            cell.font, cell.border = body_font, border

    for ws in (ws1, ws2, ws3):
        for col in ws.columns:
            col_l = get_column_letter(col[0].column)
            width = max(len(str(cell.value or "")) for cell in col) + 4
            ws.column_dimensions[col_l].width = min(max(width, 12), 54)

    wb.save(xlsx_path)
    c_ts, m_ts = TARGET_STAMPS["fy2027_relaunch_parameters.xlsx"]
    postprocess.normalize_ooxml(
        str(xlsx_path),
        creator="Krista Richardson",
        last_by="Marcus Dorsey",
        created=c_ts,
        modified=m_ts,
        title="Hearthline Market FY2027 Relaunch Charter Parameters",
        excel=True,
        company=COMPANY,
    )
    return ann_buyers


def write_step1_files(out_dir, s1):
    """64,000 randomized pricing checkout sessions CSV (Large Messy CSV #1) + wave schedule JSON."""
    rng = np.random.default_rng(core.SEED + 501)
    n = s1["n"]
    sess_ids = _nonuniform_ids(rng, "CHK", n)
    # 8 quarterly experiment waves across 2025-01-04 to 2026-12-28
    wave_starts = [
        dt.date(2025, 1, 4), dt.date(2025, 4, 3), dt.date(2025, 7, 2), dt.date(2025, 10, 4),
        dt.date(2026, 1, 5), dt.date(2026, 4, 2), dt.date(2026, 7, 3), dt.date(2026, 10, 2),
    ]
    wave_ends = [
        dt.date(2025, 3, 30), dt.date(2025, 6, 29), dt.date(2025, 9, 29), dt.date(2025, 12, 29),
        dt.date(2026, 3, 30), dt.date(2026, 6, 29), dt.date(2026, 9, 29), dt.date(2026, 12, 28),
    ]
    wave_codes = [f"W{yr}Q{q}" for yr in (25, 26) for q in (1, 2, 3, 4)]

    # Assign each half (0 = 2025 waves 0..3, 1 = 2026 waves 4..7) cleanly
    wave_idx = np.where(s1["half"] == 0, rng.integers(0, 4, n), rng.integers(4, 8, n))
    channels = rng.choice(["web_desktop", "mobile_ios", "mobile_android"], size=n, p=[0.48, 0.30, 0.22])
    metro_tiers = rng.choice(["Tier_1_Core", "Tier_2_Regional", "Tier_3_Emerging"], size=n, p=[0.46, 0.36, 0.18])
    prior_orders = np.clip(np.round(4.2 + 1.8 * s1["x_cov"] + rng.normal(0, 0.9, n)), 1, 24).astype(int)
    tenure_mo = np.clip(np.round(18.0 + 5.5 * s1["x_cov"] + rng.normal(0, 4.0, n)), 3, 72).astype(int)

    # Generate realistic 24-hour North American UTC timestamps (peaking 15:00Z-03:00Z ET afternoon/evening)
    utc_hours = np.arange(24)
    utc_w = np.array([
        0.068, 0.064, 0.056, 0.044, 0.028, 0.016, 0.010, 0.008,
        0.009, 0.011, 0.015, 0.022, 0.032, 0.044, 0.055, 0.064,
        0.068, 0.068, 0.066, 0.064, 0.062, 0.062, 0.064, 0.068,
    ])
    utc_w = utc_w / utc_w.sum()
    hh_arr = rng.choice(utc_hours, size=n, p=utc_w)
    mm_arr = rng.integers(0, 60, size=n)
    ss_arr = rng.integers(0, 60, size=n)

    order_dates = []
    for i in range(n):
        w = int(wave_idx[i])
        span = (wave_ends[w] - wave_starts[w]).days
        d = wave_starts[w] + dt.timedelta(days=int(rng.integers(0, span + 1)))
        order_dates.append(f"{d.isoformat()}T{int(hh_arr[i]):02d}:{int(mm_arr[i]):02d}:{int(ss_arr[i]):02d}Z")

    # Sort chronologically by timestamp and assign monotonically increasing non-uniform session IDs
    perm = np.argsort(order_dates)

    def fmt_price(val, ch):
        if ch == "mobile_ios":
            return f"CAD {val:.2f}"
        if ch == "mobile_android":
            return f"${val:.2f}"
        return f"{val:.2f}"

    csv_path = out_dir / "checkout_plan_menu_experiments_2025_2026.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "session_id", "checkout_ts_utc", "experiment_wave", "checkout_channel",
            "metro_tier", "prior_12m_orders", "tenure_months", "engagement_index_z",
            "basic_fee_cad", "plus_monthly_price_cad", "plus_annual_mo_equiv_cad",
            "household_pro_mo_equiv_cad", "selected_plan",
        ])
        for out_pos, idx in enumerate(perm):
            ch = str(channels[idx])
            w.writerow([
                sess_ids[out_pos],
                order_dates[idx],
                wave_codes[int(wave_idx[idx])],
                ch,
                str(metro_tiers[idx]),
                int(prior_orders[idx]),
                int(tenure_mo[idx]),
                f"{s1['x_cov'][idx]:.3f}",
                fmt_price(s1["p_d"][idx], ch),
                fmt_price(s1["p_1"][idx], ch),
                fmt_price(s1["p_2"][idx], ch),
                fmt_price(s1["p_3"][idx], ch),
                PLAN_LABELS[int(s1["y"][idx])],
            ])

    # Companion JSON: checkout_experiment_waves_2025_2026.json
    waves_json = []
    for k in range(8):
        cnt = int(np.sum(wave_idx == k))
        waves_json.append({
            "wave_code": wave_codes[k],
            "start_date": wave_starts[k].isoformat(),
            "end_date": wave_ends[k].isoformat(),
            "assignment_protocol": "independent_uniform_price_randomization",
            "default_preselected_tier": "Basic",
            "sessions_recorded": cnt,
            "owner": "Travis Wagner",
        })
    (out_dir / "checkout_experiment_waves_2025_2026.json").write_text(
        json.dumps({"as_of": AS_OF, "platform": "Hearthline Checkout Service", "waves": waves_json}, indent=2) + "\n",
        encoding="utf-8",
    )


def write_step2_files(out_dir, s2):
    """120,000 non-member orders CSV (Large Messy CSV #2) + fulfillment_cost_schedule.db SQLite."""
    rng = np.random.default_rng(core.SEED + 502)
    n = s2["n"]
    ord_ids = _nonuniform_ids(rng, "ORD", n)
    provs = rng.choice(PROVINCE_LIST, size=n, p=PROVINCE_WEIGHTS)
    cat_idx = rng.integers(0, len(CATEGORIES), size=n)
    # Realistic Canadian home-goods seasonal order cadence (spring refresh + Q4 gifting lift)
    base_d = dt.date(2026, 1, 2)
    day_grid = np.arange(362)
    month_w = {1: 0.78, 2: 0.76, 3: 0.90, 4: 0.98, 5: 1.06, 6: 0.96, 7: 0.88, 8: 0.92, 9: 1.04, 10: 1.12, 11: 1.38, 12: 1.22}
    dw = np.array([month_w[(base_d + dt.timedelta(days=int(d))).month] for d in day_grid], dtype=float)
    dw /= dw.sum()
    days_off = rng.choice(day_grid, size=n, p=dw)
    dates = [(base_d + dt.timedelta(days=int(d))).isoformat() for d in days_off]
    perm = np.argsort(dates)

    z = s2["z_obs"]
    ship = s2["shipping_fee"]
    items = np.clip(np.round(z / rng.uniform(21.0, 34.0, n)), 1, 14).astype(int)

    csv_path = out_dir / "nonmember_checkout_baskets_2026.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "order_id", "order_date", "province_code", "product_category",
            "item_count", "merchandise_subtotal_cad", "sales_tax_cad",
            "shipping_fee_cad", "order_grand_total_cad",
        ])
        for out_pos, idx in enumerate(perm):
            pr = str(provs[idx])
            sub = float(z[idx])
            sh = float(ship[idx])
            tax = round(sub * PROVINCE_TAX[pr], 2)
            tot = round(sub + tax + sh, 2)
            w.writerow([
                ord_ids[out_pos],
                dates[idx],
                pr,
                CATEGORIES[int(cat_idx[idx])][0],
                int(items[idx]),
                f"{sub:.2f}",
                f"{tax:.2f}",
                f"{sh:.2f}",
                f"{tot:.2f}",
            ])

    # SQLite database: fulfillment_cost_schedule.db (deterministic clean build)
    db_path = out_dir / "fulfillment_cost_schedule.db"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE shipping_tariff_history (
            tariff_id TEXT PRIMARY KEY,
            effective_from TEXT NOT NULL,
            effective_to TEXT NOT NULL,
            customer_segment TEXT NOT NULL,
            subtotal_basis TEXT NOT NULL,
            free_shipping_threshold_cad REAL NOT NULL,
            below_threshold_flat_fee_cad REAL NOT NULL,
            above_threshold_fee_cad REAL NOT NULL
        )
    """)
    cur.executemany(
        "INSERT INTO shipping_tariff_history VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [
            ("SHP-2024-NM", "2024-01-01", "2024-12-31", "Non_Member", "tax_exclusive_merchandise_subtotal", 90.00, 10.50, 0.00),
            ("SHP-2025-NM", "2025-01-01", "2025-12-31", "Non_Member", "tax_exclusive_merchandise_subtotal", 95.00, 11.50, 0.00),
            ("SHP-2026-NM", "2026-01-01", "2026-12-31", "Non_Member", "tax_exclusive_merchandise_subtotal", 100.00, 12.00, 0.00),
        ],
    )
    cur.execute("""
        CREATE TABLE category_margin_benchmarks (
            category_code TEXT PRIMARY KEY,
            category_name TEXT NOT NULL,
            fy2026_gross_margin_rate REAL NOT NULL,
            avg_parcel_weight_kg REAL NOT NULL,
            carrier_base_cost_cad REAL NOT NULL
        )
    """)
    weights_kg = [2.4, 1.3, 3.1, 2.8, 1.9, 2.6]
    carrier_c = [9.40, 7.80, 10.60, 10.10, 8.90, 9.75]
    for i, (cname, gm) in enumerate(CATEGORIES):
        cur.execute(
            "INSERT INTO category_margin_benchmarks VALUES (?, ?, ?, ?, ?)",
            (f"CAT-{i+1:02d}", cname, gm, weights_kg[i], carrier_c[i]),
        )
    conn.commit()
    conn.close()


def write_step3_files(out_dir, s3, ann_buyers):
    """48-metro x 12-month clearing matches CSV + active participants NDJSON + metro directory TSV."""
    # Deterministic non-contiguous operational ordering across all 48 metros (never launch-first or alphabetical)
    ord_48 = list(np.random.default_rng(core.SEED + 888).permutation(len(METROS_48)))

    # 1. regional_marketplace_matches_2026.csv (48 * 12 * 9 = 5,184 rows)
    csv_path = out_dir / "regional_marketplace_matches_2026.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["clearing_month", "metro_name", "country", "buyer_segment", "merchant_tier", "matched_orders"])
        for mo in range(12):
            ym = f"2026-{mo+1:02d}"
            for m_idx in ord_48:
                mname, country, prov, slug, is_launch = METROS_48[m_idx]
                for i, bname in enumerate(BUYER_TIERS):
                    for j, m_tier in enumerate(MERCHANT_TIERS):
                        w.writerow([ym, mname, country, bname, m_tier, int(round(s3["mu_mo"][m_idx, mo, i, j]))])

    # 2. metro_active_participants_2026.ndjson (48 * 12 = 576 JSON lines using hyphenated slugs)
    ndjson_path = out_dir / "metro_active_participants_2026.ndjson"
    with open(ndjson_path, "w", encoding="utf-8") as f:
        for mo in range(12):
            ym = f"2026-{mo+1:02d}"
            for m_idx in ord_48:
                mname, country, prov, slug, is_launch = METROS_48[m_idx]
                rec = {
                    "clearing_month": ym,
                    "metro_slug": slug,
                    "active_buyers": {BUYER_TIERS[i]: int(round(s3["M_mo"][m_idx, mo, i])) for i in range(3)},
                    "active_merchant_slots": {MERCHANT_TIERS[j]: int(round(s3["F_mo"][m_idx, mo, j])) for j in range(3)},
                }
                f.write(json.dumps(rec) + "\n")

    # 3. metro_directory_2026.tsv (48 rows linking canonical names, province/state, slugs, launch flag)
    tsv_path = out_dir / "metro_directory_2026.tsv"
    with open(tsv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["metro_name", "country_code", "region_code", "metro_slug", "fy2027_launch_metro", "registered_annual_buyers_2026"])
        for m_idx in ord_48:
            mname, country, prov, slug, is_launch = METROS_48[m_idx]
            if is_launch:
                reg_b = int(ann_buyers[m_idx])
            else:
                reg_b = int(round(s3["M_metro_base"][m_idx].sum() / core.MONTHLY_BUYER_PARTICIPATION))
            w.writerow([mname, country, prov, slug, "YES" if is_launch else "NO", reg_b])


def write_distractors(out_dir):
    """Four realistic unlabelled commerce operational distractors (never used by golden or Charter formulas)."""
    rng = np.random.default_rng(core.SEED + 777)

    # Distractor 1: warehouse_packaging_costs_2026.csv (realistic SKU-tiered unit costs with modest pulp drift)
    dcs = ["DC-Mississauga", "DC-Delta", "DC-Laval", "DC-Balzac"]
    dc_mult = {"DC-Mississauga": 1.00, "DC-Delta": 1.04, "DC-Laval": 0.98, "DC-Balzac": 1.02}
    skus = [
        ("MAILER-PAD-08", 0.44),
        ("BOX-SM-10", 0.64),
        ("BOX-MD-16", 1.12),
        ("BOX-LG-22", 1.68),
        ("TAPE-KRAFT-50", 1.92),
    ]
    with open(out_dir / "warehouse_packaging_costs_2026.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["fiscal_month", "fulfillment_center", "packaging_sku", "units_consumed", "unit_cost_cad", "total_spend_cad"])
        for mo in range(1, 13):
            pulp_drift = 1.0 + 0.003 * (mo - 1)
            for dc in dcs:
                for sku, base_c in skus:
                    units = int(rng.integers(3200, 14800))
                    uc = round(float(base_c * dc_mult[dc] * pulp_drift * rng.uniform(0.96, 1.04)), 3)
                    w.writerow([f"2026-{mo:02d}", dc, sku, units, f"{uc:.3f}", f"{units * uc:.2f}"])

    # Distractor 2: customer_care_ticket_summary_2026.tsv
    queues = ["Shipping_Inquiry", "Returns_Exchange", "Payment_Billing", "Artisan_Listing_Support"]
    with open(out_dir / "customer_care_ticket_summary_2026.tsv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["week_start", "support_queue", "tickets_opened", "median_first_reply_min", "csat_score_5pt"])
        d0 = dt.date(2026, 1, 5)
        for wk in range(51):
            ws = (d0 + dt.timedelta(days=7 * wk)).isoformat()
            for q in queues:
                tix = int(rng.integers(140, 920))
                rep_m = round(float(rng.uniform(14.0, 58.0)), 1)
                csat = round(float(rng.uniform(4.15, 4.78)), 2)
                w.writerow([ws, q, tix, f"{rep_m:.1f}", f"{csat:.2f}"])

    # Distractor 3: email_newsletter_campaigns_2026.json (authentic seasonal calendar dates)
    camp_plan = [
        ("2026-01-19", "Winter Tableware Edit"),
        ("2026-03-24", "Spring Linen Refresh"),
        ("2026-05-08", "Local Potters Spotlight"),
        ("2026-06-22", "Summer Patio Pantry"),
        ("2026-08-11", "Weekend Flash Curation"),
        ("2026-09-28", "Autumn Harvest Kitchen"),
        ("2026-10-29", "New Maker Showcase"),
        ("2026-11-27", "Holiday Artisan Gift Guide"),
    ]
    camps = []
    for k, (sdate, th) in enumerate(camp_plan):
        sent = int(rng.integers(82000, 165000))
        opens = int(round(sent * float(rng.uniform(0.24, 0.37))))
        clicks = int(round(opens * float(rng.uniform(0.08, 0.16))))
        camps.append({
            "campaign_id": f"EMC-2026-{k+1:02d}",
            "send_date": sdate,
            "theme": th,
            "emails_delivered": sent,
            "unique_opens": opens,
            "unique_clicks": clicks,
        })
    (out_dir / "email_newsletter_campaigns_2026.json").write_text(
        json.dumps({"calendar_year": 2026, "channel": "Lifecycle Email", "campaigns": camps}, indent=2) + "\n",
        encoding="utf-8",
    )

    # Distractor 4: mobile_app_crash_metrics_2026.csv (distinct realistic iOS and Android release cadence)
    ios_vers = ["4.12.0", "4.12.2", "4.13.0", "4.13.1", "4.14.0", "4.15.0", "4.15.1", "4.16.0", "4.17.0", "4.18.0", "4.18.3", "4.19.1"]
    and_vers = ["3.8.1", "3.8.4", "3.9.0", "3.9.2", "3.10.0", "3.10.1", "3.11.0", "3.11.2", "3.12.0", "3.12.1", "3.13.0", "3.13.2"]
    with open(out_dir / "mobile_app_crash_metrics_2026.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["report_month", "platform_os", "app_version", "active_sessions", "crash_free_rate_pct", "p95_launch_ms"])
        for mo in range(1, 13):
            for os_name, vlist in (("iOS", ios_vers), ("Android", and_vers)):
                sess = int(rng.integers(180000, 340000))
                cfr = round(float(rng.uniform(99.35, 99.91)), 3)
                ms = int(rng.integers(610, 1180))
                w.writerow([f"2026-{mo:02d}", os_name, vlist[mo - 1], sess, f"{cfr:.3f}", ms])


# ===========================================================================
# 2. RECOMPUTE EVERYTHING FROM CUT FILES ON DISK (ZERO DRIFT)
# ===========================================================================
def analyze_from_disk(target_dir):
    """Read ONLY the cut input files in target_dir and recompute all golden, variant, and shortcut outputs."""
    # Read Step 1 CSV
    p_d, p_1, p_2, p_3, x_cov, y, half = [], [], [], [], [], [], []
    plan_to_idx = {nm: idx for idx, nm in enumerate(PLAN_LABELS)}
    with open(target_dir / "checkout_plan_menu_experiments_2025_2026.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            p_d.append(_parse_cad(row["basic_fee_cad"]))
            p_1.append(_parse_cad(row["plus_monthly_price_cad"]))
            p_2.append(_parse_cad(row["plus_annual_mo_equiv_cad"]))
            p_3.append(_parse_cad(row["household_pro_mo_equiv_cad"]))
            x_cov.append(float(row["engagement_index_z"]))
            y.append(plan_to_idx[row["selected_plan"]])
            half.append(0 if row["experiment_wave"].startswith("W25") else 1)
    s1_disk = {
        "n": len(y),
        "p_d": np.array(p_d),
        "p_1": np.array(p_1),
        "p_2": np.array(p_2),
        "p_3": np.array(p_3),
        "Pmat": np.column_stack([p_d, p_1, p_2, p_3]),
        "x_cov": np.array(x_cov),
        "half": np.array(half),
        "y": np.array(y, dtype=int),
    }
    f1 = core._fit_step1_all(s1_disk)

    # Read Step 2 CSV + SQLite verification
    z_obs, ship_fee = [], []
    with open(target_dir / "nonmember_checkout_baskets_2026.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            z_obs.append(float(row["merchandise_subtotal_cad"]))
            ship_fee.append(float(row["shipping_fee_cad"]))
    s2_disk = {"n": len(z_obs), "z_obs": np.array(z_obs), "shipping_fee": np.array(ship_fee)}
    f2 = core._fit_step2_all(s2_disk)

    # Read Step 3 CSV + NDJSON + TSV (independent of row order on disk)
    dir_rows = []
    with open(target_dir / "metro_directory_2026.tsv", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            dir_rows.append(row)
    # Place the 12 launch metros first in internal arrays so core._fit_step3_all monthly replay slices [:12] cleanly
    launch_rows = [r for r in dir_rows if r["fy2027_launch_metro"] == "YES"]
    other_rows = [r for r in dir_rows if r["fy2027_launch_metro"] != "YES"]
    ordered_rows = launch_rows + other_rows
    assert len(launch_rows) == 12
    n_metros = len(ordered_rows)
    slug_to_idx = {r["metro_slug"]: idx for idx, r in enumerate(ordered_rows)}
    name_to_idx = {r["metro_name"]: idx for idx, r in enumerate(ordered_rows)}

    b_idx = {nm: i for i, nm in enumerate(BUYER_TIERS)}
    m_idx = {nm: j for j, nm in enumerate(MERCHANT_TIERS)}
    M_mo = np.zeros((n_metros, 12, 3))
    F_mo = np.zeros((n_metros, 12, 3))
    mu_mo = np.zeros((n_metros, 12, 3, 3))

    with open(target_dir / "metro_active_participants_2026.ndjson", encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            mi = slug_to_idx[rec["metro_slug"]]
            mo = int(rec["clearing_month"].split("-")[1]) - 1
            for bnm, bi in b_idx.items():
                M_mo[mi, mo, bi] = float(rec["active_buyers"][bnm])
            for mnm, mj in m_idx.items():
                F_mo[mi, mo, mj] = float(rec["active_merchant_slots"][mnm])

    with open(target_dir / "regional_marketplace_matches_2026.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            mi = name_to_idx[row["metro_name"]]
            mo = int(row["clearing_month"].split("-")[1]) - 1
            bi = b_idx[row["buyer_segment"]]
            mj = m_idx[row["merchant_tier"]]
            mu_mo[mi, mo, bi, mj] = float(row["matched_orders"])

    m0_mo = M_mo - mu_mo.sum(axis=3)
    f0_mo = F_mo - mu_mo.sum(axis=2)
    M_ann, F_ann, mu_ann = M_mo.sum(axis=1), F_mo.sum(axis=1), mu_mo.sum(axis=1)
    m0_ann, f0_ann = m0_mo.sum(axis=1), f0_mo.sum(axis=1)

    M_tgt = M_ann[:12].copy()
    F_base = F_ann[:12].copy()
    F_exp = F_base.copy()
    F_exp[:, 0] = F_base[:, 0] * core.ARTISAN_EXP_MULT

    s3_disk = {
        "n_metros": n_metros,
        "n_months": 12,
        "M_mo": M_mo, "F_mo": F_mo, "mu_mo": mu_mo, "m0_mo": m0_mo, "f0_mo": f0_mo,
        "M_ann": M_ann, "F_ann": F_ann, "mu_ann": mu_ann, "m0_ann": m0_ann, "f0_ann": f0_ann,
        "M_tgt_ann": M_tgt, "F_base_ann": F_base, "F_exp_ann": F_exp,
        "Phi_true": np.array([[0.92, 0.18, -0.52], [0.38, 0.56, 0.12], [-0.44, 0.08, 0.66]]),
    }
    f3 = core._fit_step3_all(s3_disk)

    # Per-metro Choo-Siow detail for the 12 target Canadian launch metros
    Phi_hat = f3["Phi_hat"]
    metro_rows = []
    for k, r_meta in enumerate(launch_rows):
        mu0, _, _ = core.solve_choo_siow(M_tgt[k], F_base[k], Phi_hat)
        mu1, _, _ = core.solve_choo_siow(M_tgt[k], F_exp[k], Phi_hat)
        q0 = float(mu0.sum())
        q1 = float(mu1.sum())
        dq_tot = q1 - q0
        dq_art = float(mu1[:, 0].sum() - mu0[:, 0].sum())
        dq_cur = float(mu1[:, 1].sum() - mu0[:, 1].sum())
        dq_std = float(mu1[:, 2].sum() - mu0[:, 2].sum())
        metro_rows.append({
            "metro_name": r_meta["metro_name"],
            "province": r_meta["region_code"],
            "metro_slug": r_meta["metro_slug"],
            "registered_annual_buyers": int(r_meta["registered_annual_buyers_2026"]),
            "baseline_matched_orders": q0,
            "projected_fy2027_matched_orders": q1,
            "incremental_matched_orders": dq_tot,
            "verified_artisan_incremental_orders": dq_art,
            "curated_boutique_net_change": dq_cur,
            "standard_catalog_displacement": dq_std,
        })
    metro_rows.sort(key=lambda r: -r["baseline_matched_orders"])

    g1, g2, g3 = f1["golden"], f2["golden"], f3["golden"]
    golden_gates = core.combine_gates(g1, g2, g3)
    verdict = core.verdict_of(golden_gates)

    return {
        "s1_disk": s1_disk, "s2_disk": s2_disk, "s3_disk": s3_disk,
        "f1": f1, "f2": f2, "f3": f3,
        "golden_gates": golden_gates,
        "verdict": verdict,
        "metro_rows": metro_rows,
    }


# ===========================================================================
# 3. WRITE GOLDEN DELIVERABLES (CSV + EXCEL WORKBOOK WITH LIVE FORMULAS)
# ===========================================================================
def write_goldens(golden_dir, res, ann_buyers):
    golden_dir.mkdir(parents=True, exist_ok=True)
    f1, f2, f3 = res["f1"], res["f2"], res["f3"]
    g1, g2, g3 = f1["golden"], f2["golden"], f3["golden"]
    gates = res["golden_gates"]
    metro_rows = res["metro_rows"]

    # 1. CSV: hearthline_fy2027_metro_equilibrium.csv (12 target launch metros)
    csv_path = golden_dir / "hearthline_fy2027_metro_equilibrium.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "metro_name", "province", "metro_slug",
            "baseline_fy2026_matched_orders", "projected_fy2027_matched_orders",
            "incremental_matched_orders", "verified_artisan_incremental_orders",
            "curated_boutique_net_change", "standard_catalog_displacement",
        ])
        for r in metro_rows:
            w.writerow([
                r["metro_name"], r["province"], r["metro_slug"],
                f"{r['baseline_matched_orders']:.1f}",
                f"{r['projected_fy2027_matched_orders']:.1f}",
                f"{r['incremental_matched_orders']:.1f}",
                f"{r['verified_artisan_incremental_orders']:.1f}",
                f"{r['curated_boutique_net_change']:.1f}",
                f"{r['standard_catalog_displacement']:.1f}",
            ])

    # 2. XLSX: hearthline_fy2027_relaunch_model.xlsx (live Excel formulas, 5 authentic domain tabs)
    xlsx_path = golden_dir / "hearthline_fy2027_relaunch_model.xlsx"
    wb = openpyxl.Workbook()

    navy = PatternFill("solid", fgColor="1B365D")
    slate = PatternFill("solid", fgColor="EBF1F6")
    amber = PatternFill("solid", fgColor="FEF3C7")
    green = PatternFill("solid", fgColor="DCFCE7")
    f_title = Font(name="Calibri", size=14, bold=True, color="1B365D")
    f_sec = Font(name="Calibri", size=11, bold=True, color="1B365D")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_bold = Font(name="Calibri", size=10, bold=True)
    f_body = Font(name="Calibri", size=10)
    f_note = Font(name="Calibri", size=9, italic=True, color="4A5568")
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    # Create all 5 authentic business tabs
    ws_exec = wb.active
    ws_exec.title = "Board Authorization"
    ws_mem = wb.create_sheet("Membership Enrollment")
    ws_bask = wb.create_sheet("Basket Elasticity")
    ws_met = wb.create_sheet("Market Clearing")
    ws_inp = wb.create_sheet("Charter Inputs")

    # ---- Tab 5: Charter Inputs ----
    ws_inp["A1"] = "Hearthline Market Inc. - FY2027 Relaunch Charter Inputs (HL-FIN-2027-02)"
    ws_inp["A1"].font = f_title
    ws_inp["A3"], ws_inp["B3"], ws_inp["C3"] = "Parameter", "Value", "Unit / Basis"
    for c in range(1, 4):
        ws_inp.cell(3, c).fill, ws_inp.cell(3, c).font, ws_inp.cell(3, c).border = navy, f_hdr, bdr
    inp_rows = [
        ("Target Canadian Launch Buyers", int(core.N_BUYERS_TARGET), "Unique registered annual buyers across 12 metros"),
        ("FY2027 Planning Organic Order Value (Z0)", core.Z0_PLAN, "CAD per matched order"),
        ("Pre-Discount Merchandise Gross Margin (m0)", core.M0_GROSS, "Proportion (56.0%)"),
        ("Plus-Member Everyday Discount (d)", core.DISC_MEMBER, "Proportion (15.0%)"),
        ("FY2026 Non-Member Shipping Threshold (Z*)", core.Z_STAR, "CAD tax-exclusive subtotal"),
        ("FY2026 Non-Member Flat Shipping Fee (dT)", core.DELTA_T, "CAD strictly below threshold"),
        ("Membership Platform Fixed Cost (C_mem)", core.C_MEM_FIX_M, "CAD millions per year"),
        ("Total Integrated Relaunch Fixed Cost (C_fix)", core.C_PROG_FIX_M, "CAD millions per year"),
        ("Verified Artisan Supply Expansion Multiplier", core.ARTISAN_EXP_MULT, "Multiple (+175.0%)"),
        ("Gate 1 Minimum Pass Floor", core.GATE1_LINES[0], "CAD millions"),
        ("Gate 2 Pass Floor", core.GATE2_LINES[0] / 100.0, "Proportion (14.0%)"),
        ("Gate 2 Upper Corridor Ceiling", core.GATE2_LINES[1] / 100.0, "Proportion (40.0%)"),
        ("Gate 3 Pilot Floor (HOLD)", core.GATE3_LINES[0], "CAD millions"),
        ("Gate 3 Full Launch Floor (GO)", core.GATE3_LINES[1], "CAD millions"),
    ]
    for i, (k, v, u) in enumerate(inp_rows, start=4):
        ws_inp.cell(i, 1, k).font = f_body
        c_val = ws_inp.cell(i, 2, v)
        c_val.font = f_body
        if "Proportion" in u:
            c_val.number_format = "0.0%"
        elif "buyers" in u.lower():
            c_val.number_format = "#,##0"
        else:
            c_val.number_format = "#,##0.00"
        ws_inp.cell(i, 3, u).font = f_note
        for col_i in range(1, 4):
            ws_inp.cell(i, col_i).border = bdr

    ws_inp["A19"] = "Charter Accounting Notes, As-Of Date, and Scope Exclusions"
    ws_inp["A19"].font = f_sec
    notes_rows = [
        ("As-Of Date & Period", "31 December 2026; projections cover FY2027 (1 Jan 2027 to 31 Dec 2027) in CAD with no discounting."),
        ("Rounding Convention", "All Charter gates evaluate on unrounded intermediates per Charter Section 1; tables format display precision only."),
        ("Scope Population", "120,000 unique registered annual buyers across the twelve designated Canadian launch metros (Target_Launch_Metros)."),
        ("Excluded Corporate Overhead", "Base corporate overhead outside the defined Charter revenue, margin, and fixed-cost lines is excluded."),
    ]
    for idx_n, (nk, nv) in enumerate(notes_rows, start=20):
        ws_inp.cell(idx_n, 1, nk).font = f_bold
        ws_inp.cell(idx_n, 2, nv).font = f_note
        ws_inp.merge_cells(start_row=idx_n, start_column=2, end_row=idx_n, end_column=3)
        for col_i in range(1, 4):
            ws_inp.cell(idx_n, col_i).border = bdr
    ws_inp.freeze_panes = "A4"

    # ---- Tab 2: Membership Enrollment ----
    ws_mem["A1"] = "FY2027 Active-Choice Membership Enrollment (64,000 Pricing Experiment Sessions)"
    ws_mem["A1"].font = f_title
    ws_mem["A3"] = "Active-Choice Tier Mix at FY2027 Menu Prices (100% Active Selection)"
    ws_mem["A3"].font = f_sec
    mem_hdr = ["Tier", "FY2027 Monthly-Equiv Price (CAD)", "Annual Fee (CAD)", "Active-Choice Share", "Observed Passive Share", "Annual Fee Rev / Buyer (CAD)"]
    for c, h in enumerate(mem_hdr, 1):
        cell = ws_mem.cell(4, c, h)
        cell.fill, cell.font, cell.border = navy, f_hdr, bdr
    p_vec = g1["p_vec"]
    obs_vec = [float((res["s1_disk"]["y"] == k).mean()) for k in range(4)]
    ann_fees = [0.0, 144.0, 168.0, 240.0]
    for idx in range(4):
        r = 5 + idx
        ws_mem.cell(r, 1, PLAN_LABELS[idx]).font = f_body
        ws_mem.cell(r, 2, float(core.P_FY27[idx])).number_format = "#,##0.00"
        ws_mem.cell(r, 3, ann_fees[idx]).number_format = "#,##0.00"
        ws_mem.cell(r, 4, p_vec[idx]).number_format = "0.00%"
        ws_mem.cell(r, 5, obs_vec[idx]).number_format = "0.00%"
        ws_mem.cell(r, 6, f"=C{r}*D{r}").number_format = "#,##0.00"
        for c in range(1, 7):
            ws_mem.cell(r, c).border = bdr
            if c > 1:
                ws_mem.cell(r, c).font = f_body

    ws_mem.cell(9, 1, "Total Paid Membership Tiers (Plus Monthly + Plus Annual + Household Pro)").font = f_bold
    ws_mem.cell(9, 4, "=SUM(D6:D8)").number_format = "0.00%"
    ws_mem.cell(9, 5, "=SUM(E6:E8)").number_format = "0.00%"
    ws_mem.cell(9, 6, "=SUM(F6:F8)").number_format = "#,##0.00"
    for c in range(1, 7):
        ws_mem.cell(9, c).fill, ws_mem.cell(9, c).font, ws_mem.cell(9, c).border = slate, f_bold, bdr

    ws_mem["A11"] = "Model Specification Diagnostics (Slutsky Cross-Price Asymmetry & Log-Likelihood)"
    ws_mem["A11"].font = f_sec
    diag_hdr = ["Specification", "Log-Likelihood", "Active-Choice Paid Share", "Annual Fee Rev / Buyer (CAD)", "Mean Default Slutsky Asymmetry"]
    for c, h in enumerate(diag_hdr, 1):
        ws_mem.cell(12, c, h).fill, ws_mem.cell(12, c).font, ws_mem.cell(12, c).border = navy, f_hdr, bdr
    sl = f1["slutsky_diag"]
    spec_rows = [
        ("Price-Dependent Default Consideration MLE (Selected)", -g1["nll"], g1["s_paid"], g1["r_sub_cad"], sl["dsc_pred_ratio"]),
        ("Nested Logit (Paid Nest vs Basic)", -f1["nested_logit"]["nll"], f1["nested_logit"]["s_paid"], f1["nested_logit"]["r_sub_cad"], 0.0),
        ("Multinomial Logit (Full Attention)", -f1["mnl"]["nll"], f1["mnl"]["s_paid"], f1["mnl"]["r_sub_cad"], 0.0),
        ("Constant-Inattention Mixture (Fixed pi0)", -f1["const_pi"]["nll"], f1["const_pi"]["s_paid"], f1["const_pi"]["r_sub_cad"], 0.0),
    ]
    for i, (nm, ll, sp, rv, sa) in enumerate(spec_rows, start=13):
        ws_mem.cell(i, 1, nm).font = f_bold if i == 13 else f_body
        ws_mem.cell(i, 2, ll).number_format = "#,##0.0"
        ws_mem.cell(i, 3, sp).number_format = "0.00%"
        ws_mem.cell(i, 4, rv).number_format = "#,##0.00"
        ws_mem.cell(i, 5, sa).number_format = "0.0000"
        for c in range(1, 6):
            ws_mem.cell(i, c).border = bdr
            if i == 13:
                ws_mem.cell(i, c).fill = green
    ws_mem["A18"] = f"Observed proportional Slutsky cross-price asymmetry across paid plans: {sl['obs_mean_ratio']:.4f} (Plus_Monthly {sl['obs_per_plan'][0]:.4f}, Plus_Annual {sl['obs_per_plan'][1]:.4f}, Household_Pro {sl['obs_per_plan'][2]:.4f}); LR chi2 vs Nested Logit = {sl['lr_vs_nl']:.1f}."
    ws_mem["A18"].font = f_note
    ws_mem.freeze_panes = "A5"

    # ---- Tab 3: Basket Elasticity ----
    ws_bask["A1"] = "FY2026 Shipping-Notch Basket Elasticity and FY2027 15% Member-Discount Impact"
    ws_bask["A1"].font = f_title
    ws_bask["A3"], ws_bask["B3"], ws_bask["C3"] = "Metric", "Estimate", "Notes / Reference"
    for c in range(1, 4):
        ws_bask.cell(3, c).fill, ws_bask.cell(3, c).font, ws_bask.cell(3, c).border = navy, f_hdr, bdr
    bask_rows = [
        ("Observed Orders in Dominated Zone [CAD 88, CAD 100)", g2["dom_obs"], "Orders paying CAD 12 fee despite CAD 100 free shipping"),
        ("Counterfactual Smooth Density in [CAD 88, CAD 100)", g2["dom_h0"], "Mass-conserving degree-6 log-polynomial baseline"),
        ("Checkout Optimization-Friction Share (a*)", "=B4/B5", "Fraction remaining in strictly dominated zone"),
        ("Excess Bunching Orders Above CAD 100", g2["B_excess"], "Observed excess mass inside [CAD 100, CAD 112]"),
        ("Friction-Adjusted Marginal Response Width (dz*, CAD)", g2["dz_struct_cad"], "Implied organic basket range responding under full attention"),
        ("Structural Basket Price Elasticity (eps*)", g2["eps_struct"], "Inverted via exact iso-elastic notch indifference"),
        ("FY2027 Member Basket Expansion Factor (1-d)^(-eps*)", "=(1-'Charter Inputs'!B7)^(-B9)", "Constant-elasticity volume response to 15.0% discount"),
        ("Net Margin Change per Member Order (CAD)", "='Charter Inputs'!B5*(B10*('Charter Inputs'!B6-'Charter Inputs'!B7)-'Charter Inputs'!B6)", "Catalog margin expansion net of 15.0% discount"),
        ("Member-Discount Margin Offset Ratio (Gate 2)", "=((B10-1)*('Charter Inputs'!B6-'Charter Inputs'!B7))/'Charter Inputs'!B7", "Share of gross 15.0% discount self-funded by volume lift"),
    ]
    for i, (m, val, note) in enumerate(bask_rows, start=4):
        ws_bask.cell(i, 1, m).font = f_bold if i in (6, 9, 11, 12) else f_body
        cv = ws_bask.cell(i, 2, val)
        cv.font = f_bold if i in (6, 9, 11, 12) else f_body
        if i in (4, 5, 7):
            cv.number_format = "#,##0.0"
        elif i in (6, 12):
            cv.number_format = "0.00%"
        elif i in (8, 11):
            cv.number_format = "#,##0.00"
        else:
            cv.number_format = "0.0000"
        ws_bask.cell(i, 3, note).font = f_note
        for col_i in range(1, 4):
            ws_bask.cell(i, col_i).border = bdr
            if i in (6, 9, 12):
                ws_bask.cell(i, col_i).fill = slate

    ws_bask["A14"] = "Alternative Elasticity Benchmarks (Refuted Shortcuts)"
    ws_bask["A14"].font = f_sec
    for c, h in enumerate(["Method", "Implied Friction a*", "Basket Elasticity", "Discount Offset Ratio"], 1):
        ws_bask.cell(15, c, h).fill, ws_bask.cell(15, c).font, ws_bask.cell(15, c).border = navy, f_hdr, bdr
    alt_b = [
        ("Friction-Adjusted Notch Inversion (Selected)", g2["a_friction"], g2["eps_struct"], g2["offset_ratio_pct"] / 100.0),
        ("Frictionless Bunching (Ignores Dominated Zone)", 0.0, f2["frictionless"]["eps_struct"], f2["frictionless"]["offset_ratio_pct"] / 100.0),
        ("Linear Kink Elasticity Formula on dz*", g2["a_friction"], f2["linear_kink"]["eps_struct"], f2["linear_kink"]["offset_ratio_pct"] / 100.0),
    ]
    for i, (nm, af, ep, ofr) in enumerate(alt_b, start=16):
        ws_bask.cell(i, 1, nm).font = f_bold if i == 16 else f_body
        ws_bask.cell(i, 2, af).number_format = "0.00%"
        ws_bask.cell(i, 3, ep).number_format = "0.0000"
        ws_bask.cell(i, 4, ofr).number_format = "0.00%"
        for c in range(1, 5):
            ws_bask.cell(i, c).border = bdr
            if i == 16:
                ws_bask.cell(i, c).fill = green
    ws_bask.freeze_panes = "A4"

    # ---- Tab 4: Metro Equilibrium ----
    ws_met["A1"] = "FY2027 Twelve-Metro Two-Sided Matching Equilibrium (+175% Verified Artisan Expansion)"
    ws_met["A1"].font = f_title
    met_hdr = [
        "Target Metro", "Province", "Registered Annual Buyers", "Baseline FY2026 Matches",
        "Projected FY2027 Matches", "Total Incremental Matches", "Verified Artisan Incremental",
        "Curated Boutique Change", "Standard Catalog Displacement",
    ]
    for c, h in enumerate(met_hdr, 1):
        ws_met.cell(3, c, h).fill, ws_met.cell(3, c).font, ws_met.cell(3, c).border = navy, f_hdr, bdr
    for k, r in enumerate(metro_rows):
        row_i = 4 + k
        ws_met.cell(row_i, 1, r["metro_name"]).font = f_body
        ws_met.cell(row_i, 2, r["province"]).font = f_body
        ws_met.cell(row_i, 3, int(r["registered_annual_buyers"])).number_format = "#,##0"
        ws_met.cell(row_i, 4, r["baseline_matched_orders"]).number_format = "#,##0.0"
        ws_met.cell(row_i, 5, r["projected_fy2027_matched_orders"]).number_format = "#,##0.0"
        ws_met.cell(row_i, 6, f"=E{row_i}-D{row_i}").number_format = "#,##0.0"
        ws_met.cell(row_i, 7, r["verified_artisan_incremental_orders"]).number_format = "#,##0.0"
        ws_met.cell(row_i, 8, r["curated_boutique_net_change"]).number_format = "#,##0.0"
        ws_met.cell(row_i, 9, r["standard_catalog_displacement"]).number_format = "#,##0.0"
        for c in range(1, 10):
            ws_met.cell(row_i, c).border = bdr
            if c > 2:
                ws_met.cell(row_i, c).font = f_body

    # Total row 16
    ws_met.cell(16, 1, "Total 12 Target Launch Metros").font = f_bold
    ws_met.cell(16, 2, "CA").font = f_bold
    for c in range(3, 10):
        col_l = get_column_letter(c)
        cell = ws_met.cell(16, c, f"=SUM({col_l}4:{col_l}15)")
        cell.number_format = "#,##0" if c == 3 else "#,##0.0"
        cell.font = f_bold
    for c in range(1, 10):
        ws_met.cell(16, c).fill, ws_met.cell(16, c).border = slate, bdr

    cd = f3["cs_diag"]
    ws_met["A18"] = f"48-Metro Bilateral Clearing Diagnostic: outside-option log-match elasticities = {cd['alpha_buyer_outside']:.4f} (buyers) and {cd['beta_merchant_outside']:.4f} (merchants) vs theoretical 0.5000 / 0.5000."
    ws_met["A18"].font = f_note
    ws_met.freeze_panes = "A4"

    # ---- Tab 1: Board Authorization (Executive First Sheet) ----
    ws_exec["A1"] = "Hearthline Market Inc. - FY2027 Hearthline Plus Relaunch Board Authorization"
    ws_exec["A1"].font = f_title
    ws_exec["A2"] = "Recommendation: Issue HOLD (Staged Regional Pilot), rejecting Full National Launch (GO) and Cancellation (STOP)."
    ws_exec["A2"].font = Font(name="Calibri", size=11, bold=True, color="92400E")
    ws_exec["A2"].fill = amber
    ws_exec["A3"] = "As-of Date: 31 December 2026 | Charter Reference: HL-FIN-2027-02 | Currency: CAD"
    ws_exec["A3"].font = f_note

    ws_exec["A5"] = "1. Board Charter Authorization Gates (Live Formulas)"
    ws_exec["A5"].font = f_sec
    for c, h in enumerate(["Charter Gate", "FY2027 Estimate", "Charter Requirement", "Gate Status"], 1):
        ws_exec.cell(6, c, h).fill, ws_exec.cell(6, c).font, ws_exec.cell(6, c).border = navy, f_hdr, bdr

    # P&L component cells in rows 13-17 (Gate 3 bridge) plus row 18 memo (Gate 1 fixed cost)
    ws_exec["A11"] = "2. FY2027 Integrated Program P&L Assembly (CAD Millions)"
    ws_exec["A11"].font = f_sec
    for c, h in enumerate(["Program Component", "FY2027 Value (CAD M)", "Underlying Driver"], 1):
        ws_exec.cell(12, c, h).fill, ws_exec.cell(12, c).font, ws_exec.cell(12, c).border = navy, f_hdr, bdr

    ws_exec.cell(13, 1, "Active-Choice Subscription Fee Revenue")
    ws_exec.cell(13, 2, "=('Charter Inputs'!B4*'Membership Enrollment'!F9)/1000000")
    ws_exec.cell(13, 3, f"{int(core.N_BUYERS_TARGET):,} target buyers x CAD {g1['r_sub_cad']:.2f} annual fee/buyer")

    ws_exec.cell(14, 1, "Equilibrium Incremental Matched-Order Gross Margin")
    ws_exec.cell(14, 2, "=('Market Clearing'!F16*'Charter Inputs'!B5*'Charter Inputs'!B6)/1000000")
    ws_exec.cell(14, 3, f"+{g3['dq_tot_k']:.2f}k incremental matched orders x CAD {core.Z0_PLAN * core.M0_GROSS:.2f} baseline gross margin")

    ws_exec.cell(15, 1, "Member 15%-Discount Net Margin Impact")
    ws_exec.cell(15, 2, "=('Market Clearing'!E16*'Membership Enrollment'!D9*'Basket Elasticity'!B11)/1000000")
    ws_exec.cell(15, 3, f"{g3['q_new_k']:.2f}k projected orders x {g1['s_paid_pct']:.2f}% paid share x CAD {g2['delta_m_disc_cad']:.2f} net margin/order")

    ws_exec.cell(16, 1, "Total Integrated Relaunch Fixed Cost (Gate 3)")
    ws_exec.cell(16, 2, "=-'Charter Inputs'!B11")
    ws_exec.cell(16, 3, "Charter HL-FIN-2027-02 platform and artisan onboarding cost")

    ws_exec.cell(17, 1, "Integrated Program Net Contribution (Gate 3 Total)")
    ws_exec.cell(17, 2, "=SUM(B13:B16)")
    ws_exec.cell(17, 3, "Pilot corridor CAD 4.50M to < CAD 8.20M (HOLD)")

    ws_exec.cell(18, 1, "Memo: Annual Membership Platform Fixed Cost (Gate 1)")
    ws_exec.cell(18, 2, "=-'Charter Inputs'!B10")
    ws_exec.cell(18, 3, "Charter HL-FIN-2027-02 standalone membership platform cost (included in Gate 3 total)")

    for r in range(13, 19):
        is_tot = (r == 17)
        ws_exec.cell(r, 1).font = f_bold if is_tot else f_body
        ws_exec.cell(r, 2).font = f_bold if is_tot else f_body
        ws_exec.cell(r, 2).number_format = "#,##0.00"
        ws_exec.cell(r, 3).font = f_note
        for c in range(1, 4):
            ws_exec.cell(r, c).border = bdr
            if is_tot:
                ws_exec.cell(r, c).fill = slate

    # Populate Gate rows 7-9 with live Excel formulas
    ws_exec.cell(7, 1, "Gate 1: Membership Net Contribution (CAD M)")
    ws_exec.cell(7, 2, "=B13+B15+B18")
    ws_exec.cell(7, 2).number_format = "#,##0.00"
    ws_exec.cell(7, 3, ">= CAD 2.80M")
    ws_exec.cell(7, 4, '=IF(B7>=\'Charter Inputs\'!B13,"PASS","FAIL")')

    ws_exec.cell(8, 1, "Gate 2: Member-Discount Basket Offset Ratio")
    ws_exec.cell(8, 2, "='Basket Elasticity'!B12")
    ws_exec.cell(8, 2).number_format = "0.00%"
    ws_exec.cell(8, 3, "14.0% to < 40.0%")
    ws_exec.cell(8, 4, '=IF(AND(B8>=\'Charter Inputs\'!B14,B8<\'Charter Inputs\'!B15),"PASS","FAIL")')

    ws_exec.cell(9, 1, "Gate 3: Integrated Program Net Contribution (CAD M)")
    ws_exec.cell(9, 2, "=B17")
    ws_exec.cell(9, 2).number_format = "#,##0.00"
    ws_exec.cell(9, 3, "STOP <4.50 | HOLD 4.50-8.20 | GO >=8.20")
    ws_exec.cell(9, 4, '=IF(AND(D7="PASS",D8="PASS",B9>=\'Charter Inputs\'!B17),"GO (Full National Launch)",IF(AND(D7="PASS",D8="PASS",B9>=\'Charter Inputs\'!B16),"HOLD (Staged Regional Pilot)","STOP (Cancel Relaunch)"))')

    for r in (7, 8, 9):
        for c in range(1, 5):
            ws_exec.cell(r, c).border = bdr
            ws_exec.cell(r, c).font = f_bold if c in (1, 2, 4) else f_body
        ws_exec.cell(r, 4).fill = green if r in (7, 8) else amber

    # Key Independent Step Summary Table (rows 20-24)
    ws_exec["A20"] = "3. Independent Analytical Inputs Summary"
    ws_exec["A20"].font = f_sec
    for c, h in enumerate(["Analysis Stream", "Primary Estimate", "Key Secondary Metrics"], 1):
        ws_exec.cell(21, c, h).fill, ws_exec.cell(21, c).font, ws_exec.cell(21, c).border = navy, f_hdr, bdr
    ws_exec.cell(22, 1, "Active-Choice Membership Enrollment").font = f_body
    ws_exec.cell(22, 2, "='Membership Enrollment'!D9").number_format = "0.00%"
    ws_exec.cell(22, 3, f"Annual fee/buyer CAD {g1['r_sub_cad']:.2f}; Plus_Annual share {g1['p_ann_pct']:.2f}%")
    ws_exec.cell(23, 1, "Checkout Basket Price Elasticity").font = f_body
    ws_exec.cell(23, 2, "='Basket Elasticity'!B9").number_format = "0.0000"
    ws_exec.cell(23, 3, f"Dominated-zone friction {g2['a_friction_pct']:.2f}%; 15%-discount offset {g2['offset_ratio_pct']:.2f}%")
    ws_exec.cell(24, 1, "Equilibrium Incremental Matched Orders (12 Metros)").font = f_body
    ws_exec.cell(24, 2, "='Market Clearing'!F16").number_format = "#,##0.0"
    ws_exec.cell(24, 3, f"Verified Artisan +{g3['dq_art_k']:.2f}k; Standard Catalog {g3['dq_std_k']:.2f}k")
    for r in (22, 23, 24):
        ws_exec.cell(r, 2).font = f_bold
        ws_exec.cell(r, 3).font = f_note
        for c in range(1, 4):
            ws_exec.cell(r, c).border = bdr

    # Add a clean visual BarChart of FY2027 Program P&L Bridge on Board Authorization
    chart = BarChart()
    chart.type = "col"
    chart.title = f"FY2027 Program Bridge: +CAD {gates['Program_Total_Net_Contribution_M']:.2f}M Lands in HOLD Pilot Corridor"
    chart.y_axis.title = "CAD Millions"
    chart.legend = None
    data_ref = Reference(ws_exec, min_col=2, min_row=12, max_row=17)
    cats_ref = Reference(ws_exec, min_col=1, min_row=13, max_row=17)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 16
    chart.height = 9
    ws_exec.add_chart(chart, "F5")

    ws_exec.freeze_panes = "A7"

    # Auto-fit column widths on every sheet
    for ws in wb.worksheets:
        for col in ws.columns:
            col_l = get_column_letter(col[0].column)
            w_max = max(len(str(cell.value or "")) for cell in col if not str(cell.value or "").startswith("="))
            ws.column_dimensions[col_l].width = min(max(w_max + 4, 15), 52)
    ws_exec.column_dimensions["A"].width = 46
    ws_exec.column_dimensions["B"].width = 20
    ws_exec.column_dimensions["C"].width = 48
    ws_exec.column_dimensions["D"].width = 24

    wb.save(xlsx_path)
    c_ts, m_ts = GOLDEN_STAMPS["hearthline_fy2027_relaunch_model.xlsx"]
    postprocess.normalize_ooxml(
        str(xlsx_path),
        creator="Krista Richardson",
        last_by="Marcus Dorsey",
        created=c_ts,
        modified=m_ts,
        title="Hearthline Market FY2027 Hearthline Plus Relaunch Model",
        excel=True,
        company=COMPANY,
    )


# ===========================================================================
# 4. EMIT figures.json, effort.json, metadata.json
# ===========================================================================
def write_bookkeeping_json(res):
    f1, f2, f3 = res["f1"], res["f2"], res["f3"]
    g1, g2, g3 = f1["golden"], f2["golden"], f3["golden"]
    gates = res["golden_gates"]
    h1, h2, h3 = f1["nested_logit"], f2["frictionless"], f3["full_loglin"]

    f1_fam = list(f1["variants"].values())
    f2_fam = list(f2["variants"].values())
    f3_fam = list(f3["variants"].values())

    def band_of(gval, fam_vals, min_rel=0.035):
        lo_f, hi_f = min(fam_vals), max(fam_vals)
        w = hi_f - lo_f
        return [round(min(lo_f - 0.25 * w, gval - min_rel * abs(gval)), 4),
                round(max(hi_f + 0.25 * w, gval + min_rel * abs(gval)), 4)]

    b_f1a = band_of(g1["s_paid_pct"], [v["s_paid_pct"] for v in f1_fam])
    b_f1b = band_of(g1["r_sub_cad"], [v["r_sub_cad"] for v in f1_fam])
    b_f1c = band_of(g1["p_ann_pct"], [v["p_ann_pct"] for v in f1_fam])
    b_f2a = band_of(g2["a_friction_pct"], [v["a_friction_pct"] for v in f2_fam])
    b_f2b = band_of(g2["eps_struct"], [v["eps_struct"] for v in f2_fam])
    b_f2c = band_of(g2["offset_ratio_pct"], [v["offset_ratio_pct"] for v in f2_fam])
    b_f3a = band_of(g3["dq_tot_k"], [v["dq_tot_k"] for v in f3_fam])
    b_f3b = band_of(g3["dq_art_k"], [v["dq_art_k"] for v in f3_fam])
    b_f3c = band_of(g3["dq_std_k"], [v["dq_std_k"] for v in f3_fam])

    lat_gates = {
        "S1": core.combine_gates(h1, g2, g3),
        "S2": core.combine_gates(g1, h2, g3),
        "S3": core.combine_gates(g1, g2, h3),
        "S1+S2": core.combine_gates(h1, h2, g3),
        "S1+S3": core.combine_gates(h1, g2, h3),
        "S2+S3": core.combine_gates(g1, h2, h3),
        "S1+S2+S3": core.combine_gates(h1, h2, h3),
    }
    direct_gates = core.combine_gates(f1["direct"], f2["direct"], f3["naive"])

    # Compute P&L components in CAD M for submission.md Combine section
    sub_rev_m = (core.N_BUYERS_TARGET * g1["r_sub_cad"]) / 1e6
    inc_match_m = (g3["dq_tot"] * core.Z0_PLAN * core.M0_GROSS) / 1e6
    disc_impact_m = (g3["q_new"] * g1["s_paid"] * g2["delta_m_disc_cad"]) / 1e6

    # Simultaneous 720-combo sensitivity extrema
    sim_g1, sim_g2, sim_g3 = [], [], []
    for v1, v2, v3 in itertools.product(f1_fam, f2_fam, f3_fam):
        cg = core.combine_gates(v1, v2, v3)
        sim_g1.append(cg["Member_Net_Contribution_M"])
        sim_g2.append(cg["Discount_Offset_Ratio_Pct"])
        sim_g3.append(cg["Program_Total_Net_Contribution_M"])

    figures = {
        "verdict": res["verdict"],
        "s_paid_pct": round(g1["s_paid_pct"], 2),
        "offset_ratio_pct": round(g2["offset_ratio_pct"], 2),
        "dq_tot_k": round(g3["dq_tot_k"], 2),
        "obs_slutsky_mean": round(f1["slutsky_diag"]["obs_mean_ratio"], 4),
        "as_of": AS_OF,
        "charter_constants": {
            "target_buyers": int(core.N_BUYERS_TARGET),
            "target_metros": 12,
            "network_metros": 48,
            "fy27_prices_cad": [8.0, 12.0, 14.0, 20.0],
            "annual_fees_cad": [144.0, 168.0, 240.0],
            "z0_plan_cad": core.Z0_PLAN,
            "m0_gross_pct": 56.0,
            "post_disc_margin_pct": 41.0,
            "disc_member_pct": 15.0,
            "baseline_gross_margin_per_order_cad": round(core.Z0_PLAN * core.M0_GROSS, 2),
            "z_star_cad": core.Z_STAR,
            "delta_t_cad": core.DELTA_T,
            "dom_zone_lo_cad": core.Z_STAR - core.DELTA_T,
            "bin_width_cad": 1.0,
            "fit_support_lo_cad": 35.0,
            "fit_support_hi_cad": 180.0,
            "excl_win_lo_cad": 62.0,
            "excl_win_hi_cad": 112.0,
            "top_code_cad": 260.0,
            "top_code_orders": int(np.sum(res["s2_disk"]["z_obs"] >= 259.99)),
            "cs_theoretical_outside_elasticity": 0.5,
            "metro_obs_fit_gap_pct": 0.6,
            "metro_level_band_pct": 1.0,
            "metro_inc_band_pct": 4.0,
            "artisan_expansion_mult": core.ARTISAN_EXP_MULT,
            "artisan_expansion_pct": 175.0,
            "c_mem_fix_m": core.C_MEM_FIX_M,
            "c_prog_fix_m": core.C_PROG_FIX_M,
            "gate1_floor_m": core.GATE1_LINES[0],
            "gate2_floor_pct": core.GATE2_LINES[0],
            "gate2_cap_pct": core.GATE2_LINES[1],
            "gate3_stop_m": core.GATE3_LINES[0],
            "gate3_go_m": core.GATE3_LINES[1],
            "n_sessions": int(res["s1_disk"]["n"]),
            "n_baskets": int(res["s2_disk"]["n"]),
            "n_match_rows": 5184,
            "n_participant_rows": 576,
        },
        "step1": {
            "s_paid_pct": round(g1["s_paid_pct"], 2),
            "s_paid_band": [round(b_f1a[0], 2), round(b_f1a[1], 2)],
            "r_sub_cad": round(g1["r_sub_cad"], 2),
            "r_sub_band": [round(b_f1b[0], 2), round(b_f1b[1], 2)],
            "p_ann_pct": round(g1["p_ann_pct"], 2),
            "p_ann_band": [round(b_f1c[0], 2), round(b_f1c[1], 2)],
            "p_plus_monthly_pct": round(100.0 * g1["p_vec"][1], 2),
            "p_household_pro_pct": round(100.0 * g1["p_vec"][3], 2),
            "p_basic_pct": round(100.0 * g1["p_vec"][0], 2),
            "beta": round(g1["beta"], 4),
            "obs_slutsky_mean": round(f1["slutsky_diag"]["obs_mean_ratio"], 4),
            "obs_slutsky_per_plan": [round(x, 4) for x in f1["slutsky_diag"]["obs_per_plan"]],
            "dsc_pred_slutsky": round(f1["slutsky_diag"]["dsc_pred_ratio"], 4),
            "lr_vs_mnl": round(f1["slutsky_diag"]["lr_vs_mnl"], 1),
            "lr_vs_nl": round(f1["slutsky_diag"]["lr_vs_nl"], 1),
            "lr_vs_const_pi": round(f1["slutsky_diag"]["lr_vs_const_pi"], 1),
            "variants": {
                k: {
                    "s_paid_pct": round(v["s_paid_pct"], 2),
                    "r_sub_cad": round(v["r_sub_cad"], 2),
                    "p_ann_pct": round(v["p_ann_pct"], 2),
                }
                for k, v in f1["variants"].items()
            },
            "shortcuts": {
                "nested_logit": {"s_paid_pct": round(h1["s_paid_pct"], 2), "r_sub_cad": round(h1["r_sub_cad"], 2), "p_ann_pct": round(h1["p_ann_pct"], 2)},
                "mnl": {"s_paid_pct": round(f1["mnl"]["s_paid_pct"], 2), "r_sub_cad": round(f1["mnl"]["r_sub_cad"], 2), "p_ann_pct": round(f1["mnl"]["p_ann_pct"], 2)},
                "const_pi": {"s_paid_pct": round(f1["const_pi"]["s_paid_pct"], 2), "r_sub_cad": round(f1["const_pi"]["r_sub_cad"], 2), "p_ann_pct": round(f1["const_pi"]["p_ann_pct"], 2)},
                "direct": {"s_paid_pct": round(f1["direct"]["s_paid_pct"], 2), "r_sub_cad": round(f1["direct"]["r_sub_cad"], 2), "p_ann_pct": round(f1["direct"]["p_ann_pct"], 2)},
            },
        },
        "step2": {
            "a_friction_pct": round(g2["a_friction_pct"], 2),
            "a_friction_band": [round(b_f2a[0], 2), round(b_f2a[1], 2)],
            "eps_struct": round(g2["eps_struct"], 4),
            "eps_band": [round(b_f2b[0], 4), round(b_f2b[1], 4)],
            "offset_ratio_pct": round(g2["offset_ratio_pct"], 2),
            "offset_ratio_band": [round(b_f2c[0], 2), round(b_f2c[1], 2)],
            "dz_struct_cad": round(g2["dz_struct_cad"], 2),
            "delta_m_disc_cad": round(g2["delta_m_disc_cad"], 2),
            "abs_delta_m_disc_cad": round(abs(g2["delta_m_disc_cad"]), 2),
            "dom_obs_orders": int(round(g2["dom_obs"])),
            "dom_h0_orders": round(g2["dom_h0"], 1),
            "B_excess_orders": round(g2["B_excess"], 1),
            "variants": {
                k: {
                    "a_friction_pct": round(v["a_friction_pct"], 2),
                    "eps_struct": round(v["eps_struct"], 4),
                    "offset_ratio_pct": round(v["offset_ratio_pct"], 2),
                }
                for k, v in f2["variants"].items()
            },
            "shortcuts": {
                "frictionless": {"a_friction_pct": 0.0, "eps_struct": round(h2["eps_struct"], 4), "offset_ratio_pct": round(h2["offset_ratio_pct"], 2), "delta_m_disc_cad": round(h2["delta_m_disc_cad"], 2)},
                "direct": {"eps_struct": round(f2["direct"]["eps_struct"], 4), "offset_ratio_pct": round(f2["direct"]["offset_ratio_pct"], 2)},
                "linear_kink": {"eps_struct": round(f2["linear_kink"]["eps_struct"], 4), "offset_ratio_pct": round(f2["linear_kink"]["offset_ratio_pct"], 2)},
            },
        },
        "step3": {
            "q_base_k": round(g3["q_base_k"], 2),
            "q_new_k": round(g3["q_new_k"], 2),
            "dq_tot_k": round(g3["dq_tot_k"], 2),
            "dq_tot_band": [round(b_f3a[0], 2), round(b_f3a[1], 2)],
            "dq_art_k": round(g3["dq_art_k"], 2),
            "dq_art_band": [round(b_f3b[0], 2), round(b_f3b[1], 2)],
            "dq_std_k": round(g3["dq_std_k"], 2),
            "dq_std_band": [round(b_f3c[0], 2), round(b_f3c[1], 2)],
            "dq_tot_orders": round(g3["dq_tot"], 1),
            "q_base_orders": round(g3["q_base_k"] * 1000.0, 1),
            "q_new_orders": round(g3["q_new"], 1),
            "alpha_buyer_outside": round(f3["cs_diag"]["alpha_buyer_outside"], 4),
            "beta_merchant_outside": round(f3["cs_diag"]["beta_merchant_outside"], 4),
            "variants": {
                k: {
                    "dq_tot_k": round(v["dq_tot_k"], 2),
                    "dq_art_k": round(v["dq_art_k"], 2),
                    "dq_std_k": round(v["dq_std_k"], 2),
                }
                for k, v in f3["variants"].items()
            },
            "shortcuts": {
                "full_loglin": {"dq_tot_k": round(h3["dq_tot_k"], 2), "dq_art_k": round(h3["dq_art_k"], 2), "dq_std_k": round(h3["dq_std_k"], 2), "mean_r2": round(h3["mean_r2"], 4)},
                "cobb_douglas": {"dq_tot_k": round(f3["cobb_douglas"]["dq_tot_k"], 2), "mean_r2": round(f3["cobb_douglas"]["mean_r2"], 4)},
                "naive": {"dq_tot_k": round(f3["naive"]["dq_tot_k"], 2)},
                "ras": {"dq_tot_k": round(f3["ras"]["dq_tot_k"], 2)},
                "buyer_mnl": {"dq_tot_k": round(f3["buyer_mnl"]["dq_tot_k"], 2), "dq_art_k": round(f3["buyer_mnl"]["dq_art_k"], 2), "dq_std_k": round(f3["buyer_mnl"]["dq_std_k"], 2)},
            },
            "metros": [
                {
                    k: (round(v, 1) if isinstance(v, float) else v)
                    for k, v in r.items()
                }
                for r in res["metro_rows"]
            ],
        },
        "combine": {
            "sub_rev_m": round(sub_rev_m, 2),
            "inc_match_margin_m": round(inc_match_m, 2),
            "member_disc_impact_m": round(disc_impact_m, 2),
            "abs_member_disc_impact_m": round(abs(disc_impact_m), 2),
            "gate1_mem_net_m": round(gates["Member_Net_Contribution_M"], 2),
            "gate1_margin_m": round(gates["Member_Net_Contribution_M"] - core.GATE1_LINES[0], 2),
            "gate2_offset_pct": round(gates["Discount_Offset_Ratio_Pct"], 2),
            "gate3_prog_net_m": round(gates["Program_Total_Net_Contribution_M"], 2),
            "gate3_above_stop_m": round(gates["Program_Total_Net_Contribution_M"] - core.GATE3_LINES[0], 2),
            "gate3_below_go_m": round(core.GATE3_LINES[1] - gates["Program_Total_Net_Contribution_M"], 2),
            "sim_min_g1_m": round(min(sim_g1), 2),
            "sim_g2_range_pct": [round(min(sim_g2), 2), round(max(sim_g2), 2)],
            "sim_g3_range_m": [round(min(sim_g3), 2), round(max(sim_g3), 2)],
            "rigorous_gates": {k: round(v, 2) for k, v in lat_gates["S1+S2+S3"].items()},
            "abs_rigorous_g1_m": round(abs(lat_gates["S1+S2+S3"]["Member_Net_Contribution_M"]), 2),
            "direct_gates": {k: round(v, 2) for k, v in direct_gates.items()},
            "s1_alone_gates": {k: round(v, 2) for k, v in lat_gates["S1"].items()},
            "s2_alone_gates": {k: round(v, 2) for k, v in lat_gates["S2"].items()},
            "s3_alone_gates": {k: round(v, 2) for k, v in lat_gates["S3"].items()},
        },
    }
    (GEN_DIR / "figures.json").write_text(json.dumps(figures, indent=2) + "\n", encoding="utf-8")

    # effort.json (strictly aligned with effort.py v6 schema & DESIGN_NOTE.md)
    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {"title": "Active-choice membership enrollment and subscription fee revenue", "hard": True, "share": 25.0},
            "Step2": {"title": "Checkout basket price elasticity and member-discount margin offset", "hard": True, "share": 25.0},
            "Step3": {"title": "Equilibrium incremental matched orders across the 12 target launch metros", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "step": "Step1",
                "name": "Active-choice membership enrollment and fee revenue",
                "graded_as": "Step 1 result",
                "figure": "s_paid_pct",
                "depends": [],
                "golden": round(g1["s_paid_pct"], 2),
                "band": [round(b_f1a[0], 2), round(b_f1a[1], 2)],
                "partly": [65.0, 84.0],
                "precedent": ["L28", "L08"],
                "passes": {
                    "quick": round(f1["direct"]["s_paid_pct"], 2),
                    "careful": round(h1["s_paid_pct"], 2),
                    "thorough": round(g1["s_paid_pct"], 2),
                },
            },
            {
                "id": "R2",
                "step": "Step2",
                "name": "Checkout basket elasticity and discount margin offset",
                "graded_as": "Step 2 result",
                "figure": "offset_ratio_pct",
                "depends": [],
                "golden": round(g2["offset_ratio_pct"], 2),
                "band": [round(b_f2c[0], 2), round(b_f2c[1], 2)],
                "partly": [15.0, 25.0],
                "precedent": ["L09", "L29"],
                "passes": {
                    "quick": round(f2["direct"]["offset_ratio_pct"], 2),
                    "careful": round(h2["offset_ratio_pct"], 2),
                    "thorough": round(g2["offset_ratio_pct"], 2),
                },
            },
            {
                "id": "R3",
                "step": "Step3",
                "name": "Equilibrium incremental matched orders (12 metros)",
                "graded_as": "Step 3 result",
                "figure": "dq_tot_k",
                "depends": [],
                "golden": round(g3["dq_tot_k"], 2),
                "band": [round(b_f3a[0], 2), round(b_f3a[1], 2)],
                "partly": [48.0, 65.0],
                "precedent": ["L28", "L11"],
                "passes": {
                    "quick": round(f3["naive"]["dq_tot_k"], 2),
                    "careful": round(h3["dq_tot_k"], 2),
                    "thorough": round(g3["dq_tot_k"], 2),
                },
            },
            {
                "id": "R4",
                "name": "Orthogonal structural verification",
                "graded_as": "Step-by-Step",
                "figure": "obs_slutsky_mean",
                "depends": [],
                "independent": "raw pricing, basket, and clearing records",
                "golden": round(f1["slutsky_diag"]["obs_mean_ratio"], 4),
                "band": [0.10, 0.14],
                "precedent": ["L28"],
                "passes": {
                    "quick": 0.0,
                    "careful": {"value": 0.0, "grade": "partly", "why": "Checks standard CV, polynomial fit, and R^2 = 0.989 while omitting Slutsky asymmetry, dominated-zone density, and outside-option elasticities"},
                    "thorough": round(f1["slutsky_diag"]["obs_mean_ratio"], 4),
                },
            },
            {
                "id": "R5",
                "name": "HOLD authorization verdict",
                "graded_as": "Final Recommendation",
                "figure": "verdict",
                "depends": ["R1", "R2", "R3"],
                "golden": res["verdict"],
                "precedent": ["L11", "L28"],
                "passes": {
                    "quick": core.verdict_of(direct_gates),
                    "careful": core.verdict_of(lat_gates["S1+S2+S3"]),
                    "thorough": res["verdict"],
                },
            },
        ],
        "hints": [
            {"sentence": "Returning shoppers face default-price-dependent passive inattention pi(p_d) violating Slutsky symmetry", "rescues": ["R1"]},
            {"sentence": "Dominated-zone orders in [CAD 88, CAD 100) measure optimization friction a* for nonlinear notch inversion", "rescues": ["R2"]},
            {"sentence": "Regional matches obey Choo-Siow bilateral matching equilibrium with endogenous unmatched outside pools", "rescues": ["R3"]},
        ],
        "routes": [
            {"name": "the golden", "answer": res["verdict"], "golden": True},
            {"name": "rigorous standard (Nested Logit + Frictionless + Full Log-Linear)", "answer": core.verdict_of(lat_gates["S1+S2+S3"])},
            {"name": "Step 3 shortcut alone (Full Log-Linear matching)", "answer": core.verdict_of(lat_gates["S3"])},
            {"name": "Step 1 shortcut alone (Nested Logit)", "answer": core.verdict_of(lat_gates["S1"])},
            {"name": "Step 2 shortcut alone (Frictionless bunching)", "answer": core.verdict_of(lat_gates["S2"])},
        ],
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "DSC-Logit-X + KW-LogPoly6 + CS-MatchWt", "answer": res["verdict"]},
                {"name": "DSC-Probit + KW-Quad + CS-MetroMean", "answer": res["verdict"]},
                {"name": "DSC-QuadPi + KW-Poly7 + CS-MonthlyReplay", "answer": res["verdict"]},
                {"name": "DSC-H1 + KW-BW05 + CS-Target12", "answer": res["verdict"]},
            ],
            "shortcuts": [
                {"name": "S1 Nested Logit alone", "answer": core.verdict_of(lat_gates["S1"])},
                {"name": "S2 Frictionless bunching alone", "answer": core.verdict_of(lat_gates["S2"])},
                {"name": "S3 Full Log-Linear alone", "answer": core.verdict_of(lat_gates["S3"])},
                {"name": "Reflex (all 3 shortcuts)", "answer": core.verdict_of(lat_gates["S1+S2+S3"])},
            ],
            "perturbations": [
                {"input": "Step 1 variants extremal low/high", "answer": res["verdict"]},
                {"input": "Step 2 variants extremal low/high", "answer": res["verdict"]},
                {"input": "Step 3 variants extremal low/high", "answer": res["verdict"]},
                {"input": "All 720 simultaneous variant combinations", "answer": res["verdict"]},
            ],
        },
        "factorial": {
            "profile": "each",
            "golden_answer": res["verdict"],
            "reflex_route": {"answer": core.verdict_of(lat_gates["S1+S2+S3"])},
            "judgments": [
                {
                    "id": "S1",
                    "step": "Step1",
                    "name": "Default-Specific Consideration Slutsky-asymmetry MLE",
                    "kind": "stump",
                    "precedent": ["L28", "L08"],
                    "dropped": {"answer": core.verdict_of(lat_gates["S1"]), "results_moved": ["R1", "R5"]},
                    "alone": {"answer": core.verdict_of(lat_gates["S2+S3"]), "results_rescued": ["R1"]},
                },
                {
                    "id": "S2",
                    "step": "Step2",
                    "name": "Kleven-Waseem dominated-region notch friction inversion",
                    "kind": "stump",
                    "precedent": ["L09", "L29"],
                    "dropped": {"answer": core.verdict_of(lat_gates["S2"]), "results_moved": ["R2", "R5"]},
                    "alone": {"answer": core.verdict_of(lat_gates["S1+S3"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S3",
                    "step": "Step3",
                    "name": "Choo-Siow transferable-utility two-sided matching equilibrium",
                    "kind": "stump",
                    "precedent": ["L28", "L11"],
                    "dropped": {"answer": core.verdict_of(lat_gates["S3"]), "results_moved": ["R3", "R5"]},
                    "alone": {"answer": core.verdict_of(lat_gates["S1+S2"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "M1",
                    "name": "Currency string parsing, tax-exclusive subtotal extraction, and metro slug alignment",
                    "kind": "reflex",
                    "precedent": ["R14"],
                },
            ],
        },
    }
    (GEN_DIR / "effort.json").write_text(json.dumps(effort, indent=2) + "\n", encoding="utf-8")

    # metadata.json (outside target/; provenance, pull dates, license, distractor list, stated inputs)
    files_meta = {}
    for fname, (_, m_ts) in TARGET_STAMPS.items():
        files_meta[fname] = {
            "source": "Hearthline Market Inc. internal operational simulation export (ag_task15 arch v2)",
            "pull_date": m_ts[:10],
            "license": "CC-BY-4.0 (author-simulated commerce dataset)",
        }
    metadata = {
        "task": "ag_task15",
        "architecture": "v2",
        "organization": COMPANY,
        "as_of": AS_OF,
        "decision": "Issue GO (Full National Launch), HOLD (Staged Regional Pilot), or STOP (Cancel Relaunch) on the FY2027 Hearthline Plus relaunch.",
        "deliverables": [
            "hearthline_fy2027_relaunch_model.xlsx",
            "hearthline_fy2027_metro_equilibrium.csv",
        ],
        "distractor_files": [
            "warehouse_packaging_costs_2026.csv",
            "customer_care_ticket_summary_2026.tsv",
            "email_newsletter_campaigns_2026.json",
            "mobile_app_crash_metrics_2026.csv",
        ],
        "stated_inputs": [
            "8.00", "12.00", "14.00", "20.00", "144.00", "168.00", "240.00",
            "100.00", "104.00", "56.0", "41.0", "15.0", "58.24",
            "2.00", "3.80", "2.80", "14.0", "40.0", "4.50", "8.20",
            "2.75", "175.0", "120,000", "120000", "12", "48", "31", "2026", "2027",
        ],
        "field_terms": [
            "hearthline", "artisan", "checkout", "basket", "shipping", "membership", "metro",
            "verdict", "pilot", "cancel", "launch", "discount", "offset", "matched", "orders",
            "basic", "plus", "household", "pro", "monthly", "annual", "charter",
        ],
        "files": files_meta,
    }
    (TASK_DIR / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")


def stamp_and_zip(target_dir, golden_dir, cut_zips=True):
    # Apply distinct per-file mtimes to every file in target_dir
    for fname, (_, m_ts) in TARGET_STAMPS.items():
        p = target_dir / fname
        if p.exists():
            ep = _iso_to_epoch(m_ts)
            os.utime(p, (ep, ep))
    if golden_dir is not None and golden_dir.exists():
        for fname, (_, m_ts) in GOLDEN_STAMPS.items():
            p = golden_dir / fname
            if p.exists():
                ep = _iso_to_epoch(m_ts)
                os.utime(p, (ep, ep))
    if cut_zips:
        postprocess.zip_folder(str(target_dir), str(TASK_DIR / "target.zip"), zone=TZ_NAME)
        if golden_dir is not None and golden_dir.exists():
            postprocess.zip_folder(
                str(golden_dir),
                str(TASK_DIR / "hearthline_fy2027_relaunch_golden.zip"),
                zone=TZ_NAME,
            )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="Optional scratch directory to build target/ only (for byte-identical verification)")
    args = ap.parse_args()

    s1 = core.simulate_step1()
    s2 = core.simulate_step2()
    s3 = core.simulate_step3()

    if args.out:
        out_dir = Path(args.out)
        if out_dir.exists():
            shutil.rmtree(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        write_charter_pdf(out_dir, s3)
        ann_buyers = write_parameters_xlsx(out_dir, s3)
        write_step1_files(out_dir, s1)
        write_step2_files(out_dir, s2)
        write_step3_files(out_dir, s3, ann_buyers)
        write_distractors(out_dir)
        stamp_and_zip(out_dir, None, cut_zips=False)
        print(f"Built target pack into {out_dir} ({len(list(out_dir.iterdir()))} files).")
        return

    target_dir = TASK_DIR / "target"
    golden_dir = TASK_DIR / "golden"
    if target_dir.exists():
        shutil.rmtree(target_dir)
    if golden_dir.exists():
        shutil.rmtree(golden_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    golden_dir.mkdir(parents=True, exist_ok=True)

    write_charter_pdf(target_dir, s3)
    ann_buyers = write_parameters_xlsx(target_dir, s3)
    write_step1_files(target_dir, s1)
    write_step2_files(target_dir, s2)
    write_step3_files(target_dir, s3, ann_buyers)
    write_distractors(target_dir)

    res = analyze_from_disk(target_dir)
    write_goldens(golden_dir, res, ann_buyers)
    write_bookkeeping_json(res)
    stamp_and_zip(target_dir, golden_dir, cut_zips=True)

    print("=== BUILD COMPLETE (ag_task15 arch v2) ===")
    print(f"Target files: {len(list(target_dir.iterdir()))} | Golden files: {len(list(golden_dir.iterdir()))}")
    print(f"Verdict: {res['verdict']}")
    print("Gates:", {k: round(v, 3) for k, v in res["golden_gates"].items()})
    print("Step 1:", round(res["f1"]["golden"]["s_paid_pct"], 2), "% paid | CAD", round(res["f1"]["golden"]["r_sub_cad"], 2), "| Plus_Annual", round(res["f1"]["golden"]["p_ann_pct"], 2), "%")
    print("Step 2:", round(res["f2"]["golden"]["a_friction_pct"], 2), "% friction | eps", round(res["f2"]["golden"]["eps_struct"], 4), "| offset", round(res["f2"]["golden"]["offset_ratio_pct"], 2), "%")
    print("Step 3: dQ_tot +", round(res["f3"]["golden"]["dq_tot_k"], 2), "k | Artisan +", round(res["f3"]["golden"]["dq_art_k"], 2), "k | Std", round(res["f3"]["golden"]["dq_std_k"], 2), "k")


if __name__ == "__main__":
    main()
