#!/usr/bin/env python3
"""Generate 3 authentic LibreOffice-exported PDFs for ag_task5 v4 via officepdf.build.

Strict rules:
- Pure operational and ergonomic accounting WHAT only; ZERO structural equations, ZERO estimation hints.
- ZERO data dictionary / extract note / file-list descriptions (H9 compliant).
- ZERO em/en dashes; distinct Sweden CET timestamps before 2026-12-31.
"""
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402

CET = ZoneInfo("Europe/Stockholm")


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=8.8, leading=11.6, spaceAfter=4.0)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=11.8, leading=14.6, spaceAfter=3.2)
    h2 = ParagraphStyle(
        "h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=9.6, leading=12.2,
        spaceBefore=6.0, spaceAfter=2.2, keepWithNext=1,
    )
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.0, leading=10.2)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.0, leading=10.2)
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


def generate_docs(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    body, h1, h2, cell, hdr = _styles()

    # 1. Governing Ergonomic Safety Standard (pure accounting identity & threshold, ZERO estimation methods)
    story1 = [
        Paragraph("LINDHOLMEN PRECISION ASSEMBLY AB | SAFETY STANDARD LPA-ERG-2027", h2),
        Paragraph("2027 Workstation Ergonomic Risk Accounting and Redesign Designation Standard", h1),
        Paragraph(
            "Issued: 2026-12-17 | Authority: Maria Berglund, Industrial Ergonomics Lead | Gothenburg, Sweden",
            body,
        ),
        Spacer(1, 3.0),
        Paragraph("1. Review Scope and Additive Risk Rate Definition", h2),
        Paragraph(
            "1.1 Ahead of the 2027 annual workplace ergonomics review in Gothenburg, Lindholmen Precision "
            "Assembly AB evaluates all seven active precision electromechanical assembly cells (VALV-01, PUMP-02, "
            "ACTU-03, GEAR-04, SENS-05, HYDR-06, and SEAL-07) for the twelve-month period from 1 January 2027 "
            "through 31 December 2027 (365 calendar days). Only formally approved 2027 capital ergonomics "
            "schedules enter the 2027 operating baseline; superseded 2026 preliminary drafts are excluded.",
            body,
        ),
        Paragraph(
            "1.2 Every cell risk component is reported as expected 2027 events per thousand planned 2027 cell "
            "operator-hours, using each cell's planned 2027 operator-hours denominator. For each assembly cell c, "
            "projected 2027 Total Ergonomic Risk Rate is the unweighted sum of three mutually exclusive safety and "
            "human-reliability streams:",
            body,
        ),
        Paragraph(
            "<b>Total Ergonomic Risk Rate (c) = Musculoskeletal Overexertion Rate (c) + Cognitive Assembly Error "
            "Rate (c) + Hand-Arm Tooling Incident Rate (c)</b>",
            body,
        ),
        Paragraph(
            "<b>(a) Musculoskeletal Overexertion Rate:</b> Expected Jan-Dec 2027 reportable musculoskeletal "
            "overexertion incidents on cell c per thousand planned 2027 operator-hours, encompassing all logged "
            "musculoskeletal overexertion cases across all severity tiers (first-aid modified duty, medical "
            "treatment, and restricted duty).",
            body,
        ),
        Paragraph(
            "<b>(b) Cognitive Assembly Error Rate:</b> Expected Jan-Dec 2027 human cognitive assembly defects "
            "(missing fasteners, wrong polarity, torque-sequence skips, and missed harness clips) on cell c per "
            "thousand planned 2027 operator-hours.",
            body,
        ),
        Paragraph(
            "<b>(c) Hand-Arm Tooling Incident Rate:</b> Expected Jan-Dec 2027 hand-arm vibration and torque-reaction "
            "tooling incidents on cell c per thousand planned 2027 operator-hours.",
            body,
        ),
        Paragraph("2. Mandatory Workstation Redesign Threshold and Primary Risk Channel", h2),
        Paragraph(
            "2.1 Under internal compliance standard LPA-ERG-2027, an assembly cell is designated for "
            "<b>Mandatory Workstation Redesign</b> if its projected 2027 Total Ergonomic Risk Rate is "
            "<b>20.00 or higher</b> per thousand planned 2027 operator-hours (inclusive lower bound). Cells below "
            "20.00 per thousand planned 2027 operator-hours remain on <b>Routine Ergonomic Monitoring</b>. For "
            "every cell designated Mandatory Workstation Redesign, the filing must identify its <b>Primary Risk "
            "Channel</b>, defined as the single stream (Musculoskeletal Overexertion, Cognitive Assembly Error, "
            "or Hand-Arm Tooling) contributing the highest projected 2027 rate on that cell.",
            body,
        ),
        _grid([
            ["Designation Tier", "Projected 2027 Total Ergonomic Risk Rate", "Required Plant Action"],
            ["Mandatory Workstation Redesign", "At or above 20.00 per thousand operator-hours", "Full ergonomic workstation re-engineering in 2027"],
            ["Routine Ergonomic Monitoring", "Below 20.00 per thousand operator-hours", "Standard quarterly EHS and QA surveillance"],
        ], [56, 62, 58], cell, hdr),
        Spacer(1, 3.0),
        Paragraph(
            "2.2 The review workbook must document each cell's projected 2027 musculoskeletal overexertion rate, "
            "cognitive assembly error rate, hand-arm tooling incident rate, combined total ergonomic risk rate, "
            "margin relative to the 20.00 redesign threshold, resulting designation, and primary risk channel "
            "(for redesigned cells), together with supporting reconciliation against 2024-2026 Gothenburg "
            "operating records.",
            body,
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "LPA_Ergonomic_Safety_Standard_2027.pdf"),
        story1,
        title="2027 Workstation Ergonomic Risk Accounting and Redesign Designation Standard",
        author="Maria Berglund",
        subject="Safety Standard LPA-ERG-2027",
        created=dt.datetime(2026, 12, 17, 9, 15, 0, tzinfo=CET),
        modified=dt.datetime(2026, 12, 17, 14, 42, 0, tzinfo=CET),
        header="Lindholmen Precision Assembly AB | Safety Standard LPA-ERG-2027",
        footer="Gothenburg Plant Safety & Ergonomics | 2026-12-17",
        producer="LibreOffice 24.2",
    )

    # 2. Plant Operations Charter (pure operational governance, ZERO method/schema hints!)
    story2 = [
        Paragraph("LINDHOLMEN PRECISION ASSEMBLY AB | OPERATIONS CHARTER LPA-OPS-2026", h2),
        Paragraph("Gothenburg Electromechanical Assembly Operations and Safety Record Governance", h1),
        Paragraph(
            "Issued: 2026-12-14 | Authority: Sven Eklund, Plant Operations Director | Gothenburg, Sweden",
            body,
        ),
        Spacer(1, 3.0),
        Paragraph("1. Gothenburg Assembly Cell Organization and 2024 Code Cutover", h2),
        Paragraph(
            "1.1 Lindholmen Precision Assembly AB operates seven dedicated electromechanical assembly cells at its "
            "Hisingen plant in Gothenburg, building hydraulic valve blocks, axial piston pumps, linear actuators, "
            "planetary gearboxes, torque sensor harnesses, hydraulic manifolds, and high-pressure seal presses. "
            "Assembly technicians work nominal 8-hour shifts excluding Swedish public holiday plant shutdowns.",
            body,
        ),
        Paragraph(
            "1.2 On 1 April 2024, Plant IT migrated shop-floor sensor telemetry, badge-access, safety, quality, "
            "and maintenance records from legacy sequential cell identifiers (LPA-C1 through LPA-C7) to functional "
            "equipment codes (VALV-01 through SEAL-07). Records dated prior to 1 April 2024 retain the legacy "
            "identifiers and map one-to-one to canonical cell codes.",
            body,
        ),
        _grid([
            ["Canonical Cell", "Legacy Pre-Apr-2024 Code", "Product Line", "Cell Supervisor"],
            ["VALV-01", "LPA-C1", "Hydraulic Valve Block Cell", "Sami Wallin"],
            ["PUMP-02", "LPA-C2", "Axial Piston Pump Cell", "Frida Claesson"],
            ["ACTU-03", "LPA-C3", "Linear Actuator Assembly Cell", "Anneli Torstensson"],
            ["GEAR-04", "LPA-C4", "Planetary Gearbox Cell", "Cecilia Westerlund"],
            ["SENS-05", "LPA-C5", "Torque Sensor Harness Cell", "Sami Wallin"],
            ["HYDR-06", "LPA-C6", "Manifold Sub-Assembly Cell", "Frida Claesson"],
            ["SEAL-07", "LPA-C7", "High-Pressure Seal Press Cell", "Anneli Torstensson"],
        ], [32, 34, 62, 48], cell, hdr),
        Spacer(1, 3.0),
        Paragraph("2. Workstation Biomechanical Monitoring, Qualification Registry, and Quality Logging", h2),
        Paragraph(
            "2.1 Monitored assembly workstations use waist-mounted inertial measurement sensors that log shift-level "
            "lumbar-strain index values through the shop-floor telemetry gateway. Under routine ISO instrumentation "
            "audits, a second identical-model waist-mounted sensor is worn concurrently alongside the primary unit "
            "on a subset of shifts. Reportable musculoskeletal overexertion cases occur during monitored workstation "
            "shifts and are logged against their corresponding telemetry session identifier, so historical "
            "musculoskeletal exposure is measured by monitored workstation shift hours rather than plant turnstile "
            "badge hours. Approved 2027 workstation fixture engineering changes specify scheduled lumbar-strain index "
            "shifts relative to each cell's 2026 operating baseline, taking effect on 1 January 2027 "
            "together with approved 2027 cell staffing and planned operator-hour targets.",
            body,
        ),
        Paragraph(
            "2.2 The Human Resources Training Office maintains permanent initial cell certification records issued "
            "prior to shop-floor entry. Daily shop-floor attendance is tracked separately through turnstile badge "
            "systems, and Quality Assurance logs assembly defects at end-of-line test benches.",
            body,
        ),
        Paragraph("3. Capital Ergonomics Tooling Fleet and Maintenance Record Governance", h2),
        Paragraph(
            "3.1 Under the 2027 hand-arm vibration modernization program (policy code REPLACE_ON_REMOVAL, effective "
            "1 January 2027), Plant Engineering transitions legacy pneumatic impact wrenches to zero-reaction "
            "electric shut-off DC nutrunners upon individual tool wear-out failure or overhaul removal rather "
            "than scrapping serviceable legacy tools ahead of failure.",
            body,
        ),
        Paragraph(
            "3.2 Plant Maintenance commissioned its digital Computerized Maintenance Management System (CMMS) on "
            "1 January 2024. Active pneumatic wrenches already in service on 1 January 2024 were onboarded with "
            "their accumulated service hours and cumulative fastener impact cycle counts recorded on that date. "
            "Wrenches retired prior to 1 January 2024 were closed in legacy paper maintenance binders and are not "
            "carried in the digital overhaul log.",
            body,
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "LPA_Plant_Operations_Charter_2026.pdf"),
        story2,
        title="Gothenburg Electromechanical Assembly Operations and Safety Record Governance",
        author="Sven Eklund",
        subject="Operations Charter LPA-OPS-2026",
        created=dt.datetime(2026, 12, 14, 10, 5, 0, tzinfo=CET),
        modified=dt.datetime(2026, 12, 14, 15, 28, 0, tzinfo=CET),
        header="Lindholmen Precision Assembly AB | Operations Charter LPA-OPS-2026",
        footer="Plant Operations | Gothenburg, Sweden | 2026-12-14",
        producer="LibreOffice 24.2",
    )

    # 3. Unlabelled Swedish industrial distractor PDF (Facility Energy Audit 2026)
    story3 = [
        Paragraph("LINDHOLMEN PRECISION ASSEMBLY AB | FACILITIES ENGINEERING NOTE", h2),
        Paragraph("2026 YTD Gothenburg Plant Compressed-Air, HVAC, and Lighting Energy Audit", h1),
        Paragraph(
            "Issued: 2026-12-19 | Authority: Anders Lindquist, Facilities Engineering | Gothenburg, Sweden",
            body,
        ),
        Spacer(1, 3.0),
        Paragraph(
            "Year-to-date utility metering (1 January through 15 December 2026) and Q4 ultrasonic leak surveys were "
            "completed across the North, South, and East production wings of the Hisingen facility under ISO 50001 "
            "energy management controls. Total plant electricity consumption declined by 6.4% year over year "
            "following rooftop heat-recovery damper recalibration and high-bay LED luminaire replacement.",
            body,
        ),
        Spacer(1, 2.0),
        _grid([
            ["Facility Subsystem", "2025 YTD (MWh)", "2026 YTD (MWh)", "YoY Change", "Est. Savings (kSEK)"],
            ["Compressed-Air Ring Main", "1,416", "1,332", "-5.9%", "130"],
            ["Rooftop HVAC Heat Recovery", "2,021", "1,861", "-7.9%", "248"],
            ["High-Bay LED Lighting", "657", "596", "-9.3%", "95"],
            ["Dock Heaters & Auxiliaries", "411", "427", "+3.9%", "-25"],
            ["Total Audited Utilities (YTD)", "4,505", "4,216", "-6.4%", "448"],
        ], [56, 30, 30, 26, 34], cell, hdr),
        Spacer(1, 3.0),
        Paragraph(
            "The primary compressed-air ring main (receiver COMP-RING-A) operated within the 6.8 to 7.4 bar header "
            "tolerance through 15 December 2026. Follow-up Q1 2027 ultrasonic ring-main valve inspection and "
            "condensate drain servicing remain scheduled under the standard Facilities Utilities operating budget.",
            body,
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "LPA_Facility_Energy_Audit_2026.pdf"),
        story3,
        title="2026 YTD Gothenburg Plant Compressed-Air, HVAC, and Lighting Energy Audit",
        author="Anders Lindquist",
        subject="ISO 50001 Facility Energy Audit 2026",
        created=dt.datetime(2026, 12, 19, 8, 50, 0, tzinfo=CET),
        modified=dt.datetime(2026, 12, 19, 13, 12, 0, tzinfo=CET),
        header="Lindholmen Precision Assembly AB | Facilities Engineering",
        footer="Facilities Utilities | Gothenburg, Sweden | 2026-12-19",
        producer="LibreOffice 24.2",
    )

    print("Generated 3 ag_task5 v4 PDFs via officepdf.build.")


if __name__ == "__main__":
    generate_docs(os.path.join(os.path.dirname(HERE), "target"))
