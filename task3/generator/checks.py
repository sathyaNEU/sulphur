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
    # ------------------------------------------------------------------ the third ruling's forks (Addendum 22)
    S_ = F["steps"]
    W = dict(cells=P["cells"], routes=None, corr=P["corr"])
    REB = dict(core.REB_B)
    F0 = core.fit_miss(W)
    gap0 = core.counter_stats(W, "golden", F=F0)["gap"]
    bands = F["lost_2027_bands"]
    funds = lambda L_: [n for c_, n in enumerate(NAMES) if L_[c_] >= line[c_]]

    def crow(nm):
        Fx = core.fit_miss(W, **REB[nm])
        st = core.counter_stats(W, "golden", F=Fx)
        ratio = st["gap"] / gap0
        q8 = core.miss_curves(Fx)
        adm = ratio <= core.GAP_MAX and st["dev"] <= core.DEV_MAX and max(abs(v) for v in q8) <= core.QUIET_MAX
        return dict(ratio=ratio, dev=st["dev"], q8=q8, admitted=adm, B=st["B"], files=funds(core.loss(st["B"], eg, G)))
    r1, r2 = crow("load each side's own"), crow("load twice each side's own")
    ok(r1["admitted"] and r1["files"] == F["call"] and not r2["admitted"] and r2["files"] == F["call"],
       "SF13 the load on a door: each side's own is admitted (gap %.2f times, type %.1f, Holt %.0f) and files the call; "
       "twice each side's own is refused (%.2f, %.1f, Holt %.0f) and files the call" % (
           r1["ratio"], r1["dev"], r1["B"][7].sum(), r2["ratio"], r2["dev"], r2["B"][7].sum()))
    logs = ["log above %d" % j for j in range(1, 6)] + ["log of one plus the load above 3", "log of one plus the load above 5"]
    lr = {nm: crow(nm) for nm in logs}
    ok(all(not v["admitted"] and v["files"] == F["call"] for v in lr.values()),
       "SF14 a log curve above a break: all five c x ln(load / b) rows and both c x ln(1 + load - b) rows are refused, "
       "each files the call")
    for nm in ("knots 0.5,1,2,4,7,11,16,24", "quartic above 0"):
        q8 = crow(nm)["q8"]
        signed = max(abs(v) for v in q8)
        cs_ = [v / (100.0 - v) for v in q8]
        absfirst = 100 * max(abs(x) / (1 + abs(x)) for x in cs_)
        rowq = [x for x in S_["counter_rebuilds"]["rows"] if x["name"] == nm][0]
        ok(abs(signed - rowq["missed_at_one_pct"]) < 0.005 and signed > core.QUIET_MAX and absfirst > core.QUIET_MAX,
           "SF15 %s: the statistic is the largest absolute value of the eight signed curves, %.2f (%.2f with |c| first), "
           "over %.1f under either reading" % (nm, signed, absfirst, core.QUIET_MAX))
    lb = core.link_test(D, "base", core._T)
    ok(lb[1] > core.P_MIN, "SF16 the log link: the square of its own predictor takes %.2f off, p %.2g" % lb)
    for nm, v, terms in core.REB_E:
        if "logit" in v:
            d_, p_ = core.link_test(D, v, terms)
            Ll = core.loss(Bg, core.model(D, v, terms)[0], G)
            ok(p_ < core.P_MIN and funds(Ll) == F["call"] and all(bands[n][0] <= Ll[c_] <= bands[n][1] for c_, n in enumerate(NAMES)),
               "SF16 %s: refused on its link test (%.1f, p %.2g); files the call with every corridor inside its band on the "
               "golden boardings" % (nm, d_, p_))
    for nm in ("rows unscaled", "rows scaled by one over passages", "rows scaled by one over trips", "rows scaled by one over root trips"):
        x = crow(nm)
        ok(x["admitted"] and 1974 <= round(x["B"][7].sum()) <= 1983 and x["files"] == F["call"],
           "SF17 %s: admitted, Holt %.0f thousand (1,974 to 1,983), files the call" % (nm, x["B"][7].sum()))
    erow = {x["name"]: x for x in S_["condition_rebuilds"]["rows"]}
    for nm, v, verdict in (("dress effect by corridor", "free(d@corr)", "admitted"),
                           ("dress and hours effects by corridor", "free(dh@corr)", "banded"),
                           ("all three effects by corridor", "free(dsh@corr)", "banded"),
                           ("all four effects by corridor", "free(dsxh@corr)", "banded")):
        Lc = core.loss(Bg, core.model(D, v)[0], G)
        ok(erow[nm]["verdict"] == verdict and Lc[2] < line[2] and funds(Lc) == F["call"] and abs(round(Lc[2], 1) - erow[nm]["calder"]) < 0.05,
           "SF18 %s: %s, Calder %.1f under its line of %.1f" % (nm, verdict, Lc[2], line[2]))
    # SF19 the knots under each side's own load: the base's knots, or knots scaled to the smaller load (golden: neither,
    # the base reads the two-side load); same call: the plain own-side load is admitted inside every band, and the
    # knots scaled to 0.6, 0.7 and 0.8 are refused by the counter test with their figures and file the golden's set
    own_ = crow("load each side's own")
    Lown = core.loss(own_["B"], eg, G)
    sk_ = []
    for f_ in (0.6, 0.7, 0.8):
        Fx = core.fit_miss(W, kn=core.KN * f_, per="side1")
        st = core.counter_stats(W, "golden", F=Fx)
        sk_.append((st["gap"] / gap0, st["dev"], core.miss_at(Fx), st["B"][7].sum(), funds(core.loss(st["B"], eg, G))))
    ok(own_["admitted"] and all(bands[n][0] <= Lown[c_] <= bands[n][1] for c_, n in enumerate(NAMES)) and
       F["holt_boardings_2026_band"][0] <= own_["B"][7].sum() <= F["holt_boardings_2026_band"][1] and
       all(g_ <= core.GAP_MAX and d_ > core.DEV_MAX and q_ <= core.QUIET_MAX and fs_ == F["call"] for g_, d_, q_, _, fs_ in sk_) and
       all("%.2f, %.1f; Holt %s" % (g_, d_, "{:,.0f}".format(h_)) in SUB for g_, d_, _, h_, _ in sk_) and
       [(x["gap_ratio"], x["type_disagreement"], x["holt_boardings"]) for x in S_["side1_knots"]] ==
       [(round(g_, 2), round(d_, 1), round(h_)) for g_, d_, _, h_, _ in sk_],
       "SF19 each side's own load is admitted inside every band; with the knots at 0.6, 0.7, 0.8 of the base's it is "
       "refused on the type disagreement alone (%s) and files the call" % "; ".join(
           "%.2f, %.1f, Holt %.0f" % (g_, d_, h_) for g_, d_, _, h_, _ in sk_))
    # the two shortcut rows of Step 3, rebuilt from the blocks' words alone (no core.sides, no core.xref)
    cells_ = P["cells"]
    yr_ = {}
    for c in cells_:
        a_ = yr_.setdefault((c["route"], c["d"], c["band"], c["vt"]), [0, 0.0, 0.0])
        a_[0] += c["n"]; a_[1] = a_[1] + c["on"]; a_[2] = a_[2] + c["off"]
    dref_ = {k_[:3]: (v_[1] / v_[0], v_[2] / v_[0]) for k_, v_ in yr_.items() if k_[3] == 3 and v_[0] >= 200}

    def shortcut(how):
        num = den = 0.0; acc = {}; hb = 0.0
        for c in cells_:
            n_, o_, f_ = yr_[(c["route"], c["d"], c["band"], c["vt"])]
            if how == "busy":            # both sides raised a tenth where the base load is above 5 passages per door
                up = np.where((o_ + f_) / n_ / c["doors"] > 5, 1.1, 1.0); o, f = c["on"] * up, c["off"] * up
            else:                        # each type's passages per trip scaled stop by stop to type D's
                rd = dref_.get((c["route"], c["d"], c["band"]))
                if rd is None:
                    o, f = c["on"], c["off"]
                else:
                    o = c["on"] * np.where(o_ > 0, rd[0] / np.maximum(o_ / n_, 1e-9), 1.0)
                    f = c["off"] * np.where(f_ > 0, rd[1] / np.maximum(f_ / n_, 1e-9), 1.0)
            num += abs(o.sum() - f.sum()); den += o.sum() + f.sum()
            m_ = (o.sum() + f.sum()) / 2
            if P["corr"][c["route"]] == NAMES.index("Holt"):
                hb += m_
            acc.setdefault((c["route"], c["d"], c["month"], c["band"]), {})[c["vt"]] = m_ / c["n"]
        dev = 0.0
        for t in range(3):
            for b_ in range(4):
                pr = [(v_[t], v_[3]) for k_, v_ in acc.items() if k_[3] == b_ and t in v_ and 3 in v_]
                dev = max(dev, abs(sum(x[0] for x in pr) / sum(x[1] for x in pr) - 1))
        return round(hb / 1e3), round(100 * num / den, 2), round(100 * dev, 1)
    hb1, hb2 = shortcut("busy"), shortcut("typeD")
    holt_g = sorted({k_[:3] for k_ in yr_ if P["corr"][k_[0]] == NAMES.index("Holt")})
    dmax = max(yr_.get(g_ + (3,), [0])[0] for g_ in holt_g)
    st3_ = SUB[SUB.index("\n3. Boardings"):SUB.index("\n   The counter fit")]
    ok(hb1 == (S_["holt_busy_tenth"], S_["counter_check"]["crowd_flat"]["closing_gap"], S_["counter_check"]["crowd_flat"]["type_disagreement"])
       and "is above 5 passages per door, then each trip group set to the mean of its sides) %s (%.2f and %.1f)" % (
           "{:,}".format(hb1[0]), hb1[1], hb1[2]) in st3_,
       "a flat tenth on busy doors rebuilt from its words: Holt %s, %.2f and %.1f" % hb1)
    ok(hb2 == (S_["holt_types_to_newest"], S_["counter_check"]["xtype_bal"]["closing_gap"], S_["counter_check"]["xtype_bal"]["type_disagreement"])
       and "where type D ran 200 trips or more there, then the mean) %s (%.2f and %.1f)" % ("{:,}".format(hb2[0]), hb2[1], hb2[2]) in st3_
       and not any(g_ in dref_ for g_ in holt_g) and hb2[0] == S_["holt_to_mean"] and
       "none of Holt's %d route, direction and band groups has such a reference (type D ran %d trips at most in any)" % (len(holt_g), dmax) in st3_,
       "sensor types scaled to type D rebuilt from its words: Holt %s, %.2f and %.1f; none of Holt's %d groups has a type D "
       "reference (%d trips at most), so Holt is the mean-of-sides figure" % (hb2 + (len(holt_g), dmax)))
    cr0_ = reader.counters(T, reg)[1]
    ok(cr0_["rows"] - cr0_["out_of_service_rows"] - cr0_["reposted_rows"] == S_["stop_rows_two_removals"] == 116619 and
       cr0_["stop_rows"] == S_["stop_rows_kept"] == 113462 and
       "which leaves 116,619 stop rows; with the renumbered routes' May rows (old and new numbers) merged by stop, "
       "113,462 stop rows remain" in SUB, "Step 1 states the stop rows after the two removals (116,619) and once the "
       "renumbered routes' May rows are merged by stop (113,462)")
    rg_ = REB["light ridge"]["ridge"]
    ok(rg_ == 0.5 and "a light ridge (0.5 on every coefficient: 0.5 times the identity appended to the scaled rows, "
       "with zero targets)" in SUB, "the light ridge's strength and how it enters, as core.fit_miss applies it")
    f5_ = [x for x in S_["condition_rebuilds"]["rows"] if x["name"] == "fitted on the first five hours"][0]
    ok(f5_["admitted"] and "and the fit on the first five hours (fitted on the check rows of a sweep's first five hours, "
       "the deviance read on every row; the rise on the 1 term it gives up %.1f, p %.2g; Garrow %.2f)" % (
           f5_["scaled_deviance"], f5_["p"], f5_["garrow_pct"]) in SUB, "the first-five-hours fit's own test and p")
    Xb_, _ = core.design(D, "base", core._T)
    Xk_, _ = core.design(D, "kcat", core._T)
    sbk_ = [x for x in S_["condition_rebuilds"]["rows"] if x["name"] == "stop order by step"][0]
    ok(Xk_.shape[1] == Xb_.shape[1] + 3 and any(np.allclose(Xk_[:, j], D[:, 2] * D[:, 3]) for j in range(Xk_.shape[1])) and
       "Stop order by step is stop order as steps (1, 2, 3 or more, and a slope past 3) in place of its slope in the "
       "stop order effect only, the uniformed x stop order term staying on the slope (3 added terms, %.1f off the scaled "
       "deviance, p %.2g)" % (sbk_["own"][1], sbk_["own"][2]) in SUB,
       "stop order by step: steps in the main effect only, the dress by stop order term on the slope (core.design)")
    # SF1 extended: the fit read at the two other conditions, and the rows' own pins, from the check log
    ru, rh = core.model(D, "base", at=(1.0, 0.0, 0.0))[0], core.model(D, "base", at=(0.0, 0.0, 1.0))[0]
    ok(funds(core.loss(Bg, ru, G)) == ["Ashby", "Brook"] and funds(core.loss(Bg, rh, G)) == ["Ashby", "Brook", "Garrow"] and
       abs(100 * core.share(Bg, ru)[6] - S_["readings"]["read_uniformed"]["garrow_pct"]) < 0.005 and
       abs(100 * core.share(Bg, rh)[6] - S_["readings"]["read_hour_one"]["garrow_pct"]) < 0.005,
       "SF1 the fit read at a uniformed team, first stop, hour zero funds Ashby and Brook only (Garrow %.2f); read at "
       "plain clothes, first stop, hour one, Ashby, Brook and Garrow (%.2f)" % (100 * core.share(Bg, ru)[6], 100 * core.share(Bg, rh)[6]))
    cp = core.condition_pins(D)
    pn = S_["pins"]
    ok(round(cp["plain"], 2) == pn["plain_pct"] == 7.79 and round(cp["uniformed"], 2) == pn["uniformed_pct"] == 6.22 and
       list(cp["checks"]) == pn["checks"] == [3860, 15793] and [round(x, 2) for x in cp["by_corridor"]] == pn["by_corridor"] and
       min(cp["by_corridor"]) > 1 and [round(x, 2) for x in cp["by_stop"]] == pn["by_stop"] and
       all(np.diff(cp["by_stop"]) > 0) and round(cp["first_plain"], 2) == 1.0 and cp["early_uniformed"] == 7844,
       "SF1 the rows' pins: at the boarding stop one to two hours in, plain clothes %.2f against uniformed %.2f, more on every "
       "corridor (%.2f to %.2f times) and at each stop ridden; the earliest plain-clothes check at %.2f hours, %d uniformed "
       "first-stop checks in the first quarter hour" % (cp["plain"], cp["uniformed"], min(cp["by_corridor"]),
                                                        max(cp["by_corridor"]), cp["first_plain"], cp["early_uniformed"]))
    eb_ = S_["condition_rebuilds"]
    cb_ = S_["counter_rebuilds"]
    ok((eb_["tried"], eb_["admitted"], eb_["banded"], eb_["refused"]) == (70, 7, 21, 42) and
       (cb_["tried"], cb_["admitted"], cb_["refused"]) == (70, 36, 34),
       "the two tables: 70 share rebuilds, 7 admitted, 21 banded, 42 refused; 70 counter rebuilds, 36 admitted, 34 refused")
    ok(all(not re.search(r"(?<![\d.])2 ?(per ?cent|%)|two per cent", v) for v in list(blob.values()) + [SUB.lower()]) and
       all(re.search(r"\d[\d.]*$", SUB[:m_.start()]) for m_ in re.finditer("2 per cent", SUB)),
       "2 per cent appears in no shipped file and not in submission.md, but as the tail of a larger figure (11.12, 11.42, "
       "46.2 per cent)")
    prm_ = open(os.path.join(TASK, "prompt.txt"), encoding="utf-8").read()
    ok("when they see no inspector about" in prm_ and all(
        s_ in SUB for s_ in ("Garrow's riders travel without a valid fare when they see no inspector about",
                             "to riders who travel without a valid fare when they see no inspector about, in CAD thousand",
                             "4. The share of riders who travel without a valid fare when they see no inspector about")),
       "the prompt's phrase, mirrored in the Garrow component, Supplementary Question 1 and Step 4")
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
        ln = F["corridors"][n]["line"]
        to = "to under" if (F["lost_2027"][n] < ln and abs(b[1] - ln) < 0.05) else "to"
        ok("%s: %.1f (band %.1f %s %.1f)" % (n, F["lost_2027"][n], b[0], to, b[1]) in SUB, "submission.md states %s's lost "
           "revenue with its band%s" % (n, ", stopping short of its line" if to == "to under" else ""))
    heads = re.findall(r"^## (.+)$", SUB, re.M)
    ok(heads == ["Tags", "Final Recommendation", "Supplementary Questions", "Critical Components", "Step-by-Step"],
       "submission.md holds the four blocks after the Tags, and no stump block before the runs: %s" % heads)
    ok("\u2014" not in SUB and not re.search(r"\$\d", SUB), "no em dash, no dollar sign before a digit")
    # ------------------------------------------------------------------ the design's ruling on the judge's findings
    PJ = json.load(open(os.path.join(TASK, "pipeline.json"), encoding="utf-8"))["core"]["bands"]
    ok([F["holt_boardings_2026_band"], F["garrow_no_fare_pct_band"]] == [PJ["C1 Holt boardings 2026 (thousand)"],
                                                                         PJ["C2 Garrow no-fare rate (per cent)"]] and
       all(F["lost_2027_bands"][n] == PJ[n] for n in NAMES), "figures.json carries core.py's ten bands (Addendum 4)")
    hb, gb = F["holt_boardings_2026_band"], F["garrow_no_fare_pct_band"]
    ok("band **%s to %s thousand**" % ("{:,}".format(hb[0]), "{:,}".format(hb[1])) in SUB and
       "band **%.2f to %.2f per cent**" % tuple(gb) in SUB, "submission.md states both components' bands")
    S_ = F["steps"]
    ok(S_["variants"] == 1007 and "1,007 pairs" in SUB, "the battery is 1,007 variants, one call")
    gold_txt = xlsx_text(os.path.join(GD, "inspection_program_2027.xlsx")) + " " + \
        open(os.path.join(GD, "corridor_lost_fares_2027.csv"), encoding="utf-8").read()
    # two dropped figures recur by coincidence as a share rebuild's own figure: 207.8 (the network factor's Holt) as the
    # rise in scaled deviance of a refused rebuild, in its clause of Step 4 and on its row of the workbook's rebuild
    # sheet, and 186.1 (an old band edge) as Calder's lost fares under another, on its sheet row only; those are read
    # apart, and every other sentence and cell is scanned
    SAME = {"separate effects, stop order by step": 207.8, "all four effects by corridor, hours also by peak and off-peak": 186.1}
    e207 = [x for x in F["steps"]["condition_rebuilds"]["rows"] if x["name"] == "separate effects, stop order by step"][0]
    own207 = "up %.1f on %d terms" % (e207["scaled_deviance"], -e207["terms"])
    ok(own207 == "up 207.8 on 18 terms" and SUB.count(own207) == 1, "207.8 stands in submission.md once, as %s" % own207)
    sub_n = SUB.replace(own207, "")
    wbg = openpyxl.load_workbook(os.path.join(GD, "inspection_program_2027.xlsx"), data_only=True)
    gold_n = " ".join(str(v) for ws_ in wbg for row in ws_.iter_rows(values_only=True) if not (row and row[0] in SAME)
                      for v in row if v is not None) + " " + open(os.path.join(GD, "corridor_lost_fares_2027.csv"), encoding="utf-8").read()
    rbs = {r_[0]: r_ for r_ in wbg["5 Rebuilds"].iter_rows(values_only=True) if r_ and r_[0] in SAME}
    erows = {x["name"]: x for x in F["steps"]["condition_rebuilds"]["rows"]}
    ok(rbs["separate effects, stop order by step"][3] == 207.8 and erows["separate effects, stop order by step"]["verdict"] == "refused"
       and rbs["all four effects by corridor, hours also by peak and off-peak"][7] == 186.1 and
       erows["all four effects by corridor, hours also by peak and off-peak"]["verdict"] == "refused",
       "207.8 and 186.1 stand in the goldens only as a refused share rebuild's own figures")
    for fig in ("6.40", "16.26", "12.37", "5.41", "11.59", "207.8", "77.34", "1.773", "191.3", "195.7",
                "1,869", "2,035", "10.35", "11.38", "495.3", "543.4", "421.0", "451.6", "160.8", "185.6", "176.8",
                "186.1", "140.7", "152.8", "111.5", "122.4", "237.2", "260.8", "218.0", "240.9"):
        pat = r"(?<![\d.,])%s(?![\d])" % re.escape(fig)
        ok(not re.search(pat, sub_n) and not re.search(pat, gold_n), "dropped figure %s appears in neither submission.md "
           "nor the goldens" % fig)
    for sent in ("passages out fall below passages in on %.1f per cent of the %s trip groups, and for every sensor type "
                 "only in aggregate" % (S_["counter_record"]["out_below_in_pct"], "{:,}".format(S_["counter_record"]["trip_groups"])),
                 "the recorded shares sit %.1f to %.1f per cent below the fitted by corridor (the fitted %.1f to %.1f per "
                 "cent above the recorded)" % tuple(S_["recorded_below_fitted_pct"] + S_["fitted_above_recorded_pct"]),
                 "%s check rows in %d sweeps were keyed from paper" % ("{:,}".format(S_["paper_rows"]), S_["paper_sweeps"]),
                 "its fitted counts equal the recorded counts in every corridor and band, so it returns the recorded %.2f"
                 % S_["garrow_recorded_pct"]):
        ok(sent.lower() in SUB.lower(), "corrected sentence stated: %s" % sent[:70])
    for defn in ("the sum of the absolute difference between passages in and passages out after the corrections and "
                 "before the two sides are set equal, per 100 corrected passages",
                 "the type's restored boardings per trip summed over type D's; the largest distance of the twelve ratios "
                 "from 1, per 100",
                 "over the 32 cells of team dress by stop order (0, 1, 2, 3 or more) by hours into the sweep (under 1, 1 "
                 "to under 2, 2 to under 4, 4 or more), per 100 recorded"):
        ok(defn in SUB, "falsification statistic defined in the Step-by-Step: %s" % defn[:60])
    cc_, pc_ = S_["counter_check"], S_["condition_check"]
    ok((cc_["golden"]["closing_gap"], cc_["golden"]["type_disagreement"], pc_["golden"]) == (0.62, 1.4, 0.68) and
       (cc_["raw"]["closing_gap"], cc_["raw"]["type_disagreement"], pc_["recorded"]) == (7.42, 20.7, 18.45) and
       "The closing gap falls to 0.62 and the type disagreement to 1.4" in SUB and "The joint fit leaves 0.68" in SUB,
       "the falsification statistics as core.py prints them, stated in the Step-by-Step")
    ok(not re.search(r"symmetr|type spread", SUB, re.I) and not re.search(r"symmetr|type spread", gold_txt, re.I),
       "no stop symmetry or type spread left in submission.md or the goldens")
    cb_, eb_ = S_["counter_rebuilds"], S_["condition_rebuilds"]
    # the layout ruling (the main thread's, 2026-12-07): both rebuild tables on the workbook's sheets, the blocks by family
    ok("\n   |" not in SUB and "| --- |" not in SUB, "no rebuild table in submission.md; both stand on the workbook's sheets")
    # the blocks are pasted into the platform: none of the house's own process words, in any letter case, in the
    # blocks or in any text of the golden files
    gwb_ = openpyxl.load_workbook(os.path.join(GD, "inspection_program_2027.xlsx"))
    gtext_ = " ".join(c_.value for ws_ in gwb_ for r_ in ws_.iter_rows() for c_ in r_ if isinstance(c_.value, str)) + \
        " " + " ".join(ws_.title for ws_ in gwb_) + " " + \
        open(os.path.join(GD, "corridor_lost_fares_2027.csv"), encoding="utf-8").read()
    proc_ = re.compile(r"re-judge|judge|addendum|core\.py|precut|stump|architect|fork table|leak|rubric|run route|"
                       r"pass 2|pass 3|\bsf\d", re.I)
    ok(not proc_.search(SUB) and not proc_.search(gtext_), "no process word (judge, addendum, core.py, precut, stump, "
       "architect, fork table, leak, rubric, run route, pass 2 or 3, SF and a digit) in submission.md or the goldens' "
       "text: %s" % sorted({m_.group(0) for m_ in proc_.finditer(SUB + " " + gtext_)}))
    sci_ = re.compile(r"\d(?:\.\d+)?[eE][-+]?\d+")
    smallp_ = [(ws_.title, c_.coordinate, c_.number_format) for ws_ in gwb_ for r_ in ws_.iter_rows() for c_ in r_
               if isinstance(c_.value, (int, float)) and not isinstance(c_.value, bool) and
               (0 < abs(c_.value) < 1e-4 or re.search(r"E[+-]", str(c_.number_format), re.I))]
    ok(not sci_.search(SUB) and not sci_.search(gtext_) and
       all(f_.startswith('[<0.0001]"under 0.0001"') and not re.search(r"E[+-]", f_, re.I) for _, _, f_ in smallp_),
       "no figure in scientific notation in submission.md or the goldens' text; every p below 0.0001 reads 'under "
       "0.0001' (%d workbook cells so shown)" % len(smallp_))
    st3 = SUB[SUB.index("\n3. Boardings"):SUB.index("\n4. The share")]
    st4 = SUB[SUB.index("\n4. The share"):SUB.index("\n5. Lost")]
    cr_ = {x["name"]: x for x in cb_["rows"]}
    k_ = lambda v: "{:,}".format(int(round(v)))
    sc_ = [cr_[n] for n in ("rows unscaled", "rows scaled by one over passages", "rows scaled by one over trips",
                            "rows scaled by one over root trips")]
    o_ = cr_["load each side's own"]
    ok("%d of %d rebuilds pass" % (cb_["admitted"], cb_["tried"]) in st3 and
       "The %d refused, by family" % cb_["refused"] in st3 and
       "the load each side's own (%.2f; %.1f; Holt %s)" % (o_["gap_ratio"], o_["type_disagreement"], k_(o_["holt_boardings"])) in st3 and
       "the four other row scalings (rows unscaled or scaled by one over passages, trips or root trips; Holt %s to %s "
       "thousand)" % (k_(min(x["holt_boardings"] for x in sc_)), k_(max(x["holt_boardings"] for x in sc_))) in st3,
       "Step 3 states the counter counts (%d admitted, %d refused), the own-side load and the four row scalings by name"
       % (cb_["admitted"], cb_["refused"]))
    hb_ = F["holt_boardings_2026_band"]
    named_k = ("load twice each side's own", "log above 3", "log above 5", "log of one plus the load above 3",
               "log of one plus the load above 5", "knots 0.5,1,2,4,7,11,16,24", "quartic above 0")
    ok(all(("%s (%s)" % (x["param"], k_(x["holt_boardings"])) if x["family"] == "pow" else "Holt %s" % k_(x["holt_boardings"]))
           in st3 for x in cb_["rows"] if not x["admitted"] and
           (x["name"] in named_k or not hb_[0] <= x["holt_boardings"] <= hb_[1])) and
       all("%.2f, %.1f" % (x["gap_ratio"], x["type_disagreement"]) in st3 for x in cb_["rows"] if not x["admitted"]
           and x["family"] != "pow"),
       "Step 3 gives every refused counter rebuild's own figures (the six-member power family as its range) and Holt "
       "for each that leaves its band or the re-judge named")
    strip_ = lambda d: (d[len("the base fit with: "):] if d.startswith("the base fit with: ") else d).lower()
    ok(all(strip_(cb_["families"][f]) in st3.lower() for f in {x["family"] for x in cb_["rows"] if not x["admitted"] and x["family"]}),
       "Step 3 states each refused counter family's definition from core.py")
    ok("Every one files the golden's set, but for in and out pooled, which files Ashby, Brook and Garrow." in st3,
       "the refused counter rebuild that files another set keeps its clause")
    er_ = {x["name"]: x for x in eb_["rows"]}
    dc_, r26_, r27_, r28_ = (er_[n] for n in ("dress effect by corridor", "all four effects by corridor",
                                             "all four effects by band", "all four effects by corridor and time band"))
    ok("Admitted (%d): the base; the dress effect by corridor (%d terms, %.1f off the scaled deviance, p %.2g; Calder "
       "%.1f, Garrow %.2f)" % (eb_["admitted"], dc_["own"][0], dc_["own"][1], dc_["p"], dc_["calder"], dc_["garrow_pct"]) in st4
       and "Banded (%d):" % eb_["banded"] in st4 and "Refused (%d), by family" % eb_["refused"] in st4 and
       "Of %d rebuilds, %d are admitted, %d banded and %d refused." % (eb_["tried"], eb_["admitted"], eb_["banded"], eb_["refused"]) in st4,
       "Step 4 states the share counts (7, 21, 42) and the dress effect by corridor on its own")
    ok("Among them all four effects by corridor: banded (%.1f off the scaled deviance on %d terms, p %.2g, AIC worse by "
       "%.1f; Calder %.1f, Garrow %.2f); all four by band: banded (%.1f on %d, p %.2g; Garrow %.2f)." % (
           r26_["own"][1], r26_["own"][0], r26_["own"][2], r26_["aic"], r26_["calder"], r26_["garrow_pct"], r27_["own"][1],
           r27_["own"][0], r27_["own"][2], r27_["garrow_pct"]) in st4 and
       "All four by corridor and time band, in effect 32 separate fits: refused (%.1f on %d terms" % (r28_["own"][1], r28_["own"][0]) in st4,
       "Step 4 keeps rows 26 to 28 on their own")
    ok(all(x["name"] in st4 and ("Calder %.1f" % x["calder"] in st4) for x in (er_[n] for n in eb_["movers"])) and
       "The four rebuilds that file another set on the golden boardings are all refused" in st4,
       "Step 4 keeps a clause for each of the four rebuilds that file another set")
    ok("dress effect by corridor, hours effect by corridor in the peak (its own 15 terms p 0.0029; the hours terms over "
       "the whole classification p 0.063; Calder 188.8)" in st4 and
       "hours effect by corridor in the peak (its own 8 terms p 0.01; the hours terms over the whole classification p "
       "0.067; Calder 173.5)" in st4 and "p 0.063 to 0.081, Calder 171.7 to 184.2" in st4,
       "Step 4 keeps the two nearest-to-support rows on their own and the other four as one clause")
    ok("%d of the %d refused put Calder over 189.0 on some admitted counter rebuild" % (S_["refused_calder_over"]["count"], eb_["refused"]) in st4
       and "Garrow's rate runs 10.52 to 11.23 per cent and Calder's lost fares 167.3 to 183.7" in st4 and
       "185.2 at the most across the battery" in st4 and "The logit link is refused under (ii)" in st4,
       "Step 4 keeps the Calder-over sentence, the logit sentence and the ranges sentence")
    for nm in ("knots 0.5,1,2,4,7,11,16,24", "quartic above 0"):
        x = cr_[nm]
        ok(("%s reads %s, so %.2f (%.2f" % (nm, ", ".join("%.2f" % v for v in x["quiet8"]), x["missed_at_one_pct"],
                                            x["quiet_abs_first"])).lower() in st3.lower(),
           "Step 3 states %s's eight signed values and both readings" % nm)
    ok(all(round(v, 1) == v for t in "ABCD" for v in S_["curve"]["miss_in_pct"][t] + S_["curve"]["miss_out_pct"][t]) and
       "type A %s" % ", ".join("%.1f" % v for v in S_["curve"]["miss_in_pct"]["A"]) in SUB,
       "the fitted miss table stated from core.py's curve")
    wbr = openpyxl.load_workbook(os.path.join(GD, "inspection_program_2027.xlsx"), data_only=True)
    riv = [r_ for r_ in wbr["4 Other readings"].iter_rows(values_only=True) if r_ and r_[0] and
           str(r_[0]).startswith("This workbook:")][0]
    ok(list(riv[11:14]) == [0.62, 1.4, 0.68], "the rivals sheet carries the closing gap, type disagreement and condition "
       "profile on the golden row")
    ok("5 Rebuilds" in wbr.sheetnames and
       {r_[0] for r_ in wbr["5 Rebuilds"].iter_rows(values_only=True) if r_ and r_[0]} >= set(cr_) | set(er_),
       "the workbook carries every rebuild of both fits with its test")
    ok("brings the corridor figures to the Board's regular February meeting, at which the Board votes on the corridors "
       "the program runs on in the coming year" in pol, "RP-1 section 3.3 names the Board's vote at its February meeting")
    prm = open(os.path.join(TASK, "prompt.txt"), encoding="utf-8").read().lower()
    ok(not any(re.search(r"budget|appropriation|allocation round", v) for v in list(blob.values()) + [prm]),
       "no budget, appropriation or allocation round named in the pack or the prompt")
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
