"""The authority's system exports in target/, written from core.py's world arrays (world.world()):

  aids_register.csv                the aids to navigation register (asset system)
  fault_reports.csv                the fault log: the VTS desk's and the two depots' tickets for unmonitored lights
  inspection_rounds.csv            the depots' round sheets, one row per light per visit, keyed in after the round
  ais_passages_nightly.csv         the AIS shore station's nightly passage counts by district and class
  lantern_telemetry.sqlite         the lantern monitoring system's database: units and their nightly reports
  lantern_faults.csv               the monitoring system's event log: lamp and controller faults, disconnects
  solar_exposure_daily.csv         the Corran Point climate station's daily solar exposure from 1965
  harbour_almanac_2019-2029.csv    sunset, sunrise and the hours of darkness at the harbour
  mooring_chain_inspections_2019-2027.csv   the buoy mooring contractor's inspection log

The Layer 1 texture (two desks' tickets, prefixed and bare aid numbers, rounds keyed in late, the backup receiver,
the firmware batch that wrote dusk and dawn the wrong way round, reports buffered through link drop-outs, estimated
days in the solar record) is drawn on its own streams and never changes a value the world holds.
"""
import csv
import datetime as dt
import io
import math
import os
import sqlite3
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
T = C.T
RG, RP = C.RG, C.RP


def _csv(path, header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\r\n")
    w.writerow(header)
    for r in rows:
        w.writerow(r)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(buf.getvalue())


def loc(d_utc):
    return d_utc.astimezone(WD.TZ)


def fmt_local(d_utc):
    return loc(d_utc).strftime("%Y-%m-%d %H:%M")


# ---------------------------------------------------------------------------------------------------- the register
def register(out):
    A = WD.aids()
    rows = []
    r = np.random.default_rng([C.SEED, 801])
    for a in A:
        est = a["commissioned"].isoformat() if r.random() > 0.04 else ""
        if a["monitored"]:
            rows.append([a["no"], a["name"], a["district"], a["category"], a["structure"], a["char"], a["range_nm"],
                         "%.4f" % a["lat"], "%.4f" % a["lon"], "telemetry", a["model"], a["unit"],
                         "%.2f" % a["lamp_ah"], a["battery_ah"], a["panel_w"], est,
                         a["battery_installed"].isoformat()])
        else:
            rows.append([a["no"], a["name"], a["district"], a["category"], a["structure"], a["char"], a["range_nm"],
                         "%.4f" % a["lat"], "%.4f" % a["lon"], "none", a["model"], "", "", "", "", est, ""])
    _csv(os.path.join(out, F["register"]),
         ["aid_no", "aid_name", "district", "iala_category", "structure", "character", "nominal_range_nm", "latitude",
          "longitude", "monitoring", "lantern_model", "unit_serial", "lamp_load_ah_per_12h", "battery_ah", "panel_w",
          "established", "battery_installed"], rows)


# --------------------------------------------------------------------------------------------------- the fault log
def fault_rows():
    """the tickets: every unmonitored outage reported (VTS desk, and for some the district's depot a second time the
    next morning) or found at a round (the depot), with the repair date; sorted by logged time."""
    W = WD.world()
    A = WD.aids()
    ev = W["ev"]
    r = np.random.default_rng([C.SEED, 802])
    tickets = []
    for j in np.lexsort((ev[:, 0], ev[:, 2])):
        k, s, d, kind, rep = (int(x) for x in ev[j])
        if kind == 2:
            continue
        a = A[k]
        g = a["g"]
        if kind == 1:
            wp = 1 - (1 - RP) ** W["Np"][g, d]
            wg = 1 - (1 - RG) ** W["Ng"][g, d]
            src = "pilot report" if r.random() < wp / max(wp + wg, 1e-12) else "mariner report"
            ss = WD.sunset_utc(d)
            lo = loc(ss) + dt.timedelta(minutes=int(r.integers(18, 50)))
            end = dt.datetime(lo.year, lo.month, lo.day, 23, 55, tzinfo=WD.TZ)
            span = max(1, int((end - lo).total_seconds() // 60))
            when = lo + dt.timedelta(minutes=int(r.integers(0, span)))
            who = ("Pilot launch " + ["Corran", "Kestrel", "Ketch"][int(r.integers(0, 3))]) if src == "pilot report" \
                else ["MV ", "FV ", "SY ", "MV ", "FV "][int(r.integers(0, 5))] + \
                ["Southern Cross", "Ocean Ranger", "Kelpie", "Tasman Star", "Saltair", "Breakwater", "Albatross II",
                 "Huon Belle", "Storm Petrel", "Morning Tide", "Coral Sea", "Westerly", "Sea Eagle", "Endeavour",
                 "Island Spirit", "Pelorus", "Galatea", "Mistral", "Kittiwake", "Lady Jane"][int(r.integers(0, 20))]
            desc = ["light not showing", "unlit", "light extinguished", "not showing", "reported out",
                    "no light seen"][int(r.integers(0, 6))]
            tickets.append(dict(when=when, desk="VTS Corran", aid=WD.prefixed(a), src=src, by=who, desc=desc,
                                rep=rep, k=k, d=d))
            if r.random() < 0.34:
                nxt = dt.datetime.combine(WD.night_date(d + 1), dt.time(7, 20), tzinfo=WD.TZ) + dt.timedelta(
                    minutes=int(r.integers(0, 160)))
                tickets.append(dict(when=nxt, desk="%s depot" % a["depot"], aid="%04d" % a["no"], src=src,
                                    by="from VTS", desc=["advised by VTS", "VTS advice, light out", "per VTS"][
                                        int(r.integers(0, 3))], rep=rep, k=k, d=d))
        else:
            when = dt.datetime.combine(WD.night_date(d), dt.time(9, 0), tzinfo=WD.TZ) + dt.timedelta(
                minutes=int(r.integers(0, 390)))
            tickets.append(dict(when=when, desk="%s depot" % a["depot"], aid="%04d" % a["no"], src="inspection round",
                                by="%s crew %s" % (a["depot"], "AB"[int(r.integers(0, 2))]),
                                desc=["found unlit", "unlit on arrival", "lamp out"][int(r.integers(0, 3))],
                                rep=rep, k=k, d=d))
    tickets.sort(key=lambda x: (x["when"], x["aid"]))
    no = {}
    rows = []
    for tk in tickets:
        key = (tk["desk"], tk["when"].year)
        no[key] = no.get(key, int(r.integers(10, 40))) + 1 + int(r.poisson(2.6))
        pre = {"VTS Corran": "V", "Ketch Point depot": "KP", "Swanwick depot": "SW"}[tk["desk"]]
        note = ""
        if tk["src"] == "inspection round" and tk["rep"] == tk["d"]:
            note = ["relit on site", "lamp changed on site", "cleaned and relit"][int(r.integers(0, 3))]
        else:
            note = ["lamp replaced", "battery replaced", "lantern exchanged", "flasher unit replaced",
                    "cable repaired", "relit"][int(r.integers(0, 6))]
        rows.append(["%s%02d-%04d" % (pre, tk["when"].year % 100, no[key]), tk["desk"], tk["aid"],
                     tk["when"].strftime("%Y-%m-%d %H:%M"), tk["src"], tk["by"], tk["desc"],
                     WD.night_date(tk["rep"]).isoformat(), note])
    return rows


def faults(out):
    _csv(os.path.join(out, F["faults"]),
         ["ticket", "desk", "aid", "logged_local", "source", "reported_by", "description", "repaired_date",
          "repair_note"], fault_rows())


# -------------------------------------------------------------------------------------------- the inspection rounds
def round_rows():
    W = WD.world()
    A = WD.aids()
    ev = W["ev"]
    r = np.random.default_rng([C.SEED, 803])
    um = ~W["mon"]
    open_ = {}
    finds = {}
    repairs = {}
    for k, s, d, kind, rep in ev:
        if kind < 2:
            open_.setdefault(int(k), []).append((int(d), int(rep)))
            repairs.setdefault(int(k), set()).add(int(rep))
            if kind == 0:
                finds[(int(k), int(d))] = int(rep)
    vis = []
    for k in np.where(um)[0]:
        for t in np.where(W["insp"][k, :T])[0]:
            vis.append((int(t), int(k)))
    vis.sort(key=lambda x: (WD.aids()[x[1]]["g"], x[0], x[1]))
    # rounds: a district's visits grouped where a gap of more than a week starts the next round
    rnd = {}
    last = {}
    for t, k in vis:
        g = A[k]["g"]
        if g not in last or t - last[g][0] > 7:
            yr = WD.night_date(t).year
            cnt = rnd.get((g, yr), 0) + 1
            rnd[(g, yr)] = cnt
            last[g] = (t, "%s-%d-R%d" % (A[k]["code"], yr, cnt), "%s crew %s" % (A[k]["depot"], "AB"[int(r.integers(0, 2))]))
        else:
            last[g] = (t, last[g][1], last[g][2])
        A[k].setdefault("_v", []).append((t, last[g][1], last[g][2]))
    rows = []
    for t, k in sorted(vis):
        a = A[k]
        ref, crew = next((x[1], x[2]) for x in a["_v"] if x[0] == t)
        if (k, t) in finds:
            found = "unlit"
            act = "relit on site" if finds[(k, t)] == t else "defect raised"
        elif any(dd < t < rr for dd, rr in open_.get(k, [])):
            found, act = "unlit", "defect already open"
        else:
            found, act = "lit", ""
        lag = int(r.choice([1, 1, 1, 2, 2, 3, 4, 6], 1)[0])
        entered = WD.night_date(t + lag)
        if entered > dt.date(2027, 10, 5):
            entered = dt.date(2027, 10, 5)
        aid = "%04d" % a["no"] if r.random() > 0.08 else "%d" % a["no"]
        rows.append([ref, crew, WD.night_date(t).isoformat(), aid, a["name"], found, act, entered.isoformat()])
    for a in A:
        a.pop("_v", None)
    return rows


def rounds(out):
    _csv(os.path.join(out, F["rounds"]),
         ["round_ref", "crew", "visit_date", "aid_no", "aid_name", "found", "action", "entered_date"], round_rows())


# --------------------------------------------------------------------------------------------------------- the AIS
def ais(out):
    W = WD.world()
    r = np.random.default_rng([C.SEED, 804])
    down = np.zeros(T, bool)
    t = int(r.integers(20, 120))
    while t < T:
        n = int(r.integers(1, 9))
        down[t:t + n] = True
        t += n + int(r.integers(60, 260))
    rows = []
    for t in range(T):
        rx = "Tarn Head (backup)" if down[t] else "Corran Hill"
        nd = WD.night_date(t).isoformat()
        for g in range(C.ND):
            code = WD.CODE[C.NAMES[g]]
            rows.append([nd, code, "general", int(W["Ng"][g, t]), rx])
            rows.append([nd, code, "pilot", int(W["Np"][g, t]), rx])
    _csv(os.path.join(out, F["ais"]), ["night_of", "district", "class", "passages", "receiver"], rows)


# --------------------------------------------------------------------------------------------- the lantern system
def mon_fault_nights():
    """{lantern index: [(start night, cleared night)]} for the lamp and controller faults."""
    W = WD.world()
    pos = {int(k): i for i, k in enumerate(W["mk"])}
    out = {}
    for k, s, d, kind, rep in W["ev"]:
        if kind == 2:
            out.setdefault(pos[int(k)], []).append((int(d), int(rep)))
    return out


def telemetry_rows():
    W = WD.world()
    A = WD.aids()
    r = np.random.default_rng([C.SEED, 805])
    M = len(W["mk"])
    fn = mon_fault_nights()
    batch = set(int(i) for i in r.choice(M, 46, replace=False))
    t_up = int((dt.date(2023, 3, 6) - WD.REC0).days)
    t_fix = int((dt.date(2023, 7, 25) - WD.REC0).days)
    dawn = [WD.sunset_utc(t) + dt.timedelta(hours=float(C.HD[t])) for t in range(T)]
    for i in range(M):
        a = A[int(W["mk"][i])]
        st = np.array(["LIT"] * T, dtype=object)
        st[W["off"][i] > 0] = "LVD"
        for s, e in fn.get(i, []):
            st[s:min(e, T)] = "FAULT"
        fw = np.array(["3.1.4"] * T, dtype=object)
        up = t_fix + int(r.integers(0, 40))
        if i in batch:
            a0 = t_up + int(r.integers(0, 15))
            fw[a0:up] = "3.2.0"
        fw[up:] = "3.2.1"
        # link drop-outs: the unit buffers its reports and sends them when the link returns
        held = np.zeros(T, int)
        t = int(r.integers(30, 400))
        while t < T - 12:
            n = int(r.integers(1, 8))
            for j in range(n):
                held[t + j] = n - j
            t += n + int(r.integers(150, 700))
        Vd, Vn = W["Vd_obs"][i], W["Vn_obs"][i]
        for t in range(T):
            dv, nv = float(Vd[t]), float(Vn[t])
            if fw[t] == "3.2.0":
                dv, nv = nv, dv
            rx = dawn[t + held[t]] + dt.timedelta(minutes=int(4 + (t * 7 + i * 13) % 31))
            yield (a["unit"], WD.night_date(t).isoformat(), dv, nv, st[t], fw[t], rx.strftime("%Y-%m-%dT%H:%M:%SZ"))


def telemetry(out):
    W = WD.world()
    A = WD.aids()
    path = os.path.join(out, F["telemetry"])
    if os.path.exists(path):
        os.remove(path)
    con = sqlite3.connect(path)
    con.execute("PRAGMA page_size=4096")
    con.execute("PRAGMA journal_mode=OFF")
    con.execute("CREATE TABLE unit (unit_serial TEXT PRIMARY KEY, aid_no INTEGER NOT NULL, installed TEXT, "
                "depot TEXT)")
    con.execute("CREATE TABLE nightly (unit_serial TEXT NOT NULL, night_of TEXT NOT NULL, dusk_v REAL, dawn_v REAL, "
                "status TEXT, fw TEXT, received_utc TEXT)")
    for i in range(len(W["mk"])):
        a = A[int(W["mk"][i])]
        con.execute("INSERT INTO unit VALUES (?,?,?,?)", (a["unit"], a["no"], a["lantern_fitted"].isoformat(),
                                                          a["depot"]))
    con.executemany("INSERT INTO nightly VALUES (?,?,?,?,?,?,?)", telemetry_rows())
    con.commit()
    con.execute("VACUUM")
    con.close()


def lfault_rows():
    W = WD.world()
    A = WD.aids()
    r = np.random.default_rng([C.SEED, 806])
    rows = []
    fn = mon_fault_nights()
    for i in range(len(W["mk"])):
        a = A[int(W["mk"][i])]
        for s, e in fn.get(i, []):
            rows.append((s, a["unit"], a["no"], ["lamp fault", "lamp fault", "controller fault"][int(r.integers(0, 3))],
                         WD.night_date(s).isoformat(), WD.night_date(e).isoformat(),
                         "%.2f" % (C.CUMH[e] - C.CUMH[s])))
        for t in np.where(W["off"][i] > 0)[0]:
            rows.append((int(t), a["unit"], a["no"], "low-voltage disconnect", WD.night_date(t).isoformat(),
                         WD.night_date(t + 1).isoformat(), "%.2f" % W["off"][i, t]))
    rows.sort(key=lambda x: (x[0], x[1]))
    return [list(x[1:]) for x in rows]


def lfaults(out):
    _csv(os.path.join(out, F["lfaults"]),
         ["unit_serial", "aid_no", "event", "night_of", "cleared_date", "dark_hours"], lfault_rows())


# ----------------------------------------------------------------------------------------------------- the weather
def solar(out):
    W = WD.world()
    r = np.random.default_rng([C.SEED, 807])
    n = C.OFF + T
    flag = np.array([""] * n, dtype=object)
    t = int(r.integers(100, 900))
    while t < n:
        k = int(r.integers(1, 12))
        flag[t:t + k] = "E"
        t += k + int(r.integers(200, 1600))
    rows = []
    for i in range(n):
        rows.append([WD.clim_date(i).isoformat(), "%.2f" % W["Gall"][i], flag[i]])
    _csv(os.path.join(out, F["solar"]), ["date", "global_exposure_kwh_m2", "quality"], rows)


def almanac(out):
    rows = []
    end = dt.date(2029, 9, 30)
    t = 0
    while WD.night_date(t) <= end:
        d = WD.night_date(t)
        if C.OFF + t < len(C.HDALL):
            hd = float(C.HDALL[C.OFF + t])
        else:
            doy = (d - dt.date(d.year, 1, 1)).days
            hd = float(np.round(C.dark_hours(np.array([doy])), 2)[0])
        doy = (d - dt.date(d.year, 1, 1)).days
        b = 2 * np.pi * (doy - 81) / 364.0
        eot = 9.87 * np.sin(2 * b) - 7.53 * np.cos(b) - 1.5 * np.sin(b)
        ss = dt.datetime(d.year, d.month, d.day, tzinfo=WD.UTC) + dt.timedelta(
            hours=12.0 - 147.33 / 15.0 - eot / 60.0 + (24.0 - hd) / 2.0)
        sr = ss + dt.timedelta(hours=hd)
        rows.append([d.isoformat(), loc(ss).strftime("%H:%M"), loc(sr).strftime("%H:%M"), "%.2f" % hd])
        t += 1
    _csv(os.path.join(out, F["almanac"]), ["date", "sunset_local", "sunrise_next_local", "darkness_hours"], rows)


# --------------------------------------------------------------------------------------------- the mooring contractor
def moorings(out):
    A = WD.aids()
    r = np.random.default_rng([C.SEED, 808])
    rows = []
    for a in A:
        if a["structure"] != "buoy":
            continue
        t = int(r.integers(0, 500))
        chain = int(r.choice([19, 22, 26, 32]))
        wear = float(r.uniform(2, 9))
        while t < T - 5:
            wear += float(r.uniform(1.5, 6.0))
            off = abs(float(r.normal(0, 9)))
            if wear > 18 and r.random() < 0.7:
                out_ = "chain renewed"
                w_ = wear
                wear = float(r.uniform(0, 3))
            elif off > 22:
                out_ = "relaid on charted position"
                w_ = wear
            else:
                out_ = "satisfactory"
                w_ = wear
            rows.append([WD.night_date(t).isoformat(), a["no"], a["district"], ["Derwent Diving", "Southern Subsea"][
                int(a["g"] in (5, 6, 7, 8))], chain, "%.1f" % w_, "%.1f" % float(r.choice([1.5, 2.0, 3.0])),
                "%.0f" % off, out_])
            t += int(r.integers(300, 520))
    rows.sort(key=lambda x: (x[0], x[1]))
    _csv(os.path.join(out, F["moorings"]),
         ["inspected", "aid_no", "district", "contractor", "chain_mm", "chain_wear_pct", "sinker_t",
          "offset_from_charted_m", "outcome"], rows)


def write_all(out):
    register(out)
    faults(out)
    rounds(out)
    ais(out)
    telemetry(out)
    lfaults(out)
    solar(out)
    almanac(out)
    moorings(out)
