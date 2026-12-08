#!/usr/bin/env python3
"""Generate authentic LibreOffice-exported PDFs for ag_task12 v2 via officepdf.build (pure WHAT, zero coaching, zero em/en dashes)."""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402

EET = dt.timezone(dt.timedelta(hours=2))


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=8.7, leading=11.4, spaceAfter=3.6)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=11.8, leading=14.4, spaceAfter=2.8)
    h2 = ParagraphStyle(
        "h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=9.6, leading=12.0,
        spaceBefore=5.5, spaceAfter=2.0, keepWithNext=1,
    )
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


def generate_docs(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    body, h1, h2, cell, hdr = _styles()

    # 1. Governing Credit Policy Standard SKO-2027-03 (pure accounting & statutory WHAT, zero estimation hints)
    story1 = [
        Paragraph("SAVO-KARJALA OSUUSLUOTTO | CREDIT RISK STANDARD SKO-2027-03", h2),
        Paragraph("2027 Distressed-Credit 24-Month Net Discounted Cash Recovery and Workout Channel Mandate", h1),
        Paragraph(
            "Issued: 2026-10-22 | Authority: Mikko Korhonen, Head of Distressed Debt and Credit Recovery | Kuopio, Finland",
            body,
        ),
        Spacer(1, 2.5),
        Paragraph("1. Scope and 24-Month Recovery Valuation Definition", h2),
        Paragraph(
            "1.1 Ahead of the 2027 distressed-credit workout and portfolio-sale cycle, Credit Risk evaluates projected "
            "2027 24-month net discounted cash recovery rates (expressed as a percentage of active pool Exposure at "
            "Default, % EAD) across all active 2027 regional distressed-credit pools and active distressed loan "
            "accounts as of the 2026-10-31 reporting date. Superseded 2026 draft pool register rows and earlier "
            "historical account snapshots are excluded from the active 2027 valuation base.",
            body,
        ),
        Paragraph(
            "1.2 For each active regional credit pool p, the projected 2027 24-month net discounted cash recovery rate "
            "(% EAD) combines discounted judicial collateral settlement cash flows and discounted 24-month "
            "payroll-garnishment receipts at the statutory monthly funding discount rate r = 0.005 per month (0.5% per "
            "month) over the H = 24 month workout horizon:",
            body,
        ),
        Paragraph(
            "<b>Net Discounted Recovery Rate (p) = [Gross Collateral Realization Rate (p) * 24-Month Judicial PV "
            "Realization Factor (p)] + 24-Month Discounted Payroll-Garnishment Recovery Rate (p)</b>",
            body,
        ),
        Paragraph(
            "<b>(a) Gross Collateral Realization Rate (% EAD):</b> Expected EAD-weighted undiscounted settlement "
            "realization across active distressed accounts in pool p, combining collateral liquidation proceeds and "
            "unsecured deficiency recoveries. Under Finnish land-registry mortgage priority, prior-ranking bearer "
            "mortgage deeds registered on a pledged parcel ahead of Savo-Karjala's deed rank are satisfied in full "
            "from gross parcel auction proceeds before Savo-Karjala collects up to its loan EAD; any remaining unpaid "
            "loan deficiency participates in unsecured deficiency realization.",
            body,
        ),
        Paragraph(
            "<b>(b) 24-Month Judicial PV Realization Factor:</b> Expected continuous-time present value of 1 EUR of "
            "judicial collateral proceeds realized within H = 24 months of judicial writ filing, discounted at "
            "r = 0.005 per month: E[exp(-r * T) * 1{T &lt;= 24}], where T denotes enforcement duration in months from "
            "writ filing to final auction settlement (zero terminal credit past month 24).",
            body,
        ),
        Paragraph(
            "<b>(c) 24-Month Discounted Payroll-Garnishment Recovery Rate (% EAD):</b> Total expected continuous-time "
            "present value of monthly Savo-Karjala payroll-garnishment receipts over 24 months at monthly discount "
            "rate r = 0.005 (continuous 24-month annuity factor (1 - exp(-24 * 0.005)) / 0.005 = 22.615913 months), "
            "divided by total active pool EAD and stated in % EAD. Under the Finnish Enforcement Code "
            "(Ulosottokaari), statutory super-priority monthly maintenance and tax orders are satisfied first out of "
            "each debtor's monthly garnishable wage surplus before ordinary creditors share any remaining monthly "
            "surplus pro rata by active claim balance.",
            body,
        ),
        Spacer(1, 2.0),
        KeepTogether([
            Paragraph("1.3 2027 Workout-Channel Designation Hurdles", h2),
            _grid([
                ["Workout Channel", "Projected 24-Month Net Recovery Rate", "Portfolio Execution Mandate"],
                ["Internal Legal", "52.0% or higher", "Retain pool for in-house legal foreclosure and enforcement"],
                ["Hybrid Agency", "32.0% to under 52.0%", "Co-service with external Finnish debt-collection agencies"],
                ["External Sale", "Below 32.0%", "Package pool for immediate 2027 third-party debt portfolio sale"],
            ], [40, 56, 80], cell, hdr),
        ]),
        Spacer(1, 3.0),
        Paragraph("2. Portfolio Aggregates and Filing Requirements", h2),
        Paragraph(
            "2.1 Full-portfolio mean recovery equals the unweighted arithmetic mean of projected 24-month net "
            "discounted cash recovery rates across all seven active regional credit pools. Total recovery shortfall "
            "against the internal-legal hurdle equals the sum across all active pools of max(0, 52.0 - Net Discounted "
            "Recovery Rate), reported in percentage points (pp).",
            body,
        ),
        Paragraph(
            "2.2 The recovery review CSV and linked Excel workbook shall order all seven active pools in descending "
            "projected net recovery rate order. The CSV shall carry pool code, pool name, recovery rank, gross "
            "collateral realization rate (% EAD), 24-month judicial PV realization factor (%), 24-month discounted "
            "payroll-garnishment recovery rate (% EAD), projected net recovery rate (% EAD), cross-specification range "
            "low and high, shortfall below 52% (pp), and workout channel. The Excel workbook shall present the "
            "executive summary, pool recovery model, collateral settlement schedule, payroll-garnishment schedule, "
            "district-court enforcement schedule, and sensitivity diagnostics with live linked formulas.",
            body,
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "SKO_Recovery_Valuation_Standard_2027.pdf"),
        story1,
        title="Savo-Karjala Osuusluotto Credit Risk Valuation Standard SKO-2027-03",
        author="Mikko Korhonen",
        subject="2027 Distressed-Credit 24-Month Net Discounted Cash Recovery and Workout Channel Mandate",
        created=dt.datetime(2026, 10, 22, 9, 15, 0, tzinfo=EET),
        modified=dt.datetime(2026, 10, 22, 14, 30, 0, tzinfo=EET),
        header="Savo-Karjala Osuusluotto | Credit Risk Standard SKO-2027-03",
        footer="Distressed Debt & Credit Recovery | Kuopio, Finland | 2026-10-22",
        producer="LibreOffice 24.2",
    )

    # 2. Core Banking Systems Cutover Note IT-2024-06 (pure IT crosswalk & operational systems note, zero coaching)
    story2 = [
        Paragraph("SAVO-KARJALA OSUUSLUOTTO | SYSTEMS NOTE IT-2024-06", h2),
        Paragraph("Core Banking Ledger, Land Registry, Enforcement Docket, and Court Fee Archive Migration", h1),
        Paragraph(
            "Originally Issued: 2024-01-12 | Updated: 2026-10-26 | Authority: Jari Makinen, Enterprise Data and Core Systems",
            body,
        ),
        Spacer(1, 2.5),
        Paragraph("1. Core Ledger Identifier and Date Format Migration", h2),
        Paragraph(
            "1.1 Effective 1 January 2024, Savo-Karjala Osuusluotto transitioned its regional distressed-loan ledgers, "
            "bundled settlement archives, and district-court enforcement records from legacy numeric pool codes "
            "(SK-P1 through SK-P7) and legacy district court office codes (KO-01 through KO-07) to regional canonical "
            "identifiers. Date entries posted prior to 1 January 2024 retain European DD-MM-YYYY formatting, whereas "
            "entries posted from 1 January 2024 onward use ISO YYYY-MM-DD formatting.",
            body,
        ),
        Spacer(1, 2.0),
        KeepTogether([
            Paragraph("1.2 Regional Credit Pool and District Court Directory (Alphabetical)", h2),
            _grid([
                ["Legacy Pool", "Canonical Pool", "Regional Credit Pool", "Legacy Court", "Canonical Court", "District Court Office"],
                ["SK-P1", "JOEN-KARJ", "Joensuu North Karelia Pool", "KO-01", "CAR-JOE", "North Karelia District Court"],
                ["SK-P2", "JYVA-KESK", "Jyvaskyla Central Finland Pool", "KO-02", "CAR-JYV", "Central Finland District Court"],
                ["SK-P3", "KOUV-KYMI", "Kouvola Kymenlaakso Pool", "KO-03", "CAR-KOU", "Kymenlaakso District Court"],
                ["SK-P4", "KUOP-SAVO", "Kuopio North Savo Pool", "KO-04", "CAR-KUO", "North Savo District Court"],
                ["SK-P5", "PORI-SATA", "Pori Satakunta Pool", "KO-05", "CAR-POR", "Satakunta District Court"],
                ["SK-P6", "TAMP-PIRK", "Tampere Pirkanmaa Pool", "KO-06", "CAR-TMP", "Pirkanmaa District Court"],
                ["SK-P7", "VAAS-POHJ", "Vaasa Ostrobothnia Pool", "KO-07", "CAR-VAA", "Ostrobothnia District Court"],
            ], [20, 24, 44, 20, 22, 46], cell, hdr),
        ]),
        Spacer(1, 3.0),
        Paragraph("2. Operational Data Feeds in the October 2026 Archive", h2),
        Paragraph(
            "2.1 The distressed-account ledger contains semi-annual historical snapshots from 2022 through June 2026 "
            "alongside active delinquent accounts as of 2026-10-31. Closed multi-loan workout settlement packages are "
            "recorded at the settlement-bundle level alongside their constituent loan schedules and Land Registry "
            "(Kiinteistorekisteri) bearer mortgage deed extracts.",
            body,
        ),
        Paragraph(
            "2.2 National Enforcement Authority (Ulosottolaitos) payroll-garnishment receipts are remitted and "
            "archived by employer business identifier (Y-tunnus) and calendar month alongside quarterly debtor "
            "creditor-docket extracts. District-court monthly docket summaries track filings, final auction "
            "settlements, and combined pending inventory, while the court statutory fee ledger logs periodic billing "
            "invoices by statutory tariff category alongside the 2021 baseline court census. General banking "
            "administration exports (branch ATM cash servicing, cooperative member shareholder meetings, and "
            "headquarters software license inventories) are archived separately under corporate operations.",
            body,
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "Core_Banking_Migration_Note_2024.pdf"),
        story2,
        title="Savo-Karjala Osuusluotto Systems Cutover Note IT-2024-06",
        author="Jari Makinen",
        subject="Legacy Pool and Court Crosswalk, Land Registry, Enforcement Docket, and Court Fee Archive",
        created=dt.datetime(2026, 10, 20, 10, 0, 0, tzinfo=EET),
        modified=dt.datetime(2026, 10, 26, 11, 20, 0, tzinfo=EET),
        header="Savo-Karjala Osuusluotto | Systems Note IT-2024-06",
        footer="Enterprise Data & Core Systems | Updated 2026-10-26",
        producer="LibreOffice 24.2",
    )
    print("Generated 2 ag_task12 v2 PDFs via officepdf.build.")


if __name__ == "__main__":
    generate_docs(os.path.join(os.path.dirname(HERE), "target"))
