"""The authority's documents and working files in target/, beside the system exports pack.py writes:

  aton_availability_standard.pdf      Marine Services: the IALA categories and targets, the districts' categories, what
                                      unavailable and the hours of darkness mean, the district measure, the measurement
                                      year, and how a solar light's autonomy is assessed
  halcyon_sl40_datasheet.pdf          the lantern maker's technical data for the SL-40
  inspection_plan_2027-28.xlsx        the depots' rounds for 2027-28, with the first rounds of 2028-29, and the visit
                                      schedule light by light
  works_programme_2027-28.xlsx        Engineering's capital works list for 2027-28
  availability_returns_2019-2027.xlsx the monthly availability return Marine Services files, by its own stated method
  lamp_spares_stock_2027-09.xlsx      the two depots' lamp and spares stock count

Each document says what a thing is, never how a figure is estimated. Both PDFs are exported by a word processor
(officepdf.build); every workbook passes through postprocess.normalize_ooxml in build.py.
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
PEOPLE = WD.PEOPLE
AEDT = dt.timezone(dt.timedelta(hours=11))
AEST = dt.timezone(dt.timedelta(hours=10))
T = C.T
# (file, creator, last saved by, created, modified)
OFFICE = [
    (F["plan"], PEOPLE["marine_services"], "Ketch Point depot", "2027-07-19T00:12:00Z", "2027-08-26T05:41:17Z"),
    (F["works"], PEOPLE["engineering"], PEOPLE["engineering"], "2027-05-03T23:30:00Z", "2027-09-14T06:02:48Z"),
    (F["returns"], PEOPLE["marine_services"], PEOPLE["marine_services"], "2019-11-06T22:15:00Z", "2027-10-06T03:27:55Z"),
    (F["spares"], "Swanwick depot", "Swanwick depot", "2024-02-12T21:40:00Z", "2027-10-01T01:16:39Z"),
]
# the filed sentences the design note's pinning list homes, held verbatim for checks.py and verify.py
LITERAL = {
    "unavailable": "An aid is unavailable on any hour of darkness in which it does not show its charted character at "
                   "its nominal range.",
    "darkness": "The hours of darkness are sunset to sunrise at the harbour, night by night, as the harbour almanac "
                "gives them.",
    "measure": "A district's unavailability over a period is the unavailable aid-hours of darkness of all its aids on "
               "the register, over the aid-hours of darkness of those aids, in per cent; it falls short of its target "
               "by the amount it exceeds the target for its category.",
    "year": "The measurement year runs from 1 October to 30 September.",
    "autonomy": "The autonomy of a solar-powered aid, and any figure for a solar-powered aid that depends on the "
                "weather, is assessed over the full daily solar record of the Corran Point climate station, from 1 "
                "October 1965.",
    "range": "Nominal range 4 nautical miles at rated intensity (meteorological visibility 10 nautical miles).",
    "save": "In battery-save the lamp runs at 40 per cent of its rated intensity and of its rated draw.",
    "factory": "Factory settings: battery-save 11.85 V, restore 12.15 V.",
    "adjust": "Adjustable: battery-save 11.80 to 12.30 V; restore 11.90 to 12.80 V, and at least 0.10 V above the "
              "battery-save setting.",
    "status": "LIT: the lamp is energised. FAULT: lamp or controller fault. LVD: the low-voltage disconnect has "
              "operated during the night.",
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


# --------------------------------------------------------------------------------------------- the standard
def standard(out):
    body, h1, h2, cell, hdr, small = _styles()
    p = lambda t: Paragraph(t, body)
    dist = [["District", "Code", "IALA category", "Unavailability target"]]
    for g, n in enumerate(C.NAMES):
        cat = WD.CATEGORY[float(C.D[g][1])]
        dist.append([n, WD.CODE[n], "Category %d" % cat, "%.1f per cent" % C.D[g][1]])
    s = [
        Paragraph(ORG.upper() + " | MARINE SERVICES", h2),
        Paragraph("MS-04 Aids to Navigation Availability Standard", h1),
        p("Issue 3, approved by the Harbour Master on 18 March 2025 | Owner: " + PEOPLE["marine_services"] +
          ", Manager, Marine Services"),
        Spacer(1, 4),
        Paragraph("1. Purpose and scope", h2),
        p("1.1 This standard sets the availability the Authority's aids to navigation are to achieve, and how "
          "availability is measured, for every lit aid on the aids to navigation register in the nine navigation "
          "districts of the port of Corran."),
        p("1.2 It follows the IALA categories of availability for aids to navigation. A district takes the category of "
          "the traffic it serves; every aid in a district is held to the district's category."),
        Paragraph("2. Categories and targets", h2),
        _grid([["IALA category", "Serves", "Availability", "Unavailability target"],
               ["Category 1", "aids of vital navigational significance", "99.8 per cent", "0.2 per cent"],
               ["Category 2", "aids of important navigational significance", "99.0 per cent", "1.0 per cent"],
               ["Category 3", "aids of necessary navigational significance", "97.0 per cent", "3.0 per cent"]],
              [24, 66, 30, 40], cell, hdr),
        Spacer(1, 6),
        _grid(dist, [44, 18, 34, 40], cell, hdr),
        Paragraph("3. Definitions", h2),
        p("3.1 " + LITERAL["unavailable"] + " The charted character and nominal range are those on the register."),
        p("3.2 " + LITERAL["darkness"]),
        p("3.3 " + LITERAL["measure"]),
        p("3.4 " + LITERAL["year"]),
        Paragraph("4. Solar-powered aids", h2),
        p("4.1 " + LITERAL["autonomy"]),
        p("4.2 A solar-powered aid is sized at installation for the station's record at that time. Panels are cleaned "
          "at each depot visit."),
        Paragraph("5. Monitoring and records", h2),
        p("5.1 Aids fitted with telemetry report to the lantern monitoring system each night. Aids without telemetry "
          "are visited on the depots' inspection rounds under the year's inspection plan."),
        p("5.2 A fault on any aid, however it comes to notice, is logged by the VTS desk or by the depot that "
          "maintains the aid, and the repair date is entered when the aid is restored."),
        p("5.3 Marine Services files a monthly availability return with the Harbour Master."),
    ]
    O.build(os.path.join(out, F["standard"]), s, title="MS-04 Aids to Navigation Availability Standard",
            author=PEOPLE["marine_services"], subject="Availability categories, targets and measurement",
            footer="MS-04 issue 3 | Marine Services", created=dt.datetime(2025, 3, 18, 10, 24, 0, tzinfo=AEDT),
            modified=dt.datetime(2025, 3, 18, 16, 7, 0, tzinfo=AEDT),
            header=ORG + " | MS-04 Aids to Navigation Availability Standard")


# ---------------------------------------------------------------------------------------------- the datasheet
def datasheet(out):
    body, h1, h2, cell, hdr, small = _styles()
    p = lambda t: Paragraph(t, body)
    volts = [["State of charge", "Rest voltage"]]
    for q in range(0, 101, 10):
        volts.append(["%d per cent" % q, "%.3f V" % (C.V0 + C.VS * q / 100.0)])
    s = [
        Paragraph("HALCYON MARINE PTY LTD | TECHNICAL DATA", h2),
        Paragraph("SL-40 Self-Contained Solar Marine Lantern", h1),
        p("Document TD-SL40, revision D, May 2024"),
        Spacer(1, 4),
        Paragraph("1. Optical", h2),
        p("LED light source, 360 degree horizontal output, IALA colours red, green, white and yellow. " +
          LITERAL["range"] + " Programmable flash character from the IALA list."),
        Paragraph("2. Power", h2),
        p("12 V valve-regulated lead-acid battery, 100, 120 or 140 Ah. Solar panel 30 to 90 W on the lantern's own "
          "mount. Charge controller with temperature compensation."),
        _grid([["Load", "Draw"],
               ["Controller and AIS transponder (continuous)", "%.2f Ah per 12 hours" % C.A_AIS],
               ["Lamp at rated intensity", "as programmed for the installation's character and range, stated in Ah "
                                           "per 12 hours at commissioning"],
               ["Lamp in battery-save", "40 per cent of the lamp's rated draw"]], [80, 90], cell, hdr),
        Spacer(1, 6),
        p("Battery rest voltage is linear in state of charge between %.2f V (empty) and %.2f V (full):" % (
            C.V0, C.V0 + C.VS)),
        _grid(volts, [40, 40], cell, hdr),
        Paragraph("3. Battery management", h2),
        p("3.1 Low-voltage disconnect: the lamp is switched off when the battery falls to %.2f V; the controller and "
          "the AIS transponder stay on. The lamp returns at the next dusk at which the battery stands above that "
          "voltage." % C.VLVD),
        p("3.2 Battery-save: the lamp drops to battery-save when the battery falls below the battery-save voltage, "
          "and returns to rated intensity at a dusk at which the battery stands at or above the restore voltage. " +
          LITERAL["save"]),
        p("3.3 " + LITERAL["factory"] + " " + LITERAL["adjust"] + " Settings are made at the service port."),
        Paragraph("4. Monitoring", h2),
        p("4.1 The unit reports once a night over GSM: the battery voltage at dusk (lamp switch-on) and at dawn "
          "(lamp switch-off), to 0.01 V, and a status. Reports that cannot be sent are held and sent when the link "
          "returns."),
        p("4.2 Status: " + LITERAL["status"]),
        Paragraph("5. Environmental", h2),
        p("Operating temperature minus 20 to plus 60 degrees C. Ingress protection IP68. Design life 12 years for the "
          "lantern, 5 to 8 years for the battery at sea-level temperatures."),
    ]
    O.build(os.path.join(out, F["datasheet"]), s, title="SL-40 Technical Data", author="Halcyon Marine",
            subject="SL-40 self-contained solar marine lantern", footer="TD-SL40 rev D | Halcyon Marine Pty Ltd",
            created=dt.datetime(2024, 5, 21, 11, 3, 0, tzinfo=AEST),
            modified=dt.datetime(2024, 5, 21, 14, 48, 0, tzinfo=AEST))


# ------------------------------------------------------------------------------------------ workbooks: shared bits
HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
FILL = PatternFill("solid", fgColor="1F4E79")
TITLE = Font(name="Calibri", bold=True, size=12)
NOTE = Font(name="Calibri", italic=True, size=9, color="595959")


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
        ws.column_dimensions[chr(65 + j)].width = w
    ws.freeze_panes = ws.cell(row=start + 1, column=1)


# ---------------------------------------------------------------------------------------------- the inspection plan
def plan(out):
    W = WD.world()
    A = WD.aids()
    r = np.random.default_rng([C.SEED, 821])
    vis = []
    for k in np.where(~W["mon"])[0]:
        for t in np.where(W["insp"][k, T:])[0]:
            vis.append((A[k]["g"], int(T + t), int(k)))
    vis.sort()
    rounds, sched, last = [], [], {}
    for g, t, k in vis:
        a = A[k]
        if g not in last or t - last[g]["end"] > 7:
            season = "2027-28" if t < T + C.FW else "2028-29"
            n = sum(1 for x in rounds if x["g"] == g and x["season"] == season) + 1
            last[g] = dict(g=g, season=season, ref="%s-%s-%d" % (a["code"], season, n), start=t, end=t,
                           crew="%s crew %s" % (a["depot"], "AB"[int(r.integers(0, 2))]), n=0)
            rounds.append(last[g])
        last[g]["end"] = t
        last[g]["n"] += 1
        sched.append([last[g]["ref"], WD.night_date(t), a["no"], a["name"], a["district"]])
    wb = Workbook()
    ws = wb.active
    ws.title = "Rounds"
    rows = [[x["ref"], C.NAMES[x["g"]], x["season"] + (" (provisional)" if x["season"] == "2028-29" else ""),
             WD.night_date(x["start"]), WD.night_date(x["end"]), x["n"], x["crew"]] for x in
            sorted(rounds, key=lambda x: (x["start"], x["g"]))]
    _sheet(ws, "Inspection plan 2027-28: rounds of the lights without telemetry",
           "Ketch Point and Swanwick depots. 2028-29 rounds to April 2029 are provisional.",
           ["Round", "District", "Season", "Planned start", "Planned finish", "Lights", "Crew"], rows,
           [16, 18, 22, 14, 14, 8, 18])
    for row in ws.iter_rows(min_row=5, min_col=4, max_col=5):
        for c in row:
            c.number_format = "dd/mm/yyyy"
    ws2 = wb.create_sheet("Visit schedule")
    _sheet(ws2, "Visit schedule by light", None, ["Round", "Planned date", "Aid no", "Aid name", "District"],
           sorted(sched, key=lambda x: (x[1], x[2])), [16, 14, 9, 30, 18], start=3)
    for row in ws2.iter_rows(min_row=4, min_col=2, max_col=2):
        for c in row:
            c.number_format = "dd/mm/yyyy"
    wb.save(os.path.join(out, F["plan"]))


# ------------------------------------------------------------------------------------------- the works programme
def works(out):
    W = WD.world()
    A = WD.aids()
    r = np.random.default_rng([C.SEED, 822])
    conv = [A[k] for k in np.where(W["conv"])[0]]
    insvc = dt.date.fromisoformat(C.WORKS[2])
    rows = []
    jn = 2700 + int(r.integers(10, 60))
    for a in conv:
        jn += 1 + int(r.integers(0, 3))
        done = insvc - dt.timedelta(days=int(r.integers(2, 19)))
        rows.append(["CW%d" % jn, a["no"], a["name"], a["district"], "Replace buoy with piled beacon",
                     "Tasman Piling", done, insvc, int(r.integers(118, 171)) * 1000, "contracted"])
    other = [("", "Ketch Point depot", "Ketch Point", "Depot workshop roof replacement", "Huon Building", 2028, 2, 214000),
             ("", "VTS Corran", "Harbour Entrance", "VTS console replacement, second operator position",
              "Maritime Systems Tasmania", 2028, 5, 386000),
             ("", "Main Channel", "Main Channel", "Channel marker jetty repainting", "Derwent Coatings", 2027, 11, 58000),
             ("", "Swanwick depot", "Swanwick", "Workboat Kestrel engine overhaul", "Southern Marine Engineering", 2028,
              3, 97000),
             ("", "Inner Basin", "Inner Basin", "Berth 4 fender replacement", "Tasman Piling", 2028, 1, 142000),
             ("", "Corran Hill", "Harbour Entrance", "AIS shore station antenna mast renewal", "Maritime Systems Tasmania",
              2028, 4, 71000),
             ("", "Marina Approach", "Marina Approach", "Public pontoon lighting upgrade", "Huon Electrical", 2027, 12,
              33000)]
    for aid, nm, dist, work, con, y, m, cost in other:
        jn += 1 + int(r.integers(0, 3))
        rows.append(["CW%d" % jn, aid, nm, dist, work, con, dt.date(y, m, int(r.integers(5, 26))), None, cost,
                     ["contracted", "tendered", "approved"][int(r.integers(0, 3))]])
    rows.sort(key=lambda x: x[0])
    wb = Workbook()
    ws = wb.active
    ws.title = "Programme"
    _sheet(ws, "Capital works programme 2027-28", "Engineering. Budget figures in AUD, excluding GST.",
           ["Job", "Aid no", "Asset", "District", "Work", "Contractor", "Planned completion", "In service", "Budget AUD",
            "Status"], rows, [10, 8, 32, 17, 44, 26, 14, 12, 12, 11])
    for row in ws.iter_rows(min_row=5, min_col=7, max_col=8):
        for c in row:
            c.number_format = "dd/mm/yyyy"
    for row in ws.iter_rows(min_row=5, min_col=9, max_col=9):
        for c in row:
            c.number_format = "#,##0"
    wb.save(os.path.join(out, F["works"]))


# ------------------------------------------------------------------------------------- the monthly availability return
def return_rows():
    """the monthly return by its own stated method: an unmonitored light unavailable from the night its fault was
    logged (reported or found) to its repair, a monitored lantern on its FAULT and LVD events."""
    W = WD.world()
    ga = W["ga"]
    ev = W["ev"]
    dates = [WD.night_date(t) for t in range(T)]
    month = np.array([d.year * 12 + d.month - 1 for d in dates])
    hrs = np.zeros((C.ND, T))
    for k, s, d, kind, rep in ev:
        e = min(int(rep), T)
        if kind < 2:
            hrs[ga[k], int(d):e] += C.HD[int(d):e]
        else:
            hrs[ga[k], int(d):e] += C.HD[int(d):e]
    for i, k in enumerate(W["mk"]):
        hrs[ga[k]] += W["off"][i]
    n = np.array([(ga == g).sum() for g in range(C.ND)])
    rows = []
    for m in sorted(set(month)):
        sel = month == m
        y, mo = divmod(int(m), 12)
        for g in range(C.ND):
            ah = n[g] * C.HD[:T][sel].sum()
            u = hrs[g, sel].sum()
            pct = 100.0 * u / ah
            tgt = float(C.D[g][1])
            rows.append([dt.date(y, mo + 1, 1), C.NAMES[g], WD.CATEGORY[tgt], int(n[g]), round(float(ah), 1),
                         round(float(u), 1), round(pct, 3), tgt, "yes" if pct <= tgt else "no"])
    return rows


def returns(out):
    wb = Workbook()
    ws = wb.active
    ws.title = "Monthly return"
    _sheet(ws, "Aids to navigation availability: monthly return to the Harbour Master",
           "Unavailable aid-hours: lights without telemetry from the logged report or round find to the repair; "
           "lanterns with telemetry on their FAULT and LVD events. Hours of darkness from the harbour almanac.",
           ["Month", "District", "IALA category", "Aids", "Aid-hours of darkness", "Unavailable aid-hours",
            "Unavailability %", "Target %", "Within target"], return_rows(), [12, 18, 10, 7, 14, 14, 13, 9, 10])
    for row in ws.iter_rows(min_row=5, min_col=1, max_col=1):
        for c in row:
            c.number_format = "mmm yyyy"
    wb.save(os.path.join(out, F["returns"]))


# ------------------------------------------------------------------------------------------- the spares stock count
def spares(out):
    r = np.random.default_rng([C.SEED, 823])
    items = [("HM-4021", "SL-40 lamp module, red"), ("HM-4022", "SL-40 lamp module, green"),
             ("HM-4023", "SL-40 lamp module, white"), ("HM-4030", "SL-40 controller board"),
             ("HM-4044", "SL-40 GSM modem"), ("HM-4051", "SL-40 solar panel 50 W"), ("HM-4052", "SL-40 solar panel 70 W"),
             ("BT-120V", "VRLA battery 12 V 120 Ah"), ("BT-100V", "VRLA battery 12 V 100 Ah"),
             ("BT-140V", "VRLA battery 12 V 140 Ah"), ("TM-T3L", "Tidemark T3 lantern, complete"),
             ("TM-T5L", "Tidemark T5 lantern, complete"), ("BL-2F", "Brightline BL-2 flasher unit"),
             ("BL-2P", "Brightline BL-2 primary cell pack"), ("GN-CBL", "Lantern cable tail 2 m"),
             ("GN-GSK", "Lantern lens gasket set"), ("GN-BRD", "Bird spike kit")]
    rows = []
    for depot in ("Ketch Point", "Swanwick"):
        for code, desc in items:
            hand = int(r.integers(0, 24))
            rows.append([depot, code, desc, hand, int(r.integers(2, 8)), round(float(r.uniform(40, 1900)), 2),
                         dt.date(2027, 9, int(r.integers(22, 30)))])
    wb = Workbook()
    ws = wb.active
    ws.title = "Stock"
    _sheet(ws, "Lamp and spares stock count, September 2027", "Depot stores. Unit costs AUD excluding GST.",
           ["Depot", "Part no", "Description", "On hand", "Reorder at", "Unit cost AUD", "Counted"], rows,
           [13, 10, 34, 9, 10, 13, 12])
    for row in ws.iter_rows(min_row=5, min_col=7, max_col=7):
        for c in row:
            c.number_format = "dd/mm/yyyy"
    wb.save(os.path.join(out, F["spares"]))


def write_all(out):
    standard(out)
    datasheet(out)
    plan(out)
    works(out)
    returns(out)
    spares(out)
