"""The Calder Approaches marine pollution unit's systems around core.py's world: the names and codes, the people, the
satellites, the aircraft and the process each file's rows come from (the radar service's deliveries and re-processing,
the scene catalogue, the matching runs, the verification flights, the patrols and the tracking log, the AIS transit
counts). Nothing here sets a result: every quantity a step estimates is core.py's world.

core.world() keeps each patrol's time inside the function, so WORLD() runs it once with a recording generator
(the same draws, logged) and reads the patrol times and each find's patrol back from the log.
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
    "runs": "ais_matching_runs.csv", "transits": "ais_monthly_transits.csv", "patrols": "patrol_flights.csv",
    "track": "slick_tracking_log.csv", "verif": "verification_flights.csv",
    "handbook": "radar_service_handbook.pdf", "policy": "patrol_policy_2027.docx",
    "manual": "aircraft_operations_manual.pdf", "notice": "notice_to_mariners_2025_14.pdf",
    "register": "sector_register.xlsx",
    "maint": "aircraft_maintenance_log.csv", "buoy": "wave_buoy_hourly.csv", "fish": "fishing_licence_register.csv",
}
DISTRACTORS = (FILES["maint"], FILES["buoy"], FILES["fish"])

# sector: unit code, the radar service's area-of-interest code, the unit's name, the service's spelling, area km2,
# distance from the base airfield (nautical miles), the AIS lanes before and after the scheme
SECTORS = {
    "AV": ("CAL-01", "AOI-0417", "Avon Lane", "AVON LANE TSS", 1874, 22),
    "BR": ("CAL-02", "AOI-0418", "Brannock Deep", "BRANNOCK DEEP", 2410, 61),
    "CA": ("CAL-03", "AOI-0419", "Carrick Inshore", "CARRICK INSHORE ZONE", 1133, 14),
    "DU": ("CAL-04", "AOI-0420", "Dunmore Lane", "DUNMORE LANE", 1652, 37),
    "EL": ("CAL-05", "AOI-0421", "Ellery Bank", "ELLERY BANKS", 2795, 74),
    "FE": ("CAL-06", "AOI-0422", "Fenwick Shoal", "FENWICK SHOALS", 1290, 48),
    "GL": ("CAL-07", "AOI-0423", "Glasson Outer", "GLASSON OUTER GROUND", 3120, 88),
}
# AIS lanes: (code before 1 July 2025, code from it, share of the sector's transits)
LANES = {
    "AV": [("AV1", "AVL-NE", 0.52), ("AV2", "AVL-SW", 0.48)],
    "BR": [("BD1", "BRD-N", 0.55), ("BD2", "BRD-S", 0.45)],
    "CA": [("CI1", None, 0.30), ("CI2", "CRK-S", 0.70)],
    "DU": [("DL1", "DML-N", 0.50), ("DL2", "DML-S", 0.50)],
    "EL": [("EB1", "ELB-E", 0.58), ("EB2", "ELB-W", 0.42)],
    "FE": [("FS1", "FNS-N", 0.47), ("FS2", "FNS-S", 0.53)],
    "GL": [("GO1", "GLO-N", 0.51), ("GO2", "GLO-S", 0.49)],
}
TSS_LANE = "DML-NI"            # the Dunmore lane's new inshore northbound lane, from 1 July 2025
# fixed passes (two satellites a day over the area, renamed by the service in 2024) and the commercial scenes
SAT_FIXED = {"am": ("NS-RA1", "NSR-1A"), "pm": ("NS-RA2", "NSR-1B")}
SAT_COMM = ("TERRAVUE-3", "TERRAVUE-4")
RENAME = dt.datetime(2024, 3, 1, tzinfo=UTC)
AIRCRAFT = ("Calder 1", "Calder 2")             # the contractor's two patrol aircraft
CHARTERS = ("G-RVBA (chartered)", "G-RVBC (chartered)", "G-RVBE (chartered)", "G-OCSL (chartered)", "G-OCSM (chartered)", "G-NHAV (chartered)")   # chartered when both are committed
CHARTER = CHARTERS[0]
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
    """core.world() and, per sector, its patrols: (patrol times, the patrol index of each find)."""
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
        j = max(i for i, e in enumerate(log) if e[0] == "integers")
        days = log[j][2]
        assert log[j + 1][0] == "uniform" and log[j + 1][1][:2] == (8, 16)
        pt = np.sort(days * 24 + log[j + 1][2])
        b, life = w["births"], w["life"]
        pos = j + 2
        of = []
        for n, t in enumerate(pt):
            live = np.where((b <= t) & (b + life > t))[0]
            name, a, out = log[pos]
            assert name == "random" and len(out) == live.size
            pos += 1
            seen = live[out < C.P_SEE]
            for i in seen:
                assert log[pos][0] == "random"
                back = log[pos + 1][2]
                assert log[pos + 1][0] == "uniform"
                pos += 2
                if b[i] + life[i] > t + back:
                    assert log[pos][0] == "random" and log[pos][1] == ()
                    pos += 1
                of.append((n, int(i), float(back)))
        assert pos == len(log) and len(of) == len(w["finds"])
        for (n, i, back), f in zip(of, w["finds"]):
            assert back == f[3]
        P[k] = dict(pt=pt, find_patrol=np.array([n for n, _, _ in of]), find_slick=np.array([i for _, i, _ in of]))
    return W, P


def month_label(i):
    return "%04d-%02d" % (2021 + i // 12, i % 12 + 1)
