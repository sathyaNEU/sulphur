#!/usr/bin/env python3
"""task33/generator/docs.py: Generate the two governing Office/PDF documents under task33/target/:
  1) AURCC_Accreditation_Terms_FY26_27.pdf   (LibreOffice Writer PDF via officepdf.build, 2-3 pages)
  2) AURCC_Audit_Transmittal_Nov2026.docx    (operational transmittal memo via python-docx + postprocess)

Strict WHAT-only pinning (R153/R154 guard): zero estimation formulas, zero MMPP/barometry/synoptic/onset
hints, zero core.py vocabulary, zero 2027/28 figures, zero em/en dashes.
"""
import os
import sys
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import officepdf  # noqa: E402
import postprocess  # noqa: E402


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#334155")
    body_c = colors.HexColor("#1E293B")
    return {
        "kicker": ParagraphStyle(
            "Kicker", fontName="Helvetica", fontSize=8.5, leading=11,
            textColor=slate, spaceAfter=2,
        ),
        "title": ParagraphStyle(
            "Title", fontName="Helvetica", fontSize=15.5, leading=19,
            textColor=navy, spaceAfter=4,
        ),
        "subtitle": ParagraphStyle(
            "Sub", fontName="Helvetica", fontSize=9.5, leading=13,
            textColor=slate, spaceAfter=10,
        ),
        "h1": ParagraphStyle(
            "H1", fontName="Helvetica", fontSize=11.0, leading=14,
            textColor=navy, spaceBefore=9, spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "Body", fontName="Helvetica", fontSize=9.4, leading=13.2,
            textColor=body_c, spaceAfter=5,
        ),
        "cell": ParagraphStyle(
            "Cell", fontName="Helvetica", fontSize=8.4, leading=10.8,
            textColor=body_c,
        ),
        "cell_h": ParagraphStyle(
            "CellH", fontName="Helvetica-Bold", fontSize=8.4, leading=10.8,
            textColor=navy,
        ),
    }


def _build_terms_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph(
            f"<b>{WD.ORG.upper()} ({WD.ORG_SHORT})</b>",
            st["kicker"],
        ),
        Paragraph(
            "<b>Biennial ISO/IEC 17025 Class-A Solar Radiometry Accreditation Terms (2027/28 Cycle)</b>",
            st["title"],
        ),
        Paragraph(
            f"Document Ref: AURCC-ACC-2627 | Issued: 16 October 2026 | Effective: 2027/28 Observing Season | "
            f"Prepared by: {WD.PEOPLE['director']} and {WD.PEOPLE['physicist']}",
            st["subtitle"],
        ),
        Paragraph("<b>Section 1. Network Perimeter and Scope</b>", st["h1"]),
        Paragraph(
            "1.1 This document governs the biennial ISO/IEC 17025 and ISO-9060 Class-A accreditation audit "
            "for the seven high-altitude solar radiometry observatories operated by the Andean University "
            "Radiometry &amp; Calibration Consortium across Antofagasta, Atacama, and Coquimbo in northern Chile: "
            "Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench, Pampa Salar, Taltal Bluff, and Vallenar Basin.",
            st["body"],
        ),
        Paragraph(
            "1.2 Accreditation scope covers solely the three optical solar radiometry measurement subsystems "
            "defined in Sections 3 through 5: broadband pyranometers, ventilated pyrheliometer enclosures, "
            "and primary spectral irradiance trackers. Co-located non-optical geophysical monitoring series "
            "(geomagnetic fluxgate magnetometer logs and bedrock seismic microtremor surveys) fall outside "
            "optical radiometry accreditation and do not enter any observatory measurement-hour total.",
            st["body"],
        ),
        Paragraph("<b>Section 2. Certification Rule and Archive Conformance</b>", st["h1"]),
        Paragraph(
            "2.1 For every observatory, total expected 2027/28 annual out-of-tolerance measurement burden is "
            "defined as the simple unweighted sum of the three disjoint subsystem expectations: "
            "E_total = E_pyranometer + E_enclosure + E_spectral (measured in hours per year). "
            "An observatory with E_total greater than or equal to 420.0 hours per year requires mandatory "
            "Class-A certification suspension (status SUSPEND) for the 2027/28 observing season. "
            "An observatory strictly below 420.0 hours per year retains active Class-A certification "
            "(status CERTIFY). If every observatory sits below 420.0 hours per year, zero observatories are suspended.",
            st["body"],
        ),
        Paragraph(
            "2.2 The reference historical archive spans five complete standardized 365-day calendar years "
            "from 1 January 2022 through 31 December 2026 (1,825 non-leap calendar days, excluding 29 February 2024). "
            "Prior to estimation, all logger exports must be conformed by removing exact duplicate upload retry "
            "batches on natural record identifiers, normalizing mixed ISO-8601 (YYYY-MM-DD) and Chilean "
            "(DD-MM-YYYY) dates, standardizing mixed pressure units to kilopascals (1 kPa = 10 hPa), and "
            "preserving enclosure-level continuity across optical mount replacements logged in "
            "instrument_mount_history.csv.",
            st["body"],
        ),
        Paragraph("<b>Section 3. Broadband Pyranometer Availability (E_pyranometer)</b>", st["h1"]),
        Paragraph(
            "3.1 E_pyranometer is each observatory's expected 2027/28 annual daylight operating hours spent "
            "outside ISO-9060 Class-A calibration tolerance. It is defined as the observatory's true long-run "
            "fraction of daylight operating hours spent in OUT_OF_TOLERANCE status multiplied by "
            "its scheduled 2027/28 annual daylight observing hours listed in solar_observing_calendar.csv.",
            st["body"],
        ),
        Paragraph(
            "3.2 Historical verification records in pyranometer_check_events.csv record inspection outcomes "
            "(IN_TOLERANCE or OUT_OF_TOLERANCE) against each station's continuous cumulative daylight "
            "operating-hour logger clock across the 2022 to 2026 historical window.",
            st["body"],
        ),
        Paragraph("<b>Section 4. Ventilated Pyrheliometer Enclosure Thermal Drift (E_enclosure)</b>", st["h1"]),
        Paragraph(
            "4.1 E_enclosure is each observatory's expected 2027/28 annual thermal-drift out-of-tolerance "
            "hours summed across all four calendar quarters (Q1 through Q4) and across the twenty active "
            "pyrheliometer enclosures scheduled for that observatory in purge_operating_roster.csv.",
            st["body"],
        ),
        Paragraph(
            "4.2 Each active enclosure is evaluated under its scheduled 2027/28 purge-flow adjustment, "
            "its scheduled 2027/28 housing age (starting at the scheduled Q1 age and advancing by 0.25 years "
            "in each subsequent quarter Q2, Q3, and Q4), and the observatory's five-year (2022 to 2026) "
            "quarterly mean ambient temperature and atmospheric dust climatology computed from "
            "enclosure_drift_quarterly.csv.",
            st["body"],
        ),
        Paragraph("<b>Section 5. Primary Spectral-Tracker Fault Hours (E_spectral)</b>", st["h1"]),
        Paragraph(
            "5.1 E_spectral is each observatory's expected 2027/28 annual primary spectral-tracker fault hours "
            "originating at that observatory, equal to its annual average 2022 to 2026 originated fault hours "
            "multiplied by its scheduled 2027/28 clear-sky spectral monitoring duty ratio in "
            "spectral_duty_schedule.csv.",
            st["body"],
        ),
        Paragraph(
            "5.2 The consortium spectral alert system records uniform 15.0 W/m^2 threshold crossings in "
            "spectral_alert_events.csv grouped under unique episode identifiers. Every logged episode in "
            "spectral_alert_events.csv (whether recorded at one observatory or across multiple observatories) "
            "carries one fixed episode duration in hours that must be attributed strictly once to the single "
            "observatory where that fault episode physically originated; multi-observatory alert rows sharing "
            "the same episode identifier are never double-counted across observatories.",
            st["body"],
        ),
        KeepTogether([
            Paragraph("<b>Section 6. Empirical Consistency and Audit Deliverables</b>", st["h1"]),
            Paragraph(
                "6.1 Under ISO/IEC 17025 metrology review, estimation methods for all three subsystems are not "
                "prescribed by these terms; any statistically sound estimator that remains empirically consistent "
                "with the complete 2022 to 2026 observational archives satisfies accreditation review. Archival "
                "logger totals published in observatory_network_bulletin.csv summarize raw historical exports "
                "only and are not 2027/28 accreditation estimates.",
                st["body"],
            ),
        ]),
        Paragraph(
            "6.2 The audit submission consists of three consistent work products carrying one reconciled set "
            "of unrounded calculations: (a) a seven-row CSV registry table listing each observatory's expected "
            "2027/28 subsystem hours, combined annual total, and Class-A status (SUSPEND or CERTIFY); (b) an "
            "Excel metrology verification workbook opening on the certification summary with live formulas "
            "linking to subsystem calculation tabs and archive diagnostics; and (c) a concise PowerPoint "
            "briefing deck for the lead auditor stating the suspension count, named observatories, and "
            "subsystem burden drivers.",
            st["body"],
        ),
        Spacer(1, 6),
    ]

    # Compact alphabetical observatory perimeter reference table (dark navy headers on white above officepdf rule)
    tbl_data = [[
        Paragraph("<b>Observatory</b>", st["cell_h"]),
        Paragraph("<b>Region</b>", st["cell_h"]),
        Paragraph("<b>Elevation (m)</b>", st["cell_h"]),
        Paragraph("<b>Scheduled 2027/28 Daylight (h)</b>", st["cell_h"]),
        Paragraph("<b>Active Enclosures</b>", st["cell_h"]),
        Paragraph("<b>2027/28 Spectral Duty</b>", st["cell_h"]),
    ]]
    for i, obs in enumerate(WD.OBSERVATORIES):
        m = WD.OBS_META[obs]
        tbl_data.append([
            Paragraph(obs, st["cell"]),
            Paragraph(m["region"], st["cell"]),
            Paragraph(f"{m['elevation_m']:,}", st["cell"]),
            Paragraph(f"{WD.S1_H_2027[i]:,.1f}", st["cell"]),
            Paragraph(str(WD.N_ENC_ACTIVE), st["cell"]),
            Paragraph(f"{WD.S3_DUTY_2027[i]:.2f}", st["cell"]),
        ])
    t = Table(tbl_data, colWidths=[106, 72, 66, 100, 68, 76])
    story.append(KeepTogether([
        Paragraph("<b>Table 1. AURCC Network Observatory Perimeter and 2027/28 Operating Schedule</b>", st["body"]),
        t,
    ]))

    pdf_path = os.path.join(out_dir, WD.TARGET_FILES["terms_pdf"])
    dt_stamp = WD.TARGET_MTIMES[WD.TARGET_FILES["terms_pdf"]]
    officepdf.build(
        path=pdf_path,
        story=story,
        title="AURCC Biennial ISO/IEC 17025 Class-A Solar Radiometry Accreditation Terms (2027/28 Cycle)",
        author=WD.PEOPLE["director"],
        subject="ISO/IEC 17025 and ISO-9060 Class-A Radiometry Accreditation Terms",
        footer="Andean University Radiometry & Calibration Consortium (AURCC) | AURCC-ACC-2627",
        created=dt_stamp,
        modified=dt_stamp,
        producer="LibreOffice 24.8",
    )
    return pdf_path


def _build_transmittal_docx(out_dir):
    doc = Document()
    doc.styles["Normal"].font.name = "Times New Roman"
    doc.styles["Normal"].font.size = Pt(10)
    for sec in doc.sections:
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.95)
        sec.right_margin = Inches(0.95)

    h = doc.add_paragraph()
    r = h.add_run(f"{WD.ORG} ({WD.ORG_SHORT})")
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

    sub = doc.add_paragraph()
    rs = sub.add_run("Audit Cycle Transmittal Note: 2027/28 Class-A Accreditation Review")
    rs.bold = True
    rs.font.name = "Times New Roman"
    rs.font.size = Pt(11)
    rs.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    meta_lines = [
        "Date: 18 November 2026",
        f"From: {WD.PEOPLE['coordinator']}, Operations Coordination Office",
        f"To: {WD.PEOPLE['auditor']} (Lead Accreditation Auditor) and {WD.PEOPLE['engineer']} (Network Metrology Engineering)",
        f"Copy: {WD.PEOPLE['director']}, {WD.PEOPLE['physicist']}",
        "Subject: Schedule for 2022 to 2026 Archive Freeze and 2027/28 Observatory Accreditation Submission",
    ]
    for line in meta_lines:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        rr = p.add_run(line)
        rr.font.name = "Times New Roman"
        rr.font.size = Pt(9.8)

    body_paras = [
        (
            "Following publication of AURCC-ACC-2627 on 16 October 2026, all seven northern Chilean "
            "observatory stations will freeze their five-year operational telemetry archives after the "
            "31 December 2026 close. Final CSV exports from the station data loggers, building SCADA "
            "monitoring system, and central spectral alert database will be posted to the audit staging "
            "folder between 4 January and 12 January 2027, alongside the already-approved 2027/28 "
            "observing calendars, active enclosure rosters, and clear-sky duty schedules."
        ),
        (
            "Routine observatory server exports include all standard station telemetry tables collected "
            "on our Antofagasta, Atacama, and Coquimbo pads during the 2022 to 2026 window, including "
            "co-located geophysical station records archived on the shared university data bus. Station "
            "telemetry loggers occasionally re-transmit quarterly or monthly upload batches following "
            "satellite link interruptions, and older Chilean campus SCADA terminals export dates in "
            "DD-MM-YYYY format and pressures in hectopascals; conform all raw exports in accordance "
            "with Section 2.2 of AURCC-ACC-2627."
        ),
        (
            "The consortium accreditation committee convenes on 21 January 2027 to ratify Class-A "
            "certification status for the 2027/28 observing season. Please submit the registry CSV, "
            "metrology verification workbook, and auditor briefing slides no later than 14 January 2027 "
            "so that any required suspension notices can be issued to site directors prior to winter "
            "maintenance scheduling."
        ),
    ]
    for txt in body_paras:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(4)
        rr = p.add_run(txt)
        rr.font.name = "Times New Roman"
        rr.font.size = Pt(10.0)

    docx_path = os.path.join(out_dir, WD.TARGET_FILES["transmittal_docx"])
    doc.save(docx_path)
    stamp = WD.TARGET_MTIMES[WD.TARGET_FILES["transmittal_docx"]].strftime("%Y-%m-%dT%H:%M:00Z")
    postprocess.normalize_docx(
        docx_path,
        creator=WD.PEOPLE["coordinator"],
        last_by=WD.PEOPLE["coordinator"],
        created=stamp,
        modified=stamp,
        revision=3,
        total_time=42,
        seed=WD.SEED + 11,
        title="AURCC 2027/28 Class-A Accreditation Audit Transmittal Note",
        company=WD.ORG,
    )
    return docx_path


def build_docs(out_dir=WD.TARGET_DIR):
    os.makedirs(out_dir, exist_ok=True)
    p1 = _build_terms_pdf(out_dir)
    p2 = _build_transmittal_docx(out_dir)
    return {"terms_pdf": p1, "transmittal_docx": p2}


if __name__ == "__main__":
    res = build_docs()
    for k, v in res.items():
        print(f"  {k}: {v} ({os.path.getsize(v):,} B)")
