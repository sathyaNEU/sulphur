#!/usr/bin/env python3
"""Generate all three 1-page PDF documents for ag_task1 v4 via officepdf.build (LibreOffice Writer).

Strict anti-leak & anti-template discipline:
  - Zero house-template PDF filenames (no '2027' + 'Standard/Charter/Manual/Policy/Protocol').
  - Zero statistical methods, formulas, or verbatim snake_case column names.
  - Zero em dashes or en dashes.
  - Distinct pre-as-of Asia/Singapore timestamps.
"""
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import officepdf  # noqa: E402

SGT = ZoneInfo("Asia/Singapore")


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#4A5568")
    return dict(
        sub=ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=8.8, leading=11.5, textColor=slate, spaceAfter=3),
        title=ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=13.5, leading=16.5, textColor=navy, spaceAfter=4),
        meta=ParagraphStyle("Meta", fontName="Helvetica-Oblique", fontSize=8.4, leading=11.0, textColor=slate, spaceAfter=7),
        h1=ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.0, leading=12.8, textColor=navy, spaceBefore=7.0, spaceAfter=2.5),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=8.9, leading=12.1, spaceAfter=3.6),
        bul=ParagraphStyle("Bul", fontName="Helvetica", fontSize=8.7, leading=11.8, leftIndent=13, spaceAfter=2.4),
        foot=ParagraphStyle("Foot", fontName="Helvetica-Oblique", fontSize=8.0, leading=10.4, textColor=slate, spaceBefore=6),
    )


def _build_ic_brief(out_dir):
    st = _styles()
    story = [
        Paragraph("TELOK AYER ENDOWMENT FOUNDATION  |  TRUSTEE INVESTMENT COMMITTEE", st["sub"]),
        Paragraph("Mandate Evaluation Memorandum: Equity Volatility-Overlay Renewal", st["title"]),
        Paragraph(
            "Memorandum Ref: TAEF-IC-1218  |  Date: 18 December 2026  |  "
            "Prepared by: Chandani Garg, Director of Endowment Risk and Derivatives",
            st["meta"],
        ),
        Paragraph("1. Decision Scope and Binding Proposals", st["h1"]),
        Paragraph(
            "Ahead of the 1 January 2027 contract renewal, the Trustee Investment Committee will select a single "
            "annual volatility-overlay mandate for Telok Ayer Endowment Foundation's SGD 480 million global-Asian "
            "equity portfolio. Only the five binding December 2026 dealer submissions (Harbour Dispersion Overlay, "
            "Shenton Tail Protector, Equatorial Dynamic Corridor, Marina Variance Shield, and Straits Calendar Collar) "
            "are eligible for award. Any withdrawn October 2026 preliminary RFP submission is excluded. All projections "
            "cover the full operating year from 1 January 2027 through 31 December 2027 using closed market, trading, "
            "and clearing archives through 31 December 2026. Estimates should be as accurate as the closed archives support.",
            st["body"],
        ),
        Paragraph("2. Economic Cost Identity and Selection Rule", st["h1"]),
        Paragraph(
            "Proposals are ranked on total projected 2027 economic cost to the Endowment in Singapore dollars "
            "(SGD millions, undiscounted). The Committee will recommend the single binding proposal with the lowest "
            "total projected 2027 economic cost, defined as the additive sum of four mutually exclusive components:",
            st["body"],
        ),
        Paragraph(
            "- Fixed structuring fee: the binding annual dealer management and structuring fee filed per proposal.",
            st["bul"],
        ),
        Paragraph(
            "- Projected 2027 variance-carry cost: each proposal's contracted variance-notional multiplier times "
            "projected summed daily realized annualized variance across its scheduled 2027 Singapore trading-date "
            "coverage windows, divided by 1,000 (SGD millions).",
            st["bul"],
        ),
        Paragraph(
            "- Projected 2027 forward skew-basis cost: each proposal's contracted 2027 equity sleeve weights applied "
            "to the SGD 480 million endowment base, valued at portfolio constituent positioning entering 2027 as of "
            "the 31 December 2026 (Q4 2026) quarterly close and priced off the 31 December 2026 closing 2027 forward "
            "market strip. Annualized basis points convert to SGD millions as Notional times basis points divided by 10,000.",
            st["bul"],
        ),
        Paragraph(
            "- Projected 2027 market-data feed-interruption cost: full endowment-level direct financial losses incurred "
            "across trading, hedging, and clearing operations under each proposal's designated live volatility-surface "
            "feed tier. Internal technology staff overhead, office utilities, philanthropic grant disbursements, and "
            "flat vendor subscription fees already embedded inside each proposal's fixed structuring fee are excluded.",
            st["bul"],
        ),
        Paragraph("3. Data Governance and Reporting Deliverables", st["h1"]),
        Paragraph(
            "All operational records must be deduplicated on unique primary identifiers, conformed to a common calendar "
            "date format, and aligned to annualized basis points prior to modeling. The review package comprises a linked "
            "Excel workbook opening on the recommended mandate, full ranking, and all three cost components in SGD millions, "
            "accompanied by a concise Trustee Investment Committee slide deck opening on the selected mandate.",
            st["body"],
        ),
        Paragraph(
            "Approved for circulation to the Trustee Investment Committee by Natasha Grant, Committee Chair, 18 December 2026.",
            st["foot"],
        ),
    ]
    out_path = os.path.join(out_dir, "IC_Mandate_Selection_Brief.pdf")
    created = dt.datetime(2026, 12, 18, 10, 15, 0, tzinfo=SGT)
    modified = dt.datetime(2026, 12, 18, 15, 42, 0, tzinfo=SGT)
    officepdf.build(
        out_path,
        story,
        title="Mandate Evaluation Memorandum: Equity Volatility-Overlay Renewal",
        author="Chandani Garg",
        subject="Telok Ayer Endowment Foundation Mandate Evaluation Terms",
        footer="Telok Ayer Endowment Foundation  |  TAEF-IC-1218",
        created=created,
        modified=modified,
        margin_mm=16,
        top_mm=15,
        bottom_mm=14,
    )
    return out_path


def _build_architecture_note(out_dir):
    st = _styles()
    story = [
        Paragraph("TELOK AYER ENDOWMENT FOUNDATION  |  QUANTITATIVE TRADING OPERATIONS", st["sub"]),
        Paragraph("Trading Floor Infrastructure and Clearing Operations Note", st["title"]),
        Paragraph(
            "Operations Note: TAEF-OPS-1231  |  Date: 31 December 2026  |  "
            "Prepared by: Clifford Woodward, Head of Quantitative Trading Operations",
            st["meta"],
        ),
        Paragraph("1. Volatility-Surface Market-Data Bus", st["h1"]),
        Paragraph(
            "The Foundation's derivatives operations run on a shared live volatility-surface pricing bus that feeds "
            "three operational functions: the collar-roll execution desk, the automated intraday delta-hedging router, "
            "and the Central Counterparty (CCP) margin collateral optimizer. Market Data Engineering continuously monitors "
            "four external feed architectures (Direct SGX Multicast, Dual-Feed Redundant, Consolidated Vendor A, and "
            "Dealer-Polled Composite). During 2024 through 2026, live production rotated across the four feed tiers on "
            "a monthly schedule while uptime telemetry logged every interruption across all four tiers.",
            st["body"],
        ),
        Paragraph("2. Q2-Q3 2026 Collar-roll fallback shadow exercise", st["h1"]),
        Paragraph(
            "Between April and September 2026, Quantitative Trading conducted a 400-window randomized shadow fallback "
            "exercise restricted to the collar-roll execution desk. During randomly assigned treatment windows of 1.0 to "
            "2.5 hours, the collar-roll pricer switched from live volatility-surface marks to static fallback quotes, "
            "while control windows retained live marks. Realized execution slippage, trade notional, and concurrent "
            "session volatility were recorded for each window alongside normal production collar-roll session logs.",
            st["body"],
        ),
        Paragraph("3. Intraday Delta-Hedging Sessions and CCP Variation Margin Settlement", st["h1"]),
        Paragraph(
            "The automated intraday delta-hedging router rebalances the Endowment's eight regional equity sleeves across "
            "four daily Singapore trading sessions (AM_OPEN, MIDDAY, PM_EARLY, PM_CLOSE), recording trade notional, "
            "realized session volatility, active production feed tier, and execution slippage in SGD thousands. "
            "Separately, the Foundation clears listed and centrally cleared derivatives across three clearing accounts "
            "(Clearing Account Alpha, Clearing Account Beta, and Clearing Account Gamma). Under standard Singapore "
            "clearinghouse settlement rules, daily variation-margin calls settle on T+1 business-day morning against "
            "prior-day market valuation snapshots.",
            st["body"],
        ),
        Paragraph("4. Market-Data Governance and Year-End Close", st["h1"]),
        Paragraph(
            "Market Data Operations maintains the Foundation's closed historical equity-index variance series, ASEAN "
            "exchange settlement calendars, single-name option skew quotes, quarterly dealer positioning snapshots, "
            "and macro curve archives through the 31 December 2026 close for annual Investment Committee oversight.",
            st["body"],
        ),
        Paragraph(
            "Reviewed by Ronald Simpson, Clearing Operations Lead, and Leslie Watkins, Market Data Systems Manager.",
            st["foot"],
        ),
    ]
    out_path = os.path.join(out_dir, "Trading_Desk_Architecture_Note.pdf")
    created = dt.datetime(2026, 12, 31, 11, 20, 0, tzinfo=SGT)
    modified = dt.datetime(2026, 12, 31, 16, 5, 0, tzinfo=SGT)
    officepdf.build(
        out_path,
        story,
        title="Trading Floor Infrastructure and Clearing Operations Note",
        author="Clifford Woodward",
        subject="Telok Ayer Endowment Foundation Trading Operations Briefing",
        footer="Telok Ayer Endowment Foundation  |  TAEF-OPS-1231",
        created=created,
        modified=modified,
        margin_mm=16,
        top_mm=15,
        bottom_mm=14,
    )
    return out_path


def _build_distractor_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("TELOK AYER ENDOWMENT FOUNDATION  |  PHILANTHROPIC PROGRAMMES", st["sub"]),
        Paragraph("2026 Community Grants and Civic Fellowship Annual Summary", st["title"]),
        Paragraph(
            "Annual Programme Digest: TAEF-GR-2026  |  Date: 4 December 2026  |  "
            "Prepared by: Daksha Garde, Grants Committee Secretary",
            st["meta"],
        ),
        Paragraph("1. Grantmaking Distribution Overview", st["h1"]),
        Paragraph(
            "During calendar year 2026, Telok Ayer Endowment Foundation awarded SGD 18.4 million across 120 community "
            "grants supporting maritime heritage archives, primary-school science laboratories, neighborhood elder-care "
            "mobility shuttles, and independent coastal ecology fellowships across Singapore's five community districts. "
            "All disbursements were funded from the Foundation's annual distribution spending pool and administered "
            "separately from investment-office portfolio management.",
            st["body"],
        ),
        Paragraph("2. Programme Highlights and Recipient Outcomes", st["h1"]),
        Paragraph(
            "- Civic Education and STEM Laboratories (42 awards, SGD 6.8 million): Equipped 19 secondary schools "
            "with shared robotics benches and funded after-school numeracy tutoring for 2,340 students.",
            st["bul"],
        ),
        Paragraph(
            "- Coastal Heritage and Public Archives (31 awards, SGD 4.9 million): Digitized 14,200 maritime trade "
            "ledgers and restored four shophouse community reading rooms in Tanjong Pagar and Tiong Bahru.",
            st["bul"],
        ),
        Paragraph(
            "- Neighbourhood Health and Senior Mobility (47 awards, SGD 6.7 million): Supported 68,500 subsidized "
            "clinic escort trips and weekend physiotherapy workshops run by partner voluntary welfare groups.",
            st["bul"],
        ),
        Paragraph("3. Office Administration and Sustainability Note", st["h1"]),
        Paragraph(
            "Foundation secretariat operating costs remained 3.2 percent below the 2026 administrative budget following "
            "LED lighting retrofits and chilled-water air-conditioning schedule optimization at the Robinson Road "
            "secretariat suite. Detailed daily electricity and water utility meters are archived in the secretariat "
            "administration folder for routine sustainability reporting.",
            st["body"],
        ),
        Paragraph(
            "Compiled by Daksha Garde and Dhriti Upadhyay, Grants Administration, 4 December 2026.",
            st["foot"],
        ),
    ]
    out_path = os.path.join(out_dir, "trustee_grant_committee_summary_2026.pdf")
    created = dt.datetime(2026, 12, 4, 11, 5, 0, tzinfo=SGT)
    modified = dt.datetime(2026, 12, 4, 14, 50, 0, tzinfo=SGT)
    officepdf.build(
        out_path,
        story,
        title="2026 Community Grants and Civic Fellowship Annual Summary",
        author="Daksha Garde",
        subject="Telok Ayer Endowment Foundation Philanthropic Programme Digest",
        footer="Telok Ayer Endowment Foundation  |  TAEF-GR-2026",
        created=created,
        modified=modified,
        margin_mm=16,
        top_mm=15,
        bottom_mm=14,
    )
    return out_path


def build_pdfs(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    return [
        _build_ic_brief(out_dir),
        _build_architecture_note(out_dir),
        _build_distractor_pdf(out_dir),
    ]


if __name__ == "__main__":
    build_pdfs(os.path.join(TASK_DIR, "target"))
