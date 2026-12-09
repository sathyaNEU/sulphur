"""Cressfield Homes' systems around core.py's world: the file names, the estates' names in each system, property
and tenancy references, addresses, and the day of the month each recorded event fell on. Nothing here moves a month,
a reading or a works item core.py draws; every estimator lives in core.py.
"""
import datetime as dt
import functools
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402

ORG = "Cressfield Homes"
PEOPLE = {"assets": "Bethan Chambers", "chair": "Dennis Knowles"}
AS_OF = "2025-01-14"
FILES = {
    "register": "tenancy_register.csv",
    "voids": "voids_2019_2024.csv",
    "certs": "epc_certificates.csv",
    "works": "works_log.csv",
    "props": "properties.csv",
    "estates": "estates.csv",
    "table": "improvement_table.xlsx",
    "strategy": "asset_strategy_2025.pdf",
    "repairs": "responsive_repairs_2024.csv",
    "rent": "rent_account_snapshot_2024_12.csv",
    "tsm": "tenant_satisfaction_measures_2024.xlsx",
}
DISTRACTORS = ["repairs", "rent", "tsm"]
REG_FROM = C.mon(1972)              # the housing system holds every tenancy running on or after 1 January 1972

CODE = {"Tanyard": "TAN", "Linnet Rise": "LIN", "Ferrier Fields": "FER", "Calder Mount": "CAL",
        "Hobart Green": "HOB", "Mossgate": "MOS", "Ravel Court": "RAV"}
HOUSING_NAME = {"Tanyard": "TANYARD ESTATE", "Linnet Rise": "LINNET RISE", "Ferrier Fields": "FERRIER FIELDS EST",
                "Calder Mount": "CALDER MOUNT (OP)", "Hobart Green": "HOBART GREEN", "Mossgate": "MOSSGATE ESTATE",
                "Ravel Court": "RAVEL CT"}
WARD = {"Tanyard": "Wharfside", "Linnet Rise": "Hollins", "Ferrier Fields": "Hollins", "Calder Mount": "Abbey",
        "Hobart Green": "Wharfside", "Mossgate": "Priory", "Ravel Court": "Abbey"}
STREETS = {
    "Tanyard": ["Tanyard Road", "Mill Street", "Albion Terrace", "Canal Street", "Wharf Lane", "Victoria Street",
                "Cobden Street", "Hope Street"],
    "Linnet Rise": ["Linnet Rise", "Wren Way", "Siskin Drive", "Chaffinch Road", "Goldcrest Grove", "Redpoll Close",
                    "Bunting Walk"],
    "Ferrier Fields": ["Ferrier Way", "Anvil Close", "Forge Road", "Smithy Lane", "Bellows Drive", "Hearth Close",
                       "Tongs Walk", "Furnace Grove"],
    "Calder Mount": ["Calder Mount", "Heather Close", "Bracken Way", "Ling Grove", "Bilberry Walk"],
    "Hobart Green": ["Hobart Green", "Tasman Walk", "Huon Close", "Derwent Avenue"],
    "Mossgate": ["Kestrel House", "Merlin House", "Harrier House", "Osprey House", "Falcon House", "Peregrine House",
                 "Hobby House"],
    "Ravel Court": ["Ravel Court", "Elgar Avenue", "Holst Road", "Delius Close", "Bliss Grove", "Walton Road"],
}
HOBART_FLATS = ["Derwent Court", "Huon House"]


def date_of(m, day):
    y, mm = divmod(int(m), 12)
    return dt.date(1950 + y, mm + 1, int(day))


def days_in(m):
    y, mm = divmod(int(m), 12)
    nxt = dt.date(1950 + y + (mm == 11), (mm + 1) % 12 + 1, 1)
    return (nxt - dt.date(1950 + y, mm + 1, 1)).days


@functools.lru_cache(maxsize=1)
def world():
    return C.build_world()


@functools.lru_cache(maxsize=1)
def homes():
    """Property reference, address, dwelling type, bedrooms and build year (or age band) of every home."""
    W = world()
    rs = np.random.default_rng([C.SEED, 71])
    H = W["H"]
    out = [None] * H
    used = set()
    base = {"Tanyard": 10000, "Linnet Rise": 30000, "Ferrier Fields": 40000, "Calder Mount": 20000,
            "Hobart Green": 60000, "Mossgate": 50000, "Ravel Court": 15000}
    for e in C.MEMBERS:
        ii = np.where(W["est"] == e)[0]
        ref = base[e] + int(rs.integers(1, 40))
        streets = STREETS[e]
        houses = [i for i in ii if not W["flat"][i]]
        flats = [i for i in ii if W["flat"][i]]
        # houses along streets: numbers run up each street, odd and even sides
        if houses:
            w = rs.dirichlet(np.ones(len(streets)) * 4.0)
            cnt = np.maximum(1, np.round(w * len(houses)).astype(int))
            while cnt.sum() > len(houses):
                cnt[int(np.argmax(cnt))] -= 1
            while cnt.sum() < len(houses):
                cnt[int(rs.integers(0, len(cnt)))] += 1
            k = 0
            for s, c in zip(streets, cnt):
                for n in range(c):
                    i = houses[k]
                    k += 1
                    out[i] = {"street": s, "no": str(n + 1 + (n // 37) * 2)}
        if flats:
            blocks = STREETS[e] if e == "Mossgate" else HOBART_FLATS
            per = int(np.ceil(len(flats) / len(blocks)))
            for k, i in enumerate(flats):
                b = blocks[min(k // per, len(blocks) - 1)]
                out[i] = {"street": b, "no": "Flat %d" % (k % per + 1)}
        for i in ii:
            ref += int(rs.choice([1, 1, 1, 1, 2, 3, 7]))
            while ref in used:
                ref += 1
            used.add(ref)
            o = out[i]
            o["ref"] = "CH%06d" % ref
            o["estate"] = e
            o["flat"] = bool(W["flat"][i])
            a = W["arch"][i]
            if a == "PRE":
                o["type"] = str(rs.choice(["House - mid terrace", "House - end terrace"], p=[0.78, 0.22]))
                o["built"] = str(rs.choice(["1900-1929", "before 1900"], p=[0.7, 0.3]))
                o["beds"] = int(rs.choice([2, 3], p=[0.65, 0.35]))
            elif a == "C50":
                o["type"] = str(rs.choice(["House - semi-detached", "House - end terrace", "House - mid terrace"],
                                          p=[0.6, 0.15, 0.25]))
                o["built"] = "1930-1949"
                o["beds"] = int(rs.choice([2, 3], p=[0.4, 0.6]))
            elif a == "B70":
                o["type"] = str(rs.choice(["Bungalow - semi-detached", "Bungalow - terrace"], p=[0.55, 0.45]))
                o["built"] = str(int(1978 + rs.integers(0, 2)))
                o["beds"] = int(rs.choice([1, 2], p=[0.7, 0.3]))
            elif a == "SYS":
                o["type"] = str(rs.choice(["Flat", "Maisonette"], p=[0.74, 0.26]))
                o["built"] = str(int(1966 + rs.integers(0, 2)))
                o["beds"] = int(rs.choice([1, 2, 3], p=[0.35, 0.5, 0.15]))
            elif a == "NF05":
                o["type"] = "Flat"
                o["built"] = "2006"
                o["beds"] = int(rs.choice([1, 2], p=[0.55, 0.45]))
            else:
                y0 = {"M80": 1985, "M90": 1992, "N05": 2004}[a]
                o["type"] = str(rs.choice(["House - semi-detached", "House - end terrace", "House - mid terrace",
                                           "House - detached"], p=[0.5, 0.18, 0.27, 0.05]))
                o["built"] = str(int(y0 + rs.integers(0, 2)))
                o["beds"] = int(rs.choice([2, 3, 4], p=[0.3, 0.6, 0.1]))
            o["heating"] = "Electric storage heaters" if W["heat"][i] == "electric" else "Gas boiler"
            o["address"] = "%s %s" % (o["no"], o["street"]) if not o["flat"] else "%s, %s" % (o["no"], o["street"])
    return out


@functools.lru_cache(maxsize=1)
def days():
    """The day of the month of each recorded event, drawn on the systems' own stream; an event in the same month as
    an inspection of the same home is dated before it when it fed that reading (a works item, a key return)."""
    W = world()
    rs = np.random.default_rng([C.SEED, 72])
    T = W["ten"]
    t_start = np.array([1 + int(rs.integers(0, days_in(t[1]) if t[1] >= C.M0 else 28)) for t in T])
    t_end = np.zeros(len(T), int)
    # a tenancy that passes the home on ends on the day the next one begins; a re-let begins on the let date
    nxt = {}
    by_home = {}
    for k, t in enumerate(T):
        by_home.setdefault(t[0], []).append(k)
    for i, ks in by_home.items():
        for a, b in zip(ks[:-1], ks[1:]):
            nxt[a] = b
    for k, t in enumerate(T):
        if t[2] is None:
            continue
        if t[3] in ("succession", "mutual exchange") and k in nxt:
            t_end[k] = t_start[nxt[k]]
        else:
            t_end[k] = 1 + int(rs.integers(0, days_in(t[2])))
    # a void's let date is the next tenancy's start; if the void began and ended in one month, the let follows
    for k, t in enumerate(T):
        if t[2] is not None and t[3] not in ("succession", "mutual exchange") and k in nxt:
            b = nxt[k]
            if T[b][1] == t[2] and t_start[b] <= t_end[k]:
                t_start[b] = min(days_in(t[2]), t_end[k] + 1 + int(rs.integers(0, 6)))
                if t_start[b] <= t_end[k]:
                    t_end[k] = t_start[b] - 1
    c_day = np.array([2 + int(rs.integers(0, days_in(c[1]) - 1)) for c in W["certs"]])
    # a re-let inspection in the month the keys came back is after the key return
    ends = {}
    for k, t in enumerate(T):
        if t[2] is not None and t[3] not in ("succession", "mutual exchange"):
            ends[(t[0], t[2])] = t_end[k]
    for j, c in enumerate(W["certs"]):
        e = ends.get((c[0], c[1]))
        if e is not None and c_day[j] <= e:
            c_day[j] = min(days_in(c[1]), e + 1 + int(rs.integers(0, 4)))
            if c_day[j] <= e:
                c_day[j] = e  # the inspection on the day the keys came back
    cert_days = {}
    for j, c in enumerate(W["certs"]):
        cert_days.setdefault((c[0], c[1]), []).append(int(c_day[j]))
    w_day = np.zeros(len(W["works"]), int)
    for j, w in enumerate(W["works"]):
        cd = cert_days.get((w[0], w[2]))
        if cd:
            lo = min(cd)
            w_day[j] = 1 + int(rs.integers(0, max(1, lo - 1)))
            if w_day[j] >= lo:
                w_day[j] = max(1, lo - 1)
        else:
            w_day[j] = 1 + int(rs.integers(0, days_in(w[2])))
    return {"t_start": t_start, "t_end": t_end, "c_day": c_day, "w_day": w_day}
