#!/usr/bin/env python3
"""Generate governing PDF specification (via officepdf.py) and Flemish plant engineering circular DOCX
(via python-docx + postprocess.normalize_docx) for task6 (Architecture 18).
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
    """Write SP_Covenant_2027_Specification.pdf through officepdf.build (LibreOffice Writer export)."""
    st = _styles()
    p = lambda txt, key="body": Paragraph(txt, st[key])
    ch = lambda txt: Paragraph(txt, st["cell_h"])
    cc = lambda txt: Paragraph(txt, st["cell"])

    story = [
        p("SCHELDE PROCESINSTALLATIES NV  |  TECHNICAL COVENANT SPECIFICATION SP-COV-2027", "kicker"),
        p("2027 Quarterly Severe-Breach Covenant Exposure Specification", "title"),
        p(f"Issued: 14 December 2026  |  Effective: 1 January 2027  |  Owner: {WD.PEOPLE['director']} (Process Reliability, Antwerp)", "subtitle"),

        p("1. Scope, Archive Freeze, and Data Conformance", "h1"),
        p("<b>1.1 Covered Installed Base.</b> This specification governs the 2027 quarterly severe-breach exposure "
          "covenant covering all 2,500 active high-pressure thermal-process skids operated by Schelde Procesinstallaties NV "
          "across Antwerp, Ghent, Leuven, and Mechelen, Belgium. Exposure is assessed separately for each of the four "
          "2027 operating quarters (2027-Q1, 2027-Q2, 2027-Q3, and 2027-Q4) against the contractual standby-cover ceiling."),
        p("<b>1.2 Archive Close and Excluded Commercial Records.</b> All engineering archives close at 2026-12-31. "
          "Supplier alloy chemical certificates, statutory technician pressure-vessel licensing registers, and Antwerp "
          "port wholesale cryogenic nitrogen tariff bulletins are administrative records outside the covenant exposure "
          "identity and do not enter any component forecast."),
        p("<b>1.3 Telemetry Basis and Outage Scope.</b> Field inline sensor exports and active thermal outlet telemetry "
          "follow the hardware calibration and logger conversion rules logged in the sensor firmware table of "
          "metrology_and_skid_register.sqlite. Inline eddy-current indices recorded under firmware FW-3.2 from "
          "2026-07-01 onward are stored in tenth-unit resolution (ten times the bench MPa-equivalent index) and are "
          "placed on the common bench scale before evaluation; legacy GEN-1 thermal logger exports carry a +273.15 "
          "base offset in active_delta_t_raw that is removed to express net Kelvin rise. Covenant thermal exposure "
          "applies to active production operating hours only; scheduled maintenance-outage records where "
          "active_load_mw is blank or zero are outside the active operating population. Valid operating observations "
          "are retained without imputation or outlier trimming."),

        p("2. Quarterly Risk-Driver Definitions", "h1"),
        p("<b>2.1 Core-Embrittlement Vulnerability Share (p_vuln,q).</b> For each 2027 quarterly metallurgical campaign, "
          "p_vuln,q is the population share (0 to 100%, entering Section 3.1 as a decimal proportion in [0, 1]) of "
          "installed skids in that campaign whose true core embrittlement stress strictly exceeds 68.0 MPa. "
          "Destructive tensile embrittlement tests in certification_bench come from multi-lot qualification testing "
          "spanning the full metallurgical envelope across 2024 to 2026, paired with dual inline non-destructive probe "
          "readings and pipe wall thickness. Pre-campaign inline probe inspections in field_inline_sensor_inspections_2026.csv "
          "record the same dual non-destructive sensor indices and wall thickness for each 2027 quarterly alloy campaign."),
        p("<b>2.2 Steady-State Unplanned Seal-Failure Rate (lambda_q).</b> For each 2027 quarter, lambda_q is the "
          "active-skid-average steady-state annualized unplanned mechanical seal-failure rate (unplanned failures per "
          "skid-year) across all 2,500 active skids when each skid operates under that quarter's ratified preventive "
          "seal-replacement interval T_PM,q (in operating days, published in covenant_2027_schedule.json). Under cyclic "
          "preventive replacement at interval T_PM,q, an individual skid's seal is replaced either upon unplanned failure "
          "before T_PM,q days or preventively upon reaching T_PM,q days, resetting the seal's running age to zero; "
          "each skid's steady-state annualized unplanned failure rate is its long-run expected unplanned failures per "
          "365 operating days under that cyclic policy, averaged equally across the 2,500 active skids. Historical "
          "lifecycle records in seal_replacement_lifecycle_2022_2026.csv span 2022-01-01 through 2026-12-31 under "
          "run-to-failure operation, right-censored at archive close for seals still in service."),
        p("<b>2.3 Active Incremental Thermal-Surge Share (p_surge,q).</b> For each 2027 quarter, p_surge,q is the "
          "population share (0 to 100%, entering Section 3.1 as a decimal proportion in [0, 1]) of active operating "
          "hours in that quarter's seasonal cooling-water window during which the net incremental process thermal rise "
          "above concurrent ambient circulation drift strictly exceeds 27.0 K. During active production runs "
          "(active_thermal_telemetry_2023_2026.csv), the outlet thermistor measures total thermal rise equal to the "
          "sum of the active process thermal increment and the concurrent ambient circulation drift; during zero-load "
          "idle circulation checks (ambient_circulation_baseline_2023_2026.tsv), the same thermal loop records ambient "
          "circulation drift alone across the same seasonal cooling-water intake temperatures."),

        p("3. Annualized Severe-Breach Exposure Formula and Covenant Rule", "h1"),
        p("<b>3.1 Multiplicative Exposure Identity.</b> Each severe containment shutdown carries a contractual "
          "remediation and lost-throughput penalty of EUR 112,000 (EUR 0.112 million). Across the 2,500 active skids "
          "(portfolio scale EUR 280.0 million), projected annualized severe-breach exposure in quarter q is defined as:"),
        p("<b>E_q = 280.0 x lambda_q(T_PM,q) x p_vuln,q x p_surge,q  (EUR millions annualized)</b>"),
        p("Covenant compliance is tested quarter by quarter on unrounded E_q against the EUR 2.40 million annualized "
          "ceiling. Any quarter with unrounded E_q >= 2.40 EUR million breaches the covenant ceiling and requires "
          "external standby cover; any quarter with unrounded E_q < 2.40 EUR million remains compliant. The primary "
          "determination identifies the first 2027 quarter crossing EUR 2.40 million and the full set of quarters "
          "requiring external standby cover."),

        KeepTogether([
            p("Summary of Contractual Covenant Parameters (SP-COV-2027)", "h1"),
            Table(
                [
                    [ch("Parameter"), ch("Contractual Value / Scope"), ch("Authoritative Source")],
                    [cc("Covered installed base (N)"), cc("2,500 active skids (4 Belgian sites)"), cc("skid_register (SQLite)")],
                    [cc("Severe containment shutdown cost"), cc("EUR 112,000 per event (EUR 280.0M scale)"), cc("SP-COV-2027 Section 3.1")],
                    [cc("Annualized covenant ceiling"), cc("EUR 2.40 million (unrounded E_q >= 2.40)"), cc("SP-COV-2027 Section 3.1")],
                    [cc("Core embrittlement limit"), cc("Strictly greater than 68.0 MPa"), cc("SP-COV-2027 Section 2.1")],
                    [cc("Preventive seal intervals (T_PM,q)"), cc("Quarterly ratified days (Q1-Q4 2027)"), cc("covenant_2027_schedule.json")],
                    [cc("Incremental thermal-surge limit"), cc("Strictly greater than 27.0 K above ambient"), cc("SP-COV-2027 Section 2.3")],
                    [cc("Archive close date"), cc("2026-12-31"), cc("SP-COV-2027 Section 1.2")],
                ],
                colWidths=[150, 195, 145],
            ),
        ]),

        p("<b>3.2 Empirical Consistency Criterion.</b> Where multiple statistical specifications can be formulated "
          "for an unobserved campaign, seal-lifecycle, or thermal-surge quantity, the adopted specification is one "
          "consistent with the observable archive records, including joint dual-sensor field distributions, "
          "repeat-replacement duration behavior across individual skids, and active-versus-idle thermal distribution "
          "shapes."),

        p("4. Required Filing Deliverables", "h1"),
        p("<b>4.1 Cover-Scheduling JSON (schelde_2027_covenant_forecast.json).</b> Carries the primary 2027 covenant "
          "recommendation, first breaching quarter, list of quarters requiring external standby cover, each quarter's "
          "projected annualized exposure and three underlying risk drivers, sensitivity ranges, and diagnostic checks."),
        p("<b>4.2 Supporting Distribution Workbook (schelde_2027_distribution_workbook.xlsx).</b> Carries an "
          "executive covenant summary on the first worksheet, a live formula-linked quarterly forecast schedule, "
          "dedicated estimation tabs for each of the three risk drivers, empirical diagnostic checks, archive "
          "reconciliation totals, and a visual comparison of projected quarterly exposures against the EUR 2.40 million "
          "ceiling."),
        Spacer(1, 4),
        p(f"Approved for 2027 Covenant Cycle by {WD.PEOPLE['director']} and {WD.PEOPLE['controller']}, Schelde Procesinstallaties NV, Antwerp.", "subtitle"),
    ]

    out_path = os.path.join(out_dir, WD.FILES["spec_pdf"])
    OPDF.build(
        out_path,
        story,
        title="Technical Covenant Specification SP-COV-2027",
        author=WD.PEOPLE["director"],
        subject="2027 Quarterly Severe-Breach Covenant Exposure Specification",
        footer="Schelde Procesinstallaties NV  |  SP-COV-2027",
        created=WD.SPEC_CREATED,
        modified=WD.SPEC_MODIFIED,
        producer="LibreOffice 25.8",
        header="SP-COV-2027  |  2027 Covenant Exposure Specification",
        page_of=True,
    )
    return out_path


def write_circular_docx(out_dir):
    """Write engineering_operations_circular_dec2026.docx via python-docx + normalize_docx."""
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

    add_p("SCHELDE PROCESINSTALLATIES NV", bold=True, size=12.5, after=2, color="1B365D")
    add_p("INTERNAL ENGINEERING OPERATIONS CIRCULAR  |  REF: SP-OPS-2026-12", bold=True, size=9.5, after=10, color="4A5A6A")
    add_p(f"From: {WD.PEOPLE['controller']}, Chief Operations Controller (Antwerp)", after=2)
    add_p(f"To: Reliability Analytics, Site Engineering Leads ({WD.PEOPLE['metrology']}, {WD.PEOPLE['seals']}, {WD.PEOPLE['thermal']})", after=2)
    add_p("Date: 17 December 2026", after=2)
    add_p("Subject: 2026 Archive Closeout, Instrumentation Cutovers, and 2027 Standby-Cover Schedule", bold=True, after=10)

    add_p("1. Ratification of 2027 Preventive Replacement Schedule", bold=True, size=11, after=4, color="1B365D")
    add_p("Following the December turnaround review across Antwerp, Ghent, Leuven, and Mechelen, operations "
          "management ratified the 2027 quarterly preventive seal-replacement intervals in covenant_2027_schedule.json. "
          "Turnaround staging tightens preventive replacement progressively from winter through autumn as maintenance "
          "crews rotate between sites, while quarterly metallurgical alloy campaigns step through four distinct vessel "
          "supply batches.")

    add_p("2. Instrumentation Firmware and Logger History", bold=True, size=11, after=4, color="1B365D")
    add_p("Site instrumentation engineers completed two routine hardware-firmware transitions during the archive "
          "period. First, inline non-destructive inspection probes deployed across all four Belgian sites upgraded to "
          "firmware FW-3.2 on 1 July 2026; the updated firmware increased digital reporting resolution by a factor "
          "of ten on the eddy-current channel while leaving ultrasonic attenuation output unchanged. Second, older "
          "GEN-1 outlet thermal loggers retired in spring 2024 wrote absolute Kelvin-shifted values into the raw "
          "outlet field, whereas GEN-2 and GEN-3 loggers write direct Kelvin rise. Exact effective dates and scaling "
          "factors are catalogued in the firmware revision table of the metrology SQLite database.")

    add_p("3. Scheduled Maintenance Outages and Archive Freeze", bold=True, size=11, after=4, color="1B365D")
    add_p("Continuous thermal historians continue polling during planned turnaround windows when skid process load "
          "drops to zero or reads blank. Those scheduled-outage records remain in the raw export for plant availability "
          "auditing and are outside active production exposure. All operational tables freeze at 2026-12-31 for the "
          "January 2027 standby-cover filing.")

    add_p("4. Turnaround Coordination Across Flemish Sites", bold=True, size=11, after=4, color="1B365D")
    add_p("Rotating-equipment crews in Antwerp, Ghent, Leuven, and Mechelen share centralized spare-seal staging "
          "warehouses along the Scheldt corridor. Engineering leads confirmed that 2027 alloy campaign transitions "
          "and quarterly turnaround windows will execute on the ratified calendar published in mid-December without "
          "altering total installed skid capacity.")

    out_path = os.path.join(out_dir, WD.FILES["circular_docx"])
    doc.save(out_path)
    PP.normalize_docx(
        out_path,
        creator=WD.PEOPLE["controller"],
        last_by=WD.PEOPLE["controller"],
        created=WD.CIRCULAR_CREATED_UTC,
        modified=WD.CIRCULAR_MODIFIED_UTC,
        revision=2,
        total_time=34,
        seed="sp-ops-2026-12-circular",
        title="Engineering Operations Circular SP-OPS-2026-12",
        company=WD.ORG,
    )
    return out_path
