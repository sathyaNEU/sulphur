"""The golden deliverables the prompt asks for: the corridor CSV (one row per corridor: boardings carried in 2026, the
share of riders without a valid fare when no inspector is about, the 2027 boardings factor, the fare revenue lost in
2027, the line and whether the corridor is funded) and the program workbook (the call on the first sheet, then one
sheet per step, the lost revenue against the line with a chart, every other reading against the records' own checks
and the rebuilds). Every graded number comes from figures.json, the working from results.run on the cut pack."""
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
CSV_HEAD = ["corridor", "routes", "boardings_2026_thousand", "no_fare_share_no_inspector_pct", "boardings_factor_2027",
            "lost_fare_revenue_2027_cad_thousand", "line_cad_thousand", "funded"]


# ----------------------------------------------------------------------------------------------------- the CSV
def csv_rows(F):
    out = []
    for n in NAMES:
        c = F["corridors"][n]
        out.append([n, c["routes"].replace(" and ", "; "), "%d" % c["boardings_2026"], "%.2f" % c["no_fare_pct"],
                    "%.3f" % c["factor_2027"], "%.1f" % c["lost_2027"], "%.1f" % c["line"], c["clears"]])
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
    _title(ws, "Fund the 2027 program on %s and %s" % (", ".join(call[:-1]), call[-1]),
           "The program is funded on a corridor where 60 per cent of the fare revenue lost there in 2027 covers the "
           "corridor's cost in the 2027 cost schedule (RP-1 section 3). Revenue Protection, January 2027.", "J")
    rec = F["recorded_call"]
    ws["A4"] = ("Fund %s and %s. Do not fund %s or %s. Read off the counter record and the check log as they stand, "
                "only %s clear their lines; %s clear them once the boardings the counters do not record and the riders "
                "who travel without a fare while no inspector is about are counted." % (
                    ", ".join(call[:-1]), call[-1], ", ".join(rej[:-1]), rej[-1], " and ".join(rec),
                    " and ".join(n for n in call if n not in rec)))
    ws["A4"].font = BOLD
    ws["A4"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A4:J4")
    ws.row_dimensions[4].height = 46
    _hdr(ws, 6, ["Corridor", "Routes", "Boardings 2026 (thousand)", "Share without a valid fare, no inspector "
                 "about (%)", "2027 boardings factor", "Lost fare revenue 2027 (CAD thousand)", "Program cost 2027 "
                 "(CAD thousand)", "Line: cost over 0.60 (CAD thousand)", "Over or under the line (%)", "Funded"],
         [12, 10, 13, 15, 11, 14, 13, 14, 12, 9])
    c = F["corridors"]
    for i, n in enumerate(NAMES, 7):
        d = c[n]
        _row(ws, i, [n, d["routes"], d["boardings_2026"], d["no_fare_pct"], d["factor_2027"], d["lost_2027"], d["cost"],
                     d["line"], d["over_line_pct"], d["clears"]],
             [None, None, K0, P2, "0.000", K1, K1, K1, "+0.0;-0.0;0.0", None], BOLD if n in call else BODY,
             PICK if n in call else None)
        ws.cell(row=i, column=10).alignment = Alignment(horizontal="center")
    last = 6 + R
    _note(ws, "A%d" % (last + 2),
          "Boardings (sheet 1): passages in through any door in revenue service (PCS-2 section 1), restored for the "
          "passages the door counters did not record. Share (sheet 2): riders checked without a valid fare when no "
          "inspection is under way on the vehicle and none has been seen on the corridor that day (RP-1 section 2.3), "
          "checks of 2024 to 2026, the four time bands weighted by the boardings the counters recorded. Factor (sheet "
          "3): the 2027 Annual Service Plan's planning basis applied to its timetable changes. Lost revenue (sheet 4): "
          "band by band, 2026 boardings times the share, times the factor and Finance's 2026 average fare per paid "
          "boarding (RP-1 section 2.4).", "J%d" % (last + 2), 66)
    ws.freeze_panes = "B7"


def sheet_boardings(wb, F, X):
    ws = wb.create_sheet("1 Boardings 2026")
    h = F["corridors"]["Ashby"]
    _title(ws, "Ashby carried {:,} thousand boardings in 2026; its counters recorded {:,} thousand".format(
        int(h["boardings_2026"]), int(h["recorded_boardings_2026"])),
           "Boardings by corridor and time band, calendar 2026, thousand. Recorded: passages in from the counter "
           "record, trips in revenue service, the first upload of each month's summaries, routes mapped through the "
           "route register. Restored: each side of every stop count raised by the fitted miss for its sensor type at "
           "the passages per door of its trip group, then each trip group closed so passages in equal passages out.",
           "H")
    _hdr(ws, 4, ["Corridor", "Time band", "Recorded passages in (thousand)", "Boardings, restored (thousand)",
                 "Not recorded (%)", "Band low (thousand)", "Band high (thousand)"], [12, 17, 15, 15, 12, 12, 12])
    row = 5
    for n in NAMES:
        for b in BANDS:
            d = F["bands"][n][b]
            _row(ws, row, [n, b, d["recorded_boardings"], d["boardings_2026"],
                           round(100 * (1 - d["recorded_boardings"] / d["boardings_2026"]), 1)], [None, None, K1, K1, "0.0"])
            row += 1
        c = F["corridors"][n]
        bb = F["boardings_2026_bands"][n]
        _row(ws, row, [n, "Year", c["recorded_boardings_2026"], c["boardings_2026"], c["miss_pct"], bb[0], bb[1]],
             [None, None, K0, K0, "0.0", K0, K0], BOLD, SUB)
        row += 1
    # the fitted miss by sensor type and side
    cv = F["steps"]["curve"]
    xs = cv["loads"]
    row += 1
    ws.cell(row=row, column=1, value="Fitted miss, per cent of true passages, by passages per door at the stop").font = BOLD
    row += 1
    _hdr(ws, row, ["Sensor type", "Side"] + ["%g per door" % x for x in xs])
    for col in range(3, 3 + len(xs)):
        ws.column_dimensions[chr(64 + col)].width = max(ws.column_dimensions[chr(64 + col)].width or 0, 12)
    row += 1
    for t in "ABCD":
        for side, key in (("In", "miss_in_pct"), ("Out", "miss_out_pct")):
            _row(ws, row, [t, side] + cv[key][t], [None, None] + ["0.0"] * len(xs))
            row += 1
    cr = F["steps"]["counter_record"]
    _note(ws, "A%d" % (row + 1),
          "Passages per door: for each route, direction, time band and sensor type, a stop's passages in plus passages "
          "out over the year, over the year's trips and the doors of that sensor type (fleet and sensor register); %d "
          "such groups. The miss is a piecewise-linear curve of that load with knots at %s passages per door, zero "
          "below the first and flat above the last, one curve for each side and sensor type (%d coefficients); true "
          "passages are recorded passages times one plus the curve. Each sensor type's curves are fitted by weighted "
          "least squares on the condition that corrected passages in equal corrected passages out over each group's "
          "stops, weights one over the root of the group's recorded passages; each of the %s trip groups (route, "
          "direction, band, sensor type, month) is then closed on the mean of its two corrected sides. At single-file "
          "loads the curve is zero, where the supplier's certificate (PCS-2 annex A) shows the sensors within 1 per "
          "cent." % (cr["load_groups"], ", ".join("%g" % x for x in cv["knots"]), cv["coefficients"],
                     "{:,}".format(cr["trip_groups"])), "H%d" % (row + 1), 96)
    ws.freeze_panes = "C5"


def sheet_rate(wb, F, X):
    ws = wb.create_sheet("2 No-fare share")
    g = F["corridors"]["Garrow"]  # the corridor whose share the record understates most against its line
    _title(ws, "%.2f per cent of Garrow's riders travel without a valid fare when no inspector is about; %.2f per "
           "cent are recorded" % (g["no_fare_pct"], g["recorded_no_fare_pct"]),
           "Share of riders checked without a valid fare, by corridor and time band, checks of 2024 to 2026. "
           "Recorded: all checks as keyed. No inspector about (RP-1 section 2.3): the fitted share at a plain-clothes "
           "check at the stop where the officers board, at the start of a sweep. A corridor's year share weights its "
           "four time bands by the passages in its counters recorded in 2026.", "H")
    D = X["G"]["D"]
    n, f = core.cells(D, np.ones(len(D), bool))
    _hdr(ws, 4, ["Corridor", "Time band", "Riders checked", "Without a valid fare", "Recorded share (%)",
                 "Share, no inspector about (%)", "Band low (%)", "Band high (%)"], [12, 17, 12, 12, 13, 14, 10, 10])
    row = 5
    for c, nm in enumerate(NAMES):
        for b, bl in enumerate(BANDS):
            d = F["bands"][nm][bl]
            _row(ws, row, [nm, bl, int(n[c, b]), int(f[c, b]), d["recorded_no_fare_pct"], d["no_fare_pct"]],
                 [None, None, K0, K0, P2, P2])
            row += 1
        cc = F["corridors"][nm]
        bb = F["no_fare_pct_bands"][nm]
        _row(ws, row, [nm, "Year, by boardings", int(n[c].sum()), int(f[c].sum()), cc["recorded_no_fare_pct"],
                       cc["no_fare_pct"], bb[0], bb[1]], [None, None, K0, K0, P2, P2, P2, P2], BOLD, SUB)
        row += 1
    hf_ = {x["name"]: x for x in F["steps"]["hours_forms"]}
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
          "%d minutes into a sweep. The share there is read at the sweep's first minute from the fit of all %s "
          "checks, in which the three conditions and each corridor and band's level are estimated together. The hours "
          "curve is the same in either dress on the rows: dress by hours takes %.1f off the scaled deviance (p %.2f)." % (
              F["steps"]["plain_earliest_min"], "{:,}".format(F["steps"]["check_rows"]),
              abs(hf_["dress by hours"]["scaled_deviance"]), hf_["dress by hours"]["p"]), "H%d" % (row + 1), 42)
    ws.freeze_panes = "C5"


def sheet_factor(wb, F, X):
    ws = wb.create_sheet("3 2027 factor")
    fx = F["factor_2027"]
    hi, lo = max(NAMES, key=lambda n: fx[n]), min(NAMES, key=lambda n: fx[n])
    _title(ws, "The 2027 timetable changes lift boardings most on %s (%.3f) and cut them most on %s (%.3f)" % (
        hi, fx[hi], lo, fx[lo]),
           "Weekday service hours: the scheduled running time, first stop to last, of every weekday trip in the 2026 "
           "weekday timetable (%d trips). A trip added or withdrawn carries its band's running time on its route and "
           "direction; minutes on every trip apply to every weekday trip of the route. Each change counts for the "
           "twelfths of 2027 from the month it takes effect. Factor = (1 + 1.2 per cent) x (1 + 0.40 x the corridor's "
           "change in weekday service hours), as the plan's Planning basis sheet states it." % F["timetable_trips"], "I")
    _hdr(ws, 4, ["Route", "Corridor", "Weekday trips, 2026", "Weekday service hours, 2026", "Change", "Takes effect",
                 "Months of 2027 it runs", "Weekday service hours while it runs", "Change over 2027, average (hours)"],
         [9, 12, 11, 13, 30, 16, 11, 13, 14])
    row = 5
    for x in F["plan"]:
        _row(ws, row, [x["route"], x["corridor"], x["trips_2026"], x["hours_2026"], x["change"], x["takes_effect"],
                       x["months"], x["change_hours"], x["year_change_hours"]],
             [None, None, "0", "0.00", None, None, "0", "+0.00;-0.00;0.00", "+0.00;-0.00;0.00"])
        row += 1
    row += 1
    _hdr(ws, row, ["Corridor", "Routes", "Weekday service hours, 2026", "Change over 2027, average (hours)",
                   "Change in weekday service hours (%)", "2027 boardings factor"])
    row += 1
    for n in NAMES:
        ch = F["corridor_hours"][n]
        _row(ws, row, [n, " and ".join(str(v) for v in ch["routes"]), ch["hours_2026"], ch["year_change_hours"],
                       ch["change_pct"], F["factor_2027"][n]], [None, None, "0.00", "+0.00;-0.00;0.00",
                                                                 "+0.00;-0.00;0.00", "0.000"], BOLD)
        row += 1
    _note(ws, "A%d" % (row + 1),
          "The factor is stated to three decimals, as the plan states its factors. Counting every change for the whole "
          "year would put %s at %.3f; counting weekday trips in place of service hours would put %s at %.3f; weighting "
          "the months by their weekdays gives the same eight factors." % (
              hi, F["factor_readings"]["full_year"][hi], lo, F["factor_readings"]["trips_only"][lo]), "I%d" % (row + 1), 30)
    ws.freeze_panes = "C5"


def sheet_lost(wb, F, X):
    ws = wb.create_sheet("4 Lost revenue 2027")
    call = F["call"]
    _title(ws, "Fare revenue lost in 2027 clears the line on %s and %s" % (", ".join(call[:-1]), call[-1]),
           "2027 boardings: 2026 boardings (sheet 1) times the 2027 factor (sheet 3). Unpaid boardings: 2027 boardings "
           "times the share without a valid fare, no inspector about (sheet 2). Lost revenue: unpaid boardings times "
           "Finance's 2026 average fare per paid boarding (cost schedule), summed over the four time bands.", "J")
    _hdr(ws, 4, ["Corridor", "Time band", "Boardings 2026 (thousand)", "2027 factor", "Boardings 2027 (thousand)",
                 "Share, no inspector about (%)", "Unpaid boardings 2027 (thousand)", "Average fare (CAD)",
                 "Lost revenue 2027 (CAD thousand)"], [12, 11, 13, 9, 13, 13, 13, 10, 14])
    row = 5
    for nm in NAMES:
        c = F["corridors"][nm]
        for bl in BANDS:
            d = F["bands"][nm][bl]
            _row(ws, row, [nm, bl, d["boardings_2026"], c["factor_2027"], d["boardings_2027"], d["no_fare_pct"],
                           d["unpaid_2027"], c["fare"], d["lost_2027"]], [None, None, K1, "0.000", K1, P2, K2, "0.00", K1])
            row += 1
        _row(ws, row, [nm, "Year", c["boardings_2026"], c["factor_2027"], c["boardings_2027"], None, None,
                       c["fare"], c["lost_2027"]], [None, None, K0, "0.000", K0, None, None, "0.00", K1], BOLD, SUB)
        row += 1
    _note(ws, "A%d" % (row + 1),
          "Band rows are rounded for display; each corridor's year row is computed from unrounded figures, so the "
          "band rows may not add to it in the last digit. The share and the fare are held at their measured values "
          "for 2027 (RP-1 section 2.4).", "I%d" % (row + 1), 30)
    row += 3
    top = row
    _hdr(ws, row, ["Corridor", "Lost revenue 2027 (CAD thousand)", "Line: cost over 0.60 (CAD thousand)",
                   "Recoverable at 60% (CAD thousand)", "Program cost 2027 (CAD thousand)", "Funded"])
    for nm in NAMES:
        row += 1
        c = F["corridors"][nm]
        _row(ws, row, [nm, c["lost_2027"], c["line"], c["recoverable_2027"], c["cost"], c["clears"]],
             [None, K1, K1, K1, K1, None], BOLD if nm in call else BODY, PICK if nm in call else None)
        ws.cell(row=row, column=6).alignment = Alignment(horizontal="center")
    ch = BarChart()
    ch.type = "col"
    ch.grouping = "clustered"
    ch.title = "Lost fare revenue 2027 against each corridor's line"
    ch.y_axis.title = "CAD thousand"
    ch.y_axis.numFmt = "#,##0"
    ch.y_axis.majorGridlines = None
    ch.height, ch.width = 8.0, 20.0
    ch.add_data(Reference(ws, min_col=2, min_row=top, max_row=row), titles_from_data=True)
    ch.add_data(Reference(ws, min_col=3, min_row=top, max_row=row), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=top + 1, max_row=row))
    ch.series[0].graphicalProperties.solidFill = "1F4E5F"
    ch.series[0].graphicalProperties.line.solidFill = "1F4E5F"
    ch.series[1].graphicalProperties.solidFill = "C9A66B"
    ch.series[1].graphicalProperties.line.solidFill = "C9A66B"
    ch.legend.position = "b"
    ws.add_chart(ch, "H%d" % top)
    ws.freeze_panes = "C5"


ROUTE_LABEL = [
    ("golden", "This workbook: boardings restored, share read with no inspector about", "golden", "golden"),
    ("SB", "Recorded boardings, share read with no inspector about", "raw", "golden"),
    ("SE", "Boardings restored, share as recorded by corridor and band", "golden", "recorded"),
    ("SB+SE", "Recorded boardings, share as recorded by corridor and band", "raw", "recorded"),
    ("direct", "Recorded boardings, each corridor's recorded share", "raw", "corridor_rate"),
    ("rigorous", "Trips balanced to the mean of in and out, the joint fit read at each corridor's average conditions",
     "to_mean", "recorded"),
    ("generous", "Larger side of each trip, the fit's network-wide factor (weighted by boardings) on every corridor",
     "to_max", "network_factor"),
    ("calibrated", "Sensor types scaled to type D, the cleanest checks' factor on every corridor", "xtype_bal",
     "cleanest_cell_factor"),
    ("cutoff", "Busy doors raised a tenth, first-stop checks only", "crowd_flat", "first_stop"),
    ("hedge", "Recorded figures kept, corrections noted only", "raw", "recorded"),
]
PROFILE_LABEL = [("golden", "This workbook's joint fit"), ("recorded", "The share as recorded by corridor and band"),
                 ("corridor_rate", "Each corridor's recorded share"),
                 ("cleanest_cell_factor", "The cleanest checks' factor on every corridor"),
                 ("own_cleanest_cell", "Each corridor's own cleanest checks"), ("first_stop", "First-stop checks only"),
                 ("plain_only", "Plain-clothes checks only"),
                 ("network_factor", "The fit's network-wide factor on every corridor"),
                 ("stop_order_only", "One condition at a time: stop order"), ("dress_only", "One condition at a time: dress"),
                 ("hours_only", "One condition at a time: hours into the sweep")]


def sheet_rivals(wb, F, X):
    ws = wb.create_sheet("5 Other readings")
    _title(ws, "Every other reading of the two records funds a different set: the shortcuts fail the records' own "
           "checks, and the joint fit read at another condition is not the rate the policy defines",
           "Lost fare revenue 2027 by corridor (CAD thousand) under each reading, the corridors it would fund, and "
           "three checks the records make of themselves (each per 100; lower is closer): the counters' closing gap and "
           "type disagreement, and the check log's condition profile. Definitions below the tables.", "N")
    S = F["steps"]
    _hdr(ws, 4, ["Reading", ""] + NAMES + ["Corridors funded", "Closing gap", "Type disagreement", "Condition profile"],
         [52, 2] + [9] * 8 + [30, 10, 10, 10])
    row = 5
    vals = {"golden": F["lost_2027"], "SB": S["sb_lost"], "SE": S["se_lost"], "SB+SE": S["reflex"],
            "direct": S["direct"], "rigorous": S["rigorous"]}
    for k in ("generous", "calibrated", "cutoff", "hedge"):
        vals[k] = S["run_routes"][k]
    cc, pc = S["counter_check"], S["condition_check"]
    lines = S["lines"]
    for k, lab, hb, he in ROUTE_LABEL:
        v = vals[k]
        fund = [n for n in NAMES if v[n] >= lines[n]]
        _row(ws, row, [lab, None] + [v[n] for n in NAMES] + [", ".join(fund) or "none", cc[hb]["closing_gap"],
                                                             cc[hb]["type_disagreement"], pc.get(he)],
             [None, None] + [K1] * 8 + [None, "0.00", "0.0", "0.00"], BOLD if k == "golden" else BODY,
             PICK if k == "golden" else None)
        ws.merge_cells("A%d:B%d" % (row, row))
        ws.cell(row=row, column=1).alignment = Alignment(wrap_text=True, vertical="center")
        ws.row_dimensions[row].height = 26
        row += 1
    # annex A's flat tolerance on the counters, and the joint fit read at the two other recording conditions
    extra = [(cc["vendor"]["label"][0].upper() + cc["vendor"]["label"][1:] + " on the counters, share read with no "
              "inspector about", S["vendor_lost"], "vendor", "golden")]
    for key in ("read_uniformed", "read_hour_one"):
        rd = S["readings"][key]
        extra.append(("Boardings restored, the joint fit read at %s" % rd["label"], rd["lost"], "golden", "golden"))
    lg = [x for x in S["condition_rebuilds"]["rows"] if x["name"] == "hours as log(1 + h)"][0]
    extra.append(("Boardings restored, the hours into the sweep taken as log(1 + h) (the check rows refuse it)",
                  dict(zip(NAMES, lg["lost"])), "golden", S["hours_profiles"]["hours as log(1 + h)"]))
    for lab, v, hb, he in extra:
        fund = [n for n in NAMES if v[n] >= lines[n]]
        _row(ws, row, [lab, None] + [v[n] for n in NAMES] + [", ".join(fund) or "none", cc[hb]["closing_gap"],
                                                             cc[hb]["type_disagreement"], he if isinstance(he, float) else pc.get(he)],
             [None, None] + [K1] * 8 + [None, "0.00", "0.0", "0.00"], BODY, None)
        ws.merge_cells("A%d:B%d" % (row, row))
        ws.cell(row=row, column=1).alignment = Alignment(wrap_text=True, vertical="center")
        ws.row_dimensions[row].height = 26
        row += 1
    _row(ws, row, ["Line (cost over 0.60)", None] + [lines[n] for n in NAMES] + [None, None, None, None],
         [None, None] + [K1] * 8 + [None] * 4, BOLD, SUB)
    ws.merge_cells("A%d:B%d" % (row, row))
    row += 2
    _row(ws, row, ["Rebuilds of this workbook's estimates: lowest", None] + [S["family_min"][n] for n in NAMES] +
         [", ".join(F["call"]), None, None, None], [None, None] + [K1] * 8 + [None] * 4)
    ws.merge_cells("A%d:B%d" % (row, row))
    row += 1
    _row(ws, row, ["Rebuilds of this workbook's estimates: highest", None] + [S["family_max"][n] for n in NAMES] +
         [", ".join(F["call"]), None, None, None], [None, None] + [K1] * 8 + [None] * 4)
    ws.merge_cells("A%d:B%d" % (row, row))
    row += 2
    _hdr(ws, row, ["The counter record's checks, by way of restoring the counts", "", "Closing gap", "Type disagreement",
                   "A over D, AM", "A over D, midday", "A over D, PM", "A over D, evening"])
    row += 1
    for h in ("golden", "raw", "to_mean", "to_max", "vendor", "crowd_flat", "xtype_bal"):
        d = cc[h]
        _row(ws, row, [d["label"][0].upper() + d["label"][1:], None, d["closing_gap"], d["type_disagreement"]] + d["a_over_d"],
             [None, None, "0.00", "0.0"] + ["0.000"] * 4, BOLD if h == "golden" else BODY)
        ws.merge_cells("A%d:B%d" % (row, row))
        row += 1
    row += 1
    _hdr(ws, row, ["The check log's condition profile, by reading of the share", "", "Condition profile"])
    row += 1
    for key, lab in PROFILE_LABEL:
        _row(ws, row, [lab, None, pc[key]], [None, None, "0.00"], BOLD if key == "golden" else BODY)
        ws.merge_cells("A%d:B%d" % (row, row))
        row += 1
    cr = S["counter_record"]
    _note(ws, "A%d" % (row + 1),
          "Closing gap: over the %s trip groups (route, direction, band, sensor type, month), the sum of the absolute "
          "difference between passages in and passages out after a reading's corrections and before its two sides are "
          "set equal, per 100 corrected passages (in plus out). Type disagreement: for each older sensor type (A, B, C) "
          "and each time band, over the route, direction and month groups in which both that type and type D ran, the "
          "sum of the type's restored boardings per trip over the sum of type D's; the largest distance of the twelve "
          "ratios from 1, per 100. Condition profile: the sum of the absolute difference between recorded and fitted "
          "riders with no valid fare over the 32 cells of team dress by stop order (0, 1, 2, 3 or more) by hours into "
          "the sweep (under 1, 1 to under 2, 2 to under 4, 4 or more), per 100 recorded; a reading that holds one share "
          "per corridor and band fits each check at that share. The joint fit read at another recording condition is "
          "the same fit, so the records' checks read it as they read this workbook's; RP-1 section 2.3 defines the "
          "share where no inspection is under way on the vehicle and none has been seen on the corridor that day, "
          "section 2.2 starts a sweep when its first officers board, and plain-clothes checks record more riders with "
          "no valid fare than uniformed checks at the same stop and hour on every corridor (%s to %s times, at the "
          "boarding stop one to under two hours into a sweep), so neither other condition is that share." % (
              "{:,}".format(cr["trip_groups"]), "%.2f" % min(S["pins"]["by_corridor"]), "%.2f" % max(S["pins"]["by_corridor"])),
          "N%d" % (row + 1), 120)
    ws.freeze_panes = "C5"


def sheet_rebuilds(wb, F, X):
    ws = wb.create_sheet("6 Rebuilds")
    S = F["steps"]
    cb, eb = S["counter_rebuilds"], S["condition_rebuilds"]
    _title(ws, "%d rebuilds of the counter fit and %d of the share fit: %d and %d admitted, %d more banded, %s pairs "
           "beside this workbook, one set" % (cb["tried"], eb["tried"], cb["admitted"], eb["admitted"], eb["banded"],
                                               "{:,}".format(S["variants"])),
           "A counter rebuild is admitted when its closing gap is within %.2f times the base fit's, no older sensor type "
           "is more than %.1f per 100 off type D in any band, and no fitted curve is more than %.1f per cent of true "
           "passages off zero at one passage per door. A share rebuild is sorted by the likelihood ratio on the check "
           "rows at %d per cent (Poisson deviance scaled by the base fit's Pearson statistic over its residual degrees "
           "of freedom, %.3f): refused when the rows reject it or its link; admitted when the rows support what it adds; "
           "otherwise banded when it frees effects one way and refused when it splits an effect inside a corridor by part "
           "of the day. Each row carries its definition, its test and why." % (
               cb["gap_max"], cb["dev_max"], cb["quiet_max"], round(100 * eb["p_min"]), eb["scale"]), "J")
    _hdr(ws, 4, ["Counter rebuild", "Definition", "Closing gap", "Ratio to the base fit's", "Type disagreement",
                 "Off zero at one passage per door (%)", "Ashby boardings 2026 (thousand)", "Verdict", "Why"],
         [34, 70, 10, 11, 11, 13, 13, 10, 40])
    row = 5
    for x in cb["rows"]:
        _row(ws, row, [x["name"], x["defn"], x["closing_gap"], x["gap_ratio"], x["type_disagreement"],
                       x["missed_at_one_pct"], x["m1_boardings"], x["verdict"], x["why"] or None],
             [None, None, "0.00", "0.00", "0.0", "0.00", K0, None, None], BOLD if x["name"] == "base" else BODY)
        for col in (2, 9):
            ws.cell(row=row, column=col).alignment = Alignment(wrap_text=True, vertical="top")
        row += 1
    row += 1
    _hdr(ws, row, ["Share rebuild", "Definition", "Terms against the base", "Scaled deviance against the base",
                   "Deciding p", "AIC against the base", "Garrow share (%)", "Corridors funded",
                   "Verdict", "Why"])
    row += 1
    for x in eb["rows"]:
        _row(ws, row, [x["name"], x["defn"], x["terms"], x["scaled_deviance"], x["p"], x["aic"],
                       x["rate_m2_recorded_weights"], ", ".join(x["files"]), x["verdict"], x["why"]],
             [None, None, "+0;-0;0", "+0.0;-0.0;0.0", '[<0.0001]"under 0.0001";0.0000', "+0.0;-0.0;0.0", P2, None, None, None],
             BOLD if x["name"] == "base" else BODY)
        for col in (2, 10):
            ws.cell(row=row, column=col).alignment = Alignment(wrap_text=True, vertical="top")
        row += 1
    ws.column_dimensions["J"].width = 60
    ws.freeze_panes = "B5"


def workbook(F, X, path):
    wb = Workbook()
    sheet_call(wb, F, X)
    sheet_boardings(wb, F, X)
    sheet_rate(wb, F, X)
    sheet_factor(wb, F, X)
    sheet_lost(wb, F, X)
    sheet_rivals(wb, F, X)
    sheet_rebuilds(wb, F, X)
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
