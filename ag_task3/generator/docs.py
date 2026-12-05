"""Export the three PDF documents in ag_task3/target/ via LibreOffice Writer (officepdf.build):
1. osph_surveillance_standard_2027.pdf - Governing Standard OSPH-SURV-2027 (clean 1-page typography,
   pins exact incidence identity, 1.65 IU/mL reference cutoff, top-14-day peak wastewater definition,
   copies/mL normalization, population weights, intervention tiers, and cross-specification band definition;
   zero raw LaTeX/ASCII math and zero econometric estimator hints).
2. osph_winter_preparedness_brief_2027.pdf - Regional surveillance governance & input context brief.
3. immunization_clinic_schedule_2026.pdf - Unlabelled public-health distractor (distinct author Maddison Russell).
"""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import officepdf as O  # noqa: E402
import pack as PK  # noqa: E402

NZDT = dt.timezone(dt.timedelta(hours=13))
FILES = {
    "standard": "osph_surveillance_standard_2027.pdf",
    "brief": "osph_winter_preparedness_brief_2027.pdf",
    "immun": "immunization_clinic_schedule_2026.pdf",
}


def _styles(compact=False):
    ss = getSampleStyleSheet()
    if compact:
        body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=8.5, leading=10.8, spaceAfter=3.0)
        h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=11.4, leading=14.0, spaceAfter=2.2)
        h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=9.2, leading=11.6,
                            spaceBefore=4.8, spaceAfter=1.8, keepWithNext=1)
        cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.1, leading=9.8)
        hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.1, leading=9.8)
    else:
        body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.5, leading=13.0, spaceAfter=5)
        h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=12.6, leading=15.8, spaceAfter=4)
        h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.2, leading=13.4,
                            spaceBefore=8, spaceAfter=3, keepWithNext=1)
        cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.6, leading=10.6)
        hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.6, leading=10.6)
    return body, h1, h2, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if r_i == 0 else cell) for c in r] for r_i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA0AB")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def _write_standard(out_dir):
    body, h1, h2, cell, hdr = _styles(compact=True)
    story = [
        Paragraph("OTAGO &amp; SOUTHLAND PUBLIC HEALTH DIRECTORATE | SURVEILLANCE GOVERNANCE", h2),
        Paragraph("Surveillance Standard OSPH-SURV-2027: Peak Winter Respiratory Incidence &amp; Intervention Tiers", h1),
        Paragraph("Document Ref: OSPH-SURV-2027-01 | Issued: 11 December 2026 | As-Of Date: 1 February 2027", body),
        Spacer(1, 2),
        Paragraph("1. Scope and Catchment Coverage", h2),
        Paragraph(
            "1.1 This standard governs the annual Winter 2027 Peak True Incident Respiratory Infection Rate "
            "projection and intervention tier assignment across all seven Otago and Southland catchments: "
            "DUNE-01, INVE-02, QUEE-03, OAMA-04, CLUT-05, GORE-06, and FIOR-07.", body),
        Paragraph(
            "1.2 Projections calibrate strictly from the 180-day 2026 respiratory surveillance season "
            "(1 April 2026 through 27 September 2026) and evaluate against the 2027 catchment outlook "
            "parameters filed in winter_surveillance_outlook_2027.xlsx.", body),
        Paragraph("2. Three-Stream Community Incidence Identity", h2),
        Paragraph(
            "2.0 For each catchment, Peak Winter 2027 True Incident Respiratory Infection Rate (cases per 100,000 "
            "residents per week) equals the sum of three distinct streams: Projected Clinical Incidence plus "
            "Projected Subclinical Wastewater Incidence plus Projected Unreported Community Serology Incidence. "
            "Regional mean values for each stream and for total regional incidence are fixed population-weighted "
            "averages across the seven catchments using resident populations in winter_surveillance_outlook_2027.xlsx. "
            "Total Regional Weekly Community Cases equals the sum across all seven catchments of catchment peak "
            "incidence multiplied by resident population in hundreds of thousands.", body),
        Paragraph(
            "2.1 Clinical Incidence Stream: Equals catchment true symptomatic clinical infection prevalence "
            "reconstructed from the 2026 multi-platform clinical swab register and tripartite paired swab panel, "
            "multiplied by the catchment's 2027 projected weekly swab presentation rate.", body),
        Paragraph(
            "2.2 Subclinical Wastewater Incidence Stream: All municipal wastewater viral RNA readings must be "
            "normalized to copies/mL (dividing copies/L laboratory exports by 1,000). Under the Southern Network "
            "conversion (1.0 incident viral copy-equivalent per mL per day = 1.0 subclinical case per 100,000 "
            "residents), each catchment's 2027 peak subclinical incidence equals the arithmetic mean of its top 14 "
            "daily reconstructed incident shedding days multiplied by its 2027 winter wastewater multiplier.", body),
        Paragraph(
            "2.3 Unreported Community Serology Stream: Equals the share of each catchment's 2026 Dried-Blood-Spot "
            "(DBS) IgG community survey specimens whose National-Reference-equivalent titer equals or exceeds "
            "1.65 IU/mL, multiplied by the catchment's 2027 serology scaling factor.", body),
        Paragraph("3. Register Conformance and Quality Filters", h2),
        Paragraph(
            "3.1 Legacy District Health Board codes (OT-01 through SL-07) must be mapped to canonical catchment "
            "codes via catchment_code_crosswalk.csv. Where preliminary INTERIM assay batch amendments appear "
            "alongside FINAL entries in clinical swab or serology files, only FINAL records enter analysis.", body),
        Paragraph("4. Winter 2027 Intervention Tiers and Reporting", h2),
        KeepTogether([
            Paragraph("4.1 Each catchment is assigned independently using inclusive lower thresholds:", body),
            _grid([
                ["Intervention Tier", "Peak Winter 2027 Incidence", "Directorate Preparedness Action"],
                ["Outbreak Alert", "95.0 or more cases / 100k", "Activate regional surge clinics, antiviral pre-positioning & daily reporting"],
                ["Elevated Watch", "60.0 to under 95.0 cases / 100k", "Expand sentinel laboratory hours & twice-weekly surveillance reviews"],
                ["Baseline", "Under 60.0 cases / 100k", "Maintain standard routine winter surveillance monitoring"],
            ], [38, 44, 88], cell, hdr),
        ]),
        Spacer(1, 2),
        Paragraph(
            "5.1 Uncertainty ranges filed in the surveillance workbook and preparedness briefing represent the "
            "cross-specification estimation sensitivity envelope across defensible diagnostic, wastewater, and "
            "serology calibration specifications. Outbreak Alert Group Mean Incidence equals the unweighted "
            "arithmetic mean across all catchments classified into Outbreak Alert.", body),
        Paragraph(
            "Issued by: " + PK.PEOPLE["director"] + ", Director of Public Health Surveillance, and " +
            PK.PEOPLE["biostat"] + ", Chief Biostatistician, " + PK.ORG + ".", body),
    ]
    O.build(
        os.path.join(out_dir, FILES["standard"]),
        story,
        title="Surveillance Standard OSPH-SURV-2027",
        author=PK.PEOPLE["director"],
        subject="Winter 2027 Respiratory Surveillance and Intervention Tier Classification Standard",
        created=dt.datetime(2026, 12, 9, 10, 15, 0, tzinfo=NZDT),
        modified=dt.datetime(2026, 12, 11, 15, 42, 18, tzinfo=NZDT),
        header="Otago & Southland Public Health Directorate | Standard OSPH-SURV-2027",
        footer="OSPH-SURV-2027-01 | Regional Respiratory Surveillance Standard",
        producer="LibreOffice 24.2",
    )


def _write_brief(out_dir):
    body, h1, h2, cell, hdr = _styles(compact=False)
    story = [
        Paragraph("OTAGO &amp; SOUTHLAND PUBLIC HEALTH DIRECTORATE | WINTER PREPAREDNESS OFFICE", h2),
        Paragraph("Southern Region Winter 2027 Respiratory Surveillance Infrastructure &amp; Filing Brief", h1),
        Paragraph("Prepared by: " + PK.PEOPLE["epi"] + " &amp; " + PK.PEOPLE["ww"] + " | Date: 25 January 2027", body),
        Spacer(1, 6),
        Paragraph("1. Regional Surveillance Mandate", h2),
        Paragraph(
            "Ahead of the 2027 southern-hemisphere winter respiratory season, the Directorate classifies each of "
            "the seven Otago and Southland catchments under Standard OSPH-SURV-2027 so regional surge clinic "
            "budgets, sentinel lab staffing, and antiviral stocks are positioned before May.", body),
        Paragraph("2. Catchment Network &amp; Regional Laboratory Assignments", h2),
        KeepTogether([
            _grid([
                ["Catchment ID", "Territory", "Wastewater Plant", "Serology Lab"],
                ["DUNE-01", "Dunedin Metropolitan &amp; Peninsula", "WWTP-TAHUNA", "LAB_NORTH"],
                ["INVE-02", "Invercargill &amp; Bluff Basin", "WWTP-CLIFTON", "LAB_SOUTH"],
                ["QUEE-03", "Queenstown-Lakes &amp; Wakatipu", "WWTP-SHOTOVER", "LAB_NORTH"],
                ["OAMA-04", "Waitaki &amp; Oamaru Coastal", "WWTP-OAMARU", "LAB_ALPINE"],
                ["CLUT-05", "Clutha &amp; Balclutha Valley", "WWTP-BALCLUTHA", "LAB_ALPINE"],
                ["GORE-06", "Gore &amp; Eastern Southland", "WWTP-MATAURA", "LAB_ALPINE"],
                ["FIOR-07", "Fiordland &amp; Western Southland", "WWTP-TEANAU", "LAB_SOUTH"],
            ], [24, 62, 46, 38], cell, hdr),
        ]),
        Spacer(1, 6),
        Paragraph("3. 2026 Surveillance Data Feeds Included in the Archive", h2),
        Paragraph(
            "The Directorate's 2026 surveillance archive integrates four operational systems: community clinic "
            "respiratory swabs run across regional diagnostic platforms (together with the annual tripartite paired "
            "swab quality-assurance panel), daily municipal wastewater viral RNA and treatment-plant inflow gauges, "
            "and community Dried-Blood-Spot (DBS) IgG serology surveys processed across three regional laboratories "
            "(accompanied by the three-round blinded inter-laboratory External Quality Assessment transfer aliquots).", body),
        Paragraph(
            "Deliverables under this brief consist of the reconciled Winter 2027 surveillance model workbook and "
            "the executive preparedness briefing deck for the Directorate's February 2027 Board meeting.", body),
        Paragraph("Operational contacts: " + PK.PEOPLE["virology"] + " (Clinical Virology), " +
                  PK.PEOPLE["ww"] + " (Municipal Wastewater Monitoring).", body),
    ]
    O.build(
        os.path.join(out_dir, FILES["brief"]),
        story,
        title="Southern Region Winter 2027 Preparedness Brief",
        author=PK.PEOPLE["epi"],
        subject="Otago and Southland Respiratory Surveillance Archive Overview",
        created=dt.datetime(2027, 1, 21, 9, 40, 0, tzinfo=NZDT),
        modified=dt.datetime(2027, 1, 25, 16, 12, 44, tzinfo=NZDT),
        header="Otago & Southland Public Health Directorate | Preparedness Brief",
        footer="OSPH-PREP-2027-02 | Winter Respiratory Preparedness",
        producer="LibreOffice 24.2",
    )


def _write_immun(out_dir):
    body, h1, h2, cell, hdr = _styles(compact=False)
    story = [
        Paragraph("OTAGO &amp; SOUTHLAND PUBLIC HEALTH DIRECTORATE | IMMUNIZATION SERVICES", h2),
        Paragraph("2026 Community Mobile Immunization Clinic Operating Calendar", h1),
        Paragraph("Ref: OSPH-IMM-2026-08 | Compiled: 15 January 2027 | Contact: " + PK.PEOPLE["immun"], body),
        Spacer(1, 6),
        Paragraph("1. Routine Childhood &amp; Adult Outreach Sessions", h2),
        Paragraph(
            "During 2026, regional immunization outreach teams operated fixed and mobile vaccination vans across "
            "Otago and Southland community halls, rural libraries, and agricultural shows to deliver routine "
            "scheduled childhood immunizations, tetanus boosters, and seasonal influenza clinics.", body),
        _grid([
            ["Catchment ID", "Outreach Vans", "Clinic Sessions (2026)", "Doses Administered"],
            ["DUNE-01", "3", "218", "14,820"],
            ["INVE-02", "2", "142", "8,940"],
            ["QUEE-03", "2", "116", "6,310"],
            ["OAMA-04", "1", "74", "3,890"],
            ["CLUT-05", "1", "68", "3,120"],
            ["GORE-06", "1", "62", "2,740"],
            ["FIOR-07", "1", "48", "1,860"],
        ], [32, 34, 52, 52], cell, hdr),
    ]
    O.build(
        os.path.join(out_dir, FILES["immun"]),
        story,
        title="2026 Community Immunization Clinic Operating Calendar",
        author=PK.PEOPLE["immun"],
        subject="Otago and Southland Outreach Immunization Summary",
        created=dt.datetime(2027, 1, 13, 11, 20, 0, tzinfo=NZDT),
        modified=dt.datetime(2027, 1, 15, 14, 5, 11, tzinfo=NZDT),
        header="Otago & Southland Public Health Directorate | Immunization Services",
        footer="OSPH-IMM-2026-08 | Routine Outreach Immunization",
        producer="LibreOffice 24.2",
    )


def write_all(out_dir):
    _write_standard(out_dir)
    _write_brief(out_dir)
    _write_immun(out_dir)
