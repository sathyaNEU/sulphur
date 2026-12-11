#!/usr/bin/env python3
"""task33/generator/docs.py: Generate the two governing / institutional documents under task33/target/:
  1. AHMI-WQM-2027_Statutory_Compliance_Standard.pdf  (built strictly via officepdf.build)
  2. AHMI_Cantonal_Filing_Notice_2026Q4.docx          (built via python-docx + postprocess.normalize_docx)

Zero CSV column listings (clean against leak.py Sweep 12), zero methodology hints, zero em/en dashes,
and distinct vetted Swiss personas and issue dates.
"""
import os
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor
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
import postprocess  # noqa: E402


def _pdf_styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#475569")
    return {
        "title": ParagraphStyle("T", fontName="Helvetica-Bold", fontSize=14, textColor=navy, spaceBefore=0, spaceAfter=4),
        "sub": ParagraphStyle("S", fontName="Helvetica-Oblique", fontSize=9.2, textColor=slate, spaceBefore=0, spaceAfter=8),
        "h1": ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.8, textColor=navy, spaceBefore=10, spaceAfter=4),
        "body": ParagraphStyle("B", fontName="Helvetica", fontSize=9.3, textColor=colors.black, spaceBefore=0, spaceAfter=5),
        "small": ParagraphStyle("SM", fontName="Helvetica", fontSize=8.2, textColor=slate, spaceBefore=4, spaceAfter=3),
    }


def write_standard_pdf(out_dir=WD.TARGET_DIR):
    st = _pdf_styles()
    story = [
        Paragraph("ALPINE HYDRO-CHEMICAL MONITORING INSTITUTE (AHMI)", st["sub"]),
        Paragraph("AHMI-WQM-2027: Statutory Water-Quality Exceedance Filing Standard", st["title"]),
        Paragraph(
            "Document Ref: AHMI-STD-2027-01 | Issued: 19 December 2026 | Effective: Calendar 2027 Filing Cycle | "
            f"Issued by: {WD.PERSONAS['director'][0]} ({WD.PERSONAS['director'][1]}) | "
            f"Co-signed: {WD.PERSONAS['stats_head'][0]} ({WD.PERSONAS['stats_head'][1]})",
            st["small"],
        ),
        Spacer(1, 4),
        Paragraph("1. Scope, Compliance Perimeter, and Archive Conformance", st["h1"]),
        Paragraph(
            "1.1 Purpose. This standard establishes the statutory compliance definitions, reference calendar rules, "
            "and reporting deliverables for calendar-2027 water-quality exceedance filings submitted by the Alpine "
            "Hydro-Chemical Monitoring Institute (AHMI) to the Cantonal Water Inspectorate.",
            st["body"],
        ),
        Paragraph(
            "1.2 Catchment Perimeter and Scope Exclusions. Annual compliance reporting covers strictly AHMI's seven "
            "monitored Swiss alpine river catchment stations: Albula Gorge (ALP-ALB, Graubunden), Binnatal Headwater "
            "(ALP-BIN, Valais), Engelberg Aa (ALP-ENG, Obwalden), Klontal Outlet (ALP-KLO, Glarus), Maggia Upper "
            "(ALP-MAG, Ticino), Reuss Goschenen (ALP-REU, Uri), and Simme Lenk (ALP-SIM, Bern). Three disjoint "
            "surface-water compliance streams are assessed: glacial-silt turbidity, dissolved nitrate, and winter "
            "road-salt specific conductance. Non-river environmental monitoring archives held in the cantonal "
            "repository, including alpine groundwater borehole temperature records and cantonal lake bathymetry "
            "depth surveys, lie outside the river compliance perimeter and do not enter station totals.",
            st["body"],
        ),
        Paragraph(
            "1.3 Permit Schedule Supersession. Calendar-2027 operating projections rely exclusively on the signed "
            "APPROVED_2027 schedules approved on 18 December 2026 across the three cantonal 2027 permit workbooks "
            "(reservoir sediment-flushing concessions, agricultural basin nitrogen load orders, and Art. 39a GSchG "
            "winter hydropeaking permits). Earlier working worksheets labelled DRAFT_2026 (dated 14 September 2026) "
            "are retained for administrative audit traceability only and have no regulatory force.",
            st["body"],
        ),
        Paragraph(
            "1.4 Historian Archive Conformance. Closed operational archives from 2022 through 2026 span the "
            "1 January 2024 cantonal SCADA historian modernization. Pre-2024 extracts carry Swiss day-month-year "
            "timestamps and legacy cantonal station codes resolved 1-to-1 through the institute's station crosswalk, "
            "whereas 2024 to 2026 extracts use ISO timestamps and canonical ALP identifiers. Occasional exact "
            "midnight batch retransmissions are removed on natural station-timestamp keys prior to archival analysis. "
            "Annual daily and six-hour hydrological reference series follow the WMO/AHMI 365-day standard hydrological "
            "calendar (excluding 29 February 2024 so every historical reference year contains 365 days).",
            st["body"],
        ),
        Paragraph("2. Uniform Statutory Compliance Trigger and Designation Rule", st["h1"]),
        Paragraph(
            "2.1 Combined Exceedance Burden and Classification. For each catchment station, combined expected "
            "calendar-2027 statutory exceedance-hours equal the simple unweighted sum of expected annual "
            "exceedance-hours across the three compliance streams: E_total = E_turbidity + E_nitrate + E_conductance. "
            "Catchments reaching or exceeding 340.0 expected annual exceedance-hours (E_total >= 340.0 hours/year) "
            "are classified FLAGGED for statutory cantonal enforcement; catchments strictly below 340.0 hours/year "
            "(E_total < 340.0 hours/year) are classified ROUTINE.",
            st["body"],
        ),
        Paragraph("3. Turbidity Compliance Stream (Above 45 NTU)", st["h1"]),
        Paragraph(
            "3.1 Statutory Definition. The turbidity stream tracks expected annual hours during which river "
            "turbidity exceeds 45 NTU across the 365-day hydrological year, encompassing both scheduled upstream "
            "hydropower reservoir sediment-flushing campaigns and non-flush river flow conditions.",
            st["body"],
        ),
        Paragraph(
            "3.2 Five-Year Hydrological Reference Basis. Expected calendar-2027 turbidity exceedance-hours are "
            "projected by evaluating each catchment's signed APPROVED_2027 reservoir flushing schedule over each of "
            "the five closed reference hydrological years (2022 through 2026, steady-state annual cycle) and taking "
            "the five-year arithmetic mean.",
            st["body"],
        ),
        Paragraph("4. Dissolved Nitrate Compliance Stream (Above 5.6 mg/L NO3-N)", st["h1"]),
        Paragraph(
            "4.1 Statutory Definition and SCADA Hardware Specification. The nitrate stream tracks expected annual "
            "hours during which true underlying river dissolved nitrate exceeds 5.6 mg/L NO3-N across six-hour "
            "sampling intervals (four blocks per day, 1,460 blocks per 365-day year). Each catchment monitoring "
            "station aggregates six distributed wireless optical micro-sondes (S1 through S6) into a flow-weighted "
            "composite telemetry reading according to filed sub-catchment hydrological weights and relative "
            "concentration ratios. Under AHMI SCADA concentrator specification v4.2, when a wireless sub-sonde fails "
            "a scheduled telemetry poll (REFRESH_FAIL), the concentrator continues serving that sub-sonde's last "
            "valid reading from local cache through a 48-hour Time-To-Live (TTL, eight six-hour blocks) until link "
            "restoration (REFRESH_OK). Accredited central-laboratory ion-chromatography (IC) reference splits "
            "(ISO 10304-1) provide periodic quality-assurance assays of river dissolved nitrate.",
            st["body"],
        ),
        Paragraph(
            "4.2 Five-Year Reference Basis. Expected calendar-2027 dissolved nitrate exceedance-hours are evaluated "
            "by applying each catchment's signed APPROVED_2027 basin nitrogen load index across the five closed "
            "2022 through 2026 hydrological years and averaging to an expected annual total in hours per year.",
            st["body"],
        ),
        Paragraph("5. Winter Road-Salt Specific Conductance Stream (Above 650 uS/cm)", st["h1"]),
        Paragraph(
            "5.1 Statutory Definition and SI Hydraulic Convention. The specific-conductance stream tracks expected "
            "annual hours during which river specific conductance exceeds 650 uS/cm across the 180-day alpine "
            "winter road-salting season. Summer months (May through October) carry zero road-salt application and "
            "contribute zero road-salt exceedance-hours. Where electrical output from upstream hydropower stations "
            "is expressed as turbine water discharge, standard SI hydraulic physics applies: "
            "Q = P / (eta * rho * g * H), where P is electrical generation in Watts (MW multiplied by 10^6), "
            "eta is rated plant efficiency, rho * g = 9,810 N/m^3 (1,000 kg/m^3 times 9.81 m/s^2), and H is rated "
            "hydraulic head in meters recorded in the powerhouse catchment register.",
            st["body"],
        ),
        Paragraph(
            "5.2 Five-Year Winter Reference Basis. Winter conductance compliance is evaluated across the five closed "
            "180-day alpine hydrological winter seasons (WY2022 through WY2026, running 180 consecutive days starting "
            "31 October each water year, ending 28 April in standard years and 27 April in leap-year WY2024, "
            "900 winter days total). Calendar-2027 expected annual exceedance-hours are obtained by applying each "
            "catchment's signed APPROVED_2027 Art. 39a GSchG weekday operating profile to historical weekdays and "
            "weekend operating profile to historical weekends across the 900-day reference archive, then averaging "
            "over the five winter seasons.",
            st["body"],
        ),
        Paragraph("6. Model Verification Criterion and Required Filing Deliverables", st["h1"]),
        Paragraph(
            "6.1 Verification Standard. Models for each compliance stream shall be selected and verified on "
            "cross-file physical consistency and out-of-sample predictive accuracy across the closed 2022 to 2026 "
            "archives.",
            st["body"],
        ),
        Paragraph(
            "6.2 Required Deliverables. Each annual filing submitted to the Cantonal Water Inspectorate comprises "
            "two items: (a) a station-level compliance grid workbook (.xlsx) containing live formulas for expected "
            "2027 turbidity, nitrate, and specific conductance exceedance-hours, the combined annual total, and each "
            "catchment's FLAGGED or ROUTINE classification alongside supporting calculations; and (b) an inspectorate "
            "briefing slide deck (.pptx) naming the flagged and routine catchments, plotting catchment totals against "
            "the 340.0-hour statutory trigger, and summarizing channel exceedance-hours behind every designation.",
            st["body"],
        ),
        Spacer(1, 6),
        KeepTogether([
            Paragraph("Table 1. Summary of AHMI-WQM-2027 Compliance Streams and Reference Horizons", st["small"]),
            Table(
                [
                    ["Compliance Stream", "Statutory Threshold", "Reference Horizon", "2027 Permit Basis"],
                    ["Glacial-Silt Turbidity", "Above 45 NTU", "5-yr hydrology (2022-2026, 365 d/yr)", "Flushing concessions (APPROVED_2027)"],
                    ["Dissolved Nitrate", "Above 5.6 mg/L NO3-N", "5-yr 6h archive (2022-2026, 48h TTL)", "Basin N-load orders (APPROVED_2027)"],
                    ["Winter Conductance", "Above 650 uS/cm", "5 winter seasons (WY2022-WY2026, 180 d)", "Art. 39a GSchG peaking (APPROVED_2027)"],
                    ["Catchment Designation", ">= 340.0 hours/year", "Simple sum of 3 disjoint streams", "FLAGGED (>= 340.0) / ROUTINE (< 340.0)"],
                ],
                colWidths=[105, 100, 150, 135],
            ),
        ]),
    ]
    out_path = os.path.join(out_dir, WD.FILES["standard_pdf"])
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["standard_pdf"]]
    officepdf.build(
        out_path,
        story,
        title="AHMI-WQM-2027 Statutory Water-Quality Exceedance Filing Standard",
        author=WD.PERSONAS["director"][0],
        subject="Swiss Alpine Water-Quality Statutory Compliance Standard",
        footer="Alpine Hydro-Chemical Monitoring Institute (AHMI) | AHMI-WQM-2027",
        created=c_dt,
        modified=m_dt,
        producer="LibreOffice 24.8",
        header="AHMI-WQM-2027 | Statutory Water-Quality Compliance Standard",
        page_of=True,
    )
    return out_path


def write_notice_docx(out_dir=WD.TARGET_DIR):
    """Neutral Swiss cantonal filing transmittal and administrative commissioning notice (no schema dictionary)."""
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Inches(0.85)
    sec.bottom_margin = Inches(0.85)
    sec.left_margin = Inches(0.9)
    sec.right_margin = Inches(0.9)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10.5)

    navy = RGBColor(0x1B, 0x36, 0x5D)
    slate = RGBColor(0x47, 0x55, 0x69)

    def add_para(text, size=10.5, bold=False, color=None, before=0, after=6):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.font.bold = bold
        if color:
            r.font.color.rgb = color
        return p

    add_para("ALPINE HYDRO-CHEMICAL MONITORING INSTITUTE (AHMI)", size=9.5, bold=True, color=slate, after=2)
    add_para("Cantonal Filing Transmittal Notice: Calendar 2027 Statutory Compliance Cycle", size=14.5, bold=True, color=navy, after=6)
    add_para(
        f"Circular Ref: AHMI-ADM-2026-Q4-19 | Date: 22 December 2026 | "
        f"From: {WD.PERSONAS['stats_head'][0]} ({WD.PERSONAS['stats_head'][1]}) | "
        f"To: {WD.INSPECTORATE_NAME} (Bern / Zurich Inter-Cantonal Secretariat)",
        size=9.0, color=slate, after=10,
    )

    add_para("1. Transmittal and Closed-Archive Sign-Off", size=11.5, bold=True, color=navy, before=4, after=4)
    add_para(
        "Following final sign-off of the 2027 cantonal operating permits on 18 December 2026, the Alpine "
        "Hydro-Chemical Monitoring Institute confirms that the closed 2022 through 2026 hydro-chemical monitoring "
        "archives and 2027 approved operating schedules are released for the calendar-2027 statutory water-quality "
        "compliance filing under Standard AHMI-WQM-2027. Final archive extraction closes on 31 December 2026, with "
        "the institute's formal compliance submission scheduled for 15 January 2027 (as-of package release 12 January 2027)."
    )

    add_para("2. Cantonal Monitoring Network and Operating Budget Allocation (CHF)", size=11.5, bold=True, color=navy, before=6, after=4)
    add_para(
        "The inter-cantonal alpine river monitoring network encompasses seven long-term compliance catchments "
        "operated jointly with cantonal environmental offices across Graubunden, Valais, Obwalden, Glarus, "
        "Ticino, Uri, and Bern. Total FY2027 network maintenance, accredited ion-chromatography laboratory "
        "splits, and telemetry operating funding approved by the Inter-Cantonal Conference amounts to CHF 4.68 million, "
        "allocated across the seven catchment offices as summarized in Table 1."
    )

    budgets_chf_k = {
        "ALP-REU": "742", "ALP-ALB": "685", "ALP-KLO": "618", "ALP-ENG": "644",
        "ALP-BIN": "631", "ALP-SIM": "652", "ALP-MAG": "708",
    }
    tbl = doc.add_table(rows=1, cols=5)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = ["Station ID", "Catchment", "Canton", "SCADA Hub", "FY2027 Operating Budget (CHF k)"]
    widths = [Inches(1.0), Inches(1.7), Inches(1.1), Inches(1.1), Inches(1.7)]
    hdr_cells = tbl.rows[0].cells
    for ci, (h, w) in enumerate(zip(headers, widths)):
        hdr_cells[ci].width = w
        p = hdr_cells[ci].paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(h)
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.5)
        r.font.bold = True
        r.font.color.rgb = navy

    for st in ["ALP-REU", "ALP-ALB", "ALP-KLO", "ALP-ENG", "ALP-BIN", "ALP-SIM", "ALP-MAG"]:
        m = WD.STATION_META[st]
        row_cells = tbl.add_row().cells
        vals = [st, m["name"], f"{m['canton_name']} ({m['canton_code']})", m["scada_hub_id"], budgets_chf_k[st]]
        for ci, (v, w) in enumerate(zip(vals, widths)):
            row_cells[ci].width = w
            p = row_cells[ci].paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(v)
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.2)

    add_para("3. 2024 SCADA Historian Modernization Record", size=11.5, bold=True, color=navy, before=10, after=4)
    add_para(
        "On 1 January 2024, AHMI transitioned all seven cantonal telemetry hubs from legacy regional logger "
        "exports to the unified federal-format SCADA historian. Historical series recorded prior to 1 January 2024 "
        "retain original cantonal station identifiers and Swiss regional date notation, whereas post-cutover series "
        "carry standardized ALP station identifiers and ISO timestamps. Routine midnight telemetry synchronizations "
        "occasionally emitted duplicate transmission packets without altering measured readings."
    )

    add_para("4. Responsible Officers and Sign-Off Roster", size=11.5, bold=True, color=navy, before=6, after=4)
    for key in ("director", "stats_head", "hydro_lead", "chem_lead", "grid_eng"):
        nm, role = WD.PERSONAS[key]
        add_para(f"{nm} - {role}", size=9.8, after=3)

    add_para(
        "Distribution: Cantonal Water Inspectorate Secretariat; Cantonal Offices for Environment (GR, VS, OW, GL, TI, UR, BE).",
        size=8.8, color=slate, before=8, after=0,
    )

    out_path = os.path.join(out_dir, WD.FILES["notice_docx"])
    doc.save(out_path)
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["notice_docx"]]
    postprocess.normalize_docx(
        out_path,
        creator=WD.PERSONAS["stats_head"][0],
        last_by=WD.PERSONAS["director"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        revision=3,
        total_time=42,
        seed="task33-ahmi-notice-2026q4",
        title="AHMI Cantonal Filing Transmittal Notice Q4 2026",
        company=WD.ORG_NAME,
    )
    return out_path


def build_docs(out_dir=WD.TARGET_DIR):
    os.makedirs(out_dir, exist_ok=True)
    p1 = write_standard_pdf(out_dir=out_dir)
    p2 = write_notice_docx(out_dir=out_dir)
    return p1, p2


if __name__ == "__main__":
    p1, p2 = build_docs()
    print("Docs built cleanly:", os.path.basename(p1), os.path.basename(p2))
