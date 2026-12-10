"""The documents and workbooks in target/, beside the exports pack.py writes:

  flood_warning_policy_2027.pdf     the council's flood warning policy for 2027 (the governing document)
  port_dredging_plan_2027.pdf       the port's channel programme and its 2027 maintenance dredge
  tipping_bucket_manual.pdf         the rain gauge maker's manual
  dredging_log.xlsx                 the port's dredging campaigns
  river_gauge_register.xlsx         the river stations
  rain_gauge_asset_register.xlsx    the rain gauges
  coastal_defence_inspections.xlsx  the council's sea defence inspections

Each document says what a thing is, never how a figure is estimated. The PDFs are exported by a word processor
(officepdf.build); every workbook passes through postprocess.normalize_ooxml in build.py.
"""
import datetime as dt
import math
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
P = WD.PEOPLE
GMT = dt.timezone.utc
BST = dt.timezone(dt.timedelta(hours=1))
OFFICE = [
    (F["dredge"], "LFPA Hydrographic", P["harbour"], "2012-11-14T09:20:00Z", "2026-10-07T15:41:26Z"),
    (F["rreg"], P["hydrometry"], P["hydrometry"], "2019-02-04T10:05:00Z", "2026-12-15T11:22:47Z"),
    (F["assets"], P["hydrometry"], "Burnfoot Environmental", "2016-08-23T13:40:00Z", "2026-12-18T09:03:12Z"),
    (F["defence"], "Coastal Engineering", "Coastal Engineering", "2023-04-03T08:55:00Z", "2026-11-27T16:14:05Z"),
]
# the filed sentences the design note's pinning list homes, held verbatim for checks.py and verify.py
LITERAL = {
    "list": "Each December the council lists the towns expected to receive 8.0 or more flood alerts in the coming "
            "year, coastal, river and surface-water alerts counted together.",
    "coming": "A town's expected alerts for the coming year are the alerts it can expect in that year as planned (the "
              "channel, the defences and the gauges as they will stand in that year), on the long-run climate of "
              "each record the council and its partners hold, taken over the full period of the record.",
    "coastal": "A coastal alert tide is a high water at the town's tide gauge at or above the town's coastal alert "
               "level in Table 1; every high water that reaches the level is an alert.",
    "river": "A river alert flood is a peak flow at the town's river gauge at or above the town's warning flow in "
             "Table 2; peaks less than 72 hours apart are one flood.",
    "storm": "A storm is rain at a gauge separated from other rain by at least six hours without a tip.",
    "pluvial": "A surface-water alert storm is a storm in which the rain that fell in any 60 consecutive minutes at "
               "the town's rain gauge reaches the town's threshold in Table 3. The threshold is a depth of rain that "
               "fell, not a count of the gauge's tips.",
    "plan": "The channel will be declared at its maintained depth of 11.5 m below chart datum from 20 April 2027.",
    "design": "Phase 3 (2029) deepens the channel to the programme's design depth of 13.5 m below chart datum.",
    "maker": "For a new bucket k is 0.0010 per mm/h.",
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


# ---------------------------------------------------------------------------------------------- the policy
def policy(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    t1 = [["Town", "Tide gauge", "Coastal alert level (m above chart datum)"]]
    for k in ("A", "B", "C", "D"):
        t1.append([WD.NAMES[k], "%s %s" % (WD.TIDE[k][0], WD.TIDE[k][1]), "%.2f" % WD.coastal_alert_cd(k)])
    t2 = [["Town", "River gauge", "Warning flow (m3/s)"]]
    for k in ("B", "E", "F", "H"):
        tc = WD.RIVERS[k][2]
        t2.append([WD.NAMES[k], "%s %s" % (tc[0], tc[1]), "%.1f" % WD.warn_flow(k)])
    t3 = [["Town", "Rain gauge", "Threshold (mm of rain in 60 minutes)"]]
    for k in WD.TOWNS:
        t3.append([WD.NAMES[k], "%s %s" % (WD.RAIN[k][0], WD.RAIN[k][1]), "%.1f" % WD.LEVELS()["TL"][k]])
    s = [
        Paragraph(WD.ORG.upper() + " | ROADS AND INFRASTRUCTURE | FLOOD RISK MANAGEMENT", h2),
        Paragraph("Flood Warning Policy 2027", h1),
        p("Approved by the Environment and Infrastructure Committee on 26 November 2026; applies from 1 January 2027. "
          "Owner: %s, Flood Risk Manager." % P["flood"]),
        Spacer(1, 4),
        Paragraph("1. The service", h2),
        p("1.1 The council's flood warning service issues flood alerts to residents and businesses in eight towns: "
          "Arnmouth, Brackley Quay, Carran, Dunlin Bay, Elmsford, Fennick, Glenarrow and Hallowmoss. Alerts go out by "
          "text, telephone and the council's website."),
        p("1.2 Coastal alerts are issued to the four towns in Table 1, river alerts to the four towns in Table 2 and "
          "surface-water alerts to all eight towns."),
        Paragraph("2. Flood alerts", h2),
        p("2.1 " + LITERAL["coastal"]),
        _grid(t1, [36, 62, 62], cell, hdr),
        Spacer(1, 6),
        p("2.2 " + LITERAL["river"]),
        _grid(t2, [36, 78, 46], cell, hdr),
        Spacer(1, 6),
        p("2.3 " + LITERAL["storm"] + " " + LITERAL["pluvial"]),
        _grid(t3, [36, 78, 46], cell, hdr),
        Spacer(1, 6),
        p("2.4 Levels, flows and thresholds are reviewed every three years with the towns' community councils. Those "
          "above apply from 1 January 2027."),
        Paragraph("3. The Frequent Alert Programme", h2),
        p("3.1 " + LITERAL["list"] + " A listed town receives trained flood wardens and the property flood protection "
          "grant for that year."),
        p("3.2 " + LITERAL["coming"]),
        p("3.3 The list is approved by the Flood Risk Manager and reported to the committee in January."),
        Paragraph("4. Gauges", h2),
        p("4.1 The council's tide gauges, river stations and rain gauges are run by Hydrometry (%s, Hydrometry "
          "Officer). Channel depths are the port's (Lorne Firth Port Authority, the Harbour Master); tidal "
          "predictions are the hydrographic office's." % P["hydrometry"]),
        p("4.2 A gauge that is out of service for more than 48 hours is reported to the duty officer, who issues "
          "alerts for that town from the neighbouring gauge or from forecasts until it returns."),
        Paragraph("5. Review", h2),
        p("5.1 This policy is reviewed each autumn. Comments to the Flood Risk Manager, Lorne Firth Council, "
          "Roads and Infrastructure, Council Offices, Carran."),
    ]
    O.build(os.path.join(out, F["policy"]), s, title="Flood Warning Policy 2027", author=P["flood"],
            subject="Flood alerts and the Frequent Alert Programme", footer="Flood Warning Policy 2027 | Lorne Firth "
            "Council", created=dt.datetime(2026, 11, 12, 14, 18, 0, tzinfo=GMT),
            modified=dt.datetime(2026, 11, 27, 10, 41, 0, tzinfo=GMT), header=WD.ORG + " | Flood Warning Policy 2027")


# ---------------------------------------------------------------------------------------------- the port's plan
def plan(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    reach = [["Reach", "Chainage (km)", "Width (m)", "Maintained depth from 20 April 2027 (m below CD)"]]
    for code, name, a, b in WD.REACHES:
        reach.append(["%s %s" % (code, name), "%.1f to %.1f" % (a, b), "200", "11.5"])
    s = [
        Paragraph(WD.PORT.upper(), h2),
        Paragraph("Approach Channel Programme: Plan for 2027", h1),
        p("Issued by %s, Harbour Master, 14 October 2026" % P["harbour"]),
        Spacer(1, 4),
        Paragraph("1. The channel", h2),
        p("1.1 The maintained approach channel runs 19.5 km from Dunlin Bay to the berths at Brackley Quay in three "
          "reaches. Arnmouth lies on the open coast west of the firth's mouth, outside the maintained channel."),
        _grid(reach, [70, 26, 20, 46], cell, hdr),
        Spacer(1, 6),
        Paragraph("2. The programme", h2),
        p("2.1 Phase 1 (2021 to 2023) deepened the channel from its long-standing 8.0 m in three capital campaigns, "
          "completed each October and recorded in the dredging log. Phase 2 (2024 to 2028) holds the channel at "
          "11.5 m by maintenance dredging. " + LITERAL["design"]),
        p("2.2 No maintenance dredging took place in 2024, 2025 or 2026 while the disposal licence was renewed. The "
          "renewed licence was granted in August 2026."),
        Paragraph("3. The 2027 maintenance dredge", h2),
        p("3.1 A trailing suction hopper dredger works the three reaches from 22 March 2027, inner reach first. "
          + LITERAL["plan"]),
        p("3.2 Estimated volume 9.6 million cubic metres, to the licensed disposal site at Ardnish Deep. A notice to "
          "mariners will be issued before work starts."),
        p("3.3 No further dredging is planned for 2027. The half-yearly hydrographic surveys continue in March and "
          "September."),
        Paragraph("4. Phase 3", h2),
        p("4.1 Phase 3 is subject to the Harbour Revision Order now in preparation. Its consents, design and "
          "disposal arrangements will be set out in the plan for 2028."),
    ]
    O.build(os.path.join(out, F["plan"]), s, title="Approach Channel Programme: Plan for 2027", author=P["harbour"],
            subject="Channel maintenance and deepening", footer="LFPA approach channel plan 2027",
            created=dt.datetime(2026, 10, 9, 11, 2, 0, tzinfo=BST),
            modified=dt.datetime(2026, 10, 14, 9, 37, 0, tzinfo=BST))


# ---------------------------------------------------------------------------------------------- the maker's manual
def manual(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    spec = [["Item", "TB-200", "TB-200S"],
            ["Collecting area", "400 cm2", "400 cm2"],
            ["Bucket", "0.2 mm of rain per tip", "0.2 mm of rain per tip"],
            ["Output", "reed switch, one contact closure per tip", "reed switch, one contact closure per tip"],
            ["Body", "aluminium, powder coated", "stainless steel"],
            ["Pivot", "stainless steel spindle in twin bearings, part TB-P2", "as TB-200, part TB-P2"]]
    s = [
        Paragraph("CORVALE INSTRUMENTS LTD", h2),
        Paragraph("TB-200 and TB-200S Tipping Bucket Rain Gauges: Installation, Calibration and Maintenance", h1),
        p("Manual M-TB200, issue 4, March 2018"),
        Spacer(1, 4),
        Paragraph("1. Specification", h2),
        _grid(spec, [36, 62, 62], cell, hdr),
        Spacer(1, 6),
        Paragraph("2. Installation", h2),
        p("2.1 Mount the gauge level on a firm base, the rim 0.5 m above the ground or on a roof clear of walls, trees "
          "and overhangs. Check the level with the built-in bubble after fixing."),
        p("2.2 Connect the reed switch to a logger counting closures. A logger that records tips by the minute keeps "
          "the timing of intense rain."),
        Paragraph("3. Dynamic calibration", h2),
        p("3.1 Rain keeps entering the bucket while it tips, so the depth of rain behind each tip rises with the "
          "rainfall intensity. Each gauge leaves the factory with a dynamic calibration: the depth per tip is "
          "0.2 (1 + kI) mm, where I is the rainfall intensity in mm/h. " + LITERAL["maker"]),
        p("3.2 At 50 mm/h a new bucket therefore delivers 0.210 mm per tip, and at 150 mm/h 0.230 mm per tip."),
        Paragraph("4. Field checks", h2),
        p("4.1 A field check is run with a constant-head field calibrator on the gauge in place. Set the calibrator "
          "to a test rate between 20 and 150 mm/h, deliver at least 100 tips' worth of water, and record the test "
          "rate and the depth of water delivered per 100 tips."),
        p("4.2 Clean the funnel and filter before a check. A check at the factory figure gives 20 (1 + kI) mm per 100 "
          "tips."),
        Paragraph("5. Maintenance", h2),
        p("5.1 Clean the funnel, filter and bucket at every visit. Check that the bucket tips freely and that the "
          "gauge is level."),
        p("5.2 Replace the pivot assembly (part TB-P2) at service. Record each replacement in the site's asset record."),
        p("5.3 Replace the logger battery when its voltage falls below 3.4 V and set the logger clock to UTC."),
    ]
    O.build(os.path.join(out, F["manual"]), s, title="TB-200 and TB-200S Tipping Bucket Rain Gauges",
            author="Corvale Instruments", subject="Installation, calibration and maintenance",
            footer="M-TB200 issue 4 | Corvale Instruments Ltd", created=dt.datetime(2018, 3, 5, 9, 12, 0, tzinfo=GMT),
            modified=dt.datetime(2018, 3, 9, 16, 30, 0, tzinfo=GMT))


# ------------------------------------------------------------------------------------------ workbooks
HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
FILL = PatternFill("solid", fgColor="1F4E79")
TITLE = Font(name="Calibri", bold=True, size=12)


def _sheet(ws, title, header, rows, widths, fmts=None, top=3):
    ws.cell(row=1, column=1, value=title).font = TITLE
    for j, h in enumerate(header, 1):
        c = ws.cell(row=top, column=j, value=h)
        c.font, c.fill = HEAD, FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for i, r in enumerate(rows, top + 1):
        for j, v in enumerate(r, 1):
            c = ws.cell(row=i, column=j, value=v)
            if fmts and fmts[j - 1]:
                c.number_format = fmts[j - 1]
    for j, w in enumerate(widths):
        ws.column_dimensions[chr(65 + j)].width = w
    ws.freeze_panes = ws.cell(row=top + 1, column=1).coordinate


def dredging_log(out):
    r = np.random.default_rng([C.SEED, 1001])
    wb = Workbook()
    ws = wb.active
    ws.title = "Campaigns"
    rows = []
    for y in range(2012, 2021):
        end = dt.date(y, 10, 1) + dt.timedelta(days=int(r.integers(-12, 20)))
        start = end - dt.timedelta(days=int(r.integers(9, 18)))
        rows.append(("M%d" % y, "maintenance", "Ardnish" if y < 2017 else "Corrie Bank", "R1 to R3", start, end,
                     int(round(r.uniform(0.55, 0.95) * 1e6, -3)), 8.0))
    vol = {2021: 4.21e6, 2022: 7.62e6, 2023: 8.05e6}
    for (tc, dc), ref in zip(C.CAMPAIGNS, ("C1", "C2", "C3")):
        end = WD.from_dyear(tc).date()
        start = end - dt.timedelta(days=int(r.integers(48, 66)))
        rows.append(("%s-%d" % (ref, end.year), "capital", "Gerardus Mercator" if ref != "C2" else "Leiv Eiriksson",
                     "R1 to R3", start, end, int(round(vol[end.year] * r.uniform(0.98, 1.02), -3)), dc))
    _sheet(ws, "Lorne Firth Port Authority: approach channel dredging campaigns",
           ["Campaign", "Type", "Dredger", "Reaches", "Started", "Completed", "Volume (m3)",
            "Declared depth (m below CD)"], rows, [12, 13, 19, 10, 12, 12, 13, 16],
           [None, None, None, None, "dd/mm/yyyy", "dd/mm/yyyy", "#,##0", "0.0"])
    ws2 = wb.create_sheet("Disposal")
    drows = []
    for ref, typ, dredger, _, s_, e_, v, _d in rows:
        share = r.uniform(0.55, 0.8)
        drows.append((ref, "Ardnish Deep", int(round(v * share, -3))))
        drows.append((ref, "Corrie Bank spoil ground", int(round(v * (1 - share), -3))))
    _sheet(ws2, "Disposal by licensed site", ["Campaign", "Site", "Volume (m3)"], drows, [12, 26, 13],
           [None, None, "#,##0"])
    wb.save(os.path.join(out, F["dredge"]))


def river_register(out):
    _, RW, _ = WD.WORLD()
    import pack
    peaks = pack.peak_rows()
    wb = Workbook()
    ws = wb.active
    ws.title = "Stations"
    area = {"234118": 142.6, "234131": 211.3, "235207": 188.9, "235224": 276.4, "236102": 61.7, "236115": 93.2,
            "237009": 402.5, "237020": 488.1}
    grid = {"234118": "NS 2418 8732", "234131": "NS 2077 8251", "235207": "NS 3360 9015", "235224": "NS 3012 8566",
            "236102": "NS 4172 9488", "236115": "NS 3854 9107", "237009": "NN 4609 0233", "237020": "NS 4311 9792"}
    rows = []
    for k in sorted(WD.RIVERS):
        river, (uc, un, _um), (tc, tn, _tm, old) = WD.RIVERS[k]
        for code, name, former, opened in ((uc, un, None, dt.date(1986, 10, 1)),
                                           (tc, tn, old, dt.date(1986, 10, 1) if old else dt.date(2019, 1, 1))):
            vals = [v for s, t, v in peaks if s in (code, former)]
            thr = math.floor(min(vals) * 0.9 * 10) / 10.0
            rows.append((code, former or "", name, river, grid[code], area[code], opened,
                         dt.date(2019, 1, 1), thr))
    _sheet(ws, "Lorne Firth Council hydrometry: river stations",
           ["Station", "Former code", "Name", "River", "Grid reference", "Catchment area (km2)", "Record from",
            "Telemetry from", "Peaks over threshold above (m3/s)"], rows, [10, 11, 32, 14, 15, 12, 12, 12, 16],
           [None, None, None, None, None, "0.0", "dd/mm/yyyy", "dd/mm/yyyy", "0.0"])
    wb.save(os.path.join(out, F["rreg"]))


def asset_register(out):
    wb = Workbook()
    ws = wb.active
    ws.title = "Rain gauges"
    rows = []
    for k in sorted(WD.RAIN):
        gid, site, model, serial, inst = WD.RAIN[k]
        rows.append((gid, WD.NAMES[k], site, model, serial, inst, WD.renewal_date(k), "Corvale CL-4 minute logger"))
    rows.append(("WG-GLN", "Glenarrow", "Glenarrow reservoir, beside RG-GLN", "weighing gauge WG-10", "W10-0093",
                 dt.date(2020, 12, 9), None, "Corvale CL-4 minute logger"))
    _sheet(ws, "Lorne Firth Council hydrometry: rain gauge assets",
           ["Gauge", "Town", "Site", "Model", "Serial", "Installed", "Pivot assembly last replaced", "Logger"],
           rows, [9, 14, 34, 19, 10, 12, 16, 26], [None, None, None, None, None, "dd/mm/yyyy", "dd/mm/yyyy", None])
    wb.save(os.path.join(out, F["assets"]))


def defence_inspections(out):
    r = np.random.default_rng([C.SEED, 1011])
    wb = Workbook()
    ws = wb.active
    ws.title = "Inspections"
    kinds = ["sea wall", "rock revetment", "flood gate", "outfall flap valve", "embankment"]
    assets = []
    for k, n in (("A", 9), ("B", 7), ("C", 8), ("D", 6)):
        for i in range(n):
            assets.append(("%s-%02d" % (WD.NAMES[k][:3].upper(), i + 1), WD.NAMES[k], kinds[int(r.integers(0, 5))],
                           round(float(r.uniform(5.2, 7.4)), 2)))
    rows = []
    for a in assets:
        g = int(r.integers(1, 4))
        for y in (2023, 2024, 2025, 2026):
            d = dt.date(y, int(r.integers(3, 7)), int(r.integers(1, 28)))
            g = min(5, max(1, g + int(r.choice([-1, 0, 0, 0, 1]))))
            rows.append((a[0], a[1], a[2], a[3], d, g, ["", "repoint joints", "clear debris", "replace flap",
                                                         "monitor", ""][int(r.integers(0, 6))]))
    _sheet(ws, "Coastal defence asset inspections 2023 to 2026",
           ["Asset", "Town", "Type", "Crest level (m above CD)", "Inspected", "Condition grade (1 to 5)", "Action"],
           rows, [10, 14, 18, 13, 12, 13, 18], [None, None, None, "0.00", "dd/mm/yyyy", "0", None])
    wb.save(os.path.join(out, F["defence"]))


def write_all(out):
    policy(out)
    plan(out)
    manual(out)
    dredging_log(out)
    river_register(out)
    asset_register(out)
    defence_inspections(out)
