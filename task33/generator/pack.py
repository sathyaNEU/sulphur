"""The council's and the port's system exports in target/ (the CSVs), each written by the process that makes its rows:

  tide_gauge_high_waters.csv   the telemetry's high waters at the four tide gauges, 2012 to 2026
  tide_gauge_register.csv      the gauges, their sites and the datum each logs on
  monthly_mean_sea_level.csv   the gauges' monthly means
  tide_tables_2027.csv         the hydrographic office's predicted high waters for 2027
  hydrographic_surveys.csv     the port's half-yearly channel surveys
  river_peaks.csv              peaks over threshold at the eight river stations
  rain_gauge_tips.csv          the tipping-bucket event loggers' tips, one row a tip
  rain_gauge_field_checks.csv  the monthly dynamic field checks since the 2022 maintenance contract
  glenarrow_weighing_gauge.csv the weighing gauge beside Glenarrow's bucket, minute depths since 2021
  flood_line_calls_2024_2026.csv  the council's flood line
"""
import csv
import datetime as dt
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
UTC = WD.UTC


def _csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def _hm(d):
    return d.strftime("%Y-%m-%d %H:%M")


# =============================================================================================== tides
def tide_rows():
    """(gauge key, clock time, height above chart datum, datum code) per high water the telemetry kept."""
    CW, _, _ = WD.WORLD()
    out_ = WD.telemetry_outages()
    keep = np.ones(C.T_REC.size, bool)
    for a, b in out_:
        keep &= ~((C.T_REC >= a) & (C.T_REC < b))
    times = [WD.cycle_time(c) for c in C.C_REC]
    keep &= np.array([t >= dt.datetime(2012, 1, 1, tzinfo=UTC) for t in times])
    rows = []
    for k in sorted(WD.TIDE):
        code, site, off = WD.TIDE[k]
        hw = CW[k]["hw"]
        for i in np.flatnonzero(keep):
            t = times[i]
            h = hw[i] + off
            datum = "CD"
            if k == "D" and t < WD.RELOC:
                h, datum = h + WD.TGZ_BELOW_CD, "TGZ"
            rows.append((k, t, round(float(h), 2), datum))
    return rows, keep


def write_tides(out):
    rows, _ = tide_rows()
    r = np.random.default_rng([C.SEED, 911])
    # the modem retries: a batch of high waters sent again after a dropped link
    dup = set()
    for _ in range(46):
        i = int(r.integers(0, len(rows) - 12))
        for j in range(i, i + int(r.integers(2, 9))):
            dup.add(j)
    body = []
    for i, (k, t, h, datum) in enumerate(rows):
        code, site, _ = WD.TIDE[k]
        line = (code, site, _hm(t), "%.2f" % h, datum)
        body.append(line)
        if i in dup:
            body.append(line)
    _csv(os.path.join(out, F["tides"]), ["station_id", "station_name", "high_water_utc", "height_m", "datum"], body)
    return len(body)


def write_tide_register(out):
    rows = []
    for k in sorted(WD.TIDE):
        code, site, off = WD.TIDE[k]
        if k == "D":
            rows.append((code, "Dunlin Bay Slip (old slip)", "2012-01-01", "2018-05-16", "TGZ",
                         "%.3f" % -WD.TGZ_BELOW_CD, "radar, relocated to the lifeboat pier"))
            rows.append((code, "Dunlin Bay Slip (lifeboat pier)", "2018-05-16", "", "CD", "0.000", "radar"))
        else:
            rows.append((code, site, "2012-01-01", "", "CD", "0.000", "radar"))
    _csv(os.path.join(out, F["tgreg"]), ["station_id", "site", "from", "to", "datum", "datum_above_chart_datum_m",
                                         "sensor_note"], rows)


def write_msl(out):
    CW, _, _ = WD.WORLD()
    outages = WD.telemetry_outages()
    rows = []
    for k in sorted(WD.TIDE):
        code, site, off = WD.TIDE[k]
        w = CW[k]
        for m, v in zip(w["months"], w["mm"]):
            mi = int(round((m - 1 / 24.0) * 12))
            y, mo = divmod(mi, 12)
            first = dt.datetime(y, mo + 1, 1, tzinfo=UTC)
            nxt = dt.datetime(y + (mo == 11), (mo + 1) % 12 + 1, 1, tzinfo=UTC)
            days = (nxt - first).days
            lost = 0.0
            for a, b in outages:
                a_, b_ = max(WD.dyear(first), a), min(WD.dyear(nxt), b)
                lost += max(0.0, b_ - a_) * C.YR
            h, datum = v + off, "CD"
            if k == "D" and first < WD.RELOC:
                h, datum = h + WD.TGZ_BELOW_CD, "TGZ"
            rows.append((code, "%04d-%02d" % (y, mo + 1), "%.3f" % h, datum, int(round(days - lost))))
    _csv(os.path.join(out, F["msl"]), ["station_id", "month", "mean_sea_level_m", "datum", "days_of_data"], rows)


def office_amplitude(k):
    """the hydrographic office's analysis of 2022 at a gauge, held for its 2027 predictions."""
    CW, _, _ = WD.WORLD()
    w = CW[k]
    msl = C.msl_fit(w)
    _, a = C.tide_model(w, "office", msl=msl)
    return float(a[0]), msl


def write_tables(out):
    rows = []
    for k in sorted(WD.TIDE):
        code, site, off = WD.TIDE[k]
        a, msl = office_amplitude(k)
        pred = msl(C.T_FWD) + a * C.shape(C.T_FWD, C.C_FWD) + off
        port = site.replace(" Slip", "").replace(" Pier", "").replace(" Harbour", "")
        for c, h in zip(C.C_FWD, pred):
            t = WD.cycle_time(c)
            rows.append((port, t.strftime("%d/%m/%Y"), t.strftime("%H%M"), "%.1f" % h))
    _csv(os.path.join(out, F["tables"]), ["Port", "Date", "Time (GMT)", "HW (m)"], rows)


def survey_rows():
    r = np.random.default_rng([C.SEED, 921])
    rows = []
    n = 0
    for y in range(2012, 2027):
        for mo, day in ((3, 6), (9, 12)):
            d = dt.date(y, mo, day) + dt.timedelta(days=int(r.integers(-9, 16)))
            t = WD.dyear(dt.datetime(d.year, d.month, d.day, 12, tzinfo=UTC))
            n += 1
            sid = "HS%02d%s" % (y % 100, "A" if mo == 3 else "B")
            for code, name, a, b in WD.REACHES:
                v = float(C.depth(np.array([t]), plan=False)[0]) + 0.07 * r.standard_normal()
                rows.append((sid, d.isoformat(), code, name, "%.1f" % a, "%.1f" % b, "%.1f" % v,
                             "multibeam" if y >= 2017 else "single beam"))
    return rows


def write_surveys(out):
    _csv(os.path.join(out, F["surveys"]), ["survey_id", "survey_date", "reach", "reach_name", "chainage_from_km",
                                            "chainage_to_km", "mean_depth_below_cd_m", "method"], survey_rows())


# =============================================================================================== rivers
def river_events(k):
    """every peak at the town and upstream stations of a town's river, with its clock time (UTC, 15 minutes)."""
    _, RW, _ = WD.WORLD()
    w = RW[k]
    r = np.random.default_rng([C.SEED, 950, ord(k)])
    q = dt.timedelta(minutes=15)
    up_t, town_t, ev = [], [], []

    def rnd(d):
        return WD.EPOCH + q * round((d - WD.EPOCH) / q)

    def far(t, ts, days):
        return all(abs((t - s).total_seconds()) >= days * 86400 for s in ts)

    for i in range(w["year"].size):
        y = int(w["year"][i])
        start = dt.datetime(y, 1, 1, tzinfo=UTC)
        ndays = (dt.datetime(y + 1, 1, 1, tzinfo=UTC) - start).days
        for _ in range(5000):
            if w["fr"][i]:
                tu = rnd(start + dt.timedelta(days=float(r.uniform(0.2, ndays - 1.5))))
                tt = rnd(tu + dt.timedelta(hours=float(r.uniform(6.0, 18.0))))
                if far(tu, up_t, 4) and far(tt, town_t, 4) and \
                        all(not (-2 <= (tt - s).total_seconds() / 3600 - 0 <= 48) or s == tu for s in [x for x in up_t]) \
                        and tt.year == y:
                    up_t.append(tu)
                    town_t.append(tt)
                    ev.append((i, tu, tt))
                    break
            else:
                tt = rnd(start + dt.timedelta(days=float(r.uniform(0.2, ndays - 0.6))))
                if far(tt, town_t, 4) and all(not (-12 <= (tt - s).total_seconds() / 3600 <= 48) for s in up_t) \
                        and tt.year == y:
                    town_t.append(tt)
                    ev.append((i, None, tt))
                    break
        else:
            raise RuntimeError("no room for a peak at %s in %d" % (k, y))
    # a later upstream peak must not fall just before an earlier tributary peak either
    for i, tu, tt in ev:
        if tu is None:
            assert all(not (-12 <= (tt - s).total_seconds() / 3600 <= 48) for s in up_t), (k, tt)
    return ev


def peak_rows():
    _, RW, _ = WD.WORLD()
    rows = []
    for k in sorted(WD.RIVERS):
        river, (ucode, uname, umed), (tcode, tname, tmed, old) = WD.RIVERS[k]
        w = RW[k]
        for i, tu, tt in river_events(k):
            if tu is not None:
                rows.append((ucode, tu, WD.flow(umed, float(w["x"][i]))))
            if k in ("B", "E") and tt < WD.TELEMETRY:
                continue
            code = old if (old and tt < WD.TELEMETRY) else tcode
            rows.append((code, tt, WD.flow(tmed, float(w["y"][i]))))
    rows.sort(key=lambda x: (x[1], x[0]))
    return rows


def write_peaks(out):
    rows = peak_rows()
    _csv(os.path.join(out, F["peaks"]), ["station", "peak_time_utc", "peak_flow_m3s"],
         [(s, _hm(t), ("%.2f" % v) if v < 100 else ("%.1f" % v)) for s, t, v in rows])
    return rows


# =============================================================================================== rain
def rain_minutes(k, field="rec_true", since=None):
    """{UTC minute: mm} for one gauge: each storm's minutes from core's world laid on the clock (storms that overlap
    add), field 'rec_true' what the bucket catches or 'd' the rain that fell."""
    _, _, PW = WD.WORLD()
    w = PW[k]
    acc = {}
    for s in range(w["t"].size):
        if since is not None and w["t"][s] < since:
            continue
        t0 = WD.from_dyear(w["t"][s]).replace(second=0, microsecond=0)
        vals = w[field][s]
        for m in range(vals.size):
            key = t0 + dt.timedelta(minutes=m)
            acc[key] = acc.get(key, 0.0) + float(vals[m])
    return acc


def episodes(minutes, gap_min=360):
    keys = sorted(minutes)
    eps, cur = [], [keys[0]]
    for a, b in zip(keys, keys[1:]):
        if (b - a).total_seconds() / 60.0 > gap_min:
            eps.append(cur)
            cur = []
        cur.append(b)
    eps.append(cur)
    return eps


def tip_rows(k):
    """each tip's UTC time to the second, storm episode by storm episode as core.tip_times records it: the bucket
    empty at the episode's first minute, the caught depth even within a minute, a tip at each 0.2 mm."""
    acc = rain_minutes(k)
    rows = []
    for ep in episodes(acc):
        m0 = ep[0]
        n = int((ep[-1] - m0).total_seconds() // 60) + 1
        caught = np.zeros(n)
        for m in ep:
            caught[int((m - m0).total_seconds() // 60)] = acc[m]
        for x in C.tip_times(caught):
            rows.append(m0 + dt.timedelta(seconds=int(round(float(x) * 60.0))))
    return rows


def write_tips(out):
    r = np.random.default_rng([C.SEED, 961])
    body = []
    for k in sorted(WD.RAIN):
        gid = WD.RAIN[k][0]
        rows = tip_rows(k)
        # battery swaps: the logger restarted on the clock of the laptop that set it, an hour ahead, until the next
        # monthly visit reset it
        shifts = []
        for _ in range(int(r.integers(2, 4))):
            a = dt.datetime(2012, 1, 1, tzinfo=UTC) + dt.timedelta(days=float(r.uniform(30, 5400)))
            shifts.append((a, a + dt.timedelta(days=float(r.uniform(18, 34)))))
        logged = []
        for m in rows:
            off = any(a <= m < b for a, b in shifts)
            t = m + dt.timedelta(hours=1) if off else m
            logged.append((gid, t.strftime("%Y-%m-%d %H:%M:%S"), "UTC+1" if off else "UTC"))
        # duplicate uploads: a storm's tips sent twice after a failed acknowledgement
        eps, cur = [], [0]
        for i in range(1, len(rows)):
            if (rows[i] - rows[i - 1]).total_seconds() > 6 * 3600:
                eps.append(cur)
                cur = []
            cur.append(i)
        eps.append(cur)
        again = set(int(i) for i in r.choice(len(eps), size=max(2, len(eps) // 45), replace=False))
        for e, idx in enumerate(eps):
            block = [logged[i] for i in idx]
            body.extend(block)
            if e in again:
                body.extend(block)
    _csv(os.path.join(out, F["tips"]), ["gauge_id", "tipped_at", "logger_clock"], body)
    return len(body)


def write_checks(out):
    _, _, PW = WD.WORLD()
    rows = []
    for k in sorted(WD.RAIN):
        w = PW[k]
        gid = WD.RAIN[k][0]
        for t, i, v in zip(w["chk_t"], w["chk_i"], w["chk_v"]):
            d = WD.from_dyear(t).date()
            if t < WD.CONTRACT_SWITCH:
                firm, rate = WD.FIRMS[0], "%.1f" % i
            else:
                firm, rate = WD.FIRMS[1], "%.3f" % (i / 60.0)
            rows.append((gid, d.isoformat(), firm, rate, "%.2f" % (100.0 * v)))
    rows.sort(key=lambda x: (x[1], x[0]))
    _csv(os.path.join(out, F["checks"]), ["gauge_id", "check_date", "contractor", "test_rate",
                                           "depth_per_100_tips_mm"], rows)
    return len(rows)


def write_weighing(out):
    acc = rain_minutes("G", field="d", since=2021.0)
    rows = [("WG-GLN", _hm(m), "%.2f" % v) for m, v in sorted(acc.items()) if round(v, 2) > 0]
    _csv(os.path.join(out, F["weigh"]), ["gauge_id", "minute_utc", "depth_mm"], rows)
    return len(rows)


# =============================================================================================== the flood line
def write_calls(out):
    r = np.random.default_rng([C.SEED, 981])
    towns = [WD.NAMES[k] for k in WD.TOWNS]
    weight = np.array([1.6, 1.3, 1.4, 0.8, 1.5, 1.1, 0.5, 1.2])
    cats = ["Water in property", "Road flooding", "Blocked gully or drain", "Sandbag request", "Watercourse blockage",
            "Flood warning enquiry", "Sewer surcharge"]
    cw = np.array([0.11, 0.24, 0.27, 0.07, 0.09, 0.15, 0.07])
    acts = ["Roads team attended", "Referred to Scottish Water", "Advice given", "Sandbags delivered",
            "Watercourse inspected", "No action required"]
    rows = []
    d0 = dt.datetime(2024, 1, 1, tzinfo=UTC)
    n = 0
    for day in range(1096):
        dd = d0 + dt.timedelta(days=day)
        winter = dd.month in (10, 11, 12, 1, 2, 3)
        lam = (2.2 if winter else 0.9) * (6.0 if r.random() < 0.04 else 1.0)
        for _ in range(r.poisson(lam)):
            n += 1
            t = dd + dt.timedelta(minutes=int(r.integers(6 * 60, 23 * 60)))
            town = towns[int(r.choice(8, p=weight / weight.sum()))]
            cat = cats[int(r.choice(len(cats), p=cw / cw.sum()))]
            rows.append(("FL%06d" % (240000 + n * 3 + int(r.integers(0, 3))), t.strftime("%d/%m/%Y %H:%M"), town, cat,
                         acts[int(r.integers(0, len(acts)))]))
    _csv(os.path.join(out, F["calls"]), ["call_ref", "received", "town", "category", "outcome"], rows)
    return len(rows)


def write_all(out):
    write_tides(out)
    write_tide_register(out)
    write_msl(out)
    write_tables(out)
    write_surveys(out)
    write_peaks(out)
    write_tips(out)
    write_checks(out)
    write_weighing(out)
    write_calls(out)
