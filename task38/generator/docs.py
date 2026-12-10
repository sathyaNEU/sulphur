#!/usr/bin/env python3
"""task38/generator/docs.py: Generate Kattegat PayRail A/S governing supervisory standard
KPR_AML_2027_supervisory_standard.pdf via officepdf.build (LibreOffice Writer export).

Pins EVERY WHAT convention once in crisp Danish banking regulatory prose and NEVER hints
at any statistical method (zero capture-recapture, freeze bias, competing risks, Weibull,
hazards, MMPP, length-biased sampling, or announcement phrases). Zero em dashes.
"""
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(os.path.dirname(HERE)),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import officepdf as O  # noqa: E402
import world as WD     # noqa: E402

F = WD.FILES
ORG = WD.ORG
PEOPLE = WD.PEOPLE

# Exact literal pins verified by checks.py and verify.py (declarative banking standard prose, zero ANNOUNCE triggers)
LITERAL = {
    "asof": (
        "Section 1.2 Reporting Cut-Off and Archive Period. The 2027 cutover audit assessment rests "
        "on closed clearing books as of 31 December 2026, covering historical records through "
        "31 December 2026 inclusive across the full commercial clearing archive."
    ),
    "scope": (
        "Section 1.3 Perimeter and Hub Scope. The examination perimeter covers Kattegat PayRail's "
        "seven commercial instant-rail regional clearing hubs (AAL-NRD, AAR-OST, CPH-MTR, ESB-VST, "
        "KOL-SYD, ODE-FYN, and ROS-SJL). Internal treasury nostro accounts (INTERNAL_TREASURY_NOSTRO), "
        "legacy custody sandboxes (LEGACY_CUSTODY_SANDBOX), retail card issuance fee ledgers, and "
        "branch ATM cash logistics sit outside the instant-rail audit perimeter."
    ),
    "crosswalk": (
        "Section 1.4 Regional Hub Identifier Continuity. Clearing records generated prior to the "
        "1 January 2025 platform unification carry legacy regional identifiers (DK-NJL-01 through "
        "DK-SJL-07) corresponding one-to-one with canonical hub codes in the hub code crosswalk."
    ),
    "dedup": (
        "Section 1.5 Record Uniqueness. Each unique structuring alert episode (episode_ref), "
        "push-payment dispute case (case_id), and perpetual-KYC wallet review (review_id) enters "
        "the audit record once; automated retransmission duplicates carry the same primary key."
    ),
    "decision_rule": (
        "Section 2.1 Examination Capacity Cap and Ranking Basis. Under Group Internal Audit's 2027 "
        "cutover assurance schedule, fixed onsite audit capacity accommodates exactly three "
        "regional clearing hubs (or none if projected exposure is zero across all hubs). Hubs are "
        "ranked in descending order of projected 2027 total unmitigated illicit exposure in basis "
        "points (bps) of approved 2027 cleared DKK volume (1 bps equals 0.01 percent, or DKK "
        "100,000 per DKK 1 billion cleared). Projected total exposure is the sum of three mutually "
        "disjoint channel rates: Channel 1 cross-border structuring leakage (bps), Channel 2 "
        "post-sunset APP/BEC push-payment fraud loss (bps), and Channel 3 active perpetual-KYC "
        "mule-wallet illicit flow (bps). In the event of an exact bps tie, higher projected 2027 "
        "gross DKK illicit exposure takes priority. Ranking uses unrounded totals."
    ),
    "plan_version": (
        "Section 2.2 Approved 2027 Clearing Plan Supersession. Binding 2027 cleared DKK volumes, "
        "planned push-payment dispute counts, active monitored wallet counts, and 2027 statutory "
        "close-freeze dates effective at the 1 January 2027 cutover are those marked APPROVED_2027 "
        "in the 2027 planning workbook; earlier DRAFT_2026 rows are superseded."
    ),
    "ch1": (
        "Section 3.1 Channel 1: Cross-Border Structuring Leakage (bps). Channel 1 measures "
        "projected 2027 gross DKK value of all cross-border structuring episodes (confirmed "
        "illicit split-transfer chains, excluding cleared benign commercial alerts) occurring "
        "across calendar year 2027 under the approved 2027 operating schedule, divided by "
        "approved 2027 cleared DKK volume and scaled by 10,000. Confirmed structuring activity "
        "is observed across two post-clearing channels: Kattegat's automated "
        "transaction-monitoring alerts (CONFIRMED_AML_STRUCTURING) and external counterparty "
        "or Hvidvasksekretariatet Section 26 inquiries."
    ),
    "ch2": (
        "Section 3.2 Channel 2: Post-Sunset APP/BEC Push-Payment Fraud Loss (bps). Channel 2 "
        "measures projected 2027 gross DKK confirmed push-payment fraud loss across approved "
        "2027 planned dispute volumes (case-level fraud probability multiplied by hub mean "
        "confirmed fraud ticket DKK), divided by approved 2027 cleared DKK volume and scaled by "
        "10,000, evaluated within the standard 120-business-day adjudication horizon. From 2023 "
        "through 2026, Kattegat participated in the Temporary Bilateral Clawback Pilot "
        "(PILOT_BILATERAL_CLAWBACK), which terminated permanently on 31 December 2026. Under "
        "that pilot, interbank bilateral recalls reversed eligible transfers on settlement-window "
        "timing prior to full forensic fraud adjudication; beginning 1 January 2027, no bilateral "
        "clawback mechanism exists and every dispute proceeds to commercial clearing or confirmed "
        "fraud adjudication. The closed 2023 to 2026 dispute archive covers matured cohorts opened "
        "through 8 July 2026 that completed their 120-business-day horizon by 31 December 2026."
    ),
    "ch3": (
        "Section 3.3 Channel 3: Perpetual-KYC Active Mule-Wallet Illicit Flow (bps). Channel 3 "
        "measures projected 2027 gross DKK illicit flow across approved 2027 planned active "
        "monitored wallets, defined as planned active wallets multiplied by each hub's continuous "
        "active time share in the ILLICIT_MULE state and mean verified annualized illicit flow "
        "per active mule wallet-year, divided by approved 2027 cleared DKK volume and scaled by "
        "10,000. The historical 2024 to 2026 continuous surveillance panel comprises all accounts "
        "carrying status ACTIVE_2024_2026 in the monitored wallet roster; accounts with status "
        "CLOSED_PRE_2024 had no active monitoring exposure during 2024 to 2026. Perpetual-KYC "
        "wallet reviews are recorded under Kattegat's ongoing commercial monitoring framework."
    ),
    "accuracy": (
        "Section 4.1 Estimation Precision Standard. Audit triage submissions employ estimates as "
        "accurate as the historical clearing record supports across all three channels, grounded "
        "in verifiable checks against the closed 2023 to 2026 archives."
    ),
}


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.2, leading=12.8, spaceAfter=5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=13.0, leading=16.0, spaceAfter=4)
    h2 = ParagraphStyle(
        "h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.2, leading=13.2,
        spaceBefore=8, spaceAfter=3, keepWithNext=1,
    )
    meta = ParagraphStyle("meta", parent=ss["Normal"], fontName="Helvetica", fontSize=8.5, leading=11.2, spaceAfter=3)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.3, leading=10.5)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.3, leading=10.5)
    return body, h1, h2, meta, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF5")),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#9AA5B1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def write_all(target_dir):
    body, h1, h2, meta, cell, hdr = _styles()
    story = [
        Paragraph(f"{ORG} | Internal Audit Examination Standard {WD.STANDARD_ID}", h1),
        Paragraph(
            f"<b>Issuing Office:</b> Group Internal Audit and Financial Crime Assurance, Copenhagen<br/>"
            f"<b>Authors:</b> {PEOPLE['mlro']} (Money Laundering Reporting Officer) and "
            f"{PEOPLE['head_compliance']} (Head of Internal Audit and Compliance)<br/>"
            f"<b>Deciding Forum:</b> {WD.REGULATOR} (2027 Operating Cutover Assurance Program)<br/>"
            f"<b>Effective Date:</b> 14 November 2026 | <b>Assessment Close:</b> 31 December 2026 | <b>Status:</b> Binding",
            meta,
        ),
        Spacer(1, 5),
        Paragraph("1. Cutover Assurance Mandate, Reporting Cut-Off, and Perimeter", h2),
        Paragraph(
            "Section 1.1 Purpose. This standard governs Kattegat PayRail A/S's Q1 2027 Group "
            "Internal Audit Anti-Money Laundering and Payment-Fraud Examination Triage following "
            "the 1 January 2027 clearing operating cutover. It sets out the binding hub perimeter, "
            "exposure definitions, planning-schedule precedence, and onsite examination allocation "
            "rule applied to Kattegat's Danish instant account-to-account clearing rails.",
            body,
        ),
        Paragraph(LITERAL["asof"], body),
        Paragraph(LITERAL["scope"], body),
        Paragraph(LITERAL["crosswalk"], body),
        Paragraph(LITERAL["dedup"], body),
        Paragraph("2. Examination Allocation Rule and 2027 Planning Precedence", h2),
        Paragraph(LITERAL["decision_rule"], body),
        Paragraph(LITERAL["plan_version"], body),
        KeepTogether([
            Paragraph("Table 1. Summary of KPR-AML-2027 Audit Channels and Operational Scope", meta),
            _grid(
                [
                    ["Channel", "Exposure Quantity (bps of 2027 Cleared DKK)", "2027 Structural Basis", "Archive Horizon"],
                    ["Channel 1", "Cross-border structuring leakage (confirmed split-transfer chains)", "Approved 2027 operating schedule", "2024 to 2026 closed"],
                    ["Channel 2", "Post-sunset APP/BEC push-payment fraud loss (120-business-day horizon)", "Post-termination of Temporary Bilateral Clawback Pilot (ended 31 Dec 2026)", "2023 to 2026 matured"],
                    ["Channel 3", "Active perpetual-KYC mule-wallet illicit flow (time-in-state occupancy)", "Approved 2027 planned active monitored wallets per regional hub", "2024 to 2026 active panel"],
                ],
                [24, 62, 56, 30],
                cell,
                hdr,
            ),
        ]),
        Paragraph("3. Channel Exposure Definitions and Operational Records", h2),
        Paragraph(LITERAL["ch1"], body),
        Paragraph(LITERAL["ch2"], body),
        Paragraph(LITERAL["ch3"], body),
        Paragraph("4. Estimation Precision, Review Package, and Governance", h2),
        Paragraph(LITERAL["accuracy"], body),
        Paragraph(
            "Section 4.2 Review Package Contents. The Q1 2027 Group Internal Audit cutover review "
            "comprises three coordinated deliverables: (a) a hub-level triage CSV table carrying "
            "each hub's three channel rates (bps), total projected exposure (bps), rank, and "
            "examination status (MANDATORY_ONSITE_EXAM or ROUTINE_MONITORING); (b) a full "
            "audit calculation workbook displaying the final three-hub examination slate on "
            "its opening sheet with live links to supporting channel schedules; and (c) a concise "
            "briefing deck carrying the final slate and a visual breakdown across hubs.",
            body,
        ),
        Paragraph(
            f"Section 4.3 Sign-Off. Approved by {PEOPLE['mlro']} (MLRO) and {PEOPLE['head_compliance']} "
            "(Head of Internal Audit and Compliance) for immediate governance of the 1 January 2027 "
            "operating cutover review cycle. Operational change queries route to Clearing Operations "
            f"({PEOPLE['clearing_ops']}), Dispute Adjudication ({PEOPLE['disputes_lead']}), or "
            f"Perpetual-KYC Governance ({PEOPLE['kyc_lead']}).",
            body,
        ),
    ]

    fname, author, created, modified = WD.PDF_STAMP
    out_path = os.path.join(target_dir, fname)
    O.build(
        path=out_path,
        story=story,
        title="KPR-AML-2027 Internal Audit Examination Triage Standard",
        author=author,
        subject="Group Internal Audit 2027 Cutover AML and Payment-Fraud Examination Governance",
        footer=f"{ORG}  |  {WD.STANDARD_ID}  |  Internal Audit Examination Standard",
        created=created,
        modified=modified,
        header=f"{ORG}  |  {WD.STANDARD_ID}  |  Effective 14 November 2026",
        page_of=True,
        body_pt=9.1,
    )
    return out_path
