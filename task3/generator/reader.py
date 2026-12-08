"""Read target/ back into core.py's arrays, from the shipped files alone: the counter record as core.py's cells and
the check log as core.py's D (columns corridor, band, uniformed, stop order, hours into the sweep, riders checked,
riders with no valid fare), plus the filed constants (the plan's changes and its factor, average fare, stops, cost).

The conforming is the reflex every route performs: out-of-service runs set aside, a re-posted upload dropped (the
first load is the record), route numbers mapped through the route register, May's split rows summed, the sensor type
read in either case, paper-keyed stop order read from "B" and "B+k", dress in either case.
"""
import os

import numpy as np
import pandas as pd
import openpyxl

NAMES = ["Ashby", "Brook", "Calder", "Dunmore", "Elm", "Fenner", "Garrow", "Holt"]
BANDS_APC = {"AM": 0, "MID": 1, "PM": 2, "EVE": 3}
BANDS_LOG = {"AM peak": 0, "Midday": 1, "PM peak": 2, "Evening": 3}
TYPES = {"A": 0, "B": 1, "C": 2, "D": 3}


def registers(target):
    rr = pd.read_csv(os.path.join(target, "route_register.csv"), dtype=str, keep_default_na=False)
    rr = rr[rr["corridor"] != ""]
    to_new, corr = {}, {}
    for _, x in rr.iterrows():
        new = int(x["route"])
        to_new[new] = new
        if x["previous_route"]:
            to_new[int(x["previous_route"])] = new
        corr[new] = NAMES.index(x["corridor"])
    sr = pd.read_csv(os.path.join(target, "stop_register.csv"), dtype=str, keep_default_na=False)
    phys = {(int(r_), int(c)): int(s) - 1 for r_, c, s in zip(sr["route"], sr["stop_code"], sr["stop_seq_dir0"])}
    nstops = sr.groupby("route").size()
    S = {int(k): int(v) for k, v in nstops.items()}
    fl = pd.read_csv(os.path.join(target, "fleet_sensor_register.csv"))
    dt_ = fl.groupby("apc_sensor_type")["doors"].agg(["min", "max"])
    assert (dt_["min"] == dt_["max"]).all(), "doors differ within a sensor type"
    doors = {TYPES[t]: int(v) for t, v in dt_["min"].items()}
    return dict(to_new=to_new, corr=corr, phys=phys, S=S, doors=doors)


def counters(target, reg=None, keep_dups=False, keep_deadhead=False, raw_routes=False):
    """core.py's cells from the counter record: one per (route, direction, band, sensor type, month). The keep_ and
    raw_ switches are the mess left in (checks.py): re-posted uploads, out-of-service runs, route numbers unmapped."""
    reg = reg or registers(target)
    a = pd.read_csv(os.path.join(target, "apc_stop_counts_2026.csv"), dtype={"load_id": str, "in_service": str,
                                                                             "sensor_type": str})
    info = {"rows": len(a)}
    if not keep_deadhead:
        info["out_of_service_rows"] = int((a["in_service"] == "N").sum())
        a = a[a["in_service"] == "Y"]
    a = a.assign(vt=a["sensor_type"].str.upper().map(TYPES), band=a["time_band"].map(BANDS_APC),
                 month=a["service_month"].str[5:7].astype(int) - 1)
    key = ["service_month", "route", "direction_id", "band", "vt", "stop_seq"]
    if not keep_dups:
        first = a.groupby(["service_month", "route", "direction_id", "band", "vt"])["load_id"].transform("min")
        info["reposted_rows"] = int((a["load_id"] != first).sum())
        a = a[a["load_id"] == first]
    assert keep_deadhead or keep_dups or not a.duplicated(key).any()
    a = a.assign(rt=a["route"] if raw_routes else a["route"].map(reg["to_new"]))
    g = a.groupby(["rt", "direction_id", "band", "vt", "month", "stop_seq"], sort=True).agg(
        trips=("trips", "sum"), on=("pass_on", "sum"), off=("pass_off", "sum"), code=("stop_code", "first")).reset_index()
    cells = []
    for (rt, d, b, t, mo), x in g.groupby(["rt", "direction_id", "band", "vt", "month"], sort=True):
        x = x.sort_values("stop_seq")
        n = x["trips"].unique()
        assert len(n) == 1
        stop = np.array([reg["phys"][(reg["to_new"][int(rt)], int(c))] for c in x["code"]])
        cells.append(dict(route=int(rt), d=int(d), band=int(b), vt=int(t), month=int(mo), n=int(n[0]),
                          on=x["on"].to_numpy(float), off=x["off"].to_numpy(float), stop=stop, doors=reg["doors"][int(t)]))
    info["cells"] = len(cells)
    info["stop_rows"] = int(sum(len(c["on"]) for c in cells))
    return cells, info


def seq(s):
    s = str(s)
    if s == "B":
        return 0
    if s.startswith("B+"):
        return int(s[2:])
    return int(s)


def checks(target, reg=None):
    """core.py's D (seven columns) from the check log, in file order, with each row's sweep and whether it was keyed
    from a paper sheet."""
    reg = reg or registers(target)
    c = pd.read_csv(os.path.join(target, "inspection_checks_2024_2026.csv"), dtype={"ride_stop_seq": str})
    i = c["route"].map(reg["to_new"]).map(reg["corr"])
    assert i.notna().all()
    D = np.column_stack([i.to_numpy(float), c["time_band"].map(BANDS_LOG).to_numpy(float),
                         (c["team_dress"].str.upper() == "U").to_numpy(float),
                         c["ride_stop_seq"].map(seq).to_numpy(float), c["min_since_sweep_start"].to_numpy(float) / 60.0,
                         c["riders_checked"].to_numpy(float), c["riders_no_valid_fare"].to_numpy(float)])
    info = {"rows": len(c), "paper_rows": int((c["entry"] == "PAPER").sum()), "riders_checked": int(c["riders_checked"].sum()),
            "no_valid_fare": int(c["riders_no_valid_fare"].sum()), "sweeps": int(c["sweep_ref"].nunique())}
    return D, info, c["sweep_ref"].to_numpy(str), (c["entry"] == "PAPER").to_numpy()


def _sheet(path, name):
    ws = openpyxl.load_workbook(path, data_only=True)[name]
    return [r_ for r_ in ws.iter_rows(values_only=True)]


PLAN_TREND, PLAN_ELAST = 0.012, 0.40      # the plan's Planning basis sheet: 1.2 per cent underlying growth, 0.40
MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
               "November", "December"]


def _minutes(t):
    h, m = t.split(":")
    return 60 * int(h) + int(m)


def timetable(target):
    """The 2026 weekday timetable by route: trips and the scheduled running time (departs to arrives, minutes) of each
    direction and time band; every trip of a direction and band runs the same time."""
    t = pd.read_csv(os.path.join(target, "weekday_timetable_2026.csv"), dtype=str)
    t = t.assign(rt=t["arrives"].map(_minutes) - t["departs"].map(_minutes), band=t["time_band"].map(BANDS_LOG))
    out = {}
    for (route, d, b), g in t.groupby(["route", "direction", "band"]):
        assert g["rt"].nunique() == 1, (route, d, b)
        x = out.setdefault(int(route), {"n": {}, "rt": {}})
        x["n"][(d, int(b))] = len(g)
        x["rt"][(d, int(b))] = int(g["rt"].iloc[0])
    return out, len(t)


def plan_changes(target):
    """The plan's timetable changes, one per corridor route: route, corridor index, the month it takes effect, and
    either trips each way in a time band or minutes on every trip."""
    out = []
    on = False
    for r_ in _sheet(os.path.join(target, "service_plan_2027.xlsx"), "Timetable changes"):
        if r_ and r_[0] == "Route":
            on = True
            continue
        if on and r_ and r_[0] is not None:
            day, month, year = str(r_[3]).split()
            assert day == "1" and year == "2027", r_
            tr = r_[5] is not None
            out.append(dict(route=int(r_[0]), c=NAMES.index(r_[1]), month=month, kind="trips" if tr else "minutes",
                            band=BANDS_LOG[r_[4]] if tr else -1, dn=int(r_[5]) if tr else 0,
                            dmin=0 if tr else int(r_[6])))
    return out


def _weekdays_2027():
    import datetime as dt
    n = [0] * 12
    d = dt.date(2027, 1, 1)
    while d.year == 2027:
        if d.weekday() < 5:
            n[d.month - 1] += 1
        d += dt.timedelta(days=1)
    return n


def plan_factor(plan, how="golden", rnd=True):
    """The 2027 boardings factor by corridor on the plan's Planning basis, to three decimals (rnd), from the 2026 weekday
    timetable and the plan's changes. how: golden (a change counted for the twelfths of 2027 from its month on),
    weekdays (the months weighted by their weekdays in 2027), full_year (every change for the whole year),
    trips_only (weekday trips for weekday service hours), route_avg (an added or withdrawn trip at the route's average
    running time), unweighted (the two routes' changes averaged plainly), no_trend (the growth left out), additive (the
    growth and the service change added rather than compounded)."""
    tt, changes, corr = plan["timetable"], plan["changes"], plan["corr"]
    wd = _weekdays_2027()
    hrs = {r_: sum(x["n"][g] * x["rt"][g] for g in x["n"]) / 60.0 for r_, x in tt.items() if r_ in corr}
    trips = {r_: float(sum(x["n"].values())) for r_, x in tt.items() if r_ in corr}
    dh = {r_: 0.0 for r_ in hrs}
    dt_ = {r_: 0.0 for r_ in hrs}
    for x in changes:
        i = MONTH_NAMES.index(x["month"])
        if how == "full_year":
            f = 1.0
        elif how == "weekdays":
            f = sum(wd[i:]) / float(sum(wd))
        else:
            f = (12 - i) / 12.0
        r_ = x["route"]
        T = tt[r_]
        if x["kind"] == "trips":
            if how == "route_avg":
                per = sum(T["n"][g] * T["rt"][g] for g in T["n"]) / float(sum(T["n"].values()))
                run = 2 * per
            else:
                run = sum(v for (d, b), v in T["rt"].items() if b == x["band"])
            dh[r_] += x["dn"] * run / 60.0 * f
            dt_[r_] += 2 * x["dn"] * f
        else:
            dh[r_] += x["dmin"] * trips[r_] / 60.0 * f
    s = np.zeros(len(NAMES))
    for c in range(len(NAMES)):
        rs = [r_ for r_ in hrs if corr[r_] == c]
        if how == "trips_only":
            s[c] = sum(dt_[r_] for r_ in rs) / sum(trips[r_] for r_ in rs)
        elif how == "unweighted":
            s[c] = np.mean([dh[r_] / hrs[r_] for r_ in rs])
        else:
            s[c] = sum(dh[r_] for r_ in rs) / sum(hrs[r_] for r_ in rs)
    f = 1 + PLAN_TREND + PLAN_ELAST * s if how == "additive" else (1.0 if how == "no_trend" else 1 + PLAN_TREND) * (1 + PLAN_ELAST * s)
    return np.round(f, 3) if rnd else f


def route_hours(plan):
    """Each corridor route's 2026 weekday service hours from the timetable."""
    return {r_: sum(x["n"][g] * x["rt"][g] for g in x["n"]) / 60.0 for r_, x in plan["timetable"].items()
            if r_ in plan["corr"]}


def filed(target):
    """The plan's factor, finance's average fare, the stops covered and the corridor cost, by corridor (NAMES order),
    and the recoverable share from the policy's funding rule."""
    def table(rows, first="Corridor"):
        out = {}
        on = False
        for r_ in rows:
            if r_ and r_[0] == first:
                on = True
                continue
            if on and r_ and r_[0] in NAMES:
                out[r_[0]] = r_
        return out
    tt, ntrips = timetable(target)
    reg = registers(target)
    plan = dict(timetable=tt, changes=plan_changes(target), corr=reg["corr"], trips=ntrips)
    co = table(_sheet(os.path.join(target, "cost_schedule_2027.xlsx"), "Program cost 2027"))
    fa = table(_sheet(os.path.join(target, "cost_schedule_2027.xlsx"), "Average fare 2026"))
    growth = plan_factor(plan)
    fare = np.array([float(fa[n][1]) for n in NAMES])
    stops = np.array([int(co[n][2]) for n in NAMES])
    team = np.array([float(co[n][1]) for n in NAMES])
    per_stop = np.array([float(co[n][3]) for n in NAMES])
    cost = team + per_stop * stops
    assert np.allclose(cost, [float(co[n][5]) for n in NAMES], atol=0.051)
    return dict(growth=growth, fare=fare, stops=stops, cost=cost, rho=0.60, plan=plan)


def read_all(target):
    reg = registers(target)
    cells, ci = counters(target, reg)
    D, di, sweeps, paper = checks(target, reg)
    corr = {rt: reg["corr"][new] for rt, new in reg["to_new"].items()}
    # stops covered: the corridor routes' stops in the stop register
    stops_reg = np.zeros(8, int)
    for rt, s in reg["S"].items():
        stops_reg[corr[rt]] += s
    return dict(cells=cells, D=D, sweeps=sweeps, paper=paper, corr=corr, reg=reg, filed=filed(target), stops_register=stops_reg,
                info={"counters": ci, "checks": di})
