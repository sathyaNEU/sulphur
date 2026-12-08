"""task22: Dos Cabezas Electric Cooperative's systems around core.py's world.

core.py simulates the network, the weather, the faults, the households' calls and the crews, and fixes every array the
golden reads. This module names everything the way the cooperative's systems name it and adds what core.py leaves
out because no index and no fit reads it: the tickets opened on declared major event days (with their calls,
switching and breaker operations, drawn from the same process at the day's weather), planned work and member-side
trouble, redialled calls, status inquiries and callbacks, re-opened tickets, retired and pending service locations,
the dispatcher's switching orders and the breaker operations of station work. Every draw here takes its own stream, so
nothing in core.py's arrays moves.
"""
import datetime as dt
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402

ORG = "Dos Cabezas Electric Cooperative"
ORG_SHORT = "DCEC"
T0 = dt.datetime(2019, 10, 1)              # the archive opens; every system keeps Mountain Standard Time all year
RY0_DT, RY1_DT = dt.datetime(2025, 10, 1), dt.datetime(2026, 10, 1)
AS_OF = dt.date(2026, 9, 30)
GIS_CUTOVER = dt.datetime(2021, 7, 12)     # tap fuses and transformers renamed when the mapping system was replaced

FILES = {
    "ledger": "outage_tickets_2019-10_2026-09.csv",
    "calls": "member_outage_calls_2019-10_2026-09.csv",
    "scada": "scada_breaker_events.csv",
    "switching": "dispatch_switching_log_2019-2026.xlsx",
    "connectivity": "connectivity_model_2026-09-30.csv",
    "customers": "service_locations_2026-09-30.csv",
    "register": "device_register.xlsx",
    "med": "med_declarations_2019-2026.csv",
    "codes": "outage_system_code_lists.csv",
    "policy": "board_policy_412.pdf",
    "procedure": "outage_ticket_procedure.pdf",
    "trim": "vegetation_trim_cycle_2019-2026.csv",
    "weather": "airfield_weather_hourly_2023-10_2026-09.csv",
    "poles": "pole_inspections_2024-2026.csv",
}
DISTRACTORS = ("trim", "weather", "poles")

# people (guard.py names; the card's world.people)
PEOPLE = {
    "ops_manager": "Katherine Davenport",         # Manager of Operations, owner of the outage ticket procedure
    "board_secretary": "Michael McClure",         # Secretary of the Board of Directors
    "gm": "Aaron Weaver",                         # General Manager
    "dispatch_super": "Roy Stafford",             # System Dispatch Supervisor (keeps the switching log)
    "engineer": "James Reeves",                   # Staff Engineer (device register)
    "dispatchers": ["Elizabeth Brown", "Debbie Berg", "Steven Simpson", "Willie Perez", "Karen Ortega"],
    "forester": "Joshua Wood",                    # right-of-way coordinator (trim cycle)
    "inspectors": ["Shawn Morrison", "Stephanie Jones"],   # the pole inspection contractor's inspectors
}
DISPATCH_INITIALS = ["".join(p[0] for p in n.split()) for n in PEOPLE["dispatchers"]]
NC = C.NC


def rng(k):
    return np.random.default_rng([C.SEED, 300 + k])


def secs(m):
    """Minutes from the archive's opening to whole seconds: the systems write to the second, and a time is never
    rounded up across a day or a year boundary."""
    return int(np.floor(float(m) * 60.0 + 1e-6))


def to_dt(m):
    return T0 + dt.timedelta(seconds=secs(m))


def stamp(m):
    return to_dt(m).strftime("%Y-%m-%d %H:%M:%S")


def day_of(m):
    return int(float(m) // 1440.0)


# ------------------------------------------------------------------------------------------------ names
SUBS = [("Ash Creek", "ASH"), ("Cienega", "CNG"), ("Mesquite Flat", "MSF"), ("Pinnacle", "PNC"), ("Sand Tank", "SDT"),
        ("Turkey Creek", "TKC")]
CODE = ["%s%d" % (SUBS[c // 2][1], c % 2 + 1) for c in range(NC)]
SUB_CODE = [SUBS[c // 2][1] for c in range(NC)]
SUB_NAME = [SUBS[c // 2][0] for c in range(NC)]
NZ = [len(C.CIRC[c][4]) for c in range(NC)]
assert C.NAMES == ["%s %d" % (SUB_NAME[c], c % 2 + 1) for c in range(NC)]
BRK_ID = ["%s-CB" % CODE[c] for c in range(NC)]
GA_ID = ["%s-89" % CODE[c] for c in range(NC)]                      # the circuit's getaway disconnect
FT_ID = ["%s-FT" % s[1] for s in SUBS]                               # each substation's feeder tie
BANK_ID = {(c, b): "%s-R%d" % (CODE[c], b) for c in range(NC) for b in range(1, NZ[c])}
SEC_ID = {(c, z): "%s-%02d" % (CODE[c], z + 1) for c in range(NC) for z in range(NZ[c])}

_r = rng(1)
LAT_ID = ["F%05d" % v for v in _r.choice(np.arange(10000, 99999), C.NL, replace=False)]
TX_ID = ["T%06d" % v for v in _r.choice(np.arange(100000, 999999), C.NT, replace=False)]
N_RETIRED, N_PENDING = 190, 61
_svc = _r.choice(np.arange(200000, 699999), C.NHH + N_RETIRED + N_PENDING, replace=False)
SVC_ID = ["%06d" % v for v in _svc[:C.NHH]]
RETIRED_ID = ["%06d" % v for v in _svc[C.NHH:C.NHH + N_RETIRED]]
PENDING_ID = ["%06d" % v for v in _svc[C.NHH + N_RETIRED:]]
RETIRED_TX = _r.integers(0, C.NT, N_RETIRED)
# names before the mapping system was replaced: map grid and sequence, not derivable from the new names
_grid = _r.integers(10, 58, C.NL)
OLD_LAT, _seen = {}, set()
for l in range(C.NL):
    while True:
        name = "G%02d-%03d" % (_grid[l], _r.integers(1, 400))
        if name not in _seen:
            _seen.add(name)
            OLD_LAT[l] = name
            break
OLD_TX = {}
for t in range(C.NT):
    while True:
        name = "XF%02d-%04d" % (_grid[C.TX_L[t]], _r.integers(1, 9999))
        if name not in _seen:
            _seen.add(name)
            OLD_TX[t] = name
            break
# field switches: a sectionalizing air-break at the end of each circuit's first section, and a normally open tie from
# its second section to a circuit of another substation
AB_ID = ["AB%03d" % v for v in _r.choice(np.arange(101, 999), NC, replace=False)]
TIE_ID = ["TS%03d" % v for v in _r.choice(np.arange(101, 999), NC, replace=False)]
TIE_TO = [int(_r.choice([d for d in range(NC) if d // 2 != c // 2])) for c in range(NC)]
FUSE_SIZE = []
for l in range(C.NL):
    n = C.LAT_N[l]
    FUSE_SIZE.append("15T" if n <= 4 else "25T" if n <= 10 else "40T" if n <= 25 else "65T" if n <= 60 else "100T")
KVA = []
for t in range(C.NT):
    n = C.TX_N[t]
    opts = ([10, 15, 25], [0.25, 0.45, 0.30]) if n == 1 else ([25, 37.5], [0.6, 0.4]) if n == 2 else ([50, 75], [0.7, 0.3])
    KVA.append(float(_r.choice(opts[0], p=opts[1])))

# accounts and rate classes: most services one account each; ranches and farms several meters on one account
_r = rng(2)
ACCOUNT = [None] * C.NHH
_order = _r.permutation(C.NHH)
_acct = _r.choice(np.arange(1000000, 9999999), C.NHH, replace=False)
_k = _a = 0
while _k < C.NHH:
    size = 1 if _r.uniform() < 0.86 else int(_r.integers(2, 5))
    for h in _order[_k:_k + size]:
        ACCOUNT[h] = "%07d" % _acct[_a]
    _a += 1
    _k += size
RATE = list(_r.choice(["RES", "GS1", "IRR", "GS3", "LP"], C.NHH, p=[0.815, 0.085, 0.052, 0.033, 0.015]))
CONNECTED = [dt.date(1962, 1, 1) + dt.timedelta(days=int(v)) for v in _r.integers(0, 20900, C.NHH)]
RETIRED_ON = [dt.date(2003, 1, 1) + dt.timedelta(days=int(v)) for v in _r.integers(0, 6100, N_RETIRED)]
PENDING_ON = [dt.date(2026, 6, 1) + dt.timedelta(days=int(v)) for v in _r.integers(0, 120, N_PENDING)]
RETIRED_RATE = list(_r.choice(["RES", "GS1", "IRR"], N_RETIRED, p=[0.8, 0.1, 0.1]))
PENDING_RATE = list(_r.choice(["RES", "GS1", "IRR"], N_PENDING, p=[0.85, 0.1, 0.05]))
_more = _r.choice(np.arange(1000000, 9999999), 3 * (N_RETIRED + N_PENDING), replace=False)
_more = [v for v in _more if "%07d" % v not in set(ACCOUNT)]
RETIRED_ACCT = ["%07d" % v for v in _more[:N_RETIRED]]
PENDING_ACCT = ["%07d" % v for v in _more[N_RETIRED:N_RETIRED + N_PENDING]]


# ------------------------------------------------------------------------------------------------ switching
def lockout_steps(brk, fc, on, tie, onset, t1, t_tie, t_all, r):
    """A breaker lockout's switching order: (minute, device, operation, sections restored, what). The breaker locks
    out at the trip; with a sister circuit riding the breaker, the faulted circuit is isolated and the breaker closed
    on the healthy one; with a field tie, the faulted circuit's first section is cut off and the rest picked up from a
    circuit of another substation; the rest after the repair; then the tie is returned to normal."""
    st = [(onset, BRK_ID[brk], "LOCKOUT", [], "lockout")]
    riding = len(on) == 2
    if riding:
        h = [c for c in on if c != fc][0]
        iso = GA_ID[fc] if fc == brk else FT_ID[brk // 2]
        st.append((onset + t1 - float(r.uniform(2.0, 6.0)), iso, "OPEN", [], "isolate"))
        st.append((onset + t1, BRK_ID[brk], "CLOSE", [SEC_ID[(h, z)] for z in range(NZ[h])], "restore"))
    left = [SEC_ID[(fc, z)] for z in range(NZ[fc])]
    if tie:
        st.append((onset + t_tie - float(r.uniform(3.0, 10.0)), AB_ID[fc], "OPEN", [], "sectionalize"))
        st.append((onset + t_tie, TIE_ID[fc], "CLOSE", left[1:], "pickup"))
        left = left[:1]
    dev = BRK_ID[brk] if not riding else (GA_ID[fc] if fc == brk else FT_ID[brk // 2])
    st.append((onset + t_all, dev, "CLOSE", left, "repair"))
    if tie:
        tn = onset + t_all + float(r.uniform(8.0, 40.0))
        st.append((tn, AB_ID[fc], "CLOSE", [], "normal"))
        st.append((tn + float(r.uniform(0.5, 2.0)), TIE_ID[fc], "OPEN", [], "normal"))
    return st


def breaker_closed_at(steps, brk):
    """The minute the locked-out breaker closes again."""
    return min(m for m, d, op, _, _ in steps if d == BRK_ID[brk] and op == "CLOSE")


# ------------------------------------------------------------------------------------------------ core tickets
TICKETS = []
for i, e in enumerate(C.EV):
    if e["cls"] == "S":
        dev, dtype, cust = BRK_ID[e["c"]], "BKR", int(C.NCUST[e["c"]])
    elif e["cls"] == "R":
        dev, dtype, cust = BANK_ID[(e["c"], e["bank"])], "REC", int(e["n_model"])
    elif e["dev"] == "fuse":
        dev, dtype, cust = LAT_ID[e["lat"]], "FUSE", int(e["n_out"])
    else:
        dev, dtype, cust = TX_ID[e["tx"]], "XFMR", int(e["n_out"])
    tk = {"kind": "core", "ev": i, "cls": e["cls"], "c": int(e["c"]), "device": dev, "dtype": dtype,
          "opened": float(e["created"]), "conf": float(e["conf"]), "restored": float(e["restored"]), "cust": cust,
          "tclass": "UNPL", "lat": e.get("lat"), "tx": e.get("tx"), "bank": e.get("bank")}
    if e["cls"] == "S":
        tk.update(brk=int(e["c"]), fault_c=int(e["fault_c"]), on=list(e["on"]), tie=bool(e["tie"]),
                  onset=float(e["onset"]), hh=np.asarray(e["hh"]), rest=np.asarray(e["rest"]))
        tk["steps"] = lockout_steps(e["c"], e["fault_c"], e["on"], e["tie"], e["onset"], e["t1"], e["t_tie"],
                                    e["t_all"], rng(1000 + i))
    TICKETS.append(tk)
N_CORE = len(TICKETS)
CALL_ROWS = [(int(i), int(h), float(t), "OUT") for (i, h, t) in C.CALLS]      # (ticket, household, minute, type)


def call_times(r, hh, onset, known=None, conf_med=14.0, conf_sd=0.5, dur_med=95.0, dur_sd=0.45):
    """The households' calls as core.py makes them: the minutes to the phone, each household's own threshold on the
    clock's hazard, the share of it left once the recorded message is up. known: a breaker lockout, timed by SCADA.
    Returns created, conf, restored (None for a lockout) and each household's call minute."""
    n = len(hh)
    start = onset + r.uniform(1.0, 3.5, n)
    c = r.exponential(1.0, n) / C.FRAIL[hh]
    t_un = C.Hinv(C.Hc(start) + c)
    if known is not None:
        created, rest = known, None
        conf = created + float(r.uniform(1.0, 2.5))
    else:
        created = float(t_un.min())
        conf = created + float(r.lognormal(np.log(conf_med), conf_sd))
        rest = created + float(r.lognormal(np.log(dur_med), dur_sd))
    spent = C.Hc(np.maximum(conf, start)) - C.Hc(start)
    t_call = np.where(t_un <= conf, t_un, C.Hinv(C.Hc(np.maximum(conf, start)) + (c - spent) / C.DELTA))
    return created, conf, rest, t_call


# ------------------------------------------------------------------------------------------------ declared days
# core.py draws no fault on a declared major event day; the storms filled them. The same process at the day's weather:
# each device class at its own yearly rate, spread over the days as core.py spreads it, the same households calling
# on the same clock, the same phases behind the same banks; the crews take longer.
_r = rng(3)
STORM_DAYS = [int(d) for d in np.flatnonzero(C.STORM)]
W_DAY = C.SEASON[C.DAY_MONTH] * C.DAYX
W_NS = float(W_DAY[~C.STORM].sum())
LAT_W = np.array([C.CIRC[C.LAT_C[l]][7] * C.F_LAT * (C.LAT_N[l] / C.CIRC[C.LAT_C[l]][2]) ** 0.5 for l in range(C.NL)])
TX_W = np.array([C.CIRC[C.LAT_C[C.TX_L[t]]][7] * C.F_TX for t in range(C.NT)])
BANKS = [(c, b) for c in range(NC) for b in range(1, NZ[c])]
BANK_W = np.array([C.CIRC[c][6] for c, b in BANKS])
BRK_W = np.array([C.CIRC[c][5] for c in range(NC)])
LOCKED = {c: [] for c in range(NC)}                 # (from, to) minutes a breaker is open after a lockout
for tk in TICKETS:
    if tk["cls"] == "S":
        LOCKED[tk["brk"]].append((tk["onset"], breaker_closed_at(tk["steps"], tk["brk"])))


def _hour_on(r, d):
    return d * 1440.0 + (int(r.choice(24, p=C.DIURNAL / C.DIURNAL.sum())) + float(r.uniform())) * 60.0


MED_MOMENT = []
for d in STORM_DAYS:
    share = C.YEARS * W_DAY[d] / W_NS
    for _ in range(int(_r.poisson(BRK_W.sum() * share))):      # breaker lockouts
        onset = _hour_on(_r, d)
        fc = int(_r.choice(NC, p=BRK_W / BRK_W.sum()))
        brk = C.breaker_of(fc, onset)
        on = [c for c in (brk, C.SISTER[brk]) if C.breaker_of(c, onset) == brk]
        tie, t1 = bool(_r.uniform() < 0.7), float(_r.uniform(25, 60))
        t_tie, t_all = float(_r.uniform(70, 140)), float(max(_r.lognormal(np.log(260.0), 0.5), 150.0))
        steps = lockout_steps(brk, fc, on, tie, onset, t1, t_tie, t_all, rng(5000 + len(TICKETS)))
        closed = breaker_closed_at(steps, brk)
        if any(a <= onset + t_all and onset <= b for a, b in LOCKED[brk]):
            continue                                            # the breaker is already open: no second lockout
        hh = np.concatenate([C.CIRC_HH[c] for c in on])
        z, home = C.LAT_Z[C.H_LAT[hh]], C.H_C[hh]
        rest = np.where(home != fc, t1, np.where((z >= 1) & tie, t_tie, t_all)) + onset
        created, conf, _, t_call = call_times(_r, hh, onset, known=onset)
        ok = t_call < rest
        TICKETS.append({"kind": "med", "ev": None, "cls": "S", "c": brk, "device": BRK_ID[brk], "dtype": "BKR",
                        "opened": onset, "conf": conf, "restored": float(rest.max()), "cust": int(C.NCUST[brk]),
                        "tclass": "UNPL", "brk": brk, "fault_c": fc, "on": on, "tie": tie, "onset": onset, "hh": hh,
                        "rest": rest, "steps": steps})
        LOCKED[brk].append((onset, closed))
        CALL_ROWS.extend((len(TICKETS) - 1, int(h), float(t), "OUT") for h, t in zip(hh[ok], t_call[ok]))
    for _ in range(int(_r.poisson(BANK_W.sum() * share))):     # recloser bank lockouts
        onset = _hour_on(_r, d)
        c, b = BANKS[int(_r.choice(len(BANKS), p=BANK_W / BANK_W.sum()))]
        lats = np.flatnonzero(C.LAT_C == c)
        down = lats[C.LAT_Z[lats] >= b]
        sh = np.array([C.LAT_N[down][C.LAT_P[down] == p].sum() for p in range(3)], float)
        sh = sh / sh.sum()
        u, pw = _r.uniform(), (0.5 / 3 + 0.5 * sh) * (sh > 0)
        if u < 0.88:
            ph = [int(_r.choice(3, p=pw / pw.sum()))]
        elif u < 0.96:
            ph = sorted(_r.choice(3, 2, replace=False).tolist())
            if sh[ph].sum() == 0:
                ph = [int(np.argmax(sh))]
        else:
            ph = [0, 1, 2]
        sel = np.flatnonzero((C.LAT_C == c) & (C.LAT_Z >= b) & np.isin(C.LAT_P, ph))
        hh = np.concatenate([C.LAT_HH[l] for l in sel])
        created, conf, rest, t_call = call_times(_r, hh, onset, conf_med=30.0, conf_sd=0.6, dur_med=210.0, dur_sd=0.5)
        if not C.STORM[min(day_of(created), C.NDAY - 1)] or created >= C.HGRID[-1] - 900.0:
            continue                                            # a first call after midnight: not a storm ticket
        ok = t_call < rest
        behind = (C.H_C == c) & (C.LAT_Z[C.H_LAT] >= b)
        TICKETS.append({"kind": "med", "ev": None, "cls": "R", "c": c, "device": BANK_ID[(c, b)], "dtype": "REC",
                        "opened": created, "conf": conf, "restored": rest, "cust": int(behind.sum()), "tclass": "UNPL",
                        "bank": b})
        CALL_ROWS.extend((len(TICKETS) - 1, int(h), float(t), "OUT") for h, t in zip(hh[ok], t_call[ok]))
        scope = np.flatnonzero(behind & ~np.isin(C.LAT_P[C.H_LAT], ph))
        for h in _r.choice(scope, min(int(_r.poisson(0.5)), len(scope)), replace=False):
            CALL_ROWS.append((len(TICKETS) - 1, int(h), float(_r.uniform(created + 1.0, rest)), "OUT"))
    n_lat, n_tx = int(_r.poisson(LAT_W.sum() * share)), int(_r.poisson(TX_W.sum() * share))
    for kind in [0] * n_lat + [1] * n_tx:                       # fuses and transformers
        onset = _hour_on(_r, d)
        if kind == 0:
            l = int(_r.choice(C.NL, p=LAT_W / LAT_W.sum()))
            hh, c, dev, dtype, extra = C.LAT_HH[l], int(C.LAT_C[l]), LAT_ID[l], "FUSE", {"lat": l}
        else:
            t = int(_r.choice(C.NT, p=TX_W / TX_W.sum()))
            hh, c, dev, dtype, extra = C.TX_HH[t], int(C.LAT_C[C.TX_L[t]]), TX_ID[t], "XFMR", {"tx": t}
        created, conf, rest, t_call = call_times(_r, hh, onset, conf_med=30.0, conf_sd=0.6, dur_med=240.0, dur_sd=0.55)
        if not C.STORM[min(day_of(created), C.NDAY - 1)] or created >= C.HGRID[-1] - 900.0:
            continue
        rest = max(rest, created + 20.0)
        ok = t_call < rest
        tk = {"kind": "med", "ev": None, "cls": "F", "c": c, "device": dev, "dtype": dtype, "opened": created,
              "conf": min(conf, rest - 1.0), "restored": rest, "cust": len(hh), "tclass": "UNPL"}
        tk.update(extra)
        TICKETS.append(tk)
        CALL_ROWS.extend((len(TICKETS) - 1, int(h), float(t), "OUT") for h, t in zip(hh[ok], t_call[ok]))
    for _ in range(int(_r.poisson(9.0 * NC * share))):           # breaker operations that reclosed and held
        MED_MOMENT.append(_hour_on(_r, d))
MED_MOMENT = np.array(sorted(MED_MOMENT))

# ------------------------------------------------------------------------------------------------ planned work
_r = rng(4)
for y in range(7):
    for _ in range(int(_r.poisson(46))):
        while True:
            d = int(_r.integers(y * 365, min((y + 1) * 365, C.NDAY - 2)))
            if (C.D0 + dt.timedelta(days=d)).weekday() < 5 and not C.STORM[d]:
                break
        start = d * 1440.0 + float(_r.choice([480, 510, 540, 570, 600, 630, 660, 720, 750])) + float(_r.uniform(0, 4))
        u = _r.uniform()
        if u < 0.6:
            t = int(_r.integers(0, C.NT))
            hh, c, dev, dtype, extra = C.TX_HH[t], int(C.LAT_C[C.TX_L[t]]), TX_ID[t], "XFMR", {"tx": t}
        elif u < 0.9:
            l = int(_r.integers(0, C.NL))
            hh, c, dev, dtype, extra = C.LAT_HH[l], int(C.LAT_C[l]), LAT_ID[l], "FUSE", {"lat": l}
        else:
            c, b = BANKS[int(_r.integers(0, len(BANKS)))]
            hh = np.flatnonzero((C.H_C == c) & (C.LAT_Z[C.H_LAT] >= b))
            dev, dtype, extra = BANK_ID[(c, b)], "REC", {"bank": b}
        dur = float(max(_r.lognormal(np.log(150.0), 0.4), 45.0))
        tk = {"kind": "plan", "ev": None, "cls": "P", "c": c, "device": dev, "dtype": dtype, "opened": start,
              "conf": start, "restored": start + dur, "cust": len(hh), "tclass": "PLAN"}
        tk.update(extra)
        TICKETS.append(tk)
        for h in hh[_r.uniform(0, 1, len(hh)) < 0.04]:
            CALL_ROWS.append((len(TICKETS) - 1, int(h), start + float(_r.uniform(5, dur - 2)),
                              "ST" if _r.uniform() < 0.7 else "OUT"))

# ------------------------------------------------------------------------------------------------ member-side trouble
_r = rng(5)
for y in range(7):
    for _ in range(int(_r.poisson(112))):
        h = int(_r.integers(0, C.NHH))
        d = int(_r.integers(y * 365, min((y + 1) * 365, C.NDAY - 2)))
        prof = C.H_WKEND if C.DAY_WKEND[d] else C.H_WKDAY
        t = d * 1440.0 + (int(_r.choice(24, p=prof / prof.sum())) + float(_r.uniform())) * 60.0
        conf = t + float(_r.uniform(15, 70))
        TICKETS.append({"kind": "mbr", "ev": None, "cls": "M", "c": int(C.H_C[h]), "device": SVC_ID[h],
                        "dtype": "SVC", "opened": t, "conf": conf,
                        "restored": conf + float(max(_r.lognormal(np.log(55.0), 0.5), 12.0)), "cust": 1,
                        "tclass": "MBR"})
        CALL_ROWS.append((len(TICKETS) - 1, h, t, "OUT"))

# ------------------------------------------------------------------------------------------------ re-opened tickets
# a crew closes the ticket with part of the outage still dark; a callback finds it, and the ticket is re-opened and
# closed again at the real restoration
_r = rng(7)
for tk in TICKETS:
    tk["early_close"] = None
    if tk["tclass"] == "UNPL" and tk["cls"] in ("R", "F") and _r.uniform() < 0.009:
        span = tk["restored"] - tk["opened"]
        early = max(tk["opened"] + span * float(_r.uniform(0.35, 0.7)), tk["conf"] + float(_r.uniform(4.0, 12.0)))
        if span > 40.0 and early < tk["restored"] - 15.0:
            tk["early_close"] = early

# ------------------------------------------------------------------------------------------------ redials, status, callbacks
_r = rng(6)
REST_OF = {}
for k, tk in enumerate(TICKETS):
    if tk["cls"] == "S":
        REST_OF[k] = {int(h): float(t) for h, t in zip(tk["hh"], tk["rest"])}
FIRST = {}
for (k, h, t, ct) in CALL_ROWS:
    if ct == "OUT" and ((k, h) not in FIRST or t < FIRST[(k, h)]):
        FIRST[(k, h)] = t
EXTRA = []
for (k, h), t in sorted(FIRST.items(), key=lambda x: (x[1], x[0])):
    tk = TICKETS[k]
    end = REST_OF.get(k, {}).get(h, tk["restored"])
    if _r.uniform() < 0.026:                                   # the member rang again before the line came back
        t2 = t + float(_r.uniform(1.0, 8.0))
        if t2 < end - 0.5:
            EXTRA.append((k, h, t2, "OUT"))
    if tk["tclass"] == "UNPL" and _r.uniform() < 0.055:        # a status inquiry once the outage is known
        t3 = max(t, tk["conf"]) + float(_r.uniform(10.0, 90.0))
        if t3 < end - 0.5:
            EXTRA.append((k, h, t3, "ST"))
REPORTERS = {}
for (k, h), t in sorted(FIRST.items(), key=lambda x: (x[0][0], x[1])):
    REPORTERS.setdefault(k, []).append(h)
for k, tk in enumerate(TICKETS):
    who = REPORTERS.get(k)
    tk["reopened"] = None
    if not who or tk["tclass"] != "UNPL":
        continue
    if tk["early_close"] is not None:                          # the callback that found the outage still on
        t_cb = min(tk["early_close"] + float(_r.uniform(4.0, 25.0)), tk["restored"] - 2.0)
        EXTRA.append((k, int(_r.choice(who)), t_cb, "CB"))
        tk["reopened"] = t_cb + 0.5
    if _r.uniform() < 0.07:                                    # a callback to a member after restoration
        EXTRA.append((k, int(_r.choice(who)), tk["restored"] + float(_r.uniform(5.0, 60.0)), "CB"))
CALL_ROWS.extend(EXTRA)
CALL_ROWS.sort(key=lambda r: (secs(r[2]), r[0], r[1]))

# ------------------------------------------------------------------------------------------------ ticket numbers, causes
_r = rng(8)
ORDER = sorted(range(len(TICKETS)), key=lambda k: (secs(TICKETS[k]["opened"]), k))
_seq, _yr = 0, None
for k in ORDER:
    tk = TICKETS[k]
    yr = to_dt(tk["opened"]).year
    if yr != _yr:
        _seq, _yr = int(_r.integers(3, 40)), yr
    _seq += 1 + (int(_r.integers(1, 4)) if _r.uniform() < 0.22 else 0)
    tk["ticket_no"] = "%02d-%05d" % (yr % 100, _seq)
assert len({tk["ticket_no"] for tk in TICKETS}) == len(TICKETS)
CAUSES = ["TREE", "ANML", "LTNG", "EQUIP", "UNK", "WIND", "VEH", "BIRD", "OTHR"]
for tk in TICKETS:
    if tk["tclass"] == "PLAN":
        tk["cause"] = "MAINT"
    elif tk["tclass"] == "MBR":
        tk["cause"] = str(_r.choice(["MBRW", "MBRB", "MTR"], p=[0.55, 0.3, 0.15]))
    elif tk["kind"] == "med":
        tk["cause"] = str(_r.choice(["WIND", "LTNG", "TREE", "EQUIP", "UNK"], p=[0.34, 0.28, 0.22, 0.08, 0.08]))
    else:
        month = to_dt(tk["opened"]).month
        p = np.array([0.17, 0.17, 0.05 + (0.12 if month in (7, 8, 9) else 0.0), 0.215, 0.155, 0.08, 0.03, 0.05, 0.03])
        tk["cause"] = str(_r.choice(CAUSES, p=p / p.sum()))
    tk["crew"] = "" if tk["tclass"] == "MBR" and _r.uniform() < 0.3 else "LN%d" % int(_r.choice([1, 2, 3, 5, 6, 8, 9]))


def device_name(tk):
    """The device as the ticket names it: fuses and transformers under their old map names before the cutover."""
    if to_dt(tk["opened"]) < GIS_CUTOVER:
        if tk["dtype"] == "FUSE":
            return OLD_LAT[tk["lat"]]
        if tk["dtype"] == "XFMR":
            return OLD_TX[tk["tx"]]
    return tk["device"]


# ------------------------------------------------------------------------------------------------ switching orders
_r = rng(10)
ORDERS = []                                    # (opened minute, kind, circuit, steps, ticket)
for k, tk in enumerate(TICKETS):
    if tk["cls"] == "S":
        ORDERS.append((tk["onset"], "trouble", tk["brk"], tk["steps"], k))
for c in range(NC):
    for a, b in C.TIED[c]:
        x1, x2 = float(_r.uniform(1.0, 4.0)), float(_r.uniform(1.0, 4.0))
        steps = [(a - x1, FT_ID[c // 2], "CLOSE", [], "transfer"), (a, BRK_ID[c], "OPEN", [], "transfer"),
                 (b, BRK_ID[c], "CLOSE", [], "return"), (b + x2, FT_ID[c // 2], "OPEN", [], "return")]
        ORDERS.append((a - x1, "station", c, steps, None))
ORDERS.sort(key=lambda o: o[0])
for _, kind, c, steps, _k in ORDERS:          # no lockout inside the minutes two breakers run in parallel
    if kind == "station":
        for m0, m1 in ((steps[0][0], steps[1][0]), (steps[2][0], steps[3][0])):
            for tk in TICKETS:
                if tk["cls"] == "S" and tk["brk"] in (c, C.SISTER[c]):
                    assert not (m0 - 1.0 <= tk["onset"] <= m1 + 1.0), "a lockout inside a transfer"
_seq, _yr = 0, None
LOG = []                                      # one row a step
for opened, kind, c, steps, k in ORDERS:
    yr = to_dt(opened).year
    if yr != _yr:
        _seq, _yr = int(_r.integers(5, 30)), yr
    _seq += 1 + (int(_r.integers(1, 3)) if _r.uniform() < 0.15 else 0)
    order_no = "SO-%02d-%04d" % (yr % 100, _seq)
    disp = [DISPATCH_INITIALS[int(_r.integers(0, len(DISPATCH_INITIALS)))]]
    last = max(m for m, *_ in steps)
    batch = kind == "trouble" and _r.uniform() < 0.45          # written up once the order is closed
    for n, (m, dev, op, sections, what) in enumerate(steps):
        if batch or (kind == "trouble" and what == "normal"):
            entered = last + float(_r.uniform(6.0, 45.0)) + n * float(_r.uniform(0.3, 1.5))
        else:
            entered = m + float(_r.lognormal(np.log(4.0), 0.8))
        if _r.uniform() < 0.12:
            disp.append(DISPATCH_INITIALS[int(_r.integers(0, len(DISPATCH_INITIALS)))])
        LOG.append({"order": order_no, "step": n + 1, "performed": m, "entered": max(entered, m + 0.25), "device": dev,
                    "op": op, "sections": sections, "what": what, "kind": kind, "circuit": c, "ticket": k,
                    "by": disp[-1]})
LOG.sort(key=lambda r: (secs(r["entered"]), r["order"], r["step"]))

# ------------------------------------------------------------------------------------------------ SCADA
_r = rng(11)
SCADA = []                                    # (minute, point, status, initiated by)
for k, tk in enumerate(TICKETS):
    if tk["cls"] != "S":
        continue
    s, brk = secs(tk["onset"]), tk["brk"]
    for dt_s, st in ((0, "TRIP"), (2, "RECLOSE"), (3, "TRIP"), (17, "RECLOSE"), (18, "TRIP"), (18, "LOCKOUT")):
        SCADA.append(((s + dt_s) / 60.0, BRK_ID[brk], st, "PROT"))
    for m, dev, op, _, _ in tk["steps"]:
        if op in ("OPEN", "CLOSE") and (dev in BRK_ID or dev in FT_ID):
            SCADA.append((m, dev, op, "SUPV"))
for _, kind, c, steps, _k in ORDERS:
    if kind == "station":
        for m, dev, op, _, _ in steps:
            SCADA.append((m, dev, op, "SUPV"))


def _locked(brk, t):
    return any(a - 1.0 <= t <= b + 1.0 for a, b in LOCKED[brk])


MOM_BRK = []
for t in list(C.MOMENT) + list(MED_MOMENT):
    while True:
        c = int(_r.choice(NC, p=BRK_W / BRK_W.sum()))
        brk = C.breaker_of(c, t)
        if not _locked(brk, t):
            break
    MOM_BRK.append(brk)
    s = secs(t)
    SCADA.append((s / 60.0, BRK_ID[brk], "TRIP", "PROT"))
    if _r.uniform() < 0.22:                                    # two shots before it held
        SCADA.append(((s + 2) / 60.0, BRK_ID[brk], "RECLOSE", "PROT"))
        SCADA.append(((s + 3) / 60.0, BRK_ID[brk], "TRIP", "PROT"))
        SCADA.append(((s + 17) / 60.0, BRK_ID[brk], "RECLOSE", "PROT"))
    else:
        SCADA.append(((s + 2) / 60.0, BRK_ID[brk], "RECLOSE", "PROT"))
_RANK = {"TRIP": 0, "RECLOSE": 1, "LOCKOUT": 2, "OPEN": 3, "CLOSE": 4}
SCADA.sort(key=lambda r: (secs(r[0]), r[1], _RANK[r[2]]))

# ------------------------------------------------------------------------------------------------ calls: ids, keys, channel
_r = rng(12)
CALLS_OUT = []
_cid = int(_r.integers(4100000, 4200000))
for (k, h, t, ct) in CALL_ROWS:
    _cid += 1 + (int(_r.integers(1, 6)) if _r.uniform() < 0.08 else 0)
    ch = "CSR" if ct == "CB" or _r.uniform() < 0.27 else "IVR"
    loc = SVC_ID[h]
    if ch == "CSR" and ct != "CB" and _r.uniform() < 0.17:
        loc = "%s-%s" % (SUB_CODE[int(C.H_C[h])], loc)
    CALLS_OUT.append({"call_id": "%d" % _cid, "t": t, "loc": loc, "type": ct, "ticket": TICKETS[k]["ticket_no"],
                      "channel": ch, "k": k, "h": h})
