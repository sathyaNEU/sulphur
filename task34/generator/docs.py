"""Kowhai Mutual Bank's documents and workbooks in target/, beside the exports pack.py writes:

  credit_risk_policy_CRP-07_allowance.pdf   the allowance policy: books, default, performing, the staging test
  official_cash_rate_and_base_rates.xlsx    treasury's rate history (the golden never reads it)
  branch_staffing_2026.xlsx                 branch staffing (the golden never reads it)

Each document says what a thing is, never how a figure is estimated. PDFs come from a word processor
(officepdf.build); workbooks pass through postprocess.normalize_ooxml in build.py.
"""
import datetime as dt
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
sys.dont_write_bytecode = True
import officepdf as O  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
P = WD.PEOPLE
UTC = dt.timezone.utc
# (file, creator, last saved by, created, modified)
OFFICE = [
    (F["rates"], "Treasury", "Treasury", "2019-02-14T01:12:00Z", "2026-12-11T03:40:52Z"),
    (F["staff"], "People and Culture", "People and Culture", "2025-12-08T20:31:00Z", "2026-12-01T21:05:13Z"),
]
# the filed sentences the design note's pinning list homes, held verbatim for checks.py and verify.py
LITERAL = {
    "test": "A book moves to lifetime measurement at a balance date when its twelve-month default rate for the "
            "calendar year that follows, weighted by the balances of its loans performing at the balance date, is "
            "more than one and a half times the approval rate of those loans, weighted the same way.",
    "approval": "The approval rate of a loan is the twelve-month default rate the credit scorecard gave its risk "
                "grade when the loan was approved, as held in the approval_rate_pct field of the loan register.",
    "default": "A loan is in default from the first month end at which it is 90 days or more past due, or from the "
               "month it is written off if that is earlier.",
    "performing": "A loan is performing at a balance date if it is on the books at that date and not in default; a "
                  "loan in arrears of less than 90 days is performing.",
    "rate": "A book's twelve-month default rate for a year is the share of the balance its performing loans owe at the "
            "balance date that is owed by loans reaching default during the year, each counted at the balance it owed "
            "on the balance date, whether or not it later cures. A loan repaid during the year, or reaching the end of "
            "its term, stops counting in the month it does so.",
    "estimate": "The default rate for the year ahead is the bank's best estimate from its own record, as close to "
                "what the year will bring as the record honestly supports.",
    "settings": "Interest rates, the trade-weighted exchange rate index and price indices are held where they stood "
                "at the balance date.",
    "moved": "A loan moved to a new loan number inside the bank (a restructure or product change) is the same loan; "
             "the register holds its former number.",
}
BOOKS = [
    ("ED", "Eastern district", "Personal and vehicle loans written at the Eastern district branches (Gisborne, "
     "Wairoa, Napier, Hastings, Waipukurau)"),
    ("ND", "Northern district", "Personal and vehicle loans written at the Northern district branches (Whangarei, "
     "Kerikeri, Kaitaia, Kaikohe, Dargaville, Mangawhai)"),
    ("TB", "Trade business", "Term loans to wholesale and trading businesses through the business centres"),
    ("AS", "Agri services", "Term loans to agricultural service and processing businesses through the agribusiness "
     "centres"),
    ("GR", "Green", "Solar, home battery and electric vehicle loans, written online and through installers since "
     "September 2025"),
    ("OP", "Online personal", "Personal loans written online since January 2025"),
]


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.6, leading=13.0, spaceAfter=5)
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


def policy(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    s = [
        Paragraph("KOWHAI MUTUAL BANK | CREDIT RISK POLICY", h2),
        Paragraph("CRP-07 Expected credit loss allowance: lending books and staging", h1),
        p("Version 4.2, approved by the Board Risk Committee on 24 November 2026 | Policy owner: " + P["cro"] +
          ", Chief Risk Officer | Committee chair: " + P["chair"]),
        Spacer(1, 4),
        Paragraph("1. Purpose and scope", h2),
        p("1.1 This policy sets how the bank measures the expected credit loss allowance on its personal and business "
          "lending and how each lending book is staged at a balance date. It applies to the six books in section 2. "
          "Home lending and overdrafts are measured under CRP-05 and are outside this policy."),
        p("1.2 The allowance is measured at 30 June and 31 December. The staging review at 31 December is prepared by "
          "Credit Analytics, reviewed by the Financial Controller (" + P["controller"] + ") and approved by the Board "
          "Risk Committee in its February meeting."),
        Paragraph("2. Lending books", h2),
        _grid([["Code", "Book", "Loans in the book"]] + [list(r) for r in BOOKS], [14, 36, 116], cell, hdr),
        Spacer(1, 4),
        p("2.1 A loan belongs to the book its register record names. Branch codes changed on 1 July 2024 when the "
          "regional boundaries were redrawn; the branch network list gives each branch's code before and after."),
        Paragraph("3. Definitions", h2),
        p("3.1 " + LITERAL["default"]),
        p("3.2 " + LITERAL["performing"]),
        p("3.3 " + LITERAL["approval"]),
        p("3.4 " + LITERAL["rate"]),
        p("3.5 " + LITERAL["moved"]),
        p("3.6 Balances are the scheduled balances on the loan-month ledger at the month end, in New Zealand dollars."),
        Paragraph("4. Staging", h2),
        p("4.1 Each book is measured either on twelve months of expected loss or on lifetime expected loss. A book on "
          "lifetime measurement carries the expected loss over the remaining life of every performing loan in it."),
        p("4.2 " + LITERAL["test"]),
        p("4.3 A book that does not meet the test in 4.2 is measured on twelve months of expected loss. The test is "
          "applied to each book separately and at each 31 December; a book may move in either direction."),
        p("4.4 " + LITERAL["estimate"] + " " + LITERAL["settings"]),
        p("4.5 The staging review states, for each book, the default rate for the year ahead in per cent of balance "
          "with the range of estimates the bank stands behind, the approval rate, one and a half times the approval "
          "rate, and whether the book moves."),
        Paragraph("5. Records", h2),
        p("5.1 The review rests on the bank's own records as its systems hold them, extracted after the December "
          "month end is closed, and on the published series the bank subscribes to."),
        Paragraph("6. Governance", h2),
        p("6.1 The Chief Risk Officer owns this policy and reviews it each year. Exceptions require the approval of the "
          "Board Risk Committee and are reported to the Board."),
        p("6.2 Changes from version 4.1: section 2 adds the Green book (first written in September 2025); section 3.5 "
          "is new."),
    ]
    O.build(os.path.join(out, F["policy"]), s, title="CRP-07 Expected credit loss allowance: lending books and staging",
            author=P["cro"], subject="Credit risk policy CRP-07, version 4.2",
            footer="Kowhai Mutual Bank | CRP-07 version 4.2", header=WD.ORG + " | Credit Risk Policy",
            created=dt.datetime(2026, 11, 25, 3, 26, 0, tzinfo=UTC),
            modified=dt.datetime(2026, 11, 24, 3, 52, 0, tzinfo=UTC))


TITLE = Font(name="Calibri", size=13, bold=True)
NOTE = Font(name="Calibri", size=9, italic=True, color="555555")
HEAD = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
FILL = PatternFill("solid", fgColor="2F5D50")


def _sheet(ws, title, sub, header, rows, widths, start=4, freeze_col=2):
    ws["A1"] = title
    ws["A1"].font = TITLE
    if sub:
        ws["A2"] = sub
        ws["A2"].font = NOTE
    for j, h in enumerate(header, 1):
        c = ws.cell(row=start, column=j, value=h)
        c.font, c.fill = HEAD, FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for i, r in enumerate(rows, start + 1):
        for j, v in enumerate(r, 1):
            ws.cell(row=i, column=j, value=v)
    for j, w in enumerate(widths):
        col = ws.cell(row=start, column=j + 1).column_letter
        ws.column_dimensions[col].width = w
    ws.freeze_panes = ws.cell(row=start + 1, column=freeze_col)


# the Reserve Bank's cash rate decisions and the bank's own base rates (effective dates)
OCR = [("2019-05-08", 1.50), ("2019-08-07", 1.00), ("2020-03-16", 0.25), ("2021-10-06", 0.50), ("2021-11-24", 0.75),
       ("2022-02-23", 1.00), ("2022-04-13", 1.50), ("2022-05-25", 2.00), ("2022-07-13", 2.50), ("2022-08-17", 3.00),
       ("2022-10-05", 3.50), ("2022-11-23", 4.25), ("2023-02-22", 4.75), ("2023-04-05", 5.25), ("2023-05-24", 5.50),
       ("2024-08-14", 5.25), ("2024-10-09", 4.75), ("2024-11-27", 4.25), ("2025-02-19", 3.75), ("2025-04-09", 3.50),
       ("2025-05-28", 3.25), ("2025-08-20", 3.00), ("2025-10-08", 2.50), ("2025-11-26", 2.25)]
BASE = [("2019-01-01", 5.69, 9.45), ("2019-05-13", 5.44, 9.20), ("2019-08-12", 4.99, 8.75), ("2020-03-20", 4.49, 8.25),
        ("2021-10-11", 4.79, 8.55), ("2022-02-28", 5.34, 9.10), ("2022-05-30", 6.14, 9.90), ("2022-08-22", 6.94, 10.70),
        ("2022-11-28", 7.84, 11.60), ("2023-02-27", 8.44, 12.20), ("2023-05-29", 8.84, 12.60),
        ("2024-08-19", 8.54, 12.30), ("2024-11-29", 7.94, 11.70), ("2025-02-24", 7.44, 11.20),
        ("2025-05-30", 7.04, 10.80), ("2025-08-25", 6.74, 10.50), ("2025-11-28", 6.14, 9.90)]


def rates(out):
    wb = Workbook()
    ws = wb.active
    ws.title = "OCR"
    _sheet(ws, "Official cash rate decisions", "Per cent. Effective dates.", ["Effective", "OCR, per cent"],
           [[dt.date.fromisoformat(d), v] for d, v in OCR], [14, 14])
    for r in range(5, 5 + len(OCR)):
        ws.cell(row=r, column=1).number_format = "dd mmm yyyy"
        ws.cell(row=r, column=2).number_format = "0.00"
    ws2 = wb.create_sheet("Base rates")
    _sheet(ws2, "Kowhai Mutual Bank base rates", "Per cent a year. Floating home loan rate and business overdraft "
           "base rate, effective dates.", ["Effective", "Floating home loan", "Business overdraft base"],
           [[dt.date.fromisoformat(d), h, b] for d, h, b in BASE], [14, 18, 22])
    for r in range(5, 5 + len(BASE)):
        ws2.cell(row=r, column=1).number_format = "dd mmm yyyy"
        for c in (2, 3):
            ws2.cell(row=r, column=c).number_format = "0.00"
    wb.save(os.path.join(out, F["rates"]))


def staffing(out):
    """Branch and centre staffing at November 2026 (texture: the golden never reads it)."""
    rs = np.random.default_rng(WD.TEX + 40)
    rows = []
    for k, (old, new, name, town, ta, reg, wt) in enumerate(WD.BRANCHES):
        lend = round(float(rs.uniform(1.0, 4.5)), 1)
        serv = round(float(rs.uniform(1.5, 6.0)), 1)
        mgr = WD.OTHERS[k % len(WD.OTHERS)] if k < len(WD.OTHERS) else ""
        rows.append([new, name, reg, mgr, lend, serv, round(lend + serv + 1.0, 1),
                     int(rs.integers(0, 3))])
    wb = Workbook()
    ws = wb.active
    ws.title = "Staffing"
    _sheet(ws, "Branch and centre staffing, 30 November 2026", "Full-time equivalents. Manager shown where appointed.",
           ["Branch code", "Branch", "Region", "Manager", "Lending FTE", "Service FTE", "Total FTE", "Vacancies"],
           rows, [12, 30, 18, 18, 12, 12, 11, 11], freeze_col=3)
    wb.save(os.path.join(out, F["staff"]))


def write_all(out):
    policy(out)
    rates(out)
    staffing(out)
