"""The whole build, in order:
1. target/ from core.py's world (build.py)
2. core.py's run on target/ alone, its printed output byte for byte the stage 2 one (results.py), then every owed
   figure, the stated bands, every route priced on them -> figures.json, effort.json
3. golden/ (deliver.py): the workbook and the deck
4. submission.md (writeup.py) and metadata.json (metadata.py)
5. a second build of target/ and golden/ into a scratch folder, compared byte for byte
6. target.zip and the golden ZIP (postprocess.zip_folder, Europe/London clock)

    python3 task30/generator/make.py          (full build, rebuild check, zips)
    python3 task30/generator/make.py --keep   (reuse target/: figures, goldens, write-up and zips only)
"""
import hashlib
import json
import os
import shutil
import sys
import tempfile

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import numpy as np  # noqa: E402

import postprocess  # noqa: E402
import build as BD  # noqa: E402
import core  # noqa: E402
import deliver as DL  # noqa: E402
import metadata as MD  # noqa: E402
import pack  # noqa: E402
import results as RS  # noqa: E402
import writeup as WU  # noqa: E402

TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
GOLDEN = os.path.join(TASK, "golden")
ZONE = "Europe/London"
GOLDEN_ZIP = "task30_golden.zip"
DEPOTS, ND, KINDS = core.DEPOTS, core.ND, core.KINDS
KIND_NAME = dict(zip(KINDS, pack.KIND_NAME))
WEIGHTS = {"recommendation": 18, "components": 20, "asks": 53, "instruction": 9}
R5_FREED = "desk hours freed"


def r0(x):
    return int(round(float(x)))


def r3(x):
    return round(float(x), 3)


def r2(x):
    return round(float(x), 2)


def route_block(v, line):
    return {"hours": {m: r0(v["hours"][d]) for d, m in enumerate(DEPOTS)},
            "pct": {m: r2((v["hours"][d] / line[d] - 1) * 100) for d, m in enumerate(DEPOTS)},
            "pct_abs": {m: abs(r2((v["hours"][d] / line[d] - 1) * 100)) for d, m in enumerate(DEPOTS)},
            "call": RS.short(v["hours"], line), "freed": r0(v["freed"]),
            "desk_clears": {m: r0(v["cleared_d"][d]) for d, m in enumerate(DEPOTS)},
            "planned": {m: r0(v["planned_d"][d]) for d, m in enumerate(DEPOTS)}}


def figures(X, target):
    W, st, ms = X["W"], X["stated"], X["measures"]
    R, line, D, sched = W["R"], W["line"], W["D"], W["sched"]
    g = R["golden"]
    gs = lambda fid: r0(st[fid][0])
    band = lambda fid: [r0(st[fid][1]), r0(st[fid][2])]
    call = RS.short(g["hours"], line)
    F = {"call": call, "call_text": "Wexbourne, Pennar and Stowick",
         "not_short": [m for m in DEPOTS if m not in call]}
    assert F["call_text"] == ", ".join(call[:-1]) + " and " + call[-1]
    F["budgeted"] = {m: int(core.ROSTER26[d]) for d, m in enumerate(DEPOTS)}
    F["in_post"] = {m: int(core.ENG[d]) for d, m in enumerate(DEPOTS)}
    F["net_hours"], F["desk_pct"] = int(core.NET_HOURS), 85
    F["lines"] = {m: r0(line[d]) for d, m in enumerate(DEPOTS)}
    F["hours"] = {m: gs(m) for m in DEPOTS}
    F["hours_bands"] = {m: band(m) for m in DEPOTS}
    F["pct_of_line"] = {m: r2((g["hours"][d] / line[d] - 1) * 100) for d, m in enumerate(DEPOTS)}
    F["pct_abs"] = {m: abs(v) for m, v in F["pct_of_line"].items()}
    F["gap_to_line"] = {m: r0(g["hours"][d] - line[d]) for d, m in enumerate(DEPOTS)}
    F["desk_clears"] = {m: r0(g["cleared_d"][d]) for d, m in enumerate(DEPOTS)}
    F["planned"] = {m: r0(g["planned_d"][d]) for d, m in enumerate(DEPOTS)}
    F["reactive"] = {m: r0(g["hours"][d] - g["planned_d"][d]) for d, m in enumerate(DEPOTS)}
    F["c1"] = {"Wexbourne": gs("desk_clears_wexbourne"), "Pennar": gs("desk_clears_pennar")}
    F["c1_bands"] = {"Wexbourne": band("desk_clears_wexbourne"), "Pennar": band("desk_clears_pennar")}
    F["c2"] = {"Stowick": gs("planned_hours_stowick"), "Colby Vale": gs("planned_hours_colby_vale")}
    F["c2_bands"] = {"Stowick": band("planned_hours_stowick"), "Colby Vale": band("planned_hours_colby_vale")}
    F["freed"], F["freed_band"] = gs("desk_hours_freed"), band("desk_hours_freed")
    F["r5"] = dict(F["hours"], **{R5_FREED: F["freed"]})
    F["r5_bands"] = dict(F["hours_bands"], **{R5_FREED: F["freed_band"]})
    for fid in ("desk_clears_wexbourne", "desk_clears_pennar", "planned_hours_stowick", "planned_hours_colby_vale",
                "desk_hours_freed") + tuple(DEPOTS):
        assert abs(st[fid][0] - round(float(RS.values(g)[fid]))) < 1e-9, fid
    F["network"] = {"hours": r0(g["hours"].sum()), "line": r0(line.sum()), "planned": r0(g["planned"]),
                    "desk_clears": r0(g["cleared"])}
    # the fitted quantities
    F["controller_share"] = {m: r3(W["pib"]["lca"][d]) for d, m in enumerate(DEPOTS)}
    for k in ("code", "event", "hierarchy", "majority", "union", "calibrated"):
        F["share_" + k] = {m: r3(W["pib"][k][d]) for d, m in enumerate(DEPOTS)}
    beta, visit = W["s2"]["ols"][0], W["s2"]["ols"][1]
    F["visit_time"] = {m: r3(visit[d]) for d, m in enumerate(DEPOTS)}
    F["drive_per_visit"] = {m: r3(W["T"]["tdrive"][d]) for d, m in enumerate(DEPOTS)}
    F["access_per_visit"] = {m: r3(visit[d] - W["T"]["tdrive"][d]) for d, m in enumerate(DEPOTS)}
    F["job_hours"] = {m: {KIND_NAME[k]: r3(beta[d, i]) for i, k in enumerate(KINDS)} for d, m in enumerate(DEPOTS)}
    F["job_hours_fleet"] = {KIND_NAME[k]: r3(beta[:, i].mean()) for i, k in enumerate(KINDS)}
    F["booked_per_job"] = {m: {KIND_NAME[k]: r3(W["T"]["booked"][d, i]) for i, k in enumerate(KINDS)}
                           for d, m in enumerate(DEPOTS)}
    F["standard_hours"] = {KIND_NAME[k]: float(core.STD[i]) for i, k in enumerate(KINDS)}
    # the counts (Step-by-Step only)
    tabs = W["tabs"]
    F["counts"] = {"engineer-days": int(len(D["y"])), "job lines": int(D["cnt"].sum()),
                   "site visits": int(D["sites"].sum()), "keyed days": int(D["man"].sum()),
                   "gateway call-outs": int(sum(t.sum() for t in tabs)),
                   "call-outs off the gateway": int(sum(c["tab2"].sum() for c in W["co"]))}
    F["callouts_total"] = c_all = int(F["counts"]["gateway call-outs"] + F["counts"]["call-outs off the gateway"])
    assert c_all == int(D["cnt"][:, 0].sum())
    F["latent_fit"] = {"classes": 4, "floor": 0.01, "iterations": 1500, "freed_tables_parameters": 120}
    F["gateway_callouts"] = {m: int(tabs[d].sum()) for d, m in enumerate(DEPOTS)}
    with open(os.path.join(target, pack.FILES["lines"]), encoding="utf-8") as f:
        F["timesheet_rows"] = sum(1 for _ in f) - 1
    F["lines_sent_twice"] = F["timesheet_rows"] - F["counts"]["job lines"]
    ko = ms["keyed_over_ten"]
    F["keyed_over_ten"] = {"share": r3(ko[0]), "other": r3(ko[1]), "days": ko[2]}
    F["admission_se"] = {m: round(float(ms["admission_se"][d]), 0) for d, m in enumerate(DEPOTS)}
    td = ms["top_decile"]
    F["top_decile"] = {"threshold": round(td["threshold"], 2), "days": td["days"], "share_pct": round(100 * td["share"], 1),
                       "mean": round(td["mean"], 3)}
    fp = ms["floor_places"]
    F["floor_places"] = {pl: {"wexbourne": round(v["wexbourne"], 1), "pennar": round(v["pennar"], 1),
                              "freed": r0(v["freed"])} for pl, v in fp.items()}
    F["trim_percentiles"] = [1, 99]               # the trim rebuild's cut (core.S2_VARIANTS pct199)
    assert core.S2_VARIANTS["pct199"] == {"pct": 1.0}
    F["floors_in_battery"] = {b: kw for b, kw in core.S1_VARIANTS.items() if "alpha" in kw}
    F["refused_crosses"] = [{"name": r["name"], "call": [DEPOTS[d] for d, c in enumerate(r["call"]) if c == "S"],
                             "golden_call": bool(r["right"]), "house": round(float(r["house"]), 1),
                             "v4": round(float(r["v4"]), 1), "z": round(float(r["z"]), 1),
                             "miss": None if r["miss"] is None else [round(float(r["miss"][0]), 2), r["miss"][1]]}
                            for r in ms["refused_block"]]
    F["paid_2025"] = {m: r0(ms["paid_2025"][d]) for d, m in enumerate(DEPOTS)}
    F["schedule_2026"] = {"call-outs": {m: int(sched["calls"][d]) for d, m in enumerate(DEPOTS)},
                          "gateway call-outs": {m: int(sched["gateway"][d]) for d, m in enumerate(DEPOTS)},
                          "site visits": {m: int(sched["visits"][d]) for d, m in enumerate(DEPOTS)}}
    # the refusals and the checks
    zed = ms["zed"]
    F["paid_hours_z"] = {a: [r2(x) for x in zed[a][1]] for a in zed}
    F["paid_hours_z_max"] = {a: round(float(np.abs(zed[a][1]).max()), 1) for a in zed}
    F["rejected_hours_rebuilds"] = {a: F["paid_hours_z_max"][a] for a in zed if F["paid_hours_z_max"][a] >= core.ADMIT_Z}
    F["admitted_hours_max_z"] = max(v for a, v in F["paid_hours_z_max"].items() if v < core.ADMIT_Z)
    F["admit_z"] = int(core.ADMIT_Z)
    F["battery"] = {"admitted": len(W["admitted"]), "listed": len(core.FAMILY), "hours rebuilds admitted": len(
        {a for a, _ in W["admitted"]} | {"ols"}), "latent rebuilds": len({b for _, b in W["admitted"]} | {"lca"})}
    lr, sh_same, sh_sep = ms["same_mix"]
    F["same_mix"] = {"loss": round(float(lr), 1), "parameters": 18, "critical": float(core.SAME_MIX_CRIT),
                     "shares_one_mix": {m: r3(sh_same[d]) for d, m in enumerate(DEPOTS)}}
    F["tables_freed"] = {k: abs(round(float(v), 1)) for k, v in ms["lr_free"].items()}
    F["classes"] = {}
    for K, c in ms["classes"].items():
        F["classes"]["K%d" % K] = {"log_likelihood": round(float(c["ll"]), 1), "parameters": int(c["npar"]),
                                   "aic": round(float(c["aic"]), 1), "bic": round(float(c["bic"]), 1),
                                   "desk_clears": {m: r0(c["cleared"][d]) for d, m in enumerate(DEPOTS)},
                                   "call": c["short"]}
    F["classes_gain"] = {"K3_loss": abs(round(float(2 * (ms["classes"][4]["ll"] - ms["classes"][3]["ll"])), 1)),
                         "K5_gain": round(float(2 * (ms["classes"][5]["ll"] - ms["classes"][4]["ll"])), 1),
                         "K3_params": int(ms["classes"][4]["npar"] - ms["classes"][3]["npar"]),
                         "K5_params": int(ms["classes"][5]["npar"] - ms["classes"][4]["npar"])}
    c1, c2 = W["check1"], W["check2"]
    F["checks"] = {"agreement observed": round(float(W["obs"][0]), 4), "day hours observed": r2(W["obs"][1]),
                   "agreement golden ratio": round(float(c1["golden"]), 4),
                   "day hours golden ratio": round(float(c2["golden"]), 4),
                   "agreement close code ratio": round(float(c1["code"]), 3),
                   "day hours booked ratio": round(float(c2["booked"]), 3)}
    F["r4_checks"] = {"agreement statistic, predicted over observed": round(float(c1["golden"]), 4),
                      "day-hours statistic, predicted over observed": round(float(c2["golden"]), 4)}
    F["r4_bands"] = {k: [0.994, 1.006] for k in F["r4_checks"]}
    fz = X["spec"]["falsification"]
    F["falsification"] = {"golden_off": round(abs(fz["golden"] - 1.0), 5),
                          "rivals_off": {k: round(abs(v - 1.0), 4) for k, v in fz["rivals"].items()}}
    zk = ms["zed_keyed2"]
    F["keyed_unweighted"] = {"by_depot": {m: r2((zk[0][d] - 1) * 100) for d, m in enumerate(DEPOTS)},
                             "over_pct_lo": r2((zk[0].min() - 1) * 100), "over_pct_hi": r2((zk[0].max() - 1) * 100),
                             "z_lo": round(float(zk[1].min()), 1), "z_hi": round(float(zk[1].max()), 1)}
    # the shortcuts, each as the answer blocks name it
    for name, key in (("reflex", "S1+S2"), ("s1_lost", "S1"), ("s2_lost", "S2"), ("rigorous", "rigorous"),
                      ("generous", "generous"), ("calibrated", "calibrated"), ("hedge", "hedge"), ("cutoff", "cutoff"),
                      ("fact_s1", "fact S1"), ("fact_s2", "fact S2"),
                      ("any_sign", "generous:any controller sign, hours fitted in full"),
                      ("hierarchy_fit", "hedge:parts then event then code, hours fitted in full"),
                      ("event_fit", "cutoff:event class as the cause, hours fitted in full")):
        F[name] = route_block(R[key], line)
    F["truth_pct"] = {m: r2((R["truth"]["hours"][d] / line[d] - 1) * 100) for d, m in enumerate(DEPOTS)}
    F["perturbations"] = len(X["perturb"])
    F["text"] = {fid: "%s (%s to %s)" % (WU.n0(a), WU.n0(b), WU.n0(c)) for fid, (a, b, c, _) in st.items()}
    return F


# ---------------------------------------------------------------- effort.json
def effort(X, F):
    W, P = X["W"], X["prices"]
    R, line, sched = W["R"], W["line"], W["sched"]
    rf = R["S1+S2"]
    gcall = F["call"]
    comp = lambda v, a, b: {a[0]: r0(v[a[1]][a[2]]), b[0]: r0(v[b[1]][b[2]])}
    c1v = lambda v: comp(v, ("Wexbourne", "cleared_d", 3), ("Pennar", "cleared_d", 4))
    c2v = lambda v: comp(v, ("Stowick", "planned_d", 5), ("Colby Vale", "planned_d", 1))
    r5v = lambda v: dict({m: r0(v["hours"][d]) for d, m in enumerate(DEPOTS)}, **{R5_FREED: r0(v["freed"])})
    std_planned = (sched["jobs"] * core.STD[None, 1:]).sum(1)          # the schedule at standard times
    every_gw = 0.85 * sched["gateway"]
    paid25 = X["measures"]["paid_2025"]
    quick_r5 = dict({m: r0(paid25[d]) for d, m in enumerate(DEPOTS)}, **{R5_FREED: r0(rf["freed"])})
    c = F["counts"]
    quick_r1 = dict(c)
    quick_r1["site visits"] = c["job lines"]                  # every job taken as a visit of its own
    quick_r1["gateway call-outs"] = int(X["raised_by_gateway"])     # the call-outs the gateway raised
    quick_r1["call-outs off the gateway"] = int(c["gateway call-outs"] + c["call-outs off the gateway"]
                                                - X["raised_by_gateway"])
    wrong_set = "the call is one set of short depots and the rubric's recommendation criterion is all or nothing"
    results = [
        {"id": "R1", "name": "the linked panel", "graded_as": "Step-by-Step only", "figure": "counts", "depends": [],
         "independent": "", "golden": c, "bands": {k: [v, v] for k, v in c.items()},
         "passes": {"quick": quick_r1, "careful": dict(c), "thorough": dict(c)}},
        {"id": "R2", "name": "the call-outs the desk clears", "graded_as": "Component 1", "figure": "c1",
         "depends": ["R1"], "independent": "", "golden": F["c1"], "bands": F["c1_bands"],
         "precedent": ["L58", "L57", "L70"],
         "passes": {"quick": {"Wexbourne": r0(every_gw[3]), "Pennar": r0(every_gw[4])}, "careful": c1v(rf),
                    "thorough": dict(F["c1"])}},
        {"id": "R3", "name": "the hours the planned visits take", "graded_as": "Component 2", "figure": "c2",
         "depends": ["R1"], "independent": "", "golden": F["c2"], "bands": F["c2_bands"],
         "precedent": ["N21", "L57", "N20"],
         "passes": {"quick": {"Stowick": r0(std_planned[5]), "Colby Vale": r0(std_planned[1])}, "careful": c2v(rf),
                    "thorough": dict(F["c2"])}},
        {"id": "R4", "name": "the checks on the records", "graded_as": "Step-by-Step only", "figure": "r4_checks",
         "depends": ["R2", "R3"], "independent": "", "golden": F["r4_checks"], "bands": F["r4_bands"],
         "precedent": ["L28", "L37"],
         "passes": {"quick": None,
                    "careful": {"agreement statistic, predicted over observed": F["checks"]["agreement close code ratio"],
                                "day-hours statistic, predicted over observed": F["checks"]["day hours booked ratio"]},
                    "thorough": dict(F["r4_checks"])}},
        {"id": "R5", "name": "each depot's hours and the hours freed", "graded_as": "Ask 1, Ask 2", "figure": "r5",
         "depends": ["R2", "R3"], "independent": "", "golden": F["r5"], "bands": F["r5_bands"], "precedent": ["L63"],
         "passes": {"quick": quick_r5, "careful": r5v(rf), "thorough": dict(F["r5"])}},
        {"id": "R6", "name": "the short depots", "graded_as": "Final Recommendation", "figure": "call",
         "depends": ["R5"], "independent": "", "golden": list(gcall), "precedent": ["L70", "N27", "L56"],
         "passes": {"quick": {"value": RS.short(paid25, line), "grade": "missed", "why": wrong_set},
                    "careful": {"value": RS.short(rf["hours"], line), "grade": "missed", "why": wrong_set},
                    "thorough": list(gcall)}},
    ]
    named = [("the reflex route", "S1+S2"), ("S1 lost", "S1"), ("S2 lost", "S2"), ("rigorous", "rigorous"),
             ("generous", "generous"), ("calibrated", "calibrated"), ("hedge", "hedge"), ("cutoff", "cutoff"),
             ("S1 one-fact shortcut", "fact S1"), ("S2 one-fact shortcut", "fact S2"), ("S1 over-corrected", "over S1"),
             ("S2 over-corrected", "over S2")]
    shortcuts = [{"name": n, "answer": P[k]["call"]} for n, k in named]
    routes = [{"name": "the golden", "answer": list(gcall), "golden": True},
              {"name": "today's paid hours against the lines", "answer": RS.short(paid25, line)}] + shortcuts
    golden_family = [{"name": "battery: hours %s, latent %s" % (a, b), "answer": RS.short(v["hours"], line)}
                     for (a, b), v in zip(W["admitted"], W["fam"])]
    golden_family += [{"name": "latent classes K=5 from random starts",
                       "answer": F["classes"]["K5"]["call"]}]
    factorial = {
        "golden_answer": list(gcall),
        "reflex_route": {"answer": RS.short(rf["hours"], line)},
        "judgments": [
            {"id": "S1", "kind": "stump", "name": "which gateway call-outs are controller faults, from the three "
             "records of cause fitted as latent classes", "precedent": ["L58", "L70", "N27"],
             "dropped": {"answer": P["S1"]["call"], "results_moved": ["R2", "R4", "R5", "R6"]},
             "alone": {"answer": P["S2"]["call"], "results_rescued": ["R2"]}},
            {"id": "S2", "kind": "stump", "name": "what a site visit and a job take, from day hours less the drive "
             "fitted on site visits and jobs by depot", "precedent": ["N21", "L57", "N20"],
             "dropped": {"answer": P["S2"]["call"], "results_moved": ["R3", "R4", "R5", "R6"]},
             "alone": {"answer": P["S1"]["call"], "results_rescued": ["R3"]}},
            {"id": "J3", "kind": "reflex", "name": "identifiers, resent lines, depot codes, clocks and moved parts "
             "reconciled; distractors set aside", "precedent": ["R01", "R02"]},
            {"id": "J4", "kind": "reflex", "name": "a per-job least-squares fit of pooled day totals by depot",
             "precedent": ["R102", "R03"]},
            {"id": "J5", "kind": "reflex", "name": "the three records cross-tabulated and a rule chosen over them",
             "precedent": ["R14", "R32"]},
            {"id": "J6", "kind": "reflex", "name": "the desk's share, the net hours and the schedule applied as filed",
             "precedent": ["R93"]}]}
    forcing = {"kind": "set", "golden_answer": list(gcall), "golden_family": golden_family,
               "shortcuts": [dict(s) for s in shortcuts],
               "perturbations": [{"input": p["input"], "answer": p["answer"], "figures": p["figures"]}
                                 for p in X["perturb"]]}
    fam_rows = {n: r for n, r in P.items() if ":" in n and not n.startswith("battery")}
    by_family = {}
    for n, r in fam_rows.items():
        by_family.setdefault(n.split(":", 1)[0], []).append((n.split(":", 1)[1], r))
    rep = {}
    for fam, rows in by_family.items():
        top = max(rows, key=lambda t: max(t[1]["house"], t[1]["v4"]))
        rep[fam] = {"settings": len(rows), "dearest": top[0], "house": round(top[1]["house"], 2),
                    "v4": round(top[1]["v4"], 2), "call": top[1]["call"], "right_at": [s for s, r in rows if r["right"]]}
    reprice = {"settings": len(fam_rows), "max_house": round(max(r["house"] for r in fam_rows.values()), 2),
               "max_v4": round(max(r["v4"] for r in fam_rows.values()), 2),
               "right": sum(1 for r in fam_rows.values() if r["right"]), "by_family": rep,
               "named": {n: {"call": P[k]["call"], "house": round(P[k]["house"], 2), "v4": round(P[k]["v4"], 2)}
                         for n, k in named},
               "on": "the stated golden and bands of the answer blocks (whole hours and call-outs), corelib's house "
                     "and v4-ECF rubrics"}
    thin = {"Colby Vale under its line, per cent": F["pct_of_line"]["Colby Vale"],
            "Pennar over its line, per cent": F["pct_of_line"]["Pennar"],
            "Colby Vale's nearest admitted rebuild, per cent": X["nearest"]["Colby Vale"],
            "Pennar's nearest admitted rebuild, per cent": X["nearest"]["Pennar"],
            "generous family's dearest, house": rep["generous"]["house"],
            "generous family's dearest, v4-ECF": rep["generous"]["v4"]}
    return {"results": results,
            "hints": [{"sentence": "the timesheet's line hours are the day's hours spread by standard times, so fit day "
                                   "hours on site visits and jobs", "rescues": ["R3"]},
                      {"sentence": "no record of the cause is right, fit the three together", "rescues": ["R2"]}],
            "routes": routes, "weights": WEIGHTS, "factorial": factorial, "forcing": forcing, "reprice": reprice,
            "thin_rows": thin,
            # core.py's block of refused cuts of the days crossed with a wrong cause: priced and reported, not run
            # routes (each stands on an hours fit the paid-hours test refuses), so not a failure of the reprice
            "refused_crosses": {"status": "priced and reported, not a run route; each hours fit refused at %.1f "
                                          "standard errors or more" % core.ADMIT_Z,
                                "rows": F["refused_crosses"]}}


def nearest(X):
    """Each thin member's admitted rebuild nearest its line, per cent of line."""
    W = X["W"]
    out = {}
    for d, m in ((1, "Colby Vale"), (4, "Pennar")):
        v = [(fam["hours"][d] / W["line"][d] - 1) * 100 for fam in W["fam"]]
        out[m] = r2(max(v) if m == "Colby Vale" else min(v))
    return out


def raised_by_gateway(target):
    import csv
    n = 0
    with open(os.path.join(target, pack.FILES["jobs"]), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            n += row["callout_raised_by"] == "GATEWAY"
    return n


def digest(folder):
    h = hashlib.sha256()
    for name in sorted(os.listdir(folder)):
        h.update(name.encode())
        h.update(open(os.path.join(folder, name), "rb").read())
    return h.hexdigest()[:16]


def goldens(F, X, folder=GOLDEN):
    if os.path.isdir(folder):
        shutil.rmtree(folder)
    DL.build(folder, F, X)
    postprocess.own_mtimes(folder, {})


def main(argv):
    Ww = None
    if "--keep" not in argv:
        Ww, _ = BD.build(TARGET)
    X = RS.finish(RS.run(TARGET, Ww))
    X["nearest"] = nearest(X)
    X["raised_by_gateway"] = raised_by_gateway(TARGET)
    F = figures(X, TARGET)
    E = effort(X, F)
    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as f:
        json.dump(F, f, indent=1, sort_keys=True, default=float)
        f.write("\n")
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as f:
        json.dump(E, f, indent=1, sort_keys=True, default=float)
        f.write("\n")
    F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    goldens(F, X)
    WU.write(os.path.join(TASK, "submission.md"), F, X)
    MD.write(os.path.join(TASK, "metadata.json"))
    t1, g1 = digest(TARGET), digest(GOLDEN)
    print("target=%s golden=%s  core output md5 %s  call %s" % (t1, g1, X["md5"], F["call_text"]))
    if "--keep" not in argv and "--once" not in argv:
        tmp = tempfile.mkdtemp(prefix="task30-rebuild-")
        try:
            BD.build(os.path.join(tmp, "target"))
            goldens(F, X, os.path.join(tmp, "golden"))
            t2, g2 = digest(os.path.join(tmp, "target")), digest(os.path.join(tmp, "golden"))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        assert t1 == t2, "target rebuild differs: %s against %s" % (t1, t2)
        assert g1 == g2, "golden rebuild differs: %s against %s" % (g1, g2)
        print("rebuild byte-identical: target=%s golden=%s" % (t2, g2))
    postprocess.zip_folder(TARGET, os.path.join(TASK, "target.zip"), zone=ZONE)
    postprocess.zip_folder(GOLDEN, os.path.join(TASK, GOLDEN_ZIP), zone=ZONE)
    print("zips cut:", os.path.getsize(os.path.join(TASK, "target.zip")),
          os.path.getsize(os.path.join(TASK, GOLDEN_ZIP)))


if __name__ == "__main__":
    main(sys.argv[1:])
