"""The generator's assertions on the cut pack (task30/target/): every row of the design note's semantic fork table,
the battery (239 admitted of 399 listed) and its two admission tests, core.py's block of refused crosses, the class-count comparison, every coded route's wrong call,
each hidden factor's footprint outside the depots that decide the call, the Layer 1 mess neutral, the input gates,
the physical limits and the no-dictionary rule. Exit 0 when every assertion holds.

    python3 task30/generator/checks.py
"""
import csv
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import core  # noqa: E402
import docs  # noqa: E402
import pack  # noqa: E402
import reader  # noqa: E402
import results  # noqa: E402

TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
DEPOTS, ND = core.DEPOTS, core.ND
GOLD = ["Wexbourne", "Pennar", "Stowick"]
ROWS = []


def ok(name, cond, detail=""):
    ROWS.append((name, bool(cond), detail))
    print("%s  %-58s %s" % ("PASS" if cond else "FAIL", name, detail))


def pdf_text(name):
    r = subprocess.run(["pdftotext", os.path.join(TARGET, name), "-"], capture_output=True, text=True)
    return re.sub(r"\s+", " ", r.stdout)


def xlsx_text(name):
    with zipfile.ZipFile(os.path.join(TARGET, name)) as z:
        raw = " ".join(z.read(n).decode("utf-8", "ignore") for n in z.namelist() if n.endswith(".xml"))
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw))


def filed(sentence, text):
    """The sentence in the document's text, read past line breaks and the hyphens a line break drops."""
    flat = lambda t: re.sub(r"[\s\-]+", "", t)
    return flat(sentence) in flat(text)


def call_of(hours, line):
    return results.short(hours, line)


def main():
    X = results.finish(results.run(TARGET))
    W = X["W"]
    R, line, sched, D = W["R"], W["line"], W["sched"], W["D"]
    gcall = call_of(R["golden"]["hours"], line)
    ok("golden call", gcall == GOLD, ", ".join(gcall))
    ok("core output on the cut pack", X["md5"] == results.OUT_MD5, X["md5"])
    brief, desk = pdf_text(docs.FILES["brief"]), pdf_text(docs.FILES["desk"])
    proc = pdf_text(docs.FILES["procedure"])
    roster = xlsx_text(docs.FILES["roster"])
    lit = docs.LITERAL
    # ---------------------------------------------------------------- the semantic fork table
    ok("SF1 engineer hours: every paid field hour", filed(lit["hours"], brief))
    fam_pct = np.array([(v["hours"] / line - 1) * 100 for v in W["fam"]])
    near = np.abs(fam_pct).min()
    ok("SF2 short: over budgeted engineers at 1,760", filed(lit["net"], roster) and filed(lit["short"], roster)
       and round(near, 2) >= 0.98, "no admitted rebuild within %.2f per cent of a line" % near)
    ok("SF3 the desk's 85 per cent of controller faults", filed(lit["desk"], desk) and filed(lit["controller"], desk))
    alltext = " ".join(pdf_text(n) for n in (docs.FILES["desk"], docs.FILES["brief"], docs.FILES["procedure"])).lower()
    ok("SF3 no sentence narrows which controller faults the 85 per cent covers",
       not re.search(r"remote reset|parameter change|board[s]? (is|are) (not )?(changed|replaced)|exclud", alltext)
       and lit["controller"] == "A controller fault is a fault of a lift controller's processor, boards, software or "
                                 "inputs.")
    ok("SF4 gateway call-outs from the schedule's own row", np.array_equal(reader.schedule(TARGET)["gateway"],
                                                                         sched["gateway"]))
    jr = pd.read_csv(os.path.join(TARGET, pack.FILES["jobs"]), dtype=str, keep_default_na=False)
    co = jr[jr["job_kind"] == "CO"]
    shared = jr.groupby(["engineer_id", "job_date", "site_id"])["job_kind"].agg(lambda s: (s == "CO").any() and len(s) > 1)
    ok("SF5 a site visit, one engineer at one site on one day", filed(lit["visit"], brief) and "site_id" in jr.columns)
    ok("SF6 the hours the planned visits take", filed(lit["planned"], brief))
    ok("SF7 the hours the desk frees, a call-out in full", filed(lit["freed"], brief))
    ok("SF8 a call-out on a site visit of its own", filed(lit["callout"], brief) and not shared.any(),
       "%d call-outs, none sharing a site visit with another job" % len(co))
    groups = {"door gear", "controller", "drive and mechanical"}
    cc = pd.read_csv(os.path.join(TARGET, pack.FILES["close_codes"]))
    ec = pd.read_csv(os.path.join(TARGET, pack.FILES["event_codes"]))
    pc = pd.read_csv(os.path.join(TARGET, pack.FILES["parts"]))
    four = set(cc["cause_group"]) | set(ec["cause_group"]) | set(pc["cause_group"])
    cls = X["measures"]["classes"]
    ok("SF9 four cause groups; three classes lose, five file the same call",
       groups <= four and len(set(cc["cause_group"])) == 4 and cls[3]["ll"] < cls[4]["ll"] - 1000
       and cls[4]["aic"] < cls[5]["aic"] and cls[4]["bic"] < cls[5]["bic"] and cls[5]["short"] == GOLD
       and cls[3]["short"] != GOLD, "K3 %.1f, K4 %.1f, K5 %.1f" % (cls[3]["ll"], cls[4]["ll"], cls[5]["ll"]))
    adm = {(a, b): v for (a, b), v in zip(W["admitted"], W["fam"])}
    same = lambda keys: all(call_of(adm[k]["hours"], line) == GOLD for k in keys)
    lr = X["measures"]["lr_free"]
    ok("SF10 which error tables are shared", same([("ols", b) for b in ("evdep", "ptdep", "free")])
       and lr["one close-code table for every depot"] < -1000 and lr["parts and event tables by depot"] < 146.6,
       "freeing both gains %.1f on 120; one close-code table loses %.1f" % (
           lr["parts and event tables by depot"], -lr["one close-code table for every depot"]))
    ok("SF11 which call-outs enter the latent fit", same([("ols", "allrec")]) and W["same_mix"][0] > core.SAME_MIX_CRIT
       and "allrec_same" not in W["s1"], "one mix loses %.1f" % W["same_mix"][0])
    ok("SF12 the latent fit's floor and its placement", same([("ols", b) for b in ("a0", "a05", "a1", "a2", "a05dep",
                                                                                  "a1dep", "a05tab", "a1tab")]))
    ok("SF13 the years fitted", same([("ols", "recent"), ("ols", "dy"), ("recent", "lca")]))
    zmax = {a: float(np.abs(z[1]).max()) for a, z in W["zed"].items()}
    REFUSED = ("huber", "pct199", "no14", "no12", "stdonly", "pool0", "pool50", "keyedw", "keyedw_own")
    ADMITTED = ("ols", "wls", "trim", "recent", "pool70", "multi", "nodrive", "icpt", "pooljobs", "y2023", "y2024",
                "y2025", "wlsjobs", "drivereg", "no16", "no2")
    ok("SF14 the hours fit's form", same([(a, "lca") for a in ADMITTED if a != "ols"])
       and all(zmax[a] >= core.ADMIT_Z for a in REFUSED),
       "refused at %s standard errors" % ", ".join("%s %.1f" % (a, zmax[a]) for a in REFUSED))
    dr = pd.read_csv(os.path.join(TARGET, pack.FILES["depots"]), dtype=str)
    codes_lines = set(pd.read_csv(os.path.join(TARGET, pack.FILES["lines"]), dtype=str, usecols=["depot_code"])
                      ["depot_code"])
    ok("SF15 a depot: both codes mapped by the register",
       codes_lines <= set(dr["depot_code"]) | set(dr["depot_code_before_2024"]) and list(dr["depot"]) == list(DEPOTS))
    jk = pd.read_csv(os.path.join(TARGET, pack.FILES["kinds"]))
    ok("SF16 six job kinds with standard hours", len(jk) == 6 and np.allclose(jk["standard_hours_per_job"], core.STD))
    # ---------------------------------------------------------------- the battery and its admission tests
    ok("battery: 239 admitted of 399 listed, every one the golden call",
       len(W["admitted"]) == 239 and len(core.FAMILY) == 399 and all(call_of(v["hours"], line) == GOLD for v in W["fam"]))
    ok("admission test 1: the paid-hours identity", sorted(a for a in zmax if zmax[a] >= core.ADMIT_Z) == sorted(REFUSED)
       and sorted(a for a in zmax if zmax[a] < core.ADMIT_Z) == sorted(ADMITTED),
       ", ".join("%s %.1f" % (a, z) for a, z in sorted(zmax.items())))
    rb = X["measures"]["refused_block"]
    ok("refused crosses: nine, each on an hours fit refused at 5.6 standard errors or more, priced and reported",
       len(rb) == 9 and all(round(r["z"], 1) >= 5.6 for r in rb) and sum(r["right"] for r in rb) == 5,
       "; ".join("%s %s %.1f/%.1f z %.1f" % (r["name"][:40], r["call"], r["house"], r["v4"], r["z"]) for r in rb))
    ok("admission test 2: one cause mix on and off the gateway", W["same_mix"][0] > core.SAME_MIX_CRIT)
    ok("class counts: AIC and BIC prefer four", cls[4]["aic"] < min(cls[3]["aic"], cls[5]["aic"])
       and cls[4]["bic"] < min(cls[3]["bic"], cls[5]["bic"]))
    # ---------------------------------------------------------------- every coded route files a wrong call
    wrong = [k for k in R if k not in ("truth", "golden") and call_of(R[k]["hours"], line) == GOLD]
    ok("every coded route files a wrong call", not wrong, "%d routes" % (len(R) - 2) if not wrong else ", ".join(wrong))
    fam_rows = {n: r for n, r in X["prices"].items() if ":" in n and not n.startswith("battery")}
    top = max(fam_rows.items(), key=lambda t: max(t[1]["house"], t[1]["v4"]))
    ok("every family setting at 50 or under on both rubrics", max(top[1]["house"], top[1]["v4"]) <= 50.0,
       "%d settings; dearest %s at %.2f and %.2f" % (len(fam_rows), top[0], top[1]["house"], top[1]["v4"]))
    for k, n in (("S1", "S1 lost"), ("S2", "S2 lost"), ("S1+S2", "the reflex route")):
        ok("%s at 50 or under" % n, max(X["prices"][k]["house"], X["prices"][k]["v4"]) <= 50.0,
           "%.0f and %.0f" % (X["prices"][k]["house"], X["prices"][k]["v4"]))
    ok("the call holds under every perturbation", all(p["answer"] == GOLD for p in X["perturb"]),
       "%d perturbations" % len(X["perturb"]))
    # ---------------------------------------------------------------- the hidden factors across the data
    pib = W["pib"]
    gap1 = np.abs(pib["code"] - pib["lca"])
    ok("S1's factor at every depot: the close code off the fitted share", (gap1 > 0.05).all(),
       "gaps %s" % np.round(gap1, 3))
    pl_g, pl_b = R["golden"]["planned_d"], R["S2"]["planned_d"]
    gap2 = np.abs(pl_b / pl_g - 1)
    ok("S2's factor at every depot: booked hours off the fitted planned hours", (gap2 > 0.02).all(),
       "gaps %s" % np.round(gap2, 3))
    ov = D["y"] / (D["cnt"] @ core.STD + 0.6 * D["sites"]) > 1.2
    keyed = np.array([[D["man"][(D["d"] == d) & ov].mean(), D["man"][(D["d"] == d) & ~ov].mean()] for d in range(ND)])
    ok("keyed days rise with overrun at every depot", (keyed[:, 0] > 2 * keyed[:, 1]).all(), str(np.round(keyed, 3)))
    # ---------------------------------------------------------------- the Layer 1 mess decides nothing
    code = reader.depots(TARGET)
    _, _, dd = reader.days(TARGET, code)
    base = reader.callouts(TARGET, code, dd, D)[0]
    w0 = reader.WINDOW_H
    alt = {}
    for h in (10 / 60.0, 24.0):
        reader.WINDOW_H = h
        alt[h] = reader.callouts(TARGET, code, dd, D)[0]
    reader.WINDOW_H = w0
    ok("the raising event: any window from 10 minutes to a day", all(
        np.array_equal(a["tab"], b["tab"]) for h in alt for a, b in zip(alt[h], base)))
    ok("the gateway clock under a wide window", clock_neutral(dd, D))
    s1_novan = lca_without_moves(dd, D, code)
    hours_nv = core.hours_struct(sched, W["s2"]["ols"][0], W["s2"]["ols"][1], s1_novan)
    ok("parts left on the van: the same call", call_of(hours_nv[0] + hours_nv[1], line) == GOLD,
       "controller share %s" % np.round(s1_novan, 3))
    hd = hours_with_resent(D, dd, W)
    ok("resent lines kept: the same call", call_of(hd, line) == GOLD)
    # ---------------------------------------------------------------- input gates and realism
    names = sorted(os.listdir(TARGET))
    cats = {os.path.splitext(n)[1] for n in names}
    ok("10 or more usable files in 2 or more categories", len(names) >= 10 and len({".csv", ".xlsx", ".pdf"} & cats) >= 2,
       "%d files, %s" % (len(names), ", ".join(sorted(cats))))
    nl = sum(1 for _ in open(os.path.join(TARGET, pack.FILES["lines"]))) - 1
    ne = sum(1 for _ in open(os.path.join(TARGET, pack.FILES["events"]))) - 1
    ok("two large messy CSVs", nl > 20000 and ne > 3000, "%d lines, %d gateway events" % (nl, ne))
    ok("two distractors, unlabelled and unread", len(docs.DISTRACTORS) == 2 and all(
        n in names and not re.search(r"distract|unused|decoy|ignore", n, re.I) for n in docs.DISTRACTORS))
    ok("no data dictionary or readme", not [n for n in names if re.search(r"readme|dictionar|schema|manifest|field.?notes",
                                                                        n, re.I)])
    cols = set()
    for n in names:
        if n.endswith(".csv"):
            with open(os.path.join(TARGET, n), encoding="utf-8") as f:
                cols |= set(next(csv.reader(f)))
    worst = max(sum(1 for c in cols if re.search(r"\b%s\b" % re.escape(c), t)) for t in
                (brief, desk, proc, xlsx_text(docs.FILES["schedule"]), roster))
    ok("no document names eight or more column names", worst < 8, "at most %d" % worst)
    ok("procedure carries the basis sentence", filed(lit["basis"], proc))
    yh = np.rint(D["y"] * 100).astype(int)
    ok("no day over 24 hours", D["y"].max() <= 24.0, "max %.2f" % D["y"].max())
    ok("drive never longer than the day", (D["drive"] <= D["y"]).all())
    lh = pd.read_csv(os.path.join(TARGET, pack.FILES["lines"]), dtype={"hours": str}, usecols=["hours"])["hours"]
    ok("no line without hours", (lh.astype(float) > 0).all() and lh.str.match(r"^\d+\.\d\d$").all())
    vh = pd.read_csv(os.path.join(TARGET, pack.FILES["vehicles"]), dtype=str)
    ok("one vehicle row per engineer and date", not vh.duplicated(["engineer_id", "drive_date"]).any()
       and len(vh) == len(D["y"]))
    rep = co.groupby(["engineer_id", "job_date"])["callout_reported_local"].agg(lambda s: s.duplicated().any())
    ok("no engineer at two call-outs at once", not rep.any())
    ok("paid hours in hundredths sum the lines", int(yh.sum()) == int(np.rint(D["alloc"] * 100).sum()))
    steady = []
    for name, cols_ in ((pack.FILES["jobs"], ["job_no", "site_id", "lift_id"]), (pack.FILES["lines"], ["line_id"]),
                        (pack.FILES["stores"], ["txn_ref"]), (pack.FILES["lifts"], ["lift_id"])):
        fr = pd.read_csv(os.path.join(TARGET, name), dtype=str, usecols=cols_)
        for c in cols_:
            v = np.sort(fr[c].str.replace(r"\D", "", regex=True).astype(np.int64).unique())
            if len(v) > 2 and len(np.unique(np.diff(v))) == 1:
                steady.append("%s.%s" % (name, c))
    ok("no id column runs at one constant step", not steady, ", ".join(steady))
    import build
    late = []
    for name, col in ((pack.FILES["jobs"], "job_date"), (pack.FILES["lines"], "work_date"),
                      (pack.FILES["stores"], "txn_date"), (pack.FILES["vehicles"], "drive_date"),
                      (pack.FILES["events"], "event_time_utc"), (docs.FILES["training"], "completed_on")):
        last = pd.read_csv(os.path.join(TARGET, name), dtype=str, usecols=[col])[col].max()
        if last[:10] > min(build.EXPORTED[name].date().isoformat(), "2026-01-12"):
            late.append("%s %s" % (name, last))
    ok("every record dated on or before its export and the as-of", not late, ", ".join(late))
    per = pd.Series(1, index=pd.MultiIndex.from_arrays([D["d"], D["yr"], dd["engineer_id"].values])).groupby(
        level=[0, 1, 2]).sum()
    ok("engineer-days per engineer and year vary", per.nunique() > 20, "%d to %d, %d distinct counts" % (
        per.min(), per.max(), per.nunique()))
    for name, idc, datec in ((pack.FILES["jobs"], "job_no", "job_date"), (pack.FILES["lines"], "line_id", "work_date"),
                             (pack.FILES["stores"], "txn_ref", "txn_date")):
        fr = pd.read_csv(os.path.join(TARGET, name), dtype=str, usecols=[idc, datec])
        fr["n"] = fr[idc].str.replace(r"\D", "", regex=True).astype(np.int64)
        fr["s"] = fr[idc].str[0] if name == pack.FILES["stores"] else "x"
        back = sum(int((g.sort_values("n")[datec].str[:10] < g.sort_values("n")[datec].str[:10].cummax()).sum())
                   for _, g in fr.groupby("s"))
        ok("%s numbered in date order" % idc, back <= 0.01 * len(fr), "%d of %d rows dated before an earlier number"
           % (back, len(fr)))
    _, cpo = reader.callouts(TARGET, code, dd, D)
    ok("the raising event read either way: the event matched or the gateway named as raiser",
       ((cpo["a"] < 3) == (cpo["callout_raised_by"] == "GATEWAY")).all())
    longd = D["y"] > 14.0
    ok("long engineer-days reported, kept as the world's", True, "mean %.2f hours, %.2f per cent over 14, %d over 16, "
       "max %.1f" % (D["y"].mean(), 100 * longd.mean(), int((D["y"] > 16).sum()), D["y"].max()))
    fails = [r for r in ROWS if not r[1]]
    print("%s  task30 checks: %d rows, %d FAIL" % ("PASS" if not fails else "FAIL", len(ROWS), len(fails)))
    return 1 if fails else 0


def _probe(replace, frame):
    """A copy of target/ with one file replaced (the others linked), for a reading that differs in that file alone."""
    tmp = tempfile.mkdtemp(prefix="task30-probe-")
    for n in os.listdir(TARGET):
        if n != replace:
            os.symlink(os.path.join(TARGET, n), os.path.join(tmp, n))
    frame.to_csv(os.path.join(tmp, replace), index=False)
    return tmp


def clock_neutral(dd, D):
    """The gateway's UTC times misread as local times: the same tables under the 8-hour window."""
    ev = pd.read_csv(os.path.join(TARGET, pack.FILES["events"]), dtype=str)
    t = pd.to_datetime(ev["event_time_utc"])
    mis = t.dt.tz_localize("Europe/London", ambiguous="NaT", nonexistent="shift_forward").dt.tz_convert("UTC")
    ev["event_time_utc"] = mis.dt.strftime("%Y-%m-%d %H:%M:%S").where(mis.notna(), ev["event_time_utc"])
    tmp = _probe(pack.FILES["events"], ev)
    try:
        code = reader.depots(tmp)
        a = reader.callouts(tmp, code, dd, D)[0]
        b = reader.callouts(TARGET, code, dd, D)[0]
        return all(np.array_equal(x["tab"], y["tab"]) for x, y in zip(a, b))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def lca_without_moves(dd, D, code):
    """The controller share when the parts moved from a van are left out (only direct issues to the job read)."""
    st = pd.read_csv(os.path.join(TARGET, pack.FILES["stores"]), dtype=str, keep_default_na=False)
    tmp = _probe(pack.FILES["stores"], st[st["txn_type"] != "VAN TO JOB"])
    try:
        co = reader.callouts(tmp, code, dd, D)[0]
        return core.lca(core.depot_tabs(co))[0][:, 1]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def hours_with_resent(D, dd, W):
    """The golden's hours fit with the lines sent twice kept in each day's paid hours."""
    ts = pd.read_csv(os.path.join(TARGET, pack.FILES["lines"]), dtype=str).sort_values("line_id")
    ts["line_id"] = ts["line_id"].astype(int)
    ts = ts.sort_values("line_id")
    extra = ts[ts.duplicated(["job_no", "engineer_id", "work_date"])]
    add = extra.groupby(["engineer_id", "work_date"])["hours"].apply(lambda s: s.astype(float).sum())
    y = D["y"] + np.array([add.get((e, w), 0.0) for e, w in zip(dd["engineer_id"], dd["work_date"])])
    beta, visit, _ = core.s2_fit(dict(D, y=y))
    pl, re_, _ = core.hours_struct(W["sched"], beta, visit, W["pib"]["lca"])
    return pl + re_


if __name__ == "__main__":
    sys.exit(main())
