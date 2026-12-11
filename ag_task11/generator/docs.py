#!/usr/bin/env python3
"""Generate the 3 LibreOffice-stamped PDFs for ag_task11 v3 (Solterra Iberica Spain) via officepdf.build."""
from __future__ import annotations

import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402

ORG = "Solterra Iberica de Bebidas S.A."


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#475569")
    return dict(
        title=ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=13.8, leading=17.2, textColor=navy, spaceAfter=4),
        sub=ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=8.9, leading=11.8, textColor=slate, spaceAfter=7),
        h1=ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.3, leading=13.2, textColor=navy, spaceBefore=8.0, spaceAfter=3.0),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=9.0, leading=12.4, spaceAfter=3.8),
        bul=ParagraphStyle("Bul", fontName="Helvetica", fontSize=8.8, leading=12.2, leftIndent=14, spaceAfter=2.8),
        small=ParagraphStyle("Small", fontName="Helvetica-Oblique", fontSize=8.1, leading=10.6, textColor=slate, spaceBefore=5),
    )


def _tbl(data, col_widths):
    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.4),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.8),
    ]))
    return t


def build_all_pdfs(target_dir: str) -> None:
    os.makedirs(target_dir, exist_ok=True)
    st = _styles()

    # 1. Governing Standard: SOLT_Brand_Campaign_Standard_2027.pdf
    s1 = [
        Paragraph(ORG.upper(), st["sub"]),
        Paragraph("2027 Regional Brand Campaign Rollout Authorization Standard (SOLT-MKT-2027)", st["title"]),
        Paragraph(
            "Document Ref: SOLT-MKT-2027  |  Issued: 31 December 2026  |  Effective: 1 January 2027  |  "
            "Approved by: Isaac Figueroa (VP of Brand Marketing & Commercial Analytics) & Prudencio Salvador",
            st["sub"],
        ),
        Paragraph("1. Scope, Active Commercial Regions, and Authorization Line", st["h1"]),
        Paragraph(
            "<b>1.1 Eligible Regions and Decision Rule:</b> As of 31 December 2026, each Spanish commercial region "
            "listed with status ACTIVE_2027 in the regional roster (BARC-CAT, BILB-EUS, MADR-CEN, SEVI-AND, "
            "VALE-LEV, and VIGO-GAL) is evaluated independently for calendar year 2027 rollout authorization. "
            "Preliminary schedules marked DRAFT_2026 across rosters and 2027 commercial plans are superseded working "
            "drafts and are excluded from 2027 determinations. Historical commercial archives close at 31 December "
            "2026. A region receives <b>AUTHORIZE_ROLLOUT</b> when its Projected 2027 Net Incremental Campaign "
            "Contribution reaches or exceeds <b>EUR 180 thousand</b> (inclusive), and <b>HOLD_CAMPAIGN</b> when "
            "strictly below EUR 180 thousand. Authorizations are evaluated independently per region with no fixed "
            "cap on the number of authorized regions.",
            st["body"],
        ),
        _tbl(
            [
                ["2027 Authorization Call", "Net Incremental Contribution (EUR k)", "Commercial Execution Action"],
                ["AUTHORIZE_ROLLOUT", ">= 180 (inclusive)", "Release 2027 regional media and promotional budget"],
                ["HOLD_CAMPAIGN", "< 180 (strictly below)", "Defer rollout pending revised commercial plan"],
            ],
            [145, 165, 175],
        ),
        Spacer(1, 5),
        Paragraph(
            "<b>1.2 Commercial Accounting Boundary:</b> Campaign contribution accounting covers regional Connected-TV "
            "store-cluster panels, weekly retail coffee SKU price-volume records, approved SKU cost schedules, and "
            "household digital campaign records. Non-commercial plant safety, warehouse equipment, and office "
            "administration records sit outside campaign valuation and do not enter any component.",
            st["body"],
        ),
        Paragraph("2. Three Mutually Exclusive Campaign Contribution Streams (EUR k)", st["h1"]),
        Paragraph(
            "Each active region's Projected 2027 Net Incremental Campaign Contribution (EUR thousands) is the exact "
            "additive sum of three mutually exclusive regional campaign streams evaluated at full precision before "
            "comparing against the EUR 180 thousand authorization line:",
            st["body"],
        ),
        _tbl(
            [
                ["Stream", "Contracted Commercial Definition (EUR thousands)", "2027 Approved Input"],
                [
                    "C1",
                    "Projected 12-month 2027 Connected-TV incremental gross margin across the region's planned active store-cluster cohorts, net of approved annual CTV media fees",
                    "Active 2027 cluster count, cohort age at Jan 2027, and annual CTV media fee",
                ],
                [
                    "C2",
                    "Projected 12-week 2027 promotional-window coffee-portfolio gross margin across Espresso Capsules, Whole Bean Roast, and Cold-Brew RTD at planned 2027 prices and unit costs",
                    "Active 2027 baseline 12-week packs, planned SKU prices, and SKU unit costs",
                ],
                [
                    "C3",
                    "Projected 2027 incremental digital-campaign brand-adoption margin across the region's full addressable household population (treatment minus control adoption rate times households times unit margin)",
                    "Active 2027 addressable household base and margin per adopted household",
                ],
            ],
            [56, 264, 165],
        ),
        Spacer(1, 5),
        Paragraph("3. Executive Deliverables", st["h1"]),
        Paragraph(
            "Each annual authorization package submitted to the executive team comprises: (a) a linked analytical "
            "workbook reporting every active region's C1, C2, and C3 streams, combined contribution, margin versus "
            "EUR 180 thousand, authorization call, and historical verification checks; and (b) a concise executive "
            "slide deck opening on the recommended rollout slate with regional supporting figures.",
            st["body"],
        ),
        Paragraph("Solterra Iberica Commercial Standards Office | Standard SOLT-MKT-2027 | Page 1 of 1", st["small"]),
    ]
    officepdf.build(
        os.path.join(target_dir, "SOLT_Brand_Campaign_Standard_2027.pdf"),
        s1,
        title="Solterra Iberica 2027 Regional Brand Campaign Rollout Authorization Standard",
        author="Isaac Figueroa",
        subject="SOLT-MKT-2027 Commercial Rollout Authorization Standard",
        footer="Solterra Iberica Commercial Standards | SOLT-MKT-2027 (31 December 2026)",
        created=dt.datetime(2026, 12, 31, 9, 25, 0),
        modified=dt.datetime(2026, 12, 31, 9, 25, 0),
    )

    # 2. Operations Manual: SOLT_Commercial_Analytics_Manual_2026.pdf
    s2 = [
        Paragraph(ORG.upper(), st["sub"]),
        Paragraph("Commercial Data Warehouse & Campaign Feed Operations Manual (2024-2026)", st["title"]),
        Paragraph(
            "Document Ref: SOLT-OPS-2026-12  |  Issued: 16 December 2026  |  "
            "Prepared by: Omar Cifuentes (Commercial Data Operations Manager) & Celso Varela",
            st["sub"],
        ),
        Paragraph("1. Regional Registry Codes, Date Formats, and Export Deduplication", st["h1"]),
        Paragraph(
            "Solterra Iberica tracks commercial performance across six Spanish operating regions. Prior to 1 January "
            "2025, legacy ERP extracts carried five-character territory codes (ES-R1 through ES-R6), mapped "
            "one-to-one in the regional crosswalk; records dated on or after 1 January 2025 carry canonical "
            "eight-character regional codes. Partner POS and media feeds emit mixed ISO (YYYY-MM-DD) and European "
            "slash (DD/MM/YYYY) date strings. Scheduled overnight file-transfer retries occasionally emit duplicate "
            "primary observation identifiers across transactional CSV feeds; repeated primary IDs are counted once.",
            st["body"],
        ),
        _tbl(
            [
                ["Legacy Code", "Canonical Code", "Spanish Commercial Region", "Regional Sales Hub"],
                ["ES-R1", "MADR-CEN", "Madrid Central Region", "Madrid (Alcobendas)"],
                ["ES-R2", "BARC-CAT", "Barcelona Catalonia Region", "Barcelona (Hospitalet)"],
                ["ES-R3", "VALE-LEV", "Valencia Levante Region", "Valencia (Paterna)"],
                ["ES-R4", "SEVI-AND", "Seville Andalusia Region", "Seville (Dos Hermanas)"],
                ["ES-R5", "BILB-EUS", "Bilbao Basque Country Region", "Bilbao (Barakaldo)"],
                ["ES-R6", "VIGO-GAL", "Vigo Galicia Region", "Vigo (Porrino)"],
            ],
            [70, 82, 180, 153],
        ),
        Spacer(1, 5),
        Paragraph("2. Commercial Campaign Archives (2024-2026)", st["h1"]),
        Paragraph(
            "- <b>Connected-TV Store-Cluster Panel:</b> Monthly records from January 2024 through December 2026 track "
            "180 retail store clusters (30 per region) across phased rollout waves (WAVE_1_2024Q2 starting April 2024, "
            "WAVE_2_2025Q2 starting April 2025, WAVE_3_2026Q1 starting January 2026, and NEVER_TREATED control "
            "clusters), logging active CTV status and monthly cluster gross margin (EUR thousands).",
            st["bul"],
        ),
        Paragraph(
            "- <b>Weekly Multi-SKU Retail Price-Volume Archive:</b> Weekly POS records across 2024 through 2026 log "
            "realized retail pack prices and pack volumes (thousands) for Espresso Capsules, Whole Bean Roast, and "
            "Cold-Brew RTD across three retail store tiers (HYPERMARKET, SUPERMARKET, CONVENIENCE), alongside same-week "
            "sister-SKU shelf prices and promo tags (STANDARD_SINGLE_LINE or BUNDLE_TRIAL_2026).",
            st["bul"],
        ),
        Paragraph(
            "- <b>Household Digital Campaign Panel:</b> Household exposure records across 2025 and 2026 span matched "
            "TREATMENT and CONTROL postal sectors. Universal syndicated store-panel indices (basket_affinity_z and "
            "category_velocity_z) are populated on every household record. Post-campaign brand-adoption outcomes "
            "(reported_adopted_flag) are populated only for households electing to submit mobile receipt scans "
            "(receipt_scan_status = SCANNED); non-scanning households remain UNLABELLED. Treatment digital ads "
            "included an optional QR receipt-scan incentive prompt.",
            st["bul"],
        ),
        Paragraph("Solterra Iberica Commercial Data Operations | Manual SOLT-OPS-2026-12 | Page 1 of 1", st["small"]),
    ]
    officepdf.build(
        os.path.join(target_dir, "SOLT_Commercial_Analytics_Manual_2026.pdf"),
        s2,
        title="Solterra Iberica Commercial Data Warehouse and Campaign Feed Operations Manual",
        author="Omar Cifuentes",
        subject="SOLT-OPS-2026-12 Commercial Telemetry and Feed Schemas",
        footer="Solterra Iberica Commercial Data Operations | SOLT-OPS-2026-12 (16 December 2026)",
        created=dt.datetime(2026, 12, 16, 11, 40, 0),
        modified=dt.datetime(2026, 12, 16, 11, 40, 0),
    )

    # 3. Unlabelled Administrative Distractor PDF: solt_roastery_safety_review_2026.pdf
    depot_rows = [
        ("Alcobendas Hub", 24, 18, 17, 14),
        ("Hospitalet Hub", 22, 16, 15, 13),
        ("Paterna Hub", 18, 14, 14, 11),
        ("Dos Hermanas Hub", 16, 12, 12, 10),
        ("Barakaldo Hub", 15, 12, 11, 9),
        ("Porrino Hub", 14, 10, 10, 8),
    ]
    tot_units = sum(r[1] for r in depot_rows)   # 109
    tot_insp = sum(r[2] for r in depot_rows)    # 82
    tot_pass = sum(r[3] for r in depot_rows)    # 79
    tot_drills = sum(r[4] for r in depot_rows)  # 65
    pass_pct = 100.0 * tot_pass / tot_insp      # 79/82 = 96.341% -> 96.3%
    tdata = [["Logistics Facility", "HVAC & Dust Units", "YTD Audits", "First-Pass OK", "Fire Drills"]]
    for nm, u, i, p, dr in depot_rows:
        tdata.append([nm, str(u), str(i), str(p), str(dr)])
    tdata.append(["Iberian Total", str(tot_units), str(tot_insp), str(tot_pass), str(tot_drills)])

    s3 = [
        Paragraph("SOLTERRA IBERICA FACILITIES & PLANT SAFETY OFFICE", st["sub"]),
        Paragraph("Roastery Ventilation & Warehouse Fire-Safety Audit Summary (Jan-Oct 2026 YTD)", st["title"]),
        Paragraph(
            "Internal Memo: FAC-EHS-2026-10  |  Issued: 19 November 2026  |  "
            "Prepared by: Valentin Coloma (Iberian Facilities Safety Coordinator)",
            st["sub"],
        ),
        Paragraph("1. Ten-Month Inspection Readiness Across Regional Facilities", st["h1"]),
        Paragraph(
            f"During the ten months ending 31 October 2026, facilities technicians maintained {tot_units} chaff-dust "
            f"extractors and ventilation dampers across six Iberian distribution and roasting sites. Internal teams "
            f"completed {tot_insp} scheduled safety inspections, with {tot_pass} ({pass_pct:.1f}%) passing first-round "
            f"airflow and sprinkler-pressure tolerances and three minor damper-gasket replacements closed within five "
            f"business days. Sites also conducted {tot_drills} routine evacuation drills with zero lost-time incidents.",
            st["body"],
        ),
        _tbl(tdata, [145, 95, 80, 90, 75]),
        Spacer(1, 5),
        Paragraph("2. Q1 2027 Preventive Filter Replacement Schedule", st["h1"]),
        Paragraph(
            "Standard pleated baghouse filter sets for Alcobendas and Hospitalet are stocked in central maintenance "
            "stores for routine February 2027 swap-outs. Annual municipal fire-hydrant flow certifications across all "
            "six industrial parks remain current through November 2027.",
            st["body"],
        ),
        Paragraph("Facilities & Plant Safety Office | Jan-Oct 2026 YTD Summary | Page 1 of 1", st["small"]),
    ]
    officepdf.build(
        os.path.join(target_dir, "solt_roastery_safety_review_2026.pdf"),
        s3,
        title="Solterra Iberica Roastery Ventilation and Fire-Safety Audit Summary (Jan-Oct 2026)",
        author="Valentin Coloma",
        subject="FAC-EHS-2026-10 Facilities Safety Inspection Summary",
        footer="Solterra Iberica Facilities Safety | YTD Summary (19 November 2026)",
        created=dt.datetime(2026, 11, 19, 14, 10, 0),
        modified=dt.datetime(2026, 11, 19, 14, 10, 0),
    )


if __name__ == "__main__":
    build_all_pdfs(os.path.join(TASK_DIR, "target"))
    print("Built 3 LibreOffice PDFs for ag_task11.")
