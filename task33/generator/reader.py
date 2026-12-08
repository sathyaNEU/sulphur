"""Read target/ back into the arrays core.py's estimators read (the shipped half of the world), so every golden figure
is computed from the pack itself. What no file holds (each light's true onset, each lantern's settings, capacity and
the weather after the record) is taken from the world for the truth rows only; the estimators never read it."""
import csv
import datetime as dt
import os
import sqlite3
import sys

import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
T, NN = C.T, C.NN
SHIPPED = ("ga", "mon", "buoy", "NA", "Ng", "Np", "insp", "ev", "seg", "conv", "tconv", "mk", "dep", "L", "Vd_obs",
           "Vn_obs", "G", "Gall", "off")
DEPOT_CODE = {"Ketch Point": "N", "Swanwick": "S"}


def _rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def _night(s):
    return (dt.date.fromisoformat(s[:10]) - WD.REC0).days


def _aid(s):
    return int(s.split("/")[-1])


def segments_from(ev_u, visits, mon):
    """the spells between known-good points of each unmonitored light: a round that found it lit closes a spell, a
    report or a find closes one and the repair opens the next; visits while a logged defect waits, and on the night of
    a repair, close nothing."""
    seg = []
    for k in np.where(~mon)[0]:
        k = int(k)
        evs = ev_u.get(k, [])
        vis = sorted(visits.get(k, []))
        kk, j = 0, 0
        for d, kind, r in evs:
            # a round the same day as a report saw the light lit before it failed; a find is that day's visit
            while j < len(vis) and (vis[j] < d or (kind == 1 and vis[j] == d)):
                t = vis[j]
                if t > kk:
                    seg.append((k, kk, t, 2))
                    kk = t
                j += 1
            seg.append((k, kk, d, 1 if kind == 0 else 0))
            kk = r
            while j < len(vis) and vis[j] < r:
                j += 1
        while j < len(vis):
            t = vis[j]
            if t > kk:
                seg.append((k, kk, t, 2))
                kk = t
            j += 1
        if kk < T:
            seg.append((k, kk, T, 3))
    return seg


def read(target):
    W = {}
    reg = _rows(os.path.join(target, F["register"]))
    reg.sort(key=lambda x: int(x["aid_no"]))
    pos = {int(x["aid_no"]): k for k, x in enumerate(reg)}
    NA = len(reg)
    W["NA"] = NA
    W["ga"] = np.array([C.NAMES.index(x["district"]) for x in reg])
    W["mon"] = np.array([x["monitoring"] == "telemetry" for x in reg])
    W["buoy"] = np.array([x["structure"] == "buoy" for x in reg])
    mk = np.where(W["mon"])[0]
    W["mk"] = mk
    W["L"] = np.array([float(reg[k]["lamp_load_ah_per_12h"]) for k in mk])
    mpos = {int(k): i for i, k in enumerate(mk)}
    code = {WD.CODE[n]: g for g, n in enumerate(C.NAMES)}

    # traffic, night by night (the backup receiver's nights count the same)
    Ng = np.zeros((C.ND, NN), int)
    Np = np.zeros((C.ND, NN), int)
    for x in _rows(os.path.join(target, F["ais"])):
        t = _night(x["night_of"])
        (Ng if x["class"] == "general" else Np)[code[x["district"]], t] = int(x["passages"])
    W["Ng"], W["Np"] = Ng, Np

    # the fault log: one outage per aid and repair, the earliest ticket dating it
    out = {}
    for x in _rows(os.path.join(target, F["faults"])):
        k = pos[_aid(x["aid"])]
        r = _night(x["repaired_date"])
        d = _night(x["logged_local"])
        kind = 0 if x["source"] == "inspection round" else 1
        if (k, r) not in out or d < out[(k, r)][0]:
            out[(k, r)] = (d, kind)
    ev = [(k, d, d, kind, r) for (k, r), (d, kind) in out.items()]
    ev_u = {}
    for k, s, d, kind, r in sorted(ev, key=lambda e: (e[0], e[2])):
        ev_u.setdefault(k, []).append((d, kind, r))

    # the telemetry fault log: lamp and controller faults, and the disconnects' hours
    off = np.zeros((len(mk), T))
    for x in _rows(os.path.join(target, F["lfaults"])):
        k = pos[int(x["aid_no"])]
        t = _night(x["night_of"])
        if x["event"] == "low-voltage disconnect":
            off[mpos[k], t] = float(x["dark_hours"])
        else:
            ev.append((k, t, t, 2, _night(x["cleared_date"])))
    W["off"] = off
    ev = np.array(sorted(ev, key=lambda e: (e[0], e[2])), int)
    W["ev"] = ev

    # the rounds: every visit to an unmonitored light up to the record's end, then the plan's visits
    insp = np.zeros((NA, NN), bool)
    visits = {}
    crews = {}
    for x in _rows(os.path.join(target, F["rounds"])):
        k = pos[int(x["aid_no"])]
        t = _night(x["visit_date"])
        insp[k, t] = True
        visits.setdefault(k, []).append(t)
        crews.setdefault(int(W["ga"][k]), set()).add(x["crew"].split(" crew ")[0])
    assert all(len(v) == 1 for v in crews.values()), "a district's rounds by more than one depot"
    crew_depot = {g: next(iter(v)) for g, v in crews.items()}
    wb = load_workbook(os.path.join(target, F["plan"]), read_only=True)
    ws = wb["Visit schedule"]
    for row in ws.iter_rows(min_row=4, values_only=True):
        if row[2] is None:
            continue
        t = (row[1].date() if isinstance(row[1], dt.datetime) else row[1]) - WD.REC0
        insp[pos[int(row[2])], t.days] = True
    W["insp"] = insp
    W["seg"] = np.array(segments_from(ev_u, visits, W["mon"]), int)

    # the works programme: the buoys piled as beacons, and the date they enter service
    wb = load_workbook(os.path.join(target, F["works"]), read_only=True)
    conv = np.zeros(NA, bool)
    tconv = None
    for row in wb["Programme"].iter_rows(min_row=5, values_only=True):
        if row[1] and "piled beacon" in str(row[4]):
            conv[pos[int(row[1])]] = True
            d = row[7].date() if isinstance(row[7], dt.datetime) else row[7]
            tconv = (d - WD.FWD0).days
    W["conv"], W["tconv"] = conv, tconv

    # the lanterns' nights: dusk and dawn volts, the firmware batch's swapped columns put back
    con = sqlite3.connect(os.path.join(target, F["telemetry"]))
    unit = {u: (pos[int(a)],) for u, a in con.execute("SELECT unit_serial, aid_no FROM unit")}
    # the database names no depot: each district's round crews come from one depot, so a lantern's depot is its
    # district's crews'
    dep = np.empty(len(mk), dtype="<U1")
    for u, (k,) in unit.items():
        dep[mpos[k]] = DEPOT_CODE[crew_depot[int(W["ga"][k])]]
    W["dep"] = dep
    Vd = np.full((len(mk), T), np.nan)
    Vn = np.full((len(mk), T), np.nan)
    for u, night, dv, nv, fw in con.execute("SELECT unit_serial, night_of, dusk_v, dawn_v, fw FROM nightly"):
        i = mpos[unit[u][0]]
        t = _night(night)
        if fw == "3.2.0":
            dv, nv = nv, dv
        Vd[i, t], Vn[i, t] = dv, nv
    con.close()
    W["Vd_obs"], W["Vn_obs"] = Vd, Vn

    # the station's daily record
    Gall = np.full(len(C.DOYALL), np.nan)
    for x in _rows(os.path.join(target, F["solar"])):
        Gall[(dt.date.fromisoformat(x["date"]) - WD.CLIM0).days] = float(x["global_exposure_kwh_m2"])
    W["Gall"] = Gall
    W["G"] = Gall[C.OFF:]
    return W


def merged(target, truth=None):
    """the pack's arrays with the truth-only keys from the world (the onsets in ev's second column included)."""
    truth = truth or WD.world()
    W = read(target)
    ev_t = truth["ev"]
    assert W["ev"].shape == ev_t.shape and (W["ev"][:, [0, 2, 3, 4]] == ev_t[:, [0, 2, 3, 4]]).all(), "fault logs"
    W["ev"] = W["ev"].copy()
    W["ev"][:, 1] = ev_t[:, 1]
    for k, v in truth.items():
        if k not in W:
            W[k] = v
    # the monitored lanterns' depot visits are in no file (the rounds and the plan cover the lights without telemetry)
    W["insp"] = np.where(W["mon"][:, None], truth["insp"], W["insp"])
    # what the record does not reach is the world's (read only by the truth rows)
    for k in ("Ng", "Np"):
        W[k] = W[k].copy()
        W[k][:, T:] = truth[k][:, T:]
    W["Gall"] = np.where(np.isnan(W["Gall"]), truth["Gall"], W["Gall"])
    W["G"] = W["Gall"][C.OFF:]
    return W


def compare(W, truth):
    """every shipped key against the world's, exactly."""
    bad = []
    for k in SHIPPED:
        a, b = W[k], truth[k]
        if k in ("Gall", "G"):
            n = C.OFF + T if k == "Gall" else T
            ok = np.allclose(a[:n], b[:n], atol=0.0051)
        elif k in ("Ng", "Np"):
            ok = (np.asarray(a)[:, :T] == np.asarray(b)[:, :T]).all()
        elif k == "insp":
            um = ~truth["mon"]
            ok = (a[um] == b[um]).all()
        elif k == "ev":
            ok = a.shape == b.shape and (a[:, [0, 2, 3, 4]] == b[:, [0, 2, 3, 4]]).all()
        elif isinstance(b, np.ndarray):
            ok = a.shape == b.shape and (np.array_equal(a, b) if b.dtype.kind in "biuU" else np.allclose(a, b, atol=1e-9))
        else:
            ok = a == b
        if not ok:
            bad.append(k)
    return bad


if __name__ == "__main__":
    tgt = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "target")
    W = read(tgt)
    bad = compare(W, WD.world())
    print("shipped keys differing from the world:", bad or "none")
    sys.exit(1 if bad else 0)
