"""Two working files that sit beside the records and answer other questions: the pricing grids of 2024 and 2025,
and the application scorecard's monitoring pack for the reference window (stability by quarter and rank ordering by
score decile on the servicing system's 12-month bad flag). Both are computed from the same arrays the records are
written from."""
import os

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

import render

FILES = {"pricing": render.FILES["pricing"], "monitoring": "scorecard_monitoring_2024_2025.xlsx"}
HEAD = Font(name="Calibri", bold=True, size=10)
BODY = Font(name="Calibri", size=10)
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


def pricing(out):
    wb = Workbook()
    load = [("Branch", 0.00), ("Online", -0.50), ("Broker", 1.00), ("Comparison site", -0.75),
            ("Motor dealer", 0.50), ("Retail partner", 1.50)]
    for k, (title, base, eff) in enumerate([("Grid Jan 2024", [25.99, 18.49, 12.99], "1 January 2024"),
                                            ("Grid Apr 2025", [25.99, 18.24, 12.74], "1 April 2025")]):
        ws = wb.active if k == 0 else wb.create_sheet()
        ws.title = title
        ws["A1"] = "Personal instalment loans: annual rate by score band and channel, effective " + eff
        ws["A1"].font = Font(name="Calibri", bold=True, size=12)
        ws["A2"] = "Pricing Committee grid. Rates in per cent, fixed for the term."
        ws["A2"].font = BODY
        rows = []
        for ch, l in load:
            rows.append([ch, round(base[0] + l, 2), round(base[1] + l, 2), round(base[2] + l, 2), l])
        r = _table(ws, 4, ["Channel", "Score 560 to 619", "Score 620 to 679", "Score 680 and over",
                           "Channel loading"], rows, [18, 16, 16, 18, 16], [None, "0.00", "0.00", "0.00", "+0.00;-0.00"])
        terms = [["Branch", "1,000 to 40,000", "12, 18, 24, 36, 48"], ["Online", "1,000 to 40,000", "12, 24, 36, 48, 60"],
                 ["Broker", "1,000 to 40,000", "24, 36, 48, 60"], ["Comparison site", "1,000 to 40,000",
                                                                   "12, 24, 36, 48, 60"],
                 ["Motor dealer", "1,000 to 40,000", "36, 48, 60"], ["Retail partner", "1,000 to 40,000",
                                                                     "12, 18, 24, 36"]]
        _table(ws, r, ["Channel", "Amount (CAD)", "Terms offered (months)"], terms)
        ws.column_dimensions["C"].width = 22
    wb.properties.title = "Pricing grids 2024 and 2025"
    wb.save(os.path.join(out, FILES["pricing"]))


def _quarter(d):
    y = d.astype("datetime64[Y]").astype(int) + 1970
    m = d.astype("datetime64[M]").astype(int) % 12
    return y, m // 3 + 1


def monitoring(out, P):
    W = P.W
    wb = Workbook()
    ws = wb.active
    ws.title = "Stability"
    ws["A1"] = "Application scorecard AS-6: population stability by quarter of application"
    ws["A1"].font = Font(name="Calibri", bold=True, size=12)
    ws["A2"] = "All first applications, six channels. Benchmark: 2024 Q1. PSI over ten score bands."
    ws["A2"].font = BODY
    edges = [-1e9, 520, 560, 590, 620, 650, 680, 710, 740, 770, 1e9]
    labels = ["under 520", "520 to 559", "560 to 589", "590 to 619", "620 to 649", "650 to 679", "680 to 709",
              "710 to 739", "740 to 769", "770 and over"]
    sc = P.score_floor
    d = P.recv.astype("datetime64[D]")
    y, q = _quarter(d)
    keys = sorted(set(zip(y.tolist(), q.tolist())))
    bins = np.digitize(sc, edges[1:-1])
    dist = {}
    for k in keys:
        m = (y == k[0]) & (q == k[1])
        dist[k] = np.bincount(bins[m], minlength=10) / m.sum()
    ref = dist[keys[0]]
    rows = []
    for j, lab in enumerate(labels):
        rows.append([lab] + [round(100 * float(dist[k][j]), 2) for k in keys])
    psi = []
    for k in keys:
        a = np.maximum(dist[k], 1e-6)
        psi.append(round(float(((a - ref) * np.log(a / ref)).sum()), 4))
    rows.append(["PSI against 2024 Q1"] + psi)
    hdr = ["Score band (per cent of applications)"] + ["%d Q%d" % k for k in keys]
    r = _table(ws, 4, hdr, rows, [34] + [10] * len(keys))
    ws.cell(row=r, column=1, value="2025 Q4 holds October and November 2025.").font = BODY

    ws = wb.create_sheet("Rank ordering")
    ws["A1"] = "Application scorecard AS-6: rank ordering on the 12-month bad flag, accounts booked 2024 and 2025"
    ws["A1"].font = Font(name="Calibri", bold=True, size=12)
    ws["A2"] = ("Bad: 90 or more days past due at the close of any of the first twelve loan months, or charged off, "
                "as the servicing system flags it. All booked standard loans.")
    ws["A2"].font = BODY
    bk = W["booked"]
    s = sc[bk]
    bad = W["bad"][bk]
    yr = P.bdate[bk].astype("datetime64[Y]").astype(int) + 1970
    qs = np.quantile(s, np.linspace(0, 1, 11))
    dec = np.clip(np.searchsorted(qs[1:-1], s, side="right"), 0, 9)
    rows = []
    for j in range(10):
        m = dec == j
        rows.append(["%d" % (j + 1), int(s[m].min()), int(s[m].max()), int(m.sum()), int(bad[m].sum()),
                     round(100 * float(bad[m].mean()), 2)])
    r = _table(ws, 4, ["Score decile", "Lowest score", "Highest score", "Accounts", "Bads", "Bad rate (per cent)"],
               rows, [14, 14, 14, 12, 10, 18], [None, None, None, "#,##0", "#,##0", "0.00"])

    def gini(score, y_):
        order = np.argsort(score, kind="stable")
        yb = y_[order].astype(float)
        cb = np.cumsum(yb) / yb.sum()
        cg = np.cumsum(1 - yb) / (1 - yb).sum()
        auc = float(np.trapezoid(cb, cg)) if hasattr(np, "trapezoid") else float(np.trapz(cb, cg))
        return round(2 * auc - 1, 4)
    rows = [[str(v), int((yr == v).sum()), int(bad[yr == v].sum()), gini(s[yr == v], bad[yr == v])]
            for v in (2024, 2025)]
    _table(ws, r, ["Booking year", "Accounts", "Bads", "Gini"], rows, None, [None, "#,##0", "#,##0", "0.0000"])
    wb.properties.title = "Scorecard AS-6 monitoring 2024 and 2025"
    wb.save(os.path.join(out, FILES["monitoring"]))


def write_all(out, P):
    pricing(out)
    monitoring(out, P)
