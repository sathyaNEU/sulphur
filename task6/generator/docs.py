#!/usr/bin/env python3
"""task6/generator/docs.py -- Architecture 21 governing standard PDF (MRGC-2027) and
engineering close-out memo DOCX for Rijnveld Datatechniek B.V.

Pure WHAT specifications: pins module scope, archive conventions, physical actuator/facility
architecture, target 2027 estimands, multiplicative risk formula, EUR 4.50M ceiling, and
deliverables without naming or hinting at any statistical/causal estimation method or
quoting verbatim CSV column names.
"""
import os
import sys

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table, TableStyle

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


def write_spec_pdf(out_dir):
    """Write MRGC_2027_Release_Governance_Standard.pdf (exact 2 pages) via officepdf.build."""
    path = os.path.join(out_dir, WD.FILES["spec_pdf"])
    base = getSampleStyleSheet()
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#334155")
    muted = colors.HexColor("#526071")

    st_tag = ParagraphStyle("tag", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=7.8,
                            textColor=navy, spaceBefore=0, spaceAfter=2)
    st_title = ParagraphStyle("title", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=13.5,
                              textColor=navy, spaceBefore=0, spaceAfter=3)
    st_sub = ParagraphStyle("sub", parent=base["Normal"], fontName="Helvetica", fontSize=8.2,
                            textColor=muted, spaceBefore=0, spaceAfter=6)
    st_h2 = ParagraphStyle("h2", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=9.8,
                           textColor=navy, spaceBefore=6, spaceAfter=2.5)
    st_body = ParagraphStyle("body", parent=base["Normal"], fontName="Helvetica", fontSize=8.5,
                             leading=11.1, textColor=colors.HexColor("#1E293B"), spaceBefore=0, spaceAfter=3.8)
    st_note = ParagraphStyle("note", parent=base["Normal"], fontName="Helvetica-Oblique", fontSize=8.0,
                             leading=10.4, textColor=slate, spaceBefore=2, spaceAfter=3)

    t_style = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF5")),
        ("TEXTCOLOR", (0, 0), (-1, 0), navy),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.1),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
    ])

    story = [
        Paragraph(f"RIJNVELD DATATECHNIEK B.V.   |   GOVERNANCE STANDARD {WD.STANDARD_CODE}", st_tag),
        Paragraph("Vortex-ML v4.0 Production Release Certification Standard (Hub-Maasvlakte 2027)", st_title),
        Paragraph(
            f"Document ref: {WD.STANDARD_CODE} (Rev. 2.0)   |   Ratified: 14 December 2026   |   "
            f"Issuing Officer: {WD.PEOPLE['release_director']}, Eindhoven",
            st_sub,
        ),
        Paragraph("1. Scope, Archive Freeze, and Governing Parameters", st_h2),
        Paragraph(
            "<b>1.1 Certification Scope.</b> This standard governs the 2027 production release decision for "
            "the three Vortex-ML v4.0 autonomous operations modules scheduled for deployment at "
            "Hub-Maasvlakte (Rotterdam): <b>Core-Sorting</b>, <b>Cold-Chain</b>, and <b>Peak-Automated</b>. "
            "Each module is certified independently against the annual SLA risk ceiling in Section 3. "
            "Modules clearing the ceiling enter live 2027 production; modules at or above the ceiling remain "
            "in shadow mode for re-engineering.",
            st_body,
        ),
        Paragraph(
            "<b>1.2 Archive Freeze and Parameter Precedence.</b> Historical operating archives span "
            "1 January 2024 through 31 December 2026 across Rijnveld's five active regional hubs "
            "(Hub-Alkmaar, Hub-Breda, Hub-Zwolle, Hub-Venlo, and Hub-Arnhem). All contractual parameters, "
            "annualized block volumes, risk thresholds, and the risk ceiling shall be taken exclusively from "
            "the <b>RATIFIED_2027</b> worksheet of <b>MRGC_2027_Parameters.xlsx</b> (ratified 14 December "
            "2026). The superseded <b>PROVISIONAL_OCT2026</b> draft worksheet shall not be used for release "
            "gating.",
            st_body,
        ),
        Paragraph(
            "<b>1.3 Scope Exclusions.</b> Commercial energy-clearing records "
            "(nl_grid_wholesale_clearing_2024_2026.xlsx) and port container throughput reports "
            "(rotterdam_berth_throughput_2026.json) are included in the release repository for facility "
            "budgeting context only. Neither file defines a term in Section 3 and neither shall enter the "
            "composite SLA risk calculation.",
            st_body,
        ),
        Paragraph("2. Target 2027 Module Risk Quantities", st_h2),
        Paragraph(
            "<b>2.1 Shift-Interval Overload Surge Risk (p_surge,m).</b> For each release module m, "
            "p_surge,m is defined as the expected fraction of realized 2027 Hub-Maasvlakte shift intervals "
            "whose realized shift overload score strictly exceeds <b>38.0 points</b>, evaluated across "
            "the 3,000 planned 2027 shift intervals per module in "
            "<b>maasvlakte_shift_features_2027.csv</b> using historical shift observations in "
            "<b>hub_environment_training_2024_2026.csv</b>. Before modeling, all historical sensor channels "
            "shall be expressed on the uniform firmware v2 engineering scale by dividing recorded readings "
            "by the applicable calibration ratio in <b>sensor_firmware_calibration_2024_2026.sqlite</b>. "
            "The certification package shall report p_surge,m and expected shift overload score for each "
            "module.",
            st_body,
        ),
        Paragraph(
            "<b>2.2 Fixed-Schedule Throttle Disruption Unit Cost (C_ctrl,m).</b> For each release module m, "
            "C_ctrl,m is defined as the expected 2027 disruption unit cost in EUR per surge event-block "
            "realized when Hub-Maasvlakte executes the pre-committed fixed throttle dial settings across "
            "the 1,500 planned 2027 dispatch slots per module in <b>maasvlakte_throttle_schedule_2027.csv</b> "
            "(ten standardized shift features and fixed continuous dial setting, without manual floor "
            "override), estimated from the 2024 to 2026 dispatch archive in "
            "<b>throttle_dispatch_history_2024_2026.csv</b>. During 2024 to 2026, regional shift "
            "supervisors adjusted the throttle dial during live shifts in response to unlogged dock-floor "
            "conditions. On Rijnveld sorting hardware, the PLC throttle dial acts strictly as a closed-loop "
            "speed reference to the variable-frequency belt drive (logged as belt speed in the historical "
            "archive); the dial has no physical pathway to parcel disruption cost other than through the "
            "resulting belt speed, and the motor drive controller takes no input from floor supervisor "
            "observations.",
            st_body,
        ),
        Paragraph(
            "<b>2.3 Peak Escalation Risk Under Pre-Scheduled Priority Bypass (q_esc,m).</b> For each "
            "release module m, q_esc,m is defined as the expected fraction of realized 2027 Hub-Maasvlakte "
            "peak operating windows whose realized peak escalation severity strictly exceeds <b>40.0 points</b> "
            "when Hub-Maasvlakte executes the fixed pre-scheduled priority bypass settings across the 1,500 "
            "planned 2027 peak windows per module in <b>maasvlakte_peak_dispatch_2027.json</b> (six "
            "standardized shift features and fixed bypass ratio, without manual coordinator override), "
            "estimated from the 2024 to 2026 peak archive in <b>peak_escalation_archive_2024_2026.tsv</b>. "
            "During 2024 to 2026, regional coordinators adjusted the priority bypass ratio during live peak "
            "windows in response to unlogged regional parcel waves. Alongside the historical windows, the "
            "archive logs two auxiliary site meters: an inbound highway feeder queue reading recorded 30 "
            "minutes prior to dispatch (reflecting incoming regional waves and visible to coordinators "
            "before setting the bypass ratio, with no direct physical effect on automated sorter escalation "
            "once the live regional wave and bypass ratio are realized) and a manual annex bay load reading "
            "recorded in the physically isolated oversize manual-handling hall (sharing the same regional "
            "parcel waves, with zero mechanical or control linkage to the automated sorter bypass ratio or "
            "automated feeder gate). Report q_esc,m and expected peak escalation severity E[Y] per module.",
            st_body,
        ),
        PageBreak(),
        Paragraph("3. Composite Annual SLA Risk Equation and Release Gate", st_h2),
        Paragraph(
            "<b>3.1 Multiplicative Annual Risk Index.</b> For each module m in {Core-Sorting, Cold-Chain, "
            "Peak-Automated}, projected annualized Composite SLA Risk R_m (in EUR millions per year) "
            "combines the three independent 2027 module risk estimates from Section 2 as:",
            st_body,
        ),
        Paragraph(
            "<b>R_m  =  (V_m / 1,000,000)  *  p_surge,m  *  C_ctrl,m  *  (1  +  alpha_casc * q_esc,m)</b>",
            ParagraphStyle("eq", parent=st_body, fontName="Helvetica-Bold", fontSize=9.4,
                           alignment=1, spaceBefore=3, spaceAfter=6, textColor=navy),
        ),
        Paragraph(
            "<b>3.2 Unrounded Release Gating Rule.</b> Comparison against the annual risk ceiling of "
            "<b>EUR 4.50 million/yr</b> shall be performed on unrounded R_m: a module with "
            "<b>R_m &lt; 4.50</b> receives status <b>Deploy</b> (approved for 2027 Hub-Maasvlakte "
            "production); a module with <b>R_m &gt;= 4.50</b> receives status <b>Hold</b> (retained in "
            "shadow mode pending model and control re-engineering).",
            st_body,
        ),
        KeepTogether([
            Paragraph("<b>Table 1. Ratified MRGC-2027 Governance Parameters (RATIFIED_2027)</b>", st_body),
            Table(
                [
                    ["Release Module", "Module Code", "Site Zone", "Annual Block Volume V_m", "Release Ceiling"],
                    ["Core-Sorting", "VTX-CS-40", "Maasvlakte Hall A", f"{WD.VOLUMES['Core-Sorting']:,}", "EUR 4.50M / yr"],
                    ["Cold-Chain", "VTX-CC-40", "Maasvlakte Cold Annex B", f"{WD.VOLUMES['Cold-Chain']:,}", "EUR 4.50M / yr"],
                    ["Peak-Automated", "VTX-PA-40", "Maasvlakte Cross-Dock C", f"{WD.VOLUMES['Peak-Automated']:,}", "EUR 4.50M / yr"],
                ],
                colWidths=[92, 68, 126, 110, 90],
                style=t_style,
            ),
            Spacer(1, 5),
            Table(
                [
                    ["Governance Constant", "Symbol", "Ratified Value", "Definition"],
                    ["Overload Surge Threshold", "tau_surge", "> 38.0 pts", "Strict shift-interval overload exceedance"],
                    ["Peak Escalation Threshold", "tau_esc", "> 40.0 pts", "Strict peak-window severity exceedance"],
                    ["Cascading Recovery Multiplier", "alpha_casc", "1.80", "Additional disruption burden on peak escalation"],
                    ["Annual SLA Risk Ceiling", "R_max", "EUR 4.50M / yr", "Deploy strictly below; Hold at or above"],
                ],
                colWidths=[125, 62, 85, 214],
                style=t_style,
            ),
        ]),
        Spacer(1, 6),
        Paragraph("4. Archive Inventory and Certification Deliverables", st_h2),
        KeepTogether([
            Table(
                [
                    ["Archive File", "Role in MRGC-2027 Certification"],
                    [WD.FILES["params_xlsx"], "Ratified 2027 volumes, thresholds, and ceiling (RATIFIED_2027 tab)"],
                    [WD.FILES["cal_sqlite"], "Sensor firmware v1-to-v2 engineering gain calibration register"],
                    [WD.FILES["s1_train_csv"], "2024-2026 five-hub shift telemetry and realized overload scores"],
                    [WD.FILES["s1_target_csv"], "2027 Hub-Maasvlakte planned shift telemetry (3,000 rows/module)"],
                    [WD.FILES["s2_train_csv"], "2024-2026 dispatch telemetry, throttle dial, belt speed, and unit cost"],
                    [WD.FILES["s2_target_csv"], "2027 Hub-Maasvlakte planned dispatch slots and fixed throttle schedule"],
                    [WD.FILES["s3_train_tsv"], "2024-2026 regional peak windows, auxiliary meters, bypass ratio, severity"],
                    [WD.FILES["s3_target_json"], "2027 Hub-Maasvlakte planned peak windows and fixed bypass schedule"],
                ],
                colWidths=[206, 280],
                style=t_style,
            ),
        ]),
        Spacer(1, 6),
        Paragraph(
            "<b>4.1 Required Deliverables.</b> Every release certification submission shall deliver three "
            "internally consistent artifacts: (1) a self-contained, reproducible Python script trained on "
            "the 2024 to 2026 archives that executes without manual edits and outputs the 2027 "
            "Hub-Maasvlakte predictions CSV; (2) the structured predictions CSV containing each module's "
            "expected overload score, p_surge,m, C_ctrl,m, q_esc,m, expected peak severity E[Y], composite "
            "annual risk R_m, and Deploy/Hold release verdict; and (3) an Excel workbook opening on the "
            "release decision and each module's 2027 risk components, backed by model summaries and "
            "diagnostic checks on the historical archives.",
            st_body,
        ),
        Paragraph(
            f"Approved for release certification circulation on 14 December 2026. "
            f"Prepared by {WD.PEOPLE['release_director']}; reviewed by {WD.PEOPLE['qa_reviewer']}.",
            st_note,
        ),
    ]

    OPDF.build(
        path=path,
        story=story,
        title=f"{WD.STANDARD_CODE} Vortex-ML v4.0 Production Release Certification Standard",
        author=WD.PEOPLE["release_director"],
        subject="Vortex-ML v4.0 Hub-Maasvlakte 2027 Release Governance",
        footer=f"{WD.ORG}  |  {WD.STANDARD_CODE} (Rev. 2.0)",
        created=WD.SPEC_CREATED,
        modified=WD.SPEC_MODIFIED,
        margin_mm=15,
        top_mm=14,
        bottom_mm=14,
        producer="LibreOffice 25.8",
        header=f"{WD.STANDARD_CODE}  |  Vortex-ML v4.0 Release Certification",
        page_of=True,
        body_pt=8.8,
    )
    return path


def write_memo_docx(out_dir):
    """Write vortex_engineering_closeout_memo_dec2026.docx via python-docx + normalize_docx."""
    path = os.path.join(out_dir, WD.FILES["memo_docx"])
    doc = Document()

    for sec in doc.sections:
        sec.top_margin = Inches(0.8)
        sec.bottom_margin = Inches(0.8)
        sec.left_margin = Inches(0.85)
        sec.right_margin = Inches(0.85)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.0)
    normal.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    h = doc.add_paragraph()
    r = h.add_run("RIJNVELD DATATECHNIEK B.V.  |  ENGINEERING CLOSE-OUT MEMORANDUM")
    r.bold = True
    r.font.size = Pt(12.0)
    r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
    h.paragraph_format.space_after = Pt(5)

    meta_lines = [
        ("To:", f"{WD.PEOPLE['release_director']} (Release Governance), {WD.PEOPLE['site_manager']} (Hub-Maasvlakte Operations)"),
        ("From:", f"{WD.PEOPLE['lead_engineer']} (Telemetry & Systems Engineering, Eindhoven)"),
        ("Date:", "18 December 2026"),
        ("Subject:", "Vortex-ML v4.0 Hub-Maasvlakte Archive Handoff and Hardware Notes (MRGC-2027)"),
    ]
    for k, v in meta_lines:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        rk = p.add_run(f"{k} ")
        rk.bold = True
        rk.font.size = Pt(9.8)
        rv = p.add_run(v)
        rv.font.size = Pt(9.8)

    def add_section(heading, body):
        ph = doc.add_paragraph()
        ph.paragraph_format.space_before = Pt(8)
        ph.paragraph_format.space_after = Pt(2.5)
        rh = ph.add_run(heading)
        rh.bold = True
        rh.font.size = Pt(10.5)
        rh.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        pb = doc.add_paragraph(body)
        pb.paragraph_format.space_after = Pt(3.5)

    add_section(
        "1. Ratification of 2027 Release Governance Parameters",
        f"Following final throughput confirmation with {WD.PEOPLE['site_manager']} on 14 December 2026, "
        f"{WD.PEOPLE['governance_analyst']} locked the RATIFIED_2027 worksheet in "
        f"{WD.FILES['params_xlsx']}. The earlier PROVISIONAL_OCT2026 worksheet remains inside the "
        "workbook strictly for change-control traceability and is superseded by RATIFIED_2027 for "
        "all 2027 Hub-Maasvlakte release-gating calculations.",
    )

    add_section(
        "2. Historical Sensor Firmware v1-to-v2 Retrofit and Belt Drive Architecture",
        "During Q2 2025, systems engineering completed the transducer firmware standardization program "
        "across Rijnveld's Dutch sorting network. Prior to 1 July 2025, Hub-Alkmaar and Hub-Venlo "
        "logged raw intake density and conveyor load signals under legacy firmware v1, whereas "
        "Hub-Breda, Hub-Zwolle, Hub-Arnhem, all post-retrofit records from 1 July 2025 onward, and "
        "the newly commissioned Hub-Maasvlakte hardware log directly on firmware v2. Exact per-hub "
        f"calibration ratios are stored in {WD.FILES['cal_sqlite']}; dividing legacy v1 readings by "
        "each hub's calibration ratio places all historical shift records on the firmware v2 scale. "
        "Separately, during 2024 to 2026 dispatch operations, shift supervisors manually varied the "
        "PLC throttle dial in response to live dock-floor conditions not captured in the daily archive; "
        "the PLC dial regulates only the variable-frequency drive belt speed in closed loop with zero "
        "supervisor floor input into the motor servo and no direct physical effect on disruption cost "
        "apart from belt speed. At Hub-Maasvlakte in 2027, each slot executes the fixed planned dial "
        "setting without live manual override.",
    )

    add_section(
        "3. Regional Peak Operations, Auxiliary Meters, and Archive Cutoff",
        "Historical archives freeze at 23:59 CET on 31 December 2026 across all five regional Dutch "
        "hubs; no live 2027 Hub-Maasvlakte outcomes exist as of freeze. During historical peak windows, "
        "regional coordinators adjusted the automated sorter priority bypass ratio in response to "
        "unlogged regional parcel waves. Two auxiliary site meters recorded alongside each peak window "
        "reflect those same regional parcel waves: an inbound highway feeder gate queue index logged "
        "30 minutes before dispatch (viewed by coordinators before setting bypass, with no direct "
        "downstream effect once the live wave and bypass setting occur) and an oversize manual-handling "
        "annex bay load index logged in an electrically and mechanically isolated building unconnected "
        "to the automated sorter bypass control or automated feeder gate. Hub-Maasvlakte 2027 peak "
        "windows run on the pre-scheduled fixed bypass ratios in the ratified JSON plan.",
    )

    add_section(
        "4. Commercial Liaison Enclosures Outside MRGC-2027",
        f"At the request of Rotterdam facility planning, {WD.PEOPLE['commercial_ops']} attached "
        f"{WD.FILES['grid_xlsx']} (Dutch wholesale power clearing summary, 2024 to 2026) and "
        f"{WD.FILES['berth_json']} (Port of Rotterdam 2026 quarterly container berth throughput) "
        "to the year-end handoff folder. These files support 2027 utility and drayage budgeting "
        "only and do not enter any MRGC-2027 risk component or gating threshold.",
    )

    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.space_before = Pt(8)
    rs = p_sig.add_run(f"Issued: 18 December 2026  |  {WD.PEOPLE['lead_engineer']}  |  QA check: {WD.PEOPLE['qa_reviewer']}")
    rs.italic = True
    rs.font.size = Pt(9.0)
    rs.font.color.rgb = RGBColor(0x52, 0x60, 0x71)

    doc.save(path)
    PP.normalize_docx(
        path=path,
        creator=WD.PEOPLE["lead_engineer"],
        last_by=WD.PEOPLE["qa_reviewer"],
        created=WD.MEMO_CREATED_UTC,
        modified=WD.MEMO_MODIFIED_UTC,
        revision=2,
        total_time=46,
        seed=WD.SEED,
        title="Vortex-ML v4.0 Hub-Maasvlakte Archive Handoff and Hardware Notes",
        company=WD.ORG,
    )
    return path


if __name__ == "__main__":
    out = os.path.join(TASK_DIR, "target")
    os.makedirs(out, exist_ok=True)
    print("Wrote:", write_spec_pdf(out))
    print("Wrote:", write_memo_docx(out))
