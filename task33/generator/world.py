"""The contractor's systems around core.py's world: the names and codes, the people, the satellites, the aircraft
and the process each file's rows come from (the radar service's deliveries and re-processing, the scene catalogue,
the matching runs, the verification flights, the sorties and the tracking log, the AIS lane counts). Nothing here
sets a result: every quantity a step estimates is core.py's world.

core.world() keeps each sortie's time inside the function, so WORLD() runs it once with a recording generator
(the same draws, logged) and reads the sortie times and each find's sortie and slick back from the log.
"""
import datetime as dt
import functools
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402

UTC = dt.timezone.utc
T0 = dt.datetime(2021, 1, 1, tzinfo=UTC)          # core.py's hour 0
ORG = "Calder Aerial Surveillance Ltd"           # the contractor that flies the coastguard's surveillance
AGENCY = "Calder Coastguard Agency"               # the coastguard, the contract's client
CONTRACT = "CCA/AS/2020/04"
SERVICE = "Northsat Ocean Services"
AS_OF = "2027-01-12"
PEOPLE = {"head": "Peter Blake", "ops": "Kate Reid", "analyst": "Graham Thomas"}
KEYS = C.KEYS
NAMES = C.NAMES

FILES = {
    "alerts": "radar_alerts_2021_2026.csv", "scenes": "radar_scenes_2021_2026.csv",
    "runs": "ais_matching_runs.csv", "transits": "ais_monthly_transits.csv", "sorties": "patrol_sorties.csv",
    "track": "slick_tracking_log.csv", "verif": "verification_flights.csv",
    "handbook": "radar_service_handbook.pdf", "policy": "patrol_policy_2027.docx",
    "manual": "aircraft_operations_manual.pdf", "notice": "notice_to_mariners_2025_14.pdf",
    "register": "sector_register.xlsx",
    "maint": "aircraft_maintenance_log.csv", "buoy": "wave_buoy_hourly.csv", "fuel": "airfield_fuel_uplifts.csv",
}
DISTRACTORS = (FILES["maint"], FILES["buoy"], FILES["fuel"])

# sector: unit code, the radar service's area-of-interest code, the unit's name, the service's spelling, area km2,
# distance from the base airfield (nautical miles)
SECTORS = {
    "AV": ("CAL-01", "AOI-0417", "Avon Lane", "AVON LANE TSS", 1874, 22),
    "BR": ("CAL-02", "AOI-0418", "Brannock Deep", "BRANNOCK DEEP", 2410, 61),
    "CA": ("CAL-03", "AOI-0419", "Carrick Inshore", "CARRICK INSHORE ZONE", 1133, 14),
    "DU": ("CAL-04", "AOI-0420", "Dunmore Lane", "DUNMORE LANE", 1652, 37),
    "EL": ("CAL-05", "AOI-0421", "Ellery Bank", "ELLERY BANKS", 2795, 74),
    "FE": ("CAL-06", "AOI-0422", "Fenwick Shoal", "FENWICK SHOALS", 1290, 48),
    "GL": ("CAL-07", "AOI-0423", "Glasson Outer", "GLASSON OUTER GROUND", 3120, 88),
}
# AIS lane codes: core.py's lane keys to the codes the AIS service reports
LANE_CODE = {"AV": "AVL", "BR": "BRD", "CRK-S": "CRK-S", "CRK-N": "CRK-N", "DML": "DML", "DML-NI": "DML-NI",
             "EL": "ELB", "FE": "FNS", "GL": "GLO"}
CORE_LANE = {v: k for k, v in LANE_CODE.items()}
TSS_LANE = "DML-NI"
# the two platforms on fixed passes (renamed by the service in March 2024) and the partner scenes
SAT_FIXED = {0: ("NS-RA1", "NSR-1A"), 1: ("NS-RA2", "NSR-1B")}
SAT_COMM = ("TERRAVUE-3", "TERRAVUE-4")
RENAME = dt.datetime(2024, 3, 1, tzinfo=UTC)
AIRCRAFT = ("Calder 1", "Calder 2", "Calder 3")  # the contractor's three patrol aircraft
BASE = "Ravensby airfield"


def when(h):
    """core.py's hours to an aware UTC time, to the minute."""
    t = T0 + dt.timedelta(hours=float(h))
    return (t + dt.timedelta(seconds=30)).replace(second=0, microsecond=0)


def hours(t):
    return (t - T0).total_seconds() / 3600.0


def stamp(t):
    return t.strftime("%Y-%m-%d %H:%M")


class _Rec:
    """A numpy Generator that logs each call and its result; the draws are the generator's own."""

    def __init__(self, g):
        self.g, self.log = g, []

    def __getattr__(self, name):
        f = getattr(self.g, name)

        def call(*a, **kw):
            out = f(*a, **kw)
            self.log.append((name, a, out))
            return out
        return call


@functools.lru_cache(maxsize=None)
def WORLD():
    """core.world() and, per sector, its sorties: (sortie times, the sortie index and slick index of each find)."""
    logs = {}
    orig = C.rng

    def rec(*k):
        g = orig(*k)
        if k and k[0] == "world":
            logs[k[1]] = _Rec(g)
            return logs[k[1]]
        return g
    C.rng = rec
    try:
        W = C.world()
    finally:
        C.rng = orig
    P = {}
    for k in KEYS:
        w, log = W[k], logs[k].log
        npat = C.SECT[k]["pat"] * C.YEARS * 52
        j = [i for i, e in enumerate(log) if e[0] == "uniform" and len(e[1]) == 3 and e[1][1] == C.T_H
             and np.size(e[2]) == int(log[i - 1][2]) and log[i - 1][0] == "poisson"
             and np.ndim(log[i - 1][2]) == 0][-1]
        assert abs(log[j - 1][1][0] - npat) < 1e-9
        pt = np.sort(log[j][2])
        b, life = w["births"], w["life"]
        pos = j + 1
        of = []
        for n, t in enumerate(pt):
            live = np.where((b <= t) & (b + life > t))[0]
            name, a, out = log[pos]
            assert name == "random" and np.size(out) == live.size
            pos += 1
            for i in live[out < C.P_SEE]:
                assert [log[pos + q][0] for q in range(3)] == ["integers", "uniform", "random"]
                pos += 3
                of.append((n, int(i)))
        assert pos == len(log) and len(of) == len(w["finds"])
        P[k] = dict(pt=pt, find_sortie=np.array([n for n, _ in of], int), find_slick=np.array([i for _, i in of], int))
    return W, P


def month_label(i):
    return "%04d-%02d" % (2021 + i // 12, i % 12 + 1)
