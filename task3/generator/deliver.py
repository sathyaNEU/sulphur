"""The golden deliverables the prompt asks for: the corridor CSV (one row per corridor: boardings carried in 2026, the
share of riders without a valid fare when no inspector is about, the fare revenue lost in 2027, the line and whether
it clears) and the program workbook (the call on the first sheet, then each stage by corridor and time band, the
fits behind them and every rival reading against the records' own checks). Every graded number comes from
figures.json, the working from results.run on the cut pack."""
import csv
import datetime as dt
import io
import os
import sys

import numpy as np
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import postprocess  # noqa: E402

import core  # noqa: E402
import world as WD  # noqa: E402

FILES = {"csv": "corridor_lost_fares_2027.csv", "wb": "inspection_program_2027.xlsx"}
ORG = WD.ORG
AUTHOR = WD.PEOPLE["lead"]
NAMES, R, B = core.NAMES, core.R, core.B
BANDS = ["AM peak", "Midday", "PM peak", "Evening"]
SAVED = {FILES["csv"]: dt.datetime(2027, 1, 21, 16, 38, 52, tzinfo=dt.timezone.utc)}
WB_STAMPS = ("2027-01-18T14:20:11Z", "2027-01-21T16:44:37Z")
HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
BODY = Font(name="Calibri", size=10)
BOLD = Font(name="Calibri", size=10, bold=True)
TITLE = Font(name="Calibri", size=13, bold=True)
NOTE = Font(name="Calibri", size=9, italic=True, color="595959")
FILL = PatternFill("solid", fgColor="1F4E5F")
PICK = PatternFill("solid", fgColor="E2EFDA")
SUB = PatternFill("solid", fgColor="F2F2F2")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
K0, K1, K2, P2 = "#,##0", "#,##0.0", "0.00", "0.00"
CSV_HEAD = ["corridor", "routes", "boardings_2026_thousand", "no_fare_share_no_inspector_pct",
            "lost_fare_revenue_2027_cad_thousand", "line_cad_thousand", "clears_line"]


# ----------------------------------------------------------------------------------------------------- the CSV
def csv_rows(F):
    out = []
    for n in NAMES:
        c = F["corridors"][n]
        out.append([n, c["routes"].replace(" and ", "; "), "%d" % c["boardings_2026"], "%.2f" % c["no_fare_pct"],
                    "%.1f" % c["lost_2027"], "%.1f" % c["line"], c["clears"]])
    return out


def write_csv(path, F):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CSV_HEAD)
    w.writerows(csv_rows(F))
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(buf.getvalue())


# ------------------------------------------------------------------------------------------------ the workbook
def _hdr(ws, row, values, widths=None, col0=1):
    for j, v in enumerate(values):
        c = ws.cell(row=row, column=col0 + j, value=v)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center" if j else "left")
    ws.row_dimensions[row].height = 42
    if widths:
        for j, w in enumerate(widths):
            ws.column_dimensions[chr(64 + col0 + j)].width = w


def _row(ws, row, values, fmts=None, font=BODY, fill=None, col0=1):
    for j, v in enumerate(values):
        c = ws.cell(row=row, column=col0 + j, value=v)
        c.font, c.border = font, BOX
        if fill is not None:
            c.fill = fill
        if fmts and fmts[j]:
            c.number_format = fmts[j]
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            c.alignment = Alignment(horizontal="right")


def _title(ws, text, sub, width="J"):
    ws["A1"] = text
    ws["A1"].font = TITLE
    ws["A2"] = sub
    ws["A2"].font = NOTE
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A2:%s2" % width)
    ws.row_dimensions[2].height = 40


def _note(ws, cell, text, merge_to, height=30):
    ws[cell] = text
    ws[cell].font = NOTE
    ws[cell].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("%s:%s" % (cell, merge_to))
    ws.row_dimensions[ws[cell].row].height = height


def sheet_call(wb, F, X):
    ws = wb.active
    ws.title = "Call"
    call, rej = F["call"], F["rejected"]
    _title(ws, "The program pays for itself on %s and %s in 2027" % (", ".join(call[:-1]), call[-1]),
           "Fare revenue lost in 2027 to riders without a valid fare, by corridor, against the program's line under "
           "RP-1 section 3 (60 per cent of lost revenue must cover the corridor's cost in the 2027 cost schedule). "
           "Revenue Protection, January 2027.", "K")
    c = F["corridors"]
    ws["A4"] = ("Fund %s and %s. Do not fund %s or %s. Read off the counter " % (
                    ", ".join(call[:-1]), call[-1], ", ".join(rej[:-1]), rej[-1]) +
                "record and the check log as they stand, only Ashby (%.1f) and Brook (%.1f) clear their lines; Garrow "
                "(%.1f against %.1f) and Holt (%.1f against %.1f) clear them once the boardings the counters do not "
                "record and the riders who travel without a fare while no inspector is about are counted." % (
                    F["steps"]["reflex"]["Ashby"], F["steps"]["reflex"]["Brook"], c["Garrow"]["lost_2027"],
                    c["Garrow"]["line"], c["Holt"]["lost_2027"], c["Holt"]["line"]))
    ws["A4"].font = BOLD
    ws["A4"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A4:K4")
    ws.row_dimensions[4].height = 58
    _hdr(ws, 6, ["Corridor", "Routes", "Boardings 2026 (thousand)", "Share without a valid fare, no inspector "
                 "about (%)", "Lost fare revenue 2027 (CAD thousand)", "Band low", "Band high", "Recoverable at 60% "
                 "(CAD thousand)", "Program cost 2027 (CAD thousand)", "Line: cost over 0.60 (CAD thousand)",
                 "Clears the line"], [12, 10, 13, 15, 14, 10, 10, 14, 13, 14, 10])
    order = sorted(NAMES, key=lambda n: -c[n]["lost_2027"])
    for i, n in enumerate(order, 7):
        d = F["corridors"][n]
        b = F["lost_2027_bands"][n]
        _row(ws, i, [n, d["routes"], d["boardings_2026"], d["no_fare_pct"], d["lost_2027"], b[0], b[1],
                     d["recoverable_2027"], d["cost"], d["line"], d["clears"]],
             [None, None, K0, P2, K1, K1, K1, K1, K1, K1, None], BOLD if n in call else BODY,
             PICK if n in call else None)
    last = 6 + len(order)
    _row(ws, last + 1, ["Funded corridors", None, None, None, round(sum(c[n]["lost_2027"] for n in call), 1), None,
                        None, round(sum(c[n]["recoverable_2027"] for n in call), 1),
                        round(sum(c[n]["cost"] for n in call), 1), None, None],
         [None, None, None, None, K1, None, None, K1, K1, None, None], BOLD, SUB)
    _note(ws, "A%d" % (last + 3),
          "Boardings: passages in through any door in revenue service (PCS-2 section 1), restored for the passages the "
          "door counters did not record. Share: riders checked without a valid fare when no inspection is under way on "
          "the vehicle and none has been seen on the corridor that day (RP-1 section 2.3), 2024 to 2026 checks, "
          "weighted across time bands by 2026 boardings. Lost revenue: 2026 boardings by band on the 2027 service "
          "plan's factor, times the share, times Finance's 2026 average fare per paid boarding (RP-1 section 2.4). "
          "Bands: the spread of %d rebuilds of both estimates with a quarter of that spread added each side; no "
          "rebuild changes the set." % F["steps"]["variants"], "K%d" % (last + 3), 66)
    ch = BarChart()
    ch.type = "col"
    ch.grouping = "clustered"
    ch.title = "Lost fare revenue 2027 against each corridor's line"
    ch.y_axis.title = "CAD thousand"
    ch.y_axis.numFmt = "#,##0"
    ch.y_axis.majorGridlines = None
    ch.height, ch.width = 8.0, 20.0
    ch.add_data(Reference(ws, min_col=5, min_row=6, max_row=last), titles_from_data=True)
    ch.add_data(Reference(ws, min_col=10, min_row=6, max_row=last), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=7, max_row=last))
    ch.series[0].graphicalProperties.solidFill = "1F4E5F"
    ch.series[0].graphicalProperties.line.solidFill = "1F4E5F"
    ch.series[1].graphicalProperties.solidFill = "C9A66B"
    ch.series[1].graphicalProperties.line.solidFill = "C9A66B"
    ch.legend.position = "b"
    ws.add_chart(ch, "A%d" % (last + 5))
    for i in range(7, last + 1):
        ws.cell(row=i, column=11).alignment = Alignment(horizontal="center")
    ws.freeze_panes = "B7"


def sheet_boardings(wb, F, X):
    ws = wb.create_sheet("1 Boardings 2026")
    h = F["corridors"]["Holt"]
    _title(ws, "Holt carried {:,} thousand boardings in 2026; its counters recorded {:,} thousand".format(
        int(h["boardings_2026"]), int(h["recorded_boardings_2026"])),
           "Boardings by corridor and time band, calendar 2026, thousand. Recorded: passages in from the counter "
           "record, trips in revenue service, the first upload of each month's summaries, routes mapped through the "
           "route register. Restored: each side of every stop count raised by the fitted miss for its sensor type at "
           "the passages per door of its trip group, then each trip group closed so passages in equal passages out.",
           "H")
    _hdr(ws, 4, ["Corridor", "Time band", "Recorded passages in (thousand)", "Boardings, restored (thousand)",
                 "Not recorded (%)"], [12, 17, 15, 15, 12])
    row = 5
    for n in NAMES:
        for b in BANDS:
            d = F["bands"][n][b]
            _row(ws, row, [n, b, d["recorded_boardings"], d["boardings_2026"],
                           round(100 * (1 - d["recorded_boardings"] / d["boardings_2026"]), 1)], [None, None, K1, K1, "0.0"])
            row += 1
        c = F["corridors"][n]
        _row(ws, row, [n, "Year", c["recorded_boardings_2026"], c["boardings_2026"], c["miss_pct"]],
             [None, None, K0, K0, "0.0"], BOLD, SUB)
        row += 1
    # the fitted miss by sensor type and side
    G = X["G"]
    F0 = G["F0"]
    xs = [2.0, 4.0, 7.0, 11.0, 16.0, 24.0]
    row += 1
    ws.cell(row=row, column=1, value="Fitted passages restored per 100 recorded, by passages per door on the trip group"
            ).font = BOLD
    row += 1
    _hdr(ws, row, ["Sensor type", "Side"] + ["%g per door" % x for x in xs])
    for col in range(3, 3 + len(xs)):
        ws.column_dimensions[chr(64 + col)].width = max(ws.column_dimensions[chr(64 + col)].width or 0, 12)
    row += 1
    for t in range(4):
        co = F0["C"][t]
        for side, k in (("In", 0), ("Out", 1)):
            vals = [round(100 * float(co[k] @ core.basis(np.array([x]), F0["kn"])[:, 0]), 1) for x in xs]
            _row(ws, row, ["ABCD"[t], side] + vals, [None, None] + ["0.0"] * len(xs))
            row += 1
    _note(ws, "A%d" % (row + 1),
          "Passages per door: a trip group's passages in and out over its trips and the doors of its sensor type (fleet "
          "and sensor register). The fit holds every trip group (route, direction, band, sensor type) to equal passages "
          "in and out, weighted by one over the root of its passages; the miss is free to differ by side and sensor "
          "type and is zero at single-file loads, where the supplier's certificate (PCS-2 annex A) shows the sensors "
          "within 1 per cent.", "H%d" % (row + 1), 54)
    ws.freeze_panes = "C5"


def sheet_rate(wb, F, X):
    ws = wb.create_sheet("2 No-fare share")
    g = F["corridors"]["Garrow"]
    _title(ws, "%.2f per cent of Garrow's riders travel without a valid fare when no inspector is about; %.2f per "
           "cent are recorded" % (g["no_fare_pct"], g["recorded_no_fare_pct"]),
           "Share of riders checked without a valid fare, by corridor and time band, checks of 2024 to 2026. "
           "Recorded: all checks as keyed. No inspector about (RP-1 section 2.3): the fitted share at a plain-clothes "
           "check at the stop where the officers board, at the start of a sweep.", "H")
    D = X["G"]["D"]
    n, f = core.cells(D, np.ones(len(D), bool))
    _hdr(ws, 4, ["Corridor", "Time band", "Riders checked", "Without a valid fare", "Recorded share (%)",
                 "Share, no inspector about (%)"], [12, 17, 12, 12, 13, 14])
    row = 5
    for c, nm in enumerate(NAMES):
        for b, bl in enumerate(BANDS):
            d = F["bands"][nm][bl]
            _row(ws, row, [nm, bl, int(n[c, b]), int(f[c, b]), d["recorded_no_fare_pct"], d["no_fare_pct"]],
                 [None, None, K0, K0, P2, P2])
            row += 1
        cc = F["corridors"][nm]
        _row(ws, row, [nm, "Year, by boardings", int(n[c].sum()), int(f[c].sum()), cc["recorded_no_fare_pct"],
                       cc["no_fare_pct"]], [None, None, K0, K0, P2, P2], BOLD, SUB)
        row += 1
    Xd, nc = core.design(D, "base", ("u", "k", "uk", "h"))
    beta = core.glm(Xd, D[:, 6], D[:, 5], "log")
    eff = X.get("perturb_info") or {}
    se = eff.get("their clustered standard errors", {})
    row += 1
    ws.cell(row=row, column=1, value="Recording conditions in the joint fit (log link, one level per corridor and band)"
            ).font = BOLD
    row += 1
    _hdr(ws, row, ["Condition", "", "Coefficient", "Std error, by sweep", "Multiplier on the share"])
    row += 1
    labels = ["Uniformed team (against plain clothes)", "Each further stop ridden on the vehicle",
              "Uniformed, each further stop", "Each hour since the sweep began"]
    keys = ["team dress", "stop order", "dress by stop order", "hours into the sweep"]
    for j, (lab, k) in enumerate(zip(labels, keys)):
        b_ = float(beta[nc + j])
        _row(ws, row, [lab, None, round(b_, 4), round(se.get(k, float("nan")), 4), round(float(np.exp(b_)), 3)],
             [None, None, "0.0000", "0.0000", "0.000"])
        ws.merge_cells("A%d:B%d" % (row, row))
        row += 1
    _note(ws, "A%d" % (row + 1),
          "No check is keyed at the reference condition itself: plain-clothes pairs in the log start no earlier than "
          "%d minutes into a sweep. The share there is read from the fit of all %s checks, in which the three "
          "conditions and each corridor and band's level are estimated together." % (
              F["steps"]["plain_earliest_min"], "{:,}".format(F["steps"]["check_rows"])), "H%d" % (row + 1), 42)
    ws.freeze_panes = "C5"


def sheet_lost(wb, F, X):
    ws = wb.create_sheet("3 Lost revenue 2027")
    _title(ws, "From 2026 boardings to fare revenue lost in 2027, by corridor and time band",
           "2027 boardings: 2026 boardings times the 2027 service plan's boardings factor. Unpaid boardings: 2027 "
           "boardings times the share without a valid fare, no inspector about. Lost revenue: unpaid boardings times "
           "Finance's 2026 average fare per paid boarding (cost schedule).", "J")
    _hdr(ws, 4, ["Corridor", "Time band", "Boardings 2026 (thousand)", "2027 factor", "Boardings 2027 (thousand)",
                 "Share, no inspector about (%)", "Unpaid boardings 2027 (thousand)", "Average fare (CAD)",
                 "Lost revenue 2027 (CAD thousand)"], [12, 11, 13, 9, 13, 13, 13, 10, 14])
    row = 5
    for nm in NAMES:
        c = F["corridors"][nm]
        for bl in BANDS:
            d = F["bands"][nm][bl]
            _row(ws, row, [nm, bl, d["boardings_2026"], c["growth"], d["boardings_2027"], d["no_fare_pct"],
                           d["unpaid_2027"], c["fare"], d["lost_2027"]], [None, None, K1, "0.000", K1, P2, K2, "0.00", K1])
            row += 1
        _row(ws, row, [nm, "Year", c["boardings_2026"], c["growth"], c["boardings_2027"], c["no_fare_pct"], None,
                       c["fare"], c["lost_2027"]], [None, None, K0, "0.000", K0, P2, None, "0.00", K1], BOLD, SUB)
        row += 1
    _note(ws, "A%d" % (row + 1),
          "Band rows are rounded for display; each corridor's year row is computed from unrounded figures, so the "
          "band rows may not add to it in the last digit. The share and the fare are held at their measured values "
          "for 2027 (RP-1 section 2.4).", "I%d" % (row + 1), 30)
    ws.freeze_panes = "C5"


ROUTE_LABEL = [
    ("golden", "This workbook: boardings restored, share read with no inspector about"),
    ("SB", "Recorded boardings, share read with no inspector about"),
    ("SE", "Boardings restored, share as recorded by corridor and band"),
    ("SB+SE", "Recorded boardings, share as recorded by corridor and band"),
    ("direct", "Recorded boardings, each corridor's recorded share"),
    ("rigorous", "Trips balanced to the mean of in and out, regression at each corridor's own conditions"),
    ("generous", "Larger side of each trip, the fit's network-wide factor on every corridor"),
    ("calibrated", "Sensor types scaled to type D, the cleanest checks' factor on every corridor"),
    ("cutoff", "Busy doors raised a tenth, first-stop checks only"),
    ("hedge", "Recorded figures kept, corrections noted only"),
]


def sheet_rivals(wb, F, X):
    ws = wb.create_sheet("4 Other readings")
    _title(ws, "Every other reading of the two records funds a different set, and fails the records' own checks",
           "Lost fare revenue 2027 by corridor (CAD thousand) under each reading, the corridors it would fund, and "
           "the records' own check: at each stop over a month boardings and alightings in both directions must match, "
           "sensor types on the same stops must agree, and recorded no-fare counts must match the fitted ones across "
           "team dress, stops ridden and hours into the sweep (gaps per 100, summed; lower is closer).", "L")
    S = F["steps"]
    _hdr(ws, 4, ["Reading", ""] + NAMES + ["Corridors funded", "Check gap per 100"],
         [52, 2] + [9] * 8 + [33, 10])
    row = 5
    fz = S["falsification"]
    vals = {"golden": F["lost_2027"], "SB": S["sb_lost"], "SE": S["se_lost"], "SB+SE": S["reflex"],
            "direct": S["direct"], "rigorous": S["rigorous"]}
    for k in ("generous", "calibrated", "cutoff", "hedge"):
        vals[k] = S["run_routes"][k]
    gap = {"golden": fz["golden"], "SB": fz["rivals"]["SB lost"], "SE": fz["rivals"]["SE lost"],
           "SB+SE": fz["rivals"]["reflex"], "rigorous": fz["rivals"]["rigorous"], "generous": fz["rivals"]["generous"],
           "calibrated": fz["rivals"]["calibrated"], "cutoff": fz["rivals"]["cutoff"], "hedge": fz["rivals"]["reflex"]}
    lines = S["lines"]
    for k, lab in ROUTE_LABEL:
        v = vals[k]
        fund = [n for n in NAMES if v[n] >= lines[n]]
        _row(ws, row, [lab, None] + [v[n] for n in NAMES] + [", ".join(fund) or "none", gap.get(k)],
             [None, None] + [K1] * 8 + [None, "0.00"], BOLD if k == "golden" else BODY, PICK if k == "golden" else None)
        ws.merge_cells("A%d:B%d" % (row, row))
        ws.cell(row=row, column=1).alignment = Alignment(wrap_text=True, vertical="center")
        ws.row_dimensions[row].height = 26
        row += 1
    _row(ws, row, ["Line (cost over 0.60)", None] + [lines[n] for n in NAMES] + [None, None], [None, None] + [K1] * 8 +
         [None, None], BOLD, SUB)
    ws.merge_cells("A%d:B%d" % (row, row))
    row += 2
    _row(ws, row, ["Rebuilds of this workbook's estimates: lowest", None] + [S["family_min"][n] for n in NAMES] +
         ["Ashby, Brook, Garrow, Holt", None], [None, None] + [K1] * 8 + [None, None])
    ws.merge_cells("A%d:B%d" % (row, row))
    row += 1
    _row(ws, row, ["Rebuilds of this workbook's estimates: highest", None] + [S["family_max"][n] for n in NAMES] +
         ["Ashby, Brook, Garrow, Holt", None], [None, None] + [K1] * 8 + [None, None])
    ws.merge_cells("A%d:B%d" % (row, row))
    row += 2
    _hdr(ws, row, ["The records' own checks, by part (gap per 100)", "", "Counter record", "Check log"])
    row += 1
    cc, pc = S["counter_check"], S["condition_check"]
    for lab, a, b in (("This workbook", cc["golden"], pc["golden"]),
                      ("As recorded", cc["recorded"], pc["recorded"]),
                      ("Trips balanced to the mean; share by corridor and band", cc["to_mean"], pc["recorded"]),
                      ("Larger side of each trip; the network-wide factor", cc["larger_side"], pc["network_factor"]),
                      ("The cleanest checks' factor", None, pc["cleanest_cell"])):
        _row(ws, row, [lab, None, a, b], [None, None, "0.00", "0.00"])
        ws.merge_cells("A%d:B%d" % (row, row))
        row += 1
    _note(ws, "A%d" % (row + 1),
          "Rebuilds: the miss fitted with sensor types pooled, by month, unweighted or on inverse weights, on four "
          "other knot sets, on each half year, with load per door over all types, and with a light ridge; the "
          "condition fit with corridor and band as separate effects, the evening band by corridor, a logit link, "
          "stop order as categories, dress by hours, hours capped at five or curved, checks under five hours only, and "
          "each condition left free by corridor.", "L%d" % (row + 1), 44)
    ws.freeze_panes = "C5"


def workbook(F, X, path):
    wb = Workbook()
    sheet_call(wb, F, X)
    sheet_boardings(wb, F, X)
    sheet_rate(wb, F, X)
    sheet_lost(wb, F, X)
    sheet_rivals(wb, F, X)
    for ws in wb:
        ws.page_setup.orientation = "landscape"
        ws.page_setup.paperSize = ws.PAPERSIZE_LETTER
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 1 if ws.title == "Call" else 0
        if ws.title != "Call":
            ws.print_title_rows = "4:4"
    wb.save(path)


def build(out, F, X):
    os.makedirs(out, exist_ok=True)
    write_csv(os.path.join(out, FILES["csv"]), F)
    wp = os.path.join(out, FILES["wb"])
    workbook(F, X, wp)
    postprocess.normalize_ooxml(wp, AUTHOR, AUTHOR, WB_STAMPS[0], WB_STAMPS[1], excel=True, company=ORG)
    postprocess.own_mtimes(out, SAVED)
