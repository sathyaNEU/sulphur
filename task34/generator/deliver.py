"""The golden deliverables the prompt asks for, every figure from generator/figures.json:

  growth_allowance_2027.xlsx   the allocation first (the book and each book's return), then the consumer books' 2027
                               default rates, the collateral at market value, the asset correlations, the routes set
                               aside, notes
  book_raroc_2027.csv          one row per book for the planning system

    python3 task34/generator/deliver.py      -> writes task34/golden/
"""
import csv
import datetime as dt
import json
import os
import shutil
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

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
CSV_NAME = "book_raroc_2027.csv"
XLSX_NAME = "growth_allowance_2027.xlsx"
UTC = dt.timezone.utc
STAMPS = {CSV_NAME: dt.datetime(2027, 1, 27, 22, 48, 16, tzinfo=UTC)}
ORDER = WD.ORDER
NAME = WD.BOOK_NAME


def fig():
    return json.load(open(os.path.join(HERE, "figures.json")))


def f(x):
    return float(x)


def call_sentence(F):
    r = {k: f(v) for k, v in F["returns"].items()}
    pick = F["call"]
    rest = sorted((b for b in r if b != pick), key=lambda b: -r[b])
    return ("Give the 2027 growth allowance to %s. Its loans performing at 31 December 2026 earn %s per dollar of credit "
            "capital in 2027 after expected credit losses, ahead of %s at %s and %s at %s; Personal loans, the book a "
            "default rate read off the trigger history favours, earns %s once its 2027 default rate is read from the "
            "December 2026 trigger counts." % (pick, F["returns"][pick], rest[0], F["returns"][rest[0]], rest[1],
                                                F["returns"][rest[1]], F["returns"]["Personal loans"]))


def write_csv(F):
    with open(os.path.join(GOLD, CSV_NAME), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\r\n")
        w.writerow(["book_code", "book", "net_margin_pct", "default_rate_2027_pct", "loss_given_default_pct",
                    "expected_credit_loss_pct", "long_run_default_rate_pct", "asset_correlation_pct",
                    "credit_capital_pct", "return_on_credit_capital", "receives_allowance"])
        for b in ORDER:
            i = F["inputs"][NAME[b]]
            w.writerow([b, NAME[b], i["net margin pct"], i["2027 default rate pct"], i["loss given default pct"],
                        i["expected loss per dollar pct"], i["long-run default rate pct"], i["asset correlation pct"],
                        i["credit capital per dollar pct"], i["return"], "Y" if NAME[b] == F["call"] else "N"])


TITLE = Font(name="Calibri", size=13, bold=True)
SUB = Font(name="Calibri", size=10, italic=True, color="4A4A4A")
HEAD = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
FILL = PatternFill("solid", fgColor="2F4F5F")
PICK = PatternFill("solid", fgColor="E3EEDC")
WRAP = Alignment(wrap_text=True, vertical="top")


def table(ws, r0, header, rows, fmts=None, widths=None, pick_col=None, pick=None):
    for j, h in enumerate(header, 1):
        c = ws.cell(row=r0, column=j, value=h)
        c.font, c.fill, c.alignment = HEAD, FILL, Alignment(wrap_text=True, vertical="center")
    for i, r in enumerate(rows, r0 + 1):
        for j, v in enumerate(r, 1):
            c = ws.cell(row=i, column=j, value=v)
            if fmts and fmts[j - 1]:
                c.number_format = fmts[j - 1]
            if pick_col is not None and r[pick_col] == pick:
                c.fill = PICK
    if widths:
        for j, w in enumerate(widths, 1):
            ws.column_dimensions[ws.cell(row=r0, column=j).column_letter].width = w
    return r0 + len(rows) + 1


def write_xlsx(F):
    wb = Workbook()
    ws = wb.active
    ws.title = "Allocation"
    ws["A1"] = "2027 growth allowance: allocation under the Growth Framework (BP-14)"
    ws["A1"].font = TITLE
    ws["A3"] = call_sentence(F)
    ws["A3"].alignment = WRAP
    ws.merge_cells("A3:I6")
    ws["A7"] = ("Loans performing at 31 December 2026; returns per dollar of credit capital, before tax; inputs per "
                "cent of balance unless stated.")
    ws["A7"].font = SUB
    rows = []
    for b in sorted(ORDER, key=lambda b: -f(F["returns"][NAME[b]])):
        i = F["inputs"][NAME[b]]
        rows.append([NAME[b], f(i["return"]), f(i["net margin pct"]), f(i["expected loss per dollar pct"]),
                     f(i["credit capital per dollar pct"]), f(i["2027 default rate pct"]), f(i["loss given default pct"]),
                     f(i["asset correlation pct"]), "Yes" if NAME[b] == F["call"] else "No"])
    table(ws, 9, ["Book", "Return on credit capital", "Net margin %", "Expected credit loss %", "Credit capital %",
                  "2027 default rate %", "Loss given default %", "Asset correlation %", "Receives the allowance"],
          rows, [None, "0.000", "0.0000", "0.000", "0.000", "0.00", "0.00", "0.00", None],
          [26, 14, 12, 14, 13, 13, 13, 13, 13], pick_col=8, pick="Yes")
    ws.freeze_panes = "A10"

    ws = wb.create_sheet("Consumer default 2027")
    ws["A1"] = "Personal loans default far more in 2027 than the trigger history implies"
    ws["A1"].font = TITLE
    ws["A2"] = ("Share of each book's loans performing at 31 December 2026 that default during 2027 (Growth Framework "
                "4.3), from the December trigger snapshots 2016 to 2026.")
    ws["A2"].font = SUB
    rows = []
    for b, k in (("PER", "F1"), ("VEH", "F2")):
        rows.append([NAME[b], F["counts"]["panel_2026"][b], f(F[k]), f(F["bands"][k][0]), f(F["bands"][k][1]),
                     ", ".join(F["freed triggers"][b]),
                     f(F["routes"][k]["the 2026 realized rate carried"]), f(F["routes"][k]["history logit"])])
    r = table(ws, 4, ["Book", "Loans performing 31 Dec 2026", "2027 default rate %", "Range, low %", "Range, high %",
                      "Triggers whose rates within each class moved in 2026", "2026 realized rate %",
                      "History model applied to 2026 %"], rows,
              [None, "#,##0", "0.00", "0.00", "0.00", None, "0.00", "0.00"], [24, 16, 14, 12, 12, 44, 14, 18])
    ws.cell(row=r + 1, column=1, value="Twice the 2026 log-likelihood gain from freeing each trigger's class rates "
            "alone, against all held; a trigger is freed while its gain clears the information criterion on the "
            "December 2026 loans (2 ln N)").font = SUB
    r2 = table(ws, r + 2, ["Book"] + ["Dishonoured payment", "Over limit", "Delinquent elsewhere",
                                      "Deferral request", "Criterion"],
               [[NAME[b]] + [f(x) for x in F["likelihood ratios"][b]] + [f(F["criterion"][b])] for b in ("PER", "VEH")],
               [None, "0.0", "0.0", "0.0", "0.0", "0.00"])
    sm, also = F["selection more"], F["bands also"]["F2"]["band"]
    ws.cell(row=r2 + 1, column=1, value="Freeing the deferral request's class rates as well, after the dishonoured "
            "payment's, is also accepted: Personal loans %s per cent (%s to %s across the history windows, inside its "
            "range); Vehicle and equipment %s per cent, accepted range %s to %s."
            % (sm["PER"]["figure"], sm["PER"]["range"][0], sm["PER"]["range"][1], sm["VEH"]["figure"], also[0],
               also[1])).font = SUB
    ws.freeze_panes = "A5"

    ws = wb.create_sheet("Collateral at market value")
    ws["A1"] = "Local office values have fallen about a third since 2022 once appraisal smoothing is removed"
    ws["A1"].font = TITLE
    ws["A2"] = ("Loss given default at market value at 31 December 2026, less costs of sale, plus the workout cost, "
                "weighted by balance (Growth Framework 4.4 to 4.6).")
    ws["A2"].font = SUB
    table(ws, 4, ["Measure", "Value", "Range, low", "Range, high", "Unit"],
          [["Commercial real estate loss given default", f(F["F3"]), f(F["bands"]["F3"][0]), f(F["bands"]["F3"][1]),
            "% of balance"],
           ["Local office market value, 2022Q4 to 2026Q4", f(F["F4"]), f(F["bands"]["F4"][0]), f(F["bands"]["F4"][1]),
            "% change"],
           ["Agriculture loss given default", f(F["agr severity"]), None, None, "% of balance"],
           ["Appraisal smoothing, commercial (national pair, pooled)", f(F["smoothing a"]["commercial"]), None, None,
            "share of the market move a quarter"],
           ["Appraisal smoothing, farmland (Prairie pair, from 2012)", f(F["smoothing a"]["farmland"]), None, None,
            "share of the market move a quarter"]],
          [None, "0.00", "0.00", "0.00", None], [52, 12, 12, 12, 32])
    for c in range(2, 5):
        ws.cell(row=6, column=c).number_format = "0.0"          # the office move, to one decimal
    for r0 in (8, 9):
        ws.cell(row=r0, column=2).number_format = "0.000"       # the smoothing shares, to three decimals
    ws.freeze_panes = "A5"

    ws = wb.create_sheet("Asset correlation")
    ws["A1"] = "Agriculture's borrowers move together far less than its default rates' spread suggests"
    ws["A1"].font = TITLE
    ws["A2"] = ("Correlation of each borrower's asset value with the common factor, from each book's annual default "
                "record 1990 to 2026 (Growth Framework 4.10).")
    ws["A2"].font = SUB
    rows = []
    for b in ORDER:
        i = F["inputs"][NAME[b]]
        rng = F["bands"]["F5" if b == "AGR" else "F6"] if b in ("AGR", "CRE") else [None, None]
        rows.append([NAME[b], F["counts"]["loan_years"][b], F["counts"]["defaults"][b], f(i["long-run default rate pct"]),
                     f(i["asset correlation pct"]), f(rng[0]) if rng[0] else None, f(rng[1]) if rng[1] else None])
    table(ws, 4, ["Book", "Loan-years 1990-2026", "Defaults", "Long-run default rate %", "Asset correlation %",
                  "Range, low %", "Range, high %"], rows,
          [None, "#,##0", "#,##0", "0.00", "0.00", "0.00", "0.00"], [26, 18, 10, 18, 16, 12, 12])
    ws.freeze_panes = "A5"

    ws = wb.create_sheet("Routes set aside")
    ws["A1"] = "Shortcuts and what they would have filed"
    ws["A1"].font = TITLE
    rows = []
    label = {"F1": "Personal loans 2027 default rate %", "F2": "Vehicle and equipment 2027 default rate %",
             "F3": "Commercial real estate loss given default %", "F4": "Local office market move %",
             "F5": "Agriculture asset correlation %", "F6": "Commercial real estate asset correlation %"}
    for k in ("F1", "F2", "F3", "F4", "F5", "F6"):
        for name, v in F["routes"][k].items():
            rows.append([label[k], name, f(v), f(F[k])])
    r = table(ws, 3, ["Figure", "Route", "Route's figure", "Golden"], rows, [None, None, "0.00", "0.00"],
              [44, 42, 14, 12])
    for i, row in enumerate(rows, 4):
        if row[0] == label["F4"]:
            for c in (3, 4):
                ws.cell(row=i, column=c).number_format = "0.0"
    calls = [["Every input golden", F["route calls"]["golden"]],
             ["Step 1 shortcut alone (label shift, class rates held)", F["route calls"]["lattice S1"]],
             ["Step 2 shortcut alone (national gap carried)", F["route calls"]["lattice S2"]],
             ["Step 3 shortcut alone (Vasicek fit to the rates)", F["route calls"]["lattice S3"]],
             ["All three shortcuts", F["route calls"]["lattice S1+S2+S3"]]]
    table(ws, r + 1, ["Route", "Book with the highest return"], calls, None, None)
    ws.freeze_panes = "A4"

    ws = wb.create_sheet("Notes")
    notes = [
        ["Balance date", "31 December 2026; loans performing at that date (Growth Framework 4.1)."],
        ["Return", "Net margin less expected credit loss, over credit capital, all per dollar of balance (3.2)."],
        ["2027 default rate", "Personal loans and Vehicle and equipment from the December trigger snapshots; "
                              "Agriculture, Commercial real estate and Residential mortgages as the risk-rating "
                              "system files them (4.3)."],
        ["Loss given default", "Commercial real estate and Agriculture at market value from the collateral tape and "
                               "the property series; the other books as filed (4.4 to 4.7)."],
        ["Long-run default rate", "All defaults over all loan-years 1990 to 2026; Auto and Vehicle and equipment read "
                                  "as one book; transfer rows already inside the annual rows (4.8)."],
        ["Credit capital", "Loss given default times the 99.9th percentile one-factor default rate less the long-run "
                           "rate, no maturity adjustment (4.9 to 4.11)."],
        ["Net margins", "Finance's 2027 budget, as filed (4.12)."],
        ["Ranges", "The spread of the estimates the records support equally well, at least 3 per cent of the "
                   "figure each side."],
        ["Rounding", "Returns to three decimals; rates, losses and correlations to two decimals of a per cent; the "
                     "office move to one decimal."],
    ]
    table(ws, 1, ["Item", "Basis"], notes, None, [24, 110])
    for row in ws.iter_rows(min_row=2, max_row=1 + len(notes)):
        row[1].alignment = WRAP
    path = os.path.join(GOLD, XLSX_NAME)
    wb.save(path)
    postprocess.normalize_ooxml(path, WD.PEOPLE["analytics"], WD.PEOPLE["cro"], "2027-01-19T15:02:00Z",
                                "2027-01-28T18:31:44Z", excel=True, company=WD.ORG)


def main():
    F = fig()
    if os.path.isdir(GOLD):
        shutil.rmtree(GOLD)
    os.makedirs(GOLD)
    write_csv(F)
    write_xlsx(F)
    postprocess.own_mtimes(GOLD, STAMPS)
    for n in sorted(os.listdir(GOLD)):
        print("%9d  %s" % (os.path.getsize(os.path.join(GOLD, n)), n))


if __name__ == "__main__":
    main()
