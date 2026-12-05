#!/usr/bin/env python3
"""Generate authentic Maryland specialty pharmacy PDFs for ag_task8/target/ via officepdf.py (LibreOffice 24.2, Pass 3).

Pass 3 updates:
  - Tier hurdles updated to 76.0% (Star Bonus) / 62.0% (Standard Network) / < 62.0% (Remediation).
  - Circular Sec 1.1 aligns to 2025-2026 initiated chronic specialty cohort.
  - Circular Sec 1.2(b) defines business metric cleanly without filter-coaching parenthetical.
  - Circular Sec 1.2(c) clarifies network-wide manual-refill benchmark (removes 'community-pickup' denominator ambiguity).
  - Systems Note expanded into an authentic 2-page Pharmacy Informatics & Operations Release Note covering full platform
    operations (SFTP schedules, formulary maintenance, ADT codes, CRM ticketing, reference lab HL7 feeds, cold-chain ops)
    including hospital admission/ED feeds in the April 1, 2026 cutover.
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
EST = dt.timezone(dt.timedelta(hours=-5))


def _styles(compact=False):
    ss = getSampleStyleSheet()
    if compact:
        body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=8.4, leading=10.8, spaceAfter=3.0)
        h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=11.4, leading=13.8, spaceAfter=2.2)
        h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=9.2, leading=11.4,
                            spaceBefore=4.5, spaceAfter=1.8, keepWithNext=1)
        cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=7.9, leading=9.8)
        hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=7.9, leading=9.8)
    else:
        body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.2, leading=12.4, spaceAfter=4.5)
        h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=12.2, leading=15.0, spaceAfter=3.5)
        h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.0, leading=12.8,
                            spaceBefore=7.0, spaceAfter=2.5, keepWithNext=1)
        cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.3, leading=10.2)
        hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.3, leading=10.2)
    return body, h1, h2, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if r_i == 0 else cell) for c in r] for r_i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA0AB")),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EDF1F7")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def generate_docs():
    os.makedirs(TARGET_DIR, exist_ok=True)
    body, h1, h2, cell, hdr = _styles(compact=True)

    # 1. Governing Circular: chesapeake_2027_star_rating_circular.pdf
    story1 = [
        Paragraph("CHESAPEAKE SPECIALTY PHARMACY NETWORK | QUALITY CIRCULAR CSPN-2027-02", h2),
        Paragraph("2027 Payer Specialty Star-Rating Audit: Twelve-Month Persistence Standards", h1),
        Paragraph("Issued: 2027-01-21 | From: Michael Santos, VP Clinical Pharmacy Quality &amp; Stacey Clark, Director of Adherence Outcomes", body),
        Spacer(1, 2.5),
        Paragraph("1. Audit Scope and Clinical Persistence Accounting Basis", h2),
        Paragraph(
            "1.1 For the 2027 Payer Specialty Star-Rating review, all seven Chesapeake Specialty Pharmacy Network hubs "
            "(BALT-CEN, ANNA-BAY, FRED-VAL, COLU-COR, SALI-SHR, HAGE-WST, and ROCK-MET) are evaluated on their true "
            "twelve-month biologically confirmed chronic therapy persistence rate, expressed as a percentage of each hub's "
            "2025-2026 initiated chronic specialty cohort under ACTIVE 2027 payer schedule terms in ndc_dosing_payer_schedule.xlsx.", body),
        Paragraph(
            "1.2 Under Payer Quality Audit Standard CSPN-2027-02, each hub's true twelve-month biologically confirmed "
            "persistence rate equals the additive clinical persistence identity: (a) Continuous Therapy Supply Rate, "
            "the percentage of initiated patients whose physical daily therapy supply on hand across outpatient dispense "
            "fills, outpatient EHR prescribed daily dose updates, and acute inpatient hospital stays never incurs a physical "
            "supply gap of 60 consecutive days or longer; plus (b) Post-Gap Re-Initiation Recovery Rate, the expected "
            "percentage of initiated patients who incur an actual 60-day physical supply interruption and successfully "
            "re-initiate chronic therapy within 180 days; minus (c) Twelve-Month Automated-Refill Non-Consumption Deduction, "
            "applied strictly to continuously supplied enrolled auto-refill patients, defined as each hub's excess "
            "automated-refill non-consumption share at consecutive fill 12 relative to the network-wide manual-refill "
            "therapeutic trough confirmation benchmark: max(0, 1 - P(therapeutic | auto-refill, fill 12) / P(therapeutic | manual)).", body),
        KeepTogether([
            Paragraph("1.3 Hubs are classified independently against Payer Star-Rating hurdles using inclusive lower bounds:", body),
            _grid([
                ["2027 Star-Rating Tier", "True 12-Month Persistence Rate", "Payer Network Contracting Action"],
                ["Star Bonus Eligible", "76.0% or higher", "Qualifies for annual specialty quality bonus pool"],
                ["Standard Network Tier", "62.0% to under 76.0%", "Retains standard specialty dispensing fee schedule"],
                ["Remediation Required", "Below 62.0%", "Enters formal clinical quality corrective action plan"],
            ], [46, 52, 72], cell, hdr),
        ]),
        Spacer(1, 3.0),
        Paragraph("2. Reporting Conventions and Audit Deliverables", h2),
        Paragraph(
            "2.1 Evaluations use ACTIVE 2027 payer and NDC schedule terms rather than preliminary fall drafts. For audit "
            "committee reporting, the mail-order versus Salisbury Shore non-consumption spread is defined as the unweighted "
            "mean twelve-month non-consumption deduction of the two highest-volume mail-order hubs (ROCK-MET and BALT-CEN) "
            "minus Salisbury Shore (SALI-SHR). Star Bonus and Standard tier summaries report unweighted hub means, while the "
            "full-network persistence rate is patient-weighted across all initiated patients.", body),
        Paragraph(
            "2.2 Clinical Analytics will submit three matched audit deliverables: a CSV hub persistence summary "
            "(chesapeake_persistence_funnel_2027.csv), an executive briefing deck (chesapeake_adherence_briefing_2027.pptx), "
            "and an Excel reconciliation workbook (chesapeake_adherence_reconciliation_2027.xlsx) setting out each hub's "
            "persistence decomposition, uncertainty range, and tier assignment, the Star Bonus and Standard group averages, "
            "full-network persistence rate and persistent patient count, Annapolis Bay's continuous-supply rate, Frederick "
            "Valley's post-gap recovery rate, and the mail-order versus Salisbury Shore non-consumption spread.", body),
    ]
    officepdf.build(
        os.path.join(TARGET_DIR, "chesapeake_2027_star_rating_circular.pdf"),
        story1,
        title="Chesapeake 2027 Specialty Star-Rating Persistence Circular",
        author="Michael Santos",
        subject="Circular CSPN-2027-02 Clinical Persistence Definitions",
        created=dt.datetime(2027, 1, 20, 10, 15, 0, tzinfo=EST),
        modified=dt.datetime(2027, 1, 21, 9, 24, 18, tzinfo=EST),
        header="Chesapeake Specialty Pharmacy Network | Circular CSPN-2027-02",
        footer="Issued 2027-01-21 | Clinical Pharmacy Quality & Outcomes",
        producer="LibreOffice 24.2",
    )

    # 2. Authentic 2-page Operational Systems Release Note: specialty_dispensing_systems_note.pdf
    b2, h1_2, h2_2, c2, hd2 = _styles(compact=False)
    story2 = [
        Paragraph("CHESAPEAKE SPECIALTY PHARMACY NETWORK | PHARMACY INFORMATICS &amp; OPERATIONS", h2_2),
        Paragraph("Dispensing Platform v5.0 Cutover &amp; Clinical Data Feed Reference (PN-2027-01)", h1_2),
        Paragraph("Prepared by: Sharon Young, Director of Pharmacy Informatics &amp; John Ferguson, Clinical Lab Liaison | Date: 2027-01-17", b2),
        Spacer(1, 3.0),
        Paragraph("1. April 2026 Platform v5.0 Migration and Batch Feed Architecture", h2_2),
        Paragraph(
            "On April 1, 2026, Chesapeake completed its cutover from the legacy regional dispensing core (RxCore v4.2) to "
            "the unified Chesapeake Specialty Platform v5.0 across all seven Maryland fulfillment locations. Prior to the "
            "cutover date, overnight SFTP extracts for pharmacy dispense claims, specialist EHR interfaces, hospital "
            "admission/discharge/transfer (ADT) feeds, outreach CRM logs, and partner laboratory feeds carried legacy "
            "Maryland site identifiers (MD-BC1 through MD-RM7) and US month/day/year date strings. Post-cutover extracts "
            "standardize on canonical network hub identifiers documented in hub_code_crosswalk.csv and ISO-8601 dates. "
            "Overnight warehouse snapshots execute at 02:15 EST with a 36-month HIPAA-compliant retention horizon and "
            "automated SHA-256 reconciliation checks between central billing and site fulfillment ledgers.", b2),
        Paragraph(
            "Cold-chain stability packaging, electronic prior-authorization (ePA) renewals, and manufacturer copay-card "
            "routing moved to the v5.0 orchestration queue without downtime. Annual payer formulary and dispensing-fee "
            "workbooks publish preliminary fall planning rows alongside ratified January schedules so contracting teams "
            "can archive negotiation baselines within the same workbook.", b2),
        Paragraph("2. Specialty Formulary Packaging, EHR Orders, and Hospital ADT Interfaces", h2_2),
        Paragraph(
            "Oral chronic specialty therapies on the 2025-2026 formulary are stocked in fixed manufacturer bottles "
            "(60-unit and 120-unit configurations detailed in ndc_dosing_payer_schedule.xlsx) and adjudicated to payers on "
            "a standard 30-day billed supply convention. Outpatient treating specialists document initiation, maintenance, "
            "and tolerability or efficacy daily-dose modifications directly in the affiliated EHR interface; those clinical "
            "prescribing changes do not retroactively alter adjudicated pharmacy claim headers.", b2),
        Paragraph(
            "Maryland hospital health information exchange (CRISP) ADT interfaces transmit two acute encounter categories "
            "to pharmacy informatics: multi-day inpatient ward admissions (INPATIENT_WARD, during which hospital inpatient "
            "pharmacies furnish chronic specialty doses from inpatient stock) and same-day emergency department observation "
            "encounters (ED_OBSERVATION, recorded with zero inpatient days, during which patients remain on home supply "
            "upon discharge). Standard facility transfer codes, attending service lines, and discharge disposition audits "
            "are archived separately in the clinical quality repository.", b2),
        KeepTogether([
            Paragraph("Table 1. Core Operational Interfaces Cut Over on April 1, 2026", b2),
            _grid([
                ["Feed Stream", "Source System", "Export Cadence", "Operational Notes"],
                ["Dispense Claims", "RxCore v4.2 / v5.0", "Nightly 02:15 EST", "Adjudicated 30-day bottle fills & refill channel"],
                ["Specialist EHR", "Maryland Oncology/Imm EHR", "Daily HL7 ADT/RDE", "Initiation, titration, and routine follow-up orders"],
                ["Hospital ADT", "CRISP Regional HIE", "Real-time / Daily", "INPATIENT_WARD stays vs 0-day ED_OBSERVATION"],
                ["Outreach CRM", "CareNav Case Queue", "Nightly 03:00 EST", "Billed-interval tickets & clinic navigator outreach"],
                ["Reference Labs", "Chesapeake BioLab HL7", "Daily 06:00 EST", "ROUTINE_MONITORING & GAP_WORKUP trough assays"],
            ], [30, 40, 32, 68], c2, hd2),
        ]),
        Spacer(1, 4.0),
        Paragraph("3. Nurse-Navigator Outreach Queue, Auto-Refill Logistics, and Reference Lab Feeds", h2_2),
        Paragraph(
            "The CareNav nurse-navigator outreach queue records two ticket triggers (ticket_trigger) through December 31, 2026: "
            "automated claims-engine alerts (CLAIMS_60D_GAP), which connect directly to the pharmacy claims adjudication engine "
            "rather than to hospital ADT or specialist EHR prescribing tables and open on the exact date billed 30-day supply "
            "crosses a nominal 60-day interval, and clinic-referred follow-ups (CLINIC_REFERRAL) logged by specialist clinic "
            "staff during chart or refill reviews. Navigators record outbound call dates and whether a subsequent dispense fill "
            "occurred during the active monitoring window. Mail-order auto-refill enrollment status, enrollment dates, "
            "claims-engine refill streak counters, and carrier return-to-stock (RTS) exceptions on shipped mail-order parcels "
            "reside in the separate JSON logistics extract maintained by central fulfillment operations.", b2),
        Paragraph(
            "Partner reference laboratories transmit validated LC-MS/MS plasma drug-trough assays (cutoff 10.0 ng/mL, "
            "median turnaround 26 hours, inter-assay CV under 4.2%) tagged by ordering context: scheduled clinic panels "
            "(ROUTINE_MONITORING) and ad-hoc clinical workup draws ordered during apparent refill interruptions "
            "(GAP_WORKUP). Patients with multiple therapeutic draws during the calendar year are logged on distinct "
            "specimen collection dates linked to their active dispense sequence.", b2),
    ]
    officepdf.build(
        os.path.join(TARGET_DIR, "specialty_dispensing_systems_note.pdf"),
        story2,
        title="Chesapeake Specialty Dispensing Platform v5.0 Reference Note",
        author="Sharon Young",
        subject="Platform v5.0 Cutover, Formulary Feeds, Hospital ADT, Outreach CRM, and Lab Interfaces",
        created=dt.datetime(2027, 1, 16, 13, 10, 0, tzinfo=EST),
        modified=dt.datetime(2027, 1, 17, 15, 42, 10, tzinfo=EST),
        header="Chesapeake Specialty Pharmacy Network | Note PN-2027-01",
        footer="Pharmacy Informatics & Clinical Operations | 2027-01-17",
        producer="LibreOffice 24.2",
    )

    # 3. Distractor PDF: clinic_waiting_room_survey_2026.pdf
    story3 = [
        Paragraph("CHESAPEAKE SPECIALTY PHARMACY NETWORK | PATIENT EXPERIENCE OFFICE", h2_2),
        Paragraph("2026 Specialty Clinic Waiting-Room Experience Survey", h1_2),
        Paragraph("Prepared by: Carlos Gill, Facilities Operations Manager &amp; Blake Garcia, Patient Experience Coordinator | Date: 2027-01-14", b2),
        Spacer(1, 3.0),
        Paragraph("1. Lobby Comfort and Check-In Feedback", h2_2),
        Paragraph(
            "Across 2,410 voluntary lobby kiosk cards collected across our seven Maryland specialty pharmacy locations in "
            "2026, 91.4% of respondents rated check-in friendliness as good or excellent, 87.2% rated waiting-room seating "
            "comfort favorably, and 84.6% rated parking convenience favorably. Average walk-in check-in wait time declined "
            "from 7.8 minutes in Q1 to 6.1 minutes in Q4 following lobby tablet upgrades.", b2),
        Paragraph("2. 2027 Lobby Refurbishment Plans", h2_2),
        Paragraph(
            "Facilities teams will refresh consultation-booth acoustic panels across regional pickup clinics in Q2 2027 "
            "and add complimentary phone-charging stations across all seven waiting rooms.", b2),
    ]
    officepdf.build(
        os.path.join(TARGET_DIR, "clinic_waiting_room_survey_2026.pdf"),
        story3,
        title="Chesapeake Pharmacy Clinics 2026 Waiting-Room Survey",
        author="Carlos Gill",
        subject="2026 Patient Lobby Experience Summary",
        created=dt.datetime(2027, 1, 12, 11, 20, 0, tzinfo=EST),
        modified=dt.datetime(2027, 1, 14, 14, 18, 30, tzinfo=EST),
        header="Chesapeake Specialty Pharmacy Network | Patient Experience",
        footer="Waiting-Room Survey Summary | 2027-01-14",
        producer="LibreOffice 24.2",
    )
    print("Generated 3 ag_task8 Pass 3 PDFs via officepdf.py.")


if __name__ == "__main__":
    generate_docs()
