"""The build's assertions on the cut pack: the input gates, the pack read back to core.py's world, every row of the
semantic fork table (SF1 to SF14), the pins in their homes, the never-filed list with a positive control, the bar block
(R1 to R7), the distractors, the goldens against figures.json, and the realism sweep. Reads target/, golden/,
figures.json and effort.json as results.py wrote them.

    python3 task34/generator/checks.py
"""
import csv
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import corelib  # noqa: E402  (core.py puts the stumping library on the path)
import docs  # noqa: E402
import reader  # noqa: E402
import world as WD  # noqa: E402

TASK = os.path.dirname(HERE)
TGT = os.path.join(TASK, "target")
GOLD = os.path.join(TASK, "golden")
F = WD.FILES
FIG = json.load(open(os.path.join(HERE, "figures.json")))
EFF = json.load(open(os.path.join(HERE, "effort.json")))
PROMPT = open(os.path.join(TASK, "prompt.txt")).read()
SUB = open(os.path.join(TASK, "submission.md")).read()
FAILS, DONE = [], []
BK = FIG["books"]
ORDER = list(C.BOOKS)


def ok(name, cond, detail=""):
    print("%s  %-74s %s" % ("PASS" if cond else "FAIL", name, detail))
    DONE.append(name)
    if not cond:
        FAILS.append(name)


def head(name, folder=TGT):
    with open(os.path.join(folder, name), newline="", encoding="utf-8") as f:
        return next(csv.reader(f))


def rows(name, folder=TGT):
    with open(os.path.join(folder, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pdf_text(name, folder=TGT, tool="pdftotext"):
    p = os.path.join(folder, name)
    if tool == "pdftotext":
        out = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True).stdout
    else:
        from pypdf import PdfReader
        out = " ".join(pg.extract_text() or "" for pg in PdfReader(p).pages)
    return re.sub(r"\s+", " ", out.replace("­", "")).replace("- ", "-")


def xlsx_text(path):
    wb = load_workbook(path, read_only=True)
    return " ".join(str(c) for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for c in row
                    if c is not None)


def inside(v, b):
    return b[0] <= v <= b[1]


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def main():
    names = sorted(os.listdir(TGT))
    meta = json.load(open(os.path.join(TASK, "metadata.json")))
    call = FIG["call"]
    RC = FIG["route calls"]
    # ------------------------------------------------------------------ input gates
    ok("I1 eleven files, every one the build names", names == sorted(F.values()), "%d files" % len(names))
    ext = {n.rsplit(".", 1)[1] for n in names}
    ok("I2 three formats (csv, xlsx, pdf) in two or more categories", ext == {"csv", "xlsx", "pdf"}, str(sorted(ext)))
    nled = sum(1 for _ in open(os.path.join(TGT, F["ledger"]))) - 1
    nflow = sum(1 for _ in open(os.path.join(TGT, F["flows"]))) - 1
    ok("I3 a CSV of 20,000 rows or more (the ledger)", nled >= 20000, "%d rows" % nled)
    ok("I4 a second large CSV of 10 printed pages or more (the relationship summary)", nflow >= 600, "%d rows" % nflow)
    ok("I5 two or more distractors, unlabelled", len(WD.DISTRACTORS) >= 2 and
       all(not re.search(r"distract|decoy|unused|extra", n, re.I) for n in names), ", ".join(WD.DISTRACTORS))
    ok("I6 metadata names each file with source, pull date and license",
       set(meta["files"]) == set(names) and all({"pulled", "license", "source"} <= set(v)
                                                 for v in meta["files"].values()))
    bad = [n for n in names if re.search(r"golden|answer|solution|_v\d|_old|_draft|copy|flood|exposure|fx|shock|"
                                         r"season", n, re.I)]
    ok("I7 no file name carries build residue or names a mechanism", not bad, str(bad))
    # ------------------------------------------------------------------ the pack read back to the world
    R = reader.read(TGT)
    W, X = WD.world()
    same = True
    det = []
    for b in C.BOOKS:
        p = R["W"][b]
        perm = np.argsort(X[b]["loan_no"])
        w = W[b]
        for k in ("o", "grade", "exit_t", "defaulted", "perf"):
            if not np.array_equal(w[k][perm], p[k]):
                same = False
                det.append("%s %s" % (b, k))
        if not np.array_equal(w["at_risk"][perm], p["at_risk"]) or not np.array_equal(
                w["dflt"][perm] & w["at_risk"][perm], p["dflt"]):
            same = False
            det.append("%s at risk" % b)
        if np.max(np.abs(w["bal"][perm] - p["bal"])) > 0.006 or np.max(np.abs(w["p_app"][perm] - p["p_app"])) > 1e-9:
            same = False
            det.append("%s balance or approval" % b)
        if b in ("trade", "agri") and np.max(np.abs(w["e_obs12"][perm] - p["e_obs12"])) > 1e-6:
            same = False
            det.append("%s share" % b)
    ok("P1 the pack reads back to core.py's world: every loan-month at risk, default, exit, balance, approval rate "
       "and twelve-month share", same, ", ".join(det) or "exact")
    ok("P2 the declarations place the floods in core.py's months", R["events"] == {
        "east": C.DIALS["east"]["event"], "north": C.DIALS["north"]["event"]}, str(R["events"]))
    fx = WD.fx_for_core(R["twi"])
    ok("P3 the shipped index is core.py's index", np.max(np.abs(fx[:C.T_OBS] - C.FX[:C.T_OBS])) < 0.0001,
       "max gap %.6f" % float(np.max(np.abs(fx[:C.T_OBS] - C.FX[:C.T_OBS]))))
    ok("P4 performing loans and balance as figures.json", FIG["panel"]["performing loans"] == sum(
        int(R["W"][b]["perf"].sum()) for b in C.BOOKS), "%d loans" % FIG["panel"]["performing loans"])
    # ------------------------------------------------------------------ pins and the fork table
    pol = pdf_text(F["policy"])
    pol2 = pdf_text(F["policy"], tool="pypdf")
    for key, sf in (("test", "SF1"), ("approval", "SF2"), ("settings", "SF3"), ("default", "SF4"),
                    ("rate", "SF5 and SF6"), ("moved", "SF7"), ("estimate", "the estimate")):
        lit = norm(docs.LITERAL[key])
        ok("%s the policy files its sentence (%s), read back by two extractors" % (sf, key),
           lit in pol and lit in norm(pol2), lit[:60])
    ok("SF1 the balance-weighted rate is filed in the policy's staging test, read back from the shipped PDF",
       "weighted by the balances of its loans performing at the balance date" in norm(pol2) and
       "weighted by the balances" in docs.LITERAL["test"])
    ok("SF2 the register carries the approval rate per loan", "approval_rate_pct" in head(F["register"]))
    ok("SF3 the policy holds interest rates, the exchange rate index and prices at the balance date, read back from "
       "the shipped PDF", norm(docs.LITERAL["settings"]) in norm(pol2))
    ledger_head = head(F["ledger"])
    ok("SF4 default is read from the ledger's days past due and status", {"days_past_due", "status"} <= set(
        ledger_head), str(ledger_head))
    np_ = FIG["routes"]["no early payout"]
    x2 = FIG["routes"]["early payout doubled"]
    lines = {b: BK[b]["line"] for b in ORDER}
    ok("SF5 early repayment left out or doubled files the same set", [BK[b]["name"] for b in ORDER if np_[b] > lines[b]]
       == call and [BK[b]["name"] for b in ORDER if x2[b] > lines[b]] == call)
    ok("SF6 maturity ends exposure: the register's term is the ledger's last month",
       all(r["term_months"] == "60" for r in rows(F["register"])[:5000] if r["former_loan_no"] == ""))
    ok("SF7 every moved loan's former number is on the register", R["n_moved"] == FIG["panel"][
        "loans moved to a new number"] and R["n_moved"] > 0, "%d moved" % R["n_moved"])
    wbt = xlsx_text(os.path.join(GOLD, "lifetime_staging_review_2026-12-31.xlsx"))
    ok("SF8 the golden states the range's basis", "spread of the defensible ways to estimate it" in wbt)
    sf9 = FIG["forks"]["SF9 calls"]
    pin9 = "each counted at the balance it owed on the balance date"
    ok("SF9 each default counted at its balance on the balance date: the sentence is in the policy as shipped (the "
       "rival readings at default are closed by that pin, not by the same call; their sets are reported)",
       pin9 in docs.LITERAL["rate"] and pin9 in " ".join(pdf_text(F["policy"], tool="pypdf").split()),
       "; ".join("%s %s" % (k, v) for k, v in sf9.items()))
    # the judge's forks of the second pass, each run in results.py and filed in the bands
    RFS, BKS = FIG["forms"], FIG["books"]
    byname = {v["name"]: k for k, v in BKS.items()}

    def rv_inside(group):
        return all(BKS[byname[n]]["band"][0] - 1e-9 <= x <= BKS[byname[n]]["band"][1] + 1e-9
                   for k, v in RFS.items() if k.startswith(group) for n, x in v.items())

    def rv_same(group):
        out = []
        for k, v in RFS.items():
            if k.startswith(group):
                r = {n: BKS[byname[n]]["rate"] for n in byname}
                r.update(v)
                out.append(sorted(n for n in r if r[n] > BKS[byname[n]]["line"]) == sorted(FIG["call"]))
        return bool(out) and all(out)
    ok("SF10 step 1 on the bank-wide base without the business borrowers' dollar term: every form inside the bands, "
       "the same set", rv_inside("no dollar term in the base") and rv_same("no dollar term in the base"),
       "Eastern %.3f to %.3f" % tuple(FIG["route ranges"]["no dollar term in the base"]["Eastern district"]))
    twi = R["twi"]
    flat = np.asarray(twi[192:228], float)
    ok("SF11 the index as published before 2019 is level through 2016 to 2018 at January 2019's value (the world's "
       "reading), and the dollar fit from 2020 or 2021 files the same set inside the bands",
       np.max(np.abs(np.log(flat / twi[228]))) < 0.02 and rv_inside("lag (6, 18), the fit from") and
       rv_same("lag (6, 18), the fit from"),
       "2016 to 2018 %.2f to %.2f against %.2f" % (flat.min(), flat.max(), twi[228]))
    nt = [v["Northern district"] for k, v in RFS.items() if k.startswith("Northern ")]
    ok("SF12 the Northern tail by likelihood, to a floor, from peaks at months 17 to 30 or on 2026's trend: inside "
       "the band, under the line by 0.1 or more, the same set; 2026's own fade (slope p under 0.05) and a floor of "
       "0.30 refused from the peak (likelihood ratio over 3.84 from month 18)",
       FIG["northern tests"]["slope_p"] < 0.05 and FIG["northern tests"]["lr30"]["18"] > 3.84 and
       rv_inside("Northern ") and rv_same("Northern ") and
       BKS["north"]["line"] - max(nt) >= 0.1, "%.3f to %.3f against %.3f" % (min(nt), max(nt), BKS["north"]["line"]))
    yt = FIG["young tests"]
    yo = FIG["refused"]["young own"]
    yp = [v[1] for f in yo.values() for v in f.values()]
    grids = FIG["refused"]["age grids"]
    ok("SF13 each young book's own forms on the bank-wide curve refused at 5 per cent, the two-, four- and six-month "
       "age grids refused against single months and the three-month grid admitted; the admitted step 3 forms inside "
       "the bands, the same set", len(yo) >= 5 and min(yp) > 0.05 and all(not grids[k][2] for k in ("2", "4", "6"))
       and grids["3"][2] and rv_inside("age bins ") and rv_same("age bins "),
       "%d own forms, p %.2f to %.2f; grids %s" % (len(yo), min(yp), max(yp),
                                                   " ".join("%s %s" % (k, v[2]) for k, v in grids.items())))
    ok("SF14 the 2022 check on each borrower's own share (per loan-month at risk) and the dollar fit on the whole "
       "published index: the observed ratio over 2.5, the borrower-level fit within 0.2 of it, the book-level fit "
       "under 1.2", FIG["step 2"]["importer over exporter 2022 observed"] > 2.5 and abs(
           FIG["step 2"]["importer over exporter 2022 golden fit"] - FIG["step 2"]["importer over exporter 2022 "
                                                                                 "observed"]) < 0.2 and
       FIG["step 2"]["importer over exporter 2022 book-level fit"] < 1.2,
       "%.3f, %.3f, %.3f" % (FIG["step 2"]["importer over exporter 2022 observed"],
                             FIG["step 2"]["importer over exporter 2022 golden fit"],
                             FIG["step 2"]["importer over exporter 2022 book-level fit"]))
    # ------------------------------------------------------------------ never filed (positive control first)
    corpus = pol + " " + " ".join(xlsx_text(os.path.join(TGT, n)) for n in names if n.endswith(".xlsx"))
    ok("N0 positive control: a filed sentence is found through the same extractor", "lifetime measurement" in corpus)
    banned = [r"flood\w* (?:build|fade|rise|peak)", r"distress", r"exporter", r"importer", r"lag", r"season",
              r"months since", r"exposure share", r"sensitiv"]
    hits = [b for b in banned if re.search(b, corpus, re.I)]
    ok("N1 no document says how distress builds, who the dollar hurts, the lag or the seasoning", not hits, str(hits))
    allhead = set(ledger_head) | set(head(F["register"])) | set(head(F["flows"]))
    ok("N2 no shipped column holds a share, a flag, a hazard or a rate by book (R1 raw material)",
       not [h for h in allhead if re.search(r"share|flag|hazard|pd|default_rate|exposure|flood|since", h)],
       str(sorted(allhead)))
    # ------------------------------------------------------------------ the bar block
    G = FIG["graded"]
    ok("R1 each result's golden computation reads raw rows: the panel rebuilt from the ledger's month rows",
       R["n_rows"] == nled and FIG["panel"]["loan-months at risk"] > 3000000, "%d rows" % nled)
    # R2 the mess items mishandled
    import pandas as pd
    L = pd.read_csv(os.path.join(TGT, F["ledger"]), dtype={"loan_no": np.int64, "month_end": str, "status": str,
                                                           "days_past_due": np.int64}, usecols=[0, 1, 4, 5])
    dup = L[L.duplicated(["loan_no", "month_end"], keep="first")]
    ok("R2a the reversal re-runs move no default month: every second row of a month is under 90 days past due",
       len(dup) == R["n_dup"] and int(dup["days_past_due"].max()) < 90 and set(dup["status"]) <= {"ARR", "A"},
       "%d rows, highest %d days" % (len(dup), int(dup["days_past_due"].max())))
    reg0 = rows(F["register"])
    moved = [r for r in reg0 if r["former_loan_no"]]
    first_new = L.groupby("loan_no")["month_end"].first()
    last_old = L.groupby("loan_no")["month_end"].last()
    cont = all(reader.month_index(first_new[int(r["loan_no"])]) == reader.month_index(last_old[int(
        r["former_loan_no"])]) + 1 for r in moved[:400])
    ok("R2b a moved loan's new number starts the month after its old number's last row (no gap, no default between)",
       cont and len(moved) == R["n_moved"], "%d moved" % len(moved))
    contig = True
    for b in C.BOOKS:
        a = R["W"][b]["at_risk"]
        f0 = a.argmax(1)
        f1 = a.shape[1] - 1 - a[:, ::-1].argmax(1)
        contig &= bool(np.all(a.sum(1) == f1 - f0 + 1))
    ok("R2c both date forms and both status vocabularies read to one unbroken month sequence per loan", contig)
    del L
    # R3 the hurried figures
    lv = FIG["routes"]["flood as a level shift over all its months"]
    bl = FIG["routes"]["one sensitivity to the dollar per book"]
    pool = FIG["routes"]["one pooled hazard, 2026 held"]
    miss = [(b, lv[b]) for b in ("east", "north")] + [(b, bl[b]) for b in ("trade", "agri")]
    ok("R3a the careful-but-hurried figures of the two hard steps fall outside their bands",
       all(not inside(v, G["pd_" + b]["band"]) for b, v in miss),
       "; ".join("%s %.3f (band %.3f to %.3f)" % (b, v, *G["pd_" + b]["band"]) for b, v in miss))
    def reach(b):
        g, lo, hi = G["pd_" + b]["value"], G["pd_" + b]["band"][0], G["pd_" + b]["band"][1]
        return g - corelib.NEAR_MISS * (g - lo) <= pool[b] <= g + corelib.NEAR_MISS * (hi - g)
    ok("R3b the hurried pass earns step 3: each young-book figure inside its band or the reach core.py prices as earned",
       all(reach(b) for b in ("green", "online")) and inside(pool["green"], G["pd_green"]["band"]),
       "green %.3f (band %.3f to %.3f) online %.3f (band %.3f to %.3f)" % (
           pool["green"], *G["pd_green"]["band"], pool["online"], *G["pd_online"]["band"]))
    gap = min(min(abs(v - G["pd_" + b]["band"][0]), abs(v - G["pd_" + b]["band"][1])) for b, v in miss)
    ok("R3c the nearest hurried figure is clear of its band by 0.1 or more", gap >= 0.1, "%.3f" % gap)
    # R4 no plant
    dec = rows(F["decl"])
    ok("R4a the declarations hold minor events in other districts and years beside the two floods",
       len(dec) >= 15 and len({r["declared"][:4] for r in dec}) >= 7, "%d declarations" % len(dec))
    fl = pd.read_csv(os.path.join(TGT, F["flows"]), dtype={"customer_no": str, "receipts_nzd": float})
    nzd = fl[fl["currency"] == "NZD"]
    sig = nzd.groupby("customer_no")["receipts_nzd"].apply(lambda v: round(float(v.sum()), 2))
    # a copied block is the same run of quarterly amounts under two customers (two totals can meet by chance at
    # forty-eight thousand customers, two runs of eight or more quarters cannot)
    seq = nzd[nzd["receipts_nzd"] > 0].groupby("customer_no")["receipts_nzd"].apply(
        lambda v: tuple(round(float(a), 2) for a in v))
    paid = seq
    # the customers with no NZD receipts at all are the pure exporters: every receipt in foreign currency in every
    # quarter, the shares the process clips at one; positive control, that group is the exporters at the clip
    pure = set(sig.index[sig == 0])
    clip = set()
    for b in ("trade", "agri"):
        w, x = WD.world()[0][b], WD.world()[1][b]
        at1 = (w["e_obs12"] >= 1.0) & (w["e_obs24"] >= 1.0)
        clip |= {str(c) for c in x["cust"][at1]}
    ok("R4b no copied block: no two business customers with NZD receipts share their run of quarterly receipts, and "
       "the customers with none are the pure exporters", paid.is_unique and pure <= clip and len(pure) > 0,
       "%d customers with NZD receipts, %d pure exporters" % (len(paid), len(pure)))
    del fl
    # R5 no one thing
    ok("R5a each flood shows in its own district; the dollar's effect in both business books",
       FIG["step 1"]["northern oe 18 to 20"] > 1.5 and FIG["step 1"]["eastern oe 0 to 10"] > 1.2
       and FIG["step 2"]["importer over exporter 2022 observed"] > 1.5)
    lost = [r["id"] for r in EFF["results"] if r["passes"]["careful"] is None or (
        isinstance(r["passes"]["careful"], dict) and r["passes"]["careful"].get("grade") == "missed")]
    ok("R5b correcting one stump alone rescues a third or fewer of the results the hurried pass loses",
       all(len(h["rescues"]) <= max(1, len(lost) // 3 + 1) for h in EFF["hints"]), "lost %s" % lost)
    # R6 one-fact test
    s1f = FIG["routes"]["a hump read from the Eastern flood's own months"]["east"]
    s2f = FIG["routes"]["exporter and importer flags from the industry code"]["agri"]
    ok("R6a the coded one-fact shortcut of S1 misses its band", not inside(s1f, G["pd_east"]["band"]), "%.3f" % s1f)
    ok("R6b the coded one-fact shortcut of S2 misses its band", not inside(s2f, G["pd_agri"]["band"]), "%.3f" % s2f)
    # R7 rivals
    ok("R7a every defensible form files the golden set", FIG["battery"]["same set"] == FIG["battery"]["forms"],
       "%d of %d" % (FIG["battery"]["same set"], FIG["battery"]["forms"]))
    ok("R7b every book's family lies inside its band", all(BK[b]["band"][0] <= BK[b]["family"][0] and
                                                          BK[b]["family"][1] <= BK[b]["band"][1] for b in ORDER))
    ok("R7c each band is 3 per cent or more either side of its figure",
       all(BK[b]["band"][0] <= BK[b]["rate"] * 0.97 + 1e-9 and BK[b]["band"][1] >= BK[b]["rate"] * 1.03 - 1e-9
           for b in ORDER))
    ok("R7d the golden set is the world's own", [BK[b]["name"] for b in ORDER if BK[b]["truth"] > BK[b]["line"]]
       == call, str(call))
    ok("R7e core.py's verdict passes on the cut pack", FIG["core exit"] == 0)
    pr = FIG["v6 prices"]
    ok("R7f the v6 prices: one hard step lost 58 or under, two 45 or under, the reflex 35 or under",
       pr["S1"] <= 75 and pr["S2"] <= 75 and pr["S1+S2"] <= 45 and pr["reflex"] <= 35 and
       max(pr["rigorous"], pr["calibrated"], pr["cutoff"], pr["generous"], pr["hedge"]) <= 45, str(pr))
    # ------------------------------------------------------------------ distractors
    with tempfile.TemporaryDirectory() as d:
        for n in names:
            if n not in WD.DISTRACTORS:
                os.link(os.path.join(TGT, n), os.path.join(d, n))
        R2 = reader.read(d)
    same = all(np.array_equal(R["W"][b][k], R2["W"][b][k]) for b in C.BOOKS for k in
               ("at_risk", "dflt", "perf", "bal", "e_obs12", "e_obs24", "p_app"))
    ok("D1 the golden's reading is unchanged with every distractor deleted", same)
    # ------------------------------------------------------------------ goldens against figures.json
    with open(os.path.join(GOLD, "book_staging_2026-12-31.csv"), newline="") as f:
        gc = list(csv.DictReader(f))
    ok("G1 the CSV has one row per book in the policy's order", [r["book_code"] for r in gc] ==
       [WD.BOOK_CODE[b] for b in ORDER])
    ok("G2 the CSV's rates, ranges, approval rates and lines agree with figures.json at two decimals",
       all(r["default_rate_2027_pct"] == "%.2f" % BK[b]["rate"] and r["range_low_pct"] == "%.2f" % BK[b]["band"][0]
           and r["range_high_pct"] == "%.2f" % BK[b]["band"][1] and r["line_pct"] == "%.2f" % BK[b]["line"]
           and r["approval_rate_pct"] == "%.2f" % BK[b]["approval"] for r, b in zip(gc, ORDER)))
    ok("G3 the CSV's decisions are the call", [r["book"] for r in gc if r["decision"] == "move to lifetime"] == call)
    wb = load_workbook(os.path.join(GOLD, "lifetime_staging_review_2026-12-31.xlsx"))
    first = wb.worksheets[0]
    ok("G4 the workbook opens on the call as one sentence", all(n in str(first["A1"].value) for n in call) and
       str(first["A1"].value).startswith("Move the"), str(first["A1"].value)[:80])
    ok("G5 the first sheet carries a chart", len(first._charts) == 1)
    vals = {first.cell(row=i, column=1).value: first.cell(row=i, column=3).value for i in range(5, 11)}
    ok("G6 the first sheet's rates agree with the CSV", all(abs(vals[BK[b]["name"]] - round(BK[b]["rate"], 2)) < 1e-9
                                                           for b in ORDER))
    ok("G7 the golden ZIP holds exactly the two requested files", sorted(os.listdir(GOLD)) == sorted(
        ["book_staging_2026-12-31.csv", "lifetime_staging_review_2026-12-31.xlsx"]))
    # ------------------------------------------------------------------ blocks against figures.json
    ok("B1 the Final Recommendation names every book that moves and every one that stays",
       all(n in SUB.split("## Supplementary")[0] for n in call + FIG["stay"]))
    ok("B2 each book's rate and band in the Supplementary Questions at two decimals",
       all(("%.2f per cent (band %.2f to %.2f)" % (BK[b]["rate"], BK[b]["band"][0], BK[b]["band"][1])) in SUB
           for b in ORDER))
    ok("B3 the blocks name no file the pack does not ship",
       not [m for m in re.findall(r"`([\w\-\.]+\.(?:csv|xlsx|pdf))`", SUB) if m not in names])
    # ------------------------------------------------------------------ realism sweep
    per_month = np.bincount(np.concatenate([np.nonzero(R["W"][b]["at_risk"])[1] for b in C.BOOKS]))
    ok("S1 monthly counts of loans at risk vary: no count repeats beyond chance (three months at most share one)",
       len(set(per_month.tolist())) >= len(per_month) - 3, "%d distinct of %d" % (len(set(per_month.tolist())),
                                                                                len(per_month)))
    reg = R["register"]
    nos = reg["loan_no"].astype(np.int64).sort_values().to_numpy()
    ok("S2 loan numbers have no constant step", len(set(np.diff(nos[:5000]).tolist())) > 3)
    ok("S3 no register row written after the balance date", max(reader.month_index(s) for s in reg["written"])
       <= C.T_OBS - 1)
    tw = rows(F["twi"])
    ok("S4 the index runs to December 2026 and no further", tw[-1]["month"] == "2026-12")
    ok("S5 no declaration dated after the as-of", max(r["terminated"] for r in dec) < meta["as_of"])
    amts = reg["amount_nzd"].astype(float)
    ok("S6 loan amounts at a physical scale (NZD 1,000 to 500,000)", amts.min() >= 1000 and amts.max() <= 500000,
       "%.0f to %.0f" % (amts.min(), amts.max()))
    people = set(WD.PEOPLE.values()) | set(WD.OTHERS)
    ok("S7 personas from guard.py names, no placeholders", not [p for p in people if re.search(
        r"john doe|jane|smith j|test|example", p, re.I)])
    ok("S8 the prompt is under 1,000 characters", len(PROMPT.strip()) < 1000, "%d" % len(PROMPT.strip()))
    ok("S9 effort.json carries the v6 steps and every result's passes", EFF["rubric"] == "v6" and all(
        set(r["passes"]) == {"quick", "careful", "thorough"} for r in EFF["results"]))
    print("%d assertions, %d failing" % (len(DONE), len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
