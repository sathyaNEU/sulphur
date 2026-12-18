#!/usr/bin/env python3
"""task33/generator/docs.py: Emit operational QA manual (.docx), Inspectorate notice (.eml), and field/lab memos (.txt).

All documents carry authentic operational WHAT rules (statutory limits, capture denominators, depot staffing,
dispatch timing, SLA penalties, and archive scope) with ZERO statistical formulas, ZERO method hints, ZERO
firmware mode labels, ZERO gas-batch decay hints, and ZERO em dashes.
"""
import os
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402
import postprocess  # noqa: E402


def _shade_cell(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def _set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_borders(table, color="CBD5E1"):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "bottom", "insideH"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "6" if edge in ("top", "bottom") else "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    for edge in ("left", "right", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "none")
        borders.append(el)
    tblPr.append(borders)


def _add_page_number_footer(section, left_text):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r1 = p.add_run(left_text + "   |   Page ")
    r1.font.name = "Calibri"
    r1.font.size = Pt(8.5)
    r1.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    p._p.append(fld)


def _add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.bold = True
    r.font.size = Pt(13 if level == 1 else 10.5)
    r.font.color.rgb = RGBColor(0x16, 0x3A, 0x5F) if level == 1 else RGBColor(0x1E, 0x4E, 0x79)
    return p


def _add_body(doc, text, bold_prefix=None, space_after=5):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.bold = True
        rb.font.size = Pt(10)
        rb.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    return p


def _add_styled_table(doc, headers, rows, col_widths=None):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    tblLayout = OxmlElement("w:tblLayout")
    tblLayout.set(qn("w:type"), "fixed")
    tblPr.append(tblLayout)
    _set_table_borders(tbl)
    hdr_trPr = tbl.rows[0]._tr.get_or_add_trPr()
    hdr_trPr.append(OxmlElement("w:cantSplit"))
    hdr_trPr.append(OxmlElement("w:tblHeader"))
    for ci, h in enumerate(headers):
        cell = tbl.rows[0].cells[ci]
        _shade_cell(cell, "163A5F")
        _set_cell_margins(cell, top=80, bottom=80, left=85, right=85)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.bold = True
        r.font.size = Pt(8.8)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for ri, row in enumerate(rows):
        row_trPr = tbl.rows[ri + 1]._tr.get_or_add_trPr()
        row_trPr.append(OxmlElement("w:cantSplit"))
        bg = "F8FAFC" if ri % 2 == 1 else "FFFFFF"
        for ci, val in enumerate(row):
            cell = tbl.rows[ri + 1].cells[ci]
            _shade_cell(cell, bg)
            _set_cell_margins(cell, top=60, bottom=60, left=85, right=85)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(8.5)
            r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    if col_widths:
        for row_obj in tbl.rows:
            for ci, w in enumerate(col_widths):
                row_obj.cells[ci].width = Inches(w)
    return tbl


def _build_qa_manual_docx(out_dir):
    path = os.path.join(out_dir, WD.TARGET_FILES["qa_manual"])
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Inches(0.72)
    sec.bottom_margin = Inches(0.72)
    sec.left_margin = Inches(0.72)
    sec.right_margin = Inches(0.72)
    _add_page_number_footer(sec, f"{WD.ORG_SHORT} Quality Assurance Accreditation Manual ({WD.MANUAL_REF})")

    # Title banner block
    t_p = doc.add_paragraph()
    t_p.paragraph_format.space_after = Pt(2)
    rt = t_p.add_run("VEST-MIDT AIRSHED MONITORING COOPERATIVE (VMAMC)")
    rt.font.name = "Calibri"
    rt.font.bold = True
    rt.font.size = Pt(10.5)
    rt.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    h_p = doc.add_paragraph()
    h_p.paragraph_format.space_after = Pt(6)
    rh = h_p.add_run("Ambient Air-Quality Automated Telemetry QA Accreditation Manual (Rev. 4)")
    rh.font.name = "Calibri"
    rh.font.bold = True
    rh.font.size = Pt(14.5)
    rh.font.color.rgb = RGBColor(0x16, 0x3A, 0x5F)

    _add_styled_table(
        doc,
        ["Document Control Field", "Issued Specification"],
        [
            ["Document Reference", f"{WD.MANUAL_REF} (Effective FY2027 Accreditation Cycle)"],
            ["Owner / Approving Officer", f"{WD.PERSONAS['qa_coord']}, QA Metrology Coordinator"],
            ["Technical Contributors", f"{WD.PERSONAS['field_lead']} (Field Instrumentation); {WD.PERSONAS['lab_chemist']} (Calibration Lab); {WD.PERSONAS['telemetry_eng']} (Telemetry)"],
            ["Issue Date / Revision Date", "2026-11-18 / Revised 2026-12-09"],
            ["Applicable Standards", "EN-14211 (NO2), EN-14625 (O3), EN-12341 (PM2.5), EU Directive 2024/2881"],
        ],
        col_widths=[2.2, 4.85],
    )

    _add_heading(doc, "1. Purpose and Network Scope", level=1)
    _add_body(
        doc,
        "This manual establishes the operational quality-assurance definitions, regional compliance thresholds, "
        "field-depot dispatch rules, and conformance gates governing Vest-Midt Airshed Monitoring Cooperative "
        "(VMAMC) filings to the Regional Environmental Inspectorate for the FY2027 automated telemetry accreditation cycle. "
        "Historical monitoring extracts cover 2024-01-01 through 2026-12-31 in Coordinated Universal Time (UTC). "
        "Statutory 2026 accreditation compliance is evaluated strictly across stations active throughout the full 2026 "
        "calendar year (stations with no decommissioning date recorded in the master station registry); legacy stations "
        "decommissioned prior to 2026 remain in the multi-year archive for audit traceability only and are excluded "
        "from 2026 regional compliance denominators."
    )
    _add_body(
        doc,
        "This accreditation manual governs three regulated ambient pollutant monitoring programs: hourly nitrogen "
        "dioxide (NO2), automated daily maximum 8-hour average ozone (O3) telemetry watchdogs, and 24-hour gravimetric "
        "fine particulate matter (PM2.5). Statutory compliance accounting is restricted strictly to these three "
        "regulated pollutant programs."
    )

    _add_heading(doc, "2. Telemetry Units, Missing Hours, and Cross-System Records", level=1)
    _add_body(
        doc,
        "All ambient gas and particulate concentrations are reported in micrograms per cubic meter (ug/m^3), time "
        "durations in hours or calendar days, and depot operating expenditures in Norwegian kroner (NOK, summarized "
        "in NOK millions per year). Cellular link drops and local power interruptions leave blank telemetry cells; "
        "missing hourly readings are excluded from valid exceedance numerators while remaining in the 8,760-hour "
        "annual calendar denominator. On days when daily MDA8 ozone is missing, no automated alert is issued and the "
        "SCADA rolling baseline state carries forward unchanged. Lab-voided gravimetric filter cassettes (torn quartz "
        "filters, taring rejects, or sampler flow faults) are excluded from valid particulate compliance calculations."
    )

    _add_heading(doc, "3. Statutory Conformance Pillars and Operational Definitions", level=1)

    _add_heading(doc, "3.1 Pillar 1: Nitrogen Dioxide (NO2) Compliance and Span Verification", level=2)
    _add_body(
        doc,
        "Under EN-14211 and Norwegian airshed accreditation rules, each active station's 2026 hourly NO2 record is "
        "evaluated against the statutory hourly concentration limit of 200.0 ug/m^3. Regional compliance requires "
        "the mean annual count of valid exceedance hours (> 200.0 ug/m^3) across active stations in the airshed district "
        "not to exceed 18.0 hours/year, and the district mean annual valid data capture rate to be at least 90.0% "
        "of the 8,760 scheduled calendar hours in 2026."
    )
    _add_body(
        doc,
        "Analyzers perform automated zero/span verification every 72 hours against an on-site specialty gas bottle "
        "certified at a nominal 400.0 ug/m^3 NO2-in-nitrogen concentration. Whenever an analyzer's true span response "
        "error relative to the actual delivered span-gas concentration exceeds +/- 10.0%, the preceding 72-hour "
        "unverified sampling bracket is invalidated. Official physical cylinder custody at each station is governed by "
        "the field service work-order installation and removal log. Quarterly field visits also perform an independent "
        "portable-reference span audit using a freshly certified 400.0 ug/m^3 van reference cylinder, recorded in the "
        "field service log."
    )

    _add_heading(doc, "3.2 Pillar 2: 2027 Automated Ozone (O3) Watchdog and Regional Depot Operations", level=2)
    _add_body(
        doc,
        "For FY2027 accreditation, VMAMC proposes tightening its automated daily MDA8 ozone telemetry watchdog "
        "trigger threshold from the legacy 2024-2026 setting of 3.10 standard deviations above the station's rolling "
        "SCADA baseline to a proposed 2027 threshold of 1.98 standard deviations. Operational readiness is evaluated "
        "by applying the proposed 2027 watchdog threshold across the full active-station daily MDA8 O3 record from "
        "station commissioning through 2026-12-31 and pricing the resulting 2026 regional field-depot workload against "
        "an annual operating cost ceiling of NOK 1.50 million/year (NOK 1,500,000/yr) per regional service depot."
    )
    _add_body(
        doc,
        "Dispatch and queue rules are binding across all three regional service depots (Bergen-Vest, Trondheim-Midt, "
        "and Sogn-Indre): (a) each depot operates exactly 2 calibration vans; (b) when a station triggers an automated "
        "watchdog alert on calendar day d, a field verification ticket is queued to its regional depot at 08:00 UTC "
        "that morning, subject to a 2-day ticket deduplication cooldown per station (one automated ticket suppresses "
        "additional automated tickets at that same station on day d+1); (c) real O3 UV-lamp hardware faults documented "
        "in the field work-order archive arrive in the same depot queue at their logged fault onset timestamp; "
        "(d) because dispatchers cannot determine prior to on-site verification whether an automated alert represents "
        "a genuine hardware fault or a false alarm, vans service all queued tickets in strict first-in-first-out "
        "(FIFO) arrival order (breaking exact timestamp ties alphabetically by station code ascending, with hardware "
        "faults ahead of automated tickets only on identical timestamps); (e) every dispatched ticket occupies one van "
        "for the station's round-trip transit time plus 6.5 hours on-site audit or lamp replacement and incurs a direct "
        "dispatch cost of NOK 2,400 per ticket; and (f) every real UV-lamp hardware fault carries a 24.0-hour "
        "restoration service-level agreement (SLA) measured from fault onset to repair completion, with a statutory "
        "breach penalty of NOK 1,450 per elapsed hour past 24.0 hours (zero penalty when restored within 24.0 hours)."
    )

    _add_heading(doc, "3.3 Pillar 3: Particulate Matter (PM2.5) 24-Hour Gravimetric Certification", level=2)
    _add_body(
        doc,
        "Under EU Directive 2024/2881 and EN-12341, regional PM2.5 compliance is governed by the daily 24-hour "
        "concentration limit of 25.0 ug/m^3, with a statutory ceiling of at most 12.0 exceedance days per year "
        "(district mean across active stations). VMAMC's reference samplers collect quartz filter cassettes exposed "
        "across multi-day intervals of 2 to 7 consecutive days matched to regional depot collection routes. Annual "
        "accreditation compliance is certified on the EU daily 24-hour statutory basis (> 25.0 ug/m^3, in days/year) "
        "using the valid multi-year gravimetric cassette archive."
    )

    doc.add_page_break()
    _add_heading(doc, "4. Summary of FY2027 Statutory Conformance Gates", level=1)
    _add_body(
        doc,
        "Each regional gate is audited and reported independently in its native unit; compliance results are never "
        "summed across pillars. Any gate failing its statutory threshold triggers mandatory FY2027 remediation prior "
        "to unconditional accreditation."
    )
    gate_rows = [
        [gid, pil, reg, met, f"{op} {lim:.2f}" if unit == "NOK M/yr" else f"{op} {lim:.1f}", unit]
        for gid, pil, reg, met, lim, op, unit in WD.GATE_SPECS
    ]
    _add_styled_table(
        doc,
        ["Gate Code", "Pillar", "Airshed / Depot", "Statutory Metric", "Standard", "Unit"],
        gate_rows,
        col_widths=[1.98, 0.86, 1.04, 1.82, 0.65, 0.70],
    )

    doc.save(path)
    postprocess.normalize_docx(
        path,
        creator=WD.PERSONAS["qa_coord"],
        last_by=WD.PERSONAS["qa_coord"],
        created="2026-11-18T10:15:00Z",
        modified=WD.PACK_MTIMES[WD.TARGET_FILES["qa_manual"]],
        revision=4,
        total_time=142,
        seed=WD.SEED + 101,
        title="VMAMC Ambient Air-Quality Automated Telemetry QA Accreditation Manual (Rev. 4)",
        company=WD.ORG_NAME,
    )
    return path


def _write_notice_eml(out_dir):
    path = os.path.join(out_dir, WD.TARGET_FILES["notice_eml"])
    content = (
        f"From: {WD.PERSONAS['inspector']} <gunn.berge@vestmidt-miljotilsyn.no>\n"
        f"To: {WD.PERSONAS['qa_coord']} <malin.ahmed@vmamc.no>\n"
        f"Cc: {WD.PERSONAS['field_lead']} <irene.rasmussen@vmamc.no>, {WD.PERSONAS['telemetry_eng']} <cecilie.simonsen@vmamc.no>\n"
        "Date: Tue, 05 Jan 2027 09:14:37 +0000\n"
        f"Subject: FY2027 Statutory AUTO-QA Accreditation Filing Request (Ref: {WD.DOCKET_REF})\n"
        "Message-ID: <20270105091437.48219@vestmidt-miljotilsyn.no>\n"
        "MIME-Version: 1.0\n"
        "Content-Type: text/plain; charset=utf-8\n"
        "\n"
        "Malin,\n"
        "\n"
        "Ahead of the FY2027 automated telemetry accreditation docket closing later this month, please submit\n"
        "VMAMC's audited conformance determination covering the 2026 compliance year across all active network\n"
        "stations (excluding legacy sites decommissioned before 2026) and all three regional service depots.\n"
        "\n"
        "Under VMAMC QA Accreditation Manual Rev. 4 and EU Directive 2024/2881, our review panel will record\n"
        "independent PASS/FAIL determinations on the following ten regional conformance gates:\n"
        "\n"
        "  Pillar 1 (NO2 hourly > 200.0 ug/m^3 limit <= 18.0 h/yr; valid calendar capture >= 90.0%):\n"
        "    - Vest-Kyst airshed annual valid NO2 exceedance hours/year\n"
        "    - Midt-Dal airshed annual valid NO2 calendar data capture (%)\n"
        "    - Nord-Trondelag airshed annual valid NO2 exceedance hours/year\n"
        "\n"
        "  Pillar 2 (Proposed 2027 O3 MDA8 watchdog threshold 1.98 standard deviations; depot cost <= NOK 1.50 M/yr):\n"
        "    - Bergen-Vest regional depot annual QA dispatch and SLA cost (NOK M/yr)\n"
        "    - Trondheim-Midt regional depot annual QA dispatch and SLA cost (NOK M/yr)\n"
        "    - Sogn-Indre regional depot annual QA dispatch and SLA cost (NOK M/yr)\n"
        "\n"
        "  Pillar 3 (EU 2024/2881 daily 24-hour PM2.5 > 25.0 ug/m^3 ceiling <= 12.0 days/yr):\n"
        "    - Fjord-Indre airshed daily 24-hour PM2.5 exceedance days/year\n"
        "    - Midt-Dal airshed daily 24-hour PM2.5 exceedance days/year\n"
        "    - Vest-Kyst airshed daily 24-hour PM2.5 exceedance days/year\n"
        "    - Nord-Trondelag airshed daily 24-hour PM2.5 exceedance days/year\n"
        "\n"
        "Please file three coordinated items for the docket:\n"
        "  1. A formal Word accreditation determination report stating the ten-gate verdict and remediation\n"
        "     priorities for any failing airsheds or depots.\n"
        "  2. A conformed CSV conformance register ready for direct ingestion into the regional compliance\n"
        "     database.\n"
        "  3. A formula-linked Excel engineering audit workbook tracing every audited regional and station\n"
        "     figure back to the 2024-2026 operational records.\n"
        "\n"
        "Regards,\n"
        f"{WD.PERSONAS['inspector']}\n"
        "Regional Inspectorate Compliance Liaison\n"
        "Vest-Midt Miljotilsyn\n"
    )
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)
    return path


def _write_lab_memo(out_dir):
    path = os.path.join(out_dir, WD.TARGET_FILES["lab_memo"])
    content = (
        "VEST-MIDT AIRSHED MONITORING COOPERATIVE - CALIBRATION LABORATORY MEMORANDUM\n"
        "Date: 2025-12-16\n"
        f"From: {WD.PERSONAS['lab_chemist']}, Senior Calibration Chemist\n"
        f"To: {WD.PERSONAS['qa_coord']}, QA Metrology Coordinator; {WD.PERSONAS['field_lead']}, Field Instrumentation Lead\n"
        "Subject: 2026 Calibration Consumables Schedule, Specialty Gas Lots, and Bench QA Rotation\n"
        "\n"
        "1. Specialty NO2 Cylinder Deliveries and Bench Audits:\n"
        "   Through December 2025, central stores received five nominal 400.0 ug/m^3 NO2-in-N2 calibration lots\n"
        "   (GB-2024-02, GB-2025-01, GB-2025-04, GB-2025-07, and GB-2025-11) split across NordGas Spesialgass AS\n"
        "   and Scandic CalGas GmbH, with winter replenishment lot GB-2026-01 booked for January delivery.\n"
        "   Under our EN-14211 laboratory QA schedule, roughly one in four cylinders from each master lot is\n"
        "   pulled from depot rack stock or returning van racks for an FTIR bench concentration check, and\n"
        "   results are posted directly to the metrology cylinder ledger.\n"
        "\n"
        "2. NO2 Analyzer Spares and Portable Van Reference Bottles:\n"
        "   Field shelters operate a mixed fleet of Thermo 42i and Thermo 42iQ chemiluminescence analyzers\n"
        "   acquired across three procurement tranches since 2019; instruments remain on their original site\n"
        "   commissioning configurations during routine maintenance, so Bergen and Trondheim stockrooms will\n"
        "   continue carrying molybdenum converters, particulate filters, and ozonator lamps for both series.\n"
        "   Depot calibration vans will receive freshly certified 400.0 ug/m^3 portable audit bottles at the\n"
        "   start of each quarter for scheduled on-site verification visits.\n"
        "\n"
        "3. Gravimetric Weighing Room Schedule:\n"
        "   Quartz PM2.5 filter cassettes returned from Partisol and Leckel field samplers on regional 2-to-7-day\n"
        "   collection routes continue on standard 48-hour conditioning at 20 C and 50% relative humidity before\n"
        "   microbalance weighing, with lot tare blanks logged prior to each monthly weighing run.\n"
    )
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)
    return path


def _write_ops_notes(out_dir):
    path = os.path.join(out_dir, WD.TARGET_FILES["ops_notes"])
    content = (
        "VEST-MIDT AIRSHED MONITORING COOPERATIVE - FIELD OPERATIONS WINTER HANDOFF LOG (2026/27)\n"
        "Compiled: 2027-01-08\n"
        f"Authors: {WD.PERSONAS['field_lead']} (Field Instrumentation Lead) and {WD.PERSONAS['dispatcher']} (Regional Field Depot Dispatcher)\n"
        "\n"
        "1. Site Access, Municipal Hand-Backs, and Winter Road Maintenance:\n"
        "   - Snow-clearing access agreements for high-elevation stations Oppdal Mo and Rennebu Vest have been\n"
        "     renewed through April 2027 with municipal contractors.\n"
        "   - Former municipal quay and road-corridor pads at Bryggen Nord and Kvam Vest completed final site\n"
        "     hand-back following their 2025 retirements; power and access easements at the newer inland fjord\n"
        "     shelters Voss Mo and Flam Indre are current for the 2027 operating season.\n"
        "\n"
        "2. Regional Depot Vans and Fjord Ferry Routing:\n"
        "   - Bergen-Vest, Trondheim-Midt, and Sogn-Indre depots each finished winter tire changeovers and ferry\n"
        "     priority-pass renewals for their two equipped calibration vans.\n"
        "   - Published station round-trip travel allowances reflect winter fjord ferry connections and mountain\n"
        "     road timings. Heavy North Sea gales continue to cause brief rural cellular backhaul drops across\n"
        "     exposed coastal shelters.\n"
        "\n"
        "3. CMMS Field Tablets and Remote SCADA Maintenance:\n"
        "   - Technicians log cylinder exchanges, UV-lamp replacements, and filter pickups directly on depot CMMS\n"
        "     tablets during site visits, while telemetry engineering refreshes station data-logger metadata\n"
        "     tables periodically during scheduled remote SCADA maintenance windows.\n"
        "   - The daily MDA8 ozone PLC historian has remained on the legacy 3.10 standard-deviation alert\n"
        "     threshold pending Inspectorate determination on the proposed FY2027 settings.\n"
    )
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)
    return path


def build_docs(out_dir=None):
    out_dir = out_dir or WD.TARGET_DIR
    os.makedirs(out_dir, exist_ok=True)
    return {
        "qa_manual": _build_qa_manual_docx(out_dir),
        "notice_eml": _write_notice_eml(out_dir),
        "lab_memo": _write_lab_memo(out_dir),
        "ops_notes": _write_ops_notes(out_dir),
    }


if __name__ == "__main__":
    print(build_docs())
