"""The independent verifier: reads only the bundle (target/, golden/, submission.md, figures.json) and recomputes on
its own path. The counts come from the raw files with the csv and sqlite3 modules and none of the generator's code:
the book performing at 31 December 2026 and its balance on each schedule line, the loans that missed their December
instalment and are shown current, the recovery cases, the repeat valuations, the carried allowance. The sixteen
figures come from the pack through reader.py and core.py's estimators at the seed and replications the answer blocks
state. Every format the pack ships is read back with a positive control on the same extractor (the policy's filed
sentences, the carried and labour workbooks, the recoveries database, the golden workbook's first sheet). The golden
schedule is recomputed line by line from the independent balances and the carried workbook, and its six actions
from the policy's tolerance. Exit 1 on any mismatch.

    python3 task34/generator/verify.py
"""
import csv as csvmod
import datetime as dt
import json
import os
import re
import sqlite3
import subprocess
import sys
import time

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import openpyxl  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
GOLDEN = os.path.join(TASK, "golden")
F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
SUB = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
BAD = []
CODES = ["OOV", "FHB", "CNL", "INV", "RLS", "EBL"]
NAMES = ["Variable owner-occupier", "First home", "Construction and land", "Investor", "Rural and lifestyle",
         "Eastlake legacy"]
NAME_OF = dict(zip(CODES, NAMES))
SHORT = dict(zip(CODES, ["voo", "fhb", "con", "inv", "rur", "est"]))
PI_T, IO_T = "Principal and interest", "Interest only"
MONTHS = {m: i + 1 for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov",
                                          "Dec"])}


def ok(label, cond, detail=""):
    print("%s %s%s" % ("PASS" if cond else "FAIL", label, (" (%s)" % (detail,)) if detail != "" else ""))
    sys.stdout.flush()
    if not cond:
        BAD.append(label)


def reader_rows(name):
    f = open(os.path.join(TARGET, name), newline="", encoding="utf-8")
    r = csvmod.reader(f)
    return next(r), r, f


def pdf_text(name):
    r = subprocess.run(["pdftotext", "-layout", os.path.join(TARGET, name), "-"], capture_output=True, text=True)
    return re.sub(r"\s+", " ", r.stdout)


def action(ratio):
    """the policy's section 8.2: held between 80 and 120 per cent of the amount carried, inclusive"""
    return "Release" if ratio < 0.8 else ("Top up" if ratio > 1.2 else "Hold")


def counts():
    # the register: each loan's book and product, and the Eastlake building-society numbers --------------------
    head, rows, f = reader_rows("loan_register.csv")
    ix = {c: i for i, c in enumerate(head)}
    book, prod, current = {}, {}, {}
    for r in rows:
        lid = r[ix["loan_id"]]
        book[lid], prod[lid] = r[ix["book_cd"]].strip().upper(), r[ix["product_cd"]].strip().upper()
        current[lid] = lid
        if r[ix["former_loan_id"]]:
            current[r[ix["former_loan_id"]]] = lid
    f.close()
    ok("register: %d loans, six book codes, three products, every Eastlake loan with its building-society number" %
       len(book), len(book) == F["backup"]["counts"]["register_loans"] and set(book.values()) == set(CODES)
       and set(prod.values()) == {"SVP", "BVP", "IOP"} and len(current) - len(book) == sum(
           1 for b in book.values() if b == "EBL"))

    # the tape at 31 December 2026: the row stamped last for each loan ----------------------------------------
    head, rows, f = reader_rows("servicing_tape_2022_2026.csv")
    ix = {c: i for i, c in enumerate(head)}
    last = {}
    n = 0
    for r in rows:
        n += 1
        if r[ix["month_end"]] != "2026-12-31":
            continue
        lid = r[ix["loan_id"]]
        if lid not in last or r[ix["processed_at"]] > last[lid][ix["processed_at"]]:
            last[lid] = r
    f.close()
    perf = {lid: r for lid, r in last.items() if r[ix["status_cd"]] in ("CURR", "ARRS")}
    bal = {}
    for lid, r in perf.items():
        key = (book[lid], IO_T if prod[lid] == "IOP" else PI_T)
        bal[key] = bal.get(key, 0.0) + float(r[ix["sched_balance"]])
    ok("tape: %d rows read; %d loans performing at 31 December 2026 (the later-stamped row of a repeated loan-month), "
       "AUD %.2f" % (n, len(perf), sum(bal.values())), len(perf) == F["r1_panel"]["performing_loans"]
       and abs(sum(bal.values()) - F["backup"]["counts"]["performing_balance"]) < 1.0)
    lines = {(l["book"], l["type"]): l for l in F["lines"]}
    off = {k: round(bal.get((c, k[1]), 0.0) - lines[k]["balance"], 2) for k in lines
           for c in CODES if NAME_OF[c] == k[0]}
    ok("tape: each of the ten schedule lines' performing balance to the cent", len(bal) == len(lines) == 10
       and all(abs(v) < 0.01 for v in off.values()), {k: v for k, v in off.items() if abs(v) >= 0.01})

    # the ledger: instalments missed in December 2026 (a dishonour not reversed or re-presented and cleared, or a
    # missed payment) on loans shown with nothing unmet --------------------------------------------------------
    head, rows, f = reader_rows("payment_exceptions_ledger.csv")
    ix2 = {c: i for i, c in enumerate(head)}
    allr = list(rows)
    f.close()
    reversed_ = {r[ix2["related_txn_id"]] for r in allr if r[ix2["txn_code"]] == "REV"}
    cleared = {r[ix2["related_txn_id"]] for r in allr if r[ix2["txn_code"]] == "RPC"}
    missed = set()
    for r in allr:
        if not r[ix2["value_date"]].startswith("2026-12") or r[ix2["txn_id"]] in reversed_:
            continue
        c = r[ix2["txn_code"]]
        if c == "MIS" or (c == "DDD" and r[ix2["txn_id"]] not in cleared):
            missed.add(current[r[ix2["account_no"]]])
    shown = sorted(lid for lid in missed if lid in perf and perf[lid][ix["dpd_band"]] == "0")
    ok("ledger and tape: %d performing loans missed their December 2026 instalment, %d of them shown with nothing "
       "unmet (instalments in advance met it)" % (len(missed & set(perf)), len(shown)),
       len(shown) == F["backup"]["state"]["stopped_shown_current"])

    # the recoveries database -----------------------------------------------------------------------------------
    con = sqlite3.connect("file:%s?mode=ro" % os.path.join(TARGET, "collections_recoveries.db"), uri=True)
    q = lambda s: con.execute(s).fetchone()[0]
    nc, ns, no = (q("SELECT COUNT(*) FROM recovery_case"),
                  q("SELECT COUNT(*) FROM recovery_case WHERE resolution = 'Mortgagee sale'"),
                  q("SELECT COUNT(*) FROM recovery_case WHERE resolution IS NULL"))
    nd = q("SELECT COUNT(*) FROM recovery_case WHERE default_date >= '2022-01-01'")
    types = {r[0] for r in con.execute("SELECT posting_type FROM posting_type")}
    con.close()
    c = F["backup"]["counts"]
    ok("recoveries: %d cases, %d mortgagee sales settled, %d open, %d defaults from January 2022 (positive control: "
       "the posting types include the final costs invoice)" % (nc, ns, no, nd),
       (nc, ns, no, nd) == (c["cases"], c["sales_settled"], c["open_cases"], c["defaults_on_tape"]) and "LCI" in types)

    # the valuation register: same-day repeats under a new reference counted once --------------------------------
    head, rows, f = reader_rows("valuation_register.csv")
    ix3 = {c: i for i, c in enumerate(head)}
    seen, per_loan = set(), {}
    for r in rows:
        d, m, y = r[ix3["valuation_date"]].split("-")
        day = dt.date(int(y), MONTHS[m], int(d))
        key = (r[ix3["security_id"]], day)
        if key in seen:
            continue
        seen.add(key)
        lid = current[r[ix3["loan_id"]]]
        per_loan[lid] = per_loan.get(lid, 0) + 1
    f.close()
    reps = sum(v - 1 for v in per_loan.values())
    ok("valuations: %d valuation events after same-day repeats, %d repeat valuations of the same loan" % (
        len(seen), reps), reps == c["repeat_valuations"])
    return bal


def formats(bal):
    pol = pdf_text("ecl_allowance_policy_home_lending.pdf")
    ok("policy PDF: extracts to text (positive control: its title) and files the tolerance and the measure",
       "Expected Credit Loss Allowance Policy: Home Lending" in pol
       and "between 80 and 120 per cent of the amount carried, the allowance is held" in pol
       and "A figure at exactly 80 or 120 per cent is held" in pol
       and "loans that are performing at the reporting date" in pol)
    wb = openpyxl.load_workbook(os.path.join(TARGET, "allowance_carried_2026-12-31.xlsx"), data_only=True)
    carried = {}
    for row in wb.worksheets[0].iter_rows(values_only=True):
        if row and row[0] in CODES and isinstance(row[3], (int, float)):
            carried[row[0]] = float(row[3])
        if row and row[0] == "Total":
            total = float([x for x in row if isinstance(x, (int, float))][0])
    wb.close()
    ok("carried workbook: the six books' allowances and their total (positive control: the total ties)",
       len(carried) == 6 and abs(sum(carried.values()) - total) < 0.5
       and all(abs(carried[c] - F["carried_aud"][NAME_OF[c]]) < 0.5 for c in CODES), carried)
    wb = openpyxl.load_workbook(os.path.join(TARGET, "regional_labour_market_monitor.xlsx"), data_only=True)
    ws = wb.worksheets[0]
    vals = [x for row in ws.iter_rows(min_row=4, values_only=True) for x in row[1:] if isinstance(x, (int, float))]
    wb.close()
    ok("labour workbook (unused): a monthly table of rates that parses (positive control: every rate between 1 and 15)",
       len(vals) > 500 and all(1 <= v <= 15 for v in vals), len(vals))
    head, rows, f = reader_rows("broker_commissions_2026.csv")
    br = list(rows)
    f.close()
    ok("broker commissions (unused): a row per loan that parses", len(br) > 10000 and len(set(r[0] for r in br)) ==
       len(br) and all(float(r[3]) >= 0 and float(r[4]) >= 0 for r in br), len(br))
    return carried


def figures():
    t0 = time.time()
    sys.path.insert(0, HERE)
    import reader
    Wf, Wp, P, info = reader.build(TARGET)
    M = reader.patch(reader.estimators(), P)
    SS = M.state_at(Wp, M.T)
    S1 = M.sub(SS, np.isin(SS["typ"], M.PI))
    S2 = M.sub(SS, SS["typ"] == 2)
    S3 = M.sev_state(Wp)
    P0 = M.fit_hazards(Wf)
    seed = F["seeds"]["simulation"]
    g = {"pd_pi": M.by_book(S1, M.project(S1, P0, R=F["seeds"]["replications_step1"], seed=seed), M.PI),
         "pd_io": M.by_book(S2, M.project(S2, P0, R=F["seeds"]["replications_step2"], seed=seed), M.IO),
         "sev": M.sev_by_book(S3, M.severity(S3, M.fit_severity(Wp)))}
    name = {s: n for s, n in zip(["voo", "fhb", "con", "inv", "rur", "est"], NAMES)}
    diff = {"%s_%s" % (k, b): (round(v, 3), F[k][name[b]]) for k in g for b, v in g[k].items()
            if abs(round(v, 3) - F[k][name[b]]) > 1e-9}
    ok("figures: the sixteen graded figures recomputed from the pack at seed %d with %d and %d replications (%.0f s)" % (
        seed, F["seeds"]["replications_step1"], F["seeds"]["replications_step2"], time.time() - t0),
       sum(len(x) for x in g.values()) == 16 and not diff, diff)
    stated = {"%.3f" % F[k][n] for k in ("pd_pi", "pd_io", "sev") for n in F[k]}
    ok("submission.md: every graded figure stated at three decimals", all(s in SUB for s in stated),
       sorted(s for s in stated if s not in SUB))


def golden(bal, carried):
    path = os.path.join(GOLDEN, "book_allowance_2026-12-31.csv")
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csvmod.DictReader(f))
    ecl, acts, okb = {}, {}, True
    for r in rows:
        c, typ = r["Book code"], r["Repayment type"]
        b = float(r["Performing balance (AUD)"])
        rate, lgd = float(r["Twelve-month default rate (per cent)"]), float(r["Loss given default (per cent)"])
        e = float(r["Expected credit loss (AUD)"])
        okb &= abs(b - bal[(c, typ)]) < 0.01 and abs(e - round(b * rate / 100 * lgd / 100, 2)) < 0.011
        okb &= abs(float(r["Allowance carried (AUD)"]) - carried[c]) < 0.5
        key = "pd_pi" if typ == PI_T else "pd_io"
        okb &= abs(rate - F[key][NAME_OF[c]]) < 1e-9 and abs(lgd - F["sev"][NAME_OF[c]]) < 1e-9
        ecl[c] = ecl.get(c, 0.0) + e
        acts.setdefault(c, set()).add(r["Action"])
    ok("golden csv: ten lines, each balance the tape's, each rate and loss given default the figures', each loss its "
       "balance times its rate times its loss given default", len(rows) == 10 and okb)
    mine = {c: action(ecl[c] / carried[c]) for c in CODES}
    calls = {"release": "Release", "hold": "Hold", "top up": "Top up"}
    ok("golden csv: every book's action from the policy's tolerance on its own lines, one action a book, the call in "
       "figures.json (%s)" % ", ".join("%s %s" % (c, mine[c]) for c in CODES),
       all(acts[c] == {mine[c]} and calls[F["call"][NAME_OF[c]]] == mine[c] for c in CODES))
    fr = re.search(r"## Final Recommendation\n\n(.*?)\n", SUB, re.S).group(1)
    m = re.match(r"Top up the allowance on (.*?), release it on (.*?), and hold it on (.*?)\.", fr)
    said = {}
    if m:
        for act, grp in zip(("Top up", "Release", "Hold"), m.groups()):
            for n in NAMES:
                if n in grp:
                    said[n] = act
    ok("submission.md: the Final Recommendation's call is every book's action", said == {NAME_OF[c]: mine[c]
                                                                                        for c in CODES}, said)
    wb = openpyxl.load_workbook(os.path.join(GOLDEN, "allowance_review_2026-12-31.xlsx"), data_only=True)
    ws = wb.worksheets[0]
    first = [str(c) for row in ws.iter_rows(max_row=8, values_only=True) for c in row if c is not None]
    table = {}
    for row in ws.iter_rows(values_only=True):
        if row and row[0] in NAMES and len(row) > 7 and isinstance(row[3], (int, float)):
            table[row[0]] = (round(float(row[3]), 2), row[7])
    wb.close()
    ok("golden workbook: the call on its first sheet (positive control: the sheet is named Review), and each book's "
       "expected credit loss and action as the schedule's", ws.title == "Review" and any(
           x.startswith("Top up First home and Construction and land") for x in first)
       and all(abs(table[NAME_OF[c]][0] - round(ecl[c], 2)) < 0.011 and table[NAME_OF[c]][1] == mine[c]
               for c in CODES), {k: v for k, v in table.items()})


def main():
    t0 = time.time()
    bal = counts()
    carried = formats(bal)
    golden(bal, carried)
    figures()
    print("%s  %d failed, %.0f s" % ("PASS" if not BAD else "FAIL", len(BAD), time.time() - t0))
    return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main())
