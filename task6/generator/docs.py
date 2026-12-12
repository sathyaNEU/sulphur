#!/usr/bin/env python3
"""task6/generator/docs.py (Architecture 16): Governing narrative documents for
Pohjola Massatutkimus Oy (Tampere and Turku, Finland; EUR; 2026 quality-guarantee surcharge dials):
  1. pohjola_2026_tariff_specification.pdf (2-page governing specification via officepdf.py / LibreOffice Writer)
  2. tampere_operations_committee_note_oct2025.docx (committee note via postprocess.normalize_docx)

Pins every WHAT definition and factual operational provenance condition cleanly with ZERO
statistical method words, ZERO modeling hints, and ZERO em/en dashes.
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

# Exact literal WHAT definitions and factual operational provenance (zero statistical methods or hints)
LITERAL = {
    "scope": (
        "This specification governs the 2026 contractual quality-guarantee surcharge dial setting "
        "across Pohjola Massatutkimus Oy's six processed bulk mineral streams shipped through "
        "Tampere Works and Turku Terminal: Quartz Sand, Feldspar Fines, Dolomite Gravel, "
        "Olivine Grit, Talc Powder, and Apatite Concentrate."
    ),
    "hygiene": (
        "Historical quality, analyzer, and kiln production archives close on 30 September 2025 "
        "(1,004 calendar days from 1 January 2023 through 30 September 2025). Routine batch-export "
        "duplicate rows in laboratory assay, field sampling, controller fallback, silo discharge, "
        "and kiln batch logs are removed once on primary identifiers (lot_id, spell_id, "
        "discharge_day_id, and batch_id) after trimming text whitespace and normalizing date "
        "strings. All 2026 operating settings use exclusively the RATIFIED (2025-10-14) rows in "
        "operating_schedule_2026.csv and exclude superseded PRELIMINARY (2025-08-29) rows."
    ),
    "dials": (
        "Each mineral stream is assigned independently to one of four contractual 2026 "
        "quality-guarantee surcharge dial levels (EUR 12/kt, EUR 18/kt, EUR 24/kt, or EUR 30/kt) "
        "on its unrounded expected 2026 composite exposure E_g (EUR per kilotonne shipped): "
        "streams strictly below EUR 12.0/kt receive EUR 12/kt; streams at least EUR 12.0/kt and "
        "strictly below EUR 18.0/kt receive EUR 18/kt; streams at least EUR 18.0/kt and strictly "
        "below EUR 24.0/kt receive EUR 24/kt; and streams at or above EUR 24.0/kt receive EUR 30/kt."
    ),
    "step1": (
        "Commercial Barge-Lot Impurity Rejection Rate (R1, per 1,000 commercial 64-tonne barge "
        "lots) measures each stream's expected number of shipped 64-tonne barge lots per 1,000 "
        "whose true underlying barge-lot impurity index strictly exceeds 14.0. In routine loading "
        "operations, lot_impurity_assays_2023_2025.csv records one homogenized laboratory sample-jar "
        "assay per shipped barge lot; field crews extract standard 2-kg sampling spears into each "
        "jar and log shift sampling details in field_sampling_logs_2023_2025.csv. Contractual customer "
        "rejection applies to the true 64-tonne barge-lot grade (32,000 standard 2-kg spear "
        "equivalents) exceeding 14.0 rather than to an individual sample-jar laboratory reading."
    ),
    "step2": (
        "Expected 2026 Stale-Certificate Fallback Hours (R2, hours per 1,000 analyzer operating "
        "hours) measures each stream's expected 2026 stale-certificate fallback hours per 1,000 "
        "active inline analyzer operating hours under the ratified 2026 cache_ttl_hours parameter "
        "in operating_schedule_2026.csv. Each mineral stream runs four parallel inline analyzers "
        "continuously across all operating hours. During any upstream analyzer outage, the plant "
        "blending controller continues serving the last valid quality certificate for the active "
        "cache_ttl_hours duration logged in controller_cache_config_history_2023_2025.csv; only "
        "outage duration strictly past that cache validity timer places the controller into "
        "stale-certificate fallback recorded in controller_fallback_spells_2023_2025.csv."
    ),
    "step3": (
        "Expected 2026 Silo-Chute Off-Grade Discharge Rate (R3, per 1,000 kilotonnes) measures "
        "each stream's expected full-year 2026 daily off-grade discharge rate per 1,000 kt at its "
        "silo discharge chute under the 2026 quarry bench feed profile in quarry_2026_bench_assays.csv. "
        "Historical daily chute discharge rates and daily bulk feed averages appear in "
        "silo_discharge_quality_2023_2025.csv, while individual kiln discharge batches feeding "
        "each storage silo are logged in kiln_discharge_batches_2023_2025.csv. Expected 2026 "
        "rates are evaluated on an annualized full-year basis."
    ),
    "formula": (
        "Each stream's expected 2026 composite quality-guarantee exposure E_g (EUR per kilotonne) "
        "is the additive sum of the three disjoint quality streams: "
        "E_g = 0.042 * R1_g + 0.055 * R2_g + 0.055 * R3_g. "
        "The tariff weights reflect Pohjola Massatutkimus Oy's 2026 contract claim schedule: "
        "(a) EUR 0.042/kt per 1-per-1,000 commercial barge-lot impurity rejection point; "
        "(b) EUR 0.055/kt per expected stale-certificate fallback hour per 1,000 analyzer hours; "
        "and (c) EUR 0.055/kt per expected chute off-grade discharge unit per 1,000 kt. "
        "External rail freight tariffs and plant electricity or coastal bunker logs are separate "
        "logistics records excluded from quality-guarantee surcharge exposure."
    ),
    "verification": (
        "All 2026 distribution forecasts shall be estimated from the closed January 2023 through "
        "September 2025 operating archives, checked chronologically by fitting on 2023 to 2024 "
        "records and evaluating against observable 2025 actuals across all three quality streams, "
        "and reported with sensitivity across reasonable specification choices."
    ),
}


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=8.9, leading=12.1, spaceAfter=4.2)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=12.4, leading=15.2, spaceAfter=3.2)
    h2 = ParagraphStyle(
        "h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=9.8, leading=12.5,
        spaceBefore=6.5, spaceAfter=2.4, keepWithNext=1,
    )
    meta = ParagraphStyle("meta", parent=ss["Normal"], fontName="Helvetica", fontSize=8.2, leading=10.6, spaceAfter=2.2)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.1, leading=10.0)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.1, leading=10.0)
    return body, h1, h2, meta, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E7EFF4")),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#6D8196")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.4),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def write_spec_pdf(target_dir):
    body, h1, h2, meta, cell, hdr = _styles()
    story = [
        Paragraph("POHJOLA MASSATUTKIMUS OY  |  TAMPERE & TURKU, FINLAND", meta),
        Paragraph("Pohjola 2026 Bulk-Mineral Quality Tariff Specification", h1),
        Paragraph("Contractual Quality-Guarantee Surcharge Dial Schedule Across Six Mineral Streams", meta),
        Paragraph(
            f"Specification Owner: {PEOPLE['qa_head']}, Head of Quality Assurance  |  "
            "Contract Year: 2026 (1 January to 31 December 2026)  |  Issue Date: 15 October 2025",
            meta,
        ),
        Spacer(1, 4.5),
        Paragraph("1. Scope, Archive Conformance, and Surcharge Dial Levels", h2),
        Paragraph("1.1 Mineral Stream Scope. " + LITERAL["scope"], body),
        Paragraph("1.2 Archive Close and Record Conformance. " + LITERAL["hygiene"], body),
        Paragraph("1.3 Surcharge Dial Levels. " + LITERAL["dials"], body),
        Spacer(1, 2.5),
        _grid(
            [
                ["2026 Surcharge Dial", "Unrounded Composite Exposure E_g (EUR / kt)", "Contract Billing Band"],
                ["EUR 12/kt", "E_g strictly below EUR 12.0/kt", "Base assurance tier"],
                ["EUR 18/kt", "EUR 12.0/kt <= E_g < EUR 18.0/kt", "Standard surcharge tier"],
                ["EUR 24/kt", "EUR 18.0/kt <= E_g < EUR 24.0/kt", "Elevated surcharge tier"],
                ["EUR 30/kt", "E_g at or above EUR 24.0/kt", "Maximum surcharge tier"],
            ],
            [36, 82, 54],
            cell,
            hdr,
        ),
        Spacer(1, 4.5),
        Paragraph("2. Quality Distribution Definitions and Tariff Weights", h2),
        Paragraph("2.1 " + LITERAL["step1"], body),
        Paragraph("2.2 " + LITERAL["step2"], body),
        PageBreak(),
        Paragraph("2.3 " + LITERAL["step3"], body),
        Paragraph("2.4 Composite Exposure Formula. " + LITERAL["formula"], body),
        Spacer(1, 2.5),
        _grid(
            [
                ["Quality Exposure Component", "2026 Unit Basis", "Tariff Weight"],
                ["Commercial Barge-Lot Impurity Rejection (R1)", "True 64t barge lots > 14.0 per 1,000 lots", "0.042 x R1_g (EUR/kt)"],
                ["Stale-Certificate Fallback Hours (R2)", "Expected fallback hrs per 1,000 analyzer operating hrs", "0.055 x R2_g (EUR/kt)"],
                ["Silo-Chute Off-Grade Discharge Rate (R3)", "Expected full-year off-grade units per 1,000 kt", "0.055 x R3_g (EUR/kt)"],
            ],
            [58, 72, 42],
            cell,
            hdr,
        ),
        Spacer(1, 4.5),
        Paragraph("3. Historical Verification and Submission Package", h2),
        Paragraph("3.1 Chronological 2025 Checks. " + LITERAL["verification"], body),
        Paragraph(
            "3.2 Required Deliverables. Submit: (i) a machine-readable JSON file for the commercial "
            "billing engine carrying each mineral stream's final 2026 surcharge dial, unrounded "
            "composite exposure E_g, component 2026 rate forecasts (R1, R2, R3), and 2025 check "
            "summary; and (ii) a formula-linked Excel workbook for committee review carrying the "
            "surcharge dial summary, archive reconciliation counts, fitted per-stream distribution "
            "models, 2025 chronological comparisons, and specification sensitivity tables.",
            body,
        ),
    ]
    _, author, created, modified = WD.PDF_STAMP
    out_path = os.path.join(target_dir, F["spec_pdf"])
    O.build(
        out_path,
        story,
        title="Pohjola 2026 Bulk-Mineral Quality Tariff Specification",
        author=author,
        subject="2026 Bulk-Mineral Quality-Guarantee Surcharge Dial Specification",
        footer="Pohjola 2026 Bulk-Mineral Quality Tariff Specification | Pohjola Massatutkimus Oy",
        created=created,
        modified=modified,
    )
    return out_path


def write_memo_docx(target_dir):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Mm(20)
        sec.bottom_margin = Mm(20)
        sec.left_margin = Mm(22)
        sec.right_margin = Mm(22)

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)

    p = doc.add_paragraph()
    r = p.add_run("POHJOLA MASSATUTKIMUS OY")
    r.bold = True
    r.font.size = Pt(12)

    p = doc.add_paragraph()
    r = p.add_run("Tampere Operations & Quality Assurance Committee Note (October 2025)")
    r.bold = True
    r.font.size = Pt(13)

    doc.add_paragraph(
        f"Meeting Date: 14 October 2025  |  Issued: 16 October 2025  |  Location: Tampere Works\n"
        f"Chair: {PEOPLE['ops_chair']} (Operations Committee Chair)\n"
        f"Quality Lead: {PEOPLE['qa_head']} (Head of Quality Assurance)\n"
        f"Attendees: {PEOPLE['plant_eng']} (Plant & Silo Engineering), {PEOPLE['lab_lead']} (Laboratory Operations), "
        f"{PEOPLE['control_eng']} (Process Controls), {PEOPLE['stat_lead']} (Industrial Statistics), "
        f"{PEOPLE['finance']} (Commercial Finance)"
    )

    sections = [
        (
            "1. Ratification of the 2026 Operating Schedule",
            f"{PEOPLE['ops_chair']} confirmed that the Operations Committee ratified the final 2026 "
            "stream operating schedule on 14 October 2025 (recorded as revision_status = RATIFIED "
            "in operating_schedule_2026.csv). The earlier August working schedule (PRELIMINARY, "
            "2025-08-29) is superseded and excluded from all 2026 customer tariff calculations."
        ),
        (
            "2. Laboratory Sampling, Inline Analyzer Timers, and 2026 Quarry Benches",
            f"{PEOPLE['lab_lead']} noted that Tampere and Turku loading crews submit one composite "
            "laboratory jar per 64-tonne barge lot to lot_impurity_assays_2023_2025.csv, while "
            "field sampling logs (field_sampling_logs_2023_2025.csv) retain local Finnish "
            "DD.MM.YYYY date strings on roughly a quarter of shift uploads. "
            f"{PEOPLE['control_eng']} confirmed that all six mineral streams run four parallel "
            "inline analyzers continuously and that historical controller firmware and cache "
            "validity settings are logged in controller_cache_config_history_2023_2025.csv. "
            f"{PEOPLE['plant_eng']} reported that 2026 quarry bench exploration core assays have "
            "been finalized in quarry_2026_bench_assays.csv ahead of the January cutover."
        ),
        (
            "3. Archive Freeze and Commercial Logistics Files",
            f"{PEOPLE['qa_head']} confirmed that historical production and quality archives closed "
            "at 30 September 2025; routine nightly EDI retries occasionally insert exact duplicate "
            "rows carrying identical primary record keys. "
            f"{PEOPLE['finance']} noted that VR rail freight tariff indices and Tampere/Turku "
            "electricity and coastal bunker schedules were circulated in the same autumn review "
            "folder for annual budgeting and sit outside the quality-guarantee surcharge schedule."
        ),
    ]
    for title, text in sections:
        hp = doc.add_paragraph()
        hr = hp.add_run(title)
        hr.bold = True
        hr.font.size = Pt(11)
        doc.add_paragraph(text)

    out_path = os.path.join(target_dir, F["memo_docx"])
    doc.save(out_path)
    _, creator, last_by, created, modified = WD.DOCX_STAMP
    PP.normalize_docx(
        out_path,
        creator=creator,
        last_by=last_by,
        created=created,
        modified=modified,
        revision=3,
        total_time=38,
        seed=WD.SEED + 23,
        title="Tampere Operations and Quality Assurance Committee Note - October 2025",
        company=ORG,
    )
    return out_path


if __name__ == "__main__":
    out_dir = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out_dir, exist_ok=True)
    print("Wrote:", write_spec_pdf(out_dir))
    print("Wrote:", write_memo_docx(out_dir))
