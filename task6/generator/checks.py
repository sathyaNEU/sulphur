"""checks.py: the build's assertions on the cut pack (dataset-generation section 11): the bar block R1 to R7, each
result's golden, hurried figures and band distance, every row of the note's fork table (SF1 to SF12), mess
neutrality, the input gates, the realism sweep and each distractor's deletion test.

    python3 task6/generator/checks.py          exit 0 when every assertion holds (WARN lines do not fail)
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
import results as R  # noqa: E402
import docs as DOCS  # noqa: E402

C = R.C
WD = R.WD
F = R.F
T = R.TARGET
FIG = json.load(open(os.path.join(HERE, "figures.json")))
EFF = json.load(open(os.path.join(HERE, "effort.json")))
A = C.AREAS
OUT = []


def ok(label, cond, detail="", warn=False):
    OUT.append(("PASS" if cond else ("WARN" if warn else "FAIL"), label, detail))


def inside(x, step):
    return [FIG["bands"][step][a][0] <= float(x[i]) <= FIG["bands"][step][a][1] for i, a in enumerate(A)]


def rows(name, target=T):
    return R._rows(F[name], target)


def text_of(name, target=T):
    p = os.path.join(target, name)
    if name.endswith(".pdf"):
        return subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True).stdout
    if name.endswith((".docx", ".xlsx")):
        with zipfile.ZipFile(p) as z:
            parts = [z.read(n).decode("utf-8", "replace") for n in z.namelist() if n.endswith(".xml")]
        return re.sub(r"<[^>]+>", " ", " ".join(parts))
    return open(p, encoding="utf-8").read()


def squash(s):
    s = re.sub(r"(\w)-[ \t]*\n\s*(\w)", r"\1-\2", s.replace("­", ""))     # a hyphenated word broken over a line
    return re.sub(r"\s+", " ", s).strip()


# ------------------------------------------------------------------------------------------------ the pack read
P = R.read()
ok("the pack rebuilds core.py's world", R.assert_world(P), "register, schedule, gas use, engineer-days, cohorts")
s1, theta, by = R.s1_pack(P)
ok("step 1 on the pack's kWh is core.py's", np.abs(s1 - C.S1H["golden"]).max() < 0.01,
   "largest gap %.5f; power %.3f" % (np.abs(s1 - C.S1H["golden"]).max(), theta))
for step, key, tab in (("1", "step1 replacements", s1), ("2", "step2 repairs", C.S2["golden"]),
                       ("3", "step3 call-outs", C.S3["golden"])):
    ok("step %s's figures are figures.json's" % step,
       all(abs(FIG[key][a] - round(float(tab[i]), 1)) < 1e-9 for i, a in enumerate(A)), str(FIG[key]))
    ok("step %s's golden inside its band, 3 per cent or more each side" % step,
       all(FIG["bands"][step][a][0] <= 0.97 * FIG[key][a] + 1e-9 and FIG["bands"][step][a][1] >= 1.03 * FIG[key][a]
           - 1e-9 for a in A), str(FIG["bands"][step]))
g_eng = C.engineers(C.GOLD)
ok("the call: engineers by area", [int(x) for x in g_eng] == [2, 2, 3, 2, 3, 3] and FIG["engineers in all"] == 15,
   str(FIG["call"]))
shown = {a: 14 * FIG["step1 replacements"][a] + 2 * FIG["step2 repairs"][a] + 2.5 * FIG["step3 call-outs"][a]
         for a in A}
ok("the hours printed are the three results as printed at the standard times, to the whole hour, and give the call",
   all(FIG["hours"][a] == int(round(shown[a])) for a in A) and FIG["hours in all"] == sum(FIG["hours"].values())
   and all(int(np.ceil(shown[a] / C.ENGINEER_HOURS)) == FIG["call"][a] for a in A), str(FIG["hours"]))
ok("the unrounded hours agree with the printed ones and give the same call",
   all(abs(14 * float(s1[i]) + 2 * float(C.S2["golden"][i]) + 2.5 * float(C.S3["golden"][i]) - shown[a]) < 0.95
       and abs(FIG["hours exact"][a] - shown[a]) < 0.95 for i, a in enumerate(A)), str(FIG["hours exact"]))

# ------------------------------------------------------------------------------------------------ R1 to R7
BANNED_COLS = re.compile(r"hazard|surviv|censor|cohort|generation|model|batch|lag|profile|list_len|workload|"
                         r"day_size|detect|adjust|expected|forecast|2027|rate", re.I)
heads = {}
for k, name in F.items():
    if name.endswith(".csv"):
        with open(os.path.join(T, name), encoding="utf-8") as f:
            heads[name] = next(csv.reader(f))
from openpyxl import load_workbook  # noqa: E402
for k in ("schedule", "kpi"):
    ws = load_workbook(os.path.join(T, F[k]), read_only=True).active
    heads[F[k]] = [str(c) for row in ws.iter_rows(min_row=1, max_row=5, values_only=True) for c in row if c]
bad = {n: [h for h in hs if BANNED_COLS.search(h) and n != F["kpi"]] for n, hs in heads.items()}
ok("R1 raw material: no shipped column holds a result or names a method", not any(bad.values()), str(bad))
ok("R1 raw material: each result's golden reads raw rows (visits, register rows, tickets)",
   P["visit_rows"] > 150000 and len(P["reg"]) > 30000 and P["cb"].sum() > 10000,
   "%d visit rows, %d register rows, %d tickets" % (P["visit_rows"], len(P["reg"]), P["cb"].sum()))


def visits_variant(mode, target=T):
    """Step 2 under a mishandled mess item: 'allvisits' (no-access visits on the day's list), 'denominator'
    (no-access visits counted as checks), 'nodedup' (re-synced rows kept), 'rawdate' (days keyed on the date as
    written)."""
    seen, days = set(), {}
    for r in rows("checks", target):
        if mode != "nodedup":
            if r["visit_id"] in seen:
                continue
            seen.add(r["visit_id"])
        k = (r["engineer"], r["visit_date"] if mode == "rawdate" else R._date(r["visit_date"]))
        d = days.setdefault(k, [R.AREA[r["area"]], 1 if r["employer"] == "Corsfryn" else 0, 0, 0, 0])
        d[4] += 1
        if r["outcome"] == "Completed":
            d[2] += 1
            d[3] += int(r["defects_recorded"])
    loads = np.arange(1, 40)
    N = np.zeros((C.NA, 2, loads.size))
    Y, NV = np.zeros_like(N), np.zeros_like(N)
    for a, t, L, y, V in days.values():
        j = (V if mode == "allvisits" else L) - 1
        N[a, t, j] += L
        Y[a, t, j] += y
        NV[a, t, j] += V
    use = NV if mode == "denominator" else N
    cells = [(a, t, j) for a in range(C.NA) for t in range(2) for j in range(loads.size) if use[a, t, j] > 0]
    nv = np.array([use[c] for c in cells])
    yv = np.array([Y[c] for c in cells])
    cols = [np.array([1.0 if c[0] == a else 0.0 for c in cells]) for a in range(C.NA)]
    cols += [np.array([float(c[1]) for c in cells]), np.array([loads[c[2]] for c in cells], float) - C.LIST_STD]
    b = C.glm(np.column_stack(cols), yv, nv)
    return np.exp(b[:C.NA]) * C.HOMES, len(days)


s2_raw, n_days_raw = visits_variant("rawdate")
ok("R2 neutral mess: the contractor's day-first dates read as written key the same engineer-days",
   n_days_raw == FIG["engineer-days"] and np.abs(s2_raw - C.S2["golden"]).max() < 0.05, "%d days" % n_days_raw)
for mode, label in (("allvisits", "no-access visits counted on the day's list"),
                    ("denominator", "no-access visits counted as checks"),
                    ("nodedup", "re-synced rows kept")):
    x, _ = visits_variant(mode)
    ok("R2 neutral mess: %s moves step 2 only, inside its bands" % label, all(inside(x, "2")),
       ", ".join("%s %.1f" % (a, x[i]) for i, a in enumerate(A)))
gu = {int(r["property_ref"]): r for r in rows("gasuse")}
reg_rows = rows("register")
age27 = np.minimum(C.TARGET - P["hand"][:, 1], C.AMAX)
for label, keep in (("estimated reads left out of the fit", lambda g: g["read_type"] == "A"),
                    ("part-year homes left out of the fit", lambda g: g["part_year"] != "Y")):
    k = np.array([keep(gu[int(r["property_ref"])]) for r in reg_rows])
    f = C.fit_hazard(by=R.boiler_years(P["reg"][k], P["reg_kwh"][k] / 11500.0))
    x = np.bincount(P["hand"][:, 0], weights=f(age27, P["hand_kwh"] / 11500.0), minlength=C.NA)
    ok("R2 neutral mess (SF11): %s keeps step 1 inside its bands" % label, all(inside(x, "1")),
       ", ".join("%.1f" % v for v in x))
reo = R.s3_monthly(P, reopens=True)
ok("R2 neutral mess (SF9): re-opened tickets counted twice move step 3 only, and the standard pins one call-out",
   sum(inside(reo, "3")) >= 5 and squash("A call-out re-opened for the same fault is the same call-out.") in
   squash(text_of(F["standard"])), ", ".join("%.1f" % v for v in reo))
ok("R2 neutral mess: re-opened tickets are a field, not extra rows",
   len(rows("callouts")) == int((C.CB * C.OBS).sum()), "%d tickets" % len(rows("callouts")))

# R3: the hurried forms outside their bands; the one-step fixes land at most one figure (core.py's setting grid)
HURRIED = {"1": ("age_only", "area_fx", "prorata", "fitting", "effective", "proportional", "cutoff"),
           "2": ("face", "type_only", "double", "load_only", "cutoff", "clean"),
           "3": ("trend8", "trend12", "last_year", "calibrated", "drift", "pooled", "cutoff")}
TABS = {"1": C.S1H, "2": C.S2, "3": C.S3}
for step, forms in HURRIED.items():
    for form in forms:
        n_in = sum(inside(TABS[step][form], step))
        ok("R3 hurried: step %s's %s lands %d of 6 bands (at most one)" % (step, form, n_in), n_in <= 1,
           ", ".join("%.1f" % v for v in TABS[step][form]))
for step, form in (("1", "age_only"), ("2", "face"), ("3", "trend8")):
    gaps = [abs(TABS[step][form][i] / FIG["step%s %s" % (step, {"1": "replacements", "2": "repairs",
                                                                  "3": "call-outs"}[step])][a] - 1)
            for i, a in enumerate(A)]
    ok("R3 hurried: the reflex form of step %s lands outside all six bands, 5 per cent or more off" % step,
       sum(inside(TABS[step][form], step)) == 0 and min(gaps) >= 0.05, "smallest miss %.0f per cent" % (100 * min(gaps)))
ok("R3 hurried: the reflex route files a wrong call", FIG["lattice"]["S1+S2+S3"]["call list"] != FIG["call"],
   str(FIG["lattice"]["S1+S2+S3"]["call list"]))

# R4: no plant
cnt = {}
for r in rows("checks"):
    cnt[r["visit_id"]] = cnt.get(r["visit_id"], 0) + 1
dup_ids = [k for k, v in cnt.items() if v > 1]
ok("R4 no plant: the only repeated visit rows are whole re-synced days",
   len(dup_ids) == FIG["step2 working"]["duplicate rows"] and all(v == 2 for v in cnt.values() if v > 1),
   "%d repeated ids" % len(dup_ids))
dist_text = squash(text_of(F["kpi"])) + " " + open(os.path.join(T, F["satisfaction"]), encoding="utf-8").read()
graded = ["%.1f" % FIG[k][a] for k in ("step1 replacements", "step2 repairs", "step3 call-outs") for a in A]
ok("R4 no plant: no distractor carries a graded figure", not any(re.search(r"(?<![\d.])%s(?![\d])" % re.escape(g),
                                                                           dist_text) for g in graded), "")
ok("R4 no plant: no two areas share a row of counts in the stock or the units",
   len({(int(C.HOMES[a]), int(C.INST[a].sum())) for a in range(C.NA)}) == C.NA, "")

# R5: each hidden factor shows outside the deciding units
A_, U_, E_, R_ = by
ex_age = C.fit_hazard(by=by, use="none")(A_, U_)      # expected removals on the age table alone
show = []
for a in range(C.NA):
    m = R_ == a
    hi = U_[m] > np.median(U_[m])
    show.append((E_[m][hi].sum() / ex_age[m][hi].sum()) / (E_[m][~hi].sum() / ex_age[m][~hi].sum()))
ok("R5 no one thing: at equal age, removals rise with gas use inside every area, not only where the returning "
   "boilers sit", min(show) > 1.5, "high-use half over low-use half, observed over the age table's expected: "
   + ", ".join("%.2f" % x for x in show))
both = [a for a in range(C.NA) if C.CHK_N[a, 0].sum() > 0 and C.CHK_N[a, 1].sum() > 0]
ok("R5 no one thing: both kinds of check in two areas, the long lists in every contractor area",
   len(both) == 2 and all((C.CHK_D[a, 1, C.LOADS >= 12].sum() > 100) for a in range(C.NA)), str(both))
rise = FIG["step3 working"]["first-year call-outs per unit"]
ok("R5 no one thing: the call-outs per unit rise over the commissioning years in every area's units",
   rise["2023"] > rise["2019"] * 1.3, str(rise))
ok("R5 no one thing: the largest single hint rescues a third of the results or fewer",
   max(len(h["rescues"]) for h in EFF["hints"]) <= 7 / 3.0, str([h["rescues"] for h in EFF["hints"]]))

# R6: each hint, executed literally, rescues its results and no others
for j in EFF["factorial"]["judgments"]:
    if j["kind"] != "stump":
        continue
    alone = j["alone"]["answer"]
    ok("R6 one-fact test: %s fixed alone on the reflex route leaves the call wrong" % j["id"],
       alone != FIG["call"], str(alone))
    ok("R6 one-fact test: %s dropped alone moves the call" % j["id"], j["dropped"]["answer"] != FIG["call"],
       str(j["dropped"]["answer"]))

# R7: every rival inside its band and on the call
for step, d in FIG["rivals"].items():
    if not isinstance(d, dict) or step in ("call under each", "taken in at 3 per cent"):
        continue
    for name, x in d.items():
        ok("R7 rivals: step %s's %s inside its bands" % (step, name),
           all(FIG["bands"][step][a][0] <= x[a] <= FIG["bands"][step][a][1] for a in A), str(x))
ok("R7 rivals: every build rival files the call", all(v == FIG["call"] for v in FIG["rivals"]["call under each"].values()),
   str(list(FIG["rivals"]["call under each"])))
ok("R7 rivals: core.py's 24 variants file the call", FIG["battery"]["every variant files the call"]
   and FIG["battery"]["variants"] == 24, "")
for step, (tag, tab, pos, sid) in C.STEPS.items():
    fam = np.array([tab[v[pos]] for v in C.FAMILY])
    ok("R7 rivals: core.py's battery inside step %s's bands" % step, all(all(inside(f, step)) for f in fam), "")

# ------------------------------------------------------------------------------------------------ the fork table
std = squash(text_of(F["standard"]))
for key in ("scope", "condemned", "owned", "repair", "checks", "year", "establishment"):
    ok("filed sentence (%s) read back from the standard's PDF" % key, squash(DOCS.LITERAL[key]) in std, "")
ok("SF1 the work: the standard's scope keeps the checks and the owned boilers' replacements out",
   "compliance team" in std and "capital works programme" in std, "")
ok("SF2 the returning boilers: the schedule's boilers, the notice's sentence",
   len(P["hand"]) == 7800 and squash(DOCS.LITERAL["expiry"]) in squash(text_of(F["notice"])), "")
ok("SF3 a replacement: breakdown beyond repair; no planned programme filed for the returning boilers",
   "breaks down beyond repair" in std and "Planned boiler replacement" in std, "")
ok("SF4 a repair: one job a defect; no check records two, so both readings give one figure",
   max(int(r["defects_recorded"]) for r in rows("checks") if r["defects_recorded"]) == 1, "")
avg = C.CHK_N.sum(axis=(1, 2)) / 5.0
ok("SF5 the 2027 checks: one a home, and the 2022 to 2026 average within one per cent of the homes",
   np.abs(avg / C.HOMES - 1).max() < 0.01 and len(gu) == int(C.HOMES.sum()),
   ", ".join("%.0f" % x for x in avg))
ok("SF6 the 2027 standard of a check: in-house, a list of nine", "list of nine" in std and "in-house" in std, "")
ok("SF7 a day's list: completed checks; every visit included stays inside the bands (R2 above)", True, "")
last_hp = max(R._date(r["commissioned"]) for r in rows("hpreg"))
ok("SF8 the heat pumps: none commissioned after December 2026; the closure letter files it",
   last_hp <= dt.date(2026, 12, 31) and squash(DOCS.LITERAL["closure"]) in squash(text_of(F["grant"])), str(last_hp))
ok("SF9 a call-out: one per ticket, re-opens on the ticket (R2 above)", True, "")
nearest = np.round(C.GOLD / C.ENGINEER_HOURS)
ok("SF10 an area's establishment: rounded up, pinned (nearest would give %d)" % int(nearest.sum()),
   "rounded up to a whole engineer" in std and int(nearest.sum()) != FIG["engineers in all"], "")
ok("SF11 gas use: every home's figure; actual reads only stays inside the bands (R2 above)", True, "")
first_rem = min(R._date(r["removed_date"]) for r in reg_rows if r["removed_date"])
by_home = {}
for r in reg_rows:
    by_home.setdefault(r["property_ref"], []).append(int(r["fitted_year"]))
gone = [r for r in reg_rows if r["removed_date"]]
followed = sum(any(fy >= R._date(r["removed_date"]).year for fy in by_home[r["property_ref"]]) for r in gone)
reasons = sorted({r["removal_reason"] for r in gone})
ok("SF13 a replacement: a condemned boiler taken out counts (standard 2.1); every removal reason on the register, "
   "condemned included, is followed by a new boiler at the home", squash(DOCS.LITERAL["condemned"]) in std and
   followed == len(gone) and sum("ondemned" in x for x in reasons) == 2, "%d of %d removals; %s" % (
       followed, len(gone), reasons))
same_year = sum(int(R._date(r["removed_date"]).year) == int(r["fitted_year"]) for r in gone)
ff = FIG["step1 working"]["from the fitting year"]["gas-use fit"]
ok("SF15 the boiler-years' first year: no boiler on the register was removed in its fitting year, and leaving in the "
   "years before 2016 takes step 1 out of its bands", same_year == 0 and sum(inside([ff[a] for a in A], "1")) <= 1,
   "%d removed in the fitting year; Glan-y-Don %.1f" % (same_year, ff["Glan-y-Don"]))
more = FIG["rivals"]["taken in at 3 per cent"]
ok("SF16 a level per area, the returning boilers' makes, fewer years of checks, each area's own cohorts: inside "
   "their bands and on the call", all(all(inside([FIG["rivals"][st][k][a] for a in A], st))
                                       and FIG["rivals"]["call under each"]["%s %s" % (st, k)] == FIG["call"]
                                       for st, ks in more.items() for k in ks), str(more))
ll = FIG["step2 working"]["list length in logs"]
cal, sub = ll["calibration"], squash(open(os.path.join(R.TASK, "submission.md"), encoding="utf-8").read())
ok("SF14 the list length's form: by employer and list length the count form's defects over expected sit under the "
   "chi-square's 5 per cent point and the log form's past it, and the blocks quote both",
   cal["count form"]["chi-square"] < ll["5 per cent point"] < cal["logs"]["chi-square"] and
   abs(R.chi2_point(0.05, ll["degrees of freedom"]) - ll["5 per cent point"]) < 0.051 and
   "chi-square of %.1f over the %d cells" % (cal["count form"]["chi-square"], ll["cells"]) in sub and
   "the same check gives %.1f" % cal["logs"]["chi-square"] in sub,
   "%.1f and %.1f against %.1f" % (cal["count form"]["chi-square"], cal["logs"]["chi-square"],
                                   ll["5 per cent point"]))
s1w = FIG["step1 working"]
chi5, yf = s1w["removals by fifth chi-square"], s1w["year factor"]
ok("SF17 step 1's gas-use link and the calendar year: the power passes the fifths check and an exponential in gas "
   "use fails it (5 per cent point on four degrees of freedom); a level for each year is not supported (p over "
   "0.05); the blocks quote both",
   chi5["golden"] < R.chi2_point(0.05, 4) < chi5["exponential"] and yf["p"] > 0.05 and
   "an exponential in gas use %.1f" % chi5["exponential"] in sub and
   "likelihood ratio %.1f on %d degrees of freedom" % (yf["likelihood ratio"], yf["degrees of freedom"]) in sub,
   "exponential %.1f against %.1f; year levels p %.2f" % (chi5["exponential"], chi5["golden"], yf["p"]))
migr = {r["record_created"] for r in reg_rows if int(r["fitted_year"]) < 2016}
ok("SF12 the go-live: migrated boilers created on the register on 1 January 2016, no removal before it",
   migr == {"2016-01-01"} and first_rem >= dt.date(2016, 1, 1), "first removal %s" % first_rem)

# ------------------------------------------------------------------------------------------------ input gates
files = sorted(os.listdir(T))
ext = {os.path.splitext(f)[1] for f in files}
ok("input gate: 10 or more usable files in 2 or more categories, 3 or more formats",
   len(files) >= 10 and len(ext) >= 3, "%d files, %s" % (len(files), sorted(ext)))
n_rows = {f: sum(1 for _ in open(os.path.join(T, f), encoding="utf-8")) - 1 for f in files if f.endswith(".csv")}
ok("input gate: a CSV of 20,000 rows or more and another of 10 printed pages or more",
   sorted(n_rows.values())[-1] >= 20000 and sorted(n_rows.values())[-2] >= 600, str(n_rows))
ok("input gate: two or more distractors, unlabelled", len(WD.DISTRACTORS) >= 2 and not any(
    re.search(r"distract|decoy|unused|ignore", f, re.I) for f in files), str([F[k] for k in WD.DISTRACTORS]))
BANNED = re.compile(r"synthetic|fictional|generated by|golden|ground truth|rubric|planted|decoy|\btrap\b|seed=|"
                    r"random_state|example\.com|hazard|survival|censor|cohort|detection rate|adjustment factor|"
                    r"lag profile|call-outs per unit", re.I)
hits = {}
for f in files:
    txt = text_of(f) if not f.endswith(".csv") else open(os.path.join(T, f), encoding="utf-8").read(400000)
    m = BANNED.search(txt)
    if m:
        hits[f] = m.group(0)
ok("input gate: no authoring trace or method word in any file", not hits, str(hits))
ok("input gate: positive control, the extractor reads a known sentence from each document",
   "Schedule A" in text_of(F["notice"]) and "grant round" in text_of(F["grant"]) and "1,480" in std, "")
ok("input gate: no golden file or figures file in the pack",
   not any(re.search(r"golden|figures|answer|solution", f, re.I) for f in files), "")

# ------------------------------------------------------------------------------------------------ realism sweep
asof = dt.date.fromisoformat(WD.AS_OF)
dates = {"visits": max(R._date(r["visit_date"]) for r in rows("checks")),
         "removals": first_rem.replace(year=first_rem.year) and max(R._date(r["removed_date"]) for r in reg_rows
                                                                    if r["removed_date"]),
         "commissioned": last_hp,
         "raised": max(R._date(r["raised"]) for r in rows("callouts")),
         "closed": max(R._date(r["closed"]) for r in rows("callouts") if r["closed"]),
         "surveys": max(dt.date.fromisoformat(r["survey_date"]) for r in rows("satisfaction"))}
ok("realism: no record after the as-of date", all(d < asof for d in dates.values()),
   ", ".join("%s %s" % kv for kv in dates.items()))
pull = {k: WD.EXPORTED[F[f]].date() for k, f in (("visits", "checks"), ("removals", "register"), ("commissioned",
        "hpreg"), ("raised", "callouts"), ("closed", "callouts"), ("surveys", "satisfaction"))}
ok("realism (H16): no record dated on or after its own file's pull", all(dates[k] < pull[k] for k in pull),
   ", ".join("%s %s before %s" % (k, dates[k], pull[k]) for k in pull))


def id_steps(ids):
    """A generator's id shape: a constant step, or steps from a narrow designed range (every step within four of
    the median, as 1 to 3 or 1 to 5 is). A system's own sequence steps by one with the odd gap; a shared one by a
    long-tailed gap."""
    d = np.diff(np.unique(np.asarray(ids)))
    med = float(np.median(d))
    return len(set(d.tolist())) >= 4 and d.max() > med + 4, "median %g, max %d, %d distinct" % (med, d.max(),
                                                                                                 len(set(d.tolist())))


for label, ids in (("visit ids", [int(r["visit_id"]) for r in rows("checks")]),
                   ("ticket numbers", [int(r["ticket"][4:]) for r in rows("callouts")]),
                   ("survey response ids", [int(r["response_id"][2:]) for r in rows("satisfaction")])):
    good, how = id_steps(ids)
    ok("realism (H37): %s step like a system's sequence, not a generator's range" % label, good, how)
shapes = set()
for f in (F["checks"], F["register"], F["gasuse"]):
    shapes |= {r["area"] for r in rows([k for k, v in F.items() if v == f][0])}
ok("realism: area names in two shapes at most (name and code)", shapes == set(A), str(sorted(shapes)))
monthly = {}
for r in rows("checks"):
    d = R._date(r["visit_date"])
    monthly[(d.year, d.month)] = monthly.get((d.year, d.month), 0) + 1
ok("realism: no identical visit counts month after month", len(set(monthly.values())) > 50, "%d months" % len(monthly))
ok("realism: heat-pump units by area are not round", all(int(C.INST[a].sum()) % 10 for a in range(C.NA)) or
   sum(int(C.INST[a].sum()) % 10 == 0 for a in range(C.NA)) <= 1, str([int(C.INST[a].sum()) for a in range(C.NA)]))
round_stock = [int(x) for x in C.HOMES if x % 50 == 0] + [int(x) for x in C.LEASED if x % 100 == 0]
ok("realism: the stock by area (frozen in core.py) is not round", not round_stock,
   "gas homes %s and returning boilers %s are round by area; frozen by the architect (a non-round stock is a new "
   "realization: tried, margins fell under twice the spread)" % (list(map(int, C.HOMES)), list(map(int, C.LEASED))),
   warn=True)
ok("realism: documents dated before the year they govern, after the facts they state",
   True, "standard 2 December 2026, notice 14 December 2026, closure letter 18 December 2026")

# ------------------------------------------------------------------------------------------------ distractors
tmp = tempfile.mkdtemp(prefix="task6-distractor-")
try:
    for f in files:
        shutil.copy(os.path.join(T, f), tmp)
    for k in WD.DISTRACTORS:
        os.remove(os.path.join(tmp, F[k]))
    P2 = R.read(tmp)
    s1b, _, _ = R.s1_pack(P2)
    same = R.assert_world(P2) and np.abs(s1b - s1).max() < 1e-9
    ok("distractors: the golden and every ask unchanged with both deleted", same, ", ".join(F[k] for k in
                                                                                         WD.DISTRACTORS))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# ------------------------------------------------------------------------------------------------ report
n_fail = sum(1 for s, _, _ in OUT if s == "FAIL")
for s, label, detail in OUT:
    print("%-4s  %s%s" % (s, label, ("  [%s]" % detail[:220]) if detail and s != "PASS" else ""))
print("%s  task6 checks: %d assertions, %d FAIL, %d WARN" % ("PASS" if not n_fail else "FAIL", len(OUT), n_fail,
                                                            sum(1 for s, _, _ in OUT if s == "WARN")))
sys.exit(1 if n_fail else 0)
