"""The commission's documents and working files in target/, beside the system exports pack.py writes:

  revenue_protection_policy.pdf   Revenue Protection: what the commission calls a valid fare, a sweep and a check, the
                                  no-fare rate and lost fare revenue as it defines them, and the funding rule
  counting_standard.pdf           Service Planning: what a boarding is, the time bands, the fleet's sensors and the
                                  supplier's acceptance test certificate
  service_plan_2027.xlsx          Service Planning: the 2027 timetable changes on the corridor routes and the plan's basis
  cost_schedule_2027.xlsx         Finance: the program's 2027 cost by corridor and the average fare per paid boarding

Each document says what a thing is, never how a figure is estimated. Both PDFs are exported by a word processor
(officepdf.build); both workbooks pass through postprocess.normalize_ooxml.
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
import world as WD  # noqa: E402

ORG = WD.ORG
EST = dt.timezone(dt.timedelta(hours=-5))
EDT = dt.timezone(dt.timedelta(hours=-4))
PEOPLE = WD.PEOPLE
FILES = {"policy": "revenue_protection_policy.pdf", "standard": "counting_standard.pdf",
         "plan": "service_plan_2027.xlsx", "cost": "cost_schedule_2027.xlsx"}
OFFICE = [  # (file, creator, last saved by, created, modified)
    (FILES["plan"], "Service Planning", "Service Planning", "2026-10-14T13:22:00Z", "2026-11-20T15:47:36Z"),
    (FILES["cost"], PEOPLE["finance"], PEOPLE["finance"], "2026-11-24T14:05:00Z", "2026-12-09T20:18:52Z"),
]
TEAM_COST, STOP_COST, RHO = core.TEAM_COST, core.STOP_COST, core.RHO
# the filed sentences the design note's Literal reader executes, held verbatim for checks.py and verify.py
LITERAL = {
    "boarding": "A boarding is one passage in through any door of a vehicle in revenue service; an alighting is one "
                "passage out.",
    "revenue_service": "Revenue service is a trip operated on the public timetable. Runs out of service (pull-outs, "
                       "pull-ins and runs between routes) are logged by the counting system and flagged as not in "
                       "service; they are not revenue service.",
    "bands": "AM peak 06:00 to 08:59, midday 09:00 to 14:59, PM peak 15:00 to 18:29 and evening 18:30 to the end of "
             "service.",
    "single_file": "single-file passages were counted within 1 per cent of the passages made",
    "check": "Each check is recorded for the stop at which it is made, with the vehicle, the stops ridden on that "
             "vehicle since the officers boarded it (0 at the stop where they boarded), the minutes from the start of "
             "the sweep to their boarding of the vehicle, the riders checked and the riders without a valid fare.",
    "sweep": "A sweep is a period during which officers inspect on one corridor; it starts when the first officers "
             "board a vehicle on the corridor that day.",
    "rate": "A corridor's no-fare rate in a time band is the share of riders on a vehicle without a valid fare when no "
            "inspection is under way on the vehicle and none has been seen on the corridor that day.",
    "years": "It is measured on the last three calendar years of checks.",
    "lost": "A corridor's lost fare revenue in a year is the sum over the four time bands of the corridor's boardings "
            "in the band times its no-fare rate in the band, times the corridor's average fare per paid boarding for "
            "2026 as Finance adopts it in the program cost schedule.",
    "carry": "For 2027, a corridor's boardings in each band are its 2026 boardings carried on the 2027 service plan's "
             "boardings factor for the corridor; the no-fare rate and the average fare stay at their measured values.",
    "rule": "The program is funded on a corridor for a year when 60 per cent of the fare revenue the corridor loses "
            "that year to riders without a valid fare covers the program's yearly cost on the corridor as the program "
            "cost schedule sets it.",
    "scope": "Each corridor is decided on its own figures: there is no network cap and no minimum number of "
             "corridors, and lost fare revenue is taken gross of what the program recovers.",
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
    small = ParagraphStyle("small", parent=body, fontSize=8.2, leading=10.4)
    return body, h1, h2, cell, hdr, small


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA0AB")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


# ----------------------------------------------------------------------------------------------- the policy
def policy(out):
    body, h1, h2, cell, hdr, small = _styles()
    p = lambda t: Paragraph(t, body)
    corr = ", ".join(WD.NAMES[:-1]) + " and " + WD.NAMES[-1]
    s = [
        Paragraph(ORG.upper() + " | REVENUE PROTECTION", h2),
        Paragraph("RP-1 Revenue Protection Policy", h1),
        p("Approved by the Board of Commissioners on 22 February 2024 | Section 3 amended 24 September 2026 | Owner: "
          + PEOPLE["lead"] + ", Manager, Revenue Protection"),
        Spacer(1, 4),
        Paragraph("1. Purpose and scope", h2),
        p("1.1 The commission's buses run on proof of payment: riders board at any door, most hold a pass, and a "
          "rider must show a valid fare when an officer asks for it. This policy sets what the commission counts as "
          "a valid fare and as fare revenue lost, and the rule by which the Board funds the fare inspection program "
          "corridor by corridor."),
        p("1.2 The program may run on the eight corridors of the route register: " + corr + ". Each corridor is "
          "the routes the route register assigns to it."),
        Paragraph("2. Definitions", h2),
        p("2.1 A valid fare is a pass, ticket or transfer that is valid for the trip and is shown when an officer "
          "asks for it. A rider who cannot show one has no valid fare."),
        p("2.2 " + LITERAL["sweep"] + " Officers work in uniformed teams or in plain-clothes pairs, and carry the "
          "inspection app on a handheld. " + LITERAL["check"]),
        p("2.3 " + LITERAL["rate"] + " " + LITERAL["years"]),
        p("2.4 " + LITERAL["lost"] + " " + LITERAL["carry"] + " Boardings and time bands are as the passenger "
          "counting standard (PCS-2) defines them."),
        Paragraph("3. Funding rule", h2),
        p("3.1 " + LITERAL["rule"] + " Sixty per cent is the share of lost fare revenue the program's business case "
          "counts as recoverable."),
        p("3.2 " + LITERAL["scope"]),
        p("3.3 The Manager, Revenue Protection, brings the corridor figures to the Board's regular February meeting, at "
          "which the Board votes on the corridors the program runs on in the coming year."),
        Paragraph("4. Penalties and appeals", h2),
        p("4.1 A rider without a valid fare may be issued a penalty fare of CAD 150, reduced to CAD 75 if paid within "
          "21 days. A rider who holds a pass but cannot show it may have the penalty cancelled by presenting the pass "
          "at a customer centre within 7 days."),
        p("4.2 A penalty may be appealed in writing to the Fare Review Officer within 30 days of issue. The Fare "
          "Review Officer's decision is final."),
        Paragraph("5. Records", h2),
        p("5.1 Check records are kept for seven years. On days the inspection app is unavailable, officers write "
          "their checks on paper sheets, which office staff key into the app."),
        p("5.2 Penalty and appeal records are kept for two years after the case closes."),
    ]
    O.build(os.path.join(out, FILES["policy"]), s, title="RP-1 Revenue Protection Policy", author=PEOPLE["lead"],
            subject="Valid fares, fare inspection and the funding rule for the fare inspection program",
            footer="RP-1 | Revenue Protection", created=dt.datetime(2026, 9, 25, 9, 41, 0, tzinfo=EDT),
            modified=dt.datetime(2026, 9, 25, 9, 41, 0, tzinfo=EDT),
            header=ORG + " | RP-1 Revenue Protection Policy")


# ----------------------------------------------------------------------------------------- the counting standard
def standard(out, w):
    body, h1, h2, cell, hdr, small = _styles()
    p = lambda t: Paragraph(t, body)
    q = np.random.default_rng(103_000 + WD.SEED)
    rows = [["Sensor type", "Test date", "Door", "Passages made, in", "Counted in", "Passages made, out", "Counted out"]]
    dates = {"A": "14 March 2011", "B": "2 June 2015", "C": "19 April 2018", "D": "7 February 2022"}
    for t in WD.SENSOR:
        for door in ("front", "rear"):
            made_in, made_out = int(q.integers(480, 521)), int(q.integers(480, 521))
            rows.append([t, dates[t], door, "{:,}".format(made_in), "{:,}".format(made_in + int(q.integers(-4, 3))),
                         "{:,}".format(made_out), "{:,}".format(made_out + int(q.integers(-4, 3)))])
    s = [
        Paragraph(ORG.upper() + " | SERVICE PLANNING", h2),
        Paragraph("PCS-2 Passenger Counting Standard", h1),
        p("Issue 4, approved 12 June 2025 | Owner: " + PEOPLE["apc"] + ", Senior Analyst, Passenger Counting"),
        Spacer(1, 4),
        Paragraph("1. What is counted", h2),
        p("1.1 " + LITERAL["boarding"] + " A passage is one person crossing a door's threshold."),
        p("1.2 " + LITERAL["revenue_service"]),
        p("1.3 The boardings of a route, a corridor or a period are the boardings of the trips in revenue service on "
          "it in that period. A corridor's routes are those the route register assigns to it."),
        Paragraph("2. Time bands", h2),
        p("2.1 A trip belongs to the time band of its scheduled departure from its first stop: " + LITERAL["bands"]
          + " A band holds its lower edge. Trips leaving before 06:00 belong to the evening band of the previous "
          "service day."),
        Paragraph("3. Equipment and records", h2),
        p("3.1 Every bus carries an overhead infrared sensor above each of its doors. The sensor fitted to a bus "
          "is recorded in the fleet and sensor register by type: A (fitted from 2011), B (from 2015), C (from 2018) "
          "and D (from 2022)."),
        p("3.2 The counting system assigns the passages of each door opening to the stop the bus is serving at the "
          "time. Each bus's log is uploaded at its depot after the service day, and after each month closes the "
          "counting system posts the month's summaries by route, direction, time band, sensor type and stop."),
        p("3.3 Stops are identified by their stop code. The counting system keeps its own spelling of stop names; "
          "the stop register gives both."),
        Paragraph("4. Acceptance of equipment", h2),
        p("4.1 A sensor type enters service once the supplier's acceptance test has been run on it under the "
          "conditions of Annex A and the certificate has been filed with Service Planning."),
        p("4.2 Sensors are cleaned at each bus's scheduled inspection. A sensor reported faulty is replaced at the "
          "depot."),
        Paragraph("Annex A. Acceptance test certificate", h2),
        Paragraph("Orlenko Sensor Systems Inc. | Certificate AT-0417, consolidated for sensor types A to D", small),
        p("Conditions: one person at a time passing through one door at walking pace, in and then out, at least 480 "
          "passages each way per door, with the bus stationary and the door fully open. Result: for each sensor type "
          "and door tested, " + LITERAL["single_file"] + "."),
        _grid(rows, [20, 28, 14, 26, 20, 26, 22], cell, hdr),
    ]
    O.build(os.path.join(out, FILES["standard"]), s, title="PCS-2 Passenger Counting Standard", author=PEOPLE["apc"],
            subject="What a boarding is, the time bands and the counting sensors", footer="PCS-2 issue 4 | Service Planning",
            created=dt.datetime(2025, 6, 12, 15, 2, 0, tzinfo=EDT), modified=dt.datetime(2025, 6, 13, 8, 47, 0, tzinfo=EDT),
            header=ORG + " | PCS-2 Passenger Counting Standard")


# ----------------------------------------------------------------------------------------------- workbooks
HEAD = Font(name="Calibri", bold=True, size=10)
BODY = Font(name="Calibri", size=10)
TITLE = Font(name="Calibri", bold=True, size=12)
FILL = PatternFill("solid", fgColor="DDEBF7")
THIN = Side(style="thin", color="A6A6A6")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)


def _table(ws, r0, header, rows, widths, fmt=None):
    for j, h in enumerate(header):
        c = ws.cell(row=r0, column=j + 1, value=h)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = ws.cell(row=r0 + 1 + i, column=j + 1, value=v)
            c.font, c.border = BODY, BOX
            if fmt and fmt[j]:
                c.number_format = fmt[j]
    for j, wdt in enumerate(widths):
        ws.column_dimensions[chr(65 + j)].width = wdt


PLAN_BASIS = [
    "Planned 2027 boardings on a corridor = 2026 boardings x (1 + 1.2 per cent underlying growth) x (1 + 0.40 x the "
    "corridor's change in weekday service hours).",
    "A corridor's weekday service hours are the scheduled running time, first stop to last stop, of every weekday trip "
    "on its routes in both directions.",
    "Its change in weekday service hours is the average over the twelve months of 2027 of its weekday service hours in "
    "each month, less its weekday service hours in the 2026 weekday timetable, as a share of the latter.",
    "A change takes effect on the first day of the month shown and holds to the end of 2027. A trip added to or "
    "withdrawn from a time band carries that band's scheduled running time for its route and direction in the 2026 "
    "timetable; minutes on every trip apply to every weekday trip of the route in both directions.",
    "The factor is planned 2027 boardings over 2026 boardings, stated to three decimals.",
]
WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
         "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]
LONGER = ["Extended to the new terminal", "Rerouted through the hospital campus", "Extended to the business park"]
SHORTER = ["Cut back to the interchange", "Straightened via the new bypass", "Loop removed at the far end"]


def change_words(x, q):
    """The change in the planner's words: a band's trips each way, or minutes on every trip with the reason."""
    if x["kind"] == "trips":
        v = abs(x["dn"])
        return "%s: %s %s trip%s each way" % (WD.BAND_LABEL[x["band"]], WORDS[v], "more" if x["dn"] > 0 else "fewer",
                                             "s" if v > 1 else "")
    v = abs(x["dmin"])
    why = str(q.choice(LONGER if x["dmin"] > 0 else SHORTER))
    return "%s: %s %s minute%s on every trip" % (why, WORDS[v], "more" if x["dmin"] > 0 else "fewer", "s" if v > 1 else "")


def plan(out, w):
    """The 2027 Annual Service Plan as Service Planning files it: the timetable change on each corridor route (core.py's
    plan["changes"]) and the planning basis the plan's boardings rest on. No hours, per cent, months-in-effect, weight,
    factor or boardings column: the plan states its basis and its changes."""
    G = w["G"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Timetable changes"
    ws["A1"] = "2027 Annual Service Plan: timetable changes on the corridor routes"
    ws["A1"].font = TITLE
    ws["A2"] = "Adopted by the Board of Commissioners on 19 November 2026. Weekday service; weekend timetables are set separately."
    ws["A2"].font = BODY
    q = np.random.default_rng(104_000 + WD.SEED)
    by_k = {R_["k"]: R_ for R_ in w["routes"]}
    ch = []
    for x in sorted(G["plan"]["changes"], key=lambda x: by_k[x["k"]]["new"]):
        R_ = by_k[x["k"]]
        assert int(G["plan"]["corr"][x["k"]]) == R_["c"]
        tr = x["kind"] == "trips"
        ch.append([R_["new"], R_["corridor"], change_words(x, q), "1 %s 2027" % x["month"],
                   WD.BAND_LABEL[x["band"]] if tr else None, int(x["dn"]) if tr else None,
                   None if tr else int(x["dmin"])])
    _table(ws, 4, ["Route", "Corridor", "Change", "Takes effect", "Time band", "Trips each way", "Minutes on every trip"],
           ch, [8, 12, 58, 16, 11, 10, 11], [None, None, None, None, None, "+0;-0;0", "+0;-0;0"])
    ws.freeze_panes = "A5"
    ws2 = wb.create_sheet("Planning basis")
    for i, t in enumerate(PLAN_BASIS):
        c = ws2.cell(row=1 + i, column=1, value=t)
        c.font = BODY
        c.alignment = Alignment(wrap_text=True, vertical="top")
        ws2.row_dimensions[1 + i].height = 30 if len(t) < 200 else 45
    ws2.column_dimensions["A"].width = 110
    path = os.path.join(out, FILES["plan"])
    wb.save(path)


def cost(out, w):
    G = w["G"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Program cost 2027"
    ws["A1"] = "Fare inspection program: cost schedule for 2027 (CAD thousand a year)"
    ws["A1"].font = TITLE
    ws["A2"] = "Finance, " + PEOPLE["finance"] + ". Stops covered are the corridor routes' stops in the stop register."
    ws["A2"].font = BODY
    rows = []
    for c, nm in enumerate(WD.NAMES):
        n = int(G["stops"][c])
        rows.append([nm, TEAM_COST, n, STOP_COST, round(STOP_COST * n, 1), round(TEAM_COST + STOP_COST * n, 1)])
    _table(ws, 4, ["Corridor", "Inspection team", "Stops covered", "Cost per stop", "Stop cost", "Corridor cost"], rows,
           [14, 16, 14, 14, 12, 14], [None, "0.0", "0", "0.0", "0.0", "0.0"])
    tot = len(rows) + 5
    ws.cell(row=tot, column=1, value="Program").font = HEAD
    ws.cell(row=tot, column=6, value=round(float(sum(r_[5] for r_ in rows)), 1)).number_format = "0.0"
    ws.freeze_panes = "A5"
    ws2 = wb.create_sheet("Average fare 2026")
    ws2["A1"] = "Average fare per paid boarding, 2026 (CAD), as adopted by Finance on 8 December 2026"
    ws2["A1"].font = TITLE
    _table(ws2, 3, ["Corridor", "Average fare per paid boarding (CAD)"],
           [[nm, float(G["fare"][c])] for c, nm in enumerate(WD.NAMES)], [14, 22], [None, "0.00"])
    ws2.freeze_panes = "A4"
    path = os.path.join(out, FILES["cost"])
    wb.save(path)


def write_all(out, w=None):
    w = w or WD.world()
    policy(out)
    standard(out, w)
    plan(out, w)
    cost(out, w)
