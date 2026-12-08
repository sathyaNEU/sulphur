"""The Corran Harbour Authority around core.py's world: the people, the districts' codes and depots, each aid's number,
name, structure details and lantern unit, the calendar helpers and the file names. Every array comes from
core.world(core.SEED); nothing here moves a dial of the core. The texture drawn here (names, numbers, positions,
characters) uses its own random streams, so it never touches the world's draws."""
import datetime as dt
import os
import sys
from functools import lru_cache
from zoneinfo import ZoneInfo

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402

ORG = "Corran Harbour Authority"
TZ = ZoneInfo("Australia/Hobart")
UTC = dt.timezone.utc
PEOPLE = {"harbour_master": "Kevin Parker", "engineering": "Lisa Ramirez", "marine_services": "Sherry Reid"}
CODE = {"Harbour Entrance": "HEN", "Main Channel": "MCH", "Inner Basin": "INB", "East Passage": "EPA",
        "Marina Approach": "MAR", "North Arm": "NAR", "Kelp Bay": "KEL", "Outer Banks": "OBK", "Southern Reach": "SRE"}
DEPOT = {"N": "Ketch Point", "S": "Swanwick"}
CATEGORY = {0.2: 1, 1.0: 2, 3.0: 3}
REC0 = dt.date(2019, 10, 1)
FWD0 = dt.date(2027, 10, 1)
CLIM0 = dt.date(1965, 10, 1)
FILES = {
    "register": "aids_register.csv",
    "faults": "fault_reports.csv",
    "rounds": "inspection_rounds.csv",
    "ais": "ais_passages_nightly.csv",
    "telemetry": "lantern_telemetry.sqlite",
    "lfaults": "lantern_faults.csv",
    "solar": "solar_exposure_daily.csv",
    "almanac": "harbour_almanac_2019-2029.csv",
    "standard": "aton_availability_standard.pdf",
    "datasheet": "halcyon_sl40_datasheet.pdf",
    "plan": "inspection_plan_2027-28.xlsx",
    "works": "works_programme_2027-28.xlsx",
    "returns": "availability_returns_2019-2027.xlsx",
    "moorings": "mooring_chain_inspections_2019-2027.csv",
    "spares": "lamp_spares_stock_2027-09.xlsx",
}
DISTRACTORS = [FILES["moorings"], FILES["spares"]]
# district centres (decimal degrees) for the aids' charted positions
CENTRE = {"HEN": (-42.212, 147.418), "MCH": (-42.168, 147.352), "INB": (-42.121, 147.331), "EPA": (-42.149, 147.462),
          "MAR": (-42.097, 147.358), "NAR": (-42.021, 147.297), "KEL": (-42.064, 147.505), "OBK": (-42.262, 147.511),
          "SRE": (-42.301, 147.336)}
FEATURES = ["Wedge", "Garnet", "Tinderbox", "Gull", "Kestrel", "Blackstone", "Pelican", "Saltpan", "Cutter", "Mussel",
            "Sloping", "Arch", "Needle", "Bream", "Flathead", "Whaler", "Shag", "Tern", "Cormorant", "Oyster",
            "Scallop", "Mutton Bird", "Heron", "Barrel", "Anchor", "Hulk", "Sheoak", "Wattle", "Banksia", "Myrtle",
            "Corran", "Ketch", "Swanwick", "Pilot", "Spit", "Reef", "Coal", "Lime", "Sandy", "Long", "Black Rock",
            "Seal", "Penguin", "Albatross", "Dolphin", "Kelp", "Weed", "Ironbark", "Stringybark", "Fern", "Cove",
            "Pinnace", "Lugger", "Schooner", "Brig", "Ferry", "Signal", "Battery", "Quarantine", "Customs", "Salmon",
            "Trumpeter", "Gurnard", "Wrasse", "Leatherjacket", "Abalone", "Crayfish", "Periwinkle", "Limpet",
            "Cockle", "Muttonfish", "Boatswain", "Gannet", "Petrel", "Prion", "Skua", "Plover", "Curlew", "Egret"]


@lru_cache(maxsize=1)
def world():
    return C.world(C.SEED)


def night_date(t):
    """the calendar date a night of the record begins on (t counted from 1 October 2019)."""
    return REC0 + dt.timedelta(days=int(t))


def clim_date(i):
    return CLIM0 + dt.timedelta(days=int(i))


def sunset_utc(t):
    """sunset at the harbour on the evening of night t (t from 1 October 2019), from the almanac's own reckoning:
    local apparent noon at 147.33 E, with the equation of time, and half the day's light after it."""
    d = night_date(t)
    doy = (d - dt.date(d.year, 1, 1)).days
    b = 2 * np.pi * (doy - 81) / 364.0
    eot = 9.87 * np.sin(2 * b) - 7.53 * np.cos(b) - 1.5 * np.sin(b)
    noon_utc = 12.0 - 147.33 / 15.0 - eot / 60.0
    hd = float(C.HDALL[C.OFF + int(t)])
    h = noon_utc + (24.0 - hd) / 2.0
    return dt.datetime(d.year, d.month, d.day, tzinfo=UTC) + dt.timedelta(hours=h)


@lru_cache(maxsize=1)
def aids():
    """one record per aid in core order: number, name, district, code, depot, structure, monitored, and the
    register's texture."""
    W = world()
    r = np.random.default_rng([C.SEED, 701])
    n = W["NA"]
    nums = np.sort(r.choice(np.arange(1012, 9870), n, replace=False))
    feats = list(FEATURES)
    out = []
    mk = {int(k): i for i, k in enumerate(W["mk"])}
    lat_n = {}
    for k in range(n):
        g = int(W["ga"][k])
        name = C.NAMES[g]
        code = CODE[name]
        buoy = bool(W["buoy"][k])
        mon = bool(W["mon"][k])
        f = feats[int(r.integers(0, len(feats)))]
        if buoy:
            shape = int(r.integers(0, 5))
            side = "Port" if r.random() < 0.5 else "Starboard"
            lat_n[code] = lat_n.get(code, 0) + 1
            nm = ["%s No. %d Buoy" % (name, lat_n[code]), "%s Shoal Buoy" % f, "%s %s Hand Buoy" % (f, side),
                  "%s Cardinal Buoy" % f, "%s Spit Buoy" % f][shape]
            char = {"Port": "Fl R 3s", "Starboard": "Fl G 3s"}[side] if shape in (0, 2) else (
                "Q(3) 10s" if shape == 3 else ["Fl Y 4s", "Fl(2) R 6s", "Fl(2) G 6s"][int(r.integers(0, 3))])
            struct = "buoy"
        else:
            shape = int(r.integers(0, 5))
            nm = ["%s Beacon" % f, "%s Point Light" % f, "%s Rock Beacon" % f, "%s Leading Light" % f,
                  "%s Pile Light" % f][shape]
            char = ["Fl(2) 5s", "Iso 4s", "Oc 6s", "Fl 2.5s", "Q R"][int(r.integers(0, 5))]
            struct = "beacon"
        la, lo = CENTRE[code]
        rec = dict(k=k, no=int(nums[k]), name=nm, district=name, code=code, g=g, depot=DEPOT[C.D[g][6]],
                   category=CATEGORY[float(C.D[g][1])], structure=struct, buoy=buoy, monitored=mon, char=char,
                   lat=round(la + r.normal(0, 0.012), 4), lon=round(lo + r.normal(0, 0.016), 4),
                   range_nm=[2, 3, 3, 4, 4, 5][int(r.integers(0, 6))] if not mon else 4,
                   commissioned=dt.date(int(r.integers(1974, 2018)), int(r.integers(1, 13)), int(r.integers(1, 28))))
        if mon:
            i = mk[k]
            rec["unit"] = "SL40-%06d" % int(r.integers(100000, 999999))
            rec["lamp_ah"] = float(W["L"][i])
            c0 = float(W["C0"][i])
            rec["battery_ah"] = int(round(c0 / 20.0) * 20)
            rec["panel_w"] = int(round(float(W["Y"][i]) / 0.05 / 5.0) * 5)
            rec["battery_installed"] = REC0 - dt.timedelta(days=int(round(float(W["age0"][i]) * 365.25)))
            rec["lantern_fitted"] = min(rec["battery_installed"], dt.date(2019, 9, 1)) - dt.timedelta(
                days=int(r.integers(0, 400)))
            rec["model"] = "Halcyon SL-40"
            rec["i"] = i
        else:
            rec["model"] = ["Tidemark T3", "Tidemark T3", "Brightline BL-2", "Brightline BL-2", "Tidemark T5"][
                int(r.integers(0, 5))]
        out.append(rec)
    # unit serials unique
    seen = set()
    for a in out:
        if "unit" in a:
            while a["unit"] in seen:
                a["unit"] = "SL40-%06d" % (int(a["unit"][5:]) + 7)
            seen.add(a["unit"])
    return out


def prefixed(a):
    return "%s/%04d" % (a["code"], a["no"])
