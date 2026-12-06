"""The golden deliverables the prompt asks for: the South hub's 2027 desk workbook (the call and the two figures on the
first sheet, then each desk's 2027 figures, what leaves by kind, the bridge, the working and each shortcut's result)
and the slides for the head of the hub (the call first). Every graded number comes from figures.json, the working
from results.run on the cut pack."""
import os
import sys

import numpy as np
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import postprocess  # noqa: E402

import core  # noqa: E402
import pack  # noqa: E402

FILES = {"wb": "south_desks_2027.xlsx", "deck": "south_desks_2027.pptx"}
ORG = pack.ORG
AUTHOR = "Teresa Keller"          # Payment Quality (guard.py names --geo Ireland --seed 3207)
DESKS, KINDS = core.DESKS, core.KINDS
KIND_NAME = {"slip": "Keying slips", "warning": "Missed warnings", "judgement": "Judgement errors"}
FOUR = ["Cross-border", "Tax and statutory", "Suppliers", "Payroll"]
HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
BODY = Font(name="Calibri", size=10)
BOLD = Font(name="Calibri", size=10, bold=True)
TITLE = Font(name="Calibri", size=13, bold=True)
NOTE = Font(name="Calibri", size=9, italic=True, color="595959")
FILL = PatternFill("solid", fgColor="22577A")
PICK = PatternFill("solid", fgColor="FCE4D6")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
INK, INK2, GRID, TEAL, RUST, SAND = "1F1F1F", "595959", "D9D9D9", "22577A", "C0504D", "BFB8A5"
TWO = "0.00"


def _hdr(ws, row, values, widths=None):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 30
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


def _rank(F):
    return sorted(DESKS, key=lambda m: -F["desks_2027"][m]["leaving"])


ORD = ["first", "second", "third", "fourth", "fifth", "sixth"]


def _places(F, desks):
    """The places of the given desks on 2027 leaving, in words ("fourth and fifth")."""
    r = _rank(F)
    return " and ".join(ORD[r.index(m)] for m in desks)


def _early_release(X):
    """The share of each desk's checked payments released in the first two stints of the approver's watch: the 2027
    bench plan's lowest and highest, today's lowest and highest, in whole per cent."""
    W = X["W"]
    nc = np.bincount(W["desk"], weights=W["nc"], minlength=core.ND)
    today = np.bincount(W["desk"], weights=W["nc"] * (W["rb"] < 2), minlength=core.ND) / nc
    plan = core.W27R[:, :2].sum(1)
    assert plan.min() > today.max(), (plan, today)
    return (round(100 * plan.min()), round(100 * plan.max()), round(100 * today.min()), round(100 * today.max()))


def _understated(X):
    """What left a desk over 2024 to 2026 against its reversals, in words, for Cross-border and for Suppliers and
    Tax and statutory together."""
    W = X["W"]
    UP = np.stack([np.bincount(W["desk"], weights=W["U"][:, k] + W["P"][:, k], minlength=core.ND)
                   for k in range(core.NK)], 1)
    f = (UP / X["sk"][None, :]).sum(1) / UP.sum(1)
    cb, sup, tax = f[DESKS.index("Cross-border")], f[DESKS.index("Suppliers")], f[DESKS.index("Tax and statutory")]
    assert 2.4 <= cb <= 2.75 and 1.4 <= sup <= 1.7 and 1.4 <= tax <= 1.7, f
    return ("about two and a half times", "about one and a half times")


def _stints(row):
    nz = [str(j + 1) for j, v in enumerate(row) if v > 0]
    return ", ".join(nz[:-1]) + " and " + nz[-1] if len(nz) > 1 else nz[0]


def workbook(F, X, path):
    wb = Workbook()
    call = F["call"]
    # ---- 1 the call
    ws = wb.active
    ws.title = "2027 call"
    _title(ws, "Cross-border and Tax and statutory will let the most wrong payments leave in 2027",
           "South hub, wrong payments leaving per 1,000 payments keyed, calendar 2027 under the roster plan and the "
           "bench plan filed for 1 January 2027; wrong payments as QS-4 section 2 defines them. Payment Quality, "
           "April 2027.")
    ws["A4"] = ("Give the bench's spare cover to Cross-border (%.2f leaving per 1,000) and Tax and statutory (%.2f). "
                "Suppliers and Payroll, the two desks with the most reversals per 1,000 today (%.2f and %.2f), come "
                "%s on what will leave (%.2f and %.2f)." % (
                    F["desks_2027"]["Cross-border"]["leaving"], F["desks_2027"]["Tax and statutory"]["leaving"],
                    F["direct_reversals_per_1000"]["Suppliers"], F["direct_reversals_per_1000"]["Payroll"],
                    _places(F, ["Suppliers", "Payroll"]),
                    F["desks_2027"]["Suppliers"]["leaving"], F["desks_2027"]["Payroll"]["leaving"]))
    ws["A4"].font = BOLD
    ws["A4"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A4:F4")
    ws.row_dimensions[4].height = 44
    _hdr(ws, 6, ["Figure", "Value", "Band low", "Band high", "Unit"], [62, 11, 11, 11, 30])
    _row(ws, 7, ["Wrong payments that left South over 2024 to 2026", F["left_2026"], F["left_2026_band"][0],
                 F["left_2026_band"][1], "per 1,000 payments keyed"], [None, TWO, TWO, TWO, None])
    _row(ws, 8, ["Tax and statutory's keying slips in 2027 against their 2024 to 2026 rate",
                 F["tax_slips_2027_over_2026"], F["tax_slips_2027_over_2026_band"][0],
                 F["tax_slips_2027_over_2026_band"][1], "times the rate to date"], [None, TWO, TWO, TWO, None])
    _hdr(ws, 10, ["Desk", "Leaving per 1,000 keyed, 2027", "Band low", "Band high", "Rank"])
    for i, m in enumerate(_rank(F), 11):
        d = F["desks_2027"][m]
        _row(ws, i, [m, d["leaving"], d["leaving_band"][0], d["leaving_band"][1], i - 10],
             [None, TWO, TWO, TWO, "0"], BOLD if m in call else BODY, PICK if m in call else None)
    ws["A18"] = ("Bands: the spread of %d rebuilds of the estimate (five reads of the share of leaving wrong payments "
                 "ever reversed, the bench's catch as a level by stint or cell by cell, the keying course fitted five "
                 "ways) with room each side, run out where needed to %d further rebuilds (keying leaning early or "
                 "late, each desk's stint rates with the kinds apart, the three records fitted together). No rebuild "
                 "changes the pair." % (F["battery"]["variants"], len(F["admitted"])))
    ws["A18"].font = NOTE
    ws.freeze_panes = "A7"
    # ---- 2 each desk's 2027 figures
    ws = wb.create_sheet("Desks 2027")
    _title(ws, "Each desk's 2027 wrong payments made and leaving, per 1,000 payments keyed",
           "Made: keyed with a wrong beneficiary, amount, value date or reference, whether the bench stops them or "
           "not. Leaving: released wrong. Reversals per 1,000 today: the reversals ledger over 2024 to 2026.")
    _hdr(ws, 4, ["Desk", "Made per 1,000", "Made band low", "Made band high", "Leaving per 1,000",
                 "Leaving band low", "Leaving band high", "Reversals per 1,000 today"],
         [20, 12, 12, 12, 12, 12, 12, 14])
    for i, m in enumerate(DESKS, 5):
        d = F["desks_2027"][m]
        _row(ws, i, [m, d["made"], d["made_band"][0], d["made_band"][1], d["leaving"], d["leaving_band"][0],
                     d["leaving_band"][1], F["direct_reversals_per_1000"][m]], [None] + [TWO] * 7,
             BOLD if m in call else BODY)
    ch = BarChart()
    ch.type = "col"
    ch.grouping = "clustered"
    ch.title = "2027 per 1,000 keyed: made and leaving, against reversals today"
    ch.y_axis.title = "Per 1,000 payments keyed"
    ch.height, ch.width = 8.5, 18.0
    for col in (2, 5, 8):
        ch.add_data(Reference(ws, min_col=col, min_row=4, max_row=10), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=5, max_row=10))
    ws.add_chart(ch, "A13")
    ws.freeze_panes = "B5"
    # ---- 3 what leaves by kind at the four desks
    ws = wb.create_sheet("By kind")
    _title(ws, "What will leave in 2027 by kind of error: the pair named and the pair with the most reversals today",
           "Wrong payments leaving per 1,000 payments keyed at the desk, by the kind QS-4 section 2.3 records.")
    _hdr(ws, 4, ["Desk", "Kind of error", "Leaving per 1,000, 2027", "Band low", "Band high",
                 "Unchecked reversals behind it, 2024 to 2026", "Note"], [20, 18, 14, 12, 12, 16, 62])
    r = 5
    cells = F["cell_reversals_unchecked"]
    for m in FOUR:
        for k in KINDS:
            u = cells["%s %s" % (m, k)]
            if k in F["by_kind_2027"][m]:
                v = F["by_kind_2027"][m][k]
                _row(ws, r, [m, KIND_NAME[k], v["value"], v["band"][0], v["band"][1], u, None],
                     [None, None, TWO, TWO, TWO, "#,##0", None], BODY, PICK if m in call else None)
            else:
                v = F["by_kind_reported"][m][k]
                _row(ws, r, [m, KIND_NAME[k], v["value"], None, None, u,
                             "Few reversals to rest on; the rebuilds run %.2f to %.2f. Indicative only." % tuple(
                                 v["rebuilds"])], [None, None, TWO, None, None, "#,##0", None], BODY,
                     PICK if m in call else None)
                ws.cell(row=r, column=3).font = NOTE
            r += 1
    ws.cell(row=r + 1, column=1, value="Each kind at a desk rests on the reversals of its unchecked payments; where "
                                       "those run to a few hundred over three years the figure is shown without a "
                                       "band.").font = NOTE
    ws.freeze_panes = "C5"
    # ---- 4 the bridge from made to leaving
    ws = wb.create_sheet("Bridge")
    _title(ws, "From made to leaving in 2027: what the bench stops and what it releases, by desk and kind",
           "Per 1,000 payments keyed. Stopped: caught by the second check on the hashed half at the 2027 bench plan's "
           "release stints. Working figures to more places than the answer; the graded figures are on the other sheets.")
    _hdr(ws, 4, ["Desk", "Kind of error", "Made", "Stopped by the bench", "Leaving", "Catch share on the checked half"],
         [20, 18, 11, 13, 11, 14])
    r = 5
    mk, lk, c27 = X["made_k"], X["leave_k"], X["catch27"]
    for d, m in enumerate(DESKS):
        for i, k in enumerate(KINDS):
            _row(ws, r, [m, KIND_NAME[k], round(float(mk[d, i]), 3), round(float(mk[d, i] - lk[d, i]), 3),
                         round(float(lk[d, i]), 3), round(float(c27[d, i]), 3)], [None, None, "0.000", "0.000",
                                                                                     "0.000", "0.000"])
            r += 1
    ws.freeze_panes = "C5"
    # ---- 5 the working: surfacing, the bench's catch, the keying course
    ws = wb.create_sheet("Working")
    _title(ws, "The three rates and the keying course behind the bridge",
           "Fitted on the hashed half: rejections, and reversals on the checked and the unchecked payments, by kind; "
           "keying hours from each batch's window on its maker's watch.")
    _hdr(ws, 4, ["Kind of error", "Share of leaving wrong payments ever reversed", "Rejections over the fall in "
                 "reversals on the checked half"], [24, 18, 20])
    for i, k in enumerate(KINDS):
        _row(ws, 5 + i, [KIND_NAME[k], F["surfacing_by_kind"][i], F["rejections_over_fall"][i]], [None, TWO, TWO])
    _hdr(ws, 9, ["Kind of error", "Catch, stint 1", "Stint 2", "Stint 3", "Stint 4", "Stint 5"])
    for i, k in enumerate(KINDS):
        _row(ws, 10 + i, [KIND_NAME[k]] + F["catch_by_stint"][k], [None] + [TWO] * 5)
    ws.cell(row=13, column=1, value="Stints of the releasing approver's watch, two hours from clock-on (QS-4 section "
                                    "4); level by kind times a factor by stint, fitted to the checked against "
                                    "unchecked reversal rates.").font = NOTE
    _hdr(ws, 15, ["Desk", "Keying, 2027 over the rate to date", "Read on the submit stamps"])
    for i, m in enumerate(DESKS):
        _row(ws, 16 + i, [m, F["keying_effect"][m], F["keying_effect_stamps"][m]], [None, TWO, TWO])
    ws.cell(row=22, column=1, value="All kinds together, on the unchecked half; the 2027 roster plan's keying shares "
                                    "by stint of the maker's watch.").font = NOTE
    # ---- 6 the shortcuts beside this estimate
    ws = wb.create_sheet("Routes")
    _title(ws, "Each shortcut's 2027 leaving figures beside this estimate",
           "Per 1,000 payments keyed. Each row changes one or two readings and keeps the rest of the estimate.")
    labels = [("This estimate", None),
              ("Reversals per 1,000 today", "direct"),
              ("Reversals as what leaves, the submit stamp as the keying hour", "S1+S2"),
              ("Reversals as what leaves, keying hours from the windows", "S1"),
              ("The share reversed fitted by kind, the submit stamp as the keying hour", "S2"),
              ("One share of leaving wrong payments reversed for every kind", "one1"),
              ("Each batch keyed at the middle of its window", "one2")]
    _hdr(ws, 4, ["Reading"] + DESKS + ["Pair"], [58] + [12] * 6 + [30])
    for i, (lab, key) in enumerate(labels, 5):
        if key is None:
            vals = [F["desks_2027"][m]["leaving"] for m in DESKS]
            pair = F["call"]
        elif key == "direct":
            vals = [F["direct_reversals_per_1000"][m] for m in DESKS]
            pair = sorted(sorted(DESKS, key=lambda m: -F["direct_reversals_per_1000"][m])[:2])
        elif key in ("one1", "one2"):
            src = F["one_pooled_share"] if key == "one1" else F["midpoint"]
            vals = [src[m] for m in DESKS]
            pair = F["routes_calls"]["one pooled share" if key == "one1" else "the middle of the window"]
        else:
            vals = [F["lattice"][key]["leaving"][m] for m in DESKS]
            pair = F["lattice"][key]["call"]
        _row(ws, i, [lab] + vals + [" and ".join(pair)], [None] + [TWO] * 6 + [None], BOLD if key is None else BODY)
    ws.cell(row=5 + len(labels) + 1, column=1,
            value="Rows that read reversals as what leaves take the bench's catch by kind and release stint cell by "
                  "cell: one less the checked payments' reversal rate over the unchecked payments'.").font = NOTE
    ws.freeze_panes = "B5"
    # ---- 7 notes
    ws = wb.create_sheet("Notes")
    ws.column_dimensions["A"].width = 120
    notes = [
        "Sources: batch ledger, release bench rejections, payment investigations' reversals and time and attendance, "
        "1 January 2024 to 31 December 2026, reversals booked to 31 March 2027; roster plan 2027; bench plan 2027; "
        "QS-4 issue 3.",
        "Desk codes: TAX and TXS are both Tax and statutory (the desk code lookup); {:,} reversal rows that repeat a "
        "payment reference are one reversal each.".format(F["reversals_booked_twice"]),
        "Wrong payments made and leaving as QS-4 section 2 counts them: made at the desk that keyed them, leaving "
        "when released, reversed or not. Rates per 1,000 payments keyed at the desk (section 3.1).",
        "2027: each desk's clients, volumes and mix of work as recorded over 2024 to 2026, under the roster plan and "
        "the bench plan filed for 1 January 2027 (section 3.2); the second check stays on the hashed half.",
        "Figures are stated to two decimals; nothing is rounded before the ranking.",
    ]
    for i, t in enumerate(notes, 1):
        c = ws.cell(row=i, column=1, value=t)
        c.font = BODY
        c.alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(path)


# ---------------------------------------------------------------- the slides
def _text(slide, x, y, w, h, text, size=14, bold=False, color=INK):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    lines = text if isinstance(text, list) else [text]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ln
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = RGBColor.from_string(color)
        p.space_after = Pt(6)
    return tb


def _table(slide, x, y, w, rows, widths, size=12, bold_rows=()):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(0.38 * len(rows)))
    t = shape.table
    for j, wd in enumerate(widths):
        t.columns[j].width = Inches(wd)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            cell = t.cell(i, j)
            cell.text = str(v)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(size)
                p.font.bold = i == 0 or i in bold_rows
    return t


def _chart(slide, x, y, w, h, kind, cats, series, title, fmt="0.00", colors=(TEAL, RUST, SAND)):
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    gf = slide.shapes.add_chart(kind, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    ch = gf.chart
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
    if kind == XL_CHART_TYPE.COLUMN_CLUSTERED:
        pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    pl.data_labels.font.size = Pt(10)
    for sr, col in zip(pl.series, colors):
        sr.format.fill.solid()
        sr.format.fill.fore_color.rgb = RGBColor.from_string(col)
    for ax in (ch.category_axis, ch.value_axis):
        ax.tick_labels.font.size = Pt(11)
        ax.tick_labels.font.color.rgb = RGBColor.from_string(INK2)
    ch.value_axis.has_major_gridlines = True
    ch.value_axis.major_gridlines.format.line.color.rgb = RGBColor.from_string(GRID)
    ch.value_axis.minimum_scale = 0
    return ch


def _footer(slide, n):
    _text(slide, 0.6, 7.0, 11.0, 0.35, "South hub batch ledger, rejections, reversals and watch register, 2024 to 2026; "
                                       "roster plan and bench plan 2027; QS-4 issue 3. Payment Quality.", 9, False, INK2)
    _text(slide, 12.3, 7.0, 0.6, 0.35, str(n), 9, False, INK2)


def deck(F, X, path):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]
    dk = F["desks_2027"]
    # 1 the call
    s = prs.slides.add_slide(blank)
    _text(s, 0.6, 0.35, 12.2, 0.9, "Put the bench's spare cover on Cross-border and Tax and statutory: they will let "
                                   "the most wrong payments leave in 2027", 24, True)
    rows = [["Desk", "Made per 1,000, 2027", "Leaving per 1,000, 2027", "Reversals per 1,000 today"]]
    order = _rank(F)
    for m in order:
        rows.append([m, "%.2f" % dk[m]["made"], "%.2f" % dk[m]["leaving"], "%.2f" % F["direct_reversals_per_1000"][m]])
    _table(s, 0.6, 1.45, 8.2, rows, [2.4, 1.9, 1.9, 2.0], 13, bold_rows=(1, 2))
    _text(s, 9.1, 1.45, 3.8, 5.2, [
        "Tax and statutory %.2f and Cross-border %.2f per 1,000 keyed; Same-day next at %.2f." % (
            dk["Tax and statutory"]["leaving"], dk["Cross-border"]["leaving"], dk["Same-day"]["leaving"]),
        "Suppliers and Payroll lead on reversals today and come %s on what will leave." % _places(
            F, ["Suppliers", "Payroll"]),
        "Over 2024 to 2026, %.2f wrong payments per 1,000 keyed left South; the reversals ledger holds %.2f." % (
            F["left_2026"], F["hurried"]["left_2026"]),
        "Tax and statutory's keying slips run at %.2f times their rate to date under the 2027 roster." % (
            F["tax_slips_2027_over_2026"])], 13, False, INK2)
    _footer(s, 1)
    # 2 the bridge, made against stopped
    s = prs.slides.add_slide(blank)
    stop = 1 - X["leave_k"].sum(0) / X["made_k"].sum(0)
    _text(s, 0.6, 0.35, 12.2, 0.9, "The bench stops %.0f per cent of the keying slips made in 2027 and %.0f per cent "
                                   "of the judgement errors, so each desk's mix of kinds sets what leaves" % (
                                       100 * stop[0], 100 * stop[2]), 22, True)
    mk, lk = X["made_k"].sum(1), X["leave_k"].sum(1)
    _chart(s, 0.6, 1.4, 8.0, 5.3, XL_CHART_TYPE.COLUMN_STACKED, DESKS,
           [("Leaving", [round(float(v), 2) for v in lk]), ("Stopped by the bench", [round(float(a - b), 2)
                                                                                    for a, b in zip(mk, lk)])],
           "2027 wrong payments made per 1,000 keyed: leaving and stopped", "0.00", (RUST, SAND))
    _text(s, 8.9, 1.4, 4.0, 5.0, [
        "Made is what the desk keys wrong; the bench sees half of it, the payments whose reference hashes even.",
        "The bench catches %.0f in 100 keying slips at the start of an approver's watch and %.0f in 100 judgement "
        "errors; both fall late in the watch." % (100 * F["catch_by_stint"]["slip"][0],
                                                   100 * F["catch_by_stint"]["judgement"][0]),
        "The 2027 bench plan puts %d to %d per cent of each desk's release in the first two stints of the "
        "approvers' watches, against %d to %d per cent today." % _early_release(X)], 13, False, INK2)
    _footer(s, 2)
    # 3 by kind at the four desks
    s = prs.slides.add_slide(blank)
    _text(s, 0.6, 0.35, 12.2, 0.9, "What will leave by kind: judgement errors carry Cross-border, keying slips carry "
                                   "Tax and statutory", 22, True)
    val = lambda m, k: (F["by_kind_2027"][m][k] if k in F["by_kind_2027"][m] else F["by_kind_reported"][m][k])["value"]
    ch = _chart(s, 0.6, 1.4, 8.0, 5.3, XL_CHART_TYPE.COLUMN_STACKED, FOUR,
                [(KIND_NAME[k], [val(m, k) for m in FOUR]) for k in KINDS],
                "2027 wrong payments leaving per 1,000 keyed, by kind of error", "0.00")
    for i, k in enumerate(KINDS):                 # a figure that rests on few reversals is drawn, not labelled
        if all(k in F["by_kind_2027"][m] for m in FOUR):
            continue
        sl = ch.plots[0].series[i].data_labels     # the series' own labels, as the plot's
        sl.show_value, sl.number_format, sl.number_format_is_linked = True, "0.00", False
        sl.font.size = Pt(10)
        for j, m in enumerate(FOUR):
            if k not in F["by_kind_2027"][m]:
                dl = ch.plots[0].series[i].points[j].data_label._get_or_add_dLbl()
                for child in list(dl):
                    if child.tag != qn("c:idx"):
                        dl.remove(child)
                dl.append(dl.makeelement(qn("c:delete"), {"val": "1"}))
    _text(s, 8.9, 1.4, 4.0, 5.0, [
        "Only about %.0f in 100 judgement errors that leave are ever reversed, against %.0f in 100 keying slips, "
        "so what left Cross-border over 2024 to 2026 runs at %s its reversals, against %s at Suppliers and "
        "Tax and statutory." % ((100 * F["surfacing_by_kind"][2], 100 * F["surfacing_by_kind"][0]) + _understated(X)),
        "Tax and statutory's slips rise because the 2027 roster puts its keying in stints %s of the watch, "
        "where makers' error rates run highest." % _stints(core.W27K[3])],
        13, False, INK2)
    _footer(s, 3)
    # 4 the shortcuts
    s = prs.slides.add_slide(blank)
    _text(s, 0.6, 0.35, 12.2, 0.9, "Read on reversals, or on the submit stamps, the pair comes out wrong", 22, True)
    rows = [["Reading", "Pair"], ["This estimate", " and ".join(F["call"])],
            ["Reversals per 1,000 today", " and ".join(sorted(sorted(DESKS, key=lambda m: -F[
                "direct_reversals_per_1000"][m])[:2]))],
            ["Reversals as what leaves, submit stamp as keying hour", " and ".join(F["lattice"]["S1+S2"]["call"])],
            ["Reversals as what leaves, keying from the windows", " and ".join(F["lattice"]["S1"]["call"])],
            ["Share reversed fitted by kind, submit stamp as keying hour", " and ".join(F["lattice"]["S2"]["call"])]]
    _table(s, 0.6, 1.45, 11.0, rows, [6.6, 4.4], 13, bold_rows=(1,))
    _footer(s, 4)
    prs.save(path)


def build(out, F, X):
    os.makedirs(out, exist_ok=True)
    wp = os.path.join(out, FILES["wb"])
    workbook(F, X, wp)
    postprocess.normalize_ooxml(wp, AUTHOR, AUTHOR, "2027-04-05T09:12:00Z", "2027-04-08T16:47:22Z", excel=True,
                                company=ORG)
    dp = os.path.join(out, FILES["deck"])
    deck(F, X, dp)
    postprocess.normalize_pptx(dp, AUTHOR, AUTHOR, "2027-04-07T10:31:00Z", "2027-04-08T17:26:05Z",
                               "South hub desks 2027: wrong payments leaving", ORG)
