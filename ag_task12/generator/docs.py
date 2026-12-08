#!/usr/bin/env python3
"""Generate 3 authentic LibreOffice-exported PDFs for ag_task12 v3 via officepdf.build.

Strict rules:
- Pure operational and accounting WHAT only; ZERO structural equations, ZERO estimation hints.
- ZERO data dictionary / extract note / file-list descriptions (H9 compliant).
- ZERO em/en dashes; distinct Belgium CET timestamps before 2026-12-31.
"""
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402

CET = ZoneInfo("Europe/Brussels")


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

    # 1. Governing Credit Valuation Policy (pure accounting identity & retain hurdle, ZERO estimation methods)
    story1 = [
        Paragraph("BRABANT-SCHELDE KREDIETBANK NV | CREDIT RISK STANDARD BSK-CRV-2027", h2),
        Paragraph("2027 Distressed Installment-Credit Portfolio Retain-or-Sell Valuation Policy", h1),
        Paragraph(
            "Issued: 2026-12-18 | Authority: Martine Martens, Head of Credit Risk Valuation | Brussels, Belgium",
            body,
        ),
        Spacer(1, 3.0),
        Paragraph("1. Valuation Scope and Economic Recovery Identity", h2),
        Paragraph(
            "1.1 Ahead of the 2027 distressed-debt disposition review, Credit Risk evaluates all active regional "
            "distressed installment-credit portfolios holding binding external purchase offers (schedule_status = "
            "BINDING_2027) as of the 31 December 2026 valuation date. Indicative earlier bid drafts (DRAFT_2026), "
            "closed legacy runoff portfolios excluded from external sale, performing residential mortgage escrow "
            "programs, and retail branch cash operations are outside the scope of the 2027 retain-or-sell review.",
            body,
        ),
        Paragraph(
            "1.2 Every portfolio rate is expressed as a percentage of the portfolio's total active distressed face "
            "balance as of 31 December 2026 (% of 31 Dec 2026 face) over the twelve calendar months from 1 January "
            "2027 through 31 December 2027 on an undiscounted cash-flow basis. For each regional portfolio p, "
            "projected 2027 Net Economic Recovery Rate combines three economic cash-flow streams:",
            body,
        ),
        Paragraph(
            "<b>Net Economic Recovery Rate (p) = Unsecured Cash Collection Rate (p) + Third-Party Credit-Guarantee "
            "Recovery Rate (p) - Direct Servicing &amp; Legal Cost Rate (p)</b>",
            body,
        ),
        Paragraph(
            "<b>(a) Unsecured Cash Collection Rate (% face):</b> Total expected Jan-Dec 2027 external borrower cash "
            "collections across all active distressed accounts in portfolio p, divided by 31 December 2026 portfolio "
            "face balance.",
            body,
        ),
        Paragraph(
            "<b>(b) Direct Servicing &amp; Legal Cost Rate (% face):</b> Total expected Jan-Dec 2027 direct "
            "collections operating, enforcement, and external legal handling expense attributable to portfolio p, "
            "divided by 31 December 2026 portfolio face balance.",
            body,
        ),
        Paragraph(
            "<b>(c) Third-Party Credit-Guarantee Recovery Rate (% face):</b> Total expected Jan-Dec 2027 cash "
            "settlements paid by third-party public credit-guarantee agencies on covered accounts in portfolio p, "
            "divided by 31 December 2026 portfolio face balance.",
            body,
        ),
        Spacer(1, 2.5),
        KeepTogether([
            Paragraph("1.3 Retain-or-Sell Disposition Rule", h2),
            _grid([
                ["Disposition", "Valuation Criterion (% of 31 Dec 2026 Face)", "Execution Mandate"],
                ["Retain", "Net Economic Recovery Rate >= External Binding Bid + 2.50 pp", "Keep portfolio in BSK in-house 2027 collections"],
                ["Sell", "Net Economic Recovery Rate < External Binding Bid + 2.50 pp", "Execute binding external portfolio sale to buyer"],
            ], [28, 74, 74], cell, hdr),
        ]),
        Spacer(1, 3.0),
        Paragraph("2. Required Valuation Workbook Reporting", h2),
        Paragraph(
            "2.1 Credit Operations shall present the 2027 retain-or-sell valuation in a single linked Excel workbook "
            "carrying live formulas across every regional portfolio. For each portfolio, the workbook shall show 31 "
            "December 2026 active face balance, projected 2027 unsecured cash collections (% face), projected 2027 "
            "direct servicing and legal cost (% face), projected 2027 credit-guarantee recovery (% face), projected "
            "2027 net economic recovery (% face), external binding bid (% face), retain hurdle (bid + 2.50 pp), net "
            "margin versus hurdle (pp), and final Retain or Sell disposition, together with supporting estimation "
            "schedules.",
            body,
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "BSK_Credit_Recovery_Valuation_Policy_2027.pdf"),
        story1,
        title="BSK Credit Risk Standard BSK-CRV-2027: 2027 Portfolio Retain-or-Sell Valuation Policy",
        author="Martine Martens",
        subject="2027 Distressed Installment-Credit Retain-or-Sell Valuation Policy",
        created=dt.datetime(2026, 12, 18, 9, 12, 0, tzinfo=CET),
        modified=dt.datetime(2026, 12, 18, 14, 26, 0, tzinfo=CET),
        header="Brabant-Schelde Kredietbank NV | Credit Risk Standard BSK-CRV-2027",
        footer="Credit Risk Valuation Committee | Brussels, Belgium | 2026-12-18",
        producer="LibreOffice 24.2",
    )

    # 2. Operational Charter (pure organizational governance; ZERO file/column descriptions per H9)
    story2 = [
        Paragraph("BRABANT-SCHELDE KREDIETBANK NV | OPERATIONS CHARTER BSK-OPS-2026-11", h2),
        Paragraph("Regional Collections Centers, External Bailiff Panels, and Credit-Guarantee Governance", h1),
        Paragraph(
            "Issued: 2026-12-14 | Authority: Wouter Maertens, Director of Credit Recovery Operations | Antwerp, Belgium",
            body,
        ),
        Spacer(1, 3.0),
        Paragraph("1. Regional Collections Center Structure", h2),
        Paragraph(
            "1.1 Brabant-Schelde Kredietbank NV services its Belgian distressed retail and micro-SME installment-credit "
            "portfolios through four shared regional collections centers. Each regional center shares back-office "
            "administration, case-management staff, judicial bailiff panels, and general ledger expense reporting "
            "across its assigned regional portfolios.",
            body,
        ),
        Paragraph(
            "1.2 During the 2024 through 2026 operating period, the Antwerp regional center (CC-ANTWERP) serviced both "
            "the active Antwerp North &amp; Port portfolio (ANTW-NOORD) and the closed Kempen legacy runoff portfolio "
            "(RUNOFF-KEM). Because RUNOFF-KEM is held to maturity in run-off, it is excluded from external debt-buyer "
            "bidding for 2027 while remaining part of CC-ANTWERP's historical shared operating base.",
            body,
        ),
        Spacer(1, 2.0),
        KeepTogether([
            Paragraph("1.3 Regional Center Portfolio Assignments", h2),
            _grid([
                ["Cost Center", "Operating Hub", "Operations Lead", "Assigned Portfolios", "2027 Sale Scope"],
                ["CC-WALLONIA", "Liege", "Nathalie Deckers", "LUIK-MAAS, CHAR-SAMB", "Both Active"],
                ["CC-FLANDERS-W", "Ghent", "Magda Verbist", "GENT-LEIE, BRUG-KUST", "Both Active"],
                ["CC-BRABANT", "Leuven", "Thomas Devos", "LEUV-BRAB, NAMU-ARDE", "Both Active"],
                ["CC-ANTWERP", "Antwerp", "Wouter Maertens", "ANTW-NOORD, RUNOFF-KEM", "ANTW-NOORD Only"],
            ], [30, 22, 32, 54, 38], cell, hdr),
        ]),
        Spacer(1, 3.0),
        Paragraph("2. Public Credit-Guarantee Partners and Servicing Administration", h2),
        Paragraph(
            "2.1 Eligible micro-SME and commercial installment facilities across Brabant-Schelde Kredietbank's "
            "Belgian regions may carry partial third-party credit guarantees issued by three public guarantee bodies: "
            "VLAIO-KMO (Flanders regional guarantee agency), SOWALFIN-REG (Wallonia regional guarantee agency), and "
            "FED-GARANTIE (federal participation fund). Because regional guarantee eligibility follows the borrower's "
            "registered enterprise seat rather than the originating branch cluster, multi-region commercial accounts "
            "in any portfolio may hold certificates from any of the three agencies. Under each agency's framework "
            "agreement, covered facilities undergo periodic administrative compliance refreshes and formal claim "
            "submission prior to guarantee payout.",
            body,
        ),
        Paragraph(
            "2.2 Following the core-ledger harmonization completed in early 2024, internal reporting standardized "
            "regional portfolio identifiers across Belgium while retaining historical regional code mappings for "
            "audit traceability. Enforcement actions follow Belgian civil procedure through twenty accredited "
            "regional servicing and judicial bailiff panels (PNL-*) per center; moving an active case dossier from "
            "one assigned panel to another constitutes a panel transfer.",
            body,
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "BSK_Collections_Operations_Charter_2026.pdf"),
        story2,
        title="BSK Operations Charter BSK-OPS-2026-11: Regional Collections Centers and Guarantee Governance",
        author="Wouter Maertens",
        subject="Regional Collections Center Governance and Credit-Guarantee Partners",
        created=dt.datetime(2026, 12, 14, 10, 5, 0, tzinfo=CET),
        modified=dt.datetime(2026, 12, 14, 16, 48, 0, tzinfo=CET),
        header="Brabant-Schelde Kredietbank NV | Operations Charter BSK-OPS-2026-11",
        footer="Credit Recovery Operations | Antwerp, Belgium | 2026-12-14",
        producer="LibreOffice 24.2",
    )

    # 3. Banking Distractor #3: Retail Branch Cash Vault Audit Summary (clearly out of scope)
    story3 = [
        Paragraph("BRABANT-SCHELDE KREDIETBANK NV | RETAIL OPERATIONS CONTROL", h2),
        Paragraph("2026 Retail Branch Physical Cash-Vault Count Summary", h1),
        Paragraph(
            "Issued: 2026-12-21 | Authority: Anne Janssens, Retail Branch Operations Control | Ghent, Belgium",
            body,
        ),
        Spacer(1, 3.0),
        Paragraph(
            "Annual physical cash-vault count audits were completed across all eighteen Belgian retail branches during "
            "Q4 2026 in accordance with National Bank of Belgium retail cash-handling controls. All eighteen branches "
            "closed within the EUR 500 physical variance tolerance.",
            body,
        ),
        Spacer(1, 2.0),
        _grid([
            ["Regional Retail Cluster", "Branches Audited", "Mean Vault Balance (EUR)", "Count Variance (EUR)", "Audit Status"],
            ["Antwerp & Campine", "5", "412,800", "+40.00", "Closed - Clean"],
            ["East & West Flanders", "5", "386,450", "-20.00", "Closed - Clean"],
            ["Brussels & Brabant", "4", "498,200", "0.00", "Closed - Clean"],
            ["Liege, Hainaut & Namur", "4", "341,900", "+15.00", "Closed - Clean"],
        ], [48, 28, 40, 32, 28], cell, hdr),
    ]
    officepdf.build(
        os.path.join(out_dir, "BSK_Branch_Cash_Vault_Audit_2026.pdf"),
        story3,
        title="2026 Retail Branch Physical Cash-Vault Count Summary",
        author="Anne Janssens",
        subject="Retail Branch Physical Cash-Vault Audit 2026",
        created=dt.datetime(2026, 12, 21, 8, 40, 0, tzinfo=CET),
        modified=dt.datetime(2026, 12, 21, 13, 15, 0, tzinfo=CET),
        header="Brabant-Schelde Kredietbank NV | Retail Operations Control",
        footer="Retail Branch Control | Ghent, Belgium | 2026-12-21",
        producer="LibreOffice 24.2",
    )

    print("Generated 3 ag_task12 v3 PDFs via officepdf.build.")


if __name__ == "__main__":
    generate_docs(os.path.join(os.path.dirname(HERE), "target"))
