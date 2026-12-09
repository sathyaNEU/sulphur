"""The branch's documents and workbooks in target/, beside the exports pack.py writes:

  pretrial_plan_2027.pdf                 pretrial services' plan for 2027 release units (the governing standard)
  bail_schedule_2027.pdf                 the 2027 uniform bail schedule
  judicial_appointments_order_2026.pdf   the Chief Justice's assignment of trial judges for 2026 and 2027
  legislative_bulletin_2025.pdf          the legislative counsel's bulletin on the 2025 session's criminal laws
  pretrial_monthly_report_2019_2025.xlsx pretrial services' monthly statistics by court
  pretrial_staffing_2025.xlsx            pretrial officers by court (the golden never reads it)

Each document says what a thing is, never how a figure is estimated. PDFs come from a word processor
(officepdf.build); workbooks pass through postprocess.normalize_ooxml in build.py.
"""
import datetime as dt
import os
import sys

import numpy as np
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
import core as C  # noqa: E402
import officepdf as O  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
ORG = WD.ORG
P = WD.PEOPLE
UTC = dt.timezone.utc
NAMES = C.NAMES
# (file, creator, last saved by, created, modified)
OFFICE = [
    (F["report"], "Pretrial Services", "Pretrial Services", "2019-02-04T15:20:00Z", "2026-01-14T21:37:46Z"),
    (F["staff"], "Pretrial Services", "Pretrial Services", "2024-01-08T16:05:00Z", "2026-01-06T17:12:29Z"),
]
# the filed sentences the design note's pinning list homes, held verbatim for checks.py and verify.py
LITERAL = {
    "rule": "A court gets a pretrial release unit in 2027 if money-bail defendants still held 72 hours after "
            "arraignment will fill 20 or more of its jail beds on an average day in 2027.",
    "clock": "The 72 hours run from the arraignment time the clerk records.",
    "stay": "A defendant's days in jail run from arraignment to release on any ground, a sentence included; a move "
            "between detention facilities is not a release.",
    "day": "Beds on an average day are the year's bed-days divided by 365.",
    "court": "A defendant counts to the court that arraigned the defendant.",
    "basis": "Plan on 2027 money-bail arraignments at the level the courts have run at since the cite-and-release "
             "act came into force on 1 July 2025, for a full year, with no growth.",
    "filings": "Plan on criminal filings in 2026 and 2027 at their 2025 level, and on the trial judges the Chief "
               "Justice's appointments order of 2 December 2025 assigns to each court.",
    "cap": "Where the amount set would be above the cap for the class of the top charge, bail is set at the cap; an "
           "amount at or below the cap is not changed.",
    "classb": "Class B felonies: no cap. Class A felonies: held without bail.",
    "cite": "This act takes effect on July 1, 2025.",
}
ORDER = [("Ashby", 6, 6, 6, ""), ("Brennock", 5, 4, 4, "Seat of Judge Daniel Whitcomb (retired September 30, 2025) "
          "remains vacant"), ("Calloway", 4, 6, 6, "Two judgeships created by the Judgeship Act of 2025 sit from "
          "January 5, 2026"), ("Dunmore", 7, 7, 7, ""), ("Easterby", 3, 3, 3, ""),
         ("Fallowfield", 5, "5; 6 from July 1", 6, "One judgeship created by the Judgeship Act of 2025 sits from "
          "July 1, 2026"), ("Greyhaven", 8, 8, 8, "")]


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


def plan(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    s = [
        Paragraph("STATE OF HALVERN | PRETRIAL SERVICES DIVISION", h2),
        Paragraph("Pretrial Plan 2027: Pretrial Release Units", h1),
        p("Prepared for the Judicial Council, February 3, 2026 | " + P["pretrial"] + ", Director of Pretrial "
          "Services | Analysis: " + P["analyst"] + ", Court Research Analyst, " + WD.AOC),
        Spacer(1, 4),
        Paragraph("1. Purpose", h2),
        p("1.1 The Judicial Council asked pretrial services for a plan to open pretrial release units in the criminal "
          "courts for 2027, the first year of the uniform bail schedule. This paper sets the rule that decides which "
          "courts get a unit and the basis on which the plan is made. The Council will approve the list of courts at "
          "its meeting in April 2026, so that units can be staffed and fitted out during the second half of 2026."),
        p("1.2 A pretrial release unit works inside the jail. Its officers see every money-bail defendant who is "
          "still in custody 72 hours after arraignment, verify the defendant's circumstances and prepare the "
          "material for the bail review. A unit is staffed by four pretrial officers and a supervisor and costs about "
          "610,000 dollars a year."),
        Paragraph("2. Background", h2),
        p("2.1 Two changes reach the criminal courts in 2026 and 2027. The cite-and-release act of the 2025 session "
          "(Senate Bill 214) took effect on July 1, 2025: officers issue a citation to appear for most "
          "misdemeanors instead of making a custodial arrest. Cases cited under the act are still filed and "
          "disposed of in the ordinary way; they no longer come before the arraignment judge in custody."),
        p("2.2 The uniform bail schedule adopted by the Judicial Council on November 18, 2025 takes effect on "
          "January 1, 2027. It caps the amount of money bail an arraignment judge may set for each class of top "
          "charge. It does not change which defendants are released on their own recognizance and which are given "
          "money bail."),
        p("2.3 The Chief Justice's appointments order of December 2, 2025 assigns the trial judges to each criminal "
          "court for 2026 and 2027, including the three judgeships the Judgeship Act of 2025 created."),
        Paragraph("3. The siting rule", h2),
        p("3.1 " + WD_rule()),
        p("3.2 Units are not shared between courts and are not split. A court that does not meet the rule continues "
          "with the current arrangements: a pretrial officer attends the bail review calendar."),
        Paragraph("4. Definitions", h2),
        p("4.1 Money-bail defendants are defendants arraigned in custody for whom the arraignment judge sets money "
          "bail. Defendants released on their own recognizance at arraignment and defendants held without bail are "
          "not money-bail defendants."),
        p("4.2 A money-bail defendant is held at 72 hours if still in custody 72 hours after arraignment. " +
          LITERAL["clock"]),
        p("4.3 " + LITERAL["stay"] + " A defendant still held at 72 hours occupies a jail bed on every one of those "
          "days."),
        p("4.4 " + LITERAL["day"] + " Bed-days in 2027 are counted for defendants arraigned in 2027."),
        p("4.5 " + LITERAL["court"]),
        Paragraph("5. Planning basis", h2),
        p("5.1 " + LITERAL["basis"]),
        p("5.2 " + LITERAL["filings"]),
        p("5.3 The 2027 bail schedule applies to every arraignment in 2027 (" + F["sched"] + ")."),
        p("5.4 The plan does not assume any other change in law, charging practice or jail capacity."),
        Paragraph("6. Records available", h2),
        p("6.1 " + P["analyst"] + " has assembled the records the plan draws on: the clerk's arraignment record and "
          "the sheriff's jail release records from January 2021, the Chief Court Administrator's arraignment "
          "calendar, the administrative office's monthly caseload statistics from January 2019, pretrial services' "
          "monthly statistics from January 2019, and the documents named in this paper. Records were extracted on "
          "January 9, 2026."),
        Paragraph("7. Timetable", h2),
        _grid([["When", "What"],
               ["April 2026", "Judicial Council approves the courts that get a unit"],
               ["May to August 2026", "Recruitment of unit officers and supervisors"],
               ["September to December 2026", "Units fitted out inside the jails; training"],
               ["January 1, 2027", "Units open; uniform bail schedule in effect"],
               ["July 2027", "First six-month report to the Judicial Council"]], [46, 120], cell, hdr),
        Spacer(1, 4),
        Paragraph("8. Risks", h2),
        p("8.1 Recruitment: pretrial officer vacancies stood at about one in nine at the end of 2025. Units will be "
          "staffed first from the counties' existing teams."),
        p("8.2 Space: each unit needs an interview room and an office inside the secure perimeter. The sheriff has "
          "confirmed space in every facility that holds money-bail defendants for the criminal courts."),
        Paragraph("9. Recommendation", h2),
        p("9.1 The Council is asked to agree the siting rule in section 3, the definitions in section 4 and the "
          "planning basis in section 5, and to receive the list of courts that meet the rule at its April 2026 "
          "meeting."),
    ]
    O.build(os.path.join(out, F["plan"]), s, title="Pretrial Plan 2027: Pretrial Release Units", author=P["pretrial"],
            subject="Siting rule and planning basis for 2027 pretrial release units",
            footer="Pretrial Services Division | Pretrial Plan 2027", header=ORG + " | Judicial Council, February 2026",
            created=dt.datetime(2026, 1, 21, 15, 2, 0, tzinfo=UTC),
            modified=dt.datetime(2026, 2, 3, 22, 41, 0, tzinfo=UTC))


def WD_rule():
    return LITERAL["rule"]


def schedule(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    s = [
        Paragraph("JUDICIAL COUNCIL OF THE STATE OF HALVERN", h2),
        Paragraph("Uniform Bail Schedule 2027", h1),
        p("Adopted November 18, 2025 under Rule 5.4 of the Rules of Criminal Procedure | Effective for every "
          "arraignment on or after January 1, 2027"),
        Spacer(1, 4),
        Paragraph("1. Application", h2),
        p("1.1 This schedule applies in every criminal court of the state when an arraignment judge sets money bail "
          "for a defendant arraigned in custody. It does not change the grounds on which a judge releases a "
          "defendant on the defendant's own recognizance, sets money bail, or orders a defendant held without bail."),
        p("1.2 The class of the top charge is the class the Halvern Criminal Code gives the most serious offense "
          "charged at arraignment."),
        Paragraph("2. Caps on money bail", h2),
        p("2.1 The amount of money bail may not exceed the cap for the class of the top charge."),
        _grid([["Class of top charge", "Cap on money bail (dollars)"],
               ["Misdemeanor", "250"], ["Class D felony", "1,000"], ["Class C felony", "5,000"],
               ["Class B felony", "No cap"], ["Class A felony", "Held without bail"]], [70, 60], cell, hdr),
        Spacer(1, 4),
        p("2.2 " + LITERAL["cap"]),
        p("2.3 " + LITERAL["classb"]),
        Paragraph("3. Forms of bail", h2),
        p("3.1 Money bail may be posted in cash, by a surety bond or by a property bond. A defendant may post bail at "
          "any time while in custody."),
        p("3.2 Nothing in this schedule prevents a judge from releasing a defendant on conditions without money "
          "bail."),
        Paragraph("4. Review", h2),
        p("4.1 A defendant who remains in custody after bail is set is entitled to a bail review before a judge of "
          "the arraigning court. The schedule applies at the review."),
        p("4.2 The Judicial Council will review this schedule after two years in force."),
    ]
    O.build(os.path.join(out, F["sched"]), s, title="Uniform Bail Schedule 2027", author="Judicial Council",
            subject="Caps on money bail by class of top charge", footer="Uniform Bail Schedule 2027",
            header="Judicial Council of the State of Halvern",
            created=dt.datetime(2025, 11, 12, 14, 30, 0, tzinfo=UTC),
            modified=dt.datetime(2025, 11, 19, 16, 8, 0, tzinfo=UTC))


def order(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    rows = [["Criminal court", "Judges sitting, 2025 (year end)", "2026", "2027", "Note"]]
    for c, a, b, d, note in ORDER:
        rows.append([c, a, b, d, note])
    s = [
        Paragraph("SUPREME COURT OF THE STATE OF HALVERN", h2),
        Paragraph("Order Assigning Trial Judges to the Criminal Courts for 2026 and 2027", h1),
        p("Administrative Order 2025-17 | December 2, 2025 | " + P["chief"] + ", Chief Justice"),
        Spacer(1, 4),
        p("1. Under Article VI, Section 4 of the Constitution of the State of Halvern and the Judgeship Act of 2025, "
          "the Chief Justice assigns the trial judges of the criminal courts for calendar years 2026 and 2027 as set "
          "out below."),
        _grid(rows, [30, 30, 20, 14, 70], cell, hdr),
        Spacer(1, 4),
        p("2. The Judgeship Act of 2025 creates three judgeships: two at Calloway, filled from January 5, 2026, and "
          "one at Fallowfield, filled from July 1, 2026."),
        p("3. The seat at Brennock vacated on September 30, 2025 will not be filled during 2026 or 2027. The "
          "appropriation for the Act does not extend to it."),
        p("4. Arraignment calendars are not affected by this order. The Chief Court Administrator continues to "
          "assign arraignment judges to the criminal courts each quarter of a month."),
        p("5. Assignments to civil, family and juvenile divisions are made by separate order."),
        p("6. This order may be amended if a judge leaves office or a further judgeship is funded."),
        Spacer(1, 6),
        p("So ordered. " + P["chief"] + ", Chief Justice. Copies to the presiding judges, the Chief Court "
          "Administrator (" + P["cca"] + ") and the Director of the " + WD.AOC + " (" + P["aoc"] + ")."),
    ]
    O.build(os.path.join(out, F["order"]), s, title="Administrative Order 2025-17", author=P["chief"],
            subject="Trial judges assigned to the criminal courts for 2026 and 2027", footer="Administrative Order "
            "2025-17", header="Supreme Court of the State of Halvern",
            created=dt.datetime(2025, 11, 26, 17, 45, 0, tzinfo=UTC),
            modified=dt.datetime(2025, 12, 2, 15, 12, 0, tzinfo=UTC))


def bulletin(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    s = [
        Paragraph("OFFICE OF LEGISLATIVE COUNSEL | STATE OF HALVERN", h2),
        Paragraph("Legislative Bulletin: Criminal Law Changes of the 2025 Session", h1),
        p("Bulletin 2025-06 | June 9, 2025 | " + P["counsel"] + ", Legislative Counsel"),
        Spacer(1, 4),
        Paragraph("Senate Bill 214: citation in lieu of custodial arrest", h2),
        p("SB 214 requires a peace officer who has probable cause to believe a person committed a misdemeanor to "
          "issue a written citation to appear, and release the person, instead of making a custodial arrest, unless "
          "an exception applies. " + LITERAL["cite"]),
        p("Exceptions: the officer may make a custodial arrest when the offense is domestic violence, a violation of "
          "a protective order, driving under the influence, or an offense involving a firearm; when the person "
          "cannot be identified, refuses to sign the citation, or has failed to appear on a citation in the past two "
          "years; or when arrest is needed to prevent imminent harm."),
        p("A cited case is filed with the court and proceeds like any other misdemeanor case. The first appearance is "
          "set on the citation, not less than 10 nor more than 30 days after it is issued."),
        Paragraph("House Bill 87: Judgeship Act of 2025", h2),
        p("HB 87 creates three trial judgeships in the criminal courts and appropriates their cost for fiscal years "
          "2026 and 2027. The Chief Justice assigns the judgeships by administrative order."),
        Paragraph("Senate Bill 302: retail theft thresholds", h2),
        p("SB 302 raises the value threshold for felony theft from 1,000 to 1,500 dollars for offenses committed on "
          "or after October 1, 2025. Offenses below the threshold are theft in the third degree."),
        Paragraph("House Bill 140: records of dismissed charges", h2),
        p("HB 140 seals the court record of a charge dismissed before trial 90 days after the dismissal, unless the "
          "prosecutor objects. Effective January 1, 2026."),
        Paragraph("Bills not enacted", h2),
        p("Senate Bill 9 (elimination of money bail for class D felonies) and House Bill 221 (pretrial detention "
          "hearings) were not enacted. The Judicial Council's uniform bail schedule is made under its rule-making "
          "power and does not require legislation."),
    ]
    O.build(os.path.join(out, F["bulletin"]), s, title="Legislative Bulletin 2025-06", author=P["counsel"],
            subject="Criminal law changes of the 2025 session", footer="Office of Legislative Counsel | Bulletin "
            "2025-06", header="Office of Legislative Counsel",
            created=dt.datetime(2025, 6, 4, 13, 20, 0, tzinfo=UTC),
            modified=dt.datetime(2025, 6, 9, 14, 55, 0, tzinfo=UTC))


HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
FILL = PatternFill("solid", fgColor="1F3864")
TITLE = Font(name="Calibri", bold=True, size=12)
NOTE = Font(name="Calibri", italic=True, size=9, color="595959")
MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
       "December"]


def _sheet(ws, title, sub, header, rows, widths, start=4):
    ws["A1"] = title
    ws["A1"].font = TITLE
    if sub:
        ws["A2"] = sub
        ws["A2"].font = NOTE
    for j, h in enumerate(header, 1):
        c = ws.cell(row=start, column=j, value=h)
        c.font, c.fill = HEAD, FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for i, r in enumerate(rows, start + 1):
        for j, v in enumerate(r, 1):
            ws.cell(row=i, column=j, value=v)
    for j, w in enumerate(widths):
        col = ws.cell(row=start, column=j + 1).column_letter
        ws.column_dimensions[col].width = w
    ws.freeze_panes = ws.cell(row=start + 1, column=3)


def report(out):
    """Pretrial services' monthly statistics by court, one sheet a year: money-bail custodial arraignments (core's
    monthly counts), releases on recognizance and interviews completed."""
    W = WD.world()
    rs = np.random.default_rng([C.SEED, 821])
    wb = Workbook()
    first = True
    for y in range(2019, 2026):
        rows = []
        for m in range(12):
            t = 12 * (y - 2019) + m
            for c in NAMES:
                n = int(W["cnt"][c][t])
                lam = C.COURTS[c]["n"] * 0.92 * C.SEAS[m] * (1.0 - 0.8 * C.COURTS[c]["law"] if t >= C.LAW else 1.0)
                if C.COVID[0] <= t < C.COVID[0] + 3:
                    lam *= 0.7
                ror = int(rs.poisson(lam))
                iv = int(rs.binomial(n + ror, 0.93))
                rows.append([MON[m] + " " + str(y), c, n, ror, iv])
        ws = wb.active if first else wb.create_sheet()
        first = False
        ws.title = str(y)
        _sheet(ws, "Pretrial Services monthly statistics, %d" % y, "Custodial arraignments by criminal court.",
               ["Month", "Court", "Custodial arraignments, money bail set", "Released on own recognizance",
                "Pretrial interviews completed"], rows, [16, 14, 18, 18, 18])
    wb.save(os.path.join(out, F["report"]))


def staffing(out):
    """Pretrial officers by court at the end of 2025 (texture: the golden never reads it)."""
    rs = np.random.default_rng([C.SEED, 831])
    rows = []
    for c in NAMES:
        auth = round(C.COURTS[c]["n"] / 14.0 + float(rs.uniform(0.5, 2.5)), 1)
        filled = round(auth - float(rs.choice([0.0, 0.5, 1.0, 1.0, 2.0])), 1)
        sup = int(rs.integers(140, 260) * auth / 6.0)
        rows.append([c, auth, filled, round(auth - filled, 1), sup, round(sup / filled, 1)])
    wb = Workbook()
    ws = wb.active
    ws.title = "Officers"
    _sheet(ws, "Pretrial officers by criminal court, December 31, 2025", "Full-time equivalents.",
           ["Court", "Authorized", "Filled", "Vacant", "Defendants under supervision", "Per filled officer"], rows,
           [14, 12, 10, 10, 16, 14])
    wb.save(os.path.join(out, F["staff"]))


def write_all(out):
    plan(out)
    schedule(out)
    order(out)
    bulletin(out)
    report(out)
    staffing(out)
