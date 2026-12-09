"""The independent verifier: reads only the bundle (target/, golden/, prompt.txt) on its own code path (pandas and a
statsmodels Poisson fit, nothing from core.py, reader.py or results.py), recomputes every graded figure and the call,
and reads back each shipped format that carries a filed sentence or a graded figure.

    python3 task36/generator/verify.py
"""
import csv
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
import pandas as pd
import statsmodels.api as sm
from openpyxl import load_workbook
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TGT = os.path.join(TASK, "target")
GOLD = os.path.join(TASK, "golden")
FIG = json.load(open(os.path.join(HERE, "figures.json")))
FAILS = []


def ok(name, cond, detail=""):
    print("%s  %-60s %s" % ("PASS" if cond else "FAIL", name, detail))
    if not cond:
        FAILS.append(name)


def mi(s):
    s = pd.Series(s).astype(str)
    iso = s.str.match(r"^\d{4}-\d{2}-\d{2}$")
    d = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    d[iso] = pd.to_datetime(s[iso], format="%Y-%m-%d")
    d[~iso] = pd.to_datetime(s[~iso], format="%d-%b-%Y")
    return (d.dt.year - 1950) * 12 + d.dt.month - 1


def main():
    VS, EXT, END, REG = (2021 - 1950) * 12 + 3, (2025 - 1950) * 12, (2030 - 1950) * 12, (2010 - 1950) * 12
    P = pd.read_csv(os.path.join(TGT, "properties.csv"), dtype=str)
    P["flat"] = P["dwelling_type"].str.match(r"^(Flat|Maisonette)")
    est = dict(zip(P.property_ref, P.estate))
    flat = dict(zip(P.property_ref, P.flat))
    estates = list(dict.fromkeys(P.estate))
    T = pd.read_csv(os.path.join(TGT, "tenancy_register.csv"), dtype=str, keep_default_na=False)
    T["s"] = np.where(T.start_date == "", 0, mi(T.start_date.replace("", "1950-01-01")))
    T["e"] = np.where(T.end_date == "", -1, mi(T.end_date.replace("", "2099-01-01")))
    T = T.sort_values(["property_ref", "s", "start_date"]).reset_index(drop=True)
    nxt_how = T.groupby("property_ref").how_began.shift(-1).fillna("")
    nxt_start = T.groupby("property_ref").start_date.shift(-1).fillna("")
    r = T.end_reason.str.strip().str.lower()
    T["passon"] = (T.e >= 0) & (r.str.startswith("succ") | r.str.startswith("mut") | (r == "mx") |
                                (nxt_how.isin(["Succession", "Mutual exchange"]) & (nxt_start == T.end_date)))
    T["void"] = (T.e >= 0) & ~T.passon
    run = T[T.e < 0].set_index("property_ref")
    voided = set(T.loc[T.void & (T.e >= VS), "property_ref"])
    pool = [p for p in P.property_ref if p in run.index and p not in voided]
    ok("V1 homes not fallen empty since 1 April 2021", len(pool) == FIG["pool total"], "%d" % len(pool))
    # certificates and works
    Cc = pd.read_csv(os.path.join(TGT, "epc_certificates.csv"), dtype=str)
    Cc = Cc[~Cc.lodgement_status.str.startswith("superseded")].copy()
    Cc["m"] = mi(Cc.inspection_date)
    Cc["x"] = Cc.current_energy_efficiency.astype(float)
    Cc = Cc.sort_values(["property_ref", "inspection_date"])
    wb = load_workbook(os.path.join(TGT, "improvement_table.xlsx"), read_only=True)
    tab = {str(a).strip(): (float(b), float(c)) for a, b, c, *_ in wb["Typical improvement"].iter_rows(
        min_row=5, values_only=True) if a}
    Wk = pd.read_csv(os.path.join(TGT, "works_log.csv"), dtype=str, keep_default_na=False)
    Wk["m"] = mi(Wk.completed)

    def key(row):
        if row.measure.startswith("Gas boiler"):
            return "Gas boiler replacing a %s boiler" % row.boiler_replaced.lower()
        return row.measure
    Wk["pts"] = [tab[key(rw)][1 if flat[rw.property_ref] else 0] for rw in Wk.itertuples()]
    wk_by = {p: g for p, g in Wk.groupby("property_ref")}
    vm_by = {p: set(g.e) for p, g in T[T.void & (T.e >= VS)].groupby("property_ref")}
    d = []
    for p, g in Cc.groupby("property_ref"):
        ms, xs = g.m.to_numpy(), g.x.to_numpy()
        wm = wk_by[p].m.to_numpy() if p in wk_by else np.array([])
        for a in range(len(ms) - 1):
            if ((wm > ms[a]) & (wm <= ms[a + 1])).any():
                continue
            if any(ms[a] <= v < ms[a + 1] for v in vm_by.get(p, ())):
                continue
            d.append(xs[a + 1] - xs[a])
    d = np.array(d)
    s2 = float(np.mean(d ** 2) / 2.0)
    ok("V2 reading variance from clean pairs", abs(s2 - FIG["error variance"]["golden"]) < 0.005,
       "%.3f from %d pairs" % (s2, len(d)))
    last = Cc.groupby("property_ref").tail(1).set_index("property_ref")
    since = {}
    for p in pool:
        lm = last.m.get(p, None)
        since[p] = float(wk_by[p].loc[wk_by[p].m > lm, "pts"].sum()) if (lm is not None and p in wk_by) else 0.0
    # step 1
    pm, pv = {}, {}
    for (e, f), grp in P[P.property_ref.isin(pool)].groupby(["estate", "flat"]):
        refs = list(grp.property_ref)
        xs = np.array([last.x[p] for p in refs if p in last.index])
        m_, v_ = xs.mean(), xs.var(ddof=1)
        t2 = max(v_ - s2, 0.25)
        lam = t2 / (t2 + s2)
        for p in refs:
            if p in last.index:
                pm[p], pv[p] = m_ + lam * (last.x[p] - m_), lam * s2
            else:
                pm[p], pv[p] = m_, t2
    below = {e: 100 * np.mean([norm.cdf((68.5 - pm[p]) / math.sqrt(pv[p])) for p in pool if est[p] == e])
             for e in estates}
    for e, k in (("Linnet Rise", "below_linnet"), ("Ferrier Fields", "below_ferrier")):
        ok("V3 step 1 %s" % e, abs(below[e] - FIG["graded"][k]["golden"]) < 0.01, "%.2f" % below[e])
    # step 2: person-months 2010 to 2024 by whole years of tenancy and of age reached
    X = T[(T.e < 0) | (T.e >= REG + 1)].copy()
    X["by"] = X.lead_tenant_birth_year.astype(int)
    X["bm"] = (X.by - 1950) * 12 + 6
    X["en"] = np.where(X.e < 0, EXT, X.e)
    X["fl"] = X.property_ref.map(flat).astype(int)
    rows = []
    for k in range(REG, EXT):
        a = X[(X.s < k) & (k <= X.en)]
        rows.append(pd.DataFrame({"dur": np.minimum((k - a.s) // 12, 59), "age": np.clip((k - a.bm) // 12, 0, 104),
                                  "fl": a.fl, "ev": (a.void & (a.en == k)).astype(int)}))
    pmn = pd.concat(rows)
    dur_e = [0, 1, 2, 3, 10, 20]
    age_e = [0, 25, 35, 50, 65, 75, 80, 85, 90]
    pmn["db"] = np.searchsorted(dur_e, pmn.dur, side="right") - 1
    pmn["ab"] = np.searchsorted(age_e, pmn.age, side="right") - 1
    cell = pmn.groupby(["db", "ab", "fl"]).agg(expo=("ev", "size"), ev=("ev", "sum")).reset_index()
    cell["expo"] = cell.expo / 12.0
    Xd = pd.get_dummies(cell[["db", "ab"]].astype(str), drop_first=True).astype(float)
    Xd["fl"] = cell.fl.astype(float)
    Xd = sm.add_constant(Xd)
    fit = sm.GLM(cell.ev, Xd, family=sm.families.Poisson(), offset=np.log(cell.expo)).fit()
    b = fit.params

    def rate(db, ab, fl):
        v = b["const"] + b.get("db_%d" % db, 0.0) + b.get("ab_%d" % ab, 0.0) + b["fl"] * fl
        return math.exp(v)
    rt = {(i, j, f): rate(i, j, f) for i in range(len(dur_e)) for j in range(len(age_e)) for f in (0, 1)}
    surv = {}
    for p in pool:
        s0, bm, f = int(run.s[p]), (int(run.lead_tenant_birth_year[p]) - 1950) * 12 + 6, int(flat[p])
        cum = 0.0
        for k in range(EXT, END):
            i = int(np.searchsorted(dur_e, (k - s0) / 12.0, side="right") - 1)
            j = int(np.searchsorted(age_e, (k - bm) / 12.0, side="right") - 1)
            cum += rt[(i, j, f)] / 12.0
        surv[p] = math.exp(-cum)
    fall = {e: 100 * (1 - np.mean([surv[p] for p in pool if est[p] == e])) for e in estates}
    for e, k in (("Calder Mount", "empty_calder"), ("Hobart Green", "empty_hobart")):
        ok("V4 step 2 %s" % e, abs(fall[e] - FIG["graded"][k]["golden"]) < 0.01, "%.2f" % fall[e])
    works = {e: np.mean([since[p] for p in pool if est[p] == e]) for e in estates}
    for e, k in (("Ravel Court", "works_ravel"), ("Mossgate", "works_mossgate")):
        ok("V5 step 3 %s" % e, abs(works[e] - FIG["graded"][k]["golden"]) < 0.005, "%.2f" % works[e])
    homes = P.estate.value_counts()
    N = {e: 100 * sum(norm.cdf((68.5 - (pm[p] + since[p])) / math.sqrt(pv[p])) * surv[p] for p in pool
                      if est[p] == e) / homes[e] for e in estates}
    call = [e for e in estates if N[e] >= 20.0]
    ok("V6 the share still below band C on 1 January 2030, every estate",
       all(abs(N[e] - FIG["estates"][e]["still below 2030 pct"]) < 0.01 for e in estates),
       ", ".join("%s %.2f" % (e, N[e]) for e in estates))
    ok("V7 the call", sorted(call) == sorted(FIG["call"]), ", ".join(call))
    # read back the formats that carry a filed sentence or a graded figure
    st = re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-layout", os.path.join(TGT, "asset_strategy_2025.pdf"),
                                              "-"], capture_output=True, text=True).stdout)
    pins = ["Since 1 April 2021 every home that falls empty is brought up to at least band C",
            "A succession or a mutual exchange passes the home straight to the next tenant",
            "one home in five or more would still be below band C on 1 January 2030",
            "the one the programme's full SAP assessment would give it", "Band C is a SAP rating of 69 to 80"]
    ok("V8 the strategy's filed sentences read back from the PDF", all(p in st for p in pins))
    with open(os.path.join(GOLD, "estate_retrofit_need_2030.csv")) as f:
        g = {r_["estate"]: r_ for r_ in csv.DictReader(f)}
    ok("V9 the golden CSV agrees with this recomputation",
       all(abs(float(g[e]["all_homes_still_below_band_c_2030_pct"]) - N[e]) < 0.006 for e in estates))
    gw = load_workbook(os.path.join(GOLD, "retrofit_programme_2025_2029.xlsx"), read_only=True)
    t1 = [r_ for r_ in gw.worksheets[0].iter_rows(values_only=True)]
    vals = {r_[0]: r_[2] for r_ in t1[5:] if r_ and r_[0] in estates}
    ok("V10 the golden workbook's first sheet agrees",
       all(abs(vals[e] - N[e]) < 0.006 for e in estates) and str(t1[0][0]).endswith(
           " and ".join([", ".join(FIG["call"][:-1]), FIG["call"][-1]])))
    print("%s  task36 verify: %d FAIL" % ("PASS" if not FAILS else "FAIL", len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
