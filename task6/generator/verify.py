"""The independent verifier: reads only the bundle (target/, golden/, the golden ZIP) on its own code path (pandas
and a profile likelihood maximised by golden-section search, nothing from core.py, world.py or results.py),
recomputes the three graded results and the call, and reads back each shipped format that carries a filed sentence
or a graded figure.

    python3 task6/generator/verify.py
"""
import json
import math
import os
import re
import subprocess
import sys
import zipfile

import numpy as np
import pandas as pd
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TGT = os.path.join(TASK, "target")
GOLD = os.path.join(TASK, "golden")
FIG = json.load(open(os.path.join(HERE, "figures.json")))
FAILS = []
WORDS = {"seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12}


def ok(name, cond, detail=""):
    print("%s  %-72s %s" % ("PASS" if cond else "FAIL", name, detail))
    if not cond:
        FAILS.append(name)


def csv_(name):
    return pd.read_csv(os.path.join(TGT, name), dtype=str, keep_default_na=False)


def day(s):
    s = pd.Series(s).astype(str)
    iso = pd.to_datetime(s.where(s.str.match(r"^\d{4}-\d{2}-\d{2}$")), format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(s.where(s.str.match(r"^\d{2}/\d{2}/\d{4}$")), format="%d/%m/%Y", errors="coerce")
    return iso.fillna(dmy)


def quarter(d):
    return (d.dt.year - 2019) * 4 + (d.dt.month - 1) // 3


def golden_max(f, lo, hi, tol=1e-9):
    """The maximum of a one-dimensional concave function on [lo, hi] by golden-section search."""
    r = (math.sqrt(5) - 1) / 2
    a, b = lo, hi
    c, d = b - r * (b - a), a + r * (b - a)
    fc, fd = f(c), f(d)
    while b - a > tol:
        if fc > fd:
            b, d, fd = d, c, fc
            c = b - r * (b - a)
            fc = f(c)
        else:
            a, c, fc = c, d, fd
            d = a + r * (b - a)
            fd = f(d)
    return (a + b) / 2


def text(name):
    p = os.path.join(TGT, name)
    if name.endswith(".pdf"):
        s = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True).stdout
    else:
        with zipfile.ZipFile(p) as z:
            x = z.read("word/document.xml").decode("utf-8")
        s = re.sub(r"<[^>]+>", "", x.replace("</w:p>", "\n"))
    s = re.sub(r"(\w)-[ \t]*\n\s*(\w)", r"\1-\2", s)
    return re.sub(r"\s+", " ", s.replace("&amp;", "&").replace("&#8217;", "'").replace("’", "'")).strip()


def main():
    areas = csv_("lettings_areas_2026.csv")
    names = sorted(areas["lettings_area"])
    code = dict(zip(areas["area_code"], areas["lettings_area"]))
    homes = dict(zip(areas["lettings_area"], areas["homes_gas_boiler"].astype(int)))
    std = text("heating_service_standard_2027.pdf")

    # the conventions, read from the standard as filed
    times = {}
    for job, key in (("Boiler replacement (breakdown beyond repair)", "replacement"),
                     ("Repair raised by a gas safety check", "repair"), ("Heat-pump fault call-out", "callout")):
        m = re.search(re.escape(job) + r" (\d+(?:\.\d+)?)", std)
        times[key] = float(m.group(1)) if m else float("nan")
    year_h = float(re.search(r"productive year is ([\d,]+) hours", std).group(1).replace(",", ""))
    nine = WORDS[re.search(r"a day's list of (\w+) checks", std).group(1)]
    ok("V0 the standard times, the productive year and the day's list read from the standard",
       times == {"replacement": 14.0, "repair": 2.0, "callout": 2.5} and year_h == 1480 and nine == 9,
       "%s; %g hours; a list of %d" % (times, year_h, nine))

    # step 1: the register's boiler-years from the 2016 go-live, a hazard in age times gas use to a power
    kwh = csv_("home_gas_use_2026.csv").set_index("property_ref")["annual_kwh"].astype(float)
    reg = csv_("boiler_register_2016_2026.csv")
    fitted = reg["fitted_year"].astype(int).to_numpy()
    ry = day(reg["removed_date"]).dt.year.to_numpy(dtype=float)
    u_reg = reg["property_ref"].map(kwh).to_numpy()
    yrs = np.arange(2016, 2027)
    risk = (fitted[:, None] < yrs[None, :]) & (np.isnan(ry)[:, None] | (ry[:, None] >= yrs[None, :]))
    ev = (ry[:, None] == yrs[None, :]) & risk
    age = np.minimum(yrs[None, :] - fitted[:, None], 46)
    band = np.minimum(age, 38) - 1                                    # one-year bands 1 to 37, then 38 and over
    b_, e_, lu = band[risk], ev[risk].astype(float), np.log(np.broadcast_to(u_reg[:, None], risk.shape)[risk])
    Eb = np.bincount(b_, weights=e_, minlength=38)
    Elu = float((e_ * lu).sum())

    def ll1(th):
        Sb = np.bincount(b_, weights=np.exp(th * lu), minlength=38)
        k = Eb > 0
        return float((Eb[k] * np.log(Eb[k] / Sb[k])).sum() + th * Elu)
    th = golden_max(ll1, 0.0, 5.0)
    base = Eb / np.bincount(b_, weights=np.exp(th * lu), minlength=38)
    ok("V1 the boiler-years and removals on file", int(risk.sum()) == FIG["boiler-years"],
       "%d boiler-years, %d removals, power %.3f" % (risk.sum(), Eb.sum(), th))
    wb = load_workbook(os.path.join(TGT, "heat_lease_handback_schedule.xlsx"), read_only=True)
    rows = list(wb.worksheets[0].iter_rows(values_only=True))
    hdr = [i for i, r in enumerate(rows) if r and r[0] == "Asset No"][0]
    sch = pd.DataFrame([r for r in rows[hdr + 1:] if r and r[0]], columns=rows[hdr])
    a27 = np.minimum(2027 - sch["Year Installed"].astype(int).to_numpy(), 46)
    u_h = sch["Property Ref"].astype(str).map(kwh).to_numpy()
    p = np.minimum(base[np.minimum(a27, 38) - 1] * u_h ** th, 0.9)
    s1 = pd.Series(p).groupby(sch["Area"].to_numpy()).sum().reindex(names).to_numpy()

    # step 2: the visits deduplicated, the completed checks in each engineer's day, area, contractor and the day's
    # list fitted jointly, read in-house on a list of nine
    v = csv_("gas_safety_checks_2022_2026.csv").drop_duplicates("visit_id", keep="first")
    v = v[v["outcome"] == "Completed"].assign(d=lambda x: day(x["visit_date"]),
                                              y=lambda x: x["defects_recorded"].astype(int))
    g = v.groupby(["engineer", "d"], sort=False).agg(area=("area", "first"), n_area=("area", "nunique"),
                                                     emp=("employer", "first"), n=("visit_id", "size"),
                                                     y=("y", "sum")).reset_index()
    cell = g.groupby(["area", "emp", "n"]).agg(n_days=("y", "size"), y=("y", "sum")).reset_index()
    cell["checks"] = cell["n"] * cell["n_days"]
    T = (cell["emp"] == "Corsfryn").to_numpy(float)
    L = cell["n"].to_numpy(float) - nine
    Y, Nc = cell["y"].to_numpy(float), cell["checks"].to_numpy(float)
    ai = cell["area"].map({a: i for i, a in enumerate(names)}).to_numpy()
    Ya = np.bincount(ai, weights=Y, minlength=6)

    def ll2(bc, bl):
        Sa = np.bincount(ai, weights=Nc * np.exp(bc * T + bl * L), minlength=6)
        return float((Ya * np.log(Ya / Sa)).sum() + (Y * (bc * T + bl * L)).sum())
    bc = bl = 0.0
    for _ in range(400):
        bc0, bl0 = bc, bl
        bc = golden_max(lambda x: ll2(x, bl), -3.0, 3.0)
        bl = golden_max(lambda x: ll2(bc, x), -1.0, 1.0)
        if abs(bc - bc0) + abs(bl - bl0) < 1e-10:
            break
    rate = Ya / np.bincount(ai, weights=Nc * np.exp(bc * T + bl * L), minlength=6)
    s2 = rate * np.array([homes[a] for a in names])
    ok("V2 the engineer-days, one area each", len(g) == FIG["engineer-days"] and int(g["n_area"].max()) == 1,
       "%d days, %d checks, %d defects; contractor %.3f, per check on the list %.4f"
       % (len(g), Nc.sum(), Y.sum(), math.exp(bc), bl))

    # step 3: each quarter's cohort at its own level, completed at equal age, times the lag profile of the cohorts
    # whose three years are on file, summed over the quarters of 2027
    hp = csv_("heat_pump_register_2019_2026.csv")
    hp = hp.assign(q=quarter(day(hp["commissioned"])), area=hp["area_code"].map(code))
    co = csv_("heat_pump_callouts_2019_2026.csv").merge(hp[["unit_id", "q", "area"]], on="unit_id", how="left")
    co["lag"] = quarter(day(co["raised"])) - co["q"]
    ok("V3 every call-out joins a unit and falls inside its first three years, on or before 2026",
       co["area"].notna().all() and co["lag"].between(0, 11).all() and int((co["q"] + co["lag"]).max()) <= 31,
       "%d units, %d call-outs" % (len(hp), len(co)))
    N = hp.pivot_table(index="area", columns="q", values="unit_id", aggfunc="size", fill_value=0)
    N = N.reindex(index=names, columns=range(32), fill_value=0).to_numpy(float)
    Yc = np.zeros((6, 32, 12))
    for (a, q, l), n in co.groupby(["area", "q", "lag"]).size().items():
        Yc[names.index(a), int(q), int(l)] = n
    prof = Yc[:, 8:20, :].sum(axis=(0, 1))
    prof = prof / prof.sum()
    F = np.cumsum(prof)
    k = np.minimum(31 - np.arange(32), 11)
    seen = np.array([Yc[:, c, :k[c] + 1].sum() for c in range(32)])
    due = N.sum(axis=0) * F[k]
    own = seen / np.where(due > 0, due, np.nan)
    own[31] = seen[20:30].sum() / due[20:30].sum()                    # a cohort with one quarter on file
    win = np.array([[prof[l] if 32 <= c + l <= 35 else 0.0 for l in range(12)] for c in range(32)]).sum(axis=1)
    s3 = (N * (own * win)[None, :]).sum(axis=1)

    # the call
    hours = times["replacement"] * s1 + times["repair"] * s2 + times["callout"] * s3
    eng = np.ceil(hours / year_h).astype(int)
    for key, x in (("step1 replacements", s1), ("step2 repairs", s2), ("step3 call-outs", s3)):
        ok("V4 %s recompute figures.json" % key, all(abs(x[i] - FIG[key][a]) <= 0.051 for i, a in enumerate(names)),
           ", ".join("%.1f" % t for t in x))
    ok("V5 the hours and the engineers", all(abs(hours[i] - FIG["hours exact"][a]) <= 0.051 for i, a in
                                             enumerate(names)) and dict(zip(names, eng.tolist())) == FIG["call"],
       ", ".join("%s %d (%.0f h)" % (a, eng[i], hours[i]) for i, a in enumerate(names)))
    ok("V6 fifteen engineers in all", int(eng.sum()) == 15 == FIG["engineers in all"], str(int(eng.sum())))

    # the filed sentences, read back from the formats they ship in
    pins = ["From 1 January 2027 the in-house heating service carries out three kinds of work in our homes: the "
            "replacement of a boiler that breaks down beyond repair, where the boiler is one of those that pass to the "
            "Council when the Tanllwyth heat lease ends; the repairs raised by the year's gas safety checks; and fault "
            "call-outs on the Council's heat pumps.",
            "The replacement of the Council's own boilers stays with the capital works programme and its installer, "
            "and is not work of the heating service.",
            "A gas safety check raises one repair job for each defect it records.",
            "one check a year in every home with a gas boiler, on a day's list of nine checks.",
            "An area's establishment of heating engineers is its year's engineer-hours divided by 1,480, rounded up "
            "to a whole engineer.",
            "A call-out re-opened for the same fault is the same call-out."]
    miss = [x[:40] for x in pins if x not in std]
    ok("V7 the standard's filed sentences read back from the PDF", not miss, "; ".join(miss))
    ok("V8 the notice's expiry and Schedule A read back from the PDF",
       "The heat lease expires at midnight on 31 December 2026. On expiry the boilers listed in Schedule A pass to "
       "the Council with their flues and controls" in text("heat_lease_notice_of_expiry.pdf"))
    ok("V9 the grant round's closure reads back from the document",
       "The last units funded by the round were commissioned in December 2026, and no further units will be "
       "installed under it." in text("heat_pump_grant_round_closure.docx"))

    # the golden deliverables
    gc = pd.read_csv(os.path.join(GOLD, "area_jobs_2027.csv")).set_index("area").reindex(names)
    ok("V10 the golden CSV agrees with this recomputation",
       np.allclose(gc["returning_boiler_replacements"], s1, atol=0.051)
       and np.allclose(gc["check_repairs"], s2, atol=0.051) and np.allclose(gc["heat_pump_callouts"], s3, atol=0.051)
       and np.allclose(gc["engineer_hours"], hours, atol=0.51) and (gc["engineers"].to_numpy() == eng).all(), "")
    gw = load_workbook(os.path.join(GOLD, "heating_engineers_2027.xlsx"), read_only=True)
    t1 = list(gw.worksheets[0].iter_rows(values_only=True))
    tab = {r[0]: r for r in t1 if r and r[0] in names + ["All areas"]}
    ok("V11 the workbook's first sheet carries the call and agrees",
       "fifteen engineers" in str(t1[1][0]) and all(tab[a][1] == eng[i] for i, a in enumerate(names))
       and tab["All areas"][1] == 15 and all(abs(tab[a][3] - s1[i]) <= 0.051 and abs(tab[a][4] - s2[i]) <= 0.051
                                            and abs(tab[a][5] - s3[i]) <= 0.051 for i, a in enumerate(names)),
       str(t1[1][0])[:80])
    with zipfile.ZipFile(os.path.join(TASK, "golden.zip")) as z:
        held = sorted(os.path.basename(n) for n in z.namelist() if not n.endswith("/"))
    ok("V12 the golden ZIP holds exactly the two requested files",
       held == ["area_jobs_2027.csv", "heating_engineers_2027.xlsx"], str(held))
    print("%s  task6 verify: %d FAIL" % ("PASS" if not FAILS else "FAIL", len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
