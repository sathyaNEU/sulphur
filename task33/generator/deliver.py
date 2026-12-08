"""The golden deliverables the prompt asks for: the district workbook (the call and the nine districts' figures by
step on the first sheet, a sheet per step, the rebuilds and the shortcuts) and a few slides (the call first). Every
number comes from figures.json, which results.py wrote from the cut pack.

    python3 task33/generator/deliver.py            -> writes task33/golden/
"""
import json
import os
import sys

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import postprocess  # noqa: E402

FILES = {"wb": "aton_availability_2027-28_by_district.xlsx", "deck": "lantern_retrofit_decision.pptx"}
ORG = "Corran Harbour Authority"
AUTHOR = "Lisa Ramirez"
HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
BODY = Font(name="Calibri", size=10)
BOLD = Font(name="Calibri", size=10, bold=True)
TITLE = Font(name="Calibri", size=13, bold=True)
NOTE = Font(name="Calibri", size=9, italic=True, color="595959")
FILL = PatternFill("solid", fgColor="1F4E79")
PICK = PatternFill("solid", fgColor="FBE3B5")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
INK, INK2, GRID, BLUE, ORANGE, GREY = "1F1F1F", "595959", "D9D9D9", "1F4E79", "C55A11", "A6A6A6"
CAT = {0.2: 1, 1.0: 2, 3.0: 3}
LEFT = ["step 1 left out", "step 2 left out", "step 3 left out", "steps 1 and 2 left out", "steps 1 and 3 left out",
        "steps 2 and 3 left out", "all three left out"]
LEFT_LABEL = {"step 1 left out": "Outages dated from the report or the round find",
              "step 2 left out": "Every LIT night counted available",
              "step 3 left out": "Last year's logged outages as next year's",
              "steps 1 and 2 left out": "Both of the first two (the monthly return's own method)",
              "steps 1 and 3 left out": "Report or find dating, last year's outages",
              "steps 2 and 3 left out": "LIT counted available, last year's outages",
              "all three left out": "All three"}
ROUTE_LABEL = {"S1+S2": "The monthly return's method: outages from report or find, LIT as available",
               "rigorous": "Finds dated half way back, reports as logged; the maker's battery-save setting",
               "calibrated": "Dark share at the rounds over the outage rate; one fitted pair for every lantern",
               "cutoff": "Finds from the last round, reports as logged; nights with dawn volts under 12.10 V",
               "generous": "Outages from the last good night; the top of the adjustable range on every lantern",
               "k5": "A constant report chance per district; the record's battery-save level carried forward",
               "one_fact_S2": "Steps 1 and 3 as here; the maker's battery-save setting on every lantern",
               "one_fact_S1": "Steps 2 and 3 as here; outages dated half way back from the report or find"}


def _hdr(ws, row, values, widths=None):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 42
    if ws.freeze_panes is None:
        ws.freeze_panes = ws.cell(row=row + 1, column=2).coordinate
    if widths:
        for j, w in enumerate(widths):
            ws.column_dimensions[chr(65 + j)].width = w


def _row(ws, row, values, fmts=None, font=BODY):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.border = font, BOX
        if fmts and j - 1 < len(fmts) and fmts[j - 1]:
            c.number_format = fmts[j - 1]


def _title(ws, text, sub):
    ws["A1"] = text
    ws["A1"].font = TITLE
    ws["A2"] = sub
    ws["A2"].font = NOTE


def _fmt(dp):
    return "#,##0" if dp == 0 else "#,##0." + "0" * dp


def ranked(F):
    return sorted(F["districts"], key=lambda n: -F["combine"][n])


def workbook(F, path):
    S, D = F["steps"], F["districts"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Retrofit call"
    _title(ws, "Retrofit to %s. The monthly return's leaders, %s, are not the two furthest short once the dark hours "
               "it does not log are counted." % (F["call"], F["rejected"]),
           "Expected unavailability, 1 October 2027 to 30 September 2028, against each district's IALA target (MS-04). "
           "Engineering, October 2027.")
    hdr = ["District", "IALA category", "Target (%)", "Expected outages, unmonitored", "Band",
           "Hours dark per outage", "Band", "Monitored unavailable hours", "Band",
           "Expected unavailability over target (points)", "Rank"]
    _hdr(ws, 4, hdr, [17, 9, 8, 13, 13, 12, 14, 13, 14, 15, 7])
    for i, n in enumerate(ranked(F), 5):
        b = lambda k, dp: "%s to %s" % (format(S[k][n]["band"][0], ",.%df" % dp), format(S[k][n]["band"][1], ",.%df" % dp))
        _row(ws, i, [n, CAT[F["targets"][n]], F["targets"][n], S["cnt"][n]["golden"], b("cnt", 1),
                     S["mdt"][n]["golden"], b("mdt", 1), S["mon"][n]["golden"], b("mon", 0), F["combine"][n], i - 4],
             [None, None, "0.0", "0.0", None, "#,##0.0", None, "#,##0", None, "0.00", None],
             BOLD if n in F["call"] else BODY)
        if n in F["call"]:
            for j in range(1, 12):
                ws.cell(row=i, column=j).fill = PICK
    ws["A15"] = ("Each district: expected outages on its unmonitored lights times the hours each leaves its light dark, "
                 "plus its monitored lanterns' unavailable hours, over its aids' %s hours of darkness each, less its "
                 "target." % format(F["darkness hours 2027-28"], ",.1f"))
    ws["A15"].font = NOTE
    bt = F["battery"]
    ws["A16"] = ("Across %s rebuilds (each of the %d step 1 readings the record's tests admit with each of the %d step 2 "
                 "readings, and %d outage counts) the two leaders never change; the nearest the third district comes "
                 "is %.3f points." % (format(F["variants"], ","), bt["step 1 readings"], bt["step 2 readings"],
                                      bt["step 3 counts"], F["nearest approach"]))
    ws["A16"].font = NOTE
    ch = BarChart()
    ch.type = "bar"
    ch.title = "Expected unavailability over target, 2027-28 (points)"
    ch.height, ch.width = 9.0, 16.0
    ch.add_data(Reference(ws, min_col=10, min_row=4, max_row=13), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=5, max_row=13))
    ch.legend = None
    ws.add_chart(ch, "M4")

    # one sheet per step
    for key_a, key_b, name, title, sub, la, lb in (
            ("mdt", "win", "Unmonitored dark hours",
             "Unmonitored lights: hours an outage leaves its light dark, and hours dark in the year just ended",
             "An outage counts from the night the light failed, not the night it was reported or found: the report "
             "chance per passage (%.4f general, %.4f pilot) is fitted with the outage rate on the spells between "
             "rounds that found each light lit, against the AIS counts; next year on last season's traffic and the "
             "2027-28 inspection plan." % (F["step 1 fit"]["report chance per general passage"],
                                           F["step 1 fit"]["report chance per pilot passage"]),
             "Hours dark per outage beginning 2027-28", "Hours dark, Oct 2026 to Sep 2027"),
            ("mon", "monw", "Monitored lanterns",
             "Monitored lanterns: unavailable hours in 2027-28, and in the year just ended",
             "Lamp and controller faults, low-voltage disconnects, and battery-save hours (40 per cent intensity, "
             "logged LIT): each low lantern's pair fitted from its overnight drops at its fitted capacity; 2027-28 "
             "replayed from each lantern's last night over the station's %d climate seasons." %
             F["step 2 fit"]["climate seasons"],
             "Unavailable hours 2027-28", "Unavailable hours, Oct 2026 to Sep 2027")):
        ws = wb.create_sheet(name)
        _title(ws, title, sub)
        _hdr(ws, 4, ["District", la, "Band low", "Band high", lb, "Band low", "Band high"], [17, 16, 11, 11, 16, 11, 11])
        for i, n in enumerate(D, 5):
            a, b = S[key_a][n], S[key_b][n]
            fa, fb = _fmt(1 if key_a == "mdt" else 0), _fmt(0)
            _row(ws, i, [n, a["golden"], a["band"][0], a["band"][1], b["golden"], b["band"][0], b["band"][1]],
                 [None, fa, fa, fa, fb, fb, fb])
        if key_a == "mon":
            f2 = F["step 2 fit"]
            _hdr(ws, 16, ["Depot", "Low lanterns", "Battery-save median (V)", "Restore median (V)"])
            _row(ws, 17, ["Ketch Point", f2["Ketch Point low lanterns"], f2["Ketch Point battery-save median"],
                          f2["Ketch Point restore median"]], [None, None, "0.00", "0.00"])
            _row(ws, 18, ["Swanwick", f2["Swanwick low lanterns"], f2["Swanwick battery-save median"],
                          f2["Swanwick restore median"]], [None, None, "0.00", "0.00"])
            sl = F["slice"]
            ws["A20"] = ("Check: a low lantern is in the slice from a dawn under 12.20 V until a dusk of 12.62 V or over, "
                         "on nights whose dusk reads 12.30 to 12.44 V (%s lantern-nights). The depots' mean overnight "
                         "drop over the full-intensity drop differs by %.4f; the fitted pairs give %.4f, the maker's "
                         "setting on every lantern %.4f." % (format(sl["nights"], ","), sl["observed difference"],
                                                             sl["fitted difference"], sl["maker difference"]))
            ws["A20"].font = NOTE
    ws = wb.create_sheet("Unmonitored outages")
    _title(ws, "Unmonitored lights: expected outages in 2027-28, with the works programme",
           "Outage rate per lit year by structure, fitted with its winter excess (%.3f) on the fault log and the rounds; "
           "the 18 Outer Banks buoys piled as beacons count as beacons from 1 December 2027 (without the works, Outer "
           "Banks %.1f)." % (F["step 1 fit"]["winter excess"], F["outer banks without the works plan"]))
    _hdr(ws, 4, ["District", "Expected outages 2027-28", "Band low", "Band high"], [17, 14, 11, 11])
    for i, n in enumerate(D, 5):
        c = S["cnt"][n]
        _row(ws, i, [n, c["golden"], c["band"][0], c["band"][1]], [None, "0.0", "0.0", "0.0"])
    _hdr(ws, 16, ["Structure", "Outages per lit year", "Band low", "Band high"])
    for i, k in enumerate(("beacon", "buoy"), 17):
        r = F["rates"][k]
        _row(ws, i, ["Fixed beacon" if k == "beacon" else "Floating buoy", r["golden"], r["band"][0], r["band"][1]],
             [None, "0.000", "0.000", "0.000"])
    # rebuilds and shortcuts
    ws = wb.create_sheet("Rebuilds and shortcuts")
    _title(ws, "What each shortcut files, district by district (expected unavailability over target, points)",
           "The two leaders under each route; the bands' admitted rebuilds all file %s." % F["call"])
    _hdr(ws, 4, ["Route", "Two furthest short"] + D, [58, 30] + [10] * len(D))
    rows = [("This estimate", F["call"], F["combine"])]
    rows += [(LEFT_LABEL[k], F["steps left out"][k]["call"], F["steps left out"][k]["combine"]) for k in LEFT]
    rows += [(ROUTE_LABEL[k], F["routes"][k]["call"], F["routes"][k]["combine"]) for k in ROUTE_LABEL if k != "S1+S2"]
    po, fe = F["repair"]["pooled report chance"], F["repair"]["district factor"]
    rows += [("One report chance for pilot and general passages alike (East Passage and Main Channel level)",
              "North Arm, then East Passage and Main Channel level", po["combine"]),
             ("General report chance fitted within each district (admitted)", fe["call"], fe["combine"])]
    un = F["repair"]["unseen lanterns"]
    st = F["repair"]["stacked: district chances with one yield per watt"]
    pw = F["repair"]["one yield per watt"]
    rows += [("Lanterns never under %.2f V at their depot's median fitted pair, not the maker's (admitted)" %
              F["conventions"]["low lantern dawn"], un["combine"]["call"], un["combine"]["values"]),
             ("General chance within each district with one yield per watt for the fleet (yield refused, F %.2f)" %
              pw["F"], st["call"], st["combine"])]
    for i, (lab, call, v) in enumerate(rows, 5):
        f3 = "0.000" if lab.startswith(("One report chance", "General", "Lanterns never")) else "0.00"
        _row(ws, i, [lab, call] + [v[n] for n in D], [None, None] + [f3] * len(D))
    r0 = 6 + len(rows)
    _hdr(ws, r0, ["Test on the record", "Statistic", "Admitted"])
    for i, (k, v) in enumerate(list(F["tests"]["S1"].items()) + list(F["tests"]["S2"].items()), r0 + 1):
        _row(ws, i, [k[0].upper() + k[1:], v, "yes" if F["tests"]["admitted"][k] else "no"], [None, "0.00", None])
    wb.save(path)


def _text(slide, x, y, w, h, text, size=14, bold=False, color=INK):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, ln in enumerate(text if isinstance(text, list) else [text]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ln
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = RGBColor.from_string(color)
        p.space_after = Pt(8)
    return tb


def _table(slide, x, y, w, rows, widths, size=12):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(0.36 * len(rows)))
    t = shape.table
    for j, wd in enumerate(widths):
        t.columns[j].width = Inches(wd)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            cell = t.cell(i, j)
            cell.text = str(v)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(size)
                p.font.bold = i == 0
    return t


def _bars(slide, x, y, w, h, cats, series, title, fmt="0.0", horizontal=False):
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    kind = XL_CHART_TYPE.BAR_CLUSTERED if horizontal else XL_CHART_TYPE.COLUMN_CLUSTERED
    ch = slide.shapes.add_chart(kind, Inches(x), Inches(y), Inches(w), Inches(h), cd).chart
    ch.has_title = True
    ch.chart_title.text_frame.text = title
    ch.chart_title.text_frame.paragraphs[0].font.size = Pt(13)
    ch.has_legend = len(series) > 1
    if ch.has_legend:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(11)
    pl = ch.plots[0]
    pl.gap_width = 60
    pl.has_data_labels = True
    pl.data_labels.number_format = fmt
    pl.data_labels.number_format_is_linked = False
    pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    pl.data_labels.font.size = Pt(10)
    for sr, col in zip(pl.series, (BLUE, ORANGE, GREY)):
        sr.format.fill.solid()
        sr.format.fill.fore_color.rgb = RGBColor.from_string(col)
    for ax in (ch.category_axis, ch.value_axis):
        ax.tick_labels.font.size = Pt(11)
        ax.tick_labels.font.color.rgb = RGBColor.from_string(INK2)
    ch.value_axis.has_major_gridlines = True
    ch.value_axis.major_gridlines.format.line.color.rgb = RGBColor.from_string(GRID)
    return ch


def _footer(slide, n):
    _text(slide, 0.6, 7.0, 11.0, 0.35, "Records 1 October 2019 to 30 September 2027; solar record from 1 October "
                                       "1965. Engineering, Corran Harbour Authority.", 9, False, INK2)
    _text(slide, 12.3, 7.0, 0.6, 0.35, str(n), 9, False, INK2)


def deck(F, path):
    S, D = F["steps"], F["districts"]
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]
    # 1 the call
    s = prs.slides.add_slide(blank)
    _text(s, 0.6, 0.35, 12.2, 1.0, "Retrofit %s, not %s" % (F["call"], F["rejected"]), 26, True)
    rk = ranked(F)
    _bars(s, 0.6, 1.4, 7.8, 5.4, rk[::-1], [("Points over target", [F["combine"][n] for n in rk[::-1]])],
          "Expected unavailability over target, 1 Oct 2027 to 30 Sep 2028 (points)", "0.00", horizontal=True)
    _text(s, 8.7, 1.5, 4.2, 5.2, [
        "North Arm %.2f and East Passage %.2f points over their targets are the furthest short." % (
            F["combine"]["North Arm"], F["combine"]["East Passage"]),
        "The monthly return puts Harbour Entrance and Main Channel first: it dates an unmonitored outage from its "
        "report and counts every lantern night logged LIT as available.",
        "North Arm's lights now wait weeks for a report since the ferry stopped; East Passage's lanterns run in "
        "battery-save through the winter, at 40 per cent intensity."], 14, False, INK2)
    _footer(s, 1)
    # 2 unmonitored dark hours
    s = prs.slides.add_slide(blank)
    _text(s, 0.6, 0.35, 12.2, 1.0, "An unmonitored outage in North Arm will leave its light dark %.1f hours; the "
                                   "return logs it from the report" % S["mdt"]["North Arm"]["golden"], 22, True)
    _bars(s, 0.6, 1.4, 7.8, 5.4, D, [("Hours dark per outage, 2027-28", [S["mdt"][n]["golden"] for n in D])],
          "Hours dark per unmonitored outage beginning 2027-28", "#,##0")
    _text(s, 8.7, 1.5, 4.2, 5.2, [
        "Fitted on %s spells between known-good points: a report comes with %.4f per general passage in sight and "
        "%.4f per pilot passage." % (format(F["spells"], ","), F["step 1 fit"]["report chance per general passage"],
                                     F["step 1 fit"]["report chance per pilot passage"]),
        "North Arm's unmonitored lights were dark %s hours from October 2026 to September 2027." % format(
            S["win"]["North Arm"]["golden"], ",")], 14, False, INK2)
    _footer(s, 2)
    # 3 monitored lanterns
    s = prs.slides.add_slide(blank)
    _text(s, 0.6, 0.35, 12.2, 1.0, "East Passage's monitored lanterns will be unavailable %s hours in 2027-28, most "
                                   "of them logged LIT" % format(S["mon"]["East Passage"]["golden"], ","), 22, True)
    _bars(s, 0.6, 1.4, 7.8, 5.4, D, [("2027-28", [S["mon"][n]["golden"] for n in D]),
                                     ("Oct 2026 to Sep 2027", [S["monw"][n]["golden"] for n in D])],
          "Monitored lanterns' unavailable hours", "#,##0")
    f2 = F["step 2 fit"]
    _text(s, 8.7, 1.5, 4.2, 5.2, [
        "Swanwick's low lanterns drop to battery-save at a median %.2f V and restore at %.2f V; Ketch Point's at "
        "%.2f and %.2f V." % (f2["Swanwick battery-save median"], f2["Swanwick restore median"],
                              f2["Ketch Point battery-save median"], f2["Ketch Point restore median"]),
        "On the check nights the depots' drop ratios differ by %.4f; the fitted pairs give %.4f, the maker's "
        "setting %.4f." % (F["slice"]["observed difference"], F["slice"]["fitted difference"],
                           F["slice"]["maker difference"])],
        14, False, INK2)
    _footer(s, 3)
    # 4 outages and the works
    s = prs.slides.add_slide(blank)
    _text(s, 0.6, 0.35, 12.2, 1.0, "A buoy fails %.3f times a lit year and a beacon %.3f; the Outer Banks piling takes "
                                   "its outages from %.1f to %.1f" % (
                                       F["rates"]["buoy"]["golden"], F["rates"]["beacon"]["golden"],
                                       F["outer banks without the works plan"], S["cnt"]["Outer Banks"]["golden"]),
          22, True)
    rows = [["District", "Expected outages", "Hours dark each", "Monitored hours", "Points over target"]]
    for n in D:
        rows.append([n, "%.1f" % S["cnt"][n]["golden"], "%.1f" % S["mdt"][n]["golden"],
                     format(S["mon"][n]["golden"], ","), "%.2f" % F["combine"][n]])
    _table(s, 0.6, 1.4, 10.4, rows, [2.6, 2.0, 2.0, 2.0, 1.8], 12)
    _footer(s, 4)
    prs.save(path)


def build(out=None):
    out = out or os.path.join(os.path.dirname(HERE), "golden")
    F = json.load(open(os.path.join(HERE, "figures.json")))
    os.makedirs(out, exist_ok=True)
    wp = os.path.join(out, FILES["wb"])
    workbook(F, wp)
    postprocess.normalize_ooxml(wp, AUTHOR, AUTHOR, "2027-10-11T22:05:00Z", "2027-10-19T06:12:41Z", excel=True,
                                company=ORG)
    dp = os.path.join(out, FILES["deck"])
    deck(F, dp)
    postprocess.normalize_pptx(dp, AUTHOR, AUTHOR, "2027-10-18T23:40:00Z", "2027-10-20T04:27:09Z",
                               "Lantern retrofit 2027-28", ORG)
    postprocess.own_mtimes(out, {})
    return out


def cut_zips():
    """target.zip and the golden ZIP from the final build, each entry at its file's own save time."""
    task = os.path.dirname(HERE)
    postprocess.zip_folder(os.path.join(task, "target"), os.path.join(task, "target.zip"))
    postprocess.zip_folder(os.path.join(task, "golden"), os.path.join(task, "task33_golden.zip"))


if __name__ == "__main__":
    if "--zips" in sys.argv:
        cut_zips()
        sys.exit(0)
    o = build()
    for n in sorted(os.listdir(o)):
        print(n, os.path.getsize(os.path.join(o, n)))
