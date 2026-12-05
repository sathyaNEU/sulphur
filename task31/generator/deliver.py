"""The two golden files: the funding return's sizing table (CSV, in the guidance's annex layout) and the working
workbook (the call with the eight loads against the module lines, arrivals by valley and car park, the through
vehicles and the split by road, the busiest hour, and the checks with every rejected route on the same footing).
Every number is read from figures.json; the workbook is passed through postprocess."""
import os
import sys

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import postprocess  # noqa: E402
import docs as D  # noqa: E402
import render as R  # noqa: E402

FILES = {"csv": "gateway_hub_sizing_2027.csv", "wb": "gateway_hub_sizing_2027.xlsx"}
AUTHOR = "Russell Thompson"
VALLEYS = ["Corvendale", "Thrangill", "Wythebeck", "Stanraw"]
MEMBERS = ["%s %s" % (v, e) for v in VALLEYS for e in ("West", "East")]
SITE = {(g[0], g[1]): g[2] for g in D.GATEWAYS}
BOLD = Font(name="Calibri", bold=True, size=11)
BODY = Font(name="Calibri", size=11)
NOTE = Font(name="Calibri", italic=True, size=9, color="595959")
HEAD = PatternFill("solid", fgColor="DDEBF7")
PICK = PatternFill("solid", fgColor="FFF2CC")
ROUTE_LABEL = {
    "reflex": "rises as arrivals, raw entries as the split",
    "lost S1": "rises as arrivals, split from the pairs by lag",
    "lost S2": "fitted arrivals, raw entries as the split",
    "generous": "variance across days, window match at the transit",
    "hedge": "rises as arrivals, raw entries as the split (hedged)",
    "cutoff": "grid carried to zero, window match at the transit",
    "rigorous": "grid carried to zero, fit of entries on the car parks' days",
    "rigorous_accumulation": "grid carried to zero, what accumulates at each end",
}


def i0(x):
    return int(round(x))


def csv(F, path):
    rows = ["gateway,valley,end,users_season_day,users_low,users_high,modules,busiest_hour_users,busiest_hour_low,"
            "busiest_hour_high"]
    for m in MEMBERS:
        v, e = m.split()
        lo, hi = F["member_band_print"][m]
        bh = ["", "", ""]
        if m in F["busiest"]:
            blo, bhi = F["busiest_band_print"][m]
            bh = [str(i0(F["busiest"][m])), str(i0(blo)), str(i0(bhi))]
        rows.append(",".join([SITE[(v, e)], v, e, str(i0(F["members"][m])), str(i0(lo)), str(i0(hi)),
                              str(F["modules"][m])] + bh))
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("\r\n".join(rows) + "\r\n")


def _hdr(ws, row, values, widths=None):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.fill = BOLD, HEAD
        c.alignment = Alignment(wrap_text=True, vertical="top")
    if widths:
        for j, w in enumerate(widths, 1):
            ws.column_dimensions[chr(64 + j)].width = w


def _row(ws, row, values, fmts=None):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font = BODY
        if fmts and j - 1 < len(fmts) and fmts[j - 1]:
            c.number_format = fmts[j - 1]


def _title(ws, text, sub):
    ws["A1"] = text
    ws["A1"].font = Font(name="Calibri", bold=True, size=13)
    ws["A2"] = sub
    ws["A2"].font = NOTE


def call_sheet(wb, F):
    ws = wb.active
    ws.title = "Sizing"
    _title(ws, "Valley Gateways: hub modules for the 2027 season",
           "Users a season day (4 May to 3 October 2026, 05:00 to 23:00) under VG-2; one module per full 500, "
           "three at most. Low and high: the range each load could sit in.")
    _hdr(ws, 4, ["Gateway", "Site", "Users a season day", "Low", "High", "Modules", "Busiest hour users",
                 "Low", "High", "Line 500", "Line 1,000", "Line 1,500"], [20, 26, 12, 9, 9, 9, 12, 9, 9, 9, 10, 10])
    for i, m in enumerate(MEMBERS):
        v, e = m.split()
        lo, hi = F["member_band_print"][m]
        bh = [None, None, None]
        if m in F["busiest"]:
            blo, bhi = F["busiest_band_print"][m]
            bh = [i0(F["busiest"][m]), i0(blo), i0(bhi)]
        _row(ws, 5 + i, [m, SITE[(v, e)], i0(F["members"][m]), i0(lo), i0(hi), F["modules"][m]] + bh + [500, 1000, 1500],
             [None, None, "#,##0", "#,##0", "#,##0", "0", "#,##0", "#,##0", "#,##0", "#,##0", "#,##0", "#,##0"])
        ws.cell(row=5 + i, column=6).fill = PICK
    ws.cell(row=14, column=1, value="Busiest hour: the clock hour of the season's average day with most arrivals at "
                                    "the valley's honeypot car parks, apportioned by the same split; given where a "
                                    "gateway has two or more modules.").font = NOTE
    bar = BarChart()
    bar.type = "col"
    bar.title = "Users a season day against the module lines"
    bar.y_axis.title = "users a season day"
    bar.add_data(Reference(ws, min_col=3, min_row=4, max_row=12), titles_from_data=True)
    bar.set_categories(Reference(ws, min_col=1, min_row=5, max_row=12))
    line = LineChart()
    line.add_data(Reference(ws, min_col=10, max_col=12, min_row=4, max_row=12), titles_from_data=True)
    bar += line
    bar.height, bar.width = 8.5, 18.0
    ws.add_chart(bar, "A16")
    ws.freeze_panes = "A5"


def arrivals_sheet(wb, F):
    ws = wb.create_sheet("Arrivals")
    _title(ws, "Arrivals at the honeypot car parks on a season day",
           "Each parking act one arrival (VG-2 2.2). Mean over the 153 season days of each car park's movements "
           "from the bay count, halved.")
    _hdr(ws, 4, ["Valley", "Car park", "Name", "Arrivals a season day", "Low", "High", "Largest count of the season"],
         [13, 10, 30, 14, 9, 9, 14])
    r = 5
    names = {p[0]: p[1] for v in VALLEYS for p in R.PARKS[v]}
    for v in VALLEYS:
        for p in F["parks"][v]:
            _row(ws, r, [v, p["code"], names[p["code"]], i0(p["golden"]), None, None, i0(p["peak"])],
                 [None, None, None, "#,##0", None, None, "#,##0"])
            r += 1
        lo, hi = F["arrivals_band_print"][v]
        _row(ws, r, [v, "all", "valley total", i0(F["arrivals"][v]), i0(lo), i0(hi), None],
             [None, None, None, "#,##0", "#,##0", "#,##0"])
        for j in range(1, 8):
            ws.cell(row=r, column=j).font = BOLD
        r += 2
    ws.freeze_panes = "A5"


def split_sheet(wb, F):
    ws = wb.create_sheet("Through and split")
    _title(ws, "Visiting vehicles by gateway, road survey 11 June to 2 September 2026",
           "Through vehicles from the pairs of an entry at one end and an exit at the other by lag, a bell on a "
           "quadratic background, per direction; visiting = entries less through (VG-2 2.4).")
    _hdr(ws, 4, ["Valley", "Entries west", "Entries east", "Through west to east", "Through east to west",
                 "Transit W>E (s)", "Transit E>W (s)", "Visiting west", "Visiting east", "Split stated",
                 "Split (%)", "Low", "High"], [12, 10, 10, 12, 12, 10, 10, 10, 10, 18, 9, 8, 8])
    for i, v in enumerate(VALLEYS):
        lo, hi = F["split_band_print"][v]
        _row(ws, 5 + i, [v, i0(F["entries"][v][0]), i0(F["entries"][v][1]), i0(F["through"][v][0]),
                         i0(F["through"][v][1]), i0(F["transit"][v][0]), i0(F["transit"][v][1]),
                         i0(F["visiting"][v][0]), i0(F["visiting"][v][1]),
                         "east gateway" if v == "Thrangill" else "west gateway", F["split_1dp"][v], lo, hi],
             [None, "#,##0", "#,##0", "#,##0", "#,##0", "0", "0", "#,##0", "#,##0", None, "0.0", "0.0", "0.0"])
    ws.freeze_panes = "A5"


def busiest_sheet(wb, F):
    ws = wb.create_sheet("Busiest hour")
    _title(ws, "Busiest hour at the gateways with two or more modules",
           "Arrivals by clock hour on the season's average day, valley total, apportioned by the split.")
    _hdr(ws, 4, ["Gateway", "Clock hour", "Valley arrivals in the hour", "Gateway share (%)", "Users in the hour",
                 "Low", "High"], [20, 11, 16, 12, 12, 9, 9])
    for i, m in enumerate(F["funded"]):
        v, e = m.split()
        w = F["west_share"][v] if e == "West" else 1 - F["west_share"][v]
        lo, hi = F["busiest_band_print"][m]
        h = F["busiest_clock_hour"][v]
        _row(ws, 5 + i, [m, "%02d:00 to %02d:00" % (h, h + 1), i0(F["busiest_valley"][v]), round(100 * w, 1),
                         i0(F["busiest"][m]), i0(lo), i0(hi)], [None, None, "#,##0", "0.0", "#,##0", "#,##0", "#,##0"])


def checks_sheet(wb, F):
    ws = wb.create_sheet("Checks")
    _title(ws, "Checks and the readings set aside",
           "Each reading below run on the same records and carried to the same loads.")
    fa = F["falsification"]
    _hdr(ws, 4, ["Corvendale: rises a day a five-minute poll would show", "Rises a day", "Off the log by"],
         [46, 12, 12, 12, 12, 12, 12, 12, 12, 12])
    _row(ws, 5, ["observed in the bay count", round(fa["observed"], 1), None], [None, "#,##0.0"])
    ws.cell(row=5, column=2).number_format = "#,##0.0"
    _row(ws, 6, ["fitted arrivals (the estimate used)", round(fa["golden"], 1), round(F["falsification_off"]["golden"], 1)],
         [None, "#,##0.0", "0.0"])
    r = 7
    for k, x in fa["rivals"].items():
        _row(ws, r, [k, round(x, 1), round(F["falsification_off"]["rivals"][k], 1)], [None, "#,##0.0", "0.0"])
        r += 1
    r += 1
    _hdr(ws, r, ["Window match: pairs a day", "W>E at the transit", "E>W at the transit", "W>E at 1.8 transits",
                 "E>W at 1.8 transits", "Through fitted W>E", "Through fitted E>W"])
    r += 1
    for v in VALLEYS:
        _row(ws, r, [v] + [i0(x) for x in (F["match"][v][0], F["match"][v][1], F["match_placebo"][v][0],
                                           F["match_placebo"][v][1], F["through"][v][0], F["through"][v][1])],
             [None] + ["#,##0"] * 6)
        r += 1
    r += 1
    _hdr(ws, r, ["Arrivals a season day, by reading"] + VALLEYS)
    r += 1
    lab = {"golden": "fitted (used)", "rises": "rises of the count", "rich": "grid carried to zero",
           "fill": "the day's largest count", "across": "variance across days", "borrowed": "town ticket stay",
           "valleystay": "stay the road logs give", "roadsub": "road entries not passing through"}
    _row(ws, r, [lab["golden"]] + [i0(F["arrivals"][v]) for v in VALLEYS], [None] + ["#,##0"] * 4)
    r += 1
    for k, vals in F["s1_rivals"].items():
        _row(ws, r, [lab[k]] + [i0(vals[v]) for v in VALLEYS], [None] + ["#,##0"] * 4)
        r += 1
    r += 1
    _hdr(ws, r, ["Split as stated (%), by reading"] + VALLEYS)
    r += 1
    lab2 = {"raw": "raw entries", "accum": "what accumulates at each end", "regress": "fit on the car parks' days",
            "match": "window match, 0.25 of the transit", "match07": "window match, 0.07 of the transit",
            "match12": "window match, 0.12 of the transit"}
    _row(ws, r, ["pairs by lag (used)"] + [F["split_1dp"][v] for v in VALLEYS], [None] + ["0.0"] * 4)
    r += 1
    for k, vals in F["s2_rivals"].items():
        _row(ws, r, [lab2[k]] + [round(vals[v], 1) for v in VALLEYS], [None] + ["0.0"] * 4)
        r += 1
    r += 1
    _hdr(ws, r, ["Loads a season day, by route"] + MEMBERS + ["Modules"])
    r += 1
    for k in ["golden", "reflex", "lost S1", "lost S2", "generous", "hedge", "cutoff", "rigorous",
              "rigorous_accumulation"]:
        vals = F["routes"][k]
        _row(ws, r, [("used: " + "fitted arrivals, split from the pairs by lag") if k == "golden" else ROUTE_LABEL[k]] +
             [i0(vals[m]) for m in MEMBERS] + [" ".join(a.split(": ")[1] for a in F["route_answers"][k])],
             [None] + ["#,##0"] * 8)
        r += 1
    ws.column_dimensions["A"].width = 52


def build(out, F):
    os.makedirs(out, exist_ok=True)
    csv(F, os.path.join(out, FILES["csv"]))
    wb = Workbook()
    call_sheet(wb, F)
    arrivals_sheet(wb, F)
    split_sheet(wb, F)
    busiest_sheet(wb, F)
    checks_sheet(wb, F)
    wp = os.path.join(out, FILES["wb"])
    wb.save(wp)
    postprocess.normalize_ooxml(wp, AUTHOR, AUTHOR, "2026-12-01T10:12:00Z", "2026-12-03T16:47:21Z", excel=True,
                                company=R.ORG)
