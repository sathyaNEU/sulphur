#!/usr/bin/env python3
"""Generate caledonian_winter28_adequacy_brief.pdf via house officepdf.py (LibreOffice Writer export)."""

import os
import sys
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import officepdf  # noqa: E402


def _styles():
    navy = colors.HexColor("#102A43")
    slate = colors.HexColor("#334E68")
    muted = colors.HexColor("#52606D")
    body = colors.HexColor("#1F2933")
    return {
        "kicker": ParagraphStyle("Kicker", fontName="Helvetica-Bold", fontSize=8.5, textColor=slate, spaceBefore=0, spaceAfter=2),
        "title": ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=15.0, textColor=navy, spaceBefore=2, spaceAfter=4),
        "sub": ParagraphStyle("Sub", fontName="Helvetica", fontSize=9.5, textColor=muted, spaceBefore=0, spaceAfter=10),
        "h1": ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=11.0, textColor=navy, spaceBefore=10, spaceAfter=4),
        "body": ParagraphStyle("Body", fontName="Helvetica", fontSize=9.3, textColor=body, spaceBefore=0, spaceAfter=5, leading=13.0),
        "cell_h": ParagraphStyle("CellH", fontName="Helvetica-Bold", fontSize=8.3, textColor=navy, spaceBefore=0, spaceAfter=0),
        "cell": ParagraphStyle("Cell", fontName="Helvetica", fontSize=8.2, textColor=body, spaceBefore=0, spaceAfter=0),
        "note": ParagraphStyle("Note", fontName="Helvetica-Oblique", fontSize=8.2, textColor=muted, spaceBefore=2, spaceAfter=6),
    }


def build_docs(out_dir=None):
    out_dir = os.path.abspath(out_dir) if out_dir else WD.TARGET_DIR
    os.makedirs(out_dir, exist_ok=True)
    pdf_path = os.path.join(out_dir, WD.FILES["brief"])
    st = _styles()

    story = [
        Paragraph("CALEDONIAN GRID TRANSMISSION LTD  |  SCOTTISH SYSTEM OPERATIONS DESK", st["kicker"]),
        Paragraph("Winter 2027/28 Synchronous-Condenser Adequacy Brief", st["title"]),
        Paragraph("Document Ref: CGT/OPS/W28/04  |  As-Of Date: 10 May 2027  |  Prepared by Rhys Brown  |  Reviewed by Trevor Carter", st["sub"]),

        Paragraph("Section 1. Purpose, As-Of Date, and Core Winter Operating Periods", st["h1"]),
        Paragraph(
            "This adequacy brief sets the valuation basis, system boundaries, and call-off criteria for Caledonian Grid "
            "Transmission Ltd (Glasgow and Edinburgh) when deciding whether to exercise its Winter 2027/28 synchronous-condenser "
            "standby call-off option across Scotland. The analysis stands as of 10 May 2027, immediately following the 4 April 2027 "
            "close of the four-year RIIO-ET2 regulatory archive spanning FY2023/24 through FY2026/27 (209 operating weeks in total, "
            "closing with the 53-week FY2026/27 operating year).",
            st["body"],
        ),
        Paragraph(
            "The call-off decision covers five consecutive four-week core winter operating periods in FY2027/28 running from "
            "1 November 2027 through 19 March 2028 (140 consecutive calendar days). The asset perimeter covers all active "
            "Scottish 132 kV, 275 kV, and 400 kV transmission corridors, the four Scottish regional operating zones "
            "(Highland_West, Clyde_Forth, Grampian_North, and Borders_South), Bulk Supply Points across the Scottish "
            "transmission and distribution interface, and distribution-connected embedded combined heat and power (CHP) "
            "and biomass units scheduled to operate in Winter 2027/28.",
            st["body"],
        ),
    ]

    # Period schedule table (British prose dates, zero late ISO dates!)
    t_rows = [
        [Paragraph("<b>Period Code</b>", st["cell_h"]),
         Paragraph("<b>Operating Weeks</b>", st["cell_h"]),
         Paragraph("<b>Calendar Coverage (FY2027/28)</b>", st["cell_h"]),
         Paragraph("<b>Days</b>", st["cell_h"])],
        [Paragraph("P08_Nov", st["cell"]), Paragraph("Weeks 31 to 34", st["cell"]),
         Paragraph("1 November 2027 to 28 November 2027", st["cell"]), Paragraph("28", st["cell"])],
        [Paragraph("P09_Dec", st["cell"]), Paragraph("Weeks 35 to 38", st["cell"]),
         Paragraph("29 November 2027 to 26 December 2027", st["cell"]), Paragraph("28", st["cell"])],
        [Paragraph("P10_Jan", st["cell"]), Paragraph("Weeks 39 to 42", st["cell"]),
         Paragraph("27 December 2027 to 23 January 2028", st["cell"]), Paragraph("28", st["cell"])],
        [Paragraph("P11_Feb", st["cell"]), Paragraph("Weeks 43 to 46", st["cell"]),
         Paragraph("24 January 2028 to 20 February 2028", st["cell"]), Paragraph("28", st["cell"])],
        [Paragraph("P12_Mar", st["cell"]), Paragraph("Weeks 47 to 50", st["cell"]),
         Paragraph("21 February 2028 to 19 March 2028", st["cell"]), Paragraph("28", st["cell"])],
    ]
    story.append(KeepTogether([
        Paragraph("Table 1. Core Winter 2027/28 Four-Week Operating Blocks", st["note"]),
        Table(t_rows, colWidths=[85, 95, 250, 45]),
    ]))

    story.extend([
        Paragraph("Section 2. Valuation Basis, Net Exposure Identity, and Exercise Rule", st["h1"]),
        Paragraph(
            "All expected unserved energy streams are monetized at the standard Great Britain Value of Lost Load (VoLL) "
            "of GBP 17,000 per MWh (GBP 0.017 million per MWh). No variable peak surcharge or regional VoLL differentiation "
            "applies to this procurement assessment.",
            st["body"],
        ),
        Paragraph(
            "For each core winter operating period p from P08_Nov through P12_Mar, expected Net VoLL exposure in GBP millions "
            "combines three strictly disjoint operational reliability streams: Net_VoLL(p) equals corridor thermal-overload "
            "exposure (E1) plus non-corridor forced-outage exposure (E2) less net automated line-sectionalizing and fast-reclosing "
            "(ALS/FR) reliability relief (E3). Each stream is valued independently from its historical operating records at "
            "GBP 0.017 million per MWh before combination.",
            st["body"],
        ),
        Paragraph(
            "Under the commercial option terms administered by Commercial Balancing (Carolyn Edwards), Caledonian Grid pays a "
            "fixed standby option fee of GBP 12.00 million for each exercised four-week winter period. System Operations will "
            "exercise the synchronous-condenser call-off option for every core winter operating period whose expected Net VoLL "
            "exposure reaches or exceeds GBP 12.00 million, and will leave any period below GBP 12.00 million uncontracted "
            "(GBP 0.00 million commitment). Where multiple analytical specifications are available on historical data, the desk "
            "commits to the tightest figures the historical records honestly support, judged on verified out-of-time accuracy "
            "across closed FY2023/24 through FY2026/27 archives.",
            st["body"],
        ),

        Paragraph("Section 3. Corridor Thermal-Overload Exposure (E1)", st["h1"]),
        Paragraph(
            "Corridor thermal-overload exposure measures expected four-week unserved energy in MWh across all active Scottish "
            "132 kV, 275 kV, and 400 kV transmission circuits under the filed Winter 2027/28 corridor transfer outlook, valued "
            "at GBP 17,000 per MWh. Asset physical parameters (voltage tier, circuit route length, thermal rating, and commissioning "
            "date) come from the transmission corridor register; circuit age for FY2026/27 is measured to the 4 April 2027 archive "
            "close and advances by one year for Winter 2027/28. Sending-bus weekly load and generation telemetry covers the four "
            "closed RIIO-ET2 winter archives alongside the historical four-week corridor outage records.",
            st["body"],
        ),

        Paragraph("Section 4. Non-Corridor Forced-Outage Exposure (E2)", st["h1"]),
        Paragraph(
            "Non-corridor forced-outage exposure measures expected four-week N-1 forced unserved energy outside corridor thermal "
            "overloads across the four Scottish operating regions, valued at GBP 17,000 per MWh for the exact 28 calendar days "
            "of each Winter 2027/28 operating period (including 29 February 2028 inside P12_Mar). Evaluate Winter 2027/28 "
            "non-corridor exposure at the 30-year daily Met Office climate normal for each calendar date in the period, computed "
            "from the 1997 to 2027 Scottish daily meteorology archive where the Scotland-wide daily frost degree-days and wind gusts "
            "are defined as the simple unweighted mean across the four Scottish weather zones (Highland_West, Clyde_Forth, "
            "Grampian_North, and Borders_South). Historical non-corridor outage volumes are archived by operating year, operating "
            "week, and regional zone; exact Monday-to-Sunday calendar dates for all 261 operating weeks from FY2023/24 through "
            "FY2027/28 sit in the operating calendar.",
            st["body"],
        ),

        Paragraph("Section 5. Net ALS/FR Interface Reliability Relief (E3)", st["h1"]),
        Paragraph(
            "Net ALS/FR reliability relief quantifies expected four-week avoided unserved energy across the full Scottish "
            "transmission and distribution interface from deploying Automated Line-Sectionalizing and Fast-Reclosing across Bulk "
            "Supply Points under the filed Winter 2027/28 operating outlook, valued at GBP 17,000 per MWh. Under the joint TSO-DNO "
            "interface accounting boundary established by Protection and DNO Interface (Kevin Fraser), Net ALS/FR reliability relief "
            "counts avoided Bulk Supply Point unserved energy net of any incremental unplanned outage energy induced across "
            "DNO-connected embedded CHP and biomass units attributable to auto-reclosing over manual restoration.",
            st["body"],
        ),
        Paragraph(
            "Historical evidence covers the 2024 to 2025 planned Bulk Supply Point switching trials (ALS_FR versus MANUAL arms), "
            "the four-winter unplanned live fault archive (AUTO_RECLOSE versus MANUAL switching modes), the Bulk Supply Point "
            "register, the embedded DNO unit register (G59_LEGACY, G99_FAST, and G99_RIDE_THROUGH protection classes), and the "
            "associated DNO unplanned fault restoration log.",
            st["body"],
        ),

        Paragraph("Section 6. Archive Governance and Deliverables", st["h1"]),
        Paragraph(
            "Settlement calculations cover active, completed operational records through the 4 April 2027 archive close "
            "(as of 10 May 2027), counting each unique operational event or reading once.",
            st["body"],
        ),
        Paragraph(
            "Two operational outputs are required for the Winter 2027/28 call-off sign-off: (1) a dispatch CSV containing the "
            "five core winter periods (P08_Nov through P12_Mar) and a Winter_Total summary row with start and end dates, E1, E2, "
            "E3, Net VoLL exposure, call-off fee, exercise flag, and committed fee in GBP millions; and (2) an operations review "
            "workbook opening directly on the Winter 2027/28 call-off schedule, supported by period breakdowns for each exposure "
            "stream, historical out-of-time verification checks, specification comparisons, and summary charts.",
            st["body"],
        ),
        Spacer(1, 6),
        Paragraph(
            "Issued by Transmission Adequacy, Caledonian Grid Transmission Ltd, 140 West George Street, Glasgow G2 2HG. "
            "Archive governance queries: Jill Kelly (Network Telemetry) and Kevin Fraser (Protection & DNO Interface).",
            st["note"],
        ),
    ])

    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["brief"]]
    officepdf.build(
        path=pdf_path,
        story=story,
        title="Winter 2027/28 Synchronous-Condenser Adequacy Brief",
        author="Rhys Brown",
        subject="Winter 2027-28 Grid Adequacy Brief",
        footer="Caledonian Grid Transmission Ltd  |  CGT/OPS/W28/04  |  As of 10 May 2027",
        created=c_dt,
        modified=m_dt,
        producer="LibreOffice 24.2",
        header="Caledonian Grid Transmission Ltd  |  Winter 2027/28 Condenser Adequacy Brief",
        page_of=True,
    )
    return pdf_path


if __name__ == "__main__":
    p = build_docs()
    print(f"Built {p} ({os.path.getsize(p):,} bytes)")
