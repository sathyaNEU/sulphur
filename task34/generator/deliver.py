"""The golden deliverables the prompt asks for, every figure from generator/figures.json (results.py, core.py's
estimators on the cut pack):

  lifetime_staging_review_2026-12-31.xlsx   the decision and a chart of each book's 2027 rate and range against its
                                            line first; then the district books, the business books, the young
                                            books, the routes set aside and the definitions
  book_staging_2026-12-31.csv               one row per book for the year-end staging run

    python3 task34/generator/deliver.py      -> writes task34/golden/ and task34/task34_golden.zip
"""
import csv
import datetime as dt
import json
import os
import shutil
import sys

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.data_source import NumDataSource, NumRef
from openpyxl.chart.error_bar import ErrorBars
from openpyxl.chart.marker import Marker
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
sys.dont_write_bytecode = True
import postprocess  # noqa: E402
import world as WD  # noqa: E402

TASK = os.path.dirname(HERE)
GOLD = os.path.join(TASK, "golden")
XLSX_NAME = "lifetime_staging_review_2026-12-31.xlsx"
CSV_NAME = "book_staging_2026-12-31.csv"
ZIP_NAME = "task34_golden.zip"
FIG = json.load(open(os.path.join(HERE, "figures.json")))
ORDER = ["east", "north", "trade", "agri", "green", "online"]
BK = FIG["books"]
SAVED = ("2027-01-13T20:41:00Z", "2027-01-18T03:26:47Z")
STAMPS = {CSV_NAME: dt.datetime(2027, 1, 18, 3, 31, 12, tzinfo=dt.timezone.utc)}
HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
BODY = Font(name="Calibri", size=10)
BOLD = Font(name="Calibri", size=10, bold=True)
TITLE = Font(name="Calibri", size=13, bold=True)
NOTE = Font(name="Calibri", size=9, italic=True, color="595959")
FILL = PatternFill("solid", fgColor="24505A")
MOVE = PatternFill("solid", fgColor="F8D7C4")
STAY = PatternFill("solid", fgColor="DDEBDD")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
P2, P3, INT, P1 = "0.00", "0.000", "#,##0", "0.0"


def lst(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


MOVES = [BK[b]["name"] for b in ORDER if BK[b]["moves"]]
STAYS = [BK[b]["name"] for b in ORDER if not BK[b]["moves"]]
CALL = ("Move the %s books to lifetime measurement at 31 December 2026; the %s books stay on twelve months."
        % (lst(MOVES), lst(STAYS)))


def decision(b):
    return "move to lifetime" if BK[b]["moves"] else "stay on 12-month"


def write_csv():
    with open(os.path.join(GOLD, CSV_NAME), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(["book_code", "book", "default_rate_2027_pct", "range_low_pct", "range_high_pct",
                    "approval_rate_pct", "line_pct", "decision"])
        for b in ORDER:
            v = BK[b]
            w.writerow([v["code"], v["name"], "%.2f" % v["rate"], "%.2f" % v["band"][0], "%.2f" % v["band"][1],
                        "%.2f" % v["approval"], "%.2f" % v["line"], decision(b)])


def _hdr(ws, row, values, widths=None, height=40):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = height
    if widths:
        for j, w in enumerate(widths, 1):
            ws.column_dimensions[ws.cell(row=row, column=j).column_letter].width = w


def _row(ws, row, values, fmts=None, font=BODY, fill=None):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.border = font, BOX
        if fill is not None:
            c.fill = fill
        if fmts and j - 1 < len(fmts) and fmts[j - 1]:
            c.number_format = fmts[j - 1]


def _title(ws, title, sub=None, span="A1:J1"):
    ws["A1"] = title
    ws["A1"].font = TITLE
    if sub:
        ws["A2"] = sub
        ws["A2"].font = NOTE
        ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
        ws.merge_cells(span.replace("1", "2"))
        ws.row_dimensions[2].height = 30


def _note(ws, cell, text, span, height):
    ws[cell] = text
    ws[cell].font = NOTE
    ws[cell].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells(span)
    ws.row_dimensions[ws[cell].row].height = height


def sheet_decision(wb):
    ws = wb.active
    ws.title = "Staging 31 Dec 2026"
    ws["A1"] = CALL
    ws["A1"].font = TITLE
    ws["A2"] = ("CRP-07 4.2: a book moves to lifetime measurement when its 2027 twelve-month default rate, weighted by "
                "the balances of its loans performing at 31 December 2026, is more than one and a half times the "
                "approval rate of those loans, weighted the same way.")
    ws["A2"].font = NOTE
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A2:J2")
    ws.row_dimensions[2].height = 28
    _hdr(ws, 4, ["Book", "Code", "2027 default rate, %", "Range low, %", "Range high, %", "Approval rate, %",
                 "Line (1.5 x approval), %", "Rate over line", "Decision", "Performing loans",
                 "Performing balance, NZD m", "Range up", "Range down"],
         [20, 7, 12, 10, 10, 11, 13, 10, 17, 11, 13, 8, 8])
    for i, b in enumerate(ORDER, 5):
        v = BK[b]
        _row(ws, i, [v["name"], v["code"], round(v["rate"], 2), round(v["band"][0], 2), round(v["band"][1], 2),
                     round(v["approval"], 2), round(v["line"], 2), round(v["over_line"], 2), decision(b), v["loans"],
                     round(v["balance_m"], 1), round(v["band"][1], 2) - round(v["rate"], 2),
                     round(v["rate"], 2) - round(v["band"][0], 2)],
             [None, None, P2, P2, P2, P2, P2, P2, None, INT, P1, P2, P2], BODY, None)
        ws.cell(row=i, column=9).fill = MOVE if v["moves"] else STAY
        ws.cell(row=i, column=3).font = BOLD
    for col in ("L", "M"):
        ws.column_dimensions[col].hidden = True
    pn = FIG["panel"]
    _note(ws, "A12", "Each book's rate is its estimate for calendar 2027 of the share of the balance its performing "
                     "loans owe at 31 December 2026 that is owed by loans reaching default in 2027 (90 days past due or "
                     "written off, CRP-07 3.1), early repayment and maturity ending a loan's exposure (3.4). The range is "
                     "the spread of the defensible ways to estimate it, and never less than 3 per cent either side. "
                     "%s loans performing at the balance date, NZD %.1f million." % (
                         "{:,}".format(pn["performing loans"]), pn["performing balance NZD m"]), "A12:K12", 54)
    bar = BarChart()
    bar.type = "col"
    bar.title = "2027 default rate by book, with its range, against its line"
    bar.y_axis.title = "Per cent of performing balance"
    bar.y_axis.scaling.min = 0
    bar.y_axis.scaling.max = 6.5
    bar.y_axis.majorGridlines = None
    bar.y_axis.number_format = "0.0"
    bar.height, bar.width = 9.5, 20.0
    bar.add_data(Reference(ws, min_col=3, min_row=4, max_row=10), titles_from_data=True)
    bar.set_categories(Reference(ws, min_col=1, min_row=5, max_row=10))
    s = bar.series[0]
    s.graphicalProperties = GraphicalProperties(solidFill="5B8E99")
    s.errBars = ErrorBars(errDir="y", errBarType="both", errValType="cust",
                          plus=NumDataSource(numRef=NumRef(f="'%s'!$L$5:$L$10" % ws.title)),
                          minus=NumDataSource(numRef=NumRef(f="'%s'!$M$5:$M$10" % ws.title)))
    line = LineChart()
    line.add_data(Reference(ws, min_col=7, min_row=4, max_row=10), titles_from_data=True)
    ls = line.series[0]
    ls.marker = Marker(symbol="dash", size=18)
    ls.marker.graphicalProperties = GraphicalProperties(solidFill="B4432F", ln=LineProperties(solidFill="B4432F"))
    ls.graphicalProperties = GraphicalProperties(ln=LineProperties(noFill=True))
    bar += line
    ws.add_chart(bar, "A14")
    ws.freeze_panes = "A5"


def sheet_district(wb):
    ws = wb.create_sheet("District books")
    s1 = FIG["step 1"]
    _title(ws, "Eastern district: the February 2026 flood's excess is still building into 2027; Northern district's "
               "2023 flood has faded",
           "Observed defaults over the base hazard's expectation (book, grade, age and calendar year, fitted on every "
           "loan-month outside both floods), by months since each flood's first declaration. The Northern profile, "
           "smoothed over three months, scaled on the Eastern flood's eleven months, is carried through each Eastern "
           "loan's 2027 months; the Northern excess is fitted from its peak and carried a year.")
    _hdr(ws, 4, ["Months since the flood", "Northern district, observed over expected"], [22, 18])
    oe_e = s1["eastern oe by month"]
    r = 5
    for i, v in enumerate(s1["northern oe by quarter"]):
        _row(ws, r, ["%d to %d" % (3 * i, 3 * i + 2), round(v, 2)], [None, P2])
        r += 1
    for j, v in enumerate(oe_e):
        for col, val, fmt in ((5, j, "0"), (6, round(v, 2), P2)):
            c = ws.cell(row=5 + j, column=col, value=val)
            c.font, c.border, c.number_format = BODY, BOX, fmt
    for j, h in ((5, "Eastern district, month since the flood"), (6, "Observed over expected")):
        c = ws.cell(row=4, column=j, value=h)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.column_dimensions["E"].width = 22
    ws.column_dimensions["F"].width = 14
    r += 1
    _hdr(ws, r, ["Figure", "Value"], None, 20)
    rows = [("Northern, months 0 to 10", s1["northern oe 0 to 10"], P2),
            ("Northern, months 11 to 22", s1["northern oe 11 to 22"], P2),
            ("Northern, months 45 to 47", s1["northern oe 45 to 47"], P2),
            ("Eastern, months 0 to 10", s1["eastern oe 0 to 10"], P2),
            ("Eastern scale on the Northern profile", s1["scale"], P3),
            ("Northern excess half-life after its peak, months", s1["half-life"], P1),
            ("Eastern 2027 hazard multiplier, lowest month", s1["eastern 2027 multiplier lo"], P2),
            ("Eastern 2027 hazard multiplier, highest month", s1["eastern 2027 multiplier hi"], P2)]
    for k, (lab, v, f) in enumerate(rows, r + 1):
        _row(ws, k, [lab, round(v, 3 if f == P3 else 2 if f == P2 else 1)], [None, f])
    r = r + len(rows) + 2
    _hdr(ws, r, ["Book", "2027 default rate, %", "Range low, %", "Range high, %", "Line, %",
                 "Flood as a level shift, % (set aside)"], None, 30)
    for k, b in enumerate(("east", "north"), r + 1):
        v = BK[b]
        _row(ws, k, [v["name"], round(v["rate"], 2), round(v["band"][0], 2), round(v["band"][1], 2),
                     round(v["line"], 2), round(FIG["routes"]["flood as a level shift over all its months"][b], 2)],
             [None, P2, P2, P2, P2, P2])
    ws.freeze_panes = "A5"


def sheet_business(wb):
    ws = wb.create_sheet("Business books")
    s2 = FIG["step 2"]
    _title(ws, "Agri services: its exporters' defaults rise with the 2026 rise in the dollar; Trade business's "
               "importers offset its exporters",
           "Monthly default hazard on book, grade, age and calendar year with each borrower's net foreign-currency "
           "share (foreign-currency share of receipts less that of payments, last four quarters of the relationship "
           "summary) times the index's log move from eighteen to six months back; 2027 read with the index held at "
           "December 2026.")
    _hdr(ws, 4, ["Window of the index's move (months back)", "Log-likelihood against the best", "Admitted"],
         [30, 16, 10])
    lt = s2["lag test"]
    r = 5
    for k, (d, ok) in lt.items():
        lab = k.strip("()").replace(", ", " to ")
        lo, hi = lab.split(" to ")
        _row(ws, r, ["%s to %s" % (hi, lo), round(d, 1), "yes" if ok else "no"], [None, P1, None])
        r += 1
    r += 1
    _hdr(ws, r, ["Figure", "Value"], None, 20)
    sh = s2["shares"]
    rows = [("Response per unit of share times log move", round(s2["coefficient"], 2), P2),
            ("Importers over exporters, 2022 default rate, observed", round(s2["importer over exporter 2022 observed"],
                                                                            3), P3),
            ("Same, borrower-level fit", round(s2["importer over exporter 2022 golden fit"], 3), P3),
            ("Same, one sensitivity per book (set aside)", round(s2["importer over exporter 2022 book-level fit"], 3),
             P3),
            ("Trade business customers with a summary", sh["trade"]["customers"], INT),
            ("Agri services customers with a summary", sh["agri"]["customers"], INT),
            ("Trade business, balance-weighted net share of performing loans", round(sh["trade"]["perf_mean12"], 3),
             P3),
            ("Agri services, balance-weighted net share of performing loans", round(sh["agri"]["perf_mean12"], 3),
             P3)]
    for k, (lab, v, f) in enumerate(rows, r + 1):
        _row(ws, k, [lab, v], [None, f])
    r = r + len(rows) + 2
    _hdr(ws, r, ["Book", "2027 default rate, %", "Range low, %", "Range high, %", "Line, %",
                 "One sensitivity per book, % (set aside)"], None, 30)
    for k, b in enumerate(("trade", "agri"), r + 1):
        v = BK[b]
        _row(ws, k, [v["name"], round(v["rate"], 2), round(v["band"][0], 2), round(v["band"][1], 2),
                     round(v["line"], 2), round(FIG["routes"]["one sensitivity to the dollar per book"][b], 2)],
             [None, P2, P2, P2, P2, P2])
    ws.column_dimensions["A"].width = 58
    ws.freeze_panes = "A5"


def sheet_young(wb):
    ws = wb.create_sheet("Young books")
    s3 = FIG["step 3"]
    _title(ws, "Green and Online personal read at the ages their loans reach in 2027",
           "The base hazard's age curve (three-month age bins, every book's loan-months outside both floods), each "
           "young loan carried through its own 2027 ages with 2026's calendar conditions held.")
    _hdr(ws, 4, ["Age, months", "Hazard over the first three months"], [16, 18])
    for j, v in enumerate(s3["season"]):
        _row(ws, 5 + j, ["%d to %d" % (3 * j, 3 * j + 2), round(v, 2)], [None, P2])
    r = 5 + len(s3["season"]) + 1
    _hdr(ws, r, ["Book", "2027 default rate, %", "Range low, %", "Range high, %", "Line, %",
                 "Own 2026 rate, % (set aside)", "Youngest loan's age in January 2027", "Oldest loan's age in "
                 "December 2027"], [16, 12, 10, 10, 10, 14, 14, 14], 42)
    for k, b in enumerate(("green", "online"), r + 1):
        v = BK[b]
        lo, hi = s3["young ages 2027"][b]
        _row(ws, k, [v["name"], round(v["rate"], 2), round(v["band"][0], 2), round(v["band"][1], 2),
                     round(v["line"], 2), round(s3["own 2026"][b], 2), lo, hi], [None, P2, P2, P2, P2, P2, INT, INT])
    ws.freeze_panes = "A5"


def sheet_routes(wb):
    ws = wb.create_sheet("Routes set aside")
    _title(ws, "What each shortcut gives beside the review's estimates (2027 default rate, per cent)")
    keys = [("golden", "This review"),
            ("flood as a level shift over all its months", "Each flood a level shift over all its months"),
            ("flood held at its latest three months", "Each flood held at its latest three months"),
            ("floods left out", "Floods left out"),
            ("one sensitivity to the dollar per book", "One sensitivity to the dollar per book"),
            ("no exchange-rate term", "No exchange-rate term"),
            ("the book's own 2026 rate", "Each book's own 2026 rate"),
            ("one pooled hazard, 2026 held", "One pooled hazard, 2026 conditions held")]
    calls = {"golden": "golden", "flood as a level shift over all its months": "step 1 lost",
             "one sensitivity to the dollar per book": "step 2 lost",
             "the book's own 2026 rate": "the book's own 2026 rate",
             "one pooled hazard, 2026 held": "one pooled hazard, 2026 held"}
    _hdr(ws, 3, ["Route"] + [BK[b]["name"] for b in ORDER] + ["Books that move"],
         [42] + [12] * len(ORDER) + [44])
    r = 4
    for k, lab in keys:
        rr = FIG["routes"][k]
        moved = FIG["route calls"][calls[k]] if k in calls else None
        _row(ws, r, [lab] + [round(rr[b], 2) if b in rr else None for b in ORDER] +
             [lst(moved) if moved else ("none" if moved == [] else "")], [None] + [P2] * len(ORDER) + [None])
        r += 1
    _row(ws, r, ["Line (1.5 x approval rate)"] + [round(BK[b]["line"], 2) for b in ORDER] + [""],
         [None] + [P2] * len(ORDER) + [None], BOLD)
    for row in ws.iter_rows(min_row=4, max_row=r, max_col=len(ORDER) + 2):
        row[-1].alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "B4"


def sheet_definitions(wb):
    ws = wb.create_sheet("Definitions")
    _title(ws, "Definitions and conventions")
    pn = FIG["panel"]
    notes = [
        ("Staging test", "CRP-07 4.2: lifetime measurement when the 2027 rate is more than one and a half times the "
                         "approval rate, both weighted by the balances of the loans performing at the balance date."),
        ("Default", "CRP-07 3.1: from the first month end at 90 days or more past due, or the write-off month if "
                    "earlier."),
        ("Performing", "CRP-07 3.2: on the books at 31 December 2026 and not in default; arrears under 90 days are "
                       "performing."),
        ("Approval rate", "CRP-07 3.3: the register's approval_rate_pct for the loan's grade at approval."),
        ("2027 rate", "CRP-07 3.4: the share of the balance owed at 31 December 2026 by loans that reach default in "
                      "2027; a loan repaid or reaching its term stops counting in that month (early repayment at "
                      "%.2f per cent a month, the 2019 to 2026 rate)." % pn["early payout a month pct"]),
        ("Moved loans", "CRP-07 3.5: a loan moved to a new number is the same loan (%s in the register)."
         % "{:,}".format(pn["loans moved to a new number"])),
        ("Settings", "CRP-07 4.4: interest rates, the trade-weighted index and prices held at 31 December 2026; the "
                     "index at %.2f." % FIG["step 2"]["twi december 2026"]),
        ("Range", "The spread of the defensible estimates of each rate, never less than 3 per cent of it either side."),
        ("Records", "loan_month_ledger_2019_2026.csv (%s rows; %s reversal re-run rows set aside, the month-end row "
                    "kept), loan_register.csv, business_relationship_summary_quarterly.csv, "
                    "trade_weighted_index_2000_2026.csv, civil_defence_declarations_2019_2026.csv and "
                    "branch_network.csv; extracted 6 and 7 January 2027." % ("{:,}".format(pn["ledger rows"]),
                                                                          "{:,}".format(pn["re-run rows"]))),
        ("Rounding", "Rates, ranges, approval rates and lines to two decimals of a per cent; balances to NZD 0.1 "
                     "million."),
    ]
    _hdr(ws, 3, ["Item", "Definition"], [16, 112], 20)
    for k, (a, b) in enumerate(notes, 4):
        _row(ws, k, [a, b])
        ws.cell(row=k, column=2).alignment = Alignment(wrap_text=True, vertical="top")


def write_xlsx():
    wb = Workbook()
    sheet_decision(wb)
    sheet_district(wb)
    sheet_business(wb)
    sheet_young(wb)
    sheet_routes(wb)
    sheet_definitions(wb)
    p = os.path.join(GOLD, XLSX_NAME)
    wb.save(p)
    postprocess.normalize_ooxml(p, WD.PEOPLE["analyst"], WD.PEOPLE["analyst"], SAVED[0], SAVED[1], excel=True,
                                company=WD.ORG)


def main():
    if os.path.isdir(GOLD):
        shutil.rmtree(GOLD)
    os.makedirs(GOLD)
    write_csv()
    write_xlsx()
    postprocess.own_mtimes(GOLD, STAMPS)
    out = os.path.join(TASK, ZIP_NAME)
    if os.path.exists(out):
        os.remove(out)
    postprocess.zip_folder(GOLD, out, zone="Pacific/Auckland")
    print(open(os.path.join(GOLD, CSV_NAME)).read())


if __name__ == "__main__":
    main()
