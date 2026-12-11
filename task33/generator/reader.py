"""The cut pack parsed back into the arrays core.py's estimators take, one dict per sector, from target/ alone:

  sector_register.xlsx            the AOI, sector code and name of each sector
  radar_scenes_2021_2026.csv      each sector's scene times (UTC hours from 1 January 2021) and usable flags
  radar_alerts_2021_2026.csv      the alerts, each id once (re-processed deliveries dropped), timed by its scene
  ais_matching_runs.csv           the named vessel at the scene date (and its passage) and at the twenty shifted dates
  verification_flights.csv        flown, hours after the scene, oil found
  slick_tracking_log.csv          each find's usable-scene checks and its return leg (hours after the find, seen)
  ais_monthly_transits.csv        the monthly transits, every lane summed (filled months as filled)

The transit weights the radar's catch spreads discharges by are the counted transits (no expected count ships).
"""
import csv
import datetime as dt
import functools
import os
import re
import sys

import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
TARGET = os.path.join(os.path.dirname(HERE), "target")
T0 = dt.datetime(2021, 1, 1, tzinfo=dt.timezone.utc)
SHIFTS = list(range(-10, 0)) + list(range(1, 11))
KEY_OF_NAME = {"Avon Lane": "AV", "Brannock Deep": "BR", "Carrick Inshore": "CA", "Dunmore Lane": "DU",
               "Ellery Bank": "EL", "Fenwick Shoal": "FE", "Glasson Outer": "GL"}


def _rows(name, target):
    with open(os.path.join(target, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def hrs(s):
    """ISO 8601 with Z or an offset, or 'YYYY-MM-DD HH:MM' in UTC, to hours from 1 January 2021 UTC."""
    s = s.strip()
    if s.endswith("Z"):
        t = dt.datetime.strptime(s[:-1], "%Y-%m-%dT%H:%M").replace(tzinfo=dt.timezone.utc)
    elif re.search(r"[+-]\d\d:\d\d$", s):
        t = dt.datetime.fromisoformat(s)
    else:
        t = dt.datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=dt.timezone.utc)
    return (t - T0).total_seconds() / 3600.0


def register(target=TARGET):
    wb = load_workbook(os.path.join(target, "sector_register.xlsx"), read_only=True)
    ws = wb["Sectors"]
    rows = list(ws.iter_rows(values_only=True))
    i = [n for n, r in enumerate(rows) if r and r[0] == "Sector code"][0]
    hdr = rows[i]
    reg = {}
    for r in rows[i + 1:]:
        if not r or not r[0]:
            continue
        d = dict(zip(hdr, r))
        reg[KEY_OF_NAME[d["Sector"]]] = d
    return reg


@functools.lru_cache(maxsize=None)
def read_all(target=TARGET):
    reg = register(target)
    by_aoi = {d["Radar AOI"]: k for k, d in reg.items()}
    by_code = {d["Sector code"]: k for k, d in reg.items()}
    by_name = {d["Sector"]: k for k, d in reg.items()}
    W = {k: {} for k in reg}
    meta = {}

    # scenes
    sc = {k: [] for k in reg}
    for r in _rows("radar_scenes_2021_2026.csv", target):
        sc[by_aoi[r["aoi"]]].append((hrs(r["acquired_utc"]), r["usable_for_oil"] == "Y", r["scene_id"]))
    scene_time = {}
    for k in reg:
        s = sorted(sc[k], key=lambda x: (x[0], x[2]))
        W[k]["sc"] = np.array([x[0] for x in s])
        W[k]["ok"] = np.array([x[1] for x in s])
        for x in s:
            scene_time[x[2]] = x[0]
    meta["scenes"] = sum(W[k]["sc"].size for k in reg)

    # alerts, each id once
    seen, alerts = set(), {k: [] for k in reg}
    dups = 0
    offset_rows = 0
    for r in _rows("radar_alerts_2021_2026.csv", target):
        if r["alert_id"] in seen:
            dups += 1
            continue
        seen.add(r["alert_id"])
        t = scene_time[r["scene_id"]]
        offset_rows += int(not r["scene_time"].endswith("Z"))
        assert abs(hrs(r["scene_time"]) - t) < 1e-6
        alerts[by_aoi[r["aoi"]]].append((r["alert_id"], t))
    meta["duplicate alert rows"] = dups
    meta["alert rows with an offset"] = offset_rows

    # matching runs
    runs = {}
    for r in _rows("ais_matching_runs.csv", target):
        d = runs.setdefault(r["alert_id"], {})
        d[int(r["date_shift_days"])] = (r["mmsi"].strip() != "", hrs(r["passage_utc"]) if r["passage_utc"] else np.nan)
    # verification flights
    ver = {}
    for r in _rows("verification_flights.csv", target):
        ver[r["alert_id"]] = (float(r["hours_after_scene"]), r["outcome"].strip().upper() == "OIL")
    for k in reg:
        A = sorted(alerts[k], key=lambda x: x[0])
        ids = [a for a, _ in A]
        W[k]["alert_ids"] = ids
        W[k]["a_t"] = np.array([t for _, t in A])
        W[k]["match"] = np.array([runs[a][0][0] for a in ids])
        W[k]["pas"] = np.array([runs[a][0][1] for a in ids])
        W[k]["plac"] = np.array([[runs[a][s][0] for s in SHIFTS] for a in ids], dtype=bool).reshape(len(ids), 20)
        # each shifted-date match's passage before the shifted search time (hours), NaN where no ship is named
        W[k]["plac_off"] = np.array([[(t + 24.0 * s - runs[a][s][1]) if runs[a][s][0] else np.nan for s in SHIFTS]
                                     for a, t in A], dtype=float).reshape(len(ids), 20)
        W[k]["ver"] = np.array([a in ver for a in ids])
        W[k]["delay"] = np.array([ver[a][0] if a in ver else np.nan for a in ids])
        W[k]["conf"] = np.array([a in ver and ver[a][1] for a in ids])

    # the tracking log
    finds = {}
    for r in _rows("slick_tracking_log.csv", target):
        f = finds.setdefault(r["find_ref"], dict(k=by_name[r["sector"]], g=[], s=[], back=None, sb=None))
        g, s = float(r["hours_after_find"]), r["seen_again"] == "Y"
        if r["check_source"] == "aircraft return leg":
            f["back"], f["sb"] = g, s
        else:
            f["g"].append(g)
            f["s"].append(s)
    for k in reg:
        W[k]["finds"] = []
    for ref in sorted(finds):
        f = finds[ref]
        assert f["back"] is not None
        g = np.array(f["g"], float)
        W[f["k"]]["finds"].append((g, np.ones(g.size, bool), np.array(f["s"], bool), f["back"], f["sb"]))
    meta["finds"] = len(finds)

    # monthly transits
    tr = {k: np.zeros(72) for k in reg}
    filled = 0
    for r in _rows("ais_monthly_transits.csv", target):
        y, m = map(int, r["month"].split("-"))
        tr[by_code[r["sector_code"]]][(y - 2021) * 12 + m - 1] += int(r["transits"])
        filled += int(r["source"] != "receiver")
    T_H = 2191 * 24.0
    for k in reg:
        W[k]["tr"] = tr[k].astype(int)
        W[k]["mean_tr"] = tr[k].astype(float)
        W[k]["mid"] = (np.arange(72) + 0.5) * T_H / 72
    meta["filled lane rows"] = filled
    return W, meta
