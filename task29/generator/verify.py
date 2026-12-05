"""The independent verifier: reads only the bundle (target/, golden/, submission.md, figures.json) and recomputes
on its own path. Counts come from the raw CSVs with the csv module, the six rates from the pack through reader.py
and the estimators, and every format the pack ships is read back with a positive control on the same extractor
(each PDF's filed sentences, both distractor workbooks, the golden workbook's first sheet and the deck's first
slide). Exit 1 on any mismatch.

    python3 task29/generator/verify.py
"""
import csv as csvmod
import json
import os
import re
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
GOLDEN = os.path.join(TASK, "golden")
F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
BAD = []


def ok(label, cond, detail=""):
    print("%s %s%s" % ("PASS" if cond else "FAIL", label, (" (%s)" % (detail,)) if detail != "" else ""))
    if not cond:
        BAD.append(label)


def rows(name):
    with open(os.path.join(TARGET, name), newline="", encoding="utf-8") as f:
        r = csvmod.reader(f)
        head = next(r)
        return head, list(r)


def pdf_text(name):
    from pypdf import PdfReader
    r = PdfReader(os.path.join(TARGET, name))
    return re.sub(r"\s+", " ", " ".join(p.extract_text() or "" for p in r.pages))


def main():
    # counts, from the raw rows
    h, app = rows("applications_2024_2025.csv")
    route = h.index("decision_route")
    first = [r for r in app if r[route] != "REPEAT INSIDE 120 DAYS"]
    h2, loans = rows("loan_accounts.csv")
    uniq = {tuple(r) for r in loans}
    dpd = [i for i, c in enumerate(h2) if c.startswith("dpd_m")]
    defaults = sum(1 for r in uniq if any(int(r[i] or 0) >= 90 for i in dpd))
    h3, hub = rows("hub_decisions.csv")
    dec = h3.index("decision")
    h4, st = rows("starter_loans.csv")
    h5, fi = rows("fraud_investigations.csv")
    out = h5.index("outcome")
    k = F["counts"]
    got = {"applications_rows": len(app), "first_applications": len(first), "repeat_rows": len(app) - len(first),
           "loan_rows": len(loans), "standard_loans": len(uniq), "standard_defaults": defaults,
           "referrals": len(hub), "approved": sum(r[dec] == "APPROVE" for r in hub),
           "declined": sum(r[dec] == "DECLINE" for r in hub), "starter_loans": len(st),
           "investigations": len(fi), "confirmed": sum(r[out] == "CONFIRMED APPLICATION FRAUD" for r in fi)}
    ok("V1 the Step-by-Step's counts recount from the raw rows", all(got[x] == k[x] for x in got),
       {x: (got[x], k[x]) for x in got if got[x] != k[x]})

    # the six rates and the three checks, from the pack through the estimators
    sys.path.insert(0, HERE)
    import core
    import reader
    R = reader.read(TARGET)
    C = core.Core(R)
    gold = {m: float(v) for m, v in C.figures().items()}
    ok("V2 the six 2027 rates recompute from the pack", all(abs(gold[m] - F["rate"][m]) < 0.0006 for m in core.CH),
       {m: round(gold[m], 4) for m in core.CH})
    fz = core.falsification(R, C)
    ok("V3 the checks' golden value recomputes", abs(fz["golden"] - F["check"]["golden"]) < 0.006,
       round(float(fz["golden"]), 3))
    lost = {m: float(v) for m, v in C.figures(s1=("lost", {}), s2=("lost", {}), s3=("lost", {})).items()}
    ok("V4 the reflex route recomputes", all(abs(lost[m] - F["routes"]["reflex"][m]) < 0.0006 for m in core.CH))

    # each governing document read back: its filed sentences, and a control the extractor must miss
    pins = {
        "lending_standard_2027.pdf": ["an application passes only if both pass",
                                      "each re-decided as this Standard would decide it",
                                      "An application scoring 560 to 619 is approved"],
        "risk_appetite_statement_2027.pdf": ["whether or not an investigation was opened",
                                             "90 or more days past due at the close of any of its first twelve loan months",
                                             "at or above its limit is over limit"],
        "credit_policy_2024.pdf": ["closed undecided", "A referral that fails a mandatory file check is declined",
                                   "offered the Starter Loan"],
        "income_verification_standard.pdf": ["evidence income through their own process"],
        "fraud_operations_procedure.pdf": ["fewer than two instalments paid", "four or more other applications"],
        "starter_loan_product_sheet.pdf": ["52 weekly instalments"],
    }
    miss = {}
    for name, ss in pins.items():
        t = pdf_text(name).lower()
        for s_ in ss:
            if s_.lower() not in t:
                miss.setdefault(name, []).append(s_)
        if "underwriters decline the riskier" in t:
            miss.setdefault(name, []).append("control matched")
    ok("V5 every document carries its filed sentences, and the extractor finds no unfiled one", not miss, miss)
    lines = pdf_text("risk_appetite_statement_2027.pdf")
    tab = re.findall(r"(Branch|Online|Broker|Comparison site|Motor dealer|Retail partner) (\d\.\d\d) (\d\.\d\d)", lines)
    shipped = {a: (float(b), float(c)) for a, b, c in tab}
    names = {"branch": "Branch", "online": "Online", "broker": "Broker", "comparison": "Comparison site",
             "motor": "Motor dealer", "retail": "Retail partner"}
    ok("V6 the Statement's triggers and limits are the lines the call is read against",
       all(tuple(F["lines"][m]) == shipped.get(names[m]) for m in core.CH), shipped)

    # the two distractor workbooks open and hold what their titles say
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(TARGET, "pricing_grid_2024_2025.xlsx"), data_only=True)
    ok("V7 the pricing grid opens with its two grids", wb.sheetnames == ["Grid Jan 2024", "Grid Apr 2025"]
       and wb["Grid Jan 2024"]["C5"].value == 18.49)
    wb = openpyxl.load_workbook(os.path.join(TARGET, "scorecard_monitoring_2024_2025.xlsx"), data_only=True)
    ok("V8 the monitoring workbook opens with stability and rank ordering",
       wb.sheetnames == ["Stability", "Rank ordering"])

    # the goldens: the workbook's first sheet and the deck's first slide carry figures.json's call
    wb = openpyxl.load_workbook(os.path.join(GOLDEN, "ls27_channel_default_forecast.xlsx"), data_only=True)
    ws = wb.worksheets[0]
    sheet = {ws.cell(row=r, column=1).value: (ws.cell(row=r, column=2).value, ws.cell(row=r, column=7).value)
             for r in range(5, 11)}
    ok("V9 the workbook's first sheet carries each rate and call",
       all(abs(sheet[names[m]][0] - F["rate"][m]) < 1e-9 and sheet[names[m]][1] == F["call"][m] for m in core.CH))
    from pptx import Presentation
    deck = Presentation(os.path.join(GOLDEN, "ls27_credit_risk_committee.pptx"))
    txt = " ".join(sh.text_frame.text for sh in deck.slides[0].shapes if sh.has_text_frame)
    txt += " ".join(c.text for sh in deck.slides[0].shapes if sh.has_table for r in sh.table.rows for c in r.cells)
    ok("V10 the deck's first slide carries each rate at one decimal and its call",
       all(("%.1f" % F["rate_1dp"][m]) in txt and F["call"][m] in txt for m in core.CH))
    ok("V11 the golden ZIP's folder holds exactly the two files the prompt asks for",
       sorted(os.listdir(GOLDEN)) == ["ls27_channel_default_forecast.xlsx", "ls27_credit_risk_committee.pptx"])

    # the answer blocks carry the rates and bands at three decimals
    sub = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
    ok("V12 the answer blocks state every rate and band from figures.json",
       all(("%.3f" % F["rate"][m]) in sub and ("%.3f to %.3f" % tuple(F["band"][m])) in sub for m in core.CH))
    print("\n%d failed" % len(BAD))
    return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main())
