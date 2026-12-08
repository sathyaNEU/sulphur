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
    # ------------------------------------------------------------------ the service plan (Addendum 24, 29)
    fl = reader.filed(T)
    wbp = openpyxl.load_workbook(os.path.join(T, docs.FILES["plan"]), data_only=True)
    ok("Planning basis" in wbp.sheetnames and "Timetable changes" in wbp.sheetnames, "the plan's sheets: %s" % wbp.sheetnames)
    basis = " ".join(str(v) for r_ in wbp["Planning basis"].iter_rows(values_only=True) for v in r_ if v is not None)
    ok(all(t_ in basis for t_ in docs.PLAN_BASIS), "the Planning basis sheet carries the three sentences word for word")
    tc_head = [r_ for r_ in wbp["Timetable changes"].iter_rows(values_only=True) if r_ and r_[0] == "Route"][0]
    ok(not any(v and re.search(r"factor|month|weight|total|boardings", str(v), re.I) for v in tc_head),
       "the plan carries no factor, months-in-effect, weight, total or boardings column: %s" % [v for v in tc_head if v])
    sp = xlsx_text(os.path.join(T, docs.FILES["plan"])).lower()
    ok(not re.search(r"\b\d{1,3},\d{3}\b", sp) and not re.search(r"\b[01]\.\d{3}\b", sp),
       "the service plan holds no count of boardings and no factor to three decimals")
    plan = fl["plan"]
    ok(len(plan) == 16 and all(x["month"] in ("January", "May", "September") for x in plan),
       "every effective date is the first of January, May or September 2027 (16 routes)")
    labels = [r_ for r_ in wbp["Timetable changes"].iter_rows(values_only=True) if r_ and isinstance(r_[0], int)]
    def is_cut(lab):
        m_ = re.search(r"headway (\d+) to (\d+)", lab)
        return bool(re.search(r"reduced|removed|withdrawn", lab)) or bool(m_ and int(m_.group(2)) > int(m_.group(1)))
    ok(len(labels) == 16 and all((r_[4] < 0) == is_cut(str(r_[2])) for r_ in labels),
       "every change label agrees in sign with its hours change")
    g3 = reader.plan_factor(plan)
    ok(np.array_equal(g3, np.array([F["factor_2027"][n] for n in NAMES])),
       "SF23 step 3's eight factors re-derived from the plan by its Planning basis equal figures.json: %s" % g3.tolist())
    w = WD.world()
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
    ok(pl.any() and 60 * D[pl, 4].min() >= 60 - 1e-9, "no plain-clothes check before an hour into a sweep (earliest "
       "%.2f minutes)" % (60 * D[pl, 4].min()))
    ok(P["info"]["counters"]["stop_rows"] == 88384 and P["info"]["counters"]["cells"] == 4360 and len(D) == 216257
       and int(D[:, 5].sum()) == 2615709, "the conformed records are core.py's: 88,384 stop rows in 4,360 trip groups, "
       "216,257 checks, 2,615,709 riders")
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
       min(cp["by_corridor"]) > 1 and min(cp["by_stop"]) > 1 and round(cp["first_plain"], 2) == 1.0,
       "SF1 the rows' pins: at the boarding stop one to two hours in, plain clothes %.2f against uniformed %.2f, more on "
       "every corridor (%.2f to %.2f times) and at each stop ridden (%.2f to %.2f times)" % (
           cp["plain"], cp["uniformed"], min(cp["by_corridor"]), max(cp["by_corridor"]), min(cp["by_stop"]),
           max(cp["by_stop"])))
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
    ok(round(cw[m2], 2) == S_["corrected_weights"]["rate"]["Garrow"] == 11.39 and in2(Bg, eg) == 8,
       "SF20 step 2 with the bands weighted by the corrected boardings: Garrow %.2f against %.2f, all eight inside" % (
           cw[m2], F["no_fare_pct"]["Garrow"]))
    fy = reader.plan_factor(plan, "full_year")
    Lfy = (Bg * eg).sum(1) * fy * fl["fare"]
    ok(int((fy != g3).sum()) == 7 and round(float(fy[NAMES.index("Brook")]), 3) == 1.080 and funds(Lfy) == F["call"],
       "SF21 counting every change for the whole year moves %d of 8 factors (Brook %.3f against %.3f) and files the set" % (
           int((fy != g3).sum()), fy[NAMES.index("Brook")], g3[NAMES.index("Brook")]))
    uw = core.plan_factor(w["G"]["plan"], "unweighted")
    Luw = (Bg * eg).sum(1) * uw * fl["fare"]
    ok(int((uw != g3).sum()) == 5 and np.abs(uw - g3).max() <= 0.001 + 1e-9 and funds(Luw) == F["call"],
       "SF22 the plain average of a corridor's two routes moves %d of 8 factors by %.3f at most and files the set" % (
           int((uw != g3).sum()), np.abs(uw - g3).max()))
    num, den = np.zeros(R), np.zeros(R)
    for x in plan:
        num[x["c"]] += x["hours"] * x["chg"] / 100.0 * core.MONTHS[x["month"]] / 12.0
        den[x["c"]] += x["hours"]
    gu = (1 + core.PLAN_TREND) * (1 + core.PLAN_ELAST * num / den)
    Lu = (Bg * eg).sum(1) * gu * fl["fare"]
    near = min(abs(lost / line - 1))
    ok(funds(Lu) == F["call"] and round(100 * near, 1) == 8.1 and NAMES[int(np.argmin(abs(lost / line - 1)))] == "Ashby",
       "SF23 the factor unrounded files the same set; the nearest corridor, Ashby, is %.1f per cent from its line" % (100 * near))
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
    ok(int((fy == g3).sum()) == 1, "R4 hurried: every change for the whole year, 1 of 8 factors exact")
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
    ok("—" not in SUB and not re.search(r"\$\d", SUB) and "—" not in gtext_, "no em dash, no dollar sign "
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
    ok(S_["variants"] == 971 and "971 pairs" in SUB, "the battery is 971 variants, one call")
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
