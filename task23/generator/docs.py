#!/usr/bin/env python3
"""docs.py: Generate the two governing PDF documents for task23 via LibreOffice Writer (officepdf.py).

  1. tallowmere_water_quality_directive_2026.pdf
     Pins the statutory FY2027/28 evaluation formula, 2021-2025 380.0 t P/yr baseline, qualitative dominant-tracer
     source mapping, elemental P & ML/d reporting standards, and operational physical definitions of sector load,
     long-run mean conduit flow share, and total interventional arm DRP response. Zero method hints, zero ANNOUNCE
     phrasing, zero em dashes.

  2. fy27_capital_remediation_tender_schedule.pdf
     Pins the 4 shortlisted FY2027/28 capital remediation proposals, targeted catchment sector, targeted subsurface
     karst conduit, receiving lake arm, contractual phosphorus capture fraction eta_p, fixed capital cost (AUD M),
     and requested deliverable schema.
"""
import datetime as dt
import os
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

import core
import officepdf


def _styles():
    navy = colors.HexColor("#1B3A5C")
    slate = colors.HexColor("#3A4F66")
    return {
        "title": ParagraphStyle("T", fontName="Helvetica-Bold", fontSize=14.5, leading=18, textColor=navy, spaceAfter=4),
        "sub": ParagraphStyle("S", fontName="Helvetica-Oblique", fontSize=9.2, leading=12, textColor=slate, spaceAfter=10),
        "h1": ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=navy, spaceBefore=10, spaceAfter=4),
        "body": ParagraphStyle("B", fontName="Helvetica", fontSize=9.3, leading=13, spaceAfter=5),
        "cell": ParagraphStyle("C", fontName="Helvetica", fontSize=8.6, leading=11, spaceAfter=0),
        "cell_b": ParagraphStyle("CB", fontName="Helvetica-Bold", fontSize=8.6, leading=11, spaceAfter=0, textColor=navy),
    }


def _table(rows, col_widths, st):
    data = []
    for r_i, row in enumerate(rows):
        style = st["cell_b"] if r_i == 0 else st["cell"]
        data.append([Paragraph(str(v), style) for v in row])
    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF5")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F8FB")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CFD8E3")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def build_directive_pdf(target_dir):
    path = os.path.join(target_dir, "tallowmere_water_quality_directive_2026.pdf")
    st = _styles()
    story = [
        Paragraph("TALLOWMERE BASIN AUTHORITY", st["sub"]),
        Paragraph("Statutory Directive TBA-WQ-2026-04: FY2027/28 Dissolved Reactive Phosphorus Abatement Evaluation Standard", st["title"]),
        Paragraph("Issued: 14 April 2026 | Authority Reference: TBA-WQ-2026-04 | Issuing Officer: Robert Henson, Chief Catchment Hydrologist | Applicable To: FY2027/28 Ministerial Capital Grant Filing", st["sub"]),

        Paragraph("1. Statutory Purpose and Scope", st["h1"]),
        Paragraph(
            "Under the Tasmanian Catchment Water Management Act (Schedule 4, Basin Nutrient Directives), the Tallowmere "
            "Basin Authority administers a single FY2027/28 capital remediation grant aimed at reducing summer compliance-zone "
            "dissolved reactive phosphorus (DRP) concentrations across Lake Tallowmere. This directive establishes the "
            "mandatory evaluation identity, baseline period, unit conventions, and physical definitions governing the "
            "Board's recommendation to the Minister for Water Resources.",
            st["body"],
        ),

        Paragraph("2. Statutory Ranking Criterion and Abatement Yield Formula", st["h1"]),
        Paragraph(
            "All shortlisted capital proposals are mutually exclusive and compete for one FY2027/28 allocation. Proposals are "
            "ranked in descending order of Compliance-Zone DRP Abatement Yield per AUD million (ug/L per AUD M), computed "
            "in full floating-point precision as:",
            st["body"],
        ),
        Paragraph(
            "<b>Abatement Yield = (Sector Load * Capture Fraction * Conduit Delivery Share * Arm Sensitivity) / Capital Cost</b>",
            st["body"],
        ),
        Paragraph(
            "where Sector Load (L_sector) is the baseline annual DRP load originating from the proposal's targeted upstream "
            "catchment sector (t P/yr), Capture Fraction (eta) is the contractual phosphorus capture fraction stated in the "
            "tender schedule (dimensionless, 0 to 1), Conduit Delivery Share (f_conduit) is the long-run mean subsurface "
            "karst delivery fraction routing recharge water from the targeted sub-basin to the receiving lake-arm spring "
            "outlet (dimensionless, 0 to 1, reported as a percentage in summary tables), Arm Sensitivity (beta_arm) is the "
            "receiving lake arm's total expected compliance-zone DRP concentration reduction per unit abatement of arm inflow "
            "DRP load (ug/L per t P/yr), and Capital Cost is the fixed FY2027/28 turnkey capital expenditure (AUD millions). "
            "The Authority recommends the single proposal achieving the highest Abatement Yield.",
            st["body"],
        ),

        Paragraph("3. Basin Load Baseline and Standard Units", st["h1"]),
        Paragraph(
            "The statutory basin-wide DRP load baseline is the 2021 to 2025 five-year normal-flow mean metered at "
            "Tallowmere Main Weir (station TM-WEIR-01), fixed at 380.0 t P/yr on an elemental phosphorus (P) basis as "
            "published in the annual weir load series. All hydrometric flows are evaluated in megalitres per day (ML/d), "
            "all phosphorus mass loads in metric tonnes of elemental phosphorus per year (t P/yr), and all compliance-zone "
            "DRP concentrations in micrograms of elemental phosphorus per litre (ug P/L). Records archived under legacy "
            "telemetry units, legacy weir firmware datums, legacy isotope reference offsets, or legacy orthophosphate (PO4) "
            "reporting conventions are brought onto the current statutory basis using the Authority's calibration and "
            "protocol registers.",
            st["body"],
        ),

        Paragraph("4. Catchment Source Sectors and Geochemical Signatures", st["h1"]),
        Paragraph(
            "Basin DRP passing Tallowmere Main Weir derives from four physically distinct catchment sectors whose "
            "composition sums to 100 percent of the 380.0 t P/yr baseline. Routine autosampler records collected outside "
            "scheduled manifold maintenance blackouts represent stream mixtures across these four sectors; paired blind "
            "laboratory replicate splits document analytical measurement precision and are kept separate from routine "
            "stream averages. Each physical sector is uniquely distinguished by its highest characteristic tracer among "
            "the four monitored stream parameters:",
            st["body"],
        ),
        KeepTogether([
            _table(
                [
                    ["Catchment Source Sector", "Primary Land-Use Zone", "Characteristic Dominant Tracer", "Analytical Parameter"],
                    ["Kestrel Pastoral", "Upper Kestrel grazing flats", "Highest nitrate-nitrogen isotope ratio", "d15N (permil)"],
                    ["Cinder Quarry-Mill", "Cinder Gorge dolomite quarry & mill", "Highest radiogenic strontium index", "87Sr/86Sr index"],
                    ["Gorse Horticulture", "Gorse Valley intensive berry & orchard belt", "Highest phosphate-oxygen isotope ratio", "d18O_PO4 (permil)"],
                    ["Alpine Background", "Upper highland dolerite reserve (unmanaged)", "Highest magnesium-to-calcium ratio", "Mg/Ca molar ratio"],
                ],
                [108, 132, 160, 90],
                st,
            ),
        ]),
        Spacer(1, 6),
        Paragraph(
            "Sector load represents the long-run physical share of total Main Weir DRP load originating from "
            "each catchment source sector, scaled to the 380.0 t P/yr statutory baseline.",
            st["body"],
        ),

        Paragraph("5. Subsurface Karst Delivery Routing", st["h1"]),
        Paragraph(
            "Recharge water entering the limestone karst system at the three upstream sub-basin weirs (Kestrel, Cinder, "
            "and Gorse) discharges into Lake Tallowmere through three submerged spring outlets serving North Arm, East Arm, "
            "and South Arm. Because the nine subsurface karst conduits are uninstrumented, each conduit delivery fraction "
            "is defined as the long-run mean proportion of an upstream recharge sub-basin's total flow discharging through "
            "each spring outlet (mean conduit flow divided by mean sub-basin recharge), conserving long-run water balance "
            "across all three recharge inputs and all three spring outlets.",
            st["body"],
        ),

        Paragraph("6. Lake-Arm Compliance-Zone Concentration Sensitivity", st["h1"]),
        Paragraph(
            "Each receiving lake arm (North, East, and South) is monitored at its designated compliance buoy for arm "
            "inflow DRP load (t P/yr), water-column specific conductance (uS/cm at 25C), and compliance-zone outlet DRP "
            "concentration (ug P/L). Arm sensitivity is defined as the total expected change in compliance-zone "
            "outlet DRP concentration resulting from an external 1 t P/yr reduction in arm inflow DRP load under steady "
            "catchment conditions.",
            st["body"],
        ),

        Paragraph("7. Governance and Filing Precision", st["h1"]),
        Paragraph(
            "Evaluation tables submitted to the Minister present sector loads to two decimal places (t P/yr), subsurface "
            "delivery fractions to two decimal places (%), arm sensitivities to three decimal places (ug/L per t P/yr), "
            "capital costs to two decimal places (AUD M), and abatement yields to four decimal places (ug/L per AUD M), "
            "with all multiplications carried out prior to display rounding.",
            st["body"],
        ),
    ]

    officepdf.build(
        path=path,
        story=story,
        title="Statutory Directive TBA-WQ-2026-04: FY2027/28 DRP Abatement Evaluation Standard",
        author="Robert Henson",
        subject="Lake Tallowmere FY2027/28 Water Quality Evaluation Standard",
        footer="Tallowmere Basin Authority | Directive TBA-WQ-2026-04",
        created=dt.datetime(2026, 4, 14, 1, 22, 0, tzinfo=dt.timezone.utc),
        modified=dt.datetime(2026, 4, 14, 4, 18, 0, tzinfo=dt.timezone.utc),
        header="Tallowmere Basin Authority | Statutory Water Quality Directive",
        page_of=True,
    )
    return path


def build_tender_pdf(target_dir):
    path = os.path.join(target_dir, "fy27_capital_remediation_tender_schedule.pdf")
    st = _styles()
    p = core.PROPOSALS
    story = [
        Paragraph("TALLOWMERE BASIN AUTHORITY", st["sub"]),
        Paragraph("FY2027/28 Capital Remediation Shortlist & Tender Schedule (Ref: TBA-CAP-2026-11)", st["title"]),
        Paragraph("Issued: 19 May 2026 | Procurement Officer: Alicia Boone, Principal Water-Quality Policy Adviser | Financial Year: FY2027/28 (AUD)", st["sub"]),

        Paragraph("1. Shortlisted Capital Proposals", st["h1"]),
        Paragraph(
            "Following engineering pre-qualification and binding contractor pricing received in April 2026, four mutually "
            "exclusive dissolved reactive phosphorus (DRP) interception proposals passed technical screening for the "
            "FY2027/28 Ministerial Capital Grant (listed alphabetically below). Engineering design specifications fix each "
            "proposal's targeted catchment source sector, karst discharge conduit, receiving lake arm, contractual DRP load "
            "capture fraction (eta), and lump-sum turnkey capital cost (AUD millions, FY2027/28 nominal basis). Alpine "
            "Background catchment areas lie within statutory wilderness reserve and are excluded from engineering intervention.",
            st["body"],
        ),
        KeepTogether([
            _table(
                [
                    ["Proposal Name", "Code", "Target Source Sector", "Subsurface Karst Conduit", "Receiving Arm", "Capture (eta)", "Capital Cost (AUD M)"],
                    ["Cinder-North Diversion", "CND", "Cinder Quarry-Mill", "Cinder -> North", "North", f"{p['Cinder-North Diversion']['eta']:.2f}", f"{p['Cinder-North Diversion']['cost_aud_m']:.2f}"],
                    ["Gorse-East Wetland", "GEW", "Gorse Horticulture", "Gorse -> East", "East", f"{p['Gorse-East Wetland']['eta']:.2f}", f"{p['Gorse-East Wetland']['cost_aud_m']:.2f}"],
                    ["Gorse-South Bioreactor", "GSB", "Gorse Horticulture", "Gorse -> South", "South", f"{p['Gorse-South Bioreactor']['eta']:.2f}", f"{p['Gorse-South Bioreactor']['cost_aud_m']:.2f}"],
                    ["Kestrel-North Interceptor", "KNI", "Kestrel Pastoral", "Kestrel -> North", "North", f"{p['Kestrel-North Interceptor']['eta']:.2f}", f"{p['Kestrel-North Interceptor']['cost_aud_m']:.2f}"],
                ],
                [108, 36, 86, 78, 52, 58, 72],
                st,
            ),
        ]),
        Spacer(1, 8),

        Paragraph("2. Engineering Scope Summaries", st["h1"]),
        Paragraph(
            "<b>Cinder-North Diversion (CND):</b> Closed-pipe flocculation and settling basin treating Cinder Quarry-Mill "
            "process runoff along the northern karst recharge pathway discharging into North Arm. Fixed turnkey tender "
            "price AUD 3.60M utilizing existing quarry holding ponds; guaranteed 45% sector DRP capture fraction.",
            st["body"],
        ),
        Paragraph(
            "<b>Gorse-East Wetland (GEW):</b> Constructed multi-cell surface-flow treatment wetland and sediment forebay "
            "positioned on the eastern Gorse Horticulture discharge corridor feeding the East Arm spring system. Fixed "
            "turnkey tender price AUD 20.80M reflecting extensive land acquisition and embankment earthworks; guaranteed "
            "42% sector DRP capture fraction.",
            st["body"],
        ),
        Paragraph(
            "<b>Gorse-South Bioreactor (GSB):</b> Woodchip-iron-oxide denitrification and phosphorus adsorption bioreactor "
            "trench intercepting Gorse Horticulture subsurface drainage routed toward the South Arm karst spring. Fixed "
            "turnkey tender price AUD 6.40M; guaranteed 44% sector DRP capture fraction across normal-flow conditions.",
            st["body"],
        ),
        Paragraph(
            "<b>Kestrel-North Interceptor (KNI):</b> Rip-rap interceptor swale, lime-dosing weir, and subsurface tile "
            "drain collector across Kestrel Pastoral recharge flats feeding the North Arm karst conduit. Fixed turnkey "
            "tender price AUD 8.20M; guaranteed 40% sector DRP capture fraction.",
            st["body"],
        ),

        Paragraph("3. Required Ministerial Filing Deliverables", st["h1"]),
        Paragraph(
            "The FY2027/28 Board submission package comprises two outputs prepared from the Authority's basin monitoring "
            "archives: (1) a ranked proposal table saved as tallowmere_abatement_ranking_fy27.csv containing all four "
            "proposals ordered from highest to lowest compliance-zone DRP abatement yield per AUD million alongside each "
            "proposal's estimated sector load, capture fraction, subsurface conduit delivery share, receiving lake-arm "
            "sensitivity, capital cost, and abatement yield; and (2) an evaluation workbook saved as "
            "tallowmere_phosphorus_evaluation_fy27.xlsx presenting the executive ranking summary, sector geochemistry "
            "attribution, subsurface karst conduit routing, receiving lake-arm sensitivity estimates, and methodology notes.",
            st["body"],
        ),
    ]

    officepdf.build(
        path=path,
        story=story,
        title="FY2027/28 Capital Remediation Shortlist & Tender Schedule (TBA-CAP-2026-11)",
        author="Alicia Boone",
        subject="FY2027/28 Lake Tallowmere Remediation Proposal Tender Terms",
        footer="Tallowmere Basin Authority | Tender Schedule TBA-CAP-2026-11",
        created=dt.datetime(2026, 5, 19, 2, 11, 0, tzinfo=dt.timezone.utc),
        modified=dt.datetime(2026, 5, 19, 6, 44, 0, tzinfo=dt.timezone.utc),
        header="Tallowmere Basin Authority | Capital Procurement Schedule",
        page_of=True,
    )
    return path


def build_docs(target_dir):
    os.makedirs(target_dir, exist_ok=True)
    return [
        build_directive_pdf(target_dir),
        build_tender_pdf(target_dir),
    ]
