"""The two files the prompt asks for, written from figures.json alone: the allowance review workbook (each book's
action up front with the chart of the books against what is carried, then the backup for the principal-and-interest
default rates, the interest-only default rates and the loss given default, the schedule lines, the rebuilds and
routes, and the notes) and the CSV of allowance schedule lines for the provisioning ledger."""
import csv
import io
import math
import os
import sys

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import postprocess  # noqa: E402

FILES = {"wb": "allowance_review_2026-12-31.xlsx", "csv": "book_allowance_2026-12-31.csv"}
ORG = "Murray Plains Bank"
AUTHOR = "Richard Green"                 # Head of Credit Risk: Credit Risk prepares the review (CR-POL-14, 9.1)
STAMPS = {"created": "2027-01-11T22:05:00Z", "modified": "2027-01-14T05:48:31Z", "csv": "2027-01-14T05:51:09Z"}
BOOKS = ["Variable owner-occupier", "First home", "Construction and land", "Investor", "Rural and lifestyle",
         "Eastlake legacy"]
IO_BOOKS = ["First home", "Construction and land", "Investor", "Rural and lifestyle"]
KEY = {"voo": "Variable owner-occupier", "fhb": "First home", "con": "Construction and land", "inv": "Investor",
       "rur": "Rural and lifestyle", "est": "Eastlake legacy"}
CLASSES = ["Metropolitan house", "Metropolitan unit", "Regional dwelling"]
ACTION = {"release": "Release", "hold": "Hold", "top up": "Top up"}
COLOUR = {"Top up": "F47230", "Hold": "257DE0", "Release": "00B894"}
INK, INK2, RULE = "191919", "666666", "BFBFBF"
HEAD = Font(name="Arial", bold=True, size=9, color="FFFFFF")
BODY = Font(name="Arial", size=9, color=INK)
BOLD = Font(name="Arial", size=9, bold=True, color=INK)
TITLE = Font(name="Arial", size=12, bold=True, color=INK)
SUB = Font(name="Arial", size=9, color=INK2)
NOTE = Font(name="Arial", size=8, italic=True, color=INK2)
FILL = PatternFill("solid", fgColor="1F3864")
BAND = PatternFill("solid", fgColor="F2F2F2")
THIN = Side(style="thin", color=RULE)
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
AUD, CENTS, MIL1, MIL3, PCT3, PCT1, INT = "#,##0", "#,##0.00", "#,##0.0", "#,##0.000", "0.000", "0.0", "#,##0"


def _widths(ws, widths):
    for j, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(j)].width = w


def _title(ws, text, sub):
    ws["A1"] = text
    ws["A1"].font = TITLE
    ws["A2"] = sub
    ws["A2"].font = SUB
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A2:H2")
    ws.row_dimensions[2].height = 36


def _merge_note(ws, row, text, last_col, height=None, font=NOTE):
    c = ws.cell(row=row, column=1, value=text)
    c.font = font
    c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=last_col)
    if height:
        ws.row_dimensions[row].height = height


def _hdr(ws, row, values, height=28):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center" if j > 1 else "left")
    ws.row_dimensions[row].height = height


def _row(ws, row, values, fmts=None, font=BODY, fill=None):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.border = font, BOX
        if fill is not None:
            c.fill = fill
        if isinstance(v, (int, float)):
            c.alignment = Alignment(horizontal="right")
        elif j > 1 and v is not None:
            c.alignment = Alignment(horizontal="left", indent=1)
        if fmts and j - 1 < len(fmts) and fmts[j - 1]:
            c.number_format = fmts[j - 1]


def _fit_rows(ws, first, last, cols=3):
    """a table cell whose text runs past its column wraps, and its row takes the lines it needs (Arial 9 sets about
    1.3 characters a unit of column width); every cell of a taller row sits at the top"""
    for r in range(first, last + 1):
        need = 1
        for j in range(1, cols + 1):
            c = ws.cell(row=r, column=j)
            if not isinstance(c.value, str) or c.border.left.style is None or c.font.color is not None and c.font == HEAD:
                continue
            w = ws.column_dimensions[get_column_letter(j)].width or 8.43
            need = max(need, math.ceil(len(c.value) / max(w * 1.3 - 2.0, 1.0)))
        if need > 1:
            for j in range(1, ws.max_column + 1):
                c = ws.cell(row=r, column=j)
                if c.value is None:
                    continue
                a = c.alignment
                c.alignment = Alignment(wrap_text=isinstance(c.value, str), vertical="top", horizontal=a.horizontal,
                                        indent=a.indent)
            ws.row_dimensions[r].height = max(ws.row_dimensions[r].height or 0.0, 11.5 * need + 3.0)


def _section(ws, row, text):
    c = ws.cell(row=row, column=1, value=text)
    c.font = BOLD
    return row + 1


def _book_lines(F):
    return {b: [ln for ln in F["lines"] if ln["book"] == b] for b in BOOKS}


# ---------------------------------------------------------------------------------------------------- sheet 1
def review(wb, F):
    ws = wb.active
    ws.title = "Review"
    act = {b: ACTION[F["call"][b]] for b in BOOKS}
    up = [b for b in BOOKS if act[b] == "Top up"]
    rel = [b for b in BOOKS if act[b] == "Release"]
    hold = [b for b in BOOKS if act[b] == "Hold"]
    _title(ws, "Top up %s, release %s, hold the other three books" % (" and ".join(up), " and ".join(rel)),
           "Home lending allowance review at 31 December 2026 under CR-POL-14: each book's twelve-month expected "
           "credit loss for 2027 on its performing loans, against the allowance Group Finance carries for it. "
           "Credit Risk, January 2027.")
    _merge_note(ws, 4, "Top up %s, release %s, and hold %s. Carrying the default and loss history forward instead "
                       "would top up Variable owner-occupier and release Investor and Eastlake legacy: that history "
                       "was written before most variable borrowers held instalments in advance, before the 2027 wave "
                       "of interest-only conversions, and on valuations younger than the ones the books now rest on."
                % (" and ".join(up), " and ".join(rel), ", ".join(hold[:-1]) + " and " + hold[-1]),
                8, 48, BOLD)
    _hdr(ws, 6, ["Book", "Code", "Allowance carried (AUD)", "Expected credit loss 2027 (AUD)",
                 "Per cent of carried", "Hold from, 80% (AUD)", "Hold to, 120% (AUD)", "Action"], 40)
    for i, b in enumerate(BOOKS, 7):
        _row(ws, i, [b, F["codes"][[k for k in KEY if KEY[k] == b][0]], F["carried_aud"][b], F["ecl_aud"][b],
                     F["ratio_pct"][b], round(0.8 * F["carried_aud"][b], 2), round(1.2 * F["carried_aud"][b], 2),
                     act[b]], [None, None, AUD, AUD, PCT1, AUD, AUD, None], BOLD if act[b] != "Hold" else BODY)
    _row(ws, 13, ["All six books", None, sum(F["carried_aud"].values()), sum(F["ecl_aud"].values()), None, None,
                  None, None], [None, None, AUD, AUD, None, None, None, None], BOLD, BAND)
    _merge_note(ws, 14, "The tolerance applies book by book (CR-POL-14, 8.2): a book is held between 80 and 120 per "
                        "cent of its allowance carried, released to the expected credit loss below 80 and topped up "
                        "to it above 120. Expected credit loss is the sum of the book's schedule lines (sheet "
                        "Schedule lines); loans in default at 31 December 2026 are provided case by case by "
                        "Collections and Recoveries and are not in these figures.", 8, 36)
    # chart series: each book's per cent of carried under its action, with the two hold lines
    ws["J6"], ws["J6"].font = "Chart series", BOLD
    for j, h in enumerate(["Book", "Top up", "Hold", "Release", "Hold from 80%", "Hold to 120%"], 10):
        c = ws.cell(row=7, column=j, value=h)
        c.font, c.border = BOLD, BOX
    for i, b in enumerate(BOOKS, 8):
        vals = [b] + [F["ratio_pct"][b] if act[b] == a else None for a in ("Top up", "Hold", "Release")] + [80, 120]
        for j, v in enumerate(vals, 10):
            c = ws.cell(row=i, column=j, value=v)
            c.font, c.border = BODY, BOX
            if j > 10:
                c.number_format = PCT1
    bar = BarChart()
    bar.type, bar.grouping, bar.overlap, bar.gapWidth = "col", "clustered", 100, 55
    bar.title = "2027 expected credit loss, per cent of the allowance carried"
    bar.y_axis.title = "Per cent of allowance carried"
    bar.y_axis.scaling.min, bar.y_axis.scaling.max, bar.y_axis.majorUnit = 0, 180, 20
    bar.y_axis.numFmt = "0"
    bar.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill="E6E6E6"))
    bar.x_axis.delete, bar.y_axis.delete = False, False
    for col, a in zip((11, 12, 13), ("Top up", "Hold", "Release")):
        bar.add_data(Reference(ws, min_col=col, min_row=7, max_row=13), titles_from_data=True)
        s = bar.series[-1]
        s.graphicalProperties.solidFill = COLOUR[a]
        s.graphicalProperties.line.solidFill = COLOUR[a]
        s.dLbls = DataLabelList()
        s.dLbls.showVal, s.dLbls.showSerName, s.dLbls.showCatName, s.dLbls.showLegendKey = True, False, False, False
        s.dLbls.numFmt = "0"
        s.dLbls.position = "outEnd"
    bar.set_categories(Reference(ws, min_col=10, min_row=8, max_row=13))
    line = LineChart()
    for col in (14, 15):
        line.add_data(Reference(ws, min_col=col, min_row=7, max_row=13), titles_from_data=True)
        s = line.series[-1]
        s.graphicalProperties.line.solidFill = "595959"
        s.graphicalProperties.line.width = 19050
        s.graphicalProperties.line.dashStyle = "dash"
        s.marker.symbol = "none"
        s.smooth = False
    bar += line
    bar.legend.position = "b"
    bar.height, bar.width = 8.5, 19.0
    ws.add_chart(bar, "A16")
    _widths(ws, [24, 7, 14, 15, 10, 14, 14, 9, 3, 24, 9, 9, 9, 12, 12])
    ws.freeze_panes = "A7"
    ws.sheet_view.showGridLines = False


# ---------------------------------------------------------------------------------------------------- sheet 2
def pi_rates(wb, F):
    ws = wb.create_sheet("P&I default rates")
    B = F["backup"]
    fit = B["fitted"]
    _title(ws, "Principal-and-interest loans: the 2027 default rate runs from %.3f per cent (Variable owner-occupier) "
               "to %.3f per cent (First home)" % (F["pd_pi"]["Variable owner-occupier"], F["pd_pi"]["First home"]),
           "Share of each book's performing principal-and-interest balance at 31 December 2026 held by loans that "
           "reach default in 2027 (CR-POL-14, 3.1 and 5.2): three instalments unmet after instalments held in "
           "advance are applied. Each loan run forward month by month from its own position at the balance date.")
    _hdr(ws, 4, ["Book", "Performing loans", "Performing balance (AUD million)", "Default rate 2027 (per cent)",
                 "Range from", "Range to", "Twelve-month rate on the tape's history (per cent)"], 40)
    cnt = B["counts"]["by_book"]
    for i, b in enumerate(BOOKS, 5):
        k = [x for x in KEY if KEY[x] == b][0]
        _row(ws, i, [b, cnt[k]["pi_loans"], F["balance_pi_m"][b], F["pd_pi"][b], F["pd_pi_band"][b][0],
                     F["pd_pi_band"][b][1], F["step1_routes"]["hurried"][b]],
             [None, INT, MIL1, PCT3, PCT3, PCT3, PCT3], BOLD)
    _merge_note(ws, 11, "Range: the spread of the rebuilds on sheet Rebuilds and routes and half a per cent of the "
                        "rate past it, never narrower than 3 per cent of the rate each side. Last column: the book's twelve-month default rates by credit "
                        "grade and arrears status on the December 2021 to December 2025 loans, carried to today's "
                        "mix; shown for comparison, not used.", 7, 36)
    r = _section(ws, 13, "Fitted on the servicing tape and the payment exceptions ledger, December 2021 to December 2026")
    _hdr(ws, r, ["Monthly chance a paying borrower stops paying", "Per cent a month", "Stops on file"])
    q = fit["stop_by_book"]
    for i, k in enumerate(["voo", "fhb", "con", "inv", "rur", "est"]):
        r += 1
        _row(ws, r, [KEY[k], 100 * q[k], fit["counts"]["stops_quiet_by_book"][i]], [None, PCT3, INT])
    r += 2
    _hdr(ws, r, ["Multiplier on the chance of stopping", "Times", "Basis"])
    for lab, v, basis in (("Credit grade 1", fit["grade"][0], "against grade 2"),
                          ("Credit grade 3", fit["grade"][2], "against grade 2"),
                          ("Standing over-payers (standard variable)", fit["over_payer"],
                           "%d stops" % fit["counts"]["stops_over_payers"]),
                          ("Paying but in arrears", fit["behind"], "%d stops" % fit["counts"]["stops_behind"])):
        r += 1
        _row(ws, r, [lab, v, basis], [None, "0.00", None])
    r += 2
    _hdr(ws, r, ["Months stopped", "Chance of resuming that month", "Stopped loan-months on file"])
    groups = {tuple(g): n for g, n in fit["counts"]["stopped_months_by_group"]}
    for d in range(1, 13):
        n = next(n for g, n in groups.items() if d in g)
        lab = str(d) if d < 4 else ("4 to 6" if d <= 6 else "7 to 12")
        if d in (5, 6) or d > 7:
            continue
        r += 1
        _row(ws, r, [lab, fit["resume"][str(d)], n], [None, "0.000", INT])
    r += 2
    _hdr(ws, r, ["Other monthly rates", "Value", "Note"])
    r += 1
    _row(ws, r, ["Redraw of instalments held in advance", fit["redraw_rate"], "chance a month"], [None, "0.0000", None])
    r += 1
    _row(ws, r, ["Share of the advance left after a redraw", fit["redraw_left"], "mean"], [None, "0.000", None])
    for k in ("voo", "fhb", "con", "inv", "rur", "est"):
        r += 1
        _row(ws, r, ["Payout, %s" % KEY[k], fit["payout_by_book"][k], "chance a month"], [None, "0.0000", None])
    r += 2
    fm = F["first_miss_check"]
    r = _section(ws, r, "First-miss check: variable-rate borrowers with an instalment or more in advance at their "
                        "first missed repayment, January 2025 to October 2026")
    _hdr(ws, r, ["Measure", "Borrowers", "Note"])
    for lab, v, note in (("First misses in the slice", fm["n"], "standard variable, one instalment or more held"),
                         ("At 90 days past due within five months", fm["observed"], "the tape and the ledger"),
                         ("Expected by this model, fitted to December 2024", fm["predicted"], "inside 5 of the count"),
                         ("Expected by the tape's roll from a first miss", F["first_miss_roll"], "fails the check")):
        r += 1
        _row(ws, r, [lab, v, note], [None, "0.0" if isinstance(v, float) else INT, None])
    r += 2
    _merge_note(ws, r, "Simulation: %d replications, seed %d; another seed (%d) moves no rate outside its range. "
                       "Rates held at the balance date's settings for 2027 (CR-POL-14, 7.1): the standard variable "
                       "rate, the price indices and each borrower's repayment instruction."
                % (F["seeds"]["replications_step1"], F["seeds"]["simulation"], F["seeds"]["alternate"]), 7, 30)
    _widths(ws, [44, 16, 18, 15, 11, 11, 20])
    ws.freeze_panes = "B5"
    ws.sheet_view.showGridLines = False


# ---------------------------------------------------------------------------------------------------- sheet 3
def io_rates(wb, F):
    ws = wb.create_sheet("IO default rates")
    B = F["backup"]
    fit = B["fitted"]
    _title(ws, "Interest-only loans: the 2027 default rate is %.3f per cent on Investor, set by the %s loans that "
               "convert in 2027" % (F["pd_io"]["Investor"], "{:,}".format(B["state"]["io_converting_2027"])),
           "Share of each book's performing interest-only balance at 31 December 2026 held by loans that reach "
           "default in 2027. A loan written interest-only stays in this line for life (CR-POL-14, 5.1); each "
           "conversion to principal and interest is followed through 2027 at the balance date's rate.")
    _hdr(ws, 4, ["Book", "Performing loans", "Performing balance (AUD million)", "Converting in 2027 (loans)",
                 "Default rate 2027 (per cent)", "Range from", "Range to",
                 "Interest-only book's own history (per cent)"], 40)
    conv = {}
    for c in B["conversions_2027"]:
        conv[KEY[c["book"]]] = conv.get(KEY[c["book"]], 0) + c["loans"]
    cnt = B["counts"]["by_book"]
    for i, b in enumerate(IO_BOOKS, 5):
        k = [x for x in KEY if KEY[x] == b][0]
        _row(ws, i, [b, cnt[k]["io_loans"], F["balance_io_m"][b], conv.get(b, 0), F["pd_io"][b], F["pd_io_band"][b][0],
                     F["pd_io_band"][b][1], F["step2_routes"]["hurried"][b]],
             [None, INT, MIL1, INT, PCT3, PCT3, PCT3, PCT3], BOLD)
    _merge_note(ws, 9, "Last column: the interest-only line's twelve-month default rates on the December 2021 to "
                       "December 2025 loans by conversion state, carried to today's mix; shown for comparison, not "
                       "used. Range: the rebuilds on sheet Rebuilds and routes and half a per cent of the rate past them, "
                       "never narrower than 3 per cent each side.", 8, 30)
    r = _section(ws, 11, "Stops in the first twelve months after conversion, by step-up in the instalment")
    cb = B["conv_by_stepup"]
    _hdr(ws, r, ["Step-up at conversion", "Stops", "Expected at the paying rate", "Expected under the fitted effect",
                 "Expected under one effect whatever the step-up"])
    for i, lab in enumerate(cb["bands"]):
        r += 1
        _row(ws, r, [lab, cb["stops"][i], cb["expected_paying"][i], cb["forms"]["as_filed"]["expected"][i],
                     cb["forms"]["one_effect"]["expected"][i]], [None, INT, "0.0", "0.0", "0.0"])
    r += 2
    r = _section(ws, r, "Conversion effect, fitted jointly on step-up and months since conversion")
    _hdr(ws, r, ["Parameter", "Value", "Two standard errors"])
    r += 1
    _row(ws, r, ["Stop multiplier per unit of step-up, at conversion", fit["conv_A"], 2 * fit["conv_A_se"]],
         [None, "0.0", "0.0"])
    r += 1
    _row(ws, r, ["Decay of the effect (months)", fit["conv_tau"], "%.0f to %.0f" % (fit["conv_tau_lo"][0],
                                                                                   fit["conv_tau_hi"][0])],
         [None, "0.0", None])
    r += 2
    r = _section(ws, r, "Conversions by year and the step-up each met")
    _hdr(ws, r, ["Year", "Loans converting", "Mean step-up in the instalment"])
    for c in B["conversions_by_year"]:
        r += 1
        _row(ws, r, [str(c["year"]) + (" (scheduled)" if c["year"] == 2027 else ""), c["loans"], c["stepup_mean"]],
             [None, INT, "0.000"])
    r += 2
    r = _section(ws, r, "2027 conversion schedule: interest-only loans performing at 31 December 2026")
    _hdr(ws, r, ["Book", "Month of 2027", "Loans", "Balance (AUD)"])
    months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
              "November", "December"]
    for c in B["conversions_2027"]:
        r += 1
        _row(ws, r, [KEY[c["book"]], months[c["month"] - 1], c["loans"], c["balance"]], [None, None, INT, CENTS])
    r += 2
    _merge_note(ws, r, "Simulation: %d replications, seed %d; another seed (%d) moves no rate outside its range. "
                       "Instalments after conversion repay the amount borrowed over 25 years at the standard "
                       "variable rate held at its balance-date level (product terms; CR-POL-14, 7.1)."
                % (F["seeds"]["replications_step2"], F["seeds"]["simulation"], F["seeds"]["alternate"]), 8, 30)
    _widths(ws, [44, 14, 16, 16, 15, 11, 11, 20])
    ws.freeze_panes = "B5"
    ws.sheet_view.showGridLines = False


# ---------------------------------------------------------------------------------------------------- sheet 4
def lgd(wb, F):
    ws = wb.create_sheet("Loss given default")
    B = F["backup"]
    sv = B["severity_fit"]
    _title(ws, "Loss given default: %.3f per cent on Eastlake legacy, whose valuations are the oldest"
           % F["sev"]["Eastlake legacy"],
           "Expected loss on a default of a loan performing at 31 December 2026, as a share of its balance, weighted "
           "by balance (CR-POL-14, 6): nil where the default is reinstated, otherwise balance plus default interest "
           "to the sale plus recovery costs less the sale proceeds, where positive.")
    _hdr(ws, 4, ["Book", "Performing balance (AUD million)", "Valuation age, balance-weighted (years)",
                 "Indexed loan-to-value, balance-weighted (per cent)", "Loss given default (per cent)", "Range from",
                 "Range to", "Loss record by region and loan-to-value band (per cent)"], 52)
    for i, b in enumerate(BOOKS, 5):
        k = [x for x in KEY if KEY[x] == b][0]
        s = B["shortfall"][k]
        _row(ws, i, [b, s["balance"] / 1e6, s["age"], 100 * s["lvr"], F["sev"][b], F["sev_band"][b][0],
                     F["sev_band"][b][1], F["step3_routes"]["hurried"][b]],
             [None, MIL1, "0.0", "0.0", PCT3, PCT3, PCT3, PCT3], BOLD)
    _merge_note(ws, 11, "Last column: realised loss on resolved defaults by region and indexed loan-to-value band, "
                        "applied to today's loans; shown for comparison, not used. Range: the rebuilds on sheet "
                        "Rebuilds and routes and half a per cent of the figure past them, never narrower than 3 per "
                        "cent each side.", 8, 24)
    r = _section(ws, 13, "Repeat valuations: squared stray of the later value from the indexed earlier one")
    _hdr(ws, r, ["Years apart", "Pairs", "Mean squared log stray"] + ["%s (mean squared)" % c for c in CLASSES], 40)
    byc = {(x["class"], x["years"]): x for x in B["stray_by_gap_class"]}
    for g in B["stray_by_gap"]:
        r += 1
        _row(ws, r, [g["years"].replace("+", " and over").replace("-", " to "), g["pairs"], g["mean_sq"]] +
             [byc[(c, g["years"])]["mean_sq"] for c in range(3)], [None, INT, "0.0000", "0.0000", "0.0000", "0.0000"])
    r += 2
    r = _section(ws, r, "Fitted on the valuation register, the price index and the recoveries ledger")
    _hdr(ws, r, ["Parameter"] + CLASSES, 28)
    r += 1
    _row(ws, r, ["Stray variance per year since valuation"] + sv["stray_var_per_year"],
         [None, "0.0000", "0.0000", "0.0000"])
    r += 1
    _row(ws, r, ["Two standard errors"] + [2 * x for x in sv["stray_var_se"]], [None, "0.0000", "0.0000", "0.0000"])
    r += 1
    _row(ws, r, ["Sale price over the indexed value at default"] + sv["sale_ratio"], [None, "0.000", "0.000", "0.000"])
    r += 1
    _row(ws, r, ["Two standard errors"] + sv["sale_ratio_2se"], [None, "0.000", "0.000", "0.000"])
    r += 2
    _hdr(ws, r, ["Other inputs", "Value", "Basis"])
    for lab, v, fmt, basis in (
            ("Valuer's error (log standard deviation)", sv["valuer_error"], "0.000", "same-day repeat valuations"),
            ("Sale noise (log standard deviation)", sv["sale_noise"], "0.000", "settled mortgagee sales"),
            ("Share of defaults reinstated", sv["cure"], "0.000", "%s resolved cases" % "{:,}".format(
                B["resolved"]["cases"])),
            ("Recovery costs, fixed (AUD)", sv["cost_fix"], AUD, "per sale"),
            ("Recovery costs, share of the price", sv["cost_pct"], "0.000", "per sale"),
            ("Months from default to settlement, mean", sv["months_to_sale_mean"], "0.0", "3 to 30 months")):
        r += 1
        _row(ws, r, [lab, v, basis], [None, fmt, None])
    r += 2
    _merge_note(ws, r, "Each security's latest valuation is indexed to 31 December 2026 on its region's dwelling "
                       "price index (CR-POL-14, 6.3); the price it fetches at the mortgagee sale centres on that "
                       "figure times its class's sale ratio and is spread by the valuer's error, by a stray that "
                       "grows with the years since the valuation (fitted by class on repeat valuations) and by the "
                       "sale noise. Default interest at 8 per cent a year to the sale (product terms).", 8, 40)
    _widths(ws, [44, 16, 17, 17, 15, 11, 11, 20])
    ws.freeze_panes = "B5"
    ws.sheet_view.showGridLines = False


# ---------------------------------------------------------------------------------------------------- sheet 5
SCHEDULE_HEAD = ["Book code", "Book", "Repayment type", "Performing balance (AUD)",
                 "Twelve-month default rate (per cent)", "Loss given default (per cent)",
                 "Expected credit loss (AUD)", "Allowance carried (AUD)", "Action"]


def schedule(wb, F):
    ws = wb.create_sheet("Schedule lines")
    _title(ws, "Allowance schedule lines at 31 December 2026",
           "One row per book and repayment type (CR-POL-14, appendix). Loss given default, the allowance carried "
           "and the action are the book's and shown on each of its rows. Loaded to the provisioning ledger from "
           "book_allowance_2026-12-31.csv.")
    _hdr(ws, 4, SCHEDULE_HEAD, 40)
    for i, ln in enumerate(F["lines"], 5):
        _row(ws, i, [ln["code"], ln["book"], ln["type"], ln["balance"], ln["rate"], ln["lgd"], ln["ecl"],
                     ln["carried"], ln["action"]], [None, None, None, CENTS, PCT3, PCT3, CENTS, CENTS, None])
    r = 5 + len(F["lines"])
    _row(ws, r, ["", "All lines", None, sum(ln["balance"] for ln in F["lines"]), None, None,
                 sum(ln["ecl"] for ln in F["lines"]), None, None], [None, None, None, CENTS, None, None, CENTS, None,
                                                                    None], BOLD, BAND)
    _widths(ws, [10, 24, 22, 20, 14, 14, 18, 16, 9])
    ws.freeze_panes = "C5"
    ws.sheet_view.showGridLines = False


# ---------------------------------------------------------------------------------------------------- sheet 6
def routes(wb, F):
    ws = wb.create_sheet("Rebuilds and routes")
    _title(ws, "Every sound rebuild gives the same six actions; the history read forward does not",
           "Other ways of building each estimate, each with the rest as reviewed, and the shortcuts with the action "
           "each would file. Figures in per cent; actions in book order (%s)." % ", ".join(BOOKS))
    r = 4
    for k, name, books in ((1, "Principal-and-interest default rate 2027", BOOKS),
                           (2, "Interest-only default rate 2027", IO_BOOKS),
                           (3, "Loss given default", BOOKS)):
        r = _section(ws, r, "%s: rebuilds" % name)
        _hdr(ws, r, ["Rebuild"] + books, 40)
        for fam in F["step%d_family" % k]:
            r += 1
            _row(ws, r, [fam["label"].capitalize()] + [fam["values"][b] for b in books], [None] + [PCT3] * len(books))
        r += 2
    r = _section(ws, r, "All %s crossings of the three sets of rebuilds file the same six actions: %s"
                 % ("{:,}".format(F["battery"]["n"]), "; ".join(F["answer"])))
    r += 1
    r = _section(ws, r, "Shortcuts, each with the other two estimates as reviewed")
    _hdr(ws, r, ["Shortcut", "Figure", "Actions filed (book order)"] + [], 28)
    lt = F["lattice"]
    rows = [("Twelve-month default rates by book, grade and arrears status (principal and interest)",
             "Variable owner-occupier %.3f" % F["step1_routes"]["hurried"]["Variable owner-occupier"], lt["S1"]["answer"]),
            ("The interest-only line's own default history by conversion state",
             "Investor %.3f" % F["step2_routes"]["hurried"]["Investor"], lt["S2"]["answer"]),
            ("Loss record by region and loan-to-value band",
             "Eastlake legacy %.3f" % F["step3_routes"]["hurried"]["Eastlake legacy"], lt["S3"]["answer"]),
            ("All three shortcuts together", "Variable owner-occupier %.1f%% of carried" %
             (100 * lt["S1+S2+S3"]["ratio"]["Variable owner-occupier"]), lt["S1+S2+S3"]["answer"]),
            ("Each book's latest twelve-month rates times its own realised loss rate",
             "Eastlake legacy %.1f%% of carried" % (100 * F["whole_routes"]["direct"]["ratio"]["Eastlake legacy"]),
             F["whole_routes"]["direct"]["answer"])]
    for lab, fig, ans in rows:
        r += 1
        _row(ws, r, [lab, fig, ", ".join(a.split(": ")[1] for a in ans)])
    r += 2
    r = _section(ws, r, "Rebuilds refused by a check on the records")
    _hdr(ws, r, ["Rebuild", "Figure and action", "The check that refuses it"], 28)
    B = F["backup"]
    g = {x["months"]: x for x in B["refused_one_resume"]["groups"]}
    st = {x["years"]: x for x in B["stray_by_gap"]}
    cs = B["conv_by_stepup"]
    sv = B["severity_fit"]
    oc = {x["kind"]: x for x in B["over_payers"]["after_cut"]}
    ev_, h1 = B["refused_every_over"], B["refused_one_hazard"]
    hc = B["hazard_io"]["check"]
    gold = {c: F["call"][KEY[c]] for c in KEY}

    def said(x, book):
        """the action a refused rebuild files on the book named, from its own recorded call, and whether the six
        actions are the review's"""
        c = x["call"]
        return "%s%s" % (c[book], " (same actions)" if all(c[k] == gold[k] for k in KEY) else "")
    refused = [
        ("Every standard variable loan with an instruction above today's instalment counted as a standing over-payer",
         "Variable owner-occupier %.3f per cent, %.1f%% of carried: %s" % (
             ev_["rate"]["voo"], F["derived"]["refused_pct"]["every_over_voo"], said(ev_, "voo")),
         "Stops August to December 2026 on loans above only because the 2026 cuts left the instruction where it was: "
         "%d against %.1f expected at the base rate and %.1f under the over-payer multiplier" % (
             oc["cut_only"]["stops"], oc["cut_only"]["expected_base"], oc["cut_only"]["expected_multiplier"])),
        ("Defaults fitted directly with one step-up effect for every month since conversion",
         "Investor %.3f per cent, %.1f%% of carried: %s" % (h1["rate"]["inv"], 100 * h1["ratio"]["inv"],
                                                             said(h1, "inv")),
         "Defaults 24 to 59 months after conversion: %d against %.1f expected at step-ups to %.2f, %d against %.1f "
         "above %.2f" % (hc[0]["defaults"], hc[0]["one_effect_expects"], hc[0]["stepup_to"], hc[1]["defaults"],
                         hc[1]["one_effect_expects"], hc[1]["stepup_from"])),
        ("Conversions followed month by month with one effect whatever the step-up",
         "Investor %.3f per cent, %.1f%% of carried: %s" % (
             B["refused_timing_only"]["rate"]["inv"], 100 * B["refused_timing_only"]["inv_ratio"],
             ("release", "hold", "top up")[(B["refused_timing_only"]["inv_ratio"] >= 0.8)
                                           + (B["refused_timing_only"]["inv_ratio"] > 1.2)]),
         "Stops in the first year after conversion by step-up (%s): %s against %s expected under one effect" % (
             ", ".join(cs["bands"]), ", ".join(map(str, cs["stops"])),
             ", ".join("%.1f" % e for e in cs["forms"]["one_effect"]["expected"]))),
        ("One sale spread for every valuation age",
         "Eastlake legacy %.3f per cent, %.1f%% of carried: %s" % (
             B["refused_one_spread"]["sev"]["est"], 100 * B["refused_one_spread"]["est_ratio"],
             said(B["refused_one_spread"], "est")),
         "Mean squared stray of repeat valuations %.4f under three years apart against %.4f at eleven and over" % (
             st["0-3"]["mean_sq"], st["11+"]["mean_sq"])),
        ("One sale ratio for every property class",
         "Eastlake legacy %.3f per cent, %.1f%% of carried: %s" % (
             B["refused_one_ratio"]["sev"]["est"], 100 * B["refused_one_ratio"]["est_ratio"],
             said(B["refused_one_ratio"], "est")),
         "Sale ratio %.3f and %.3f metropolitan against %.3f regional, two standard errors %.3f, %.3f and %.3f" % (
             *sv["sale_ratio"], *sv["sale_ratio_2se"])),
        ("One stray per year for every property class",
         "Eastlake legacy %.3f per cent, %.1f%% of carried: %s" % (
             B["refused_one_stray"]["sev"]["est"], 100 * B["refused_one_stray"]["est_ratio"],
             said(B["refused_one_stray"], "est")),
         "Stray variance per year %.4f and %.4f metropolitan against %.4f regional" % tuple(sv["stray_var_per_year"])),
        ("One resume rate whatever the months stopped",
         "Variable owner-occupier %.3f per cent, %.1f%% of carried: %s" % (
             B["refused_one_resume"]["rate"]["voo"], 100 * B["refused_one_resume"]["voo_ratio"],
             said(B["refused_one_resume"], "voo")),
         "Resumed %s of %s in the first month stopped, %s of %s in the second, %s of %s in months four to six" % (
             *["{:,}".format(x) for x in (g["1"]["resumed"], g["1"]["stopped"], g["2"]["resumed"], g["2"]["stopped"],
                                          g["4 to 6"]["resumed"], g["4 to 6"]["stopped"])],))]
    for lab, fig, chk in refused:
        r += 1
        _row(ws, r, [lab, fig, chk])
        ws.cell(row=r, column=3).alignment = Alignment(wrap_text=True, vertical="top")
        ws.cell(row=r, column=1).alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = 26
    r += 2
    ob = F["off_basis"]
    r = _section(ws, r, "Loss given default off the policy's basis: loss rates realised on past cases are evidence for "
                        "the parameters and are not carried to the performing book (CR-POL-14 6.4)")
    _hdr(ws, r, ["Rival"] + BOOKS + ["Eastlake legacy, per cent of carried", "Actions filed (book order)"], 40)
    rivals = [(ob["tables"][k]["label"].capitalize(), ob["tables"][k]) for k in ("hurried", "direct", "shortcut")] + [
        ("Two-stage model of realised losses: %s" % x["label"], x) for x in ob["two_stage"]]
    for lab, x in rivals:
        r += 1
        _row(ws, r, [lab] + [x["sev"][b] for b in BOOKS] + [x["ratio_pct"]["Eastlake legacy"],
                                                           ", ".join(x["call"][b] for b in BOOKS)],
             [None] + [PCT3] * len(BOOKS) + [PCT1])
    sa = ob["sales"]["regional_10plus"]
    r += 1
    ws.cell(row=r, column=1, value=(
        "The settled sales do not rule between the two-stage model and the policy's basis where Eastlake legacy sits: "
        "%s regional sales of the cases defaulted by June 2024 on a valuation ten years old or more at default, %s with "
        "a loss, realised %.2f per cent of balance against %.2f expected on the policy's basis and %.2f and %.2f on "
        "the two-stage model with its size linear and in logs." % (
            "{:,}".format(sa["sales"]), "{:,}".format(sa["with_loss"]), sa["realised_pct"], sa["filed_pct"],
            sa["two_stage_linear_pct"], sa["two_stage_log_pct"]))).font = NOTE
    r += 2
    r = _section(ws, r, "Each estimate left on its shortcut, alone and in pairs")
    _hdr(ws, r, ["Left on its shortcut"] + BOOKS, 28)
    names = {"S1": "Principal-and-interest default rate", "S2": "Interest-only default rate",
             "S3": "Loss given default read off the loss record"}
    for key in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"):
        r += 1
        parts = [names[s] for s in key.split("+")]
        lab = "All three estimates" if len(parts) == 3 else parts[0] + "".join(" and " + x[0].lower() + x[1:]
                                                                                for x in parts[1:])
        _row(ws, r, [lab] + [a.split(": ")[1] for a in lt[key]["answer"]])
    _widths(ws, [58, 30, 62, 16, 16, 16, 18, 18, 44])
    _fit_rows(ws, 4, ws.max_row)
    ws.sheet_view.showGridLines = False


# ---------------------------------------------------------------------------------------------------- sheet 7
def notes(wb, F):
    ws = wb.create_sheet("Notes")
    _title(ws, "Basis of the review", "Definitions follow the Expected Credit Loss Allowance Policy: Home Lending "
                                      "(CR-POL-14), approved 18 November 2026.")
    rows = [
        ("Reporting date", "31 December 2026. Twelve-month window: January to December 2027."),
        ("Population", "Loans performing at the reporting date on the six home-loan books, %s loans with a "
                       "scheduled balance of AUD %s million. Loans in default at the reporting date and lending "
                       "settled after it are outside the measure (2.2)." % (
                           "{:,}".format(F["r1_panel"]["performing_loans"]),
                           "{:,.1f}".format(F["balance_total_m"]))),
        ("Default", "Three instalments unmet after instalments held in advance are applied; a default that later "
                    "cures still counts (3.1, 3.2)."),
        ("Exposure", "Scheduled balance at the reporting date; payments held in advance not deducted (4.1)."),
        ("Default rate", "Per line, the share of performing balance held by loans reaching default in 2027 (5.2). "
                         "Interest-only loans stay in the interest-only line after conversion (5.1)."),
        ("Loss given default", "Per book, balance-weighted expected loss on a default (6.1 to 6.3), measured "
                               "security by security as the expected shortfall of the sale price about the indexed "
                               "valuation; loss rates realised on past cases are evidence for its parameters and are "
                               "not carried to the performing book (6.4)."),
        ("Expected credit loss", "Sum over a book's lines of balance times default rate, times the book's loss "
                                 "given default (5.3)."),
        ("Settings for 2027", "Standard variable rate, dwelling price indices and repayment instructions held at "
                              "the reporting date (7.1)."),
        ("Tolerance", "Hold between 80 and 120 per cent of the allowance carried, book by book (8.2)."),
        ("Rounding", "Rates and loss given default to three decimals of a per cent; schedule amounts to the cent; "
                     "review amounts to the dollar. Totals are summed before rounding."),
        ("Simulation", "Default rates by simulation of each performing loan, seed %d: %d replications for "
                       "principal-and-interest loans and %d for interest-only loans." % (
                           F["seeds"]["simulation"], F["seeds"]["replications_step1"],
                           F["seeds"]["replications_step2"])),
        ("Sources", "Servicing tape December 2021 to December 2026, payment exceptions ledger, loan register, "
                    "valuation register, recoveries database, standard variable rate history, dwelling price "
                    "index, allowance carried at 31 December 2026 (Group Finance)."),
    ]
    _hdr(ws, 4, ["Item", "Basis"])
    for i, (a, b) in enumerate(rows, 5):
        _row(ws, i, [a, b])
        ws.cell(row=i, column=2).alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[i].height = 26
    _widths(ws, [20, 110])
    ws.sheet_view.showGridLines = False


def _print(ws, area=None, tall=0, titles=None):
    """A4 landscape, one page wide (the Review on one page), the schedule's header repeated on every page"""
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, tall
    if area:
        ws.print_area = area
    if titles:
        ws.print_title_rows = titles


def workbook(F, path):
    wb = Workbook()
    review(wb, F)
    pi_rates(wb, F)
    io_rates(wb, F)
    lgd(wb, F)
    schedule(wb, F)
    routes(wb, F)
    notes(wb, F)
    for ws in wb.worksheets:
        _print(ws, *{"Review": ("A1:H34", 1), "Schedule lines": (None, 0, "4:4")}.get(ws.title, ()))
    wb.save(path)


def schedule_csv(F, path):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\r\n")
    w.writerow(SCHEDULE_HEAD)
    for ln in F["lines"]:
        w.writerow([ln["code"], ln["book"], ln["type"], "%.2f" % ln["balance"], "%.3f" % ln["rate"], "%.3f" % ln["lgd"],
                    "%.2f" % ln["ecl"], "%.2f" % ln["carried"], ln["action"]])
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(buf.getvalue())


def build(out, F):
    os.makedirs(out, exist_ok=True)
    wp = os.path.join(out, FILES["wb"])
    workbook(F, wp)
    postprocess.normalize_ooxml(wp, AUTHOR, AUTHOR, STAMPS["created"], STAMPS["modified"],
                                title="Home lending allowance review, 31 December 2026", excel=True, company=ORG)
    schedule_csv(F, os.path.join(out, FILES["csv"]))
    import datetime as dt
    csv_at = dt.datetime.strptime(STAMPS["csv"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    return postprocess.own_mtimes(out, {FILES["csv"]: csv_at})


if __name__ == "__main__":
    import json
    F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "golden")
    print(build(out, F))
