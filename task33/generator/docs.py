"""The documents and the workbook in target/, beside the exports pack.py writes:

  radar_service_handbook.pdf       the radar service's product description
  aircraft_operations_manual.pdf   the contractor's operations manual, pollution surveillance part
  notice_to_mariners_2025_14.pdf   the July 2025 traffic separation scheme
  patrol_policy_2027.docx          the coastguard contract's 2027 tasking rules issued to the contractor (governing)
  sector_register.xlsx             the sectors, their codes and names

Each document says what a thing is, never how a figure is estimated. PDFs are exported by a word processor
(officepdf.build); the docx and the workbook pass through postprocess.
"""
import datetime as dt
import os
import sys

from docx import Document
from docx.shared import Pt
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import officepdf as O  # noqa: E402
import postprocess  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
P = WD.PEOPLE
GMT = dt.timezone.utc
BST = dt.timezone(dt.timedelta(hours=1))

# the filed sentences the design note's pinning list homes, held verbatim for checks.py and verify.py
LITERAL = {
    "window": "A scene is usable for oil when the wind speed at the scene is between 2.5 and 11 m/s.",
    "pdet": "A slick on the surface within a usable scene at the time of acquisition is reported in 85 per cent of "
            "cases.",
    "sight": "In daylight an observer on patrol sights 9 in 10 of the slicks on the surface in the sector.",
    "return": "On the return leg the aircraft passes each find again and the observer records whether the slick is "
              "still visible.",
    "track": "For 48 hours after a find the duty analyst checks every usable radar scene that covers the find's "
             "drifted position and records whether the slick is reported again.",
    "tiers": "Under 75 expected genuine discharges: radar only, with aircraft on alert. 75 to 150: a weekly patrol. "
             "Over 150: a daily patrol.",
    "count": "A discharge is counted when its slick stays visible on the sea surface for an hour or more.",
    "genuine": "A genuine discharge is oil discharged from a ship, whether or not a flight confirmed it.",
    "year": "The tiers in this policy apply to the calendar year 2027.",
    "basis": "A sector's expected genuine discharges for a tasking year are its genuine discharges per ship transit "
             "over the whole 2021 to 2026 record, taken as one rate for the six years, times the ship transits "
             "expected in that sector in that year.",
    "tight": "Where the record supports more than one estimate of a figure, the contractor reports the one the whole "
             "record supports most tightly.",
    "scheme": "From 0001 UTC on 1 July 2025 northbound through traffic shall not use the Carrick inshore route and "
              "shall use the northbound inshore lane of the Dunmore Lane scheme.",
}


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.4, leading=12.8, spaceAfter=5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=13.0, leading=16.2,
                        spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.2, leading=13.2,
                        spaceBefore=8, spaceAfter=3, keepWithNext=1)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.6, leading=10.6)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.6, leading=10.6)
    return body, h1, h2, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA0AB")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


# ---------------------------------------------------------------------------------------------- the handbook
def handbook(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    issues = [["Issue", "Date", "Change"],
              ["3.0", "January 2019", "Service region extended to the northern North Sea; partner scenes added"],
              ["4.0", "October 2021", "Alert file layout revised; contrast class added to each alert"],
              ["4.1", "June 2022", "Delivery portal moved to the customer gateway; scene catalogue monthly"],
              ["4.2", "March 2024", "Ground segment replaced; platforms renamed (section 1.2); re-processing "
                                    "of the archive (section 3.4)"]]
    sats = [["Satellite", "Name until 29 February 2024", "Name from 1 March 2024", "Pass over the Calder area (UTC)"],
            ["Morning platform", "NS-RA1", "NSR-1A", "about 05:50, on the days the orbit covers the area"],
            ["Evening platform", "NS-RA2", "NSR-1B", "about 17:40, on the days the orbit covers the area"],
            ["Partner scenes", "TERRAVUE-3, TERRAVUE-4", "unchanged", "tasked at other times, as available"]]
    desk = [["Need", "Where", "Hours"],
            ["Alert not received, portal fault", "Service desk, +44 1224 860 310, option 1", "24 hours"],
            ["Question on a delivered alert", "Service desk, option 2 (duty interpreter)", "24 hours"],
            ["Area of interest or contract change", "Account manager, North Sea customers", "Office hours"],
            ["Archive request or re-delivery", "Customer gateway, Requests tab", "Next working day"]]
    s = [
        Paragraph(WD.SERVICE.upper() + " | MARITIME SURVEILLANCE", h2),
        Paragraph("Oil Spill Detection Service: Product Description", h1),
        p("Document NOS-OSD-PD, issue 4.2, March 2024. Applies to all customer areas of interest in the North Sea "
          "service region. This issue supersedes issue 4.1 and is issued to every subscriber with an active area "
          "of interest."),
        _grid(issues, [16, 30, 124], cell, hdr),
        Spacer(1, 4),
        Paragraph("0. Scope", h2),
        p("0.1 This description sets out what the oil spill detection service delivers, how alerts and the scene "
          "catalogue are formatted, the service levels and how subscribers reach the service desk. It does not "
          "cover the vessel detection or ice services, which have their own product descriptions."),
        p("0.2 Terms used: an area of interest (AOI) is a sea area agreed with the subscriber and held under an AOI "
          "number; a scene is one radar acquisition over an AOI; an alert is a dark feature the service reports "
          "from a scene; the subscriber is the organisation that holds the subscription for an AOI."),
        Paragraph("1. The service", h2),
        p("1.1 The service acquires radar (SAR) scenes over each customer area of interest (AOI), "
          "examines every scene for dark features on the sea surface and delivers each feature it reports as an "
          "alert within three hours of acquisition."),
        p("1.2 Scenes come from the service's two platforms on fixed passes and from partner scenes tasked at other "
          "times. The platforms were renamed on 1 March 2024 when the service's ground segment was replaced; the "
          "satellites and their orbits are unchanged."),
        _grid(sats, [34, 40, 36, 62], cell, hdr),
        Spacer(1, 6),
        p("1.3 Every scene acquired over an AOI is listed in the scene catalogue with its wind speed, from the "
          "service's own wind retrieval at the scene centre, and whether it is usable for oil."),
        p("1.4 Partner scenes are tasked by the service when a partner satellite's orbit and order book allow. The "
          "service does not guarantee a number of scenes in any month; the catalogue is the record of what was "
          "acquired."),
        Paragraph("2. Detection", h2),
        p("2.1 Oil damps the short surface waves that return the radar signal, so a slick appears as an area darker "
          "than the sea around it. The contrast depends on the wind. In calm conditions the whole sea is dark; in "
          "strong winds the slick is broken up and mixed into the water column."),
        p("2.2 " + LITERAL["window"] + " Features are not reported from scenes that are not usable for oil. Where the "
          "wind retrieval fails, the scene's usability is set by the analyst from the neighbouring scenes and the "
          "forecast wind."),
        p("2.3 " + LITERAL["pdet"] + " This figure comes from the service's validation campaign against aircraft "
          "overflights within 30 minutes of acquisition (2019 to 2021, all North Sea AOIs). Detection does not "
          "depend materially on the feature's size above 0.1 km2 or on the platform."),
        p("2.4 Not every dark feature is oil. Natural surface films, wind shadow behind headlands, rain cells, "
          "upwelling and current fronts can produce dark features that the radar alone does not distinguish from "
          "oil. These features are more frequent at low wind speeds. The service reports every dark feature it "
          "detects in a usable scene."),
        p("2.5 A feature is reported once. When a later scene shows a feature at a position consistent with the "
          "drift of an earlier alert, the service links it to that alert and does not deliver it again."),
        p("2.6 Each scene is examined by a trained interpreter on the service's review screen, with the automatic "
          "dark-feature screening as an aid. Interpreters work in shifts covering every acquisition, day and night, "
          "and every alert is checked by a second interpreter before it is released."),
        Paragraph("3. Deliveries", h2),
        p("3.1 Alerts are delivered as CSV files, one row per alert, giving the delivery reference, the alert's "
          "identifier (the scene's identifier and the feature's number in that scene), the area of interest, the "
          "scene, the time of acquisition, the feature's centre in WGS84 and its area in square kilometres, and a "
          "class for the feature's contrast (A, high contrast and sharp edges; B, lower contrast or diffuse edges). "
          "Times are ISO 8601 with their offset."),
        p("3.2 When an archive is re-processed after a software release, alerts may be delivered again under the "
          "same alert id with re-measured areas. The alert id identifies the feature; a repeated id is the same "
          "feature."),
        p("3.3 The scene catalogue is delivered monthly and on request, one row per scene acquired over the area, "
          "with its platform, the wind retrieved at the scene and whether it is usable for oil."),
        p("3.4 After the ground segment was replaced in March 2024 the archive from 2021 was re-processed with the "
          "new software. Subscribers received the re-processed alerts in the normal delivery files, marked with a "
          "re-processing delivery reference."),
        p("3.5 Files are UTF-8 with a header row and a comma separator. A delivery that fails the portal's checks is "
          "held and re-sent; the subscriber is told by e-mail within the hour."),
        Paragraph("4. Service levels", h2),
        p("4.1 Alert delivery within three hours of acquisition for 95 per cent of scenes in each calendar month. "
          "Scene catalogue completeness 100 per cent. The service desk is staffed 24 hours."),
        p("4.2 The service does not attribute features to vessels and does not confirm oil. Confirmation is the "
          "customer's, by aircraft or vessel."),
        p("4.3 Service credits for late delivery are set in the subscription agreement and are claimed through the "
          "account manager within one month of the delivery concerned."),
        Paragraph("5. Contacts", h2),
        _grid(desk, [62, 72, 36], cell, hdr),
        Spacer(1, 6),
        p("5.1 When reporting a fault, give the AOI number, the scene identifier if known and the delivery reference. "
          "The duty interpreter can describe what was seen in a scene but cannot re-examine a scene after release "
          "except under an archive request."),
        Paragraph("6. Data use and retention", h2),
        p("6.1 Alerts and the scene catalogue are licensed to the subscriber for its own surveillance, enforcement "
          "and reporting, including disclosure to a court or a flag state. Scenes themselves are not delivered under "
          "this product and are ordered separately."),
        p("6.2 The service keeps every scene, alert and catalogue row for ten years. The subscriber's own copies are "
          "its own records from the time of delivery."),
    ]
    O.build(os.path.join(out, F["handbook"]), s, title="Oil Spill Detection Service: Product Description",
            author="Northsat Ocean Services", subject="Oil spill detection service, product description issue 4.2",
            footer="NOS-OSD-PD issue 4.2", created=dt.datetime(2024, 3, 11, 10, 22, 0, tzinfo=GMT),
            modified=dt.datetime(2024, 3, 18, 15, 6, 0, tzinfo=GMT))


# ---------------------------------------------------------------------------------------------- the manual
def manual(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    revs = [["Revision", "Date", "Change"],
            ["8", "December 2020", "First issue under contract %s; pollution surveillance moved to %s" % (
                WD.CONTRACT, WD.ORG)],
            ["9", "February 2023", "C2 appearance code table; C5 matching desk and the shifted-date runs set out; "
                                   "C7 weather minima revised"]]
    codes = [["Code", "Appearance", "Thickness (micrometres)"],
             ["1", "Sheen (silvery or grey)", "0.04 to 0.30"],
             ["2", "Rainbow", "0.30 to 5.0"],
             ["3", "Metallic", "5.0 to 50"],
             ["4", "Discontinuous true colour", "50 to 200"],
             ["5", "Continuous true colour", "over 200"]]
    lines = [["Report", "To", "When"],
             ["POLREP (pollution report)", "Calder Coastguard operations room", "As soon as a find is confirmed "
                                                                                 "on patrol or verification"],
             ["Sortie report", "Head of Flight Operations", "Within two hours of landing"],
             ["Vessel named by the desk", "the Agency's enforcement team", "The next working day"],
             ["Monthly return", "the Agency's Counter-Pollution Branch", "By the fifth working day of the month"]]
    s = [
        Paragraph(WD.ORG.upper() + " | CONTRACT " + WD.CONTRACT, h2),
        Paragraph("Aircraft Operations Manual, Part C: Pollution Surveillance", h1),
        p("Revision 9, approved by %s, Contract Manager, 6 February 2023. Supersedes revision 8 (2020). Part C "
          "applies to every crew member and analyst working on the %s surveillance contract." % (P["head"],
                                                                                                 WD.AGENCY)),
        _grid(revs, [20, 30, 120], cell, hdr),
        Spacer(1, 4),
        Paragraph("C0. Scope and background", h2),
        p("C0.1 %s flies the oil-pollution surveillance of the Calder Approaches for the %s under contract %s. The "
          "company holds the satellite radar subscription for the seven surveillance sectors, runs the ship-matching "
          "desk and operates two patrol aircraft from %s." % (WD.ORG, WD.AGENCY, WD.CONTRACT, WD.BASE)),
        p("C0.2 The contract pairs two sensors. The satellite radar sees through cloud and darkness, and its fixed "
          "passes come early in the morning and early in the evening. The aircraft fly in daylight, when the "
          "observers can see a slick, photograph it, grade its appearance and look for a vessel close to it, and when "
          "a low approach to a ship is safe. That is why patrols fly by day and the radar watches by night. Ships do "
          "not keep to either pattern: discharges are made at any hour of the day or night."),
        p("C0.3 Part A of this manual covers general flight operations and Part B the aircraft; where Part C is "
          "silent, Parts A and B apply."),
        Paragraph("C1. Patrols", h2),
        p("C1.1 The company flies daylight patrols over its seven sectors from %s with the aircraft Calder 1 and "
          "Calder 2. A further aircraft is chartered from another operator when both are committed or one is "
          "unserviceable. Patrols are flown between 08:00 and 16:00 UTC at 1,500 to 3,000 ft." % WD.BASE),
        p("C1.2 Each patrol is entered in the patrol flight log with the sector, take-off, the time on task over "
          "the sector and landing. One sortie flies one sector."),
        p("C1.3 The number of patrols a sector receives is set each year by the contract's tasking rules."),
        p("C1.4 The crew is a pilot, a second pilot and one observer. The observer's station has the sensor "
          "console and the photographic kit; the second pilot keeps the navigation log."),
        Paragraph("C2. Observer procedures", h2),
        p("C2.1 The observer searches the sector with the side-looking radar, the infrared and ultraviolet "
          "scanners and by eye. " + LITERAL["sight"] + " This figure is from the sighting trials of 2018 "
          "and is reviewed at each revision of this part."),
        p("C2.2 Each slick found is entered in the slick tracking log with its position, its appearance under the "
          "Bonn Agreement Oil Appearance Code and an estimate of its length. Lengths may be entered in kilometres or "
          "nautical miles."),
        _grid(codes, [18, 80, 50], cell, hdr),
        Spacer(1, 6),
        p("C2.3 " + LITERAL["return"] + " The return leg passes between one and three and a half hours after the "
          "find, depending on the sector's shape and the patrol's track."),
        p("C2.4 Photographs are taken of every find from at least two directions, with the aircraft's position "
          "shown, and are kept with the sortie report. A vessel near a find is photographed so that its name and "
          "port of registry can be read."),
        Paragraph("C3. Tracking a find", h2),
        p("C3.1 " + LITERAL["track"] + " Each check is a row of the slick tracking log under the find's reference, "
          "with the scene id, the time of the scene and the hours since the find."),
        p("C3.2 Scenes that are not usable for oil are not checked. The return leg is entered as a check in the "
          "same way."),
        p("C3.3 The tracking log is closed 48 hours after the find."),
        Paragraph("C4. Verification flights", h2),
        p("C4.1 When an aircraft and crew are available the duty officer tasks a flight to a radar alert. The "
          "flight reaches the alert's drifted position some hours after the scene. The crew records OIL when oil is "
          "found on the surface and NIL when nothing is found. A sample is taken where the sea state allows."),
        p("C4.2 Verification flights are logged in the verification flights record with the alert id, the time on "
          "scene and the hours after the scene."),
        Paragraph("C5. The ship-matching desk", h2),
        p("C5.1 For each radar alert the duty analyst runs the AIS matching tool. The tool back-tracks the feature "
          "along its surface drift from the scene to the first ship track it meets, with no time limit, and names "
          "that vessel, with its passage time recorded as the track gives it. Where the back-track meets no track, "
          "the tool names none."),
        p("C5.2 Each run is repeated with the search date moved by 1 to 10 days either way (twenty further runs), "
          "as required by the Agency's 2019 audit of the matching tool. All runs are kept in the matching runs "
          "record, with the vessel's MMSI and the time it passed."),
        p("C5.3 A vessel named by the tool is entered in the pollution register for follow-up by the Agency's "
          "enforcement team. The tool does not see vessels that were not transmitting on AIS."),
        Paragraph("C6. Safety", h2),
        p("C6.1 Patrols are not flown below a cloud base of 1,000 ft or in visibility under 5 km. A descent to "
          "photograph a vessel is made no lower than 500 ft and never across the vessel's bow."),
        p("C6.2 Each aircraft carries a life raft, immersion suits for the crew and a personal locator beacon for "
          "each crew member. A sortie more than 40 nm from the coast is flown with flight following by the "
          "coastguard operations room."),
        p("C6.3 Any incident or near miss is reported through the company's safety reporting scheme within 24 hours."),
        Paragraph("C7. Reporting lines", h2),
        _grid(lines, [44, 60, 66], cell, hdr),
        Spacer(1, 6),
        p("C7.1 The Contract Manager is the company's point of contact with the Agency for the tasking rules and "
          "any change to them. Operational questions during a sortie go to the coastguard operations room."),
        Paragraph("C8. Records", h2),
        p("C8.1 The patrol flight log, the slick tracking log, the verification flights record and the matching "
          "runs record are kept by the company's surveillance analyst (%s) and exported for the annual review with "
          "the Agency." % P["analyst"]),
        p("C8.2 Records are kept for seven years. A record is corrected by a new entry that refers to the old one; "
          "entries are never deleted."),
    ]
    O.build(os.path.join(out, F["manual"]), s, title="Aircraft Operations Manual, Part C: Pollution Surveillance",
            author=P["ops"], subject="Pollution surveillance procedures, revision 9",
            footer="AOM Part C rev 9 | %s" % WD.ORG, created=dt.datetime(2023, 1, 24, 9, 41, 0, tzinfo=GMT),
            modified=dt.datetime(2023, 2, 6, 14, 12, 0, tzinfo=GMT), producer="LibreOffice 7.4")


# ---------------------------------------------------------------------------------------------- the notice
def notice(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    pts = [["Point", "Latitude", "Longitude", "Description"],
           ["A", "54 52.40 N", "001 04.10 W", "northbound inshore lane, southern limit, west side"],
           ["B", "54 52.40 N", "000 58.60 W", "northbound inshore lane, southern limit, east side"],
           ["C", "55 03.90 N", "000 49.20 W", "northbound inshore lane, northern limit, east side"],
           ["D", "55 03.90 N", "000 54.70 W", "northbound inshore lane, northern limit, west side"],
           ["E", "54 49.80 N", "001 07.30 W", "Carrick inshore route, northern boundary, landward end"]]
    sep = [["Point", "Latitude", "Longitude", "Description"],
           ["F", "54 52.40 N", "000 57.80 W", "separation zone, southern limit, west side"],
           ["G", "54 52.40 N", "000 56.90 W", "separation zone, southern limit, east side"],
           ["H", "55 03.90 N", "000 47.50 W", "separation zone, northern limit, east side"],
           ["J", "55 03.90 N", "000 48.40 W", "separation zone, northern limit, west side"]]
    rep = [["Reporting point", "Position", "Report"],
           ["CA1 (Carrick south)", "54 47.0 N 001 09.5 W", "Ships entering the Carrick inshore route"],
           ["DM1 (Dunmore south)", "54 51.5 N 000 59.0 W", "Ships entering the northbound inshore lane"],
           ["DM2 (Dunmore north)", "55 05.0 N 000 50.5 W", "Ships leaving the scheme to the north"]]
    s = [
        Paragraph("NOTICE TO MARINERS No. 14 of 2025", h2),
        Paragraph("Calder Approaches: Traffic Separation Scheme and the Carrick Inshore Route", h1),
        p("Issued 2 June 2025 by the Calder Approaches harbour authorities and the %s. In force from 1 July 2025. "
          "This notice replaces Notice to Mariners No. 6 of 2025 (consultation)." % WD.AGENCY),
        Spacer(1, 4),
        Paragraph("1. Notice", h2),
        p("1.1 " + LITERAL["scheme"] + " The northbound inshore lane lies within the Dunmore Lane scheme between "
          "the points below (WGS84)."),
        _grid(pts, [14, 30, 30, 96], cell, hdr),
        Spacer(1, 6),
        p("1.2 The Carrick inshore route remains available to southbound traffic and to vessels bound to or from "
          "Ravensby and the Carrick anchorages."),
        p("1.3 Rule 10 of the International Regulations for Preventing Collisions at Sea applies to the scheme."),
        p("1.4 A separation zone divides the northbound inshore lane from the existing northbound lane of the "
          "scheme, between the points below. Ships shall not enter the separation zone except in an emergency or "
          "to cross the scheme."),
        _grid(sep, [14, 30, 30, 96], cell, hdr),
        Spacer(1, 6),
        Paragraph("2. Background", h2),
        p("2.1 The Carrick inshore route runs close to the Carrick shoals and the approaches to Ravensby. The "
          "consultation of early 2025 (Notice No. 6 of 2025) proposed moving northbound through traffic offshore "
          "into a new lane of the Dunmore Lane scheme, to separate it from local traffic and to keep deep-draught "
          "ships clear of the shoals. The responses received are summarised in the consultation report, available "
          "from the harbour authorities on request."),
        Paragraph("3. Ship reporting", h2),
        p("3.1 Ships of 300 gross tonnage and above using the scheme or the Carrick inshore route shall report to "
          "Calder Approaches Vessel Traffic Service on VHF channel 14 at the reporting points below, giving name, "
          "call sign, position, destination and any defect."),
        _grid(rep, [40, 44, 86], cell, hdr),
        Spacer(1, 6),
        p("3.2 The Vessel Traffic Service gives traffic information and may give navigational warnings. It does not "
          "direct the navigation of ships."),
        Paragraph("4. AIS lane codes", h2),
        p("4.1 From 1 July 2025 the AIS monitoring service reports transits under new lane codes. The former Carrick "
          "northbound lane code is withdrawn; the new northbound inshore lane is reported as DML-NI."),
        Paragraph("5. Exemptions", h2),
        p("5.1 Fishing vessels engaged in fishing, vessels under 20 m in length, sailing vessels and vessels engaged "
          "in survey or buoy work may use the Carrick inshore route northbound. Vessels restricted in their ability "
          "to manoeuvre shall inform the Vessel Traffic Service before entering the route."),
        Paragraph("6. Charts and publications", h2),
        p("6.1 Charts affected: CA 1191, CA 1234, CA 2567. New editions will be published in the third quarter of "
          "2025. Until then mariners should plot the scheme from the positions in this notice."),
        p("6.2 Sailing directions for the Calder Approaches, chapter 3, and the list of radio signals, volume 6, "
          "will be amended in the next weekly edition of notices."),
        Paragraph("7. Cancellation and enquiries", h2),
        p("7.1 This notice will be cancelled when the new chart editions are published."),
        p("7.2 Enquiries to the Calder Approaches Vessel Traffic Service, channel 14, or to the harbour master's "
          "office at Ravensby during office hours."),
    ]
    O.build(os.path.join(out, F["notice"]), s, title="Notice to Mariners No. 14 of 2025",
            author="Calder Approaches VTS", subject="Traffic separation scheme from 1 July 2025",
            footer="NtM 14/2025", created=dt.datetime(2025, 5, 28, 11, 5, 0, tzinfo=BST),
            modified=dt.datetime(2025, 6, 2, 8, 47, 0, tzinfo=BST))


# ---------------------------------------------------------------------------------------------- the tasking rules
def policy(out):
    path = os.path.join(out, F["policy"])
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10.5)
    para = doc.add_paragraph

    def table(rows):
        t = doc.add_table(rows=len(rows), cols=len(rows[0]))
        t.style = "Table Grid"
        for i, r in enumerate(rows):
            for j, c in enumerate(r):
                t.cell(i, j).text = c
                if i == 0:
                    for run in t.cell(i, j).paragraphs[0].runs:
                        run.bold = True
        para("")

    doc.add_heading("Contract %s, Schedule 4: Tasking Rules 2027" % WD.CONTRACT, level=1)
    para("Aerial and satellite oil-pollution surveillance of the Calder Approaches. Issued by the %s, "
         "Counter-Pollution Branch, to %s (the contractor). Issue 7, 9 December 2026. Recipient: %s, Contract "
         "Manager." % (WD.AGENCY, WD.ORG, P["head"]))
    table([["Issue", "Date", "Change"],
           ["5", "December 2024", "Tasking rules for 2025"],
           ["6", "December 2025", "Tasking rules for 2026; sector register reference updated after the July 2025 "
                                  "traffic scheme"],
           ["7", "December 2026", "Tasking rules for 2027; reporting dates in section 6 aligned with the monthly "
                                  "return"]])
    doc.add_heading("1. Purpose and status", level=2)
    para("1.1 These rules set how often the contractor's aircraft patrol each of the seven surveillance sectors "
         "under the contract. Satellite radar covers every sector whatever its tier, and aircraft respond to radar "
         "alerts in every sector when available.")
    para("1.2 Each sector's tier follows the genuine oil discharges it is expected to see in the year.")
    para("1.3 These rules form part of the contract. Where they differ from the contractor's own operations manual, "
         "these rules apply. They replace the tasking rules for 2026 (issue 6) from 1 January 2027.")
    doc.add_heading("2. Tiers", level=2)
    para("2.1 " + LITERAL["tiers"])
    para("2.2 " + LITERAL["year"] + " A weekly patrol is one sortie over the sector each week; a daily patrol one "
         "sortie each day, weather permitting.")
    para("2.3 The contractor proposes each sector's tier for the year with the working behind it by 15 January. The "
         "Counter-Pollution Branch confirms the tiers or asks for changes within ten working days. Patrols continue "
         "at the previous year's tiers until the tiers are confirmed.")
    para("2.4 A sortie lost to weather or to an unserviceable aircraft is flown at the next opportunity in the same "
         "week where the tier allows; it is not carried into the following week.")
    doc.add_heading("3. Definitions", level=2)
    para("3.1 " + LITERAL["count"])
    para("3.2 " + LITERAL["genuine"] + " Discharges from offshore installations are reported under the "
         "installation regime and are not part of these rules.")
    para("3.3 A sector is the sea area listed under its code in the sector register.")
    para("3.4 A patrol is a sortie flown over one sector with a crew able to search, photograph and report. A "
         "verification flight is a sortie tasked to a radar alert.")
    para("3.5 " + LITERAL["basis"])
    para("3.6 " + LITERAL["tight"])
    doc.add_heading("4. Response to radar alerts", level=2)
    para("4.1 The contractor's duty officer reviews every radar alert as it is delivered and tasks a verification "
         "flight when an aircraft and crew are available. A verification flight does not "
         "count as a patrol of the sector.")
    para("4.2 Every alert is run through the ship-matching desk, whether or not a flight is tasked, and any vessel "
         "named is passed to the Agency's enforcement team.")
    doc.add_heading("5. Aircraft and crews", level=2)
    para("5.1 The contractor provides two patrol aircraft equipped to the contract's sensor specification and "
         "crews qualified under its operations manual. A chartered aircraft may stand in when both are committed or "
         "one is unserviceable, provided it carries an observer qualified under the manual.")
    para("5.2 Planned maintenance is scheduled so that one aircraft is available on every day of the year.")
    doc.add_heading("6. Reporting", level=2)
    para("6.1 Each find on patrol or verification is reported to the Calder Coastguard operations room as a "
         "pollution report as soon as it is confirmed.")
    para("6.2 The contractor sends the Counter-Pollution Branch a monthly return by the fifth working day of the "
         "following month: sorties flown and lost by sector, finds, alerts received and verified, and vessels "
         "named.")
    para("6.3 The contractor exports its patrol, tracking, verification and matching records with the radar "
         "service's deliveries for the annual review each January.")
    doc.add_heading("7. Changes during the year", level=2)
    para("7.1 A sector may be moved between tiers during the year after a major incident, at the Branch's request "
         "or on the contractor's proposal with the Branch's agreement. A change takes effect from the Monday after it "
         "is agreed.")
    doc.add_heading("8. Contacts", level=2)
    table([["Role", "Organisation", "Contact"],
           ["Contract Manager", WD.ORG, P["head"]],
           ["Head of Flight Operations", WD.ORG, P["ops"]],
           ["Surveillance analyst (matching desk and records)", WD.ORG, P["analyst"]],
           ["Contract officer", WD.AGENCY + ", Counter-Pollution Branch", "Branch duty desk"],
           ["Operations room (24 hours)", WD.AGENCY, "Calder Coastguard, VHF 16 or by telephone"]])
    doc.core_properties.author = "CCA Counter-Pollution Branch"
    doc.save(path)
    postprocess.normalize_docx(path, "CCA Counter-Pollution Branch", P["head"], "2026-11-30T10:12:00Z",
                               "2026-12-09T16:31:00Z", revision=5, total_time=71, seed="task33-policy",
                               title="Contract %s, Schedule 4: Tasking Rules 2027" % WD.CONTRACT, company=WD.AGENCY)


# ---------------------------------------------------------------------------------------------- the register
def register(out):
    path = os.path.join(out, F["register"])
    wb = Workbook()
    ws = wb.active
    ws.title = "Sectors"
    hdr = ["Sector code", "Sector", "Radar service name", "Radar AOI", "Area (km2)", "Distance from base (nm)",
           "AIS lanes to 30 Jun 2025", "AIS lanes from 1 Jul 2025"]
    ws.append(["%s: sector register, contract %s" % (WD.ORG, WD.CONTRACT)])
    ws.append(["Kept by %s. Last reviewed December 2026." % P["analyst"]])
    ws.append([])
    ws.append(hdr)
    for k in WD.KEYS:
        code, aoi, name, sname, area, dist = WD.SECTORS[k]
        old = ", ".join(o for o, _, _ in WD.LANES[k])
        new = ", ".join(n for _, n, _ in WD.LANES[k] if n) + (", " + WD.TSS_LANE if k == "DU" else "")
        ws.append([code, name, sname, aoi, area, dist, old, new])
    ws["A1"].font = Font(bold=True, size=12)
    for c in ws[4]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="D9E2EC")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for col, w in zip("ABCDEFGH", (12, 18, 24, 11, 11, 13, 22, 24)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A5"
    wb.save(path)


OFFICE = [(F["register"], P["analyst"], P["analyst"], "2019-04-02T09:14:00Z", "2026-12-14T11:52:37Z")]


def write_all(out):
    handbook(out)
    manual(out)
    notice(out)
    policy(out)
    register(out)
