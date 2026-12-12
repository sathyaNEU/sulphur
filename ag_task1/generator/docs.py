#!/usr/bin/env python3
"""Generate all three 1-page PDF documents for ag_task1 v5 via officepdf.build (LibreOffice Writer).

Strict anti-leak & anti-template discipline:
  - Zero house-template PDF filenames (no '2027' + 'Standard/Charter/Manual/Policy/Protocol').
  - Zero statistical methods, formulas, or verbatim snake_case column names.
  - Zero mention of B3 BTC lending balances, audit-intensity asymmetry, or resting-book depletion.
  - Zero em dashes or en dashes.
  - Distinct pre-as-of America/Sao_Paulo timestamps.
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

BRT = ZoneInfo("America/Sao_Paulo")


def _styles():
    navy = colors.HexColor("#143642")
    slate = colors.HexColor("#4A5568")
    return dict(
        sub=ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=8.8, leading=11.5, textColor=slate, spaceAfter=3),
        title=ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=13.2, leading=16.2, textColor=navy, spaceAfter=4),
        meta=ParagraphStyle("Meta", fontName="Helvetica-Oblique", fontSize=8.4, leading=11.0, textColor=slate, spaceAfter=7),
        h2=ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=10.2, leading=13.0, textColor=navy, spaceBefore=6, spaceAfter=3),
        body=ParagraphStyle("Body", fontName="Helvetica", fontSize=8.9, leading=12.4, textColor=colors.HexColor("#1A202C"), spaceAfter=4),
        bullet=ParagraphStyle("Bullet", fontName="Helvetica", fontSize=8.7, leading=12.0, leftIndent=12, firstLineIndent=-8, textColor=colors.HexColor("#1A202C"), spaceAfter=2.5),
    )


def _p(text, style):
    return Paragraph(text, style)


def build_allocation_memo(out_dir):
    st = _styles()
    story = [
        _p("PINHEIROS ELECTRONIC TRADING S.A. | SAO PAULO, BRAZIL", st["sub"]),
        _p("Investment Committee Capital Allocation Mandate (CY 2027)", st["title"]),
        _p("Ref: PET-IC-2026-12 | Effective Date: 18 December 2026 | Approved by: Melissa Camargo (Managing Director) and Diogo Cardoso (Chair, Capital Allocation Committee)", st["meta"]),
        _p("1. Mandate Scope, Budget, and Funding Slots", st["h2"]),
        _p(
            "Ahead of the 1 January 2027 trading year, Pinheiros Electronic Trading S.A. is allocating a BRL 300 million "
            "systematic Brazilian equity capital budget across eligible active proposals. The budget supports two equal "
            "BRL 150 million live strategy sleeves designated as Funded (ranks #1 and #2 among eligible proposals), plus "
            "one third-ranked eligible runner-up designated as Reserve for mid-year deployment if capital opens. "
            "Evaluation is restricted strictly to active December 2026 strategy proposals; withdrawn prior pilots "
            "and general corporate administration or office overhead fall outside trading strategy economics and "
            "must be excluded. All historical operational archives are closed through 31 December 2026.",
            st["body"],
        ),
        _p("2. Valuation Basis, Eligibility Hurdle, and Net Strategy Return Identity", st["h2"]),
        _p(
            "Each active strategy is evaluated independently over calendar year 2027 (250 B3 regular trading sessions) "
            "on an undiscounted BRL millions basis against an inclusive minimum annual net return hurdle of 9 percent "
            "on BRL 150 million sleeve capital (exact BRL equivalent filed in the active proposal terms). Any strategy "
            "projecting below that hurdle is ineligible for both Funded and Reserve slots. Projected 2027 Net Strategy "
            "Return follows the exact additive identity:",
            st["body"],
        ),
        _p(
            "<b>Net Strategy Return (BRL M) = Projected Gross Alpha - Projected Adverse-Selection Drag "
            "- Projected Unfilled-Order Opportunity Drag - Annual Platform Fee</b>",
            st["bullet"],
        ),
        _p(
            "- <b>Projected Gross Alpha (BRL M):</b> Expected calendar-year 2027 realized daily alpha across all "
            "250 B3 trading sessions on BRL 150 million sleeve capital (250 sessions times expected daily alpha in "
            "basis points divided by 10,000 times BRL 150 million).",
            st["bullet"],
        ),
        _p(
            "- <b>Projected Adverse-Selection Drag (BRL M):</b> Expected calendar-year 2027 five-minute post-fill "
            "markout cost across each strategy's scheduled 2027 constituent basket (sum of planned constituent notional "
            "times expected five-minute markout in basis points divided by 10,000), valued under the 31 December 2026 "
            "forward market curve assumptions filed in the proposal schedule.",
            st["bullet"],
        ),
        _p(
            "- <b>Projected Unfilled-Order Opportunity Drag (BRL M):</b> Expected calendar-year 2027 opportunity cost "
            "on unexecuted child-order volume across each strategy's planned 2027 intraday execution wave schedule "
            "(sum over 250 sessions and 8 daily bars of unexecuted volume times post-bar opportunity drift in basis "
            "points divided by 10,000).",
            st["bullet"],
        ),
        _p(
            "- <b>Annual Platform Fee (BRL M):</b> Fixed contractual 2027 colocation, connectivity, and exchange "
            "routing charge per strategy from the active proposal schedule.",
            st["bullet"],
        ),
        _p("3. Required Committee Deliverables", st["h2"]),
        _p(
            "Deliver a linked Excel workbook opening on the 2027 funding recommendation, full six-strategy net return "
            "bridge, ranking against the 9 percent net return hurdle, and supporting component schedules, accompanied by a "
            "treasury CSV schedule listing each active strategy's rank, funding status (Funded, Reserve, or Rejected), "
            "allocated capital, component bridge, and projected 2027 net return in BRL millions.",
            st["body"],
        ),
    ]
    out_path = os.path.join(out_dir, "Investment_Committee_Allocation_Memo.pdf")
    officepdf.build(
        out_path,
        story,
        title="Investment Committee Capital Allocation Mandate (CY 2027)",
        author="Melissa Camargo",
        subject="CY 2027 Systematic Equity Budget Allocation Mandate",
        footer="Pinheiros Electronic Trading S.A. | Ref PET-IC-2026-12",
        created=dt.datetime(2026, 12, 18, 16, 40, 0, tzinfo=BRT),
        modified=dt.datetime(2026, 12, 18, 17, 5, 0, tzinfo=BRT),
    )


def build_desk_briefing(out_dir):
    st = _styles()
    story = [
        _p("PINHEIROS ELECTRONIC TRADING S.A. | EXECUTION OPERATIONS", st["sub"]),
        _p("Trading Operations Desk Briefing: B3 Session Clock and Archive Conventions", st["title"]),
        _p("Ref: PET-OPS-2026-44 | Date: 23 December 2026 | Prepared by: Bento Carvalho (Head of Execution Operations) and Sarah Ramos (Equity Risk Lead)", st["meta"]),
        _p("1. B3 Regular Trading Session and Intraday Execution Bars", st["h2"]),
        _p(
            "All domestic Brazilian equity strategies execute during the regular B3 cash-equity session from 10:00 "
            "to 17:00 Brasilia Time (BRT), equal to 7.0 continuous trading hours or 1.0 trading day. For intraday "
            "smart-order-router scheduling and post-trade reporting, each session is divided into eight uniform "
            "execution bars (Bar 1 through Bar 8, 52.5 minutes per bar). Order-book bar archives span calendar years "
            "2024 through 2026 (750 B3 business days), recording lit market volume, intraday volatility, submitted "
            "child-order slices, executed fills, unfilled residual volume, and post-bar opportunity drift in basis points.",
            st["body"],
        ),
        _p("2. Sub-Sleeve Signal Audits and Institutional Fill Logging", st["h2"]),
        _p(
            "Each candidate equity strategy operates across ten independent sector sub-sleeves (pods P01 through P10). "
            "The desk signal-audit system records pod-level performance snapshots over 2023 through 2026 (1,000 B3 "
            "trading sessions). Each audit row logs exact session timestamps, continuous trading-day coordinates, "
            "observed regime state (BENIGN or CROWDED), and instantaneous daily alpha. Prior to a 2024 reporting "
            "standardization, a subset of 2023 audit rows logged daily alpha in percentage points per day rather than "
            "basis points per day; every row carries an explicit unit field.",
            st["body"],
        ),
        _p(
            "Institutional equity execution fills over 2023 through 2026 log trade dates, strategy identifiers, "
            "B3 ticker codes, order side (BUY or SELL), filled notional in BRL thousands, trailing 20-day realized "
            "stock volatility in percent, and five-minute post-fill markout in basis points. Upstream vendor exports "
            "occasionally mix ISO dates with Brazilian DD/MM/YYYY formatting and may contain exact duplicate export "
            "identifiers following end-of-day batch retries.",
            st["body"],
        ),
        _p("3. 2027 Strategy Allocation Schedule Scope", st["h2"]),
        _p(
            "Active 2027 proposals commit each strategy to BRL 3,300 million in planned annual gross equity turnover "
            "distributed across a 160-ticker constituent basket (equal BRL 20.625 million planned notional per ticker) "
            "and a fixed eight-bar daily child-order wave profile. Proposals are submitted under canonical strategy "
            "names matching the 2023-2026 historical desk archives.",
            st["body"],
        ),
    ]
    out_path = os.path.join(out_dir, "Trading_Operations_Desk_Briefing.pdf")
    officepdf.build(
        out_path,
        story,
        title="Trading Operations Desk Briefing: B3 Session Clock and Archive Conventions",
        author="Bento Carvalho",
        subject="B3 Execution Session Clock and Desk Logging Reference",
        footer="Pinheiros Electronic Trading S.A. | Ref PET-OPS-2026-44",
        created=dt.datetime(2026, 12, 23, 11, 10, 0, tzinfo=BRT),
        modified=dt.datetime(2026, 12, 23, 11, 25, 0, tzinfo=BRT),
    )


def build_facilities_distractor(out_dir):
    st = _styles()
    story = [
        _p("PINHEIROS ELECTRONIC TRADING S.A. | WORKPLACE ADMINISTRATION", st["sub"]),
        _p("Sao Paulo Office Facilities and Lease Review (2026)", st["title"]),
        _p("Ref: PET-ADM-2026-09 | Date: 18 November 2026 | Prepared by: Alice Pinto (Workplace Operations Manager) and Marcelo Nunes (Facilities Coordinator)", st["meta"]),
        _p("1. Faria Lima Floorplate and Building Operations", st["h2"]),
        _p(
            "During 2026, Pinheiros Electronic Trading S.A. occupied 1,420 square meters across the 14th floor of "
            "Edificio Brigadeiro Faria Lima Plaza in Sao Paulo. Annual base commercial rent indexed to IGP-M totaled "
            "BRL 2.84 million, accompanied by BRL 412,000 in condominium maintenance charges, security desk access "
            "control, and backup diesel power unit testing across 12 monthly cycles.",
            st["body"],
        ),
        _p("2. HVAC Maintenance, Pantry Services, and Ergonomic Refresh", st["h2"]),
        _p(
            "Quarterly chiller inspections achieved 99.7% uptime across the trading floor and conference suites. "
            "Workplace administration replaced 28 ergonomic task chairs, renewed coffee and catering supply contracts "
            "through June 2027, and consolidated courier and office stationery vendors under annual master agreements. "
            "Monthly staff commuter benefits (vale-transporte) remained within the approved BRL 19,500 monthly "
            "administrative budget.",
            st["body"],
        ),
        _p("3. 2027 Administrative Priorities", st["h2"]),
        _p(
            "No floor expansion is scheduled for 2027. Facilities capital expenditure is limited to LED lighting "
            "ballast replacement in meeting rooms and standard annual fire-brigade certification with Sao Paulo "
            "municipal authorities in March 2027, following receipt of building management's revised condominium "
            "maintenance schedule in January.",
            st["body"],
        ),
    ]
    out_path = os.path.join(out_dir, "Sao_Paulo_Facilities_Review.pdf")
    officepdf.build(
        out_path,
        story,
        title="Sao Paulo Office Facilities and Lease Review (2026)",
        author="Alice Pinto",
        subject="2026 Sao Paulo Office Lease and Facilities Summary",
        footer="Pinheiros Electronic Trading S.A. | Ref PET-ADM-2026-09",
        created=dt.datetime(2026, 11, 18, 14, 5, 0, tzinfo=BRT),
        modified=dt.datetime(2026, 11, 18, 14, 15, 0, tzinfo=BRT),
    )


def build_all_docs(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    build_allocation_memo(out_dir)
    build_desk_briefing(out_dir)
    build_facilities_distractor(out_dir)


if __name__ == "__main__":
    build_all_docs(os.path.join(TASK_DIR, "target"))
    print("Built 3 PDFs cleanly.")
