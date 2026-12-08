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
import pandas as pd  # noqa: E402
import openpyxl  # noqa: E402

import core  # noqa: E402
import docs  # noqa: E402
import pack  # noqa: E402
import reader  # noqa: E402
import world as WD  # noqa: E402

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


S1F, S2F = "boardings 2026 %s (thousand)", "no-fare rate %s (per cent)"
B1, B2 = F["boardings_2026_bands"], F["no_fare_pct_bands"]
LINE = np.array([F["line"][n] for n in NAMES])


def funds(L_):
    return [n for c_, n in enumerate(NAMES) if L_[c_] >= LINE[c_]]


def in1(Bx):
    return sum(1 for c_, n in enumerate(NAMES) if B1[n][0] <= Bx.sum(1)[c_] <= B1[n][1])


def in2(Braw, rate):
    v = 100 * core.share(Braw, rate)
    return sum(1 for c_, n in enumerate(NAMES) if B2[n][0] <= v[c_] <= B2[n][1])


def inside(Bx, Braw, rate, lost, label):
    """A handling of the records that should move nothing: step 1's and step 2's eight figures inside their bands and
    the set unchanged."""
    a, b = in1(Bx), in2(Braw, rate)
    ok(a == 8 and b == 8 and funds(lost) == F["call"], "%s: step 1 %d of 8 and step 2 %d of 8 inside their bands, the "
       "set unchanged (%s)" % (label, a, b, ", ".join(funds(lost))))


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
    # ------------------------------------------------------------------ never filed (the Build brief, Addendum 30, 33(c))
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
    heads = {f: open(os.path.join(T, f), encoding="utf-8").readline().strip().lower() for f in files if f.endswith(".csv")}
    cap_pat = r"seat|place|capacity|planning.?load|load.?factor|crowd|left.?behind|standee|passengers.?per.?door|busy"
    ok(not any(re.search(cap_pat, h) for h in heads.values()) and
       not any(re.search(r"\b(seats|standing places|capacity|planning load|load factor|left behind)\b", blob[f])
               for f in files if f.endswith((".xlsx", ".pdf"))),
       "no file carries seats, places, capacity, a planning load, a crowding field or riders left behind")
    led = heads[pack.FILES["ledger"]]
    ok(not re.search(r"boarding|validation|tap|route|corridor", led), "the sales ledger carries no paid boardings, "
       "validations, taps or split by route or corridor: %s" % led)
    chk_head = open(os.path.join(T, pack.FILES["checks"]), encoding="utf-8").readline().strip().split(",")
    ok(chk_head == pack.CHECK_HEAD and not any(re.search(r"mean|expect|clean|refer|flag|true|seen|visib|condition|first", c)
                                               for c in chk_head),
       "the check log carries no expected count, no clean, reference, seen or condition flag: %s" % chk_head)
    apc_head = open(os.path.join(T, pack.FILES["apc"]), encoding="utf-8").readline().strip().split(",")
    ok(not any(re.search(r"true|correct|adjust|miss|load_?f|load_?per|^load$|manual|per_door|crowd|capac|seat", c) for c in apc_head),
       "the counter record carries no true, corrected, load or manual count: %s" % apc_head)
    ok(len(re.findall(r"per cent", blob[docs.FILES["standard"]])) == 1, "the counting standard states one accuracy "
       "figure, the single-file test")
    # ------------------------------------------------------------------ the service plan and the timetable (Addendum 34)
    fl = reader.filed(T)
    w = WD.world()
    PL0 = w["G"]["plan"]
    wbp = openpyxl.load_workbook(os.path.join(T, docs.FILES["plan"]), data_only=True)
    ok(wbp.sheetnames == ["Timetable changes", "Planning basis"], "the plan's sheets: %s" % wbp.sheetnames)
    basis = [v for r_ in wbp["Planning basis"].iter_rows(values_only=True) for v in r_ if v is not None]
    ok(basis == docs.PLAN_BASIS, "the Planning basis sheet carries the five sentences word for word and nothing else")
    tc_head = [r_ for r_ in wbp["Timetable changes"].iter_rows(values_only=True) if r_ and r_[0] == "Route"][0]
    ok([v for v in tc_head if v] == ["Route", "Corridor", "Change", "Takes effect", "Time band", "Trips each way",
                                     "Minutes on every trip"] and
       not any(v and re.search(r"hour|per ?cent|%|month|weight|factor|boardings|total", str(v), re.I) for v in tc_head),
       "the plan carries no hours, per cent, months, weight, factor or boardings column: %s" % [v for v in tc_head if v])
    tt_head = open(os.path.join(T, pack.FILES["timetable"]), encoding="utf-8").readline().strip().split(",")
    ok(tt_head == pack.TT_HEAD and not any(re.search(r"run|hour|minute|count|trips|per ?cent|weight|factor", c, re.I)
                                           for c in tt_head),
       "the timetable carries no running-time, hours or trip-count column: %s" % tt_head)
    sp = xlsx_text(os.path.join(T, docs.FILES["plan"])).lower()
    ok(not re.search(r"\b\d{1,3},\d{3}\b", sp) and not re.search(r"\b[01]\.\d{3}\b", sp) and
       not re.search(r"\b\d+\.\d+ ?(hours|%)", sp),
       "the service plan holds no count of boardings, no factor to three decimals and no hours or per cent figure")
    plan = fl["plan"]
    tt = pd.read_csv(os.path.join(T, pack.FILES["timetable"]), dtype=str)
    mins = lambda t_: 60 * int(t_.split(":")[0]) + int(t_.split(":")[1])
    dep = tt["departs"].map(mins)
    win = np.array([pack.TT_WINDOW[WD.BAND_LABEL.index(b_)] for b_ in tt["time_band"]])
    ok(len(tt) == int(PL0["n"].sum()) == 814 and tt["trip_id"].is_unique and ((dep >= win[:, 0]) & (dep < win[:, 1])).all()
       and (tt["arrives"].map(mins) > dep).all(),
       "the timetable: %d weekday trips, ids unique, every departure inside its band, every arrival after it" % len(tt))
    knew = {R_["new"]: R_ for R_ in w["routes"]}
    nm_ok = rt_ok = True
    for rno, x in plan["timetable"].items():
        R_ = knew[rno]
        st = w["stops"][R_["k"]]
        dn_ = {"To " + pack.place(st[-1]): 0, "To " + pack.place(st[0]): 1}
        for (d, b_), v in x["n"].items():
            nm_ok &= v == PL0["n"][R_["k"], dn_[d], b_]
            rt_ok &= x["rt"][(d, b_)] == PL0["rt"][R_["k"], dn_[d], b_]
    ok(nm_ok and rt_ok and len(plan["timetable"]) == 16 and sum(len(x["n"]) for x in plan["timetable"].values()) == 128,
       "the timetable's trips by route, direction and band are core.py's n, and every trip runs core.py's rt minutes")
    ok(len(plan["changes"]) == 16 and all(x["month"] in core.PLAN_MONTHS for x in plan["changes"]) and
       sorted((knew[x["route"]]["k"], x["kind"], x["band"], x["dn"], x["dmin"], x["month"]) for x in plan["changes"]) ==
       sorted((x["k"], x["kind"], x["band"], x["dn"], x["dmin"], x["month"]) for x in PL0["changes"]),
       "the plan's 16 changes are core.py's, each taking effect on the first of January, April, May, June or September 2027")
    labels = [r_ for r_ in wbp["Timetable changes"].iter_rows(values_only=True) if r_ and isinstance(r_[0], int)]
    ok(len(labels) == 16 and all((" more " in str(r_[2])) == ((r_[5] or r_[6]) > 0) and
                                 (" fewer " in str(r_[2])) == ((r_[5] or r_[6]) < 0) for r_ in labels),
       "every change in the planner's words agrees in sign with its trips or minutes")
    g3 = reader.plan_factor(plan)
    ok(np.array_equal(g3, np.array([F["factor_2027"][n] for n in NAMES])),
       "SF23 step 3's eight factors re-derived from the timetable and the plan by its Planning basis equal figures.json: %s"
       % g3.tolist())
    rh = reader.route_hours(plan)
    ok(round(min(rh.values()) + 1e-9, 1) == F["route_hours_range"][0] and round(max(rh.values()) + 1e-9, 1) == F["route_hours_range"][1]
       and all(abs(rh[x["route"]] - x["hours_2026"]) < 0.005 for x in F["plan"]),
       "each route's 2026 weekday service hours from the timetable equal the blocks' (%.1f to %.1f)" % (
           min(rh.values()), max(rh.values())))
    ok(np.array_equal(g3, w["G"]["growth"]), "the plan's factors are core.py's growth to three decimals")
    # ------------------------------------------------------------------ the fleet's capacity (Addendum 33)
    mx = {}
    for c in w["G"]["W"]["cells"]:
        t_ = np.max(np.cumsum(c["b"] - c["a"])) / c["n"]
        r_ = np.max(np.cumsum(c["on"] - c["off"])) / c["n"]
        a_ = mx.setdefault(c["vt"], [0.0, 0.0])
        a_[0], a_[1] = max(a_[0], t_), max(a_[1], r_)
    ok(all(mx[t][0] <= core.TYPES[t]["cap"] and mx[t][1] <= core.TYPES[t]["cap"] for t in range(4)),
       "every counter cell's true and recorded mean peak load per trip is at or under its type's capacity: %s" % "; ".join(
           "%s %.1f and %.1f of %d" % ("ABCD"[t], mx[t][0], mx[t][1], core.TYPES[t]["cap"]) for t in range(4)))
    # ------------------------------------------------------------------ the records read back
    P = reader.read_all(T)
    D = P["D"]
    pl = D[:, 2] == 0
    ok(pl.any() and 60 * D[pl, 4].min() >= 30 - 1e-9, "no plain-clothes check before 30 minutes into a sweep (earliest "
       "%.2f minutes)" % (60 * D[pl, 4].min()))
    ok(P["info"]["counters"]["stop_rows"] == 88384 and P["info"]["counters"]["cells"] == 4360 and len(D) == 234007
       and int(D[:, 5].sum()) == 2855430, "the conformed records are core.py's: 88,384 stop rows in 4,360 trip groups, "
       "234,007 checks, 2,855,430 riders")
    ok(np.array_equal(P["stops_register"], fl["stops"]), "the cost schedule's stops covered are the stop register's")
    # ------------------------------------------------------------------ the fork table (DESIGN_NOTE, semantic forks)
    pol, std = pdf_text(docs.FILES["policy"]), pdf_text(docs.FILES["standard"])
    for key, s_ in docs.LITERAL.items():
        home = std if key in ("boarding", "revenue_service", "bands", "single_file") else pol
        ok(re.sub(r"\s+", " ", s_) in home, "filed sentence (%s) is in the shipped text" % key)
    Bg, eg, lost = golden_from(P["cells"], P["corr"], D, fl)
    G = dict(growth=fl["growth"], fare=fl["fare"])
    Wp = dict(cells=P["cells"], routes=None, corr=P["corr"])
    Braw = core.boardings(Wp, "raw")
    ok(np.allclose(np.round(lost, 1), [F["lost_2027"][n] for n in NAMES]), "the golden pipeline on the pack gives "
       "figures.json's lost revenue (the Combine)")
    ok(all(round(Bg[c].sum()) == F["boardings_2026"][n] for c, n in enumerate(NAMES)), "step 1's eight figures equal "
       "figures.json")
    ok(all(round(100 * core.share(Braw, eg)[c], 2) == F["no_fare_pct"][n] for c, n in enumerate(NAMES)), "step 2's "
       "eight figures equal figures.json (the bands weighted by the recorded boardings)")
    ER = core.e_routes(D)
    m1, m2 = NAMES.index("Ashby"), NAMES.index("Garrow")
    ok(docs.LITERAL["rate"] in pol and core.share(Braw, ER["stratified"])[m2] < 0.7 * core.share(Braw, eg)[m2],
       "SF1 the share with no inspector about is the fit at plain clothes, boarding stop, hour zero, not the recorded")
    ru, rh = core.model(D, "base", at=(1.0, 0.0, 0.0))[0], core.model(D, "base", at=(0.0, 0.0, 1.0))[0]
    S_ = F["steps"]
    ok(funds(core.loss(Bg, ru, G)) != F["call"] and funds(core.loss(Bg, rh, G)) != F["call"] and
       abs(100 * core.share(Braw, ru)[m2] - S_["readings"]["read_uniformed"]["m2_pct"]) < 0.005 and
       abs(100 * core.share(Braw, rh)[m2] - S_["readings"]["read_hour_one"]["m2_pct"]) < 0.005,
       "SF1 the fit read at a uniformed team, hour zero funds %s (Garrow %.2f); at plain clothes, hour one, %s (%.2f)" % (
           ", ".join(funds(core.loss(Bg, ru, G))), 100 * core.share(Braw, ru)[m2], ", ".join(funds(core.loss(Bg, rh, G))),
           100 * core.share(Braw, rh)[m2]))
    cp = core.condition_pins(D)
    pn = S_["pins"]
    ok(round(cp["plain"], 2) == pn["plain_pct"] and round(cp["uniformed"], 2) == pn["uniformed_pct"] and
       min(cp["by_corridor"]) > 1 and min(cp["by_stop"]) > 1 and round(cp["first_plain"], 2) == 0.5 and int(cp["early_uniformed"]) == 7800,
       "SF1 the rows' pins: at the boarding stop one to two hours in, plain clothes %.2f against uniformed %.2f, more on "
       "every corridor (%.2f to %.2f times) and at each stop ridden (%.2f to %.2f times)" % (
           cp["plain"], cp["uniformed"], min(cp["by_corridor"]), max(cp["by_corridor"]), min(cp["by_stop"]),
           max(cp["by_stop"])))
    LIT_SWEEP_OK = ("when the first officers board a vehicle on the corridor that day" in SUB and
                    "none has been seen on the corridor that day" in SUB)
    # SF1 (F3): whole-hour categories of the time since the sweep began read the first hour's average; minute 0 its
    # own category lands every corridor inside its band (refitted here from the design's own columns, core's cuts)
    ii = D[:, 0].astype(int); bb = D[:, 1].astype(int); hh = D[:, 4]
    base_cols = [np.ones(len(D))] + [((ii == j // core.B) & (bb == j % core.B)).astype(float) for j in range(1, R * core.B)]
    cuts = [(1.0, 2.0), (2.0, 3.0), (3.0, 4.0), (4.0, 99.0)]
    def cat_fit(own0):
        Xd = np.column_stack(base_cols + [D[:, 2], D[:, 3], D[:, 2] * D[:, 3]] +
                             [((hh >= a_) & (hh < z_)).astype(float) for a_, z_ in ([(1e-9, 1.0)] if own0 else []) + cuts])
        bt = core.glm(Xd, D[:, 6], D[:, 5])
        return 100 * core.share(Braw, np.exp(np.r_[bt[0], bt[0] + bt[1:R * core.B]]).reshape(R, core.B))
    wh, m0 = cat_fit(False), cat_fit(True)
    hf = {x["name"]: x for x in S_["hours_forms"]}
    ok((round(wh[m1], 2), round(wh[m2], 2)) == (7.49, 10.43) and sum(1 for c_, n in enumerate(NAMES) if wh[c_] < B2[n][0]) == 8
       and (round(m0[m1], 2), round(m0[m2], 2)) == (8.00, 11.14) and all(B2[n][0] <= m0[c_] <= B2[n][1] for c_, n in enumerate(NAMES))
       and hf["whole-hour categories"]["scaled_deviance"] == 367.5 and hf["hour categories, the start of a sweep its own"]["scaled_deviance"] == 266.9
       and abs(wh[m1] - hf["whole-hour categories"]["Ashby"]) < 0.005 and abs(m0[m2] - hf["hour categories, the start of a sweep its own"]["Garrow"]) < 0.005
       and LIT_SWEEP_OK,
       "SF1 (F3) whole-hour categories: Ashby %.2f, Garrow %.2f, 8 of 8 below their bands (up 367.5); minute 0 its own "
       "category: Ashby %.2f, Garrow %.2f, all eight inside (up 266.9); RP-1 2.2 and 2.3 quoted in the blocks" % (
           wh[m1], wh[m2], m0[m1], m0[m2]))
    rpe = S_["readings"]["cut_plain_earliest"]
    pe = core.share(Braw, ER["cut_plain_earliest"])
    ok(rpe["m2_pct"] == round(100 * pe[m2], 2) and in2(Braw, ER["cut_plain_earliest"]) == rpe["inside"] == 0 and
       funds(core.loss(Bg, ER["cut_plain_earliest"], G)) == rpe["files"] == F["call"] and S_["plain_earliest_min"] == 30,
       "SF1 the earliest plain-clothes checks (first stop, 30 to 60 minutes in): Garrow %.2f, %d of 8 inside, the golden's "
       "set on the golden boardings; uniformed at hour zero %.2f; plain clothes at hour one %.2f" % (
           rpe["m2_pct"], rpe["inside"], S_["readings"]["read_uniformed"]["m2_pct"], S_["readings"]["read_hour_one"]["m2_pct"]))
    # SF27: the form of the hours effect, every row as core.py prints it (terms, scaled deviance, p, verdict, profile,
    # Ashby and Garrow step 2 per cent)
    SF27 = {"dress by hours": (1, -0.0, 0.85, "banded", 0.65, 8.06, 11.18),
            "hours squared and dress by hours": (2, -0.4, 0.81, "banded", 0.68, 8.02, 11.13),
            "a quadratic in the hours for each dress": (3, -0.9, 0.83, "banded", 0.68, 8.10, 11.24),
            "a cubic in the hours for each dress": (5, -1.9, 0.86, "banded", 0.70, 7.97, 11.06),
            "hours bending at 1, 2 and 4, the bends free by dress": (6, -2.3, 0.89, "banded", 0.71, 8.07, 11.20),
            "hours bending at 2 and 4, the slope and the bends free by dress": (5, -1.7, 0.88, "banded", 0.69, 8.03, 11.14),
            "hours squared": (1, -0.4, 0.52, "banded", 0.68, 8.03, 11.13),
            "hours bending at 1, 2 and 4": (3, -1.1, 0.77, "banded", 0.69, 8.04, 11.16),
            "hour categories, the start of a sweep its own": (4, 266.9, 5.5e-60, "refused", 0.72, 8.00, 11.14),
            "hour categories, the start of a sweep its own, the dress gap free by hour": (7, 264.4, 1.9e-59, "refused", 0.66, 7.94, 11.05),
            "whole-hour categories": (3, 367.5, 6.4e-82, "refused", 0.83, 7.49, 10.43),
            "whole-hour categories, the dress gap free by hour": (6, 363.0, 6.2e-81, "refused", 0.74, 7.42, 10.33),
            "hours as log(1 + h)": (0, 461.1, 2.7e-102, "refused", 2.89, 8.71, 12.16),
            "hours as log(1 + h), dress by hours": (1, 454.1, 9.4e-101, "refused", 3.02, 8.47, 11.82),   # 8.46 in the note: 8.465 on the cut
            "hours as their square root": (0, 637.4, 1.2e-140, "refused", 2.88, 8.96, 12.53)}
    base_row = [x for x in S_["condition_rebuilds"]["rows"] if x["name"] == "base"][0]
    ok(base_row["verdict"] == "admitted" and S_["condition_check"]["golden"] == 0.65 and len(SF27) + 1 == 16 and
       set(SF27) == set(hf), "SF27 the golden: the straight line shared by both dresses, read at hour 0 (admitted, profile 0.65)")
    for nm, (tm, sd, pv, vd, prof, a_, g_) in SF27.items():
        x = hf[nm]
        got = (x["terms"], abs(x["scaled_deviance"]) if sd == 0 else x["scaled_deviance"], x["p"], x["verdict"], x["profile"], x["Ashby"], x["Garrow"])
        ok(got == (tm, abs(sd) if sd == 0 else sd, pv, vd, prof, a_, g_) and
           (vd == "refused" or (x["files"] == F["call"] and x["inside"] == 8)),
           "SF27 %s: %+d terms, scaled deviance %+.1f, p %.2g, %s, profile %.2f, Ashby %.2f, Garrow %.2f%s" % (
               nm, tm, sd, pv, vd, prof, a_, g_, "" if vd == "refused" else ", files the call with step 2's eight figures inside"))
    ok(docs.LITERAL["boarding"] in std and Braw[m1].sum() < B1["Ashby"][0],
       "SF2 a boarding is a passage, not a recorded passage: Ashby recorded %.0f, restored %.0f" % (Braw[m1].sum(), Bg[m1].sum()))
    ok(docs.LITERAL["lost"] in pol and np.allclose(lost, (Bg * eg).sum(1) * fl["growth"] * fl["fare"]),
       "SF3 lost revenue is unpaid boardings times Finance's average fare per paid boarding")
    ok(docs.LITERAL["carry"] in pol, "SF4 2027 boardings are 2026 boardings on the service plan's factor")
    flat = (Bg.sum(1) * core.share(Bg, eg)) * fl["growth"] * fl["fare"]
    ok(np.allclose(flat, lost), "SF5 the rate weighted across bands by boardings (the policy's sum over bands)")
    line = fl["cost"] / 0.6
    ok(docs.LITERAL["rule"] in pol and np.allclose(np.round(line, 1), LINE), "SF6 the line is the corridor's cost over 0.60")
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
    ok("Cost per stop" in xlsx_text(os.path.join(T, docs.FILES["cost"])) and np.allclose(fl["cost"], 45.0 + 1.9 * fl["stops"]),
       "SF11 program cost is the team plus CAD 1.9 thousand a stop, as the cost schedule files it")
    cd, _ = reader.counters(T, reg, keep_deadhead=True)
    ok(docs.LITERAL["revenue_service"] in std, "SF12 runs out of service are not revenue service (PCS-2 section 1.2)")
    Bd, _, lost_dead = golden_from(cd, P["corr"], D, fl)
    inside(Bd, Braw, eg, lost_dead, "SF12 same call with out-of-service runs kept")
    # counter rebuilds, through core's own fit and statistics
    W = Wp
    REB = dict(core.REB_B)
    gap0 = core.counter_stats(W, "golden", F=core.fit_miss(W))["gap"]

    def crow(nm=None, **kw):
        Fx = core.fit_miss(W, **(REB[nm] if nm else kw))
        st = core.counter_stats(W, "golden", F=Fx)
        ratio = st["gap"] / gap0
        q8 = core.miss_curves(Fx)
        adm = ratio <= core.GAP_MAX and st["dev"] <= core.DEV_MAX and max(abs(v) for v in q8) <= core.QUIET_MAX
        return dict(ratio=ratio, dev=st["dev"], q8=q8, admitted=adm, B=st["B"], files=funds(core.loss(st["B"], eg, G)))
    r1, r2 = crow("load each side's own"), crow("load twice each side's own")
    ok(not r1["admitted"] and r1["files"] == F["call"] and not r2["admitted"] and r2["files"] == F["call"] and
       (round(r1["ratio"], 2), round(r1["dev"], 1), round(r1["B"][m1].sum())) == (1.09, 6.9, 1517) and
       (round(r2["ratio"], 2), round(r2["dev"], 1), round(r2["B"][m1].sum())) == (1.44, 10.3, 1490),
       "SF13 the load on a door: each side's own is refused (gap %.2f times, type %.1f, Ashby %.0f) and files the call; "
       "twice each side's own is refused (%.2f, %.1f, Ashby %.0f) and files the call" % (
           r1["ratio"], r1["dev"], r1["B"][m1].sum(), r2["ratio"], r2["dev"], r2["B"][m1].sum()))
    und = sum(1 for c_, n in enumerate(NAMES) if r1["B"][c_].sum() < B1[n][0])
    ok(und == 6 and "passages in and out per door per trip at the stop" in SUB and
       "%s per 100 off type D's against %s on passages in and out" % ("%.1f" % r1["dev"], "%.1f" % S_["counter_check"]["golden"]["type_disagreement"]) in SUB,
       "SF13 (F1) the blocks name the load as passages in and out per door per trip at the stop; each side's own puts %d "
       "of 8 under their bands and the blocks carry its refuting type disagreement, %.1f against %.1f" % (
           und, r1["dev"], S_["counter_check"]["golden"]["type_disagreement"]))
    logs = ["log above %d" % j for j in range(1, 6)] + ["log of one plus the load above 3", "log of one plus the load above 5"]
    lr = {nm: crow(nm) for nm in logs}
    ok(all(not v["admitted"] and v["files"] == F["call"] for v in lr.values()),
       "SF14 a log curve above a break: all five c x ln(load / b) rows and both c x ln(1 + load - b) rows are refused, "
       "each files the call")
    cr_ = {x["name"]: x for x in S_["counter_rebuilds"]["rows"]}
    for nm in ("knots 0.5,1,2,4,7,11,16,24", "quartic above 0"):
        q8 = crow(nm)["q8"]
        signed = max(abs(v) for v in q8)
        cs_ = [v / (100.0 - v) for v in q8]
        absfirst = 100 * max(abs(x) / (1 + abs(x)) for x in cs_)
        ok(abs(signed - cr_[nm]["missed_at_one_pct"]) < 0.005 and signed > core.QUIET_MAX and absfirst > core.QUIET_MAX,
           "SF15 %s: the statistic is the largest absolute value of the eight signed curves, %.2f (%.2f with |c| first), "
           "over %.1f under either reading" % (nm, signed, absfirst, core.QUIET_MAX))
    lb = core.link_test(D, "base", core._T)
    ok(lb[1] > core.P_MIN, "SF16 the log link: the square of its own predictor takes %.2f off, p %.2g" % lb)
    for nm, v, terms in core.REB_E:
        if "logit" in v:
            d_, p_ = core.link_test(D, v, terms)
            rt = core.model(D, v, terms)[0]
            ok(p_ < core.P_MIN and funds(core.loss(Bg, rt, G)) == F["call"],
               "SF16 %s: refused on its link test (%.1f, p %.2g); files the call (step 2 %d of 8 inside the bands, set by "
               "the kept rebuilds only)" % (nm, d_, p_, in2(Braw, rt)))
    for nm in ("rows unscaled", "rows scaled by one over passages", "rows scaled by one over trips", "rows scaled by one over root trips"):
        x = crow(nm)
        ok(x["admitted"] and 1585 <= round(x["B"][m1].sum()) <= 1588 and x["files"] == F["call"],
           "SF17 %s: admitted, Ashby %.0f thousand (1,585 to 1,588), files the call" % (nm, x["B"][m1].sum()))
    erow = {x["name"]: x for x in S_["condition_rebuilds"]["rows"]}
    for nm, v, verdict in (("dress effect by corridor", "free(d@corr)", "banded"),
                           ("dress and hours effects by corridor", "free(dh@corr)", "banded"),
                           ("all three effects by corridor", "free(dsh@corr)", "banded"),
                           ("all four effects by corridor", "free(dsxh@corr)", "banded")):
        rt = core.model(D, v)[0]
        ok(erow[nm]["verdict"] == verdict and funds(core.loss(Bg, rt, G)) == F["call"] and in2(Braw, rt) == 8,
           "SF18 %s: %s, files the call with step 2's eight figures inside their bands" % (nm, verdict))
    sk_ = []
    for f_ in (0.6, 0.7, 0.8):
        x = crow(kn=core.KN * f_, per="side1")
        sk_.append(x)
    ok(all(not x["admitted"] and x["files"] == F["call"] for x in sk_) and
       [(y["gap_ratio"], y["type_disagreement"], y["m1_boardings"]) for y in S_["side1_knots"]] ==
       [(round(x["ratio"], 2), round(x["dev"], 1), round(x["B"][m1].sum())) for x in sk_],
       "SF19 each side's own load is refused and, with the knots at 0.6, 0.7, 0.8 of the base's, refused again (%s); each "
       "files the call" % "; ".join("%.2f, %.1f, Ashby %.0f" % (x["ratio"], x["dev"], x["B"][m1].sum()) for x in sk_))
    cw = 100 * core.share(Bg, eg)
    ok(round(cw[m2], 2) == S_["corrected_weights"]["rate"]["Garrow"] and in2(Bg, eg) == 8,
       "SF20 step 2 with the bands weighted by the corrected boardings: Garrow %.2f against %.2f, all eight inside" % (
           cw[m2], F["no_fare_pct"]["Garrow"]))
    n_ck, _ = core.cells(D, np.ones(len(D), bool))
    ck = 100 * (n_ck * eg).sum(1) / n_ck.sum(1)
    out_ck = sum(1 for c_, n in enumerate(NAMES) if not B2[n][0] <= ck[c_] <= B2[n][1])
    ok((round(ck[m1], 2), round(ck[m2], 2)) == (S_["checked_weights"]["rate"]["Ashby"], S_["checked_weights"]["rate"]["Garrow"])
       and out_ck == S_["checked_weights"]["outside"] >= 1 and funds(core.loss(Bg, eg, G)) == F["call"]
       and "never by the riders the officers checked" in SUB and "the share of its riders" in SUB,
       "SF20 (F3) weighted by the riders the officers checked: Ashby %.2f, Garrow %.2f, %d of 8 out of band, the same call "
       "(lost revenue sums band by band); the blocks pin the weighting by riders" % (ck[m1], ck[m2], out_ck))
    Lf = lambda gr: (Bg * eg).sum(1) * gr * fl["fare"]
    fy = reader.plan_factor(plan, "full_year")
    ok(int((fy != g3).sum()) == 8 and (round(float(fy[m1]), 3), round(float(fy[m2]), 3)) == (1.059, 0.959) and
       funds(Lf(fy)) == F["call"] and fy.tolist() == [F["factor_readings"]["full_year"][n] for n in NAMES],
       "SF21 counting every change for the whole year moves %d of 8 factors (Ashby %.3f against %.3f, Garrow %.3f "
       "against %.3f) and files the set" % (int((fy != g3).sum()), fy[m1], g3[m1], fy[m2], g3[m2]))
    wkd = reader.plan_factor(plan, "weekdays")
    ok(np.array_equal(wkd, g3) and wkd.tolist() == [F["factor_readings"]["weekdays"][n] for n in NAMES],
       "SF21 and SF25 the months weighted by their weekdays in 2027 give the same eight factors")
    uw = reader.plan_factor(plan, "unweighted")
    ok(int((uw != g3).sum()) == 3 and np.abs(uw - g3).max() <= 0.004 + 1e-9 and funds(Lf(uw)) == F["call"] and
       round(float(uw[NAMES.index("Calder")]), 3) == 0.977 and uw.tolist() == [F["factor_readings"]["unweighted"][n] for n in NAMES],
       "SF22 the plain average of a corridor's two routes moves %d of 8 factors (Calder %.3f against %.3f) and files the set" % (
           int((uw != g3).sum()), uw[NAMES.index("Calder")], g3[NAMES.index("Calder")]))
    to = reader.plan_factor(plan, "trips_only")
    ok(int((to != g3).sum()) == 8 and funds(Lf(to)) == F["call"] and
       to.tolist() == [F["factor_readings"]["trips_only"][n] for n in NAMES] and
       docs.PLAN_BASIS[1].startswith("A corridor's weekday service hours are the scheduled running time"),
       "SF24 a change sized in weekday trips in place of weekday service hours moves %d of 8 factors (Ashby %.3f) and files "
       "the set; the Planning basis defines service hours as running time" % (int((to != g3).sum()), to[m1]))
    ok("the average over the twelve months of 2027" in docs.PLAN_BASIS[2] and np.array_equal(wkd, g3),
       "SF25 the months of 2027 as twelfths (the basis's average over the twelve months) or by their weekdays: same figures")
    ra = reader.plan_factor(plan, "route_avg")
    dd = np.abs(ra - g3)
    ok(int((ra != g3).sum()) == 7 and 0.001 - 1e-9 <= dd[dd > 0].min() and dd.max() <= 0.003 + 1e-9 and
       funds(Lf(ra)) == F["call"] and "carries that band's scheduled running time" in docs.PLAN_BASIS[3] and
       ra.tolist() == [F["factor_readings"]["route_avg"][n] for n in NAMES],
       "SF26 an added or withdrawn trip at the route's average running time moves %d of 8 factors by 0.001 to 0.003 and "
       "files the set; the basis gives it its band's running time" % int((ra != g3).sum()))
    ad = reader.plan_factor(plan, "additive")
    da = np.abs(ad - g3)
    ok(funds(Lf(ad)) == F["call"] and da.max() <= 0.003 + 1e-9 and (da.max() == 0 or da[da > 0].min() >= 0.001 - 1e-9) and
       ad.tolist() == [F["factor_readings"]["additive"][n] for n in NAMES] and
       "exact at three decimals" in SUB and "lies outside it" in SUB,
       "SF26 (tolerance) the growth and the service change added rather than compounded moves %d of 8 factors by up to "
       "%.3f and files the set; the blocks state step 3 exact at three decimals, so it and the route-average running "
       "time lie outside the tolerance" % (int((ad != g3).sum()), da.max()))
    gu = reader.plan_factor(plan, rnd=False)
    Lu = Lf(gu)
    near = min(abs(lost / line - 1))
    ok(funds(Lu) == F["call"] and round(100 * near, 1) == 9.0 and NAMES[int(np.argmin(abs(lost / line - 1)))] == "Dunmore",
       "SF23 the factor unrounded files the same set; the nearest corridor, Dunmore, is %.1f per cent from its line" % (100 * near))
    # ------------------------------------------------------------------ mess is neutral, item by item
    cdup, _ = reader.counters(T, reg, keep_dups=True)
    B_, _, l1 = golden_from(cdup, P["corr"], D, fl)
    inside(B_, Braw, eg, l1, "re-posted uploads kept")
    craw, _ = reader.counters(T, reg, raw_routes=True)
    B_, _, l2 = golden_from(craw, P["corr"], D, fl)
    inside(B_, Braw, eg, l2, "route numbers left unmapped (old and new numbers as separate routes)")
    c = open(os.path.join(T, pack.FILES["checks"]), encoding="utf-8").read().splitlines()
    keep = np.array([not ln.endswith(",PAPER") for ln in c[1:]])
    ok(keep.sum() < len(keep), "paper-keyed rows found: %d" % (len(keep) - keep.sum()))
    eg3 = core.model(D[keep], "base")[0]
    inside(Bg, Braw, eg3, core.loss(Bg, eg3, G), "paper-keyed checks dropped")
    # ------------------------------------------------------------------ the hurried figures (each result's shortcut)
    ok(in1(Braw) == 0, "R2 hurried: boardings as recorded, none of the eight inside step 1's bands (Ashby %.0f)" % Braw[m1].sum())
    ok(in2(Braw, ER["stratified"]) == 0, "R3 hurried: the recorded share by corridor and band, none of the eight inside "
       "step 2's bands (Garrow %.2f)" % (100 * core.share(Braw, ER["stratified"])[m2]))
    ok(int((fy == g3).sum()) == 0, "R4 hurried: every change for the whole year, 0 of 8 factors exact")
    reflex = core.loss(Braw, ER["stratified"], G)
    ok(funds(reflex) == F["recorded_call"] == ["Brook", "Calder"], "R5 and R6 hurried: the records read as they stand "
       "fund Brook and Calder only")
    # ------------------------------------------------------------------ deliverables agree
    ok(sorted(os.listdir(GD)) == sorted(["corridor_lost_fares_2027.csv", "inspection_program_2027.xlsx"]),
       "the golden folder holds exactly the two requested files")
    rows = list(csv.DictReader(open(os.path.join(GD, "corridor_lost_fares_2027.csv"), encoding="utf-8")))
    ok([rw["corridor"] for rw in rows] == NAMES, "golden CSV: one row per corridor, alphabetical")
    for rw in rows:
        n = rw["corridor"]
        ok(int(rw["boardings_2026_thousand"]) == F["boardings_2026"][n] and
           float(rw["no_fare_share_no_inspector_pct"]) == F["no_fare_pct"][n] and
           float(rw["boardings_factor_2027"]) == F["factor_2027"][n] and
           float(rw["lost_fare_revenue_2027_cad_thousand"]) == F["lost_2027"][n] and
           float(rw["line_cad_thousand"]) == F["line"][n] and rw["funded"] == ("yes" if n in F["call"] else "no"),
           "golden CSV row %s agrees with figures.json" % n)
    wb = openpyxl.load_workbook(os.path.join(GD, "inspection_program_2027.xlsx"), data_only=True)
    seen = {row[0]: row for row in wb["Call"].iter_rows(min_row=7, values_only=True) if row[0] in NAMES}
    ok(all(seen[n][2] == F["boardings_2026"][n] and seen[n][3] == F["no_fare_pct"][n] and seen[n][4] == F["factor_2027"][n]
           and seen[n][5] == F["lost_2027"][n] and seen[n][9] == ("yes" if n in F["call"] else "no") for n in NAMES),
       "the workbook's first sheet agrees with the CSV and figures.json")
    ok(wb.sheetnames == ["Call", "1 Boardings 2026", "2 No-fare share", "3 2027 factor", "4 Lost revenue 2027",
                         "5 Other readings", "6 Rebuilds"], "workbook sheets: the call first, one per step, the Combine, "
       "the readings and the rebuilds: %s" % wb.sheetnames)
    ok({r_[0] for r_ in wb["6 Rebuilds"].iter_rows(values_only=True) if r_ and r_[0]} >= set(cr_) | set(erow),
       "the workbook carries every rebuild of both fits with its test")
    gwb_ = openpyxl.load_workbook(os.path.join(GD, "inspection_program_2027.xlsx"))
    gtext_ = " ".join(c_.value for ws_ in gwb_ for r_ in ws_.iter_rows() for c_ in r_ if isinstance(c_.value, str)) + \
        " " + " ".join(ws_.title for ws_ in gwb_) + " " + \
        open(os.path.join(GD, "corridor_lost_fares_2027.csv"), encoding="utf-8").read()
    # ------------------------------------------------------------------ submission.md agrees
    heads = re.findall(r"^## (.+)$", SUB, re.M)
    ok(heads == ["Tags", "Final Recommendation", "Supplementary Questions", "Step-by-Step", "Alternative Answers / Paths"],
       "submission.md holds the blocks of 2026-12-07 after the Tags, no Critical Components and no stump block before "
       "the runs: %s" % heads)
    ok(re.findall(r"^### (Independent step \d|Combine)", SUB, re.M) == ["Independent step 1", "Independent step 2",
                                                                        "Independent step 3", "Combine"],
       "the Step-by-Step carries three labelled independent steps and a Combine")
    fr = SUB[SUB.index("## Final Recommendation"):SUB.index("## Supplementary Questions")]
    ok(not re.search(r"\d", fr) and all(n in fr for n in F["call"] + F["rejected"]), "the Final Recommendation names "
       "the call and the rejected corridors and states no figure")
    for n in NAMES:
        ok("%s: %s (band %s to %s)." % (n, "{:,}".format(int(round(F["boardings_2026"][n]))), "{:,}".format(int(B1[n][0])),
                                       "{:,}".format(int(B1[n][1]))) in SUB and
           "%s: %.2f (band %.2f to %.2f)." % (n, F["no_fare_pct"][n], B2[n][0], B2[n][1]) in SUB and
           "%s: %.3f." % (n, F["factor_2027"][n]) in SUB and
           "%s %s against %s" % (n, "%.1f" % F["lost_2027"][n], "%.1f" % F["line"][n]) in SUB,
           "submission.md states %s's three figures with their bands and its lost revenue against the line" % n)
    PJ = json.load(open(os.path.join(TASK, "pipeline.json"), encoding="utf-8"))
    ok("\u2014" not in SUB and not re.search(r"\$\d", SUB) and "\u2014" not in gtext_, "no em dash, no dollar sign "
       "before a digit")
    ok("\n|" not in SUB and "| --- |" not in SUB and "|---|" not in SUB, "no markdown table in submission.md")
    proc_ = re.compile(r"re-judge|judge|addendum|core\.py|precut|stump|architect|fork table|leak|rubric|run route|"
                       r"golden|synthetic|seed|\bsf\d", re.I)
    ok(not proc_.search(SUB.split("\n", 1)[1]) and not proc_.search(gtext_), "no process word in submission.md or the "
       "goldens' text: %s" % sorted({m_.group(0) for m_ in proc_.finditer(SUB.split("\n", 1)[1] + " " + gtext_)}))
    sci_ = re.compile(r"\d(?:\.\d+)?[eE][-+]?\d+")
    ok(not sci_.search(SUB) and not sci_.search(gtext_), "no figure in scientific notation in submission.md or the "
       "goldens' text")
    prm_ = open(os.path.join(TASK, "prompt.txt"), encoding="utf-8").read()
    ok("when they see no inspector about" in prm_ and SUB.count("when they see no inspector about") >= 2,
       "the prompt's phrase, mirrored in the Supplementary Questions and the Step-by-Step")
    ok(S_["variants"] == 1187 and S_["battery_pairs"] == 1188 and "1,188 pairs, the base pair one of them, so 1,187 variants" in SUB,
       "the battery is 1,188 pairs, the golden one of them: 1,187 variants, one call")
    ttr = list(csv.DictReader(open(os.path.join(T, pack.FILES["timetable"]), encoding="utf-8")))
    hm_ = re.compile(r"^(?:[01]\d|2[0-4]):[0-5]\d$")
    ok(all(hm_.match(r_["departs"]) and hm_.match(r_["arrives"]) and r_["departs"] < "24:00" for r_ in ttr) and
       all(re.match(r"^WK26-\d{5}$", r_["trip_id"]) and re.match(r"^\d+-\d{2}$", r_["block"]) and
           r_["block"].split("-")[0] == r_["route"] for r_ in ttr) and
       all(r_["direction"].startswith("To ") for r_ in ttr),
       "realism: the timetable's times are HH:MM (past midnight as 24:MM), trip ids and blocks in the scheduler's form")
    # ------------------------------------------------------------------ realism sweep
    apc = list(csv.DictReader(open(os.path.join(T, pack.FILES["apc"]), encoding="utf-8")))
    per = [max(int(r_["pass_on"]), int(r_["pass_off"])) / int(r_["trips"]) for r_ in apc if int(r_["trips"]) > 0]
    ok(min(min(int(r_["pass_on"]), int(r_["pass_off"])) for r_ in apc) >= 0 and max(per) <= 108,
       "counts against trips: every stop row's passages per trip at or under the largest bus's 108 places (largest %.1f)"
       % max(per))
    mv = sorted({r_["service_month"] for r_ in apc})
    ok(mv[0] == "2026-01" and mv[-1] == "2026-12", "counter record months inside 2026: %s to %s" % (mv[0], mv[-1]))
    ok(np.all((D[:, 6] >= 0) & (D[:, 6] <= D[:, 5])) and np.all(D[:, 5] >= 1),
       "rates between 0 and 1: every check's riders without a valid fare between 0 and its riders checked")
    shares = [F["no_fare_pct"][n] for n in NAMES] + [x for n in NAMES for b in F["bands"][n].values()
                                                       for x in (b["no_fare_pct"], b["recorded_no_fare_pct"])]
    ok(all(0 < x < 100 for x in shares), "every stated share between 0 and 100 per cent")
    dates = re.findall(r"\b(20\d\d-\d\d-\d\d)\b", open(os.path.join(T, pack.FILES["checks"]), encoding="utf-8").read())
    ok(min(dates) >= "2024-01-01" and max(dates) <= "2026-12-31", "check log dates inside 2024 to 2026: %s to %s" % (
        min(dates), max(dates)))
    fl_rows = list(csv.DictReader(open(os.path.join(T, pack.FILES["fleet"]), encoding="utf-8")))
    nums = sorted(int(r_["fleet_no"]) for r_ in fl_rows)
    ok(len(set(np.diff(nums).tolist())) > 3, "fleet numbers are not one arithmetic run")
    tick = [int(ln.split(",")[0][3:]) for ln in open(os.path.join(T, pack.FILES["faults"]), encoding="utf-8")
            .read().splitlines()[1:]]
    ok(len(set(np.diff(sorted(tick)).tolist())) > 3, "service desk tickets are not one arithmetic run")
    ok(not any(re.search(r"\bid_\d|_001\b|test|lorem|example", text[f], re.I) for f in files if f.endswith(".csv")),
       "no placeholder identifiers in the exports")
    asof = META["as_of"]
    late = [f for f in files if f.endswith(".csv") and
            max(re.findall(r"\b20\d\d-\d\d-\d\d\b", text[f]) or ["0"]) > asof]
    ok(not late, "no record dated after the as-of %s" % asof)
    ok("brings the corridor figures to the Board's regular February meeting, at which the Board votes on the corridors "
       "the program runs on in the coming year" in pol, "RP-1 section 3.3 names the Board's vote at its February meeting")
    if os.path.exists(os.path.join(TASK, "target.zip")):
        with zipfile.ZipFile(os.path.join(TASK, "target.zip")) as z:
            ok(sorted(z.namelist()) == files, "target.zip holds exactly target/")
    print("checks: %d assertions passed" % N[0])


if __name__ == "__main__":
    main()
