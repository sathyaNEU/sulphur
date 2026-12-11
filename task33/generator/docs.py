"""The documents and the workbook in target/, beside the exports pack.py writes:

  radar_service_handbook.pdf       the radar service's product description
  aircraft_operations_manual.pdf   the unit's operations manual, pollution surveillance part
  notice_to_mariners_2025_14.pdf   the July 2025 traffic separation scheme
  patrol_policy_2027.docx          the unit's patrol policy for 2027 (the governing document)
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
    sats = [["Satellite", "Name until 29 February 2024", "Name from 1 March 2024", "Pass over the Calder area (UTC)"],
            ["Morning platform", "NS-RA1", "NSR-1A", "about 05:50, on the days the orbit covers the area"],
            ["Evening platform", "NS-RA2", "NSR-1B", "about 17:40, on the days the orbit covers the area"],
            ["Partner scenes", "TERRAVUE-3, TERRAVUE-4", "unchanged", "tasked at other times, as available"]]
    s = [
        Paragraph(WD.SERVICE.upper() + " | MARITIME SURVEILLANCE", h2),
        Paragraph("Oil Spill Detection Service: Product Description", h1),
        p("Document NOS-OSD-PD, issue 4.2, March 2024. Applies to all customer areas of interest in the North Sea "
          "service region."),
        Spacer(1, 4),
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
        Paragraph("3. Deliveries", h2),
        p("3.1 Alerts are delivered as CSV files, one row per alert: the delivery reference, the alert's identifier "
          "(the scene's identifier and the feature's number in that scene), the area of interest, the scene, the "
          "time of acquisition, the feature's centre in WGS84 and its area in square kilometres, and a class for the "
          "feature's contrast (A, high contrast and sharp edges; B, lower contrast or diffuse edges). Times are ISO "
          "8601 with their offset."),
        p("3.2 When an archive is re-processed after a software release, alerts may be delivered again under the "
          "same alert id with re-measured areas. The alert id identifies the feature; a repeated id is the same "
          "feature."),
        p("3.3 The scene catalogue is delivered monthly and on request, one row per scene acquired over the area, "
          "with its platform, the wind retrieved at the scene and whether it is usable for oil."),
        Paragraph("4. Service levels", h2),
        p("4.1 Alert delivery within three hours of acquisition for 95 per cent of scenes in each calendar month. "
          "Scene catalogue completeness 100 per cent. The service desk is staffed 24 hours."),
        p("4.2 The service does not attribute features to vessels and does not confirm oil. Confirmation is the "
          "customer's, by aircraft or vessel."),
    ]
    O.build(os.path.join(out, F["handbook"]), s, title="Oil Spill Detection Service: Product Description",
            author="Northsat Ocean Services", subject="Oil spill detection service, product description issue 4.2",
            footer="NOS-OSD-PD issue 4.2", created=dt.datetime(2024, 3, 11, 10, 22, 0, tzinfo=GMT),
            modified=dt.datetime(2024, 3, 18, 15, 6, 0, tzinfo=GMT))


# ---------------------------------------------------------------------------------------------- the manual
def manual(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    codes = [["Code", "Appearance", "Thickness (micrometres)"],
             ["1", "Sheen (silvery or grey)", "0.04 to 0.30"],
             ["2", "Rainbow", "0.30 to 5.0"],
             ["3", "Metallic", "5.0 to 50"],
             ["4", "Discontinuous true colour", "50 to 200"],
             ["5", "Continuous true colour", "over 200"]]
    s = [
        Paragraph(WD.AGENCY.upper() + " | " + WD.ORG.upper(), h2),
        Paragraph("Aircraft Operations Manual, Part C: Pollution Surveillance", h1),
        p("Revision 9, approved by %s, Head of Unit, 6 February 2023. Supersedes revision 8 (2020)." % P["head"]),
        Spacer(1, 4),
        Paragraph("C1. Patrols", h2),
        p("C1.1 The unit flies daylight patrols over its seven sectors from %s with the aircraft Calder 1, Calder 2 "
          "and Calder 3. A further aircraft may be hired when two of the three are unserviceable. Patrols are "
          "flown between 08:00 and 16:00 UTC at 1,500 to 3,000 ft." % WD.BASE),
        p("C1.2 Each patrol is entered in the patrol flight log with the sector, take-off, the time on task over "
          "the sector and landing. One sortie flies one sector."),
        p("C1.3 The number of patrols a sector receives is set each year by the patrol policy."),
        Paragraph("C2. Observer procedures", h2),
        p("C2.1 The observer searches the sector with the side-looking radar, the infrared and ultraviolet "
          "scanners and by eye. " + LITERAL["sight"] + " This figure is from the unit's sighting trials of 2018 "
          "and is reviewed at each revision of this part."),
        p("C2.2 Each slick found is entered in the slick tracking log with its position, its appearance under the "
          "Bonn Agreement Oil Appearance Code and an estimate of its length. Lengths may be entered in kilometres or "
          "nautical miles."),
        _grid(codes, [18, 80, 50], cell, hdr),
        Spacer(1, 6),
        p("C2.3 " + LITERAL["return"] + " The return leg passes between one and three and a half hours after the "
          "find, depending on the sector's shape and the patrol's track."),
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
        Paragraph("C5. The AIS matching run", h2),
        p("C5.1 For each radar alert the duty analyst runs the AIS matching tool. The tool back-tracks the feature "
          "along its surface drift from the scene and names the vessel whose AIS track passed upwind of the "
          "back-tracked position; where no track qualifies, it names none."),
        p("C5.2 Each run is repeated with the search date moved by 1 to 10 days either way (twenty further runs), "
          "as required by the 2019 audit of the matching tool. All runs are kept in the matching runs record, with "
          "the vessel's MMSI and the time it passed."),
        p("C5.3 A vessel named by the tool is entered in the pollution register for follow-up by the Agency's "
          "enforcement team. The tool does not see vessels that were not transmitting on AIS."),
        Paragraph("C6. Records", h2),
        p("C6.1 The patrol flight log, the slick tracking log, the verification flights record and the matching "
          "runs record are kept by the unit's analyst (%s) and exported for the annual review." % P["analyst"]),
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
    s = [
        Paragraph("NOTICE TO MARINERS No. 14 of 2025", h2),
        Paragraph("Calder Approaches: Traffic Separation Scheme and the Carrick Inshore Route", h1),
        p("Issued 2 June 2025 by the Calder Approaches harbour authorities and the %s." % WD.AGENCY),
        Spacer(1, 4),
        Paragraph("1. Notice", h2),
        p("1.1 " + LITERAL["scheme"] + " The northbound inshore lane lies within the Dunmore Lane scheme between "
          "the points below (WGS84)."),
        _grid(pts, [14, 30, 30, 96], cell, hdr),
        Spacer(1, 6),
        p("1.2 The Carrick inshore route remains available to southbound traffic and to vessels bound to or from "
          "Ravensby and the Carrick anchorages."),
        p("1.3 Rule 10 of the International Regulations for Preventing Collisions at Sea applies to the scheme."),
        Paragraph("2. AIS lane codes", h2),
        p("2.1 From 1 July 2025 the AIS monitoring service reports transits under new lane codes. The former Carrick "
          "northbound lane code is withdrawn; the new northbound inshore lane is reported as DML-NI."),
        Paragraph("3. Charts", h2),
        p("3.1 Charts affected: CA 1191, CA 1234, CA 2567. New editions will be published in the third quarter of "
          "2025."),
        p("3.2 Enquiries to the Calder Approaches Vessel Traffic Service, channel 14."),
    ]
    O.build(os.path.join(out, F["notice"]), s, title="Notice to Mariners No. 14 of 2025",
            author="Calder Approaches VTS", subject="Traffic separation scheme from 1 July 2025",
            footer="NtM 14/2025", created=dt.datetime(2025, 5, 28, 11, 5, 0, tzinfo=BST),
            modified=dt.datetime(2025, 6, 2, 8, 47, 0, tzinfo=BST))


# ---------------------------------------------------------------------------------------------- the policy
def policy(out):
    path = os.path.join(out, F["policy"])
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10.5)
    doc.add_heading("Aerial Surveillance Patrol Policy 2027", level=1)
    doc.add_paragraph("%s, %s. Owner: %s, Head of Unit. Approved 9 December 2026." % (WD.ORG, WD.AGENCY, P["head"]))
    doc.add_heading("1. Purpose", level=2)
    doc.add_paragraph("1.1 This policy sets how often the unit's aircraft patrol each of its seven surveillance "
                      "sectors. Satellite radar covers every sector whatever its tier, and aircraft respond to radar "
                      "alerts in every sector when available.")
    doc.add_paragraph("1.2 Each sector's tier follows the genuine oil discharges it is expected to see in the year.")
    doc.add_heading("2. Tiers", level=2)
    doc.add_paragraph("2.1 " + LITERAL["tiers"])
    doc.add_paragraph("2.2 " + LITERAL["year"] + " A weekly patrol is one sortie over the sector each week; a daily "
                      "patrol one sortie each day, weather permitting.")
    doc.add_heading("3. Definitions", level=2)
    doc.add_paragraph("3.1 " + LITERAL["count"])
    doc.add_paragraph("3.2 " + LITERAL["genuine"] + " Discharges from offshore installations are reported under the "
                      "installation regime and are not part of this policy.")
    doc.add_paragraph("3.3 A sector is the sea area listed under its code in the sector register.")
    doc.add_heading("4. Review", level=2)
    doc.add_paragraph("4.1 Tiers are set each December by the Head of Unit and reported to the Agency's operations "
                      "board in January. A sector may be moved between tiers during the year after a major "
                      "incident.")
    doc.core_properties.author = P["head"]
    doc.save(path)
    postprocess.normalize_docx(path, P["head"], P["ops"], "2026-11-30T10:12:00Z", "2026-12-09T16:31:00Z",
                               revision=5, total_time=71, seed="task33-policy", title="Aerial Surveillance Patrol "
                               "Policy 2027", company=WD.AGENCY)


# ---------------------------------------------------------------------------------------------- the register
def register(out):
    path = os.path.join(out, F["register"])
    wb = Workbook()
    ws = wb.active
    ws.title = "Sectors"
    hdr = ["Sector code", "Sector", "Radar service name", "Radar AOI", "Area (km2)", "Distance from base (nm)",
           "AIS lanes to 30 Jun 2025", "AIS lanes from 1 Jul 2025"]
    ws.append(["Calder Approaches Marine Pollution Unit: sector register"])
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
