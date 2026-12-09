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
    area_reg = reg["area"].to_numpy()

    def years_at_risk(keep, first):
        """(band, removed, log use, area) per boiler-year: from the year after fitting, or from first if later."""
        yrs = np.arange(first, 2027)
        f_, r_ = fitted[keep], ry[keep]
        risk = (f_[:, None] < yrs[None, :]) & (np.isnan(r_)[:, None] | (r_[:, None] >= yrs[None, :]))
        ev = (r_[:, None] == yrs[None, :]) & risk & (yrs[None, :] >= 2016)
        band = np.minimum(np.minimum(yrs[None, :] - f_[:, None], 46), 38) - 1   # one-year bands 1 to 37, then 38+
        u = np.broadcast_to(u_reg[keep][:, None], risk.shape)[risk]
        return (band[risk], ev[risk].astype(float), np.log(u),
                np.broadcast_to(area_reg[keep][:, None], risk.shape)[risk], u)

    def fit1(b_, e_, lu, power=None):
        """The power by profile likelihood (golden-section), or held at power; returns (power, base by band)."""
        Eb = np.bincount(b_, weights=e_, minlength=38)
        Elu = float((e_ * lu).sum())

        def ll1(th):
            Sb = np.bincount(b_, weights=np.exp(th * lu), minlength=38)
            k = Eb > 0
            return float((Eb[k] * np.log(Eb[k] / Sb[k])).sum() + th * Elu)
        th = golden_max(ll1, 0.0, 5.0) if power is None else power
        return th, Eb / np.bincount(b_, weights=np.exp(th * lu), minlength=38)

    b_, e_, lu, ar_, u_by = years_at_risk(np.ones(len(reg), bool), 2016)
    th, base = fit1(b_, e_, lu)
    ok("V1 the boiler-years and removals on file", len(b_) == FIG["boiler-years"],
       "%d boiler-years, %d removals, power %.3f" % (len(b_), e_.sum(), th))
    wb = load_workbook(os.path.join(TGT, "heat_lease_handback_schedule.xlsx"), read_only=True)
    rows = list(wb.worksheets[0].iter_rows(values_only=True))
    hdr = [i for i, r in enumerate(rows) if r and r[0] == "Asset No"][0]
    sch = pd.DataFrame([r for r in rows[hdr + 1:] if r and r[0]], columns=rows[hdr])
    a27 = np.minimum(2027 - sch["Year Installed"].astype(int).to_numpy(), 46)
    u_h = sch["Property Ref"].astype(str).map(kwh).to_numpy()
    def read1(th_, base_, lvl=None):
        p_ = np.minimum(base_[np.minimum(a27, 38) - 1] * u_h ** th_ * (1.0 if lvl is None else
                                                                      sch["Area"].map(lvl).to_numpy()), 0.9)
        return pd.Series(p_).groupby(sch["Area"].to_numpy()).sum().reindex(names).to_numpy()
    s1 = read1(th, base)
    w1 = FIG["step1 working"]
    # the check by fifths of the register's boilers by their home's gas use
    cuts = np.quantile(u_reg, [0.2, 0.4, 0.6, 0.8])
    q5 = np.searchsorted(cuts, u_by)
    o5 = np.bincount(q5, weights=e_, minlength=5)
    chi, x5s = {}, {}
    for k_, pw, cov in (("golden", None, lu), ("age_only", 0.0, lu), ("proportional", 1.0, lu),
                        ("exponential", None, u_by / 11500.0)):
        t_, bs = fit1(b_, e_, cov, pw)
        x5s[k_] = np.bincount(q5, weights=np.minimum(bs[b_] * np.exp(t_ * cov), 0.9), minlength=5)
        chi[k_] = float(((o5 - x5s[k_]) ** 2 / x5s[k_]).sum())
    ok("V13 the removals by fifth of gas use, each fit's chi-square (the exponential in gas use included) and the "
       "removals over the age table's expected by fifth",
       o5.astype(int).tolist() == w1["removals by fifth of gas use"]["observed"]
       and all(abs(chi[k_] - w1["removals by fifth chi-square"][k_]) <= 0.051 for k_ in chi)
       and all(abs(x - y) <= 0.0051 for x, y in zip(o5 / x5s["age_only"],
                                                    w1["removals by fifth of gas use"]["observed over the age table"])),
       ", ".join("%s %.1f" % kv for kv in chi.items()))
    # the years before the go-live left in; the age table with an area level by indirect standardisation
    fb, fe, fl, _, _ = years_at_risk(np.ones(len(reg), bool), int(fitted.min()) + 1)
    ff = w1["from the fitting year"]
    fa, fp = read1(*fit1(fb, fe, fl, 0.0)), read1(*fit1(fb, fe, fl))
    t0, b0 = fit1(b_, e_, lu, 0.0)
    oe = pd.Series(e_).groupby(ar_).sum() / pd.Series(np.minimum(b0[b_], 0.9)).groupby(ar_).sum()
    ind = read1(t0, b0, oe.to_dict())
    ok("V14 the shortcuts step 1 quotes: from the fitting year, and the age table with an area level",
       all(abs(fa[i] - ff["age table"][a]) <= 0.051 and abs(fp[i] - ff["gas-use fit"][a]) <= 0.051
           and abs(ind[i] - FIG["forms"]["step1"]["area_fx"][a]) <= 0.051 for i, a in enumerate(names)),
       "Glan-y-Don %.1f, %.1f, %.1f" % (fa[names.index("Glan-y-Don")], fp[names.index("Glan-y-Don")],
                                        ind[names.index("Glan-y-Don")]))
    # the rivals: a level for each area fitted jointly; the returning boilers' makes only
    ai_ = pd.Series(ar_).map({a: i for i, a in enumerate(names)}).to_numpy()
    E_a = np.bincount(ai_, weights=e_, minlength=6)
    gam = np.ones(6)

    def ll_area(t_):
        w0 = np.exp(t_ * lu)
        for _ in range(500):
            bs = np.bincount(b_, weights=e_, minlength=38) / np.bincount(b_, weights=w0 * gam[ai_], minlength=38)
            new = E_a / np.bincount(ai_, weights=bs[b_] * w0, minlength=6)
            done = np.abs(new - gam).max() < 1e-13
            gam[:] = new
            if done:
                break
        mu = bs[b_] * w0 * gam[ai_]
        return float((e_ * np.log(mu)).sum() - mu.sum())
    ta = golden_max(ll_area, 1.0, 3.0, tol=1e-7)
    ll_area(ta)
    bs_a = np.bincount(b_, weights=e_, minlength=38) / np.bincount(b_, weights=np.exp(ta * lu) * gam[ai_], minlength=38)
    ra = read1(ta, bs_a, dict(zip(names, gam)))
    mk = reg["serial_no"].str[:2].isin(["VL", "WB"]).to_numpy()
    mb, me, ml, _, _ = years_at_risk(mk, 2016)
    rm = read1(*fit1(mb, me, ml))
    R1 = FIG["rivals"]["1"]
    yrs = np.arange(2016, 2027)
    rk = (fitted[:, None] < yrs[None, :]) & (np.isnan(ry)[:, None] | (ry[:, None] >= yrs[None, :]))
    yi = np.broadcast_to(np.arange(len(yrs))[None, :], rk.shape)[rk]
    Ey = np.bincount(yi, weights=e_, minlength=len(yrs))
    llp = lambda mu: float(np.where(e_ > 0, e_ * np.log(np.maximum(mu, 1e-300)), 0.0).sum() - mu.sum())

    def ll_year(t_):
        w0, gy = np.exp(t_ * lu), np.ones(len(yrs))
        for _ in range(500):
            bs = np.bincount(b_, weights=e_, minlength=38) / np.bincount(b_, weights=w0 * gy[yi], minlength=38)
            new = Ey / np.bincount(yi, weights=bs[b_] * w0, minlength=len(yrs))
            done = np.abs(new - gy).max() < 1e-13
            gy = new
            if done:
                break
        return llp(bs[b_] * w0 * gy[yi])
    lr_y = 2.0 * (ll_year(golden_max(ll_year, 1.0, 3.0, tol=1e-7)) - llp(base[b_] * np.exp(th * lu)))
    yf = w1["year factor"]
    ok("V21 a level for each calendar year beside age and gas use: its likelihood ratio over the golden's fit",
       len(yi) == len(b_) and abs(lr_y - yf["likelihood ratio"]) <= 0.051 and yf["degrees of freedom"] == len(yrs) - 1,
       "likelihood ratio %.2f on %d degrees of freedom" % (lr_y, len(yrs) - 1))
    ok("V15 step 1's rivals: a level for each area fitted jointly, the returning boilers' makes only",
       all(abs(ra[i] - R1["a level for each area fitted jointly"][a]) <= 0.051 and
           abs(rm[i] - R1["the returning boilers' makes only"][a]) <= 0.051 for i, a in enumerate(names)),
       "Glan-y-Don %.1f and %.1f" % (ra[names.index("Glan-y-Don")], rm[names.index("Glan-y-Don")]))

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

    def fit2(days, form="count", held=None):
        """The joint fit on a set of engineer-days: (repairs by area, profile log-likelihood, contractor, slope,
        the cells' arrays)."""
        c_ = days.groupby(["area", "emp", "n"]).agg(n_days=("y", "size"), y=("y", "sum")).reset_index()
        t_ = (c_["emp"] == "Corsfryn").to_numpy(float)
        n_ = c_["n"].to_numpy(float)
        l_ = n_ - nine if form == "count" else np.log(n_ / nine)
        y_, k_ = c_["y"].to_numpy(float), (c_["n"] * c_["n_days"]).to_numpy(float)
        a_ = c_["area"].map({a: i for i, a in enumerate(names)}).to_numpy()
        ya = np.bincount(a_, weights=y_, minlength=6)

        def ll(x, z):
            sa = np.bincount(a_, weights=k_ * np.exp(x * t_ + z * l_), minlength=6)
            return float((ya * np.log(ya / sa)).sum() + (y_ * (x * t_ + z * l_)).sum())
        x, z = 0.0, 0.0
        for _ in range(400):
            x0, z0 = x, z
            x = golden_max(lambda v: ll(v, z), -3.0, 3.0)
            if held is None:
                z = golden_max(lambda v: ll(x, v), -1.0, 1.0)
            if abs(x - x0) + abs(z - z0) < 1e-10:
                break
        lvl = ya / np.bincount(a_, weights=k_ * np.exp(x * t_ + z * l_), minlength=6)
        return lvl * np.array([homes[a] for a in names]), ll(x, z), x, z, (a_, t_, n_, y_, k_, lvl)

    lin, ll_lin, _, _, cells = fit2(g)
    lg, ll_log, _, _, _ = fit2(g, "log")
    w2 = FIG["step2 working"]["list length in logs"]

    def calib(form):
        _, _, x_, z_, (a_, t_, n_, y_, k_, lvl_) = fit2(g, form)
        mu_ = k_ * np.exp(x_ * t_ + z_ * (n_ - nine if form == "count" else np.log(n_ / nine))) * lvl_[a_]
        ks, ki = np.unique(t_ * 100 + n_, return_inverse=True)
        O_, E_ = np.bincount(ki, weights=y_), np.bincount(ki, weights=mu_)
        sh, lo_ = (t_ == 0) & (n_ <= 5), (t_ == 0) & (n_ >= 8)
        return (float(((O_ - E_) ** 2 / E_).sum()), len(ks), y_[sh].sum() / mu_[sh].sum(),
                y_[lo_].sum() / mu_[lo_].sum())
    cal = {"count form": calib("count"), "logs": calib("log")}
    C2 = w2["calibration"]
    ok("V16 the calibration check by employer and list length on the count form and in logs, and Pen-y-Bryn in logs",
       all(abs(cal[k][0] - C2[k]["chi-square"]) <= 0.051 and cal[k][1] == w2["cells"]
           and abs(cal[k][2] - C2[k]["in-house, lists of five or fewer"]) <= 0.00051
           and abs(cal[k][3] - C2[k]["in-house, lists of eight or more"]) <= 0.00051 for k in cal)
       and all(abs(lg[i] - w2["repairs"][a]) <= 0.051 for i, a in enumerate(names)),
       "chi-square %.1f and %.1f over %d cells; in-house %.3f, %.3f and %.3f, %.3f; Pen-y-Bryn %.1f" % (
           cal["count form"][0], cal["logs"][0], cal["count form"][1], cal["count form"][2], cal["count form"][3],
           cal["logs"][2], cal["logs"][3], lg[names.index("Pen-y-Bryn")]))
    # the record check: in the areas with both kinds of check, defects over each form's own expected, lists of
    # twelve or more over lists of nine or fewer
    a_, t_, n_, y_, k_, lvl = cells
    both = [i for i in range(6) if k_[(a_ == i) & (t_ == 1)].sum() > 0 and k_[(a_ == i) & (t_ == 0)].sum() > 0]
    inb = np.isin(a_, both)

    def flat(mult, level):
        ex = k_ * mult * level[a_]
        hi_, lo_ = inb & (n_ >= 12), inb & (n_ <= 9)
        return (y_[hi_].sum() / ex[hi_].sum()) / (y_[lo_].sum() / ex[lo_].sum())
    face_lvl = np.bincount(a_, weights=y_, minlength=6) / np.bincount(a_, weights=k_, minlength=6)
    _, _, xt, _, ct = fit2(g, held=0.0)
    fl = {"golden": flat(np.exp(bc * t_ + bl * (n_ - nine)), rate), "face": flat(np.ones_like(k_), face_lvl),
          "type_only": flat(np.exp(xt * t_), ct[5])}
    ok("V17 the record check on the joint fit, the recorded rate and who checked alone",
       all(abs(fl[kk] - FIG["step2 working"]["flatness"][kk]) <= 0.0006 for kk in fl),
       ", ".join("%s %.3f" % kv for kv in fl.items()))
    yr = g["d"].dt.year
    r26, r24, r25 = fit2(g[yr == 2026])[0], fit2(g[yr >= 2024])[0], fit2(g[yr >= 2025])[0]
    R2 = FIG["rivals"]["2"]
    ok("V18 step 2's rivals: the 2026 checks only, the 2024 to 2026 checks, the 2025 and 2026 checks",
       all(abs(r26[i] - R2["the 2026 checks only"][a]) <= 0.051 and
           abs(r24[i] - R2["the 2024 to 2026 checks"][a]) <= 0.051 and
           abs(r25[i] - R2["the 2025 to 2026 checks"][a]) <= 0.051 for i, a in enumerate(names)),
       "Cwm Tawel %.1f and %.1f; Bryn Heulog %.1f" % (r26[names.index("Cwm Tawel")], r24[names.index("Cwm Tawel")],
                                                      r25[names.index("Bryn Heulog")]))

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
    # the rival area by area: each area's own profile, own cohorts and own young level
    s3o = np.zeros(6)
    for i in range(6):
        pr = Yc[i, 8:20, :].sum(axis=0)
        pr = pr / pr.sum()
        Fi = np.cumsum(pr)
        sn = np.array([Yc[i, c, :k[c] + 1].sum() for c in range(32)])
        du = N[i] * Fi[k]
        ow = sn / np.where(du > 0, du, np.nan)
        ow[31] = sn[20:30].sum() / du[20:30].sum()
        wi = np.array([[pr[l] if 32 <= c + l <= 35 else 0.0 for l in range(12)] for c in range(32)]).sum(axis=1)
        s3o[i] = np.nansum(N[i] * ow * wi)
    ok("V19 step 3's rival area by area", all(abs(s3o[i] - FIG["rivals"]["3"]["each area's own cohorts and profile"][a])
                                               <= 0.051 for i, a in enumerate(names)),
       ", ".join("%.1f" % x for x in s3o))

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
    shown = {a: times["replacement"] * FIG["step1 replacements"][a] + times["repair"] * FIG["step2 repairs"][a]
             + times["callout"] * FIG["step3 call-outs"][a] for a in names}
    ok("V6b the hours the blocks print: the printed jobs at the standard times, to the whole hour",
       all(FIG["hours"][a] == int(round(shown[a])) for a in names) and
       FIG["hours in all"] == int(round(sum(shown.values()))), str(FIG["hours"]))

    # the filed sentences, read back from the formats they ship in
    pins = ["From 1 January 2027 the in-house heating service carries out three kinds of work in our homes: the "
            "replacement of a boiler that breaks down beyond repair, where the boiler is one of those that pass to the "
            "Council when the Tanllwyth heat lease ends; the repairs raised by the year's gas safety checks; and fault "
            "call-outs on the Council's heat pumps.",
            "A boiler condemned as unsafe and taken out counts as one that has broken down beyond repair.",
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
       and all(int(gc.loc[a, "engineer_hours"]) == FIG["hours"][a] for a in names)
       and (gc["engineers"].to_numpy() == eng).all(), "")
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
