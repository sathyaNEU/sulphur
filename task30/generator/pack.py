"""Corvane Lift Services' system exports, written around core.py's world. core.simulate() holds every engineer-day
(its paid hours in hundredths, its drive in whole minutes, its jobs and site visits by kind, its basis, its hours by
kind) and every call-out's three records of cause as counts by depot and year; this file expands them into the rows
the four systems write and never redraws them:

  field service system   job_register_2023_2025.csv (one row per job), timesheet_job_lines_2023_2025.csv (one line per
                         job per engineer-day, hours in hundredths), the job kinds and close codes it keeps
  stores                 stores_transactions_2023_2025.csv, parts_catalogue.csv
  telematics             vehicle_daily_summary_2023_2025.csv (drive in whole minutes)
  remote gateway         gateway_events_2023_2025.csv (gateway clock, UTC), gateway_event_codes.csv
  asset records          lift_register.csv, depot_register.csv

What is free is drawn here from its own stream (pack seeds): which engineer and date an engineer-day falls on, how a
day's jobs group into site visits and in which order, the sites and lifts, which call-outs of a depot-year sit on the
gateway lifts and which cell of the three records each takes, the code within a cause group, the part numbers, the
event times, and Layer 1: lines sent twice after a handheld resync, both depot codes in use from 2024, parts booked to
a van and moved to the job a day later, and the gateway's own clock.

    write_all(target, W) -> P (the expansion, for docs.py and checks.py)
"""
import csv
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

import core  # noqa: E402

ORG = "Corvane Lift Services Ltd"
LONDON = ZoneInfo("Europe/London")
UTC = dt.timezone.utc
DEPOTS, ND, NK, KINDS = core.DEPOTS, core.ND, core.NK, core.KINDS
NEW_CODE = {"Harnsea": "NE01", "Colby Vale": "NE02", "Thirlmoss": "NE03", "Wexbourne": "SW01", "Pennar": "SW02",
            "Stowick": "SW03"}
OLD_CODE = {"Harnsea": "HSA", "Colby Vale": "CVL", "Thirlmoss": "THM", "Wexbourne": "WXB", "Pennar": "PNR",
            "Stowick": "STW"}
KIND_CODE = ["CO", "SV", "XS", "DST", "TEA", "RR"]
KIND_NAME = ["Call-out", "Service visit", "Extended service", "Door safety test", "Thorough examination attendance",
             "Remedial repair"]
GROUPS = ["door gear", "controller", "drive and mechanical", "no equipment fault"]
# close codes by cause group (the technician's record); a code within its group is chosen by each depot's habit alone
CLOSE = {0: [("DR-ADJ", "Doors adjusted"), ("DR-OPR", "Door operator repaired"), ("DR-LCK", "Landing door lock repaired"),
             ("DR-EDG", "Door safety edge repaired")],
         1: [("CT-RST", "Controller reset, returned to service"), ("CT-BRD", "Controller board changed"),
             ("CT-PAR", "Controller parameters restored"), ("CT-SWL", "Controller software reloaded")],
         2: [("MC-BRK", "Brake adjusted or repaired"), ("MC-LEV", "Levelling adjusted"), ("MC-DRV", "Drive or motor repaired"),
             ("MC-RPS", "Ropes or sheave attended"), ("MC-GDS", "Guides or shoes attended")],
         3: [("NF-NFF", "No fault found"), ("NF-MIS", "Misuse"), ("NF-VAN", "Vandalism"), ("NF-PWR", "Building supply off"),
             ("NF-OBS", "Obstruction removed")]}
CLOSE_HABIT = np.array([  # within-group weights by depot, the order of CLOSE[g]
    [[0.62, 0.17, 0.13, 0.08], [0.31, 0.33, 0.24, 0.12], [0.30, 0.25, 0.20, 0.13, 0.12], [0.55, 0.18, 0.12, 0.08, 0.07]],
    [[0.48, 0.24, 0.17, 0.11], [0.36, 0.29, 0.22, 0.13], [0.27, 0.27, 0.19, 0.14, 0.13], [0.50, 0.20, 0.11, 0.11, 0.08]],
    [[0.66, 0.15, 0.12, 0.07], [0.29, 0.35, 0.23, 0.13], [0.31, 0.24, 0.21, 0.12, 0.12], [0.57, 0.17, 0.11, 0.09, 0.06]],
    [[0.59, 0.18, 0.14, 0.09], [0.33, 0.31, 0.24, 0.12], [0.28, 0.26, 0.21, 0.13, 0.12], [0.53, 0.19, 0.12, 0.09, 0.07]],
    [[0.44, 0.26, 0.19, 0.11], [0.71, 0.13, 0.10, 0.06], [0.29, 0.26, 0.20, 0.13, 0.12], [0.49, 0.21, 0.13, 0.10, 0.07]],
    [[0.46, 0.25, 0.18, 0.11], [0.64, 0.16, 0.12, 0.08], [0.30, 0.25, 0.21, 0.12, 0.12], [0.51, 0.20, 0.12, 0.10, 0.07]]],
    dtype=object)
# the gateway's event codes: fault classes 0 to 2 (door zone, processor, drive), status codes no fault
EVENTS = {0: [("DZ01", "Door zone signal lost"), ("DL02", "Landing door lock circuit open"),
              ("DC03", "Car door contact open"), ("DT04", "Door open time exceeded")],
          1: [("CP10", "Processor watchdog restart"), ("CP11", "Parameter memory checksum error"),
              ("CB12", "Controller bus timeout"), ("CI13", "Input board not responding")],
          2: [("DV20", "Inverter trip"), ("DV21", "Overspeed monitor"), ("BK22", "Brake monitoring fault"),
              ("MT23", "Motor over temperature"), ("LV24", "Levelling error")]}
STATUS = [("ST90", "Gateway communication lost"), ("ST91", "Gateway communication restored"),
          ("ST92", "Mains supply lost"), ("ST93", "Mains supply restored")]
EVENT_W = {0: [0.38, 0.27, 0.21, 0.14], 1: [0.34, 0.27, 0.22, 0.17], 2: [0.30, 0.21, 0.20, 0.17, 0.12]}
# the parts catalogue: door parts, controller boards, drive and mechanical parts, and consumables
PARTS = {0: [("Door roller set", 2), ("Door operator belt", 1), ("Landing lock contact", 2), ("Car door safety edge", 1),
             ("Door gib pair", 2), ("Door operator motor", 1), ("Landing door closer", 1)],
         1: [("Main processor board", 1), ("Input/output board", 1), ("Car top communication board", 1),
             ("Controller power supply board", 1), ("Landing call board", 2)],
         2: [("Brake pad set", 1), ("Encoder", 1), ("Main contactor", 1), ("Guide shoe insert set", 2),
             ("Overspeed governor switch", 1), ("Drive cooling fan", 1), ("Levelling sensor", 1)],
         3: [("Car light tube", 2), ("Guide rail oil 5 l", 1), ("Machine room filter", 1), ("Pit light lamp", 2),
             ("Cleaning kit", 1)]}
PART_CLASS = ["door parts", "controller board", "drive and mechanical parts", "consumable"]
PART_GROUP = ["door gear", "controller", "drive and mechanical", "not a fault part"]
MAKES = ["Kestrel MRL 1000", "Kestrel MRL 630", "Arnholt TX4", "Arnholt TX2 hydraulic", "Velden 3300", "Velden 5500",
         "Marrick Gearless G6", "Marrick Traction 2"]
FILES = {"jobs": "job_register_2023_2025.csv", "lines": "timesheet_job_lines_2023_2025.csv",
         "stores": "stores_transactions_2023_2025.csv", "parts": "parts_catalogue.csv",
         "vehicles": "vehicle_daily_summary_2023_2025.csv", "events": "gateway_events_2023_2025.csv",
         "event_codes": "gateway_event_codes.csv", "close_codes": "close_codes.csv", "kinds": "job_kinds.csv",
         "lifts": "lift_register.csv", "depots": "depot_register.csv"}
SEED = 30117
VSIZES = {1: [1, 2, 3, 4, 6], 2: [1, 2], 3: [1, 2, 3, 4], 4: [1, 2, 3]}
VPROB = {2: [0.7, 0.3], 3: [0.4, 0.3, 0.2, 0.1], 4: [0.5, 0.3, 0.2]}
BANK = {2023: ["01-02", "04-07", "04-10", "05-01", "05-08", "05-29", "08-28", "12-25", "12-26"],
        2024: ["01-01", "03-29", "04-01", "05-06", "05-27", "08-26", "12-25", "12-26"],
        2025: ["01-01", "04-18", "04-21", "05-05", "05-26", "08-25", "12-25", "12-26"]}


def hundredths(x):
    return np.rint(np.asarray(x) * 100.0).astype(np.int64)


def fmt_h(h):
    h = int(h)
    return "%d.%02d" % (h // 100, h % 100)


def calendar(yr):
    d0 = dt.date(yr, 1, 1)
    days = [d0 + dt.timedelta(i) for i in range((dt.date(yr + 1, 1, 1) - d0).days)]
    bank = {dt.date(yr, int(s[:2]), int(s[3:])) for s in BANK[yr]}
    week = [d for d in days if d.weekday() < 5 and d not in bank]
    sat = [d for d in days if d.weekday() == 5]
    return week, sat


def engineers(rng):
    """Each depot's engineers by year with the dates each was in post: a roster drawn once, then each year one to
    three engineers leaving part-way through it and as many joining a few weeks after. Returns
    {(d, yr): [(id, first day, last day)]} sorted by id."""
    used, out = set(), {}

    def new_id():
        while True:
            x = "E%05d" % rng.integers(20000, 69999)
            if x not in used:
                used.add(x)
                return x
    for d in range(ND):
        cur = [new_id() for _ in range(int(core.ENG[d]))]
        for yr in core.YEARS:
            lo, hi = dt.date(yr, 1, 1), dt.date(yr, 12, 31)
            go = [cur[int(x)] for x in rng.choice(len(cur), int(rng.integers(1, 4)), replace=False)]
            rows = [(e, lo, hi) for e in cur if e not in go]
            new = []
            for e in go:
                left = lo + dt.timedelta(int(rng.integers(45, 320)))
                rows.append((e, lo, left))
                n = new_id()
                new.append(n)
                rows.append((n, min(left + dt.timedelta(int(rng.integers(14, 60))), dt.date(yr, 12, 1)), hi))
            out[(d, yr)] = sorted(rows)
            cur = [e for e in cur if e not in go] + new
    return out


def day_counts(rng, rows, cal, total):
    """How many engineer-days each engineer of a depot-year works: about nine in ten of the working days in post,
    summing to the depot-year's engineer-days."""
    week, sat = cal
    cap = np.array([sum(1 for x in week if a <= x <= b) for _, a, b in rows])
    capsat = np.array([sum(1 for x in sat if a <= x <= b) for _, a, b in rows])
    n = np.rint(cap * rng.uniform(0.86, 0.94, len(rows))).astype(int)
    full = np.array([a.month == 1 and a.day == 1 and b.month == 12 and b.day == 31 for _, a, b in rows])
    while n.sum() != total:
        e = int(rng.choice(np.where(full)[0]))
        step = 1 if n.sum() < total else -1
        if 200 <= n[e] + step <= cap[e] + capsat[e] // 3:
            n[e] += step
    return n, cap


def partition(rng, k, total, n):
    """n site visits of kind k carrying total jobs, each visit a size the kind takes."""
    if k in (0, 5):
        assert total == n
        return [1] * n
    sizes = VSIZES[k]
    ok = {}

    def feasible(r, j):
        if (r, j) not in ok:
            ok[(r, j)] = (j == 0) if r == 0 else any(feasible(r - 1, j - s) for s in sizes if s <= j)
        return ok[(r, j)]
    assert feasible(n, total), (k, total, n)
    p = core.PV[0] if k == 1 else VPROB[k]
    out, j = [], total
    for r in range(n, 0, -1):
        cand = [s for s in sizes if s <= j and feasible(r - 1, j - s)]
        w = np.array([p[sizes.index(s)] for s in cand], float)
        s = int(rng.choice(cand, p=w / w.sum()))
        out.append(s)
        j -= s
    rng.shuffle(out)
    return out


def portfolio(rng, D):
    """Sites and lifts by depot: enough lifts for each depot's service rounds, a site's lift count drawn per site, the
    lifts on the remote gateway connected between 2019 and 2022 (the older stock left off)."""
    sites, lifts = [], []
    sid, lid = set(), set()

    def uid(prefix, pool, lo, hi):
        while True:
            x = "%s%06d" % (prefix, rng.integers(lo, hi))
            if x not in pool:
                pool.add(x)
                return x
    for d in range(ND):
        sv = D["cnt"][(D["d"] == d) & (D["yr"] == 2025), 1].sum()
        need = int(sv / 10.5)
        n = 0
        while n < need:
            nl = int(rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 10, 12],
                                p=[0.33, 0.24, 0.14, 0.10, 0.05, 0.05, 0.03, 0.03, 0.02, 0.01]))
            s = uid("S", sid, 100000, 999999)
            sites.append((s, d, nl))
            for _ in range(nl):
                gw = rng.random() < core.RHO[d]
                yr = int(rng.integers(2006, 2022)) if gw else int(rng.integers(1984, 2012))
                conn = (dt.date(2019, 1, 1) + dt.timedelta(int(rng.integers(0, 1461)))) if gw else None
                if conn is not None and conn.year < yr:
                    conn = dt.date(yr, 1, 1) + dt.timedelta(int(rng.integers(30, 330)))
                    if conn > dt.date(2022, 12, 20):
                        conn = dt.date(2022, 12, 20) - dt.timedelta(int(rng.integers(0, 200)))
                lifts.append((uid("L", lid, 100000, 999999), s, d, MAKES[int(rng.integers(len(MAKES)))], yr, conn))
                n += 1
    return sites, lifts


def expand(W):
    """The rows behind core.py's arrays. Returns P with every table as lists, and the keys checks.py reads."""
    D, co = W["D"], W["co"]
    rng = np.random.default_rng(SEED)
    rng_vis, rng_site, rng_co, rng_ev, rng_mess = (np.random.default_rng(SEED + i) for i in range(1, 6))
    N = len(D["y"])
    engs = engineers(rng)
    cal = {yr: calendar(yr) for yr in core.YEARS}
    # each engineer-day: its depot, year, engineer and date. The rows of a depot-year are iid, so its engineers, in
    # order of id, take contiguous blocks of them, each block in date order (the order the reader sorts on)
    day_eng, day_date = [None] * N, [None] * N
    start = 0
    roster = {}
    for d in range(ND):
        for yr in core.YEARS:
            n = int(core.ENG[d]) * core.DAYS
            assert ((D["d"][start:start + n] == d) & (D["yr"][start:start + n] == yr)).all()
            week, sat = cal[yr]
            rows = engs[(d, yr)]
            cnt, cap = day_counts(rng, rows, cal[yr], n)
            j = start
            for (eid, a, b), c, cw in zip(rows, cnt, cap):
                wk = [x for x in week if a <= x <= b]
                st = [x for x in sat if a <= x <= b]
                ns = max(c - cw, int(rng.binomial(c, 0.035)))
                pick = sorted([wk[x] for x in rng.choice(len(wk), c - ns, replace=False)]
                              + [st[x] for x in rng.choice(len(st), ns, replace=False)])
                for date in pick:
                    day_eng[j], day_date[j] = eid, date
                    j += 1
            assert j == start + n
            roster[(d, yr)] = [e for e, _, _ in rows]
            start += n
    assert start == N
    P_engs = roster
    # each day's site visits: kinds, jobs per visit, order (a spread day ends on a line of the kind `last` names)
    visits = []                              # (day, kind, size)
    day_vis = []
    for i in range(N):
        vl = []
        for k in range(NK):
            nv, nj = int(D["vis"][i, k]), int(D["cnt"][i, k])
            for s in partition(rng_vis, k, nj, nv):
                vl.append((k, s))
        order = list(rng_vis.permutation(len(vl)))
        lastk = int(D["last"][i])
        pos = [p for p in order if vl[p][0] == lastk]
        assert pos, i
        order.remove(pos[-1])
        order.append(pos[-1])
        ids = []
        for p in order:
            ids.append(len(visits))
            visits.append((i, vl[p][0], vl[p][1]))
        day_vis.append(ids)
    # which call-outs sit on gateway lifts, and the cell of the three records each takes, depot-year by depot-year
    V = len(visits)
    vday = np.array([v[0] for v in visits])
    vkind = np.array([v[1] for v in visits])
    cell = {}                                 # visit index -> (on gateway, t, p, a)
    for c in co:
        d, yr = c["d"], c["yr"]
        rows = np.where((vkind == 0) & (D["d"][vday] == d) & (D["yr"][vday] == yr))[0]
        tab, tab2 = c["tab"], c["tab2"]
        assert len(rows) == int(tab.sum() + tab2.sum())
        g = rng_co.permutation(rows)
        ng = int(tab.sum())
        cells3 = np.repeat(np.arange(64), tab.reshape(-1).astype(int))
        cells2 = np.repeat(np.arange(16), tab2.reshape(-1).astype(int))
        cells3, cells2 = rng_co.permutation(cells3), rng_co.permutation(cells2)
        for v, x in zip(g[:ng], cells3):
            cell[int(v)] = (True, int(x // 16), int((x // 4) % 4), int(x % 4))
        for v, x in zip(g[ng:], cells2):
            cell[int(v)] = (False, int(x // 4), int(x % 4), 3)
    # sites and lifts, and each visit's site and lifts
    sites, lifts = portfolio(rng_site, D)
    site_lifts = {}
    for li, l in enumerate(lifts):
        site_lifts.setdefault(l[1], []).append(li)
    site_of = {s[0]: s for s in sites}
    by_depot_sites = [[s for s in sites if s[1] == d] for d in range(ND)]
    gw_pool = [np.array([li for li, l in enumerate(lifts) if l[2] == d and l[5] is not None]) for d in range(ND)]
    off_pool = [np.array([li for li, l in enumerate(lifts) if l[2] == d and l[5] is None]) for d in range(ND)]
    site_size = [np.array([s[2] for s in by_depot_sites[d]]) for d in range(ND)]
    lift_days = {}
    v_site, v_lifts = [None] * V, [None] * V
    for i in range(N):
        d, used = int(D["d"][i]), set()
        ordn = day_date[i].toordinal()
        for v in day_vis[i]:
            _, k, s = visits[v]
            for _ in range(400):
                if k == 0:
                    pool = gw_pool[d] if cell[v][0] else off_pool[d]
                    li = int(pool[rng_site.integers(len(pool))])
                    site = lifts[li][1]
                    near = lift_days.get(li, ())
                    if site in used or any(abs(ordn - x) <= 1 for x in near):
                        continue
                    chosen = [li]
                else:
                    ok = np.where(site_size[d] >= s)[0]
                    w = site_size[d][ok].astype(float) if k == 1 else np.ones(len(ok))
                    st = by_depot_sites[d][int(ok[rng_site.choice(len(ok), p=w / w.sum())])]
                    site = st[0]
                    if site in used:
                        continue
                    chosen = [int(x) for x in rng_site.choice(site_lifts[site], s, replace=False)]
                break
            else:
                raise AssertionError("no site for visit %d" % v)
            used.add(site)
            v_site[v], v_lifts[v] = site, chosen
            if k == 0:
                lift_days.setdefault(chosen[0], []).append(ordn)
    P = dict(D=D, co=co, engs=P_engs, day_eng=day_eng, day_date=day_date, visits=visits, day_vis=day_vis, cell=cell,
             sites=sites, lifts=lifts, v_site=v_site, v_lifts=v_lifts, site_of=site_of)
    jobs_and_lines(P, rng, rng_mess)
    callouts(P, rng_co, rng_ev, rng_mess)
    vehicles(P, rng)
    return P


def depot_code(rng, d, date, p_old=0.13):
    if date.year < 2024:
        return OLD_CODE[DEPOTS[d]]
    return OLD_CODE[DEPOTS[d]] if rng.random() < p_old else NEW_CODE[DEPOTS[d]]


def jobs_and_lines(P, rng, rng_mess):
    """The job register and the timesheet. On basis STD each line holds the day's paid hours times its kind's standard
    time over the day's standard hours, in hundredths, and the day's last line takes the remainder; on basis MAN each
    kind's keyed hundredths are split over that kind's lines. Every day's lines sum to its paid hours."""
    D, visits = P["D"], P["visits"]
    yh = hundredths(D["y"])
    ah = hundredths(D["alloc"])
    stdsum = D["cnt"] @ core.STD
    per = hundredths(np.round(D["y"][:, None] * core.STD[None, :] / stdsum[:, None], 2))
    jobs, lines, job_visit = [], [], []
    job_of = {}
    for i in range(len(yh)):
        date, eid, d = P["day_date"][i], P["day_eng"][i], int(D["d"][i])
        code = depot_code(rng, d, date)
        day_jobs = []
        for v in P["day_vis"][i]:
            _, k, s = visits[v]
            for li in P["v_lifts"][v]:
                job = len(jobs)                    # numbered below, in date order
                day_jobs.append((job, k, v, li))
                job_visit.append(v)
                jobs.append([job, date, code if rng.random() > 0.02 else depot_code(rng, d, date, 0.5), eid,
                             P["v_site"][v], P["lifts"][li][0], k])
        # the hours on each line, in hundredths
        if D["man"][i]:
            hrs = np.zeros(len(day_jobs), np.int64)
            for k in range(NK):
                idx = [j for j, x in enumerate(day_jobs) if x[1] == k]
                if not idx:
                    assert ah[i, k] == 0
                    continue
                w = rng.gamma(6.0, 1.0, len(idx))
                raw = ah[i, k] * w / w.sum()
                base = np.maximum(np.floor(raw).astype(np.int64), 1)
                left = int(ah[i, k] - base.sum())
                frac = np.argsort(-(raw - np.floor(raw)))
                j = 0
                while left != 0:
                    t = frac[j % len(idx)]
                    if left > 0:
                        base[t] += 1
                        left -= 1
                    elif base[t] > 1:
                        base[t] -= 1
                        left += 1
                    j += 1
                hrs[idx] = base
            basis = "MAN"
        else:
            hrs = np.array([per[i, x[1]] for x in day_jobs], np.int64)
            hrs[-1] += yh[i] - hrs.sum()
            basis = "STD"
        assert hrs.sum() == yh[i] and (hrs > 0).all(), i
        bykind = np.zeros(NK, np.int64)
        np.add.at(bykind, [x[1] for x in day_jobs], hrs)
        assert (bykind == ah[i]).all(), i
        if basis == "STD":
            assert day_jobs[-1][1] == int(D["last"][i])
        lcode = depot_code(rng, d, date)
        for (job, k, v, li), h in zip(day_jobs, hrs):
            lines.append([date, eid, lcode, job, int(h), basis, i])
    # the field service system numbers jobs as they are raised: by date, engineers in no fixed order within a day,
    # a day's jobs in the order they were done
    key = rng.random(len(yh))
    order = sorted(range(len(jobs)), key=lambda x: (jobs[x][1], key[lines[x][6]], x))
    no, jid = [None] * len(jobs), 4180000
    for x in order:
        jid += int(rng.integers(1, 5))
        no[x] = "J%07d" % jid
    for x, j in enumerate(jobs):
        j[0] = no[x]
    for l in lines:
        l[3] = no[l[3]]
    for x, v in enumerate(job_visit):
        job_of.setdefault(v, []).append(no[x])
    lines.sort(key=lambda l: (l[0], key[l[6]], l[3]))
    P["jobs"], P["lines"], P["job_of"] = jobs, lines, job_of


def callouts(P, rng_co, rng_ev, rng_mess):
    """Each call-out's ticket (who raised it and when, in the ticket's local clock), its close code, the parts the
    stores issued to it and, on gateway lifts, the event that raised it; and the gateway's other events."""
    D, visits, cell = P["D"], P["visits"], P["cell"]
    tickets = {}                                   # job -> (reported local datetime, raised_by, t, p, a, gw)
    jobs_by_id = {j[0]: j for j in P["jobs"]}
    for i, vs in enumerate(P["day_vis"]):
        cv = [v for v in vs if visits[v][1] == 0]
        if not cv:
            continue
        date = P["day_date"][i]
        # tickets logged between 05:40 and 19:30, at least 20 minutes apart for one engineer's day
        k = len(cv)
        mins = np.sort(rng_co.integers(5 * 60 + 40, 19 * 60 + 30 - 20 * (k - 1), k)) + 20 * np.arange(k)
        for v, m in zip(cv, mins):
            gw, t, p, a = cell[v]
            job = P["job_of"][v][0]
            local = dt.datetime(date.year, date.month, date.day, int(m // 60), int(m % 60),
                                int(rng_co.integers(0, 60)), tzinfo=LONDON)
            by = "GATEWAY" if (gw and a < 3) else "PHONE"
            tickets[job] = (local, by, t, p, a, gw, int(D["d"][i]))
    P["tickets"] = tickets
    # close codes, by the depot's habit within the cause group
    close = {}
    for job, (local, by, t, p, a, gw, d) in tickets.items():
        w = np.array(CLOSE_HABIT[d][t], float)
        close[job] = CLOSE[t][int(rng_co.choice(len(w), p=w / w.sum()))][0]
    P["close"] = close
    # parts: a call-out with a part changed has one or two lines of that class; remedial repairs and a few services
    # draw parts of their own
    part_nos = {}
    for c, lst in PARTS.items():
        part_nos[c] = ["%d-%05d" % (31 + c * 7, int(x)) for x in rng_co.choice(np.arange(10000, 99999), len(lst),
                                                                               replace=False)]
    P["part_nos"] = part_nos
    issues = []                                    # (job, date, part_no, qty)
    for job, jr in ((j[0], j) for j in P["jobs"]):
        k = jr[6]
        if k == 0:
            p = tickets[job][3]
            if p < 3:
                for _ in range(1 if rng_co.random() < 0.8 else 2):
                    issues.append((job, jr[1], part_nos[p][int(rng_co.integers(len(part_nos[p])))],
                                   1 if rng_co.random() < 0.85 else 2))
        elif k == 5 and rng_co.random() < 0.55:
            c = int(rng_co.choice([0, 2], p=[0.45, 0.55]))
            issues.append((job, jr[1], part_nos[c][int(rng_co.integers(len(part_nos[c])))], 1))
        elif k == 1 and rng_co.random() < 0.025:
            issues.append((job, jr[1], part_nos[3][int(rng_co.integers(len(part_nos[3])))],
                           int(rng_co.integers(1, 4))))
    P["issues"] = issues
    # gateway events: the fault that raised each gateway ticket, its repeats, and each connected lift's own faults and
    # status changes away from its tickets
    ev = []                                        # (utc datetime, lift id, code)
    lift_ticket_utc = {}
    for job, (local, by, t, p, a, gw, d) in tickets.items():
        if not gw:
            continue
        lift = jobs_by_id[job][5]
        tu = local.astimezone(UTC)
        lift_ticket_utc.setdefault(lift, []).append(tu)
        if a < 3:
            w = np.array(EVENT_W[a])
            code = EVENTS[a][int(rng_ev.choice(len(w), p=w / w.sum()))][0]
            t0 = tu - dt.timedelta(seconds=int(rng_ev.integers(25, 240)))
            ev.append((t0, lift, code))
            tt = t0
            for _ in range(int(rng_ev.choice(5, p=[0.35, 0.25, 0.2, 0.12, 0.08]))):
                tt = tt + dt.timedelta(seconds=int(rng_ev.integers(120, 900)))
                ev.append((tt, lift, code))
    t_lo = dt.datetime(2023, 1, 1, tzinfo=UTC).timestamp()
    t_hi = dt.datetime(2026, 1, 1, tzinfo=UTC).timestamp()
    tk = {k: np.sort(np.array([x.timestamp() for x in v])) for k, v in lift_ticket_utc.items()}
    for lf in P["lifts"]:
        if lf[5] is None:
            continue
        lift = lf[0]
        tks = tk.get(lift, np.array([]))
        nf = int(rng_ev.poisson(16))
        for x in rng_ev.uniform(t_lo, t_hi, nf):
            j = np.searchsorted(tks, x)
            if (j < len(tks) and tks[j] - x < 26 * 3600) or (j > 0 and x - tks[j - 1] < 3 * 3600):
                continue                           # a lift's own faults away from its call-outs
            c = int(rng_ev.choice(3, p=[0.55, 0.2, 0.25]))
            w = np.array(EVENT_W[c])
            ev.append((dt.datetime.fromtimestamp(int(x), UTC), lift, EVENTS[c][int(rng_ev.choice(len(w), p=w / w.sum()))][0]))
        for x in rng_ev.uniform(t_lo, t_hi, int(rng_ev.poisson(9))):
            j = np.searchsorted(tks, x)
            if j < len(tks) and tks[j] - x < 20 * 60:
                continue
            pair = ("ST90", "ST91") if rng_ev.random() < 0.7 else ("ST92", "ST93")
            ev.append((dt.datetime.fromtimestamp(int(x), UTC), lift, pair[0]))
            back = x + float(rng_ev.gamma(1.5, 1500.0)) + 30.0
            if back < t_hi:
                ev.append((dt.datetime.fromtimestamp(int(back), UTC), lift, pair[1]))
    ev.sort(key=lambda e: (e[0], e[1], e[2]))
    P["events"] = ev


def vehicles(P, rng):
    """The telematics daily summary: one row per engineer-day, the engineer's own van (a pool van now and then), the
    day's drive in whole minutes and its distance."""
    D = P["D"]
    vans = {}
    letters = "ABCDEFGHJKLMNOPRSTUVWXY"

    def reg():
        a = rng.choice(list(letters), 2)
        b = rng.choice(list(letters), 3)
        return "%s%s%02d %s" % (a[0], a[1], int(rng.choice([19, 20, 21, 22, 69, 70, 71, 72, 23, 73])), "".join(b))
    speed = np.array([41.0, 38.5, 44.0, 47.5, 36.0, 42.5])
    rows = []
    pool = {d: [reg() for _ in range(3)] for d in range(ND)}
    mins = np.rint(D["drive"] * 60.0).astype(np.int64)
    for i in range(len(mins)):
        eid, d = P["day_eng"][i], int(D["d"][i])
        if eid not in vans:
            vans[eid] = reg()
        v = vans[eid] if rng.random() > 0.025 else pool[d][int(rng.integers(3))]
        km = round(float(mins[i] / 60.0 * speed[d] * rng.lognormal(0.0, 0.12)), 1)
        rows.append([v, eid, P["day_date"][i], int(mins[i]), km])
    P["vehicles"], P["vans"] = rows, vans


# ------------------------------------------------------------------------------------------------ writing
def _csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(header)
        w.writerows([["" if x is None else (x if isinstance(x, str) else str(x)) for x in r] for r in rows])


def write_all(target, W):
    P = expand(W)
    rng = np.random.default_rng(SEED + 9)
    D = P["D"]
    # job register: one row per job; call-outs carry the ticket and the close code
    rows = []
    for job, date, code, eid, site, lift, k in P["jobs"]:
        if k == 0:
            local, by, *_ = P["tickets"][job]
            rows.append([job, date.isoformat(), code, eid, site, lift, KIND_CODE[k], by,
                         local.strftime("%Y-%m-%d %H:%M:%S"), P["close"][job]])
        else:
            rows.append([job, date.isoformat(), code, eid, site, lift, KIND_CODE[k], "", "", ""])
    rows.sort()
    _csv(os.path.join(target, FILES["jobs"]), ["job_no", "job_date", "depot_code", "engineer_id", "site_id", "lift_id",
                                               "job_kind", "callout_raised_by", "callout_reported_local",
                                               "close_code"], rows)
    # timesheet: one line per job per engineer-day; some lines sent again after a handheld resync, under a new line id
    lines = P["lines"]
    resync = rng.random(len(D["y"])) < 0.009
    out, lid = [], 7300000
    pending = []
    for n, (date, eid, code, job, h, basis, i) in enumerate(lines):
        lid += int(rng.integers(1, 4))
        out.append([lid, date.isoformat(), eid, code, job, fmt_h(h), basis])
        if resync[i] and rng.random() < 0.6:
            pending.append((n + int(rng.integers(40, 900)), [date.isoformat(), eid, code, job, fmt_h(h), basis]))
        while pending and pending[0][0] <= n:
            lid += int(rng.integers(1, 4))
            out.append([lid] + pending.pop(0)[1])
        pending.sort(key=lambda x: x[0])
    for _, r in pending:
        lid += int(rng.integers(1, 4))
        out.append([lid] + r)
    P["n_resent"] = len(out) - len(lines)
    _csv(os.path.join(target, FILES["lines"]), ["line_id", "work_date", "engineer_id", "depot_code", "job_no",
                                                "hours", "basis"], out)
    # stores: parts issued to a job, or to a van and moved to the job a day after it
    tx, no = [], 5520000
    stores = {d: "ST-%s" % NEW_CODE[DEPOTS[d]] for d in range(ND)}
    jd = {j[0]: j for j in P["jobs"]}
    eng_depot = {}
    for i, eid in enumerate(P["day_eng"]):
        eng_depot[eid] = int(D["d"][i])
    moved = 0
    for job, date, part, qty in P["issues"]:
        eid = jd[job][3]
        d = eng_depot[eid]
        store = stores[d] if date.year >= 2024 else "ST-%s" % OLD_CODE[DEPOTS[d]]
        if rng.random() < 0.065:
            van = P["vans"][eid]
            tx.append(["I", (date - dt.timedelta(int(rng.integers(0, 3)))).isoformat(), "ISSUE", part, qty, store,
                       "VAN " + van])
            tx.append(["M", (date + dt.timedelta(1)).isoformat(), "VAN TO JOB", part, qty, "VAN " + van, job])
            moved += 1
        else:
            tx.append(["I", date.isoformat(), "ISSUE", part, qty, store, job])
    # issues and moves each numbered in their own series as the stores system books them, by date, with gaps
    tie = rng.random(len(tx))
    order = sorted(range(len(tx)), key=lambda x: (tx[x][1], tie[x]))
    tx = [tx[x] for x in order]
    seq = {"I": no, "M": 5520000}
    for r in tx:
        seq[r[0]] += int(rng.integers(1, 6 if r[0] == "I" else 9))
        r[0] = "%s%07d" % (r[0], seq[r[0]])
    P["n_van_moves"] = moved
    _csv(os.path.join(target, FILES["stores"]), ["txn_ref", "txn_date", "txn_type", "part_no", "qty", "from_location",
                                                 "to_location"], tx)
    cat = []
    for c, lst in PARTS.items():
        for (name, pack_qty), pn in zip(lst, P["part_nos"][c]):
            cat.append([pn, name, PART_CLASS[c], PART_GROUP[c], pack_qty])
    cat.sort()
    _csv(os.path.join(target, FILES["parts"]), ["part_no", "description", "part_class", "cause_group", "pack_qty"], cat)
    # vehicles
    _csv(os.path.join(target, FILES["vehicles"]), ["vehicle_reg", "engineer_id", "drive_date", "drive_minutes",
                                                   "distance_km"],
         [[v, e, date.isoformat(), m, "%.1f" % km] for _, _r, v, e, date, m, km in
          sorted((date, rng.random(), v, e, date, m, km) for v, e, date, m, km in P["vehicles"])])
    # gateway events, in the gateway's clock (UTC all year)
    _csv(os.path.join(target, FILES["events"]), ["event_time_utc", "lift_id", "event_code"],
         [[t.strftime("%Y-%m-%d %H:%M:%S"), lift, code] for t, lift, code in P["events"]])
    ec = [[c, n, GROUPS[g]] for g in range(3) for c, n in EVENTS[g]] + [[c, n, "not a fault"] for c, n in STATUS]
    _csv(os.path.join(target, FILES["event_codes"]), ["event_code", "description", "cause_group"], ec)
    cc = [[c, n, GROUPS[g]] for g in range(4) for c, n in CLOSE[g]]
    _csv(os.path.join(target, FILES["close_codes"]), ["close_code", "description", "cause_group"], cc)
    _csv(os.path.join(target, FILES["kinds"]), ["job_kind", "description", "standard_hours_per_job"],
         [[KIND_CODE[k], KIND_NAME[k], "%.1f" % core.STD[k]] for k in range(NK)])
    lr = sorted([[l[0], l[1], NEW_CODE[DEPOTS[l[2]]], l[3], l[4], l[5].isoformat() if l[5] else ""]
                 for l in P["lifts"]])
    _csv(os.path.join(target, FILES["lifts"]), ["lift_id", "site_id", "depot_code", "make_model", "install_year",
                                                "gateway_connected_on"], lr)
    _csv(os.path.join(target, FILES["depots"]), ["depot", "depot_code", "depot_code_before_2024", "region"],
         [[m, NEW_CODE[m], OLD_CODE[m], "North East" if NEW_CODE[m].startswith("NE") else "South West"]
          for m in DEPOTS])
    return P
