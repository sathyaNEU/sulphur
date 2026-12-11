"""The exports in target/ written around core.py's world (world.WORLD()):

  radar_alerts_2021_2026.csv     the radar service's alert deliveries (re-processed deliveries repeat an alert id;
                                 the 2023 deliveries carry the scene time in UK local time with its offset)
  radar_scenes_2021_2026.csv     the service's scene catalogue (satellites renamed in March 2024; a few winds missing)
  ais_matching_runs.csv          the unit's matching run per alert at the scene date and twenty shifted dates
  ais_monthly_transits.csv       monthly AIS transits per sector and lane (lane codes renamed at the July 2025 scheme;
                                 three receiver-outage months filled from the neighbouring station)
  patrol_flights.csv             the patrol sorties, one per sector patrolled
  slick_tracking_log.csv         each slick a patrol found and each later check of it within 48 hours
  verification_flights.csv       the flights sent to alerts and what they found
  aircraft_maintenance_log.csv, wave_buoy_hourly.csv, fishing_licence_register.csv

Every row comes from the world's arrays; the texture (ids, coordinates, notes, lanes) from seeded draws of its own.
"""
import csv
import datetime as dt
import math
import os
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES

def rng(*k):
    return np.random.default_rng([C.SEED, 7707] + [zlib.crc32(str(x).encode()) for x in k])


def _write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(header)
        w.writerows(rows)


def _local(t):
    from zoneinfo import ZoneInfo
    return t.astimezone(ZoneInfo("Europe/London"))


def iso_z(t):
    return t.strftime("%Y-%m-%dT%H:%MZ")


def iso_local(t):
    lt = _local(t)
    off = lt.utcoffset()
    return lt.strftime("%Y-%m-%dT%H:%M") + ("+01:00" if off.total_seconds() == 3600 else "+00:00")


# sector boxes (lat, lon of the south-west corner; height and width in degrees)
BOX = {"AV": (54.92, -1.12, 0.22, 0.38), "BR": (55.18, -0.62, 0.30, 0.46), "CA": (54.70, -1.18, 0.16, 0.28),
       "DU": (54.88, -0.74, 0.20, 0.40), "EL": (55.42, -0.24, 0.34, 0.52), "FE": (54.58, -0.66, 0.18, 0.34),
       "GL": (55.62, 0.18, 0.36, 0.60)}


def scene_table():
    """Per sector: scene ids, UTC times (minute), satellite, wind (m/s, one decimal or blank), usable flag."""
    W, _ = WD.WORLD()
    out = {}
    for k in WD.KEYS:
        w = W[k]
        r = rng("scenes", k)
        aoi = WD.SECTORS[k][1]
        ids, times, sats, winds, use = [], [], [], [], []
        for j, h in enumerate(w["sc"]):
            t = WD.when(h)
            hod = h % 24
            if abs(hod - 5.83) < 1e-6:
                sat = WD.SAT_FIXED["am"][int(t >= WD.RENAME)]
            elif abs(hod - 17.67) < 1e-6:
                sat = WD.SAT_FIXED["pm"][int(t >= WD.RENAME)]
            else:
                sat = WD.SAT_COMM[int(r.random() < 0.4)]
            sid = "%s_%s_%s" % (sat.replace("-", ""), t.strftime("%Y%m%dT%H%M"), aoi[-3:])
            wv = "" if r.random() < 0.0105 else "%.1f" % w["wind"][j]
            ids.append(sid)
            times.append(t)
            sats.append(sat)
            winds.append(wv)
            use.append("Y" if w["ok"][j] else "N")
        assert len(set(ids)) == len(ids)
        out[k] = dict(ids=ids, times=times, sats=sats, winds=winds, use=use)
    return out


def radar_scenes(path, S):
    rows = []
    for k in WD.KEYS:
        s = S[k]
        for j in range(len(s["ids"])):
            mode = "WSM" if s["sats"][j].startswith(("NS", "NSR")) else "SCN-W"
            rows.append((s["ids"][j], WD.SECTORS[k][1], iso_z(s["times"][j]), s["sats"][j], mode, s["winds"][j],
                         s["use"][j]))
    rows.sort(key=lambda x: (x[2], x[1]))
    _write(path, ["scene_id", "aoi", "acquired_utc", "satellite", "beam_mode", "wind_speed_ms", "usable_for_oil"],
           rows)
    return len(rows)


def alert_table(S):
    """Per sector: one record per alert (the world's order), with its id and texture."""
    W, _ = WD.WORLD()
    out = {}
    for k in WD.KEYS:
        w = W[k]
        r = rng("alerts", k)
        sc = w["sc"]
        idx = np.searchsorted(sc, w["a_t"])
        assert np.all(sc[idx] == w["a_t"])
        lat0, lon0, dlat, dlon = BOX[k]
        per_scene = {}
        recs = []
        for i, j in enumerate(idx):
            n = per_scene.get(j, 0) + 1
            per_scene[j] = n
            sid = S[k]["ids"][j]
            area = float(np.exp(r.normal(0.9, 0.85)))
            recs.append(dict(i=i, j=int(j), alert_id="%s-F%02d" % (sid, n), scene_id=sid, t=S[k]["times"][j],
                             lat=lat0 + dlat * r.random(), lon=lon0 + dlon * r.random(), area=area,
                             conf="A" if r.random() < 0.58 else "B"))
        out[k] = recs
    return out


def radar_alerts(path, A):
    r = rng("deliveries")
    rows = []
    for k in WD.KEYS:
        for a in A[k]:
            t = a["t"]
            iso = iso_local(t) if t.year == 2023 else iso_z(t)
            dlv = t + dt.timedelta(hours=float(r.uniform(0.6, 2.4)))
            row = ["NSD-%s" % dlv.strftime("%y%m%d-%H%M"), a["alert_id"], WD.SECTORS[k][1], a["scene_id"], iso,
                   "%.4f" % a["lat"], "%.4f" % a["lon"], "%.2f" % a["area"], a["conf"]]
            rows.append((t, row))
            if r.random() < 0.021:      # re-processed and delivered again, the area re-measured
                t2 = t + dt.timedelta(days=float(r.uniform(9, 70)))
                again = list(row)
                again[0] = "NSD-RP-%s" % t2.strftime("%y%m%d")
                again[7] = "%.2f" % (a["area"] * float(r.uniform(0.9, 1.1)))
                rows.append((t2, again))
    rows.sort(key=lambda x: (x[0], x[1][1]))
    _write(path, ["delivery", "alert_id", "aoi", "scene_id", "scene_time", "centre_lat", "centre_lon", "area_km2",
                  "confidence"], [x[1] for x in rows])
    return len(rows)


def _mmsi_pool():
    r = rng("mmsi")
    mids = [232, 235, 219, 244, 245, 257, 258, 211, 636, 538, 255, 209, 229, 249, 477, 563, 351, 305]
    p = np.array([16, 9, 7, 10, 6, 8, 6, 7, 9, 8, 4, 3, 4, 3, 2, 2, 2, 3], float)
    p /= p.sum()
    pool = set()
    while len(pool) < 3400:
        mid = mids[r.choice(len(mids), p=p)]
        pool.add(mid * 1000000 + int(r.integers(0, 1000000)))
    return sorted(pool)


def ais_runs(path, A):
    W, _ = WD.WORLD()
    pool = _mmsi_pool()
    r = rng("runs")
    shifts = list(range(-10, 0)) + list(range(1, 11))
    rows = []
    for k in WD.KEYS:
        w = W[k]
        own_ship = {}
        for a in A[k]:
            i = a["i"]
            day = a["t"].date()
            exp_2022 = a["t"].year == 2022
            fmt = (lambda m: "%d.0" % m) if exp_2022 else (lambda m: "%d" % m)
            if w["match"][i]:
                m = pool[int(r.integers(0, len(pool)))]
                rows.append((a["alert_id"], 0, day.isoformat(), fmt(m), iso_z(WD.when(w["pas"][i]))))
            else:
                rows.append((a["alert_id"], 0, day.isoformat(), "", ""))
            for c, s in enumerate(shifts):
                d = day + dt.timedelta(days=s)
                if w["plac"][i, c]:
                    m = pool[int(r.integers(0, len(pool)))]
                    r.uniform(0, 12)        # spent, so the identifiers drawn after it stay where they were
                    tp = w["a_t"][i] + 24.0 * s - float(w["plac_off"][i, c])
                    rows.append((a["alert_id"], s, d.isoformat(), fmt(m), iso_z(WD.when(tp))))
                else:
                    rows.append((a["alert_id"], s, d.isoformat(), "", ""))
    rows.sort(key=lambda x: (x[0], x[1]))
    _write(path, ["alert_id", "date_shift_days", "search_date", "mmsi", "passage_utc"], rows)
    return len(rows)


def verification(path, A):
    W, _ = WD.WORLD()
    r = rng("verification")
    rows = []
    nil = ("NIL", "nothing found", "NOTHING FOUND")
    for k in WD.KEYS:
        w = W[k]
        for a in A[k]:
            i = a["i"]
            if not w["ver"][i]:
                continue
            t = WD.when(w["a_t"][i] + w["delay"][i])
            out = "OIL" if w["conf"][i] else nil[int(r.integers(0, 3))]
            rows.append([t, a["alert_id"], (WD.AIRCRAFT + (WD.CHARTER,))[int(r.integers(0, 3))], iso_z(t), "%.2f" % w["delay"][i], out])
    rows.sort(key=lambda x: x[0])
    seq = {}
    out = []
    for row in rows:
        y = row[3][2:4]
        seq[y] = seq.get(y, 0) + 1
        out.append(["VF%s/%d" % (y, seq[y])] + row[1:])
    _write(path, ["tasking_ref", "alert_id", "aircraft", "on_scene_utc", "hours_after_scene", "outcome"], out)
    return len(out)


def patrol_table():
    """Each patrol: sector, its time over the sector (the world's patrol time), the sortie around it, its aircraft."""
    W, P = WD.WORLD()
    r = rng("patrols")
    pats = []
    for k in WD.KEYS:
        dist = WD.SECTORS[k][5]
        for n, h in enumerate(P[k]["pt"]):
            transit = dist / 165.0 + float(r.uniform(0.05, 0.2))
            on0 = h - float(r.uniform(0.15, 0.55))
            on1 = h + float(r.uniform(0.35, 0.9))
            pats.append(dict(k=k, n=n, h=h, take=on0 - transit - float(r.uniform(0.1, 0.25)), on0=on0, on1=on1,
                             land=on1 + transit + float(r.uniform(0.05, 0.2))))
    pats.sort(key=lambda p: (p["take"], p["k"]))
    free = {a: -1e9 for a in WD.AIRCRAFT + WD.CHARTERS}
    spare = 0
    for p in pats:
        ok = [a for a in WD.AIRCRAFT if free[a] <= p["take"] - 0.75]
        if ok:
            a = ok[int(r.integers(0, len(ok)))]
        else:
            a = [c for c in WD.CHARTERS if free[c] <= p["take"] - 0.75][0]
            spare += 1
        free[a] = p["land"]
        p["ac"] = a
    seq = {}
    for p in pats:
        y = WD.when(p["take"]).strftime("%y")
        seq[y] = seq.get(y, 0) + 1
        p["ref"] = "P%s-%04d" % (y, seq[y])
    by = {(p["k"], p["n"]): p for p in pats}
    return pats, by


def patrols(path, pats):
    rows = []
    for p in pats:
        rows.append((p["ref"], WD.when(p["take"]).date().isoformat(), p["ac"], WD.SECTORS[p["k"]][2],
                     WD.stamp(WD.when(p["take"])), WD.stamp(WD.when(p["on0"])), WD.stamp(WD.when(p["on1"])),
                     WD.stamp(WD.when(p["land"]))))
    _write(path, ["patrol_ref", "date", "aircraft", "sector", "take_off_utc", "on_task_from_utc", "on_task_to_utc",
                  "landed_utc"], rows)
    return len(rows)


COLOURS = ("sheen", "silver sheen", "rainbow", "metallic", "discontinuous true colour", "true colour")
SHAPES = ("streak", "patch", "windrows", "thin line", "broken patches", "feathered streak", "wedge")


def tracking(path, S, by):
    W, P = WD.WORLD()
    r = rng("tracking")
    rows = []
    seq = {}
    notes_seen = set()
    for k in WD.KEYS:
        w = W[k]
        sc = w["sc"]
        for f_no, f in enumerate(w["finds"]):
            n = int(P[k]["find_patrol"][f_no])
            p = by[(k, n)]
            t = P[k]["pt"][n]
            ref = (k, f_no)
            code = int(r.choice([1, 2, 3, 4, 5], p=[0.38, 0.30, 0.17, 0.10, 0.05]))
            length = float(np.exp(r.normal(0.6, 0.8)))
            nm = r.random() < 0.35
            size = ("%.1f nm" % (length / 1.852)) if nm else ("%.1f km" % length)
            note = ""
            if r.random() < 0.42:
                for _ in range(5):
                    note = "%s %s, drifting %s, wind from %s, approx %d m wide" % (
                        COLOURS[int(r.integers(0, len(COLOURS)))], SHAPES[int(r.integers(0, len(SHAPES)))],
                        ("NE", "E", "SE", "S", "SW", "W", "NW", "N")[int(r.integers(0, 8))],
                        ("NE", "E", "SE", "S", "SW", "W", "NW", "N")[int(r.integers(0, 8))],
                        int(r.integers(2, 60)) * 10)
                    if note not in notes_seen:
                        break
                notes_seen.add(note)
            g, okk, seen, back, seen_back = f
            j0 = np.searchsorted(sc, t)
            checks = []
            for q in range(len(g)):
                if okk[q]:
                    checks.append((g[q], "radar scene", S[k]["ids"][j0 + q], S[k]["times"][j0 + q], bool(seen[q])))
            checks.append((back, "aircraft return leg", "", WD.when(t + back), bool(seen_back)))
            checks.sort(key=lambda c: c[0])
            for c_no, (gq, src, sid, tq, s) in enumerate(checks, 1):
                rows.append((ref, p["ref"], WD.SECTORS[k][2], WD.stamp(WD.when(t)), code, size, c_no, src, sid,
                             WD.stamp(tq), "%.2f" % gq, "Y" if s else "N", note if c_no == 1 else ""))
    rows.sort(key=lambda x: (x[3], WD.KEYS.index(x[0][0]), x[0][1], x[6]))
    refs = {}
    for row in rows:
        if row[0] not in refs:
            y = row[3][2:4]
            seq[y] = seq.get(y, 0) + 1
            refs[row[0]] = "TR%s-%03d" % (y, seq[y])
    rows = [(refs[x[0]],) + tuple(x[1:]) for x in rows]
    _write(path, ["find_ref", "patrol_ref", "sector", "found_utc", "appearance_code", "length_est", "check_no",
                  "check_source", "scene_id", "check_utc", "hours_after_find", "seen_again", "observer_note"], rows)
    return len(rows)


def transit_table():
    """Per sector: the 72 monthly totals (core's) split into lanes; three receiver-outage months filled."""
    W, _ = WD.WORLD()
    r = rng("lanes")
    rows = []
    filled = {("AV", 17): 0, ("GL", 40): 0, ("FE", 63): 0}
    for k in WD.KEYS:
        tr = W[k]["tr"]
        for m in range(72):
            post = W[k]["mid"][m] >= C.TSS_H
            lanes = [(new if post else old, s) for old, new, s in WD.LANES[k] if not (post and new is None)]
            if post and k == "DU":
                base = C.SECT["DU"]["tr"]
                lanes = [(c, s * base / (base + C.MOVED)) for c, s in lanes] + [(WD.TSS_LANE, C.MOVED / (base + C.MOVED))]
            if post and k == "CA":
                lanes = [(c, 1.0) for c, _ in lanes]
            pr = np.array([s for _, s in lanes])
            split = r.multinomial(int(tr[m]), pr / pr.sum())
            src = "receiver"
            if (k, m) in filled:
                split = np.array([int(round(x * float(r.uniform(0.97, 1.03)))) for x in split])
                src = "filled from neighbouring station"
                filled[(k, m)] = int(split.sum())
            for (code, _), n in zip(lanes, split):
                rows.append((WD.month_label(m), WD.SECTORS[k][0], code, int(n), src))
    return rows, filled


def transits(path, rows):
    _write(path, ["month", "sector_code", "lane", "transits", "source"], rows)
    return len(rows)


# ------------------------------------------------------------------------------------------------- distractors
def maintenance(path):
    r = rng("maint")
    rows = []
    tasks = ("50 h check", "100 h check", "annual inspection", "propeller overhaul", "radar pod inspection",
             "SLAR antenna alignment", "IR/UV scanner calibration", "tyre change", "oil and filter change",
             "pitot heat fault rectified", "starter generator replaced", "avionics database update")
    for ac in WD.AIRCRAFT:
        hrs = float(r.uniform(6200, 9400))
        d = dt.date(2021, 1, 4) + dt.timedelta(days=int(r.integers(0, 12)))
        while d < dt.date(2026, 12, 20):
            hrs += float(r.uniform(18, 52))
            task = tasks[int(r.choice(len(tasks), p=[.22, .14, .05, .02, .07, .05, .08, .09, .12, .06, .04, .06]))]
            rows.append((d.isoformat(), ac, "%.1f" % hrs, task, "%.1f" % float(r.uniform(1.5, 26)),
                         "serviceable" if r.random() < 0.93 else "deferred defect"))
            d += dt.timedelta(days=int(r.integers(9, 34)))
    rows.sort()
    _write(path, ["date", "aircraft", "airframe_hours", "task", "labour_hours", "status_after"], rows)
    return len(rows)


def buoy(path):
    r = rng("buoy")
    rows = []
    t = dt.datetime(2024, 1, 1, tzinfo=WD.UTC)
    end = dt.datetime(2026, 12, 31, 23, tzinfo=WD.UTC)
    ws, hs = 7.0, 1.4
    while t <= end:
        doy = t.timetuple().tm_yday
        mean_w = 7.4 + 1.6 * math.cos(2 * math.pi * (doy - 15) / 365.25)
        ws = max(0.3, ws + 0.12 * (mean_w - ws) + float(r.normal(0, 0.9)))
        hs = max(0.15, hs + 0.15 * (0.18 * ws - hs) + float(r.normal(0, 0.08)))
        if r.random() < 0.006:
            rows.append(("CA-WB2", t.strftime("%Y-%m-%dT%H:%MZ"), "", "", "", "", ""))
        else:
            rows.append(("CA-WB2", t.strftime("%Y-%m-%dT%H:%MZ"), "%.2f" % hs, "%.1f" % (4.2 + 1.3 * hs ** 0.5 +
                         float(r.normal(0, 0.6))), "%.1f" % ws, "%d" % int(r.integers(0, 360)),
                         "%.1f" % (9.5 - 3.5 * math.cos(2 * math.pi * (doy - 40) / 365.25) + float(r.normal(0, 0.3)))))
        t += dt.timedelta(hours=1)
    _write(path, ["buoy", "time_utc", "hs_m", "tp_s", "wind_speed_ms", "wind_dir_deg", "sea_temperature_c"], rows)
    return len(rows)


def fishing(path):
    r = rng("fish")
    first = ("Bonny", "Silver", "Ocean", "Northern", "Morning", "Golden", "Sea", "Bright", "Calder", "Harvest",
             "Provider", "Star", "Fair", "Good", "Blue", "Grey")
    second = ("Lass", "Dawn", "Venture", "Star", "Harvest", "Pride", "Wake", "Quest", "Hope", "Endeavour", "Crest",
              "Gem", "Rose", "Spray", "Light", "Tern")
    ports = ("Ravensby", "Hartle", "Seaham Cove", "Blythemouth", "Tynehaven", "Whitstone", "North Calder")
    gears = ("pots and traps", "demersal trawl", "nephrops trawl", "seine net", "drift net", "hand lines",
             "dredge (scallop)")
    rows = []
    used = set()
    while len(rows) < 412:
        name = "%s %s" % (first[int(r.integers(0, len(first)))], second[int(r.integers(0, len(second)))])
        if name.split()[0] == name.split()[1]:
            continue
        if r.random() < 0.3:
            name += " %s" % ("II", "III", "IV")[int(r.integers(0, 3))]
        pln = "%s %d" % (("RY", "HL", "SM", "BH", "TH", "WS", "NC")[int(r.integers(0, 7))], int(r.integers(1, 999)))
        if pln in used:
            continue
        used.add(pln)
        lic = "%s%05d" % (("A", "B", "C")[int(r.integers(0, 3))], int(r.integers(10000, 99999)))
        rows.append((lic, pln, name, ports[int(r.integers(0, len(ports)))], "%.2f" % float(np.exp(r.normal(2.4, 0.4))),
                     gears[int(r.integers(0, len(gears)))], (dt.date(2026, 1, 1) + dt.timedelta(
                         days=int(r.integers(0, 364)))).isoformat(), "Y" if r.random() < 0.82 else "N"))
    rows.sort()
    _write(path, ["licence_no", "port_letters_no", "vessel_name", "home_port", "length_m", "main_gear", "renewal_due",
                  "ais_fitted"], rows)
    return len(rows)


def write_all(target):
    S = scene_table()
    A = alert_table(S)
    pats, by = patrol_table()
    trows, _ = transit_table()
    n = {}
    n[F["scenes"]] = radar_scenes(os.path.join(target, F["scenes"]), S)
    n[F["alerts"]] = radar_alerts(os.path.join(target, F["alerts"]), A)
    n[F["runs"]] = ais_runs(os.path.join(target, F["runs"]), A)
    n[F["verif"]] = verification(os.path.join(target, F["verif"]), A)
    n[F["patrols"]] = patrols(os.path.join(target, F["patrols"]), pats)
    n[F["track"]] = tracking(os.path.join(target, F["track"]), S, by)
    n[F["transits"]] = transits(os.path.join(target, F["transits"]), trows)
    n[F["maint"]] = maintenance(os.path.join(target, F["maint"]))
    n[F["buoy"]] = buoy(os.path.join(target, F["buoy"]))
    n[F["fish"]] = fishing(os.path.join(target, F["fish"]))
    return n
