"""Lorne Firth Council's systems around core.py's world: the names, the station and gauge codes, each gauge's datum
and median flow, the people, and the process each file's rows come from (the telemetry outages, the modem retries,
Dunlin Bay's relocation, the river peaks' clock, the rain loggers' minutes). Nothing here sets a result: every
quantity a step estimates is core.py's.
"""
import datetime as dt
import functools
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402

UTC = dt.timezone.utc
EPOCH = dt.datetime(2000, 1, 1, tzinfo=UTC)
ORG = "Lorne Firth Council"
PORT = "Lorne Firth Port Authority"
PEOPLE = {"flood": "Alexandra Thompson", "hydrometry": "Donald Warren", "harbour": "Martyn Jones"}
NAMES = C.NAMES
TOWNS = C.TOWNS
AS_OF = "2027-01-08"

FILES = {
    "tides": "tide_gauge_high_waters.csv", "tgreg": "tide_gauge_register.csv", "msl": "monthly_mean_sea_level.csv",
    "tables": "tide_tables_2027.csv", "surveys": "hydrographic_surveys.csv", "dredge": "dredging_log.xlsx",
    "plan": "port_dredging_plan_2027.pdf", "peaks": "river_peaks.csv", "rreg": "river_gauge_register.xlsx",
    "tips": "rain_gauge_tips.csv", "checks": "rain_gauge_field_checks.csv", "assets": "rain_gauge_asset_register.xlsx",
    "manual": "tipping_bucket_manual.pdf", "weigh": "glenarrow_weighing_gauge.csv",
    "policy": "flood_warning_policy_2027.pdf", "calls": "flood_line_calls_2024_2026.csv",
    "defence": "coastal_defence_inspections.xlsx",
}
DISTRACTORS = (FILES["calls"], FILES["defence"])

# ---------------------------------------------------------------------------------------------- tide gauges
TIDE = {  # code, site, chart-datum offset (heights above chart datum = the world's height + offset)
    "A": ("LF-TG01", "Arnmouth Pier", 2.71),
    "B": ("LF-TG02", "Brackley Quay", 2.94),
    "C": ("LF-TG03", "Carran Harbour", 3.08),
    "D": ("LF-TG04", "Dunlin Bay Slip", 2.43),
}
# Dunlin Bay's gauge moved from the old slip to the lifeboat pier on 16 May 2018; until then it logged on the old
# tide gauge zero, 0.372 m below chart datum
RELOC = dt.datetime(2018, 5, 16, 10, 0, tzinfo=UTC)
TGZ_BELOW_CD = 0.372


def dyear(d):
    """decimal year as core.py counts it: 2000 + days since 1 January 2000 over the mean year."""
    return 2000.0 + (d - EPOCH).total_seconds() / 86400.0 / C.YR


def from_dyear(t):
    return EPOCH + dt.timedelta(days=(float(t) - 2000.0) * C.YR)


def cycle_time(c):
    """a high water's clock time, to the minute: cycle c of the mean semidiurnal cycle after 1 January 2000."""
    t = EPOCH + dt.timedelta(hours=float(c) * C.CYCLE_H)
    return t.replace(second=0, microsecond=0) + dt.timedelta(minutes=1 if t.second >= 30 else 0)


def telemetry_outages():
    """the council's telemetry outstation went down a few times; every tide gauge loses the same high waters."""
    r = np.random.default_rng([C.SEED, 901])
    out = []
    for _ in range(9):
        t0 = 2012.3 + 14.5 * r.random()
        out.append((t0, t0 + r.uniform(1.5, 13.0) / C.YR))
    out.append((2016.62, 2016.62 + 26.0 / C.YR))      # the outstation's replacement, summer 2016
    return sorted(out)


# ---------------------------------------------------------------------------------------------- the channel
REACHES = [("R1", "Outer reach, Dunlin Bay to Ardnish Point", 0.0, 6.2),
           ("R2", "Middle reach, Ardnish Point to Carran", 6.2, 13.8),
           ("R3", "Inner reach, Carran to Brackley Quay", 13.8, 19.5)]
PLAN_DATE = dt.date(2027, 4, 20)
PLAN_START = dt.date(2027, 3, 22)

# ---------------------------------------------------------------------------------------------- rivers
RIVERS = {  # town: (river, upstream station, its median flow; town station, its median flow, former code)
    "B": ("Brack Water", ("234118", "Brack Water at Dalnavert", 38.0), ("234131", "Brack Water at Brackley Quay", 52.0, None)),
    "E": ("Elm Water", ("235207", "Elm Water at Tornacraig", 61.0), ("235224", "Elm Water at Elmsford", 84.0, None)),
    "F": ("River Fenn", ("236102", "River Fenn at Auchenvey", 27.0), ("236115", "River Fenn at Fennick", 33.0, "FN/2")),
    "H": ("Hallow Water", ("237009", "Hallow Water at Glenturrock", 95.0), ("237020", "Hallow Water at Hallowmoss", 120.0, "HM/1")),
}
TELEMETRY = dt.datetime(2019, 1, 1, tzinfo=UTC)      # the 2019 telemetry change: new station codes, two new gauges


def flow(median, v):
    q = median * math.exp(v)
    return round(q, 2) if q < 100 else round(q, 1)


def warn_flow(k):
    return round(RIVERS[k][2][2] * math.exp(LEVELS()["WL"][k]), 1)


# ---------------------------------------------------------------------------------------------- rain gauges
RAIN = {  # gauge id, site, model, serial, first installed
    "A": ("RG-ARN", "Arnmouth depot", "TB-200", "C20-0471", dt.date(2006, 3, 14)),
    "B": ("RG-BRQ", "Brackley Quay pumping station", "TB-200", "C20-0388", dt.date(2004, 9, 2)),
    "C": ("RG-CAR", "Carran school roof", "TB-200", "C20-0522", dt.date(2007, 6, 21)),
    "D": ("RG-DUN", "Dunlin Bay lifeboat station", "TB-200", "C20-0603", dt.date(2009, 11, 5)),
    "E": ("RG-ELM", "Elmsford recycling centre", "TB-200", "C20-0539", dt.date(2008, 2, 27)),
    "F": ("RG-FEN", "Fennick park", "TB-200S", "C2S-1107", dt.date(2013, 5, 8)),
    "G": ("RG-GLN", "Glenarrow reservoir", "TB-200S", "C2S-1021", dt.date(2011, 8, 30)),
    "H": ("RG-HAL", "Hallowmoss water works", "TB-200", "C20-0455", dt.date(2005, 10, 11)),
}
CONTRACT_SWITCH = 2024.5      # the maintenance contract passed from one firm to the other in July 2024
FIRMS = ("Clydeside Hydrometrics", "Burnfoot Environmental")


def renewal_date(k):
    return from_dyear(C.PLUV[k]["inst"]).date()


# ---------------------------------------------------------------------------------------------- the world, once
@functools.lru_cache(maxsize=None)
def WORLD():
    return C.coastal_world(), C.river_world(), C.pluvial_world()


@functools.lru_cache(maxsize=None)
def LEVELS():
    CW, RW, PW = WORLD()
    return {"AL": {k: C.alert_level(k, CW) for k in C.COAST},
            "WL": {k: C.warn_level(k) for k in C.RIVER},
            "TL": {k: C.pluv_level(k, PW) for k in C.PLUV}}


def coastal_alert_cd(k):
    return round(LEVELS()["AL"][k] + TIDE[k][2], 2)
