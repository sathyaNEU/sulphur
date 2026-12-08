"""The commission's system exports in target/, written from core.py's arrays (world.py) with the texture the systems
leave in them:

  apc_stop_counts_2026.csv            passenger counting system: monthly stop summaries by route, direction, time
                                      band and sensor type, calendar 2026 (core.py's W["cells"], one row per stop)
  inspection_checks_2024_2026.csv     inspection handhelds: one row per team, vehicle and stop (core.py's D)
  fleet_sensor_register.csv           fleet engineering: the 160 buses, their doors and counting sensors
  stop_register.csv                   service planning: every stop of the sixteen corridor routes, both spellings
  route_register.csv                  service planning: the network's routes, old and new numbers, corridors
  fare_ledger_2026.csv                fare products: units and revenue by month, outlet and product, network-wide
  on_time_performance_2026.csv        operations: punctuality by route and month (no result reads it)
  handheld_fault_log_2024_2026.csv    IT service desk: faults on the inspection handhelds (no result reads it)
  customer_feedback_2024_2026.csv     customer relations: feedback cases (no result reads it)
  network_map_2026.png                service planning: the corridor network as a schematic

Texture, each from the system that writes it: summary rows re-posted after two depot server outages (same key, a
second load id); route numbers changed at the spring service change on 3 May 2026, with both numbers in May's
summaries and on some paper sheets after it; checks written on paper on the days the inspection app was down and
keyed later (stop order as B, B+1 ..., whole minutes, dress in lower case at times); stop names spelt one way by the
counting system and another by the published stop list; runs out of service logged with zero passages and flag N;
sensor types in lower case before the March 2026 counting software release.
"""
import csv
import datetime as dt
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

import core  # noqa: E402
import world as WD  # noqa: E402

FILES = {"apc": "apc_stop_counts_2026.csv", "checks": "inspection_checks_2024_2026.csv",
         "fleet": "fleet_sensor_register.csv", "stops": "stop_register.csv", "routes": "route_register.csv",
         "ledger": "fare_ledger_2026.csv", "otp": "on_time_performance_2026.csv",
         "faults": "handheld_fault_log_2024_2026.csv", "feedback": "customer_feedback_2024_2026.csv",
         "map": "network_map_2026.png", "timetable": "weekday_timetable_2026.csv"}
DISTRACTORS = [FILES["otp"], FILES["faults"], FILES["feedback"]]
SEED = WD.SEED
MONTHS = ["2026-%02d" % (m + 1) for m in range(12)]
DUP_EPISODES = [(7, 2), (10, 1)]        # (month index, band): the nights a depot's summaries were posted twice


def _write(path, head, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\r\n")
    w.writerow(head)
    w.writerows(rows)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(buf.getvalue())


def route_label(R_, month_idx=None, date=None):
    """The number a route carried on a month or day: the old one before the spring change, the new one after."""
    if not R_["renumbered"]:
        return R_["new"]
    if date is not None:
        return R_["old"] if date < WD.CHANGE_DAY else R_["new"]
    return R_["old"] if month_idx < 4 else R_["new"]


# ------------------------------------------------------------------------------------------- the counter record
def apc_rows(w):
    """The counting system's monthly stop summaries, with its texture. Returns (rows, facts) where facts records
    every texture item for checks.py."""
    W = w["W"]
    routes = w["routes"]
    stops = w["stops"]
    q = np.random.default_rng(94_000 + SEED)
    load_no = {}
    rows = []
    facts = {"dups": 0, "deadhead_rows": 0, "may_split_cells": 0, "lower_case_rows": 0}

    def load_id(mo, route_no, second=False):
        key = (mo, route_no, second)
        if key not in load_no:
            day = 2 + int(q.integers(0, 4)) if not second else 9 + int(q.integers(0, 5))
            load_no[key] = "M%s%02d-%03d-%d" % (MONTHS[mo][2:4], mo + 1, route_no, 2 if second else 1)
        return load_no[key]

    def emit(c, route_no, n, on, off, flag="Y", second=False):
        R_ = routes[c["route"]]
        st = stops[c["route"]]
        out = []
        for j in range(len(c["stop"])):
            p = int(c["stop"][j])
            s = st[p]
            sensor = WD.SENSOR[c["vt"]]
            if c["month"] < 2:
                sensor = sensor.lower()
            out.append([MONTHS[c["month"]], route_no, c["d"], WD.BAND_CODE[c["band"]], sensor, j + 1, s["code"], s["apc"],
                        flag, int(n), int(on[j]), int(off[j]), load_id(c["month"], route_no, second)])
        return out

    # the deadhead groups: runs out of service logged at every stop with zero passages
    groups = sorted({(c["route"], c["d"], c["band"], c["month"]) for c in W["cells"]})
    dead = set(tuple(g) for g in (groups[i] for i in q.choice(len(groups), 34, replace=False)))
    dead_done = set()
    by_month = {mo: [] for mo in range(12)}
    for c in W["cells"]:
        R_ = routes[c["route"]]
        mo = c["month"]
        block = []
        if R_["renumbered"] and mo == 4:
            share = q.uniform(0.25, 0.45)
            n_old = int(q.binomial(c["n"], share))
            if 0 < n_old < c["n"]:
                p = n_old / c["n"]
                on_old = q.binomial(c["on"].astype(int), p)
                off_old = q.binomial(c["off"].astype(int), p)
                block += emit(c, R_["old"], n_old, on_old, off_old)
                block += emit(c, R_["new"], c["n"] - n_old, c["on"] - on_old, c["off"] - off_old)
                facts["may_split_cells"] += 1
            else:
                block += emit(c, R_["old"] if n_old == c["n"] else R_["new"], c["n"], c["on"], c["off"])
        else:
            block += emit(c, route_label(R_, mo), c["n"], c["on"], c["off"])
        g = (c["route"], c["d"], c["band"], mo)
        if g in dead and g not in dead_done:
            dead_done.add(g)
            nd = int(q.integers(1, 5))
            z = np.zeros(len(c["stop"]))
            block += emit(c, route_label(R_, mo) if not (R_["renumbered"] and mo == 4) else R_["new"], nd, z, z, flag="N")
            facts["deadhead_rows"] += len(c["stop"])
        by_month[mo].append((c, block))
    # two nights a depot's server re-posted one band of a month's summaries for one route
    dup_routes = {}
    for mo, band in DUP_EPISODES:
        cand = sorted({c["route"] for c, _ in by_month[mo] if c["band"] == band})
        dup_routes[(mo, band)] = int(q.choice(cand))
    for mo in range(12):
        tail = []
        for c, block in by_month[mo]:
            rows += block
            for (m2, band), k in dup_routes.items():
                if m2 == mo and c["band"] == band and c["route"] == k:
                    for r_ in block:
                        if r_[8] == "Y":
                            rr = list(r_)
                            rr[12] = load_id(mo, rr[1], second=True)
                            tail.append(rr)
        rows += tail
        facts["dups"] += len(tail)
    facts["dup_routes"] = {"%d:%d" % kv[0]: kv[1] for kv in dup_routes.items()}
    facts["lower_case_rows"] = sum(1 for r_ in rows if r_[4].islower())
    rows.sort(key=lambda r_: (r_[0], str(r_[1]).zfill(3), r_[2], WD.BAND_CODE.index(r_[3]), r_[4].upper(), r_[8] != "Y",
                              r_[12], r_[5]))
    return rows, facts


APC_HEAD = ["service_month", "route", "direction_id", "time_band", "sensor_type", "stop_seq", "stop_code",
            "stop_name", "in_service", "trips", "pass_on", "pass_off", "load_id"]


# --------------------------------------------------------------------------------------------- the check log
def check_rows(w):
    G = w["G"]
    D = G["Dw"]
    S = WD.sweeps()
    C = WD.check_record()
    routes = w["routes"]
    stops = w["stops"]
    q = np.random.default_rng(95_000 + SEED)
    allday = C["allday"]
    rows = []
    facts = {"paper_rows": 0, "paper_old_route": 0}
    ride = S["ride"]
    first = np.r_[0, np.flatnonzero(np.diff(ride)) + 1]
    paper_old = {}
    for j0, j1 in zip(first, np.r_[first[1:], len(ride)]):
        rid = int(ride[j0])
        s = int(S["sweep"][j0])
        c = int(s // 100000)
        d_idx = C["date_of"][s]
        date = allday[d_idx]
        paper = d_idx in C["outage"]
        k = C["r_route"][rid]
        R_ = routes[k]
        rn = route_label(R_, date=date)
        if paper and R_["renumbered"] and date >= WD.CHANGE_DAY:
            if s not in paper_old:
                paper_old[s] = bool(q.random() < 0.4)
            if paper_old[s]:
                rn = R_["old"]
        u = int(D[j0, 2])
        team = C["team_of"][s] if u else C["pair_of"][s]
        ref = "%s-%s%d" % (date.strftime("%y%m%d"), WD.NAMES[c][:3].upper(), C["seq_of"][s])
        for j in range(j0, j1):
            kk = int(D[j, 3])
            pos = C["r_j0"][rid] + kk
            phys = pos if C["r_dir"][rid] == 0 else R_["S"] - 1 - pos
            stop = stops[k][phys]["pub"]
            mins = D[j, 4] * 60.0
            if paper:
                seq = "B" if kk == 0 else "B+%d" % kk
                mtxt = "%d" % int(np.floor(mins + 0.5))
                dress = ("U" if u else "P") if q.random() < 0.6 else ("u" if u else "p")
                facts["paper_rows"] += 1
                facts["paper_old_route"] += int(rn == R_["old"] and R_["renumbered"] and date >= WD.CHANGE_DAY)
                entry = "PAPER"
            else:
                seq = "%d" % kk
                mtxt = "%.2f" % mins
                dress = "U" if u else "P"
                entry = "HH"
            rows.append([date.isoformat(), ref, team, dress, rn, WD.BAND_LABEL[int(D[j, 1])], C["r_veh"][rid], stop, seq,
                         mtxt, int(D[j, 5]), int(D[j, 6]), entry, int(j)])
    rows.sort(key=lambda r_: (r_[0], r_[1], float(r_[9]), r_[2], r_[13]))
    order = [r_[13] for r_ in rows]
    for r_ in rows:
        del r_[13]
    return rows, facts, order


CHECK_HEAD = ["check_date", "sweep_ref", "team_id", "team_dress", "route", "time_band", "vehicle", "stop_name",
              "ride_stop_seq", "min_since_sweep_start", "riders_checked", "riders_no_valid_fare", "entry"]


# ------------------------------------------------------------------------------------------- registers
OTHER_ROUTES = 25


def network_routes(w):
    """The sixteen corridor routes and the rest of the commission's bus network (no corridor)."""
    q = np.random.default_rng(96_000 + SEED)
    taken = {R_["old"] for R_ in w["routes"]} | {R_["new"] for R_ in w["routes"]}
    pool = [x for x in range(1, 99) if x not in taken] + [x for x in range(190, 260) if x not in taken]
    others = sorted(int(x) for x in q.choice(pool, OTHER_ROUTES, replace=False))
    kinds = ["local", "community", "express", "school special"]
    oth = [dict(new=x, old=x, renumbered=False, corridor="", kind=str(q.choice(kinds, p=[0.6, 0.2, 0.15, 0.05])))
           for x in others]
    return oth


def fleet_rows(w):
    return [[d["fleet_no"], d["model"], d["doors"], d["built"], d["depot"], WD.SENSOR[d["type"]], d["installed"]]
            for d in w["fleet"]["rows"]]


def stop_rows(w):
    out = []
    for R_ in sorted(w["routes"], key=lambda R_: R_["new"]):
        for s in w["stops"][R_["k"]]:
            out.append([R_["new"], R_["old"] if R_["renumbered"] else "", s["seq"], s["code"], s["pub"], s["apc"]])
    return out


def route_rows(w):
    oth = network_routes(w)
    rows = []
    kind = {"radial": "radial", "through": "crosstown", "feeder": "feeder"}
    for R_ in w["routes"]:
        st = w["stops"][R_["k"]]
        street = WD.STREET[R_["corridor"]]
        if R_["kind"] == "through":
            name = "%s Crosstown" % street.rsplit(" ", 1)[0]
        else:
            name = "%s - %s" % (street, st[-1]["pub"].split(" Bay ")[0])
        rows.append([R_["new"], R_["old"] if R_["renumbered"] else "", "2026-05-03" if R_["renumbered"] else "",
                     R_["corridor"], kind[R_["kind"]], name])
    q = np.random.default_rng(97_000 + SEED)
    for o in oth:
        a, b = q.choice(WD.CROSS, 2, replace=False)
        rows.append([o["new"], "", "", "", o["kind"], "%s - %s" % (a, b)])
    rows.sort(key=lambda r_: int(r_[0]))
    return rows


# ------------------------------------------------------------------------------------------- weekday timetable
TT_HEAD = ["trip_id", "route", "direction", "time_band", "departs", "arrives", "block"]
# departure windows of the four time bands (PCS-2 section 2.1), minutes after midnight; the evening's last departure
# leaves by 23:40
TT_WINDOW = [(360, 540), (540, 900), (900, 1110), (1110, 1420)]


def place(stop):
    """The place a direction is named by: the terminal, exchange or station at a route's end, else the cross street."""
    pub = stop["pub"]
    if " Bay " in pub:
        return pub.split(" Bay ")[0]
    return pub.split(" at ", 1)[1]


def hhmm(m):
    return "%02d:%02d" % (m // 60, m % 60)


def timetable_rows(w):
    """The 2026 weekday timetable as the scheduling system exports it: one row per weekday trip, core.py's trips by
    route, direction and band (plan n) each running core.py's scheduled time (plan rt) from first stop to last;
    departures spread through the band on the scheduler's own stream; vehicle blocks chained trip to trip at the ends
    with a layover of six minutes or more."""
    PL = w["G"]["plan"]
    n, rt = PL["n"], PL["rt"]
    q = np.random.default_rng(105_000 + SEED)
    rows = []
    for R_ in sorted(w["routes"], key=lambda R_: R_["new"]):
        k = R_["k"]
        st = w["stops"][k]
        dname = ["To " + place(st[-1]), "To " + place(st[0])]
        trips = []
        for d in (0, 1):
            for b in range(core.B):
                lo, hi = TT_WINDOW[b]
                m = int(n[k, d, b])
                h = (hi - lo) / float(m)
                off = q.uniform(0.15, 0.85) * h
                for i in range(m):
                    dep = int(lo + off + i * h + q.integers(-2, 3))
                    dep = min(max(dep, lo), hi - 1)
                    trips.append(dict(d=d, b=b, dep=dep, arr=dep + int(rt[k, d, b])))
        trips.sort(key=lambda t: (t["dep"], t["d"]))
        blocks = []                                   # each block: [last direction, free from]
        for t in trips:
            pick = None
            for j, bl in enumerate(blocks):
                if bl[0] != t["d"] and bl[1] + 6 <= t["dep"]:
                    pick = j
                    break
            if pick is None:
                blocks.append([t["d"], t["arr"]])
                pick = len(blocks) - 1
            else:
                blocks[pick] = [t["d"], t["arr"]]
            t["blk"] = pick + 1
        for t in sorted(trips, key=lambda t: (t["d"], t["dep"])):
            rows.append([None, R_["new"], dname[t["d"]], WD.BAND_LABEL[t["b"]], hhmm(t["dep"]), hhmm(t["arr"]),
                         "%d-%02d" % (R_["new"], t["blk"])])
    for i, r_ in enumerate(rows):
        r_[0] = "WK26-%05d" % (10001 + 7 * i)
    return rows


# ------------------------------------------------------------------------------------------- fare ledger
PRODUCTS = [("AM-M", "Adult monthly pass", 112.00), ("YT-M", "Youth monthly pass", 84.00),
            ("SR-M", "Senior monthly pass", 56.00), ("PP-M", "Post-secondary term pass (per month)", 71.50),
            ("10R", "10-ride ticket book", 30.50), ("DAY", "Day pass", 9.75), ("SGL", "Single ride ticket", 3.40),
            ("MOB", "Mobile single ride", 3.25), ("ACC-M", "Access pass", 28.00)]
OUTLETS = [("CC01", "Customer centre, Harrowmere Centre Terminal"), ("CC02", "Customer centre, Northgate Exchange"),
           ("TVM-HC", "Ticket machines, Harrowmere Centre Terminal"), ("TVM-US", "Ticket machines, Union Square"),
           ("TVM-RS", "Ticket machines, Riverside Station"), ("TVM-WB", "Ticket machines, Westbrook Exchange"),
           ("WEB", "Online store"), ("APP", "Mobile app"), ("R114", "Retail agent 114, Eastview Mall pharmacy"),
           ("R122", "Retail agent 122, College Park convenience"), ("R131", "Retail agent 131, Lakeview grocer"),
           ("R147", "Retail agent 147, Garrow Drive variety"), ("R158", "Retail agent 158, Kerr Street pharmacy"),
           ("SCH", "School board bulk orders"), ("UNI", "College and university bulk orders")]


def ledger_rows():
    q = np.random.default_rng(98_000 + SEED)
    rows = []
    season = np.array([1.04, 1.02, 1.0, 0.98, 0.95, 0.9, 0.84, 0.86, 1.08, 1.06, 1.03, 0.94])
    for mo in range(12):
        for oc, on in OUTLETS:
            if oc == "R131" and mo >= 8:
                continue                                    # the Lakeview agent closed at the end of August
            for pc, pn, price in PRODUCTS:
                if oc == "APP" and pc not in ("MOB", "DAY"):
                    continue
                if oc in ("SCH",) and pc not in ("YT-M",):
                    continue
                if oc in ("UNI",) and pc not in ("PP-M",):
                    continue
                if pc == "MOB" and oc != "APP":
                    continue
                if oc.startswith("TVM") and pc in ("SR-M", "ACC-M", "PP-M"):
                    continue
                if oc.startswith("R") and pc in ("ACC-M", "PP-M"):
                    continue
                base = {"AM-M": 900, "YT-M": 520, "SR-M": 300, "PP-M": 260, "10R": 1400, "DAY": 800, "SGL": 9000,
                        "MOB": 30000, "ACC-M": 160}[pc]
                scale = {"CC": 1.6, "TV": 1.3, "WE": 2.2, "AP": 1.0, "R1": 0.35, "SC": 6.0, "UN": 9.0}[oc[:2]]
                if pc in ("YT-M", "PP-M") and mo in (6, 7):
                    scale *= 0.35
                units = int(q.poisson(base * scale * season[mo] * q.lognormal(0, 0.18)))
                pr = price if not (pc == "AM-M" and mo >= 6) else 115.00       # the July 2026 fare change
                if pc == "SGL" and mo >= 6:
                    pr = 3.50
                if units == 0:
                    continue
                rows.append([MONTHS[mo], oc, on, pc, pn, units, "%.2f" % (units * pr)])
                if q.random() < 0.06 and pc.endswith("-M"):
                    ru = int(q.integers(1, 6))
                    rows.append([MONTHS[mo], oc, on, pc, pn + " (refund)", -ru, "%.2f" % (-ru * pr)])
        cash = q.normal(412000, 26000) * season[mo]
        rows.append([MONTHS[mo], "FBX", "Farebox deposits, all garages", "CASH", "Cash fares", "", "%.2f" % cash])
    # a late adjustment posted after the December close
    rows.append(["2026-12", "WEB", "Online store", "AM-M", "Adult monthly pass (adjustment)", -14, "%.2f" % (-14 * 115.0)])
    return rows


LEDGER_HEAD = ["sales_month", "outlet_code", "outlet", "product_code", "product", "units_sold", "revenue_cad"]


# ------------------------------------------------------------------------------------------- distractors
def otp_rows(w):
    q = np.random.default_rng(99_000 + SEED)
    rows = []
    allr = [(R_["new"], R_["old"], R_["renumbered"]) for R_ in w["routes"]] + [(o["new"], o["old"], False)
                                                                              for o in network_routes(w)]
    for mo in range(12):
        for new, old, ren in sorted(allr):
            rn = old if (ren and mo < 4) else new
            sched = int(q.integers(600, 4200))
            missed = int(q.binomial(sched, 0.006))
            op = sched - missed
            late = q.beta(3, 22)
            early = q.beta(1.2, 40)
            rows.append([MONTHS[mo], rn, sched, op, "%.1f" % (100 * (1 - late - early)), "%.1f" % (100 * early),
                         "%.1f" % (100 * late)])
    return rows


OTP_HEAD = ["service_month", "route", "trips_scheduled", "trips_operated", "on_time_pct", "early_pct", "late_pct"]


def fault_rows(w):
    C = WD.check_record()
    q = np.random.default_rng(100_000 + SEED)
    devices = ["HH-%04d" % x for x in sorted(q.choice(np.arange(1000, 9999), 28, replace=False))]
    rows = []
    allday = C["allday"]
    kinds = [("Battery will not hold charge", "Battery replaced"), ("Screen cracked", "Unit swapped"),
             ("Card reader not reading", "Reader cleaned"), ("App crashes on sync", "App reinstalled"),
             ("Will not power on", "Unit returned to vendor"), ("Printer jams", "Printer replaced"),
             ("GPS position wrong", "Settings reset")]
    for d in sorted(C["outage"]):
        day = allday[d]
        rows.append([day, "ALL", "Inspection app unavailable (server)", "Paper sheets issued; keyed by office staff"])
    for _ in range(330):
        day = allday[int(q.integers(0, len(allday)))]
        f, res = kinds[int(q.choice(len(kinds), p=[0.24, 0.1, 0.16, 0.22, 0.08, 0.12, 0.08]))]
        rows.append([day, str(q.choice(devices)), f, res])
    rows.sort(key=lambda r_: (r_[0], r_[1]))
    out = []
    no = 40211
    for day, dev, f, res in rows:
        no += int(q.integers(1, 40))
        closed = day + dt.timedelta(int(q.integers(0, 6)))
        out.append(["INC%d" % no, day.isoformat(), dev, f, res, closed.isoformat()])
    return out


FAULT_HEAD = ["ticket", "opened", "asset_tag", "fault", "resolution", "closed"]


def feedback_rows(w):
    C = WD.check_record()
    q = np.random.default_rng(101_000 + SEED)
    allday = C["allday"]
    cats = [("Service", "Bus late or did not arrive"), ("Service", "Bus full, passed by"), ("Service", "Route change"),
            ("Operator", "Courtesy"), ("Operator", "Driving"), ("Vehicle", "Cleanliness"), ("Vehicle", "Heating or air"),
            ("Accessibility", "Ramp or kneeling"), ("Fares", "Ticket machine"), ("Fares", "Pass not received"),
            ("Fare inspection", "Officer conduct"), ("Fare inspection", "Penalty dispute"),
            ("Stops", "Shelter or signage"), ("Compliment", "Operator")]
    p = np.array([0.19, 0.08, 0.04, 0.09, 0.07, 0.06, 0.04, 0.03, 0.06, 0.04, 0.05, 0.07, 0.06, 0.12])
    routes = [R_ for R_ in w["routes"]]
    rows = []
    no = 1_208_000
    for d in range(len(allday)):
        for _ in range(int(q.poisson(4.1))):
            cat, sub = cats[int(q.choice(len(cats), p=p / p.sum()))]
            day = allday[d]
            if q.random() < 0.55:
                R_ = routes[int(q.integers(0, 16))]
                rn = route_label(R_, date=day)
            else:
                rn = ""
            no += int(q.integers(1, 9))
            status = "Closed" if day < dt.date(2026, 12, 1) or q.random() < 0.5 else "Open"
            rows.append(["CR-%d" % no, day.isoformat(), str(q.choice(["Phone", "Web form", "Email", "Social media"],
                                                                         p=[0.38, 0.4, 0.14, 0.08])),
                         rn, cat, sub, status])
    return rows


FEEDBACK_HEAD = ["case_no", "received", "channel", "route", "category", "subcategory", "status"]


# ------------------------------------------------------------------------------------------- the map
def network_map(w, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    q = np.random.default_rng(102_000 + SEED)
    fig, ax = plt.subplots(figsize=(9.5, 7.2), dpi=110)
    col = ["#1f5fa8", "#c2410c", "#0f766e", "#7c3aed", "#b91c1c", "#4d7c0f", "#a16207", "#0e7490"]
    ang = np.linspace(0, 2 * np.pi, 9)[:-1] + 0.2
    for c, nm in enumerate(WD.NAMES):
        two = [R_ for R_ in w["routes"] if R_["c"] == c]
        a = ang[c]
        for j, R_ in enumerate(two):
            off = (j - 0.5) * 0.09
            L = 0.55 + 0.03 * R_["S"] / 4
            x = np.array([0.0, L * np.cos(a + off)]) + (0.25 * np.cos(a + 1.3) if R_["kind"] == "through" else 0)
            y = np.array([0.0, L * np.sin(a + off)]) + (0.25 * np.sin(a + 1.3) if R_["kind"] == "through" else 0)
            ax.plot(x, y, color=col[c], lw=2.6 if j == 0 else 1.6, solid_capstyle="round")
            ax.text(x[1] * 1.06, y[1] * 1.06, str(R_["new"]), color=col[c], fontsize=8.5, ha="center", va="center",
                    fontweight="bold")
        ax.text(0.42 * np.cos(a), 0.42 * np.sin(a) + 0.05, WD.STREET[nm], color=col[c], fontsize=8.5, ha="center",
                rotation=0, zorder=6, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9))
    ax.scatter([0], [0], s=160, color="#222222", zorder=5)
    ax.text(0.04, -0.07, "Harrowmere Centre Terminal", fontsize=8.5, zorder=6,
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9))
    for t, (x, y) in zip(["Northgate Exchange", "Eastview Mall", "Westbrook Exchange", "Riverside Station"],
                         [(0.1, 1.05), (1.0, -0.2), (-1.05, 0.1), (-0.2, -1.0)]):
        ax.scatter([x], [y], s=50, color="#555555", zorder=4)
        ax.text(x + 0.03, y + 0.03, t, fontsize=7.5, color="#333333")
    ax.set_xlim(-1.35, 1.35)
    ax.set_ylim(-1.2, 1.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Corridor network, routes as numbered from the 3 May 2026 service change", fontsize=10.5, loc="left")
    fig.text(0.01, 0.01, "Schematic, not to scale. Service Planning, May 2026.", fontsize=7, color="#555555")
    fig.savefig(path, metadata={"Software": None}, dpi=110)
    plt.close(fig)


def write_all(target, w=None):
    w = w or WD.world()
    os.makedirs(target, exist_ok=True)
    apc, fa = apc_rows(w)
    _write(os.path.join(target, FILES["apc"]), APC_HEAD, apc)
    chk, fc, order = check_rows(w)
    _write(os.path.join(target, FILES["checks"]), CHECK_HEAD, chk)
    _write(os.path.join(target, FILES["fleet"]), ["fleet_no", "model", "doors", "year_built", "depot",
                                                  "apc_sensor_type", "apc_installed"], fleet_rows(w))
    _write(os.path.join(target, FILES["stops"]), ["route", "previous_route", "stop_seq_dir0", "stop_code", "stop_name",
                                                  "apc_stop_name"], stop_rows(w))
    _write(os.path.join(target, FILES["routes"]), ["route", "previous_route", "number_changed", "corridor",
                                                   "route_type", "route_name"], route_rows(w))
    _write(os.path.join(target, FILES["ledger"]), LEDGER_HEAD, ledger_rows())
    _write(os.path.join(target, FILES["otp"]), OTP_HEAD, otp_rows(w))
    _write(os.path.join(target, FILES["faults"]), FAULT_HEAD, fault_rows(w))
    _write(os.path.join(target, FILES["feedback"]), FEEDBACK_HEAD, feedback_rows(w))
    network_map(w, os.path.join(target, FILES["map"]))
    _write(os.path.join(target, FILES["timetable"]), TT_HEAD, timetable_rows(w))
    return dict(apc=fa, checks=fc, order=order, n_apc=len(apc), n_checks=len(chk))


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/s/600450412323/scratchpad/b3/target"
    P = write_all(out)
    print({k: v for k, v in P.items() if k != "order"})
