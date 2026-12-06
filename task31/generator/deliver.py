"""The golden deliverables the prompt asks for: the carrier review workbook (the call and each carrier's 2027 charge
rate on the first sheet, then the on-time share at the gate, the transit loss, the two checks and the routes) and the
carrier-level CSV for the contract register. Every number comes from figures.json, written by results.py from core's
estimators on the cut pack."""
import csv
import io
import os
import sys

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import postprocess  # noqa: E402

import pack  # noqa: E402

FILES = {"wb": "carrier_service_review_2027.xlsx", "csv": "carrier_service_review_2027.csv"}
ORG = pack.ORG
AUTHOR = "Albano Aznar"          # logistics controller (guard.py names --geo Spain --seed 3106)
SAVED = {"wb": ("2027-01-20T08:46:00Z", "2027-01-22T17:13:41Z")}
CSV_SAVED = "2027-01-22T17:20:09Z"
CARRIERS = pack.NAME
CODE = dict(zip(pack.NAME, pack.CODE))
HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
BODY = Font(name="Calibri", size=10)
BOLD = Font(name="Calibri", size=10, bold=True)
TITLE = Font(name="Calibri", size=13, bold=True)
NOTE = Font(name="Calibri", size=9, italic=True, color="595959")
FILL = PatternFill("solid", fgColor="1F4E5F")
TINT = {"renew": PatternFill("solid", fgColor="E2EFDA"), "improvement notice": PatternFill("solid", fgColor="FFF2CC"),
        "re-tender": PatternFill("solid", fgColor="F8CBAD")}
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
P3, P2, P1, INT = "0.000", "0.00", "0.0", "#,##0"


def _hdr(ws, row, values, widths=None):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 42
    if widths:
        for j, w in enumerate(widths):
            ws.column_dimensions[chr(65 + j)].width = w


def _row(ws, row, values, fmts=None, font=BODY, fill=None):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.border = font, BOX
        if fill is not None:
            c.fill = fill
        if fmts and j - 1 < len(fmts) and fmts[j - 1]:
            c.number_format = fmts[j - 1]


def _title(ws, text, sub):
    ws["A1"] = text
    ws["A1"].font = TITLE
    ws["A2"] = sub
    ws["A2"].font = NOTE
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A2:H2")
    ws.row_dimensions[2].height = 40


def _note(ws, cell, text):
    ws[cell] = text
    ws[cell].font = NOTE


def recommendation(F):
    """The call, and the careful but hurried reading it rejects, with that reading's rates."""
    by = F["call_by"]
    pick = lambda c: [m for m in CARRIERS if by[m] == c]
    r, n, t = pick("renew"), pick("improvement notice"), pick("re-tender")
    h = F["lattice"]["S1+S2"]["rates"]
    return ("Renew %s and %s, put %s and %s on an improvement notice, and re-tender %s and %s. Taking the earlier "
            "arrival stamp as the gate time and the direct lanes' door shortages as the cross-dock loss would "
            "re-tender Cargas Levantia (%.3f), put Meseta Carga (%.3f) and Rutas Cierzo (%.3f) on notice and renew "
            "Bética Trans (%.3f); both stamps trail the gate, and the cross-dock branches book no shortage." % (
                r[0], r[1], n[0], n[1], t[0], t[1], h["Cargas Levantia"], h["Meseta Carga"], h["Rutas Cierzo"],
                h["Bética Trans"]))


def workbook(F, path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Call 2027"
    by = F["call_by"]
    _title(ws, "Carrier review 2027: two to renew, two on notice, two to re-tender",
           "Service failure charge under the 2027 draft award, per cent of planned 2027 carriage (contract FS-TR-2025, "
           "clause 14). Improvement notice at 2.5 per cent or more, re-tender at 3.5 per cent or more.")
    ws["A3"] = recommendation(F)
    ws["A3"].font = BOLD
    ws["A3"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A3:I3")
    ws.row_dimensions[3].height = 44
    _hdr(ws, 5, ["Carrier", "Code", "Charge 2027, % of carriage", "Band low", "Band high", "Late-arrival credit, %",
                 "Loss credit, %", "Call", "Notice line", "Re-tender line"], [27, 7, 13, 10, 10, 13, 11, 19, 9, 9])
    for i, m in enumerate(CARRIERS, 6):
        _row(ws, i, [m, CODE[m], F["rates"][m], F["rates_band"][m][0], F["rates_band"][m][1], F["late_credit"][m],
                     F["loss_credit"][m], by[m], 2.5, 3.5], [None, None, P3, P3, P3, P3, P3, None, P1, P1],
             BODY, None)
        ws.cell(row=i, column=8).fill = TINT[by[m]]
        ws.cell(row=i, column=3).font = BOLD
    _note(ws, "A13", "Charge = late-arrival credit (20 per cent of the carriage of each consignment that reached the "
                     "gate after its slot) plus loss credit (three times the carriage of the units lost in transit), "
                     "2026 rates by lane type weighted by the carriage draft_award_2027.xlsx plans for 2027. The band "
                     "is the spread of the defensible rebuilds of both estimates (%d) with a quarter of its width "
                     "each side. The nearest rate to a line is %s, %.3f under 3.5." % (
                         F["battery"]["rebuilds"], F["nearest_line"]["carrier"], F["nearest_line"]["distance"]))
    ws["A13"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A13:J13")
    ws.row_dimensions[13].height = 54
    bar = BarChart()
    bar.type = "col"
    bar.grouping = "stacked"
    bar.overlap = 100
    bar.title = "2027 charge by carrier: late-arrival and loss credits against the lines"
    bar.y_axis.title = "Per cent of planned 2027 carriage"
    bar.y_axis.scaling.min = 0
    bar.y_axis.scaling.max = 5
    bar.y_axis.majorGridlines = None
    bar.y_axis.number_format = "0.0"
    bar.height, bar.width = 9.0, 19.0
    for col in (6, 7):
        bar.add_data(Reference(ws, min_col=col, min_row=5, max_row=11), titles_from_data=True)
    bar.set_categories(Reference(ws, min_col=1, min_row=6, max_row=11))
    line = LineChart()
    for col in (9, 10):
        line.add_data(Reference(ws, min_col=col, min_row=5, max_row=11), titles_from_data=True)
    line.y_axis.axId = 100
    bar += line
    ws.add_chart(bar, "A15")
    ws.freeze_panes = "A6"
    # ---- on time at the gate
    ws = wb.create_sheet("On time at the gate")
    _title(ws, "2026 on-time share at the branch gate: Galaica de Portes and Cargas Levantia lowest",
           "Consignments delivered in 2026 whose vehicle reached the gate by the end of the slot in force (schedule "
           "3), estimated from the handheld arrival confirmations and the goods-in check-ins.")
    _hdr(ws, 4, ["Carrier", "Delivered, direct", "Delivered, cross-dock", "On time, direct %", "On time, cross-dock %",
                 "On time, all %", "Late share of carriage, direct %", "Late share of carriage, cross-dock %",
                 "Handheld confirmations made at once", "Mean lag of the others, minutes"],
         [27, 11, 12, 11, 12, 10, 14, 14, 14, 13])
    for i, m in enumerate(CARRIERS, 5):
        _row(ws, i, [m, F["r1_counts"]["%s, direct" % m], F["r1_counts"]["%s, cross-dock" % m],
                     F["ontime_lane"][m][0], F["ontime_lane"][m][1], F["ontime"][m], F["late_carriage_lane"][m][0],
                     F["late_carriage_lane"][m][1], F["at_once"][m], F["lag_mean"][m]],
             [None, INT, INT, P2, P2, P2, P2, P2, P3, P1], BODY)
        ws.cell(row=i, column=6).font = BOLD
    _note(ws, "A12", "Goods-in desks check a consignment in %.1f minutes after the gate on direct lanes and %.1f on "
                     "cross-dock lanes on average (longer on one-clerk days); the handheld delay is fitted by driver "
                     "and handheld generation." % tuple(F["desk_mean"]))
    ws.freeze_panes = "B5"
    # ---- transit loss
    ws = wb.create_sheet("Transit loss")
    _title(ws, "2026 units lost in transit per 1,000 consigned: cross-dock lanes lose three to five times the direct",
           "Direct lanes: shortages booked at the door (every delivery counted). Cross-dock lanes: estimated from the "
           "fortnightly category counts against each carrier's booked receipts (no shortage is booked there).")
    _hdr(ws, 4, ["Carrier", "Direct lanes, per 1,000", "Cross-dock lanes, per 1,000", "Planned carriage 2027, direct EUR",
                 "Planned carriage 2027, cross-dock EUR"], [27, 13, 14, 18, 18])
    for i, m in enumerate(CARRIERS, 5):
        _row(ws, i, [m, F["loss_d"][m], F["loss_x"][m], F["planned_2027"][m][0], F["planned_2027"][m][1]],
             [None, P3, P3, "#,##0.00", "#,##0.00"], BODY)
        ws.cell(row=i, column=3).font = BOLD
    _note(ws, "A12", "Units lost per 1,000 units consigned on the advice notes (schedule 4.2). Count losses are "
                     "written off as book stock less counted stock by category at each count (RP-03 section 5).")
    ws.freeze_panes = "B5"
    # ---- checks
    ws = wb.create_sheet("Checks")
    _title(ws, "Both estimates checked where the answer is known",
           "Arrival: three statistics of the two-stamp rows that no arrival time enters, as the model predicts them "
           "and as the records hold them. Loss: the same fit run at the 110 counting branches, where every loss is "
           "booked at the door and the estimate should read nil.")
    _hdr(ws, 4, ["Statistic, points", "Predicted", "Observed", "Standard error"], [62, 12, 12, 13])
    lab = {"level": "Share of consignments whose earlier stamp is after the slot end",
           "one clerk less two": "That share, one-clerk days less two-clerk days at the same branch",
           "old handheld less new": "That share, a driver's old handheld less the new"}
    for i, (k, v) in enumerate(F["r4_stats"].items(), 5):
        _row(ws, i, [lab[k]] + v, [None, P3, P3, P3])
    _row(ws, 8, ["Total miss, this estimate", F["r4_check_miss"], None, None], [None, P3], BOLD)
    _hdr(ws, 10, ["Reading of the arrival", "Total miss, points"])
    rv = {"carrier stamp is the arrival": "The handheld confirmation as the arrival",
          "desk stamp is the arrival": "The desk check-in as the arrival",
          "earlier stamp is the arrival": "The earlier stamp as the arrival",
          "gap regressed on driver and desk, stamps shifted": "Two-way regression, promptest tenth of the cells at nought",
          "delay model applied row by row": "The delay model applied row by row"}
    r = 11
    for k, v in F["r4_rivals"].items():
        _row(ws, r, [rv[k], v], [None, P2])
        r += 1
    r += 1
    S4 = F["stage4"]
    _hdr(ws, r, ["Earlier stamp's histogram, ten-minute bins", "Chi-square", "Bins", "1 per cent point"])
    _row(ws, r + 1, ["This estimate", S4["golden_check"]["chi2"], S4["golden_check"]["df"], S4["golden_check"]["point"]],
         [None, "#,##0", "0", "#,##0"], BOLD)
    r += 1
    hv = (("The earlier stamp as the arrival", "earlier stamp is the arrival"),
          ("The handheld confirmation as the arrival", "carrier stamp is the arrival"),
          ("The desk check-in as the arrival", "desk stamp is the arrival"),
          ("The earlier stamp less its mean residual", "earlier stamp less its mean residual"),
          ("Two-way regression, promptest tenth of the cells at nought", "gap regressed on driver and desk, promptest tenth at nought"),
          ("Two-way regression, constant matched to the record's late share", "gap regressed on driver and desk, constant matched to the record"))
    for lab_, k in hv:
        r += 1
        x = S4["rivals"][k]
        _row(ws, r, [lab_, x["chi2"], x["df"], x["point"]], [None, "#,##0", "0", "#,##0"])
    r += 2
    _hdr(ws, r, ["Loss fit at the counting branches", "Mean absolute coefficient, per 1,000"])
    r += 1
    _row(ws, r, ["This estimate", F["r5_counting"]], [None, P2], BOLD)
    for k, v in F["r5_rivals"].items():
        r += 1
        _row(ws, r, [k[0].upper() + k[1:], v], [None, P2])
    # ---- routes
    ws = wb.create_sheet("Routes")
    _title(ws, "Other readings of the same records, and where each lands",
           "Each row reads the 2026 records another way; the 2027 rates and calls are given beside this estimate's.")
    _hdr(ws, 4, ["On-time share at the gate, % (reading)"] + CARRIERS, [52] + [13] * 6)
    r = 5
    _row(ws, r, ["This estimate"] + [F["ontime"][m] for m in CARRIERS], [None] + [P2] * 6, BOLD)
    for k, v in F["ontime_routes"].items():
        r += 1
        _row(ws, r, [k[0].upper() + k[1:]] + [v[m] for m in CARRIERS], [None] + [P2] * 6)
    r += 1
    tw = F["stage4_two_way_full"]["matched"]
    _row(ws, r, ["The two-way regression, constant matched to the record's late share"] + [tw[m] for m in CARRIERS],
         [None] + [P2] * 6)
    r += 2
    _hdr(ws, r, ["Cross-dock units lost per 1,000 (reading)"] + CARRIERS)
    r += 1
    _row(ws, r, ["This estimate"] + [F["loss_x"][m] for m in CARRIERS], [None] + [P3] * 6, BOLD)
    for k, v in F["loss_routes"].items():
        r += 1
        _row(ws, r, [k[0].upper() + k[1:]] + [v[m] for m in CARRIERS], [None] + [P2] * 6)
    r += 2
    _hdr(ws, r, ["2027 charge, % (route)"] + CARRIERS)
    RN = {"direct": "Handheld confirmation and booked shortages", "rigorous": "Two-way regression, door rate carried over",
          "S1+S2": "Earlier stamp, door rate carried over", "S1": "Earlier stamp, this loss estimate",
          "S2": "This arrival estimate, door rate carried over"}
    r += 1
    _row(ws, r, ["This estimate"] + [F["rates"][m] for m in CARRIERS], [None] + [P3] * 6, BOLD)
    src = dict(F["lattice"])
    src.update(F["named_routes"])
    for k, lab_ in RN.items():
        r += 1
        _row(ws, r, [lab_] + [src[k]["rates"][m] for m in CARRIERS], [None] + [P3] * 6)
        for j, m in enumerate(CARRIERS, 2):
            call = next(x.split(": ")[1] for x in src[k]["call"] if x.startswith(m + ":"))
            if call != by[m]:
                ws.cell(row=r, column=j).fill = TINT["re-tender"]
    for k, lab_ in (("coded", "Two-way regression, promptest tenth at nought, this loss estimate"),
                    ("matched", "Two-way regression, constant matched to the record, this loss estimate")):
        r += 1
        src_ = F["stage4_two_way_rates"][k]
        _row(ws, r, [lab_] + [src_["rates"][m] for m in CARRIERS], [None] + [P3] * 6)
        for j, m in enumerate(CARRIERS, 2):
            call = next(x.split(": ")[1] for x in src_["call"] if x.startswith(m + ":"))
            if call != by[m]:
                ws.cell(row=r, column=j).fill = TINT["re-tender"]
    _note(ws, "A%d" % (r + 2), "Shaded: the route files a different call for that carrier from this estimate.")
    ws.freeze_panes = "B5"
    for sh in wb.worksheets:
        sh.page_setup.orientation = "landscape"
        sh.page_setup.paperSize = sh.PAPERSIZE_A4
        sh.page_setup.fitToWidth = 1
        sh.page_setup.fitToHeight = 1 if sh.title == "Call 2027" else 0
        sh.sheet_properties.pageSetUpPr.fitToPage = True
        sh.print_options.gridLines = False
        sh.oddFooter.left.text = ORG + ", Logistics Control"
        sh.oddFooter.right.text = "Page &P of &N"
    wb.properties.title = "Carrier service review 2027"
    wb.save(path)


def csv_text(F):
    buf = io.StringIO()
    wr = csv.writer(buf, lineterminator="\n")
    wr.writerow(["carrier_code", "carrier", "on_time_share_at_gate_2026_pct", "units_lost_per_1000_direct_2026",
                 "units_lost_per_1000_cross_dock_2026", "service_failure_charge_2027_pct", "call_2027"])
    for m in CARRIERS:
        wr.writerow([CODE[m], m, "%.2f" % F["ontime"][m], "%.3f" % F["loss_d"][m], "%.3f" % F["loss_x"][m],
                     "%.3f" % F["rates"][m], F["call_by"][m]])
    return buf.getvalue()


def build(out, F):
    os.makedirs(out, exist_ok=True)
    wp = os.path.join(out, FILES["wb"])
    workbook(F, wp)
    postprocess.normalize_ooxml(wp, AUTHOR, AUTHOR, SAVED["wb"][0], SAVED["wb"][1], excel=True, company=ORG)
    with open(os.path.join(out, FILES["csv"]), "w", encoding="utf-8", newline="") as f:
        f.write(csv_text(F))
