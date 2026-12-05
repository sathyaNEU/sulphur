"""The three documents in target/, each exported by a word processor (officepdf.build, LibreOffice Writer): the
transport fund's sizing guidance for the Valley Gateways hubs (VG-2), the sign supplier's technical sheet for the car
park controllers, and the survey contractor's installation and data delivery report for the road counts. Each says
what its issuer decided or installed; none says how a quantity is estimated from the records."""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import officepdf as O  # noqa: E402
import render as R  # noqa: E402

BST = dt.timezone(dt.timedelta(hours=1))
GMT = dt.timezone.utc
FUND = "Upland Access Transport Fund"
SUPPLIER = "Tarnlite Signs Ltd"
CONTRACTOR = "Hallgarth Traffic Surveys Ltd"
PEOPLE = {"fund": "Claire Miller", "supplier": "Victor Wilkins", "survey": "Patrick Smith", "estates": "Gail Harris"}
FILES = {"guidance": "vg2_sizing_guidance.pdf", "controller": "tl82_tl86_controller_data_sheet.pdf",
         "survey": "atc_installation_and_delivery_report.pdf"}
GATEWAYS = [("Corvendale", "West", "Kelderby Lonning"), ("Corvendale", "East", "Corvendale Head road end"),
            ("Thrangill", "West", "Thrangill Mill yard"), ("Thrangill", "East", "Askerdale Station Road"),
            ("Wythebeck", "West", "Wythebeck Bottom"), ("Wythebeck", "East", "Haverholme Cross"),
            ("Stanraw", "West", "Stanraw Lane Foot"), ("Stanraw", "East", "Ellergarth Moor Gate")]

# the filed sentences the checks read back from the exported PDFs (positive controls and pins)
FILED = {
    "guidance": [
        "Each parking act at a honeypot car park is one arrival, since each becomes a shuttle journey from a hub; a "
        "car that parks at two honeypot car parks in a day counts twice.",
        "A season day is the mean over every day of the 2026 season, 4 May to 3 October 2026 inclusive.",
        "A day runs from 05:00 to 23:00.",
        "A visiting vehicle is any vehicle that enters the valley at a gateway and does not pass straight through, "
        "residents and service vehicles included.",
        "A vehicle passes straight through when it enters at one gateway and leaves at the other without stopping in "
        "the valley.",
        "A visiting vehicle counts at the gateway where it enters.",
        "The 2027 season is sized on the 2026 season as recorded, with no growth or response factor.",
        "A gateway receives one module for every full 500 users a season day, on the unrounded estimate, and three "
        "modules at most.",
    ],
    "controller": ["At each five-minute mark the controller writes the number of bays occupied at that moment to "
                   "its log.", "Sensor changes between marks drive the sign and are not retained."],
    "survey": ["Each row is one vehicle passing the site, with the time to the second and its direction of travel.",
               "The logger at site 06 was found on retrieval to be set to UTC"],
}


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.4, leading=12.9, spaceAfter=5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=13.0, leading=16.4,
                        spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.2, leading=13.4,
                        spaceBefore=8, spaceAfter=3, keepWithNext=1)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.4, leading=10.4)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.4, leading=10.4)
    return body, h1, h2, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA0AB")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def _p(text, style):
    return Paragraph(text, style)


# ------------------------------------------------------------------------------------------ the sizing guidance
def guidance(out):
    body, h1, h2, cell, hdr = _styles()
    g = FILED["guidance"]
    s = [
        _p(FUND.upper() + " | VALLEY GATEWAYS SCHEME", h2),
        _p("Sizing guidance for gateway hubs, 2027 season (VG-2)", h1),
        _p("Issued 14 October 2026 to the " + R.ORG + " | Case officer: " + PEOPLE["fund"] + " | Replaces VG-1 "
           "(draft, May 2026)", body),
        Spacer(1, 4),
        _p("1. Purpose", h2),
        _p("1.1 From the 2027 season the " + R.ORG + " closes its honeypot car parks to private cars on season days, "
           "and visits to them are made by shuttle from a hub at one of the valley gateways. The Fund pays for the "
           "hubs. This note sets how a hub is sized for the funding return, so that the eight candidate gateways of "
           "this round are sized on one basis.", body),
        _p("1.2 It applies to the eight candidate gateways listed in section 4. It does not cover the shuttle "
           "vehicles, which are funded under a separate line.", body),
        _p("2. What a hub is sized on", h2),
        _p("2.1 The honeypot car parks are the car parks the Trust's car park register marks as in the scheme.", body),
        _p("2.2 The design load is the car visits to a valley's honeypot car parks on a season day. " + g[0], body),
        _p("2.3 " + g[1] + " " + g[2], body),
        _p("2.4 A valley's load is apportioned to its two gateways in proportion to the visiting vehicles that enter "
           "the valley at each, measured over the Trust's road survey of 11 June to 2 September 2026 with each "
           "survey day counted once. " + g[3] + " " + g[4] + " " + g[5], body),
        _p("2.5 " + g[6], body),
        _p("3. Modules and the timetable", h2),
        _p("3.1 Hubs are built in modules of 120 bays. A hub user is one arrival apportioned to a gateway under 2.4. "
           + g[7], body),
        _p("3.2 The shuttle is timetabled to the busiest hour: the clock hour of the season's average day in which "
           "the valley's honeypot car parks take most arrivals, apportioned to the gateways by the same split. It is "
           "reported for gateways with two or more modules.", body),
        _p("3.3 Each estimate in the return is given with the range it could sit in. The Fund's panel reads the "
           "range beside the module lines; it does not change the module rule in 3.1.", body),
        _p("4. The candidate gateways", h2),
        _grid([["Valley", "End", "Candidate site"]] + [list(x) for x in GATEWAYS], [40, 22, 70], cell, hdr),
        Spacer(1, 6),
        _p("5. The return", h2),
        _p("5.1 The Trust submits the funding return by 15 January 2027 with its workings attached. The panel meets "
           "in February 2027 and confirms module numbers for construction over the winter of 2027.", body),
        _p("Annex A. Layout of the funding return", h2),
        _p("One row per candidate gateway, in the order of section 4:", body),
        _grid([["Column", "Content"],
               ["gateway", "the candidate site's name as in section 4"],
               ["valley, end", "as in section 4"],
               ["users_season_day", "hub users on a season day (3.1)"],
               ["users_low, users_high", "the range it could sit in (3.3)"],
               ["modules", "modules under 3.1"],
               ["busiest_hour_users", "users arriving in the busiest hour (3.2), for gateways with two or more "
                                      "modules; blank otherwise"],
               ["busiest_hour_low, busiest_hour_high", "the range it could sit in (3.3)"]], [55, 110], cell, hdr),
    ]
    O.build(os.path.join(out, FILES["guidance"]), s, title="Valley Gateways sizing guidance (VG-2)",
            author=PEOPLE["fund"], subject="Gateway hub sizing for the 2027 season",
            footer="VG-2 | " + FUND, created=dt.datetime(2026, 10, 14, 15, 12, 0, tzinfo=BST),
            modified=dt.datetime(2026, 10, 14, 15, 12, 0, tzinfo=BST),
            header=FUND + " | Valley Gateways", producer="LibreOffice 24.8")


# ------------------------------------------------------------------------------------------ the controller data sheet
def controller(out):
    body, h1, h2, cell, hdr = _styles()
    c = FILED["controller"]
    s = [
        _p(SUPPLIER.upper() + " | TECHNICAL DATA SHEET TD-41", h2),
        _p("TL-82 and TL-86 car park sign controllers: counting, logging and export", h1),
        _p("Issue 3, February 2025 | Prepared for the " + R.ORG + " estates team (" + PEOPLE["estates"] + ") | "
           "Author: " + PEOPLE["supplier"] + ", field engineer", body),
        _p("1. The installation", h2),
        _p("1.1 Each honeypot car park has one controller. A sensor in each marked bay reports the bay as occupied or "
           "free; the controller keeps the number of bays occupied and drives the roadside sign (SPACES or FULL, and "
           "the number of free bays on the TL-86 display) from it.", body),
        _p("1.2 The controllers report over the mobile network to the Trust's server. The car parks have no ticket "
           "machine, barrier or camera, and the controllers hold no such data.", body),
        _p("2. What the controller logs", h2),
        _p("2.1 " + c[0] + " Marks fall on the clock: 05:00, 05:05, 05:10 and so on.", body),
        _p("2.2 " + c[1], body),
        _p("2.3 The TL-82 logs from 05:00 to 23:00. The TL-86 logs around the clock.", body),
        _p("2.4 At 05:00 every day the controller re-reads every sensor and resets its count. A sensor that has stuck "
           "on overnight is cleared at the reset.", body),
        _p("3. The export", h2),
        _p("3.1 The Trust's server takes a nightly upload of each controller's log and writes one row per controller "
           "and mark: the controller's id, the site label held in the controller, the time of the mark in local time "
           "(UK clock), and the occupied count.", body),
        _p("3.2 The TL-82 writes the time as 2026-05-04 05:00:00 and the TL-86 as 04-May-2026 05:00.", body),
        _p("3.3 Site labels are entered on the controller's keypad at commissioning and may be shortened; the "
           "controller id is the reference for the site.", body),
        _p("4. Support", h2),
        _p("Faults: " + SUPPLIER + " service desk, quoting the controller id.", body),
    ]
    O.build(os.path.join(out, FILES["controller"]), s, title="TL-82 and TL-86 controllers: data sheet TD-41",
            author=PEOPLE["supplier"], subject="Car park sign controller counting, logging and export",
            footer="TD-41 issue 3 | " + SUPPLIER, created=dt.datetime(2025, 2, 18, 10, 26, 0, tzinfo=GMT),
            modified=dt.datetime(2025, 2, 18, 11, 3, 0, tzinfo=GMT),
            header=SUPPLIER + " | TD-41", producer="LibreOffice 24.2")


# ------------------------------------------------------------------------------------------ the survey report
def survey(out):
    body, h1, h2, cell, hdr = _styles()
    rows = [["Site", "Road", "Position", "Inbound (towards the valley) heads", "Counter", "Direction code"]]
    site_rows = []
    for v in R.SITES:
        for end, site in zip(("west", "east"), R.SITES[v]):
            west = end == "west"
            model = "MC-5" if site in R.COMPASS else "RX-2"
            code = ("compass heading, E or W" if site in R.COMPASS else "+ along chainage (west to east), - against")
            inbound = "east" if west else "west"
            site_rows.append([site, v + " valley road", end + " end, at the cattle grid", inbound, model, code])
    rows += sorted(site_rows)
    sv = FILED["survey"]
    s = [
        _p(CONTRACTOR.upper() + " | REPORT HTS-2611", h2),
        _p("Skelder Fells valley roads: automatic traffic counts, installation and data delivery", h1),
        _p("For the " + R.ORG + " | 14 September 2026 | Engineer: " + PEOPLE["survey"], body),
        _p("1. Commission", h2),
        _p("1.1 Twelve weeks of counts at both ends of the four valley roads, from Thursday 11 June to Wednesday 2 "
           "September 2026, recording 05:00 to 23:00 each day. Eight sites were installed on 10 June and retrieved "
           "on 3 September.", body),
        _p("1.2 The specification asked for a time and a direction for every vehicle. No number plate, vehicle "
           "class, speed or length was specified for this survey, and none is recorded.", body),
        _p("2. Sites", h2),
        _p("Each road has one site at each end, at the cattle grid where the road enters the valley. Chainage on each "
           "road runs from its west site to its east site.", body),
        _grid(rows, [12, 32, 38, 30, 16, 50], cell, hdr),
        Spacer(1, 6),
        _p("3. The data", h2),
        _p("3.1 One file per site. " + sv[0] + " Times are UK clock (British Summer Time) as set at installation.",
           body),
        _p("3.2 " + sv[1] + "; its times have not been altered.", body),
        _p("3.3 Both counter models were checked against a manual count of one hour at every site on installation "
           "day; every site agreed with the manual count to within two vehicles.", body),
        _p("4. Delivery", h2),
        _p("Files delivered to the Trust on 9 September 2026. Equipment recovered undamaged; site 04's tube was "
           "replaced on 22 July after a tractor strike and no hour was lost.", body),
    ]
    O.build(os.path.join(out, FILES["survey"]), s, title="Valley roads ATC: installation and data delivery",
            author=PEOPLE["survey"], subject="Automatic traffic counts, Skelder Fells valley roads, 2026",
            footer="HTS-2611 | " + CONTRACTOR, created=dt.datetime(2026, 9, 14, 9, 41, 0, tzinfo=BST),
            modified=dt.datetime(2026, 9, 14, 16, 7, 0, tzinfo=BST),
            header=CONTRACTOR + " | HTS-2611", producer="LibreOffice 24.8")


def write_all(out):
    guidance(out)
    controller(out)
    survey(out)
