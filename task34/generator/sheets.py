"""Two working files beside the records: Group Finance's schedule of the allowance carried for each home-loan book at
31 December 2026 before the year-end review (amounts only), and Economics' regional labour market monitor (monthly
unemployment rates by region), which the allowance question does not use. The monitor's series are drawn from their
own process (a national path, a level for each region and month-to-month noise) and touch nothing in the world."""
import os

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

import core

FILES = {"carried": "allowance_carried_2026-12-31.xlsx", "labour": "regional_labour_market_monitor.xlsx"}
BOOKS = [("OOV", "Variable owner-occupier", "1482-110"), ("FHB", "First home", "1482-120"),
         ("CNL", "Construction and land", "1482-130"), ("INV", "Investor", "1482-140"),
         ("RLS", "Rural and lifestyle", "1482-150"), ("EBL", "Eastlake legacy", "1482-160")]
CARRIED = [round(core.BOOKED[b] * 1e6, 2) for b in core.BOOKS]   # the Build brief's carried allowances, as core.py files them
HEAD = Font(name="Calibri", bold=True, size=10)
BODY = Font(name="Calibri", size=10)
TITLE = Font(name="Calibri", bold=True, size=12)
FILL = PatternFill("solid", fgColor="DCE6F1")
THIN = Side(style="thin", color="A6A6A6")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)


def _table(ws, r0, header, rows, widths=None, fmt=None):
    for j, h in enumerate(header):
        c = ws.cell(row=r0, column=j + 1, value=h)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = ws.cell(row=r0 + 1 + i, column=j + 1, value=v)
            c.font, c.border = BODY, BOX
            if fmt and j < len(fmt) and fmt[j]:
                c.number_format = fmt[j]
    if widths:
        for j, w in enumerate(widths):
            ws.column_dimensions[chr(65 + j)].width = w
    return r0 + len(rows) + 2


def carried(out):
    wb = Workbook()
    ws = wb.active
    ws.title = "Home lending"
    ws["A1"] = "Allowance for expected credit losses: home lending"
    ws["A1"].font = TITLE
    ws["A2"] = "Allowance carried by book at 31 December 2026, before the year-end review. AUD."
    ws["A2"].font = BODY
    rows = [[c, n, g, a] for (c, n, g), a in zip(BOOKS, CARRIED)]
    r = _table(ws, 4, ["Book code", "Book", "GL account", "Allowance carried (AUD)"], rows, [12, 26, 14, 24],
               [None, None, None, "#,##0"])
    tot = ws.cell(row=r - 1, column=1, value="Total")
    tot.font = HEAD
    c = ws.cell(row=r - 1, column=4, value=float(sum(CARRIED)))
    c.font, c.number_format = HEAD, "#,##0"
    ws.cell(row=r + 1, column=1, value="Source: general ledger at the close of 31 December 2026. Group Finance.").font \
        = BODY
    wb.properties.title = "Allowance carried at 31 December 2026"
    wb.save(os.path.join(out, FILES["carried"]))


REGIONS = ["Melbourne", "Geelong", "Ballarat", "Bendigo", "Shepparton", "Hume", "Latrobe - Gippsland",
           "Warrnambool and South West", "Murray (NSW)", "Riverina (NSW)"]
LEVEL = [0.0, 0.3, 0.2, 0.1, 0.9, 0.4, 1.1, -0.6, 0.5, -0.2]    # each region's usual distance from the state rate


def _national():
    """the unemployment path January 2019 to November 2026, per cent, as the bank's economists track it"""
    knots = [(0, 5.0), (14, 5.2), (16, 7.0), (18, 7.4), (24, 6.4), (30, 4.9), (36, 4.2), (42, 3.6), (48, 3.5),
             (54, 3.6), (60, 3.9), (66, 4.0), (72, 4.1), (78, 4.2), (84, 4.3), (94, 4.4)]
    x, y = zip(*knots)
    return np.interp(np.arange(95), x, y)


def labour(out):
    rng = np.random.default_rng([core.SEED, 7919, 41])
    base = _national()
    n = len(base)
    wb = Workbook()
    ws = wb.active
    ws.title = "Unemployment rate"
    ws["A1"] = "Regional labour market monitor: unemployment rate, per cent, trend"
    ws["A1"].font = TITLE
    ws["A2"] = "Monthly, January 2019 to November 2026. Regions of the bank's lending footprint. Economics."
    ws["A2"].font = BODY
    rows = []
    series = []
    for k, lv in enumerate(LEVEL):
        e = np.zeros(n)
        for i in range(1, n):
            e[i] = 0.82 * e[i - 1] + rng.normal(0, 0.11)
        series.append(np.round(base + lv * (0.8 + 0.4 * base / 5.0) + e, 1))
    months = np.arange(np.datetime64("2019-01"), np.datetime64("2019-01") + n)
    mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    for i, m in enumerate(months):
        y, mm = int(str(m)[:4]), int(str(m)[5:7])
        rows.append(["%s-%d" % (mon[mm - 1], y)] + [float(s[i]) for s in series])
    _table(ws, 4, ["Month"] + REGIONS, rows, [10] + [13] * len(REGIONS), [None] + ["0.0"] * len(REGIONS))
    ws.freeze_panes = "B5"
    ws2 = wb.create_sheet("Release calendar")
    ws2["A1"] = "Release calendar"
    ws2["A1"].font = HEAD
    cal = [["Release", "Reference month", "Published"],
           ["December update", "November 2026", "18 December 2026"],
           ["Next update", "December 2026", "22 January 2027"]]
    _table(ws2, 3, cal[0], cal[1:], [18, 18, 18])
    wb.properties.title = "Regional labour market monitor"
    wb.save(os.path.join(out, FILES["labour"]))


def write_all(out):
    carried(out)
    labour(out)
