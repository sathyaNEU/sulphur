#!/usr/bin/env python3
"""Governing standard PDF (LibreOffice Writer via officepdf.py) and OT migration bulletin for task22 Arch 13.

Strictly pins WHAT (population, archive horizon, as-of date, VoLL, hurdles, cash flows,
physical islanding cap formula, P4 overlap rule, scope exclusions, and deliverables).
Never names any econometric method, statistical distortion, or distractor filename.
"""
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table  # noqa: E402
import officepdf  # noqa: E402


def write_reliability_standard_pdf(out_path):
    """Build single-page governing standard JFEN-REL-2028-04 via LibreOffice Writer."""
    st_title = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=12.0, spaceBefore=0, spaceAfter=2)
    st_sub = ParagraphStyle("s", fontName="Helvetica-Oblique", fontSize=8.0, spaceBefore=0, spaceAfter=4)
    st_h = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=9.3, spaceBefore=5, spaceAfter=2)
    st_b = ParagraphStyle("b", fontName="Helvetica", fontSize=8.3, spaceBefore=0, spaceAfter=3)

    story = [
        Paragraph("JYSK-FYNSK ELNET A/S  |  OPERATING STANDARD JFEN-REL-2028-04", st_title),
        Paragraph(
            "2028 Grid Reliability Restructuring Authorization Standard  |  "
            "Issued 24 August 2026 by Marius Winther, Chief Regulatory Compliance Officer  |  "
            "Evaluation Cutoff: 14 September 2026",
            st_sub,
        ),
        Paragraph("1. Scope, Evaluation Window, Valuation, and Authorization Hurdles", st_h),
        Paragraph(
            "This standard governs the 2028 economic authorization of four grid-reliability restructuring "
            "proposals across the 60/10 kV distribution network operated by Jysk-Fynsk Elnet A/S in Jutland "
            "and Funen. Every proposal is evaluated from closed operational archives spanning 1 January 2021 "
            "through 31 December 2025 as of 14 September 2026 (including year-end settlement closeout postings "
            "dated 1 January 2026) and projected forward to the 2028 planning year. Outage energy is valued at "
            "the statutory value of lost load (VoLL) of 0.120 million DKK per MWh (120,000 DKK per MWh). Each "
            "proposal receives one board verdict based on its projected 2028 net annual economic value (in "
            "million DKK per year): Reject below 0.0 million DKK, Hold from 0.0 million DKK up to (and "
            "excluding) 22.0 million DKK, and Approve at 22.0 million DKK or more. Bulk 400 kV cross-border "
            "transmission interconnectors and non-electric municipal district heating schedules fall outside "
            "Jysk-Fynsk Elnet 60/10 kV distribution reliability scope.",
            st_b,
        ),
        Paragraph("2. Substation Consolidation and Overhead Corridor Maintenance Proposals", st_h),
        Paragraph(
            "Proposal 1 (P1_BusTie_Consolidation) consolidates all 12 dual-bank 60/10 kV primary substations "
            "onto single-transformer bus-tie operation across the 210 filed peak winter and summer calendar "
            "days in 2028, yielding 52.0 million DKK per year in annualized transformer refurbishment and "
            "operating savings. Its net annual economic value equals 52.0 million DKK minus VoLL multiplied "
            "by the projected 2028 incremental outage energy (MWh per year) attributable to operating the 12 "
            "primary substations in coupled bus-tie configuration rather than split-bus configuration across "
            "the filed 2028 peak load forecast.",
            st_b,
        ),
        Paragraph(
            "Proposal 2 (P2_Corridor_Maintenance) expands steady-state preventive overhead distribution "
            "corridor maintenance by 19,200 incremental crew-hours per year at an annual operating cost of "
            "21.0 million DKK per year: 9,600 crew-hours per year across the 96 coastal-exposure overhead "
            "feeders (25 crew-hours per feeder-quarter sustained) and 9,600 crew-hours per year across the "
            "96 sheltered inland overhead feeders (25 crew-hours per feeder-quarter sustained). Underground "
            "cable feeders receive no overhead corridor maintenance allocation. Proposal 2 net annual economic "
            "value equals VoLL multiplied by total steady-state annual avoided outage energy across "
            "coastal-exposure and sheltered inland overhead corridors minus 21.0 million DKK.",
            st_b,
        ),
        Paragraph("3. Storm Exposure, Weather Severity Indices, and Mobile GenSet Fleet Renewal", st_h),
        Paragraph(
            "Severe storm exposure across the West-Jutland Gale corridor and the Kattegat Wet-Sleet corridor "
            "is tracked against daily severity indices aggregated on local Danish civil dates "
            "(Europe/Copenhagen) from hourly meteorological records: the daily West-Jutland gale index equals "
            "max(0, daily peak wind gust in m/s minus 14.0), and the daily Kattegat wet-sleet index equals "
            "24-hour cumulative wet-sleet precipitation in mm. Unmitigated storm outage exposure scales "
            "proportionally with the network connected load index from the 2021-2025 base years to the filed "
            "2028 connected load index of 1.16, expressed on a standard annualized basis over the five-year "
            "closed weather history.",
            st_b,
        ),
        Paragraph(
            "Proposal 3 (P3_GenSet_Renewal) renews the lease on 28 Mobile Emergency Generator Trailers at an "
            "annual lease cost of 70.0 million DKK per year. For a leased fleet of N trailers, daily "
            "customer-delivered storm outage mitigation on each storm corridor equals min(0.80 * daily "
            "unmitigated gross storm ENS, N * 0.45 * 0.90) MWh, where 0.80 is the maximum share of daily "
            "storm outage energy reachable by mobile islanding, 0.45 MWh per trailer-day is the nominal "
            "deliverable islanding rating per zone, and 0.90 is the contracted average fleet dispatch "
            "availability. Non-emergency load-bank exercises and planned maintenance bypasses are excluded "
            "from customer storm outage mitigation. Proposal 3 net annual economic value equals VoLL "
            "multiplied by expected 2028 annual customer-delivered storm outage mitigation from 28 trailers "
            "minus 70.0 million DKK.",
            st_b,
        ),
        KeepTogether([
            Paragraph("4. Integrated Package Overlap Rule and Filing Deliverables", st_h),
            Table(
                [
                    ["Proposal ID", "2028 Scope Summary", "Annual Cash Flow (DKK M)", "Net Annual Economic Value Definition"],
                    ["P1_BusTie_Consolidation", "All 12 dual-bank substations (210 peak days)", "+52.0", "52.0 - VoLL * Full_Coupled_MWh"],
                    ["P2_Corridor_Maintenance", "+9,600 Coastal & +9,600 Inland hrs/yr", "-21.0", "VoLL * (Avoided_Coast + Avoided_Inland) - 21.0"],
                    ["P3_GenSet_Renewal", "28-trailer Mobile GenSet annual lease", "-70.0", "VoLL * GenSet_28_Offset_MWh - 70.0"],
                    ["P4_Integrated_Package", "4 rural substations + maint + 18 trailers", "-48.0", "VoLL * [Avoided_Maint + Off18*(1 - ov) - Targ_MWh] - 48.0"],
                ],
                colWidths=[118, 146, 86, 144],
            ),
        ]),
        Paragraph(
            "Proposal 4 (P4_Integrated_Package) combines targeted bus-tie consolidation on the 4 designated "
            "rural substations (+20.0 million DKK annualized capex/O&M saving), full overhead corridor "
            "maintenance expansion (-21.0 million DKK opex), and a resized 18-trailer Mobile GenSet lease "
            "(-47.0 million DKK lease; combined net cash flow -48.0 million DKK per year). Because expanded "
            "overhead corridor maintenance partially reduces severe storm faults served by mobile islanding "
            "trailers, Proposal 4 applies the statutory overlap factor ov = min(0.40, 0.25 * Avoided_Maint / "
            "Gross_Storm_2028) to the 18-trailer storm offset, where Gross_Storm_2028 is total projected 2028 "
            "unmitigated storm outage exposure across both corridors and 0.25 is the overlap coefficient.",
            st_b,
        ),
        Paragraph(
            "Every component estimate must reconcile empirically with the closed 2021-2025 operational "
            "archives. Capital planning requires a 4-row CSV verdict table; regulatory reviewers require a "
            "formula-linked Excel workbook opening on the verdicts and tracing all underlying 2028 outage "
            "exposures and avoided outage energy; the Board requires a concise slide deck opening on the "
            "four verdicts and their margins against the 0.0 and 22.0 million DKK hurdles.",
            st_b,
        ),
        Spacer(1, 1),
    ]

    created = dt.datetime(2026, 8, 24, 9, 14, 0, tzinfo=dt.timezone.utc)
    modified = dt.datetime(2026, 8, 24, 14, 38, 0, tzinfo=dt.timezone.utc)
    officepdf.build(
        out_path,
        story,
        title="JFEN-REL-2028-04 Grid Reliability Restructuring Authorization Standard",
        author="Marius Winther",
        subject="2028 Reliability Restructuring Standard",
        footer="Jysk-Fynsk Elnet A/S  |  JFEN-REL-2028-04  |  Internal Regulatory Filing Standard",
        created=created,
        modified=modified,
        producer="LibreOffice 24.8",
        margin_mm=14,
        top_mm=11,
        bottom_mm=11,
        body_pt=8.1,
        page_of=True,
    )


def write_ot_migration_notice(out_path):
    """Write authentic 18 March 2024 OT DMS cutover notice (no column/format inventory, no post-2024 dates)."""
    text = """JYSK-FYNSK ELNET A/S
OT SYSTEMS AND TELEMETRY ARCHITECTURE
OPERATIONAL NOTICE OT-MIG-2024-07

Date:    18 March 2024
From:    Osvald Pedersen, OT Systems and Telemetry Architect
To:      Distribution Operations, Asset Engineering, and Regulatory Reporting
Subject: Scheduled 1 April 2024 DMS-to-NetControl Telemetry Cutover

This notice confirms operational cutover arrangements for the 1 April 2024 migration from
DMS-Classic to NetControl v5 across Jysk-Fynsk Elnet 60/10 kV primary substations:

1. Feeder Outage Energy Reporting Unit (Effective 00:00 CEST, 1 April 2024):
   Daily feeder outage extracts archived under DMS-Classic prior to 1 April 2024 record energy
   not supplied in kilowatt-hours (kWh). Beginning at 00:00 CEST on 1 April 2024, NetControl v5
   records daily outage energy directly in megawatt-hours (MWh). The OT schema cutover record
   maintained in the telemetry register documents the effective cutover date and conversion factor.

2. Primary Substation Bus-Tie Switching Journal Revisions:
   The control-room switching journal operates on an append-only revision model. Preliminary
   switching orders entered during active operations may be amended or cancelled by a subsequent
   reconciled revision for the same switching event. Closed operational accounting relies on the
   final settled revision for each switching event.

3. Q1 2024 Asset GIS Datum Transition:
   Distribution line geometry migrated from ED50 to ETRS89 / UTM Zone 32N during Q1 2024.
   Feeder identifiers and recorded circuit lengths are unchanged.

4. Primary Substation Protection Relay Firmware v4.2:
   Protection relays across all 12 primary 60/10 kV substations received firmware patch v4.2 in
   February 2024 to standardize IEC 61850 GOOSE trip timestamps to millisecond resolution.

Distribution: Elna Iversen, Benjamin Klausen, Ellen Lassen, Britt Olesen, Marius Winther.
"""
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
