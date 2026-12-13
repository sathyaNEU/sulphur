#!/usr/bin/env python3
"""
task22/generator/docs.py
========================
Builds Redes Eletricas do Tejo e Norte, S.A.'s governing directive PDF
(retn_2028_priority_grant_directive.pdf) via the house LibreOffice Writer
wrapper (.claude/skills/reduce-house-fixes/scripts/writers/officepdf.py).

Strictly WHAT-only: pins scope, additive exposure identity, single-district
grant selection rule, pure operational definitions of E1 to E4, archive
conformance rules, general historical accuracy selection standard, and
required deliverables. Zero mechanism hints, zero statistical methods, zero
column lists, zero distractor filenames, zero em dashes.
"""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import officepdf  # noqa: E402


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#4A5568")
    dark = colors.HexColor("#1A202C")
    return {
        "kicker": ParagraphStyle("kicker", fontName="Helvetica-Bold", fontSize=8.0, textColor=slate, spaceBefore=0, spaceAfter=1.5),
        "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=13.2, textColor=navy, spaceBefore=1.5, spaceAfter=3),
        "subtitle": ParagraphStyle("subtitle", fontName="Helvetica", fontSize=8.6, textColor=slate, spaceBefore=0, spaceAfter=6),
        "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=9.8, textColor=navy, spaceBefore=6.5, spaceAfter=2.5),
        "body": ParagraphStyle("body", fontName="Helvetica", fontSize=8.6, textColor=dark, spaceBefore=0, spaceAfter=3.2, alignment=TA_JUSTIFY),
        "tbl_hdr": ParagraphStyle("tbl_hdr", fontName="Helvetica-Bold", fontSize=7.9, textColor=navy, spaceBefore=0, spaceAfter=0),
        "tbl_cell": ParagraphStyle("tbl_cell", fontName="Helvetica", fontSize=7.9, textColor=dark, spaceBefore=0, spaceAfter=0),
    }


def write_directive(target_dir):
    st = _styles()
    story = []

    story.append(Paragraph("REDES ELETRICAS DO TEJO E NORTE, S.A.  |  GRID RELIABILITY PLANNING", st["kicker"]))
    story.append(Paragraph("2028 Priority Grid Hardening Grant Allocation Directive", st["title"]))
    story.append(Paragraph("Directive Ref. RETN-GRP-2028-09  |  Issued 7 May 2027  |  Effective as of 14 May 2027", st["subtitle"]))

    meta_rows = [
        [Paragraph("<b>Issuing Office</b>", st["tbl_hdr"]),
         Paragraph("Grid Reliability Planning, Coimbra (Alice Vicente, Head of Grid Reliability Planning)", st["tbl_cell"])],
        [Paragraph("<b>Regional Leads</b>", st["tbl_hdr"]),
         Paragraph("Manuel Miranda (Aveiro, Braga), Micael Pacheco (Evora, Setubal), Matilde Silva (Leiria), Isaac Leal (SCADA Analytics)", st["tbl_cell"])],
        [Paragraph("<b>Archive Cutoff</b>", st["tbl_hdr"]),
         Paragraph("Closed operational records through 31 December 2026; forward evaluation year 2028", st["tbl_cell"])],
        [Paragraph("<b>Allocation Rule</b>", st["tbl_hdr"]),
         Paragraph("Single 2028 Priority Grid Hardening Grant awarded to the mainland district with highest projected 2028 expected annual forced outage energy (MWh/yr)", st["tbl_cell"])],
    ]
    story.append(KeepTogether([Table(meta_rows, colWidths=[100, 390])]))
    story.append(Spacer(1, 3))

    story.append(Paragraph("1. Scope, Additive Exposure Identity, and Single Grant Rule", st["h1"]))
    story.append(Paragraph(
        "This directive establishes the evaluation basis for allocating Redes Eletricas do Tejo e Norte, S.A.'s single "
        "2028 Priority Grid Hardening Grant across its six mainland Portuguese 60/15 kV operating districts: Aveiro, "
        "Braga, Coimbra, Evora, Leiria, and Setubal. All figures are assessed as of 14 May 2027 strictly from closed "
        "operational archives through 31 December 2026 and the filed 2028 regional operating plan.",
        st["body"],
    ))
    story.append(Paragraph(
        "For each district, projected 2028 expected annual forced outage energy (MWh/yr) is the exact unrounded additive "
        "sum of four mutually exclusive electrical reliability streams: E_tot = E1 + E2 + E3 + E4, covering (E1) 60/15 kV "
        "tie-transformer emergency transfer overloads, (E2) 60 kV sub-transmission disturbance exposure, (E3) 15 kV "
        "medium-voltage feeder interruption demand, and (E4) 15 kV distribution circuit outage energy following the "
        "scheduled 2028 automated sectionalizer rollout. Non-outage administrative, maintenance-contract, and operating "
        "support records sit outside electrical reliability energy accounting. The single 2028 Priority Grid Hardening "
        "Grant is awarded to the one district with the highest projected 2028 E_tot.",
        st["body"],
    ))

    story.append(Paragraph("2. Tie-Transformer Emergency Transfer Overload Exposure (E1)", st["h1"]))
    story.append(Paragraph(
        "Component E1 represents expected 2028 annual forced unserved energy (MWh/yr) resulting from N-1 emergency "
        "transfer overloads across all registered 60/15 kV tie-transformer bays in each district under the filed 2028 "
        "planned bay transfer booking schedule, bay thermal ratings, and expected 2028 annual N-1 event rates. Unserved "
        "energy occurs during a contingency event whenever actual energized pre-fault bay transfer loading plus the "
        "emergency transfer surge exceeds the bay's thermal rating over the event duration.",
        st["body"],
    ))

    story.append(Paragraph("3. 60 kV Sub-Transmission Originated Disturbance Exposure (E2)", st["h1"]))
    story.append(Paragraph(
        "Component E2 represents expected 2028 annual forced outage energy (MWh/yr) from 60 kV sub-transmission "
        "disturbances attributed to the district where each disturbance originated, including downstream customer "
        "outages propagated across interconnected 60 kV corridors and excluding customer outages caused solely by "
        "disturbances originating in another district. Projected 2028 E2 equals the three-year closed 2024 to 2026 "
        "annual average originated customer outage energy multiplied by the district's filed 2028 60 kV exposure factor.",
        st["body"],
    ))

    story.append(Paragraph("4. 15 kV Medium-Voltage Gross Demand (E3) and Post-Rollout Distribution Residual (E4)", st["h1"]))
    story.append(Paragraph(
        "Component E3 represents expected 2028 annual gross customer energy unserved (MWh/yr) during forced 15 kV "
        "medium-voltage feeder interruptions, defined as total interrupted customer electricity demand (encompassing "
        "both utility grid-supplied load and behind-the-meter self-supplied distributed load interrupted during feeder "
        "outages). Projected 2028 E3 equals the five-year closed 2022 to 2026 annual average gross interrupted demand "
        "multiplied by the district's filed 2028 medium-voltage load factor.",
        st["body"],
    ))
    story.append(Paragraph(
        "Component E4 represents expected 2028 annual residual forced outage energy (MWh/yr) across the full 15 kV "
        "distribution circuit network after completing the scheduled 2028 automated sectionalizer deployment across all "
        "remaining non-pilot circuits, combined with the ongoing expected outage energy of circuits automated under the "
        "2024 pilot, multiplied by the district's filed 2028 distribution exposure factor.",
        st["body"],
    ))

    story.append(Paragraph("5. Archive Conformance, Empirical Selection Standard, and Deliverables", st["h1"]))
    story.append(Paragraph(
        "Standard archive conformance rules apply across all operational extracts: retain the unique active operational "
        "record per record identifier (removing exact batch-retry duplicates and excluding TEST or CANCELLED diagnostic "
        "rows), canonicalize district spelling and surrounding whitespace, parse both Portuguese DD/MM/YYYY and ISO "
        "YYYY-MM-DD calendar strings uniformly, and convert busbar active-power telemetry recorded in kilowatts to "
        "megawatts (1 MW = 1,000 kW).",
        st["body"],
    ))
    story.append(Paragraph(
        "Where alternative empirical specifications exist for any reliability component, specification selection is "
        "governed by closed-archive out-of-time predictive accuracy and quantitative consistency across the operational "
        "archives. Grid planning requires two deliverables carrying identical unrounded calculations: (1) a six-row "
        "regional ranking CSV ordered descending by projected 2028 total forced outage energy showing each district's "
        "rank, grant disposition, total projected MWh/yr, E1 to E4 stream breakdown, and lead or deficit against the "
        "grant margin; and (2) a supporting spreadsheet workbook opening on the grant recommendation with live linked "
        "calculation tabs.",
        st["body"],
    ))

    out_pdf = os.path.join(target_dir, "retn_2028_priority_grant_directive.pdf")
    issued = dt.datetime(2027, 5, 7, 10, 30, tzinfo=dt.timezone.utc)
    officepdf.build(
        out_pdf,
        story,
        title="2028 Priority Grid Hardening Grant Allocation Directive",
        author="Alice Vicente",
        subject="RETN Directive RETN-GRP-2028-09",
        footer="Redes Eletricas do Tejo e Norte, S.A.  |  Directive RETN-GRP-2028-09  |  Effective 14 May 2027",
        created=issued,
        modified=issued,
    )
    return out_pdf


if __name__ == "__main__":
    tdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(tdir, exist_ok=True)
    p = write_directive(tdir)
    print("Wrote", p, os.path.getsize(p), "bytes")
