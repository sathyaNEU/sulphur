"""checks.py: the build's assertions on the cut pack (dataset-generation section 11): the input gates, the bar block
R1 to R7, each result's golden and hurried figures against its band, every row of the semantic fork table (SF1 to
SF12), the pinning list, the mess, the realism sweep and each distractor's deletion test.

    python3 task33/generator/checks.py      -> exit 0 when every assertion holds
"""
import csv
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
os.environ.setdefault("OMP_NUM_THREADS", "1")
import core as C  # noqa: E402
import reader  # noqa: E402
import results  # noqa: E402
import world as WD  # noqa: E402

TASK = os.path.dirname(HERE)
TGT = os.path.join(TASK, "target")
GOLD = os.path.join(TASK, "golden")
F = json.load(open(os.path.join(HERE, "figures.json")))
E = json.load(open(os.path.join(HERE, "effort.json")))
META = json.load(open(os.path.join(TASK, "metadata.json")))
G = F["figures"]
N = C.NAMES
FAILS, COUNT = [], [0]


def check(tag, cond, msg):
    COUNT[0] += 1
    print("%s  %-5s %s" % ("PASS" if cond else "FAIL", tag, msg))
    if not cond:
        FAILS.append("%s %s" % (tag, msg))


def inside(fid, v):
    lo, hi = G[fid]["band"]
    return lo <= v <= hi


def pdf_text(name, folder=TGT):
    return " ".join(subprocess.run(["pdftotext", "-layout", os.path.join(folder, name), "-"], capture_output=True,
                                   text=True).stdout.split())


def xlsx_text(path):
    with zipfile.ZipFile(path) as z:
        return " ".join(re.sub(r"<[^>]+>", " ", z.read(n).decode("utf-8", "replace"))
                        for n in z.namelist() if n.endswith(".xml"))


def csv_rows(name):
    with open(os.path.join(TGT, name), newline="", encoding="utf-8") as f:
        return list(csv.reader(f))


def pack_text():
    out = {}
    for n in sorted(os.listdir(TGT)):
        p = os.path.join(TGT, n)
        if n.endswith(".pdf"):
            out[n] = pdf_text(n)
        elif n.endswith(".xlsx"):
            out[n] = xlsx_text(p)
        else:
            out[n] = open(p, encoding="utf-8").read(200000)
    return out


def main():
    R = reader.read_all()
    spec, printout, code = results.run_core(R)
    TXT = pack_text()
    files = sorted(os.listdir(TGT))
    rows = {n: csv_rows(n) for n in files if n.endswith(".csv")}

    # --------------------------------------------------------------------------------------- input gates
    check("I1", len(files) >= 10 and len([f for f in files if f not in WD.DISTRACTORS]) >= 10,
          "%d files, %d the golden reads or the analyst needs" % (len(files), len(files) - len(WD.DISTRACTORS)))
    check("I2", len({os.path.splitext(f)[1] for f in files}) >= 2, "categories: %s" % sorted(
        {os.path.splitext(f)[1] for f in files}))
    big = sorted(((len(r) - 1, n) for n, r in rows.items()), reverse=True)
    check("I3", big[0][0] >= 20000, "large CSV: %s %d rows" % (big[0][1], big[0][0]))
    check("I4", big[1][0] >= 600, "second large CSV: %s %d rows (more than 10 printed pages)" % (big[1][1], big[1][0]))
    check("I5", all(d in files for d in WD.DISTRACTORS) and META["distractor_files"] == list(WD.DISTRACTORS)
          and not any("distract" in f or "unused" in f for f in files),
          "two distractors shipped unlabelled, named only in metadata.json")
    check("I6", META["as_of"] == WD.AS_OF and all({"source", "pulled", "license"} <= set(v) for v in
                                                  META["files"].values()) and set(META["files"]) == set(files),
          "metadata.json: as-of %s, source, pull date and license for all %d files" % (META["as_of"], len(files)))
    meta_txt = json.dumps({k: v for k, v in META.items() if k != "stated_inputs"})
    check("I7", not any(("%.2f" % G[f]["golden"]) in meta_txt for f in G) and "MOVE" not in meta_txt
          and "wear" not in meta_txt.lower(), "metadata.json carries no graded figure and no method")

    # --------------------------------------------------------------------------------------- core on the pack
    check("C1", code == 0 and "CORE PASS level 5" in printout, "core.py on the pack: CORE PASS level 5")
    check("C2", F["call"] == sorted(["Arnmouth", "Brackley Quay", "Carran", "Elmsford", "Hallowmoss"]),
          "the list: %s" % F["call sentence"])
    tot = {t: sum(v) for t, v in F["towns raw"].items()}
    check("C3", all((tot[t] >= F["line"]) == (t in F["call"]) for t in tot), "the list is the towns at 8.0 or more")

    # --------------------------------------------------------------------------------------- the bar block
    # R1 raw material: the golden reads the rows; no shipped column holds a count, a loss or an amplitude
    heads = " ".join(",".join(r[0]) for r in rows.values()).lower()
    check("R1", not re.search(r"expected|alert_count|alerts|loss|amplitude|corrected|wear", heads)
          and len(rows[WD.FILES["tips"]]) - 1 == F["rain"]["duplicate tips"] + sum(
              int(np.round(np.sum(w["rec"]) / C.TIP)) for w in R["rain"].values()),
          "raw rows: every tip row read (genuine plus %d re-sent), no column holds a result"
          % F["rain"]["duplicate tips"])
    # R2 neutral mess: each mess item sits in one step's file and, handled, leaves the other steps unmoved
    check("R2", R["tides"]["duplicates"] == F["tide"]["duplicate rows"] and R["rain_meta"]["shifted"] ==
          F["rain"]["tips on UTC+1"], "mess counted where it lives: %d tide re-sends, %d re-sent tips, %d tips on "
          "UTC+1" % (R["tides"]["duplicates"], R["rain_meta"]["duplicates"], R["rain_meta"]["shifted"]))
    # R3 hurried figures: each lost result files a figure outside its band by a stated margin
    for fid in G:
        lost = G[fid]["own stump lost"]
        lo, hi = G[fid]["band"]
        gap = min(abs(lost - lo), abs(lost - hi)) / G[fid]["golden"]
        check("R3", not inside(fid, lost) and gap >= 0.10, "%s own stump lost %.2f, %.0f per cent outside %s"
              % (fid, lost, 100 * gap, G[fid]["band shown"]))
    # the run routes that take a step's short way file outside its band; the generous route's river form (the
    # town's whole spread on the paired line) is a defensible extension and lands inside F3 and F4, the route
    # missing the list through its coastal and rain forms
    for fid in G:
        rt = G[fid]["routes"]
        keys = ("calibrated", "hedge", "cutoff") + (() if fid in ("F3", "F4") else ("generous",))
        check("R3", all(not inside(fid, rt[k]) for k in keys),
              "%s run routes on the step's short way outside the band: %s" % (fid, ", ".join(
                  "%s %.2f" % (k, rt[k]) for k in keys)))
    check("R3", inside("F3", G["F3"]["routes"]["generous"]) and inside("F4", G["F4"]["routes"]["generous"])
          and F["run route calls"]["generous"] != F["call"],
          "the generous route's river figures inside F3 and F4 (%.2f, %.2f), its list wrong through coast and rain "
          "(%s)" % (G["F3"]["routes"]["generous"], G["F4"]["routes"]["generous"], ", ".join(F["run route calls"]["generous"])))
    # R4 no plant: the re-sent rows are exact copies of rows already sent; nothing in the pack names a trap
    tide_rows = rows[WD.FILES["tides"]][1:]
    seen, exact = set(), 0
    for r in tide_rows:
        key = tuple(r)
        if key in seen:
            exact += 1
        seen.add(key)
    check("R4", exact == F["tide"]["duplicate rows"] and not re.search(
        r"\b(decoy|trap|planted|synthetic|fictional|generated|golden|rubric)\b", " ".join(TXT.values()), re.I),
          "no plant: %d re-sent tide rows are exact copies; no decoy, trap or build word in the pack" % exact)
    # R5 no one thing: each stump fixed alone on the reflex route leaves the call wrong
    lc = F["lattice calls"]
    check("R5", all(lc[k] != F["call"] for k in ("S1+S2", "S1+S3", "S2+S3", "S1+S2+S3")),
          "fixing any one step on the reflex route leaves the list wrong (%s; %s; %s)" % (
              ", ".join(lc["S2+S3"]), ", ".join(lc["S1+S3"]), ", ".join(lc["S1+S2"])))
    # R6 one-fact test: each hint rescues its own step's two results and no others
    step_of = {"R1": "S1", "R2": "S1", "R3": "S2", "R4": "S2", "R5": "S3", "R6": "S3"}
    check("R6", all(len(h["rescues"]) <= 2 and len({step_of[r] for r in h["rescues"]}) == 1 for h in E["hints"]),
          "each of the %d hints rescues two results of one step (a third of seven or fewer)" % len(E["hints"]))
    # R7 rivals: every defensible rival inside its band, and the battery files one list
    vr = F["valid routes"]
    fig_of = {("Brackley Quay", "c"): "F1", ("Carran", "c"): "F2", ("Brackley Quay", "r"): "F3",
              ("Elmsford", "r"): "F4", ("Carran", "s"): "F5", ("Elmsford", "s"): "F6"}
    kind = {"log depth relation": "c", "quadratic depth relation": "c", "monthly analyses": "c", "MOVE.2": "r",
            "empirical exceedance": "r", "free straight wear": "s", "empirical 60-minute tail": "s",
            "5-minute inversion": "s", "tips binned by the minute": "s"}
    for name, vals in vr.items():
        check("R7", all(inside(fig_of[(t, kind[name])], v) for t, v in vals.items()),
              "rival %s inside its bands: %s" % (name, ", ".join("%s %.2f" % kv for kv in vals.items())))
    check("R7", F["battery"]["variants"] >= 12 and F["battery"]["calls agreeing"] == F["battery"]["variants"],
          "battery: %d variants, all file the list" % F["battery"]["variants"])

    # --------------------------------------------------------------------------------------- the build brief's asks
    check("B1", not inside("F5", F["hourly"]["Carran"]) and not inside("F6", F["hourly"]["Elmsford"]),
          "the checks' average loss on the hour lands outside F5's and F6's bands (Carran %.2f against %s; Elmsford "
          "%.2f against %s)" % (F["hourly"]["Carran"], G["F5"]["band shown"], F["hourly"]["Elmsford"],
                                G["F6"]["band shown"]))
    comp = [l for l in F["refusals"] if "the compounding wear refused" in l]
    check("B2", bool(comp) and re.search(r"Carran 0\.\d+ \(13\.\d standard errors above\)", comp[0]) is not None
          and re.search(r"Elmsford 0\.\d+ \(13\.\d standard errors above\)", comp[0]) is not None,
          "the compounding-wear refusal prints (13 standard errors above the manual's at Carran and Elmsford)")
    ref = F["referee"]
    check("B3", all(ref["golden error"] * 3 <= e for e in ref["rival errors"].values()),
          "referee on the shipped weighing gauge: golden off %.2f mm, every rival off three times that or more (%s)"
          % (ref["golden error"], ", ".join("%s %.2f" % kv for kv in ref["rival errors"].items())))
    lt = F["lattice totals"]
    check("B4", all(lc[k] == F["call"] for k in ("S1", "S2", "S3")),
          "any one step lost keeps the list (Brackley Quay %.2f and %.2f, Carran %.2f and %.2f, Elmsford %.2f and "
          "%.2f)" % (lt["S1"]["Brackley Quay"], lt["S2"]["Brackley Quay"], lt["S1"]["Carran"], lt["S3"]["Carran"],
                     lt["S2"]["Elmsford"], lt["S3"]["Elmsford"]))
    check("B5", all(p["answer"] == F["call"] for p in F["perturbations"]),
          "siltation and new-bucket loss moved 20 per cent each way keep the list")
    check("B6", abs(F["nearest approach"]["Hallowmoss"]) >= 2 * F["battery"]["spread by town"]["Hallowmoss"],
          "nearest approach Hallowmoss %.2f, beyond twice its family spread %.2f" % (
              F["nearest approach"]["Hallowmoss"], F["battery"]["spread by town"]["Hallowmoss"]))
    check("B7", E["factorial"]["golden_answer"] == F["call"] and len(E["results"]) == 7,
          "effort.json written from the same objects (golden answer and seven results)")

    # --------------------------------------------------------------------------------------- the fork table
    pol, plan, man = TXT[WD.FILES["policy"]], TXT[WD.FILES["plan"]], TXT[WD.FILES["manual"]]
    check("SF1", "11.5 m below chart datum from 20 April 2027" in plan and "2029" in plan and
          not inside("F1", F["shortcuts"]["design depth"]["Brackley Quay"]),
          "SF1 2027 as planned: the plan's 11.5 m from 20 April 2027; the design depth (Brackley Quay %.2f) is the "
          "2029 phase" % F["shortcuts"]["design depth"]["Brackley Quay"])
    check("SF2", "taken over the full period of the record" in pol and F["river"]["record years"] == 40,
          "SF2 a typical year: the policy's full period of each record (40 river years)")
    check("SF3", "not a count of the gauge's tips" in pol and not inside("F5", F["shortcuts"]["tips as logged"]["Carran"]),
          "SF3 the rain that fell, not the tips (tips as logged Carran %.2f outside)" % F["shortcuts"]["tips as logged"]["Carran"])
    check("SF4", "peaks less than 72 hours apart are one flood" in pol, "SF4 river alert flood: peaks 72 hours apart")
    check("SF5", "every high water that reaches the level is an alert" in pol, "SF5 coastal alert tide: each high water")
    with results.on_pack(R) as (_, CW, RW, PW):
        msl = C.msl_fit(CW["A"])
        tq, aq = C.quarter_amps(CW["A"], msl)
        rA = float(np.corrcoef(C.survey_depth(tq), aq)[0, 1])
        lvA = R["levels"]["AL"]["A"]
        a_depth = C.coastal_est(CW["A"], lvA, kind="golden")
        nf = {k: C.coastal_est(CW[k], R["levels"]["AL"][k], season="nf") for k in ("B", "C")}
    check("SF6", abs(rA) < 0.5 and (tot["Arnmouth"] - F["towns raw"]["Arnmouth"][0] + a_depth) >= F["line"],
          "SF6 Arnmouth outside the dredged reach: amplitude against depth r %.2f; fitted on depth anyway %.2f, same "
          "list" % (rA, a_depth))
    check("SF7", any("November-to-February season refused" in l for l in F["refusals"]) and all(
        tot[N[k]] - F["towns raw"][N[k]][0] + v >= F["line"] for k, v in nf.items()),
          "SF7 surge season October to March; November to February refused and keeps the list (%s)" % ", ".join(
              "%s %.2f" % (N[k], v) for k, v in nf.items()))
    check("SF8", F["battery"]["calls agreeing"] == F["battery"]["variants"], "SF8 depth relation's form and window: "
          "the battery files one list")
    check("SF9", any("half-year tide analyses" in l and "refused" in l for l in F["refusals"]),
          "SF9 half-year analyses refused (a campaign inside three of them)")
    check("SF10", sum("compounding" in l and "refused" in l for l in F["refusals"]) >= 3,
          "SF10 wear's shape: straight; compounding refused by misfit and by its implied new-bucket loss")
    check("SF11", inside("F3", vr["empirical exceedance"]["Brackley Quay"]) and inside(
        "F4", vr["empirical exceedance"]["Elmsford"]), "SF11 tributary floods' size: empirical count inside the bands")
    check("SF12", inside("F5", vr["tips binned by the minute"]["Carran"]) and inside(
        "F6", vr["tips binned by the minute"]["Elmsford"]) and ref["rival errors"]["the tips binned by the minute"]
          > 3 * ref["golden error"], "SF12 tips binned by the minute inside the bands; the weighing gauge prefers "
          "the spread (%.2f against %.2f)" % (ref["rival errors"]["the tips binned by the minute"], ref["golden error"]))

    # --------------------------------------------------------------------------------------- the pinning list
    LV = WD.LEVELS()
    check("P1", all(abs(R["levels"]["AL"][k] - round(LV["AL"][k] + WD.TIDE[k][2], 2)) < 1e-9 for k in C.COAST),
          "coastal alert levels = core's levels + chart-datum offsets: %s" % R["levels"]["AL"])
    check("P2", all(abs(R["levels"]["WQ"][k][1] - WD.warn_flow(k)) < 1e-9 for k in C.RIVER),
          "warning flows from core's log levels on the town medians: %s" % {k: v[1] for k, v in R["levels"]["WQ"].items()})
    check("P3", R["levels"]["TL"] == LV["TL"], "surface-water thresholds = core's: %s" % R["levels"]["TL"])
    check("P4", R["levels"]["line"] == C.LINE, "the list line 8.0 in the policy")
    check("P5", R["channel"]["plan"][0][1] == 11.5 and R["channel"]["design"] == 13.5 and
          abs(R["channel"]["plan"][0][0] - WD.dyear(dt.datetime(2027, 4, 20, tzinfo=dt.timezone.utc))) < 1e-9,
          "the 2027 channel 11.5 m from 20 April 2027; design depth 13.5 m")
    check("P6", "0.0010" in man and "0.0010" in json.dumps(F["rain"]["maker loss"]).replace("0.001", "0.0010"),
          "the new-bucket loss 0.0010 per mm/h in the manual")
    check("P7", all(abs(R["rain"][k]["inst"] - C.PLUV[k]["inst"]) < 0.01 for k in C.PLUV),
          "pivot renewal dates in the asset register = core's within 0.01 year")
    # never filed: the method's words, with a positive control through the same extractor
    allt = " ".join(TXT.values())
    check("N1", "chart datum" in pol and "Pivot assembly last replaced" in TXT[WD.FILES["assets"]],
          "positive control: the extractor finds 'chart datum' and the register's pivot column")
    check("N2", not re.search(r"\bwear|\bworn\b", " ".join([pol, man, plan, TXT[WD.FILES["assets"]]]), re.I),
          "never filed: the word wear in the policy, manual, plan or asset register")
    check("N3", not re.search(r"\bMOVE\b|\bnodal\b|\banchor|\bpairs\b|organic correlation|amplitude", allt),
          "never filed: MOVE, nodal, anchor, pairs, organic correlation, amplitude")

    # --------------------------------------------------------------------------------------- mess neutrality
    tmp = tempfile.mkdtemp(prefix="task33-mess-")
    try:
        for n in files:
            shutil.copy2(os.path.join(TGT, n), tmp)
        tips = rows[WD.FILES["tips"]]
        with open(os.path.join(tmp, WD.FILES["tips"]), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(tips[0])
            for r in tips[1:]:
                w.writerow([r[0], r[1], "UTC"])
        R2 = reader.read_all(tmp)
        spec2, _, code2 = results.run_core(R2)
        g1 = {f["id"]: f["golden"] for f in spec["figures"]}
        g2 = {f["id"]: f["golden"] for f in spec2["figures"]}
        check("M1", all(g1[i] == g2[i] for i in ("F1", "F2", "F3", "F4")) and all(abs(g1[i] - g2[i]) < 0.02 for i in
                                                                                ("F5", "F6")),
              "mess neutral: the UTC+1 spells left uncorrected move F5 %.4f and F6 %.4f, nothing else" % (
                  g2["F5"] - g1["F5"], g2["F6"] - g1["F6"]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # --------------------------------------------------------------------------------------- distractors deleted
    for d in WD.DISTRACTORS:
        tmp = tempfile.mkdtemp(prefix="task33-del-")
        try:
            for n in files:
                if n != d:
                    shutil.copy2(os.path.join(TGT, n), tmp)
            spec3, _, code3 = results.run_core(reader.read_all(tmp))
            same = all(a["golden"] == b["golden"] for a, b in zip(spec["figures"], spec3["figures"]))
            check("D1", code3 == 0 and same, "%s deleted: core passes and F1 to F6 unchanged" % d)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # --------------------------------------------------------------------------------------- realism sweep
    asof = dt.datetime.strptime(WD.AS_OF, "%Y-%m-%d")
    late = []
    for n, col in ((WD.FILES["tides"], 2), (WD.FILES["peaks"], 1), (WD.FILES["tips"], 1), (WD.FILES["checks"], 1),
                   (WD.FILES["weigh"], 1), (WD.FILES["calls"], 1), (WD.FILES["surveys"], 1)):
        def iso(v):
            v = v.strip()[:10]
            return "%s-%s-%s" % (v[6:10], v[3:5], v[0:2]) if re.match(r"\d\d/\d\d/\d{4}", v) else v
        last = max(iso(r[col]) for r in rows[n][1:])
        if last >= WD.AS_OF:
            late.append((n, last))
    check("S1", not late, "no record on or after the as-of %s (late: %s)" % (WD.AS_OF, late))
    mt = {n: os.path.getmtime(os.path.join(TGT, n)) for n in files}
    check("S2", len(set(mt.values())) == len(mt) and max(mt.values()) < (asof.replace(
        tzinfo=dt.timezone.utc)).timestamp(), "every file its own save time, all before the as-of")
    people = re.findall(r"\b(Alexandra Thompson|Donald Warren|Martyn Jones)\b", allt)
    check("S3", set(people) <= set(WD.PEOPLE.values()) and len(set(people)) >= 2 and not re.search(
        r"John Doe|Jane Doe|Lorem|placeholder|TBD|XXX", allt), "personas from guard.py names only: %s" % sorted(set(people)))
    yearly = {}
    for r in rows[WD.FILES["tips"]][1:]:
        yearly.setdefault(r[0], {}).setdefault(r[1][:4], 0)
        yearly[r[0]][r[1][:4]] += 1
    check("S4", all(len(set(v.values())) == len(v) for v in yearly.values()),
          "no identical yearly tip counts at any gauge")
    hw = np.array([float(r[3]) for r in rows[WD.FILES["tides"]][1:]])
    q = np.array([float(r[2]) for r in rows[WD.FILES["peaks"]][1:]])
    chk = np.array([float(r[4]) for r in rows[WD.FILES["checks"]][1:]])
    if chk.max() > 30.0:
        print("WARN  S5    the most worn buckets need up to %.2f mm per 100 tips at the checks' top rates (core's "
              "wear dials at Carran and Elmsford: a new-bucket loss of 0.0010 per mm/h growing 0.00034 to 0.00036 a "
              "year since 2008 and 2009); a hydrometrist would call that extreme" % chk.max())
    check("S5", 3.0 < hw.min() and hw.max() < 9.0 and 0 < q.min() and q.max() < 1500 and 19.0 < chk.min()
          and chk.max() < 45.0, "physical scales: high waters %.2f to %.2f m, peaks %.1f to %.1f m3/s, 100 tips "
          "%.2f to %.2f mm" % (hw.min(), hw.max(), q.min(), q.max(), chk.min(), chk.max()))
    ids = [r[0] for r in rows[WD.FILES["calls"]][1:]]
    nums = [int(re.sub(r"\D", "", i) or 0) for i in ids]
    steps = np.diff(nums)
    check("S6", len(set(steps.tolist())) > 1, "call log ids are not a constant-step sequence")
    check("S7", len(set(rows[WD.FILES["surveys"]][i][1] for i in range(1, len(rows[WD.FILES["surveys"]])))) >= 28,
          "survey dates vary (no fixed calendar)")

    # --------------------------------------------------------------------------------------- the golden files
    with open(os.path.join(GOLD, "flood_alerts_2027_by_town.csv"), newline="", encoding="utf-8") as f:
        gr = list(csv.DictReader(f))
    check("G1", [r["town"] for r in gr] == [N[k] for k in C.TOWNS] and all(
        abs(float(r["expected_alerts_2027"]) - round(tot[r["town"]], 2)) < 1e-9 for r in gr),
          "golden CSV: eight towns, totals equal figures.json")
    wb = xlsx_text(os.path.join(GOLD, "frequent_alert_list_2027.xlsx"))
    check("G2", F["call sentence"] in wb and "Off the list" in wb, "golden workbook names the list and what it "
          "rejects")
    check("G3", sorted(os.listdir(GOLD)) == sorted(["flood_alerts_2027_by_town.csv", "frequent_alert_list_2027.xlsx"]),
          "the golden holds exactly the CSV and the workbook the prompt asks for")

    print("%s  checks: %d assertions, %d failed" % ("PASS" if not FAILS else "FAIL", COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
