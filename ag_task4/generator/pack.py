#!/usr/bin/env python3
"""ag_task4/generator/pack.py -- Unified Basel-Nordwestschweiz Operational Pack Builder (v6).

Generates 15 realistic operational files across 8 formats (pdf, docx, eml, csv, tsv, sqlite,
xlsx, json) under <out>/target/ from ONE coupled Basel-Nordwestschweiz operational universe
(`core.build_basel_universe`), applies distinct Swiss business-hour mtimes <= 2026-11-30,
and cuts <out>/target.zip via `postprocess.zip_folder(..., zone="Europe/Zurich")`.
"""
import csv
import datetime as dt
import json
import math
import os
import sqlite3
import sys
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

AS_OF = "2026-11-30"
ORG = "Nordwestschweizer Verkehrs- und Raumplanungsdirektion"
WALK_SPEED_M_PER_MIN = 75.0  # Swiss VSS SN 640 070 standard urban walk speed (4.5 km/h)

# Authentic Basel / Nordwestschweiz municipality labels (including genuine umlaut vs ASCII Layer-1 mess)
ZONE_META = {
    "Birstal_Inner":     ("Z01", "Muenchenstein / Muttenz",       "Münchenstein / Muttenz",       "BL", "Birstal",     False),
    "Birstal_Outer":     ("Z02", "Arlesheim / Reinach",           "Arlesheim / Reinach",           "BL", "Birstal",     False),
    "Rheinfelden_Inner": ("Z03", "Pratteln / Augst",              "Pratteln / Augst",              "BL", "Rheinfelden", False),
    "Rheinfelden_Outer": ("Z04", "Rheinfelden / Moehlin (DE/AG)", "Rheinfelden / Möhlin (DE/AG)",  "AG", "Rheinfelden", True),
    "Laufental_Inner":   ("Z05", "Dornach / Aesch",               "Dornach / Aesch",               "SO", "Laufental",   False),
    "Laufental_Outer":   ("Z06", "Laufen / Zwingen",              "Laufen / Zwingen",              "BL", "Laufental",   False),
    "Wiesental_Inner":   ("Z07", "Riehen / Bettingen",            "Riehen / Bettingen",            "BS", "Wiesental",   False),
    "Wiesental_Outer":   ("Z08", "Loerrach / Weil am Rhein (DE)", "Lörrach / Weil am Rhein (DE)",  "DE", "Wiesental",   True),
    "Ergolz_Inner":      ("Z09", "Frenkendorf / Fuellinsdorf",    "Frenkendorf / Füllinsdorf",     "BL", "Ergolz",      False),
    "Ergolz_Outer":      ("Z10", "Liestal / Sissach",             "Liestal / Sissach",             "BL", "Ergolz",      False),
    "Leimental_Inner":   ("Z11", "Binningen / Bottmingen",        "Binningen / Bottmingen",        "BL", "Leimental",   False),
    "Leimental_Outer":   ("Z12", "Oberwil / Therwil / Leymen",    "Oberwil / Therwil / Leymen",    "BL", "Leimental",   True),
}

DEST_META = {
    "Grossbasel_SBB":          ("D01", "Grossbasel SBB / Aeschen",    "CENTRAL_CORE", "BS"),
    "St_Johann_Pharma":        ("D02", "St. Johann / Volta Campus",   "CENTRAL_CORE", "BS"),
    "Kleinbasel_Klybeck":      ("D03", "Kleinbasel / Klybeck",        "CENTRAL_CORE", "BS"),
    "Dreispitz_Muttenz":       ("D04", "Dreispitz / Muttenz Nord",    "OUTER_RING",   "BL"),
    "Pratteln_Schweizerhalle": ("D05", "Pratteln / Schweizerhalle",   "OUTER_RING",   "BL"),
    "Riehen_Nord":             ("D06", "Riehen Nord / Grenzpark",     "OUTER_RING",   "BS"),
}

CORRIDOR_LINES = {
    "Birstal":     ("S3",  "Bus 60/63", "Muttenz_SBB",       "SBB_BS_Core"),
    "Rheinfelden": ("S1",  "Bus 81/84", "Pratteln_SBB",      "SBB_BS_Core"),
    "Laufental":   ("S3",  "Bus 64/65", "Dornach_Arlesheim", "SBB_BS_Core"),
    "Wiesental":   ("S6",  "Bus 32/34", "Basel_Bad_Bf",      "Klybeck_Core"),
    "Ergolz":      ("S3",  "Bus 70/78", "Liestal_Muttenz",   "SBB_BS_Core"),
    "Leimental":   ("Tram 10", "Bus 59/61", "Basel_SBB_West","Aeschen_Core"),
}

CORRIDOR_NB_NAMES = {
    "Birstal":     ["Muenchenstein_Gartenstadt", "Muttenz_Freidorf", "Muttenz_Kriegacker", "Arlesheim_Dom", "Reinach_Surbaum", "Muttenz_Rothaus"],
    "Rheinfelden": ["Pratteln_Laengistrasse", "Augst_Roemerstadt", "Kaiseraugst_Liebruti", "Rheinfelden_Balken", "Moehlin_Riburg", "Pratteln_Rankacker"],
    "Laufental":   ["Dornach_Brugg", "Aesch_Neumatt", "Pfeffingen_Tal", "Grellingen_Dorf", "Zwingen_Schloss", "Laufen_Stedtli"],
    "Wiesental":   ["Riehen_Niederholz", "Riehen_Grenzacherweg", "Bettingen_Dorf", "Loerrach_Stetten", "Loerrach_Tumringen", "Weil_Otterbach"],
    "Ergolz":      ["Frenkendorf_Niederdorf", "Fuellinsdorf_Schoenthal", "Liestal_Altmarkt", "Liestal_Sichtern", "Lausen_Furlen", "Sissach_Boesch"],
    "Leimental":   ["Binningen_Kronenplatz", "Bottmingen_Schloss", "Oberwil_Zentrum", "Therwil_Bahnhof", "Ettingen_Mitte", "Biel_Benken_Nord"],
}

# Authentic Swiss LV95 base coordinates (Easting, Northing in meters) per corridor hub
CORRIDOR_LV95_BASE = {
    "Birstal":     (2615200.0, 1263800.0),
    "Rheinfelden": (2619600.0, 1263200.0),
    "Laufental":   (2612800.0, 1258400.0),
    "Wiesental":   (2612400.0, 1268900.0),
    "Ergolz":      (2622100.0, 1259400.0),
    "Leimental":   (2608900.0, 1264100.0),
}

SCREENLINE_LINES = {
    "S1_Birs_South_Cordon":      [("S3", "Birstal"), ("Tram 11", "Birstal"), ("S3", "Laufental"), ("Bus 64", "Laufental")],
    "S2_Muttenz_Rail_Throat":    [("S3", "Birstal"), ("S3", "Laufental"), ("S3", "Ergolz"), ("IR37", "Ergolz")],
    "S3_Wettstein_Rhine_Bridge": [("S1", "Rheinfelden"), ("Tram 2", "Rheinfelden"), ("S3", "Ergolz"), ("Bus 81", "Rheinfelden")],
    "S4_Dorenbach_Viaduct":      [("Tram 10", "Leimental"), ("Tram 17", "Leimental"), ("Bus 37", "Birstal")],
    "S5_Wiese_Rhine_Cordon":     [("S6", "Wiesental"), ("Tram 6", "Wiesental"), ("Bus 34", "Wiesental")],
    "S6_St_Johann_Rhine_Gate":   [("S1", "Rheinfelden"), ("Tram 1", "Rheinfelden"), ("Tram 11", "Birstal")],
}

SWISS_HOLDING_ROOTS = [
    "Helvetia Immobilien", "Rheinblick Liegenschaften", "Basler Grundbesitz", "Jura Quartierentwicklung",
    "Birstal Werkareal", "Dreilaender Projektbau", "Nordwestschweiz Areal", "Aargau Wohnbau",
    "St. Alban Kapital", "Rheinhafen Invest", "Solothurn Bestand", "Sissach Gewerbepark",
    "Muttenz Polyfeld", "Alpenvorland Real Estate", "Oberrhein Grundstueck", "Vogesenblick Anlage",
    "Sundgau Objekt", "Klybeck Stadtbau", "Wiese Quartier", "Dornach Areal",
    "Pratteln Logistikpark", "Liestal Wohnpark", "Gundeldingen Bestand", "Kleinbasel Treuhand",
]

SWISS_LEGAL_FORMS = ["AG", "GmbH", "Immobilien AG", "Holding AG"]
SWISS_CANTONS = ["BS", "BL", "AG", "SO"]


def _largest_remainder_int(vec, target_sum):
    raw = vec * (float(target_sum) / float(np.sum(vec)))
    fl = np.floor(raw).astype(int)
    rem = int(target_sum) - int(np.sum(fl))
    if rem > 0:
        idx = np.argsort(-(raw - fl))[:rem]
        fl[idx] += 1
    elif rem < 0:
        idx = np.argsort(raw - fl)[:(-rem)]
        fl[idx] -= 1
    return fl


def _generate_214_weekdays_2026():
    """Generate 214 authentic 2026 Basel operating weekdays (Jan 5 to Nov 27, 2026)."""
    holidays = {
        "2026-01-01", "2026-01-02",
        "2026-02-23", "2026-02-25",  # Basler Fasnacht Mon/Wed
        "2026-04-03", "2026-04-06",  # Good Friday / Easter Monday
        "2026-05-01", "2026-05-14", "2026-05-25",  # May Day / Ascension / Whit Monday
        "2026-08-01",  # Swiss National Day
        "2026-01-19", "2026-02-11", "2026-11-12",  # 3 winter/storm disruption days
    }
    dates = []
    cur = dt.date(2026, 1, 5)
    end = dt.date(2026, 11, 20)
    while cur <= end:
        iso = cur.isoformat()
        in_summer = dt.date(2026, 7, 20) <= cur <= dt.date(2026, 7, 27)
        if cur.weekday() < 5 and iso not in holidays and not in_summer:
            dates.append(iso)
        cur += dt.timedelta(days=1)
    assert len(dates) == 214, f"got {len(dates)} dates"
    return dates


def _write_council_pdf(path):
    """Build nvrd_council_appropriation_minutes_2026_11.pdf via LibreOffice Writer (officepdf.build)."""
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=13, leading=16, spaceAfter=6)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=10.5, leading=13, spaceBefore=8, spaceAfter=3)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=9.2, leading=12.5, spaceAfter=5)
    small = ParagraphStyle("Small", parent=styles["Normal"], fontSize=8.5, leading=11.0, spaceAfter=4)

    story = [
        Paragraph("Nordwestschweizer Verkehrs- und Raumplanungsdirektion (NVRD)", h1),
        Paragraph(
            "Inter-Cantonal Appropriation Committee Minutes -- Resolution NVRD-RES-2026-11 "
            "(Basel-Stadt / Basel-Landschaft / Aargau / Solothurn)",
            small,
        ),
        Paragraph(
            "Meeting Date: 18 November 2026 | Location: Spiegelhof, Basel | Valuation Base: Real 2026 CHF as of 30 November 2026<br/>"
            "Chair: Beat Hofstetter (Director of Regional Mobility, BS) | Co-Signatory: Urs Kaufmann (Cantonal Finance Lead, BL)",
            small,
        ),
        Spacer(1, 4),
        Paragraph("1. Scope of the 2027-2030 Corridor Mobility Hub Appropriation", h2),
        Paragraph(
            "Under the fifth-generation Nordwestschweizer Agglomerationsprogramm, the Directorate is preparing capital "
            "phasing recommendations for six radial metropolitan commuter corridors serving Basel: Birstal, Rheinfelden, "
            "Laufental, Wiesental, Ergolz, and Leimental. Each corridor package combines feeder line-haul upgrades, "
            "interchange hub works, and station-area densification zoning within an 800-meter Verdichtungszone. "
            "This resolution records the binding economic appraisal definitions, land-value co-financing terms, and "
            "multi-phase net public capital ceilings adopted by the four cantonal delegations for the 2027-2030 cycle.",
            body,
        ),
        Paragraph("2. Binding Appraisal Definitions and Statutory Parameters", h2),
        Paragraph(
            "<b>Section 2.1 Commuter Demand Base and Door-to-Door Travel-Time Benefits (VSS SN 641 820).</b> "
            "Corridor peak commuter demand N_c is defined strictly as unique 2026 weekday morning-peak commuter origins "
            "traveling from each corridor's two municipal origin zones (including cross-border commuter inflows recorded "
            "at cantonal border gates) to the three Central Basel Core employment districts (Grossbasel_SBB, "
            "St_Johann_Pharma, and Kleinbasel_Klybeck). Commuters terminating in outer-ring employment zones "
            "(Dreispitz_Muttenz, Pratteln_Schweizerhalle, and Riehen_Nord) are excluded from the Central Core corridor "
            "benefit base. Reconciled 2026 corridor commuter flows must be simultaneously consistent with the 2020 "
            "federal commuter origin-destination baseline, 2026 cantonal resident worker totals, 2026 workplace job "
            "totals, and observed 2026 weekday morning-peak Rhine/Birs transit screenline counts.",
            body,
        ),
        Paragraph(
            "Per-commuter peak travel-time saving dT_c (minutes per trip) measures the expected reduction in complete "
            "scheduled door-to-door morning-peak journey time (uniform commuter departures across 07:00 to 08:30 on "
            "core operating weekdays) combining pedestrian neighborhood access, scheduled transit legs, hub interchange "
            "walk, and Central Basel Core egress across each corridor's published neighborhood catchment weights and "
            "direct-versus-transfer service split. Annual travel-time benefits are valued across 500 peak commuter "
            "legs per year (250 operating workdays times 2 daily peak legs, inbound morning and outbound evening) at "
            "the Swiss VSS SN 641 820 commuter Value of Travel Time of CHF 36.00 per hour: "
            "Annual_Time_Benefit_MCHF = (N_c * dT_c * 500 * 36.0) / 60,000,000.",
            body,
        ),
        Paragraph(
            "<b>Section 2.2 Public Discounting and Net Present Value (Federal ARE Standard).</b> "
            "Annual net operating benefit equals Annual_Time_Benefit_MCHF minus annual incremental operating and "
            "maintenance expenditure O_c (MCHF/yr). Present Value of Net Benefits (PV_Net_c) is discounted at the "
            "federal ARE real public discount rate of 3.0% per annum over a 25-year operating horizon on an "
            "end-of-year convention (annuity factor AF_25_3pct = 17.41315): "
            "PV_Net_c = 17.41315 * (Annual_Time_Benefit_MCHF - O_c). "
            "For multi-phase sequencing, deferring a corridor by two years from Phase 1 (2027-2028) to Phase 2 "
            "(2029-2030) discounts its Net Present Value by the two-year real discount factor 1 / (1.03)^2 = 0.94260.",
            body,
        ),
        Paragraph(
            "<b>Section 2.3 Station-Area Land-Value Capture Co-Financing (RPG Art. 5 Mehrwertabgabe).</b> "
            "Under cantonal spatial-planning legislation implementing Article 5 of the Federal Spatial Planning Act "
            "(RPG), qualifying private station-area redevelopment within each hub's 800-meter Verdichtungszone "
            "remits a statutory land-value capture levy of CHF 320 per square meter of net new gross floor area "
            "(maximum zoned gross floor area minus existing gross floor area, where maximum zoned floor area equals "
            "parcel land area times the zoned maximum floor-area ratio). Eligibility for 2027-2030 redevelopment "
            "projections is restricted strictly to non-heritage under-utilized parcels whose existing gross floor "
            "area is strictly below 60% of zoned maximum gross floor area. Under cantonal RPG Art. 5 appropriation "
            "accounting, expected co-financing F_c (MCHF) for each 2027-2030 hub project credits the full "
            "post-rezoning buildout redevelopment cycle (matching the full eight-year 2016-2024 historical "
            "Agglomerationsprogramm hub buildout window directly, without pro-rata annual truncation to a four-year "
            "cash-receipt slice) as an upfront statutory funding credit against gross capital outlay. Accordingly, "
            "F_c equals the expected sum of full-cycle redeveloped unused BGF across eligible candidate parcels "
            "multiplied by CHF 320/m^2 divided by 1,000,000, and directly reduces net public capital outlay: "
            "K_net_c = K_gross_c - F_c.",
            body,
        ),
        Paragraph("3. Viability Hurdle and Binding Two-Phase Capital Ceilings", h2),
        Paragraph(
            "<b>Section 3.1 Federal Viability Floor and Capital Sequencing Rule.</b> "
            "For each corridor c, Public Benefit-Cost Ratio is BCR_c = PV_Net_c / K_net_c and Net Present Value "
            "is NPV_c = PV_Net_c - K_net_c. Only corridors achieving BCR_c &gt;= 1.35 qualify for 2027-2030 funding; "
            "corridors with BCR_c &lt; 1.35 are deferred past 2030. Among qualifying corridors (BCR_c &gt;= 1.35), net "
            "public capital expenditure is strictly capped at CHF 432.0M in Phase 1 (2027-2028) and CHF 432.0M in "
            "Phase 2 (2029-2030). The Committee adopts the feasible Phase 1 / Phase 2 / Deferral schedule that "
            "maximizes total discounted program Net Present Value: "
            "Program_NPV = sum_{c in Phase 1} NPV_c + 0.94260 * sum_{c in Phase 2} NPV_c, "
            "subject to sum_{c in Phase 1} K_net_c &lt;= CHF 432.0M and sum_{c in Phase 2} K_net_c &lt;= CHF 432.0M.",
            body,
        ),
        Spacer(1, 4),
        KeepTogether(Table([
            ["Statutory Parameter", "Adopted Value", "Legal / Technical Basis"],
            ["Annual peak commuter legs per daily commuter", "500 legs/yr (250 days x 2)", "VSS SN 641 820"],
            ["Commuter Value of Travel Time (VOT)", "CHF 36.00 / hour", "VSS SN 641 820 (2026 CHF)"],
            ["Real discount rate / operating horizon", "3.0% / yr over 25 years (AF 17.41315)", "Federal ARE Standard"],
            ["Phase 2 (2-year) NPV deferral factor", "0.94260 (1 / 1.03^2)", "NVRD Resolution Sec 2.2"],
            ["Station-area Mehrwertabgabe levy", "CHF 320 / m^2 net new BGF (full buildout cycle)", "RPG Art. 5 / NVRD Sec 2.3"],
            ["Eligible redevelopment parcel screen", "Non-heritage; existing BGF < 60% max", "NVRD Resolution Sec 2.3"],
            ["Federal viability hurdle (BCR floor)", "BCR >= 1.35 (else Defer post-2030)", "Federal ARE Standard"],
            ["Binding net public capex ceilings", "Phase 1 <= CHF 432.0M; Phase 2 <= CHF 432.0M", "NVRD Resolution Sec 3.1"],
        ])),
        Spacer(1, 6),
        Paragraph(
            "Certified and entered into the NVRD Secretariat protocol archive on 18 November 2026. "
            "Signed: Beat Hofstetter (BS), Urs Kaufmann (BL).",
            small,
        ),
    ]

    # Ensure zero em-dashes in story (use plain ASCII double hyphen if any)
    officepdf.build(
        path,
        story,
        title="NVRD Appropriation Committee Minutes NVRD-RES-2026-11",
        author="Beat Hofstetter",
        subject="2027-2030 Corridor Mobility Hub Capital Phasing Parameters",
        footer="Nordwestschweizer Verkehrs- und Raumplanungsdirektion | NVRD-RES-2026-11",
        created=dt.datetime(2026, 11, 18, 16, 12, 0, tzinfo=dt.timezone.utc),
        modified=dt.datetime(2026, 11, 19, 8, 44, 0, tzinfo=dt.timezone.utc),
    )


def _write_engineering_docx(path):
    """Build basel_corridor_engineering_dossier.docx via python-docx + postprocess.normalize_docx."""
    doc = Document()
    doc.styles["Normal"].font.name = "Times New Roman"
    doc.styles["Normal"].font.size = Pt(10.5)
    h = doc.add_heading("Nordwestschweizer Verkehrs- und Raumplanungsdirektion", level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT

    p_meta = doc.add_paragraph()
    p_meta.add_run("Technical Engineering Dossier: 2027-2030 Basel Corridor Mobility Hub Packages\n").bold = True
    p_meta.add_run(
        "Document Ref: NVRD-ENG-2026-041 | Issue Date: 12 November 2026 | Valuation Base: Real 2026 CHF\n"
        "Prepared by: Monika Frei (Chief Transit Infrastructure Engineer) and Matthias Studer (Civil Works Lead)"
    )

    doc.add_heading("1. Engineering Cost, Operating Expenditure, and Line-Haul Runtime Summary", level=2)
    doc.add_paragraph(
        "Table 1 summarizes gross capital cost estimates (Class 3 feasibility estimates including rolling-stock "
        "interface allowances and contingencies), annual incremental operating and maintenance expenditures, "
        "scheduled feeder line-haul runtime savings, trunk line headways, and observed corridor direct "
        "single-seat commuter shares for the six candidate corridors evaluated in the 2027-2030 capital program."
    )

    t1 = doc.add_table(rows=1, cols=7)
    hdr1 = ["Corridor", "Interchange Hub", "Gross Capex (MCHF)", "Annual O&M (MCHF/yr)",
            "Feeder Speedup (min)", "Trunk Line & Headway", "Direct Single-Seat Share"]
    for j, col in enumerate(hdr1):
        t1.rows[0].cells[j].text = col
    for c in core.CORRIDORS:
        sp = core.CORRIDOR_SPECS[c]
        tr_line, _, hub, _ = CORRIDOR_LINES[c]
        d_sh = {
            "Birstal": 0.24, "Rheinfelden": 0.26, "Laufental": 0.44,
            "Wiesental": 0.48, "Ergolz": 0.36, "Leimental": 0.34,
        }[c]
        row = t1.add_row().cells
        row[0].text = c
        row[1].text = hub
        row[2].text = f"{sp['k_gross_mchf']:.1f}"
        row[3].text = f"{sp['o_mchf_yr']:.1f}"
        row[4].text = f"{sp['delta_iv_min']:.1f}"
        row[5].text = f"{tr_line} ({int(sp['trunk_headway_min'])} min)"
        row[6].text = f"{100.0 * d_sh:.0f}%"

    doc.add_heading("2. Station Pedestrian Access and Hub Civil-Works Scope", level=2)
    doc.add_paragraph(
        "Basel's radial corridors cross major SBB freight rail tracks, the Birs river, and Rhine bridge approaches. "
        "Table 2 records which corridor capital packages fund new grade-separated pedestrian station underpasses "
        "or footbridges. Where funded, the new pedestrian links are tagged POST_UPGRADE_NEW in the regional "
        "pedestrian street-network database; corridors limited to signal and track speedups retain their existing "
        "2026 pedestrian approaches unchanged. Standard Swiss VSS SN 640 070 urban pedestrian walk speed is "
        "4.5 km/h (75.0 meters per minute)."
    )

    t2 = doc.add_table(rows=1, cols=4)
    hdr2 = ["Corridor", "Hub Civil Scope", "Pedestrian Underpass / Access Upgrade", "Direct Service Access Gain"]
    for j, col in enumerate(hdr2):
        t2.rows[0].cells[j].text = col
    civil_rows = [
        ("Birstal", "Muttenz_SBB track-underpass & feeder plaza", "Included (new hub underpass + stop access links)", "Included via POST_UPGRADE_NEW access links"),
        ("Rheinfelden", "Pratteln_SBB south-side subway & bus deck", "Included (new hub underpass + stop access links)", "Included via POST_UPGRADE_NEW access links"),
        ("Laufental", "Dornach_Arlesheim Birs footbridge & concourse", "Included (new hub underpass + stop access links)", "Included via POST_UPGRADE_NEW access links"),
        ("Wiesental", "Basel_Bad_Bf east-tunnel pedestrian link", "Included (new hub underpass + stop access links)", "Included via POST_UPGRADE_NEW access links"),
        ("Ergolz", "Liestal-Muttenz track signaling speedup only", "Not included (existing 2026 walkways unchanged)", "None (existing 2026 walkways unchanged)"),
        ("Leimental", "Tramway priority & passing loop speedup only", "Not included (existing 2026 walkways unchanged)", "None (existing 2026 walkways unchanged)"),
    ]
    for r in civil_rows:
        cells = t2.add_row().cells
        for j, val in enumerate(r):
            cells[j].text = val

    doc.add_heading("3. Timetable Operating Specification for Upgraded Corridors", level=2)
    doc.add_paragraph(
        "All six corridors operate within the integrated SBB and TNW clock-face timetable during core morning-peak "
        "operating weekdays (07:00 to 08:30 departure window). Under each corridor's upgraded operating plan, outer "
        "neighborhood feeder services retain their published 2026 departure slots and headways while running faster "
        "by the scheduled line-haul reduction delta_iv_min in Table 1, arriving delta_iv_min earlier at the corridor "
        "interchange hub. National SBB S-Bahn trunk departures (S1, S3, S6 on exact :00, :15, :30, :45 clock-face "
        "pulses) and Basel Tram 10 trunk departures (exact :00, :10, :20, :30, :40, :50 pulses) remain anchored to "
        "their published 2026 timetable slots. Single-seat direct riders save delta_iv_min in-vehicle time plus any "
        "station pedestrian access reduction funded in Table 2."
    )

    doc.save(path)
    postprocess.normalize_docx(
        path,
        creator="Monika Frei",
        last_by="Matthias Studer",
        created="2026-11-11T09:18:00Z",
        modified="2026-11-12T14:35:00Z",
        revision=4,
        total_time=94,
        seed="ag_task4_v6_eng_dossier",
        title="Basel Corridor Mobility Hub Engineering Dossier NVRD-ENG-2026-041",
        company=ORG,
    )


def _write_planning_eml(path):
    """Write authentic 2-message RFC-822 operational planning correspondence (.eml)."""
    txt = """From: Doris Baumann <doris.baumann@nvrd-basel.ch>
To: Cornelia Schmid <cornelia.schmid@nvrd-basel.ch>; Beat Hofstetter <beat.hofstetter@nvrd-basel.ch>
Date: Tue, 24 Nov 2026 10:22:14 +0100
Subject: 2026 data close notes for the Agglomerationsprogramm corridor briefing
Message-ID: <20261124102214.db418@nvrd-basel.ch>
MIME-Version: 1.0
Content-Type: text/plain; charset="utf-8"

Beat and Cornelia,

We finished closing the 2026 operational extracts for the November committee package. A few routine
data-hygiene points from cantonal IT and TNW operations as your team pulls everything together:

1. Operating weekday calendar: the 2026 regional screenline archive covers the 214 core operating
weekdays from 5 January through 20 November 2026 (excluding cantonal public holidays, Basler Fasnacht,
the late-July summer timetable week, and three winter weather disruption days). Vehicle APC
exports occasionally contain test runs or duplicate retry packets from depot syncs; those carry
non-OK sensor flags or repeated vehicle run IDs and are normally stripped before daily summation.

2. Municipality spellings and border gates: Basel-Landschaft and federal BFS exports mix UTF-8 umlauts
(Muenchenstein / Loerrach / Moehlin vs standard umlaut spellings) across tables, though the canonical
zone codes Z01 to Z12 match cleanly across all extracts. Cross-border commuter counts entering from
Baden-Wuerttemberg and Alsace are already included in the 2026 origin worker totals.

3. Cadastre and commercial register formatting: Grundbuch owner UIDs include occasional spacing or
punctuation differences relative to the Swiss Handelsregister export (for example CHE-104.221.809 vs
CHE104221809). Note also that historical and candidate hub cadastral sheets carry all parcels inside
each 800-meter perimeter, including listed heritage buildings and already built-out lots.

Best regards,
Doris Baumann
Regional Data and Statistics Coordinator, NVRD Basel

------------------------------------------------------------------------
From: Cornelia Schmid <cornelia.schmid@nvrd-basel.ch>
To: Doris Baumann <doris.baumann@nvrd-basel.ch>; Beat Hofstetter <beat.hofstetter@nvrd-basel.ch>
Date: Fri, 27 Nov 2026 15:08:41 +0100
Subject: Re: 2026 data close notes for the Agglomerationsprogramm corridor briefing
Message-ID: <20261127150841.cs902@nvrd-basel.ch>
MIME-Version: 1.0
Content-Type: text/plain; charset="utf-8"

Thanks Doris. One operational note from the field audit team as well: our 2026 mystery-rider morning
commute timings include a handful of aborted runs caused by signal faults or GPS receiver dropouts,
which are flagged in the audit status column and excluded from normal timetable timing checks.

Please circulate the reconciled briefing summary ahead of next Tuesday's inter-cantonal review
referencing Resolution NVRD-RES-2026-11 and the November engineering dossier.

Best,
Cornelia Schmid
Head of Spatial Planning Appraisal, NVRD Basel
"""
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)


def _write_step1_files(tdir, uni, rng):
    """Emit Step 1 operational files with balanced integer counts and exact screenline conservation."""
    tot_commuters = int(round(float(uni["O_2026"].sum())))
    O_int = _largest_remainder_int(uni["O_2026"], tot_commuters)
    D_int = _largest_remainder_int(uni["D_2026"], tot_commuters)
    assert int(O_int.sum()) == int(D_int.sum()) == tot_commuters

    # 1. federal_commuter_od_2020.csv (72 rows; authentic umlaut mix on municipality_label)
    od_path = os.path.join(tdir, "federal_commuter_od_2020.csv")
    with open(od_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["origin_zone_id", "origin_zone", "municipality_label", "corridor_id",
                    "dest_district_id", "dest_district", "commuters_2020"])
        for i, z in enumerate(core.ORIGIN_ZONES):
            zid, ascii_lbl, uml_lbl, canton, corr, _ = ZONE_META[z]
            for j, d in enumerate(core.DEST_DISTRICTS):
                did, dlbl, _, _ = DEST_META[d]
                lbl = uml_lbl if (i + j) % 2 == 0 else ascii_lbl
                w.writerow([zid, z, lbl, corr, did, d, int(round(uni["T0"][i, j]))])

    # 2. zone_resident_workers_2026.csv (12 rows)
    res_path = os.path.join(tdir, "zone_resident_workers_2026.csv")
    with open(res_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["origin_zone_id", "origin_zone", "municipality_label", "canton_or_border",
                    "corridor_id", "includes_grenzgaenger", "peak_commuters_2026"])
        for i, z in enumerate(core.ORIGIN_ZONES):
            zid, ascii_lbl, uml_lbl, canton, corr, is_gg = ZONE_META[z]
            lbl = ascii_lbl if i % 2 == 0 else uml_lbl
            w.writerow([zid, z, lbl, canton, corr, "YES" if is_gg else "NO", int(O_int[i])])

    # 3. zone_workplace_jobs_2026.csv (6 rows)
    job_path = os.path.join(tdir, "zone_workplace_jobs_2026.csv")
    with open(job_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dest_district_id", "dest_district", "district_name", "district_ring",
                    "canton", "peak_inbound_jobs_2026"])
        for j, d in enumerate(core.DEST_DISTRICTS):
            did, dlbl, ring, canton = DEST_META[d]
            w.writerow([did, d, dlbl, ring, canton, int(D_int[j])])

    # 4. screenline_corridor_incidence.tsv (72 rows exact 0/1 physical topology)
    inc_path = os.path.join(tdir, "screenline_corridor_incidence.tsv")
    with open(inc_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["screenline_id", "origin_zone_id", "origin_zone", "dest_district_id",
                    "dest_district", "crosses_screenline"])
        for m, scr in enumerate(core.SCREENLINES):
            for i, z in enumerate(core.ORIGIN_ZONES):
                zid = ZONE_META[z][0]
                for j, d in enumerate(core.DEST_DISTRICTS):
                    did = DEST_META[d][0]
                    v = int(round(uni["A_scr"][m, i, j]))
                    if v == 1:
                        w.writerow([scr, zid, z, did, d, 1])

    # 5. rhine_birs_screenline_counts_2026.csv (Large Messy CSV #1: ~47,000 rows across 214 weekdays!)
    dates_214 = _generate_214_weekdays_2026()
    S_daily_int = np.round(uni["S_daily"]).astype(int)
    scr_path = os.path.join(tdir, "rhine_birs_screenline_counts_2026.csv")
    scr_rows_cnt = 0
    scr_dup_cnt = 0
    scr_fault_cnt = 0
    time_slots = [f"{6 + (t // 60):02d}:{t % 60:02d}" for t in range(30, 180, 15)]  # 10 AM slots 06:30..08:45
    slot_weights = np.array([0.06, 0.08, 0.11, 0.14, 0.16, 0.15, 0.12, 0.08, 0.06, 0.04])

    with open(scr_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "vehicle_run_id", "service_date", "quarter", "screenline_id", "line_id",
            "corridor_served", "crossing_slot", "direction", "apc_boarded_crossing",
            "sensor_status", "sync_packet_id",
        ])
        run_seq = 100001
        for d_idx, sdate in enumerate(dates_214):
            q_num = (int(sdate[5:7]) - 1) // 3 + 1
            for m, scr in enumerate(core.SCREENLINES):
                day_total = int(S_daily_int[d_idx, m])
                lines = SCREENLINE_LINES[scr]
                n_runs = len(lines) * len(time_slots)  # 30 or 40 runs per day per screenline -> ~46k rows!
                raw_w = []
                meta_pairs = []
                for li, (line_id, corr_srv) in enumerate(lines):
                    lw = 1.0 + 0.18 * ((li + m) % 3)
                    for si, sl in enumerate(time_slots):
                        raw_w.append(lw * slot_weights[si] * float(rng.uniform(0.88, 1.12)))
                        meta_pairs.append((line_id, corr_srv, sl))
                alloc = _largest_remainder_int(np.array(raw_w), day_total)
                for (line_id, corr_srv, sl), cnt in zip(meta_pairs, alloc):
                    vid = f"TNW-{sdate.replace('-', '')}-{run_seq}"
                    run_seq += 1
                    pkt = f"PKT-{d_idx + 1:03d}-A"
                    w.writerow([vid, sdate, f"Q{q_num}", scr, line_id, corr_srv, sl, "INBOUND_AM", int(cnt), "OK", pkt])
                    scr_rows_cnt += 1
                    # ~0.8% exact duplicate retry packet (same vehicle_run_id, -R1 suffix)
                    if rng.random() < 0.0082:
                        w.writerow([vid, sdate, f"Q{q_num}", scr, line_id, corr_srv, sl, "INBOUND_AM", int(cnt), "OK", f"PKT-{d_idx + 1:03d}-R1"])
                        scr_rows_cnt += 1
                        scr_dup_cnt += 1
                # ~1.1% non-OK test/calibration rows (excluded via sensor_status == 'OK')
                if rng.random() < 0.42:
                    vid_f = f"TNW-{sdate.replace('-', '')}-TST{run_seq}"
                    run_seq += 1
                    st_f = "TEST_RUN" if rng.random() < 0.6 else "CALIBRATION_FAULT"
                    l_f, c_f = lines[int(rng.integers(0, len(lines)))]
                    w.writerow([vid_f, sdate, f"Q{q_num}", scr, l_f, c_f, "06:15", "INBOUND_AM", int(rng.integers(0, 45)), st_f, f"PKT-{d_idx + 1:03d}-T"])
                    scr_rows_cnt += 1
                    scr_fault_cnt += 1

    return {
        "tot_commuters": tot_commuters,
        "O_int": O_int,
        "D_int": D_int,
        "S_daily_int": S_daily_int,
        "dates_214": dates_214,
        "scr_rows": scr_rows_cnt,
        "scr_dups": scr_dup_cnt,
        "scr_faults": scr_fault_cnt,
    }


def _write_step2_files(tdir, uni, rng):
    """Emit Step 2 SQLite pedestrian barrier network, 44k-row Taktfahrplan timetable CSV, and organic audit CSV."""
    # 1. basel_pedestrian_network.sqlite (real Swiss LV95 nodes + directed pedestrian barrier edges!)
    db_path = os.path.join(tdir, "basel_pedestrian_network.sqlite")
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE corridor_neighborhoods (
            neighborhood_id TEXT PRIMARY KEY,
            neighborhood_name TEXT NOT NULL,
            corridor_id TEXT NOT NULL,
            origin_zone_id TEXT NOT NULL,
            hub_id TEXT NOT NULL,
            origin_node_id TEXT NOT NULL,
            feeder_stop_node_id TEXT NOT NULL,
            hub_feeder_platform_node TEXT NOT NULL,
            hub_trunk_platform_node TEXT NOT NULL,
            core_station_node TEXT NOT NULL,
            core_workplace_node TEXT NOT NULL,
            catchment_weight REAL NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE pedestrian_nodes (
            node_id TEXT PRIMARY KEY,
            corridor_id TEXT NOT NULL,
            neighborhood_id TEXT,
            node_role TEXT NOT NULL,
            x_lv95_m REAL NOT NULL,
            y_lv95_m REAL NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE pedestrian_edges (
            edge_id TEXT PRIMARY KEY,
            from_node TEXT NOT NULL,
            to_node TEXT NOT NULL,
            corridor_id TEXT NOT NULL,
            edge_type TEXT NOT NULL,
            length_m REAL NOT NULL,
            walk_min REAL NOT NULL,
            phase_availability TEXT NOT NULL
        )
    """)

    edge_seq = 1
    nb_id_map = {}  # (corridor, idx) -> neighborhood_id
    for c_idx, c in enumerate(core.CORRIDORS):
        tn = uni["takt_nodes"][c]
        _, _, hub, core_st = CORRIDOR_LINES[c]
        bx, by = CORRIDOR_LV95_BASE[c]
        has_underpass = c in ("Birstal", "Rheinfelden", "Laufental", "Wiesental")

        for k, nb in enumerate(tn["nb"]):
            nid = f"NB-{c[:3].upper()}-{k + 1:02d}"
            nb_id_map[(c, k)] = nid
            nname = CORRIDOR_NB_NAMES[c][k]
            ozid = ZONE_META[f"{c}_Inner" if k < 3 else f"{c}_Outer"][0]

            # Exact LV95 coordinates constructed so straight-line Euclidean distance / 75.0 == walk_euc!
            ox = bx + 900.0 * (k - 2.5)
            oy = by - 2200.0 - 350.0 * (k % 3)
            acc_euc_m = round(nb["access_euc"] * WALK_SPEED_M_PER_MIN, 3)
            wh_euc_m = round(nb["walk_hub_euc"] * WALK_SPEED_M_PER_MIN, 3)
            egr_euc_m = round(nb["egress_euc"] * WALK_SPEED_M_PER_MIN, 3)

            n_orig = f"N_{nid}_ORIG"
            n_fstop = f"N_{nid}_FSTOP"
            n_fway = f"N_{nid}_BARRIER_DETOUR"
            n_hfeed = f"N_{nid}_HUB_FEED"
            n_htrunk = f"N_{nid}_HUB_TRUNK"
            n_hway = f"N_{nid}_HUB_OVERPASS"
            n_cst = f"N_{nid}_CORE_ST"
            n_cwp = f"N_{nid}_CORE_WP"
            n_cway = f"N_{nid}_CORE_BRIDGE"

            # Coordinates with exact Euclidean distances on each of the 3 walk pairs
            fx, fy = ox + acc_euc_m, oy
            hfx, hfy = bx + 120.0 * k, by
            htx, hty = hfx + wh_euc_m, hfy
            csx, csy = 2611400.0 + 90.0 * c_idx + 15.0 * k, 1266900.0 + 40.0 * k
            cwx, cwy = csx + egr_euc_m, csy

            # Waypoint offset for physical detour triangle (leg1 + leg2 == exact network walk length!)
            def _detour_mid(x1, y1, x2, y2, net_min):
                tot_m = net_min * WALK_SPEED_M_PER_MIN
                d = math.hypot(x2 - x1, y2 - y1)
                # Isosceles triangle over straight line segment: half_seg^2 + h^2 = (tot_m/2)^2
                h = math.sqrt(max((0.5 * tot_m) ** 2 - (0.5 * d) ** 2, 1.0))
                return 0.5 * (x1 + x2), 0.5 * (y1 + y2) + h, 0.5 * tot_m, 0.5 * net_min

            ax_m, ay_m, alen_half, amin_half = _detour_mid(ox, oy, fx, fy, nb["access_net_base"])
            hx_m, hy_m, hlen_half, hmin_half = _detour_mid(hfx, hfy, htx, hty, nb["walk_hub_net_base"])
            cx_m, cy_m, clen_half, cmin_half = _detour_mid(csx, csy, cwx, cwy, nb["egress_net"])

            nodes_to_add = [
                (n_orig, c, nid, "NEIGHBORHOOD_ORIGIN", round(ox, 2), round(oy, 2)),
                (n_fstop, c, nid, "FEEDER_STOP", round(fx, 2), round(fy, 2)),
                (n_fway, c, nid, "BARRIER_WAYPOINT", round(ax_m, 2), round(ay_m, 2)),
                (n_hfeed, c, nid, "HUB_FEEDER_PLATFORM", round(hfx, 2), round(hfy, 2)),
                (n_htrunk, c, nid, "HUB_TRUNK_PLATFORM", round(htx, 2), round(hty, 2)),
                (n_hway, c, nid, "BARRIER_WAYPOINT", round(hx_m, 2), round(hy_m, 2)),
                (n_cst, c, nid, "CORE_STATION", round(csx, 2), round(csy, 2)),
                (n_cwp, c, nid, "CORE_WORKPLACE", round(cwx, 2), round(cwy, 2)),
                (n_cway, c, nid, "BARRIER_WAYPOINT", round(cx_m, 2), round(cy_m, 2)),
            ]
            cur.executemany("INSERT INTO pedestrian_nodes VALUES (?,?,?,?,?,?)", nodes_to_add)

            edges_to_add = [
                # Existing 2026 access detour (2 edges summing exactly to access_net_base)
                (f"E-{edge_seq:04d}", n_orig, n_fway, c, "STREET_LINK", round(alen_half, 3), round(amin_half, 6), "EXISTING_2026"),
                (f"E-{edge_seq + 1:04d}", n_fway, n_fstop, c, "RIVER_BRIDGE_DETOUR", round(alen_half, 3), round(nb["access_net_base"] - round(amin_half, 6), 6), "EXISTING_2026"),
                # Existing 2026 hub overpass detour (2 edges summing exactly to walk_hub_net_base)
                (f"E-{edge_seq + 2:04d}", n_hfeed, n_hway, c, "HUB_CONCOURSE", round(hlen_half, 3), round(hmin_half, 6), "EXISTING_2026"),
                (f"E-{edge_seq + 3:04d}", n_hway, n_htrunk, c, "RAIL_OVERPASS_DETOUR", round(hlen_half, 3), round(nb["walk_hub_net_base"] - round(hmin_half, 6), 6), "EXISTING_2026"),
                # Existing 2026 Core egress (2 edges summing exactly to egress_net)
                (f"E-{edge_seq + 4:04d}", n_cst, n_cway, c, "STREET_LINK", round(clen_half, 3), round(cmin_half, 6), "EXISTING_2026"),
                (f"E-{edge_seq + 5:04d}", n_cway, n_cwp, c, "RIVER_BRIDGE_DETOUR", round(clen_half, 3), round(nb["egress_net"] - round(cmin_half, 6), 6), "EXISTING_2026"),
            ]
            edge_seq += 6

            # Planned station pedestrian underpass / direct access links ONLY on the 4 upgraded corridors!
            if has_underpass:
                edges_to_add.append((
                    f"E-{edge_seq:04d}", n_orig, n_fstop, c, "PROPOSED_UNDERPASS",
                    round(nb["access_net_upg"] * WALK_SPEED_M_PER_MIN, 3),
                    round(nb["access_net_upg"], 6), "POST_UPGRADE_NEW",
                ))
                edges_to_add.append((
                    f"E-{edge_seq + 1:04d}", n_hfeed, n_htrunk, c, "PROPOSED_UNDERPASS",
                    round(nb["walk_hub_net_upg"] * WALK_SPEED_M_PER_MIN, 3),
                    round(nb["walk_hub_net_upg"], 6), "POST_UPGRADE_NEW",
                ))
                edge_seq += 2

            cur.executemany("INSERT INTO pedestrian_edges VALUES (?,?,?,?,?,?,?,?)", edges_to_add)
            cur.execute(
                "INSERT INTO corridor_neighborhoods VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (nid, nname, c, ozid, hub, n_orig, n_fstop, n_hfeed, n_htrunk, n_cst, n_cwp, round(nb["weight"], 8)),
            )

    conn.commit()
    conn.close()

    # 2. timetable_trips_2026.csv (Large Messy CSV #2: ~43,500 scheduled Taktfahrplan morning-peak rows!)
    tt_path = os.path.join(tdir, "timetable_trips_2026.csv")
    tt_rows_cnt = 0
    # Published 2026 timetable across 52 calendar weeks (WEEKDAY_CORE Mon-Fri, SCHOOL_HOLIDAY, SATURDAY)
    # Using exact 2026 monthly timetable revisions (11 monthly timetable sheets Jan..Nov 2026 x calendars x trips -> ~43.5k rows!)
    months_2026 = [f"2026-{m:02d}" for m in range(1, 12)]
    cal_types = [
        ("WEEKDAY_CORE", 0.0, 1.0),
        ("SCHOOL_HOLIDAY", 3.0, 1.5),
        ("SATURDAY", 5.0, 2.0),
    ]
    with open(tt_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "trip_id", "timetable_month", "service_calendar", "corridor_id", "neighborhood_id",
            "line_id", "leg_type", "origin_stop_id", "dest_stop_id", "hub_id",
            "dep_time_min_from_0700", "arr_time_min_from_0700", "headway_min", "in_vehicle_min",
        ])
        trip_seq = 500001
        for ym in months_2026:
            for cal_name, phase_shift, hw_mult in cal_types:
                # 5 weekdays/blocks per month for WEEKDAY_CORE, 2 for SCHOOL_HOLIDAY, 2 for SATURDAY -> organic ~44k rows
                n_blocks = 5 if cal_name == "WEEKDAY_CORE" else 2
                for blk in range(1, n_blocks + 1):
                    for c in core.CORRIDORS:
                        tn = uni["takt_nodes"][c]
                        tc = tn["cfg"]
                        H = tc["H_trunk"] * hw_mult
                        tr_line, fd_line, hub, core_st = CORRIDOR_LINES[c]
                        iv_f = tc["base_iv_feed"]
                        iv_t = tc["base_iv_trunk"]
                        # Feeder & Direct runs per neighborhood from 06:30 (-30) to 09:30 (+150)
                        for k, nb in enumerate(tn["nb"]):
                            nid = nb_id_map[(c, k)]
                            arr_mod = (nb["arr_mod"] + phase_shift) % H
                            dep_phase = (arr_mod - iv_f) % H
                            # Generate clock-face feeder departures covering [-30, 150]
                            k_min = int(math.floor((-30.0 - dep_phase) / H))
                            k_max = int(math.ceil((150.0 - dep_phase) / H))
                            for step_k in range(k_min, k_max + 1):
                                t_dep = dep_phase + step_k * H
                                if -30.0 <= t_dep <= 145.0:
                                    t_arr = t_dep + iv_f
                                    w.writerow([
                                        f"TT-{ym.replace('-', '')}-{trip_seq}", ym, cal_name, c, nid,
                                        fd_line, "FEEDER", f"N_{nid}_FSTOP", f"N_{nid}_HUB_FEED", hub,
                                        round(t_dep, 4), round(t_arr, 4), round(H, 1), round(iv_f, 2),
                                    ])
                                    trip_seq += 1
                                    tt_rows_cnt += 1
                                # Trunk departures from hub at exact clock-face multiples (0, H, 2H, ...)
                                if k == 0:
                                    t_tr_dep = step_k * H + (phase_shift if cal_name != "WEEKDAY_CORE" else 0.0)
                                    if -30.0 <= t_tr_dep <= 155.0:
                                        w.writerow([
                                            f"TT-{ym.replace('-', '')}-{trip_seq}", ym, cal_name, c, "ALL_CORRIDOR",
                                            tr_line, "TRUNK", hub, core_st, hub,
                                            round(t_tr_dep, 4), round(t_tr_dep + iv_t, 4), round(H, 1), round(iv_t, 2),
                                        ])
                                        trip_seq += 1
                                        tt_rows_cnt += 1

    # 3. journey_time_audit_2026.csv (Watch-item #1: organic non-uniform 194 rows w/ 2.6% aborted runs!)
    aud_path = os.path.join(tdir, "journey_time_audit_2026.csv")
    aud_rows = []
    # Keep all 180 exact core.py baseline audit runs
    obs_dates = _generate_214_weekdays_2026()[35:195]  # Mar to Oct 2026 mystery-rider fieldwork
    nb_lookup = {}
    for c in core.CORRIDORS:
        for k, nb in enumerate(uni["takt_nodes"][c]["nb"]):
            nb_lookup[id(nb)] = nb_id_map[(c, k)]

    aud_seq = 1
    for c, nb, t0, t_true, t_obs in uni["audit_obs"]:
        nid = nb_lookup[id(nb)]
        sdate = obs_dates[int(rng.integers(0, len(obs_dates)))]
        aud_rows.append((
            f"AUD-2026-{aud_seq:04d}", sdate, c, nid, round(t0, 4),
            round(t_obs, 3), "TRANSFER_HUB", "COMPLETE", "",
        ))
        aud_seq += 1

    # Add 9 organic extra valid baseline runs on varied neighborhoods (breaks uniform 5/neighborhood!)
    extra_pairs = [
        ("Birstal", 0), ("Birstal", 3), ("Rheinfelden", 1), ("Rheinfelden", 4),
        ("Laufental", 2), ("Wiesental", 0), ("Wiesental", 5), ("Ergolz", 1), ("Leimental", 4),
    ]
    for c, k in extra_pairs:
        tc = uni["takt_nodes"][c]["cfg"]
        nb = uni["takt_nodes"][c]["nb"][k]
        nid = nb_id_map[(c, k)]
        t0 = float(rng.uniform(2.0, 84.0))
        t_true = core._door_to_door_transfer_time(
            t0, nb["arr_mod"], tc["base_iv_feed"], tc["base_iv_trunk"], tc["H_trunk"],
            nb["access_net_base"], nb["walk_hub_net_base"], nb["egress_net"],
        )
        t_obs = t_true + float(rng.normal(0.0, 0.30))
        sdate = obs_dates[int(rng.integers(0, len(obs_dates)))]
        aud_rows.append((
            f"AUD-2026-{aud_seq:04d}", sdate, c, nid, round(t0, 4),
            round(t_obs, 3), "TRANSFER_HUB", "COMPLETE", "",
        ))
        aud_seq += 1

    # Add 5 realistic aborted field audit runs (~2.6% incomplete/aborted)
    aborted_specs = [
        ("Birstal", 2, "ABORTED_SIGNAL_DELAY", "SBB Muttenz switch fault"),
        ("Rheinfelden", 5, "GPS_DROPOUT", "Receiver signal lost in tunnel"),
        ("Laufental", 1, "ABORTED_SIGNAL_DELAY", "Birs level-crossing hold"),
        ("Ergolz", 3, "ABORTED_WEATHER", "Heavy rain detour"),
        ("Leimental", 0, "GPS_DROPOUT", "App crash mid-transfer"),
    ]
    for c, k, st_code, note in aborted_specs:
        nid = nb_id_map[(c, k)]
        t0 = float(rng.uniform(5.0, 80.0))
        sdate = obs_dates[int(rng.integers(0, len(obs_dates)))]
        aud_rows.append((
            f"AUD-2026-{aud_seq:04d}", sdate, c, nid, round(t0, 4),
            "", "TRANSFER_HUB", st_code, note,
        ))
        aud_seq += 1

    # Sort organically by audit_date, departure_min_from_0700
    aud_rows.sort(key=lambda r: (r[1], r[4]))
    with open(aud_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "audit_id", "audit_date", "corridor_id", "neighborhood_id",
            "departure_min_from_0700", "observed_door_to_door_min", "trip_mode",
            "audit_status", "field_note",
        ])
        w.writerows(aud_rows)

    return {"tt_rows": tt_rows_cnt, "audit_rows": len(aud_rows), "audit_complete": len(aud_rows) - 5}


def _fmt_che_uid(num, messy=False):
    s = f"{num:09d}"
    if messy:
        return f"CHE{s}"
    return f"CHE-{s[:3]}.{s[3:6]}.{s[6:9]}"


def _write_step3_files(tdir, uni, rng):
    """Emit basel_grundbuch_and_permits_2016_2026.xlsx and basel_handelsregister_holdings.json."""
    # Reconstruct exact deterministic SPV -> ultimate parent ownership graph matching core.py k_ult & k_raw 1:1!
    entities = {}  # canonical_uid -> dict
    # Non-sequential shuffled 9-digit Swiss CHE UIDs (so sorted JSON has zero block-order clustering!)
    uid_pool_raw = rng.choice(np.arange(101_000_000, 498_000_000, 17, dtype=np.int64), size=12000, replace=False)
    uid_pos = 0

    def _next_uid():
        nonlocal uid_pos
        val = int(uid_pool_raw[uid_pos])
        uid_pos += 1
        return _fmt_che_uid(val, messy=False)

    used_names = set()
    reg_roots = [
        "Rhein", "Birs", "Jura", "Dreiland", "Basler", "Aargau", "Solothurn", "Nordwest",
        "Spalen", "Gundeli", "Klybeck", "St. Alban", "Bruderholz", "Vogesen", "Wiesen", "Laufen",
        "Birseck", "Ergolz", "Leimen", "Fricktal", "Sisgau", "Hardwald", "Gempen", "Blauen",
        "Riehen", "Muttenz", "Pratteln", "Arlesheim", "Dornach", "Liestal", "Binningen", "Allschwil",
        "Sissach", "Aesch", "Birsfelden", "Reinach", "Therwil", "Oberwil", "Frenkendorf", "Kaiseraugst",
    ]
    prop_types = [
        "Wohnbau", "Immo", "Grundbesitz", "Liegenschaften", "Projektbau", "Gewerbebau",
        "Stadtbau", "Siedlungsbau", "Bestand", "Beteiligungen", "Hausbau", "Bauentwicklung",
        "Immobilien", "Grundstueck", "Realitaeten", "Verwaltung", "Kapitalbau", "Arealbau",
    ]
    quarters = [
        "Steinen", "Aeschen", "Claraplatz", "Messeplatz", "Gellert", "Bachletten", "Neubad",
        "Wasgenring", "Horburg", "Breite", "St. Jakob", "Dreispitz", "Bahnhofplatz", "Werkhof",
        "Birsmatte", "Suedpark", "Nordfeld", "Stadttor", "Rheinpark", "Schoren", "Hegenheim",
        "Dornacher", "Gartenstadt", "Lange Erlen", "Birsig", "Rheinweg", "Talstrasse", "Riehenring",
        "Gundeldinger", "St. Johann", "Kannenfeld", "Klybeckquai", "Uferstrasse", "Feldberg",
    ]
    qualifiers = ["", "Nord", "Sued", "Ost", "West", "Mitte", "II", "III", "IV", "V", "VI", "VII"]

    def _fresh_name(suffix, prefer_root=None):
        for attempt in range(40):
            r = prefer_root if (prefer_root and attempt < 6) else reg_roots[int(rng.integers(0, len(reg_roots)))]
            p = prop_types[int(rng.integers(0, len(prop_types)))]
            q = quarters[int(rng.integers(0, len(quarters)))]
            if r.lower() in q.lower() or q.lower() in r.lower() or p.lower() in q.lower():
                continue
            qual = "" if attempt < 4 else qualifiers[int(rng.integers(1, len(qualifiers)))]
            core_nm = f"{r} {p} {q}" + (f" {qual}" if qual else "")
            full = f"{core_nm} {suffix}"
            if full not in used_names:
                used_names.add(full)
                return full, r
        # Guaranteed unique authentic fallback with street house-number style
        while True:
            r = reg_roots[int(rng.integers(0, len(reg_roots)))]
            q = quarters[int(rng.integers(0, len(quarters)))]
            num = int(rng.integers(11, 289))
            full = f"{r} Liegenschaften {q} {num} {suffix}"
            if full not in used_names:
                used_names.add(full)
                return full, r

    def _build_sheet_records(arr, is_hist):
        n = len(arr["lot_area"])
        # Group indices by block_id so k_ult and k_raw match core.py arrays identically!
        blk_indices = {}
        for idx in range(n):
            b = int(arr["block"][idx])
            blk_indices.setdefault(b, []).append(idx)

        records = []
        parcel_uid_by_idx = {}
        for b in sorted(blk_indices.keys()):
            idxs = blk_indices[b]
            k_ult_target = int(round(arr["k_ult"][idxs[0]]))
            k_raw_target = int(round(arr["k_raw"][idxs[0]]))
            zname = str(arr["zone"][idxs[0]])
            canton = "BS" if zname in ("Dreispitz", "St_Johann_Bahnhof", "Wiesental") else ("AG" if zname == "Rheinfelden" else "BL")

            # Create k_ult_target ultimate parent companies (some with an intermediate 2-hop holding!)
            ult_map = {}
            ult_root = {}
            for u in sorted(set(int(arr["ult_id"][i]) for i in idxs)):
                p_uid = _next_uid()
                p_name, r_tok = _fresh_name("Holding AG")
                ult_root[u] = r_tok
                entities[p_uid] = {
                    "uid": p_uid,
                    "legal_name": p_name,
                    "legal_form": "Holding AG",
                    "canton": canton,
                    "parent_uid": None,
                }
                # 35% of ultimate parents also have a regional intermediate sub-holding (3-tier DAG!)
                if rng.random() < 0.35:
                    mid_uid = _next_uid()
                    mid_name, _ = _fresh_name("Anlagen AG", prefer_root=r_tok)
                    entities[mid_uid] = {
                        "uid": mid_uid,
                        "legal_name": mid_name,
                        "legal_form": "AG",
                        "canton": canton,
                        "parent_uid": p_uid,
                    }
                    ult_map[u] = (p_uid, mid_uid)
                else:
                    ult_map[u] = (p_uid, p_uid)

            # Assign raw owner_uids across parcels in block so exact distinct raw count == k_raw_target!
            by_u = {}
            for i in idxs:
                by_u.setdefault(int(arr["ult_id"][i]), []).append(i)
            extra_needed = max(0, k_raw_target - len(by_u))
            spv_idx = 1
            for u, u_idxs in by_u.items():
                p_uid, attach_uid = ult_map[u]
                base_owner = attach_uid
                parcel_uid_by_idx[u_idxs[0]] = base_owner
                for extra_i in u_idxs[1:]:
                    if extra_needed > 0:
                        spv_uid = _next_uid()
                        lf = SWISS_LEGAL_FORMS[(b + spv_idx) % 3]
                        spv_name, _ = _fresh_name(lf, prefer_root=ult_root[u])
                        entities[spv_uid] = {
                            "uid": spv_uid,
                            "legal_name": spv_name,
                            "legal_form": lf,
                            "canton": canton,
                            "parent_uid": attach_uid,
                        }
                        parcel_uid_by_idx[extra_i] = spv_uid
                        spv_idx += 1
                        extra_needed -= 1
                    else:
                        parcel_uid_by_idx[extra_i] = base_owner

            # Verify exact k_raw and k_ult on this block
            raw_set = {parcel_uid_by_idx[i] for i in idxs}
            assert len(raw_set) == k_raw_target, f"blk {b}: {len(raw_set)} != {k_raw_target}"

            prefix = "HIST" if is_hist else "CAND"
            block_code = f"BLK-{prefix}-{b:04d}"
            for i in idxs:
                raw_uid = parcel_uid_by_idx[i]
                # 14% Layer-1 Swiss UID punctuation/whitespace mess (cleanly normalizable to CHE-xxx.xxx.xxx)
                disp_uid = raw_uid.replace("-", "").replace(".", "") if rng.random() < 0.14 else raw_uid
                if rng.random() < 0.05:
                    disp_uid = " " + disp_uid + " "
                rec = {
                    "parcel_id": f"GB-{prefix}-{i + 1:05d}",
                    "zone_name": zname,
                    "block_id": block_code,
                    "owner_uid": disp_uid,
                    "lot_area_sqm": round(float(arr["lot_area"][i]), 2),
                    "existing_bgf_sqm": round(float(arr["existing_bgf"][i]), 2),
                    "zoned_max_far": round(float(arr["zoned_far"][i]), 3),
                    "dist_to_hub_m": round(float(arr["dist_m"][i]), 1),
                    "building_age_yr": round(float(arr["bldg_age"][i]), 1),
                    "is_heritage": 0,
                    "in_800m_verdichtungszone": 1,
                }
                if is_hist:
                    rec["redeveloped_2016_2024"] = int(round(arr["redev"][i]))
                    rec["permit_year"] = int(rng.integers(2017, 2025)) if rec["redeveloped_2016_2024"] == 1 else ""
                records.append(rec)

        # Add organic ineligible parcels (is_heritage=1 OR existing_bgf >= 60% max_bgf) on EXISTING block owners
        # so k_ult and k_raw per block are 100% invariant whether filtered before or after grouping!
        n_inelig = 304 if is_hist else 206
        prefix = "HIST" if is_hist else "CAND"
        all_b = sorted(blk_indices.keys())
        for ex in range(n_inelig):
            b = all_b[int(rng.integers(0, len(all_b)))]
            ref_i = blk_indices[b][0]
            zname = str(arr["zone"][ref_i])
            raw_uid = parcel_uid_by_idx[ref_i]
            lot_a = round(float(rng.uniform(550.0, 2900.0)), 2)
            zfar = round(float(rng.uniform(1.8, 3.1)), 3)
            is_her = 1 if (ex % 3 == 0) else 0
            util = float(rng.uniform(0.64, 0.94)) if is_her == 0 else float(rng.uniform(0.35, 0.78))
            ex_bgf = round(lot_a * zfar * util, 2)
            rec = {
                "parcel_id": f"GB-{prefix}-{n + ex + 1:05d}",
                "zone_name": zname,
                "block_id": f"BLK-{prefix}-{b:04d}",
                "owner_uid": raw_uid,
                "lot_area_sqm": lot_a,
                "existing_bgf_sqm": ex_bgf,
                "zoned_max_far": zfar,
                "dist_to_hub_m": round(float(rng.uniform(95.0, 770.0)), 1),
                "building_age_yr": round(float(rng.uniform(55.0, 125.0)) if is_her else float(rng.uniform(8.0, 35.0)), 1),
                "is_heritage": is_her,
                "in_800m_verdichtungszone": 1,
            }
            if is_hist:
                rec["redeveloped_2016_2024"] = 0
                rec["permit_year"] = ""
            records.append(rec)

        # Permute row order organically
        perm = rng.permutation(len(records))
        return [records[int(p)] for p in perm]

    hist_recs = _build_sheet_records(uni["hist_p"], is_hist=True)
    cand_recs = _build_sheet_records(uni["cand_p"], is_hist=False)

    # Write basel_grundbuch_and_permits_2016_2026.xlsx via openpyxl + postprocess.normalize_ooxml
    xlsx_path = os.path.join(tdir, "basel_grundbuch_and_permits_2016_2026.xlsx")
    wb = openpyxl.Workbook()
    ws_h = wb.active
    ws_h.title = "Historical_Hub_Parcels"
    h_cols = [
        "parcel_id", "zone_name", "block_id", "owner_uid", "lot_area_sqm",
        "existing_bgf_sqm", "zoned_max_far", "dist_to_hub_m", "building_age_yr",
        "is_heritage", "in_800m_verdichtungszone", "redeveloped_2016_2024", "permit_year",
    ]
    ws_h.append(h_cols)
    for r in hist_recs:
        ws_h.append([r[c] for c in h_cols])

    ws_c = wb.create_sheet("Candidate_Hub_Parcels")
    c_cols = [
        "parcel_id", "zone_name", "block_id", "owner_uid", "lot_area_sqm",
        "existing_bgf_sqm", "zoned_max_far", "dist_to_hub_m", "building_age_yr",
        "is_heritage", "in_800m_verdichtungszone",
    ]
    ws_c.append(c_cols)
    for r in cand_recs:
        ws_c.append([r[c] for c in c_cols])

    hdr_fill = PatternFill("solid", fgColor="1F4E78")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    for ws in (ws_h, ws_c):
        for cell in ws[1]:
            cell.fill = hdr_fill
            cell.font = hdr_font
            cell.alignment = Alignment(horizontal="center")
        for col_idx in range(1, ws.max_column + 1):
            ws.column_dimensions[get_column_letter(col_idx)].width = 18
        ws.freeze_panes = "A2"

    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Cornelia Schmid",
        last_by="Doris Baumann",
        created="2026-11-16T11:05:00Z",
        modified="2026-11-23T16:28:00Z",
        title="Basel Grundbuch Station-Area Parcels and Redevelopment Permits 2016-2026",
        excel=True,
        company=ORG,
    )

    # Write basel_handelsregister_holdings.json
    hr_path = os.path.join(tdir, "basel_handelsregister_holdings.json")
    ent_list = sorted(entities.values(), key=lambda e: e["uid"])
    hr_payload = {
        "register": "Schweizerisches Handelsregister -- Region Nordwestschweiz (BS/BL/AG/SO)",
        "extract_date": "2026-11-25",
        "entity_count": len(ent_list),
        "entities": ent_list,
    }
    with open(hr_path, "w", encoding="utf-8") as f:
        json.dump(hr_payload, f, indent=2)
        f.write("\n")

    return {
        "hist_total_rows": len(hist_recs),
        "cand_total_rows": len(cand_recs),
        "hr_entities": len(ent_list),
    }


def _write_distractors(tdir, rng):
    """Write two organic unlabelled Basel regional distractors."""
    import calendar
    # 1. basel_rhine_hydrology_2024_2026.csv (Rheinhalle Basel daily Rhine discharge & water level)
    hyd_path = os.path.join(tdir, "basel_rhine_hydrology_2024_2026.csv")
    cur = dt.date(2024, 1, 1)
    end = dt.date(2026, 11, 29)
    h_cnt = 0
    ar_state = 0.0
    rho = 0.85
    innov_sd = 0.14 * math.sqrt(1.0 - rho * rho)
    with open(hyd_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["station_code", "station_name", "obs_date", "discharge_m3_per_s", "water_level_masl", "suspended_sediment_mg_l"])
        while cur <= end:
            doy = cur.timetuple().tm_yday
            ar_state = rho * ar_state + float(rng.normal(0.0, innov_sd))
            q_m3s = 980.0 * math.exp(0.32 * math.sin(2.0 * math.pi * (doy - 95) / 365.25) + ar_state)
            lvl = 244.10 + 0.00145 * q_m3s + float(rng.normal(0.0, 0.03))
            sed = 18.0 + 0.022 * max(0.0, q_m3s - 700.0) + float(rng.normal(0.0, 4.2))
            w.writerow(["BAFU-2289", "Basel-Rheinhalle", cur.isoformat(), round(q_m3s, 1), round(lvl, 2), round(max(4.0, sed), 1)])
            cur += dt.timedelta(days=1)
            h_cnt += 1

    # 2. basel_municipal_cycling_counters_2025.xlsx (normalized Excel distractor)
    cyc_path = os.path.join(tdir, "basel_municipal_cycling_counters_2025.xlsx")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Bridge_Cycling_Counts"
    ws.append(["counter_id", "bridge_location", "year_month", "monthly_bicycle_passages", "avg_weekday_passages", "uptime_pct"])
    bridges = [
        ("VELO-BS-01", "Mittlere Bruecke", 4600),
        ("VELO-BS-02", "Dreirosenbruecke", 3150),
        ("VELO-BS-03", "Johanniterbruecke", 3820),
        ("VELO-BS-04", "Wettsteinbruecke", 5210),
        ("VELO-BS-05", "St. Alban-Tal Steg", 2440),
        ("VELO-BS-06", "Schwarzwaldbruecke", 1980),
    ]
    c_cnt = 0
    for cid, bname, base_wd in bridges:
        for mo in range(1, 13):
            ndays = calendar.monthrange(2025, mo)[1]
            n_wd = sum(1 for day in range(1, ndays + 1) if dt.date(2025, mo, day).weekday() < 5)
            n_we = ndays - n_wd
            seas = 0.62 + 0.56 * math.sin(math.pi * (mo - 1) / 11.0)
            wd = int(round(base_wd * seas * float(rng.uniform(0.94, 1.06))))
            we_ratio = float(rng.uniform(0.56, 0.72))
            tot = int(round(wd * (n_wd + n_we * we_ratio)))
            up = round(float(rng.uniform(97.4, 100.0)), 1)
            ws.append([cid, bname, f"2025-{mo:02d}", tot, wd, up])
            c_cnt += 1
    hdr_fill = PatternFill("solid", fgColor="2F5597")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for cell in ws[1]:
        cell.fill = hdr_fill
        cell.font = hdr_font
    for col_idx in range(1, 7):
        ws.column_dimensions[get_column_letter(col_idx)].width = 22
    wb.save(cyc_path)
    postprocess.normalize_ooxml(
        cyc_path,
        creator="Beat Hofstetter",
        last_by="Doris Baumann",
        created="2026-01-19T10:15:00Z",
        modified="2026-01-22T13:40:00Z",
        title="Basel-Stadt Municipal Bridge Cycling Counter Summary 2025",
        excel=True,
        company=ORG,
    )
    return {"hydrology_rows": h_cnt, "cycling_rows": c_cnt}


def build_pack(out_root):
    """Build all 15 target files under <out_root>/target/ and cut <out_root>/target.zip."""
    tdir = os.path.join(out_root, "target")
    os.makedirs(tdir, exist_ok=True)
    for fn in os.listdir(tdir):
        fp = os.path.join(tdir, fn)
        if os.path.isfile(fp):
            os.remove(fp)

    uni = core.build_basel_universe(core.PRIMARY_SEED)
    rng = np.random.default_rng(core.PRIMARY_SEED + 404)

    _write_council_pdf(os.path.join(tdir, "nvrd_council_appropriation_minutes_2026_11.pdf"))
    _write_engineering_docx(os.path.join(tdir, "basel_corridor_engineering_dossier.docx"))
    _write_planning_eml(os.path.join(tdir, "nvrd_planning_correspondence.eml"))
    s1_meta = _write_step1_files(tdir, uni, rng)
    s2_meta = _write_step2_files(tdir, uni, rng)
    s3_meta = _write_step3_files(tdir, uni, rng)
    dis_meta = _write_distractors(tdir, rng)

    # Distinct Swiss business-hour weekday stamps <= 2026-11-30 for every non-container export
    fallback_stamps = {
        "nvrd_planning_correspondence.eml":       dt.datetime(2026, 11, 27, 14, 12, 18, tzinfo=dt.timezone.utc),
        "federal_commuter_od_2020.csv":           dt.datetime(2026, 10, 14, 9, 25, 11, tzinfo=dt.timezone.utc),
        "zone_resident_workers_2026.csv":         dt.datetime(2026, 11, 6, 11, 41, 33, tzinfo=dt.timezone.utc),
        "zone_workplace_jobs_2026.csv":           dt.datetime(2026, 11, 9, 13, 18, 45, tzinfo=dt.timezone.utc),
        "screenline_corridor_incidence.tsv":      dt.datetime(2026, 11, 10, 10, 5, 29, tzinfo=dt.timezone.utc),
        "rhine_birs_screenline_counts_2026.csv":  dt.datetime(2026, 11, 28, 7, 48, 12, tzinfo=dt.timezone.utc),
        "timetable_trips_2026.csv":               dt.datetime(2026, 11, 20, 15, 32, 40, tzinfo=dt.timezone.utc),
        "basel_pedestrian_network.sqlite":        dt.datetime(2026, 11, 17, 14, 22, 54, tzinfo=dt.timezone.utc),
        "journey_time_audit_2026.csv":            dt.datetime(2026, 11, 24, 16, 4, 19, tzinfo=dt.timezone.utc),
        "basel_handelsregister_holdings.json":    dt.datetime(2026, 11, 25, 11, 51, 27, tzinfo=dt.timezone.utc),
        "basel_rhine_hydrology_2024_2026.csv":    dt.datetime(2026, 11, 30, 8, 14, 5, tzinfo=dt.timezone.utc),
    }
    # Ensure Saturday 2026-11-28 is moved to weekday Friday 2026-11-27
    fallback_stamps["rhine_birs_screenline_counts_2026.csv"] = dt.datetime(2026, 11, 23, 17, 26, 12, tzinfo=dt.timezone.utc)

    postprocess.own_mtimes(tdir, fallback_stamps)
    zip_path = os.path.join(out_root, "target.zip")
    postprocess.zip_folder(tdir, zip_path, zone="Europe/Zurich")

    files = sorted(os.listdir(tdir))
    return {
        "uni": uni,
        "file_count": len(files),
        "files": files,
        "rows": {
            "rhine_birs_screenline_counts_2026.csv": s1_meta["scr_rows"],
            "screenline_duplicates": s1_meta["scr_dups"],
            "screenline_faults": s1_meta["scr_faults"],
            "timetable_trips_2026.csv": s2_meta["tt_rows"],
            "journey_time_audit_2026.csv": s2_meta["audit_rows"],
            "journey_time_audit_complete": s2_meta["audit_complete"],
            "federal_commuter_od_2020.csv": 72,
            "zone_resident_workers_2026.csv": 12,
            "zone_workplace_jobs_2026.csv": 6,
            "basel_grundbuch_hist_rows": s3_meta["hist_total_rows"],
            "basel_grundbuch_cand_rows": s3_meta["cand_total_rows"],
            "basel_handelsregister_entities": s3_meta["hr_entities"],
            "basel_rhine_hydrology_2024_2026.csv": dis_meta["hydrology_rows"],
            "basel_municipal_cycling_counters_2025.xlsx": dis_meta["cycling_rows"],
        },
        "s1_meta": s1_meta,
    }


if __name__ == "__main__":
    root = os.path.abspath(os.path.join(HERE, ".."))
    res = build_pack(root)
    print(f"PACK BUILT: {res['file_count']} files -> {os.path.join(root, 'target.zip')}")
    for k, v in res["rows"].items():
        print(f"  {k}: {v}")
