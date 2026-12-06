"""Corvane's documents and working files in target/, beside the system exports pack.py writes:

  visit_schedule_2026.xlsx                 Planning: the 2026 visit schedule as issued, by depot, whole counts
  roster_budget_2026.xlsx                  Finance: budgeted engineers by depot and the net hours basis
  remote_desk_agreement_2026.pdf           Commercial: the remote monitoring and desk services agreement
  field_resource_plan_2026_brief.pdf       Service Delivery: the brief for the 2026 roster budget (the estimand)
  FS-07_time_recording_procedure.pdf       Field Systems: how engineers book time on the handheld
  customer_response_terms_2026.xlsx        Commercial: response commitments by contract tier (no result reads it)
  engineer_training_register_2023_2025.csv Learning and Development: courses completed (no result reads it)

The documents say what the organisation itself defines: what a depot's engineer hours are, what a site visit is,
what the desk commits to and what a controller fault is, what the timesheet's basis values mean. None says how long
anything takes, rates a record of cause or carries a figure for any depot's 2026 hours.
"""
import datetime as dt
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

import core  # noqa: E402
import officepdf as O  # noqa: E402
import pack  # noqa: E402

ORG = pack.ORG
VENDOR = "Brannock Remote Services Ltd"
GMT = dt.timezone.utc
BST = dt.timezone(dt.timedelta(hours=1))
# guard.py names --locale en_GB --seed 3011
PEOPLE = {"delivery": "Frederick Anderson", "systems": "Hollie Bishop", "commercial": "Lynda Khan",
          "planning": "Mathew Cooper", "finance": "Denise Doyle", "vendor": "Steven Cole"}
FILES = {"schedule": "visit_schedule_2026.xlsx", "roster": "roster_budget_2026.xlsx",
         "desk": "remote_desk_agreement_2026.pdf", "brief": "field_resource_plan_2026_brief.pdf",
         "procedure": "FS-07_time_recording_procedure.pdf", "terms": "customer_response_terms_2026.xlsx",
         "training": "engineer_training_register_2023_2025.csv"}
DISTRACTORS = [FILES["terms"], FILES["training"]]
SCHED_HEAD = ["Depot", "Service visits", "Extended services", "Door safety tests", "Thorough examination attendances",
              "Remedial repairs", "Planned site visits", "Expected call-outs",
              "Expected call-outs on gateway-connected lifts"]
# the workbooks' own authors and saves: (file, creator, last saved by, created, modified)
OFFICE = [
    (FILES["schedule"], PEOPLE["planning"], PEOPLE["planning"], "2025-10-14T08:52:00Z", "2025-11-28T15:41:27Z"),
    (FILES["roster"], PEOPLE["finance"], PEOPLE["finance"], "2025-11-03T13:20:00Z", "2025-12-09T10:07:44Z"),
    (FILES["terms"], "Commercial Team", PEOPLE["commercial"], "2023-03-01T09:15:00Z", "2025-12-15T16:22:09Z"),
]
# the filed sentences the design note's Literal reader executes, held verbatim
LITERAL = {
    "desk": "The remote desk will clear without attendance 85 per cent of the call-outs on gateway-connected lifts "
            "that are controller faults, measured over each contract quarter.",
    "controller": "A controller fault is a fault of a lift controller's processor, software or inputs that a remote "
                  "reset or a parameter change clears.",
    "event": "A call-out's event is the fault event that raised it.",
    "hours": "A depot's engineer hours are its engineers' paid field hours, the hours the roster is budgeted in; "
             "every paid hour of a field day counts, whatever it was spent on.",
    "visit": "A site visit is one engineer at one site on one day, however many jobs are done there.",
    "planned": "The hours the planned visits take are the hours of every job in the 2026 visit schedule together with "
               "the site visits that carry them; call-outs are not part of them.",
    "freed": "A call-out the remote desk clears needs no attendance, so the engineer hours the desk frees are the hours "
             "those call-outs would otherwise have taken.",
    "callout": "A call-out is attended on a site visit of its own.",
    "basis": "STD: the day's paid hours distributed across the day's lines in proportion to standard times; MAN: "
             "hours keyed by the engineer.",
    "net": "Each budgeted engineer gives 1,760 net hours a year, after annual leave, bank holidays, training and "
           "sickness.",
    "short": "A depot's roster cover is its budgeted engineers at 1,760 net hours each; a depot whose 2026 engineer "
             "hours exceed its cover is short.",
}
HEAD = Font(name="Calibri", bold=True, size=10)
BODY = Font(name="Calibri", size=10)
TITLE = Font(name="Calibri", bold=True, size=12)
FILL = PatternFill("solid", fgColor="E2EFDA")
THIN = Side(style="thin", color="A6A6A6")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)


def _table(ws, r0, header, rows, widths=None, fmt=None):
    for j, h in enumerate(header):
        c = ws.cell(row=r0, column=j + 1, value=h)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = ws.cell(row=r0 + 1 + i, column=j + 1, value=v)
            c.font, c.border = BODY, BOX
            if fmt and j < len(fmt) and fmt[j]:
                c.number_format = fmt[j]
    if widths:
        for j, w in enumerate(widths):
            ws.column_dimensions[chr(65 + j)].width = w
    return r0 + len(rows) + 2


# ------------------------------------------------------------------------------------------------ workbooks
def schedule(out, W):
    s = W["sched"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Schedule 2026"
    ws["A1"] = "Visit schedule 2026: planned jobs, site visits and expected call-outs by depot"
    ws["A1"].font = TITLE
    ws["A2"] = "Calendar year 2026, January to December. Issued by Planning on 28 November 2025."
    ws["A2"].font = BODY
    rows = []
    for d, m in enumerate(core.DEPOTS):
        rows.append([m] + [int(x) for x in s["jobs"][d]] + [int(s["visits"][d]), int(s["calls"][d]),
                                                           int(s["gateway"][d])])
    r = _table(ws, 4, SCHED_HEAD, rows, [14, 12, 12, 12, 15, 12, 12, 12, 16], [None] + ["#,##0"] * 8)
    ws.row_dimensions[4].height = 44
    ws.cell(row=r, column=1, value="Planning, " + ORG + ". Prepared by " + PEOPLE["planning"] + ".").font = BODY
    ws.freeze_panes = "B5"
    wb.properties.title = "Visit schedule 2026"
    wb.save(os.path.join(out, FILES["schedule"]))
    return rows


def roster(out):
    wb = Workbook()
    ws = wb.active
    ws.title = "Roster budget 2026"
    ws["A1"] = "Engineer roster budget 2026"
    ws["A1"].font = TITLE
    ws["A2"] = "Field engineers by depot, as approved at the budget review of 8 December 2025."
    ws["A2"].font = BODY
    rows = [[m, int(core.ENG[d]), int(core.ROSTER26[d])] for d, m in enumerate(core.DEPOTS)]
    rows.append(["Total", int(core.ENG.sum()), int(core.ROSTER26.sum())])
    r = _table(ws, 4, ["Depot", "Engineers in post, December 2025", "Budgeted engineers 2026"], rows, [16, 18, 18],
               [None, "0", "0"])
    for j in range(3):
        ws.cell(row=4 + len(rows), column=j + 1).font = HEAD
    ws.cell(row=r, column=1, value="Basis").font = HEAD
    ws.cell(row=r + 1, column=1, value=LITERAL["net"]).font = BODY
    ws.cell(row=r + 2, column=1, value=LITERAL["short"]).font = BODY
    ws.cell(row=r + 4, column=1, value="Finance, " + ORG + ". " + PEOPLE["finance"] + ", Finance Business Partner, "
            "Field Operations.").font = BODY
    ws.freeze_panes = "B5"
    wb.properties.title = "Engineer roster budget 2026"
    wb.save(os.path.join(out, FILES["roster"]))


def terms(out, P):
    """Customer response commitments by contract tier and the lifts under each tier by depot: what Corvane promises
    its customers, not what its engineers need."""
    rng = np.random.default_rng(pack.SEED + 21)
    wb = Workbook()
    ws = wb.active
    ws.title = "Response terms"
    ws["A1"] = "Customer response terms 2026"
    ws["A1"].font = TITLE
    ws["A2"] = "Contract tiers and their response commitments, from 1 January 2026."
    ws["A2"].font = BODY
    tiers = [["Essential", "4 hours", "45 minutes", "Next working day", "Quarterly"],
             ["Standard", "2 hours", "45 minutes", "Next working day", "Monthly"],
             ["Priority", "1 hour", "30 minutes", "Same day", "Monthly"],
             ["Critical care", "45 minutes", "20 minutes", "Same day", "Monthly with a named engineer"]]
    r = _table(ws, 4, ["Tier", "Call-out attendance", "Entrapment release", "Remedial quote", "Service report"],
               tiers, [16, 18, 18, 18, 26])
    ws.cell(row=r, column=1, value="Lifts under contract by tier, 1 December 2025").font = HEAD
    n = np.array([sum(1 for l in P["lifts"] if l[2] == d) for d in range(core.ND)])
    rows = []
    for d, m in enumerate(core.DEPOTS):
        sh = rng.dirichlet([3.0, 9.0, 4.0, 1.2])
        k = np.floor(sh * n[d]).astype(int)
        k[1] += n[d] - k.sum()
        rows.append([m] + [int(x) for x in k])
    _table(ws, r + 1, ["Depot", "Essential", "Standard", "Priority", "Critical care"], rows,
           None, [None, "#,##0", "#,##0", "#,##0", "#,##0"])
    wb.properties.title = "Customer response terms 2026"
    wb.save(os.path.join(out, FILES["terms"]))


def training(out, P):
    rng = np.random.default_rng(pack.SEED + 23)
    courses = [("LEEA-1", "Lifting equipment inspection refresher", 3), ("EL-SAF", "Electrical safety at work", 1),
               ("RESCUE", "Passenger release and rescue", 2), ("MRL-K", "Kestrel MRL controller training", 2),
               ("ARN-TX", "Arnholt TX drive commissioning", 3), ("WAH", "Working at height in the pit and on the car "
                                                                    "top", 1), ("FAW", "First aid at work", 3)]
    rows = []
    for (d, yr), ids in sorted(P["engs"].items()):
        for eid in ids:
            for _ in range(int(rng.poisson(2.4))):
                c = courses[int(rng.integers(len(courses)))]
                day = dt.date(yr, 1, 2) + dt.timedelta(int(rng.integers(0, 360)))
                rows.append([day.isoformat(), eid, pack.OLD_CODE[core.DEPOTS[d]] if yr < 2024 else
                             pack.NEW_CODE[core.DEPOTS[d]], c[0], c[1], c[2]])
    rows.sort()
    pack._csv(os.path.join(out, FILES["training"]), ["completed_on", "engineer_id", "depot_code", "course_code",
                                                     "course", "valid_for_years"], rows)


# ------------------------------------------------------------------------------------------------ PDFs
def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.4, leading=12.9, spaceAfter=5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=13.0, leading=16.4,
                        spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.2, leading=13.4,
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


def desk(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    s = [
        Paragraph("Remote Monitoring and Desk Services Agreement", h1),
        p("Between " + ORG + " (Corvane), Unit 4, Saltmarsh Business Park, and " + VENDOR + " (the Provider). "
          "Agreement reference CLS-RMD-2025-03, dated 16 October 2025."),
        Paragraph("1. Definitions", h2),
        p("1.1 Gateway-connected lift: a lift whose controller is connected to Corvane's remote monitoring gateway."),
        p("1.2 " + LITERAL["controller"]),
        p("1.3 Call-out: a request for attendance at a lift, logged as a call-out job in Corvane's field service "
          "system, whether it was raised by the gateway, by a customer or by a member of the public."),
        p("1.4 Fault event: an event the gateway logs with a fault code. " + LITERAL["event"]),
        Paragraph("2. Services", h2),
        p("2.1 From 1 January 2026 the Provider staffs a remote desk 24 hours a day, every day of the year, and "
          "receives every call-out on a gateway-connected lift before an engineer is dispatched."),
        p("2.2 For each such call-out the desk reviews the lift's gateway record and either clears the fault "
          "remotely or passes the call-out back to Corvane's dispatch for attendance within ten minutes of receiving "
          "it."),
        p("2.3 The desk does not handle call-outs on lifts that are not gateway-connected."),
        Paragraph("3. Service commitment", h2),
        p("3.1 " + LITERAL["desk"]),
        p("3.2 Where the commitment is not met in a quarter the Provider credits 2 per cent of the quarter's fees for "
          "each percentage point of shortfall, up to 30 per cent."),
        Paragraph("4. Reporting", h2),
        p("4.1 The Provider reports each month the call-outs received, those cleared and those passed back, by "
          "depot, with the fault event behind each."),
        Paragraph("5. Charges", h2),
        p("5.1 A monthly fee of GBP 6.40 for each gateway-connected lift on the first day of the month, invoiced "
          "monthly in arrears. Connection of further lifts is charged under a separate order."),
        Paragraph("6. Term", h2),
        p("6.1 Three years from 1 January 2026, renewable for two further years by agreement. Either party may end "
          "the agreement on six months' notice after the first year."),
        Spacer(1, 10),
        _grid([["For " + ORG, "For " + VENDOR],
               [PEOPLE["commercial"] + ", Commercial Director", PEOPLE["vendor"] + ", Managing Director"],
               ["Signed 16 October 2025", "Signed 16 October 2025"]], [84, 84], cell, hdr),
    ]
    O.build(os.path.join(out, FILES["desk"]), s, title="Remote Monitoring and Desk Services Agreement",
            author=PEOPLE["commercial"], subject="Remote desk services for gateway-connected lifts from January 2026",
            footer="CLS-RMD-2025-03 | Commercial in confidence",
            created=dt.datetime(2025, 10, 16, 14, 5, 0, tzinfo=BST),
            modified=dt.datetime(2025, 10, 16, 14, 5, 0, tzinfo=BST),
            header=ORG + " and " + VENDOR, producer="LibreOffice 25.2")


def brief(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    s = [
        Paragraph(ORG.upper() + " | SERVICE DELIVERY", h2),
        Paragraph("Field resource plan 2026: brief for the roster budget", h1),
        p("Issued by " + PEOPLE["delivery"] + ", Service Delivery Director, 1 December 2025. For the depot managers, "
          "Planning and Finance."),
        Paragraph("1. What the plan decides", h2),
        p("1.1 The plan sets how many engineer hours each of the six depots (Harnsea, Colby Vale, Thirlmoss, "
          "Wexbourne, Pennar and Stowick) will need in calendar 2026, and which depots are short of the engineers "
          "budgeted for them. The roster budget is settled from it at the January resource meeting."),
        p("1.2 Two changes start in January 2026 and the plan takes both: the 2026 visit schedule issued by Planning, "
          "and the remote desk under the agreement with " + VENDOR + "."),
        Paragraph("2. Definitions", h2),
        p("2.1 " + LITERAL["hours"]),
        p("2.2 " + LITERAL["visit"]),
        p("2.3 " + LITERAL["planned"] + " Call-outs are planned as expected call-outs, by depot."),
        p("2.4 " + LITERAL["callout"]),
        p("2.5 " + LITERAL["freed"]),
        p("2.6 Each depot's 2026 engineer hours are read against its roster cover as the 2026 roster budget sets it."),
        Paragraph("3. Records", h2),
        p("3.1 The plan works from the field service system, stores, vehicle telematics and the remote gateway, 2023 "
          "to 2025, as exported in the first week of January 2026."),
        Paragraph("4. Timetable", h2),
        p("4.1 Figures to Finance by 16 January 2026; the roster budget is settled at the resource meeting on 21 "
          "January 2026. Depot managers raise questions on the schedule with " + PEOPLE["planning"] + " in Planning "
          "and on the budget with " + PEOPLE["finance"] + " in Finance."),
    ]
    O.build(os.path.join(out, FILES["brief"]), s, title="Field resource plan 2026: brief for the roster budget",
            author=PEOPLE["delivery"], subject="The 2026 engineer hours by depot and the roster budget",
            footer="Service Delivery | Field resource plan 2026",
            created=dt.datetime(2025, 12, 1, 9, 24, 0, tzinfo=GMT),
            modified=dt.datetime(2025, 12, 1, 9, 24, 0, tzinfo=GMT),
            header=ORG + " | Field resource plan 2026", producer="LibreOffice 25.2")


def procedure(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    s = [
        Paragraph(ORG.upper() + " | FIELD SYSTEMS", h2),
        Paragraph("FS-07 Time recording on the field handheld", h1),
        p("Procedure FS-07, issue 4, effective 4 March 2024. Owner: " + PEOPLE["systems"] + ", Field Systems "
          "Manager. Applies to every field engineer and depot supervisor."),
        Paragraph("1. Booking a job", h2),
        p("1.1 Every job an engineer attends is booked on the handheld against its job number before the engineer "
          "leaves the site. A job not on the handheld's list is added by the depot supervisor, never booked to "
          "another job's number."),
        p("1.2 A call-out is booked against the job number of its ticket."),
        Paragraph("2. The timesheet line", h2),
        p("2.1 The timesheet holds one line for each job an engineer booked on the day, and each line's hours are on "
          "one of two bases. " + LITERAL["basis"]),
        p("2.2 STD is the default. An engineer may key the lines instead before closing the day; the system then "
          "records the day as MAN."),
        Paragraph("3. Closing the day", h2),
        p("3.1 The engineer closes the day on the handheld once the last job of the day is booked, and in any case "
          "before starting the next working day. A day left open at 06:00 the next working day is closed by the "
          "system on basis STD."),
        p("3.2 A closed day can be reopened only by the depot supervisor, who records the reason on the handheld's "
          "correction screen."),
        Paragraph("4. Overtime approval", h2),
        p("4.1 Paid hours past ten in a day, and any hours on a Saturday, need the depot supervisor's approval on the "
          "handheld before the day is closed. Standby payments are claimed on form FS-07B and are not entered on the "
          "handheld."),
        Paragraph("5. Corrections and resyncs", h2),
        p("5.1 A handheld out of signal keeps its lines and sends them when it next connects. After a resync a line "
          "can arrive twice, under a new line id. Payroll and reporting take one line for each job, engineer and "
          "date."),
        p("5.2 A line booked to the wrong job is corrected by the depot supervisor before the weekly payroll cut-off "
          "on Monday at 12:00."),
        Spacer(1, 6),
        _grid([["Issue", "Date", "Change"],
               ["3", "11 January 2023", "Saturday working added to overtime approval"],
               ["4", "4 March 2024", "Depot codes from the 2024 reorganisation; correction screen"]], [18, 34, 116],
              cell, hdr),
    ]
    O.build(os.path.join(out, FILES["procedure"]), s, title="FS-07 Time recording on the field handheld",
            author=PEOPLE["systems"], subject="How field engineers book time to jobs and close the day",
            footer="FS-07 issue 4 | Field Systems",
            created=dt.datetime(2024, 3, 4, 10, 12, 0, tzinfo=GMT),
            modified=dt.datetime(2024, 3, 4, 10, 12, 0, tzinfo=GMT),
            header=ORG + " | FS-07 Time recording", producer="LibreOffice 7.6")


def write_all(out, W, P):
    rows = schedule(out, W)
    roster(out)
    terms(out, P)
    training(out, P)
    desk(out)
    brief(out)
    procedure(out)
    return {"schedule_rows": rows}
