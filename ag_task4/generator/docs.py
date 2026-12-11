#!/usr/bin/env python3
"""Generate all three PDF documents for ag_task4 v2 via officepdf.build (LibreOffice Writer 24.2).

Strict anti-leak discipline:
  - States ONLY governance WHAT rules, accounting identities, unit values, and physical operational facts.
  - Zero statistical estimators, zero BPR/SUTVA/MTE/Local-IV/Heckman/Weibull/left-truncation hints.
  - Zero verbatim snake_case CSV column names.
  - Zero em dashes or en dashes.
"""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402


def _styles():
    navy = colors.HexColor("#1A365D")
    slate = colors.HexColor("#3D4E63")
    return dict(
        title=ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=14.0, leading=17.5, textColor=navy, spaceAfter=4),
        sub=ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=9.0, leading=12.0, textColor=slate, spaceAfter=8),
        h1=ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.5, leading=13.5, textColor=navy, spaceBefore=8.5, spaceAfter=3.0),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=9.1, leading=12.6, spaceAfter=4.0),
        bul=ParagraphStyle("Bul", fontName="Helvetica", fontSize=8.9, leading=12.4, leftIndent=14, spaceAfter=3.0),
        small=ParagraphStyle("Small", fontName="Helvetica-Oblique", fontSize=8.2, leading=10.8, textColor=slate, spaceBefore=6),
    )


def _build_standard_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("MORETON BAY METROPOLITAN TRANSPORT AND INFRASTRUCTURE COMMISSION", st["sub"]),
        Paragraph("2027 Metropolitan Corridor Capital Appraisal Standard (MBMTIC-CAP-2027)", st["title"]),
        Paragraph(
            "Document Ref: MBMTIC-CAP-2027  |  Approved: 14 December 2026  |  "
            "Issued by: Capital Appraisal & Infrastructure Economics (Lydia Davis, Brisbane)",
            st["sub"],
        ),
        Paragraph("1. Appraisal Scope, Capital Envelope, and Slate Selection Rule", st["h1"]),
        Paragraph(
            "<b>1.1 2027 Capital Funding Rule:</b> As of 31 December 2026, each proposed metropolitan corridor upgrade "
            "package is appraised for calendar-year 2027 operation (1 January through 31 December 2027) under a hard "
            "capital budget envelope of <b>AUD 190.0 million</b>. Only packages marked as proposed for 2027 "
            "(PROPOSED_2027) are eligible; superseded 2026 preliminary drafts (DRAFT_2026) are excluded. A package "
            "clears the viability hurdle if and only if its projected 2027 Net Annualized Economic Value is at least "
            "<b>AUD 17.00 million per year</b> (inclusive). Eligible packages clearing the AUD 17.00 million per year "
            "floor are ranked descending by projected 2027 Net Annualized Economic Value and approved into the 2027 "
            "funded slate in rank order while cumulative capital cost remains at or below AUD 190.0 million; remaining "
            "packages are deferred.",
            st["body"],
        ),
        Paragraph(
            "<b>1.2 Exclusions from Corridor Economic Appraisal:</b> Bus-depot rooftop solar and water sustainability "
            "reviews, Brisbane River ferry terminal ticketing revenues, and municipal street-lighting luminaire "
            "maintenance sit within general council operations and are excluded from corridor package net value.",
            st["body"],
        ),
        Paragraph("2. Net Annualized Economic Value Accounting Identity", st["h1"]),
        Paragraph(
            "For every eligible corridor upgrade package, projected 2027 Net Annualized Economic Value (expressed in "
            "AUD millions per year) equals projected net corridor travel-time relief plus projected net voluntary "
            "commercial mobility rebate value minus expected subsurface drainage renewal cost:",
            st["body"],
        ),
        Paragraph(
            "<b>Net Annualized Economic Value (AUD M/yr) = Projected 2027 Net Corridor Travel-Time Relief (AUD M/yr) "
            "+ Projected 2027 Voluntary Commercial Mobility Rebate Value (AUD M/yr) "
            "- Expected 2027 Subsurface Drainage Renewal Cost (AUD M/yr)</b>",
            st["bul"],
        ),
        Paragraph(
            "<b>2.1 Projected 2027 Net Corridor Travel-Time Relief (AUD M/yr):</b> Evaluated across <b>500 annual "
            "weekday peak hours</b> at a standardized value of time of <b>AUD 32.00 per person-hour</b>. Gross arterial "
            "benefit equals peak commuter travel-time saved across the precinct's arterial links using 2027 forecast "
            "arterial commuters per peak hour. Because arterial transit-priority gating can shift through-vehicles onto "
            "paired adjacent local collector streets, net corridor travel-time relief subtracts the extra annual peak "
            "person-hours incurred by all post-upgrade vehicle occupants on paired adjacent local streets, converted "
            "using an average local-street occupancy of <b>1.24 persons per vehicle</b>.",
            st["bul"],
        ),
        Paragraph(
            "<b>2.2 Projected 2027 Voluntary Commercial Mobility Rebate Value (AUD M/yr):</b> Evaluated across the "
            "precinct's 2027 commercial employment schedule under its proposed 2027 annual rebate per participating "
            "employee. Economic value equals <b>AUD 24.00 per causal peak commuter car trip avoided</b> minus municipal "
            "rebate outlays paid to opting-in employees, summed across commercial parcels in the precinct.",
            st["bul"],
        ),
        Paragraph(
            "<b>2.3 Expected 2027 Subsurface Drainage Renewal Cost (AUD M/yr):</b> Expected calendar-year 2027 emergency "
            "and structural replacement expenditure across active intact stormwater culverts as of 31 December 2026 "
            "(excluding assets already decommissioned prior to year-end). For each intact culvert, expected 2027 renewal "
            "cost equals its conditional probability of experiencing structural collapse failure during calendar year "
            "2027, evaluated at its physical age since original construction given survival intact through 31 December "
            "2026, multiplied by its full asset replacement cost in AUD.",
            st["bul"],
        ),
        Paragraph("3. Required Board Review Deliverables", st["h1"]),
        Paragraph(
            "The capital slate appraisal must be submitted as a linked Excel capital appraisal model carrying each "
            "package's projected 2027 net corridor travel-time relief, voluntary commercial mobility rebate value, "
            "subsurface drainage renewal cost, net annualized economic value, capital cost, and funding decision with "
            "full supporting schedules, accompanied by a short board slide deck opening on the funded packages and "
            "those three annual figures.",
            st["body"],
        ),
        Paragraph(
            "Approved by Lydia Davis (Director of Capital Appraisal) and Richard Fleming (Principal Transport Data Architect), "
            "Moreton Bay Metropolitan Transport and Infrastructure Commission, 111 George Street, Brisbane QLD 4000, 14 December 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "MBMTIC_Capital_Appraisal_Standard_2027.pdf"),
        story,
        title="2027 Metropolitan Corridor Capital Appraisal Standard (MBMTIC-CAP-2027)",
        author="Lydia Davis",
        subject="MBMTIC 2027 Corridor Capital Appraisal Governance Standard",
        header="Moreton Bay Metropolitan Transport and Infrastructure Commission  |  MBMTIC-CAP-2027",
        footer="Capital Appraisal Standard (Effective 31 December 2026)",
        created=dt.datetime(2026, 12, 11, 10, 15, 0),
        modified=dt.datetime(2026, 12, 14, 14, 32, 0),
        producer="LibreOffice 24.2",
    )


def _build_manual_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("MORETON BAY METROPOLITAN TRANSPORT AND INFRASTRUCTURE COMMISSION", st["sub"]),
        Paragraph("Corridor Traffic, Mobility Program, and Drainage Data Operations Manual (MBMTIC-OPS-2026)", st["title"]),
        Paragraph(
            "Document Ref: MBMTIC-OPS-2026  |  Revision 4: 9 December 2026  |  "
            "Maintained by: Transport Systems & Asset Data Engineering (Richard Fleming, Brisbane)",
            st["sub"],
        ),
        Paragraph("1. Precinct Identifiers, Date Formats, and Extract Replays", st["h1"]),
        Paragraph(
            "<b>1.1 Legacy Shire Precinct Code Migration:</b> Prior to 1 January 2025, council traffic sensors, employer "
            "mobility surveys, and CCTV field tablets tagged corridors with legacy regional shire codes (SEQ-P1 through "
            "SEQ-P6). Effective 1 January 2025, all metropolitan systems standardized one-to-one onto canonical corridor "
            "codes (REDC-PEN, WYNN-PRT, SPRI-GRW, IPSW-COR, LOGA-HUB, and CABA-INT). Historical records prior to 2025 "
            "retain legacy codes mapped through the precinct crosswalk register.",
            st["body"],
        ),
        Paragraph(
            "<b>1.2 Date Conventions and Batch Export Replays:</b> Upstream municipal telemetry and inspection gateways "
            "emit a mixture of ISO calendar dates (YYYY-MM-DD) and Australian slash dates (DD/MM/YYYY). Nightly batch "
            "sync jobs occasionally replay exact duplicate observation, pilot, or CCTV inspection records carrying "
            "identical primary identifiers; analytical extracts retain one record per unique primary identifier.",
            st["body"],
        ),
        Paragraph("2. Road Corridor Telemetry and Signal-Priority Pilot Records", st["h1"]),
        Paragraph(
            "Weekly weekday-peak traffic telemetry from January 2023 through December 2026 (208 consecutive weekly "
            "windows) logs observed peak vehicle throughput per hour and link travel time in minutes per kilometre "
            "across 144 road links. The road network adjacency register classifies each link as a corridor arterial "
            "(ARTERIAL), its paired adjacent local feeder street (ADJACENT_FEEDER), or a distant non-adjacent regional "
            "monitoring arterial or feeder link (DISTANT_ART, DISTANT_FEED) located outside the six candidate upgrade "
            "corridors, alongside physical link length, free-flow travel time, hourly lane capacity, and 2027 forecast "
            "baseline volumes and peak commuters. The signal-priority rollout log records staggered 2023-2026 transit-"
            "priority pilot activation dates on arterial links.",
            st["body"],
        ),
        Paragraph("3. Commercial Off-Peak Mobility Rebate Pilot", st["h1"]),
        Paragraph(
            "Between 2024 and 2026, MBMTIC conducted six semi-annual commercial workplace mobility pilot waves across "
            "6,000 commercial parcels spanning four business sectors. Participating parcels were randomly assigned across "
            "six municipal trial rebate tiers ranging from AUD 0 to AUD 1,900 per employee per year. Each wave records "
            "distance to the nearest rail station, workplace headcount, assigned trial rebate tier, voluntary employer "
            "opt-in participation status, and observed annualized peak commuter car trips per employee. Separate 2027 "
            "schedules record each precinct's proposed 2027 rebate amount and forecast 2027 parcel FTE employment.",
            st["body"],
        ),
        Paragraph("4. Subsurface Stormwater Culvert Register, Cadastral Archive, and CCTV Log", st["h1"]),
        Paragraph(
            "On 1 January 2021, legacy drainage records from Redcliffe, Brisbane Outer, Ipswich, Logan, and Caboolture "
            "were consolidated into MBMTIC's unified digital Computerized Maintenance Management System (CMMS). Culverts "
            "constructed prior to 2021 were onboarded into the unified digital CMMS on 1 January 2021 only if they were "
            "still standing and structurally intact on that date; pre-2021 assets that had already collapsed or been "
            "replaced prior to 1 January 2021 were closed in legacy shire paper archives and never migrated into the "
            "digital CMMS. Culverts installed after 1 January 2021 entered the CMMS on their commissioning date. "
            "Original physical installation dates dating back to 1997 are maintained in the municipal cadastral "
            "construction archive, linked one-to-one by culvert identifier. Soil corrosion zones (COASTAL_SULFATE, "
            "ALLUVIAL_CLAY, INLAND_SANDSTONE), pipe diameter, replacement cost, and year-end status (ACTIVE_INTACT or "
            "DECOMMISSIONED_FAILED) appear in the subsurface culvert register. Periodic camera crews inspect culverts "
            "from 2021 through 2026 and log each inspection as intact (INTACT) or structurally failed "
            "(FAILED_COLLAPSE_RISK), upon which failed culverts are decommissioned.",
            st["body"],
        ),
        Paragraph(
            "Compiled by Richard Fleming (Transport Systems), Kayla Dean (Commercial Mobility), "
            "and Tim Steele (Asset Engineering), Brisbane, 9 December 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "MBMTIC_Engineering_Data_Operations_Manual_2026.pdf"),
        story,
        title="Corridor Traffic, Mobility Program, and Drainage Data Operations Manual (MBMTIC-OPS-2026)",
        author="Richard Fleming",
        subject="MBMTIC Corridor Traffic, Mobility Pilot, and Stormwater CMMS Data Documentation",
        header="Moreton Bay Metropolitan Transport and Infrastructure Commission  |  MBMTIC-OPS-2026",
        footer="Engineering Data Operations Manual (Rev. 4, December 2026)",
        created=dt.datetime(2026, 12, 7, 9, 25, 0),
        modified=dt.datetime(2026, 12, 9, 15, 18, 0),
        producer="LibreOffice 24.2",
    )


def _build_distractor_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("MORETON BAY METROPOLITAN TRANSPORT AND INFRASTRUCTURE COMMISSION", st["sub"]),
        Paragraph("Brisbane Bus Depot Rooftop Solar & Water Sustainability Review 2026", st["title"]),
        Paragraph(
            "Document Ref: MBMTIC-ENV-2026  |  Issued: 19 November 2026  |  "
            "Prepared by: Depot Facilities & Sustainability Services (Sabrina Wilson, Brisbane)",
            st["sub"],
        ),
        Paragraph("1. Depot Photovoltaic Generation and Grid Offset", st["h1"]),
        Paragraph(
            "Across calendar year 2026, rooftop solar arrays totaling 1.84 MW peak capacity across MBMTIC's six bus "
            "maintenance depots at Eagle Farm, Willawong, Virginia, Carina, Toowong, and Garden City generated "
            "2,718 MWh of renewable electricity, offsetting 46.2 percent of workshop daytime electricity consumption "
            "and reducing annual grid power outlays by AUD 412,600.",
            st["body"],
        ),
        Paragraph("2. Rainwater Harvesting and Wash-Bay Recycling", st["h1"]),
        Paragraph(
            "Closed-loop bus wash-bay filtration units recycled 79.4 percent of wash water during 2026, saving "
            "31.6 megalitres of potable municipal water across 142,800 fleet washes. Planned 2027 depot facility "
            "minor works include AUD 285,000 for LED high-bay workshop lighting upgrades and battery-inverter "
            "preventive servicing, funded from the separate Corporate Facilities Maintenance vote.",
            st["body"],
        ),
        Paragraph(
            "Prepared for internal depot sustainability records, Brisbane, 19 November 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "brisbane_depot_solar_sustainability_2026.pdf"),
        story,
        title="Brisbane Bus Depot Rooftop Solar & Water Sustainability Review 2026",
        author="Sabrina Wilson",
        subject="Bus Depot Rooftop Solar Generation and Wash-Bay Recycling Summary",
        header="Moreton Bay Metropolitan Transport and Infrastructure Commission  |  Depot Facilities",
        footer="Depot Sustainability Review 2026",
        created=dt.datetime(2026, 11, 18, 11, 40, 0),
        modified=dt.datetime(2026, 11, 19, 16, 12, 0),
        producer="LibreOffice 24.2",
    )


def build_all_pdfs(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    _build_standard_pdf(out_dir)
    _build_manual_pdf(out_dir)
    _build_distractor_pdf(out_dir)


if __name__ == "__main__":
    build_all_pdfs(os.path.join(TASK_DIR, "target"))
    print("Built 3 LibreOffice Writer PDFs in ag_task4/target/.")
