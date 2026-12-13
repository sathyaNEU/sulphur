#!/usr/bin/env python3
"""Generate governing PDF specification (via officepdf.py) and Swedish lab circular DOCX
(via python-docx + postprocess.normalize_docx) for task6 (Architecture 19).
"""
import os
import sys

from docx import Document
from docx.shared import Mm, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
WRITERS = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import officepdf as OPDF  # noqa: E402
import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#3A4A5A")
    dark = colors.HexColor("#111111")
    return {
        "kicker": ParagraphStyle("Kicker", fontName="Helvetica-Bold", fontSize=8.0, textColor=slate, spaceAfter=2),
        "title": ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=14.0, textColor=navy, spaceAfter=4),
        "subtitle": ParagraphStyle("Subtitle", fontName="Helvetica-Oblique", fontSize=9.0, textColor=slate, spaceAfter=8),
        "h1": ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.5, textColor=navy, spaceBefore=9, spaceAfter=3),
        "body": ParagraphStyle("Body", fontName="Helvetica", fontSize=9.0, textColor=dark, spaceAfter=4.5),
        "cell_h": ParagraphStyle("CellH", fontName="Helvetica-Bold", fontSize=8.2, textColor=navy),
        "cell": ParagraphStyle("Cell", fontName="Helvetica", fontSize=8.2, textColor=dark),
    }


def write_spec_pdf(out_dir):
    """Write VKF_TQ_2027_Qualification_Standard.pdf through officepdf.build."""
    st = _styles()
    p = lambda txt, key="body": Paragraph(txt, st[key])
    ch = lambda txt: Paragraph(txt, st["cell_h"])
    cc = lambda txt: Paragraph(txt, st["cell"])

    tbl_data = [
        [ch("Parameter"), ch("Ratified Value"), ch("Qualification Meaning")],
        [cc("Candidate Formulations"), cc("Alumina-Dense, Zirconia-Core, Silicon-Nitride, Mullite-Fiber, Spinel-Matrix"), cc("Five candidate 2027 insulator bodies assessed independently")],
        [cc("Internal Pore Limit (C_pore)"), cc("60.0 um (strictly greater)"), cc("True 3D spherical internal pore diameter D_3D > 60.0 um")],
        [cc("Bushing Early Horizon (tau_early)"), cc("400.0 operating hours (at or below)"), cc("Single individual bushing lifetime T_indiv <= 400.0 h")],
        [cc("Severe Seam Limit (C_seam)"), cc("45.0 mm (strictly greater)"), cc("Individual micro-delamination length X_indiv > 45.0 mm per m")],
        [cc("Collar Exposure Length (L_collar)"), cc("0.095 m (95.0 mm)"), cc("Standardized HV termination collar length in survival factor")],
        [cc("Survival Qualification Floor (R_min)"), cc("0.700 (70.0%, unrounded)"), cc("Qualifies iff unrounded R_sys,g >= 0.700; fails strictly below")],
    ]
    tbl = Table(tbl_data, colWidths=[125, 145, 210])
    tbl.setStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF5")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BCC8D6")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ])

    story = [
        p("VASTERAS KERAMIK OCH FIBER AB  |  TYPE-QUALIFICATION STANDARD VKF-TQ-2027", "kicker"),
        p("2027 High-Voltage Ceramic Insulator Type-Qualification Standard", "title"),
        p(f"Issued: 15 December 2026  |  Effective: 1 January 2027  |  Owner: {WD.PEOPLE['director']} (Materials Qualification, Vasteras)", "subtitle"),

        p("1. Scope, Archive Freeze, and Metrology Conformance", "h1"),
        p("<b>1.1 Covered Candidate Formulations.</b> This standard governs 2027 commercial type qualification for five "
          "candidate ceramic-composite high-voltage insulator formulations manufactured by Vasteras Keramik och Fiber AB "
          "across Vasteras, Linkoping, and Karlstad, Sweden: Alumina-Dense, Zirconia-Core, Silicon-Nitride, "
          "Mullite-Fiber, and Spinel-Matrix. The archived ceramic lot Corundum-Ref-2025 is a laboratory reference "
          "material tested across multiple equipment configurations for calibration verification and is not a 2027 "
          "qualification candidate."),
        p("<b>1.2 Archive Close, Ratified Specification, and Excluded Records.</b> All laboratory test archives close on "
          "2026-12-31. Only the RATIFIED_2026-12-15 entry in qualification_spec_2027.json governs 2027 qualification; "
          "the earlier provisional 2026-09-14 draft is superseded and shall not be used for qualification calls. "
          "Nord Pool SE3 furnace sintering electricity tariffs (kiln_sintering_energy_tariff_2026.xlsx), incoming raw "
          "ceramic oxide powder vendor purity certificates (raw_powder_batch_assay_certs_2026.json), and the SWEDAC "
          "ISO/IEC 17025 laboratory accreditation schedule (iso_17025_lab_accreditation_schedule.txt) are administrative "
          "and procurement records outside the survival identity and do not enter any component estimate."),
        p("<b>1.3 Instrument Unit Normalization.</b> Raw micrograph pore spans (apparent_diameter_px) in "
          "thin_section_microscopy_2026.csv shall be converted to microns (um) by multiplying by each objective's "
          "calibrated um_per_pixel factor in the microscope_objectives table of metrology_register.sqlite. Raw busbar "
          "controller readings (elapsed_reading) in busbar_rack_trip_log_2026.csv shall be placed on a common hour "
          "basis by dividing by unit_to_hours_divisor in rack_controllers of metrology_register.sqlite (1.0 for "
          "ABB-PLC-V2 logging hours; 60.0 for ABB-PLC-V3 logging minutes). All valid laboratory records are retained "
          "without outlier deletion or value imputation."),

        p("2. Component Reliability Definitions", "h1"),
        p("<b>2.1 Internal Pore Exceedance Share (p_pore,g).</b> For each candidate formulation g, p_pore,g is the "
          "fraction (decimal in [0, 1]) of true three-dimensional spherical internal pores in the sintered ceramic body "
          "whose true 3D diameter strictly exceeds 60.0 um. Petrographic inspection examines sparse, non-overlapping "
          "spherical internal voids in transmitted-light wafer thin sections whose prepared slab thickness is recorded "
          "in specimen_preparations of metrology_register.sqlite (35.0 um for all candidate materials; 15.0 um and "
          "60.0 um for Corundum-Ref-2025)."),
        p("<b>2.2 Individual Bushing Early-Life Failure Probability (p_early,g).</b> For each candidate formulation g, "
          "p_early,g is the probability (decimal in [0, 1]) that a single individual ceramic bushing fails at or before "
          "400.0 operating hours from commissioning. High-voltage endurance benches run identical parallel bushings "
          "continuously in steady-state operation (m = 4 per candidate rack; m = 2 and m = 6 for Corundum-Ref-2025, "
          "filed in test_bench_registry of metrology_register.sqlite), replacing each tripped bushing immediately upon "
          "failure while recording combined rack trip times on one shared, unlabelled event counter."),
        p("<b>2.3 Individual Severe Seam Micro-Delamination Intensity (nu_seam,g).</b> For each candidate formulation g, "
          "nu_seam,g is the expected number per metre of extruded sheath of individual micro-delaminations whose "
          "individual length strictly exceeds 45.0 mm. Continuous line-scan optics inspect 12,000.0 mm (12.0 m) "
          "extruded liner strips catalogued in seam_extrusion_strips_2026.csv and log start and end positions of "
          "contiguous detected dark bands in seam_optical_scans_2026.tsv. Individual micro-delaminations initiate at "
          "independent random positions along the seam; wherever two or more individual delaminations overlap along "
          "the strip, the optical scanner reports one merged contiguous dark zone. Corundum-Ref-2025 was scanned "
          "across both low-rate (REF_LOW_RATE_2025) and high-rate (REF_HIGH_RATE_2025) extrusion passes."),

        p("3. Series-System Survival Formula, Decision Rule, and Deliverables", "h1"),
        p("<b>3.1 Composite Series-System Survival Identity.</b> Each candidate formulation's composite 2027 "
          "type-qualification survival probability R_sys,g combines the three independent reliability factors "
          "multiplicatively across the standardized 0.095 m (95.0 mm) high-voltage termination collar: "
          "R_sys,g = (1 - p_pore,g) * (1 - p_early,g) * exp(-0.095 * nu_seam,g)."),
        KeepTogether([Spacer(1, 3), tbl, Spacer(1, 5)]),
        p("<b>3.2 Statutory Qualification Decision Rule.</b> Qualification is determined strictly on the unrounded "
          "composite survival score R_sys,g against the 0.700 (70.0%) floor: a formulation qualifies if and only if "
          "R_sys,g >= 0.700 and fails if R_sys,g < 0.700. Report the exact count of qualifying formulations and name "
          "which formulations qualify."),
        p("<b>3.3 Calibration Consistency Criterion.</b> Where rival estimation methods are considered for any "
          "component, prefer models whose recovered physical quantities remain consistent across the distinct "
          "operating configurations recorded for Corundum-Ref-2025 (15.0 um vs 60.0 um thin sections, 2-unit vs "
          "6-unit endurance banks alongside observed bench trip-count dispersion, and low-rate vs high-rate seam "
          "scan passes)."),
        p("<b>3.4 Required Submission Package.</b> Deliver (1) vasteras_2027_qualification_summary.csv carrying the "
          "five candidate formulations, component reliability figures, survival factors, composite survival R_sys,g, "
          "margin to 70.0%, and qualification status, and (2) vasteras_2027_reliability_audit.xlsx carrying the "
          "qualification scorecard and chart on the first worksheet, dedicated estimation tabs for pore, bushing, and "
          "seam reliability, the Corundum-Ref-2025 calibration checks, and archive reconciliation records."),
        Spacer(1, 4),
        p(f"Ratified for 2027 Type Qualification by {WD.PEOPLE['director']} and {WD.PEOPLE['qa_reviewer']}, Vasteras Keramik och Fiber AB.", "subtitle"),
    ]

    out_path = os.path.join(out_dir, WD.FILES["spec_pdf"])
    OPDF.build(
        out_path,
        story,
        title="Type-Qualification Standard VKF-TQ-2027",
        author=WD.PEOPLE["director"],
        subject="2027 High-Voltage Ceramic Insulator Type-Qualification Standard",
        footer="Vasteras Keramik och Fiber AB  |  VKF-TQ-2027",
        created=WD.SPEC_CREATED,
        modified=WD.SPEC_MODIFIED,
        producer="LibreOffice 25.8",
        header="VKF-TQ-2027  |  2027 Type-Qualification Standard",
        page_of=True,
    )
    return out_path


def write_circular_docx(out_dir):
    """Write materials_qualification_circular_dec2026.docx via python-docx + normalize_docx."""
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(22)
    sec.top_margin = sec.bottom_margin = Mm(20)
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)

    def add_p(text, bold=False, size=10.5, after=6, color=None):
        par = doc.add_paragraph()
        par.paragraph_format.space_after = Pt(after)
        r = par.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(size)
        r.font.bold = bold
        if color:
            r.font.color.rgb = RGBColor.from_string(color)
        return par

    add_p("VASTERAS KERAMIK OCH FIBER AB", bold=True, size=12.5, after=2, color="1B365D")
    add_p("MATERIALS QUALIFICATION LABORATORY CIRCULAR  |  REF: VKF-LAB-2026-12", bold=True, size=9.5, after=10, color="4A5A6A")
    add_p(f"From: {WD.PEOPLE['qa_reviewer']}, Quality Assurance Lead (Vasteras)", after=2)
    add_p(f"To: Materials Qualification Director ({WD.PEOPLE['director']}) and Laboratory Leads ({WD.PEOPLE['petrography']}, {WD.PEOPLE['endurance']}, {WD.PEOPLE['optical_seam']})", after=2)
    add_p("Date: 18 December 2026", after=2)
    add_p("Subject: 2026 Laboratory Archive Freeze, Instrumentation Cutovers, and Corundum-Ref-2025 Reference Campaigns", bold=True, after=10)

    add_p("1. Ratification of 2027 Qualification Parameters", bold=True, size=11, after=4, color="1B365D")
    add_p("On 15 December 2026 the type-review committee ratified the 2027 qualification thresholds and termination "
          "collar geometry recorded under status RATIFIED_2026-12-15 in qualification_spec_2027.json. The preliminary "
          "September working draft remains in the JSON file for internal change tracking only and is superseded for "
          "all 2027 qualification calls.")

    add_p("2. Microscope Objective Swaps and PLC Controller Migration", bold=True, size=11, after=4, color="1B365D")
    add_p("Two routine laboratory hardware updates took place across the 2025-2026 test campaign. In petrography, "
          f"{WD.PEOPLE['petrography']}'s team operated four calibrated Olympus and Zeiss optical objectives (10x and "
          "20x magnifications); the automated image analyzer logs pixel spans per detected pore, and each objective's "
          "verified micron-per-pixel scale factor is stored in microscope_objectives inside metrology_register.sqlite. "
          f"In the high-voltage endurance hall, {WD.PEOPLE['endurance']}'s group migrated half of the busbar test "
          "racks from legacy ABB-PLC-V2 loggers (elapsed time in hours) to ABB-PLC-V3 controllers (elapsed time in "
          "minutes); controller divisors and parallel bank counts are catalogued in rack_controllers and "
          "test_bench_registry of the same SQLite database.")

    add_p("3. Corundum-Ref-2025 Calibration Reference Campaigns", bold=True, size=11, after=4, color="1B365D")
    add_p("To support equipment verification across test setups without destructive 3D tomography or single-bushing "
          "isolation rigs, the central laboratory ran the archived reference ceramic Corundum-Ref-2025 under paired "
          "test configurations: thin sections ground to both 15.0 um and 60.0 um, endurance benches configured with "
          "2-unit and 6-unit parallel busbar banks, and optical sheath extrusion passes run at both low and high "
          "coating defect rates. Candidate 2027 wafers were sectioned at the standard 35.0 um thickness, tested on "
          "4-unit endurance banks, and scanned on 12.0 m extruded liner strips.")

    add_p("4. Archive Freeze and Administrative Attachments", bold=True, size=11, after=4, color="1B365D")
    add_p("All laboratory tables close on 2026-12-31. Production planning ("
          f"{WD.PEOPLE['planning']}) bundled the Nord Pool SE3 kiln electricity tariff workbook, raw oxide powder "
          "vendor purity records, and the SWEDAC ISO/IEC 17025 lab accreditation calendar into the year-end "
          "transfer folder for commercial and audit record-keeping; those three administrative files do not enter "
          "the VKF-TQ-2027 qualification survival score.")

    out_path = os.path.join(out_dir, WD.FILES["circular_docx"])
    doc.save(out_path)
    PP.normalize_docx(
        out_path,
        creator=WD.PEOPLE["qa_reviewer"],
        last_by=WD.PEOPLE["qa_reviewer"],
        created=WD.CIRCULAR_CREATED_UTC,
        modified=WD.CIRCULAR_MODIFIED_UTC,
        revision=2,
        total_time=29,
        seed="vkf-lab-2026-12-circular",
        title="Materials Qualification Laboratory Circular VKF-LAB-2026-12",
        company=WD.ORG,
    )
    return out_path
