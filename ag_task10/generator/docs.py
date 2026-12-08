#!/usr/bin/env python3
"""Generate 3 authentic LibreOffice-exported PDFs for ag_task10 v3 via officepdf.build.

Strict rules:
- Pure reinsurance accounting and renewal scope WHAT only; ZERO structural equations or estimation hints.
- ZERO data dictionary / extract note / file-list descriptions (H9 compliant).
- ZERO distractor self-labelling; ZERO em/en dashes; distinct France CET timestamps before 2026-12-31.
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

CET = ZoneInfo("Europe/Paris")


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

    # 1. Governing Reinsurance Capital & Renewal Standard (pure accounting WHAT only!)
    story1 = [
        Paragraph("MUTUELLE D'ASSURANCE INDUSTRIELLE DU RHONE | STANDARD MAIR-RE-2027", h2),
        Paragraph("2027 Treaty Renewal Accounting Standard and Program Surplus Rule", h1),
        Paragraph(
            "Issued: 2026-12-16 | Authority: Alphonse Perret, Reinsurance Placement Director | Lyon, France",
            body,
        ),
        Spacer(1, 3.0),
        Paragraph("1. Renewal Scope and Branch Net Program Surplus Accounting", h2),
        Paragraph(
            "1.1 Ahead of the 1 January 2027 reinsurance placement slip before the Conseil d'Administration, "
            "Mutuelle d'Assurance Industrielle du Rhone (MAIR) evaluates all seven active commercial-industrial "
            "underwriting branches (LYON-CHIM, MARS-PORT, NANT-NAVA, TOUL-AERO, LILL-TEXT, STRAS-MACH, and "
            "GREN-ELEC) for treaty year 2027 (1 January 2027 through 31 December 2027). Only binding 2027 "
            "reinsurance program quotes (quote_status = FIRM_2027) and underwriting, claims, insured schedule, "
            "corporate group, captive, and equipment-telemetry risk records enter the renewal valuation; earlier "
            "indicative pricing drafts (INDICATIVE_2026) and general corporate administration records lie outside "
            "underwriting valuation scope.",
            body,
        ),
        Paragraph(
            "1.2 All renewal figures are expressed in millions of euros (EUR M) on an expected annual treaty-year "
            "2027 basis. For each underwriting branch b, projected 2027 Gross Program Benefit equals the sum of "
            "three mutually exclusive benefit streams across separate policy perils, and Net Program Surplus "
            "deducts the branch's binding 2027 net program cost:",
            body,
        ),
        Paragraph(
            "<b>Gross Program Benefit 2027 (b) = Catastrophe Occurrence XoL Recovery 2027 (b) + "
            "Inuring Group Captive Credit 2027 (b) + Mandatory IoT Endorsement Savings 2027 (b)</b>",
            body,
        ),
        Paragraph(
            "<b>Net Program Surplus 2027 (b) = Gross Program Benefit 2027 (b) - Firm Net Program Cost 2027 (b)</b>",
            body,
        ),
        Paragraph(
            "<b>(a) Catastrophe Occurrence XoL Recovery 2027:</b> Expected annual 2027 reinsurance recovery (EUR M) "
            "for branch b under the proposed per-occurrence property catastrophe excess-of-loss layer of EUR 3.50M "
            "excess of EUR 1.20M per 72-hour industrial-corridor occurrence (with unlimited free reinstatements), "
            "evaluated across each branch's 2027 insured site schedule.",
            body,
        ),
        Paragraph(
            "<b>(b) Inuring Group Captive Credit 2027:</b> Expected annual 2027 inuring aggregate captive stop-loss "
            "credit (EUR M) accruing to branch b on working-layer general liability and operational claims "
            "(claim_layer = WORKING_GL, capped at 250 kEUR per claim). Each corporate holding group's aggregate "
            "stop-loss recovery attaches to the holding group's combined annual working-layer losses across all "
            "affiliated subsidiaries under its effective 2027 corporate ownership structure. Each underwriting "
            "branch's allocated credit from holding group g equals the holding group's expected 2027 aggregate "
            "captive stop-loss recovery multiplied by that branch's share of holding group g's expected 2027 "
            "working-layer losses.",
            body,
        ),
        Paragraph(
            "<b>(c) Mandatory IoT Endorsement Savings 2027:</b> Expected annual 2027 incremental ceded "
            "machinery-breakdown loss reduction (EUR M, stated as a positive benefit) for branch b resulting "
            "solely from moving each branch from its actual 2026 baseline IoT sensor compliance share to its "
            "2027 mandatory renewal compliance target across its 2027 insured machinery sum insured.",
            body,
        ),
        Paragraph(
            "1.3 Underwriting records extracted across MAIR's policy administration migration retain legacy Q1-2024 "
            "branch identifiers (MR-B1 through MR-B7) mapped one-to-one to current branch codes. Each unique "
            "primary transaction identifier is counted once in valuation totals.",
            body,
        ),
        Paragraph("2. Renewal Decision Threshold and Board Filing Requirements", h2),
        Paragraph(
            "2.1 Under governance standard MAIR-RE-2027, an underwriting branch is designated to <b>Switch to "
            "Proposed Program</b> if its projected 2027 Net Program Surplus is <b>0.00 EUR M or higher</b> "
            "(inclusive break-even threshold). Branches with projected 2027 Net Program Surplus strictly below "
            "0.00 EUR M <b>Retain Existing Treaty</b>.",
            body,
        ),
        _grid([
            ["2027 Renewal Decision", "Projected 2027 Net Program Surplus", "Placement Execution Action"],
            ["Switch to Proposed Program", "At or above 0.00 EUR M (inclusive)", "Bind proposed 2027 XoL, captive, and endorsement slip"],
            ["Retain Existing Treaty", "Strictly below 0.00 EUR M", "Roll expiring 2026 treaty terms for treaty year 2027"],
        ], [56, 56, 64], cell, hdr),
        Spacer(1, 3.0),
        Paragraph(
            "2.2 Placement execution requires a branch renewal CSV register listing each branch's 2027 renewal "
            "decision alongside expected catastrophe occurrence XoL recovery, inuring group captive credit, "
            "mandatory IoT endorsement savings, gross program benefit, binding 2027 net program cost, and net "
            "program surplus in EUR M. The accompanying board renewal Excel workbook must reconcile every branch "
            "figure dynamically via live formulas alongside historical experience exhibits and renewal assumptions.",
            body,
        ),
        Spacer(1, 4.0),
        Paragraph(
            "Approved by the Reinsurance Placement Committee, Lyon, 16 December 2026. Signed: Alphonse Perret "
            "(Reinsurance Placement Director) and Valentine Morvan (Chief Financial Officer).",
            body,
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "MAIR_Reinsurance_Capital_Standard_2027.pdf"),
        story1,
        title="MAIR-RE-2027 Treaty Renewal Accounting Standard and Program Surplus Rule",
        author="Alphonse Perret",
        subject="2027 Reinsurance Renewal Standard",
        created=dt.datetime(2026, 12, 16, 9, 40, 0, tzinfo=CET),
        modified=dt.datetime(2026, 12, 16, 14, 18, 0, tzinfo=CET),
        header="Mutuelle d'Assurance Industrielle du Rhone | Standard MAIR-RE-2027",
        footer="MAIR Lyon | Reinsurance Placement Committee | 2026-12-16",
        producer="LibreOffice 24.2",
    )

    # 2. Underwriting Operations Charter (pure operational background, zero method hints!)
    story2 = [
        Paragraph("MUTUELLE D'ASSURANCE INDUSTRIELLE DU RHONE | OPERATIONS CHARTER MAIR-OPS-2026", h2),
        Paragraph("Commercial-Industrial Underwriting Branches, Corporate Groupings, and Equipment Programs", h1),
        Paragraph(
            "Issued: 2026-12-14 | Authority: Laetitia Teixeira, Head of Industrial Underwriting | Lyon, France",
            body,
        ),
        Spacer(1, 3.0),
        Paragraph("1. Regional Underwriting Branch Footprint", h2),
        Paragraph(
            "Mutuelle d'Assurance Industrielle du Rhone (MAIR) underwrites commercial property catastrophe, "
            "working-layer industrial general liability, and machinery breakdown coverage for member industrial "
            "enterprises across seven specialized French underwriting branches administered from Lyon. Following "
            "the April 2024 policy-administration cutover, legacy regional branch codes MR-B1 through MR-B7 were "
            "standardized to mnemonic underwriting branch identifiers reflecting each branch's primary industrial "
            "basin.",
            body,
        ),
        _grid([
            ["Branch Code", "Legacy Code", "Primary Industrial Basin", "Core Member Sector"],
            ["LYON-CHIM", "MR-B1", "Lyon / Rhone Valley", "Specialty chemicals and refining"],
            ["MARS-PORT", "MR-B2", "Marseille / Fos-sur-Mer", "Petrochemical terminals and port logistics"],
            ["NANT-NAVA", "MR-B3", "Nantes / Saint-Nazaire", "Shipbuilding and marine fabrication"],
            ["TOUL-AERO", "MR-B4", "Toulouse / Occitanie", "Aerospace structures and propulsion"],
            ["LILL-TEXT", "MR-B5", "Lille / Hauts-de-France", "Technical textiles and industrial warehousing"],
            ["STRAS-MACH", "MR-B6", "Strasbourg / Grand Est", "Heavy mechanical engineering and turbines"],
            ["GREN-ELEC", "MR-B7", "Grenoble / Isere", "Microelectronics and precision equipment"],
        ], [30, 24, 52, 70], cell, hdr),
        Spacer(1, 3.0),
        Paragraph("2. Industrial Corridor Scheduling and 2027 Portfolio Movements", h2),
        Paragraph(
            "Member industrial facilities are mapped to designated industrial corridor zones for catastrophe "
            "accumulation control. Effective 1 January 2027, member renewals include newly underwritten chemical "
            "and petrochemical sites inside established Lyon and Marseille-Fos industrial parks alongside the "
            "non-renewal of two legacy industrial park schedules in Lille replaced by standalone regional sites.",
            body,
        ),
        Paragraph("3. Corporate Holding Groups and Inuring Captive Agreements", h2),
        Paragraph(
            "Many member industrial subsidiaries belong to multi-region French corporate holding groups that "
            "maintain dedicated group captive insurers. Under MAIR's inuring captive stop-loss agreements, "
            "working-layer operational and liability claims up to 250 kEUR per occurrence accumulate across all "
            "subsidiaries under common corporate holding ownership. Corporate M&A transactions closing on 1 "
            "January 2027 integrate several Nantes marine subsidiaries into pan-French industrial groups while "
            "divesting select Strasbourg mechanical subsidiaries into independent mid-cap ownership.",
            body,
        ),
        Paragraph("4. Industrial IoT Telemetry Endorsement History", h2),
        Paragraph(
            "From 2021 through 2024, MAIR offered randomized regional installation-subsidy vouchers encouraging "
            "voluntary adoption of continuous vibration and thermal monitoring sensors on insured machinery. "
            "During 2025, select inspection districts participated in a high-compliance prerequisite trial tying "
            "sensor installation to expedited breakdown sub-limits. Under the proposed 2027 reinsurance renewal, "
            "the IoT sensor endorsement transitions to mandatory compliance across all seven underwriting branches "
            "effective 1 January 2027.",
            body,
        ),
        Spacer(1, 3.0),
        Paragraph(
            "Prepared by Underwriting Operations (Isabelle Barre, Actuarial Data Steward; Lucas Voisin, Treaty "
            "Administration) and approved by Laetitia Teixeira on 14 December 2026.",
            body,
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "MAIR_Underwriting_Operations_Charter_2026.pdf"),
        story2,
        title="MAIR-OPS-2026 Commercial-Industrial Underwriting Operations Charter",
        author="Laetitia Teixeira",
        subject="Underwriting Operations Charter 2026",
        created=dt.datetime(2026, 12, 14, 10, 15, 0, tzinfo=CET),
        modified=dt.datetime(2026, 12, 14, 16, 22, 0, tzinfo=CET),
        header="Mutuelle d'Assurance Industrielle du Rhone | Operations Charter MAIR-OPS-2026",
        footer="MAIR Lyon | Industrial Underwriting Operations | 2026-12-14",
        producer="LibreOffice 24.2",
    )

    # 3. Unlabelled Corporate Distractor PDF (French ESG Employee Commuting Survey 2026)
    story3 = [
        Paragraph("MUTUELLE D'ASSURANCE INDUSTRIELLE DU RHONE | CORPORATE SUSTAINABILITY OFFICE", h2),
        Paragraph("2026 Annual Employee Mobility and Commuting Emissions Survey (Lyon & Regional Agencies)", h1),
        Paragraph(
            "Issued: 2026-12-18 | Prepared by: Guy Michaud, Workplace Services & ESG Coordinator | Lyon, France",
            body,
        ),
        Spacer(1, 3.0),
        Paragraph("1. Survey Participation and Commute Mode Mix", h2),
        Paragraph(
            "In October 2026, MAIR Workplace Services surveyed 412 permanent employees across the Lyon Part-Dieu "
            "headquarters and six regional agency offices regarding daily commuting distance, public transit "
            "subscriptions (TCL, RTM, TAN, Tisseo, Ilevia, CTS, TAG), bicycle mileage reimbursement under the "
            "Forfait Mobilites Durables, and remote-work days per week. Response rate reached 86.4% (356 completed "
            "questionnaires).",
            body,
        ),
        Spacer(1, 2.0),
        _grid([
            ["Primary Commute Mode", "2025 Share", "2026 Share", "Avg One-Way (km)", "Est. Scope 3 (tCO2e)"],
            ["Urban Rail / Metro / Tram", "44.2%", "48.6%", "11.4", "18.2"],
            ["Regional TER Rail", "18.5%", "19.8%", "34.8", "14.6"],
            ["Bicycle / E-Bike / Walk", "13.1%", "14.9%", "5.2", "0.4"],
            ["Private Vehicle (Solo)", "20.4%", "13.6%", "22.5", "61.8"],
            ["Carpool / Hybrid Shuttle", "3.8%", "3.1%", "26.0", "5.9"],
        ], [56, 26, 26, 34, 34], cell, hdr),
        Spacer(1, 3.0),
        Paragraph(
            "Total estimated employee commuting emissions fell 14.2% year-over-year to 100.9 tCO2e in 2026, driven "
            "by expanded employer reimbursement (75% of public transit passes) and secure bicycle parking added at "
            "Part-Dieu in May 2026. Workplace Services recommends maintaining the EUR 600 annual sustainable mobility "
            "stipend in the 2027 corporate overhead budget.",
            body,
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "MAIR_ESG_Commuting_Survey_2026.pdf"),
        story3,
        title="2026 MAIR Employee Mobility and Commuting Emissions Survey",
        author="Guy Michaud",
        subject="Corporate ESG Commuting Survey 2026",
        created=dt.datetime(2026, 12, 18, 9, 10, 0, tzinfo=CET),
        modified=dt.datetime(2026, 12, 18, 15, 5, 0, tzinfo=CET),
        header="Mutuelle d'Assurance Industrielle du Rhone | Workplace Services & ESG",
        footer="MAIR Corporate Sustainability | Lyon, France | 2026-12-18",
        producer="LibreOffice 24.2",
    )

    print("Generated 3 ag_task10 v3 PDFs via officepdf.build.")


if __name__ == "__main__":
    generate_docs(os.path.join(os.path.dirname(HERE), "target"))
