"""Larkspur Prairie Credit Union's documents and workbooks in target/, beside the exports pack.py writes:

  growth_framework_2027.pdf                the board's growth framework: the allowance rule and every term it uses
  board_minutes_extract_2026-12-09.pdf     the board's resolution on the 2027 allowance (size and timing)
  book_parameters_2027.xlsx                the filed loss severities, the risk-rating 2027 rates, the books' balances
  budget_2027_net_margins.xlsx             Finance's 2027 net margin per dollar of balance by book
  branch_staffing_2026.xlsx                branch staffing (the golden never reads it)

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
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table, TableStyle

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
    (F["params"], "Richard Porter", "Richard Porter", "2021-01-19T16:42:00Z", "2027-01-08T22:14:37Z"),
    (F["budget"], "Kevin Clark", "Kevin Clark", "2026-09-28T15:05:00Z", "2026-12-17T20:41:09Z"),
    (F["staff"], "People and Culture", "People and Culture", "2025-11-03T17:20:00Z", "2026-11-30T21:56:44Z"),
]
# the filed sentences the design note's pinning list homes, held verbatim for checks.py and verify.py
LITERAL = {
    "rule": "The 2027 growth allowance goes to the one lending book whose loans performing at 31 December 2026 are "
            "expected to earn the most during 2027, after expected credit losses, per dollar of the credit capital "
            "they need.",
    "return": "A book's return is its net margin per dollar of balance less its expected credit loss per dollar of "
              "balance, divided by its credit capital per dollar of balance. Expected credit loss per dollar is the "
              "book's 2027 default rate times its loss given default.",
    "pd27": "A book's 2027 default rate is the share of its loans performing at 31 December 2026 that reach default "
            "during calendar 2027, each loan counted once.",
    "default": "A loan is in default from the first month end at which it is 90 days or more past due, or from the "
               "date it is charged off if that is earlier.",
    "performing": "A loan is performing at a date if it is on the books at that date and not in default.",
    "lgd": "Loss given default is the loss per dollar of balance when a loan defaults, weighted by balance across the "
           "book's loans performing at 31 December 2026: the amount by which the loan's balance at that date exceeds "
           "what a sale of its security would fetch at market value at that date, net of the costs of sale, plus the "
           "workout cost, divided by the balance.",
    "costs": "The costs of sale are 6 per cent of value for commercial property and 5 per cent of value for "
             "farmland. The workout cost is 6 per cent of the balance on every defaulted loan.",
    "market": "Market value is the price the property would fetch in an arm's-length sale at 31 December 2026.",
    "filed": "For Residential mortgages, Personal loans and Vehicle and equipment, loss given default is the figure "
             "filed in the book parameters register.",
    "lr": "A book's long-run default rate is the number of defaults in its annual default record from 1990 to 2026 "
          "divided by the number of loan-years in the record, a loan-year being a loan performing at 1 January of "
          "a year.",
    "capital": "Credit capital per dollar of balance is the book's loss given default times the excess of the "
               "default rate a large pool of the book's loans would reach in its worst year in a thousand over the "
               "book's long-run default rate.",
    "factor": "The worst-year default rate is read in the one-factor convention: each borrower defaults when its "
              "asset value falls below a threshold set by the long-run default rate, and every borrower's asset "
              "value moves partly with one common factor. A book's asset correlation is the correlation of each "
              "borrower's asset value with that common factor, estimated from the book's own annual default record "
              "1990 to 2026.",
    "formula": "With N the standard normal distribution function, p the long-run default rate and r the asset "
               "correlation, the worst-year default rate is N((N^-1(p) + r^0.5 x N^-1(0.999)) / (1 - r)^0.5). No "
               "maturity adjustment is applied.",
    "pdfiled": "For Agriculture, Commercial real estate and Residential mortgages, the 2027 default rate is the "
               "rate the risk-rating system assigns to the book for 2027, as filed in the book parameters register.",
    "margin": "Net margin is Finance's budgeted 2027 net margin per dollar of balance, after funding costs, operating "
              "costs and the charge for interest-rate and operational risk capital, as filed in the 2027 budget.",
    "held": "Collateral values, interest rates and margins are taken as they stood at 31 December 2026.",
    "tight": "Each estimate is as tight as the credit union's own records can honestly support.",
}
BOOKS = [
    ("RES", "Residential mortgages", "First mortgages on owner-occupied homes, written at the branches and through "
     "the mortgage specialists"),
    ("PER", "Personal loans", "Unsecured instalment loans to members for consolidation, home improvement and "
     "personal purposes"),
    ("CRE", "Commercial real estate", "Term loans secured on office, retail and industrial property in "
     "Saskatchewan"),
    ("AGR", "Agriculture", "Term loans to farm operations secured on farmland"),
    ("VEH", "Vehicle and equipment", "Instalment loans for cars, light trucks, recreational vehicles and small "
     "equipment, written at the branches and through dealers (named Auto until 2022)"),
]


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=10.6, leading=15.0, spaceAfter=7)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=13.0, leading=16.2,
                        spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=11.4, leading=14.6,
                        spaceBefore=12, spaceAfter=4, keepWithNext=1)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=9.4, leading=12.2)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=9.4, leading=12.2)
    return body, h1, h2, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA0AB")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def framework(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    s = [
        Paragraph("LARKSPUR PRAIRIE CREDIT UNION | BOARD POLICY", h2),
        Paragraph("Growth Framework 2027: allocating the annual growth allowance among the lending books", h1),
        p("Policy BP-14, version 3.0. Approved by the Board of Directors on 18 November 2026. Policy owner: " +
          P["cro"] + ", Chief Risk Officer. Finance lead: " + P["cfo"] + ", Chief Financial Officer."),
        _grid([["Document control", ""],
               ["Policy", "BP-14 Growth Framework"],
               ["Version", "3.0, replacing version 2.1 of November 2025"],
               ["Approved", "Board of Directors, 18 November 2026, on the recommendation of the Risk Committee"],
               ["Applies to", "The 2027 growth allowance and each later allowance until replaced"],
               ["Next review", "November 2027"],
               ["Classification", "Internal"]], [40, 126], cell, hdr),
        Spacer(1, 4),
        Paragraph("1. Purpose", h2),
        p("1.1 Each year the Board sets a growth allowance: lending capacity above the plan that the credit union can "
          "support from retained earnings without drawing down the capital buffer set in the Capital Plan. The "
          "allowance is given to one lending book, so that the additional lending goes where the credit union's "
          "capital earns most."),
        p("1.2 This framework sets the rule that chooses the book and defines every term the rule uses. It does not "
          "set the size of the allowance, which the Board resolves each December."),
        p("1.3 The credit union serves members across southern and central Saskatchewan from seventeen branches and a "
          "member contact centre. Its lending is spread across consumer, residential, commercial and agricultural "
          "books whose margins, losses and capital needs differ widely, so the Board asked in 2023 for one rule, "
          "stated in advance, that compares them on the same footing."),
        p("1.4 The rule compares what each book's existing loans are expected to earn in the coming year against the "
          "capital they tie up. It is applied to the loans on the books at the balance date because those are the "
          "loans whose performance the credit union can measure; the allowance itself is new lending written on the "
          "same terms."),
        Paragraph("2. Scope", h2),
        p("2.1 The framework covers the five lending books below. Credit cards, overdrafts and lines of credit, and "
          "the lending of the credit union's insurance subsidiary are outside it."),
        _grid([["Code", "Book", "Loans in the book"]] + [list(r) for r in BOOKS], [14, 40, 112], cell, hdr),
        Spacer(1, 4),
        p("2.2 A loan belongs to the book its servicing system records. A loan moved between books keeps its history "
          "in the book it was in on the date of each record."),
        Paragraph("3. The allowance rule", h2),
        p("3.1 " + LITERAL["rule"]),
        p("3.2 " + LITERAL["return"]),
        p("3.3 The book with the highest return receives the whole allowance."),
        p("3.4 The return is a forward measure of the loans on the books at the balance date. It is not a measure of "
          "new lending, and it does not include fee income, deposit relationships or the allowance's own growth."),
        Paragraph("4. Definitions", h2),
        p("4.1 " + LITERAL["performing"]),
        p("4.2 " + LITERAL["default"]),
        p("4.3 " + LITERAL["pd27"] + " " + LITERAL["pdfiled"]),
        p("4.4 " + LITERAL["lgd"]),
        p("4.5 " + LITERAL["costs"]),
        p("4.6 " + LITERAL["market"]),
        p("4.7 " + LITERAL["filed"]),
        p("4.8 " + LITERAL["lr"]),
        p("4.9 " + LITERAL["capital"]),
        p("4.10 " + LITERAL["factor"]),
        p("4.11 " + LITERAL["formula"]),
        p("4.12 " + LITERAL["margin"]),
        p("4.13 Balances are the principal outstanding at the balance date in Canadian dollars, as the servicing "
          "systems hold them."),
        Paragraph("5. Credit capital and the Capital Plan", h2),
        p("5.1 Credit capital in this framework is the credit union's internal measure of the capital a book's loans "
          "need against credit losses beyond those expected. It is used to compare the books with one another and "
          "for nothing else: it is not the regulatory capital requirement, and it is not the allowance for credit "
          "losses in the financial statements."),
        p("5.2 The capital buffer that limits the size of the allowance is set in the Capital Plan on the regulatory "
          "measure. The Board's December resolution turns the room above the buffer into lending capacity; this "
          "framework decides only where that capacity goes."),
        p("5.3 Expected credit losses are charged against the margin in the return, so credit capital covers only the "
          "losses beyond them. Interest-rate and operational risk are covered by the charge inside the net margin and "
          "are not part of credit capital."),
        Paragraph("6. Estimation standard", h2),
        p("6.1 " + LITERAL["tight"] + " Where the records support more than one estimate of a quantity, the paper "
          "uses the one the records support most tightly and says why."),
        p("6.2 " + LITERAL["held"]),
        p("6.3 The paper uses the credit union's own records as its systems hold them, extracted after the December "
          "month end is closed, and the published property series the credit union subscribes to. Records are not "
          "adjusted by hand; corrections are made in the source system and re-extracted."),
        p("6.4 Figures in the paper are stated per dollar of balance unless the paper says otherwise. Default rates, "
          "loss given default and asset correlations are stated in per cent."),
        p("6.5 An estimate is made once, for the paper, from the records as extracted. Where a later extract or a "
          "revised published series would change a figure, the change is reported to the Risk Committee and the "
          "allocation stands unless the Board decides otherwise."),
        Paragraph("7. The decision paper", h2),
        p("7.1 The Chief Risk Officer presents the decision paper to the Board at its February meeting. The paper "
          "names the book that receives the allowance and states, for each book, the return and the inputs behind "
          "it: the net margin, the 2027 default rate, the loss given default, the long-run default rate, the asset "
          "correlation and the credit capital per dollar."),
        p("7.2 The paper is accompanied by the workbook behind it and by a file of one row per book for the planning "
          "system, which loads the allowance into the 2027 lending plan."),
        p("7.3 For each estimate the paper names the records it rests on and the period they cover."),
        p("7.4 Internal Audit reviews the paper's figures against the records before the February meeting."),
        Paragraph("8. Use of the allowance during the year", h2),
        p("8.1 Lending under the allowance follows the receiving book's credit policy, delegated limits and pricing. "
          "No exception to the credit policy is made because a loan is written under the allowance."),
        p("8.2 Finance reports the allowance's drawdown each month to the Asset Liability Committee and each quarter "
          "to the Risk Committee, beside the book's arrears and the pipeline of approved loans not yet advanced."),
        p("8.3 Any part of the allowance not lent by 31 December of the year lapses. It is not carried into the "
          "next year and it is not moved to another book during the year."),
        p("8.4 If the receiving book's arrears or losses during the year run well above what the paper expected, "
          "the Chief Risk Officer may ask the Board to pause further lending under the allowance."),
        Paragraph("9. Roles", h2),
        _grid([["Role", "Holder", "Responsibility under this framework"],
               ["Policy owner", P["cro"] + ", Chief Risk Officer", "The decision paper; the estimates of default "
                "rates, loss given default and asset correlation"],
               ["Finance lead", P["cfo"] + ", Chief Financial Officer", "The 2027 budget and its net margins; the "
                "balances at the balance date"],
               ["Credit analytics", P["analytics"] + ", Manager, Credit Analytics", "The records: the December "
                "snapshots, the collateral tape, the default record and the book parameters register"],
               ["Commercial and agricultural lending", P["lending"] + ", Vice-President, Commercial Lending",
                "Appraisals and desk reviews of commercial and farm security"],
               ["Approval", "Board of Directors (chair " + P["chair"] + ")", "Approves the framework and the "
                "allocation"]], [38, 50, 78], cell, hdr),
        Spacer(1, 4),
        Paragraph("10. Governance and review", h2),
        p("10.1 The Chief Risk Officer reviews this framework each year and brings any change to the Board's Risk "
          "Committee before the Board approves it. Exceptions require a Board resolution."),
        p("10.2 Changes from version 2.1 (approved November 2025): the Vehicle and equipment book's name follows the "
          "2022 product review throughout; 4.10 and 4.11 now state the one-factor convention in full; 4.8 now counts "
          "loan-years from 1990, when the annual default record begins; the costs of sale in 4.5 were reviewed "
          "against the credit union's recent sales and are unchanged."),
        p("10.3 Internal Audit reviews compliance with this framework every second year and reports to the Audit "
          "Committee."),
        PageBreak(),
        Paragraph("Annex A. Timetable for the 2027 allowance", h2),
        _grid([["Date", "Step"],
               ["9 December 2026", "Board resolves the size of the 2027 allowance"],
               ["31 December 2026", "Balance date"],
               ["Early January 2027", "Month-end close; the servicing systems' December extracts"],
               ["January 2027", "Credit Analytics prepares the estimates; Finance confirms the net margins"],
               ["Early February 2027", "Internal Audit review"],
               ["February 2027 Board meeting", "Decision paper; the Board allocates the allowance"],
               ["March 2027", "The planning system loads the allowance into the 2027 lending plan"]],
              [48, 118], cell, hdr),
        Spacer(1, 6),
        Paragraph("Annex B. Glossary", h2),
        _grid([["Term", "Meaning in this framework"],
               ["Balance date", "31 December 2026"],
               ["Book", "One of the five lending books in section 2"],
               ["Net margin", "Section 4.12"],
               ["2027 default rate", "Section 4.3"],
               ["Loss given default", "Sections 4.4 to 4.7"],
               ["Long-run default rate", "Section 4.8"],
               ["Asset correlation", "Section 4.10"],
               ["Credit capital", "Sections 4.9 to 4.11"],
               ["Return", "Section 3.2"],
               ["Appraisal", "A full valuation of a property by an accredited appraiser, with its date and value"],
               ["Desk review", "A review of a property's file without a site visit; it confirms or questions the "
                "last appraisal and records no new value"],
               ["Allowance", "Lending capacity above the plan resolved by the Board for one year"],
               ["Capital Plan", "The Board's plan for the credit union's capital, its target range and buffer"]],
              [40, 126], cell, hdr),
        PageBreak(),
        Paragraph("Annex C. The decision paper's table by book", h2),
        p("The paper sets out one row per book in the order of section 2, with the figures below. Each is stated as "
          "section 6.4 sets out."),
        _grid([["Column", "Meaning"],
               ["Book", "Code and name as in section 2"],
               ["Net margin", "Section 4.12, per cent of balance a year"],
               ["2027 default rate", "Section 4.3, per cent of loans"],
               ["Loss given default", "Sections 4.4 to 4.7, per cent of balance"],
               ["Expected credit loss", "Section 3.2, per cent of balance"],
               ["Long-run default rate", "Section 4.8, per cent"],
               ["Asset correlation", "Section 4.10, per cent"],
               ["Credit capital", "Sections 4.9 to 4.11, per cent of balance"],
               ["Return", "Section 3.2"],
               ["Receives the allowance", "Yes for one book, no for the others"]], [44, 122], cell, hdr),
    ]
    O.build(os.path.join(out, F["framework"]), s,
            title="Growth Framework 2027: allocating the annual growth allowance among the lending books",
            author=P["cro"], subject="Board policy BP-14, version 3.0",
            footer="Larkspur Prairie Credit Union | BP-14 Growth Framework, version 3.0",
            header=WD.ORG + " | Board Policy", page_of=True,
            created=dt.datetime(2026, 11, 19, 15, 26, 0, tzinfo=UTC),
            modified=dt.datetime(2026, 11, 19, 16, 3, 0, tzinfo=UTC))


def minute(out, allowance_m):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    s = [
        Paragraph("LARKSPUR PRAIRIE CREDIT UNION", h2),
        Paragraph("Extract from the minutes of the meeting of the Board of Directors, 9 December 2026", h1),
        p("Held at the Regina office, Victoria Avenue, and by video link. Present: " + P["chair"] + " (chair), " +
          P["director"] + ", " + P["director2"] + " and six other directors. In attendance: " + P["ceo"] +
          " (Chief Executive Officer), " + P["cfo"] + " (Chief Financial Officer), " + P["cro"] +
          " (Chief Risk Officer). Secretary: " + P["secretary"] + "."),
        Spacer(1, 4),
        Paragraph("Item 7. 2027 growth allowance", h2),
        p("7.1 The Chief Financial Officer presented the 2027 Capital Plan update. Retained earnings for 2026 are "
          "expected to exceed plan, and the capital ratio at 31 December 2026 is expected to stand above the "
          "Board's target range."),
        p("7.2 The Board resolved that the growth allowance for 2027 be CAD %d million of lending above the 2027 "
          "plan, to be allocated under the Growth Framework (BP-14, version 3.0) at the February 2027 meeting on the "
          "recommendation of the Chief Risk Officer." % allowance_m),
        p("7.3 The Board noted that the allowance is drawn during 2027 and that any amount not lent by 31 December "
          "2027 lapses."),
        p("7.4 The Chief Risk Officer will present the decision paper, the workbook behind it and the planning file "
          "in the February meeting papers."),
        Spacer(1, 6),
        p("Certified a true extract. " + P["secretary"] + ", Corporate Secretary, 12 December 2026."),
    ]
    O.build(os.path.join(out, F["minute"]), s, title="Board minutes extract, 9 December 2026, item 7",
            author=P["secretary"], subject="2027 growth allowance",
            footer="Larkspur Prairie Credit Union | Board of Directors | Extract", header=WD.ORG,
            created=dt.datetime(2026, 12, 12, 17, 48, 0, tzinfo=UTC),
            modified=dt.datetime(2026, 12, 12, 17, 55, 0, tzinfo=UTC))


TITLE = Font(name="Calibri", size=13, bold=True)
NOTE = Font(name="Calibri", size=9, italic=True, color="555555")
HEAD = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
FILL = PatternFill("solid", fgColor="35556B")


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


def params(out, totals):
    """The book parameters register: the filed loss given default, the risk-rating 2027 rates, the balances."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Loss given default"
    rows = []
    for b in WD.ORDER:
        if b in WD.LGD_FILED:
            rows.append([b, WD.BOOK_NAME[b], WD.LGD_FILED[b] * 100, "Filed", "2026-10-21",
                         "Workout study 2016 to 2025, Credit Analytics"])
        else:
            rows.append([b, WD.BOOK_NAME[b], None, "Collateral", "", "Per Growth Framework 4.4 to 4.6, from the "
                         "collateral tape"])
    _sheet(ws, "Loss given default by book", "Per cent of balance at default. Filed figures are reviewed each "
           "October.", ["Code", "Book", "Loss given default, %", "Basis", "Reviewed", "Source"], rows,
           [8, 26, 20, 12, 12, 52])
    for r in range(5, 5 + len(rows)):
        ws.cell(row=r, column=3).number_format = "0.0"
    ws2 = wb.create_sheet("Risk-rating 2027")
    rows2 = []
    for b in WD.ORDER:
        if b in WD.PD_FILED:
            rows2.append([b, WD.BOOK_NAME[b], WD.PD_FILED[b] * 100, "Risk-rating system, December 2026 run",
                          "2027-01-06"])
    _sheet(ws2, "2027 default rate assigned by the risk-rating system", "Per cent of loans performing at 31 "
           "December 2026. Commercial, agricultural and residential books only.",
           ["Code", "Book", "2027 default rate, %", "Source", "Run date"], rows2, [8, 26, 20, 38, 12])
    for r in range(5, 5 + len(rows2)):
        ws2.cell(row=r, column=3).number_format = "0.00"
    ws3 = wb.create_sheet("Balances")
    rows3 = [[b, WD.BOOK_NAME[b], totals[b][0], round(totals[b][1], 2)] for b in WD.ORDER]
    _sheet(ws3, "Performing loans and balances at 31 December 2026", "Balances in Canadian dollars, principal "
           "outstanding.", ["Code", "Book", "Performing loans", "Balance, CAD"], rows3, [8, 26, 18, 20])
    for r in range(5, 5 + len(rows3)):
        ws3.cell(row=r, column=3).number_format = "#,##0"
        ws3.cell(row=r, column=4).number_format = "#,##0.00"
    wb.save(os.path.join(out, F["params"]))


# Finance's 2027 assumptions by book (per cent a year of the balance): funding and operating cost, and the charge for
# interest-rate and operational risk capital about the level each book carries; the gross yield is the book's
# budgeted yield to two decimals, and the charge is what the budget leaves between it and the net margin
FUND = {"RES": 3.40, "PER": 3.30, "CRE": 3.60, "AGR": 3.55, "VEH": 3.35}
OPEX = {"RES": 0.88, "PER": 2.40, "CRE": 1.05, "AGR": 0.98, "VEH": 1.95}
CHARGE = {"RES": 0.37, "PER": 0.53, "CRE": 0.39, "AGR": 0.34, "VEH": 0.44}


def forecast_2026(totals):
    """Finance's year-end forecast of each book's balance, made for the budget in early December (to the thousand,
    off the actual close by the month's runoff and drawdowns it could not see)."""
    rs = np.random.default_rng(WD.TEX + 61)
    return {b: round(totals[b][1] * (1 + float(rs.normal(0, 0.006))), -3) for b in WD.ORDER}


def budget(out, totals, margin):
    fc = forecast_2026(totals)
    wb = Workbook()
    ws = wb.active
    ws.title = "Net margin 2027"
    rows = []
    for b in WD.ORDER:
        net = round(margin[b] * 100, 4)
        yld = round(net + FUND[b] + OPEX[b] + CHARGE[b], 2)
        charge = round(yld - FUND[b] - OPEX[b] - net, 4)
        assert abs(charge - CHARGE[b]) <= 0.0051 and abs(yld - FUND[b] - OPEX[b] - charge - net) < 1e-9, (b, charge)
        rows.append([b, WD.BOOK_NAME[b], yld, FUND[b], OPEX[b], charge, net, fc[b]])
    _sheet(ws, "2027 budget: net margin per dollar of balance by book", "Per cent a year of the balance. The charge "
           "covers interest-rate and operational risk capital. Approved with the 2027 budget, 16 December 2026.",
           ["Code", "Book", "Gross yield, %", "Funding cost, %", "Operating cost, %", "Risk capital charge, %",
            "Net margin, %", "Forecast balance at 31 Dec 2026, CAD"], rows, [8, 26, 14, 14, 16, 20, 14, 30])
    for r in range(5, 5 + len(rows)):
        for c in range(3, 8):
            ws.cell(row=r, column=c).number_format = "0.0000"
        ws.cell(row=r, column=8).number_format = "#,##0"
    ws2 = wb.create_sheet("Plan balances")
    rs = np.random.default_rng(WD.TEX + 60)
    rows2 = []
    for b in WD.ORDER:
        g = {"RES": 0.031, "PER": 0.018, "CRE": 0.027, "AGR": 0.024, "VEH": 0.022}[b] + float(rs.normal(0, 0.002))
        rows2.append([b, WD.BOOK_NAME[b], fc[b], round(fc[b] * (1 + g), -3)])
    _sheet(ws2, "2027 plan: closing balances before any growth allowance", "Canadian dollars. The 2026 close is "
           "Finance's December forecast.",
           ["Code", "Book", "Forecast balance at 31 Dec 2026", "Plan balance at 31 Dec 2027"], rows2, [8, 26, 30, 26])
    for r in range(5, 5 + len(rows2)):
        ws2.cell(row=r, column=3).number_format = "#,##0"
        ws2.cell(row=r, column=4).number_format = "#,##0"
    wb.save(os.path.join(out, F["budget"]))


def staffing(out):
    """Branch staffing at 30 November 2026 (texture: the golden never reads it)."""
    rs = np.random.default_rng(WD.TEX + 70)
    rows = []
    for code, name, town in WD.BRANCHES:
        lend = round(float(rs.uniform(1.0, 5.5)), 1)
        serv = round(float(rs.uniform(2.0, 9.0)), 1)
        rows.append([code, name, town, lend, serv, round(lend + serv + 1.0, 1), int(rs.integers(0, 3))])
    wb = Workbook()
    ws = wb.active
    ws.title = "Staffing"
    _sheet(ws, "Branch staffing, 30 November 2026", "Full-time equivalents, including the branch manager.",
           ["Branch", "Name", "Community", "Lending FTE", "Member service FTE", "Total FTE", "Open vacancies"],
           rows, [9, 30, 18, 12, 18, 11, 14], freeze_col=3)
    wb.save(os.path.join(out, F["staff"]))


def write_all(out, totals, margin, allowance_m=85):
    framework(out)
    minute(out, allowance_m)
    params(out, totals)
    budget(out, totals, margin)
    staffing(out)
