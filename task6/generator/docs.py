#!/usr/bin/env python3
"""task6/generator/docs.py (Architecture 17): Narrative governing documents for
Krakowskie Zaklady Optyki Precyzyjnej S.A. (KZOP, Krakow, Poland, PLN):
  1. kzop_2026_overhaul_notice.pdf (2-page notice via officepdf.build / LibreOffice Writer)
  2. krakow_metrology_review_minutes_dec2025.docx (review minutes via postprocess.normalize_docx)

Pins every literal WHAT definition and schedule provenance rule cleanly with ZERO
statistical method words, ZERO mechanism hints, and ZERO em/en dashes.
"""
import os
import sys

from docx import Document
from docx.shared import Mm, Pt
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(os.path.dirname(HERE)),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import officepdf as O     # noqa: E402
import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402

F = WD.FILES
ORG = WD.ORG
PEOPLE = WD.PEOPLE

LITERAL = {
    "scope": (
        "This notice sets the evaluation basis for allocating Krakowskie Zaklady Optyki "
        "Precyzyjnej S.A. (KZOP) single 2026 precision-metrology overhaul slot across the "
        "company's six optical-glass production lines: Krakow Crown, Tarnow Flint, Wroclaw "
        "Silica, Gdansk Fluorite, Poznan Barium, and Lublin Zinc."
    ),
    "hygiene": (
        "All historical metrology archives close at 2025-12-31 23:59 UTC covering the three "
        "calendar years 2023-01-01 through 2025-12-31 (1,096 days). Prior to estimation, trim "
        "surrounding text whitespace, standardize mixed DD.MM.YYYY and YYYY-MM-DD dates, and "
        "remove exact duplicate primary record identifiers once across all annealing, grinding, "
        "wavefront, scratch-episode, and slurry-telemetry logs. Forward 2026 schedules must use "
        "strictly the ratified 2026 schedule rows dated 2025-12-12; superseded preliminary rows "
        "from October 2025 are excluded from the governing calculation."
    ),
    "m1": (
        "M1 (Annealing Birefringence Exceedance Rate): Expected 2026 rejected blanks per 1,000 "
        "finished blanks whose residual optical stress birefringence strictly exceeds 18.0 nm/cm "
        "under the ratified 2026 kiln campaign schedule across the three shared annealing chambers "
        "(Kiln A, Kiln B, Kiln C), evaluated across each line's 52 ratified 2026 annealing runs."
    ),
    "m2": (
        "M2 (Grinding Sub-Surface Crack Exceedance Rate): Expected 2026 rejected blanks per 1,000 "
        "finished blanks whose sub-surface micro-crack depth strictly exceeds 12.0 um under the "
        "ratified 2026 quarterly grinding and slurry-lot allocation schedule (equal-weighted across "
        "each line's four ratified 2026 quarterly operating allocations)."
    ),
    "m3": (
        "M3 (Sustained Laser Wavefront-RMS Exceedance Rate): Expected 2026 active operating hours "
        "per 1,000 active operating hours in which true hourly laser wavefront-RMS strictly exceeds "
        "43.0 nm across three consecutive active operating hours (that is, three successive hourly "
        "states all strictly above 43.0 nm)."
    ),
    "m4": (
        "M4 (Slurry-Loop Contamination Scratch Scrap Rate): Expected 2026 scrapped blanks per "
        "1,000 planned 2026 finished blanks of line g arising from slurry-contamination scratch "
        "episodes originating at line g (inclusive of all blanks scrapped across affected lines "
        "on the shared recirculating polishing loop during those episodes), normalized by each "
        "line's annual ratified 2026 planned blank volume (in thousands of blanks, summed across "
        "the four ratified 2026 quarters)."
    ),
    "combine": (
        "Each line's projected 2026 composite non-conformance burden B_g (in PLN thousands per "
        "1,000 finished blanks) combines the four quality components at KZOP's standard rework "
        "and scrap unit costs: B_g = 0.48 * M1_g + 0.55 * M2_g + 0.50 * M3_g + 0.48 * M4_g. "
        "The single production line with the highest unrounded B_g receives the 2026 metrology "
        "overhaul slot. No electricity tariff, cullet recycling credit, or polishing-pad stockroom "
        "ledger enters B_g."
    ),
    "validation": (
        "To confirm specification accuracy across all four defect streams, each fitted model must "
        "be checked chronologically out-of-sample by fitting on 2023-2024 records and assessing "
        "predictive accuracy on observable 2025 operational outcomes. Among competing specifications "
        "for any stream, prefer the specification achieving materially tighter 2025 out-of-sample "
        "accuracy across the relevant operational regimes. Deliver an Excel workbook for engineering "
        "audit alongside a short executive slide deck presenting the single overhaul call upfront."
    ),
}


def write_spec_pdf(out_dir):
    """Build 2-page governing notice PDF via LibreOffice Writer (officepdf.build)."""
    path = os.path.join(out_dir, F["notice_pdf"])
    base = getSampleStyleSheet()
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#334155")
    pale = colors.HexColor("#EDF2F7")
    line_c = colors.HexColor("#CBD5E1")

    st_title = ParagraphStyle("T", parent=base["Title"], fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=navy, spaceAfter=4)
    st_sub = ParagraphStyle("S", parent=base["Normal"], fontName="Helvetica", fontSize=9.5, leading=13, textColor=slate, spaceAfter=8)
    st_h = ParagraphStyle("H", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=navy, spaceBefore=8, spaceAfter=3)
    st_b = ParagraphStyle("B", parent=base["Normal"], fontName="Helvetica", fontSize=9.5, leading=13, textColor=colors.HexColor("#0F172A"), spaceAfter=5)
    st_tbl = ParagraphStyle("TB", parent=base["Normal"], fontName="Helvetica", fontSize=8.5, leading=11, textColor=colors.HexColor("#0F172A"))
    st_th = ParagraphStyle("TH", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=colors.white)

    story = [
        Paragraph("KRAKOWSKIE ZAKLADY OPTYKI PRECYZYJNEJ S.A.", st_title),
        Paragraph("2026 Precision-Metrology Overhaul Evaluation Notice  |  Document Ref. KZOP/QM/2025-12  |  Effective 15 December 2025", st_sub),
        Paragraph("1. Scope, Production Lines, and Archive Conformance", st_h),
        Paragraph("1.1 Scope. " + LITERAL["scope"], st_b),
        Paragraph("1.2 Archive Close and Record Conformance. " + LITERAL["hygiene"], st_b),
    ]

    # Table of 6 optical-glass production lines & shared kiln chambers
    t_lines = [
        [Paragraph(h, st_th) for h in ["Production Line", "Plant Site", "Glass Family", "Annealing Chamber", "2026 Planned Volume (k blanks)"]],
    ]
    for ln in WD.LINES:
        m = WD.LINE_META[ln]
        t_lines.append([
            Paragraph(ln, st_tbl),
            Paragraph(m["site"], st_tbl),
            Paragraph(m["glass"], st_tbl),
            Paragraph(m["chamber"], st_tbl),
            Paragraph(f"{WD.PLAN_K[ln]:.2f}", st_tbl),
        ])
    tbl1 = Table(t_lines, colWidths=[115, 95, 130, 80, 95])
    tbl1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), navy),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, pale]),
        ("GRID", (0, 0), (-1, -1), 0.4, line_c),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.extend([
        Spacer(1, 3),
        tbl1,
        Spacer(1, 6),
        Paragraph("2. Contractual 2026 Quality-Loss Component Definitions", st_h),
        Paragraph("2.1 " + LITERAL["m1"], st_b),
        Paragraph("2.2 " + LITERAL["m2"], st_b),
        PageBreak(),
        Paragraph("2.3 " + LITERAL["m3"], st_b),
        Paragraph("2.4 " + LITERAL["m4"], st_b),
        Paragraph("3. Composite Non-Conformance Burden and Overhaul Allocation", st_h),
        Paragraph("3.1 Burden Formula and Single-Slot Selection Rule. " + LITERAL["combine"], st_b),
    ])

    t_weights = [
        [Paragraph(h, st_th) for h in ["Component", "Measured Non-Conformance Event", "Specification Ceiling", "Unit Weight (PLN k / 1,000)"]],
        [Paragraph("M1", st_tbl), Paragraph("Annealing stress birefringence reject blanks per 1,000 finished blanks", st_tbl), Paragraph("Strictly > 18.0 nm/cm", st_tbl), Paragraph("0.48", st_tbl)],
        [Paragraph("M2", st_tbl), Paragraph("Grinding sub-surface crack reject blanks per 1,000 finished blanks", st_tbl), Paragraph("Strictly > 12.0 um", st_tbl), Paragraph("0.55", st_tbl)],
        [Paragraph("M3", st_tbl), Paragraph("Sustained 3-consecutive-hour laser wavefront exceedance hours per 1,000 active hrs", st_tbl), Paragraph("Strictly > 43.0 nm (3 hrs)", st_tbl), Paragraph("0.50", st_tbl)],
        [Paragraph("M4", st_tbl), Paragraph("Line-originated slurry-contamination scratch scrap per 1,000 planned blanks", st_tbl), Paragraph("Episode-originated scrap", st_tbl), Paragraph("0.48", st_tbl)],
    ]
    tbl2 = Table(t_weights, colWidths=[60, 225, 125, 105])
    tbl2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), navy),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, pale]),
        ("GRID", (0, 0), (-1, -1), 0.4, line_c),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.extend([
        Spacer(1, 3),
        tbl2,
        Spacer(1, 6),
        Paragraph("3.2 Chronological 2025 Accuracy Checks and Deliverables. " + LITERAL["validation"], st_b),
        Spacer(1, 8),
        Paragraph(
            f"Issued by: {PEOPLE['director']} (Director of Industrial Metrology) and {PEOPLE['metrology_lead']} "
            f"(Lead Quality Statistician), {ORG}, Krakow, Poland.",
            st_sub,
        ),
    ])

    import datetime as _dt
    O.build(
        path,
        story,
        title="KZOP 2026 Precision-Metrology Overhaul Evaluation Notice",
        author=PEOPLE["director"],
        subject="2026 Optical-Glass Line Overhaul Allocation Specification",
        footer=f"{ORG}  |  KZOP/QM/2025-12  |  2026 Overhaul Evaluation Notice",
        created=_dt.datetime(2025, 12, 15, 13, 10, 0, tzinfo=_dt.timezone.utc),
        modified=_dt.datetime(2025, 12, 15, 13, 22, 18, tzinfo=_dt.timezone.utc),
        margin_mm=17,
        top_mm=16,
        bottom_mm=16,
    )
    return path


def write_memo_docx(out_dir):
    """Build executive metrology review minutes DOCX via python-docx + postprocess.normalize_docx."""
    path = os.path.join(out_dir, F["memo_docx"])
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Mm(20)
        sec.bottom_margin = Mm(20)
        sec.left_margin = Mm(22)
        sec.right_margin = Mm(22)

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)

    p0 = doc.add_paragraph()
    r0 = p0.add_run(f"{ORG} - EXECUTIVE METROLOGY REVIEW MINUTES")
    r0.bold = True
    r0.font.size = Pt(13)

    meta_lines = [
        "Meeting Date: 18 December 2025 (Krakow-Czyzyny Conference Room B)",
        f"Chair: {PEOPLE['director']} (Director of Industrial Metrology)",
        f"Attendees: {PEOPLE['metrology_lead']} (Quality Engineering), {PEOPLE['furnace_lead']} (Annealing Kilns), "
        f"{PEOPLE['grinding_lead']} (Optical Grinding), {PEOPLE['slurry_lead']} (Polishing Loop Operations)",
        "Reference: 2026 Single-Slot Metrology Overhaul Readiness and Archive Freeze",
    ]
    for ml in meta_lines:
        p = doc.add_paragraph(ml)
        p.paragraph_format.space_after = Pt(2)

    doc.add_heading("1. Ratification of 2026 Production Schedules", level=2)
    doc.add_paragraph(
        "The operating board formally ratified the 2026 kiln campaign sequence and quarterly grinding slurry "
        "allocations on 12 December 2025. Both scheduling CSV exports retain October 2025 PRELIMINARY rows "
        "for audit traceability; all 2026 overhaul burden evaluations must filter strictly to RATIFIED "
        "(2025-12-12) records. Annual planned 2026 production volumes are fixed at 2.60k blanks for Krakow Crown, "
        "3.20k for Tarnow Flint, 4.20k for Wroclaw Silica, 2.45k for Gdansk Fluorite, 2.40k for Poznan Barium, "
        "and 4.20k for Lublin Zinc."
    )

    doc.add_heading("2. Archive Close and Plant Operations Context", level=2)
    doc.add_paragraph(
        "Metrology data extracts close at 31 December 2025 23:59 UTC (full three-year window 2023-2025). "
        "Shift-handover exports occasionally re-transmit identical primary-key rows across annealing blanks, "
        "kiln sequences, grinding runs, laser wavefront logs, scratch episodes, and slurry particle counters; "
        "deduplicating once on primary keys restores exact production records. Each annealing chamber (Kiln A, "
        "Kiln B, Kiln C) serves two glass families in chronological chamber run order, and all six polishing "
        "lines share the plant's central recirculating slurry manifold."
    )

    doc.add_heading("3. Records Outside Non-Conformance Burden Scope", level=2)
    doc.add_paragraph(
        "For financial reference during capital budgeting, Procurement uploaded the 2023-2025 Polish industrial "
        "electricity tariff index and the cullet-recycling and polishing-pad stockroom workbook into the shared "
        "data folder. Those two commercial ledgers do not enter the four-component quality non-conformance burden "
        "B_g defined in Notice KZOP/QM/2025-12. Engineering will convene in early January 2026 to review the "
        "completed workbook and executive slide deck and lock the single 2026 overhaul slot."
    )

    doc.save(path)
    PP.normalize_docx(
        path,
        creator=PEOPLE["metrology_lead"],
        last_by=PEOPLE["director"],
        created="2025-12-18T14:05:00Z",
        modified="2025-12-18T15:40:00Z",
        revision=4,
        total_time=42,
        seed=WD.SEED,
        title="KZOP Krakow Metrology Review Minutes - December 2025",
        company=ORG,
    )
    return path


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out, exist_ok=True)
    print("PDF:", write_spec_pdf(out))
    print("DOCX:", write_memo_docx(out))
