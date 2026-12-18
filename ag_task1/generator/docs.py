#!/usr/bin/env python3
"""Generate the 3 authentic LibreOffice Writer PDFs for ag_task1 v6 via officepdf.build:
1. Mandate_Capacity_Policy_2027.pdf       (governing WHAT policy; zero statistical/method hints)
2. B3_PUMA_OMS_Release_Note_2024.pdf      (factual July-2024 OMS unit cutover & Ash Wednesday schedule)
3. Tesouro_Direto_Yield_Bulletin_2026.pdf (unlabelled domain-native Brazilian sovereign bond distractor)
"""
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))
import officepdf  # noqa: E402

BRT = ZoneInfo("America/Sao_Paulo")
NAVY = colors.HexColor("#1B365D")
SLATE = colors.HexColor("#4A5568")
DARK = colors.HexColor("#1A202C")


def _styles():
    return {
        "kicker": ParagraphStyle("kicker", fontName="Helvetica-Bold", fontSize=8.0, textColor=SLATE, spaceBefore=0, spaceAfter=2),
        "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=14.0, textColor=NAVY, spaceBefore=0, spaceAfter=4),
        "meta": ParagraphStyle("meta", fontName="Helvetica", fontSize=8.3, textColor=SLATE, spaceBefore=0, spaceAfter=6),
        "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=10.2, textColor=NAVY, spaceBefore=7, spaceAfter=3),
        "body": ParagraphStyle("body", fontName="Helvetica", fontSize=8.9, textColor=DARK, spaceBefore=0, spaceAfter=4),
        "small": ParagraphStyle("small", fontName="Helvetica", fontSize=8.0, textColor=SLATE, spaceBefore=3, spaceAfter=2),
        "th": ParagraphStyle("th", fontName="Helvetica-Bold", fontSize=8.1, textColor=NAVY, spaceBefore=0, spaceAfter=0),
        "td": ParagraphStyle("td", fontName="Helvetica", fontSize=8.1, textColor=DARK, spaceBefore=0, spaceAfter=0),
    }


def _P(txt, st):
    return Paragraph(txt, st)


def build_policy_pdf(target_dir):
    s = _styles()
    story = [
        _P("PINHEIROS ASSET MANAGEMENT S.A. | INVESTMENT RISK GOVERNANCE", s["kicker"]),
        _P("CY 2027 Mandate Capacity Ceiling Policy: Pinheiros IBrX-Alpha Master FIM", s["title"]),
        _P(
            "<b>Document Ref:</b> PAM-RC-2027-01  |  <b>Issue Date:</b> 18 December 2026  |  "
            "<b>As-Of Valuation Date:</b> 31 December 2026<br/>"
            "<b>Issued By:</b> Mateus Vasconcelos, Chief Investment Risk Officer  |  "
            "<b>Recipients:</b> Fund Governance Trustees and Quantitative Risk Team",
            s["meta"],
        ),
        _P("1. Mandate Decision and Scope", s["h2"]),
        _P(
            "Before opening the CY 2027 institutional subscription window, Pinheiros Asset Management S.A. must set one "
            "binding CY 2027 assets under management (AUM) deployment ceiling K* for its flagship dollar-neutral Brazilian "
            "equity fund, Pinheiros IBrX-Alpha Master FIM. The trustees authorize seven discrete AUM capacity tiers: "
            "BRL 100M, BRL 150M, BRL 200M, BRL 250M, BRL 300M, BRL 350M, and BRL 400M. All projections are valued as of "
            "31 December 2026 under the official CY 2027 B3 annualization convention of 250 trading sessions.",
            s["body"],
        ),
        _P(
            "Scope covers direct Pinheiros IBrX-Alpha Master FIM Brazilian equity trading economics only: mandate active "
            "risk, equity execution costs, and fixed equity platform charges. External Brazilian sovereign fixed-income "
            "bulletins (Tesouro Direto) and listed real-estate fund (FII) dividend schedules circulated on the shared "
            "research portal lie outside this equity mandate and are excluded from all capacity calculations.",
            s["body"],
        ),
        _P("2. Net Information Ratio Standard and Ceiling Selection Rule", s["h2"]),
        _P(
            "Each authorized capacity tier K (in BRL millions) is scored on its projected CY 2027 annualized Net Information "
            "Ratio, defined as annualized post-cost net active alpha (bps/yr of AUM) divided by projected CY 2027 annualized "
            "active return volatility sigma_active_2027(K) (bps/yr):",
            s["body"],
        ),
        _P(
            "<b>Net_IR(K) = [ Gross_Alpha_Charter - Adverse_Selection_Drag(K) - Unfilled_Order_Drag(K) - Fixed_Platform_Fee(K) ] "
            "/ Active_Volatility_2027(K)</b>",
            s["body"],
        ),
        _P(
            "<b>Binding Ceiling Rule:</b> Commit to the highest authorized tier K* such that projected CY 2027 Net_IR(K) "
            "meets or exceeds the inclusive minimum mandate floor of <b>1.00</b> at K* and at every lower authorized tier "
            "(all K <= K*). Tiers are evaluated on unrounded Net_IR(K) values.",
            s["body"],
        ),
        KeepTogether([
            _P("3. Charter Economic Parameters (Filed in pinheiros_2027_capacity_plan.xlsx)", s["h2"]),
            Table(
                [
                    [_P("Parameter", s["th"]), _P("Policy Value", s["th"]), _P("Basis and Operational Definition", s["th"])],
                    [_P("Gross Alpha Charter Target", s["td"]), _P("1,600.0 bps/yr", s["td"]), _P("Validated pre-cost systematic signal research alpha (16.00%/yr)", s["td"])],
                    [_P("Fixed Equity Platform Fee", s["td"]), _P("BRL 2.00M/yr", s["td"]), _P("B3 DMA, colocation, and clearing overhead (20,000 / K bps/yr)", s["td"])],
                    [_P("Planned Annual Gross Turnover", s["td"]), _P("12.0x AUM/yr", s["td"]), _P("Two-way equity rebalancing volume across each tier's target basket (6.0x per side, matching the 250-session daily wave schedule)", s["td"])],
                    [_P("CY 2027 Trading Sessions", s["td"]), _P("250 sessions", s["td"]), _P("Official B3 annualization convention for calendar year 2027", s["td"])],
                    [_P("Inclusive Minimum Net IR Floor", s["td"]), _P("1.00", s["td"]), _P("Must hold at K* and every lower authorized tier K <= K*", s["td"])],
                ],
                colWidths=[150, 95, 240],
            ),
        ]),
        _P("4. Required Cost and Risk Components", s["h2"]),
        _P(
            "Each tier's CY 2027 capacity assessment must quantify three forward components in annualized bps/yr of AUM "
            "consistent with the target portfolio allocations, execution baskets, and intraday trading schedules filed in "
            "the CY 2027 capacity plan: (i) projected 2027 annualized active return volatility sigma_active_2027(K); "
            "(ii) projected 2027 post-fill five-minute adverse-selection markout drag c_adv(K) at 12.0x annual gross turnover; "
            "and (iii) projected 2027 intraday unfilled-order opportunity drag c_unfill(K) across the tier's scheduled "
            "buy and sell execution waves. Each tier's filed daily BUY and SELL wave schedule in pinheiros_2027_capacity_plan.xlsx "
            "executes across all 250 CY 2027 B3 trading sessions, aggregating identically to 12.0x planned annual gross two-way "
            "turnover (6.0x per side). Fixed platform overhead scales inversely with AUM as 20,000 / K bps/yr. "
            "CY 2027 forward active-risk and execution-cost projections evaluate equity volatility and rate-curve slope at "
            "the year-end forward benchmarks filed in pinheiros_2027_capacity_plan.xlsx.",
            s["body"],
        ),
        _P(
            "Sign-off: Mateus Vasconcelos (Chief Investment Risk Officer) | Reviewed by Natalia Silveira (Head of Portfolio Compliance), "
            "Pinheiros Asset Management S.A., Av. Brigadeiro Faria Lima 3729, Sao Paulo - SP.",
            s["small"],
        ),
    ]
    created = dt.datetime(2026, 12, 18, 16, 12, 0, tzinfo=BRT)
    modified = dt.datetime(2026, 12, 18, 16, 44, 0, tzinfo=BRT)
    out = os.path.join(target_dir, "Mandate_Capacity_Policy_2027.pdf")
    officepdf.build(
        out, story,
        title="CY 2027 Mandate Capacity Ceiling Policy: Pinheiros IBrX-Alpha Master FIM",
        author="Mateus Vasconcelos",
        subject="Pinheiros IBrX-Alpha Master FIM CY 2027 AUM Capacity Policy",
        footer="Pinheiros Asset Management S.A. | PAM-RC-2027-01 | Confidential",
        created=created, modified=modified,
        margin_mm=16, top_mm=15, bottom_mm=15,
        producer="LibreOffice 24.2",
        body_pt=8.9,
    )
    return out


def build_oms_release_note_pdf(target_dir):
    s = _styles()
    story = [
        _P("PINHEIROS ASSET MANAGEMENT S.A. | EXECUTION SYSTEMS ENGINEERING", s["kicker"]),
        _P("B3 PUMA OMS Post-Trade Export Release Note (v4.2 Cutover)", s["title"]),
        _P(
            "<b>Change Ticket:</b> OMS-B3-2024-042  |  <b>Issue Date:</b> 14 June 2024  |  "
            "<b>Effective Date:</b> 1 July 2024<br/>"
            "<b>Author:</b> Gabrielly Almeida, Execution Engineering Lead  |  "
            "<b>Distribution:</b> Equity Trading Desk and Quantitative Research Engineering",
            s["meta"],
        ),
        _P("1. Post-Trade Markout and Drift Unit Standardization", s["h2"]),
        _P(
            "Beginning with the B3 trading session on 1 July 2024, Pinheiros's B3 PUMA order-management post-trade "
            "exporter migrates all price-move measurement outputs from percentage points to basis points to align with "
            "B3 FIX/UMDF clearing conventions. Historical extracts exported prior to 1 July 2024 remain preserved in "
            "their original unit convention alongside each record's unit indicator:",
            s["body"],
        ),
        KeepTogether([
            Table(
                [
                    [_P("Export Feed", s["th"]), _P("Reported Metric", s["th"]), _P("Pre-2024-07-01 Unit", s["th"]), _P("From 2024-07-01 Unit", s["th"])],
                    [_P("Institutional Equity Fills", s["td"]), _P("Five-minute post-fill price move", s["td"]), _P("PCT (1 PCT = 100 BPS)", s["td"]), _P("BPS (basis points)", s["td"])],
                    [_P("Intraday Resting-Book Log", s["td"]), _P("Post-interval adverse price drift", s["td"]), _P("PCT (1 PCT = 100 BPS)", s["td"]), _P("BPS (basis points)", s["td"])],
                ],
                colWidths=[130, 145, 115, 95],
            ),
        ]),
        _P(
            "No retroactive re-export of pre-July-2024 rows is performed on the production archive. Downstream analytics "
            "combining pre-cutover and post-cutover records must standardize all PCT-tagged entries by multiplying by 100 "
            "so every price-move observation is expressed in basis points (BPS).",
            s["body"],
        ),
        _P("2. B3 Session Calendar and Ash Wednesday Half-Day Convention", s["h2"]),
        _P(
            "Standard B3 continuous equity sessions (10:00 to 17:00 BRT, tagged as regular sessions) are partitioned into "
            "eight sequential intraday execution intervals (1 through 8). Each calendar year on Ash Wednesday "
            "(Quarta-feira de Cinzas), B3 opens equity trading at 13:00 BRT following the Carnival holiday. On Ash "
            "Wednesday half-sessions, the resting-book exporter logs only afternoon intervals 5 through 8, and per "
            "Pinheiros desk operating procedure, multi-bar systematic child-order wave schedules are suspended with zero "
            "submitted order quantity.",
            s["body"],
        ),
        _P("3. Reference Identifiers and Corporate Actions", s["h2"]),
        _P(
            "Historical trade and market archive files record the B3 equity ticker active on each trade or reporting date. "
            "Following corporate restructurings or share-class conversions, B3 reassigns affected tickers; the authoritative "
            "crosswalk from legacy tickers to current canonical equity identifiers is maintained in the internal mandate "
            "research database.",
            s["body"],
        ),
        _P(
            "Approved by: Gabrielly Almeida (Execution Engineering Lead) and Yuri Rocha (Head of Trading Operations), "
            "Pinheiros Asset Management S.A., Sao Paulo - SP.",
            s["small"],
        ),
    ]
    created = dt.datetime(2024, 6, 14, 10, 18, 0, tzinfo=BRT)
    modified = dt.datetime(2024, 6, 14, 11, 5, 0, tzinfo=BRT)
    out = os.path.join(target_dir, "B3_PUMA_OMS_Release_Note_2024.pdf")
    officepdf.build(
        out, story,
        title="B3 PUMA OMS Post-Trade Export Release Note (v4.2 Cutover)",
        author="Gabrielly Almeida",
        subject="B3 PUMA OMS Export Schema and Session Conventions",
        footer="Pinheiros Asset Management S.A. | OMS-B3-2024-042 | Internal Systems Notice",
        created=created, modified=modified,
        margin_mm=16, top_mm=15, bottom_mm=15,
        producer="LibreOffice 7.6",
        body_pt=8.9,
    )
    return out


def build_tesouro_distractor_pdf(target_dir):
    s = _styles()
    story = [
        _P("PINHEIROS ASSET MANAGEMENT S.A. | SOVEREIGN FIXED INCOME DESK", s["kicker"]),
        _P("Tesouro Direto Sovereign Yield Curve and Auction Summary (Q4 2026)", s["title"]),
        _P(
            "<b>Bulletin Ref:</b> PAM-FI-2026-Q4  |  <b>Issue Date:</b> 15 December 2026  |  "
            "<b>Author:</b> Murilo Souza, Sovereign Rates Strategist",
            s["meta"],
        ),
        _P("1. Federal Public Debt Market Overview", s["h2"]),
        _P(
            "During the fourth quarter of 2026, retail and institutional subscriptions through the National Treasury's "
            "Tesouro Direto direct-custody program totaled BRL 14.82 billion across inflation-linked (NTN-B / Tesouro IPCA+), "
            "floating-rate (LFT / Tesouro Selic), and fixed-rate (LTN / NTN-F / Tesouro Prefixado) federal securities. "
            "Auction bid-to-cover ratios remained anchored near 1.74x on short-duration LFT maturities while longer "
            "inflation-linked tenors experienced wider real-yield dispersion ahead of the 2027 fiscal framework review.",
            s["body"],
        ),
        KeepTogether([
            _P("2. Indicative Secondary-Market Reference Yields (Mid-December 2026)", s["h2"]),
            Table(
                [
                    [_P("Treasury Series", s["th"]), _P("Maturity", s["th"]), _P("Indexation", s["th"]), _P("Indicative Yield", s["th"]), _P("Q4 Net Issuance (BRL B)", s["th"])],
                    [_P("Tesouro Selic 2029", s["td"]), _P("2029-03-01", s["td"]), _P("SELIC + spread", s["td"]), _P("SELIC + 0.084%", s["td"]), _P("6.42", s["td"])],
                    [_P("Tesouro Prefixado 2028", s["td"]), _P("2028-01-01", s["td"]), _P("Nominal Fixed", s["td"]), _P("12.94% p.a.", s["td"]), _P("3.18", s["td"])],
                    [_P("Tesouro Prefixado 2031", s["td"]), _P("2031-01-01", s["td"]), _P("Nominal Fixed", s["td"]), _P("13.28% p.a.", s["td"]), _P("1.89", s["td"])],
                    [_P("Tesouro IPCA+ 2035", s["td"]), _P("2035-05-15", s["td"]), _P("IPCA + Real", s["td"]), _P("IPCA + 6.72%", s["td"]), _P("2.14", s["td"])],
                    [_P("Tesouro IPCA+ 2045", s["td"]), _P("2045-05-15", s["td"]), _P("IPCA + Real", s["td"]), _P("IPCA + 6.58%", s["td"]), _P("1.19", s["td"])],
                ],
                colWidths=[120, 75, 85, 100, 105],
            ),
        ]),
        _P("3. Custody Operations and Settlement Calendar", s["h2"]),
        _P(
            "Tesouro Direto purchases settle on T+1 via B3 Balcao and carry the standard 0.20% p.a. B3 custody fee "
            "above the BRL 10,000 Tesouro Selic exemption threshold. Quarterly liquidity commentary is published for "
            "Pinheiros sovereign bond mandates and fixed-income pension advisory accounts.",
            s["body"],
        ),
        _P(
            "Prepared by: Murilo Souza (Sovereign Rates Strategist) | Checked by Daniela Ferreira (Fixed Income Operations), "
            "Pinheiros Asset Management S.A., Sao Paulo - SP.",
            s["small"],
        ),
    ]
    created = dt.datetime(2026, 12, 15, 14, 22, 0, tzinfo=BRT)
    modified = dt.datetime(2026, 12, 15, 15, 3, 0, tzinfo=BRT)
    out = os.path.join(target_dir, "Tesouro_Direto_Yield_Bulletin_2026.pdf")
    officepdf.build(
        out, story,
        title="Tesouro Direto Sovereign Yield Curve and Auction Summary (Q4 2026)",
        author="Murilo Souza",
        subject="Brazilian Sovereign Bond Market Q4 2026 Reference Bulletin",
        footer="Pinheiros Asset Management S.A. | PAM-FI-2026-Q4 | Fixed Income Desk",
        created=created, modified=modified,
        margin_mm=16, top_mm=15, bottom_mm=15,
        producer="LibreOffice 24.2",
        body_pt=8.9,
    )
    return out


def build_all_docs(target_dir):
    return [
        build_policy_pdf(target_dir),
        build_oms_release_note_pdf(target_dir),
        build_tesouro_distractor_pdf(target_dir),
    ]


if __name__ == "__main__":
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        paths = build_all_docs(td)
        for p in paths:
            print(p, os.path.getsize(p))
