"""The golden on the cut pack: every array core.py's estimators read, rebuilt from the shipped files the way an analyst
reads them, then core.py's own estimators (its source from the step 2 marker on) run on those arrays.

  the customer file       active services (the customer); retired and pending locations are not customers
  the connectivity model  each active service's transformer, tap fuse (its lateral), line section and normal circuit
  the device register     circuit names, the banks and the sections each heads
  the declared days       the major event day calendar
  the ledger              unplanned tickets at their last revision: device type, circuit, opened, confirmed, restored,
                          customers affected
  the call log            a service's first outage report (call type OUT) on a ticket, the location without its prefix
  SCADA                   breaker sequences: those that locked out (the breaker tickets) and those that reclosed and
                          held, outside declared days (the faults' clock)
  the switching log       each breaker lockout's order: the sections each step restored, at its performed time

Step 1 is replayed here (each service on its section's restoration, charged to its home circuit); steps 2 and 3 and
the Combine are core.py's code. load(target) returns the globals after the run.

read(target, files, mess) reads the pack with one or more of its Layer 1 items handled the hurried way, for checks.py's
neutrality block (dataset-generation R2):
  "redials"           every OUT row a report, where the golden takes a service's first
  "any type"          a service's first call of any type, status inquiries and callbacks with the outage reports
  "every call"        every call row of any type a report
  "raw keys"          service locations matched as the call log writes them, the prefixed ones left unmatched
  "retired"           every location on the connectivity model a service, whatever the customer file's status
  "first revision"    each ticket at its first revision, where the golden takes its last
  "every revision"    every ledger row a ticket of its own, its calls joined to each
  "entered"           the switching log's entered times in place of its performed times
  "classes"           planned work and member-side tickets kept with the unplanned
  "storm operations"  breaker operations on declared days kept in the faults' clock
  "declared days in the fits"  tickets opened on declared days kept in the fits, never in the index (fork SF17)
"""
import csv
import datetime as dt
import itertools
import os
import sys

import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
sys.dont_write_bytecode = True
import corelib  # noqa: E402

T0 = dt.datetime(2019, 10, 1)
D0, D1 = dt.date(2019, 10, 1), dt.date(2026, 10, 1)
NDAY = (D1 - D0).days
NH = NDAY * 24
RY0 = (dt.date(2025, 10, 1) - D0).days * 1440.0
Y5 = (dt.date(2021, 10, 1) - D0).days * 1440.0
LINE = 300.0
SEED = 22401                                  # the phase fit's stated seed (the workbook's method sheet)
_dates = [D0 + dt.timedelta(days=i) for i in range(NDAY)]
DAY_WKEND = np.array([d.weekday() >= 5 for d in _dates])
DAY_MONTH = np.array([d.month for d in _dates])
HOD = np.tile(np.arange(24), NDAY)
HWK = np.repeat(DAY_WKEND, 24)
HGRID = np.arange(NH + 1) * 60.0
YEARS = NDAY / 365.25
MARK = "# ------------------------------------------------------------------------------------------------ step 2"


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def minutes(s):
    return (dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S") - T0).total_seconds() / 60.0


def xl_minutes(v):
    """A switching-log time cell to minutes, to the second the dispatcher keyed."""
    if isinstance(v, str):
        return minutes(v)
    return round((v - T0).total_seconds()) / 60.0


def bare(loc):
    return loc.split("-")[-1]


def read(target, files, mess=()):
    """The arrays core.py's estimators read, from the pack (mess: see the module's docstring)."""
    F = files
    mess = set(mess)
    status = {r["service_location"]: r["status"] for r in rows(os.path.join(target, F["customers"]))}
    conn = [r for r in rows(os.path.join(target, F["connectivity"]))
            if status.get(r["service_location"]) == "ACTIVE" or "retired" in mess]
    wb = load_workbook(os.path.join(target, F["register"]), read_only=True, data_only=True)

    def sheet(name):
        it = wb[name].iter_rows(values_only=True)
        for r in it:
            if r and r[0] is not None and r[1] is not None and str(r[0]) in ("Circuit", "Bank", "Section", "Tap fuse",
                                                                              "Transformer", "Switch", "Code",
                                                                              "Breaker", "Name before cutover"):
                head = [str(x) for x in r]
                break
        return [dict(zip(head, r)) for r in it if r and r[0] is not None]

    circ = sheet("Circuits")
    names = {r["Circuit"]: r["Name"] for r in circ}
    codes = sorted(names, key=lambda c: names[c])
    NAMES = [names[c] for c in codes]
    NC = len(codes)
    cidx = {c: k for k, c in enumerate(codes)}
    sub = [names[c].rsplit(" ", 1)[0] for c in codes]
    SISTER = [next(j for j in range(NC) if j != k and sub[j] == sub[k]) for k in range(NC)]
    banks = {r["Bank"]: (cidx[r["Circuit"]], r["Heads section"]) for r in sheet("Recloser banks")}
    sections = {r["Section"]: (cidx[r["Circuit"]], r["Head device"], r["Upstream section"]) for r in sheet("Line sections")}

    def zone(sec):                             # sections counted from the getaway: 0 behind the breaker only
        z, up = 0, sections[sec][2]
        while up:
            z, up = z + 1, sections[up][2]
        return z

    bank_zone = {b: zone(s) for b, (c, s) in banks.items()}

    fuses = sorted({r["tap_fuse"] for r in conn})
    lpos = {f: k for k, f in enumerate(fuses)}
    NL = len(fuses)
    LAT_C, LAT_Z, LAT_N = np.zeros(NL, int), np.zeros(NL, int), np.zeros(NL, int)
    svc = sorted(conn, key=lambda r: r["service_location"])
    hpos = {r["service_location"]: k for k, r in enumerate(svc)}
    NHH = len(svc)
    H_LAT = np.array([lpos[r["tap_fuse"]] for r in svc])
    for r in svc:
        l = lpos[r["tap_fuse"]]
        LAT_C[l], LAT_Z[l] = cidx[r["circuit"]], zone(r["line_section"])
        LAT_N[l] += 1
    H_C = LAT_C[H_LAT]
    H_SEC = [r["line_section"] for r in svc]
    NCUST = np.array([int((H_C == c).sum()) for c in range(NC)])

    declared = {dt.date.fromisoformat(r["med_date"]) for r in rows(os.path.join(target, F["med"]))}
    STORM = np.array([d in declared for d in _dates])

    # the ledger at each ticket's last revision; unplanned tickets over five minutes
    last = {}
    ledger = rows(os.path.join(target, F["ledger"]))
    for r in ledger:
        if r["ticket_no"] not in last or ((int(r["rev"]) < int(last[r["ticket_no"]]["rev"])) if "first revision" in mess
                                          else (int(r["rev"]) > int(last[r["ticket_no"]]["rev"]))):
            last[r["ticket_no"]] = r
    kept = ("UNPL", "PLAN", "MBR") if "classes" in mess else ("UNPL",)
    tk = [r for r in (ledger if "every revision" in mess else last.values()) if r["ticket_class"] in kept
          and minutes(r["restored_mst"]) - minutes(r["opened_mst"]) > 5.0]
    tk.sort(key=lambda r: (minutes(r["opened_mst"]), r["ticket_no"], int(r["rev"])))
    EV, epos = [], {}
    for r in tk:
        o = minutes(r["opened_mst"])
        e = {"ticket": r["ticket_no"], "c": cidx[r["circuit"]], "created": o, "onset": o,
             "conf": minutes(r["confirmed_mst"]), "restored": minutes(r["restored_mst"]),
             "n_model": int(r["customers_affected"]), "device": r["device_id"]}
        e["dur"] = e["restored"] - o
        t = r["device_type"]
        if t == "BKR":
            e["cls"] = "S"
        elif t == "REC":
            e["cls"], e["bank"] = "R", bank_zone[r["device_id"]]
        else:
            e["cls"], e["dev"] = "F", ("fuse" if t == "FUSE" else "tx")
        e["n_out"] = e["n_model"]
        epos.setdefault(r["ticket_no"], []).append(len(EV))
        EV.append(e)

    # the outage reports: a service's first OUT call on a ticket
    first, every = {}, []
    types = ("OUT", "ST", "CB") if mess & {"any type", "every call"} else ("OUT",)
    for r in rows(os.path.join(target, F["calls"])):
        if r["call_type"] not in types or r["ticket_no"] not in epos:
            continue
        loc = r["service_location"] if "raw keys" in mess else bare(r["service_location"])
        if loc not in hpos:
            continue
        t = minutes(r["received_mst"])
        for i in epos[r["ticket_no"]]:
            key = (i, hpos[loc])
            every.append((i, hpos[loc], t))
            if key not in first or t < first[key]:
                first[key] = t
    if mess & {"redials", "every call"}:
        CALLS = sorted(every, key=lambda x: (x[0], x[2], x[1]))
    else:
        CALLS = sorted(((i, h, t) for (i, h), t in first.items()), key=lambda x: (x[0], x[2]))
    C_EV, C_HH, C_T = (np.array([x[k] for x in CALLS]) for k in range(3))
    C_EV, C_HH = C_EV.astype(int), C_HH.astype(int)
    EV_CALLS = {}
    for k, i in enumerate(C_EV):
        EV_CALLS.setdefault(int(i), []).append(k)

    # SCADA: each breaker's sequences, a trip starting one when the breaker had held for a minute or more
    seqs = {}
    for r in rows(os.path.join(target, F["scada"])):
        if r["initiated_by"] == "PROT":
            seqs.setdefault(r["point"], []).append((minutes(r["event_time_mst"]), r["status"]))
    moments, lockouts = [], []
    for point, evs in sorted(seqs.items()):
        evs.sort(key=lambda x: (x[0], {"TRIP": 0, "RECLOSE": 1, "LOCKOUT": 2}[x[1]]))
        groups = []
        for t, st in evs:
            if st == "TRIP" and (not groups or t - groups[-1][-1][0] > 1.0):
                groups.append([(t, st)])
            else:
                groups[-1].append((t, st))
        for g in groups:
            if g[-1][1] == "LOCKOUT":
                lockouts.append((point, g[0][0]))
            elif g[-1][1] == "RECLOSE":
                moments.append(g[0][0])
    MOMENT = np.array(sorted(m for m in moments if "storm operations" in mess or not STORM[int(m // 1440)]))

    # the switching log: each lockout's order, by the ticket it names
    wbs = load_workbook(os.path.join(target, F["switching"]), read_only=True, data_only=True)
    orders = {}
    for ws in wbs.worksheets:
        it = ws.iter_rows(values_only=True)
        for r in it:
            if r and r[0] == "Order":
                head = list(r)
                break
        for r in it:
            if not r or r[0] is None:
                continue
            d = dict(zip(head, r))
            if d["Ticket"]:
                orders.setdefault(d["Ticket"], []).append(d)
    sec_svc = {}
    for h, s in enumerate(H_SEC):
        sec_svc.setdefault(s, []).append(h)
    for i, e in enumerate(EV):
        if e["cls"] != "S":
            continue
        hh, rest = [], []
        for d in orders[e["ticket"]]:
            if d["Sections restored"]:
                tp = xl_minutes(d["Entered (MST)" if "entered" in mess else "Performed (MST)"])
                for s in str(d["Sections restored"]).split(", "):
                    hh += sec_svc[s]
                    rest += [tp] * len(sec_svc[s])
        e["hh"], e["rest"] = np.array(hh, int), np.array(rest)
        e["n_out"] = len(hh)
        e["on"] = sorted(set(int(H_C[h]) for h in hh))

    IN_RY = np.array([e["created"] >= RY0 for e in EV])
    MED_OPEN = np.array([bool(STORM[min(int(e["created"] // 1440), NDAY - 1)]) for e in EV])
    fits_med = "declared days in the fits" in mess
    S_IDX = [i for i, e in enumerate(EV) if e["cls"] == "S" and (fits_med or not MED_OPEN[i])]
    R_IDX = [i for i, e in enumerate(EV) if e["cls"] == "R" and (fits_med or not MED_OPEN[i])]
    F_IDX = [i for i, e in enumerate(EV) if e["cls"] == "F" and (fits_med or not MED_OPEN[i])]
    R_RY = [i for i in R_IDX if IN_RY[i] and not MED_OPEN[i]]
    F_RY = [i for i in F_IDX if IN_RY[i] and not MED_OPEN[i]]

    def by_circuit(events, value):
        out = np.zeros(NC)
        for i in events:
            out[EV[i]["c"]] += value(i)
        return out

    # step 1: each service on its section's restoration, charged to its home circuit
    S_GOLD = np.zeros(NC)
    S_FACE = np.zeros(NC)
    for i in S_IDX:
        e = EV[i]
        if IN_RY[i] and not MED_OPEN[i]:
            np.add.at(S_GOLD, H_C[e["hh"]], e["rest"] - e["onset"])
            S_FACE[e["c"]] += NCUST[e["c"]] * (e["restored"] - e["created"])
    S_LAG = float(np.median([C_T[EV_CALLS[i]].min() - EV[i]["onset"] for i in S_IDX if i in EV_CALLS]))
    G = dict(np=np, itertools=itertools, corelib=corelib, dt=dt, os=os, sys=sys, SEED=SEED, LINE=LINE, D0=D0, D1=D1,
             NDAY=NDAY, NH=NH, RY0=RY0, Y5=Y5, DAY_WKEND=DAY_WKEND, DAY_MONTH=DAY_MONTH, HOD=HOD, HWK=HWK, HGRID=HGRID,
             YEARS=YEARS, NC=NC, NAMES=NAMES, SISTER=SISTER, CODES=codes, LAT_C=LAT_C, LAT_Z=LAT_Z, LAT_N=LAT_N, NL=NL,
             NT=None, NHH=NHH, H_LAT=H_LAT, H_C=H_C, NCUST=NCUST, EV=EV, MOMENT=MOMENT, CALLS=CALLS, C_EV=C_EV,
             C_HH=C_HH, C_T=C_T, EV_CALLS=EV_CALLS, IN_RY=IN_RY, MED_OPEN=MED_OPEN, S_IDX=S_IDX, R_IDX=R_IDX,
             F_IDX=F_IDX, R_RY=R_RY, F_RY=F_RY, by_circuit=by_circuit, S_TRUE=S_GOLD.copy(), S_FACE=S_FACE,
             S_GOLD=S_GOLD, S_LAG=S_LAG, STORM=STORM, CIRC=None, DELTA=None, LOCKOUTS=lockouts, SVC=svc,
             FUSES=fuses, H_SEC=H_SEC, TICKETS_LAST=last, DECLARED=declared, ORDERS=orders, BANK_ZONE=bank_zone)
    return G


def load(target, files):
    """Read the pack and run core.py's estimators on it. Returns the globals: GOLD, CI_G, FCM_G, S_GOLD, ON and the
    rest of core.py's names, computed from the files."""
    G = read(target, files)
    src = open(os.path.join(HERE, "core.py")).read()
    a, b = src.index(MARK), src.index('if __name__ == "__main__":')
    G["__name__"] = "reader_core"
    exec(compile(src[a:b], os.path.join(HERE, "core.py"), "exec"), G)
    return G
