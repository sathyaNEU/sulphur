#!/usr/bin/env python3
"""Generate authentic Rijn-Maas Waterschap governing & operational PDFs via officepdf.py (Pass 2).

Pass 2 updates:
  - Removes step-level coaching from Circular Sec 1.2(a)-(b) while keeping exact physical WHAT definitions pinned.
  - Removes prompt-specific Voorne-Putten sign helper from Circular Sec 2.1 (moved naturally to prompt.txt).
  - States tier averages uniformly across all statutory tiers in Circular Sec 2.1.
  - Removes distractor signposting sentence, salinity cue, and storm-tag coaching from Telemetry Note.
"""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402

TARGET_DIR = os.path.join(os.path.dirname(HERE), "target")
CET = dt.timezone(dt.timedelta(hours=1))


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=8.7, leading=11.4, spaceAfter=3.6)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=11.8, leading=14.4, spaceAfter=2.8)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=9.6, leading=12.0,
                        spaceBefore=5.5, spaceAfter=2.0, keepWithNext=1)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.0, leading=10.0)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.0, leading=10.0)
    return body, h1, h2, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if r_i == 0 else cell) for c in r] for r_i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA0AB")),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF5")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def generate_docs():
    os.makedirs(TARGET_DIR, exist_ok=True)
    body, h1, h2, cell, hdr = _styles()

    # 1. Governing Standard: RMW_Delta_Safety_Standard_2027.pdf
    story1 = [
        Paragraph("RIJN-MAAS WATERSCHAP | STATUTORY FLOOD-DEFENSE CIRCULAR RMW-2027-04", h2),
        Paragraph("2027 Winter Storm-Season 1-in-100-Year Polder Freeboard Assessment Standard", h1),
        Paragraph("Issued: 2026-10-31 | Authority: Pieter van Dijk, Chief Hydraulic Engineer &amp; Anouk Vermeer, Asset Register Lead", body),
        Spacer(1, 2.5),
        Paragraph("1. Statutory Freeboard Balance and Evaluation Scope", h2),
        Paragraph(
            "1.1 Ahead of the 2027-2028 North Sea winter storm season commencing 1 November 2027, the General Board "
            "requires an updated 1-in-100-year net dike freeboard assessment covering all active estuarine polder "
            "compartments in the Rijn-Maas Waterschap register. Superseded 2026 draft asset records and cancelled or "
            "deferred capital proposals are excluded from statutory filings.", body),
        Paragraph(
            "1.2 Under Delta Safety Circular RMW-2027-04, each compartment's projected 2027 winter 1-in-100-year net "
            "freeboard margin (in centimetres, cm) is defined by vertical water-level balance above the statutory "
            "design datum: Net Freeboard = (Surveyed Dike Crest Elevation minus Statutory Design Water Datum) minus "
            "Subsurface Seepage Head Rise minus Storm-Surge Storage Accumulation plus Expected 2027 Commissioning Gain. "
            "(a) Subsurface Seepage Head Rise (cm) is the perimeter length-weighted internal seepage head rise under "
            "the compartment's statutory 1-in-100-year external river surge excess above normal river datum, reflecting "
            "the active hydraulic connectivity of each dike reach across the underlying shallow and deep subsurface strata. "
            "(b) Storm-Surge Storage Accumulation (cm) is the peak internal open-water level rise (maximum stored "
            "storm volume divided by 100 cubic metres per centimetre per hectare of open-water storage surface) over "
            "the statutory 1-in-100-year design storm event, reflecting actual gravity outfall and pumping-station "
            "discharge under the storm's outer estuary and inner canal water levels. "
            "(c) Expected 2027 Commissioning Gain (cm) is the expected in-service freeboard benefit across active "
            "2026-2027 capital works, equal to the sum over active projects of each project's certified freeboard gain "
            "multiplied by its probability of operational commissioning on or before 1 November 2027 based on ledger "
            "closeout records through 2026-10-31.", body),
        KeepTogether([
            Paragraph("1.3 Statutory 2027 WBI-2027 safety tiers apply inclusive lower bounds:", body),
            _grid([
                ["Statutory Safety Tier", "Projected 2027 Net Freeboard", "Board Mobilization & Scheduling Action"],
                ["Emergency Reinforcement", "Below 25.0 cm", "Priority 1 pre-November 2027 emergency sheet-pile and sandbag mobilization"],
                ["Scheduled Reinforcement", "25.0 cm to under 55.0 cm", "Priority 2 scheduled 2028-2029 standard dike strengthening wave"],
                ["Compliant", "55.0 cm or higher", "Meets statutory 55.0 cm wave-overtopping margin through winter 2027"],
            ], [46, 48, 76], cell, hdr),
        ]),
        Spacer(1, 3.0),
        Paragraph("2. Mobilization Priority, Summary Definitions, and Filing Deliverables", h2),
        Paragraph(
            "2.1 Emergency and Scheduled compartments are sequenced in strict ascending order of projected 2027 net "
            "freeboard margin (lowest margin mobilized first). Total network compliance shortfall is defined as the sum "
            "across all active compartments of max(0, 55.0 minus projected net freeboard). Tier summary averages report "
            "the unweighted arithmetic mean net freeboard within each statutory tier and across all active compartments.", body),
        Paragraph(
            "2.2 The compartment schedule CSV filing must contain one row per active compartment ordered by "
            "mobilization priority with columns: priority_rank, compartment_code, compartment_name, "
            "static_clearance_cm, seepage_head_rise_cm, pump_storage_rise_cm, expected_capex_gain_cm, "
            "net_freeboard_2027_cm, freeboard_band_low_cm, freeboard_band_high_cm, compliance_shortfall_cm, "
            "and statutory_tier. The accompanying reconciliation workbook must organize the executive schedule, "
            "subsurface seepage balance, storm-surge drainage accounting, capital-works commissioning schedule, "
            "and historical system diagnostics across dedicated worksheets.", body),
    ]
    officepdf.build(
        os.path.join(TARGET_DIR, "RMW_Delta_Safety_Standard_2027.pdf"),
        story1,
        title="Rijn-Maas Waterschap 2027 Winter Storm-Season Freeboard Standard",
        author="Pieter van Dijk",
        subject="Circular RMW-2027-04 Statutory Polder Freeboard Balance and Tier Hurdles",
        created=dt.datetime(2026, 10, 27, 10, 12, 0, tzinfo=CET),
        modified=dt.datetime(2026, 10, 31, 9, 15, 0, tzinfo=CET),
        header="Rijn-Maas Waterschap | Circular RMW-2027-04",
        footer="Delta Flood-Defense Engineering | Issued 2026-10-31",
        producer="LibreOffice 24.2",
    )

    # 2. Operational Systems Note: Telemetry_Station_Cutover_Note_2024.pdf
    story2 = [
        Paragraph("RIJN-MAAS WATERSCHAP | HYDROLOGICAL TELEMETRY &amp; ASSET INFORMATICS", h2),
        Paragraph("2024 Rijkswaterstaat Telemetry Harmonization and Monitoring Operations Manual", h1),
        Paragraph("Prepared by: Hendrik Bakker, SCADA Operations Lead &amp; Lotte de Vries, Geohydrology Coordinator | Updated: 2026-10-29", body),
        Spacer(1, 2.5),
        Paragraph("1. January 2024 Station and Compartment Identifier Harmonization", h2),
        Paragraph(
            "1.1 Effective 1 January 2024, Rijn-Maas Waterschap migrated its estuarine gauge telemetry, piezometer "
            "loggers, water-quality laboratory exports, pumping-station historians, and capital-works project ledger "
            "from regional pre-2024 codes (NL-RM1 through NL-RM7 for river gauges and RM-P1 through RM-P7 for polder "
            "compartments) to the national Rijkswaterstaat naming convention (RWS-01 through RWS-07 and canonical "
            "compartment codes). Date fields recorded prior to 1 January 2024 retain European DD-MM-YYYY formatting, "
            "whereas dates recorded from 1 January 2024 onward use ISO YYYY-MM-DD formatting. The complete station and "
            "compartment crosswalk is maintained inside the active asset register workbook.", body),
        Paragraph("2. Multi-Depth Groundwater Network and Water-Quality Sampling", h2),
        Paragraph(
            "2.1 Each polder compartment operates six permanent piezometer wells along the inner dike toe spanning "
            "both municipal shallow root-zone screens (-3.5 to -7.0 m NAP) and provincial deep observation wells "
            "(-17.5 to -24.8 m NAP). Loggers record absolute piezometric elevation in cm NAP alongside each station's "
            "dry-weather static reference head and the surveyed elevation of the underlying coarse-sand horizon.", body),
        Paragraph(
            "2.2 The Water Quality Unit separately conducts drainage ditch grab sampling during routine dry-weather "
            "baseline conditions and high-water events, reporting dissolved chloride concentration (mg/L) and specific "
            "electrical conductivity (uS/cm) from accredited regional laboratory analyses.", body),
        Paragraph("3. Pumping-Station Historian and Capital-Works Registry", h2),
        Paragraph(
            "3.1 The hourly pumping and outfall historian logs outer estuary tide stage, inner polder canal stage, "
            "catchment runoff inflow, gravity outfall sluice discharge, and pumping-station discharge across routine "
            "tidal cycles and high-water operating episodes. All vertical elevations across gauge, borehole, and "
            "pumping logs reference Normaal Amsterdams Peil (NAP).", body),
        Paragraph(
            "3.2 The historical capital-works closeout ledger reflects contract execution status as of 2026-10-31. "
            "Completed works record their operational handover date; active contracts still executing on 2026-10-31 "
            "carry open in-progress status with a blank handover date field. Quarterly register snapshots and annual "
            "board extracts are archived under central waterschap document control.", body),
    ]
    officepdf.build(
        os.path.join(TARGET_DIR, "Telemetry_Station_Cutover_Note_2024.pdf"),
        story2,
        title="Rijn-Maas Waterschap 2024 Telemetry Harmonization and Operations Manual",
        author="Hendrik Bakker",
        subject="RWS Station Code Cutover, Groundwater Network, Historian, and Ledger Cutoff",
        created=dt.datetime(2026, 10, 24, 11, 30, 0, tzinfo=CET),
        modified=dt.datetime(2026, 10, 29, 16, 10, 0, tzinfo=CET),
        header="Rijn-Maas Waterschap | Telemetry Note TN-2024-08",
        footer="Hydrological Telemetry & Asset Informatics | Updated 2026-10-29",
        producer="LibreOffice 24.2",
    )
    print("Generated 2 Pass 2 ag_task9 PDFs via officepdf.py.")


if __name__ == "__main__":
    generate_docs()
