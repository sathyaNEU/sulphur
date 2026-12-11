#!/usr/bin/env python3
"""Generate the 3 LibreOffice-stamped PDFs for ag_task9 v3 (BCRBFA Canada) via officepdf.build."""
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

ORG = "British Columbia River Basin Flood Authority (BCRBFA)"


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

    # 1. Governing Standard: BCRBFA_Freshet_Levee_Standard_2027.pdf
    # Pure statutory estimands and scope: zero method hints, zero formulas, zero distractor names.
    s1 = [
        Paragraph(ORG.upper(), st["sub"]),
        Paragraph("2027 Provincial Freshet Flood Stage & Levee Reinforcement Standard (BCRBFA-FLD-2027)", st["title"]),
        Paragraph(
            "Document Ref: BCRBFA-FLD-2027  |  Issued: 31 December 2026  |  Effective: 1 January 2027  |  "
            "Approved by: Kathryn Roberts (Chief River Forecast Hydrologist) & Christine Owen",
            st["sub"],
        ),
        Paragraph("1. Scope, Eligible Sub-Basins, and Statutory Threshold", st["h1"]),
        Paragraph(
            "<b>1.1 Eligible Sub-Basins and Classification Rule:</b> As of 31 December 2026, each provincial river "
            "sub-basin carrying status ACTIVE_2027 in the 2027 levee roster (COLU-REV, FRAS-LOW, NECH-PRG, PEAC-FSJ, "
            "SKEE-TER, and THOM-KAM) is assessed independently for the 2027 spring freshet compliance window. "
            "Preliminary planning records marked DRAFT_2026 across rosters and 2027 engineering schedules are "
            "superseded working drafts and are excluded from 2027 determinations. Historical hydrometric archives "
            "close at 31 December 2026. A sub-basin is classified <b>LEVEE_REINFORCEMENT_REQUIRED</b> when its "
            "Projected 2027 Freshet Peak Flood Stage Index reaches or exceeds <b>320 cm</b> (inclusive), and "
            "<b>ROUTINE_SURVEILLANCE</b> when strictly below 320 cm. Determinations are evaluated independently per "
            "sub-basin with no fixed capital cap on the number of reinforced basins.",
            st["body"],
        ),
        _tbl(
            [
                ["2027 Statutory Tier", "Projected Freshet Peak Stage Index (cm)", "Required Capital & Dispatch Action"],
                ["LEVEE_REINFORCEMENT_REQUIRED", ">= 320 cm (inclusive)", "Authorize pre-freshet levee crest reinforcement works"],
                ["ROUTINE_SURVEILLANCE", "< 320 cm (strictly below)", "Continue standard spring freshet gauge surveillance"],
            ],
            [180, 140, 165],
        ),
        Spacer(1, 5),
        Paragraph(
            "<b>1.2 Operational Accounting Boundary:</b> Statutory flood-stage accounting covers active sub-basin "
            "hydrometric storm and bypass channel telemetry, daily catchment moisture-storage gauging, and bridge-pier "
            "cross-section hydraulic surveys. Non-hydrometric administrative and depot support records sit outside "
            "flood-stage engineering accounting and do not enter any hydraulic component.",
            st["body"],
        ),
        Paragraph("2. Three Mutually Exclusive Hydraulic Stage Components (cm)", st["h1"]),
        Paragraph(
            "Each active sub-basin's Projected 2027 Freshet Peak Flood Stage Index (cm) is the exact additive sum of "
            "three mutually exclusive physical stage components evaluated at full floating-point precision before "
            "comparing against the 320 cm statutory line:",
            st["body"],
        ),
        _tbl(
            [
                ["Component", "Statutory Hydraulic Definition (cm)", "2027 Planning Input"],
                [
                    "H1",
                    "Projected design-storm runoff surge at the primary compliance gauge net of approved 2027 emergency bypass relief",
                    "Active 2027 design inflow and permitted bypass allowance",
                ],
                [
                    "H2",
                    "Projected Day-6 catchment detention stage at the conclusion of the approved 6-day 2027 freshet inflow sequence",
                    "Active 2027 initial storage and 6-day inflow sequence",
                ],
                [
                    "H3",
                    "Projected overbank floodplain and bridge-pier hydraulic stage under 2027 forecast peak flow and watershed woody-debris load",
                    "Active 2027 peak flow and woody-debris outlook",
                ],
            ],
            [68, 252, 165],
        ),
        Spacer(1, 5),
        Paragraph("3. Filing Deliverables", st["h1"]),
        Paragraph(
            "Each annual compliance package submitted to the provincial engineering committee and flood dispatch "
            "comprises: (a) a linked analytical spreadsheet showing every active sub-basin's H1, H2, and H3 "
            "components, combined 2027 Freshet Peak Flood Stage Index, margin relative to 320 cm, classification, "
            "and historical calibration diagnostics; and (b) a machine-readable JSON mandate register listing each "
            "active sub-basin's classification, component stages (cm), combined peak stage (cm), and margin.",
            st["body"],
        ),
        Paragraph("BCRBFA Hydrological Standards Office | Circular BCRBFA-FLD-2027 | Page 1 of 1", st["small"]),
    ]
    officepdf.build(
        os.path.join(target_dir, "BCRBFA_Freshet_Levee_Standard_2027.pdf"),
        s1,
        title="BCRBFA 2027 Provincial Freshet Flood Stage and Levee Reinforcement Standard",
        author="Kathryn Roberts",
        subject="BCRBFA-FLD-2027 Statutory Levee Classification Standard",
        footer="BCRBFA Standards Office | Circular BCRBFA-FLD-2027 (31 December 2026)",
        created=dt.datetime(2026, 12, 31, 9, 10, 0),
        modified=dt.datetime(2026, 12, 31, 9, 10, 0),
    )

    # 2. Hydrometric Operations Manual: BCRBFA_Hydrometric_Operations_Manual_2026.pdf
    s2 = [
        Paragraph(ORG.upper(), st["sub"]),
        Paragraph("Hydrometric Telemetry & Registry Operations Manual (2024-2026 Archive)", st["title"]),
        Paragraph(
            "Document Ref: BCRBFA-OPS-2026-12  |  Issued: 17 December 2026  |  "
            "Prepared by: Nicholas Riddle (Hydrometric Telemetry Manager) & Cheryl Price",
            st["sub"],
        ),
        Paragraph("1. Sub-Basin Registry Codes, Dates, and Feed Deduplication", st["h1"]),
        Paragraph(
            "BCRBFA maintains continuous hydrometric monitoring across six provincial river sub-basins. Prior to "
            "1 January 2025, legacy provincial telemetry collectors exported five-character station basin codes "
            "(BC-B1 through BC-B6), mapped one-to-one in the basin crosswalk; records dated on or after 1 January "
            "2025 carry canonical eight-character mnemonic sub-basin codes. Field data loggers emit a mixture of "
            "ISO (YYYY-MM-DD) and Canadian slash (DD/MM/YYYY) date strings. Scheduled satellite store-and-forward "
            "retries occasionally write duplicate primary observation identifiers across daily and survey CSV "
            "extracts; repeated primary record identifiers are counted once.",
            st["body"],
        ),
        _tbl(
            [
                ["Legacy Code", "Canonical Code", "Provincial Sub-Basin", "Primary Compliance Gauge"],
                ["BC-B1", "FRAS-LOW", "Fraser Lower Mainland Basin", "HYD-08MH-024 (Mission)"],
                ["BC-B2", "THOM-KAM", "Thompson Kamloops Interior Basin", "HYD-08LF-051 (Kamloops)"],
                ["BC-B3", "SKEE-TER", "Skeena Terrace Coastal Basin", "HYD-08EF-001 (Usk-Terrace)"],
                ["BC-B4", "COLU-REV", "Columbia Revelstoke Trench Basin", "HYD-08ND-011 (Revelstoke)"],
                ["BC-B5", "PEAC-FSJ", "Peace Fort Nelson Foothills Basin", "HYD-07FA-004 (Taylor)"],
                ["BC-B6", "NECH-PRG", "Nechako Prince George Plateau Basin", "HYD-08JC-001 (Vanderhoof)"],
            ],
            [70, 82, 180, 153],
        ),
        Spacer(1, 5),
        Paragraph("2. Operational Hydrometric Archives (2024-2026)", st["h1"]),
        Paragraph(
            "- <b>Storm-Gauge and Emergency Bypass Archive:</b> Daily records from 2 January 2024 through 31 December "
            "2026 log upstream storm inflow (m3/s), active emergency spillway bypass diversion (m3/s), downstream "
            "recorded compliance stage (cm), and gate operational status (NORMAL_OPS or scheduled GATE_MAINTENANCE "
            "outage windows when bypass gates are locked closed). Separate scheduled off-storm calibration releases "
            "record controlled bypass discharges (m3/s) and measured downstream stage drawdowns (cm).",
            st["bul"],
        ),
        Paragraph(
            "- <b>Daily Catchment Storage and Detention Archive:</b> Daily basin hydrological balance logs record "
            "basin-averaged rainfall-plus-snowmelt inflow (mm/day), end-of-day soil-and-channel storage index (mm), "
            "and detention gauge stage (cm) across 2024 through 2026. The 2027 freshet scenario schedule files each "
            "active sub-basin's Day-0 pre-freshet antecedent storage (mm) and approved 6-day freshet inflow sequence.",
            st["bul"],
        ),
        Paragraph(
            "- <b>Bridge-Pier Hydraulic Survey Archive:</b> Event-level cross-section hydrometric surveys across 2024 "
            "through 2026 record instantaneous channel discharge (m3/s), surface woody-debris transport index "
            "(dimensionless 0.0 to 2.0 scale), and observed bridge-pier water stage (cm). The 2027 watershed debris "
            "outlook files forecast peak discharge and watershed woody-debris loading following forestry salvage and "
            "burn-scar inspections.",
            st["bul"],
        ),
        Paragraph("BCRBFA Hydrometric Telemetry Branch | Manual BCRBFA-OPS-2026-12 | Page 1 of 1", st["small"]),
    ]
    officepdf.build(
        os.path.join(target_dir, "BCRBFA_Hydrometric_Operations_Manual_2026.pdf"),
        s2,
        title="BCRBFA Hydrometric Telemetry and Registry Operations Manual 2026",
        author="Nicholas Riddle",
        subject="BCRBFA-OPS-2026-12 Telemetry and Feed Operations",
        footer="BCRBFA Hydrometric Telemetry Branch | Manual BCRBFA-OPS-2026-12 (17 December 2026)",
        created=dt.datetime(2026, 12, 17, 14, 25, 0),
        modified=dt.datetime(2026, 12, 17, 14, 25, 0),
    )

    # 3. Unlabelled Administrative Distractor PDF: bcrbfa_vehicle_fleet_review_2026.pdf
    # Exact integer arithmetic verified directly from row tuples!
    fleet_rows = [
        ("Mission District Yard", 6, 184200, 23, 13.8),
        ("Kamloops Interior Yard", 5, 162400, 19, 14.4),
        ("Terrace Coast Yard", 5, 151800, 21, 15.1),
        ("Revelstoke Trench Yard", 4, 134600, 17, 15.6),
        ("Fort Nelson North Yard", 4, 138900, 15, 14.2),
        ("Prince George Central Yard", 4, 124500, 13, 13.9),
    ]
    tot_trucks = sum(r[1] for r in fleet_rows)       # 28
    tot_km = sum(r[2] for r in fleet_rows)           # 896,400
    tot_visits = sum(r[3] for r in fleet_rows)       # 108
    on_time_visits = 102                             # 102 / 108 = 94.444% -> 94.4%
    on_time_pct = 100.0 * on_time_visits / tot_visits
    table_data = [["District Depot", "4x4 Crew Trucks", "Jan-Oct Distance (km)", "Shop Services", "Avg L/100km"]]
    for name, n_t, km, vis, l100 in fleet_rows:
        table_data.append([name, str(n_t), f"{km:,}", str(vis), f"{l100:.1f}"])
    table_data.append(["Provincial Total / Avg", str(tot_trucks), f"{tot_km:,}", str(tot_visits), "14.5"])

    s3 = [
        Paragraph("BCRBFA ADMINISTRATIVE FLEET & FACILITIES OFFICE", st["sub"]),
        Paragraph("Field Utility Vehicle Fleet Utilization & Maintenance Review (Jan-Oct 2026 YTD)", st["title"]),
        Paragraph(
            "Internal Memo: ADM-FLT-2026-10  |  Issued: 18 November 2026  |  "
            "Prepared by: Rebecca Adams (Provincial Fleet Coordinator)",
            st["sub"],
        ),
        Paragraph("1. Ten-Month Fleet Distance and Shop Readiness", st["h1"]),
        Paragraph(
            f"Across the ten months ending 31 October 2026, BCRBFA operated {tot_trucks} crew-cab 4x4 pickup trucks "
            f"across six regional district yards, logging {tot_km:,} total road kilometres in support of routine site "
            f"access, snow-road patrol, and depot errands. Regional workshops completed {tot_visits} scheduled "
            f"preventive service visits, of which {on_time_visits} ({on_time_pct:.1f}%) closed within the standard "
            f"48-hour bay turnaround target.",
            st["body"],
        ),
        _tbl(table_data, [145, 85, 110, 75, 70]),
        Spacer(1, 5),
        Paragraph("2. Winter Tire Compliance and Replacement Leases", st["h1"]),
        Paragraph(
            "All 28 active fleet units completed mandatory British Columbia Mountain/Snowflake winter-tire fitment "
            "prior to the 1 October highway cutoff. Two high-mileage 2019 diesel pickups assigned to Revelstoke and "
            "Terrace are scheduled for routine provincial fleet-pool lease replacement during Q2 2027; radio-mast "
            "mounting brackets will transfer to replacement vehicles at zero capital hardware cost.",
            st["body"],
        ),
        Paragraph("Administrative Fleet Services | Jan-Oct 2026 YTD Summary | Page 1 of 1", st["small"]),
    ]
    officepdf.build(
        os.path.join(target_dir, "bcrbfa_vehicle_fleet_review_2026.pdf"),
        s3,
        title="BCRBFA Field Utility Vehicle Fleet Utilization Review (Jan-Oct 2026)",
        author="Rebecca Adams",
        subject="ADM-FLT-2026-10 Administrative Vehicle Fleet Summary",
        footer="BCRBFA Administrative Fleet Services | YTD Review (18 November 2026)",
        created=dt.datetime(2026, 11, 18, 15, 20, 0),
        modified=dt.datetime(2026, 11, 18, 15, 20, 0),
    )


if __name__ == "__main__":
    build_all_pdfs(os.path.join(TASK_DIR, "target"))
    print("Built 3 LibreOffice PDFs for ag_task9.")
