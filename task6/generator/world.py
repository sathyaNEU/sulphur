"""Brynmor County Borough Council's housing records around core.py's world: the file names, the areas and estates,
the property references, the boilers' serials and dates, the engineers and their days, the heat pumps and their
tickets. Everything here lays out an array core.py drew (REG, REG_USE, HANDOVER, HAND_USE, CHK_D, CHK_N, CHK_Y,
INST, CB) as the rows a council system would hold; the texture each system adds (re-synced rows, no-access visits,
re-opened tickets, migrated dates, re-issued codes) is drawn on its own random stream and moves no array.
"""
import datetime as dt
import functools
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_argv, sys.argv = sys.argv, [sys.argv[0]]
import core as C  # noqa: E402
sys.argv = _argv

ORG = "Brynmor County Borough Council"
SERVICE = "Housing Property Services"
PEOPLE = {"head": "Lorraine Evans", "gas": "Dennis Cole", "hp": "Rosie Birch", "lessor": "Craig Davies"}
ROLES = {"head": "Head of Housing Property Services", "gas": "Gas Safety and Compliance Manager",
         "hp": "Low Carbon Heating Programme Manager", "lessor": "Director of Asset Management"}
LESSOR = "Tanllwyth Heat Lease Ltd"
CONTRACTOR = "Corsfryn Gas Services Ltd"
FILES = {
    "checks": "gas_safety_checks_2022_2026.csv",
    "register": "boiler_register_2016_2026.csv",
    "schedule": "heat_lease_handback_schedule.xlsx",
    "gasuse": "home_gas_use_2026.csv",
    "hpreg": "heat_pump_register_2019_2026.csv",
    "callouts": "heat_pump_callouts_2019_2026.csv",
    "areas": "lettings_areas_2026.csv",
    "standard": "heating_service_standard_2027.pdf",
    "notice": "heat_lease_notice_of_expiry.pdf",
    "grant": "heat_pump_grant_round_closure.docx",
    "kpi": "corsfryn_performance_pack_2026.xlsx",
    "satisfaction": "tenant_repairs_satisfaction_2026.csv",
}
DISTRACTORS = ["kpi", "satisfaction"]
AS_OF = "2027-01-08"
UTC = dt.timezone.utc
EXPORTED = {                    # each extract's pull from its system: nothing dated on or after it is in the file
    FILES["checks"]: dt.datetime(2027, 1, 5, 7, 14, 22, tzinfo=UTC),
    FILES["register"]: dt.datetime(2027, 1, 4, 16, 3, 9, tzinfo=UTC),
    FILES["gasuse"]: dt.datetime(2027, 1, 6, 11, 37, 45, tzinfo=UTC),
    FILES["hpreg"]: dt.datetime(2027, 1, 4, 9, 51, 2, tzinfo=UTC),
    FILES["callouts"]: dt.datetime(2027, 1, 4, 9, 58, 30, tzinfo=UTC),
    FILES["areas"]: dt.datetime(2027, 1, 5, 13, 20, 16, tzinfo=UTC),
    FILES["satisfaction"]: dt.datetime(2027, 1, 7, 8, 46, 57, tzinfo=UTC),
}
AREAS = C.AREAS
CODES = ("BHL", "CWT", "GYD", "MDW", "PYB", "TYC")
ESTATES = {
    "Bryn Heulog": ["Heol Isaf", "Parc Brynheulog", "Ffordd y Glowyr", "Maes Glas", "Cae Gwyn"],
    "Cwm Tawel": ["Llwyn Onn", "Heol y Cwm", "Parc Tawel", "Bro Deg"],
    "Glan-y-Don": ["Glan yr Afon", "Morfa", "Heol y Traeth", "Pentre Newydd", "Tir y Môr", "Rhodfa'r Harbwr"],
    "Maes Derw": ["Coed Derw", "Heol Fawr", "Bryn Derw"],
    "Pen-y-Bryn": ["Ael y Bryn", "Heol Penybryn", "Cwrt Mawr", "Gwaun Hir"],
    "Tan-y-Coed": ["Tan y Coed Isaf", "Heol y Felin", "Maes yr Ysgol", "Bryn Coch", "Pant Glas"],
}
D0 = dt.date(2016, 1, 1)

BANK_HOLIDAYS = {dt.date(*d) for d in [
    (2022, 1, 3), (2022, 4, 15), (2022, 4, 18), (2022, 5, 2), (2022, 6, 2), (2022, 6, 3), (2022, 8, 29),
    (2022, 9, 19), (2022, 12, 26), (2022, 12, 27), (2023, 1, 2), (2023, 4, 7), (2023, 4, 10), (2023, 5, 1),
    (2023, 5, 8), (2023, 5, 29), (2023, 8, 28), (2023, 12, 25), (2023, 12, 26), (2024, 1, 1), (2024, 3, 29),
    (2024, 4, 1), (2024, 5, 6), (2024, 5, 27), (2024, 8, 26), (2024, 12, 25), (2024, 12, 26), (2025, 1, 1),
    (2025, 4, 18), (2025, 4, 21), (2025, 5, 5), (2025, 5, 26), (2025, 8, 25), (2025, 12, 25), (2025, 12, 26),
    (2026, 1, 1), (2026, 4, 3), (2026, 4, 6), (2026, 5, 4), (2026, 5, 25), (2026, 8, 31), (2026, 12, 25),
    (2026, 12, 28)]}


def rng(*k):
    return np.random.default_rng([C.SEED, 900] + list(k))


@functools.lru_cache(maxsize=None)
def working_days(y0=2022, y1=2026):
    d, out = dt.date(y0, 1, 1), []
    while d <= dt.date(y1, 12, 31):
        if d.weekday() < 5 and d not in BANK_HOLIDAYS:
            out.append(d)
        d += dt.timedelta(1)
    return tuple(out)


def rand_date(r, y, lo=None, hi=None):
    """A date in year y (or between lo and hi), uniform."""
    a = lo or dt.date(y, 1, 1)
    b = hi or dt.date(y, 12, 31)
    return a + dt.timedelta(int(r.integers(0, (b - a).days + 1)))


# ------------------------------------------------------------------------------------------ homes and references
@functools.lru_cache(maxsize=1)
def homes():
    """The council's homes with a gas boiler and its heat-pump homes, each with a property reference (six or seven
    digits, issued as homes came into the stock, so references carry no order of area), an estate, and for gas homes
    the use index core.py drew (owned homes in slot order, then the lease homes)."""
    r = rng(1)
    n_gas, n_hp = int(C.HOMES.sum()), int(C.INST.sum())
    refs = r.choice(np.arange(100100, 1046000), size=n_gas + n_hp, replace=False)
    gas, k = [], 0
    for a in range(C.NA):
        ins = (C.REG[:, 0] == a) & (C.REG[:, 2] == 0)
        uses = C.REG_USE[ins]
        for i, u in enumerate(uses):
            gas.append({"ref": int(refs[k]), "area": a, "use": float(u), "lease": False, "slot": i})
            k += 1
        hm = C.HANDOVER[:, 0] == a
        for j, u in enumerate(C.HAND_USE[hm]):
            gas.append({"ref": int(refs[k]), "area": a, "use": float(u), "lease": True, "slot": j})
            k += 1
    hp = []
    for a in range(C.NA):
        for _ in range(int(C.INST[a].sum())):
            hp.append({"ref": int(refs[k]), "area": a})
            k += 1
    for h in gas + hp:
        est = ESTATES[AREAS[h["area"]]]
        h["estate"] = est[int(r.integers(0, len(est)))]
    return gas, hp


@functools.lru_cache(maxsize=1)
def owned_by_area():
    gas, _ = homes()
    out = {a: [h for h in gas if h["area"] == a and not h["lease"]] for a in range(C.NA)}
    return out


@functools.lru_cache(maxsize=1)
def lease_by_area():
    gas, _ = homes()
    return {a: [h for h in gas if h["area"] == a and h["lease"]] for a in range(C.NA)}


# ------------------------------------------------------------------------------------------ boilers
MAKES = (("WB", 0.34), ("VL", 0.27), ("ID", 0.22), ("BX", 0.17))
LEASE_MAKES = (("VL", 0.55), ("WB", 0.45))
REASONS = ("Beyond economic repair", "Condemned - immediately dangerous", "Heat exchanger failed",
           "Parts obsolete - PCB", "Beyond economic repair", "Flue / combustion fault - condemned",
           "Beyond economic repair", "Leaking - heat exchanger")


def serial(r, make, year):
    return "%s%02d%s%06d" % (make, year % 100, "ABCDEFGHJKLMNPRSTW"[int(r.integers(0, 18))], int(r.integers(0, 10 ** 6)))


@functools.lru_cache(maxsize=1)
def register_rows():
    """One row per boiler on the register: every boiler in service on 1 January 2016 (migrated, its fitted year from
    the old system) and every boiler fitted since, with the removal date of those removed. Each home's boilers form a
    chain: a boiler removed in a year is replaced the same year by the next."""
    r = rng(2)
    by_area = owned_by_area()
    rows = []
    for a in range(C.NA):
        m = C.REG[:, 0] == a
        reg, use = C.REG[m], C.REG_USE[m]
        slot_of = {float(h["use"]): h for h in by_area[a]}
        chains = {}
        for (aa, fy, ry), u in zip(reg, use):
            chains.setdefault(slot_of[float(u)]["ref"], []).append((int(fy), int(ry)))
        for h in by_area[a]:
            chain = sorted(chains[h["ref"]], key=lambda b: (b[0], b[1] == 0))
            prev_removed = None
            for fy, ry in chain:
                make = MAKES[int(r.choice(len(MAKES), p=[p for _, p in MAKES]))][0]
                if prev_removed is not None and prev_removed.year == fy:
                    fitted = min(prev_removed + dt.timedelta(int(r.integers(0, 6))), dt.date(fy, 12, 31))
                elif fy >= 2016:
                    fitted = rand_date(r, fy)
                else:
                    fitted = None                      # migrated from the old asset system: the year only
                removed = None
                if ry:
                    lo = max(fitted + dt.timedelta(1), dt.date(ry, 1, 1)) if fitted else dt.date(ry, 1, 1)
                    removed = rand_date(r, ry, lo=lo) if lo.year == ry else dt.date(ry, 12, 31)
                sn = serial(r, make, fy)
                if fy < 2016 and r.random() < 0.55:
                    sn = sn[2:]                        # the old asset system kept the serial without the make
                rows.append({"area": a, "ref": h["ref"], "make": make, "fitted_year": fy,
                             "created": fitted if fitted else D0, "removed": removed,
                             "reason": REASONS[int(r.integers(0, len(REASONS)))] if ry else "",
                             "serial": sn, "migrated": fy < 2016})
                prev_removed = removed
    order = r.permutation(len(rows))
    return [rows[i] for i in order]


@functools.lru_cache(maxsize=1)
def schedule_rows():
    """The lessor's schedule of the boilers passing to the council at expiry, in its own order (by asset number)."""
    r = rng(3)
    by_area = lease_by_area()
    rows = []
    for a in range(C.NA):
        hm = C.HANDOVER[:, 0] == a
        for h, fy in zip(by_area[a], C.HANDOVER[hm, 1]):
            make = LEASE_MAKES[int(r.choice(2, p=[p for _, p in LEASE_MAKES]))][0]
            fitted = rand_date(r, int(fy))
            serviced = rand_date(r, 2026, lo=dt.date(2026, 1, 12), hi=dt.date(2026, 12, 18))
            rows.append({"area": a, "ref": h["ref"], "make": make, "fitted": fitted, "serviced": serviced,
                         "serial": serial(r, make, int(fy))})
    rows.sort(key=lambda x: (x["fitted"], x["ref"]))
    for i, x in enumerate(rows):
        x["asset"] = "THL-%05d" % (10417 + i * 3 + int(r.integers(0, 3)))
    return rows


# ------------------------------------------------------------------------------------------ safety checks
@functools.lru_cache(maxsize=1)
def engineer_days():
    """Every engineer-day core.py drew (CHK_D), given a date and an engineer: each (area, employer) has its own pool
    of engineers, each working from a start date to an end date; a day is placed on a free engineer-date of the pool,
    so no engineer has two lists on one date. Returns (area, employer, list length, date, engineer) per day."""
    r = rng(4)
    wd = working_days()
    days, pools = [], {}
    used = 1
    for a in range(C.NA):
        for t in (0, 1):
            need = C.CHK_D[a, t]
            n_days = int(need.sum())
            if n_days == 0:
                continue
            k = max(1, int(np.ceil(n_days / (0.62 * len(wd)))))
            engs = []
            for e in range(k + 1):
                start = 0 if e < k else int(r.integers(len(wd) // 3, 2 * len(wd) // 3))
                end = len(wd) if e < k - 1 or e == k else int(r.integers(len(wd) // 2, len(wd)))
                engs.append((start, end))
            codes = []
            for e in range(len(engs)):
                if t == 1:
                    codes.append("CGS%03d" % (100 + used * 7 + int(r.integers(0, 6))))
                else:
                    codes.append("BCB-G%02d" % (10 + used))
                used += 1
            slots = [(e, i) for e, (s0, s1) in enumerate(engs) for i in range(s0, s1)]
            pick = r.choice(len(slots), size=n_days, replace=False)
            lengths = np.repeat(C.LOADS, need)
            r.shuffle(lengths)
            for L, p in zip(lengths, pick):
                e, i = slots[p]
                days.append((a, t, int(L), wd[i], codes[e]))
            pools[(a, t)] = codes
    # an agency engineer who leaves and comes back is issued a new code: the contractor's codes after a return
    days.sort(key=lambda d: (d[3], d[4]))
    return days, pools


@functools.lru_cache(maxsize=1)
def check_rows():
    """One row per visit: each engineer-day's completed checks (its list), with the defects core.py drew for its
    cell spread over the cell's checks, each check on a home of the area; no-access visits on random days (each
    followed by a return visit that is one of the completed checks of a later day), and rows a tablet re-sync writes
    twice."""
    r = rng(5)
    days, _ = engineer_days()
    gas, _ = homes()
    area_homes = {a: [h["ref"] for h in gas if h["area"] == a] for a in range(C.NA)}
    # the defects of each (area, employer, list length) cell, spread over the cell's checks without replacement
    flags = {}
    for a in range(C.NA):
        for t in (0, 1):
            for j, L in enumerate(C.LOADS):
                n, y = int(C.CHK_N[a, t, j]), int(C.CHK_Y[a, t, j])
                if n == 0:
                    continue
                f = np.zeros(n, int)
                f[r.choice(n, size=y, replace=False)] = 1
                flags[(a, t, int(L))] = list(f)
    pos = {k: 0 for k in flags}
    visits = []
    for a_, t, L, d, eng in days:
        for s in range(L):
            k = (a_, t, L)
            visits.append({"area": a_, "emp": t, "date": d, "eng": eng, "outcome": "Completed",
                           "defects": int(flags[k][pos[k]]), "slot": s})
            pos[k] += 1
    # homes: each year's completed checks in an area go to its homes in a random order (a home checked twice in a
    # year after a change of tenancy, or missed until the next year)
    by_ay = {}
    for v in visits:
        by_ay.setdefault((v["area"], v["date"].year), []).append(v)
    for (a, y), vs in sorted(by_ay.items()):
        vs.sort(key=lambda v: (v["date"], v["eng"], v["slot"]))
        hs = list(r.permutation(area_homes[a]))
        while len(hs) < len(vs):
            hs += list(r.permutation(area_homes[a]))[:len(vs) - len(hs)]
        for v, h in zip(vs, hs):
            v["ref"] = int(h)
    # no-access visits: a visit that found nobody in, on an earlier working day of the same area and employer (the
    # engineer's day carries it beside the day's list); the completed check that follows it is the return visit
    import bisect
    day_index = {}
    for v in visits:
        day_index.setdefault((v["area"], v["emp"]), []).append(v)
    extra = []
    for (a, t), vs in sorted(day_index.items()):
        vs.sort(key=lambda v: (v["date"], v["eng"], v["slot"]))
        dates = [v["date"] for v in vs]
        n_na = int(round(0.021 * len(vs)))
        for i in sorted(r.choice(len(vs), size=n_na, replace=False)):
            v = vs[int(i)]
            lo = bisect.bisect_left(dates, v["date"] - dt.timedelta(40))
            hi = bisect.bisect_right(dates, v["date"] - dt.timedelta(5))
            if hi <= lo:
                continue
            w = vs[int(r.integers(lo, hi))]
            v["type"] = "Return"
            extra.append({"area": a, "emp": t, "date": w["date"], "eng": w["eng"], "outcome": "No access",
                          "defects": None, "ref": v["ref"], "type": "Annual", "slot": w["slot"] + 0.5})
    for v in visits:
        v.setdefault("type", "Annual")
    allv = visits + extra
    allv.sort(key=lambda v: (v["date"], v["eng"], v["slot"]))
    # the appointment system numbers everything it books (servicing, repairs and voids as well as these checks) in
    # one sequence, so the checks' ids step over the other work's
    g, vid = rng(7), 4103217
    for v in allv:
        vid += int(g.geometric(0.4))
        v["vid"] = vid
    # a tablet that loses its signal re-sends the day's batch on reconnecting: the batch's rows written twice
    dup = []
    by_day = {}
    for v in allv:
        by_day.setdefault((v["eng"], v["date"]), []).append(v)
    keys = sorted(by_day)
    for i in r.choice(len(keys), size=61, replace=False):
        dup += by_day[keys[int(i)]]
    return allv, dup


# ------------------------------------------------------------------------------------------ heat pumps
QSTART = [dt.date(2019 + q // 4, 1 + 3 * (q % 4), 1) for q in range(C.NQ + C.NL)]


def qend(q):
    s = QSTART[q + 1] if q + 1 < len(QSTART) else dt.date(2030, 1, 1)
    return s - dt.timedelta(1)


@functools.lru_cache(maxsize=1)
def heat_pump_rows():
    """Every unit core.py commissioned (INST), with a commissioning date inside its quarter, on a heat-pump home of
    its area; and every call-out on file (CB inside the record), raised inside its quarter after its unit came in."""
    r = rng(6)
    _, hp = homes()
    hp_by_area = {a: [h["ref"] for h in hp if h["area"] == a] for a in range(C.NA)}
    units, by_cohort = [], {}
    for a in range(C.NA):
        refs = list(r.permutation(hp_by_area[a]))
        k = 0
        for c in range(C.NQ):
            for _ in range(int(C.INST[a, c])):
                d = rand_date(r, None, lo=QSTART[c], hi=qend(c))
                while d.weekday() >= 5 or d in BANK_HOLIDAYS:
                    d = rand_date(r, None, lo=QSTART[c], hi=qend(c))
                u = {"area": a, "ref": int(refs[k]), "date": d, "cohort": c}
                units.append(u)
                by_cohort.setdefault((a, c), []).append(u)
                k += 1
    units.sort(key=lambda u: (u["date"], u["ref"]))
    seq = {a: 0 for a in range(C.NA)}
    for u in units:
        seq[u["area"]] += 1
        u["unit"] = "HP-%s-%04d" % (CODES[u["area"]], seq[u["area"]] * 3 + int(r.integers(0, 3)))
    calls = []
    for a in range(C.NA):
        for c in range(C.NQ):
            pool = by_cohort.get((a, c), [])
            for l in range(C.NL):
                q = c + l
                if q > C.NQ - 1:
                    continue
                elig = [u for u in pool if u["date"] < qend(q)]
                for _ in range(int(C.CB[a, c, l])):
                    u = elig[int(r.integers(0, len(elig)))]
                    lo = max(QSTART[q], u["date"] + dt.timedelta(1))
                    d = rand_date(r, None, lo=lo, hi=qend(q))
                    reo = int(r.random() < 0.031) + int(r.random() < 0.004)
                    calls.append({"area": a, "unit": u["unit"], "date": d, "cohort": c, "lag": l, "reopen": reo})
    calls.sort(key=lambda x: (x["date"], x["unit"]))
    return units, calls
