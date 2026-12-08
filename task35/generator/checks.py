"""The build's assertions on the cut pack: the input gates, the pack read back to core.py's world, every row of the
semantic fork table (SF1 to SF10), the pins in their homes, the never-filed list with a positive control, the bar block
(R1 to R7), the admission tests the brief names, the distractors, the goldens against figures.json, and the realism
sweep. Reads target/, golden/, figures.json and effort.json as results.py wrote them.

    python3 task35/generator/checks.py
"""
import csv
import datetime as dt
import json
import os
import re
import subprocess
import sys
import zipfile

import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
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
FAILS, DONE = [], []
M = C.MEMBERS


def ok(name, cond, detail=""):
    print("%s  %-62s %s" % ("PASS" if cond else "FAIL", name, detail))
    DONE.append(name)
    if not cond:
        FAILS.append(name)


def rows(name):
    with open(os.path.join(TGT, name), newline="") as f:
        return list(csv.DictReader(f))


def pdf_text(name):
    out = subprocess.run(["pdftotext", "-layout", os.path.join(TGT, name), "-"], capture_output=True, text=True).stdout
    return re.sub(r"\s+", " ", out.replace("-\n", "-"))


def xlsx_text(path):
    wb = load_workbook(path, read_only=True)
    return " ".join(str(c) for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for c in row
                    if c is not None)


def inside(v, b):
    return b[0] <= v <= b[1]


def main():
    names = sorted(os.listdir(TGT))
    meta = json.load(open(os.path.join(TASK, "metadata.json")))
    # ------------------------------------------------------------------ input gates
    ok("I1 thirteen files, every one the brief names", names == sorted(F.values()), "%d files" % len(names))
    ok("I2 three formats (csv, xlsx, pdf)", {os.path.splitext(n)[1] for n in names} == {".csv", ".xlsx", ".pdf"})
    ref_rows = rows(F["refunds"])
    ok("I3 a CSV of 20,000 rows or more", len(ref_rows) >= 20000, "%d rows (%s)" % (len(ref_rows), F["refunds"]))
    jr = rows(F["journal"])
    dcr = rows(F["dc"])
    ok("I4 a second large CSV (10 to 20 printed pages or more)", len(jr) >= 600 and len(dcr) >= 600,
       "journal %d rows, returns log %d rows" % (len(jr), len(dcr)))
    ok("I5 metadata: source, pull date and license for every file",
       sorted(meta["files"]) == names and all(set(v) >= {"source", "pulled", "license"} for v in meta["files"].values()))
    ok("I6 distractors named only in metadata.json", sorted(meta["distractor_files"]) ==
       sorted(F[k] for k in WD.DISTRACTORS) and not any("distract" in n for n in names))
    bad = re.compile(r"golden|answer|truth|solution|trap|decoy|_v\d|copy|draft|seed|synthetic", re.I)
    ok("I7 no authoring name or system junk in target/", not any(bad.search(n) or n.startswith(".") for n in names))
    ok("I8 the reader never opens a distractor", not set(reader.FILES.values()) & {F[k] for k in WD.DISTRACTORS})
    # ------------------------------------------------------------------ the pack reads back to the world
    W = WD.world()
    Wp, counts = reader.read(TGT)
    ok("P1 no-receipt lines read back one for one", len(Wp["ref"]["val"]) == len(W["ref"]["val"]) and
       abs(Wp["ref"]["val"].sum() - W["ref"]["val"].sum()) < 0.01, "%d lines" % len(Wp["ref"]["val"]))
    ok("P2 the returns log's store lines read back", len(Wp["dc"]["val"]) == len(W["dc"]["val"]) and
       (np.sort(Wp["dc"]["arrive"]) == np.sort(W["dc"]["arrive"])).all())
    ok("P3 the journal's sales read back", all(len(Wp["journal"][s]["val"]) == len(W["journal"][s]["val"]) for s in M))
    L, Lp = W["ledger"], Wp["ledger"]
    ok("P4 the ledger's lines and month-end balances read back",
       len(Lp["taken"]) == len(L["taken"]) and len(Lp["applied"]) == len(L["applied"]) and
       all(abs(Lp["balance"][s][me] - L["balance"][s][me]) < 0.005 for s in L["studios"] for me in L["balance"][s]))
    wk_ok = all(abs(C.weekly(Wp, Wp["own"][s]) - C.weekly(W, W["own"][s])).max() < 0.00001 for s in W["stores"])
    ok("P5 weekly till sales read back to the pound", wk_ok)
    ok("P6 core.py's checks pass on the cut pack", FIG["core on the cut pack"].startswith("CORE PASS level 4"),
       FIG["core on the cut pack"])
    # ------------------------------------------------------------------ the semantic fork table
    yr = lambda s: s[:4] == "2026"
    void26 = {s: sum(float(r["line_value_gbp"]) for r in ref_rows if r["line_status"] == "VOIDED" and
                     yr(r["refund_ts"]) and "s%s" % r["store_no"] == s) / 1000.0 for s in M}
    train26 = {s: sum(float(r["line_value_gbp"]) for r in ref_rows if r["till_mode"] == "TRAINING" and
                      yr(r["refund_ts"]) and "s%s" % r["store_no"] == s) / 1000.0 for s in M}
    gold = FIG["remainders"]["golden"]
    sf1 = {s: gold[s] + void26[s] + train26[s] for s in M}
    ok("SF1 voided and training lines left in: same call", [s for s in M if sf1[s] > 30] == FIG["review"],
       ", ".join("%s %.1f" % (s, sf1[s]) for s in M))
    post = [r for r in dcr if r["return_route"] == "POST"]
    ok("SF2 store route only: the prompt and the policy say handed back in a store",
       "handed back" in PROMPT and len(post) > 0 and "handed back at any store" in pdf_text(F["policy"]))
    tot = FIG["chain total readings"]
    ok("SF3 the 2026 hand-back readings stay inside the band, same call",
       all(inside(v, FIG["graded"]["chain total"]["band"]) for v in tot.values()) and
       FIG["battery"]["every reading files the call"], "%.1f to %.1f" % (min(tot.values()), max(tot.values())))
    pol = pdf_text(F["policy"])
    ok("SF4 an exchange is one visit at one till (policy 5.1)", docs.LITERAL["exchange"] in pol)
    ok("SF5 the review line is measured on value (policy 8.2)", "in value" in pol and docs.LITERAL["review"] in pol)
    ok("SF6 a no-receipt refund has no receipt number (policy 3.1)",
       "A no-receipt refund is a refund keyed at a store till without a receipt number." in pol)
    ok("SF7 no admitted reading within one of the 30 line", FIG["battery"]["nearest overall"] > 1.0,
       "%.1f" % FIG["battery"]["nearest overall"])
    dtrue = {s: float(W["ref"]["val"][(W["ref"]["store"] == s) & (W["ref"]["kind"] == "D") &
                                      (W["year"][W["ref"]["day"]] == 2026)].sum()) / 1000.0 for s in C.STUDIO_MEMBERS}
    ok("SF8 the open-book movement is the deposits paid back in 2026",
       all(abs(FIG["graded"]["d_" + s]["golden"] - dtrue[s]) < 0.006 for s in C.STUDIO_MEMBERS),
       ", ".join("%s %.2f" % kv for kv in dtrue.items()))
    ok("SF9 a cancelled order's deposit is paid back in full (policy 6.2)", docs.LITERAL["deposit"] in pol)
    otext = xlsx_text(os.path.join(TGT, F["open"]))
    ok("SF10 open deposits at 31 December, by the file's field definition",
       docs.LITERAL["open"] in otext and "2026-12-31" in otext)
    # ------------------------------------------------------------------ pins and the never-filed list
    ok("PIN1 the review line in the policy (30,000 pounds)", "more than 30,000 pounds" in pol)
    ok("PIN2 the three permitted kinds in the policy (3.2)", docs.LITERAL["nr"] in pol)
    texts = {n: (pdf_text(n) if n.endswith(".pdf") else xlsx_text(os.path.join(TGT, n)) if n.endswith(".xlsx")
                 else open(os.path.join(TGT, n)).readline()) for n in names}
    never = re.compile(r"\bchance\b|coinciden|placebo|catchment|reverse order|roll-?forward|\bbalance method\b",
                       re.I)
    ok("N0 positive control: the same extractor finds 'exchange' in the policy", "exchange" in texts[F["policy"]])
    ok("N1 none of the never-filed words in any shipped text", not any(never.search(t) for t in texts.values()))
    ok("N2 no store on the returns log", "store" not in texts[F["dc"]].lower().split(",")[0:7] and
       "store" not in [h.strip() for h in texts[F["dc"]].split(",")])
    ok("N3 no exchange flag or link in the journal", {r["txn_type"] for r in jr} == {"SALE", "REFUND", "REFUND NR",
                                                                                     "VOID"})
    ok("N4 no cancellation line in the ledger", {r["line_type"] for r in rows(F["ledger"])} ==
       {"DEPOSIT TAKEN", "DEPOSIT APPLIED"})
    exl = xlsx_text(os.path.join(TGT, F["exceptions"]))
    ok("N5 the exception list carries no figure or rank", not re.search(r"\b\d+\.\d+\b|\brank", exl, re.I)
       and [w for w in exl.split() if re.fullmatch(r"s\d{3}", w)] == M)
    ok("N6 no web-calendar, pairing or derivation sentence in the policy",
       not re.search(r"web (sales|calendar|events?)|within \d+ minutes|taken less|month-end .* less", pol, re.I))
    # ------------------------------------------------------------------ the bar block
    hdrs = " ".join(open(os.path.join(TGT, n)).readline() for n in names if n.endswith(".csv")).lower()
    ok("R1 raw material: no shipped column holds a share, an exchange or a deposit paid back",
       not re.search(r"share|exchange|paid_back|cancel|catch", hdrs))
    Wv = dict(Wp)
    vr = [r for r in ref_rows if r["line_status"] == "VOIDED" and not r["receipt_no"]]
    pos = {r["pos_store_no"]: r["store"] for r in rows(F["stores"])}
    add = {"store": np.array([pos[r["store_no"]] for r in vr]),
           "day": np.array([reader._stamp(r["refund_ts"])[0] for r in vr]),
           "val": np.array([float(r["line_value_gbp"]) for r in vr])}
    Wv["ref"] = {k: np.concatenate([Wp["ref"][k], add[k]]) for k in ("store", "day", "val")}
    qv = {s: 100 * C.step1_fit(Wv, s) for s in ("s104", "s122", "s131")}
    ok("R2 neutral mess: voided lines left in keep every graded share in its band",
       all(inside(qv[s], FIG["graded"]["q_" + s]["band"]) for s in qv), ", ".join("%s %.3f" % kv for kv in qv.items()))
    dup_tot = sum(float(r["refund_value_gbp"]) for r in dcr if r["return_route"] == "STORE" and
                  "2026-01-03" <= r["booked_in_date"] <= "2027-01-02") / 1000.0
    ok("R2 neutral mess: re-scans counted twice keep the chain total in its band",
       inside(dup_tot, FIG["graded"]["chain total"]["band"]), "%.1f" % dup_tot)
    G = FIG["graded"]
    hur = [(k, G[k]["hurried"], G[k]["band"]) for k in G if "hurried" in G[k]]
    margin = all(not inside(h, [b[0] - 0.5 * (G[k]["golden"] - b[0]), b[1] + 0.5 * (b[1] - G[k]["golden"])])
                 for k, h, b in hur)
    ok("R3 hurried figures outside their bands stretched by half again", margin,
       "; ".join("%s %s" % (k, h) for k, h, b in hur))
    fstores = sorted({s for s, k in zip(W["ref"]["store"], W["ref"]["kind"]) if k == "F"})
    ok("R4 no plant: register refunds sit at stores off the list too", len([s for s in fstores if s not in M]) >= 2,
       ", ".join(fstores))
    kinds = {k: [] for k in "WXFD"}
    reasons = [r["reason_code"] for r in ref_rows if not r["receipt_no"] and r["line_status"] == "COMPLETE" and
               r["till_mode"] == "LIVE"]
    import pack
    lines = [l for l in pack.refund_lines() if l[10]]
    for l in lines:
        kinds[l[10]].append(l[6])
    shares = {k: {c: v.count(c) / max(len(v), 1) for c in pack.REASONS} for k, v in kinds.items()}
    gap = max(abs(shares["F"][c] - shares["W"][c]) for c in pack.REASONS)
    ok("R4 no plant: reason codes say nothing about the kind of line", gap < 0.02, "largest gap %.3f" % gap)
    ok("R5 no one thing: each hint rescues a third of the results or fewer",
       all(len(h["rescues"]) <= 2 for h in EFF["hints"]))
    alone = [j["alone"]["answer"] for j in EFF["factorial"]["judgments"] if j["kind"] == "stump"]
    ok("R6 one-fact test: each stump fixed alone still files a wrong set", all(a != FIG["review"] for a in alone),
       str(alone))
    adm_ok = all(inside(v[s], G["q_" + s]["band"]) for v in FIG["step 1"]["admitted"].values()
                 for s in ("s104", "s122", "s131"))
    adm_ok &= all(inside(v[s], G["x_" + s]["band"]) for v in FIG["step 2"]["admitted"].values()
                  for s in ("s117", "s131", "s153"))
    ok("R7 rivals: every admitted rebuild inside its band", adm_ok)
    ref1 = FIG["step 1"]["refused"]
    ok("R7 rivals: every refused share fit fails a printed test",
       all(not (0.90 <= v["sum"] <= 1.10) or v["median change pct"] > 10 for v in ref1.values())
       and FIG["step 1"]["no own-sales control sum"] > 1.10)
    ref2 = FIG["step 2"]["refused"]
    ok("R7 rivals: every refused netting fails a printed test",
       all(v["resid"] > 4 or abs(v["short"]) > 8 for v in ref2.values()))
    # ------------------------------------------------------------------ the brief's named rivals
    ex = "surge difference over the chain's own surge excess"
    ok("B1 the surge difference over the surge excess passes the sum test and fails year on year",
       0.90 <= ref1[ex]["sum"] <= 1.10 and ref1[ex]["median change pct"] > 10,
       "sum %.3f, move %.1f%%" % (ref1[ex]["sum"], ref1[ex]["median change pct"]))
    ok("B2 the surge difference, if admitted, would move the set (s117 out, s140 in)",
       FIG["route calls"]["surge excess"] == ["s122", "s131", "s140"])
    ok("B3 calendar-month levels refused by the year-on-year test",
       all(ref1[k]["median change pct"] > 10 for k in ref1 if "calendar-month" in k))
    ok("B4 calendar-month levels, if admitted, file the same set",
       FIG["route calls"]["calendar months 2025-26"] == FIG["review"] ==
       FIG["route calls"]["calendar months 2024-26"])
    gm = [k for k in FIG["step 2"]["admitted"] if k.startswith("gap mixture")]
    ok("B5 the gap mixture admitted and banded", len(gm) == 3)
    rb = [k for k in FIG["step 2"]["admitted"] if k.startswith("reverse-order")]
    ok("B6 the reverse-order baseline admitted by its own test", len(rb) == 2)
    ok("B7 the battery: 141 readings, every one the golden set", FIG["battery"]["readings"] == 141 and
       FIG["battery"]["every reading files the call"])
    ok("B8 the margin: nearest approach beyond twice the largest step spread",
       FIG["battery"]["nearest overall"] > FIG["battery"]["twice the largest step spread"],
       "%.1f against %.2f" % (FIG["battery"]["nearest overall"], FIG["battery"]["twice the largest step spread"]))
    ok("B9 independence: graded shares and exchanges without the deposit refunds",
       all(abs(FIG["independence"]["q without deposit refunds"][s] - G["q_" + s]["golden"]) < 0.0015
           for s in ("s104", "s122", "s131")) and
       all(abs(FIG["independence"]["x without deposit refunds"][s] - G["x_" + s]["golden"]) < 0.1
           for s in ("s117", "s131", "s153")))
    ok("B10 falsification: the golden netting run backwards finds about zero at s131",
       abs(FIG["step 2"]["falsification s131"]["golden"]) < 2.0)
    # ------------------------------------------------------------------ goldens
    gold_files = sorted(os.listdir(GOLD))
    ok("G1 the golden folder holds exactly the requested CSV and workbook",
       gold_files == ["covert_review_plan_2027.xlsx", "store_refund_bridge_2026.csv"])
    with open(os.path.join(GOLD, "store_refund_bridge_2026.csv"), newline="") as f:
        gc = {r["store"]: r for r in csv.DictReader(f)}
    good = all(abs(float(gc[s]["web_return_share_pct"]) - FIG["bridge"][s]["share pct"]) < 1e-9 and
               abs(float(gc[s]["exchange_refunds_gbp_k"]) - FIG["bridge"][s]["exchange refunds"]) < 1e-9 and
               abs(float(gc[s]["deposits_paid_back_gbp_k"]) - FIG["bridge"][s]["deposits paid back"]) < 1e-9 and
               abs(float(gc[s]["left_gbp_k"]) - gold[s]) < 1e-9 for s in M)
    ok("G2 the golden CSV states figures.json at the same rounding", good)
    wb = load_workbook(os.path.join(GOLD, "covert_review_plan_2027.xlsx"), read_only=True)
    ok("G3 the workbook opens on the review list", wb.sheetnames[0] == "Review list")
    wt = xlsx_text(os.path.join(GOLD, "covert_review_plan_2027.xlsx"))
    ok("G4 the workbook carries the 2026 chain total and the call", "2508.8" in wt and "s117, s122 and s131" in wt)
    sub = open(os.path.join(TASK, "submission.md")).read()
    ok("G5 submission.md about 25 kB or under, no em dash", len(sub.encode()) <= 26000 and "—" not in sub,
       "%d bytes" % len(sub.encode()))
    # ------------------------------------------------------------------ realism sweep
    asof = WD.AS_OF
    latest = max([r["refund_ts"][:10] for r in ref_rows] + [r["booked_in_date"] for r in dcr] +
                 [r["txn_ts"][:10] for r in jr])
    ok("S1 no record after the as-of date", latest <= asof, "latest %s, as of %s" % (latest, asof))
    tr = rows(F["trading"])
    vals = [r["till_sales_gbp"] for r in tr]
    ok("S2 no repeated weekly sales figure", len(set(vals)) > 0.99 * len(vals))
    ok("S3 store codes in three shapes across systems", {r["store_no"] for r in ref_rows[:2000]} and
       all(re.fullmatch(r"PB-\d{3}", r["branch"]) for r in rows(F["ledger"])[:200]) and
       all(re.fullmatch(r"s\d{3}", r["store"]) for r in tr[:200]))
    rid = [int(r["return_id"][2:]) for r in dcr[:5000]]
    steps = {b - a for a, b in zip(rid, rid[1:]) if b > a}
    ok("S4 no id column with a constant step", len(steps) > 1)
    neg = [r for r in ref_rows if float(r["line_value_gbp"]) <= 0]
    ok("S5 every refund line a positive value", not neg)
    ok("S6 no round graded figure", all(abs(G[k]["golden"] - round(G[k]["golden"])) > 1e-6 for k in G))
    stamps = [os.path.getmtime(os.path.join(TGT, n)) for n in names]
    ok("S7 every shipped file has its own save time", len(set(stamps)) == len(stamps))
    ok("S8 the exception list is dated after the year it lists", "7 January 2027" in exl)
    with zipfile.ZipFile(os.path.join(TGT, F["open"])) as z:
        core_xml = z.read("docProps/core.xml").decode()
    ok("S9 workbook metadata names the organisation's people, no library", "openpyxl" not in core_xml and
       "Pellbrook Finance" in core_xml)
    print("%s  checks: %d assertions, %d failing" % ("PASS" if not FAILS else "FAIL", len(DONE), len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
