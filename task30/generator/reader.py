"""target/ read back into core.py's arrays, by what the files themselves say: the timesheet's lines once each for a
job, engineer and date, a day's paid hours the sum of its lines in hundredths, its jobs and site visits by kind from
the job register, its drive from the vehicle summary, the depot from either of its codes; each call-out's three
records of cause (the close code's group, the group of the parts the stores put on the job, the group of the gateway
event that raised it, read on the gateway's clock), counted by depot and year on and off the gateway lifts; the 2026
schedule from its workbook, the roster line from the budget and the desk's share from the agreement.

    read(target) -> (D, co, sched, line)

D carries the keys core.simulate() returns (man_alloc on keyed days only; core reads it nowhere else) and co the
tables by depot and year ("cls", the world's own cause shares, is no record's and is left out).
"""
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from openpyxl import load_workbook  # noqa: E402

import core  # noqa: E402

ND, NK = core.ND, core.NK
WINDOW_H = 8.0                       # a raising event sits minutes before its ticket; any window from 10 minutes to a
                                     # day gives the same match (checks.py)


def _csv(target, name, **kw):
    return pd.read_csv(os.path.join(target, name), dtype=str, keep_default_na=False, **kw)


def depots(target):
    reg = _csv(target, "depot_register.csv")
    names = list(reg["depot"])
    code = {}
    for _, r in reg.iterrows():
        code[r["depot_code"]] = names.index(r["depot"])
        code[r["depot_code_before_2024"]] = names.index(r["depot"])
    assert names == list(core.DEPOTS)
    return code


def days(target, code):
    kinds = list(_csv(target, "job_kinds.csv")["job_kind"])
    ts = _csv(target, "timesheet_job_lines_2023_2025.csv")
    ts["line_id"] = ts["line_id"].astype(np.int64)
    ts = ts.sort_values("line_id").drop_duplicates(["job_no", "engineer_id", "work_date"], keep="first")
    h, m = ts["hours"].str.split(".", expand=True).T.values
    ts["h"] = h.astype(np.int64) * 100 + m.astype(np.int64)
    jr = _csv(target, "job_register_2023_2025.csv")
    ts = ts.merge(jr[["job_no", "site_id", "job_kind"]], on="job_no", how="left", validate="many_to_one")
    assert ts["job_kind"].ne("").all() and ts["job_kind"].notna().all()
    ts["k"] = ts["job_kind"].map({c: i for i, c in enumerate(kinds)}).astype(int)
    ts["d"] = ts["depot_code"].map(code).astype(int)
    ts["yr"] = ts["work_date"].str[:4].astype(int)
    ts = ts.sort_values(["d", "yr", "engineer_id", "work_date", "line_id"]).reset_index(drop=True)
    key = ts["engineer_id"] + "|" + ts["work_date"]
    first = (key != key.shift()).values
    day = np.cumsum(first) - 1
    n = int(day[-1]) + 1
    hk = np.zeros((n, NK), np.int64)
    np.add.at(hk, (day, ts["k"].values), ts["h"].values)
    cnt = np.zeros((n, NK))
    np.add.at(cnt, (day, ts["k"].values), 1.0)
    vs = ts.drop_duplicates(["engineer_id", "work_date", "site_id", "k"])
    vday = day[vs.index.values]
    vis = np.zeros((n, NK))
    np.add.at(vis, (vday, vs["k"].values), 1.0)
    last_row = np.r_[np.where(first)[0][1:] - 1, len(ts) - 1]
    dd = ts.loc[first, ["d", "yr", "engineer_id", "work_date"]].reset_index(drop=True)
    basis = ts.groupby(day)["basis"].agg(lambda s: "MAN" if (s == "MAN").all() else ("STD" if (s == "STD").all()
                                                                                    else "MIXED")).values
    assert (basis != "MIXED").all()
    man = basis == "MAN"
    y = hk.sum(1) / 100.0
    alloc = hk / 100.0
    vh = _csv(target, "vehicle_daily_summary_2023_2025.csv")
    vh = vh.set_index(["engineer_id", "drive_date"])["drive_minutes"].astype(np.int64)
    mins = vh.reindex(pd.MultiIndex.from_arrays([dd["engineer_id"], dd["work_date"]])).values
    assert not np.isnan(mins.astype(float)).any()
    D = {"y": y, "drive": mins.astype(np.int64) / 60.0, "cnt": cnt, "vis": vis, "man": man, "alloc": alloc,
         "man_alloc": np.where(man[:, None], alloc, np.nan), "last": ts["k"].values[last_row],
         "d": dd["d"].values.astype(int), "yr": dd["yr"].values.astype(int)}
    D["sites"] = D["vis"].sum(1)
    return D, ts, dd


def callouts(target, code, dd, D):
    """Each call-out's (t, p, a) and whether its lift is on the gateway, tabled by depot and year."""
    LON = ZoneInfo("Europe/London")
    jr = _csv(target, "job_register_2023_2025.csv")
    kinds = list(_csv(target, "job_kinds.csv")["job_kind"])
    co_ = jr[jr["job_kind"] == kinds[0]].copy()
    # the depot is the engineer's on the day (the job's own code says the same; either code means one depot)
    eng_day = dict(zip(dd["engineer_id"] + "|" + dd["work_date"], dd["d"]))
    co_["d"] = (co_["engineer_id"] + "|" + co_["job_date"]).map(eng_day).astype(int)
    assert (co_["depot_code"].map(code).astype(int) == co_["d"]).mean() > 0.95
    co_["yr"] = co_["job_date"].str[:4].astype(int)
    grp = ["door gear", "controller", "drive and mechanical"]
    cc = _csv(target, "close_codes.csv")
    tmap = {c: (grp.index(g) if g in grp else 3) for c, g in zip(cc["close_code"], cc["cause_group"])}
    co_["t"] = co_["close_code"].map(tmap).astype(int)
    # parts on the job: issued to it, or issued to a van and moved to it
    st = _csv(target, "stores_transactions_2023_2025.csv")
    cat = _csv(target, "parts_catalogue.csv")
    pmap = {c: (grp.index(g) if g in grp else 3) for c, g in zip(cat["part_no"], cat["cause_group"])}
    onjob = st[st["to_location"].str.startswith("J")]
    pj = onjob.assign(pg=onjob["part_no"].map(pmap)).groupby("to_location")["pg"].agg(lambda s: sorted(set(s)))
    pj = pj[pj.apply(lambda s: any(x < 3 for x in s))].apply(lambda s: min(x for x in s if x < 3))
    co_["p"] = co_["job_no"].map(pj).fillna(3).astype(int)
    # the gateway: lifts connected on or before the job date; a call-out's event is the fault event that raised it,
    # the lift's last fault event before the ticket within the window, on the gateway's own clock
    lr = _csv(target, "lift_register.csv")
    conn = dict(zip(lr["lift_id"], lr["gateway_connected_on"]))
    co_["gw"] = [bool(conn.get(l)) and conn[l] <= d for l, d in zip(co_["lift_id"], co_["job_date"])]
    ec = _csv(target, "gateway_event_codes.csv")
    amap = {c: grp.index(g) for c, g in zip(ec["event_code"], ec["cause_group"]) if g in grp}
    ev = _csv(target, "gateway_events_2023_2025.csv")
    ev = ev[ev["event_code"].isin(amap)]
    ev_t = pd.to_datetime(ev["event_time_utc"]).dt.tz_localize("UTC")
    evs = pd.DataFrame({"lift_id": ev["lift_id"].values, "t": ev_t.values.astype("datetime64[s]").astype(np.int64),
                        "a": ev["event_code"].map(amap).values}).sort_values(["lift_id", "t"])
    by_lift = {l: (g["t"].values, g["a"].values) for l, g in evs.groupby("lift_id")}
    a = np.full(len(co_), 3)
    for j, (lift, rep, gw) in enumerate(zip(co_["lift_id"], co_["callout_reported_local"], co_["gw"])):
        if not gw or lift not in by_lift:
            continue
        t = int(dt.datetime.strptime(rep, "%Y-%m-%d %H:%M:%S").replace(tzinfo=LON).timestamp())
        ts_, as_ = by_lift[lift]
        i = np.searchsorted(ts_, t, side="right") - 1
        if i >= 0 and t - ts_[i] <= WINDOW_H * 3600:
            a[j] = as_[i]
    co_["a"] = a
    co = []
    for d in range(ND):
        for yr in core.YEARS:
            s = co_[(co_["d"] == d) & (co_["yr"] == yr)]
            g = s[s["gw"]]
            tab = np.zeros((4, 4, 4))
            np.add.at(tab, (g["t"].values, g["p"].values, g["a"].values), 1.0)
            o = s[~s["gw"]]
            tab2 = np.zeros((4, 4))
            np.add.at(tab2, (o["t"].values, o["p"].values), 1.0)
            ncall = int(D["vis"][(D["d"] == d) & (D["yr"] == yr), 0].sum())
            assert ncall == len(s)
            co.append({"d": d, "yr": yr, "tab": tab, "ncall": ncall, "tab2": tab2})
    return co, co_


def schedule(target):
    ws = load_workbook(os.path.join(target, "visit_schedule_2026.xlsx"), data_only=True).active
    rows = [r for r in ws.iter_rows(min_row=5, values_only=True) if r[0] in core.DEPOTS]
    assert [r[0] for r in rows] == list(core.DEPOTS)
    a = np.array([[float(x) for x in r[1:9]] for r in rows])
    return {"jobs": a[:, 0:5], "visits": a[:, 5], "calls": a[:, 6], "gateway": a[:, 7]}


def roster(target):
    ws = load_workbook(os.path.join(target, "roster_budget_2026.xlsx"), data_only=True).active
    rows = {r[0]: r[2] for r in ws.iter_rows(min_row=5, values_only=True) if r[0] in core.DEPOTS}
    return np.array([float(rows[m]) for m in core.DEPOTS])


def read(target):
    code = depots(target)
    D, ts, dd = days(target, code)
    co, _ = callouts(target, code, dd, D)
    sched = schedule(target)
    line = roster(target) * 1760.0
    return D, co, sched, line


def same(W, D, co, sched):
    """Every array the estimators read, equal to the world's bit for bit. Returns the list of arrays that are not."""
    bad = []
    Dw = W["D"]
    for k in ("y", "drive", "cnt", "vis", "man", "alloc", "last", "d", "yr", "sites"):
        if Dw[k].shape != D[k].shape or not np.array_equal(Dw[k], D[k]):
            bad.append("D." + k)
    m = Dw["man"]
    if not np.array_equal(Dw["man_alloc"][m], D["man_alloc"][m]):
        bad.append("D.man_alloc")
    for cw, cp in zip(W["co"], co):
        for k in ("tab", "tab2", "ncall"):
            if not np.array_equal(np.asarray(cw[k]), np.asarray(cp[k])):
                bad.append("co.%s.%d.%d" % (k, cw["d"], cw["yr"]))
    for k in ("jobs", "visits", "calls", "gateway"):
        if not np.array_equal(W["sched"][k], sched[k]):
            bad.append("sched." + k)
    return bad
