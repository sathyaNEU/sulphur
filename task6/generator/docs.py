"""Brynmor's documents in target/, beside the exports pack.py writes:

  heating_service_standard_2027.pdf   the in-house heating service's standard from 1 January 2027 (the governing one)
  heat_lease_notice_of_expiry.pdf     the lessor's notice that the heat lease ends and Schedule A's boilers pass back
  heat_pump_grant_round_closure.docx  the programme manager's letter closing the heat-pump grant round

Each says what a thing is, never how a figure is estimated. The PDFs are exported by a word processor
(officepdf.build); the letter passes through postprocess.normalize_docx and both workbooks through
postprocess.normalize_ooxml in build.py.
"""
import datetime as dt
import os
import sys

from docx import Document
from docx.shared import Mm, Pt
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import officepdf as O  # noqa: E402
import world as WD  # noqa: E402
from world import C  # noqa: E402

F = WD.FILES
ORG = WD.ORG
PEOPLE = WD.PEOPLE
UTC = dt.timezone.utc
# (file, creator, last saved by, created, modified): the workbooks normalised in build.py
OFFICE = [
    (F["schedule"], "Tanllwyth Asset Management", PEOPLE["lessor"], "2026-10-19T09:41:00Z", "2026-12-14T15:22:37Z"),
    (F["kpi"], "Corsfryn Contract Reporting", "Corsfryn Contract Reporting", "2026-02-03T08:15:00Z",
     "2027-01-06T10:04:51Z"),
]
DOCX = (F["grant"], PEOPLE["hp"], PEOPLE["hp"], "2027-01-05T09:12:00Z", "2027-01-05T11:47:00Z")
# the filed sentences the pinning list homes, held verbatim for checks.py and verify.py
LITERAL = {
    "scope": "From 1 January 2027 the in-house heating service carries out three kinds of work in our homes: the "
             "replacement of a boiler that breaks down beyond repair, where the boiler is one of those that pass to "
             "the Council when the Tanllwyth heat lease ends; the repairs raised by the year's gas safety checks; "
             "and fault call-outs on the Council's heat pumps.",
    "condemned": "A boiler condemned as unsafe and taken out counts as one that has broken down beyond repair.",
    "owned": "The replacement of the Council's own boilers stays with the capital works programme and its "
             "installer, and is not work of the heating service.",
    "repair": "A gas safety check raises one repair job for each defect it records.",
    "checks": "Gas safety checks are carried out in-house by the compliance team's gas inspectors from 1 January "
              "2027: one check a year in every home with a gas boiler, on a day's list of nine checks.",
    "year": "An engineer's productive year is 1,480 hours.",
    "establishment": "An area's establishment of heating engineers is its year's engineer-hours divided by 1,480, "
                     "rounded up to a whole engineer.",
    "expiry": "The heat lease expires at midnight on 31 December 2026. On expiry the boilers listed in Schedule A "
              "pass to the Council with their flues and controls, and the Company's maintenance obligations end.",
    "closure": "The last units funded by the round were commissioned in December 2026, and no further units will "
               "be installed under it.",
}
TIMES = [("Boiler replacement (breakdown beyond repair)", "14.0"),
         ("Repair raised by a gas safety check", "2.0"),
         ("Heat-pump fault call-out", "2.5")]


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.4, leading=12.8, spaceAfter=5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=13.0, leading=16.2,
                        spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.2, leading=13.2,
                        spaceBefore=8, spaceAfter=3, keepWithNext=1)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.8, leading=10.8)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.8, leading=10.8)
    return body, h1, h2, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA0AB")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def standard(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    s = [
        Paragraph(ORG.upper() + " | HOUSING PROPERTY SERVICES", h2),
        Paragraph("Heating Service Standard 2027", h1),
        p("HPS-HS-01, version 1.0, in force from 1 January 2027 | Owner: %s, %s | Approved by Cabinet Member for "
          "Housing, 2 December 2026" % (PEOPLE["head"], WD.ROLES["head"])),
        Spacer(1, 4),
        Paragraph("1. Background", h2),
        p("1.1 Until 31 December 2026 the Council's gas work, other than the gas safety checks the compliance team's "
          "own inspectors already carried out in some homes, was carried out under three arrangements: the gas "
          "servicing and repairs framework with Corsfryn Gas Services Ltd, the Tanllwyth heat lease, under which "
          "Tanllwyth Heat Lease Ltd owned and maintained boilers in some of our homes, and the installers' "
          "warranty and call-out cover on the heat pumps fitted under the low carbon heating grant round."),
        p("1.2 The framework and the heat lease both end on 31 December 2026. This standard sets out the work of "
          "the in-house heating service that replaces them, and how its establishment is set."),
        Paragraph("2. Scope of the heating service", h2),
        p("2.1 " + LITERAL["scope"] + " " + LITERAL["condemned"]),
        p("2.2 " + LITERAL["owned"]),
        p("2.3 Planned boiler replacement, servicing of communal plant and works in non-residential buildings are "
          "outside the scope of this standard."),
        Paragraph("3. Gas safety checks", h2),
        p("3.1 " + LITERAL["checks"]),
        p("3.2 " + LITERAL["repair"] + " The repair is booked to the heating service in the area where the home "
          "is."),
        p("3.3 Where an inspector finds a defect that makes an appliance immediately dangerous, the appliance is "
          "made safe at the visit and the repair is booked as in 3.2."),
        Paragraph("4. Heat pumps", h2),
        p("4.1 A fault call-out is a visit to a heat pump to attend a fault reported by the tenant or raised by the "
          "unit's monitoring. A call-out re-opened for the same fault is the same call-out."),
        p("4.2 Annual servicing of heat pumps remains with the installers under their warranty terms."),
        Paragraph("5. Standard times", h2),
        p("5.1 The service plans its work on the following standard times, which include travel."),
        _grid([["Job", "Standard time (hours)"]] + [list(t) for t in TIMES], [110, 50], cell, hdr),
        Spacer(1, 6),
        Paragraph("6. Establishment", h2),
        p("6.1 " + LITERAL["year"] + " It allows for leave, training, sickness and stand-by."),
        p("6.2 " + LITERAL["establishment"]),
        p("6.3 Each lettings area has its own team, based at the area office. Engineers are not shared between "
          "areas except in an emergency declared by the Head of Housing Property Services."),
        p("6.4 The establishment is set for each calendar year before the year starts and reviewed at its end."),
        Paragraph("7. Records", h2),
        p("7.1 Gas safety check records are kept for the life of the appliance. Boiler, heat-pump and job records "
          "are kept on the housing asset register and the repairs system."),
    ]
    O.build(os.path.join(out, F["standard"]), s, title="HPS-HS-01 Heating Service Standard 2027",
            author=PEOPLE["head"], subject="In-house heating service: scope, standard times and establishment",
            footer="HPS-HS-01 v1.0 | Brynmor Housing Property Services",
            created=dt.datetime(2026, 12, 2, 15, 41, 0, tzinfo=UTC),
            modified=dt.datetime(2026, 12, 2, 15, 44, 0, tzinfo=UTC),
            header=ORG + " | Heating Service Standard 2027")


def notice(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    s = [
        Paragraph("TANLLWYTH HEAT LEASE LTD", h2),
        Paragraph("Notice of expiry of heat lease", h1),
        p("To: %s, Housing Property Services, for the attention of %s, %s" % (ORG, PEOPLE["head"],
                                                                                WD.ROLES["head"])),
        p("Our reference: THL/BCB/2009/014 | Date: 14 December 2026"),
        Spacer(1, 4),
        p("1. We refer to the heat lease between the Company and the Council dated 30 March 2009, under which the "
          "Company installed, owned and maintained gas boilers in homes of the Council's housing stock."),
        p("2. " + LITERAL["expiry"]),
        p("3. Schedule A, which accompanies this notice as a workbook, lists each boiler by asset number, serial "
          "number, property reference, area and year of installation. Boilers that were removed from the lease "
          "during its term are not listed."),
        p("4. The Company will hand over its service history for the scheduled boilers on request. Manufacturers' "
          "warranties on the scheduled boilers have expired."),
        p("5. From 1 January 2027 the Council should direct tenants' reports of faults on these boilers to its own "
          "repairs service. Calls received by the Company after expiry will be redirected."),
        Spacer(1, 8),
        p("Signed for and on behalf of Tanllwyth Heat Lease Ltd"),
        p("%s, %s" % (PEOPLE["lessor"], WD.ROLES["lessor"])),
    ]
    O.build(os.path.join(out, F["notice"]), s, title="Notice of expiry of heat lease", author=PEOPLE["lessor"],
            subject="Heat lease THL/BCB/2009/014: expiry and handback",
            footer="Tanllwyth Heat Lease Ltd | Registered in Wales",
            created=dt.datetime(2026, 12, 14, 11, 18, 0, tzinfo=UTC),
            modified=dt.datetime(2026, 12, 14, 15, 52, 0, tzinfo=UTC))


def grant_letter(out):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(22)
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(11)
    lines = [
        ("%s | Housing Property Services" % ORG, True),
        ("Low Carbon Heating Programme", False),
        ("", False),
        ("5 January 2027", False),
        ("", False),
        ("To: %s, %s" % (PEOPLE["head"], WD.ROLES["head"]), False),
        ("Copy: %s, %s" % (PEOPLE["gas"], WD.ROLES["gas"]), False),
        ("", False),
        ("Closure of the heat pump grant round", True),
        ("", False),
        ("The heat pump grant round that opened in January 2019 closed on 31 December 2026. " + LITERAL["closure"],
         False),
        ("Across the round we commissioned %s air source heat pumps in our six lettings areas. Each unit is on the "
         "heat pump register with its commissioning date, and every fault ticket raised against a unit is on the "
         "call-out log under the unit's id." % "{:,}".format(int(C.INST.sum())), False),
        ("The installers' warranty cover on servicing continues for each unit on its own terms. From 1 January 2027 "
         "fault call-outs come to the in-house heating service, as set out in the Heating Service Standard 2027.",
         False),
        ("The programme board will meet once more in March 2027 to sign off the round's final account. I will "
         "circulate the closing report before then.", False),
        ("", False),
        ("%s" % PEOPLE["hp"], False),
        (WD.ROLES["hp"], False),
    ]
    for text, bold in lines:
        par = doc.add_paragraph()
        run = par.add_run(text)
        run.bold = bold
    doc.save(os.path.join(out, F["grant"]))


def write_all(out):
    standard(out)
    notice(out)
    grant_letter(out)
