#!/usr/bin/env python3
"""Generate authentic Savo-Karjala Osuusluotto governing & operational PDFs via officepdf.py.

Zero verbatim CSV/XLSX snake_case column names; zero method coaching; alphabetical directory;
pins only credit-valuation definitions (the WHAT).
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
EET = dt.timezone(dt.timedelta(hours=2))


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

    # 1. Governing Standard: SKO_Recovery_Valuation_Standard_2027.pdf
    story1 = [
        Paragraph("SAVO-KARJALA OSUUSLUOTTO | CREDIT RISK STANDARD SKO-2027-03", h2),
        Paragraph("2027 Distressed-Credit 24-Month Net Discounted Cash Recovery and Workout Allocation Policy", h1),
        Paragraph("Issued: 2026-10-31 | Authority: Mikko Korhonen, Head of Distressed Debt &amp; Sanna Virtanen, Credit Risk Controller", body),
        Spacer(1, 2.5),
        Paragraph("1. 24-Month Net Discounted Cash Recovery Balance", h2),
        Paragraph(
            "1.1 Ahead of the 2027 workout budgeting cycle, Credit Risk evaluates projected 2027 24-month net discounted "
            "cash recovery rates (stated in percentage points of pool Exposure at Default, % EAD) across all active "
            "2027 regional distressed-credit pools and active distressed accounts as of the 2026-10-31 reporting date. "
            "Superseded 2026 draft pool register rows and earlier historical account snapshots are excluded from the "
            "active valuation base.", body),
        Paragraph(
            "1.2 For each active distressed-credit pool p, projected 2027 24-month net discounted cash recovery rate "
            "(% EAD) is defined by the recovery balance:", body),
        Paragraph(
            "<b>Net Discounted Recovery Rate (p) = Gross Book Recovery Potential (p) - Collateral Lien Haircut (p) "
            "- Employer-Insolvency Garnishment Loss (p) - Court Enforcement Velocity Discount (p)</b>", body),
        Paragraph(
            "<b>(a) Collateral Lien Haircut (% EAD):</b> Expected EAD-weighted collateral liquidation haircut rate "
            "(1 - net liquidation proceeds / gross collateral) across the pool's active distressed accounts, net of "
            "prior-ranking encumbrances on pledged collateral, booked directly in % EAD without collateral-to-EAD "
            "scaling or collateral equity-cushion netting.", body),
        Paragraph(
            "<b>(b) Employer-Insolvency Garnishment Loss (% EAD):</b> Expected EAD-weighted payroll-garnishment "
            "collection shortfall rate across the pool's active distressed accounts multiplied by the pool's statutory "
            "garnishment base share (% EAD) in the active credit pool register.", body),
        Paragraph(
            "<b>(c) Court Enforcement Velocity Discount (% EAD):</b> 24-month discounted present-value collection "
            "shortfall on court-enforced recoveries, equal to the pool's court-enforcement share (% EAD) multiplied by "
            "[1 - (v / (v + r)) * (1 - exp(-24 * (v + r)))], where v is the district court's projected 2027 monthly "
            "enforcement remittance velocity (remitted EUR per open docket EUR per month) and r = 0.005 per month "
            "(0.5% monthly funding discount rate).", body),
        Spacer(1, 2.0),
        KeepTogether([
            Paragraph("1.3 2027 Workout-Channel Designation Hurdles", h2),
            _grid([
                ["Workout Channel", "Projected 24-Month Net Recovery Rate", "Portfolio Execution Mandate"],
                ["Internal Legal", "58% or higher", "Retain for internal legal workout and court collection"],
                ["Hybrid Agency", "35% to under 58%", "Co-manage with specialist external servicing agency"],
                ["External Sale", "Below 35%", "Package for immediate 2027 forward-flow external debt sale"],
            ], [42, 56, 78], cell, hdr),
        ]),
        Spacer(1, 3.0),
        Paragraph("2. Portfolio Aggregates and Filing Deliverables", h2),
        Paragraph(
            "2.1 Group recovery averages report the unweighted arithmetic mean net recovery rate across pools assigned "
            "to each workout channel (External Sale, Hybrid Agency, and Internal Legal), alongside the full-portfolio "
            "unweighted mean across all active pools. Total portfolio recovery shortfall against the internal-legal "
            "hurdle equals the sum across all active pools of max(0, 58 - Net Discounted Recovery Rate), stated in "
            "percentage points (pp).", body),
        Paragraph(
            "2.2 The CSV recovery review table and linked Excel recovery workbook shall order all active pools in "
            "descending projected net recovery rate order. The CSV review table shall report pool code, pool name, "
            "recovery rank, gross book recovery potential, collateral lien haircut, employer-insolvency loss, "
            "court velocity discount, net recovery rate, recovery band low, recovery band high, shortfall below 58%, "
            "and workout channel. The accompanying Excel workbook shall organize the executive summary, pool recovery "
            "model, collateral lien schedule, employer garnishment schedule, district-court velocity model, and "
            "sensitivity diagnostics across dedicated linked worksheets.", body),
    ]
    officepdf.build(
        os.path.join(TARGET_DIR, "SKO_Recovery_Valuation_Standard_2027.pdf"),
        story1,
        title="Savo-Karjala Osuusluotto 2027 Recovery Valuation Standard SKO-2027-03",
        author="Mikko Korhonen",
        subject="2027 Distressed-Credit 24-Month Net Discounted Cash Recovery and Workout Policy",
        created=dt.datetime(2026, 10, 24, 9, 30, 0, tzinfo=EET),
        modified=dt.datetime(2026, 10, 31, 9, 10, 0, tzinfo=EET),
        header="Savo-Karjala Osuusluotto | Credit Risk Standard SKO-2027-03",
        footer="Distressed Debt & Credit Risk Controlling | Kuopio, Finland | 2026-10-31",
        producer="LibreOffice 24.2",
    )

    # 2. Operational Systems Note: Core_Banking_Migration_Note_2024.pdf (alphabetical directory, clean factual ops manual)
    story2 = [
        Paragraph("SAVO-KARJALA OSUUSLUOTTO | SYSTEMS &amp; DATA OPERATIONS NOTE IT-2024-06", h2),
        Paragraph("2024 Core Banking Identifier Harmonization and Credit Operations Data Manual", h1),
        Paragraph("Originally Issued: 2024-02-12 | Updated: 2026-10-29 | Prepared by: Jari Makinen, Core Banking Informatics &amp; Laura Heikkinen, Legal Operations", body),
        Spacer(1, 2.5),
        Paragraph("1. January 2024 Pool and District-Court Identifier Harmonization", h2),
        Paragraph(
            "1.1 Effective 1 January 2024, Savo-Karjala Osuusluotto migrated its regional credit ledgers, collateral "
            "encumbrance archives, and court enforcement extracts from legacy numeric pool codes (SK-P1 through SK-P7) "
            "and legacy court office identifiers (KO-01 through KO-07) to regional canonical codes. Historical date "
            "entries recorded prior to 1 January 2024 retain European DD-MM-YYYY formatting, whereas entries from "
            "1 January 2024 onward use ISO YYYY-MM-DD formatting. The complete crosswalk sits inside the regional "
            "credit pool master workbook.", body),
        Spacer(1, 2.0),
        KeepTogether([
            Paragraph("1.2 Regional Credit Pool and District Court Directory (Alphabetical)", h2),
            _grid([
                ["Canonical Pool", "Regional Credit Pool Name", "District Court", "Finnish Province"],
                ["JOEN-KARJ", "Joensuu North Karelia Pool", "CAR-JOE", "North Karelia"],
                ["JYVA-KESK", "Jyvaskyla Central Finland Pool", "CAR-JYV", "Central Finland"],
                ["KOUV-KYMI", "Kouvola Kymenlaakso Pool", "CAR-KOU", "Kymenlaakso"],
                ["KUOP-SAVO", "Kuopio North Savo Pool", "CAR-KUO", "North Savo"],
                ["PORI-SATA", "Pori Satakunta Pool", "CAR-POR", "Satakunta"],
                ["TAMP-PIRK", "Tampere Pirkanmaa Pool", "CAR-TMP", "Pirkanmaa"],
                ["VAAS-POHJ", "Vaasa Ostrobothnia Pool", "CAR-VAA", "Ostrobothnia"],
            ], [28, 56, 28, 64], cell, hdr),
        ]),
        Spacer(1, 3.0),
        Paragraph("2. Core Banking Credit, Registry, and Judicial Data Feeds", h2),
        Paragraph(
            "2.1 The distressed-account ledger archives semi-annual account snapshots alongside active delinquent "
            "balances as of 2026-10-31. Collateral security registrations record pledges across Savo-Karjala and "
            "third-party credit filings, while judicial auction closeout logs track gross collateral appraisals and "
            "net realized auction proceeds.", body),
        Paragraph(
            "2.2 Corporate registry extracts from the Finnish Patent and Registration Office (PRH) maintain current "
            "legal standing by business identifier, while National Enforcement Authority (Ulosottolaitos) withholding "
            "advices log ordered and remitted payroll-garnishment transfers. District-court enforcement remittances "
            "and quarterly caseload statistics are maintained under central back-office operations.", body),
    ]
    officepdf.build(
        os.path.join(TARGET_DIR, "Core_Banking_Migration_Note_2024.pdf"),
        story2,
        title="Savo-Karjala Osuusluotto 2024 Core Banking Cutover Reference",
        author="Jari Makinen",
        subject="Legacy Pool/Court Crosswalk and Credit Operations Data Manual",
        created=dt.datetime(2026, 10, 22, 10, 45, 0, tzinfo=EET),
        modified=dt.datetime(2026, 10, 29, 15, 40, 0, tzinfo=EET),
        header="Savo-Karjala Osuusluotto | Systems Note IT-2024-06",
        footer="Core Banking Informatics & Legal Operations | Updated 2026-10-29",
        producer="LibreOffice 24.2",
    )
    print("Generated 2 ag_task12 PDFs via officepdf.py.")


if __name__ == "__main__":
    generate_docs()
