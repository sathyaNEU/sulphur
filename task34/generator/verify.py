"""The independent verifier: reads only target/ (and the goldens and blocks it checks), recomputes every graded figure
on its own code path (no import of core.py, reader.py or results.py), and compares with generator/figures.json.

  step 1  the 2027 share by EM on the 2026 pattern counts, class trigger rates from 2016-2025, triggers freed in turn
          while twice the likelihood gain clears the information criterion (2 ln N on the December 2026 loans),
          written here from the panel's rows
  step 2  the smoothing share from the national appraisal and transaction levels (pooled office, retail, industrial;
          farmland from 2012), the regional index unsmoothed, each loan's market value, the balance-weighted loss
  step 3  the one-factor model fitted to the annual counts by maximum likelihood on a dense grid of the factor
  combine the return per book and the pick

    python3 task34/generator/verify.py
"""
import csv
import datetime as dt
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
from openpyxl import load_workbook
from scipy.optimize import minimize
from scipy.special import gammaln
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TGT = os.path.join(TASK, "target")
GOLD = os.path.join(TASK, "golden")
FIG = json.load(open(os.path.join(HERE, "figures.json")))
CODE = {"Residential mortgages": "RES", "Personal loans": "PER", "Personal": "PER", "Commercial real estate": "CRE",
        "Agriculture": "AGR", "Vehicle and equipment": "VEH", "Auto": "VEH"}
NAMES = {"RES": "Residential mortgages", "PER": "Personal loans", "CRE": "Commercial real estate",
         "AGR": "Agriculture", "VEH": "Vehicle and equipment"}
FLAGS = ("dishonoured_payment_90d", "linked_account_over_limit", "bureau_delinquent_elsewhere", "deferral_request_90d")
PAT = np.array([[(j >> k) & 1 for k in range(4)] for j in range(16)], float)
FAILS = []


def ok(name, cond, detail=""):
    print("%s  %-64s %s" % ("PASS" if cond else "FAIL", name, detail))
    if not cond:
        FAILS.append(name)


def read(name, folder=TGT):
    with open(os.path.join(folder, name), newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


# ------------------------------------------------------------------------------------------------------ step 1
def counts():
    hist = {b: [np.zeros(16), np.zeros(16)] for b in ("PER", "VEH")}
    now = {b: np.zeros(16) for b in ("PER", "VEH")}
    for r in read("trigger_panel_2016_2026.csv"):
        if r["record_status"] != "ACTIVE":
            continue
        d = dt.date.fromisoformat(r["snapshot_date"])
        year = d.year - (d.month == 1)
        b = CODE[r["product"]]
        j = sum(int(r[f]) << k for k, f in enumerate(FLAGS))
        if year == 2026:
            now[b][j] += 1
        else:
            hist[b][0 if r["default_within_12m"] == "Y" else 1][j] += 1
    return hist, now


def em(cd, cn, c26, free):
    qd = (PAT * cd[:, None]).sum(0) / cd.sum()
    qn = (PAT * cn[:, None]).sum(0) / cn.sum()
    rd, rn = qd.copy(), qn.copy()
    held = [j for j in range(4) if j not in free]

    def dens(q, r):
        out = np.ones(16)
        for j in range(4):
            p = r[j] if j in free else q[j]
            out *= np.where(PAT[:, j] > 0, p, 1 - p)
        return out
    pi = 0.05
    for it in range(20000):
        fD, fN = dens(qd, rd), dens(qn, rn)
        post = pi * fD / (pi * fD + (1 - pi) * fN)
        new = float((c26 * post).sum() / c26.sum())
        for j in free:
            rd[j] = float((c26 * post * PAT[:, j]).sum() / (c26 * post).sum())
            rn[j] = float((c26 * (1 - post) * PAT[:, j]).sum() / (c26 * (1 - post)).sum())
        if it > 50 and abs(new - pi) < 1e-14:
            pi = new
            break
        pi = new
    fD, fN = dens(qd, rd), dens(qn, rn)
    del held
    return pi, float((c26 * np.log(pi * fD + (1 - pi) * fN)).sum())


def step1():
    hist, now = counts()
    out = {}
    for b in ("PER", "VEH"):
        cd, cn = hist[b]
        crit = 2 * math.log(now[b].sum())
        free, ll = [], em(cd, cn, now[b], [])[1]
        while len(free) < 2:
            best = max((2 * (em(cd, cn, now[b], free + [j])[1] - ll), j) for j in range(4) if j not in free)
            if best[0] <= crit:
                break
            free.append(best[1])
            ll = em(cd, cn, now[b], free)[1]
        out[b] = em(cd, cn, now[b], free)[0]
        out[b + " freed"] = [FLAGS[j] for j in free]
    return out


# ------------------------------------------------------------------------------------------------------ step 2
def qindex(d):
    return (d.year - 2006) * 4 + (d.month - 1) // 3


def series():
    reg = {}
    for r in read("regional_appraisal_indices_2006_2026.csv"):
        y, q = r["quarter"].split("Q")
        reg.setdefault(r["property_type"], {})[(int(y) - 2006) * 4 + int(q) - 1] = math.log(float(r["index_value"]))
    nat, rel = {}, {}
    for r in read("national_property_indices_2006_2026.csv"):
        key = (r["sector"].split(" ")[0], r["basis"], qindex(dt.date.fromisoformat(r["period_end"])))
        if key in rel and rel[key] > r["release_date"]:
            continue
        rel[key] = r["release_date"]
        nat.setdefault(key[:2], {})[key[2]] = math.log(float(r["index_value"]))
    return reg, nat


def smoothing(nat, sectors, start):
    num = den = 0.0
    for sct in sectors:
        a = nat[(sct, "Appraisal-based")]
        t = nat[(sct, "Sale-price" if sct == "Farmland" else "Transaction-based")]
        qs = sorted(k for k in a if k >= start)
        for q0, q1 in zip(qs[:-1], qs[1:]):
            assert q1 == q0 + 1
            dv, gap = a[q1] - a[q0], t[q1] - a[q0]
            num += dv * gap
            den += gap * gap
    return num / den


def unsmooth(v, a):
    qs = sorted(v)
    x = {qs[0]: v[qs[0]]}
    for q0, q1 in zip(qs[:-1], qs[1:]):
        x[q1] = (v[q1] - (1 - a) * v[q0]) / a
    return x


def parse(s):
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    return dt.date.fromisoformat(s)


def step2():
    reg, nat = series()
    a_c = smoothing(nat, ("Office", "Retail", "Industrial"), 0)
    a_f = smoothing(nat, ("Farmland",), 24)
    x = {k: unsmooth(v, a_f if k == "Farmland" else a_c) for k, v in reg.items()}
    T = 83
    sev = {}
    for b, cost in (("CRE", 0.06), ("AGR", 0.05)):
        short = bal = 0.0
        for r in read("collateral_tape_2026-12-31.csv"):
            if CODE[r["book"]] != b:
                continue
            k = r["property_type"]
            s = qindex(parse(r["appraisal_date"]))
            mv = float(r["appraised_value_cad"]) * math.exp(x[k][T] - x[k][s])
            B = float(r["balance_cad"])
            short += max(0.0, B - (1 - cost) * mv)
            bal += B
        sev[b] = short / bal + 0.06
    office = math.exp(x["Office"][T] - x["Office"][(2022 - 2006) * 4 + 3]) - 1
    return sev, office, a_c, a_f


# ------------------------------------------------------------------------------------------------------ step 3
Z = np.linspace(-9, 9, 3601)
WZ = norm.pdf(Z) * (Z[1] - Z[0])


def loglik(theta, n, d):
    alpha, sig = theta
    if sig <= 1e-4:
        return 1e12
    p = np.clip(norm.cdf(alpha + sig * Z), 1e-300, 1 - 1e-16)
    lc = gammaln(n + 1) - gammaln(d + 1) - gammaln(n - d + 1)
    ll = lc[:, None] + d[:, None] * np.log(p)[None, :] + (n - d)[:, None] * np.log1p(-p)[None, :]
    m = ll.max(1, keepdims=True)
    return -float((m[:, 0] + np.log((np.exp(ll - m) * WZ[None, :]).sum(1))).sum())


def corr(n, d):
    p = d.sum() / n.sum()
    best = None
    for s0 in (0.1, 0.2, 0.35):
        r = minimize(loglik, [norm.ppf(p) * math.sqrt(1 + s0 * s0), s0], args=(n, d), method="Nelder-Mead",
                     options={"xatol": 1e-9, "fatol": 1e-11, "maxiter": 6000})
        if best is None or r.fun < best.fun:
            best = r
    s = best.x[1]
    return s * s / (1 + s * s)


def step3():
    acc = {}
    for r in read("default_record_1990_2026.csv"):
        if r["row_type"] != "Annual":
            continue
        acc.setdefault(CODE[r["book"]], {})[int(r["year"])] = (int(r["loans_performing_1_jan"]), int(r["defaults_in_year"]))
    out = {}
    for b, v in acc.items():
        ys = sorted(v)
        n = np.array([v[y][0] for y in ys], float)
        d = np.array([v[y][1] for y in ys], float)
        out[b] = (corr(n, d), d.sum() / n.sum())
    return out


# ------------------------------------------------------------------------------------------------------ combine
def sheet_rows(ws, start=5):
    for row in ws.iter_rows(min_row=start, values_only=True):
        if row[0] is None:
            break
        yield row


def main():
    s1 = step1()
    sev, office, a_c, a_f = step2()
    s3 = step3()
    ok("V1 Personal loans 2027 rate", abs(100 * s1["PER"] - float(FIG["F1"])) < 0.006, "%.3f" % (100 * s1["PER"]))
    ok("V2 Vehicle and equipment 2027 rate", abs(100 * s1["VEH"] - float(FIG["F2"])) < 0.006, "%.3f" % (100 * s1["VEH"]))
    ok("V2b the triggers freed by the criterion", len(s1["PER freed"]) == len(FIG["freed triggers"]["PER"]) and
       len(s1["VEH freed"]) == len(FIG["freed triggers"]["VEH"]), "PER %s; VEH %s" % (s1["PER freed"], s1["VEH freed"]))
    ok("V3 commercial severity", abs(100 * sev["CRE"] - float(FIG["F3"])) < 0.006, "%.3f (a %.4f, farm %.4f)" % (
        100 * sev["CRE"], a_c, a_f))
    ok("V4 local office move", abs(100 * office - float(FIG["F4"])) < 0.06, "%.2f" % (100 * office))
    ok("V5 agriculture asset correlation", abs(100 * s3["AGR"][0] - float(FIG["F5"])) < 0.02, "%.3f" % (100 * s3["AGR"][0]))
    ok("V6 commercial asset correlation", abs(100 * s3["CRE"][0] - float(FIG["F6"])) < 0.02, "%.3f" % (100 * s3["CRE"][0]))
    wb = load_workbook(os.path.join(TGT, "book_parameters_2027.xlsx"), read_only=True, data_only=True)
    lgd = {r[0]: r[2] / 100 for r in sheet_rows(wb["Loss given default"]) if r[2] is not None}
    pd27 = {r[0]: r[2] / 100 for r in sheet_rows(wb["Risk-rating 2027"])}
    wb2 = load_workbook(os.path.join(TGT, "budget_2027_net_margins.xlsx"), read_only=True, data_only=True)
    margin = {r[0]: r[6] / 100 for r in sheet_rows(wb2["Net margin 2027"])}
    pd27.update({b: s1[b] for b in ("PER", "VEH")})
    lgd.update(sev)
    z = norm.ppf(0.999)
    ret = {}
    for b in NAMES:
        rho, p = s3[b]
        u = norm.cdf((norm.ppf(p) + math.sqrt(rho) * z) / math.sqrt(1 - rho)) - p
        ret[b] = (margin[b] - pd27[b] * lgd[b]) / (lgd[b] * u)
    pick = max(ret, key=lambda b: ret[b])
    ok("V7 each book's return", all(abs(ret[b] - float(FIG["returns"][NAMES[b]])) < 0.002 for b in NAMES),
       ", ".join("%s %.3f" % (b, ret[b]) for b in NAMES))
    ok("V8 the pick", NAMES[pick] == FIG["call"], NAMES[pick])
    # the goldens and the blocks read back
    gc = read("book_raroc_2027.csv", GOLD)
    ok("V9 golden CSV: one row per book, the pick flagged once",
       len(gc) == 5 and [r["book"] for r in gc if r["receives_allowance"] == "Y"] == [FIG["call"]])
    ok("V10 golden CSV figures are figures.json's",
       all(r["return_on_credit_capital"] == FIG["returns"][r["book"]] for r in gc) and
       next(r for r in gc if r["book_code"] == "PER")["default_rate_2027_pct"] == FIG["F1"])
    wbg = load_workbook(os.path.join(GOLD, "growth_allowance_2027.xlsx"), read_only=True, data_only=True)
    txt = " ".join(str(c) for ws in wbg.worksheets for row in ws.iter_rows(values_only=True) for c in row if c is not None)
    ok("V11 golden workbook carries F1 to F6", all(("%g" % float(FIG[k])) in txt for k in ("F1", "F2", "F3", "F4", "F5", "F6")))
    fw = re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-layout", os.path.join(TGT, "growth_framework_2027.pdf"), "-"],
                                           capture_output=True, text=True).stdout)
    ok("V12 the framework carries the rule (positive control) and the estimation standard",
       "per dollar of the credit capital they need" in fw and
       "as tight as the credit union's own records can honestly support" in fw)
    sub = open(os.path.join(TASK, "submission.md")).read()
    ok("V13 the blocks state F1 to F6 and the pick", all(FIG[k] in sub for k in ("F1", "F2", "F3", "F4", "F5", "F6")) and
       FIG["call"] in sub.split("## Final Recommendation")[1][:400])
    print("\n%d FAIL" % len(FAILS))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
