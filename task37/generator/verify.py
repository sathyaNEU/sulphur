"""The independent verifier: reads only target/ and golden/ (pandas and statsmodels, none of reader.py or core.py's
estimators), recomputes every graded figure and the call, and reads back each shipped format that carries a filed
sentence or a graded figure.

    python3 task37/generator/verify.py
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
import pandas as pd
import statsmodels.api as sm
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TGT = os.path.join(TASK, "target")
GOLD = os.path.join(TASK, "golden")
FIG = json.load(open(os.path.join(HERE, "figures.json")))
G = FIG["graded"]
COURTS = ["Ashby", "Brennock", "Calloway", "Dunmore", "Easterby", "Fallowfield", "Greyhaven"]
CAP = {"M": 250.0, "D": 1000.0, "C": 5000.0, "B": np.inf}
FAILS = []


def ok(name, cond, detail=""):
    print("%s  %-62s %s" % ("PASS" if cond else "FAIL", name, detail))
    if not cond:
        FAILS.append(name)


def parse_time(s):
    s = s.strip()
    if "/" in s:
        return pd.to_datetime(s, format="%m/%d/%Y %I:%M %p")
    return pd.to_datetime(s, format="%Y-%m-%d %H:%M")


def load():
    a = pd.read_csv(os.path.join(TGT, "arraignments_2021_2025.csv"), dtype=str, keep_default_na=False)
    xw = pd.read_csv(os.path.join(TGT, "charge_class_crosswalk.csv"), dtype=str)
    cls = dict(zip(xw["section"], xw["class"]))
    a["cls"] = a["top_charge"].map(lambda v: cls.get(v, v))
    a["when"] = a["arraigned"].map(parse_time)
    jd = pd.read_csv(os.path.join(TGT, "judges.csv"), dtype=str)
    names = {}
    for _, r in jd.iterrows():
        last, first = [x.strip() for x in r["name"].split(",", 1)]
        names[r["name"]] = r["judge_id"]
        names["%s. %s" % (first[0], last.upper())] = r["judge_id"]
    a["jid"] = a["judge"].map(names)
    a["amt"] = a["bail_amount"].str.replace(r"[$,]", "", regex=True).astype(float)
    a["risk"] = pd.to_numeric(a["risk_score"], errors="coerce")
    a["inc"] = np.log(a["weekly_income"].astype(float) / 400.0)
    a["posted"] = (a["status_72h"] == "released").astype(float)
    a["m"] = (a["when"].dt.year - 2019) * 12 + a["when"].dt.month - 1
    return a


def step1(a):
    d = a[a["risk"].notna()].copy()
    d["la"] = np.log(d["amt"]) - np.log(1000.0)
    dums = pd.get_dummies(d[["cls", "court"]], drop_first=False, dtype=float)
    dums = dums.drop(columns=["cls_M", "court_Ashby"])
    base = pd.concat([pd.Series(1.0, index=d.index, name="const"), dums], axis=1)
    # the judge's level: log amount net of class, risk and court, from the judge's other defendants
    Xz = pd.concat([base, (d["risk"] - 3.0).rename("risk")], axis=1)
    res = sm.OLS(np.log(d["amt"]), Xz).fit().resid
    s = res.groupby(d["jid"]).transform("sum")
    n = res.groupby(d["jid"]).transform("count")
    d["z"] = (s - res) / (n - 1)
    X = pd.concat([base, d["inc"].rename("inc"), (d["risk"] - 3.0).rename("risk")], axis=1)
    fs = sm.OLS(d["la"], pd.concat([X, d["z"]], axis=1)).fit()
    d["v"] = d["la"] - fs.fittedvalues
    lg = sm.Logit(d["posted"], pd.concat([X, d["la"], d["v"]], axis=1)).fit(disp=0, method="newton", tol=1e-12,
                                                                              maxiter=100)
    b = lg.params
    pool = d[d["when"] >= pd.Timestamp("2025-07-01")]
    cap = pool["cls"].map(CAP)
    la1 = np.log(np.minimum(pool["amt"], cap)) - np.log(1000.0)
    Xp = X.loc[pool.index]
    e0 = Xp @ b[X.columns] + b["la"] * pool["la"] + b["v"] * pool["v"]
    e1 = Xp @ b[X.columns] + b["la"] * la1 + b["v"] * pool["v"]
    dp = 1 / (1 + np.exp(-e1)) - 1 / (1 + np.exp(-e0))
    held = (1.0 - pool["posted"] - dp).groupby(pool["court"]).mean()
    return {c: 100.0 * held[c] for c in COURTS}, -b["la"]


def queue():
    q = pd.read_csv(os.path.join(TGT, "caseload_statistics_2019_2025.csv"))
    out = {}
    for c in COURTS:
        x = q[q["court"] == c].sort_values("month").reset_index(drop=True)
        start = np.concatenate([[x["pending_end_of_month"][0] - x["criminal_filings"][0] + x["dispositions"][0]],
                                x["pending_end_of_month"].values[:-1]])
        out[c] = {"P": start, "F": x["criminal_filings"].values.astype(float), "D": x["dispositions"].values.astype(
            float), "J": x["judges_sitting"].values.astype(float), "Pend": float(x["pending_end_of_month"].values[-1]),
                  "Pe": x["pending_end_of_month"].values.astype(float)}
    return out


def fit_queue(q):
    best = None
    for w0 in np.arange(0.60, 1.21, 0.01):
        tot, kaps = 0.0, {}
        for c in COURTS:
            P, D, J = q[c]["P"][36:84], q[c]["D"][36:84], q[c]["J"][36:84]
            errs = [(np.sum((D - np.minimum(k * J, P / w0)) ** 2), k) for k in np.arange(45.0, 80.01, 0.25)]
            e, k = min(errs)
            tot += e
            kaps[c] = k
        if best is None or tot < best[0]:
            best = (tot, w0, kaps)
    return best[2], best[1]


def step2(a, q):
    j = pd.read_csv(os.path.join(TGT, "jail_releases_2021_2025.csv"), dtype=str, keep_default_na=False)
    mm = j["case_ref"].str.extract(r"([A-Z]{3})(\d{2})-(\d+)$")
    j["case"] = "20" + mm[1] + "-CR-" + mm[0] + "-" + mm[2].astype(int).map("{:05d}".format)
    j["rel"] = pd.to_datetime(j["released_at"].replace("", np.nan), format="%m/%d/%Y %H:%M")
    g = j.groupby("case").agg(rel=("rel", "max"), open=("rel", lambda s: s.isna().any()))
    h = a[a["posted"] == 0].join(g, on="case_number")
    end = h["rel"].where(~h["open"], pd.Timestamp("2026-01-09"))
    h["days"] = (end - h["when"]).dt.total_seconds() / 86400.0
    kap, w0 = fit_queue(q)
    rows = []
    for c in COURTS:
        for m in range(24, 78):
            x = h[(h["court"] == c) & (h["m"] == m)]
            if len(x) < 5:
                continue
            rows.append((q[c]["P"][m] / (kap[c] * q[c]["J"][m]), x["days"].mean(), len(x),
                         q[c]["Pe"][m] / q[c]["D"][m], COURTS.index(c), m))
    r = np.array(rows)
    wls = sm.WLS(r[:, 1], sm.add_constant(r[:, 0]), weights=r[:, 2]).fit()
    pdw = sm.WLS(r[:, 1], sm.add_constant(r[:, 3]), weights=r[:, 2]).fit()
    order = {"Calloway": (6, 6), "Fallowfield": (5, 6), "Brennock": (4, 4)}
    out, pd27 = {}, {}
    for c in COURTS:
        PD = []
        J0 = q[c]["J"][-1]
        P = q[c]["Pend"]
        Fm = q[c]["F"][72:84].mean()
        Qs = []
        for k in range(24):
            J = order.get(c, (J0, J0))[0] if k < 12 else order.get(c, (J0, J0))[1]
            if c == "Fallowfield":
                J = 5 if k < 6 else 6
            Qs.append(P / (kap[c] * J))
            D = min(kap[c] * J, P / w0)
            P = max(P + Fm - D, 0.0)
            PD.append(P / D)
        out[c] = float(wls.params[0] + wls.params[1] * np.mean(Qs[12:]))
        pd27[c] = float(pdw.params[0] + pdw.params[1] * np.mean(PD[12:]))
    k = (r[:, 4] == COURTS.index("Dunmore")) & (r[:, 5] >= 72)
    back = {"recorded": float(np.average(r[k, 1], weights=r[k, 2])),
            "line": float(np.average(wls.params[0] + wls.params[1] * r[k, 0], weights=r[k, 2])),
            "pending over dispositions": float(np.average(pdw.params[0] + pdw.params[1] * r[k, 3], weights=r[k, 2]))}
    return out, pd27, back


def step3():
    wb = load_workbook(os.path.join(TGT, "pretrial_monthly_report_2019_2025.xlsx"), read_only=True)
    recs = []
    for ws in wb.worksheets:
        for row in ws.iter_rows(min_row=5, values_only=True):
            if row and row[0]:
                mon, y = str(row[0]).rsplit(" ", 1)
                recs.append((int(y), pd.Timestamp(mon + " 1 2000").month, row[1], float(row[2])))
    df = pd.DataFrame(recs, columns=["y", "mo", "court", "n"])
    out = {}
    for c in COURTS:
        x = df[df["court"] == c]
        base = x[(x["y"] >= 2021) & (x["y"] <= 2024)].copy()
        base["r"] = base["n"] / base.groupby("y")["n"].transform("mean")
        f = base.groupby("mo")["r"].mean()
        h2 = x[(x["y"] == 2025) & (x["mo"] >= 7)]["n"].sum()
        out[c] = float(h2 / f.loc[7:12].sum() * f.sum())
    return out


def pdf(name):
    t = subprocess.run(["pdftotext", "-layout", os.path.join(TGT, name), "-"], capture_output=True, text=True).stdout
    return re.sub(r"\s+", " ", t)


def main():
    a = load()
    s, g = step1(a)
    q = queue()
    d, pd27, back = step2(a, q)
    n = step3()
    beds = {c: n[c] * s[c] / 100.0 * d[c] / 365.0 for c in COURTS}
    for c in ("Ashby", "Dunmore", "Brennock", "Greyhaven"):
        v = G["held_" + c.lower()]
        ok("held_%s recomputed" % c.lower(), abs(s[c] - v["golden"]) < 0.01, "%.3f against %.2f" % (s[c], v["golden"]))
    for c in ("Calloway", "Dunmore", "Brennock", "Ashby"):
        v = G["days_" + c.lower()]
        ok("days_%s recomputed" % c.lower(), abs(d[c] - v["golden"]) < 0.01, "%.3f against %.2f" % (d[c], v["golden"]))
    for c in ("Ashby", "Calloway", "Dunmore", "Brennock"):
        v = G["arr_" + c.lower()]
        ok("arr_%s recomputed" % c.lower(), abs(n[c] - v["golden"]) < 0.5, "%.2f against %d" % (n[c], v["golden"]))
    ok("the posting response recomputed", abs(g - FIG["posting response"]["golden"]) < 0.001, "%.4f" % g)
    call = [c for c in COURTS if beds[c] >= 20.0]
    ok("the call recomputed", call == FIG["call"], ", ".join(call))
    ok("beds recomputed for every court", all(abs(beds[c] - FIG["courts"][c]["beds"]) < 0.02 for c in COURTS))
    PDK = FIG["step 2 refuted"]["pending over dispositions, closing pending"]
    ok("the closing-pending-over-dispositions route recomputed (Dunmore)", abs(pd27["Dunmore"] - PDK["2027"]["Dunmore"])
       < 0.01, "%.3f against %.2f" % (pd27["Dunmore"], PDK["2027"]["Dunmore"]))
    bk = FIG["back-check"]
    ok("the back-check on Dunmore's January to June 2025 cohorts recomputed",
       abs(back["recorded"] - bk["recorded"]["Dunmore"]) < 0.01 and abs(back["line"] - bk["golden"]["Dunmore"]) < 0.01
       and abs(back["pending over dispositions"] - PDK["2025 fit"]["Dunmore"]) < 0.01,
       "recorded %.2f, line %.2f, pending over dispositions %.2f" % (back["recorded"], back["line"],
                                                                     back["pending over dispositions"]))
    plan = pdf("pretrial_plan_2027.pdf")
    ok("the plan's siting rule reads back from the PDF", "20 or more of its jail beds on an average day in 2027" in plan)
    ok("the schedule's cap rule reads back from the PDF",
       "bail is set at the cap" in pdf("bail_schedule_2027.pdf"))
    gc = pd.read_csv(os.path.join(GOLD, "pretrial_unit_beds_2027.csv"))
    ok("the golden CSV's beds read back", all(abs(gc.set_index("court").loc[c, "held_beds_avg_day_2027"] -
                                                  FIG["courts"][c]["beds"]) < 0.006 for c in COURTS))
    wb = load_workbook(os.path.join(GOLD, "pretrial_units_2027.xlsx"), read_only=True)
    ok("the golden workbook's first sheet reads back", "Ashby, Brennock, Fallowfield and Greyhaven" in
       str(wb.worksheets[0]["A1"].value))
    print("\nverify: %d FAIL" % len(FAILS))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
