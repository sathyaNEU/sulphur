#!/usr/bin/env python3
"""Generate 3 authentic LibreOffice-exported PDFs for ag_task10 v4 via officepdf.build.

Strict rules:
- Pure operational and Solvency II actuarial accounting WHAT only; ZERO equations beyond the literal margin identity.
- ZERO method hints, ZERO H9 column catalogs, ZERO raw filter token quoting, ZERO distractor naming.
- ZERO em/en dashes; distinct Poland CET timestamps before 2026-12-31.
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

CET = ZoneInfo("Europe/Warsaw")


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

    # 1. Governing Solvency II Capital Allocation Standard (pure accounting WHAT, zero method hints)
    story1 = [
        Paragraph("WISLA TRANSPORT INDEMNITY S.A. | CAPITAL STANDARD WTI-CAP-2027", h2),
        Paragraph("2027 Commercial Fleet Growth Capacity Allocation and Solvency II Hurdle Standard", h1),
        Paragraph(
            "Issued: 2026-12-16 | Authority: Blanka Suchenek, Chief Pricing Actuary & Eryk Stypa, Solvency II Capital Officer | Warsaw, Poland",
            body,
        ),
        Spacer(1, 3.0),
        Paragraph("1. Valuation Scope and Underwriting Margin Identity", h2),
        Paragraph(
            "1.1 Ahead of the 2027 commercial motor underwriting cycle, Wisla Transport Indemnity S.A. evaluates all "
            "seven Polish regional commercial road-freight fleet books (SLAS-HAUL, POMO-PORT, WIEL-AGRI, MALO-COLD, "
            "MAZO-DIST, DOLN-CONS, and LODZ-TRAN) for underwriting year 2027 (1 January 2027 through 31 December 2027) "
            "on an undiscounted Polish zloty (PLN) basis. Only formally approved 2027 underwriting-committee tariff and "
            "capital filings enter valuation; superseded 2026 preliminary drafts are excluded. Corporate general "
            "administration and office facilities lie outside Solvency II underwriting valuation scope.",
            body,
        ),
        Paragraph(
            "1.2 Every per-unit premium, loss, and recovery rate is expressed per earned vehicle-year (EVY). For each "
            "regional book b, projected 2027 Net Underwriting Margin (PLN millions) equals retained 2027 earned "
            "vehicle-years times net per-vehicle underwriting contribution, less approved 2027 regional fixed overhead:",
            body,
        ),
        Paragraph(
            "<b>Net Underwriting Margin_2027(b) [PLN M] = EVY_2027(b) * [Rate_2027(b) * (1 - Commission_Pct(b)) "
            "- Ultimate_Indemnity_Loss_Cost_2027(b) + Subrogation_Recovery_Offset_2027(b)] / 1,000,000 "
            "- Fixed_Overhead_2027(b) [PLN M]</b>",
            body,
        ),
        Paragraph(
            "where Rate_2027(b) = Avg_Rate_2026(b) * (1 + Filed_Rate_Change_2027(b)). The three actuarial components "
            "are defined on strictly separate operational bases:",
            body,
        ),
        Paragraph(
            "<b>(a) Projected 2027 Ultimate Indemnity Loss Cost per EVY:</b> Expected ultimate gross commercial motor "
            "indemnity loss per earned vehicle-year targeting the post-2024 unified commercial fleet underwriting book "
            "(accident years 2024 through 2026). Earlier accident years (2019 through 2023) serve solely as historical "
            "claim development experience.",
            body,
        ),
        Paragraph(
            "<b>(b) Projected 2027 Retained Earned Vehicle-Years:</b> Expected 2027 earned vehicle-years retained from "
            "each book's expiring December 2026 commercial fleet portfolio under its formally approved 2027 tariff "
            "revision, incorporating both annual policy renewal and in-term fleet exposure adjustments.",
            body,
        ),
        Paragraph(
            "<b>(c) Projected 2027 Third-Party Subrogation Recovery Offset per EVY:</b> Expected ultimate third-party "
            "subrogation recovery per earned vehicle-year under the current post-2024 counterparty recovery regime "
            "(cases opened 2024 through 2026), measured through Poland's 36-month civil-code statutory limitation "
            "window (Article 819 KC) and applied to each book's 2024 through 2026 subrogation claimable face per EVY. "
            "Earlier 2021 through 2023 files provide historical benchmark context.",
            body,
        ),
        Paragraph("2. Solvency II Economic Capital Cap and Priority Admission Rule", h2),
        Paragraph(
            "2.1 For underwriting year 2027, the Management Board has fixed a binding group growth economic capital cap "
            "of exactly PLN 60.0 million and a minimum Return on Allocated Capital (RoAC) eligibility hurdle of 12.0% "
            "(inclusive). Projected 2027 RoAC for book b is:",
            body,
        ),
        Paragraph(
            "<b>RoAC_2027(b) [%] = 100 * Net Underwriting Margin_2027(b) [PLN M] / Required Economic Capital_2027(b) [PLN M]</b>",
            body,
        ),
        Paragraph(
            "Regional books are ranked strictly in descending order of projected 2027 RoAC (%). Books are admitted "
            "sequentially from rank 1 downward while (i) projected 2027 RoAC is at least 12.0% inclusive and (ii) "
            "cumulative required economic capital does not exceed PLN 60.0 million inclusive. No partial-book admission "
            "is permitted; once admitting the next ranked book would breach PLN 60.0 million, admission stops and any "
            "remaining unused capital stays as unallocated Solvency II headroom.",
            body,
        ),
        Paragraph("2.2 Designation labels and required committee workbook contents:", h2),
        _grid([
            ["Admission Status Label", "Governing Condition", "Underwriting Committee Action"],
            [
                "Admit to 2027 Growth Slate",
                "RoAC_2027 >= 12.0% and fits sequentially within PLN 60.0M cap",
                "Release full 2027 regional economic capital allocation and bind approved tariff",
            ],
            [
                "Defer (Outside 2027 Cap)",
                "Below 12.0% RoAC hurdle or exceeds remaining PLN 60.0M cap",
                "Hold growth capacity allocation pending 2028 re-underwriting review",
            ],
        ], [50, 62, 68], cell, hdr),
        Spacer(1, 3.0),
        Paragraph(
            "The committee workbook must report, for every regional book, its approved 2027 tariff and capital inputs, "
            "projected 2027 ultimate indemnity loss cost per EVY, projected 2027 retained earned vehicle-years, "
            "projected 2027 third-party subrogation recovery per EVY, net underwriting margin (PLN M), projected RoAC (%), "
            "priority rank, admission status, cumulative capital deployed, and remaining headroom against the PLN 60.0 million cap.",
            body,
        ),
    ]
    t1 = dt.datetime(2026, 12, 16, 14, 24, 18, tzinfo=CET)
    officepdf.build(
        os.path.join(out_dir, "WTI_2027_Capital_Allocation_Standard.pdf"),
        story1,
        title="2027 Commercial Fleet Growth Capacity Allocation Standard WTI-CAP-2027",
        author="Blanka Suchenek",
        subject="Solvency II Commercial Fleet Capital Allocation Standard",
        footer="Wisla Transport Indemnity S.A. | Standard WTI-CAP-2027 | Warsaw",
        created=t1,
        modified=t1,
    )

    # 2. Underwriting & Claims Operations Charter (operational context only, ZERO method hints / ZERO H9 catalog)
    story2 = [
        Paragraph("WISLA TRANSPORT INDEMNITY S.A. | OPERATIONS CHARTER WTI-OPS-2026", h2),
        Paragraph("Commercial Motor Fleet Administration, Claims Reserving, and Subrogation Charter", h1),
        Paragraph(
            "Issued: 2026-12-11 | Authority: Roksana Tryc, Commercial Fleet Underwriting & Lidia Oczko, Claims Reserving | Warsaw, Poland",
            body,
        ),
        Spacer(1, 3.0),
        Paragraph("1. Regional Book Organization and Core Platform Migration", h2),
        Paragraph(
            "1.1 Wisla Transport Indemnity operates seven dedicated Polish regional commercial road-freight underwriting "
            "books administered out of regional offices in Katowice, Gdansk, Poznan, Krakow, Warsaw, Wroclaw, and Lodz. "
            "On 1 April 2024 the company completed a core policy and claims platform migration unifying all regional "
            "portfolios under canonical mnemonic book identifiers. Pre-2024 historical warehouse extracts were backfilled "
            "to the canonical identifiers during cutover, whereas operational records timestamped in the first quarter "
            "of 2024 retain the pre-cutover numeric regional identifiers mapped one-to-one in the regional crosswalk.",
            body,
        ),
        Paragraph(
            "1.2 Following the 2024 underwriting-platform unification, commercial fleet underwriting standards, policy "
            "wording, and regional claims workflows operated under the unified post-2024 commercial motor framework. "
            "Regional claims offices maintain autonomous settlement desks and adjust staffing in response to local "
            "litigation workloads and adjuster turnover.",
            body,
        ),
        Paragraph("2. Transaction Accounting and Fleet Endorsement Conventions", h2),
        Paragraph(
            "2.1 Nightly batch extracts from the claims ledger and fleet schedule register occasionally transmit "
            "duplicate entries during network retries; each unique transaction identifier corresponds to one "
            "underlying accounting posting.",
            body,
        ),
        Paragraph(
            "2.2 All commercial motor fleet master policies run on annual twelve-month calendar terms from 1 January "
            "through 31 December. Single-vehicle owner-operators insure one scheduled vehicle for the full term, "
            "whereas multi-unit commercial fleets routinely add or remove scheduled vehicles mid-term through formal "
            "policy endorsements. Earned vehicle-years for each renewing fleet policy equal initial scheduled units "
            "plus the calendar-day pro-rata exposure of all in-term vehicle additions and removals from effective "
            "date through 31 December divided by total days in the policy year.",
            body,
        ),
        Paragraph(
            "2.3 Claim lifecycle entries post incrementally upon first notice of loss, reserve revisions, partial "
            "payments, and final settlement closure. Upon final closure of a claim, any remaining open case reserve "
            "is released to zero so cumulative paid equals cumulative incurred on fully closed claims. Full-book "
            "claim portfolios reach statutory maturity by the close of the fourth development year.",
            body,
        ),
        Paragraph("3. Third-Party Subrogation Administration", h2),
        Paragraph(
            "3.1 Where a third-party carrier or commercial counterparty bears legal fault in a commercial motor loss, "
            "the recovery counsel opens a subrogation recovery file for the claimable indemnity amount. Files conclude "
            "either upon cash recovery settlement, abandonment following counterparty insolvency or liquidation "
            "proceedings in Polish commercial courts, or automatic closure upon reaching the 36-month statutory "
            "limitation bar under Article 819 of the Polish Civil Code. Unresolved files remain open at year-end.",
            body,
        ),
        _grid([
            ["Regional Office", "Canonical Book", "Voivodeship", "Primary Freight Mix"],
            ["Katowice", "SLAS-HAUL", "Slaskie", "Heavy cross-border articulated tractor-trailers"],
            ["Gdansk", "POMO-PORT", "Pomorskie", "Port and intermodal container chassis fleets"],
            ["Poznan", "WIEL-AGRI", "Wielkopolskie", "Regional agri-logistics multi-unit hauliers"],
            ["Krakow", "MALO-COLD", "Malopolskie", "Cold-chain and pharma temperature-controlled vans/reefers"],
            ["Warsaw", "MAZO-DIST", "Mazowieckie", "Metro distribution rigid trucks and express vans"],
            ["Wroclaw", "DOLN-CONS", "Dolnoslaskie", "Construction tippers and heavy quarry fleets"],
            ["Lodz", "LODZ-TRAN", "Lodzkie", "Central Polish transit and charter haulage"],
        ], [30, 32, 34, 84], cell, hdr),
    ]
    t2 = dt.datetime(2026, 12, 11, 16, 48, 34, tzinfo=CET)
    officepdf.build(
        os.path.join(out_dir, "WTI_Underwriting_Charter_2026.pdf"),
        story2,
        title="Wisla Transport Indemnity Commercial Motor Operations Charter WTI-OPS-2026",
        author="Roksana Tryc",
        subject="Commercial Fleet Underwriting, Claims, and Subrogation Charter",
        footer="Wisla Transport Indemnity S.A. | Operations Charter WTI-OPS-2026 | Warsaw",
        created=t2,
        modified=t2,
    )

    # 3. DISTRACTOR #3: Corporate Office Sustainability Note (consistent with HQ utility meters & pool cars)
    story3 = [
        Paragraph("WISLA TRANSPORT INDEMNITY S.A. | CORPORATE FACILITIES BRIEF", h2),
        Paragraph("2026 Warsaw Headquarters Energy Efficiency and Staff Pool-Car Sustainability Review", h1),
        Paragraph(
            "Issued: 2026-12-31 | Prepared by: Dorota Siudek, Facilities & Fleet Administration Manager | Warsaw, Poland",
            body,
        ),
        Spacer(1, 3.0),
        Paragraph("1. Warsaw Headquarters Utility Consumption Summary", h2),
        Paragraph(
            "1.1 During calendar year 2026, the Warsaw headquarters building at ul. Prosta 51 recorded total electricity "
            "consumption of 516,100 kWh (516.1 MWh), municipal district heating usage of 1,068.1 GJ across the winter "
            "heating months, and potable water usage of 3,268 cubic meters. LED occupancy-sensor retrofits completed "
            "on floors four through six reduced summer cooling electricity demand by 4.2% relative to 2025.",
            body,
        ),
        Paragraph("2. Administrative Staff Pool-Car Transition", h2),
        Paragraph(
            "2.1 The nine corporate administrative pool vehicles stationed across Warsaw HQ and six regional branch "
            "offices logged 222,230 km during 2026. Six of the nine vehicles already operate on petrol-electric hybrid "
            "powertrains, while the remaining two diesel sedans and one petrol wagon are scheduled for standard lease "
            "replacement in Q3 2027 under the corporate facilities procurement budget.",
            body,
        ),
        Paragraph("3. Office Paperless Archiving Targets", h2),
        Paragraph(
            "3.1 Internal office printing across all seven administrative locations fell 31% year over year following "
            "adoption of digital visitor logs and electronic courier receipts. Facilities targets an additional 15% "
            "reduction in toner and paper procurement in 2027.",
            body,
        ),
    ]
    t3 = dt.datetime(2026, 12, 31, 11, 15, 42, tzinfo=CET)
    officepdf.build(
        os.path.join(out_dir, "WTI_Office_Sustainability_Note_2026.pdf"),
        story3,
        title="2026 Warsaw HQ Energy and Pool-Car Sustainability Review",
        author="Dorota Siudek",
        subject="Corporate Facilities Sustainability Review",
        footer="Wisla Transport Indemnity S.A. | Corporate Facilities | Warsaw",
        created=t3,
        modified=t3,
    )
    print(f"Generated 3 authentic LibreOffice PDFs in {out_dir}.")


if __name__ == "__main__":
    generate_docs(os.path.join(os.path.dirname(HERE), "target"))
