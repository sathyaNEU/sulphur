"""The pack read back into the arrays core.py's estimators take, from target/ alone: every controller mark resolved to
its car park through the register's controller column, both timestamp formats parsed, re-sent marks dropped, late
stretches put back in time order, the day window kept (05:00 to 23:00); every road passage given local time (site 06
back from UTC) and its direction from its site's code. Nothing here estimates anything."""
import datetime as dt
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402
import render as R  # noqa: E402

MONTHS = {m: i + 1 for i, m in enumerate(R.MON)}


def register(target):
    return pd.read_csv(os.path.join(target, R.FILES["register"]), dtype=str, keep_default_na=False)


def bay_frame(target):
    """Every export row with its controller, local date and minute of the day (both formats), and the count."""
    df = pd.read_csv(os.path.join(target, R.FILES["bays"]), dtype={"controller_id": str, "site_label": str,
                                                                    "timestamp": str, "occupied": int})
    raw = len(df)
    ts = df["timestamp"]
    iso = ts.str.match(r"^\d{4}-\d{2}-\d{2} ")
    date = pd.Series(index=df.index, dtype=object)
    date[iso] = ts[iso].str.slice(0, 10)
    dmy = ts[~iso].str.extract(r"^(\d{2})-([A-Za-z]{3})-(\d{4}) ")
    date[~iso] = dmy[2] + "-" + dmy[1].map(lambda m: "%02d" % MONTHS[m]) + "-" + dmy[0]
    hm = np.where(iso, ts.str.slice(11, 16), ts.str.slice(12, 17))
    hm = pd.Series(hm, index=df.index)
    minute = hm.str.slice(0, 2).astype(int) * 60 + hm.str.slice(3, 5).astype(int)
    out = pd.DataFrame({"controller": df["controller_id"], "label": df["site_label"], "date": date.astype(str),
                        "minute": minute, "occupied": df["occupied"], "iso": iso})
    return out, raw


def occupancy(target):
    """{car park code: array (season days, 216 marks from 05:05 to 23:00)} in the register's order, and the counts of
    what was dropped on the way."""
    reg = register(target)
    df, raw = bay_frame(target)
    dup = df.duplicated(subset=["controller", "date", "minute"], keep="first")
    clash = df[df.duplicated(subset=["controller", "date", "minute"], keep=False)]
    same = clash.groupby(["controller", "date", "minute"])["occupied"].nunique().max() if len(clash) else 1
    d = df[~dup]
    window = (d["minute"] >= 300) & (d["minute"] <= 23 * 60)
    night = d[~window]
    d = d[window]
    dates = [x.isoformat() for x in R.season_dates()]
    di = {x: i for i, x in enumerate(dates)}
    ctrl = dict(zip(reg["controller"], reg["car_park_code"]))
    occ = {}
    for code in reg.loc[reg["scheme"] == "yes", "car_park_code"]:
        occ[code] = np.full((core.DAYS, core.NB), np.nan)
    at5 = {}
    for cid, g in d.groupby("controller"):
        code = ctrl[cid]
        rows = g["date"].map(di).to_numpy()
        m = g["minute"].to_numpy()
        five = m == 300
        at5[code] = int(g.loc[five, "occupied"].abs().sum())
        k = (m[~five] - 305) // 5
        occ[code][rows[~five], k] = g.loc[~five, "occupied"].to_numpy()
    stats = {"raw_rows": raw, "repeats": int(dup.sum()), "repeat_values_agree": bool(same == 1),
             "overnight_rows": int(len(night)), "overnight_nonzero": int((night["occupied"] > 0).sum()),
             "day_rows": int(len(d)), "nonzero_at_0500": int(sum(at5.values())),
             "out_of_order": int(out_of_order(df))}
    for code, a in occ.items():
        assert not np.isnan(a).any(), "a mark is missing for %s" % code
        occ[code] = a.astype(float)
    return occ, stats


def out_of_order(df):
    """Rows whose mark is earlier than the row before them for the same controller and date (the late stretches)."""
    key = df["controller"] + "|" + df["date"]
    prev = df.groupby(key)["minute"].shift(1)
    return ((df["minute"] < prev) & ~df.duplicated(subset=["controller", "date", "minute"])).sum()


def site_frame(target, site):
    df = pd.read_csv(os.path.join(target, R.site_file(site)), dtype=str)
    t = df["date_time"]
    secs = (t.str.slice(11, 13).astype(int) * 3600 + t.str.slice(14, 16).astype(int) * 60 +
            t.str.slice(17, 19).astype(int))
    if site == R.UTC_SITE:
        secs = secs + 3600
    return pd.DataFrame({"date": t.str.slice(0, 10), "secs": secs.astype(float), "dir": df["dir"]})


def roads(target):
    """{valley: [ev per survey day]} with ev the four arrays core.py reads (inW, outW, inE, outE), local seconds."""
    out = {}
    days = [x.isoformat() for x in R.survey_dates()]
    for v in core.VALLEYS:
        per = [{} for _ in days]
        for end, site in zip(("W", "E"), R.SITES[v]):
            west = end == "W"
            cin = R.code_of(site, True, west)
            f = site_frame(target, site)
            grp = {k: g for k, g in f.groupby("date")}
            for i, dd in enumerate(days):
                g = grp[dd]
                inb = g["dir"].to_numpy() == cin
                s = g["secs"].to_numpy()
                per[i]["in" + end] = np.sort(s[inb])
                per[i]["out" + end] = np.sort(s[~inb])
        out[v] = per
    return out


def weekend_flags():
    return np.array([1.0 if x.weekday() >= 5 else 0.0 for x in R.survey_dates()])


def read(target):
    occ, bstats = occupancy(target)
    rd = roads(target)
    return {"occ": occ, "roads": rd, "bay_stats": bstats}


def world(target, W):
    """A world of core.py's shape whose recorded fields come from the pack alone. The truth fields (each car park's
    arrivals, the through vehicles a day) are not in any record: they are taken from core's world and are read only
    by core's `truth` rows, never by an estimator."""
    P = read(target)
    Wp = {}
    for v in core.VALLEYS:
        parks = []
        for p, wp in zip(R.PARKS[v], W[v]["parks"]):
            parks.append({"occ": P["occ"][p[0]], "arr_day": wp["arr_day"], "arr_bin": wp["arr_bin"]})
        road = [(ev, tr) for ev, (_, tr) in zip(P["roads"][v], W[v]["road"])]
        Wp[v] = {"parks": parks, "road": road, "weekend": weekend_flags()}
    return Wp, P
