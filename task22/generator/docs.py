#!/usr/bin/env python3
"""
task22/generator/docs.py
========================
Builds Pohjanmaa Alueverkko Oy's governing directive PDF
(pohjanmaa_2028_overhaul_dispatch_directive.pdf) via the house LibreOffice
Writer wrapper (.claude/skills/reduce-house-fixes/scripts/writers/officepdf.py).

Strictly WHAT-only: pins scope, additive identity, overhaul thresholds,
operational system descriptions, archive conformance rules, out-of-time and
cross-subgroup verification criterion, and deliverable specifications.
Zero statistical method names, zero column lists, zero distractor filenames,
zero em dashes.
"""
import os
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import officepdf  # noqa: E402


def _styles():
    navy = colors.HexColor("#14365D")
    slate = colors.HexColor("#4A5568")
    dark = colors.HexColor("#1A202C")
    return {
        "kicker": ParagraphStyle("kicker", fontName="Helvetica-Bold", fontSize=8.5, textColor=slate, spaceBefore=0, spaceAfter=2),
        "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=14.0, textColor=navy, spaceBefore=2, spaceAfter=4),
        "subtitle": ParagraphStyle("subtitle", fontName="Helvetica", fontSize=9.2, textColor=slate, spaceBefore=0, spaceAfter=8),
        "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=10.8, textColor=navy, spaceBefore=9, spaceAfter=3.5),
        "body": ParagraphStyle("body", fontName="Helvetica", fontSize=9.1, textColor=dark, spaceBefore=0, spaceAfter=4.5, alignment=TA_JUSTIFY),
        "bullet": ParagraphStyle("bullet", fontName="Helvetica", fontSize=9.0, textColor=dark, spaceBefore=0, spaceAfter=3.0, alignment=TA_LEFT),
        "tbl_hdr": ParagraphStyle("tbl_hdr", fontName="Helvetica-Bold", fontSize=8.2, textColor=navy, spaceBefore=0, spaceAfter=0),
        "tbl_cell": ParagraphStyle("tbl_cell", fontName="Helvetica", fontSize=8.1, textColor=dark, spaceBefore=0, spaceAfter=0),
    }


def write_directive(target_dir):
    st = _styles()
    story = []

    story.append(Paragraph("POHJANMAA ALUEVERKKO OY  |  SUBSTATION ASSET PLANNING &amp; RELIABILITY", st["kicker"]))
    story.append(Paragraph("2028 Substation Overhaul Window Dispatch Directive", st["title"]))
    story.append(Paragraph("Directive Ref. PAV-OPS-2028-11  |  Issued 6 April 2027  |  Effective as of 12 April 2027", st["subtitle"]))

    meta_rows = [
        [Paragraph("<b>Issuing Office</b>", st["tbl_hdr"]),
         Paragraph("Substation Asset Planning, Oulu (Katriina Harju, Head of Substation Asset Planning)", st["tbl_cell"])],
        [Paragraph("<b>Regional Leads</b>", st["tbl_hdr"]),
         Paragraph("Raimo Korpi (Kajaani), Kati Tamminen (Kokkola, Vaasa), Jaakko Lahti (Kuopio), Tuulikki Salmi (Rovaniemi)", st["tbl_cell"])],
        [Paragraph("<b>Archive Cutoff</b>", st["tbl_hdr"]),
         Paragraph("Closed operational and asset archives through 31 December 2026; target overhaul planning year 2028", st["tbl_cell"])],
        [Paragraph("<b>Planning Basis</b>", st["tbl_hdr"]),
         Paragraph("Expected annual unplanned equipment-failure outage energy (MWh/yr) across 110/220/20 kV regional substation districts", st["tbl_cell"])],
    ]
    story.append(KeepTogether([Table(meta_rows, colWidths=[105, 385])]))
    story.append(Spacer(1, 4))

    story.append(Paragraph("1. Scope, Additive Exposure Identity, and 2028 Overhaul Windows", st["h1"]))
    story.append(Paragraph(
        "This directive governs 2028 major substation overhaul window scheduling across Pohjanmaa Alueverkko Oy's six "
        "regional operating districts: Kajaani, Kokkola, Kuopio, Oulu, Rovaniemi, and Vaasa. Window assignment is "
        "evaluated as of 12 April 2027 strictly from closed operational archives through 31 December 2026 and the filed "
        "2028 regional asset outlook.",
        st["body"],
    ))
    story.append(Paragraph(
        "For each district, projected 2028 expected annual unplanned equipment-failure outage energy (MWh/yr) is the "
        "exact additive sum of four mutually exclusive asset-subsystem exposures: E_tot = E1 + E2 + E3 + E4, covering "
        "(E1) 110/20 kV power transformer thermal overloads, (E2) 110/220 kV overhead conductor thermal sag and icing "
        "fatigue, (E3) medium-voltage circuit-breaker switching failures, and (E4) underground 20 kV cable-joint "
        "insulation failures. Routine site security patrols and civil winter road maintenance sit outside equipment "
        "reliability energy accounting.",
        st["body"],
    ))

    win_rows = [
        [Paragraph("<b>2028 Overhaul Window</b>", st["tbl_hdr"]),
         Paragraph("<b>Projected 2028 Total (MWh/yr)</b>", st["tbl_hdr"]),
         Paragraph("<b>Operational Dispatch Commitment</b>", st["tbl_hdr"])],
        [Paragraph("Defer to 2029", st["tbl_cell"]),
         Paragraph("Strictly below 420.0 MWh/yr", st["tbl_cell"]),
         Paragraph("Standard preventive upkeep only; defer major substation outage slot to 2029.", st["tbl_cell"])],
        [Paragraph("Autumn 2028", st["tbl_cell"]),
         Paragraph("From 420.0 up to strictly below 620.0 MWh/yr", st["tbl_cell"]),
         Paragraph("Schedule standard Autumn 2028 overhaul outage slot and regional mobile crew.", st["tbl_cell"])],
        [Paragraph("Spring 2028", st["tbl_cell"]),
         Paragraph("At 620.0 MWh/yr or above", st["tbl_cell"]),
         Paragraph("Allocate priority Spring 2028 overhaul window with pre-staged spare transformers and rigs.", st["tbl_cell"])],
    ]
    story.append(KeepTogether([Table(win_rows, colWidths=[105, 145, 240])]))
    story.append(Spacer(1, 3))

    story.append(Paragraph("2. Power Transformer Thermal-Overload Exposure (E1)", st["h1"]))
    story.append(Paragraph(
        "Component E1 represents expected 2028 annual forced outage energy (MWh/yr) from power transformer winding and "
        "bushing thermal overloads across all active district substations, including both legacy oil-relay stations and "
        "fiber-optic pilot stations. SCADA records a provisional outage-energy estimate upon each forced trip across "
        "2023 to 2026. Post-event engineering desk reviews cover half of legacy episodes and all pilot episodes; the "
        "review workstation pre-populates the provisional SCADA energy figure on screen prior to engineer confirmation. "
        "Independent blind fiber-optic hot-spot sensor audits provide verified completed outage energy on equipped "
        "pilot stations. Projected 2028 annual E1 equals the 4-year closed annual average total actual transformer "
        "outage energy across both station classes multiplied by the district's filed 2028 transformer load factor.",
        st["body"],
    ))

    story.append(Paragraph("3. 110/220 kV Overhead Conductor Thermal-Sag Exposure (E2)", st["h1"]))
    story.append(Paragraph(
        "Component E2 represents expected 2028 annual forced outage energy (MWh/yr) across all active 110 kV and 220 kV "
        "overhead transmission spans on the asset register under the filed 2028 planned dispatch shifts. Historical "
        "span-year outage panels span 2021 through 2026 alongside physical span attributes. Forward 2028 projections "
        "evaluate every registered span at its 2028 conductor age (2026 registered age plus 2 years) and its filed 2028 "
        "planned net dispatch shift. Grid Control separately archives quarterly sending-busbar phase-angle telemetry "
        "alongside each busbar's fixed nominal transformer-tap reference angle for the same 2021 to 2026 window.",
        st["body"],
    ))

    story.append(Paragraph("4. Medium-Voltage Circuit-Breaker Switching Exposure (E3)", st["h1"]))
    story.append(Paragraph(
        "Component E3 represents expected 2028 annual forced switching-failure outage energy (MWh/yr) for the active "
        "December 2026 MV circuit-breaker fleet. Historical 2022 through 2025 annual breaker cohorts pair year-end "
        "depot wear snapshots and asset attributes with realized next-year switching-failure energy. Substation RTUs "
        "also log transaction-grain breaker operations and field servicing events across 2022 through 2026, recording "
        "fault-clearing trip batches with cumulative interrupting current and trip counts, line switching operations, "
        "contact-dressing services, and spring-recharge services. Forward 2028 expected E3 evaluates the active "
        "December 2026 breaker fleet at 2028 breaker age (2026 age plus 2 years) multiplied by the district's filed "
        "2028 breaker duty factor.",
        st["body"],
    ))

    story.append(Paragraph("5. Underground Cable-Joint Insulation Exposure (E4) and Archive Conformance", st["h1"]))
    story.append(Paragraph(
        "Component E4 represents expected 2028 annual forced outage energy (MWh/yr) from 20 kV underground cable-joint "
        "insulation failures across the active 2026 inspected joint fleet. Historical 2022 through 2025 cohorts record "
        "four quarterly substation partial-discharge inspection grades (G1_HEALTHY through G4_CRITICAL) alongside "
        "next-year forced outage energy. During 2026, district inspection crews completed four quarterly partial-discharge "
        "inspection rounds across the active joint fleet under the 2026 field inspection transition, with 2027 failure "
        "outcomes not yet closed. Projected 2028 E4 evaluates the active 2026 joint fleet multiplied by the filed 2028 "
        "cable-joint exposure factor.",
        st["body"],
    ))
    story.append(Paragraph(
        "Archive conformance rules apply uniformly across all operational extracts: retain the unique active operational "
        "record per record identifier (removing exact batch-retry duplicates and excluding TEST or CANCELLED diagnostic "
        "rows), canonicalize regional district casing and surrounding whitespace, standardize mixed Finnish DD.MM.YYYY "
        "and ISO YYYY-MM-DD calendar strings, and express busbar angular telemetry in degrees where records carry "
        "milliradian units (degrees = milliradians * 180 / (1000 * pi)).",
        st["body"],
    ))

    story.append(Paragraph("6. Verification Standard and Required Deliverables", st["h1"]))
    story.append(Paragraph(
        "Where candidate specifications exist for any subsystem component, specification selection is governed by "
        "out-of-time closed historical predictive accuracy and quantitative consistency across station classes, "
        "operating regimes, asset cohorts, and 2026 inspection sequences. Asset planning requires two outputs carrying "
        "identical unrounded calculations: (1) a six-row scheduling CSV holding each district's 2028 overhaul window, "
        "total projected MWh/yr, E1 to E4 breakdown, and margins to the 420.0 and 620.0 MWh thresholds; and (2) a "
        "supporting spreadsheet workbook opening on the district overhaul calls with linked calculation tabs.",
        st["body"],
    ))

    out_pdf = os.path.join(target_dir, "pohjanmaa_2028_overhaul_dispatch_directive.pdf")
    import datetime as dt
    issued = dt.datetime(2027, 4, 6, 9, 15, tzinfo=dt.timezone.utc)
    officepdf.build(
        out_pdf,
        story,
        title="2028 Substation Overhaul Window Dispatch Directive",
        author="Katriina Harju",
        subject="Pohjanmaa Alueverkko Oy Directive PAV-OPS-2028-11",
        footer="Pohjanmaa Alueverkko Oy  |  Directive PAV-OPS-2028-11  |  Effective 12 April 2027",
        created=issued,
        modified=issued,
    )
    return out_pdf


if __name__ == "__main__":
    tdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(tdir, exist_ok=True)
    p = write_directive(tdir)
    print("Wrote", p, os.path.getsize(p), "bytes")
