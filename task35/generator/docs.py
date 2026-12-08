"""Pellbrook's documents and workbooks in target/, beside the exports pack.py writes:

  refund_policy_2026.pdf                       Loss Prevention's refunds and exchanges policy (issue 4, 2026)
  special_order_open_deposits_month_end.xlsx   Finance's month-end open deposits by home studio
  exception_list_2026.xlsx                     Loss Prevention's year-end no-receipt refund exception list

Each document says what a thing is, never how a figure is estimated. The PDF is exported by a word processor
(officepdf.build); both workbooks pass through postprocess.normalize_ooxml in build.py.
"""
import datetime as dt
import os
import sys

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
import core as C  # noqa: E402
import officepdf as O  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
ORG = WD.ORG
PEOPLE = WD.PEOPLE
GMT = dt.timezone.utc
# (file, creator, last saved by, created, modified)
OFFICE = [
    (F["open"], "Pellbrook Finance", PEOPLE["fin"], "2024-01-09T10:12:00Z", "2027-01-06T16:41:23Z"),
    (F["exceptions"], "Loss Prevention", "Loss Prevention", "2027-01-05T09:20:00Z", "2027-01-07T11:08:52Z"),
]
# the filed sentences the design note's pinning list homes, held verbatim for checks.py and verify.py
LITERAL = {
    "nr": "A no-receipt refund is permitted in three cases only: (a) for a web order handed back in a store; (b) as "
          "the refund half of an exchange; (c) to pay back the deposit on a special order cancelled before "
          "collection.",
    "exchange": "An exchange is a refund and a replacement purchase made by the same customer in one visit at one "
                "till.",
    "deposit": "A special order may be cancelled at any time before collection, and the deposit is then paid back "
               "in full as a no-receipt refund at the store's service desk till; no cancellation charge applies.",
    "review": "A store is named for a covert refund review in the following year when its no-receipt refunds "
              "in a calendar year, other than those permitted under 3.2, come to more than 30,000 pounds in value.",
    "open": "Open deposits: deposits held on special orders not yet collected or cancelled, at close of business on "
            "the last day of the month, in pounds.",
}


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.4, leading=12.8, spaceAfter=5)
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
        Paragraph(ORG.upper() + " | LOSS PREVENTION", h2),
        Paragraph("Refunds and Exchanges Policy", h1),
        p("Policy LP-07, issue 4, in force from 1 January 2026 | Owner: " + PEOPLE["lp"] + ", Head of Loss "
          "Prevention | Approved by " + PEOPLE["fin"] + ", Finance Director, 11 December 2025"),
        Spacer(1, 4),
        Paragraph("1. Purpose and scope", h2),
        p("1.1 This policy governs every refund and exchange made at a Pellbrook store till. It applies in all of "
          "our stores and to every colleague who operates a till, including colleagues on the service desk."),
        p("1.2 It replaces issue 3 (January 2024). The changes are the special-order clause in section 6 and the "
          "covert review threshold in section 8."),
        Paragraph("2. Refunds with proof of purchase", h2),
        p("2.1 Goods bought in a Pellbrook store may be returned within 28 days with the till receipt, and are "
          "refunded to the tender used. The operator scans or keys the receipt number."),
        p("2.2 Goods bought in a store and returned without a receipt are not refunded. The customer may be offered "
          "an exchange (section 5)."),
        Paragraph("3. No-receipt refunds", h2),
        p("3.1 A no-receipt refund is a refund keyed at a store till without a receipt number."),
        p("3.2 " + LITERAL["nr"]),
        p("3.3 Any other no-receipt refund is outside this policy. A no-receipt refund may be paid in cash, to "
          "store credit or to a card presented by the customer."),
        _grid([["Case", "Section", "Paid at"],
               ["Web order handed back in a store", "4", "any till"],
               ["Refund half of an exchange", "5", "the till where the replacement is bought"],
               ["Deposit on a cancelled special order", "6", "the service desk till"]], [62, 20, 70], cell, hdr),
        Spacer(1, 4),
        Paragraph("4. Web orders", h2),
        p("4.1 A web order may be returned by post to the distribution centre or handed back at any store, within "
          "28 days of delivery."),
        p("4.2 A web order handed back in a store is refunded at the till as a no-receipt refund, to the value of "
          "the lines handed back. The goods go back to the distribution centre with the store's next delivery."),
        Paragraph("5. Exchanges", h2),
        p("5.1 " + LITERAL["exchange"] + " The refund and the purchase are two transactions at that till."),
        p("5.2 The replacement need not be the same item. Where it costs more the customer pays the difference; "
          "where it costs less the difference is refunded to store credit."),
        Paragraph("6. Special orders", h2),
        p("6.1 Sofas, chairs and made-to-measure curtains and blinds ordered through a home studio are special "
          "orders. A deposit of 30 per cent of the order value is taken when the order is placed, and set against "
          "the price when the customer collects."),
        p("6.2 " + LITERAL["deposit"]),
        p("6.3 Home studios record each deposit taken and each deposit used at collection in the special-order system. Finance "
          "reports each studio's open deposits at every month end."),
        Paragraph("7. Keying refunds", h2),
        p("7.1 The operator keys a reason code for every refund line. A line keyed in error is voided and keyed "
          "again; the voided line stays on the refund log with its status."),
        p("7.2 Training mode is used only by colleagues in training. Training-mode lines post to the refund log and "
          "move no money."),
        p("7.3 A no-receipt refund of more than 250 pounds needs a manager's authorisation at the till."),
        Paragraph("8. Exception reporting and covert review", h2),
        p("8.1 Loss Prevention monitors refund activity at every store each month and publishes a year-end exception "
          "list of the stores whose refunds it will look at further."),
        p("8.2 " + LITERAL["review"]),
        p("8.3 A covert refund review is commissioned by the Head of Loss Prevention and is not disclosed to the "
          "store. Store managers are not told that their store is on the exception list."),
        Paragraph("9. Records", h2),
        p("9.1 Refund records, special-order records and the distribution centre's returns records are kept for six "
          "years."),
    ]
    O.build(os.path.join(out, F["policy"]), s, title="LP-07 Refunds and Exchanges Policy", author=PEOPLE["lp"],
            subject="Refunds, exchanges, no-receipt refunds and covert review",
            footer="LP-07 issue 4 | Pellbrook Loss Prevention",
            created=dt.datetime(2025, 12, 11, 14, 2, 0, tzinfo=GMT),
            modified=dt.datetime(2025, 12, 11, 16, 37, 0, tzinfo=GMT), header=ORG + " | LP-07 Refunds and Exchanges")


HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
FILL = PatternFill("solid", fgColor="1F4E79")
TITLE = Font(name="Calibri", bold=True, size=12)
NOTE = Font(name="Calibri", italic=True, size=9, color="595959")


def _sheet(ws, title, sub, header, rows, widths, start=4):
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
    ws.freeze_panes = ws.cell(row=start + 1, column=2)


def open_deposits(out):
    W = WD.world()
    L = W["ledger"]
    info = WD.stores()
    studios = sorted(L["studios"])
    mes = sorted(L["balance"][studios[0]])
    rows = [[me] + [round(L["balance"][st][me], 2) for st in studios] for me in mes]
    wb = Workbook()
    ws = wb.active
    ws.title = "Open deposits"
    _sheet(ws, "Special orders: open deposits at month end by home studio", LITERAL["open"],
           ["Month end"] + [info[st]["branch"] for st in studios], rows, [12] + [10] * len(studios))
    for row in ws.iter_rows(min_row=5, min_col=1, max_col=1):
        for c in row:
            c.number_format = "dd/mm/yyyy"
    for row in ws.iter_rows(min_row=5, min_col=2, max_col=1 + len(studios)):
        for c in row:
            c.number_format = "#,##0.00"
    wb.save(os.path.join(out, F["open"]))


def exceptions(out):
    info = WD.stores()
    rows = [[s, info[s]["town"], info[s]["area"], info[s]["format"]] for s in C.MEMBERS]
    wb = Workbook()
    ws = wb.active
    ws.title = "Exception list"
    _sheet(ws, "Year-end no-receipt refund exception list 2026",
           "Loss Prevention, issued 7 January 2027. Restricted: not to be shared with store teams.",
           ["Store", "Town", "Area", "Format"], rows, [9, 18, 12, 16])
    wb.save(os.path.join(out, F["exceptions"]))


def write_all(out):
    policy(out)
    open_deposits(out)
    exceptions(out)
