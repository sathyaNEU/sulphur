"""The golden deliverables the prompt asks for, every figure from generator/figures.json:

  store_refund_bridge_2026.csv     one row per listed store, thousands of pounds and per cent
  covert_review_plan_2027.xlsx     the review list first, the bridge, the chain's 2026 web hand-backs, the rebuilds
                                   and shortcuts, and notes

    python3 task35/generator/deliver.py      -> writes task35/golden/
"""
import csv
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
import core as C  # noqa: E402
import world as WD  # noqa: E402

TASK = os.path.dirname(HERE)
GOLD = os.path.join(TASK, "golden")
CSV_NAME = "store_refund_bridge_2026.csv"
XLSX_NAME = "covert_review_plan_2027.xlsx"
FIG = json.load(open(os.path.join(HERE, "figures.json")))
import datetime as dt  # noqa: E402

STAMPS = {CSV_NAME: dt.datetime(2027, 1, 12, 15, 26, 8, tzinfo=dt.timezone.utc)}
CALL = ("Commission covert refund reviews in 2027 at s117, s122 and s131. s104, s140 and s153 are not reviewed: once "
        "their web hand-backs, exchange refunds and deposits paid back are taken out, what is left of their 2026 "
        "no-receipt refunds is well under the 30,000 pound line.")


def write_csv():
    B = FIG["bridge"]
    with open(os.path.join(GOLD, CSV_NAME), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(["store", "no_receipt_refunds_2026_gbp_k", "web_return_share_pct", "web_hand_backs_gbp_k",
                    "exchange_refunds_gbp_k", "deposits_paid_back_gbp_k", "left_gbp_k", "covert_review_2027"])
        for s in C.MEMBERS:
            b = B[s]
            w.writerow([s, "%.2f" % b["no-receipt refunds"], "%.3f" % b["share pct"], "%.2f" % b["web hand-backs"],
                        "%.2f" % b["exchange refunds"], "%.2f" % b["deposits paid back"],
                        "%.1f" % FIG["remainders"]["golden"][s], "Y" if b["review"] == "yes" else "N"])


HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
FILL = PatternFill("solid", fgColor="44546A")
TITLE = Font(name="Calibri", bold=True, size=13)
BOLD = Font(name="Calibri", bold=True, size=11)
NOTE = Font(name="Calibri", italic=True, size=9, color="595959")
YES = PatternFill("solid", fgColor="FCE4D6")


def table(ws, r0, header, rows, fmts=None, widths=None):
    for j, h in enumerate(header, 1):
        c = ws.cell(row=r0, column=j, value=h)
        c.font, c.fill = HEAD, FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for i, row in enumerate(rows, r0 + 1):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=v)
            if fmts and fmts[j - 1] and isinstance(v, (int, float)):
                c.number_format = fmts[j - 1]
    if widths:
        for j, wdt in enumerate(widths, 1):
            ws.column_dimensions[ws.cell(row=r0, column=j).column_letter].width = wdt
    return r0 + len(rows) + 1


def write_xlsx():
    B, R = FIG["bridge"], FIG["remainders"]
    info = WD.stores()
    wb = Workbook()
    ws = wb.active
    ws.title = "Review list"
    ws["A1"] = "Covert refund reviews 2027: s117, s122 and s131"
    ws["A1"].font = TITLE
    ws["A2"] = CALL
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A2:F2")
    ws.row_dimensions[2].height = 46
    ws["A3"] = "Year-end exception list 2026. Thousands of pounds; review line 30.0 (LP-07, 8.2)."
    ws["A3"].font = NOTE
    rows = []
    for s in [x for x in C.MEMBERS if B[x]["review"] == "yes"] + [x for x in C.MEMBERS if B[x]["review"] == "no"]:
        rows.append([s, info[s]["town"], B[s]["no-receipt refunds"], R["golden"][s],
                     "Review" if B[s]["review"] == "yes" else "No review"])
    end = table(ws, 5, ["Store", "Town", "No-receipt refunds 2026", "Left after the three permitted kinds",
                        "2027"], rows, [None, None, "#,##0.00", "#,##0.0", None], [9, 16, 14, 18, 12])
    for i in range(6, 6 + 3):
        for j in range(1, 6):
            ws.cell(row=i, column=j).fill = YES
    ws.cell(row=end + 1, column=1, value="Web returns handed back in stores in 2026, all stores").font = BOLD
    c = ws.cell(row=end + 1, column=4, value=FIG["chain web hand-backs 2026, 1dp"])
    c.number_format = "#,##0.0"
    ws.freeze_panes = "A6"

    ws = wb.create_sheet("Bridge")
    ws["A1"] = "2026 no-receipt refunds by kind, listed stores (thousands of pounds)"
    ws["A1"].font = TITLE
    rows = [[s, B[s]["no-receipt refunds"], B[s]["share pct"], B[s]["web hand-backs"], B[s]["exchange refunds"],
             B[s]["deposits paid back"], R["golden"][s], "Y" if B[s]["review"] == "yes" else "N"] for s in C.MEMBERS]
    table(ws, 3, ["Store", "No-receipt refunds", "Share of chain web hand-backs %", "Web hand-backs",
                  "Exchange refunds", "Deposits paid back", "Left", "Review"], rows,
          [None, "#,##0.00", "0.000", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.0", None], [9, 13, 15, 13, 13, 13,
                                                                                               10, 8])
    ws["A11"] = ("Web hand-backs are the store's share times the chain's 2026 total of %s. s104, s122, s131 and s153 "
                 "have no home studio." % format(FIG["chain web hand-backs 2026, 1dp"], ",.1f"))
    ws["A11"].font = NOTE
    ws.freeze_panes = "B4"

    ws = wb.create_sheet("Web hand-backs 2026")
    ws["A1"] = "Web returns handed back in stores in 2026, all stores (thousands of pounds)"
    ws["A1"].font = TITLE
    rd = FIG["chain total readings"]
    rows = [["Store-route lines, each placed two days before its booked-in date", rd["placed back 2 days"]],
            ["Placed one day back", rd["placed back 1 day"]], ["Placed three days back", rd["placed back 3 days"]],
            ["Spread evenly over one to three days back", rd["spread over 1 to 3 days"]],
            ["Booked in during 2026, as dated", rd["as booked in (placed back 0 days)"]]]
    table(ws, 3, ["Reading of the distribution centre's returns log", "Total"], rows, [None, "#,##0.0"], [62, 12])
    ws["A10"] = "Each return id counted once; post returns left out."
    ws["A10"].font = NOTE

    ws = wb.create_sheet("Routes")
    ws["A1"] = "Rebuilds the record admits, and the readings it refuses"
    ws["A1"].font = TITLE
    s1, s2 = FIG["step 1"], FIG["step 2"]

    def load(v):
        ld = v.get("outside loading")
        return "" if not ld else "%s %+.2f points (t %.1f)" % (ld["store"], ld["points"], ld["t"])
    rows = [[l, v["sum"], load(v), v["s104"], v["s122"], v["s131"], "kept"] for l, v in s1["admitted"].items()]
    rows += [[l, v["sum"], load(v), None, None, None, "ruled out: " + v["reason"]] for l, v in s1["refused"].items()]
    rows += [["2025-26, no own-sales term", s1["no own-sales control sum"], "", None, None, None,
              "ruled out: the shares put half as much again in stores as the chain handed back"]]
    r = table(ws, 3, ["Share of the chain's web hand-backs: fit", "Shares sum to",
                      "Largest loading left in the weeks it did not fit on", "s104 %", "s122 %", "s131 %", ""], rows,
              [None, "0.000", None, "0.000", "0.000", "0.000", None], [58, 12, 26, 10, 10, 10, 60])

    def left_out(c):
        return "; ".join("%s %d forward, %d reverse (%.1f se)" % (x["stretch"], x["forward"], x["reverse"], x["se"])
                         for x in c)
    rows = [[l, v["s117"], v["s153"], "kept"] for l, v in s2["admitted"].items()]
    for l, v in s2["refused"].items():
        why = ("one rate: the other till's chance by refund value runs %.2f to %.2f (chi-square %d on %d df)" % (
            v["pooled"]["lo"], v["pooled"]["hi"], v["pooled"]["chi"], v["pooled"]["df"]) if v["pooled"] else
            "chance alone pairs most of the refund value (value-weighted chance %.2f; %.1f%% of it at 0.9 or more)" % (
                v["chance"], v["chance 0.9 or more pct"]) if v["swamped"] else
            "one rate across the day: its placebo's chance by part of the day within the value cells runs %.2f to "
            "%.2f (chi-square %d on %d df)" % (v["day-part chance"]["lo"], v["day-part chance"]["hi"],
                                               v["day-part chance"]["chi"], v["day-part chance"]["df"]) if v["parted"] else
            "leaves out pairs the journal shows: " + left_out(v["completeness"]))
        rows.append([l, v["s117"], v["s153"], "ruled out, " + why])
    st = s2["strict stretches"]
    rows.append(["strict match, 3 minutes, value within 5%", s2["strict 3 minutes 5 pct"]["s117"],
                 s2["strict 3 minutes 5 pct"]["s153"],
                 "ruled out, LP-07 5.2; the journal holds %d forward against %d reverse pairs within 5%% from 3 to 20 "
                 "minutes" % tuple(st["3 to 20 minutes within 5 per cent"])])
    r = table(ws, r + 2, ["Exchange refunds: netting", "s117", "s153", ""], rows,
              [None, "#,##0.00", "#,##0.00", None])
    rows = []
    for s in C.STUDIO_MEMBERS:
        d = FIG["step 3"][s]
        rows.append([s, d["open end 2025"], d["taken 2026"], d["applied 2026"], d["open end 2026"], d["paid back"],
                     d["taken less applied"]])
    r = table(ws, r + 2, ["Deposits paid back", "Open at 31 Dec 2025", "Taken 2026", "Applied 2026",
                          "Open at 31 Dec 2026", "Paid back", "Taken less applied"], rows,
              [None] + ["#,##0.00"] * 6)
    names = {"golden": "This plan", "reflex": "Till-sales share, any sale within 10 minutes an exchange",
             "surge excess 2025-26": "Share from the 2025-26 post-Christmas surge over the chain's own surge excess",
             "surge excess 2024-25": "Share from the 2024-25 post-Christmas surge over the chain's own surge excess",
             "value match, equal split": "Every return, exchange and deposit matched on value, split equally",
             "value match, unique matches": "Every return, exchange and deposit matched on value, unique matches",
             "strict exchange": "Till-sales share, exchanges only within 3 minutes at 5% of value",
             "rigorous": "Till-sales share, sale of 0.8 of value within 10 minutes",
             "step 3 lost": "Deposits paid back as taken less applied",
             "calendar months 2025-26": "Shares with calendar-month levels, 2025-26"}
    rows = [[names[k]] + [R[k][s] for s in C.MEMBERS] + [", ".join(FIG["route calls"].get(k, FIG["review"]))]
            for k in names]
    table(ws, r + 2, ["What is left, by route (thousands of pounds)"] + C.MEMBERS + ["Reviewed"], rows,
          [None] + ["#,##0.0"] * 6 + [None])

    ws = wb.create_sheet("Notes")
    notes = [
        "Data as pulled 4 to 7 January 2027; calendar year 2026.",
        "No-receipt refunds: refund log lines with no receipt number, status COMPLETE and till mode LIVE.",
        "Permitted no-receipt refunds are the three kinds in LP-07 3.2; the review line is LP-07 8.2 (more than "
        "30,000 pounds in a calendar year).",
        "A store's share of the web hand-backs is fitted on Monday-to-Sunday weeks from 30 December 2024 to 20 "
        "December 2026 against its own till sales; the Routes sheet gives the other fits and the figures that rule some out.",
        "Exchange refunds come from the 2026 till journal at the listed stores' refund tills.",
        "Deposits paid back use the special-order ledger and Finance's month-end open deposits.",
    ]
    ws["A1"] = "Notes"
    ws["A1"].font = TITLE
    for i, n in enumerate(notes, 3):
        ws.cell(row=i, column=1, value=n)
    ws.column_dimensions["A"].width = 120
    wb.save(os.path.join(GOLD, XLSX_NAME))
    postprocess.normalize_ooxml(os.path.join(GOLD, XLSX_NAME), WD.PEOPLE["lp"], WD.PEOPLE["lp"],
                                "2027-01-11T09:40:00Z", "2027-01-12T16:03:41Z", excel=True, company=WD.ORG)


def main():
    if os.path.isdir(GOLD):
        shutil.rmtree(GOLD)
    os.makedirs(GOLD)
    write_csv()
    write_xlsx()
    postprocess.own_mtimes(GOLD, STAMPS)
    print(sorted(os.listdir(GOLD)))


if __name__ == "__main__":
    main()
