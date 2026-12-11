#!/usr/bin/env python3
"""Generate all three PDF documents for ag_task1 v2 via officepdf.build (LibreOffice Writer 24.2).

Strict anti-leak discipline:
  - States ONLY governance WHAT rules, capital basis, accounting identities, and operational descriptions.
  - Zero statistical estimators, zero shrinkage/IV/control-function/square-root/hazard formulas.
  - Zero verbatim snake_case CSV column names.
  - Zero em dashes or en dashes.
"""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402


def _styles():
    navy = colors.HexColor("#1A365D")
    slate = colors.HexColor("#3D4E63")
    return dict(
        title=ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=14.0, leading=17.5, textColor=navy, spaceAfter=4),
        sub=ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=9.0, leading=12.0, textColor=slate, spaceAfter=8),
        h1=ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.5, leading=13.5, textColor=navy, spaceBefore=8.5, spaceAfter=3.0),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=9.1, leading=12.6, spaceAfter=4.0),
        bul=ParagraphStyle("Bul", fontName="Helvetica", fontSize=8.9, leading=12.4, leftIndent=14, spaceAfter=3.0),
        small=ParagraphStyle("Small", fontName="Helvetica-Oblique", fontSize=8.2, leading=10.8, textColor=slate, spaceBefore=6),
    )


def _build_policy_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("NORDHAVN SYSTEMATIC CAPITAL A/S", st["sub"]),
        Paragraph("2027 Quantitative Equity Sleeve Live-Deployment Policy (NSC-DEPLOY-2027)", st["title"]),
        Paragraph(
            "Document Ref: NSC-DEPLOY-2027  |  Approved: 14 December 2026  |  "
            "Issued by: Investment Risk & Trading Operations (Tine Bech, Copenhagen)",
            st["sub"],
        ),
        Paragraph("1. Evaluation Scope, Capital Basis, and Approval Hurdle", st["h1"]),
        Paragraph(
            "<b>1.1 Independent Sleeve Launch Rule:</b> As of 31 December 2026, each proposed dollar-neutral "
            "quantitative equity sleeve is evaluated independently for full calendar-year 2027 live production "
            "deployment (1 January through 31 December 2027) at a standardized sleeve capital allocation of "
            "<b>EUR 250.0 million</b> (structured 100 percent long and 100 percent short, i.e., EUR 250.0 million "
            "long gross exposure and EUR 250.0 million short gross exposure). A sleeve is designated "
            "<b>Approve for 2027 Live Deployment</b> if and only if its projected 2027 Net Expected Active Return "
            "is at least <b>4.50 percent per year</b> (inclusive). Any sleeve projecting strictly below 4.50 percent "
            "per year is designated <b>Hold in Research</b>. If zero sleeves clear the 4.50 percent hurdle, none are "
            "approved. Only sleeves marked as proposed for 2027 production (PROPOSED_2027) are in scope; superseded "
            "preliminary 2026 planning drafts (DRAFT_2026) are excluded.",
            st["body"],
        ),
        Paragraph(
            "<b>1.2 Exclusions from Sleeve Economic Evaluation:</b> Corporate office facilities and sustainability "
            "metrics, Copenhagen market-data vendor seat fees, and shared research compute cluster hosting charges "
            "are booked as firm-wide fixed partnership overhead and excluded from per-sleeve net active return.",
            st["body"],
        ),
        Paragraph("2. Net Expected Active Return Accounting Identity", st["h1"]),
        Paragraph(
            "For every eligible sleeve, projected 2027 Net Expected Active Return (expressed pre-management-fee in "
            "annualized percentage points of the EUR 250.0 million sleeve capital) equals expected gross active "
            "return minus expected execution cost minus expected short-leg financing cost:",
            st["body"],
        ),
        Paragraph(
            "<b>Net Expected Active Return (%) = Expected Gross Active Return (%) "
            "- Expected Execution Cost (%) - Expected Short-Leg Financing Cost (%)</b>",
            st["bul"],
        ),
        Paragraph(
            "<b>2.1 Expected 2027 Gross Active Return (% per year):</b> Expected 2027 annualized arithmetic gross "
            "active return (defined as 12 times expected monthly gross active return, pre-execution and pre-financing) "
            "of each sleeve's designated 2026 champion strategy configuration evaluated for forward live trading.",
            st["bul"],
        ),
        Paragraph(
            "<b>2.2 Expected 2027 Execution Cost (% per year):</b> Expected 2027 annualized total execution and "
            "implementation-shortfall cost at EUR 250.0 million sleeve capital, evaluated by scaling each sleeve's "
            "historical parent execution order sizes proportionally from pilot capital to EUR 250.0 million, "
            "weighting implementation shortfall by 2027 traded order notional, and multiplying by the sleeve's "
            "planned 2027 annual two-way traded notional turnover (total annual buys plus sells divided by sleeve capital).",
            st["bul"],
        ),
        Paragraph(
            "<b>2.3 Expected 2027 Short-Leg Financing Cost (% per year):</b> Expected 2027 annualized total cost of "
            "maintaining the sleeve's EUR 250.0 million target 2027 short basket across the full calendar year, "
            "explicitly encompassing both ongoing monthly prime-broker stock-loan borrow fees and any forced "
            "mandatory recall buy-in and replacement charges, weighted by target 2027 short-position notional and "
            "evaluated under total post-deployment market stock-loan utilization including Nordhavn Systematic "
            "Capital's EUR 250.0 million short demand.",
            st["bul"],
        ),
        Paragraph("3. Required Review Deliverables", st["h1"]),
        Paragraph(
            "The deployment review must be delivered in an Excel workbook carrying the launch approval calls, "
            "net expected active return, and all three underlying annualized rate components for every in-scope "
            "sleeve with full supporting backup, accompanied by a JSON deployment manifest for direct ingestion "
            "into Nordhavn Systematic Capital's order-management gate recording each sleeve's approval status "
            "and those three annual rate components.",
            st["body"],
        ),
        Paragraph(
            "Approved by Tine Bech (Head of Quantitative Portfolio Risk & Allocation) and Gert Schultz (Chief Investment Risk Officer), "
            "Nordhavn Systematic Capital A/S, Sundkrogsgade 21, 2100 Copenhagen, 14 December 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "NSC_Sleeve_Deployment_Policy_2027.pdf"),
        story,
        title="2027 Quantitative Equity Sleeve Live-Deployment Policy (NSC-DEPLOY-2027)",
        author="Tine Bech",
        subject="Nordhavn Systematic Capital 2027 Live Sleeve Deployment Governance Standard",
        header="Nordhavn Systematic Capital A/S  |  NSC-DEPLOY-2027",
        footer="Live-Deployment Policy (Effective 31 December 2026)",
        created=dt.datetime(2026, 12, 12, 10, 15, 0),
        modified=dt.datetime(2026, 12, 14, 15, 40, 0),
        producer="LibreOffice 24.2",
    )


def _build_handbook_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("NORDHAVN SYSTEMATIC CAPITAL A/S", st["sub"]),
        Paragraph("Quantitative Research, Execution, and Prime-Brokerage Operations Handbook (NSC-OPS-2026)", st["title"]),
        Paragraph(
            "Document Ref: NSC-OPS-2026  |  Revision 3: 9 December 2026  |  "
            "Maintained by: Trading Systems & Data Engineering (Jonna Nilsson, Copenhagen)",
            st["sub"],
        ),
        Paragraph("1. Archive Identifiers, Calendar Conventions, and Batch Exports", st["h1"]),
        Paragraph(
            "<b>1.1 Legacy Sleeve Code Migration:</b> Prior to 1 January 2024, internal research and prime-broker "
            "feeds tagged trading sleeves with numeric desk identifiers (NSC-S1 through NSC-S6). Following the "
            "January 2024 taxonomy upgrade, all sleeves migrated one-to-one to mnemonic codes (OREN-VAL, KATT-VOL, "
            "JYLL-QUAL, NORD-MOM, SKAG-REV, and BALT-CAR). Early Q1 2024 trade extracts and pre-2024 historical "
            "archives retain mixed legacy and canonical codes mapped through the firm's sleeve crosswalk table.",
            st["body"],
        ),
        Paragraph(
            "<b>1.2 Date Formats and Extract Replays:</b> Upstream execution gateways in Stockholm and Copenhagen "
            "emit a mixture of ISO calendar dates (YYYY-MM-DD) and European slash dates (DD/MM/YYYY) inside parent "
            "order blotters. Automated end-of-day settlement feeds occasionally replay identical parent-order or "
            "prime-broker invoice records carrying duplicate primary identifiers; downstream analytics retain one "
            "record per unique identifier.",
            st["body"],
        ),
        Paragraph("2. Research Backtest Grid and Champion Selection Registry", st["h1"]),
        Paragraph(
            "Quantitative research teams evaluate multiple candidate signal parameterizations per sleeve over "
            "the 120-month historical backtest window from January 2017 through December 2026. Monthly gross "
            "active returns for every candidate model tested in each sleeve are retained in the firm's historical "
            "trial archive alongside the active champion registry, which logs the top full-sample configuration "
            "designated for 2027 deployment review.",
            st["body"],
        ),
        Paragraph("3. Parent Execution Desk and Commingled Fund Capital Flows", st["h1"]),
        Paragraph(
            "Pilot live trading from 2024 through 2026 routes parent rebalance orders through Nordhavn Systematic "
            "Capital's multi-venue smart order router, logging realized arrival-price implementation shortfall in "
            "basis points, traded EUR notional, stock average daily volume, daily realized volatility, and quoted "
            "half-spread. Separately, Fund Accounting publishes the daily commingled-fund capital flow blotter "
            "recording daily net asset value, institutional LP subscriptions, and LP redemptions settled across "
            "the active sleeves.",
            st["body"],
        ),
        Paragraph("4. Prime-Broker Equity Finance, Lendable Supply, and Recall Notices", st["h1"]),
        Paragraph(
            "Short positions across Nordic and pan-European equities are financed through primary stock-loan "
            "agreements. Monthly prime-broker borrow invoices report each short position's EUR notional, market-wide "
            "stock-loan utilization percentage, days billed in the calendar month, and billed ongoing borrow fee "
            "in EUR. Positions held through month-end carry status HELD_FULL_MONTH. When beneficial owners recall "
            "loaned shares mid-month, the prime broker terminates the locate early (status RECALLED_MID_MONTH, "
            "billing ongoing borrow fees only for days open prior to termination) and issues a separate mandatory "
            "recall notice recording forced buy-in and replacement execution charges in EUR. Year-end stock-loan "
            "availability snapshots report total market lendable supply, external market borrowed inventory "
            "excluding Nordhavn Systematic Capital, and current pilot short balances alongside each sleeve's "
            "2027 target short basket.",
            st["body"],
        ),
        Paragraph(
            "Compiled by Jonna Nilsson (Trading Systems), Sofie Lauritsen (Prime-Brokerage Operations), "
            "Helge Norgaard (Research Engineering), and Laust Ravn (Fund Accounting), Copenhagen, 9 December 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "NSC_Trading_Operations_Handbook_2026.pdf"),
        story,
        title="Quantitative Research, Execution, and Prime-Brokerage Operations Handbook (NSC-OPS-2026)",
        author="Jonna Nilsson",
        subject="Nordhavn Systematic Capital Operational Data Systems and Workflows",
        header="Nordhavn Systematic Capital A/S  |  NSC-OPS-2026",
        footer="Trading Operations Handbook (Rev. 3, December 2026)",
        created=dt.datetime(2026, 12, 7, 9, 30, 0),
        modified=dt.datetime(2026, 12, 9, 14, 12, 0),
        producer="LibreOffice 24.2",
    )


def _build_distractor_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("NORDHAVN SYSTEMATIC CAPITAL A/S", st["sub"]),
        Paragraph("Copenhagen Office Facilities & Workplace Sustainability Review 2026", st["title"]),
        Paragraph(
            "Document Ref: NSC-FAC-2026  |  Issued: 19 November 2026  |  "
            "Prepared by: Workplace Services & Corporate Administration, Nordhavn",
            st["sub"],
        ),
        Paragraph("1. Headquarters Occupancy and Energy Performance", st["h1"]),
        Paragraph(
            "During 2026, Nordhavn Systematic Capital's 2,140 square meter waterfront office at Sundkrogsgade 21 "
            "averaged 78 percent weekday desk occupancy across 64 research, engineering, and operations staff. "
            "District heating consumption declined 6.4 percent year-over-year following automated thermostat "
            "scheduling on floors 4 and 5, while building electricity usage held flat at 148,200 kWh under "
            "100 percent certified Nordic wind power purchase contracts.",
            st["body"],
        ),
        Paragraph("2. Commuting, Catering, and Waste Diversion", st["h1"]),
        Paragraph(
            "An October 2026 staff mobility check recorded 58 percent bicycle commuting, 31 percent Copenhagen Metro "
            "M4 Nordhavn line commuting, and 11 percent electric or hybrid car usage. Canteen food-waste composting "
            "reached 84 percent diversion against the 80 percent municipal target, and paper printing dropped "
            "29 percent versus 2025. Planned 2027 facilities capital spend totals DKK 410,000 for acoustic meeting "
            "booths and indoor bicycle-locker expansion.",
            st["body"],
        ),
        Paragraph(
            "Prepared for internal corporate administration records, Copenhagen, 19 November 2026.",
            st["small"],
        ),
    ]
    officepdf.build(
        os.path.join(out_dir, "office_facilities_sustainability_2026.pdf"),
        story,
        title="Copenhagen Office Facilities & Workplace Sustainability Review 2026",
        author="Laust Ravn",
        subject="Workplace Facilities Energy and Commuting Annual Summary",
        header="Nordhavn Systematic Capital A/S  |  Workplace Services",
        footer="Corporate Facilities Review 2026",
        created=dt.datetime(2026, 11, 18, 13, 10, 0),
        modified=dt.datetime(2026, 11, 19, 16, 25, 0),
        producer="LibreOffice 24.2",
    )


def build_all_pdfs(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    _build_policy_pdf(out_dir)
    _build_handbook_pdf(out_dir)
    _build_distractor_pdf(out_dir)


if __name__ == "__main__":
    build_all_pdfs(os.path.join(TASK_DIR, "target"))
    print("DOCS OK: 3 PDFs written via officepdf.build")
