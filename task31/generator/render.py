"""The Skelder Fells Trust's records, written from core.py's world: the sign controllers' export, the road survey's
eight site logs, the car park register, the season calendar, and the neighbouring records that sit beside them (the
district council's pay-and-display extract for two gateway towns, the rangers' path condition survey). Every value the
estimators read is core.py's own array; the mess is what the systems that write these files do (re-sent polls, a
buffer flushed late, controllers that log around the clock, a logger left on UTC, two direction codes) and every item
of it is reversed exactly by reader.py.
"""
import datetime as dt
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402

ORG = "Skelder Fells Trust"
SEASON0 = dt.date(2026, 5, 4)
SURVEY_START = SEASON0 + dt.timedelta(days=core.SURVEY0)
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

FILES = {
    "bays": "bay_counts_2026.csv",
    "register": "car_park_register.csv",
    "calendar": "season_calendar_2026.csv",
    "tickets": "town_pay_display_tickets_jul_2026.csv",
    "paths": "path_condition_survey_2026.csv",
}

# the honeypot car parks in core.py's order within each valley: (code, register name, controller label, controller id,
# controller model)
PARKS = {
    "Corvendale": [("CV01", "Corvendale Head car park", "CORVENDALE HD", "SC1187", "TL-86"),
                   ("CV02", "Snaithwaite Foot", "SNAITHWT FOOT", "SC2049", "TL-82")],
    "Thrangill": [("TG01", "Thrangill Bridge car park", "THRANGILL BR", "SC1360", "TL-82"),
                  ("TG02", "Hobcarr Wood", "HOBCARR WD", "SC2214", "TL-86"),
                  ("TG03", "Swarth Moss lay-by", "SWARTH MOSS", "SC1097", "TL-82"),
                  ("TG04", "Owlet Crag (quarry car park)", "OWLET CRAG QRY", "SC2531", "TL-82"),
                  ("TG05", "Peldon Beck", "PELDON BK", "SC1448", "TL-86"),
                  ("TG06", "Gartscar Ford", "GARTSCAR FD", "SC2076", "TL-82"),
                  ("TG07", "Cold Keld car park", "COLD KELD", "SC1715", "TL-82"),
                  ("TG08", "Whinny Brow viewpoint", "WHINNY BROW VP", "SC2390", "TL-86"),
                  ("TG09", "Sourmire Lane End", "SOURMIRE LN END", "SC1263", "TL-82")],
    "Wythebeck": [("WB01", "Wythebeck Falls car park", "WYTHEBECK FALLS", "SC2618", "TL-82"),
                  ("WB02", "Kettlehow Green", "KETTLEHOW GRN", "SC1509", "TL-86")],
    "Stanraw": [("SR01", "Stanraw Village Hall", "STANRAW VH", "SC1934", "TL-82"),
                ("SR02", "Moorcock Gate", "MOORCOCK GATE", "SC2702", "TL-82"),
                ("SR03", "Hagg Wood car park", "HAGG WOOD", "SC1076", "TL-82"),
                ("SR04", "Tarn Riggs", "TARN RIGGS", "SC2155", "TL-86"),
                ("SR05", "Copper Mill (old quarry)", "COPPER MILL", "SC1621", "TL-82"),
                ("SR06", "Coldbarrow Fold", "COLDBARROW FLD", "SC2287", "TL-82"),
                ("SR07", "Brant Howe lay-by", "BRANT HOWE", "SC1803", "TL-82"),
                ("SR08", "Ellergarth", "ELLERGARTH", "SC2463", "TL-86"),
                ("SR09", "Stanraw Pike foot", "STANRAW PIKE", "SC1338", "TL-82")],
}
OTHER_PARKS = [("CV11", "Corvendale Chapel (Trust members)", "Corvendale", 14, "grass"),
               ("TG12", "Thrangill Smithy", "Thrangill", 9, "gravel"),
               ("WB13", "Kettlehow Farm overflow", "Wythebeck", 40, "grass"),
               ("SR14", "Stanraw Old School", "Stanraw", 18, "tarmac")]
SURFACE = ["tarmac", "gravel", "tarmac", "gravel", "grass and gravel", "tarmac", "gravel", "gravel", "tarmac",
           "gravel", "tarmac", "tarmac", "gravel", "tarmac", "gravel", "gravel", "grass and gravel", "tarmac",
           "gravel", "gravel", "tarmac", "gravel"]
GRID = ["NY 2187 1406", "NY 2412 1255", "NY 3304 0961", "NY 3158 0874", "NY 3067 0915", "NY 2911 0832",
        "NY 2840 0790", "NY 2702 0751", "NY 2633 0698", "NY 2519 0643", "NY 2421 0607", "SD 1980 9875",
        "SD 2213 9712", "NY 4106 0322", "NY 4231 0275", "NY 4377 0248", "NY 4458 0190", "NY 4569 0151",
        "NY 4618 0089", "NY 4702 0043", "NY 4811 0012", "NY 4925 0005"]

# the road survey: a site at each end of each valley road (valley: west site, east site)
SITES = {"Corvendale": ("03", "07"), "Thrangill": ("01", "05"), "Wythebeck": ("08", "02"), "Stanraw": ("04", "06")}
COMPASS = ("02", "07")     # two counters of the older model write the heading as a compass letter
UTC_SITE = "06"            # this logger was left on UTC


def site_file(s):
    return "atc_site_%s.csv" % s


def season_dates():
    return [SEASON0 + dt.timedelta(days=d) for d in range(core.DAYS)]


def survey_dates():
    return [SURVEY_START + dt.timedelta(days=i) for i in range(core.RDAYS)]


def _hm(minute):
    return "%02d:%02d" % divmod(int(minute), 60)


def ts_iso(day, minute):
    return "%s %s:00" % (day.isoformat(), _hm(minute))


def ts_dmy(day, minute):
    return "%02d-%s-%d %s" % (day.day, MON[day.month - 1], day.year, _hm(minute))


def parks_flat():
    return [(v, p) for v in core.VALLEYS for p in PARKS[v]]


def bays_of(W):
    """Bays per car park, at or above the season's largest count (a surveyed figure, a few per cent of headroom)."""
    rng = np.random.default_rng([core.SEED, 70])
    out = {}
    for v in core.VALLEYS:
        for p, park in zip(PARKS[v], W[v]["parks"]):
            peak = int(park["occ"].max())
            out[p[0]] = int(np.ceil(peak * rng.uniform(1.03, 1.14) / 5.0) * 5)
    return out


# ------------------------------------------------------------------------------------------ the controller export
def bay_rows(W):
    """The controllers' export, day by day as the nightly upload writes it: each controller's marks for the day in a
    fixed controller order. TL-86 controllers log around the clock; TL-82 log 05:00 to 23:00. A poll re-sent after a
    communications retry repeats marks with identical values; a buffer flushed late puts a stretch of marks after the
    ones that follow it. Overnight, the odd bay sensor sticks on until the 05:00 reset."""
    rng = np.random.default_rng([core.SEED, 71])
    dates = season_dates()
    flat = parks_flat()
    order = list(rng.permutation(len(flat)))
    occ = {p[0]: W[v]["parks"][PARKS[v].index(p)]["occ"] for v, p in flat}
    # overnight stuck bays: night d runs from 23:05 on day d to 04:55 on day d + 1
    night = {}
    for v, p in flat:
        if p[4] != "TL-86":
            continue
        stuck = np.zeros((core.DAYS + 1, 72), int)          # 11 marks 23:05-23:55, then 60 marks 00:00-04:55 next day
        for d in range(-1, core.DAYS):
            if rng.random() < 0.045:
                start = int(rng.integers(0, 40))
                stuck[d + 1, start:] = int(rng.choice([1, 1, 1, 2]))
        night[p[0]] = stuck
    rows = []
    stats = {"repeats": 0, "late_stretches": 0, "overnight": 0, "stuck_rows": 0}
    for d, day in enumerate(dates):
        for k in order:
            v, p = flat[k]
            code, _, label, cid, model = p
            fmt = ts_iso if model == "TL-82" else ts_dmy
            day_rows = []
            if model == "TL-86":
                for m in range(60):                           # 00:00 to 04:55, the tail of last night
                    val = int(night[code][d, 11 + m])
                    day_rows.append((cid, label, fmt(day, m * 5), val))
            day_rows.append((cid, label, fmt(day, 300), 0))   # 05:00, the reset
            o = occ[code][d]
            for kk in range(core.NB):
                day_rows.append((cid, label, fmt(day, 305 + 5 * kk), int(o[kk])))
            if model == "TL-86":
                for m in range(11):                           # 23:05 to 23:55, the start of tonight
                    day_rows.append((cid, label, fmt(day, 23 * 60 + 5 + 5 * m), int(night[code][d + 1, m])))
            if model == "TL-86":
                stats["overnight"] += 71
                stats["stuck_rows"] += int((night[code][d, 11:] > 0).sum() + (night[code][d + 1, :11] > 0).sum())
            if rng.random() < 0.05:                           # a buffer flushed late
                n = len(day_rows)
                j = int(rng.integers(5, n - 40))
                L = int(rng.integers(3, 13))
                m = int(rng.integers(3, 30))
                stretch = day_rows[j:j + L]
                rest = day_rows[:j] + day_rows[j + L:]
                at = j + m
                day_rows = rest[:at] + stretch + rest[at:]
                stats["late_stretches"] += 1
            if rng.random() < 0.07:                           # a poll re-sent after a retry
                n = len(day_rows)
                j = int(rng.integers(1, n - 5))
                L = int(rng.integers(1, 5))
                day_rows = day_rows[:j + L] + day_rows[j:j + L] + day_rows[j + L:]
                stats["repeats"] += L
            rows.extend(day_rows)
    return rows, stats


def write_bays(out, W):
    rows, stats = bay_rows(W)
    with open(os.path.join(out, FILES["bays"]), "w", encoding="utf-8", newline="") as f:
        f.write("controller_id,site_label,timestamp,occupied\r\n")
        f.write("".join("%s,%s,%s,%d\r\n" % r for r in rows))
    return stats


# ------------------------------------------------------------------------------------------ the road survey
_HMS = None


def _hms():
    global _HMS
    if _HMS is None:
        _HMS = ["%02d:%02d:%02d" % (s // 3600, (s // 60) % 60, s % 60) for s in range(86400)]
    return _HMS


def code_of(site, inbound, west):
    """The direction code a site's counter writes. Older counters (sites 02 and 07) write the heading as a compass
    letter; the rest write + for the road's chainage direction (west to east on every valley road) and - against it."""
    eastbound = inbound if west else not inbound
    if site in COMPASS:
        return "E" if eastbound else "W"
    return "+" if eastbound else "-"


def write_roads(out, W):
    hms = _hms()
    counts = {}
    for v in core.VALLEYS:
        for end, site in zip(("W", "E"), SITES[v]):
            west = end == "W"
            cin, cout = code_of(site, True, west), code_of(site, False, west)
            shift = -3600 if site == UTC_SITE else 0          # British Summer Time throughout the survey
            lines = []
            for i, (day, (ev, _)) in enumerate(zip(survey_dates(), W[v]["road"])):
                t = np.concatenate([ev["in" + end], ev["out" + end]])
                c = np.concatenate([np.zeros(len(ev["in" + end]), int), np.ones(len(ev["out" + end]), int)])
                o = np.argsort(t, kind="stable")
                secs = np.floor(t[o]).astype(int) + shift
                dstr = day.isoformat()
                codes = (cin, cout)
                lines.extend("S%s,%s %s,%s\r\n" % (site, dstr, hms[s], codes[k]) for s, k in zip(secs, c[o]))
            with open(os.path.join(out, site_file(site)), "w", encoding="utf-8", newline="") as f:
                f.write("site,date_time,dir\r\n")
                f.write("".join(lines))
            counts[site] = len(lines)
    return counts


# ------------------------------------------------------------------------------------------ the car park register
def write_register(out, W):
    bays = bays_of(W)
    rows = []
    for i, (v, p) in enumerate(parks_flat()):
        code, name, _, cid, model = p
        rows.append((code, name, v, "yes", bays[code], SURFACE[i], cid, GRID[i]))
    for j, (code, name, v, b, surf) in enumerate(OTHER_PARKS):
        rows.append((code, name, v, "no", b, surf, "", ["NY 2290 1371", "NY 3221 0902", "SD 2109 9790",
                                                        "NY 4290 0233"][j]))
    order = sorted(range(len(rows)), key=lambda k: (rows[k][2] != "Corvendale", rows[k][2] != "Thrangill",
                                                     rows[k][2] != "Wythebeck", rows[k][0]))
    with open(os.path.join(out, FILES["register"]), "w", encoding="utf-8", newline="") as f:
        f.write("car_park_code,name,valley,scheme,bays,surface,controller,grid_ref\r\n")
        for k in order:
            r = rows[k]
            name = '"%s"' % r[1] if "," in r[1] else r[1]
            f.write("%s,%s,%s,%s,%d,%s,%s,%s\r\n" % (r[0], name, r[2], r[3], r[4], r[5], r[6], r[7]))
    return bays


# ------------------------------------------------------------------------------------------ the season calendar
BANK = {dt.date(2026, 5, 4): "Early May bank holiday", dt.date(2026, 5, 25): "Spring bank holiday",
        dt.date(2026, 8, 31): "Summer bank holiday"}


def weather_draw():
    """The region's day-to-day swing as core.build_world draws it (its first stream), read back as the weather the
    Met Office station at the Trust's office recorded."""
    rng = np.random.default_rng([core.SEED, 0])
    return rng.gamma(5.0, 1 / 5.0, core.DAYS)


def write_calendar(out):
    g = weather_draw()
    rng = np.random.default_rng([core.SEED, 72])
    with open(os.path.join(out, FILES["calendar"]), "w", encoding="utf-8", newline="") as f:
        f.write("date,day,bank_holiday,air_max_c,rain_mm,sun_h,summary\r\n")
        for d, day in enumerate(season_dates()):
            doy = (day - dt.date(2026, 7, 20)).days
            temp = 18.5 - 0.0011 * doy ** 2 + 3.2 * (g[d] - 1) + rng.normal(0, 1.4)
            wet = max(0.0, (1.05 - g[d]) * 14 + rng.normal(0, 2.5))
            rain = round(wet, 1) if wet > 0.4 else 0.0
            sun = float(np.clip(5.5 + 4.5 * (g[d] - 1) + rng.normal(0, 1.6) - 0.15 * rain, 0, 15.2))
            summary = ("heavy rain" if rain > 12 else "rain" if rain > 5 else "showers" if rain > 0 else
                       "sunny" if sun > 9 else "sunny intervals" if sun > 4.5 else "cloudy")
            f.write("%s,%s,%s,%.1f,%.1f,%.1f,%s\r\n" % (day.isoformat(), day.strftime("%a"), BANK.get(day, ""), temp,
                                                     rain, sun, summary))


# ------------------------------------------------------------------------------------------ the district council's tickets
TOWN_PARKS = [("KLD-MP", "Kelderby Market Place", ["PD1", "PD2", "PD3"]),
              ("ASK-SR", "Askerdale Station Road", ["PD7", "PD8"])]
TARIFF = {1.0: 1.80, 2.0: 3.20, 3.0: 4.50, 4.0: 5.60}


def ticket_rows():
    """Pay-and-display and phone payments at the two gateway towns' council car parks, 13 July to 2 August 2026 (the
    council's July extract, as sent): machine uploads re-sent once in a while, refunded tickets marked VOID."""
    rng = np.random.default_rng([core.SEED, 79])
    rows = []
    start = dt.date(2026, 7, 13)
    tno = int(rng.integers(40000, 60000))
    for i in range(21):
        day = start + dt.timedelta(days=i)
        wk = day.weekday() >= 5
        for code, name, machines in TOWN_PARKS:
            n = int(rng.poisson((57 if wk else 40) * (1.3 if code == "KLD-MP" else 0.8)))
            times = np.sort(rng.normal(12.2, 2.4, n).clip(7.6, 18.4))
            for t in times:
                phone = rng.random() < 0.22
                if phone:
                    mins = int(rng.choice([30, 45, 60, 75, 90, 120, 150, 180, 240],
                                          p=[0.05, 0.05, 0.19, 0.08, 0.13, 0.19, 0.10, 0.11, 0.10]))
                    hours = mins / 60.0
                    amount = round(1.80 * hours * 0.92 + 0.20, 2)
                    machine = "PHONE"
                else:
                    hours = float(rng.choice([1.0, 2.0, 3.0, 4.0], p=[0.42, 0.33, 0.15, 0.10]))
                    amount = TARIFF[hours]
                    machine = machines[int(rng.integers(0, len(machines)))]
                tno += int(rng.integers(1, 4))
                hh = int(t)
                mm = int((t - hh) * 60)
                ss = int(rng.integers(0, 60))
                status = "VOID" if rng.random() < 0.006 else "PAID"
                rows.append(["T%07d" % tno, code, name, machine, "%s %02d:%02d:%02d" % (day.isoformat(), hh, mm, ss),
                             "%d:%02d" % (int(hours), int(round((hours % 1) * 60))), "%.2f" % amount, status])
    # a machine upload re-sent: the same tickets twice
    out = []
    for r in rows:
        out.append(r)
        if r[3] in ("PD2", "PD8") and rng.random() < 0.03:
            out.append(list(r))
    return out


def write_tickets(out):
    rows = ticket_rows()
    with open(os.path.join(out, FILES["tickets"]), "w", encoding="utf-8", newline="") as f:
        f.write("ticket_no,car_park_code,car_park,machine,purchased,duration_bought,amount_gbp,status\r\n")
        for r in rows:
            f.write(",".join(r) + "\r\n")
    return rows


# ------------------------------------------------------------------------------------------ the rangers' path survey
ROUTES = [("CV", "Corvendale", ["Corvendale Head to Snaithwaite Tarn", "Snaithwaite Foot to High Gimmer",
                                "Corvendale valley path"]),
          ("TG", "Thrangill", ["Thrangill Bridge to Owlet Crag", "Swarth Moss boardwalk", "Peldon Beck gorge path",
                               "Cold Keld to Whinny Brow", "Sourmire Lane bridleway"]),
          ("WB", "Wythebeck", ["Wythebeck Falls path", "Kettlehow Green to Rookcarr Fell"]),
          ("SR", "Stanraw", ["Stanraw Pike from the Village Hall", "Moorcock Gate to Tarn Riggs", "Hagg Wood circuit",
                             "Copper Mill tramway", "Brant Howe ridge"])]
ACTIONS = {1: "none", 2: "monitor", 3: "drainage and minor repair", 4: "resurface section", 5: "close and rebuild"}


def write_paths(out):
    rng = np.random.default_rng([core.SEED, 74])
    rows = []
    for pre, valley, routes in ROUTES:
        for ri, route in enumerate(routes):
            length = int(rng.integers(1800, 7400))
            pos = 0
            while pos < length:
                seg = int(min(length - pos, rng.integers(150, 650)))
                cond = int(np.clip(np.round(rng.normal(2.4, 1.0)), 1, 5))
                surf = rng.choice(["pitched stone", "aggregate", "grass", "peat", "boardwalk", "bare rock"],
                                  p=[0.22, 0.3, 0.2, 0.13, 0.05, 0.1])
                width = round(float(max(0.6, rng.normal(1.1 + 0.55 * cond, 0.4))), 1)
                grad = int(np.clip(rng.gamma(2.2, 4.5), 1, 38))
                day = dt.date(2026, 3, 9) + dt.timedelta(days=int(rng.integers(0, 75)))
                who = "Ryan Roberts" if pre in ("CV", "TG") else "Bradley Webb"
                note = ["", "", "", "braiding either side", "standing water after rain", "stile needs replacing",
                        "gate off hinges", "sheep track joins", "culvert blocked"][int(rng.integers(0, 9))]
                rows.append(("%s-%02d" % (pre, ri + 1), route, valley, pos, seg, day.isoformat(), surf, cond,
                             "%.1f" % width, grad, ACTIONS[cond], who, note))
                pos += seg
    with open(os.path.join(out, FILES["paths"]), "w", encoding="utf-8", newline="") as f:
        f.write("path_id,route,valley,from_m,length_m,surveyed,surface,condition_1to5,eroded_width_m,gradient_pct,"
                "action,surveyor,notes\r\n")
        for r in rows:
            f.write("%s,%s,%s,%d,%d,%s,%s,%d,%s,%d,%s,%s,%s\r\n" % r)
    return len(rows)


def write_all(out, W):
    info = {"bays": write_bays(out, W), "roads": write_roads(out, W), "register": write_register(out, W)}
    write_calendar(out)
    info["tickets"] = len(write_tickets(out))
    info["paths"] = write_paths(out)
    return info
