"""The generator's assertions on the cut pack (dataset-generation section 7.1 and section 11; determinism-check's
fork table). Reads target/, golden/, figures.json and submission.md; prints PASS lines and exits 1 on the first
failure. Run after make.py.

    python3 task3/generator/checks.py
"""
import csv
import json
import os
import re
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import openpyxl  # noqa: E402

import core  # noqa: E402
import docs  # noqa: E402
import pack  # noqa: E402
import reader  # noqa: E402

TASK = os.path.dirname(HERE)
T = os.path.join(TASK, "target")
GD = os.path.join(TASK, "golden")
NAMES, R, B = core.NAMES, core.R, core.B
F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
META = json.load(open(os.path.join(TASK, "metadata.json"), encoding="utf-8"))
SUB = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
NEVER = ["undercount", "miss rate", "correction factor", "calibration", "ride check", "deterrence", "visibility effect",
         "displacement", "natural rate", "reference condition", "clean label", "calibrat", "under-count"]
N = [0]


def ok(cond, what):
    if not cond:
        print("FAIL  %s" % what)
        sys.exit(1)
    N[0] += 1
    print("PASS  %s" % what)


def pdf_text(name):
    out = subprocess.run(["pdftotext", "-layout", os.path.join(T, name), "-"], capture_output=True, text=True).stdout
    return re.sub(r"\s+", " ", out)


def xlsx_text(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    return " ".join(str(v) for ws in wb for row in ws.iter_rows(values_only=True) for v in row if v is not None) + \
        " " + " ".join(ws.title for ws in wb)


def all_text():
    out = {}
    for name in sorted(os.listdir(T)):
        p = os.path.join(T, name)
        if name.endswith(".pdf"):
            out[name] = pdf_text(name)
        elif name.endswith(".xlsx"):
            out[name] = xlsx_text(p)
        elif name.endswith(".csv"):
            out[name] = open(p, encoding="utf-8").read()
    return out


def golden_from(cells, corr, D, fl):
    """The golden estimators on any reading of the records: (boardings by corridor and band, rate, lost revenue)."""
    W = dict(cells=cells, routes=None, corr=corr)
    Bg = core.boardings(W, "golden", F=core.fit_miss(W))
    eg = core.model(D, "base")[0]
    G = dict(growth=fl["growth"], fare=fl["fare"])
    return Bg, eg, core.loss(Bg, eg, G)


def inside(lost, label):
    bands = F["lost_2027_bands"]
    line = np.array([F["corridors"][n]["line"] for n in NAMES])
    outside = [n for c, n in enumerate(NAMES) if not bands[n][0] <= lost[c] <= bands[n][1]]
    call = [n for c, n in enumerate(NAMES) if lost[c] >= line[c]]
    ok(not outside and call == F["call"], "%s: every corridor's lost revenue inside its band, the set unchanged%s" % (
        label, "" if not outside else " (outside: %s)" % outside))


def main():
    files = sorted(os.listdir(T))
    text = all_text()
    # ------------------------------------------------------------------ input gates (dataset-generation section 3)
    cats = {"csv": "spreadsheet", "xlsx": "spreadsheet", "pdf": "document", "png": "image"}
    ok(len(files) >= 10, "%d usable files (10 or more)" % len(files))
    ok(len({cats[f.rsplit(".", 1)[1]] for f in files}) >= 2, "file categories: %s" % sorted({cats[f.rsplit(".", 1)[1]]
                                                                                            for f in files}))
    nrows = {f: sum(1 for _ in open(os.path.join(T, f), encoding="utf-8")) - 1 for f in files if f.endswith(".csv")}
    ok(nrows[pack.FILES["apc"]] >= 20000 and nrows[pack.FILES["checks"]] >= 20000,
       "two large messy CSVs: %s rows and %s rows" % (nrows[pack.FILES["apc"]], nrows[pack.FILES["checks"]]))
    ok(nrows[pack.FILES["ledger"]] / 55.0 >= 10, "the fare product sales ledger runs %.0f printed pages (55 lines a page)"
       % (nrows[pack.FILES["ledger"]] / 55.0))
    ok(set(META["distractor_files"]) == set(pack.DISTRACTORS) and all(d in files for d in pack.DISTRACTORS),
       "distractors shipped and declared only in metadata.json: %s" % ", ".join(pack.DISTRACTORS))
    rsrc = open(os.path.join(HERE, "reader.py"), encoding="utf-8").read()
    ok(not any(d in rsrc for d in pack.DISTRACTORS) and not any(k in rsrc for k in ("on_time_perf", "handheld_fault", "customer_feedback")),
       "the golden's reader never opens a distractor (each can be deleted with every figure unchanged)")
    ok(not any(re.search(r"readme|dictionary|notes|manifest|distractor|answer|golden", f, re.I) for f in files),
       "no file under target/ describes the pack or names its role")
    ok(not os.path.exists(os.path.join(T, "data_dictionary.docx")), "no data dictionary shipped (dataset-generation "
       "section 3; field definitions live in RP-1 and PCS-2)")
    # ------------------------------------------------------------------ never filed (the Build brief)
    blob = {k: v.lower() for k, v in text.items()}
    for wd in NEVER:
        hits = [k for k, v in blob.items() if wd in v]
        ok(not hits, "never filed: %r appears in no shipped file" % wd)
    ok("undercount" in "the counters undercount".lower() and "miss rate" in "a miss rate of".lower(),
       "never-filed sweep positive control")
    for name in (docs.FILES["policy"], docs.FILES["standard"]):
        t = blob[name]
        for pat in (r"crowd", r"busy door", r"more on (the way out|alightings)", r"riders (pay|leave) (when|on|if)",
                    r"plain[- ]clothes[^.]*(see|record|find) more", r"later (stops|hours)[^.]*fewer", r"why[^.]*plain",
                    r"accuracy[^.]*(overall|in service|at load)"):
            ok(not re.search(pat, t), "%s: no sentence on the process (%s)" % (name, pat))
    led = open(os.path.join(T, pack.FILES["ledger"]), encoding="utf-8").readline().lower()
    ok(not re.search(r"boarding|validation|tap|route|corridor", led), "the sales ledger carries no paid boardings, "
       "validations, taps or split by route or corridor: %s" % led.strip())
    fl = reader.filed(T)
    ok(np.all((fl["growth"] > 0.9) & (fl["growth"] < 1.1)), "the service plan files a factor only, no boardings level")
    sp = xlsx_text(os.path.join(T, docs.FILES["plan"])).lower()
    ok("boardings factor" in sp and not re.search(r"\b\d{3},\d{3}\b", sp), "the service plan holds no count of "
       "boardings")
    ok(len(re.findall(r"per cent", blob[docs.FILES["standard"]])) == 1, "the counting standard states one accuracy "
       "figure, the single-file test")
    chk_head = open(os.path.join(T, pack.FILES["checks"]), encoding="utf-8").readline().strip().split(",")
    ok(chk_head == pack.CHECK_HEAD and not any(re.search(r"mean|expect|clean|refer|flag|true", c) for c in chk_head),
       "the check log carries no expected count and no clean or reference flag")
    apc_head = open(os.path.join(T, pack.FILES["apc"]), encoding="utf-8").readline().strip().split(",")
    ok(not any(re.search(r"true|correct|adjust|miss|load_factor|manual", c) for c in apc_head),
       "the counter record carries no true, corrected or manual count")
    # ------------------------------------------------------------------ the records read back
    P = reader.read_all(T)
    D = P["D"]
    pl = D[:, 2] == 0
    ok(pl.any() and 60 * D[pl, 4].min() >= 60 - 1e-9, "no plain-clothes check before an hour into a sweep (earliest "
       "%.2f minutes)" % (60 * D[pl, 4].min()))
    ok(P["info"]["counters"]["stop_rows"] == 113462 and P["info"]["counters"]["cells"] == 5651 and len(D) == 226409
       and int(D[:, 5].sum()) == 2644605, "the conformed records are core.py's: 113,462 stop rows in 5,651 trip groups, "
       "226,409 checks, 2,644,605 riders")
    ok(np.array_equal(P["stops_register"], fl["stops"]), "the cost schedule's stops covered are the stop register's")
    ok(np.allclose(fl["cost"], 45.0 + 1.9 * fl["stops"]), "SF11 program cost is the team plus CAD 1.9 thousand a stop")
    # ------------------------------------------------------------------ the fork table (DESIGN_NOTE, semantic forks)
    pol, std = pdf_text(docs.FILES["policy"]), pdf_text(docs.FILES["standard"])
    for key, s in docs.LITERAL.items():
        home = std if key in ("boarding", "revenue_service", "bands", "single_file") else pol
        ok(re.sub(r"\s+", " ", s) in home, "filed sentence (%s) is in the shipped text" % key)
    Bg, eg, lost = golden_from(P["cells"], P["corr"], D, fl)
    G = dict(growth=fl["growth"], fare=fl["fare"])
    gl = np.array([F["lost_2027"][n] for n in NAMES])
    ok(np.allclose(np.round(lost, 1), gl), "the golden pipeline on the pack gives figures.json's lost revenue")
    ER = core.e_routes(D)
    ok(docs.LITERAL["rate"] in pol and abs(100 * core.share(Bg, eg)[6] - F["garrow_no_fare_pct"]) < 0.005 and
       core.share(Bg, ER["stratified"])[6] < 0.7 * core.share(Bg, eg)[6],
       "SF1 the share with no inspector about is the fit at plain clothes, boarding stop, hour zero, not the recorded")
    ok(docs.LITERAL["boarding"] in std and abs(Bg[7].sum() - F["holt_boardings_2026"]) < 0.5,
       "SF2 a boarding is a passage, not a recorded passage: Holt %.0f" % Bg[7].sum())
    ok(docs.LITERAL["lost"] in pol and np.allclose(lost, (Bg * eg).sum(1) * fl["growth"] * fl["fare"]),
       "SF3 lost revenue is unpaid boardings times Finance's average fare per paid boarding")
    ok(docs.LITERAL["carry"] in pol, "SF4 2027 boardings are 2026 boardings on the service plan's factor")
    flat = (Bg.sum(1) * core.share(Bg, eg)) * fl["growth"] * fl["fare"]
    ok(np.allclose(flat, lost), "SF5 the rate weighted across bands by boardings (the policy's sum over bands)")
    line = fl["cost"] / 0.6
    ok(docs.LITERAL["rule"] in pol and np.allclose(np.round(line, 1), [F["corridors"][n]["line"] for n in NAMES]),
       "SF6 the line is the corridor's cost over 0.60")
    yrs = sorted({ln[:4] for ln in open(os.path.join(T, pack.FILES["checks"]), encoding="utf-8") if ln[:2] == "20"})
    ok(docs.LITERAL["years"] in pol and yrs == ["2024", "2025", "2026"], "SF7 the check log is the last three calendar "
       "years: %s" % yrs)
    reg = P["reg"]
    ok(all(reg["corr"][reg["to_new"][o]] == reg["corr"][n] for o, n in reg["to_new"].items()),
       "SF8 old and new route numbers map to one corridor through the route register")
    ok("the minutes from the start of the sweep" in pol and D[:, 4].max() <= 6.5 + 1e-9,
       "SF9 hours into the sweep are hours since the sweep began (no value past 6.5)")
    ok("(0 at the stop where they boarded)" in pol and D[:, 3].min() == 0, "SF10 stop order counts stops ridden since "
       "the officers boarded, from 0")
    ok("Cost per stop" in xlsx_text(os.path.join(T, docs.FILES["cost"])), "SF11 the cost schedule files the "
       "cost per stop beside the team")
    cd, ci = reader.counters(T, reg, keep_deadhead=True)
    ok(docs.LITERAL["revenue_service"] in std, "SF12 runs out of service are not revenue service (PCS-2 section 1.2)")
    _, _, lost_dead = golden_from(cd, P["corr"], D, fl)
    inside(lost_dead, "SF12 same call with out-of-service runs kept")
    # ------------------------------------------------------------------ mess is neutral, item by item
    cdup, _ = reader.counters(T, reg, keep_dups=True)
    _, _, l1 = golden_from(cdup, P["corr"], D, fl)
    inside(l1, "re-posted uploads kept")
    craw, _ = reader.counters(T, reg, raw_routes=True)
    _, _, l2 = golden_from(craw, P["corr"], D, fl)
    inside(l2, "route numbers left unmapped (old and new numbers as separate routes)")
    c = open(os.path.join(T, pack.FILES["checks"]), encoding="utf-8").read().splitlines()
    keep = np.array([not ln.endswith(",PAPER") for ln in c[1:]])
    Bg3 = Bg
    eg3 = core.model(D[keep], "base")[0]
    l3 = core.loss(Bg3, eg3, G)
    inside(l3, "paper-keyed checks dropped")
    ok(abs(100 * core.share(Bg, eg3)[6] - F["garrow_no_fare_pct"]) < 0.5 * (F["garrow_no_fare_pct_band"][1] -
                                                                           F["garrow_no_fare_pct_band"][0]),
       "paper-keyed checks dropped: Garrow's share %.2f stays inside its band" % (100 * core.share(Bg, eg3)[6]))
    # ------------------------------------------------------------------ the hurried figures (each result's shortcut)
    raw = core.boardings(dict(cells=P["cells"], routes=None, corr=P["corr"]), "raw")
    ok(raw[7].sum() < F["holt_boardings_2026_band"][0], "R2 hurried: recorded Holt boardings %.0f fall outside the band"
       % raw[7].sum())
    ok(100 * core.share(Bg, ER["stratified"])[6] < F["garrow_no_fare_pct_band"][0], "R3 hurried: the recorded Garrow "
       "share falls outside the band")
    reflex = core.loss(raw, ER["stratified"], G)
    ok([n for c_, n in enumerate(NAMES) if reflex[c_] >= line[c_]] == ["Ashby", "Brook"], "R4 and R5 hurried: the "
       "records read as they stand fund Ashby and Brook only")
    # ------------------------------------------------------------------ deliverables agree
    ok(sorted(os.listdir(GD)) == sorted(["corridor_lost_fares_2027.csv", "inspection_program_2027.xlsx"]),
       "the golden folder holds exactly the two requested files")
    rows = list(csv.DictReader(open(os.path.join(GD, "corridor_lost_fares_2027.csv"), encoding="utf-8")))
    for rw in rows:
        n = rw["corridor"]
        cc = F["corridors"][n]
        ok(int(rw["boardings_2026_thousand"]) == cc["boardings_2026"] and
           float(rw["no_fare_share_no_inspector_pct"]) == cc["no_fare_pct"] and
           float(rw["lost_fare_revenue_2027_cad_thousand"]) == F["lost_2027"][n] and
           rw["clears_line"] == ("yes" if n in F["call"] else "no"), "golden CSV row %s agrees with figures.json" % n)
    wb = openpyxl.load_workbook(os.path.join(GD, "inspection_program_2027.xlsx"), data_only=True)
    ws = wb["Call"]
    seen = {}
    for row in ws.iter_rows(min_row=7, values_only=True):
        if row[0] in NAMES:
            seen[row[0]] = row
    ok(all(seen[n][2] == F["corridors"][n]["boardings_2026"] and seen[n][3] == F["corridors"][n]["no_fare_pct"] and
           seen[n][4] == F["lost_2027"][n] and seen[n][10] == F["corridors"][n]["clears"] for n in NAMES),
       "the workbook's first sheet agrees with the CSV and figures.json")
    ok(wb.sheetnames[0] == "Call" and not any(re.fullmatch(r"Sheet\d*", s) for s in wb.sheetnames),
       "workbook sheets named, the call first: %s" % wb.sheetnames)
    ok("%s thousand boardings" % "{:,}".format(int(F["holt_boardings_2026"])) in SUB and
       "%.2f per cent" % F["garrow_no_fare_pct"] in SUB, "submission.md states both components as figures.json does")
    for n in NAMES:
        b = F["lost_2027_bands"][n]
        ok("%s: %.1f (band %.1f to %.1f)" % (n, F["lost_2027"][n], b[0], b[1]) in SUB, "submission.md states %s's lost "
           "revenue with its band" % n)
    heads = re.findall(r"^## (.+)$", SUB, re.M)
    ok(heads == ["Tags", "Final Recommendation", "Supplementary Questions", "Critical Components", "Step-by-Step"],
       "submission.md holds the four blocks after the Tags, and no stump block before the runs: %s" % heads)
    ok("\u2014" not in SUB and not re.search(r"\$\d", SUB), "no em dash, no dollar sign before a digit")
    # ------------------------------------------------------------------ realism sweep
    fl_rows = list(csv.DictReader(open(os.path.join(T, pack.FILES["fleet"]), encoding="utf-8")))
    nums = sorted(int(r_["fleet_no"]) for r_ in fl_rows)
    gaps = np.diff(nums)
    ok(len(set(gaps.tolist())) > 3, "fleet numbers are not one arithmetic run")
    tick = [int(ln.split(",")[0][3:]) for ln in open(os.path.join(T, pack.FILES["faults"]), encoding="utf-8")
            .read().splitlines()[1:]]
    ok(len(set(np.diff(sorted(tick)).tolist())) > 3, "service desk tickets are not one arithmetic run")
    ok(not any(re.search(r"\bid_\d|_001\b|test|lorem|example", text[f], re.I) for f in files if f.endswith(".csv")),
       "no placeholder identifiers in the exports")
    asof = META["as_of"]
    late = [f for f in files if f.endswith(".csv") and
            max(re.findall(r"\b20\d\d-\d\d-\d\d\b", text[f]) or ["0"]) > asof]
    ok(not late, "no record dated after the as-of %s" % asof)
    with zipfile.ZipFile(os.path.join(TASK, "target.zip")) as z:
        ok(sorted(z.namelist()) == files, "target.zip holds exactly target/")
    print("checks: %d assertions passed" % N[0])


if __name__ == "__main__":
    main()
